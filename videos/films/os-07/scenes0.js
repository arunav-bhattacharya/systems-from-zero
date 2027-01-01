/* Step 1, the opening in three parts: Zoe at home at night, her laptop with a job that is gone, and behind the scene a lift with a limit of 1,000 kg and four people.
   The sign and the largest person are red. At the title the largest one takes a second lift, and both signs are green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 4, w = b.w, row = function (id, Y, a, res, bad) { return T.g(id, T.svg(T.box(x, Y, w, 88, 14, bad ? '#F8E4DC' : '#DDF0E5', 1.2)) + T.t(x + 16, Y + 12, a, 20.5, { c: T.MUT }) + T.t(x + 16, Y + 42, res, 26, { b: 2, c: bad ? T.CLAY : '#1F5F40' })); };
    return row('r1', y, 'Poster of today', 'Starts at 2:00', 0) + row('r2', y + 98, 'The job', 'Gone, no error', 1) + row('r3', y + 196, 'The only trace', '137', 1);
  };
  var panel = function (B, T) {
    var d = T.d, cx = B.x + B.w / 2, x = cx - 150, y = B.y + 100, s = '', W = 300, H = 440;
    s += T.top('h1', '', 'A promise') + T.top('h2', '', 'The limit is full', T.CLAY) + T.top('h3', '', 'Enough room');
    var fig = function (X, Y, c, z) { return d.disc(X, Y - 62 * z, 20 * z, c, 1.4) + d.shape('M' + (X - 36 * z) + ' ' + Y + 'v-10a36 32 0 0 1 ' + 72 * z + ' 0v10z', c, 1.4); };
    var lift = function (X, w, h, yy) { return T.box(X, yy, w, h, 10, '#F3F6FB', 1.8) + d.line('M' + (X + 12) + ' ' + (yy + 62) + 'V' + (yy + h - 4) + 'M' + (X + w - 12) + ' ' + (yy + 62) + 'V' + (yy + h - 4), '#9AA7BF', 3); };
    s += T.g('one', T.svg(lift(x, W, H, y)));
    s += T.g('sg', T.svg(T.box(x + 70, y + 12, 160, 42, 8, d.c.green, 1.3)) + T.row(x + 70, y + 12, 42, '1,000 kg', 21, { b: 2, w: 160, al: 'center' }));
    s += T.g('sr', T.svg(T.box(x + 70, y + 12, 160, 42, 8, '#F8E4DC', 1.3)) + T.row(x + 70, y + 12, 42, '1,000 kg', 21, { b: 2, w: 160, al: 'center', c: T.CLAY }));
    s += T.g('people', T.svg(fig(x + 70, y + 200, d.c.mid, .9) + fig(x + 220, y + 200, d.c.deep, .9) + fig(x + 64, y + H - 30, d.c.deep, .9)));
    s += T.g('big', T.svg(fig(x + 196, y + H - 30, d.c.deep, 1.9))) + T.g('bigr', T.svg(fig(x + 196, y + H - 30, d.c.red, 1.9)));
    // the second part of the picture: two lifts
    s += T.g('two', T.svg(lift(x - 14, 154, H, y) + lift(x + 160, 154, H, y) + T.box(x + 2, y + 12, 122, 42, 8, d.c.green, 1.3) + T.box(x + 176, y + 12, 122, 42, 8, d.c.green, 1.3) + fig(x + 63, y + 170, d.c.mid, .8) + fig(x + 63, y + 290, d.c.deep, .8) + fig(x + 63, y + H - 30, d.c.deep, .8) + fig(x + 237, y + H - 30, d.c.deep, 1.5)) + T.row(x + 2, y + 12, 42, '1,000 kg', 20, { b: 2, w: 122, al: 'center' }) + T.row(x + 176, y + 12, 42, '1,000 kg', 20, { b: 2, w: 122, al: 'center' }));
    return s;
  };
  sc = k.scr({ id: 'g1', open: 1, pair: 'zoe-night', clean: 1, title: 'Snapbook, 2:10 at night', tag: 'Zoe, developer', sad: [2, '@gone'], three: [4, '@job'], off: [6, '@topic'], ray: [1, '@zoe'], x: 566, wide: 326, panelWidth: 352,
    cue: { want: ['Poster is ready', [2, '@poster']], got: ['Gone, no message', [2, '@error']] }, body: body, panel: panel });
  [['r1', 1, '@poster'], ['r2', 2, '@gone'], ['r3', 3, '@trace']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@limit', { o: 0 }, 160, -60]]); sc.play('h2', { o: 0 }, [[5, '@limit', { o: 1 }, 260, 40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('sg', {}, [[5, '@limit', { o: 0 }, 200]]); sc.play('sr', { o: 0 }, [[5, '@limit', { o: 1 }, 200], [6, '@topic', { o: 0 }, 200]]);
  sc.play('big', {}, [[5, '@largest', { o: 0 }, 200]]); sc.play('bigr', { o: 0 }, [[5, '@largest', { o: 1 }, 200], [6, '@topic', { o: 0 }, 200]]);
  sc.play('one', {}, [[6, '@topic', { o: 0 }, 200]]); sc.play('people', {}, [[6, '@topic', { o: 0 }, 200]]); sc.play('two', { o: 0 }, [[6, '@topic', { o: 1 }, 260, 160]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Promises', 'of memory'], ['How a computer makes them,', 'and how it breaks them'], { on: 6, wait: '@promises' }, '@promises', 78) + t.promise(92, 446, [['Read the number 137', '@read'], ['Say who must leave', '@leave']], 7) };
  };
})();
