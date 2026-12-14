// Backlog editor smoke test (C2): signed out and user accounts are turned away; a dev account adds, edits, ticks,
// moves and deletes entries, undoes one, saves (exact text checked), then saves through a 409. Landing shows the
// Backlog button to devs only. Mocked Supabase and backlog service; 390px and 1280px.
// Run from the repo root: node tests/backlog-page-smoke.js .
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2] || '.';
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.woff2':'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
let n = 0, fails = 0; const ok = (c, m) => { n++; console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const FIXTURE = '# Backlog\nIntro line.\n\n## Bugs\n- [ ] (R261201) first bug\n- [ ] (R261202) second bug\n  more about it\n\n## Ideas\nSome text under Ideas.\n- [x] (C261203) done idea\n\n## Watch (untested)\n';
const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: '2-digit', month: '2-digit', day: '2-digit' }).format(new Date()).replace(/-/g, '');
const user = id => ({ id, aud: 'authenticated', role: 'authenticated', email: id + '@x.test', user_metadata: {}, app_metadata: {}, created_at: '2026-01-01T00:00:00Z' });
const session = id => JSON.stringify({ access_token: 'tok-' + id, token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600, refresh_token: 'r', user: user(id) });

async function setup(b, w, who) {
  const p = await b.newPage({ viewport: { width: w, height: 844 } }); const errs = [], puts = [], api = [];
  p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
  p.on('dialog', d => d.accept());
  await p.route('**/config.js', async rt => { const r = await rt.fetch(); let s = await r.text();
    s = s.replace(/tavernUrl: '[^']*'/, "tavernUrl: 'https://mock.supabase.co'").replace(/tavernKey: '[^']*'/, "tavernKey: 'sb_publishable_test'"); rt.fulfill({ response: r, body: s }); });
  if (who) await p.addInitScript(s => localStorage.setItem('sb-mock-auth-token', s), session(who));
  const json = (rt, o, st) => rt.fulfill({ status: st || 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify(o) });
  await p.route('https://mock.supabase.co/**', rt => { const u = rt.request().url(), tok = (rt.request().headers().authorization || '').slice(7);
    if (rt.request().method() === 'OPTIONS') return rt.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
    if (u.includes('/rest/v1/profiles')) return json(rt, { username: tok.slice(4), name: '' });
    if (u.includes('/rpc/is_dev')) return json(rt, tok === 'tok-dev');
    if (u.includes('/auth/v1/user')) return json(rt, user(tok.slice(4)));
    return json(rt, {}, 404); });
  const store = { 'tavern-manager': { commit: 'a'.repeat(40), text: FIXTURE } };
  ['poly-runner', 'bsh-companion', 'lifebrained'].forEach((r, i) => store[r] = { commit: String(i + 1).repeat(40), text: '# Backlog\n\n## Bugs\n- [ ] (R261201) ' + r + ' bug\n' });
  await p.route('**/api/backlog/**', rt => { const q = rt.request(), u = new URL(q.url()), name = u.pathname.split('/').pop();
    api.push(q.method() + ' ' + u.pathname);
    if (q.headers().authorization !== 'Bearer tok-dev') return json(rt, { error: 'dev only' }, 403);
    if (name === 'repos') return json(rt, { repos: ['lifebrained', 'bsh-companion', 'tavern-manager', 'poly-runner'] });
    const s = store[name]; if (!s) return json(rt, { error: 'No such repo.' }, 404);
    if (q.method() === 'GET') return json(rt, { repo: name, commit: s.commit, text: s.text });
    const body = JSON.parse(q.postData()); puts.push(body);
    if (body.base !== s.commit) return json(rt, { error: 'changed', commit: s.commit, text: s.text }, 409);
    s.text = body.text; s.commit = (Number.parseInt(s.commit[0], 16) + 1).toString(16).repeat(40);
    return json(rt, { commit: s.commit }); });
  return { p, errs, puts, api, store };
}

(async () => {
  await new Promise(r => srv.listen(0, r)); const base = 'http://localhost:' + srv.address().port + '/';
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    // signed out, then a user account
    let t = await setup(b, w, null);
    await t.p.goto(base + 'backlog.html'); await t.p.waitForSelector('.bl-stop:has-text("Sign in")');
    ok(t.api.length === 0, w + 'px signed out: turned away, service not asked');
    await t.p.close();
    t = await setup(b, w, 'pat');
    await t.p.goto(base + 'backlog.html'); await t.p.waitForSelector('.bl-stop:has-text("dev accounts only")');
    ok(t.api.length === 0, w + 'px user account: turned away');
    await t.p.goto(base); await t.p.click('.acct-chip');
    ok(await t.p.locator('a[href="backlog.html"]').count() === 0, w + 'px user account: no Backlog button on the landing');
    await t.p.close();

    // dev
    t = await setup(b, w, 'dev'); const p = t.p;
    await p.goto(base); await p.waitForSelector('.acct-dev'); await p.click('.acct-chip');
    ok(await p.locator('a[href="backlog.html"]').count() === 1, w + 'px dev: Backlog button on the landing');
    await p.click('a[href="backlog.html"]'); await p.waitForSelector('.bl-entry');
    ok((await p.locator('.bl-tab').allTextContents()).join('|') === 'Tavern|Poly Runner|Bloodsoup Hell|Lifebrained', w + 'px dev: four tabs in order');
    ok((await p.locator('.bl-sec h2').allTextContents()).join('|') === 'Bugs|Ideas|Watch (untested)', w + 'px dev: sections');
    ok(await p.locator('.bl-entry').count() === 3 && await p.locator('.bl-note').count() === 1, w + 'px dev: entries and notes');
    ok((await p.locator('.bl-entry .bl-text').nth(1).textContent()) === '(R261202) second bug\nmore about it', w + 'px dev: continuation line shown');

    // add to Watch, with the stamp filled in
    await p.locator('.bl-sec').nth(2).locator('.bl-add').click();
    ok((await p.inputValue('.bl-edit textarea')) === '(R' + today + ') ', w + 'px dev: new entry starts with (R' + today + ')');
    await p.fill('.bl-edit textarea', '(R' + today + ') watch this');
    await p.click('.bl-edit button[type=submit]');
    // only the section an edit touches is drawn again
    await p.evaluate(() => document.querySelectorAll('#bl-body .bl-sec').forEach(x => { x.dataset.kept = '1'; }));
    await p.locator('.bl-entry').first().locator('[aria-label="Move down"]').click();
    ok((await p.evaluate(() => [...document.querySelectorAll('#bl-body .bl-sec')].map(x => x.dataset.kept || '0').join(''))) === '011'
       && (await p.locator('.bl-entry .bl-text').first().textContent()).startsWith('(R261202)'), w + 'px dev: an edit redraws only its section');
    await p.click('#bl-undo');
    // edit the first bug
    await p.locator('.bl-entry .bl-text').first().click();
    await p.fill('.bl-edit textarea', '(R261201) first bug, reworded');
    await p.click('.bl-edit button[type=submit]');
    // tick the second bug, move it up, delete the done idea, move the first bug (now second) to Ideas, then undo that move
    await p.locator('.bl-entry').nth(1).locator('.bl-check').check();
    await p.locator('.bl-entry').nth(1).locator('[aria-label="Move up"]').click();
    await p.locator('.bl-entry').filter({ hasText: 'done idea' }).locator('[aria-label="Delete"]').click();
    await p.locator('.bl-entry').filter({ hasText: 'reworded' }).locator('.bl-to').selectOption('## Ideas');
    ok((await p.textContent('#bl-count')) === '6 unsaved changes', w + 'px dev: six changes counted');
    ok((await p.textContent('.bl-tab.on')).endsWith('*'), w + 'px dev: tab marked unsaved');
    await p.click('#bl-undo');
    ok((await p.textContent('#bl-count')) === '5 unsaved changes', w + 'px dev: undo');
    // a change on another tab stays there
    await p.click('.bl-tab[data-repo=lifebrained]'); await p.waitForSelector('.bl-entry:has-text("lifebrained bug")');
    ok(await p.isHidden('#bl-bar'), w + 'px dev: other tab has no changes');
    await p.click('.bl-tab[data-repo=tavern-manager]'); await p.waitForSelector('#bl-bar:not([hidden])');
    ok((await p.textContent('#bl-count')) === '5 unsaved changes', w + 'px dev: changes kept across tabs');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-backlog-390.png', fullPage: true });
    await p.fill('#bl-summary', 'tidy the bugs');
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("Saved")');
    const want = '# Backlog\nIntro line.\n\n## Bugs\n- [x] (R261202) second bug\n  more about it\n- [ ] (R261201) first bug, reworded\n\n## Ideas\nSome text under Ideas.\n\n## Watch (untested)\n- [ ] (R' + today + ') watch this\n';
    ok(t.puts.length === 1 && t.puts[0].text === want && t.puts[0].summary === 'tidy the bugs' && t.puts[0].base === 'a'.repeat(40), w + 'px dev: saved text exact ' + JSON.stringify(t.puts[0] && t.puts[0].text));
    ok(await p.isHidden('#bl-bar'), w + 'px dev: bar gone after save');

    // 409: someone saves elsewhere; one of our edits still fits, one does not
    t.store['tavern-manager'] = { commit: 'c'.repeat(40), text: want.replace('## Ideas\n', '## Ideas\n- [ ] (R261210) from elsewhere\n').replace('watch this', 'watch this (edited elsewhere)') };
    await p.locator('.bl-entry').filter({ hasText: 'reworded' }).locator('[aria-label="Delete"]').click();
    await p.locator('.bl-entry').filter({ hasText: 'watch this' }).locator('[aria-label="Delete"]').click();
    ok((await p.inputValue('#bl-summary')) === 'deleted 2 entries', w + 'px dev: summary filled in');
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("Someone else")');
    ok(/1 could not be/.test(await p.textContent('#bl-msg')), w + 'px dev: 409 says one change no longer fits');
    ok(await p.locator('.bl-entry:has-text("from elsewhere")').count() === 1 && await p.locator('.bl-entry:has-text("reworded")').count() === 0
       && await p.locator('.bl-entry:has-text("edited elsewhere")').count() === 1, w + 'px dev: latest copy shown with the kept change');
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("Saved")');
    const last = t.puts[t.puts.length - 1];
    ok(last.base === 'c'.repeat(40) && last.text.includes('from elsewhere') && !last.text.includes('reworded') && last.text.includes('edited elsewhere'), w + 'px dev: saved on top of the latest');
    ok(t.errs.filter(e => !/40[0349]|Failed to load resource/.test(e)).length === 0, w + 'px dev: no console errors ' + t.errs.join('|'));
    await p.close();
  }
  await b.close(); srv.close();
  console.log(n - fails + '/' + n + ' passed'); process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
