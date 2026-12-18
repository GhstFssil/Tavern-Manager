#!/usr/bin/env python3
"""Tavern backlog service (Task: Tavern server, C1).

Lets the landing's dev-only backlog page read and save each repo's BACKLOG.md
on `main`. Plain Python 3 standard library; runs as Ricky beside the bare repos
and listens on localhost only (Caddy sends /api/backlog/* here).

  GET  /api/backlog/repos          -> {"repos": ["bsh-companion", ...]}
  GET  /api/backlog/<repo>         -> {"repo", "commit", "text"}
  PUT  /api/backlog/<repo>         body {"base", "text", "summary"}
       -> 200 {"commit"}            saved: one commit (BACKLOG.md + its HISTORY.md line)
       -> 409 {"commit", "text"}    main moved since `base`: nothing saved, here is the latest
  GET  /api/backlog/dials/<repo>   -> {"repo", "commit", "dials": [{"name", "value", "what"}]}  SWEEP-DIALS.md on main
  PUT  /api/backlog/dials/<repo>   body {"base", "values": {name: whole number, or "any" for edits:*}}
                                   -> 200 {"commit"} one commit (SWEEP-DIALS.md + its HISTORY.md line); 409 as above
  GET  /api/backlog/docs/<repo>    -> {"repo", "branches": [{"name", "commit", "files": [{"path", "size"}]}]}
                                    every .md file on main, next and each Nightly-* branch (read-only)
  GET  /api/backlog/docs/<repo>/file?branch=<b>&path=<p>
       -> {"repo", "branch", "commit", "path", "text"}  one of those files
  GET  /api/backlog/sql            -> {"files": [{"repo", "file", "tag", "date", "size", "previous", "changed"}]}
                                    the SQL file of each repo's newest release in RELEASES_ROOT (read-only);
                                    previous = the release before that has one, changed = differs from it
  GET  /api/backlog/sql/<repo>     -> {"repo", "file", "tag", "text"}  that file
  GET  /api/backlog/logs           -> {"logs": [{"name", "date", "repo", "sweep", "started", "ended", "status", "ok", "size"}]}
                                    the nightly sweep summaries (<date>-<repo>-<tag>.md in SWEEP_LOGS), newest first
  GET  /api/backlog/logs/file?name=<name>  -> {"name", "text"}  one of them (never the .log whole sessions)
  GET  /api/backlog/logs/running   -> {"running": null | {"name", "repo", "tag", "sweep", "started", "last", "minutes",
                                    "idle", "tools", "message", "steps": [{"at", "what"}], "todos": [{"text", "status"}]}}
                                    the sweep going now, if any (the run lock is held), read from its live .log:
                                    its latest message, last steps (each tool call's own description, never commands
                                    or thinking) and task list; {"running": {"name": null, ...}} between two sweeps
  GET  /api/backlog/sweeps         -> {"running", "sweeps": [{"key", "repo", "tag", "name", "file", "running", "last",
                                    "message", "runs", "avg_minutes", "branch"}], "cycle": {"next", "interval", "last",
                                    "done", "docs"} or null, "credits": {"on", "until", "week_reset", "week_usd", "today_usd", "runs", "cap"},
                                    "pause": {"at", "until"} or null}
  PUT  /api/backlog/pause          body {"paused": bool} -> {"pause"}: pause or resume the sweep cycle  the sweeps manager (read-only): the sweep cycle's state; each
                                    sweep in SWEEP_SCRIPT's table, its last run and message, its recent run minutes,
                                    and what its Nightly-<tag> branch holds over next (commits, unmerged reports)
  GET  /api/backlog/trends         -> {"commit", "docs": {"columns", "rows"}, "sweeps": {"columns", "rows", "summary", "nights"},
                                    "backlog": {"columns", "rows", "summary"}, "progress": {"columns", "rows", "summary"},
                                    "usage": {"columns", "rows", "goal", "cycles": {"columns", "rows"}}, "health": [{"key", "name", "status", "now",
                                    "target", "text", "dial"}]}  everything the nightly run scores and tracks, from
                                    DOCS-SCORECARD.md on SCORECARD_REPO's main: the docs scores, the sweep stats (each
                                    row with its stat score; summary and night totals), the backlog counts, the work done
                                    per night (readout), usage per day and per cycle and the health HUD, summed up by SWEEP_STATS
                                    (tools/sweep-stats.py, installed beside this file). A finished day the scorecard
                                    doesn't have yet gets its backlog counts and progress from SWEEP_LOGS and git
  POST /api/backlog/publish/<repo>?dry=1  body {}  -> {"repo", "state", "branches": [{"name", "commits", "release"}],
                                    "version": {"from", "to", "kind"}, "backlog", "sql", "changelog", "nothing",
                                    "commit", "sweep_running"}  the Publish button's preview: next and every Nightly-*
                                    merged into main and bumped in a throwaway clone (publish.py, beside this file);
                                    nothing pushed. 409 {"error", "conflict": {"merge", "files"}} on a merge conflict
  POST /api/backlog/publish/<repo>  body {"state", "changelog"?}  -> the same plus "pushed": true: does it for real
                                    and pushes main and next together (--atomic); 409 {"state"} if any branch moved
                                    since the preview's state; 409 while another publish of that repo runs

Every request needs `Authorization: Bearer <Tavern sign-in token>` from a dev
account (checked with Supabase: /auth/v1/user, then rpc is_dev with the same
token). The commit is built with git plumbing (no worktree) and then pushed
into the repo itself, so the usual post-receive hook deploys and forwards it.

Settings (environment): GIT_ROOT (default /srv/git), SUPABASE_URL, SUPABASE_KEY
(the publishable key from the landing's config.js), HOST (127.0.0.1), PORT (8090),
TZ_NAME (America/Chicago, for HISTORY.md times), RELEASES_ROOT (/srv/releases),
SWEEP_LOGS (/srv/sweeps/logs), SWEEP_LOCK (/srv/sweeps/.lock, the nightly run's lock; only looked up in
/proc/locks, never taken), SWEEP_SCRIPT (/srv/sweeps/nightly, read for its table of sweeps), SWEEP_CYCLE (/srv/sweeps/cycle-state.json), SWEEP_CYCLE_SCRIPT
(/srv/sweeps/cycle, loaded for its slot rules, never run as the cycle), SCORECARD_REPO
(tavern-manager), SWEEP_STATS (sweep-stats.py beside this file).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import types
import urllib.parse
import urllib.error
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import publish  # noqa: E402  (publish.py, installed beside this file)

GIT_ROOT = os.environ.get('GIT_ROOT', '/srv/git')
SUPABASE_URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')
HOST = os.environ.get('HOST', '127.0.0.1')
PORT = int(os.environ.get('PORT', '8090'))
RELEASES_ROOT = os.environ.get('RELEASES_ROOT', '/srv/releases')
SQL_FILES = {'bsh-companion': 'campaigns.sql', 'lifebrained': 'supabase-setup.sql', 'portent-companion': 'portent.sql'}   # repo -> its release's SQL file
SWEEP_LOGS = os.environ.get('SWEEP_LOGS', '/srv/sweeps/logs')
SWEEP_LOCK = os.environ.get('SWEEP_LOCK', '/srv/sweeps/.lock')
SWEEP_SCRIPT = os.environ.get('SWEEP_SCRIPT', '/srv/sweeps/nightly')
SWEEP_CYCLE = os.environ.get('SWEEP_CYCLE', '/srv/sweeps/cycle-state.json')
SWEEP_CYCLE_SCRIPT = os.environ.get('SWEEP_CYCLE_SCRIPT', '/srv/sweeps/cycle')
SWEEP_PAUSE = os.environ.get('SWEEP_PAUSE', '/srv/sweeps/paused')   # present: the cycle starts no sweep
SCORECARD_REPO = os.environ.get('SCORECARD_REPO', 'tavern-manager')
SWEEP_STATS = os.environ.get('SWEEP_STATS', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sweep-stats.py'))
TZ = ZoneInfo(os.environ.get('TZ_NAME', 'America/Chicago'))

PREFIX = '/api/backlog'
MAX_BODY = 1024 * 1024          # a request body, bytes
MAX_TEXT = 512 * 1024           # BACKLOG.md, bytes
MAX_SUMMARY = 200               # characters
AUTH_CACHE_SECONDS = 60
REPO_RE = re.compile(r'^[a-z0-9][a-z0-9-]*$')
SHA_RE = re.compile(r'^[0-9a-f]{40}$')
BRANCH_RE = re.compile(r'^(main|next|Nightly-[A-Za-z0-9._-]+)$')   # the branches the docs reader shows
MAX_DOC = 4 * 1024 * 1024       # one doc the reader sends, bytes
LOG_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})-([a-z0-9][a-z0-9-]*)\.md$')   # a sweep summary's file name
LOG_HEAD_RE = re.compile(r'^Sweep: (.+) \(([a-z0-9-]+)\)\. Started (\S+ \S+), ended ([^,]+), (.+?)\. Whole session', re.M)
MAX_LOGS = 300                  # newest summaries listed
RUN_PREFIX_RE = re.compile(r'^(?:run[2-9]|[0-2]\d[0-5]\d)-')
SESSION_RE = re.compile(r'^(\d{4}-\d{2}-\d{2})-([a-z0-9][a-z0-9-]*)\.log$')   # a sweep's whole session
SWEEP_ROW_RE = re.compile(r"^(?:SWEEPS=')?([a-z0-9-]+)\|([a-z0-9-]+)\|([a-z0-9-]+)\|(SWEEP-[A-Z0-9-]+\.md)\|([^|]+)\|", re.M)
MAX_SESSION = 64 * 1024 * 1024  # a live .log read for the running view, bytes
LIVE_STEPS = 8                  # last steps shown for the running sweep
MAX_MESSAGE = 4000              # characters of a message sent
RECENT_RUNS = 7                 # runs averaged per sweep
MAX_BRANCH_COMMITS = 15
PUBLISH_TMP = os.environ.get('PUBLISH_TMP') or None   # where the throwaway clones go (default: the system temp)
_publish_locks = {}
TAG_RE = re.compile(r'^v\d+(\.\d+)*$')

_auth_cache = {}                # token -> (expires, user or None)
_auth_lock = threading.Lock()
_repo_locks = {}
_repo_locks_lock = threading.Lock()


class Refusal(Exception):
    def __init__(self, status, message, extra=None):
        super().__init__(message)
        self.status, self.message, self.extra = status, message, extra or {}


# ---------- git ----------

def repos():
    try:
        names = sorted(n[:-4] for n in os.listdir(GIT_ROOT) if n.endswith('.git'))
    except OSError:
        return []
    return [n for n in names if REPO_RE.match(n) and os.path.isdir(repo_path(n))]


def repo_path(name):
    return os.path.join(GIT_ROOT, name + '.git')


def git(name, *args, data=None, env=None):
    full_env = dict(os.environ)
    for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
        full_env.pop(k, None)
    full_env.update(env or {})
    p = subprocess.run(['git', '-C', repo_path(name)] + list(args), input=data,
                       capture_output=True, env=full_env, timeout=120)
    if p.returncode != 0:
        raise RuntimeError('git %s: %s' % (args[0], p.stderr.decode('utf-8', 'replace').strip()))
    return p.stdout


def main_commit(name):
    return git(name, 'rev-parse', '--verify', 'refs/heads/main^{commit}').decode().strip()


def read_file(name, commit, path):
    try:
        return git(name, 'show', '%s:%s' % (commit, path)).decode('utf-8')
    except RuntimeError:
        return None


def doc_branches(name):
    """main, next, then each Nightly-* branch, each with its .md files (path, size)."""
    out = []
    refs = git(name, 'for-each-ref', '--format=%(refname:short) %(objectname)', 'refs/heads/').decode().split('\n')
    pairs = [l.split(' ') for l in refs if l.strip()]
    order = {'main': 0, 'next': 1}
    pairs = sorted((p for p in pairs if len(p) == 2 and BRANCH_RE.match(p[0])),
                   key=lambda p: (order.get(p[0], 2), p[0]))
    for branch, commit in pairs:
        files = []
        for line in git(name, 'ls-tree', '-r', '-l', '-z', commit).decode('utf-8', 'replace').split('\0'):
            if '\t' not in line:
                continue
            meta, path = line.split('\t', 1)
            meta = meta.split()
            if len(meta) == 4 and meta[1] == 'blob' and path.lower().endswith('.md'):
                files.append({'path': path, 'size': int(meta[3]) if meta[3].isdigit() else 0})
        files.sort(key=lambda f: (f['path'].count('/'), f['path'].lower()))
        out.append({'name': branch, 'commit': commit, 'files': files})
    return out


def doc_file(name, branch, path):
    if not isinstance(branch, str) or not BRANCH_RE.match(branch):
        raise Refusal(400, 'No such branch.')
    if not isinstance(path, str) or not path.lower().endswith('.md') or path.startswith('/') or '..' in path.split('/'):
        raise Refusal(400, 'Only .md files can be read here.')
    try:
        commit = git(name, 'rev-parse', '--verify', 'refs/heads/%s^{commit}' % branch).decode().strip()
    except RuntimeError:
        raise Refusal(404, 'No such branch.')
    try:
        kind = git(name, 'cat-file', '-t', '%s:%s' % (commit, path)).decode().strip()
        size = int(git(name, 'cat-file', '-s', '%s:%s' % (commit, path)).decode().strip())
    except (RuntimeError, ValueError):
        raise Refusal(404, 'No such file on that branch.')
    if kind != 'blob':
        raise Refusal(404, 'No such file on that branch.')
    if size > MAX_DOC:
        raise Refusal(413, 'That file is too large to show here.')
    text = git(name, 'show', '%s:%s' % (commit, path)).decode('utf-8', 'replace')
    return {'repo': name, 'branch': branch, 'commit': commit, 'path': path, 'text': text}


# ---------- release SQL files ----------

def sql_releases(name):
    """(tag, path) of each release of `name` that has its SQL file, newest first."""
    d = os.path.join(RELEASES_ROOT, name)
    try:
        tags = [t for t in os.listdir(d) if TAG_RE.match(t)]
    except OSError:
        return []
    tags.sort(key=lambda t: [int(x) for x in t[1:].split('.')], reverse=True)
    out = []
    for t in tags:
        f = os.path.join(d, t, SQL_FILES[name])
        if os.path.isfile(f) and not os.path.islink(f):
            out.append((t, f))
    return out


def read_bytes(path):
    with open(path, 'rb') as f:
        return f.read()


def sql_list():
    files = []
    for name in sorted(SQL_FILES):
        rel = sql_releases(name)
        if not rel:
            continue
        tag, path = rel[0]
        date = None
        try:
            with open(os.path.join(os.path.dirname(path), 'release.json')) as f:
                date = json.load(f).get('date')
        except (OSError, ValueError, AttributeError):
            pass
        prev = rel[1] if len(rel) > 1 else None
        files.append({'repo': name, 'file': SQL_FILES[name], 'tag': tag, 'date': date,
                      'size': os.path.getsize(path), 'previous': prev[0] if prev else None,
                      'changed': (read_bytes(path) != read_bytes(prev[1])) if prev else None})
    return files


def sql_file(name):
    if name not in SQL_FILES:
        raise Refusal(404, 'This repo has no SQL file.')
    rel = sql_releases(name)
    if not rel:
        raise Refusal(404, 'No release of this repo has its SQL file yet.')
    tag, path = rel[0]
    if os.path.getsize(path) > MAX_DOC:
        raise Refusal(413, 'That file is too large to send here.')
    return {'repo': name, 'file': SQL_FILES[name], 'tag': tag, 'text': read_bytes(path).decode('utf-8', 'replace')}


# ---------- sweep logs ----------

def log_path(name):
    if not isinstance(name, str) or not LOG_RE.match(name):
        raise Refusal(400, 'No such sweep log.')
    path = os.path.join(SWEEP_LOGS, name)
    if not os.path.isfile(path) or os.path.islink(path):
        raise Refusal(404, 'No such sweep log.')
    return path


def sweep_logs():
    """Each summary's date, repo, sweep, times and how it ended (from its "Sweep:" line), newest first."""
    try:
        names = [n for n in os.listdir(SWEEP_LOGS) if LOG_RE.match(n)]
    except OSError:
        return []
    names.sort(reverse=True)
    out = []
    for n in names[:MAX_LOGS]:
        path = os.path.join(SWEEP_LOGS, n)
        if not os.path.isfile(path) or os.path.islink(path):
            continue
        with open(path, 'rb') as f:
            head = f.read(2048).decode('utf-8', 'replace')
        m = LOG_HEAD_RE.search(head)
        e = {'name': n, 'date': LOG_RE.match(n).group(1), 'repo': None, 'sweep': LOG_RE.match(n).group(2),
             'started': None, 'ended': None, 'status': None, 'ok': None, 'size': os.path.getsize(path)}
        if m:
            e.update(sweep=m.group(1), repo=m.group(2), started=m.group(3), ended=m.group(4).strip(),
                     status=m.group(5), ok=m.group(5) == 'finished')
        out.append(e)
    out.sort(key=lambda e: (e['date'], e['started'] or '', e['name']), reverse=True)
    return out


