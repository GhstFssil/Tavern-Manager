#!/usr/bin/env python3
"""Nightly sweep stats for the docs benchmark (SWEEP-DOCS.md, Sweep efficiency).

  python3 tools/sweep-stats.py new [--table DOCS-SCORECARD.md] [--logs /srv/sweeps/logs] [--git /srv/git]
      Table rows for every finished sweep in the logs that the table doesn't have yet (night + sweep), oldest
      first, with Impact "?" for the benchmark to judge. Read from each sweep's summary (.md: start, end, how it
      ended, its own efficiency score) and whole session (.log: turns, tokens, cost), and its repo's commits
      made between its start and end (every branch, no merges; files and lines leave out HISTORY.md).
  python3 tools/sweep-stats.py update [--table ...] [--logs ...] [--git ...]
      All the table work that needs no judgement, written into the table file in place: appends the new rows of
      "Backlog by nights", "Usage by nights" and "Progress by nights", then replaces the efficiency, backlog, progress,
      usage and usage-by-cycles trend tables. Run after `new`'s rows (Impact judged) are appended.
  python3 tools/sweep-stats.py backlog [--table ...] [--logs ...] [--git ...]
      "Backlog by nights" rows the table doesn't have yet, one per repo per finished night: its open questions
      (under "## Nightly Sweep Questions") and open items (every other `- [ ]` entry) in BACKLOG.md on `main` at the
      end of the night's run, and how many of each the run added and removed (its first sweep's start against its
      last one's end, so daytime edits don't count; an entry moved into the questions is an item removed and a
      question added). A night still running is left for the next night.
  python3 tools/sweep-stats.py backlog-trends [--table ...]
      Each count's average and trend per repo, and for all repos (night totals).
  python3 tools/sweep-stats.py progress [--table ...] [--logs ...] [--git ...]
      "Progress by nights" rows the table doesn't have yet, one per repo per finished night: items completed in the
      run (from git: newly parked under "## Built on ..." or gone from the open items, not moved to the questions),
      Ricky's answers since the previous night's run (`- A (Ricky...` lines added on `main`), and the sweeps' own
      Counts lines summed (built, added, asked, resolved, own; "-" before the sweeps wrote them).
  python3 tools/sweep-stats.py progress-trends [--table ...]
      The readout: completed, answered, contributions (built + added + asked + resolved + own) and own, each its
      average a night and last night's, per repo and all repos. health() (used by the backlog service's /trends)
      gives the efficiency health HUD from the backlog, progress and usage tables.
  python3 tools/sweep-stats.py usage [--table ...] [--logs ...]
      "Usage by nights" rows the table doesn't have yet, one per finished sweep: the weekly usage percent at its
      session's first and last reading (the rate_limit_event lines in its .log, seven-day window), what the sweep
      itself used (the rise between them; under 2%, its five-hour window's rise / 12, rounded up to a tenth, since
      whole weekly percents hide a small run), and what everything else used since the previous sweep's last reading
      (interactive sessions, chat), so other use never counts as the sweep's. A weekly reset is followed through.
  python3 tools/sweep-stats.py usage-trends [--table ...]
      Per day (midnight to midnight, Chicago; the weekly limit's measure and the health HUD's): the sweeps' total,
      other use and the week's percent at the end; today, not over yet, is marked "(so far)" and left out of the
      averages and trends.
  python3 tools/sweep-stats.py usage-cycles [--table ...]
      Per cycle (a round of the sweep cycle: every sweep but the docs benchmark once; before the cycle, each night
      was one): its first and last run, sweeps, hours to the next cycle's start, the sweeps' total, other use and the
      week's percent at its end; the cycle still going is marked "(so far)" and left out of the averages and trends.
      The docs benchmark runs once a day, not once a cycle: its own use counts per day only.
  python3 tools/sweep-stats.py trends [--table DOCS-SCORECARD.md]
      The summary table: per sweep, each stat's average over all its nights and its trend (the mean of its
      last 7 nights less the mean of the 7 before; blank under 8 nights), the stat score and its gap to the
      sweep's own score. Plus an All row.

Logs are <date>-<HHMM>-<repo>-<tag>.md/.log from the sweep cycle (since 2026-12-12): each run's rows are labelled
"<date> HH:MM", and every total "a night" (night totals, backlog, progress, usage per night) is per day: all the runs
that started that date, counted once the day has passed. Older logs: <date>-<repo>-<tag>, one night each, and
<date>-run2-<repo>-<tag> (the old SWEEP_RUN exception), its own night "<date> run 2".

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
import math
import os
import re
import statistics
import subprocess
import sys
import time
from zoneinfo import ZoneInfo

TZ = ZoneInfo('America/Chicago')
COLUMNS = ['Night', 'Sweep', 'Ended', 'Own', 'Min', 'Turns', 'Tokens k', 'Out k', 'Cost $', 'Commits', 'Files', 'Lines', 'Impact']
HEADING = '### Stats by nights'
OUTPUT = {0: 10, 1: 60, 2: 80, 3: 100}
HISTORY_WINDOW = 14       # earlier nights the medians use
TREND = 7
# <date>[-runN|-HHMM]-<repo>-<tag>: runN from the old nightly script's SWEEP_RUN, HHMM from the sweep cycle
LOG_RE = re.compile(r'^(?P<date>\d{4}-\d{2}-\d{2})(?:-run(?P<run>[2-9]))?(?:-(?P<slot>[0-2]\d[0-5]\d))?-(?P<rest>.+)\.(?P<ext>md|log)$')
SLOT_LABEL_RE = re.compile(r' \d\d:\d\d$')


def run_of(m):
    """One sweep run's label, the first column of its per-sweep rows: its date, "<date> run N" (an extra run of a
    day under the old nightly script) or, under the sweep cycle, "<date> HH:MM" (its start), so a sweep that runs
    twice a day keeps both rows."""
    if m.group('slot'):
        return '%s %s:%s' % (m.group('date'), m.group('slot')[:2], m.group('slot')[2:])
    return m.group('date') + (' run ' + m.group('run') if m.group('run') else '')


def day_of(label):
    """The night (the day, since the sweep cycle) a run label counts toward: "<date> HH:MM" counts toward its
    date; the old labels are their own night."""
    return SLOT_LABEL_RE.sub('', label)


def night_of(m):
    return day_of(run_of(m))


def today():
    return datetime.datetime.now(TZ).strftime('%Y-%m-%d')
HEAD_RE = re.compile(r'^Sweep: (.+) \(([a-z0-9-]+)\)\. Started (\d{4}-\d{2}-\d{2}) (\d\d):(\d\d), ended (\d\d):(\d\d)[^,]*, (.+?)\. Whole session', re.M)
OWN_RE = re.compile(r'efficiency\D{0,25}?(\d{1,3})(?!\d|\s*min)', re.I)


LINE_RE = re.compile(r'\d+\s*min(?:utes?)?,\s*efficiency\s*(\d{1,3})\b', re.I)  # "NN min, efficiency NN": the sweeps' own line, tried first


def own_score(text):
    for m in LINE_RE.finditer(text):
        if 1 <= int(m.group(1)) <= 100:
            return int(m.group(1))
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


def history_lines(git_root, repo, tag, t0, t1):
    """The HISTORY.md lines added in `repo` between t0 and t1, the sweep's own ("| <tag>: ...") if any say so."""
    path = os.path.join(git_root, repo + '.git')
    if not os.path.isdir(path):
        return []
    p = subprocess.run(['git', '-C', path, 'log', '--all', '--no-merges', '--reverse', '--since=@%d' % t0, '--until=@%d' % t1,
                        '--format=', '-p', '-U0', '--', 'HISTORY.md'], capture_output=True, text=True, errors='replace')
    added = list(dict.fromkeys(l[1:] for l in p.stdout.split('\n') if l.startswith('+- ')))
    own = [l for l in added if (l.split(' | ') + ['', ''])[2].startswith(tag + ':')]
    return [l[:300] for l in own or added]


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


