#!/usr/bin/env python3
"""Read-only report of what a bare /shipyard would ship from the current repository."""

import fnmatch
import os
from pathlib import Path, PurePosixPath
import runpy
import subprocess


RISK_WORDS = ('migrat', 'auth', 'login', 'session', 'password', 'payment', 'billing',
              'checkout', 'stripe', 'secur', 'permission', 'rbac', 'oauth', 'token')
RISK_PREFIXES = ('.github/workflows/',)
SENSITIVE = ('.env', '.env.*', '*.pem', '*.key', '*.p12', '*.pfx', 'id_rsa*', 'id_ed25519*',
             '*credential*', 'secrets.*', '*.keystore', '.npmrc', '.pypirc')
TEMPLATE_SUFFIXES = ('.example', '.sample', '.template', '.dist')
DEFAULT_NAMES = ('main', 'master', 'trunk', 'develop')
UNMERGED = {'DD', 'AU', 'UD', 'UA', 'DU', 'AA', 'UU'}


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


def inspect(path=None, *, dry_run=False):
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
    baseline = upstream or (f'origin/{default}' if default else None)
    ahead = count(root, f'{baseline}..HEAD') if baseline else None
    entries = changes(root)
    paths = [item['path'] for item in entries] + [item['from'] for item in entries if 'from' in item]
    on_default = branch == default if default else branch in DEFAULT_NAMES
    nothing = not entries and not ahead
    report = {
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


    return plan(root, report, baseline) if dry_run else report


def scoped_checks(root, paths):
    """Recommend only checks whose manifest scope contains a changed path."""
    inventory = runpy.run_path(str(Path(__file__).with_name('project_init.py')))['inventory'](root)
    selected = []
    for check in inventory['checks']:
        directory = check['directory']
        matching = [path for path in paths if directory == '.' or
                    PurePosixPath(directory) in PurePosixPath(path).parents]
        if matching:
            selected.append({**check, 'status': 'not_run', 'matched_paths': matching[:8]})
    return selected


def plan(root, report, baseline):
    ahead = report['commits_ahead']
    committed = [] if ahead == 0 else None
    if baseline and ahead:
        base = git(root, 'merge-base', baseline, 'HEAD')
        if base:
            output = git(root, 'diff', '--no-ext-diff', '--no-textconv', '--no-renames',
                         '--name-only', '-z', base.strip(), 'HEAD', '--')
            if output is not None:
                committed = sorted(set(output.split('\0')) - {''})
    paths = sorted({path for entry in report['changes']
                    for path in (entry['path'], entry.get('from')) if path} | set(committed or ()))
    sensitive_paths = [path for path in paths if sensitive(path)]
    high_risk_paths = [path for path in paths if risky(path)]
    if sensitive_paths or high_risk_paths:
        lane = 'high_risk_candidate'
    elif committed is None:
        lane = 'undetermined'
    elif not paths:
        lane = None
    elif len(paths) <= 5 and all(PurePosixPath(path).suffix.lower() in ('.md', '.rst') for path in paths):
        lane = 'fast_candidate'
    else:
        lane = 'standard_candidate'
    blockers = []
    if committed is None:
        blockers.append('No comparable local upstream or default ref; committed changes are unknown.')
    if sensitive_paths:
        blockers.append('Review and exclude sensitive files before publishing.')
    if any(entry['status'] in UNMERGED for entry in report['changes']):
        blockers.append('Resolve unmerged files before publishing.')
    known_empty = not paths and committed == []
    return {
        **report, 'mode': 'ship_dry_run', 'dry_run': True, 'nothing_to_ship': known_empty,
        'committed_paths': committed, 'paths_to_review': paths,
        'sensitive_paths': sensitive_paths, 'high_risk_paths': high_risk_paths,
        'lane_candidate': lane, 'checks': scoped_checks(root, paths) if paths else [],
        'blockers': blockers,
        'publish_plan': {
            'branch': 'not_applicable' if known_empty else (
                'new_task_branch' if report['on_default_branch'] or report['detached'] else 'current_task_branch'),
            'push_and_draft_pr': 'not_applicable' if known_empty else (
                'blocked' if blockers else 'conditional_on_review_checks_and_authorization'),
            'merge_and_deploy': 'not_evaluated',
        },
        'note': ('Read-only plan. Inspect the diff before fixing the lane or scope. '
                 'Suggested checks are not executed; this command never commits, pushes, opens a PR, merges, or deploys.'),
    }
