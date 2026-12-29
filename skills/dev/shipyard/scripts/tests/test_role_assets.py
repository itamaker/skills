"""Role assets are generated from one source; drift fails here."""

import json
from pathlib import Path
import subprocess
import sys
import unittest


SKILL = Path(__file__).resolve().parents[2]
GENERATOR = SKILL / 'scripts/generate_role_assets.py'


class RoleAssetsTests(unittest.TestCase):
    def test_generated_assets_match_the_canonical_source(self):
        run = subprocess.run([sys.executable, '-B', str(GENERATOR), '--check'],
                             capture_output=True, text=True)
        self.assertEqual(run.returncode, 0, run.stdout + run.stderr)

    def test_every_role_has_both_client_assets(self):
        roles = json.loads((SKILL / 'assets/role-assets.json').read_text())
        self.assertGreaterEqual(len(roles), 9)
        for role, entry in roles.items():
            with self.subTest(role=role):
                self.assertTrue(entry['description'])
                self.assertTrue(entry['body'])
                self.assertTrue(
                    (SKILL / f'assets/claude/agents/{role}.md').is_file())
                self.assertTrue(
                    (SKILL / f'assets/codex/agents/{role}.toml').is_file())


if __name__ == '__main__':
    unittest.main()
