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
        profile = out['profile']['discovery']
        self.assertEqual(profile['manifests'], [{'path': 'package.json', 'stack': 'JavaScript / TypeScript'}])
        self.assertIn('AGENTS.md', profile['project_docs'])
        self.assertEqual(profile['entry_point_candidates'], ['src/main.ts'])
        self.assertEqual(profile['ci_workflows'], ['.github/workflows/check.yml'])
        self.assertEqual(profile['checks'][0]['command'], 'pnpm run test')
        high_risk = out['profile']['suggested_roles']['high_risk']
        self.assertIn('chief-of-staff', high_risk)
        self.assertIn('implementation-worker', high_risk)
        self.assertIn('never use the implementer', high_risk['verify-worker'])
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

    def test_verify_guide_is_created_once_and_never_overwritten(self):
        guide = self.repo / '.shipyard/verify.md'
        preview = self.result('--init', '--dry-run')
        self.assertEqual(preview['verify_guide'],
                         {'path': '.shipyard/verify.md', 'status': 'would_create'})
        self.assertFalse(guide.exists())
        out = self.result('--init')
        self.assertEqual(out['verify_guide']['status'], 'created')
        text = guide.read_text()
        self.assertIn('`pnpm run test`', text)
        self.assertIn('`src/main.ts`', text)
        self.assertIn('`.github/workflows/check.yml`', text)
        self.assertNotIn('MUST_NOT_RUN', text)
        guide.write_text('Team-edited verification notes.\n')
        out = self.result('--init')
        self.assertEqual(out['verify_guide']['status'], 'exists')
        self.assertEqual(guide.read_text(), 'Team-edited verification notes.\n')

    def test_refresh_changes_discovery_but_preserves_manual_sections(self):
        self.result('--init')
        profile = json.loads(self.profile.read_text())
        profile['overrides'] = {'roles': {'standard': {'implementation-worker': 'Team A'}},
                                'delivery': {'target': 'development'}}
        profile['notes'] = ['Keep this manual field.']
        self.profile.write_text(json.dumps(profile))
        previous = self.profile.read_bytes()
        settings = self.profile.parent / 'settings.json'
        settings.write_text('{"model": "manual"}\n')
        original_policy = (self.repo / 'AGENTS.md').read_bytes()
        (self.repo / 'src/main.ts').unlink()
        (self.repo / 'src/main.js').write_text('')
        (self.repo / 'go.mod').write_text('module example')
        preview = self.result('--init', '--dry-run')
        self.assertEqual(preview['status'], 'would_refresh')
        self.assertEqual(preview['changes'],
                         ['discovery.manifests', 'discovery.entry_point_candidates', 'discovery.checks'])
        self.assertEqual(self.profile.read_bytes(), previous)
        self.assertEqual(self.result('--init')['status'], 'refreshed')
        updated = json.loads(self.profile.read_text())
        self.assertEqual(updated, preview['profile'])
        self.assertEqual(updated['overrides'], profile['overrides'])
        self.assertEqual(updated['notes'], profile['notes'])
        self.assertEqual(settings.read_text(), '{"model": "manual"}\n')
        self.assertEqual((self.repo / 'AGENTS.md').read_bytes(), original_policy)
        self.assertEqual(updated['discovery']['entry_point_candidates'], ['src/main.js'])
        self.assertEqual(self.result('--init')['changes'], [])

    def test_legacy_custom_roles_migrate_to_overrides(self):
        proposed = self.result('--init', '--dry-run')['profile']
        legacy = {'schema_version': 1, **proposed['discovery'],
                  'roles': {'fast': {'chief-of-staff': 'Manual owner'}},
                  'delivery': {'environment': 'development'}}
        self.profile.parent.mkdir()
        self.profile.write_text(json.dumps(legacy))
        dry_run = self.result('--init', '--dry-run')
        self.assertEqual(dry_run['status'], 'would_refresh')
        self.assertEqual(json.loads(self.profile.read_text()), legacy)
        result = self.result('--init')
        self.assertEqual(result['profile']['schema_version'], 2)
        self.assertEqual(result['profile']['overrides']['roles'], legacy['roles'])
        self.assertEqual(result['profile']['delivery'], legacy['delivery'])
        self.assertIn('chief-of-staff', result['profile']['suggested_roles']['high_risk'])

    def test_unedited_legacy_roles_are_not_pinned_during_migration(self):
        proposed = self.result('--init', '--dry-run')['profile']
        discovery = proposed['discovery']
        roles = proposed['suggested_roles']
        roles['high_risk'].pop('chief-of-staff')
        roles['high_risk'].pop('implementation-worker')
        roles['high_risk']['verify-worker'] = 'Independently verify the affected behavior.'
        self.profile.parent.mkdir()
        self.profile.write_text(json.dumps({'schema_version': 1, **discovery, 'roles': roles}))
        result = self.result('--init')
        self.assertEqual(result['profile']['overrides'], {})
        self.assertIn('chief-of-staff', result['profile']['suggested_roles']['high_risk'])

    def test_invalid_or_unknown_profiles_are_preserved(self):
        self.profile.parent.mkdir()
        for raw in ('existing profile\n', '{"schema_version": 99}',
                    '{"schema_version": 2, "schema_version": 1}',
                    '{"schema_version": 2, "discovery": [], "suggested_roles": {}, "overrides": {}}'):
            with self.subTest(raw=raw):
                self.profile.write_text(raw)
                for args in (('--init',), ('--init', '--dry-run')):
                    self.assertNotEqual(self.command(*args).returncode, 0)
                    self.assertEqual(self.profile.read_text(), raw)

    def test_symlinks_are_not_followed(self):
        outside = Path(self.tmp.name) / 'outside'
        outside.mkdir()
        (outside / 'go.mod').write_text('outside manifest')
        (self.repo / 'go.mod').symlink_to(outside / 'go.mod')
        preview = self.result('--init', '--dry-run')['profile']['discovery']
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
