#!/usr/bin/env python3
"""Nightly sweep stats for the docs benchmark (SWEEP-DOCS.md, Sweep efficiency).

  python3 tools/sweep-stats.py new [--table DOCS-SCORECARD.md] [--logs /srv/sweeps/logs] [--git /srv/git]
      Table rows for every finished sweep in the logs that the table doesn't have yet (night + sweep), oldest
      first, with Impact "?" for the benchmark to judge. Read from each sweep's summary (.md: start, end, how it
      ended, its own efficiency score) and whole session (.log: turns, tokens, cost), and its repo's commits
      made between its start and end (every branch, no merges; files and lines leave out HISTORY.md).
  python3 tools/sweep-stats.py backlog [--table ...] [--logs ...] [--git ...]
      "Backlog by nights" rows the table doesn't have yet, one per repo per finished night: its open questions
      (under "## Nightly Sweep Questions") and open items (every other `- [ ]` entry) in BACKLOG.md on `main` at the
      end of the night's run, and how many of each the run added and removed (its first sweep's start against its
      last one's end, so daytime edits don't count; an entry moved into the questions is an item removed and a
      question added). A night still running is left for the next night.
  python3 tools/sweep-stats.py backlog-trends [--table ...]
      Each count's average and trend per repo, and for all repos (night totals).
  python3 tools/sweep-stats.py usage [--table ...] [--logs ...]
      "Usage by nights" rows the table doesn't have yet, one per finished sweep: the weekly usage percent at its
      session's first and last reading (the rate_limit_event lines in its .log, seven-day window), what the sweep
      itself used (the rise between them), and what everything else used since the previous sweep's last reading
      (interactive sessions, chat), so other use never counts as the sweep's. A weekly reset is followed through.
  python3 tools/sweep-stats.py usage-trends [--table ...]
      Per night: the sweeps' total, other use and the week's percent at the end; then averages and trends.
  python3 tools/sweep-stats.py trends [--table DOCS-SCORECARD.md]
      The summary table: per sweep, each stat's average over all its nights and its trend (the mean of its
      last 7 nights less the mean of the 7 before; blank under 8 nights), the stat score and its gap to the
      sweep's own score. Plus an All row.

Logs are <date>-<repo>-<tag>.md/.log; an extra run of a day (SWEEP_RUN=2 in the nightly script, Ricky's exception
to one run a night) writes <date>-run2-<repo>-<tag> and counts as its own night, "<date> run 2", so both runs keep
their rows.

The table lives in DOCS-SCORECARD.md under "### Stats by nights" (appended, never edited, except a "?" Impact
the benchmark fills in later). Columns: COLUMNS below.

Stat score, 1 to 100, per night (needs Impact):
  output   = OUTPUT[impact]: 0 -> 10 (nothing done, or it failed), 1 -> 60 (share checked, nothing to show),
             2 -> 80 (solid: an item built, a fix with tests, a real finding), 3 -> 100 (major)
  economy  = min(1, the sweep's median cost over its earlier nights / tonight's cost)    (1 with no earlier night)
  speed    = min(1, the sweep's median minutes over its earlier nights / tonight's minutes)
  stat     = output x (0.75 + 0.25 x (0.6 x economy + 0.4 x speed)), halved if it didn't finish, rounded
So a sweep at its usual cost and time scores its output; one that costs twice its usual and takes twice as long
loses an eighth. Gap = own score - stat score: positive means it rates itself higher than its stats do.
"""
import argparse
import datetime
import json
import os
import re
import statistics
import subprocess
import sys
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/Chicago')
COLUMNS = ['Night', 'Sweep', 'Ended', 'Own', 'Min', 'Turns', 'Tokens k', 'Out k', 'Cost $', 'Commits', 'Files', 'Lines', 'Impact']
HEADING = '### Stats by nights'
OUTPUT = {0: 10, 1: 60, 2: 80, 3: 100}
HISTORY_WINDOW = 14       # earlier nights the medians use
TREND = 7
LOG_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})(?:-run([2-9]))?-(.+)\.(md|log)$')   # <date>[-runN]-<repo>-<tag>


