#!/usr/bin/env python3
"""Serve Shipyard's live flow chart, or write a static snapshot of it.

  web.py --project DIR [--port 8787]       live page on 127.0.0.1, controls enabled
  web.py --project DIR --snapshot FILE     one self-contained HTML file, read-only

The page reads `.shipyard/events.jsonl` (see run_log.py) and the role scorecard.
The live server listens on loopback only; clicks need the launch token printed
in the URL, so other sites open in the same browser cannot send commands.
"""

import argparse
import hmac
import http.server
import importlib.util
import json
from pathlib import Path
import secrets
import socket
import socketserver
import sys
import threading
import time
from urllib.parse import parse_qs, urlparse


HERE = Path(__file__).resolve().parent
PAGE = HERE.parent / 'assets/web/index.html'
PLACEHOLDER = '/*SHIPYARD_BOOT*/null'
LOOPBACK = ('127.0.0.1', 'localhost', '::1')
DEFAULT_PORT = 8787
POLL = 0.5
HEARTBEAT = 15
MAX_BODY = 4096


def module(name):
    spec = importlib.util.spec_from_file_location(f'shipyard_{name}', HERE / f'{name}.py')
    loaded = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(loaded)
    return loaded


run_log = module('run_log')
scorecard = module('scorecard')


def snapshot_state(project):
    result = run_log.state(project)
    try:
        result['scores'] = scorecard.evaluate(scorecard.load(project))
    except (ValueError, OSError):
        result['scores'] = {}
    result['project'] = Path(project).resolve().name
    return result


def signature(project):
    """Changes whenever a file the page reads changes."""
    parts = []
    for name in ('events.jsonl', 'commands.jsonl', 'scorecard.jsonl'):
        try:
            info = (Path(project) / '.shipyard' / name).stat()
            parts.append((info.st_size, info.st_mtime_ns))
        except OSError:
            parts.append(None)
    return tuple(parts)


def embed(value):
    """JSON that is safe inside a <script> element."""
    return (json.dumps(value, ensure_ascii=False).replace('<', '\\u003c').replace('>', '\\u003e')
            .replace('&', '\\u0026').replace('\u2028', '\\u2028').replace('\u2029', '\\u2029'))


def render(boot):
    page = PAGE.read_text(encoding='utf-8')
    if PLACEHOLDER not in page:
        raise ValueError('The page template is missing its boot placeholder')
    return page.replace(PLACEHOLDER, embed(boot), 1)


def write_snapshot(project, target):
    boot = {'mode': 'snapshot', 'state': snapshot_state(project), 'taken': run_log.now()}
    target = Path(target)
    if target.resolve().parent == (Path(project) / '.shipyard').resolve():
        run_log.prepare(project)
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.is_symlink():
        raise ValueError('Refusing a symlinked snapshot path')
    target.write_text(render(boot), encoding='utf-8')
    return {'mode': 'web_snapshot', 'path': str(target.resolve()), 'taken': boot['taken']}


