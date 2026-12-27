/* Steps 2 to 8: the half payment at work, the sale of a house (one time), prepare, the line that decides, a no. */
(function () {
  var k = KIT, S = k.S, t = k.tp, W = k.work, v = k.studio, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, RED = '#C07F6E';

  // step 2: the issue, the log of the service, the two balances
  S[2] = function () {
    var s = '', X = 300, w = 900;
    s += W.who('Max', 176, 300, 1.7, { on: 0, now: ['1@max', '7@max'] });
    s += W.issue(X, 100, w, 134, 'Payment failed, but $30 is gone', 212, { on: 2, now: ['2@issue'], wait: '@issue' }, { repo: 'wallet-app / payments', by: 'by the support team' }) + part(label(0, 188, 'Wallet: $30 less', null, { right: X + w - 40 }), { on: 2, now: ['2@thirty'], wait: '@thirty' });
    // the app of the team: one payment goes to a service, and this service changes two databases
    [['phone', 380, 'Wallet app', '@wallet'], ['serve', 700, 'Payment service', '@app']].forEach(function (q) { s += part(k.dev(q[0], q[1], 400, 1.15) + label(q[1], 484, q[2]), { on: 1, off: '3@log', cls: 'keep', wait: '@builds' }); });
    s += W.ar('M424,400 H616', [628, 400], { on: 1, off: '3@log', wait: '@wallet' }, NAVY, { a: 0 }) + [['wallets', 340], ['payouts', 460]].map(function (q) { return part(label(0, q[1], q[0], null, { left: 960, icon: 'data' }), { on: 1, off: '3@log', cls: 'keep', wait: '@app' }) + W.ar('M772,400 C860,400 870,' + q[1] + ' 938,' + q[1], [950, q[1]], { on: 1, off: '3@log', wait: '@app' }, NAVY, { a: 0 }); }).join('');
    s += t.shell(X, 254, w, 5, 'Log of the payment service', [
      ['$ grep txf-1 payment.log', { on: 3, wait: '@log' }],
      ['txf-1  wallets: committed', { on: 3, now: ['3@committed', '4@commit'], wait: '@committed' }],
      [t.red('txf-1  payouts: commit failed, SQLSTATE 57P01'), { on: 3, now: ['3@payouts'], wait: '@payouts' }, 1],
      [t.red('txf-1  FATAL: terminating connection due to administrator command'), { on: 3, wait: '@failed' }, 1],
      [t.red('txf-1  answer to the app: payment failed'), { on: 3, wait: '@failed+300' }, 1]
    ], { on: 3, wait: '@log' }, 31);
    s += part(label(0, 355, 'Commit = final', null, { right: X + w - 22 }), { on: 4, now: ['4@final'], wait: '@commit' });
    s += t.duo(X, 490, 280, 'Wallet: $70.00', 'It had $100.00', { on: 5, now: ['5@wallet'], wait: '@wallet' }, RED) + t.duo(X + 300, 490, 270, 'Café: $0.00', 'No $30.00 came in', { on: 5, now: ['5@zero'], wait: '@zero' }, RED);
    s += t.duo(X + 590, 490, 310, 'A second try?', 'It can fail too', { on: 7, now: ['7@second'], wait: '@second' }, RED, { on: 7, wait: '@fail' }) + part(label(X + 728, 622, 'Or the program stops first'), { on: 7, now: ['7@stop'], wait: '@program' });
    s += part(label(176, 537, 'Half done'), { on: 6, now: ['6@half'], wait: '@half' });
    return { s: s, dy: 2 };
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

  // step 5: the table
  S[5] = function () {
    var X = 96, w = 1088, x1 = 124, x2 = 600, R = [['The lawyer', 'The coordinator', 'The payment service', 2, '@service'], ['The buyer and the seller', 'The two databases', 'wallets and payouts', 3, '@databases'], ['The check and the key on the desk', 'The prepared changes', 'Saved, but not final', 4, '@check'], ['The signed line', 'One line in its own log', 'txf-1 COMMIT', 5, '@signed']], s = '';
    s += part('<rect class="sheet" x="' + X + '" y="112" width="' + w + '" height="516" rx="14"/>' + text(x1, 152, 'The sale of the house', B) + text(x2, 152, 'The payment', B) + '<path class="rule" d="M' + X + ',174 H' + (X + w) + '"/>' + R.map(function (r, i) { return i ? '<path class="rule" d="M' + (X + 28) + ',' + (174 + i * 113) + ' H' + (X + w - 28) + '"/>' : ''; }).join('') + R.map(function (r, i) { return text(x1, 239 + i * 113, r[0]); }).join(''), { on: 0, cls: 'keep' });
    R.forEach(function (r, i) {
      var y = 230 + i * 113; s += W.ar('M' + (x2 - 92) + ',' + y + ' H' + (x2 - 42), [x2 - 30, y], { on: r[3], wait: r[4] }, NAVY, { a: 0 });
      s += part('<rect class="hl" x="' + (x2 - 14) + '" y="' + (y - 42) + '" width="' + (X + w - x2 - 10) + '" height="84" rx="12"/>' + text(x2, y - 5, r[1], B), KP({ on: r[3], now: [r[3] + r[4]], wait: r[4] })) + part(i === 3 ? k.mono(x2, y + 29, r[2]) : text(x2, y + 29, r[2], { c: 'k' }), KP({ on: r[3], wait: ['@service', '@databases', '@saved', '@commit'][i] }));
    });
    s += part(label(0, 144, 'Max plans it again', null, { right: X + w - 24 }), { on: 1, now: ['1@payment'], wait: '@payment' });
    return { s: s, dy: 2 };
  };

  // step 6: prepare
  S[6] = function () {
    var A = t.pair('p6', { nw: ['2@wallets'], nc: ['5@payouts'] }), s = '';
    s += t.coord({ on: 0, now: ['1@coordinator'] }) + A.s;
    s += t.out('w', { on: 1, wait: '@sends' }, NAVY) + t.out('c', { on: 1, wait: '@sends' }, NAVY) + t.tagL('Prepare', { on: 1, now: ['1@prepare'], wait: '@prepare' }) + t.tagR('Prepare', { on: 1, now: ['1@prepare'], wait: '@prepare' });
    s += t.sees('w', 'Others still read $100.00', { on: 2, wait: '@nobody' }) + t.sees('c', 'Others still read $0.00', { on: 5, wait: '@same' });
    s += t.locked('w', { on: 3, now: ['3@locks'], wait: '@locks' }) + t.locked('c', { on: 5, wait: '@same+300' });
    s += t.back('w', { on: 4, wait: '@answers' }) + t.yes('w', { on: 4, now: ['4@yes'], wait: '@yes' }) + t.back('c', { on: 5, wait: '@answers' }) + t.yes('c', { on: 5, now: ['5@yes'], wait: '@yes' });
    s += t.duo(456, 362, 368, 'On its disk', 'Saved, but not visible', { on: 2, off: '4@this', now: ['2@disk'], wait: '@writes' }, NAVY, { on: 2, off: '4@this', wait: '@nobody' });
    s += t.duo(456, 362, 368, 'Yes is a promise', 'Commit, also after a crash', { on: 4, now: ['4@promise'], wait: '@this' }, k.GREEN, { on: 4, wait: '@can' });
    s += t.duo(456, 488, 368, 'Prepared', 'Ready, but not final', { on: 6, now: ['6@final'], wait: '@nothing' }, '#84749B', { on: 6, wait: '@final' });
    return { s: s, go: {
      0: function () { A.set({}); }, 1: function (mv) { A.set({ w: 'sky', c: 'sky' }); A.drop(mv, 'w', L(1, '@change', -200)); A.drop(mv, 'c', L(1, '@change', -380)); },
      2: function (mv) { A.set({ w: 'violet', c: 'sky' }); A.to(mv, 'w', 'sky', 'violet', L(2, '@writes', 0)); }, 3: function () { A.set({ w: 'violet', c: 'sky' }); }, 4: function () { A.set({ w: 'violet', c: 'sky' }); },
      5: function (mv) { A.set({ w: 'violet', c: 'violet' }); A.to(mv, 'c', 'sky', 'violet', L(5, '@same', 0)); }, 6: function () { A.set({ w: 'violet', c: 'violet' }); }
    } };
  };

  // step 7: the line, then commit
  S[7] = function () {
    var A = t.pair('p7'), s = '';
    s += t.coord({ on: 0, now: ['1@coordinator', '4@coordinator'] }) + A.s + t.yes('w', { on: 0, off: '4@tells', now: ['1@yes'] }) + t.yes('c', { on: 0, off: '4@tells', now: ['1@yes'] }) + t.back('w', { on: 0, off: '4@tells' }) + t.back('c', { on: 0, off: '4@tells' });
    s += t.log({ on: 1, now: ['1@log'], wait: '@writes' }, { on: 1, now: ['1@commit', '2@line', '3@point'], wait: '@line' });
    s += part(label(0, 372, 'Safe on the disk', null, { left: 540 }) + k.tick(518, 372), { on: 2, now: ['2@safe'], wait: '@safe' });
    s += t.duo(456, 412, 368, 'The commit point', 'The payment is decided', { on: 3, now: ['3@commit'], wait: '@commit' }, k.GREEN, { on: 3, wait: '@payment' });
    s += t.out('w', { on: 4, wait: '@tells' }, NAVY) + t.out('c', { on: 4, wait: '@tells' }, NAVY) + t.tagL('Commit', { on: 4, now: ['4@commit'], wait: '@commit' }) + t.tagR('Commit', { on: 4, now: ['4@commit'], wait: '@commit' });
    s += t.sees('w', 'Others still read $100.00', { on: 0, off: '5@shows' }) + t.sees('c', 'Others still read $0.00', { on: 0, off: '5@shows' }) + t.sees('w', 'All read $70.00', { on: 5, wait: '@shows' }, B) + t.sees('c', 'All read $30.00', { on: 5, wait: '@shows' }, B);
    s += t.locked('w', { on: 0, off: '5@opens' }) + t.locked('c', { on: 0, off: '5@opens' }) + t.free('w', { on: 5, wait: '@opens' }) + t.free('c', { on: 5, wait: '@opens' });
    s += t.duo(456, 528, 368, 'Two-phase commit', 'First prepare, then commit', { on: 6, now: ['6@name'], wait: '@prepare' }, NAVY, { on: 6, wait: '@prepare' });
    return { s: s, go: { 0: function () { A.set({ w: 'violet', c: 'violet' }); }, 1: function () { A.set({ w: 'violet', c: 'violet' }); }, 2: function () { A.set({ w: 'violet', c: 'violet' }); }, 3: function () { A.set({ w: 'violet', c: 'violet' }); }, 4: function () { A.set({ w: 'violet', c: 'violet' }); },
      5: function (mv) { A.set({ w: 'mint', c: 'mint' }); A.to(mv, 'w', 'violet', 'mint', L(5, '@change', 0)); A.to(mv, 'c', 'violet', 'mint', L(5, '@change', -200)); }, 6: function () { A.set({ w: 'mint', c: 'mint' }); } } };
  };

  // step 8: one no
  S[8] = function () {
    var A = t.pair('p8', { nc: ['3@payouts'] }), s = '', o = t.OUT('c');
    s += t.coord({ on: 0, now: ['3@coordinator'] }) + A.s + t.log({ on: 0, now: ['3@log'] }) + part(text(512, 310, 'Empty', { c: 'k' }), KP({ on: 0, off: '3@no#2' })) + part(text(512, 310, 'No line', { c: 'k' }), KP({ on: 3, now: ['3@log'], wait: '@no#2' }));
    s += t.out('w', { on: 0, off: '4@tells' }, NAVY) + t.out('c', { on: 0, off: '3@then' }, NAVY) + t.tagL('Prepare', { on: 0, off: '4@tells' }) + t.tagR('Prepare', { on: 0, off: '3@then' });
    s += part(label(X8(), 534, 'The account is closed'), { on: 2, now: ['2@account'], wait: '@account' });
    s += t.back('c', { on: 3, wait: '@answers' }, '#A06353') + part(label(882, 238, 'No'), { on: 3, now: ['3@no'], wait: '@no' });
    s += t.out('w', { on: 4, wait: '@tells' }, NAVY) + t.tagL('Roll back', { on: 4, now: ['4@roll'], wait: '@roll' });
    s += t.sees('w', 'Others read $100.00', { on: 0, off: '5@still' }) + t.sees('w', 'All read $100.00', { on: 5, wait: '@still' }, B) + t.locked('w', { on: 0, off: '5@no' }) + t.free('w', { on: 5, wait: '@no' });
    s += t.duo(456, 386, 368, 'What if one says no?', 'The other one is ready', { on: 1, off: '4@roll', now: ['1@cannot'], wait: '@if' }, RED);
    s += t.duo(456, 386, 368, 'Roll back', 'Remove the prepared change', { on: 4, now: ['4@remove'], wait: '@roll' }, NAVY, { on: 4, wait: '@remove' });
    s += t.duo(456, 512, 368, 'No answer is a no too', 'No line, no payment', { on: 6, now: ['6@answer'], wait: '@answer' }, NAVY, { on: 6, wait: '@line' });
    return { s: s, go: { 0: function () { A.set({ w: 'violet', c: 'sky' }); }, 1: function () { A.set({ w: 'violet', c: 'sky' }); },
      2: function (mv) { A.set({ w: 'violet', c: 'clay' }); if (!mv) return; var a = L(2, '@refuses', -100), q = A.Q.c, way = [[0, q], [a, q, v.IO], [a + 300, Object.assign({}, q, { y: q.y - 6, z: 70 }), v.IO], [a + 900, o]]; v.move(A.id('c', 'sky'), true, way); v.tint(A.id('c', 'sky'), A.id('c', 'clay'), way, a, 240); },
      3: function () { A.set({ w: 'violet', c: 'clay' }); },
      4: function (mv) { A.set({ w: 'slate', c: 'clay' }); if (!mv) return; var a = L(4, '@remove', 0), q = A.Q.w; v.move(A.id('w', 'violet'), true, [[0, q], [a, q, v.IO], [a + 620, Object.assign({}, q, { y: q.y - 84, o: 0 })]]); },
      5: function () { A.set({ w: 'slate', c: 'clay' }); }, 6: function () { A.set({ w: 'slate', c: 'clay' }); } } };
  };
  function X8() { return t.X.c; }
})();
