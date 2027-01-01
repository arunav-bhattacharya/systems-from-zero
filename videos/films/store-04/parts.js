/* The shared parts of the film "One payment in ten million rows".
   t.ter                a terminal with lines: [text, options, bad, line, typed id, start]
   t.page, t.sg         a page: one card with its number at the top, and one line in it (a sign, or a number with its address)
   t.tree               the tree of the steps 11, 12, 13, 15 and 24: the root, three pages of signs, the leaves on one line, the table apart
   t.hotel, t.room, t.door, t.board, t.guest      the hotel of the steps 4, 5 and 11, seen straight from the front
   Colours: clay = pages that are read and thrown away (the scan), green = the way to the row and the row, blue = the page or the sign that the voice explains, grey = out. */
(function () {
  var k = KIT, W = k.work, part = k.part, text = k.text, NAVY = k.NAVY, B = { s: 'font-weight:650' }, KP = W.KP;
  var t = { B: B, G: { s: 'font-weight:650;fill:#1F5F40' }, R: { s: 'font-weight:650;fill:#8E4636' }, RED: '#C07F6E' };
  var C = t.C = { '': ['#fff', '#B9C6DC', '#22304F'], ok: ['#DDF0E5', '#79AF8E', '#1F5F40'], bad: ['#F8E4DC', '#CF8F7C', '#8E4636'], blue: ['#DCE7FA', '#8FA9D6', '#22304F'], off: ['#F6F8FC', '#B4C0D6', '#7C89A3'], q: ['#E6EAF1', '#A3AEC2', '#4A5670'] };
  t.L = function (b, w, d) { return k.when(b, w, 0) + (d || 0); };
  t.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="17" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  // h: 94, or 78 beside the table of the tree
  t.duo = function (x, y, w, a, b, o, c, o2, f, h) { h = h || 94; var u = (h - 94) / 2;
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q + ', it needs ' + Math.ceil(k.tw(q) + 48)); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v' + (h - 20) + '" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39 + u * 1.25, a, B), KP(o)) + part(text(x + 24, y + 73 + u * 1.1, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  t.tx = function (x, y, s, o, f) { return part(text(x, y, s, f), KP(o)); };
  t.ter = function (x, y, w, rows, title, lines, o, H) { H = H || 29; return W.term(x, y, w, 62 + rows * H, title, o).replace(/<text class="onb k"[^>]*>zsh<\/text>/, '') + lines.map(function (l, i) { var v = y + 66 + (l[3] === undefined || l[3] === null ? i : l[3]) * H; return l[4] ? W.typ(l[4], x + 12, v, w - 24, l[0], l[1], l[5], l[6] || 44) : W.cmd(x + 12, v, w - 24, l[0], l[1], l[2]); }).join(''); };
  t.green = function (x) { return '<tspan fill="#9FE0B4">' + x + '</tspan>'; }; t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; };
  t.sql = function (q) { return q.replace(/\b(CREATE INDEX|ON|EXPLAIN|ANALYZE|COSTS OFF|SELECT|FROM|WHERE)\b/g, function (w) { return t.green(w); }); };
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r === undefined ? 9 : r) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; if (s && !f && k.tw2(s, 24, 650) + 20 > w) throw new Error('cell too narrow: ' + s + ', it needs ' + Math.ceil(k.tw2(s, 24, 650) * 1.06 + 24)); return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + (s ? text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: 'font-weight:650;fill:' + c[2] }, f)) : ''), KP(o)); };
  t.arrow = function (d, x, y, to, o, c) { var v = { r: [-1, 0], l: [1, 0], d: [0, -1], u: [0, 1] }[to], s = 11, a = v[0] * s, b = v[1] * s; c = c || '#5F7FB8'; return part('<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + (x + a - b * .7) + ',' + (y + b - a * .7) + ' L' + x + ',' + y + ' L' + (x + a + b * .7) + ',' + (y + b + a * .7) + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>', Object.assign({ cls: 'keep' }, o)); };
  t.line = function (d, o, c, w, dash) { return part('<path d="' + d + '" fill="none" stroke="' + (c || '#9AA7BF') + '" stroke-width="' + (w || 2.4) + '" stroke-linecap="round" stroke-linejoin="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  t.sheet = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>', KP(o)); };
  t.ring = function (x, y, w, h, o, c) { return part('<rect x="' + (x - 3) + '" y="' + (y - 3) + '" width="' + (w + 6) + '" height="' + (h + 6) + '" rx="12" fill="none" stroke="' + (c || '#3F8F5F') + '" stroke-width="4"/>', KP(o)); };

  // ---- a page: one card, its number at the top. no: the name ('page 290'), r: a small text at the right end ('8 KB'); kind: the colour of its head
  var HEAD = { '': '#E4EAF4', ok: '#CFE8DF', bad: '#F4D9CF', blue: '#C6D9F7', off: '#EEF1F6' };
  t.page = function (x, y, w, h, no, o, kind, r) {
    var c = C[kind || ''];
    return part(t.hl(x, y, w, h) + '<rect class="own" x="' + (x + 1) + '" y="' + (y + 4) + '" width="' + (w - 2) + '" height="' + h + '" rx="10" fill="#24345A" fill-opacity=".09"/><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10" fill="#fff" stroke="' + c[1] + '" stroke-width="1.7"/><path class="own" d="M' + (x + 1) + ',' + (y + 32) + ' V' + (y + 10) + ' a9,9 0 0 1 9,-9 H' + (x + w - 10) + ' a9,9 0 0 1 9,9 V' + (y + 32) + ' Z" fill="' + HEAD[kind || ''] + '"/>' + (no ? text(x + 14, y + 24, no, { s: 'font-size:21px;font-weight:650;fill:' + c[2] }) : '') + (r ? text(x + w - 14, y + 24, r, { a: 'end', s: 'font-size:20px;fill:#4A5670' }) : ''), KP(o));
  };
  // a line in a page: i = its place, a at the left, b at the right end. a or b as a number = a grey bar so wide (a text that nobody needs to read)
  t.sg = function (x, y, w, i, a, b, o, kind, z) {
    var c = C[kind || ''], Y = y + 37 + i * 32, F = 'font-size:' + (z || 21) + 'px;font-weight:' + (kind ? 650 : 500) + ';fill:' + c[2], bar = function (X, n) { return '<rect class="own" x="' + X + '" y="' + (Y + 12) + '" width="' + n + '" height="7" rx="3.500" fill="#D3DBE8"/>'; }, n = (typeof a === 'string' ? k.tw2(a, z || 21, 650) : 0) + (typeof b === 'string' ? k.tw2(b, z || 21, 650) + 12 : 0);
    if (n + 22 > w) throw new Error('line of a page too wide: ' + a + ' ' + (b || '') + ', it needs ' + Math.ceil(n + 24));
    return part('<rect class="hl" x="' + (x + 4) + '" y="' + Y + '" width="' + (w - 8) + '" height="30" rx="8"/>' + (kind ? '<rect class="own" x="' + (x + 5) + '" y="' + (Y + 1) + '" width="' + (w - 10) + '" height="28" rx="7" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.5"/>' : '') + (typeof a === 'number' ? bar(x + 14, a) : a ? text(x + 13, Y + 22.4, a, { s: F }) : '') + (typeof b === 'number' ? bar(x + w - 14 - b, b) : b ? text(x + w - 12, Y + 22.4, b, { a: 'end', s: F }) : ''), KP(o));
  };
  // small pages in a row, with no words: n pages, each w wide, g = the distance from one to the next
  t.tiles = function (x, y, n, g, w, h, o, kind) { var c = C[kind || ''], s = ''; for (var i = 0; i < n; i++) s += t.tile(x + i * g, y, w, h, kind); return part(s, KP(Object.assign({ now: [] }, o))); };
  t.tile = function (x, y, w, h, kind) { var c = C[kind || ''], q = Math.min(9, h * .22); return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + Math.min(4, w / 4) + '" fill="' + (kind ? c[0] : '#fff') + '" stroke="' + c[1] + '" stroke-width="1.4"/>' + (w > 14 ? '<path class="own" d="M' + (x + 4) + ',' + (y + q) + ' h' + (w - 8) + '" stroke="' + c[1] + '" stroke-width="3.4" stroke-linecap="round"/>' : ''); };

  // ---- the tree. All steps use these places
  var T = t.T = { r: [490, 98, 300, 102], m: [[80, 236, 300, 102], [490, 236, 300, 102], [900, 236, 300, 102]], l: [[228, 374, 256, 134], [512, 374, 256, 134], [796, 374, 256, 134]], s: [[80, 374, 58, 134], [148, 374, 58, 134], [1074, 374, 58, 134], [1142, 374, 58, 134]], t: [80, 566, 540, 78] };
  var mid = function (q) { return q[0] + q[2] / 2; }, down = function (a, b) { var x1 = mid(a), y1 = a[1] + a[3], x2 = mid(b), y2 = b[1]; return 'M' + x1 + ',' + (y1 + 2) + ' C' + x1 + ',' + (y1 + 22) + ' ' + x2 + ',' + (y2 - 22) + ' ' + x2 + ',' + (y2 - 3); };
  t.way = function (a, b, o) { return t.line(down(a, b), o, '#3F8F5F', 5.5); };
  // f: the options of the parts. r root, m pages of signs, l leaves, n numbers in the leaves, a addresses, k links, t table; each one is {on, wait, now}. A part that is left out is not there. nr: the numbers of the pages
  t.tree = function (f) {
    var s = '', nr = f.nr !== 0, q = function (o) { return Object.assign({}, o, { now: [] }); };
    if (f.m) s += t.line(T.m.map(function (b) { return down(T.r, b); }).join(' '), q(f.m));
    if (f.l) s += t.line([0, 1].map(function (i) { return down(T.m[0], T.s[i]) + ' ' + down(T.m[2], T.s[i + 2]); }).join(' ') + ' ' + T.l.map(function (b) { return down(T.m[1], b); }).join(' '), q(f.l));
    var P = function (b, name, o, kind, r) { return t.page(b[0], b[1], b[2], b[3], name, o, kind, r); }, N = function (b, i, x, y, o) { return t.sg(b[0], b[1], b[2], i, x, y, q(o)); };
    s += P(T.r, nr ? 'page 290' : '', f.r, '', '8 KB') + (f.rs === 0 ? '' : N(T.r, 0, 'from 4157761: page 11405', 0, f.r) + N(T.r, 1, 'from 4261705: page 11690', 0, f.r));
    if (f.m) s += T.m.map(function (b, i) { var o = i === 1 ? f.m : q(f.m); return P(b, nr ? ['page 3', 'page 11405', 'page 11690'][i] : '', o, '', '8 KB') + (i === 1 ? N(b, 0, f.ms ? f.ms[0] : 'from 4242307: page 11634', 0, f.m) + N(b, 1, f.ms ? f.ms[1] : 'from 4242673: page 11635', 0, f.m) : N(b, 0, 210, 0, f.m) + N(b, 1, 180, 0, f.m)); }).join('');
    if (f.l) s += T.s.map(function (b) { return P(b, '', q(f.l)) + [0, 1, 2].map(function (i) { return N(b, i, 30, 0, f.l); }).join(''); }).join('') + T.l.map(function (b, i) { return P(b, nr ? 'page ' + (11633 + i) : '', f.l, '', ''); }).join('');
    if (f.a) s += T.l.map(function (b, i) { return [0, 1, 2].map(function (j) { return t.sg(b[0], b[1], b[2], j, 0, i === 1 ? ['(65143, 33)', '(178599, 12)', '(110236, 36)'][j] : 100, i === 1 && j === 1 ? f.a : q(f.a)); }).join(''); }).join('');
    if (f.n) s += T.l.map(function (b, i) { return [['4242304', '4242305', '4242306'], ['4242423', '4242424', '4242425'], ['4242673', '4242674', '4242675']][i].map(function (n, j) { return N(b, j, n, 0, f.n); }).join(''); }).join('');
    if (f.k) s += t.links(f.k);
    if (f.t) s += t.table(f.t);
    return s;
  };
  // the link from each leaf to the next one
  t.links = function (o, c) { var X = [T.s[0], T.s[1], T.l[0], T.l[1], T.l[2], T.s[2], T.s[3]], d = ''; for (var i = 0; i < 6; i++) { var a = X[i][0] + X[i][2], b = X[i + 1][0], y = 490; if (b - a > 14) d += '<path d="M' + (a + 3) + ',' + y + ' H' + (b - 4) + ' m-7,-6 l7,6 l-7,6" fill="none" stroke="' + (c || '#5F7FB8') + '" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'; } return part(d, Object.assign({ cls: 'keep' }, o)); };
  t.TX = function (i) { return 230 + i * 46; };
  t.table = function (o) { var b = T.t; return part(t.hl(b[0], b[1], b[2], b[3]) + '<rect class="sheet" x="' + b[0] + '" y="' + b[1] + '" width="' + b[2] + '" height="' + b[3] + '" rx="12"/>' + text(b[0] + 24, b[1] + 34, 'The table', B), KP(o)) + t.tiles(t.TX(0), b[1] + 14, 8, 46, 36, 50, o); };

  // ---- the hotel, straight from the front. Each thing has light at its upper edge, a darker lower edge and one soft shadow
  var R = function (x, y, w, h, r, c, st) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + r + '" fill="' + c + '"' + (st ? ' stroke="' + st + '" stroke-width="1.3"' : '') + '/>'; }, own = function (s) { return '<g class="own">' + s + '</g>'; };
  t.DEF = '<defs><linearGradient id="hWall" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7F4EE"/><stop offset="1" stop-color="#EAE3D7"/></linearGradient><linearGradient id="hIn" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#E3EAF5"/><stop offset="1" stop-color="#F3F6FB"/></linearGradient><linearGradient id="hFloor" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#B9A183"/><stop offset="1" stop-color="#D4C0A4"/></linearGradient><linearGradient id="hWood" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#B08A67"/><stop offset=".5" stop-color="#A37D5B"/><stop offset="1" stop-color="#8F6B4B"/></linearGradient><linearGradient id="hGlass" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#AFC3DF"/><stop offset="1" stop-color="#D2DFF0"/></linearGradient><linearGradient id="hBoard" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3B5487"/><stop offset="1" stop-color="#2C4273"/></linearGradient></defs>';
  // the house: six floors of rooms, the number of each floor, the entrance. x, y = its upper left corner, 250 wide, 480 high
  t.FY = function (y, n) { return y + 44 + (6 - n) * 54; };
  t.hotel = function (x, y, o, digits) {
    var w = 250, s = '<ellipse cx="' + (x + w / 2) + '" cy="' + (y + 480) + '" rx="' + (w / 2 + 16) + '" ry="9" fill="#24345A" fill-opacity=".13"/>' + R(x + 62, y, 126, 34, 7, 'url(#hBoard)') + '<text x="' + (x + 125) + '" y="' + (y + 25) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff;letter-spacing:2px">HOTEL</text>' + R(x + 2, y + 42, w - 4, 434, 3, 'url(#hWall)', '#C9BFAE') + R(x - 6, y + 34, w + 12, 11, 4, '#DCD3C4', '#BFB39F');
    for (var n = 1; n < 7; n++) { var Y = t.FY(y, n); s += digits === 0 ? '' : '<text x="' + (x + 24) + '" y="' + (Y + 36) + '" text-anchor="middle" style="font-size:22px;font-weight:650;fill:#4A5670">' + n + '</text>'; for (var i = 0; i < 5; i++) s += R(x + 46 + i * 39, Y + 12, 28, 32, 3, 'url(#hGlass)', '#A8B4C8') + '<path d="M' + (x + 60 + i * 39) + ',' + (Y + 12) + ' v32" stroke="#F7F5F1" stroke-width="1.6"/>'; s += R(x + 2, Y + 50, w - 4, 4, 0, '#D8CFC0'); }
    var g = y + 368; s += R(x + 18, g + 24, 62, 70, 3, 'url(#hGlass)', '#A8B4C8') + R(x + 170, g + 24, 62, 70, 3, 'url(#hGlass)', '#A8B4C8') + R(x + 96, g + 20, 58, 88, 3, 'url(#hWood)', '#7A5B42') + '<path d="M' + (x + 125) + ',' + (g + 20) + ' v88" stroke="#EFE9DE" stroke-width="2"/>' + R(x + 84, g + 8, 82, 14, 4, '#6E86AB', '#5B7195') + R(x - 8, y + 474, w + 16, 8, 3, '#C9C4BB');
    return part(own(s), KP(Object.assign({ now: [] }, o)));
  };
  t.digits = function (x, y, o) { var s = ''; for (var n = 1; n < 7; n++) s += text(x + 24, t.FY(y, n) + 36, '' + n, { a: 'middle', s: 'font-size:22px;font-weight:650;fill:#4A5670' }); return part(s, KP(Object.assign({ now: [] }, o))); };
  // a colour on one floor: 'ok' the right one, 'bad' walked past, 'off' out
  t.floor = function (x, y, n, o, kind) { var Y = t.FY(y, n), c = { ok: '#3F8F5F', bad: '#B4553F', off: '#fff' }[kind]; return part(own('<rect x="' + (x + 5) + '" y="' + (Y + 5) + '" width="240" height="44" rx="6" fill="' + c + '" fill-opacity="' + (kind === 'off' ? .68 : .2) + '"' + (kind === 'off' ? '' : ' stroke="' + c + '" stroke-width="3"') + '/>'), KP(Object.assign({ now: [] }, o))); };
  // a room from the front: its wall, its floor, its base
  t.room = function (x, y, w, h, o, name, f) { f = f || 40; return part(t.hl(x, y, w, h) + own('<ellipse cx="' + (x + w / 2) + '" cy="' + (y + h + 4) + '" rx="' + (w / 2) + '" ry="7" fill="#24345A" fill-opacity=".1"/>' + R(x, y, w, h, 10, 'url(#hIn)', '#AEBBD0') + '<path d="M' + (x + 1) + ',' + (y + h - f) + ' H' + (x + w - 1) + ' V' + (y + h - 10) + ' a9,9 0 0 1 -9,9 H' + (x + 10) + ' a9,9 0 0 1 -9,-9 Z" fill="url(#hFloor)"/>' + R(x + 1, y + h - f - 5, w - 2, 5, 0, '#FFFFFF')) + (name ? text(x + 18, y + 31, name, { s: 'font-weight:650' }) : ''), KP(o)); };
  // a door: x = its middle, y = the floor; the plate with the number is a part of its own
  t.door = function (x, y) { return own(R(x - 37, y - 122, 74, 122, 3, '#FFFFFF', '#B9C4D6') + R(x - 30, y - 115, 60, 115, 2, 'url(#hWood)', '#7A5B42') + [[-22, -106], [-22, -58]].map(function (q) { return R(x + q[0], y + q[1], 44, q[1] < -100 ? 40 : 46, 3, 'none', '#C9A887'); }).join('') + '<circle cx="' + (x + 23) + '" cy="' + (y - 62) + '" r="3.4" fill="#F1D9A8"/>'); };
  t.doors = function (X, y, o) { return part(X.map(function (x) { return t.door(x, y); }).join(''), KP(Object.assign({ now: [] }, o))); };
  t.plate = function (x, y, s, o, kind) { return t.cell(x - 35, y, 70, 30, s, o, kind, { s: 'font-size:21px;font-weight:650;fill:' + C[kind || ''][2] }); };
  // a sign that hangs from the ceiling: two lines
  t.board = function (x, y, w, a, b, o) { [a, b].forEach(function (q) { if (k.tw2(q, 21, 650) + 20 > w) throw new Error('board too narrow: ' + q + ' ' + k.tw2(q, 21, 650)); }); return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y + 10) + '" width="' + (w + 12) + '" height="84" rx="12"/>' + own('<path d="M' + (x + 24) + ',' + y + ' v18 M' + (x + w - 24) + ',' + y + ' v18" stroke="#8A97B0" stroke-width="3"/>' + R(x, y + 16, w, 72, 8, 'url(#hBoard)') + [a, b].map(function (q, i) { return '<text x="' + (x + w / 2) + '" y="' + (y + 45 + i * 30) + '" text-anchor="middle" style="font-size:21px;font-weight:650;fill:#fff">' + q + '</text>'; }).join('')), KP(o)); };
  // the guest with a suitcase, and the number of the key over the head
  t.guest = function (x, y, z, o, id, key) { return part('<g' + (id ? ' id="' + id + '"' : '') + '>' + k.halo(x, y, 30 * z, 9 * z) + own('<ellipse cx="' + (x + 8) + '" cy="' + y + '" rx="' + 30 * z + '" ry="' + 5 * z + '" fill="#24345A" fill-opacity=".14"/><path d="M' + (x + 24 * z) + ',' + (y - 24 * z) + ' v' + -9 * z + ' h' + 9 * z + ' v' + 9 * z + '" fill="none" stroke="#5B6781" stroke-width="2.6"/>' + R(x + 17 * z, y - 25 * z, 23 * z, 25 * z, 4, '#B5806A', '#8C5D49') + '<path d="M' + (x + 23 * z) + ',' + (y - 21 * z) + ' v' + 17 * z + ' M' + (x + 34 * z) + ',' + (y - 21 * z) + ' v' + 17 * z + '" stroke="#D3A48F" stroke-width="2"/>') + k.draw('Figure', x, y, z, { pose: 'stand', top: '#5E9698', topD: '#47787B', hair: '#6B4A35', pants: '#4A5568', pantsD: '#3A4456' }) + (key === 0 ? '' : '<rect class="own" x="' + (x + 20) + '" y="' + (y - 88 * z) + '" width="68" height="32" rx="8" fill="#DCE7FA" stroke="#8FA9D6" stroke-width="1.7"/>' + text(x + 54, y - 88 * z + 23.4, '4242', { a: 'middle', s: 'font-size:22px;font-weight:650' })) + '</g>', KP(o)); };
  // a number in its place in a small page: the steps 16 to 18. id: it can move
  t.key = function (x, y, w, h, n, o, kind, id) { var c = C[kind || '']; return part((id ? '<g id="' + id + '">' : '') + t.hl(x, y, w, h) + t.box(x, y, w, h, kind, 7) + text(x + w / 2, y + h / 2 + (h > 50 ? 8.8 : 7.2), n, { a: 'middle', s: 'font-size:' + (h > 50 ? 25 : 20.5) + 'px;font-weight:650;fill:' + c[2] }) + (id ? '</g>' : ''), KP(o)); };
  // one thing moves one time: keys as in k.fly; still = where it stands when nothing moves
  t.go = function (id, mv, keys) { k.fly(id, mv, mv ? keys : [[0, keys[keys.length - 1][1], keys[keys.length - 1][2]]]); };
  k.tl = t;
})();
