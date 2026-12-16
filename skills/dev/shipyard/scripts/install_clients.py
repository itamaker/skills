#!/usr/bin/env python3
"""Preview or install optional native client roles from this installed skill."""

import argparse
from contextlib import contextmanager
from datetime import datetime, timezone
import os
import runpy
import importlib.util
import json
from pathlib import Path
import stat
import sys
import tomllib
import uuid


_REGISTRY = runpy.run_path(str(Path(__file__).resolve().with_name('stage_registry.py')))
ROLES = _REGISTRY['ROLES']


class InstallError(Exception):
    pass


def asset_paths(client):
    if client == 'codex':
        return [*(f'agents/{name}.toml' for name in ROLES),
                'chief-of-staff.config.toml', 'chief-of-staff']
    return [*(f'agents/{name.replace("_", "-")}.md' for name in ROLES),
            'chief-of-staff.settings.json']


def check_parents(path, root):
    """Reject symlinks and non-directory conflicts below the chosen home/root."""
    path.relative_to(root)
    for parent in reversed([path.parent, *path.parent.parents]):
        if parent != root and root not in parent.parents:
            continue
        if parent.is_symlink():
            raise InstallError(f'Symlink parent is not allowed: {parent}')
        if parent.exists() and not parent.is_dir():
            raise InstallError(f'Parent is not a directory: {parent}')


