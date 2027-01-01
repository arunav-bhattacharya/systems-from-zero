/* Step 1, the opening in three parts: Frank in the hall of the airport with his suitcase, his phone with the app, and behind the scene a road tunnel from the side.
   A car went in on the left, the right end is empty, and a large red question mark stands over the tunnel. Then the tunnel opens: the car is there, and the answer is stuck on the way back, red.
   At the title, the car has a number, 7f3a, and at the far end hangs a list with the same number and a tick, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, s = '', clock = function (id, v) { return T.g(id, T.deco(T.t(x + 4, y - 107, v, 15.5, { b: 1, c: T.MUT }))); };
    s += clock('c1', '14:02') + clock('c2', '20:10');
    s += T.sum('s0', x, y + 4, w, 'Taxi 88', '40 dollars', { z: 34 });
    s += T.btn('b0', x, y + 130, w, 'Pay') + T.btn('b1', x, y + 130, w, 'Pay') + T.tap('tp', x + w - 40, y + 156) + T.tap('tq', x + w - 40, y + 156);
    s += T.ring('r0', x + w / 2, y + 232, 24) + T.ring('r1', x + w / 2, y + 232, 24);
    s += T.note('nn', x, y + 206, w, ['No network'], 'bad') + T.sum('ok', x, y + 206, w, 'This time', 'Paid', { ok: 1, z: 34 });
    return s + T.g('td', T.row(x, y + 2, 36, 'Today', 26, { b: 2 })) + T.line('l1', x, y + 54, w, 'Taxi 88', '40', { h: 54, z: 23 }) + T.line('l2', x, y + 120, w, 'Taxi 88', '40', { h: 54, z: 23, bad: 1 });
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 2, w = B.w - 6, hx = x + 92, hw = w - 196, ry = B.y + 452, hh = 200, s = '', mx = hx + hw / 2;
    s += T.top('h1', '', 'His request went in') + T.top('h2', '', 'His request arrived', '#17233F') + T.top('h3', '', 'One number, paid one time', OK);
    s += T.svg(tl.roadG(x, ry, w));
    s += T.g('c0', T.svg(tl.carG(x + 42, ry, .9, 'blue'))) + T.g('q0', T.row(mx - 60, B.y + 108, 130, '?', 128, { b: 2, c: '#B24A31', w: 120, al: 'center' }));
    s += T.svg(tl.hillG(hx, ry, hw, hh));
    s += T.g('em', T.row(x + w - 102, ry - 62, 30, 'empty', 21, { c: T.MUT, w: 100, al: 'center' }));
    // the far end opens: the car is there, and the answer is stuck inside
    s += T.g('e1', T.svg(tl.carG(x + w - 44, ry, .9, 'blue') + T.tick(x + w - 44, ry - 62, 15)));
    s += T.g('in', T.svg(T.box(hx + 56, ry - 104, hw - 112, 92, 8, '#F6D5CB', 1.5, '#B24A31') + tl.carG(mx, ry - 18, 1, 'bad') + T.cross(hx + hw - 58, ry - 104, 14)) + T.row(hx + 56, ry - 102, 28, 'paid', 21.5, { b: 2, c: T.CLAY, w: hw - 112, al: 'center' }));
    s += T.g('bk', T.row(x, ry + 26, 32, 'the answer: lost on the way back', 22, { b: 1, c: T.CLAY, w: w, al: 'center' }));
    // the cure: a number on the car, and the list at the other end
    s += T.g('k0', T.svg(tl.carG(x + 42, ry, .9, 'ok')) + T.svg(T.box(x + 2, ry - 88, 80, 34, 7, '#CFE8DF', 1.6, '#2F7D55')) + T.row(x + 2, ry - 88, 34, '7f3a', 23, { b: 2, c: OK, w: 80, al: 'center' }));
    s += T.g('k1', T.svg(d.line('M' + (x + w - 50) + ' ' + (ry - 196) + 'v22', '#24345A', 2) + T.box(x + w - 98, ry - 174, 96, 112, 7, '#FFFFFF', 1.7) + T.tick(x + w - 50, ry - 88, 14)) + T.row(x + w - 98, ry - 168, 28, 'list', 20.5, { c: T.MUT, w: 96, al: 'center' }) + T.row(x + w - 98, ry - 140, 34, '7f3a', 24, { b: 2, c: OK, w: 96, al: 'center' }));
    return s;
  };
  sc = k.scr({ id: 'f1', open: 1, pair: 'cu10-airport', clean: 1, tag: 'Frank, customer', app: 'Fernpay', field: false, sad: [2, '@no'], three: [3, '@did'], off: [6, '@topic'], ray: [1, '@frank'], cue: { want: ['Paid one time', [3, '@works']], got: ['Paid two times', [4, '@two']] }, body: body, panel: panel });
  var tap = function (id, b, w) { sc.play(id, { s: 1.6, o: 0 }, [[b, w, { s: 1, o: 1 }, 200, 200], [b, w, { s: 1.5, o: 0 }, 240, -220]]); };
  tap('tp', 2, '@pays'); tap('tq', 3, '@taps');
  sc.play('c1', {}, [[4, '@evening', { o: 0 }, 100, 60]]); sc.play('c2', { o: 0 }, [[4, '@evening', { o: 1 }, 100, -60]]);
  sc.play('s0', {}, [[4, '@evening', { o: 0 }, 140]]); sc.play('b0', {}, [[2, '@wheel', { o: 0 }, 140]]); sc.play('b1', { o: 0 }, [[2, '@network', { o: 1 }, 160, -200], [3, '@taps', { o: 0 }, 140, -420]]);
  sc.play('r0', { o: 0 }, [[2, '@wheel', { o: 1 }, 120], [2, '@wheel', { x: 0, rz: 360 }, 700, -130], [2, '@wheel', { x: 0, rz: 720 }, 700, -850], [2, '@no', { o: 0 }, 100, 80]]); sc.play('nn', { o: 0 }, [[2, '@no', { o: 1 }, 200], [3, '@taps', { o: 0 }, 120, 60]]);
  sc.play('r1', { o: 0 }, [[3, '@taps', { o: 1 }, 120, -260], [3, '@taps', { x: 0, rz: 360 }, 600, -400], [3, '@works', { o: 0 }, 100, 80]]); sc.play('ok', { o: 0 }, [[3, '@works', { o: 1 }, 200, -60], [4, '@evening', { o: 0 }, 140]]);
  sc.play('td', { o: 0 }, [[4, '@evening', { o: 1 }, 200, -160]]); sc.play('l1', { o: 0 }, [[4, '@two', { o: 1 }, 200]]); sc.play('l2', { o: 0 }, [[4, '@two', { o: 1 }, 200, -260]]);
  sc.play('h1', {}, [[5, '@arrived', { o: 0 }, 140]]); sc.play('h2', { o: 0 }, [[5, '@arrived', { o: 1 }, 200, -150], [7, '@harmless', { o: 0 }, 140, 200]]); sc.play('h3', { o: 0 }, [[7, '@harmless', { o: 1 }, 220]]);
  sc.play('c0', {}, [[3, '@not', { x: 118 }, 800], [3, '@not', { x: 118, o: 0 }, 10, -820]]); sc.play('q0', { o: 0 }, [[3, '@did', { o: 1 }, 260, -1100], [5, '@arrived', { o: 0 }, 180]]);
  sc.play('em', { o: 0 }, [[3, '@did', { o: 1 }, 200, -1100], [5, '@arrived', { o: 0 }, 120]]); sc.play('e1', { o: 0 }, [[5, '@arrived', { o: 1 }, 260, -100], [7, '@harmless', { o: 0 }, 160]]);
  sc.play('in', { o: 0 }, [[5, '@answer', { o: 1 }, 240], [7, '@make', { o: 0 }, 200]]); sc.play('bk', { o: 0 }, [[5, '@lost', { o: 1 }, 220], [6, '@topic', { o: 0 }, 10, 60]]);
  ['k0', 'k1'].forEach(function (q, i) { sc.play(q, { o: 0 }, [[7, '@harmless', { o: 1 }, 260, -120 * i]]); });
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html.replace(/9:41/g, '') + t.name(84, 92, ['Partial', 'failure'], ['One part breaks, and the other', 'parts do not know it.'], { on: 6, wait: '@topic+800' }, '@one', 92) + t.promise(92, 446, [['Make a new try harmless', '@harmless'], ['One payment counts one time', '@payment']], 7) };
  };
})();