def sweep_log(name):
    path = log_path(name)
    if os.path.getsize(path) > MAX_DOC:
        raise Refusal(413, 'That log is too large to show here.')
    return {'name': name, 'text': read_bytes(path).decode('utf-8', 'replace')}


# ---------- the running sweep, the sweeps manager ----------

def sweep_lock_held():
    """True if some process holds the nightly run's lock. Looked up in /proc/locks (by inode), never taken:
    taking it, even for a moment, could make the night's `flock -n` give up. None if it can't be told."""
    try:
        ino = os.stat(SWEEP_LOCK).st_ino
    except OSError:
        return False
    try:
        with open('/proc/locks') as f:
            lines = f.read().split('\n')
    except OSError:
        return None
    for line in lines:
        parts = line.split()
        if len(parts) > 5 and parts[1] == 'FLOCK' and parts[5].rsplit(':', 1)[-1] == str(ino):
            return True
    return False


def sweep_table():
    """[(key, repo, tag, file, name)] from the nightly script's SWEEPS table, in run order."""
    try:
        with open(SWEEP_SCRIPT, errors='replace') as f:
            text = f.read(256 * 1024)
    except OSError:
        return []
    return [m.groups() for m in SWEEP_ROW_RE.finditer(text)]


def clock(iso):
    """'2026-12-12T15:22:33.388Z' -> '2026-12-12 09:22' (Chicago), or None."""
    try:
        return datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(TZ).strftime('%Y-%m-%d %H:%M')
    except (AttributeError, ValueError):
        return None


