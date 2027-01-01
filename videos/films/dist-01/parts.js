/* The shared parts of the film "Did he pay or not?". The general ones (t.ter, t.cell, t.two, t.arrow, t.flights ...) are the same as in shard-01 and repl-04.
   The stage of the six cases and all things that move on it are in parts2.js.
   Colours: blue = the request and the key, green = the answer and a payment that counts one time, red = lost, or paid two times, grey = what the phone cannot see, and a stopped computer. */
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
  // in a console with narrow lines, the bar of a lit line does not cover its neighbours
  t.slim = function (s, H) { return H > 27 ? s : s.replace(/(<rect class="hl[^"]*" x="[^"]*" y=")([\d.]+)(" width="[^"]*" height=")32"/g, function (_, a, y, b) { return a + (+y + 16 - H / 2) + b + H + '"'; }); };
  t.ter = function (x, y, w, rows, title, lines, o, H) { H = H || 29; return t.slim(W.term(x, y, w, 62 + rows * H, title, o).replace(/<text class="onb k"[^>]*>zsh<\/text>/, '') + lines.map(function (l, i) { var v = y + 66 + (l[3] === undefined || l[3] === null ? i : l[3]) * H; return l[4] ? W.typ(l[4], x + 12, v, w - 24, l[0], l[1], l[5], l[6] || 44) : W.cmd(x + 12, v, w - 24, l[0], l[1], l[2]); }).join(''), H); };
  t.green = function (x) { return '<tspan fill="#9FE0B4">' + x + '</tspan>'; }; t.red = function (x) { return '<tspan fill="#FFA79C">' + x + '</tspan>'; };
  t.box = function (x, y, w, h, kind, r) { var c = C[kind || '']; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + (r === undefined ? 9 : r) + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.7"' + (kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>'; };
  t.hl = function (x, y, w, h) { return '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/>'; };
  // a text with its size against its card: each one that is too wide is named
  t.fits = function (s, f, w) { if (!s || f && f.nf) return; var z = f && f.s && /font-size:([\d.]+)px/.exec(f.s), n = k.tw2(s, z ? +z[1] : 24, 650); if (n * 1.04 + 20 > w) setTimeout(function () { throw new Error('too narrow (' + w + '): ' + s + ', it needs ' + Math.ceil(n * 1.06 + 24)); }); };
  t.cell = function (x, y, w, h, s, o, kind, f) { var c = C[kind || '']; t.fits(s, f, w); return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + (s ? text(x + w / 2, y + h / 2 + 8.4, s, Object.assign({ a: 'middle', s: 'font-weight:650;fill:' + c[2] }, f)) : ''), KP(o)); };
  t.two = function (x, y, w, h, a, b, o, kind, f) { var c = C[kind || ''], q = function (v, s, z) { return text(x + w / 2, v, s, { a: 'middle', s: 'font-size:' + z + 'px;font-weight:650;fill:' + c[2] }); }; f = f || [24, 20]; return part(t.hl(x, y, w, h) + t.box(x, y, w, h, kind) + q(y + h / 2 - 4, a, f[0]) + q(y + h / 2 + 22, b, f[1]), KP(o)); };
  t.arrow = function (d, x, y, to, o, c) { var v = { r: [-1, 0], l: [1, 0], d: [0, -1], u: [0, 1] }[to], s = 11, a = v[0] * s, b = v[1] * s; c = c || '#5F7FB8'; return part('<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + (x + a - b * .7) + ',' + (y + b - a * .7) + ' L' + x + ',' + y + ' L' + (x + a + b * .7) + ',' + (y + b + a * .7) + '" fill="none" stroke="' + c + '" stroke-width="3.4" stroke-linecap="round" stroke-linejoin="round"/>', Object.assign({ cls: 'keep' }, o)); };
  t.line = function (d, o, c, w, dash) { return part('<path d="' + d + '" fill="none" stroke="' + (c || '#9AA7BF') + '" stroke-width="' + (w || 2.4) + '" stroke-linecap="round" stroke-linejoin="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>', Object.assign({ cls: 'keep' }, o)); };
  t.sheet = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>', KP(o)); };
  t.ring = function (x, y, w, h, o, c) { return part('<rect x="' + (x - 3) + '" y="' + (y - 3) + '" width="' + (w + 6) + '" height="' + (h + 6) + '" rx="12" fill="none" stroke="' + (c || '#3F8F5F') + '" stroke-width="4"/>', KP(o)); };
  t.k20 = { s: 'font-size:20.5px;fill:#4A5670' };

  t.flights = function (id) {
    var Q = [], F = { add: function (b, at, html, d, ms) { Q.push({ id: id + 'f' + Q.length, b: b, at: at, h: html, d: d, ms: ms || 800 }); return at + 80 + (ms || 800); },
      out: function (d, n) { var go = {}, old = d.go || {}, j; for (j = 0; j <= n; j++) (function (j) { go[j] = function (mv) { if (old[j]) old[j](mv); Q.forEach(function (q) { if (j === q.b) k.along(q.id, q.d, mv, q.at, q.ms); else k.see(q.id, 0); }); }; })(j); d.go = go; d.s += Q.map(function (q) { return part('<g id="' + q.id + '">' + q.h + '</g>', { on: 0, cls: 'keep' }); }).join(''); return d; } };
    return F;
  };
  t.qd = function (kind) { return '<g class="own"><circle r="10" fill="#fff"/><circle r="7.500" fill="' + t.DC[kind || ''] + '"/></g>'; };
  t.DC = { '': '#6E86AB', ok: '#3F8F5F', bad: '#C4674F', off: '#C3CCDA', blue: '#4F7FCB', q: '#8A94A6' };
  t.go = function (id, mv, keys) { k.fly(id, mv, mv ? keys : [[0, keys[keys.length - 1][1], keys[keys.length - 1][2]]]); };
  t.sql = function (q) { return q.replace(/(&gt;|&lt;)/g, '$1').replace(/'[^']*'/g, function (w) { return '<tspan fill=#E9CF5E#>' + w + '</tspan>'; }).replace(/\b(DELETE|ROLLBACK|ON CONFLICT|DO NOTHING|DO|COPY|TO STDOUT|DECLARE|IF|THEN|END|RAISE EXCEPTION|RAISE NOTICE|RAISE|GET DIAGNOSTICS|UPDATE|SET|WHERE|SELECT|FROM|AS|ALTER TABLE|ADD COLUMN|DROP COLUMN|IS DISTINCT|ORDER BY|AND|BEGIN|COMMIT|INSERT INTO|VALUES|RETURNING|SHOW|ALTER SYSTEM|WAIT FOR LSN|WITH|GROUP BY)\b/g, '<tspan fill=#9FE0B4#>$1</tspan>').replace(/fill=(#\w+)#>/g, 'fill="$1">'); };
  t.MID = { a: 'middle', s: 'font-weight:650' }; t.K20M = { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }; t.S22 = function (kind) { return { s: 'font-size:22px;font-weight:650;fill:' + C[kind || ''][2] }; };
  t.S21 = function (kind) { return { s: 'font-size:21px;font-weight:650;fill:' + C[kind || ''][2] }; };
  // a small window: a program, or one copy of it
  t.pg = function (x, y, z, kind) { var c = C[kind || '']; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-13" y="-11" width="26" height="22" rx="4" fill="#fff" stroke="' + c[2] + '" stroke-width="1.800"/><path d="M-13,-5 H13" stroke="' + c[2] + '" stroke-width="1.600"/><path d="M-8,1 H6 M-8,6 H2" stroke="' + c[1] + '" stroke-width="2" stroke-linecap="round"/></g>'; };


  // a block of dots: one dot is many customers
  t.dotG = function (x, y, cols, rows, px, py, r, c) { var d = ''; for (var i = 0; i < rows; i++) for (var j = 0; j < cols; j++) d += 'M' + (x + j * px).toFixed(1) + ',' + (y + i * py + r).toFixed(1) + 'h.01'; return '<path class="own" d="' + d + '" stroke="' + c + '" stroke-width="' + 2 * r + '" stroke-linecap="round" fill="none"/>'; };
  t.dots = function (x, y, cols, rows, px, py, r, c, o) { return part(t.dotG(x + r, y, cols, rows, px, py, r, c), KP(Object.assign({ now: [] }, o))); };


  // a moment in sentence b, not before the word w: as a number for `wait`, and as a text for `off`
  t.at = function (b, at, w) { return Math.max(at, k.when(b, w, 0)); };
  t.offAt = function (b, at, w) { return b + w + '+' + Math.round(Math.max(0, at - k.when(b, w, 0))); };
  t.stcG = function (x, y, r, h, m, kind, sec) { var c = { '': ['#FFFFFF', '#24345A', '#24345A'], bad: ['#FBE9E3', '#B24A31', '#9A3A24'], ok: ['#E7F5EC', '#2F7D55', '#1F5F40'] }[kind || ''], i, s = '', p = function (g, q) { return (x + Math.sin(g) * q).toFixed(1) + ',' + (y - Math.cos(g) * q).toFixed(1); }, a = (h % 12 + m / 60) * Math.PI / 6, b = m * Math.PI / 30; for (i = 0; i < 12; i++) s += 'M' + p(i * Math.PI / 6, r * (i % 3 ? .82 : .74)) + ' L' + p(i * Math.PI / 6, r * .9) + ' '; return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="' + r * .085 + '"/><path d="' + s + '" stroke="' + c[2] + '" stroke-width="' + r * .035 + '" stroke-linecap="round"/><path d="M' + x + ',' + y + ' L' + p(a, r * .48) + '" stroke="' + c[2] + '" stroke-width="' + r * .1 + '" stroke-linecap="round"/><path d="M' + x + ',' + y + ' L' + p(b, r * .7) + '" stroke="' + c[2] + '" stroke-width="' + r * .065 + '" stroke-linecap="round"/>' + (sec === undefined ? '' : '<path d="M' + p(sec * Math.PI / 30 + Math.PI, r * .2) + ' L' + p(sec * Math.PI / 30, r * .8) + '" stroke="#4F7FCB" stroke-width="' + r * .035 + '" stroke-linecap="round"/>') + '<circle cx="' + x + '" cy="' + y + '" r="' + r * .07 + '" fill="' + c[2] + '"/></g>'; };
  t.now0 = function (o) { return Object.assign({ now: [] }, o); };
  t.lbl = function (x, y, s, o, kind, a) { return t.tx(x, y, s, t.now0(o), { a: a || 'middle', s: 'font-size:20.5px;font-weight:650;fill:' + (kind ? C[kind][2] : '#4A5670') }); };

  // a shop from the front: an awning, a window, a door
  t.clk = function (x, y, r, h, m, o, kind) { return part('<circle class="hl" cx="' + x + '" cy="' + y + '" r="' + (r + 7) + '"/>' + t.stcG(x, y, r, h, m, kind), KP(t.now0(o))); };
  // a file, a small sheet with a folded corner; its name below or in it
  t.flG = function (x, y, w, h, kind) { var c = C[kind || '']; return '<g class="own"><path d="M' + (x + 6) + ',' + y + ' H' + (x + w - 12) + ' L' + (x + w) + ',' + (y + 12) + ' V' + (y + h - 6) + ' a6,6 0 0 1 -6,6 H' + (x + 6) + ' a6,6 0 0 1 -6,-6 V' + (y + 6) + ' a6,6 0 0 1 6,-6 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.700"' + (kind === 'off' ? ' stroke-dasharray="6 5"' : '') + '/><path d="M' + (x + w - 12) + ',' + y + ' v12 h12 Z" fill="#DCE6F6" stroke="' + c[1] + '" stroke-width="1.200" stroke-linejoin="round"/></g>'; };
  t.fl = function (x, y, w, h, s, o, kind, z) { return part(t.hl(x, y, w, h) + t.flG(x, y, w, h, kind) + text(x + w / 2, y + h / 2 + 8, s, { a: 'middle', s: 'font-size:' + (z || 21) + 'px;font-weight:650;fill:' + C[kind || ''][2] }), KP(t.now0(o))); };

  C.warn = ['#FBF3D9', '#D6BC6A', '#6B5417']; C.disk = ['#E8E0F2', '#84749B', '#4A3A66']; C.old = ['#E6EAF1', '#A3AEC2', '#4A5670']; t.PALE = '#EDF1F8';
  t.tx20 = function (x, y, s, o, c, a) { return t.tx(x, y, s, t.now0(o), { a: a || 'start', s: 'font-size:20.5px;font-weight:600;fill:' + (c || '#4A5670') }); };
  t.S = function (z, kind, w) { return { s: 'font-size:' + z + 'px;font-weight:' + (w || 650) + ';fill:' + C[kind || ''][2] }; };
  t.SM = function (z, kind, w) { return Object.assign({ a: 'middle' }, t.S(z, kind, w)); };
  t.chipG = function (s, w, kind) { var c = C[kind || '']; return '<g class="own"><rect x="' + -w / 2 + '" y="-15" width="' + w + '" height="30" rx="6" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.600"/></g>' + text(0, 7, s, t.SM(20, kind)); };
  t.lensG = function (x, y, z, s) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M11,11 L24,24" stroke="#33456B" stroke-width="7" stroke-linecap="round"/><circle r="15" fill="#F4F8FE" fill-opacity=".55" stroke="#33456B" stroke-width="4"/></g>' + (s ? text(x, y + 9 * z, s, { a: 'middle', s: 'font-size:' + 24 * z + 'px;font-weight:700;fill:#1D3566' }) : ''); };
  t.p = function (s, o) { return part(s, KP(t.now0(o))); };
  k.O3 = function (on, wait, off, now) { var o = { on: on, now: now || [], wait: wait === undefined ? 0 : wait }; if (off) o.off = off; return o; };
  // join: F = the flights (or null), D = a list of functions (j, mv), n = the number of sentences
  t.end = function (s, n, D, F) { var go = {}, j; for (j = 0; j <= n; j++) (function (j) { go[j] = function (mv) { (D || []).forEach(function (f) { f(j, mv); }); }; })(j); var d = { s: s, dy: 0, go: go }; return F ? F.out(d, n) : d; };
  t.bankG = function (x, y, rows) { return '<g class="own"><rect x="' + x + '" y="' + y + '" width="250" height="132" rx="14" fill="#3E5A8F" stroke="#24345A" stroke-width="1.600"/><rect x="' + (x + 20) + '" y="' + (y + 22) + '" width="36" height="27" rx="5" fill="#E9CF7E" stroke="#A3803F" stroke-width="1.300"/><path d="M' + (x + 20) + ',' + (y + 104) + ' h96" stroke="#9FB4DA" stroke-width="5" stroke-linecap="round" stroke-dasharray="16 9"/></g>' + (rows || ''); };
  t.fingerG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><circle cx="0" cy="0" r="14" fill="none" stroke="#4F7FCB" stroke-width="3"/><circle r="6" fill="#4F7FCB"/></g>'; };
  k.tl = t;
})();
