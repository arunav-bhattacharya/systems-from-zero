/* Steps 5 to 7: the stage of the film with the file, the machine, the list and the bank; part one, the check; part two, the reports; and the time bar under the stage. Step 8: a worker. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, hl = t.hl;
  var FI = t.FI, MA = t.MA, LI = t.LI, BA = t.BA, sep = function (b, w, off) { return p('', O(b, w, off)); };
  var chip = function (s, w, kind) { var c = C[kind || '']; return '<g class="own"><rect x="' + -w / 2 + '" y="-18" width="' + w + '" height="36" rx="7" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.800"/></g>' + t.mo(0, 7, s, 21, c[2], 600, 'middle'); };

  S[5] = function () {
    var s = '', F = t.flights('s5'), i, fy = t.FY;
    // the file, first short; its lines one after the other
    s += t.file(O(1, '@file', 7, ['1@file']), 1); [0, 1, 2, 3].forEach(function (i) { s += t.fileRow(i, O(1, L(1, '@line', i * 260), 0, i === 0 ? ['2@each'] : i === 2 ? ['3@forty'] : [])); });
    s += t.a1(O(1, '@job')) + p('<rect class="own" x="' + MA.x + '" y="' + MA.y + '" width="' + MA.w + '" height="' + MA.h + '" rx="14" fill="#F9FBFD" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>' + text(MA.x + MA.w / 2, 258, 'the job', SM(27)) + text(MA.x + MA.w / 2, 292, 'on one machine', { a: 'middle', s: 'font-size:21px;fill:#4A5670' }), O(1, '@job'));
    // one line from near
    [['pay-1', 'number of the payment', '@number', 80, 330], ['rosa', 'the shop', '@shop', 430, 250], ['500', 'the dollars', '@dollars', 700, 250]].forEach(function (q) { s += part(hl(q[3], 476, q[4], 84) + t.box(q[3], 476, q[4], 84, 'blue', 12) + t.mo(q[3] + q[4] / 2, 530, q[0], 34, C.blue[2], 600, 'middle'), KP(t.now0(O(2, q[2], 3)))) + t.tx(q[3] + q[4] / 2, 596, q[1], O(2, q[2], 3), SM(23)); });
    s += t.tx(80, 462, 'one line', O(2, 0, 3), SZ(22));
    // the two payments of Rosa
    s += p(t.shopG(166, 556, 1.35) + text(166, 626, 'the shop of Rosa', SM(21)), O(3, '@rosa', 4)) + t.cell(280, 508, 170, 72, '500', O(3, L(3, '@five', 700), 4), '', SZ(32)) + t.cell(480, 508, 170, 72, '+ 40', O(3, L(3, '@forty', 700), 4), '', SZ(32)) + t.cell(680, 508, 220, 72, '= 540', O(3, t.at(3, L(3, '@forty') + 1000, '@five#2'), 4, ['3@hundred#2']), 'blue', SZ(34, 'blue'));
    F.add(3, L(3, '@five'), chip('500', 74, 'blue'), 'M240,' + (fy(0) - 7) + ' C330,300 365,420 365,530', 620); F.add(3, L(3, '@forty'), chip('40', 74, 'blue'), 'M240,' + (fy(2) - 7) + ' C420,300 565,420 565,530', 620);
    // what comes out
    s += t.a2(O(4, '@out')) + t.list(O(4, '@list', 7, ['4@list']), 1) + t.a3(O(4, '@bank')) + t.bank(O(4, '@bank', 0, ['4@bank'])) + t.until(O(4, '@bank+300'));
    [['rosa', '540'], ['adam', '20'], ['eli', '7']].forEach(function (q, i) { s += t.listRow(i, q[0], q[1], O(4, L(4, '@line', i * 330))); });
    s += t.tx(842, 482, 'rosa: 500 + 40 = 540', O(4, '@sum', 5), SZ(23, 'blue')) + t.tx(842, 516, 'one line for each shop', O(4, '@each', 5), SZ(23));
    // one full day
    var d = '', X = 250, W = 760; for (i = 0; i < 48; i++) d += 'M' + (X + 14 + i * 15.6 + (i * 7 % 5) * 1.6).toFixed(1) + ',' + (566 - (i * 5 % 4) * 13) + 'h.01 ';
    s += p(t.path('M' + X + ',588 H' + (X + W), '#8FA3C4', 3) + t.moonG(200, 552, 1.1) + text(X, 622, '0:00', { s: 'font-size:21px;fill:#4A5670' }) + text(X + W, 622, '24:00', { a: 'end', s: 'font-size:21px;fill:#4A5670' }) + '<path class="own" d="' + d + '" stroke="#4F7FCB" stroke-width="11" stroke-linecap="round" fill="none"/>', O(5, '@payments', 6)) + t.tx(X + W / 2, 482, 'one file: all payments of a full day, together', O(5, '@day', 6, ['5@together']), SM(25, 'blue'));
    // its name
    s += p(t.path('M80,434 v12 H1050 v-12 M565,446 v18', '#2F62C4', 4), O(6, 0)) + t.two(400, 466, 330, 104, 'batch job', 'many payments in one go', O(6, '@batch', 0, ['6@batch']), 'blue', [30, 21]);
    // the real size
    s += t.file(O(7, 0)) + [0, 1, 2, 3].map(function (i) { return t.fileRow(i, O(7, 0)); }).join('') + t.fileMore(O(7, '@nine')) + t.fileSum(O(7, '@nine', 0, ['7@nine'])) + t.list(O(7, 0)) + [['rosa', '540'], ['adam', '20'], ['eli', '7']].map(function (q, i) { return t.listRow(i, q[0], q[1], O(7, 0)); }).join('') + t.listMore(O(7, '@four')) + t.listSum(O(7, '@four', 0, ['7@four']));
    s += t.two(80, 540, 290, 92, '960,000', 'payments in one night', O(7, '@payments'), '', [34, 21]) + t.two(842, 540, 290, 92, '4,800', 'shops', O(7, '@shops'), '', [34, 21]);
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[6] = function () {
    var s = '', F = t.flights('s6'), i, N = O(0, 0), cx = 573;
    s += t.file(N) + [0, 1, 2, 3].map(function (i) { return t.fileRow(i, O(0, 0, 0, i === 2 ? ['3@payment'] : [])); }).join('') + t.fileMore(N) + t.fileSum(O(0, 0, 0, ['6@nine'])) + t.a1(N) + t.machine(O(0, 0)) + t.a2(N) + t.list(N, 0, 'sums of the shops') + t.a3(N) + t.bank(N) + t.until(N);
    s += t.listRow(0, 'rosa', '500', O(0, 0, t.offAt(4, L(4, '@adds', 900), '@adds'))) + t.listRow(0, 'rosa', '540', O(4, L(4, '@adds', 900), 0, ['4@shop']), 'blue') + t.listRow(1, 'adam', '20', N);
    // the two parts
    s += part(hl(80, 458, 550, 150) + t.box(80, 458, 550, 150, 'blue', 14) + text(110, 504, 'Part 1', SZ(28, 'blue')), KP(t.now0(O(1, '@two', 6)))) + t.tx(110, 546, 'check each payment', O(1, '@check', 6), SZ(25)) + t.tx(110, 584, 'is this payment fraud?', O(1, '@fraud', 6), SZ(25, 'blue')) + part(hl(650, 458, 550, 150) + t.box(650, 458, 550, 150, 'lila', 14) + text(680, 504, 'Part 2', SZ(28, 'lila')) + text(680, 546, 'later in this film', { s: 'font-size:22px;fill:#4A5670' }), KP(t.now0(O(1, L(1, '@two', 300), 6))));
    // the worker at his desk
    s += p(t.wkG(420, 342, 1.5) + t.path('M384,376 H762', '#8FA3C4', 6) + t.path('M396,380 V404 M750,380 V404', '#8FA3C4', 5), O(1, '@check', 5)) + p(t.lensG(468, 336, .95), O(1, '@check', 5));
    // a stolen card, from near; then it stands between the other old cases
    s += p(t.maskG(cx, 214, 2), O(2, '@somebody', 3)) + t.tx(cx, 290, 'a stolen card', O(2, '@stolen', 3), SM(23, 'bad'));
    s += t.tx(MA.x + 24, 172, 'old cases of fraud', O(3, '@old', 5), SZ(21)); for (i = 0; i < 7; i++) s += p(t.maskG(MA.x + 48 + i * 59, 212, .8), O(3, L(3, '@old', i * 90), 5)); s += p(t.path('M' + (MA.x + 16) + ',236 H' + (MA.x + MA.w - 16), '#8FA3C4', 5), O(3, '@old', 5));
    // the payment goes to the desk, along the old cases, and back to the desk
    s += p('<g transform="translate(610 346)">' + chip('pay-3,rosa,40', 196) + '</g>', O(4, 0, 5)) + t.glow(MA.x + 12, 184, MA.w - 24, 50, O(3, L(3, '@old', 700), 4));
    F.add(3, L(3, '@payment'), chip('pay-3,rosa,40', 196), [[190, t.FY(2) - 7], [326, t.FY(2) - 7], [326, 272], [470, 272], [682, 272], [610, 272], [610, 346]], 2600);
    s += p('<g transform="translate(610 346)">' + chip('pay-3,rosa,40', 196) + '</g>', O(3, L(3, '@payment', 2760), 4)) + p(t.stcG(510, 290, 17, 12, 2) + text(538, 298, '10 ms', SZ(23, 'blue')), O(3, t.at(3, L(3, '@payment') + 2860, '@ten'), 5));
    s += p(t.GOOD(732, 346, 15), O(4, '@well', 5)); F.add(4, L(4, '@adds'), chip('+ 40', 78, 'blue'), 'M660,346 C780,346 800,161 1000,161', 760);
    // the calculation
    s += t.tx(MA.x + 20, 176, 'How long do all checks take?', O(5, 0), SZ(23)) + t.cell(MA.x + 18, 196, MA.w - 36, 58, '100 checks = 1 second', O(5, '@second', 0), '', SZ(25)) + t.cell(MA.x + 18, 268, MA.w - 36, 58, '6,000 checks = 1 minute', O(5, '@minute', 0), '', SZ(25)) + t.cell(MA.x + 18, 340, MA.w - 36, 62, '960,000 / 6,000 = 160 minutes', O(6, '@hundred#2', 0, ['6@minutes']), 'blue', SZ(26, 'blue'));
    // the time bar
    s += t.axis(O(6, 0)) + t.mark3(O(6, 0)) + t.rowName(0, 'the night', '1 core', O(6, 0)) + t.pieceGrow(496, 36, 0, 160, 'blue', 'checks 160', 6, '@hundred#2', 1200) + t.endAt(160, 514, '3:40', O(6, L(6, '@hundred#2', 1300)));
    return F.out({ s: s, dy: 0 }, 6);
  };

  // the night with one core, as it stands at the end of step 6
  var night = function (o) { return t.axis(o) + t.mark3(o) + t.rowName(0, 'the night', '1 core', o) + t.piece(496, 36, 0, 160, 'blue', 'checks 160', o); };
  S[7] = function () {
    var s = '', F = t.flights('s7'), N = O(0, 0), x = MA.x, rx = x + 214, ry = 154, W = 190, Hh = 222;
    s += t.file(N) + [0, 1, 2, 3].map(function (i) { return t.fileRow(i, N); }).join('') + t.fileMore(N) + t.fileSum(N) + t.a1(N) + t.machine(N) + t.a2(N) + t.list(N) + [['rosa', '540'], ['adam', '20'], ['eli', '7']].map(function (q, i) { return t.listRow(i, q[0], q[1], O(0, 0, 0, i ? [] : ['1@shop'])); }).join('') + t.listMore(O(0, 0, '2@only')) + t.listSum(N) + t.a3(N) + t.bank(O(0, 0, 0, ['2@bank'])) + t.until(N) + night(N);
    // one report, made from the sum of Rosa
    s += t.tx(x + 20, 176, 'Part 2:', O(1, '@part', 3), SZ(24, 'lila')) + t.tx(x + 20, 206, 'a report', O(1, '@report', 3), SZ(24, 'lila')) + p(t.wkG(x + 74, 282, 1.6, '', 'lila'), O(1, '@makes', 3));
    s += part(hl(rx, ry, W, Hh) + t.repG(rx, ry, W, Hh, 'rosa', '540', 'page'), KP(t.now0(O(1, t.at(1, L(1, '@sum') + 560, '@report'), 3)))) + p(t.repG(rx, ry, W, Hh, 'rosa', '540', 'tab'), O(1, '@tables', 3)) + p(t.repG(rx, ry, W, Hh, 'rosa', '540', 'pic'), O(1, '@pictures', 3));
    F.add(1, L(1, '@report'), chip('540', 74, 'lila'), 'M1000,161 C900,120 800,170 ' + (rx + W - 34) + ',' + (ry + 28), 700);
    s += p(t.stcG(x + 44, 372, 22, 12, 5) + text(x + 76, 380, '1 second', SZ(23, 'lila')), O(2, '@one', 3));
    // the list and the reports go together
    s += p(t.pileG(LI.x + 66, 306, 62, 66, 4), O(2, '@reports')) + p('<path class="own" d="M' + (LI.x + 24) + ',330 V300 a9,9 0 0 1 18,0 V344 a13,13 0 0 1 -26,0 V306" fill="none" stroke="#2F62C4" stroke-width="3.600" stroke-linecap="round"/>', O(2, '@reports')) + t.ring(LI.x, LI.y, LI.w, LI.h, O(2, '@only', 3), '#4F7FCB');
    // all reports
    var c = function (i, q, o, kind, z) { return t.cell(x + 18, 196 + i * 72, MA.w - 36, 58, q, o, kind, SZ(z || 26, kind)); };
    s += t.tx(x + 20, 176, 'How long do all reports take?', O(3, 0, 4), SZ(23)) + c(0, '60 reports = 1 minute', O(3, '@sixty', 4), '') + c(1, '4,800 / 60 = 80 minutes', O(3, '@eighty', 4, ['3@minutes']), 'lila');
    // both parts
    s += t.tx(x + 20, 176, 'How long is the full night?', O(4, 0), SZ(23)) + c(0, '160 + 80', O(4, '@eighty'), '', 28) + c(1, '= 240 minutes', O(4, '@two', 0, ['4@minutes']), '', 28) + c(2, '240 / 60 = 4 hours', O(5, '@four', 0, ['5@hours']), 'blue', 28);
    s += t.pieceGrow(496, 36, 160, 240, 'lila', 'reports 80', 4, '@eighty', 800) + t.late(541, 240, O(5, '@five'), '2 hours too late');
    // last year
    s += t.rowName(1, 'last year', 'half as many', O(6, '@last')) + t.piece(562, 36, 0, 80, 'q', 'checks 80', O(6, '@half')) + t.piece(562, 36, 80, 120, 'q', 'reports 40', O(6, L(6, '@half', 500))) + t.endAt(120, 580, 'ready', O(6, '@three'), 'ok');
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[8] = function () {
    var s = '', F = t.flights('s8'), M = t.movers('s8m'), i, CX = 915, CY = 388, e2 = '3@machine', E5 = '5@bigger';
    s += t.ed(80, 104, 510, 'a small program', [['<tspan fill=#8FBF9A#>// look at each payment</tspan>', O(1, '@program', '5@code')], ['for (line in file) {', O(1, '@program', 0, ['1@loop'])], ['    check(line)', O(1, '@program', 0, ['1@check'])], ['}', O(1, '@program')], ['startWorker()', O(5, '@code', 0, ['5@start']), 0, 0]], O(1, '@program'), 34, 4);
    // one core, one worker, one line after the other
    s += t.panel(630, 104, 570, 536, 'one core', O(1, '@who', e2), 24) + p(t.coreG(CX, CY, 104), O(1, '@who', e2)) + p(t.coreG(CX, CY, 104, 'on') + t.wkG(CX, CY - 8, 2.9), O(1, '@loop', e2));
    [[1, '@one#2', 'line 1'], [1, '@two', 'line 2'], [2, '@after', 'line 3']].forEach(function (q, i) { var w = q[1] === '@one#2' ? '@line' : q[1]; s += M.add(chip(q[2], 110), [[1, '@program', 735 + i * 180, 184, 10], [q[0], w, CX, 500, 480], (i === 1 ? [2, 0, 735 + i * 180, 592, 400] : [q[0], L(q[0], w, 680), 735 + i * 180, 592, 400]), [3, '@machine', 735 + i * 180, 592, 10, 0]]) + p(t.GOOD(735 + i * 180 + 76, 592, 12), i === 1 ? O(2, L(2, 0, 420), e2) : O(q[0], L(q[0], w, 1080), e2)); });
    // the name
    s += part(hl(80, 352, 510, 128) + t.box(80, 352, 510, 128, 'blue', 14) + t.wkG(142, 418, 1.7) + text(206, 406, 'worker', SZ(32, 'blue')), KP(t.now0(O(2, '@worker', 0, ['2@worker'])))) + t.tx(206, 446, 'one thing after the other', O(2, '@worker'), SZ(23)) + t.cell(80, 500, 510, 62, 'in code: thread', O(2, '@thread', 0, ['2@thread']), '', SZ(25));
    // the machine with four cores
    var X = function (i) { return 714 + i * 134; }, Y4 = 320, o3 = function (b, w) { return O(b, w, E5); };
    s += part(hl(630, 180, 570, 284) + t.boardG(630, 180, 570, 284), KP(t.now0(o3(3, '@machine')))) + t.tx(CX, 222, 'one machine, 4 cores', o3(3, '@four'), SM(24));
    for (i = 0; i < 4; i++) s += p(t.coreG(X(i), Y4, 48), o3(3, L(3, '@four', i * 110))) + t.tx(X(i), 406, 'core ' + (i + 1), o3(3, L(3, '@four', i * 110)), SM(21)) + (i ? t.tx(X(i), 440, 'no work', O(3, L(3, '@three', i * 130), i === 1 ? '4@second#2' : E5), SM(20.5, 'off')) : '');
    s += p(t.coreG(X(0), Y4, 48, 'on') + t.wkG(X(0), Y4, 1.35), o3(3, L(3, '@four', 200))) + p(t.wkG(X(1), Y4, 1.35), o3(4, '@worker')) + p(t.coreG(X(1), Y4, 48, 'on') + t.wkG(X(1), Y4, 1.35), o3(4, '@second#2')) + t.tx(X(1), 440, 'works', o3(4, '@second#2'), SM(20.5, 'blue'));
    // a small and a large machine, the same one worker
    var Q = [[944, 262], [1088, 262], [944, 432], [1088, 432]], tok = L(5, '@start', 260);
    s += part(hl(630, 180, 190, 190) + t.boardG(630, 180, 190, 190) + t.coreG(725, 262, 50, 'on') + t.wkG(725, 262, 1.4) + text(725, 346, '1 core', SM(22)), KP(t.now0(O(5, '@bigger')))) + part(hl(850, 180, 350, 352) + t.boardG(850, 180, 350, 352), KP(t.now0(O(5, '@machine', 0, ['5@cores']))));
    Q.forEach(function (q, i) { s += p(t.coreG(q[0], q[1], 50), O(5, L(5, '@more', i * 90))) + t.tx(q[0], q[1] + 82, 'core ' + (i + 1), O(5, L(5, '@more', i * 90)), SM(21)); });
    s += p(t.coreG(Q[0][0], Q[0][1], 50, 'on') + t.wkG(Q[0][0], Q[0][1], 1.4), O(5, L(5, '@more', 420))) + p(t.coreG(Q[1][0], Q[1][1], 50, 'on') + t.wkG(Q[1][0], Q[1][1], 1.4), O(5, tok + 860));
    F.add(5, tok, t.wkG(0, 0, 1.4), 'M300,176 C500,80 900,110 ' + Q[1].join(','), 800);
    return F.out(t.end(s, 5, [M.go]), 5);
  };
})();
