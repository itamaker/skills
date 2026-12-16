"""Keep role entry points and the documented no-write rehearsal coherent."""

import json
from pathlib import Path
import re
import unittest


SKILL = Path(__file__).resolve().parents[2]
ROLES = SKILL / 'references/roles'
CORE = ('implementation-worker', 'code-advisor', 'verify-worker', 'deliver-worker')


class CoreRoleContractsTests(unittest.TestCase):
    def test_each_core_role_uses_the_shared_brief_and_result(self):
        shared = (ROLES / 'README.md').read_text()
        for field in ('Delivery authorization:', 'Acceptance:', 'Revision:', 'Environment:', 'Evidence:'):
            self.assertIn(field, shared)
        for role in CORE:
            with self.subTest(role=role):
                contract = (ROLES / f'{role}.md').read_text()
                self.assertIn('(README.md)', contract)
                for section in ('## Receives', '## Must\n', '## Must not', '## Done when', '## Returns up'):
                    self.assertIn(section, contract)
                for client, suffix in (('codex', 'toml'), ('claude', 'md')):
                    asset = SKILL / f'assets/{client}/agents/{role}.{suffix}'
                    self.assertIn(f'references/roles/{role}.md', asset.read_text())

    def test_rehearsal_retains_criteria_and_blocks_changed_candidate(self):
        example = (ROLES / 'handoff-example.md').read_text()
        fixture = json.loads(re.search(r'```json\n(.*?)\n```', example, flags=re.S).group(1))
        chain = fixture['handoffs']
        self.assertEqual(tuple(item['role'] for item in chain), CORE)
        implemented, reviewed, verified, delivery = chain
        self.assertEqual({item['revision'] for item in chain[:3]}, {implemented['revision']})
        for handoff in chain:
            self.assertRegex(handoff['revision'], r'^[0-9a-f]{40}$')
            self.assertTrue(handoff['environment'])
        self.assertEqual(reviewed['verdict'], 'approve')
        self.assertTrue(verified['independent'])
        self.assertEqual([row['id'] for row in verified['criteria']], fixture['acceptance_ids'])
        self.assertTrue(all(row['outcome'] == 'passed' and row['observed'] for row in verified['criteria']))
        self.assertEqual(delivery['operation'], fixture['authorization']['operation'])
        self.assertEqual(delivery['environment'], fixture['authorization']['target'])
        self.assertNotEqual(delivery['revision'], verified['revision'])
        self.assertEqual(delivery['result'], 'blocked')
        self.assertEqual(delivery['operation_state'], 'not attempted')


if __name__ == '__main__':
    unittest.main()
