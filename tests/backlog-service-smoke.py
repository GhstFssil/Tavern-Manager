#!/usr/bin/env python3
"""Smoke test for tools/backlog-service (C1): list, load, save, 409, sign-in.

Runs against sandbox bare repos in a temp folder and a fake Supabase; touches
nothing in /srv. Usage: python3 tests/backlog-service-smoke.py [repo root]
"""
import datetime
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
SERVICE = os.path.join(ROOT, 'tools', 'backlog-service', 'backlog_service.py')

USERS = {  # token -> (auth user, is_dev, profile username)
    'dev-token': ({'id': 'u-dev', 'email': 'ricky@example.com'}, True, 'ricky'),
    'user-token': ({'id': 'u-user', 'email': 'pat@example.com'}, False, 'pat'),
}
supabase_calls = []
passed = failed = 0


def SHA_LIKE(v):
    return isinstance(v, str) and len(v) == 40


def check(name, ok, detail=''):
    global passed, failed
    if ok:
        passed += 1
        print('PASS', name)
    else:
        failed += 1
        print('FAIL', name, detail)


class FakeSupabase(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def reply(self, status, obj):
        b = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def who(self):
        supabase_calls.append(self.path)
        if self.headers.get('apikey') != 'pub-key':
            return 'nokey'
        tok = self.headers.get('Authorization', '')[7:]
        if tok == 'boom-token':
            return 'boom'
        return USERS.get(tok)

    def do_GET(self):
        u = self.who()
        if u == 'boom':
            return self.reply(500, {})
        if not isinstance(u, tuple):
            return self.reply(401, {'msg': 'invalid JWT'})
        if self.path == '/auth/v1/user':
            return self.reply(200, u[0])
        if self.path.startswith('/rest/v1/profiles'):
            return self.reply(200, [{'username': u[2]}] if ('eq.' + u[0]['id']) in self.path else [])
        self.reply(404, {})

    def do_POST(self):
        u = self.who()
        self.rfile.read(int(self.headers.get('Content-Length', '0')))
        if self.path == '/rest/v1/rpc/is_dev' and isinstance(u, tuple):
            return self.reply(200, u[1])
        self.reply(401, {})


def free_port():
    s = socket.socket()
    s.bind(('127.0.0.1', 0))
    p = s.getsockname()[1]
    s.close()
    return p


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True).stdout.strip()


def make_repos(tmp):
    root = os.path.join(tmp, 'git')
    os.makedirs(root)
    bare = os.path.join(root, 'demo.git')
    sh('git', 'init', '-q', '--bare', '-b', 'main', bare)
    work = os.path.join(tmp, 'work')
    sh('git', 'clone', '-q', bare, work)
    sh('git', 'config', 'user.name', 'Test', cwd=work)
    sh('git', 'config', 'user.email', 'test@example.com', cwd=work)
    with open(os.path.join(work, 'BACKLOG.md'), 'w') as f:
        f.write('# Backlog\n\n## Bugs\n- [ ] (R261211) old bug\n')
    with open(os.path.join(work, 'HISTORY.md'), 'w') as f:
        f.write('# History\n- 2026-12-01 10:00 | main | start\n')
    with open(os.path.join(work, 'app.js'), 'w') as f:
        f.write('var x = 1;\n')
    sh('git', 'add', '.', cwd=work)
    sh('git', 'commit', '-q', '-m', 'start', cwd=work)
    sh('git', 'push', '-q', 'origin', 'main', cwd=work)
    hook = os.path.join(bare, 'hooks', 'post-receive')
    marker = os.path.join(tmp, 'hook.log')
    with open(hook, 'w') as f:
        f.write('#!/bin/sh\nwhile read old new ref; do echo "$(basename "$PWD") $old $new $ref" >> %s; done\n' % marker)
    os.chmod(hook, 0o755)
    os.makedirs(os.path.join(root, 'not-a-repo'))           # ignored: no .git suffix
    return root, bare, work, marker


def call(port, method, path, token=None, body=None):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request('http://127.0.0.1:%d%s' % (port, path), data=data, method=method)
    if token:
        req.add_header('Authorization', 'Bearer ' + token)
    if data is not None:
        req.add_header('Content-Type', 'application/json')
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return r.status, json.loads(r.read())
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b'{}')


def day_check(tmp, env):
    """The interval map's rows at a fixed time of day, from day_plan() itself (the service picks "now")."""
    code = '''
import json, sys, datetime
sys.path.insert(0, sys.argv[1])
import backlog_service as s
now = datetime.datetime(2026, 12, 13, 12, 50, tzinfo=s.TZ)
table = [t if t[1:3] != ('demo', 'docs') else ('tavern-docs',) + t[1:] for t in s.sweep_table()]   # the cycle's docs key
print(json.dumps(s.day_plan(s.sweep_logs(), table, now)))
'''
    state = os.path.join(tmp, 'cycle-state.json')
    with open(state) as f:
        was = f.read()
    with open(state, 'w') as f:
        json.dump({'next': {'at': '2026-12-13 12:45', 'interval': 45}, 'done': [], 'docs': '2026-12-12',
                   'running': {'key': 'demo-backlog', 'at': '2026-12-13 12:45'}}, f)
    out = subprocess.run([sys.executable, '-I', '-B', '-c', code, os.path.dirname(os.path.abspath(SERVICE))], env=env, capture_output=True, text=True, timeout=30)
    with open(state, 'w') as f:
        f.write(was)
    rows = [(r['at'], r['state'], r['name'], r['why']) for r in json.loads(out.stdout or '{"rows": []}')['rows']]
    check('day map: the run done, the one going, then the slots left (the reboot idle, docs last)',
          rows[:4] == [('06:00', 'ran', 'docs benchmark', None), ('12:45', 'running', 'backlog', None),
                       ('13:30', 'idle', None, 'the 13:30 reboot'), ('14:15', 'planned', 'test suite', None)]
          and rows[4][2] == 'backlog' and rows[-1] == ('23:15', 'planned', 'docs benchmark', None)
          and [r[2] for r in rows[3:]].count('docs benchmark') == 1, (rows, out.stderr))


