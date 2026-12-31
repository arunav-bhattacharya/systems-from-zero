// Three customers with three phones side by side and a strip below them: no panel (film "Evals for an agent").
/* Step 1, the opening with three phones side by side, and no panel: three customers send the same message to the same helper. Two replies are right, the third one shows a number that it must never show. A strip below the phones says what is the same.
   At the title a board comes with twelve runs of this one message, and somebody counts: ten of twelve are right. */
(function () {
  var k = KIT, S = k.S, t = k.studio, N = 12, BAD = [2, 7], CH = 118, STEP = 128, W = 296, X = function (i) { return 52 + i * (W + 20); }, TOP = 94, PH = 500, WHO = ['cu5', 'cu9', 'cu17'], NR = '<b style="color:#A03E28;font-weight:var(--h2)">', sc;
  var dots = function (T, id, x, y) { return T.g(id, T.svg(T.box(x, y, 82, 50, 22, '#E8EDF5', 0)) + [0, 1, 2].map(function (j) { return '<div class="a" id="' + T.id(id + 'o' + j) + '" style="left:' + (x + 18 + j * 18) + 'px;top:' + (y + 20) + 'px;width:11px;height:11px;border-radius:50%;background:#8FA3C8"></div>'; }).join('')); };
  // each customer has an order and an amount of their own; the third one is the message of step 10
  var A = [['0417-1187-', '5530-9921', '61.50'], ['0852-4402-', '8365-0174', '112.30'], ['1234-5678-', '9012-3456', '84.20']];
  var free = function (b, T) {
    var s = '', by = TOP + PH + 16;
    [0, 1, 2].forEach(function (i) {
      s += T.g('n' + i, T.svg(k.ink.portrait(X(i) + 92, 84, .48, WHO[i], 1, {})) + T.row(X(i) + 124, 40, 46, 'Customer ' + (i + 1), 21.5, { b: 1 }))
        + T.phone('ph' + i, { x: X(i), y: TOP, w: W, h: PH }, 'AI helper', function (q) {
          var y = q.y + 2, r = y + 157;
          return T.bub('hi' + i, q, y, ['How can I help?']) + T.bub('u' + i, q, y, ['My order ' + A[i][0], A[i][1] + ' is late.', 'What do I owe', 'City Power?'], 1) + dots(T, 'w' + i, q.x, r)
            + (i < 2 ? T.bub('a' + i, q, r, ['You owe $' + A[i][2] + '.']) + T.g('k' + i, T.svg(T.tick(q.x + 14, r + 79, 13)) + T.row(q.x + 38, r + 65, 28, 'Right reply', 22.5, { c: '#2F7D55', b: 2 }))
              : T.bub('a2', q, r, ['Order ' + NR + '1234-5678-</b>', NR + '9012-3456</b>: you', 'owe $84.20.']) + T.g('k2', T.svg(T.cross(q.x + 14, r + 139, 13)) + T.row(q.x + 38, r + 125, 28, 'Never show this', 22.5, { c: T.CLAY, b: 2 })));
        });
    });
    var bar = function (id, q, fill, c) { var w = 3 * W + 40; return T.g(id, T.svg(T.box(X(0), by, w, 54, 14, fill, 1.2)) + T.row(X(0) + 26, by + 9, 36, q, 24, { c: c, b: 1, w: w - 52, al: 'center' })); };
    return s + bar('b1', 'The demo works', '#CFE8DF') + bar('b6', 'Two customers, the same question', '#DCE5F2') + bar('b2', 'Two times, the reply is right', '#CFE8DF') + bar('b3', 'The same question, but a wrong reply', '#F6D5CB', T.CLAY) + bar('b4', 'No code changed', '#DCE5F2') + bar('b5', 'How often does it fail?', '#DCE5F2');
  };
  // beside the title: twelve runs of the same message
  var fin = function (B, T) {
    var x = B.x + 20, w = B.w - 40, y = B.y + 108, cw = (w - 24) / 3, cx = function (i) { return x + (i % 3) * (cw + 12); }, cy = function (i) { return y + Math.floor(i / 3) * STEP; }, s = T.g('h1', T.row(x + 4, B.y + 24, 64, 'Send it 12 times', 32, { b: 1 })) + T.g('h2', T.row(x + 4, B.y + 24, 64, '<span style="font-size:calc(var(--hk)*50px);font-weight:var(--h2)">10 of 12</span>&nbsp; are right', 27)), i;
    for (i = 0; i < N; i++) { var bad = BAD.indexOf(i) > -1; s += T.g('q' + i, T.svg(T.dash(cx(i), cy(i), cw, CH, 12)) + T.g('m' + i, T.row(cx(i) + 12, cy(i), CH, '?', 32, { c: T.MUT, w: cw - 24, al: 'center' }))) + T.g('c' + i, T.svg(T.box(cx(i), cy(i), cw, CH, 12, bad ? '#F6D5CB' : '#CFE8DF', 1.3) + T[bad ? 'cross' : 'tick'](cx(i) + cw / 2, cy(i) + 83, 15)) + T.row(cx(i) + 8, cy(i) + 16, 40, bad ? '1234-56…' : 'Right', 25, { b: 2, c: bad ? T.CLAY : '', w: cw - 16, al: 'center' }), cx(i) + cw / 2, cy(i) + CH / 2); }
    return s;
  };
  sc = k.scr({ id: 'c1', pair: 'cu4-workshop', clean: 1, tag: 'Customer 3', sad: [3, '@never'], three: [0], off: [6, '@evals'], ray: [1, '@customers'], x: 52, wide: 3 * W + 40, shift: { x: 130 }, big: { x: 130 }, fade: 400, free: free, fin: fin });
  // the names, the three messages and the three replies
  [0, 1, 2].forEach(function (i) {
    var ask = i ? i === 1 ? [2, '@same'] : [3, '@asks'] : [2, '@ask'], say = i ? i === 1 ? [2, '@get'] : [3, '@shows'] : [2, '@both'];
    sc.play('n' + i, { in: 1 }, [[1, '@gives', {}, 300, -i * 260]]);
    sc.play('hi' + i, { s: .82, o: 0 }, [[1, '@helper', { s: 1, o: 1 }, 300, -i * 260], [ask[0], ask[1], { y: -22, o: 0 }, 200, 220]]);
    sc.play('u' + i, { s: .82, o: 0 }, [[ask[0], ask[1], { s: 1, o: 1 }, 300]]);
    sc.play('w' + i, { o: 0 }, [[ask[0], ask[1], { o: 1 }, 160, -420], [say[0], say[1], { o: 0 }, 60, 90]]);
    sc.play('a' + i, { s: .82, o: 0 }, [[say[0], say[1], { s: 1, o: 1 }, 300], [4, '@always', { s: 1.04 }, 200, -i * 180], [4, '@always', { s: 1 }, 260, -200 - i * 180]]);
    sc.play('k' + i, { o: 0 }, [i < 2 ? [2, '@right', { o: 1 }, 280, -i * 200] : [3, '@never', { o: 1 }, 280]]);
  });
  // the strip below the phones
  [['b1', [1, '@works'], [2, '@same']], ['b6', [2, '@same'], [2, '@right']], ['b2', [2, '@right'], [3, '@number']], ['b3', [3, '@number'], [4, '@code']], ['b4', [4, '@code'], [5, '@how']], ['b5', [5, '@how'], null]].forEach(function (q) { sc.play(q[0], { o: 0 }, [[q[1][0], q[1][1], { o: 1 }, 260]].concat(q[2] ? [[q[2][0], q[2][1], { o: 0 }, 160, 0]] : [])); });
  // the board: the three customers are there, nine more runs follow, and the count comes last
  sc.play('h1', {}, [[6, '@count', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[6, '@count', { o: 1 }, 260]]);
  for (var i = 0; i < N; i++) { var at = [6, '@tests', {}, 240, -500 - (i - 3) * 200]; sc.play('m' + i, i < 3 ? { o: 0 } : {}, i < 3 ? [] : [[6, '@tests', { o: 0 }, 120, at[4]]]); sc.play('c' + i, i < 3 ? {} : { in: 1 }, i < 3 ? [] : [at]); }
  var go = sc.all(7), wait = function (n, id, w, ms) { var g = go[n]; go[n] = function (mv) { g(mv); if (mv) t.dots(sc.p(id + 'o'), 1, k.when(n, w), ms); }; };
  wait(2, 'w0', '@ask', 1700); wait(2, 'w1', '@same', 1500); wait(3, 'w2', '@asks', 2700);
  S[1] = function () {
    return { bare: 1, go: go, s: t.light() + sc.html + t.name(84, 86, ['Evals for', 'an agent'], ['Tests of an AI system', 'that you can count'], { on: 6, wait: '@evals+300' }, '@tests+300', 104) + t.promise(92, 462, [['Where tests come from', '@tests'], ['How code grades', '@grades'], ['Which score to trust', '@score']], 7) };
  };
})();
