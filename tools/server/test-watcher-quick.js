// The test watcher's quick browser check: node test-watcher-quick.js <app folder> <repo>. Lives beside the watcher.
// (Not for Poly Runner: its game loads three.js from a CDN; its smoke tests load the offline test copy.)
// Loads the app at 390px (light and dark) and 1280px in headless Chromium: it must show something and log no errors;
// the Tavern landing must also have its four doors. Nothing leaves the machine.
const http = require('http');
const fs = require('fs');
const path = require('path');
const { chromium } = require('playwright');

const root = path.resolve(process.argv[2]), repo = process.argv[3];
const page1 = '/index.html';
const types = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css',
  '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.svg': 'image/svg+xml',
  '.png': 'image/png', '.woff2': 'font/woff2' };

const server = http.createServer((req, res) => {
  const file = path.join(root, path.normalize(decodeURIComponent(req.url.split('?')[0])));
  fs.readFile(file.startsWith(root) ? file : '', (err, data) => {
    if (err) { res.writeHead(404); return res.end(); }
    res.writeHead(200, { 'content-type': types[path.extname(file)] || 'application/octet-stream' });
    res.end(data);
  });
});

(async () => {
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  const base = 'http://127.0.0.1:' + server.address().port;
  const browser = await chromium.launch();
  let fails = 0;
  for (const [width, scheme] of [[390, 'light'], [390, 'dark'], [1280, 'light']]) {
    const ctx = await browser.newContext({ viewport: { width, height: 800 }, colorScheme: scheme, serviceWorkers: 'block' });
    // outside requests get an empty answer of the right type
    await ctx.route(u => !u.href.startsWith(base), route => {
      const kind = route.request().resourceType();
      route.fulfill({ status: 200, headers: { 'access-control-allow-origin': '*' },
        contentType: kind === 'script' ? 'text/javascript' : kind === 'stylesheet' ? 'text/css' : 'application/json',
        body: kind === 'script' || kind === 'stylesheet' ? '' : '{}' });
    });
    const page = await ctx.newPage(), errors = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('console', m => { if (m.type() === 'error' && !/favicon/.test(m.location().url)) errors.push(m.text()); });
    await page.goto(base + page1, { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    const shown = await page.evaluate(() => document.body.innerText.trim().length > 0 || !!document.querySelector('canvas'));
    if (!shown) errors.push('the page is blank');
    if (repo === 'tavern-manager') {
      const text = await page.evaluate(() => document.body.textContent);
      for (const door of ['Poly Runner', 'Bloodsoup Hell', 'Lifebrained', 'Portent Companion'])
        if (!text.includes(door)) errors.push('door missing: ' + door);
    }
    for (const e of errors) console.log('FAIL ' + width + 'px ' + scheme + ': ' + e.slice(0, 200));
    fails += errors.length;
    await ctx.close();
  }
  await browser.close();
  server.close();
  console.log(fails ? 'FAILED ' + fails : 'ALL PASS');
  process.exit(fails ? 1 : 0);
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
