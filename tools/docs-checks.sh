#!/bin/sh
# The docs benchmark's mechanical checks for every project at once (SWEEP-DOCS.md, The checks), so a night reads
# this output and only the docs it has to judge. Read-only. Run from this repo's root:
#   sh tools/docs-checks.sh [DIR]      DIR holds the clones (default: this repo's parent folder)
# Per repo (files read from origin/main, not the clone's working files, when it has one): CLAUDE.md's rule count (top-level "- " bullets; 22 to 28) and the files it names in backticks that are
# missing; HANDOFF.md's line count (under 40), missing sections and its "Last updated" line; BACKLOG.md entries not in
# the `- [ ] (XYYMMDD) text` form (a split's `(XYYMMDD, split ...)` too) and duplicate entries; non-merge commits on
# main and next from the last 7 days (Chicago time) that add no HISTORY.md line, leaving out Ricky's own web edits ("Update <file>.md"); the perf-etc sweep's next slice (its
# state file on Nightly-perf-etc, if fetched); and the live version (main's APP_VERSION or label, and sw.js CACHE) beside
# the newest version HANDOFF.md names ("vN", "Version N" or "N published"; numbers above the live one, the next version
# or a cache count, are left out).
DIR=${1:-$(cd "$(dirname "$0")/../.." && pwd)}
for repo in tavern-manager poly-runner bsh-companion lifebrained portent-companion; do
  R="$DIR/$repo"
  echo "== $repo"
  [ -d "$R/.git" ] || { echo "  no clone at $R"; continue; }
  python3 -I - "$R" <<'EOF'
import os, re, subprocess, sys
R = sys.argv[1]
def git(*a):
    return subprocess.run(['git', '-C', R] + list(a), capture_output=True, text=True).stdout
MAIN = bool(git('rev-parse', '-q', '--verify', 'origin/main').strip())
def read(n):
    if MAIN:
        r = subprocess.run(['git', '-C', R, 'show', 'origin/main:' + n], capture_output=True, text=True, errors='replace')
        return r.stdout if r.returncode == 0 else None
    try: return open(os.path.join(R, n), encoding='utf-8', errors='replace').read()
    except OSError: return None
c = read('CLAUDE.md')
if c is None: print('  CLAUDE.md: missing')
else:
    rules = [l for l in c.split('\n') if l.startswith('- ')]
    names = sorted(set(m for m in re.findall(r'`([\w./-]+\.(?:md|js|html|css|py|sh|sql|json|png|svg|yml))`', c) if '<' not in m and '*' not in m))
    tree = git('ls-tree', '-r', '--name-only', 'origin/main' if MAIN else 'HEAD').split('\n')
    gone = [n for n in names if not any(f == n or f.endswith('/' + n) for f in tree)]
    print('  CLAUDE.md: %d rules%s; named files missing: %s' % (len(rules), '' if 22 <= len(rules) <= 28 else ' (OUT OF 22-28)', ', '.join(gone) or 'none'))
h = read('HANDOFF.md')
if h is None: print('  HANDOFF.md: missing')
else:
    lines = h.rstrip('\n').split('\n')
    heads = ' '.join(l.lower() for l in lines if l.startswith('#'))
    miss = [s for s in ['Goal', 'Done', 'In progress', 'Decisions', 'Next steps', 'Gotchas'] if s.lower() not in heads]
    lu = [l.strip() for l in lines if 'last updated' in l.lower()]
    print('  HANDOFF.md: %d lines%s; sections missing: %s; %s' % (len(lines), '' if len(lines) < 40 else ' (40 OR MORE)', ', '.join(miss) or 'none', lu[0][:90] if lu else 'NO "Last updated" LINE'))
b = read('BACKLOG.md')
if b is None: print('  BACKLOG.md: missing')
else:
    ents = [l for l in b.split('\n') if re.match(r'- \[[ xX]\]', l)]
    bad = [l for l in ents if not re.match(r'- \[[ xX]\] \([CR]\d{6}(, [^)]+)?\) \S', l)]
    seen, dup = {}, []
    for l in ents:
        k = re.sub(r'^- \[[ xX]\] (\([CR]\d{6}[^)]*\) )?', '', l).strip().lower()
        if k in seen: dup.append(l)
        seen[k] = 1
    print('  BACKLOG.md: %d entries; not in form: %d; duplicates: %d' % (len(ents), len(bad), len(dup)))
    for l in (bad + dup)[:10]: print('    ' + l[:120])
