/* Steps 15 to 21: phase one, the line, a no, the same by hand in PostgreSQL, the code, a crash at each place. */
(function () {
  var k = KIT, S = k.S, t = k.tp, w = t.w, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E', VIO = '#6F57A6', OKC = '#2F7D55', d = k.tokd;
  var BL = { ok: ['#CFE8DF', '#7FB59B'], bad: ['#F4E2DD', '#CF8F7C'], mid: ['#DCE5F4', '#8DA3C4'], vio: ['#E4D8F5', '#BBA7DB'] }, AMT = { w: ['$100.00', '$70.00'], c: ['$0.00', '$30.00'] }, CH = { w: 'w-17   -30.00', c: 'm-cafe +30.00' };
  var each = function (f) { return ['w', 'c'].map(f).join(''); };

  // step 15: phase one in the big picture. The camera goes into wallets while it makes its promise
  S[15] = function () {
    var p = 'v15', s = '', q1 = '', o = '';
    o += w.server('c', { on: 0 }) + w.co({ on: 0, now: ['2@coordinator'] }, 'Coordinator', 'Payment service') + w.clog({ on: 0 }) + w.cline('Empty', { on: 0 }, { c: 'k' });
    o += w.amount('c', '$0.00', { on: 0, now: ['6@old'] }) + w.locked('c', { on: 5, wait: '@same' }) + w.line('c', 0, CH.c, { on: 5, wait: '@row' }) + w.line('c', 1, 'prepared txf-1', { on: 5, now: ['5@answers'], wait: '@answers-300' }, 'p') + w.pill('c', 'prepared', { on: 5, wait: '@answers' });
    o += w.out('w', { on: 2, wait: '@sends' }, NAVY) + w.out('c', { on: 2, wait: '@sends' }, NAVY) + w.says('w', 'Prepare', { on: 2, now: ['2@prepare'], wait: '@prepare' }) + w.says('c', 'Prepare', { on: 2, now: ['2@prepare'], wait: '@prepare' });
    o += w.back('w', { on: 4, wait: '@answers' }) + w.answer('w', 'Yes', { on: 4, now: ['4@promise'], wait: '@yes' }) + w.back('c', { on: 5, wait: '@answers' }) + w.answer('c', 'Yes', { on: 5, now: ['5@yes'], wait: '@yes' });
    q1 += w.box(p, 'o', o) + w.server('w', { on: 0 }) + w.amount('w', '$100.00', { on: 0, now: ['6@old'] });
    q1 += w.locked('w', { on: 3, wait: '@locks' }) + w.line('w', 0, CH.w, { on: 3, now: ['3@change'], wait: '@writes' }) + w.line('w', 1, 'prepared txf-1', { on: 3, now: ['4@promise'], wait: '@change+300' }, 'p') + w.pill('w', 'prepared', { on: 4, now: [], wait: '@yes' });
    s += w.cam(p, q1);
    // the lunch comes from the phone of the customer
    s += part(k.known('phone', 130, 150, 66) + text(176, 144, 'Lunch', B) + text(176, 174, '$30.00', { c: 'k' }), KP({ on: 1, off: '2@phase', wait: '@lunch' })) + W.ar('M262,150 C330,146 390,146 454,146', [466, 146], { on: 1, off: '2@phase', wait: '@thirty' }, NAVY, { a: 0 });
    s += part(label(640, 372, 'Lunch: from w-17 to m-cafe'), { on: 1, off: 3, now: ['1@wallet'], wait: '@wallet' });
    s += part(label(640, 372, 'A yes is a promise'), { on: 4, now: ['4@promise'], wait: '@promise' }) + t.duo(474, 424, 332, 'Nothing is final', 'All read the old numbers', { on: 6, now: ['6@final'], wait: 0 }, VIO, { on: 6, wait: '@everybody' });
    s += k.dot('v15a', 0) + k.dot('v15b', 0);
    return { s: s, go: t.go(6, function (n, mv) {
      ['a', 'b'].forEach(function (i) { k.see('v15' + i, 0); }); if (n === 2 && mv) { k.along('v15a', w.OUT.w, mv, L(2, '@change', 0), 900); k.along('v15b', w.OUT.c, mv, L(2, '@change', 0) + 120, 900); }
      if (n === 3) { k.cam(p, mv, [[0, null], [100, null], [1300, 'w']]); k.fade(p + 'o', mv, 300, 0, 500); return; }
      if (n === 4) { var a = L(4, '@answers', 0) - 500; k.cam(p, mv, [[0, 'w'], [Math.max(0, a), 'w'], [Math.max(0, a) + 1100, null]]); k.fade(p + 'o', mv, Math.max(0, a) + 300, 1, 500); return; }
      k.cam(p, false, [[0, null]]); k.see(p + 'o', 1); }) };
  };

  // step 16: the line, then both commit. The camera goes to the log of the coordinator and back
  S[16] = function () {
    var p = 'v16', s = '', q1 = '', o = '';
    o += each(function (q) { return w.server(q, { on: 0 }) + w.amount(q, AMT[q][0], { on: 0, off: '5@shows' }) + w.amount(q, AMT[q][1], { on: 5, now: ['5@shows'], wait: '@shows' }, OKC) + w.locked(q, { on: 0, off: '5@opens' }) + w.free(q, { on: 5, wait: '@opens' }) + w.line(q, 0, CH[q], { on: 0 }) + w.line(q, 1, 'prepared txf-1', { on: 0 }, 'p') + w.line(q, 2, 'commit   txf-1', { on: 5, now: ['5@final'], wait: '@final' }, 'c') + w.pill(q, 'prepared', { on: 0, off: '5@final' }) + w.pill(q, 'final', { on: 5, wait: '@final' }); });
    q1 += w.box(p, 'o', o) + w.co({ on: 0, now: ['1@coordinator', '4@coordinator'] }, 'Coordinator', 'Payment service') + w.clog({ on: 0, now: ['1@log'] }) + w.cline('Empty', { on: 0, off: '1@line' }, { c: 'k' }) + w.cline('txf-1 COMMIT', { on: 1, now: ['1@commit', '2@line', '3@point'], wait: '@line' });
    q1 += part(k.known('disk', 756, 283, 30) + k.tick(724, 283), KP({ on: 2, wait: '@safe' }));
    q1 += each(function (q) { return w.back(q, { on: 0, off: '4@tells' }) + w.answer(q, 'Yes', { on: 0, off: '4@tells', now: ['1@yes'] }) + w.out(q, { on: 4, wait: '@tells' }, NAVY) + w.says(q, 'Commit', { on: 4, now: ['4@commit'], wait: '@commit' }); });
    s += w.cam(p, q1) + k.dot('v16a', '#2F7D55') + k.dot('v16b', '#2F7D55');
    s += part(label(640, 606, 'It waits until the line is on the disk'), { on: 2, off: 3, now: ['2@waits'], wait: '@waits' }) + part(label(640, 606, 'The commit point: the payment is decided'), { on: 3, off: 4, now: ['3@commit'], wait: '@commit' });
    s += t.duo(474, 340, 332, 'The commit point', 'The payment is decided', { on: 4, wait: '@coordinator' }, GREEN) + k.duoI('two-phase-commit', 474, 452, 332, 'Two-phase', 'commit', { on: 6, now: ['6@name'], wait: '@name' }, {}, { on: 6, wait: '@name' }) + part(label(640, 594, 'First prepare, then commit'), { on: 6, now: ['6@phases'], wait: 0 });
    return { s: s, go: t.go(6, function (n, mv) {
      ['a', 'b'].forEach(function (i) { k.see('v16' + i, 0); }); if (n === 4 && mv) { k.along('v16a', w.OUT.w, mv, L(4, '@tells', 0) + 500, 900); k.along('v16b', w.OUT.c, mv, L(4, '@tells', 0) + 620, 900); }
      if (n === 1) { var a = L(1, '@so', 0); k.cam(p, mv, [[0, null], [a, null], [a + 1200, 'co']]); k.fade(p + 'o', mv, a + 300, 0, 500); return; }
      if (n === 2 || n === 3) { k.cam(p, false, [[0, 'co']]); k.see(p + 'o', 0); return; }
      if (n === 4) { k.cam(p, mv, [[0, 'co'], [1100, null]]); k.fade(p + 'o', mv, 400, 1, 500); return; }
      k.cam(p, false, [[0, null]]); k.see(p + 'o', 1); }) };
  };

  // step 17: one no
  S[17] = function () {
    var s = '';
    s += w.server('w', { on: 0 }) + w.server('c', { on: 0 }) + w.co({ on: 0, now: ['3@coordinator'] }, 'Coordinator', 'Payment service') + w.clog({ on: 0, now: ['3@log'] }) + w.cline('Empty', { on: 0, off: '3@writes' }, { c: 'k' }) + w.cline('No line', { on: 3, now: ['3@line', '6@line'], wait: '@writes' }, { c: 'k' });
    s += w.amount('w', '$100.00', { on: 0, now: ['5@hundred'] }) + w.amount('c', '$0.00', { on: 0, off: '2@closed' }) + w.amount('c', 'closed', { on: 2, now: ['2@account'], wait: '@closed' }, '#A8452F') + w.locked('w', { on: 0, off: '5@no' }) + w.free('w', { on: 5, wait: '@no' }) + w.line('w', 0, CH.w, { on: 0 }) + w.line('w', 1, 'prepared txf-1', { on: 0 }, 'p') + w.line('w', 2, 'rolled back', { on: 4, now: ['4@remove'], wait: '@remove' }) + w.pill('w', 'prepared', { on: 0, off: '4@remove' }) + w.pill('w', 'back', { on: 4, wait: '@remove' });
    s += part(text(w.X.c + 46, w.Y + 267, 'Nothing is written', { s: 'font-size:20px;fill:#7B879F' }), KP({ on: 2, wait: '@refuses' })) + w.pill('c', 'no', { on: 2, wait: '@refuses' }, 'Refused');
    s += w.out('w', { on: 0, off: '4@tells' }, NAVY) + w.out('c', { on: 0, off: '3@answers' }, NAVY) + w.says('w', 'Prepare', { on: 0, off: '4@tells' }) + w.says('c', 'Prepare', { on: 0, off: '3@answers' }) + w.back('w', { on: 0, off: '4@tells' }) + w.answer('w', 'Yes', { on: 0, off: '4@tells' });
    s += w.back('c', { on: 3, wait: '@answers' }, '#A06353') + w.answer('c', 'No', { on: 3, now: ['3@no'], wait: '@no' }) + w.out('w', { on: 4, wait: '@tells' }, NAVY) + w.says('w', 'Roll back', { on: 4, now: ['4@roll'], wait: '@roll' });
    s += t.duo(474, 344, 332, 'What if one says no?', 'The other one is ready', { on: 1, off: '4@roll', now: ['1@cannot'], wait: '@if' }, RED) + k.duoI('rollback', 474, 344, 332, 'Roll back', 'Remove the change', { on: 4, now: ['4@roll'], wait: '@roll' }, {}, { on: 4, wait: '@remove' });
    s += t.duo(474, 460, 332, 'No answer is a no too', 'No line, no payment', { on: 6, now: ['6@answer'], wait: '@answer' }, NAVY, { on: 6, wait: '@line' });
    s += k.dot('v17a', '#4A5670');
    return { s: s, go: t.go(6, function (n, mv) { k.see('v17a', 0); if (n === 4 && mv) k.along('v17a', w.OUT.w, mv, L(4, '@tells', 0) + 400, 900); }) };
  };

  // step 18: phase one in two consoles
  var X = 80, wd = 1120, H = 27;
  S[18] = function () {
    var s = '', Y = 104, Y2 = 446, y = function (i) { return Y + 66 + i * H; }, y2 = function (i) { return Y2 + 66 + i * H; }, OFF = '4@begins';
    s += t.sql(X, Y, wd, 65 + 10 * H, 'Console: wallets', { on: 0, now: ['1@one'] }) + t.sql(X, Y2, wd, 60 + 5 * H, 'Console: payouts', { on: 0, now: ['1@one'] }) + t.q(X, y(0), wd, 'wallets=#', { on: 0, off: 2, now: [] }) + t.q(X, y2(0), wd, 'payouts=#', { on: 0, off: '7@same', now: [] });
    s += [['wallets=# SHOW max_prepared_transactions;', 2, '@limit', '2@limit'], [' max_prepared_transactions', 2, '@limit+500'], ['---------------------------', 2, '@limit+500'], [' 0', 2, '@limit+500', '2@zero'], ['wallets=# ALTER SYSTEM SET max_prepared_transactions = 10;', 3, '@sets', '3@limit'], ['ALTER SYSTEM', 3, '@ten']].map(function (l, i) { return t.q(X, y(i), wd, l[0], { on: l[1], off: OFF, now: l[3] ? [l[3]] : [], wait: l[2] }, i === 3); }).join('');
    s += part(label(0, y(7), 'docker compose restart db', null, { left: X + 24, icon: 'restart' }), { on: 3, off: OFF, now: ['3@starts'], wait: '@starts' }) + part(label(640, 552, 'Max plays the coordinator'), { on: 1, off: '2@his', now: ['1@coordinator'], wait: '@plays' });
    s += [['wallets=# BEGIN;', 4, '@begins', '4@begins'], ['BEGIN', 4, '@transaction'], ["wallets=*# UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';", 4, '@takes', '4@takes'], ['UPDATE 1', 4, '@out']].map(function (l, i) { return t.q(X, y(i), wd, l[0], { on: l[1], now: l[3] ? [l[3]] : [], wait: l[2] }); }).join('');
    s += t.qt('s18p', X, y(4), wd, "wallets=*# PREPARE TRANSACTION 'txf-1@wallets';", { on: 5, now: ['5@name'], wait: 0 }, L(5, '@prepare', 0), 44) + t.q(X, y(5), wd, 'PREPARE TRANSACTION', { on: 5, wait: '@database' });
    s += part(label(0, y(4) + 4, 'payment @ database', null, { right: X + wd - 24 }), { on: 5, now: ['5@number'], wait: '@number' });
    s += [["wallets=# SELECT * FROM wallets WHERE id = 'w-17';", 0], ['  id  | balance_minor', '@reads'], ['------+---------------', '@reads'], [' w-17 |         10000', '@reads', '6@hundred']].map(function (l, i) { return t.q(X, y(6 + i), wd, l[0], { on: 6, now: l[2] ? [l[2]] : [], wait: l[1] }); }).join('') + part(label(0, y(9), 'Still $100.00', null, { right: X + wd - 24 }), { on: 6, now: ['6@hundred'], wait: '@hundred' });
    s += [['payouts=# BEGIN;', 0], ['payouts=*# UPDATE merchant_balances SET balance_minor = balance_minor + 3000', '@thirty', '7@thirty'], ["payouts-*#   WHERE id = 'm-cafe';", '@thirty', '7@thirty'], ["payouts=*# PREPARE TRANSACTION 'txf-1@payouts';", '@prepare', '7@prepare'], ['PREPARE TRANSACTION', '@prepare+500']].map(function (l, i) { return t.q(X, y2(i), wd, l[0], { on: 7, now: l[2] ? [l[2]] : [], wait: i ? l[1] : '@same' }); }).join('');
    return k.typed({ s: s, dy: 0, go: {} }, 7);
  };

  // step 19: the list, the line, phase two
  S[19] = function () {
    k.dir = 'pay-lab';
    var s = '', w1 = 690, R = 790, rw = 410, Y3 = 414, cw = 554, X2 = 646, y = function (i) { return 104 + 66 + i * H; }, y3 = function (i) { return Y3 + 66 + i * H; };
    s += t.sql(X, 104, w1, 60 + 5 * H, 'Console 3: the list', { on: 0, now: ['1@list', '5@list'] });
    ['wallets=# SELECT gid, database FROM pg_prepared_xacts;', '      gid      | database', '---------------+----------', ' txf-1@wallets | wallets', ' txf-1@payouts | payouts'].forEach(function (l, i) { s += t.q(X, y(i), w1, l, { on: i ? 1 : 0, off: '5@looks', now: i > 2 ? ['1@both'] : [], wait: i ? '@shows' : 0 }); });
    ['wallets=# SELECT gid, database FROM pg_prepared_xacts;', ' gid | database', '-----+----------', '(0 rows)'].forEach(function (l, i) { s += t.q(X, y(i), w1, l, { on: 5, now: i === 3 ? ['5@empty'] : [], wait: i ? '@empty' : '@looks' }); });
    s += W.term(X, 312, w1, 60 + H, 'Laptop of Max', { on: 0, now: [] }) + W.cmd(X + 12, 378, w1 - 24, '<tspan fill="#3FD36B" font-weight="700">➜</tspan>  <tspan fill="#3CCFE0">pay-lab</tspan>', { on: 0, off: 2, now: [] }) + W.typ('s19e', X + 12, 378, w1 - 24, '$ echo "txf-1 COMMIT" &gt;&gt; coordinator.log', { on: 2, now: ['2@line'], wait: 0 }, L(2, '@decision', 0) + 300, 46);
    s += k.duoI('node', R, 104, rw, 'Here: one server', 'It runs both databases', { on: 1, now: ['1@server'], wait: '@here' }, {}, { on: 1, wait: '@runs' }) + part(label(0, 230, 'The real app: two servers', null, { left: R }), { on: 1, now: ['1@real'], wait: '@real' });
    s += k.duoI('log', R, 304, rw, 'coordinator.log', 'The decision: commit', { on: 2, now: ['2@log'], wait: '@file' }, {}, { on: 2, wait: '@coordinator' });
    [['wallets', X, ["wallets=# COMMIT PREPARED 'txf-1@wallets';", 'COMMIT PREPARED'], ['wallets=# SELECT * FROM wallets', "wallets-#   WHERE id = 'w-17';", '  id  | balance_minor', '------+---------------', ' w-17 |          7000'], '4@seventy', '@wallet', '@seventy'], ['payouts', X2, ["payouts=# COMMIT PREPARED 'txf-1@payouts';", 'COMMIT PREPARED'], ['payouts=# SELECT * FROM merchant_balances;', '   id   | balance_minor', '--------+---------------', ' m-cafe |          3000'], '4@thirty', '@and', '@thirty']].forEach(function (q, n) {
      s += t.sql(q[1], Y3, cw, 60 + 6 * H, 'Console: ' + q[0], { on: 0 }) + t.q(q[1], y3(0), cw, q[0] + '=#', { on: 0, off: '3@writes', now: [] });
      q[2].forEach(function (l, i) { s += t.q(q[1], y3(i), cw, l, { on: 3, off: 4, now: i ? [] : ['3@prepared'], wait: i ? L(3, '@each', 0) + n * 200 : L(3, '@writes', 0) + n * 260 }); });
      q[3].forEach(function (l, i) { s += t.q(q[1], y3(i), cw, l, { on: 4, now: i === q[3].length - 1 ? [q[4]] : [], wait: 60 + i * 60 }); });
      s += part(label(0, y3(n ? 3 : 4), n ? 'Café: $30.00' : 'Wallet: $70.00', null, { right: q[1] + cw - 40 }), { on: 4, now: [q[4]], wait: q[6] }); });
    return k.typed({ s: s, dy: 0, go: {} }, 5);
  };

  // step 20: the order in the code
  S[20] = function () {
    var s = '', X = 80, w = 806, C = 906, cw = 294, now = function (n, q) { return { now: [n + q] }; };
    s += t.file(X, 100, w, 'Coordinator.kt', [
      [d.k('for') + ' (p ' + d.k('in') + ' participants) {', { on: 1, now: ['2@prepare'] }],
      ['  work[p.name].orEmpty().forEach { p.' + d.f('exec') + '(it) }', { on: 1, now: ['2@prepare'] }],
      ['  p.' + d.f('exec') + '(' + d.s('"PREPARE TRANSACTION \'${p.gid(txId)}\'"') + ')', { on: 1, now: ['2@prepare'] }],
      ['}  ' + d.c('// an error: roll back all, and stop'), { on: 1, now: ['2@fails'] }],
      ['log.' + d.f('recordCommit') + '(txId)  ' + d.c('// returns when it is on the disk'), { on: 1, now: ['3@line', '5@line'] }],
      [d.k('for') + ' (p ' + d.k('in') + ' participants) {', { on: 1, now: ['4@commit'] }],
      ['  p.' + d.f('exec') + '(' + d.s('"COMMIT PREPARED \'${p.gid(txId)}\'"') + ')', { on: 1, now: ['4@commit'] }],
      ['}', { on: 1, now: ['4@commit'] }]
    ], { on: 1, wait: 0 }, 'short form');
    s += t.duo(C, 116, cw, '1. Prepare', 'Stop if one fails', { on: 2, now: ['2@prepare'], wait: '@prepare' }, '#84749B', { on: 2, wait: '@fails' });
    s += t.duo(C, 228, cw, '2. The line', 'Wait for the disk', { on: 3, now: ['3@line'], wait: '@line' }, NAVY, { on: 3, wait: '@wait' });
    s += t.duo(C, 340, cw, '3. Commit', 'On each database', { on: 4, now: ['4@commit'], wait: '@commit' }, GREEN, { on: 4, wait: '@each' });
    // the two orders
    var row = function (y, name, list, o0) { return part(text(X, y + 32, name, B), KP(o0)) + list.map(function (q, i) { var o = q[2] || o0; return W.block(X + 178 + i * 238, y, 200, 48, q[0], BL[q[1]][0], BL[q[1]][1], o) + (i ? W.ar('M' + (X + 178 + i * 238 - 34) + ',' + (y + 24) + ' h20', [X + 178 + i * 238 - 6, y + 24], o, NAVY, { a: 0, k: .8 }) : ''); }).join(''); };
    s += row(490, 'Right order', [['Line', 'mid', { on: 3, wait: '@line' }], ['First commit', 'ok', { on: 4, wait: '@commit' }], ['Next commit', 'ok', { on: 4, wait: '@each' }]], { on: 3, wait: '@line' }) + part(text(X + 178 + 3 * 238, 522, 'All or none', W.G), KP({ on: 5, wait: '@protects' }));
    s += row(566, 'Wrong order', [['First commit', 'ok'], ['Crash', 'bad'], ['No line', 'bad']], { on: 5, wait: '@must' }) + part(text(X + 178 + 3 * 238, 598, 'Half a payment', W.BAD), KP({ on: 5, wait: '@first' }));
    return { s: s, dy: 2 };
  };

  // step 21: a crash at each place of the way
  S[21] = function () {
    var s = '', ST = [['Prepare', 'wallets', 'prepared', '#6F57A6'], ['Prepare', 'payouts', 'prepared', '#6F57A6'], ['The line', 'in the log', 'log', NAVY], ['Commit', 'wallets', 'committed', OKC], ['Commit', 'payouts', 'committed', OKC]], SW = 200, G = 28, sx = function (i) { return 84 + i * (SW + G); }, CW = 356, cx = function (i) { return 84 + i * 378; };
    ST.forEach(function (q, i) { s += part('<rect class="hl" x="' + (sx(i) - 5) + '" y="99" width="' + (SW + 10) + '" height="84" rx="15"/><rect class="sheet" x="' + sx(i) + '" y="104" width="' + SW + '" height="74" rx="12"/>' + k.known(q[2], sx(i) + 36, 141, 46) + text(sx(i) + 68, 136, q[0], B) + text(sx(i) + 68, 164, q[1], { c: 'k' }), KP({ on: 0, now: i === 2 ? ['2@line', '4@line'] : [] })) + (i ? part('<path class="own" d="M' + (sx(i) - G + 3) + ',141 h' + (G - 8) + '" stroke="#8793AC" stroke-width="3" stroke-linecap="round"/>', KP({ on: 0 })) : ''); });
    // the places of the crash on the way: before the line, after it, between the two commits
    var at = [sx(2) - G / 2, sx(3) - G / 2, sx(4) - G / 2];
    [['Before the line', 2, '@before', 'Empty', 0], ['After the line', 4, '@after', 'txf-1 COMMIT', 1], ['Between the commits', 5, '@between', 'txf-1 COMMIT', 1]].forEach(function (q, i) {
      var x = cx(i), o = { on: q[1], wait: q[2] };
      s += part(k.known('crash', at[i], 212, 46), KP({ on: q[1], now: [], wait: q[2] })) + part('<path class="own" d="M' + at[i] + ',240 V' + 252 + '" stroke="#B4553F" stroke-width="2.600" stroke-dasharray="2 6" stroke-linecap="round"/>', KP(o));
      s += part('<rect class="hl" x="' + (x - 6) + '" y="254" width="' + (CW + 12) + '" height="314" rx="17"/><rect class="sheet" x="' + x + '" y="260" width="' + CW + '" height="302" rx="13"/><path class="own" d="M' + (x + .8) + ',312 v-40 a12,12 0 0 1 12,-11 h' + (CW - 25.6) + ' a12,12 0 0 1 12,11 v40 Z" fill="#F6E9E5"/>' + text(x + 24, 295, q[0], { s: 'font-weight:650;fill:#8E4636' }), KP(Object.assign({ now: [q[1] + q[2]] }, o)));
      s += part(k.known('log', x + 40, 348, 36) + text(x + 70, 356, 'Log', { c: 'k' }), KP(o)) + part(i ? '<text class="mono" x="' + (x + CW - 22) + '" y="355" text-anchor="end" style="font-size:21px;font-weight:700;fill:#2F7D55">txf-1 COMMIT</text>' : text(x + CW - 22, 356, 'Empty', { a: 'end', s: 'font-weight:650' }), KP({ on: q[1], now: [], wait: ['@empty', '@says', '@between+300'][i] }));
    });
    var row = function (i, r, name, v, o, c) { var x = cx(i), y = 406 + r * 52; return part((name ? k.known('database', x + 40, y - 8, 36) + text(x + 70, y, name, { c: 'k' }) : '') + (v ? '<rect class="hl" x="' + (x + 178) + '" y="' + (y - 28) + '" width="166" height="42" rx="8"/>' + text(x + CW - 22, y, v, { a: 'end', s: 'font-weight:650' + (c ? ';fill:' + c : '') }) : ''), KP(o)); };
    [[2, '@before'], [4, '@after'], [5, '@between']].forEach(function (q, i) { s += row(i, 0, 'wallets', '', { on: q[0], wait: q[1] }) + row(i, 1, 'payouts', '', { on: q[0], wait: q[1] }); });
    s += row(0, 0, '', 'Prepared', { on: 2, off: '3@sends', wait: '@database' }, VIO) + row(0, 1, '', 'Prepared', { on: 2, off: '3@sends', wait: '@database' }, VIO) + row(0, 0, '', '$100.00', { on: 3, now: ['3@hundred'], wait: '@sends' }) + row(0, 1, '', '$0.00', { on: 3, wait: '@sends' });
    s += row(1, 0, '', 'Prepared', { on: 4, off: '4@must', wait: '@after' }, VIO) + row(1, 1, '', 'Prepared', { on: 4, off: '4@must', wait: '@after' }, VIO) + row(1, 0, '', '$70.00', { on: 4, now: ['4@commit#2'], wait: '@must' }, OKC) + row(1, 1, '', '$30.00', { on: 4, now: ['4@commit#2'], wait: '@must' }, OKC);
    s += row(2, 0, '', '$70.00', { on: 5, now: ['5@final'], wait: '@wallets' }, OKC) + row(2, 1, '', 'Prepared', { on: 5, off: '6@sends', now: ['5@promise'], wait: '@payouts' }, VIO) + row(2, 1, '', '$30.00', { on: 6, now: ['6@second'], wait: '@sends' }, OKC);
    s += [['Both roll back', { on: 3, now: ['3@roll'], wait: '@roll' }], ['Both commit', { on: 4, now: ['4@both'], wait: '@both' }], ['The second commit', { on: 6, now: ['6@second'], wait: '@second' }]].map(function (q, i) { return part(label(cx(i) + CW / 2, 524, q[0]), q[1]); }).join('');
    s += part(label(640, 330, 'Is this really safe?'), { on: 1, off: '2@before', now: ['1@safe'], wait: '@really' }) + part(label(640, 612, 'At each place: the same end on both sides'), { on: 7, now: ['7@same'], wait: '@same' });
    return { s: s, dy: 2 };
  };
})();
