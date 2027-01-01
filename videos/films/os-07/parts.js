/* The shared parts of the film "Promises of memory".
   t.ter                a terminal with lines: [text, options, bad, line, typed id, start]
   t.pg, t.lim          a page as a small card (dashed = promised), a limit as a vertical line
   t.pr, t.sg           a process as a card: number, name, a second line; a signal as a chip: 15 or 9
   t.dot, t.arrow       a request as a dot with a letter, an arrow with a head
   Colours: green = open or work, clay = a dead connection, a reset, or a limit that did not work, blue = the ticket request, grey = not important now. */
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
  t.arrow = function (d, x, y, to, o, c) { var v = { r: [-1, 0], l: [1, 0], d: [0, -1], u: [0, 1] }[to], s = 11, a = v[0] * s, b = v[1] * s; c = c || '#5F7FB8'; return part('<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + (x + a - b * .7) + ',' + (y + b - a * .7) + ' L' + x + ',' + y + ' L' + (x + a + b * .7) + ',' + (y + b + a * .7) + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>', Object.assign({ cls: 'keep' }, o)); };
  t.line = function (d, o, c, w, dash) { return part('<path d="' + d + '" fill="none" stroke="' + (c || '#9AA7BF') + '" stroke-width="' + (w || 2.4) + '" stroke-linecap="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  t.sheet = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>', KP(o)); };
  // a sign with a name under it
  t.sign = function (name, x, y, z, s, o, f) { var w = Math.max(z, k.tw(s)) + 24; return part('<rect class="hl" x="' + (x - w / 2) + '" y="' + (y - z / 2 - 10) + '" width="' + w + '" height="' + (z + 56) + '" rx="14"/>' + k.known(name, x, y, z, f) + text(x, y + z / 2 + 32, s, { a: 'middle', s: 'font-weight:650' }), KP(o)); };
  // a process: its number in a circle, its name, and a second line
  t.pr = function (x, y, w, n, name, sub, o, kind) { var c = C[kind || '']; return part(t.hl(x, y, w, 84) + t.box(x, y, w, 84, kind) + (n === '' ? '' : '<circle' + (kind === 'off' ? ' opacity=".4"' : '') + ' cx="' + (x + 44) + '" cy="' + (y + 42) + '" r="28" fill="' + NAVY + '"/><text x="' + (x + 44) + '" y="' + (y + 50.5) + '" text-anchor="middle" style="font-size:25px;font-weight:700;fill:#fff">' + n + '</text>') + text(x + (n === '' ? 24 : 86), y + (sub ? 36 : 50), name, { s: 'font-weight:650;fill:' + c[2] }) + (sub ? text(x + (n === '' ? 24 : 86), y + 66, sub, { s: 'fill:' + c[2] }) : ''), KP(o)); };
  // a signal: 15 asks (green), 9 is the end (clay)
  t.sg = function (x, y, n, o) { var ok = n === 15; return part(t.hl(x - 62, y - 22, 124, 44) + '<rect class="own" x="' + (x - 62) + '" y="' + (y - 22) + '" width="124" height="44" rx="22" fill="' + (ok ? '#3F8F5F' : '#B4553F') + '"/><text x="' + x + '" y="' + (y + 8) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + (ok ? '15 TERM' : '9 KILL') + '</text>', KP(o)); };
  // a page of memory: a small square. 'off' = only promised, other kinds = touched
  t.pg = function (x, y, n, o, kind, w) { return t.cell(x, y, w || 64, 56, n, o, kind); };
  // a limit: a vertical line with its name
  t.lim = function (x, y, h, s, o, a) { return t.line('M' + x + ',' + y + ' v' + h, o, '#B4553F', 4) + t.tx(x + (a === 'end' ? -12 : 12), y + 16, s, Object.assign({ now: [] }, o, { cls: undefined }), Object.assign({ a: a || 'start' }, t.R)); };
  k.tm = t;
})();