@contextmanager
def parent_fd(home, relative):
    """Use no-follow directory handles so replacements cannot redirect writes."""
    fd = os.open(home, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for part in relative.parts[:-1]:
            try:
                os.mkdir(part, mode=0o755, dir_fd=fd)
            except FileExistsError:
                pass
            child = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            os.close(fd)
            fd = child
        yield fd
    finally:
        os.close(fd)


def same_file(path, content, executable):
    if path.is_symlink() or not path.is_file():
        return False
    mode = path.stat().st_mode
    return path.read_bytes() == content and (not executable or bool(mode & stat.S_IXUSR))


def write_asset(home, relative, content, executable):
    destination = home / relative
    check_parents(destination, home)
    with parent_fd(home, relative) as fd:
        try:
            current = os.stat(relative.name, dir_fd=fd, follow_symlinks=False)
        except FileNotFoundError:
            current = None
        if current and not (stat.S_ISREG(current.st_mode) or stat.S_ISLNK(current.st_mode)):
            raise InstallError(f'Destination is not a regular file or symlink: {destination}')
        # Keep restrictive existing permissions; a launcher additionally needs owner execute.
        mode = stat.S_IMODE(current.st_mode) if current and stat.S_ISREG(current.st_mode) else (0o755 if executable else 0o644)
        if executable:
            mode |= stat.S_IXUSR
        token = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S') + '-' + uuid.uuid4().hex
        temporary = f'.{relative.name}.shipyard-{token}.tmp'
        backup = None
        try:
            output = os.open(temporary, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, mode, dir_fd=fd)
            with os.fdopen(output, 'wb') as stream:
                stream.write(content)
                stream.flush()
                os.fchmod(stream.fileno(), mode)
            if current:
                backup = f'{relative.name}.shipyard-backup-{token}'
                os.rename(relative.name, backup, src_dir_fd=fd, dst_dir_fd=fd)
            os.rename(temporary, relative.name, src_dir_fd=fd, dst_dir_fd=fd)
        finally:
            try:
                os.unlink(temporary, dir_fd=fd)
            except FileNotFoundError:
                pass
        return f'Installed global asset: {destination}' + (f' (backup: {destination.parent / backup})' if backup else '')


def preset_selections(root, selected, tier, policy):
    """Explicit presets pin the next session; normal installs remain unpinned."""
    if tier == 'inherit':
        if policy is not None:
            raise InstallError('--policy requires an explicit --tier preset')
        return {}
    if tier not in ('economy', 'balanced', 'deep'):
        raise InstallError(f'Unknown preset tier: {tier}')
    source = root / 'scripts/model_policy.py'
    check_parents(source, root)
    if source.is_symlink() or not source.is_file():
        raise InstallError(f'Missing regular policy module: {source}')
    spec = importlib.util.spec_from_file_location('shipyard_model_policy', source)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    configuration = module.load_policy(policy or root / 'assets/model-policy.json')
    return {
        chosen: {
            role: module.select(configuration, chosen, role=role, tier=tier,
                                runtime='session', env={})
            for role in ROLES
        }
        for chosen in selected
    }


def render_preset(chosen, asset, content, selection):
    if not selection:
        return content
    model, effort = selection['requested_model'], selection['requested_effort']
    text = content.decode()
    if chosen == 'codex' and (asset.startswith('agents/') or asset.endswith('.config.toml')):
        return (f'model = {json.dumps(model)}\nmodel_reasoning_effort = {json.dumps(effort)}\n' + text).encode()
    if chosen == 'claude' and asset.startswith('agents/'):
        if not text.startswith('---\n'):
            raise InstallError(f'Missing agent frontmatter: {asset}')
        return ('---\n' + f'model: {json.dumps(model)}\neffort: {json.dumps(effort)}\n' + text[4:]).encode()
    if chosen == 'claude' and asset.endswith('.settings.json'):
        if effort not in ('low', 'medium', 'high', 'xhigh'):
            raise InstallError(f'Claude session presets cannot persist effort {effort!r}; choose a supported saved level or use supported per-invocation effort')
        data = json.loads(text)
        data.update(model=model, effortLevel=effort)
        return (json.dumps(data, indent=2) + '\n').encode()
    return content


def legacy_agents(home):
    """Identify only regular, Shipyard-owned underscore aliases for migration."""
    managed, retained = [], []
    for role in ROLES:
        alias = role.replace('-', '_')
        path = home / f'.codex/agents/{alias}.toml'
        check_parents(path, home)
        if not path.exists() and not path.is_symlink():
            continue
        try:
            if path.is_symlink() or not path.is_file():
                raise ValueError('not a regular file')
            content = path.read_bytes()
            data = tomllib.loads(content.decode())
            instructions = data.get('developer_instructions', '')
            if data.get('name') != alias or not isinstance(instructions, str) or '/skills/shipyard/' not in instructions:
                raise ValueError('not an owned Shipyard alias')
        except (OSError, ValueError, UnicodeError):
            retained.append(f'Retained unowned or linked legacy agent: {path}')
        else:
            managed.append((path.relative_to(home), content))
    return managed, retained


def retire_legacy(home, relative, expected):
    path = home / relative
    with parent_fd(home, relative) as parent:
        try:
            fd = os.open(relative.name, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
            with os.fdopen(fd, 'rb') as stream:
                if not stat.S_ISREG(os.fstat(stream.fileno()).st_mode) or stream.read() != expected:
                    return f'Retained changed legacy agent: {path}'
        except OSError:
            return f'Retained changed legacy agent: {path}'
        backup = f'{relative.name}.shipyard-backup-{uuid.uuid4().hex}'
        os.rename(relative.name, backup, src_dir_fd=parent, dst_dir_fd=parent)
    return f'Retired managed legacy alias: {path} (backup: {path.parent / backup})'


def install(skill_root, home, client='both', apply=False, tier='inherit', policy=None):
    """Validate every selected source and target before previewing or writing."""
    if client not in ('codex', 'claude', 'both', 'muse'):
        raise InstallError(f'Unknown client: {client}')
    if client == 'muse':
        # --policy selects a preset for a native role install, which Muse
        # has none of; refuse instead of silently ignoring the flag, and
        # do not load the policy file (it is not used for muse).
        if policy is not None:
            raise InstallError('--policy has no effect for muse: Muse loads skills directly, with no native role install and no presets, so no policy file is loaded or used')
        # Muse loads skills directly from its local skill directories; there is
        # no native role install, so this is a reporting no-op by design.
        return [
            'Muse needs no native role install: skills load directly from ~/workspace/custom-skills/ and ~/.agents/skills/, kept current by a daily sync from the repository.',
            'No files were written, backed up, or modified.',
        ]
    root = Path(skill_root).resolve()
    home = Path(os.path.abspath(Path(home).expanduser()))
    selected = ('codex', 'claude') if client == 'both' else (client,)
    selections = preset_selections(root, selected, tier, policy)
    plan = []
    for chosen in selected:
        marker = home / ('.agents' if chosen == 'codex' else '.claude') / 'skills/shipyard/SKILL.md'
        if not marker.is_file():
            raise InstallError(f'Install shipyard globally for {chosen} first; missing installed skill: {marker}')
        for asset in asset_paths(chosen):
            source = root / 'assets' / chosen / asset
            check_parents(source, root)
            if source.is_symlink() or not source.is_file():
                raise InstallError(f'Missing regular package asset: {source}')
            relative = Path(f'.{chosen}') / asset
            destination = home / relative
            check_parents(destination, home)
            if (destination.exists() or destination.is_symlink()) and not (destination.is_symlink() or destination.is_file()):
                raise InstallError(f'Destination is not a regular file or symlink: {destination}')
            role = Path(asset).stem.replace('_', '-') if asset.startswith('agents/') else 'chief-of-staff'
            content = render_preset(chosen, asset, source.read_bytes(), selections.get(chosen, {}).get(role))
            executable = chosen == 'codex' and asset == 'chief-of-staff'
            unchanged = same_file(destination, content, executable)
            plan.append((relative, content, executable, unchanged))
    legacy, retained = legacy_agents(home) if 'codex' in selected else ([], [])
    messages = ['Global scope: optional native agent roles and launchers only; global instructions and settings are unchanged.']
    if selections:
        messages.append(f'Next-session preset: {tier}. Role pins intentionally override per-task selection until reinstalled with --tier inherit.')
    for relative, content, executable, unchanged in plan:
        if unchanged:
            messages.append(f'Unchanged global asset: {home / relative}')
        elif apply:
            messages.append(write_asset(home, relative, content, executable))
        else:
            messages.append(f'Would install global asset: {home / relative}')
    messages.extend(retained)
    for relative, expected in legacy:
        messages.append(retire_legacy(home, relative, expected) if apply
                        else f'Would retire managed legacy alias with backup: {home / relative}')
    return messages


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--client', choices=('codex', 'claude', 'both', 'muse'), default='both')
    parser.add_argument('--home', type=Path, default=Path.home())
    parser.add_argument('--tier', choices=('inherit', 'economy', 'balanced', 'deep'), default='inherit', help='Optional next-session preset; inherit leaves per-task overrides available')
    parser.add_argument('--policy', type=Path, help='Custom model policy for an explicit preset')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--dry-run', action='store_true', help='Show the plan without making changes (default)')
    mode.add_argument('--apply', action='store_true', help='Write selected assets; default only previews')
    args = parser.parse_args()
    del args.dry_run  # Both the explicit flag and the default leave apply false.
    try:
        print('\n'.join(install(Path(__file__).resolve().parents[1], **vars(args))))
    except (InstallError, OSError, ValueError) as exc:
        print(f'Setup stopped: {exc}. If applying, earlier assets may already be installed; replaced files have adjacent backups.', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