def collect(logs, git_root, history=None):
    """{(night, sweep): row} for every finished sweep in the logs; `history`, if given, gets each one's HISTORY.md lines."""
    rows = {}
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return rows
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group('ext') != 'md':
            continue
        with open(os.path.join(logs, n), errors='replace') as f:
            text = f.read(256 * 1024)
        h = HEAD_RE.search(text)
        if not h:
            continue
        repo = h.group(2)
        rest = m.group('rest')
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
        night = run_of(m)
        if history is not None:
            history[(night, '%s %s' % (repo, tag))] = history_lines(git_root, repo, tag, t0, t1)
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
    for n in sorted(set(day_of(d['Night']) for d, _ in scored)):
        items = [x for x in scored if day_of(x[0]['Night']) == n]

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
PARKED_RE = re.compile(r'^- \[[ x]\] (.+)$')   # parked entries are written either way


def backlog_entries(text):
    """(questions, items): the keys of the open entries, under "## Nightly Sweep Questions" and everywhere else
    but "## Built on ..." (entries built on a nightly branch, parked until it is published).
    A key is the entry up to its first ";" (later "; asked ..." notes and answers don't change it)."""
    qs, items, in_q, built = set(), set(), False, False
    for line in (text or '').split('\n'):
        if line.startswith('## '):
            in_q = line.lower().startswith('## nightly sweep questions')
            built = line.lower().startswith('## built on')   # parked, built: not open (from 2026-12-12 night 2 on)
            continue
        m = OPEN_RE.match(line)
        if m and not built:
            key = re.sub(r'\s+', ' ', m.group(1).split(';', 1)[0]).strip()[:120]
            (qs if in_q else items).add(key)
    return qs, items


