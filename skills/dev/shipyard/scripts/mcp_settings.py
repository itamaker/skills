#!/usr/bin/env python3
"""Resolve or explicitly persist Shipyard's optional MCP switch; off unless a layer turns it on."""

import argparse
import fcntl
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys


CAPABILITIES = ('browser', 'design', 'repo-host', 'deploy', 'observability', 'tracker', 'docs')
STATES = ('on', 'off')
FILENAME = 'mcp-settings.json'
ENVIRONMENT = 'SHIPYARD_MCP'
DEFAULT = {'mcp': 'off', 'capabilities': 'all'}

_spec = importlib.util.spec_from_file_location('shipyard_mcp_model_settings', Path(__file__).resolve().with_name('model_settings.py'))
_settings = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_settings)
SettingsError = _settings.SettingsError
require = _settings.require


def capabilities(value):
    """Normalize `all` or a list (or comma string) of known capability names."""
    if value == 'all':
        return 'all'
    if isinstance(value, str):
        value = [item.strip() for item in value.split(',')]
    require(isinstance(value, list) and bool(value), 'Capabilities must be all or a nonempty list')
    require(all(isinstance(item, str) for item in value), 'Capability names must be strings')
    unknown = sorted(set(value) - set(CAPABILITIES))
    require(not unknown, f'Unknown capabilities: {unknown}; known: {list(CAPABILITIES)}')
    require(len(value) == len(set(value)), 'Duplicate capability')
    return [item for item in CAPABILITIES if item in value]


def validate(document):
    require(isinstance(document, dict) and not set(document) - {'version', 'mcp', 'capabilities'}, 'Invalid MCP settings keys')
    require(type(document.get('version')) is int and document['version'] == 1, 'MCP settings require version 1')
    result = {'version': 1}
    if 'mcp' in document:
        require(document['mcp'] in STATES, 'mcp must be on or off')
        result['mcp'] = document['mcp']
    if 'capabilities' in document:
        result['capabilities'] = capabilities(document['capabilities'])
    return result


def read_document(path, parent=None):
    if parent is None:
        _settings.safe_path(path)
    try:
        fd = os.open(path.name if parent is not None else path, os.O_RDONLY | os.O_NOFOLLOW, dir_fd=parent)
    except FileNotFoundError:
        return {'version': 1}, None
    with os.fdopen(fd, 'rb') as stream:
        require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), f'MCP settings path is not a regular file: {path}')
        raw = stream.read()
    return validate(json.loads(raw, object_pairs_hook=_settings.unique_object)), raw


def locations(project=None, user_config=None, no_project=False, trust_project=False, cwd=None):
    """Same trust rules as model settings; `--user-config` selects the sibling mcp-settings.json."""
    cwd = Path(os.path.abspath(cwd or Path.cwd()))
    if user_config is None:
        xdg = os.environ.get('XDG_CONFIG_HOME')
        require(not xdg or Path(xdg).is_absolute(), 'XDG_CONFIG_HOME must be absolute')
        user = (Path(xdg) if xdg else Path.home() / '.config') / 'shipyard' / FILENAME
    else:
        user = _settings.absolute(user_config, cwd).with_name(FILENAME)
    project_path, warnings = None, []
    if not no_project:
        if project is not None:
            root = _settings.absolute(project, cwd)
            require(not root.exists() or root.is_dir(), 'Explicit project must be a directory')
        else:
            found = subprocess.run(['git', '-C', str(cwd), 'rev-parse', '--show-toplevel'], capture_output=True, text=True, timeout=10)
            root = Path(found.stdout.strip()) if found.returncode == 0 else None
        if root is not None:
            candidate = root / '.shipyard' / FILENAME
            if project is not None or trust_project:
                project_path = candidate
            elif candidate.exists() or candidate.is_symlink():
                warnings.append(f'Ignoring untrusted project MCP settings: {candidate}; pass --project or --trust-project after authorization')
    return user, project_path, warnings, cwd


def environment_value(environ):
    raw = environ.get(ENVIRONMENT)
    if raw is None or raw == '':
        return None
    value = raw.strip().lower()
    require(value in STATES, f'{ENVIRONMENT} must be on or off')
    return value


