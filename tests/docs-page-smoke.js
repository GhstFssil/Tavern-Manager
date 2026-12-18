// Docs smoke test: signed out and user accounts are turned away (the service is never asked); a dev account opens
// the Docs button on the landing, sees four repo tabs, the branches with their doc counts, a doc grouped by folder,
// switches to a Nightly branch's sweep report, keeps the doc across a branch switch, opens one from the address,
// and doc text is shown as text (no HTML). The SQL files box lists each repo's newest release SQL (changed or not)
// and downloads and copies it. The Sweep logs tab lists the summaries by night, newest first, with how each ended; its
// Running now button shows the sweep going now (task list, last message, steps, a quiet one warned) and closes again.
// The Sweeps tab lists each sweep by repo with its last run, branch over next and message, and opens its log. The
// Trends tab draws the health HUD, the readout, nightly totals (usage against its goal, contributions), docs scores, own vs
// stat scores and backlog counts with goal lines, with hover values and tables. The Forecast tab projects the next week at
// the interval dial. The
// Publish button previews (version, branches, SQL, parked entries, Poly Runner's changelog), handles a 409 with a fresh
// preview, a conflict and nothing to publish, and sends the edited changelog. The Dials tab shows each repo's dials, steps
// them, blocks a bad value, sends only the changes (no upper limit, any on edits), reloads on a 409 and after a save. Mocked Supabase and docs service; 390px and 1280px.
// Run from the repo root: node tests/docs-page-smoke.js .
const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
const { serve, ok, done, json, openPage } = require('./page-mock.js');
const root = process.argv[2] || '.';