refs = [r for r in ('origin/main', 'origin/next') if git('rev-parse', '-q', '--verify', r).strip()] or ['HEAD']
os.environ['TZ'] = 'America/Chicago'
miss = []
for line in git('log', '--no-merges', '--since=7 days ago', '--date=format-local:%Y-%m-%d %H:%M', '--format=%h%x09%cd%x09%s', *refs).split('\n'):
    if not line: continue
    h_, when, s = line.split('\t', 2)
    if re.match(r'Update \S+\.md$', s): continue
    if 'HISTORY.md' not in git('show', '--name-only', '--format=', h_).split('\n'): miss.append('%s %s %s' % (h_, when, s))
print('  HISTORY.md: %d non-merge commits of the last 7 days on %s without a line%s' % (len(miss), ' and '.join(refs), ':' if miss else ''))
for l in miss[:10]: print('    ' + l[:120])
def found(name, pattern):
    m = re.search(pattern, read(name) or '')
    return m.group(1) if m else None
live = found('app.js', r"APP_VERSION\s*=\s*'([^']+)'") or found('src/ui/page-body.html', r'<div class="ver">v([0-9.]+)<')
cache = found('sw.js', r"const CACHE\s*=\s*'([^']+)'")
def vt(n): return [int(x) for x in n.split('.')]
named = [n for m in re.findall(r'\b(?:v|[Vv]ersions? )(\d+(?:\.\d+)?)\b|\b(\d+(?:\.\d+)?) published\b', h or '') for n in m if n]
if live: named = [n for n in named if vt(n) <= vt(live)]
print('  version: live %s%s; newest HANDOFF.md names: %s' % (live or '(not found)', ', CACHE ' + cache if cache else '', max(named, key=vt) if named else 'none'))
st = git('show', 'origin/Nightly-perf-etc:sweep-reports/STATE-perf-etc.md')
ns = re.search(r'Next slice: *(\S+)', st)
print('  perf-etc: next slice %s' % (ns.group(1) if ns else '(state not fetched)'))
EOF
done

# The shared-rules comparison (SWEEP-DOCS.md, The comparison): each repo's bullets under the shared CLAUDE.md sections
# (Session economy, Docs, Testing, Shipping, Rules maintenance, from origin/main) against tavern-manager's. Per repo and
# section: bullets identical, reworded (a close match, shown short), only in tavern-manager, only in the repo. The
# sweep judges which differences are intended and which are drift.
echo "== shared rules (each repo against tavern-manager)"
python3 -I - "$DIR" <<'EOF'
import difflib, re, subprocess, sys
D = sys.argv[1]
SECTIONS = ['Session economy', 'Docs', 'Testing', 'Shipping', 'Rules maintenance']
def bullets(repo):
    p = subprocess.run(['git', '-C', '%s/%s' % (D, repo), 'show', 'origin/main:CLAUDE.md'], capture_output=True, text=True, errors='replace')
    if p.returncode: return None
    out, sec = {}, None
    for l in p.stdout.split('\n'):
        if l.startswith('## '): sec = l[3:].strip()
        elif l.startswith('- ') and sec in SECTIONS: out.setdefault(sec, []).append(l[2:].strip())
    return out
ref = bullets('tavern-manager')
if ref is None: print('  no tavern-manager CLAUDE.md on origin/main'); sys.exit()
for repo in ['poly-runner', 'bsh-companion', 'lifebrained', 'portent-companion']:
    b = bullets(repo)
    if b is None: print('  %s: no CLAUDE.md on origin/main' % repo); continue
    for sec in SECTIONS:
        a, c = list(ref.get(sec, [])), list(b.get(sec, []))
        same = [x for x in a if x in c]
        a = [x for x in a if x not in same]; c = [x for x in c if x not in same]
        reworded = []
        for x in list(a):
            best = max(c, key=lambda y: difflib.SequenceMatcher(None, x, y).ratio(), default=None)
            if best and difflib.SequenceMatcher(None, x, best).ratio() >= 0.6:
                reworded.append((x, best)); a.remove(x); c.remove(best)
        print('  %s / %s: %d identical, %d reworded, %d only in tavern-manager, %d only here' % (repo, sec, len(same), len(reworded), len(a), len(c)))
        for x, y in reworded: print('    ~ %s' % x[:70])
        for x in a: print('    - %s' % x[:70])
        for x in c: print('    + %s' % x[:70])
EOF
