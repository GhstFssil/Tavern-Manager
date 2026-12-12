#!/usr/bin/env python3
"""Smoke test for tools/backlog-service (C1): list, load, save, 409, sign-in.

Runs against sandbox bare repos in a temp folder and a fake Supabase; touches
nothing in /srv. Usage: python3 tests/backlog-service-smoke.py [repo root]
"""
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
               SUPABASE_KEY='pub-key', PORT=str(port), RELEASES_ROOT=rel, SWEEP_LOGS=logs)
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
