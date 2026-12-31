/* Step 1, the opening, in the studio look: a customer writes to a support app. The glass window fills from below, the card with the date is pushed over its upper edge, turns to clay and falls. The answer is wrong. Then the name of the topic and the promise. */
(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when, W = 410, H = 526, GAP = 89;
  var TALK = [['Thanks, I see it', 0], ['Is my card safe?', 1], ['Yes, it is safe', 0], ['My address is new', 1], ['Which address?', 0]], DATE = { icon: 'date', fs: 27, h: 70, w: 326, r: 25, d: 14, pad: 24 };
  // where the window stands: turned away, at the right, nearer to the viewer, in the middle, at the right again next to the name
  var A0 = { x: 1000, y: 312, z: -150, ry: -62, rx: 3 }, A = { x: 956, y: 312, ry: -40, rx: 3, s: .92 }, N = { x: 888, y: 322, ry: -38, rx: 3, s: .9 }, B = { x: 976, y: 318, ry: -38, rx: 3, s: .9 }, C = { x: 976, y: 312, ry: -40, rx: 3, s: .98 };
  // where the card with the date lies on the floor
  var FA = { x: 520, y: 606, z: 40, rx: 40, rz: -8, s: .94 }, FB = { x: 548, y: 606, z: 40, rx: 40, rz: -8, s: .94 }, FC = { x: 716, y: 612, z: 40, rx: 40, rz: -8 };
  var CUSTOMER = { pose: 'phone', top: '#4577CC', topD: '#3762AC', hair: '#35241B', cut: 'curly', pants: '#2A3350', pantsD: '#212940' }, HERE = { x: 186, y: 1000, z: 9.4 };
  S[1] = function () {
    var x = function (i) { var q = TALK[i], w = t.size(q[0], { fs: 26 }); return q[1] ? W / 2 - 46 - w / 2 : -W / 2 + 44 + w / 2; }, y = function (slot) { return -H / 2 + 85 + slot * GAP; };
    var at = function (i, slot, more) { return Object.assign({ x: x(i), y: y(slot), z: -22 }, more); }, inP = function (P, slot, z) { return t.on(P, { x: 0, y: y(slot), z: z }); };
    var s = t.light();
    s += t.person('c1p', CUSTOMER, { on: 0, off: 6 }, HERE) + t.person('c1q', Object.assign({}, CUSTOMER, { mood: 'sad' }), { on: 5, off: 6, wait: '@wrong' }, HERE);
    s += t.tag(100, 604, 'Customer', '', { on: 1, off: 6, wait: '@customer' });
    s += t.scene(t.caustic('c1f', 600, 96) + t.glass('c1w', W, H, TALK.map(function (q, i) { return t.card('c1m' + i, q[0], { kind: q[1] ? 'me' : 'you', fs: 26, h: 66 }); }).join('')) + t.shade('c1g', 380, 50, .18) + t.card('c1h', 'Refund by June 12', Object.assign({ kind: 'me' }, DATE)) + t.card('c1k', 'Refund by June 12', Object.assign({ kind: 'hot' }, DATE)), { on: 0 }, 'c1c');
    s += t.says(326, 58, ['An agent promised', 'my refund by June 12'], { on: 1, off: 2, wait: '@writes' }, { size: 30, tail: 40 });
    s += t.says(306, 44, ['When does', 'my refund come?'], { on: 4, off: 6, wait: '@asks' }, { size: 30, tail: 34 });
    s += t.note(N.x + 14, 612, 'What the model can read', { on: 2, off: 4, wait: '@space' });
    s += t.sheet(394, 202, 372, 198, 'Support app', { on: 4, off: 6, wait: '@refund' }, 1);
    s += t.typing('c1d', 426, 314, { on: 4, off: '5@says', wait: '@come' });
    s += t.words(425, 280, 46, ['7–10', 'business days'], { on: 5, off: 6, wait: '@seven' });
    s += t.sure(540, 276, { on: 5, off: 6, wait: '@sure' });
    s += t.stamp(626, 178, 'Wrong', { on: 5, off: 6, wait: '@wrong' });
    s += t.log(502, 420, 'app.log: 0 errors', { on: 5, off: 6, wait: '@no' });
    s += t.name(84, 86, ['Context', 'window'], ['All the text that a model', 'can read for one answer'], { on: 6, wait: '@context' }, '@all');
    s += t.promise(92, 494, [['What fills it', '@fills'], ['What falls out', '@falls'], ['How the facts stay in', '@keep']], 7);
    var hide = [0, { x: 0, y: 0, o: 0 }], foot = function (P) { var q = 1.2; return { x: 640 + (P.x - 640) * q, y: 302 + (P.foot || 288) * q, z: -300, s: (P.s || 1) * q }; }, under = function (F) { return { x: F.x + 4, y: F.y + 36 }; };
    // the window at rest with the first `n` messages. The newest one is at the bottom, `up` = the place of the first one when all five are there
    function rest(P, n) { t.move('c1w', false, [[0, P]]); t.move('c1f', false, [[0, foot(P)]]); TALK.forEach(function (q, i) { t.move('c1m' + i, false, [[0, i < n ? at(i, 4 - (n - 1 - i)) : at(i, 5, { o: 0 })]]); }); }
    // the date is blue in the window and clay on the floor
    function lies(F) { t.move('c1h', false, [hide]); t.move('c1k', false, [[0, F]]); t.move('c1g', false, [[0, under(F)]]); }
    function calm() { t.move('c1k', false, [hide]); t.move('c1g', false, [hide]); }
    // the window goes from P to Q after d ms, and the card on the floor goes with it
    function walk(mv, P, Q, F, G, d) { t.move('c1h', false, [hide]); [['c1w', P, Q], ['c1f', foot(P), foot(Q)], ['c1k', F, G], ['c1g', under(F), under(G)]].forEach(function (q) { t.move(q[0], mv, [[0, q[1]], [d, q[1], t.IO], [d + 1050, q[2]]]); }); }
    function lift(mv, F, a, z) { t.move('c1k', mv, [[0, F], [a, F, t.IO], [a + 320, Object.assign({}, F, { y: F.y - 28, z: z, rx: 23, rz: F.rz + 3 }), t.IO], [a + 900, F]]); }
    return { s: s, bare: 1, go: {
      0: function () { rest(A0, 0); calm(); t.move('c1h', false, [hide]); },
      1: function (mv) {
        rest(A, 0); calm(); t.move('c1w', mv, [[0, A0, t.OUT], [1700, A]]); t.move('c1f', mv, [[0, Object.assign(foot(A0), { s: .7 }), t.OUT], [1700, foot(A)]]);      // the window turns to the viewer
        var a = L(1, '@promised', 0), from = { x: 506, y: 122, z: 40, s: .96 };      // the card comes out of the words of the customer and drops to the bottom of the window
        t.move('c1h', mv, [[0, Object.assign({ o: 0 }, from)], [a, Object.assign({ o: 0 }, from)], [a + 120, from, t.IO], [a + 620, { x: 730, y: 214, z: 170, ry: -8, rz: 4 }, t.OUT], [a + 1400, inP(A, 4, 6)]]);
        if (mv) { t.sway('c1c', 35000, [[0, { ry: 0 }, 'ease-in-out'], [.5, { ry: -4, x: 6 }, 'ease-in-out'], [1, { ry: 1.5 }]]); ['c1p', 'c1q'].forEach(function (id) { t.sway(id, 35000, [[0, {}, 'ease-in-out'], [.3, { s: 1.025, x: -4 }, 'ease-in-out'], [.62, { x: 3 }, 'ease-in-out'], [1, {}]]); }); }
      },
      2: function (mv) {
        rest(N, 4); calm(); t.move('c1w', mv, [[0, A], [260, A, t.IO], [1200, N]]); t.move('c1f', mv, [[0, foot(A)], [260, foot(A), t.IO], [1200, foot(N)]]);
        // each new message comes in at the bottom and moves all others up
        var mid = Object.assign({}, N, { x: N.x + 12 }), e = Math.max(960, L(2, '@each', -300)), T = [e, e + 640, e + 1280, e + 1920], h = [[0, inP(A, 4, 6)], [260, inP(A, 4, 6), t.IO], [899, inP(mid, 4, 6)]];
        T.forEach(function (a, j) { h.push([a, inP(j ? N : mid, 4 - j, 6), t.IO], [a + 560, inP(N, 3 - j, 6)]); });
        t.move('c1h', mv, h);
        T.forEach(function (a, i) { var q = [[0, at(i, 4, { o: 0 })], [a, at(i, 4, { x: x(i) - 120, y: y(4) + 40, z: 190, o: 0 }), t.OUT], [a + 170, at(i, 4, { x: x(i) - 70, y: y(4) + 26, z: 120 }), t.OUT], [a + 560, at(i, 4)]]; T.slice(i + 1).forEach(function (b, j) { q.push([b, at(i, 4 - j), t.IO], [b + 560, at(i, 3 - j)]); }); t.move('c1m' + i, mv, q); });
      },
      3: function (mv) {
        rest(N, 5); lies(FA);
        var a = L(3, '@space', 0), f = L(3, '@falls', 120), top = t.on(N, { x: 0, y: -H / 2 + 17, z: 66 }), low = Object.assign({}, FA, { y: FA.y - 22, rx: 30, rz: -11 }), hot = a + 480;
        [0, 1, 2, 3].forEach(function (i) { t.move('c1m' + i, mv, [[0, at(i, i + 1)], [a, at(i, i + 1), t.IO], [a + 760, at(i, i)]]); });
        t.move('c1m4', mv, [[0, at(4, 4, { o: 0 })], [a, at(4, 4, { x: x(4) - 120, y: y(4) + 40, z: 190, o: 0 }), t.OUT], [a + 210, at(4, 4, { x: x(4) - 70, y: y(4) + 26, z: 120 }), t.OUT], [a + 760, at(4, 4)]]);
        // pushed over the upper edge it turns to clay, hangs there for a moment, tips to the viewer, falls and lands with weight
        var way = [[0, inP(N, 0, 6)], [a, inP(N, 0, 6), t.IO], [a + 760, top, 'ease-in-out'], [f - 40, Object.assign({}, top, { y: top.y - 5, rz: -2 }), t.IN], [f + 300, { x: 690, y: 132, z: 190, rx: -14, ry: 12, rz: -17 }, 'cubic-bezier(.4,.2,.8,.7)'], [f + 760, FA, t.OUT], [f + 900, low, t.IN], [f + 1040, FA]];
        if (mv) { t.move('c1h', true, way); t.tint('c1h', 'c1k', way, hot, 420); }
        t.move('c1g', mv, [[0, Object.assign({ o: 0 }, under(FA), { s: .6 })], [f + 300, Object.assign({ o: 0 }, under(FA), { s: .6 }), t.IN], [f + 760, under(FA)], [f + 1040, under(FA)]]);
        t.glow('c1wr', mv, L(3, '@full', -120), 1300);
      },
      4: function (mv) { rest(B, 5); walk(mv, N, B, FA, FB, 60); t.dots('c1d', mv, L(4, '@come', 0) * k.RATE, 2100); },
      5: function (mv) { rest(B, 5); lies(FB); lift(mv, FB, L(5, '@wrong', -350), 120); },
      6: function (mv) { rest(C, 5); walk(mv, B, C, FB, FC, 330); t.glow('c1wr', mv, L(6, '@window', 0), 1700); },
      7: function (mv) { rest(C, 5); lies(FC); lift(mv, FC, L(7, '@falls', 100), 110); }
    } };
  };
})();
