/* The shared parts of the film "Joins".
   t.con, t.qt          a console of PostgreSQL (psql) with its real prompt: window and lines; a typed line
   t.cu, t.pa           one customer and one payment as a card. kind: '' white, 'ok' green, 'bad' clay, 'off' pale with a broken line, 'q' grey (unknown)
   t.link               the line between a customer and a payment
   t.coat, t.guest      the party (one time): a coat with a paper for its number, a guest with a number
   Colours: green = has a partner or is kept, clay = lost by a fault, grey = unknown (the empty value), blue = the thing that the voice names. */
(function () {
  var k = KIT, W = k.work, part = k.part, text = k.text, label = k.label, NAVY = k.NAVY, bold = 'font-weight:650', B = { s: bold }, KP = W.KP;
  var t = { B: B }, C = { '': ['#fff', '#B9C6DC', '#22304F'], ok: ['#DDF0E5', '#79AF8E', '#1F5F40'], bad: ['#F8E4DC', '#CF8F7C', '#8E4636'], off: ['#F6F8FC', '#B4C0D6', '#7C89A3'], q: ['#E6EAF1', '#A3AEC2', '#4A5670'] };
  t.C = C;
  t.N = ['Asha', 'Ben', 'Farid', 'Lena'];
  // number of the payment: customer, amount, day
  t.P = [[1, '$20', '4 May'], [2, '$15', '2 March'], [3, '$10', '11 April'], [3, '$30', '20 May'], [3, '$25', '9 June'], [0, '$12', '5 May']];
  t.go = function (n, f) { var g = {}, i; for (i = 0; i <= n; i++) (function (i) { g[i] = function (mv) { f(i, mv); }; })(i); return g; };
  t.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="17" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.6) + '" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  t.duo = function (x, y, w, a, b, o, c, o2, f) {
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q + ', it needs ' + Math.ceil(k.tw(q) + 48)); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v74" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39, a, B), KP(o)) + part(text(x + 24, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  t.tx = function (x, y, s, o, f) { return part(text(x, y, s, f), KP(o)); };

  /* ---- the consoles. In brackets that are still open, psql writes shop(# */
  var RE = /^(\w+)([=(-])([*!]?)#( .*)?$/, PR = function (m) { return '<tspan fill="#3CCFE0">' + m[1] + m[2] + '#</tspan>'; };
  t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; }; t.green = function (x) { return '<tspan fill="#9FE0B4">' + x + '</tspan>'; };
  t.sql = function (x, y, w, h, title, o) { return W.term(x, y, w, h, title, o).replace('>zsh</text>', '>psql</text>'); };
  t.q = function (x, y, w, s, o, bad) { var m = RE.exec(s); return W.cmd(x + 12, y, w - 24, m ? PR(m) + (m[4] || '') : bad ? t.red(s) : s, o, bad); };
  t.qt = function (id, x, y, w, s, o, at, ms) { var m = RE.exec(s), sp = m[0].slice(0, m[0].length - m[4].length + 1).replace(/./g, ' ') + m[4].slice(1); k.LINES[sp] = m[4].slice(1); return W.typ(id, x + 12, y, w - 24, sp, o, at, ms) + W.cmd(x + 12, y, w - 24, PR(m), Object.assign({}, o, { now: [] })); };
  // lines: [text, options, bad, line, typed id, start]
  t.con = function (x, y, w, rows, title, lines, o, H) { H = H || 29; return t.sql(x, y, w, 62 + rows * H, title, o) + lines.map(function (l, i) { var v = y + 66 + (l[3] === undefined || l[3] === null ? i : l[3]) * H; return l[4] ? t.qt(l[4], x, v, w, l[0], l[1], l[5], 44) : t.q(x, v, w, l[0], l[1], l[2]); }).join(''); };
  // many lines with the same options: query lines, then output lines
  t.ls = function (a, o, from) { return a.map(function (s, i) { return [s, o, 0, (from || 0) + i]; }); };

  /* ---- the cards */
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r || 9) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  t.badge = function (x, y, n, kind) { var c = kind === 'q' || n === '∅' ? '#8A94A8' : kind === 'ok' ? '#2F7D55' : kind === 'bad' ? '#B24A31' : kind === 'off' ? '#9AA7BF' : NAVY; return '<circle class="own" cx="' + x + '" cy="' + y + '" r="16" fill="' + c + '"/><text class="own" x="' + x + '" y="' + (y + 7.4) + '" text-anchor="middle" style="font-size:21px;font-weight:700;fill:#fff">' + n + '</text>'; };
  // one customer: number and name. h is 50
  t.cu = function (i, x, y, w, o, kind, right) { var c = C[kind || '']; return part(t.hl(x, y, w, 50) + t.box(x, y, w, 50, kind) + t.badge(x + 30, y + 25, i + 1, kind) + text(x + 58, y + 33, t.N[i], { s: bold + ';fill:' + c[2] }) + (right ? text(x + w - 18, y + 33, right, { a: 'end', s: 'fill:' + c[2] }) : ''), KP(o)); };
  // one payment: the number of the customer, the amount, the day
  t.pa = function (j, x, y, w, o, kind, f) { var p = t.P[j], c = C[kind || '']; f = f || {}; return part(t.hl(x, y, w, 50) + t.box(x, y, w, 50, kind) + t.badge(x + 30, y + 25, p[0] || '∅', p[0] ? kind : 'q') + text(x + 58, y + 33, p[1], { s: bold + ';fill:' + c[2] }) + (f.day === 0 ? '' : text(x + w - 18, y + 33, p[2], { a: 'end', s: 'fill:' + c[2] })), KP(o)); };
  t.link = function (x1, y1, x2, y2, o, c, dash) { var m = (x1 + x2) / 2; return part('<path d="M' + x1 + ',' + y1 + ' C' + m + ',' + y1 + ' ' + m + ',' + y2 + ' ' + x2 + ',' + y2 + '" fill="none" stroke="' + (c || '#5F7FB8') + '" stroke-width="3" stroke-linecap="round"' + (dash ? ' stroke-dasharray="2 9"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  // a cell, a word in a box
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: bold + ';fill:' + c[2] }, f)), KP(o)); };
  t.env = function (x, y, z, c) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-27" y="-18" width="54" height="36" rx="4" fill="' + (c || '#fff') + '" stroke="#8793AC" stroke-width="1.6"/><path d="M-26,-16 L0,5 L26,-16" fill="none" stroke="#8793AC" stroke-width="1.6" stroke-linejoin="round"/></g>'; };

  /* ---- the party: a guest with a number, a coat on a hanger with a paper */
  t.guest = function (i, x, y, z, o) { return part(k.halo(x, y, 31 * z, 14 * z) + k.draw('Figure', x, y, z, { pose: 'stand', who: ['cu12', 'cu15', 'cu17', 'cu16'][i], flip: 0 }), KP(o)); };
  var TONE = [['#7E94B8', '#647CA3', '#95A9CA'], ['#B98A6A', '#9C7154', '#CDA384'], ['#7FA08A', '#66866F', '#98B7A2'], ['#8E7FA8', '#746590', '#A698BE'], ['#A7746F', '#8C5D59', '#BE8F8A'], ['#8F979F', '#757D86', '#A9B0B8']];
  t.coat = function (x, y, z, tone, n, o, wet) {
    var c = TONE[tone], s = '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M0,-58 v-7 a5,5 0 1 1 5,-5" fill="none" stroke="#7C89A3" stroke-width="2.6" stroke-linecap="round"/>'
      + '<path d="M-9,-58 L-27,-49 L-36,8 L-24,11 L-21,-14 L-24,46 Q0,53 24,46 L21,-14 L24,11 L36,8 L27,-49 L9,-58 Q0,-51 -9,-58 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.6" stroke-linejoin="round"/>'
      + '<path d="M0,-52 V49" stroke="' + c[1] + '" stroke-width="1.8"/><path d="M-9,-58 L-13,-38 L0,-24 L13,-38 L9,-58 Q0,-51 -9,-58 Z" fill="' + c[2] + '" stroke="' + c[1] + '" stroke-width="1.4" stroke-linejoin="round"/>' + [-10, 6, 22].map(function (q) { return '<circle cx="5" cy="' + q + '" r="1.9" fill="' + c[1] + '"/>'; }).join('') + '</g>';
    // the paper with the number hangs at the front
    var px = x, py = y + 76 * z; s += '<path class="own" d="M' + x + ',' + (y + 46 * z) + ' V' + (py - 16) + '" stroke="#7C89A3" stroke-width="1.6"/><rect class="own" x="' + (px - 21) + '" y="' + (py - 18) + '" width="42" height="36" rx="5" fill="' + (wet ? '#DDE5F0' : '#fff') + '" stroke="#8793AC" stroke-width="1.5"/>'
      + (wet ? '<path class="own" d="M' + (px - 13) + ',' + (py - 3) + ' q6,-8 12,0 t13,1 M' + (px - 12) + ',' + (py + 7) + ' q8,-6 14,0 t9,-1" fill="none" stroke="#9BAAC2" stroke-width="4.5" stroke-linecap="round" opacity=".85"/>' : '<text class="own" x="' + px + '" y="' + (py + 9) + '" text-anchor="middle" style="font-size:25px;font-weight:700;fill:#22304F">' + n + '</text>');
    return part(k.halo(x, y + 8 * z, 46 * z, 62 * z) + s, KP(o));
  };
  t.rail = function (x1, x2, y, o) { return part('<path class="own" d="M' + x1 + ',' + y + ' H' + x2 + '" stroke="#9AA7BF" stroke-width="7" stroke-linecap="round"/><path class="own" d="M' + x1 + ',' + (y - 1.5) + ' H' + x2 + '" stroke="#C9D3E4" stroke-width="2.4" stroke-linecap="round"/>', KP(o)); };
  /* ---- the zip, from the front: two tapes and the teeth between them. side 0: a customer (left), 1: a payment (right). Plain svg, also for the panel of the opening */
  t.zipTape = function (x, y, h) { var tape = function (a, b) { return '<rect class="own" x="' + a + '" y="' + y + '" width="' + b + '" height="' + h + '" rx="6" fill="#DCE6F6" stroke="#24345A" stroke-width="1.6"/>'; }, st = function (v) { return '<path class="own" d="M' + v + ',' + (y + 10) + ' V' + (y + h - 10) + '" stroke="#8EA3C6" stroke-width="1.5" stroke-dasharray="7 6"/>'; };
    return tape(x - 176, 128) + tape(x + 48, 128) + st(x - 160) + st(x - 66) + st(x + 66) + st(x + 160); };
  t.zipTooth = function (x, y, side, kind, s) {
    var c = { '': ['#2E5FB4', '#24345A'], ok: ['#CFE8DF', '#2F7D55'], bad: ['#B24A31', '#7C2F1D'], mark: ['#2E5FB4', '#24345A'], q: ['#E6EAF1', '#8794AE'] }[kind || ''], a = side ? -1 : 1;
    return '<path class="own" d="M' + (x - a * 82) + ',' + (y - 12) + ' H' + (x - a * 4) + ' q' + a * 18 + ',0 ' + a * 18 + ',12 t' + -a * 18 + ',12 H' + (x - a * 82) + ' Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.6" stroke-linejoin="round"/>'; };
  k.tj = t;
})();