def night_of(m):
    """The night a log belongs to: its date, or "<date> run N" for an extra run of a day (SWEEP_RUN in the
    nightly script), kept as a separate night so the first run's rows stand."""
    return m.group(1) + (' run ' + m.group(2) if m.group(2) else '')
HEAD_RE = re.compile(r'^Sweep: (.+) \(([a-z0-9-]+)\)\. Started (\d{4}-\d{2}-\d{2}) (\d\d):(\d\d), ended (\d\d):(\d\d)[^,]*, (.+?)\. Whole session', re.M)
OWN_RE = re.compile(r'efficiency\D{0,25}?(\d{1,3})(?!\d|\s*min)', re.I)


def own_score(text):
    for m in OWN_RE.finditer(text.replace('*', '')):
        n = int(m.group(1))
        if 1 <= n <= 100:
            return n
    return None


def session_stats(path):
    """(turns, tokens, output tokens, cost) from a whole session: cost and tokens from the last result (they
    add up across results), turns summed over results. None for each that isn't there."""
    turns, last = 0, None
    try:
        f = open(path, errors='replace')
    except OSError:
        return None, None, None, None
    with f:
        for line in f:
            if '"type":"result"' not in line.replace(' ', ''):
                continue
            try:
                o = json.loads(line)
            except ValueError:
                continue
            if o.get('type') == 'result':
                turns += int(o.get('num_turns') or 0)
                last = o
    if not last:
        return None, None, None, None
    tok = out = 0
    for u in (last.get('modelUsage') or {}).values():
        out += int(u.get('outputTokens') or 0)
        tok += sum(int(u.get(k) or 0) for k in ('inputTokens', 'outputTokens', 'cacheReadInputTokens', 'cacheCreationInputTokens'))
    cost = last.get('total_cost_usd')
    return turns, tok, out, (float(cost) if cost is not None else None)


def contributions(git_root, repo, t0, t1):
    """(commits, files, lines) made in `repo` between t0 and t1 (unix times), every branch, no merges."""
    path = os.path.join(git_root, repo + '.git')
    if not os.path.isdir(path):
        return None, None, None
    p = subprocess.run(['git', '-C', path, 'log', '--all', '--no-merges', '--since=@%d' % t0, '--until=@%d' % t1,
                        '--format=@%H', '--numstat'], capture_output=True, text=True)
    if p.returncode:
        return None, None, None
    commits, files, lines = set(), set(), 0
    for line in p.stdout.split('\n'):
        if line.startswith('@'):
            commits.add(line[1:])
            continue
        parts = line.split('\t')
        if len(parts) == 3 and not parts[2].endswith('HISTORY.md'):
            files.add(parts[2])
            lines += sum(int(x) for x in parts[:2] if x.isdigit())
    return len(commits), len(files), lines


def ended_word(status):
    if status == 'finished':
        return 'ok'
    if 'cap' in status:
        return 'cap'
    m = re.search(r'code (\d+)', status)
    return 'code ' + m.group(1) if m else status[:12]


def fmt(v, nd=0):
    if v is None:
        return '-'
    return ('%.' + str(nd) + 'f') % v if nd else str(int(round(v)))