class Handler(http.server.BaseHTTPRequestHandler):
    server_version = 'shipyard-web'
    protocol_version = 'HTTP/1.1'

    def log_message(self, format, *args):  # keep the host's output clean
        return

    def send(self, status, body, content_type='application/json; charset=utf-8'):
        data = body if isinstance(body, bytes) else body.encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.end_headers()
        self.wfile.write(data)

    def json(self, status, value):
        self.send(status, json.dumps(value, ensure_ascii=False))

    def authorized(self, query):
        supplied = self.headers.get('X-Shipyard-Token') or (query.get('token') or [''])[0]
        return hmac.compare_digest(supplied.encode(), self.server.token.encode())

    def local_host(self):
        # Blocks DNS rebinding: a page on another name cannot reach this server.
        host = urlparse(f"http://{self.headers.get('Host', '')}").hostname
        return host in LOOPBACK

    def same_origin(self):
        origin = self.headers.get('Origin')
        if origin is None:
            return True
        parsed = urlparse(origin)
        return parsed.hostname in LOOPBACK and parsed.port == self.server.server_address[1]

    def do_GET(self):
        url = urlparse(self.path)
        if not self.local_host():
            return self.json(421, {'error': 'Open the page at the address Shipyard printed'})
        if url.path == '/':
            boot = {'mode': 'live', 'state': snapshot_state(self.server.project)}
            page = render(boot)
            self.send(200, page, 'text/html; charset=utf-8')
        elif url.path == '/state':
            self.json(200, snapshot_state(self.server.project))
        elif url.path == '/events':
            self.stream()
        elif url.path == '/healthz':
            self.json(200, {'ok': True})
        else:
            self.json(404, {'error': 'not found'})

    def stream(self):
        self.send_response(200)
        self.send_header('Content-Type', 'text/event-stream; charset=utf-8')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Connection', 'close')
        self.end_headers()
        self.close_connection = True
        last, quiet = None, 0.0
        try:
            while not self.server.stopping.is_set():
                current = signature(self.server.project)
                if current != last:
                    last = current
                    payload = json.dumps(snapshot_state(self.server.project), ensure_ascii=False)
                    self.wfile.write(f'data: {payload}\n\n'.encode('utf-8'))
                    self.wfile.flush()
                    quiet = 0.0
                elif quiet >= HEARTBEAT:
                    self.wfile.write(b': keep-alive\n\n')
                    self.wfile.flush()
                    quiet = 0.0
                time.sleep(POLL)
                quiet += POLL
                if self.server.once:
                    return
        except (BrokenPipeError, ConnectionResetError):
            return

    def do_POST(self):
        url = urlparse(self.path)
        if url.path != '/command':
            return self.json(404, {'error': 'not found'})
        if not self.local_host():
            return self.json(421, {'error': 'Open the page at the address Shipyard printed'})
        if not self.same_origin() or not self.authorized(parse_qs(url.query)):
            return self.json(403, {'error': 'This page was not opened from the link Shipyard printed'})
        length = int(self.headers.get('Content-Length') or 0)
        if length <= 0 or length > MAX_BODY:
            return self.json(400, {'error': 'Empty or oversized command'})
        try:
            command = json.loads(self.rfile.read(length))
            stored = run_log.submit(self.server.project, command)
        except (ValueError, OSError) as error:
            return self.json(400, {'error': str(error)})
        self.json(200, {'queued': stored})


class Server(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address, project, token, once=False):
        self.address_family = socket.AF_INET6 if ':' in address[0] else socket.AF_INET
        super().__init__(address, Handler)
        self.project = Path(project)
        self.token = token
        self.once = once
        self.stopping = threading.Event()

    def handle_error(self, request, client_address):
        if isinstance(sys.exc_info()[1], (BrokenPipeError, ConnectionResetError)):
            return  # the browser closed the tab or the stream
        super().handle_error(request, client_address)


def start(project, host='127.0.0.1', port=DEFAULT_PORT, token=None, once=False):
    if host not in LOOPBACK:
        raise ValueError('The live page listens on loopback only; use port forwarding to view it elsewhere')
    if not Path(project).is_dir():
        raise ValueError(f'Not a directory: {project}')
    token = token or secrets.token_urlsafe(16)
    try:
        server = Server((host, port), project, token, once)
    except OSError:
        if port == 0:
            raise
        server = Server((host, 0), project, token, once)  # the usual port is taken
    return server


def url_for(server):
    host, port = server.server_address[:2]
    shown = f'[{host}]' if ':' in host else host
    return f'http://{shown}:{port}/?token={server.token}'


def parser():
    result = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    result.add_argument('--project', required=True, type=Path)
    result.add_argument('--port', type=int, default=DEFAULT_PORT)
    result.add_argument('--host', default='127.0.0.1', choices=LOOPBACK)
    result.add_argument('--snapshot', type=Path, metavar='FILE', help='Write a static HTML file and exit')
    return result


def main(argv=None):
    args = parser().parse_args(argv)
    try:
        if args.snapshot is not None:
            print(json.dumps(write_snapshot(args.project, args.snapshot), ensure_ascii=False))
            return 0
        server = start(args.project, args.host, args.port)
    except (ValueError, OSError) as error:
        print(f'Shipyard web rejected: {error}', file=sys.stderr)
        return 1
    print(json.dumps({'mode': 'web_live', 'url': url_for(server), 'port': server.server_address[1],
                      'project': str(args.project.resolve())}, ensure_ascii=False), flush=True)
    try:
        server.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        server.stopping.set()
        server.server_close()
    return 0


if __name__ == '__main__':
    sys.exit(main())
