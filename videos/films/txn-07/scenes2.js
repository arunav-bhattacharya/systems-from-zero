/* Steps 9 to 17: the commands, the code, the crash, the wait, the recovery, where, when, dos and don'ts, the whole picture. */
(function () {
  var k = KIT, S = k.S, t = k.tp, W = k.work, v = k.studio, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E', d = k.tokd;
  var BL = { ok: ['#CFE8DF', '#7FB59B'], bad: ['#F4E2DD', '#CF8F7C'], mid: ['#DCE5F4', '#8DA3C4'], vio: ['#E4D8F5', '#BBA7DB'] };
  var tagR = function (s, y, x, o) { return part(label(0, y, s, null, { right: x }), o); };

  // step 9: two consoles with the real commands and the real output
  S[9] = function () {
    var s = '', X = 80, w = 1120, R = X + w - 20;
    s += t.shell(X, 98, w, 8, 'psql: wallets', [
      ['wallets=# SHOW max_prepared_transactions;', { on: 1, off: '2@starts', wait: 0 }, 0, 0],
      [t.red(' 0'), { on: 1, off: '2@starts', now: ['1@off'], wait: '@default' }, 1, 1],
      ['wallets=# ALTER SYSTEM SET max_prepared_transactions = 10;', { on: 1, off: '2@starts', now: ['1@turns'], wait: '@turns' }, 0, 2],
      ['wallets=# BEGIN;', { on: 2, now: ['2@transaction'], wait: '@starts+420' }, 0, 0],
      ["wallets=*# UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';", { on: 2, now: ['2@takes'], wait: '@takes' }, 0, 1],
      ["wallets=*# PREPARE TRANSACTION 'txf-1@wallets';", { on: 3, now: ['3@prepare'], wait: '@prepare' }, 0, 2],
      ["wallets=# SELECT balance_minor FROM wallets WHERE id = 'w-17';", { on: 4, wait: '@reads' }, 0, 3],
      ['         10000', { on: 4, now: ['4@shows'], wait: '@shows' }, 0, 4],
      ["wallets=# COMMIT PREPARED 'txf-1@wallets';", { on: 6, now: ['6@commit'], wait: '@commit' }, 0, 5],
      ["wallets=# SELECT balance_minor FROM wallets WHERE id = 'w-17';", { on: 6, wait: '@wallet' }, 0, 6],
      ['          7000', { on: 6, now: ['6@seventy'], wait: '@seventy' }, 0, 7]
    ], { on: 0 }, 31);
    s += tagR('Then a restart', 233, R, { on: 1, off: '2@starts', now: [], wait: '@turns' }) + tagR('Name: payment @ database', 233, R, { on: 3, now: ['3@name'], wait: '@name' }) + tagR('In cents: $100.00', 295, R, { on: 4, now: ['4@hundred'], wait: '@one' }) + tagR('$70.00', 385, R, { on: 6, now: ['6@seventy'], wait: '@seventy' });
    s += t.shell(X, 420, w, 5, 'psql: payouts', [
      ["payouts=*# PREPARE TRANSACTION 'txf-1@payouts';", { on: 5, now: ['5@payouts'], wait: '@payouts' }],
      ['payouts=# SELECT gid, database FROM pg_prepared_xacts ORDER BY gid;', { on: 5, now: ['5@view'], wait: '@view' }],
      [' txf-1@payouts | payouts', { on: 5, now: ['5@two'], wait: '@lists' }],
      [' txf-1@wallets | wallets', { on: 5, now: ['5@two'], wait: '@lists+200' }],
      ["payouts=# COMMIT PREPARED 'txf-1@payouts';", { on: 6, now: ['6@each'], wait: '@each' }]
    ], { on: 5, wait: '@does+260' }, 31) + tagR('Two prepared changes', 552, R, { on: 5, now: ['5@prepared'], wait: '@two' });
    s += t.duo(220, 456, 400, 'Phase one', 'PREPARE TRANSACTION', { on: 1, off: '5@does', now: ['1@command', '3@prepare'], wait: '@command' }, '#84749B') + t.duo(660, 456, 400, 'Phase two', 'COMMIT PREPARED', { on: 1, off: '5@does', now: ['1@command'], wait: '@command+250' }, GREEN);
    return { s: s, dy: 2 };
  };

  // step 10: the order in the code
  S[10] = function () {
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
    s += t.duo(C, 116, cw, '1. Prepare', 'Stop if\u00a0 one fails', { on: 2, now: ['2@prepare'], wait: '@prepare' }, '#84749B', { on: 2, wait: '@fails' });
    s += t.duo(C, 228, cw, '2. The line', 'Wait for the disk', { on: 3, now: ['3@line'], wait: '@line' }, NAVY, { on: 3, wait: '@wait' });
    s += t.duo(C, 340, cw, '3. Commit', 'On each database', { on: 4, now: ['4@commit'], wait: '@commit' }, GREEN, { on: 4, wait: '@each' });
    // the two orders
    var row = function (y, name, list, o0) { return part(text(X, y + 32, name, B), KP(o0)) + list.map(function (q, i) { var o = q[2] || o0; return W.block(X + 178 + i * 238, y, 200, 48, q[0], BL[q[1]][0], BL[q[1]][1], o) + (i ? W.ar('M' + (X + 178 + i * 238 - 34) + ',' + (y + 24) + ' h20', [X + 178 + i * 238 - 6, y + 24], o, NAVY, { a: 0, k: .8 }) : ''); }).join(''); };
    s += row(490, 'Right order', [['Line', 'mid', { on: 3, wait: '@line' }], ['First commit', 'ok', { on: 4, wait: '@commit' }], ['Next commit', 'ok', { on: 4, wait: '@each' }]], { on: 3, wait: '@line' }) + part(text(X + 178 + 3 * 238, 522, 'All or none', W.G), KP({ on: 5, wait: '@protects' }));
    s += row(566, 'Wrong order', [['First commit', 'ok'], ['Crash', 'bad'], ['No line', 'bad']], { on: 5, wait: '@must' }) + part(text(X + 178 + 3 * 238, 598, 'Half a payment', W.BAD), KP({ on: 5, wait: '@first' }));
    return { s: s, dy: 2 };
  };

  // step 11: the coordinator stops
  S[11] = function () {
    var A = t.pair('p11', { nw: ['3@wallets'] }), s = '', V = function () { A.set({ w: 'violet', c: 'violet' }); }, i, go = {};
    s += t.coord({ on: 0, off: '1@stops', now: ['1@coordinator'] }) + part('<rect x="480" y="108" width="320" height="78" rx="14" fill="#EEF1F6" stroke="#C3CAD8" stroke-width="1.6" stroke-dasharray="8 6"/>' + text(550, 142, 'Coordinator', { s: 'font-weight:650;fill:#8792A8' }) + text(550, 170, 'Stopped', W.BAD) + k.xmark(518, 147), KP({ on: 1, wait: '@stops' })) + A.s;
    s += t.log({ on: 0, now: ['1@line', '4@log'] }, { on: 1, now: ['1@line', '4@commit'], wait: '@writes' });
    s += t.yes('w', { on: 0, now: ['2@yes'] }) + t.yes('c', { on: 0, now: ['2@yes', '3@payouts'] }) + t.back('w', { on: 0 }) + t.back('c', { on: 0 });
    s += t.out('w', { on: 2, wait: '@commit' }, '#A06353', { dash: 1 }) + t.out('c', { on: 2, wait: '@commit' }, '#A06353', { dash: 1 }) + t.tagL('No commit', { on: 2, now: ['2@arrive'], wait: '@commit' }) + t.tagR('No commit', { on: 2, now: ['2@arrive'], wait: '@commit' });
    s += t.sees('w', 'Others read $100.00', { on: 0 }) + t.sees('c', 'Others read $0.00', { on: 0 }) + t.locked('w', { on: 0, now: ['5@lock'] }) + t.locked('c', { on: 0 });
    s += W.no(316, 163, { on: 2, wait: '@arrive' }) + W.no(964, 163, { on: 2, wait: '@arrive' }) + t.duo(456, 358, 368, 'It cannot commit', 'Did payouts say yes?', { on: 3, now: ['3@commit'], wait: '@commit' }, RED, { on: 3, wait: '@know' });
    s += t.duo(456, 464, 368, 'It cannot roll back', 'The log can say commit', { on: 4, now: ['4@roll'], wait: '@roll' }, RED, { on: 4, wait: '@log' });
    s += part(label(640, 602, 'In doubt: it waits with its lock'), { on: 5, now: ['5@doubt'], wait: '@waits' });
    for (i = 0; i < 6; i++) go[i] = V;
    return { s: s, go: go };
  };

  // step 12: the next payment waits
  S[12] = function () {
    var s = '', X = 80, w = 1120, BX = 846, BW = 330;
    s += t.duo(X, 104, 350, 'The same customer', 'A coffee: $5.00', { on: 1, now: ['1@customer'], wait: '@same' }, NAVY, { on: 1, wait: '@coffee' });
    s += part('<rect class="hl" x="446" y="98" width="362" height="106" rx="13"/><rect class="sheet" x="452" y="104" width="350" height="94" rx="10"/><path d="M452,114 v74" stroke="#84749B" stroke-width="4" stroke-linecap="round"/>' + text(476, 143, 'Her row in wallets', B) + t.lock(486, 170) + text(508, 177, 'Locked by the lunch', { c: 'k' }), KP({ on: 1, now: ['1@lock', '2@row'], wait: 0 }));
    // the wait: a bar that fills until the limit
    s += part('<rect class="hl" x="818" y="98" width="388" height="106" rx="13"/><rect class="sheet" x="824" y="104" width="376" height="94" rx="10"/>' + text(BX + BW, 143, 'Limit: 10 s', { a: 'end', c: 'k' }) + '<rect x="' + BX + '" y="160" width="' + BW + '" height="18" rx="9" fill="#E3E9F4"/><rect id="s12b" x="' + BX + '" y="160" width="' + BW + '" height="18" rx="9" fill="#4680DB" style="transform-box:fill-box;transform-origin:0 50%"/>', KP({ on: 2, now: ['2@waits', '3@ten'], wait: '@needs' })) + part(text(BX, 143, 'It waits', B), KP({ on: 2, off: '3@stops', wait: '@needs' })) + part(text(BX, 143, 'It failed', W.BAD), KP({ on: 3, wait: '@stops' }));
    s += t.shell(X, 222, w, 4, 'psql: wallets', [
      ["wallets=# SET lock_timeout = '10s';", { on: 1, wait: 0 }],
      ["wallets=# UPDATE wallets SET balance_minor = balance_minor - 500 WHERE id = 'w-17';", { on: 2, now: ['2@payment'], wait: '@payment' }],
      [t.red('ERROR:  canceling statement due to lock timeout'), { on: 3, now: ['3@error'], wait: '@error' }, 1],
      ['Time: 10005.320 ms (00:10.005)', { on: 3, wait: '@error+400' }]
    ], { on: 1, wait: 0 }, 33);
    s += t.shell(X, 432, 740, 3, 'psql, after a restart', [
      ['wallets=# SELECT gid, database FROM pg_prepared_xacts;', { on: 4, wait: '@restart' }],
      [' txf-1@payouts | payouts', { on: 4, now: ['4@prepared'], wait: '@prepared' }],
      [' txf-1@wallets | wallets', { on: 4, now: ['4@prepared'], wait: '@prepared+200' }]
    ], { on: 4, wait: '@restart' }, 33);
    s += t.duo(844, 432, 356, 'Still there', 'With their locks', { on: 4, now: ['4@stay'], wait: '@not' }, RED, { on: 4, wait: '@locks' });
    s += t.duo(844, 542, 356, 'One stopped program', 'It blocks other payments', { on: 5, now: ['5@stopped'], wait: '@stopped' }, RED, { on: 5, wait: '@blocks' }) + part(label(0, 624, 'Only its log shows the right end', null, { left: X }), { on: 5, now: ['5@log'], wait: '@log' });
    var bar = function (mv, a, z, at, ms) { var e = k.el('s12b'), D = (at + ms) * k.RATE; e.animate([{ transform: 'scaleX(' + (mv ? a : z) + ')', offset: 0 }, { transform: 'scaleX(' + (mv ? a : z) + ')', offset: at / (at + ms) }, { transform: 'scaleX(' + z + ')', offset: 1 }], { duration: mv ? D : 1, fill: 'forwards' }); };
    return { s: s, dy: 2, go: { 0: function () { bar(false, 0, .001, 1, 1); }, 1: function () { bar(false, 0, .001, 1, 1); }, 2: function (mv) { bar(mv, .001, .5, L(2, '@needs', 0) + 1, 2300); }, 3: function (mv) { bar(mv, .5, 1, 1, Math.max(600, L(3, '@error', 100))); }, 4: function () { bar(false, 1, 1, 1, 1); }, 5: function () { bar(false, 1, 1, 1, 1); } } };
  };

  // step 13: the recovery, four questions
  S[13] = function () {
    var s = '', X = 80, w = 500, R = 610, rw = 590, Q = [['What does the log say?', 'Commit', 1, '@log', 2, '@commit'], ['What do the databases do?', 'Both finish their change', 3, '@sends', 3, '@finishes'], ['Where is the money now?', 'Café: $30.00. Wallet: $70.00', 4, '@café', 4, '@seventy'], ['And with no line in the log?', 'Roll back. Wallet: $100.00', 5, '@without', 5, '@keeps']];
    Q[2][3] = '@has';
    s += part('<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="520" rx="14"/>' + Q.map(function (q, i) { return i ? '<path class="rule" d="M' + (X + 24) + ',' + (104 + i * 130) + ' H' + (X + w - 24) + '"/>' : ''; }).join(''), { on: 0, cls: 'keep' });
    Q.forEach(function (q, i) {
      var y = 104 + i * 130;
      s += part('<rect class="hl" x="' + (X + 10) + '" y="' + (y + 10) + '" width="' + (w - 20) + '" height="110" rx="12"/>' + text(X + 78, y + 56, q[0], B), KP({ on: 0, now: [q[2] + q[3]] })) + t.num(X + 42, y + 48, i + 1, { on: 0 });
      s += part(text(X + 78, y + 94, q[1], i === 3 ? {} : W.G), KP({ on: q[4], wait: q[5] })) + W.ok(X + w - 40, y + 86, { on: q[4], wait: q[5] });
    });
    s += W.paper(R, 104, rw, 104, 'Log of the coordinator', NAVY, { on: 1, now: ['1@log'], wait: '@coordinator' }) + part(k.hi(R + 14, 182, rw - 28) + k.mono(R + 30, 190, 'txf-1 COMMIT'), { on: 2, now: ['2@line'], wait: '@line', cls: 'code' });
    s += part('<rect class="hl" x="' + (R - 6) + '" y="232" width="' + (rw + 12) + '" height="98" rx="20"/><rect class="sheet" x="' + R + '" y="238" width="' + rw + '" height="86" rx="14"/>' + k.icon('serve', R + 42, 281, 1.5) + text(R + 78, 274, 'Coordinator', B) + text(R + 78, 305, 'It runs again', W.G), KP({ on: 1, off: 3, now: ['1@again'], wait: 0 }));
    s += t.shell(R, 226, rw, 4, 'psql', [["payouts=# COMMIT PREPARED 'txf-1@payouts';", { on: 3, now: ['3@commit'], wait: '@commit' }], ["wallets=# COMMIT PREPARED 'txf-1@wallets';", { on: 3, now: ['3@commit'], wait: '@commit+250' }], [' m-cafe | 3000', { on: 4, now: ['4@thirty'], wait: '@thirty' }], [' w-17   | 7000', { on: 4, now: ['4@seventy'], wait: '@seventy' }]], { on: 3, wait: 0 }, 32);
    s += tagR('Rows free', 392, R + rw - 18, { on: 4, now: ['4@locks'], wait: '@locks' });
    s += W.issue(R, 432, rw, 134, 'Payment failed, but $30 is gone', 212, { on: 6, off: '6@closes', wait: 0 }, { repo: 'wallet-app / payments', by: 'by the support team' }) + W.issue(R, 432, rw, 134, 'Payment failed, but $30 is gone', 212, { on: 6, now: ['6@closes'], wait: '@closes' }, { repo: 'wallet-app / payments', by: 'closed by Max', state: 'closed' });
    s += W.approved(R + 6, 592, 'New code merged', { on: 6, wait: '@merges' }) + W.approved(R + 270, 592, 'First customer: $30.00 back', { on: 6, wait: '@money' });
    return { s: s, dy: 2 };
  };

  // step 14: where a developer meets it
  S[14] = function () {
    var s = '', X = 80, w = 560, R = 664, rw = 536, M = 360;
    s += t.file(X, 104, w, 'Coordinator.kt', [[d.c('// prepare on each database'), {}], ['log.' + d.f('recordCommit') + '(txId)', {}], [d.c('// commit on each database'), {}]], { on: 0, off: '2@java' });
    s += part(label(M, 330, 'By hand: not often'), { on: 1, off: '2@java', now: ['1@hand'], wait: '@often' });
    s += W.win(X, 104, w, 520, 'Java service', 'code', { on: 2, now: ['2@java'], wait: '@java' });
    s += W.block(M - 150, 200, 300, 84, 'Transaction manager', BL.mid[0], BL.mid[1], { on: 2, now: ['2@transaction'], wait: '@library' }) + part(k.note(M, 318, 'A library: it does the job of the coordinator', 'middle'), KP({ on: 2, wait: '@job' }));
    [['bill', 210, 'Database', '@database', 'M300,340 C296,404 214,390 211,444'], ['mail', 510, 'Message queue', '@message', 'M420,340 C424,404 506,390 509,444']].forEach(function (q, i) { s += part((i ? queue(q[1], 512) : k.dev('bill', q[1], 512, 1.1)) + label(q[1], 588, q[2]), { on: 3, now: ['3' + q[3]], wait: q[3] }) + W.ar(q[4], [q[1], 456], { on: 3, wait: q[3] }, NAVY, { a: 90 }); });
    s += part(label(M, 420, 'XA'), { on: 3, now: ['3@standard'], wait: '@standard' }) + part(label(M - 14, 512, 'One order'), { on: 3, now: ['3@order'], wait: '@agree' });
    s += t.shell(R, 104, rw, 2, 'psql', [['=# SHOW max_prepared_transactions;', { on: 4, wait: 0 }], [' 0', { on: 4, now: ['4@zero'], wait: '@zero' }]], { on: 4, wait: 0 }, 40) + tagR('Zero: it cannot prepare', 214, R + rw - 46, { on: 4, now: ['4@no'], wait: '@zero' });
    s += W.win(R, 270, rw, 354, 'One database on many machines', 'data', { on: 5, now: ['5@databases'], wait: 0 });
    [R + 106, R + 268, R + 430].forEach(function (x, i) { s += part(k.dev('serve', x, 408, 1.1) + label(x, 486, 'Machine ' + (i + 1)), { on: 5, now: ['5@machines'], wait: L(5, '@many', -200) + i * 160 }); if (i) s += W.ar('M' + (x - 98) + ',408 h32', [x - 64, 408], { on: 5, wait: '@run' }, NAVY, { a: 0, k: .9 }); });
    s += part(label(R + 268, 572, 'Two-phase commit inside'), { on: 5, now: ['5@inside'], wait: '@run' });
    return { s: s, dy: 2 };
  };
  // a message queue: a pipe with three messages
  function queue(x, y) { return '<g transform="translate(' + x + ' ' + y + ')" filter="url(#lift)"><rect x="-62" y="-30" width="124" height="60" rx="12" fill="#fff" stroke="#AEB8CB" stroke-width="1.5"/>' + [-38, 0, 38].map(function (a) { return '<rect x="' + (a - 14) + '" y="-15" width="28" height="30" rx="5" fill="#E4D8F5" stroke="#84749B" stroke-width="1.6"/><path d="M' + (a - 8) + ',-6 h16 M' + (a - 8) + ',2 h16" stroke="#84749B" stroke-width="2" stroke-linecap="round"/>'; }).join('') + '</g>'; }

  // step 15: three questions
  S[15] = function () {
    var s = '', Y = [104, 262, 420], H = [140, 140, 214], Q = [['Is all the data in one database?', '', '2@one'], ['Can each side prepare?', 'All must commit, or none', '3@prepare'], ['Is one side a web service?', 'Most have no prepare command', '4@web']], A = 660, aw = 540;
    Q.forEach(function (q, i) {
      s += part('<rect class="sheet" x="80" y="' + Y[i] + '" width="1120" height="' + H[i] + '" rx="14"/>', { on: 1, cls: 'keep', wait: '@three' }) + t.num(116, Y[i] + 62, i + 1, { on: 1, wait: '@three' });
      s += part('<rect class="hl" x="144" y="' + (Y[i] + 14) + '" width="440" height="106" rx="12"/>' + text(158, Y[i] + (q[1] ? 58 : 70), q[0], B), KP({ on: 1, now: [q[2]], wait: '@questions' })) + (q[1] ? part(text(158, Y[i] + 92, q[1], { c: 'k' }), KP({ on: i + 2, wait: i === 1 ? '@must' : '@most' })) : '');
    });
    var ans = function (i, a, b, n, w1, w2, c) { return W.ar('M592,' + (Y[i] + 70) + ' H630', [642, Y[i] + 70], { on: n, wait: w1 }, NAVY, { a: 0 }) + t.duo(A, Y[i] + 23, aw - 22, a, b, { on: n, now: [n + w1], wait: w1 }, c, { on: n, wait: w2 }); };
    s += ans(0, 'One normal transaction', 'BEGIN and COMMIT are enough', 2, '@normal', '@enough', GREEN) + ans(1, 'Two-phase commit', 'All or none. The rows stay locked', 3, '@use', '@commit#2', GREEN) + ans(2, 'A saga', 'Each step commits alone', 5, '@saga', '@each', GREEN);
    // the small example of a saga
    [['Wallet −$30', 'ok', 190, '@commits'], ['Café: fails', 'bad', 190, '@refund'], ['Refund +$30', 'ok', 190, '@repairs']].forEach(function (q, i) { var x = 158 + i * 232; s += W.block(x, 566, q[2], 48, q[0], BL[q[1]][0], BL[q[1]][1], { on: 5, now: [], wait: q[3] }) + (i ? W.ar('M' + (x - 38) + ',590 h20', [x - 8, 590], { on: 5, wait: q[3] }, NAVY, { a: 0, k: .8 }) : ''); });
    s += part(label(0, 590, 'Short locks', null, { left: 846 }), { on: 6, now: ['6@locks'], wait: '@locks' }) + part(label(0, 590, 'Half done', null, { left: 1040 }), { on: 6, now: ['6@half'], wait: '@half' });
    return { s: s, dy: 2 };
  };

  // step 16: dos and don'ts
  S[16] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: on === 1 ? '@rules' : 0 }, c = good ? ['#DCEFE4', '#2F6B49', GREEN] : ['#F4E2DD', '#8E4636', RED];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 58, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 98, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Keep the log on a disk that stays', 'Without it, nobody knows the decision', 2, '@keep', '@without'], ['Alarm: prepared for over 1 minute', 'It holds a lock', 3, '@alarm', '@holds'], ['Let the coordinator read its log', 'Before it takes new work', 4, '@read', '@before']]);
    col(652, 'Do not', 0, 5, [['Roll back by hand at once', 'Read the log first', 5, '@roll', '@before'], ['Call a slow service in between', 'The rows stay locked', 6, '@call', '@rows'], ['Use it inside one database', 'One normal transaction is enough', 7, '@use', '@normal']]);
    return { s: s, dy: 2 };
  };

  // step 17: the whole way, and the query
  S[17] = function () {
    var A = t.pair('p17'), s = '';
    s += t.coord({ on: 0 }) + A.s + t.log({ on: 0, now: ['3@log'] }, { on: 3, now: ['3@line'], wait: '@line' }) + part(text(512, 310, 'Empty', { c: 'k' }), KP({ on: 0, off: '3@line' }));
    s += t.out('w', { on: 2, off: '4@commits', wait: '@prepares' }, NAVY) + t.out('c', { on: 2, off: '4@commits', wait: '@prepares' }, NAVY) + t.tagL('1. Prepare', { on: 2, off: '4@commits', now: ['2@prepares'], wait: '@prepares' }) + t.tagR('1. Prepare', { on: 2, off: '4@commits', now: ['2@prepares'], wait: '@prepares' });
    s += t.back('w', { on: 2, off: '4@commits', wait: '@answers' }) + t.back('c', { on: 2, off: '4@commits', wait: '@answers' }) + t.yes('w', { on: 2, off: '4@commits', now: ['2@yes'], wait: '@yes' }) + t.yes('c', { on: 2, off: '4@commits', now: ['2@yes'], wait: '@yes' });
    s += part(label(640, 372, '2. One line decides'), { on: 3, now: ['3@decides'], wait: '@line' });
    s += t.out('w', { on: 4, wait: '@commits' }, GREEN) + t.out('c', { on: 4, wait: '@commits' }, GREEN) + t.tagL('3. Commit', { on: 4, now: ['4@commits'], wait: '@commits' }) + t.tagR('3. Commit', { on: 4, now: ['4@commits'], wait: '@commits' });
    s += t.sees('w', '$100.00', { on: 0, off: '4@complete' }, B) + t.sees('c', '$0.00', { on: 0, off: '4@complete' }, B) + t.sees('w', '$70.00', { on: 4, wait: '@complete' }, W.G) + t.sees('c', '$30.00', { on: 4, wait: '@complete' }, W.G);
    s += part(label(640, 432, 'Your turn: ask your own database'), { on: 5, now: ['5@open'], wait: '@open' }) + W.chip(420, 478, 440, 'SELECT * FROM pg_prepared_xacts;', { on: 5, now: ['5@query'], wait: '@prepared' });
    s += t.duo(430, 512, 196, 'Empty?', 'All good', { on: 6, now: ['6@empty'], wait: '@empty' }, GREEN, { on: 6, wait: '@good' }) + t.duo(642, 512, 208, 'An old one?', 'Read its log', { on: 6, now: ['6@old'], wait: '@old' }, RED, { on: 6, wait: '@read' });
    var go = {}, VV = { w: 'violet', c: 'violet' }, MM = { w: 'mint', c: 'mint' };
    go[0] = go[1] = function () { A.set({}); }; go[2] = function (mv) { A.set(VV); A.drop(mv, 'w', L(2, '@prepares', 100), 'violet'); A.drop(mv, 'c', L(2, '@prepares', -80), 'violet'); }; go[3] = function () { A.set(VV); };
    go[4] = function (mv) { A.set(MM); A.to(mv, 'w', 'violet', 'mint', L(4, '@commits', -200)); A.to(mv, 'c', 'violet', 'mint', L(4, '@commits', -380)); }; go[5] = go[6] = function () { A.set(MM); };
    return { s: s, go: go };
  };
})();
