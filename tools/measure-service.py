#!/usr/bin/env python3
"""Measure the backlog service: time and git calls per request (perf-etc slice 3).

Sandbox bare repo with a long BACKLOG.md and a fake Supabase; touches nothing in /srv.
Git calls are counted by a logging `git` wrapper put first on the service's PATH.
Usage: python3 tools/measure-service.py [repo root] [BACKLOG.md entries, default 2000]
"""
import json, os, socket, stat, subprocess, sys, tempfile, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
N = int(sys.argv[2]) if len(sys.argv) > 2 else 2000
SERVICE = os.path.join(ROOT, 'tools', 'backlog-service', 'backlog_service.py')


class Fake(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == '/auth/v1/user':
            return self.reply({'id': 'u', 'email': 'dev@example.com'})
        self.reply([{'username': 'dev'}])

    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length', '0')))
        self.reply(True)


def sh(*a, cwd=None):
    return subprocess.run(a, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def call(port, method, path, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request('http://127.0.0.1:%d%s' % (port, path), data=data, method=method)
    req.add_header('Authorization', 'Bearer t')
    if data:
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')


tmp = tempfile.mkdtemp(prefix='measure-service-')
root = os.path.join(tmp, 'git'); os.makedirs(root)
bare = os.path.join(root, 'demo.git')
sh('git', 'init', '-q', '--bare', '-b', 'main', bare)
work = os.path.join(tmp, 'work')
sh('git', 'clone', '-q', bare, work)
sh('git', 'config', 'user.name', 'T', cwd=work); sh('git', 'config', 'user.email', 't@example.com', cwd=work)
text = '# Backlog\n\n## Bugs\n' + ''.join('- [ ] (R261211) entry %d with some words in it\n' % i for i in range(N))
open(os.path.join(work, 'BACKLOG.md'), 'w').write(text)
open(os.path.join(work, 'HISTORY.md'), 'w').write('# History\n' + ''.join('- 2026-12-01 10:00 | main | line %d\n' % i for i in range(N)))
sh('git', 'add', '.', cwd=work); sh('git', 'commit', '-q', '-m', 'start', cwd=work); sh('git', 'push', '-q', 'origin', 'main', cwd=work)

gitlog = os.path.join(tmp, 'git-calls.log')
wrap = os.path.join(tmp, 'bin'); os.makedirs(wrap)
real = sh('which', 'git')
w = os.path.join(wrap, 'git')
open(w, 'w').write('#!/bin/sh\necho "$@" >> %s\nexec %s "$@"\n' % (gitlog, real))
os.chmod(w, os.stat(w).st_mode | stat.S_IXUSR)

sb = ThreadingHTTPServer(('127.0.0.1', 0), Fake)
threading.Thread(target=sb.serve_forever, daemon=True).start()
s = socket.socket(); s.bind(('127.0.0.1', 0)); port = s.getsockname()[1]; s.close()
env = dict(os.environ, PATH=wrap + os.pathsep + os.environ['PATH'], GIT_ROOT=root, PORT=str(port),
           SUPABASE_URL='http://127.0.0.1:%d' % sb.server_port, SUPABASE_KEY='k')
svc = subprocess.Popen([sys.executable, '-I', SERVICE], env=env, stderr=subprocess.DEVNULL)
try:
    for _ in range(50):
        try:
            socket.create_connection(('127.0.0.1', port), timeout=0.2).close(); break
        except OSError:
            time.sleep(0.1)

    def measure(label, fn, reps=5):
        ts, calls = [], []
        for _ in range(reps):
            open(gitlog, 'w').close()
            t = time.perf_counter(); st = fn(); ts.append((time.perf_counter() - t) * 1000)
            calls.append(len(open(gitlog).read().splitlines()))
        ts.sort()
        print('%-14s status %s  median %6.1f ms  git calls %s' % (label, st, ts[len(ts) // 2], calls[-1]))

    A = '/api/backlog'
    print('BACKLOG.md entries: %d (%d KB)' % (N, len(text) // 1024))
    measure('list', lambda: call(port, 'GET', A + '/repos')[0])
    measure('load', lambda: call(port, 'GET', A + '/demo')[0])
    n = [0]

    def save():
        base = call(port, 'GET', A + '/demo')[1]['commit']
        n[0] += 1
        open(gitlog, 'w').close()
        return call(port, 'PUT', A + '/demo', {'base': base, 'text': text + '- [ ] (R261211) added %d\n' % n[0], 'summary': 'm %d' % n[0]})[0]
    measure('save', save)
    stale = sh('git', '-C', bare, 'rev-parse', 'main~1')
    measure('save 409', lambda: call(port, 'PUT', A + '/demo', {'base': stale, 'text': text + 'x\n', 'summary': 's'})[0])
finally:
    svc.terminate()
