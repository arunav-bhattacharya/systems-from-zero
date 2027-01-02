/* The parts of the film "Four times the machine, the same night": the stage of step 5 with the time bar under it, workers and cores, the 3D house of steps 3 and 4.
   Places, names and arguments: see STATE.md. First the small helpers of found-04, then the new ones.
   Colours: part 1 (checks) blue, part 2 (reports) lilac, green = good, red = a problem, grey = others */
(function () {
  var k = KIT, t = k.tl, W = k.work, part = k.part, text = k.text, KP = W.KP, C = t.C, O = k.O3, L = t.L, p = t.p, SZ = t.S, SM = t.SM;
  C.sing = ['#D5E2F8', '#2F62C4', '#22468F'];
  t.GREY = { s: 'font-size:20.5px;fill:#4A5670' }; t.LA = 'labs';
  t.mo = function (x, y, s, z, c, w, a) { return '<text class="mono" xml:space="preserve" x="' + x + '" y="' + y + '"' + (a ? ' text-anchor="' + a + '"' : '') + ' style="font-size:' + (z || 22) + 'px;font-weight:' + (w || 500) + ';fill:' + (c || '#1F2A44') + '">' + s + '</text>'; };
  t.face = function (x, y, z, who, o, nr) { return part('<rect class="hl" x="' + (x - 44 * z) + '" y="' + (y - 87 * z) + '" width="' + 88 * z + '" height="' + 88 * z + '" rx="' + 44 * z + '"/><g class="obj">' + k.ink.portrait(x, y, z, who, nr || 1, {}) + '</g>', KP(t.now0(o))); };
  t.who = function (x, y, who, name, job, o, nr) { return t.face(x + 38, y + 75, .84, who, o, nr) + p(text(x + 88, y + (job ? 34 : 46), name, { s: 'font-size:24px;font-weight:650' }) + (job ? text(x + 88, y + 62, job, t.GREY) : ''), Object.assign({}, o, { now: [] })); };
  t.rw = function (s, q, g, w) { var r = function (v, n) { v = String(v); while (v.length < n) v = ' ' + v; return v; }; return r(s, 6) + r(q, 10) + (typeof g === 'object' ? r('', 7 - String(g[0]).length) + g[1](g[0]) : r(g, 7)) + (w === undefined ? '' : r(w, 9)); };
  t.con = function (c) {
    c = Object.assign({ x: 584, y: 364, w: 616, H: 26, n: 8, title: 'the rented machine, shortened' }, c); var A0 = c.at, T0 = c.tab, off = T0[0] + T0[1], l = ['$ ./gradlew :sim:demo --console=plain -q \\', '  -P main=sfz.found.l05.demo.' + (c.main || 'PayoutNightDemoKt') + ' \\', '  -P args=' + c.arg], z = c.x + 12, w = c.w - 24, yy = function (i) { return c.y + 66 + i * c.H; }, s, E = c.off; k.dir = t.LA;
    if (c.main && !c.arg) { l = ['$ ./gradlew :sim:demo --console=plain -q \\', '  -P main=sfz.found.l05.demo.' + c.main]; }
    s = W.term(c.x, c.y, c.w, 62 + c.n * c.H, c.title, t.now0(O(A0[0], A0[1], E))).replace(/<text class="onb k"[^>]*>zsh<\/text>/, '');
    // the lines of the command: at the table they move up together, as in a terminal; the last one stays at the top. c.M = the movers of the step
    var up = (l.length - 1) * c.H, t0 = L(T0[0], T0[1], 0), late = t0 + 360, out = t.off1(T0[0], late), cl = 'cl' + (t.ncon = (t.ncon || 0) + 1), g = '';
    l.forEach(function (q, i) { var o = O(A0[0], A0[1], i < l.length - 1 ? out : E); if (c.typ && i) o.wait = L(A0[0], A0[1], 0) + [0, 1260, 2740][i] * (c.ms || 1) - 60; g += c.typ ? W.typ(c.typ + i, z, yy(i), w, q, o, L(A0[0], A0[1], 0) + [0, 1260, 2740][i] * (c.ms || 1), 30 * (c.ms || 1)) : W.cmd(z, yy(i), w, q, o); });
    s += '<defs><clipPath id="' + cl + '"><rect x="' + c.x + '" y="' + (c.y + 46) + '" width="' + c.w + '" height="' + (c.n * c.H + 14) + '"/></clipPath></defs><g clip-path="url(#' + cl + ')">' + c.M.add(g.replace(/<rect class="hl[^>]*\/>/g, ''), [[0, 0, 0, 0, 10], [T0[0], t0, 0, -up, 340]]) + '</g>';
    s += W.cmd(z, yy(1), w, '<tspan fill="#A9B0BD">' + (c.head || t.HEAD) + '</tspan>', O(T0[0], late, E));
    c.rows.forEach(function (r, i) { var o = Object.assign({}, r[1]); if (E && !o.off) o.off = E; if (o.on === T0[0]) o.wait = Math.max(L(o.on, o.wait, 0), late + 60); s += W.cmd(z, yy(2 + i), w, r[0], o, r[2]); });
    return t.slim(s, c.H); };
  t.off1 = function (b, ms) { return t.offAt(b, ms, '@' + TIMES[k.step - 1][b - 1][0][0]); };
  t.calc = function (x, y, w, h, gap, rows, z) { return rows.map(function (r, i) { return t.cell(x, y + i * (h + gap), w, h, r[0], r[1], r[2] || '', SZ(z || 27, r[2] || '')); }).join(''); };
  t.GOOD = function (x, y, r) { return t.tickG(x, y, r || 14); }; t.BAD = function (x, y, r) { return t.crossG(x, y, r || 14); };
  t.glow = function (x, y, w, h, o, c) { return p('<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9" fill="' + (c || '#4F7FCB') + '" fill-opacity=".16" stroke="' + (c || '#4F7FCB') + '" stroke-width="2.400"/>', o); };
  t.count = function (x, y, w, h, name, o, list) { return part(t.hl(x, y, w, h) + t.box(x, y, w, h, '', 12) + text(x + 20, y + h / 2 + 8, name, SZ(23)), KP(t.now0(o))) + t.seq(list, function (v, o2, kind) { return part(text(x + w - 20, y + h / 2 + 11, v, { a: 'end', s: 'font-size:32px;font-weight:700;fill:' + C[kind || 'sing'][2] }), KP(o2)); }); };
  t.numG = function (x, y, n) { return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="17" fill="#2C4273"/></g><text class="own" x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>'; };
  t.askG = function (x, y, r) { return '<circle class="own" cx="' + x + '" cy="' + y + '" r="' + r + '" fill="#DCE7FA" stroke="#2F62C4" stroke-width="' + r * .09 + '"/><text class="own" x="' + x + '" y="' + (y + r * .46) + '" text-anchor="middle" style="font-size:' + r * 1.3 + 'px;font-weight:700;fill:#22468F">?</text>'; };
  t.panel = function (x, y, w, h, title, o, z) { return t.sheet(x, y, w, h, o) + (title ? t.tx(x + 22, y + 36, title, Object.assign({}, o, { now: [] }), SZ(z || 22)) : ''); };
  t.path = function (d, c, w, dash) { return '<path class="own" d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>'; };
  // a flight with a list of points goes along straight lines, and each corner is a key: nothing cuts a corner
  var fl0 = t.flights; t.flights = function (id) {
    var F = fl0(id), add = F.add, out = F.out, Z = [], M = id + 'z';
    F.add = function (b, at, html, d, ms) { if (typeof d === 'string') return add(b, at, html, d, ms); Z.push({ id: M + Z.length, b: b, at: at, h: html, d: d, ms: ms || 800 }); return at + 80 + (ms || 800); };
    F.out = function (d, n) { d = out(d, n); var old = d.go, go = {}, j; for (j = 0; j <= n; j++) (function (j) { go[j] = function (mv) { old[j](mv); Z.forEach(function (q) { if (j !== q.b || !mv) { k.see(q.id, 0); return; }
      var P = q.d, T = 0, K = [[0, P[0], 0], [q.at, P[0], 0], [q.at + 80, P[0], 1]], a = 0, S = P.map(function (v, i) { return i ? Math.abs(v[0] - P[i - 1][0]) + Math.abs(v[1] - P[i - 1][1]) : 0; }); S.forEach(function (v) { T += v; });
      P.forEach(function (v, i) { if (!i) return; a += S[i]; K.push([q.at + 80 + q.ms * a / T, v, 1]); }); K.push([q.at + q.ms + 200, P[P.length - 1], 0]); k.fly(q.id, true, K); }); }; })(j);
      d.go = go; d.s += Z.map(function (q) { return part('<g id="' + q.id + '">' + q.h + '</g>', { on: 0, cls: 'keep' }); }).join(''); return d; };
    return F; };
  // ---- a worker (a small blue head with its number), a core (a round place), the machine from above
  t.LILA = ['#E9E1F3', '#8E78B0', '#4F3D70']; C.lila = t.LILA; C.blue2 = ['#4F7FCB', '#2F62C4', '#FFFFFF'];
  t.wkG = function (x, y, z, n, kind) { var c = { '': '#2F62C4', lila: '#7C66A0', off: '#A3AEC2', ok: '#2F7D55' }[kind || '']; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><circle cx="0" cy="-15" r="9.500" fill="' + c + '" stroke="#fff" stroke-width="1.600"/><path d="M-17,17 V9 A17,14 0 0 1 17,9 V17 a3,3 0 0 1 -3,3 H-14 a3,3 0 0 1 -3,-3 Z" fill="' + c + '" stroke="#fff" stroke-width="1.600"/></g>' + (n ? '<text class="own" x="' + x + '" y="' + (y + 14 * z) + '" text-anchor="middle" style="font-size:' + Math.max(19, 17 * z) + 'px;font-weight:700;fill:#fff">' + n + '</text>' : ''); };
  // state: '' = a free place, 'on' = it calculates, 'no' = paid and empty
  t.coreG = function (x, y, r, state) { var c = { '': ['#F3F6FB', '#A3B2CC'], on: ['#DCE7FA', '#2F62C4'], lila: ['#E9E1F3', '#7C66A0'], off: ['#E6EAF1', '#A3AEC2'] }[state || ''], i, s = ''; for (i = 0; i < 12; i++) { var a = i * Math.PI / 6, q = function (v) { return (x + Math.cos(a) * v).toFixed(1) + ',' + (y + Math.sin(a) * v).toFixed(1); }; s += 'M' + q(r + 2) + ' L' + q(r + 2 + r * .16) + ' '; } return '<path class="own" d="' + s + '" stroke="' + c[1] + '" stroke-width="' + r * .09 + '" stroke-linecap="round"/><circle class="own" cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="' + (state === 'on' || state === 'lila' ? 4 : 2.4) + '"/>'; };
  t.boardG = function (x, y, w, h) { var q = function (a, b) { return '<circle cx="' + a + '" cy="' + b + '" r="4" fill="#A3B2CC"/>'; }; return '<g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16" fill="#FBFCFE" stroke="#6E86AB" stroke-width="2.600"/>' + q(x + 13, y + 13) + q(x + w - 13, y + 13) + q(x + 13, y + h - 13) + q(x + w - 13, y + h - 13) + '</g>'; };
  t.seatG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')" fill="none" stroke="#7C89A3" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M-9,-20 V2 H9 M-9,2 V16 M9,2 V16"/></g>'; };
  // a pile of reports, one page with a table and a picture, a stopwatch with its time
  // lay: 'page' | 'tab' | 'pic' = only this layer, for a report that grows
  t.repG = function (x, y, w, h, name, sum, lay) { var z = w / 170, on = function (v, g) { return !lay || lay === v ? '<g class="own">' + g + '</g>' : ''; };
    return on('page', '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + 8 * z + '" fill="#fff" stroke="#8E78B0" stroke-width="2"/>') + (name ? on('page', text(x + 14, y + h * .15, name, t.S(21, 'lila')) + text(x + w - 14, y + h * .15, sum, { a: 'end', s: 'font-size:22px;font-weight:700;fill:#4F3D70' })) : on('page', '<path d="M' + (x + 14 * z) + ',' + (y + h * .17) + ' h' + w * .45 + '" stroke="#7C66A0" stroke-width="' + Math.max(2, 5 * z) + '" stroke-linecap="round"/>'))
      + on('tab', [0, 1, 2].map(function (i) { return '<path d="M' + (x + 14 * z) + ',' + (y + h * (.3 + i * .1)) + ' H' + (x + w - 14 * z) + '" stroke="#CFC3E0" stroke-width="' + Math.max(1.6, 3 * z) + '" stroke-linecap="round"/>'; }).join(''))
      + on('pic', [.5, .8, .35, 1].map(function (v, i) { return '<rect x="' + (x + w * (.14 + i * .19)) + '" y="' + (y + h * (.93 - v * .33)) + '" width="' + w * .13 + '" height="' + h * v * .33 + '" rx="' + 2 * z + '" fill="' + (i === 3 ? '#7C66A0' : '#BBA9D3') + '"/>'; }).join('')); };
  t.pileG = function (x, y, w, h, n) { var i, s = ''; for (i = n - 1; i >= 0; i--) s += i ? '<rect class="own" x="' + (x + i * 5) + '" y="' + (y - i * 5) + '" width="' + w + '" height="' + h + '" rx="5" fill="#fff" stroke="#8E78B0" stroke-width="1.500"/>' : t.repG(x, y, w, h); return s; };
  // an old case of fraud: a card with a mask
  t.maskG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-30" y="-20" width="60" height="40" rx="5" fill="#F3F5F9" stroke="#6E7C96" stroke-width="2"/><path d="M-30,-11 H30" stroke="#A3AEC2" stroke-width="5"/><path d="M-17,1 Q-9,-4 0,1 Q9,-4 17,1 Q17,13 8,12 Q3,11 0,7 Q-3,11 -8,12 Q-17,13 -17,1 Z" fill="#33456B"/><circle cx="-8" cy="5" r="2.600" fill="#fff"/><circle cx="8" cy="5" r="2.600" fill="#fff"/></g>'; };
  // ---- THE STAGE, from step 5 to the end. FI the file, MA the machine, LI the list, BA the bank; TB the time bar under it
  var FI = t.FI = { x: 80, y: 104, w: 224, h: 320 }, MA = t.MA = { x: 348, y: 104, w: 450, h: 320 }, LI = t.LI = { x: 842, y: 104, w: 208, h: 320 }, BA = t.BA = { x: 1094, y: 104, w: 106, h: 320 }, TB = t.TB = { x: 80, y: 444, w: 1120, h: 196 };
  t.head = function (q, name, kind, h) { var c = C[kind]; h = h || q.h; return t.hl(q.x, q.y, q.w, h) + '<rect class="sheet" x="' + q.x + '" y="' + q.y + '" width="' + q.w + '" height="' + h + '" rx="14"/><path class="own" d="M' + (q.x + 1) + ',' + (q.y + 36) + ' V' + (q.y + 14) + ' a13,13 0 0 1 13,-13 H' + (q.x + q.w - 14) + ' a13,13 0 0 1 13,13 V' + (q.y + 36) + ' Z" fill="' + c[0] + '"/>' + text(q.x + q.w / 2, q.y + 26, name, SM(21, kind)); };
  t.FY = function (i) { return 168 + i * 34; }; t.PAY = ['pay-1,rosa,500', 'pay-2,adam,20', 'pay-3,rosa,40', 'pay-4,eli,7'];
  // the file: short = only its four lines (to y 300), else the long one. fileRow(i, o), fileMore(o): the grey lines below, fileSum(o, s): its size
  t.file = function (o, short) { return part(t.head(FI, 'one file', 'q', short ? 200 : 0), KP(t.now0(o))); };
  t.fileRow = function (i, o, kind) { return part('<rect class="hl" x="' + (FI.x + 8) + '" y="' + (t.FY(i) - 21) + '" width="' + (FI.w - 16) + '" height="30" rx="7"/>' + t.mo(FI.x + 20, t.FY(i), t.PAY[i], 21, kind ? C[kind][2] : 0, 500), KP(t.now0(o))); };
  t.moreG = function (q, y1, y2) { var s = '', y, i = 0; for (y = y1; y <= y2; y += 11) { s += 'M' + (q.x + 20) + ',' + y + ' h' + (q.w - 40 - [20, 46, 8, 34][i++ % 4]) + ' '; } return '<path class="own" d="' + s + '" stroke="#B9C6DC" stroke-width="3.600" stroke-linecap="round"/>'; };
  t.fileMore = function (o) { return p(t.moreG(FI, 292, 372), o); };
  t.fileSum = function (o, s) { return part('<rect class="hl" x="' + (FI.x + 8) + '" y="384" width="' + (FI.w - 16) + '" height="34" rx="8"/>' + text(FI.x + FI.w / 2, 409, s || '960,000 lines', SM(22)), KP(t.now0(o))); };
  // the machine: an empty frame with its name; what is in it belongs to the step. Inner space: x 360 to 786, y 150 to 414
  t.machine = function (o, name) { return part(t.head(MA, name || 'the machine, 1 core', 'blue'), KP(t.now0(o))); };
  // the list for the bank. listRow(i, name, sum, o, kind)
  t.list = function (o, short, name) { return part(t.head(LI, name || 'list for the bank', 'ok', short ? 200 : 0), KP(t.now0(o))); };
  t.listRow = function (i, name, sum, o, kind) { var y = t.FY(i); return part('<rect class="hl" x="' + (LI.x + 8) + '" y="' + (y - 21) + '" width="' + (LI.w - 16) + '" height="30" rx="7"/>' + t.mo(LI.x + 22, y, name, 21, kind ? C[kind][2] : 0, 500) + t.mo(LI.x + LI.w - 22, y, sum, 21, kind ? C[kind][2] : 0, 700, 'end'), KP(t.now0(o))); };
  t.listMore = function (o, y2) { return p(t.moreG(LI, 292, y2 || 372), o); };
  t.listSum = function (o, s) { return part('<rect class="hl" x="' + (LI.x + 8) + '" y="384" width="' + (LI.w - 16) + '" height="34" rx="8"/>' + text(LI.x + LI.w / 2, 409, s || '4,800 shops', SM(22)), KP(t.now0(o))); };
  t.houseG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-36,-16 L0,-36 L36,-16 Z" fill="#8FA9D6" stroke="#3E5A8F" stroke-width="2" stroke-linejoin="round"/><path d="M-26,-12 V20 M-9,-12 V20 M9,-12 V20 M26,-12 V20" stroke="#3E5A8F" stroke-width="6.500"/><path d="M-37,25 H37 M-34,-12 H34" stroke="#3E5A8F" stroke-width="5" stroke-linecap="round"/></g>'; };
  t.bank = function (o) { return part(t.hl(BA.x, BA.y, BA.w, BA.h) + t.box(BA.x, BA.y, BA.w, BA.h, '', 14) + t.houseG(BA.x + 53, 168, 1.05) + text(BA.x + 53, 228, 'the bank', SM(21)), KP(t.now0(o))); };
  t.until = function (o) { return p(t.stcG(BA.x + 53, 284, 32, 3, 0) + text(BA.x + 53, 350, 'takes it', SM(20.5)) + text(BA.x + 53, 376, 'until 3:00', SM(20.5)), o); };
  var hz = function (a, b, o, y) { y = y || 264; return t.arrow('M' + a + ',' + y + ' H' + (b - 5), b, y, 'r', o); };
  t.a1 = function (o) { return hz(310, 342, o); }; t.a2 = function (o) { return hz(804, 836, o); }; t.a3 = function (o) { return hz(1056, 1088, o); };
  // the full stage as at the end of step 5. rows: 1 = with the three sums
  t.stage = function (o, x) { x = x || {}; return t.file(o) + [0, 1, 2, 3].map(function (i) { return t.fileRow(i, o); }).join('') + t.fileMore(o) + t.fileSum(o) + t.a1(o) + t.machine(o, x.name) + t.a2(o) + t.list(o, 0, x.list) + (x.rows ? [['rosa', '540'], ['adam', '20'], ['eli', '7']].map(function (q, i) { return t.listRow(i, q[0], q[1], o); }).join('') + t.listMore(o) + t.listSum(o) : '') + t.a3(o) + t.bank(o) + t.until(o); };
  // ---- THE TIME BAR: 1:00 at x 256, 5:00 at x 1120, 3.6 units for a minute. Row 0: the old machine, one lane (y 496, h 36). Row 1: y 550, h 78 = four lanes of 18
  t.TX = function (m) { return 256 + m * 3.6; }; t.RW = [[496, 36], [550, 78]]; t.LN = function (i) { return 550 + i * 20; };
  t.axis = function (o) { return part('<rect class="sheet" x="' + TB.x + '" y="' + TB.y + '" width="' + TB.w + '" height="' + TB.h + '" rx="14"/>' + t.path('M' + t.TX(0) + ',486 H' + t.TX(240) + [0, 60, 120, 180, 240].map(function (m) { return ' M' + t.TX(m) + ',480 v12'; }).join(''), '#8FA3C4', 2.4) + [1, 2, 4, 5].map(function (h) { return text(t.TX(h * 60 - 60), 472, h + ':00', SM(20.5)); }).join('') + t.path([0, 60, 180, 240].map(function (m) { return 'M' + t.TX(m) + ',494 V630'; }).join(' '), '#E1E8F2', 1.6), KP(t.now0(o))); };
  t.mark3 = function (o) { return part('<rect class="hl" x="' + (t.TX(120) - 88) + '" y="450" width="176" height="31" rx="8"/>' + text(t.TX(120), 472, 'bank closes 3:00', SM(20.5)) + t.path('M' + t.TX(120) + ',480 V632', '#24345A', 3.4, '1 7'), KP(t.now0(o))); };
  t.rowName = function (r, a, b, o) { var y = t.RW[r][0] + (r ? 8 : 0); return p(text(96, y + (b ? 24 : 25), a, SZ(21)) + (b ? text(96, y + 50, b, { s: 'font-size:20px;fill:#4A5670' }) : ''), o); };
  // a piece of a bar. y, h: its place; from, to: minutes after 1:00. kind: blue = the checks, lila = the reports, q = grey, free = an empty place of a core
  t.pieceG = function (y, h, a, b, kind, s) { var c = { blue: ['#4F7FCB', '#fff'], lila: ['#8E78B0', '#fff'], q: ['#A3AEC2', '#22304F'], free: ['#F6F8FC', '#7C89A3'] }[kind], x = t.TX(a), w = (b - a) * 3.6; return '<rect class="own" x="' + (x + 1) + '" y="' + y + '" width="' + (w - 2) + '" height="' + h + '" rx="5" fill="' + c[0] + '"' + (kind === 'free' ? ' stroke="#B4C0D6" stroke-width="1.500" stroke-dasharray="6 5"' : '') + '/>' + (s ? '<text class="own" x="' + (x + w / 2) + '" y="' + (y + h / 2 + 7.5) + '" text-anchor="middle" style="font-size:21px;font-weight:650;fill:' + c[1] + '">' + s + '</text>' : ''); };
  t.piece = function (y, h, a, b, kind, s, o) { var x = t.TX(a), w = (b - a) * 3.6; return part('<rect class="hl" x="' + (x - 4) + '" y="' + (y - 4) + '" width="' + (w + 8) + '" height="' + (h + 8) + '" rx="8"/>' + t.pieceG(y, h, a, b, kind, s), KP(t.now0(o))); };
  // the same piece, and it grows from the left during ms, n small steps. It begins at the word w of sentence b
  t.pieceGrow = function (y, h, a, b, kind, s, b0, w, ms, off) { var n = Math.max(6, Math.round(ms / 90)), i, r = '', t0 = L(b0, w); for (i = 0; i < n; i++) { r += p('<rect class="own" x="' + (t.TX(a) + 1 + (i ? i * ((b - a) * 3.6 - 2) / n - 1 : 0)) + '" y="' + y + '" width="' + (((b - a) * 3.6 - 2) / n + (i ? 1 : 0)) + '" height="' + h + '" fill="' + { blue: '#4F7FCB', lila: '#8E78B0', q: '#A3AEC2' }[kind] + '"/>', O(b0, t0 + i * ms / n, off)); } return r + t.piece(y, h, a, b, kind, s, O(b0, t0 + ms, off)); };
  // the time after 3:00: a red line under the bar and its end
  t.late = function (y, to, o, s) { var x = t.TX(120), x2 = t.TX(to); return p(t.path('M' + (x + 5) + ',' + (y - 5) + ' v10 M' + (x + 5) + ',' + y + ' H' + (x2 - 3) + ' v-5 v10', '#B4553F', 3.6), o) + (s ? part('<rect class="hl hbad" x="' + ((x + x2) / 2 - 90) + '" y="' + (y + 6) + '" width="180" height="30" rx="8"/>' + text((x + x2) / 2, y + 28, s, SM(21, 'bad')), KP(t.now0(o))) : ''); };
  t.endAt = function (m, y, s, o, kind) { var c = C[kind || '']; return part('<rect class="hl" x="' + (t.TX(m) - 2) + '" y="' + (y - 20) + '" width="76" height="40" rx="9"/><rect class="own" x="' + (t.TX(m) + 4) + '" y="' + (y - 15) + '" width="64" height="30" rx="7" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.800"/>' + text(t.TX(m) + 36, y + 7.5, s, SM(21, kind)), KP(t.now0(o))); };
  // ---- soft 3D: a house cut open. Upper floor with five rooms and a floor before them, one narrow stair at its right end
  // the places in it: t.HP(x, y, z)(u, v, h): rooms u -120, -60, 0, 60, 120 (v 14), the floor before them v -20, the steps t.ST(i), i 0 to 8
  var P = PRO, K = P.K, FL = 66, HT = 128, VV = 34, WL = { t: '#FFFFFF', l: '#F7F5F1', r: '#E6E3DD' }, WO = { t: '#E0CBAE', l: '#CDB492', r: '#B3977A' };
  t.HP = function (x, y, z) { return function (u, v, h) { var q = P.Q(0, 0, u, v, h || 0); return [x + q[0] * z, y + q[1] * z]; }; }; t.ST = function (i) { return [156 + i * 11, -20, FL - (i + 1) * 6.6]; }; t.FLOOR = FL;
  K.StairHouse = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -156, 262, -40, 40), g = function (m, q) { return '<g transform="' + m + '">' + q + '</g>'; }, i, b = '', T = P.T, RO = { t: '#DDB1A3', l: '#C07F6E', r: '#A06353' };
    s += P.box(x, y, -156, 262, -40, 40, -4, 0, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' });
    // the ground floor is closed; five windows
    s += P.box(x, y, -150, 150, -VV, VV, 0, FL - 4, WL, { R: 2 }); for (i = 0; i < 5; i++) b += P.glass(-131 + i * 60, 18, 24, 22, T.blue.g); s += g(P.onU(x, y, -VV, FL - 4), b); b = '';
    s += P.box(x, y, -151, 151, -VV - 1, VV, FL - 4, FL, WO, { R: 1.5 });
    // the upper floor is open: back wall, left wall, rooms with walls between them
    s += P.box(x, y, -150, 151, VV - 3, VV, FL, HT, WL, { R: 1 }); ['sage', 'blue', 'plum', 'teal', 'brick'].forEach(function (c, i) { var u = -149 + i * 60; b += '<rect x="' + u + '" y="0" width="59" height="' + (HT - FL) + '" fill="' + P.mix(T[c].t, '#FFFFFF', .35) + '"/>' + P.glass(u + 19, 12, 22, 20, T.blue.g); }); s += g(P.onU(x, y, VV - 3, HT), b);
    s += P.box(x, y, -151, -148, -VV, VV, FL, HT, WL, { R: 1 });
    ['sage', 'blue', 'plum', 'teal', 'brick'].forEach(function (c, i) { var u = -149 + i * 60; s += P.plate(x, y, u + 3, u + 56, -6, VV - 5, FL + .2, P.mix(T[c].t, '#FFFFFF', .1), { R: 1.5 }); });
    for (i = 1; i < 5; i++) s += P.box(x, y, -151 + i * 60, -148 + i * 60, -7, VV - 3, FL, HT, WL, { R: .8 });
    // the stair: a wall behind it, ten steps, a rail
    s += P.box(x, y, 148, 262, -6, -3, 0, HT, WL, { R: 1 }) + P.box(x, y, 148, 151, -3, VV, FL, HT, WL, { R: .8 });
    for (i = 0; i < 9; i++) s += P.box(x, y, 150 + i * 11, 161 + i * 11, -32, -7, 0, FL - (i + 1) * 6.6, WO, { R: .8 });
    s += P.box(x, y, -156, 154, VV - 5, VV + 8, HT, HT + 7, RO, { R: 2.5 }) + P.box(x, y, -156, -146, -VV - 2, VV + 8, HT, HT + 7, RO, { R: 2.5 }) + P.box(x, y, 146, 268, -9, 3, HT, HT + 7, RO, { R: 2.5 });
    return s;
  };
  // a person who holds a box: a figure with its arms to the front, and a moving box on its hands. z: the size
  t.manG = function (who, z, nr) { return k.draw('Figure', 0, 0, z, { who: who, nr: nr || 1 }); };
  t.carryG = function (who, z) { return k.draw('Figure', 0, 0, z, { who: who, nr: 4 }) + k.draw('MoveBox', 20 * z, -49 * z, .52 * z, { label: 0, flat: 1 }); };
  t.boxG = function (x, y, z) { return k.draw('MoveBox', x, y, z, { label: 0 }); };
})();
