/* The shared parts of the film "One server has all the work". The general ones (t.ter, t.cell, t.two, t.arrow, t.flights ...) are the same as in repl-03 and repl-04.
   t.X(i), t.srv        the four servers, the same place in all steps: server 1 left, server 4 right. t.srv5 = the fifth one, below server 4
   t.CARD, t.BY         the cards with their shop and their real hash; the place of each one is calculated from them, by date, by hash, by shop
   t.cardG, t.deck      a payment card, and a set of cards that go from place to place. t.tray = one of the four boxes on the desk, t.pos = a place in its pile
   t.way, t.back        the way from the program (its middle, its top) to a server, and the answer
   t.fillG, t.hbar      a disk that fills (plum), a bar of work (blue); t.load = what one server gets of 100 new payments
   t.fnc                the editor with the function of the program
   Colours: plum = the disk, blue = the work and the explained thing, grey = old payments, red = too much work or a wrong answer, green = equal or right. */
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

  t.cmG = function (x, y, z, kind) { var c = C[kind === 'wait' ? 'bad' : kind || ''], d = '', i; for (i = 0; i < 6; i++) d += '<rect x="' + (-13 + (i % 3) * 10) + '" y="' + (8 + (i > 2 ? 10 : 0)) + '" width="6.500" height="6.500" rx="1.800" fill="#B9C6DC"/>'; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-14" y="-41" width="28" height="18" rx="2" fill="#fff" stroke="#8FA3C4" stroke-width="1.400"/><path d="M-9,-35 h18 M-9,-30 h11" stroke="#B9C6DC" stroke-width="2" stroke-linecap="round"/><rect x="-21" y="-30" width="42" height="62" rx="7" fill="#33456B"/><rect x="-15.500" y="-24" width="31" height="26" rx="3" fill="' + c[0] + '"/>' + d + (kind === 'ok' ? '<path d="M-6.500,-11 l4.500,5 l8.500,-10" fill="none" stroke="#2F7D55" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>' : kind === 'bad' ? '<path d="M-5,-16 l10,10 m0,-10 l-10,10" fill="none" stroke="#B4553F" stroke-width="3.400" stroke-linecap="round"/>' : kind === 'wait' ? '<path d="M-5,-18 H5 M-5,-4 H5 M-4,-18 L4,-4 M4,-18 L-4,-4" stroke="#B4553F" stroke-width="2.200" stroke-linecap="round"/>' : '<path d="M-9,-16 h18 M-9,-9 h11" stroke="#B9C6DC" stroke-width="3" stroke-linecap="round"/>') + '</g>'; };
  t.cm = function (x, y, z, kind, o) { return part('<rect class="hl" x="' + (x - 27 * z) + '" y="' + (y - 45 * z) + '" width="' + 54 * z + '" height="' + 82 * z + '" rx="12"/>' + t.cmG(x, y, z, kind), KP(t.now0(o))); };
  // a shop from the front: an awning, a window, a door
  t.shopG = function (x, y, z) { var i, s = '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-44" y="-36" width="88" height="66" rx="3" fill="#EEF3FA" stroke="#6E86AB" stroke-width="1.600"/><rect x="-36" y="-12" width="44" height="30" rx="2" fill="#C9D8EA" stroke="#6E86AB" stroke-width="1.300"/><rect x="16" y="-14" width="20" height="44" rx="2" fill="#8FA3C4" stroke="#4C628C" stroke-width="1.300"/><circle cx="31" cy="9" r="1.800" fill="#fff"/>'; for (i = 0; i < 6; i++) s += '<path d="M' + (-50 + i * 16.67) + ',-40 h16.670 v14 a8.300,7 0 0 1 -16.670,0 Z" fill="' + (i % 2 ? '#fff' : '#7F97C2') + '" stroke="#4C628C" stroke-width="1.200"/>'; return s + '</g>'; };
  t.clk = function (x, y, r, h, m, o, kind) { return part('<circle class="hl" cx="' + x + '" cy="' + y + '" r="' + (r + 7) + '"/>' + t.stcG(x, y, r, h, m, kind), KP(t.now0(o))); };
  // a file, a small sheet with a folded corner; its name below or in it
  t.flG = function (x, y, w, h, kind) { var c = C[kind || '']; return '<g class="own"><path d="M' + (x + 6) + ',' + y + ' H' + (x + w - 12) + ' L' + (x + w) + ',' + (y + 12) + ' V' + (y + h - 6) + ' a6,6 0 0 1 -6,6 H' + (x + 6) + ' a6,6 0 0 1 -6,-6 V' + (y + 6) + ' a6,6 0 0 1 6,-6 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.700"' + (kind === 'off' ? ' stroke-dasharray="6 5"' : '') + '/><path d="M' + (x + w - 12) + ',' + y + ' v12 h12 Z" fill="#DCE6F6" stroke="' + c[1] + '" stroke-width="1.200" stroke-linejoin="round"/></g>'; };
  t.fl = function (x, y, w, h, s, o, kind, z) { return part(t.hl(x, y, w, h) + t.flG(x, y, w, h, kind) + text(x + w / 2, y + h / 2 + 8, s, { a: 'middle', s: 'font-size:' + (z || 21) + 'px;font-weight:650;fill:' + C[kind || ''][2] }), KP(t.now0(o))); };
  t.moonG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><circle r="20" fill="#2F3F66"/><path d="M4,-12 a12.500,12.500 0 1 0 8,18 a10,10 0 0 1 -8,-18 Z" fill="#F4E9C8"/></g>'; };

  // ---- the payments of the notes: number, shop, hash of the number; the hash of each shop (brief/runs/shard-01/cards.log, 1)
  t.CARD = { 6001: [12, 59928], 6002: [42, 19201], 6003: [42, 31435], 6004: [55, 25454], 6005: [300, 20673], 6006: [42, 37306], 6007: [23, 47818], 6008: [90, 22175], 6009: [61, 14295], 6010: [15, 50372], 6011: [12, 58296], 6012: [15, 19532], 2001: [42, 53499], 2002: [23, 19362], 2003: [55, 42385], 2004: [12, 47284] };
  t.SHOP = { 12: 49674, 42: 41424, 55: 46395, 300: 38134, 23: 14185, 90: 34323, 61: 32569, 15: 39923 };
  t.NEW = [6001, 6002, 6003, 6004, 6005, 6006, 6007, 6008, 6009, 6010, 6011, 6012]; t.OLD = [2001, 2002, 2003, 2004];
  t.HOW = { date: function (n) { return n > 6000 ? 4 : 1; }, hash: function (n) { return t.CARD[n][1] % 4 + 1; }, shop: function (n) { return t.SHOP[t.CARD[n][0]] % 4 + 1; } };
  t.BY = {}; Object.keys(t.HOW).forEach(function (w) { t.BY[w] = [1, 2, 3, 4].map(function (s) { return t.NEW.filter(function (n) { return t.HOW[w](n) === s; }); }); });
  [['date', '0,0,0,12'], ['hash', '4,2,3,3'], ['shop', '3,2,3,4']].forEach(function (q) { var c = t.BY[q[0]].map(function (l) { return l.length; }).join(); if (c !== q[1]) throw new Error('cards by ' + q[0] + ': ' + c); });

  t.now0 = function (o) { return Object.assign({ now: [] }, o); };
  C.warn = ['#FBF3D9', '#D6BC6A', '#6B5417']; C.disk = ['#E8E0F2', '#84749B', '#4A3A66']; C.old = ['#E6EAF1', '#A3AEC2', '#4A5670'];
  t.DISK = '#BDB0D2'; t.WORK = '#6F9BE6'; t.HOT = '#CF6D57'; t.PALE = '#EDF1F8';
  t.X = function (i) { return 80 + (i - 1) * 285; }; t.SW = 265; t.SY = 104; t.MX = function (i) { return t.X(i) + t.SW / 2; };
  // a database server, as in repl-04. i: 1 to 4. o.h its height
  t.srvAt = function (x, y, w, h, name, o, kind, icon) { var c = { ok: ['#F4FBF7', '#3F8F5F'], bad: ['#FDF5F2', '#CF8F7C'], off: ['#F6F8FC', '#B4C0D6'] }[kind], r = '" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"'; return part(t.hl(x, y, w, h) + (c ? '<rect class="own' + r + ' fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2.200"' + (kind === 'off' ? ' stroke-dasharray="8 7"' : '') + '/>' : '<rect class="sheet' + r + '/>') + (kind === 'off' ? '<g opacity=".45">' : '<g>') + k.known(icon || 'postgres', x + 30, y + 28, 34, {}) + '</g>' + text(x + 55, y + 36, name, { s: 'font-size:22px;font-weight:650' + (kind === 'off' ? ';fill:#7C89A3' : '') }), KP(t.now0(o))); };
  t.srv = function (i, h, o, kind) { return t.srvAt(t.X(i), t.SY, t.SW, h, 'server ' + i, o, kind); };
  t.srvs = function (h, o, now) { return [1, 2, 3, 4].map(function (i) { return t.srv(i, h, Object.assign({}, o, { now: now && now[i] || [] })); }).join(''); };
  t.S5 = [935, 284];
  t.tx20 = function (x, y, s, o, c, a) { return t.tx(x, y, s, t.now0(o), { a: a || 'start', s: 'font-size:20.5px;font-weight:600;fill:' + (c || '#4A5670') }); };
  t.S = function (z, kind, w) { return { s: 'font-size:' + z + 'px;font-weight:' + (w || 650) + ';fill:' + C[kind || ''][2] }; };
  t.SM = function (z, kind, w) { return Object.assign({ a: 'middle' }, t.S(z, kind, w)); };
  t.lbl = function (x, y, s, o, kind, a) { return t.tx(x, y, s, t.now0(o), { a: a || 'middle', s: 'font-size:20.5px;font-weight:650;fill:' + (kind ? C[kind][2] : '#4A5670') }); };

  // ---- a payment card: 245 x 27, its middle at 0 0
  t.cardG = function (n, kind, day) { var c = C[kind || (n < 6000 ? 'old' : '')], q = t.CARD[n]; return '<g class="own"><rect x="-122.500" y="-13" width="245" height="27" rx="4" fill="#24345A" fill-opacity=".1"/><rect x="-122.500" y="-14" width="245" height="26.500" rx="4" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.500"/></g>' + text(-112, 6.6, n, t.S(20, kind || (n < 6000 ? 'old' : ''), 700)) + text(-50, 6.6, 'shop ' + q[0], t.S(20, kind || (n < 6000 ? 'old' : ''), 600)) + text(112, 6.6, day || (n < 6000 ? '3 Mar' : '5 Oct'), { a: 'end', s: 'font-size:20px;font-weight:500;fill:#4A5670' }); };
  // a small mark of a payment: only its number
  t.chipG = function (s, w, kind) { var c = C[kind || '']; return '<g class="own"><rect x="' + -w / 2 + '" y="-15" width="' + w + '" height="30" rx="6" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.600"/></g>' + text(0, 7, s, t.SM(20, kind)); };
  t.chip = function (x, y, s, w, o, kind) { return part('<g transform="translate(' + x + ' ' + y + ')">' + t.chipG(s, w, kind) + '</g>', KP(t.now0(o))); };
  // the boxes on the desk of Alice
  t.desk = function (o) { return part('<g class="own"><rect x="66" y="606" width="1148" height="20" rx="6" fill="#DCC8AA" stroke="#A98D66" stroke-width="1.400"/><path d="M84,613 H520 M600,618 H1180" stroke="#C9B08F" stroke-width="1.600" stroke-linecap="round"/></g>', KP(t.now0(o))); };
  t.tray = function (i, o, kind) { var x = t.X(i) - 3, w = t.SW + 6, c = { '': ['#EAD9BD', '#A98D66', '#5E4A2C'], bad: ['#F3CDBF', '#B4553F', '#7A3424'] }[kind || '']; return part('<rect class="hl" x="' + (x - 5) + '" y="562" width="' + (w + 10) + '" height="48" rx="8"/><g class="own"><path d="M' + x + ',562 h10 v8 h' + (w - 20) + ' v-8 h10 v44 h' + -w + ' Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.700" stroke-linejoin="round"/></g>' + text(x + 18, 596, 'server ' + i, { s: 'font-size:21px;font-weight:650;fill:' + c[2] }), KP(t.now0(o))); };
  t.cntr = function (i, n, o, kind) { return t.tx(t.X(i) + t.SW - 14, 596, n + (n === 1 ? ' card' : ' cards'), t.now0(o), { a: 'end', s: 'font-size:21px;font-weight:700;fill:' + (kind === 'bad' ? '#7A3424' : '#5E4A2C') }); };
  t.pos = function (i, n) { return [t.MX(i), 555 - n * 28.500]; };
  // the place of each card in its pile: way = date, hash or shop; the cards of today lie on the old ones when old = 1
  t.pile = function (way, old) { var m = {}, h = [0, 0, 0, 0]; (old ? t.OLD : []).concat(t.NEW).forEach(function (n) { var s = t.HOW[way](n); m[n] = t.pos(s, h[s - 1]++); }); return m; };
  var E = 'cubic-bezier(.45,0,.2,1)';
  // things that go from place to place. L = { name: drawing }. ST = { sentence: [places {name: [x, y]}, ms of the start, gap, ms of one way, order] }: a thing with no place is not there
  t.deck = function (id, L, ST) {
    var names = Object.keys(L), keys = Object.keys(ST).map(Number).sort(function (a, b) { return a - b; });
    return { s: names.map(function (n) { return part('<g id="' + id + n + '">' + L[n] + '</g>', { on: 0, cls: 'keep' }); }).join(''), go: function (j, mv) {
      var a = null, b = null; keys.forEach(function (q) { if (q < j) a = ST[q]; if (q === j) b = ST[q]; }); var ord = b && b[4] || names, r = 0;
      names.forEach(function (n) { var p = a && a[0][n], q = b ? b[0][n] : p, i = ord.indexOf(n); if (i < 0) i = ord.indexOf(+n);
        if (!b || !mv) { k.fly(id + n, false, [[0, q || [0, 0], q ? 1 : 0]]); return; }
        var at = (b[1] || 0) + Math.max(0, i) * (b[2] || 0), ms = b[3] || 500;
        if (!p && !q) k.fly(id + n, false, [[0, [0, 0], 0]]); else if (!p) k.fly(id + n, true, [[0, q, 0], [at, q, 0], [at + 180, q, 1]]); else if (!q) k.fly(id + n, true, [[0, p, 1], [at, p, 1], [at + 180, p, 0]]); else if (p[0] === q[0] && p[1] === q[1]) k.fly(id + n, false, [[0, q, 1]]); else k.fly(id + n, true, [[0, p, 1], [at, p, 1, E], [at + ms, q, 1]]); });
    } };
  };
  // join: F = the flights (or null), D = a list of functions (j, mv), n = the number of sentences
  t.end = function (s, n, D, F) { var go = {}, j; for (j = 0; j <= n; j++) (function (j) { go[j] = function (mv) { (D || []).forEach(function (f) { f(j, mv); }); }; })(j); var d = { s: s, dy: 0, go: go }; return F ? F.out(d, n) : d; };

  // ---- ways. px, py: the middle of the upper edge of the program; sb: the lower edge of the servers
  t.wayD = function (i, px, py, sb, x) { var mx = x || t.MX(i); return 'M' + px + ',' + py + ' C' + px + ',' + (py - (py - sb) * .62) + ' ' + mx + ',' + (sb + (py - sb) * .7) + ' ' + mx + ',' + (sb + 15); };
  t.wayB = function (i, px, py, sb, x) { var mx = x || t.MX(i); return 'M' + mx + ',' + (sb + 8) + ' C' + mx + ',' + (sb + (py - sb) * .7) + ' ' + px + ',' + (py - (py - sb) * .62) + ' ' + px + ',' + (py - 8); };
  t.way = function (i, px, py, sb, o, c, x) { var mx = x || t.MX(i); return t.arrow(t.wayD(i, px, py, sb, x), mx, sb + 8, 'u', o, c || '#8794AE'); };
  // the program: a sheet with its sign
  t.prog = function (x, y, w, h, name, o) { return part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>' + t.pg(x + 32, y + 28, 1.15, '') + text(x + 58, y + 36, name || 'the program', { s: 'font-size:22px;font-weight:650' }), KP(t.now0(o))); };
  t.java = function (q) { return q.replace(/\b(\d+)\b/g, '<tspan fill=#2AACB8#>$1</tspan>').replace(/\b(int|long|return)\b/g, '<tspan fill=#CF8E6D#>$1</tspan>').replace(/\b(serverFor|getMonthValue|hash|get)\b(?=\()/g, '<tspan fill=#56A8F5#>$1</tspan>').replace(/fill=(#\w+)#>/g, 'fill="$1">'); };
  // the editor: lines = [[text, options, kind]]
  t.fnc = function (x, y, w, lines, o, H) { H = H || 29; return W.ide(x, y, w, 62 + lines.length * H, 'the program', o, '') + lines.map(function (l, i) { return l ? W.src(x + 12, y + 70 + (l[3] === undefined ? i : l[3]) * H, w - 24, (l[3] === undefined ? i : l[3]) + 1, t.java(l[0]), l[1] || o, l[2]) : ''; }).join(''); };

  // ---- a disk that fills: fly the id from y = h * (1 - share). t.fillAt(share, h) is this place
  t.fillG = function (id, x, y, w, h, c) { return '<g class="own"><clipPath id="' + id + 'c"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9"/></clipPath><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9" fill="#F6F8FC"/><g clip-path="url(#' + id + 'c)"><g id="' + id + '"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="' + (c || t.DISK) + '"/><rect x="' + x + '" y="' + y + '" width="' + w + '" height="4" fill="#fff" fill-opacity=".5"/></g></g><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9" fill="none" stroke="#5A6884" stroke-width="2.200"/>' + [.25, .5, .75].map(function (q) { return '<path d="M' + x + ',' + (y + h * q) + ' h12" stroke="#5A6884" stroke-width="1.600"/>'; }).join('') + '</g>'; };
  t.fillAt = function (share, h) { return [0, h * (1 - share)]; };
  // a flat bar: share of its track; its words stand on the track
  t.hbar = function (x, y, w, h, share, s, o, c, tc) { return part(t.hl(x, y, w, h) + '<g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="6" fill="' + t.PALE + '" stroke="#B9C6DC" stroke-width="1.300"/>' + (share ? '<rect x="' + x + '" y="' + y + '" width="' + Math.max(6, w * Math.min(1, share)) + '" height="' + h + '" rx="6" fill="' + (c || t.WORK) + '"/>' : '') + '</g>' + (s ? text(x + w / 2, y + h / 2 + 7.2, s, { a: 'middle', s: 'font-size:20px;font-weight:650;fill:' + (tc || '#22304F') }) : ''), KP(t.now0(o))); };
  // what a server gets of 100 new payments: the number, and its bar on one scale (full = 50, or all for 100)
  t.load = function (i, v, o, kind, y, max) { var x = t.X(i), Y = y || t.SY + 48, n = +v, mx = max || 50; return part('<rect class="hl" x="' + (x + 8) + '" y="' + (Y - 2) + '" width="' + (t.SW - 16) + '" height="76" rx="10"/>' + text(x + 18, Y + 32, v, { s: 'font-size:31px;font-weight:700;fill:' + (kind ? C[kind][2] : '#22304F') }) + text(x + t.SW - 16, Y + 31, 'of 100 new', { a: 'end', s: 'font-size:20px;font-weight:500;fill:#4A5670' }) + '<g class="own"><rect x="' + (x + 16) + '" y="' + (Y + 44) + '" width="' + (t.SW - 32) + '" height="22" rx="6" fill="' + t.PALE + '" stroke="#B9C6DC" stroke-width="1.200"/>' + (n ? '<rect x="' + (x + 16) + '" y="' + (Y + 44) + '" width="' + (t.SW - 32) * Math.min(1, n / mx) + '" height="22" rx="6" fill="' + (kind === 'bad' ? t.HOT : t.WORK) + '"/>' : '') + '</g>', KP(t.now0(o))); };
  // a graph with four bars
  t.gr = function (x, y, w, h, title, max, o) {
    var bw = w / 4 * .52, cx = function (i) { return x + 24 + (w - 48) * (i - .5) / 4; }, by = y + h - 46, H = h - 140;
    return { s: part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14"/>' + text(x + 24, y + 38, title, B) + '<path class="own" d="M' + (x + 24) + ',' + by + ' H' + (x + w - 24) + '" stroke="#8794AE" stroke-width="2" stroke-linecap="round"/>' + [1, 2, 3, 4].map(function (i) { return text(cx(i), by + 30, 'server ' + i, { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }); }).join(''), KP(t.now0(o))),
      bar: function (i, v, s, o2, c, tc) { var g = Math.max(v ? 3 : 0, H * v / max); return part('<rect class="hl" x="' + (cx(i) - bw / 2 - 6) + '" y="' + (by - g - 42) + '" width="' + (bw + 12) + '" height="' + (g + 46) + '" rx="10"/><g class="own"><path d="M' + (cx(i) - bw / 2) + ',' + by + ' v' + -g + ' h' + bw + ' v' + g + ' Z" fill="' + (c || t.WORK) + '"/></g>' + text(cx(i), by - g - 12, s, { a: 'middle', s: 'font-size:25px;font-weight:700;fill:' + (tc || '#22304F') }), KP(t.now0(o2))); } };
  };
  // scissors, open, they cut to the right; a magnifying glass; a bank card; an invoice; a finger
  t.cutG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-6,-3 L26,9 M-6,3 L26,-9" stroke="#5A6884" stroke-width="4" stroke-linecap="round"/><circle cx="0" cy="0" r="2.200" fill="#fff" stroke="#33405E" stroke-width="1.400"/><circle cx="-14" cy="-8" r="7" fill="none" stroke="#B4553F" stroke-width="4"/><circle cx="-14" cy="8" r="7" fill="none" stroke="#B4553F" stroke-width="4"/></g>'; };
  t.lensG = function (x, y, z, s) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M11,11 L24,24" stroke="#33456B" stroke-width="7" stroke-linecap="round"/><circle r="15" fill="#F4F8FE" fill-opacity=".55" stroke="#33456B" stroke-width="4"/></g>' + (s ? text(x, y + 9 * z, s, { a: 'middle', s: 'font-size:' + 24 * z + 'px;font-weight:700;fill:#1D3566' }) : ''); };
  t.bankG = function (x, y, rows) { return '<g class="own"><rect x="' + x + '" y="' + y + '" width="250" height="132" rx="14" fill="#3E5A8F" stroke="#24345A" stroke-width="1.600"/><rect x="' + (x + 20) + '" y="' + (y + 22) + '" width="36" height="27" rx="5" fill="#E9CF7E" stroke="#A3803F" stroke-width="1.300"/><path d="M' + (x + 20) + ',' + (y + 104) + ' h96" stroke="#9FB4DA" stroke-width="5" stroke-linecap="round" stroke-dasharray="16 9"/></g>' + (rows || ''); };
  t.fingerG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><circle cx="0" cy="0" r="14" fill="none" stroke="#4F7FCB" stroke-width="3"/><circle r="6" fill="#4F7FCB"/></g>'; };
  // one month as a small table
  t.monG = function (x, y, s, kind) { return t.box(x, y, 78, 32, kind || 'old', 5) + text(x + 39, y + 23, s, { a: 'middle', s: 'font-size:20px;font-weight:650;fill:' + C[kind || 'old'][2] }); };
  t.MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  t.moon = function (x, y, z, o) { return part(t.moonG(x, y, z), KP(t.now0(o))); };
  t.p = function (s, o) { return part(s, KP(t.now0(o))); };
  k.O3 = function (on, wait, off, now) { var o = { on: on, now: now || [], wait: wait === undefined ? 0 : wait }; if (off) o.off = off; return o; };
  k.tl = t;
})();
