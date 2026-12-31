/* Steps 2 to 8: the half payment at work, the sale of a house (one time), what the payment needs, one package of changes, BEGIN, COMMIT. */
(function () {
  var k = KIT, S = k.S, t = k.tp, w = t.w, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, RED = '#C07F6E', GREEN = k.GREEN;

  // step 2: the issue, the way of a payment, the log of the service, the two balances
  S[2] = function () {
    k.dir = 'payments';
    var s = '', X = 300, wd = 900, OFF = '5@searches', Y = 424;
    s += W.who('Max', 176, 300, 1.7, { on: 0, now: ['1@max', '5@max', '9@max'] });
    s += W.issue(X, 100, wd, 134, 'Payment failed, but $30 is gone', 212, { on: 2, now: ['2@issue'], wait: '@issue' }, { repo: 'town-wallet / payments', by: 'by the support team' }) + part(label(0, 188, 'Wallet: $30 less', null, { right: X + wd - 40 }), { on: 2, now: ['2@thirty'], wait: '@thirty' });
    // the app of the team, the program that does the payments, the two databases, and the file that it writes
    s += part(k.dev('phone', 372, Y, 1.2) + label(372, Y + 88, 'Wallet app'), { on: 1, off: OFF, now: ['1@app'], cls: 'keep', wait: '@builds' }) + W.ar('M420,' + Y + ' H578', [590, Y], { on: 3, off: OFF, wait: '@payments' }, NAVY, { a: 0 });
    s += part('<rect class="hl" x="589" y="' + (Y - 61) + '" width="182" height="122" rx="20"/><rect class="sheet" x="596" y="' + (Y - 54) + '" width="168" height="108" rx="14"/>' + k.known('process', 680, Y, 66) + label(680, Y + 88, 'Payment service'), { on: 3, off: OFF, now: ['3@service'], cls: 'keep', wait: '@program' });
    [['wallets', Y - 58], ['payouts', Y + 58]].forEach(function (q) { s += part(label(0, q[1], q[0], null, { left: 962, icon: 'database' }), { on: 3, off: OFF, cls: 'keep', wait: '@payments+500' }) + W.ar('M770,' + Y + ' C850,' + Y + ' 870,' + q[1] + ' 940,' + q[1], [952, q[1]], { on: 3, off: OFF, wait: '@payments+500' }, NAVY, { a: 0 }); });
    s += part('<rect class="hl" x="519" y="547" width="322" height="76" rx="16"/><rect class="sheet" x="526" y="554" width="308" height="62" rx="11"/>' + k.known('log', 560, 585, 40) + k.mono(592, 592, 'payments.log'), KP({ on: 4, off: OFF, now: ['4@file'], wait: '@writes' })) + W.ar('M680,532 V538', [680, 550], { on: 4, off: OFF, wait: '@writes' }, NAVY, { a: 90 });
    var line = function (n, o, bad) { return [n, o, bad]; };
    s += W.term(X, 254, wd, 222, 'Laptop of Max', { on: 5, wait: '@searches' }) + W.typ('s2g', X + 12, 322, wd - 24, '$ grep txf-1 payments.log', { on: 5, now: ['5@number'], wait: '@searches' }, L(5, '@log', 0), 46);
    [['txf-1  wallets: committed', { on: 6, now: ['6@committed'], wait: 0 }], ['txf-1  payouts: commit failed, SQLSTATE 57P01', { on: 6, now: ['6@payouts'], wait: 0 }, 1], ['txf-1  FATAL: terminating connection due to administrator command', { on: 6, wait: 0 }, 1], ['txf-1  answer to the app: payment failed', { on: 6, wait: 0 }, 1]].forEach(function (l, i) { s += W.cmd(X + 12, 354 + i * 31, wd - 24, l[2] ? t.red(l[0]) : l[0], l[1], l[2]); });
    s += part(label(0, 279, 'Committed = saved for good', null, { right: X + wd - 76 }), { on: 6, now: ['6@good'], wait: '@saved' });
    s += t.duo(X, 494, 280, 'Wallet: $70.00', 'It had $100.00', { on: 7, now: ['7@wallet'], wait: '@wallet' }, RED) + t.duo(X + 300, 494, 270, 'Café: $0.00', 'No $30.00 came in', { on: 7, now: ['7@zero'], wait: '@zero' }, RED);
    s += part(label(176, 537, 'Half done'), { on: 8, now: ['8@half'], wait: '@half' });
    s += t.duo(X + 590, 494, 310, 'A second try?', 'It can fail too', { on: 9, now: ['9@second'], wait: '@second' }, RED, { on: 9, wait: '@fail' }) + part(label(X + 728, 624, 'Or the program stops first'), { on: 9, now: ['9@stop'], wait: '@program' });
    return k.typed({ s: s, dy: 2, go: {} }, 9);
  };

  // step 3: the sale of a house, and the two bad orders
  S[3] = function () {
    var s = '', H = [396, 330], BU = [166, 566], SE = [626, 566], C = 806, w = 390, c0 = [226, 462], c1 = [562, 494], k0 = [560, 452], k1 = [232, 494];
    s += part(k.halo(H[0], H[1] + 14, 190, 84) + k.draw('HomeHouse', H[0], H[1], 2.3), { on: 1, off: '4@lawyer', now: ['1@house'], cls: 'keep', wait: 0 });
    s += t.man(t.BUYER, BU[0], BU[1], 2.5, { on: 1, off: '4@lawyer', wait: 0 }) + t.man(t.SELLER, SE[0], SE[1], 2.5, { on: 1, off: '4@lawyer', wait: 0 }, { flip: 1 });
    s += part(label(BU[0], 616, 'Buyer'), { on: 1, off: '4@lawyer', now: ['2@buyer'], wait: 0 }) + part(label(SE[0], 616, 'Seller'), { on: 1, off: '4@lawyer', now: ['3@seller'], wait: 0 });
    s += t.check('p3c', { on: 1, off: '4@lawyer', wait: '@people' }) + t.key('p3k', { on: 1, off: '4@lawyer', wait: '@people' });
    s += t.duo(C, 136, w, 'The buyer pays first', 'No money, no key', { on: 2, now: ['2@buyer'], wait: '@buyer' }, RED, { on: 2, wait: '@lose' });
    s += t.duo(C, 262, w, 'The seller gives the key first', 'No house, no money', { on: 3, now: ['3@seller'], wait: '@seller' }, RED, { on: 3, wait: '@lose' });
    // the office comes in the last sentence
    var O = [402, 408], z = 1.42, at = function (u, q, h) { var a = PRO.Q(0, 0, u, q, h || 0); return [O[0] + z * a[0], O[1] + z * a[1]]; }, d = at(12, 18), b = at(-62, -34), e = at(95, 50);
    s += part(k.under(O[0], O[1], 134, 78, z) + k.draw('LawFirm', O[0], O[1], z), { on: 4, cls: 'keep', wait: '@lawyer' });
    s += t.man(t.LAWYER, d[0] + 6, d[1] - 18, z, { on: 4, wait: '@lawyer' }) + part(k.draw('LawyerDesk', d[0], d[1], z), KP({ on: 4, wait: '@lawyer' })) + t.man(t.BUYER, b[0], b[1], z, { on: 4, wait: '@lawyer' }) + t.man(t.SELLER, e[0], e[1], z, { on: 4, wait: '@lawyer' }, { flip: 1 });
    s += part(label(b[0], b[1] + 36, 'Buyer'), { on: 4, wait: '@lawyer' }) + part(label(d[0] - 16, d[1] + 66, 'Lawyer'), { on: 4, now: ['4@lawyer'], wait: '@lawyer' }) + part(label(e[0] - 6, e[1] + 36, 'Seller'), { on: 4, wait: '@lawyer' });
    s += t.duo(C, 388, w, 'They go to a lawyer', 'Nobody gives first', { on: 4, now: ['4@lawyer'], wait: '@lawyer' }, k.GREEN);
    var fly = function (id, mv, a, z1, at0) { k.fly(id, mv, mv ? [[0, a, 1], [at0, a, 1], [at0 + 760, z1, 1]] : [[0, z1, 1]]); };
    return { s: s, go: {
      0: function () { k.fly('p3c', false, [[0, c0, 1]]); k.fly('p3k', false, [[0, k0, 1]]); }, 1: function () { k.fly('p3c', false, [[0, c0, 1]]); k.fly('p3k', false, [[0, k0, 1]]); },
      2: function (mv) { fly('p3c', mv, c0, [c1[0], c1[1] + 34], L(2, '@pays', 0)); k.fly('p3k', false, [[0, k0, 1]]); },
      3: function (mv) { k.fly('p3c', false, [[0, c0, 1]]); fly('p3k', mv, k0, [k1[0], k1[1] + 34], L(3, '@gives', 0)); }, 4: function () { k.fly('p3c', false, [[0, c0, 1]]); k.fly('p3k', false, [[0, k0, 1]]); }
    } };
  };

  // step 4: the check and the key on the desk, the signed line, then the two things change hands
  S[4] = function () {
    var s = '', O = [402, 408], z = 1.42, at = function (u, q, h) { var a = PRO.Q(0, 0, u, q, h || 0); return [O[0] + z * a[0], O[1] + z * a[1]]; }, d = at(12, 18), b = at(-62, -34), e = at(95, 50), C = 806, w = 390;
    var hb = [b[0] + 35, b[1] - 61], he = [e[0] - 35, e[1] - 61], D1 = [d[0] - 38, d[1] - 48], D2 = [d[0] + 34, d[1] - 14];
    s += part(k.under(O[0], O[1], 134, 78, z) + k.draw('LawFirm', O[0], O[1], z), { on: 0, cls: 'keep' });
    s += t.man(t.LAWYER, d[0] + 6, d[1] - 18, z, { on: 0, now: ['3@lawyer', '5@lawyer'] }) + part(k.halo(d[0], d[1], 74, 36) + k.draw('LawyerDesk', d[0], d[1], z), { on: 0, now: ['1@desk', '2@desk'], cls: 'keep' });
    s += t.man(t.BUYER, b[0], b[1], z, { on: 0, now: ['1@buyer', '4@buyer'] }) + t.man(t.SELLER, e[0], e[1], z, { on: 0, now: ['1@seller', '4@seller', '5@key'] }, { flip: 1 });
    s += part(label(b[0], b[1] + 36, 'Buyer'), { on: 0, now: ['1@buyer', '4@buyer'] }) + part(label(d[0] - 16, d[1] + 66, 'Lawyer'), { on: 0, now: ['3@lawyer', '5@lawyer'] }) + part(label(e[0] - 6, e[1] + 36, 'Seller'), { on: 0, now: ['1@seller', '4@seller'] });
    s += t.book(d[0] + 14, d[1] - 42, 1.15, { on: 3, wait: '@signs' }, { on: 3, off: 5, wait: '@line' });
    s += t.check('p4c', { on: 0, off: 5 }) + t.key('p4k', { on: 0 });
    s += t.duo(C, 116, w, 'On the desk: check and key', 'Nobody takes a part back', { on: 1, off: 5, now: ['2@desk'], wait: '@desk' }, NAVY, { on: 2, off: 5, wait: '@nobody' }) + part(text(C + 24, 189, 'Both wait for the lawyer', { c: 'k' }), KP({ on: 1, off: '2@nobody', wait: '@beside' }));
    // the register: one line, one signature
    s += W.paper(C, 236, w, 156, 'Register', NAVY, { on: 3, now: ['3@register'], wait: '@signs' }) + part(k.hi(C + 14, 316, w - 28) + text(C + 28, 324, 'House 14: sold', B), KP({ on: 3, off: 5, now: ['4@line'], wait: '@line' }));
    s += part('<path d="M' + (C + 226) + ',368 c10,-26 18,-26 14,-4 c-2,12 12,-18 18,-10 c5,8 -4,12 8,4 c14,-10 12,-14 20,-6 c8,8 22,-4 40,-10" fill="none" stroke="#2C4273" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/><path d="M' + (C + 214) + ',378 h150" stroke="#8793AC" stroke-width="1.4"/>', { on: 3, off: 5, cls: 'draw keep', wait: '@sold' }) + part(text(C + 28, 324, 'No line', { c: 'k' }), KP({ on: 5, wait: '@nothing' }));
    s += t.duo(C, 414, w, 'Then both change hands', 'Seller: check. Buyer: key', { on: 4, off: 5, now: ['4@after'], wait: '@after' }, k.GREEN, { on: 4, off: 5, wait: '@seller' });
    s += t.duo(C, 414, w, 'No check on the desk?', 'The key goes back', { on: 5, now: ['5@check'], wait: '@check+300' }, RED, { on: 5, wait: '@back' });
    var F = function (id, mv, keys) { k.fly(id, mv, mv ? keys : [[0, keys[keys.length - 1][1], keys[keys.length - 1][2]]]); };
    return { s: s, go: {
      0: function () { F('p4c', false, [[0, hb, 1]]); F('p4k', false, [[0, he, 1]]); },
      1: function (mv) { var a = L(1, '@puts', 0), q = L(1, '@puts#2', 0); F('p4c', mv, [[0, hb, 1], [a, hb, 1], [a + 800, D1, .52]]); F('p4k', mv, [[0, he, 1], [q, he, 1], [q + 800, D2, .62]]); },
      2: function () { F('p4c', false, [[0, D1, .52]]); F('p4k', false, [[0, D2, .62]]); }, 3: function () { F('p4c', false, [[0, D1, .52]]); F('p4k', false, [[0, D2, .62]]); },
      4: function (mv) { var a = L(4, '@check', -300), q = L(4, '@key', -300); F('p4c', mv, [[0, D1, .52], [a, D1, .52], [a + 800, he, 1]]); F('p4k', mv, [[0, D2, .62], [q, D2, .62], [q + 800, hb, 1]]); },
      5: function (mv) { var a = L(5, '@gives', 0); F('p4c', false, [[0, he, 1]]); F('p4k', mv, [[0, D2, .62], [a, D2, .62], [a + 800, he, 1]]); }
    } };
  };

  // step 5: what the payment needs. The names come later, so their places stay pale
  S[5] = function () {
    var X = 96, wd = 1088, x1 = 172, x2 = 640, R = [['The check and the key', 'on the desk', 'A state in the middle', 'Saved, but not final', 3, '@state', '@saved'], ['The signed line', 'in the register', 'One line that decides', 'No crash can remove it', 4, '@line', '@crash'], ['The lawyer', 'takes no side', 'One program', 'It does the job of the lawyer', 5, '@program', '@job']], s = '', OFF = '6@starts', p = 'v5';
    s += part('<rect class="sheet" x="' + X + '" y="108" width="' + wd + '" height="524" rx="14"/>' + text(x1, 150, 'The sale of the house', B) + text(x2, 150, 'The payment needs', B) + '<path class="rule" d="M' + X + ',172 H' + (X + wd) + '"/>' + R.map(function (r, i) { return i ? '<path class="rule" d="M' + (X + 28) + ',' + (172 + i * 153) + ' H' + (X + wd - 28) + '"/>' : ''; }).join(''), { on: 0, off: OFF, cls: 'keep' });
    R.forEach(function (r, i) {
      var y = 248 + i * 153;
      s += t.num(136, y - 4, i + 1, { on: 0, off: OFF }) + part('<rect class="hl" x="' + (x1 - 14) + '" y="' + (y - 52) + '" width="380" height="104" rx="12"/>' + text(x1, y - 7, r[0], B) + text(x1, y + 28, r[1], { c: 'k' }), KP({ on: 0, off: OFF, now: i === 0 ? ['1@promises', '2@desk'] : i === 1 ? ['1@line'] : [] }));
      s += W.ar('M560,' + (y - 2) + ' H' + (x2 - 32), [x2 - 20, y - 2], { on: r[4], off: OFF, wait: r[5] }, NAVY, { a: 0 });
      s += part('<rect class="hl" x="' + (x2 - 14) + '" y="' + (y - 58) + '" width="540" height="116" rx="12"/>' + text(x2, y - 7, r[2], B), KP({ on: r[4], off: OFF, now: [r[4] + r[5]], wait: r[5] })) + part(text(x2, y + 28, r[3], { c: 'k' }), KP({ on: r[4], off: OFF, wait: r[6] }));
    });
    s += part(label(0, 142, 'Max wants the same', null, { right: X + wd - 24 }), { on: 1, off: OFF, now: ['1@max'], wait: '@max' });
    // one database comes near
    s += part(w.cam(p, w.box(p, 'o', w.server('c', { on: 6, wait: '@starts' }) + w.co({ on: 6, wait: '@starts' }, 'Payment service', 'It does the payments')) + w.server('w', { on: 6, wait: '@starts' })), { on: 6, cls: 'keep', wait: '@starts' });
    s += t.duo(790, 322, 400, 'One database', 'How does it keep its word?', { on: 6, now: ['6@one'], wait: '@how' }, NAVY, { on: 6, wait: '@how' });
    return { s: s, go: t.go(6, function (n, mv) { var a = L(6, '@only', 0) + 200; if (n < 6) { k.cam(p, false, [[0, null]]); k.see(p + 'o', 1); return; } k.cam(p, mv, [[0, null], [a, null], [a + 1300, 'near5']]); k.fade(p + 'o', mv, a + 200, 0, 500); }) };
  };
  k.VIEW.near5 = [[84, 268, 372, 368], [100, 102, 700, 540]];

  // step 6: two rows, two changes, one package
  S[6] = function () {
    var s = '', X = 84, wd = 552, R = [['w-17', 'Our customer', 234], ['w-18', 'A friend', 326]], C = 676, cw = 520;
    var val = function (i, v, o, c) { return part('<rect class="hl" x="' + (X + 330) + '" y="' + (R[i][2] - 28) + '" width="200" height="56" rx="9"/>' + text(X + wd - 40, R[i][2] + 11, v, { a: 'end', s: 'font-size:32px;font-weight:650' + (c ? ';fill:' + c : '') }), KP(o)); };
    s += part('<rect class="hl" x="' + (X - 7) + '" y="101" width="' + (wd + 14) + '" height="372" rx="20"/><rect class="sheet" x="' + X + '" y="108" width="' + wd + '" height="358" rx="14"/>' + k.known('table', X + 40, 144, 38) + text(X + 72, 153, 'wallets', B) + text(X + wd - 40, 153, 'Balance', { a: 'end', c: 'k' }) + '<path class="rule" d="M' + X + ',180 H' + (X + wd) + '"/><path class="rule" d="M' + (X + 24) + ',280 H' + (X + wd - 24) + '"/><path d="M' + (X + 24) + ',374 H' + (X + wd - 24) + '" stroke="#8793AC" stroke-width="2"/>', { on: 0, now: ['1@table'], cls: 'keep' });
    R.forEach(function (r, i) { s += part('<rect class="hl" x="' + (X + 14) + '" y="' + (r[2] - 40) + '" width="300" height="80" rx="10"/>' + k.known('row', X + 46, r[2], 42) + text(X + 82, r[2] - 4, r[0], B) + text(X + 82, r[2] + 26, r[1], { c: 'k' }), KP({ on: 0, now: ['1@row'].concat(i ? ['2@friend'] : ['2@customer']) })); });
    s += part(text(X + 40, 430, 'Together', B), KP({ on: 2, wait: '@together' }));
    var sum = function (v, o, c) { return part(text(X + wd - 40, 432, v, { a: 'end', s: 'font-size:32px;font-weight:650' + (c ? ';fill:' + c : '') }), KP(o)); };
    // the numbers: before, after the two changes, and after a stop between them
    s += val(0, '$100.00', { on: 2, off: '4@less', now: ['2@hundred'], wait: '@hundred' }) + val(1, '$50.00', { on: 2, off: '4@more', now: ['2@fifty'], wait: '@fifty' }) + sum('$150.00', { on: 2, off: '5@stops', wait: '@together' }) + sum('?', { on: 5, off: '6@together', wait: '@stops' }) + val(0, '$90.00', { on: 4, now: ['4@less', '6@ninety'], wait: '@less' }) + val(1, '$60.00', { on: 4, off: '5@stops', now: ['4@more'], wait: '@more' }) + val(1, '$50.00', { on: 5, off: '7@both', now: ['6@fifty'], wait: '@stops' }) + val(1, '$60.00', { on: 7, now: ['7@both'], wait: '@both' });
    s += sum('$140.00', { on: 6, off: '7@both', wait: '@together' }) + sum('$150.00', { on: 7, wait: '@both' }, '#2F7D55') + part(label(X + wd / 2, 508, '$10.00 are nowhere'), { on: 6, off: '7@both', now: ['6@nowhere'], wait: '@ten' });
    // the two changes
    [['First change', '−$10.00 for w-17', 120, '4@less'], ['Second change', '+$10.00 for w-18', 322, '4@more']].forEach(function (q, i) {
      s += t.duo(C + 24, q[2] + 8, cw - 48, q[0], q[1], i ? { on: 3, off: '5@stops', now: ['3@two', q[3]], wait: '@two+300' } : { on: 3, now: ['3@two', q[3]], wait: '@two' }, NAVY); });
    s += part('<rect x="' + (C + 24) + '" y="330" width="' + (cw - 48) + '" height="94" rx="10" fill="#fff" stroke="#AEB8CB" stroke-width="1.8" stroke-dasharray="8 7"/>' + text(C + 48, 369, 'Second change', { s: 'font-weight:650;fill:#7B879F' }) + text(C + 48, 403, 'It never came', { c: 'k' }), KP({ on: 5, off: '7@both', wait: '@stops' })) + t.duo(C + 24, 330, cw - 48, 'Second change', '+$10.00 for w-18', { on: 7, wait: '@both' }, NAVY);
    s += part(k.known('crash', C + 60, 276, 46) + text(C + 98, 285, 'The program stops here', W.BAD), KP({ on: 5, off: '7@package', wait: '@program' }));
    s += part('<rect class="own" x="' + C + '" y="108" width="' + cw + '" height="336" rx="20" fill="none" stroke="#7E4F78" stroke-width="3.4"/>', KP({ on: 7, wait: '@package' })) + part(k.known('transaction', C + 60, 276, 46) + text(C + 98, 285, 'One package', { s: 'font-weight:650;fill:#7E4F78' }), KP({ on: 7, wait: '@package+240' }));
    s += t.duo(C, 478, 250, 'Both happen', '$90 and $60', { on: 7, now: ['7@both'], wait: '@both' }, GREEN) + t.duo(C + 270, 478, 250, 'Or none', '$100 and $50', { on: 7, now: ['7@none'], wait: '@none' }, GREEN);
    return { s: s, dy: 4 };
  };

  // step 7: BEGIN in a real console, a hard stop, a new console
  S[7] = function () {
    var s = '', X = 84, wd = 700, C = 820, cw = 376, H = 35, Y = 108, HT = 366, y = function (i) { return Y + 74 + i * H; }, OFF = '5@opens+480';
    s += t.sql(X, Y, wd, HT, 'Console: wallets', { on: 0, off: OFF, now: ['1@console'] }) + t.q(X, y(0), wd, 'wallets=#', { on: 0, off: 2, now: [] });
    s += t.qt('s7b', X, y(0), wd, 'wallets=# BEGIN;', { on: 2, off: OFF, now: ['2@begin'], wait: 0 }, L(2, '@begin', 0), 60) + t.q(X, y(1), wd, 'BEGIN', { on: 2, off: OFF, wait: '@package' });
    ['wallets=*# UPDATE wallets', 'wallets-*#   SET balance_minor = balance_minor - 1000', "wallets-*#   WHERE id = 'w-17';"].forEach(function (l, i) { s += t.q(X, y(2 + i), wd, l, { on: 3, off: OFF, now: [i === 1 ? '3@thousand' : '3@takes'], wait: L(3, '@takes', 0) + i * 160 }); });
    s += t.q(X, y(5), wd, 'UPDATE 1', { on: 3, off: OFF, wait: '@counts' });
    s += part('<rect class="own" x="' + X + '" y="' + Y + '" width="' + wd + '" height="' + HT + '" rx="14" fill="#15171A" fill-opacity=".84"/><rect class="own" x="' + (X + 220) + '" y="252" width="260" height="84" rx="16" fill="#fff"/>' + k.known('crash', X + 268, 294, 54) + text(X + 312, 304, 'Stopped', { s: 'font-size:30px;font-weight:650;fill:#8E4636' }), KP({ on: 4, off: OFF, wait: '@stops' }));
    s += t.sql(X, Y, wd, HT, 'A new console: wallets', { on: 5, now: ['5@new'], wait: '@opens' });
    ['wallets=# SELECT * FROM wallets', 'wallets-#   ORDER BY id;', '  id  | balance_minor', '------+---------------', ' w-17 |         10000', ' w-18 |          5000'].forEach(function (l, i) { s += t.q(X, y(i), wd, l, { on: 5, now: i === 4 ? ['5@hundred', '6@back'] : [], wait: i < 2 ? '@looks' : '@looks+500' }); });
    s += part(label(0, y(4), '$100.00', null, { right: X + wd - 24 }), { on: 5, now: ['5@hundred'], wait: '@hundred' }) + part(label(0, y(5) + 6, '1000 cents = $10.00', null, { right: X + wd - 24 }), { on: 3, off: '4@stops', now: ['3@cents'], wait: '@cents' });
    // the package beside it
    s += part('<rect class="own" x="' + C + '" y="108" width="' + cw + '" height="366" rx="20" fill="#FBF8FB" stroke="#7E4F78" stroke-width="3"/>' + text(C + 28, 156, 'The package', { s: 'font-weight:650;fill:#7E4F78' }), KP({ on: 2, wait: '@opens' })) + part(text(C + cw - 28, 156, 'open', { a: 'end', c: 'k' }), KP({ on: 2, off: '6@database', wait: '@opens' })) + part(text(C + cw - 28, 156, 'closed', { a: 'end', c: 'k' }), KP({ on: 6, wait: '@database' }));
    s += part('<rect class="own" x="' + (C + 24) + '" y="184" width="' + (cw - 48) + '" height="94" rx="10" fill="#fff" stroke="#C7B9C6" stroke-width="1.8" stroke-dasharray="8 7"/><rect class="own" x="' + (C + 24) + '" y="318" width="' + (cw - 48) + '" height="94" rx="10" fill="#fff" stroke="#C7B9C6" stroke-width="1.8" stroke-dasharray="8 7"/>', KP({ on: 2, wait: '@changes' }));
    s += t.duo(C + 24, 184, cw - 48, 'First change', '−$10.00', { on: 3, off: '6@took', now: ['3@ten'], wait: '@takes' }, NAVY) + part(text(C + 48, 239, 'Taken back', { s: 'font-weight:650;fill:#4A5670' }) + k.known('rollback', C + cw - 60, 231, 42), KP({ on: 6, now: [], wait: '@took+200' }));
    s += part(text(C + 48, 373, 'It never came', { c: 'k' }), KP({ on: 4, wait: '@second' }));
    s += part(text(X + 4, 510, 'The star in the prompt: the package is open', { c: 'k' }), KP({ on: 3, off: OFF, wait: 0 }));
    s += k.duoI('transaction', 280, 524, 720, 'Transaction', 'Its changes happen all together, or not at all', { on: 7, now: ['7@transaction'], wait: '@name' }, {}, { on: 7, wait: '@changes' });
    return k.typed({ s: s, dy: 2, go: {} }, 7);
  };

  // step 8: two consoles on the same database
  S[8] = function () {
    var s = '', X = 80, wd = 666, R = 762, rw = 438, H = 31, Y = 104, h = 60 + 8 * H - 4, y = function (i) { return Y + 66 + i * H; }, OFF = '2@reads', OLD = ['wallets=# SELECT * FROM wallets', 'wallets-#   ORDER BY id;', '  id  | balance_minor', '------+---------------', ' w-17 |         10000', ' w-18 |          5000'];
    s += t.sql(X, Y, wd, h, 'Console 1', { on: 0, now: ['2@first', '4@open'] }) + t.q(X, y(0), wd, 'wallets=#', { on: 0, off: 2, now: [] }) + t.sql(R, Y, rw, h, 'Console 2', { on: 1, now: ['1@second', '3@second'], wait: '@opens' }) + t.q(R, y(0), rw, 'wallets=#', { on: 1, off: '3@reads', now: [], wait: '@opens' });
    ['wallets=# BEGIN;', 'wallets=*# UPDATE wallets', 'wallets-*#   SET balance_minor = balance_minor - 1000', "wallets-*#   WHERE id = 'w-17';", 'wallets=*# UPDATE wallets', 'wallets-*#   SET balance_minor = balance_minor + 1000', "wallets-*#   WHERE id = 'w-18';"].forEach(function (l, i) { s += t.q(X, y(i), wd, l, { on: 2, off: OFF, now: i ? ['2@changes'] : [], wait: i * 110 }); });
    ['wallets=*# SELECT * FROM wallets', 'wallets-*#   ORDER BY id;', '  id  | balance_minor', '------+---------------', ' w-17 |          9000', ' w-18 |          6000'].forEach(function (l, i) { s += t.q(X, y(i), wd, l, { on: 2, now: i === 4 ? ['2@ninety'] : i === 5 ? ['2@sixty'] : [], wait: i < 2 ? '@reads' : '@reads+240' }); });
    OLD.forEach(function (l, i) { s += t.q(R, y(i), rw, l, { on: 3, off: '6@second', now: i === 4 ? ['3@hundred', '4@right'] : i === 5 ? ['3@fifty', '4@right'] : [], wait: i < 2 ? '@reads' : '@reads+240' }); });
    s += t.qt('s8c', X, y(6), wd, 'wallets=*# COMMIT;', { on: 6, now: ['6@commit'], wait: 0 }, L(6, '@writes', 0), 60) + t.q(X, y(7), wd, 'COMMIT', { on: 6, wait: '@now' });
    OLD.slice(0, 4).concat([' w-17 |          9000', ' w-18 |          6000']).forEach(function (l, i) { s += t.q(R, y(i), rw, l, { on: 6, now: i > 3 ? ['6@new', '7@everybody'] : [], wait: i < 2 ? '@second' : '@reads' }); });
    // below: why the second console must not see it yet, then the two ends of a transaction
    s += t.duo(X, 432, 540, 'The package is still open', 'Console 1 can take it back', { on: 4, off: '6@then', now: ['4@open'], wait: '@open' }, NAVY, { on: 4, off: '6@then', wait: '@take' }) + t.duo(X + 580, 432, 540, 'So others read the old numbers', 'A new number can still go away', { on: 5, off: '6@then', now: ['5@nobody'], wait: '@nobody' }, NAVY, { on: 5, off: '6@then', wait: '@go' });
    s += part('<rect class="sheet" x="' + X + '" y="420" width="1120" height="112" rx="14"/>' + k.known('committed', X + 56, 476, 62) + text(X + 108, 485, 'COMMIT', B), KP({ on: 7, wait: '@commit' })) + [['Complete', '@complete', 250], ['Everybody sees it', '@everybody', 480], ['Nobody takes it back', '@nobody', 800]].map(function (q) { return part(label(0, 476, q[0], null, { left: X + q[2] }), { on: 7, now: ['7' + q[1]], wait: q[1] }); }).join('');
    s += part('<rect class="sheet" x="' + X + '" y="546" width="1120" height="86" rx="14"/>' + k.known('rollback', X + 56, 589, 54) + text(X + 108, 598, 'ROLLBACK', B), KP({ on: 8, wait: '@roll' })) + part(label(0, 589, 'Each change goes away', null, { left: X + 280 }), { on: 8, now: ['8@removes'], wait: '@removes' });
    return k.typed({ s: s, dy: 0, go: {} }, 8);
  };
})();
