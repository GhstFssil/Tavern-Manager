/* Nightly Sweep Questions (questions.html): dev accounts only, like the backlog editor, and through the same
   backlog service (/api/backlog), which checks the sign-in again on every request. It shows the open entries under
   "## Nightly Sweep Questions" in each repo's BACKLOG.md on main (the sweeps write them there: SWEEPS.md, For Ricky),
   each with a field for Ricky's answer, and saves the answers as `  - A (Ricky, YYYY-MM-DD): ...` lines under their
   entries, one commit per repo. An answer no sweep can carry out has a `  - Needs a session (YYYY-MM-DD): why` line
   from the sweep that found it: those cards are marked and counted at the top, for Ricky to do in a session he
   starts. It reads main afresh on every open, so it always shows what the last sweep left.
   Loads after backlog.js and uses its model (parseBacklog, replayEdits, ...). */
var QUESTIONS_HEAD = '## Nightly Sweep Questions';
var ANSWER_RE = /^\s+- A \(Ricky, \d{4}-\d{2}-\d{2}\): ?/;
var SESSION_RE = /^\s+- Needs a session \((\d{4}-\d{2}-\d{2})\): ?/;   // an answer no sweep can carry out (SWEEPS.md, Answers from Ricky)

/* ---------- model (no DOM; tests load this part in node) ---------- */
var QM = typeof module !== 'undefined' ? require('./backlog.js') : window;

function openQuestions(m) {  // open (unticked) entries in the section, in file order
  var h = QM.findHead(m, QUESTIONS_HEAD), out = [];
  if (h < 0) return out;
  for (var j = h + 1, end = QM.sectionEnd(m, h); j < end; j++) {
    var b = m.blocks[j];
    if (b.t === 'entry' && !QM.entryDone(b)) out.push(b);
  }
  return out;
}

// An entry is `(CYYMMDD) <tag>: the item; Q: ...; Rec: ... (NN%); where; asked ...` plus indented lines under it.
function questionParts(b) {
  var first = b.raw[0].replace(/^- \[[ xX]\] /, ''), p = { who: '', date: '', tag: '', item: '', q: '', rec: '', where: [], asked: '', answer: '', notes: [], session: '' };
  var head = /^\(([A-Z])(\d{6})\)\s+(?:([\w.&-]+):\s+)?/.exec(first);
  if (head) {
    p.who = head[1]; p.date = '20' + head[2].slice(0, 2) + '-' + head[2].slice(2, 4) + '-' + head[2].slice(4); p.tag = head[3] || '';
    first = first.slice(head[0].length);
  }
  var item = [], seenQ = false;
  first.split('; ').forEach(function (seg) {
    if (/^Q: /.test(seg)) { p.q = seg.slice(3); seenQ = true; }
    else if (/^Rec: /.test(seg)) { p.rec = seg.slice(5); seenQ = true; }
    else if (/^asked /.test(seg)) p.asked = seg.slice(6);
    else (seenQ ? p.where : item).push(seg);
  });
  p.item = item.join('; ');
  p.where = p.where.join('; ');
  b.raw.slice(1).forEach(function (l) {
    if (ANSWER_RE.test(l)) p.answer = l.replace(ANSWER_RE, '');
    else if (SESSION_RE.test(l)) p.session = l.replace(SESSION_RE, '') || 'no sweep can do it';
    else p.notes.push(l.trim().replace(/^- /, ''));
  });
  p.efficiency = /^Efficiency\b/i.test(p.item);
  return p;
}

function withAnswer(b, text, date) {  // the entry's lines with Ricky's answer replaced (empty text: removed)
  var raw = b.raw.filter(function (l) { return !ANSWER_RE.test(l); });
  var t = String(text).replace(/\s+/g, ' ').trim();
  if (t) raw.push('  - A (Ricky, ' + date + '): ' + t);
  return raw;
}

function chicagoDate(d) {  // YYYY-MM-DD, Chicago
  return new Intl.DateTimeFormat('en-CA', { timeZone: 'America/Chicago', year: 'numeric', month: '2-digit', day: '2-digit' }).format(d || new Date());
}

function recAnswer(rec) {  // what "Take the Rec" writes: the Rec's answer without its confidence
  return rec.replace(/\s*\(\d{1,3}%\)\s*$/, '').trim() || 'yes';
}

if (typeof module !== 'undefined') {
  module.exports = { openQuestions: openQuestions, questionParts: questionParts, withAnswer: withAnswer, chicagoDate: chicagoDate, recAnswer: recAnswer };
}

