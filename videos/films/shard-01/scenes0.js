/* Step 1, the opening in three parts: Alice at her desk with the calculator, her screen with two rows of four bars (the disks are equal, the new payments are not), and behind the scene four equal water tanks under one pipe.
   The pipe has one open arm, so the last tank runs over, red. At the title, the pipe has four equal arms, and all four tanks rise together, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, g = w / 4, s = '', i, MO = [['Jan', 'to Mar'], ['Apr', 'to Jun'], ['Jul', 'to Sep'], ['Oct', 'to Dec']], cx = function (i) { return x + g * i; }, D1 = y + 250, D2 = y + 470, rule = function (v) { return T.svg('<path d="M' + x + ' ' + v + 'H' + (x + w) + '" stroke="#8794AE" stroke-width="1.800"/>'); };
    // the time before: one server for a year of payments
    s += T.g('one', T.svg(T.box(x, y + 8, w, 44, 8, '#DCE6F6', 1.4)) + T.row(x, y + 8, 44, 'one server', 22, { b: 2, w: w, al: 'center' }) + T.svg(T.box(x + 60, y + 78, w - 120, 250, 8, '#F4F7FC', 1.6)) + T.row(x, y + 344, 34, 'all payments', 22, { b: 1, w: w, al: 'center' }));
    s += T.g('onf', T.svg(T.box(x + 62, y + 80, w - 124, 246, 7, '#E8A391', 0) + T.cross(x + w / 2, y + 196, 24)) + T.row(x, y + 384, 36, 'too small', 25, { b: 2, c: T.CLAY, w: w, al: 'center' }));
    for (i = 0; i < 4; i++) {
      s += T.g('sv' + i, T.svg(T.box(cx(i) + 5, y + 4, g - 10, 38, 8, '#DCE6F6', 1.4)) + T.row(cx(i), y + 4, 38, String(i + 1), 23, { b: 2, w: g, al: 'center' }), cx(i) + g / 2, y + 22);
      s += T.g('mo' + i, T.row(cx(i), y + 46, 24, MO[i][0], 20.5, { w: g, al: 'center', c: T.MUT }) + T.row(cx(i), y + 70, 24, MO[i][1], 20.5, { w: g, al: 'center', c: T.MUT }));
      s += T.g('dk' + i, T.svg(T.box(cx(i) + 8, D1 - 96, g - 16, 96, 4, '#CBBFDD', 0)) + T.row(cx(i), D1 - 66, 34, '5 TB', 21, { b: 2, w: g, al: 'center' }), cx(i) + g / 2, D1);
      s += T.g('nw' + i, i < 3 ? T.row(cx(i), D2 - 36, 34, '0', 25, { b: 2, w: g, al: 'center' }) : T.svg(T.box(cx(i) + 8, D2 - 108, g - 16, 108, 4, '#CF6D57', 0)) + T.row(cx(i), D2 - 76, 34, '100', 24, { b: 2, w: g, al: 'center', c: '#fff' }), cx(i) + g / 2, D2);
    }
    s += T.g('hd1', T.row(x + 4, y + 104, 32, 'the disks', 21, { b: 1 }) + rule(D1)) + T.g('tst', T.svg(T.tick(x + 18, y + 276, 13)) + T.row(x + 40, y + 260, 32, 'the first tests', 21, { b: 1, c: OK }));
    s += T.g('hd2', T.row(x + 4, y + 312, 32, 'of 100 new payments', 21, { b: 1 }) + rule(D2));
    return s + T.g('wt', T.svg(T.box(x, y + 490, w, 48, 9, '#F6D5CB', 1.4, '#B24A31') + T.cross(x + 26, y + 514, 12)) + T.row(x + 48, y + 490, 48, 'the customers wait', 22, { b: 2, c: T.CLAY }));
  };
  var panel = function (B, T) {
    var d = T.d, C = d.c, x = B.x + 2, w = B.w - 30, s = '', tw = 62, gp = (w - 4 * tw) / 3, TX = function (i) { return x + i * (tw + gp); }, py = B.y + 118, ty = B.y + 224, by = B.y + 540, i, half = (ty + by) / 2 + 10, good = ty + 70;
    s += T.top('h1', '', 'One pipe, four tanks') + T.top('h2', '', 'One tank gets all', T.CLAY) + T.top('h3', '', 'Each gets a quarter');
    var tank = function (i) { return d.line('M' + TX(i) + ' ' + ty + 'V' + by + 'H' + (TX(i) + tw) + 'V' + ty, '#24345A', 3) + d.line('M' + (TX(i) - 5) + ' ' + ty + 'h10M' + (TX(i) + tw - 5) + ' ' + ty + 'h10', '#24345A', 3) + d.many(9, function (q) { return d.line('M' + (TX(i) + 2) + ' ' + (by - 32 * (q + 1)) + 'h' + (q % 2 ? 14 : 8), '#24345A', 1.1); }); };
    var arm = function (i, open, c) { var m = TX(i) + tw / 2; return T.box(m - 14, py + 24, 28, 40, 0, c, 1.5) + T.box(m - 20, py + 60, 40, 11, 2, c, 1.5); };
    var stream = function (i, to, c) { return T.box(TX(i) + tw / 2 - 7, py + 71, 14, to - py - 71, 3, c, 0); };
    var water = function (i, from, c) { return T.box(TX(i) + 2, from, tw - 4, by - from - 2, 0, c, 0); };
    // the water behind, then the tanks
    for (i = 0; i < 4; i++) s += T.g('hf' + i, T.svg(water(i, half, '#BFD0EE') + d.line('M' + (TX(i) + 4) + ' ' + half + 'h' + (tw - 8), '#6F93D2', 2.4)));
    s += T.g('fl1', T.svg(stream(3, half, '#7FA3D8')));
    s += T.g('fl2', T.svg(stream(3, ty, '#DB836D') + water(3, ty + 2, '#DB836D')));
    // it runs over: down both sides, and a pool on the floor
    s += T.g('ov', T.svg(d.shape('M' + (TX(3) - 2) + ' ' + (ty + 4) + 'v-9q0 -12 14 -12h' + (tw - 24) + 'q14 0 14 12v9Z', '#DB836D', 0) + T.box(TX(3) - 9, ty - 4, 7, by - ty + 12, 4, '#DB836D', 0) + T.box(TX(3) + tw + 2, ty - 4, 7, by - ty + 12, 4, '#DB836D', 0) + d.shape('M' + (TX(3) - 17) + ' ' + (by + 10) + 'q3 -13 12 -12h' + (tw + 10) + 'q9 -1 12 12Z', '#DB836D', 0)));
    for (i = 0; i < 4; i++) s += T.g('up' + i, T.svg(stream(i, good, '#79B593') + water(i, good, '#A9D6BC') + d.line('M' + (TX(i) + 4) + ' ' + good + 'h' + (tw - 8), '#2F7D55', 3)), TX(i) + tw / 2, by);
    s += T.svg(d.many(4, tank) + d.line('M' + (x - 4) + ' ' + (by + 11) + 'H' + (x + w + 8), '#24345A', 2));
    // the pipe: one arm, and with the cure four equal arms
    var pipe = function (c) { return T.box(x - 2, py, w + 4, 28, 5, c, 1.6) + d.many(3, function (q) { return T.box(x + (q + .5) * (tw + gp) + tw / 2 - 6, py - 4, 12, 36, 2, C.mid, 1.3); }); };
    s += T.g('p1', T.svg(arm(3, 1, C.mid) + pipe(C.blue))) + T.g('p4', T.svg(d.many(4, function (i) { return arm(i, 1, '#CFE8DF'); }) + pipe('#CFE8DF')));
    for (i = 0; i < 4; i++) s += T.row(TX(i), by + 18, 34, String(i + 1), 24, { b: 2, w: tw, al: 'center' });
    return s;
  };
  sc = k.scr({ id: 'a1', open: 1, pair: 'alice-office', clean: 1, title: 'the servers', tag: 'Alice, developer', sad: [4, '@one'], three: [4, '@since'], off: [6, '@video'], ray: [1, '@one'], x: 420, wide: 330, panelWidth: 345, shift: { x: 96 }, fade: 570,
    cue: { want: ['25, 25, 25, 25', [3, '@tests']], got: ['0, 0, 0, 100', [4, '@all']] }, body: body, panel: panel });
  sc.play('one', { o: 1 }, [[2, '@split', { o: 0 }, 160]]); sc.play('onf', { o: 0 }, [[1, '@small', { o: 1 }, 220], [2, '@split', { o: 0 }, 160]]);
  [0, 1, 2, 3].forEach(function (i) {
    sc.play('sv' + i, { o: 0 }, [[2, '@four', { o: 1 }, 200, -i * 110]]); sc.play('mo' + i, { o: 0 }, [[2, '@three', { o: 1 }, 200, -i * 160]]);
    sc.play('dk' + i, { o: 0 }, [[3, '@disks', { o: 1 }, 200, -i * 70]]); sc.play('nw' + i, { o: 0 }, [[4, '@all', { o: 1 }, 180, i < 3 ? 0 : -60]]);
    sc.play('hf' + i, {}, i < 3 ? [[6, '@split', { o: 0 }, 240]] : [[4, '@all', { o: 0 }, 160]]);
    sc.play('up' + i, { o: 0, s: .9 }, [[6, '@split', { o: 1, s: 1 }, 420]]);
  });
  sc.play('hd1', { o: 0 }, [[3, '@disks', { o: 1 }, 160, 80]]); sc.play('tst', { o: 0 }, [[3, '@tests', { o: 1 }, 220]]); sc.play('hd2', { o: 0 }, [[4, '@since', { o: 1 }, 200]]); sc.play('wt', { o: 0 }, [[5, '@customers', { o: 1 }, 220]]);
  sc.play('fl1', { o: 0 }, [[4, '@one', { o: 1 }, 200], [4, '@all', { o: 0 }, 160]]); sc.play('fl2', { o: 0 }, [[4, '@all', { o: 1 }, 200], [6, '@video', { o: 0 }, 200]]); sc.play('ov', { o: 0 }, [[4, '@payments', { o: 1 }, 260], [6, '@video', { o: 0 }, 200]]);
  sc.play('p1', {}, [[6, '@split', { o: 0 }, 200]]); sc.play('p4', { o: 0 }, [[6, '@split', { o: 1 }, 200, 60]]);
  sc.play('h1', {}, [[4, '@all', { o: 0 }, 160, 60]]); sc.play('h2', { o: 0 }, [[4, '@all', { o: 1 }, 220, -140], [6, '@video', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@split', { o: 1 }, 200]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html + t.name(84, 92, ['Split data', 'by the question'], ['One value of each row', 'decides its server.'], { on: 6, wait: '@video+800' }, '@video+1000', 84) + t.promise(92, 446, [['Split data over servers', '@split'], ['Choose the value that decides', '@choose']], 6) };
  };
})();
