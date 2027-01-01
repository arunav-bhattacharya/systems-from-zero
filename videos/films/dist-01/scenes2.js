/* Steps 6 to 9: the six cases on one stage, and all of them in one table. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C, Z = t.Z, yr = Z.yr, ya = Z.ya, yf = Z.yf, xn = Z.xn, xs = Z.xs;
  var CM = '$ curl -m 2 ... pay 40 to taxi 88', CU = function (n) { return 'curl: (28) Operation timed out after ' + n + ' milliseconds with 0 bytes received'; };
  // what stands in all three steps
  var base = function () { k.dir = ''; return t.field(O(0, 0)) + t.phone(O(0, 0)) + t.pay(O(0, 0)) + t.net(O(0, 0)) + t.sws(O(0, 0)) + t.tab(O(0, 0)) + t.toTab(O(0, 0)) + t.accB(O(0, 0)) + t.tx(174, 317, '2 s', O(0, 0), { s: 'font-size:25px;font-weight:700' }); };
  // the two consoles lines of two cases
  var con = function (a, b) { return t.ter(80, 388, 952, 4, 'test on a laptop, the phone', [[CM, O(a[1], a[2])], [CU(a[0]), O(a[3], a[4], 0, [a[3] + a[4]])], [CM, O(b[1], b[2])], [CU(b[0]), O(b[3], b[4], 0, [b[3] + b[4]])]], O(0, 0), 28); };
  // the words on the phone: sent, timed out, and dark when nobody waits. l = [[sentence, word, 's' | 'o' | 'd'], ...]
  var scr = function (l) { return t.seq(l, function (v, o) { return v === 's' ? t.wait(o) : v === 'o' ? t.out(Object.assign({}, o, { now: o.now })) : t.dark(o); }); };
  var old = function (n) { var V = ['0 rows, later 0', '0 rows, later 1', '0 rows, later 0', '0 rows, later 1'], s = ''; for (var i = 0; i < n; i++) s += t.six(i, [[0, 0, V[i], i % 2 ? 'ok' : '']], O(0, 0)); return s; };

  S[6] = function () {
    var s = base(), M = t.movers('a6'), D = t.spin('dl6', [[1, '@two', 0, 1, 1300], [3, '@late', 0, 1, 1300]]), D2 = t.spin('dm6', [[4, '@six', 0, 1, 1200]]);
    s += t.srv(O(0, 0)) + t.prog(O(0, 0)) + t.lanes(O(0, 0)) + t.dial('dl6', 128, 308, 30, O(0, 0, 0, ['1@two']));
    s += t.sw(1, O(1, '@case', '3@case', ['1@lost']), 'blue') + t.sw(2, O(3, '@case', 0, ['3@late']), 'blue');
    s += scr([[1, '@request', 's'], [1, '@gives', 'o', 0, ['2@timed']], [3, '@case', null], [3, '@request', 's'], [3, '@shows', 'o', 0, ['3@same']], [4, '@six', 'd']]);
    s += M.add(t.reqG(), [[1, '@request', 300, yr], [1, '@request+220', xn, yr, 450], [1, '@lost', xn, yf, 420], [1, '@lost+440', xn, yf, 1, 0], [3, '@request', 300, yr], [3, '@request+220', xn, yr, 450], [4, '@seconds', xs, yr, 700], [4, '@payment', xs, yr, 1, 0]]) + M.add(t.lostG('pay 40'), [[1, '@lost+440', xn, yf], [3, '@case', xn, yf, 160, 0]]);
    s += p(t.lateG(512, yr), O(3, '@late', '4@seconds', ['3@late']));
    s += con([2005, 1, '@request', 2, '@timed'], [2001, 3, '@request', 3, '@same']);
    s += t.seq([[0, 0, '0 rows', 0, ['2@table', '4@empty']], [4, '@payment', '1 row']], t.cnt) + t.row(0, t.R1, O(4, '@payment', 0, ['4@payment'])) + t.seq([[0, 0, '200'], [4, '@payment', '160']], t.acc);
    s += t.later('dm6', O(4, '@six', 0, ['4@six']));
    s += t.six(0, [[1, '@case', 'rows?'], [2, '@no', '0 rows, later 0']], O(1, '@case'), ['1@case', '2@no']) + t.six(1, [[3, '@case', 'rows?'], [4, '@empty', '0 rows'], [4, '@there', '0 rows, later 1', 'ok']], O(3, '@case'), ['3@case', '4@there']);
    return t.end(s, 4, [M.go, D, D2]);
  };

  S[7] = function () {
    var s = base(), M = t.movers('a7'), D = t.spin('dl7', [[2, '@phone', 0, 1, 900], [4, 0, 0, 1, 350]]), D2 = t.spin('dm7', [[2, '@payment', 0, 1, 1000], [4, '@then', 0, 1, 1000]]);
    s += t.srv(O(0, 0, '1@loses')) + t.srv(O(1, '@loses', '3@case', ['1@power']), 'bad') + t.srv(O(3, '@case', '3@stops')) + t.srv(O(3, '@stops', '4@goes', ['3@stops']), 'off') + t.srv(O(4, '@goes'));
    s += t.lanes(O(0, 0)) + t.prog(O(0, 0, '1@loses')) + t.prog(O(1, '@loses', '3@case'), 'off') + t.prog(O(3, '@case', '3@stops')) + t.prog(O(3, '@stops', '4@goes'), 'off') + t.prog(O(4, '@goes', 0, ['4@takes']), 'blue');
    s += t.state('no power', O(1, '@loses', '3@case', ['1@power']), 'bad') + t.state('stands still', O(3, '@stops', '4@goes', ['3@seconds']), 'bad') + t.state('goes on', O(4, '@goes', 0, ['4@goes']), 'ok') + p(k.known('pause', 808, 166, 32), O(3, '@stops', '4@goes'));
    s += t.dial('dl7', 128, 308, 30, O(0, 0)) + t.sw(0, O(0, 0), 'blue');
    s += scr([[1, '@request', 's'], [2, '@same', 'o', 0, ['2@same']], [3, '@case', null], [3, '@program', 's'], [4, '@gives', 'o'], [4, '@then', 'd', 0, ['5@nobody']]]);
    s += M.add(t.reqG(), [[1, '@request', 300, yr], [1, '@arrives', xs, yr, 700], [1, '@loses', xs, yr, 1, 0], [3, '@program', 300, yr], [3, '@program+200', xs, yr, 800], [4, '@takes', xs, yr, 1, 0]]) + M.add(t.lostG('pay 40'), [[1, '@loses', xs, yr], [3, '@case', xs, yr, 160, 0]]);
    s += M.add(t.ansG(), [[5, '@it', 608, ya], [5, '@know', 316, ya, 1000], [5, '@nobody', 316, yf, 350], [5, '@waits', 316, yf, 1, 0]]) + M.add(t.lostG('paid'), [[5, '@waits', 316, yf]]);
    s += con([2003, 1, '@request', 2, '@same'], [2005, 3, '@program', 4, '@gives']);
    s += t.seq([[0, 0, '0 rows', 0, ['2@never']], [4, '@takes', '1 row']], t.cnt) + t.row(0, t.R1, O(4, '@takes', 0, ['4@money'])) + t.seq([[0, 0, '200'], [4, '@takes', '160', 0, ['4@money']]], t.acc);
    s += t.later('dm7', O(2, '@payment', '3@case', ['2@never'])) + t.later('dm7b', O(4, '@then', 0, ['4@then']));
    s += old(2) + t.six(2, [[1, '@case', 'rows?'], [2, '@shows', '0 rows'], [2, '@never', '0 rows, later 0']], O(1, '@case'), ['1@case', '2@never']) + t.six(3, [[3, '@case', 'rows?'], [4, '@gives', '0 rows'], [4, '@takes', '0 rows, later 1', 'ok']], O(3, '@case'), ['3@case', '4@takes']);
    return t.end(s, 5, [M.go, D, D2, t.spin('dm7b', [[4, '@then', 0, 1, 1000]])]);
  };

  S[8] = function () {
    var s = base(), M = t.movers('a8'), D = t.spin('dl8', [[1, '@lost', 0, 1, 800], [2, '@answer', 0, 1, 600]]);
    s += t.srv(O(0, 0)) + t.prog(O(0, 0, '1@takes')) + t.prog(O(1, '@takes', '2@case', ['1@takes']), 'blue') + t.prog(O(2, '@case')) + t.lanes(O(0, 0)) + t.dial('dl8', 128, 308, 30, O(0, 0));
    s += t.sw(1, O(1, '@case', '2@case', ['1@lost']), 'blue') + t.sw(2, O(2, '@case', 0, ['2@late']), 'blue');
    s += scr([[1, '@case', 's'], [1, '@this', 'o'], [2, '@case', null], [2, '@six', 's'], [2, '@late', 'o', 0, []], [2, '@comes', 'd', 0, ['3@listen']]]);
    s += M.add(t.reqG(), [[1, '@case', 300, yr], [1, '@case+150', xs, yr, 800], [1, '@takes', xs, yr, 1, 0], [2, '@case', 300, yr], [2, '@case+120', xs, yr, 600], [2, '@answer', xs, yr, 1, 0]]);
    s += M.add(t.ansG(), [[1, '@answer', 608, ya], [1, '@answer+160', xn, ya, 320], [1, '@lost', xn, yf, 300], [1, '@lost+310', xn, yf, 1, 0], [2, '@answer', 608, ya], [2, '@answer+160', xn, ya, 400], [2, '@five', 316, ya, 800], [3, '@listen', 316, yf, 350], [3, '@listen+360', 316, yf, 1, 0]]) + M.add(t.lostG('paid'), [[1, '@lost+310', xn, yf], [2, '@case', xn, yf, 160, 0], [3, '@listen+360', 316, yf]]);
    s += p(t.lateG(512, ya), O(2, '@late', '2@five', ['2@late']));
    s += con([2008, 1, '@case', 1, '@this'], [2008, 2, '@six', 2, '@late']);
    s += t.seq([[0, 0, '0 rows'], [1, '@takes', '1 row'], [2, '@case', '0 rows'], [2, '@answer', '1 row', 0, ['4@table']]], t.cnt) + t.row(0, t.R1, O(1, '@takes', '2@case', ['1@money'])) + t.row(0, t.R1, O(2, '@answer', 0, ['4@payment'])) + t.seq([[0, 0, '200'], [1, '@takes', '160'], [2, '@case', '200'], [2, '@answer', '160']], t.acc);
    // the case of Frank
    s += t.sheet(1046, 388, 160, 172, O(1, '@frank', 0, ['1@frank'])) + W.who('cu10', 1126, 484, .82, O(1, '@frank'), { who: 'cu10' }, 0) + t.tx(1126, 522, 'Frank', O(1, '@frank'), { a: 'middle', s: 'font-size:22px;font-weight:650' }) + t.tx(1126, 548, '14:02, case 5', O(1, '@frank'), { a: 'middle', s: 'font-size:20px;fill:#4A5670' });
    s += old(4) + t.six(4, [[1, '@case', 'rows?'], [1, '@takes', '1 row'], [4, '@both', '1 row, later 1', 'ok']], O(1, '@case'), ['1@case', '4@payment']) + t.six(5, [[2, '@case', 'rows?'], [2, '@answer', '1 row'], [4, '@both', '1 row, later 1', 'ok']], O(2, '@case'), ['2@case', '4@payment']);
    return t.end(s, 4, [M.go, D]);
  };

  // the table of the six cases: the same places in step 9 and step 20
  t.T6 = { x: [80, 424, 620], w: [332, 184, 130], y: function (i) { return 148 + i * 54; }, h: 46 };
  t.tab6H = function (o, n) { return ['case', 'the phone sees', 'paid?'].slice(0, n || 3).map(function (q, i) { return t.tx(t.T6.x[i] + 12, 132, q, t.now0(o), { s: 'font-size:22px;font-weight:650;fill:#4A5670' }); }).join(''); };
  t.case6 = function (i, o) { var T = t.T6, y = T.y(i); return p(t.hl(T.x[0], y, T.w[0], T.h) + t.box(T.x[0], y, T.w[0], T.h, '', 9) + text(T.x[0] + 14, y + 31, i + 1, { s: 'font-size:23px;font-weight:700;fill:#1D3566' }) + text(T.x[0] + 42, y + 31, t.SIX[i][1], { s: 'font-size:22.5px;font-weight:600' }), o); };
  t.see6 = function (i, o) { var T = t.T6; return t.cell(T.x[1], T.y(i), T.w[1], T.h, 'timed out', o, 'q', t.S(22.5, 'q')); };
  t.paid6 = function (i, v, o) { var T = t.T6, K = { no: 'off', later: 'blue', yes: 'ok' }[v]; return t.cell(T.x[2], T.y(i), T.w[2], T.h, v, o, K, t.S(22.5, K === 'off' ? 'q' : K)); };
  t.PAID = ['no', 'later', 'no', 'later', 'yes', 'yes'];
  S[9] = function () {
    var s = t.tab6H(O(1, 0), 1) + t.tx(t.T6.x[1] + 12, 132, 'the phone sees', O(1, '@phone'), { s: 'font-size:22px;font-weight:650;fill:#4A5670' }) + t.tx(t.T6.x[2] + 12, 132, 'paid?', O(2, '@money'), { s: 'font-size:22px;font-weight:650;fill:#4A5670' }), M = t.movers('a9'), i;
    for (i = 0; i < 6; i++) {
      s += t.case6(i, O(1, L(1, '@now', i * 110))) + t.see6(i, O(1, L(1, '@same', i * 110), 0, ['1@nothing']));
      s += i % 2 && i < 4 ? t.seq([[2, '@phone', 'no'], [3, L(3, '@six') ? '@six' : 0, 'later', 0, ['3@gone']]], function (v, o) { return t.paid6(i, v, o); }) : t.paid6(i, t.PAID[i], O(2, i > 3 ? '@gone' : '@phone', 0, i > 3 ? ['2@two', '3@gone'] : []));
    }
    // the two counters
    var big = function (y, a, v, o, kind) { return p(t.hl(790, y, 410, 92) + t.box(790, y, 410, 92, kind, 12) + text(812, y + 54, a, { s: 'font-size:22px;font-weight:600;fill:' + C[kind][2] }) + text(1180, y + 62, v, { a: 'end', s: 'font-size:42px;font-weight:700;fill:' + C[kind][2] }), o); };
    s += big(148, 'when the phone gives up', '2 of 6', O(2, '@two', 0, ['2@two']), '') + big(256, 'six seconds later', '4 of 6', O(3, '@four', 0, ['3@four']), 'bad');
    s += t.cell(790, 364, 410, 50, 'no answer = no', O(4, '@no', 0, ['4@not']), 'bad') + t.cell(790, 426, 410, 46, '4 of 6: it was a yes', O(4, '@four', 0, ['4@yes']), 'blue');
    // a look into the table of case 2, and the late request that comes after it
    s += t.sheet(80, 490, 1120, 146, O(5, 0, 0, ['5@look'])) + t.tx(104, 524, 'case 2, a look into the table', O(5, 0), { s: 'font-size:21.5px;font-weight:650' }) + p(t.hl(560, 506, 330, 114) + t.box(560, 506, 330, 114, '', 10) + k.known('table', 586, 530, 32) + text(610, 538, 'payments', { s: 'font-size:22px;font-weight:650' }), O(5, '@look')) + p(t.lensG(860, 540, .95), O(5, '@table')) + t.seq([[5, '@look', '0 rows'], [5, '@come', '1 row']], function (v, o) { return t.tx(740, 538, v, o, { s: 'font-size:22px;font-weight:700' }); }) + t.tx(104, 566, 'not paid?', O(5, '@table', 0, ['5@settle']), { s: 'font-size:25px;font-weight:650' }) + t.tx(104, 604, 'the request is still on its way', O(5, '@late', '5@come+260'), { s: 'font-size:21px;fill:#4A5670' });
    s += M.add(t.reqG(), [[5, '@late', 1086, 592], [5, '@still', 960, 592, 700], [5, '@come', 820, 592, 250], [5, '@come+260', 820, 592, 1, 0]]) + t.tx(104, 604, 'now it is paid', O(5, '@come+480'), { s: 'font-size:23px;font-weight:700;fill:#1F5F40' }) + p(t.lateG(1172, 592), O(5, '@late', '5@still')) + p(t.box(576, 572, 298, 38, 'ok', 7) + text(592, 598, '8001    taxi 88    40    paid', { s: 'font-size:20.5px;font-weight:650;fill:#1F5F40' }), O(5, '@come+260')).replace(/    /g, '\u2003');
    return t.end(s, 5, [M.go]);
  };
})();
