"""Publish button (Ideas plan step 3, Ricky 2026-12-12): publish what `next` and every `Nightly-*` branch hold to
`main` as the right version, the way each repo's CLAUDE.md Shipping says, with no tests (publishing runs none).

Used by backlog_service.py (POST /api/backlog/publish/<repo>[?dry=1]). All the work happens in a throwaway clone of
the bare repo (merges need a working tree; the clone behaves like an agent's checkout, HISTORY.md's union driver
included), deleted afterwards. Steps:
  1. merge main into next;
  2. merge each Nightly-* branch that holds anything over main into main (--no-ff);
  3. merge next into main (--no-ff);
  4. bump the version: the next whole number if next makes a release (even with nightlies: Ricky, 2026-12-12),
     else one decimal for each nightly branch that makes a release, else nothing (docs, tests, tools);
  5. delete the BACKLOG.md entries parked under "Built on Nightly-backlog" when Nightly-backlog was merged,
     add a HISTORY.md line, and note the publish in HANDOFF.md (its date line and first Done bullet);
  6. push main and next together (--atomic; main deploys and the release hook releases it). Nightly-* stay as they are.
Tests (the watchdog plan's test watcher, tools/server/test-watcher): the preview's `tests` says how many commits on the
Nightly-* branches still wait for the watcher or are being tested, and which failed. It warns; it never blocks.
A preview (dry) does steps 1-5 and pushes nothing. The real run first checks that every branch is where the preview
saw it (else 409). Any merge conflict stops it with nothing pushed. The README step of BSH and Portent is skipped
(Ricky, 2026-12-12); the preview lists changed SQL files instead. Poly Runner: the <div class="ver"> label in
src/ui/page-body.html, a CHANGELOG entry in src/data/changelog.json (drafted, editable), then tools/build.py.
"""
import fnmatch
import json
import os
import re
import shutil
import subprocess
import tempfile
from datetime import datetime

IGNORE = ['*.md', 'tests/*', 'tools/*', '.gitignore', '.gitattributes']    # same as tools/server/release
POLY_PATHS = ['poly-runner.html', 'desktop/*', 'tools/build_release.py', '.github/workflows/release.yml']
CACHE_MODE = {'bsh-companion': 'count', 'lifebrained': 'count', 'portent-companion': 'version'}  # sw.js CACHE
APP_RE = re.compile(r"(APP_VERSION\s*=\s*')([^']+)(')")
CACHE_RE = re.compile(r"(const CACHE\s*=\s*'[a-z]+-v)([^']+)(')")
LABEL_FILE = 'src/ui/page-body.html'
LABEL_RE = re.compile(r'(<div class="ver">v)([0-9.]+)(</div>)')
CHANGELOG = 'src/data/changelog.json'
PARKED = '## Built on Nightly-backlog'
MAX_CHANGELOG = 20000


class PublishError(Exception):
    def __init__(self, status, message, extra=None):
        super().__init__(message)
        self.status, self.message, self.extra = status, message, extra or {}


def vtuple(v):
    try:
        return tuple(int(x) for x in v.lstrip('v').split('.'))
    except ValueError:
        return ()


def bumped(cur, whole, decimals):
    parts = vtuple(cur)
    if not parts:
        raise PublishError(500, 'The version %r is not a number.' % cur)
    if whole:
        return str(parts[0] + 1)
    return '%d.%d' % (parts[0], (parts[1] if len(parts) > 1 else 0) + decimals)


def makes_release(repo, files):
    if repo == 'poly-runner':
        return any(fnmatch.fnmatchcase(f, p) for f in files for p in POLY_PATHS)
    return any(not any(fnmatch.fnmatchcase(f, p) for p in IGNORE) for f in files)


def changelog_text(entry):
    lines = [entry.get('t', '')]
    for head, items in entry.get('g', []):
        lines.append('## ' + head)
        lines += ['- ' + it for it in items]
    return '\n'.join(lines) + '\n'


