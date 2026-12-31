/* Steps 22 to 29: the coordinator stops, the next payment waits, the log ends the doubt, the map of all parts, where, when, dos and don'ts, the café again. */
(function () {
  var k = KIT, S = k.S, t = k.tp, bw = t.w, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E', VIO = '#6F57A6', OKC = '#2F7D55', d = k.tokd;
  var BL = { ok: ['#CFE8DF', '#7FB59B'], bad: ['#F4E2DD', '#CF8F7C'], mid: ['#DCE5F4', '#8DA3C4'], vio: ['#E4D8F5', '#BBA7DB'] };
  var tagR = function (s, y, x, o) { return part(label(0, y, s, null, { right: x }), o); };

  // step 22: the coordinator stops after its line
  S[22] = function () {
    var s = '';
    ['w', 'c'].forEach(function (q) { s += bw.server(q, { on: 0 }) + bw.amount(q, q === 'w' ? '$100.00' : '$0.00', { on: 0 }) + bw.locked(q, { on: 0, now: ['5@lock'] }) + bw.line(q, 0, q === 'w' ? 'w-17   -30.00' : 'm-cafe +30.00', { on: 0 }) + bw.line(q, 1, 'prepared txf-1', { on: 0, now: ['2@yes'] }, 'p') + bw.pill(q, 'prepared', { on: 0, off: '5@doubt' }) + bw.pill(q, 'prepared', { on: 5, wait: '@doubt' }, 'In doubt') + bw.back(q, { on: 0 }) + bw.answer(q, 'Yes', { on: 0, now: q === 'c' ? ['2@yes', '3@payouts'] : ['2@yes'] }) + bw.out(q, { on: 2, wait: '@commit' }, '#A06353', { dash: 1 }) + bw.says(q, 'No commit', { on: 2, now: ['2@arrive'], wait: '@commit' }) + W.no(q === 'w' ? 352 : 928, 145, { on: 2, wait: '@arrive' }); });
    s += bw.co({ on: 0, off: '1@stops', now: ['1@coordinator'] }, 'Coordinator', 'Payment service') + bw.co({ on: 1, wait: '@stops' }, 'Coordinator', 'Stopped', 'dead') + bw.clog({ on: 0, now: ['1@line', '4@log'] }) + bw.cline('Empty', { on: 0, off: '1@writes' }, { c: 'k' }) + bw.cline('txf-1 COMMIT', { on: 1, now: ['1@line', '4@commit'], wait: '@writes' });
    s += t.duo(474, 336, 332, 'Wallets cannot commit', 'Did payouts say yes?', { on: 3, now: ['3@commit'], wait: '@commit' }, RED, { on: 3, wait: '@know' }) + t.duo(474, 446, 332, 'It cannot roll back', 'The log can say commit', { on: 4, now: ['4@roll'], wait: '@roll' }, RED, { on: 4, wait: '@log' });
    s += part(label(640, 586, 'In doubt, with its lock'), { on: 5, now: ['5@doubt'], wait: '@waits' });
    return { s: s };
  };

  // step 23: the next payment waits
  S[23] = function () {
    var s = '', X = 80, w = 1120, BX = 846, BW = 330;
    s += t.duo(X, 104, 350, 'The same customer', 'A coffee: $5.00', { on: 1, now: ['1@customer'], wait: '@same' }, NAVY, { on: 1, wait: '@coffee' });
    s += part('<rect class="hl" x="446" y="98" width="362" height="106" rx="13"/><rect class="sheet" x="452" y="104" width="350" height="94" rx="10"/><path d="M452,114 v74" stroke="#84749B" stroke-width="4" stroke-linecap="round"/>' + text(476, 143, 'Her row in wallets', B) + t.lock(487, 170, 0, VIO) + text(508, 177, 'Locked by the lunch', { c: 'k' }), KP({ on: 1, now: ['1@lock', '2@row'], wait: 0 }));
    // the wait: a bar that fills until the limit
    s += part('<rect class="hl" x="818" y="98" width="388" height="106" rx="13"/><rect class="sheet" x="824" y="104" width="376" height="94" rx="10"/>' + text(BX + BW, 143, 'Limit: 10 s', { a: 'end', c: 'k' }) + '<rect x="' + BX + '" y="160" width="' + BW + '" height="18" rx="9" fill="#E3E9F4"/><rect id="s12b" x="' + BX + '" y="160" width="' + BW + '" height="18" rx="9" fill="#4680DB" style="transform-box:fill-box;transform-origin:0 50%"/>', KP({ on: 2, now: ['2@waits', '3@ten'], wait: '@needs' })) + part(text(BX, 143, 'It waits', B), KP({ on: 2, off: '3@stops', wait: '@needs' })) + part(text(BX, 143, 'It failed', W.BAD), KP({ on: 3, wait: '@stops' }));
    s += t.con(X, 222, w, 4, 'Console: wallets', [
      ["wallets=# SET lock_timeout = '10s';", { on: 1, now: ['3@limit'], wait: 0 }],
      ["wallets=# UPDATE wallets SET balance_minor = balance_minor - 500 WHERE id = 'w-17';", { on: 2, now: ['2@payment'], wait: '@payment' }],
      ['ERROR:  canceling statement due to lock timeout', { on: 3, now: ['3@error'], wait: '@error' }, 1],
      ['CONTEXT:  while updating tuple (0,1) in relation "wallets"', { on: 3, wait: '@error+400' }]
    ], { on: 1, wait: 0 }, 32);
    s += t.con(X, 432, 740, 5, 'Console, after a restart', [
      ['wallets=# SELECT gid, database FROM pg_prepared_xacts;', { on: 4, wait: '@restart' }],
      ['      gid      | database', { on: 4, wait: '@prepared' }], ['---------------+----------', { on: 4, wait: '@prepared' }],
      [' txf-1@wallets | wallets', { on: 4, now: ['4@prepared'], wait: '@prepared' }],
      [' txf-1@payouts | payouts', { on: 4, now: ['4@prepared'], wait: '@prepared' }]
    ], { on: 4, wait: '@restart' }, 27);
    s += t.duo(844, 432, 356, 'Still there', 'With their locks', { on: 4, off: '5@stopped', now: ['4@stay'], wait: '@not' }, RED, { on: 4, off: '5@stopped', wait: '@locks' });
    s += t.duo(844, 432, 356, 'One stopped program', 'It blocks other payments', { on: 5, now: ['5@stopped'], wait: '@stopped' }, RED, { on: 5, wait: '@blocks' }) + part(label(0, 562, 'Only its log shows the end', null, { left: 844 }), { on: 5, now: ['5@log'], wait: '@log' });
    var bar = function (mv, a, z, at, ms) { var e = k.el('s12b'), D = (at + ms) * k.RATE; e.animate([{ transform: 'scaleX(' + (mv ? a : z) + ')', offset: 0 }, { transform: 'scaleX(' + (mv ? a : z) + ')', offset: at / (at + ms) }, { transform: 'scaleX(' + z + ')', offset: 1 }], { duration: mv ? D : 1, fill: 'forwards' }); };
    return { s: s, dy: 2, go: { 0: function () { bar(false, 0, .001, 1, 1); }, 1: function () { bar(false, 0, .001, 1, 1); }, 2: function (mv) { bar(mv, .001, .5, L(2, '@needs', 0) + 1, 2300); }, 3: function (mv) { bar(mv, .5, 1, 1, Math.max(600, L(3, '@error', 100))); }, 4: function () { bar(false, 1, 1, 1, 1); }, 5: function () { bar(false, 1, 1, 1, 1); } } };
  };

  // step 24: the recovery, four questions
  S[24] = function () {
    var s = '', X = 80, w = 500, R = 610, rw = 590, Q = [['What does the log say?', 'Commit', 1, '@log', 2, '@commit'], ['What do the databases do?', 'Both finish their change', 3, '@sends', 3, '@finishes'], ['Where is the money now?', 'Café: $30.00. Wallet: $70.00', 4, '@café', 4, '@seventy'], ['And with no line in the log?', 'Roll back. Wallet: $100.00', 5, '@without', 5, '@keeps']];
    Q[2][3] = '@has';
    s += part('<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="520" rx="14"/>' + Q.map(function (q, i) { return i ? '<path class="rule" d="M' + (X + 24) + ',' + (104 + i * 130) + ' H' + (X + w - 24) + '"/>' : ''; }).join(''), { on: 0, cls: 'keep' });
    Q.forEach(function (q, i) {
      var y = 104 + i * 130;
      s += part('<rect class="hl" x="' + (X + 10) + '" y="' + (y + 10) + '" width="' + (w - 20) + '" height="110" rx="12"/>' + text(X + 78, y + 56, q[0], B), KP({ on: 0, now: [q[2] + q[3]] })) + t.num(X + 42, y + 48, i + 1, { on: 0 });
      s += part(text(X + 78, y + 94, q[1], i === 3 ? {} : W.G), KP({ on: q[4], wait: q[5] })) + W.ok(X + w - 40, y + 86, { on: q[4], wait: q[5] });
    });
    s += W.paper(R, 104, rw, 114, 'Log of the coordinator', NAVY, { on: 1, now: ['1@log'], wait: '@coordinator' }) + part(k.hi(R + 14, 191, rw - 28) + k.mono(R + 30, 198, 'txf-1 COMMIT'), { on: 1, now: ['2@line'], wait: '@log', cls: 'code' });
    s += part('<rect class="hl" x="' + (R - 6) + '" y="232" width="' + (rw + 12) + '" height="98" rx="20"/><rect class="sheet" x="' + R + '" y="238" width="' + rw + '" height="86" rx="14"/>' + k.known('coordinator', R + 44, 281, 54) + text(R + 86, 274, 'Coordinator', B) + text(R + 86, 305, 'It runs again', W.G), KP({ on: 1, off: 3, now: ['1@again'], wait: 0 }));
    // it asks each database for its prepared changes: the same list as before
    s += t.con(R, 340, rw, 6, 'What is still prepared?', ['wallets=# SELECT gid, database', 'wallets-#   FROM pg_prepared_xacts;', '      gid      | database', '---------------+----------', ' txf-1@wallets | wallets', ' txf-1@payouts | payouts'].map(function (l, i) { return [l, { on: 1, off: 3, now: i > 3 ? ['1@prepared', '2@payment'] : [], wait: i < 2 ? '@asks' : '@asks+400' }]; }), { on: 1, off: 3, wait: '@asks' }, 27);
    s += t.con(R, 226, rw, 4, 'Each database finishes', [["wallets=# COMMIT PREPARED 'txf-1@wallets';", { on: 3, now: ['3@commit'], wait: '@commit' }], ['COMMIT PREPARED', { on: 3, wait: '@each' }], ["payouts=# COMMIT PREPARED 'txf-1@payouts';", { on: 3, now: ['3@commit'], wait: '@commit+250' }], ['COMMIT PREPARED', { on: 3, wait: '@each+250' }]], { on: 3, wait: 620 }, 29);
    s += t.duo(R, 424, 285, 'Café: $30.00', 'All of the lunch', { on: 4, off: 6, now: ['4@thirty'], wait: '@thirty' }, GREEN) + t.duo(R + 305, 424, 285, 'Wallet: $70.00', 'One time $30.00', { on: 4, off: 6, now: ['4@seventy'], wait: '@seventy' }, GREEN) + part(label(R + rw / 2, 560, 'Both rows are free'), { on: 4, off: 6, now: ['4@locks'], wait: '@locks' });
    s += W.issue(R, 432, rw, 134, 'Payment failed, but $30 is gone', 212, { on: 6, off: '6@closes', wait: 0 }, { repo: 'town-wallet / payments', by: 'by the support team' }) + W.issue(R, 432, rw, 134, 'Payment failed, but $30 is gone', 212, { on: 6, now: ['6@closes'], wait: '@closes' }, { repo: 'town-wallet / payments', by: 'closed by Max', state: 'closed' });
    s += W.approved(R + 6, 592, 'New code merged', { on: 6, wait: '@merges' }) + W.approved(R + 270, 592, 'First customer: $30.00 back', { on: 6, wait: '@money' });
    return { s: s, dy: 2 };
  };

  // step 25: all parts in one picture, three fields
  S[25] = function () {
    var s = '', X = 84, w = 1112, C = { w: 400, m: 690, c: 980 }, F = [['Promise', 196, 168, '#F3EEFA', '#8E77BF', '1@promise', '2@promise'], ['Decide', 376, 104, '#E9EFFB', '#7C97CC', '1@decide', '3@decide'], ['Finish', 492, 136, '#E6F3EB', '#79AF8E', '1@finish', '4@finish']];
    F.forEach(function (f, i) { s += part('<rect class="hl" x="' + (X - 6) + '" y="' + (f[1] - 6) + '" width="' + (w + 12) + '" height="' + (f[2] + 12) + '" rx="20"/><rect class="own" x="' + X + '" y="' + f[1] + '" width="' + w + '" height="' + f[2] + '" rx="15" fill="' + f[3] + '" stroke="' + f[4] + '" stroke-width="1.8"/>', KP({ on: 1, now: [f[6]], wait: '@fields' })) + t.num(X + 42, f[1] + f[2] / 2, i + 1, { on: 1, wait: '@fields' }) + part(text(X + 72, f[1] + f[2] / 2 + 10, f[0], { s: 'font-size:28px;font-weight:650' }), KP({ on: 1, now: [], wait: f[5].slice(1) })); });
    [['database', C.w, 'wallets'], ['coordinator', C.m, 'Coordinator'], ['database', C.c, 'payouts']].forEach(function (q) { s += part(k.known(q[0], q[1] - 64, 146, 60) + text(q[1] - 24, 155, q[2], { s: 'font-size:26px;font-weight:650' }), KP({ on: 0 })); });
    ['w', 'c'].forEach(function (q) {
      var x = C[q], o = q === 'w' ? -1 : 1;
      s += part(t.lock(x - 78, 236, 0, VIO, 1.7), KP({ on: 2, wait: '@locks' })) + part(text(x - 38, 244, 'Row locked'), KP({ on: 2, wait: '@locks' })) + part(k.known('wal', x - 78, 288, 42) + text(x - 38, 296, 'Change in the log'), KP({ on: 2, wait: '@writes' }));
      s += W.ar(q === 'w' ? 'M612,232 H574' : 'M768,232 H806', [q === 'w' ? 562 : 818, 232], { on: 2, wait: '@each' }, NAVY, { a: q === 'w' ? 180 : 0 }) + W.ar(q === 'w' ? 'M540,336 H640' : 'M840,336 H740', [q === 'w' ? 652 : 728, 336], { on: 2, wait: '@answers' }, GREEN, { a: q === 'w' ? 0 : 180 });
      s += W.ar(q === 'w' ? 'M612,560 H540' : 'M768,560 H840', [q === 'w' ? 528 : 852, 560], { on: 4, wait: '@commits' }, NAVY, { a: q === 'w' ? 180 : 0 });
      s += part(text(x - 78, 548, q === 'w' ? '$70.00' : '$30.00', { s: 'font-size:30px;font-weight:650;fill:' + OKC }), KP({ on: 4, wait: '@shows' })) + part(t.lock(x - 66, 590, 1, OKC, 1.4) + text(x - 42, 597, 'Row free', W.G), KP({ on: 4, wait: '@opens' }));
    });
    s += part(text(C.m, 240, 'prepare', { a: 'middle', s: 'font-weight:650' }), KP({ on: 2, wait: '@each' })) + part(text(C.m, 344, 'yes', { a: 'middle', s: 'font-weight:650;fill:' + OKC }), KP({ on: 2, wait: '@answers' })) + part(text(C.m, 568, 'commit', { a: 'middle', s: 'font-weight:650' }), KP({ on: 4, wait: '@commits' }));
    s += part(k.known('log', C.m - 128, 428, 52) + '<rect class="hl" x="' + (C.m - 92) + '" y="402" width="210" height="52" rx="9"/><text class="mono" x="' + (C.m - 80) + '" y="436" style="font-size:23px;font-weight:700">txf-1 COMMIT</text>', KP({ on: 3, now: ['3@line'], wait: '@line' }));
    // what stays after a crash: the three logs
    [[C.w - 78, 288], [C.c - 78, 288], [C.m - 128, 428]].forEach(function (q, i) { s += part('<rect class="own" x="' + (q[0] - (i < 2 ? 25 : 32)) + '" y="' + (q[1] - (i < 2 ? 25 : 32)) + '" width="' + (i < 2 ? 50 : 64) + '" height="' + (i < 2 ? 50 : 64) + '" rx="' + (i < 2 ? 13 : 16) + '" fill="none" stroke="#2F7D55" stroke-width="4"/>', KP({ on: 5, wait: i < 2 ? '@promises' : '@decision' })); });
    s += part(label(0, 428, 'These three stay on a disk', null, { left: 846 }), { on: 5, now: ['5@disks'], wait: '@stay' });
    return { s: s, dy: 0 };
  };

  // step 26: where a developer meets it
  S[26] = function () {
    var s = '', X = 80, w = 560, R = 664, rw = 536, M = 360;
    s += t.file(X, 104, w, 'Coordinator.kt', [[d.c('// prepare on each database'), {}], ['log.' + d.f('recordCommit') + '(txId)', {}], [d.c('// commit on each database'), {}]], { on: 0, off: '2@java' });
    s += part(label(M, 330, 'By hand: not often'), { on: 1, off: '2@java', now: ['1@hand'], wait: '@often' });
    s += W.win(X, 104, w, 520, 'Java service', 'code', { on: 2, now: ['2@java'], wait: '@java' });
    s += W.block(M - 150, 200, 300, 84, 'Transaction manager', BL.mid[0], BL.mid[1], { on: 2, now: ['2@transaction'], wait: '@library' }) + part(k.note(M, 318, 'A library: it does the job of the coordinator', 'middle'), KP({ on: 2, wait: '@job' }));
    [['database', 210, 'Database', '@database', 'M300,340 C296,404 214,390 211,444'], ['broker', 510, 'Message program', '@message', 'M420,340 C424,404 506,390 509,444']].forEach(function (q, i) { s += part(k.known(q[0], q[1], 508, 84) + label(q[1], 588, q[2]), { on: 4, now: ['4' + q[3]], wait: q[3] }) + W.ar(q[4], [q[1], 456], { on: 4, wait: q[3] }, NAVY, { a: 90 }); });
    s += W.who('Max', 930, 330, 1.7, { on: 0, off: '2@java' }) + part(text(M, 470, 'The same words for each product:', { a: 'middle', c: 'k' }) + text(M, 508, 'prepare, commit, roll back', { a: 'middle', s: 'font-weight:650' }), KP({ on: 3, off: '4@database', wait: '@prepare' }));
    s += part(label(M, 420, 'XA'), { on: 3, now: ['3@standard'], wait: '@standard' }) + part(label(M - 14, 512, 'One order'), { on: 4, now: ['4@order'], wait: '@customer' });
    s += t.con(R, 104, rw, 5, 'Console: a new server', [['wallets=# SHOW max_prepared_transactions;', { on: 5, now: ['5@setting'], wait: '@setting' }], [' max_prepared_transactions', { on: 5, wait: '@shows' }], ['---------------------------', { on: 5, wait: '@shows' }], [' 0', { on: 5, now: ['5@zero'], wait: '@shows' }]], { on: 5, wait: 0 }, 27) + tagR('Zero: it cannot prepare', 259, R + rw - 24, { on: 5, now: ['5@no'], wait: '@zero' });
    s += W.win(R, 314, rw, 316, 'One database on many machines', 'database', { on: 6, now: ['6@databases'], wait: 0 });
    [R + 106, R + 268, R + 430].forEach(function (x, i) { s += part(k.known('node', x, 424, 80) + label(x, 496, 'Machine ' + (i + 1)), { on: 6, now: ['6@machines'], wait: L(6, '@many', -200) + i * 160 }); if (i) s += W.ar('M' + (x - 106) + ',424 h44', [x - 54, 424], { on: 6, wait: '@run' }, NAVY, { a: 0, k: .9 }); });
    s += part(label(R + 268, 582, 'Two-phase commit inside'), { on: 6, now: ['6@inside'], wait: '@run' });
    return { s: s, dy: 2 };
  };

  // step 27: three questions
  S[27] = function () {
    var s = '', Y = [104, 262, 420], H = [140, 140, 214], Q = [['Is all the data in one database?', '', '2@one'], ['Two or more places?', 'And each one can prepare', '3@two'], ['Is one side a web service?', 'Most have no prepare command', '4@web']], A = 660, aw = 540;
    Q.forEach(function (q, i) {
      s += part('<rect class="sheet" x="80" y="' + Y[i] + '" width="1120" height="' + H[i] + '" rx="14"/>', { on: 1, cls: 'keep', wait: '@three' }) + t.num(116, Y[i] + 62, i + 1, { on: 1, wait: '@three' });
      s += part('<rect class="hl" x="144" y="' + (Y[i] + 14) + '" width="440" height="106" rx="12"/>' + text(158, Y[i] + (q[1] ? 58 : 70), q[0], B), KP({ on: 1, now: [q[2]], wait: '@questions' })) + (q[1] ? part(text(158, Y[i] + 92, q[1], { c: 'k' }), KP({ on: i + 2, wait: i === 1 ? '@each' : '@most' })) : '');
    });
    var ans = function (i, a, b, n, w1, w2, c) { return W.ar('M592,' + (Y[i] + 70) + ' H630', [642, Y[i] + 70], { on: n, wait: w1 }, NAVY, { a: 0 }) + t.duo(A, Y[i] + 23, aw - 22, a, b, { on: n, now: [n + w1], wait: w1 }, c, { on: n, wait: w2 }); };
    s += ans(0, 'One normal transaction', 'BEGIN and COMMIT are enough', 2, '@normal', '@enough', GREEN) + ans(1, 'Two-phase commit', 'All or none. The rows stay locked', 3, '@use', '@commit', GREEN) + ans(2, 'A saga', 'Each step commits alone', 5, '@saga', '@each', GREEN);
    // the small example of a saga
    [['Wallet −$30', 'ok', 190, '@commits'], ['Café: fails', 'bad', 190, '@refund'], ['Refund +$30', 'ok', 190, '@repairs']].forEach(function (q, i) { var x = 158 + i * 232; s += W.block(x, 566, q[2], 48, q[0], BL[q[1]][0], BL[q[1]][1], { on: 5, now: [], wait: q[3] }) + (i ? W.ar('M' + (x - 38) + ',590 h20', [x - 8, 590], { on: 5, wait: q[3] }, NAVY, { a: 0, k: .8 }) : ''); });
    s += part(label(0, 590, 'Short locks', null, { left: 846 }), { on: 6, now: ['6@locks'], wait: '@locks' }) + part(label(0, 590, 'Half done', null, { left: 1028 }), { on: 6, now: ['6@half'], wait: '@half' });
    return { s: s, dy: 2 };
  };

  // step 28: dos and don'ts
  S[28] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: on === 1 ? '@rules' : 0 }, c = good ? ['#DCEFE4', '#2F6B49', GREEN] : ['#F4E2DD', '#8E4636', RED];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Keep the log on a disk that stays', 'Without it, nobody knows the decision', 2, '@keep', '@without'], ['Alarm: prepared for over 1 minute', 'A good payment needs milliseconds', 3, '@alarm', '@good'], ['Let the coordinator read its log', 'Old locks block new payments', 4, '@read', '@old']]);
    col(652, 'Do not', 0, 5, [['Roll back by hand at once', 'The log can say commit', 5, '@roll', '@say'], ['Call a slow service in between', 'The rows stay locked', 6, '@call', '@rows'], ['Use it inside one database', 'One normal transaction is enough', 7, '@use', '@normal']]);
    s += k.duoI('two-phase-commit', 696, 300, 460, 'Two-phase commit', 'Three dos and three don’ts', { on: 0, off: 5, now: ['1@commit'] });
    return { s: s, dy: 2 };
  };

  // step 29: the café of the opening again, and the query for the own database
  S[29] = function () {
    var s = '', X = 84, w = 400, R = 520, rw = 676, H = 27;
    s += W.win(X, 104, w, 330, 'Wallet app', 'phone', { on: 0, now: ['1@customer'] }) + W.row(X, 204, w, 'Balance', '$100.00', { on: 0, now: ['3@hundred'] }) + W.row(X, 254, w, 'Café, lunch', '$30.00', { on: 1, now: ['1@lunch'], wait: '@lunch' });
    s += part('<rect class="hl" x="' + (X + 18) + '" y="286" width="' + (w - 36) + '" height="64" rx="16"/><rect class="own" x="' + (X + 24) + '" y="292" width="' + (w - 48) + '" height="52" rx="12" fill="#F6E2DC" stroke="#CF8F7C" stroke-width="1.6"/>' + text(X + w / 2, 326, 'Payment failed', { a: 'middle', s: 'font-weight:650;fill:#8E4636' }), KP({ on: 4, now: ['4@failed'], wait: '@says' })) + part(text(X + w / 2, 396, 'True: no money went', { a: 'middle', s: 'font-weight:650;fill:#2F7D55' }), KP({ on: 4, wait: '@true' }));
    s += part(label(X + w / 2, 474, 'One payment, with her card'), { on: 4, now: ['4@one'], wait: '@one' });
    s += W.who('cu1', X + 60, 600, 1, { on: 0, now: ['1@customer'] }, { who: 'cu1' }, 0) + part(text(X + 118, 558, 'The customer', B), KP({ on: 0 }));
    s += k.duoI('database', R, 104, 330, 'wallets', 'Only prepared', { on: 0, now: ['2@prepared'] }, {}, { on: 2, off: '3@sends', wait: '@prepared' }) + part(text(R + 94, 177, 'The change: −$30.00', { c: 'k' }), KP({ on: 1, off: '2@now', wait: '@pays' })) + part(text(R + 94, 177, 'Rolled back: $100.00', { c: 'k' }), KP({ on: 3, wait: '@sends' }));
    s += k.duoI('database', R + 346, 104, 330, 'payouts', 'No connection', { on: 0, now: ['1@connection'] }, { s: 'fill:#8E4636' }, { on: 1, wait: '@breaks' });
    s += k.duoI('coordinator', R, 218, 330, 'Coordinator', 'Roll back', { on: 0, now: ['3@coordinator'] }, { s: 'font-weight:650' }, { on: 3, wait: '@roll' }) + part(text(R + 94, 291, 'Payment service', { c: 'k' }), KP({ on: 0, off: '3@sends' })) + k.duoI('log', R + 346, 218, 330, 'Its log', 'No line', { on: 0, now: ['2@log'] }, { s: 'font-weight:650' }, { on: 2, wait: '@no' }) + part(text(R + 440, 291, 'Empty', { c: 'k' }), KP({ on: 0, off: '2@no' }));
    s += t.con(R, 346, rw, 4, 'Your own PostgreSQL', [['postgres=# SELECT gid, database FROM pg_prepared_xacts;', { on: 5, now: ['5@query'], wait: '@prepared' }], [' gid | database', { on: 6, wait: 0 }], ['-----+----------', { on: 6, wait: 0 }], ['(0 rows)', { on: 6, now: ['6@empty'], wait: 0 }]], { on: 5, now: ['5@open'], wait: '@open' }, H);
    s += t.duo(R, 532, 330, 'Empty?', 'A good answer', { on: 6, now: ['6@empty'], wait: '@empty' }, GREEN, { on: 6, wait: '@good' }) + t.duo(R + 346, 532, 330, 'An old one?', 'First read the log', { on: 6, now: ['6@old'], wait: '@old' }, RED, { on: 6, wait: '@read' });
    return { s: s, dy: 4 };
  };
})();
