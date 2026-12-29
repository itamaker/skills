"""Build a bounded, evidence-based project profile without running project code."""

import json
import os
from pathlib import Path, PurePosixPath
import stat
import subprocess
import tempfile

PROFILE = '.shipyard/project.json'
VERIFY = '.shipyard/verify.md'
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
    return {'manifests': manifests, 'project_docs': instructions,
            'component_candidates': package_roots, 'entry_point_candidates': entries,
            'ci_workflows': workflows, 'checks': checks}


def role_plan(discovery, *, legacy=False):
    coordination = (
        'Coordinate dependent tickets across components.'
        if len(discovery['component_candidates']) > 1
        else 'Coordinate multiple dependent tickets only if the work grows.'
    )
    ci_owner = (
        'Own troubleshooting for the detected GitHub Actions workflows.'
        if discovery['ci_workflows']
        else 'Use only if the project has CI diagnostics to investigate.'
    )
    high_risk = {
        'architecture-advisor': 'Review the consequential decision before edits.',
        'code-advisor': 'Review the proposed change.',
        'verify-worker': 'Independently verify the affected behavior.',
    }
    if not legacy:
        high_risk = {
            'chief-of-staff': 'Own integration and final acceptance.',
            'architecture-advisor': high_risk['architecture-advisor'],
            'implementation-worker': 'Implement the approved change, if delegated.',
            'code-advisor': high_risk['code-advisor'],
            'verify-worker': 'Independently verify the affected behavior; never use the implementer.',
        }
    return {
        'fast': {'chief-of-staff': 'Implement and verify a small, isolated change.'},
        'standard': {'chief-of-staff': 'Own acceptance and integration.',
                     'implementation-worker': 'Implement a bounded ticket when delegation helps.',
                     'code-advisor': 'Review the change after its checks pass.'},
        'high_risk': high_risk,
        'conditional': {'project-manager': coordination, 'ci-worker': ci_owner,
                        'deliver-worker': 'Deliver only when separately authorized.'},
    }


def profile_bytes(target):
    if target.is_symlink() or (target.exists() and not target.is_file()):
        raise ValueError(f'{PROFILE} must be a regular file')
    try:
        with target.open('rb') as stream:
            raw = stream.read(4 * 1024 * 1024 + 1)
    except FileNotFoundError:
        return None
    if len(raw) > 4 * 1024 * 1024:
        raise ValueError(f'{PROFILE} is too large; it was left unchanged')
    return raw


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f'Duplicate profile field: {key}')
        result[key] = value
    return result


def reject_nonfinite(value):
    raise ValueError(f'Non-finite profile value: {value}')


def read_profile(raw, keys):
    if raw is None:
        return None
    try:
        document = json.loads(raw, object_pairs_hook=unique_keys, parse_constant=reject_nonfinite)
    except (ValueError, UnicodeError, RecursionError) as exc:
        raise ValueError(f'{PROFILE} is not valid profile JSON; it was left unchanged') from exc
    if not isinstance(document, dict) or type(document.get('schema_version')) is not int:
        raise ValueError(f'{PROFILE} has no supported schema; it was left unchanged')
    version = document['schema_version']
    if version == 2:
        if not all(isinstance(document.get(section), dict)
                   for section in ('discovery', 'suggested_roles', 'overrides')):
            raise ValueError(f'{PROFILE} has invalid sections; it was left unchanged')
        return document
    if version != 1:
        raise ValueError(f'{PROFILE} has an unsupported schema version; it was left unchanged')
    if ('discovery' in document or 'suggested_roles' in document
            or not isinstance(document.get('roles'), dict)
            or any(not isinstance(document.get(key), list) for key in keys)):
        raise ValueError(f'{PROFILE} is not a recognized version 1 profile; it was left unchanged')
    return document


def refresh_profile(previous, discovery):
    overrides = {} if previous is None else previous.get('overrides', {})
    retained = {} if previous is None else dict(previous)
    if not isinstance(overrides, dict):
        raise ValueError(f'{PROFILE} has invalid overrides; it was left unchanged')
    if previous is not None and previous['schema_version'] == 1:
        old_discovery = {key: retained.pop(key) for key in discovery}
        old_roles = retained.pop('roles')
        if old_roles != role_plan(old_discovery, legacy=True):
            # V1 had no separate field for manual edits. Preserve amended roles as overrides.
            if 'roles' in overrides and overrides['roles'] != old_roles:
                raise ValueError(f'{PROFILE} has conflicting legacy role settings; it was left unchanged')
            overrides = {**overrides, 'roles': old_roles}
    return {**retained, 'schema_version': 2, 'discovery': discovery,
            'suggested_roles': role_plan(discovery), 'overrides': overrides}


