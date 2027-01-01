/* Steps 19 to 26: two columns in one order, three questions, the other order, the price, when a scan is right, the whole tree, dos and don'ts, the payment is there. */
(function () {
  var k = KIT, S = k.S, t = k.tl, T = t.T, W = k.work, part = k.part, label = k.label, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED, OK = '#3F8F5F';

  S[19] = function () {
    var s = '', X = function (i) { return 80 + i * 285; }, V = [['shop 1', 'Monday', '@monday'], ['shop 1', 'Tuesday', '@tuesday'], ['shop 2', 'Monday', '@monday#2'], ['shop 2', 'Tuesday', '@tuesday#2']];
    s += W.who('cu12', 176, 206, 1.4, { on: 0, now: ['1@henry'] }, { who: 'cu12' }, 'Henry') + t.cell(300, 104, 900, 62, 'My shop, 24 November: how many payments?', { on: 1, now: ['1@payments'], wait: '@how' }, 'blue');
    s += t.cell(300, 190, 210, 62, 'shop', { on: 2, now: ['2@shop'], wait: '@shop' }, '') + t.cell(530, 190, 210, 62, 'day', { on: 2, now: ['2@day'], wait: '@day' }, '') + t.cell(760, 190, 440, 62, 'which one comes first?', { on: 2, now: ['2@first'], wait: '@which' }, 'blue');
    s += t.tx(80, 322, 'Sorted by the shop, then by the day', { on: 3, now: [], wait: '@sort' }, B);
    // the four rows lie mixed and pale below, and each one goes up to its place at its words
    var M = [1, 3, 0, 2], FY = 508 - 344, one = function (x, y, s) { return t.box(x, y, 265, 62, '') + text(x + 132.5, y + 39.4, s, { a: 'middle', s: 'font-weight:650' }); };
    V.forEach(function (v, i) { s += t.cell(X(i), 344, 265, 62, '', { on: 3, now: [], wait: '@sort' }, 'off') + t.cell(X(i), 414, 265, 62, '', { on: 3, now: [], wait: '@sort' }, 'off'); });
    [3, 2, 1, 0].forEach(function (i) { var v = V[i]; s += part('<g id="k19' + i + '">' + one(X(i), 344, v[0]) + one(X(i), 414, v[1]) + '</g>', KP({ on: 3, now: [], wait: '@two' })) + (i < 3 ? t.arrow('M' + (X(i) + 268) + ',410 h10', X(i) + 281, 410, 'r', { on: 4, wait: V[i + 1][2] }) : ''); });
    var from = function (i) { return [X(M[i]) - X(i), FY]; }, go = { 4: function (mv) { V.forEach(function (v, i) { var at = Math.max(60, L(4, v[2], -550)); t.go('k19' + i, mv, [[0, from(i), .5], [at, from(i), .5], [at + 90, from(i), 1], [at + 560, [0, 0], 1]]); }); } };
    [0, 1, 2, 3, 5].forEach(function (j) { go[j] = function () { V.forEach(function (v, i) { k.fly('k19' + i, false, [[0, j < 4 ? from(i) : [0, 0], j < 4 ? .5 : 1]]); }); }; });
    [0, 1].forEach(function (i) { s += t.cell(X(i), 344, 265, 62, 'shop 1', { on: 5, now: [], wait: '@shop' }, 'ok'); }); [0, 2].forEach(function (i) { s += t.cell(X(i), 414, 265, 62, 'Monday', { on: 5, now: [], wait: '@mondays' }, 'bad'); });
    s += t.cell(80, 516, 550, 62, 'shop 1: side by side', { on: 5, now: ['5@side'], wait: '@side' }, 'ok') + t.cell(650, 516, 550, 62, 'Monday: two places', { on: 5, now: ['5@apart'], wait: '@apart' }, 'bad');
    return { s: s, dy: 0, go: go };
  };

  S[20] = function () {
    var s = '', Y = [180, 276, 372], X = 440, i, d = '', e = '';
    s += t.tx(80, 138, 'The index:', { on: 1, now: [], wait: '@index' }, B) + t.cell(216, 104, 130, 52, 'shop', { on: 1, now: ['1@shop'], wait: '@shop' }, 'blue') + t.cell(356, 104, 130, 52, 'day', { on: 1, now: [], wait: '@shop' }, '') + t.cell(800, 104, 400, 52, 'the table is not read', { on: 2, now: ['2@rows'], wait: '@not' }, 'off');
    ['shop 7, 24 November', 'shop 7, the whole year', 'all shops, 24 November'].map(function (q, i) { s += t.cell(80, Y[i], 330, 70, q, { on: 1, now: [['3@shop'], ['3@year'], ['4@shops']][i], wait: L(1, '@three', i * 200) }, ''); });
    s += t.tiles(X, Y[0] + 4, 4, 42, 34, 62, { on: 3, wait: '@four' }, 'blue') + t.tiles(X, Y[1] + 4, 13, 42, 34, 62, { on: 3, wait: '@thirteen' }, 'blue');
    for (i = 0; i < 30; i++) { var x = X + 8 + i * 18.6; d += 'M' + x + ',' + (Y[2] + 14) + ' V' + (Y[2] + 46) + ' '; e += t.tile(x - 6, Y[2] + 48, 12, 22, 'bad'); }
    s += t.line('M' + (X + 2) + ',' + (Y[2] + 10) + ' H' + (X + 552), { on: 4, wait: '@seven' }, '#C07F6E', 6) + t.line(d, { on: 5, wait: '@goes' }, '#C07F6E', 2.6) + part(e, KP({ on: 5, now: [], wait: '@goes' }));
    [['4 looks', 3, '@four', 'ok'], ['13 looks', 3, '@thirteen', 'ok'], ['7,537 looks', 4, '@seven', 'bad']].forEach(function (q, i) { s += t.cell(1026, Y[i], 174, 70, q[0], { on: q[1], now: [q[1] + q[2]], wait: q[2] }, q[3]); });
    s += t.cell(80, 476, 1120, 52, 'Down the tree for each shop: 2,500 times, and 3 looks each time', { on: 5, now: ['5@times'], wait: '@times' }, '');
    s += t.cell(80, 548, 540, 56, 'Version 18: better than a full scan', { on: 6, now: ['6@better'], wait: '@version' }, 'ok') + t.cell(660, 548, 540, 56, 'This day lies in 2,500 places', { on: 7, now: ['7@places'], wait: '@day' }, 'bad');
    return { s: s, dy: 10 };
  };

  S[21] = function () {
    var s = '', Y = [180, 256, 332], X = [500, 860], w = 340, V = [['shop 7, 24 November', '4', '4'], ['shop 7, the whole year', '13', '1,113'], ['all shops, 24 November', '7,537', '35']];
    var c = function (r, j, o, kind) { return t.cell(X[j], Y[r], w, 62, V[r][j + 1], o, kind); };
    s += t.tx(80, 142, 'Looks at pages', { on: 0, now: [] }, B) + t.cell(X[0], 104, w, 58, 'shop, then day', { on: 0, now: [] }, '') + V.map(function (v, r) { return t.cell(80, Y[r], 400, 62, v[0], { on: 0, now: r === 2 ? ['2@day'] : r === 1 ? ['3@shop'] : ['4@both'] }, ''); }).join('') + [[4, '@both'], [3, '@thirteen'], [2, '@much']].map(function (q, r) { return c(r, 0, { on: 0, off: q.join(''), now: [] }, ''); }).join('');
    s += t.cell(X[1], 104, w, 58, 'day, then shop', { on: 1, now: ['1@day'], wait: '@day' }, 'blue') + c(2, 1, { on: 2, now: ['2@thirty'], wait: '@thirty' }, 'ok') + c(2, 0, { on: 2, now: [], wait: '@much' }, 'bad') + c(1, 1, { on: 3, now: ['3@thousand'], wait: '@thousand' }, 'bad') + c(1, 0, { on: 3, now: ['3@thirteen'], wait: '@thirteen' }, 'ok') + c(0, 0, { on: 4, now: ['4@both'], wait: '@both' }, 'ok') + c(0, 1, { on: 4, now: ['4@both'], wait: '@both' }, 'ok');
    s += t.cell(80, 430, 540, 60, 'No order is right for all questions', { on: 4, now: ['4@right'], wait: '@order' }, '') + t.cell(660, 430, 540, 60, 'Only one column: it must come first', { on: 5, now: ['5@first'], wait: '@column' }, 'blue');
    s += t.cell(80, 512, 1120, 62, 'Each shop looks at its own payments: the shop comes first', { on: 6, now: ['6@first'], wait: '@emma' }, 'ok') + t.ring(X[0], 104, w, 58, { on: 6, now: [], wait: '@emma' });
    return { s: s, dy: 16 };
  };

  // step 22: 1 second = 44 points
  S[22] = function () {
    var s = '', z = 44, X = 776;
    s += t.cell(80, 104, 500, 58, 'One index for each column?', { on: 1, now: ['1@each'], wait: '@why' }, 'blue');
    s += t.cell(80, 288, 150, 66, 'new row', { on: 2, now: ['2@new'], wait: 0 }, 'blue') + [['the table', '@table', ''], ['tree: number', '@tree', ''], ['tree: shop, day', L(2, '@tree', 350), '']].map(function (q, i) { var y = 200 + i * 88; return t.cell(350, y, 230, 66, q[0], { on: 2, now: [i ? '2@tree' : '2@table'], wait: q[1] }, '') + t.arrow('M236,321 C290,321 280,' + (y + 33) + ' 336,' + (y + 33), 340, y + 33, 'r', { on: 2, wait: q[1] }); }).join('');
    s += t.tx(640, 140, '1,000,000 new rows', { on: 3, now: ['3@million'], wait: '@copies' }, B) + t.tx(640, 174, 'the middle one of five runs', { on: 3, now: [], wait: '@one#2' }, { c: 'k' });
    [['no index', 1, '1.0 s', 3, '@one#2', '', 200], ['1 index', 4.9, '4.9 s', 4, '@five', '', 288], ['2 indexes', 8.2, '8.2 s', 4, '@two', 'bad', 376]].forEach(function (q) { var o = { on: q[3], now: [], wait: q[4] }; s += t.tx(640, q[6] + 42, q[0], o, {}) + t.cell(X, q[6], q[1] * z, 66, q[5] ? '6.0 to 10.3 s' : '', Object.assign({}, o, { now: [q[3] + q[4]] }), q[5] || 'blue') + t.tx(X + q[1] * z + 12, q[6] + 42, q[2], o, q[5] ? R : B); });
    s += t.duo(80, 490, 500, '214 MB on the disk', 'Only for this one tree', { on: 5, now: ['5@two'], wait: '@two' }, NAVY, { on: 5, wait: '@one' }) + t.duo(640, 490, 560, 'An index needs a question', 'Make it only when somebody asks this', { on: 6, now: ['6@right'], wait: '@right' }, GREEN, { on: 6, wait: '@asks' });
    return { s: s, dy: 10 };
  };

  // step 23: 0.2 ms = 300 points
  S[23] = function () {
    var s = '', i, H = '';
    s += t.cell(80, 104, 540, 58, 'A scan is good enough', { on: 1, now: ['1@good'], wait: '@scan' }, 'blue') + t.cell(660, 104, 540, 58, 'A scan is better than an index', { on: 1, now: ['1@better'], wait: '@better' }, 'blue');
    s += t.sheet(80, 180, 540, 344, { on: 2, now: ['2@table'], wait: '@small' }) + t.tx(104, 222, 'A small table: 1,000 rows', { on: 2, now: [], wait: '@small' }, B) + t.tx(104, 296, 'Scan', { on: 2, now: [], wait: '@scan' }, {}) + t.cell(190, 260, 300, 56, '', { on: 2, now: ['2@milliseconds'], wait: '@takes' }, 'blue') + t.tx(506, 296, '0.2 ms', { on: 2, now: [], wait: '@takes' }, B) + t.tx(104, 372, 'Index', { on: 3, now: [], wait: '@index' }, {}) + t.cell(190, 336, 72, 56, '', { on: 3, now: ['3@quicker'], wait: '@index' }, 'ok') + t.tx(278, 372, '0.05 ms', { on: 3, now: [], wait: '@index' }, B) + t.cell(104, 432, 492, 60, 'nobody sees the difference', { on: 3, now: ['3@nobody'], wait: '@nobody' }, '');
    s += t.sheet(660, 180, 540, 344, { on: 4, now: ['4@most'], wait: '@other' }) + t.tx(684, 222, 'The sum of 6,000,000 payments', { on: 4, now: ['4@sum'], wait: '@other' }, B) + t.tiles(684, 252, 11, 45.5, 37, 62, { on: 4, wait: '@most' }) + t.tiles(684, 252, 11, 45.5, 37, 62, { on: 5, wait: '@nearly' }, 'blue') + t.cell(684, 334, 492, 50, 'the index is there', { on: 5, off: '6@not', now: ['5@index'], wait: '@index' }, '') + t.cell(684, 334, 492, 50, 'the index is not used', { on: 6, now: ['6@index'], wait: '@not' }, 'off');
    s += t.ter(684, 400, 492, 1, 'Emma’s SQL console', [[' ' + t.green('Seq Scan') + ' on payments (...)', { on: 6, now: ['6@work'], wait: '@order' }]], { on: 6, now: [], wait: '@order' });
    s += t.cell(80, 548, 1120, 62, 'An index is for a few rows out of many', { on: 7, now: ['7@few'], wait: '@index' }, 'ok');
    return { s: s, dy: 8 };
  };

  S[24] = function () {
    var s = '', z = { on: 0, now: [] }, F = { s: 'font-size:22px;font-weight:650' }, veil = function (b) { return '<rect class="own" x="' + (b[0] - 3) + '" y="' + (b[1] - 2) + '" width="' + (b[2] + 6) + '" height="' + (b[3] + 9) + '" rx="10" fill="#fff" fill-opacity=".62"/>'; };
    s += t.tree({ r: z, m: z, l: z, n: z, a: z, t: z });
    s += t.cell(350, 128, 120, 42, 'The root', { on: 1, now: ['1@root'], wait: '@root' }, 'blue', F) + t.ring(T.r[0], T.r[1], T.r[2], T.r[3], { on: 1, now: [], wait: '@root' });
    s += part(veil(T.m[0]), KP({ on: 2, now: [], wait: '@out' })) + part(T.s.map(veil).join(''), KP({ on: 2, off: '4@links', now: [], wait: '@out' })) + part(veil(T.m[2]), KP({ on: 2, off: '5@page', now: [], wait: '@out' })) + t.cell(80, 98, 250, 46, 'Pages of signs', { on: 2, now: ['2@signs'], wait: '@signs' }, 'blue') + t.sg(T.r[0], T.r[1], 300, 0, 'from 4157761: page 11405', 0, { on: 2, now: [], wait: '@leads' }, 'ok') + t.way(T.r, T.m[1], { on: 2, wait: '@leads' }) + t.ring(T.m[1][0], T.m[1][1], 300, 102, { on: 2, now: [], wait: '@page#2' });
    s += t.sg(T.m[1][0], T.m[1][1], 300, 0, 'from 4242307: page 11634', 0, { on: 3, now: [], wait: 0 }, 'ok') + t.way(T.m[1], T.l[1], { on: 3, wait: 0 }) + t.ring(T.l[1][0], T.l[1][1], 256, 134, { on: 3, now: [], wait: '@leaf' }) + t.sg(T.l[1][0], T.l[1][1], 256, 1, '4242424', '(178599, 12)', { on: 3, now: ['3@number', '3@address'], wait: '@number' }, 'ok') + t.line('M700,512 C700,540 570,536 570,576', { on: 3, wait: '@leads' }, OK, 5) + t.tiles(t.TX(7), T.t[1] + 14, 1, 0, 36, 50, { on: 3, wait: '@page' }, 'ok') + t.cell(80, 517, 130, 42, 'The leaves', { on: 3, now: [], wait: '@leaf' }, 'blue', F);
    s += t.duo(660, 566, 540, 'The leaf: a number and its address', 'The address leads to one page of the table', { on: 3, now: ['3@address'], wait: '@address' }, GREEN, { on: 3, wait: '@leads' }, null, 78);
    s += t.links({ on: 4, now: ['4@links'], wait: '@links' }, '#2E5FB4') + t.line('M760,526 H1040 m-10,-9 l10,9 l-10,9', { on: 4, wait: '@way' }, '#2E5FB4', 5) + t.cell(820, 98, 380, 46, 'Many numbers: along the links', { on: 4, now: ['4@links'], wait: '@many' }, 'blue');
    s += [T.s[2], T.s[3]].map(function (b, i) { return t.ring(b[0] + 2, b[1] + 2, b[2] - 4, b[3] - 4, { on: 5, now: [], wait: L(5, '@splits', i * 250) }, '#2E5FB4'); }).join('') + t.sg(T.m[2][0], T.m[2][1], 300, 1, 'one more sign', 0, { on: 5, now: ['5@sign'], wait: '@sign' }, 'blue') + t.cell(820, 154, 380, 46, 'A full page splits', { on: 5, now: ['5@splits'], wait: '@splits' }, 'blue');
    return { s: s, dy: 0 };
  };

  S[25] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Index a column for a few rows', 'A few pages are enough', 1, '@index', '@pages'], ['Put the named column first', 'Its rows stand side by side', 2, '@put', '@rows'], ['Count the pages in the plan', 'The time changes from run to run', 3, '@count', '@time']]);
    col(652, 'Do not', 0, 4, [['Test only with a small table', 'There, a scan is quick too', 4, '@test', '@scan'], ['Make an index on each column', 'Each new row pays for all of them', 5, '@make', '@new'], ['Add an index on the shop alone', 'The index with shop and day is enough', 6, '@add', '@with']]);
    return { s: s, dy: 2 };
  };

  S[26] = function () {
    var s = '';
    s += W.who('cu12', 176, 226, 1.5, { on: 0, now: ['1@henry'] }, { who: 'cu12' }, 'Henry');
    // the phone of the opening again, its upper part: the same field, and now the answer is there at once
    s += W.phone(300, 100, 330, { on: 0, now: [] }, { h: 262, name: 'Fernpay' }) + t.cell(324, 206, 282, 50, '4242424', { on: 1, now: ['1@number'], wait: '@number' }, '') + t.cell(324, 270, 282, 74, '', { on: 1, now: ['1@once'], wait: '@payment' }, 'ok') + t.tx(340, 316, '€53.24', { on: 1, now: [], wait: '@payment' }, { s: 'font-size:26px;font-weight:650;fill:#1F5F40' }) + t.tx(592, 316, 'found at once', { on: 1, now: [], wait: '@once' }, { a: 'end', s: 'font-size:21px;font-weight:650;fill:#1F5F40' });
    s += t.arrow('M646,232 H672', 676, 232, 'r', { on: 2, wait: '@twenty' }) + t.cell(690, 196, 270, 72, '24 November 2026', { on: 2, now: ['2@november'], wait: '@twenty' }, 'ok') + t.arrow('M968,232 H984', 988, 232, 'r', { on: 2, wait: '@customer' }) + t.cell(1000, 196, 200, 72, 'money back', { on: 2, now: ['2@money'], wait: '@customer' }, 'ok');
    s += part(label(0, 336, 'Your turn', null, { left: 690 }), { on: 3, now: ['3@turn'], wait: '@turn' }) + t.cell(80, 392, 540, 62, 'Your slowest search by one column', { on: 3, now: ['3@search'], wait: '@slowest' }, 'blue') + t.cell(660, 392, 540, 62, 'Ask for its plan: EXPLAIN', { on: 3, now: ['3@plan'], wait: '@ask' }, 'blue');
    s += t.duo(80, 480, 540, 'Do you see a scan: Seq Scan?', 'A large table, and only a few rows', { on: 4, now: ['4@scan'], wait: '@scan' }, NAVY, { on: 4, wait: '@large' }) + t.duo(660, 480, 540, 'Has this column an index?', 'Look at the indexes of the table', { on: 5, now: ['5@index'], wait: 0 }, NAVY, { on: 5, wait: '@index' });
    return { s: s, dy: 14 };
  };
})();
