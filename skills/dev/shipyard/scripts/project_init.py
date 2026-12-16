"""Build a bounded, evidence-based project profile without running project code."""

import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile

PROFILE = '.shipyard/project.json'
MANIFESTS = {
    'package.json': 'JavaScript / TypeScript',
    'pyproject.toml': 'Python',
    'requirements.txt': 'Python',
    'go.mod': 'Go',
    'go.work': 'Go',
    'Cargo.toml': 'Rust',
    'Gemfile': 'Ruby',
    'pom.xml': 'Java / JVM',
    'build.gradle': 'JVM',
    'build.gradle.kts': 'JVM',
    'composer.json': 'PHP',
    'Package.swift': 'Swift',
}
ROOT_DOCS = ('README.md', 'README.rst', 'README', 'AGENTS.md', 'CLAUDE.md')
SKIP_DIRS = {'.git', '.shipyard', 'node_modules', 'vendor', '.venv', 'dist', 'build'}
CHECK_SCRIPTS = ('test', 'lint', 'typecheck', 'check', 'build')
PACKAGE_MANAGERS = ('pnpm', 'yarn', 'npm', 'bun')
ENTRY_ROOTS = ('src', 'app', 'cmd', 'server', 'api')
ENTRY_FILES = {'main.go', 'main.py', '__main__.py', 'manage.py', 'main.rs', 'lib.rs',
               'main.ts', 'main.tsx', 'main.js', 'index.ts', 'index.js', 'server.ts', 'server.js'}


def git(root, *args):
    result = subprocess.run(
        ['git', '-C', str(root), *args],
        capture_output=True, check=False, timeout=15,
    )
    if result.returncode:
        raise ValueError('Initialization requires a readable Git working tree')
    return result.stdout


def repository_paths(root):
    output = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard')
    for name in sorted(set(output.split(b'\0')) - {b''}, key=lambda name: (name.count(b'/'), name)):
        path = PurePosixPath(os.fsdecode(name))
        if (path.is_absolute() or '..' in path.parts or
                len(path.parts) > 5 or any(part in SKIP_DIRS for part in path.parts[:-1])):
            continue
        yield path


def regular(root, path):
    candidate = root
    for part in path.parts[:-1]:
        candidate = candidate / part
        if not stat.S_ISDIR(candidate.lstat().st_mode):
            return None
    candidate = candidate / path.name
    if stat.S_ISREG(candidate.lstat().st_mode):
        return candidate
    return None


def existing_file(root, path):
    try:
        return regular(root, path)
    except (FileNotFoundError, NotADirectoryError):
        return None


def npm_checks(file, path):
    # Only surface standard script names and verified executable names, never script bodies.
    with file.open('rb') as stream:
        data = stream.read(65537)
    if len(data) > 65536:
        return []
    try:
        package = json.loads(data)
    except (ValueError, UnicodeError):
        return []
    if not isinstance(package, dict) or not isinstance(package.get('scripts'), dict):
        return []
    manager = package.get('packageManager')
    manager = manager.split('@', 1)[0] if isinstance(manager, str) else None
    if manager not in PACKAGE_MANAGERS:
        locks = dict(zip(PACKAGE_MANAGERS, ('pnpm-lock.yaml', 'yarn.lock', 'package-lock.json', 'bun.lock')))
        manager = next((name for name, lock in locks.items()
                        if (file.parent / lock).is_file()), 'npm')
    return [
        {'command': f'{manager} run {name}', 'directory': path.parent.as_posix(),
         'source': path.as_posix(), 'kind': 'declared'}
        for name in CHECK_SCRIPTS if isinstance(package['scripts'].get(name), str)
    ]


