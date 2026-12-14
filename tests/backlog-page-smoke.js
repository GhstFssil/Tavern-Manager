// Backlog editor smoke test (C2): signed out and user accounts are turned away; a dev account adds, edits, ticks,
// moves and deletes entries, undoes one, saves (exact text checked), then saves through a 409. Landing shows the
// Backlog button to devs only. Mocked Supabase and backlog service; 390px and 1280px.
// Run from the repo root: node tests/backlog-page-smoke.js .
const { chromium } = require('playwright');
const path = require('path');
const { serve, ok, done, openBacklogPage } = require('./page-mock.js');
const root = process.argv[2] || '.';

const FIXTURE = '# Backlog\nIntro line.\n\n## Bugs\n- [ ] (R261201) first bug\n- [ ] (R261202) second bug\n  more about it\n\n## Ideas\nSome text under Ideas.\n- [x] (C261203) done idea\n\n## Watch (untested)\n';
const today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: '2-digit', month: '2-digit', day: '2-digit' }).format(new Date()).replace(/-/g, '');
(async () => {
  const srv = await serve(root), base = srv.base;
  const b = await chromium.launch();
  for (const w of [390, 1280]) {
    // signed out, then a user account
    let t = await openBacklogPage(b, w, null, FIXTURE);
    await t.p.goto(base + 'backlog.html'); await t.p.waitForSelector('.bl-stop:has-text("Sign in")');
    ok(t.api.length === 0, w + 'px signed out: turned away, service not asked');
    await t.p.close();
    t = await openBacklogPage(b, w, 'pat', FIXTURE);
    await t.p.goto(base + 'backlog.html'); await t.p.waitForSelector('.bl-stop:has-text("dev accounts only")');
    ok(t.api.length === 0, w + 'px user account: turned away');
    await t.p.goto(base); await t.p.click('.acct-chip');
    ok(await t.p.locator('a[href="backlog.html"]').count() === 0, w + 'px user account: no Backlog button on the landing');
    await t.p.close();

    // dev
    t = await openBacklogPage(b, w, 'dev', FIXTURE); const p = t.p;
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
  done();
})().catch(e => { console.log('FAIL ' + e.message); process.exit(1); });
