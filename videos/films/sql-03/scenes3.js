/* Steps 18 to 25: the question word by word, why not exists is safe, ten thousand customers, the plan, the four answers, when, dos and don'ts, the letter again. */
(function () {
  var k = KIT, S = k.S, t = k.tj, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, NAVY = k.NAVY, GREEN = k.GREEN, RED = '#C07F6E', GREY = '#8A94A8', GE = '&gt;=';
  var G = { s: 'font-weight:650;fill:#1F5F40' };

  // step 18: four against each value
  S[18] = function () {
    var s = '', D = [['4 is not 1', 'True', 'ok', '@one', '@true'], ['4 is not 3', 'True', 'ok', '@three#2', '@true#2'], ['4 is not ∅', 'Unknown', 'q', '@four', '@unknown']];
    s += t.cu(3, 80, 126, 210, { on: 1, now: ['1@lena', '5@lena'], wait: '@lena' });
    s += t.duo(320, 104, 880, 'Is 4 not in the list?', 'The list: 1, 3, 3, 3, ∅', { on: 1, now: ['1@is'], wait: '@is' }, NAVY);
    D.forEach(function (d, i) { var x = 80 + i * 380, b = i < 2 ? 2 : 3; s += part(t.hl(x, 222, 360, 100) + '<rect class="sheet" x="' + x + '" y="222" width="360" height="100" rx="12"/>' + text(x + 24, 281, d[0], { s: 'font-size:28px;font-weight:650' }), KP({ on: 2, now: [b + d[3]], wait: L(2, '@asks', 0) + i * 160 })) + t.cell(x + 200, 246, 138, 52, d[1], { on: b, wait: d[4] }, d[2]); });
    s += part(t.hl(80, 346, 740, 100) + '<rect class="sheet" x="80" y="346" width="740" height="100" rx="12"/>' + text(104, 405, 'All three must be true', B), KP({ on: 4, now: ['4@all'], wait: '@all' })) + t.cell(640, 370, 158, 52, 'Unknown', { on: 4, now: ['4@full'], wait: '@full' }, 'q');
    s += t.duo(840, 349, 360, 'WHERE keeps only true', 'Lena goes, and Ben too', { on: 5, now: ['5@where'], wait: '@where' }, RED, { on: 5, wait: '@lena' });
    s += t.duo(80, 478, 560, 'Asha and Farid: false', 'Their numbers are in the list', { on: 6, now: ['6@asha'], wait: '@asha' }, RED, { on: 6, wait: '@numbers' });
    s += W.who('cu17', 720, 540, 1.1, { on: 7, now: ['7@helper'], wait: '@careful' }, { who: 'cu17' }, 0) + t.duo(790, 478, 410, 'The careful helper', 'One wet paper, and no name', { on: 7, now: ['7@nobody'], wait: '@careful' }, GREY, { on: 7, wait: '@nobody' });
    s += part(label(0, 606, 'No name is left', null, { left: 80 }), { on: 6, now: ['6@no'], wait: '@no' });
    return { s: s, dy: 0 };
  };

  // step 19: the two questions beside each other
  S[19] = function () {
    var s = '', V = ['1', '3', '3', '3', '∅'], side = function (x, name, q, on, w1, rows) {
      s += part(t.hl(x, 104, 548, 520) + '<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/>' + text(x + 28, 148, name, { s: 'font-size:27px;font-weight:700' }), KP({ on: 1, now: [on + w1], wait: '@question' }));
      s += part(text(x + 28, 194, q, {}), KP({ on: 1, now: [], wait: '@asks' }));
      V.forEach(function (v, i) { var y = 222 + i * 58; s += t.cell(x + 28, y, 64, 46, v, { on: on, wait: L(on, w1, 0) + 260 + i * 80 }, i === 4 ? 'q' : '') + rows(x, y, i); });
    };
    side(80, 'NOT IN', 'Is 4 different from each value?', 2, '@not', function (x, y, i) { return t.cell(x + 120, y, 400, 46, i < 4 ? 'Yes, different' : 'No answer', i < 4 ? { on: 2, wait: L(2, '@each', 0) + i * 90 } : { on: 2, now: ['2@empty'], wait: '@empty' }, i < 4 ? 'ok' : 'q'); });
    side(652, 'NOT EXISTS', 'Is there a payment with number 4?', 3, '@not', function (x, y, i) { return t.cell(x + 120, y, 400, 46, i < 4 ? 'Not this one' : 'Not true: does not count', i < 4 ? { on: 3, wait: L(3, '@payment', 0) + i * 90 } : { on: 4, now: ['4@payment'], wait: '@not' }, i < 4 ? '' : 'q'); });
    s += t.cell(108, 540, 492, 58, 'Unknown: Lena goes', { on: 2, wait: '@answer' }, 'bad') + t.cell(680, 540, 492, 58, 'Nothing found: Lena stays', { on: 5, now: ['5@clear'], wait: '@nothing' }, 'ok');
    return { s: s, dy: 2 };
  };

  // step 20: the large tables, before and after one payment
  S[20] = function () {
    var s = '', X = 80, w = 726, R = 826, rw = 374, y = function (i) { return 104 + i * 107; }, H = 27, Q = ['shop=# SELECT count(*) FROM customers WHERE id NOT IN (', 'shop(#   SELECT customer_id FROM payments', "shop(#   WHERE paid_on " + GE + " '2026-04-01');"];
    s += t.con(X, 104, w, 6, 'Before', Q.map(function (q) { return [q, { on: 3, now: ['3@not'], wait: 0 }]; }).concat([[' count', { on: 3, wait: '@gives' }], ['-------', { on: 3, wait: '@gives' }], ['   400', { on: 3, now: ['3@four'], wait: '@gives' }]]), { on: 3, wait: 0 }, H);
    s += t.con(X, 338, w, 9, 'After one payment with no account', [['shop=# INSERT INTO payments', { on: 4, now: ['4@payment'], wait: '@adds' }, 0, 0, 's20a', L(4, '@adds', 0) + 40], ["shop-#   VALUES (30001, NULL, 12, '2026-05-05');", { on: 4, now: ['4@payment'], wait: '@single' }], ['INSERT 0 1', { on: 4, wait: '@account' }]].concat(Q.map(function (q) { return [q, { on: 4, now: ['4@question'], wait: '@asks' }]; })).concat([[' count', { on: 5, wait: 0 }], ['-------', { on: 5, wait: 0 }], ['     0', { on: 5, now: ['5@zero'], wait: 0 }]]), { on: 4, wait: 0 }, H);
    // the tables as two bars on one scale, and the share that paid
    [['customers', '10,000', 242, '@customers', 1], ['payments', '30,000', 678, '@payments', 1]].forEach(function (q, i) { var v = 130 + i * 118; s += part(t.hl(X, v, w, 100) + '<rect class="sheet" x="' + X + '" y="' + v + '" width="' + w + '" height="100" rx="12"/>' + text(X + 24, v + 38, q[0], B) + text(X + w - 24, v + 38, q[1], { a: 'end', s: 'font-weight:650' }) + '<rect class="own" x="' + (X + 24) + '" y="' + (v + 56) + '" width="' + q[2] + '" height="26" rx="5" fill="#BFD0EE"/>', KP({ on: 1, off: 3, now: ['1' + q[3]], wait: q[3] })); });
    s += part('<rect class="own" x="' + (X + 24) + '" y="186" width="232" height="26" rx="5" fill="#79AF8E"/><rect class="own" x="' + (X + 256) + '" y="180" width="10" height="38" rx="2" fill="#B24A31"/>' + text(X + 284, 207, '400 with no payment since April', { s: 'font-size:22px' }), KP({ on: 2, off: 3, now: [], wait: '@four' }));
    s += t.duo(R, y(0), rw, '10,000 customers', '30,000 payments', { on: 1, off: '6@real', now: ['1@ten'], wait: '@ten' }, NAVY, { on: 1, off: '6@real', wait: '@thirty' });
    s += t.duo(R, y(1), rw, '9,600 paid since April', '400 names must come', { on: 2, now: ['2@nine'], wait: '@nine' }, NAVY, { on: 2, wait: '@four' });
    s += t.duo(R, y(2), rw, 'NOT IN: 400', 'The test says: all is right', { on: 3, now: ['3@four'], wait: '@four' }, NAVY, { on: 3, wait: '@test' });
    s += t.duo(R, y(3), rw, 'NOT IN: 0', 'After one empty value', { on: 5, now: ['5@zero'], wait: 0 }, RED) + t.duo(R, y(4), rw, 'NOT EXISTS: 400', 'Still right', { on: 5, now: ['5@not'], wait: '@not' }, GREEN);
    s += t.duo(R, y(0), rw, 'The real shop', 'One payment with no account', { on: 6, now: ['6@real', '6@fault'], wait: '@real' }, RED, { on: 6, wait: '@account' });
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };

  // step 21: the plan, and the table in memory as places with numbers
  S[21] = function () {
    var s = '', X = 80, w = 730, R = 834, rw = 366, H = 27, q = { on: 2, wait: '@explain' }, p = function (l, now, b, at) { return [l, { on: b || 2, now: now || [], wait: at || '@plan' }]; };
    s += t.duo(X, 104, w, '10,000 × 30,000 = 300 million pairs', 'Must the database try each one?', { on: 1, off: 2, now: ['1@customers'], wait: '@thousand' }, NAVY, { on: 1, off: 2, wait: '@must' });
    s += t.con(X, 104, w, 11, 'The plan for NOT EXISTS', [['shop=# EXPLAIN (COSTS OFF) SELECT name', { on: 2, now: ['2@explain'], wait: '@explain' }], ['shop-# FROM customers c WHERE NOT EXISTS (', q], ['shop(#   SELECT 1 FROM payments p', q], ['shop(#   WHERE p.customer_id = c.id', q], ['shop(#   AND p.paid_on ' + GE + " '2026-04-01');", q],
      p(' Hash Anti Join', ['3@hash']), p('   Hash Cond: (c.id = p.customer_id)'), p('   -&gt;  Seq Scan on customers c', ['5@customer']), p('   -&gt;  Hash', ['4@hash']), p('         -&gt;  Seq Scan on payments p', ['4@payments']), p("               Filter: (paid_on " + GE + " '2026-04-01'::date)")], { on: 2, wait: 0 }, H);
    s += part(label(0, 488, 'Anti join: keep the rows with no partner', null, { left: X }), { on: 3, now: ['3@anti'], wait: '@anti#2' });
    s += t.con(X, 518, w, 2, 'The plan for NOT IN: no join', [[' Seq Scan on customers', { on: 6, now: ['6@no'], wait: '@plan' }], ['   Filter: (NOT (ANY (id = (hashed SubPlan 1).col1)))', { on: 6, now: ['6@empty'], wait: '@plan' }]], { on: 6, wait: '@not' }, H);
    // the hash table: four places of the small shop
    s += W.win(R, 104, rw, 330, 'Hash table in memory', 'memory', { on: 4, now: ['4@memory'], wait: '@hash' });
    [['1', ['$20']], ['2', []], ['3', ['$10', '$30', '$25']], ['4', []]].forEach(function (v, i) { var y = 166 + i * 64; s += part(t.hl(R + 20, y, rw - 40, 52) + t.box(R + 20, y, rw - 40, 52, 'off') + t.badge(R + 48, y + 26, v[0]), KP({ on: 4, now: i === 3 ? ['5@place'] : [], wait: '@hash' })); v[1].forEach(function (a, j) { s += t.cell(R + 80 + j * 84, y + 7, 74, 38, a, { on: 4, now: [], wait: L(4, '@payments', 300) + i * 160 + j * 120 }); }); });
    s += part(text(R + 84, 166 + 3 * 64 + 34, 'nothing here', { c: 'k' }), KP({ on: 5, now: [], wait: '@place' }));
    s += t.cu(3, R, 458, rw, { on: 5, now: ['5@name'], wait: '@each' }, '', '') + t.cu(3, R, 458, rw, { on: 5, wait: '@stays' }, 'ok', 'stays') + part(text(R, 540, 'The example: our small shop', { c: 'k' }), KP({ on: 4, now: [], wait: '@place' }));
    return { s: s, dy: 2 };
  };

  // step 22: four answers, one picture
  S[22] = function () {
    var s = '', GG = '#5C9C78', w = 300, h = 252, X = [590, 906], Y = [104, 372];
    s += part(text(80, 132, 'customers', { c: 'k' }) + text(336, 132, 'payments of the year', { c: 'k' }), KP({ on: 0 }));
    s += t.map(80, 180, 336, 210, 150, function (i) { return [{ on: 0, now: i === 3 ? ['3@customer', '5@lena'] : i === 2 ? ['2@farid'] : [] }, i < 3 ? 'ok' : '']; }, function (j) { return [{ on: 0 }, j < 5 ? 'ok' : 'q']; }, function () { return [{ on: 0 }, GG]; });
    var card = function (i, name, n, b, w1, rows) { var x = X[i % 2], y = Y[i >> 1]; s += part(t.box(x, y, w, h, 'off', 13) + text(x + w / 2, y + h / 2 + 8, name, { a: 'middle', s: 'font-size:26px;font-weight:650;fill:#4A5670' }), KP({ on: 1, off: b + w1, now: [], wait: L(1, '@four', 0) + i * 160 })); s += part(t.hl(x, y, w, h) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="13"/><path class="own" d="M' + x + ',' + (y + 46) + ' v-33 a13,13 0 0 1 13,-13 h' + (w - 26) + ' a13,13 0 0 1 13,13 v33 Z" fill="#E6ECF8"/>' + text(x + 18, y + 32, name, B) + text(x + w - 18, y + 32, n, { a: 'end', c: 'k' }), KP({ on: b, now: [b + w1], wait: w1 })); rows.forEach(function (r, q) { s += part('<rect class="hl" x="' + (x + 8) + '" y="' + (y + 52 + q * 32) + '" width="' + (w - 16) + '" height="32" rx="6"/>' + text(x + 18, y + 76 + q * 32, r[0], { s: 'font-size:22px' }) + text(x + w - 18, y + 76 + q * 32, r[1], { a: 'end', s: 'font-size:22px' }), KP({ on: b, now: r[2] ? [r[2]] : [], wait: L(b, w1, 0) + 200 + q * 90 })); }); };
    var P = [['Asha', '$20'], ['Ben', '$15'], ['Farid', '$10', '2@farid'], ['Farid', '$30', '2@farid'], ['Farid', '$25', '2@farid']];
    card(0, 'JOIN', '5 rows', 2, '@join', P); card(1, 'LEFT JOIN', '6 rows', 3, '@left', P.map(function (r) { return [r[0], r[1]]; }).concat([['Lena', '∅', '3@no']]));
    card(2, 'EXISTS', '3 rows', 4, '@exists', [['Asha', ''], ['Ben', ''], ['Farid', '', '4@farid']]); card(3, 'NOT EXISTS', '1 row', 5, '@not', [['Lena', '', '5@lena']]);
    return { s: s, dy: 2 };
  };

  // step 23: what one row of the answer is
  S[23] = function () {
    var s = '', y = function (i) { return 158 + i * 96; }, R = [['A payment, with the name of its customer', 'JOIN', 2, '@payment', '@join'], ['The same, and customers with no payment too', 'LEFT JOIN', 3, '@customers', '@left'], ['A customer, and only yes or no', 'EXISTS, NOT EXISTS', 4, '@customer', '@take']];
    s += part(text(104, 136, 'One row of your answer is ...', B), KP({ on: 1, now: [], wait: '@ask' })) + part(text(750, 136, 'Take', B), KP({ on: 1, now: [], wait: '@take' }));
    R.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 82) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="82" rx="12"/>' + text(154, y(i) + 50, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 41, i + 1, { on: r[2], wait: 0 }) + t.cell(750, y(i) + 15, 426, 52, r[1], { on: r[2], wait: r[4] }, 'ok'); });
    s += t.duo(80, 470, 640, 'And NOT IN?', 'Only for a list that you typed, with no empty value', { on: 5, now: ['5@not'], wait: '@not' }, NAVY, { on: 5, wait: '@fine' }) + t.cell(750, 490, 426, 52, "NOT IN ('failed', 'pending')", { on: 5, wait: '@short' }, 'ok');
    s += t.duo(80, 200, 560, 'Ask this first', 'What is one row of my answer?', { on: 1, off: 2, now: ['1@first'], wait: '@first' }, NAVY, { on: 1, off: 2, wait: '@row' });
    return { s: s, dy: 2 };
  };

  // step 24: dos and don'ts
  S[24] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part((good ? text(x + 30, y + 104, r[1], { c: 'k' }) : i ? '<g transform="translate(' + (x + 41) + ' ' + (y + 96) + ') scale(.8)">' + k.tick(0, 0) + '</g>' + text(x + 62, y + 104, r[1], G) : text(x + 30, y + 104, r[1], { c: 'k' })), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Count the pairs before a join', 'One customer can come three times', 1, '@count', '@one'], ['Condition on the second table: in ON', 'WHERE removes the empty rows', 2, '@condition', '@where'], ['NOT EXISTS for “no partner”', 'An empty value cannot break it', 3, '@not', '@empty']]);
    col(652, 'Do not', 0, 4, [['NOT IN with a question inside', 'One empty value gives zero rows', 4, '@not#2', '@one'], ['DISTINCT to hide the copies', 'First find out why they are there', 5, '@copies', '@first'], ['Trust an answer with zero rows', 'Look for one name that you know', 6, '@trust', '@look']]);
    return { s: s, dy: 2 };
  };

  // the zip of the opening: customers left, payments right. Also in step 25
  S[25] = function () {
    var s = '', Z = [1012, 142], full = [0, 2, 3, 5, 7], i;
    s += W.who('Zoe', 160, 236, 1.45, { on: 0, now: ['1@zoe'] });
    s += t.duo(290, 104, 420, 'NOT EXISTS', '400 names on the list', { on: 1, now: ['1@exists'], wait: '@not' }, GREEN, { on: 1, wait: '@four' }, G);
    s += W.who('cu16', 350, 322, 1.05, { on: 2, now: ['2@lena'], wait: '@lena' }, { who: 'cu16' }, 'Lena') + part(t.hl(430, 262, 280, 100) + '<rect class="sheet" x="430" y="262" width="280" height="100" rx="12"/>' + t.env(482, 312, 1.35) + text(536, 320, 'Her letter', B), KP({ on: 2, now: ['2@letter'], wait: '@letter' }));
    // the zip
    s += part('<rect class="hl" x="' + (Z[0] - 196) + '" y="98" width="392" height="334" rx="18"/>' + t.zipTape(Z[0], 104, 322), KP({ on: 3, now: ['3@zip'], wait: '@join' }));
    for (i = 0; i < 8; i++) { var has = full.indexOf(i) >= 0, y = Z[1] - 14 + i * 38; s += part(t.zipTooth(Z[0], y, 0, has ? 'ok' : 'mark'), KP({ on: 3, wait: has ? '@holds' : '@teeth' })); if (has) s += part(t.zipTooth(Z[0], y + 19, 1, 'ok'), KP({ on: 3, wait: '@holds' })); }
    s += part(text(Z[0] - 178, 454, 'customers', { c: 'k' }) + text(Z[0] + 178, 454, 'payments', { a: 'end', c: 'k' }), KP({ on: 3, now: [], wait: '@join' })) + part(label(0, 414, 'No partner: ask for them', null, { left: 430 }), { on: 3, now: ['3@ask'], wait: '@ask' });
    k.dir = 'my-project';
    s += W.term(80, 470, 1120, 92, 'In your project', { on: 4, now: ['4@turn'], wait: '@your' });
    s += W.typ('s25a', 92, 536, 1096, "$ git grep -niE \"not in *\\( *(select|$)\"", { on: 4, now: ['4@search'], wait: '@search' }, L(4, '@search', 0), 42);
    s += part(label(0, 606, 'Can this column be empty?', null, { left: 80 }), { on: 5, now: ['5@empty'], wait: '@column' }) + part(label(0, 606, 'Compare it with NOT EXISTS', null, { left: 470 }), { on: 5, now: ['5@compare'], wait: '@exists' });
    return k.typed({ s: s, dy: 2, go: {} }, 5);
  };
})();