def assemble(documents, environ, request):
    values = dict(DEFAULT)
    sources = {key: 'default' for key in values}
    for layer, document in documents:
        for key in ('mcp', 'capabilities'):
            if key in document:
                values[key], sources[key] = document[key], layer
    env = environment_value(environ)
    if env is not None:
        values['mcp'], sources['mcp'] = env, f'env {ENVIRONMENT}'
    for key in ('mcp', 'capabilities'):
        if request and key in request:
            values[key], sources[key] = request[key], 'request'
    allowed = 'all' if values['capabilities'] == 'all' else ', '.join(values['capabilities'])
    if values['mcp'] == 'on':
        line = f"MCP: on (allowed: {allowed}; from {sources['mcp']})"
    else:
        line = f"MCP: off (from {sources['mcp']})"
    return {'mcp': values['mcp'], 'capabilities': values['capabilities'], 'sources': sources, 'line': line}


def normalize_request(request):
    if not request:
        return {}
    require(isinstance(request, dict) and not set(request) - {'mcp', 'capabilities'}, 'Invalid MCP request keys')
    result = {}
    if 'mcp' in request:
        require(request['mcp'] in STATES, 'mcp must be on or off')
        result['mcp'] = request['mcp']
    if 'capabilities' in request:
        result['capabilities'] = capabilities(request['capabilities'])
    return result


def resolve(*, request=None, environ=None, project=None, user_config=None, no_project=False,
            trust_project=False, cwd=None):
    """Return the effective switch: request > SHIPYARD_MCP > project > personal > off."""
    environ = os.environ if environ is None else environ
    request = normalize_request(request)
    user, project_path, warnings, cwd = locations(project, user_config, no_project, trust_project, cwd)
    documents = [('personal', read_document(user)[0])]
    if project_path is not None:
        documents.append(('project', read_document(project_path)[0]))
    result = assemble(documents, environ, request)
    result.update(warnings=warnings, settings_paths={'personal': str(user), 'project': str(project_path) if project_path else None})
    return result


def save(scope, values, *, apply=False, environ=None, project=None, user_config=None, no_project=False,
         trust_project=False, cwd=None):
    """Validate, preview, and (with apply) atomically write one scope with a lock and backup."""
    require(scope in ('user', 'project'), 'Scope must be user or project')
    values = normalize_request(values)
    require(bool(values), 'Save requires mcp or capabilities')
    environ = os.environ if environ is None else environ
    user, project_path, warnings, cwd = locations(project, user_config, no_project, trust_project, cwd)
    require(scope != 'project' or project_path is not None, 'Project writes require explicit --project or --trust-project inside Git; --no-project-settings disables them')
    target = user if scope == 'user' else project_path
    _settings.safe_path(target)
    lock_path = target.with_name(target.name + '.lock')
    _settings.safe_path(lock_path)

    def candidate_from(current):
        candidate = dict(current)
        candidate.update(values)
        return validate(candidate)

    def effective(candidate):
        documents = [('personal', candidate if target == user else read_document(user)[0])]
        if project_path is not None:
            documents.append(('project', candidate if target == project_path else read_document(project_path)[0]))
        return assemble(documents, environ, None)

    current = read_document(target)[0]
    candidate = candidate_from(current)
    result = {'settings_path': str(target), 'scope': scope, 'document': candidate, 'resolved': effective(candidate),
              'applied': False, 'backup': None, 'warnings': warnings}
    if not apply:
        return result
    with _settings.open_parent(target) as parent:
        lock = os.open(lock_path.name, os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600, dir_fd=parent)
        try:
            require(stat.S_ISREG(os.fstat(lock).st_mode), 'MCP settings lock must be a regular file')
            fcntl.flock(lock, fcntl.LOCK_EX)
            current, raw = read_document(target, parent)
            candidate = candidate_from(current)
            backup = _settings.atomic_write(target, parent, raw, candidate) if candidate != current else None
            result.update(document=candidate, resolved=effective(candidate), applied=candidate != current, backup=backup)
            return result
        finally:
            os.close(lock)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=('status', 'set'))
    parser.add_argument('--mcp', choices=STATES)
    parser.add_argument('--capabilities')
    parser.add_argument('--scope', choices=('user', 'project'), default='project')
    parser.add_argument('--apply', action='store_true')
    parser.add_argument('--project', type=Path)
    parser.add_argument('--user-config', type=Path)
    parser.add_argument('--trust-project', action='store_true')
    parser.add_argument('--no-project-settings', action='store_true')
    args = parser.parse_args()
    context = {'project': args.project, 'user_config': args.user_config,
               'no_project': args.no_project_settings, 'trust_project': args.trust_project}
    values = {key: value for key, value in (('mcp', args.mcp), ('capabilities', args.capabilities)) if value is not None}
    try:
        if args.action == 'status':
            result = resolve(request=values, **context)
        else:
            result = save(args.scope, values, apply=args.apply, **context)
    except (ValueError, OSError, subprocess.SubprocessError) as error:
        print(f'Shipyard MCP settings rejected: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    sys.exit(main())