/* ---------- page ---------- */
if (typeof document !== 'undefined') (function () {
  var sb = null, repos = [], cur = '', state = {}, busy = false;
  var $ = function (id) { return document.getElementById(id); };

  function show(msg, warn) { var el = $('bl-msg'); el.textContent = msg || ''; el.className = 'bl-msg' + (warn ? ' warn' : ''); }
  function model(repo) { var s = state[repo]; return s.model || (s.model = QM.parseBacklog(s.text)); }  // state[repo] is replaced whenever its text is

  function edits(repo) {  // the answers changed on this tab, as backlog edits
    var s = state[repo], out = [], today = chicagoDate();
    if (!s) return out;
    openQuestions(model(repo)).forEach(function (b) {
      var key = QM.blockKey(b);
      if (!(key in s.drafts)) return;
      var raw = withAnswer(b, s.drafts[key], today);
      if (raw.join('\n') !== key) out.push({ op: 'edit', key: key, raw: raw });
    });
    return out;
  }
  function dirty(repo) { return edits(repo).length > 0; }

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
    $('bl-tabs').innerHTML = ''; $('bl-body').innerHTML = ''; $('bl-bar').hidden = true;
    var p = document.createElement('p'); p.className = 'bl-stop'; p.textContent = msg;
    var a = document.createElement('a'); a.href = './'; a.className = 'acct-btn'; a.textContent = 'Back to the Tavern';
    $('bl-body').appendChild(p); $('bl-body').appendChild(a);
  }

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }

  function renderTabs() {
    var box = $('bl-tabs'); box.innerHTML = '';
    repos.forEach(function (r) {
      var b = el('button', 'bl-tab' + (r === cur ? ' on' : ''));
      b.type = 'button'; b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', r === cur ? 'true' : 'false'); b.setAttribute('data-repo', r);
      var n = state[r] && !state[r].error ? openQuestions(model(r)).length : null;
      b.textContent = (REPO_LABELS[r] || r) + (n == null ? '' : ' (' + n + ')') + (dirty(r) ? ' *' : '');
      b.addEventListener('click', function () { openRepo(r); });
      box.appendChild(b);
    });
  }

  function renderBar() {
    var n = edits(cur).length;
    $('bl-bar').hidden = !n;
    if (n) $('bl-count').textContent = n + (n === 1 ? ' answer to save' : ' answers to save');
  }

  function card(b) {
    var s = state[cur], key = QM.blockKey(b), p = questionParts(b);
    var li = el('li', 'q-card' + (p.efficiency ? ' eff' : '') + (p.answer ? ' answered' : '') + (p.session ? ' session' : ''));
    var meta = [p.tag || 'sweep', p.date].filter(Boolean).join(' · ') + (p.asked ? ' · asked ' + p.asked : '');
    li.appendChild(el('p', 'q-meta', meta));
    li.appendChild(el('p', 'q-item', p.item));
    if (p.q) li.appendChild(el('p', 'q-q', p.q));
    if (p.rec) li.appendChild(el('p', 'q-rec', 'Rec: ' + p.rec));
    if (p.where) li.appendChild(el('p', 'q-where', p.where));
    p.notes.forEach(function (n) { li.appendChild(el('p', 'q-where', n)); });
    if (p.session) li.appendChild(el('p', 'q-session', 'Needs a session you start: ' + p.session));
    var lab = el('label', 'q-ans', p.session ? 'Your answer (saved; no sweep can carry it out)' : p.answer ? 'Your answer (saved; the next sweep acts on it)' : 'Your answer');
    var ta = el('textarea');
    ta.rows = 2; ta.value = key in s.drafts ? s.drafts[key] : p.answer;
    ta.addEventListener('input', function () { s.drafts[key] = ta.value; renderTabs(); renderBar(); });
    lab.appendChild(ta); li.appendChild(lab);
    if (p.rec) {
      var row = el('div', 'acct-row');
      var take = el('button', 'acct-btn alt q-take', 'Take the Rec');
      take.type = 'button';
      take.addEventListener('click', function () { ta.value = recAnswer(p.rec); s.drafts[key] = ta.value; renderTabs(); renderBar(); });
      row.appendChild(take); li.appendChild(row);
    }
    return li;
  }

  function render() {
    renderTabs(); renderBar();
    var body = $('bl-body'); body.innerHTML = '';
    var s = state[cur];
    if (!s) return;
    if (s.error) { body.appendChild(el('p', 'bl-stop', s.error)); return; }
    var qs = openQuestions(model(cur));
    if (!qs.length) { body.appendChild(el('p', 'bl-stop', 'No open questions from the sweeps here.')); return; }
    var ns = qs.filter(function (b) { return questionParts(b).session; }).length;
    if (ns) body.appendChild(el('p', 'q-sessions', ns + (ns === 1 ? ' answer needs' : ' answers need') + ' a session you start: no sweep can carry ' + (ns === 1 ? 'it' : 'them') + ' out (marked below).'));
    var list = el('ul', 'bl-list q-list');
    qs.forEach(function (b) { list.appendChild(card(b)); });
    body.appendChild(list);
  }

  async function load(repo) {
    try {
      var j = await api('GET', '/' + encodeURIComponent(repo));
      state[repo] = { commit: j.commit, text: j.text, drafts: {} };
    } catch (e) {
      if (e && (e.status === 401 || e.status === 403)) throw e;
      state[repo] = { error: (e && e.error) || 'Could not load this backlog.', drafts: {} };
    }
  }

  function openRepo(repo) {
    if (busy) return;
    cur = repo;
    try { history.replaceState(null, '', '#' + repo); } catch (e) { /* file:// or old browser */ }
    show(''); render();
  }

  function failed(e) {
    if (e && (e.status === 401 || e.status === 403)) return stop(e.error || 'Dev accounts only.');
    show((e && e.error) || 'Something went wrong. Try again.', true);
  }

  async function save() {
    var s = state[cur], es = edits(cur);
    if (busy || !es.length) return;
    busy = true; $('bl-save').disabled = true; show('Saving...');
    var text = QM.serializeBacklog(QM.replayEdits(s.text, es).model);
    var summary = 'Nightly Sweep Questions: ' + es.length + (es.length === 1 ? ' answer' : ' answers');
    try {
      var j = await api('PUT', '/' + encodeURIComponent(cur), { base: s.commit, text: text, summary: summary });
      state[cur] = { commit: j.commit, text: text, drafts: {} };
      show('Saved to main. The next sweep acts on it.');
    } catch (e) {
      if (e && e.status === 409 && typeof e.text === 'string') {
        var r = QM.replayEdits(e.text, es), drafts = {};
        r.kept.forEach(function (x) { drafts[x.key] = s.drafts[x.key]; });
        state[cur] = { commit: e.commit, text: e.text, drafts: drafts };
        show('This backlog changed since you loaded it (maybe a sweep). Your answers are on the latest copy' +
             (r.lost.length ? ' (' + r.lost.length + ' could not be: its question was changed or removed)' : '') + '. Check, then Save again.', true);
      } else if (e && e.status === 422) {
        s.drafts = {}; show('Nothing to save: the backlog is already like this.');
      } else failed(e);
    } finally { busy = false; $('bl-save').disabled = false; render(); }
  }

  async function loadAll() {
    busy = true; show('Loading...');
    try { await Promise.all(repos.map(load)); show(''); } catch (e) { failed(e); busy = false; return false; }
    busy = false; return true;
  }

  async function boot() {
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
    if (d.error || d.data !== true) return stop('Nightly Sweep Questions are for dev accounts only.');
    try {
      var j = await api('GET', '/repos');
      repos = j.repos.slice().sort(function (a, b) {
        var x = REPO_ORDER.indexOf(a), y = REPO_ORDER.indexOf(b);
        return (x < 0 ? 99 : x) - (y < 0 ? 99 : y) || (a < b ? -1 : 1);
      });
    } catch (e) { return e && (e.status === 401 || e.status === 403) ? stop(e.error) : stop((e && e.error) || 'The backlog service is not reachable.'); }
    if (!repos.length) return stop('No repos found.');
    if (!(await loadAll())) return;
    var want = decodeURIComponent((location.hash || '').slice(1));
    openRepo(repos.indexOf(want) > -1 ? want : repos[0]);
  }

  $('bl-save').addEventListener('click', save);
  $('bl-discard').addEventListener('click', function () {
    if (busy || !state[cur] || !confirm('Discard the unsaved answers on this tab?')) return;
    state[cur].drafts = {}; show(''); render();
  });
  $('bl-reload').addEventListener('click', async function () {
    if (busy || !repos.length) return;
    if (repos.some(dirty) && !confirm('Load the latest copies? Unsaved answers are lost.')) return;
    if (await loadAll()) render();
  });
  window.addEventListener('beforeunload', function (e) {
    if (repos.some(dirty)) { e.preventDefault(); e.returnValue = ''; }
  });
  boot().catch(function () { stop('Something went wrong. Reload the page.'); });
})();
