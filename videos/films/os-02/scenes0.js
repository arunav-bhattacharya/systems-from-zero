/* Step 1, the opening in three parts: Grace at her desk, her laptop with a green release and three missing orders, and behind the scene a house with a speaking tube: Docker at the top, a doorman in the middle, the shop in the cellar.
   Below the doorman a red cork is in the tube. At the title the cork is out, the words arrive, and three papers have a green tick. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 4, w = b.w, row = function (id, Y, a, res, bad) { return T.g(id, T.svg(T.box(x, Y, w, 88, 14, bad ? '#F8E4DC' : '#DDF0E5', 1.2)) + T.t(x + 16, Y + 12, a, 20.5, { c: T.MUT }) + T.t(x + 16, Y + 42, res, 26, { b: 2, c: bad ? T.CLAY : '#1F5F40' })); };
    return row('r1', y, 'The release', 'Green', 0) + row('r2', y + 98, 'Three customers paid', 'No photo book', 1) + row('r3', y + 196, 'At each release', '2 or 3 of 1,000', 1);
  };
  var panel = function (B, T) {
    var d = T.d, cx = B.x + B.w / 2, x = cx - 160, y = B.y + 78, s = '', H = 168, i;
    s += T.top('h1', '', 'Please stop') + T.top('h2', '', 'Nobody hears it', T.CLAY) + T.top('h3', '', 'It arrives');
    // the house: three floors and a tube
    s += T.svg(T.box(x, y, 320, 3 * H, 10, '#F3F6FB', 1.8) + d.line('M' + x + ' ' + (y + H) + 'h320M' + x + ' ' + (y + 2 * H) + 'h320', '#9AA7BF', 3) + d.line('M' + (cx + 104) + ' ' + (y + 34) + 'V' + (y + 2 * H + 74), '#B9C6DC', 16) + d.line('M' + (cx + 104) + ' ' + (y + 34) + 'h-22M' + (cx + 104) + ' ' + (y + 2 * H + 74) + 'h-22', '#B9C6DC', 16));
    s += T.t(x + 16, y + 12, 'Docker', 22, { b: 2 }) + T.t(x + 16, y + H + 12, 'Start script', 22, { b: 2 }) + T.t(x + 16, y + 2 * H + 12, 'The shop', 22, { b: 2 });
    var fig = function (X, Y, c) { return d.disc(X, Y - 46, 15, c, 1.4) + d.shape('M' + (X - 27) + ' ' + Y + 'v-9a27 24 0 0 1 54 0v9z', c, 1.4); };
    s += T.svg(fig(x + 74, y + H - 14, d.c.deep) + fig(x + 74, y + 2 * H - 14, d.c.mid) + fig(x + 74, y + 3 * H - 14, d.c.deep));
    s += T.g('say', T.svg(T.box(x + 112, y + 62, 140, 44, 9, d.c.green, 1.3)) + T.row(x + 112, y + 62, 44, '“Please stop”', 20.2, { b: 2, w: 140, al: 'center' }));
    s += T.g('say2', T.svg(T.box(x + 112, y + 2 * H + 84, 140, 44, 9, d.c.green, 1.3)) + T.row(x + 112, y + 2 * H + 84, 44, '“Please stop”', 20.2, { b: 2, w: 140, al: 'center' }));
    // the cork under the doorman
    s += T.g('cork', T.svg(d.shape('M' + (cx + 88) + ' ' + (y + 2 * H - 46) + 'h32l-4 30h-24z', d.c.red, 1.6)));
    // three papers
    [0, 1, 2].forEach(function (n) { var X = x + 14 + n * 44, Y = y + 3 * H + 14; s += T.g('p' + n, T.svg(T.box(X, Y, 36, 44, 4, '#F8E4DC', 1.4) + d.line('M' + (X + 8) + ' ' + (Y + 14) + 'h20M' + (X + 8) + ' ' + (Y + 24) + 'h20', d.c.red, 2))); s += T.g('q' + n, T.svg(T.box(X, Y, 36, 44, 4, '#DDF0E5', 1.4) + T.tick(X + 18, Y + 22, 10))); });
    s += T.g('lo', T.row(x + 156, y + 3 * H + 14, 44, '3 orders', 22, { b: 2, c: T.CLAY })) + T.g('sa', T.row(x + 156, y + 3 * H + 14, 44, '3 orders saved', 22, { b: 2, c: '#1F5F40' }));
    return s;
  };
  sc = k.scr({ id: 'g1', open: 1, pair: 'grace-office', clean: 1, title: 'Snapbook', tag: 'Grace, developer', sad: [2, '@paid'], three: [4, '@release'], off: [6, '@topic'], ray: [1, '@grace'], x: 540, wide: 326, panelWidth: 352,
    cue: { want: ['All orders saved', [2, '@paid']], got: ['Three orders lost', [2, '@paid']] }, body: body, panel: panel });
  [['r1', 2, '@green'], ['r2', 2, '@paid'], ['r3', 3, '@each'], ['say', 4, '@please']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@not', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@not', { o: 1 }, 260, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('cork', { o: 0 }, [[5, '@sits', { o: 1 }, 220], [6, '@topic', { x: 46, o: 0 }, 320]]); sc.play('say2', { o: 0 }, [[6, '@topic', { o: 1 }, 260, 200]]);
  sc.play('lo', {}, [[6, '@topic', { o: 0 }, 160]]); sc.play('sa', { o: 0 }, [[6, '@topic', { o: 1 }, 220, 120]]);
  [0, 1, 2].forEach(function (n) { sc.play('p' + n, {}, [[6, '@topic', { o: 0 }, 160, 100 + n * 90]]); sc.play('q' + n, { o: 0 }, [[6, '@topic', { o: 1 }, 200, 100 + n * 90]]); });
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Processes', 'and signals'], ['How a program starts,', 'and how it stops'], { on: 6, wait: '@processes' }, '@processes', 78) + t.promise(92, 446, [['Read who started a program', '@read'], ['Stop it with no loss', '@stop']], 7) };
  };
})();
