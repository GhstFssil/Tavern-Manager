#!/usr/bin/env python3
"""Test for tools/server/test-watcher (+ test-watcher-quick.js): throwaway bare repos and a throwaway sweep folder;
the real watcher runs against them. Checks: only sweep commits (Nightly-* not on main or next) are looked at; Tests
lines (names only, `none`, a smoke fallback); docs-only commits run nothing; a failing test runs twice and then adds
one `tests:` entry under Bugs (not twice); an overrun and a cut-off run; Fixes-test (fails before, passes after;
passes before = unproven); the quick browser check; the sweep lock is free between tests. Touches nothing in /srv.
Usage: python3 tests/test-watcher-smoke.py [repo root]      (NODE_PATH must point at the global node_modules)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading
import time

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
WATCHER = os.path.join(ROOT, 'tools', 'server', 'test-watcher')
passed = failed = 0
ENV = dict(os.environ, GIT_AUTHOR_NAME='T', GIT_AUTHOR_EMAIL='t@x', GIT_COMMITTER_NAME='T', GIT_COMMITTER_EMAIL='t@x')
for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
    ENV.pop(k, None)
if 'NODE_PATH' not in ENV:
    ENV['NODE_PATH'] = subprocess.run(['npm', 'root', '-g'], capture_output=True, text=True).stdout.strip()

OK_JS = 'console.log("ALL PASS");\n'
BAD_JS = 'console.log("FAIL the thing is broken");\nprocess.exit(1);\n'
SLOW_JS = 'setTimeout(function () {}, 60000);\n'
PAGE = '<!doctype html><title>t</title><p>Poly Runner Bloodsoup Hell Lifebrained Portent Companion</p>\n'
BACKLOG = '# Backlog\n\n## Questions\n- [ ] (R261201) a question\n\n## Bugs\n- [ ] (C261201) old bug\n\n## Ideas\n- [ ] (R261201) idea\n'


def check(name, ok, detail=''):
    global passed, failed
    if ok:
        passed += 1
        print('PASS ' + name)
    else:
        failed += 1
        print('FAIL %s %s' % (name, detail))


def sh(*args, cwd=None):
    p = subprocess.run(args, cwd=cwd, env=ENV, capture_output=True, text=True)
    if p.returncode:
        raise RuntimeError('%s: %s' % (' '.join(args), p.stderr.strip()))
    return p.stdout.strip()


class Repo:
    def __init__(self, tmp, name, files):
        self.bare, self.work = os.path.join(tmp, 'git', name + '.git'), os.path.join(tmp, 'w-' + name)
        os.makedirs(os.path.dirname(self.bare), exist_ok=True)
        sh('git', 'init', '-q', '--bare', '-b', 'main', self.bare)
        sh('git', 'clone', '-q', self.bare, self.work)
        self.commit('start', files)
        sh('git', 'push', '-q', 'origin', 'main', cwd=self.work)
        sh('git', 'push', '-q', 'origin', 'main:next', cwd=self.work)

    def commit(self, msg, files, branch=None):
        if branch:
            sh('git', 'fetch', '-q', 'origin', cwd=self.work)
            have = subprocess.run(['git', 'rev-parse', '-q', '--verify', 'origin/' + branch], cwd=self.work,
                                  capture_output=True).returncode == 0
            sh('git', 'checkout', '-q', '-B', branch, ('origin/' + branch) if have else 'origin/main', cwd=self.work)
        for path, text in files.items():
            full = os.path.join(self.work, path)
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, 'w') as f:
                f.write(text)
        sh('git', 'add', '-A', cwd=self.work)
        sh('git', 'commit', '-q', '-m', msg, cwd=self.work)
        if branch:
            sh('git', 'push', '-q', 'origin', branch, cwd=self.work)

    def show(self, ref, path):
        p = subprocess.run(['git', '--git-dir', self.bare, 'show', '%s:%s' % (ref, path)], capture_output=True, text=True)
        return p.stdout if p.returncode == 0 else None


def main():
    tmp = tempfile.mkdtemp(prefix='watcher-test-')
    sweeps = os.path.join(tmp, 'sweeps')
    os.makedirs(sweeps)
    env = dict(ENV, SWEEP_ROOT=sweeps, WATCH_GIT=os.path.join(tmp, 'git'), WATCH_NO_REBOOT='1', WATCH_GAP='0',
               WATCH_TIMEOUT='20')

    def watch(*args, timeout=300, **extra):
        p = subprocess.run([sys.executable, '-I', WATCHER, *args], env=dict(env, **extra), capture_output=True,
                           text=True, timeout=timeout)
        return p.stdout + p.stderr

    def state():
        with open(os.path.join(sweeps, 'tests-state.json')) as f:
            return json.load(f)['repos']

    def logs():
        d, out = os.path.join(sweeps, 'test-logs'), ''
        for f in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            out += open(os.path.join(d, f)).read()
        return out

    try:
        r = Repo(tmp, 'lifebrained', {'index.html': PAGE, 'BACKLOG.md': BACKLOG, 'HISTORY.md': '# History\n',
                                      'tests/ok.js': OK_JS, 'tests/bad.js': BAD_JS, 'tests/slow.js': SLOW_JS,
                                      'tests/todos.js': 'console.log("SMOKE todos");\n',
                                      'tests/offline.js': 'console.log("SMOKE offline");\n'})
        r.commit('older sweep work', {'a.js': '1\n'}, 'Nightly-backlog')
        out = watch('--baseline')
        check('baseline marks what is there', 'Nightly-backlog: 1 commit(s) marked' in out and watch('--list').strip() == '', out)

        # sessions Ricky starts (next) and docs-only sweep commits are never tested
        r.commit('session work', {'s.js': '1\n'}, 'next')
        r.commit('notes', {'NOTES.md': 'n\n', 'sweep-reports/x.md': 'r\n'}, 'Nightly-backlog')
        check('a session commit on next and a docs-only sweep commit: nothing waiting, nothing run',
              watch('--list').count('waiting') == 1 and 'waiting' in watch('--list'))
        out = watch()
        check('docs-only commit: recorded passed, nothing ran', not os.path.isdir(os.path.join(sweeps, 'test-logs'))
              and all(e['status'] == 'passed' for e in state()['lifebrained']['commits'].values()), out)

        # a named test passes
        r.commit('fix one\n\nTests: ok.js', {'b.js': '1\n'}, 'Nightly-backlog')
        out = watch()
        check('Tests line: only that file runs and passes', 'pass ok.js' in out and 'todos' not in logs(), out)

        # no Tests line: the smoke tests
        r.commit('fix two', {'c.js': '1\n'}, 'Nightly-perf-etc')
        watch()
        check('no Tests line: the smoke tests run', 'SMOKE todos' in logs() and 'SMOKE offline' in logs(), logs())

        # Tests: none
        before = len(logs())
        r.commit('tweak\n\nTests: none', {'d.txt': '1\n'}, 'Nightly-perf-etc')
        watch()
        check('Tests: none runs nothing', len(logs()) == before)

        # names only: a command is not run; a name that is not a file falls back to the smoke tests
        r.commit('odd\n\nTests: rm -rf x; ../../etc/passwd', {'e.js': '1\n'}, 'Nightly-tests')
        out = watch()
        check('a line that names no test file runs the smoke tests, never a command', logs().count('SMOKE todos') == 2, out)

        # the quick browser check on a page change
        r.commit('page\n\nTests: none', {'index.html': PAGE + '<p>more</p>\n'}, 'Nightly-tests')
        out = watch()
        check('a page change gets the quick browser check', 'pass quick check' in out, out)
        r.commit('broken page\n\nTests: none', {'index.html': PAGE + '<script>throw new Error("boom")</script>\n'}, 'Nightly-tests')
        out = watch()
        check('a page that throws fails the quick browser check', 'failed quick check' in out and 'boom' in logs(), out)
        check('...and the failure is a tests: entry under Bugs on main, and next has it too',
              '## Bugs\n- [ ] (C261201) old bug\n- [ ] (C' in r.show('main', 'BACKLOG.md')
              and 'tests: `quick check` on Nightly-tests failed at ' in r.show('main', 'BACKLOG.md')
              and '## Ideas' in r.show('main', 'BACKLOG.md') and 'tests: `quick check`' in r.show('next', 'BACKLOG.md')
              and 'test watcher: 1 `tests:` entry' in r.show('main', 'HISTORY.md'), r.show('main', 'BACKLOG.md'))

        # a failing test runs twice, then one entry; nothing again on the next run
        r.commit('breaks\n\nTests: bad.js', {'f.js': '1\n'}, 'Nightly-backlog')
        out = watch()
        runs = logs().count('=== bad.js')
        entry = r.show('main', 'BACKLOG.md')
        check('a failing test runs twice and adds one entry with the telling line',
              runs == 2 and 'failed bad.js' in out and 'tests: `bad.js` on Nightly-backlog failed at ' in entry
              and 'FAIL the thing is broken' in entry, (runs, out, entry))
        n = entry.count('tests: `bad.js`')
        watch()
        check('a second run adds no second entry', r.show('main', 'BACKLOG.md').count('tests: `bad.js`') == n == 1)
        st = state()['lifebrained']['commits']
        check('the state keeps the failure for the Publish preview',
              any(e['status'] == 'failed' and e.get('failed') == ['bad.js'] for e in st.values()), st)

        # an overrun is not run again
        r.commit('hangs\n\nTests: slow.js', {'g.js': '1\n'}, 'Nightly-perf-etc')
        t0 = time.time()
        out = watch(WATCH_TIMEOUT='3')
        check('an overrun is stopped and becomes an entry, once', 'overran slow.js' in out and logs().count('=== slow.js') == 1
              and 'tests: `slow.js` on Nightly-perf-etc overran at ' in r.show('main', 'BACKLOG.md') and time.time() - t0 < 60, out)

        # a run that was cut off (the state still says running)
        r.commit('cut\n\nTests: ok.js', {'h.js': '1\n'}, 'Nightly-tests')
        sh('git', '--git-dir', r.bare, 'rev-parse', 'Nightly-tests')
        tip = sh('git', '--git-dir', r.bare, 'rev-parse', 'Nightly-tests')
        s = json.load(open(os.path.join(sweeps, 'tests-state.json')))
        s['repos']['lifebrained']['commits'][tip] = {'branch': 'Nightly-tests', 'status': 'running', 'now': 'ok.js'}
        json.dump(s, open(os.path.join(sweeps, 'tests-state.json'), 'w'))
        out = watch()
        check('a cut-off run becomes an entry', 'cut off' in r.show('main', 'BACKLOG.md') and 'tests: `ok.js` on Nightly-tests cut off' in r.show('main', 'BACKLOG.md'), out)

        # Fixes-test: the test must fail before the fix and pass after
        r.commit('the bug\n\nTests: ok.js', {'t.js': '1\n', 'tests/gate.js': 'const fs = require("fs");\n'
                 'if (!fs.existsSync("fixed.txt")) { console.log("FAIL not fixed"); process.exit(1); }\nconsole.log("ALL PASS");\n'}, 'Nightly-backlog')
        watch()
        r.commit('the fix\n\nTests: gate.js\nFixes-test: gate.js', {'fixed.txt': 'yes\n'}, 'Nightly-backlog')
        out = watch()
        check('Fixes-test: fails before, passes after: proven', 'pass gate.js' in out and 'unproven' not in out, out)
        r.commit('a fix of nothing\n\nTests: ok.js\nFixes-test: ok.js', {'u.js': '1\n'}, 'Nightly-backlog')
        out = watch()
        check('Fixes-test: a test that passes without the fix leaves it unproven',
              'unproven' in out and 'ok.js` on Nightly-backlog does not fail without the fix' in r.show('main', 'BACKLOG.md'), out)

        # the sweep lock is held for one test at a time: a waiter gets it between tests
        got = []
        import fcntl

        def waiter():
            time.sleep(0.5)
            with open(os.path.join(sweeps, '.lock'), 'a') as f:
                fcntl.flock(f, fcntl.LOCK_EX)
                got.append(time.time())
        r.commit('two tests\n\nTests: ok.js bad.js', {'v.js': '1\n'}, 'Nightly-perf-etc')
        th = threading.Thread(target=waiter)
        th.start()
        t0 = time.time()
        watch(WATCH_GAP='1')
        th.join(30)
        check('a waiting sweep takes the lock between tests, long before the watcher ends', got and got[0] - t0 < time.time() - t0 - 1, (got, t0))
    finally:
        print('%d passed, %d failed' % (passed, failed))
        if failed:
            print('sandbox kept: ' + tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
