/* Steps 17 to 23: two times with one tap, the key, key and money together, all six cases again, the words on the screen, the other bank, and the job. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C, Z = t.Z, yr = Z.yr, ya = Z.ya;
  var keyed = function (a, w, b) { return t.cardG(a || 'pay 40', 'blue', w || 112, b || '7f3a'); };
  S[17] = function () {
    var s = '', M = t.movers('a17'); k.dir = '';
    s += t.field(O(0, 0)) + t.phone(O(0, 0)) + t.pay(O(0, 0)) + t.net(O(0, 0, 0, ['2@program'])) + t.srv(O(0, 0, 0, ['6@server'])) + t.prog(O(0, 0)) + t.lanes(O(0, 0)) + t.tab(O(0, 0)) + t.toTab(O(0, 0)) + t.accB(O(0, 0));
    s += t.cell(100, 290, 120, 48, 'Pay', O(0, 0), 'blue') + p(t.fingerG(200, 326, 1.2), O(1, '@tap', 2)) + t.cell(300, 300, 268, 42, '1 tap, 2 requests', O(1, '@two', 0, ['1@times']), 'bad', t.S(21.5, 'bad'));
    s += M.add(t.reqG(), [[1, '@request', 300, yr], [1, '@request+200', 434, yr, 350], [1, '@arrives', xs(), yr, 500], [1, '@two', xs(), yr, 1, 0]]) + M.add(t.reqG(), [[1, '@request+560', 434, 244], [1, '@arrives+240', xs(), 218, 600], [1, '@times', xs(), 218, 1, 0]]);
    s += t.seq([[0, 0, '0 rows'], [1, '@two', '1 row'], [1, '@times', '2 rows']], t.cnt) + t.seq([[0, 0, '200'], [1, '@two', '160'], [1, '@times', '120']], t.acc) + t.row(0, t.R1, O(1, '@two')) + t.row(1, t.R2, O(1, '@times', 0, ['1@times']), 'bad');
    s += t.ter(80, 388, 560, 2, 'test on a laptop, the log of the server', [['16:52:48 paid 40, payment 8001', O(1, '@two')], ['16:52:48 paid 40, payment 8002', O(1, '@times')]], O(1, '@arrives'), 29);
    [['a program in the middle', 'tries again', 2, '@program', 3, '@tries'], ['a library in the app', 'tries again', 3, '@libraries', 3, '@same'], ['a queue, a list of work', 'gives it out again', 4, '@queue', 4, '@gives']].forEach(function (q, i) { var y = 388 + i * 42; s += t.cell(660, y, 300, 36, q[0], O(q[2], q[3], 0, [q[2] + q[3]]), '', t.S(21)) + t.cell(970, y, 230, 36, q[1], O(q[4], q[5], 0, [q[4] + q[5]]), 'blue', t.S(21, 'blue')); });
    // one connection, and a new one: each is a pipe
    var pipe = function (x, n, o) { return p('<rect class="hl" x="' + (x - 6) + '" y="514" width="562" height="74" rx="37"/><g class="own"><rect x="' + x + '" y="520" width="550" height="62" rx="31" fill="#EEF3FC" stroke="#8FA3C4" stroke-width="2"/></g>' + text(x + 28, 558, n, { s: 'font-size:21.5px;font-weight:650' }), o); };
    s += pipe(80, 'one connection', O(5, '@tcp', 0, ['5@inside'])) + pipe(650, 'a new connection', O(5, '@new', 0, ['5@new']));
    s += M.add(t.reqG('pay 40', null, 80), [[5, '@tcp', 316, 551]]) + M.add(t.reqG('pay 40', null, 80), [[5, '@tcp', 406, 551], [5, '@removes+200', 406, 551, 200, 0]]) + t.cell(450, 530, 172, 42, 'copy: removed', O(5, '@copy', 0, ['5@removes']), 'ok', t.S(20.5, 'ok')) + M.add(t.reqG('pay 40', null, 80), [[5, '@opens', 900, 551], [5, '@opens+160', 950, 551, 400]]) + t.cell(1006, 530, 174, 42, 'it goes in', O(5, '@one#2', 0, ['5@one#2']), 'bad', t.S(20.5, 'bad'));
    s += t.cell(80, 596, 1120, 42, 'the server must see it: this is the same payment', O(6, '@server', 0, ['6@same']), 'blue') + t.state('the same?', O(6, '@see', 0, ['6@same']), 'blue');
    return t.end(s, 6, [M.go]);
  };
  function xs() { return Z.xs; }

  S[18] = function () {
    var s = '', M = t.movers('a18'), px = 80, cx = 190; k.dir = '';
    var bill = function (o) { return t.cell(94, 168, 192, 78, '', o, '') + p(text(cx, 200, 'taxi 88, 40 dollars', { a: 'middle', s: 'font-size:20px;font-weight:650' }) + text(cx, 231, 'bill ride-512', { a: 'middle', s: 'font-size:22px;font-weight:650' }), o); }, dr = function (o, d) { return p('<g class="own"><rect x="98" y="370" width="184" height="56" rx="10" fill="' + (d ? '#4A5878' : '#E6EAF1') + '" stroke="#8A94A6" stroke-width="1.800"/><path d="M174,376 h32" stroke="#8A94A6" stroke-width="3" stroke-linecap="round"/></g>', o); };
    s += t.ph(px, 104, 220, 340, O(0, 0), 'Fernpay') + bill(O(2, '@bill', 0, ['2@bill'])) + t.cell(106, 292, 168, 44, 'Pay', O(2, '@first', '3@sends'), 'blue') + t.cell(106, 292, 168, 44, 'sent', O(3, '@sends', '4@also'), 'off', t.S(23, 'q')) + dr(O(3, 0, 0, ['3@saves'])) + t.tx20(cx, 356, 'saved in the phone', O(3, '@saves'), 0, 'middle');
    s += p(t.fingerG(262, 318, 1), O(3, '@sends', 4));
    // the app is closed, and opened again
    s += t.ph(px, 104, 220, 340, O(4, '@somebody', '4@app'), '', 1) + p(text(cx, 250, 'the app', { a: 'middle', s: 'font-size:23px;font-weight:650;fill:#DCE7FA' }) + text(cx, 282, 'is closed', { a: 'middle', s: 'font-size:23px;font-weight:650;fill:#DCE7FA' }), O(4, '@somebody', '4@app')) + dr(O(4, '@somebody', '4@app'), 1);
    s += t.cell(106, 292, 168, 44, 'open again', O(4, '@app'), 'blue', t.S(23, 'blue'));
    s += M.add(t.keyG('7f3a'), [[1, '@key', 560, 204], [1, '@short', 560, 204], [2, '@screen', cx, 269, 800], [3, '@saves', cx, 405, 500]]);
    s += t.cell(660, 180, 330, 50, 'a short random text', O(1, '@short', '2@screen', ['1@random']), 'blue');
    // when
    [['1', 'the bill', '@bill'], ['2', 'the key', '@screen'], ['3', 'the first tap', '@tap']].forEach(function (q, i) { var x = 340 + i * 292; s += t.cell(x, 104, 276, 48, q[1], O(2, q[2], 0, ['2' + q[2]]), i === 1 ? 'blue' : ''); });
    // the request with its key, and the new try
    s += part(t.hl(1000, 176, 200, 128) + '<rect class="sheet" x="1000" y="176" width="200" height="128" rx="14"/>' + k.known('rack', 1030, 204, 34) + text(1058, 212, 'server', { s: 'font-size:23px;font-weight:650' }), KP(O(3, '@sends', 0, ['5@server']))) + t.arrow('M316,240 H984', 988, 240, 'r', O(3, '@sends'), '#8FA9D6');
    s += M.add(keyed('pay 40 to taxi 88', 190, 'key 7f3a'), [[3, '@sends', 420, 240], [3, '@with', 650, 240, 700], [4, '@new', 650, 240, 1, 0], [4, '@same+180', 420, 240], [4, '@key', 866, 240, 800]]) + M.add(t.lostG('pay 40 to taxi 88', 190, 'key 7f3a'), [[4, '@new', 650, 240], [4, '@same', 650, 240, 160, 0]]);
    s += t.cell(1016, 226, 168, 32, '7f3a', O(4, '@key+850'), 'blue', t.S(21, 'blue')) + t.cell(1016, 264, 168, 32, 'b61c', O(5, '@two', 6, ['5@two']), 'bad', t.S(21, 'bad'));
    s += t.ter(340, 324, 540, 6, 'test on a laptop, the app, shortened', [['$ python app.py ride-512 "taxi 88" 40', O(3, 0)], ['new key, saved', O(3, '@saves', 0, ['3@saves'])], ['no answer.', O(4, '@try')], ['(the app is closed)', O(4, '@somebody')], ['$ python app.py ride-512 "taxi 88" 40', O(4, '@the#2')], ['the key was saved before', O(4, '@app', 0, ['4@app'])]], O(3, 0), 26);
    // the wrong way
    s += t.sheet(900, 324, 300, 207, O(5, 0, 0, ['5@tap'])) + t.tx(920, 358, 'a new key for each tap', O(5, 0), { s: 'font-size:22px;font-weight:650' }) + t.key(974, 402, '7f3a', O(5, '@key'), 'bad', 116) + t.key(1112, 402, 'b61c', O(5, '@tap'), 'bad', 116) + t.cell(920, 444, 260, 66, '2 payments', O(5, '@two#2', 0, ['5@payments']), 'bad', { nf: 1, s: 'font-size:27px;font-weight:700;fill:#8E4636' });
    s += t.cell(80, 556, 480, 74, 'one bill, one key', O(6, 0, 0, ['6@one']), 'ok', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#1F5F40' }) + t.two(580, 556, 620, 74, 'idempotency key', 'again, and nothing changes', O(6, '@idempotency', 0, ['6@idempotency']), 'blue', [28, 21]);
    return t.end(s, 6, [M.go]);
  };

  S[19] = function () {
    var s = '', M = t.movers('a19'), X = [104, 204, 330, 460, 600], R = [['8001', '7f3a', 'taxi 88', '40', 'paid']], rw = function (o, o2) { return p(t.hl(92, 206, 656, 46) + t.box(92, 206, 656, 46, 'ok', 8) + ['8001', null, 'taxi 88', '40', 'paid'].map(function (q, i) { return q ? text(X[i], 237, q, { s: 'font-size:23px;font-weight:650;fill:#1F5F40' }) : ''; }).join(''), o) + t.key(X[1] + 44, 229, '7f3a', o2 || t.now0(o)); };
    s += p('<rect class="sheet" x="80" y="104" width="680" height="160" rx="14"/>' + k.known('table', 108, 134, 36) + text(136, 143, 'payments', { s: 'font-size:24px;font-weight:650' }) + ['id', null, 'to', 'dollars', 'state'].map(function (q, i) { return q ? text(X[i], 188, q, { s: 'font-size:21.5px;fill:#4A5670' }) : ''; }).join(''), O(0, 0, 0, ['1@table']));
    s += t.cell(194, 162, 110, 36, 'key', O(1, '@column', 0, ['1@column', '2@column']), 'blue') + t.cell(340, 114, 400, 40, 'the rule: each key only one time', O(2, '@each', 0, ['2@time']), 'blue', t.S(22.5, 'blue'));
    s += rw(O(3, '@is-40', 0, ['3@row', '4@sends']));
    s += t.sheet(790, 104, 410, 74, O(0, 0)) + t.tx(814, 149, 'account of Frank', O(0, 0), { s: 'font-size:23px;fill:#4A5670' }) + t.seq([[0, 0, '200'], [3, '@money', '160', 0, ['3@money']]], function (v, o) { return t.tx(1176, 153, v, t.now0(o), { a: 'end', s: 'font-size:36px;font-weight:700' }); });
    // the two ways
    s += t.sheet(790, 190, 410, 74, O(3, '@new', 0, ['3@new', '4@there'])) + t.tx(814, 220, 'the key is new:', O(3, '@new'), { s: 'font-size:22px;font-weight:600' }) + t.tx(1180, 220, 'row and money', O(3, '@takes'), { a: 'end', s: 'font-size:22px;font-weight:700;fill:#1F5F40' }) + t.tx(814, 251, 'it is there:', O(4, '@there'), { s: 'font-size:22px;font-weight:600' }) + t.tx(1180, 251, 'the old answer', O(4, '@old'), { a: 'end', s: 'font-size:22px;font-weight:700;fill:#1F5F40' });
    s += M.add(keyed('pay 40', 120), [[3, 0, 1120, 294], [3, '@saves', 700, 294, 700], [3, '@is', 700, 294, 1, 0], [4, 0, 1120, 294], [4, '@there', 700, 294, 700], [4, '@sends', 700, 294, 1, 0]]) + M.add(t.cardG('paid, payment 8001', 'ok', 230, null, 40), [[3, '@money+220', 800, 294], [3, '@money+380', 1060, 294, 500], [4, 0, 1060, 294, 160, 0], [4, '@sends', 800, 294], [4, '@sends+180', 1060, 294, 700]]);
    var I = ['INSERT INTO payments (key, account, paid_to, amount, state)', 'VALUES (\'7f3a\', \'frank\', \'taxi 88\', 40, \'paid\')', 'ON CONFLICT (key) DO NOTHING;']; k.LINES[I[0]] = t.sql(I[0]);
    var A = 59 * 38, up = function (x) { return [t.sql(x[0]).replace('&gt;=', '&gt;\u200c='), O(3, x[1], 0, x[2])]; };
    s += t.ter(80, 324, 790, 8, 'test on a laptop, the database, shortened', [['<tspan fill="#9FE0B4">BEGIN</tspan>;', O(3, 0, 0, ['5@transaction'])], [I[0], O(3, 0), 0, null, 'ty19', 40, 38], [t.sql(I[1]), O(3, A + 60)], [t.sql(I[2]), O(3, A + 120, 0, ['4@nothing'])],
      ['<tspan fill="#9AA3B2">-- only if the INSERT made a row</tspan>', O(3, '@new', 0, ['3@new', '4@nothing'])], up(['UPDATE accounts SET balance = balance - 40', '@takes', ['3@money']]), up(['WHERE name = \'frank\' AND balance &gt;= 40;', '@takes', ['3@money']]), ['<tspan fill="#9FE0B4">COMMIT</tspan>;', O(3, '@money+150', 0, ['5@transaction'])]], O(2, '@rule'), 25);
    s += p('<path class="own" d="M884,388 h16 v180 h-16" fill="none" stroke="#3F7BD8" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>', O(5, '@one')) + t.cell(920, 384, 280, 56, 'one transaction', O(5, '@transaction', 0, ['5@transaction']), 'blue') + t.cell(920, 454, 280, 50, 'both are saved', O(5, '@both', 0, ['5@both']), 'ok') + t.cell(920, 518, 280, 50, 'or none of them', O(5, '@none', 0, ['5@none']), 'ok');
    s += t.cell(80, 600, 550, 38, 'without it: the key is lost, and he pays again', O(6, '@lose', 0, ['6@again']), 'bad', t.S(22, 'bad')) + t.cell(650, 600, 550, 38, 'test, a crash: 0 rows. The new try: 1 row', O(6, '@next', 0, []), 'ok', t.S(22, 'ok'));
    return k.typed(t.end(s, 6, [M.go]), 6);
  };

  S[20] = function () {
    var s = t.tab6H(O(0, 0)), M = t.movers('a20'), i, NO = [1, 2, 1, 2, 2, 2], T = t.T6; k.dir = '';
    for (i = 0; i < 6; i++) { s += t.case6(i, O(0, 0, 0, i === 1 ? ['3@two'] : [])) + t.see6(i, O(0, 0)) + t.paid6(i, t.PAID[i], O(0, 0));
      s += t.cell(770, T.y(i), 200, T.h, NO[i] + (NO[i] > 1 ? ' payments' : ' payment'), O(2, L(2, '@four', i * 90), 0, NO[i] > 1 ? ['2@two'] : []), NO[i] > 1 ? 'bad' : '', t.S(22.5, NO[i] > 1 ? 'bad' : '')) + t.cell(990, T.y(i), 210, T.h, '1 payment', O(2, L(2, '@each', i * 90), 0, ['2@one']), 'ok', t.S(22.5, 'ok')); }
    s += t.tx(776, 132, 'new try, no key', O(1, '@again', 0, ['2@no']), { s: 'font-size:22px;font-weight:650;fill:#4A5670' }) + t.tx(992, 132, 'new try, with key', O(1, '@again', 0, ['2@with']), { s: 'font-size:22px;font-weight:650;fill:#4A5670' });
    // case two, from near
    s += t.sheet(80, 476, 430, 110, O(3, 0, 0, ['3@two'])) + t.num(110, 531, 2, O(3, '@two')) + M.add(t.cardG('new try, 7f3a', 'blue', 158), [[3, '@new', 216, 504], [3, '@quicker', 244, 504, 500]]) + t.cell(340, 486, 154, 38, 'pays', O(3, '@pays', 0, ['3@pays']), 'ok', t.S(21.5, 'ok')) + M.add(t.cardG('first one, 7f3a', 'blue', 168), [[4, '@late', 222, 556], [4, '@arrives', 246, 556, 500]]) + t.cell(340, 538, 154, 38, 'takes nothing', O(4, '@nothing', 0, ['4@nothing']), 'ok', t.S(20.5, 'ok'));
    // at the same moment
    s += t.sheet(526, 476, 336, 110, O(5, 0, 0, ['5@same'])) + [['7f3a', 'at work', '@database'], ['7f3a', 'waits', '@waits']].map(function (q, i) { var y = 505 + i * 52; return t.key(594, y, q[0], O(5, '@both', 0), 'blue', 108) + t.cell(662, y - 19, 186, 38, q[1], O(5, i ? '@wait' : '@lets', '5@get'), i ? 'off' : 'blue', t.S(21.5, i ? 'q' : 'blue')) + t.cell(662, y - 19, 186, 38, 'paid, 8001', O(5, '@get', 0, ['5@answer']), 'ok', t.S(21.5, 'ok')); }).join('');
    // the same key with another amount
    s += t.sheet(878, 476, 322, 110, O(6, 0, 0, ['6@key'])) + p('<g transform="translate(1039 504)">' + t.cardG('7f3a, 45 dollars', 'blue', 290, null, 38) + '</g>', O(6, '@forty')) + t.cell(894, 538, 290, 38, 'refused: it belongs to 40', O(6, '@refuses', 0, ['6@refuses']), 'ok', t.S(21, 'ok'));
    s += t.cell(80, 602, 1120, 36, '1,000 payments, 177 new tries with their keys: paid two times: 0', O(7, '@thousand', 0, ['7@none']), 'ok', t.S(22.5, 'ok'));
    return t.end(s, 7, [M.go]);
  };

  // a gate with a bar: closed (level) or open (upright)
  t.gateG = function (x, y, open) { var c = open ? '#3F8F5F' : '#B4553F'; return '<g class="own"><rect x="' + (x - 7) + '" y="' + (y - 6) + '" width="14" height="46" rx="3" fill="#5A6884"/>' + (open ? '<rect x="' + (x - 5) + '" y="' + (y - 62) + '" width="10" height="66" rx="4" fill="' + c + '"/><path d="M' + (x - 5) + ',' + (y - 44) + ' h10 M' + (x - 5) + ',' + (y - 26) + ' h10" stroke="#fff" stroke-width="5"/>' : '<rect x="' + (x - 4) + '" y="' + (y - 4) + '" width="76" height="10" rx="4" fill="' + c + '"/><path d="M' + (x + 18) + ',' + (y - 4) + ' v10 M' + (x + 40) + ',' + (y - 4) + ' v10" stroke="#fff" stroke-width="6"/>') + '<circle cx="' + x + '" cy="' + y + '" r="5" fill="#fff" stroke="#33405E" stroke-width="2"/></g>'; };
  S[21] = function () {
    var s = '', M = t.movers('a21'), i, x0 = 344, u = 56, Y = 176; k.dir = '';
    var scr = function (a, o, kind) { return t.cell(96, 166, 208, a.length * 29 + 24, '', o, kind) + p(a.map(function (q, i) { return text(200, 198 + i * 29, q, { a: 'middle', s: 'font-size:22px;font-weight:650;fill:' + C[kind][2] }); }).join(''), o); };
    s += t.ph(80, 104, 240, 532, O(0, 0), 'Fernpay') + scr(['No network'], O(1, 0, '1@now', ['1@words']), 'bad') + scr(['We check', 'your payment.', 'Please do not', 'pay again.'], O(1, '@now', '4@know', ['1@check']), 'blue') + scr(['We do not', 'know it yet.', 'We send you', 'a message.'], O(4, '@know', 0, ['4@know']), 'blue');
    s += t.cell(104, 336, 192, 52, 'Pay', O(0, 0, '2@goes', ['2@button']), 'blue') + p(t.crossG(296, 336, 14), O(2, 0, '2@goes'));
    s += t.cell(104, 336, 192, 52, 'later: ask again', O(2, '@ask', '4@message'), 'off', t.S(21.5, 'q')) + t.cell(104, 336, 192, 52, 'Ask again', O(4, '@message', 0, ['5@asks']), 'blue') + t.two(104, 400, 192, 66, 'Cancel,', 'I pay cash', O(4, '@message', 0, ['5@cancels']), '', [22, 21]);
    s += t.key(200, 530, '7f3a', O(5, '@key', 0, ['5@key', '5@it']), 'blue', 130) + t.tx20(200, 582, 'the same key', O(5, '@with'), 0, 'middle') + p('<path class="own" d="M298,362 C306,362 306,372 306,384 V504 C306,524 294,530 272,530" fill="none" stroke="#4F7FCB" stroke-width="3.400" stroke-linecap="round"/>', O(5, '@asks')) + p('<path class="own" d="M200,470 V506" stroke="#4F7FCB" stroke-width="3.400" stroke-linecap="round"/>', O(5, '@cancels'));
    // four tries on one line of time
    s += t.line('M' + x0 + ',' + (Y + 44) + ' H' + (x0 + 15 * u), O(3, 0), '#8794AE', 2.4) + p([0, 5, 10, 15].map(function (v) { return text(x0 + v * u, Y + 70, v + ' s', { a: v === 15 ? 'end' : v ? 'middle' : 'start', s: 'font-size:20px;fill:#4A5670' }); }).join(''), O(3, 0));
    s += t.tx(x0, 130, 'the app tries four times', O(3, 0), { s: 'font-size:23px;font-weight:650' });
    [[0, '@tries'], [3, '@two'], [7, '@seconds'], [13, '@each']].forEach(function (q, i) { s += t.cell(x0 + q[0] * u + 2, Y - 16, 2 * u - 4, 46, 'try ' + (i + 1), O(3, q[1]), 'blue', t.S(21.5, 'blue')); });
    s += t.cell(344, 290, 856, 54, '“No network” sounds like: not paid', O(1, '@words', '6@frank', ['1@words']), 'bad') + t.cell(344, 362, 856, 54, '“We check your payment” is true', O(1, '@check', '6@frank', ['1@check']), 'ok') + t.cell(344, 434, 856, 54, 'no button to pay: nobody starts a second payment', O(2, '@goes', '6@frank', ['2@goes']), 'ok');
    [[2, 1, '@one'], [5, 2, '@two#2'], [9, 4, '@four#2']].forEach(function (q) { s += t.cell(x0 + q[0] * u + 2, Y - 16, q[1] * u - 4, 46, q[1] + ' s', O(3, q[2], 0, ['3' + q[2]]), 'off', { nf: 1, s: 'font-size:21px;font-weight:650;fill:#4A5670' }); });
    s += t.cell(800, 100, 400, 46, '4 x 2 + 1 + 2 + 4 = 15 s', O(4, '@fifteen', 0, ['4@seconds']), 'blue');
    // he wants to pay cash: two answers
    var lane = function (y, ans, kind, b, w) {
      var o = function (q, n) { return O(b, q, 0, n || []); }, r = ''; r += t.sheet(344, y, 856, 176, o(w[0], [b + w[0]])) + t.cell(364, y + 22, 190, 54, '', o(w[1]), '') + t.tx(459, y + 56, 'cancel 7f3a', o(w[1]), { a: 'middle', s: 'font-size:22.5px;font-weight:650' }) + t.arrow('M562,' + (y + 49) + ' H584', 588, y + 49, 'r', o(w[1]));
      r += p(t.box(596, y + 14, 222, 148, '', 10) + k.known('rack', 622, y + 38, 30) + text(644, y + 45, 'server', { s: 'font-size:21.5px;font-weight:650' }), o(w[1])) + t.cell(608, y + 66, 198, 42, '7f3a: ' + ans, o(w[2]), kind, t.S(21, kind));
      return r + t.arrow('M826,' + (y + 87) + ' H846', 850, y + 87, 'r', o(w[2])) + t.cell(858, y + 64, 128, 46, ans, o(w[2], [b + w[2]]), kind, t.S(22, kind)); };
    s += lane(266, 'cancelled', 'blue', 6, ['@frank', '@cancels', '@cancelled']) + lane(454, 'paid', 'ok', 7, ['@if', '@if', '@paid']);
    s += p(t.gateG(1018, 352), O(6, '@cash', '6@cancelled')) + p(t.gateG(1018, 352, 1), O(6, '@cancelled')) + t.cell(1100, 328, 86, 50, 'cash', O(6, '@cash', 0, ['6@cash']), '') + t.cell(1000, 396, 186, 36, 'now he can pay', O(6, '@cancelled+500'), 'ok', t.S(20.5, 'ok'));
    s += M.add(t.cardG('late request', 'blue', 138), [[6, '@cancelled+500', 430, 408], [6, '@cancelled+700', 520, 408, 400]]) + t.cell(608, 384, 198, 36, 'it takes nothing', O(6, '@cancelled+1000'), 'ok', t.S(20.5, 'ok'));
    s += p(t.gateG(1006, 540), O(7, 0)) + t.cell(1096, 518, 90, 44, 'cash', O(7, 0), '', t.S(22)) + t.cell(1000, 584, 186, 36, 'he keeps it', O(7, '@keeps', 0, ['7@keeps']), 'ok', t.S(20.5, 'ok'));
    return t.end(s, 7, [M.go]);
  };

  // a bank from the front; a card of a bank
  t.houseG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')" stroke="#4C628C" stroke-width="1.700" stroke-linejoin="round"><path d="M-30,-12 L0,-30 L30,-12 Z" fill="#DCE7FA"/><rect x="-28" y="-12" width="56" height="6" fill="#fff"/>' + [-22, -8, 6, 19].map(function (q) { return '<rect x="' + (q - 1) + '" y="-6" width="6" height="22" fill="#fff"/>'; }).join('') + '<rect x="-31" y="16" width="62" height="7" fill="#DCE7FA"/></g>'; };
  // the rows of the two lists: server left, bank right
  var side = function (x, w, h, name, sub, ic, o) { return p(t.hl(x, 104, w, h) + '<rect class="sheet" x="' + x + '" y="104" width="' + w + '" height="' + h + '" rx="14"/>' + ic + text(x + 60, 140, name, { s: 'font-size:23px;font-weight:650' }) + text(x + w - 18, 140, sub, { a: 'end', s: 'font-size:20.5px;fill:#4A5670' }), o); };
  var KD = { open: 'blue', paid: 'ok', cancelled: 'q' };
  var lrow = function (i, id, key, o) { var y = 176 + i * 48; return p(t.hl(96, y, 358, 42) + t.box(96, y, 358, 42, '', 8) + text(108, y + 29, id, { s: 'font-size:22px;font-weight:650' }), o) + p('<g transform="translate(232 ' + (y + 21) + ')">' + t.keyG(key) + '</g>', t.now0(o)); };
  var lst = function (i, v, o) { return t.cell(316, 180 + i * 48, 132, 34, v, o, KD[v], t.S(21, KD[v])); };
  var brow = function (i, key, v, o) { var y = 176 + i * 48; return p(t.hl(846, y, 338, 42) + t.box(846, y, 338, 42, '', 8), o) + p('<g transform="translate(912 ' + (y + 21) + ')">' + t.keyG(key) + '</g>', t.now0(o)) + t.cell(1032, y + 4, 144, 34, v, t.now0(o), KD[v], t.S(21, KD[v])); };
  var SIC = k.known('rack', 110, 132, 36), BIC = t.houseG(862, 136, .58), LN = function (y) { return y; };
  var tun = function (o) { return p(t.hillG(500, 366, 302, 236), o); };
  S[22] = function () {
    var s = '', M = t.movers('a22'), y = 197; k.dir = '';
    s += side(80, 390, 262, 'server of Fernpay', '', SIC, O(0, 0, 0, ['2@server'])) + t.cell(104, 190, 342, 60, 'account of Frank', O(1, '@frank', '2@server', ['1@frank']), '') + t.cell(104, 268, 342, 60, 'his money is here', O(1, '@fernpay', '2@server'), 'ok');
    s += side(830, 370, 262, 'another bank', 'its own list', BIC, O(1, '@another', 0, ['1@bank', '2@bank'])) + p(t.bankG(890, 200), O(1, '@card', '2@network')).replace('class="part ', 'class="part plain ') + t.tx(1015, 352, 'another person, with a card', O(1, '@card', '2@network'), { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    s += tun(O(2, '@network', 0, ['2@tunnel'])) + t.arrow('M490,384 H808', 812, 384, 'r', O(2, '@tunnel'), '#8FA9D6');
    s += lrow(0, '8001', '7f3a', O(3, '@saves', '5@crashes', ['3@payment'])) + lst(0, 'open', O(3, '@open', '5@crashes', ['3@open', '4@stays']));
    s += t.tx20(104, 246, 'another person, with a card', O(3, '@payment', '5@crashes'));
    s += M.add(keyed('pay 40'), [[3, '@asks', 440, 320], [3, '@bank', 540, 330, 400], [3, '@same', 540, 330, 200, 0], [3, '@key', 860, 300], [3, '@key+300', 930, 300, 300], [4, 0, 930, 300, 160, 0]]) + brow(0, '7f3a', 'paid', O(4, 0)) + M.add(t.ansG(), [[4, '@no', 860, 290], [4, '@answer', 650, 304, 300], [4, '@answer+320', 650, 304, 1, 0]]) + M.add(t.lostG('paid'), [[4, '@answer+320', 650, 304]]);
    s += t.ter(80, 404, 720, 2, 'test on a laptop, the log of the server', [['16:53:13 open, payment 8001, key 7f3a: now the bank', O(3, '@asks', 0, ['3@asks'])], ['16:53:14 no answer of the bank: payment 8001 stays open', O(4, '@answer', 0, ['4@stays'])]], O(3, '@first'), 30);
    [['the bank says paid', 'paid', '@paid', 'ok'], ['it says refused', 'refused', '@refused', ''], ['no answer', 'open', '@no', 'blue']].forEach(function (q, i) { var v = 404 + i * 42; s += t.cell(820, v, 220, 36, q[0], O(4, q[2], 0, ['4' + q[2]]), '', t.S(20.5)) + t.cell(1060, v, 140, 36, q[1], O(4, q[2]), q[3], t.S(20.5, q[3])); });
    // a crash of the server: the row is still there
    s += p('<rect class="own" x="80" y="104" width="390" height="262" rx="14" fill="#D5DAE4" stroke="#8A94A6" stroke-width="2"/>' + SIC + text(275, 246, 'a crash', { a: 'middle', s: 'font-size:28px;font-weight:650;fill:#8E4636' }), O(5, '@crashes', '5@open')) + lrow(0, '8001', '7f3a', O(5, '@open', 0, ['5@row'])) + lst(0, 'open', O(5, '@open', 0, ['5@still', '6@payment']));
    s += t.cell(80, 540, 720, 44, 'after the crash, the open row is still here', O(5, '@still', 0, ['5@table']), 'ok') + t.cell(820, 540, 380, 44, 'so nobody forgets it', O(6, '@nobody', 0, ['6@forgets']), 'ok') + t.cell(80, 600, 1120, 38, 'who looks for the open payments?', O(6, '@somebody', 0, ['6@look']), 'blue');
    return t.end(s, 6, [M.go]);
  };

  S[23] = function () {
    var s = '', M = t.movers('a23'), D = t.spin('dl23', [[1, '@each', 0, 1, 1100], [2, '@minute', 0, 1, 1000]]), Y = function (i) { return 197 + i * 48; }, sm = function (a, kind, w) { return t.cardG(a, kind || 'blue', w || 150, null, 32); }; k.dir = '';
    s += p('<rect class="own" x="484" y="104" width="332" height="276" rx="18" fill="#E6EAF1"/>' + text(650, 140, 'network', { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#4A5670' }), O(0, 0)) + side(80, 390, 276, 'server', 'payments', SIC, O(0, 0)) + side(830, 370, 276, 'the other bank', 'its list', BIC, O(0, 0));
    [['8001', '7f3a'], ['8002', '8c21'], ['8003', '91d0'], ['8004', 'a4f7']].forEach(function (q, i) { s += lrow(i, q[0], q[1], O(0, 0, 0, ['2@open'])); });
    s += t.seq([[0, 0, 'open'], [3, '@old', 'paid', 0, ['3@paid']]], function (v, o) { return lst(0, v, o); }) + t.seq([[0, 0, 'open'], [3, '@pays+700', 'paid']], function (v, o) { return lst(1, v, o); }) + t.seq([[0, 0, 'open'], [5, 0, 'cancelled', 0, ['6@cancel']]], function (v, o) { return lst(2, v, o); }) + t.seq([[0, 0, 'open'], [7, '@changes', 'paid', 0, ['7@mark']]], function (v, o) { return lst(3, v, o); });
    s += brow(0, '7f3a', 'paid', O(0, 0, 0, ['3@knows'])) + brow(1, '8c21', 'paid', O(3, '@pays', 0, ['3@now'])) + brow(2, '91d0', 'cancelled', O(4, '@key', 0, ['6@entry'])) + brow(3, 'a4f7', 'paid', O(2, '@key+500', 0, ['7@paid']));
    // the job
    s += t.sheet(80, 396, 390, 118, O(1, 0, 0, ['1@job'])) + t.dial('dl23', 134, 460, 34, O(1, '@minute')) + t.tx(192, 430, 'a job: a program', O(1, 0), { s: 'font-size:22.5px;font-weight:650' }) + t.tx(192, 460, 'starts by itself', O(1, '@itself'), { s: 'font-size:21px;fill:#4A5670' }) + t.tx(192, 494, 'open over 1 minute?', O(2, '@minute', 0, ['2@over']), { s: 'font-size:22px;font-weight:650;fill:#1D3566' });
    s += M.add(sm('pay, 7f3a'), [[2, '@sends', 566, Y(0)], [2, '@sends+180', 736, Y(0), 700], [3, '@knows', 736, Y(0), 1, 0]]) + M.add(sm('paid', 'ok', 96), [[3, '@gives', 760, Y(0)], [3, '@gives+160', 540, Y(0), 500], [4, 0, 540, Y(0), 160, 0]]);
    s += M.add(sm('pay, 8c21'), [[2, '@each', 566, Y(1)], [2, '@each+180', 736, Y(1), 700], [3, '@pays', 736, Y(1), 1, 0]]) + M.add(sm('paid', 'ok', 96), [[3, '@pays+150', 760, Y(1)], [3, '@pays+300', 540, Y(1), 400], [4, 0, 540, Y(1), 160, 0]]);
    // the third one gets lost; the fourth one arrives, and its answer gets lost
    s += M.add(sm('pay, 91d0'), [[2, '@one', 566, Y(2)], [2, '@one+180', 640, Y(2), 420], [2, '@with', 640, Y(2), 1, 0]]) + M.add(t.lostG('pay, 91d0', 150), [[2, '@with', 640, Y(2)], [4, '@job', 640, Y(2), 160, 0]]);
    s += M.add(sm('pay, a4f7'), [[2, '@again', 566, Y(3)], [2, '@again+180', 736, Y(3), 700], [2, '@key+500', 736, Y(3), 1, 0]]) + M.add(sm('paid', 'ok', 96), [[2, '@key+700', 764, Y(3)], [3, 0, 560, Y(3), 420], [3, '@knows', 560, Y(3), 1, 0]]) + M.add(t.lostG('paid', 96), [[3, '@knows', 560, Y(3)], [7, 0, 560, Y(3), 160, 0]]);
    s += M.add(sm('cancel, 91d0', null, 168), [[4, '@cancels', 568, Y(2)], [4, '@cancels+180', 728, Y(2), 700], [5, 0, 728, Y(2), 160, 0]]) + M.add(sm('the late first one', null, 190), [[5, '@first', 600, Y(2)], [6, '@refuses', 714, Y(2), 500], [6, '@late', 714, Y(2), 1, 0]]) + p(t.lateG(516 - 24 + 232, Y(2)), O(5, '@still', '6@refuses')) + t.cell(620, Y(2) - 18, 180, 36, 'refused', O(6, '@late', 0, ['6@late']), 'ok', t.S(21, 'ok'));
    s += M.add(sm('cancel, a4f7', null, 168), [[7, '@if', 572, Y(3)], [7, '@bank', 728, Y(3), 400], [7, '@already', 728, Y(3), 1, 0]]) + M.add(sm('paid already', 'ok', 150), [[7, '@says', 730, Y(3)], [7, '@paid#2', 580, Y(3), 500]]);
    // what the job does, answer by answer
    [['the bank knows the key', 'the old answer', 3, '@knows', '@old'], ['it does not know it', 'it pays now', 3, '@does', '@pays'], ['10 minutes, no answer', 'cancel the key', 4, '@ten', '@cancels']].forEach(function (q, i) { var y = 396 + i * 42; s += t.cell(490, y, 340, 34, q[0], O(q[2], q[3], 0, [q[2] + q[3]]), '', t.S(21.5)) + t.cell(842, y, 358, 34, q[1], O(q[2], q[4], 0, [q[2] + q[4]]), 'blue', t.S(21.5, 'blue')); });
    s += t.ter(80, 530, 640, 2, 'test on a laptop, the log of the bank', [['16:53:20 cancel, key 91d0: cancelled', O(4, '@key', 0, ['6@cancel'])], ['16:53:24 pay, key 91d0: cancelled already', O(6, '@refuses', 0, ['6@refuses'])]], O(4, '@job'), 26);
    s += t.cell(740, 530, 460, 44, 'only ask: the first one can still come', O(5, '@believe', 0, ['5@no']), 'bad', t.S(21, 'bad')) + t.cell(740, 592, 460, 44, 'cancel: the late one is refused', O(6, '@refuses', 0, ['6@late']), 'ok', t.S(21.5, 'ok'));
    return t.end(s, 7, [M.go, D]);
  };
})();
