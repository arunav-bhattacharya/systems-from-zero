// A developer with the window on the laptop, and a panel with an object of its own.
/* Step 1, the opening in three parts: Helen at her kitchen table, the window on her laptop with three complaints, and behind the scene her support bot as the line plan of a metro: a line from the question to the answer. A closed roller shutter hides the way between them.
   Then the shutter goes up: five stations, one below the other, and each complaint goes from the window to its station, which turns red. */(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when, I = k.ink;
  // who writes, the complaint, a short reason, its stop, its moment
  var BAD = [['Billing team', '4 times the cost', 'For a question in Hindi', 0, [2, '@four']], ['Support agent', '“You get a refund”', 'Our rules do not permit it', 1, [3, '@promise']], ['Customer', '“Yes.” and “No.”', 'Same question, two times', 4, [4, '@two#2']]];
  var STOPS = [['Tokens', 'The text in small pieces'], ['Window', 'What fits into one call'], ['Attention', 'Which words count'], ['Scores', 'A chance for each piece'], ['One pick', 'Takes one of the pieces']];
  var OLD = ['When is my bill due?', 'I have a new card', 'Did my payment arrive?', 'Where is my receipt?'],
 CARD = 106, CH = 96, C0 = 54, CLAYBG = '#F8E4DC';
  // ---- the window: an inbox
  var body = function (b, T) {
    var x = b.x, w = b.w, y = b.y;
    return T.g('well', T.svg(T.tick(x + 14, y + 20, 13)) + T.row(x + 38, y, 40, 'Your bot works well', 23, { b: 1 }))
      + OLD.map(function (q, i) { var v = y + C0 + i * CARD; return T.g('o' + i, T.svg(T.box(x, v, w, CH, 13, '#E8EFFA', 1.2) + T.tick(x + 27, v + 70, 9)) + T.t(x + 16, v + 16, q, 24) + T.row(x + 44, v + 56, 28, 'Answered', 20.5, { c: '#2F7D55', b: 1 })); }).join('')
      + T.g('cnt', T.t(x, y - 1, '<span style="font-size:calc(var(--hk)*34px);font-weight:var(--h2);color:' + T.CLAY + '">3</span>&nbsp; complaints today', 23, { b: 1 }))
      + BAD.map(function (q, i) { var v = y + C0 + i * CARD; return T.g('m' + i, T.svg(T.box(x, v, w, CH, 13, CLAYBG, 1.2)) + T.t(x + 16, v + 7, q[0], 20.5, { c: T.MUT }) + T.t(x + 16, v + 32, q[1], 24, { b: 2, c: T.CLAY }) + T.t(x + 16, v + 62, q[2], 20.5)); }).join('')
      + T.g('log', T.svg(T.tick(x + 14, y + 386, 13)) + T.row(x + 38, y + 371, 30, 'The log shows no error', 21))
      + T.g('ask', T.svg(T.box(x + w - 246, y + 420, 246, 94, 20, T.BLUE, 0)) + T.t(x + w - 226, y + 434, 'Which part<br>has the fault?', 26, { c: '#fff', b: 1, lh: 1.26 }), x + w, y + 514);
  };
  // ---- the panel: the line plan. SX, SY = a station; a shutter lies over the five stations
  var SX = [24, 24, 66, 66, 66], SY = [198, 281, 364, 447, 530], QY = 112, AY = 614, DY = 144, DH = 438, LX = 34, TY = 2;
  var panel = function (B, T) {
    var d = T.d, X = function (i) { return B.x + SX[i]; }, Y = function (i) { return B.y + SY[i]; }, w = B.w, cx = w / 2, way = 'M' + X(0) + ' ' + (B.y + QY) + 'V' + (Y(1) + 20) + 'L' + X(2) + ' ' + (Y(2) - 21) + 'V' + (Y(4) + 21) + 'L' + X(0) + ' ' + (B.y + AY - 21) + 'V' + (B.y + AY);
    var end = function (y, s) { return T.svg(T.box(X(0) - 21, y - 7, 42, 14, 3, '#fff', 3)) + T.row(X(0) + LX, y - 20, 40, s, 24, { b: 2 }); };
    return T.top('h1', '', 'Your support bot') + T.top('h2', '', 'Five stops')
      + T.svg(d.line(way, T.INK, 15) + d.line(way, T.BLUE, 12)) + end(B.y + QY, 'Question') + end(B.y + AY, 'Answer')
      + T.g('in', STOPS.map(function (q, i) { return T.svg(d.disc(X(i), Y(i), 17, '#fff', 3.4)) + '<div class="a" id="' + T.id('e' + i) + '" style="inset:0">' + T.svg(d.disc(X(i), Y(i), 17, d.c.clay, 4.4, d.c.red)) + '</div>' + T.row(X(i) - 17, Y(i) - 17, 34, i + 1, 21, { b: 2, w: 34, al: 'center' }) + T.row(X(i) + LX, Y(i) - 31, 34, q[0], 25, { b: 2 }) + '<div class="a" id="' + T.id('d' + i) + '" style="inset:0">' + T.row(X(i) + LX, Y(i) + TY, 32, q[1], 20.5, { c: T.MUT }) + '</div>'; }).join(''))
      + '<div class="a" style="left:' + B.x + 'px;top:' + (B.y + DY) + 'px;width:' + w + 'px;height:' + DH + 'px;overflow:hidden">'
      + T.g('door', T.svg(T.box(1, 1, w - 2, DH - 2, 3, '#DCE6F6', 1.8) + d.many(17, function (i) { return d.line('M2 ' + (25 + i * 24) + 'H' + (w - 2), '#8EA3C6', 1.3); }) + T.box(1, DH - 29, w - 2, 28, 3, d.c.mid, 1.8) + T.box(cx - 34, DH - 20, 68, 10, 5, '#fff', 1.4) + T.box(cx - 132, 84, 264, 244, 6, '#fff', 1.6) + [[-120, 96], [120, 96], [-120, 316], [120, 316]].map(function (q) { return d.disc(cx + q[0], q[1], 3.2, d.c.mid, 1.1); }).join('') + d.lock(cx, 156, 3))
        + T.row(0, 236, 34, 'The door is closed', 24, { b: 1, w: w, al: 'center' }) + T.row(0, 272, 30, 'Nobody sees the parts', 21, { c: T.MUT, w: w, al: 'center' })) + '</div>'
      + BAD.map(function (q, i) { var x = X(q[3]) + LX, v = Y(q[3]) + TY; return T.g('k' + i, T.svg(T.box(x, v, Math.round(k.tw2(q[1], 21, 600)) + 30, 34, 6, '#B24A31', 1.2)) + T.row(x + 14, v, 34, q[1], 21, { c: '#fff', b: 1 })); }).join('');
  };
  var sc = KIT.scr({ id: 'r1', open: 1,
 pair: 'helen-home', clean: 1, title: 'Support inbox', tag: 'Helen, developer', sad: [3, '@promise'], three: [0], off: [6, '@question'], cue: { want: ['One clear answer', [4, '@same']], got: ['Two different answers', [4, '@two']] }, ray: [1, '@support'],
    x: 506, wide: 332, panelWidth: 350, shift: { x: -96 }, big: { x: 0 }, fade: 580, end: { x: -100, y: 0, s: 1 }, body: body, panel: panel });
  // each complaint takes the place at the top and pushes the answered questions down. The last one goes when the log comes
  OLD.forEach(function (_, i) { sc.play('o' + i, {}, BAD.map(function (q, n) { return [q[4][0], q[4][1], { y: (n + 1) * CARD, o: i + n + 1 > 3 ? 0 : 1 }, 420, 160]; }).concat([[5, '@no', { o: 0 }, 180, 200]])); });
  S[1] = function () {
    var s = t.light() + sc.html + t.name(84, 86, ['The five', 'stops'], ['The path of a request,', 'from question to answer'], { on: 6, wait: '@question+650' }, '@answer+400', 104) + t.promise(92, 462, [['Name the stop', '@name'], ['Measure it', '@measure'], ['Repair it', '@repair']], 7);
    var NO = { o: 0 }, ON = {};
    // a thing of the window or of the panel that comes in at a word (at) in sentence b, and goes away again in sentence b2
    var show = function (id, j, mv, on, off, from) {
      var a = mv && j === on[0], z = mv && off && j === off[0], seen = j >= on[0] && !(off && j >= off[0]), F = Object.assign({ o: 0 }, from);
      var w = a || z ? L(a ? on[0] : off[0], a ? on[1] : off[1], a ? 100 : 0) : 0; t.move(id, a || z, a && z ? [[0, F], [w, F, t.OUT], [w + 300, ON], [L(off[0], off[1], 0), ON], [L(off[0], off[1], 0) + 180, NO]] : a ? [[0, F], [w, F, t.OUT], [w + 340, ON]] : z ? [[0, ON], [w, ON], [w + 180, NO]] : [[0, seen ? ON : NO]]);
    };
    var draw = function (j, mv) {
      var h = 'r1h', b = sc.box, d = sc.screen;
      var td = mv && j === 1 ? L(1, '@today', 0) : 0; t.move(h + 'well', td > 0, td ? [[0, ON], [td, ON], [td + 260, NO]] : [[0, j ? NO : ON]]);
      show(h + 'cnt', j, mv, [1, '@three'], 0, { y: 10 }); BAD.forEach(function (q, i) { show(h + 'm' + i, j, mv, q[4], 0, { y: 22 }); });
      show(h + 'log', j, mv, [5, '@no'], 0, { y: 8 }); show(h + 'ask', j, mv, [5, '@know'], 0, { s: .82 });
      sc.each(function (n) {
        [2, 3].forEach(function (i) { I.fade(n + 'e' + i, 0, 0, 0, 0, 0); });
        var a6 = mv && j === 6, o = a6 ? L(6, '@opens', 100) : 0, open = j >= 6;
        t.move(n + 'h1', a6, a6 ? [[0, ON], [o + 200, ON], [o + 360, NO]] : [[0, open ? NO : ON]]); t.move(n + 'h2', a6, a6 ? [[0, NO], [o + 320, NO], [o + 520, ON]] : [[0, open ? ON : NO]]);
        t.move(n + 'in', a6, a6 ? [[0, NO], [Math.max(1, o - 20), NO], [o, ON]] : [[0, open ? ON : NO]]);
        t.move(n + 'door', a6, a6 ? [[0, ON], [o, ON, t.IO], [o + 640, { y: -DH }], [o + 641, { y: -DH, o: 0 }]] : [[0, open ? NO : ON]]);
        // each complaint goes from its card in the window to its stop
        BAD.forEach(function (q, i) {
          var w = o + 640 + i * 340, F = { x: d.x + 20 - (b.x + SX[q[3]] + LX), y: d.y + 68 + C0 + i * CARD + 28 - (b.y + SY[q[3]] + TY) }, F0 = Object.assign({ o: 0 }, F);
          t.move(n + 'k' + i, a6, a6 ? [[0, F0], [w, F0], [w + 60, F, t.IO], [w + 720, ON]] : [[0, open ? ON : NO]]); I.fade(n + 'd' + q[3], a6 ? 1 : 0, w + 420, 200, 1, open ? 0 : 1); I.fade(n + 'e' + q[3], a6 ? 1 : 0, w + 640, 200, 0, open ? 1 : 0);

        });
      });
    };
    var go = {}; for (var j = 0; j < 8; j++) (function (j) { go[j] = function (mv) { sc.go(j, mv); draw(j, mv); }; })(j);
    return { s: s, bare: 1, go: go };
  };
})();
