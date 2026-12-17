#!/usr/bin/env python3
"""The sweep helper (tools/server/sweep) against throwaway repos: open, recs, close, conflicts, a moved main.

    python3 tests/sweep-helper-smoke.py .
"""
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else '.')
HELPER = os.path.join(ROOT, 'tools/server/sweep')
FAILS = []
BACKLOG = """# Backlog

## Nightly Sweep Questions
- [ ] (C261201) backlog: twice and sure; Q: do it?; Rec: yes, do it (85%); a.js; asked 2026-12-10, 2026-12-11
- [ ] (C261202) backlog: twice and unsure; Q: do it?; Rec: no (60%); a.js; asked 2026-12-10, 2026-12-11
- [ ] (C261203) backlog: Efficiency: waits for him; Q: make it?; Rec: yes (90%); a.js; asked 2026-12-10, 2026-12-11
- [ ] (C261204) backlog: already answered; Q: do it?; Rec: yes (90%); a.js; asked 2026-12-10, 2026-12-11
  - A (Ricky, 2026-12-12): no
- [ ] (C261205) bugs: new tonight; Q: do it?; Rec: yes (90%); a.js

## Watch (untested)
- [ ] (C261206) backlog: not a question; Rec: yes (99%); asked 2026-12-10, 2026-12-11
"""


def check(what, ok, more=''):
    print('%s %s' % ('PASS' if ok else 'FAIL', what))
    if not ok:
        FAILS.append(what)
        if more:
            print(more)


def sh(cwd, *args):
    return subprocess.run(args, cwd=cwd, capture_output=True, text=True, check=True).stdout.strip()


def write(cwd, name, text, mode='w'):
    os.makedirs(os.path.dirname(os.path.join(cwd, name)), exist_ok=True)
    with open(os.path.join(cwd, name), mode) as f:
        f.write(text)


def commit(cwd, name, text, msg):
    write(cwd, name, text)
    sh(cwd, 'git', 'add', '-A')
    sh(cwd, 'git', 'commit', '-qm', msg)