def inventory(root):
    manifests, instructions, workflows, checks, entries = [], [], [], [], []
    for path in repository_paths(root):
        name = path.name
        ci = path.parts[:2] == ('.github', 'workflows') and path.suffix in ('.yml', '.yaml')
        entry = name in ENTRY_FILES and (len(path.parts) == 1 or
                                         any(part in ENTRY_ROOTS for part in path.parts[:-1]))
        if name not in MANIFESTS and name not in ROOT_DOCS and not ci and not entry:
            continue
        file = existing_file(root, path)
        if file is None:
            continue
        if name in MANIFESTS and len(manifests) < 40:
            manifests.append({'path': path.as_posix(), 'stack': MANIFESTS[name]})
            if name == 'package.json':
                checks.extend(npm_checks(file, path))
            if name in ('go.mod', 'Cargo.toml'):
                checks.append({'command': {'go.mod': 'go test ./...', 'Cargo.toml': 'cargo test'}[name],
                               'directory': path.parent.as_posix(), 'source': path.as_posix(),
                               'kind': 'conventional'})
        if name in ROOT_DOCS and len(instructions) < 40:
            instructions.append(path.as_posix())
        if entry and len(entries) < 40:
            entries.append(path.as_posix())
        if ci and len(workflows) < 40:
            workflows.append(path.as_posix())
    manifests.sort(key=lambda entry: (entry['path'].count('/'), entry['path']))
    instructions.sort(key=lambda path: (path.count('/'), path))
    package_roots = sorted({PurePosixPath(entry['path']).parent.as_posix() for entry in manifests})
    coordination = 'Coordinate dependent tickets across components.' if len(package_roots) > 1 else (
        'Coordinate multiple dependent tickets only if the work grows.')
    ci_owner = 'Own troubleshooting for the detected GitHub Actions workflows.' if workflows else (
        'Use only if the project has CI diagnostics to investigate.')
    return {'schema_version': 1, 'manifests': manifests, 'project_docs': instructions,
            'component_candidates': package_roots, 'entry_point_candidates': entries,
            'ci_workflows': workflows, 'checks': checks,
            'roles': {
                'fast': {'chief-of-staff': 'Implement and verify a small, isolated change.'},
                'standard': {'chief-of-staff': 'Own acceptance and integration.',
                             'implementation-worker': 'Implement a bounded ticket when delegation helps.',
                             'code-advisor': 'Review the change after its checks pass.'},
                'high_risk': {'architecture-advisor': 'Review the consequential decision before edits.',
                              'code-advisor': 'Review the proposed change.',
                              'verify-worker': 'Independently verify the affected behavior.'},
                'conditional': {'project-manager': coordination,
                                'ci-worker': ci_owner,
                                'deliver-worker': 'Deliver only when separately authorized.'}},
            }


def initialization(start, dry_run=False):
    root = Path(os.fsdecode(git(start, 'rev-parse', '--show-toplevel').removesuffix(b'\n')))
    profile = inventory(root)
    directory = root / '.shipyard'
    target = root / PROFILE
    payload = json.dumps(profile, indent=2, ensure_ascii=True) + '\n'
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise ValueError('.shipyard must be a real directory inside the project')
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f'{PROFILE} must be a regular file')
    if target.exists():
        with target.open('rb') as stream:
            same = stream.read(len(payload) + 1) == payload.encode()
        if not same and not dry_run:
            raise ValueError(f'{PROFILE} already exists and differs; use --init --dry-run to compare. Nothing was overwritten.')
        status = 'unchanged' if same else 'conflict'
    elif dry_run:
        status = 'would_create'
    else:
        directory.mkdir(exist_ok=True)
        # Write a complete file, then publish without clobbering another initializer.
        temp = None
        try:
            with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                             dir=directory, delete=False) as stream:
                temp = Path(stream.name)
                stream.write(payload)
            try:
                os.link(temp, target)
            except FileExistsError as exc:
                raise ValueError(f'{PROFILE} appeared during initialization; nothing was overwritten') from exc
        finally:
            if temp is not None:
                temp.unlink(missing_ok=True)
        status = 'created'
    return {'mode': 'project_init', 'dry_run': dry_run, 'status': status,
            'path': PROFILE, 'profile': profile}