def main():
    tmp = tempfile.mkdtemp(prefix='backlog-smoke-')
    git_root, bare, work, marker = make_repos(tmp)
    rel = os.path.join(tmp, 'releases')
    for repo, tag, name, text in (('bsh-companion', 'v7', 'campaigns.sql', 'old\n'), ('bsh-companion', 'v7.1', 'campaigns.sql', 'new\n'),
                                  ('bsh-companion', 'v10', 'notes.md', 'no sql here\n'), ('bsh-companion', 'latest', 'campaigns.sql', 'not a tag\n'),
                                  ('lifebrained', 'v6', 'supabase-setup.sql', 'same\n'), ('lifebrained', 'v7', 'supabase-setup.sql', 'same\n'),
                                  ('poly-runner', 'v9', 'campaigns.sql', 'no sql repo\n')):
        os.makedirs(os.path.join(rel, repo, tag), exist_ok=True)
        with open(os.path.join(rel, repo, tag, name), 'w') as f:
            f.write(text)
    logs = os.path.join(tmp, 'logs')
    os.makedirs(logs)
    for name, text in (('2026-12-11-demo-docs.md', '# x\nSweep: docs benchmark (demo). Started 2026-12-11 18:11, ended 18:15 (4 min), finished. Whole session: x.log\n\nall good\n'),
                       ('2026-12-12-demo-backlog.md', '# x\nSweep: backlog (demo). Started 2026-12-12 00:00, ended 00:34 (34 min), finished. Whole session: x.log\n'),
                       ('2026-12-12-demo-tests.md', '# x\nSweep: test suite (demo). Started 2026-12-12 03:40, ended 03:40 (0 min), exited with code 1. Whole session: x.log\n'),
                       ('2026-12-12-demo-odd.md', 'no header here\n'),
                       ('2026-12-12-demo-tests.log', 'the whole session\n'), ('notes.md', 'not a sweep log\n')):
        with open(os.path.join(logs, name), 'w') as f:
            f.write(text)
    os.symlink(os.path.join(logs, 'notes.md'), os.path.join(logs, '2026-12-13-demo-link.md'))
    with open(os.path.join(rel, 'bsh-companion', 'v7.1', 'release.json'), 'w') as f:
        json.dump({'tag': 'v7.1', 'date': '2026-12-12T01:20:59Z'}, f)
    sb = ThreadingHTTPServer(('127.0.0.1', 0), FakeSupabase)
    threading.Thread(target=sb.serve_forever, daemon=True).start()
    port = free_port()
    env = dict(os.environ, GIT_ROOT=git_root, SUPABASE_URL='http://127.0.0.1:%d' % sb.server_port,
               SUPABASE_KEY='pub-key', PORT=str(port), RELEASES_ROOT=rel, SWEEP_LOGS=logs,
               SWEEP_LOCK=os.path.join(tmp, 'sweep.lock'), SWEEP_SCRIPT=os.path.join(tmp, 'nightly'), SWEEP_CYCLE=os.path.join(tmp, 'cycle-state.json'),
               SWEEP_PAUSE=os.path.join(tmp, 'paused'),
               SWEEP_CYCLE_SCRIPT=os.path.join(ROOT, 'tools', 'server', 'cycle'),
               SCORECARD_REPO='demo', SWEEP_STATS=os.path.join(ROOT, 'tools', 'sweep-stats.py'))
    logf = open(os.path.join(tmp, 'service.log'), 'w')
    svc = subprocess.Popen([sys.executable, '-I', SERVICE], env=env, stderr=logf)
    try:
        for _ in range(50):
            try:
                socket.create_connection(('127.0.0.1', port), timeout=0.2).close()
                break
            except OSError:
                time.sleep(0.1)
        A = '/api/backlog'

        # sign-in
        s, b = call(port, 'GET', A + '/repos')
        check('no token: 401', s == 401, (s, b))
        s, b = call(port, 'GET', A + '/repos', 'bad-token')
        check('bad token: 401', s == 401, (s, b))
        s, b = call(port, 'GET', A + '/repos', 'user-token')
        check('user account: 403 on list', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/demo', 'user-token')
        check('user account: 403 on load', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/demo', 'boom-token')
        check('Supabase error: 502', s == 502, (s, b))

        # list and load
        s, b = call(port, 'GET', A + '/repos', 'dev-token')
        check('dev: list repos', s == 200 and b.get('repos') == ['demo'], (s, b))
        s, b = call(port, 'GET', A + '/demo', 'dev-token')
        head0 = sh('git', '-C', bare, 'rev-parse', 'main')
        check('dev: load BACKLOG.md at main', s == 200 and b.get('commit') == head0
              and b.get('text', '').endswith('old bug\n'), (s, b))
        s, _ = call(port, 'GET', A + '/nope', 'dev-token')
        check('unknown repo: 404', s == 404)
        s, _ = call(port, 'GET', A + '/..%2Fx', 'dev-token')
        check('odd repo name: 404', s == 404)
        s, _ = call(port, 'POST', A + '/demo', 'dev-token', {})
        check('POST: 405', s == 405)

        # save
        new_text = '# Backlog\r\n\r\n## Bugs\r\n- [ ] (R261211) old bug\r\n- [ ] (R261211) new bug'
        s, b = call(port, 'PUT', A + '/demo', 'user-token', {'base': head0, 'text': new_text, 'summary': 'x'})
        check('user account: 403 on save', s == 403, (s, b))
        s, b = call(port, 'PUT', A + '/demo', 'dev-token', {'base': head0, 'text': new_text, 'summary': ''})
        check('empty summary: 400', s == 400, (s, b))
        s, b = call(port, 'PUT', A + '/demo', 'dev-token', {'base': 'abc', 'text': new_text, 'summary': 'x'})
        check('bad base: 400', s == 400, (s, b))
        s, b = call(port, 'PUT', A + '/demo', 'dev-token',
                    {'base': head0, 'text': '# Backlog\n\n## Bugs\n- [ ] (R261211) old bug\n', 'summary': 'x'})
        check('unchanged text: 422', s == 422, (s, b))
        s, b = call(port, 'PUT', A + '/demo', 'dev-token',
                    {'base': head0, 'text': new_text, 'summary': '  added the\n new bug  '})
        head1 = sh('git', '-C', bare, 'rev-parse', 'main')
        check('dev: save', s == 200 and b.get('commit') == head1 and head1 != head0, (s, b))
        check('one commit on top of base', sh('git', '-C', bare, 'rev-parse', 'main^') == head0)
        files = sh('git', '-C', bare, 'diff', '--name-only', head0, head1).split()
        check('only BACKLOG.md and HISTORY.md changed', files == ['BACKLOG.md', 'HISTORY.md'], files)
        saved = sh('git', '-C', bare, 'show', 'main:BACKLOG.md')
        check('text saved with LF endings', saved.endswith('new bug') and '\r' not in saved, repr(saved))
        raw = subprocess.run(['git', '-C', bare, 'show', 'main:BACKLOG.md'], capture_output=True).stdout
        check('trailing newline added', raw.endswith(b'new bug\n'))
        hist = sh('git', '-C', bare, 'show', 'main:HISTORY.md').splitlines()
        check('HISTORY.md: earlier lines kept', hist[:2] == ['# History', '- 2026-12-01 10:00 | main | start'], hist)
        check('HISTORY.md: one new line', len(hist) == 3 and hist[2].startswith('- 20')
              and hist[2].endswith('| main (backlog editor) | BACKLOG: added the new bug (ricky)'), hist)
        author = sh('git', '-C', bare, 'log', '-1', '--format=%an|%s', 'main')
        check('commit author and message', author == 'ricky|BACKLOG: added the new bug', author)
        check('app.js untouched', sh('git', '-C', bare, 'show', 'main:app.js') == 'var x = 1;')
        hook_lines = open(marker).read().splitlines() if os.path.exists(marker) else []
        check('post-receive hook ran for main', any(l == 'demo.git %s %s refs/heads/main' % (head0, head1)
                                                    for l in hook_lines), hook_lines)

        # 409: a second editor still holding the old commit
        s, b = call(port, 'PUT', A + '/demo', 'dev-token', {'base': head0, 'text': 'stale\n', 'summary': 'stale'})
        check('stale base: 409 with the latest', s == 409 and b.get('commit') == head1
              and b.get('text', '').endswith('new bug\n'), (s, b))
        check('409 saved nothing', sh('git', '-C', bare, 'rev-parse', 'main') == head1)

        # someone pushes from elsewhere; the editor's load is now stale too
        sh('git', 'pull', '-q', 'origin', 'main', cwd=work)
        with open(os.path.join(work, 'app.js'), 'w') as f:
            f.write('var x = 2;\n')
        sh('git', 'commit', '-q', '-am', 'elsewhere', cwd=work)
        sh('git', 'push', '-q', 'origin', 'main', cwd=work)
        s, b = call(port, 'PUT', A + '/demo', 'dev-token', {'base': head1, 'text': 'late\n', 'summary': 'late'})
        check('push from elsewhere: 409', s == 409, (s, b))

        # docs reader: read-only, .md only, main / next / Nightly-* only
        sh('git', 'pull', '-q', 'origin', 'main', cwd=work)
        os.makedirs(os.path.join(work, 'sweep-reports'))
        with open(os.path.join(work, 'sweep-reports', '2026-12-11-backlog.md'), 'w') as f:
            f.write('# report\n')
        sh('git', 'checkout', '-q', '-b', 'Nightly-backlog', cwd=work)
        sh('git', 'add', '.', cwd=work)
        sh('git', 'commit', '-q', '-m', 'report', cwd=work)
        sh('git', 'push', '-q', 'origin', 'Nightly-backlog', cwd=work)
        sh('git', 'push', '-q', 'origin', 'main:next', 'main:claude/other', cwd=work)
        mainc = sh('git', '-C', bare, 'rev-parse', 'main')
        s, b = call(port, 'GET', A + '/docs/demo', 'user-token')
        check('docs: user account 403', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/docs/demo', 'dev-token')
        names = [x['name'] for x in b.get('branches', [])]
        check('docs: main, next, Nightly-* only, in order', s == 200 and names == ['main', 'next', 'Nightly-backlog'], (s, b))
        nb = b['branches'][2]['files'] if s == 200 else []
        check('docs: .md files only, top level first',
              [f['path'] for f in nb] == ['BACKLOG.md', 'HISTORY.md', 'sweep-reports/2026-12-11-backlog.md'], nb)
        s, b = call(port, 'GET', A + '/docs/demo/file?branch=Nightly-backlog&path=sweep-reports/2026-12-11-backlog.md', 'dev-token')
        check('docs: a report from a nightly branch', s == 200 and b.get('text') == '# report\n' and b.get('branch') == 'Nightly-backlog', (s, b))
        s, b = call(port, 'GET', A + '/docs/demo/file?branch=main&path=BACKLOG.md', 'dev-token')
        check('docs: a doc on main', s == 200 and b.get('commit') == mainc and 'new bug' in b.get('text', ''), (s, b))
        for q, want in (('branch=main&path=app.js', 400), ('branch=main&path=../x.md', 400),
                        ('branch=claude/other&path=BACKLOG.md', 400), ('branch=gone&path=BACKLOG.md', 400),
                        ('branch=main&path=nope.md', 404), ('branch=main&path=sweep-reports/2026-12-11-backlog.md', 404)):
            s, b = call(port, 'GET', A + '/docs/demo/file?' + q, 'dev-token')
            check('docs: refused %s -> %d' % (q, want), s == want, (s, b))
        s, _ = call(port, 'PUT', A + '/docs/demo', 'dev-token', {})
        check('docs: PUT 405', s == 405)
        check('docs: reading changed nothing', sh('git', '-C', bare, 'rev-parse', 'main') == mainc)

        # release SQL files: newest release that has one, compared with the one before
        s, b = call(port, 'GET', A + '/sql', 'user-token')
        check('sql: user account 403', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/sql', 'dev-token')
        fs = {f['repo']: f for f in b.get('files', [])}
        check('sql: only the repos with SQL files', s == 200 and sorted(fs) == ['bsh-companion', 'lifebrained'], (s, b))
        check('sql: BSH newest tag by version, changed since v7',
              fs.get('bsh-companion', {}) == {'repo': 'bsh-companion', 'file': 'campaigns.sql', 'tag': 'v7.1', 'date': '2026-12-12T01:20:59Z',
                                              'size': 4, 'previous': 'v7', 'changed': True}, fs.get('bsh-companion'))
        check('sql: Lifebrained unchanged since v6', fs.get('lifebrained', {}).get('tag') == 'v7'
              and fs['lifebrained'].get('changed') is False and fs['lifebrained'].get('date') is None, fs.get('lifebrained'))
        s, b = call(port, 'GET', A + '/sql/bsh-companion', 'dev-token')
        check('sql: download the newest file', s == 200 and b == {'repo': 'bsh-companion', 'file': 'campaigns.sql', 'tag': 'v7.1', 'text': 'new\n'}, (s, b))
        s, b = call(port, 'GET', A + '/sql/bsh-companion', 'user-token')
        check('sql: download, user account 403', s == 403, (s, b))
        for q in ('/sql/poly-runner', '/sql/demo', '/sql/..%2Fx'):
            s, b = call(port, 'GET', A + q, 'dev-token')
            check('sql: refused %s -> 404' % q, s == 404, (s, b))
        s, _ = call(port, 'PUT', A + '/sql/bsh-companion', 'dev-token', {})
        check('sql: PUT 405', s == 405)
        shutil.rmtree(os.path.join(rel, 'lifebrained', 'v6'))
        s, b = call(port, 'GET', A + '/sql', 'dev-token')
        lb = [f for f in b.get('files', []) if f['repo'] == 'lifebrained']
        check('sql: a first release has no previous', lb and lb[0]['previous'] is None and lb[0]['changed'] is None, b)

        # sweep logs: the .md summaries only, newest first, with how each ended
        s, b = call(port, 'GET', A + '/logs', 'user-token')
        check('logs: user account 403', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/logs', 'dev-token')
        ls = b.get('logs', [])
        check('logs: summaries only, newest first', s == 200 and [l['name'] for l in ls] ==
              ['2026-12-12-demo-tests.md', '2026-12-12-demo-backlog.md', '2026-12-12-demo-odd.md', '2026-12-11-demo-docs.md'], (s, b))
        check('logs: header read', ls and ls[0]['repo'] == 'demo' and ls[0]['sweep'] == 'test suite' and ls[0]['status'] == 'exited with code 1'
              and ls[0]['ok'] is False and ls[1]['ok'] is True and ls[1]['ended'] == '00:34 (34 min)' and ls[0]['started'] == '2026-12-12 03:40', ls[:2])
        check('logs: no header still listed', len(ls) > 2 and ls[2]['ok'] is None and ls[2]['sweep'] == 'demo-odd', ls[2:3])
        s, b = call(port, 'GET', A + '/logs/file?name=2026-12-11-demo-docs.md', 'dev-token')
        check('logs: read one', s == 200 and b.get('text', '').endswith('all good\n'), (s, b))
        for q, want in (('2026-12-12-demo-tests.log', 400), ('notes.md', 400), ('..%2Fx.md', 400), ('', 400),
                        ('2026-12-13-demo-link.md', 404), ('2026-12-14-demo-gone.md', 404)):
            s, b = call(port, 'GET', A + '/logs/file?name=' + q, 'dev-token')
            check('logs: refused %r -> %d' % (q, want), s == want, (s, b))
        s, _ = call(port, 'PUT', A + '/logs', 'dev-token', {})
        check('logs: PUT 405', s == 405)

        # the running sweep: only while the run lock is held, read from its live .log, no commands or thinking
        lock = os.path.join(tmp, 'sweep.lock')
        with open(os.path.join(tmp, 'nightly'), 'w') as f:
            f.write("SWEEPS='demo-backlog|demo|backlog|SWEEP-BACKLOG.md|backlog|Ricky'\"'\"'s demo\n"
                    "demo-tests|demo|tests|SWEEP-TESTS.md|test suite|Ricky'\"'\"'s demo\n"
                    "demo-docs|demo|docs|SWEEP-DOCS.md|docs benchmark|Ricky'\"'\"'s demo'\n")
        old = os.path.join(logs, '2026-12-12-demo-tests.log')   # finished: its .md is newer
        os.utime(old, (time.time() - 7200, time.time() - 7200))
        now = time.time()
        t0 = datetime.datetime.fromtimestamp(now - 600, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        t1 = datetime.datetime.fromtimestamp(now - 60, datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%S.000Z')
        ev = [{'type': 'system', 'subtype': 'init', 'written_at': t0},
              {'type': 'assistant', 'timestamp': t1, 'message': {'content': [{'type': 'thinking', 'thinking': 'private thoughts'},
                  {'type': 'text', 'text': 'Reading the rules.'}, {'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'secret-cmd', 'description': 'Run the tests'}}]}},
              {'type': 'assistant', 'timestamp': t1, 'parent_tool_use_id': 'x', 'message': {'content': [{'type': 'text', 'text': 'a subagent'},
                  {'type': 'tool_use', 'name': 'Bash', 'input': {'command': 'sub-cmd'}}]}},
              {'type': 'assistant', 'timestamp': t1, 'message': {'content': [{'type': 'tool_use', 'name': 'Read', 'input': {'file_path': '/srv/sweeps/work/demo/app.js'}},
                  {'type': 'text', 'text': 'Building item one.'},
                  {'type': 'tool_use', 'name': 'TodoWrite', 'input': {'todos': [{'content': 'Item one', 'status': 'in_progress'}, {'content': 'Item two', 'status': 'pending'}]}}]}}]
        live = os.path.join(logs, '2026-12-13-demo-backlog.log')
        with open(live, 'w') as f:
            f.write('\n'.join(json.dumps(e) for e in ev) + '\nnot json\n')
        s, b = call(port, 'GET', A + '/logs/running', 'dev-token')
        check('running: no lock file, nothing running', s == 200 and b == {'running': None}, (s, b))
        open(lock, 'w').close()
        s, b = call(port, 'GET', A + '/logs/running', 'dev-token')
        check('running: lock free, nothing running', s == 200 and b == {'running': None}, (s, b))
        holder = subprocess.Popen([sys.executable, '-I', '-c', 'import fcntl,sys,time; f=open(sys.argv[1]); fcntl.flock(f, fcntl.LOCK_EX); print("held", flush=True); time.sleep(120)', lock],
                                  stdout=subprocess.PIPE)
        try:
            holder.stdout.readline()
            s, b = call(port, 'GET', A + '/logs/running', 'user-token')
            check('running: user account 403', s == 403, (s, b))
            s, b = call(port, 'GET', A + '/logs/running', 'dev-token')
            r = b.get('running') or {}
            check('running: the live log, named from the script', s == 200 and r.get('name') == '2026-12-13-demo-backlog.log' and r.get('repo') == 'demo'
                  and r.get('sweep') == 'backlog' and r.get('minutes') in (9, 10) and r.get('idle') == 0 and r.get('started'), r)
            check('running: steps newest first, subagents left out', r.get('tools') == 3 and [x['what'] for x in r.get('steps', [])] ==
                  ['Updated its task list', 'Read demo/app.js', 'Bash: Run the tests'], r.get('steps'))
            check('running: latest message and task list', r.get('message') == 'Building item one.' and r.get('todos') ==
                  [{'text': 'Item one', 'status': 'in_progress'}, {'text': 'Item two', 'status': 'pending'}], r)
            txt = json.dumps(b)
            check('running: no commands, thinking or subagent text', 'secret-cmd' not in txt and 'private' not in txt and 'sub-cmd' not in txt and 'a subagent' not in txt, txt)
            s, _ = call(port, 'POST', A + '/logs/running', 'dev-token', {})
            check('running: POST 405', s == 405)

            # the sweeps manager: the script's table, last runs, minutes, the branch over next
            sh('git', 'checkout', '-q', 'Nightly-backlog', cwd=work)   # made by the docs checks above
            os.makedirs(os.path.join(work, 'sweep-reports'), exist_ok=True)
            with open(os.path.join(work, 'sweep-reports', '2026-12-12-backlog.md'), 'w') as f:
                f.write('report\n')
            sh('git', 'add', '.', cwd=work)
            sh('git', 'commit', '-q', '-m', 'Nightly backlog 2026-12-12', cwd=work)
            sh('git', 'push', '-q', 'origin', 'Nightly-backlog', cwd=work)
            s, b = call(port, 'GET', A + '/sweeps', 'user-token')
            check('sweeps: user account 403', s == 403, (s, b))
            s, b = call(port, 'GET', A + '/sweeps', 'dev-token')
            w = {x['key']: x for x in b.get('sweeps', [])}
            check('sweeps: in the script order', s == 200 and [x['key'] for x in b['sweeps']] == ['demo-backlog', 'demo-tests', 'demo-docs'], (s, b))
            check('sweeps: running one marked', (b.get('running') or {}).get('name') == '2026-12-13-demo-backlog.log' and w['demo-backlog']['running'] and not w['demo-tests']['running'], b.get('running'))
            check('sweeps: last runs and minutes', w['demo-backlog']['last']['name'] == '2026-12-12-demo-backlog.md' and w['demo-backlog']['avg_minutes'] == 34
                  and w['demo-tests']['last']['ok'] is False and w['demo-tests']['runs'] == [{'date': '2026-12-12', 'minutes': 0, 'ok': False}], w)
            br = w['demo-backlog']['branch'] or {}
            ahead = int(sh('git', '-C', bare, 'rev-list', '--count', '--no-merges', 'next..Nightly-backlog'))
            check('sweeps: branch over next', br.get('name') == 'Nightly-backlog' and br.get('base') == 'next' and br.get('ahead') == ahead >= 2
                  and br['commits'][0].endswith('Nightly backlog 2026-12-12')
                  and br.get('reports') == ['sweep-reports/2026-12-11-backlog.md', 'sweep-reports/2026-12-12-backlog.md'], br)
            check('sweeps: no branch, docs has none', w['demo-tests']['branch'] is None and w['demo-docs']['branch'] is None, w)
            check('sweeps: last message without its header', w['demo-docs']['message'] == 'all good' and w['demo-backlog']['message'] == '', w)
            check('sweeps: no cycle state, cycle null', b.get('cycle') is None, b.get('cycle'))
            cyc_md = os.path.join(logs, '2026-12-13-0600-demo-docs.md')
            with open(cyc_md, 'w') as f:
                f.write('# x\nSweep: docs benchmark (demo). Started 2026-12-13 06:00, ended 06:05 (5 min), finished. Whole session: x.log\n\ncycle run\n')
            with open(os.path.join(tmp, 'cycle-state.json'), 'w') as f:
                json.dump({'next': {'at': '2026-12-13 06:45', 'interval': 45}, 'done': ['demo-backlog', 7], 'docs': '2026-12-13',
                           'last': {'key': 'demo-docs', 'at': '2026-12-13 06:00', 'ended': '06:05', 'rc': 0}}, f)
            s, b = call(port, 'GET', A + '/sweeps', 'dev-token')
            w = {x['key']: x for x in b.get('sweeps', [])}
            check('sweeps: a cycle run (<date>-HHMM-) is the sweep\'s last', s == 200 and w['demo-docs']['last']['name'] == '2026-12-13-0600-demo-docs.md'
                  and w['demo-docs']['message'] == 'cycle run' and [r['minutes'] for r in w['demo-docs']['runs']] == [5, 4], w.get('demo-docs'))
            check('sweeps: the cycle\'s next slot, interval and round', b.get('cycle') == {'next': '2026-12-13 06:45', 'interval': 45, 'done': ['demo-backlog'],
                  'docs': '2026-12-13', 'last': {'key': 'demo-docs', 'at': '2026-12-13 06:00', 'ended': '06:05', 'rc': 0}}, b.get('cycle'))
            check('sweeps: today\'s map is there, nothing from other days', (b.get('day') or {}).get('rows') is not None
                  and not [r for r in b['day']['rows'] if r['state'] in ('ran', 'failed')], b.get('day'))
            check('sweeps: no credit use, cap 0 without the dial', (b.get('credits') or {}).get('week_usd') == 0 and b['credits']['on'] is False
                  and b['credits']['cap'] == 0, b.get('credits'))
            day_check(tmp, env)
            s1, _ = call(port, 'PUT', A + '/pause', 'user-token', {'paused': True})
            s2, p1 = call(port, 'PUT', A + '/pause', 'dev-token', {'paused': True})
            _, b1 = call(port, 'GET', A + '/sweeps', 'dev-token')
            check('pause: dev only, then paused until resumed', s1 == 403 and s2 == 200 and p1['pause']['until'] is None and b1['pause'] == p1['pause']
                  and os.path.isfile(env['SWEEP_PAUSE']), (s1, s2, p1, b1.get('pause')))
            s3, _ = call(port, 'PUT', A + '/pause', 'dev-token', {'paused': 'no'})
            s4, p2 = call(port, 'PUT', A + '/pause', 'dev-token', {'paused': False})
            check('pause: bad body 400, resume clears it', s3 == 400 and s4 == 200 and p2['pause'] is None and not os.path.exists(env['SWEEP_PAUSE']), (s3, s4, p2))
            os.remove(cyc_md)
            s, _ = call(port, 'PUT', A + '/sweeps', 'dev-token', {})
            check('sweeps: PUT 405', s == 405)

            with open(live[:-4] + '.md', 'w') as f:   # that sweep ended, the next one hasn't started its log
                f.write('# x\n')
            s, b = call(port, 'GET', A + '/logs/running', 'dev-token')
            check('running: between two sweeps', s == 200 and b['running'] and b['running']['name'] is None, b)
        finally:
            holder.kill()
            holder.wait()
        s, b = call(port, 'GET', A + '/logs/running', 'dev-token')
        check('running: lock let go, nothing running', s == 200 and b == {'running': None}, (s, b))

        # trends: the scorecard's tables on main, summed by tools/sweep-stats.py
        s, b = call(port, 'GET', A + '/trends', 'dev-token')
        check('trends: no scorecard yet, empty', s == 200 and b['docs']['rows'] == [] and b['sweeps']['rows'] == [] and b['backlog']['rows'] == []
              and b['progress']['rows'] == [] and [h['status'] for h in b['health']] == ['none'] * 4, (s, b))
        sh('git', 'checkout', '-q', 'main', cwd=work)
        sh('git', 'fetch', '-q', 'origin', cwd=work)
        sh('git', 'reset', '-q', '--hard', 'origin/main', cwd=work)
        with open(os.path.join(work, 'DOCS-SCORECARD.md'), 'w') as f:
            f.write('# Docs scorecard\n\n## Scores\n| Night | Demo | Other | Worst problem tonight |\n|---|---|---|---|\n'
                    '| 2026-12-11 | 6/8 | - | a problem |\n| 2026-12-12 | 7/8 | 3/4 | another |\n\n## Sweep efficiency\n(table)\n\n### Stats by nights\n'
                    '| Night | Sweep | Ended | Own | Min | Turns | Tokens k | Out k | Cost $ | Commits | Files | Lines | Impact |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|\n'
                    '| 2026-12-11 | demo backlog | ok | 80 | 10 | 20 | 1000 | 10 | 1.00 | 2 | 3 | 40 | 2 |\n'
                    '| 2026-12-12 | demo backlog | ok | 90 | 20 | 20 | 1000 | 10 | 2.00 | 2 | 3 | 40 | 2 |\n'
                    '| 2026-12-12 | demo tests | code 1 | 70 | 5 | 5 | 100 | 1 | 0.50 | 0 | 0 | 0 | ? |\n\n'
                    '### Backlog by nights\n| Night | Repo | Questions | Items | Q added | Q removed | Items added | Items removed |\n|---|---|---|---|---|---|---|---|\n'
                    '| 2026-12-11 | demo | 1 | 3 | 0 | 0 | 0 | 0 |\n| 2026-12-12 | demo | 2 | 2 | 1 | 0 | 0 | 1 |\n\n'
                    '### Progress by nights\n| Night | Repo | Completed | Answered | Built | Added | Asked | Resolved | Own |\n|---|---|---|---|---|---|---|---|---|\n'
                    '| 2026-12-11 | demo | 0 | 0 | - | - | - | - | - |\n| 2026-12-12 | demo | 1 | 2 | 1 | 0 | 1 | 0 | 3 |\n\n'
                    '### Usage by nights\n| Night | Sweep | Start % | End % | Sweep % | Other use before % |\n|---|---|---|---|---|---|\n'
                    '| 2026-12-11 | demo backlog | 4 | 9 | 5 | - |\n| 2026-12-12 | demo backlog | 10 | 21 | 11 | 1 |\n')
        sh('git', 'add', 'DOCS-SCORECARD.md', cwd=work)
        sh('git', 'commit', '-q', '-m', 'scorecard', cwd=work)
        sh('git', 'push', '-q', 'origin', 'main', cwd=work)
        s, b = call(port, 'GET', A + '/trends', 'user-token')
        check('trends: user account 403', s == 403, (s, b))
        s, b = call(port, 'GET', A + '/trends', 'dev-token')
        check('trends: docs scores table', s == 200 and b['docs']['columns'] == ['Night', 'Demo', 'Other', 'Worst problem tonight'] and len(b['docs']['rows']) == 2
              and b['docs']['rows'][1][1] == '7/8' and SHA_LIKE(b.get('commit')), b.get('docs'))
        sr = b['sweeps']['rows']
        check('trends: sweep rows with stat scores', [r[-1] for r in sr] == [80, 70, None] and b['sweeps']['columns'][-1] == 'Stat', sr)
        check('trends: sweep summary and night totals', b['sweeps']['summary']['rows'][0][:5] == ['demo backlog', '2', '85', '75', '10']
              and [n['Night'] for n in b['sweeps']['nights']] == ['2026-12-11', '2026-12-12'] and b['sweeps']['nights'][1]['Cost $'] == 2.5, b['sweeps'])
        check('trends: backlog rows and summary', len(b['backlog']['rows']) == 2 and b['backlog']['summary']['rows'][-1][0] == 'All (night totals)', b['backlog'])
        pr = b['progress']
        check('trends: progress rows and readout', len(pr['rows']) == 2 and pr['summary']['columns'][2] == 'Completed'
              and pr['summary']['rows'][-1][:4] == ['All (night totals)', '2', '0.5', '1'] and pr['summary']['rows'][-1][6:8] == ['5.0', '5'], pr)
        check('trends: usage per day with its goal', [r[2] for r in b['usage']['rows']] == ['5', '11'] and b['usage']['goal'] == 12, b['usage'])
        cy = b['usage'].get('cycles') or {}
        check('trends: usage per cycle (an old night each, the averages row left out)', cy.get('columns', [])[:4] == ['Cycle', 'Last run', 'Sweeps', 'Hours']
              and [r[0] for r in cy.get('rows', [])] == ['2026-12-11', '2026-12-12'] and [r[4] for r in cy['rows']] == ['5', '11'], cy)
        hk = {h['key']: h for h in b['health']}
        check('trends: health HUD', list(hk) == ['usage', 'items', 'questions', 'contributions'] and hk['usage']['status'] == 'on'
              and hk['items']['status'] == 'on' and hk['items']['target'] == 0.5 and hk['questions']['status'] == 'on' and hk['contributions']['status'] == 'new', b['health'])
        late = os.path.join(logs, '2026-12-13-0600-demo-backlog.md')   # a finished day the scorecard doesn't have yet
        with open(late, 'w') as f:
            f.write('# x\nSweep: backlog (demo). Started 2026-12-13 06:00, ended 06:10 (10 min), finished. Whole session: x.log\n\n'
                    'Counts: built 2, added 0, asked 1, resolved 0, own 4\n')
        s, b = call(port, 'GET', A + '/trends', 'dev-token')
        os.remove(late)
        check('trends: a finished day the scorecard lacks is worked out from the logs',
              s == 200 and [r[0] for r in b['progress']['rows']] == ['2026-12-11', '2026-12-12', '2026-12-13']
              and b['progress']['rows'][-1][4:] == ['2', '0', '1', '0', '4'] and b['progress']['summary']['rows'][-1][7] == '7'
              and [r[0] for r in b['backlog']['rows']][-1] == '2026-12-13'
              and [h for h in b['health'] if h['key'] == 'contributions'][0]['now'] == 7, (s, b.get('progress'), b.get('backlog')))
        s, _ = call(port, 'PUT', A + '/trends', 'dev-token', {})
        check('trends: PUT 405', s == 405)

        # the Publish button's routes (the engine itself: tests/publish-smoke.py)
        P = A + '/publish/demo'
        s, b = call(port, 'POST', P + '?dry=1', 'user-token', {})
        check('publish: user account 403', s == 403, (s, b))
        s, _ = call(port, 'GET', P, 'dev-token')
        check('publish: GET 405', s == 405)
        s, b = call(port, 'POST', A + '/publish/nope?dry=1', 'dev-token', {})
        check('publish: unknown repo 404', s == 404, (s, b))
        s, b = call(port, 'POST', P + '?dry=1', 'dev-token', {})
        check('publish: no version file 422', s == 422 and 'APP_VERSION' in b.get('error', ''), (s, b))
        sh('git', 'checkout', '-q', '-B', 'next', 'origin/next', cwd=work)
        with open(os.path.join(work, 'app.js'), 'w') as f:
            f.write("const APP_VERSION = '3';\n")
        sh('git', 'commit', '-qam', 'Version', cwd=work)
        sh('git', 'push', '-q', 'origin', 'next', cwd=work)
        s, b = call(port, 'POST', P + '?dry=1', 'dev-token', {})
        check('publish: preview answers, pushes nothing', s == 200 and b.get('state', {}).get('main') == sh('git', '--git-dir', os.path.join(tmp, 'git', 'demo.git'), 'rev-parse', 'main')
              and 'pushed' not in b and b.get('sweep_running') is False and [x['name'] for x in b.get('branches', [])] == ['next', 'Nightly-backlog']
              and b['version'] == {'from': '3', 'to': '4', 'kind': 'whole'}, (s, b))
        s, b = call(port, 'POST', P, 'dev-token', {})
        check('publish: without the preview state 400', s == 400, (s, b))
        stale = {'main': '0' * 40}
        s, b = call(port, 'POST', P, 'dev-token', {'state': stale})
        check('publish: a stale state 409 with the new one', s == 409 and SHA_LIKE((b.get('state') or {}).get('main')), (s, b))

        # the Dials tab: SWEEP-DIALS.md on main
        D = A + '/dials/demo'
        s, b = call(port, 'GET', D, 'dev-token')
        check('dials: none yet 404', s == 404, (s, b))
        sh('git', 'checkout', '-q', '-B', 'main', 'origin/main', cwd=work)
        sh('git', 'pull', '-q', 'origin', 'main', cwd=work)
        with open(os.path.join(work, 'SWEEP-DIALS.md'), 'w') as f:
            f.write('# Sweep dials\n\nText.\n\n- `backlog`: 2: items, at most\n- `questions`: 5: questions, about\n'
                    '- `edits:perf-etc`: any: changes, at most\n- `edits:tests`: 3: tests, at most\n')
        sh('git', 'add', '.', cwd=work)
        sh('git', 'commit', '-q', '-m', 'dials', cwd=work)
        sh('git', 'push', '-q', 'origin', 'main', cwd=work)
        dhead = sh('git', '-C', bare, 'rev-parse', 'main')
        s, b = call(port, 'GET', D, 'user-token')
        check('dials: user account 403', s == 403, (s, b))
        s, b = call(port, 'GET', D, 'dev-token')
        check('dials: load', s == 200 and b.get('commit') == dhead and b.get('dials') == [
            {'name': 'backlog', 'value': 2, 'what': 'items, at most'}, {'name': 'questions', 'value': 5, 'what': 'questions, about'},
            {'name': 'edits:perf-etc', 'value': 'any', 'what': 'changes, at most'}, {'name': 'edits:tests', 'value': 3, 'what': 'tests, at most'}], (s, b))
        for bad, why in (({'nope': 1}, 'unknown dial'), ({'backlog': 'any'}, 'any off an edits dial'), ({'backlog': -1}, 'negative'),
                         ({'backlog': 1.5}, 'not whole'), ({'backlog': True}, 'a bool'), ({}, 'nothing')):
            s, b = call(port, 'PUT', D, 'dev-token', {'base': dhead, 'values': bad})
            check('dials: refused, ' + why, s == 400, (s, b))
        s, b = call(port, 'PUT', D, 'dev-token', {'base': dhead, 'values': {'backlog': 2}})
        check('dials: no change 422', s == 422, (s, b))
        s, b = call(port, 'PUT', D, 'dev-token', {'base': dhead, 'values': {'questions': 40, 'edits:tests': 'any', 'edits:perf-etc': 6}})
        check('dials: saved (no upper limit, any on edits)', s == 200 and SHA_LIKE(b.get('commit')), (s, b))
        saved = sh('git', '-C', bare, 'show', 'main:SWEEP-DIALS.md')
        check('dials: only the values changed', '- `questions`: 40: questions, about' in saved and '- `edits:tests`: any: tests, at most' in saved
              and '- `edits:perf-etc`: 6: changes, at most' in saved and '- `backlog`: 2: items, at most' in saved and 'Text.' in saved, saved)
        files = sh('git', '-C', bare, 'diff', '--name-only', dhead, 'main').split()
        check('dials: SWEEP-DIALS.md and HISTORY.md only', files == ['HISTORY.md', 'SWEEP-DIALS.md'], files)
        hist = sh('git', '-C', bare, 'show', 'main:HISTORY.md').splitlines()[-1]
        check('dials: HISTORY line', '| main (Docs page) | Dials: ' in hist and 'questions 5 to 40' in hist and 'edits:tests 3 to any' in hist, hist)
        s, b = call(port, 'PUT', D, 'dev-token', {'base': dhead, 'values': {'backlog': 3}})
        check('dials: stale base 409 with the latest', s == 409 and b.get('dials', [{}])[1].get('value') == 40, (s, b))
        s, b = call(port, 'POST', D, 'dev-token', {})
        check('dials: POST 405', s == 405, (s, b))

        # sign-in results are cached briefly
        n = len(supabase_calls)
        call(port, 'GET', A + '/repos', 'dev-token')
        check('sign-in check cached', len(supabase_calls) == n, supabase_calls[n:])
    finally:
        svc.terminate()
        svc.wait(timeout=10)
        sb.shutdown()
        logf.close()
    print('%d passed, %d failed' % (passed, failed))
    if failed:
        print('sandbox kept: ' + tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
