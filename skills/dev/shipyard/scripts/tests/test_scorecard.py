"""Per-role outcome scoring and the fixed replacement thresholds."""

import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('shipyard_scorecard', SKILL / 'scripts/scorecard.py')
scorecard = importlib.util.module_from_spec(spec)
spec.loader.exec_module(scorecard)


def outcome(role='implementation-worker', ticket='T1', **changes):
    base = {'round': 'R1', 'ticket': ticket, 'role': role, 'first_pass': True,
            'review': 'approve', 'rework_rounds': 0, 'repeated_finding': False, 'escaped_defect': False}
    return {**base, **changes}


class ScorecardTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)

    def run_cli(self, *arguments, stdin=''):
        return scorecard.main(['--project', str(self.project), *arguments], stdin=io.StringIO(stdin))

    def test_clean_work_scores_full_and_is_kept(self):
        scorecard.record(self.project, [outcome(ticket=f'T{n}') for n in range(3)])
        role = scorecard.report(self.project)['roles']['implementation-worker']
        self.assertEqual((role['average'], role['action'], role['reasons']), (100, 'keep', []))

    def test_scores_deduct_each_objective_miss(self):
        self.assertEqual(scorecard.score(outcome(first_pass=False, review='request-changes', rework_rounds=1)), 50)
        self.assertEqual(scorecard.score(outcome(escaped_defect=True)), 50)
        self.assertEqual(scorecard.score(outcome(first_pass=False, rework_rounds=9, repeated_finding=True,
                                                 escaped_defect=True)), 0)

    def test_escaped_defect_escalates_and_a_second_reason_takes_over(self):
        scorecard.record(self.project, outcome(role='code-advisor', escaped_defect=True))
        self.assertEqual(scorecard.report(self.project)['roles']['code-advisor']['action'], 'escalate')
        scorecard.record(self.project, outcome(role='code-advisor', ticket='T2', repeated_finding=True, rework_rounds=2))
        role = scorecard.report(self.project)['roles']['code-advisor']
        self.assertEqual(role['action'], 'take-over')
        self.assertEqual(len(role['reasons']), 2)

    def test_same_finding_needs_two_rework_rounds(self):
        scorecard.record(self.project, outcome(repeated_finding=True, rework_rounds=1))
        self.assertEqual(scorecard.report(self.project)['roles']['implementation-worker']['action'], 'keep')

    def test_low_average_needs_enough_records_and_old_records_age_out(self):
        weak = dict(first_pass=False, review='request-changes', rework_rounds=1)
        scorecard.record(self.project, [outcome(ticket='T1', **weak), outcome(ticket='T2', **weak)])
        self.assertEqual(scorecard.report(self.project)['roles']['implementation-worker']['action'], 'keep')
        scorecard.record(self.project, outcome(ticket='T3', **weak))
        self.assertEqual(scorecard.report(self.project)['roles']['implementation-worker']['action'], 'escalate')
        scorecard.record(self.project, [outcome(ticket=f'G{n}') for n in range(5)])
        self.assertEqual(scorecard.report(self.project)['roles']['implementation-worker']['action'], 'keep')

    def test_invalid_records_write_nothing(self):
        for bad in [outcome(role='unknown'), outcome(rework_rounds=-1), outcome(first_pass='yes'),
                    outcome(review='great'), {**outcome(), 'extra': 1}, {'role': 'ci-worker'}]:
            with self.subTest(record=bad), self.assertRaises(ValueError):
                scorecard.record(self.project, [outcome(), bad])
        self.assertFalse(scorecard.path_for(self.project).exists())

    def test_preview_validates_without_writing_and_cli_reports(self):
        self.assertEqual(self.run_cli('--record', '--preview', stdin=json.dumps(outcome())), 0)
        self.assertFalse(scorecard.path_for(self.project).exists())
        self.assertEqual(self.run_cli('--record', stdin=json.dumps([outcome(), outcome(role='verify-worker')])), 0)
        lines = scorecard.path_for(self.project).read_text().splitlines()
        self.assertEqual(len(lines), 2)
        self.assertEqual(self.run_cli('--report'), 0)
        self.assertEqual(self.run_cli('--report', '--preview'), 1)
        self.assertEqual(self.run_cli('--record', stdin='{not json'), 1)


if __name__ == '__main__':
    unittest.main()