def main():
    top = tempfile.mkdtemp(prefix='sweep-helper-')
    bare, seed, work = (os.path.join(top, n) for n in ('lifebrained.git', 'seed', 'work'))
    env = dict(os.environ, SWEEP_TMP=top, SWEEP_LABEL='2026-12-16 08:45', SWEEP_LOG=os.path.join(top, 'none.log'),
               SWEEP_STATS=os.path.join(ROOT, 'tools/sweep-stats.py'), HOME=top, GIT_AUTHOR_NAME='t',
               GIT_AUTHOR_EMAIL='t@t', GIT_COMMITTER_NAME='t', GIT_COMMITTER_EMAIL='t@t')
    os.environ.update(env)

    def sweep(*args, cwd=work):
        r = subprocess.run([sys.executable, '-I', HELPER] + list(args), cwd=cwd, env=env, capture_output=True, text=True)
        return r.returncode, r.stdout + r.stderr

    def show(ref, name):
        return sh(bare, 'git', 'show', '%s:%s' % (ref, name))

    def clone():
        shutil.rmtree(work, ignore_errors=True)
        sh(top, 'git', 'clone', '-q', bare, work)

    sh(top, 'git', 'init', '-q', '--bare', '-b', 'main', bare)
    sh(top, 'git', 'clone', '-q', bare, seed)
    sh(seed, 'git', 'switch', '-qc', 'main')
    write(seed, '.gitattributes', 'HISTORY.md merge=union\n')
    write(seed, 'HISTORY.md', '- old line\n')
    write(seed, 'app.js', 'one\n')
    commit(seed, 'BACKLOG.md', BACKLOG, 'seed')
    sh(seed, 'git', 'push', '-q', 'origin', 'main', 'main:next')
    sh(seed, 'git', 'switch', '-qc', 'Nightly-bugs')
    commit(seed, 'bugs.js', 'fix\n', 'a bugs fix')
    sh(seed, 'git', 'push', '-q', 'origin', 'Nightly-bugs')
    sh(seed, 'git', 'switch', '-qc', 'Nightly-perf', 'main')
    commit(seed, 'app.js', 'perf\n', 'perf')
    sh(seed, 'git', 'push', '-q', 'origin', 'Nightly-perf')
    sh(seed, 'git', 'switch', '-q', 'main')
    commit(seed, 'app.js', 'main\n', 'main moves on')
    sh(seed, 'git', 'push', '-q', 'origin', 'main')

    # open
    clone()
    rc, out = sweep('open', 'backlog', '--start', '1000')
    check('open: a new branch from main', rc == 0 and sh(work, 'git', 'branch', '--show-current') == 'Nightly-backlog', out)
    check('open: the other branch merged', os.path.exists(os.path.join(work, 'bugs.js')), out)
    check('open: the conflicting one left out and named', 'NOT MERGED (conflict): origin/Nightly-perf' in out
          and sh(work, 'git', 'status', '--porcelain') == '', out)
    check('open: identity', sh(work, 'git', 'config', 'user.name') == 'Lifebrained nightly sweep')
    check('open: start recorded', open(os.path.join(top, 'sweep-start')).read() == '1000')

    # recs
    rc, out = sweep('recs')
    tree = os.path.join(top, 'sweep-main')
    text = open(os.path.join(tree, 'BACKLOG.md')).read()
    check('recs: only the sure, twice-asked one', rc == 0 and text.count('A (recommended') == 1
          and 'a.js; asked 2026-12-10, 2026-12-11\n  - A (recommended, 85%, unanswered after two asks, 2026-12-16): '
          'yes, do it\n- [ ] (C261202)' in text, out + text)

    # close: needs the report, refuses stray changes
    rc, out = sweep('close', 'backlog', '--line', 'built one; 5 min, efficiency 90')
    check('close: no report, stops', rc == 1 and 'write the report first' in out, out)
    write(work, 'sweep-reports/2026-12-16-0845-backlog.md', 'report\n')
    write(work, 'app.js', 'half done\n')
    rc, out = sweep('close', 'backlog', '--line', 'built one; 5 min, efficiency 90')
    check('close: a stray change, stops', rc == 1 and 'app.js' in out, out)
    sh(work, 'git', 'checkout', '-q', 'app.js')

    # main moves while the sweep works
    commit(seed, 'other.md', 'x\n', 'someone else')
    sh(seed, 'git', 'push', '-q', 'origin', 'main')
    write(tree, 'BACKLOG.md', '- [ ] (C261216) backlog: added by the session\n', 'a')
    rc, out = sweep('close', 'backlog', '--line', 'built one; 5 min, efficiency 90', '--trailer', 'Co-Authored-By: X <x@y>')
    check('close: succeeds with main moved', rc == 0, out)
    line = '- 2026-12-16 08:45 | Nightly-backlog | backlog: built one; 5 min, efficiency 90'
    check('close: history on the branch', line in show('Nightly-backlog', 'HISTORY.md'))
    check('close: history once on main', show('main', 'HISTORY.md').count(line) == 1)
    check('close: next has main', show('next', 'HISTORY.md').count(line) == 1)
    check('close: the other push kept', show('main', 'other.md') == 'x')
    main_log = show('main', 'BACKLOG.md')
    check('close: the session\'s edit and the rec are on main', 'added by the session' in main_log
          and 'A (recommended' in main_log, main_log)
    check('close: asked dates added to open questions only',
          'Rec: no (60%); a.js; asked 2026-12-10, 2026-12-11, 2026-12-16' in main_log
          and 'new tonight; Q: do it?; Rec: yes (90%); a.js; asked 2026-12-16' in main_log
          and 'twice and sure; Q: do it?; Rec: yes, do it (85%); a.js; asked 2026-12-10, 2026-12-11\n' in main_log
          and 'not a question; Rec: yes (99%); asked 2026-12-10, 2026-12-11' in main_log
          and 'not a question; Rec: yes (99%); asked 2026-12-10, 2026-12-11, ' not in main_log, main_log)
    check('close: trailer', 'Co-Authored-By: X <x@y>' in sh(bare, 'git', 'log', '-1', '--format=%B', 'main'))
    check('close: usage line', 'Usage: no reading in the session' in out, out)
    check('close: worktree removed', not os.path.exists(tree))
    check('close: ends by saying the night is closed', out.strip().endswith('run nothing else.'), out)

    # the test sweep a backlog night turns into
    rc, out = sweep('open', 'tests')
    check('open: a second sweep in the same clone', rc == 0
          and sh(work, 'git', 'branch', '--show-current') == 'Nightly-tests', out)
    check('open: keeps the start', open(os.path.join(top, 'sweep-start')).read() == '1000')

    # a branch that exists, and a next that conflicts with main's notes
    sh(seed, 'git', 'fetch', '-q')
    sh(seed, 'git', 'switch', '-qC', 'next', 'origin/next')
    commit(seed, 'BACKLOG.md', 'rewritten on next\n', 'next diverges')
    sh(seed, 'git', 'push', '-q', 'origin', 'next')
    before = sh(bare, 'git', 'rev-parse', 'next')
    clone()
    rc, out = sweep('open', 'backlog')
    check('open: an existing branch', rc == 0 and 'on Nightly-backlog.' in out, out)
    sweep('notes')
    write(tree, 'BACKLOG.md', 'note\n', 'a')
    write(work, 'sweep-reports/2026-12-16-0845-backlog.md', 'again\n', 'a')
    rc, out = sweep('close', 'backlog', '--line', 'second; 1 min, efficiency 90')
    check('close: next conflicts: exit 2, next left alone', rc == 2 and 'did NOT merge' in out
          and sh(bare, 'git', 'rev-parse', 'next') == before and 'second;' in show('main', 'HISTORY.md'), out)

    # a no-branch sweep
    clone()
    sweep('open', 'docs')
    sweep('notes')
    write(tree, 'DOCS-SCORECARD.md', 'scores\n')
    rc, out = sweep('close', 'docs', '--line', 'scored; 1 min, efficiency 90')
    check('close: docs writes main only', rc in (0, 2) and show('main', 'DOCS-SCORECARD.md') == 'scores'
          and '| main (docs) | docs: scored' in show('main', 'HISTORY.md'), out)
    check('close: docs is not told to stop', 'run nothing else' not in out, out)

    shutil.rmtree(top, ignore_errors=True)
    print('FAILED %d' % len(FAILS) if FAILS else 'ALL PASS')
    return 1 if FAILS else 0


if __name__ == '__main__':
    sys.exit(main())
