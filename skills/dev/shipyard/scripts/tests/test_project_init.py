import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CLI = Path(__file__).resolve().parents[1] / 'shipyard.py'


class ProjectInitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = Path(self.tmp.name) / 'repo'
        self.repo.mkdir()
        subprocess.run(['git', 'init', '-q', str(self.repo)], check=True)
        (self.repo / 'src').mkdir()
        (self.repo / 'src/main.ts').write_text('')
        (self.repo / 'README.md').write_text('Example project')
        (self.repo / 'AGENTS.md').write_text('Local project instructions')
        (self.repo / '.github/workflows').mkdir(parents=True)
        (self.repo / '.github/workflows/check.yml').write_text('name: Check')
        (self.repo / 'package.json').write_text(json.dumps({
            'packageManager': 'pnpm@9.1.0',
            'scripts': {'test': 'touch MUST_NOT_RUN', 'build': 'no-op'},
        }))
        (self.repo / '.gitignore').write_text('ignored/\n')
        (self.repo / 'ignored').mkdir()
        (self.repo / 'ignored/go.mod').write_text('not part of project')
        self.profile = self.repo / '.shipyard/project.json'

    def command(self, *args, cwd=None, bridge=None):
        return subprocess.run([sys.executable, '-B', str(CLI), *args],
                              cwd=cwd or self.repo, capture_output=True, text=True,
                              input=json.dumps(bridge) if bridge else None)

    def result(self, *args, **kwargs):
        run = self.command(*args, **kwargs)
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_dry_run_discovers_project_without_writes(self):
        before = set(self.repo.rglob('*'))
        out = self.result('--init', '--dry-run', cwd=self.repo / 'src')
        self.assertEqual(out['status'], 'would_create')
        profile = out['profile']
        self.assertEqual(profile['manifests'], [{'path': 'package.json', 'stack': 'JavaScript / TypeScript'}])
        self.assertIn('AGENTS.md', profile['project_docs'])
        self.assertEqual(profile['entry_point_candidates'], ['src/main.ts'])
        self.assertEqual(profile['ci_workflows'], ['.github/workflows/check.yml'])
        self.assertEqual(profile['checks'][0]['command'], 'pnpm run test')
        self.assertIn('verify-worker', profile['roles']['high_risk'])
        self.assertNotIn('MUST_NOT_RUN', json.dumps(out))
        self.assertEqual(before, set(self.repo.rglob('*')))

    def test_init_saves_and_repeats_without_rewriting(self):
        preview = self.result('--init', '--dry-run')['profile']
        self.assertEqual(self.result('--init')['status'], 'created')
        self.assertEqual(json.loads(self.profile.read_text()), preview)
        stamp = self.profile.stat().st_mtime_ns
        self.assertEqual(self.result('--init')['status'], 'unchanged')
        self.assertEqual(stamp, self.profile.stat().st_mtime_ns)
        self.assertFalse((self.repo / 'MUST_NOT_RUN').exists())

    def test_existing_profile_is_preserved(self):
        self.profile.parent.mkdir()
        self.profile.write_text('existing profile\n')
        self.assertEqual(self.result('--init', '--dry-run')['status'], 'conflict')
        self.assertNotEqual(self.command('--init').returncode, 0)
        self.assertEqual(self.profile.read_text(), 'existing profile\n')

    def test_symlinks_are_not_followed(self):
        outside = Path(self.tmp.name) / 'outside'
        outside.mkdir()
        (outside / 'go.mod').write_text('outside manifest')
        (self.repo / 'go.mod').symlink_to(outside / 'go.mod')
        preview = self.result('--init', '--dry-run')['profile']
        self.assertNotIn('go.mod', [entry['path'] for entry in preview['manifests']])
        self.profile.parent.symlink_to(outside, target_is_directory=True)
        self.assertNotEqual(self.command('--init').returncode, 0)
        self.assertEqual(list(outside.iterdir()), [outside / 'go.mod'])

    def test_bridge_and_invalid_flag_combinations(self):
        for client in ('codex', 'claude'):
            out = self.result('--input-json', cwd=Path(self.tmp.name), bridge={
                'arguments': '--init --dry-run', 'project': str(self.repo), 'client': client,
            })
            self.assertEqual(out['status'], 'would_create')
        for flag in ('--apply', '--preview', '--user', '--mcp', '--no-project-settings'):
            self.assertNotEqual(self.command('--init', flag).returncode, 0)
        self.assertFalse(self.profile.parent.exists())
        self.assertNotEqual(self.command('--init', cwd=Path(self.tmp.name)).returncode, 0)

    def test_dry_run_is_also_available_for_existing_setting_commands(self):
        result = self.result('--client', 'claude', '--implement', 'sonnet:medium',
                             '--task', '--dry-run')
        self.assertFalse(result['record'])
        self.assertFalse(self.profile.parent.exists())


if __name__ == '__main__':
    unittest.main()