def parse_changelog(text):
    """Title on the first line, then '## Heading' groups of '- item' lines (a line without '- ' continues the item)."""
    title, groups = '', []
    for raw in text.replace('\r\n', '\n').split('\n'):
        line = raw.strip()
        if not line:
            continue
        if not title:
            title = line
        elif line.startswith('## '):
            groups.append([line[3:].strip(), []])
        elif line.startswith('- '):
            if not groups:
                groups.append(['Changed', []])
            groups[-1][1].append(line[2:].strip())
        elif groups and groups[-1][1]:
            groups[-1][1][-1] += ' ' + line
        else:
            raise PublishError(400, 'Changelog: put each change on a line starting with "- ".')
    groups = [g for g in groups if g[1]]
    if not title or not groups:
        raise PublishError(400, 'Changelog: give a title on the first line and at least one "- " change.')
    return title, groups


def drop_parked(text):
    """BACKLOG.md without the entries under "Built on Nightly-backlog"; returns (text, deleted entry lines)."""
    out, gone, inside = [], [], False
    for line in text.split('\n'):
        if line.startswith('## '):
            inside = line.startswith(PARKED)
            out.append(line)
            continue
        if inside and line.strip():
            if line.startswith('- '):
                gone.append(line[2:])
            continue
        out.append(line)
    return '\n'.join(out), gone


NOTE_RE = re.compile(r' Latest publish \(Publish button\): [^()\n]*\([^()\n]*\)\.')


def note_publish(text, now, version, detail):
    """HANDOFF.md with this publish noted: the "Last updated" line, and one sentence at the end of the first "Done"
    bullet, replacing the one an earlier publish left (so the file does not grow: it must stay under 40 lines)."""
    when = now.strftime('%Y-%m-%d %H:%M')
    lines = NOTE_RE.sub('', text).split('\n')
    for i, line in enumerate(lines):
        if line.startswith('Last updated '):
            lines[i] = 'Last updated %s (%s published with the Publish button).' % (when, version)
            break
    note = 'Latest publish (Publish button): %s, %s (%s).' % (when, version, detail)
    for i, line in enumerate(lines):
        if line.strip() == '## Done':
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines) and lines[j].startswith('- '):
                lines[j] = lines[j].rstrip() + ' ' + note
            else:
                lines.insert(i + 1, '- ' + note)
            break
    return '\n'.join(lines)


class Clone:
    def __init__(self, bare, user, tmp_root=None):
        self.bare, self.user = bare, user
        self.dir = tempfile.mkdtemp(prefix='publish-', dir=tmp_root)
        self.env = dict(os.environ)
        for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
            self.env.pop(k, None)
        self.env.update({'GIT_AUTHOR_NAME': user, 'GIT_AUTHOR_EMAIL': 'publish@tavern.local',
                         'GIT_COMMITTER_NAME': 'Tavern Publish button', 'GIT_COMMITTER_EMAIL': 'publish@tavern.local',
                         'GIT_TERMINAL_PROMPT': '0', 'GIT_MERGE_AUTOEDIT': 'no'})
        self.git('clone', '-q', bare, self.dir, cwd=None)

    def git(self, *args, cwd=True, ok=False, timeout=300):
        p = subprocess.run(['git'] + list(args), cwd=self.dir if cwd else None, capture_output=True, text=True,
                           env=self.env, timeout=timeout)
        if p.returncode and not ok:
            raise RuntimeError('git %s: %s' % (args[0], (p.stderr or p.stdout).strip()))
        return p if ok else p.stdout.strip()

    def read(self, path):
        try:
            with open(os.path.join(self.dir, path), encoding='utf-8') as f:
                return f.read()
        except OSError:
            return None

    def write(self, path, text):
        with open(os.path.join(self.dir, path), 'w', encoding='utf-8') as f:
            f.write(text)

    def files(self, a, b):
        return [f for f in self.git('diff', '--name-only', a, b).split('\n') if f]

    def subjects(self, a, b):
        return [s for s in self.git('log', '--no-merges', '--format=%h %s', '%s..%s' % (a, b)).split('\n') if s]

    def merge(self, what, into_desc, generated=()):
        p = self.git('merge', '--no-ff', '--no-edit', '-m', 'Publish: merge %s' % into_desc, what, ok=True)
        if p.returncode:
            files = [f for f in self.git('diff', '--name-only', '--diff-filter=U').split('\n') if f]
            if files and set(files) <= set(generated):      # only the built file: build it again from the merged src/
                build(self.dir)
                self.git('add', '--', *files)
                self.git('commit', '-q', '--no-edit')
                return
            self.git('merge', '--abort', ok=True)
            raise PublishError(409, 'Merging %s conflicts (%s). Nothing was pushed; a session has to fix it.'
                               % (into_desc, ', '.join(files) or 'see git'), {'conflict': {'merge': into_desc, 'files': files}})

    def close(self):
        shutil.rmtree(self.dir, ignore_errors=True)


