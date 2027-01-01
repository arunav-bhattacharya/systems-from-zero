/* The shared parts of the film "The index is there, and nobody uses it".
   t.ter                a terminal with lines: [text, options, bad, line, typed id, start, ms]
   t.entry, t.ehead     an entry of the index: one line with its columns (customer, shop, day, amount), and the head above a list of entries. One look in all steps
   t.page, t.tile       a page: one card with its name at the top, or a small block with no words
   t.strip, t.pts       the index as one long row of pages, and the entries of shop 1000 in it as thin lines at their true places
   t.book, t.shut, t.nm, t.az      the telephone book of the steps 3 to 5, seen straight from the front: open, closed, a name in it, and its order from A to Z
   t.wall               the wall of the opening again, for the last step
   Colours: clay = pages and rows that are read for nothing, green = the rows of shop 1000 in one place and the good way, blue = the thing that the voice explains, grey = out. */
(function () {
  var k = KIT, W = k.work, part = k.part, text = k.text, NAVY = k.NAVY, B = { s: 'font-weight:650' }, KP = W.KP;
  var t = { B: B, G: { s: 'font-weight:650;fill:#1F5F40' }, R: { s: 'font-weight:650;fill:#8E4636' }, RED: '#C07F6E' };
  var C = t.C = { '': ['#fff', '#B9C6DC', '#22304F'], ok: ['#DDF0E5', '#79AF8E', '#1F5F40'], bad: ['#F8E4DC', '#CF8F7C', '#8E4636'], blue: ['#DCE7FA', '#8FA9D6', '#22304F'], off: ['#F6F8FC', '#B4C0D6', '#7C89A3'], q: ['#E6EAF1', '#A3AEC2', '#4A5670'], deep: ['#B5DEC6', '#2F7D55', '#14452D'] };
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
  t.sql = function (q) { return q.replace(/\b(CREATE INDEX CONCURRENTLY|CREATE INDEX|DROP INDEX|ON|INCLUDE|EXPLAIN|ANALYZE|COSTS OFF|SELECT|FROM|WHERE|AND|ORDER BY|DESC|SET)\b/g, function (w) { return w === 'COSTS OFF' ? '<tspan fill="#7E8691">' + w + '</tspan>' : t.green(w); }); };
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r === undefined ? 9 : r) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; if (s && !f && k.tw2(s, 24, 650) + 20 > w) throw new Error('cell too narrow: ' + s + ', it needs ' + Math.ceil(k.tw2(s, 24, 650) * 1.06 + 24)); return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + (s ? text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: 'font-weight:650;fill:' + c[2] }, f)) : ''), KP(o)); };
  t.two = function (x, y, w, h, a, b, o, kind, f) { var c = C[kind || ''], q = function (v, s, z) { return text(x + w / 2, v, s, { a: 'middle', s: 'font-size:' + z + 'px;font-weight:650;fill:' + c[2] }); }; f = f || [24, 20]; return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + q(y + h / 2 - 3, a, f[0]) + q(y + h / 2 + 24, b, f[1]), KP(o)); };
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


  // ---- an entry of the index: cols = [[text, width], ...], all in one line with thin lines between them
  t.EW = { c: 176, s: 142, d: 186, a: 120 };
  t.entry = function (x, y, h, cols, o, kind, f) {
    var c = C[kind || ''], w = cols.reduce(function (a, q) { return a + q[1]; }, 0), X = x, s = '';
    cols.forEach(function (q, i) { if (q[0] && k.tw2(q[0], 22, 650) + 26 > q[1]) throw new Error('entry too narrow: ' + q[0] + ', it needs ' + Math.ceil(k.tw2(q[0], 22, 650) + 28)); s += (i ? '<path class="own" d="M' + X + ',' + (y + 7) + ' v' + (h - 14) + '" stroke="' + c[1] + '" stroke-width="1.3" stroke-opacity=".7"/>' : '') + (q[0] ? text(X + 15, y + h / 2 + 7.6, q[0], Object.assign({ s: 'font-size:22px;font-weight:' + (kind ? 650 : 560) + ';fill:' + c[2] }, f)) : ''); X += q[1]; });
    return part(t.hl(x, y, w, h).replace(/rx="14"/, 'rx="11"') + t.box(x, y, w, h, kind, 7) + s, KP(o));
  };
  t.ehead = function (x, y, cols, o) { var X = x, s = ''; cols.forEach(function (q) { s += q[0] ? text(X + 15, y, q[0], { s: 'font-size:21px;font-weight:600;fill:#4A5670' }) : ''; X += q[1]; }); return part(s, KP(o)); };
  // the index as one long row of pages, and n thin lines in it. f0, f1 = the part of the row (0 to 1) where they lie
  t.strip = function (x, y, w, h, n, o, kind) { var g = w / n, s = ''; for (var i = 0; i < n; i++) s += t.tile(x + i * g, y, g - 2.4, h, kind); return part(s, KP(Object.assign({ now: [] }, o))); };
  t.pts = function (x, y, w, h, n, o, c, z) { var d = '', a = 17; for (var i = 0; i < n; i++) { a = (a * 16807) % 2147483647; d += 'M' + (x + (i + .15 + .7 * a / 2147483647) * w / n).toFixed(1) + ',' + y + ' v' + h + ' '; } return part('<path class="own" d="' + d + '" stroke="' + (c || '#C07F6E') + '" stroke-width="' + (z || 1.1) + '" fill="none"/>', KP(Object.assign({ now: [] }, o))); };
  // n pages in a row, and one small mark in each: one entry here, one entry there. t.mark = the marks alone, at the places i of the row
  t.marks = function (x, y, w, h, n, o, c, at) { var g = w / n, s = ''; for (var i = 0; i < n; i++) { if (at && at.indexOf(i) < 0) continue; s += '<rect class="own" x="' + (x + i * g + 5).toFixed(1) + '" y="' + (y + 14 + (i * 7 + (i >> 2) * 3) % 5 * (h - 22) / 4.6).toFixed(1) + '" width="' + (g - 12.4).toFixed(1) + '" height="4.600" rx="2" fill="' + (c || '#B4553F') + '"/>'; } return part(s, KP(Object.assign({ now: [] }, o))); };
  // a zoom: two thin lines from a small part (a0 to a1 at ya) to a large one (b0 to b1 at yb)
  t.zoom = function (a0, a1, ya, b0, b1, yb, o) { return part('<path class="own" d="M' + a0 + ',' + ya + ' H' + a1 + ' L' + b1 + ',' + yb + ' H' + b0 + ' Z" fill="#DCE7FA" fill-opacity=".5"/>', KP(Object.assign({ now: [] }, o))); };

  // ---- the telephone book, straight from the front: soft light on its pages, a cover behind them, one soft shadow
  var TN = t.TN = { teal: ['#86B5B1', '#5E9698', '#3F6F72'], plum: ['#AD98C0', '#8E78A8', '#6A567F'] }, own = function (s) { return '<g class="own">' + s + '</g>'; }, R = function (x, y, w, h, r, c, st, sw) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + r + '" fill="' + c + '"' + (st ? ' stroke="' + st + '" stroke-width="' + (sw || 1.3) + '"' : '') + '/>'; };
  t.DEF = '<defs><linearGradient id="bkL" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#FFFFFF"/><stop offset=".82" stop-color="#F8FAFD"/><stop offset="1" stop-color="#D5DEEC"/></linearGradient><linearGradient id="bkR" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#D5DEEC"/><stop offset=".18" stop-color="#F8FAFD"/><stop offset="1" stop-color="#FFFFFF"/></linearGradient>' + Object.keys(TN).map(function (q) { return '<linearGradient id="bk' + q + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + TN[q][0] + '"/><stop offset="1" stop-color="' + TN[q][1] + '"/></linearGradient>'; }).join('') + '</defs>';
  // open: w, h = both pages together
  t.book = function (x, y, w, h, tone, o) {
    var c = TN[tone], m = x + w / 2, s = '<ellipse cx="' + m + '" cy="' + (y + h + 17) + '" rx="' + (w / 2 + 8) + '" ry="8" fill="#24345A" fill-opacity=".13"/>' + R(x - 13, y - 9, w + 26, h + 24, 10, 'url(#bk' + tone + ')', c[2]), i;
    for (i = 2; i >= 0; i--) s += R(x - 2 - i * 2.6, y, w + 4 + i * 5.2, h + 2 + i * 2.4, 4, '#F2F5FA', '#B9C6DC', 1);
    s += '<path d="M' + m + ',' + y + ' H' + (x + 5) + ' a5,5 0 0 0 -5,5 V' + (y + h) + ' H' + m + ' Z" fill="url(#bkL)"/><path d="M' + m + ',' + y + ' H' + (x + w - 5) + ' a5,5 0 0 1 5,5 V' + (y + h) + ' H' + m + ' Z" fill="url(#bkR)"/><path d="M' + m + ',' + y + ' v' + h + '" stroke="#AEBBD0" stroke-width="1.6"/>';
    return part(t.hl(x - 14, y - 10, w + 28, h + 26) + own(s), KP(Object.assign({ now: [] }, o)));
  };
  // closed: the back at the left, the edge of its pages at the right and below
  t.shut = function (x, y, w, h, tone, a, b, o) { var c = TN[tone]; return part(t.hl(x, y, w + 16, h + 12) + own('<ellipse cx="' + (x + w / 2 + 8) + '" cy="' + (y + h + 15) + '" rx="' + (w / 2 + 14) + '" ry="8" fill="#24345A" fill-opacity=".13"/>' + R(x + 6, y + 8, w + 10, h + 6, 8, c[2]) + R(x + 8, y + 6, w + 5, h + 3, 4, '#F2F5FA', '#B9C6DC') + [0, 1, 2].map(function (i) { return '<path d="M' + (x + 14) + ',' + (y + h + 2 + i * 2.6) + ' H' + (x + w + 11) + ' M' + (x + w + 3 + i * 3) + ',' + (y + 12) + ' V' + (y + h + 4) + '" stroke="#C3CEE0" stroke-width="1"/>'; }).join('') + R(x, y, w, h, 8, 'url(#bk' + tone + ')', c[2]) + '<path d="M' + (x + 26) + ',' + (y + 1) + ' v' + (h - 2) + '" stroke="' + c[2] + '" stroke-width="2" stroke-opacity=".55"/>' + R(x + 42, y + 42, w - 58, 104, 6, '#FDFEFF', c[2])) + text(x + 42 + (w - 58) / 2, y + 86, a, { a: 'middle', s: 'font-size:24px;font-weight:650' }) + text(x + 42 + (w - 58) / 2, y + 122, b, { a: 'middle', s: 'font-size:22px;fill:#4A5670' }), KP(o)); };
  // a name in the book: x, y = the left end and the upper edge of its line, w = the width of the line
  t.nm = function (x, y, w, a, o, kind, id) { var c = C[kind || '']; if (k.tw2(a, 23, 650) + 24 > w) throw new Error('name too wide: ' + a); return part((id ? '<g id="' + id + '">' : '') + '<rect class="hl" x="' + (x - 3) + '" y="' + (y - 1) + '" width="' + (w + 6) + '" height="38" rx="9"/>' + (kind ? '<rect class="own" x="' + x + '" y="' + (y + 1) + '" width="' + w + '" height="34" rx="7" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.6"/>' : '<path class="own" d="M' + (x + 4) + ',' + (y + 37) + ' h' + (w - 8) + '" stroke="#DCE3EE" stroke-width="1.2"/>') + text(x + 13, y + 26, a, { s: 'font-size:23px;font-weight:' + (kind ? 650 : 500) + ';fill:' + c[2] }) + (id ? '</g>' : ''), KP(Object.assign({ now: [] }, o))); };
  // the order of the book from A to Z: 26 equal cells. t.azc = one cell in a colour
  t.AZ = function (x, w, l) { return x + (l.charCodeAt(0) - 65) * w / 26; };
  t.az = function (x, y, w, h, o) { var s = ''; for (var i = 0; i < 26; i++) s += t.azs(x, y, w, h, String.fromCharCode(65 + i), ''); return part(t.hl(x, y, w - 4, h) + s, KP(Object.assign({ now: [] }, o))); };
  t.azs = function (x, y, w, h, l, kind) { var c = C[kind || ''], X = t.AZ(x, w, l), g = w / 26; return '<rect class="own" x="' + X + '" y="' + y + '" width="' + (g - 4) + '" height="' + h + '" rx="6" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.5"/>' + text(X + g / 2 - 2, y + h / 2 + 7.4, l, { a: 'middle', s: 'font-size:21px;font-weight:650;fill:' + c[2] }); };
  t.azc = function (x, y, w, h, l, o, kind) { return part(l.split('').map(function (q) { return t.azs(x, y, w, h, q, kind); }).join(''), KP(Object.assign({ now: [] }, o))); };

  // ---- the wall of the opening: 6 rows of 14 doors. red: the place of the 12 doors, two in each row
  t.WALL = { c: 14, r: 6, red: [[0, 3], [0, 9], [1, 1], [1, 12], [2, 5], [2, 10], [3, 2], [3, 8], [4, 6], [4, 12], [5, 0], [5, 7]] };
  t.doorAt = function (x, y, w, h, c) { return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="2" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.2"/><circle class="own" cx="' + (x + w - 4.5) + '" cy="' + (y + h / 2 + 1) + '" r="1.5" fill="' + c[1] + '"/>'; };
  // one thing moves one time: keys as in k.fly; still = where it stands when nothing moves
  t.go = function (id, mv, keys) { k.fly(id, mv, mv ? keys : [[0, keys[keys.length - 1][1], keys[keys.length - 1][2]]]); };
  k.tl = t;
})();
