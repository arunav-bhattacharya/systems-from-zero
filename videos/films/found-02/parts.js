/* The shared parts of the film "Latency".
   t.ter                a terminal with lines: [text, options, bad, line, typed id, start]
   t.house, t.min       a house of a family and the card with its minutes
   t.dot, t.arrow       a request as a dot with a letter, an arrow with a head
   Colours: green = quick or true, clay = slow or hides the truth, blue = a payment, grey = not important now. */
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
  t.ter = function (x, y, w, rows, title, lines, o, H) { H = H || 29; return W.term(x, y, w, 62 + rows * H, title, o) + lines.map(function (l, i) { var v = y + 66 + (l[3] === undefined || l[3] === null ? i : l[3]) * H; return l[4] ? W.typ(l[4], x + 12, v, w - 24, l[0], l[1], l[5], l[6] || 44) : W.cmd(x + 12, v, w - 24, l[0], l[1], l[2]); }).join(''); };
  t.green = function (x) { return '<tspan fill="#9FE0B4">' + x + '</tspan>'; }; t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; };
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r === undefined ? 9 : r) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + (s ? text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: 'font-weight:650;fill:' + c[2] }, f)) : ''), KP(o)); };
  // a house with its door at the front: (x, y) is the middle of its floor
  var HC = { '': ['#E9EEF7', '#B9C6DC', '#7E94B8'], bad: ['#F8E4DC', '#CF8F7C', '#B0684F'], ok: ['#DDF0E5', '#79AF8E', '#5C8A67'] };
  t.house = function (x, y, o, kind) { var c = HC[kind || '']; return part('<rect class="hl" x="' + (x - 50) + '" y="' + (y - 104) + '" width="100" height="166" rx="14"/><g class="own"><path d="M' + (x - 34) + ',' + y + ' v-50 h68 v50 z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7" stroke-linejoin="round"/><path d="M' + (x - 43) + ',' + (y - 48) + ' L' + x + ',' + (y - 92) + ' L' + (x + 43) + ',' + (y - 48) + ' Z" fill="' + c[2] + '" stroke="' + c[2] + '" stroke-width="3" stroke-linejoin="round"/><path d="M' + (x - 9) + ',' + y + ' v-28 a9,9 0 0 1 18,0 v28 z" fill="' + c[2] + '"/><rect x="' + (x - 27) + '" y="' + (y - 36) + '" width="12" height="14" rx="2" fill="#fff" stroke="' + c[1] + '" stroke-width="1.3"/><rect x="' + (x + 15) + '" y="' + (y - 36) + '" width="12" height="14" rx="2" fill="#fff" stroke="' + c[1] + '" stroke-width="1.3"/></g>', KP(o)); };
  t.min = function (x, y, s, o, kind) { return t.cell(x - 43, y, 86, 44, s, o, kind); };
  t.arrow = function (d, x, y, to, o, c) { var v = { r: [-1, 0], l: [1, 0], d: [0, -1], u: [0, 1] }[to], s = 11, a = v[0] * s, b = v[1] * s; c = c || '#5F7FB8'; return part('<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + (x + a - b * .7) + ',' + (y + b - a * .7) + ' L' + x + ',' + y + ' L' + (x + a + b * .7) + ',' + (y + b + a * .7) + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>', Object.assign({ cls: 'keep' }, o)); };
  t.line = function (d, o, c, w, dash) { return part('<path d="' + d + '" fill="none" stroke="' + (c || '#9AA7BF') + '" stroke-width="' + (w || 2.4) + '" stroke-linecap="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  t.sheet = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>', KP(o)); };
  // a sign with a name under it
  t.sign = function (name, x, y, z, s, o, f) { var w = Math.max(z, k.tw(s)) + 24; return part('<rect class="hl" x="' + (x - w / 2) + '" y="' + (y - z / 2 - 10) + '" width="' + w + '" height="' + (z + 56) + '" rx="14"/>' + k.known(name, x, y, z, f) + text(x, y + z / 2 + 32, s, { a: 'middle', s: 'font-weight:650' }), KP(o)); };
  // ten houses: nine waited 20 minutes, one waited 2 hours
  t.HX = [136, 248, 360, 472, 584, 696, 808, 920, 1032, 1144];
  k.tf = t;
})();
