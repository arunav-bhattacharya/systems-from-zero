/* The stage of the film and its clock.
   t.night(id, plan, max)   the clock of one story. plan = [[sentence, '@word', second, ms], ...]: at this word the clock goes on to this second, in ms (0 = it jumps). The first entry is where it starts.
       n.vis(html, a, b)    a drawing that is there from second a to before second b (also a list of pairs). n.num(x, y, fn, look) a text that is fn(second). n.grow(html, fn) a width 0 to 1 that is fn(second)
       n.go                 goes into t.end. So who has the lock, who works and what the line of time shows come from one and the same second
   t.slot(i)                the place of server 1, 2, 3: left, middle, right, the same in all steps
   t.srvG(i, state, line)   a server: '' (only there), work, late (at work and no lock), ask, stop, dead, done. t.srvs(n, list, o) = the three servers on the clock n
   t.holdG(i, mark, lost)   the paper of a server: what it thinks that it has. lost = it is not true any more
   t.redis, t.entG          Redis and its entry: name, value, seconds left. t.ents(n, locks) = the entry on the clock n
   t.dbase(o)               the database at the right of Redis. t.sec(n) = the clock at the left of Redis
   t.line9(n, o, d)         the line of time, second 0 to 90: lanes lock, server one, two, three. d.locks, d.bars = [lane, from, to, kind, text]
   t.say(a, b, s, i, ...)   a message that goes between a server and Redis. t.X(s) = the place of a second on the line of time */
