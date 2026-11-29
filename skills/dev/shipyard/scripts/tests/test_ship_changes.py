"""A bare /shipyard reports the current changes read-only."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location('shipyard_bare_command', SKILL / 'scripts/shipyard.py')
command = importlib.util.module_from_spec(spec)
spec.loader.exec_module(command)

IDENTITY = {'GIT_AUTHOR_NAME': 'Test', 'GIT_AUTHOR_EMAIL': 'test@example.invalid',
            'GIT_COMMITTER_NAME': 'Test', 'GIT_COMMITTER_EMAIL': 'test@example.invalid'}


class ShipChangesTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.root = Path(temporary.name)
        self.remote = self.root / 'remote.git'
        self.repo = self.root / 'repo'
        self.git(self.root, 'init', '-q', '--bare', '-b', 'main', str(self.remote))
        self.git(self.root, 'clone', '-q', str(self.remote), str(self.repo))
        self.git(self.repo, 'checkout', '-q', '-b', 'main')
        (self.repo / 'README.md').write_text('hello\n')
        self.git(self.repo, 'add', 'README.md')
        self.git(self.repo, 'commit', '-q', '-m', 'first')
        self.git(self.repo, 'push', '-q', '-u', 'origin', 'main')
        self.git(self.repo, 'remote', 'set-head', 'origin', 'main')

    def git(self, where, *arguments):
        subprocess.run(['git', '-C', str(where), *arguments], check=True,
                       env=dict(os.environ, **IDENTITY), capture_output=True)

    def head(self):
        return (self.repo / '.git/index').stat().st_mtime_ns

    def test_clean_repository_has_nothing_to_ship(self):
        result = command.handle([], cwd=self.repo)
        self.assertEqual(result['mode'], 'ship')
        self.assertTrue(result['nothing_to_ship'])
        self.assertEqual(result['changes'], [])
        self.assertEqual(result['default_branch'], 'main')
        self.assertTrue(result['on_default_branch'])
        self.assertEqual(result['commits_ahead'], 0)

    def test_working_tree_changes_and_hints_are_reported(self):
        (self.repo / 'README.md').write_text('changed\n')
        (self.repo / '.env').write_text('TOKEN=x\n')
        (self.repo / '.env.example').write_text('TOKEN=\n')
        (self.repo / 'db/migrations').mkdir(parents=True)
        (self.repo / 'db/migrations/0001_users.sql').write_text('create table users();\n')
        before = self.head()
        result = command.handle([], cwd=self.repo / 'db')
        self.assertFalse(result['nothing_to_ship'])
        self.assertEqual(Path(result['repository']).resolve(), self.repo.resolve())
        statuses = {item['path']: item['status'] for item in result['changes']}
        self.assertEqual(statuses['README.md'], 'M')
        self.assertEqual(statuses['.env'], 'untracked')
        self.assertEqual(result['sensitive_paths'], ['.env'])
        self.assertIn('db/migrations/0001_users.sql', result['high_risk_paths'])
        self.assertNotIn('README.md', result['high_risk_paths'])
        self.assertEqual(self.head(), before, 'The report does not write the index')

    def test_unpushed_commits_on_a_task_branch_are_something_to_ship(self):
        self.git(self.repo, 'checkout', '-q', '-b', 'feature/copy')
        (self.repo / 'README.md').write_text('copy\n')
        self.git(self.repo, 'commit', '-q', '-am', 'copy')
        result = command.handle([], cwd=self.repo)
        self.assertFalse(result['nothing_to_ship'])
        self.assertEqual(result['changes'], [])
        self.assertEqual(result['commits_ahead'], 1)
        self.assertEqual(result['branch'], 'feature/copy')
        self.assertFalse(result['on_default_branch'])

    def test_bridge_with_empty_arguments_uses_the_host_project(self):
        (self.repo / 'new.txt').write_text('new\n')
        payload = json.dumps({'arguments': '  ', 'client': 'claude', 'project': str(self.repo)})
        result = command.handle(['--input-json'], input_text=payload, cwd=self.root)
        self.assertEqual(result['mode'], 'ship')
        self.assertEqual([item['path'] for item in result['changes']], ['new.txt'])

    def test_outside_git_is_a_clear_error(self):
        outside = self.root / 'plain'
        outside.mkdir()
        with self.assertRaisesRegex(ValueError, 'inside a Git repository'):
            command.handle([], cwd=outside)

    def test_settings_commands_are_not_treated_as_bare(self):
        with self.assertRaises(ValueError):
            command.handle(['--client', 'claude', '--preview'], cwd=self.repo)


if __name__ == '__main__':
    unittest.main()
