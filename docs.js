/* Docs (docs.html) and Sweeps/Trends (sweeps.html, body data-page="sweeps"): dev accounts only, read-only. Every .md file of each repo on main, next and each Nightly-*
   branch (the sweep reports are there), through the backlog service (/api/backlog/docs/...), which checks the
   sign-in again on every request. Loads after backlog.js for BACKLOG_API, REPO_LABELS and REPO_ORDER. The address
   keeps the open doc (#repo|branch|path), so a doc can be bookmarked or reloaded. Above the docs, "SQL files": the
   SQL file of BSH's, Lifebrained's and Portent Companion's newest server release (/api/backlog/sql), to download or copy for Supabase.
   docs.html has the repo tabs; sweeps.html has the rest (an old docs.html#~... address goes there): "Sweep logs": each nightly sweep's summary (/api/backlog/logs), newest first, with how it ended,
   and a "Running now" button: the sweep going now, if any (/api/backlog/logs/running), refreshed every 30 s while open.
   Then "Sweeps", the read-only sweeps manager (/api/backlog/sweeps): each sweep's last run, its message, its recent
   run minutes and what its Nightly-<tag> branch holds over next. Then "Trends" (/api/backlog/trends, drawn by
   trends.js): everything the nightly run scores and tracks, night by night. Then "Dials" (/api/backlog/dials/<repo>):
   each repo's SWEEP-DIALS.md on main, the numbers its sweeps work to, with a Save per repo (one commit to main; a 409
   reloads that repo's card). On a repo tab, the Publish button
   (/api/backlog/publish/<repo>): a preview first (?dry=1: what next and each Nightly-* branch bring, the version
   before and after, the parked BACKLOG entries it deletes, changed SQL files, Poly Runner's CHANGELOG entry to
   edit), then "Publish to main" sends the branches the preview saw; a 409 (something moved) shows a fresh preview. */