def build(where):
    p = subprocess.run(['python3', 'tools/build.py'], cwd=where, capture_output=True, text=True, timeout=300)
    if p.returncode:
        raise PublishError(500, 'tools/build.py failed: ' + (p.stderr or p.stdout).strip()[-400:])


TESTS_STATE = os.environ.get('SWEEP_TESTS_STATE', '/srv/sweeps/tests-state.json')


def test_status(repo, c, names, base):
    """What the test watcher knows about the commits the Nightly-* branches in `names` would bring to main (base: main before the merges):
    {'waiting': n, 'running': n, 'failed': [{'branch', 'tests'}]}; None when the watcher has not run here."""
    try:
        with open(TESTS_STATE) as f:
            seen = json.load(f).get('repos', {}).get(repo, {}).get('commits', {})
    except (OSError, ValueError, AttributeError):
        return None
    out = {'waiting': 0, 'running': 0, 'failed': []}
    failed = {}
    for name in names:
        for sha in c.git('rev-list', '--no-merges', 'origin/' + name, '--not', base).split():
            if all(f.endswith('.md') or f in ('.gitignore', '.gitattributes') or f.startswith('sweep-reports/')
                   for f in c.git('diff-tree', '--no-commit-id', '--name-only', '-r', '--root', sha).split()):
                continue                                  # docs only: the watcher tests nothing
            e = seen.get(sha)
            if not e:
                out['waiting'] += 1
            elif e.get('status') == 'running':
                out['running'] += 1
            elif e.get('status') == 'failed':
                failed.setdefault(name, set()).update(e.get('failed') or ['a test'])
    out['failed'] = [{'branch': b, 'tests': sorted(t)} for b, t in sorted(failed.items())]
    return out


def refs(clone):
    out = {}
    for line in clone.git('for-each-ref', '--format=%(refname:strip=3) %(objectname)', 'refs/remotes/origin').split('\n'):
        name, _, sha = line.partition(' ')
        if name == 'main' or name == 'next' or name.startswith('Nightly-'):
            out[name] = sha
    return out


def current_version(repo, c):
    if repo == 'poly-runner':
        m = LABEL_RE.search(c.read(LABEL_FILE) or '')
        if not m:
            raise PublishError(500, 'No <div class="ver"> label in %s.' % LABEL_FILE)
        return m.group(2)
    m = APP_RE.search(c.read('app.js') or '')
    if not m:
        raise PublishError(422, 'No APP_VERSION in app.js: the Publish button can not set this repo\'s version.')
    return m.group(2)


def poly_draft(c, cur, new, whole, subjects, today):
    entries = json.loads(c.read(CHANGELOG) or '[]')
    top = entries[0] if entries else None
    if top and vtuple(top.get('v', '')) > vtuple(cur):       # a session already wrote the next version's entry
        return changelog_text(top)
    title = ('Version %s' % new) if whole else 'Nightly fixes'
    return changelog_text({'t': title, 'g': [['Changed', [s.split(' ', 1)[1] for s in subjects] or ['Small fixes.']]]})


