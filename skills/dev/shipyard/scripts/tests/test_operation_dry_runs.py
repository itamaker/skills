"""CLI integration coverage for read-only cleanup and native install."""

import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SKILL = Path(__file__).resolve().parents[2]
SCRIPTS = SKILL / 'scripts'


class OperationDryRunTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name)
        self.marker = self.home / '.agents/skills/shipyard/SKILL.md'
        self.marker.parent.mkdir(parents=True)
        self.marker.write_text('installed')
        self.environment = dict(os.environ, HOME=str(self.home), PYTHONDONTWRITEBYTECODE='1')

    def run_cli(self, script, *args, payload=None):
        return subprocess.run([sys.executable, str(SCRIPTS / script), *args],
                              cwd=self.home, env=self.environment, text=True, capture_output=True,
                              input=json.dumps(payload) if payload is not None else None)

    def test_install_bridge_previews_without_writing_any_assets(self):
        before = set(self.home.rglob('*'))
        result = self.run_cli('shipyard.py', '--input-json', payload={
            'arguments': '--preview-role-setup', 'client': 'codex',
        })
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(report['mode'], 'install_dry_run')
        self.assertEqual(report['client'], 'codex')
        self.assertTrue(any('Would install' in row for row in report['changes']))
        explicit = self.run_cli('shipyard.py', '--input-json', payload={
            'arguments': '--preview-role-setup --dry-run', 'client': 'codex',
        })
        self.assertEqual(json.loads(explicit.stdout), report)
        flags = self.run_cli('shipyard.py', '--help').stdout
        self.assertIn('--preview-role-setup', flags)
        self.assertNotIn('--install', flags)
        self.assertEqual(set(self.home.rglob('*')), before)

    def test_cleanup_preview_requires_a_matching_checkout(self):
        result = self.run_cli('shipyard.py', '--cleanup', '--pr', '123')
        self.assertEqual(result.returncode, 1)
        self.assertIn('git remote get-url', result.stderr)
        self.assertFalse((self.home / '.git').exists())

    def test_cleanup_bridge_passes_host_root_and_never_applies(self):
        spec = importlib.util.spec_from_file_location('shipyard_cleanup_cli', SCRIPTS / 'shipyard.py')
        entry = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(entry)
        def run(argv, cwd):
            self.assertEqual(cwd, self.home)
            self.assertEqual(argv, ['git', 'worktree', 'list', '--porcelain'])
            return 'worktree list'
        def cleanup(repo, pr, *, remote, released, apply, execute):
            self.assertEqual((repo, pr, remote), (None, 123, 'origin'))
            self.assertFalse(released)
            self.assertFalse(apply)
            self.assertEqual(execute(['git', 'worktree', 'list', '--porcelain']), 'worktree list')
            return 'Dry run: delete local ticket'
        bundle = {'run': run, 'cleanup': cleanup, 'CleanupError': ValueError}
        with patch.object(entry.runpy, 'run_path', return_value=bundle):
            result = entry.handle(['--input-json'], input_text=json.dumps({
                'arguments': '--cleanup --pr 123',
                'project': str(self.home),
            }))
        self.assertEqual(result['mode'], 'cleanup_dry_run')
        self.assertTrue(result['dry_run'])
        self.assertFalse(result['release_confirmed'])

    def test_preview_entrypoints_reject_write_or_incompatible_flags(self):
        for args in (('--cleanup',), ('--preview-role-setup', '--pr', '1'),
                     ('--preview-role-setup', '--dry-run', '--apply'),
                     ('--install',), ('--preview',), ('--mcp', 'on', '--preview'), ('--dry-run', '--repo', 'owner/repo')):
            self.assertNotEqual(self.run_cli('shipyard.py', *args).returncode, 0)
        for script, extra in (('install_clients.py', ()),
                              ('cleanup_merged.py', ('--repo', 'owner/repo', '--pr', '1'))):
            result = self.run_cli(script, *extra, '--dry-run', '--apply')
            self.assertEqual(result.returncode, 2)
            self.assertIn('not allowed with argument', result.stderr)

    def test_standalone_install_dry_run_is_read_only(self):
        result = self.run_cli('install_clients.py', '--client', 'codex', '--dry-run')
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Would install', result.stdout)
        self.assertFalse((self.home / '.codex').exists())


if __name__ == '__main__':
    unittest.main()
