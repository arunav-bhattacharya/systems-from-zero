/* Step 1, the opening in three parts: Henry in his bookshop, his app with a wheel for three seconds, and behind the scene one very long, straight shelf with thin books. A small person with a lamp walks along it and looks at each book.
   One book far at the right is the payment. At the title the list is sorted, so the book stands at 42 of 100; three signs stand one behind the other, and a green line leads over them to it. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  // the red comes at the moment when the lamp has passed: the curve of its way, turned around
  var IO = function (f) { var b = function (u, p, q) { return 3 * (1 - u) * (1 - u) * u * p + 3 * (1 - u) * u * u * q + u * u * u; }, u = 0; while (u < 1 && b(u, EY[1], EY[3]) < f) u += .01; return b(u, EY[0], EY[2]); }, EY = (/bezier\(([^)]+)\)/.exec(t.IO) || [0, '.45,0,.2,1'])[1].split(',').map(Number);
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, num = function (id, s) { return T.g(id, T.row(x + 16, y + 30, 56, s, 29, { b: 2 })); }, res = function (id, a, e) { return T.g(id, T.svg(T.box(x, y + 116, w, 92, 14, '#DDF0E5', 1.2, '#79AF8E')) + T.t(x + 16, y + 127, a, 20.5, { c: '#1F5F40' }) + T.t(x + 16, y + 155, e, 32, { b: 2, c: '#1F5F40' })); };
    return T.t(x, y, 'Payment number', 20.5, { c: T.MUT }) + T.svg(T.box(x, y + 30, w, 56, 12, '#fff', 2, T.BLUE)) + num('n1', '4242424') + num('n2', '6180340')
      + T.g('fd', T.t(x, y + 224, 'In the first days: quick', 21, { c: T.MUT, w: w, al: 'center' })) + T.g('em', T.t(x, y + 120, 'Type a number', 21, { c: T.MUT, w: w, al: 'center' })) + T.g('wa', T.t(x, y + 196, 'Searching ...', 21, { c: T.MUT, w: w, al: 'center' })) + T.g('rw', T.ring('rg', x + w / 2, y + 152, 29)) + res('r1', 'Found after 3 s', '€53.24') + res('r2', 'Found after 3 s', '€28.40');
  };
  var N = 88, P = 4.86, HOT = 75, GR = 37, SEG = 11;
  var panel = function (B, T) {
    var d = T.d, x = B.x + 10, w = N * P + 3, sy = B.y + 446, i, s = '', bk = function (a, b, c, st) { return d.many(b - a, function (q) { var j = a + q, h = 122 + (j * 7) % 5 * 2.4; return T.box(x + 2 + j * P, sy - h, P - 1, h, 1, c, .8, st); }); };
    var hot = function (id, at, c, st) { return T.g(id, T.svg(T.box(x + at * P, sy - 142, 9, 142, 1.5, c, 1.3, st))); }, sign = function (id, X, Y, W, a, pole) { return T.g(id, T.svg(d.line('M' + pole + ' ' + (Y + 40) + 'V' + (sy - 134), '#8A97B0', 3) + T.box(X, Y, W, 44, 7, '#2C4273', 0)) + T.row(X, Y, 44, a, 21, { b: 2, c: '#fff', w: W, al: 'center' }), X + W / 2, Y + 24); };
    s += T.top('h1', '', 'Where is the row?') + T.top('h2', '', 'It looks at each row', T.CLAY) + T.top('h3', '', 'A sorted list') + T.top('h4', '', 'Signs lead to the row');
    // the shelf: two posts, its board, the thin books
    s += T.svg(T.box(x + 6, sy + 14, 12, 150, 2, d.c.blue, 1.3) + T.box(x + w - 14, sy + 14, 12, 150, 2, d.c.blue, 1.3) + T.box(x - 4, sy, w + 10, 16, 4, d.c.mid, 1.5) + bk(0, N, '#EEF3FB', '#9DB0D0'));
    for (i = 0; i < SEG; i++) s += T.g('c' + i, T.svg(bk(i * 8, i * 8 + 8, '#F2C9BC', '#C07F6E')));
    s += hot('b0', HOT, '#B24A31', '#7E2F1C') + hot('b1', GR, '#2F7D55', '#1F5F40') + T.g('ro', T.t(x, sy + 24, '10,000,000 rows', 21, { c: T.MUT, w: w, al: 'center' }));
    // the person with the lamp, and the light on the books
    var px = x + 36, py = sy + 176;
    s += T.g('pe', T.svg('<path d="M' + (px + 24) + ' ' + (py - 92) + 'L' + (px + 2) + ' ' + (sy - 120) + 'H' + (px + 46) + 'Z" fill="#F6E3A6" fill-opacity=".5"/>' + d.shape('M' + (px - 15) + ' ' + py + 'v-46a15 17 0 0 1 30 0v46h-12v-26h-6v26Z', '#4F6C9E', 1.3) + d.line('M' + (px + 10) + ' ' + (py - 50) + 'L' + (px + 24) + ' ' + (py - 74), '#4F6C9E', 7) + d.disc(px, py - 76, 12, '#8A5A3E', 1.2) + d.shape('M' + (px - 12) + ' ' + (py - 78) + 'a12 12 0 0 1 24 0q-12 -8 -24 0Z', '#C9CCD2', 1) + d.disc(px + 24, py - 85, 8, '#F4CF6B', 1.3)));
    // the three signs, one behind the other
    var bx = x + GR * P + 4.5;
    s += sign('s1', x, B.y + 98, 160, '0 to 9 million', x + 60) + sign('s2', x + 250, B.y + 152, 126, '4 million', x + 346) + sign('s3', bx - 63, B.y + 208, 126, '4,242,000', bx);
    var g = T.d.c.ok, gl = function (id, D, ex, ey) { return T.g(id, T.svg(d.line(D, g, 4) + d.line('M' + (ex - 7) + ' ' + (ey - 8) + 'L' + ex + ' ' + ey + 'L' + (ex + 7) + ' ' + (ey - 8), g, 4))); };
    s += gl('g1', 'M' + (x + 164) + ' ' + (B.y + 120) + 'H' + (x + 313) + 'V' + (B.y + 147), x + 313, B.y + 147) + T.g('g2', T.svg(d.line('M' + (x + 300) + ' ' + (B.y + 200) + 'V' + (B.y + 230) + 'H' + (bx + 69), g, 4) + d.line('M' + (bx + 77) + ' ' + (B.y + 223) + 'L' + (bx + 69) + ' ' + (B.y + 230) + 'L' + (bx + 77) + ' ' + (B.y + 237), g, 4))) + gl('g3', 'M' + bx + ' ' + (B.y + 256) + 'V' + (sy - 149), bx, sy - 149);
    return s;
  };
  sc = k.scr({ id: 'h1', open: 1, pair: 'cu12-books', clean: 1, tag: 'Henry, owner of a bookshop', app: 'Fernpay', field: false, sad: [3, '@needs'], three: [5, '@lie'], off: [6, '@topic'], ray: [1, '@henry'],
    cue: { want: ['The payment at once', [2, '@types']], got: ['3 seconds, each time', [3, '@three']] }, body: body, panel: panel });
  sc.play('em', {}, [[2, '@types', { o: 0 }, 160]]); sc.play('n1', { o: 0 }, [[2, '@number', { o: 1 }, 200], [3, '@next', { o: 0 }, 120, 120]]); sc.play('n2', { o: 0 }, [[3, '@next', { o: 1 }, 200, -60]]);
  sc.turn('rg', [[2, '@answer', 3], [3, '@it', 3]]); ['rw', 'wa'].forEach(function (q) { sc.play(q, { o: 0 }, [[2, '@answer', { o: 1 }, 200], [3, '@he', { o: 0 }, 100, 120], [3, '@it', { o: 1 }, 200], [4, '@answer', { o: 0 }, 160]]); });
  sc.play('r1', { o: 0 }, [[3, '@he', { o: 1 }, 200], [3, '@next', { o: 0 }, 160, 100]]); sc.play('r2', { o: 0 }, [[4, '@answer', { o: 1 }, 200]]);
  sc.play('fd', { o: 0 }, [[4, '@quick', { o: 1 }, 200]]);
  sc.play('h1', {}, [[5, '@reads', { o: 0 }, 160, 100]]); sc.play('h2', { o: 0 }, [[5, '@reads', { o: 1 }, 220, -60], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60], [7, '@signs', { o: 0 }, 160, 100]]); sc.play('h4', { o: 0 }, [[7, '@signs', { o: 1 }, 220, -60]]);
  for (var i = 0; i < SEG; i++) sc.play('c' + i, { o: 0 }, [[5, '@reads', { o: 1 }, 120, -Math.round(2750 * IO(Math.min(1, Math.max(0, (i * 8 + 5) * P - 50) / 338)))], [6, '@topic', { o: 0 }, 220]]);
  sc.play('pe', {}, [[5, '@reads', { x: 338 }, 2750, 0], [6, '@topic', { o: 0 }, 200]]);
  sc.play('b0', {}, [[6, '@topic', { o: 0 }, 200]]); sc.play('b1', { o: 0 }, [[6, '@topic', { o: 1 }, 220]]);
  sc.play('s1', { o: 0 }, [[7, '@signs', { o: 1 }, 220]]); sc.play('s2', { o: 0 }, [[7, '@signs', { o: 1 }, 220, -260]]); sc.play('s3', { o: 0 }, [[7, '@signs', { o: 1 }, 220, -520]]);
  sc.play('g1', { o: 0 }, [[7, '@lead', { o: 1 }, 200]]); sc.play('g2', { o: 0 }, [[7, '@lead', { o: 1 }, 200, -220]]); sc.play('g3', { o: 0 }, [[7, '@lead', { o: 1 }, 200, -440]]);
  S[1] = function () {
    var go = sc.all(8);
    return { bare: 1, go: go, s: t.light() + sc.html + t.name(84, 86, ['One payment in', 'ten million rows'], ['The tree', 'inside an index'], { on: 6, wait: '@topic+800' }, '@topic', 68) + t.promise(92, 446, [['Build a search tree', '@build'], ['Count the looks', '@count']], 8) };
  };
})();
