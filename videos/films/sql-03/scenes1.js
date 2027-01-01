/* Steps 2 to 9: the empty list at work, the party with guests and coats, the two tables, every pair, the join, how many rows, the row with no partner. */
(function () {
  var k = KIT, S = k.S, t = k.tj, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E';

  // step 2: the query at work, the customer who must be there
  S[2] = function () {
    var s = '', X = 300, w = 900;
    s += W.who('Zoe', 176, 300, 1.7, { on: 0, now: ['1@zoe', '6@zoe'] });
    s += part('<rect class="hl" x="' + (X - 7) + '" y="97" width="' + (w + 14) + '" height="96" rx="20"/><rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="82" rx="14"/>' + k.known('cost', X + 46, 145, 50) + text(X + 86, 138, 'Fernpay', B) + text(X + 86, 168, 'Payments of an online shop', { c: 'k' }), KP({ on: 1, off: 2, now: ['1@company'], wait: '@company' }));
    s += t.con(X, 104, w, 6, 'Zoe’s console: the real shop', [
      ['shop=# SELECT name FROM customers WHERE id NOT IN (', { on: 2, now: ['5@customer'], wait: '@sends' }, 0, 0, 's2a', L(2, '@sends', 0) + 60],
      ['shop(#   SELECT customer_id FROM payments', { on: 2, now: ['5@payments'], wait: '@question+900' }], ["shop(#   WHERE paid_on >= '2026-04-01');", { on: 2, now: ['5@april'], wait: '@question+900' }],
      [' name', { on: 2, wait: '@answer' }], ['------', { on: 2, wait: '@answer' }], ['(0 rows)', { on: 2, now: ['2@zero'], wait: '@zero' }]], { on: 2, wait: 0 });
    s += W.who('cu16', X + 70, 470, 1.15, { on: 3, now: ['3@lena'], wait: '@customer' }, { who: 'cu16' }, 'Lena');
    s += t.duo(X + 160, 372, 330, 'Lena left the shop', 'She never paid anything', { on: 3, now: ['3@left'], wait: '@left' }, NAVY, { on: 3, wait: '@never' });
    s += t.duo(X + 520, 372, 380, 'She must be on the list', 'She is not there', { on: 4, now: ['4@lena'], wait: '@must' }, RED, { on: 4, wait: '@not' });
    s += t.duo(X + 160, 492, 740, 'In words', 'Each customer who is not in the payments since April', { on: 5, now: ['5@reads'], wait: '@reads' }, NAVY, { on: 5, wait: '@customer' });
    s += part(label(0, 618, 'Next: a few rows that one can count', null, { left: X + 160 }), { on: 6, now: ['6@small'], wait: '@small' });
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };

  // the party: four guests at the left, the coats at the right
  var GX = [140, 262, 384, 506], GY = 420, CX = [700, 800, 900, 1000, 1100], CN = [1, 2, 3, 3, 3], RY = 176, CY = 268;
  var guests = function (o) { return GX.map(function (x, i) { return t.guest(i, x, GY, 2.1, typeof o === 'function' ? o(i) : o); }).join(''); };
  var tags = function (o) { return GX.map(function (x, i) { var q = typeof o === 'function' ? o(i) : o; return part('<rect class="hl" x="' + (x - 30) + '" y="' + (GY + 24) + '" width="60" height="48" rx="12"/><rect class="sheet" x="' + (x - 24) + '" y="' + (GY + 30) + '" width="48" height="36" rx="7"/><text x="' + x + '" y="' + (GY + 57) + '" text-anchor="middle" style="font-size:25px;font-weight:700">' + (i + 1) + '</text>', KP(q)); }).join(''); };

  // step 3: guests, coats, the same number
  S[3] = function () {
    var s = '';
    s += guests(function (i) { return { on: 1, now: i === 2 ? ['4@guest'] : i === 3 ? ['5@guest'] : [], wait: 120 + i * 260 }; });
    s += tags(function (i) { return { on: 1, now: i === 2 ? ['1@numbers', '3@numbers', '4@guest'] : i === 3 ? ['1@numbers', '5@guest'] : ['1@numbers', '3@numbers'], wait: L(1, '@numbers', -100) + i * 110 }; });
    s += t.rail(650, 1150, RY + 2, { on: 2, wait: '@coats' });
    CX.forEach(function (x, i) { var late = i > 2; s += t.coat(x, CY, 1.18, i, CN[i], { on: late ? 4 : 2, now: late ? ['4@two'] : i === 2 ? ['3@coat', '4@guest'] : ['3@coat'], wait: late ? L(4, '@brought', -100) + (i - 3) * 260 : L(2, '@coats', -100) + i * 150 }); });
    s += part(label(900, 140, 'The coats, in another room'), { on: 2, now: ['2@room'], wait: '@another' });
    // one line for each number, one after the other. Then three lines from guest 3
    var way = function (a, b, v, o, n) { return part('<path d="M' + GX[a] + ',' + (GY + 74) + ' V' + (v - 14) + ' q0,14 14,14 H' + (CX[b] - 14) + ' q14,0 14,-14 V388" fill="none" stroke="#5F7FB8" stroke-width="3.4" stroke-linecap="round"/>', Object.assign({ cls: 'draw keep' }, o)); };
    [['@numbers', '@coat'], ['@coat', '@guest'], ['@guest', 0]].forEach(function (q, i) { s += way(i, i, 522, { on: 3, off: q[1] ? '3' + q[1] : '4@brought', wait: q[0] }); });
    s += [0, 1, 2].map(function (n) { return way(2, 2 + n, 522, { on: 4, wait: L(4, '@brought', 0) + n * 260 }); }).join('');
    s += t.duo(652, 550, 548, 'The same number', 'A coat and its guest belong together', { on: 3, off: '4@guest', now: ['3@together'], wait: '@numbers' }, NAVY, { on: 3, off: '4@guest', wait: '@bring' });
    s += t.duo(652, 550, 250, 'Guest 3', 'Three coats', { on: 4, now: ['4@guest'], wait: '@guest' }, NAVY, { on: 4, wait: '@three#2' }) + t.duo(922, 550, 278, 'Guest 4', 'No coat, but a guest', { on: 5, now: ['5@guest'], wait: '@guest' }, NAVY, { on: 5, wait: '@no' });
    s += part(label(323, 566, 'The list of guests'), { on: 5, now: ['5@list'], wait: '@stands' });
    return { s: s, dy: 0 };
  };

  // step 4: the wet paper and the careful helper
  S[4] = function () {
    var s = '', H = [610, 470];
    s += guests(function (i) { return { on: 0, now: i === 3 ? ['3@guest', '4@hers'] : [] }; }) + tags(function (i) { return { on: 0, now: i === 3 ? ['3@guest'] : [] }; });
    s += t.rail(650, 1220, RY + 2, { on: 0 }); [690, 778, 866, 954, 1042].forEach(function (x, i) { s += t.coat(x, CY, 1.08, i, CN[i], { on: 0 }); });
    s += t.coat(1150, CY, 1.08, 5, '', { on: 1, now: ['1@coat', '3@wet', '4@coat'], wait: '@coat' }, 1) + part(label(1132, 396, 'Wet paper'), { on: 1, now: ['1@wet'], wait: '@wet' });
    s += W.who('cu17', H[0] + 96, 560, 1.15, { on: 2, now: ['2@helper', '3@helper', '4@he', '5@helper'], wait: '@helper' }, { who: 'cu17' }, 'Helper');
    s += t.duo(800, 430, 400, 'Which guests have no coat?', 'The question to the helper', { on: 2, off: 4, now: ['2@guests'], wait: '@which' }, NAVY);
    s += t.duo(800, 430, 400, '“Perhaps this coat is hers”', 'So he does not name guest 4', { on: 4, now: ['4@perhaps'], wait: '@perhaps' }, '#8A94A8', { on: 4, wait: '@not' });
    s += part(label(0, 560, 'He names nobody', null, { left: 800 }), { on: 4, now: ['4@nobody'], wait: '@nobody' });
    s += part(label(0, 606, 'The database does the same', null, { left: 800, icon: 'database' }), { on: 5, now: ['5@database'], wait: '@database' });
    return { s: s, dy: 10 };
  };

  // step 5: the two tables
  S[5] = function () {
    var s = '', A = 80, aw = 300, P = 420, pw = 780, Y = 104, r = function (i) { return Y + 102 + i * 48; }, xs = [34, 150, 388, 560];
    s += W.win(A, Y, aw, 292, 'customers', 'table', { on: 1, now: ['2@customers'], wait: '@customers' }) + part(text(A + 30, r(0) - 10, 'id', { c: 'k' }) + text(A + 100, r(0) - 10, 'name', { c: 'k' }), KP({ on: 2, wait: '@number' }));
    t.N.forEach(function (n, i) { s += part('<rect class="hl" x="' + (A + 10) + '" y="' + (r(i) + 6) + '" width="' + (aw - 20) + '" height="42" rx="8"/>' + text(A + 30, r(i) + 35, '' + (i + 1), B) + text(A + 100, r(i) + 35, n), KP({ on: 2, now: i === 1 ? ['4@ben', '7@ben'] : i === 2 ? ['4@farid'] : i === 3 ? ['7@lena'] : [], wait: L(2, '@row', 0) + i * 120 })); });
    s += W.win(P, Y, pw, 388, 'payments', 'table', { on: 1, now: ['3@payment'], wait: '@payments' }) + ['id', 'customer_id', 'amount', 'paid_on'].map(function (h, i) { return part(text(P + xs[i], r(0) - 10, h, { c: 'k' }), KP({ on: 3, wait: ['@number', '@customer', '@amount', '@day'][i] })); }).join('');
    t.P.forEach(function (p, j) {
      var day = ['2026-05-04', '2026-03-02', '2026-04-11', '2026-05-20', '2026-06-09', '2026-05-05'][j], W0 = ['@number', '@customer', '@amount', '@day'];
      s += part('<rect class="hl" x="' + (P + 10) + '" y="' + (r(j) + 6) + '" width="' + (pw - 20) + '" height="42" rx="8"/>', KP({ on: 3, now: p[0] === 3 ? ['4@farid'] : j === 1 ? ['4@ben', '7@ben'] : j === 5 ? ['5@payment'] : [], wait: '@number' }));
      s += [j + 1, p[0] || '∅', p[1].slice(1), day].map(function (v, i) { return (j === 5 && i === 1) ? part(t.hl(P + xs[1] - 10, r(5) + 10, 52, 30) + t.box(P + xs[1] - 10, r(5) + 10, 52, 34, 'q', 7) + text(P + xs[1] + 16, r(5) + 35, '∅', { a: 'middle', s: 'font-weight:650;fill:#4A5670' }), KP({ on: 3, now: ['5@empty', '6@null'], wait: W0[1] })) : part(text(P + xs[i], r(j) + 35, '' + v, i ? {} : B), KP({ on: 3, wait: L(3, W0[i], -60) + j * 50 })); }).join('');
    });
    s += t.duo(P, 516, 380, '∅ is the sign for null', 'The value is not known', { on: 6, now: ['6@null'], wait: '@null' }, '#8A94A8', { on: 6, wait: '@means' });
    s += t.duo(P + 400, 516, 380, 'The right answer', 'Ben and Lena', { on: 7, now: ['7@right'], wait: '@right' }, GREEN, { on: 7, wait: '@two' }, { s: 'font-weight:650;fill:#1F5F40' });
    s += t.duo(A, 420, aw, 'Zoe’s small shop', '4 people, 6 payments', { on: 1, now: ['1@database'], wait: '@small' }, NAVY, { on: 1, wait: '@four' });
    return { s: s, dy: 0 };
  };

  // the grid: customers as rows, payments as columns. cell(i, j) gives [options, kind] or 0
  var grid = function (X, Y, cw, ch, nw, head, cell, rowO) {
    var s = '', g = 8;
    t.P.forEach(function (p, j) { var x = X + nw + j * (cw + g); s += part(t.hl(x, Y, cw, 44) + t.box(x, Y, cw, 44, p[0] ? '' : 'q') + text(x + cw / 2, Y + 30, p[0] ? '' + p[0] : '∅', { a: 'middle', s: 'font-weight:650' }), KP(head(j))); });
    t.N.forEach(function (n, i) { var y = Y + 56 + i * (ch + g); s += part(t.hl(X, y, nw - 14, ch) + t.box(X, y, nw - 14, ch) + t.badge(X + 26, y + ch / 2, i + 1) + text(X + 52, y + ch / 2 + 8, n, B), KP(rowO(i)));
      t.P.forEach(function (p, j) { [].concat(cell(i, j)).forEach(function (c) { if (!c) return; var x = X + nw + j * (cw + g); s += part(t.hl(x, y, cw, ch) + t.box(x, y, cw, ch, c.kind, 7) + (c.s ? text(x + cw / 2, y + ch / 2 + 8, c.s, { a: 'middle', s: 'font-weight:650;fill:' + t.C[c.kind || ''][2] }) : ''), KP(c.o)); }); }); });
    return s;
  };

  // step 6: all 24 pairs, one after the other
  S[6] = function () {
    var s = '', X = 80, Y = 164, cw = 84, ch = 76, nw = 168;
    s += part(text(X + nw, Y - 20, 'payments: the customer number of each one', { c: 'k' }), KP({ on: 1, now: [], wait: '@amount' })) + part(text(X, Y + 30, 'customers', { c: 'k' }), KP({ on: 1, wait: '@name' }));
    s += grid(X, Y, cw, ch, nw, function (j) { return { on: 1, now: j === 1 ? ['5@payment'] : [], wait: L(1, '@amount', 0) + j * 70 }; }, function (i, j) {
      var at = i === 0 ? L(2, '@beside', -100) + j * 190 : i === 1 ? L(3, '@next', -100) + j * 120 : L(4, '@four', -60) + (i - 2) * 500 + j * 70;
      return { o: { on: i === 0 ? 2 : i === 1 ? 3 : 4, now: i === 0 && j === 1 ? ['5@payment'] : [], wait: at }, s: (i + 1) + ' · ' + (t.P[j][0] || '∅') };
    }, function (i) { return { on: 1, now: [['2@first', '5@asha'], ['3@next'], [], []][i], wait: L(1, '@name', 0) + i * 90 }; });
    var C = 850, w = 350;
    s += t.duo(C, 164, w, 'Two tables', 'Name here, amount there', { on: 1, now: ['1@tables'], wait: '@two' }, NAVY);
    s += t.duo(C, 284, w, 'By hand', 'Each one beside each one', { on: 2, now: ['2@hand'], wait: '@hand' }, NAVY, { on: 2, wait: '@beside' });
    s += t.duo(C, 404, w, '4 × 6 = 24 pairs', 'Every pair', { on: 4, now: ['4@pairs'], wait: '@times' }, NAVY, { on: 4, wait: '@pairs' });
    s += t.duo(C, 524, w, '1 and 2', 'This pair makes no sense', { on: 5, now: ['5@asha'], wait: '@asha' }, RED, { on: 5, wait: '@belongs' });
    return { s: s, dy: 0 };
  };

  // step 7: only the pairs with the same number; the query and its rows
  S[7] = function () {
    var s = '', X = 80, Y = 208, cw = 52, ch = 62, nw = 142, R = 590, rw = 610, q = { on: 4, wait: '@sql' };
    s += W.card(X, 104, 482, ['The two numbers are the same'], { on: 1, now: ['1@same', '3@condition'], wait: '@same' }, GREEN);
    s += grid(X, Y, cw, ch, nw, function () { return { on: 0 }; }, function (i, j) {
      var fit = t.P[j][0] === i + 1, n = [['2@asha'], ['2@ben'], ['2@farid'], []][i];
      return fit ? [{ o: { on: 0, off: '1@same' }, s: '' }, { o: { on: 1, now: n, wait: L(1, '@same', 0) + j * 90 }, kind: 'ok', s: (i + 1) + '' }] : [{ o: { on: 0, off: '1@keep' }, s: '' }, { o: { on: 1, wait: '@keep' }, kind: 'off', s: '' }];
    }, function (i) { return { on: 0, now: [['2@asha'], ['2@ben'], ['2@farid'], []][i] }; });
    s += t.duo(R, 104, rw, 'Asha 1, Ben 1, Farid 3', 'Together: five pairs', { on: 2, off: 3, now: ['2@asha'], wait: '@asha' }, GREEN, { on: 2, off: 3, wait: '@together' });
    s += part(label(X + 241, 584, '1 + 1 + 3 = 5 pairs'), { on: 2, now: ['2@five'], wait: '@together' });
    s += t.duo(R, 104, rw, 'A join', 'All pairs of rows for which a condition is true', { on: 3, off: 4, now: ['3@join'], wait: '@join' }, NAVY, { on: 3, off: 4, wait: '@pairs' });
    s += t.con(R, 104, rw, 14, 'Zoe’s console: the small shop', [
      ['shop=# SELECT c.name, p.id, p.amount', q], ['shop-# FROM customers c', { on: 4, now: ['5@c'], wait: '@sql' }], ['shop-# JOIN payments p', { on: 4, now: ['4@join', '5@p'], wait: '@join' }], ['shop-#   ON p.customer_id = c.id', { on: 4, now: ['4@on'], wait: '@on' }], ['shop-# ORDER BY p.id;', { on: 4, wait: '@on' }]
    ].concat([' name  | id | amount', '-------+----+--------', ' Asha  |  1 |     20', ' Ben   |  2 |     15', ' Farid |  3 |     10', ' Farid |  4 |     30', ' Farid |  5 |     25', '(5 rows)'].map(function (l, i) { return [l, { on: 6, now: i === 7 ? ['6@five'] : [], wait: i === 7 ? '@five' : '@gives' }]; })), { on: 4, wait: '@sql' });
    s += part(label(0, 622, 'A faster way, but the same answer', null, { left: R }), { on: 7, now: ['7@faster'], wait: '@faster' });
    return { s: s, dy: 0 };
  };

  // step 8: one row for each pair
  S[8] = function () {
    var s = '', X = 80, w = 430, Y = 156, rows = [[0, 0], [1, 1], [2, 2], [2, 3], [2, 4]], M = 560;
    s += part(text(X, 132, 'The answer of the join', { c: 'k' }), KP({ on: 0, now: [] }));
    rows.forEach(function (r, i) { s += part(t.hl(X, Y + i * 66, w, 54) + t.box(X, Y + i * 66, w, 54) + text(X + 24, Y + i * 66 + 35, t.N[r[0]], B) + text(X + 190, Y + i * 66 + 35, 'payment ' + (r[1] + 1)) + text(X + w - 20, Y + i * 66 + 35, t.P[r[1]][1], { a: 'end' }), KP({ on: 0, now: i > 1 ? ['1@farid'] : [] })); });
    s += t.duo(M, 104, 640, 'A join can copy a row', 'One row for each pair, not for each customer', { on: 2, now: ['2@copy'], wait: '@copy' }, NAVY, { on: 2, wait: '@pair' });
    [0, 1, 2, 3, 4].forEach(function (i) { var x = M + 62 + i * 129; s += part(t.hl(x - 52, 226, 104, 104) + t.env(x, 262, 1.5) + text(x, 322, t.N[rows[i][0]], { a: 'middle', s: 'font-size:22px;font-weight:600' }), KP({ on: 3, now: i > 1 ? ['3@farid'] : [], wait: L(3, '@letter', 0) + i * 110 })); });
    s += part(label(M + 449, 362, 'Three letters for Farid'), { on: 3, now: ['3@three'], wait: '@three' });
    // the calculation before the run
    var c0 = ['Asha', 'Ben', 'Farid', 'Lena'], v = ['1', '1', '3', '0'];
    s += part('<rect class="hl" x="' + (M - 6) + '" y="396" width="652" height="130" rx="18"/><rect class="sheet" x="' + M + '" y="402" width="640" height="118" rx="13"/>' + text(M + 24, 436, 'Count first', { c: 'k' }), KP({ on: 4, now: ['4@count'], wait: '@count' }));
    c0.forEach(function (n, i) { var x = M + 62 + i * 118; s += part(text(x, 476, v[i], { a: 'middle', s: 'font-size:32px;font-weight:650' }) + text(x, 506, n, { a: 'middle', c: 'k' }) + (i ? text(x - 59, 474, '+', { a: 'middle', s: 'font-size:28px' }) : ''), KP({ on: 4, wait: ['@one', '@one#2', '@three', '@zero'][i] })); });
    s += part(text(M + 500, 474, '=', { a: 'middle', s: 'font-size:28px' }) + text(M + 570, 478, '5', { a: 'middle', s: 'font-size:40px;font-weight:700;fill:#1F5F40' }), KP({ on: 4, now: [], wait: '@five' }));
    s += part(label(0, 572, 'Another number? You do not understand your data yet', null, { left: M }), { on: 5, now: ['5@another'], wait: '@another' });
    return { s: s, dy: 4 };
  };

  // customers left, payments right, the lines between them. P(j), C(i), LN(j): options or [options, kind]
  var map = t.map = function (x1, w1, x2, w2, Y, C, P, LN, dy) {
    var s = '', cy = function (i) { return Y + 41 + i * 104; }, py = function (j) { return Y + j * (dy || 62); }, many = function (q) { return Array.isArray(q) && Array.isArray(q[0]) ? q : [q]; };
    t.P.forEach(function (p, j) { if (p[0]) many(LN(j)).forEach(function (q) { if (q) s += t.link(x1 + w1 + 6, cy(p[0] - 1) + 25, x2 - 6, py(j) + 25, q[0], q[1]); }); });
    t.N.forEach(function (n, i) { many(C(i)).forEach(function (q) { s += t.cu(i, x1, cy(i), w1, q[0], q[1]); }); });
    t.P.forEach(function (p, j) { many(P(j)).forEach(function (q) { s += t.pa(j, x2, py(j), w2, q[0], q[1]); }); });
    return s;
  };

  // step 9: Lena and payment 6 fall out
  S[9] = function () {
    var s = '', G = '#5C9C78', C = 800, w = 400;
    s += map(80, 210, 440, 290, 150, function (i) { return i < 3 ? [{ on: 0 }, 'ok'] : [[{ on: 0, off: '2@lena', now: ['1@lena'] }, ''], [{ on: 2, now: ['2@lena', '4@people'], wait: '@lena' }, 'off']]; }, function (j) { return j < 5 ? [{ on: 0 }, 'ok'] : [[{ on: 0, off: '3@not', now: ['3@payment'] }, ''], [{ on: 3, wait: '@not' }, 'off']]; }, function () { return [{ on: 0 }, G]; });
    s += part(text(80, 132, 'customers', { c: 'k' }) + text(440, 132, 'payments', { c: 'k' }), KP({ on: 0 }));
    s += t.duo(C, 150, w, 'Lena: no payment', 'So she has no pair', { on: 1, now: ['1@lena'], wait: '@no' }, NAVY, { on: 1, wait: '@pair' });
    s += t.duo(C, 268, w, 'A join gives only pairs', 'Lena is not in the answer', { on: 2, now: ['2@join'], wait: '@join' }, RED, { on: 2, wait: '@lena' });
    s += t.duo(C, 386, w, 'Payment 6: number ∅', 'It is not there too', { on: 3, now: ['3@payment'], wait: '@payment' }, RED, { on: 3, wait: '@not' });
    s += t.duo(C, 504, w, 'Zoe looks for these people', 'The ones with no pair', { on: 4, now: ['4@zoe'], wait: '@zoe' }, NAVY, { on: 4, wait: '@no' });
    return { s: s, dy: 4 };
  };
})();
