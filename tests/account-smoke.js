// Landing smoke test (config.js values are swapped in per case): blank config (no sign-in, library not loaded), the door links
// (domain + subdomain, githubPage fallback, blank = locked, non-https ignored; 390px only), and a mocked Tavern project
// (library not loaded until Sign in with no saved session, sign in by username, dev badge, the library's session key is the
// one app.js checks, reload, sign out, sign in by email: trimmed, lowercased, no username lookup), at 390px and 1280px.
// Run from the repo root: node tests/account-smoke.js .   (writes a screenshot to the system temp folder)
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2];
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.woff2':'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
let n = 0, fails = 0; const ok = (c, m) => { n++; console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  await new Promise(r => srv.listen(0, r)); const base = 'http://localhost:' + srv.address().port + '/';
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 844 } }); const errs = []; let lib = false;
    p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
    p.on('request', q => { if (q.url().includes('vendor/supabase.js')) lib = true; });
    await p.route('**/config.js', async rt => { const r = await rt.fetch(); let s = await r.text();
      s = s.replace(/tavernUrl: '[^']*'/, "tavernUrl: ''").replace(/tavernKey: '[^']*'/, "tavernKey: ''"); rt.fulfill({ response: r, body: s }); });
    await p.goto(base); await p.waitForSelector('#doors a, #doors button'); await p.waitForLoadState('networkidle');
    ok(await p.locator('#doors li').count() === 3, w + 'px blank: three doors');
    ok(errs.length === 0, w + 'px blank: no console errors ' + errs.join('|'));
    ok(await p.locator('#acct').isHidden() && !lib, w + 'px blank: no sign-in, library not loaded');
    await p.close();
  }
  { // door links: a whole test config.js, sign-in left blank
    const p = await b.newPage({ viewport: { width: 390, height: 844 } }); const errs = [];
    p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
    const cfg = { domain: ' example.test ', tavernUrl: '', tavernKey: '', sites: [
      { id: 'sub', label: 'Sub', subdomain: 'run', githubPage: 'https://gh.example/ignored/' },
      { id: 'host', label: 'Host', subdomain: 'play.other.test', githubPage: '' },
      { id: 'gh', label: 'Gh', subdomain: '', githubPage: ' https://me.github.io/repo/ ' },
      { id: 'none', label: 'None', subdomain: '', githubPage: '' },
      { id: 'http', label: 'Http', subdomain: '', githubPage: 'http://me.github.io/repo/' }] };
    await p.route('**/config.js', rt => rt.fulfill({ contentType: 'text/javascript', body: 'window.TAVERN_CONFIG = ' + JSON.stringify(cfg) + ';' }));
    await p.goto(base); await p.waitForSelector('#doors [data-site=http]');
    const links = await p.$$eval('#doors [data-site]', els => els.map(e => e.getAttribute('data-site') + '=' + (e.tagName === 'A' ? e.getAttribute('href') : e.classList.contains('locked') ? 'locked' : '?')).join(' '));
    ok(links === 'sub=https://run.example.test/ host=https://play.other.test/ gh=https://me.github.io/repo/ none=locked http=locked', '390px door links: subdomain + domain, full host, githubPage fallback, blank and http locked: ' + links);
    ok(errs.length === 0, '390px door links: no console errors ' + errs.join('|'));
    await p.close();
  }
  for (const w of [390, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 844 } }); const errs = []; const hits = [], emails = []; let lib = false;
    p.on('request', q => { if (q.url().includes('vendor/supabase.js')) lib = true; });
    p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
    await p.route('**/config.js', async rt => { const r = await rt.fetch(); let s = await r.text();
      s = s.replace(/tavernUrl: '[^']*'/, "tavernUrl: 'https://mock.supabase.co'").replace(/tavernKey: '[^']*'/, "tavernKey: 'sb_publishable_test'"); rt.fulfill({ response: r, body: s }); });
    const user = { id: '00000000-0000-0000-0000-00000000000a', aud: 'authenticated', role: 'authenticated', email: 'dev@x.test', user_metadata: {}, app_metadata: {}, created_at: '2026-01-01T00:00:00Z' };
    const json = (rt, o, st) => rt.fulfill({ status: st || 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify(o) });
    await p.route('https://mock.supabase.co/**', rt => { const u = rt.request().url(); hits.push(rt.request().method() + ' ' + u.replace('https://mock.supabase.co', ''));
      if (rt.request().method() === 'OPTIONS') return rt.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
      if (u.includes('/rpc/login_email')) { const a = JSON.parse(rt.request().postData()); return json(rt, a.p_username === 'dev_1' ? 'dev@x.test' : null); }
      if (u.includes('/auth/v1/token')) { const a = JSON.parse(rt.request().postData()); emails.push(a.email); if (a.password !== 'pw123456') return json(rt, { error: 'invalid_grant', error_description: 'Invalid login credentials', msg: 'Invalid login credentials', code: 'invalid_credentials' }, 400);
        return json(rt, { access_token: 'x.y.z', token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600, refresh_token: 'r', user }); }
      if (u.includes('/rest/v1/profiles')) return json(rt, { username: 'dev_1', name: 'Dev' });
      if (u.includes('/rpc/is_dev')) return json(rt, true);
      if (u.includes('/auth/v1/logout')) return rt.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*' } });
      return json(rt, {}, 404); });
    await p.goto(base); await p.waitForSelector('.acct-chip');
    ok(await p.locator('#doors li').count() === 3, w + 'px mock: three doors');
    ok((await p.textContent('.acct-chip')).trim() === 'Sign in', w + 'px mock: Sign in chip');
    await p.waitForLoadState('networkidle');
    ok(!lib, w + 'px mock: no saved session, library not loaded before Sign in');
    await p.click('.acct-chip'); await p.fill('input[name=who]', 'dev_1'); await p.fill('input[name=pw]', 'wrong'); await p.click('.acct-form button[type=submit]');
    await p.waitForFunction(() => /incorrect/.test(document.querySelector('.acct-msg').textContent));
    ok(true, w + 'px mock: wrong password says incorrect');
    await p.fill('input[name=who]', 'nobody'); await p.fill('input[name=pw]', 'pw123456'); await p.click('.acct-form button[type=submit]');
    await p.waitForFunction(() => /incorrect/.test(document.querySelector('.acct-msg').textContent) && !document.querySelector('.acct-msg').textContent.includes('Opening'));
    ok(true, w + 'px mock: unknown username says incorrect');
    await p.fill('input[name=who]', 'dev_1'); await p.fill('input[name=pw]', 'pw123456'); await p.click('.acct-form button[type=submit]');
    await p.waitForSelector('.acct-dev');
    ok((await p.textContent('.acct-name')) === 'dev_1', w + 'px mock: username shown after sign-in');
    ok(await p.isVisible('.acct-dev'), w + 'px mock: dev badge shown');
    const keys = await p.evaluate(() => [acctSessionKey(window.TAVERN_CONFIG.tavernUrl), Object.keys(localStorage)]);
    ok(keys[1].includes(keys[0]), w + 'px mock: the library saves its session under the key app.js checks (' + keys[0] + ' in ' + keys[1].join(',') + ')');
    if (w === 390) await p.screenshot({ path: require('os').tmpdir() + '/tavern-signed-in-390.png' });
    await p.reload(); await p.waitForSelector('.acct-dev');
    ok(true, w + 'px mock: session survives reload');
    await p.click('.acct-chip'); await p.click('[data-act=out]'); await p.waitForFunction(() => document.querySelector('.acct-chip').textContent.trim() === 'Sign in');
    ok(true, w + 'px mock: sign out');
    const lookups = hits.filter(h => h.includes('/rpc/login_email')).length;
    await p.click('.acct-chip'); await p.fill('input[name=who]', '  Dev@X.Test '); await p.fill('input[name=pw]', 'pw123456'); await p.click('.acct-form button[type=submit]');
    await p.waitForSelector('.acct-dev');
    ok(emails[emails.length - 1] === 'dev@x.test' && hits.filter(h => h.includes('/rpc/login_email')).length === lookups, w + 'px mock: email sign-in sends it trimmed and lowercased, no username lookup (sent ' + emails[emails.length - 1] + ')');
    ok(errs.filter(e => !/40[04]|Failed to load resource/.test(e)).length === 0, w + 'px mock: no console errors ' + errs.join('|'));
    await p.close();
  }
  await b.close(); srv.close();
  console.log(n - fails + '/' + n + ' passed'); process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