def set_version(repo, c, cur, new, changelog, today):
    changed = []
    if repo == 'poly-runner':
        c.write(LABEL_FILE, LABEL_RE.sub(lambda m: m.group(1) + new + m.group(3), c.read(LABEL_FILE), count=1))
        title, groups = parse_changelog(changelog)
        entries = json.loads(c.read(CHANGELOG) or '[]')
        entry = {'v': 'v' + new, 'd': '%s %d, %d' % (today.strftime('%b'), today.day, today.year), 't': title, 'g': groups}
        if entries and vtuple(entries[0].get('v', '')) > vtuple(cur):
            entries[0] = entry
        else:
            entries.insert(0, entry)
        c.write(CHANGELOG, json.dumps(entries, indent=2, ensure_ascii=False) + '\n')
        build(c.dir)
        return [LABEL_FILE, CHANGELOG, 'poly-runner.html']
    c.write('app.js', APP_RE.sub(lambda m: m.group(1) + new + m.group(3), c.read('app.js'), count=1))
    changed.append('app.js')
    sw, mode = c.read('sw.js'), CACHE_MODE.get(repo)
    if sw is not None and mode:
        m = CACHE_RE.search(sw)
        if not m:
            raise PublishError(500, 'No CACHE in sw.js.')
        val = new if mode == 'version' else str(int(vtuple(m.group(2))[0]) + 1)
        c.write('sw.js', sw[:m.start(2)] + val + sw[m.end(2):])
        changed.append('sw.js')
    return changed


