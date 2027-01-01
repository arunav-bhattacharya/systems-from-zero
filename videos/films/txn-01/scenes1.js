/* Steps 2 to 7: the report, the night, 80, 120, and the two rooms with the photo. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM;

  S[2] = function () {
    var s = '', F = t.flights('s2'), i, hx = [664, 860, 1060], ry = function (i) { return 190 + i * 46; };
    s += W.who('Grace', 170, 226, 1.3, O(0, 0, 5, ['1@grace'])) + t.cell(290, 104, 300, 52, 'Fernpay', O(1, '@fernpay', 5, ['1@fernpay']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' }) + t.tx(290, 194, 'an app with your money', O(1, '@app', 5), B);
    [0, 1, 2, 3].forEach(function (i) { s += p(t.phG(140 + i * 130, 430, 2.1, ''), O(1, L(1, '@customers', i * 120 - 200), 5)); }); s += t.tx(335, 556, '1,000 customers', O(1, '@customers', 5), SM(28));
    // the table
    s += p('<rect class="sheet" x="640" y="104" width="560" height="290" rx="14"/>' + k.known('table', 676, 134, 36) + text(704, 143, 'accounts', B) + ['customer', 'name', 'balance'].map(function (q, i) { return text(hx[i], 180, q, { s: 'font-size:20.5px;fill:#4A5670' }); }).join(''), O(2, 0));
    var ro = function (i, a, kind, o) { return part(t.hl(656, ry(i), 528, 38) + t.box(656, ry(i), 528, 38, kind, 6) + a.map(function (q, j) { return text(hx[j], ry(i) + 27, q, { s: 'font-size:22px;font-weight:650' }); }).join(''), KP(t.now0(o))); };
    s += p(t.box(656, ry(0), 528, 38, 'off', 6) + t.box(656, ry(1), 528, 38, 'off', 6), O(2, 0, 3)) + t.ring(1050, ry(0) + 1, 130, 36, O(2, '@balance', 3), '#3F7BD8') + p(text(1060, ry(0) + 27, 'money', { s: 'font-size:22px;font-weight:650' }) + text(664, ry(0) + 27, 'one account = one row', { s: 'font-size:22px;font-weight:650' }), O(2, '@row', 3));
    s += ro(0, ['Ivy', 'main', '50'], 'main', O(3, L(3, '@ivy', 300), 0, ['3@main'])) + ro(1, ['Ivy', 'savings', '50'], 'sav', O(3, '@fifty#2', 0, ['3@savings']));
    s += p('<g class="obj">' + k.ink.portrait(966, 158, .5, 'cu14', 1, {}) + '</g>' + text(998, 144, 'Ivy', B), O(3, '@ivy'));
    s += [2, 3].map(function (i) { return p(t.box(656, ry(i), 528, 38, 'old', 6) + text(hx[0], ry(i) + 27, i === 2 ? 'and 999 more' : 'customers', { s: 'font-size:22px;fill:#4A5670' }) + text(hx[1], ry(i) + 27, i === 2 ? 'main' : 'savings', { s: 'font-size:22px;fill:#4A5670' }) + text(hx[2], ry(i) + 27, '50', { s: 'font-size:22px;fill:#4A5670' }), O(4, L(4, '@all', (i - 2) * 160))); }).join('');
    s += t.two(640, 412, 330, 84, '2,000 x 50 dollars', '= 100,000', O(4, '@together', 0, ['4@hundred']), 'blue', [21, 29]) + t.bankF(1030, 458, .82, O(4, '@same', 0, ['4@bank'])) + t.tx(1086, 448, 'the bank:', O(4, '@bank'), SZ(21)) + t.tx(1086, 482, '100,000', O(4, '@bank'), SZ(26));
    // the report prints
    s += p('<rect class="sheet" x="80" y="104" width="540" height="392" rx="14"/>' + text(104, 142, 'the report', B), O(5, 0)) + part(t.hl(118, 168, 144, 124) + t.printerG(190, 236, 1.2), KP(O(5, 0, 0, ['5@report'])));
    var PX = [310, 460], n = 4; ['main', 'savings'].forEach(function (q, j) { s += t.tx(PX[j] + 46, 190, q, O(6, j ? '@savings' : '@main', 0, []), SM(22, j ? 'sav' : 'main')); });
    for (i = 0; i < 4; i++) { var a = i === 0 ? L(5, '@page') : i === 1 ? L(5, '@one') : L(6, '@main', (i - 2) * 260); s += p(t.pageG(PX[0] + i * 10, 204 + i * 11, 'main'), O(i < 2 ? 5 : 6, a + 340)); F.add(i < 2 ? 5 : 6, Math.max(0, a - 260), t.qd('blue'), 'M250,176 C290,152 330,152 400,152 H570 C620,152 636,' + (ry(i < 2 ? 0 : 2) + 19) + ' 650,' + (ry(i < 2 ? 0 : 2) + 19), 420); }
    for (i = 0; i < 4; i++) { var b = L(6, '@savings', i * 200); s += p(t.pageG(PX[1] + i * 10, 204 + i * 11, 'sav'), O(6, b + 300)); F.add(6, b - 100, t.qd('blue'), 'M250,290 C270,324 300,324 340,324 H580 C620,324 632,' + (ry(i < 1 ? 1 : 3) + 19) + ' 650,' + (ry(i < 1 ? 1 : 3) + 19), 380); }
    s += t.cell(104, 340, 492, 48, 'one question and one page for each account', O(5, '@each', 0, ['5@one']), 'blue', SZ(22, 'blue')) + t.cell(104, 412, 492, 60, 'last line: the sum of the pages', O(6, '@adds', 0, ['6@adds']), '', SZ(24));
    k.dir = ''; s += t.conAt(640, 514, 560, 0, 2, 'one query, a test', [['SELECT sum(balance) FROM accounts;', O(7, '@query', 0, ['7@sum'])], [' 100000', O(7, '@sum'), 'g']], O(7, 0), 26) + t.cell(80, 514, 260, 114, 'easy, but no pages', O(7, '@easy', 0, ['7@easy']), '', SZ(23)) + t.two(360, 514, 260, 114, 'the office needs', 'each page too', O(7, '@office', 0, ['7@page']), 'blue', [23, 23]);
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[3] = function () {
    var s = '', F = t.flights('s3'), i, M = [], X0 = 250, X1 = 1130, sx = function (v) { return X0 + (X1 - X0) * v / 4; };
    for (i = 1; i < 11; i++) M.push([(i < 10 ? ' ' + i + '  ' : ' 10 ') + '        100,000', O(1, L(1, '@ten', i * 110)), 'out']);
    k.dir = ''; s += t.conAt(80, 104, 400, 0, 10, 'ten mornings, a test', M, O(0, 0), 25) + p(t.sunG(524, 142, 1.35) + text(560, 151, 'morning', SZ(24)), O(1, 0, 2)) + t.cell(500, 190, 280, 52, '10 of 10 are right', O(1, '@each', '2@night', ['1@each']), 'ok');
    s += p(t.moonG(524, 142, 1.1) + text(560, 151, 'night, 02:00', SZ(24)), O(2, '@night')) + part('<circle class="hl" cx="748" cy="142" r="33"/>' + t.stcG(748, 142, 26, 2, 0), KP(O(2, '@two')));
    s += p('<rect class="sheet" x="800" y="104" width="400" height="312" rx="14"/>' + k.known('schedule', 836, 138, 38) + text(866, 146, 'planned transfers, 02:00', SZ(22)), O(2, '@starts')) + [1, 2, 3, 4].map(function (i) { return p(t.box(820, 174 + i * 46, 360, 38, 'old', 6) + '<path class="own" d="M836,' + (193 + i * 46) + ' h' + [0, 190, 230, 160, 210][i] + '" stroke="#A3AEC2" stroke-width="5" stroke-linecap="round"/>', O(2, L(2, '@planned', i * 90))); }).join('');
    s += p(t.box(820, 174, 360, 38, 'old', 6) + '<path class="own" d="M836,193 h210" stroke="#A3AEC2" stroke-width="5" stroke-linecap="round"/>', O(2, '@planned', '3@ivy')) + part(t.hl(820, 174, 360, 38) + t.box(820, 174, 360, 38, 'blue', 6) + text(834, 200, 'Ivy: 20 dollars, savings to main', { s: 'font-size:21px;font-weight:650' }), KP(O(3, '@ivy', 0, ['3@twenty'])));
    // what is different
    s += t.sheet(80, 434, 550, 196, O(1, '@sum', 4)) + p(t.sunG(124, 478, 1.2) + text(160, 487, 'morning', SZ(25)), O(1, '@sum', 4)) + t.cell(104, 522, 502, 84, 'only the report runs', O(1, '@sum', 4), '', SZ(25));
    s += t.sheet(650, 434, 550, 196, O(2, 0, 4)) + p(t.moonG(694, 478, 1) + text(730, 487, 'night: what is different?', SZ(25)), O(2, 0, 4)) + t.cell(674, 522, 240, 84, 'the report', O(2, '@night', 4), '', SZ(25)) + t.two(934, 522, 242, 84, 'and the planned', 'transfers', O(2, '@transfers', 4, ['2@planned']), 'blue', [23, 23]);
    // four seconds
    s += t.sheet(80, 434, 1120, 118, O(4, 0, 0, ['4@report'])) + t.tx(104, 472, 'the report', O(4, 0), SZ(22)) + p('<path class="own" d="M' + X0 + ',500 H' + X1 + '" stroke="#9AA7BF" stroke-width="4" stroke-linecap="round"/>' + [0, 1, 2, 3, 4].map(function (v) { return '<path class="own" d="M' + sx(v) + ',491 v18" stroke="#4A5670" stroke-width="3" stroke-linecap="round"/>' + text(sx(v), 537, v + ' s', { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }); }).join(''), O(4, '@four')) + p('<path class="own" id="rp3" d="M' + X0 + ',500 H' + X1 + '" stroke="#4F7FCB" stroke-width="9" stroke-linecap="round"/>', O(4, '@seconds')) + t.tx(104, 506, '2,000', O(4, '@all'), SZ(21)) + t.tx(104, 533, 'accounts', O(4, '@all'), SZ(21));
    [1.1, 2.9].forEach(function (v, i) { var at = L(5, '@transfer', i * 700); F.add(5, at, t.coinG(i ? 10 : 20, 17), 'M' + sx(v) + ',400 V470', 420); s += p('<g transform="translate(' + sx(v) + ' 470)">' + t.coinG(i ? 10 : 20, 17) + '</g>', O(5, at + 440)); });
    s += t.cell(500, 434, 300, 0.1, '', O(9), '').replace(/^.*$/, '') + t.tx(560, 474, 'about 2 transfers in each report', O(5, '@two#2', 0, ['5@report']), SZ(21, 'blue')).replace('x="560"', 'x="518"');
    // three nights
    s += t.conAt(500, 258, 280, 0, 3, 'three nights', [[' 1         ' + t.red('99,955'), O(6, '@99955', 0, []), 'out'], [' 2         ' + t.red('99,970'), O(6, '@99970'), 'out'], [' 3        ' + t.red('100,010'), O(6, '@100010'), 'out']], O(6, 0), 30);
    s += p([0, 1].map(function (i) { return '<path class="own" d="M750,' + (316 + i * 30) + ' v16 m-6,-7 l6,7 l6,-7" fill="none" stroke="#FFA79C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'; }).join(''), O(7, '@little')) + p('<path class="own" d="M750,393 v-16 m-6,7 l6,-7 l6,7" fill="none" stroke="#FFA79C" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>', O(7, '@much'));
    s += t.cell(80, 572, 265, 56, 'too little', O(7, '@little'), 'bad') + t.cell(365, 572, 265, 56, 'too much', O(7, '@much'), 'bad') + t.cell(650, 572, 550, 56, 'maybe only the sum is wrong', O(7, '@maybe', 0, ['7@sum']), 'blue') + p(t.lensG(690, 598, .8), O(7, '@sum'));
    return F.out({ s: s, dy: 0 }, 7);
  };

  // ---- two consoles and the two accounts. way: 'sm' = from savings to main, 'ms' = back
  var CT = 'first console: the report, shortened', CI = 'second console: Ivy, shortened';
  t.CT = CT; t.CI = CI;
  S[4] = function () {
    var s = '', F = t.flights('s4'), T1 = L(3, '@reads', -200), T2 = L(6, '@reads', -500), mv = L(4, '@main', -700);
    s += t.st(O(0, 0), ['1@accounts'], ['1@accounts']) + t.bal('main', 50, O(0, 0, '4@main')) + t.bal('savings', 50, O(0, 0, '4@main')) + t.sumR('100', O(1, '@two'));
    k.dir = ''; s += t.con(1, 236, 7, CT, [[Q.selM, O(3, T1), 0, { typ: 'ty4a', at: T1 }], [t.val(50), O(3, t.at(3, T1 + 2000, '@fifty'), 0, ['3@fifty', '7@fifty']), 'g'], [Q.selS, O(6, 0), 0, { typ: 'ty4b', at: 40 }], [t.val(30), O(6, t.at(6, 2000, '@thirty'), 0, ['6@thirty', '7@thirty']), 'g']], O(1, '@consoles', 0, ['1@consoles', '3@first', '6@first']), 26);
    s += t.con(2, 236, 7, CI, [[Q.begin, O(4, L(4, '@second', 300))], [t.upd('- 20', 'savings'), O(4, '@moves', 0, [])], [t.upd('+ 20', 'main'), O(4, '@dollars')], [Q.commit, O(4, '@main', 0, [])]], O(1, L(1, '@consoles', 250), 0, ['1@consoles', '4@second']), 26);
    s += [[80, 3, '@first'], [650, 4, '@second']].map(function (q) { return W.cmd(q[0] + 12, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(1, '@consoles', q[1])); }).join('');
    s += t.cell(80, 500, 1120, 56, 'here you type commands for the database', O(2, '@type', 3, ['2@commands']), 'blue');
    t.coin(F, 4, mv, 'sm', 640); s += t.bal('savings', 30, O(4, '@main')) + t.bal('main', 70, O(4, '@main'));
    s += t.cell(650, 500, 550, 56, '70 + 30 = 100', O(5, '@seventy', 0, ['5@hundred']), 'ok', SZ(28, 'ok'));
    s += t.cell(80, 500, 550, 56, '50 + 30 = 80', O(7, '@fifty', 0, ['7@eighty']), 'bad', SZ(28, 'bad'));
    s += t.tl(600, [[1, 'read main: 50', O(3, t.at(3, T1 + 2100, '@fifty'), 0, ['7@before'])], [2, 'the transfer: 20 dollars', O(4, '@main', 0, ['7@money'])], [1, 'read savings: 30', O(6, t.at(6, 2100, '@thirty'), 0, ['7@after'])]], O(3, '@first'));
    return k.typed(F.out({ s: s, dy: 0 }, 7), 7);
  };

  S[5] = function () {
    var s = '', F = t.flights('s5'), i, X = function (v) { return 290 + v * 170; }, tr = L(2, '@savings', -700);
    s += t.st(O(0, 0)) + t.bal('main', 70, O(0, 0, '1@fifty')) + t.bal('savings', 30, O(0, 0, '1@fifty')) + t.bal('main', 50, O(1, '@fifty', '2@savings')) + t.bal('savings', 50, O(1, '@fifty', '2@savings')) + t.bal('main', 30, O(2, '@savings')) + t.bal('savings', 70, O(2, '@savings')) + t.sumR('100', O(0, 0));
    k.dir = ''; s += t.con(1, 236, 7, CT, [[Q.selM, O(2, '@reads')], [t.val(50), O(2, '@fifty', 0, ['2@fifty', '3@fifty', '4@counted']), 'g'], [Q.selS, O(3, 0)], [t.val(70), O(3, '@seventy', 0, ['3@seventy', '4@counted']), 'g']], O(0, 0, 5, ['2@first']), 26);
    s += W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(0, 0, '2@reads'));
    s += t.con(2, 236, 7, CI, [[Q.begin, O(2, '@then')], [t.upd('- 20', 'main'), O(2, '@twenty')], [t.upd('+ 20', 'savings'), O(2, '@go')], [Q.commit, O(2, '@savings')]], O(0, 0, 5, ['2@then']), 26) + W.cmd(662, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(0, 0, '2@then'));
    t.coin(F, 2, tr, 'ms', 640);
    s += t.cell(650, 500, 550, 56, 'now from main to savings', O(1, '@turns', 5, ['1@around']), 'blue') + t.cell(80, 500, 550, 56, '50 + 70 = 120', O(3, '@fifty', 5, ['3@hundred']), 'bad', SZ(28, 'bad'));
    [[370, 50], [370, 70]].forEach(function (q, i) { s += p('<g transform="translate(' + 440 + ' ' + (i ? 432 : 354) + ')">' + t.coinG(20, 14) + '</g>' + text(466, (i ? 432 : 354) + 7, 'the same 20', { s: 'font-size:20.5px;font-weight:600;fill:#F0DA93' }).replace('<text', '<text class="own"'), O(4, L(4, '@same', i * 300), 5)); });
    s += t.tl(600, [[1, 'read main: 50', O(2, '@fifty', 5)], [2, 'the transfer: 20 dollars', O(2, '@savings', 5)], [1, 'read savings: 70', O(3, '@seventy', 5)]], O(2, '@first', 5));
    // the real report, 4 seconds
    var line = function (y, o) { return p('<path class="own" d="M130,' + y + ' H1150" stroke="#C3CCDA" stroke-width="3" stroke-linecap="round"/><path class="own" d="M' + X(0) + ',' + y + ' H' + X(4) + '" stroke="#4F7FCB" stroke-width="9" stroke-linecap="round"/>' + [0, 1, 2, 3, 4].map(function (v) { return '<path class="own" d="M' + X(v) + ',' + (y - 8) + ' v16" stroke="#24345A" stroke-width="2.600"/>' + text(X(v), y + 34, v + ' s', { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }); }).join(''), o); };
    s += t.sheet(80, 210, 1120, 256, O(5, 0)) + t.tx(104, 250, 'the real report at night', O(5, 0, 0, []), SZ(23)) + p('<rect class="own" x="' + X(0) + '" y="352" width="' + (X(2) - X(0)) + '" height="46" rx="4" fill="#DCE7FA"/>', O(5, '@two')) + line(375, O(5, 0));
    s += t.cell(X(0) - 90, 274, 180, 40, 'reads main', O(5, '@reads', 0, []), 'main', SZ(21, 'main')) + t.cell(X(2) - 90, 274, 180, 40, 'reads savings', O(5, '@savings', 0, ['5@savings']), 'sav', SZ(21, 'sav')) + p('<path class="own" d="M' + X(0) + ',318 V366" stroke="#5E9698" stroke-width="3"/>', O(5, '@reads')) + p('<path class="own" d="M' + X(2) + ',318 V366" stroke="#8E78A8" stroke-width="3"/>', O(5, '@savings')) + t.tx(X(1), 436, '2 seconds', O(5, '@seconds'), SM(22, 'blue'));
    var hit = function (v, o, kind, nm) { var at = typeof o.wait === 'number' ? o.wait : L(6, o.wait); F.add(6, Math.max(0, at - 420), t.coinG(20, 17), 'M' + X(v) + ',268 V340', 400); return p('<g transform="translate(' + X(v) + ' 340)">' + t.coinG(20, 17) + '</g>', O(6, at)) + t.cell(X(v) - 70, 418, 140, 36, nm, O(6, at), kind, SZ(21, kind)); };
    s += t.p('', O(6)) + hit(1, { wait: '@makes' }, 'bad', 'wrong').replace(/y="418"/g, 'y="418"') + hit(-.65, { wait: '@others' }, 'ok', 'no harm') + hit(3.4, { wait: L(6, '@others', 260) }, 'ok', 'no harm');
    s += t.sheet(80, 486, 1120, 148, O(7, 0)) + p(t.sunG(122, 522, 1.2) + text(152, 531, 'morning', SZ(23)), O(7, 0)) + line(570, O(7, 0)) + t.cell(470, 502, 320, 42, 'no planned transfer', O(7, '@no', 0, ['7@no']), '', SZ(22)) + t.cell(980, 502, 196, 42, 'sum: right', O(7, '@sum', 0, ['7@right']), 'ok', SZ(22, 'ok'));
    return F.out({ s: s, dy: 0 }, 7);
  };

  // ---- the house
  var TAKE = [3, 4], pad = function (x, y, w, h, o) { return part(t.hl(x, y, w, h) + '<g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="12" fill="#fff" stroke="#8FA3C4" stroke-width="1.700"/><path d="M' + (x + 46) + ',' + y + ' v' + h + '" stroke="#E3B7AB" stroke-width="2"/>' + [0, 1, 2, 3].map(function (i) { return '<path d="M' + (x + 12) + ',' + (y + 62 + i * 52) + ' h' + (w - 24) + '" stroke="#DCE4F0" stroke-width="1.800"/>'; }).join('') + '</g>', KP(t.now0(o))); };
  S[6] = function () {
    var H = t.house(430, 424, 1.34), s = '', F5 = H.F.slice(0, 5), B3 = H.B.slice(0, 3), GO = H.B.slice(3, 5), TO = H.F.slice(5, 7), a0 = H.at(8, -44), c1 = H.at(58, -30), c2 = H.at(44, 76), b1 = H.at(0, 128), hs = H.at(-2, 62), h1 = H.at(86, 58), h2 = H.at(86, -46), h3 = H.at(10, -66), c0 = H.at(50, -66), D = L(3, '@same'), K = L(3, '@helper'), DR = K + 1750;
    s += H.room(O(0, 0)) + H.sign(-84, 'front room', O(1, '@front', 0, ['1@front']), '') + H.sign(84, 'back room', O(1, '@back', 0, ['1@back']), '');
    s += H.boxes(F5, { on: 1, wait: '@five' }) + H.boxes(B3, { on: 1, wait: '@five' }) + H.boxes(GO, { on: 1, wait: '@five', off: '3@same' }) + H.boxes(TO, { on: 3, wait: DR });
    s += H.kerb(O(0, 0)) + H.fig('p6', { who: 'site', nr: 2 }, O(2, '@you'), H.tag('you', 0)) + H.fig('h6', { who: 'cu15', nr: 4, flip: 1 }, O(3, 0), '<g id="l6">' + H.load() + '</g>' + H.tag('the helper', 1));
    // the notes
    s += pad(820, 104, 380, 262, O(2, 0, 0, ['2@count'])) + t.tx(880, 150, 'How many boxes?', O(2, 0), SZ(24)) + t.tx(880, 202, 'front room: 5', O(2, '@five', 0, []), SZ(26)) + t.tx(880, 254, 'back room: 3', O(4, '@three', 0, []), SZ(26)) + t.tx(880, 308, '5 + 3 = 8', O(4, '@five', 0, []), { s: 'font-size:31px;font-weight:700;fill:#8E4636' });
    s += t.cell(820, 386, 380, 52, 'nobody took a box out', O(5, '@nobody', 0, ['5@nobody']), '') + t.cell(820, 452, 380, 52, '7 + 3 = 10', O(5, '@still', 0, ['5@ten']), 'ok', SZ(28, 'ok'));
    s += p(t.stcG(846, 548, 20, 10, 0), O(6, '@two#2')) + t.cell(880, 524, 320, 48, 'front room: first moment', O(6, '@two#2'), 'blue', SZ(22, 'blue')) + p(t.stcG(846, 606, 20, 10, 5), O(6, L(6, '@different'))) + t.cell(880, 582, 320, 48, 'back room: another moment', O(6, '@different', 0, ['6@moments']), 'bad', SZ(22, 'bad'));
    var go = {}, j; for (j = 0; j <= 6; j++) (function (j) { go[j] = function (mv) {
      var w = Math.max(0, L(3, '@walk')); if (j === 2) k.fly('p6', false, [[0, a0, 1]]); else if (j === 3 && mv) k.fly('p6', true, [[0, a0, 1], [w, a0, 1], [w + 1000, c0, 1], [K - 100, c0, 1], [4000, c2, 1], [4430, c2, 1], [5000, b1, 1]]); else k.fly('p6', false, [[0, j < 2 ? a0 : b1, j < 2 ? 0 : 1]]);
      if (j === 3 && mv) { k.fly('h6', true, [[0, hs, 0], [D - 420, hs, 0], [D - 220, hs, 1], [D + 180, hs, 1], [K, h1, 1], [K + 1250, h2, 1], [DR, h3, 1], [DR + 450, h3, 1], [DR + 700, h3, 0]]); k.fly('l6', true, [[0, [0, 0], 0], [D, [0, 0], 0], [D + 60, [0, 0], 1], [DR - 40, [0, 0], 1], [DR + 40, [0, 0], 0]]); } else k.fly('h6', false, [[0, h3, 0]]); }; })(j);
    return { s: s, dy: 0, go: go };
  };

  S[7] = function () {
    var H = t.house(330, 340, 1.0), s = '', all = H.B.slice(0, 3), GO = H.B.slice(3, 5), h0 = H.at(-2, 62), h1 = H.at(80, 58), h2 = H.at(80, 6), h3 = H.at(80, -46), h4 = H.at(10, -66), PW = 270, px = 640, px2 = 930, D = L(2, '@now');
    s += H.room(O(0, 0)) + H.sign(-84, 'front room', O(0, 0)) + H.sign(84, 'back room', O(0, 0));
    s += H.boxes(H.F.slice(0, 5), O(0, 0)) + H.boxes(all, O(0, 0)) + H.boxes(GO, { on: 0, off: '2@you' }) + H.boxes(GO, { on: 3, off: '3@helper' }) + H.boxes(H.F.slice(5, 7), { on: 2, off: 3, wait: D + 2250 }) + H.kerb(O(0, 0));
    s += H.fig('h7', { who: 'cu15', nr: 4, flip: 1 }, O(1, '@helper'), '<g id="l7">' + H.load() + '</g>' + H.tag('the helper', 1));
    s += t.cam(150, 150, 1.35, O(1, '@take', '1@photo', ['1@take'])) + t.cam(150, 150, 1.35, O(1, '@photo'), 1) + [[1, '@photo', 2], [3, '@way', 4]].map(function (q) { return p('<path class="own" d="M104,152 H88 M112,120 L102,110 M150,112 V100 M188,120 L198,110 M196,152 H212" stroke="#E0B84C" stroke-width="5" stroke-linecap="round"/>', O(q[0], q[1], q[2])); }).join('');
    s += t.cell(80, 516, 520, 46, 'you cannot stop the helper', O(1, '@cannot', 4, ['1@stop']), '');
    s += t.two(px2, 104, PW, 76, 'the same count again,', 'from the start', O(1, 0, '3@way'), '', [22, 22]);
    s += t.plan(px, 104, PW, { f: 5, b: 5 }, O(1, L(1, '@photo', 300), 0, ['1@photo', '2@photo'])) + p('<g id="fi7"><rect class="own" x="-18" y="-18" width="36" height="36" rx="6" fill="none" stroke="#2E5FB4" stroke-width="4"/></g>', O(2, '@count', 3)) + t.cell(px, 306, PW, 46, '5 + 5 = 10', O(2, L(2, '@count', 2200)), 'ok', SZ(26, 'ok'));
    s += t.plan(px2, 104, PW, { f: 5, b: 3, c: 2 }, O(3, L(3, '@way', 260), 0, ['3@way'])) + t.cell(px2, 306, PW, 46, 'two are in no room', O(3, '@no', 0, ['3@no']), 'bad', SZ(23, 'bad'));
    var card = function (x, n, a, b, o) { return t.sheet(x, 372, PW, 128, o) + t.num(x + 32, 408, n, O(o.on, o.wait)) + t.tx(x + 62, 416, a, O(o.on, o.wait), B) + t.tx(x + 24, 450, b[0], O(o.on, o.wait), { s: 'font-size:22px' }) + t.tx(x + 24, 480, b[1], O(o.on, o.wait), { s: 'font-size:22px' }); };
    s += card(px, 1, 'a photo', ['of one moment,', 'for all rooms'], O(4, '@first', 0, ['4@photo'])) + card(px2, 2, 'each move', ['is complete,', 'or not there at all'], O(5, '@move', 0, ['5@complete']));
    s += t.cell(80, 516, 520, 46, 'a database can do both', O(6, '@both', 0, ['6@database']), 'blue') + t.cell(80, 578, 520, 50, 'a photo is only for your eyes', O(6, '@only', 0, ['6@eyes']), '');
    // a row that changes
    s += p(t.box(px, 516, 560, 46, '', 8) + text(px + 20, 547, 'a database changes its rows:', B) + text(px + 370, 547, 'main', SZ(23, 'main')), O(7, '@changes')) + t.tx(px + 470, 547, '50', O(7, '@changes', '7@rows'), SZ(25)) + t.tx(px + 470, 547, '70', O(7, '@rows'), SZ(25)) + t.cell(px, 578, 560, 50, 'so it must sometimes say: no', O(7, '@sometimes', 0, ['7@no']), 'warn');
    var go = {}, j; for (j = 0; j <= 7; j++) (function (j) { go[j] = function (mv) {
      if (j === 1) { k.fly('h7', false, [[0, h0, 1]]); k.fly('l7', false, [[0, [0, 0], 0]]); }
      else if (j === 2 && mv) { var Y = L(2, '@you'); k.fly('h7', true, [[0, h0, 1], [Y + 150, h0, 1], [Y + 650, h1, 1], [Y + 1550, h3, 1], [D + 2250, h4, 1], [D + 2650, h4, 1], [D + 2900, h4, 0]]); k.fly('l7', true, [[0, [0, 0], 0], [Y, [0, 0], 0], [Y + 60, [0, 0], 1], [D + 2210, [0, 0], 1], [D + 2290, [0, 0], 0]]); }
      else if (j === 3) { var w = L(3, '@helper'); k.fly('l7', false, [[0, [0, 0], 1]]); k.fly('h7', mv, mv ? [[0, h0, 0], [w, h0, 1], [w + 500, h1, 1], [w + 900, h2, 1]] : [[0, h2, 1]]); }
      else { k.fly('h7', false, [[0, j > 3 ? h2 : h0, j > 3 ? 1 : 0]]); k.fly('l7', false, [[0, [0, 0], 1]]); }
      var T = L(2, '@count'), ct = [], ks = []; [650, 780].forEach(function (X) { for (var i = 0; i < 5; i++) ct.push([X + 23.6 + (i % 3) * 36.5, 135 + Math.floor(i / 3) * 33]); });
      ct.forEach(function (c, i) { ks.push([(i ? T : 0) + i * 225, c, 1], [T + i * 225 + 130, c, 1]); }); k.fly('fi7', mv && j === 2, mv && j === 2 ? ks : [[0, ct[9], 1]]); }; })(j);
    return { s: s, dy: 0, go: go };
  };
})();
