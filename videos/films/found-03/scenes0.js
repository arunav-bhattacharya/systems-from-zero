/* Step 1, the opening in three parts: Max on call at his desk in the evening, his screen with the graph of the phones that see "paid", and behind the scene a revolving door from the front.
   A red crowd pushes, the wings stand still, and the hall is empty. Beside the title a rope with a gate lets a few people through: the door turns, and the counter is green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40', WH = 200;
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w, d = T.d, gx = x + 44, gw = w - 56, top = y + 66, low = y + 66 + WH, s = '';
    s += T.row(x, y, 32, 'phones that see “paid”', 23, { b: 1 }) + T.svg(d.line('M' + gx + ' ' + (top - 14) + 'V' + low + 'H' + (gx + gw), '#8FA3C4', 2) + d.line('M' + gx + ' ' + top + 'h' + gw, '#DCE4F0', 1.5)) + T.row(x, top - 16, 32, '800', 20.5, { c: T.MUT }) + T.row(x + 22, low - 16, 32, '0', 20.5, { c: T.MUT });
    var x1 = gx + 52, x2 = x1 + 32, xe = gx + gw - 8;
    s += T.row(x1 - 34, low + 6, 30, '21:00', 20.5, { c: T.MUT }) + T.g('t23', T.row(xe - 50, low + 6, 30, '23:00', 20.5, { c: T.MUT }));
    s += T.svg(d.line('M' + (gx + 2) + ' ' + top + 'H' + x1, '#2F7D55', 4.6)) + T.g('l2', T.svg(d.line('M' + x1 + ' ' + top + 'L' + (x1 + 9) + ' ' + (low - 2), '#B24A31', 4.6))) + T.g('l3', T.svg(d.line('M' + (x1 + 9) + ' ' + (low - 2) + 'H' + x2 + 'l4 -26 4 26H' + xe, '#B24A31', 4.6)));
    [1, 2].forEach(function (i) { var yy = low + 62 + (i - 1) * 74, st = function (id, a, fill, c, mark) { return T.g(id, T.svg(T.box(x, yy, w, 62, 12, fill, 1.4) + mark) + T.row(x + 52, yy, 62, 'server ' + i, 23, { b: 1, c: c }) + T.row(x + w - 130, yy, 62, a, 21, { b: 1, c: c, w: 112, al: 'right' })); };
      s += st('s' + i, 'works', '#CFE8DF', OK, T.tick(x + 28, yy + 31, 13)); if (i === 2) s += st('sx', 'stopped', '#E3E7EF', '#4A5670', d.disc(x + 28, yy + 31, 12, '#8A94A6', 0)); });
    ['Friday, 21:00', 'Friday, 23:00'].forEach(function (q, i) { s += T.g('ck' + i, T.svg(tl.stcG(x + 40, low + 244, 19, i ? 23 : 21, 0)) + T.row(x + 76, low + 225, 38, q, 24, { b: 1 })); });
    return s;
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 4, w = B.w - 8, cx = x + w / 2, s = '', dy = B.y + 168, dh = 330, dw = 210, fy = dy + dh, i;
    s += T.top('h1', '', 'Each phone asks again') + T.top('h2', '', 'A few at a time', OK);
    // the front of the house: a wall, the sign over the door, the glass drum with the hall behind it, the step
    s += T.svg(d.box(x, B.y + 84, w, fy - B.y - 84, 6, '#F4F7FC', 1.5) + d.box(cx - dw / 2 - 12, dy - 18, dw + 24, 20, 4, d.c.mid, 1.5) + d.box(cx - dw / 2, dy, dw, dh, 3, '#FFFFFF', 1.8) + d.box(x - 2, fy, w + 4, 12, 3, d.c.mid, 1.5)
      + [x + 16, x + w - 50].map(function (X) { return d.box(X, dy + 24, 34, 96, 3, '#DCE6F6', 1.4) + d.line('M' + (X + 17) + ' ' + (dy + 24) + 'v96M' + X + ' ' + (dy + 72) + 'h34', '#24345A', 1.2); }).join(''));
    // the hall behind the glass: a lamp and a desk
    s += T.svg(d.line('M' + cx + ' ' + dy + 'v34', '#8794AE', 2) + d.shape('M' + (cx - 26) + ' ' + (dy + 52) + 'a26 20 0 0 1 52 0Z', '#DCE6F6', 1.4) + d.box(cx - 58, dy + 172, 116, 46, 4, '#E8EFFA', 1.3) + d.line('M' + (cx - 74) + ' ' + (dy + 218) + 'h148', '#B9C6DC', 2));
        // a person: a head and a body
    var man = function (X, Y, z, c, st) { return d.shape('M' + (X - 21 * z) + ' ' + Y + 'v' + -40 * z + 'a21 21 0 0 1 ' + 42 * z + ' 0v' + 40 * z + 'z', c, 1.5, st) + d.disc(X, Y - 74 * z, 13.500 * z, c, 1.5, st); };
    s += T.g('in', T.svg([-62, 0, 62].map(function (v) { return man(cx + v, dy + 262, .8, '#CFE8DF', '#2F7D55'); }).join('')));
    // the wings: a post in the middle and two leaves of glass
    var wing = function (q) { return d.box(cx - 5, dy, 10, dh, 2, d.c.mid, 1.4) + [-q, q].map(function (v) { return d.box(Math.min(cx, cx + v * 100), dy + 4, Math.abs(v) * 100, dh - 8, 2, 'rgba(190,210,238,.38)', 2) + d.line('M' + (cx + v * 78) + ' ' + (dy + 150) + 'v40', '#24345A', 4); }).join(''); };
    s += T.g('wa', T.svg(wing(.92))) + T.g('wb', T.svg(wing(.55))) + T.g('wc', T.svg(wing(.2)));
    s += T.g('em', T.svg(d.box(cx - 78, dy + 74, 156, 36, 6, '#FFFFFF', 1.4, '#8EA3C6')) + T.row(cx - 78, dy + 74, 36, 'hall: empty', 22, { b: 1, c: T.INK, w: 156, al: 'center' }));
    // the crowd
    var crowd = '', R = [[0, 7, 0], [1, 8, 18], [2, 7, 42]]; R.forEach(function (r) { for (i = 0; i < r[1]; i++) crowd += man(x + 22 + i * (w - 44) / (r[1] - 1), fy - 34 + r[2] * 1.4 + 26, 1.02, '#F0C4B7', '#B24A31'); });
    s += T.g('cr', T.svg(crowd));
    s += T.g('cb', T.svg('<circle cx="' + cx + '" cy="' + (dy + 128) + '" r="0"/>' + T.cross(cx, dy + 142, 19)));
    // the rope with its gate, and the few who wait
    var gy = B.y + 612, post = function (X) { return d.line('M' + X + ' ' + (gy - 62) + 'V' + gy, '#33456B', 6) + d.disc(X, gy - 66, 7, '#8FB0EA', 1.4) + d.line('M' + (X - 13) + ' ' + gy + 'h26', '#33456B', 5); };
    s += T.g('fw', T.svg([x + 24, x + 70, x + w - 70, x + w - 24].map(function (X) { return man(X, gy, .9, '#DCE6F6', '#5F7FB8'); }).join('')));
    s += T.g('go', T.svg(man(cx, fy + 20, 1, '#CFE8DF', '#2F7D55')));
    s += T.g('rp', T.svg(d.line('M' + (x + 4) + ' ' + (gy - 50) + 'Q' + (x + 52) + ' ' + (gy - 26) + ' ' + (cx - 62) + ' ' + (gy - 50) + 'M' + (cx + 62) + ' ' + (gy - 50) + 'Q' + (x + w - 52) + ' ' + (gy - 26) + ' ' + (x + w - 4) + ' ' + (gy - 50), '#2E5FB4', 6) + post(cx - 62) + post(cx + 62)));
    // the counter over the door
    var cnt = function (id, a, b2, fill, c, st) { return T.g(id, T.svg(d.box(x + 12, B.y + 96, w - 24, 44, 8, fill, 1.8, st)) + T.row(x + 12, B.y + 96, 44, a + ' come, ' + b2 + ' get an answer', 21, { b: 2, c: c, w: w - 24, al: 'center' })); };
    s += cnt('c1', '3,200', '0', '#F6D5CB', T.CLAY, '#B24A31') + cnt('c2', '800', '800', '#CFE8DF', OK, '#2F7D55') + cnt('c0', '...', '...', '#F4F7FC', T.MUT, '#8EA3C6').replace('... come, ... get an answer', '800 come, 800 get an answer');
    return s;
  };
  sc = k.scr({ id: 'f3', open: 1, pair: 'max-office', clean: 1, title: 'Fernpay', tag: 'Max, developer', sad: [3, '@no'], three: [5, '@cause'], off: [6, '@video'], ray: [1, '@max'], x: 566, wide: 340, panelWidth: 352,
    cue: { want: ['Down for 30 seconds', [2, '@thirty']], got: ['Down for two hours', [3, '@two']] }, body: body, panel: panel });
  var on = function (id, b, w, lead) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 260, lead || 0]]); };
  on('ck1', 3, '@two'); sc.play('ck0', {}, [[3, '@two', { o: 0 }, 140]]); on('l2', 2, '@stops'); on('l3', 3, '@two'); on('t23', 3, '@two'); sc.play('s1', {}, []); sc.play('s2', {}, [[2, '@stops', { o: 0 }, 160], [2, '@works', { o: 1 }, 240]]); sc.play('sx', { o: 0 }, [[2, '@stops', { o: 1 }, 200], [2, '@works', { o: 0 }, 160]]);
  sc.play('h1', { o: 0 }, [[5, '@cause', { o: 1 }, 220, -700], [6, '@video', { o: 0 }, 120]]); on('h2', 6, '@limit');
  sc.play('c0', { o: 0 }, []); sc.play('c1', { o: 0 }, [[5, '@phone', { o: 1 }, 240], [6, '@video', { o: 0 }, 120]]); on('c2', 6, '@limit', -120);
  sc.play('cr', { y: 26, o: 0 }, [[5, '@phone', { y: 0, o: 1 }, 420], [5, '@asks', { y: -12 }, 260], [5, '@again', { y: 0 }, 260], [6, '@video', { o: 0 }, 140]]);
  sc.play('cb', { o: 0 }, [[5, '@no', { o: 1 }, 220], [6, '@video', { o: 0 }, 140]]); sc.play('em', { o: 0 }, [[5, '@no', { o: 1 }, 220], [6, '@video', { o: 0 }, 120]]);
  ['rp', 'fw'].forEach(function (i) { on(i, 6, '@such'); }); sc.play('go', { y: 46, o: 0 }, [[6, '@stop', { y: 0, o: 1 }, 520]]); on('in', 6, '@full', -300);
  sc.play('wa', {}, [[6, '@stop', { o: 0 }, 60, -490], [6, '@stop', { o: 1 }, 60, -900], [6, '@stop', { o: 0 }, 60, -1090], [6, '@stop', { o: 1 }, 60, -1500], [6, '@stop', { o: 0 }, 60, -1690], [6, '@stop', { o: 1 }, 60, -2100]]);
  sc.play('wb', { o: 0 }, [[6, '@stop', { o: 1 }, 60, -450], [6, '@stop', { o: 0 }, 60, -640], [6, '@stop', { o: 1 }, 60, -750], [6, '@stop', { o: 0 }, 60, -940], [6, '@stop', { o: 1 }, 60, -1050], [6, '@stop', { o: 0 }, 60, -1240], [6, '@stop', { o: 1 }, 60, -1350], [6, '@stop', { o: 0 }, 60, -1540], [6, '@stop', { o: 1 }, 60, -1650], [6, '@stop', { o: 0 }, 60, -1840], [6, '@stop', { o: 1 }, 60, -1950], [6, '@stop', { o: 0 }, 60, -2140]]);
  sc.play('wc', { o: 0 }, [[6, '@stop', { o: 1 }, 60, -600], [6, '@stop', { o: 0 }, 60, -790], [6, '@stop', { o: 1 }, 60, -1200], [6, '@stop', { o: 0 }, 60, -1390], [6, '@stop', { o: 1 }, 60, -1800], [6, '@stop', { o: 0 }, 60, -1990]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html + t.name(84, 92, ['When help', 'keeps it down'], ['How retries can stop a full app,', 'and how to limit them'], { on: 6, wait: '@video+300' }, '@help', 82) + t.promise(92, 452, [['See how a storm begins', '@stop'], ['Limit the retries', '@limit']], 6) };
  };
})();