def collect(logs, git_root):
    """{(night, sweep): row} for every finished sweep in the logs."""
    rows = {}
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return rows
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group(4) != 'md':
            continue
        with open(os.path.join(logs, n), errors='replace') as f:
            text = f.read(256 * 1024)
        h = HEAD_RE.search(text)
        if not h:
            continue
        repo = h.group(2)
        rest = m.group(3)
        tag = rest[len(repo) + 1:] if rest.startswith(repo + '-') else rest
        day = datetime.datetime.strptime(h.group(3), '%Y-%m-%d')
        start = day.replace(hour=int(h.group(4)), minute=int(h.group(5)), tzinfo=TZ)
        end = day.replace(hour=int(h.group(6)), minute=int(h.group(7)), tzinfo=TZ)
        if end < start:
            end += datetime.timedelta(days=1)
        t0, t1 = int(start.timestamp()), int(end.timestamp()) + 59
        mins = re.search(r'\((\d+) min\)', text[h.start():h.end()])
        minutes = int(mins.group(1)) if mins else int((end - start).total_seconds() // 60)
        turns, tok, out, cost = session_stats(os.path.join(logs, n[:-3] + '.log'))
        commits, files, lines = contributions(git_root, repo, t0, t1)
        body = text[h.end():]
        night = night_of(m)
        rows[(night, '%s %s' % (repo, tag))] = [
            night, '%s %s' % (repo, tag), ended_word(h.group(8)), fmt(own_score(body)), str(minutes), fmt(turns),
            fmt(tok / 1000 if tok is not None else None), fmt(out / 1000 if out is not None else None),
            fmt(cost, 2), fmt(commits), fmt(files), fmt(lines), '?']
    return rows


def table_rows(text, heading, ncols):
    """The rows (lists of cells) of the table under `heading` (a "### ..." or "## ..." line), dated rows only."""
    rows, inside = [], False
    for line in text.split('\n'):
        if line.startswith('#'):
            inside = line.strip() == heading
            continue
        if inside and re.match(r'^\| \d{4}-\d{2}-\d{2}', line):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) == ncols:
                rows.append(cells)
    return rows


def read_text(path):
    try:
        with open(path) as f:
            return f.read()
    except OSError:
        return ''


def read_table(path):
    """The rows under "### Stats by nights"."""
    return table_rows(read_text(path), HEADING, len(COLUMNS))


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return None


def stat_scores(rows):
    """[(row, stat or None)] in table order; medians from each sweep's earlier nights."""
    seen, out = {}, []
    for r in sorted(rows, key=lambda r: r[0]):
        d = dict(zip(COLUMNS, r))
        earlier = seen.setdefault(d['Sweep'], [])[-HISTORY_WINDOW:]
        imp = num(d['Impact'])
        stat = None
        if imp is not None and int(imp) in OUTPUT:
            def ratio(col):
                past = [num(e[col]) for e in earlier if num(e[col])]
                now = num(d[col])
                if not past or not now:
                    return 1.0
                return min(1.0, statistics.median(past) / now)
            s = OUTPUT[int(imp)] * (0.75 + 0.25 * (0.6 * ratio('Cost $') + 0.4 * ratio('Min')))
            if d['Ended'] != 'ok':
                s /= 2
            stat = max(1, min(100, int(round(s))))
        seen[d['Sweep']].append(d)
        out.append((d, stat))
    return out


def avg_trend(vals, nd=0):
    """'avg trend': the mean of all, then the mean of the last 7 less the mean of the 7 before (none under 8)."""
    vals = [v for v in vals if v is not None]
    if not vals:
        return '-'
    a = sum(vals) / len(vals)
    t = ''
    if len(vals) > TREND:
        last, before = vals[-TREND:], vals[-2 * TREND:-TREND]
        d = sum(last) / len(last) - sum(before) / len(before)
        t = (' %+.' + str(nd) + 'f') % d if nd else ' %+d' % round(d)
    return fmt(a, nd) + t


ND = {'Cost $': 2, 'Impact': 1}   # decimals shown
SUMMARY = ['Sweep', 'Nights', 'Own', 'Stat', 'Gap', 'Min', 'Turns', 'Tokens k', 'Cost $', 'Commits', 'Lines', 'Impact']


def mean(vals):
    vals = [v for v in vals if v is not None]
    return sum(vals) / len(vals) if vals else None


