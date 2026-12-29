#!/usr/bin/env python3
"""Parse Shipyard's flat stage flags without evaluating user text as shell code."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import runpy
import shlex
import subprocess
import sys


TARGETS = runpy.run_path(str(Path(__file__).with_name('stage_registry.py')))['TARGETS']
CONTEXT = {'client', 'project', 'user_config', 'trust_project', 'no_project_settings'}


class CommandError(ValueError):
    pass


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise CommandError(message)


class Once(argparse.Action):
    def __call__(self, parser, namespace, values, option_string=None):
        seen = getattr(namespace, '_seen_options', set())
        if option_string in seen:
            raise CommandError(f'Duplicate option: {option_string}')
        seen.add(option_string)
        namespace._seen_options = seen
        setattr(namespace, self.dest, True if self.nargs == 0 else values)


def parser():
    result = Parser(
        description='Plan and deliver work with Shipyard. Most tasks need no custom settings.',
        usage='%(prog)s [--init [--dry-run] | --dry-run | --config | --help | ADVANCED OPTIONS]',
        epilog='No arguments prepare the plan for a bare Shipyard delivery request. '
               'Use --dry-run to inspect the plan without delivery.',
        allow_abbrev=False,
    )
    everyday = result.add_argument_group('Everyday commands')
    everyday.add_argument('--init', action=Once, nargs=0, default=False,
                          help='Create or refresh the current project profile')
    everyday.add_argument('--dry-run', dest='preview', action=Once, nargs=0, default=False,
                          help='Preview delivery when used alone, or preview a supported operation')
    everyday.add_argument('--config', action=Once, nargs=0, default=False,
                          help='Show active stage settings and their sources without changing them')
    everyday.add_argument('--status', action=Once, nargs=0, default=False,
                          help='Read-only project state: profile, verify guide, branch, dirty files')
    everyday.add_argument('--route', action=Once, metavar='TASK',
                          help='Ask which lane, playbook, and roles fit a task; executes nothing')
    everyday.add_argument('--lane', action=Once, choices=('fast', 'standard', 'high-risk'),
                          help='Fix the lane for this task instead of inferring it')
    everyday.add_argument('--playbook', action=Once, metavar='NAME',
                          help='Fix the playbook for this task (see references/playbooks)')

    models = result.add_argument_group('Advanced: models and scope')
    for target, (stage, role) in TARGETS.items():
        models.add_argument(f'--{target}', action=Once, metavar='MODEL:EFFORT|auto',
                            help=f'Model override for {role} ({stage})')
    scope = models.add_mutually_exclusive_group()
    for option, description in [('user', 'Target personal defaults instead of this project'),
                                ('task', 'Return an override for this task without saving'),
                                ('next', 'Return a one-shot override for the next matching worker')]:
        scope.add_argument(f'--{option}', action=Once, nargs=0, default=False, help=description)
    models.add_argument('--reset', action=Once, metavar='TARGET[,TARGET]|all',
                        help='Remove selected stage overrides')

    operations = result.add_argument_group('Advanced: maintenance previews')
    mode = operations.add_mutually_exclusive_group()
    mode.add_argument('--cleanup', action=Once, nargs=0, default=False,
                      help='Preview cleanup of a merged PR branch; requires --pr')
    mode.add_argument('--preview-role-setup', action=Once, nargs=0, default=False,
                      help='Preview optional native role setup; installs nothing')
    operations.add_argument('--repo', action=Once, metavar='OWNER/REPO', help='Confirm the repository inferred from the cleanup remote')
    operations.add_argument('--pr', action=Once, type=int, help='Merged pull request to check for cleanup')
    operations.add_argument('--remote', action=Once, default='origin', help='Cleanup remote (default: origin)')
    operations.add_argument('--released', action=Once, nargs=0, default=False,
                            help='Assert that no live task owns the branch')
    operations.add_argument('--clients', action=Once, choices=('codex', 'claude', 'both', 'muse'),
                            help='Preview setup for a different client')
    operations.add_argument('--tier', action=Once, choices=('inherit', 'economy', 'balanced', 'deep'),
                            default='inherit', help='Preview an optional next-session preset')

    roles = result.add_argument_group('Advanced: role profiles and MCP')
    personas = roles.add_mutually_exclusive_group()
    personas.add_argument('--personas', action=Once, nargs=0, default=False, help='List profiles and selections')
    personas.add_argument('--persona-show', action=Once, metavar='ROLE', help='Read a role profile')
    personas.add_argument('--persona', action=Once, metavar='ROLE:ID', help='Select a personal role profile')
    personas.add_argument('--persona-create', action=Once, metavar='ID', help='Create a personal Markdown profile')
    personas.add_argument('--persona-reset', action=Once, metavar='ROLE', help='Restore a role default')
    roles.add_argument('--name', action=Once, help='Display name for a new profile')
    roles.add_argument('--traits', action=Once, help='Behavioral traits for a new profile')
    roles.add_argument('--mcp', action=Once, metavar='on|off|status',
                       help='Show or change optional MCP guidance (off by default)')

    # Host context is supplied by the bridge, not user-facing flags.
    result.add_argument('--client', choices=('codex', 'claude'), action=Once, help=argparse.SUPPRESS)
    result.add_argument('--project', type=Path, action=Once, help=argparse.SUPPRESS)
    result.add_argument('--user-config', type=Path, action=Once, help=argparse.SUPPRESS)
    result.add_argument('--trust-project', action=Once, nargs=0, default=False, help=argparse.SUPPRESS)
    result.add_argument('--no-project-settings', action=Once, nargs=0, default=False, help=argparse.SUPPRESS)
    return result


def literal_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise CommandError(f'Duplicate input key: {key}')
        result[key] = value
    return result


def bridge(text):
    data = json.loads(text, object_pairs_hook=literal_object)
    if not isinstance(data, dict) or set(data) - (CONTEXT | {'arguments'}):
        raise CommandError('Input must contain arguments and recognized host context only')
    if not isinstance(data.get('arguments'), str):
        raise CommandError('Input arguments must be a string')
    for key in CONTEXT:
        if key not in data:
            continue
        expected = bool if key in ('trust_project', 'no_project_settings') else str
        if type(data[key]) is not expected:
            raise CommandError(f'Invalid context value: {key}')
        if expected is str and not data[key].strip():
            raise CommandError(f'Empty context value: {key}')
    if 'client' in data and data['client'] not in ('codex', 'claude'):
        raise CommandError('Unknown host client')
    raw = data['arguments']
    if not raw.strip():
        return context_flags(data), None
    web = raw.split(None, 1)[0] == 'web'
    if not raw.lstrip().startswith('--') and not web:
        return None, raw
    arguments = shlex.split(raw)
    private = {f'--{key.replace("_", "-")}' for key in CONTEXT}
    if any(token.split('=', 1)[0] in private or token == '--input-json' for token in arguments):
        raise CommandError('Host context must be provided by the bridge, not embedded in skill arguments')
    if web:
        return ['web', *context_flags(data), *arguments[1:]], None
    return [*context_flags(data), *arguments], None


def context_flags(data):
    flags = []
    for key in sorted(CONTEXT):
        if key in data:
            flag = f'--{key.replace("_", "-")}'
            if isinstance(data[key], bool):
                if data[key]:
                    flags.append(flag)
            else:
                flags.extend([flag, data[key]])
    return flags


def ship(path, *, dry_run=False):
    spec = importlib.util.spec_from_file_location('shipyard_ship_changes', Path(__file__).with_name('ship_changes.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.inspect(path, dry_run=dry_run)



def operation_preview(args, cwd, options, host_only):
    path = args.project or cwd or Path.cwd()
    if args.cleanup:
        allowed = {'--cleanup', '--dry-run', '--repo', '--pr', '--remote', '--released'}
        if options - (host_only | allowed) or args.pr is None:
            raise CommandError('--cleanup requires --pr NUMBER; --repo is optional for preview')
        module = runpy.run_path(str(Path(__file__).with_name('cleanup_merged.py')))
        try:
            result = module['cleanup'](
                args.repo, args.pr, remote=args.remote, apply=False, released=args.released,
                execute=lambda argv: module['run'](argv, cwd=path),
            )
        except (module['CleanupError'], KeyError, AttributeError) as exc:
            raise CommandError(str(exc)) from exc
        return {'mode': 'cleanup_dry_run', 'dry_run': True,
                'release_confirmed': args.released, 'result': result}
    if options - (host_only | {'--preview-role-setup', '--dry-run', '--clients', '--tier'}):
        raise CommandError('--preview-role-setup accepts only --clients, --tier, and --dry-run')
    module = runpy.run_path(str(Path(__file__).with_name('install_clients.py')))
    client = args.clients or args.client or 'both'
    try:
        changes = module['install'](Path(__file__).resolve().parents[1], Path.home(),
                                    client=client, apply=False, tier=args.tier)
    except module['InstallError'] as exc:
        raise CommandError(str(exc)) from exc
    return {'mode': 'install_dry_run', 'dry_run': True, 'client': client, 'changes': changes}

def web(argv, cwd=None):
    """Validate `/shipyard web` and tell the host how to start the page (web.md)."""
    command = Parser(prog='shipyard web', allow_abbrev=False)
    command.add_argument('--port', type=int, default=8787, action=Once)
    command.add_argument('--snapshot', nargs=0, default=False, action=Once,
                         help='Write a static, read-only page instead of starting the live server')
    command.add_argument('--live', nargs=0, default=False, action=Once,
                         help='Start the live server even in a cloud session')
    for key in sorted(CONTEXT):
        flag = f'--{key.replace("_", "-")}'
        if key in ('trust_project', 'no_project_settings'):
            command.add_argument(flag, nargs=0, default=False, action=Once, help=argparse.SUPPRESS)
        else:
            command.add_argument(flag, action=Once, help=argparse.SUPPRESS)
    args = command.parse_args(argv)
    if args.snapshot and args.live:
        raise CommandError('Choose --snapshot or --live, not both')
    if not 0 <= args.port <= 65535:
        raise CommandError('--port must be between 0 and 65535')
    start = Path(args.project or cwd or Path.cwd())
    top = subprocess.run(['git', '-C', str(start), 'rev-parse', '--show-toplevel'],
                         capture_output=True, text=True)
    project = Path(top.stdout.strip()) if top.returncode == 0 else start
    cloud = os.environ.get('CLAUDE_CODE_REMOTE', '').lower() == 'true'
    view = 'snapshot' if args.snapshot or (cloud and not args.live) else 'live'
    script = str(Path(__file__).with_name('web.py'))
    snapshot = str(project / '.shipyard/shipyard-run.html')
    return {
        'mode': 'web', 'view': view, 'cloud': cloud, 'project': str(project),
        'live_command': [sys.executable or 'python3', script, '--project', str(project), '--port', str(args.port)],
        'snapshot_command': [sys.executable or 'python3', script, '--project', str(project), '--snapshot', snapshot],
        'snapshot_path': snapshot,
        'note': 'Follow web.md: run live_command in the background and give the user the printed url, '
                'or run snapshot_command and publish or attach the file.',
    }


def mcp_module():
    spec = importlib.util.spec_from_file_location('shipyard_mcp_frontend', Path(__file__).with_name('mcp_settings.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def mcp(argv, cwd=None, module=None):
    """`/shipyard --mcp on|off|status`: the optional MCP switch (configuration.md#mcp-switch)."""
    command = Parser(prog='shipyard --mcp', allow_abbrev=False)
    command.add_argument('--mcp', choices=('on', 'off', 'status'), required=True, action=Once)
    command.add_argument('--capabilities', action=Once, metavar='LIST|all',
                         help='Comma-separated capabilities to allow when on, or all')
    command.add_argument('--save', choices=('project', 'user'), action=Once,
                         help='Persist the switch instead of applying it to this round only')
    command.add_argument('--dry-run', dest='preview', nargs=0, default=False, action=Once,
                         help='Validate a save without writing')
    for key in sorted(CONTEXT):
        flag = f'--{key.replace("_", "-")}'
        if key in ('trust_project', 'no_project_settings'):
            command.add_argument(flag, nargs=0, default=False, action=Once, help=argparse.SUPPRESS)
        else:
            command.add_argument(flag, action=Once, help=argparse.SUPPRESS)
    if '--help' in argv:
        return {'mode': 'help', 'text': command.format_help()}
    args = command.parse_args(argv)
    if args.mcp == 'status' and (args.capabilities is not None or args.save or args.preview):
        raise CommandError('--mcp status takes no other option')
    if args.mcp == 'off' and args.capabilities is not None:
        raise CommandError('--capabilities applies only with --mcp on')
    if args.preview and not args.save:
        raise CommandError('--dry-run applies only with --save')
    module = module or mcp_module()
    # Same trust rules as `--config`: the host's established Git root counts unless saving personally.
    context = {'project': args.project, 'user_config': args.user_config,
               'no_project': args.no_project_settings or args.save == 'user',
               'trust_project': args.trust_project or args.save != 'user', 'cwd': cwd}
    values = {} if args.mcp == 'status' else {'mcp': args.mcp}
    if args.capabilities is not None:
        values['capabilities'] = args.capabilities
    if args.mcp == 'status':
        return {'mode': 'mcp_status', **module.resolve(**context)}
    if args.save is None:
        return {'mode': 'mcp_round_intent', 'record': True,
                'note': 'Applies to this round only: record it in the coordinator task record and in the round note.',
                **module.resolve(request=values, **context)}
    scope = 'user' if args.save == 'user' else 'project'
    return {'mode': 'mcp_settings', 'preview': args.preview,
            **module.save(scope, values, apply=not args.preview, **context)}


LANES = ('fast', 'standard', 'high-risk')


def playbook_names():
    directory = Path(__file__).resolve().parents[1] / 'references' / 'playbooks'
    return sorted(path.stem for path in directory.glob('*.md') if path.stem != 'README')


def route_intent(args):
    if args.playbook is not None and args.playbook not in playbook_names():
        raise CommandError(
            f"Unknown playbook: {args.playbook}. Choose one of: {', '.join(playbook_names())}")
    return {'mode': 'route_intent', 'record': True,
            'lane': args.lane, 'playbook': args.playbook,
            'note': 'Record the fixed lane/playbook in the ticket record; it applies to this '
                    'task only and saves no setting. A fixed lane still pays its gates.'}


def status(args, cwd):
    start = Path(args.project or cwd or Path.cwd())
    top = subprocess.run(['git', '-C', str(start), 'rev-parse', '--show-toplevel'],
                         capture_output=True, text=True)
    project = Path(top.stdout.strip()) if top.returncode == 0 else start
    state = {'mode': 'status', 'project': str(project),
             'profile': (project / '.shipyard/project.json').is_file(),
             'verify_guide': (project / '.shipyard/verify.md').is_file(),
             'branch': None, 'dirty_files': None}
    if top.returncode == 0:
        branch = subprocess.run(['git', '-C', str(project), 'branch', '--show-current'],
                                capture_output=True, text=True)
        state['branch'] = branch.stdout.strip() or None
        dirty = subprocess.run(['git', '-C', str(project), 'status', '--porcelain'],
                               capture_output=True, text=True)
        state['dirty_files'] = len(dirty.stdout.splitlines()) if dirty.returncode == 0 else None
    return state


def assignment(value):
    if value == 'auto':
        return {'tier': 'auto'}
    model, separator, effort = value.rpartition(':')
    if not separator or not model.strip() or not effort.strip() or model != model.strip() or effort != effort.strip():
        raise CommandError('Expected MODEL:EFFORT or auto')
    return {'model': model, 'effort': effort}


def backend_module():
    spec = importlib.util.spec_from_file_location('shipyard_settings_frontend', Path(__file__).with_name('model_settings.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def summary(target, resolved):
    stage, role = TARGETS[target]
    return {'target': target, 'stage': stage, 'agent': role,
            'preferences': resolved['values'],
            'sources': {key: value['layer'] for key, value in resolved['sources'].items()},
            'policy_path': resolved['policy_path'], 'warnings': resolved['warnings']}


def handle(argv, *, backend=None, cwd=None, input_text=None):
    argv = list(argv)
    if argv == ['--input-json']:
        argv, natural = bridge(sys.stdin.read() if input_text is None else input_text)
        if natural is not None:
            return {'mode': 'natural', 'text': natural}
    elif '--input-json' in argv:
        raise CommandError('--input-json must be the only outer option')
    if not argv:
        return ship(cwd)
    if argv[0] == 'web':
        return web(argv[1:], cwd)
    if any(token == '--mcp' or token.startswith('--mcp=') for token in argv):
        return mcp(argv, cwd)
    if not argv[0].startswith('--'):
        return {'mode': 'natural', 'text': ' '.join(argv)}
    command = parser()
    if '--help' in argv:
        return {'mode': 'help', 'text': command.format_help()}
    args = command.parse_args(argv)
    host_only = {f'--{key.replace("_", "-")}' for key in CONTEXT}
    if getattr(args, '_seen_options', set()) <= host_only:
        return ship(args.project or cwd)
    options = args._seen_options
    public_options = options - host_only
    if public_options == {'--dry-run'}:
        return ship(args.project or cwd, dry_run=True)
    if args.cleanup or args.preview_role_setup:
        return operation_preview(args, cwd, options, host_only)
    if args.status or args.route is not None or args.lane or args.playbook:
        chosen = [name for name, present in
                  (('--status', args.status), ('--route', args.route is not None),
                   ('--lane/--playbook', bool(args.lane or args.playbook))) if present]
        if len(chosen) > 1:
            raise CommandError(f"Choose one of --status, --route, or --lane/--playbook; got {' and '.join(chosen)}")
        allowed = host_only | {'--status', '--route', '--lane', '--playbook'}
        if options - allowed:
            raise CommandError('--status, --route, --lane, and --playbook take no other options')
        if args.status:
            return status(args, cwd)
        if args.route is not None:
            if not args.route.strip():
                raise CommandError('--route needs the task text')
            return {'mode': 'route_question', 'record': False, 'task': args.route,
                    'note': 'Answer from references/routing.md: lane, playbook, roles, and '
                            'model tiers. A route question executes nothing.'}
        return route_intent(args)
    if public_options & {'--repo', '--pr', '--remote', '--released', '--clients', '--tier'}:
        raise CommandError('Operation options require --cleanup or --preview-role-setup')
    if args.init:
        allowed = {'--init', '--dry-run', '--client', '--project', '--trust-project'}
        if args._seen_options - allowed:
            raise CommandError('--init accepts only --dry-run and host project context')
        initialize = runpy.run_path(str(Path(__file__).with_name('project_init.py')))['initialization']
        return initialize(args.project or cwd or Path.cwd(), dry_run=args.preview)
    if any((args.personas, args.persona_show, args.persona, args.persona_create,
            args.persona_reset, args.name is not None, args.traits is not None)):
        spec = importlib.util.spec_from_file_location('shipyard_personas', Path(__file__).with_name('persona_settings.py'))
        personas = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(personas)
        return personas.handle(args)
    operations, names = [], []
    for target, (stage, role) in TARGETS.items():
        value = getattr(args, target.replace('-', '_'))
        if value is not None:
            operations.append({'action': 'set', 'stage': stage, 'role': role, 'values': assignment(value)})
            names.append(target)
    if args.reset is not None:
        resets = list(TARGETS) if args.reset == 'all' else args.reset.split(',')
        if not resets or len(resets) != len(set(resets)) or any(target not in TARGETS for target in resets):
            raise CommandError('Reset requires unique registered targets or all')
        if set(names) & set(resets):
            raise CommandError('A target cannot be assigned and reset in one command')
        for target in resets:
            stage, role = TARGETS[target]
            operations.append({'action': 'reset', 'stage': stage, 'role': role})
            names.append(target)
    if args.config and (operations or args.preview):
        raise CommandError('--config cannot be mixed with changes or --dry-run')
    if not args.config and not operations:
        raise CommandError('Specify a stage assignment, --config, --reset, or --help')
    if args.next and sum(operation['action'] == 'set' for operation in operations) > 1:
        raise CommandError('--next accepts only one stage assignment')
    if args.client is None:
        raise CommandError('The host must provide the active client')
    backend = backend or backend_module()
    context = {'project': args.project, 'user_config': args.user_config,
               'no_project': args.no_project_settings or args.user,
               'trust_project': args.trust_project or not args.user, 'cwd': cwd}
    if args.task or args.next:
        mode = 'task' if args.task else 'next'
        if args.config:
            return {'mode': f'{mode}_status_intent', 'client': args.client,
                    'note': 'Read pending overrides from the coordinator task record; no override is consumed.'}
        targets = []
        for target, operation in zip(names, operations):
            if operation['action'] == 'set':
                resolved = backend.resolve(args.client, operation['role'], stage=operation['stage'],
                                           overrides=operation['values'], **context)
                targets.append(summary(target, resolved))
        return {'mode': f'{mode}_override_intent', 'client': args.client,
                'record': not args.preview, 'operations': operations, 'targets': targets,
                'effective_model': None, 'effective_effort': None}
    scope = 'user' if args.user else 'project'
    if args.config:
        targets = [summary(target, backend.resolve(args.client, role, stage=stage, **context))
                   for target, (stage, role) in TARGETS.items()]
        try:
            switch = mcp_module().resolve(**{key: context[key] for key in ('project', 'user_config', 'no_project', 'trust_project', 'cwd')})['line']
        except ValueError as error:
            switch = f'MCP: unreadable ({error})'
        return {'mode': 'config', 'scope': scope, 'client': args.client, 'targets': targets,
                'mcp': switch, 'effective_model': None, 'effective_effort': None}
    batch = backend.configure_batch(args.client, scope, operations, apply=not args.preview, **context)
    return {'mode': 'settings', 'scope': scope, 'client': args.client,
            'applied': batch['applied'], 'preview': args.preview,
            'settings_path': batch['settings_path'], 'backup': batch['backup'],
            'targets': [summary(target, resolved) for target, resolved in zip(names, batch['results'])],
            'effective_model': None, 'effective_effort': None}


def main():
    try:
        result = handle(sys.argv[1:])
        print(result['text'] if result['mode'] == 'help' else json.dumps(result, indent=2))
    except (ValueError, OSError, TypeError, subprocess.SubprocessError) as error:
        print(f'Shipyard arguments rejected: {error}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
