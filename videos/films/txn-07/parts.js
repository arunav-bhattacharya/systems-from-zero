/* The shared parts of the film "Two-phase commit": the two databases as boxes of glass with one solid block each (the change), the coordinator and its log, the lawyer and the two people, cards, consoles.
   Colours of a block: sky = sent, violet = prepared, mint = final, clay = refused, slate = removed. */
(function () {
  var k = KIT, W = k.work, v = k.studio, part = k.part, text = k.text, label = k.label, arrow = k.arrow, NAVY = k.NAVY, bold = 'font-weight:650', B = { s: bold }, L = k.when, KP = W.KP;
  var t = { B: B };
  // a sheet with two lines: a name and what it means. o2: the options of the second line
  t.duo = function (x, y, w, a, b, o, c, o2, f) {
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v74" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39, a, B), KP(o)) + part(text(x + 24, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  t.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="17" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  // a terminal with its lines: [text, options, bad]. rows: how many lines it has room for
  t.shell = function (x, y, w, rows, title, lines, o, H) { H = H || 36; return W.term(x, y, w, 62 + rows * H, title, o) + lines.map(function (l, i) { return W.cmd(x + 12, y + 70 + (l[3] === undefined ? i : l[3]) * H, w - 24, l[0], l[1], l[2]); }).join(''); };
  // an editor with its lines: [html, options, kind]
  t.file = function (x, y, w, name, lines, o, note) { return W.ide(x, y, w, 72 + lines.length * 36, name, o, note) + lines.map(function (l, i) { return W.src(x + 12, y + 76 + i * 36, w - 24, i + 1, l[0], Object.assign({ on: o.on, off: o.off, wait: o.wait }, l[1]), l[2]); }).join(''); };
  t.red = function (x) { return '<tspan fill="#F0808A">' + x + '</tspan>'; };
  t.lock = function (x, y, open, c) { return '<g transform="translate(' + x + ' ' + y + ')"><path d="M-7,-3 v-6 a7,7 0 0 1 14,0 v' + (open ? 1 : 6) + '" fill="none" stroke="' + (c || '#46536E') + '" stroke-width="3" stroke-linecap="round"/><rect x="-11" y="-3" width="22" height="17" rx="4" fill="' + (c || '#46536E') + '"/><circle cx="0" cy="5" r="2.4" fill="#fff"/></g>'; };

  /* ---- the two databases, the coordinator, its log. p = the prefix of the ids in this step.
     pair(p, o) gives { s, set(state), to(mv, side, from, to, at), drop(mv, side, at), P }.  side: 'w' (wallets) or 'c' (payouts). */
  var X = { w: 236, c: 1044 }, Y = 372, GW = 300, GH = 158, BW = 196, BH = 78, KINDS = ['sky', 'violet', 'mint', 'clay', 'slate'], NAME = { w: '−$30', c: '+$30' }, none = { x: 0, y: 0, o: 0 };
  t.X = X; t.Y = Y;
  t.pair = function (p, o) {
    o = o || {}; var s = '', sides = ['w', 'c'], P = {}, Q = {};
    sides.forEach(function (q) { P[q] = { x: X[q], y: Y, rx: -14, ry: 0 }; Q[q] = v.on(P[q], { x: 0, y: 14, z: -20 }); });
    // one camera for each box, over its middle: so its edges are level
    sides.forEach(function (q) { s += v.scene(v.glass(p + 'g' + q, GW, GH, '', { d: 74, r: 24, e: 7 }) + KINDS.map(function (c) { return v.solid(p + q + c, NAME[q], BW, BH, c, { d: 44, fs: 30 }); }).join(''), { on: 0 }, p + 'sc' + q, [2600, X[q] + 'px 30%']); });
    // the names stand below the boxes
    s += part(label(X.w, 492, 'wallets', null, { icon: 'data' }), { on: 0, now: o.nw || [] }) + part(label(X.c, 492, 'payouts', null, { icon: 'data' }), { on: 0, now: o.nc || [] });
    var id = function (q, c) { return p + q + c; }, place = function (q, c) { return c === 'slate' ? Object.assign({}, Q[q], { o: 0 }) : c === 'clay' ? t.OUT(q) : Q[q]; };
    var A = { P: P, Q: Q, id: id };
    A.set = function (st) { sides.forEach(function (q) { v.move(p + 'g' + q, false, [[0, P[q]]]); KINDS.forEach(function (c) { v.move(id(q, c), false, [[0, st[q] === c ? place(q, c) : none]]); }); }); };
    A.drop = function (mv, q, at, c) { if (mv) v.move(id(q, c || 'sky'), true, v.drop(Q[q], at, 620, 90)); };
    // the block changes its colour in its place, with a small hop
    A.to = function (mv, q, a, b, at) { if (!mv) return; at = Math.max(0, at); var up = Object.assign({}, Q[q], { y: Q[q].y - 8, z: 6 }), way = [[0, Q[q]], [at, Q[q], v.IO], [at + 240, up, v.IO], [at + 560, Q[q]]]; v.move(id(q, a), true, way); v.tint(id(q, a), id(q, b), way, at + 40, 220); };
    A.s = s; return A;
  };
  // the place of a block that a database refuses: below the box, straight
  t.OUT = function (q) { return { x: X[q], y: 614, z: 0, rx: -14, ry: 0, s: .78 }; };
  // the coordinator: a window with a server sign. The log: a sheet with one line
  t.coord = function (o, off) { return part('<rect class="hl" x="473" y="101" width="334" height="92" rx="20"/><rect class="sheet" x="480" y="108" width="320" height="78" rx="14"/>' + k.icon('serve', 518, 147, 1.5) + text(550, 142, 'Coordinator', B) + text(550, 170, 'Payment service', { c: 'k' }), KP(o)) + (off || ''); };
  t.log = function (o, line, f) { f = f || {}; return W.paper(480, 218, 320, 116, f.t || 'Log of the coordinator', NAVY, o) + (line ? part(k.hi(496, 302, 288) + k.mono(512, 310, 'txf-1 COMMIT'), Object.assign({ cls: 'code' }, line)) : ''); };
  // the ways between the coordinator and a database. out: a call; back: an answer
  t.out = function (q, o, c, f) { return q === 'w' ? W.ar('M472,136 C360,136 262,160 240,262', [237, 274], o, c, Object.assign({ a: 98 }, f)) : W.ar('M808,136 C920,136 1018,160 1040,262', [1043, 274], o, c, Object.assign({ a: 82 }, f)); };
  t.back = function (q, o, c) { return q === 'w' ? W.ar('M330,276 C342,214 392,170 460,164', [472, 163], o, c || k.GREEN, { a: -4 }) : W.ar('M950,276 C938,214 888,170 820,164', [808, 163], o, c || k.GREEN, { a: 184 }); };
  t.tagL = function (s, o) { return part(label(0, 200, s, null, { right: 246 }), o); }; t.tagR = function (s, o) { return part(label(0, 200, s, null, { left: 1034 }), o); };
  t.yes = function (q, o) { return part(label(q === 'w' ? 398 : 882, 238, 'Yes'), o); };
  // what everybody reads in a database now, below its name
  t.sees = function (q, s, o, f) { return part(text(X[q], 540, s, Object.assign({ a: 'middle' }, f)), KP(o)); };
  t.locked = function (q, o) { return part('<rect class="hl" x="' + (X[q] - 92) + '" y="556" width="184" height="42" rx="10"/>' + t.lock(X[q] - 66, 576) + text(X[q] - 44, 585, 'Row locked'), KP(o)); };
  t.free = function (q, o) { return part(t.lock(X[q] - 58, 576, 1, k.GREEN) + text(X[q] - 36, 585, 'Row free', W.G), KP(o)); };

  /* ---- the sale of a house: three people, a check, a key. No name, only a job */
  t.BUYER = { who: 'cu15' }; t.SELLER = { who: 'cu16' }; t.LAWYER = { who: 'bank', nr: 3 };
  t.man = function (who, x, y, z, o, f) { return part(k.halo(x, y, 31 * z, 14 * z) + k.draw('Figure', x, y, z, Object.assign({ pose: 'stand' }, who, f)), KP(o)); };
  // the two things in soft 3D, each about 60 wide around (0, 0); they move with k.fly
  t.check = function (id, o) { return part('<g id="' + id + '">' + k.draw('BankCheck', 0, 0, 2.1) + '</g>', KP(o)); };
  t.key = function (id, o) { return part('<g id="' + id + '"><g fill="none" stroke="#46536E" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="-15" cy="2" rx="12" ry="8.4" stroke-width="6.4"/><path d="M-3,2 H30 M20,2 V11 M28,2 V10" stroke-width="6"/></g><g fill="none" stroke="#A9BEDC" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="-15" cy="0" rx="12" ry="8.4" stroke-width="3.4"/><path d="M-3,0 H30 M20,0 V9 M28,0 V8" stroke-width="3"/></g></g>', KP(o)); };
  // the register of the lawyer: a small open book on the desk. signed: the line and the pen
  t.book = function (x, y, z, o, sign) {
    return part('<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-25,-3 L-1,9 L24,-3 L0,-15 Z" transform="translate(0 3)" fill="#2C4273"/><path d="M-25,-3 L-13,-9 L12,3 L-1,9 Z M-13,-9 L0,-15 L24,-3 L12,3 Z" fill="#fff" stroke="#8793AC" stroke-width="1" stroke-linejoin="round"/><path d="M-7,-9.500 L10,-1 M-2,-11.500 L15,-3" stroke="#B9C4D8" stroke-width="1.2"/></g>', KP(o)) + part('<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-18,-3.500 L-4,3.500" stroke="#2C4273" stroke-width="2.2" stroke-linecap="round"/><path d="M-4,3 L6,-16" stroke="#C07F6E" stroke-width="3" stroke-linecap="round"/></g>', KP(sign));
  };
  k.tp = t;
})();
