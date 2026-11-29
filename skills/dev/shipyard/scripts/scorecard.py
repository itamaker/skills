#!/usr/bin/env python3
"""Record per-role outcomes each round and apply Shipyard's fixed replacement thresholds.

Usage (JSON on stdin for --record):
  scorecard.py --project DIR --record [--preview]
  scorecard.py --project DIR --report
"""

import argparse
import json
import os
from pathlib import Path
import runpy
import sys


ROLES = runpy.run_path(str(Path(__file__).with_name('stage_registry.py')))['ROLES']
REVIEWS = ('approve', 'approve-with-conditions', 'request-changes')
FIELDS = {'round', 'ticket', 'role', 'profile', 'first_pass', 'review', 'rework_rounds',
          'repeated_finding', 'escaped_defect', 'note'}
REQUIRED = {'round', 'ticket', 'role', 'first_pass', 'rework_rounds', 'repeated_finding', 'escaped_defect'}
WINDOW = 5           # most recent records per role that count
FLOOR = 60           # average score below this triggers action
MIN_FOR_AVERAGE = 3  # the average applies only once a role has this many records
REWORK_LIMIT = 2     # the same finding needing this many rework rounds triggers action


def score(record):
    """100 for a clean first pass; deductions for each objective miss."""
    value = 100
    if not record['first_pass']:
        value -= 25
    if record.get('review') == 'request-changes':
        value -= 15
    value -= 10 * min(record['rework_rounds'], 3)
    if record['repeated_finding']:
        value -= 20
    if record['escaped_defect']:
        value -= 50
    return max(0, value)


def validate(record):
    if not isinstance(record, dict):
        raise ValueError('Each record must be a JSON object')
    unknown, missing = set(record) - FIELDS, REQUIRED - set(record)
    if unknown or missing:
        raise ValueError(f'Unknown fields {sorted(unknown)} or missing fields {sorted(missing)}')
    if record['role'] not in ROLES:
        raise ValueError(f"Unknown role: {record['role']}")
    for key in ('round', 'ticket'):
        if not isinstance(record[key], (str, int)) or isinstance(record[key], bool) or not str(record[key]).strip():
            raise ValueError(f'{key} must be a non-empty string or number')
    for key in ('first_pass', 'repeated_finding', 'escaped_defect'):
        if type(record[key]) is not bool:
            raise ValueError(f'{key} must be true or false')
    if type(record['rework_rounds']) is not int or record['rework_rounds'] < 0:
        raise ValueError('rework_rounds must be a non-negative integer')
    if record.get('review') not in (None, *REVIEWS):
        raise ValueError(f'review must be one of {REVIEWS} or null')
    for key in ('profile', 'note'):
        if key in record and not isinstance(record[key], str):
            raise ValueError(f'{key} must be a string')
    return {**record, 'score': score(record)}


def path_for(project):
    return Path(project) / '.shipyard/scorecard.jsonl'


def load(project):
    target = path_for(project)
    if not target.exists():
        return []
    if target.is_symlink():
        raise ValueError('Refusing a symlinked scorecard')
    records = []
    for number, line in enumerate(target.read_text().splitlines(), 1):
        if line.strip():
            try:
                records.append(validate({key: value for key, value in json.loads(line).items() if key != 'score'}))
            except (ValueError, AttributeError) as error:
                raise ValueError(f'{target}:{number}: {error}') from error
    return records


def record(project, payload, preview=False):
    items = payload if isinstance(payload, list) else [payload]
    if not items:
        raise ValueError('Nothing to record')
    checked = [validate(item) for item in items]
    target = path_for(project)
    if not preview:
        target.parent.mkdir(parents=True, exist_ok=True)
        if target.is_symlink():
            raise ValueError('Refusing a symlinked scorecard')
        descriptor = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
        with os.fdopen(descriptor, 'a') as handle:
            handle.write(''.join(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n' for item in checked))
    return {'mode': 'scorecard_record', 'applied': not preview, 'path': str(target), 'records': checked}


def evaluate(records):
    """Apply the fixed thresholds to each role's most recent records."""
    roles = {}
    for role in ROLES:
        recent = [item for item in records if item['role'] == role][-WINDOW:]
        if not recent:
            continue
        average = round(sum(item['score'] for item in recent) / len(recent))
        reasons = []
        for item in recent:
            if item['escaped_defect']:
                reasons.append(f"defect escaped on ticket {item['ticket']} (round {item['round']})")
            if item['repeated_finding'] and item['rework_rounds'] >= REWORK_LIMIT:
                reasons.append(f"same finding reworked {item['rework_rounds']} times on ticket {item['ticket']}")
        if len(recent) >= MIN_FOR_AVERAGE and average < FLOOR:
            reasons.append(f'average score {average} below {FLOOR} over the last {len(recent)} records')
        if not reasons:
            action = 'keep'
        elif len(reasons) == 1:
            action = 'escalate'
        else:
            action = 'take-over'
        roles[role] = {'records': len(recent), 'average': average, 'latest': recent[-1]['score'],
                       'action': action, 'reasons': reasons}
    return roles


def report(project):
    return {'mode': 'scorecard_report', 'path': str(path_for(project)), 'window': WINDOW,
            'floor': FLOOR, 'roles': evaluate(load(project))}


def main(argv=None, stdin=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--project', required=True, type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--record', action='store_true')
    action.add_argument('--report', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.record:
            result = record(args.project, json.loads((stdin or sys.stdin).read()), preview=args.preview)
        else:
            if args.preview:
                raise ValueError('--preview applies only to --record')
            result = report(args.project)
    except (ValueError, OSError) as error:
        print(f'Scorecard rejected: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
