/* Step 1, the opening in three parts: Emma at her desk, her laptop with the first ticket of two mornings, and behind the scene a telephone with a green lamp. Its cable goes through a wall, and behind the wall it is cut.
   At the title the cable is whole and green, with a tag: new after 5 minutes. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 4, w = b.w, row = function (id, Y, time, what, res, bad) { return T.g(id, T.svg(T.box(x, Y, w, 88, 14, bad ? '#F8E4DC' : '#DDF0E5', 1.2)) + T.t(x + 16, Y + 12, time, 20.5, { c: T.MUT }) + T.t(x + 16, Y + 42, res, 26, { b: 2, c: bad ? T.CLAY : '#1F5F40' })); };
    return row('r1', y, 'Monday, 05:30', '', 'First ticket fails', 1) + row('r2', y + 98, 'The second try', '', 'It works', 0) + row('r3', y + 196, 'Tuesday, 05:30', '', 'First ticket fails', 1)
      + T.g('ne', T.svg(T.tick(x + 14, y + 318, 12)) + T.row(x + 36, y + 302, 32, 'In the day: no error', 23));
  };
  var panel = function (B, T) {
    var d = T.d, cx = B.x + B.w / 2, y = B.y, s = '', GR = '#2F7D55', wall = y + 300, i;
    s += T.top('h1', '', 'One open connection') + T.top('h2', '', 'Cut in the night', T.CLAY) + T.top('h3', '', 'New after 5 minutes');
    // the telephone with its lamp
    s += T.svg(d.shape('M' + (cx - 74) + ' ' + (y + 176) + ' l14 -50 h120 l14 50 a8 8 0 0 1 -8 10 h-132 a8 8 0 0 1 -8 -10z', d.c.blue, 2) + d.shape('M' + (cx - 84) + ' ' + (y + 120) + ' v-12 a20 20 0 0 1 20 -20 h128 a20 20 0 0 1 20 20 v12 a6 6 0 0 1 -6 6 h-28 a6 6 0 0 1 -6 -6 v-8 h-88 v8 a6 6 0 0 1 -6 6 h-28 a6 6 0 0 1 -6 -6z', d.c.deep, 1.6)) + T.svg(d.disc(cx, y + 156, 11, d.c.ok, 1.6));
    s += T.t(cx + 92, y + 142, 'The app', 22, { b: 2 });
    // the wall
    var br = ''; for (i = 0; i < 2; i++) br += d.line('M' + (cx - 160) + ' ' + (wall + 20 + i * 20) + 'h320', '#B9C6DC', 1.6); for (i = 0; i < 9; i++) br += d.line('M' + (cx - 140 + i * 35) + ' ' + (wall + (i % 2 ? 0 : 20)) + 'v20', '#B9C6DC', 1.6);
    s += T.svg(d.line('M' + cx + ' ' + (y + 186) + 'V' + wall, '#5C8A67', 7)) + T.svg(T.box(cx - 160, wall, 320, 60, 5, '#EAF0F8', 1.6) + br);
    s += T.svg(T.box(cx - 128, wall + 8, 256, 44, 6, '#fff', 1.4)) + T.row(cx - 128, wall + 8, 44, 'A computer in the middle', 20.5, { b: 1, w: 256, al: 'center' });
    // behind the wall: the cut cable, and the whole one
    s += T.g('cut', T.svg(d.line('M' + cx + ' ' + (wall + 60) + 'v34 q0 22 -20 26', d.c.red, 7) + d.line('M' + (cx - 26) + ' ' + (wall + 112) + 'l-12 -6M' + (cx - 24) + ' ' + (wall + 122) + 'l-12 4', d.c.red, 3) + d.line('M' + cx + ' ' + (wall + 166) + 'v34', '#9AA7BF', 7)) + T.t(cx + 30, wall + 104, 'dead', 24, { b: 2, c: T.CLAY }));
    s += T.g('ok0', T.svg(d.line('M' + cx + ' ' + (wall + 60) + 'V' + (wall + 200), '#5C8A67', 7)));
    s += T.g('new', T.svg(d.line('M' + cx + ' ' + (wall + 60) + 'V' + (wall + 200), d.c.ok, 9)) + T.t(cx + 30, wall + 104, 'new', 24, { b: 2, c: '#1F5F40' }));
    s += T.svg(T.box(cx - 100, wall + 200, 200, 62, 9, d.c.blue, 1.8)) + T.row(cx - 100, wall + 200, 62, 'Ticket server', 23, { b: 2, w: 200, al: 'center' });
    return s;
  };
  sc = k.scr({ id: 'e1', open: 1, pair: 'emma-office', clean: 1, title: 'Tickets', tag: 'Emma, developer', sad: [3, '@cannot'], three: [4, '@program'], off: [6, '@topic'], ray: [1, '@emma'], x: 414, wide: 326, panelWidth: 352, shift: { x: 150 }, big: { x: 0 },
    cue: { want: ['First ticket works', [3, '@cannot']], got: ['First ticket fails', [3, '@cannot']] }, body: body, panel: panel });
  [['r1', 1, '@fails'], ['r2', 2, '@works'], ['r3', 2, '@fails'], ['ne', 3, '@green']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@cuts', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@cuts', { o: 1 }, 260, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('ok0', {}, [[5, '@cuts', { o: 0 }, 160, 60]]); sc.play('cut', { o: 0 }, [[5, '@cuts', { o: 1 }, 220, -40], [6, '@topic', { o: 0 }, 160, 60]]); sc.play('new', { o: 0 }, [[6, '@topic', { o: 1 }, 260]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Load balancers', 'and time limits'], ['One address for many servers,', 'and a clock for each wait'], { on: 6, wait: '@load' }, '@load', 64) + t.promise(92, 446, [['One address, two servers', '@address'], ['A limit for each wait', '@limit']], 7) };
  };
})();
