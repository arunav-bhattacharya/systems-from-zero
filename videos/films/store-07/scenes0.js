/* Step 1, the opening in three parts: Grace at her desk, her laptop with the statement of a shop and a wheel for nearly three seconds, and behind the scene a wall with 84 small doors in exact rows.
   Twelve doors are spread over the full wall. A person with a list walks from one to the next, and each door gets red when the person is there. At the title the twelve doors stand side by side, in one short green row. */
(function () {
  var k = KIT, S = k.S, t = k.studio, WL = k.tl.WALL, sc;
  var ROW = [['31 Dec, 21:58', '€94.01'], ['31 Dec, 18:37', '€89.84'], ['31 Dec, 14:32', '€3.11']];
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, card = function (id, Y, h, bg, st, inner) { return T.g(id, T.svg(T.box(x, Y, w, h, 14, bg, 1.2, st)) + inner); };
    return T.t(x, y, 'Shop 1000', 20.5, { c: T.MUT }) + T.t(x, y + 26, 'Statement, December', 24, { b: 2 })
      + T.g('wh', T.ring('rg', x + w / 2, y + 132, 30) + T.t(x, y + 176, 'Loading ...', 21, { c: T.MUT, w: w, al: 'center' }))
      + T.g('rw', T.svg(ROW.map(function (r, i) { return T.box(x, y + 74 + i * 46, w, 40, 9, '#fff', 1.1, '#B9C6DC'); }).join('')) + ROW.map(function (r, i) { return T.row(x + 14, y + 74 + i * 46, 40, r[0], 20.5) + T.row(x + 14, y + 74 + i * 46, 40, r[1], 20.5, { b: 2, w: w - 28, al: 'right' }); }).join(''))
      + card('t1', y + 222, 50, '#F8E4DC', '#CF8F7C', T.row(x, y + 222, 50, 'after 2.6 seconds', 22, { b: 2, c: T.CLAY, w: w, al: 'center' }))
      + card('ix', y + 284, 92, '#DCE7FA', '#8FA9D6', T.g('ia', T.t(x + 16, y + 296, 'The cure', 20.5, { c: T.MUT }) + T.t(x + 16, y + 325, 'An index', 26, { b: 2 })) + T.g('ib', T.t(x + 16, y + 296, 'The index is there', 20.5, { c: T.MUT }) + T.t(x + 16, y + 325, 'with shop and date', 24, { b: 2 })))
      + T.g('ne', T.row(x + 2, y + 388, 32, 'No error', 21, { c: T.MUT }));
  };
  var P = 24, DW = 17, DH = 42, RH = 76;
  var panel = function (B, T) {
    var d = T.d, x = B.x + (B.w - WL.c * P + (P - DW)) / 2, y = B.y + 92, w = WL.c * P - (P - DW), s = '', r, c, i, all = '', wh = '';
    var door = function (X, Y, f, st) { return T.box(X, Y, DW, DH, 2, f, 1.2, st) + d.disc(X + DW - 4.5, Y + DH / 2 + 1, 1.5, st, 0); }, X = function (c) { return x + c * P; }, Y = function (r) { return y + 20 + r * RH; };
    s += T.top('h1', '', 'One shop, many doors') + T.top('h2', '', 'Far apart', T.CLAY) + T.top('h3', '', 'Side by side');
    // the wall: six rows, each with a floor in front of it
    for (r = 0; r < WL.r; r++) { all += T.box(x - 12, Y(r) + DH, w + 24, 7, 2, d.c.mid, 1.2); for (c = 0; c < WL.c; c++) all += door(X(c), Y(r), '#F3F6FB', '#8EA3C6'); }
    s += T.svg(T.box(x - 12, y, w + 24, WL.r * RH + 2, 8, '#FFFFFF', 1.6) + all);
    // all doors, seven by seven: the scan reads each one
    for (i = 0; i < 12; i++) s += T.g('a' + i, T.svg([0, 1, 2, 3, 4, 5, 6].map(function (q) { return door(X((i % 2) * 7 + q), Y(Math.floor(i / 2)), '#F8DDD3', '#CF8F7C'); }).join('')));
    WL.red.forEach(function (q, i) { s += T.g('d' + i, T.svg(door(X(q[1]), Y(q[0]), '#E3A08E', '#A03E28'))); });
    // the twelve doors together: one short green row
    for (c = 1; c < 13; c++) wh += door(X(c), Y(2), '#A9D6BC', '#1F5F40');
    s += T.g('ok', T.svg(T.box(X(1) - 5, Y(2) - 7, 12 * P - (P - DW) + 10, DH + 12, 5, '#DDF0E5', 2, '#2F7D55') + wh));
    // the person with the list: one drawing for each row, so that nobody goes through a floor
    var man = function (px, py) { return d.shape('M' + (px - 8) + ' ' + py + 'v-20a8 9 0 0 1 16 0v20h-6v-11h-4v11Z', '#4F6C9E', 1.1) + d.disc(px, py - 36, 7, '#8A5A3E', 1.1) + T.box(px + 7, py - 28, 11, 15, 1.5, '#fff', 1.1) + d.line('M' + (px + 9.500) + ' ' + (py - 23) + 'h6M' + (px + 9.500) + ' ' + (py - 18.5) + 'h6', '#8794AE', 1); };
    for (r = 0; r < WL.r; r++) s += T.g('m' + r, T.svg(man(X(WL.red[2 * r][1]) + DW + 9, Y(r) + DH)));
    return s;
  };
  sc = k.scr({ id: 'g1', open: 1, pair: 'grace-office', clean: 1, title: 'Fernpay', tag: 'Grace, developer', sad: [4, '@still'], three: [5, '@index'], off: [6, '@topic'], ray: [1, '@shop'], x: 540, wide: 326, panelWidth: 352,
    cue: { want: ['400 entries, one place', [3, '@shop']], got: ['All rows read', [5, '@reads']] }, body: body, panel: panel });
  sc.play('wh', { o: 0 }, [[1, '@statement', { o: 1 }, 160], [1, '@three', { o: 0 }, 120, -320], [4, '@each', { o: 1 }, 160], [4, '@three', { o: 0 }, 120, -320]]);
  sc.turn('rg', [[1, '@statement', 3], [4, '@each', 2]]);
  sc.play('rw', { o: 0 }, [[1, '@three', { o: 1 }, 200, -460], [4, '@each', { o: 0 }, 120, 120], [4, '@three', { o: 1 }, 200, -460]]);
  sc.play('t1', { o: 0 }, [[1, '@three', { o: 1 }, 200, -460], [4, '@each', { o: 0 }, 120, 120], [4, '@three', { o: 1 }, 200, -460]]);
  sc.play('ix', { o: 0 }, [[2, '@cure', { o: 1 }, 200]]); sc.play('ia', {}, [[3, '@there', { o: 0 }, 120, 140]]); sc.play('ib', { o: 0 }, [[3, '@there', { o: 1 }, 200, -40]]);
  sc.play('ne', { o: 0 }, [[4, '@error', { o: 1 }, 200]]);
  sc.play('h1', {}, [[5, '@far', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@far', { o: 1 }, 220, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  // one stop each 290 ms: the door gets red when the person stands beside it
  var ST = 230, at = function (i) { return -(260 + i * ST); };
  WL.red.forEach(function (q, i) { sc.play('d' + i, { o: 0 }, [[5, '@shop', { o: 1 }, 90, at(i)], [6, '@topic', { o: 0 }, 220]]); });
  for (var r = 0; r < WL.r; r++) { var i = 2 * r, mv = [[5, '@shop', { o: 1 }, 70, at(i) + 90], [5, '@shop', { x: (WL.red[i + 1][1] - WL.red[i][1]) * P }, ST - 110, at(i) - 90]]; mv.push(r < WL.r - 1 ? [5, '@shop', { o: 0 }, 70, at(i + 2) + 110] : [6, '@topic', { o: 0 }, 200]); sc.play('m' + r, { o: 0 }, mv); }
  for (var a = 0; a < 12; a++) sc.play('a' + a, { o: 0 }, [[5, '@reads', { o: 1 }, 110, -a * 125], [6, '@topic', { o: 0 }, 220]]);
  sc.play('ok', { o: 0 }, [[6, '@topic', { o: 1 }, 260, -120]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['The index is there,', 'and nobody uses it'], ['The plan of a query:', 'the way to your rows'], { on: 6, wait: '@topic+800' }, '@topic', 62) + t.promise(92, 446, [['Read the plan of a query', '@read'], ['Make an index that helps', '@make']], 7) };
  };
})();
