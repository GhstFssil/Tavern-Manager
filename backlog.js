/* The Tavern backlog editor (Task: Tavern server, C2). Dev accounts only; the backlog service
   (tools/backlog-service, at /api/backlog on this site) checks the sign-in again on every request.
   A backlog is kept as its lines: entries (`- [ ] ...` plus indented lines under them), headings and
   other text. Only entries change; every other line stays exactly as it was. Unsaved changes are a
   list of edits replayed on the loaded copy, so after a 409 they can be replayed on the latest one.
   Search for the "---------- name ----------" markers to find a section. */
var BACKLOG_API = '/api/backlog';
var REPO_LABELS = { 'tavern-manager': 'Tavern', 'poly-runner': 'Poly Runner', 'bsh-companion': 'Bloodsoup Hell', 'lifebrained': 'Lifebrained' };
var REPO_ORDER = ['tavern-manager', 'poly-runner', 'bsh-companion', 'lifebrained'];

/* ---------- model (no DOM; tests load this part in node) ---------- */
var HEAD_RE = /^(#{1,6})\s+(.*)$/, ENTRY_RE = /^- \[( |x|X)\] /;

function parseBacklog(text) {
  var lines = text.split('\n'), trail = text.slice(-1) === '\n', blocks = [];
  if (trail) lines.pop();
  for (var i = 0; i < lines.length; i++) {
    var line = lines[i], h = HEAD_RE.exec(line);
    if (h) { blocks.push({ t: 'head', level: h[1].length, title: h[2], raw: [line] }); continue; }
    if (ENTRY_RE.test(line)) {
      var raw = [line];
      while (i + 1 < lines.length && /^\s+\S/.test(lines[i + 1])) raw.push(lines[++i]);
      blocks.push({ t: 'entry', raw: raw });
      continue;
    }
    blocks.push({ t: 'text', raw: [line] });
  }
  return { blocks: blocks, trail: trail };
}

function serializeBacklog(m) {
  var out = [];
  m.blocks.forEach(function (b) { out.push.apply(out, b.raw); });
  return out.join('\n') + (m.trail ? '\n' : '');
}

function cloneModel(m) {
  return { trail: m.trail, blocks: m.blocks.map(function (b) { return { t: b.t, level: b.level, title: b.title, raw: b.raw.slice() }; }) };
}

function blockKey(b) { return b.raw.join('\n'); }
function entryDone(b) { return /^- \[[xX]\]/.test(b.raw[0]); }
function entryText(b) {
  return [b.raw[0].slice(6)].concat(b.raw.slice(1).map(function (l) { return l.replace(/^ {2}/, ''); })).join('\n');
}
function entryRaw(done, text) {
  var lines = String(text).replace(/\r\n?/g, '\n').split('\n').map(function (l) { return l.replace(/\s+$/, ''); })
    .filter(function (l, i) { return i === 0 || l.trim(); });
  var raw = ['- [' + (done ? 'x' : ' ') + '] ' + lines[0].trim()];
  lines.slice(1).forEach(function (l) { raw.push(/^\s/.test(l) ? l : '  ' + l); });
  return raw;
}

function findEntry(m, key) {
  for (var i = 0; i < m.blocks.length; i++) if (m.blocks[i].t === 'entry' && blockKey(m.blocks[i]) === key) return i;
  return -1;
}
function findHead(m, key) {
  for (var i = 0; i < m.blocks.length; i++) if (m.blocks[i].t === 'head' && m.blocks[i].raw[0] === key) return i;
  return -1;
}
function sectionOf(m, i) {  // index of the heading an entry sits under (-1: above every heading)
  for (var j = i - 1; j >= 0; j--) if (m.blocks[j].t === 'head') return j;
  return -1;
}
function sectionEnd(m, h) {  // first index past the section that starts at heading h
  for (var j = h + 1; j < m.blocks.length; j++) if (m.blocks[j].t === 'head') return j;
  return m.blocks.length;
}
function insertAt(m, h) {  // after the section's last entry; with none, after the heading and the text right under it
  var end = sectionEnd(m, h), last = -1;
  for (var j = h + 1; j < end; j++) if (m.blocks[j].t === 'entry') last = j;
  if (last > -1) return last + 1;
  var p = h + 1;
  while (p < end && m.blocks[p].t === 'text' && m.blocks[p].raw[0].trim()) p++;
  return p;
}

// One edit: {op:'add', section, raw} | {op:'edit', key, raw} | {op:'del', key} | {op:'move', key, dir} | {op:'moveTo', key, section}.
// Returns false (and leaves m alone) when the edit no longer fits, e.g. its entry was changed elsewhere.
function applyEdit(m, e) {
  var i, h, j, step, b;
  if (e.op === 'add') {
    h = findHead(m, e.section);
    if (h < 0) return false;
    m.blocks.splice(insertAt(m, h), 0, { t: 'entry', raw: e.raw.slice() });
    return true;
  }
  i = findEntry(m, e.key);
  if (i < 0) return false;
  if (e.op === 'edit') { m.blocks[i] = { t: 'entry', raw: e.raw.slice() }; return true; }
  if (e.op === 'del') { m.blocks.splice(i, 1); return true; }
  if (e.op === 'move') {
    h = sectionOf(m, i); step = e.dir < 0 ? -1 : 1;
    for (j = i + step; j >= 0 && j < m.blocks.length && m.blocks[j].t !== 'head'; j += step) {
      if (m.blocks[j].t === 'entry') { b = m.blocks[i]; m.blocks[i] = m.blocks[j]; m.blocks[j] = b; return true; }
    }
    return false;
  }
  if (e.op === 'moveTo') {
    if (findHead(m, e.section) < 0) return false;
    b = m.blocks.splice(i, 1)[0];
    h = findHead(m, e.section);
    m.blocks.splice(insertAt(m, h), 0, b);
    return true;
  }
  return false;
}

function replayEdits(text, edits) {
  var m = parseBacklog(text), kept = [], lost = [];
  edits.forEach(function (e) { (applyEdit(m, e) ? kept : lost).push(e); });
  return { model: m, kept: kept, lost: lost };
}

function chicagoStamp(d) {  // (RYYMMDD) for a new entry, Chicago date
  var p = new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: '2-digit', month: '2-digit', day: '2-digit' }).formatToParts(d || new Date());
  var get = function (t) { return p.filter(function (x) { return x.type === t; })[0].value; };
  return '(R' + get('year') + get('month') + get('day') + ')';
}

