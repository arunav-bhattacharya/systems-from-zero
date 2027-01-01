/* Steps 10 to 18: the slow plan, three processes, four numbers, why the database says no, the date in front, the shop in front, the rule, the amount in the index, an index for some rows. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED, OK = '#3F8F5F', CL = '#B4553F';
  var TITLE = 'Grace’s SQL console', COPY = 'Grace’s SQL console: a copy of the database', SIX = t.SIX, MON = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  var SS = '-&gt;  Parallel ' + t.red('Seq Scan') + ' on payments (... rows=133.33 loops=3)', K21 = { s: 'font-size:21px;fill:#4A5670' };
  ['CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at);'].forEach(function (q) { k.LINES[q] = t.sql(q); });

  S[10] = function () {
    var s = '', X = 210, i, o = function (now) { return { on: 1, now: now || [], wait: '@december' }; };
    s += t.ter(80, 104, 1120, 9, TITLE, [[t.sql('EXPLAIN (ANALYZE, COSTS OFF) SELECT paid_at, amount FROM payments WHERE shop_id = 1000'), { on: 1, now: ['1@plan'], wait: '@asks' }], [t.sql("  AND paid_at &gt;= '2026-12-01' AND paid_at &lt; '2027-01-01' ORDER BY paid_at DESC;"), { on: 1, now: [], wait: '@asks' }], [' Gather Merge (... rows=400.00 loops=1)', o(['4@together'])], ['   ...', o()], ['   -&gt;  Sort (... rows=133.33 loops=3)', o(['4@sort'])], ['         Sort Key: paid_at DESC', o()], ['         ' + SS, o(['2@lowest', '3@read'])], ['               Filter: (... AND (shop_id = 1000))', o(['3@look'])], ['               ...', o()]], { on: 0, now: [] });
    s += t.cell(80, 446, 540, 48, 'Seq = sequential: one after the other', { on: 2, now: ['2@sequential'], wait: '@seq#2' }, 'blue');
    s += t.tx(80, 544, 'The table', { on: 3, now: [], wait: '@read' }, B) + t.tiles(X, 510, 33, 30.1, 24, 52, { on: 3, wait: '@read' });
    for (i = 0; i < 33; i++) s += t.tiles(X + i * 30.1, 510, 1, 0, 24, 52, { on: 3, wait: L(3, '@start', i * 75) }, 'bad');
    s += t.line('M' + X + ',573 H1194 m-9,-8 l9,8 l-9,8', { on: 3, wait: '@start' }, CL, 3.4);
    s += t.cell(660, 446, 540, 48, 'Above it: sort, and put together', { on: 4, now: ['4@sort'], wait: '@above' }, '');
    s += t.cell(80, 596, 1120, 48, 'payments_customer_idx: in no line of this plan', { on: 5, now: ['5@name'], wait: '@name' }, 'off');
    return { s: s, dy: -2 };
  };

  S[11] = function () {
    var s = '', Y = function (i) { return 342 + i * 52; }, i;
    s += t.ter(80, 104, 1120, 3, TITLE, [['         ' + SS, { on: 0, now: ['1@rows', '2@loops'] }], ['               ...', { on: 0, now: [] }], ['               Rows Removed by Filter: ' + t.red('3333200'), { on: 5, now: ['5@removed'], wait: 0 }]], { on: 0, now: [] });
    s += t.cell(80, 272, 360, 50, 'the plan: 133 rows', { on: 1, now: ['1@plan'], wait: '@plan' }, '') + t.cell(460, 272, 360, 50, 'the statement: 400 rows', { on: 1, now: ['1@statement'], wait: '@statement' }, '') + t.cell(840, 272, 360, 50, 'loops=3: it ran 3 times', { on: 2, now: ['2@three'], wait: '@three' }, 'blue');
    s += [0, 1, 2].map(function (i) { var o = { on: 2, off: '3@three', now: [], wait: L(2, '@three', i * 180) }; return t.tx(80, Y(i) + 29, 'Run ' + (i + 1), o, B) + t.cell(210, Y(i), 460, 42, 'the same step', o, 'off'); }).join('');
    [0, 1, 2].forEach(function (i) { var w = L(3, '@three', i * 180); s += t.tx(80, Y(i) + 29, 'Process ' + (i + 1), { on: 3, now: [], wait: w }, B) + t.tiles(210, Y(i), 15, 31, 26, 42, { on: 3, wait: L(3, '@part', i * 180) }) + t.tiles(210, Y(i), 15, 31, 26, 42, { on: 5, wait: L(5, '@read', i * 120) }, 'bad') + t.cell(700, Y(i), 220, 42, '133.33 rows', { on: 4, now: [], wait: L(4, '@average', i * 120) }, 'ok') + t.cell(940, Y(i), 260, 42, '3,333,200 rows', { on: 6, now: [], wait: L(6, '@each', i * 120) }, 'bad'); });
    s += t.cell(80, 512, 540, 52, '133.33 × 3 = 400 rows stay', { on: 4, now: ['4@four'], wait: '@multiply' }, 'ok') + t.cell(660, 512, 540, 52, '3,333,200 × 3 = 9,999,600 removed', { on: 6, now: ['6@together'], wait: '@together' }, 'bad');
    s += t.cell(80, 582, 1120, 52, '400 + 9,999,600 = 10,000,000 rows: the whole table', { on: 6, now: ['6@ten'], wait: '@nearly' }, '');
    return { s: s, dy: 0 };
  };

  S[12] = function () {
    var s = '', Y = function (i) { return 178 + i * 84; }, X = [620, 920], w = 280, Q = [['Rows', 'How many come out?', '@rows', 2, '14', '400'], ['Loops', 'How many times did it run?', '@loops', 2, '1', '3'], ['Rows Removed', 'How many are read for nothing?', '@removed', 3, '0', '9,999,600'], ['Buffers', 'How many pages did it use?', '@buffers', 3, '18', '222,272']];
    s += t.tx(80, 144, 'Four numbers of each step', { on: 0, now: [] }, { s: 'font-size:26px;font-weight:650' });
    s += t.cell(X[0], 104, w, 58, 'customer 4242', { on: 4, now: ['4@customer'], wait: '@customer' }, '') + t.cell(X[1], 104, w, 58, 'the statement', { on: 5, now: ['5@statement'], wait: '@statement' }, '');
    s += Q.map(function (q, i) { return t.num(97, Y(i) + 35, i + 1, { on: 0 }) + t.cell(130, Y(i), 450, 70, '', { on: 0, off: q[3] + q[2], now: [] }, 'off') + t.duo(130, Y(i), 450, q[0], q[1], { on: q[3], now: [q[3] + q[2]], wait: q[2] }, NAVY, { on: q[3], wait: L(q[3], q[2], 350) }, null, 72); }).join('');
    s += t.cell(X[0], Y(0), w, 70, '14', { on: 4, now: [], wait: '@customer' }, '') + t.cell(X[0], Y(1), w, 70, '1', { on: 4, now: [], wait: '@customer' }, '') + t.cell(X[0], Y(3), w, 70, '18', { on: 4, now: ['4@eighteen'], wait: '@eighteen' }, 'ok') + t.cell(X[0], Y(2), w, 70, '0', { on: 4, now: ['4@no'], wait: '@threw' }, 'ok');
    s += t.two(X[1], Y(0), w, 70, '400', '133.33 × 3', { on: 5, now: [], wait: '@statement' }, '') + t.cell(X[1], Y(1), w, 70, '3', { on: 5, now: [], wait: '@statement' }, '') + t.cell(X[1], Y(3), w, 70, '222,272', { on: 5, now: ['5@hundred'], wait: '@two' }, 'bad') + t.two(X[1], Y(2), w, 70, '9,999,600', '3,333,200 × 3', { on: 6, now: ['6@removed'], wait: '@removed' }, 'bad');
    s += t.cell(80, 530, 1120, 62, 'Many removed rows: here, a good index can help', { on: 6, now: ['6@help'], wait: '@hint' }, 'blue');
    return { s: s, dy: 12 };
  };

  S[13] = function () {
    var s = '', sy = 330, gx = [80, 356, 552], gy = [440, 496], LW = 260;
    s += t.ter(80, 104, 1120, 4, COPY, [[t.sql('SET enable_seqscan = off;'), { on: 1, now: ['1@forbids'], wait: '@copy' }], [' ...', { on: 2, now: [], wait: '@uses' }], ['   -&gt;  Index Scan using payments_customer_idx on payments (... rows=400.00 loops=1)', { on: 2, now: ['2@uses'], wait: '@uses' }], ['         Buffers: shared ' + t.red('hit=19 read=49655') + ' written=14', { on: 3, now: ['3@pages'], wait: 0 }]], { on: 0, now: [] });
    s += t.cell(80, 312, 1120, 56, 'The index is there. Why does the database not take it?', { on: 1, off: '2@reads', now: ['1@why'], wait: '@why' }, 'blue') + t.cell(80, 384, 1120, 56, 'For this test only: no Seq Scan', { on: 1, off: '2@reads', now: ['1@forbids'], wait: '@forbids' }, 'off');
    s += t.tx(80, 316, 'The index', { on: 2, now: [], wait: '@reads' }, B) + t.strip(80, sy, 1122, 46, 40, { on: 2, wait: '@reads' }) + t.marks(80, sy, 1122, 46, 40, { on: 2, wait: L(2, '@reads', 150) }) + t.line('M80,' + (sy + 56) + ' H1194 m-9,-8 l9,8 l-9,8', { on: 2, wait: '@first' }, CL, 3.4) + t.tx(1168, 314, '49,674 pages', { on: 3, now: ['3@fifty'], wait: '@fifty' }, Object.assign({ a: 'end' }, R));
    // the guess and the real time of both ways
    s += t.tx(gx[0], 426, 'The way', { on: 4, now: [], wait: '@way' }, K21) + t.cell(gx[0], gy[0], LW, 48, 'The table: in order', { on: 4, now: ['4@order'], wait: '@table' }, '') + t.cell(gx[0], gy[1], LW, 48, 'The index: jumps', { on: 4, now: ['4@jumps'], wait: '@jumps' }, '');
    s += t.cell(80, 552, 656, 44, '1 jump counts as 4 pages in order', { on: 5, now: ['5@four'], wait: '@four' }, 'blue');
    s += t.tx(gx[1], 426, 'The guess (points)', { on: 5, now: [], wait: '@guessed' }, K21) + t.cell(gx[1], gy[0], 184, 48, '296,000', { on: 5, now: [], wait: '@guessed' }, '') + t.cell(gx[1], gy[1], 184, 48, '325,000', { on: 5, now: ['5@more'], wait: '@index' }, 'blue');
    s += t.tx(gx[2], 426, 'The real time', { on: 6, now: [], wait: '@wrong' }, K21) + t.cell(gx[2], gy[0], 184, 48, '2.6 s', { on: 6, now: [], wait: '@wrong' }, '') + t.cell(gx[2], gy[1], 184, 48, '0.3 s', { on: 6, now: ['6@quicker'], wait: '@quicker' }, 'ok');
    s += t.cell(80, 604, 656, 44, '50,000 pages: too many for 400 rows', { on: 6, now: ['6@too'], wait: '@but' }, 'bad');
    // the table for the tests: one customer
    s += t.sheet(764, 404, 436, 244, { on: 7, now: ['7@table'], wait: '@table' }) + t.tx(788, 442, 'The table for the tests', { on: 7, now: [], wait: '@table' }, B) + t.tx(788, 476, 'the same index, one customer', { on: 7, now: ['7@one'], wait: '@one' }, { c: 'k' });
    s += t.cell(788, 496, 176, 52, 'customer 1', { on: 7, now: ['8@customer'], wait: '@one' }, '') + t.arrow('M970,522 H988', 994, 522, 'r', { on: 8, wait: '@then' }) + t.cell(1002, 496, 174, 52, 'shop 1000', { on: 8, now: ['8@shop'], wait: '@shop' }, 'ok') + t.cell(788, 568, 388, 56, '7 pages: quick', { on: 8, now: ['8@quick'], wait: '@quick' }, 'ok');
    return { s: s, dy: -4 };
  };

  var months = function (y, h, o, kind, skip) { var s = ''; MON.forEach(function (m, i) { if (i === skip) return; s += t.cell(80 + i * 93.6, y, 90.4, h, m, Object.assign({ now: [] }, o), kind, { s: 'font-size:21px;font-weight:600;fill:#22304F' }); }); return s; }, DX = 80 + 11 * 93.6;
  S[14] = function () {
    var s = '', by = 524;
    // the old index with its three columns; the customer goes out
    var od = { on: 0, off: '2@try', now: [] };
    s += t.tx(80, 190, 'The old index: payments_customer_idx', od, B) + ['customer_id', 'shop_id', 'paid_at'].map(function (q, i) { return t.num(97 + i * 380, 250, i + 1, od) + t.cell(124 + i * 380, 212, 316, 76, q, od, ''); }).join('');
    s += t.cell(124, 212, 316, 76, 'customer_id', { on: 1, off: '2@try', now: ['1@customer'], wait: '@without' }, 'off') + t.line('M150,250 H414', { on: 1, off: '2@try', wait: '@without' }, CL, 3.4) + t.cell(504, 318, 696, 60, 'Two columns are left. Which one comes first?', { on: 1, off: '2@try', now: ['1@two', '2@which'], wait: '@two' }, 'blue');
    s += t.cell(80, 104, 320, 48, 'customer_id', { on: 2, now: [], wait: L(2, '@try', 200) }, 'off') + t.cell(474, 104, 326, 48, 'paid_at', { on: 2, now: ['2@date'], wait: L(2, '@try', 200) }, '') + t.cell(874, 104, 326, 48, 'shop_id', { on: 2, now: [], wait: L(2, '@try', 200) }, '') + t.num(446, 128, 1, { on: 2, wait: '@date' }) + t.num(846, 128, 2, { on: 2, wait: L(2, '@date', 300) });
    s += t.ter(80, 168, 1120, 6, COPY, [[t.sql('CREATE INDEX payments_day_shop ON payments (paid_at, shop_id);'), { on: 2, now: ['2@date'], wait: L(2, '@try', 200) }], [' ...', { on: 3, now: [], wait: 0 }], [' Index Scan Backward using payments_day_shop on payments (... rows=400.00 loops=1)', { on: 3, now: ['3@index'], wait: '@plan' }], ['   Index Cond: ((paid_at &gt;= ...) AND (paid_at &lt; ...) AND (shop_id = 1000))', { on: 3, now: ['3@columns'], wait: L(3, '@plan', 150) }], ['   ...', { on: 3, now: [], wait: L(3, '@plan', 250) }], ['   Buffers: shared ' + t.red('hit=3652'), { on: 4, now: ['4@pages'], wait: '@look' }]], { on: 2, now: [], wait: L(2, '@try', 200) });
    s += t.tx(80, 438, 'The index, sorted by the day', { on: 5, now: [], wait: 0 }, B) + months(450, 38, { on: 5, wait: 0 }, '') + t.cell(DX, 450, 90.4, 38, 'Dec', { on: 5, now: [], wait: '@december' }, 'blue', { s: 'font-size:21px;font-weight:650;fill:#22304F' });
    s += t.zoom(DX, DX + 90.4, 489, 80, 1200, by, { on: 5, wait: L(5, '@december', 200) }) + t.cell(80, by, 1120, 46, '', { on: 5, now: [], wait: L(5, '@december', 200) }, 'blue') + part([.03, .11, .17, .29, .35, .46, .52, .61, .74, .8, .88, .96].map(function (q) { return '<rect class="own" x="' + (80 + q * 1120) + '" y="' + (by + 5) + '" width="7" height="36" rx="2.500" fill="#3F8F5F"/>'; }).join(''), KP({ on: 5, now: [], wait: '@mixed' })) + t.tx(1200, 438, 'green: shop 1000, blue: all other shops', { on: 5, now: [], wait: '@mixed' }, { a: 'end', s: 'font-size:21px;font-weight:650;fill:#1F5F40' });
    s += t.line('M1194,' + (by + 58) + ' H84 m9,-8 l-9,8 l9,8', { on: 6, wait: '@goes' }, CL, 3.4) + t.cell(80, 598, 540, 48, '849,315 entries read, for 400 rows', { on: 6, now: ['6@entries'], wait: '@nearly' }, 'bad') + t.cell(660, 598, 540, 48, 'Look at the pages, not at the name', { on: 7, now: ['7@pages'], wait: '@always' }, 'blue');
    return { s: s, dy: -4 };
  };

  S[15] = function () {
    var s = '', i, cw = 220.8, h = '', ty = 464;
    s += t.ter(80, 104, 1120, 3, COPY, [['CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at);', { on: 1, now: ['1@shop'], wait: 0 }, 0, null, 'ty15', L(1, '@second', 0), 44], [' ...', { on: 6, now: [], wait: 0 }], ['   Buffers: shared hit=400', { on: 6, now: ['6@four'], wait: 0 }]], { on: 0, now: [] }, 26);
    s += t.tx(80, 270, 'The index, sorted by the shop', { on: 2, now: [], wait: 0 }, B) + [998, 999, 1000, 1001, 1002].map(function (q, i) { return t.cell(80 + i * 224.8, 280, cw, 40, 'shop ' + q, { on: 2, now: [], wait: 0 }, ''); }).join('') + t.cell(80 + 2 * 224.8, 280, cw, 40, 'shop 1000', { on: 2, now: ['2@thousand'], wait: '@shop' }, 'blue');
    s += t.zoom(80 + 2 * 224.8, 80 + 2 * 224.8 + cw, 321, 80, 1200, 350, { on: 2, wait: '@inside' }) + months(350, 40, { on: 2, wait: '@inside' }, '') + t.cell(DX, 350, 90.4, 40, 'Dec', { on: 3, now: [], wait: '@december' }, 'ok', { s: 'font-size:21px;font-weight:650;fill:#1F5F40' }) + t.cell(870, 400, 330, 42, '400 entries: one place', { on: 3, now: ['3@place', '3@entries'], wait: '@one' }, 'ok');
    // the pages, one block for each page
    s += t.tx(80, ty - 14, 'The index', { on: 4, now: [], wait: '@only' }, { c: 'k' }) + t.tiles(80, ty, 5, 30, 24, 40, { on: 4, wait: '@five' }, 'ok') + t.cell(80, 588, 260, 52, '5 pages of the index', { on: 4, now: ['4@five'], wait: '@five' }, 'ok');
    for (i = 0; i < 395; i++) h += t.tile(364 + (i % 79) * 10.6, ty + Math.floor(i / 79) * 22, 7.8, 17.5, '');
    s += t.tx(364, ty - 14, 'The table', { on: 5, now: [], wait: '@rows' }, { c: 'k' }) + part(h, KP({ on: 5, now: [], wait: '@pages' })) + t.cell(364, 588, 420, 52, '395 pages of the table', { on: 5, now: ['5@three'], wait: '@three' }, 'blue') + t.cell(808, 588, 392, 52, 'Together: 400 pages', { on: 6, now: ['6@four'], wait: '@together' }, 'blue');
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };

  S[16] = function () {
    var s = '', Y = function (i) { return 146 + i * 48; }, XA = 152, XB = 752, cols = function (q) { return [['shop ' + q[1], 140], [q[2] + ' December', 168]]; }, BX = XB + 318, BY1 = Y(3) + 3, BY2 = Y(5) + 39, D = SIX.slice().sort(function (a, b) { return a[2] - b[2]; }), H = [SIX[0], SIX[4], SIX[2], SIX[5], SIX[1], SIX[3]];
    var ln = function (x, o) { return [0, 1, 2, 3, 4, 5].map(function (i) { return t.tx(x, Y(i) + 29, 'line ' + (i + 1), o, { c: 'k' }); }).join(''); };
    s += t.cell(660, 146, 540, 58, 'Why does the shop first work?', { on: 1, off: '3@sort', now: ['1@why'], wait: '@why' }, 'blue');
    s += t.tx(XA, 130, 'The six entries', { on: 0, off: '2@sort', now: [] }, B) + ln(80, { on: 0, now: [] }) + SIX.map(function (q, i) { return t.entry(XA, Y(i), 42, cols(q), { on: 0, off: '2@sort', now: [] }); }).join('');
    s += t.tx(XA, 130, 'Sorted by the day', { on: 2, now: ['2@day'], wait: L(2, '@sort', 200) }, B) + D.map(function (q, i) { return t.entry(XA, Y(i), 42, cols(q), { on: 2, now: [], wait: L(2, '@sort', 200) }); }).join('') + [1, 3, 5].map(function (i, j) { return t.entry(XA, Y(i), 42, cols(D[i]), { on: 2, now: [], wait: ['@two', '@four', '@six'][j] }, 'bad'); }).join('');
    s += ln(680, { on: 3, now: [], wait: '@sort' }) + t.tx(XB, 130, 'Sorted by the shop', { on: 3, now: ['3@shop'], wait: '@sort' }, B) + H.map(function (q, i) { return t.entry(XB, Y(i), 42, cols(q), { on: 3, now: [], wait: '@sort' }); }).join('') + [3, 4, 5].map(function (i, j) { return t.entry(XB, Y(i), 42, cols(H[i]), { on: 3, now: [], wait: L(3, '@stand', j * 160) }, 'ok'); }).join('');
    s += t.cell(80, 446, 540, 50, 'The shop: one equal value', { on: 4, now: ['4@equal'], wait: '@shop' }, 'blue') + t.cell(660, 446, 540, 50, 'The date: a range', { on: 5, now: ['5@range'], wait: '@date' }, 'blue');
    s += t.line('M' + BX + ',' + BY1 + ' h10 V' + BY2 + ' h-10', { on: 6, wait: '@piece' }, OK, 3.4) + ['from ...', 'to ...:', 'one piece'].map(function (q, i) { return t.tx(BX + 22, Y(3) + 42 + i * 32, q, { on: 6, now: [], wait: '@piece' }, { s: 'font-size:22px;font-weight:650;fill:#1F5F40' }); }).join('') + t.cell(660, 512, 540, 50, 'Equal first: one block', { on: 6, now: ['6@block'], wait: '@gives' }, 'ok') + t.ring(XB, Y(3), 308, 138, { on: 6, now: [], wait: '@block' }) + t.cell(80, 512, 540, 50, 'Range first: all shops are mixed', { on: 7, now: ['7@mixed'], wait: '@front' }, 'bad');
    s += t.cell(80, 580, 1120, 58, 'First the equal columns, then the column with the range', { on: 8, now: ['8@first'], wait: '@first' }, 'ok');
    return { s: s, dy: 0 };
  };

  S[17] = function () {
    var s = '', EY = 196, z = { on: 2, now: [], wait: '@time' }, TX = 900, gone = '6@needs', bar = function (y, n, w, kind, o) { return t.cell(200, y, w, 42, n, o, kind); };
    // 400 pages = 1120 points
    s += t.cell(80, 104, 14, 46, '', { on: 0, now: [] }, 'ok') + t.cell(96, 104, 1104, 46, '395 of 400 pages: the table', { on: 0, off: '7@seven', now: ['1@nearly'] }, 'bad') + t.cell(96, 104, 1104, 46, 'before: 395 of 400 pages were the table', { on: 7, now: [], wait: '@seven' }, 'off');
    s += t.cell(80, 300, 1120, 70, 'Why does the database go to the table?', { on: 1, off: '4@makes', now: ['1@why'], wait: '@why' }, 'blue');
    s += t.tx(80, EY - 12, 'One entry of the index', { on: 2, now: [], wait: '@time' }, B) + t.entry(80, EY, 48, [['shop 1000', 150]], z) + t.entry(230, EY, 48, [['31 December, 21:58', 240]], Object.assign({}, z, { now: ['2@time#2'] })) + t.entry(470, EY, 48, [['no amount', 140]], { on: 2, off: '5@travels', now: ['2@not'], wait: '@not' }, 'off') + t.entry(610, EY, 48, [['address', 120]], z);
    s += t.page(TX, 166, 300, 110, 'a page of the table', { on: 3, off: gone, now: ['3@table'], wait: '@table' }, '') + t.sg(TX, 166, 300, 0, '31 December, 21:58', '€94.01', { on: 3, off: gone, now: ['3@amount'], wait: '@table' }, 'blue', 20) + t.sg(TX, 166, 300, 1, 150, 60, { on: 3, off: gone, now: [], wait: '@table' });
    s += t.arrow('M736,' + (EY + 24) + ' H882', 888, EY + 24, 'r', { on: 3, off: gone, wait: '@goes' }, CL) + t.tx(800, EY + 8, '400 times', { on: 3, off: gone, now: [], wait: '@each' }, { a: 'middle', s: 'font-size:22px;font-weight:650;fill:#8E4636' });
    s += t.ter(80, 288, 1120, 6, COPY, [[t.sql('DROP INDEX payments_shop_idx;'), { on: 4, now: [], wait: '@makes' }], [t.sql('CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount);'), { on: 4, now: ['4@include'], wait: L(4, '@makes', 500) }], [' ...', { on: 6, now: [], wait: 0 }], [' ' + t.green('Index Only Scan') + ' Backward using payments_shop_idx on payments (... rows=400.00 loops=1)', { on: 6, now: ['6@index'], wait: '@plan' }], ['   ...', { on: 6, now: [], wait: L(6, '@plan', 150) }], ['   Buffers: shared ' + t.green('hit=7'), { on: 7, now: ['7@seven'], wait: 0 }]], { on: 4, now: [], wait: '@makes' }, 26);
    s += t.entry(470, EY, 48, [['€94.01', 140]], { on: 5, now: ['5@entry'], wait: '@travels' }, 'blue') + t.cell(TX, EY, 300, 48, 'no trip to the table', { on: 6, now: ['6@all'], wait: '@needs' }, 'ok');
    s += t.cell(740, 522, 460, 86, '7 pages, and not 400', { on: 7, now: ['7@seven'], wait: '@seven' }, 'ok') + t.tx(1200, 636, 'A row that just changed still needs the table', { on: 7, now: [], wait: '@not' }, { a: 'end', s: 'font-size:20px;fill:#4A5670' });
    s += t.tx(80, 551, 'Before', { on: 8, now: [], wait: '@room' }, B) + bar(522, '301 MB', 361, '', { on: 8, now: [], wait: '@room' }) + t.tx(80, 603, 'Now', { on: 8, now: [], wait: '@larger' }, B) + bar(574, '387 MB', 464, 'blue', { on: 8, now: ['8@larger'], wait: '@larger' });
    return { s: s, dy: -2 };
  };

  // step 18: 1 MB = 2.5 points
  S[18] = function () {
    var s = '', X = 300, z = 2.5, n = 62;
    s += t.cell(80, 104, 540, 52, 'The open payments, the oldest first', { on: 1, now: ['1@open'], wait: '@open' }, 'blue');
    // the list of the support team, until the index comes
    var li = { on: 0, off: '3@index', now: [] };
    s += t.sheet(80, 290, 1120, 300, li) + t.tx(104, 330, 'The list of the support team', li, B) + [0, 1, 2, 3].map(function (i) { var y = 350 + i * 56; return part('<path class="own" d="M104,' + (y + 49) + ' H1176" stroke="#DCE3EE" stroke-width="1.2"/><rect class="own" x="104" y="' + (y + 20) + '" width="' + [250, 220, 265, 235][i] + '" height="9" rx="4.500" fill="#D3DBE8"/><rect class="own" x="480" y="' + (y + 20) + '" width="' + [120, 140, 110, 130][i] + '" height="9" rx="4.500" fill="#D3DBE8"/>', KP(li)) + t.cell(1046, y + 5, 130, 38, 'open', li, 'blue', { s: 'font-size:21px;font-weight:650;fill:#22304F' }); }).join('') + t.cell(740, 355, 140, 38, 'the oldest', { on: 1, off: '3@index', now: ['1@oldest'], wait: '@oldest' }, '', { s: 'font-size:21px;font-weight:650;fill:#22304F' });
    s += t.tiles(80, 172, 100, 11.23, 8.6, 46, { on: 2, wait: '@one' }, 'off') + part('<rect class="own" x="' + (80 + n * 11.23 - 1) + '" y="168" width="10.6" height="54" rx="3" fill="#2E5FB4"/>', KP({ on: 2, now: [], wait: '@only' })) + t.tx(80, 246, '99 of 100: done', { on: 2, now: ['2@ninety'], wait: '@ninety' }, { c: 'k' }) + t.tx(80 + n * 11.23 + 4, 246, '1 open', { on: 2, now: ['2@one#2'], wait: '@one#2' }, Object.assign({ a: 'middle' }, B));
    s += t.tx(80, 403, 'With all rows', { on: 3, now: [], wait: L(3, '@index', 260) }, B) + t.cell(X, 374, 7, 46, '', { on: 3, now: [], wait: L(3, '@index', 260) }, 'blue') + t.cell(X + 8, 374, 301 * z - 8, 46, '10,000,000 entries', { on: 3, off: '3@but', now: [], wait: L(3, '@index', 260) }, '') + t.cell(X + 8, 374, 301 * z - 8, 46, '99 of 100 entries: for nothing', { on: 3, now: ['3@nothing'], wait: L(3, '@but', 220) }, 'bad');
    s += t.ter(80, 264, 1120, 1, COPY, [[t.sql("CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open';"), { on: 4, now: ['4@condition'], wait: '@condition' }]], { on: 4, now: [], wait: '@writes' }, 26);
    s += t.tx(80, 467, 'Partial index', { on: 5, now: ['5@partial'], wait: '@partial' }, B) + t.cell(X, 438, 2.2 * z, 46, '', { on: 5, now: [], wait: '@partial' }, 'ok') + t.tx(X + 22, 468, '100,000 entries', { on: 5, now: ['5@hundred'], wait: '@hundred' }, G);
    s += t.tx(1196, 403, '301 MB', { on: 6, now: [], wait: '@three' }, Object.assign({ a: 'end' }, B)) + t.tx(X + 210, 468, '2 MB', { on: 6, now: ['6@two'], wait: '@two' }, G);
    s += t.cell(80, 506, 540, 54, 'The search: all rows 18 pages, partial 17', { on: 6, now: ['6@search'], wait: '@search' }, '') + t.cell(660, 506, 540, 54, "Only for: status = 'open'", { on: 7, now: ['7@same'], wait: '@only' }, 'blue') + t.cell(80, 578, 1120, 54, "A question for status = 'done' gets no help from it", { on: 7, now: ['7@condition'], wait: '@same' }, 'off');
    return { s: s, dy: 2 };
  };
})();
