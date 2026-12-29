#!/usr/bin/env python3
"""Exhaustive statechart checker: deadlock, reachability, invariants.

A spec is JSON:

  {
    "name": "connection",
    "variables": {"retries": [0, 1, 2], "open": [true, false]},
    "initial": {"state": "idle", "vars": {"retries": 0, "open": false}},
    "states": ["idle", "dialing", "open", "closed"],
    "terminal": ["closed"],
    "transitions": [
      {"from": "idle", "event": "dial", "to": "dialing",
       "guard": "retries < 2", "assign": {"retries": "retries + 1"}}
    ],
    "invariants": [
      {"name": "open implies flag", "expr": "state != 'open' or open"}
    ]
  }

Guards, assignments, and invariants are small expressions over the
variables plus `state`. The checker explores every reachable
(state, variables) pair breadth-first and reports deadlocks (a
non-terminal configuration with no enabled transition), unreachable
states, invariant violations with a shortest counterexample path, and
nondeterministic choices (one event enabled twice from one
configuration). Exit status is 1 when any check fails.

This is the lightweight end of formal verification: finite, explicit,
and dependency-free. It proves properties of the model, not of the
code; keep the model honest against the implementation.
"""

import argparse
import ast
import json
from pathlib import Path
import sys
from collections import deque


MAX_CONFIGS = 200_000


class SpecError(ValueError):
    pass


def compile_expr(source, what):
    if not isinstance(source, str) or not source.strip():
        raise SpecError(f'{what} must be a non-empty expression string')
    try:
        tree = ast.parse(source, mode='eval')
    except SyntaxError as error:
        raise SpecError(f'{what} does not parse: {source!r}') from error
    allowed = (ast.Expression, ast.BoolOp, ast.And, ast.Or, ast.UnaryOp, ast.Not,
               ast.USub, ast.Compare, ast.Eq, ast.NotEq, ast.Lt, ast.LtE, ast.Gt,
               ast.GtE, ast.In, ast.NotIn, ast.BinOp, ast.Add, ast.Sub, ast.Mult,
               ast.Mod, ast.Name, ast.Load, ast.Constant, ast.IfExp, ast.Tuple, ast.List)
    for node in ast.walk(tree):
        if not isinstance(node, allowed):
            raise SpecError(f'{what} uses unsupported syntax: {type(node).__name__}')
        if isinstance(node, ast.Name) and node.id.startswith('_'):
            raise SpecError(f'{what} uses a private name: {node.id}')
    return tree


def evaluate(tree, env):
    return eval(compile(tree, '<statechart>', 'eval'), {'__builtins__': {}}, dict(env))


def load_spec(data):
    if not isinstance(data, dict):
        raise SpecError('Spec must be a JSON object')
    states = data.get('states')
    if not isinstance(states, list) or not states or len(set(states)) != len(states):
        raise SpecError('states must be a non-empty list of unique names')
    variables = data.get('variables') or {}
    if not isinstance(variables, dict):
        raise SpecError('variables must be an object of name to value list')
    for name, values in variables.items():
        if not isinstance(values, list) or not values:
            raise SpecError(f'variable {name} needs a non-empty value list')
        for value in values:
            if not isinstance(value, (str, int, float, bool)) or value is None:
                raise SpecError(f'variable {name} values must be JSON scalars')
    initial = data.get('initial') or {}
    if initial.get('state') not in states:
        raise SpecError('initial.state must be one of states')
    init_vars = initial.get('vars') or {}
    if set(init_vars) != set(variables):
        raise SpecError('initial.vars must set exactly the declared variables')
    for name, value in init_vars.items():
        if value not in variables[name]:
            raise SpecError(f'initial value of {name} is outside its domain')
    terminal = data.get('terminal') or []
    if not set(terminal) <= set(states):
        raise SpecError('terminal must name declared states')
    transitions = []
    for index, raw in enumerate(data.get('transitions') or []):
        if not isinstance(raw, dict) or raw.get('from') not in states or raw.get('to') not in states:
            raise SpecError(f'transition {index} needs from/to in states')
        if not isinstance(raw.get('event'), str) or not raw['event'].strip():
            raise SpecError(f'transition {index} needs an event name')
        assign = raw.get('assign') or {}
        if not set(assign) <= set(variables):
            raise SpecError(f'transition {index} assigns an undeclared variable')
        transitions.append({
            'from': raw['from'], 'event': raw['event'], 'to': raw['to'],
            'guard': compile_expr(raw['guard'], f'transition {index} guard') if 'guard' in raw else None,
            'assign': {name: compile_expr(expr, f'transition {index} assign {name}')
                       for name, expr in assign.items()},
        })
    invariants = []
    for index, raw in enumerate(data.get('invariants') or []):
        if not isinstance(raw, dict) or 'expr' not in raw:
            raise SpecError(f'invariant {index} needs an expr')
        invariants.append({'name': raw.get('name') or f'invariant {index}',
                           'expr': compile_expr(raw['expr'], f'invariant {index}')})
    return {'name': data.get('name') or 'statechart', 'states': states,
            'variables': variables, 'initial': initial, 'terminal': set(terminal),
            'transitions': transitions, 'invariants': invariants}