def run(repo, bare, user, now, expect=None, changelog=None, push=False, tmp_root=None):
    """The preview (push=False) or the real publish. expect: the branch commits a preview saw (needed to push)."""
    c = Clone(bare, user, tmp_root)
    try:
        state = refs(c)
        if 'main' not in state:
            raise PublishError(404, 'This repo has no main branch.')
        if expect is not None and expect != state:
            raise PublishError(409, 'A branch moved since the preview. Look again before publishing.', {'state': state})
        start = state['main']
        out = {'repo': repo, 'state': state, 'branches': [], 'version': None, 'backlog': [], 'sql': [],
               'changelog': None, 'nothing': False}
        c.git('checkout', '-q', '-B', 'main', 'origin/main')
        gen = ('poly-runner.html',) if repo == 'poly-runner' else ()
        has_next = 'next' in state
        if has_next:                                      # 1. main into next
            c.git('checkout', '-q', '-B', 'next', 'origin/next')
            if c.git('rev-list', '--count', 'next..main') != '0':
                c.merge('main', 'main into next', gen)
            c.git('checkout', '-q', 'main')
        nightly_releases, backlog_merged, rel_subjects = 0, False, []
        for name in sorted(n for n in state if n.startswith('Nightly-')):    # 2. each Nightly-* into main
            if c.git('rev-list', '--count', 'main..origin/' + name) == '0':
                continue
            before = c.git('rev-parse', 'HEAD')
            subj = c.subjects('main', 'origin/' + name)
            c.merge('origin/' + name, '%s into main' % name, gen)
            rel = makes_release(repo, c.files(before, 'HEAD'))
            nightly_releases += rel
            backlog_merged |= name == 'Nightly-backlog'
            if rel:
                rel_subjects += subj
            out['branches'].append({'name': name, 'commits': subj, 'release': rel})
        next_rel = False
        if has_next and c.git('rev-list', '--count', 'main..next') != '0':   # 3. next into main
            before = c.git('rev-parse', 'HEAD')
            subj = c.subjects('main', 'next')
            c.merge('next', 'next into main', gen)
            next_rel = makes_release(repo, c.files(before, 'HEAD'))
            if next_rel:
                rel_subjects = subj + rel_subjects
            out['branches'].insert(0, {'name': 'next', 'commits': subj, 'release': next_rel})
        if not out['branches']:
            out['nothing'] = True
            return out
        out['tests'] = test_status(repo, c, [b['name'] for b in out['branches'] if b['name'].startswith('Nightly-')], start)
        out['sql'] = [f for f in c.files(start, 'HEAD') if f.endswith('.sql') and not f.startswith(('tests/', 'tools/'))]
        cur = current_version(repo, c)                    # 4. the version
        new = cur
        if next_rel or nightly_releases:
            new = bumped(cur, next_rel, nightly_releases)
        out['version'] = {'from': cur, 'to': new, 'kind': 'whole' if next_rel else 'decimal' if nightly_releases else 'none'}
        changed = []
        if new != cur:
            if repo == 'poly-runner':
                draft = poly_draft(c, cur, new, next_rel, rel_subjects, now)
                out['changelog'] = draft
                if changelog is not None and len(changelog) > MAX_CHANGELOG:
                    raise PublishError(400, 'The changelog is too long.')
                changelog = draft if changelog is None or not changelog.strip() else changelog
            changed = set_version(repo, c, cur, new, changelog, now)
        bl = c.read('BACKLOG.md')                         # 5. parked entries, HISTORY.md
        if backlog_merged and bl is not None:
            text, gone = drop_parked(bl)
            if gone:
                c.write('BACKLOG.md', text)
                changed.append('BACKLOG.md')
                out['backlog'] = gone
        names = ', '.join(b['name'] for b in out['branches'])
        what = ('version %s to %s' % (cur, new)) if new != cur else 'no release (version stays %s)' % cur
        line = '- %s | %s | Published with the Docs page\'s Publish button (%s): %s; %s%s%s\n' % (
            now.strftime('%Y-%m-%d %H:%M'), ('v' + new) if new != cur else 'main', user, names, what,
            '; %d parked BACKLOG entries deleted' % len(out['backlog']) if out['backlog'] else '',
            '; SQL changed, re-run: ' + ', '.join(out['sql']) if out['sql'] else '; no SQL change')
        hist = c.read('HISTORY.md')
        if hist is not None:
            c.write('HISTORY.md', hist + ('' if hist.endswith('\n') or not hist else '\n') + line)
            changed.append('HISTORY.md')
        handoff = c.read('HANDOFF.md')
        if handoff is not None:
            version = 'version %s' % new if new != cur else 'no release, still version %s' % cur
            detail = names
            sw = CACHE_RE.search(c.read('sw.js') or '')
            if sw:
                detail += '; cache %s' % sw.group(0).split("'")[1]
            c.write('HANDOFF.md', note_publish(handoff, now, version, detail))
            changed.append('HANDOFF.md')
        if changed:
            c.git('add', '--', *changed)
            msg = ('v%s: publish %s' % (new, names)) if new != cur else 'Publish %s (no release)' % names
            c.git('commit', '-q', '-m', msg + '\n\nPublished by %s with the Docs page\'s Publish button.' % user)
        if has_next:                                      # main back into next (a fast-forward by now)
            c.git('checkout', '-q', 'next')
            c.git('merge', '-q', '--ff-only', 'main')
        out['commit'] = c.git('rev-parse', 'main')
        if push:                                          # 6. push main and next together, never forced
            specs = ['main:refs/heads/main'] + (['next:refs/heads/next'] if has_next else [])
            p = c.git('push', '--atomic', '--porcelain', 'origin', *specs, ok=True, timeout=600)
            if p.returncode:
                if refs_now(c) != {k: state[k] for k in ('main', 'next') if k in state}:
                    raise PublishError(409, 'main or next moved while publishing. Nothing was pushed; look again.')
                raise RuntimeError('push: ' + (p.stderr or p.stdout).strip())
            out['pushed'] = True
        return out
    finally:
        c.close()


def refs_now(c):
    c.git('fetch', '-q', 'origin')
    r = refs(c)
    return {k: r[k] for k in ('main', 'next') if k in r}
