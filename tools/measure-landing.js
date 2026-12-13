// Landing measurement (the performance & etc. sweep's slices 1 to 3): requests and bytes for a load with the sign-in
// hidden (blank config) and configured (signed out), then sign-in to dev badge and signed-in reload to badge, with the
// Tavern project mocked at a fixed delay a call. Headless Chromium, a local static server, median of the runs.
// Run from the repo root: node tools/measure-landing.js . [--runs 5] [--delay 80] [--width 390]
// Compare builds by running it on each tree (for example a `git worktree` of the previous release).
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const root = process.argv[2] || '.';
const arg = (k, d) => { const i = process.argv.indexOf('--' + k); return i > 0 ? Number(process.argv[i + 1]) : d; };
const RUNS = arg('runs', 5), DELAY = arg('delay', 80), WIDTH = arg('width', 390);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.png': 'image/png', '.svg': 'image/svg+xml', '.woff2': 'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
const median = a => { const s = a.slice().sort((x, y) => x - y); return s[Math.floor(s.length / 2)]; };
const user = { id: '00000000-0000-0000-0000-00000000000a', aud: 'authenticated', role: 'authenticated', email: 'dev@x.test', user_metadata: {}, app_metadata: {}, created_at: '2026-01-01T00:00:00Z' };

async function page(ctx, configured, base) {
  const p = await ctx.newPage(), reqs = [], mock = [];
  p.on('requestfinished', async q => { if (q.url().startsWith(base)) { const s = await q.sizes().catch(() => null); reqs.push([q.url().slice(base.length) || '/', s ? s.responseBodySize : 0]); } });
  await p.route('**/config.js', async rt => { const r = await rt.fetch(); let s = await r.text();
    s = s.replace(/tavernUrl: '[^']*'/, "tavernUrl: '" + (configured ? 'https://mock.supabase.co' : '') + "'").replace(/tavernKey: '[^']*'/, "tavernKey: '" + (configured ? 'sb_publishable_test' : '') + "'");
    rt.fulfill({ response: r, body: s }); });
  const json = (rt, o) => rt.fulfill({ status: 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify(o) });
  await p.route('https://mock.supabase.co/**', async rt => { const q = rt.request(), u = q.url();
    if (q.method() === 'OPTIONS') return rt.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
    mock.push(q.method() + ' ' + u.replace('https://mock.supabase.co', '').split('?')[0]);
    await new Promise(r => setTimeout(r, DELAY));
    if (u.includes('/rpc/login_email')) return json(rt, 'dev@x.test');
    if (u.includes('/auth/v1/token')) return json(rt, { access_token: 'x.y.z', token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600, refresh_token: 'r', user });
    if (u.includes('/rest/v1/profiles')) return json(rt, { username: 'dev_1', name: 'Dev' });
    if (u.includes('/rpc/is_dev')) return json(rt, true);
    return json(rt, {}); });
  return { p, reqs, mock };
}

(async () => {
  await new Promise(r => srv.listen(0, r)); const base = 'http://localhost:' + srv.address().port + '/';
  const b = await chromium.launch(), out = { hidden: [], signedOut: [], signIn: [], reload: [] }, last = {};
  for (let i = 0; i < RUNS; i++) {
    for (const [key, configured] of [['hidden', false], ['signedOut', true]]) {
      const ctx = await b.newContext({ viewport: { width: WIDTH, height: 844 } }), t = await page(ctx, configured, base);
      await t.p.goto(base); await t.p.waitForLoadState('networkidle');
      out[key].push([t.reqs.length, t.reqs.reduce((s, r) => s + r[1], 0)]); last[key] = t.reqs.slice();
      if (configured) {  // sign in by username, then reload signed in
        await t.p.click('.acct-chip'); await t.p.fill('input[name=who]', 'dev_1'); await t.p.fill('input[name=pw]', 'pw123456');
        let t0 = Date.now(); await t.p.click('.acct-form button[type=submit]'); await t.p.waitForSelector('.acct-dev');
        out.signIn.push(Date.now() - t0); last.signInMock = t.mock.slice();
        t.mock.length = 0; t0 = Date.now(); await t.p.reload(); await t.p.waitForSelector('.acct-dev');
        out.reload.push(Date.now() - t0); await t.p.waitForLoadState('networkidle'); last.reloadMock = t.mock.slice();
      }
      await ctx.close();
    }
  }
  const kb = n => (n / 1024).toFixed(1) + ' KB';
  console.log('Landing, ' + WIDTH + 'px, mock delay ' + DELAY + ' ms a call, median of ' + RUNS + ' runs');
  for (const key of ['hidden', 'signedOut']) {
    console.log('- Load, sign-in ' + (key === 'hidden' ? 'hidden' : 'configured, signed out') + ': ' + median(out[key].map(x => x[0])) + ' requests, ' + kb(median(out[key].map(x => x[1]))));
    last[key].forEach(r => console.log('    ' + r[0] + ' ' + kb(r[1])));
  }
  console.log('- Sign-in to dev badge: ' + median(out.signIn) + ' ms; Tavern calls: ' + last.signInMock.join(', '));
  console.log('- Signed-in reload to badge: ' + median(out.reload) + ' ms; Tavern calls: ' + last.reloadMock.join(', '));
  await b.close(); srv.close();
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
