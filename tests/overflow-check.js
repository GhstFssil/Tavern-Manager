// Overflow check: renders a page at 390px and 1280px and reports anything wider than its box (an element whose content
// spills past it while its overflow is visible) or wider than the window (the page scrolls sideways). Exits 1 if any.
// With --long <selector>, every element matching the selector gets a long text first (words and one unbroken run),
// so a wrap or overflow fix is confirmed in one command. Pages that need a sign-in show only what renders without one.
// Run from the repo root: node tests/overflow-check.js . [page.html] [--long "<selector>"]
const { chromium } = require('playwright');
const http = require('http'), fs = require('fs'), path = require('path');
const args = process.argv.slice(2), root = args[0] || '.';
const li = args.indexOf('--long'), long = li > -1 ? args[li + 1] : '';
const page = args.slice(1).filter((a, i) => a !== '--long' && args[i] !== '--long')[0] || 'index.html';
const types = { '.html':'text/html', '.js':'text/javascript', '.css':'text/css', '.png':'image/png', '.svg':'image/svg+xml', '.woff2':'font/woff2' };
const srv = http.createServer((q, r) => { const f = path.join(root, decodeURIComponent(q.url.split('?')[0]).replace(/\/$/, '/index.html'));
  fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': types[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
const LONG = 'A rather long name for a thing that keeps going on and on ' + 'Unbrokenrunofletterswithnospaces'.repeat(3);
let found = 0;
(async () => {
  await new Promise(r => srv.listen(0, r));
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    const p = await b.newPage({ viewport: { width: w, height: 844 } });
    await p.goto('http://localhost:' + srv.address().port + '/' + page); await p.waitForLoadState('networkidle');
    if (long) {
      const n = await p.$$eval(long, (els, t) => { els.forEach(e => { e.textContent = t; }); return els.length; }, LONG);
      if (!n) console.log(w + 'px: --long matched nothing: ' + long);
    }
    const out = await p.evaluate(() => {
      const name = e => e.tagName.toLowerCase() + (e.id ? '#' + e.id : '') + (e.className && typeof e.className === 'string' ? '.' + e.className.trim().split(/\s+/).join('.') : '');
      const res = [], se = document.scrollingElement;
      if (se.scrollWidth > innerWidth + 1) res.push('page scrolls sideways: ' + se.scrollWidth + 'px wide in a ' + innerWidth + 'px window');
      for (const e of document.body.querySelectorAll('*')) {
        const cs = getComputedStyle(e);
        if (cs.display === 'none' || cs.display === 'inline' || cs.overflowX !== 'visible') continue;
        if (e.scrollWidth > e.clientWidth + 1 && e.clientWidth > 0) res.push(name(e) + ': content ' + e.scrollWidth + 'px in a ' + e.clientWidth + 'px box');
      }
      return res;
    });
    out.forEach(l => console.log('OVERFLOW ' + w + 'px ' + l));
    found += out.length;
    await p.close();
  }
  await b.close(); srv.close();
  console.log(found ? found + ' overflow(s) in ' + page : 'no overflow in ' + page + (long ? ' (long text in ' + long + ')' : ''));
  process.exit(found ? 1 : 0);
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
