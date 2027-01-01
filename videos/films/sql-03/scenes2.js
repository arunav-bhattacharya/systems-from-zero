/* Steps 10 to 17: the left join, the condition in the wrong place, exists and not exists, back to the first question, the empty value in the list. */
(function () {
  var k = KIT, S = k.S, t = k.tj, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E', GREY = '#8A94A8', APR = "p.paid_on >= '2026-04-01'";
  var G = { s: 'font-weight:650;fill:#1F5F40' };

  // step 10: the left join
  S[10] = function () {
    var s = '', X = 80, w = 640, R = 760, q = { on: 2, wait: '@left' }, rows = [[0, 0], [1, 1], [2, 2], [2, 3], [2, 4]], y = function (i) { return 152 + i * 62; };
    s += t.duo(X, 104, w, 'A join that keeps each customer', 'Also the ones with no pair', { on: 1, off: 2, now: ['1@join'], wait: '@join' }, NAVY, { on: 1, off: 2, wait: '@also' });
    s += t.con(X, 104, w, 14, 'Zoe’s console', [
      ['shop=# SELECT c.name, p.id, p.amount', q], ['shop-# FROM customers c', { on: 2, now: ['2@table'], wait: '@left' }], ['shop-# LEFT JOIN payments p', { on: 2, now: ['2@join'], wait: '@left' }, 0, 2, 's10a', L(2, '@left', 0) + 120], ['shop-#   ON p.customer_id = c.id', { on: 2, wait: '@names' }], ['shop-# ORDER BY c.id, p.id;', { on: 2, wait: '@names' }]
    ].concat([' name  | id | amount', '-------+----+--------', ' Asha  |  1 |     20', ' Ben   |  2 |     15', ' Farid |  3 |     10', ' Farid |  4 |     30', ' Farid |  5 |     25', ' Lena  |  ∅ |      ∅', '(6 rows)'].map(function (l, i) { return [l, { on: 3, now: i === 7 ? ['4@payment', '5@lena'] : i === 8 ? ['5@six'] : [], wait: i === 7 ? '@then' : i === 8 ? '@then' : '@each' }]; })), { on: 2, wait: '@this' });
    s += part(text(R, 132, 'Left: customers', B), KP({ on: 2, now: [], wait: '@table' })) + part(text(R + 230, 132, 'Right: payments', B), KP({ on: 2, wait: '@table' }));
    rows.forEach(function (r, i) { s += t.cu(r[0], R, y(i), 190, { on: 3, wait: L(3, '@pair', 0) + i * 90 }) + t.pa(r[1], R + 230, y(i), 210, { on: 3, wait: L(3, '@pair', 0) + i * 90 }) + t.link(R + 196, y(i) + 25, R + 224, y(i) + 25, { on: 3, wait: L(3, '@pair', 0) + i * 90 }); });
    s += t.cu(3, R, y(5), 190, { on: 3, now: ['3@left', '5@lena'], wait: '@left' }, 'ok') + t.cell(R + 230, y(5), 210, 50, '∅', { on: 3, now: ['4@empty', '4@null', '6@empty'], wait: '@left' }, 'q');
    s += part(label(0, 560, 'No payment was found for her', null, { left: R }), { on: 6, now: ['6@found'], wait: '@means' });
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };

  // step 11: the filter takes two names away
  S[11] = function () {
    var s = '', X = 80, w = 640, R = 760, rw = 440, y = function (i) { return 218 + i * 66; }, q = { on: 0 };
    s += t.con(X, 104, w, 13, 'Zoe’s console', [['shop=# SELECT c.name, p.id', q], ['shop-# FROM customers c', q], ['shop-# LEFT JOIN payments p', { on: 0, now: ['5@left'] }], ['shop-#   ON p.customer_id = c.id', q], ['shop-# WHERE ' + APR.replace('>', '&gt;'), { on: 1, now: ['1@where', '2@filter'], wait: '@filter' }], ['shop-# ORDER BY c.id, p.id;', { on: 1, wait: '@where' }]
    ].concat([' name  | id', '-------+----', ' Asha  |  1', ' Farid |  3', ' Farid |  4', ' Farid |  5', '(4 rows)'].map(function (l, i) { return [l, { on: 4, now: i > 1 && i < 6 ? ['4@asha'] : [], wait: 0 }]; })), { on: 0 });
    s += t.duo(R, 104, rw, 'The filter', 'The day is 1 April or later', { on: 1, now: ['1@filter', '2@day'], wait: '@filter' }, NAVY, { on: 1, wait: '@where' });
    [['payment 1'], ['∅'], ['payments 3, 4, 5'], ['∅']].forEach(function (v, i) {
      var lost = i === 1 || i === 3; if (!lost) s += t.cu(i, R, y(i), rw, { on: 3, now: ['4@asha'], wait: 0 }, '', v[0]);
      else s += t.cu(i, R, y(i), rw, { on: 3, off: '4@both', now: [i === 1 ? '3@name' : '3@lena'], wait: i === 1 ? '@ben' : '@lena' }, '', v[0]) + t.cu(i, R, y(i), rw, { on: 4, now: i === 3 ? ['5@lena'] : [], wait: '@both' }, 'bad', 'gone');
    });
    s += part(text(R, y(4) + 30, 'What Zoe expects', { c: 'k' }), KP({ on: 3, off: 4, wait: 0 })) + part(text(R, y(4) + 30, 'What she gets', { c: 'k' }), KP({ on: 4, wait: 0 }));
    s += part(label(0, 560, 'Who took Lena away?', null, { left: R }), { on: 5, now: ['5@took'], wait: '@took' });
    return { s: s, dy: 0 };
  };

  // step 12: two stations
  S[12] = function () {
    var s = '', X = 80, R = [[0, '4 May'], [1, '2 March'], [2, '11 April'], [2, '20 May'], [2, '9 June'], [3, '∅']], y = function (i) { return 216 + i * 62; }, M = 500, Z = 850;
    s += part('<rect class="hl" x="74" y="98" width="392" height="98" rx="16"/><rect class="sheet" x="80" y="104" width="380" height="86" rx="12"/>' + text(130, 142, 'LEFT JOIN', B) + text(130, 173, 'Six finished rows', { c: 'k' }), KP({ on: 1, now: ['1@join'], wait: '@join' })) + t.num(106, 134, 1, { on: 1, wait: '@join' });
    s += part('<rect class="hl" x="' + (M - 6) + '" y="98" width="322" height="98" rx="16"/><rect class="sheet" x="' + M + '" y="104" width="310" height="86" rx="12"/>' + text(M + 50, 142, 'WHERE', B) + text(M + 50, 173, 'April or later?', { c: 'k' }), KP({ on: 1, now: ['1@filter', '5@where'], wait: '@filter' })) + t.num(M + 26, 134, 2, { on: 1, wait: '@filter' });
    s += part(text(Z, 142, 'The answer', B) + text(Z, 173, 'Only the rows with a yes', { c: 'k' }), KP({ on: 1, now: [], wait: '@finished' }));
    R.forEach(function (r, i) {
      s += t.cu(r[0], X, y(i), 380, { on: 1, now: i === 1 ? ['2@bens'] : i === 5 ? ['3@lenas'] : [], wait: L(1, '@join', 200) + i * 80 }, '', r[1]);
      if (i !== 1 && i !== 5) s += t.cell(M, y(i), 310, 50, 'Yes', { on: 1, wait: L(1, '@finished', 0) + i * 70 }, 'ok') + t.cu(r[0], Z, y(i), 350, { on: 1, wait: L(1, '@finished', 0) + 260 + i * 70 }, 'ok', r[1]);
    });
    s += t.cell(M, y(1), 310, 50, 'No', { on: 2, now: ['2@not'], wait: '@not' }, 'bad') + t.cu(1, Z, y(1), 350, { on: 2, now: ['2@goes'], wait: '@goes' }, 'off', 'gone');
    s += t.cell(M, y(5), 310, 50, '∅: nobody knows', { on: 3, off: '4@unknown', now: ['3@empty'], wait: '@later' }, 'q') + t.cell(M, y(5), 310, 50, 'Unknown', { on: 4, now: ['4@unknown'], wait: '@unknown' }, 'q') + t.cu(3, Z, y(5), 350, { on: 5, now: ['5@lena'], wait: '@lena' }, 'off', 'gone');
    return { s: s, dy: 6 };
  };

  // step 13: the condition behind ON
  S[13] = function () {
    var s = '', X = 80, w = 560, R = 666, rw = 534, H = 28, q = { on: 1, wait: 0 }, A = APR.replace('>', '&gt;');
    s += t.con(X, 104, w, 15, 'Zoe’s console', [['shop=# SELECT c.name, p.id', q], ['shop-# FROM customers c', q], ['shop-# LEFT JOIN payments p', q], ['shop-#   ON p.customer_id = c.id', { on: 1, now: ['4@on'], wait: 0 }], ['shop-#   AND ' + A, { on: 1, now: ['1@condition', '2@part'], wait: '@moves' }], ['shop-# ORDER BY c.id, p.id;', q]
    ].concat([' name  | id', '-------+----', ' Asha  |  1', ' Ben   |  ∅', ' Farid |  3', ' Farid |  4', ' Farid |  5', ' Lena  |  ∅', '(6 rows)'].map(function (l, i) { return [l, { on: 3, now: i === 3 ? ['3@ben'] : [], wait: 0 }]; })), { on: 1, wait: 0 }, H);
    s += t.duo(R, 104, rw, 'ON: what is a pair', 'Which payments are a partner?', { on: 1, now: ['1@on', '2@partner', '4@on'], wait: '@on' }, GREEN, { on: 1, wait: '@on' });
    s += t.duo(R, 210, rw, 'WHERE: throws finished rows away', 'The April condition does not stand here now', { on: 4, now: ['4@where'], wait: '@where' }, NAVY, { on: 4, wait: '@away' });
    s += t.con(R, 316, rw, 10, 'Only the empty places', [['shop=# SELECT c.name FROM customers c', { on: 5, wait: 0 }], ['shop-# LEFT JOIN payments p ON p.customer_id = c.id'.replace(' ON p.customer_id = c.id', ''), { on: 5, wait: 0 }], ['shop-#   ON p.customer_id = c.id', { on: 5, wait: 0 }], ['shop-#   AND ' + A, { on: 5, wait: 0 }], ['shop-# WHERE p.id IS NULL;', { on: 5, now: ['5@no'], wait: '@asks' }], [' name', { on: 6, wait: 0 }], ['------', { on: 6, wait: 0 }], [' Ben', { on: 6, now: ['6@ben'], wait: 0 }], [' Lena', { on: 6, now: ['6@ben'], wait: 0 }], ['(2 rows)', { on: 6, wait: 0 }]], { on: 5, wait: 0 }, 26);
    return { s: s, dy: 0 };
  };

  // step 14: exists
  S[14] = function () {
    var s = '', GG = '#5C9C78', R = 640, rw = 560, q = { on: 4, wait: '@sql' }, old = { on: 2, wait: '@april' };
    s += part(text(80, 132, 'customers', { c: 'k' }) + text(370, 132, 'payments', { c: 'k' }), KP({ on: 0 }));
    s += t.map(80, 190, 370, 220, 150, function (i) { return [[{ on: 0, off: '3@enough', now: i === 2 ? ['3@farid'] : ['2@customer'] }, ''], [{ on: 3, now: i === 2 ? ['3@yes', '5@farid'] : [], wait: '@enough' }, i === 0 || i === 2 ? 'ok' : 'off']]; },
      function (j) { if (j === 1 || j === 5) return [[{ on: 0, off: '2@april' }, ''], [old, 'off']]; return [[{ on: 0, off: '3@enough', now: j === 2 ? ['3@first'] : [] }, ''], [{ on: 3, wait: '@enough' }, j === 0 || j === 2 ? 'ok' : 'off']]; },
      function (j) { return j === 1 ? [{ on: 0, off: '2@april' }] : j === 0 || j === 2 ? [[{ on: 0, off: '3@enough' }], [{ on: 3, wait: '@enough' }, GG]] : [{ on: 0, off: '3@enough' }]; });
    s += t.duo(R, 104, rw, 'Only a yes or a no', 'Zoe never needed the payments', { on: 1, off: 4, now: ['1@yes'], wait: '@never' }, NAVY);
    s += t.duo(R, 224, rw, 'For each customer', 'Is there a payment since April?', { on: 2, off: 4, now: ['2@payment'], wait: '@asks' }, NAVY, { on: 2, off: 4, wait: '@there' });
    s += t.duo(R, 344, rw, 'Farid: the first payment is enough', 'Nobody looks at the others', { on: 3, off: 4, now: ['3@first'], wait: '@first' }, GREEN, { on: 3, off: 4, wait: '@nobody' });
    s += t.con(R, 104, rw, 10, 'Zoe’s console', [['shop=# SELECT name FROM customers c', q], ['shop-# WHERE EXISTS (', { on: 4, now: ['4@exists'], wait: '@sql' }], ['shop(#   SELECT 1 FROM payments p', q], ['shop(#   WHERE p.customer_id = c.id', q], ['shop(#   AND ' + APR.replace('>', '&gt;') + ');', q], [' name', { on: 5, wait: 0 }], ['-------', { on: 5, wait: 0 }], [' Asha', { on: 5, wait: 0 }], [' Farid', { on: 5, now: ['5@farid'], wait: 0 }], ['(2 rows)', { on: 5, wait: 0 }]], { on: 4, wait: '@sql' });
    s += part(label(0, 500, 'Each name one time', null, { left: R }), { on: 5, now: ['5@one'], wait: '@one' });
    return { s: s, dy: 4 };
  };

  // step 15: not exists
  S[15] = function () {
    var s = '', R = 650, rw = 550, y = function (i) { return 168 + i * 78; }, N = [['1 payment', 0, '3@asha'], ['None', 1, '3@ben'], ['3 payments', 0, '4@farid'], ['None', 1, '4@lena']], end = ['@goes', '@stays', '@goes', '@stays'];
    s += part(text(80, 140, 'customers', { c: 'k' }) + text(296, 140, 'since April', { c: 'k' }), KP({ on: 0 }));
    N.forEach(function (n, i) { var b = +n[2][0], w = n[2].slice(1); s += t.cu(i, 80, y(i), 190, { on: 0, now: [n[2]] }) + t.cell(290, y(i), 160, 50, n[0], { on: b, now: [n[2]], wait: '@' + w.slice(1) }, n[1] ? 'q' : '') + t.cell(470, y(i), 140, 50, n[1] ? 'stays' : 'goes', { on: b, wait: end[i] }, n[1] ? 'ok' : 'off'); });
    s += t.con(R, 104, rw, 10, 'Zoe’s console', [['shop=# SELECT name FROM customers c', { on: 1, wait: 0 }], ['shop-# WHERE NOT EXISTS (', { on: 2, now: ['2@not'], wait: '@sql' }, 0, 1, 's15a', L(2, '@sql', 0) + 80], ['shop(#   SELECT 1 FROM payments p', { on: 2, now: ['2@looks'], wait: '@database' }], ['shop(#   WHERE p.customer_id = c.id', { on: 2, now: ['2@looks'], wait: '@database' }], ['shop(#   AND ' + APR.replace('>', '&gt;') + ');', { on: 2, wait: '@database' }], [' name', { on: 5, wait: 0 }], ['------', { on: 5, wait: 0 }], [' Ben', { on: 5, now: ['5@two'], wait: 0 }], [' Lena', { on: 5, now: ['5@two'], wait: 0 }], ['(2 rows)', { on: 5, wait: 0 }]], { on: 1, wait: 0 });
    s += part('<rect class="hl" x="74" y="494" width="542" height="118" rx="18"/><rect class="sheet" x="80" y="500" width="530" height="106" rx="13"/>' + t.env(134, 553, 1.3) + text(182, 562, 'Ben', B) + t.env(290, 553, 1.3) + text(338, 562, 'Lena', B) + text(588, 562, 'The letter', { a: 'end', c: 'k' }), KP({ on: 5, now: ['5@letter'], wait: '@list' }));
    s += t.duo(R, 500, rw, 'Is there no payment since April?', 'No partner: the name stays', { on: 1, now: ['1@no'], wait: '@no' }, NAVY, { on: 2, wait: '@keeps' });
    return k.typed({ s: s, dy: 0, go: {} }, 5);
  };

  // step 16: the first question on the small tables
  S[16] = function () {
    var s = '', X = 80, w = 640, R = 750, rw = 450, H = 28, y = function (i) { return 104 + i * 118; };
    s += t.con(X, 104, w, 7, 'The first question, small tables', [['shop=# SELECT name FROM customers', { on: 1, wait: '@runs' }], ['shop-# WHERE id NOT IN (', { on: 1, now: ['4@outer'], wait: '@runs' }], ['shop(#   SELECT customer_id FROM payments', { on: 1, now: ['3@inner'], wait: '@runs' }], ["shop(#   WHERE paid_on &gt;= '2026-04-01');", { on: 1, now: ['3@inner'], wait: '@runs' }], [' name', { on: 2, wait: 0 }], ['------', { on: 2, wait: 0 }], ['(0 rows)', { on: 2, now: ['2@zero'], wait: 0 }]], { on: 1, now: ['1@question'], wait: 0 }, H);
    s += t.con(X, 380, w, 7, 'A list by hand', [['shop=# SELECT name FROM customers', { on: 5, wait: '@writes' }], ['shop-# WHERE id NOT IN (1, 3);', { on: 5, now: ['5@one'], wait: '@hand' }], [' name', { on: 5, wait: '@answer' }], ['------', { on: 5, wait: '@answer' }], [' Ben', { on: 5, now: ['5@ben'], wait: '@answer' }], [' Lena', { on: 5, now: ['5@ben'], wait: '@answer' }], ['(2 rows)', { on: 5, wait: '@answer' }]], { on: 5, wait: 0 }, H);
    s += t.duo(R, y(0), rw, 'Zero rows again', 'The cause is in these 6 payments', { on: 2, now: ['2@zero'], wait: '@zero' }, RED, { on: 2, wait: '@cause' });
    s += t.duo(R, y(1), rw, 'The inner part', 'It gives a list of customer numbers', { on: 3, now: ['3@inner'], wait: '@inner' }, NAVY, { on: 3, wait: '@gives' });
    s += t.duo(R, y(2), rw, 'The outer part', 'Who is not in this list?', { on: 4, now: ['4@outer'], wait: '@outer' }, NAVY, { on: 4, wait: '@not' });
    s += t.duo(R, y(3), rw, 'With 1 and 3: Ben and Lena', 'So the idea works', { on: 5, now: ['5@ben'], wait: '@ben' }, GREEN, { on: 5, wait: '@idea' }, G);
    return { s: s, dy: 0 };
  };

  // step 17: the inner part alone
  S[17] = function () {
    var s = '', X = 80, w = 560, R = 670, rw = 530, H = 28;
    s += t.con(X, 104, w, 10, 'Only the inner part', [['shop=# SELECT customer_id FROM payments', { on: 1, now: ['1@inner'], wait: '@runs' }], ["shop-# WHERE paid_on &gt;= '2026-04-01';", { on: 1, now: ['1@inner'], wait: '@runs' }], [' customer_id', { on: 2, wait: 0 }], ['-------------', { on: 2, wait: 0 }]].concat(['1', '3', '3', '3', '∅'].map(function (v, i) { return ['           ' + v, { on: 2, now: i === 4 ? ['2@empty'] : [], wait: ['@one', '@three', '@three#2', '@three#3', '@empty'][i] }]; })).concat([['(5 rows)', { on: 2, wait: '@line' }]]), { on: 1, wait: 0 }, H);
    [1, 3, 3, 3].forEach(function (v, i) { s += t.cell(R + i * 86, 104, 70, 60, '' + v, { on: 2, wait: ['@one', '@three', '@three#2', '@three#3'][i] }); });
    s += t.cell(R + 344, 104, 70, 60, '∅', { on: 2, now: ['2@empty'], wait: '@empty' }, 'q');
    s += t.duo(R, 190, rw, 'The payment with no account', 'Its customer number is not known', { on: 2, now: ['2@payment'], wait: '@payment' }, GREY);
    s += t.con(R, 312, rw, 5, 'Her own list, with an empty value', [['shop=# SELECT name FROM customers', { on: 3, wait: 0 }], ['shop-# WHERE id NOT IN (1, 3, NULL);', { on: 3, now: ['3@null'], wait: '@null' }], [' name', { on: 4, wait: 0 }], ['------', { on: 4, wait: 0 }], ['(0 rows)', { on: 4, now: ['4@zero'], wait: '@zero' }]], { on: 3, wait: 0 }, H);
    s += t.duo(X, 478, w, 'One empty value', 'The full list of names is empty', { on: 4, now: ['4@one'], wait: '@one' }, RED, { on: 4, wait: '@names' });
    return { s: s, dy: 0 };
  };
})();
