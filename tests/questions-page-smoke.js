// Nightly Sweep Questions smoke test: signed out and user accounts are turned away; a dev account sees each repo's
// open questions (tab counts, ticked entries hidden, a saved answer prefilled), answers one, takes the Rec on another,
// saves (exact text checked), then saves through a 409. Landing shows the button to devs only. Mocked Supabase and
// backlog service; 390px and 1280px. Run from the repo root: node tests/questions-page-smoke.js .
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2] || '.';
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.woff2':'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
let n = 0, fails = 0; const ok = (c, m) => { n++; console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };

const FIXTURE = '# Backlog\n\n## Bugs\n- [ ] (R261201) a bug\n\n## Nightly Sweep Questions\n- [ ] (C261211) backlog: Winded; Q: does the first turn count?; Rec: yes, it counts (85%); app.js start_turn; asked 2026-12-12\n- [ ] (C261212) perf-etc: Efficiency: read only the slice\'s files; Q: make it?; Rec: yes (90%); SWEEP-PERF-ETC.md, Slices\n- [ ] (C261210) tests: already answered; Q: keep it?; Rec: no (60%); tests/x.js\n  - A (Ricky, 2026-12-11): keep it\n  - Needs a session (2026-12-12): it changes the server\n- [x] (C261209) perf-etc: Efficiency: old idea; Q: make it?; Rec: yes (70%); declined 2026-12-10\n\n## Watch (untested)\n';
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

const day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());

(async () => {
  await new Promise(r => srv.listen(0, r)); const base = 'http://localhost:' + srv.address().port + '/';
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    let t = await setup(b, w, null);
    await t.p.goto(base + 'questions.html'); await t.p.waitForSelector('.bl-stop:has-text("Sign in")');
    ok(t.api.length === 0, w + 'px signed out: turned away, service not asked');
    await t.p.close();
    t = await setup(b, w, 'pat');
    await t.p.goto(base + 'questions.html'); await t.p.waitForSelector('.bl-stop:has-text("dev accounts only")');
    ok(t.api.length === 0, w + 'px user account: turned away');
    await t.p.goto(base); await t.p.click('.acct-chip');
    ok(await t.p.locator('a[href="questions.html"]').count() === 0, w + 'px user account: no questions button on the landing');
    await t.p.close();

    t = await setup(b, w, 'dev'); const p = t.p;
    await p.goto(base); await p.waitForSelector('.acct-dev'); await p.click('.acct-chip');
    ok(await p.locator('a[href="questions.html"]').count() === 1, w + 'px dev: Nightly Sweep Questions button on the landing');
    await p.click('a[href="questions.html"]'); await p.waitForSelector('.q-card');
    ok((await p.locator('.bl-tab').allTextContents()).join('|') === 'Tavern (3)|Poly Runner (0)|Bloodsoup Hell (0)|Lifebrained (0)', w + 'px dev: four tabs with counts ' + (await p.locator('.bl-tab').allTextContents()).join('|'));
    ok(await p.locator('.q-card').count() === 3, w + 'px dev: three open questions (ticked one hidden)');
    ok((await p.locator('.q-card').first().locator('.q-q').textContent()) === 'does the first turn count?'
       && (await p.locator('.q-card').first().locator('.q-rec').textContent()) === 'Rec: yes, it counts (85%)', w + 'px dev: question and Rec shown');
    ok(await p.locator('.q-card.eff').count() === 1, w + 'px dev: efficiency entry marked');
    ok((await p.locator('.q-card').nth(2).locator('textarea').inputValue()) === 'keep it', w + 'px dev: saved answer prefilled');
    ok(await p.locator('.q-card.session').count() === 1 && (await p.locator('.q-card.session .q-session').textContent()) === 'Needs a session you start: it changes the server'
       && (await p.textContent('.q-sessions')).startsWith('1 answer needs a session you start') && await p.locator('.q-card.session .q-where').count() === 1, w + 'px dev: an answer no sweep can do is marked and counted');
    await p.click('.bl-tab[data-repo=lifebrained]'); await p.waitForSelector('.bl-stop:has-text("No open questions")');
    ok(true, w + 'px dev: a backlog with no section says so');
    await p.click('.bl-tab[data-repo=tavern-manager]'); await p.waitForSelector('.q-card');
    await p.locator('.q-card').first().locator('textarea').fill('Yes, the first\nturn counts.');
    await p.locator('.q-card').nth(1).locator('.q-take').click();
    ok((await p.locator('.q-card').nth(1).locator('textarea').inputValue()) === 'yes', w + 'px dev: Take the Rec fills its answer');
    ok((await p.textContent('#bl-count')) === '2 answers to save' && (await p.textContent('.bl-tab.on')).endsWith('*'), w + 'px dev: two answers counted, tab marked');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-questions-390.png', fullPage: true });
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("Saved")');
    const want = FIXTURE.replace("asked 2026-12-12\n", "asked 2026-12-12\n  - A (Ricky, " + day + "): Yes, the first turn counts.\n")
      .replace("Slices\n", "Slices\n  - A (Ricky, " + day + "): yes\n");
    ok(t.puts.length === 1 && t.puts[0].text === want && t.puts[0].base === 'a'.repeat(40) && t.puts[0].summary === 'Nightly Sweep Questions: 2 answers',
       w + 'px dev: saved text exact ' + JSON.stringify(t.puts[0] && t.puts[0].text));
    ok(await p.isHidden('#bl-bar') && await p.locator('.q-card.answered').count() === 3, w + 'px dev: after save, all three answered');

    // 409: a sweep rewrote one question meanwhile
    t.store['tavern-manager'] = { commit: 'c'.repeat(40), text: want.replace('keep it?', 'keep it, reworded?') };
    await p.locator('.q-card').first().locator('textarea').fill('No.');
    await p.locator('.q-card').nth(2).locator('textarea').fill('drop it');
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("changed since")');
    ok(/1 could not be/.test(await p.textContent('#bl-msg')) && await p.locator('.q-q:has-text("reworded")').count() === 1, w + 'px dev: 409 keeps one answer, reports the lost one');
    await p.click('#bl-save'); await p.waitForSelector('#bl-msg:has-text("Saved")');
    const last = t.puts[t.puts.length - 1];
    ok(last.base === 'c'.repeat(40) && last.text.includes('): No.\n') && last.text.includes('reworded') && !last.text.includes('drop it'), w + 'px dev: saved on top of the latest');
    ok(t.errs.filter(e => !/40[0349]|Failed to load resource/.test(e)).length === 0, w + 'px dev: no console errors ' + t.errs.join('|'));
    await p.close();
  }
  await b.close(); srv.close();
  console.log(n - fails + '/' + n + ' passed'); process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
