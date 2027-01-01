/* Steps 14 to 20: the messages, the lost one, which place can come back, the record and its copies, the pen, the rebuild. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, F = t.FILE, H = t.PH, G = t.PAGE, R = t.RP;
  var REB = t.REB = '$ ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l01.demo.RebuildDemoKt';
  // the head that the demo prints over the two columns
  var HD = t.HD = '           page file';
  var mk = t.moment = function (g, a, b, o) { return p(g + text(146, b ? 286 : 298, a, SZ(23)) + (b ? text(146, 314, b, GR) : ''), o); };

  S[14] = function () {
    var s = '', Q = t.flights('s14');
    s += t.pay(O(0, 0, 0, ['2@program'])) + t.now1([[1, '@line', 'a new payment', 'pay'], [3, 0, null], [3, '@pay', 'pay-1 adam 500', 'pay'], [4, '@pay', 'pay-2 adam 20', 'pay']]) + t.page(O(0, 0, 0, ['1@kept'])) + t.phone(O(0, 0));
    s += t.file(O(0, 0, 0, ['1@file'])) + t.lns(1, 4, O(0, 0, '3@morning')) + t.aw(O(1, '@line', 3)) + part('<rect class="own" x="440" y="' + (t.RY(5) + 2) + '" width="400" height="31" rx="7" fill="#EEF4FD" stroke="#4F7FCB" stroke-width="2" stroke-dasharray="7 5"/>' + text(640, t.RY(5) + 25, 'a new line', SM(22, 'blue')), KP(t.now0(O(1, '@line', '3@morning'))));
    s += mk(t.moonG(108, 290, 1.1), 'in the evening', 0, O(0, 0, 3)) + mk(t.sunG(108, 290, 1.1), 'in the morning', 'the file is empty', O(3, '@morning', '3@comes')) + mk(t.sunG(108, 290, 1.1), 'in the morning', 0, O(3, '@comes'));
    s += t.lane(O(2, '@sends')); t.env(Q, 2, 'go', 'a message', 'pay', 0, 1100, 140);
    var a = t.env(Q, 3, 'plus', 'adam +500'), b = t.env(Q, 4, 'message', 'adam +20');
    s += t.aw(O(3, '@comes')) + t.ln(1, t.LN[1], O(3, '@comes', 0, ['3@comes'])) + t.ln(2, t.LN[2], O(4, '@comes', 0, ['4@comes']));
    s += t.note([[0, 0, 'adam 480', 'pg'], [3, '@morning', 'adam 0', 'pg', ['3@zero']], [3, a, 'adam 500', 'pg', ['3@hundred']], [4, b, 'adam 520', 'pg', ['4@page']]]) + t.upto([[1, '@nothing', 'knows nothing', 'bad'], [3, 0, null]]) + t.sum([[0, 0, '$480'], [3, '@morning', '$0'], [3, a, '$500'], [4, b, '$520', '', ['4@five']]]);
    s += t.sheet(80, 436, 1120, 104, O(2, '@message', 3)) + p(k.known('message', 138, 488, 52) + text(184, 482, 'a message', SZ(27, 'blue')) + text(184, 514, 'some words that go from one program to another one', SZ(22)), O(2, '@message', 3));
    s += t.ter(80, 436, 770, 2, 'the log of the page program, shortened', [['message pay-1 adam 500, sum 500', O(3, a)], ['message pay-2 adam 20, sum 520', O(4, b), 0, 1]], O(3, a), 34);
    s += t.two(880, 444, 320, 110, 'file: 500 + 20 = 520', 'page: 520. Equal', O(4, '@says'), 'ok', [25, 23]) + p(t.GOOD(1200, 446, 15), O(4, '@says'));
    return Q.out({ s: s, dy: 0 }, 4);
  };

  S[15] = function () {
    var s = '', Q = t.flights('s15'), way = 'M440,130 H832 H440', en = function () { return t.mailG('adam −40', 120, 'pay'); };
    s += t.pay(O(0, 0, 0, ['2@program', '3@tries'])) + t.now1([[1, '@drill', 'pay-4 adam -40', 'pay']]) + t.does([[2, '@writes', 'writes the line'], [2, '@sends', 'sends the message'], [3, '@tries', 'tries again'], [3, '@gives', 'gives up', 'bad']]);
    s += t.file(O(0, 0)) + t.lns(1, 3, O(0, 0)) + t.aw(O(2, '@writes')) + t.ln(4, t.LN[4], O(2, '@minus', 0, ['2@minus', '4@line']));
    s += t.page(O(0, 0)) + t.note([[0, 0, 'adam 520', 'pg'], [5, '@five', 'adam 520', 'bad']]) + t.phone(O(0, 0, 0, ['5@five'])) + t.sum([[0, 0, '$520'], [1, '@off', '...'], [5, '@five', '$520', 'bad']]) + t.off('page', 'off: new version', O(1, '@off', '5@starts')) + t.upto([[5, '@starts', 'starts again'], [6, '@know', 'sees no error']]);
    s += p(t.stcG(112, 290, 28, 4, 0) + text(152, 299, '4:00', SZ(26)), O(1, '@four')) + p(t.drillG(304, 300, .8), O(1, '@drill')) + t.who(80, 334, t.CUST2, 'A customer', 'at the counter', O(1, '@drill', 0, ['4@customer']));
    s += t.lane(O(0, 0)); Q.add(2, L(2, '@message'), en(), way, 800); Q.add(3, L(3, '@tries'), en(), way, 900); Q.add(3, L(3, '@more'), en(), way, 700);
    s += t.lost('adam −40', O(3, '@gives'));
    s += t.ter(80, 426, 770, 6, 'the real payment program, shortened', [['pay-4 adam -40, line written', O(2, '@minus')], ['message: pay-4 adam -40: no answer, try 1', O(3, '@answer'), 0, 1], ['message: pay-4 adam -40: no answer, try 2', O(3, '@again+500'), 0, 2], ['message: pay-4 adam -40: no answer, try 3', O(3, '@second'), 0, 3], [t.red('WARNING: message not sent, given up'), O(3, '@gives', 0, ['6@warning']), 0, 4], ['the customer sees: done', O(4, '@customer'), 0, 5]], O(2, '@minus'), 25);
    s += t.two(880, 440, 320, 84, 'the line is saved', 'so the customer can go', O(4, '@line'), 'ok', [24, 21]) + t.two(880, 542, 320, 84, 'nobody reads', 'this warning', O(6, '@nobody'), 'bad', [24, 22]) + t.line('M876,584 H858', O(6, '@warning'), '#C4674F', 3, '8 7');
    s += t.all([[5, '@five', '480', 'ok']]);
    return Q.out({ s: s, dy: 0 }, 6);
  };

  S[16] = function () {
    var s = '', M = t.movers('s16m'), gone = function (x, y, w, h, o, a) { return part('<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="12" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="2.200" stroke-dasharray="9 8"/>' + text(x + w / 2, y + h / 2 + 8, a || 'deleted', SM(22, 'off')), KP(t.now0(o))); };
    var f1 = '5@file', f2 = '6@original';
    s += t.file(O(1, '@file', f1, ['1@file'])) + t.lns(1, 4, O(1, '@file', f1)) + t.file(O(6, '@original', 0, ['6@original'])) + t.lns(1, 4, O(6, '@original'));
    s += t.index(O(1, '@index', '3@deletes', ['1@index']), t.IXR) + gone(80, 256, 290, 156, O(3, '@deletes', '3@builds+900')) + t.index(O(3, '@builds+900'), t.IXR);
    s += t.page(O(1, '@page', 0, ['1@page'])) + t.phone(O(1, '@page')) + t.note([[1, '@page', 'adam 520', 'pg'], [4, '@deletes', 'deleted', 'off'], [4, '@again', 'adam 480', 'pg', ['5@sum']]]) + t.sum([[1, '@page', '$520'], [4, '@deletes', '...'], [4, '@again', '$480']]);
    s += t.report(O(1, '@report', '4@report', ['1@report'])) + gone(R.x, R.y, R.w, R.h, O(4, '@report', '4@again')) + t.report(O(4, '@again')) + t.rsum([[1, '@report', '$480'], [4, '@report', null], [4, '@again', '$480']]);
    s += t.cell(430, 102, 420, 46, 'If I delete it, can I get it back?', O(2, '@if', f2), 'blue', SZ(24, 'blue')) + t.cell(430, 102, 420, 46, 'the original', O(6, '@original'), 'blue', SZ(27, 'blue'));
    s += t.who(80, 116, t.NINA, 'Nina', 'asks for each place', O(2, '@nina'));
    s += t.sheet(80, 436, 530, 202, O(2, '@for')) + t.tx(104, 472, 'a test, with a copy of the file', O(2, '@for'), SZ(22));
    [['index', 3, '@again', 'yes, 0.1 seconds'], ['page', 4, '@again', 'yes'], ['report', 4, '@again', 'yes'], ['file', 6, '@nobody', 'no']].forEach(function (q, i) { var x = 104 + (i % 2) * 246, y = 488 + Math.floor(i / 2) * 72, ok = i < 3; s += t.two(x, y, 236, 64, q[0], 'can it come back?', O(2, L(2, '@each', i * 120), q[1] + q[2]), '', [22, 20]) + t.two(x, y, 236, 64, q[0], q[3], O(q[1], q[2]), ok ? 'ok' : 'bad', [22, 21]); });
    // no file: what the sum and the index know
    s += gone(F.x, F.y, F.w, F.h, O(5, '@file', f2), ' ') + t.tx(640, 200, 'no file', O(5, '@file', f2), SM(23, 'off')) + t.cell(456, 216, 368, 40, 'the sum: only 480', O(5, '@four', f2), 'pg', SZ(23, 'pg'));
    [1, 2, 3, 4].forEach(function (i) { s += p(t.mo(500, 262 + i * 34, 'pay-' + i, 22, '#4A5670', 550) + text(700, 262 + i * 34, '?', SZ(26, 'bad')), O(5, L(5, '@know', i * 110), f2)); });
    s += t.mark(M, [[3, '@builds', 1], [3, '@again', 4, 500], [4, '@deletes', 0], [4, '@adds', 1], [4, '@lines', 4, 600], [5, 0, 0]]);
    return t.end(s, 6, [M.go]);
  };

  // the three arrows from the record to its copies
  var out = t.outs = function (o) { return t.arrow('M420,334 H384', 378, 334, 'l', o, '#2E5FB4') + t.ar(o, '#2E5FB4') + t.arrow('M735,418 V432', 735, 438, 'd', o, '#2E5FB4'); };
  // the name over the file
  var rec = t.rec = function (o, s) { return t.cell(500, 102, 280, 44, s || 'the record', o, 'rec', SZ(28, 'rec')); };
  // the same file in another building. (x, y) = its upper left corner, 220 x 194
  t.backup = function (x, y, o) { return part(t.hl(x, y, 220, 194) + '<g class="own"><path d="M' + x + ',' + (y + 194) + ' V' + (y + 44) + ' L' + (x + 110) + ',' + y + ' L' + (x + 220) + ',' + (y + 44) + ' V' + (y + 194) + ' Z" fill="#E9EFF8" stroke="#6E86AB" stroke-width="2.200" stroke-linejoin="round"/></g>' + text(x + 110, y + 66, 'another building', SM(20.5)) + t.flG(x + 30, y + 84, 160, 96, 'rec') + text(x + 110, y + 124, 'backup', SM(25, 'rec')) + '<path class="own" d="M' + (x + 50) + ',' + (y + 144) + ' h110 M' + (x + 50) + ',' + (y + 160) + ' h80" stroke="#9DB6E4" stroke-width="5" stroke-linecap="round"/>', KP(t.now0(o))); };
  S[17] = function () {
    var s = '', c1 = '2@copies';
    s += t.file(O(0, 0, '1@system')) + t.file(O(1, '@system', 0, ['1@record', '3@record']), 1) + t.lns(1, 3, O(0, 0)) + t.ln(4, t.LN[4], O(0, 0, 0, ['4@line']));
    s += t.cell(480, 102, 320, 44, 'system of record', O(1, '@system', '1@say'), 'rec', SZ(28, 'rec')) + rec(O(1, '@say', 0, ['1@record#2', '3@record']));
    s += t.index(O(0, 0, c1, ['2@others']), t.IXR) + t.index(O(2, '@copies'), t.IXR, 1) + t.tagC(326, 274, O(2, '@copies'));
    s += t.page(O(0, 0, 0, ['2@others']), O(2, '@copies')) + t.phone(O(0, 0)) + t.note([[0, 0, 'adam 520', 'pg'], [2, '@copies', 'adam 520', 'copy'], [4, '@right', 'adam 520', 'bad']]) + t.sum([[0, 0, '$520'], [4, '@right', '$520', 'bad']]);
    s += t.report(O(0, 0, c1, ['2@others'])) + t.report(O(2, '@copies'), 1) + t.rsum([[0, 0, '$480'], [2, '@copies', '$480'], [4, '@four', '$480', 'ok']]) + t.tagC(R.x + R.w - 30, R.y + 4, O(2, '@copies'));
    s += out(O(2, '@calculated'));
    s += t.say2(80, 440, 530, 90, 'system of record', 'we say: the record', O(1, '@system', '5@save'), 'rec', 28) + t.say2(80, 546, 530, 90, 'derived data', 'we say: the copies', O(2, '@derived', '5@save'), 'copy', 28);
    s += t.all([[4, '@four', '480', 'ok']]) + p(t.GOOD(R.x + 6, R.y + 120, 14), O(4, '@four'));
    s += t.cell(880, 452, 320, 64, 'the record wins', O(3, '@wins', 0, ['3@wins']), 'rec', SZ(26, 'rec')) + t.two(880, 536, 320, 92, 'each payment', 'is written there first', O(3, '@each'), '', [24, 22]);
    s += t.backup(376, 444, O(5, '@save', 0, ['5@backup'])) + t.arrow('M486,418 V432', 486, 440, 'd', O(5, '@save'), '#2E5FB4');
    return { s: s, dy: 0 };
  };

  S[18] = function () {
    var s = '', Q = t.flights('s18'), M = t.movers('s18m');
    s += t.pay(O(0, 0)) + t.now1([[0, 0, 'pay-4 adam -40', 'pay'], [3, '@pay', 'pay-5 adam 70', 'pay', ['3@pay']]]) + t.file(O(0, 0, 0, ['4@record']), 1) + rec(O(0, 0, 3)) + t.lns(1, 4, O(0, 0)) + t.aw(O(3, '@pay')) + t.ln(5, t.LN[5], O(3, '@seventy', 0, ['3@seventy']));
    s += t.page(O(0, 0), 1) + t.phone(O(0, 0, 0, ['2@page'])) + t.note([[0, 0, 'adam 520', 'bad'], [2, '@four', 'adam 480', 'copy'], [4, '@still', 'adam 480', 'bad']]) + t.sum([[0, 0, '$520', 'bad'], [2, '@four', '$480', 'ok'], [3, 0, '$480'], [4, '@still', '$480', 'bad']]);
    s += M.add(t.penG(0, 0, .8), [[2, '@types', 1176, 344], [2, '@four', 1150, 356, 250], [2, '@looks', 1176, 344, 300], [3, 0, 1176, 344, 200, 0]]);
    s += t.all([[0, 0, '480', 'ok'], [3, '@seventy', null], [4, '@five', '550', 'ok', ['4@five']]]);
    s += t.who(80, 262, t.ADAM, 'Adam', 'sells paint', O(3, '@adam')) + p('<g class="own" transform="translate(320 370)"><path d="M-27,-22 h54 v44 a27,7 0 0 1 -54,0 z" fill="#8FB3D9" stroke="#3E5F8A" stroke-width="2"/><ellipse cy="-22" rx="27" ry="8" fill="#DCE9F7" stroke="#3E5F8A" stroke-width="2"/><path d="M-27,-20 a27,26 0 0 1 54,0" fill="none" stroke="#3E5F8A" stroke-width="2"/></g>' + text(168, 382, 'paint: $70', SZ(23)), O(3, '@paint'));
    s += t.hrec(O(3, 0)) + t.lane(O(3, 0)); Q.add(3, L(3, '@message'), t.mailG('adam +70', 120, 'pay'), 'M440,130 H640', 500);
    s += t.lost('adam +70', O(3, t.land('message', 0, 500), 0, ['5@messages'])) + t.cell(724, 110, 150, 40, 'the cause', O(5, '@but'), 'bad', SZ(23, 'bad'));
    k.dir = t.LA; s += t.ter(80, 436, 1120, 5, t.NL + ', shortened', [[REB, O(1, '@nina')], [HD, O(1, '@plays'), 0, 1], ['pay-4 lost  520  480 ' + t.red('WRONG'), O(2, '@five', 0, ['2@five']), 0, 2], ['typed 480   480  480', O(2, '@four', 0, ['2@four']), 0, 3], ['pay-5 lost  480  550 ' + t.red('WRONG'), O(4, '@still', 0, ['4@still']), 0, 4]], O(1, '@nina', 6), 27);
    s += t.sheet(80, 436, 1120, 202, O(6, 0)) + p(t.W200(110, 460), O(6, '@other')) + p([7, 33, 58, 92, 111, 146, 163, 187].map(function (n) { var X = 110 + (n % 25) * 19.4 + 5.4, Y = 460 + Math.floor(n / 25) * 18 + 7; return '<circle class="own" cx="' + X + '" cy="' + Y + '" r="12" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="1.500"/>' + text(X, Y + 7, '?', SM(20, 'bad')); }).join(''), O(6, '@wrong')) + t.tx(110, 626, 'One phone is 100 shops', O(6, '@other'), GR) + p(t.penG(700, 590, 1.5), O(6, '@nobody')) + t.two(850, 482, 320, 104, 'How many are wrong?', 'Nobody knows', O(6, '@nobody'), 'bad', [25, 24]);
    return Q.out(t.end(s, 6, [M.go]), 6);
  };

  S[19] = function () {
    var s = '', M = t.movers('s19m'), i;
    s += t.file(O(0, 0, 0, ['1@record']), 1) + rec(O(0, 0)) + t.lns(1, 4, O(0, 0));
    s += t.report(O(0, 0, 0, ['1@report']), 1) + t.rsum([[0, 0, '$480', 'ok']]) + t.tagC(R.x + R.w - 30, R.y + 4, O(0, 0)) + t.arrow('M735,418 V432', 735, 438, 'd', O(1, '@reads'), '#2E5FB4');
    s += t.page(O(0, 0, 0, ['2@page']), 1) + t.phone(O(0, 0)) + t.ar(O(3, 0), '#2E5FB4') + t.note([[0, 0, 'adam 520', 'bad'], [2, '@throws', ' ', 'off'], [2, '@zero', 'adam 0', 'copy'], [3, '@five', 'adam 500', 'copy'], [3, '@five#2', 'adam 520', 'copy'], [4, '@hundred', 'adam 480', 'ok']]) + t.sum([[0, 0, '$520', 'bad'], [2, '@throws', '...'], [2, '@zero', '$0'], [3, '@five', '$500'], [3, '@five#2', '$520'], [4, '@hundred', '$480', 'ok']]);
    s += p(t.binG(896, 372, .9), O(2, '@throws', 3)) + M.add(t.chipG('520', 62, 'bad'), [[2, '@throws', 1055, 320, 10], [2, '@sum', 896, 330, 500], [2, '@away', 896, 350, 200, 0]]);
    s += t.val(1, '500', O(3, '@five')) + t.val(2, '520', O(3, '@five#2')) + t.val(3, '520', O(4, '@nothing'), 'off') + t.val(4, '480', O(4, '@hundred'), 'ok');
    s += t.mark(M, [[1, '@first', 1], [1, '@each', 4, 500], [2, 0, 0], [3, '@one', 1], [3, '@two', 2], [4, '@three', 3], [4, '@four', 4], [5, 0, 0], [5, '@first', 1], [5, '@make', 4, 700], [6, 0, 0]]);
    s += t.ter(80, 436, 530, 5, t.NS, [['1 pay-1 adam 500 sum 500', O(3, '@five')], ['2 pay-2 adam 20  sum 520', O(3, '@five#2'), 0, 1], ['3 pay-3 rosa 20  sum 520', O(4, '@nothing'), 0, 2], ['4 pay-4 adam -40 sum 480', O(4, '@hundred'), 0, 3], ['new sum     480  480', O(4, '@eighty'), 0, 4]], O(3, '@five'), 27);
    s += t.two(80, 110, 290, 92, 'each evening', 'from the first line', O(1, '@from', 2), 'blue', [25, 22]) + t.two(80, 110, 290, 92, 'Nina: a test', 'the same for the page', O(2, '@nina', 6), 'q', [25, 21]);
    s += part(t.hl(870, 440, 330, 196) + t.box(870, 440, 330, 196, 'blue', 14) + text(1035, 500, 'rebuild', SM(38, 'blue')) + text(1035, 552, 'read the record', SM(22, 'blue')) + text(1035, 581, 'from the first line', SM(22, 'blue')) + text(1035, 610, 'and make the copy new', SM(22, 'blue')), KP(t.now0(O(5, '@rebuild', 0, ['5@rebuild']))));
    s += t.sheet(80, 104, 290, 308, O(6, 0)) + t.tx(104, 142, 'all other shops', O(6, 0), SZ(22)) + t.tx(104, 396, 'one phone: 100 shops', O(6, 0), GR);
    for (i = 0; i < 5; i++) (function (i) { var at = '@repairs+' + (250 + i * 160), w = function (bad, kind) { return '<g transform="translate(0 ' + i * 43 + ')">' + t.wall(102, 160, 20, 2, 12.6, 21.5, bad, kind) + '</g>'; }; s += p(w(t.BADS.filter(function (n) { return Math.floor(n / 40) === i; }).map(function (n) { return n % 40; })), O(6, 0, '6' + at)) + p(w(null, 'ok'), O(6, at)); })(i);
    return t.end(s, 6, [M.go]);
  };

  S[20] = function () {
    var s = '', M = t.movers('s20m'), row = function (x, i, a, b, o, kind) { return t.cell(x + 16, 486 + i * 48, 298, 40, a + ' ' + b, o, kind || '', SZ(22, kind || '')); }, A = 480, B = 870;
    s += t.file(O(0, 0, 0, ['1@rebuild']), 1) + rec(O(0, 0)) + t.lns(1, 4, O(0, 0)) + t.page(O(0, 0), 1) + t.phone(O(0, 0, 0, ['4@page'])) + t.sum([[0, 0, '$520', 'bad'], [4, '@step', '$480', 'ok']]) + t.note([[0, 0, 'adam 520', 'bad'], [3, '@beside', 'two sets of sums', 'pg'], [4, '@step', 'the new sums', 'ok']]);
    s += t.ter(80, 436, 480, 2, t.NS, [['rebuild: ' + t.green('135 ms'), O(1, '@tenth', 0, ['1@tenth'])], ['20,000 shops, adam 480', O(1, '@second'), 0, 1]], O(1, '@tenth', 3), 32);
    var sc = 520 / 60; s += t.sheet(590, 436, 610, 202, O(1, 0, 3)) + t.tx(614, 472, 'one day: 0.135 seconds', O(1, '@day', 3), SZ(22)) + p('<rect class="own" x="614" y="482" width="3" height="26" fill="#2F62C4"/>', O(1, '@tenth', 3)) + t.tx(614, 540, 'one year: 365 x 0.135 = about 50 seconds', O(2, '@year', 3), SZ(22)) + p('<rect class="own" x="614" y="550" width="' + 50 * sc + '" height="26" rx="4" fill="#4F7FCB"/>', O(2, '@year', 3)) + p('<path class="own" d="M614,602 H1134 M614,594 v16 M1134,594 v16" stroke="#33456B" stroke-width="2.600"/>' + text(1180, 630, 'one minute', { a: 'end', s: 'font-size:21px;font-weight:600' }), O(2, '@minute', 3));
    s += t.two(80, 110, 290, 92, 'half a sum', 'nobody wants to see it', O(3, '@half', 4), 'bad', [25, 21]);
    s += t.sheet(A, 440, 330, 198, O(3, '@builds', 0, ['3@new', '4@new'])) + t.tx(A + 20, 474, 'the new sums', O(3, '@builds'), SZ(23, 'blue')) + t.arrow('M645,418 V430', 645, 436, 'd', O(3, '@builds'), '#2E5FB4');
    s += row(A, 0, 'adam:', '500', O(3, '@new', '3@beside')) + row(A, 0, 'adam:', '520', O(3, '@beside', '4@old')) + row(A, 1, 'rosa:', '20', O(4, '@page'), 'ok') + row(A, 0, 'adam:', '480', O(4, '@old'), 'ok') + row(A, 2, '20,000 shops:', 'ready', O(4, '@ready'), 'ok');
    s += t.sheet(B, 440, 330, 198, O(3, '@old', 0, ['4@shows'])) + t.tx(B + 20, 474, 'the old sums', O(3, '@old'), SZ(23)) + row(B, 0, 'adam:', '520', O(3, '@old', '4@step')) + row(B, 1, 'rosa:', '20', O(3, '@old', '4@step')) + row(B, 2, '20,000', 'shops', O(3, '@old', '4@step')) + t.cell(B + 16, 486, 298, 136, 'not used any more', O(4, '@step'), 'off', SZ(23, 'off'));
    s += t.arrow('M1055,434 V422', 1055, 416, 'u', O(3, '@old', '4@step'), '#8E78A8') + t.arrow('M816,470 C846,470 838,424 932,392', 934, 391, 'r', O(4, '@step'), '#3F8F5F');
    s += t.mark(M, [[3, '@builds', 1], [3, '@beside', 2], [4, 0, 3], [4, '@old', 4], [4, '@ready', 0]]);
    return t.end(s, 4, [M.go]);
  };
})();