def night_totals(scored):
    """Per night: scores and impact as means over its sweeps, the rest summed."""
    out = []
    for n in sorted(set(d['Night'] for d, _ in scored)):
        items = [x for x in scored if x[0]['Night'] == n]

        def total(col):
            vals = [num(d[col]) for d, _ in items if num(d[col]) is not None]
            return sum(vals) if vals else None
        own = mean([num(d['Own']) for d, _ in items])
        stat = mean([s for _, s in items])
        out.append({'Night': n, 'Sweeps': len(items), 'Own': own, 'Stat': stat,
                    'Gap': own - stat if own is not None and stat is not None else None,
                    'Min': total('Min'), 'Turns': total('Turns'), 'Tokens k': total('Tokens k'), 'Cost $': total('Cost $'),
                    'Commits': total('Commits'), 'Lines': total('Lines'), 'Impact': mean([num(d['Impact']) for d, _ in items])})
    return out


def summary(rows):
    """The summary table's rows (lists of cells, SUMMARY columns): one per sweep, then All."""
    scored = stat_scores(rows)
    out = []
    for name in sorted(set(d['Sweep'] for d, _ in scored)):
        items = [x for x in scored if x[0]['Sweep'] == name]
        own = [num(d['Own']) for d, _ in items]
        stat = [s for _, s in items]
        gap = [o - s if o is not None and s is not None else None for o, s in zip(own, stat)]
        cells = [name, str(len(items)), avg_trend(own), avg_trend(stat), avg_trend(gap)]
        cells += [avg_trend([num(d[c]) for d, _ in items], ND.get(c, 0)) for c in SUMMARY[5:]]
        out.append(cells)
    per = night_totals(scored)
    out.append(['All (night totals; scores and impact: means)', str(len(per))] + [avg_trend([p[c] for p in per], ND.get(c, 0)) for c in SUMMARY[2:]])
    return out


def md_table(columns, rows):
    return '\n'.join(['| ' + ' | '.join(columns) + ' |', '|' + '---|' * len(columns)] + ['| ' + ' | '.join(r) + ' |' for r in rows])


def trends(rows):
    return md_table(SUMMARY, summary(rows))


# ---------- backlog trends ----------

BL_HEADING = '### Backlog by nights'
BL_COLUMNS = ['Night', 'Repo', 'Questions', 'Items', 'Q added', 'Q removed', 'Items added', 'Items removed']
BL_SUMMARY = ['Repo', 'Nights', 'Questions', 'Items', 'Q added', 'Q removed', 'Items added', 'Items removed']
OPEN_RE = re.compile(r'^- \[ \] (.+)$')


def backlog_entries(text):
    """(questions, items): the keys of the open entries, under "## Nightly Sweep Questions" and everywhere else.
    A key is the entry up to its first ";" (later "; asked ..." notes and answers don't change it)."""
    qs, items, in_q = set(), set(), False
    for line in (text or '').split('\n'):
        if line.startswith('## '):
            in_q = line.lower().startswith('## nightly sweep questions')
            continue
        m = OPEN_RE.match(line)
        if m:
            key = re.sub(r'\s+', ' ', m.group(1).split(';', 1)[0]).strip()[:120]
            (qs if in_q else items).add(key)
    return qs, items


def backlog_at(git_root, repo, t):
    """BACKLOG.md on `main` as it was at unix time t ('' if none)."""
    path = os.path.join(git_root, repo + '.git')
    p = subprocess.run(['git', '-C', path, 'rev-list', '-1', '--first-parent', '--before=@%d' % t, 'main'], capture_output=True, text=True)
    c = p.stdout.strip()
    if p.returncode or not c:
        return ''
    p = subprocess.run(['git', '-C', path, 'show', c + ':BACKLOG.md'], capture_output=True, text=True)
    return p.stdout if p.returncode == 0 else ''