async function setup(b, w, who) {
  const { p, errs } = await openPage(b, w, who, { acceptDownloads: true, permissions: ['clipboard-read', 'clipboard-write'] });
  const puts = [], api = [], pubs = [], dialPuts = [];
  let paused = null;
  const dials = { 'bsh-companion': [{ name: 'backlog', value: 2, what: 'BACKLOG.md items a backlog night builds, at most' }, { name: 'questions', value: 5, what: 'questions for <b>Ricky</b>, about (a guide, not a limit)' }, { name: 'edits:tests', value: 3, what: 'tests the test sweep changes a night, at most' }],
    'tavern-manager': [{ name: 'backlog', value: 2, what: 'items, at most' }, { name: 'edits:perf-etc', value: 'any', what: 'changes, at most' }, { name: 'interval', value: 75, what: 'minutes between slots' }, { name: 'questions', value: 5, what: 'questions, about' }], 'poly-runner': [{ name: 'backlog', value: 4, what: 'items, at most' }] };
  const files = { main: ['BACKLOG.md', 'HANDOFF.md', 'docs/notes.md'], next: ['BACKLOG.md', 'HANDOFF.md'], 'Nightly-backlog': ['HANDOFF.md', 'sweep-reports/2026-12-11-backlog.md'] };
  await p.route('**/api/backlog/**', rt => { const q = rt.request(), u = new URL(q.url());
    api.push(q.method() + ' ' + u.pathname + u.search);
    if (q.headers().authorization !== 'Bearer tok-dev') return json(rt, { error: 'dev only' }, 403);
    if (u.pathname.endsWith('/repos')) return json(rt, { repos: ['lifebrained', 'bsh-companion', 'tavern-manager', 'poly-runner'] });
    if (u.pathname.endsWith('/sql')) return json(rt, { files: [
      { repo: 'bsh-companion', file: 'campaigns.sql', tag: 'v7.1', date: '2026-12-12T01:20:59Z', size: 9, previous: 'v7', changed: true },
      { repo: 'lifebrained', file: 'supabase-setup.sql', tag: 'v7', date: null, size: 9, previous: 'v6', changed: false }] });
    if (u.pathname.endsWith('/logs')) return json(rt, { logs: [
      { name: '2026-12-12-tavern-manager-backlog.md', date: '2026-12-12', repo: 'tavern-manager', sweep: 'backlog', started: '2026-12-12 03:40', ended: '03:40 (0 min)', status: 'exited with code 1', ok: false, size: 9 },
      { name: '2026-12-12-poly-runner-bugs.md', date: '2026-12-12', repo: 'poly-runner', sweep: 'bugs in the code', started: '2026-12-12 01:29', ended: '02:08 (39 min)', status: 'finished', ok: true, size: 9 },
      { name: '2026-12-11-tavern-manager-docs.md', date: '2026-12-11', repo: 'tavern-manager', sweep: 'docs benchmark', started: '2026-12-11 18:11', ended: '18:15', status: 'finished', ok: true, size: 9 }] });
    if (u.pathname.endsWith('/logs/running')) return json(rt, { running: { name: '2026-12-13-poly-runner-bugs.log', repo: 'poly-runner', tag: 'bugs',
      sweep: 'bugs in the code', started: '2026-12-13 01:29', last: '2026-12-13 01:50', minutes: 33, idle: 12, tools: 41,
      message: 'Fixing the <b>jump</b> bug.', steps: [{ at: '2026-12-13 01:50', what: 'Bash: Run the tests' }, { at: '2026-12-13 01:49', what: 'Edit site/game.js' }],
      todos: [{ text: 'Find bugs', status: 'completed' }, { text: 'Fix the jump bug', status: 'in_progress' }, { text: 'Report', status: 'pending' }] } });
    if (u.pathname.endsWith('/sweeps')) return json(rt, { running: { name: '2026-12-13-poly-runner-bugs.log', repo: 'poly-runner', tag: 'bugs', sweep: 'bugs in the code',
      started: '2026-12-13 01:29', minutes: 33, idle: 0, tools: 41, message: 'Fixing it.', steps: [], todos: [] }, sweeps: [
      { key: 'poly-bugs', repo: 'poly-runner', tag: 'bugs', name: 'bugs in the code', file: 'SWEEP-BUGS.md', running: true,
        last: { name: '2026-12-12-poly-runner-bugs.md', date: '2026-12-12', started: '2026-12-12 01:29', ended: '02:08 (39 min)', status: 'finished', ok: true },
        message: 'Fixed <i>two</i> bugs.', runs: [{ date: '2026-12-12', minutes: 39, ok: true }], avg_minutes: 39,
        branch: { name: 'Nightly-bugs', base: 'next', ahead: 2, commits: ['abc1234 2026-12-12 Fix jump', 'def5678 2026-12-11 Fix fall'], reports: ['sweep-reports/2026-12-12-bugs.md'] } },
      { key: 'tavern-backlog', repo: 'tavern-manager', tag: 'backlog', name: 'backlog', file: 'SWEEP-BACKLOG.md', running: false,
        last: { name: '2026-12-12-tavern-manager-backlog.md', date: '2026-12-12', started: '2026-12-12 03:40', ended: '03:40 (0 min)', status: 'exited with code 1', ok: false },
        message: 'Stopped.', runs: [{ date: '2026-12-12', minutes: 0, ok: false }], avg_minutes: 0, branch: null },
      { key: 'tavern-docs', repo: 'tavern-manager', tag: 'docs', name: 'docs benchmark', file: 'SWEEP-DOCS.md', running: false, last: null, message: null, runs: [], avg_minutes: null, branch: null }],
      cycle: { next: '2026-12-13 06:45', interval: 45, done: ['poly-bugs'], docs: '2026-12-13', last: null },
      credits: { on: true, until: 1797606000, week_reset: 1797606000, week_usd: 3.5, today_usd: 1, runs: 5, cap: 0 },
      pause: paused,
      day: { date: '2026-12-13', rows: [{ at: '00:00', state: 'failed', repo: 'tavern-manager', name: 'backlog', why: null },
        { at: '01:29', state: 'running', repo: 'poly-runner', name: 'bugs in the code', why: null },
        { at: '13:30', state: 'idle', repo: null, name: null, why: 'the 13:30 <b>reboot</b>' },
        { at: '23:15', state: 'planned', repo: 'tavern-manager', name: 'docs benchmark', why: null }] } });
    if (u.pathname.endsWith('/pause')) { paused = JSON.parse(q.postData()).paused ? { at: '2026-12-16 12:00', until: null } : null; return json(rt, { pause: paused }); }
    const dm = u.pathname.match(/\/dials\/([a-z-]+)$/);
    if (dm) { const r = dm[1]; if (!dials[r]) return json(rt, { error: 'This repo has no SWEEP-DIALS.md on main.' }, 404);
      if (q.method() === 'PUT') { const body = JSON.parse(q.postData()); dialPuts.push([r, body]);
        if (dialPuts.length === 1) { dials[r][0].value = 3; return json(rt, { error: 'changed', repo: r, commit: 'b'.repeat(40), dials: dials[r] }, 409); }
        dials[r].forEach(d => { if (d.name in body.values) d.value = body.values[d.name]; }); return json(rt, { commit: 'c'.repeat(40) }); }
      return json(rt, { repo: r, commit: (dialPuts.length ? 'b' : 'a').repeat(40), dials: dials[r] }); }
    if (u.pathname.endsWith('/trends')) return json(rt, { commit: 'a'.repeat(40),
      docs: { columns: ['Night', 'Lifebrained', 'Tavern', 'Worst problem tonight'], rows: [['2026-12-11', '7/8', '5/8', 'x'], ['2026-12-12', '8/9', '6/9', '<b>y</b>']] },
      sweeps: { columns: ['Night', 'Sweep', 'Ended', 'Own', 'Min', 'Turns', 'Tokens k', 'Out k', 'Cost $', 'Commits', 'Files', 'Lines', 'Impact', 'Stat'],
        rows: [['2026-12-11', 'poly-runner bugs', 'ok', '78', '39', '57', '4320', '26', '2.09', '5', '7', '107', '2', 80],
               ['2026-12-12', 'poly-runner bugs', 'ok', '80', '30', '50', '4000', '20', '1.50', '3', '5', '90', '2', 80],
               ['2026-12-12', 'tavern-manager docs', 'ok', '76', '8', '36', '2766', '32', '1.99', '3', '5', '133', '?', null]],
        summary: { columns: ['Sweep', 'Nights', 'Own', 'Stat'], rows: [['poly-runner bugs', '2', '79', '80'], ['All (night totals; scores and impact: means)', '2', '78', '80']] },
        nights: [{ Night: '2026-12-11', Sweeps: 1, Own: 78, Stat: 80, Gap: -2, Min: 39, Turns: 57, 'Tokens k': 4320, 'Cost $': 2.09, Commits: 5, Lines: 107, Impact: 2 },
                 { Night: '2026-12-12', Sweeps: 2, Own: 78, Stat: 80, Gap: -2, Min: 38, Turns: 86, 'Tokens k': 6766, 'Cost $': 3.49, Commits: 6, Lines: 223, Impact: 2 }] },
      backlog: { columns: ['Night', 'Repo', 'Questions', 'Items', 'Q added', 'Q removed', 'Items added', 'Items removed'],
        rows: [['2026-12-11', 'tavern-manager', '0', '21', '0', '0', '2', '0'], ['2026-12-12', 'tavern-manager', '8', '14', '8', '0', '0', '6']],
        summary: { columns: ['Repo', 'Nights', 'Questions'], rows: [['tavern-manager', '2', '4'], ['All (night totals)', '2', '4']] } },
      progress: { columns: ['Night', 'Repo', 'Completed', 'Answered', 'Built', 'Added', 'Asked', 'Resolved', 'Own'],
        rows: [['2026-12-11', 'tavern-manager', '2', '8', '-', '-', '-', '-', '-'], ['2026-12-12', 'tavern-manager', '6', '3', '2', '1', '2', '0', '2']],
        summary: { columns: ['Repo', 'Nights', 'Completed', 'Completed last', 'Answered', 'Answered last', 'Contributions', 'Contributions last', 'Own', 'Own last'],
          rows: [['tavern-manager', '2', '4.0', '6', '5.5', '3', '-', '7', '-', '2'], ['All (night totals)', '2', '4.0', '6', '5.5', '3', '-', '7', '-', '2']] } },
      usage: { columns: ['Day', 'Sweeps', 'Sweeps %', 'Other use %', 'Week at end %'], rows: [['2026-12-11', '1', '1', '-', '5'], ['2026-12-12', '13', '20', '13', '30']], goal: 12,
        cycles: { columns: ['Cycle', 'Last run', 'Sweeps', 'Hours', 'Sweeps %', 'Other use %', 'Week at end %'],
          rows: [['2026-12-13 00:45', '2026-12-13 08:15', '12', '9.0', '7', '3', '40'], ['2026-12-13 09:45 (so far)', '2026-12-13 12:00', '4', '-', '2', '1', '43']] } },
      health: [{ key: 'usage', name: 'Usage toward 12% a night', status: 'away', now: 20, target: 12, text: 'Last night the sweeps used 20% of the week (goal 12%).', dial: 'efficiency' },
        { key: 'items', name: 'Open items toward a night\'s work', status: 'toward', now: 14, target: 4, text: '14 open items; the sweeps complete about 4.0 a night.', dial: 'output' },
        { key: 'questions', name: 'Open questions toward open items', status: 'on', now: 8, target: 14, text: '8 against 14.', dial: null },
        { key: 'contributions', name: 'Contributions trending up', status: 'new', now: 7, target: null, text: '7 contributions last night.', dial: null }] });
    const pb = /\/publish\/([a-z-]+)$/.exec(u.pathname);
    if (pb) {
      const body = JSON.parse(q.postData() || '{}'), st = { main: 'a'.repeat(40), next: 'b'.repeat(40) };
      if (!u.searchParams.get('dry')) { pubs.push([pb[1], body]); if (pubs.length === 1) return json(rt, { error: 'A branch moved since the preview.', state: st }, 409); }
      if (pb[1] === 'lifebrained') return json(rt, { error: 'Merging next into main conflicts (app.js).', conflict: { merge: 'next into main', files: ['app.js'] } }, 409);
      if (pb[1] === 'tavern-manager') return json(rt, { repo: pb[1], state: st, branches: [], nothing: true, sweep_running: false });
      const poly = pb[1] === 'poly-runner';
      return json(rt, { repo: pb[1], state: st, nothing: false, sweep_running: poly, commit: 'c'.repeat(40), pushed: !u.searchParams.get('dry') || undefined,
        branches: [{ name: 'next', commits: ['abc1234 Feature <b>x</b>'], release: true }, { name: 'Nightly-backlog', commits: ['def5678 Fix', 'aaa1111 Fix two'], release: true }],
        version: poly ? { from: '218.1', to: '219', kind: 'whole' } : { from: '8', to: '9', kind: 'whole' },
        backlog: ['[x] (C261212) backlog: built one'], sql: poly ? [] : ['supabase/campaigns.sql'],
        changelog: poly ? 'Version 219\n## Changed\n- Feature x\n' : null,
        tests: poly ? null : { waiting: 1, running: 0, failed: [{ branch: 'Nightly-backlog', tests: ['roster.js'] }] } });
    }
    if (u.pathname.endsWith('/logs/file')) return json(rt, { name: u.searchParams.get('name'), text: 'log ' + u.searchParams.get('name') + '\n<i>x</i>' });
    const sq = /\/sql\/([a-z-]+)$/.exec(u.pathname);
    if (sq) return json(rt, { repo: sq[1], file: 'x.sql', tag: 'v7', text: 'select 1; -- ' + sq[1] });
    const m = /\/docs\/([a-z-]+)(\/file)?$/.exec(u.pathname); if (!m) return json(rt, { error: 'no' }, 404);
    if (!m[2]) return json(rt, { repo: m[1], branches: Object.keys(files).map((n, i) => ({ name: n, commit: String(i + 1).repeat(40), files: files[n].map(f => ({ path: f, size: 10 })) })) });
    const br = u.searchParams.get('branch'), path = u.searchParams.get('path');
    if (!files[br] || !files[br].includes(path)) return json(rt, { error: 'No such file on that branch.' }, 404);
    return json(rt, { repo: m[1], branch: br, commit: 'f'.repeat(40), path, text: m[1] + ' ' + br + ' ' + path + '\n<b>not bold</b>' }); });
  return { p, errs, api, pubs, dialPuts };
}

