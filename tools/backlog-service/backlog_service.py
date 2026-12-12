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

Every request needs `Authorization: Bearer <Tavern sign-in token>` from a dev
account (checked with Supabase: /auth/v1/user, then rpc is_dev with the same
token). The commit is built with git plumbing (no worktree) and then pushed
into the repo itself, so the usual post-receive hook deploys and forwards it.

Settings (environment): GIT_ROOT (default /srv/git), SUPABASE_URL, SUPABASE_KEY
(the publishable key from the landing's config.js), HOST (127.0.0.1), PORT (8090),
TZ_NAME (America/Chicago, for HISTORY.md times), RELEASES_ROOT (/srv/releases),
SWEEP_LOGS (/srv/sweeps/logs).
"""
import json
import os
import re
import subprocess
import sys
import tempfile
import threading
import time
import urllib.parse
import urllib.error
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

GIT_ROOT = os.environ.get('GIT_ROOT', '/srv/git')
SUPABASE_URL = os.environ.get('SUPABASE_URL', '').rstrip('/')
SUPABASE_KEY = os.environ.get('SUPABASE_KEY', '')
HOST = os.environ.get('HOST', '127.0.0.1')
PORT = int(os.environ.get('PORT', '8090'))
RELEASES_ROOT = os.environ.get('RELEASES_ROOT', '/srv/releases')
SQL_FILES = {'bsh-companion': 'campaigns.sql', 'lifebrained': 'supabase-setup.sql'}   # repo -> its release's SQL file
SWEEP_LOGS = os.environ.get('SWEEP_LOGS', '/srv/sweeps/logs')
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


def repo_lock(name):
    with _repo_locks_lock:
        return _repo_locks.setdefault(name, threading.Lock())


def save(name, base, text, summary, user):
    with repo_lock(name):
        head = main_commit(name)
        if head != base:
            raise Refusal(409, 'BACKLOG.md changed on main since you loaded it.',
                          {'commit': head, 'text': read_file(name, head, 'BACKLOG.md') or ''})
        old = read_file(name, head, 'BACKLOG.md')
        if old is None:
            raise Refusal(404, 'This repo has no BACKLOG.md on main.')
        if old == text:
            raise Refusal(422, 'Nothing changed.')
        history = read_file(name, head, 'HISTORY.md') or ''
        if history and not history.endswith('\n'):
            history += '\n'
        stamp = datetime.now(TZ).strftime('%Y-%m-%d %H:%M')
        history += '- %s | main (backlog editor) | BACKLOG: %s (%s)\n' % (stamp, summary, user['username'])

        fd, index = tempfile.mkstemp(prefix='backlog-index-')
        os.close(fd)
        os.unlink(index)          # git wants to create the index itself
        try:
            ienv = {'GIT_INDEX_FILE': index}
            git(name, 'read-tree', head, env=ienv)
            for path, content in (('BACKLOG.md', text), ('HISTORY.md', history)):
                blob = git(name, 'hash-object', '-w', '--stdin', data=content.encode('utf-8')).decode().strip()
                mode = '100644'
                ls = git(name, 'ls-tree', head, '--', path).decode().split()
                if ls:
                    mode = ls[0]
                git(name, 'update-index', '--add', '--cacheinfo', '%s,%s,%s' % (mode, blob, path), env=ienv)
            tree = git(name, 'write-tree', env=ienv).decode().strip()
        finally:
            if os.path.exists(index):
                os.unlink(index)
        who = user['username']
        cenv = {'GIT_AUTHOR_NAME': who, 'GIT_AUTHOR_EMAIL': 'backlog-editor@tavern.local',
                'GIT_COMMITTER_NAME': 'Tavern backlog editor',
                'GIT_COMMITTER_EMAIL': 'backlog-editor@tavern.local'}
        message = 'BACKLOG: %s\n\nSaved by %s with the Tavern backlog editor.\n' % (summary, who)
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
                raise Refusal(409, 'BACKLOG.md changed on main while saving.',
                              {'commit': now, 'text': read_file(name, now, 'BACKLOG.md') or ''})
            raise
        log('saved %s %s by %s' % (name, commit[:7], who))
        return {'commit': commit}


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
            if kind in ('repos', 'docs', 'docfile', 'sql', 'sqlfile', 'logs', 'logfile') and method != 'GET' or kind == 'repo' and method not in ('GET', 'PUT'):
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
