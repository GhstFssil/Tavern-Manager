#!/usr/bin/env python3
"""Smoke test for tools/sweep-stats.py: new rows from sandbox logs and a sandbox repo (own score phrasings,
cumulative cost and tokens, summed turns, commits in the sweep's time only, HISTORY.md left out, rows already in
the table skipped), then trends: the stat score formula, gap, trend over 16 nights, the All row; then usage
(each sweep's own rise in weekly usage, other use between sweeps, a reset, a night's totals); progress (completed,
answered, Counts lines, the readout) and the health HUD.
Usage: python3 tests/sweep-stats-smoke.py [repo root]
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
TOOL = os.path.join(ROOT, 'tools', 'sweep-stats.py')
passed = failed = 0


def check(name, ok, detail=''):
    global passed, failed
    if ok:
        passed += 1
        print('PASS ' + name)
    else:
        failed += 1
        print('FAIL %s %s' % (name, detail))


def sh(*args, cwd=None, env=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True, env=env).stdout


def run(*args):
    return subprocess.run([sys.executable, '-I', TOOL] + list(args), capture_output=True, text=True)


BL_START = '''# Backlog
## Bugs
- [ ] (R261201) bug one
- [ ] (R261202) bug two; detail
- [x] (C261201) built thing
## Nightly Sweep Questions
- [ ] (C261210) backlog: question one; Q: x?; Rec: yes (60%)
## Future
- [ ] (R261203) idea
'''
BL_NIGHT = '''# Backlog
## Bugs
- [ ] (R261202) bug two; detail changed
## Nightly Sweep Questions
- [ ] (C261210) backlog: question one; Q: x?; Rec: yes (60%); asked 2026-12-12
  - A (Ricky, 2026-12-12): yes
- [ ] (C261212) backlog: bug one; Q: really?; Rec: no (55%)
## Future
- [ ] (R261203) idea
'''


def main():
    tmp = tempfile.mkdtemp(prefix='sweep-stats-')
    logs, git = os.path.join(tmp, 'logs'), os.path.join(tmp, 'git')
    os.makedirs(logs)
    os.makedirs(git)
    bare = os.path.join(git, 'demo.git')
    sh('git', 'init', '-q', '--bare', '-b', 'main', bare)
    work = os.path.join(tmp, 'work')
    sh('git', 'clone', '-q', bare, work)
    sh('git', 'config', 'user.name', 'T', cwd=work)
    sh('git', 'config', 'user.email', 't@example.com', cwd=work)

    def commit(when, files, msg):   # when: Chicago time, 2026-12-12 00:10
        for name, text in files.items():
            with open(os.path.join(work, name), 'w') as f:
                f.write(text)
        sh('git', 'add', '.', cwd=work)
        env = dict(os.environ, GIT_AUTHOR_DATE=when + ' -0600', GIT_COMMITTER_DATE=when + ' -0600')
        sh('git', 'commit', '-q', '-m', msg, cwd=work, env=env)
    commit('2026-12-11 12:00:00', {'a.txt': 'x\n'}, 'before the night')
    commit('2026-12-11 12:30:00', {'BACKLOG.md': BL_START}, 'backlog before the nights')
    commit('2026-12-12 00:10:00', {'a.txt': 'x\ny\nz\n', 'HISTORY.md': 'h\nh\nh\nh\n'}, 'backlog: one')
    commit('2026-12-12 00:20:00', {'b.txt': 'b\n', 'HISTORY.md': 'h\nh\nh\nh\n- 2026-12-12 00:20 | Nightly-backlog | backlog: built one\n'
                                   '- 2026-12-12 00:20 | next | someone else\n'}, 'backlog: two')
    commit('2026-12-12 00:35:00', {'BACKLOG.md': BL_NIGHT}, 'backlog changed in the night, between sweeps')
    commit('2026-12-12 00:50:00', {'c.txt': 'c\n'}, 'after the backlog sweep')
    commit('2026-12-13 10:00:00', {'BACKLOG.md': BL_NIGHT + '- [ ] (R261213) a daytime idea\n'}, 'daytime edit')
    sh('git', 'push', '-q', 'origin', 'main', cwd=work)

    def md(name, head, body):
        with open(os.path.join(logs, name), 'w') as f:
            f.write('# %s\n%s\n\n%s\n' % (name[:-3], head, body))
    md('2026-12-12-demo-backlog.md', 'Sweep: backlog (demo). Started 2026-12-12 00:00, ended 00:30 (30 min), finished. Whole session: x.log',
       '**Time:** about 30 minutes, **efficiency:** about 5 minutes, efficiency 85; the biggest waste was a re-read.')
    md('2026-12-12-demo-tests.md', 'Sweep: test suite (demo). Started 2026-12-12 23:50, ended 00:40, stopped at the 90m cap. Whole session: x.log',
       'Efficiency was 70.')
    md('2026-12-11-demo-docs.md', 'Sweep: docs benchmark (demo). Started 2026-12-11 18:11, ended 18:15 (4 min), finished. Whole session: x.log', 'no score here')
    md('2026-12-12-demo-odd.md', 'no header', 'efficiency 50')
    res = lambda turns, cost, inp, out: json.dumps({'type': 'result', 'num_turns': turns, 'total_cost_usd': cost,
        'modelUsage': {'m': {'inputTokens': inp, 'outputTokens': out, 'cacheReadInputTokens': 1000, 'cacheCreationInputTokens': 0}}})
    with open(os.path.join(logs, '2026-12-12-demo-backlog.log'), 'w') as f:
        f.write('\n'.join([json.dumps({'type': 'system', 'subtype': 'init'}), res(10, 1.0, 500, 500), 'junk', res(2, 1.25, 1000, 1500)]) + '\n')
    t_old = os.path.getmtime(os.path.join(logs, '2026-12-12-demo-backlog.md')) - 60   # the session ended before its summary
    os.utime(os.path.join(logs, '2026-12-12-demo-backlog.log'), (t_old, t_old))
    table = os.path.join(tmp, 'DOCS-SCORECARD.md')
    with open(table, 'w') as f:
        f.write('# x\n\n### Stats by nights\n| Night | Sweep |\n|---|---|\n| 2026-12-11 | demo docs | ok | - | 4 | 1 | 1 | 1 | 0.10 | 0 | 0 | 0 | 1 |\n\n## Other\n| 2026-12-01 | not | in | the | table | - | - | - | - | - | - | - | - |\n')

    p = run('new', '--table', table, '--logs', logs, '--git', git)
    rows = [[c.strip() for c in l.strip('|').split('|')] for l in p.stdout.strip().split('\n') if l.startswith('| ')]
    said = p.stdout.split('(not part of the table):\n')[-1].strip().split('\n')
    check('new: the sweep\'s own HISTORY.md line under the table, each once', said == [
        '2026-12-12, demo backlog: - 2026-12-12 00:20 | Nightly-backlog | backlog: built one'], p.stdout)
    check('new: runs', p.returncode == 0, p.stderr)
    check('new: only rows not in the table, no header, oldest first', [r[1] for r in rows] == ['demo backlog', 'demo tests'], rows)
    b = rows[0] if rows else []
    check('new: backlog row', b == ['2026-12-12', 'demo backlog', 'ok', '85', '30', '12', '4', '2', '1.25', '2', '2', '3', '?'], b)
    t = rows[1] if len(rows) > 1 else []
    check('new: past midnight, cap, no session, no minutes line', t[:5] == ['2026-12-12', 'demo tests', 'cap', '70', '50'] and t[5:9] == ['-'] * 4
          and t[9] == '0', t)

    # backlog trends: per finished night, start of the run against its end
    md('2026-12-13-demo-backlog.md', 'Sweep: backlog (demo). Started 2026-12-13 00:00, ended 00:10 (10 min), finished. Whole session: x.log', 'efficiency 80')
    with open(os.path.join(logs, '2026-12-13-demo-perf.log'), 'w') as f:   # still running: that night waits
        f.write('{}\n')
    p = run('backlog', '--table', table, '--logs', logs, '--git', git)
    bl = [[c.strip() for c in l.strip('|').split('|')] for l in p.stdout.strip().split('\n') if l]
    check('backlog: runs', p.returncode == 0, p.stderr)
    check('backlog: finished nights only, counts at the end, no daytime edits', bl == [
        ['2026-12-11', 'demo', '1', '3', '0', '0', '0', '0'], ['2026-12-12', 'demo', '2', '2', '1', '0', '0', '1']], bl)
    with open(table, 'a') as f:
        f.write('\n### Backlog by nights\n| Night | Repo |\n|---|---|\n' + p.stdout)
    p = run('backlog', '--table', table, '--logs', logs, '--git', git)
    check('backlog: rows in the table are not printed again', p.returncode == 0 and p.stdout.strip() == '', p.stdout)
    p = run('backlog-trends', '--table', table)
    lines_bl = [l for l in p.stdout.split('\n') if l.startswith('| ')]
    check('backlog trends: a row per repo and All', len(lines_bl) == 3 and lines_bl[1].startswith('| demo | 2 | 2 |') and lines_bl[2].startswith('| All (night totals) | 2 |'), p.stdout)

    # progress: completed and answered from git, the sweeps' Counts lines summed per night (the last line of each)
    with open(os.path.join(logs, '2026-12-12-demo-backlog.md'), 'a') as f:
        f.write('Counts: built 1, added 0, asked 1, resolved 0, own 2\n')
    with open(os.path.join(logs, '2026-12-12-demo-tests.md'), 'a') as f:
        f.write('Counts: built 9, added 9, asked 9, resolved 9, own 9\nCounts: built 0, added 1, asked 0, resolved 0, own 1\n')
    p = run('progress', '--table', table, '--logs', logs, '--git', git)
    pr = [[c.strip() for c in l.strip('|').split('|')] for l in p.stdout.strip().split('\n') if l]
    check('progress: runs', p.returncode == 0, p.stderr)
    check('progress: an item moved into the questions is not completed, answers since the night before, Counts summed', pr == [
        ['2026-12-11', 'demo', '0', '0', '-', '-', '-', '-', '-'], ['2026-12-12', 'demo', '0', '1', '1', '1', '1', '0', '3']], pr)
    with open(table, 'a') as f:
        f.write('\n### Progress by nights\n| Night | Repo |\n|---|---|\n' + p.stdout)
    p = run('progress', '--table', table, '--logs', logs, '--git', git)
    check('progress: rows in the table are not printed again', p.returncode == 0 and p.stdout.strip() == '', p.stdout)
    spec = importlib.util.spec_from_file_location('sweep_stats_catch_up', TOOL)
    cu = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(cu)
    for name, build in (('backlog', cu.backlog_rows), ('progress', cu.progress_rows)):
        every = build(logs, git)
        old, new = every[('2026-12-11', 'demo')], every[('2026-12-12', 'demo')]
        got = cu.catch_up([old], build, logs, git)
        check('catch up %s: the finished night after the table\'s last is added, as the script would write it' % name, got == [old, new], got)
        check('catch up %s: nothing twice, an empty table stays empty' % name,
              cu.catch_up([old, new], build, logs, git) == [old, new] and cu.catch_up([], build, logs, git) == [], got)
    p = run('progress-trends', '--table', table)
    pl = [l for l in p.stdout.split('\n') if l.startswith('| ')]
    check('progress trends: the readout per repo and All', len(pl) == 3 and pl[1] == '| demo | 2 | 0.0 | 0 | 0.5 | 1 | 6.0 | 6 | 3.0 | 3 |'
          and pl[2].startswith('| All (night totals) | 2 | 0.0 | 0 | 0.5 | 1 |'), p.stdout)

    # a second run of a day (SWEEP_RUN=2): logs <date>-run2-<repo>-<tag>, its own night "<date> run 2"
    md('2026-12-12-run2-demo-backlog.md', 'Sweep: backlog (demo). Started 2026-12-12 13:00, ended 13:20 (20 min), finished. Whole session: x.log', 'efficiency 75')
    run2_live = os.path.join(logs, '2026-12-12-run2-demo-tests.log')
    with open(run2_live, 'w') as f:   # its next sweep still running
        f.write('{}\n')
    p = run('new', '--table', table, '--logs', logs, '--git', git)
    r2 = [[c.strip() for c in l.strip('|').split('|')] for l in p.stdout.strip().split('\n') if 'run 2' in l]
    check('run 2: its own row, the first run\'s still there', r2 == [['2026-12-12 run 2', 'demo backlog', 'ok', '75', '20', '-', '-', '-', '-', '0', '0', '0', '?']]
          and '| 2026-12-12 | demo backlog |' in p.stdout, p.stdout)
    p = run('backlog', '--table', table, '--logs', logs, '--git', git)
    check('run 2: backlog waits while it runs', p.returncode == 0 and 'run 2' not in p.stdout, p.stdout + p.stderr)
    os.remove(run2_live)
    p = run('backlog', '--table', table, '--logs', logs, '--git', git)
    check('run 2: backlog row of its own once done, the first run\'s not repeated', p.returncode == 0
          and '| 2026-12-12 run 2 | demo | 2 | 2 | 0 | 0 | 0 | 0 |' in p.stdout and '| 2026-12-12 | demo |' not in p.stdout, p.stdout + p.stderr)
    order = sorted(['2026-12-13', '2026-12-12 run 2', '2026-12-12'])
    check('run 2: sorts between its day and the next', order == ['2026-12-12', '2026-12-12 run 2', '2026-12-13'], order)

    mod_spec = importlib.util.spec_from_file_location('sweep_stats', TOOL)
    m = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(m)

    # the sweep cycle: logs <date>-<HHMM>-<repo>-<tag>; a row per run, labelled "<date> HH:MM"; totals per day
    md('2026-11-20-0300-demo-backlog.md', 'Sweep: backlog (demo). Started 2026-11-20 03:00, ended 03:20 (20 min), finished. Whole session: x.log', 'efficiency 60')
    md('2026-11-20-1500-demo-backlog.md', 'Sweep: backlog (demo). Started 2026-11-20 15:00, ended 15:10 (10 min), finished. Whole session: x.log', 'efficiency 70')
    p = run('new', '--table', table, '--logs', logs, '--git', git)
    cy = [[c.strip() for c in l.strip('|').split('|')][:5] for l in p.stdout.strip().split('\n') if '2026-11-20' in l]
    check('cycle: a row per run of the day, labelled by its start', cy == [['2026-11-20 03:00', 'demo backlog', 'ok', '60', '20'], ['2026-11-20 15:00', 'demo backlog', 'ok', '70', '10']], p.stdout)
    p = run('backlog', '--table', table, '--logs', logs, '--git', git)
    check('cycle: one backlog row for the day, once it has passed', p.returncode == 0 and p.stdout.count('| 2026-11-20 | demo |') == 1 and '03:00' not in p.stdout, p.stdout + p.stderr)
    d = {k: m.night_of(m.LOG_RE.match(k)) for k in ('2026-11-20-0300-demo-backlog.md', '2026-12-12-run2-demo-backlog.md', '2026-12-12-demo-backlog.md')}
    check('cycle: night_of is the day; the old labels stand', list(d.values()) == ['2026-11-20', '2026-12-12 run 2', '2026-12-12'], d)
    tot = m.night_totals([({'Night': '2026-11-20 03:00', 'Own': '60', 'Min': '20', 'Turns': '-', 'Tokens k': '-', 'Cost $': '1', 'Commits': '1', 'Lines': '1', 'Impact': '?'}, None),
                          ({'Night': '2026-11-20 15:00', 'Own': '70', 'Min': '10', 'Turns': '-', 'Tokens k': '-', 'Cost $': '2', 'Commits': '1', 'Lines': '1', 'Impact': '?'}, None)])
    check('cycle: night totals sum the day\'s runs', len(tot) == 1 and tot[0]['Night'] == '2026-11-20' and tot[0]['Sweeps'] == 2 and tot[0]['Min'] == 30, tot)
    tday = m.today()
    md(tday + '-0100-demo-backlog.md', 'Sweep: backlog (demo). Started %s 01:00, ended 01:05 (5 min), finished. Whole session: x.log' % tday, 'efficiency 60')
    check('cycle: today is not over yet', m.suite_nights(logs)[tday][3] is False, m.suite_nights(logs).get(tday))
    os.remove(os.path.join(logs, tday + '-0100-demo-backlog.md'))

    for text, want in (('efficiency 60', 60), ('Efficiency:** backlog 80, tests 85', 80), ('efficiency of 62', 62),
                       ('efficiency:** about 2 minutes by the clock. Efficiency 85; waste', 85), ('Efficiency: the change; Rec: yes (70%)', 70),
                       ('efficiency questions asked 12 and\n7 min, efficiency 88; waste', 88), ('nothing', None), ('efficiency 250', None)):
        check('own score %r -> %r' % (text, want), m.own_score(text) == want, m.own_score(text))
    q, i = m.backlog_entries('## Bugs\n- [ ] (R1) open\n## Built on Nightly-backlog (not yet published)\n- [ ] (R2) parked\n## Nightly Sweep Questions\n- [ ] (C3) q\n')
    check('built entries: only the parked ones', m.built_entries('## Bugs\n- [ ] (R1) open\n## Built on Nightly-backlog\n- [ ] (R2) parked; x\n- [x] (C3) ticked\n') == {'(R2) parked', '(C3) ticked'})
    check('backlog entries: parked built entries are not open', len(i) == 1 and len(q) == 1, (q, i))
    on = lambda t: 1
    check('heading: on, toward, away, new, none', [m.heading([5], [5], on), m.heading([20, 15, 10], [5, 5, 5], on), m.heading([10, 20], [5, 5], on),
          m.heading([9], [5], on), m.heading([None], [5], on)] == ['on', 'toward', 'away', 'new', None])
    bl = [['n1', 'a', '1', '20', '0', '0', '0', '0'], ['n2', 'a', '2', '18', '0', '0', '0', '0']]
    pr = [['n1', 'a', '2', '0', '2', '1', '1', '0', '1'], ['n2', 'a', '4', '1', '4', '0', '0', '0', '0']]
    us = [['n1', 'a x', '1', '5', '4', '-'], ['n2', 'a x', '5', '25', '20', '0']]
    h = {x['key']: x for x in m.health(bl, pr, us)}
    check('health: usage over the goal turns toward efficiency', h['usage']['status'] == 'away' and h['usage']['dial'] == 'efficiency', h['usage'])
    check('health: items above a night\'s work, getting closer', h['items']['status'] == 'toward' and h['items']['target'] == 3 and h['items']['dial'] == 'output', h['items'])
    check('health: few questions against items: ask more', h['questions']['dial'] == 'output' and h['questions']['now'] == 2, h['questions'])
    check('health: contributions falling', h['contributions']['status'] == 'down' and h['contributions']['dial'] == 'output', h['contributions'])
    h = m.health([], [], [])
    check('health: no data, nothing claimed', [x['status'] for x in h] == ['none'] * 4 and all(x['dial'] is None for x in h), h)

    # trends: 16 nights of one sweep, the last 7 cheaper; one night of another, unfinished
    rows = []
    for i in range(16):
        night = '2026-11-%02d' % (i + 1)
        cost, mins = ('2.00', '20') if i < 9 else ('1.00', '10')
        rows.append([night, 'demo backlog', 'ok', '90', mins, '30', '1000', '10', cost, '2', '3', '40', '2'])
    rows.append(['2026-11-16', 'demo tests', 'code 1', '80', '10', '5', '100', '1', '0.50', '0', '0', '0', '2'])
    rows.append(['2026-11-17', 'demo backlog', 'ok', '90', '40', '30', '1000', '10', '4.00', '2', '3', '40', '?'])
    scored = m.stat_scores(rows)
    st = [s for d, s in scored if d['Sweep'] == 'demo backlog']
    check('stat: first night, no history, output only', st[0] == 80, st[:3])
    check('stat: cheaper than its median keeps the output', st[10] == 80, st)
    check('stat: no Impact, no stat', st[-1] is None, st[-1])
    one = m.stat_scores([['2026-11-01', 's', 'ok', '', '10', '', '', '', '1.00', '', '', '', '2'],
                         ['2026-11-02', 's', 'ok', '', '20', '', '', '', '2.00', '', '', '', '2'],
                         ['2026-11-03', 's', 'code 1', '', '10', '', '', '', '1.00', '', '', '', '3']])
    check('stat: twice the cost and time loses an eighth, unfinished halved', [s for _, s in one] == [80, 70, 50], one)
    out = m.trends(rows)
    lines = {l.split('|')[1].strip(): [c.strip() for c in l.strip('|').split('|')] for l in out.split('\n')[2:]}
    bl = lines.get('demo backlog', [])
    check('trends: columns', out.split('\n')[0] == '| ' + ' | '.join(m.SUMMARY) + ' |', out.split('\n')[0])
    check('trends: nights, own, stat with gap', bl[1:5] == ['17', '90 +0', '80 +0', '10 +0'], bl)
    check('trends: cost average and falling trend', bl[8] == '1.71 -0.43' and bl[5].endswith(' -4'), bl)
    check('trends: unfinished sweep halved', lines.get('demo tests', [])[3] == '40', lines.get('demo tests'))
    check('trends: All row', any(k.startswith('All') for k in lines) and lines[[k for k in lines if k.startswith('All')][0]][1] == '17', out)
    p = run('trends', '--table', table)
    check('trends: reads the table', p.returncode == 0 and '| demo docs | 1 |' in p.stdout and 'not' not in p.stdout, p.stdout + p.stderr)

    # usage: each sweep's own rise from its session's readings, other use between sweeps kept apart, a reset
    ul = os.path.join(tmp, 'usage-logs')
    os.makedirs(ul)
    ev = lambda pct, at, f5=50: json.dumps({'type': 'rate_limit_event', 'rate_limit_info': {'unifiedWindows': {
        'five_hour': {'utilization': f5 / 100.0, 'resetsAt': 1}, 'seven_day': {'utilization': pct / 100.0, 'resetsAt': at}}}})
    W1, W2 = 1797606000, 1797606000 + 7 * 86400
    def sess(name, start, end, readings):
        with open(os.path.join(ul, name + '.md'), 'w') as f:
            f.write('# %s\nSweep: x (demo). Started %s, ended %s (5 min), finished. Whole session: x.log\n\nefficiency 80\n' % (name, start, end))
        with open(os.path.join(ul, name + '.log'), 'w') as f:
            f.write('\n'.join(['junk'] + [ev(*x) for x in readings]) + '\n')
        os.utime(os.path.join(ul, name + '.log'), (1, 1))
    sess('2026-12-01-demo-zeta', '2026-12-01 00:00', '00:20', [(10, W1), (11, W1), (10, W1), (13, W1)])   # a dip isn't counted twice
    sess('2026-12-01-demo-alpha', '2026-12-01 00:30', '00:40', [(13, W1, 10), (14, W1, 17)])               # runs second, sorts first; under 2%: five-hour 7 / 12, up to 0.6
    sess('2026-12-02-demo-zeta', '2026-12-02 00:00', '00:20', [(30, W1), (99, W1), (2, W2), (4, W2)])     # daytime use, then a reset
    sess('2026-12-02-demo-alpha', '2026-12-02 00:30', '00:40', [])
    sess('2026-12-02-demo-beta', '2026-12-02 00:45', '00:50', [(6, W2), (6, W2)])
    p = run('usage', '--table', table, '--logs', ul)
    ur = [[c.strip() for c in l.strip('|').split('|')] for l in p.stdout.strip().split('\n') if l]
    check('usage: runs', p.returncode == 0, p.stderr)
    check('usage: rows in run order, own rise (a small one from the five-hour window), other use before, reset followed, no readings', ur == [
        ['2026-12-01', 'demo zeta', '10', '13', '3', '-'], ['2026-12-01', 'demo alpha', '13', '14', '0.6', '0'],
        ['2026-12-02', 'demo zeta', '30', '4', '73', '16'], ['2026-12-02', 'demo alpha', '-', '-', '-', '-'],
        ['2026-12-02', 'demo beta', '6', '6', '0', '2']], ur)
    ut = os.path.join(tmp, 'usage-table.md')
    with open(ut, 'w') as f:
        f.write('### Usage by nights\n| h |\n' + '\n'.join(p.stdout.strip().split('\n')[:2]) + '\n')
    p = run('usage', '--table', ut, '--logs', ul)
    check('usage: rows in the table are not printed again', p.returncode == 0 and '2026-12-01' not in p.stdout and p.stdout.count('\n') == 3, p.stdout)
    with open(ut, 'a') as f:
        f.write(p.stdout)
    p = run('usage-trends', '--table', ut)
    ul_lines = p.stdout.strip().split('\n')
    check('usage trends: per night totals, then averages', p.returncode == 0 and ul_lines[2] == '| 2026-12-01 | 2 | 3.6 | 0 | 14 |'
          and ul_lines[3] == '| 2026-12-02 | 3 | 73 | 18 | 6 |' and ul_lines[4].startswith('| Average (trend) | 2 | 38 | 9 | 10 |'), p.stdout)


    # usage per cycle: a round of the sweep cycle ends when a sweep comes round again; the docs benchmark only adds
    # other use and the week's end; an old night is one cycle; the last cycle is "(so far)" and out of the averages
    D = 'tavern-manager docs'
    cr = [['2026-12-01', 'a x', '1', '3', '2', '-'], ['2026-12-01', D, '3', '4', '1', '0'],
          ['2026-12-02 00:00', 'a x', '4', '6', '2', '0'], ['2026-12-02 00:45', 'b x', '6', '7', '1', '0'],
          ['2026-12-02 06:00', D, '9', '10', '1', '2'], ['2026-12-02 06:45', 'a x', '11', '14', '3', '1'],
          ['2026-12-02 07:30', 'b x', '14', '15', '1', '0'], ['2026-12-02 08:15', 'a x', '15', '16', '1', '0']]
    cy = m.usage_cycles(cr)
    check('usage cycles: old night, two rounds, the last so far, averages of the finished', cy == [
        ['2026-12-01', '2026-12-01', '1', '-', '2', '0', '4'],
        ['2026-12-02 00:00', '2026-12-02 06:00', '2', '6.8', '3', '2', '10'],
        ['2026-12-02 06:45', '2026-12-02 07:30', '2', '1.5', '4', '1', '15'],
        ['2026-12-02 08:15 (so far)', '2026-12-02 08:15', '1', '-', '1', '0', '16'],
        ['Average (trend)', '', '3', '4.1', '3', '1', '10']], cy)
    with open(ut, 'a') as f:
        f.write(''.join('| ' + ' | '.join(r) + ' |\n' for r in cr[2:]))
    p = run('usage-cycles', '--table', ut)
    check('usage cycles: from the table', p.returncode == 0 and p.stdout.startswith('| Cycle | Last run | Sweeps | Hours |') and '(so far)' in p.stdout, p.stdout + p.stderr)
    tday = m.today()
    us2 = [['2026-12-01', 'a x', '1', '21', '20', '-'], [tday + ' 00:45', 'a x', '21', '22', '1', '0']]
    s2 = m.usage_summary(us2)
    check('usage per day: today is "(so far)" and out of the averages', s2[1][0] == tday + ' (so far)' and s2[-1][:3] == ['Average (trend)', '1', '20'], s2)
    h2 = {x['key']: x for x in m.health([], [], us2)}['usage']
    check('health: usage judges only the days that are over', h2['now'] == 20 and h2['dial'] == 'efficiency', h2)
    print('%d passed, %d failed' % (passed, failed))
    if failed:
        print('sandbox kept: ' + tmp)
    else:
        shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
