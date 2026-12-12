#!/usr/bin/env python3
"""Nightly sweep stats for the docs benchmark (SWEEP-DOCS.md, Sweep efficiency).

  python3 tools/sweep-stats.py new [--table DOCS-SCORECARD.md] [--logs /srv/sweeps/logs] [--git /srv/git]
      Table rows for every finished sweep in the logs that the table doesn't have yet (night + sweep), oldest
      first, with Impact "?" for the benchmark to judge. Read from each sweep's summary (.md: start, end, how it
      ended, its own efficiency score) and whole session (.log: turns, tokens, cost), and its repo's commits
      made between its start and end (every branch, no merges; files and lines leave out HISTORY.md).
  python3 tools/sweep-stats.py trends [--table DOCS-SCORECARD.md]
      The summary table: per sweep, each stat's average over all its nights and its trend (the mean of its
      last 7 nights less the mean of the 7 before; blank under 8 nights), the stat score and its gap to the
      sweep's own score. Plus an All row.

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
LOG_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})-(.+)\.md$')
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
        if not m:
            continue
        with open(os.path.join(logs, n), errors='replace') as f:
            text = f.read(256 * 1024)
        h = HEAD_RE.search(text)
        if not h:
            continue
        repo = h.group(2)
        rest = m.group(2)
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
        rows[(m.group(1), '%s %s' % (repo, tag))] = [
            m.group(1), '%s %s' % (repo, tag), ended_word(h.group(8)), fmt(own_score(body)), str(minutes), fmt(turns),
            fmt(tok / 1000 if tok is not None else None), fmt(out / 1000 if out is not None else None),
            fmt(cost, 2), fmt(commits), fmt(files), fmt(lines), '?']
    return rows


def read_table(path):
    """The rows under "### Stats by nights", as lists of cells."""
    try:
        with open(path) as f:
            lines = f.read().split('\n')
    except OSError:
        return []
    rows, inside = [], False
    for line in lines:
        if line.startswith('#'):
            inside = line.strip() == HEADING
            continue
        if inside and re.match(r'^\| \d{4}-\d{2}-\d{2} \|', line):
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            if len(cells) == len(COLUMNS):
                rows.append(cells)
    return rows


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


def trends(rows):
    scored = stat_scores(rows)
    sweeps = sorted(set(d['Sweep'] for d, _ in scored))
    out = ['| ' + ' | '.join(SUMMARY) + ' |', '|' + '---|' * len(SUMMARY)]

    def line(name, items):
        own = [num(d['Own']) for d, _ in items]
        stat = [s for _, s in items]
        gap = [o - s if o is not None and s is not None else None for o, s in zip(own, stat)]
        cells = [name, str(len(items)), avg_trend(own), avg_trend(stat), avg_trend(gap)]
        cells += [avg_trend([num(d[c]) for d, _ in items], ND.get(c, 0)) for c in ('Min', 'Turns', 'Tokens k', 'Cost $', 'Commits', 'Lines', 'Impact')]
        return '| ' + ' | '.join(cells) + ' |'
    for s in sweeps:
        out.append(line(s, [x for x in scored if x[0]['Sweep'] == s]))
    # All: per night, the mean of every sweep's value that night (cost, tokens and the rest summed instead)
    nights = sorted(set(d['Night'] for d, _ in scored))
    per = []
    for n in nights:
        items = [x for x in scored if x[0]['Night'] == n]
        def mean(vals):
            vals = [v for v in vals if v is not None]
            return sum(vals) / len(vals) if vals else None
        def total(col):
            vals = [num(d[col]) for d, _ in items if num(d[col]) is not None]
            return sum(vals) if vals else None
        own = mean([num(d['Own']) for d, _ in items])
        stat = mean([s for _, s in items])
        per.append({'Own': own, 'Stat': stat, 'Gap': own - stat if own is not None and stat is not None else None,
                    'Min': total('Min'), 'Turns': total('Turns'), 'Tokens k': total('Tokens k'), 'Cost $': total('Cost $'),
                    'Commits': total('Commits'), 'Lines': total('Lines'), 'Impact': mean([num(d['Impact']) for d, _ in items])})
    cells = ['All (night totals; scores and impact: means)', str(len(nights))] + [avg_trend([p[c] for p in per], ND.get(c, 0)) for c in SUMMARY[2:]]
    out.append('| ' + ' | '.join(cells) + ' |')
    return '\n'.join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cmd', choices=['new', 'trends'])
    ap.add_argument('--table', default='DOCS-SCORECARD.md')
    ap.add_argument('--logs', default='/srv/sweeps/logs')
    ap.add_argument('--git', default='/srv/git')
    a = ap.parse_args()
    have = {(r[0], r[1]) for r in read_table(a.table)}
    if a.cmd == 'new':
        rows = collect(a.logs, a.git)
        for k in sorted(rows):
            if k not in have:
                print('| ' + ' | '.join(rows[k]) + ' |')
    else:
        print(trends(read_table(a.table)))


if __name__ == '__main__':
    sys.exit(main())
