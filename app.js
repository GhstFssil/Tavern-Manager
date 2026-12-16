/* The Unassuming Tavern landing page. Plain JS, no build step. Search for the "---------- name ----------" markers to find a section. */
var APP_VERSION = '14.3';

/* ---------- doors (links from config.js) ---------- */
function doorUrl(site, domain) {
  var sub = (site.subdomain || '').trim(), dom = (domain || '').trim();
  var raw = '';
  if (dom && sub) raw = 'https://' + (sub.indexOf('.') > -1 ? sub : sub + '.' + dom) + '/';
  else if ((site.githubPage || '').trim()) raw = site.githubPage.trim();
  if (!raw) return '';
  try {
    var u = new URL(raw);
    return u.protocol === 'https:' ? u.href : '';
  } catch (e) { return ''; }
}

function buildDoors() {
  var cfg = window.TAVERN_CONFIG || { domain: '', sites: [] };
  var list = document.getElementById('doors');
  cfg.sites.forEach(function (site) {
    var url = doorUrl(site, cfg.domain);
    var li = document.createElement('li');
    var el = document.createElement(url ? 'a' : 'button');
    el.className = 'btn' + (url ? '' : ' locked');
    el.setAttribute('data-site', site.id);
    if (url) { el.href = url; el.rel = 'noopener'; }
    else { el.type = 'button'; el.setAttribute('aria-disabled', 'true'); }
    el.innerHTML = '<span class="face"><span class="label"></span></span>';
    el.querySelector('.label').textContent = site.label;
    if (!url) el.addEventListener('click', function () { toast(site.label + ': Coming soon.'); });
    li.appendChild(el);
    list.appendChild(li);
  });
}

/* ---------- toast ---------- */
var toastTimer = 0;
function toast(msg) {
  var t = document.getElementById('toast');
  t.textContent = msg;
  t.hidden = false;
  clearTimeout(toastTimer);
  toastTimer = setTimeout(function () { t.hidden = true; }, 2600);
}

/* ---------- scene ---------- */
// Whole-number pixel scale for the floor so every art pixel stays square and crisp.
function fitFloor() {
  var scale = Math.max(2, Math.ceil(Math.max(window.innerWidth, window.innerHeight) / 192));
  document.documentElement.style.setProperty('--floor-size', (192 * scale) + 'px');
}

/* ---------- boot ---------- */
document.getElementById('ver').textContent = 'v' + APP_VERSION;
buildDoors();
fitFloor();
window.addEventListener('resize', fitFloor);

/* ---------- Tavern account (sign-in; hidden while config.js has no tavernUrl/tavernKey) ---------- */
// Sign-in stays local to this page. The library loads only when the Tavern project is configured, and then only
// for a visitor with a saved session or once Sign in is pressed.
var acct = { sb: null, user: null, busy: false, cfg: null, ready: null };

function acctConfigured(cfg) {
  var url = ((cfg && cfg.tavernUrl) || '').trim(), key = ((cfg && cfg.tavernKey) || '').trim();
  if (!url || !key) return null;
  try { if (new URL(url).protocol !== 'https:') return null; } catch (e) { return null; }
  return { url: url, key: key };
}

function acctLoadLib(done) {
  if (window.supabase && window.supabase.createClient) return done();
  var s = document.createElement('script');
  s.src = 'vendor/supabase.js';
  s.onload = function () { done(); };
  s.onerror = function () { done(new Error('lib')); };
  document.head.appendChild(s);
}

// supabase-js saves a session under sb-<project ref>-auth-token; tests/account-smoke.js guards the name.
function acctSessionKey(url) { return 'sb-' + new URL(url).hostname.split('.')[0] + '-auth-token'; }
function acctHasSession(url) {
  try { return !!localStorage.getItem(acctSessionKey(url)); } catch (e) { return true; }  // can't tell: load it
}

// Loads the library and makes the client once; later calls share the same promise (a failed load may be retried).
function acctClient() {
  if (!acct.ready) acct.ready = new Promise(function (res, rej) {
    acctLoadLib(function (err) {
      if (err || !window.supabase) { acct.ready = null; return rej(new Error('lib')); }
      if (!acct.sb) acct.sb = window.supabase.createClient(acct.cfg.url, acct.cfg.key);
      res(acct.sb);
    });
  });
  return acct.ready;
}

async function acctLoadUser(user) {
  var me = { id: user.id, username: '', name: '', dev: false };
  // The profile and the dev check don't depend on each other: ask both at once (one round trip, not two).
  var r = await Promise.all([
    acct.sb.from('profiles').select('username,name').eq('id', user.id).maybeSingle().then(null, function () { return {}; }),
    acct.sb.rpc('is_dev').then(null, function () { return { error: true }; })
  ]);
  var p = r[0] || {}, d = r[1] || {};
  if (p.data) { me.username = p.data.username || ''; me.name = p.data.name || ''; }  // no profile: show the email name instead
  if (!me.username) me.username = ((user.user_metadata || {}).username) || (user.email || '').split('@')[0];
  me.dev = !d.error && d.data === true;
  return me;
}