def suite_nights(logs):
    """{night: (start, end, repos, done)}: the night's run from its first sweep's start to its last one's end (unix
    times, from the summaries), the repos its sweeps ran in, and whether it is over (no sweep still writing its
    .log: a .log with no newer .md)."""
    nights = {}
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return nights
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group(4) != 'md':
            continue
        h = HEAD_RE.search(read_text(os.path.join(logs, n))[:4096])
        if not h:
            continue
        day = datetime.datetime.strptime(h.group(3), '%Y-%m-%d')
        start = day.replace(hour=int(h.group(4)), minute=int(h.group(5)), tzinfo=TZ)
        end = day.replace(hour=int(h.group(6)), minute=int(h.group(7)), tzinfo=TZ)
        if end < start:
            end += datetime.timedelta(days=1)
        a, b, repos, _ = nights.get(night_of(m), (None, None, set(), True))
        repos.add(h.group(2))
        nights[night_of(m)] = (min(a or start.timestamp(), start.timestamp()), max(b or 0, end.timestamp() + 59), repos, True)
    for n in names:
        m = LOG_RE.match(n)
        if m and m.group(4) == 'log' and night_of(m) in nights:
            md = os.path.join(logs, n[:-4] + '.md')
            if not os.path.isfile(md) or os.path.getmtime(md) < os.path.getmtime(os.path.join(logs, n)):
                a, b, repos, _ = nights[night_of(m)]
                nights[night_of(m)] = (a, b, repos, False)
    return nights


def backlog_rows(logs, git_root, repos=None):
    """{(night, repo): row} for every finished night: each repo's open questions and items at the end of the run,
    and how many of each the run added and removed (start of the run against its end)."""
    out = {}
    nights = suite_nights(logs)
    every = sorted(set(r for v in nights.values() for r in v[2])) if repos is None else repos
    for night in sorted(nights):
        start, end, _, done = nights[night]
        if not done:
            continue
        for repo in every:
            if not os.path.isdir(os.path.join(git_root, repo + '.git')):
                continue
            q0, i0 = backlog_entries(backlog_at(git_root, repo, int(start) - 1))
            q1, i1 = backlog_entries(backlog_at(git_root, repo, int(end)))
            out[(night, repo)] = [night, repo, str(len(q1)), str(len(i1)), str(len(q1 - q0)), str(len(q0 - q1)),
                                  str(len(i1 - i0)), str(len(i0 - i1))]
    return out


def backlog_summary(rows):
    """One row per repo, then All (night totals): each count's average and trend."""
    out = []
    def line(name, items):
        return [name, str(len(items))] + [avg_trend([num(r[c]) for r in items]) for c in range(2, len(BL_COLUMNS))]
    for repo in sorted(set(r[1] for r in rows)):
        out.append(line(repo, sorted([r for r in rows if r[1] == repo])))
    per = []
    for n in sorted(set(r[0] for r in rows)):
        items = [r for r in rows if r[0] == n]
        per.append([n, 'All'] + [str(sum(num(r[c]) or 0 for r in items)) for c in range(2, len(BL_COLUMNS))])
    out.append(line('All (night totals)', per))
    return out


# ---------- usage (weekly limit) ----------

US_HEADING = '### Usage by nights'
US_COLUMNS = ['Night', 'Sweep', 'Start %', 'End %', 'Sweep %', 'Other use before %']
US_SUMMARY = ['Night', 'Sweeps', 'Sweeps %', 'Other use %', 'Week at end %']
RESET_GAP = 3600          # a seven-day resetsAt this much later is a new week, not a drift


def week_readings(path):
    """[(percent, resetsAt)] in session order: the seven-day window of each rate_limit_event in a whole session."""
    out = []
    try:
        f = open(path, errors='replace')
    except OSError:
        return out
    with f:
        for line in f:
            if 'rate_limit_event' not in line:
                continue
            try:
                w = json.loads(line)['rate_limit_info']['unifiedWindows']['seven_day']
                out.append((int(round(float(w['utilization']) * 100)), int(w['resetsAt'])))
            except (ValueError, KeyError, TypeError):
                continue
    return out


