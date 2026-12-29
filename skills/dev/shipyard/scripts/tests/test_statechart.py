"""Exhaustive statechart checker: deadlock, reachability, invariants."""

import importlib.util
import json
from pathlib import Path
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('shipyard_statechart', SKILL / 'scripts/statechart.py')
statechart = importlib.util.module_from_spec(spec)
spec.loader.exec_module(statechart)


def connection(**overrides):
    data = {
        'name': 'connection',
        'variables': {'retries': [0, 1, 2], 'open': [True, False]},
        'initial': {'state': 'idle', 'vars': {'retries': 0, 'open': False}},
        'states': ['idle', 'dialing', 'open', 'closed'],
        'terminal': ['closed'],
        'transitions': [
            {'from': 'idle', 'event': 'dial', 'to': 'dialing',
             'guard': 'retries < 2', 'assign': {'retries': 'retries + 1'}},
            {'from': 'idle', 'event': 'give-up', 'to': 'closed', 'guard': 'retries >= 2'},
            {'from': 'dialing', 'event': 'connected', 'to': 'open',
             'assign': {'open': 'True'}},
            {'from': 'dialing', 'event': 'failed', 'to': 'idle'},
            {'from': 'open', 'event': 'close', 'to': 'closed',
             'assign': {'open': 'False'}},
        ],
        'invariants': [
            {'name': 'open state implies flag', 'expr': "state != 'open' or open"},
            {'name': 'closed clears flag', 'expr': "state != 'closed' or not open"},
        ],
    }
    data.update(overrides)
    return data


class StatechartTests(unittest.TestCase):
    def report(self, data):
        return statechart.check(statechart.load_spec(data))

    def test_sound_model_passes(self):
        report = self.report(connection())
        self.assertTrue(report['ok'], report)
        self.assertGreater(report['configurations'], 4)

    def test_deadlock_is_found_with_path(self):
        data = connection()
        data['transitions'] = [t for t in data['transitions'] if t['event'] != 'give-up']
        report = self.report(data)
        self.assertFalse(report['ok'])
        self.assertEqual(report['deadlocks'][0]['config']['state'], 'idle')
        self.assertIn('dial', report['deadlocks'][0]['path'])

    def test_invariant_violation_has_counterexample(self):
        data = connection()
        for transition in data['transitions']:
            if transition['event'] == 'close':
                transition.pop('assign')
        report = self.report(data)
        self.assertFalse(report['ok'])
        names = [item['invariant'] for item in report['violations']]
        self.assertIn('closed clears flag', names)

    def test_unreachable_state_is_reported(self):
        data = connection()
        data['states'] = [*data['states'], 'limbo']
        report = self.report(data)
        self.assertEqual(report['unreachable'], ['limbo'])
        self.assertFalse(report['ok'])

    def test_nondeterminism_is_a_warning_not_a_failure(self):
        data = connection()
        data['transitions'].append(
            {'from': 'dialing', 'event': 'connected', 'to': 'closed'})
        report = self.report(data)
        self.assertTrue(report['nondeterministic'])
        self.assertTrue(report['ok'], report)

    def test_assign_leaving_domain_is_a_spec_error(self):
        data = connection()
        for transition in data['transitions']:
            if transition['event'] == 'dial':
                transition.pop('guard')
        with self.assertRaises(statechart.SpecError):
            self.report(data)

    def test_unsafe_expression_is_rejected(self):
        data = connection(invariants=[{'name': 'x', 'expr': "__import__('os')"}])
        with self.assertRaises(statechart.SpecError):
            statechart.load_spec(data)

    def test_cli_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'spec.json'
            path.write_text(json.dumps(connection()))
            self.assertEqual(statechart.main([str(path)]), 0)
            broken = connection()
            broken['states'] = [*broken['states'], 'limbo']
            path.write_text(json.dumps(broken))
            self.assertEqual(statechart.main([str(path), '--json']), 1)


if __name__ == '__main__':
    unittest.main()
