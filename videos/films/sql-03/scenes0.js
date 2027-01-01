/* Step 1, the opening in three parts: Zoe at her desk, the window with the list for the letter (zero names), and behind the scene a zip fastener from the front. Each customer is a tooth at the left, each payment a tooth at the right.
   Three teeth at the left have no partner. One payment has no number (the grey tooth), and in the same moment the three teeth fall out. At the title they lie in a tray under the zip, in green: the rows with no partner are kept. */
(function () {
  var k = KIT, S = k.S, t = k.studio, j = k.tj, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w;
    return T.t(x, y, 'List for the letter', 24, { b: 2 }) + T.t(x, y + 32, 'Not paid since April', 21, { c: T.MUT })
      + T.g('q0', T.svg(T.dash(x, y + 76, w, 98, 14)) + T.row(x, y + 76, 98, 'One moment ...', 22, { c: T.MUT, w: w, al: 'center' })) + T.sum('a0', x, y + 76, w, 'Customers on the list', '0 names')
      + T.g('a1', T.svg(T.box(x, y + 76, w, 98, 14, '#F6D5CB', 1.3, '#C98472')) + T.t(x + 16, y + 87, 'Customers on the list', 20.5, { c: T.MUT }) + T.t(x + 16, y + 115, '0 names', 38, { b: 2, c: T.CLAY }))
      + T.g('tm', T.svg(T.box(x, y + 196, w, 92, 14, '#E8EFFA', 1.2)) + T.t(x + 16, y + 208, 'The team', 20.5, { c: T.MUT }) + T.t(x + 16, y + 240, '“All of them still buy”', 23, { b: 1 }))
      + T.g('tr', T.svg(T.box(x, y + 306, w, 92, 14, '#F8E4DC', 1.2)) + T.t(x + 16, y + 318, 'In truth', 20.5, { c: T.MUT }) + T.t(x + 16, y + 350, '400 customers left', 24, { b: 2, c: T.CLAY }))
      + T.g('ne', T.svg(T.tick(x + 14, y + 434, 12)) + T.row(x + 36, y + 418, 32, 'No error', 23));
  };
  // the zip: eight teeth at the left, five at the right, one grey tooth with no number
  var HAS = [0, 1, 3, 4, 6], LOST = [2, 5, 7], G = 41, panel = function (B, T) {
    var cx = B.x + B.w / 2, y0 = B.y + 128, H = 356, s = '', ty = y0 + H + 22, d = T.d;
    s += T.top('h1', '', 'Who has a partner?') + T.top('h2', '', 'One empty number', T.CLAY) + T.top('h3', '', 'Kept: no partner');
    s += T.t(cx - 176, y0 - 32, 'Customers', 22, { b: 1 }) + T.t(cx + 76, y0 - 32, 'Payments', 22, { b: 1 }) + T.svg(j.zipTape(cx, y0, H));
    HAS.forEach(function (i) { s += T.svg(j.zipTooth(cx, y0 + 26 + i * G, 0, 'ok') + j.zipTooth(cx, y0 + 26 + i * G + G / 2, 1, 'ok')); });
    LOST.forEach(function (i, n) { var v = y0 + 26 + i * G; s += T.g('l' + n, T.svg(j.zipTooth(cx, v, 0, 'mark'))) + T.g('b' + n, T.svg(j.zipTooth(cx, v, 0, 'bad'))); });
    s += T.g('g', T.svg(j.zipTooth(cx, y0 + 26 + 7.5 * G, 1, 'q')) + T.row(cx + 20, y0 + 26 + 7.5 * G - 16, 32, '∅', 24, { b: 2, c: '#4A5670', w: 50, al: 'center' }));
    // the tray, with an empty place beside each tooth
    s += T.g('tray', T.svg(d.shape('M' + (cx - 176) + ' ' + ty + 'h12v76h328v-76h12v88h-352z', d.c.mid, 1.6)) + [0, 1, 2].map(function (n) { var x = cx - 152 + n * 106; return T.svg(d.box(x, ty + 14, 54, 26, 5, d.c.green, 1.5, '#2F7D55') + T.dash(x + 58, ty + 14, 34, 26, 5)); }).join('') + T.row(cx - 164, ty + 46, 26, '400 customers', 20.5, { w: 328, al: 'center', b: 1 }));
    return s;
  };
  sc = k.scr({ id: 'z1', open: 1, pair: 'zoe-office', clean: 1, title: 'Customers', tag: 'Zoe, developer', sad: [3, '@truth'], three: [5, '@cause'], off: [6, '@joins'], ray: [1, '@zoe'], x: 414, wide: 326, panelWidth: 352, shift: { x: 150 }, big: { x: 0 },
    cue: { want: ['400 names', [3, '@four']], got: ['Zero names', [3, '@truth']] }, body: body, panel: panel });
  sc.play('q0', {}, [[2, '@zero', { o: 0 }, 160, 80]]); sc.play('a0', { o: 0 }, [[2, '@zero', { o: 1 }, 260, -40], [3, '@truth', { o: 0 }, 200]]); sc.play('a1', { o: 0 }, [[3, '@truth', { o: 1 }, 260, -60]]);
  [['tm', 3, '@team'], ['tr', 3, '@four'], ['ne', 4, '@error']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@empty', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@empty', { o: 1 }, 260, -40], [6, '@joins', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@joins', { o: 1 }, 10, 60]]);
  sc.play('g', { y: -24, o: 0 }, [[5, '@account', { y: 0, o: 1 }, 320]]);
  LOST.forEach(function (i, n) { var to = { x: -70 + n * 106, y: 356 + 22 + 27 - 26 - i * G, o: 1 }; sc.play('l' + n, {}, [[5, '@empty', { o: 0 }, 120, n * -90]]); sc.play('b' + n, { o: 0 }, [[5, '@empty', { o: 1 }, 120, n * -90], [5, '@empty', to, 520, -420 - n * 90], [6, '@joins', { x: to.x, y: to.y, o: 0 }, 10, 60]]); });
  sc.play('tray', { y: 20, o: 0 }, [[6, '@keeps', { y: 0, o: 1 }, 340]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Joins'], ['How a database puts two', 'tables together'], { on: 6, wait: '@joins+800' }, '@database', 104) + t.promise(92, 446, [['Count the rows of a join', '@count'], ['Find who did not pay', '@find']], 7) };
  };
})();
