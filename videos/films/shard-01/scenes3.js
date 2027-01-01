/* Steps 14 to 20: the twelve cards by hash, one question for four servers, paid two times, the ten questions, by shop, what is hard, one very large shop. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, X = t.X, p = t.p, MX = t.MX;
  var INS = 'INSERT INTO payments (id, shop_id, invoice, amount)', V13 = 'VALUES (6013, 42, 1007, 50);', V14 = 'VALUES (6014, 42, 1007, 50);';
  [INS, V13, V14].forEach(function (q) { k.LINES[q] = t.sql(q); });
  // the twelve cards of today in the boxes, and the way to another pile
  var nw = function (m) { var o = {}; t.NEW.forEach(function (n) { o[n] = m[n]; }); return o; };
  var boxes = function (o, off4) { return t.desk(o) + [1, 2, 3, 4].map(function (i) { return t.tray(i, o, ''); }).join(''); };
  t.moon2 = function (x, y, z, o) { return t.moon(x, y, z, o); };

  S[14] = function () {
    var s = boxes(O(0, 0)), i, D = t.pal('hash', 'c14', { 0: [nw(t.pile('date'))], 1: [nw(t.pile('hash')), L(1, '@four', -350), 190, 560, [6001, 6010, 6011, 6012, 6002, 6005, 6004, 6006, 6007, 6003, 6008, 6009]] }), c = t.BY.hash.map(function (l) { return l.length; }), g1, g2;
    s += t.tray(4, O(0, 0, '1@four'), 'bad') + t.cntr(4, 12, O(0, 0, '1@four'), 'bad') + D.s + [['@four', 1200], ['@two', 300], ['@three', 300], ['@three', 800]].map(function (q, i) { return t.cntr(i + 1, c[i], O(1, L(1, q[0], q[1]))); }).join('');
    s += t.cell(80, 104, 550, 52, 'the twelve cards, by hash', O(1, '@twelve', 2, ['1@twelve']), 'blue');
    g1 = t.gr(80, 104, 550, 320, '10,000 payments, by hash', 3200, O(2, '@ten', 4, ['2@ten'])); g2 = t.gr(650, 104, 550, 320, 'load test: of 100 new', 40, O(3, '@load', 4, ['3@load']));
    s += t.cell(650, 104, 550, 52, '4, 2, 3, 3: not quite equal', O(2, '@not', 3, ['2@equal']), '') + g1.s + g2.s; for (i = 1; i < 5; i++) s += g1.bar(i, [2532, 2452, 2479, 2537][i - 1], ['2,532', '2,452', '2,479', '2,537'][i - 1], O(2, L(2, '@gets', (i - 1) * 130), 4)) + g2.bar(i, [24.9, 25.2, 24.9, 25.0][i - 1], ['24.9', '25.2', '24.9', '25.0'][i - 1], O(3, L(3, '@each', (i - 1) * 130), 4));
    s += t.cell(984, 114, 200, 38, 'no queue: 18 wait', O(3, '@no', 4, ['3@queue']), 'ok', t.S(21, 'ok'));
    // the number itself
    var sh = function (x, title, ns, kind, b, w) { return t.sheet(x, 104, 550, 300, O(b, w)) + t.tx(x + 24, 142, title, O(b, w), t.S(23)) + ns.map(function (n, i) { var y = 160 + i * 46, o = O(b, L(b, w, 300 + i * 220)), l = n % 4; return t.cell(x + 24, y, 140, 38, n, o, '', t.S(22)) + t.cell(x + 180, y, 150, 38, 'left: ' + l, O(b, L(b, b === 4 ? w : '@same', 300 + i * (b === 4 ? 220 : 110))), 'blue', t.S(22, 'blue')) + t.cell(x + 346, y, 180, 38, 'server ' + (l + 1), O(b, L(b, b === 4 ? w : '@go', b === 4 ? 420 + i * 220 : i * 90)), kind, t.S(22, kind)); }).join(''); };
    s += sh(80, 'the payment number, with no hash', [6001, 6002, 6003, 6004], '', 4, '@divide') + t.cell(104, 352, 502, 38, 'equal, if all numbers are used', O(4, '@works', 0, ['4@all']), 'ok', t.S(22, 'ok')) + sh(650, 'numbers in steps of four', [6004, 6008, 6012, 6016], 'bad', 5, '@numbers') + t.cell(674, 352, 502, 38, 'all go to server 1', O(5, '@server', 0, ['5@one']), 'bad', t.S(22, 'bad')) + t.cell(650, 414, 550, 38, 'with the hash: servers 3, 4, 1, 2', O(5, L(5, '@one', 380)), 'ok', t.S(22, 'ok'));      // hashes of 6004, 6008, 6012, 6016: 25454, 22175, 19532, 22841
    return t.end(s, 5, [D.go]);
  };

  S[15] = function () {
    var s = '', F = t.flights('s15'), i, H = 130, PX = 640, PY = 326, SB = 234, LQ = {}, a = {}, b = {}, to = { 2004: 1, 2003: 2, 2002: 3, 2001: 4 };
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 3 ? ['4@three'] : []));
    t.OLD.forEach(function (n, i) { if (t.HOW.hash(n) !== to[n]) throw new Error('old card ' + n); LQ[n] = t.chipG(n, 84, 'old'); a[n] = [X(1) + 78 + (i % 2) * 104, 168 + (i > 1 ? 36 : 0)]; b[n] = [X(to[n]) + 62, 178]; });
    var D = t.deck('q15', LQ, { 0: [a], 1: [b, L(1, '@now'), 200, 620, [2004, 2003, 2002, 2001]], 5: [a, L(5, '@date'), 60, 520], 6: [b, L(6, '@hash'), 60, 520] }); s += D.s;
    // why each one goes to another server: its hash, until the console comes
    t.OLD.forEach(function (n) { var i = to[n], x = X(i), h = t.CARD[n][1], o = O(1, L(1, '@now', (i - 1) * 200 + 300), 4); s += t.sheet(x, 456, 265, 174, o) + t.tx(x + 20, 494, 'payment ' + n, o, B) + t.tx(x + 20, 532, 'hash: ' + h.toLocaleString('en-US'), o, t.S(23)) + t.cell(x + 20, 552, 106, 54, 'left: ' + h % 4, o, 'blue', t.S(22, 'blue')) + t.cell(x + 139, 552, 106, 54, 'server ' + i, o, '', t.S(22)); });
    s += t.cell(80, 262, 550, 48, 'the payments of 3 March: all on server 1', O(1, '@payments', '1@now', ['1@march']), '') + t.cell(650, 262, 550, 48, 'each one on another server', O(1, '@another', 2, ['1@another']), 'bad');
    s += t.prog(365, PY, 550, 108, 'the program', O(2, '@program', 0, ['2@program'])) + t.cell(389, PY + 52, 502, 44, 'all payments of 3 March?', O(2, '@program', 0, ['2@ask']), 'blue');
    s += t.two(80, PY, 265, 108, 'hash of 2001: 53,499', 'no March in it', O(2, '@nothing', 0, ['2@march']), 'bad', [21.5, 24]);
    [1, 2, 3, 4].forEach(function (i) { s += t.way(i, PX, PY - 2, SB, O(2, L(2, '@all', (i - 1) * 60), '5@date'), '#4F7FCB') + t.way(i, PX, PY - 2, SB, O(6, '@hash'), '#4F7FCB'); F.add(3, L(3, '@asks', 0), t.qd('blue'), t.wayD(i, PX, PY - 2, SB), 560); if (i !== 3) F.add(3, L(3, '@adds', 0), t.qd(''), t.wayB(i, PX, PY - 2, SB), 560); });
    F.add(3, L(3, '@last', -100), t.qd('bad'), t.wayB(3, PX, PY - 2, SB), 600);
    s += t.two(935, PY, 265, 108, 'adds up the answers', 'waits for the last one', O(3, '@waits', 0, ['3@waits']), 'blue', [22, 22]);
    s += t.cell(X(3) + 116, 162, 136, 32, 'late', O(4, '@late', 0, ['4@late']), 'bad', t.S(21, 'bad')) + t.lbl(MX(3), 222, '+ 200 ms, on purpose', O(4, '@hundred'), 'bad');
    s += t.way(1, PX, PY - 2, SB, O(5, '@date', '6@hash'), '#3F8F5F') + t.cell(650, 262, 400, 44, 'by date: only server 1', O(5, '@date', '6@hash', []), 'ok');
    // the real lines
    k.dir = ''; var q = function (x, h, o) { return W.cmd(x, 584, 380, h, o); };
    s += t.ter(80, 452, 1120, 2, 'test on a laptop: server 3 waits 200 ms, shortened', [['$ java Ask 20 10 200', O(4, 0)]], O(4, 0), 30) + W.cmd(92, 548, 340, 'all shops, 3 March', O(4, '@test')) + W.cmd(440, 548, 340, t.green('by_date  1 server   0.7 ms'), O(5, '@answer', 0, ['5@one'])) + W.cmd(800, 548, 388, t.red('by_hash  4 servers  211.0 ms'), O(6, '@answer', 0, ['6@hundred']));
    s += t.cell(430, 586, 350, 46, 'does not need server 3', O(5, '@not', 0, ['5@not']), 'ok') + t.cell(800, 586, 400, 46, 'the slowest server decides', O(6, '@slowest', 0, ['6@slowest']), 'bad');
    return t.end(s, 6, [D.go], F);
  };

  // the card machine, its invoice, and two taps
  var taps = function (F, b, w) { [0, 1].forEach(function (i) { F.add(b, L(b, w, i * 700), t.fingerG(0, 0, 1.75), 'M492,372 L450,328', 400); }); };
  S[16] = function () {
    var s = '', F = t.flights('s16'), i, c4 = 250, c1 = 410;
    for (i = 1; i < 5; i++) s += t.srv(i, 104, O(0, 0, 0, i === 4 ? ['4@four'] : i === 1 ? ['4@one#2'] : [])) + t.tx20(X(i) + 20, 187, 'its own rows', O(0, 0, i === 4 ? '4@four' : i === 1 ? '4@one#2' : 0));
    s += t.cell(80, 240, 440, 50, 'a split by hash breaks a rule', O(1, '@breaks', 2, ['1@rule']), 'bad');
    s += p(t.hl(80, 240, 290, 118) + t.flG(80, 240, 290, 118, '') + text(102, 276, 'invoice 1007', { s: 'font-size:25px;font-weight:650' }) + text(102, 308, 'shop 42', t.S(22)) + text(102, 338, '50 dollars', t.S(22)), O(2, '@invoice', 0, ['2@invoice'])) + t.cm(450, 306, 1.35, '', O(2, '@shop')) + t.cm(450, 306, 1.35, 'ok', O(3, L(3, '@taps', 640), 0, ['3@taps']));
    s += t.cell(80, 376, 440, 44, 'can be paid only one time', O(2, '@only', 0, ['2@only']), 'blue') + t.cell(80, 428, 440, 44, 'the database checks this', O(2, '@checks', 0, ['2@database']), '');
    taps(F, 3, '@taps'); s += t.chip(162, 502, 'payment 6013', 156, O(3, L(3, '@payments')), 'blue') + t.chip(332, 502, 'payment 6014', 156, O(3, L(3, '@payments', 300)), 'blue');
    F.add(4, L(4, '@one', 100), t.chipG('6013', 66, 'blue'), 'M240,536 H500 Q513,536 513,520 V236 Q513,224 530,224 H980 Q995,224 995,200', 820); F.add(4, L(4, '@other', 200), t.chipG('6014', 66, 'blue'), 'M420,502 H500 Q513,502 513,488 V236 Q513,224 500,224 H155 Q140,224 140,200', 820);
    s += t.chip(X(4) + 60, 180, '6013', 76, O(4, L(4, '@one', 860)), 'blue') + t.chip(X(1) + 60, 180, '6014', 76, O(4, L(4, '@other', 960)), 'blue') + t.lbl(X(4) + 110, 187, 'by its hash', O(4, '@four'), 0, 'start') + t.lbl(X(1) + 110, 187, 'by its hash', O(4, '@one#2'), 0, 'start');
    var con = function (y, n, v, id, b, at, r) { var T = L(b, at, 60); return t.ter(540, y, 660, 3, n, [[INS, O(b, at), 0, null, id + 'a', T, 28], [v, O(b, T + 51 * 28 + 80), 0, null, id + 'b', T + 51 * 28 + 120, 28], ['INSERT 0 1', O(5, r, 0, ['5@saved'])]], O(b, at), 27); };
    s += con(c4, 'server 4, a test', V13, 'ty16', 4, '@four', '@saved') + con(c1, 'server 1, a test', V14, 'tz16', 5, '@each', '@saved');
    s += t.cell(930, c4 + 102, 256, 34, 'no 1007 in my rows', O(5, '@finds', 0, ['5@own']), 'warn', t.S(21, 'warn')) + t.cell(930, c1 + 102, 256, 34, 'no 1007 in my rows', O(5, L(5, '@finds', 200), 0, ['5@own']), 'warn', t.S(21, 'warn'));
    s += p(t.bankG(540, 566 - 4, '').replace('height="132"', 'height="70"').replace('v7 ', 'v7 ').replace(/M560,666 h96/, 'M640,596 h60'), O(6, '@customer')) + t.cell(806, 562, 180, 32, '- 50 dollars', O(6, '@pays'), '', t.S(21)) + t.cell(806, 600, 180, 32, '- 50 dollars', O(6, '@two', 0, ['6@two']), 'bad', t.S(21, 'bad')) + t.cell(1034, 562, 166, 70, 'no error', O(6, '@no', 0, ['6@error']), 'bad');
    return k.typed(t.end(s, 6, [], F), 6);
  };

  // ---- the ten questions. q = [text before, the word shop, text after]
  t.TEN = [['save a payment of a ', 'shop', ''], ['the payments of a ', 'shop', ' on one day'], ['the sum of a ', 'shop', ' in March'], ['one payment of a ', 'shop', ''], ['give money back for a ', 'shop', ''], ['is this invoice of a ', 'shop', ' paid?'], ['the 20 largest payments of a ', 'shop', ''], ['the full year of a ', 'shop', ''], ['all money that a ', 'shop', ' gave back'], ['all payments of one day, for the bank', '', '']];
  S[17] = function () {
    var s = '', i, r = function (i) { return 158 + i * 47; }, at = [[4, '@saves'], [5, '@ten', 0], [2, '@how'], [5, '@ten', 130], [4, '@gives'], [3, '@was'], [3, '@which'], [5, '@ten', 260], [5, '@ten', 390], [5, '@ten', 520]], T = function (q, c) { return q[0] + (q[1] ? '<tspan style="font-weight:' + (c ? 700 : 500) + (c ? ';fill:#2E5FB4' : '') + '">' + q[1] + '</tspan>' : '') + q[2]; };
    s += W.who('Alice', 1045, 228, 1.35, O(0, 0, 0, ['2@alice']));
    s += t.cell(80, 104, 760, 56, 'the date', O(1, '@date', 2, ['1@wrong']), 'bad') + t.cell(80, 178, 760, 56, 'the payment number', O(1, '@payment', 2, ['1@wrong#2']), 'bad') + t.cell(80, 252, 760, 56, 'what is right?', O(1, '@what', 2, ['1@right']), 'blue');
    s += part('<rect class="sheet" x="80" y="100" width="780" height="536" rx="10"/><path class="own" d="M132,100 V636" stroke="#E3B7AB" stroke-width="2"/>' + t.TEN.map(function (_, i) { return '<path class="own" d="M92,' + (r(i) + 35) + ' H848" stroke="#DCE4F0" stroke-width="1.600"/>'; }).join('') + text(150, 138, 'What does the app ask?', B), KP(O(2, '@writes', 0, [])));
    t.TEN.forEach(function (q, i) { var a = at[i], w = a[2] === undefined ? a[1] : L(a[0], a[1], a[2]); s += part('<rect class="hl" x="140" y="' + (r(i) + 1) + '" width="706" height="33" rx="7"/>' + text(112, r(i) + 26, i + 1, { a: 'middle', s: 'font-size:22px;font-weight:600;fill:#4A5670' }) + text(150, r(i) + 26, T(q, 0), { s: 'font-size:23px;font-weight:500' }), KP(O(a[0], w, i === 9 ? 0 : '5@shop', a[0] < 5 ? [a[0] + a[1]] : i === 9 ? ['6@last'] : []))); if (i < 9) s += p(text(112, r(i) + 26, i + 1, { a: 'middle', s: 'font-size:22px;font-weight:600;fill:#4A5670' }) + text(150, r(i) + 26, T(q, 1), { s: 'font-size:23px;font-weight:500' }), O(5, '@shop')); });
    s += t.two(890, 320, 310, 96, '9 of 10', 'name one shop', O(5, '@nine', 0, ['5@nine']), 'blue', [32, 23]) + t.two(890, 434, 310, 96, '1 of 10', 'names no shop', O(6, '@only', 0, ['6@last']), '', [32, 23]) + t.sheet(890, 548, 310, 70, O(6, '@one#2')) + t.moon(930, 583, 1.1, O(6, '@one#2')) + t.tx(966, 591, 'one time each night', O(6, '@one#2'), t.S(23));
    return { s: s, dy: 0 };
  };

  S[18] = function () {
    var s = boxes(O(0, 0)), i, F = t.flights('s18'), D = t.pal('shop', 'c18', { 0: [nw(t.pile('hash'))], 3: [nw(t.pile('shop')), L(3, '@twelve'), 130, 560, [6002, 6003, 6006, 6007, 6009, 6001, 6005, 6011, 6004, 6008, 6010, 6012]] }), c = t.BY.shop.map(function (l) { return l.length; }), h = t.BY.hash.map(function (l) { return l.length; });
    s += D.s + h.map(function (n, i) { return t.cntr(i + 1, n, O(0, 0, '3@twelve')); }).join('') + ['@three', '@two', '@three#2', '@four#2'].map(function (w, i) { return t.cntr(i + 1, c[i], O(3, w, 0, [])); }).join('');
    s += t.fnc(80, 104, 590, [[t.FN.num2, O(0, 0), 'del'], [t.FN.shop2, O(1, '@line', 0, []), 'add']], O(0, 0, 0, ['1@program']), 32) + t.cell(690, 104, 510, 48, 'the shard key: the shop', O(1, '@shop', 2, ['1@key']), 'blue');
    // the hash of shop 42
    s += t.cell(690, 104, 200, 58, 'shop 42', O(2, '@shop', 0, ['2@shop']), 'blue', { nf: 1, s: 'font-size:26px;font-weight:700' }) + p(t.hl(906, 104, 294, 58) + t.box(906, 104, 294, 58, '', 9) + '<text x="1053" y="145" text-anchor="middle" style="font-size:33px;font-weight:700;fill:#B9C6DC">41,4<tspan style="font-size:33px;font-weight:700;fill:#2E5FB4">24</tspan></text>', O(2, '@hash', 0, ['2@twenty'])) + t.cell(690, 176, 200, 46, '24 = 6 x 4', O(2, '@divided'), '', t.S(23)) + t.cell(906, 176, 120, 46, 'left: 0', O(2, '@zero', 0, ['2@zero']), 'blue', t.S(23, 'blue')) + t.cell(1042, 176, 158, 46, 'server 1', O(2, '@server', 0, ['2@server']), 'ok');
    // one question, one server
    s += t.cell(80, 256, 550, 50, 'all 9 questions about shop 42', O(4, '@nine', 5, ['4@questions']), 'blue') + t.cell(80, 320, 550, 50, 'only server 1', O(4, '@one', 5, ['4@one']), 'ok') + p('<path class="own" d="M212,376 V444" stroke="#3F8F5F" stroke-width="3.400" stroke-dasharray="8 7"/><path class="own" d="M204,436 L212,446 L220,436" fill="none" stroke="#3F8F5F" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>', O(4, '@one', 5));
    s += p('<rect class="own" x="' + (X(1) + 2) + '" y="480" width="261" height="92" rx="9" fill="none" stroke="#3F8F5F" stroke-width="3.400"/>', O(4, '@one', 5));
    // the two taps again
    s += t.ter(80, 244, 690, 6, 'server 1, a test, shortened', [[t.sql(INS), O(5, '@taps')], [t.sql(V13), O(5, '@taps')], [t.green('INSERT 0 1'), O(5, '@one')], [t.sql(INS), O(5, '@server')], [t.sql(V14), O(5, '@server')], [t.red('ERROR:  duplicate key value violates unique constraint'), O(5, '@refuses', 0, [])]], O(5, 0), 25);
    s += t.cm(820, 300, 1.15, '', O(5, 0)) + t.cm(820, 300, 1.15, 'ok', O(5, L(5, '@two', 560))) + t.cell(880, 256, 320, 44, 'shop 42, invoice 1007', O(5, '@customer'), '', t.S(22)) + t.cell(880, 310, 320, 44, 'the later one: refused', O(5, '@later', 0, ['5@later']), 'ok', t.S(22, 'ok')) + t.cell(880, 364, 320, 44, 'paid one time: - 50 dollars', O(5, L(5, '@later', 500)), 'ok', t.S(22, 'ok'));
    [0, 1].forEach(function (i) { F.add(5, L(5, '@two', i * 660), t.fingerG(0, 0, 1.5), 'M850,362 L820,319', 400); });
    return t.end(s, 5, [D.go], F);
  };

  S[19] = function () {
    var s = '', F = t.flights('s19'), i, H = 150, SB = 254, PX = 640, PY = 336, g = function (x, c) { var d = ''; for (var i = 0; i < 20; i++) d += '<rect x="' + (x + (i % 10) * 22) + '" y="' + (158 + Math.floor(i / 10) * 28) + '" width="18" height="22" rx="3" fill="' + c + '"/>'; return '<g class="own">' + d + '</g>'; };
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, i === 3 ? '4@stops' : 0, i === 3 ? ['3@three'] : i === 1 ? ['3@one'] : [])); s += t.srv(3, H, O(4, '@stops', '5@twenty', ['4@stops']), 'bad') + t.srv(3, H, O(5, '@twenty'));
    s += t.prog(365, PY, 550, 104, 'the program', O(0, 0)) + t.cell(389, PY + 50, 502, 42, 'the bank: all payments of one day', O(1, 0, '2@each', ['1@question']), 'blue', t.S(23, 'blue'));
    for (i = 1; i < 5; i++) { s += t.way(i, PX, PY - 2, SB, O(1, L(1, '@all', (i - 1) * 60), '2@each'), '#4F7FCB') + t.cell(X(i) + 20, 162, 225, 44, 'its sum', O(1, L(1, '@four', (i - 1) * 100), '2@each'), 'old', t.S(22, 'old')); F.add(1, L(1, '@four', 200 + i * 60), t.qd(''), t.wayB(i, PX, PY - 2, SB), 560); }
    s += t.sheet(80, PY, 265, 104, O(1, '@night', '2@each', ['1@night'])) + t.moon(114, PY + 52, 1.1, O(1, '@night', '2@each')) + t.tx(146, PY + 46, 'at night,', O(1, '@night', '2@each'), t.S(22)) + t.tx(146, PY + 76, 'one time', O(1, '@time', '2@each'), t.S(22)) + t.cell(935, PY, 265, 104, 'this is fine', O(1, '@fine', '2@each', ['1@fine']), 'ok');
    s += t.cell(80, 468, 1120, 50, 'hard: rows from two servers', O(2, '@hard', '5@largest', ['2@two']), 'bad') + t.cell(80, 468, 1120, 50, 'hard: rows from four servers', O(5, '@largest', 0, ['5@largest']), 'bad');
    s += [1, 3].map(function (i) { return t.ring(X(i), 104, t.SW, H, O(2, '@two', 3), '#3F7BD8') + t.cell(X(i) + 20, 166, 225, 50, 'a row', O(2, '@two', 3), 'blue'); }).join('');
    // money from shop 12 to shop 42
    s += t.cell(389, PY + 50, 502, 42, 'shop 12 sends $100 to shop 42', O(3, 0, 5, ['3@money']), 'blue', t.S(23, 'blue')) + t.two(X(3) + 20, 160, 225, 76, 'shop 12', '- $100', O(3, '@three', 5), '', [21, 25]) + t.two(X(1) + 20, 160, 225, 76, 'shop 42', '+ $100', O(3, '@one', '4@half'), '', [21, 25]) + t.way(3, PX, PY - 2, SB, O(3, '@three', 5), '#4F7FCB') + t.way(1, PX, PY - 2, SB, O(3, '@one', 5), '#4F7FCB');
    s += t.cell(X(3) + 16, 156, 233, 84, 'stopped', O(4, '@stops', 5, ['4@stops']), 'bad') + t.two(X(1) + 20, 160, 225, 76, 'shop 42: + $100', 'saved', O(4, '@half', 5), 'ok', [21, 25]) + t.cell(80, 534, 550, 48, 'only half is done', O(4, '@half', 5, ['4@half']), 'bad') + t.cell(650, 534, 550, 48, 'both agree first: two-phase commit', O(4, '@agree', 5, ['4@agree']), 'blue');
    // the twenty largest of all shops
    s += t.cell(389, PY + 50, 502, 42, 'the 20 largest payments of all shops?', O(5, 0, 0, ['5@largest']), 'blue', t.S(23, 'blue'));
    for (i = 1; i < 5; i++) { var at = L(5, '@twenty#2', (i - 1) * 90); s += p(g(X(i) + 24, '#8FB0EA'), O(5, at)) + t.lbl(MX(i), 236, 'its own 20', O(5, at), 'blue') + t.way(i, PX, PY - 2, SB, O(5, '@gives'), '#4F7FCB'); F.add(6, i * 50, t.chipG('20', 44, 'blue'), t.wayB(i, PX, PY - 2, SB), 560); }
    var BEST = { 0: [0, 2, 5, 9, 12, 17], 1: [1, 8, 14], 2: [0, 3, 6, 7, 11, 15, 18], 3: [2, 4, 10, 16] }, dd = function (x, n, c, o) { var d = '', best = n < 80; for (var i = 0; i < 80; i++) if (!best || BEST[Math.floor(i / 20)].indexOf(i % 20) > -1) d += '<rect x="' + (x + (i % 20) * 18) + '" y="' + (546 + Math.floor(i / 20) * 21) + '" width="14" height="17" rx="3" fill="' + c + '"/>'; return p('<g class="own">' + d + '</g>', o); };
    s += dd(84, 80, '#C3CCDA', O(6, 150)) + dd(84, 20, '#3F8F5F', O(6, L(6, '@chooses', 300))) + t.tx(470, 594, '4 x 20 = 80', O(6, 300), t.S(27)) + p('<path class="own" d="M640,586 H744" stroke="#3F8F5F" stroke-width="3.600" stroke-linecap="round"/><path class="own" d="M735,577 L745,586 L735,595" fill="none" stroke="#3F8F5F" stroke-width="3.600" stroke-linecap="round" stroke-linejoin="round"/>', O(6, '@chooses')) + t.cell(766, 556, 434, 60, 'the program keeps the best 20', O(6, '@best', 0, ['6@twenty']), 'ok');
    return t.end(s, 6, [], F);
  };

  S[20] = function () {
    var s = '', i, H = 150, V = ['30.5', '19.8', '23.3', '26.4'], N = [239, 255, 254, 252];
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 1 ? ['1@server'] : i === 2 ? ['2@server'] : [])) + t.load(i, V[i - 1], O(i > 1 ? 2 : 1, i === 1 ? '@thirty' : '@twenty'), '', 148) + (i > 1 ? t.tx20(X(i) + 20, 184, 'of 100 new: ?', O(1, '@new', '2@twenty')) : '');
    k.dir = ''; s += t.ter(80, 276, 550, 6, 'test on a laptop, by shop, shortened', [['$ java Load by_shop today 15000 10', O(1, 0)], [' server      of 100 new', O(1, '@looks')], [' 1                 30.5', O(1, '@thirty', 0, ['1@thirty'])], [' 2                 19.8', O(2, '@twenty', 0, ['2@twenty'])], [' 3                 23.3', O(2, '@twenty')], [' 4                 26.4', O(2, '@twenty')]], O(1, 0), 26);
    s += t.cell(650, 276, 550, 50, 'why?', O(2, '@why', 3, ['2@why']), 'blue');
    // the shops of server 1: first all equal, then at their true size
    s += t.sheet(650, 276, 550, 358, O(3, 0)) + t.tx(674, 314, 'server 1: 239 shops', O(3, 0), B);
    var gr = function (x, y, n, cols, w, g, c) { var d = ''; for (var i = 0; i < n; i++) d += '<rect x="' + (x + (i % cols) * (w + g)).toFixed(1) + '" y="' + (y + Math.floor(i / cols) * (w + g)).toFixed(1) + '" width="' + w + '" height="' + w + '" rx="2.500" fill="' + c + '"/>'; return '<g class="own">' + d + '</g>'; };
    s += p(gr(676, 340, 239, 23, 17.5, 4.3, '#8FB0EA'), O(3, '@shops', '4@largest'));
    // area: shop 42 has 13.4 of the 30.5 parts, the other 238 shops have 17.1
    s += p(t.hl(676, 336, 200, 252) + '<rect class="own" x="676" y="336" width="200" height="252" rx="8" fill="#4F7FCB"/>' + text(776, 448, 'shop 42', { a: 'middle', s: 'font-size:27px;font-weight:700;fill:#fff' }) + text(776, 486, '13.4 of 100', { a: 'middle', s: 'font-size:23px;font-weight:600;fill:#fff' }), O(4, '@largest', 0, ['4@thirteen'])) + p(gr(892, 336, 238, 16, 13, 3.9, '#8FB0EA'), O(4, '@largest')) + t.lbl(1027, 612, '238 other shops: 17.1', O(4, '@alone'));
    s += t.cell(674, 592, 502, 32, 'about 250 shops on each server', O(3, '@fifty', 4, ['3@fifty']), '', t.S(21));
    var line = function (y, name, v, c, o, mx) { return t.tx(104, y, name, o, t.S(21)) + v.map(function (n, i) { return t.hbar(240 + i * 94, y - 22, 86, 32, n / mx, String(n), o, c); }).join(''); };
    s += t.sheet(80, 510, 550, 124, O(5, 0)) + line(550, 'shops', N, '#BFD0EE', O(5, '@number', 0, ['5@equal']), 300) + line(606, 'payments', [30.5, 19.8, 23.3, 26.4], t.WORK, O(5, '@work', 0, ['5@work']), 36);
    return t.end(s, 5, []);
  };
})();