def step_text(c):
    """What one tool call did, in words: its own description, a file name or the tool's name, never its command."""
    name, inp = c.get('name') or 'tool', c.get('input') or {}
    if not isinstance(inp, dict):
        inp = {}
    desc = inp.get('description')
    if isinstance(desc, str) and desc.strip():
        return '%s: %s' % (name, desc.strip()[:200])
    path = inp.get('file_path') or inp.get('notebook_path')
    if isinstance(path, str) and path:
        return '%s %s' % (name, re.sub(r'^/srv/sweeps/work/', '', path)[-160:])
    if name == 'TodoWrite':
        return 'Updated its task list'
    return name


def running_log():
    """The newest .log that has no newer .md summary (the one being written now), or None."""
    try:
        names = [n for n in os.listdir(SWEEP_LOGS) if SESSION_RE.match(n)]
    except OSError:
        return None
    best = None
    for n in names:
        p = os.path.join(SWEEP_LOGS, n)
        if os.path.islink(p) or not os.path.isfile(p):
            continue
        t = os.path.getmtime(p)
        md = p[:-4] + '.md'
        if os.path.isfile(md) and os.path.getmtime(md) >= t:
            continue
        if best is None or t > best[1]:
            best = (n, t)
    return best[0] if best else None


def sweep_running():
    held = sweep_lock_held()
    name = running_log()
    if held is False:
        return None
    if held is None:   # can't see the lock: trust a .log written to in the last 10 minutes
        if not name or time.time() - os.path.getmtime(os.path.join(SWEEP_LOGS, name)) > 600:
            return None
    names = {(r, t): n for _, r, t, _, n in sweep_table()}
    out = {'name': None, 'repo': None, 'tag': None, 'sweep': None, 'started': None, 'last': None, 'minutes': None,
           'idle': None, 'tools': 0, 'message': None, 'steps': [], 'todos': []}
    if not name:
        return out   # between two sweeps (the next one's clones)
    path = os.path.join(SWEEP_LOGS, name)
    date, rest = SESSION_RE.match(name).groups()
    rest = RUN_PREFIX_RE.sub('', rest)   # <date>-HHMM-<repo>-<tag> (the cycle) or the old -run2-
    for (r, t), n in names.items():
        if rest == '%s-%s' % (r, t):
            out.update(repo=r, tag=t, sweep=n)
    if not out['sweep']:
        out['sweep'] = rest
    out['name'] = name
    mtime = os.path.getmtime(path)
    out['last'] = datetime.fromtimestamp(mtime, TZ).strftime('%Y-%m-%d %H:%M')
    out['idle'] = int((time.time() - mtime) // 60)
    steps, start = [], None
    size = os.path.getsize(path)
    with open(path, 'rb') as f:
        if size > MAX_SESSION:   # a huge session: the start time is lost, the recent steps aren't
            f.seek(size - MAX_SESSION)
            f.readline()
        for raw in f:
            try:
                o = json.loads(raw)
            except ValueError:
                continue
            if not isinstance(o, dict):
                continue
            if o.get('type') == 'system' and o.get('subtype') == 'init' and start is None:
                start = o.get('written_at')
            if o.get('type') != 'assistant' or o.get('parent_tool_use_id'):
                continue   # subagents' own steps are left out; the call that started them is in
            at = clock(o.get('timestamp'))
            for c in (o.get('message') or {}).get('content') or []:
                if not isinstance(c, dict):
                    continue
                if c.get('type') == 'text' and (c.get('text') or '').strip():
                    out['message'] = c['text'].strip()[:MAX_MESSAGE]
                elif c.get('type') == 'tool_use':
                    out['tools'] += 1
                    steps.append({'at': at, 'what': step_text(c)})
                    todos = (c.get('input') or {}).get('todos') if c.get('name') == 'TodoWrite' else None
                    if isinstance(todos, list):
                        out['todos'] = [{'text': str(t.get('content') or t.get('activeForm') or '')[:200],
                                         'status': str(t.get('status') or '')} for t in todos if isinstance(t, dict)][:30]
    out['steps'] = steps[-LIVE_STEPS:][::-1]   # newest first
    out['started'] = clock(start)
    if start:
        try:
            t0 = datetime.fromisoformat(start.replace('Z', '+00:00')).timestamp()
            out['minutes'] = int((time.time() - t0) // 60)
        except ValueError:
            pass
    return out


def log_message_body(path):
    """A summary's message: everything after its title and Sweep: line."""
    with open(path, 'rb') as f:
        text = f.read(MAX_MESSAGE * 4).decode('utf-8', 'replace')
    lines = text.split('\n')
    i = 0
    while i < len(lines) and (lines[i].startswith('# ') or lines[i].startswith('Sweep: ') or not lines[i].strip()):
        i += 1
    return '\n'.join(lines[i:]).strip()[:MAX_MESSAGE]


def run_minutes(started, ended):
    """A run's minutes: from its "(N min)", else from its start and end clock times (older summaries)."""
    m = re.search(r'\((\d+) min\)', ended or '')
    if m:
        return int(m.group(1))
    a, b = re.search(r'(\d\d):(\d\d)$', started or ''), re.match(r'(\d\d):(\d\d)', ended or '')
    if not a or not b:
        return None
    return (int(b.group(1)) * 60 + int(b.group(2)) - int(a.group(1)) * 60 - int(a.group(2))) % 1440


def branch_over_next(repo, tag):
    """What Nightly-<tag> holds that next (or main, if there's no next) doesn't, or None if it has no such branch."""
    if repo not in repos():
        return None
    br = 'Nightly-' + tag
    def has(b):
        try:
            git(repo, 'rev-parse', '--verify', '-q', 'refs/heads/%s^{commit}' % b)
            return True
        except RuntimeError:
            return False
    if not BRANCH_RE.match(br) or not has(br):
        return None
    base = 'next' if has('next') else 'main'
    rng = '%s..%s' % (base, br)
    count = int(git(repo, 'rev-list', '--count', '--no-merges', rng).decode().strip() or 0)
    log_lines = git(repo, 'log', '--no-merges', '-n', str(MAX_BRANCH_COMMITS), '--format=%h %cs %s', rng).decode('utf-8', 'replace')
    reports = git(repo, 'diff', '--name-only', '--diff-filter=A', '%s...%s' % (base, br), '--', 'sweep-reports/').decode('utf-8', 'replace')
    return {'name': br, 'base': base, 'ahead': count,
            'commits': [l for l in log_lines.split('\n') if l][:MAX_BRANCH_COMMITS],
            'reports': [l for l in reports.split('\n') if l]}


def sweeps_view():
    running = sweep_running()
    logs = sweep_logs()
    out = []
    for key, repo, tag, file, name in sweep_table():
        mine = [e for e in logs if RUN_PREFIX_RE.sub('', e['name'][11:]) == '%s-%s.md' % (repo, tag)]
        last = mine[0] if mine else None
        runs = [{'date': e['date'], 'minutes': run_minutes(e['started'], e['ended']), 'ok': e['ok']} for e in mine[:RECENT_RUNS]]
        mins = [r['minutes'] for r in runs if r['minutes'] is not None]
        message = log_message_body(os.path.join(SWEEP_LOGS, last['name'])) if last else None
        try:
            branch = None if tag == 'docs' else branch_over_next(repo, tag)
        except (RuntimeError, ValueError):
            branch = None
        out.append({'key': key, 'repo': repo, 'tag': tag, 'name': name, 'file': file,
                    'running': bool(running and running['repo'] == repo and running['tag'] == tag),
                    'last': last, 'message': message, 'runs': runs,
                    'avg_minutes': round(sum(mins) / len(mins)) if mins else None, 'branch': branch})
    try:
        day = day_plan(logs, sweep_table())
    except Exception as e:  # the map is an extra: whatever the cycle's script does, the sweeps still show
        log('sweeps: no day plan: %r' % e)
        day = None
    return {'running': running, 'sweeps': out, 'cycle': cycle_state(), 'day': day, 'credits': credits_view(), 'pause': pause_state()}


def pause_state():
    """The pause in force ({at, until}), or None: the cycle's own rule (paused() in its script)."""
    try:
        with open(SWEEP_PAUSE) as f:
            p = json.load(f)
    except FileNotFoundError:
        return None
    except (OSError, ValueError):
        p = None
    if not isinstance(p, dict):
        return {'at': None, 'until': None}
    until = p.get('until')
    if until and datetime.now(TZ).strftime('%Y-%m-%d %H:%M') >= str(until):
        return None
    return {'at': p.get('at'), 'until': until}


def set_pause(paused):
    """Pause (until resumed) or resume the sweep cycle; a sweep already running finishes."""
    if not isinstance(paused, bool):
        raise Refusal(400, 'Say whether to pause.')
    if paused:
        with open(SWEEP_PAUSE + '.tmp', 'w') as f:
            json.dump({'at': datetime.now(TZ).strftime('%Y-%m-%d %H:%M'), 'until': None}, f)
        os.replace(SWEEP_PAUSE + '.tmp', SWEEP_PAUSE)
    else:
        try:
            os.remove(SWEEP_PAUSE)
        except FileNotFoundError:
            pass
    log('sweeps %s' % ('paused' if paused else 'resumed'))
    return {'pause': pause_state()}


def credits_view():
    """The sweeps' usage-credit spend (sweep-stats.py credits) and the `credits` dial (cap), or None."""
    try:
        c = stats_tool().credits(SWEEP_LOGS)
    except Exception as e:  # an extra: the sweeps still show
        log('sweeps: no credit figures: %r' % e)
        return None
    try:
        cap = next((d['value'] for d in dials_view(SCORECARD_REPO)['dials'] if d['name'] == 'credits'), 0)
    except (Refusal, RuntimeError, ValueError):
        cap = 0
    return dict(c, cap=cap)


def cycle_tool():
    """The sweep cycle's own script, loaded for its slot rules (never run as the cycle: its main is not
    called), or None if it isn't there."""
    try:
        with open(SWEEP_CYCLE_SCRIPT) as f:
            code = f.read(256 * 1024)
    except OSError:
        return None
    mod = types.ModuleType('sweep_cycle')
    exec(compile(code, SWEEP_CYCLE_SCRIPT, 'exec'), mod.__dict__)
    return mod


def day_plan(logs, table, now=None):
    """Today, for the Sweeps tab's interval map: {"date", "rows": [{"at", "state", "repo", "name", "why"}]}.
    First the runs that started today (state "ran" or "failed", from their summaries), then the one the cycle is
    running ("running"), then each slot still to come with what the cycle's rules put in it ("planned", or "idle"
    with why). No slots to come without the cycle's state and script."""
    now = now or datetime.now(TZ)
    today = now.strftime('%Y-%m-%d')
    by_key = {key: (repo, name) for key, repo, _, _, name in table}
    by_file = {'%s-%s.md' % (repo, tag): (repo, name) for _, repo, tag, _, name in table}
    rows = []

    def row(at, state, repo=None, name=None, why=None):
        rows.append({'at': at, 'state': state, 'repo': repo, 'name': name, 'why': why})

    for e in logs:
        if e['date'] != today:
            continue
        rest = e['name'][11:]
        repo, name = by_file.get(RUN_PREFIX_RE.sub('', rest), (e['repo'], e['sweep']))
        hhmm = re.match(r'(\d\d)(\d\d)-', rest)
        at = e['started'][-5:] if e['started'] else '%s:%s' % hhmm.groups() if hhmm else ''
        row(at, 'failed' if e['ok'] is False else 'ran', repo, name)
    rows.sort(key=lambda r: r['at'])

    cyc = cycle_tool()
    try:
        with open(SWEEP_CYCLE) as f:
            state = json.load(f)
        iv = int(state['next']['interval'])
    except (OSError, ValueError, KeyError, TypeError):
        cyc = None
    if cyc and by_key and iv >= cyc.MIN_INTERVAL:
        sim = {'done': list(state.get('done') or []), 'docs': state.get('docs') or ''}
        going = state.get('running')
        if isinstance(going, dict) and going.get('key') in by_key:
            key, at = going['key'], str(going.get('at'))
            row(at[-5:], 'running', *by_key[key])
            if key == cyc.DOCS:     # the state gets this only when the run ends
                sim['docs'] = cyc.docs_day(datetime.strptime(at, '%Y-%m-%d %H:%M'), iv)
            else:
                sim['done'].append(key)
        t = cyc.next_slot(now, iv)
        pause = pause_state()
        while t.strftime('%Y-%m-%d') == today:
            if pause and (not pause['until'] or t.strftime('%Y-%m-%d %H:%M') < pause['until']):
                row(t.strftime('%H:%M'), 'idle', why='paused')
                t = cyc.next_slot(t, iv)
                continue
            key, why = cyc.choose(sim, t, iv, list(by_key))
            if key:
                row(t.strftime('%H:%M'), 'planned', *by_key[key])
                if key == cyc.DOCS:
                    sim['docs'] = cyc.docs_day(t, iv)
                else:
                    sim['done'] = sim.get('done', []) + [key]
            else:
                row(t.strftime('%H:%M'), 'idle', why=why)
            t = cyc.next_slot(t, iv)
    return {'date': today, 'rows': rows}


def cycle_state():
    """The sweep cycle's next slot, interval, last run and round so far (/srv/sweeps/cycle-state.json), or None."""
    try:
        with open(SWEEP_CYCLE) as f:
            s = json.load(f)
    except (OSError, ValueError):
        return None
    if not isinstance(s, dict):
        return None
    nxt = s.get('next') if isinstance(s.get('next'), dict) else {}
    return {'next': nxt.get('at'), 'interval': nxt.get('interval'), 'last': s.get('last') if isinstance(s.get('last'), dict) else None,
            'done': [k for k in s.get('done') or [] if isinstance(k, str)], 'docs': s.get('docs')}


# ---------- trends ----------

_stats_tool = None


def stats_tool():
    """tools/sweep-stats.py, loaded once: the same sums and formulas the docs benchmark uses."""
    global _stats_tool
    if _stats_tool is None:
        import importlib.util
        if not os.path.isfile(SWEEP_STATS):
            raise Refusal(503, 'The sweep stats tool is not installed beside the backlog service.')
        spec = importlib.util.spec_from_file_location('sweep_stats', SWEEP_STATS)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        _stats_tool = mod
    return _stats_tool


def scores_table(text):
    """The "## Scores" table: (columns, rows)."""
    cols, inside = [], False
    for line in text.split('\n'):
        if line.startswith('#'):
            inside = line.strip() == '## Scores'
            continue
        if inside and line.startswith('| Night |'):
            cols = [c.strip() for c in line.strip().strip('|').split('|')]
            break
    return cols, (stats_tool().table_rows(text, '## Scores', len(cols)) if cols else [])


def trends_view():
    if SCORECARD_REPO not in repos():
        raise Refusal(404, 'The scorecard repo is not on this server.')
    head = main_commit(SCORECARD_REPO)
    text = read_file(SCORECARD_REPO, head, 'DOCS-SCORECARD.md') or ''
    t = stats_tool()
    stats = t.table_rows(text, t.HEADING, len(t.COLUMNS))
    scored = t.stat_scores(stats)
    bl = t.catch_up(t.table_rows(text, t.BL_HEADING, len(t.BL_COLUMNS)), t.backlog_rows, SWEEP_LOGS, GIT_ROOT)
    pr = t.catch_up(t.table_rows(text, t.PR_HEADING, len(t.PR_COLUMNS)), t.progress_rows, SWEEP_LOGS, GIT_ROOT)
    us = t.table_rows(text, t.US_HEADING, len(t.US_COLUMNS))
    cols, rows = scores_table(text)
    return {'commit': head,
            'docs': {'columns': cols, 'rows': rows},
            'sweeps': {'columns': t.COLUMNS + ['Stat'], 'rows': [[d[c] for c in t.COLUMNS] + [s] for d, s in scored],
                       'summary': {'columns': t.SUMMARY, 'rows': t.summary(stats)}, 'nights': t.night_totals(scored)},
            'backlog': {'columns': t.BL_COLUMNS, 'rows': bl, 'summary': {'columns': t.BL_SUMMARY, 'rows': t.backlog_summary(bl)}},
            'progress': {'columns': t.PR_COLUMNS, 'rows': pr, 'summary': {'columns': t.PR_SUMMARY, 'rows': t.progress_summary(pr)}},
            'usage': {'columns': t.US_SUMMARY, 'rows': t.usage_summary(us)[:-1], 'goal': t.USAGE_GOAL,
                      'cycles': {'columns': t.US_CYCLES, 'rows': t.usage_cycles(us)[:-1]}},
            'health': t.health(bl, pr, us)}


def repo_lock(name):
    with _repo_locks_lock:
        return _repo_locks.setdefault(name, threading.Lock())


DIALS_FILE = 'SWEEP-DIALS.md'
DIAL_RE = re.compile(r'^- `([a-z][a-z0-9-]*(?::[a-z0-9][a-z0-9-]*)?)`: (\d+|any): (.+)$')
MAX_DIAL = 10 ** 6


def parse_dials(text):
    """The dials in SWEEP-DIALS.md: [{name, value, what}], value an int or 'any'."""
    out = []
    for line in text.split('\n'):
        m = DIAL_RE.match(line)
        if m:
            v = m.group(2)
            out.append({'name': m.group(1), 'value': v if v == 'any' else int(v), 'what': m.group(3)})
    return out


def set_dials(text, values):
    """SWEEP-DIALS.md with the given {name: value} changed; every name must be a dial there.
    Whole numbers only, no upper limit; 'any' (no cap) only on the edits dials."""
    known = {d['name'] for d in parse_dials(text)}
    for k, v in values.items():
        if k not in known:
            raise Refusal(400, 'No dial named %s.' % k)
        if v == 'any' and k.startswith('edits:'):
            continue
        if isinstance(v, bool) or not isinstance(v, int) or v < 0 or v > MAX_DIAL:
            raise Refusal(400, 'The %s dial takes a whole number%s.' % (k, ' or "any"' if k.startswith('edits:') else ''))
    lines = []
    for line in text.split('\n'):
        m = DIAL_RE.match(line)
        if m and m.group(1) in values:
            line = '- `%s`: %s: %s' % (m.group(1), values[m.group(1)], m.group(3))
        lines.append(line)
    return '\n'.join(lines)


def dials_view(name):
    head = main_commit(name)
    text = read_file(name, head, DIALS_FILE)
    if text is None:
        raise Refusal(404, 'This repo has no %s on main.' % DIALS_FILE)
    return {'repo': name, 'commit': head, 'dials': parse_dials(text)}


def save_dials(name, base, values, user):
    if not isinstance(values, dict) or not values:
        raise Refusal(400, 'No dials to save.')
    with repo_lock(name):
        head = main_commit(name)
        if head != base:
            raise Refusal(409, '%s changed on main since you loaded it.' % DIALS_FILE, dials_view(name))
        text = read_file(name, head, DIALS_FILE)
        if text is None:
            raise Refusal(404, 'This repo has no %s on main.' % DIALS_FILE)
        old = {d['name']: d['value'] for d in parse_dials(text)}
        new = set_dials(text, values)
        summary = ', '.join('%s %s to %s' % (k, old[k], v) for k, v in sorted(values.items()) if old.get(k) != v)
    return save(name, base, new, summary, user, DIALS_FILE, 'Dials', 'Docs page')


def save(name, base, text, summary, user, path='BACKLOG.md', label='BACKLOG', tool='backlog editor'):
    with repo_lock(name):
        head = main_commit(name)
        if head != base:
            raise Refusal(409, '%s changed on main since you loaded it.' % path,
                          {'commit': head, 'text': read_file(name, head, path) or ''})
        old = read_file(name, head, path)
        if old is None:
            raise Refusal(404, 'This repo has no %s on main.' % path)
        if old == text:
            raise Refusal(422, 'Nothing changed.')
        history = read_file(name, head, 'HISTORY.md') or ''
        if history and not history.endswith('\n'):
            history += '\n'
        stamp = datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
        history += '- %s | main (%s) | %s: %s (%s)\n' % (stamp, tool, label, summary, user['username'])

        fd, index = tempfile.mkstemp(prefix='backlog-index-')
        os.close(fd)
        os.unlink(index)          # git wants to create the index itself
        try:
            ienv = {'GIT_INDEX_FILE': index}
            git(name, 'read-tree', head, env=ienv)
            modes = {}                # each file's mode on main (one ls-tree for both)
            for entry in git(name, 'ls-tree', '-z', head, '--', path, 'HISTORY.md').decode('utf-8').split('\0'):
                if '\t' in entry:
                    meta, fpath = entry.split('\t', 1)
                    modes[fpath] = meta.split()[0]
            info = []
            for fpath, content in ((path, text), ('HISTORY.md', history)):
                blob = git(name, 'hash-object', '-w', '--stdin', data=content.encode('utf-8')).decode().strip()
                info += ['--cacheinfo', '%s,%s,%s' % (modes.get(fpath, '100644'), blob, fpath)]
            git(name, 'update-index', '--add', *info, env=ienv)
            tree = git(name, 'write-tree', env=ienv).decode().strip()
        finally:
            if os.path.exists(index):
                os.unlink(index)
        who = user['username']
        cenv = {'GIT_AUTHOR_NAME': who, 'GIT_AUTHOR_EMAIL': 'backlog-editor@tavern.local',
                'GIT_COMMITTER_NAME': 'Tavern backlog editor',
                'GIT_COMMITTER_EMAIL': 'backlog-editor@tavern.local'}
        message = '%s: %s\n\nSaved by %s with the Tavern %s.\n' % (label, summary, who, tool)
        commit = git(name, 'commit-tree', tree, '-p', head, data=message.encode('utf-8'),
                     env=cenv).decode().strip()
        # Push the commit into the repo itself, so receive-pack runs the usual hooks
        # (deploy, GitHub forward). A plain push is never forced: if main moved in
        # the meantime (a push from elsewhere), it is refused as non-fast-forward.
        try:
            git(name, 'push', '--porcelain', repo_path(name), '%s:refs/heads/main' % commit)
        except RuntimeError as e:
            now = main_commit(name)
            if now != head:
                raise Refusal(409, '%s changed on main while saving.' % path,
                              {'commit': now, 'text': read_file(name, now, path) or ''})
            raise
        log('saved %s %s by %s' % (name, commit[:7], who))
        return {'commit': commit}


def run_publish(name, user, dry, body):
    with _repo_locks_lock:
        lock = _publish_locks.setdefault(name, threading.Lock())
    if not lock.acquire(blocking=False):
        raise Refusal(409, 'A publish of this repo is already running.')
    try:
        expect, changelog = None, None
        if not dry:
            expect, changelog = body.get('state'), body.get('changelog')
            if not isinstance(expect, dict) or not all(isinstance(k, str) and isinstance(v, str) and SHA_RE.match(v)
                                                       for k, v in expect.items()) or 'main' not in expect:
                raise Refusal(400, 'Preview first: the publish needs the branches the preview saw.')
            if changelog is not None and not isinstance(changelog, str):
                raise Refusal(400, 'The changelog must be text.')
        try:
            if dry:
                out = publish.run(name, repo_path(name), user['username'], datetime.now(TZ), tmp_root=PUBLISH_TMP)
            else:
                with repo_lock(name):   # no backlog-editor save in between
                    out = publish.run(name, repo_path(name), user['username'], datetime.now(TZ), expect=expect,
                                      changelog=changelog, push=True, tmp_root=PUBLISH_TMP)
        except publish.PublishError as e:
            raise Refusal(e.status, e.message, e.extra)
        if not dry and out.get('nothing'):
            raise Refusal(422, 'Nothing to publish.')
        out['sweep_running'] = sweep_lock_held()
        if not dry:
            log('published %s %s by %s (%s)' % (name, out['commit'][:7], user['username'],
                                                 (out['version'] or {}).get('to')))
        return out
    finally:
        lock.release()


# ---------- sign-in ----------

def supabase(path, token, body=None):
    req = urllib.request.Request(SUPABASE_URL + path, method='POST' if body is not None else 'GET',
                                 data=json.dumps(body).encode() if body is not None else None)
    req.add_header('apikey', SUPABASE_KEY)
    req.add_header('Authorization', 'Bearer ' + token)
    req.add_header('Accept', 'application/json')
    if body is not None:
        req.add_header('Content-Type', 'application/json')
    with urllib.request.urlopen(req, timeout=10) as r:
        return json.loads(r.read().decode('utf-8') or 'null')


def check_user(token):
    """The signed-in user {id, username, dev}, or None if the token is not valid."""
    now = time.time()
    with _auth_lock:
        hit = _auth_cache.get(token)
        if hit and hit[0] > now:
            return hit[1]
    try:
        u = supabase('/auth/v1/user', token)
    except urllib.error.HTTPError as e:
        if e.code in (401, 403):
            u = None
        else:
            raise Refusal(502, 'The Tavern sign-in could not be checked (Supabase %d).' % e.code)
    except (urllib.error.URLError, OSError, ValueError):
        raise Refusal(502, 'The Tavern sign-in could not be checked.')
    user = None
    if isinstance(u, dict) and u.get('id'):
        try:
            dev = supabase('/rest/v1/rpc/is_dev', token, {}) is True
            rows = supabase('/rest/v1/profiles?select=username&id=eq.' + u['id'], token)
        except (urllib.error.URLError, OSError, ValueError):
            raise Refusal(502, 'The Tavern sign-in could not be checked.')
        username = ''
        if isinstance(rows, list) and rows and isinstance(rows[0], dict):
            username = rows[0].get('username') or ''
        if not username:
            username = (u.get('user_metadata') or {}).get('username') or (u.get('email') or '').split('@')[0]
        username = re.sub(r'[^A-Za-z0-9_.-]', '', username)[:40] or 'dev'
        user = {'id': u['id'], 'username': username, 'dev': dev}
    with _auth_lock:
        if len(_auth_cache) > 1000:
            _auth_cache.clear()
        _auth_cache[token] = (now + AUTH_CACHE_SECONDS, user)
    return user


# ---------- HTTP ----------

def log(msg):
    sys.stderr.write('%s %s\n' % (datetime.now(TZ).strftime('%F %T'), msg))
    sys.stderr.flush()


class Handler(BaseHTTPRequestHandler):
    server_version = 'tavern-backlog'
    sys_version = ''

    def log_message(self, fmt, *args):
        log('%s %s' % (self.address_string(), fmt % args))

    def send_json(self, status, obj):
        body = json.dumps(obj).encode('utf-8')
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(body)

    def route(self):
        path = self.path.split('?', 1)[0]
        if path == PREFIX + '/repos':
            return 'repos', None
        if path == PREFIX + '/sql':
            return 'sql', None
        if path == PREFIX + '/logs':
            return 'logs', None
        if path == PREFIX + '/logs/file':
            return 'logfile', None
        if path == PREFIX + '/logs/running':
            return 'running', None
        if path == PREFIX + '/sweeps':
            return 'sweeps', None
        if path == PREFIX + '/trends':
            return 'trends', None
        m = re.match(r'^' + re.escape(PREFIX) + r'/publish/([a-z0-9][a-z0-9-]*)$', path)
        if m:
            return 'publish', m.group(1)
        if path == PREFIX + '/pause':
            return 'pause', None
        m = re.match(r'^' + re.escape(PREFIX) + r'/dials/([a-z0-9][a-z0-9-]*)$', path)
        if m:
            return 'dials', m.group(1)
        m = re.match(r'^' + re.escape(PREFIX) + r'/sql/([a-z0-9][a-z0-9-]*)$', path)
        if m:
            return 'sqlfile', m.group(1)
        m = re.match(r'^' + re.escape(PREFIX) + r'/docs/([a-z0-9][a-z0-9-]*)(/file)?$', path)
        if m:
            return ('docfile' if m.group(2) else 'docs'), m.group(1)
        if path.startswith(PREFIX + '/'):
            name = path[len(PREFIX) + 1:]
            if REPO_RE.match(name):
                return 'repo', name
        return None, None

    def user(self):
        auth = self.headers.get('Authorization', '')
        if not auth.startswith('Bearer ') or not auth[7:].strip():
            raise Refusal(401, 'Sign in with a Tavern account first.')
        user = check_user(auth[7:].strip())
        if not user:
            raise Refusal(401, 'Your sign-in has expired. Sign in again.')
        if not user['dev']:
            raise Refusal(403, 'The backlog editor is for dev accounts only.')
        return user

    def handle_one(self, method):
        try:
            kind, name = self.route()
            if kind is None:
                raise Refusal(404, 'Not found.')
            if kind in ('repos', 'docs', 'docfile', 'sql', 'sqlfile', 'logs', 'logfile', 'running', 'sweeps', 'trends') and method != 'GET' or kind in ('repo', 'dials') and method not in ('GET', 'PUT') or kind == 'publish' and method != 'POST' or kind == 'pause' and method != 'PUT':
                raise Refusal(405, 'Method not allowed.')
            if not SUPABASE_URL or not SUPABASE_KEY:
                raise Refusal(503, 'The backlog service has no Tavern sign-in settings.')
            user = self.user()
            if kind == 'repos':
                return self.send_json(200, {'repos': repos()})
            if kind == 'sql':
                return self.send_json(200, {'files': sql_list()})
            if kind == 'sqlfile':
                return self.send_json(200, sql_file(name))
            if kind == 'logs':
                return self.send_json(200, {'logs': sweep_logs()})
            if kind == 'running':
                return self.send_json(200, {'running': sweep_running()})
            if kind == 'sweeps':
                return self.send_json(200, sweeps_view())
            if kind == 'pause':
                return self.send_json(200, set_pause(self.read_body().get('paused')))
            if kind == 'trends':
                return self.send_json(200, trends_view())
            if kind == 'logfile':
                q = urllib.parse.parse_qs(self.path.split('?', 1)[1] if '?' in self.path else '')
                return self.send_json(200, sweep_log((q.get('name') or [''])[0]))
            if name not in repos():
                raise Refusal(404, 'No such repo.')
            if kind == 'docs':
                return self.send_json(200, {'repo': name, 'branches': doc_branches(name)})
            if kind == 'docfile':
                q = urllib.parse.parse_qs(self.path.split('?', 1)[1] if '?' in self.path else '')
                return self.send_json(200, doc_file(name, (q.get('branch') or [''])[0], (q.get('path') or [''])[0]))
            if kind == 'dials':
                if method == 'GET':
                    return self.send_json(200, dials_view(name))
                body = self.read_body()
                base = body.get('base')
                if not isinstance(base, str) or not SHA_RE.match(base):
                    raise Refusal(400, 'Missing the commit the dials were loaded from.')
                return self.send_json(200, save_dials(name, base, body.get('values'), user))
            if kind == 'publish':
                q = urllib.parse.parse_qs(self.path.split('?', 1)[1] if '?' in self.path else '')
                return self.send_json(200, run_publish(name, user, (q.get('dry') or [''])[0] == '1', self.read_body()))
            if method == 'GET':
                head = main_commit(name)
                text = read_file(name, head, 'BACKLOG.md')
                if text is None:
                    raise Refusal(404, 'This repo has no BACKLOG.md on main.')
                return self.send_json(200, {'repo': name, 'commit': head, 'text': text})
            body = self.read_body()
            base, text, summary = body.get('base'), body.get('text'), body.get('summary')
            if not isinstance(base, str) or not SHA_RE.match(base):
                raise Refusal(400, 'Missing the commit the backlog was loaded from.')
            if not isinstance(text, str) or len(text.encode('utf-8')) > MAX_TEXT:
                raise Refusal(400, 'The backlog text is missing or too long.')
            if not isinstance(summary, str):
                raise Refusal(400, 'Say briefly what changed.')
            summary = ' '.join(summary.split())
            if not summary or len(summary) > MAX_SUMMARY:
                raise Refusal(400, 'Say briefly what changed (up to %d characters).' % MAX_SUMMARY)
            text = text.replace('\r\n', '\n').replace('\r', '\n')
            if text and not text.endswith('\n'):
                text += '\n'
            return self.send_json(200, save(name, base, text, summary, user))
        except Refusal as r:
            out = {'error': r.message}
            out.update(r.extra)
            return self.send_json(r.status, out)
        except Exception as e:  # never leak details to the page; keep them in the journal
            log('error: %r' % e)
            return self.send_json(500, {'error': 'The backlog service hit an error.'})

    def read_body(self):
        try:
            n = int(self.headers.get('Content-Length', ''))
        except ValueError:
            raise Refusal(411, 'Content-Length required.')
        if n < 0 or n > MAX_BODY:
            raise Refusal(413, 'Too large.')
        try:
            body = json.loads(self.rfile.read(n).decode('utf-8'))
        except (ValueError, UnicodeDecodeError):
            raise Refusal(400, 'The request is not JSON.')
        if not isinstance(body, dict):
            raise Refusal(400, 'The request is not a JSON object.')
        return body

    def do_GET(self):
        self.handle_one('GET')

    def do_PUT(self):
        self.handle_one('PUT')

    def do_POST(self):
        self.handle_one('POST')

    def do_DELETE(self):
        self.handle_one('DELETE')


def main():
    server = ThreadingHTTPServer((HOST, PORT), Handler)
    log('backlog service on %s:%d, repos in %s' % (HOST, PORT, GIT_ROOT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == '__main__':
    main()
