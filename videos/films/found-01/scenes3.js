/* Steps 8 to 13: the scan, two hundred questions, the index, its price, two writes, the kept sum. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, F = t.FILE, I = t.IX;
  var DEMO = '$ ./gradlew :sim:demo --console=plain -q -P main=sfz.found.l01.demo.OneFileDemoKt';
  var ask = t.bub = function (x, y, w, a, b, o) { return part(t.hl(x, y, w, 80) + '<g class="own"><path d="M' + (x + 14) + ',' + y + ' h18 l8,-13 l8,13 H' + (x + w - 14) + ' a14,14 0 0 1 14,14 V' + (y + 66) + ' a14,14 0 0 1 -14,14 H' + (x + 14) + ' a14,14 0 0 1 -14,-14 V' + (y + 14) + ' a14,14 0 0 1 14,-14 Z" fill="#F1F5FB" stroke="#8FA3C4" stroke-width="1.800"/></g>' + text(x + w / 2, y + 34, a, SM(23)) + text(x + w / 2, y + 63, b, SM(23)), KP(t.now0(o))); };

  S[8] = function () {
    var s = '', M = t.movers('s8m'), i;
    s += t.who(80, 104, 'Sam', 'The help desk', 'of Fernpay', O(0, 0, 0, ['1@help'])) + ask(80, 200, 290, 'What was', 'pay-4?', O(1, '@what'));
    s += t.file(O(0, 0)) + [1, 2, 3].map(function (i) { return t.ln(i, t.LN[i], O(0, 0)); }).join('') + t.ln(4, t.LN[4], O(0, 0, 0, ['2@yes']));
    s += t.val(1, 'no', O(2, '@no'), 'q') + t.val(2, 'no', O(2, '@no#2'), 'q') + t.val(3, 'no', O(2, '@no#3'), 'q') + t.val(4, 'yes', O(2, '@yes'), 'ok');
    s += part(t.hl(910, 104, 290, 84) + t.box(910, 104, 290, 84, '', 12) + text(934, 156, 'lines read', SZ(24)), KP(t.now0(O(1, '@how', '5@nina')))) + t.seq([[1, '@how', '0'], [2, '@one', '1'], [2, '@two', '2'], [2, '@three', '3'], [2, '@four', '4'], [5, '@nina', null]], function (v, o) { return p(text(1172, 162, v, { a: 'end', s: 'font-size:42px;font-weight:700' }), o); });
    s += part(t.hl(80, 300, 290, 112) + t.box(80, 300, 290, 112, 'blue', 12) + text(225, 346, 'scan', SM(33, 'blue')) + text(225, 386, 'read line after line', SM(22, 'blue')), KP(t.now0(O(3, '@scan', 0, ['3@scan']))));
    [['no', '@no'], ['no', '@no#2'], ['no', '@no#3'], ['yes', '@yes']].forEach(function (q, i) { s += t.cell(80 + i * 284, 452, 268, 66, 'pay-' + (i + 1) + ': ' + q[0], O(2, q[1], 5), i === 3 ? 'ok' : '', SZ(25, i === 3 ? 'ok' : '')); });
    s += t.cell(80, 540, 552, 90, 'four lines: nothing', O(4, '@four', 5), '', SZ(27)) + t.cell(648, 540, 552, 90, 'one day: 1,000,000 payments', O(4, '@million', 5), 'q', SZ(27, 'q'));
    // the test file as a tall tower of lines
    var rows = ''; for (i = 0; i < 41; i++) rows += 'M972,' + (150 + i * 6.3) + ' h' + (120 + (i * 37) % 44) + ' ';
    s += part(t.hl(955, 138, 200, 274) + '<g class="own"><rect x="955" y="138" width="200" height="274" rx="6" fill="#fff" stroke="#8FA3C4" stroke-width="2.200"/><path d="' + rows + '" stroke="#B4C3DC" stroke-width="2.600" stroke-linecap="round"/></g>', KP(t.now0(O(5, '@test', 0, ['5@million'])))) + t.tx(1055, 124, '1,000,000 lines', O(5, '@million'), SM(23));
    s += M.add('<g class="own"><rect x="949" y="142" width="212" height="18" rx="5" fill="#4F7FCB" fill-opacity=".2" stroke="#3F7BD8" stroke-width="3"/></g>', [[6, '@reads', 0, 0], [6, '@all', 0, 250, 1000]]);
    k.dir = t.LA; s += t.ter(80, 436, 1120, 3, t.NL + ', shortened', [[DEMO, O(5, 0), 0, 0, 's8a', L(5, '@nina', 0), 22], ['file:    1,000,000 lines, 26 MB', O(5, '@asks', 0, []), 0, 1], ['scan:    ' + t.green('37 ms'), O(6, '@forty', 0, ['6@forty']), 0, 2]], O(5, 0), 27);
    s += part('<rect class="own" x="80" y="592" width="1120" height="40" rx="6" fill="#fff" stroke="#A3AEC2" stroke-width="2"/>' + text(1180, 620, 'one second = 1,000 milliseconds', { a: 'end', s: 'font-size:22px;font-weight:650' }), KP(t.now0(O(7, '@thousandth')))) + part('<rect class="own" x="80" y="592" width="41.400" height="40" rx="5" fill="#4F7FCB"/>' + text(134, 620, '37 milliseconds', SZ(22, 'blue')), KP(t.now0(O(7, '@second'))));
    s += M.add('', [[0, 0, 0, 0]]) + t.mark(M, [[2, '@first', 1], [2, '@two', 2], [2, '@three', 3], [2, '@four', 4], [4, 0, 4, 10], [4, '@nothing', 0]]);
    return k.typed(t.end(s, 7, [M.go]), 7);
  };

  S[9] = function () {
    var s = '', i, X = 300, w = 112;
    s += t.two(80, 104, 330, 92, 'one question', '40 milliseconds: quick', O(0, 0, 0, ['1@quick']), '', [25, 22]);
    s += t.sheet(80, 212, 480, 190, O(1, '@busy', 0, ['1@two'])) + t.tx(104, 250, '200 questions in one second', O(1, '@two'), SZ(23));
    for (i = 0; i < 8; i++) s += t.dots(106, 270 + i * 15, 25, 1, 17.4, 15, 5, '#4F7FCB', O(1, L(1, '@two', i * 110)));
    s += t.sheet(600, 104, 600, 298, O(2, 0)) + t.tx(630, 148, 'How much work is this?', O(2, 0), SZ(25));
    s += t.cell(630, 172, 540, 56, '200 x 40 ms = ?', O(2, '@times', '2@eight'), '', SZ(28)) + t.cell(630, 172, 540, 56, '200 x 40 ms = 8,000 ms', O(2, '@eight', 0, ['2@eight']), '', SZ(28)) + t.cell(630, 244, 540, 56, '8,000 ms / 1,000 = 8 seconds', O(2, '@or'), 'blue', SZ(28, 'blue'));
    s += t.cell(630, 320, 540, 60, 'each second: 8 seconds of work', O(3, '@brings'), 'bad', SZ(26, 'bad'));
    // one second, and the eight blocks of one second each
    s += t.tx(80, 458, 'the time: 1 s', O(3, '@each'), SZ(23)) + part('<rect class="own" x="' + (X - 5) + '" y="425" width="' + (w - 2) + '" height="56" rx="10" fill="none" stroke="#33456B" stroke-width="3.400"/>', KP(t.now0(O(3, '@each'))));
    for (i = 0; i < 8; i++) s += t.cell(X + i * w, 430, w - 12, 46, '1 s', O(3, L(3, '@eight', i * 70)), i ? 'bad' : 'ok', SZ(22, i ? 'bad' : 'ok'));
    s += t.sheet(80, 500, 1120, 138, O(4, '@after')) + t.tx(104, 544, 'after one minute', O(4, '@after'), SZ(24)) + [['8 minutes of work', '@eight', ''], ['1 minute is done', '@work', 'ok'], ['7 minutes behind', '@seven', 'bad']].map(function (q, i) { return t.cell(104 + i * 376, 564, 320, 56, q[0], O(4, q[1]), q[2], SZ(25, q[2])); }).join('') + t.tx(452, 601, '−', O(4, '@work'), SM(28)) + t.tx(828, 601, '=', O(4, '@seven'), SM(28));
    return { s: s, dy: 0 };
  };

  S[10] = function () {
    var s = '', F2 = t.flights('s10'), cw = 19.3, X0 = 80, Y = 148, LN = [1, 2, 3, 4].map(function (i) { return t.LN[i]; }), P0 = [0, 15, 29, 43], X = function (v) { return X0 + v * cw; };
    s += t.tx(80, 130, 'payments.txt, as one long strip', O(0, 0), SZ(23));
    LN.forEach(function (l, i) { var g = '', j, n = l.length + 1, c = i % 2 ? '#F1F5FB' : '#fff'; for (j = 0; j < n; j++) g += '<rect class="own" x="' + X(P0[i] + j).toFixed(1) + '" y="' + Y + '" width="' + cw + '" height="40" fill="' + (j === n - 1 ? '#D5DEEC' : c) + '" stroke="#9FB0CC" stroke-width="1.100"/>' + (j === n - 1 ? '<path class="own" d="M' + (X(P0[i] + j) + 13.5) + ',' + (Y + 12) + ' v10 h-8 m3.500,-3.500 l-3.500,3.500 l3.500,3.500" fill="none" stroke="#33456B" stroke-width="1.800" stroke-linecap="round" stroke-linejoin="round"/>' : t.mo((X(P0[i] + j) + cw / 2).toFixed(1), Y + 27, l[j] === ' ' ? '' : l[j], 20, '#1F2A44', 550, 'middle'));
      s += part('<rect class="hl" x="' + (X(P0[i]) - 4) + '" y="' + (Y - 5) + '" width="' + (n * cw + 8) + '" height="50" rx="6"/>' + g, KP(O(0, 0, 0, [['2@pay', '3@line'], ['4@line'], [], ['6@reads']][i]))); });
    s += t.tx(640, 330, 'Where does a line begin?', O(1, '@where', 2), SM(32, 'blue'));
    [['0', 2, '@zero'], ['15', 3, '@fifteen#2'], ['29', 4, '@twenty'], ['43', 4, '@forty']].forEach(function (q, i) { s += p('<path class="own" d="M' + X(P0[i]) + ',' + (Y + 40) + ' v18" stroke="#2F62C4" stroke-width="3.400" stroke-linecap="round"/>' + text(X(P0[i]) + 8, Y + 62, q[0], SZ(22, 'blue')), O(q[1], q[2])); });
    // the lengths, one calculation in a row
    s += t.sheet(80, 436, 1120, 202, O(2, '@writes', 5)) + t.tx(108, 476, 'Where does each line begin?', O(2, '@writes', 5), SZ(24)) + t.cell(108, 496, 340, 54, 'line 1: 0', O(2, '@zero', 5), '', SZ(25));
    s += t.cell(464, 496, 708, 54, 'line 2: 14 characters + 1 for the end of the line = 15', O(3, '@fifteen', 5, ['3@fifteen#2']), '', SZ(25)) + t.cell(108, 566, 524, 54, 'line 3: 15 + 14 = 29', O(4, '@fourteen', 5, ['4@twenty']), '', SZ(25)) + t.cell(648, 566, 524, 54, 'line 4: 29 + 14 = 43', O(4, '@pay#2', 5, ['4@forty']), '', SZ(25));
    var ix = [[2, '@zero'], [3, '@fifteen#2'], [4, '@twenty'], [4, '@forty']];
    s += t.sheet(I.x, I.y, I.w, I.h, O(2, '@writes', '5@index')) + t.index(O(5, '@index', 0, ['5@index', '6@index']));
    s += t.IXR.map(function (r, i) { return t.ixr(i + 1, r[0], r[1], O(ix[i][0], ix[i][1], 0, i === 3 ? ['6@looks'] : [])); }).join('');
    // the way: from the question to the index, and from there in one jump to the line
    s += t.sheet(80, 436, 560, 202, O(5, '@each')) + t.tx(108, 482, 'index', O(5, '@index'), SZ(32, 'blue')) + t.tx(108, 524, 'each key, with the position of its line', O(5, '@each'), SZ(23)) + t.cell(108, 552, 504, 60, 'pay-4?', O(6, 0, '6@looks'), 'late', SZ(25, 'late')).replace(/#FBF3D9/g, '#E6EAF1').replace(/#D6BC6A/g, '#A3AEC2').replace(/#6B5417/g, '#22304F') + t.cell(108, 552, 504, 60, 'pay-4: 43. One line to read', O(6, '@looks'), 'blue', SZ(25, 'blue'));
    s += t.arrow('M376,392 C600,424 ' + (X(43) - 2) + ',400 ' + (X(43) - 2) + ',226', X(43) - 2, 216, 'u', O(6, '@jumps'), '#2F62C4') + p('<rect class="own" x="' + (X(43) - 2) + '" y="' + (Y - 3) + '" width="' + (15 * cw + 4) + '" height="46" rx="5" fill="none" stroke="#2F62C4" stroke-width="4"/>', O(6, '@forty'));
    s += t.ed(660, 436, 540, 'a map in the code', [['index["pay-4"]', O(7, '@give', 0, ['7@key'])], ['  // 43', O(7, '@position', 0, ['7@position'])]], O(7, 0), 40);
    return { s: s, dy: 0 };
  };

  S[11] = function () {
    var s = '';
    k.dir = t.LA; s += t.ter(80, 104, 1120, 3, t.NL + ', shortened', [[DEMO, O(0, 0)], ['index:   ' + t.green('109 ms') + ', 21 MB', O(1, '@tenth', 0, ['1@tenth']), 0, 1], ['look up 10,000: ' + t.green('9 ms'), O(2, '@thousand', 0, ['2@thousand']), 0, 2]], O(0, 0), 28);
    s += t.sheet(80, 272, 1120, 186, O(2, 0)) + t.tx(104, 312, 'In one millisecond', O(2, 0), SZ(23));
    s += t.cell(104, 334, 440, 56, '', O(2, '@thousand'), '') + part('<rect class="own" x="104" y="334" width="10" height="56" rx="3" fill="#4F7FCB"/>', KP(O(2, '@thousand'))) + t.tx(134, 370, 'scan: not even one question', O(2, '@thousand'), SZ(23)) + t.tx(104, 432, 'index: 1,000 questions', O(2, '@thousand'), SZ(23, 'blue'));
    s += t.dots(622, 292, 50, 20, 11.1, 7.4, 2.7, '#B4C3DC', O(2, '@thousand', 0)) + t.dots(622, 292, 50, 4, 11.1, 7.4, 2.9, '#2F62C4', O(2, '@two')) + t.tx(354, 432, '200 in a busy second', O(2, '@two'), SZ(21, 'blue'));
    s += t.sheet(80, 476, 1120, 162, O(3, 0)) + [['the file', 26, '@file', '@twenty', ''], ['the index', 21, '@index#2', '@twenty#2', 'blue']].map(function (q, i) { var y = 496 + i * 66; return t.tx(104, y + 35, q[0], O(3, i ? '@twenty#2' : 0), SZ(24)) + t.cell(230, y, q[1] * 33, 54, q[1] + ' million characters', O(3, q[3]), i ? 'blue' : 'q', SZ(24, i ? 'blue' : 'q')); }).join('');
    return { s: s, dy: 0 };
  };

  S[12] = function () {
    var s = '', nr = function (x, y, n, o) { return p('<circle class="own" cx="' + x + '" cy="' + y + '" r="16" fill="#1E4F53"/><text class="own" x="' + x + '" y="' + (y + 7.400) + '" text-anchor="middle" style="font-size:21px;font-weight:700;fill:#fff">' + n + '</text>', o); };
    s += t.pay(O(0, 0, 0, ['1@payment'])) + t.now1([[1, '@new', 'a payment', 'pay'], [2, 0, 'pay-5 adam 70', 'pay']]) + t.file(O(0, 0, 0, ['1@line', '3@file'])) + t.lns(1, 4, O(0, 0)) + t.index(O(0, 0, 0, ['1@key', '3@index']), t.IXR);
    s += t.aw(O(1, '@line')) + nr(398, 192, 1, O(1, '@line')) + t.does([[1, '@two', 'two writes'], [2, '@stops', null]]);
    s += t.ln(5, t.LN[5], O(2, '@what', 0, ['3@file', '3@five#2'])) + p(t.GOOD(F.x + F.w - 32, t.RY(5) + 17, 13), O(2, '@what', 3)) + t.off('pay', 'stops here', O(2, '@stops')) + nr(321, 217, 2, O(1, '@key')) + t.arrow('M353,202 V244', 353, 251, 'd', O(1, '@key', '2@between'), '#4B8F93') + p('<path class="own" d="M353,202 V222" stroke="#C4674F" stroke-width="4" stroke-linecap="round"/>' + t.BAD(353, 234, 12), O(2, '@between'));
    k.dir = t.FP; s += t.ter(80, 436, 770, 3, t.NL, [['$ grep -w pay-5 index.txt', O(2, '@nina')], ['$ grep -w pay-5 payments.txt', O(3, '@reads'), 0, 1], ['pay-5 adam 70', O(3, '@there', 0, ['3@there']), 0, 2]], O(2, '@nina'), 32);
    s += t.cell(600, 487, 228, 30, 'no line comes', O(3, '@no'), 'bad', SZ(20.5, 'bad'));
    s += part(t.hl(896, 158, 304, 254) + '<rect class="sheet" x="896" y="158" width="304" height="254" rx="14"/>' + text(1048, 196, 'pay-5', SM(25)), KP(t.now0(O(3, 0)))) + t.cell(916, 218, 264, 56, 'index: no', O(3, '@no'), 'bad', SZ(24, 'bad')) + t.cell(916, 336, 264, 56, 'file: yes', O(3, '@there'), 'ok', SZ(24, 'ok'));
    var ne = function (x, y, o) { return p('<circle class="own" cx="' + x + '" cy="' + y + '" r="20" fill="#B24A31"/><path class="own" d="M' + (x - 9) + ',' + (y - 5) + ' h18 m-18,10 h18 M' + (x + 6) + ',' + (y - 11) + ' l-12,22" stroke="#fff" stroke-width="2.800" stroke-linecap="round"/>', o); };
    s += ne(1048, 305, O(4, '@agree')) + t.sheet(896, 436, 304, 146, O(4, '@two')) + t.cell(914, 486, 112, 72, '$520', O(4, '@two'), '', SZ(28)) + t.cell(1070, 486, 112, 72, '$480', O(4, '@two'), '', SZ(28)) + t.tx(970, 470, 'page', O(4, '@two'), SM(21)) + t.tx(1126, 470, 'report', O(4, '@two'), SM(21)) + ne(1048, 522, O(4, '@agree'));
    return { s: s, dy: 0 };
  };

  S[13] = function () {
    var s = '', M = t.movers('s13m');
    s += p(t.moonG(112, 130, 1.1) + text(148, 126, 'in the evening', SZ(23)) + text(148, 154, 'the lines of the full day', GR), O(0, 0));
    s += t.page(O(0, 0, 0, ['1@program', '5@page'])) + t.phone(O(0, 0)) + t.sum([[1, '@sum', '?'], [2, '@forty', '$480']]) + t.does([[1, '@read', 'reads all lines'], [5, '@reads', null]], t.PAGE) + t.upto([[5, '@reads', 'reads no line', 'pg']]) + t.ar(O(1, '@read', '5@keeps'));
    s += t.file(O(0, 0)) + [1, 2, 4].map(function (i) { return t.ln(i, t.LN[i], O(0, 0)); }).join('') + t.seq([[0, 0, ''], [1, '@other', 'q'], [2, '@adds', '']], function (v, o) { return t.ln(3, t.LN[3], o, v === 'q' ? 'q' : ''); });
    s += t.val(1, '500', O(2, '@five')) + t.val(2, '+20 = 520', O(2, '@twenty')) + t.val(3, 'not adam', O(2, '@twenty+500'), 'off') + t.val(4, '−40 = 480', O(2, '@forty', 0, ['2@forty']), 'ok');
    s += t.sheet(80, 436, 1120, 130, O(2, '@adds', 4)) + [['500', '@five', '', 104], ['+ 20', '@twenty', '', 376], ['− 40', '@minus', '', 648], ['= 480', '@forty', 'ok', 920]].map(function (q) { return t.cell(q[3], 462, 256, 78, q[0], O(2, q[1], 4), q[2], SZ(34, q[2])); }).join('');
    s += t.mark(M, [[1, '@read', 1], [1, '@lines', 2], [1, '@day', 3], [1, '@shops', 4], [2, 0, 1, 200], [2, '@twenty', 2], [2, '@minus', 4], [3, 0, 0]]);
    s += t.index(O(3, '@index', 5, ['3@index']), t.IXR) + part(t.box(80, 180, 290, 60, 'bad', 10) + text(225, 218, 'keys, but no shops', SM(23, 'bad')) + t.BAD(370, 182, 14), KP(t.now0(O(3, '@not#2', 5))));
    s += t.ter(80, 436, 560, 2, t.NS, [['sum:     adam 480, ' + t.red('43 ms'), O(4, '@forty', 0, ['4@forty'])], ['kept, 10,000 times: ' + t.green('0.3 ms'), O(5, '@reads', 0, ['5@reads']), 0, 1]], O(4, '@forty'), 32);
    s += t.sheet(670, 436, 530, 202, O(4, '@twenty')) + p(t.W200(694, 454), O(4, '@twenty')) + t.tx(696, 620, '20,000 shops ask. One phone is 100 shops', O(4, '@shops'), SZ(21));
    s += t.note([[0, 0, 'no sum is kept', 'off'], [5, '@keeps', 'adam 480', 'pg', ['5@keeps', '5@next', '6@answer']]]) + part(t.hl(590, 104, 304, 42) + t.box(590, 104, 304, 42, 'blue', 21) + text(742, 133, 'cache: an answer you keep', SM(22.5, 'blue')), KP(t.now0(O(6, '@cache', 0, ['6@cache']))));
    return t.end(s, 6, [M.go]);
  };
})();