def built_entries(text):
    """The keys of the entries under "## Built on ..." (built on a nightly branch, parked until it is published)."""
    out, inside = set(), False
    for line in (text or '').split('\n'):
        if line.startswith('## '):
            inside = line.lower().startswith('## built on')
            continue
        m = PARKED_RE.match(line)
        if m and inside:
            out.add(re.sub(r'\s+', ' ', m.group(1).split(';', 1)[0]).strip()[:120])
    return out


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
        if not m or m.group('ext') != 'md':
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
        if m and m.group('ext') == 'log' and night_of(m) in nights:
            md = os.path.join(logs, n[:-4] + '.md')
            if not os.path.isfile(md) or os.path.getmtime(md) < os.path.getmtime(os.path.join(logs, n)):
                a, b, repos, _ = nights[night_of(m)]
                nights[night_of(m)] = (a, b, repos, False)
    t = today()
    for night, (a, b, repos, done) in list(nights.items()):
        if night >= t and cycle_day(logs, night):   # the sweep cycle runs all day: a day is over once it has passed
            nights[night] = (a, b, repos, False)
    return nights


def cycle_day(logs, night):
    """True if any of the night's logs is the sweep cycle's (<date>-HHMM-...)."""
    try:
        return any((lambda m: m and m.group('slot') and m.group('date') == night)(LOG_RE.match(n)) for n in os.listdir(logs))
    except OSError:
        return False


def backlog_rows(logs, git_root, repos=None, after=''):
    """{(night, repo): row} for every finished night: each repo's open questions and items at the end of the run,
    and how many of each the run added and removed (start of the run against its end). `after`: only later nights."""
    out = {}
    nights = suite_nights(logs)
    every = sorted(set(r for v in nights.values() for r in v[2])) if repos is None else repos
    for night in sorted(nights):
        start, end, _, done = nights[night]
        if not done or night <= after:
            continue
        for repo in every:
            if not os.path.isdir(os.path.join(git_root, repo + '.git')):
                continue
            q0, i0 = backlog_entries(backlog_at(git_root, repo, int(start) - 1))
            q1, i1 = backlog_entries(backlog_at(git_root, repo, int(end)))
            out[(night, repo)] = [night, repo, str(len(q1)), str(len(i1)), str(len(q1 - q0)), str(len(q0 - q1)),
                                  str(len(i1 - i0)), str(len(i0 - i1))]
    return out


def catch_up(rows, build, logs, git_root):
    """A table's rows plus those of every finished night after its last one, worked out now with `build` (backlog_rows
    or progress_rows). The docs benchmark runs in a day's last slot, before that day is over, so it records a day
    only a day later. An empty table stays empty."""
    if not rows:
        return rows
    new = build(logs, git_root, after=max(r[0] for r in rows))
    return rows + [new[k] for k in sorted(new)]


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


# ---------- progress: work done per night, contributions, health ----------

PR_HEADING = '### Progress by nights'
PR_COLUMNS = ['Night', 'Repo', 'Completed', 'Answered', 'Built', 'Added', 'Asked', 'Resolved', 'Own']
PR_SUMMARY = ['Repo', 'Nights', 'Completed', 'Completed last', 'Answered', 'Answered last', 'Contributions', 'Contributions last', 'Own', 'Own last']
COUNTS = ('built', 'added', 'asked', 'resolved', 'own')
COUNTS_RE = re.compile(r'Counts: built (\d+), added (\d+), asked (\d+), resolved (\d+), own (\d+)')
ANSWER_RE = re.compile(r'^\s*- A \(Ricky\b')
USAGE_GOAL = 12           # sweeps' percent of the weekly limit a day (Ricky, 2026-12-12: 85% a week)


def answers_between(git_root, repo, t0, t1):
    """New answer lines from Ricky (`- A (Ricky...`) put in BACKLOG.md on `main` between unix times t0 and t1, from
    each commit's diff, so an answer the night's sweep already removed still counts. An answer only reworded in a
    commit (removed and added under the same date) is not counted again."""
    path = os.path.join(git_root, repo + '.git')
    p = subprocess.run(['git', '-C', path, 'log', 'main', '--first-parent', '-p', '--format=@%H', '--since=@%d' % t0,
                        '--until=@%d' % t1, '--', 'BACKLOG.md'], capture_output=True, text=True)
    if p.returncode:
        return None
    total = 0
    for chunk in p.stdout.split('\n@')[0:]:
        added = [l[1:].strip() for l in chunk.split('\n') if l.startswith('+') and not l.startswith('+++') and ANSWER_RE.match(l[1:])]
        gone = [l[1:].strip() for l in chunk.split('\n') if l.startswith('-') and not l.startswith('---') and ANSWER_RE.match(l[1:])]
        stamps = [g.split(')', 1)[0] for g in gone]
        for a in added:
            st = a.split(')', 1)[0]
            if st in stamps:
                stamps.remove(st)
            else:
                total += 1
    return total


