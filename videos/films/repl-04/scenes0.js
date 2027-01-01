/* Step 1, the opening in three parts: Mia in the sofa corner of the office, her editor for SQL with two lines and only the first one marked, and behind the scene a vase on a table before a mirror.
   The vase falls, and in the mirror it lies broken in the same moment, red. At the title, an open photo album lies below the mirror: in its photo, the vase is whole, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, K = T.kw, s = '', code = function (a) { return T.mono(a); }, c = '#9FE0B4';
    s += T.time('tm', b, '14:31', { dark: 1 });
    s += T.g('sel', T.svg(T.box(x - 8, y + 2, w + 16, 38, 6, '#2C5AA8', 0)));
    s += T.row(x, y + 4, 34, code('<span style="color:' + c + '">DELETE FROM</span> bank_accounts'), 20.5, { c: '#E9EBEE' }) + T.row(x, y + 44, 34, code('<span style="color:' + c + '">WHERE</span> shop_id = 7;'), 20.5, { c: '#E9EBEE' });
    s += T.btn('run', x, y + 100, 150, 'Run') + T.tap('tp', x + 112, y + 126);
    s += T.card2('del', x, y + 170, w, 'main database', 'DELETE 40000', 'bad');
    s += T.card2('cp', x, y + 262, w, 'the copy: accounts', '0', 'bad');
    return s + T.card2('six', x, y + 354, w, 'at 18:00', 'money to each shop', '');
  };
  var vaseD = function (d, x, y, z, kind) { var c = { ok: ['#CFE8DF', '#2F7D55'], bad: ['#F6D5CB', '#B24A31'] }[kind] || ['#BFD0EE', '#24345A']; return '<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M-8,-40 q3,4 2,10 q-11,7 -7,20 q3,10 13,10 q10,0 13,-10 q4,-13 -7,-20 q-1,-6 2,-10 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="' + 1.7 / z + '" stroke-linejoin="round"/><path d="M-8,-40 h16" stroke="' + c[1] + '" stroke-width="' + 1.7 / z + '" stroke-linecap="round"/></g>'; };
  var bitsD = function (x, y, z, calm) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')">' + ['M-26,0 l5,-9 l9,9 Z', 'M-13,2 l10,-7 l4,7 Z', 'M2,0 l6,-10 l6,10 Z', 'M17,2 l4,-8 l8,8 Z', 'M-5,-7 l6,-8 l4,8 Z'].map(function (q) { return '<path d="' + q + '" fill="' + (calm ? '#DCE6F6' : '#F6D5CB') + '" stroke="' + (calm ? '#8794AE' : '#B24A31') + '" stroke-width="1.300" stroke-linejoin="round"/>'; }).join('') + '</g>'; };
  // the large mirror with its table, seen from the front. mx = the middle, the real table stands left of the middle, its picture is smaller and a little higher
  var panel = function (B, T) {
    var d = T.d, x = B.x + 14, w = B.w - 28, y = B.y + 92, s = '', C = d.c, fl = y + 322, tb = function (cx, top, hw, h, o) { return T.box(cx - hw, top, 2 * hw, 9, 2, C.mid, o || 1.6) + d.line('M' + (cx - hw + 12) + ' ' + (top + 9) + 'v' + h + 'M' + (cx + hw - 12) + ' ' + (top + 9) + 'v' + h, '#24345A', 3); };
    s += T.top('h1', '', 'A vase, and a mirror') + T.top('h2', '', 'Broken in both', T.CLAY) + T.top('h3', '', 'The photo has it');
    s += T.svg(T.box(x + 92, y, w - 92, 300, 10, C.mid, 1.8) + T.box(x + 104, y + 12, w - 116, 276, 4, '#F4F7FC', 1.4) + d.line('M' + (x + w - 60) + ' ' + (y + 66) + 'l-34 46M' + (x + w - 34) + ' ' + (y + 70) + 'l-52 70', '#BFD0EE', 3) + d.line('M' + (x + 105) + ' ' + (y + 226) + 'H' + (x + w - 13), '#BFD0EE', 1.6) + d.line('M' + x + ' ' + fl + 'H' + (x + w), '#24345A', 2));
    s += T.svg(tb(x + 236, y + 168, 52, 56, 1.3)) + T.g('m0', T.svg(vaseD(d, x + 252, y + 168, 1.25)), x + 252, y + 150) + T.g('m1', T.svg(bitsD(x + 292, y + 250, .95))) + T.g('m2', T.svg(bitsD(x + 292, y + 250, .95, 1)));
    s += T.svg(tb(x + 78, y + 222, 72, 91)) + T.g('v0', T.svg(vaseD(d, x + 100, y + 222, 1.75)), x + 100, y + 190) + T.g('v1', T.svg(bitsD(x + 184, fl - 4, 1.35))) + T.g('v2', T.svg(bitsD(x + 184, fl - 4, 1.35, 1)));
    s += T.g('n1', T.row(x + 104, y + 20, 30, 'the mirror', 21, { b: 2, c: T.MUT, w: w - 116, al: 'center' }));
    // the album, open, below the mirror
    var ay = fl + 22, ah = 172, m = x + w / 2, al = T.box(x + 8, ay, w - 16, ah, 8, C.deep, 1.8) + T.box(x + 18, ay + 9, w / 2 - 18, ah - 18, 3, '#fff', 1.3) + T.box(m, ay + 9, w / 2 - 18, ah - 18, 3, '#fff', 1.3);
    [0, 1].forEach(function (i) { al += T.box(x + 36, ay + 26 + i * 66, 54, 46, 3, C.pale, 1.1) + T.box(x + 104, ay + 26 + i * 66, 54, 46, 3, C.pale, 1.1); });
    al += T.box(m + 22, ay + 22, w / 2 - 62, ah - 62, 3, '#F4FBF7', 3, '#2F7D55') + tb(m + w / 4 - 9, ay + 104, 42, 18, 1.2) + vaseD(d, m + w / 4 - 9, ay + 104, 1.3, 'ok');
    return s + T.g('al', T.svg(al) + T.row(m + 10, ay + ah - 38, 28, 'yesterday', 21, { b: 2, c: '#1F5F40', w: w / 2 - 38, al: 'center' }));
  };
  sc = k.scr({ id: 'm1', open: 1, pair: 'mia-office', clean: 1, dark: 1, title: 'SQL editor', tag: 'Mia, developer', sad: [3, '@gone'], three: [5, '@they'], off: [7, '@video'], ray: [1, '@mia'], x: 440, wide: 358, panelWidth: 364, shift: { x: 120 }, big: { x: 0 },
    cue: { want: ['40,000 bank accounts', [3, '@forty']], got: ['Two empty tables', [5, '@empty']] }, body: body, panel: panel });
  sc.play('sel', { o: 0 }, [[2, '@only', { o: 1 }, 220, 100]]);
  sc.play('tp', { s: 1.6, o: 0 }, [[2, '@first', { s: 1, o: 1 }, 200, 60], [2, '@first', { s: 1.5, o: 0 }, 240, -360]]);
  sc.play('del', { o: 0 }, [[3, '@forty', { o: 1 }, 220]]); sc.play('cp', { o: 0 }, [[5, '@empty', { o: 1 }, 200]]); sc.play('six', { o: 0 }, [[6, '@six', { o: 1 }, 220]]);
  ['v0', 'm0'].forEach(function (q) { var a = q === 'v0'; sc.play(q, {}, [[5, '@empty', { x: a ? 52 : 28, y: 6 }, 160, 120], [5, '@empty', { x: a ? 74 : 40, y: a ? 92 : 62, o: 0 }, 260, -50]]); });
  ['v1', 'm1'].forEach(function (q) { sc.play(q, { o: 0 }, [[5, '@empty', { o: 1 }, 100, -260], [7, '@video', { o: 0 }, 160]]); });
  ['v2', 'm2'].forEach(function (q) { sc.play(q, { o: 0 }, [[7, '@video', { o: 1 }, 160]]); });
  sc.play('h1', {}, [[5, '@empty', { o: 0 }, 160, 60]]); sc.play('h2', { o: 0 }, [[5, '@empty', { o: 1 }, 220, -140], [7, '@video', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[7, '@video', { o: 1 }, 10, 60]]);
  sc.play('al', { x: 90, o: 0 }, [[7, '@bring', { x: 0, o: 1 }, 420]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.says(508, 84, ['No panic,', 'we have a copy!'], { on: 4, off: '5@they', wait: '@panic' }, { kind: 'you', size: 28, tail: 30 }) + t.name(84, 86, ['A copy is', 'not a backup'], ['The copy makes each mistake too.', 'A backup brings the rows back.'], { on: 7, wait: '@video+800' }, '@video+1000', 84) + t.promise(92, 446, [['Bring a table back', '@bring'], ['To the second before a mistake', '@second']], 7) };
  };
})();