def check(spec):
    names = sorted(spec['variables'])
    domains = {name: spec['variables'][name] for name in names}

    def key(state, values):
        return (state, tuple(values[name] for name in names))

    start_values = dict(spec['initial']['vars'])
    start = key(spec['initial']['state'], start_values)
    parents = {start: None}
    queue = deque([(spec['initial']['state'], start_values)])
    deadlocks, violations, nondeterministic = [], [], []
    seen_states = set()
    while queue:
        state, values = queue.popleft()
        seen_states.add(state)
        env = {'state': state, **values}
        for invariant in spec['invariants']:
            try:
                holds = evaluate(invariant['expr'], env)
            except Exception as error:  # a model bug, reported as a violation
                holds = False
                invariant = {**invariant, 'name': f"{invariant['name']} (error: {error})"}
            if not holds:
                violations.append({'invariant': invariant['name'],
                                   'config': {'state': state, 'vars': dict(values)},
                                   'path': path_to(parents, key(state, values))})
        enabled = {}
        for transition in spec['transitions']:
            if transition['from'] != state:
                continue
            if transition['guard'] is not None and not evaluate(transition['guard'], env):
                continue
            enabled.setdefault(transition['event'], []).append(transition)
        if not enabled and state not in spec['terminal']:
            deadlocks.append({'config': {'state': state, 'vars': dict(values)},
                              'path': path_to(parents, key(state, values))})
        for event, choices in enabled.items():
            if len(choices) > 1:
                nondeterministic.append({'state': state, 'event': event,
                                         'vars': dict(values), 'choices': len(choices)})
            for transition in choices:
                next_values = dict(values)
                for name, expr in transition['assign'].items():
                    value = evaluate(expr, env)
                    if value not in domains[name]:
                        raise SpecError(
                            f"assigning {name}={value!r} leaves its domain {domains[name]}; "
                            'widen the domain or guard the transition')
                    next_values[name] = value
                nxt = key(transition['to'], next_values)
                if nxt not in parents:
                    if len(parents) >= MAX_CONFIGS:
                        raise SpecError(f'more than {MAX_CONFIGS} configurations; '
                                        'shrink the domains or split the model')
                    parents[nxt] = (key(state, values), event)
                    queue.append((transition['to'], next_values))
    unreachable = [state for state in spec['states'] if state not in seen_states]
    return {'name': spec['name'], 'configurations': len(parents),
            'deadlocks': deadlocks, 'violations': violations,
            'unreachable': unreachable, 'nondeterministic': nondeterministic,
            'ok': not (deadlocks or violations or unreachable)}


def path_to(parents, node):
    events = []
    while parents[node] is not None:
        node, event = parents[node]
        events.append(event)
    return list(reversed(events))


def main(argv=None):
    parser = argparse.ArgumentParser(description='Check a JSON statechart spec exhaustively.')
    parser.add_argument('spec', type=Path, help='Path to the spec JSON file')
    parser.add_argument('--json', action='store_true', help='Print the full report as JSON')
    args = parser.parse_args(argv)
    try:
        report = check(load_spec(json.loads(args.spec.read_text(encoding='utf-8'))))
    except (SpecError, OSError, ValueError) as error:
        print(f'Statechart rejected: {error}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(f"{report['name']}: {report['configurations']} configurations explored")
        for item in report['deadlocks']:
            print(f"  DEADLOCK {item['config']} via {' -> '.join(item['path']) or '(initial)'}")
        for item in report['violations']:
            print(f"  INVARIANT {item['invariant']!r} violated at {item['config']} "
                  f"via {' -> '.join(item['path']) or '(initial)'}")
        for state in report['unreachable']:
            print(f'  UNREACHABLE state {state}')
        for item in report['nondeterministic']:
            print(f"  NONDETERMINISTIC {item['event']} in {item['state']} "
                  f"({item['choices']} choices, vars {item['vars']})")
        print('  OK' if report['ok'] else '  FAILED')
    return 0 if report['ok'] else 1


if __name__ == '__main__':
    sys.exit(main())
