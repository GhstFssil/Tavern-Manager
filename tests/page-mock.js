// Shared by the dev pages' smoke tests (not a test itself): a static server for the site, the pass/fail counter, a
// page signed in against a mocked Supabase, and a mocked backlog service holding each repo's BACKLOG.md.
const http = require('http'), fs = require('fs'), path = require('path');
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.woff2':'font/woff2' };

async function serve(root) {  // -> { base, close }
  const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
    fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
  await new Promise(r => srv.listen(0, r));
  return { base: 'http://localhost:' + srv.address().port + '/', close: () => srv.close() };
}

let n = 0, fails = 0;
const ok = (c, m) => { n++; console.log((c ? 'PASS ' : 'FAIL ') + m); if (!c) fails++; };
const done = () => { console.log(n - fails + '/' + n + ' passed'); process.exit(fails ? 1 : 0); };

const user = id => ({ id, aud: 'authenticated', role: 'authenticated', email: id + '@x.test', user_metadata: {}, app_metadata: {}, created_at: '2026-01-01T00:00:00Z' });
const session = id => JSON.stringify({ access_token: 'tok-' + id, token_type: 'bearer', expires_in: 3600, expires_at: Math.floor(Date.now() / 1000) + 3600, refresh_token: 'r', user: user(id) });
const json = (rt, o, st) => rt.fulfill({ status: st || 200, contentType: 'application/json', headers: { 'access-control-allow-origin': '*' }, body: JSON.stringify(o) });

// A page w pixels wide, signed in as `who` (null: signed out; 'dev' is the dev account); errs collects console errors.
async function openPage(b, w, who, opts) {
  const p = await b.newPage(Object.assign({ viewport: { width: w, height: 844 } }, opts)); const errs = [];
  p.on('console', m => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', e => errs.push(e.message));
  p.on('dialog', d => d.accept());
  await p.route('**/config.js', async rt => { const r = await rt.fetch(); let s = await r.text();
    s = s.replace(/tavernUrl: '[^']*'/, "tavernUrl: 'https://mock.supabase.co'").replace(/tavernKey: '[^']*'/, "tavernKey: 'sb_publishable_test'"); rt.fulfill({ response: r, body: s }); });
  if (who) await p.addInitScript(s => localStorage.setItem('sb-mock-auth-token', s), session(who));
  await p.route('https://mock.supabase.co/**', rt => { const u = rt.request().url(), tok = (rt.request().headers().authorization || '').slice(7);
    if (rt.request().method() === 'OPTIONS') return rt.fulfill({ status: 204, headers: { 'access-control-allow-origin': '*', 'access-control-allow-headers': '*', 'access-control-allow-methods': '*' } });
    if (u.includes('/rest/v1/profiles')) return json(rt, { username: tok.slice(4), name: '' });
    if (u.includes('/rpc/is_dev')) return json(rt, tok === 'tok-dev');
    if (u.includes('/auth/v1/user')) return json(rt, user(tok.slice(4)));
    return json(rt, {}, 404); });
  return { p, errs };
}

// openPage plus the backlog service: Tavern's BACKLOG.md is `text`, the other repos hold one bug each. api collects
// the requests, puts the saved bodies; a save from a stale base gets the 409 with the latest copy.
async function openBacklogPage(b, w, who, text) {
  const t = await openPage(b, w, who), puts = [], api = [];
  const store = { 'tavern-manager': { commit: 'a'.repeat(40), text } };
  ['poly-runner', 'bsh-companion', 'lifebrained'].forEach((r, i) => store[r] = { commit: String(i + 1).repeat(40), text: '# Backlog\n\n## Bugs\n- [ ] (R261201) ' + r + ' bug\n' });
  await t.p.route('**/api/backlog/**', rt => { const q = rt.request(), u = new URL(q.url()), name = u.pathname.split('/').pop();
    api.push(q.method() + ' ' + u.pathname);
    if (q.headers().authorization !== 'Bearer tok-dev') return json(rt, { error: 'dev only' }, 403);
    if (name === 'repos') return json(rt, { repos: ['lifebrained', 'bsh-companion', 'tavern-manager', 'poly-runner'] });
    const s = store[name]; if (!s) return json(rt, { error: 'No such repo.' }, 404);
    if (q.method() === 'GET') return json(rt, { repo: name, commit: s.commit, text: s.text });
    const body = JSON.parse(q.postData()); puts.push(body);
    if (body.base !== s.commit) return json(rt, { error: 'changed', commit: s.commit, text: s.text }, 409);
    s.text = body.text; s.commit = (Number.parseInt(s.commit[0], 16) + 1).toString(16).repeat(40);
    return json(rt, { commit: s.commit }); });
  return Object.assign(t, { puts, api, store });
}

module.exports = { serve, ok, done, json, openPage, openBacklogPage };
