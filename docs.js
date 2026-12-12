/* Docs (docs.html): dev accounts only, read-only. Every .md file of each repo on main, next and each Nightly-*
   branch (the sweep reports are there), through the backlog service (/api/backlog/docs/...), which checks the
   sign-in again on every request. Loads after backlog.js for BACKLOG_API, REPO_LABELS and REPO_ORDER. The address
   keeps the open doc (#repo|branch|path), so a doc can be bookmarked or reloaded. */
(function () {
  var sb = null, repos = [], cur = '', lists = {}, busy = false;
  var $ = function (id) { return document.getElementById(id); };

  function show(msg, warn) { var el = $('bl-msg'); el.textContent = msg || ''; el.className = 'bl-msg' + (warn ? ' warn' : ''); }

  async function token() {
    var s = await sb.auth.getSession();
    return s.data && s.data.session ? s.data.session.access_token : '';
  }

  async function api(path) {
    var t = await token();
    if (!t) throw { status: 401, error: 'Sign in again on the front page.' };
    var r = await fetch(BACKLOG_API + path, { cache: 'no-store', headers: { Authorization: 'Bearer ' + t } });
    var j = {};
    try { j = await r.json(); } catch (e) { j = { error: 'The backlog service did not answer (' + r.status + ').' }; }
    if (!r.ok) { j.status = r.status; throw j; }
    return j;
  }

  function stop(msg) {
    $('bl-tabs').innerHTML = ''; $('bl-body').innerHTML = ''; $('dc-pick').hidden = true;
    var p = document.createElement('p'); p.className = 'bl-stop'; p.textContent = msg;
    var a = document.createElement('a'); a.href = './'; a.className = 'acct-btn'; a.textContent = 'Back to the Tavern';
    $('bl-body').appendChild(p); $('bl-body').appendChild(a);
  }

  function failed(e) { show((e && e.error) || 'The backlog service is not reachable.', true); }

  function renderTabs() {
    var box = $('bl-tabs'); box.innerHTML = '';
    repos.forEach(function (r) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = 'bl-tab' + (r === cur ? ' on' : ''); b.setAttribute('role', 'tab');
      b.setAttribute('aria-selected', r === cur ? 'true' : 'false'); b.setAttribute('data-repo', r);
      b.textContent = REPO_LABELS[r] || r;
      b.addEventListener('click', function () { if (!busy) openRepo(r); });
      box.appendChild(b);
    });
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
    cur = repo; renderTabs(); busy = true; show('Loading...');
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
    if (d.error || d.data !== true) return stop('The docs are for dev accounts only.');
    try {
      var j = await api('/repos');
      repos = j.repos.slice().sort(function (a, b) {
        var x = REPO_ORDER.indexOf(a), y = REPO_ORDER.indexOf(b);
        return (x < 0 ? 99 : x) - (y < 0 ? 99 : y) || (a < b ? -1 : 1);
      });
    } catch (e) { return e && (e.status === 401 || e.status === 403) ? stop(e.error) : stop((e && e.error) || 'The backlog service is not reachable.'); }
    if (!repos.length) return stop('No repos found.');
    var want = (location.hash || '').slice(1).split('|').map(function (x) { try { return decodeURIComponent(x); } catch (e) { return ''; } });
    openRepo(repos.indexOf(want[0]) > -1 ? want[0] : repos[0], want[1], want[2]);
  }

  $('dc-branch').addEventListener('change', function () {
    if (busy) return;
    var br = branchOf(cur, $('dc-branch').value), was = $('dc-file').value;
    fillFiles(br, was); openDoc();
  });
  $('dc-file').addEventListener('change', function () { if (!busy) openDoc(); });
  $('bl-reload').addEventListener('click', function () {
    if (busy || !cur) return;
    var b = $('dc-branch').value, p = $('dc-file').value;
    delete lists[cur]; openRepo(cur, b, p);
  });
  boot().catch(function () { stop('Something went wrong. Reload the page.'); });
})();
