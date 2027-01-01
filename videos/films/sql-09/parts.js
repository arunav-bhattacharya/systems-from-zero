/* The shared parts of the film "One safe step in the database".
   t.ter                a terminal with lines: [text, options, bad, line, typed id, start]
   t.msg                the message 77: one card with the same look in each step
   t.tab, t.tr          a table with its head, and one row of it
   t.door, t.man        a piece of a wall with a door (open or shut), a person on the floor. Mirrored with flip
   Colours: clay = the second row and the moment of the wrong writing, green = the one right row, blue = what the voice explains, grey = not important now. */
(function () {
  var k = KIT, W = k.work, part = k.part, text = k.text, NAVY = k.NAVY, B = { s: 'font-weight:650' }, KP = W.KP;
  var t = { B: B, G: { s: 'font-weight:650;fill:#1F5F40' }, R: { s: 'font-weight:650;fill:#8E4636' }, RED: '#C07F6E' };
  var C = t.C = { '': ['#fff', '#B9C6DC', '#22304F'], ok: ['#DDF0E5', '#79AF8E', '#1F5F40'], bad: ['#F8E4DC', '#CF8F7C', '#8E4636'], blue: ['#DCE7FA', '#8FA9D6', '#22304F'], off: ['#F6F8FC', '#B4C0D6', '#7C89A3'], q: ['#E6EAF1', '#A3AEC2', '#4A5670'] };
  t.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="17" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  t.duo = function (x, y, w, a, b, o, c, o2, f) {
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q + ', it needs ' + Math.ceil(k.tw(q) + 48)); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v74" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39, a, B), KP(o)) + part(text(x + 24, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  t.tx = function (x, y, s, o, f) { return part(text(x, y, s, f), KP(o)); };
  t.ter = function (x, y, w, rows, title, lines, o, H) { H = H || 29; return W.term(x, y, w, 62 + rows * H, title, o).replace(/<text class="onb k"[^>]*>zsh<\/text>/, '') + lines.map(function (l, i) { var v = y + 66 + (l[3] === undefined || l[3] === null ? i : l[3]) * H; return l[4] ? W.typ(l[4], x + 12, v, w - 24, l[0], l[1], l[5], l[6] || 44) : W.cmd(x + 12, v, w - 24, l[0], l[1], l[2]); }).join(''); };
  t.green = function (x) { return '<tspan fill="#9FE0B4">' + x + '</tspan>'; }; t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; };
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r === undefined ? 9 : r) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + (s ? text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: 'font-weight:650;fill:' + c[2] }, f)) : ''), KP(o)); };
  t.arrow = function (d, x, y, to, o, c) { var v = { r: [-1, 0], l: [1, 0], d: [0, -1], u: [0, 1] }[to], s = 11, a = v[0] * s, b = v[1] * s; c = c || '#5F7FB8'; return part('<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + (x + a - b * .7) + ',' + (y + b - a * .7) + ' L' + x + ',' + y + ' L' + (x + a + b * .7) + ',' + (y + b + a * .7) + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>', Object.assign({ cls: 'keep' }, o)); };
  t.line = function (d, o, c, w, dash) { return part('<path d="' + d + '" fill="none" stroke="' + (c || '#9AA7BF') + '" stroke-width="' + (w || 2.4) + '" stroke-linecap="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  t.sheet = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>', KP(o)); };
  // a sign with a name under it
  t.sign = function (name, x, y, z, s, o, f) { var w = Math.max(z, k.tw(s)) + 24; return part('<rect class="hl" x="' + (x - w / 2) + '" y="' + (y - z / 2 - 10) + '" width="' + w + '" height="' + (z + 56) + '" rx="14"/>' + k.known(name, x, y, z, f) + text(x, y + z / 2 + 32, s, { a: 'middle', s: 'font-weight:650' }), KP(o)); };
  // the message: a navy place with its number, and the amount
  t.msg = function (x, y, b, o, kind, w) { var c = C[kind || '']; w = w || 190; return part(t.hl(x, y, w, 58) + t.box(x, y, w, 58, kind, 11) + '<path d="M' + x + ',' + (y + 11) + ' a11,11 0 0 1 11,-11 h47 v58 h-47 a11,11 0 0 1 -11,-11 z" fill="' + (kind === 'bad' ? '#A4553F' : kind === 'ok' ? '#3F7D5A' : NAVY) + '"/>' + text(x + 29, y + 37.6, '77', { a: 'middle', s: 'font-weight:700;fill:#fff' }) + text(x + 58 + (w - 58) / 2, y + 37.6, b, { a: 'middle', s: 'font-weight:650;fill:' + c[2] }), KP(o)); };
  // a table: its name, its columns with their places, room for n rows of 52
  t.tab = function (x, y, w, name, cols, n, o) { return part('<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + (92 + n * 52) + '" rx="12"/><path d="M' + x + ',' + (y + 46) + ' V' + (y + 12) + ' a12,12 0 0 1 12,-12 h' + (w - 24) + ' a12,12 0 0 1 12,12 V' + (y + 46) + ' Z" fill="#DCE7FA"/>' + text(x + 18, y + 31, name, B) + cols.map(function (c) { return text(x + c[1], y + 74, c[0], { c: 'k' }); }).join(''), KP(Object.assign({ now: [] }, o))); };
  t.tr = function (x, y, w, i, vals, o, kind) { var c = C[kind || ''], Y = y + 84 + i * 52; return part(t.hl(x + 8, Y, w - 16, 46) + t.box(x + 8, Y, w - 16, 46, kind) + vals.map(function (v) { return text(x + v[1], Y + 31.4, v[0], { s: 'font-weight:650;fill:' + c[2] }); }).join(''), KP(o)); };
  // a piece of a wall with a door, in soft 3D. z = the scale; flip looks the other way
  var P = PRO, WALL = { t: '#F3F5F9', l: '#E3E8F0', r: '#CFD7E4' }, WOOD = { t: '#B58E6B', l: '#A98260', r: '#8F6B4B' }, STEP = { t: '#DCE2EC', l: '#C6CFDD', r: '#B2BDCF' };
  t.door = function (x, y, z, open, o, flip) {
    var b = function (a, c, d, e, f, g, q) { return P.box(0, 0, a, c, d, e, f, g, q); };
    var s = b(-20, 26, -34, 34, -5, 0, STEP) + (open ? '<path d="M0,0" />' : '') + b(-5, 5, 20, 46, 0, 104, WALL) + b(-5, 5, -46, 46, 92, 104, WALL) + (open ? '' : b(-3, 2, -20, 20, 0, 92, WOOD)) + b(-5, 5, -46, -20, 0, 92, WALL) + (open ? b(5, 42, -22, -18, 0, 90, WOOD) : '');
    return part('<g transform="translate(' + x + ' ' + y + ') scale(' + (flip ? -z : z) + ' ' + z + ')">' + s + '</g>', Object.assign({ cls: 'keep' }, o));
  };
  // a line of a console with its signs one by one: -> and ->> as somebody types them
  t.plain = function (h) { var off = ' style="font-variant-ligatures:none!important;font-feature-settings:&quot;calt&quot; 0,&quot;liga&quot; 0!important" '; return h.replace(/<text(?=[^>]*class="[^"]*mono)/g, '<text' + off).replace(/<tspan /g, '<tspan' + off); };
  t.man = function (who, x, y, z, o, f) { return part(k.halo(x, y, 31 * z, 14 * z) + k.draw('Figure', x, y, z, Object.assign({ pose: 'stand' }, who, f)), KP(o)); };
  t.HOST = { top: '#2F3A52', topD: '#242D42', hair: '#3B2A20', pants: '#2F3A52', pantsD: '#242D42', wears: 'shirt' }; t.HOST2 = { top: '#2F3A52', topD: '#242D42', hair: '#8C9099', beard: 1, pants: '#2F3A52', pantsD: '#242D42', wears: 'shirt' };
  t.GUEST = { top: '#5E9698', topD: '#47787B', hair: '#6B4A35', pants: '#4A5568', pantsD: '#3A4456' }; t.COPY = { top: '#B0757C', topD: '#935C64', hair: '#241D1B', long: 1 };
  // a line of time: x0 + v * z for the value v, a mark and a word for each [v, 'text']
  t.time = function (x0, y, z, to, marks, o) { return t.line('M' + x0 + ',' + y + ' H' + (x0 + to * z), Object.assign({ now: [] }, o), '#8A97B0', 3) + marks.map(function (m) { return part('<path d="M' + (x0 + m[0] * z) + ',' + (y - 7) + ' v14" stroke="#8A97B0" stroke-width="3" stroke-linecap="round"/>' + text(x0 + m[0] * z, y + 34, m[1], { a: 'middle', c: 'k' }), KP(Object.assign({ now: [] }, o))); }).join(''); };
  k.tl = t;
})();
