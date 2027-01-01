/* Steps 2 to 7: the two graphs, why split, a copy, cut the rows, and the four desks of the school. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, X = t.X, p = t.p;

  S[2] = function () {
    var s = '', F = t.flights('s2'), i, g1, g2, hx = [676, 800, 930, 1060], ro = function (y, a, o, now, kind) { return part(t.hl(660, y, 524, 40) + t.box(660, y, 524, 40, kind || '', 6) + a.map(function (q, i) { return text(hx[i], y + 28, q, { s: 'font-size:22px;font-weight:650' }); }).join(''), KP(Object.assign(o, { now: now || [] }))); };
    // who
    s += W.who('Alice', 170, 226, 1.3, O(0, 0, 3, ['1@alice'])) + t.cell(290, 104, 300, 52, 'Fernpay', O(1, '@fernpay', 3, ['1@fernpay']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' }) + t.tx(290, 196, 'card payments for shops', O(1, '@card', 3), B);
    [0, 1, 2].forEach(function (i) { s += p(t.shopG(136 + i * 196, 352, 1.3), O(1, L(1, '@shops', i * 140), 3)) + t.cm(136 + i * 196, 480, 1.05, '', O(1, L(1, '@shops', i * 140), 3)); });
    s += t.cm(136, 480, 1.05, 'ok', O(2, '@payment', 3, ['2@payment'])) + t.lbl(136, 548, 'shop 12: a payment of 50 dollars', O(2, '@payment', 3), 0, 'start').replace('x="136"', 'x="80"');
    // a payment is a row; the computer that keeps the table
    s += p('<rect class="sheet" x="640" y="104" width="560" height="248" rx="14"/>' + k.known('table', 676, 134, 36) + text(704, 143, 'payments', B) + ['payment', 'shop', 'amount', 'day'].map(function (q, i) { return text(hx[i], 186, q, { s: 'font-size:20.5px;fill:#4A5670' }); }).join('') + [0, 1].map(function (i) { return t.box(660, 250 + i * 48, 524, 40, 'off', 6); }).join(''), O(2, '@row', 3));
    s += ro(202, ['6001', '12', '$50', '5 October'], O(2, L(2, '@row', 560), 3), ['2@row'], 'blue'); F.add(2, L(2, '@row', -200), t.chipG('$50', 64, 'blue'), 'M160,460 C330,400 480,260 660,222', 620);
    s += p(t.hl(640, 380, 560, 220) + '<rect class="sheet" x="640" y="380" width="560" height="220" rx="14"/>' + k.known('rack', 716, 462, 96) + k.known('postgres', 840, 462, 96) + text(912, 452, 'a database server', { s: 'font-size:27px;font-weight:650' }) + text(912, 488, 'PostgreSQL, on a computer', { s: 'font-size:21px;fill:#4A5670' }), O(2, '@database', 3, ['2@server'])) + p('<path class="own" d="M920,358 V372" stroke="#5F7FB8" stroke-width="4" stroke-linecap="round"/>', O(2, '@keeps', 3)) + t.cell(664, 536, 512, 46, 'it keeps the tables', O(2, '@keeps', 3, ['2@tables']), '');
    // four of them, and the two graphs
    for (i = 1; i < 5; i++) s += t.srv(i, 104, O(3, L(3, '@four', (i - 1) * 110), i === 4 ? '5@four' : 0)) + t.tx20(X(i) + 20, 184, ['January to March', 'April to June', 'July to September', 'October to December'][i - 1], O(3, L(3, '@four', (i - 1) * 110), i === 4 ? '5@four' : 0));
    s += t.srv(4, 104, O(5, '@four', 0, ['5@four']), 'bad') + t.tx20(X(4) + 20, 184, 'October to December', O(5, '@four'), '#8E4636'); [1, 2, 3].forEach(function (i) { s += t.moon(X(i) + 236, 132, .8, O(5, '@go')); });
    g1 = t.gr(80, 232, 550, 300, 'the disks, in terabytes', 20, O(3, '@graph', 0, ['3@graph'])); g2 = t.gr(650, 232, 550, 300, 'of 100 new payments', 100, O(4, '@graph', 0, ['4@graph']));
    s += g1.s + g2.s; for (i = 1; i < 5; i++) s += g1.bar(i, 5, '5', O(3, L(3, '@five', (i - 1) * 90)), t.DISK) + g2.bar(i, i < 4 ? 0 : 100, i < 4 ? '0' : '100', O(5, i < 4 ? '@hundred' : '@server', 0, i < 4 ? [] : ['5@server']), t.HOT, i < 4 ? '#22304F' : '#8E4636');
    s += t.cell(450, 250, 160, 42, 'Perfect', O(3, '@perfect'), 'ok');
    ['1 October', '2 October', '3 October', '4 October'].forEach(function (q, i) { s += t.cell(650 + i * 139, 548, 133, 40, q, O(6, L(6, '@four', i * 130)), '', { nf: 1, s: 'font-size:21px;font-weight:600' }); });
    s += t.cell(650, 596, 550, 42, 'nobody looked at this graph', O(6, '@nobody', 0, ['6@looked']), 'bad') + t.two(80, 548, 550, 90, 'in September, the disk was full,', 'so they looked at the disks', O(6, '@because', 0, ['6@disk']), 'disk', [23, 23]);
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[3] = function () {
    var s = '', F = t.flights('s3'), i, j, GX = 838, ten = [];
    s += t.cell(80, 104, 200, 52, 'September', O(1, '@september', 0, ['1@september']), 'blue') + part(t.hl(300, 104, 900, 52) + '<rect class="sheet" x="300" y="104" width="900" height="52" rx="12"/>' + k.known('postgres', 330, 130, 36) + text(358, 138, 'one server for all payments', B), KP(O(1, '@one', 0, ['1@server'])));
    s += t.sheet(80, 176, 430, 458, O(1, '@two', 0, ['2@first'])) + t.num(112, 210, 1, O(1, '@two')) + t.tx(142, 218, 'the disk', O(1, '@two'), B) + t.sheet(530, 176, 670, 458, O(1, '@limits', 0, ['3@other'])) + t.num(562, 210, 2, O(1, '@limits')) + t.tx(592, 218, 'the work', O(1, '@limits'), B);
    // the disk fills
    s += p(t.hl(112, 256, 160, 350) + t.fillG('dk3', 112, 256, 160, 350), O(2, 0, 0, ['2@disk'])) + t.tx(296, 276, 'space: 20 TB', O(2, '@disk'), t.S(24, 'disk')) + t.two(292, 330, 200, 84, 'payments of', 'one year', O(2, '@payments', 0, ['2@year']), 'disk', [23, 23]) + t.cell(292, 434, 200, 50, '20 TB', O(2, '@twenty', 0, ['2@twenty']), 'disk', { nf: 1, s: 'font-size:27px;font-weight:700;fill:#4A3A66' }) + t.cell(292, 504, 200, 50, 'the disk is full', O(2, '@full', 0, ['2@full']), 'bad', t.S(23, 'bad'));
    // the work at noon
    s += t.clk(590, 270, 28, 12, 0, O(3, '@noon', 0, ['3@noon'])) + t.tx(632, 279, '12:00', O(3, '@noon'), { s: 'font-size:27px;font-weight:700' }) + t.cell(730, 246, 446, 48, '20,000 payments come in each second', O(3, '@twenty', 0, ['3@twenty']), 'blue', t.S(22.5, 'blue'));
    s += p('<path class="own" d="M' + GX + ',330 V392 M' + GX + ',448 V510" stroke="#33456B" stroke-width="9" stroke-linecap="round"/>', O(3, '@second')) + part(t.hl(870, 314, 306, 226) + t.box(870, 314, 306, 226, '', 12) + k.known('postgres', 900, 342, 34) + text(926, 350, 'the server', { s: 'font-size:22px;font-weight:650' }), KP(O(3, '@second', 0, ['4@server'])));
    for (i = 0; i < 6; i++) F.add(3, L(3, '@second', i * 130), t.qd('blue'), 'M560,' + (380 + (i * 37) % 80) + ' L' + (GX - 30) + ',420 H870', 620);
    // one payment changes ten rows
    for (i = 0; i < 10; i++) { var rx = 890 + (i % 2) * 136, ry = 374 + Math.floor(i / 2) * 32; s += p(t.box(rx, ry, 128, 25, 'off', 4), O(3, '@second')); s += p(t.box(rx, ry, 128, 25, 'blue', 4), O(4, L(4, '@ten', i * 70))); }
    F.add(4, L(4, '@payment', -100), t.chipG('1', 34, 'blue'), 'M640,420 H876', 520); s += t.lbl(1023, 528, '1 payment: 10 rows', O(4, '@ten'), 'blue').replace('y="528"', 'y="567"');
    s += t.cell(870, 582, 306, 42, 'saved: 8,000 in a second', O(4, '@eight', 0, ['4@eight']), '', t.S(22));
    // the queue: one dot is 100 payments
    s += t.dots(706, 340, 8, 15, 14, 13.6, 4.6, t.HOT, O(5, '@wait')) + t.dots(552, 340, 9, 15, 14, 13.6, 4.6, t.HOT, O(5, '@longer')).replace('"0"', '"0"');
    s += t.cell(554, 582, 292, 42, 'the queue grows', O(5, '@queue', 0, ['5@longer']), 'bad', t.S(22, 'bad')) + t.lbl(700, 567, 'one dot: 100 payments', O(5, '@wait'));
    return t.end(s, 5, [function (j, mv) { var a = t.fillAt(0, 350), z = t.fillAt(1, 350); if (j === 2 && mv) k.fly('dk3', true, [[0, a, 1], [L(2, '@payments'), a, 1], [Math.max(L(2, '@full'), L(2, '@payments') + 800), z, 1]]); else k.fly('dk3', false, [[0, j < 2 ? a : z, 1]]); }], F);
  };

  S[4] = function () {
    var s = '', F = t.flights('s4'), i, AX = 80, BX = 700, w = 500, D = 'M330,270 H836', sv = function (x, n, o) { return t.srvAt(x, 104, w, 196, n, o); };
    s += sv(AX, 'server 1', O(0, 0, 0, ['4@first'])) + sv(BX, 'copy of server 1', O(1, '@copy#2', 0, ['1@copy#2', '4@copy']));
    for (i = 0; i < 3; i++) { s += p(t.box(AX + 196, 156 + i * 30, 280, 24, 'old', 5), O(0, 0)) + p(t.box(BX + 196, 156 + i * 30, 280, 24, 'old', 5), O(1, L(1, '@same', 420 + i * 240))); F.add(1, L(1, '@same', i * 240), '<g transform="translate(-140 -12)">' + t.box(0, 0, 280, 24, 'old', 5) + '</g>', 'M' + (AX + 336) + ',' + (168 + i * 30) + ' H' + (BX + 336), 460); }
    s += t.arrow('M588,210 H688', 692, 210, 'r', O(1, '@same'));
    s += p(t.fillG('d4a', AX + 24, 158, 60, 126), O(4, 0)) + p(t.fillG('d4b', BX + 24, 158, 60, 126), O(4, 0)) + p(k.known('table', AX + 106, 196, 62) + text(AX + 106, 256, 'payments', t.SM(21)), O(0, 0, 4)) + p(k.known('table', BX + 106, 196, 62) + text(BX + 106, 256, 'payments', t.SM(21)), O(1, '@same', 4));
    // the two disks large, until the consoles come
    [[AX, 'its disk', 'D4a', 0, 0, '@space', 'disk', 'saves all new payments', '@change', 'blue'], [BX, 'the disk of the copy', 'D4b', 1, '@copy#2', '@full', 'bad', 'saves them all too', '@all', 'bad']].forEach(function (q) { var x = q[0]; s += t.sheet(x, 322, w, 312, O(q[3], q[4], 4)) + t.tx(x + 24, 360, q[1], O(q[3], q[4], 4), B) + p(t.fillG(q[2], x + 24, 378, 210, 150), O(q[3], q[4], 4)) + t.cell(x + 254, 378, 222, 70, '20 of 20 TB', O(2, q[5], 4, ['2' + q[5]]), q[6], { nf: 1, s: 'font-size:30px;font-weight:700;fill:' + t.C[q[6]][2] }) + t.cell(x + 254, 462, 222, 66, 'full', O(2, q[5], 4), 'bad', t.S(27, 'bad')) + t.cell(x + 24, 548, 452, 64, q[7], O(3, q[8], 4, ['3' + q[8]]), q[9], t.S(27, q[9])); });
    s += t.two(AX + 94, 158, 92, 76, '20 of', '20 TB', O(4, 0), 'disk', [20.5, 20.5]) + t.two(BX + 94, 158, 92, 76, '20 of', '20 TB', O(4, 0), 'bad', [20.5, 20.5]) + t.lbl(AX + 140, 270, 'full', O(4, 0), 'bad') + t.lbl(BX + 140, 270, 'full', O(4, 0), 'bad');
    // the changes go on to the copy
    s += t.lbl(640, 242, 'changes', O(3, '@follows'), 'blue'); for (i = 0; i < 4; i++) F.add(3, L(3, '@change', i * 420), t.qd('blue'), D, 760);
    s += t.cell(AX + 196, 250, 280, 38, 'saves all new payments', O(4, 0), 'blue', t.S(21, 'blue')) + t.cell(BX + 196, 250, 280, 38, 'saves them all too', O(4, 0), 'bad', t.S(21, 'bad'));
    var con = function (x, n, a) { return t.ter(x, 330, w, 4, n, [[t.sql('SELECT count(*) AS new_payments'), O(4, '@counts')], [t.sql('FROM payments WHERE id &gt;= 3000000;'), O(4, '@counts')], [' new_payments', O(4, a)], ['        ' + t.green('45368'), O(4, a, 0, ['4' + a])]], O(4, '@test'), 28); };
    s += con(AX, 'server 1, a test, shortened', '@sides') + con(BX, 'copy of server 1, a test, shortened', '@copy') + t.cell(598, 396, 84, 54, '=', O(4, '@same', 0, ['4@same']), '', { nf: 1, s: 'font-size:34px;font-weight:700' });
    s += t.lbl(640, 546, 'in the test, new payments begin at 3,000,000', O(4, '@counts', 5));
    // what it is good for
    s += t.sheet(80, 530, 550, 100, O(5, 0, 0, ['5@help'])) + [0, 1, 2].map(function (i) { return p('<g transform="translate(' + (116 + i * 50) + ' 580)">' + t.chipG('?', 40, 'blue') + '</g>', O(5, '@many')); }).join('') + t.arrow('M250,580 H296', 300, 580, 'r', O(5, '@questions')) + p(k.known('postgres', 330, 580, 40) + text(362, 588, 'a copy', B), O(5, '@copies')) + t.cell(478, 556, 132, 48, 'helps', O(5, '@questions'), 'ok');
    s += t.sheet(650, 530, 550, 100, O(5, '@not', 0, ['5@not'])) + [0, 1, 2].map(function (i) { return p('<g transform="translate(' + (686 + i * 50) + ' 580)">' + t.box(-20, -14, 40, 12, 'old', 3) + t.box(-20, 2, 40, 12, 'old', 3) + '</g>', O(5, '@not')); }).join('') + t.tx(824, 588, 'many new rows', O(5, '@not'), t.S(22)) + t.cell(1010, 556, 170, 48, 'does not help', O(5, '@new', 0, ['5@new']), 'bad', t.S(22, 'bad'));
    return t.end(s, 5, [function (j, mv) { ['d4a', 'd4b', 'D4a'].forEach(function (n) { k.fly(n, false, [[0, [0, 0], 1]]); }); var z = t.fillAt(1, 150), a = t.fillAt(0, 150), q = L(1, '@same'); if (j === 1 && mv) k.fly('D4b', true, [[0, a, 1], [q, a, 1], [q + 900, z, 1]]); else k.fly('D4b', false, [[0, j < 1 ? a : z, 1]]); }], F);
  };

  S[5] = function () {
    var s = '', L5 = {}, a = {}, b = {}, i, j, H = 190, TY = 318;
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 3 ? ['1@only'] : []));
    s += part('<rect class="sheet" x="80" y="' + (TY - 8) + '" width="265" height="326" rx="12"/>' + k.known('table', 106, TY + 16, 32) + text(132, TY + 24, 'payments', { s: 'font-size:22px;font-weight:650' }), KP(O(0, 0, 2)));
    for (i = 1; i < 5; i++) { var h = ''; for (j = 0; j < 3; j++) h += t.box(-112, -32 + j * 22, 224, 18, i === 3 && j === 1 ? 'blue' : 'old', 3); L5['q' + i] = '<g class="own">' + h + '</g>'; a['q' + i] = [212, TY + 76 + (i - 1) * 67]; b['q' + i] = [t.MX(i), 188]; }
    var D5 = t.deck('e5', L5, { 0: [a], 1: [b, L(1, '@goes', -100), 170, 620] }); s += D5.s;
    [0, 1, 2].forEach(function (i) { var y = TY + 103.5 + i * 67, at = L(1, '@cut', i * 300); s += p('<path class="own" d="M92,' + y + ' H336" stroke="#B4553F" stroke-width="2.400" stroke-dasharray="7 6"/>' + t.cutG(372, y, 1).replace('scale(1)', 'scale(-1 1)'), O(1, at, '1@goes')); });
    s += t.cell(650, 312, 265, 46, 'this row: only here', O(1, '@only', 2, ['1@only']), 'blue', t.S(22, 'blue'));
    // the disk and the work of each one
    for (i = 1; i < 5; i++) s += t.hbar(X(i) + 20, 229, 225, 26, .25, '5 of 20 TB', O(2, L(2, '@five', (i - 1) * 100)), '#BDB0D2') + t.hbar(X(i) + 20, 260, 225, 26, 5 / 8, '5,000 in a second', O(3, L(3, '@five', (i - 1) * 100)), '#9DBBF0');
    s += t.cell(80, 312, 270, 54, '20 TB : 4', O(2, '@twenty', 0, ['2@four']), '', { nf: 1, s: 'font-size:27px;font-weight:650' }) + t.cell(366, 312, 264, 54, '= 5 TB', O(2, '@five', 0, ['2@five']), 'disk', { nf: 1, s: 'font-size:28px;font-weight:700;fill:#4A3A66' }) + t.cell(80, 378, 550, 44, 'much space on each disk', O(2, '@space', 0, ['2@space']), 'ok');
    s += t.cell(650, 312, 270, 54, '20,000 : 4', O(3, '@twenty', 0, ['3@four']), '', { nf: 1, s: 'font-size:27px;font-weight:650' }) + t.cell(936, 312, 264, 54, '= 5,000', O(3, '@five', 0, ['3@five']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:700' }) + t.cell(650, 378, 550, 44, 'one server can save 8,000', O(3, '@save', 0, ['3@save']), 'ok');
    s += t.cell(80, 438, 1120, 44, 'only if each server really gets the same', O(4, '@only', 0, ['4@same']), 'warn');
    for (i = 1; i < 5; i++) s += p('<rect class="own" x="' + (X(i) + 14) + '" y="151" width="237" height="73" rx="8" fill="none" stroke="#3F7BD8" stroke-width="3.200"/>', O(5, L(5, '@rows', (i - 1) * 90)));
    s += t.cell(80, 498, 550, 46, 'the rows of one server: a shard', O(5, '@shard', 0, ['5@shard']), 'blue');
    var v = [['payment', '6013'], ['shop', '42'], ['invoice', '1007'], ['amount', '$50'], ['day', '5 October']];
    v.forEach(function (q, i) { s += t.two(80 + i * 226, 564, 216, 70, q[0], q[1], O(6, 0), '', [20.5, 24]); });
    s += t.cell(650, 498, 550, 46, 'the value that decides: the shard key', O(6, '@shard', 0, ['6@key']), 'blue') + part('<g id="ln5">' + t.lensG(0, 0, .95, '?') + '</g>', { on: 6, cls: 'keep', wait: '@one' });
    return t.end(s, 6, [D5.go, function (j, mv) { var q = function (i) { return [80 + i * 226 + 192, 590]; }, a = L(6, '@one'), K = [[0, q(0), 1]]; for (var i = 0; i < 5; i++) { K.push([a + 300 + i * 620, q(i), 1]); K.push([a + 300 + i * 620 + 260, q(i), 1]); } k.fly('ln5', mv && j === 6, mv && j === 6 ? K : [[0, q(4), 1]]); }]);
  };

  // ---- the school
  var SL = ['A to F', 'G to L', 'M to R', 'S to Z'], SD = ['00 to 24', '25 to 49', '50 to 74', '75 to 99'];
  var tel = function (x, y, o, o2) { return p(t.hl(x, y, 320, 70) + t.box(x, y, 320, 70, '', 12) + '<g class="own"><rect x="' + (x + 18) + '" y="' + (y + 12) + '" width="26" height="46" rx="5" fill="#33405E"/><rect x="' + (x + 21) + '" y="' + (y + 17) + '" width="20" height="32" rx="2" fill="#DCE7FA"/></g>' + text(x + 62, y + 45, '0155 2014', { s: 'font-size:28px;font-weight:600;fill:#4A5670' }), o) + p('<rect class="own" x="' + (x + 226) + '" y="' + (y + 13) + '" width="66" height="44" rx="9" fill="#BCD0F4" stroke="#3F7BD8" stroke-width="2.400"/>' + text(x + 259, y + 46, '31', { a: 'middle', s: 'font-size:31px;font-weight:700;fill:#1D3566' }), o2); };
  S[6] = function () {
    var s = '', i, R = 880, PA = t.PA, w = L(3, '@so'), H = t.hall('h6', { 0: ['hall'], 3: ['letter', w, 45, 1000], 4: ['hall', L(4, '@another'), 30, 900], 6: ['digits', L(6, '@now', -900), 40, 900] });
    s += t.hallRoom({ on: 0 }) + t.hallDesks({ on: 0, now: ['1@four'] }) + H.s + t.hallClock(8, 0, O(1, '@first'));
    s += SL.map(function (q, i) { return t.hallSign(i, q, O(2, L(2, '@first', i * 120), '4@telephone')); }).join('') + [['@zero', 0], ['@twenty#2', 0], ['@so', 0], ['@so', 260]].map(function (q, i) { return t.hallSign(i, SD[i], O(5, L(5, q[0], q[1]), 0, i < 2 ? ['5' + q[0]] : [])); }).join('');
    s += H.badge(1, function (i) { return [PA[i][1], '']; }, O(2, '@letter', '3@many')) + H.badge(2, function (i) { return [PA[i][1], PA[i][1] === 'S' ? 'blue' : '']; }, O(3, '@many', '4@telephone')) + H.badge(3, function (i) { return [PA[i][2], 'blue']; }, O(4, '@two'));
    s += t.cell(R, 104, 320, 46, 'hundreds of parents', O(1, '@hundreds', 2, ['1@hundreds']), '') + t.lbl(R + 160, 180, 'one person here: 20 parents', O(1, '@parents', 2)) + t.cell(R, 104, 320, 46, 'four desks', O(1, '@four', 2), '').replace(/y="104"/g, 'y="200"').replace('y="135.4"', 'y="231.4"');
    s += t.two(R, 104, 320, 84, 'one idea:', 'the first letter', O(2, '@one', 0, ['2@letter']), 'blue', [21, 25]) + t.cell(R, 206, 320, 46, 'many names with S', O(3, '@many', 4, ['3@many']), 'blue') + t.cell(R, 264, 320, 46, 'desk 4: a long queue', O(3, '@long', 4, ['3@long']), 'bad') + t.cell(R, 322, 320, 46, 'desk 2: nobody', O(3, '@none', 4, ['3@none']), 'bad');
    s += t.two(R, 206, 320, 84, 'another idea:', 'the telephone number', O(4, '@another', 0, ['4@telephone']), 'blue', [21, 25]) + tel(R, 308, O(4, '@telephone', 0, ['4@telephone']), O(4, '@last', 0)) + t.lbl(R + 160, 406, 'only the last two digits', O(4, '@last'), 'blue') + t.cell(R, 428, 320, 46, '31: desk 2', O(5, '@forty', 0, ['5@forty']), 'blue') + t.cell(R, 498, 320, 46, 'mixed well', O(6, '@mixed', 0, ['6@mixed']), '') + t.cell(R, 558, 320, 50, 'four equal queues', O(6, '@equal', 0, ['6@equal']), 'ok');
    return t.end(s, 6, [H.go]);
  };
  S[7] = function () {
    var s = '', i, F = t.flights('s7'), R = 880, PA = t.PA, a = L(3, '@telephone', -200), H = t.hall('h7', { 0: ['letter'], 2: ['letterABC', L(2, '@stand'), 60, 500], 3: ['digits', a, 40, 900], 6: ['out', L(6, '@ends'), 50, 700] });
    var three = function (i) { return i < 3; }, all = t.DU.map(function (u) { return [u - 24, -30]; }), H0 = [-112, -84], at = function (q) { return t.hp(q[0], q[1]); };
    s += t.hallRoom({ on: 0 }) + t.hallDesks({ on: 0, now: ['2@desk'] }) + H.s + t.hallClock(9, 0, O(0, 0, '6@ends')) + t.hallClock(10, 0, O(6, '@ends', 0, ['6@ends']));
    s += SL.map(function (q, i) { return t.hallSign(i, q, O(0, 0, '3@telephone')); }).join('') + SD.map(function (q, i) { return t.hallSign(i, q, O(3, '@telephone')); }).join('');
    s += H.badge(1, function (i) { return [PA[i][1], three(i) ? 'ok' : '']; }, O(0, 0, '3@telephone')) + H.badge(2, function (i) { return three(i) ? [PA[i][1], 'ok'] : [PA[i][2], '']; }, O(3, '@telephone'));
    s += t.head('hd7', { on: 0, off: '6@ends' });
    s += p('<path class="card" d="M94,106 H318 a10,10 0 0 1 10,10 V174 a10,10 0 0 1 -10,10 H218 L202,204 L192,184 H94 a10,10 0 0 1 -10,-10 V116 a10,10 0 0 1 10,-10 Z"/>' + text(206, 138, 'All families', { a: 'middle' }) + text(206, 170, 'from A to C, please', { a: 'middle', s: 'font-size:22px' }), O(1, '@needs', 2, ['1@families']));
    s += t.cell(R, 104, 222, 42, 'the first letter', O(2, '@letters', 0, ['2@letters']), 'blue', t.S(21.5, 'blue')) + t.cell(R, 154, 320, 46, 'all at desk 1', O(2, '@one', 0, ['2@one']), 'ok') + t.cell(R, 224, 222, 42, 'telephone number', O(3, '@telephone', 0, ['3@telephone']), 'blue', t.S(21.5, 'blue')) + t.cell(R, 274, 320, 46, 'ask at 4 desks', O(3, '@four', 0, ['3@four']), 'bad');
    s += t.cell(R + 230, 224, 90, 42, 'equal', O(4, '@equal'), 'ok') + t.cell(R + 230, 104, 90, 42, 'easy', O(4, '@easy'), 'ok');
    [['a family', 'a payment', '@payment'], ['a desk', 'a server', '@server'], ['letter, digits', 'shard key', '@shard']].forEach(function (q, i) { var y = 346 + i * 54, o = O(5, q[2], 0, ['5' + q[2]]); s += t.cell(R, y, 144, 46, q[0], o, '', t.S(20.5)) + t.tx(R + 160, y + 32, '=', O(5, q[2]), { a: 'middle', s: 'font-weight:700' }) + t.cell(R + 176, y, 144, 46, q[1], o, 'blue', t.S(20.5, 'blue')); });
    s += t.cell(R, 516, 320, 42, 'the day at school ends', O(6, '@ends', 0, ['6@ends']), '', t.S(22)) + t.sheet(R, 570, 320, 64, O(6, '@payments', 0, ['6@payments'])) + t.lbl(R + 160, 624, 'new payments: for ever', O(6, '@payments')); for (i = 0; i < 9; i++) F.add(6, L(6, '@payments', i * 240), t.qd('blue'), 'M' + (R + 16) + ',588 H' + (R + 304), 900); s += [0, 1, 2, 3, 4, 5].map(function (i) { return p('<g transform="translate(' + (R + 34 + i * 50) + ' 588)">' + t.qd('blue') + '</g>', O(6, '@ever')); }).join('');
    return t.end(s, 6, [H.go, function (j, mv) { var c = at(H0), T = L(3, '@somebody'), K = [[0, c, 1], [T, c, 1]]; all.forEach(function (q, i) { K.push([T + 420 + i * 560, at(q), 1], [T + 600 + i * 560, at(q), 1]); }); K.push([T + 420 + 4 * 560, at([40, -86]), 1]); if (j === 3 && mv) k.fly('hd7', true, K); else k.fly('hd7', false, [[0, j < 3 ? c : at([40, -86]), 1]]); }], F);
  };
})();
