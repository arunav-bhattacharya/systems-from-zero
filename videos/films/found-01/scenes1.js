/* Steps 2, 5, 6, 7: three programs, one line for each payment, the key, memory and disk. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, F = t.FILE, GR = t.GREY;

  S[2] = function () {
    var s = '', E = '4@where', i;
    s += t.who(80, 108, t.NINA, 'Nina', 'developer at Fernpay', O(0, 0, E, ['1@nina']));
    s += t.sheet(440, 104, 760, 92, O(1, '@adam', E, ['1@adam'])) + p(k.known('message', 486, 150, 48) + text(526, 142, 'From Adam, to the team of Nina', GR), O(1, '@adam', E)) + t.tx(526, 176, '40 dollars are missing', O(1, '@forty', E), SZ(27, 'bad'));
    s += t.who(80, 262, t.ADAM, 'Adam', 'hardware shop', O(1, '@adam', E, ['2@counts', '3@books']));
    s += part(t.hl(440, 236, 360, 128) + '<g class="own"><rect x="440" y="236" width="360" height="128" rx="8" fill="#F1F8F3" stroke="#79AF8E" stroke-width="2"/><rect x="450" y="246" width="340" height="108" rx="5" fill="none" stroke="#A9CFB8" stroke-width="1.400"/></g>' + text(620, 280, 'from Fernpay', SM(21)) + text(620, 336, '$480', { a: 'middle', s: 'font-size:46px;font-weight:700' }), KP(t.now0(O(2, '@fernpay', E))));
    s += t.cell(840, 236, 360, 56, 'counts again: $480', O(2, '@counts', E), '', SZ(23)) + part(t.hl(840, 308, 360, 56) + t.box(840, 308, 360, 56, 'late', 9) + t.glass(872, 336, 1.1, '#6B5417') + text(900, 344, 'waits for an answer', SZ(23, 'late')), KP(t.now0(O(2, '@waits', E))));
    [['the page says', '$520', 80], ['the report says', '$480', 648]].forEach(function (q) { s += part(t.hl(q[2], 420, 552, 150) + '<rect class="sheet" x="' + q[2] + '" y="420" width="552" height="150" rx="14"/>' + text(q[2] + 276, 462, q[0], SM(24)) + text(q[2] + 276, 532, q[1], { a: 'middle', s: 'font-size:48px;font-weight:700' }), KP(t.now0(O(1, '@forty', '3@five')))); });
    // the book of Adam, the tax paper, and the 40 between the two
    s += part(t.hl(80, 412, 330, 210) + '<g class="own"><path d="M80,424 q82,-22 165,0 q83,-22 165,0 V610 q-82,-20 -165,0 q-83,-20 -165,0 Z" fill="#fff" stroke="#6E86AB" stroke-width="2.200" stroke-linejoin="round"/><path d="M245,424 V610" stroke="#6E86AB" stroke-width="2"/><path d="M100,486 h124 M100,520 h124 M100,554 h124 M266,486 h124 M266,520 h124" stroke="#DCE5F2" stroke-width="2.600"/></g>' + text(162, 462, 'his book', SM(21)) + text(327, 462, 'sales', SM(21)) + text(327, 582, '$520', { a: 'middle', s: 'font-size:36px;font-weight:700' }), KP(t.now0(O(3, '@five', E))));
    s += t.arrow('M424,517 H470', 476, 517, 'r', O(3, '@tax', E)) + part(t.hl(490, 412, 270, 210) + '<g class="own"><rect x="490" y="412" width="270" height="210" rx="6" fill="#fff" stroke="#B7975F" stroke-width="2"/><path d="M514,474 h222" stroke="#D9CBB0" stroke-width="2.600"/></g>' + text(625, 454, 'Tax', SM(27, 'rp')) + text(625, 522, 'he pays for', SM(22)) + text(625, 578, '$520', { a: 'middle', s: 'font-size:36px;font-weight:700' }), KP(t.now0(O(3, '@tax', E))));
    s += t.two(800, 452, 400, 130, '520 − 480 = 40 dollars', 'money that he never got', O(3, '@never', E), 'bad', [27, 22]);
    // three programs: payment left, report in the middle, page right. Under two of them the sum that they make
    var X = [80, 465, 850], w = 350, cd = function (i, name, kind, o) { return part(t.head({ x: X[i], y: 104, w: w, h: 316 }, name, kind), KP(t.now0(o))); };
    X.forEach(function (x, i) { s += part(t.box(x, 104, w, 316, 'off', 14) + text(x + w / 2, 270, 'a program', SM(24, 'off')), KP(t.now0(O(4, L(4, '@three', i * 180), ['5@payment', '7@report', '6@page'][i])))); });
    s += t.sheet(465, 492, 350, 136, O(4, '@two')) + t.sheet(850, 492, 350, 136, O(4, '@two')) + t.tx(640, 530, 'the report says', O(4, '@two'), SM(22)) + t.tx(1025, 530, 'the page says', O(4, '@two'), SM(22)) + t.tx(640, 596, '$480', O(4, '@two', 0, ['7@evening']), SM(48)) + t.tx(1025, 596, '$520', O(4, '@two', 0, ['6@sales']), SM(48));
    s += t.two(80, 492, 350, 136, 'Two sums for one day', 'where do they come from?', O(4, '@where'), 'blue', [25, 22]);
    s += cd(0, 'payment program', 'pay', O(5, '@payment', 0, ['5@payment'])) + t.cell(104, 164, 302, 44, 'a payment', O(5, '@takes'), 'pay', SZ(22, 'pay')) + t.arrow('M255,212 V232', 255, 238, 'd', O(5, '@writes'), '#4B8F93') + t.cell(104, 246, 302, 44, 'writes it down', O(5, '@writes'), 'pay', SZ(22, 'pay')) + t.who(100, 314, t.CUST, 'A customer', 'waits', O(5, '@customer')) + t.dial('s2c', 372, 356, 23, O(5, '@quick'));
    s += cd(2, 'page program', 'pg', O(6, '@page', 0, ['6@page'])) + part('<g transform="translate(' + (1025 - t.PH.x - 115) + ' -96)">' + t.phone(O(0, 0)) + '</g>', KP(t.now0(O(6, '@shows')))) + t.tx(1025, 262, '$520', O(6, '@sales'), { a: 'middle', s: 'font-size:42px;font-weight:700' }) + t.cell(874, 348, 302, 48, 'at each moment', O(6, '@each'), 'pg', SZ(23, 'pg')) + t.arrow('M1025,426 V478', 1025, 484, 'd', O(6, '@sales'), '#8E78A8');
    s += cd(1, 'report program', 'rp', O(7, '@report', 0, ['7@report']));
    for (i = 0; i < 5; i++) s += p('<path class="own" d="M500,' + (172 + i * 27) + ' h' + [180, 150, 166, 140, 172][i] + '" stroke="#CDB892" stroke-width="9" stroke-linecap="round"/>', O(7, L(7, '@goes', i * 130)));
    s += t.tx(700, 236, 'all', O(7, '@all'), SZ(24, 'rp')) + t.tx(700, 264, 'payments', O(7, '@payments'), SZ(22, 'rp')) + t.cell(489, 348, 210, 48, 'one time', O(7, '@one'), 'rp', SZ(23, 'rp')) + t.moon(756, 372, 1.25, O(7, '@evening')) + t.arrow('M640,426 V478', 640, 484, 'd', O(7, '@evening'), '#B7975F');
    return { s: s, dy: 0, go: t.end('', 7, [t.spin('s2c', [[5, '@quick', 0, .25, 900]])]).go };
  };

  // one thing that a shop sells: a card in the lower half
  var sale = function (i, g, a, b, c, o, ob, kind) { if (i === 3) { var g0 = g; g = function (x, y, z) { return g0(x - 2, y, 1); }; } var x = [80, 364, 648, 932][i], y = 452, w = 268; return part(t.hl(x, y, w, 168) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="168" rx="14"/>' + g(x + 66, y + 84, 1.25) + text(x + 128, y + 58, a, SZ(23)) + [].concat(b).map(function (q, j) { return text(x + 128, y + 90 + (i === 3 ? j * 24 - 7 : 0), q, GR); }).join(''), KP(t.now0(o))) + t.tx(x + 128, y + (i === 3 ? 148 : 136), c, ob, SZ(30, kind || '')); };
  S[5] = function () {
    var s = '', i;
    s += t.pay(O(0, 0, 0, ['1@program', '2@program'])) + t.now1([[1, '@payment', 'a payment', 'pay'], [3, '@pay', 'pay-1 adam 500', 'pay'], [4, '@pay', 'pay-2 adam 20', 'pay'], [4, '@pay#2', 'pay-3 rosa 20', 'pay'], [6, '@pay', 'pay-4 adam -40', 'pay']]) + t.does([[1, '@keep', 'where to keep it?'], [2, 0, 'writes one line']]);
    s += t.file(O(1, '@file', 0, ['1@file', '7@file'])) + p(k.known('disk', F.x + 262, F.y + 20, 27) + text(F.x + 284, F.y + 27, 'on the disk', SZ(20.5)), O(1, '@disk'));
    s += t.aw(O(2, '@writes')) + part('<rect class="own" x="440" y="' + (t.RY(1) + 2) + '" width="400" height="31" rx="7" fill="#EEF4FD" stroke="#4F7FCB" stroke-width="2" stroke-dasharray="7 5"/>' + text(640, t.RY(1) + 25, 'one line for each payment', SM(21, 'blue')), KP(t.now0(O(2, '@one', '3@morning'))));
    s += t.ln(1, t.LN[1], O(3, '@five', 0, ['3@five'])) + t.ln(2, t.LN[2], O(4, '@twenty', 0, ['4@twenty'])) + t.ln(3, t.LN[3], O(4, '@twenty#2', 0, ['4@twenty#2'])) + t.ln(4, t.LN[4], O(6, '@minus'), 'blue');
    s += p(t.sunG(928, 128, .95) + text(962, 136, 'in the morning', SZ(23)), O(3, '@morning', '5@afternoon')) + p(t.sunG(928, 128, .95) + text(962, 136, 'in the afternoon', SZ(23)), O(5, '@afternoon', 7));
    s += t.who(910, 162, t.ADAM, 'Adam', 'hardware shop', O(3, '@adam', 7, ['3@adam', '4@adam'])) + t.who(910, 248, t.ROSA, 'Rosa', 'a baker', O(4, '@rosa', 7, ['4@rosa'])) + t.who(910, 334, t.CUST2, 'A customer', 'brings the drill', O(5, '@customer', 7, ['5@customer']));
    ['3@ladder', '4@screws', '4@cake', '5@drill'].forEach(function (q, i) { var x = [80, 364, 648, 932][i]; s += part('<rect class="own" x="' + x + '" y="452" width="268" height="168" rx="14" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>' + text(x + 134, 544, 'a sale', SM(23, 'off')), KP(t.now0(O(2, '@each', q)))); });
    s += sale(0, t.ladderG, 'a ladder', 'Adam', '$500', O(3, '@ladder'), O(3, '@five')) + sale(1, t.screwG, 'screws', 'Adam', '$20', O(4, '@screws'), O(4, '@twenty')) + sale(2, t.cakeG, 'a cake', 'Rosa', '$20', O(4, '@cake'), O(4, '@twenty#2')) + sale(3, t.drillG, 'a drill', ['from an', 'earlier day'], '−$40', O(5, '@drill'), O(5, '@forty'), 'blue');
    // no old line changes
    s += p(t.penG(F.x + 250, t.RY(1) + 26, .6) + t.BAD(F.x + 316, t.RY(1) + 16, 14), O(6, '@change', '6@add'));
    s += t.arrow('M880,206 V338', 880, 344, 'd', O(7, '@order')) + t.tx(902, 284, 'in its order', O(7, '@order', '7@each'), SZ(23, 'blue'));
    ['yesterday', 'today', 'tomorrow'].forEach(function (d, i) { s += t.fl(920 + i * 22, 118 + i * 98, 220, 82, d, O(7, L(7, '@each', i * 260)), i === 1 ? 'blue' : '', 23); });
    return { s: s, dy: 0 };
  };

  S[6] = function () {
    var s = '', i, Q = [1, 2, 3, 4];
    s += t.who(80, 104, t.CUST, 'A customer', 'on the telephone', O(0, 0, 0, ['1@customer', '2@customer'])) + part(t.hl(80, 200, 290, 88) + '<g class="own"><path d="M94,200 H356 a14,14 0 0 1 14,14 V274 a14,14 0 0 1 -14,14 H94 a14,14 0 0 1 -14,-14 V214 a14,14 0 0 1 14,-14 h18 l8,-13 l8,13 Z" fill="#F1F5FB" stroke="#8FA3C4" stroke-width="1.800"/></g>' + text(225, 236, 'Did my payment', SM(23)) + text(225, 266, 'of 20 dollars work?', SM(23)), KP(t.now0(O(1, '@did'))));
    s += t.file(O(0, 0)) + Q.map(function (i) { return t.ln(i, t.LN[i], O(0, 0, '3@name', i === 2 || i === 3 ? ['2@two'] : [])) + t.ln(i, t.LN[i].slice(6), O(3, '@name', 0, i === 3 ? ['3@three', '4@three'] : []), '', 82); }).join('');
    s += t.val(2, '?', O(2, '@which', 3), 'late') + t.val(3, '?', O(2, '@which', 3), 'late');
    Q.forEach(function (i) { var y = t.RY(i); s += part('<rect class="own" x="' + (F.x + 43) + '" y="' + (y + 2) + '" width="82" height="30" rx="7" fill="#DCE7FA" stroke="#3F7BD8" stroke-width="2"/>' + t.mo(F.x + 50, y + 25, 'pay-' + i, 22.5, '#1D3566', 650), KP(t.now0(O(3, '@name')))); });
    s += t.who(910, 104, t.NINA, 'Nina', 'developer', O(2, '@nina', 0, ['2@nina'])) + t.two(896, 212, 304, 92, 'two lines', 'which one is it?', O(2, '@two', 3), 'late', [25, 22]) + t.two(896, 212, 304, 92, 'pay-3', 'a name of its own', O(3, '@name', '4@never'), 'blue', [27, 22]) + t.two(896, 212, 304, 92, 'pay-3', 'no other payment gets it', O(4, '@never'), 'blue', [27, 21]);
    k.dir = t.FP; s += t.ter(80, 426, 770, 5, t.NL, [['$ grep -w 20 payments.txt', O(2, 0), 0, 0, 's6a', L(2, '@searches', 0), 42], ['pay-2 adam 20', O(2, '@two', 0, ['2@two']), 0, 1], ['pay-3 rosa 20', O(2, '@two', 0, ['2@two']), 0, 2], ['$ grep -w pay-3 payments.txt', O(4, '@another'), 0, 3, 's6b', L(4, '@another', 200), 42], [t.green('pay-3 rosa 20'), O(4, '@one', 0, ['4@one']), 0, 4]], O(2, 0), 30);
    s += part(t.hl(890, 436, 310, 202) + t.box(890, 436, 310, 202, 'blue', 14) + '<g transform="translate(1045 492) scale(1.5)">' + t.keyG('key', 'blue', 104) + '</g>' + text(1045, 566, 'a name that only', SM(23, 'blue')) + text(1045, 596, 'one payment has', SM(23, 'blue')), KP(t.now0(O(5, '@key', 0, ['5@key']))));
    return k.typed({ s: s, dy: 0, go: {} }, 5);
  };

  S[7] = function () {
    var s = '', X = 290, Xw = 350, Y = [104, 284], h = 158;
    var lab = function (i, name, icon, o) { return part(t.hl(80, Y[i], 180, h) + t.box(80, Y[i], 180, h, 'q', 14) + k.known(icon, 170, Y[i] + 58, 62) + text(170, Y[i] + 126, name, SM(22)), KP(t.now0(o))); };
    var prog = function (i, o) { return part(t.head({ x: X, y: Y[i], w: Xw, h: h }, 'the program', 'pay'), KP(t.now0(o))); };
    // the switch in the head of a program
    var sw = function (i, list) { return t.seq(list, function (v, o) { var x = X + Xw - 74, y = Y[i] + 8; return part((v ? '' : '<rect class="own" x="' + X + '" y="' + (Y[i] + 40) + '" width="' + Xw + '" height="' + (h - 40) + '" rx="12" fill="#1B2233" fill-opacity=".6"/>') + '<rect class="own" x="' + x + '" y="' + y + '" width="54" height="26" rx="13" fill="' + (v ? '#3F8F5F' : '#8A94A6') + '"/><circle class="own" cx="' + (x + (v ? 41 : 13)) + '" cy="' + (y + 13) + '" r="10.500" fill="#fff"/>' + text(x - 10, y + 20, v ? 'on' : 'off', { a: 'end', s: 'font-size:20.5px;font-weight:650;fill:' + (v ? '#1F5F40' : '#4A5670') }), KP(o)); }); };
    s += prog(0, O(0, 0, 0, ['1@program']));
    s += t.cell(690, Y[0] + 24, 240, 50, 'a new version', O(1, '@version', 2), '', SZ(23)) + t.cell(690, Y[0] + 88, 240, 50, 'a fault', O(1, '@fault', 2), '', SZ(23));
    var va = function (v, o, kind) { return part(t.hl(X + 14, Y[0] + 68, Xw - 28, 50) + t.box(X + 14, Y[0] + 68, Xw - 28, 50, kind || 'blue', 9) + t.mo(X + 28, Y[0] + 101, v, 21, C[kind || 'blue'][2], 600), KP(t.now0(o))); };
    s += va('payment = pay-1 adam 500', O(2, '@variable', '3@stops+500', ['2@variable'])) + va('payment =', O(3, '@starts', 0, ['3@variable']), 'bad') + t.tx(X + 20, Y[0] + 149, 'a variable', O(2, '@variable#2'), SZ(21));
    s += lab(0, 'in memory', 'memory', O(2, '@memory', 0, ['2@memory'])) + sw(0, [[0, 0, 1], [1, '@stop', 0], [2, 0, 1], [3, '@stops', 0], [3, '@starts', 1]]);
    s += t.two(690, Y[0] + 30, 510, 98, 'after the stop: nothing', 'the payment is gone', O(3, '@gone'), 'bad', [26, 22]);
    s += prog(1, O(4, 0)) + sw(1, [[4, 0, 1], [4, '@stop', 0], [4, '@start', 1]]) + t.cell(X + 14, Y[1] + 68, Xw - 28, 50, 'writes the line', O(4, '@writes'), 'pay', SZ(22, 'pay')) + t.arrow('M646,363 H676', 682, 363, 'r', O(4, '@writes'), '#4B8F93');
    s += lab(1, 'on the disk', 'disk', O(4, '@disk')) + p(t.flG(694, Y[1], 250, h, '') + t.mo(714, Y[1] + 32, 'test.txt', 20.5, '#4A5670'), O(4, '@writes')) + p(t.mo(714, Y[1] + 84, 'pay-1 adam 500', 22, '#1F2A44', 600), O(4, '@line')) + t.cell(708, Y[1] + 100, 222, 44, 'still there', O(4, '@still'), 'ok', SZ(22, 'ok'));
    s += part(t.hl(974, Y[1], 226, h) + t.box(974, Y[1], 226, h, 'blue', 14) + text(1087, Y[1] + 66, 'durable', SM(33, 'blue')) + text(1087, Y[1] + 104, 'still there', SM(22, 'blue')) + text(1087, Y[1] + 132, 'after a stop', SM(22, 'blue')), KP(t.now0(O(5, '@durable', 0, ['5@durable']))));
    k.dir = t.FP; var cy = 458;
    s += t.ter(80, cy, 1120, 4, t.NL, [['$ sh -c \'p="pay-1 adam 500"; echo "now: $p"\'', O(2, 0)], ['now: pay-1 adam 500', O(2, '@variable', 0, ['2@variable']), 0, 1], ['$ sh -c \'echo "after the stop: $p"\'', O(3, 0), 0, 2], ['after the stop:', O(3, '@empty', 0, ['3@empty']), 1, 3]], O(2, 0, 4), 28);
    s += t.ter(80, cy, 1120, 3, t.NL, [['$ sh -c \'echo "pay-1 adam 500" &gt; test.txt\'', O(4, '@writes')], ["$ sh -c 'cat test.txt'", O(4, '@start'), 0, 1], [t.green('pay-1 adam 500'), O(4, '@still', 0, ['4@still']), 0, 2]], O(4, 0, 6), 28);
    // the power fails; the title of a later video
    var y = 464; s += t.sheet(80, y, 560, 172, O(6, 0)) + part('<g class="own" transform="translate(176 ' + (y + 84) + ')"><path d="M-70,0 h34" stroke="#33456B" stroke-width="7" stroke-linecap="round"/><rect x="-38" y="-21" width="32" height="42" rx="7" fill="#33456B"/><path d="M-6,-10 h15 M-6,10 h15" stroke="#33456B" stroke-width="5" stroke-linecap="round"/><rect x="26" y="-29" width="46" height="58" rx="9" fill="#F1F5FB" stroke="#8FA3C4" stroke-width="2.200"/><path d="M38,-10 h13 M38,10 h13" stroke="#33456B" stroke-width="5" stroke-linecap="round"/></g>' + text(178, y + 146, 'the power fails', SM(21)), KP(t.now0(O(6, '@power'))));
    s += p(t.flG(330, y + 20, 286, 132, '') + '<path class="own" d="M352,' + (y + 54) + ' h190 M352,' + (y + 80) + ' h160" stroke="#C3CFE2" stroke-width="7" stroke-linecap="round"/>', O(6, 0)) + part('<rect class="own" x="342" y="' + (y + 98) + '" width="262" height="40" rx="8" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="2" stroke-dasharray="7 5"/>' + text(473, y + 126, 'the last lines: lost?', SM(22, 'bad')), KP(t.now0(O(6, '@last'))));
    s += part(t.hl(690, y, 510, 172) + '<rect class="own" x="690" y="' + y + '" width="510" height="172" rx="16" fill="#22304F"/><circle class="own" cx="764" cy="' + (y + 86) + '" r="34" fill="#fff"/><path class="own" d="M754,' + (y + 68) + ' l30,18 l-30,18 Z" fill="#22304F"/><text class="own" x="822" y="' + (y + 148) + '" style="font-size:21px;font-weight:560;fill:#C9D6EE">a later video</text>', KP(t.now0(O(7, '@later')))) + p('<text class="own" x="822" y="' + (y + 78) + '" style="font-size:27px;font-weight:650;fill:#fff">Saved, but not</text><text class="own" x="822" y="' + (y + 112) + '" style="font-size:27px;font-weight:650;fill:#fff">on the disk</text>', O(7, '@saved'));
    return { s: s, dy: 0 };
  };
})();