def night_counts(logs):
    """{(night, repo): [built, added, asked, resolved, own]} summed over the night's sweeps' `Counts:` lines
    (SWEEPS.md, Time and efficiency); a night or repo whose sweeps wrote none is left out."""
    out = {}
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return out
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group('ext') != 'md':
            continue
        text = read_text(os.path.join(logs, n))
        h = HEAD_RE.search(text[:4096])
        found = COUNTS_RE.findall(text)
        if not h or not found:
            continue
        k = (night_of(m), h.group(2))
        out[k] = [a + int(b) for a, b in zip(out.get(k, [0] * 5), found[-1])]
    return out


def progress_rows(logs, git_root, repos=None, after=''):
    """{(night, repo): row} for every finished night. Completed: entries newly parked under "## Built on ..."
    (an item or an answered question built) or the open items at the run's start that are gone at its end, whichever
    is more (a parked entry is rewritten, so it can't be matched to the item it was; the larger count covers both). Answered: Ricky's answers since the previous night's
    run ended (the first night: since its own start). An item whose text is now in a question was moved, not
    completed. Built to Own: the sweeps' Counts lines ("-" if none). `after`: only later nights."""
    out = {}
    nights = suite_nights(logs)
    counts = night_counts(logs)
    every = sorted(set(r for v in nights.values() for r in v[2])) if repos is None else repos
    prev_end = None
    for night in sorted(nights):
        start, end, _, done = nights[night]
        if not done:
            break
        if night <= after:
            prev_end = end
            continue
        for repo in every:
            if not os.path.isdir(os.path.join(git_root, repo + '.git')):
                continue
            t0, t1 = backlog_at(git_root, repo, int(start) - 1), backlog_at(git_root, repo, int(end))
            q0, i0 = backlog_entries(t0)
            q1, i1 = backlog_entries(t1)
            parked = built_entries(t1) - built_entries(t0)
            ans = answers_between(git_root, repo, int(prev_end if prev_end else start), int(end))
            c = counts.get((night, repo))
            asked = [plain(q) for q in q1]
            gone = [i for i in i0 - i1 - parked if not any(plain(i)[:40] in q for q in asked)]
            out[(night, repo)] = [night, repo, str(max(len(gone), len(parked))), fmt(ans)] + ([str(x) for x in c] if c else ['-'] * 5)
        prev_end = end
    return out


def plain(key):
    """An entry's text without its `(XYYMMDD)` and `<tag>:` prefixes, lowercased: an item moved into the questions
    is rewritten as `(C...) backlog: <the item>; Q: ...`, so its text is found in the question's."""
    k = re.sub(r'^\([A-Z]\d{6}\)\s*', '', key)
    return re.sub(r'^[a-z0-9-]+:\s*', '', k).lower()


def contributions_of(r):
    vals = [num(x) for x in r[4:9]]
    return sum(vals) if all(v is not None for v in vals) else None


def progress_summary(rows):
    """The readout: per repo, then All (night totals): completed, answered, contributions and own, each its average
    per night and last night's."""
    def line(name, items):
        items = sorted(items, key=lambda r: r[0])
        cells = [name, str(len(items))]
        for get in (lambda r: num(r[2]), lambda r: num(r[3]), contributions_of, lambda r: num(r[8])):
            vals = [get(r) for r in items]
            cells += [avg_trend(vals, 1) if any(v is not None for v in vals) else '-', fmt(vals[-1]) if vals else '-']
        return cells
    out = [line(repo, [r for r in rows if r[1] == repo]) for repo in sorted(set(r[1] for r in rows))]
    out.append(line('All (night totals)', night_sums(rows)))
    return out


def night_sums(rows):
    """Progress rows summed per night (a column is '-' when any repo's is)."""
    per = []
    for n in sorted(set(r[0] for r in rows)):
        items = [r for r in rows if r[0] == n]
        cells = [n, 'All']
        for c in range(2, len(PR_COLUMNS)):
            vals = [num(r[c]) for r in items]
            cells.append('-' if any(v is None for v in vals) else str(int(sum(vals))))
        per.append(cells)
    return per


