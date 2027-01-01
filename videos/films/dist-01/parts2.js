/* The stage of the film "Did he pay or not?" and the things that move on it.
   t.movers(id)        things that go from place to place: m.add(drawing, [[sentence, '@word', x, y, ms, opacity], ...]). The middle of the drawing is at x y. m.go goes into t.end
   t.seq(list, draw)   one place with values that follow each other: [[sentence, '@word', value, kind, now], ...]; the old one goes when the new one comes
   t.dial, t.spins     a stopwatch whose hand turns: [[sentence, '@word', from, to (turns), ms], ...]
   t.Z                 the places of the stage: phone left, network in the middle, server right, table behind it. They are the same in all steps
   t.ph, t.scrn        a phone, and one state of its screen. t.net, t.sw the network and its switch. t.srv the server. t.tab, t.row, t.acc, t.cnt the table, a row, the account, the number of rows
   t.reqG, t.ansG      the request (blue) and the answer (green); t.lostG the same card, lost. t.six one card of the six cases
   t.carG, t.hillG     a car from the side, the road tunnel (also used in the opening)
   PRO.K.Sofa          a sofa for two, from its front: an object that the store does not have */
(function () {
  var k = KIT, t = k.tl, W = k.work, part = k.part, text = k.text, KP = W.KP, C = t.C, O = k.O3, L = t.L, E = 'cubic-bezier(.45,0,.2,1)', p = t.p;
  t.movers = function (id) {
    var Q = []; return {
      add: function (html, plan, hl) { var n = id + 'm' + Q.length; Q.push([n, plan]); return part('<g id="' + n + '">' + html + '</g>', { on: 0, cls: 'keep' }); },
      go: function (j, mv) { Q.forEach(function (q) {
        var st = [[q[1][0][2], q[1][0][3]], 0], K = null; q[1].forEach(function (e) { var P = [e[2], e[3]], o = e[5] === undefined ? 1 : e[5]; if (e[0] > j) return; if (e[0] < j || !mv) { st = [P, o]; return; }
          K = K || [[0, st[0], st[1]]]; var a = Math.max(L(j, e[1]), K[K.length - 1][0]);
          if (!st[1]) K.push([a, P, 0], [a + 160, P, o]); else if (!o) K.push([a, st[0], st[1], E], [a + (e[4] || 160), P, 0]); else K.push([a, st[0], st[1], E], [a + (e[4] || 600), P, o]); st = [P, o]; });
        if (K) k.fly(q[0], true, K); else k.fly(q[0], false, [[0, st[0], st[1]]]); }); } };
  };
  t.seq = function (l, fn) { return l.map(function (q, i) { var n = l[i + 1]; if (q[2] === null) return ''; return fn(q[2], O(q[0], q[1], n ? n[0] + (n[1] || '') : 0, q[4]), q[3] || ''); }).join(''); };
  // ---- a stopwatch. Its hand turns: k.el(id)
  t.dialG = function (id, x, y, r, c) { var i, s = ''; for (i = 0; i < 12; i++) { var g = i * Math.PI / 6, q = function (v) { return (x + Math.sin(g) * v).toFixed(1) + ',' + (y - Math.cos(g) * v).toFixed(1); }; s += 'M' + q(r * (i % 3 ? .84 : .76)) + ' L' + q(r * .92) + ' '; } c = c || '#24345A'; return '<g class="own"><path d="M' + x + ',' + (y - r) + ' v' + -r * .2 + ' M' + (x - r * .22) + ',' + (y - r * 1.24) + ' h' + r * .44 + '" stroke="' + c + '" stroke-width="' + r * .12 + '" stroke-linecap="round"/><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="#fff" stroke="' + c + '" stroke-width="' + r * .09 + '"/><path d="' + s + '" stroke="' + c + '" stroke-width="' + r * .045 + '" stroke-linecap="round"/><g transform="translate(' + x + ' ' + y + ')"><g id="' + id + '"><path d="M0,' + r * .14 + ' V' + -r * .72 + '" stroke="#3F7BD8" stroke-width="' + r * .09 + '" stroke-linecap="round"/></g></g><circle cx="' + x + '" cy="' + y + '" r="' + r * .09 + '" fill="' + c + '"/></g>'; };
  t.dial = function (id, x, y, r, o) { return part('<circle class="hl" cx="' + x + '" cy="' + y + '" r="' + (r + 7) + '"/>' + t.dialG(id, x, y, r), KP(t.now0(o))); };
  t.spin = function (id, plan) { return function (j, mv) {
    var st = 0, K = null; plan.forEach(function (e) { if (e[0] > j) return; if (e[0] < j || !mv) { st = e[3]; return; } K = K || [[0, st]]; var a = Math.max(L(j, e[1]), K[K.length - 1][0]); K.push([a, st], [a + 1, e[2]], [a + (e[4] || 1500), e[3]]); st = e[3]; });
    K = K || [[0, st], [1, st]]; var D = K[K.length - 1][0], R = function (v) { return 'rotate(' + v * 360 + 'deg)'; };
    k.el(id).animate(K.map(function (q) { return { transform: R(q[1]), offset: q[0] / D }; }), { duration: mv ? D * k.RATE : 1, fill: 'forwards' }); }; };

  // ---- the stage
  var Z = t.Z = { ph: [80, 104, 160, 262], net: [284, 142, 300, 214], srv: [648, 142, 190, 214], tab: [870, 142, 324, 214], yr: 204, ya: 258, yf: 292, xn: 434, xs: 743 };
  t.field = function (o, x, y, w, h, s) { return p('<rect class="own" x="' + (x || 262) + '" y="' + (y || 100) + '" width="' + (w || 946) + '" height="' + (h || 270) + '" rx="18" fill="#E6EAF1"/>' + text((x || 262) + 24, (y || 100) + 29, s || 'the phone cannot see this', { s: 'font-size:20.5px;font-weight:600;fill:#4A5670' }), o); };
  t.ph = function (x, y, w, h, o, name, dark) { return part('<rect class="hl" x="' + (x - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="30"/><g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="24" fill="#1F2A44"/><rect x="' + (x + 7) + '" y="' + (y + 7) + '" width="' + (w - 14) + '" height="' + (h - 14) + '" rx="18" fill="' + (dark ? '#33415F' : '#fff') + '"/><rect x="' + (x + w / 2 - 22) + '" y="' + (y + 13) + '" width="44" height="9" rx="4.500" fill="#1F2A44"/></g>' + (name ? text(x + w / 2, y + 48, name, { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:#4A5670' }) : ''), KP(t.now0(o))); };
  t.mini = function (x, y, w, h, o, dark) { return p('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="15"/><g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10" fill="#1F2A44"/><rect x="' + (x + 4) + '" y="' + (y + 4) + '" width="' + (w - 8) + '" height="' + (h - 8) + '" rx="7" fill="' + (dark ? '#33415F' : '#fff') + '"/><rect x="' + (x + w / 2 - 8) + '" y="' + (y + 7) + '" width="16" height="4" rx="2" fill="#1F2A44"/></g>', o); };
  t.phone = function (o, name) { return t.ph(80, 104, 160, 262, o, name === undefined ? 'phone' : name); };
  // the words on the phone are the same in all six cases
  t.out = function (o) { return t.two(92, 196, 136, 66, 'timed out', '0 bytes', o, 'bad', [21.5, 20.5]); };
  t.wait = function (o) { return t.two(92, 196, 136, 66, 'sent', 'it waits', o, 'blue', [21.5, 20.5]); };
  t.pay = function (o) { return t.tx(160, 182, 'pay 40', t.now0(o), { a: 'middle', s: 'font-size:22px;font-weight:650' }); };
  t.dark = function (o) { return t.ph(80, 104, 160, 262, o, '', 1) + p(text(160, 226, 'timed out', { a: 'middle', s: 'font-size:21.5px;font-weight:600;fill:#B9C6DC' }) + text(160, 252, '0 bytes', { a: 'middle', s: 'font-size:20.5px;fill:#B9C6DC' }), o); };
  t.net = function (o, name) { var x = 284, y = 142; return part(t.hl(x, y, 300, 214) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="300" height="214" rx="14"/>' + k.known('network', x + 26, y + 24, 32) + text(x + 50, y + 32, name || 'network', { s: 'font-size:22px;font-weight:650' }) + (name ? '' : text(574, 174, 'a small program', { a: 'end', s: 'font-size:20px;fill:#4A5670' })), KP(t.now0(o))); };
  t.lanes = function (o, o2) { return t.arrow('M250,204 H636', 640, 204, 'r', t.now0(o), '#8FA9D6') + t.arrow('M640,258 H254', 250, 258, 'l', t.now0(o2 || o), '#93BFA5'); };
  var SW = [['good', 72], ['lose', 72], ['hold for 5 s', 128]];
  t.sw = function (i, o, kind) { var x = 292 + [0, 78, 156][i]; return t.cell(x, 318, SW[i][1], 32, SW[i][0], o, kind || 'off', { nf: 1, s: 'font-size:20px;font-weight:' + (kind ? 700 : 500) + ';fill:' + (kind ? '#1D3566' : '#4A5670') }); };
  t.sws = function (o) { return [0, 1, 2].map(function (i) { return t.sw(i, t.now0(o)); }).join(''); };
  t.srv = function (o, kind, x, w, h) { var c = { off: ['#E1E5EC', '#8A94A6'], bad: ['#DADFE8', '#8A94A6'] }[kind]; x = x || 648; w = w || 190; h = h || 214; return part(t.hl(x, 142, w, h) + (c ? '<rect class="own" x="' + x + '" y="142" width="' + w + '" height="' + h + '" rx="14" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2"/>' : '<rect class="sheet" x="' + x + '" y="142" width="' + w + '" height="' + h + '" rx="14"/>') + k.known('rack', x + 26, 166, 32) + text(x + 50, 174, 'server', { s: 'font-size:22px;font-weight:650' }), KP(t.now0(o))); };
  t.prog = function (o, kind) { return t.cell(666, 232, 154, 52, 'program', o, kind || '', { nf: 1, s: 'font-size:21.5px;font-weight:650;fill:' + C[kind || ''][2] }); };
  t.state = function (s, o, kind) { return t.cell(660, 300, 166, 42, s, o, kind || 'off', t.S(20.5, kind || 'q')); };
  t.toTab = function (o) { return t.arrow('M842,258 H860', 866, 258, 'r', t.now0(o), '#8794AE'); };
  var TX = [888, 950, 1046, 1116];
  t.tab = function (o, name) { return part(t.hl(870, 142, 324, 214) + '<rect class="sheet" x="870" y="142" width="324" height="214" rx="14"/>' + k.known('table', 896, 166, 32) + text(920, 174, name || 'payments', { s: 'font-size:22px;font-weight:650' }) + ['id', 'to', 'dollars', 'state'].map(function (q, i) { return text(TX[i] - (i === 2 ? 12 : 0), 201, q, { s: 'font-size:20px;fill:#4A5670' }); }).join(''), KP(t.now0(o))); };
  t.row = function (i, a, o, kind) { var y = 214 + i * 36, c = C[kind || 'ok']; return part('<rect class="hl" x="876" y="' + (y - 3) + '" width="312" height="38" rx="8"/>' + t.box(880, y, 304, 32, kind || 'ok', 6) + a.map(function (q, j) { return text(TX[j], y + 23, q, { s: 'font-size:20.5px;font-weight:650;fill:' + c[2] }); }).join(''), KP(t.now0(o))); };
  t.R1 = ['8001', 'taxi 88', '40', 'paid']; t.R2 = ['8002', 'taxi 88', '40', 'paid'];
  t.accB = function (o) { return part(t.hl(880, 298, 304, 48) + t.box(880, 298, 304, 48, '', 8) + text(894, 329, 'account of Frank', { s: 'font-size:20.5px;font-weight:600;fill:#4A5670' }), KP(t.now0(o))); };
  t.acc = function (v, o) { return t.tx(1170, 331, v, t.now0(o), { a: 'end', s: 'font-size:27px;font-weight:700;fill:#22304F' }); };
  t.cnt = function (v, o) { return p('<rect class="hl" x="1086" y="150" width="102" height="29" rx="9"/>' + text(1182, 174, v, { a: 'end', s: 'font-size:22px;font-weight:700;fill:#22304F' }), o); };

  // ---- the cards on the way
  t.cardG = function (a, kind, w, b, h) { var c = C[kind]; w = w || 104; h = h || (b ? 54 : 34); return '<g class="own"><rect x="' + -w / 2 + '" y="' + (-h / 2 + 2) + '" width="' + w + '" height="' + h + '" rx="8" fill="#24345A" fill-opacity=".12"/><rect x="' + -w / 2 + '" y="' + -h / 2 + '" width="' + w + '" height="' + h + '" rx="8" fill="' + c[0] + '" stroke="' + { blue: '#4F7FCB', ok: '#3F8F5F', bad: '#B4553F' }[kind] + '" stroke-width="2"/></g>' + text(0, b ? -4 : 7.4, a, t.SM(20.5, kind, 700)) + (b ? text(0, 19, b, t.SM(20, kind)) : ''); };
  t.reqG = function (a, b, w) { return t.cardG(a || 'pay 40', 'blue', w, b); }; t.ansG = function (a, b, w) { return t.cardG(a || 'paid', 'ok', w, b); };
  t.crossG = function (x, y, r) { var a = r * .36; return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="#B4553F"/><path d="M' + (x - a) + ',' + (y - a) + ' l' + 2 * a + ',' + 2 * a + ' m0,' + -2 * a + ' l' + -2 * a + ',' + 2 * a + '" stroke="#fff" stroke-width="' + r * .24 + '" stroke-linecap="round"/></g>'; };
  t.tickG = function (x, y, r) { return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="#3F8F5F"/><path d="M' + (x - r * .44) + ',' + (y + r * .04) + ' l' + r * .31 + ',' + r * .32 + ' l' + r * .56 + ',' + -r * .64 + '" fill="none" stroke="#fff" stroke-width="' + r * .24 + '" stroke-linecap="round" stroke-linejoin="round"/></g>'; };
  t.lostG = function (a, w, b) { w = w || 104; return t.cardG(a, 'bad', w, b) + t.crossG(w / 2, b ? -27 : -17, 12); };
  t.lateG = function (x, y) { return '<g transform="translate(' + (x || 0) + ' ' + (y || 0) + ')">' + t.stcG(0, 0, 17, 3, 0) + '</g>'; };
  // one card of the six cases: its number and name; below it the rows in the table
  t.SIX = [['there, lost', 'on the way there, lost'], ['there, late', 'on the way there, late'], ['server, off', 'in the server, no power'], ['server, stops', 'in the server, it stops'], ['back, lost', 'on the way back, lost'], ['back, late', 'on the way back, late']];
  t.six = function (i, vals, o, now) { var x = 80 + i * 188, y = 576; return t.p(t.hl(x, y, 180, 62) + t.box(x, y, 180, 62, '', 10) + text(x + 12, y + 25, (i + 1) + '  ' + t.SIX[i][0], { s: 'font-size:20.5px;font-weight:650' }), Object.assign({}, o, { now: now || [] })) + t.seq(vals, function (v, q, kind) { return t.tx(x + 12, y + 51, v, q, { s: 'font-size:20.5px;font-weight:' + (kind ? 700 : 500) + ';fill:' + (kind ? C[kind][2] : '#4A5670') }); }); };
  // the clock of six seconds later
  t.later = function (id, o) { return t.sheet(1046, 388, 160, 172, t.now0(o)) + t.dial(id, 1126, 452, 36, o) + t.tx(1126, 530, '6 s later', o, { a: 'middle', s: 'font-size:23px;font-weight:650' }); };

  // ---- a car from the side, 92 wide, its wheels stand on y = 0
  t.carG = function (x, y, z, kind, plate) { var c = { '': ['#DCE7FA', '#24345A'], blue: ['#8FB0EA', '#24345A'], ok: ['#A9D6BC', '#23614A'], bad: ['#EDB8A8', '#8E3A25'] }[kind || '']; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-46,-11 V-24 q0,-5 5,-6 l13,-3 q9,-14 20,-14 h14 q11,0 20,14 l14,3 q6,1 6,7 V-11 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.800" stroke-linejoin="round"/><path d="M-22,-32 q7,-10 15,-10 h3 v10 Z M1,-42 h6 q8,0 14,10 H1 Z" fill="#fff" stroke="' + c[1] + '" stroke-width="1.300" stroke-linejoin="round"/><circle cx="-26" cy="-9" r="9" fill="#33405E"/><circle cx="-26" cy="-9" r="3.600" fill="#fff"/><circle cx="27" cy="-9" r="9" fill="#33405E"/><circle cx="27" cy="-9" r="3.600" fill="#fff"/>' + (plate ? '<rect x="-15" y="-29" width="30" height="13" rx="2" fill="#fff" stroke="' + c[1] + '" stroke-width="1.200"/>' : '') + '</g>'; };
  // the hill with its road tunnel, from the side. x, y = the left end of the road; w = its length, h = the height of the hill
  t.hillG = function (x, y, w, h) { var X = function (f) { return (x + w * f).toFixed(1); }, Y = function (f) { return (y - h * f).toFixed(1); }, i, aw = Math.max(20, Math.min(34, w * .1)), ah = Math.max(50, Math.min(74, h * .4)), s = '<g class="own"><path d="M' + x + ',' + y + ' C' + X(.07) + ',' + Y(.5) + ' ' + X(.16) + ',' + Y(.86) + ' ' + X(.34) + ',' + Y(.9) + ' C' + X(.44) + ',' + Y(.92) + ' ' + X(.46) + ',' + Y(1) + ' ' + X(.58) + ',' + Y(.99) + ' C' + X(.8) + ',' + Y(.97) + ' ' + X(.92) + ',' + Y(.6) + ' ' + (x + w) + ',' + y + ' Z" fill="#D5DDEA" stroke="#5A6884" stroke-width="1.800" stroke-linejoin="round"/>';
    for (i = 0; i < 8; i++) s += '<path d="M' + X(.24 + .07 * i) + ',' + Y(.72 + .06 * Math.sin(i * 2.1)) + ' l6,-8 l6,8" fill="none" stroke="#A3AEC2" stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round"/>';
    [x + w * .05, x + w * .95 - aw].forEach(function (a) { var r = aw / 2, g = function (d) { return 'M' + (a - d) + ',' + y + ' V' + (y - ah + r) + ' a' + (r + d) + ',' + (r + d) + ' 0 0 1 ' + (aw + 2 * d) + ',0 V' + y + ' Z'; }; s += '<path d="' + g(6) + '" fill="#F4F7FC" stroke="#5A6884" stroke-width="1.800"/><path d="' + g(0) + '" fill="#33405E"/>'; });
    return s + '</g>'; };
  // a wheel that turns while the app waits
  t.ringG = function (id, x, y, r) { return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="none" stroke="#D5DEED" stroke-width="' + r * .26 + '"/><g transform="translate(' + x + ' ' + y + ')"><g id="' + id + '"><path d="M0,' + -r + ' a' + r + ',' + r + ' 0 0 1 ' + r + ',' + r + '" fill="none" stroke="#3F6FC0" stroke-width="' + r * .26 + '" stroke-linecap="round"/></g></g></g>'; };
  t.roadG = function (x, y, w) { return '<g class="own"><path d="M' + x + ',' + y + ' h' + w + '" stroke="#5A6884" stroke-width="2.600" stroke-linecap="round"/><path d="M' + (x + 6) + ',' + (y + 9) + ' h' + (w - 12) + '" stroke="#A3AEC2" stroke-width="2" stroke-dasharray="14 11"/></g>'; };
  // the key, 74 wide, with its value
  t.keyG = function (s, kind, w) { var c = { blue: ['#DCE7FA', '#3F6FC0', '#1D3566'], ok: ['#DDF0E5', '#2F7D55', '#1F5F40'], bad: ['#F8E4DC', '#B4553F', '#8E4636'] }[kind || 'blue']; w = w || 104; return '<g class="own"><rect x="' + -w / 2 + '" y="-17" width="' + w + '" height="34" rx="17" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2"/><circle cx="' + (-w / 2 + 17) + '" cy="0" r="5.500" fill="none" stroke="' + c[1] + '" stroke-width="2.600"/><path d="M' + (-w / 2 + 22.500) + ',0 h13 v5 M' + (-w / 2 + 30) + ',0 v4" fill="none" stroke="' + c[1] + '" stroke-width="2.600" stroke-linecap="round"/></g>' + text(-w / 2 + 42, 7.4, s, { s: 'font-size:21px;font-weight:700;fill:' + c[2] }); };
  t.key = function (x, y, s, o, kind, w) { w = w || 104; return p('<rect class="hl" x="' + (x - w / 2 - 6) + '" y="' + (y - 23) + '" width="' + (w + 12) + '" height="46" rx="22"/><g transform="translate(' + x + ' ' + y + ')">' + t.keyG(s, kind, w) + '</g>', o); };
  t.conf = { a: 'middle', s: 'font-size:21px;font-weight:650' };
})();

/* An object for the comparison, from the shapes of the store. */
(function () {
  var P = PRO, K = P.K, Q = P.Q, box = P.box, n = P.n, T = P.T;
  var BL = { t: '#C9D8EE', l: '#A9BEDD', r: '#86A0C8' }, BD = { t: '#B9CBE6', l: '#98B0D3', r: '#7892BB' };
  // a sofa with two seats, seen from its front; u is its length. back: 1 = only its back part (draw it after a thing that lies behind the sofa)
  K.Sofa = function (x, y) { return P.shadow(x, y, -42, 42, -18, 20) + box(x, y, -40, 40, 12, 20, 0, 42, BD, { R: 4 }) + box(x, y, -40, 40, -14, 12, 0, 17, BL, { R: 3 }) + box(x, y, -31, -1, -15, 12, 17, 23, BL, { R: 4 }) + box(x, y, 1, 31, -15, 12, 17, 23, BL, { R: 4 }) + box(x, y, -42, -32, -16, 20, 0, 31, BD, { R: 4 }) + box(x, y, 32, 42, -16, 20, 0, 31, BD, { R: 4 }); };
})();