function acctRender() {
  var box = document.getElementById('acct');
  box.hidden = false;
  box.innerHTML = '';
  var chip = document.createElement('button');
  chip.type = 'button';
  chip.className = 'acct-chip';
  chip.setAttribute('aria-haspopup', 'dialog');
  if (acct.user) {
    var nm = document.createElement('span');
    nm.className = 'acct-name';
    nm.textContent = acct.user.username;
    chip.appendChild(nm);
    if (acct.user.dev) {
      var b = document.createElement('span');
      b.className = 'acct-dev';
      b.textContent = 'DEV';
      chip.appendChild(b);
    }
    chip.setAttribute('aria-label', 'Tavern account: ' + acct.user.username + (acct.user.dev ? ' (dev)' : ''));
  } else {
    chip.textContent = 'Sign in';
  }
  chip.addEventListener('click', acctOpen);
  box.appendChild(chip);
}

function acctOpen() {
  var old = document.getElementById('acct-panel');
  if (old) { old.remove(); return; }
  var panel = document.createElement('div');
  panel.id = 'acct-panel';
  panel.className = 'acct-panel';
  panel.setAttribute('role', 'dialog');
  panel.setAttribute('aria-label', 'Tavern account');
  var h = '<p class="acct-head">Tavern account</p>';
  if (acct.user) {
    h += '<p class="acct-line"></p>' + (acct.user.dev ? '<div class="acct-row"><a class="acct-btn acct-link" href="backlog.html">Backlog</a></div>' +
      '<div class="acct-row"><a class="acct-btn acct-link" href="questions.html">Nightly Sweep Questions</a></div>' +
      '<div class="acct-row"><a class="acct-btn acct-link" href="docs.html">Docs</a></div>' +
      '<div class="acct-row"><a class="acct-btn acct-link" href="sweeps.html">Sweeps/Trends</a></div>' : '') +
         '<div class="acct-row"><button type="button" class="acct-btn" data-act="out">Sign out</button>' +
         '<button type="button" class="acct-btn alt" data-act="close">Close</button></div>';
  } else {
    h += '<form class="acct-form"><label>Username or email<input name="who" autocomplete="username" required></label>' +
         '<label>Password<input name="pw" type="password" autocomplete="current-password" required></label>' +
         '<p class="acct-msg" role="alert"></p><div class="acct-row"><button type="submit" class="acct-btn">Sign in</button>' +
         '<button type="button" class="acct-btn alt" data-act="close">Close</button></div>' +
         '<p class="acct-note">Same account as Bloodsoup Hell, Lifebrained and Portent Companion.</p></form>';
  }
  panel.innerHTML = h;
  if (!acct.user) acctClient().catch(function () {});  // start the library while the visitor types
  if (acct.user) panel.querySelector('.acct-line').textContent = 'Signed in as ' + acct.user.username + (acct.user.name ? ' (' + acct.user.name + ')' : '') + (acct.user.dev ? ', dev' : '');
  panel.addEventListener('click', function (e) {
    var a = e.target.getAttribute && e.target.getAttribute('data-act');
    if (a === 'close') panel.remove();
    if (a === 'out') acctSignOut();
  });
  var form = panel.querySelector('form');
  if (form) form.addEventListener('submit', function (e) { e.preventDefault(); acctSignIn(form); });
  document.getElementById('acct').appendChild(panel);
  var first = panel.querySelector('input, button');
  if (first) first.focus();
}

async function acctSignIn(form) {
  if (acct.busy) return;
  var who = form.who.value.trim(), pw = form.pw.value, msg = form.querySelector('.acct-msg');
  if (!who || !pw) { msg.textContent = 'Enter your username (or email) and password.'; return; }
  acct.busy = true;
  msg.textContent = 'Opening the door...';
  try {
    await acctClient().catch(function () { throw new Error('Could not sign in. Try again in a moment.'); });
    var email = who.toLowerCase();
    if (who.indexOf('@') < 0) {
      var found = await acct.sb.rpc('login_email', { p_username: who });
      if (found.error) throw new Error('Could not sign in. Try again in a moment.');
      if (!found.data) throw new Error('Username or password is incorrect.');
      email = found.data;
    }
    var r = await acct.sb.auth.signInWithPassword({ email: email, password: pw });
    if (r.error) throw new Error(/invalid/i.test(r.error.message || '') ? 'Username or password is incorrect.' : 'Could not sign in. Try again in a moment.');
    acct.user = await acctLoadUser(r.data.user);
    var p = document.getElementById('acct-panel');
    if (p) p.remove();
    acctRender();
    toast('Welcome in, ' + acct.user.username + '.');
  } catch (e) {
    msg.textContent = e.message || 'Could not sign in.';
  } finally { acct.busy = false; }
}

async function acctSignOut() {
  try { await acct.sb.auth.signOut(); } catch (e) { /* signed out locally either way */ }
  acct.user = null;
  var p = document.getElementById('acct-panel');
  if (p) p.remove();
  acctRender();
  toast('Signed out.');
}

function initAccount() {
  var c = acctConfigured(window.TAVERN_CONFIG);
  if (!c) return;  // not configured: no sign-in, nothing loaded
  acct.cfg = c;
  if (!acctHasSession(c.url)) { acctRender(); return; }  // no saved session: the library waits for Sign in
  acctClient().then(async function () {
    try {
      var s = await acct.sb.auth.getSession();
      if (s.data && s.data.session) acct.user = await acctLoadUser(s.data.session.user);
    } catch (e) { acct.user = null; }
    acctRender();
  }, function () {});
}
initAccount();