def heading(values, targets, tol):
    """'on' (within tol of the target), 'toward' (closer than before), 'away', or 'new' (one night, off target);
    None with no values. Before = the mean distance over the nights before the last k, now = over the last k."""
    pts = [(v, t) for v, t in zip(values, targets) if v is not None and t is not None]
    if not pts:
        return None
    v, t = pts[-1]
    if abs(v - t) <= tol(t):
        return 'on'
    if len(pts) < 2:
        return 'new'
    k = min(3, len(pts) // 2)
    d = [abs(a - b) for a, b in pts]
    return 'toward' if sum(d[-k:]) / k < sum(d[-2 * k:-k]) / k else 'away'


def health(bl_rows, pr_rows, us_rows):
    """The efficiency health HUD (Ricky, 2026-12-12): [{key, name, status, now, target, text, dial}].
    status: on, toward, away, new, up, flat, down or none. dial: which way to turn the sweeps (output: more tasks
    and questions per sweep; efficiency: spend less per item)."""
    out = []
    # 1. usage toward 12% a day: the days that are over (the weekly limit is what it guards)
    per = [p for p in usage_summary(us_rows)[:-1] if not p[0].endswith(SO_FAR)]
    use = [num(p[2]) for p in per]
    st = heading(use, [USAGE_GOAL] * len(use), lambda t: 2)
    now = next((u for u in reversed(use) if u is not None), None)
    out.append({'key': 'usage', 'name': 'Usage toward %d%% a day' % USAGE_GOAL, 'status': st or 'none', 'now': now, 'target': USAGE_GOAL,
                'text': 'No usage readings yet.' if now is None else 'The last day, the sweeps used %s%% of the week (goal %d%%).' % (fmt(now), USAGE_GOAL),
                'dial': None if now is None or st == 'on' else ('output' if now < USAGE_GOAL else 'efficiency')})
    # 2. open items toward the items completed a night
    nights = sorted(set(r[0] for r in bl_rows))
    items = [sum(num(r[3]) or 0 for r in bl_rows if r[0] == n) for n in nights]
    qs = [sum(num(r[2]) or 0 for r in bl_rows if r[0] == n) for n in nights]
    done = {p[0]: num(p[2]) for p in night_sums(pr_rows)}
    goal, seen = [], []
    for n in nights:
        if done.get(n) is not None:
            seen.append(done[n])
        goal.append(sum(seen) / len(seen) if seen else None)
    st = heading(items, goal, lambda t: max(2, 0.15 * t))
    g = goal[-1] if goal else None
    out.append({'key': 'items', 'name': 'Open items toward a night\'s work', 'status': st or 'none', 'now': items[-1] if items else None, 'target': g,
                'text': 'No backlog counts yet.' if g is None else '%s open items; the sweeps complete about %s a night.' % (fmt(items[-1]), fmt(g, 1)),
                'dial': None if g is None or st == 'on' else ('output' if items[-1] > g else 'efficiency')})
    # 3. open questions toward open items
    st = heading(qs, items, lambda t: max(2, 0.15 * t))
    out.append({'key': 'questions', 'name': 'Open questions toward open items', 'status': st or 'none', 'now': qs[-1] if qs else None,
                'target': items[-1] if items else None,
                'text': 'No backlog counts yet.' if not qs else '%s open questions against %s open items.' % (fmt(qs[-1]), fmt(items[-1])),
                'dial': None if not qs or st == 'on' else ('output' if qs[-1] < items[-1] else 'efficiency')})
    # 4. contributions trending up
    con = [contributions_of(p) for p in night_sums(pr_rows)]
    con = [c for c in con if c is not None]
    if len(con) >= 2:
        k = min(3, len(con) // 2)
        d = sum(con[-k:]) / k - sum(con[-2 * k:-k]) / k
        st = 'up' if d > 0 else 'down' if d < 0 else 'flat'
    else:
        st = 'new' if con else 'none'
    out.append({'key': 'contributions', 'name': 'Contributions trending up', 'status': st, 'now': con[-1] if con else None, 'target': None,
                'text': 'No Counts lines yet (the sweeps write them from 2026-12-13).' if not con else '%s contributions last night%s.' % (
                    fmt(con[-1]), '' if len(con) < 2 else ', %s before' % fmt(con[-2])),
                'dial': 'output' if st in ('down', 'flat') else None})
    return out


# ---------- usage (weekly limit) ----------

US_HEADING = '### Usage by nights'
US_COLUMNS = ['Night', 'Sweep', 'Start %', 'End %', 'Sweep %', 'Other use before %']
US_SUMMARY = ['Day', 'Sweeps', 'Sweeps %', 'Other use %', 'Week at end %']
US_CYCLES = ['Cycle', 'Last run', 'Sweeps', 'Hours', 'Sweeps %', 'Other use %', 'Week at end %']
DOCS_SWEEP = 'tavern-manager docs'   # once a day, not once a cycle
SO_FAR = ' (so far)'
RESET_GAP = 3600          # a seven-day resetsAt this much later is a new week, not a drift
SMALL_RUN = 2             # a sweep whose weekly rise is under this many percent is measured on the five-hour window
FIVE_HOUR_PER_WEEK = 12   # five-hour percent / this = weekly percent (Ricky, 2026-12-13; change it if the two drift apart)


# ---------- usage credits (Ricky, 2026-12-16) ----------
# Once a plan limit is used up, sessions spend usage credits and the weekly percent stops moving, so credit use is
# counted in dollars: each session's own total_cost_usd estimate (not the bill). Sweep logs only.
UNKNOWN_USD = 1.0     # a run on credits that ended without a cost (cut off): about an average run
GUARD_USD = 0.1       # a run the nightly script stopped as it started
WEEK = 7 * 86400


def limit_events(path):
    """(each rate_limit_event's info, the session's total_cost_usd or None, stopped by the nightly's guard)."""
    infos, cost, stopped = [], None, False
    try:
        f = open(path, errors='replace')
    except OSError:
        return infos, cost, stopped
    with f:
        for line in f:
            if 'rate_limit_event' not in line and 'total_cost_usd' not in line and 'credit_stop' not in line:
                continue
            try:
                o = json.loads(line)
                if o.get('type') == 'rate_limit_event':
                    infos.append(dict(o['rate_limit_info']))
                elif o.get('type') == 'result' and o.get('total_cost_usd') is not None:
                    cost = float(o['total_cost_usd'])
                elif o.get('type') == 'credit_stop':
                    stopped = True
            except (ValueError, KeyError, TypeError, AttributeError):
                continue
    return infos, cost, stopped


def session_credits(events):
    infos, cost, stopped = events
    if not any(i.get('isUsingOverage') for i in infos):
        return None
    usd = cost if cost is not None else GUARD_USD if stopped else UNKNOWN_USD
    return {'usd': usd, 'known': cost is not None, 'whole': bool(infos[0].get('isUsingOverage'))}


def run_credits(path):
    """None if the session used no usage credits, else {usd, known, whole (on credits from its start)}."""
    return session_credits(limit_events(path))


def credit_text(c):
    t = 'about $%.2f' % c['usd']
    if not c['known']:
        t += ' (no cost reported; an assumed figure)'
    elif not c['whole']:
        t += ' at most (switched to credits partway)'
    return t


def credits(logs, now=None, skip=None):
    """The sweeps' credit use: {on (the latest session was on credits and that limit has not reset), until,
    week_reset, week_usd, today_usd, runs}. Times are epoch seconds; `skip` is a log left out of the sums."""
    now = time.time() if now is None else now
    found = []
    try:
        names = os.listdir(logs)
    except OSError:
        names = []
    for n in names:
        if not n.endswith('.log'):
            continue
        path = os.path.join(logs, n)
        try:
            at = os.path.getmtime(path)
        except OSError:
            continue
        if at >= now - WEEK - 86400:
            found.append((at, path, limit_events(path)))
    found.sort(key=lambda x: x[:2])
    last, reset = None, None
    for _, _, (infos, _, _) in found:
        for i in infos:
            last = i
            try:
                reset = int(i['unifiedWindows']['seven_day']['resetsAt'])
            except (KeyError, TypeError, ValueError):
                pass
    while reset is not None and reset <= now:
        reset += WEEK
    start = now - WEEK if reset is None else reset - WEEK
    midnight = datetime.datetime.fromtimestamp(now, ZoneInfo('America/Chicago')).replace(hour=0, minute=0, second=0, microsecond=0).timestamp()
    week_usd, today_usd, runs = 0.0, 0.0, 0
    for at, path, events in found:
        c = session_credits(events)
        if not c or path == skip:
            continue
        if at >= start:
            week_usd += c['usd']
            runs += 1
        if at >= midnight:
            today_usd += c['usd']
    until = (last or {}).get('resetsAt')
    on = bool(last and last.get('isUsingOverage') and isinstance(until, (int, float)) and now < until)
    return {'on': on, 'until': int(until) if on else None, 'week_reset': reset,
            'week_usd': round(week_usd, 2), 'today_usd': round(today_usd, 2), 'runs': runs}


def week_readings(path, window='seven_day'):
    """[(percent, resetsAt)] in session order: the seven-day (or five-hour) window of each rate_limit_event in a whole session."""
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
                w = json.loads(line)['rate_limit_info']['unifiedWindows'][window]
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


def own_use(week, five):
    """A sweep's share of the weekly limit: its weekly rise; under SMALL_RUN (whole percents hide it), its five-hour
    rise / FIVE_HOUR_PER_WEEK, rounded up to a tenth."""
    up = rise(week)
    if up >= SMALL_RUN or not five:
        return str(up)
    return pct1(math.ceil(rise(five) * 10 / FIVE_HOUR_PER_WEEK - 1e-9) / 10)


def pct1(v):
    """A usage percent: whole if it is, else one decimal; '-' for none."""
    if v is None:
        return '-'
    return str(int(round(v))) if abs(v - round(v)) < 1e-9 else '%.1f' % v


def usage_rows(logs):
    """{(night, sweep): row} for every finished sweep, in start order (dict order), each chained to the sweep before it."""
    found = []
    try:
        names = sorted(os.listdir(logs))
    except OSError:
        return {}
    for n in names:
        m = LOG_RE.match(n)
        if not m or m.group('ext') != 'md':
            continue
        h = HEAD_RE.search(read_text(os.path.join(logs, n))[:4096])
        if not h:
            continue
        repo, rest = h.group(2), m.group('rest')
        tag = rest[len(repo) + 1:] if rest.startswith(repo + '-') else rest
        day = datetime.datetime.strptime(h.group(3), '%Y-%m-%d')
        start = day.replace(hour=int(h.group(4)), minute=int(h.group(5)), tzinfo=TZ)
        found.append((start.timestamp(), run_of(m), '%s %s' % (repo, tag), os.path.join(logs, n[:-3] + '.log')))
    rows, last = {}, None
    for _, night, sweep, log in sorted(found):
        r = week_readings(log)
        if not r:
            rows[(night, sweep)] = [night, sweep, '-', '-', '-', '-']
            continue
        before = str(rise([last, r[0]])) if last else '-'
        rows[(night, sweep)] = [night, sweep, str(r[0][0]), str(r[-1][0]), own_use(r, week_readings(log, 'five_hour')), before]
        last = r[-1]
    return rows


def usage_summary(rows):
    """One row per day (sweeps' total, other use before and between them, the week at its end), then averages over
    the days that are over (today is marked "(so far)")."""
    out, per = [], []
    for n in sorted(set(day_of(r[0]) for r in rows)):
        items = [r for r in rows if day_of(r[0]) == n]
        def total(c):
            vals = [num(r[c]) for r in items if num(r[c]) is not None]
            return sum(vals) if vals else None
        ends = [num(r[3]) for r in items if num(r[3]) is not None]
        per.append([n, len(items), total(4), total(5), ends[-1] if ends else None])
    for p in per:
        out.append([p[0] + (SO_FAR if p[0] == today() else ''), str(p[1])] + [pct1(v) for v in p[2:]])
    per = [p for p in per if p[0] != today()]
    out.append(['Average (trend)', str(len(per))] + [avg_trend([p[c] for p in per]) for c in range(2, len(US_SUMMARY))])
    return out


def label_time(label):
    try:
        return datetime.datetime.strptime(label, '%Y-%m-%d %H:%M')
    except ValueError:
        return None


def usage_cycles(rows):
    """One row per cycle, then averages over the finished ones. Rows in table (start) order. Under the sweep cycle a
    cycle ends when a sweep comes round again; before it, each night's label was one. The docs benchmark joins the
    cycle it ran in for other use and the week's end, never for the sweeps' count or total."""
    groups = []
    for r in rows:
        cyc = label_time(r[0]) is not None
        g = groups[-1] if groups else None
        same = g is not None and g['cyc'] == cyc and (cyc or r[0] == g['rows'][0][0])
        if r[1] == DOCS_SWEEP:
            new = not same
        else:
            new = not same or (cyc and r[1] in g['keys'])
        if new:
            g = {'rows': [], 'keys': set(), 'cyc': cyc}
            groups.append(g)
        g['rows'].append(r)
        if r[1] != DOCS_SWEEP:
            g['keys'].add(r[1])
    groups = [g for g in groups if g['keys']]
    out, done = [], []
    last_cyc = max([i for i, g in enumerate(groups) if g['cyc']], default=None)
    for i, g in enumerate(groups):
        sw = [r for r in g['rows'] if r[1] != DOCS_SWEEP]
        def total(items, c):
            vals = [num(r[c]) for r in items if num(r[c]) is not None]
            return sum(vals) if vals else None
        ends = [num(r[3]) for r in g['rows'] if num(r[3]) is not None]
        t0 = label_time(g['rows'][0][0])
        t1 = label_time(groups[i + 1]['rows'][0][0]) if i + 1 < len(groups) else None
        hours = (t1 - t0).total_seconds() / 3600 if t0 and t1 else None
        going = i == last_cyc
        vals = [hours, total(sw, 4), total(g['rows'], 5), ends[-1] if ends else None]
        out.append([g['rows'][0][0] + (SO_FAR if going else ''), g['rows'][-1][0], str(len(sw)), fmt(hours, 1)] + [pct1(v) for v in vals[1:]])
        if not going:
            done.append([len(sw)] + vals)
    out.append(['Average (trend)', '', str(len(done)), avg_trend([d[1] for d in done], 1)] + [avg_trend([d[c] for d in done]) for c in (2, 3, 4)])
    return out


def table_span(lines, heading):
    """(first, end) line indexes of the first table under `heading`, or None."""
    for i, l in enumerate(lines):
        if l.strip() == heading:
            j = i + 1
            while j < len(lines) and not lines[j].startswith('|') and not lines[j].startswith('#'):
                j += 1
            if j >= len(lines) or not lines[j].startswith('|'):
                return None
            k = j
            while k < len(lines) and lines[k].startswith('|'):
                k += 1
            return j, k
    return None


def update(path, logs, git):
    """Everything of the docs benchmark's table work that needs no judgement, written into `path` in place: appends the
    new Backlog, Usage and Progress rows, then replaces the five trend tables. Run it after the Impact rows of "Stats
    by nights" are appended (the efficiency table reads them). Prints what it changed."""
    lines = read_text(path).split('\n')
    if lines == ['']:
        sys.exit('update: cannot read ' + path)
    def have(heading, ncols):
        return {(r[0], r[1]) for r in table_rows('\n'.join(lines), heading, ncols)}
    def append(heading, ncols, rows):
        got = have(heading, ncols)
        new = [rows[k] for k in sorted(rows) if k not in got] if heading != US_HEADING else [rows[k] for k in rows if k not in got]
        span = table_span(lines, heading)
        if span is None:
            sys.exit('update: no table under ' + heading)
        lines[span[1]:span[1]] = ['| ' + ' | '.join(r) + ' |' for r in new]
        print('%s: %d new rows' % (heading, len(new)))
    def replace(heading, table):
        span = table_span(lines, heading)
        if span is None:
            sys.exit('update: no table under ' + heading)
        lines[span[0]:span[1]] = table.split('\n')
        print('%s: table replaced' % heading)
    append(BL_HEADING, len(BL_COLUMNS), backlog_rows(logs, git))
    append(US_HEADING, len(US_COLUMNS), usage_rows(logs))
    append(PR_HEADING, len(PR_COLUMNS), progress_rows(logs, git))
    def rows(heading, n):
        return table_rows('\n'.join(lines), heading, n)
    replace('## Sweep efficiency', trends(rows(HEADING, len(COLUMNS))))
    replace('## Backlog trends', md_table(BL_SUMMARY, backlog_summary(rows(BL_HEADING, len(BL_COLUMNS)))))
    replace('## Progress trends', md_table(PR_SUMMARY, progress_summary(rows(PR_HEADING, len(PR_COLUMNS)))))
    replace('## Usage trends', md_table(US_SUMMARY, usage_summary(rows(US_HEADING, len(US_COLUMNS)))))
    replace('### Usage by cycles', md_table(US_CYCLES, usage_cycles(rows(US_HEADING, len(US_COLUMNS)))))
    with open(path, 'w') as f:
        f.write('\n'.join(lines))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    ap.add_argument('cmd', choices=['new', 'trends', 'backlog', 'backlog-trends', 'progress', 'progress-trends', 'usage', 'usage-trends', 'usage-cycles', 'update'])
    ap.add_argument('--table', default='DOCS-SCORECARD.md')
    ap.add_argument('--logs', default='/srv/sweeps/logs')
    ap.add_argument('--git', default='/srv/git')
    a = ap.parse_args()
    if a.cmd == 'update':
        return update(a.table, a.logs, a.git)
    text = read_text(a.table)
    if a.cmd == 'usage':
        have = {(r[0], r[1]) for r in table_rows(text, US_HEADING, len(US_COLUMNS))}
        rows = usage_rows(a.logs)
        for k in rows:                      # in start order
            if k not in have:
                print('| ' + ' | '.join(rows[k]) + ' |')
    elif a.cmd == 'progress':
        have = {(r[0], r[1]) for r in table_rows(text, PR_HEADING, len(PR_COLUMNS))}
        rows = progress_rows(a.logs, a.git)
        for k in sorted(rows):
            if k not in have:
                print('| ' + ' | '.join(rows[k]) + ' |')
    elif a.cmd == 'progress-trends':
        print(md_table(PR_SUMMARY, progress_summary(table_rows(text, PR_HEADING, len(PR_COLUMNS)))))
    elif a.cmd == 'usage-trends':
        print(md_table(US_SUMMARY, usage_summary(table_rows(text, US_HEADING, len(US_COLUMNS)))))
    elif a.cmd == 'usage-cycles':
        print(md_table(US_CYCLES, usage_cycles(table_rows(text, US_HEADING, len(US_COLUMNS)))))
    elif a.cmd in ('new', 'backlog'):
        have_rows = table_rows(text, HEADING, len(COLUMNS)) if a.cmd == 'new' else table_rows(text, BL_HEADING, len(BL_COLUMNS))
        have = {(r[0], r[1]) for r in have_rows}
        said = {}
        rows = collect(a.logs, a.git, said) if a.cmd == 'new' else backlog_rows(a.logs, a.git)
        new = [k for k in sorted(rows) if k not in have]
        for k in new:
            print('| ' + ' | '.join(rows[k]) + ' |')
        if any(said.get(k) for k in new):   # for judging Impact; not rows of the table
            print('\nHISTORY.md lines of these rows (not part of the table):')
            for k in new:
                for line in said.get(k, []):
                    print('%s, %s: %s' % (k[0], k[1], line))
    elif a.cmd == 'trends':
        print(trends(table_rows(text, HEADING, len(COLUMNS))))
    else:
        print(md_table(BL_SUMMARY, backlog_summary(table_rows(text, BL_HEADING, len(BL_COLUMNS)))))


if __name__ == '__main__':
    sys.exit(main())
