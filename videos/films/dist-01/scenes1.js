/* Steps 2 to 5: the two lines in the log, why nobody stopped it, the three places of a request, and the small network on the laptop. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C, Z = t.Z;

  // one line in the log of a server, and the sign of twenty seconds between two lines
  S[2] = function () {
    var s = '', M = t.movers('a2'), yr = 334, ya = 390; k.dir = '';
    s += W.who('Olivia', 150, 196, 1.15, O(0, 0, 0, ['1@olivia'])) + t.two(250, 104, 350, 88, 'Fernpay', 'an app to pay with the phone', O(1, '@fernpay', 0, ['1@company']), 'blue', [27, 21.5]);
    s += t.sheet(640, 104, 560, 116, O(1, '@frank', 0, ['1@message'])) + W.who('cu10', 706, 198, .86, O(1, '@frank'), { who: 'cu10' }, 0) + t.tx(780, 144, 'Frank', O(1, '@frank'), { s: 'font-size:21px;fill:#4A5670' }) + t.tx(780, 184, '“I paid taxi 88 two times!”', O(1, '@message'), { s: 'font-size:25px;font-weight:650' });
    // the phone and the server
    s += t.ph(80, 276, 130, 158, O(2, 0, 0, ['2@phone']), 'Fernpay') + part(t.hl(860, 276, 340, 158) + '<rect class="sheet" x="860" y="276" width="340" height="158" rx="14"/>' + k.known('rack', 918, 334, 76) + text(972, 330, 'server', { s: 'font-size:26px;font-weight:650' }) + text(972, 360, 'a computer', { s: 'font-size:21px;fill:#4A5670' }), KP(O(2, '@server', 0, ['2@server'])));
    s += t.cell(92, 342, 106, 42, 'pay', O(2, 0), 'blue') + [0, 1, 2, 3].map(function (i) { return p('<g class="own"><rect x="' + (874 + i * 30) + '" y="392" width="20" height="32" rx="5" fill="#33405E"/><rect x="' + (876.5 + i * 30) + '" y="396" width="15" height="22" rx="2" fill="#DCE7FA"/></g>', O(2, L(2, '@many', i * 90))); }).join('') + t.tx20(1000, 416, 'many phones', O(2, '@many'));
    s += t.arrow('M222,' + yr + ' H844', 848, yr, 'r', O(2, '@talks'), '#8FA9D6') + t.arrow('M848,' + ya + ' H226', 222, ya, 'l', O(3, '@answer'), '#93BFA5');
    var rq = '<g>' + t.cardG('pay 40 dollars to taxi 88', 'blue', 274, null, 42) + '</g>', an = t.cardG('paid', 'ok', 110, null, 42);
    s += M.add(rq, [[3, '@sends', 360, yr], [3, '@pay', 690, yr, 1500]]) + M.add(an, [[3, '@answer', 780, ya], [3, '@paid', 300, ya, 800]]);
    s += t.lbl(540, 304, 'request', O(3, '@request', 0, ['3@request']), 'blue') + t.lbl(540, 430, 'answer', O(3, '@answer', 0, ['3@answer']), 'ok');
    // the log
    s += t.ter(80, 456, 1120, 2, 'the real server, log', [['14:02:11 paid 40, payment 8005', O(4, '@day')], ['14:02:31 paid 40, payment 8006', O(5, '@two')]], O(4, '@file', 0, ['4@log']), 30);
    s += p(k.known('log', 1158, 310, 42), O(4, '@writes', 0, ['4@writes']));
    s += p('<path class="own" d="M476,522 h22 v30 h-22" fill="none" stroke="#8FB0EA" stroke-width="2.600" stroke-linecap="round" stroke-linejoin="round"/>', O(5, '@twenty')) + t.cell(514, 516, 210, 42, '20 seconds', O(5, '@twenty'), 'blue');
    s += t.cell(80, 592, 1120, 44, 'one taxi, and two times 40 dollars', O(5, '@both', 0, ['5@paid']), 'bad');
    return t.end(s, 5, [M.go]);
  };

  // a mast, a wifi sign
  t.mastG = function (x, y, off) { var c = off ? '#A3AEC2' : '#3F6FC0'; return '<g class="own" fill="none" stroke="' + c + '" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"><path d="M' + (x - 13) + ',' + (y + 26) + ' L' + x + ',' + (y - 12) + ' L' + (x + 13) + ',' + (y + 26) + ' M' + (x - 8) + ',' + (y + 12) + ' h16 M' + (x - 4.500) + ',' + y + ' h9"/><path d="M' + (x - 10) + ',' + (y - 5) + ' a12,12 0 0 1 0,-17 M' + (x + 10) + ',' + (y - 5) + ' a12,12 0 0 0 0,-17 M' + (x - 17) + ',' + (y + 1) + ' a21,21 0 0 1 0,-29 M' + (x + 17) + ',' + (y + 1) + ' a21,21 0 0 0 0,-29"/></g>'; };
  t.wifiG = function (x, y, z, c) { z = z || 1; return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')" fill="none" stroke="' + (c || '#3F6FC0') + '" stroke-width="4" stroke-linecap="round"><path d="M-23,-6 a33,33 0 0 1 46,0 M-15,3 a21,21 0 0 1 30,0 M-7.500,11 a10.500,10.500 0 0 1 15,0"/><circle cx="0" cy="19" r="2.200" fill="' + (c || '#3F6FC0') + '"/></g>'; };
  S[3] = function () {
    var s = '', M = t.movers('a3'), X = [170, 640, 1110], ty = 128;
    s += t.line('M90,' + ty + ' H1190', O(0, 0), '#9AA7BF', 3);
    [['14:02:11', 1, '@first'], ['14:02:21', 4, '@ten'], ['14:02:31', 5, '@tapped']].forEach(function (q, i) { s += p('<circle class="own" cx="' + X[i] + '" cy="' + ty + '" r="8" fill="#3F6FC0" stroke="#fff" stroke-width="2.500"/>' + text(X[i], ty + 36, q[0], { a: 'middle', s: 'font-size:23px;font-weight:650' }), O(q[1], q[2], 0, [q[1] + q[2]])); });
    s += t.cell(X[0] + 62, 140, 190, 40, 'payment 8005', O(1, '@money'), '', t.S(21)) + t.cell(X[1] + 62, 140, 140, 40, 'no network', O(4, '@no', 0, ['4@network']), 'bad', t.S(21, 'bad')) + t.cell(X[2] - 246, 140, 180, 40, 'payment 8006', O(5, '@server+120'), '', t.S(21));
    // the phone, its two networks, the server
    s += t.ph(80, 212, 150, 282, O(0, 0), 'Fernpay') + t.pay(O(0, 0)).replace('x="160"', 'x="155"').replace('y="182"', 'y="294"') + t.seq([[0, 0, ['sent', 'it waits'], 'blue'], [4, '@no', ['no', 'network'], 'bad', ['4@network']], [5, '@tapped', ['sent', 'again'], 'blue', ['5@tapped']]], function (v, o, kind) { return t.two(93, 312, 124, 66, v[0], v[1], o, kind, [21.5, 21]); });
    var net = function (y, g, a, b, o) { return p(t.hl(330, y, 270, 92) + '<rect class="sheet" x="330" y="' + y + '" width="270" height="92" rx="12"/>' + g + text(392, y + 38, a, { s: 'font-size:21.5px;font-weight:650' }) + text(392, y + 68, b || '', { s: 'font-size:21px;fill:#4A5670' }), o); };
    s += t.tx(392, 300, 'connected', O(0, 0, '2@wifi'), { s: 'font-size:21px;fill:#4A5670' }).replace(/^/, net(232, t.mastG(360, 280), 'mobile network', '', O(0, 0, 0, ['2@mobile']))) + net(386, t.wifiG(361, 426, .9), 'wifi of the airport', '', O(2, '@wifi', 0, ['2@wifi']));
    s += t.line('M236,280 H324', O(0, 0, '2@wifi'), '#4F7FCB', 4) + t.line('M236,280 H324', O(2, '@wifi'), '#B4C0D6', 3, '3 9') + t.line('M236,432 H324', O(2, '@wifi'), '#4F7FCB', 4);
    s += t.tx(392, 300, 'address A', t.now0(O(3, '@old', 0, ['3@old'])), { s: 'font-size:21px;font-weight:650;fill:#4A5670' }) + t.tx(392, 454, 'address B', t.now0(O(3, '@new')), { s: 'font-size:21px;font-weight:700;fill:#2A56A8' });
    s += part(t.hl(900, 212, 300, 282) + '<rect class="sheet" x="900" y="212" width="300" height="282" rx="14"/>' + k.known('rack', 932, 244, 36) + text(962, 253, 'server', { s: 'font-size:24px;font-weight:650' }) + t.box(920, 384, 260, 92, '', 10) + text(1050, 414, 'account of Frank', { a: 'middle', s: 'font-size:21px;fill:#4A5670' }), KP(O(0, 0))) + t.seq([[0, 0, '200'], [1, '@took', '160', 'd', ['1@money']], [5, '@server+120', '120', 'd', ['5@request']]], function (v, o) { return t.tx(1050, 459, v, t.now0(o), { a: 'middle', s: 'font-size:37px;font-weight:700' }); });
    s += t.cell(920, 272, 260, 42, '8005: paid', O(1, '@took', 0, ['1@took']), 'ok') + t.cell(920, 326, 260, 42, '8006: paid', O(5, '@server+120'), 'ok');
    s += M.add(t.ansG(), [[1, '@sent', 880, 300], [1, '@answer', 760, 300, 800], [3, '@went', 694, 292, 700], [3, '@nobody', 694, 292, 1, 0]]) + M.add(t.lostG('paid'), [[3, '@nobody', 694, 292]]) + t.lbl(694, 342, 'nobody is there', O(3, '@nobody', 0, ['3@nobody']), 'bad');
    s += M.add(t.reqG(), [[5, '@again', 666, 432], [5, '@again+180', 838, 432, 850], [5, '@server+100', 838, 432, 1, 0]]) + t.cell(600, 510, 600, 40, 'the server sees a new request, like any other', O(5, '@new', 0, ['5@other']), '', t.S(21.5));
    s += M.add(t.qd('blue'), [[5, '@tapped', 244, 432], [5, '@tapped+120', 318, 432, 240], [5, '@again', 318, 432, 60, 0]]);
    // another day plan: two taxis for 40 dollars are possible
    s += t.sheet(80, 562, 800, 76, O(6, '@and', 0, ['6@two'])) + t.two(92, 570, 150, 60, 'another', 'person', O(6, '@and'), '', [20.5, 20.5]) + t.tx(0, 0, '', O(6, '@and'), { s: 'font-size:21px;fill:#4A5670' }) + [['08:10', 'taxi 12, 40 dollars'], ['18:40', 'taxi 30, 40 dollars']].map(function (q, i) { return t.cell(256 + i * 310, 576, 300, 48, q[0] + '   ' + q[1], O(6, i ? '@forty' : '@two'), 'ok', t.S(21.5, 'ok')); }).join('') + t.cell(900, 570, 300, 60, 'no check stops it', O(6, '@no', 0, ['6@check']), 'bad');
    return t.end(s, 6, [M.go]);
  };

  S[4] = function () {
    var s = '', M = t.movers('a4'), i, PL = ['on the way there', 'in the server', 'on the way back'];
    s += W.who('Olivia', 1110, 214, 1.3, O(0, 0, 0, ['1@olivia'])) + t.cell(880, 302, 320, 50, 'where does it get stuck?', O(1, '@where', '4@three', ['1@stuck']), 'blue', t.S(23, 'blue'));
    s += t.phone(O(0, 0), 'phone') + t.pay(O(0, 0)) + t.srv(O(1, '@way', '5@tunnel', ['1@way'])) + t.lanes(O(1, '@way', '5@tunnel'), O(1, L(1, '@way', 500), '5@tunnel'));
    s += M.add(t.reqG(), [[2, '@goes', 300, 204], [2, '@server', 743, 204, 700], [2, '@works', 743, 258, 300], [2, '@answer', 743, 258, 1, 0]]) + M.add(t.ansG(), [[2, '@answer', 608, 258], [2, '@comes', 312, 258, 1000], [3, 0, 312, 258, 1, 0]]);
    s += t.cell(330, 124, 230, 46, PL[0], O(2, '@goes', '5@tunnel', ['2@goes', '3@three']), 'blue', t.S(22, 'blue')) + t.cell(656, 296, 174, 46, PL[1], O(2, '@works', '5@tunnel', ['2@works', '3@three']), 'blue', t.S(22, 'blue')) + t.cell(330, 288, 230, 46, PL[2], O(2, '@answer', '5@tunnel', ['2@back', '3@three']), 'blue', t.S(22, 'blue'));
    PL.forEach(function (q, i) {
      var x = 80 + i * 380; s += t.sheet(x, 392, 360, 152, O(3, L(3, '@three', i * 130))) + t.tx(x + 20, 426, q, O(3, L(3, '@three', i * 130)), { s: 'font-size:22px;font-weight:650' });
      s += t.cell(x + 18, 446, 156, 54, 'lost', O(3, '@lost', 0, ['3@lost']), 'bad') + t.cell(x + 186, 446, 156, 54, '', O(3, '@late', 0, ['3@late']), 'off') + p(t.lateG(x + 222, 473) + text(x + 258, 481, 'late', { s: 'font-weight:650;fill:#4A5670' }), O(3, '@late'));
      [0, 1].forEach(function (j) { s += t.num(x + 96 + j * 168, 522, i * 2 + j + 1, t.now0(O(4, L(4, '@six', (i * 2 + j) * 110)))); });
    });
    s += t.cell(880, 302, 320, 54, '', O(4, '@three', 0, ['4@cases']), 'blue') + t.seq([[4, '@three', '3 x 2 = ?'], [4, '@six', '3 x 2 = 6']], function (v, o) { return t.tx(1040, 338, v, t.now0(o), { a: 'middle', s: 'font-size:27px;font-weight:700;fill:#1D3566' }); });
    // the tunnel of the opening comes over all of it
    s += p(t.hillG(262, 372, 596, 262) + text(560, 250, 'a tunnel', { a: 'middle', s: 'font-size:28px;font-weight:650;fill:#33405E' }), O(5, '@tunnel', 0, ['5@tunnel'])).replace('class="part ', 'class="part plain ') + M.add(t.reqG(), [[5, '@tunnel', 190, 334, 1, 0], [5, '@something', 190, 334], [5, '@goes', 284, 334, 500, 0]]);
    s += t.two(92, 196, 136, 66, 'nothing', 'comes out', O(5, '@nothing', 0, ['5@nothing']), 'off', [21.5, 20.5]);
    s += t.cell(80, 574, 1120, 52, 'the phone sees the same outside, in all six cases', O(5, '@nothing'), 'blue');
    return t.end(s, 5, [M.go]);
  };

  S[5] = function () {
    var s = '', M = t.movers('a5'), D = t.spin('dl5', [[5, '@network', 0, .6, 2500]]), cm = '$ curl -m 2 -d \'{"account": "frank", "to": "taxi 88", "amount": 40}\' localhost:18080/pay'; k.dir = '';
    s += t.phone(O(1, '@phone', 0, ['1@phone'])) + t.pay(O(1, '@phone')) + t.net(O(1, '@small', 0, ['1@program', '2@network'])) + t.srv(O(1, '@server', 0, ['1@server'])) + t.prog(O(1, '@server'));
    s += t.lanes(O(1, '@between'));
    s += t.sws(O(2, '@plays')) + t.sw(1, O(2, '@lose', '2@keep', ['2@lose']), 'blue') + t.sw(2, O(2, '@keep', '4', ['2@five']), 'blue') + t.sw(0, O(4, 0, 0, ['5@good']), 'blue');
    s += M.add(t.reqG(), [[2, '@lose', 300, 204], [2, '@lose+200', 434, 204, 350], [2, '@request', 434, 292, 350], [2, '@or', 434, 292, 200, 0], [2, '@keep', 300, 204], [2, '@keep+200', 434, 204, 350], [3, 0, 434, 204, 1, 0], [5, '@network', 300, 204], [5, '@network+200', 743, 204, 850], [5, '@answer', 743, 204, 1, 0]]);
    s += p(t.lateG(510, 204), O(2, '@five', 3));
    // her laptop
    s += W.who('Olivia', 150, 540, 1.1, O(0, 0, '4@waits'), 0, 0) + W.laptop(260, 428, 190, O(0, 0, '4@waits', ['1@laptop']), text(355, 490, 'a test', { a: 'middle', s: 'font-size:24px;font-weight:650' }));
    s += t.cell(520, 424, 320, 46, 'lose it: it never arrives', O(2, '@lose', '4@waits', ['2@lose']), '', t.S(22)) + t.cell(520, 482, 320, 46, 'keep it: 5 seconds later', O(2, '@keep', '4@waits', ['2@keep']), '', t.S(22));
    s += t.tab(O(3, '@table', 0, ['3@table'])) + t.toTab(O(3, '@table')) + t.accB(O(3, '@table')) + t.seq([[3, '@table', '200'], [5, '@answer', '160']], t.acc) + t.seq([[3, '@table', '0 rows'], [5, '@answer', '1 row']], t.cnt) + t.cell(870, 424, 330, 46, 'one row for each payment', O(3, '@row', '4@waits', ['3@row']), 'blue', t.S(22, 'blue'));
    s += t.dial('dl5', 128, 308, 30, O(4, '@waits', 0, ['4@two', '5@network'])) + t.tx(174, 317, '2 s', O(4, '@two'), { s: 'font-size:25px;font-weight:700' }) + t.two(92, 196, 136, 66, 'sent', 'it waits', O(5, '@network', '5@paid'), 'blue', [21.5, 20.5]) + t.cell(80, 384, 200, 44, 'timeout', O(4, '@timeout', 0, ['4@timeout']), 'blue') + t.tx20(300, 413, 'the limit for the wait', O(4, '@timeout'));
    s += t.row(0, t.R1, O(5, '@answer', 0, ['5@row'])) + M.add(t.ansG(), [[5, '@comes', 608, 258], [5, '@comes+150', 300, 258, 700], [5, '@paid', 200, 258, 200, 0]]) + t.two(92, 196, 136, 66, 'paid', '40 dollars', O(5, '@paid', 0, ['5@paid']), 'ok', [21.5, 20.5]);
    s += t.ter(80, 448, 1120, 2, 'test on a laptop, the phone', [[cm, O(4, '@waits'), 0, null, 'ty5', L(4, '@waits', 100), 38], ['paid, payment 8001', O(5, '@paid', 0, ['5@paid'])]], O(4, '@waits'), 32);
    s += t.cell(80, 590, 1120, 46, 'one payment: one row, and 40 dollars less', O(5, '@table#1', 0, ['5@row']), 'ok');
    return k.typed(t.end(s, 5, [M.go, D]), 5);
  };
})();
