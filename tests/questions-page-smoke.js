// Nightly Sweep Questions smoke test: signed out and user accounts are turned away; a dev account sees each repo's
// open questions (tab counts, ticked entries hidden, a saved answer prefilled), answers one, takes the Rec on another,
// saves (exact text checked), then saves through a 409. Landing shows the button to devs only. Mocked Supabase and
// backlog service; 390px and 1280px. Run from the repo root: node tests/questions-page-smoke.js .
const { chromium } = require('playwright');
const path = require('path');
const { serve, ok, done, openBacklogPage } = require('./page-mock.js');
const root = process.argv[2] || '.';

const FIXTURE = '# Backlog\n\n## Bugs\n- [ ] (R261201) a bug\n\n## Nightly Sweep Questions\n- [ ] (C261211) backlog: Winded; Q: does the first turn count?; Rec: yes, it counts (85%); app.js start_turn; asked 2026-12-12\n- [ ] (C261212) perf-etc: Efficiency: read only the slice\'s files; Q: make it?; Rec: yes (90%); SWEEP-PERF-ETC.md, Slices\n- [ ] (C261210) tests: already answered; Q: keep it?; Rec: no (60%); tests/x.js\n  - A (Ricky, 2026-12-11): keep it\n  - Needs a session (2026-12-12): it changes the server\n- [x] (C261209) perf-etc: Efficiency: old idea; Q: make it?; Rec: yes (70%); declined 2026-12-10\n\n## Watch (untested)\n';
const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: '2-digit', month: '2-digit', day: '2-digit' }).format(new Date()).replace(/-/g, '');
const day = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: 'numeric', month: '2-digit', day: '2-digit' }).format(new Date());

(async () => {
  const srv = await serve(root), base = srv.base;
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    let t = await openBacklogPage(b, w, null, FIXTURE);
    await t.p.goto(base + 'questions.html'); await t.p.waitForSelector('.bl-stop:has-text("Sign in")');
    ok(t.api.length === 0, w + 'px signed out: turned away, service not asked');
    await t.p.close();
    t = await openBacklogPage(b, w, 'pat', FIXTURE);
    await t.p.goto(base + 'questions.html'); await t.p.waitForSelector('.bl-stop:has-text("dev accounts only")');
    ok(t.api.length === 0, w + 'px user account: turned away');
    await t.p.goto(base); await t.p.click('.acct-chip');
    ok(await t.p.locator('a[href="questions.html"]').count() === 0, w + 'px user account: no questions button on the landing');
    await t.p.close();

    t = await openBacklogPage(b, w, 'dev', FIXTURE); const p = t.p;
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
    // Discard and Reload both ask first; declining keeps the typed answer, accepting drops it
    const ta0 = p.locator('.q-card').first().locator('textarea');
    let yes = false; p.removeAllListeners('dialog'); p.on('dialog', d => yes ? d.accept() : d.dismiss());
    await ta0.fill('scratch'); await p.click('#bl-discard');
    ok(await ta0.inputValue() === 'scratch' && await p.isVisible('#bl-bar'), w + 'px dev: Discard declined keeps the unsaved answer');
    yes = true; await p.click('#bl-discard');
    ok(await ta0.inputValue() === 'No.' && await p.isHidden('#bl-bar'), w + 'px dev: Discard accepted restores the saved answer');
    await ta0.fill('scratch'); yes = false; await p.click('#bl-reload');
    ok(await ta0.inputValue() === 'scratch', w + 'px dev: Reload declined keeps the unsaved answer');
    yes = true; await p.click('#bl-reload'); await p.waitForFunction(() => document.querySelector('.q-card textarea').value === 'No.');
    ok(await p.isHidden('#bl-bar'), w + 'px dev: Reload accepted loads the latest copy and drops the unsaved answer');
    // the address's #repo opens that tab
    await p.goto(base); await p.goto(base + 'questions.html#lifebrained'); await p.waitForSelector('.bl-stop:has-text("No open questions")');
    ok((await p.getAttribute('.bl-tab.on', 'data-repo')) === 'lifebrained', w + 'px dev: #lifebrained opens the Lifebrained tab');
    ok(t.errs.filter(e => !/40[0349]|Failed to load resource/.test(e)).length === 0, w + 'px dev: no console errors ' + t.errs.join('|'));
    await p.close();
  }
  await b.close(); srv.close();
  done();
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