function describeEdits(edits) {
  if (edits.length === 1) {
    var e = edits[0], words = { add: 'added', edit: 'edited', del: 'deleted', move: 'moved', moveTo: 'moved' }[e.op];
    var s = (e.raw ? e.raw[0] : e.key.split('\n')[0]).replace(ENTRY_RE, '');
    if (e.op === 'moveTo') words += ' to ' + e.section.replace(/^#+\s*/, '');
    return words + ' "' + (s.length > 60 ? s.slice(0, 57) + '...' : s) + '"';
  }
  var n = { add: 0, edit: 0, del: 0, move: 0 };
  edits.forEach(function (x) { n[x.op === 'moveTo' ? 'move' : x.op]++; });
  return [['added', n.add], ['edited', n.edit], ['deleted', n.del], ['moved', n.move]]
    .filter(function (x) { return x[1]; }).map(function (x) { return x[0] + ' ' + x[1]; }).join(', ') + ' entries';
}

if (typeof module !== 'undefined') {
  module.exports = { parseBacklog: parseBacklog, serializeBacklog: serializeBacklog, applyEdit: applyEdit, replayEdits: replayEdits,
    entryRaw: entryRaw, entryText: entryText, chicagoStamp: chicagoStamp, describeEdits: describeEdits, cloneModel: cloneModel,
    findHead: findHead, sectionEnd: sectionEnd, blockKey: blockKey, entryDone: entryDone };
}

/* ---------- the dev pages' shared parts (backlog.html, questions.html, docs.html, sweeps.html) ---------- */
// The sign-in and service helpers those pages share: api(method, path, body) asks the backlog service as the
// signed-in account, stop(msg) replaces the page with a message, and signIn() resolves to the repos in the
// Tavern's order, or to nothing after stopping the page (notDev: what a user account is told).
function devPage(notDev) {
  var sb = null;
  var $ = function (id) { return document.getElementById(id); };

  async function token() {
    var s = await sb.auth.getSession();
    return s.data && s.data.session ? s.data.session.access_token : '';
  }

  async function api(method, path, body) {
    var t = await token();
    if (!t) throw { status: 401, error: 'Sign in again on the front page.' };
    var r = await fetch(BACKLOG_API + path, {
      method: method, cache: 'no-store',
      headers: Object.assign({ Authorization: 'Bearer ' + t }, body ? { 'Content-Type': 'application/json' } : {}),
      body: body ? JSON.stringify(body) : undefined
    });
    var j = {};
    try { j = await r.json(); } catch (e) { j = { error: 'The backlog service did not answer (' + r.status + ').' }; }
    if (!r.ok) { j.status = r.status; throw j; }
    return j;
  }

  function stop(msg) {
    $('bl-tabs').innerHTML = ''; $('bl-body').innerHTML = '';
    ['bl-bar', 'dc-pick'].forEach(function (id) { if ($(id)) $(id).hidden = true; });
    var p = document.createElement('p'); p.className = 'bl-stop'; p.textContent = msg;
    var a = document.createElement('a'); a.href = './'; a.className = 'acct-btn'; a.textContent = 'Back to the Tavern';
    $('bl-body').appendChild(p); $('bl-body').appendChild(a);
  }

  async function signIn() {
    var cfg = window.TAVERN_CONFIG || {};
    var url = (cfg.tavernUrl || '').trim(), key = (cfg.tavernKey || '').trim();
    if (!url || !key) return stop('The Tavern sign-in is not set up on this site.');
    await new Promise(function (done) {
      var s = document.createElement('script'); s.src = 'vendor/supabase.js';
      s.onload = done; s.onerror = done; document.head.appendChild(s);
    });
    if (!window.supabase) return stop('The sign-in library did not load. Try again.');
    sb = window.supabase.createClient(url, key);
    var s = await sb.auth.getSession();
    if (!s.data || !s.data.session) return stop('Sign in with a dev account on the front page first.');
    var d = await sb.rpc('is_dev');
    if (d.error || d.data !== true) return stop(notDev);
    var repos;
    try {
      repos = (await api('GET', '/repos')).repos.slice().sort(function (a, b) {
        var x = REPO_ORDER.indexOf(a), y = REPO_ORDER.indexOf(b);
        return (x < 0 ? 99 : x) - (y < 0 ? 99 : y) || (a < b ? -1 : 1);
      });
    } catch (e) { return e && (e.status === 401 || e.status === 403) ? stop(e.error) : stop((e && e.error) || 'The backlog service is not reachable.'); }
    if (!repos.length) return stop('No repos found.');
    return repos;
  }

  return { api: api, stop: stop, signIn: signIn };
}

/* ---------- page (backlog.html only; questions.html loads this file for the model) ---------- */
if (typeof document !== 'undefined' && document.getElementById('bl-undo')) (function () {
  var repos = [], cur = '', state = {}, busy = false, editing = null;
  var page = devPage('The backlog editor is for dev accounts only.'), api = page.api, stop = page.stop;
  var $ = function (id) { return document.getElementById(id); };

  function show(msg, warn) { var el = $('bl-msg'); el.textContent = msg || ''; el.className = 'bl-msg' + (warn ? ' warn' : ''); }
  function view(repo) { var s = state[repo]; return s ? replayEdits(s.text, s.edits).model : null; }
  function dirty(repo) { return !!(state[repo] && state[repo].edits.length); }

  function renderTabs() {
    var box = $('bl-tabs'); box.innerHTML = '';
    repos.forEach(function (r) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'bl-tab' + (r === cur ? ' on' : ''); b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', r === cur ? 'true' : 'false'); b.setAttribute('data-repo', r);
      b.textContent = (REPO_LABELS[r] || r) + (dirty(r) ? ' *' : '');
      b.addEventListener('click', function () { openRepo(r); });
      box.appendChild(b);
    });
  }

  function renderBar() {
    var s = state[cur], n = s ? s.edits.length : 0;
    $('bl-bar').hidden = !n;
    if (!n) return;
    $('bl-count').textContent = n + (n === 1 ? ' unsaved change' : ' unsaved changes');
    var sum = $('bl-summary');
    if (!s.summaryTouched) sum.value = describeEdits(s.edits);
  }

  function addEdit(e) {
    state[cur].edits.push(e);
    editing = null;
    render();
  }

  function btn(label, title, fn, cls) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'bl-btn' + (cls ? ' ' + cls : ''); b.textContent = label;
    b.title = title; b.setAttribute('aria-label', title);
    b.addEventListener('click', fn);
    return b;
  }

  function editor(initial, onOk) {
    var f = document.createElement('form'); f.className = 'bl-edit';
    var ta = document.createElement('textarea'); ta.value = initial; ta.rows = Math.min(8, Math.max(2, Math.ceil(initial.length / 40)));
    ta.setAttribute('aria-label', 'Entry text');
    var row = document.createElement('div'); row.className = 'acct-row';
    var ok = document.createElement('button'); ok.type = 'submit'; ok.className = 'acct-btn'; ok.textContent = 'OK';
    var no = document.createElement('button'); no.type = 'button'; no.className = 'acct-btn alt'; no.textContent = 'Cancel';
    no.addEventListener('click', function () { editing = null; render(); });
    f.addEventListener('submit', function (e) { e.preventDefault(); if (ta.value.trim()) onOk(ta.value); });
    ta.addEventListener('keydown', function (e) { if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) { e.preventDefault(); f.requestSubmit(); } });
    row.appendChild(ok); row.appendChild(no); f.appendChild(ta); f.appendChild(row);
    setTimeout(function () { ta.focus(); ta.setSelectionRange(ta.value.length, ta.value.length); }, 0);
    return f;
  }

  function drawSection(head, blocks, heads) {
    var sec = document.createElement('section'); sec.className = 'bl-sec lv' + head.level;
    var h = document.createElement('h2'); h.textContent = head.title; sec.appendChild(h);
    var list = document.createElement('ul'); list.className = 'bl-list'; sec.appendChild(list);
    var add = head.raw[0];
    if (editing && editing.add === add) {
      sec.appendChild(editor(chicagoStamp() + ' ', function (v) { addEdit({ op: 'add', section: add, raw: entryRaw(false, v) }); }));
    } else {
      sec.appendChild(btn('+ Add', 'Add an entry to ' + head.title, function () { editing = { add: add }; render(); }, 'bl-add'));
    }
    blocks.forEach(function (b) {
      if (b.t === 'text') {
        if (!b.raw[0].trim()) return;
        var li0 = document.createElement('li'); li0.className = 'bl-note'; li0.textContent = b.raw[0]; list.appendChild(li0);
        return;
      }
      var key = blockKey(b), done = entryDone(b);
      var li = document.createElement('li'); li.className = 'bl-entry' + (done ? ' done' : '');
      if (editing && editing.key === key) {
        li.appendChild(editor(entryText(b), function (v) {
          var raw = entryRaw(done, v);
          if (raw.join('\n') === key) { editing = null; render(); } else addEdit({ op: 'edit', key: key, raw: raw });
        }));
        list.appendChild(li);
        return;
      }
      var cb = document.createElement('input'); cb.type = 'checkbox'; cb.checked = done; cb.className = 'bl-check';
      cb.setAttribute('aria-label', 'Done');
      cb.addEventListener('change', function () { addEdit({ op: 'edit', key: key, raw: entryRaw(cb.checked, entryText(b)) }); });
      var tx = document.createElement('button'); tx.type = 'button'; tx.className = 'bl-text'; tx.textContent = entryText(b);
      tx.title = 'Edit'; tx.addEventListener('click', function () { editing = { key: key }; render(); });
      var tools = document.createElement('div'); tools.className = 'bl-tools';
      tools.appendChild(btn('▲', 'Move up', function () { addEdit({ op: 'move', key: key, dir: -1 }); }));
      tools.appendChild(btn('▼', 'Move down', function () { addEdit({ op: 'move', key: key, dir: 1 }); }));
      var sel = document.createElement('select'); sel.className = 'bl-to'; sel.setAttribute('aria-label', 'Move to section');
      sel.innerHTML = '<option value="">Move to...</option>';
      heads.forEach(function (hk) { var o = document.createElement('option'); o.value = hk; o.textContent = hk.replace(/^#+\s*/, ''); sel.appendChild(o); });
      sel.addEventListener('change', function () {
        var to = sel.value; sel.value = '';  // this section may be kept as drawn
        if (to) addEdit({ op: 'moveTo', key: key, section: to });
      });
      tools.appendChild(sel);
      tools.appendChild(btn('✕', 'Delete', function () { addEdit({ op: 'del', key: key }); }, 'bl-del'));
      li.appendChild(cb); li.appendChild(tx); li.appendChild(tools);
      list.appendChild(li);
    });
    return sec;
  }

  // Redraws only the sections that changed (their lines, the Move to choices or an open editor): the rest stay
  // as they are, so an edit in a long backlog doesn't rebuild all of it.
  function render() {
    renderTabs(); renderBar();
    var body = $('bl-body'), m = view(cur), heads = [], secs = [], sec = null;
    if (!m) { body.innerHTML = ''; return; }
    m.blocks.forEach(function (b) {  // the file's title and lines above the first section are left alone
      if (b.t !== 'head') { if (sec) sec.blocks.push(b); return; }
      if (b.level < 2) { sec = null; return; }
      heads.push(b.raw[0]); sec = { head: b, blocks: [] }; secs.push(sec);
    });
    secs.forEach(function (x, i) {
      var open = editing && (editing.add === x.head.raw[0] || x.blocks.some(function (b) { return b.t === 'entry' && blockKey(b) === editing.key; }));
      var sig = JSON.stringify([heads, x.head.raw[0], x.blocks.map(function (b) { return b.raw; }), open ? editing : 0]);
      var old = body.children[i];
      if (old && old.blSig === sig) return;
      var node = drawSection(x.head, x.blocks, heads);
      node.blSig = sig;
      if (old) body.replaceChild(node, old); else body.appendChild(node);
    });
    while (body.children.length > secs.length) body.removeChild(body.lastChild);
  }

  async function load(repo) {
    var j = await api('GET', '/' + encodeURIComponent(repo));
    state[repo] = { commit: j.commit, text: j.text, edits: [], summaryTouched: false };
  }

  async function openRepo(repo) {
    if (busy) return;
    cur = repo; editing = null;
    try { history.replaceState(null, '', '#' + repo); } catch (e) { /* file:// or old browser */ }
    if (!state[repo]) {
      busy = true; show('Loading...'); render();
      try { await load(repo); show(''); } catch (e) { failed(e); } finally { busy = false; }
    } else show('');
    render();
  }

  function failed(e) {
    if (e && (e.status === 401 || e.status === 403)) return stop(e.error || 'Dev accounts only.');
    show((e && e.error) || 'Something went wrong. Try again.', true);
  }

  async function save() {
    var s = state[cur];
    if (busy || !s || !s.edits.length) return;
    var summary = $('bl-summary').value.trim();
    if (!summary) { show('Say briefly what changed.', true); $('bl-summary').focus(); return; }
    busy = true; $('bl-save').disabled = true; show('Saving...');
    var text = serializeBacklog(view(cur));
    try {
      var j = await api('PUT', '/' + encodeURIComponent(cur), { base: s.commit, text: text, summary: summary });
      state[cur] = { commit: j.commit, text: text, edits: [], summaryTouched: false };
      show('Saved to main.');
    } catch (e) {
      if (e && e.status === 409 && typeof e.text === 'string') {
        var r = replayEdits(e.text, s.edits);
        state[cur] = { commit: e.commit, text: e.text, edits: r.kept, summaryTouched: s.summaryTouched };
        show('Someone else changed this backlog since you loaded it. Your changes are now on top of the latest copy' +
             (r.lost.length ? ' (' + r.lost.length + ' could not be: its entry was changed or removed)' : '') + '. Check, then Save again.', true);
      } else if (e && e.status === 422) {
        state[cur].edits = []; show('Nothing to save: the backlog is already like this.');
      } else failed(e);
    } finally { busy = false; $('bl-save').disabled = false; render(); }
  }

  async function boot() {
    repos = await page.signIn();
    if (!repos) { repos = []; return; }
    var want = decodeURIComponent((location.hash || '').slice(1));
    openRepo(repos.indexOf(want) > -1 ? want : repos[0]);
  }

  $('bl-save').addEventListener('click', save);
  $('bl-undo').addEventListener('click', function () { if (busy) return; state[cur].edits.pop(); editing = null; render(); });
  $('bl-discard').addEventListener('click', function () {
    if (busy || !confirm('Discard every unsaved change to this backlog?')) return;
    state[cur].edits = []; state[cur].summaryTouched = false; editing = null; show(''); render();
  });
  $('bl-reload').addEventListener('click', async function () {
    if (busy || !cur) return;
    if (dirty(cur) && !confirm('Load the latest copy? Your unsaved changes here are lost.')) return;
    busy = true; show('Loading...');
    try { await load(cur); show(''); } catch (e) { failed(e); } finally { busy = false; editing = null; render(); }
  });
  $('bl-summary').addEventListener('input', function () { if (state[cur]) state[cur].summaryTouched = true; });
  window.addEventListener('beforeunload', function (e) {
    if (repos.some(dirty)) { e.preventDefault(); e.returnValue = ''; }
  });
  boot().catch(function () { stop('Something went wrong. Reload the page.'); });
})();
