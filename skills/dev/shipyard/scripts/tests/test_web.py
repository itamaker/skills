"""The run log, the page's command queue, and the /shipyard web server."""

import http.client
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
import threading
import unittest
from unittest import mock


SKILL = Path(__file__).resolve().parents[2]


def load(name):
    spec = importlib.util.spec_from_file_location(f'shipyard_test_{name}', SKILL / f'scripts/{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


run_log = load('run_log')
web = load('web')
command = load('shipyard')

RUN = [
    {'kind': 'round', 'round': 'R1', 'status': 'running', 'title': 'Billing'},
    {'kind': 'ticket', 'round': 'R1', 'ticket': 'T1', 'status': 'running', 'lane': 'high-risk', 'title': 'Webhook'},
    {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'architecture-advisor', 'status': 'passed'},
    {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'implementation-worker', 'status': 'running'},
    {'kind': 'ticket', 'round': 'R1', 'ticket': 'T2', 'status': 'running', 'lane': 'standard', 'title': '</script><b>x'},
]


class Project(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.project = Path(temporary.name)


class RunLogTests(Project):
    def test_emit_folds_into_tickets_steps_and_current(self):
        run_log.emit(self.project, RUN)
        state = run_log.state(self.project)
        ticket = state['tickets']['R1/T1']
        self.assertEqual(ticket['lane'], 'high-risk')
        self.assertEqual(ticket['required'], ['chief-of-staff', 'architecture-advisor', 'code-advisor', 'verify-worker'])
        self.assertEqual(ticket['steps']['implementation-worker']['stage'], 'implement')
        self.assertEqual(ticket['steps']['implementation-worker']['runs'], 1)
        self.assertEqual(state['stages'][0], 'coordinate')
        self.assertEqual(state['current'], 'R1/T2')
        self.assertFalse(state['paused'])

    def test_invalid_event_writes_nothing(self):
        bad = [RUN[0], {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'astronaut', 'status': 'running'}]
        with self.assertRaises(ValueError):
            run_log.emit(self.project, bad)
        self.assertFalse((self.project / '.shipyard/events.jsonl').exists())
        for event in ({'kind': 'ticket', 'round': 'R1', 'ticket': 'T1', 'status': 'running', 'lane': 'yolo'},
                      {'kind': 'round', 'round': 'R1', 'status': 'running', 'extra': 1},
                      {'kind': 'round', 'round': 'R1', 'status': 'done', 'note': 'x' * 501},
                      {'kind': 'ticket', 'round': 'R1', 'ticket': 'T1', 'status': 'running', 'pr': 'javascript:1'}):
            with self.assertRaises(ValueError):
                run_log.validate(event)

    def test_runtime_files_are_git_ignored(self):
        subprocess.run(['git', 'init', '-q', str(self.project)], check=True)
        run_log.emit(self.project, RUN[0])
        run_log.submit(self.project, {'command': 'pause'})
        status = subprocess.run(['git', '-C', str(self.project), 'status', '--porcelain', '--untracked-files=all'],
                                capture_output=True, text=True, check=True).stdout
        self.assertEqual(status, '')

    def test_refuses_symlinked_log(self):
        (self.project / '.shipyard').mkdir()
        (self.project / 'elsewhere').write_text('')
        (self.project / '.shipyard/events.jsonl').symlink_to(self.project / 'elsewhere')
        with self.assertRaises(ValueError):
            run_log.emit(self.project, RUN[0])

    def test_torn_line_is_skipped(self):
        run_log.emit(self.project, RUN[:2])
        with open(self.project / '.shipyard/events.jsonl', 'a') as handle:
            handle.write('{"kind": "step", "rou')
        self.assertIn('R1/T1', run_log.state(self.project)['tickets'])

    def test_commands_respect_required_gates(self):
        run_log.emit(self.project, RUN)
        for role in ('verify-worker', 'code-advisor', 'architecture-advisor', 'chief-of-staff', 'deliver-worker'):
            with self.assertRaises(ValueError):
                run_log.submit(self.project, {'command': 'skip', 'ticket': 'R1/T1', 'role': role})
        stored = run_log.submit(self.project, {'command': 'skip', 'ticket': 'R1/T1', 'role': 'visual-advisor'})
        self.assertEqual(stored['role'], 'visual-advisor')
        with self.assertRaises(ValueError):
            run_log.submit(self.project, {'command': 'skip', 'ticket': 'R1/T2', 'role': 'code-advisor'})
        run_log.submit(self.project, {'command': 'skip', 'ticket': 'R1/T2', 'role': 'verify-worker'})

    def test_command_shapes_are_checked(self):
        run_log.emit(self.project, RUN)
        for bad in ({'command': 'merge'}, {'command': 'skip', 'ticket': 'R1/T1'},
                    {'command': 'pause', 'ticket': 'R1/T1'}, {'command': 'deliver-now', 'ticket': 'R9/T9'},
                    {'command': 'resume'}, {'command': 'note', 'text': ''}):
            with self.assertRaises(ValueError, msg=bad):
                run_log.submit(self.project, bad)

    def test_emit_returns_pending_until_answered(self):
        run_log.emit(self.project, RUN)
        queued = run_log.submit(self.project, {'command': 'deliver-now', 'ticket': 'R1/T2'})
        result = run_log.emit(self.project, {'kind': 'step', 'round': 'R1', 'ticket': 'T2',
                                             'role': 'code-advisor', 'status': 'running'})
        self.assertEqual([item['id'] for item in result['pending_commands']], [queued['id']])
        result = run_log.emit(self.project, {'kind': 'command', 'id': queued['id'], 'status': 'applied'})
        self.assertEqual(result['pending_commands'], [])
        answered = run_log.state(self.project)['answered_commands']
        self.assertEqual(answered[0]['answer']['status'], 'applied')

    def test_pause_and_resume_follow_round_state(self):
        run_log.emit(self.project, RUN)
        run_log.submit(self.project, {'command': 'pause'})
        run_log.emit(self.project, {'kind': 'round', 'round': 'R1', 'status': 'paused'})
        self.assertTrue(run_log.state(self.project)['paused'])
        with self.assertRaises(ValueError):
            run_log.submit(self.project, {'command': 'pause'})
        run_log.submit(self.project, {'command': 'resume'})

    def test_cli(self):
        stdout = io.StringIO()
        with mock.patch('sys.stdout', stdout):
            self.assertEqual(run_log.main(['--project', str(self.project), '--emit'],
                                          stdin=io.StringIO(json.dumps(RUN))), 0)
            self.assertEqual(run_log.main(['--project', str(self.project), '--pending']), 0)
        with mock.patch('sys.stderr', io.StringIO()):
            self.assertEqual(run_log.main(['--project', str(self.project), '--emit'],
                                          stdin=io.StringIO('{"kind": "nope"}')), 1)


class WebServerTests(Project):
    def setUp(self):
        super().setUp()
        run_log.emit(self.project, RUN)
        self.server = web.start(self.project, port=0, token='secret-token')
        threading.Thread(target=self.server.serve_forever, kwargs={'poll_interval': 0.05}, daemon=True).start()
        self.addCleanup(self.stop)
        self.port = self.server.server_address[1]

    def stop(self):
        self.server.stopping.set()
        self.server.shutdown()
        self.server.server_close()

    def request(self, method, path, body=None, headers=None):
        connection = http.client.HTTPConnection('127.0.0.1', self.port, timeout=5)
        connection.request(method, path, body=body, headers=headers or {})
        response = connection.getresponse()
        data = response.read()
        connection.close()
        return response.status, data

    def post(self, command, **headers):
        base = {'Content-Type': 'application/json', 'X-Shipyard-Token': 'secret-token'}
        return self.request('POST', '/command', json.dumps(command), {**base, **headers})

    def test_page_embeds_state_safely(self):
        status, body = self.request('GET', '/')
        page = body.decode()
        self.assertEqual(status, 200)
        self.assertNotIn('/*SHIPYARD_BOOT*/null', page)
        self.assertNotIn('</script><b>', page)
        boot = re.search(r'var BOOT = (.*?);\n', page).group(1)
        self.assertEqual(json.loads(boot)['state']['tickets']['R1/T2']['title'], '</script><b>x')

    def test_state_and_stream(self):
        status, body = self.request('GET', '/state')
        self.assertEqual(status, 200)
        self.assertIn('R1/T1', json.loads(body)['tickets'])
        self.server.once = True
        status, body = self.request('GET', '/events')
        self.assertEqual(status, 200)
        self.assertTrue(body.startswith(b'data: {'))

    def test_command_needs_token_origin_and_local_host(self):
        self.assertEqual(self.post({'command': 'pause'}, **{'X-Shipyard-Token': 'wrong'})[0], 403)
        self.assertEqual(self.post({'command': 'pause'}, Origin='https://example.com')[0], 403)
        self.assertEqual(self.post({'command': 'pause'}, Host=f'evil.example:{self.port}')[0], 421)
        self.assertEqual(self.request('GET', '/state', headers={'Host': 'evil.example'})[0], 421)
        status, body = self.post({'command': 'pause'}, Origin=f'http://127.0.0.1:{self.port}')
        self.assertEqual(status, 200)
        self.assertEqual(run_log.pending(self.project)[0]['command'], 'pause')

    def test_refused_skip_is_reported(self):
        status, body = self.post({'command': 'skip', 'ticket': 'R1/T1', 'role': 'verify-worker'})
        self.assertEqual(status, 400)
        self.assertIn('required gate', json.loads(body)['error'])
        self.assertEqual(run_log.pending(self.project), [])

    def test_only_loopback(self):
        with self.assertRaises(ValueError):
            web.start(self.project, host='0.0.0.0', port=0)


class SnapshotAndCommandTests(Project):
    def test_snapshot_is_static_and_escaped(self):
        run_log.emit(self.project, RUN)
        target = self.project / '.shipyard/shipyard-run.html'
        result = web.write_snapshot(self.project, target)
        page = target.read_text()
        self.assertEqual(result['path'], str(target.resolve()))
        self.assertIn('"mode": "snapshot"', page)
        self.assertNotIn('</script><b>', page)

    def test_shipyard_web_routes_through_bridge(self):
        subprocess.run(['git', 'init', '-q', str(self.project)], check=True)
        payload = json.dumps({'arguments': 'web --port 9000', 'client': 'claude', 'project': str(self.project)})
        with mock.patch.dict(os.environ, {'CLAUDE_CODE_REMOTE': ''}):
            result = command.handle(['--input-json'], input_text=payload)
        self.assertEqual((result['mode'], result['view']), ('web', 'live'))
        self.assertEqual(result['live_command'][-2:], ['--port', '9000'])
        self.assertEqual(Path(result['project']).resolve(), self.project.resolve())
        with mock.patch.dict(os.environ, {'CLAUDE_CODE_REMOTE': 'true'}):
            cloud = command.handle(['--input-json'], input_text=json.dumps({'arguments': 'web', 'project': str(self.project)}))
            forced = command.handle(['--input-json'], input_text=json.dumps({'arguments': 'web --live', 'project': str(self.project)}))
        self.assertEqual((cloud['view'], forced['view']), ('snapshot', 'live'))

    def test_shipyard_web_rejects_bad_flags(self):
        for arguments in ('web --project /etc', 'web --bogus', 'web --snapshot --live', 'web --port 70000'):
            with self.assertRaises(ValueError, msg=arguments):
                command.handle(['--input-json'], input_text=json.dumps({'arguments': arguments}))
        self.assertEqual(command.handle(['--input-json'], input_text=json.dumps({'arguments': 'website please'}))['mode'],
                         'natural')


if __name__ == '__main__':
    unittest.main()


class PlaybookPanelElapsedTests(Project):
    def test_ticket_playbook_and_step_panel_fold(self):
        run_log.emit(self.project, [
            {'kind': 'ticket', 'round': 'R1', 'ticket': 'T1', 'status': 'running',
             'lane': 'high-risk', 'playbook': 'bug-fix', 'title': 'Crash'},
            {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'code-advisor',
             'status': 'running', 'ts': '2026-01-01T00:00:00Z'},
            {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'code-advisor',
             'status': 'passed', 'model': 'opus', 'ts': '2026-01-01T00:05:00Z'},
            {'kind': 'step', 'round': 'R1', 'ticket': 'T1', 'role': 'code-advisor',
             'status': 'failed', 'model': 'sonnet', 'ts': '2026-01-01T00:06:00Z'},
        ])
        ticket = run_log.state(self.project)['tickets']['R1/T1']
        self.assertEqual(ticket['playbook'], 'bug-fix')
        step = ticket['steps']['code-advisor']
        self.assertEqual(step['started'], '2026-01-01T00:00:00Z')
        self.assertEqual(step['ended'], '2026-01-01T00:06:00Z')
        self.assertEqual([(m['model'], m['status']) for m in step['panel']],
                         [('opus', 'passed'), ('sonnet', 'failed')])

    def test_unknown_playbook_is_rejected(self):
        with self.assertRaises(ValueError):
            run_log.emit(self.project, {'kind': 'ticket', 'round': 'R1', 'ticket': 'T1',
                                        'status': 'running', 'playbook': 'nope'})
