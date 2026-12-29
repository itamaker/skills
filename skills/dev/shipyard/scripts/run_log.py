#!/usr/bin/env python3
"""Shipyard's live run log and the page's command queue.

The coordinator appends what happens (rounds, tickets, role steps) to
`.shipyard/events.jsonl`; `/shipyard web` reads it. The page appends the user's
clicks (skip, deliver now, pause...) to `.shipyard/commands.jsonl`; every
`--emit` returns the commands the coordinator has not yet answered.

Usage (JSON on stdin for --emit):
  run_log.py --project DIR --emit
  run_log.py --project DIR --state
  run_log.py --project DIR --pending
"""

import argparse
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import runpy
import sys
import uuid


REGISTRY = runpy.run_path(str(Path(__file__).with_name('stage_registry.py')))
ROLES = REGISTRY['ROLES']
# Columns of the flow chart, left to right. The coordinator has its own column.
STAGES = ('coordinate', *REGISTRY['STAGES'])
ROLE_STAGE = {'chief-of-staff': 'coordinate'}
for _stage, _role in REGISTRY['TARGETS'].values():
    ROLE_STAGE.setdefault(_role, _stage)

LANES = ('fast', 'standard', 'high-risk')


def playbooks():
    directory = Path(__file__).resolve().parents[1] / 'references' / 'playbooks'
    return sorted(path.stem for path in directory.glob('*.md') if path.stem != 'README')
# Gates a lane requires (SKILL.md#lanes). The page cannot skip these.
REQUIRED = {
    'fast': ('chief-of-staff',),
    'standard': ('chief-of-staff', 'code-advisor'),
    'high-risk': ('chief-of-staff', 'architecture-advisor', 'code-advisor', 'verify-worker'),
}
STATUS = {
    'round': ('running', 'paused', 'waiting-user', 'blocked', 'done'),
    'ticket': ('queued', 'running', 'waiting-user', 'blocked', 'done', 'dropped'),
    'step': ('queued', 'running', 'passed', 'failed', 'blocked', 'skipped'),
    'command': ('applied', 'refused'),
}
FIELDS = {
    'round': {'kind', 'round', 'status', 'title', 'note', 'ts'},
    'ticket': {'kind', 'round', 'ticket', 'status', 'lane', 'playbook', 'title', 'note', 'pr', 'ts'},
    'step': {'kind', 'round', 'ticket', 'role', 'stage', 'status', 'model', 'note', 'pr', 'ts'},
    'command': {'kind', 'id', 'status', 'note', 'ts'},
}
REQUIRED_FIELDS = {
    'round': {'round', 'status'},
    'ticket': {'round', 'ticket', 'status'},
    'step': {'round', 'ticket', 'role', 'status'},
    'command': {'id', 'status'},
}
COMMANDS = ('pause', 'resume', 'skip', 'rerun', 'deliver-now', 'note')
COMMAND_NEEDS = {'skip': ('ticket', 'role'), 'rerun': ('ticket', 'role'), 'deliver-now': ('ticket',),
                 'note': ('text',), 'pause': (), 'resume': ()}
TEXT_LIMIT = 500
RECENT = 40
IGNORE = 'events.jsonl\ncommands.jsonl\nshipyard-run.html\n.gitignore\n'


def now():
    return datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')


def text(value, key, limit=TEXT_LIMIT):
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).strip():
        raise ValueError(f'{key} must be a non-empty string or number')
    value = str(value).strip()
    if len(value) > limit:
        raise ValueError(f'{key} is longer than {limit} characters')
    return value