(function () {
  var k = KIT, t = k.tl, W = k.work, part = k.part, text = k.text, KP = W.KP, C = t.C, O = k.O3, L = t.L, p = t.p, FLY = k.fly;
  C.s1 = ['#DCE7FA', '#3F6FBF', '#1D3566']; C.s2 = ['#F0E7D8', '#8A6A38', '#553E17']; C.s3 = ['#E8E0F2', '#6B5688', '#43325F'];
  t.NAMES = [0, 'server one', 'server two', 'server three'];
  // ---- the clock
  t.night = function (id, plan, max) {
    var Q = [], n = { id: id, plan: plan, max: max === undefined ? Math.max.apply(0, plan.map(function (e) { return e[2]; })) : max };
    var at = function (j) { var s = plan[0][2]; plan.forEach(function (e) { if (e[0] <= j) s = e[2]; }); return s; };
    n.at = at;
    // the moments of a sentence: [ms, second] for each quarter of a second that it goes through
    var run = function (j) { var s = j ? at(j - 1) : plan[0][2], T = 0, K = [[0, s]]; plan.forEach(function (e, i) { if (e[0] !== j || !i) return; T = Math.max(T, L(j, e[1])); K.push([T, s]); if (!e[3] || e[2] < s) { s = e[2]; K.push([T + 1, s]); T += 1; return; } var n0 = s, d = e[2] - n0, h = Math.floor(n0 * 4) + 1; for (; h / 4 < e[2]; h++) K.push([T + e[3] * (h / 4 - n0) / d, h / 4]); T += e[3]; s = e[2]; K.push([T, s]); }); return K; };
    var put = function (e, prop, K, mv) {      // K = [[ms, value, hold]]
      (e.ANI || []).forEach(function (a) { a.cancel(); }); e.ANI = []; var z = K[K.length - 1]; e.style[prop] = z[1]; if (!mv || K.length < 2) return; var D = z[0] || 1;
      e.ANI.push(e.animate(K.map(function (q) { var f = { offset: Math.min(1, q[0] / D) }; f[prop] = q[1]; if (q[2]) f.easing = 'steps(1, end)'; return f; }), { duration: D * k.RATE, fill: 'forwards' })); };
    var add = function (html, f, kind, more) { var i = id + 'q' + Q.length; Q.push([i, f, kind]); return '<g id="' + i + '" ' + (more || '') + ' style="opacity:0">' + html + '</g>'; };
    n.visG = function (html, a, b) { var P = Array.isArray(a) ? a : [[a, b === undefined ? 1e9 : b]]; return add(html, function (s) { return P.some(function (q) { return s >= q[0] && s < q[1]; }) ? 1 : 0; }, 'o'); };
    n.numG = function (x, y, fn, look) { var G = {}, o = [], h; for (h = 0; h <= n.max * 4; h++) { var v = fn(h / 4); if (v === '' || v === null || v === undefined) continue; if (!G[v]) { G[v] = []; o.push(v); } var g = G[v], z = g[g.length - 1]; if (z && z[1] === h / 4) z[1] = h / 4 + .25; else g.push([h / 4, h / 4 + .25]); } return o.map(function (v) { var g = G[v]; if (g[g.length - 1][1] > n.max) g[g.length - 1][1] = 1e9; return n.visG(text(x, y, v, look), g); }).join(''); };
    // a bar whose length is fn(second), 0 to 1. Its left edge stays
    n.growG = function (x, html, fn) { return '<g transform="translate(' + x + ' 0)">' + add(html, fn, 'x').replace('style="opacity:0"', 'style="transform:scaleX(0)"') + '</g>'; };
    n.slideG = function (html, fn) { return add(html, fn, 'm').replace('style="opacity:0"', ''); };
    n.go = function (j, mv) {
      if (mv && k.fly !== FLY) { j = 0; mv = false; } var R = mv ? run(j) : [[0, at(j)]], end = at(j);
      Q.forEach(function (q) { var e = k.el(q[0]), f = q[1]; if (!e) return;
        if (q[2] === 'o') { var K = [[0, f(R[0][1]), 1]]; R.forEach(function (r) { var v = f(r[1]); if (v !== K[K.length - 1][1]) K.push([r[0], v, 1]); }); if (K.length > 1) K.push([K[K.length - 1][0] + 30, K[K.length - 1][1]]); put(e, 'opacity', K.length > 1 ? K : [[0, f(end)]], mv); }
        else { var U = function (r) { return q[2] === 'x' ? 'scaleX(' + Math.max(0, f(r)) + ')' : 'translate(' + f(r) + 'px, 0px)'; }; put(e, 'transform', R.map(function (r) { return [r[0], U(r[1])]; }), mv); } }); };
    return n;
  };

  // ---- a server
  t.slot = function (i) { return 80 + (i - 1) * 380; }; t.SY = 228; var SY = t.SY, WD = 360, HD = 74;
  t.srvG = function (i, st, line, y) {
    var x = t.slot(i), c = C['s' + i], off = st === 'dead' || st === 'stop'; y = y === undefined ? SY : y;
    var f = { '': '#fff', ask: '#fff', done: '#fff', work: c[0], late: '#F8E4DC', err: '#F8E4DC', stop: '#DFE3EB', dead: '#C9CFDA' }[st || ''], e = { late: '#B4553F', err: '#B4553F', stop: '#8A94A6', dead: '#6E7788' }[st] || c[1], ink = { late: '#8E4636', err: '#8E4636', stop: '#33405E', dead: '#33405E', '': '#4A5670', ask: '#4A5670', done: '#4A5670' }[st || ''] || c[2];
    var s = '<rect class="own" x="' + x + '" y="' + y + '" width="' + WD + '" height="' + HD + '" rx="13" fill="' + f + '" stroke="' + e + '" stroke-width="2.200"' + (st === 'dead' ? ' stroke-dasharray="7 6"' : '') + '/>';
    s += '<g opacity="' + (st === 'dead' ? .3 : st === 'stop' ? .55 : 1) + '">' + k.known('rack', x + 32, y + 37, 42) + '</g><rect class="own" x="' + (x + 11) + '" y="' + (y + 64) + '" width="42" height="4" rx="2" fill="' + (off ? '#8A94A6' : c[1]) + '"/>';
    return s + text(x + 64, y + 31, t.NAMES[i], { s: 'font-size:22px;font-weight:650;fill:' + (off ? '#4A5670' : '#22304F') }) + (line ? text(x + 64, y + 59, line, { s: 'font-size:20.5px;font-weight:600;fill:' + ink }) : '') + (st === 'dead' ? t.crossG(x + WD - 26, y + 50, 11).replace(/#B4553F/, '#6E7788') : '') + (st === 'stop' ? '<g class="own"><rect x="' + (x + WD - 36) + '" y="' + (y + 42) + '" width="7" height="20" rx="2" fill="#4A5670"/><rect x="' + (x + WD - 24) + '" y="' + (y + 42) + '" width="7" height="20" rx="2" fill="#4A5670"/></g>' : ''); };
  t.srvHl = function (i, y) { y = y === undefined ? SY : y; return t.hl(t.slot(i), y, WD, HD); };
  // a server that changes with the words: one state for one part
  t.srvP = function (i, st, line, o, y) { return part(t.srvHl(i, y) + t.srvG(i, st, line, y), KP(t.now0(o))); };
  t.holdG = function (i, v, lost, y) { var x = t.slot(i) + WD - 130, c = C['s' + i]; y = (y === undefined ? SY : y) + 7; return '<g class="own"><rect x="' + x + '" y="' + y + '" width="120" height="28" rx="7" fill="#fff" stroke="' + (lost ? '#B4553F' : c[1]) + '" stroke-width="2"' + (lost ? ' stroke-dasharray="5 4"' : '') + '/></g>' + t.lockG(x + 18, y + 11, .42, i).replace(/<text.*<\/text>/, '') + text(x + 74, y + 21, v, { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:' + (lost ? '#8E4636' : c[2]) }); };
  // list: { 1: [[from, to, state, line or fn(second)], ...] }. holds: { 1: [[from, to, mark, lost]] }
  t.srvs = function (n, list, o, holds, now) { var s = ''; [1, 2, 3].forEach(function (i) { if (!list[i]) return; var g = t.srvHl(i); list[i].forEach(function (q) { var fn = typeof q[3] === 'function'; g += n.visG(t.srvG(i, q[2], fn ? '' : q[3]), q[0], q[1]); if (fn) g += n.numG(t.slot(i) + 64, SY + 59, function (v) { return v >= q[0] && v < q[1] ? q[3](v) : ''; }, { s: 'font-size:20.5px;font-weight:600;fill:' + (q[2] === 'late' ? '#8E4636' : C['s' + i][2]) }); });
      ((holds || {})[i] || []).forEach(function (q) { g += n.visG(t.holdG(i, q[2], q[3]), q[0], q[1]); }); s += part(g, KP(Object.assign({ now: (now || {})[i] || [] }, o, { now: (now || {})[i] || [] }))); }); return s; };
  // "customer 1,500": a hundred in each second, from customer `first`
  t.cust = function (from, first) { return function (s) { return 'at work, customer ' + String(Math.max(1, (first || 1) - 1 + Math.min(40, Math.floor(s - from)) * 100)).replace(/\B(?=(\d{3})+$)/g, ','); }; };

  // ---- Redis and its entry
  t.RX = 320; t.RW = 480; t.RH = 94; t.RY = 98;
  t.redisG = function () { return '<rect class="sheet" x="320" y="98" width="480" height="94" rx="14"/>' + k.known('redis', 354, 130, 40) + text(354, 176, 'Redis', { a: 'middle', s: 'font-size:21px;font-weight:650' }); };
  t.redis = function (o, empty) { return part(t.hl(320, 98, 480, 94) + t.redisG(), KP(t.now0(o))) + (empty === 0 ? '' : p(t.box(396, 107, 394, 76, 'off', 10), o)); };
  t.nobody = function (o) { return p(text(593, 152, 'no entry: nobody has the lock', { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#7C89A3' }), o); };
  t.nobodyG = function () { return t.box(396, 107, 394, 76, 'off', 10).replace(/rx=/, 'data-e="1" rx=') + text(593, 152, 'no entry: nobody has the lock', { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#7C89A3' }); };
  // the entry: name and value. i = whose
  t.entG = function (i, v, o) { var c = C['s' + i], m = o && (o.sub || o.bar) ? 0 : 15; o = o || {}; return '<g class="own"><rect x="396" y="107" width="394" height="76" rx="10" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2.200"/></g>' + t.lockG(422, 142, .86, i).replace(/<text.*<\/text>/, '') + text(450, 138 + m, 'lock:invoices', { s: 'font-size:22px;font-weight:650;fill:' + c[2] }) + '<rect class="own" x="678" y="' + (115 + m) + '" width="102" height="32" rx="7" fill="#fff" stroke="' + c[1] + '" stroke-width="1.700"/>' + text(729, 138.5 + m, v, { a: 'middle', s: 'font-size:22px;font-weight:700;fill:' + c[2] }) + (o.sub ? text(450, 171, o.sub, { s: 'font-size:20.5px;font-weight:600;fill:' + c[2] }) : ''); };
  t.ent = function (i, v, o, sub) { return part(t.hl(396, 107, 394, 76) + t.entG(i, v, { sub: sub }), KP(t.now0(o))); };
  // the seconds that are left. q = [from, to, who, value, { again: [10, 20, ...], limit: 30, none: 1 }]
  t.left = function (q, s) { var d = q[4] || {}, a = Math.floor(q[0]); (d.again || []).forEach(function (r) { if (r <= s) a = r; }); return (d.limit || 30) - (s - a); };
  t.ents = function (n, locks, o, now) {
    var g = t.hl(396, 107, 394, 76), free = [], a = 0; locks.forEach(function (q) { if (q[0] > a) free.push([a, q[0]]); a = q[1]; }); free.push([a, 1e9]);
    g += n.visG(t.nobodyG(), free);
    locks.forEach(function (q) { var c = C['s' + q[2]], d = q[4] || {}, IN = function (v) { return v >= q[0] && v < q[1]; }; g += n.visG(t.entG(q[2], q[3], { sub: d.none ? 'no limit' : '', bar: 1 }) + (d.none ? '' : '<rect class="own" x="450" y="161" width="206" height="8" rx="4" fill="#fff" stroke="' + c[1] + '" stroke-width="1"/>'), q[0], q[1]);
      if (!d.none) g += n.visG(n.growG(450, '<rect class="own" x="0" y="161" width="206" height="8" rx="4" fill="' + c[1] + '"/>', function (v) { return v >= q[0] && v <= q[1] ? t.left(q, v) / 30 : 0; }), q[0], q[1]) + n.numG(779, 172, function (v) { return IN(v) ? Math.ceil(t.left(q, v)) + ' s left' : ''; }, { a: 'end', s: 'font-size:20.5px;font-weight:650;fill:' + c[2] }); });
    return part(g, KP(Object.assign({}, o, { now: now || [] }))); };
  // ---- the database, and the clock
  t.dbase = function (o, name) { return part(t.hl(820, 98, 380, 94) + '<rect class="sheet" x="820" y="98" width="380" height="94" rx="14"/>' + k.known('postgres', 848, 124, 34) + text(874, 131, name || 'database', { s: 'font-size:21.5px;font-weight:650' }), KP(t.now0(o))); };
  t.dbc = function (s, o, kind) { return t.cell(834, 147, 352, 36, s, o, kind || 'off', t.S(20.5, kind || 'q')); };
  t.sec = function (n, o, fn) { var g = '<rect class="sheet" x="80" y="98" width="220" height="94" rx="14"/>' + n.numG(190, 130, function (s) { var q = Math.floor(s), m = Math.floor(q / 60); return fn && fn(s) && fn(s)[0] || '02:0' + m + ':' + ('0' + q % 60).slice(-2); }, { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#4A5670' }) + n.numG(190, 172, function (s) { return fn && fn(s) && fn(s)[1] || 'second ' + Math.floor(s); }, { a: 'middle', s: 'font-size:30px;font-weight:700' }); return part(t.hl(80, 98, 220, 94) + g, KP(t.now0(o))); };

  // what stands in the database, on the clock n: [[from, to, text, kind], ...]
  t.dbv = function (n, l, o, now) { return part(t.hl(834, 147, 352, 36) + l.map(function (q) { var c = C[q[3] || 'off']; return n.visG(t.box(834, 147, 352, 36, q[3] || 'off', 9) + text(1010, 173, q[2], { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:' + (q[3] ? c[2] : '#4A5670') }), q[0], q[1]); }).join(''), KP(Object.assign({}, o, { now: now || [] }))); };
  // ---- the line of time
  var X0 = 212, U = 10.8; t.X = function (s) { return X0 + s * U; }; t.LY = { lock: 332, 1: 363, 2: 394, 3: 425 }; var LH = 25;
  // kinds: '1' '2' '3' = the colour of this server (a lock: full, work: pale), late, stop, dead, ask, none
  t.barG = function (lane, a, b, kind, s, dy) {
    var x = t.X(a), w = (b - a) * U, y = t.LY[lane] + (dy || 0), c = /^[123]$/.test(kind) ? C['s' + kind] : { late: ['#F0C4B6', '#B4553F', '#7A3323'], stop: ['#D5DAE4', '#8A94A6', '#33405E'], wait: ['#F1F4F9', '#C3CDDF', '#4A5670'] }[kind], full = lane === 'lock' && /^[123]$/.test(kind);
    return '<rect class="own" x="' + (x + .8) + '" y="' + y + '" width="' + Math.max(2, w - 1.6) + '" height="' + LH + '" rx="5" fill="' + (full ? c[1] : c[0]) + '" stroke="' + c[1] + '" stroke-width="1.400"/>' + (s ? text(x + 9, y + 19.5, s, { s: 'font-size:20px;font-weight:650;fill:' + (full ? '#fff' : c[2]) }) : ''); };
  t.line9 = function (n, o, d) {
    var i, g = t.hl(80, 320, 1120, 162) + '<rect class="sheet" x="80" y="320" width="1120" height="162" rx="14"/>', cid = n.id + 'cl', names = [['lock', 'who has the lock'.slice(8)], [1, 'server one'], [2, 'server two'], [3, 'server three']], dy = 0;
    names = names.filter(function (q) { return !d.lanes || d.lanes.indexOf(q[0]) > -1; });
    names.forEach(function (q) { g += text(94, t.LY[q[0]] + 19.5, q[0] === 'lock' ? 'the lock' : q[1], { s: 'font-size:20px;font-weight:650;fill:' + (q[0] === 'lock' ? '#22304F' : C['s' + q[0]][1]) }); });
    g += '<defs><clipPath id="' + cid + '"><rect x="' + X0 + '" y="324" width="984" height="130"/></clipPath></defs><g clip-path="url(#' + cid + ')">' + (d.bars || []).map(function (q) { return t.barG.apply(0, q); }).join('') + (d.marks || []).map(function (q) { return '<circle class="own" cx="' + (t.X(q[0]) + (q[2] || 0)) + '" cy="' + (t.LY[q[1]] + 12.5) + '" r="6.500" fill="#fff" stroke="#3F7BD8" stroke-width="3"/>'; }).join('') + n.growG(X0 + 984, '<rect class="own" x="-984" y="324" width="984" height="130" fill="#fff"/>', function (s) { return 1 - s * U / 984; }) + '</g>';
    g += '<path class="own" d="M' + X0 + ',455 H1186" stroke="#8794AE" stroke-width="2"/>'; for (i = 0; i <= 90; i += 10) g += '<path class="own" d="M' + t.X(i) + ',328 V459" stroke="#8794AE" stroke-opacity="' + (i ? .22 : .6) + '" stroke-width="1.400"/>' + text(t.X(i), 476, i === 90 ? (d.brk || '90 s') : String(i), { a: i === 90 ? 'end' : 'middle', s: 'font-size:20px;fill:#4A5670' }).replace('x="' + t.X(90) + '"', 'x="1194"');
    g += n.slideG('<path class="own" d="M' + X0 + ',324 V460" stroke="#24345A" stroke-width="2.600"/><circle class="own" cx="' + X0 + '" cy="324" r="5" fill="#24345A"/>', function (s) { return s * U; });
    // brk: the line is cut between 80 and its end
    if (d.brk) g += '<path class="own" d="M' + (t.X(85) - 11) + ',464 l10,-136 h12 l-10,136 Z" fill="#fff"/><path class="own" d="M' + (t.X(85) - 11) + ',464 l10,-136 M' + (t.X(85) + 1) + ',464 l10,-136" stroke="#24345A" stroke-width="2.200" stroke-linecap="round"/>';
    return part(g, KP(Object.assign({}, o, { now: d.now || [] })));
  };
  // a mark on the line of time: a small letter, or a sign, over a lane at second s
  t.letG = function (x, y, z, c) { c = c || '#4C628C'; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-12" y="-8.500" width="24" height="17" rx="2.500" fill="#fff" stroke="' + c + '" stroke-width="1.800"/><path d="M-11,-7 L0,1.500 L11,-7" fill="none" stroke="' + c + '" stroke-width="1.700" stroke-linejoin="round"/></g>'; };
  t.frame = function (x, y, w, h, o, c) { return p('<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="8" fill="none" stroke="' + (c || '#B4553F') + '" stroke-width="3.400"/>', o); };
  // a message between the servers and Redis, in the gap of 42 units. kind: 's1' ... or ok, bad, blue
  t.msgG = function (s, kind, w) { var c = C[kind], z = w || k.tw2(s, 20, 650) + 24; return '<g class="own"><rect x="' + -z / 2 + '" y="-15" width="' + z + '" height="30" rx="8" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2"/></g>' + text(0, 7, s, { a: 'middle', s: 'font-size:20px;font-weight:650;fill:' + c[2] }); };
  t.GY = 207;
  // the code of a script in Redis, in the editor
  t.lua = function (q) { return q.replace(/'[^']*'/g, function (w) { return '<tspan fill=#6AAB73#>' + w + '</tspan>'; }).replace(/\b(if|then|return|end)\b/g, '<tspan fill=#CF8E6D#>$1</tspan>').replace(/redis\.call/g, '<tspan fill=#56A8F5#>redis.call</tspan>').replace(/fill=(#\w+)#>/g, 'fill="$1">'); };
  t.edl = function (x, y, w, title, lines, o, H) { H = H || 29; return W.ide(x, y, w, 62 + lines.length * H, title, t.now0(o), '') + lines.map(function (l, i) { var q = W.src(x + 12, y + 70 + i * H, w - 24, i + 1, l[0], l[1] || t.now0(o), ''); return H > 26 ? q : q.replace(/(<rect[^>]* y=")([\d.]+)("[^>]* height=")([\d.]+)"/g, function (_, a, v, b, h) { return a + (+v + (h - H) / 2) + b + H + '"'; }); }).join(''); };
  // a gear, and the helper (two gears). The job is the large one
  t.gearG = function (x, y, r, c, n) { var s = '', i, N = n || 9, q = function (a, v) { return (x + Math.cos(a) * v).toFixed(1) + ',' + (y + Math.sin(a) * v).toFixed(1); }; for (i = 0; i < N; i++) { var a = i * 2 * Math.PI / N, u = Math.PI / N; s += (i ? 'L' : 'M') + q(a - u * .62, r * .78) + ' L' + q(a - u * .4, r) + ' L' + q(a + u * .4, r) + ' L' + q(a + u * .62, r * .78) + ' '; } return '<g class="own"><path d="' + s + 'Z" fill="' + c + '" stroke="' + c + '" stroke-width="' + r * .08 + '" stroke-linejoin="round"/><circle cx="' + x + '" cy="' + y + '" r="' + r * .32 + '" fill="#fff"/></g>'; };
  // a wheel that turns (id) around its middle
  t.gear = function (id, x, y, r, c) { return '<g transform="translate(' + x + ' ' + y + ')"><g id="' + id + '">' + t.gearG(0, 0, r, c) + '</g></g>'; };
  t.flagG = function (x, y, z, c) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M0,0 V-34" stroke="#33405E" stroke-width="3" stroke-linecap="round"/><path d="M1,-34 H26 L20,-25 L26,-16 H1 Z" fill="' + (c || '#B4553F') + '"/></g>'; };
  // a pile of letters: one small letter is 100 letters
  t.pileG = function (x, y, n, cols, c, gx, gy, z) { var s = '', i; for (i = 0; i < n; i++) s += t.letG(x + (i % cols) * (gx || 28), y + Math.floor(i / cols) * (gy || 21), z || .95, c); return s; };
  t.big = function (x, y, w, h, s, o, kind, z) { return t.cell(x, y, w, h, s, o, kind, { nf: 1, s: 'font-size:' + (z || 27) + 'px;font-weight:650;fill:' + C[kind || ''][2] }); };
  // an envelope with its label. a pencil is not necessary
  t.print = function (o, x, y, w, h, name) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>' + t.printerG(x + 34, y + 32, .8) + text(x + 66, y + 39, name || 'print company', { s: 'font-size:22px;font-weight:650' }), KP(t.now0(o))); };
  t.printerG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')" stroke="#4C628C" stroke-width="2" stroke-linejoin="round"><rect x="-14" y="-24" width="28" height="18" rx="2" fill="#fff"/><rect x="-25" y="-9" width="50" height="23" rx="5" fill="#DCE7FA"/><rect x="-14" y="5" width="28" height="19" rx="2" fill="#fff"/><path d="M-8,12 H8 M-8,18 H4" stroke-width="1.800"/><circle cx="17" cy="-2" r="2" fill="#4C628C" stroke="none"/></g>'; };
  // the number of a holder: a round plate in the card of its server
  t.nrG = function (i, v, kind) { var x = t.slot(i) + (i === 3 ? 214 : 205), y = t.SY + 22, c = kind === 'bad' ? '#B4553F' : C['s' + i][1]; return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="17" fill="' + c + '" stroke="#fff" stroke-width="1.600"/></g><text class="own" x="' + x + '" y="' + (y + 7.3) + '" text-anchor="middle" style="font-size:20.5px;font-weight:700;fill:#fff">' + v + '</text>'; };
  // the two gears of a server: the job and its helper
  t.helpG = function (i, kind) { var x = t.slot(i) + 326, y = t.SY + 53; return t.gearG(x, y, 13, kind === 'off' ? '#8A94A6' : '#3F7BD8', 8); };
  t.sqlG = function (q) { return t.sql(q).replace(/\b(CREATE UNIQUE INDEX|CREATE INDEX|ON)\b(?![^<]*<\/tspan>)/g, '<tspan fill="#9FE0B4">$1</tspan>'); };
  // the command SET, and other lines of a console
  t.TS = 'a test, server one'; t.TW = 'a test, server two';
})();
