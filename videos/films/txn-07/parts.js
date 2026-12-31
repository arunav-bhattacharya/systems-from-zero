/* The shared parts of the film "Two-phase commit".
   t.sql, t.q, t.qt     a console of PostgreSQL (psql) with its real prompt: the window, one line, a line that is typed
   t.w                  the big picture: the payment service in the middle with its own log, and two database servers (wallets, payouts), each with a row in its memory and a log on its disk.
                        w.cam(p, drawing) puts it under a camera (engine/js/camera.js), the views are w, c (a database near) and co (the coordinator and its log near)
   t.BUYER ...          the sale of a house: three people, a check, a key, a register
   Colours in the big picture: violet = prepared, green = final, clay = wrong, blue = the thing that the voice names. */
(function () {
  var k = KIT, W = k.work, part = k.part, text = k.text, label = k.label, NAVY = k.NAVY, bold = 'font-weight:650', B = { s: bold }, L = k.when, KP = W.KP;
  var t = { B: B }, VIO = '#6F57A6', OKC = '#2F7D55', CLAY = '#A8452F', T20 = 'font-size:20px;font-weight:600';
  k.known.add('committed', 'Committed change', '#3F8F5F', '<rect x="-7.4" y="-7.4" width="14.800" height="14.800" rx="3.600" fill="#fff"/><path d="M-3.900,.300 l2.700,2.800 l5.200,-5.800" fill="none" stroke="@" stroke-width="2.300" stroke-linecap="round" stroke-linejoin="round"/>');
  k.known.add('crash', 'Crash', '#B4553F', '<path d="M2.200,-8.600 L-5.400,1.300 H-.600 L-2.200,8.600 L5.400,-1.300 H.600 Z" fill="#fff" stroke="#fff" stroke-width="1" stroke-linejoin="round"/>');
  // a sheet with two lines: a name and what it means. o2: the options of the second line
  t.duo = function (x, y, w, a, b, o, c, o2, f) {
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q + ', it needs ' + Math.ceil(k.tw(q) + 48)); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v74" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39, a, B), KP(o)) + part(text(x + 24, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  t.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="17" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  // an editor with its lines: [html, options, kind]
  t.file = function (x, y, w, name, lines, o, note) { return W.ide(x, y, w, 72 + lines.length * 36, name, o, note) + lines.map(function (l, i) { return W.src(x + 12, y + 76 + i * 36, w - 24, i + 1, l[0], Object.assign({ on: o.on, off: o.off, wait: o.wait }, l[1]), l[2]); }).join(''); };
  t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; };
  // go for sentences 0 to n with one function
  t.go = function (n, f) { var g = {}, i; for (i = 0; i <= n; i++) (function (i) { g[i] = function (mv) { f(i, mv); }; })(i); return g; };
  t.lock = function (x, y, open, c, z) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + (z || 1) + ')"><path d="M-7,-3 v-6 a7,7 0 0 1 14,0 v' + (open ? 1 : 6) + '" fill="none" stroke="' + (c || '#46536E') + '" stroke-width="3" stroke-linecap="round"/><rect x="-11" y="-3" width="22" height="17" rx="4" fill="' + (c || '#46536E') + '"/><circle cx="0" cy="5" r="2.4" fill="#fff"/></g>'; };

  /* ---- the consoles. psql has no colours of its own, so only the prompt has one. The star in it is real: a transaction is open */
  var RE = /^(\w+)([=-])([*!]?)#( .*)?$/, PR = function (m) { return '<tspan fill="#3CCFE0">' + m[1] + m[2] + '</tspan>' + (m[3] ? '<tspan fill="#E9CF5E" font-weight="700">' + m[3] + '</tspan>' : '') + '<tspan fill="#3CCFE0">#</tspan>'; };
  t.sql = function (x, y, w, h, title, o) { return W.term(x, y, w, h, title, o).replace('>zsh</text>', '>psql</text>'); };
  t.q = function (x, y, w, s, o, bad) { var m = RE.exec(s); return W.cmd(x + 12, y, w - 24, m ? PR(m) + (m[4] || '') : bad ? t.red(s) : s, o, bad); };
  t.qt = function (id, x, y, w, s, o, at, ms) { var m = RE.exec(s), sp = m[0].slice(0, m[0].length - m[4].length + 1).replace(/./g, ' ') + m[4].slice(1); k.LINES[sp] = m[4].slice(1); return W.typ(id, x + 12, y, w - 24, sp, o, at, ms) + W.cmd(x + 12, y, w - 24, PR(m), Object.assign({}, o, { now: [] })); };      // the prompt lies over the bar of the typed line
  // a console with its lines: [text, options, bad, line]. H: the height of a line
  t.con = function (x, y, w, rows, title, lines, o, H) { H = H || 30; return t.sql(x, y, w, 60 + rows * H, title, o) + lines.map(function (l, i) { return t.q(x, y + 68 + (l[3] === undefined ? i : l[3]) * H, w, l[0], l[1], l[2]); }).join(''); };
  // the same for the terminal of the laptop (zsh)
  t.shell = function (x, y, w, rows, title, lines, o, H) { H = H || 30; return W.term(x, y, w, 60 + rows * H, title, o) + lines.map(function (l, i) { return W.cmd(x + 12, y + 68 + (l[3] === undefined ? i : l[3]) * H, w - 24, l[2] ? t.red(l[0]) : l[0], l[1], l[2]); }).join(''); };

  /* ---- the big picture */
  var X = { w: 84, c: 824 }, NAME = { w: 'wallets', c: 'payouts' }, ROW = { w: 'w-17', c: 'm-cafe' }, Y = 268, DW = 372, DH = 368, w = t.w = { X: X, Y: Y, W: DW, H: DH };
  var CX = 474, CW = 332, mir = function (q, x) { return q === 'w' ? x : 1280 - x; };
  Object.assign(k.VIEW, { w: [[84, 268, 372, 368], [90, 100, 1100, 544]], c: [[824, 268, 372, 368], [90, 100, 1100, 544]], co: [[474, 104, 332, 234], [330, 112, 620, 440]] });
  w.cam = function (p, s) { return '<defs><clipPath id="' + p + 'clip"><rect x="72" y="94" width="1136" height="554"/></clipPath></defs><g clip-path="url(#' + p + 'clip)"><g id="' + p + 'cam">' + s + '</g></g>'; };
  // a database server: its front, the row in its memory, the log on its disk. o.state 'dead' = it stopped
  w.server = function (q, o, state) {
    var x = X[q], dead = state === 'dead', G = { s: T20 + ';fill:#5A6785' };
    return part('<g transform="translate(' + x + ' ' + Y + ')">' + k.rack(DW, DH, state, '\u00a0\u00a0\u00a0\u00a0\u00a0\u00a0\u00a0' + NAME[q]) + '</g>' + k.known('database', x + 42, Y + 24, 28, { state: state }) + k.known('memory', x + 42, Y + 71, 26, { state: dead ? 'off' : '' }) + text(x + 62, Y + 78, 'Memory', G)
      + '<path class="own" d="M' + (x + 26) + ',' + (Y + 156) + ' h' + (DW - 52) + '" stroke="#D5DDEA" stroke-width="1.6"/>' + k.known('disk', x + 42, Y + 178, 26) + text(x + 62, Y + 185, 'Disk', G)
      + '<rect class="own" x="' + (x + 28) + '" y="' + (Y + 94) + '" width="' + (DW - 56) + '" height="50" rx="9" fill="#fff" stroke="#C3CEE0" stroke-width="1.5"' + (dead ? ' stroke-dasharray="7 6"' : '') + '/>' + (dead ? '' : k.known('row', x + 52, Y + 119, 30) + text(x + 76, Y + 127, ROW[q], { s: 'font-size:22px;font-weight:600' }))
      + '<rect class="own" x="' + (x + 28) + '" y="' + (Y + 202) + '" width="' + (DW - 56) + '" height="146" rx="9" fill="#fff" stroke="#C3CEE0" stroke-width="1.5"/><path class="own" d="M' + (x + 28.8) + ',' + (Y + 238) + ' v-27 a8,8 0 0 1 8,-8 h' + (DW - 73.6) + ' a8,8 0 0 1 8,8 v27 Z" fill="#EEF1FA"/>' + k.known('wal', x + 49, Y + 221, 26) + text(x + 70, Y + 228, 'Log', { s: T20 }), KP(Object.assign({ on: 0 }, o)));
  };
  // the amount that everybody reads in this row
  w.amount = function (q, s, o, c) { return part('<rect class="hl" x="' + (X[q] + 24) + '" y="' + (Y + 90) + '" width="' + (DW - 48) + '" height="58" rx="12" style="fill-opacity:.55"/>' + text(X[q] + DW - 76, Y + 128, s, { a: 'end', s: 'font-size:25px;font-weight:650' + (c ? ';fill:' + c : '') }), KP(o)); };
  w.locked = function (q, o) { return part('<circle class="own" cx="' + (X[q] + DW - 50) + '" cy="' + (Y + 119) + '" r="18" fill="#EDE7F6"/>' + t.lock(X[q] + DW - 50, Y + 117, 0, VIO, 1.05), KP(o)); };
  w.free = function (q, o) { return part(t.lock(X[q] + DW - 50, Y + 117, 1, OKC, 1.05), KP(o)); };
  // one line of the log on the disk. kind: 'p' prepared, 'c' commit, 'x' wrong
  w.line = function (q, i, s, o, kind) { var x = X[q] + 28, y = Y + 260 + i * 32; return part('<rect class="hl" x="' + (x + 6) + '" y="' + (y - 16) + '" width="' + (DW - 68) + '" height="32" rx="6"/>' + k.mono(x + 18, y + 7, kind ? '<tspan fill="' + { p: VIO, c: OKC, x: CLAY }[kind] + '" font-weight="700">' + s + '</tspan>' : s), KP(Object.assign({}, o, { cls: 'code keep' }))); };
  // the state of the change, at the right of "Memory"
  w.pill = function (q, kind, o, s) { var K = { open: ['transaction', '#EAEEF6', '#4A5670', 'Open'], prepared: ['prepared', '#EAE3F6', VIO, 'Prepared'], final: ['committed', '#DDF0E5', OKC, 'Final'], no: ['conflict', '#F6E2DC', CLAY, 'No'], back: ['rollback', '#EAEEF6', '#4A5670', 'Rolled back'] }[kind], f = s || K[3], tw = k.tw2(f, 20, 600), x1 = X[q] + DW - 28;
    return part('<rect class="own" x="' + (x1 - tw - 50) + '" y="' + (Y + 55) + '" width="' + (tw + 50) + '" height="32" rx="16" fill="' + K[1] + '"/>' + k.known(K[0], x1 - tw - 32, Y + 71, 24) + text(x1 - 13, Y + 78, f, { a: 'end', s: T20 + ';fill:' + K[2] }), KP(o)); };
  // the program in the middle, and its own log
  w.co = function (o, name, what, state) { var dead = state === 'dead'; return part('<rect class="hl" x="' + (CX - 7) + '" y="97" width="' + (CW + 14) + '" height="98" rx="20"/><rect ' + (dead ? 'class="own" fill="#F3EDEC" stroke="#C79C8C" stroke-width="1.8" stroke-dasharray="8 6"' : 'class="sheet"') + ' x="' + CX + '" y="104" width="' + CW + '" height="84" rx="14"/>' + k.known(name === 'Coordinator' ? 'coordinator' : 'process', CX + 44, 146, 54, { state: state }) + text(CX + 84, 140, name, dead ? { s: bold + ';fill:#8E4636' } : B) + text(CX + 84, 170, what, dead ? { s: 'fill:#8E4636' } : { c: 'k' }), KP(o)); };
  w.clog = function (o) { return part('<rect class="hl" x="' + (CX - 7) + '" y="197" width="' + (CW + 14) + '" height="124" rx="17"/><rect class="sheet" x="' + CX + '" y="204" width="' + CW + '" height="110" rx="12"/><path class="own" d="M' + (CX + .8) + ',248 v-32 a11,11 0 0 1 11,-11 h' + (CW - 23.6) + ' a11,11 0 0 1 11,11 v32 Z" fill="#E6ECF8"/>' + k.known('log', CX + 28, 227, 30) + text(CX + 54, 235, 'Log of the coordinator', { s: 'font-size:22px;font-weight:600' }), KP(o)); };
  w.cline = function (s, o, f) { return part('<rect class="hl" x="' + (CX + 10) + '" y="262" width="' + (CW - 20) + '" height="40" rx="7"/>' + (f ? text(CX + 24, 290, s, f) : k.mono(CX + 24, 289, s)), KP(Object.assign({}, o, f ? {} : { cls: 'code keep' }))); };
  // the ways. out: the coordinator speaks, back: a database answers
  w.OUT = { w: 'M466,136 C340,136 252,176 245,250', c: 'M814,136 C940,136 1028,176 1035,250' }; w.BACK = { w: 'M336,262 C344,214 392,172 454,167', c: 'M944,262 C936,214 888,172 826,167' };
  w.out = function (q, o, c, f) { return W.ar(w.OUT[q], [mir(q, 244), 262], o, c, Object.assign({ a: q === 'w' ? 95 : 85 }, f)); };
  w.back = function (q, o, c) { return W.ar(w.BACK[q], [mir(q, 466), 166], o, c || k.GREEN, { a: q === 'w' ? -4 : 184 }); };
  w.says = function (q, s, o) { return part(label(0, 176, s, null, q === 'w' ? { right: 246 } : { left: 1034 }), o); };
  w.answer = function (q, s, o) { return part(label(mir(q, 428), 232, s), o); };
  // everything that is not this database gets pale while the camera is near
  w.box = function (p, name, s) { return '<g id="' + p + name + '">' + s + '</g>'; };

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