def validate(event):
    if not isinstance(event, dict):
        raise ValueError('Each event must be a JSON object')
    kind = event.get('kind')
    if kind not in FIELDS:
        raise ValueError(f'kind must be one of {tuple(FIELDS)}')
    unknown, missing = set(event) - FIELDS[kind], REQUIRED_FIELDS[kind] - set(event)
    if unknown or missing:
        raise ValueError(f'{kind}: unknown fields {sorted(unknown)} or missing fields {sorted(missing)}')
    clean = {'kind': kind}
    for key, value in event.items():
        if key != 'kind':
            clean[key] = text(value, key, 64 if key in ('round', 'ticket', 'id', 'ts') else TEXT_LIMIT)
    if clean['status'] not in STATUS[kind]:
        raise ValueError(f'{kind} status must be one of {STATUS[kind]}')
    if kind == 'ticket' and 'lane' in clean and clean['lane'] not in LANES:
        raise ValueError(f'lane must be one of {LANES}')
    if kind == 'ticket' and 'playbook' in clean and clean['playbook'] not in playbooks():
        raise ValueError(f"playbook must be one of {playbooks()}")
    if kind == 'step':
        role = clean['role'].replace('_', '-')
        if role not in ROLES:
            raise ValueError(f'Unknown role: {clean["role"]}')
        clean['role'] = role
        clean.setdefault('stage', ROLE_STAGE[role])
        if clean['stage'] not in STAGES:
            raise ValueError(f'stage must be one of {STAGES}')
    if 'pr' in clean and not clean['pr'].startswith(('https://', '#')) and not clean['pr'].isdigit():
        raise ValueError('pr must be an https link, a number or #number')
    clean.setdefault('ts', now())
    return clean


def directory(project):
    return Path(project) / '.shipyard'


def safe_path(project, name):
    target = directory(project) / name
    if directory(project).is_symlink() or target.is_symlink():
        raise ValueError(f'Refusing a symlinked {name}')
    return target


def prepare(project):
    folder = directory(project)
    folder.mkdir(parents=True, exist_ok=True)
    ignore = safe_path(project, '.gitignore')
    if not ignore.exists():
        # Runtime files never ship with a bare /shipyard; the file ignores itself too.
        ignore.write_text(IGNORE)
    return folder