def rise(readings):
    """Percent used across readings: each rise over the week's high-water mark; after a reset the new week's
    reading counts from 0. A dip within a week (rounding) is not counted twice."""
    total, hw, week = 0, None, None
    for pct, at in readings:
        if week is None:
            hw, week = pct, at
        elif at > week + RESET_GAP:
            total += pct
            hw, week = pct, at
        else:
            if pct > hw:
                total += pct - hw
                hw = pct
            week = max(week, at)
    return total


def usage_rows(logs):
    """{(night, sweep): row} for every finished sweep, in start order (dict order), each chained to the sweep before it."""
    found = []
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return {}
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group(4) != 'md':
            continue
        h = HEAD_RE.search(read_text(os.path.join(logs, n))[:4096])
        if not h:
            continue
        repo, rest = h.group(2), m.group(3)
        tag = rest[len(repo) + 1:] if rest.startswith(repo + '-') else rest
        day = datetime.datetime.strptime(h.group(3), '%Y-%m-%d')
        start = day.replace(hour=int(h.group(4)), minute=int(h.group(5)), tzinfo=TZ)
        found.append((start.timestamp(), night_of(m), '%s %s' % (repo, tag), os.path.join(logs, n[:-3] + '.log')))
    rows, last = {}, None
    for _, night, sweep, log in sorted(found):
        r = week_readings(log)
        if not r:
            rows[(night, sweep)] = [night, sweep, '-', '-', '-', '-']
            continue
        before = str(rise([last, r[0]])) if last else '-'
        rows[(night, sweep)] = [night, sweep, str(r[0][0]), str(r[-1][0]), str(rise(r)), before]
        last = r[-1]
    return rows


def usage_summary(rows):
    """One row per night (sweeps' total, other use before and between them, the week at its end), then averages."""
    out, per = [], []
    for n in sorted(set(r[0] for r in rows)):
        items = [r for r in rows if r[0] == n]
        def total(c):
            vals = [num(r[c]) for r in items if num(r[c]) is not None]
            return sum(vals) if vals else None
        ends = [num(r[3]) for r in items if num(r[3]) is not None]
        per.append([n, len(items), total(4), total(5), ends[-1] if ends else None])
    for p in per:
        out.append([p[0], str(p[1])] + [fmt(v) for v in p[2:]])
    out.append(['Average (trend)', str(len(per))] + [avg_trend([p[c] for p in per]) for c in range(2, len(US_SUMMARY))])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cmd', choices=['new', 'trends', 'backlog', 'backlog-trends', 'usage', 'usage-trends'])
    ap.add_argument('--table', default='DOCS-SCORECARD.md')
    ap.add_argument('--logs', default='/srv/sweeps/logs')
    ap.add_argument('--git', default='/srv/git')
    a = ap.parse_args()
    text = read_text(a.table)
    if a.cmd == 'usage':
        have = {(r[0], r[1]) for r in table_rows(text, US_HEADING, len(US_COLUMNS))}
        rows = usage_rows(a.logs)
        for k in rows:                      # in start order
            if k not in have:
                print('| ' + ' | '.join(rows[k]) + ' |')
    elif a.cmd == 'usage-trends':
        print(md_table(US_SUMMARY, usage_summary(table_rows(text, US_HEADING, len(US_COLUMNS)))))
    elif a.cmd in ('new', 'backlog'):
        have_rows = table_rows(text, HEADING, len(COLUMNS)) if a.cmd == 'new' else table_rows(text, BL_HEADING, len(BL_COLUMNS))
        have = {(r[0], r[1]) for r in have_rows}
        rows = collect(a.logs, a.git) if a.cmd == 'new' else backlog_rows(a.logs, a.git)
        for k in sorted(rows):
            if k not in have:
                print('| ' + ' | '.join(rows[k]) + ' |')
    elif a.cmd == 'trends':
        print(trends(table_rows(text, HEADING, len(COLUMNS))))
    else:
        print(md_table(BL_SUMMARY, backlog_summary(table_rows(text, BL_HEADING, len(BL_COLUMNS)))))


if __name__ == '__main__':
    sys.exit(main())
