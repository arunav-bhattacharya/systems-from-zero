/* Steps 22 to 28: the bank is called two times, the call after COMMIT, the map, when the normal level is enough, dos and don'ts, the old nights, the next night. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM;
  // the counter of the bank
  var cnt = function (x, y, w, a, v, o, kind, now) { return t.cell(x, y, w, 46, a + v, Object.assign(o, { now: now || [] }), kind || '', SZ(23, kind || '')); };
  var bank = function (x, y, w, h, o, now) { return t.sheet(x, y, w, h, Object.assign({}, o, { now: now || [] })) + t.bankF(x + 62, y + 54, .72, o) + t.tx(x + 118, y + 62, 'the bank', o, B); };
  S[22] = function () {
    var s = '', F = t.flights('s22'), c1 = L(4, '@calls'), c2 = L(5, '@calls'), way = 'M604,357 H872';
    s += t.st(O(0, 0), ['1@main'], ['3@savings']) + t.bal('main', 50, O(0, 0, '5@commit')) + t.bal('savings', 50, O(0, 0, '3@savings')) + t.bal('savings', 30, O(3, '@savings')) + t.bal('main', 30, O(5, '@commit')) + t.sumR('100', O(0, 0, '3@savings')) + t.sumR('80', O(3, '@savings', '5@commit')) + t.sumR('60', O(5, '@commit'));
    s += t.pen('main', 30, O(4, L(4, '@calls', 700), '4@refuses')) + t.pen('main', 30, O(5, L(5, '@calls', 700), '5@commit'));
    s += t.ed(80, 236, 520, 'a payment with the card, shortened', [['BEGIN (Serializable)', O(1, 0)], ['  add up main and savings', O(2, '@adds', 0, ['2@adds'])], ['  bank.pay(20)', O(2, '@calls', 0, ['2@calls', '4@calls', '5@calls', '7@call'])], ['  main - 20', O(2, '@before')], ['COMMIT', O(2, '@commit', 0, ['2@commit', '5@commit'])]], O(1, 0, 0, ['2@program']), 30, 5);
    s += t.cell(620, 236, 240, 46, 'a shop: 20 dollars', O(1, '@shop', 0, ['1@twenty']), '', SZ(22));
    s += bank(880, 236, 320, 212, O(1, '@shop'), ['2@bank', '6@counts']) + cnt(904, 326, 272, 'calls: ', 0, O(1, '@shop', '4@calls+700')) + cnt(904, 384, 272, 'sent: ', '0 dollars', O(1, '@shop', '4@calls+700')) + cnt(904, 326, 272, 'calls: ', 1, O(4, c1 + 700, '5@calls+700')) + cnt(904, 384, 272, 'sent: ', '20 dollars', O(4, c1 + 700, '5@calls+700')) + cnt(904, 326, 272, 'calls: ', 2, O(5, c2 + 700), 'bad', ['6@two']) + cnt(904, 384, 272, 'sent: ', '40 dollars', O(5, c2 + 700), 'bad', ['6@forty']);
    s += t.arrow('M604,357 H866', 874, 357, 'r', O(2, '@bank'), '#8794AE'); [[4, c1], [5, c2]].forEach(function (q) { F.add(q[0], q[1], t.coinG(20), way, 660); });
    // her phone pays at the same moment
    s += p(t.phG(650, 416, .95, ''), O(3, '@phone')) + t.cell(674, 394, 196, 44, '20 from savings', O(3, '@twenty', 0, ['3@phone']), 'warn', SZ(20.5, 'warn'));
    // who pays, and the rule
    s += t.sheet(80, 470, 360, 162, O(1, 0, 4)) + p(t.shopG(156, 556, 1.25), O(1, 0, 4)) + t.tx(238, 542, 'Ivy pays', O(1, '@pays', 4), SZ(23)) + t.tx(238, 576, '20 dollars', O(1, '@twenty', 4), SZ(25));
    s += t.sheet(460, 470, 360, 162, O(2, 0, 4)) + t.tx(484, 510, 'the rule: 50 or more', O(2, 0, 4), SZ(23)) + t.cell(484, 534, 312, 70, '100 - 20 = 80: yes', O(2, '@rule', 4, ['2@rule']), 'ok', SZ(25, 'ok'));
    s += t.sheet(840, 470, 360, 162, O(3, 0, 4)) + p(t.phG(896, 552, 1.9, ''), O(3, 0, 4)) + t.tx(954, 542, 'her phone pays,', O(3, '@pays', 4), SZ(23)) + t.tx(954, 576, 'at the same moment', O(3, '@pays', 4), SZ(22));
    // the tries
    s += t.cell(80, 470, 180, 48, 'try one', O(4, 0, 0, ['4@one']), 'c1') + t.cell(276, 470, 324, 48, 'refused: 40001', O(4, '@refuses', 0, ['4@refuses']), 'warn') + t.cell(650, 470, 180, 48, 'try two', O(5, 0, 0, ['5@two']), 'c1') + t.cell(846, 470, 354, 48, 'COMMIT works', O(5, '@commit', 0, ['5@works']), 'ok');
    k.dir = ''; s += t.conAt(80, 530, 1120, 0, 1, 'a small test bank, shortened', [['call inside:   2 tries, the bank got ' + t.red('2 calls') + ' and sent ' + t.red('40 dollars'), O(6, '@counts', 0, ['6@forty']), 'out']], O(6, 0, 7), 28);
    s += t.cell(80, 536, 550, 76, 'a change: the database takes it back', O(7, '@change', 0, ['7@back']), 'ok') + t.cell(650, 536, 550, 76, 'a call to the bank: no way back', O(7, '@not', 0, ['7@call']), 'bad');
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[23] = function () {
    var s = '', F = t.flights('s23'), c1 = L(4, '@calls'), c2 = L(5, '@calls');
    s += t.st(O(0, 0)) + t.bal('savings', 50, O(0, 0)) + t.bal('main', 50, O(0, 0, '1@dies')) + t.bal('main', 30, O(1, '@dies', 2)) + t.bal('main', 50, O(2, 0, '3@saved')) + t.bal('main', 30, O(3, '@saved')) + t.sumR('100', O(0, 0, '1@dies')) + t.sumR('80', O(1, '@dies', 2)) + t.sumR('100', O(2, 0, '3@saved')) + t.sumR('80', O(3, '@saved'));
    var H = 34, E = '1@after', Z = '2@writes';
    s += t.ed(80, 236, 460, 'a payment with the card, shortened', [['BEGIN (Serializable)', O(0, 0)], ['  add up main and savings', O(0, 0)], ['  bank.pay(20)', O(0, 0, E)], ['  main - 20', O(0, 0, E)], ['COMMIT', O(0, 0, E)], ['  main - 20', O(1, '@after', 0, ['3@payment']), 0, 2], ['COMMIT', Object.assign(O(1, '@after', Z, ['1@commit']), { bw: 230 }), 0, 3], ['bank.pay(20)', Object.assign(O(1, '@after', Z, ['1@after']), { bw: 230 }), 0, 4], ['  INSERT INTO orders', O(2, '@writes', 0, ['2@order', '3@order']), 0, 3], ['COMMIT', O(2, '@writes', 0, ['3@saved', '4@commit']), 0, 4]], O(0, 0), H, 6);
    s += t.brk(66, 306, 442, O(3, '@together'));
    // the program dies between them
    s += t.cell(330, 406, 196, 38, 'dies here', O(1, '@dies', 2, ['1@dies']), 'bad', SZ(21, 'bad')) + t.two(560, 236, 300, 90, 'the shop waits', 'no money', O(1, '@shop', 2, ['1@money']), 'bad', [23, 25]);
    // the order
    s += t.sheet(560, 236, 300, 132, O(2, '@table', 0, ['2@table', '4@orders'])) + p(k.known('table', 592, 266, 32) + text(618, 274, 'orders', SZ(22)), O(2, '@table')) + part(t.hl(576, 300, 268, 48) + t.box(576, 300, 268, 48, 'off', 7), KP(O(2, '@number', '3@saved', ['2@7001', '3@order']))) + p(t.box(576, 300, 268, 48, 'blue', 7), O(3, '@saved')) + p(text(588, 331, '7001', SZ(22)) + text(648, 331, '$20', SZ(22)), O(2, '@number')) + [['not sent', O(2, '@not', '4@sent'), 0], ['sent', O(4, '@sent', '5@if'), 1], ['still not sent', O(5, '@if', '5@number+700'), 0], ['sent', O(5, L(5, '@number', 700)), 1]].map(function (q) { return t.tx(834, 331, q[0], q[1], { a: 'end', s: 'font-size:20.5px;font-weight:650;fill:' + (q[2] ? '#1F5F40' : '#6B5417') }); }).join('');
    s += t.cell(560, 384, 300, 46, 'both, or none', O(3, '@together', 0, ['3@none']), 'ok', SZ(23, 'ok'));
    s += p(t.hl(560, 446, 300, 64) + '<rect class="sheet" x="560" y="446" width="300" height="64" rx="12"/>' + t.pg(592, 478, 1.15) + text(618, 486, 'reads open orders', SZ(22)), O(4, '@program', 0)) + t.arrow('M710,376 V382', 710, 382, 'd', O(9)).replace(/^[\s\S]*$/, '');
    // the bank and its book
    s += bank(900, 236, 300, 274, O(0, 0), ['4@bank', '6@bank']) + cnt(920, 322, 260, 'calls: ', 0, O(0, 0, '4@calls+700')) + cnt(920, 376, 260, 'sent: ', '0 dollars', O(0, 0, '4@calls+700')) + cnt(920, 322, 260, 'calls: ', 1, O(4, c1 + 700, '5@calls+700')) + cnt(920, 376, 260, 'sent: ', '20 dollars', O(4, c1 + 700), 'ok', ['6@twenty']) + cnt(920, 322, 260, 'calls: ', 2, O(5, c2 + 700), '', ['6@two']) + t.cell(920, 430, 260, 60, 'its book: 7001', O(4, c1 + 700, '6@knows', []), '', SZ(23)) + t.cell(920, 430, 260, 60, '7001: known', O(6, '@knows', 0, ['6@knows']), 'ok', SZ(23, 'ok'));
    var tag = '<g class="own"><rect x="-32" y="-18" width="64" height="36" rx="7" fill="#DCE7FA" stroke="#4F7FCB" stroke-width="2"/></g><text class="own" y="7" text-anchor="middle" style="font-size:20px;font-weight:700;fill:#1D3566">7001</text>';
    F.add(4, c1, tag, 'M840,478 L938,462', 560); F.add(5, c2, tag, 'M840,478 L938,462', 560);
    s += t.cell(80, 526, 460, 44, 'only after COMMIT', O(4, 0, '5@if', ['4@after']), 'blue', SZ(22, 'blue')) + t.cell(80, 526, 460, 44, 'another case: no answer came', O(5, '@if', 6, ['5@answer']), 'warn', SZ(22, 'warn')) + t.cell(560, 526, 640, 44, 'again, with the same number', O(5, '@again', 6, ['5@same']), 'blue', SZ(22, 'blue'));
    k.dir = ''; s += t.conAt(80, 530, 1120, 0, 1, 'a small test bank, shortened', [['call after:    2 tries, the bank got ' + '2 calls' + ' and sent ' + t.green('20 dollars'), O(6, '@test', 0, ['6@twenty']), 'out']], O(6, '@test'), 28);
    return F.out({ s: s, dy: 0 }, 6);
  };

  // the map: the accounts stand where they always stood
  S[24] = function () {
    var s = '', F = t.flights('s24');
    s += p('<rect class="sheet" x="362" y="92" width="556" height="444" rx="16"/>' + k.known('postgres', 404, 484, 40) + text(434, 493, 'the database', B), O(0, 0)) + t.ac('main', O(0, 0, 0, ['1@accounts'])) + t.ac('savings', O(0, 0, 0, ['1@accounts'])) + t.bal('main', 50, O(0, 0, '3@count')) + t.bal('savings', 50, O(0, 0)) + t.bal('main', 30, O(3, '@count'));
    s += t.pen('main', 30, O(2, '@changes', '3@count'));
    // left: the report
    s += t.sheet(80, 104, 250, 330, O(1, 0, 0, ['1@report'])) + t.tx(102, 142, 'the report', O(1, 0), SZ(25)) + t.cell(98, 160, 214, 42, 'Repeatable Read', O(1, '@repeatable', 0, ['1@repeatable']), 'blue', SZ(21, 'blue')) + t.cell(98, 214, 214, 42, 'reads all accounts', O(1, '@reads'), '', SZ(20.5)) + t.snap(105, 300, 50, 50, O(1, '@snapshot', 0, ['1@snapshot']), 'blue') + t.lbl(205, 288, 'one snapshot', O(1, '@one')) + t.cam(290, 412, .65, O(1, '@snapshot'), 1);
    s += t.arrow('M334,144 H366', 372, 144, 'r', O(1, '@accounts'));
    // right: the payment
    s += t.sheet(950, 104, 250, 330, O(2, 0, 0, ['2@payment'])) + t.tx(972, 142, 'a payment', O(2, 0), SZ(25)) + t.cell(968, 160, 214, 42, 'Serializable', O(2, '@serializable', 0, ['2@serializable']), 'blue', SZ(21, 'blue')) + t.brk(970, 234, 404, O(2, '@before')) + [['BEGIN', 212], ['main - 20', 262], ['an order', 312], ['COMMIT', 382]].map(function (q, i) { return t.cell(996, q[1], 186, 40, q[0], O(2, i === 0 ? '@begins' : '@changes', 0, i === 3 ? ['3@commit', '2@commit', '5@commit'] : []), i % 3 ? '' : 'blue', SZ(21)); }).join('');
    s += t.arrow('M946,144 H914', 908, 144, 'l', O(2, '@changes'));
    // inside the database: the orders and the log
    s += t.sheet(650, 424, 250, 96, O(2, '@changes', 0, ['5@order'])) + p(k.known('table', 678, 450, 30) + text(702, 458, 'orders', SZ(21)), O(2, '@changes')) + t.cell(666, 474, 218, 36, '7001: not sent', O(2, '@changes', '5@number+300'), '', SZ(20.5)) + t.cell(666, 474, 218, 36, '7001: sent', O(5, L(5, '@number', 300)), 'ok', SZ(20.5, 'ok'));
    s += t.sheet(380, 240, 250, 200, O(0, 0, 0, ['3@log'])) + p(k.known('log', 410, 266, 32) + text(436, 274, 'the log', SZ(22)), O(0, 0)) + [0, 1, 2].map(function (i) { return p(t.box(396, 290 + i * 46.5, 218, 38, 'off', 9), O(0, 0, i < 2 ? '2@changes' : '3@line')); }).join('') + t.cell(396, 290, 218, 38, 'main - 20', O(2, '@changes'), 'old', SZ(20.5, 'old')) + t.cell(396, 336.5, 218, 38, 'the order', O(2, '@changes'), 'old', SZ(20.5, 'old')) + t.cell(396, 383, 218, 38, 'COMMIT', O(3, '@line', 0, ['3@line']), 'ok', SZ(20.5, 'ok')) + t.arrow('M990,392 H634', 626, 392, 'l', O(3, '@writes'), '#3F8F5F');
    s += t.cell(650, 290, 250, 60, 'all changes count', O(3, '@all', 0, ['3@count']), 'ok', SZ(22, 'ok'));
    // the loop
    s += p('<path class="own" d="M1190,402 H1216 V232 H1196" fill="none" stroke="#C9A94C" stroke-width="3.600" stroke-linecap="round" stroke-linejoin="round"/><path class="own" d="M1203,224 l-9,8 l9,8" fill="none" stroke="#C9A94C" stroke-width="3.600" stroke-linecap="round" stroke-linejoin="round"/>', O(4, '@again')) + t.two(950, 450, 250, 72, '40001: from BEGIN', 'five times at most', O(4, '@refuses', 0, ['4@begin']), 'warn', [21, 20.5]);
    // the bank
    s += t.sheet(620, 552, 580, 84, O(5, '@after', 0, ['5@bank'])) + t.bankF(686, 592, .66, O(5, '@after')) + t.tx(738, 601, 'the bank', O(5, '@after'), B) + t.cell(900, 572, 280, 46, 'order 7001: 20 dollars', O(5, '@number', 0, ['5@number']), 'blue', SZ(21.5, 'blue')) + t.arrow('M775,524 V536', 775, 546, 'd', O(5, '@order'), '#4F7FCB') + t.cell(80, 552, 440, 84, 'only after COMMIT', O(5, '@commit', 0, []), 'ok', SZ(25, 'ok'));
    F.add(5, L(5, '@order', 200), '<g class="own"><rect x="-32" y="-18" width="64" height="36" rx="7" fill="#DCE7FA" stroke="#4F7FCB" stroke-width="2"/></g><text class="own" y="7" text-anchor="middle" style="font-size:20px;font-weight:700;fill:#1D3566">7001</text>', 'M775,531 V560', 600);
    return F.out({ s: s, dy: 0 }, 5);
  };

  S[25] = function () {
    var s = '', X = [80, 650], box = function (x, y, h, n, title, kind, o, now) { return t.sheet(x, y, 550, h, Object.assign(o, { now: now })) + t.num(x + 36, y + 36, n, O(o.on, o.wait)) + t.tx(x + 68, y + 45, title, O(o.on, o.wait), SZ(24)); }, good = function (x, o) { return t.cell(x + 24, 322, 502, 42, 'Read Committed is enough', o, 'ok', SZ(23, 'ok')); };
    var code = function (x, y, w, h, o, now) { return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="58" rx="13"/><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="46" rx="9" fill="#15171A"/><text class="mono" x="' + (x + 16) + '" y="' + (y + 30) + '" style="font-size:20px;fill:#E9EBEE">' + t.sql(h) + '</text>', KP(Object.assign({}, o, { now: now || [] }))); };
    s += box(80, 104, 276, 1, 'one query', '', O(1, 0), []) + good(80, O(1, '@normal', 0, ['1@enough'])) + code(104, 168, 502, 'SELECT sum(balance) FROM accounts;', O(1, '@query'), ['1@query']) + t.cam(140, 268, 1.1, O(1, '@snapshot'), 1) + t.tx(190, 260, 'one snapshot', O(1, '@snapshot'), SZ(23)) + t.tx(190, 292, 'a test: 2,000 sums, all right', O(1, '@snapshot'), { s: 'font-size:21px;fill:#4A5670' });
    s += box(650, 104, 276, 2, 'the database calculates', '', O(2, 0), []) + code(674, 168, 502, 'SET balance = balance - 10', O(2, '@balance'), ['2@minus']) + t.tx(674, 260, 'read and write in one change', O(2, '@update'), SZ(23)) + t.tx(674, 292, 'the second program waits at the row', O(2, '@itself'), { s: 'font-size:21px;fill:#4A5670' }) + good(650, O(2, '@safe', 0, ['2@safe']));
    s += box(80, 396, 240, 3, 'many queries that fit together', '', O(3, 0), []) + t.cell(104, 460, 502, 50, 'Repeatable Read', O(3, '@repeatable', 0, ['3@repeatable']), 'blue') + t.snap(104, 530, 50, 50, O(3, '@together')) + t.two(324, 530, 282, 88, 'it never refuses', 'a report', O(3, '@never', 0, ['3@refuses']), 'ok', [23, 23]);
    s += box(650, 396, 240, 4, 'a rule over more than one row', '', O(4, 0), []) + t.cell(674, 460, 502, 50, 'Serializable', O(4, '@serializable', 0, ['4@serializable']), 'disk') + t.two(674, 530, 240, 88, 'main + savings:', '50 or more', O(4, '@rule'), '', [22, 24]) + t.two(934, 530, 242, 88, 'with the loop:', '40001, again', O(4, '@loop', 0, ['4@loop']), 'warn', [22, 23]);
    return { s: s, dy: 0 };
  };

  S[26] = function () {
    var s = '', col = function (x, name, good, b, rows) {
      var c = good ? ['#E3EFE3', '#4C7A57'] : ['#F6E9E3', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), { on: b, now: [] });
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: '@because' })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Put changes together in a transaction', 'A program can die between them', 1, '@put'], ['Give a long report one snapshot', 'Others work while it reads', 2, '@give'], ['Begin again from BEGIN', 'The old numbers are not true now', 3, '@begin']]);
    col(652, 'Do not', 0, 4, [['Call a bank inside a transaction', 'A new try does it again', 4, '@call'], ['Leave a transaction open', 'Old versions of rows stay', 5, '@leave'], ['Trust the name of a level alone', 'Each database has its own rules', 6, '@trust']]);
    return { s: s, dy: 2 };
  };

  S[27] = function () {
    var s = '', i, hx = [104, 230, 360, 500], ry = function (i) { return 196 + i * 50; };
    // the old reports
    s += t.sheet(80, 104, 1120, 530, O(1, 0, 2)) + t.tx(104, 144, 'the reports of the old nights', O(1, 0, 2), B); var NI = 'llhl.l.lh.h.h.lllh.h';
    s += NI.split('').map(function (q, i) { var X = 116 + (i % 10) * 108, Y = 176 + Math.floor(i / 10) * 156; return p('<g transform="translate(' + X + ' ' + Y + ') scale(1.55)">' + t.pageG(0, 0, 'old') + '</g>', O(1, 0, 2)) + (q === '.' ? '' : p(k.xmark(X + 84, Y + 104), O(1, L(1, '@repairs', i * 40), 2))); }).join('') + t.cell(104, 510, 1072, 84, 'who repairs them?', O(1, '@repairs', 2, ['1@repairs']), 'warn', { nf: 1, s: 'font-size:30px;font-weight:650;fill:#6B5417' });
    // the bookings
    s += part(t.hl(80, 104, 550, 300) + '<rect class="sheet" x="80" y="104" width="550" height="300" rx="14"/>' + k.known('table', 114, 134, 34) + text(140, 143, 'bookings', B) + ['transfer', 'name', 'amount', 'time'].map(function (q, i) { return text(hx[i], 184, q, { s: 'font-size:20.5px;fill:#4A5670' }); }).join(''), KP(O(2, 0, 0, ['2@bookings'])));
    var ro = function (i, a, o, kind) { return part(t.hl(94, ry(i), 522, 40) + t.box(94, ry(i), 522, 40, kind, 6) + a.map(function (q, j) { return text(hx[j], ry(i) + 28, q, { s: 'font-size:21.5px;font-weight:650' }); }).join(''), KP(o)); };
    s += ro(2, ['311', 'savings', '- 20', '02:00:01'], O(2, '@minus', 0, ['2@minus', '4@zero']), 'sav') + ro(3, ['311', 'main', '+ 20', '02:00:01'], O(2, '@plus', 0, ['2@plus', '4@zero']), 'main') + t.brk(66, 304, 378, O(3, '@same')) ;
    s += t.cell(650, 104, 550, 56, 'both in the same transaction', O(3, '@same', '4@each', ['3@transaction']), 'blue');
    s += ro(0, ['first day', 'main', '+ 50', ''], O(5, '@first', 0, ['5@bookings']), 'old') + ro(1, ['first day', 'savings', '+ 50', ''], O(5, L(5, '@first', 250), 0, ['5@bookings']), 'old') + p(t.box(94, ry(0), 522, 40, 'off', 6) + t.box(94, ry(1), 522, 40, 'off', 6), O(2, 0, '5@first'));
    k.dir = ''; s += t.conAt(650, 104, 550, 0, 5, 'a test on a laptop, shortened', [[' transfers | not_zero', O(4, '@each'), 'out'], ['       177 |        ' + t.green('0'), O(4, '@zero', 0, ['4@zero']), 'out'], [' accounts | not_equal', O(4, '@balance'), 'out'], ['     2000 |         ' + t.green('0'), O(4, '@bookings', 0, ['4@bookings']), 'out']], O(4, '@each'), 27) + t.cell(650, 318, 550, 54, 'no money was ever lost', O(4, '@no', 0, ['4@lost']), 'ok');
    // one transfer is zero, and a balance is the sum of its bookings
    s += t.sheet(80, 422, 550, 212, O(2, '@minus', 6)) + t.tx(104, 462, 'each transfer: minus and plus', O(2, '@minus', 6), SZ(24)) + t.chg(104, 484, 245, 60, '- 20', 'savings', O(2, '@minus', 6)) + t.chg(361, 484, 245, 60, '+ 20', 'main', O(2, '@plus', 6)) + t.cell(104, 558, 502, 58, '- 20 + 20 = 0', O(4, '@zero', 6), 'ok', { nf: 1, s: 'font-size:28px;font-weight:700;fill:#1F5F40' });
    s += t.sheet(650, 390, 550, 244, O(4, '@balance', 7)) + t.tx(674, 430, 'each balance: the sum of its bookings', O(4, '@balance', 7), SZ(24)) + p(t.acG(674, 450, 245, 86, 'main') + text(796, 518, '70', SM(34)) + t.acG(931, 450, 245, 86, 'savings') + text(1053, 518, '30', SM(34)), O(4, '@sum', 7)) + t.cell(674, 554, 245, 58, '50 + 20 = 70', O(5, '@fifty', 7), 'main', SZ(24, 'main')) + t.cell(931, 554, 245, 58, '50 - 20 = 30', O(5, '@fifty', 7), 'sav', SZ(24, 'sav'));
    // one old night
    s += t.sheet(80, 422, 550, 212, O(6, 0, 0, ['6@before'])) + t.tx(104, 460, 'for each old night', O(6, 0), SZ(23)) + p('<path class="own" d="M110,526 H600" stroke="#9AA7BF" stroke-width="4" stroke-linecap="round"/><path class="own" d="M430,484 V560" stroke="#2E5FB4" stroke-width="4" stroke-linecap="round"/>' + text(444, 502, '02:00', SZ(22)), O(6, '@two')) + [0, 1, 2, 3, 4, 5, 6].map(function (i) { return p('<circle class="own" cx="' + (136 + i * 43) + '" cy="526" r="10" fill="#4F7FCB"/>', O(6, L(6, '@bookings', i * 70))); }).join('') + [480, 548].map(function (x) { return p('<circle class="own" cx="' + x + '" cy="526" r="10" fill="#C3CCDA"/>', O(6, '@before')); }).join('') + t.cell(110, 574, 306, 46, 'all before: 100,000', O(7, '@sum', 0, ['7@hundred']), 'ok', SZ(23, 'ok')) + t.lbl(266, 594, 'bookings before two', O(6, '@before', 7)) + t.lbl(514, 594, 'not these', O(6, '@before'));
    s += t.conAt(650, 390, 550, 0, 2, 'a test on a laptop, shortened', [[' old_reports | wrong_before | wrong_after', O(7, 0), 'out'], ['         110 |           ' + t.red('63') + ' |           ' + t.green('0'), O(7, '@sum', 0, ['7@hundred']), 'out']], O(7, 0), 27);
    s += t.cell(650, 524, 265, 110, '', O(7, '@prints', 0, ['7@prints'])) + p(t.printerG(706, 588, .78) + text(762, 570, 'corrected', SZ(23, 'ok')) + text(762, 602, 'reports', SZ(23, 'ok')), O(7, '@prints')) + t.two(935, 524, 265, 110, 'the office', 'knows why', O(7, '@tells', 0, ['7@office']), 'blue', [24, 24]);
    return { s: s, dy: 0 };
  };

  // the desk of the opening again, calm
  S[28] = function () {
    var s = '', x = 80, y = 104, w = 460, h = 262, z = .75, RR = 'BEGIN ISOLATION LEVEL REPEATABLE READ;';
    s += part('<defs><clipPath id="ev28"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16"/></clipPath></defs><g clip-path="url(#ev28)"><image href="' + k.ink.src('grace-office-1') + '" x="' + (x - 4) + '" y="' + (y - 34) + '" width="' + 1280 * z + '" height="' + 720 * z + '"/></g><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16" fill="none" stroke="#B9C6DC" stroke-width="1.600"/>', KP(O(0, 0)));
    s += t.sheet(560, 104, 300, 262, O(0, 0, 0, ['1@report', '2@sum'])) + t.tx(582, 144, 'Night report', O(0, 0), SZ(24)) + t.tx(838, 144, '02:00', O(0, 0), { a: 'end', s: 'font-size:24px;font-weight:650' }) + t.tx(582, 184, 'all accounts', O(0, 0), { s: 'font-size:21px;fill:#4A5670' }) + t.tx(582, 236, 'adds up ...', O(1, '@reads', '2@hundred'), { s: 'font-size:27px;fill:#4A5670' }) + t.cell(578, 200, 264, 64, '100,000 dollars', O(2, '@hundred', 0, ['2@dollars']), 'ok', { nf: 1, s: 'font-size:28px;font-weight:700;fill:#1F5F40' }) + t.cell(578, 290, 264, 52, 'planned transfers: run', O(1, '@planned', '2@hundred', ['1@planned']), '', SZ(21)) + t.cell(578, 290, 264, 52, 'the bank: 100,000', O(2, '@bank', 0, ['2@bank']), 'ok', SZ(21.5, 'ok'));
    // both rooms, one photo
    var bx = function (X, Y) { return '<g class="own"><rect x="' + X + '" y="' + Y + '" width="30" height="30" rx="3" fill="#A9D6BC" stroke="#1F5F40" stroke-width="1.500"/><path d="M' + (X + 15) + ',' + Y + ' v11" stroke="#1F5F40" stroke-width="3.400"/></g>'; };
    s += p('<rect class="own" x="880" y="104" width="320" height="262" rx="12" fill="#F4FBF7" stroke="#2F7D55" stroke-width="5"/>' + [0, 1].map(function (r) { var X = 898 + r * 148, n = r ? 3 : 7, q = '<rect class="own" x="' + X + '" y="126" width="136" height="172" rx="4" fill="#fff" stroke="#24345A" stroke-width="2"/>'; for (var i = 0; i < n; i++) q += bx(X + 11 + (i % 3) * 42, 256 - Math.floor(i / 3) * 50); return q + text(X + 68, 330, r ? 'back: 3' : 'front: 7', SM(21)); }).join(''), O(0, 0));
    s += p(t.acG(560, 384, 142, 80, 'main') + text(631, 450, '70', SM(33)) + t.acG(718, 384, 142, 80, 'savings') + text(789, 450, '30', SM(33)), O(2, '@sum')) + t.cell(880, 384, 320, 80, '70 + 30 = 100', O(2, '@same'), 'ok', SZ(28, 'ok'));
    // your turn
    s += t.cell(80, 384, 460, 80, 'Your turn', O(3, '@now', 0, ['3@turn']), 'blue', { nf: 1, s: 'font-size:31px;font-weight:650' });
    s += t.sheet(80, 480, 550, 154, O(3, '@look', 0, ['3@report'])) + t.tx(104, 522, 'a report or an export with many queries:', O(3, '@report'), SZ(23)) + t.cell(104, 546, 240, 66, 'its level?', O(4, 0, 0, ['4@level']), 'blue', SZ(25, 'blue')) + t.two(360, 546, 250, 66, 'nobody knows?', 'the normal one', O(4, '@nobody', 0, ['4@normal']), 'warn', [21, 21]);
    s += part('<rect class="hl" x="644" y="474" width="562" height="70" rx="15"/><rect class="own" x="650" y="480" width="550" height="58" rx="11" fill="#15171A"/><text class="mono" x="672" y="516" style="font-size:20px;fill:#E9EBEE">' + t.sql(RR) + '</text>', KP(O(5, '@put', 0, ['5@repeatable']))) + t.cell(650, 556, 550, 78, 'all numbers from the same moment', O(6, '@all', 0, ['6@moment']), 'ok', SZ(26, 'ok'));
    return { s: s, dy: 0 };
  };
})();