def append(project, name, items):
    prepare(project)
    target = safe_path(project, name)
    descriptor = os.open(target, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    with os.fdopen(descriptor, 'a') as handle:
        handle.write(''.join(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n' for item in items))
    return target


def read_lines(project, name):
    target = safe_path(project, name)
    if not target.exists():
        return []
    items = []
    for line in target.read_text(encoding='utf-8', errors='replace').splitlines():
        try:
            value = json.loads(line)
        except ValueError:
            continue  # a torn last line while another process writes; skip it
        if isinstance(value, dict):
            items.append(value)
    return items


def load_events(project):
    events = []
    for item in read_lines(project, 'events.jsonl'):
        try:
            events.append(validate(item))
        except ValueError:
            continue
    return events


def load_commands(project):
    return [item for item in read_lines(project, 'commands.jsonl')
            if isinstance(item.get('id'), str) and item.get('command') in COMMANDS]


def fold(events, commands=()):
    """Turn the event log into the state the page draws."""
    rounds, tickets, answers = {}, {}, {}
    paused = False
    for order, event in enumerate(events):
        kind = event['kind']
        if kind == 'round':
            entry = rounds.setdefault(event['round'], {'round': event['round'], 'tickets': []})
            entry.update({key: event[key] for key in ('status', 'title', 'note', 'ts') if key in event})
            paused = event['status'] == 'paused'
            continue
        if kind == 'command':
            answers[event['id']] = {key: event[key] for key in ('status', 'note', 'ts') if key in event}
            continue
        key = f"{event['round']}/{event['ticket']}"
        entry = rounds.setdefault(event['round'], {'round': event['round'], 'status': 'running', 'tickets': []})
        if key not in tickets:
            tickets[key] = {'key': key, 'round': event['round'], 'ticket': event['ticket'],
                            'status': 'queued', 'lane': 'standard', 'steps': {}}
            entry['tickets'].append(key)
        ticket = tickets[key]
        ticket['order'] = order
        if kind == 'ticket':
            ticket.update({name: event[name] for name in ('status', 'lane', 'playbook', 'title', 'note', 'pr', 'ts') if name in event})
        else:
            step = ticket['steps'].setdefault(event['role'], {'role': event['role'], 'runs': 0, 'panel': []})
            if event['status'] == 'running':
                step['runs'] += 1
                step['started'] = event['ts']
                step.pop('ended', None)
            elif event['status'] in ('passed', 'failed', 'blocked', 'skipped'):
                step['ended'] = event['ts']
                if 'model' in event:
                    step['panel'].append({'model': event['model'], 'status': event['status'],
                                           'ts': event['ts']})
            step.update({name: event[name] for name in ('stage', 'status', 'model', 'note', 'pr', 'ts') if name in event})
            ticket['ts'] = event['ts']
            if ticket['status'] == 'queued':
                ticket['status'] = 'running'
    for ticket in tickets.values():
        ticket['required'] = list(REQUIRED[ticket['lane']])
    pending, answered = [], []
    for command in commands:
        if command['id'] in answers:
            answered.append({**command, 'answer': answers[command['id']]})
        else:
            pending.append(command)
    active = [ticket for ticket in tickets.values() if ticket['status'] not in ('done', 'dropped')]
    current = max(active or tickets.values(), key=lambda item: item['order'], default=None)
    return {
        'stages': list(STAGES),
        'roles': {role: ROLE_STAGE[role] for role in ROLES},
        'required': {lane: list(roles) for lane, roles in REQUIRED.items()},
        'rounds': list(rounds.values()),
        'tickets': tickets,
        'current': current['key'] if current else None,
        'paused': paused,
        'recent': events[-RECENT:],
        'pending_commands': pending,
        'answered_commands': answered[-RECENT:],
        'updated': events[-1]['ts'] if events else None,
    }


def state(project):
    return fold(load_events(project), load_commands(project))


def pending(project):
    return state(project)['pending_commands']


def emit(project, payload):
    items = payload if isinstance(payload, list) else [payload]
    if not items:
        raise ValueError('Nothing to emit')
    checked = [validate(item) for item in items]
    target = append(project, 'events.jsonl', checked)
    return {'mode': 'run_log_emit', 'path': str(target), 'events': checked,
            'pending_commands': pending(project)}


def check_command(command, current):
    """Validate a click from the page against the run's state. Returns the stored command."""
    if not isinstance(command, dict) or command.get('command') not in COMMANDS:
        raise ValueError(f'command must be one of {COMMANDS}')
    needs = COMMAND_NEEDS[command['command']]
    allowed = {'command', *needs}
    if set(command) - allowed or any(key not in command for key in needs):
        raise ValueError(f"{command['command']} takes exactly {sorted(needs) or 'no fields'}")
    clean = {'command': command['command']}
    for key in needs:
        clean[key] = text(command[key], key, TEXT_LIMIT if key == 'text' else 64)
    if 'ticket' in clean:
        ticket = current['tickets'].get(clean['ticket'])
        if ticket is None:
            raise ValueError(f"Unknown ticket: {clean['ticket']}")
        if ticket['status'] in ('done', 'dropped'):
            raise ValueError('That ticket is already finished')
    if 'role' in clean:
        if clean['role'] not in ROLES:
            raise ValueError(f"Unknown role: {clean['role']}")
        if clean['command'] == 'skip':
            if clean['role'] in ('chief-of-staff', 'deliver-worker'):
                raise ValueError('The coordinator and delivery cannot be skipped')
            if clean['role'] in ticket['required']:
                raise ValueError(f"{clean['role']} is a required gate in the {ticket['lane']} lane")
    if clean['command'] == 'pause' and current['paused']:
        raise ValueError('The run is already paused')
    if clean['command'] == 'resume' and not current['paused']:
        raise ValueError('The run is not paused')
    clean.update({'id': uuid.uuid4().hex[:12], 'ts': now()})
    return clean


def submit(project, command):
    clean = check_command(command, state(project))
    append(project, 'commands.jsonl', [clean])
    return clean


def main(argv=None, stdin=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--project', required=True, type=Path)
    action = parser.add_mutually_exclusive_group(required=True)
    action.add_argument('--emit', action='store_true')
    action.add_argument('--state', action='store_true')
    action.add_argument('--pending', action='store_true')
    args = parser.parse_args(argv)
    try:
        if args.emit:
            result = emit(args.project, json.loads((stdin or sys.stdin).read()))
        elif args.state:
            result = {'mode': 'run_log_state', **state(args.project)}
        else:
            result = {'mode': 'run_log_pending', 'pending_commands': pending(args.project)}
    except (ValueError, OSError) as error:
        print(f'Run log rejected: {error}', file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