def changed_sections(previous, proposed):
    if previous is None:
        return ['discovery', 'suggested_roles']
    changes = []
    if previous['schema_version'] != proposed['schema_version']:
        changes.append('schema_version')
    old_discovery = previous.get('discovery', previous)
    new_discovery = proposed['discovery']
    changes.extend(f'discovery.{key}' for key, value in new_discovery.items()
                   if old_discovery.get(key) != value)
    if previous['schema_version'] == 2:
        changes.extend(f'discovery.{key}' for key in sorted(old_discovery.keys() - new_discovery.keys()))
    if previous.get('suggested_roles', previous.get('roles')) != proposed['suggested_roles']:
        changes.append('suggested_roles')
    if previous.get('overrides', {}) != proposed['overrides']:
        changes.append('overrides')
    return changes


def save_profile(target, raw, payload):
    directory = target.parent
    directory.mkdir(exist_ok=True)
    if directory.is_symlink() or not directory.is_dir():
        raise ValueError('.shipyard must be a real directory inside the project')
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', newline='\n',
                                         dir=directory, delete=False) as stream:
            temp = Path(stream.name)
            stream.write(payload)
        if raw is None:
            # Publish a complete file without clobbering another initializer.
            try:
                os.link(temp, target)
            except FileExistsError as exc:
                raise ValueError(f'{PROFILE} appeared during initialization; nothing was overwritten') from exc
        else:
            if profile_bytes(target) != raw:
                raise ValueError(f'{PROFILE} changed during refresh; nothing was overwritten')
            temp.chmod(stat.S_IMODE(target.stat().st_mode))
            os.replace(temp, target)
    finally:
        if temp is not None:
            temp.unlink(missing_ok=True)


def render_verify(discovery):
    """Render the project-local verification guide from discovery evidence."""
    lines = [
        '# Verification guide',
        '',
        'Generated by `shipyard --init` from repository evidence. Edit freely;',
        'initialization never overwrites this file. Keep it current: when a',
        'check, entry point, or workflow changes, update the matching line in',
        'the same ticket.',
        '',
        '## Checks',
        '',
    ]
    if discovery['checks']:
        for check in discovery['checks']:
            where = '' if check['directory'] == '.' else f" (in `{check['directory']}`)"
            lines.append(f"- `{check['command']}`{where} - {check['kind']}, from `{check['source']}`")
    else:
        lines.append('- No check commands were discovered. Record the commands that')
        lines.append('  prove a change here before the first ticket relies on them.')
    lines += ['', '## Entry points', '']
    if discovery['entry_point_candidates']:
        lines += [f'- `{entry}`' for entry in discovery['entry_point_candidates']]
    else:
        lines.append('- None discovered. Name the normal entry point a verifier')
        lines.append('  exercises to prove behavior end to end.')
    lines += ['', '## CI', '']
    if discovery['ci_workflows']:
        lines += [f'- `{workflow}`' for workflow in discovery['ci_workflows']]
    else:
        lines.append('- No CI workflows discovered. Verification is local until')
        lines.append('  one exists; record who runs the full suite and when.')
    lines += [
        '',
        '## Proving a change',
        '',
        '1. Run the affected checks above at the exact candidate revision.',
        '2. Exercise the normal entry point against each acceptance criterion.',
        '3. Report exact commands, revision, environment, and outcomes;',
        '   a check that did not run is reported as not run.',
        '',
    ]
    return '\n'.join(lines)


def initialization(start, dry_run=False):
    root = Path(os.fsdecode(git(start, 'rev-parse', '--show-toplevel').removesuffix(b'\n')))
    directory = root / '.shipyard'
    if directory.is_symlink() or (directory.exists() and not directory.is_dir()):
        raise ValueError('.shipyard must be a real directory inside the project')
    target = root / PROFILE
    raw = profile_bytes(target)
    discovery = inventory(root)
    previous = read_profile(raw, discovery)
    profile = refresh_profile(previous, discovery)
    if previous == profile:
        status = 'unchanged'
    elif dry_run:
        status = 'would_create' if previous is None else 'would_refresh'
    else:
        save_profile(target, raw, json.dumps(profile, indent=2, ensure_ascii=True) + '\n')
        status = 'created' if previous is None else 'refreshed'
    verify_target = root / VERIFY
    if verify_target.is_symlink() or (verify_target.exists() and not verify_target.is_file()):
        raise ValueError(f'{VERIFY} must be a regular file')
    if verify_target.exists():
        verify_status = 'exists'
    elif dry_run:
        verify_status = 'would_create'
    else:
        directory.mkdir(exist_ok=True)
        try:
            with verify_target.open('x', encoding='utf-8', newline='\n') as stream:
                stream.write(render_verify(discovery))
            verify_status = 'created'
        except FileExistsError:
            verify_status = 'exists'
    return {'mode': 'project_init', 'dry_run': dry_run, 'status': status,
            'path': PROFILE, 'changes': changed_sections(previous, profile), 'profile': profile,
            'verify_guide': {'path': VERIFY, 'status': verify_status}}