(function () {
  var repos = [], cur = '', lists = {}, busy = false, LOGS = '~logs', logList = null;
  var page = devPage('The docs are for dev accounts only.'), stop = page.stop;
  var TRENDS = '~trends', SWEEPS = '~sweeps', DIALS = '~dials', FORECAST = '~forecast', liveTimer = null, LIVE_EVERY = 30000;
  var $ = function (id) { return document.getElementById(id); };
  var ON_SWEEPS = document.body.getAttribute('data-page') === 'sweeps', SWEEP_TABS = [LOGS, SWEEPS, TRENDS, FORECAST, DIALS];

  function show(msg, warn) { var el = $('bl-msg'); el.textContent = msg || ''; el.className = 'bl-msg' + (warn ? ' warn' : ''); }

  function api(path, body, method) { return page.api(method || (body ? 'POST' : 'GET'), path, body); }

  function failed(e) { show((e && e.error) || 'The backlog service is not reachable.', true); }

  function tab(box, key, label, open, cls) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'bl-tab' + cls + (key === cur ? ' on' : ''); b.setAttribute('role', 'tab');
    b.setAttribute('aria-selected', key === cur ? 'true' : 'false'); b.setAttribute('data-repo', key);
    b.textContent = label;
    b.addEventListener('click', function () { if (!busy) open(); });
    box.appendChild(b);
  }

  function renderTabs() {
    var box = $('bl-tabs'); box.innerHTML = '';
    if (!ON_SWEEPS) repos.forEach(function (r) { tab(box, r, REPO_LABELS[r] || r, function () { openRepo(r); }, ''); });
    else {
      tab(box, LOGS, 'Sweep logs', function () { openLogs(); }, ' dc-logs-tab');
      tab(box, SWEEPS, 'Sweeps', openSweeps, ' dc-logs-tab');
      tab(box, TRENDS, 'Trends', openTrends, ' dc-logs-tab');
      tab(box, FORECAST, 'Forecast', openForecast, ' dc-logs-tab');
      tab(box, DIALS, 'Dials', openDials, ' dc-logs-tab');
    }
    if (cur !== LOGS) liveClose();
    $('dc-live-btn').hidden = cur !== LOGS;
    if (pubRepo !== cur) pubClose();
    $('dc-pub-btn').hidden = repos.indexOf(cur) < 0;
  }

  // ---------- Publish ----------
  var pubRepo = '', pubBusy = false;
  function pubClose() {
    pubRepo = ''; $('dc-pub').hidden = true; $('dc-pub').innerHTML = '';
    $('dc-pub-btn').setAttribute('aria-expanded', 'false');
  }
  function plural(n, one) { return n + ' ' + one + (n === 1 ? '' : 's'); }
  function pubVersion(v) {
    if (v.kind === 'whole') return 'Version ' + v.from + ' \u2192 ' + v.to + ' (next makes a release: the next whole number).';
    if (v.kind === 'decimal') return 'Version ' + v.from + ' \u2192 ' + v.to + ' (nightly fixes: one decimal per branch that makes a release).';
    return 'No release: only docs, tests or tools change. The version stays ' + v.from + '.';
  }
  // The test watcher's view of the nightly branches' commits (a warning only: publishing never waits for tests).
  function pubTests(t) {
    if (!t) return null;
    var parts = [];
    if (t.waiting) parts.push(plural(t.waiting, 'commit') + ' waiting to be tested');
    if (t.running) parts.push(plural(t.running, 'commit') + ' being tested now');
    t.failed.forEach(function (f) { parts.push(f.branch + ' failed ' + f.tests.join(', ')); });
    return parts.length ? el('p', 'bl-note warn dc-pub-tests', 'Tests: ' + parts.join('; ') + '. You can still publish.')
      : el('p', 'bl-note dc-pub-tests', 'Tests: the nightly branches\' commits all passed.');
  }
  function pubRender(d, note) {
    var box = $('dc-pub'), name = REPO_LABELS[d.repo] || d.repo; box.innerHTML = '';
    box.appendChild(el('h2', '', 'Publish ' + name));
    if (note) box.appendChild(el('p', 'bl-note warn', note));
    if (d.sweep_running) box.appendChild(el('p', 'bl-note warn dc-pub-sweep', 'A nightly sweep is running now. If it is in this repo, it may push while you publish (then nothing is pushed and you look again).'));
    if (d.nothing) {
      box.appendChild(el('p', 'bl-note dc-pub-nothing', 'Nothing to publish: next and the nightly branches hold nothing over main.'));
      return pubButtons(box, null);
    }
    box.appendChild(el('p', 'bl-note dc-pub-ver', pubVersion(d.version)));
    var ul = el('ul', 'dc-pub-branches');
    d.branches.forEach(function (b) {
      var li = el('li'), det = el('details');
      det.appendChild(el('summary', '', b.name + ': ' + plural(b.commits.length, 'commit') + (b.release ? ', makes a release' : ', no release')));
      var cl = el('ul'); b.commits.forEach(function (c) { cl.appendChild(el('li', '', c)); }); det.appendChild(cl);
      li.appendChild(det); ul.appendChild(li);
    });
    box.appendChild(el('h3', '', 'Merged into main')); box.appendChild(ul);
    var tw = pubTests(d.tests); if (tw) box.appendChild(tw);
    if (d.backlog.length) {
      var bd = el('details', 'dc-pub-backlog'); bd.appendChild(el('summary', '', 'Deletes ' + d.backlog.length + ' parked BACKLOG ' + (d.backlog.length === 1 ? 'entry' : 'entries') + ' (Built on Nightly-backlog)'));
      var bl = el('ul'); d.backlog.forEach(function (x) { bl.appendChild(el('li', '', x)); }); bd.appendChild(bl); box.appendChild(bd);
    }
    box.appendChild(d.sql.length ? el('p', 'bl-note warn dc-pub-sql', 'SQL changed: re-run ' + d.sql.join(', ') + ' in the Supabase SQL editor after publishing.')
      : el('p', 'bl-note dc-pub-sql', 'No SQL file changed.'));
    var ta = null;
    if (d.changelog != null) {
      box.appendChild(el('h3', '', 'CHANGELOG entry for v' + d.version.to));
      box.appendChild(el('p', 'bl-note', 'Title on the first line, then "## Heading" lines and "- " changes. Players see this.'));
      ta = el('textarea', 'dc-pub-changelog'); ta.value = d.changelog; ta.setAttribute('aria-label', 'CHANGELOG entry'); box.appendChild(ta);
    }
    box.appendChild(el('p', 'bl-note', 'Publishing merges, bumps and pushes main and next (no tests). The server deploys main and makes the release; the nightly branches carry on.'));
    pubButtons(box, function () { pubGo(d, ta ? ta.value : null); });
  }
  function pubButtons(box, go) {
    var row = el('div', 'dc-pub-go');
    if (go) { var b = el('button', 'bl-btn dc-pub-do', 'Publish to main'); b.type = 'button'; b.addEventListener('click', go); row.appendChild(b); }
    var c = el('button', 'bl-btn dc-pub-cancel', go ? 'Cancel' : 'Close'); c.type = 'button'; c.addEventListener('click', pubClose); row.appendChild(c);
    box.appendChild(row);
  }
  async function pubPreview(note) {
    var repo = cur, box = $('dc-pub');
    pubRepo = repo; box.hidden = false; $('dc-pub-btn').setAttribute('aria-expanded', 'true');
    box.innerHTML = ''; box.appendChild(el('p', 'bl-note', 'Working out what would be published (a dry run, nothing is pushed)...'));
    pubBusy = true;
    try { var d = await api('/publish/' + encodeURIComponent(repo) + '?dry=1', {}); if (pubRepo === repo) pubRender(d, note); }
    catch (e) { if (pubRepo === repo) pubFail(e); }
    finally { pubBusy = false; }
  }
  function pubFail(e) {
    var box = $('dc-pub'); box.innerHTML = '';
    box.appendChild(el('h2', '', 'Publish ' + (REPO_LABELS[pubRepo] || pubRepo)));
    box.appendChild(el('p', 'bl-note warn dc-pub-err', (e && e.error) || 'The backlog service is not reachable.'));
    if (e && e.conflict) box.appendChild(el('p', 'bl-note', 'Conflict in ' + e.conflict.merge + ': ' + (e.conflict.files.join(', ') || '?') + '. Nothing was pushed.'));
    pubButtons(box, null);
  }
  async function pubGo(d, changelog) {
    if (pubBusy) return;
    if (!window.confirm('Publish ' + (REPO_LABELS[d.repo] || d.repo) + ' to main' + (d.version.to !== d.version.from ? ' as version ' + d.version.to : '') + '?')) return;
    var repo = d.repo, box = $('dc-pub'), body = { state: d.state };
    if (changelog != null) body.changelog = changelog;
    pubBusy = true; box.querySelectorAll('button, textarea').forEach(function (x) { x.disabled = true; });
    show('Publishing...');
    try {
      var r = await api('/publish/' + encodeURIComponent(repo), body);
      delete lists[repo];
      box.innerHTML = ''; box.appendChild(el('h2', '', 'Published ' + (REPO_LABELS[repo] || repo)));
      box.appendChild(el('p', 'bl-note dc-pub-done', 'main is now ' + r.commit.slice(0, 7) + (r.version.to !== r.version.from ? ', version ' + r.version.to : ', no release') +
        '. The server deploys it and makes the release; next matches main.' + (r.sql.length ? ' Remember to re-run ' + r.sql.join(', ') + '.' : '')));
      pubButtons(box, null); show('');
    } catch (e) {
      show('');
      pubBusy = false;
      if (e && e.status === 409 && e.state) return pubPreview('Something moved since the preview, so nothing was published. Here is the new state.');
      pubFail(e);
    } finally { pubBusy = false; }
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function hm(t) { return t ? t.slice(11) : '?'; }

  var TODO_MARK = { completed: '\u2713 ', in_progress: '\u25B6 ', pending: '\u00B7 ' };

  function liveRender(box, r, compact) {  // the running sweep (r from /logs/running), into box
    box.innerHTML = '';
    box.appendChild(el('h2', '', 'Running now'));
    if (!r) { box.appendChild(el('p', 'bl-note dc-live-none', 'No sweep is running. Checked ' + new Date().toTimeString().slice(0, 5) + '.')); return; }
    if (!r.name) { box.appendChild(el('p', 'bl-note', 'Between two sweeps: the next one is starting (fresh clones).')); return; }
    box.appendChild(el('p', 'dc-sweep-name dc-live-what', (REPO_LABELS[r.repo] || r.repo || '') + (r.repo ? ': ' : '') + r.sweep + ' sweep'));
    var meta = 'Started ' + hm(r.started) + (r.minutes != null ? ', ' + r.minutes + ' min in' : '') + ', last activity ' +
      (r.idle ? r.idle + ' min ago' : 'just now') + ', ' + r.tools + ' tool call' + (r.tools === 1 ? '' : 's') + ' so far.';
    box.appendChild(el('p', 'bl-note dc-live-meta' + (r.idle >= 10 ? ' warn' : ''), meta + (r.idle >= 10 ? ' Nothing new for a while: it may be waiting on a long command, or stuck.' : '')));
    if (r.todos && r.todos.length) {
      box.appendChild(el('h3', '', 'Its task list'));
      var ul = el('ul', 'dc-live-todos');
      r.todos.forEach(function (t) { ul.appendChild(el('li', 'dc-todo-' + t.status, (TODO_MARK[t.status] || '') + t.text)); });
      box.appendChild(ul);
    }
    box.appendChild(el('h3', '', 'What it last said'));
    box.appendChild(el('pre', 'dc-text dc-live-msg', r.message || '(nothing yet)'));
    if (r.steps && r.steps.length && !compact) {
      box.appendChild(el('h3', '', 'Last steps, newest first'));
      var st = el('ul', 'dc-live-steps');
      r.steps.forEach(function (x) { st.appendChild(el('li', '', hm(x.at) + ' ' + x.what)); });
      box.appendChild(st);
    }
  }

  async function liveLoad() {
    var box = $('dc-live');
    try { liveRender(box, (await api('/logs/running')).running); }
    catch (e) { box.innerHTML = ''; box.appendChild(el('p', 'bl-note warn', (e && e.error) || 'The backlog service is not reachable.')); }
  }

  function liveClose() {
    if (liveTimer) { clearInterval(liveTimer); liveTimer = null; }
    $('dc-live').hidden = true; $('dc-live-btn').setAttribute('aria-expanded', 'false');
  }

  function liveToggle() {
    if (liveTimer) return liveClose();
    $('dc-live').hidden = false; $('dc-live-btn').setAttribute('aria-expanded', 'true');
    $('dc-live').innerHTML = ''; $('dc-live').appendChild(el('p', 'bl-note', 'Looking...'));
    liveLoad(); liveTimer = setInterval(liveLoad, LIVE_EVERY);
  }

  function sweepRow(w) {
    var li = el('li', 'bl-entry dc-sweep'); li.setAttribute('data-key', w.key);
    var name = el('div', 'dc-sweep-name', w.name);
    if (w.running) name.appendChild(el('span', 'dc-badge', 'running now'));
    li.appendChild(name);
    var e = w.last;
    li.appendChild(el('p', 'bl-note dc-sweep-last' + (e && e.ok === false ? ' warn' : ''), e
      ? 'Last run ' + e.date + (e.started ? ', ' + hm(e.started) + ' to ' + e.ended + ', ' + e.status : ', no status line') + '.'
      : 'No run yet.'));
    if (w.runs && w.runs.length) {
      var bad = w.runs.filter(function (r) { return r.ok === false; }).length;
      li.appendChild(el('p', 'bl-note dc-sweep-runs', (w.avg_minutes != null ? 'About ' + w.avg_minutes + ' min a run' : 'Run times unknown') +
        ' over the last ' + w.runs.length + (w.runs.length === 1 ? ' run' : ' runs') + (bad ? ', ' + bad + ' not finished' : '') + '.'));
    }
    var b = w.branch;
    if (b) {
      var d = el('details', 'dc-sweep-branch');
      d.appendChild(el('summary', '', b.name + ': ' + (b.ahead ? b.ahead + ' commit' + (b.ahead === 1 ? '' : 's') + ' over ' + b.base : 'nothing over ' + b.base) +
        (b.reports.length ? ', ' + b.reports.length + ' unmerged report' + (b.reports.length === 1 ? '' : 's') : '')));
      if (b.commits.length) { var ul = el('ul'); b.commits.forEach(function (c) { ul.appendChild(el('li', '', c)); }); d.appendChild(ul); }
      if (b.reports.length) { var ur = el('ul'); b.reports.forEach(function (c) { ur.appendChild(el('li', '', c)); }); d.appendChild(ur); }
      li.appendChild(d);
    } else if (w.tag !== 'docs') li.appendChild(el('p', 'bl-note', 'No Nightly-' + w.tag + ' branch yet.'));
    if (w.message) {
      var m = el('details', 'dc-sweep-msg'); m.appendChild(el('summary', '', 'Its last message'));
      m.appendChild(el('pre', 'dc-text', w.message)); li.appendChild(m);
    }
    if (e) {
      var o = el('button', 'bl-btn dc-sweep-log', 'Open its log'); o.type = 'button';
      o.addEventListener('click', function () { if (!busy) openLogs(e.name); });
      li.appendChild(o);
    }
    return li;
  }

  async function openTrends() {
    cur = TRENDS; renderTabs(); busy = true; show('Loading...');
    $('dc-pick').hidden = true;
    try {
      var d = await api('/trends');
      window.TavernTrends.render($('bl-body'), d, REPO_LABELS);
      history.replaceState(null, '', '#' + TRENDS);
      show('From the scorecard on main at ' + d.commit.slice(0, 7) + '. Hover a chart, or focus it and use the arrow keys, for every value.');
    } catch (e) { failed(e); } finally { busy = false; }
  }

  // ---------- Dials ----------
  function dialCard(sec, r, d, note) {
    sec.innerHTML = '';
    sec.appendChild(el('h2', '', REPO_LABELS[r] || r));
    if (note) sec.appendChild(el('p', 'bl-note warn', note));
    if (!d) { sec.appendChild(el('p', 'bl-note', 'No SWEEP-DIALS.md on main.')); return; }
    var ul = el('ul', 'dc-dials'), inputs = {};
    d.dials.forEach(function (x) {
      var li = el('li', 'dc-dial'), id = 'dial-' + r + '-' + x.name.replace(':', '-'), edits = x.name.indexOf('edits:') === 0;
      var lab = el('label', '', x.name.replace('edits:', 'edits: ') + ', ' + x.what); lab.htmlFor = id;
      var box = el('span', 'dc-dial-set'), inp = el('input');
      inp.id = id; inp.type = 'text'; inp.inputMode = 'numeric'; inp.value = String(x.value); inp.setAttribute('data-dial', x.name);
      inp.setAttribute('aria-describedby', id + '-hint');
      var step = function (by) {
        var v = inp.value.trim();
        if (v === 'any') v = by > 0 ? 'any' : '0';
        else { var n = parseInt(v, 10); n = isNaN(n) ? 0 : n + by; v = n < 0 ? "0" : String(n); }
        inp.value = v; dirty();
      };
      var minus = el('button', 'bl-btn dc-dial-step', '\u2212'), plus = el('button', 'bl-btn dc-dial-step', '+');
      minus.type = plus.type = 'button';
      minus.setAttribute('aria-label', 'Lower ' + x.name); plus.setAttribute('aria-label', 'Raise ' + x.name);
      minus.addEventListener('click', function () { step(-1); }); plus.addEventListener('click', function () { step(1); });
      inp.addEventListener('input', dirty);
      box.appendChild(minus); box.appendChild(inp); box.appendChild(plus);
      if (edits) {
        var any = el('button', 'bl-btn dc-dial-any', 'any'); any.type = 'button';
        any.setAttribute('aria-label', 'No cap on ' + x.name);
        any.addEventListener('click', function () { inp.value = 'any'; dirty(); }); box.appendChild(any);
      }
      li.appendChild(lab); li.appendChild(box);
      li.appendChild(el('span', 'dc-dial-hint', edits ? 'A whole number, or any for no cap.' : x.name === 'questions' ? 'A whole number: a guide, not a limit.' : 'A whole number.'));
      li.lastChild.id = id + '-hint';
      inputs[x.name] = { input: inp, was: String(x.value) }; ul.appendChild(li);
    });
    sec.appendChild(ul);
    var save = el('button', 'bl-btn dc-dial-save', 'Save ' + (REPO_LABELS[r] || r) + ' dials'); save.type = 'button'; save.disabled = true;
    var msg = el('p', 'bl-note dc-dial-msg', ''); msg.setAttribute('role', 'status');
    function values() {
      var out = {}, bad = '';
      Object.keys(inputs).forEach(function (k) {
        var v = inputs[k].input.value.trim();
        if (v === inputs[k].was) return;
        if (v === 'any' && k.indexOf('edits:') === 0) out[k] = 'any';
        else if (/^\d+$/.test(v)) out[k] = parseInt(v, 10);
        else bad = bad || k;
      });
      return { out: out, bad: bad };
    }
    function dirty() {
      var v = values(); save.disabled = !!v.bad || !Object.keys(v.out).length;
      msg.className = 'bl-note dc-dial-msg' + (v.bad ? ' warn' : '');
      msg.textContent = v.bad ? 'The ' + v.bad + ' dial takes a whole number' + (v.bad.indexOf('edits:') === 0 ? ' or any.' : '.') : Object.keys(v.out).length ? 'Not saved yet.' : '';
    }
    save.addEventListener('click', async function () {
      var v = values(); if (v.bad || !Object.keys(v.out).length || busy) return;
      busy = true; save.disabled = true; msg.className = 'bl-note dc-dial-msg'; msg.textContent = 'Saving...';
      try {
        await api('/dials/' + r, { base: d.commit, values: v.out }, 'PUT');
        dialCard(sec, r, await api('/dials/' + r), 'Saved to main. The sweeps use it from tonight.');
      } catch (e) {
        if (e && e.status === 409 && e.dials) dialCard(sec, r, e, 'Someone changed these dials or main since you loaded them, so nothing was saved. Here are the latest.');
        else { msg.className = 'bl-note dc-dial-msg warn'; msg.textContent = (e && e.error) || 'The backlog service is not reachable.'; dirty(); }
      } finally { busy = false; }
    });
    sec.appendChild(save); sec.appendChild(msg);
  }

  async function openForecast() {
    cur = FORECAST; renderTabs(); busy = true; show('Loading...');
    $('dc-pick').hidden = true;
    try {
      var got = await Promise.all([api('/trends')].concat(repos.map(function (r) {
        return api('/dials/' + r).catch(function (e) { if (e && e.status === 404) return null; throw e; });
      })));
      var dials = {};
      repos.forEach(function (r, i) { dials[r] = got[i + 1] && got[i + 1].dials; });
      // the interval dial is this repo's; without it the past pace stands
      var dial = (dials['tavern-manager'] || []).filter(function (x) { return x.name === 'interval'; })[0];
      var today = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago' }).format(new Date());
      window.TavernTrends.forecast($('bl-body'), got[0], dial ? Number(dial.value) || null : null, today, dials, REPO_LABELS);
      history.replaceState(null, '', '#' + FORECAST);
      show('A projection, not a promise: it assumes the next week runs like the last.');
    } catch (e) { failed(e); } finally { busy = false; }
  }

  async function openDials() {
    cur = DIALS; renderTabs(); busy = true; show('Loading...');
    $('dc-pick').hidden = true;
    try {
      var got = await Promise.all(repos.map(function (r) {
        return api('/dials/' + r).catch(function (e) { if (e && e.status === 404) return null; throw e; });
      }));
      var body = $('bl-body'); body.innerHTML = '';
      repos.forEach(function (r, i) {
        var sec = el('section', 'bl-sec dc-dials-sec'); sec.setAttribute('data-repo', r);
        dialCard(sec, r, got[i]); body.appendChild(sec);
      });
      history.replaceState(null, '', '#' + DIALS);
      show("Each repo's SWEEP-DIALS.md on main: the numbers its nightly sweeps work to. Saving makes one commit to main.");
    } catch (e) { failed(e); } finally { busy = false; }
  }

  async function openSweeps() {
    cur = SWEEPS; renderTabs(); busy = true; show('Loading...');
    $('dc-pick').hidden = true;
    try {
      var d = await api('/sweeps'), body = $('bl-body');
      body.innerHTML = '';
      var live = el('section', 'bl-sec dc-live dc-sweeps-live'); liveRender(live, d.running, true); body.appendChild(live);
      if (d.pause !== undefined) body.appendChild(pauseBox(d.pause));  // undefined: an older service
      if (d.credits) body.appendChild(el('p', 'bl-note dc-credits', creditNote(d.credits)));
      if (d.day && d.day.rows.length) body.appendChild(dayMap(d.day));  // no day: an older service
      if (!d.sweeps.length) { body.appendChild(el('p', 'bl-note', 'The nightly script lists no sweeps.')); }
      var byRepo = {}, order = [];
      d.sweeps.forEach(function (w) { if (!byRepo[w.repo]) { byRepo[w.repo] = []; order.push(w.repo); } byRepo[w.repo].push(w); });
      order.forEach(function (r) {
        var sec = el('section', 'bl-sec dc-sweeps'); sec.setAttribute('data-repo', r);
        sec.appendChild(el('h2', '', REPO_LABELS[r] || r));
        var ul = el('ul', 'bl-list'); byRepo[r].forEach(function (w) { ul.appendChild(sweepRow(w)); });
        sec.appendChild(ul); body.appendChild(sec);
      });
      history.replaceState(null, '', '#' + SWEEPS);
      show(cycleNote(d.cycle, d.pause));
    } catch (e) { failed(e); } finally { busy = false; }
  }

  // Pause or resume the sweep cycle (PUT /api/backlog/pause).
  function pauseBox(p) {
    var box = el('div', 'dc-pause');
    var until = p && p.until ? ' until ' + p.until : '';
    var msg = el('p', 'bl-note', p ? 'Sweeps are paused' + until + '. A sweep already running finishes.' : 'Sweeps are on: the cycle starts one each slot.');
    var b = el('button', 'bl-btn dc-pause-btn', p ? 'Resume sweeps' : 'Pause sweeps'); b.type = 'button';
    b.addEventListener('click', async function () {
      b.disabled = true;
      try { await api('/pause', { paused: !p }, 'PUT'); } catch (e) { b.disabled = false; failed(e); return; }
      openSweeps();
    });
    box.appendChild(msg); box.appendChild(b);
    return box;
  }

  // What the sweeps have spent in usage credits (SWEEPS.md, The sweep cycle): the sessions' own estimates.
  function creditNote(c) {
    var usd = function (v) { return '$' + Number(v).toFixed(2); };
    var t = 'Usage credits (sweeps only, estimated): ' + usd(c.week_usd) + ' this week, ' + usd(c.today_usd) + ' today; cap $' + c.cap + ' a week (the credits dial).';
    if (!c.on) return t;
    var until = new Date(c.until * 1000).toLocaleString('en-US', { timeZone: 'America/Chicago', weekday: 'short', hour: 'numeric', minute: '2-digit' });
    return t + ' On credits until ' + until + (c.week_usd >= c.cap ? ': the sweeps wait until then.' : ': the sweeps run until the cap is spent.');
  }

  // Today's interval map: the runs so far, the one going, then each slot to come (/sweeps "day").
  var DAY_STATE = { ran: 'ran', failed: 'did not finish', running: 'running now', planned: 'planned', idle: 'no sweep' };
  function dayMap(day) {
    var sec = el('section', 'bl-sec dc-day'); sec.appendChild(el('h2', '', 'Today, ' + day.date));
    var ol = el('ol', 'dc-day-list');
    day.rows.forEach(function (x) {
      var li = el('li', 'dc-day-row dc-day-' + x.state);
      li.appendChild(el('span', 'dc-day-at', x.at));
      li.appendChild(el('span', 'dc-day-what', x.name ? (REPO_LABELS[x.repo] || x.repo || '') + (x.repo ? ': ' : '') + x.name : x.why || ''));
      li.appendChild(el('span', 'dc-day-state', DAY_STATE[x.state] || x.state));
      ol.appendChild(li);
    });
    sec.appendChild(ol);
    sec.appendChild(el('p', 'bl-note', 'Planned slots follow the cycle\'s rules as things stand: a run that overruns its slot starts the next one right after it.'));
    return sec;
  }

  // The sweep cycle's state (SWEEPS.md, The sweep cycle): its next slot and interval, the round so far.
  function cycleNote(c, paused) {
    if (paused) return 'Read-only, in run order. The sweep cycle is paused.';
    if (!c || !c.next) return 'Read-only, in run order. The sweep cycle has not started yet.';
    var t = 'Read-only, in run order. The sweep cycle: a slot every ' + c.interval + ' min (the interval dial, Dials tab); next slot ' + c.next.slice(11) + '.';
    if (c.done && c.done.length) t += ' This round so far: ' + c.done.length + ' sweep' + (c.done.length === 1 ? '' : 's') + '.';
    return t;
  }

  function logLabel(e) { return e.repo ? (REPO_LABELS[e.repo] || e.repo) + ': ' + e.sweep : e.sweep; }

  async function openLogs(want) {
    cur = LOGS; renderTabs(); busy = true; show('Loading...');
    try {
      if (!logList) logList = (await api('/logs')).logs;
      $('dc-branch-lab').hidden = true; $('dc-file-name').textContent = 'Log';
      var sel = $('dc-file'), groups = {}; sel.innerHTML = '';
      logList.forEach(function (e) {  // one group per night, newest first
        if (!groups[e.date]) { groups[e.date] = document.createElement('optgroup'); groups[e.date].label = e.date; sel.appendChild(groups[e.date]); }
        var o = document.createElement('option'); o.value = e.name;
        o.textContent = logLabel(e) + ', ' + (e.status || 'no status line');
        groups[e.date].appendChild(o);
      });
      if (!logList.length) { $('dc-pick').hidden = true; $('bl-body').innerHTML = ''; show('No sweep logs yet.'); return; }
      $('dc-pick').hidden = false;
      var names = logList.map(function (e) { return e.name; });
      sel.value = names.indexOf(want) > -1 ? want : names[0];
      busy = false;
      await openLog();
    } catch (e) { failed(e); } finally { busy = false; }
  }

  async function openLog() {
    var name = $('dc-file').value, body = $('bl-body'), e = null;
    logList.forEach(function (x) { if (x.name === name) e = x; });
    busy = true; show('Loading...');
    try {
      var d = await api('/logs/file?name=' + encodeURIComponent(name));
      body.innerHTML = '';
      var sec = document.createElement('section'); sec.className = 'bl-sec dc-doc';
      var h = document.createElement('h2'); h.textContent = logLabel(e) + ', ' + e.date;
      var meta = document.createElement('p'); meta.className = 'bl-note dc-log-meta' + (e.ok === false ? ' warn' : '');
      meta.textContent = e.started ? 'Started ' + e.started.slice(11) + ', ended ' + e.ended + ', ' + e.status + '.' : name;
      var pre = document.createElement('pre'); pre.className = 'dc-text'; pre.textContent = d.text;
      sec.appendChild(h); sec.appendChild(meta); sec.appendChild(pre); body.appendChild(sec);
      history.replaceState(null, '', '#' + [LOGS, '', name].map(encodeURIComponent).join('|'));
      show('');
    } catch (x) { failed(x); } finally { busy = false; }
  }

  function branchOf(repo, name) {
    var l = lists[repo] || [];
    for (var i = 0; i < l.length; i++) if (l[i].name === name) return l[i];
    return l[0] || null;
  }

  function fillFiles(br, want) {  // the doc menu, grouped by folder (top-level docs first)
    var sel = $('dc-file'); sel.innerHTML = '';
    var groups = {}, order = [];
    br.files.forEach(function (f) {
      var i = f.path.lastIndexOf('/'), g = i < 0 ? '' : f.path.slice(0, i);
      if (!(g in groups)) { groups[g] = []; order.push(g); }
      groups[g].push(f);
    });
    order.forEach(function (g) {
      var parent = sel;
      if (g) { parent = document.createElement('optgroup'); parent.label = g + '/'; sel.appendChild(parent); }
      groups[g].forEach(function (f) {
        var o = document.createElement('option'); o.value = f.path; o.textContent = g ? f.path.slice(g.length + 1) : f.path;
        parent.appendChild(o);
      });
    });
    var paths = br.files.map(function (f) { return f.path; });
    sel.value = paths.indexOf(want) > -1 ? want : (paths.indexOf('HANDOFF.md') > -1 ? 'HANDOFF.md' : paths[0] || '');
  }

  function fillBranches(repo, want) {
    var sel = $('dc-branch'); sel.innerHTML = '';
    (lists[repo] || []).forEach(function (b) {
      var o = document.createElement('option'); o.value = b.name; o.textContent = b.name + ' (' + b.files.length + ')';
      sel.appendChild(o);
    });
    var br = branchOf(repo, want);
    if (br) sel.value = br.name;
    return br;
  }

  async function openRepo(repo, wantBranch, wantPath) {
    if (repo === LOGS) return openLogs(wantPath);
    if (repo === SWEEPS) return openSweeps();
    if (repo === TRENDS) return openTrends();
    if (repo === DIALS) return openDials();
    if (repo === FORECAST) return openForecast();
    cur = repo; renderTabs(); busy = true; show('Loading...');
    $('dc-branch-lab').hidden = false; $('dc-file-name').textContent = 'Doc';
    try {
      if (!lists[repo]) lists[repo] = (await api('/docs/' + encodeURIComponent(repo))).branches;
      var br = fillBranches(repo, wantBranch || 'main');
      if (!br) { $('dc-pick').hidden = true; $('bl-body').innerHTML = ''; show('This repo has no branches to read.', true); return; }
      $('dc-pick').hidden = false;
      fillFiles(br, wantPath);
      busy = false;
      await openDoc();
    } catch (e) { failed(e); } finally { busy = false; }
  }

  async function openDoc() {
    if (cur === LOGS) return openLog();
    var branch = $('dc-branch').value, path = $('dc-file').value, body = $('bl-body');
    if (!path) { body.innerHTML = ''; show('No docs on this branch.'); return; }
    busy = true; show('Loading...');
    try {
      var d = await api('/docs/' + encodeURIComponent(cur) + '/file?branch=' + encodeURIComponent(branch) + '&path=' + encodeURIComponent(path));
      body.innerHTML = '';
      var sec = document.createElement('section'); sec.className = 'bl-sec dc-doc';
      var h = document.createElement('h2'); h.textContent = d.path;
      var meta = document.createElement('p'); meta.className = 'bl-note'; meta.textContent = (REPO_LABELS[cur] || cur) + ', ' + d.branch + ' at ' + d.commit.slice(0, 7);
      var pre = document.createElement('pre'); pre.className = 'dc-text'; pre.textContent = d.text;
      sec.appendChild(h); sec.appendChild(meta); sec.appendChild(pre); body.appendChild(sec);
      history.replaceState(null, '', '#' + [cur, branch, path].map(encodeURIComponent).join('|'));
      show('');
    } catch (e) { failed(e); } finally { busy = false; }
  }

  var sqlText = {};
  function sqlName(f) { var i = f.file.lastIndexOf('.'); return f.file.slice(0, i) + '-' + f.tag + f.file.slice(i); }

  function sqlRow(f) {
    var li = document.createElement('li'); li.className = 'bl-entry'; li.setAttribute('data-repo', f.repo);
    var what = document.createElement('span'); what.className = 'dc-sql-what';
    what.appendChild(document.createTextNode((REPO_LABELS[f.repo] || f.repo) + ': ' + f.file + ', ' + f.tag + (f.date ? ' (' + f.date.slice(0, 10) + ')' : '') + ', '));
    var c = document.createElement('span');
    c.className = f.changed ? 'changed' : '';
    c.textContent = f.previous == null ? 'first release with it' : f.changed ? 'changed since ' + f.previous + ': re-run it' : 'same as ' + f.previous;
    what.appendChild(c); li.appendChild(what);
    var tools = document.createElement('span'); tools.className = 'bl-tools';
    [['Download', 'dl'], ['Copy', 'cp']].forEach(function (x) {
      var b = document.createElement('button'); b.type = 'button'; b.className = 'bl-btn dc-sql-' + x[1]; b.textContent = x[0];
      b.addEventListener('click', function () { x[1] === 'dl' ? sqlDownload(f) : sqlCopy(f); });
      tools.appendChild(b);
    });
    li.appendChild(tools);
    return li;
  }

  async function sqlGet(f) {
    if (!(f.repo in sqlText)) sqlText[f.repo] = (await api('/sql/' + encodeURIComponent(f.repo))).text;
    return sqlText[f.repo];
  }

  async function sqlDownload(f) {
    try {
      var t = await sqlGet(f), a = document.createElement('a');
      a.href = URL.createObjectURL(new Blob([t], { type: 'application/sql' })); a.download = sqlName(f);
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 10000);
      show('Downloaded ' + sqlName(f) + '.');
    } catch (e) { failed(e); }
  }

  async function sqlCopy(f) {
    try {
      await navigator.clipboard.writeText(await sqlGet(f));
      show('Copied ' + f.file + ' (' + f.tag + '). Paste it into the Supabase SQL editor.');
    } catch (e) { e && e.error ? failed(e) : show('Copying was blocked here. Use Download instead.', true); }
  }

  async function loadSql() {  // the box stays hidden if the service has none or fails: the docs still work
    try {
      var files = (await api('/sql')).files || [];
      if (!files.length) return;
      var list = $('dc-sql-list'); list.innerHTML = '';
      files.forEach(function (f) { list.appendChild(sqlRow(f)); });
      var ch = files.filter(function (f) { return f.changed; });
      $('dc-sql-hint').textContent = ch.length ? '(' + ch.map(function (f) { return (REPO_LABELS[f.repo] || f.repo) + ' changed'; }).join(', ') + ')' : '';
      $('dc-sql').hidden = false;
      $('dc-sql').addEventListener('toggle', function () {  // fetch the text on open, so Copy works on the first tap
        if ($('dc-sql').open) files.forEach(function (f) { sqlGet(f).catch(function () {}); });
      });
    } catch (e) { /* no SQL box */ }
  }

  async function boot() {
    var want = (location.hash || '').slice(1).split('|').map(function (x) { try { return decodeURIComponent(x); } catch (e) { return ''; } });
    if (!ON_SWEEPS && SWEEP_TABS.indexOf(want[0]) > -1)
      return location.replace('sweeps.html' + location.hash);  // an old bookmark of a sweeps tab
    repos = await page.signIn();
    if (!repos) { repos = []; return; }
    if (ON_SWEEPS) return openRepo(SWEEP_TABS.indexOf(want[0]) > -1 ? want[0] : LOGS, want[1], want[2]);
    loadSql();
    openRepo(repos.indexOf(want[0]) > -1 ? want[0] : repos[0], want[1], want[2]);
  }

  $('dc-branch').addEventListener('change', function () {
    if (busy) return;
    var br = branchOf(cur, $('dc-branch').value), was = $('dc-file').value;
    fillFiles(br, was); openDoc();
  });
  $('dc-live-btn').addEventListener('click', liveToggle);
  $('dc-pub-btn').addEventListener('click', function () { if (pubBusy) return; if (pubRepo === cur) pubClose(); else pubPreview(); });
  $('dc-file').addEventListener('change', function () { if (!busy) openDoc(); });
  $('bl-reload').addEventListener('click', function () {
    if (busy || !cur) return;
    var b = $('dc-branch').value, p = $('dc-file').value;
    if (cur === LOGS) { logList = null; if (liveTimer) liveLoad(); return openLogs(p); }
    if (cur === SWEEPS) return openSweeps();
    if (cur === TRENDS) return openTrends();
    if (cur === DIALS) return openDials();
    if (cur === FORECAST) return openForecast();
    delete lists[cur]; openRepo(cur, b, p);
  });
  boot().catch(function () { stop('Something went wrong. Reload the page.'); });
})();
