// The model for a panel with the shape of its topic: a chip with its pins and eight places (film "Inference optimization"). Read references/panel.md with it.
/* Step 1, the opening in three parts: a customer on a bench, the phone with the support chat, and behind the scene the chip with eight places. At noon all places are taken, and the question of the customer waits outside.
   At the title one answer is ready, its place gets free, and the question goes in. */
(function () {
  var k = KIT, S = k.S, t = k.studio, Q = ['My bill', 'New card', 'A refund', 'PIN code', 'Late fee', 'A loan', 'Address', 'Invoice'], CH = 70, STEP = 82, sc;
  // the panel has the shape of its topic: the chip itself, with its pins and eight places. A line with an open switch leads to the question that waits outside
  var panel = function (B, T) {
    var d = T.d, x = B.x + 18, y = B.y + 102, w = B.w - 36, h = 372, cw = (w - 68) / 2, X = function (i) { return x + 28 + (i % 2) * (cw + 12); }, Y = function (i) { return y + 28 + Math.floor(i / 2) * STEP; }, oy = B.y + 548, cx = B.x + 40, cy = oy + 36, lx = X(1) + cw / 2;
    var cores = function (i) { return d.many(7, function (q) { return d.line('M' + (X(i) + cw - 46 + q * 6) + ' ' + (Y(i) + 10) + 'V' + (Y(i) + CH - 10 - (q % 3) * 7), '#9DB8E6', 1.6); }); };
    var cell = function (id, i, fill, s, sign) { return T.g(id, T.svg(T.box(X(i), Y(i), cw, CH, 6, fill, 1.3) + (sign ? T.tick(X(i) + cw - 25, Y(i) + CH / 2, 12) : cores(i))), X(i) + cw / 2, Y(i) + CH / 2); };
    var sec = function (id, s, n) { return T.g(id, T.svg(d.wedge(cx, cy, 27, 0, n / 12, d.c.red)) + T.t(cx + 50, cy - 26, s, 40, { b: 2, c: T.CLAY, lh: 1.15 })); };
    var mine = function (id, fill) { return '<div class="a" id="' + T.id(id) + '" style="inset:0">' + T.svg(T.box(X(1), oy, cw, CH, 6, fill, 1.3)) + '</div>'; };
    return T.top('h1', '8', 'places on this chip') + T.top('h2', '8 of 8', 'places are taken', T.CLAY) + T.top('h3', '', 'No error, only a wait', T.CLAY) + T.top('h5', '', 'No error, only a wait') + T.top('h4', '', 'The next one goes in')
      + T.svg(d.pins(x, y, w, h, 24, 21) + T.box(x, y, w, h, 12, d.c.blue, 1.8) + T.box(x + 16, y + 16, w - 32, h - 32, 6, '#fff', 1.2) + d.disc(x + 9, y + 9, 3.4, d.c.ink, 0) + Q.map(function (q, i) { return T.box(X(i), Y(i), cw, CH, 6, d.c.pale, 1.2, '#8EA3C6'); }).join(''))
      + Q.map(function (q, i) { return cell('a' + i, i, '#C6D9F6', '') + T.g('g' + i, cell('gb' + i, i, '#CFE8DF', '', 1)) + T.g('t' + i, T.row(X(i) + 14, Y(i), CH, q, 23, { b: 1 }), X(i) + cw / 2, Y(i) + CH / 2); }).join('')
      + T.g('ou', T.svg(d.line('M' + lx + ' ' + (y + h + 16) + 'V' + (y + h + 28), 0, 2.4) + d.line('M' + lx + ' ' + (oy - 14) + 'V' + oy, 0, 2.4) + d.line('M' + (lx + 3) + ' ' + (y + h + 34) + 'l25 15', d.c.red, 3.2) + d.disc(lx, y + h + 32, 4.5, '#fff', 2) + d.disc(lx, oy - 18, 4.5, '#fff', 2) + d.clock(cx, cy, 36)) + T.t(B.x + 2, oy - 34, 'Waits outside', 21, { c: T.MUT })) + sec('s1', '1 s', 1) + sec('s2', '2 s', 2) + sec('s3', '3 s', 3) + T.g('no', T.row(B.x + 2, oy, CH, 'Nobody waits', 23, { c: T.MUT }))
      + T.g('me', mine('m0', '#F6D5CB') + mine('m1', '#C6D9F6') + mine('m2', '#CFE8DF') + T.t(X(1), oy + 6, 'Where is<br>my card?', 23, { b: 2, w: cw, al: 'center', lh: 1.26 }), X(1) + cw / 2, oy + CH / 2);
  };
  sc = k.scr({ id: 'c1', open: 1, pair: 'cu12-bank', clean: 1, big: { x: 0 }, tag: 'Customer', app: 'Support chat', sad: [4, '@nothing'], three: [1, '@chip'], off: [6, '@inference'], cue: { want: ['An answer at once', [2, '@once']], got: ['3 s of nothing', [4, '@three']] }, ray: [1, '@runs'], panel: panel,
    chat: [{ from: 'AI model', it: ['How can I help?'], on: [1, '@support'] }, { me: ['Where is my card?'], on: [2, '@asks'] }, { it: ['On its way.'], on: [2, '@first'] }, { me: ['Where is my card?'], on: [3, '@asks'] }, { bad: 'No answer', on: [4, '@nothing'] }] });
  sc.play('h1', {}, [[3, '@taken', { o: 0 }, 180, 100]]); sc.play('h2', { o: 0 }, [[3, '@taken', { o: 1 }, 260, -100], [5, '@slow', { o: 0 }, 180, 100]]); sc.play('h3', { o: 0 }, [[5, '@slow', { o: 1 }, 260, -100], [6, '@inference', { o: 0 }, 10, 60]]); sc.play('h5', { o: 0 }, [[6, '@inference', { o: 1 }, 10, 60], [7, '@more', { o: 0 }, 180, 100]]); sc.play('h4', { o: 0 }, [[7, '@more', { o: 1 }, 260, -100]]);
  Q.forEach(function (q, i) {      // the places fill up. Later the answer in the last place is ready, and its place gets free
    var IN = [3, '@all', { s: 1, o: 1 }, 260, -650 - i * 90], last = i === 7, HOP = [[5, '@faster'], [6, '@work']].reduce(function (r, q) { return r.concat([[q[0], q[1], { y: -7 }, 200, 200 - i * 110], [q[0], q[1], { y: 0 }, 240, 200 - i * 110]]); }, []);      // the chip works all the time: a short wave over the places
    sc.play('a' + i, { s: .8, o: 0 }, [IN].concat(HOP, last ? [[7, '@more', { o: 0 }, 200, -900]] : [])); sc.play('t' + i, { s: .8, o: 0 }, [IN].concat(HOP, last ? [[7, '@more', { o: 0 }, 260, -900]] : []));
    sc.play('g' + i, { o: 0 }, last ? [[7, '@more', { o: 1 }, 260, -100], [7, '@more', { o: 0 }, 260, -900]] : [[8, '@waits', { o: 1 }, 260, -300 - i * 260]]);
  });
  sc.play('ou', { o: 0 }, [[4, '@wait', { o: 1 }], [7, '@same', { o: 0 }, 180]]); sc.play('s1', { o: 0 }, [[4, '@wait', { o: 1 }, 160, -200], [4, '@outside', { o: 0 }, 100, -150]]); sc.play('s2', { o: 0 }, [[4, '@outside', { o: 1 }, 160, -200], [4, '@three', { o: 0 }, 100]]); sc.play('s3', { o: 0 }, [[4, '@three', { o: 1 }, 160, -60], [7, '@same', { o: 0 }, 180]]);
  sc.play('me', { y: 20, o: 0 }, [[4, '@question', { y: 0, o: 1 }, 320], [7, '@same', { y: -172 }, 700]]); sc.play('no', { o: 0 }, [[7, '@same', { o: 1 }, 260, -700]]);
  sc.fade('m0', 1, [[7, '@same', 0, 300, -300]]); sc.fade('m1', 0, [[7, '@same', 1, 300, -200]]); sc.fade('m2', 0, [[7, '@each', 1, 300]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(8), s: t.light() + sc.html + t.name(84, 86, ['Inference', 'optimization'], ['More answers from the same chip,', 'and less wait for each user'], { on: 6, wait: '@inference+300' }, '@model', 92) + t.promise(92, 446, [['What the chip waits for', '@waits'], ['Find its limit', '@limit'], ['Repair the noon', '@repair']], 8) };
  };
})();