(async () => {
  const srv = await serve(root), base = srv.base;
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    let t = await setup(b, w, null);
    await t.p.goto(base + 'docs.html'); await t.p.waitForSelector('.bl-stop:has-text("Sign in")');
    ok(t.api.length === 0, w + 'px signed out: turned away, service not asked');
    await t.p.close();
    t = await setup(b, w, 'pat');
    await t.p.goto(base + 'docs.html'); await t.p.waitForSelector('.bl-stop:has-text("dev accounts only")');
    ok(t.api.length === 0, w + 'px user account: turned away');
    await t.p.goto(base); await t.p.click('.acct-chip');
    ok(await t.p.locator('a[href="docs.html"], a[href="sweeps.html"]').count() === 0, w + 'px user account: no Docs or Sweeps/Trends button on the landing');
    await t.p.close();

    t = await setup(b, w, 'dev'); const p = t.p;
    await p.goto(base); await p.waitForSelector('.acct-dev'); await p.click('.acct-chip');
    ok(await p.locator('a[href="docs.html"]').count() === 1, w + 'px dev: Docs button on the landing');
    await p.click('a[href="docs.html"]'); await p.waitForSelector('.dc-text');
    ok((await p.locator('.bl-tab').allTextContents()).join('|') === 'Tavern|Poly Runner|Bloodsoup Hell|Lifebrained', w + 'px dev: the four repo tabs in order, no sweep tabs');
    ok(await p.locator('#dc-live-btn').isHidden(), w + 'px dev: no Running now button on a repo tab');
    ok((await p.locator('#dc-branch option').allTextContents()).join('|') === 'main (3)|next (2)|Nightly-backlog (2)', w + 'px dev: branches with doc counts');
    ok(await p.locator('#dc-file optgroup[label="docs/"]').count() === 1, w + 'px dev: docs grouped by folder');
    ok((await p.textContent('.dc-text')) === 'tavern-manager main HANDOFF.md\n<b>not bold</b>' && await p.locator('.dc-text b').count() === 0, w + 'px dev: HANDOFF.md first, shown as text');
    await p.selectOption('#dc-branch', 'Nightly-backlog'); await p.waitForSelector('.dc-text:has-text("Nightly-backlog HANDOFF.md")');
    ok(true, w + 'px dev: branch switch keeps the doc');
    await p.selectOption('#dc-file', 'sweep-reports/2026-12-11-backlog.md'); await p.waitForSelector('.dc-text:has-text("sweep-reports/2026-12-11-backlog.md")');
    ok(decodeURIComponent(new URL(p.url()).hash) === '#tavern-manager|Nightly-backlog|sweep-reports/2026-12-11-backlog.md', w + 'px dev: a sweep report, kept in the address');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-docs-390.png', fullPage: true });
    await p.goto(base); await p.goto(base + 'docs.html#poly-runner|next|BACKLOG.md'); await p.waitForSelector('.dc-text:has-text("poly-runner next BACKLOG.md")');
    ok((await p.textContent('.bl-tab.on')) === 'Poly Runner', w + 'px dev: opens the doc named in the address');
    await p.click('.bl-tab[data-repo=lifebrained]'); await p.waitForSelector('.dc-text:has-text("lifebrained main HANDOFF.md")');
    ok(true, w + 'px dev: another repo opens on main');
    ok(await p.locator('#dc-sql').isVisible() && (await p.textContent('#dc-sql summary')).includes('Bloodsoup Hell changed'), w + 'px dev: SQL box, says what changed');
    await p.click('#dc-sql summary');
    const rows = await p.locator('#dc-sql-list li').allTextContents();
    ok(rows.length === 2 && rows[0].includes('campaigns.sql, v7.1 (2026-12-12), changed since v7') && rows[1].includes('same as v6'), w + 'px dev: SQL rows ' + rows.join('|'));
    const [dl] = await Promise.all([p.waitForEvent('download'), p.click('#dc-sql-list li[data-repo=bsh-companion] .dc-sql-dl')]);
    ok(dl.suggestedFilename() === 'campaigns-v7.1.sql' && fs.readFileSync(await dl.path(), 'utf8') === 'select 1; -- bsh-companion', w + 'px dev: SQL download');
    await p.click('#dc-sql-list li[data-repo=lifebrained] .dc-sql-cp'); await p.waitForSelector('#bl-msg:has-text("Copied")');
    ok((await p.evaluate(() => navigator.clipboard.readText())) === 'select 1; -- lifebrained', w + 'px dev: SQL copy');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-docs-sql-390.png' });
    await p.goto(base); await p.goto(base + 'docs.html#~sweeps'); await p.waitForSelector('.dc-sweep');
    ok(new URL(p.url()).pathname.endsWith('/sweeps.html') && decodeURIComponent(new URL(p.url()).hash) === '#~sweeps', w + 'px dev: an old docs.html sweeps address opens the Sweeps/Trends page');
    await p.goto(base); await p.waitForSelector('.acct-dev'); await p.click('.acct-chip');
    ok(await p.locator('a[href="sweeps.html"]').count() === 1, w + 'px dev: Sweeps/Trends button on the landing');
    await p.click('a[href="sweeps.html"]'); await p.waitForSelector('.dc-text:has-text("log 2026-12-12-tavern-manager-backlog.md")');
    ok((await p.locator('.bl-tab').allTextContents()).join('|') === 'Sweep logs|Sweeps|Trends|Forecast|Dials' && (await p.textContent('h1')) === 'Sweeps/Trends'
      && await p.locator('#dc-sql').count() === 0 && await p.locator('#dc-pub-btn').isHidden(), w + 'px dev: Sweeps/Trends page: its five tabs, Sweep logs first, no SQL box or Publish');
    ok(await p.locator('#dc-branch-lab').isHidden() && (await p.textContent('#dc-file-name')) === 'Log', w + 'px dev: logs: newest opens, no branch menu');
    ok((await p.locator('#dc-file optgroup').evaluateAll(g => g.map(x => x.label + ':' + x.children.length))).join('|') === '2026-12-12:2|2026-12-11:1'
      && (await p.textContent('#dc-file option')) === 'Tavern: backlog, exited with code 1', w + 'px dev: logs grouped by night, with how each ended');
    ok(await p.locator('.dc-log-meta.warn').count() === 1 && (await p.textContent('.dc-log-meta')).includes('Started 03:40') && await p.locator('.dc-text i').count() === 0, w + 'px dev: logs: a failed run stands out, text as text');
    await p.selectOption('#dc-file', '2026-12-11-tavern-manager-docs.md'); await p.waitForSelector('.dc-text:has-text("2026-12-11-tavern-manager-docs.md")');
    ok(await p.locator('.dc-log-meta.warn').count() === 0 && decodeURIComponent(new URL(p.url()).hash) === '#~logs||2026-12-11-tavern-manager-docs.md', w + 'px dev: logs: another night, kept in the address');
    await p.reload(); await p.waitForSelector('.dc-text:has-text("2026-12-11-tavern-manager-docs.md")');
    ok((await p.textContent('.bl-tab.on')) === 'Sweep logs', w + 'px dev: logs: opens the log named in the address');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-logs-390.png' });
    await p.click('#dc-live-btn'); await p.waitForSelector('#dc-live .dc-live-what');
    ok((await p.textContent('#dc-live .dc-live-what')) === 'Poly Runner: bugs in the code sweep' && (await p.textContent('.dc-live-meta')).includes('33 min in, last activity 12 min ago, 41 tool calls')
      && await p.locator('.dc-live-meta.warn').count() === 1, w + 'px dev: running now: which sweep, how long, a quiet one warned');
    ok((await p.locator('.dc-live-todos li').allTextContents()).join('|') === '\u2713 Find bugs|\u25B6 Fix the jump bug|\u00B7 Report'
      && await p.locator('.dc-live-todos .dc-todo-in_progress').count() === 1, w + 'px dev: running now: its task list');
    ok((await p.textContent('.dc-live-msg')) === 'Fixing the <b>jump</b> bug.' && await p.locator('.dc-live-msg b').count() === 0
      && (await p.locator('.dc-live-steps li').allTextContents()).join('|') === '01:50 Bash: Run the tests|01:49 Edit site/game.js', w + 'px dev: running now: last message as text, steps');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-live-390.png', fullPage: true });
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: running now: no sideways scroll');
    await p.click('#dc-live-btn');
    ok(await p.locator('#dc-live').isHidden() && (await p.getAttribute('#dc-live-btn', 'aria-expanded')) === 'false', w + 'px dev: running now closes');
    await p.click('#dc-live-btn'); await p.waitForSelector('#dc-live .dc-live-what');
    await p.click('.bl-tab[data-repo="~sweeps"]'); await p.waitForSelector('.dc-sweep');
    ok(await p.locator('#dc-live').isHidden() && await p.locator('#dc-pick').isHidden(), w + 'px dev: sweeps: running panel closed, no menus');
    ok((await p.locator('.dc-sweeps h2').allTextContents()).join('|') === 'Poly Runner|Tavern' && await p.locator('.dc-sweep').count() === 3
      && (await p.textContent('.dc-sweeps-live .dc-live-what')) === 'Poly Runner: bugs in the code sweep', w + 'px dev: sweeps: by repo, running one on top');
    ok((await p.textContent('.dc-day h2')) === 'Today, 2026-12-13' && (await p.locator('.dc-day-row').allInnerTexts()).map(t => t.replace(/\s+/g, ' ').trim()).join('|')
      === '00:00 Tavern: backlog did not finish|01:29 Poly Runner: bugs in the code running now|13:30 the 13:30 <b>reboot</b> no sweep|23:15 Tavern: docs benchmark planned', w + 'px dev: sweeps: today\'s interval map');
    ok((await p.textContent('#bl-msg')) === 'Read-only, in run order. The sweep cycle: a slot every 45 min (the interval dial, Dials tab); next slot 06:45. This round so far: 1 sweep.', w + 'px dev: sweeps: the cycle\'s next slot ' + await p.textContent('#bl-msg'));
    ok((await p.textContent('.dc-credits')) === 'Usage credits (sweeps only, estimated): $3.50 this week, $1.00 today; cap $0 a week (the credits dial). On credits until Fri 9:00 AM: the sweeps wait until then.', w + 'px dev: sweeps: usage credits ' + await p.textContent('.dc-credits'));
    await p.click('.dc-pause-btn'); await p.waitForSelector('text=Resume sweeps');
    ok((await p.textContent('.dc-pause p')) === 'Sweeps are paused. A sweep already running finishes.' && (await p.textContent('#bl-msg')).endsWith('paused.'), w + 'px dev: sweeps: pause button pauses');
    await p.click('.dc-pause-btn'); await p.waitForSelector('text=Pause sweeps');
    ok((await p.textContent('.dc-pause p')) === 'Sweeps are on: the cycle starts one each slot.', w + 'px dev: sweeps: resume button resumes');
    const bug = p.locator('.dc-sweep[data-key=poly-bugs]');
    ok(await bug.locator('.dc-badge').count() === 1 && (await bug.locator('.dc-sweep-last').textContent()) === 'Last run 2026-12-12, 01:29 to 02:08 (39 min), finished.'
      && (await bug.locator('.dc-sweep-runs').textContent()) === 'About 39 min a run over the last 1 run.'
      && (await bug.locator('.dc-sweep-branch summary').textContent()) === 'Nightly-bugs: 2 commits over next, 1 unmerged report', w + 'px dev: sweeps: last run, minutes, branch');
    ok(await p.locator('.dc-sweep[data-key=tavern-backlog] .dc-sweep-last.warn').count() === 1 && (await p.textContent('.dc-sweep[data-key=tavern-docs] .dc-sweep-last')) === 'No run yet.'
      && await p.locator('.dc-sweep[data-key=tavern-docs] .dc-sweep-log').count() === 0, w + 'px dev: sweeps: a failed run stands out, a sweep never run');
    await bug.locator('.dc-sweep-msg summary').click();
    ok((await bug.locator('.dc-sweep-msg pre').textContent()) === 'Fixed <i>two</i> bugs.' && await bug.locator('.dc-sweep-msg i').count() === 0, w + 'px dev: sweeps: message as text');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: sweeps: no sideways scroll');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-sweeps-390.png', fullPage: true });
    ok(decodeURIComponent(new URL(p.url()).hash) === '#~sweeps', w + 'px dev: sweeps: kept in the address');
    await p.reload(); await p.waitForSelector('.dc-sweep');
    ok((await p.textContent('.bl-tab.on')) === 'Sweeps', w + 'px dev: sweeps: opens from the address');
    await p.click('.dc-sweep[data-key=poly-bugs] .dc-sweep-log'); await p.waitForSelector('.dc-text:has-text("log 2026-12-12-poly-runner-bugs.md")');
    ok((await p.textContent('.bl-tab.on')) === 'Sweep logs' && await p.locator('#dc-live-btn').isVisible(), w + 'px dev: sweeps: opens a sweep\'s log');
    await p.click('.bl-tab[data-repo="~trends"]'); await p.waitForSelector('.tr-chart');
    ok((await p.locator('.tr-sec h2').allTextContents()).join('|') === 'Efficiency health|Readout|Every night|Usage|Docs scores|Sweeps|Backlogs' && await p.locator('#dc-pick').isHidden(), w + 'px dev: trends: seven sections, no menus');
    ok((await p.locator('.tr-hud-status').allTextContents()).join('|') === 'Drifting|Heading there|On track|One night so far'
      && (await p.locator('.tr-hud-card.bad .tr-hud-dial').textContent()).startsWith('Turn toward efficiency') && await p.locator('.tr-hud-card.good').count() === 2
      && (await p.textContent('.tr-hud-sum')) === 'Overall: the checks pull both ways; hold the dials.', w + 'px dev: trends: health HUD, a word for each status, which way to turn');
    ok((await p.locator('.tr-tile-num').allTextContents()).join('|') === '4.0|5.5|6|3|-|7|-|2' && (await p.locator('.tr-readout tbody td').first().textContent()) === 'Tavern',
      w + 'px dev: trends: readout tiles for all repos and a row per repo');
    ok(await p.locator('.tr-sec').nth(2).locator('.tr-chart').count() === 5 && await p.locator('.tr-sec').nth(4).locator('.tr-chart').count() === 2
      && await p.locator('.tr-sec').nth(5).locator('.tr-chart').count() === 2 && await p.locator('.tr-sec').nth(6).locator('.tr-chart').count() === 2, w + 'px dev: trends: a chart per total, project, sweep and backlog');
    ok((await p.locator('.tr-sec').nth(3).locator('.tr-title').allTextContents()).join('|') === 'Usage per day (% of the weekly limit)|Usage per cycle (% of the weekly limit)|Hours per cycle'
      && (await p.locator('.tr-sec').nth(3).locator('.tr-numbers summary').allTextContents()).join('|') === 'Per day|Per cycle', w + 'px dev: trends: usage per day and per cycle, charts and tables');
    ok((await p.locator('.tr-sec').nth(4).locator('.tr-title').allTextContents()).join('|') === 'Lifebrained: 8/9 (was 7/8)|Tavern: 6/9 (was 5/8)', w + 'px dev: trends: docs titles with the change');
    ok((await p.locator('.tr-sec').nth(5).locator('.tr-title').allTextContents()).join('|') === 'Poly Runner: bugs|Tavern: docs' && await p.locator('.tr-sec').nth(5).locator('.tr-legend-item').count() === 2,
      w + 'px dev: trends: sweeps named, legend for own and stat');
    ok((await p.locator('.tr-sec').nth(6).locator('.tr-title').allTextContents()).join('|') === 'All repos: 8 questions, 14 items|Tavern: 8 questions, 14 items' && (await p.locator('.tr-sec').nth(6).locator('.tr-note').nth(1).textContent()).includes('questions +8 -0, items +0 -6')
      && (await p.locator('.tr-sec').nth(6).locator('.tr-note').nth(0).textContent()) === 'Goal: about 4.0 items' && await p.locator('.tr-sec').nth(6).locator('path[stroke-dasharray]').count() === 2,
      w + 'px dev: trends: backlog counts and last run');
    const cost = p.locator('.tr-sec').nth(2).locator('.tr-chart').nth(0); await cost.scrollIntoViewIfNeeded(); const cb = await cost.locator('svg').boundingBox();
    await p.mouse.move(cb.x + cb.width - 15, cb.y + cb.height / 2);
    ok(await cost.locator('.tr-tip').isVisible() && (await cost.locator('.tr-tip').textContent()) === '2026-12-123.49 cost', w + 'px dev: trends: hover shows the night and value');
    await p.mouse.move(0, 0);
    ok(await cost.locator('.tr-tip').isHidden(), w + 'px dev: trends: tooltip goes on leave');
    await p.locator('.tr-sec').nth(5).locator('.tr-chart').nth(0).focus();
    ok((await p.locator('.tr-sec').nth(5).locator('.tr-tip').first().textContent()).includes('80 own score') , w + 'px dev: trends: focus shows the last night');
    await p.keyboard.press('ArrowLeft');
    ok((await p.locator('.tr-sec').nth(5).locator('.tr-tip').first().textContent()).startsWith('2026-12-1178 own score'), w + 'px dev: trends: arrow keys move');
    await p.locator('.tr-sec').nth(4).locator('.tr-numbers summary').click();
    ok(await p.locator('.tr-sec').nth(4).locator('.tr-table tbody tr').count() === 2 && await p.locator('.tr-table b').count() === 0, w + 'px dev: trends: numbers as a table, text as text');
    for (const sm of await p.locator('.tr-numbers summary').all()) { if (!(await sm.evaluate(e => e.parentElement.open))) await sm.click(); }
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: trends: no sideways scroll, tables open');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-trends-390.png', fullPage: true });
    if (w === 1280) await p.screenshot({ path: require('os').tmpdir() + '/tavern-trends-1280.png', fullPage: true });
    ok(decodeURIComponent(new URL(p.url()).hash) === '#~trends', w + 'px dev: trends: kept in the address');
    await p.reload(); await p.waitForSelector('.tr-chart');
    ok((await p.textContent('.bl-tab.on')) === 'Trends', w + 'px dev: trends: opens from the address');
    // Forecast: the week ahead at the interval dial (75 min here: 19 runs), from the finished days
    await p.click('.bl-tab[data-repo="~forecast"]'); await p.waitForSelector('.tr-tile');
    const tiles = (await p.locator('.tr-tile').allTextContents()).join('|');
    // 21% over 14 runs = 1.5% a run, x 19 = 28.5% a day; items: +1 added, -3 removed x (19 runs / 7) a night, floor 0
    ok(tiles.startsWith("199.5%Sweeps' usage, the week|28.5%Sweeps' usage a day (goal 12%)|290.5%All usage") && tiles.includes('0Open items in a week')
      && (await p.textContent('.bl-sec .bl-note')).includes('75 min: about 19 runs a day'), w + 'px dev: forecast: week and day usage at the interval dial, backlog ahead');
    // 12% a day holds 8 runs of 1.5%: the first 5-minute step with 8 runs or fewer is 160 min
    ok((await p.textContent('.tr-suggest')) === 'Suggested dial for the 12% a day goal: interval 160 min (about 8 runs, 12.0% a day). Set it on the Dials tab.', w + 'px dev: forecast: the interval that meets the usage goal');
    // per repo: 14 open items against 4 completed a night (build more), 8 open questions against 14 items (ask more)
    ok((await p.locator('.tr-repo-dial').allTextContents()).join('|') === 'Tavern: backlog 2 \u2192 3 (14 open items, about 4.0 completed a night); questions 5 \u2192 6 (8 open questions, 14 open items).', w + 'px dev: forecast: each repo\'s backlog and questions dials from the health checks');
    // the other ways: stepped down, held at 1, held within the checks' tolerance
    const other = await p.evaluate(() => {
      const box = document.createElement('div'), rows = [['2026-12-12', 'a', '12', '1'], ['2026-12-12', 'b', '9', '8']];
      window.TavernTrends.forecast(box, { backlog: { rows }, progress: { rows: [['2026-12-12', 'a', '6'], ['2026-12-12', 'b', '7']] } }, null, '2026-12-13',
        { a: [{ name: 'backlog', value: 4 }, { name: 'questions', value: 1 }], b: [{ name: 'backlog', value: 2 }, { name: 'questions', value: 5 }], c: null });
      return [...box.querySelectorAll('.tr-repo-dial')].map(e => e.textContent);
    });
    ok(other.join('|') === 'a: backlog 4 \u2192 3 (1 open items, about 6.0 completed a night); questions 1, hold (12 open questions, 1 open items).|b: backlog 2, hold (8 open items, about 7.0 completed a night); questions 5, hold (9 open questions, 8 open items).', w + 'px dev: forecast: dials stepped down, held at 1 and held on target');
    ok(await p.locator('.tr-chart').count() === 3 && await p.locator('.tr-table tbody tr').count() === 7 && await p.locator('#dc-pick').isHidden()
      && decodeURIComponent(new URL(p.url()).hash) === '#~forecast' && await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: forecast: three charts, seven days, kept in the address, no sideways scroll');
    // Dials: a card per repo, steppers, a guide note on questions, any on edits only, 409 reloads the card
    await p.click('.bl-tab[data-repo="~dials"]'); await p.waitForSelector('.dc-dials-sec');
    const card = p.locator('.dc-dials-sec[data-repo=bsh-companion]');
    ok((await p.locator('.dc-dials-sec h2').allTextContents()).join('|') === 'Tavern|Poly Runner|Bloodsoup Hell|Lifebrained'
      && (await p.locator('.dc-dials-sec[data-repo=lifebrained]').textContent()).includes('No SWEEP-DIALS.md') && await card.locator('b').count() === 0, w + 'px dev: dials: a card per repo, a missing file said, text as text');
    ok(await card.locator('.dc-dial-any').count() === 1 && (await p.inputValue('#dial-tavern-manager-edits-perf-etc')) === 'any'
      && (await card.locator('.dc-dial').nth(1).locator('.dc-dial-hint').textContent()).includes('a guide, not a limit') && await card.locator('.dc-dial-save').isDisabled(), w + 'px dev: dials: values, any on edits only, questions a guide, nothing to save');
    await card.getByRole('button', { name: 'Raise questions' }).click(); await card.getByRole('button', { name: 'Raise questions' }).click();
    ok((await p.inputValue('#dial-bsh-companion-questions')) === '7' && await card.locator('.dc-dial-save').isEnabled() && (await card.locator('.dc-dial-msg').textContent()) === 'Not saved yet.', w + 'px dev: dials: + raises, save on');
    await p.fill('#dial-bsh-companion-backlog', 'lots');
    ok(await card.locator('.dc-dial-save').isDisabled() && (await card.locator('.dc-dial-msg').textContent()).includes('backlog dial takes a whole number'), w + 'px dev: dials: a bad value blocks saving');
    await p.fill('#dial-bsh-companion-backlog', '2'); await p.fill('#dial-bsh-companion-questions', '250'); await card.locator('.dc-dial-any').click();
    await card.locator('.dc-dial-save').click(); await card.locator('.bl-note.warn:has-text("nothing was saved")').waitFor();
    ok(t.dialPuts.length === 1 && JSON.stringify(t.dialPuts[0][1]) === JSON.stringify({ base: 'a'.repeat(40), values: { questions: 250, 'edits:tests': 'any' } })
      && (await p.inputValue('#dial-bsh-companion-backlog')) === '3' && (await p.inputValue('#dial-bsh-companion-questions')) === '5', w + 'px dev: dials: only changes sent, no upper limit, 409 reloads the latest');
    await card.getByRole('button', { name: 'Lower backlog' }).click(); await card.locator('.dc-dial-save').click(); await card.locator('.bl-note:has-text("Saved to main")').waitFor();
    ok(t.dialPuts.length === 2 && JSON.stringify(t.dialPuts[1][1]) === JSON.stringify({ base: 'b'.repeat(40), values: { backlog: 2 } }) && (await p.inputValue('#dial-bsh-companion-backlog')) === '2', w + 'px dev: dials: saved, card reloaded');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth) && decodeURIComponent(new URL(p.url()).hash) === '#~dials', w + 'px dev: dials: no sideways scroll, kept in the address');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-dials-390.png', fullPage: true });
    if (w === 1280) await p.screenshot({ path: require('os').tmpdir() + '/tavern-dials-1280.png', fullPage: true });
    await p.reload(); await p.waitForSelector('.dc-dials-sec');
    ok((await p.textContent('.bl-tab.on')) === 'Dials', w + 'px dev: dials: opens from the address');
    await p.goto(base); await p.goto(base + 'docs.html#bsh-companion'); await p.waitForSelector('.dc-text:has-text("bsh-companion main HANDOFF.md")');
    ok(await p.locator('#dc-branch-lab').isVisible() && (await p.textContent('#dc-file-name')) === 'Doc', w + 'px dev: back to a repo, branch menu back');
    // Publish: a preview first, then the real one with the preview's state; 409 shows a fresh preview
    ok(await p.locator('#dc-pub-btn').isVisible(), w + 'px dev: publish: button on a repo tab');
    await p.click('#dc-pub-btn'); await p.waitForSelector('.dc-pub-ver');
    ok((await p.textContent('.dc-pub-ver')).startsWith('Version 8 \u2192 9') && (await p.locator('.dc-pub-branches > li').count()) === 2
      && (await p.textContent('.dc-pub-branches')).includes('Nightly-backlog: 2 commits, makes a release') && await p.locator('.dc-pub b').count() === 0, w + 'px dev: publish: preview, version and branches, text as text');
    ok((await p.textContent('.dc-pub-sql')).includes('re-run supabase/campaigns.sql') && (await p.textContent('.dc-pub-backlog summary')).startsWith('Deletes 1 parked BACKLOG entry')
      && await p.locator('.dc-pub-changelog').count() === 0 && await p.locator('.dc-pub-sweep').count() === 0, w + 'px dev: publish: SQL, parked entries, no changelog outside Poly Runner');
    ok((await p.textContent('.dc-pub-tests')) === 'Tests: 1 commit waiting to be tested; Nightly-backlog failed roster.js. You can still publish.' && await p.locator('.dc-pub-do').isVisible(),
      w + 'px dev: publish: the test watcher warns and does not block');
    ok(t.pubs.length === 0 && t.api.some(a => a === 'POST /api/backlog/publish/bsh-companion?dry=1'), w + 'px dev: publish: the preview is a dry run');
    await p.click('.dc-pub-do'); await p.waitForSelector('.dc-pub .bl-note.warn:has-text("Something moved")');
    ok(t.pubs.length === 1 && t.pubs[0][1].state.main === 'a'.repeat(40) && await p.locator('.dc-pub-do').isVisible(), w + 'px dev: publish: 409 shows a fresh preview');
    await p.click('.dc-pub-do'); await p.waitForSelector('.dc-pub-done');
    ok((await p.textContent('.dc-pub-done')).includes('version 9') && (await p.textContent('.dc-pub-done')).includes('re-run supabase/campaigns.sql') && t.pubs.length === 2, w + 'px dev: publish: published, SQL reminder');
    await p.click('.dc-pub-cancel'); ok(await p.locator('#dc-pub').isHidden(), w + 'px dev: publish: closes');
    await p.click('.bl-tab[data-repo=poly-runner]'); await p.waitForSelector('.dc-text:has-text("poly-runner main")');
    await p.click('#dc-pub-btn'); await p.waitForSelector('.dc-pub-changelog');
    ok((await p.inputValue('.dc-pub-changelog')) === 'Version 219\n## Changed\n- Feature x\n' && await p.locator('.dc-pub-sweep').isVisible(), w + 'px dev: publish: Poly Runner changelog draft, sweep running warned');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: publish: no sideways scroll');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-publish-390.png', fullPage: true });
    await p.fill('.dc-pub-changelog', 'Edited\n## Fixed\n- Thing\n'); await p.click('.dc-pub-do'); await p.waitForSelector('.dc-pub-done');
    ok(t.pubs[2][0] === 'poly-runner' && t.pubs[2][1].changelog === 'Edited\n## Fixed\n- Thing\n', w + 'px dev: publish: the edited changelog is sent');
    await p.click('.bl-tab[data-repo=lifebrained]'); await p.waitForSelector('.dc-text:has-text("lifebrained main")');
    ok(await p.locator('#dc-pub').isHidden(), w + 'px dev: publish: closed on another tab');
    await p.click('#dc-pub-btn'); await p.waitForSelector('.dc-pub-err');
    ok((await p.textContent('#dc-pub')).includes('Conflict in next into main: app.js') && await p.locator('.dc-pub-do').count() === 0, w + 'px dev: publish: a conflict, no publish button');
    await p.click('.bl-tab[data-repo=tavern-manager]'); await p.waitForSelector('.dc-text:has-text("tavern-manager main")');
    await p.click('#dc-pub-btn'); await p.waitForSelector('.dc-pub-nothing');
    ok(await p.locator('.dc-pub-do').count() === 0, w + 'px dev: publish: nothing to publish');
    ok(!t.api.some(a => !a.startsWith('GET ') && !a.startsWith('POST /api/backlog/publish/') && !a.startsWith('PUT /api/backlog/dials/') && a !== 'PUT /api/backlog/pause'), w + 'px dev: only GET, except Publish, Dials and Pause');
    ok(await p.evaluate(() => document.documentElement.scrollWidth <= window.innerWidth), w + 'px dev: no sideways scroll');
    ok(t.errs.filter(e => !/40[0349]|Failed to load resource/.test(e)).length === 0, w + 'px dev: no console errors ' + t.errs.join('|'));
    await p.close();
  }
  await b.close(); srv.close();
  done();
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
