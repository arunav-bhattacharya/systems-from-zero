/* Steps 21 to 28: a payment in the middle of a rebuild, the next lost message, first the record, the check in the night, the map, when the record is enough, dos and don'ts, Adam again. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, F = t.FILE, H = t.PH, G = t.PAGE, R = t.RP, I = t.IX;
  // the sums of one way, one cell after the other
  var trace = function (y, title, list) { return list.map(function (q, i) { return t.cell(594 + i * 120, y + 40, 106, 46, q[0], O(q[1], q[2]), q[3] || '', SZ(25, q[3] || '')) + (i ? t.tx(584 + i * 120, y + 71, '', O(q[1], q[2])) : ''); }).join(''); };
  var grey5 = function (i, s, o, kind) { var c = C[kind || 'off'], y = t.RY(i); return part('<rect class="own" x="440" y="' + (y + 2) + '" width="400" height="31" rx="7" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2" stroke-dasharray="7 5"/>' + text(640, y + 25, s, SM(22, kind || 'off')), KP(t.now0(o))); };

  S[21] = function () {
    var s = '', Q = t.flights('s21'), M = t.movers('s21m');
    s += t.pay(O(0, 0, 0, ['2@payment'])) + t.now1([[1, '@pay', 'pay-5 adam 70', 'pay']]) + t.file(O(0, 0, 0, ['2@record']), 1) + t.lns(1, 4, O(0, 0)) + t.aw(O(2, '@adds')) + t.ln(5, t.LN[5], O(2, '@five', 0, ['2@five']));
    s += t.lane(O(0, 0)); Q.add(2, L(2, '@sends'), t.mailG('adam +70', 120, 'pay'), 'M440,130 H836', 800);
    s += t.hrec(O(0, 0)) + t.page(O(0, 0), 1) + t.ar(O(1, '@rebuild'), '#2E5FB4') + t.note([[0, 0, 'new sum: 0', 'copy'], [1, '@rebuild', 'new sum: 500', 'copy'], [1, '@two', 'new sum: 520', 'copy'], [3, '@seventy', 'new sum: 590', 'copy'], [3, '@reads+350', 'new sum: 550', 'copy'], [3, '@seventy#2', 'new sum: 620', 'bad'], [5, 0, 'new sum: 520', 'copy'], [6, '@it', 'new sum: 480', 'copy'], [6, '@five', 'new sum: 550', 'ok']]) + t.upto([[6, '@notes', 'up to line 2', 'pg'], [6, '@how', 'up to line 3', 'pg'], [6, '@it', 'up to line 4', 'pg'], [6, '@five', 'up to line 5', 'pg', ['6@five']]]);
    s += t.two(80, 262, 290, 84, 'a rebuild', 'a test', O(0, 0), 'q', [25, 21]);
    s += t.all([[2, '@five', '550', 'ok']]);
    s += t.two(910, 262, 290, 92, 'pay-5 counts', 'two times', O(4, '@counts', 5), 'bad', [26, 24]) + t.two(910, 262, 290, 92, 'count only lines', 'never messages', O(5, '@only'), 'ok', [26, 23]) + part('<g transform="translate(640 130)">' + t.mailG('not counted', 142, 'off') + '</g>', KP(t.now0(O(5, '@never'))));
    s += t.ter(80, 436, 470, 3, t.NS, [[t.HD, O(3, '@seventy#2')], ['msg + line  620  550 ' + t.red('WRONG'), O(3, '@seventy#2', 0, ['4@wrong']), 0, 1], ['only lines  550  550', O(6, '@five', 0, ['6@each']), 0, 2]], O(3, '@seventy#2'), 36) + t.tx(84, 632, 'msg: short for message', O(3, '@seventy#2'), GR);
    s += t.sheet(570, 436, 630, 96, O(1, '@two')) + t.tx(594, 461, 'the new sum', O(1, '@two', '3@message'), SZ(21)) + t.tx(594, 461, 'message and lines', O(3, '@message'), SZ(21)) + trace(436, '', [['520', 1, '@two'], ['590', 3, '@seventy'], ['590', 3, '@then'], ['550', 3, '@reads+350'], ['620', 3, '@seventy#2', 'bad']]);
    s += t.sheet(570, 542, 630, 96, O(5, '@rule')) + t.tx(594, 570, 'only lines', O(5, '@only'), SZ(21)) + trace(542, '', [['520', 5, '@only'], ['520', 6, '@how'], ['480', 6, '@it'], ['550', 6, '@five', 'ok']]);
    s += t.mark(M, [[1, '@rebuild', 1], [1, '@two', 2], [3, '@then', 3], [3, '@reads', 4], [3, '@five', 5], [5, 0, 2], [6, '@how', 3], [6, '@it', 4], [6, '@five', 5]]);
    return Q.out(t.end(s, 6, [M.go]), 6);
  };

  S[22] = function () {
    var s = '', Q = t.flights('s22'), M = t.movers('s22m');
    s += t.pay(O(0, 0)) + t.now1([[0, 0, 'pay-5 adam 70', 'pay'], [3, 0, 'pay-6 adam 30', 'pay']]) + t.file(O(0, 0, 0, ['3@record']), 1) + t.lns(1, 4, O(0, 0)) + t.aw(O(1, '@makes')) + t.ln(5, t.LN[5], O(1, '@makes', 0, ['1@line'])) + t.ln(6, t.LN[6], O(3, 0, 0, ['3@six']));
    s += t.hrec(O(0, 0)) + t.lane(O(0, 0)); t.env(Q, 1, 'says', 'new line', 'pay', 0, 900, 110); Q.add(3, L(3, '@message'), t.mailG('new line', 110, 'pay'), 'M435,130 H640', 450); s += t.lost('new line', O(3, t.land('message', 0, 450)), 110);
    s += t.page(O(0, 0, 0, ['4@page']), 1) + t.phone(O(0, 0)) + t.ar(O(2, '@reads'), '#2E5FB4') + t.note([[0, 0, 'adam 480', 'copy'], [2, '@saves', 'adam 550', 'copy', ['2@sum']], [4, '@adds', 'adam 580', 'ok']]) + t.upto([[0, 0, 'up to line 4', 'pg'], [2, '@saves', 'up to line 5', 'pg', ['2@line', '3@only']], [4, '@adds', 'up to line 6', 'pg']]) + t.sum([[0, 0, '$480'], [2, '@saves', '$550'], [3, '@page', '$550', 'late'], [4, '@adds', '$580', 'ok']]) + t.under([[3, '@page', 'late', 'late'], [4, '@adds', null]]);
    s += t.ring(G.x + 8, G.y + 44, G.w - 16, 86, O(2, '@one', 3));
    s += t.dial('s22c', 128, 340, 40, O(4, '@itself')) + t.tx(190, 334, 'looks by itself', O(4, '@itself'), SZ(23)) + t.tx(190, 364, 'each minute', O(4, '@minute'), SZ(23, 'blue'));
    s += t.cell(80, 436, 1120, 74, 'the message says only: a new line is there', O(1, '@new', 3), 'blue', SZ(26, 'blue')) + t.cell(80, 526, 1120, 74, 'the sum and the line: saved in one step', O(2, '@saves', 3), '', SZ(26));
    s += t.ter(80, 436, 530, 4, t.NS, [[t.HD, O(3, '@only')], ['pay-6 lost  550  580 ' + t.yel('WRONG'), O(3, '@only', 0, ['3@only']), 0, 1], ['6 pay-6 adam 30  sum 580', O(4, '@finds', 0, ['4@finds']), 0, 2], [t.green('next look   580  580'), O(4, '@adds', 0, ['4@adds']), 0, 3]], O(3, '@only'), 30);
    s += t.two(650, 440, 550, 88, 'before: wrong', 'until somebody sees it', O(5, '@wrong'), 'bad', [26, 23]) + t.two(650, 544, 550, 88, 'now: late', 'for one minute at most', O(5, '@late'), 'ok', [26, 23]);
    s += t.mark(M, [[2, '@reads', 5], [3, 0, 0], [4, '@finds', 6], [5, 0, 0]]);
    return Q.out(t.end(s, 5, [M.go, t.spin('s22c', [[4, '@itself', 0, 1, 1500]])]), 5);
  };

  S[23] = function () {
    var s = '', Q = t.flights('s23'), M = t.movers('s23m'), a = t.env(Q, 1, 'plus', 'adam +70', 'pay', 0, 500);
    s += t.pay(O(0, 0)) + t.now1([[1, '@try', 'pay-5 adam 70', 'pay']]) + t.file(O(0, 0, 0, ['5@record']), 1) + t.lns(1, 4, O(0, 0)) + t.hrec(O(0, 0, 5)) + t.lane(O(0, 0, 5)) + t.off('pay', 'stops here', O(1, '@stops', 3)) + t.off('pay', 'stops here', O(3, '@stops'));
    s += t.page(O(0, 0), 1) + t.phone(O(0, 0)) + t.note([[0, 0, 'adam 480', 'copy'], [1, a, 'adam 550', 'copy'], [2, '@takes', 'adam 480', 'bad'], [3, 0, 'adam 480', 'copy'], [4, '@reads', 'adam 550', 'ok']]) + t.sum([[0, 0, '$480'], [1, a, '$550'], [2, '@takes', '$480', 'bad'], [3, 0, '$480'], [3, '@stops', '$480', 'late'], [4, '@reads', '$550', 'ok']]) + t.under([[3, '@stops', 'late', 'late'], [4, '@reads', null]]);
    s += t.cell(80, 436, 552, 96, 'first the page?', O(1, '@page', '1@try'), '', SZ(28)) + t.cell(648, 436, 552, 96, 'first the record?', O(1, '@record', '1@try'), '', SZ(28));
    s += t.who(80, 258, t.CUST, 'The customer', 'paid 70 dollars', O(2, '@customer', 0, ['2@customer'])) + grey5(5, 'no line for pay-5', O(2, '@no', 3), 'bad') + t.aw(O(3, '@line')) + t.ln(5, t.LN[5], O(3, '@line', 0, ['3@line', '4@line']));
    s += t.cell(80, 352, 290, 52, 'the sale is gone', O(2, '@off', 3), 'bad', SZ(24, 'bad')) + t.dial('s23c', 108, 380, 21, O(4, '@minute')) + t.tx(146, 388, 'one minute later', O(4, '@minute'), SZ(23));
    s += t.ter(80, 436, 552, 2, 'first the page: a test, shortened', [['page 550, record 480: ' + t.red('WRONG'), O(1, '@stops', 0, ['1@stops'])], ['page 480, record 480', O(2, '@takes', 0, ['2@takes']), 0, 1]], O(1, '@stops'), 32) + t.ter(648, 436, 552, 2, 'first the record: a test, shortened', [['page 480, record 550: ' + t.yel('WRONG'), O(3, '@stops', 0, ['3@stops'])], [t.green('page 550, record 550'), O(4, '@reads', 0, ['4@reads']), 0, 1]], O(3, '@stops'), 32);
    s += t.cell(80, 576, 552, 54, 'lost: no place has the line', O(2, '@off'), 'bad', SZ(24, 'bad')) + t.cell(648, 576, 552, 54, 'late, and then right', O(4, '@line'), 'ok', SZ(24, 'ok'));
    s += t.ar(O(4, '@reads'), '#2E5FB4') + p('<path class="own" d="M932,300 H864 M878,287 l-15,13 l15,13" fill="none" stroke="#B4553F" stroke-width="6.800" stroke-linecap="round" stroke-linejoin="round"/>' + t.BAD(902, 300, 14), O(5, '@never')) + t.rec(O(5, '@write', 0, ['5@first']), 'record first');
    s += t.mark(M, [[2, '@rebuild', 1], [2, '@takes', 4, 300], [3, 0, 0], [4, '@reads', 5], [5, 0, 0]]);
    return Q.out(t.end(s, 5, [M.go, t.spin('s23c', [[4, '@minute', 0, 1, 900]])]), 5);
  };

  // the check program, at the right below
  var K0 = { x: 870, y: 440, w: 330, h: 198 }; C.ck = ['#E3EEE6', '#7FA38B', '#2B5A3E'];
  var check = function (o) { return part(t.head(K0, 'check program', 'ck'), KP(t.now0(o))); };
  S[24] = function () {
    var s = '', M = t.movers('s24m');
    s += t.file(O(0, 0, 0, ['2@record']), 1) + t.rec(O(0, 0)) + [1, 2, 4, 5].map(function (i) { return t.ln(i, t.LN[i], O(0, 0)); }).join('') + t.ln(3, t.LN[3], O(0, 0, 0, ['1@rosa']));
    s += t.page(O(0, 0, 0, ['1@code']), 1) + t.phone(O(0, 0)) + t.ar(O(0, 0), '#2E5FB4') + t.note([[0, 0, 'adam 550', 'copy'], [1, '@sum', 'adam 570', 'bad'], [5, '@rebuild', 'adam 550', 'ok']]) + t.upto([[0, 0, 'rosa 20', 'pg'], [1, '@sum', 'rosa 0', 'bad'], [5, '@rebuild', 'rosa 20', 'ok']]) + t.sum([[0, 0, '$550'], [1, '@sum', '$570', 'bad'], [5, '@rebuild', '$550', 'ok']]);
    s += p(t.moonG(112, 130, 1.1) + text(148, 138, 'each night', SZ(23)), O(2, '@night'));
    s += check(O(2, '@check', 0, ['2@check'])) + t.arrow('M790,418 C790,450 820,474 850,474', 858, 474, 'r', O(2, '@reads', 5), '#2E5FB4') + t.cell(890, 496, 290, 42, 'own sum: adam 550', O(2, '@own'), 'ck', SZ(22, 'ck')) + t.cell(890, 546, 290, 42, 'own sum: rosa 20', O(2, '@own'), 'ck', SZ(22, 'ck')) + t.arrow('M1055,418 V426', 1055, 434, 'd', O(3, '@compares'), '#8E78A8') + t.tx(1035, 622, 'compares', O(3, '@compares'), SM(22, 'ck'));
    // the table
    var X = [80, 268, 456], row = function (y, a, b, c, bad) { return t.cell(X[0], y, 176, 46, a, O(3, '@compares', 5), 'q', SZ(24, 'q')) + t.cell(X[1], y, 176, 46, b, O(3, '@compares', 5), '', SZ(25)) + t.cell(X[2], y, 176, 46, c, O(3, '@page', '4@different'), '', SZ(25)) + t.cell(X[2], y, 176, 46, c, O(4, '@different', 5), 'bad', SZ(25, 'bad')); };
    s += t.tx(X[1] + 88, 462, 'record', O(3, '@compares', 5), SM(23)) + t.tx(X[2] + 88, 462, 'page', O(3, '@page', 5), SM(23)) + row(476, 'adam', '550', '570') + row(534, 'rosa', '20', '0') + t.cell(268, 592, 364, 42, 'both up to line 5', O(3, '@same', 5), 'blue', SZ(22, 'blue'));
    s += t.who(80, 176, t.NINA, 'Nina', 'gets a call', O(4, '@nina', 0, ['4@nina'])) + p(t.bellG(324, 216, 1.05), O(4, '@calls')) + t.who(80, 290, t.ADAM, 'Adam', 'sleeps', O(4, '@adam'));
    [['1', 'find the fault', 0], ['2', 'repair the program', '@repairs'], ['3', 'rebuild', '@rebuild']].forEach(function (q, i) { var x = [80, 316, 612][i], w = [220, 280, 218][i]; s += part(t.hl(x, 440, w, 84) + t.box(x, 440, w, 84, 'ok', 12) + '<circle class="own" cx="' + (x + 28) + '" cy="482" r="17" fill="#2F7D55"/><text class="own" x="' + (x + 28) + '" y="489.500" text-anchor="middle" style="font-size:22px;font-weight:700;fill:#fff">' + q[0] + '</text>' + text(x + 54, 490, q[1], SZ(22.5, 'ok')), KP(t.now0(O(5, q[2])))); });
    s += t.two(80, 544, 750, 90, 'rebuild with the old program: adam 570', 'the same fault comes again', O(5, '@or'), 'bad', [25, 22]);
    s += t.mark(M, [[2, '@reads', 1], [2, '@line', 5, 800], [3, 0, 0]]);
    return t.end(s, 5, [M.go]);
  };

  S[25] = function () {
    var s = '', q4 = '4@question';
    s += t.file(O(1, '@record', 0, ['1@record', '5@record', '6@file']), 1) + t.lns(1, 4, O(1, '@record')) + t.rec(O(1, '@record', '6@sales')) + t.cell(480, 102, 320, 44, 'record of the sales', O(6, '@sales', 0, ['6@sales']), 'rec', SZ(26, 'rec'));
    s += t.pay(O(0, 0, 0, ['1@payment'])) + t.now1([[1, '@writes', 'writes here first', 'pay']]) + t.aw(O(1, '@writes'));
    s += t.arrow('M420,334 H384', 378, 334, 'l', O(2, '@index'), '#2E5FB4') + t.ar(O(2, '@page'), '#2E5FB4') + t.arrow('M735,418 V432', 735, 438, 'd', O(2, '@report'), '#2E5FB4');
    s += t.index(O(2, '@index', 0, ['2@index']), [], 1) + t.IXR.map(function (r, i) { return t.ixr(i + 1, r[0], r[1], O(2, '@index', q4)); }).join('') + t.tagC(326, 274, O(2, '@index'));
    s += t.page(O(2, '@page', 0, ['2@page']), 1) + t.phone(O(2, '@page')) + t.note([[2, '@page', 'adam 480', 'copy']]) + t.sum([[2, '@page', '$480']]);
    s += t.report(O(2, '@report', 0, ['2@report']), 2) + t.rsum([[2, '@report', '$480']], { x: R.x, y: R.y - 10, w: R.w, h: R.h }).replace(/<rect class="hl"[^>]*>/g, '') + t.tagC(R.x + R.w - 30, R.y + 4, O(2, '@report'));
    // each copy has one question, and it can be late
    var clk = function (x, y, o) { return p(t.stcG(x, y, 11, 10, 10) + text(x + 20, y + 7, 'can be late', SZ(20.5, 'late')), o); };
    s += t.cell(100, 300, 246, 44, 'what was pay-4?', O(4, '@question'), 'blue', SZ(22, 'blue')) + t.upto([[4, '@question', 'what did I sell?', 'pg']]) + t.tx(R.x + 92, R.y + 155, 'the full day?', O(4, '@question'), SM(20.5, 'rp')) + clk(160, 378, O(4, '@late')) + clk(H.x + 50, H.y + 138, O(4, '@late')) + clk(R.x + 34, R.y + 174, O(4, '@late'));
    s += t.backup(376, 444, O(3, '@places')) + t.arrow('M486,418 V432', 486, 440, 'd', O(3, '@places'), '#2E5FB4') + check(O(3, '@programs')) + t.two(890, 500, 290, 84, 'record = page?', 'looks each night', O(3, '@programs'), 'ck', [24, 21]) + t.line('M838,418 C838,446 842,474 862,476', O(3, '@programs'), '#7FA38B', 3, '4 7');
    s += part('<path class="own" d="M80,92 H1200 a14,14 0 0 1 14,14 V630 a14,14 0 0 1 -14,14 H376 a14,14 0 0 1 -14,-14 V440 a14,14 0 0 0 -14,-14 H80 a14,14 0 0 1 -14,-14 V106 a14,14 0 0 1 14,-14 Z" fill="none" stroke="#2C4273" stroke-width="2.600"/><rect class="own" x="548" y="56" width="184" height="36" rx="10" fill="#2C4273"/><text class="own" x="640" y="82" text-anchor="middle" style="font-size:24px;font-weight:650;fill:#fff">data system</text>', KP(t.now0(O(3, '@data'))));
    s += t.two(80, 444, 266, 88, '1. Where is', 'its record?', O(5, '@where', 6), 'blue', [25, 25]) + t.two(80, 548, 266, 88, '2. How to', 'build it again?', O(5, '@how', 6), 'blue', [25, 25]);
    // the bank, outside
    s += part(t.hl(80, 444, 266, 194) + '<rect class="sheet" x="80" y="444" width="266" height="194" rx="14"/>' + k.known('cost', 116, 478, 42) + text(148, 486, 'the bank', SZ(25)), KP(t.now0(O(6, '@bank', 0, ['6@bank'])))) + part(t.hl(96, 512, 234, 76) + t.box(96, 512, 234, 76, 'rec', 10) + text(213, 543, 'its book: record', SM(22, 'rec')) + text(213, 571, 'of the moved money', SM(21, 'rec')), KP(t.now0(O(6, '@book')))) + t.tx(213, 620, 'compare each day', O(7, '@compare'), SM(22, 'blue'));
    s += p('<path class="own" d="M352,478 C356,446 392,428 426,420 M343,466 l9,13 l11,-11 M412,412 l15,8 l-9,13" fill="none" stroke="#2F62C4" stroke-width="3.600" stroke-linecap="round" stroke-linejoin="round"/>', O(7, '@compare'));
    return { s: s, dy: 0 };
  };

  S[26] = function () {
    var s = '', i, b = '', M = t.movers('s26m'), ds = function (x, y, w, h, a, o, kind) { return part('<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="12" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="2.200" stroke-dasharray="9 8"/>' + text(x + w / 2, y + h / 2 + 8, a, SM(23, kind || 'off')), KP(t.now0(o))); };
    s += t.file(O(0, 0, 0, ['3@record', '3@file']), 1) + t.rec(O(0, 0)) + t.lns(1, 4, O(0, 0, 2));
    s += ds(80, 256, 290, 156, 'an index?', O(0, 0, '1@no')) + ds(910, 104, 290, 136, 'a kept sum?', O(0, 0, '1@no')) + ds(80, 256, 290, 156, 'no index', O(1, '@no', '4@index')) + ds(910, 104, 290, 136, 'no kept sum', O(1, '@no', '5@copy')) + t.two(910, 262, 290, 104, 'each copy: more work', 'and it can be wrong', O(1, '@each', 2), 'bad', [24, 22]);
    s += p(t.shopG(142, 158, 1.15) + text(212, 156, 'a small shop', SZ(23)), O(2, '@small')) + t.tx(212, 184, '50 payments', O(2, '@fifty'), GR);
    for (i = 1; i < 6; i++) s += p(text(452, t.RY(i) + 25, String(i), { s: 'font-size:20px;fill:#6B7793' }) + '<path class="own" d="M484,' + (t.RY(i) + 17) + ' h' + [0, 190, 160, 176, 168, 182][i] + '" stroke="#A9B8D2" stroke-width="9" stroke-linecap="round"/>', O(2, 0)); s += t.tx(452, t.RY(6) + 25, '... up to line 50', O(2, '@fifty'), { s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    // all 50 lines, each with its number, five rows of ten
    s += t.sheet(80, 430, 1120, 210, O(2, '@fifty', '3@database')) + t.tx(104, 460, 'the 50 lines of the day: one dash is one line', O(2, '@fifty', '3@database'), SZ(22));
    for (i = 0; i < 50; i++) { var X5 = 104 + (i % 10) * 109, Y5 = 474 + Math.floor(i / 10) * 32; b += text(X5 + 26, Y5 + 22, String(i + 1), { a: 'end', s: 'font-size:20px;fill:#4A5670' }) + '<path class="own" d="M' + (X5 + 36) + ',' + (Y5 + 15) + ' h' + (42 + (i * 7) % 16) + '" stroke="#7C93BC" stroke-width="7" stroke-linecap="round"/>'; }
    s += p(b, O(2, '@fifty', '3@database')) + M.add('<rect class="own" x="96" y="475" width="1088" height="30" rx="7" fill="#4F7FCB" fill-opacity=".16" stroke="#3F7BD8" stroke-width="2.600"/>', [[2, '@payments', 0, 0]].concat([1, 2, 3, 4].map(function (n) { return [2, '@day', 0, n * 32, 190]; })).concat([[3, 0, 0, 128, 200, 0]])) + t.two(910, 262, 290, 104, 'read 50 lines', 'you do not feel it', O(2, '@feel', 5), 'ok', [25, 22]);
    // the database: the same lines in a table, and its index is a part of it
    s += t.sheet(80, 436, 1120, 204, O(3, '@database', 0, ['3@database#2'])) + p(k.known('database', 132, 486, 58), O(3, '@database')) + t.tx(176, 496, 'a database', O(3, '@database'), SZ(26)) + t.tx(104, 548, 'a program', O(3, '@program'), SZ(23)) + t.tx(104, 578, 'that keeps data', O(3, '@program'), SZ(23));
    var X = [376, 486, 596], rw = function (y, v, o, kind) { return part(t.hl(364, y, 356, 27) + t.box(364, y, 356, 27, kind || '', 4) + v.map(function (q, j) { return kind === 'q' ? text(X[j], y + 20.5, q, SZ(20.5)) : t.mo(X[j], y + 20.5, q, 20, '#1F2A44', 550); }).join(''), KP(t.now0(o))); };
    s += rw(446, ['key', 'shop', 'dollars'], O(4, '@table'), 'q') + [1, 2, 3, 4].map(function (i) { return rw(446 + i * 31, t.LN[i].split(' '), O(4, L(4, '@table', i * 110))); }).join('') + rw(601, t.LN[5].split(' '), O(4, '@line'), 'ok');
    s += t.tx(790, 466, 'its index', O(4, '@index'), SZ(22)) + [1, 2, 3, 4].map(function (i) { return part(t.box(780, 446 + i * 31, 200, 27, '', 4) + t.mo(794, 466.5 + i * 31, 'pay-' + i, 20, '#1F2A44', 550), KP(t.now0(O(4, '@index')))); }).join('') + part(t.box(780, 601, 200, 27, 'ok', 4) + t.mo(794, 621.5, 'pay-5', 20, '#1F5F40', 650), KP(t.now0(O(4, '@index'))));
    s += t.ring(360, 599, 624, 31, O(4, '@one')) + t.tx(1008, 622, 'in one step', O(4, '@one'), SZ(23, 'ok'));
    s += t.cell(910, 104, 290, 136, 'a copy of your own', O(5, '@copy'), 'copy', SZ(25, 'copy')) + part(t.hl(910, 262, 290, 104) + t.box(910, 262, 290, 104, 'late', 12) + text(988, 306, 'only when you', SZ(23, 'late')) + text(988, 336, 'measured: too slow', SZ(21, 'late')), KP(t.now0(O(5, '@only')))) + t.dial('s26c', 948, 318, 23, O(5, '@only'));
    return t.end(s, 5, [M.go, t.spin('s26c', [[5, '@measured', 0, .8, 900]])]);
  };

  S[27] = function () {
    var s = '', row = function (x, y, pic, a, b, o, kind) { var c = C[kind]; return part(t.hl(x, y, 552, 146) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="552" height="146" rx="14"/><rect class="own" x="' + (x + 12) + '" y="' + (y + 12) + '" width="130" height="122" rx="10" fill="' + c[0] + '"/>' + pic(x + 77, y + 73) + text(x + 164, y + 64, a, SZ(26)) + text(x + 164, y + 98, b, { s: 'font-size:22px;fill:#4A5670' }), KP(t.now0(o))); };
    var hd = function (x, a, o, kind) { return p((kind === 'ok' ? t.GOOD : t.BAD)(x + 20, 124, 17) + text(x + 50, 133, a, SZ(29, kind)), o); };
    var file = function (x, y, z) { return '<g transform="translate(' + (x - 40 * z) + ' ' + (y - 48 * z) + ') scale(' + z + ')">' + t.flG(0, 0, 80, 96, 'rec') + '<path class="own" d="M14,30 h50 M14,46 h42 M14,62 h50 M14,78 h34" stroke="#5F86CF" stroke-width="6" stroke-linecap="round"/></g>'; };
    s += hd(80, 'Do', O(0, 0), 'ok') + hd(648, 'Do not', O(4, 0), 'bad');
    s += row(80, 160, function (x, y) { return file(x, y, 1); }, 'One record for each fact', 'then you know which one is right', O(1, '@name'), 'ok');
    s += row(80, 322, function (x, y) { return file(x - 30, y, .6) + '<path class="own" d="M' + (x - 2) + ',' + y + ' h24 m-9,-8 l9,8 l-9,8" fill="none" stroke="#2F7D55" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>' + t.copG(x + 30, y - 22, 26, 42, 4); }, 'The record first', 'each copy can follow later', O(2, '@write'), 'ok');
    s += row(80, 484, function (x, y) { return file(x + 6, y, .95) + '<path class="own" d="M' + (x - 54) + ',' + (y - 24) + ' l16,9 l-16,9 Z" fill="#3F7BD8"/><path class="own" d="M' + (x - 46) + ',' + (y + 4) + ' v34 m-7,-9 l7,9 l7,-9" fill="none" stroke="#3F7BD8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'; }, 'A program for each rebuild', 'try it before you need it', O(3, '@keep'), 'ok');
    s += part(t.hl(648, 160, 552, 146) + t.box(648, 160, 552, 146, 'bad', 14) + file(700, 233, .8) + file(780, 233, .8) + text(846, 224, 'two originals:', SZ(26, 'bad')) + text(846, 260, 'which one is right?', SZ(24, 'bad')) + t.BAD(1198, 163, 15), KP(t.now0(O(1, '@two', 2))));
    s += row(648, 160, function (x, y) { return t.copG(x - 46, y - 24, 72, 54, 6) + text(x - 18, y + 12, '480', SM(23)) + t.penG(x + 8, y + 2, .75); }, 'Type over a copy', 'the next lost message: wrong again', O(4, '@type'), 'bad');
    s += row(648, 322, function (x, y) { return '<rect class="own" x="' + (x - 40) + '" y="' + (y - 48) + '" width="80" height="96" rx="6" fill="#fff" stroke="#B4553F" stroke-width="3" stroke-dasharray="9 7"/>' + text(x, y + 10, '?', SM(34, 'bad')); }, 'Delete the record', 'no copy has all the facts', O(5, '@delete'), 'bad');
    return { s: s, dy: 0 };
  };

  S[28] = function () {
    var s = '', Q = t.flights('s28'), M = t.movers('s28m'), E = 5, D = '3@days', bar = function (i, o, kind) { var y = t.RY(i); return part((kind ? '<rect class="own" x="440" y="' + (y + 2) + '" width="400" height="30" rx="7" fill="' + C[kind][0] + '"/>' : '') + text(452, y + 25, String(i), { s: 'font-size:20px;fill:#6B7793' }) + '<path class="own" d="M484,' + (y + 17) + ' h' + [0, 190, 160, 176, 168][i] + '" stroke="' + (kind ? '#3F6FBF' : '#A9B8D2') + '" stroke-width="9" stroke-linecap="round"/>', KP(t.now0(o))); };
    s += t.file(O(0, 0, E), 1) + t.rec(O(0, 0, D)) + t.hrec(O(3, '@days', E)) + t.lane(O(3, '@off', E)) + t.lost('new line', O(3, '@lost', E), 110) + t.lns(1, 4, O(0, 0, D)) + [1, 2, 3].map(function (i) { return bar(i, O(3, '@days', E)); }).join('') + bar(4, O(3, '@message', E), 'blue');
    s += t.page(O(0, 0, E, ['1@version']), 1) + t.phone(O(0, 0, E, ['2@page'])) + t.ar(O(1, '@rebuild', E), '#2E5FB4') + t.note([[0, 0, 'adam 520', 'bad'], [1, '@rebuild+550', 'adam 480', 'ok'], [3, '@days', 'the sum of this day', 'copy'], [4, '@missing', 'the right sum', 'ok'], [E, 0, null]]) + t.upto([[0, 0, 'counts messages', 'pg'], [1, '@version', 'counts only lines', 'ok'], [E, 0, null]]) + t.sum([[0, 0, '$520', 'bad'], [1, '@rebuild+550', '$480', 'ok'], [3, '@days', '...'], [4, '@missing+500', 'BAR', 'ok'], [E, 0, null]]) + t.off('page', 'off: new version', O(3, '@off', '4@starts'));
    s += t.who(80, 104, t.NINA, 'Nina', 'starts the new version', O(0, 0, D, ['1@nina'])) + t.who(80, 210, t.ADAM, 'Adam', 'in his shop', O(2, '@adam', E, ['2@adam', '4@adam']));
    s += t.report(O(2, '@report', 3), 1) + t.rsum([[2, '@report', '$480', 'ok'], [3, 0, null]]) + t.two(880, 480, 320, 104, 'page 480 = report 480', 'the two agree', O(2, '@report', 3), 'ok', [25, 23]) + p(t.GOOD(1200, 482, 15), O(2, '@report', 3));
    s += part('<g class="own"><rect x="84" y="318" width="76" height="76" rx="9" fill="#fff" stroke="#6E86AB" stroke-width="2.200"/><path d="M84,338 V327 a9,9 0 0 1 9,-9 h58 a9,9 0 0 1 9,9 v11 Z" fill="#B4553F"/><path d="M98,352 h10 m10,0 h10 m10,0 h10 M98,366 h10 m10,0 h10 m10,0 h10 M98,380 h10 m10,0 h10" stroke="#8FA3C4" stroke-width="6"/></g>' + text(178, 364, 'some days later', SZ(23)), KP(t.now0(O(3, '@days', E))));
    Q.add(3, L(3, '@message'), t.mailG('new line', 110, 'pay'), 'M435,130 H640', 420);
    s += t.two(80, 444, 552, 92, 'a message gets lost', 'the page program is off', O(3, '@lost', E), 'bad', [26, 22]) + t.two(648, 444, 552, 92, 'it reads the missing line', 'nobody types', O(4, '@missing', E), 'ok', [26, 22]);
    s += t.mark(M, [[1, '@then', 1], [1, '@rebuild', 4, 450], [2, 0, 0], [4, '@reads', 4], [5, 0, 0]]);
    // your turn
    var line = function (y, a, o, oo) { return part(t.hl(180, y, 920, 92) + t.box(180, y, 920, 92, 'blue', 12) + text(212, y + 56, a, SZ(27, 'blue')) + '<path class="own" d="M' + (230 + k.tw2(a, 27, 650) * 1.03) + ',' + (y + 62) + ' H1068" stroke="#5F7FB8" stroke-width="2.600" stroke-dasharray="3 8" stroke-linecap="round"/>', KP(t.now0(o))); };
    s += t.sheet(120, 112, 1040, 522, O(5, 0)) + t.tx(180, 176, 'Your turn', O(5, 0), SZ(40)) + part(t.hl(180, 212, 920, 92) + t.box(180, 212, 920, 92, '', 12) + t.phG(226, 258, 1.15) + text(270, 267, 'one sum on a page of my own app', SZ(27)), KP(t.now0(O(5, '@take', 0, ['5@sum'])))) + line(320, 'The record of this sum is:', O(6, '@where', 0, ['6@record'])) + line(428, 'I build it again with:', O(6, '@how', 0, ['6@build']));
    s += part(t.hl(180, 536, 920, 74) + t.box(180, 536, 920, 74, 'ok', 12) + t.GOOD(222, 573, 18) + text(264, 582, 'tried one time, with test data', SZ(27, 'ok')), KP(t.now0(O(7, '@do', 0, ['7@test']))));
    return Q.out(t.end(s, 7, [M.go]), 7);
  };
  t.phG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-17" y="-31" width="34" height="62" rx="7" fill="#22304F"/><rect x="-13.500" y="-25" width="27" height="48" rx="3" fill="#fff"/><path d="M-7,-12 h14 M-7,-4 h14 M-7,4 h9" stroke="#8FA3C4" stroke-width="3" stroke-linecap="round"/></g>'; };
})();
