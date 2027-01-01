/* Steps 3 and 4: the book at the town office and its photocopies, and Fernpay beside it. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY;
  S[3] = function () {
    var s = '', F = t.flights('s3'), M = t.movers('s3m'), X = [90, 505, 920], Y = 470, fly = function (b, w, i, d, ok) { F.add(b, L(b, '@' + w, d || 0), t.miniG(ok), i ? 'M735,350 C800,420 880,430 ' + (X[2] + 60) + ',500' : 'M735,350 C640,430 460,430 ' + (X[0] + 210) + ',500', 800); return t.land(w, d, 800); };
    // the town office: a counter with the book, a clerk, a copier
    s += part(k.under(640, 312, 134, 78, 1.06) + k.draw('CityOffice', 640, 312, 1.06), KP(O(0, 0, 0, ['1@town', '5@town']))) + part(k.draw('Figure', 590, 312, 1.1, { who: 'Helen', pose: 'stand' }), KP(O(0, 0)));
    s += part(k.halo(620, 340, 100, 50) + k.draw('BirthBook', 620, 356, .86), KP(O(1, '@original', '7@gone', ['1@book', '5@book']))) + part(k.draw('BirthBook', 620, 356, .86, { empty: 1 }), KP(t.now0(O(7, '@gone')))) + part(k.halo(762, 340, 50, 26) + k.draw('ShopCopier', 762, 356, 1.15, { sheet: 1 }), KP(O(2, '@photocopy', 0, ['5@photocopy'])));
    s += part(k.label(790, 124, 'Town office'), { on: 0, cls: 'keep' }) + part(k.label(508, 206, 'Clerk', [577, 258]), { on: 0, cls: 'keep' });
    s += part(k.halo(225, 300, 120, 60) + k.draw('TownSchool', 225, 320, 1.5), KP(O(2, '@school', 0, ['2@school']))) + part(k.label(225, 142, 'School'), { on: 2, cls: 'keep', wait: '@school' });
    s += part(k.halo(1055, 300, 110, 56) + k.draw('BankHouse', 1055, 320, 1.5), KP(O(2, '@bank', 0, ['2@bank', '3@bank']))) + part(k.label(1055, 142, 'Bank'), { on: 2, cls: 'keep', wait: '@bank' });
    // the three papers, from the front
    var q1 = fly(2, 'photocopy', 0, 0), q2 = fly(2, 'one', 1, 0), q5 = fly(5, 'photocopy', 1, 0, 1), q6 = fly(6, 'photocopies', 0, 0, 1); fly(6, 'photocopies', 1, 0, 1); var q7 = fly(7, 'no', 0, 0, 1);
    s += t.paper(X[1], Y, [[1, '@book', 'ok'], [6, '@wrong', 'bad'], [6, '@correct+250', 'ok'], [7, '@gone', 'gone']], 1);
    s += t.paper(X[0], Y, [[2, q1, 'ok'], [6, '@wrong', 'bad'], [6, q6, 'ok'], [7, '@lost', 'gone'], [7, q7, 'ok']]);
    s += t.paper(X[2], Y, [[2, q2, 'ok'], [3, '@wrong', 'bad'], [4, '@looks', 'pen'], [5, q5, 'ok'], [6, '@wrong', 'bad'], [6, q6, 'ok']]);
    s += p(t.GOOD(X[2] + 270, Y, 16), O(5, q5, 6)) + p(t.GOOD(X[2] + 270, Y, 16) + t.GOOD(X[0] + 270, Y, 16), O(6, q6, 7)) + p(t.GOOD(X[0] + 270, Y, 16), O(7, q7));
    s += t.tx(1055, 454, 'How do you repair it?', O(3, '@how', 4), SM(23)) + M.add(t.penG(0, 0, .8), [[4, '@pen', 1142, 566], [4, '@then', 1071, 550, 300], [4, '@looks', 1142, 566, 400], [5, 0, 1142, 566, 100, 0]]) + part(t.hl(920, 404, 270, 46) + t.box(920, 404, 270, 46, 'bad', 10) + text(1055, 435, 'only your word', SM(23, 'bad')) + t.BAD(1190, 406, 15), KP(t.now0(O(4, '@only', 5))));
    s += p(t.BAD(X[2] + 270, Y, 16), O(3, '@wrong', '4@looks')) + p(t.BAD(X[1] + 275, Y, 16), O(6, '@wrong', '6@correct+250')) + p(t.BAD(X[1] + 270, Y, 16), O(7, '@gone'));
    s += M.add(t.penG(0, 0, .8), [[6, '@then', X[1] + 222, 566], [6, '@correct', X[1] + 151, 550, 250], [6, '@first', X[1] + 222, 566, 300], [6, '@photocopies', X[1] + 222, 566, 200, 0]]);
    // you go from the bank to the town office
    s += M.add('<g class="obj">' + PRO.draw('Figure', 0, 0, 1.15, { who: 'Emma', pose: 'walk', flip: 1 }) + '</g>' + text(0, 26, 'you', SM(21)), [[5, '@you', 935, 408], [5, '@go', 858, 424, 900], [6, 0, 858, 424, 200, 0]]);
    s += p(t.flame(652, 372, 1.2), O(7, '@burns', '7@gone'));
    return t.end(s, 7, [M.go], F);
  };

  S[4] = function () {
    var s = '', F = t.flights('s4'), E = '5@build', i, y1 = 226, y2 = 480;
    s += part(k.label(0, 122, 'Town office', null, { left: 90 }), { on: 0, off: E, cls: 'keep' }) + part(k.label(0, 122, 'Fernpay', null, { right: 1200 }), { on: 1, off: E, cls: 'keep', wait: '@fernpay' });
    s += part(k.halo(290, y1, 150, 70) + k.draw('BirthBook', 290, y1 + 10, 1.05), KP(O(0, 0, E))) + t.lbl(290, y1 + 116, 'the book: the original', O(0, 0, E)) + t.paper(155, 420, [[0, 0, 'ok'], [5, '@build', null]]);
    s += t.arrow('M290,358 V396', 290, 402, 'd', O(0, 0, E), '#8A94A6');
    s += part(t.hl(760, 158, 440, 130) + '<g class="own"><rect x="760" y="158" width="440" height="130" rx="12" fill="#F7FAFE" stroke="#4F7FCB" stroke-width="2.400" stroke-dasharray="9 7"/></g>' + text(790, 196, 'the original: which place is it?', SZ(24, 'blue')), KP(t.now0(O(1, '@one', E))));
    s += p('<path class="own" d="M470,222 H736" stroke="#8FA3C4" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>', O(1, '@original', E)) + p('<path class="own" d="M446,504 H830" stroke="#8FA3C4" stroke-width="3" stroke-dasharray="3 9" stroke-linecap="round"/>', O(1, '@copies', E)) + t.lbl(600, 210, 'the original', O(1, '@original', E)) + t.lbl(640, 492, 'a copy', O(1, '@copies', E));
    var dx = 980 - t.PH.x - 115, dy = 410 - t.PH.y; s += part('<g transform="translate(' + dx + ' ' + dy + ')">' + t.phone(O(0, 0)) + '</g>', KP(t.now0(O(1, '@copies', E)))) + t.arrow('M980,296 V392', 980, 398, 'd', O(1, '@copies', E), '#8E78A8');
    s += part(t.penG(1062, 540, .95) + t.box(904, 580, 300, 46, 'bad', 10) + text(1054, 611, 'typed over the old sum', SM(22, 'bad')), KP(t.now0(O(2, '@pen', 3))));
    s += part(t.box(155, 602, 270, 44, 'blue', 10) + t.lockG(184, 621, .6, 0) + text(208, 632, 'never changes', SZ(23, 'blue')), KP(t.now0(O(3, '@never', E))));
    // all day: three sales come to the original, two come to the page
    ['@sells', '@all', '@miss'].forEach(function (w, i) { s += t.cell(790 + i * 134, 220, 120, 46, 'a sale', O(4, w, E), 'pay', SZ(22, 'pay')); });
    s += p(text(980, 262, '?', SM(54, 'blue')), O(1, '@one', 4)); var a = t.land('sells', 300, 700), b = t.land('must', 0, 700);
    F.add(4, L(4, '@sells', 300), t.mailG('a sale', 104, 'pay'), 'M850,290 C850,350 950,380 970,480', 700); F.add(4, L(4, '@must'), t.mailG('a sale', 104, 'pay'), 'M984,290 V480', 700);
    return F.out({ s: s + t.seq([[1, '@copies', 'a sum', 'pg'], [2, '@pen', 'typed', 'bad'], [3, 0, 'a sum', 'pg'], [4, 0, '0 sales', 'pg'], [4, a, '1 sale', 'pg'], [4, b, '2 sales', 'pg'], [5, '@build', null]], function (v, o, kd) { return t.cell(916, 512, 128, 44, v, o, kd, SZ(23, kd)); }) + part('<path class="own" d="M1122,272 C1122,330 1104,360 1090,392" fill="none" stroke="#C4674F" stroke-width="3.400" stroke-dasharray="8 8" stroke-linecap="round"/>' + t.BAD(1116, 334, 16), KP(t.now0(O(4, '@miss', E)))) + part(t.box(1108, 440, 92, 62, 'bad', 10) + text(1154, 466, 'one is', SM(20.5, 'bad')) + text(1154, 490, 'missing', SM(20.5, 'bad')), KP(t.now0(O(4, '@one', E))))
      + t.file(O(5, '@build', 0, ['5@small']), 0, ' ') + t.tx(640, 470, 'a very small Fernpay', O(5, '@small'), SM(29, 'blue')), dy: 0 }, 5);
  };
})();
