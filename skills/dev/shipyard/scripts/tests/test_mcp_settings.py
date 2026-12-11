"""The optional MCP switch: off by default, layered, and saved only on request."""

import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SKILL = Path(__file__).resolve().parents[2]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, SKILL / path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


settings = load('shipyard_mcp_settings_test', 'scripts/mcp_settings.py')
command = load('shipyard_mcp_command_test', 'scripts/shipyard.py')


class McpSettingsTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.project = self.root / 'project'
        self.project.mkdir()
        self.user_config = self.root / 'personal/model-settings.json'
        self.personal = self.root / 'personal/mcp-settings.json'
        self.project_file = self.project / '.shipyard/mcp-settings.json'
        environment = patch.dict(os.environ, {}, clear=False)
        environment.start()
        self.addCleanup(environment.stop)
        os.environ.pop('SHIPYARD_MCP', None)

    def context(self, **extra):
        return {'project': self.project, 'user_config': self.user_config, 'cwd': self.project, **extra}

    def write(self, path, document):
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(document))

    def test_default_is_off_with_no_files(self):
        result = settings.resolve(environ={}, **self.context())
        self.assertEqual(result['mcp'], 'off')
        self.assertEqual(result['sources']['mcp'], 'default')
        self.assertEqual(result['line'], 'MCP: off (from default)')
        self.assertFalse(self.personal.exists() or self.project_file.exists())

    def test_layers_request_over_env_over_project_over_personal(self):
        self.write(self.personal, {'version': 1, 'mcp': 'on', 'capabilities': ['docs']})
        self.assertEqual(settings.resolve(environ={}, **self.context())['sources']['mcp'], 'personal')
        self.write(self.project_file, {'version': 1, 'mcp': 'off'})
        result = settings.resolve(environ={}, **self.context())
        self.assertEqual((result['mcp'], result['sources']['mcp']), ('off', 'project'))
        self.assertEqual(result['capabilities'], ['docs'])
        result = settings.resolve(environ={'SHIPYARD_MCP': 'On'}, **self.context())
        self.assertEqual((result['mcp'], result['sources']['mcp']), ('on', 'env SHIPYARD_MCP'))
        self.assertEqual(result['line'], 'MCP: on (allowed: docs; from env SHIPYARD_MCP)')
        result = settings.resolve(environ={'SHIPYARD_MCP': 'on'}, request={'mcp': 'off'}, **self.context())
        self.assertEqual((result['mcp'], result['sources']['mcp']), ('off', 'request'))

    def test_invalid_values_fail_visibly(self):
        with self.assertRaises(ValueError):
            settings.resolve(environ={'SHIPYARD_MCP': 'yes'}, **self.context())
        self.write(self.project_file, {'version': 1, 'mcp': 'on', 'advisors': 'on'})
        with self.assertRaises(ValueError):
            settings.resolve(environ={}, **self.context())
        self.write(self.project_file, {'version': 1, 'capabilities': ['browser', 'shell']})
        with self.assertRaises(ValueError):
            settings.resolve(environ={}, **self.context())

    def test_untrusted_discovered_project_is_ignored_with_a_warning(self):
        self.write(self.project_file, {'version': 1, 'mcp': 'on'})
        os.system(f'git -C "{self.project}" init -q')
        result = settings.resolve(environ={}, user_config=self.user_config, cwd=self.project)
        self.assertEqual(result['mcp'], 'off')
        self.assertTrue(any('untrusted' in warning for warning in result['warnings']))
        trusted = settings.resolve(environ={}, user_config=self.user_config, cwd=self.project, trust_project=True)
        self.assertEqual(trusted['mcp'], 'on')

    def test_save_previews_then_writes_with_a_backup(self):
        preview = settings.save('project', {'mcp': 'on', 'capabilities': 'browser,repo-host'}, environ={}, **self.context())
        self.assertFalse(preview['applied'])
        self.assertFalse(self.project_file.exists())
        first = settings.save('project', {'mcp': 'on', 'capabilities': 'browser,repo-host'}, apply=True, environ={}, **self.context())
        self.assertTrue(first['applied'])
        self.assertIsNone(first['backup'])
        self.assertEqual(json.loads(self.project_file.read_text()),
                         {'version': 1, 'mcp': 'on', 'capabilities': ['browser', 'repo-host']})
        second = settings.save('project', {'mcp': 'off'}, apply=True, environ={}, **self.context())
        self.assertTrue(Path(second['backup']).exists())
        self.assertEqual(second['resolved']['mcp'], 'off')
        same = settings.save('project', {'mcp': 'off'}, apply=True, environ={}, **self.context())
        self.assertFalse(same['applied'])

    def test_user_save_writes_beside_the_personal_settings(self):
        result = settings.save('user', {'mcp': 'on'}, apply=True, environ={}, project=None,
                               user_config=self.user_config, no_project=True, cwd=self.project)
        self.assertEqual(result['settings_path'], str(self.personal))
        self.assertEqual(json.loads(self.personal.read_text())['mcp'], 'on')

    def test_symlinked_settings_are_refused(self):
        self.write(self.root / 'elsewhere.json', {'version': 1, 'mcp': 'on'})
        self.project_file.parent.mkdir(parents=True)
        self.project_file.symlink_to(self.root / 'elsewhere.json')
        with self.assertRaises(ValueError):
            settings.resolve(environ={}, **self.context())


class McpCommandTests(McpSettingsTests):
    def call(self, *arguments):
        return command.handle(['--client', 'claude', '--project', str(self.project),
                               '--user-config', str(self.user_config), *arguments], cwd=self.project)

    def test_status_round_and_save_modes(self):
        status = self.call('--mcp', 'status')
        self.assertEqual((status['mode'], status['mcp']), ('mcp_status', 'off'))
        round_only = self.call('--mcp', 'on', '--capabilities', 'browser')
        self.assertEqual((round_only['mode'], round_only['mcp'], round_only['capabilities']),
                         ('mcp_round_intent', 'on', ['browser']))
        self.assertFalse(self.project_file.exists())
        preview = self.call('--mcp', 'on', '--save', 'project', '--preview')
        self.assertFalse(preview['applied'])
        self.assertFalse(self.project_file.exists())
        saved = self.call('--mcp', 'on', '--save', 'project')
        self.assertTrue(saved['applied'])
        self.assertEqual(self.call('--mcp', 'status')['line'], 'MCP: on (allowed: all; from project)')

    def test_config_reports_the_switch(self):
        self.assertEqual(self.call('--config')['mcp'], 'MCP: off (from default)')
        os.environ['SHIPYARD_MCP'] = 'sometimes'
        self.assertTrue(self.call('--config')['mcp'].startswith('MCP: unreadable'))

    def test_invalid_combinations_are_rejected(self):
        for arguments in (['--mcp', 'off', '--capabilities', 'browser'],
                          ['--mcp', 'status', '--save', 'project'],
                          ['--mcp', 'on', '--preview'],
                          ['--mcp', 'maybe'],
                          ['--mcp', 'on', '--implement', 'sonnet:medium']):
            with self.subTest(arguments=arguments), self.assertRaises(ValueError):
                self.call(*arguments)

    def test_bridge_routes_the_flag(self):
        payload = json.dumps({'arguments': '--mcp status', 'client': 'claude', 'project': str(self.project)})
        with patch.dict(os.environ, {'XDG_CONFIG_HOME': str(self.root / 'config')}):
            result = command.handle(['--input-json'], cwd=self.project, input_text=payload)
        self.assertEqual(result['mode'], 'mcp_status')


if __name__ == '__main__':
    unittest.main()
