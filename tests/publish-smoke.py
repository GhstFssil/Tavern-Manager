#!/usr/bin/env python3
"""Test for tools/backlog-service/publish.py (the Docs page's Publish button), on sandbox bare repos in a temp
folder: only next, only nightlies, both, docs-only, tests-only, a conflict, a moved branch (409), BSH's and
Portent's sw.js CACHE, Poly Runner's label and CHANGELOG, parked BACKLOG entries, SQL flagged, HANDOFF noted. Touches nothing in /srv.
Usage: python3 tests/publish-smoke.py [repo root]
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools', 'backlog-service'))
import publish  # noqa: E402

NOW = datetime(2026, 12, 13, 10, 5)
passed = failed = 0
ENV = dict(os.environ, GIT_AUTHOR_NAME='T', GIT_AUTHOR_EMAIL='t@x', GIT_COMMITTER_NAME='T', GIT_COMMITTER_EMAIL='t@x')
for k in ('GIT_DIR', 'GIT_WORK_TREE', 'GIT_INDEX_FILE'):
    ENV.pop(k, None)


def check(name, ok, detail=''):
    global passed, failed
    if ok:
        passed += 1
        print('PASS', name)
    else:
        failed += 1
        print('FAIL', name, detail)


def sh(*args, cwd=None):
    return subprocess.run(args, cwd=cwd, check=True, capture_output=True, text=True, env=ENV).stdout.strip()


BACKLOG = '# Backlog\n\n## Bugs\n- [ ] (R261211) open bug\n\n## Built on Nightly-backlog (not yet published)\n' \
          '- [x] (C261212) backlog: built one\n  - A (Ricky): yes\n- [x] (C261212) backlog: built two\n\n## Watch\n- keep\n'


class Repo:
    def __init__(self, tmp, name, files):
        self.name, self.bare, self.work = name, os.path.join(tmp, name + '.git'), os.path.join(tmp, name)
        sh('git', 'init', '-q', '--bare', '-b', 'main', self.bare)
        sh('git', 'clone', '-q', self.bare, self.work)
        base = {'HISTORY.md': '# History\n- 2026-12-01 10:00 | main | start\n', 'BACKLOG.md': BACKLOG,
                '.gitattributes': 'HISTORY.md merge=union\n', 'README.md': 'demo\n'}
        base.update(files)
        self.commit('start', base)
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
            if path == 'HISTORY.md':
                text = open(full).read() + text if os.path.exists(full) else text
            with open(full, 'w') as f:
                f.write(text)
        sh('git', 'add', '-A', cwd=self.work)
        sh('git', 'commit', '-q', '-m', msg, cwd=self.work)
        if branch:
            sh('git', 'push', '-q', 'origin', branch, cwd=self.work)

    def show(self, ref, path):
        p = subprocess.run(['git', '--git-dir', self.bare, 'show', '%s:%s' % (ref, path)], capture_output=True, text=True)
        return p.stdout if p.returncode == 0 else None

    def rev(self, ref):
        return sh('git', '--git-dir', self.bare, 'rev-parse', ref)


def preview(r):
    return publish.run(r.name, r.bare, 'ricky', NOW)


def go(r, p, changelog=None):
    return publish.run(r.name, r.bare, 'ricky', NOW, expect=p['state'], changelog=changelog, push=True)


def err(fn):
    try:
        fn()
    except publish.PublishError as e:
        return e
    return None


def main():
    tmp = tempfile.mkdtemp(prefix='publish-test-')
    try:
        # pure helpers
        check('bump: whole', publish.bumped('11.2', True, 1) == '12' and publish.bumped('11', True, 0) == '12')
        check('bump: decimals per branch', publish.bumped('11', False, 2) == '11.2' and publish.bumped('7.1', False, 1) == '7.2')
        t, gone = publish.drop_parked(BACKLOG)
        check('parked: entries gone, heading and other sections kept', gone == ['[x] (C261212) backlog: built one', '[x] (C261212) backlog: built two']
              and '## Built on Nightly-backlog (not yet published)\n\n## Watch\n- keep' in t and '- [ ] (R261211) open bug' in t, t)
        check('changelog: parse and continue lines', publish.parse_changelog('Title\n## Fixed\n- a\n  more\n- b\n## Faster\n- c\n')
              == ('Title', [['Fixed', ['a more', 'b']], ['Faster', ['c']]]))
        check('changelog: no items refused', err(lambda: publish.parse_changelog('Title only\n')) is not None)
        hand = '# Handoff\nLast updated 2026-12-01 10:00 (old).\n## Done\n- first\n- second\n## Next steps\n'
        one = publish.note_publish(hand, NOW, 'version 2', 'next; cache x-v2')
        two = publish.note_publish(one, NOW, 'version 3', 'next, Nightly-backlog')
        check('handoff: date line and first Done bullet, no new line', 'Last updated 2026-12-13 10:05 (version 2 published' in one
              and '- first Latest publish (Publish button): 2026-12-13 10:05, version 2 (next; cache x-v2).\n- second' in one
              and one.count('\n') == hand.count('\n'), one)
        check('handoff: the next publish replaces the note', two.count('Latest publish') == 1 and 'version 3 (next, Nightly-backlog).' in two
              and 'x-v2' not in two, two)
        check('handoff: a Done with no bullet gets one', '## Done\n- Latest publish' in publish.note_publish('## Done\n## Next\n', NOW, 'version 2', 'next'))

        # landing: only next makes a release -> whole number; nightlies untouched
        r = Repo(tmp, 'tavern-manager', {'app.js': "const APP_VERSION = '11';\n"})
        r.commit('Feature on next', {'index.html': '<p>new</p>\n', 'HISTORY.md': '- n | next | feature\n'}, 'next')
        p = preview(r)
        check('next only: preview whole bump', p['version'] == {'from': '11', 'to': '12', 'kind': 'whole'}
              and [b['name'] for b in p['branches']] == ['next'] and p['branches'][0]['release'], p)
        check('preview pushes nothing', r.rev('main') == p['state']['main'] and 'pushed' not in p)
        main0 = r.rev('main')
        out = go(r, p)
        check('next only: pushed, version 12', out.get('pushed') and "'12'" in r.show('main', 'app.js') and r.rev('main') != main0)
        check('next only: next fast-forwarded to main', r.rev('next') == r.rev('main'))
        h = r.show('main', 'HISTORY.md')
        check('next only: HISTORY keeps both lines, adds the publish line', '| next | feature' in h and
              "| v12 | Published with the Docs page's Publish button (ricky): next; version 11 to 12; no SQL change" in h, h)
        check('next only: no nightlies, parked entries stay', '- [x] (C261212) backlog: built one' in r.show('main', 'BACKLOG.md'))
        check('nothing left: preview says so', preview(r)['nothing'])

        # nightlies only (two make a release, one docs-only) -> two decimals; parked entries deleted
        r.commit('Nightly fix', {'app.js': "const APP_VERSION = '12';\nfix();\n", 'HISTORY.md': '- b | Nightly-backlog | fix\n'}, 'Nightly-backlog')
        r.commit('Perf', {'style.css': 'a{}\n'}, 'Nightly-perf-etc')
        r.commit('Report', {'sweep-reports/x.md': 'report\n'}, 'Nightly-tests')
        p = preview(r)
        check('nightlies: two decimals, docs-only branch counted no release', p['version'] == {'from': '12', 'to': '12.2', 'kind': 'decimal'}
              and {b['name']: b['release'] for b in p['branches']} == {'Nightly-backlog': True, 'Nightly-perf-etc': True, 'Nightly-tests': False}, p)
        check('nightlies: preview lists the parked entries', len(p['backlog']) == 2, p['backlog'])
        nb = r.rev('Nightly-backlog')
        go(r, p)
        bl = r.show('main', 'BACKLOG.md')
        check('nightlies: published 12.2, parked deleted', "'12.2'" in r.show('main', 'app.js') and 'built one' not in bl and 'open bug' in bl, bl)
        check('nightlies: Nightly-* left alone, merged with --no-ff', r.rev('Nightly-backlog') == nb and
              sh('git', '--git-dir', r.bare, 'merge-base', '--is-ancestor', nb, 'main') == '' and
              'Publish: merge Nightly-backlog into main' in sh('git', '--git-dir', r.bare, 'log', '--format=%s', 'main'))

        # both together -> whole number only
        r.commit('More', {'index.html': '<p>more</p>\n'}, 'next')
        r.commit('Another fix', {'style.css': 'b{}\n'}, 'Nightly-perf-etc')
        p = preview(r)
        check('both: whole number only', p['version'] == {'from': '12.2', 'to': '13', 'kind': 'whole'}, p['version'])

        # moved since the preview -> 409, nothing pushed
        main1 = r.rev('main')
        r.commit('Sneaky', {'tests/t.js': '1\n'}, 'next')
        e = err(lambda: go(r, p))
        check('moved: 409 with the new state', e and e.status == 409 and e.extra['state']['next'] == r.rev('next') and r.rev('main') == main1, e and e.message)
        go(r, preview(r))
        check('both: published 13', "'13'" in r.show('main', 'app.js'))

        # docs-only and tests-only -> no bump, still published
        r.commit('Docs', {'ARCHITECTURE.md': 'x\n'}, 'next')
        p = preview(r)
        check('docs only: no bump', p['version'] == {'from': '13', 'to': '13', 'kind': 'none'}, p['version'])
        go(r, p)
        r.commit('Tests', {'tests/a.js': '2\n', 'tools/x.py': '3\n'}, 'next')
        p = preview(r)
        go(r, p)
        check('tests only: no bump, merged, HISTORY says no release', p['version']['kind'] == 'none' and "'13'" in r.show('main', 'app.js')
              and r.show('main', 'tools/x.py') == '3\n' and 'no release (version stays 13)' in r.show('main', 'HISTORY.md'))

        # conflict: stops, nothing pushed
        r.commit('A', {'style.css': 'next{}\n'}, 'next')
        r.commit('B', {'style.css': 'nightly{}\n'}, 'Nightly-perf-etc')
        main2 = r.rev('main')
        e = err(lambda: preview(r))
        check('conflict: named, nothing pushed', e and e.status == 409 and e.extra['conflict'] == {'merge': 'next into main', 'files': ['style.css']}
              and r.rev('main') == main2, e and (e.message, e.extra))

        # BSH: CACHE counts up, SQL flagged
        b = Repo(tmp, 'bsh-companion', {'app.js': "  const APP_VERSION = '8';\n", 'sw.js': "const CACHE = 'bloodsoup-v68';\n",
                                         'supabase/campaigns.sql': 'a;\n',
                                         'HANDOFF.md': '# Handoff\nLast updated 2026-12-01 (x).\n## Done\n- did\n'})
        b.commit('Rules', {'rules.js': '1\n', 'supabase/campaigns.sql': 'b;\n'}, 'Nightly-backlog')
        p = preview(b)
        check('bsh: SQL flagged', p['sql'] == ['supabase/campaigns.sql'], p['sql'])
        go(b, p)
        check('bsh: 8.1, cache bloodsoup-v69', "'8.1'" in b.show('main', 'app.js') and "'bloodsoup-v69'" in b.show('main', 'sw.js'))
        check('bsh: HANDOFF gives the new version and cache', 'version 8.1 (Nightly-backlog; cache bloodsoup-v69).' in b.show('main', 'HANDOFF.md')
              and b.show('next', 'HANDOFF.md') == b.show('main', 'HANDOFF.md'), b.show('main', 'HANDOFF.md'))
        check('bsh: HISTORY says re-run', 'SQL changed, re-run: supabase/campaigns.sql' in b.show('main', 'HISTORY.md'))

        # Lifebrained's spacing; Portent: CACHE follows the version
        lb = Repo(tmp, 'lifebrained', {'app.js': "var APP_VERSION='8';\n", 'sw.js': "const CACHE = 'lifebrained-v10';\n"})
        lb.commit('X', {'x.js': '1\n'}, 'next')
        go(lb, preview(lb))
        check('lifebrained: 9, cache v11', "APP_VERSION='9'" in lb.show('main', 'app.js') and "'lifebrained-v11'" in lb.show('main', 'sw.js'))
        pc = Repo(tmp, 'portent-companion', {'app.js': "  const APP_VERSION = '1';\n", 'sw.js': "const CACHE = 'portent-v1';\n"})
        pc.commit('X', {'x.js': '1\n'}, 'Nightly-backlog')
        go(pc, preview(pc))
        check('portent: 1.1, cache portent-v1.1', "'1.1'" in pc.show('main', 'app.js') and "'portent-v1.1'" in pc.show('main', 'sw.js'))

        # Poly Runner: label, CHANGELOG drafted from the subjects (editable), rebuilt; src-only change is no release
        build = ('import json\nb=open("src/ui/page-body.html").read()\nc=json.load(open("src/data/changelog.json"))\n'
                 'open("poly-runner.html","w").write(b+json.dumps(c[0])+open("src/game.js").read())\n')
        cl = [{'v': 'v218.1', 'd': 'Dec 11, 2026', 't': 'Old', 'g': [['Fixed', ['old']]]}]
        pr = Repo(tmp, 'poly-runner', {'src/ui/page-body.html': '<div class="ver">v218.1</div>\n', 'src/game.js': 'g1\n',
                                        'src/data/changelog.json': json.dumps(cl, indent=2) + '\n', 'tools/build.py': build,
                                        'poly-runner.html': 'old\n'})
        pr.commit('Wind fix', {'src/game.js': 'g2\n', 'poly-runner.html': 'built g2\n'}, 'Nightly-backlog')
        pr.commit('Mob fix', {'src/mobs.js': 'm\n', 'poly-runner.html': 'built g2 m\n'}, 'Nightly-perf-etc')
        p = preview(pr)
        check('poly: two decimals, draft from the subjects', p['version']['to'] == '218.3' and
              p['changelog'] == 'Nightly fixes\n## Changed\n- Wind fix\n- Mob fix\n', p)
        go(pr, p, changelog='Nightly fixes: wind\n## Fixed\n- The wind is fixed.\n')
        c = json.loads(pr.show('main', 'src/data/changelog.json'))
        html = pr.show('main', 'poly-runner.html')
        check('poly: label, edited CHANGELOG entry on top, rebuilt', 'v218.3' in pr.show('main', 'src/ui/page-body.html') and
              c[0] == {'v': 'v218.3', 'd': 'Dec 13, 2026', 't': 'Nightly fixes: wind', 'g': [['Fixed', ['The wind is fixed.']]]}
              and c[1]['v'] == 'v218.1' and 'v218.3' in html and 'g2' in html, (c[:1], html))
        # a session already wrote the next version's entry: it is the draft, and it is replaced (not doubled)
        cl2 = json.loads(pr.show('main', 'src/data/changelog.json'))
        cl2.insert(0, {'v': 'v219', 'd': 'Dec 12, 2026', 't': 'Big one', 'g': [['New', ['A thing.']]]})
        pr.commit('Feature', {'src/game.js': 'g3\n', 'poly-runner.html': 'x\n', 'src/data/changelog.json': json.dumps(cl2, indent=2) + '\n'}, 'next')
        p = preview(pr)
        check('poly: a pending entry is the draft', p['version']['to'] == '219' and p['changelog'] == 'Big one\n## New\n- A thing.\n', p)
        go(pr, p)
        c = json.loads(pr.show('main', 'src/data/changelog.json'))
        check('poly: pending entry dated and kept once', c[0]['v'] == 'v219' and c[0]['d'] == 'Dec 13, 2026' and c[1]['v'] == 'v218.3', c[:2])
        pr.commit('Docs and src only', {'src/notes.js': 'n\n'}, 'next')
        check('poly: a change outside its release paths makes no release', preview(pr)['version']['kind'] == 'none')
        # the test watcher's view (tools/server/test-watcher): waiting, running, failed; docs-only commits count for nothing
        t2 = os.path.join(tmp, 't2'); os.makedirs(t2)
        tr = Repo(t2, 'tavern-manager', {'app.js': "const APP_VERSION = '11';\n"})
        state_file = os.path.join(tmp, 'tests-state.json')
        publish.TESTS_STATE = state_file
        tr.commit('A', {'x.js': '1\n'}, 'Nightly-backlog')
        a = tr.rev('Nightly-backlog')
        tr.commit('B', {'x.js': '2\n'}, 'Nightly-backlog')
        b = tr.rev('Nightly-backlog')
        tr.commit('C', {'y.js': '1\n'}, 'Nightly-perf-etc')
        c = tr.rev('Nightly-perf-etc')
        tr.commit('Notes', {'NOTES.md': 'n\n'}, 'Nightly-perf-etc')
        check('tests: None when the watcher has not run here', preview(tr)['tests'] is None)
        with open(state_file, 'w') as f:
            json.dump({'repos': {'tavern-manager': {'commits': {a: {'status': 'passed'}, b: {'status': 'running'}}}}}, f)
        t = preview(tr)['tests']
        check('tests: one running, one waiting (the docs-only commit counts for nothing), none failed',
              t == {'waiting': 1, 'running': 1, 'failed': []}, t)
        with open(state_file, 'w') as f:
            json.dump({'repos': {'tavern-manager': {'commits': {a: {'status': 'failed', 'failed': ['roster.js']},
                       b: {'status': 'failed', 'failed': ['roster.js', 'sql.mjs']}, c: {'status': 'passed'}}}}}, f)
        t = preview(tr)['tests']
        check('tests: failures grouped by branch, a failure never blocks the publish',
              t == {'waiting': 0, 'running': 0, 'failed': [{'branch': 'Nightly-backlog', 'tests': ['roster.js', 'sql.mjs']}]}
              and go(tr, preview(tr))['pushed'], t)
    finally:
        print('%d passed, %d failed' % (passed, failed))
        if failed:
            print('sandbox kept: ' + tmp)
        else:
            shutil.rmtree(tmp, ignore_errors=True)
    sys.exit(1 if failed else 0)


if __name__ == '__main__':
    main()
