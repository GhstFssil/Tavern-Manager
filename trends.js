/* Trends (the Docs page's "Trends" tab, docs.js): everything the nightly run scores and tracks, from
   /api/backlog/trends (DOCS-SCORECARD.md on main, summed by tools/sweep-stats.py on the server): nightly totals,
   each project's docs score, each sweep's own score against its stat score, and each backlog's open questions and
   items; above them the health HUD (Ricky's four checks, each saying which way to turn the sweeps), the readout
   (work done per night: completed, answered, contributions, own changes; all repos and each) and each backlog's
   goal size (dashed: the items its sweeps complete a night). Small line charts (one y axis each, hover or arrow keys for every value) with the numbers in tables
   under each section. Colors: teal and orange checked for this dark surface (dataviz validator). */
window.TavernTrends = (function () {
  var TEAL = '#10a998', ORANGE = '#ee7a14', GRID = 'rgba(255, 246, 224, .14)', INK = '#fff6e0', MUTED = 'rgba(255, 246, 224, .6)';
  var SVGNS = 'http://www.w3.org/2000/svg';
  var W = 360, H = 160, L = 42, R = 12, T = 14, B = 28;   // the chart box, in viewBox units

  function el(tag, cls, text) {
    var e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text != null) e.textContent = text;
    return e;
  }
  function sv(tag, attrs) {
    var e = document.createElementNS(SVGNS, tag);
    for (var k in attrs) e.setAttribute(k, attrs[k]);
    return e;
  }
  function num(v) { var n = parseFloat(v); return isNaN(n) ? null : n; }
  function short(n) { return n ? n.slice(5, 10) : ''; }   // 2026-12-12 -> 12-12
  function niceMax(m) {
    if (!(m > 0)) return 1;
    var p = Math.pow(10, Math.floor(Math.log10(m))), f = m / p;
    return (f <= 1 ? 1 : f <= 2 ? 2 : f <= 2.5 ? 2.5 : f <= 5 ? 5 : 10) * p;
  }
  function show(v, dp) { return v == null ? '-' : dp ? v.toFixed(dp) : String(Math.round(v)); }

  /* opts: {title, note, labels: [night], series: [{name, color, values}], max, dp} */
  function lineChart(opts) {
    var fig = el('figure', 'tr-chart');
    fig.appendChild(el('figcaption', 'tr-title', opts.title));
    if (opts.note) fig.appendChild(el('p', 'tr-note', opts.note));
    var n = opts.labels.length, all = [];
    opts.series.forEach(function (s) { s.values.forEach(function (v) { if (v != null) all.push(v); }); });
    var max = opts.max || niceMax(Math.max.apply(null, all.concat([0])));
    var x = function (i) { return n < 2 ? L + (W - L - R) / 2 : L + i * (W - L - R) / (n - 1); };
    var y = function (v) { return T + (H - T - B) * (1 - v / max); };
    var svg = sv('svg', { viewBox: '0 0 ' + W + ' ' + H, role: 'img', 'aria-label': opts.title, class: 'tr-svg' });
    [0, 0.5, 1].forEach(function (f) {  // recessive grid and y labels
      var v = max * f;
      svg.appendChild(sv('line', { x1: L, x2: W - R, y1: y(v), y2: y(v), stroke: GRID, 'stroke-width': 1 }));
      var t = sv('text', { x: L - 6, y: y(v) + 4, 'text-anchor': 'end', fill: MUTED, 'font-size': 16 });
      t.textContent = show(v, max < 5 ? 1 : 0); svg.appendChild(t);
    });
    if (n) [0, n - 1].filter(function (i, k, a) { return a.indexOf(i) === k; }).forEach(function (i) {
      var t = sv('text', { x: x(i), y: H - 6, 'text-anchor': n < 2 ? 'middle' : i ? 'end' : 'start', fill: MUTED, 'font-size': 16 });
      t.textContent = short(opts.labels[i]); svg.appendChild(t);
    });
    opts.series.forEach(function (s) {
      var d = '', pen = false;
      s.values.forEach(function (v, i) {
        if (v == null) { pen = false; return; }
        d += (pen ? 'L' : 'M') + x(i).toFixed(1) + ' ' + y(v).toFixed(1); pen = true;
      });
      var line = { d: d, fill: 'none', stroke: s.color, 'stroke-width': 2, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' };
      if (s.dash) { line['stroke-dasharray'] = '6 5'; line['stroke-width'] = 1.5; }
      if (d) svg.appendChild(sv('path', line));
      if (s.dash) return;   // a goal line: no dots
      s.values.forEach(function (v, i) {   // end dots (and lone points), ringed in the surface color
        var lone = (s.values[i - 1] == null) && (s.values[i + 1] == null);
        if (v != null && (i === n - 1 || lone)) svg.appendChild(sv('circle', { cx: x(i), cy: y(v), r: 4, fill: s.color, stroke: '#1a0b05', 'stroke-width': 2 }));
      });
    });
    var cross = sv('line', { y1: T, y2: H - B, stroke: MUTED, 'stroke-width': 1, visibility: 'hidden' });
    svg.appendChild(cross);
    var hit = sv('rect', { x: 0, y: 0, width: W, height: H, fill: 'transparent' });
    svg.appendChild(hit);
    var wrap = el('div', 'tr-plot'); wrap.appendChild(svg);
    var tip = el('div', 'tr-tip'); tip.hidden = true; wrap.appendChild(tip);
    var at = -1;
    function point(i) {
      if (i < 0 || i >= n) { cross.setAttribute('visibility', 'hidden'); tip.hidden = true; at = -1; return; }
      at = i; cross.setAttribute('x1', x(i)); cross.setAttribute('x2', x(i)); cross.setAttribute('visibility', 'visible');
      tip.innerHTML = ''; tip.appendChild(el('div', 'tr-tip-night', opts.labels[i]));
      opts.series.forEach(function (s) {
        var row = el('div', 'tr-tip-row'), key = el('span', 'tr-key'); key.style.background = s.color;
        row.appendChild(key); row.appendChild(el('strong', '', show(s.values[i], opts.dp))); row.appendChild(el('span', '', ' ' + s.name));
        tip.appendChild(row);
      });
      tip.hidden = false;
      var px = x(i) / W * 100;
      tip.style.left = px > 55 ? '' : px + '%'; tip.style.right = px > 55 ? (100 - px) + '%' : '';
    }
    hit.addEventListener('pointermove', function (e) {
      var r = svg.getBoundingClientRect(), vx = (e.clientX - r.left) / r.width * W, best = 0;
      for (var i = 1; i < n; i++) if (Math.abs(x(i) - vx) < Math.abs(x(best) - vx)) best = i;
      point(best);
    });
    hit.addEventListener('pointerleave', function () { point(-1); });
    fig.tabIndex = 0;
    fig.addEventListener('focus', function () { point(n - 1); });
    fig.addEventListener('blur', function () { point(-1); });
    fig.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft' && at > 0) { point(at - 1); e.preventDefault(); }
      if (e.key === 'ArrowRight' && at < n - 1) { point(at + 1); e.preventDefault(); }
    });
    fig.appendChild(wrap);
    return fig;
  }

  function legend(series) {
    var box = el('div', 'tr-legend');
    series.forEach(function (s) {
      var item = el('span', 'tr-legend-item'), key = el('span', 'tr-key'); key.style.background = key.style.color = s.color;
      if (s.dash) key.className += ' tr-key-dash';
      item.appendChild(key); item.appendChild(document.createTextNode(s.name)); box.appendChild(item);
    });
    return box;
  }

  function table(columns, rows, caption) {
    var d = el('details', 'tr-numbers'); d.appendChild(el('summary', '', caption || 'The numbers'));
    var sc = el('div', 'tr-scroll'), t = el('table', 'tr-table'), tr = el('tr');
    columns.forEach(function (c) { tr.appendChild(el('th', '', c)); });
    var th = el('thead'); th.appendChild(tr); t.appendChild(th);
    var tb = el('tbody');
    rows.forEach(function (r) {
      var row = el('tr');
      r.forEach(function (c) { row.appendChild(el('td', '', c == null ? '-' : String(c))); });
      tb.appendChild(row);
    });
    t.appendChild(tb); sc.appendChild(t); d.appendChild(sc);
    return d;
  }

  function section(title, note) {
    var s = el('section', 'bl-sec tr-sec');
    s.appendChild(el('h2', '', title));
    if (note) s.appendChild(el('p', 'bl-note', note));
    return s;
  }
  function grid() { return el('div', 'tr-grid'); }

  var STATUS = { on: 'On track', toward: 'Heading there', away: 'Drifting', new: 'One night so far', up: 'Rising', flat: 'Flat', down: 'Falling', none: 'No data yet' };
  var GOOD = { on: 1, toward: 1, up: 1 }, BAD = { away: 1, down: 1, flat: 1 };
  var DIAL = { output: 'Turn toward output: more tasks and questions per sweep.', efficiency: 'Turn toward efficiency: less spent per sweep.' };
  function first(v) { return v == null ? '-' : String(v).split(' ')[0]; }   // '4.5 +1.0' -> '4.5'
  var CONTRIB = function (r) {   // a progress row's contributions: built + added + asked + resolved + own
    var v = r.slice(4, 9).map(num);
    return v.some(function (x) { return x == null; }) ? null : v.reduce(function (a, b) { return a + b; }, 0);
  };

  function hud(items) {
    var s = section('Efficiency health', 'At a glance: is the auto-suite keeping the ball rolling? Each check says which way to turn the dials.');
    var g = el('div', 'tr-hud');
    (items || []).forEach(function (h) {
      var c = el('div', 'tr-hud-card ' + (GOOD[h.status] ? 'good' : BAD[h.status] ? 'bad' : 'idle'));
      c.appendChild(el('div', 'tr-hud-name', h.name));
      c.appendChild(el('div', 'tr-hud-status', STATUS[h.status] || h.status));
      c.appendChild(el('p', 'tr-hud-text', h.text));
      if (h.dial) c.appendChild(el('p', 'tr-hud-dial', DIAL[h.dial]));
      g.appendChild(c);
    });
    s.appendChild(g);
    var dials = (items || []).map(function (h) { return h.dial; }).filter(Boolean);
    var out = dials.filter(function (x) { return x === 'output'; }).length, eff = dials.length - out;
    s.appendChild(el('p', 'bl-note tr-hud-sum', !dials.length ? 'Nothing to turn tonight.' : out > eff ? 'Overall: turn toward output.'
      : eff > out ? 'Overall: turn toward efficiency.' : 'Overall: the checks pull both ways; hold the dials.'));
    return s;
  }

  function readout(pr, name) {
    var s = section('Readout', 'Work done per night by the sweeps. Completed: items built (or closed) in the night\'s run. Answered: your answers since the night before. Contributions: the sweeps\' own Counts (built, added, asked, resolved, own changes); own: changes on their own, never on the backlog.');
    var rows = (pr && pr.summary && pr.summary.rows) || [];
    if (!pr || !pr.rows.length) { s.appendChild(el('p', 'bl-note', 'No progress counts yet.')); return s; }
    var all = rows[rows.length - 1], tiles = el('div', 'tr-tiles');
    [['Completed a night (avg)', all[2]], ['Answered a night (avg)', all[4]], ['Completed last night', all[3]], ['Answered last night', all[5]],
     ['Contributions a night (avg)', all[6]], ['Contributions last night', all[7]], ['Own changes a night (avg)', all[8]], ['Own changes last night', all[9]]].forEach(function (t) {
      var b = el('div', 'tr-tile'); b.appendChild(el('div', 'tr-tile-num', first(t[1]))); b.appendChild(el('div', 'tr-tile-label', t[0])); tiles.appendChild(b);
    });
    s.appendChild(el('h3', 'tr-sub', 'All repos (' + all[1] + ' nights)'));
    s.appendChild(tiles);
    var t = el('table', 'tr-table tr-readout'), tr = el('tr');
    ['Repo', 'Completed avg', 'last', 'Answered avg', 'last', 'Contributions avg', 'last', 'Own avg', 'last'].forEach(function (c) { tr.appendChild(el('th', '', c)); });
    var th = el('thead'); th.appendChild(tr); t.appendChild(th);
    var tb = el('tbody');
    rows.slice(0, -1).forEach(function (r) {
      var row = el('tr');
      [name(r[0]), first(r[2]), r[3], first(r[4]), r[5], first(r[6]), r[7], first(r[8]), r[9]].forEach(function (c) { row.appendChild(el('td', '', c)); });
      tb.appendChild(row);
    });
    t.appendChild(tb);
    var sc = el('div', 'tr-scroll'); sc.appendChild(t); s.appendChild(el('h3', 'tr-sub', 'Each repo')); s.appendChild(sc);
    s.appendChild(table(pr.summary.columns, rows, 'Averages and trends (last 7 nights against the 7 before)'));
    s.appendChild(table(pr.columns, pr.rows, 'Every night'));
    return s;
  }

  // the goal size of each night's backlog: the mean items completed a night so far (from the progress rows)
  function goals(prRows, repo, nights) {
    var seen = [], out = [];
    nights.forEach(function (n) {
      var rs = prRows.filter(function (r) { return r[0] === n && (repo == null || r[1] === repo); });
      if (rs.length) seen.push(rs.reduce(function (a, r) { return a + (num(r[2]) || 0); }, 0));
      out.push(seen.length ? seen.reduce(function (a, b) { return a + b; }, 0) / seen.length : null);
    });
    return out;
  }

  function render(box, d, labels) {
    box.innerHTML = '';
    var sw = d.sweeps, nights = sw.nights || [], L2 = labels || {};
    var name = function (repo) { return L2[repo] || repo; };
    var pr = d.progress || { columns: [], rows: [], summary: { rows: [] } }, us = d.usage || { rows: [], goal: 12 };

    box.appendChild(hud(d.health));
    box.appendChild(readout(pr, name));

    // nightly totals
    var s1 = section('Every night', 'The whole nightly run: all sweeps together.');
    if (nights.length) {
      var lab = nights.map(function (p) { return p.Night; }), g1 = grid();
      g1.appendChild(lineChart({ title: 'Cost ($)', labels: lab, series: [{ name: 'cost', color: TEAL, values: nights.map(function (p) { return p['Cost $']; }) }], dp: 2 }));
      g1.appendChild(lineChart({ title: 'Minutes', labels: lab, series: [{ name: 'minutes', color: TEAL, values: nights.map(function (p) { return p.Min; }) }] }));
      g1.appendChild(lineChart({ title: 'Commits', labels: lab, series: [{ name: 'commits', color: TEAL, values: nights.map(function (p) { return p.Commits; }) }] }));
      var both = [{ name: 'own score', color: TEAL, values: nights.map(function (p) { return p.Own; }) },
                  { name: 'stat score', color: ORANGE, values: nights.map(function (p) { return p.Stat; }) }];
      var f = lineChart({ title: 'Scores (mean of the sweeps)', labels: lab, series: both, max: 100 });
      f.insertBefore(legend(both), f.children[1]); g1.appendChild(f);
      var pn = [];
      pr.rows.forEach(function (r) { if (pn.indexOf(r[0]) < 0) pn.push(r[0]); });
      var con = pn.map(function (n) {
        var v = pr.rows.filter(function (r) { return r[0] === n; }).map(CONTRIB);
        return v.some(function (x) { return x == null; }) ? null : v.reduce(function (a, b) { return a + b; }, 0);
      });
      if (con.some(function (v) { return v != null; })) g1.appendChild(lineChart({ title: 'Contributions', labels: pn, series: [{ name: 'contributions', color: TEAL, values: con }] }));
      s1.appendChild(g1);
      s1.appendChild(table(['Night', 'Sweeps', 'Own', 'Stat', 'Gap', 'Min', 'Turns', 'Tokens k', 'Cost $', 'Commits', 'Lines', 'Impact'], nights.map(function (p) {
        return [p.Night, p.Sweeps, show(p.Own), show(p.Stat), show(p.Gap), show(p.Min), show(p.Turns), show(p['Tokens k']), show(p['Cost $'], 2), show(p.Commits), show(p.Lines), show(p.Impact, 1)];
      })));
    } else s1.appendChild(el('p', 'bl-note', 'No sweep stats yet.'));
    box.appendChild(s1);

    // usage: per day (the weekly limit's measure, the goal and the HUD) and per cycle (a round of the sweeps)
    var cy = us.cycles || { columns: [], rows: [] };
    var s5 = section('Usage', 'Share of the weekly limit. Per day (midnight to midnight) is what the ' + us.goal + '% goal and the health check use; per cycle is one round of every sweep but the docs benchmark (once a day, so per day only). "(so far)" is still going and left out of averages.');
    if (us.rows.length || cy.rows.length) {
      var g5 = grid();
      if (us.rows.length) {
        var use = [{ name: 'sweeps % of the week', color: TEAL, values: us.rows.map(function (r) { return num(r[2]); }) },
                   { name: 'goal ' + us.goal + '%', color: ORANGE, dash: true, values: us.rows.map(function () { return us.goal; }) }];
        var fu = lineChart({ title: 'Usage per day (% of the weekly limit)', labels: us.rows.map(function (r) { return r[0]; }), series: use });
        fu.insertBefore(legend(use), fu.children[1]); g5.appendChild(fu);
      }
      if (cy.rows.length) {
        var cl = cy.rows.map(function (r) { return r[0]; });
        g5.appendChild(lineChart({ title: 'Usage per cycle (% of the weekly limit)', labels: cl, series: [{ name: 'sweeps % of the week', color: TEAL, values: cy.rows.map(function (r) { return num(r[4]); }) }] }));
        g5.appendChild(lineChart({ title: 'Hours per cycle', labels: cl, series: [{ name: 'hours', color: TEAL, values: cy.rows.map(function (r) { return num(r[3]); }) }], dp: 1 }));
      }
      s5.appendChild(g5);
      if (us.rows.length) s5.appendChild(table(us.columns, us.rows, 'Per day'));
      if (cy.rows.length) s5.appendChild(table(cy.columns, cy.rows, 'Per cycle'));
    } else s5.appendChild(el('p', 'bl-note', 'No usage readings yet.'));
    box.appendChild(s5);

    // docs scores
    var dc = d.docs, s2 = section('Docs scores', 'Checks passed out of checks scored, per project, each night (the docs benchmark).');
    var repoCols = dc.columns.filter(function (c, i) { return i > 0 && dc.rows.some(function (r) { return /^\d+\/\d+$/.test(r[i]); }); });
    if (dc.rows.length && repoCols.length) {
      var g2 = grid(), dl = dc.rows.map(function (r) { return r[0]; });
      repoCols.forEach(function (c) {
        var i = dc.columns.indexOf(c), vals = dc.rows.map(function (r) { var m = /^(\d+)\/(\d+)$/.exec(r[i]); return m ? 100 * m[1] / m[2] : null; });
        var last = dc.rows[dc.rows.length - 1][i], prev = dc.rows.length > 1 ? dc.rows[dc.rows.length - 2][i] : null;
        g2.appendChild(lineChart({ title: c + ': ' + last + (prev ? ' (was ' + prev + ')' : ''), labels: dl, series: [{ name: '% passed', color: TEAL, values: vals }], max: 100 }));
      });
      s2.appendChild(g2);
      s2.appendChild(table(dc.columns, dc.rows));
    } else s2.appendChild(el('p', 'bl-note', 'No docs scores yet.'));
    box.appendChild(s2);

    // sweeps
    var s3 = section('Sweeps', 'Each sweep\'s own score against its stat score (from its output, cost and time; the formula is in tools/sweep-stats.py). Gap = own less stat.');
    var cols = sw.columns, ix = function (c) { return cols.indexOf(c); };
    if (sw.rows.length) {
      var key = [{ name: 'own score', color: TEAL }, { name: 'stat score', color: ORANGE }];
      s3.appendChild(legend(key));
      if (!sw.rows.some(function (r) { return r[ix('Stat')] != null; })) s3.appendChild(el('p', 'bl-note', 'No stat scores yet: they start with the first night the benchmark judges impact.'));
      var g3 = grid(), names = [];
      sw.rows.forEach(function (r) { if (names.indexOf(r[1]) < 0) names.push(r[1]); });
      names.sort().forEach(function (nm) {
        var rs = sw.rows.filter(function (r) { return r[1] === nm; });
        var sp = nm.indexOf(' '), title = name(nm.slice(0, sp)) + ': ' + nm.slice(sp + 1);
        g3.appendChild(lineChart({ title: title, labels: rs.map(function (r) { return r[0]; }), max: 100, series: [
          { name: 'own score', color: TEAL, values: rs.map(function (r) { return num(r[ix('Own')]); }) },
          { name: 'stat score', color: ORANGE, values: rs.map(function (r) { return r[ix('Stat')]; }) }] }));
      });
      s3.appendChild(g3);
      s3.appendChild(table(sw.summary.columns, sw.summary.rows, 'Averages and trends (last 7 nights against the 7 before)'));
      s3.appendChild(table(cols, sw.rows, 'Every night'));
    } else s3.appendChild(el('p', 'bl-note', 'No sweep stats yet.'));
    box.appendChild(s3);

    // backlog
    var bl = d.backlog, s4 = section('Backlogs', 'Open questions (Nightly Sweep Questions) and open items in each BACKLOG.md at the end of each night\'s run; the tables add what each run added and removed.');
    if (bl.rows.length) {
      var bkey = [{ name: 'questions', color: ORANGE }, { name: 'items', color: TEAL }, { name: 'goal: items completed a night', color: TEAL, dash: true }];
      s4.appendChild(legend(bkey));
      s4.appendChild(el('p', 'bl-note', 'Goal sizes: open items about one night\'s work (the items completed a night, on average so far), open questions about the open items.'));
      var g4 = grid(), repos = [], bn = [];
      bl.rows.forEach(function (r) { if (repos.indexOf(r[1]) < 0) repos.push(r[1]); if (bn.indexOf(r[0]) < 0) bn.push(r[0]); });
      var sum = function (c) { return bn.map(function (n) { return bl.rows.filter(function (r) { return r[0] === n; }).reduce(function (a, r) { return a + (num(r[c]) || 0); }, 0); }); };
      var ai = sum(3), aq = sum(2), ag = goals(pr.rows, null, bn), gl = ag[ag.length - 1];
      g4.appendChild(lineChart({ title: 'All repos: ' + aq[aq.length - 1] + ' questions, ' + ai[ai.length - 1] + ' items', note: gl == null ? 'Goal: no completed counts yet' : 'Goal: about ' + show(gl, 1) + ' items',
        labels: bn, series: [{ name: 'questions', color: ORANGE, values: aq }, { name: 'items', color: TEAL, values: ai }, { name: 'goal', color: TEAL, dash: true, values: ag }] }));
      repos.sort().forEach(function (rp) {
        var rs = bl.rows.filter(function (r) { return r[1] === rp; }), last = rs[rs.length - 1];
        g4.appendChild(lineChart({ title: name(rp) + ': ' + last[2] + ' questions, ' + last[3] + ' items', note: 'Last run: questions +' + last[4] + ' -' + last[5] + ', items +' + last[6] + ' -' + last[7],
          labels: rs.map(function (r) { return r[0]; }), series: [
            { name: 'questions', color: ORANGE, values: rs.map(function (r) { return num(r[2]); }) },
            { name: 'items', color: TEAL, values: rs.map(function (r) { return num(r[3]); }) },
            { name: 'goal', color: TEAL, dash: true, values: goals(pr.rows, rp, rs.map(function (r) { return r[0]; })) }] }));
      });
      s4.appendChild(g4);
      s4.appendChild(table(bl.summary.columns, bl.summary.rows, 'Averages and trends (last 7 nights against the 7 before)'));
      s4.appendChild(table(bl.columns, bl.rows, 'Every night'));
    } else s4.appendChild(el('p', 'bl-note', 'No backlog counts yet.'));
    box.appendChild(s4);
  }

  // ---------- forecast (the Forecast tab): the next week, from the last 7 finished days and the interval dial ----------
  var DAYS = 7, REBOOT_SKIP = 1;   // the cycle skips the slot that touches the 13:30 reboot

  function addDays(day, k) { return new Date(Date.parse(day + 'T12:00:00Z') + k * 864e5).toISOString().slice(0, 10); }
  function mean(v) { v = v.filter(function (x) { return x != null; }); return v.length ? v.reduce(function (a, b) { return a + b; }, 0) / v.length : null; }
  function total(v) { return v.reduce(function (a, b) { return a + (b || 0); }, 0); }
  function runsAt(interval) { return Math.ceil(1440 / Math.max(15, interval)) - REBOOT_SKIP; }
  function nights(rows) { return rows.map(function (r) { return r[0]; }).filter(function (n, i, a) { return a.indexOf(n) === i; }).sort().slice(-DAYS); }
  function perNight(rows, ns, get) {   // a total per night over the repos' rows
    return ns.map(function (n) { return total(rows.filter(function (r) { return r[0] === n; }).map(get)); });
  }

  // the shortest interval (in 5 min steps) whose runs a day stay within the daily usage goal; null if even one is over
  function intervalFor(goal, perRun) {
    if (!perRun) return null;
    for (var i = 15; i <= 1440; i += 5) if (runsAt(i) >= 1 && runsAt(i) * perRun <= goal) return i;
    return null;
  }

  // d: /trends; interval: the interval dial in minutes, or null (the past pace then stands); today: YYYY-MM-DD
  function project(d, interval, today) {
    var use = ((d.usage && d.usage.rows) || []).filter(function (r) { return r[0].indexOf('(so far)') < 0 && r[0] < today; }).slice(-DAYS);
    var read = use.filter(function (r) { return num(r[2]) != null && num(r[1]) > 0; });
    var perRun = read.length ? total(read.map(function (r) { return num(r[2]); })) / total(read.map(function (r) { return num(r[1]); })) : null;
    var pastRuns = mean(use.map(function (r) { return num(r[1]); }));
    var runs = interval ? runsAt(interval) : pastRuns;
    var factor = runs && pastRuns ? runs / pastRuns : 1;   // the sweeps' output scales with the runs a day
    var perDay = perRun != null && runs != null ? perRun * runs : null;
    var other = mean(use.map(function (r) { return num(r[3]); }));

    var bl = (d.backlog && d.backlog.rows) || [], bn = nights(bl), latest = {};
    bl.forEach(function (r) { if (!latest[r[1]] || r[0] >= latest[r[1]][0]) latest[r[1]] = r; });
    var level = function (c) { return total(Object.keys(latest).map(function (k) { return num(latest[k][c]); })); };
    var rate = function (c) { return mean(perNight(bl, bn, function (r) { return num(r[c]); })) || 0; };
    // Questions: the sweeps add them (scales), Ricky answers them. Items: removing them is the sweeps' work (scales).
    var dq = rate(4) * factor - rate(5), di = rate(6) - rate(7) * factor;

    var pr = (d.progress && d.progress.rows) || [], pn = nights(pr);
    var done = mean(perNight(pr, pn, function (r) { return num(r[2]); }));
    var con = mean(perNight(pr.filter(function (r) { return CONTRIB(r) != null; }), pn, CONTRIB).filter(function (v, i) {
      return pr.some(function (r) { return r[0] === pn[i] && CONTRIB(r) != null; });
    }));

    var days = [], q = level(2), it = level(3);
    for (var k = 1; k <= DAYS; k++) days.push({ day: addDays(today, k), usage: perDay,
      questions: bl.length ? Math.max(0, q + dq * k) : null, items: bl.length ? Math.max(0, it + di * k) : null });
    return { days: days, runs: runs, perRun: perRun, perDay: perDay, other: other, goal: (d.usage && d.usage.goal) || 12,
      week: perDay == null ? null : perDay * DAYS, completed: done == null ? null : done * factor * DAYS,
      contributions: con == null ? null : con * factor * DAYS,
      past: { days: bn, questions: perNight(bl, bn, function (r) { return num(r[2]); }), items: perNight(bl, bn, function (r) { return num(r[3]); }),
              use: use.map(function (r) { return [r[0], num(r[2])]; }) } };
  }

  // The two health checks, per repo (health() in tools/sweep-stats.py): +1 turns toward output, -1 toward
  // efficiency, 0 holds (within max(2, 15%) of the target).
  function turn(value, target) { return Math.abs(value - target) <= Math.max(2, 0.15 * target) ? 0 : value > target ? 1 : -1; }

  // dials: {repo: that repo's dials, or null}. One line per repo with backlog counts, its dials one step along.
  function repoDials(d, dials, labels) {
    var bl = (d.backlog && d.backlog.rows) || [], pr = (d.progress && d.progress.rows) || [], out = [];
    Object.keys(dials || {}).forEach(function (repo) {
      var mine = bl.filter(function (r) { return r[1] === repo; }).sort(function (a, b) { return a[0] < b[0] ? -1 : 1; });
      if (!dials[repo] || !mine.length) return;
      var q = num(mine[mine.length - 1][2]) || 0, items = num(mine[mine.length - 1][3]) || 0;
      var done = mean(pr.filter(function (r) { return r[1] === repo; }).map(function (r) { return num(r[2]); }));
      var parts = [];
      function dial(name, step, why) {
        var x = dials[repo].filter(function (v) { return v.name === name; })[0], now = x ? num(x.value) : null;
        if (now == null) return;
        var want = step ? Math.max(Math.min(now, 1), now + step) : now;   // never stepped down below 1
        parts.push(name + ' ' + (want === now ? now + ', hold' : now + ' \u2192 ' + want) + ' (' + why + ')');
      }
      // more open items than a night's work: build more; fewer open questions than open items: ask more
      if (done != null) dial('backlog', turn(items, done), items + ' open items, about ' + show(done, 1) + ' completed a night');
      dial('questions', -turn(q, items), q + ' open questions, ' + items + ' open items');
      if (parts.length) out.push(((labels || {})[repo] || repo) + ': ' + parts.join('; ') + '.');
    });
    return out;
  }

  function joined(title, color, past, ahead, goal, dp) {   // past (solid) running into the forecast (dashed)
    var labels = past.map(function (p) { return p[0]; }).concat(ahead.map(function (p) { return p[0]; }));
    var n = past.length;
    var series = [{ name: 'so far', color: color, values: past.map(function (p) { return p[1]; }).concat(ahead.map(function () { return null; })) },
      { name: 'forecast', color: color, dash: true, values: past.map(function (p, i) { return i === n - 1 ? p[1] : null; }).concat(ahead.map(function (p) { return p[1]; })) }];
    if (goal != null) series.push({ name: 'goal ' + goal + '%', color: color === ORANGE ? TEAL : ORANGE, dash: true, values: labels.map(function () { return goal; }) });
    var f = lineChart({ title: title, labels: labels, series: series, dp: dp });
    f.insertBefore(legend(series), f.children[1]);
    return f;
  }

  function forecast(box, d, interval, today, dials, labels) {
    var p = project(d, interval, today), pct = function (v) { return v == null ? '-' : show(v, 1) + '%'; };
    box.innerHTML = '';
    var s = section('Next 7 days', (interval ? 'At the interval dial\'s ' + interval + ' min: about ' + p.runs + ' runs a day. ' : 'No interval dial, so the past pace stands. ')
      + 'From the last 7 finished days; a rough guide. The other dials are taken to stay as they have been.');
    var tiles = el('div', 'tr-tiles'), last = p.days[p.days.length - 1];
    [['Sweeps\' usage, the week', pct(p.week)], ['Sweeps\' usage a day (goal ' + p.goal + '%)', pct(p.perDay)],
     ['All usage, the week (other use as lately)', p.week == null || p.other == null ? '-' : pct(p.week + p.other * DAYS)],
     ['Items completed, the week', show(p.completed)], ['Contributions, the week', show(p.contributions)],
     ['Open items in a week', show(last.items)], ['Open questions in a week', show(last.questions)]].forEach(function (t) {
      var b = el('div', 'tr-tile'); b.appendChild(el('div', 'tr-tile-num', t[1])); b.appendChild(el('div', 'tr-tile-label', t[0])); tiles.appendChild(b);
    });
    s.appendChild(tiles);
    var want = intervalFor(p.goal, p.perRun);
    if (p.perRun != null) s.appendChild(el('p', 'bl-note tr-suggest', want == null
      ? 'Suggested dials: none fits. One run takes about ' + show(p.perRun, 1) + '%, over the ' + p.goal + '% a day goal at any interval.'
      : 'Suggested dial for the ' + p.goal + '% a day goal: interval ' + want + ' min (about ' + runsAt(want) + ' runs, ' + show(runsAt(want) * p.perRun, 1) + '% a day)'
        + (want === interval ? ', as it is set.' : '. Set it on the Dials tab.')));
    var per = repoDials(d, dials, labels);
    if (per.length) {
      s.appendChild(el('p', 'bl-note tr-repo-dials-head', 'Each repo\'s dials, a step at a time, from the two backlog health checks. Set them on the Dials tab.'));
      per.forEach(function (t) { s.appendChild(el('p', 'bl-note tr-repo-dial', t)); });
    }
    var g = grid(), ahead = function (k) { return p.days.map(function (x) { return [x.day, x[k]]; }); };
    if (p.perDay != null) g.appendChild(joined('Usage per day (% of the weekly limit)', TEAL, p.past.use, ahead('usage'), p.goal, 1));
    if (p.past.days.length) {
      var past = function (k) { return p.past.days.map(function (n, i) { return [n, p.past[k][i]]; }); };
      g.appendChild(joined('Open items', TEAL, past('items'), ahead('items')));
      g.appendChild(joined('Open questions', ORANGE, past('questions'), ahead('questions')));
    }
    s.appendChild(g);
    s.appendChild(table(['Day', 'Usage %', 'Open items', 'Open questions'], p.days.map(function (x) {
      return [x.day, show(x.usage, 1), show(x.items), show(x.questions)];
    })));
    box.appendChild(s);
    return p;
  }

  return { render: render, lineChart: lineChart, forecast: forecast };
})();
