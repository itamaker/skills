#!/usr/bin/env python3
"""Read-only report of what a bare /shipyard would ship from the current repository."""

import fnmatch
import os
from pathlib import Path, PurePosixPath
import subprocess


RISK_WORDS = ('migrat', 'auth', 'login', 'session', 'password', 'payment', 'billing',
              'checkout', 'stripe', 'secur', 'permission', 'rbac', 'oauth', 'token')
RISK_PREFIXES = ('.github/workflows/',)
SENSITIVE = ('.env', '.env.*', '*.pem', '*.key', '*.p12', '*.pfx', 'id_rsa*', 'id_ed25519*',
             '*credential*', 'secrets.*', '*.keystore', '.npmrc', '.pypirc')
TEMPLATE_SUFFIXES = ('.example', '.sample', '.template', '.dist')
DEFAULT_NAMES = ('main', 'master', 'trunk', 'develop')


class ShipError(ValueError):
    pass


def git(root, *arguments):
    environment = dict(os.environ, GIT_OPTIONAL_LOCKS='0', LC_ALL='C')
    result = subprocess.run(['git', '-C', str(root), *arguments], capture_output=True,
                            text=True, env=environment)
    if result.returncode:
        return None
    return result.stdout


def changes(root):
    output = git(root, 'status', '--porcelain=v1', '-z', '--untracked-files=all')
    if output is None:
        raise ShipError('Could not read the working tree status')
    entries, fields = [], output.split('\0')
    index = 0
    while index < len(fields):
        entry = fields[index]
        index += 1
        if not entry:
            continue
        code, path = entry[:2], entry[3:]
        item = {'path': path, 'status': 'untracked' if code == '??' else code.strip()}
        if code[0] in 'RC' and index < len(fields):
            item['from'] = fields[index]
            index += 1
        entries.append(item)
    return entries


def sensitive(path):
    name = PurePosixPath(path).name.lower()
    if name.endswith(TEMPLATE_SUFFIXES):
        return False
    return any(fnmatch.fnmatch(name, pattern) for pattern in SENSITIVE)


def risky(path):
    lowered = path.lower()
    return lowered.startswith(RISK_PREFIXES) or any(word in lowered for word in RISK_WORDS)


def count(root, revisions):
    output = git(root, 'rev-list', '--count', revisions)
    return int(output.strip()) if output and output.strip().isdigit() else None


def inspect(path=None):
    start = Path(path or os.getcwd())
    top = git(start, 'rev-parse', '--show-toplevel')
    if top is None:
        raise ShipError('Run /shipyard inside a Git repository to ship its current changes')
    root = Path(top.strip())
    branch = (git(root, 'rev-parse', '--abbrev-ref', 'HEAD') or 'HEAD').strip()
    remote_head = git(root, 'symbolic-ref', '--quiet', '--short', 'refs/remotes/origin/HEAD')
    default = remote_head.strip().split('/', 1)[-1] if remote_head else None
    upstream = git(root, 'rev-parse', '--abbrev-ref', '--symbolic-full-name', '@{upstream}')
    upstream = upstream.strip() if upstream else None
    if upstream:
        ahead = count(root, f'{upstream}..HEAD')
    elif default:
        ahead = count(root, f'origin/{default}..HEAD')
    else:
        ahead = None
    entries = changes(root)
    paths = [item['path'] for item in entries] + [item['from'] for item in entries if 'from' in item]
    on_default = branch == default if default else branch in DEFAULT_NAMES
    nothing = not entries and not ahead
    return {
        'mode': 'ship',
        'repository': str(root),
        'branch': branch,
        'detached': branch == 'HEAD',
        'default_branch': default,
        'on_default_branch': on_default,
        'upstream': upstream,
        'commits_ahead': ahead,
        'changes': entries,
        'nothing_to_ship': nothing,
        'sensitive_paths': sorted({path for path in paths if sensitive(path)}),
        'high_risk_paths': sorted({path for path in paths if risky(path)}),
        'note': ('Nothing to ship: the working tree is clean and no local commits are ahead.' if nothing else
                 'Read-only report. Follow delivery.md#ship-the-current-changes; path hints do not replace '
                 'reading the diff.'),
    }
