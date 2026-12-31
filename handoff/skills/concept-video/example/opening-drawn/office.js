/* Step 1, the opening: Zoe in her office with her plan, a small machine of blocks: Chat, AI model, Tools, Pay. A payment of 12,500 dollars slides over all of them and lands in Pay. Then a gate of code stands in front of Pay. */
(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when, I = k.ink, P = { x: 356, y: 456, rx: -13, ry: -5 }, INK = '#16233F';
  var BX = [-236, -94, 48], NM = ['Chat', 'AI model', 'Tools'], TOP = -66, PAY = 236, U0 = BX[0];
  // the way of the payment, as a shift on the page
  var to = function (u, v, m) { var a = I.at(P, u, v, 10), b = I.at(P, U0, TOP, 10); return Object.assign({ x: a[0] - b[0], y: a[1] - b[1] }, m); }, box = function (w, h, o) { return I.svg(I.box(P, w, h, o)); };
  // the eyes of Zoe in her two pictures, measured in a detail of the picture (4 times as large, from x 1880, y 310)
  var E = function (q) { return q.map(function (v) { return [Math.round((1880 + v[0] / 4) * 50) / 100, Math.round((310 + v[1] / 4) * 50) / 100]; }); }, LID = [
    [[E([[250, 252], [285, 222], [325, 211], [365, 226], [405, 258], [438, 303], [385, 300], [300, 294], [262, 274]]), E([[250, 270], [335, 326], [438, 303]])], [E([[654, 328], [690, 284], [735, 264], [790, 270], [850, 298], [900, 338], [800, 343], [705, 337]]), E([[652, 330], [775, 376], [912, 343]])]],
    [[E([[262, 264], [295, 234], [338, 222], [378, 240], [415, 276], [448, 320], [390, 316], [310, 314], [276, 290]]), E([[262, 284], [345, 344], [448, 320]])], [E([[668, 350], [702, 312], [748, 298], [800, 306], [862, 332], [912, 374], [805, 382], [712, 368]]), E([[666, 352], [785, 412], [922, 377]])]]
  ].map(function (e, i) { return I.lids(e, ['#BE8250', '#BC7E4D'][i]); });
  S[1] = function () {
    var s = t.light(), html, mid = function (u, v) { return I.at(P, u, v, 10); };
    s += I.room('g1p', 'zoe-office', 'right', { on: 0 }, LID) + t.tag(440, 594, 'Zoe', 'developer', { on: 0, off: 6 });
    var pay = function (c) { return box(122, 48, { c: c, d: 46, r: 13, z: 14, at: [U0, TOP, 0] }); };
    html = I.svg('<ellipse cx="360" cy="520" rx="318" ry="12" fill="#5B7299" fill-opacity=".12"/>') + box(620, 15, { c: 'mist', d: 124, r: 7, z: 44, at: [0, 50, 0] })
      + NM.map(function (q, i) { return I.piece('g1b' + i, mid(BX[i], 0), box(128, 84, { c: ['sky', 'steel', 'sky'][i], d: 78, r: 16, z: 22, at: [BX[i], 0, 0] }) + I.word(P, q, 0, 22, 27, INK, BX[i])); }).join('')
      + I.piece('g1g', mid(146, -33), box(42, 152, { c: 'navy', d: 86, r: 12, z: 26, at: [146, -34, 0] })) + I.piece('g1y', mid(PAY, 16), box(130, 52, { c: 'white', d: 78, r: 14, z: 22, at: [PAY, 16, 0] }) + I.word(P, 'Pay', 16, 22, 27, INK, PAY))
      + I.piece('g1n', mid(U0, TOP), pay('blue') + '<div class="a" id="g1c" style="inset:0">' + pay('clay') + '</div>' + I.word(P, '$12,500', TOP, 14, 25, '#fff', U0));
    s += t.part('<div class="a" id="g1w" style="inset:0;transform-origin:356px 456px">' + html + '</div>', { on: 0 });
    s += t.tag(404, 444, 'Rule in code', '', { on: 7, wait: 0 });
    s += t.from(158, 74, 'Teammate', ['At most $10,000.', 'Which box says no?'], { on: 3, off: 6, wait: '@asks' }) + t.words(162, 194, 40, ['No box does.'], { on: 4, off: 6, wait: '@no' }) + t.stamp(560, 336, 'Paid', { on: 5, off: 6, wait: '@through' });
    s += t.name(84, 44, ['System design'], ['Which part does what,', 'and where each rule lives'], { on: 6, wait: '@system' }, '@which', 104) + t.promise(92, 292, [['Choose the parts', '@choose'], ['Give each rule a place', '@rule'], ['Know the price first', '@price']], 7);
    var no = { o: 0 }, here = {}, C = { x: -8, y: 136, s: .86 }, stop = to(62, TOP);
    // n: 0 the plan; 1 the payment lies in Pay, in clay; 2 the gate stands, and the payment waits in front of it
    function rest(n, sad, G) { t.move('g1w', false, [[0, G || here]]); BX.forEach(function (_, i) { t.move('g1b' + i, false, [[0, here]]); }); t.move('g1y', false, [[0, here]]); t.move('g1g', false, [[0, n === 2 ? here : no]]); t.move('g1n', false, [[0, n === 0 ? no : n === 1 ? to(PAY, -34) : stop]]); I.fade('g1c', 0, 0, 0, 0, n === 1 ? 1 : 0); I.fade('g1pq', 0, 0, 0, 0, sad ? 1 : 0); }
    function hop(id, a) { a = Math.max(0, a); t.move(id, true, [[0, here], [a, here, t.IO], [a + 240, { y: -12 }, t.IO], [a + 700, here]]); }
    return { s: s, bare: 1, go: {
      0: function () { rest(0); },
      1: function (mv) { rest(0); if (!mv) return; t.move('g1w', true, [[0, { x: -70, o: 0 }], [150, { x: -70, o: 0 }, t.OUT], [1250, here]]); I.blink('g1pl', [2.7, 7.4, 12.6, 16.2, 28.3, 32.4, 36.1], 38000); I.blink('g1pql', [19.8, 23.3], 38000); hop('g1b0', L(1, '@questions')); hop('g1y', L(1, '@pays')); t.sway('g1p', 38000, [[0, {}, 'ease-in-out'], [.5, { s: 1.035 }, 'ease-in-out'], [1, { s: 1.012 }]]); },
      2: function (mv) { rest(0); if (!mv) return; hop('g1b0', L(2, '@chat')); hop('g1b1', L(2, '@model')); hop('g1b2', L(2, '@tools')); hop('g1y', L(2, '@pays') - 200); },
      3: function () { rest(0); },
      4: function (mv) { rest(0, 1); if (mv) I.fade('g1pq', 1, L(4, '@no', -200), 380, 0, 1); },
      5: function (mv) { rest(1, 1); if (!mv) return; var g = L(5, '@twelve', 100), up = to(U0, TOP - 90), st = to(U0, TOP), ov = to(PAY - 30, TOP), d = g + 1650, e = to(PAY, -34); t.move('g1n', true, [[0, Object.assign({}, up, { o: 0 }), t.OUT], [180, up, t.IN], [560, st], [g, st, t.IO], [g + 1500, ov, t.IN], [d + 160, e, t.OUT], [d + 280, to(PAY, -42), t.IN], [d + 400, e]]); I.fade('g1c', 1, d + 60, 260, 0, 1); },
      6: function (mv) { rest(2, 0, C); if (!mv) return; var a = L(6, '@rule', 0), e = to(PAY, -34), st = to(U0, TOP); I.fade('g1pq', 1, 200, 420, 1, 0); t.move('g1w', true, [[0, here], [330, here, t.IO], [1300, C]]); t.move('g1n', true, [[0, e], [420, e, t.IO], [760, Object.assign({}, e, { o: 0 })], [1000, Object.assign({}, st, { o: 0 }), t.OUT], [1400, st], [a + 760, st, t.IO], [a + 1700, stop]]); I.fade('g1c', 1, 780, 40, 1, 0); t.move('g1g', true, [[0, { y: -120, o: 0 }], [a, { y: -120, o: 0 }, t.OUT], [a + 140, { y: -120 }, t.IN], [a + 500, here, t.OUT], [a + 590, { y: -7 }, t.IN], [a + 680, here]]); },
      7: function () { rest(2, 0, C); }
    } };
  };
})();
