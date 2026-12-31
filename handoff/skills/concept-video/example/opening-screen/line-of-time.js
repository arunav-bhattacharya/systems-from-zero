// A line of one day; two cards hang on their hours: no panel (film "An honest report"). k.hours and k.mark are at the top.
/* Step 1, the opening: Zoe in the meeting with her manager, and beside her the line of one day, from 9:00 to 14:00 (no panel "Behind the scene"). Above the line stand the report and the helper. The report hangs on the run of 9:00, the manager looks at 13:00, and between them the code changed and the
   new test run stopped. Nobody saw it. At the title a full run comes at 14:00, and the report hangs on it. The numbers 87% and 20 of 23 are those of the later steps. k.hours = a line of time for each lesson. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  // ---- a line of time, for each lesson: k.hours(T, { x, w, y, from: 18, to: 32, each: 2, dark: [22, 30] }) -> { s: the picture, at: function (hour) = its x }. y = the upper edge of the line (12 high), the hours stand 18 below it.
  // Hours after midnight go on: 25 = 01:00. dark: from which hour to which hour the line is dark (the night). marks: the hours that have a name, in place of each. pad: 0 = 9:00 and not 09:00
  k.hours = function (T, o) {
    var at = function (h) { return o.x + (h - o.from) * o.w / (o.to - o.from); }, d = o.dark, y = o.y, M = o.marks || [], h, nm = function (h) { var m = Math.round(h * 60), s = ('0' + Math.floor(m / 60) % 24).slice(-2) + ':' + ('0' + m % 60).slice(-2); return o.pad === 0 ? s.replace(/^0(\d)/, '$1') : s; };
    if (!o.marks) for (h = o.from; h <= o.to; h += o.each || 2) M.push(h);
    return { at: at, name: nm, s: T.svg(T.box(o.x, y, o.w, 12, 6, '#A9C0E6', 0) + (d ? '<path d="M' + at(d[0]) + ' ' + y + 'H' + at(d[1]) + 'v12H' + at(d[0]) + 'z" fill="#24345A"/>' : '') + M.map(function (h) { return '<path d="M' + at(h) + ' ' + (y + 12) + 'v8" stroke="#52627F" stroke-width="2"/>'; }).join('')) + M.map(function (h) { return T.row(at(h) - 32, y + 20, 30, nm(h), o.z || 21, { w: 64, al: 'center', c: T.MUT }); }).join('') };
  };
  // a mark on this line: a card with the words, a pole down to the line, and a dot on it. x = its hour, v = the upper edge of the card. The pole stands 20 inside the card
  k.mark = function (T, id, x, v, w, s, o) { return T.g(id, T.svg('<path d="M' + x + ' ' + (o.top || v) + 'V' + (o.y + 6) + '" stroke="' + o.dot + '" stroke-width="' + (o.sw || 3) + '"/><circle cx="' + x + '" cy="' + (o.y + 6) + '" r="11" fill="' + o.dot + '" stroke="#fff" stroke-width="3"/>' + (o.dash ? T.dash(x - 20, v, w, 46, 11) : T.box(x - 20, v, w, 46, 11, o.fill, 1.4))) + T.row(x - 20, v, 46, s, 23, { w: w, al: 'center', b: 1, c: o.c })); };
  var Y = 590, WY = 68, WH = 284, RX = 480, QX = 856, WW = 340, V1 = 510, V2 = 436;
  var free = function (b, T) {
    var H = k.hours(T, { x: 500, w: 664, y: Y, from: 9, to: 14, each: 1, pad: 0 }), at = H.at, x = RX + 16, w = WW - 32, y = WY + 54, qx = QX + 16;
    var band = function (id, fill, inner) { return T.g(id, T.svg(T.box(x, y, w, 106, 12, fill, 1.3)) + inner); }, big = T.t(x + 16, y + 6, '100%', 54, { b: 2, lh: 1.1 }) + T.t(x + 16, y + 67, 'of the tests pass', 23);
    return T.svg(T.box(b.x, b.y, b.w, b.h, 20, '#FDFDFE', 1.5)) + H.s
      // the poles come first, the windows and the cards stand on them
      + T.g('p1', T.svg('<path d="M500 ' + (WY + WH) + 'V' + V1 + '" stroke="' + T.BLUE + '" stroke-width="4"/>')) + T.g('p2', T.svg('<path d="M500 ' + (WY + WH) + 'V' + V1 + '" stroke="#B24A31" stroke-width="6"/>')) + T.g('p3', T.svg('<path d="M' + at(13) + ' ' + (WY + WH) + 'V' + V1 + '" stroke="' + T.BLUE + '" stroke-width="4"/>'))
      + T.win('rw', RX, WY, WW, WH, 'Report', {}, band('r0', '#E8EFFA', T.t(x + 16, y + 12, 'My helper', 33, { b: 2 }) + T.t(x + 16, y + 65, 'It pays bills', 23)) + band('r1', '#CFE8DF', '') + band('r2', '#F6D5CB', '') + T.g('r3', big)
        + ['Money rules', 'Search', 'Answers'].map(function (q, i) { var v = y + 114 + i * 37; return T.g('v' + i, T.svg('<circle cx="' + (x + 14) + '" cy="' + (v + 18) + '" r="10" fill="none" stroke="#8EA3C6" stroke-width="2"/>')) + T.g('u' + i, T.svg(T.tick(x + 14, v + 18, 11))) + T.row(x + 38, v, 36, q, 23); }).join(''))
      + T.win('qw', QX, WY, WW, WH, 'Bill helper', {}, T.g('hi', T.row(qx, y - 2, 40, 'Ask me about a bill.', 23, { c: T.MUT })) + T.g('mg', T.svg(T.box(qx, y + 44, w, 58, 18, T.BLUE, 0)) + T.row(qx + 18, y + 44, 58, 'How much is the late fee?', 23, { c: '#fff' }), qx + w, y + 102)
        + T.g('an', T.svg(T.box(qx, y + 114, 190, 54, 18, '#E8EDF5', 0)) + T.row(qx + 18, y + 114, 54, 'I do not know.', 23), qx, y + 168) + T.g('no', T.svg(T.cross(qx + 13, y + 196, 12)) + T.row(qx + 36, y + 178, 36, 'Wrong', 24, { b: 2, c: T.CLAY })))
      + k.mark(T, 'k0', 500, V1, 180, 'From when?', { y: Y, dot: '#8EA3C6', dash: 1, c: T.MUT }) + k.mark(T, 'k1', 500, V1, 180, 'All tests pass', { y: Y, dot: '#2F7D55', fill: '#CFE8DF' })
      + k.mark(T, 'k2', at(10.5), V2, 140, 'New code', { y: Y, dot: T.BLUE, fill: '#C6D9F6' }) + k.mark(T, 'k3', at(11), V1, 196, 'Test run stops', { y: Y, dot: '#B24A31', fill: '#F6D5CB', c: T.CLAY })
      + k.mark(T, 'k4', at(13), V1, 184, 'Manager looks', { y: Y, dot: T.BLUE, fill: '#FFFFFF' })
      + T.g('ns', T.row(at(10.5) - 20, V2 - 58, 40, 'Nobody saw it', 25, { b: 2, c: T.CLAY })) + T.bar('od', RX, V2 - 58, 160, 46, 'Old number', { fill: '#B24A31', c: '#fff', b: 2, z: 23, mid: 1, sw: 0 });
  };
  // beside the title: the same day, one full run at 14:00, and the report hangs on it
  var fin = function (B, T) {
    var x = B.x + 20, w = B.w - 40, y = B.y + 20, YY = y + 526, H = k.hours(T, { x: x + 34, w: w - 68, y: YY, from: 9, to: 14, marks: [9, 11, 14], pad: 0, z: 23 }), at = H.at, CH = 330;
    var dot = function (h, c) { return '<circle cx="' + at(h) + '" cy="' + (YY + 6) + '" r="11" fill="' + c + '" stroke="#fff" stroke-width="3"/>'; };
    return H.s + T.svg(dot(9, '#8EA3C6') + dot(11, '#B24A31')) + T.g('d4', T.svg(dot(14, '#2F7D55')) + T.t(x, y + 372, 'One full run', 29, { b: 2, w: at(14) - x - 20, al: 'right' }) + T.t(x, y + 414, 'On the code of today', 23, { c: T.MUT, w: at(14) - x - 20, al: 'right' }))
      + [[9, '#B24A31'], [14, T.BLUE]].map(function (q) { return T.g('po' + q[0], T.svg('<path d="M' + at(q[0]) + ' ' + (y + CH) + 'V' + (YY - 8) + '" stroke="' + q[1] + '" stroke-width="6" stroke-linecap="round"/>')); }).join('')
      + T.svg(T.box(x, y, w, CH, 16, '#F3F6FB', 1.4)) + T.g('g0', T.svg(T.box(x, y, w, CH, 16, '#CFE8DF', 1.4))) + T.t(x + 24, y + 18, 'Report', 25, { c: T.MUT })
      + T.g('o0', T.t(x + 24, y + 46, '100%', 100, { b: 2, lh: 1.15, c: T.CLAY }) + T.t(x + 24, y + 178, 'An old number', 27, { c: T.CLAY })) + T.g('n0', T.t(x + 24, y + 46, '87%', 100, { b: 2, lh: 1.15 }) + T.t(x + 24, y + 178, '20 of 23 tasks pass', 27))
      + T.svg(T.dash(x + 20, y + 244, w - 40, 64, 12)) + T.bar('pl', x + 20, y + 244, w - 40, 64, '3 faults, a plan for each', { fill: '#FFFFFF', z: 26, r: 12, b: 1 });
  };
  sc = k.scr({ id: 'z1', pair: 'zoe-meeting', clean: 1, tag: 'Zoe, developer', sad: [3, '@wrong'], three: [0], off: [6, '@checkpoint'], cue: { want: ['100% are right', [2, '@hundred']], got: ['A wrong answer', [3, '@wrong']] }, ray: [0], x: 452, wide: 776, panelWidth: 452, shift: { x: -120 }, big: { x: -120 }, fade: 580, free: free, fin: fin });
  // the report and the ticks, then the question
  sc.fade('r0', 1, [[2, '@hundred', 0, 160]]); sc.fade('r1', 0, [[2, '@hundred', 1, 260], [5, '@not', 0, 300]]); sc.fade('r2', 0, [[5, '@not', 1, 300]]); sc.play('r3', { o: 0 }, [[2, '@hundred', { o: 1 }, 260, -120]]);
  [0, 1, 2].forEach(function (i) { sc.play('v' + i, {}, [[2, '@tests', { o: 0 }, 120, 140 - i * 220]]); sc.play('u' + i, { s: 1, o: 0 }, [[2, '@tests', { o: 1 }, 240, 140 - i * 220]]); });
  sc.play('p3', { o: 0 }, [[1, '@looks', { o: 1 }, 300, 200]]); sc.play('k4', { in: 1 }, [[1, '@looks', {}, 320, 100]]);
  sc.play('mg', { s: .84, o: 0 }, [[3, '@question', { s: 1, o: 1 }, 320, 200]]); sc.play('an', { s: .84, o: 0 }, [[3, '@answer', { s: 1, o: 1 }, 320]]); sc.play('no', { in: 1 }, [[3, '@wrong', {}]]);
  // the report hangs on the run of 9:00
  sc.play('p1', { o: 0 }, [[3, '@how', { o: 1 }, 300]]); sc.play('k0', { in: 1 }, [[3, '@how', {}, 320], [4, '@morning', { o: 0 }, 140, 60]]); sc.play('k1', { o: 0 }, [[4, '@morning', { o: 1 }, 280, -80]]);
  sc.play('k2', { in: 1 }, [[4, '@changed', {}, 340]]); sc.play('k3', { in: 1 }, [[4, '@test', {}, 340]]); sc.play('ns', { in: 1 }, [[5, '@nobody', {}, 320]]);
  sc.fade('p2', 0, [[5, '@still', 1, 400]]); sc.play('od', { s: .9, o: 0 }, [[5, '@old', { s: 1, o: 1 }, 320]]);
  // the board beside the title
  sc.play('d4', { in: 1 }, [[6, '@full', {}, 340]]); sc.play('po9', {}, [[6, '@report', { o: 0 }, 200, 100]]); sc.play('po14', { o: 0 }, [[6, '@report', { o: 1 }, 300, -100]]); sc.fade('g0', 0, [[6, '@report', 1, 300]]); sc.play('o0', {}, [[6, '@report', { o: 0 }, 160, 60]]); sc.play('n0', { o: 0 }, [[6, '@report', { o: 1 }, 280, -100]]); sc.play('pl', { in: 1 }, [[6, '@plan', {}, 340]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html + t.name(84, 86, ['Checkpoint'], ['One full run,', 'one honest report'], { on: 6, wait: '@checkpoint+700' }, '@full', 104) + t.promise(92, 400, [['Make one full run', '@run'], ['Write an honest report', '@report'], ['Plan a fix for each fault', '@plan']], 6) };
  };
})();
