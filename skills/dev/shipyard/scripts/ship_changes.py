#!/usr/bin/env python3
"""Build the shared, read-only plan for bare /shipyard and its dry run."""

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
                            text=True, env=environment, timeout=15)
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
    head_result = git(root, 'rev-parse', '--verify', 'HEAD^{commit}')
    base_result = git(root, 'rev-parse', '--verify', f'{baseline}^{{commit}}') if baseline else None
    head = head_result.strip() if head_result else None
    base = base_result.strip() if base_result else None
    ahead = count(root, f'{base}..{head}') if base and head else None
    entries = changes(root)
    on_default = branch == default if default else branch in DEFAULT_NAMES
    return plan(root, {
        'repository': str(root),
        'branch': branch,
        'detached': branch == 'HEAD',
        'default_branch': default,
        'upstream': upstream,
        'comparison_ref': baseline,
        'head_revision': head,
        'base_revision': base,
        'commits_ahead': ahead,
        'changes': entries,
        'on_default_branch': on_default,
    }, dry_run=dry_run)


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


def names(output):
    return None if output is None else sorted(set(output.split('\0')) - {''})


def plan(root, report, *, dry_run):
    ahead = report['commits_ahead']
    committed = history = [] if ahead == 0 else None
    if ahead:
        base, head = report['base_revision'], report['head_revision']
        common = git(root, 'merge-base', base, head)
        if common:
            committed = names(git(root, 'diff', '--no-ext-diff', '--no-textconv', '--no-renames',
                                  '--name-only', '-z', common.strip(), head, '--'))
            history = names(git(root, 'log', '-m', '--format=', '--no-ext-diff', '--no-textconv',
                                '--name-only', '--no-renames', '-z', f'{base}..{head}', '--'))
    tree_paths = sorted({path for entry in report['changes']
                         for path in (entry['path'], entry.get('from')) if path})
    final_scope = sorted(set(tree_paths) | set(committed or ()))
    review_paths = sorted(set(final_scope) | set(history or ()))
    sensitive_paths = [path for path in review_paths if sensitive(path)]
    high_risk_paths = [path for path in review_paths if risky(path)]
    if sensitive_paths or high_risk_paths:
        lane = 'high_risk_candidate'
    elif committed is None or (ahead and not final_scope):
        lane = 'undetermined'
    elif not final_scope:
        lane = None
    elif len(final_scope) <= 5 and all(PurePosixPath(path).suffix.lower() in ('.md', '.rst')
                                      for path in final_scope):
        lane = 'fast_candidate'
    else:
        lane = 'standard_candidate'
    blockers = []
    if committed is None or history is None:
        blockers.append('A complete local comparison is unavailable; committed changes are unknown.')
    if ahead and committed == [] and not tree_paths:
        blockers.append('Unpushed commits have no net file changes; review their history before publishing.')
    if sensitive_paths:
        blockers.append('Review and exclude sensitive files or history before publishing.')
    if any(entry['status'] in UNMERGED for entry in report['changes']):
        blockers.append('Resolve unmerged files before publishing.')
    known_empty = not tree_paths and ahead == 0
    return {
        **report, 'mode': 'ship_dry_run' if dry_run else 'ship',
        'dry_run': dry_run, 'nothing_to_ship': known_empty,
        'working_tree_paths': tree_paths, 'committed_paths': committed,
        'commit_history_paths': history, 'paths_to_review': review_paths,
        'sensitive_paths': sensitive_paths, 'high_risk_paths': high_risk_paths,
        'lane_candidate': lane, 'checks': scoped_checks(root, final_scope) if final_scope else [],
        'blockers': blockers,
        'publish_plan': {
            'branch': 'not_applicable' if known_empty else (
                'new_task_branch' if report['on_default_branch'] or report['detached'] else 'current_task_branch'),
            'push_and_draft_pr': 'not_applicable' if known_empty else (
                'blocked' if blockers else 'conditional_on_review_checks_and_authorization'),
            'merge_and_deploy': 'not_evaluated',
        },
        'note': (
            'Nothing to ship: no working tree changes or unpushed commits.' if known_empty else
            'Read-only plan. Check blockers, inspect the diff and commit history, and confirm the lane. '
            'Suggested checks have not run. Stop here if this is a dry run; otherwise follow delivery.md.'
        ),
    }
