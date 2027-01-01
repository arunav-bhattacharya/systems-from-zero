/* Steps 19 to 27: a function, the end of a value, half of the table, the price of ten indexes, an index that nobody uses, the whole way in one picture, when no index, dos and don'ts, the statement is there. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY;
  var COPY = 'Grace’s SQL console: a copy of the database', K21 = { s: 'font-size:21px;fill:#4A5670' }, CON = ['CREATE INDEX CONCURRENTLY payments_shop_idx', '  ON payments (shop_id, paid_at) INCLUDE (amount);'];
  CON.forEach(function (q) { k.LINES[q] = t.sql(q); });
  // the four reasons of the steps 19 to 21: n of them are there, and the next one comes at its word
  var WHY = ['first column missing', 'a function', 'only the end', 'too many rows'], why = function (n, o) { var s = ''; WHY.forEach(function (q, i) { if (i > n) return; var f = i < n ? (o.first && !i ? o.first : { on: 0, now: [] }) : o, x = 80 + i * 283; s += t.num(x + 18, 127, i + 1, Object.assign({}, f, { now: [] })) + t.cell(x + 42, 104, 229, 46, q, f, i === n ? 'blue' : '', { s: 'font-size:21.5px;font-weight:650;fill:#22304F' }); }); return s; };

  S[19] = function () {
    var s = why(1, { on: 2, now: ['2@function'], wait: '@function', first: { on: 1, now: ['1@first'], wait: '@first' } }), big = function (q) { return '<tspan style="font-weight:750;fill:#2E5FB4">' + q + '</tspan>'; }, EM = [big('PERSON') + '4241@example.com', big('P') + 'erson4242@example.com', 'person4243@' + big('E') + 'xample.com'], LOW = ['person4241@example.com', 'person4242@example.com', 'person4243@example.com'], y = 168;
    s += t.cell(80, 190, 360, 60, 'customer_id', { on: 0, off: '2@people', now: [] }, '') + t.cell(80, 190, 360, 60, 'customer_id', { on: 1, off: '2@people', now: ['1@not'], wait: '@not' }, 'off') + t.cell(460, 190, 360, 60, 'shop_id', { on: 0, off: '2@people', now: [] }, '') + t.cell(840, 190, 360, 60, 'paid_at', { on: 0, off: '2@people', now: [] }, '') + t.cell(80, 270, 1120, 60, 'The question does not name the first column', { on: 1, off: '2@people', now: ['1@name'], wait: '@name' }, 'bad');
    s += t.sheet(80, y, 400, 178, { on: 2, now: ['2@emails', '4@index'], wait: '@emails' }) + t.tx(102, y + 34, 'The index: as they were typed', { on: 2, now: [], wait: '@emails' }, B) + EM.map(function (e, i) { var o = { on: 2, now: [], wait: L(2, '@emails', i * 150) }; return t.entry(100, y + 50 + i * 41, 36, [['', 360]], o) + t.tx(115, y + 75.6 + i * 41, e, o, { s: 'font-size:22px;font-weight:560' }); }).join('');
    s += t.cell(560, y + 40, 130, 56, 'lower( )', { on: 3, now: ['3@changes'], wait: '@changes' }, 'blue') + t.arrow('M488,' + (y + 68) + ' H546', 552, y + 68, 'r', { on: 3, wait: '@each' }) + t.arrow('M698,' + (y + 68) + ' H766', 772, y + 68, 'r', { on: 3, wait: '@small' }) + t.cell(780, y + 40, 420, 56, 'person4242@example.com', { on: 3, off: '6@make', now: ['3@small'], wait: '@small' }, 'blue') + t.tx(780, y + 28, 'The question: in small letters', { on: 3, off: '6@make', now: [], wait: '@small' }, { c: 'k' });
    s += t.cell(560, y + 118, 640, 56, 'The index does not know this value', { on: 4, off: '6@make', now: ['4@know'], wait: '@not' }, 'bad');
    var nw = { on: 6, now: [], wait: L(6, '@make', 250) };
    s += t.sheet(780, y, 420, 178, { on: 6, now: ['6@index'], wait: L(6, '@make', 250) }) + t.tx(802, y + 34, 'The new index: lower(email)', nw, G) + LOW.map(function (e, i) { return t.entry(800, y + 50 + i * 41, 36, [[e, 380]], nw, i === 1 ? 'ok' : ''); }).join('');
    s += t.ter(80, 356, 1120, 9.3, COPY, [[t.sql('EXPLAIN (ANALYZE, COSTS OFF) SELECT customer_id, name FROM customers'), { on: 3, now: [], wait: '@query' }], [t.sql("  WHERE lower(email) = 'person4242@example.com';"), { on: 3, now: ['3@changes'], wait: '@query' }], [' ...', { on: 5, now: [], wait: '@database' }], ['   -&gt;  Parallel ' + t.red('Seq Scan') + ' on customers (... rows=0.33 loops=3)', { on: 5, now: ['5@reads'], wait: '@database' }], ['         ...', { on: 5, now: [], wait: L(5, '@database', 150) }], [t.sql('CREATE INDEX customers_lower_idx ON customers (lower(email));'), { on: 6, now: ['6@make'], wait: '@make' }], [' ...', { on: 6, now: [], wait: L(6, '@result', 0) }], ['   Buffers: shared ' + t.green('hit=4'), { on: 6, now: [], wait: L(6, '@four', -150) }, 0, 8.3], [' ' + t.green('Index Scan') + ' using customers_lower_idx on customers (... rows=1.00 loops=1)', { on: 6, now: [], wait: L(6, '@result', 150) }, 0, 7]], { on: 3, now: [], wait: '@query' }, 25);
    return { s: s, dy: 0 };
  };

  S[20] = function () {
    var s = why(2, { on: 1, now: ['1@end'], wait: '@third' }), P = ['+1555000', '+1555012', '+1555037', '+1555049'], RV = ['0005551+', '2105551+', '7305551+', '9405551+'], Y = function (i) { return 268 + i * 33; }, i;
    // a number in two parts: the four digits of the question have a colour of their own
    var num = function (x, y, w, a, b, o, kind) { var c = t.C[kind], f = 'font-size:22px;font-weight:650;fill:', bx = kind === 'ok' ? x + 12 : x + 138; return part(t.hl(x, y, w, 30) + t.box(x, y, w, 30, '', 6) + '<rect class="own" x="' + bx + '" y="' + (y + 3) + '" width="62" height="24" rx="5" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.3"/>' + text(bx + 31, y + 22.6, b, { a: 'middle', s: f + c[2] }) + (kind === 'ok' ? text(x + 82, y + 22.6, a, { s: 'font-size:22px;fill:#4A5670;font-variant-numeric:tabular-nums' }) : text(x + 130, y + 22.6, a, { a: 'end', s: 'font-size:22px;fill:#4A5670;font-variant-numeric:tabular-nums' })), KP(Object.assign({ now: [] }, o))); };
    // before the list comes: a value of which only the end is known, and the customer on the phone
    var bf = { on: 0, off: '3@index', now: [] }, dg = function (i, q, o, kind) { return t.cell(80 + i * 50 + (i > 7 ? 14 : 0), 300, 44, 64, q, o, kind); };
    for (i = 0; i < 12; i++) s += dg(i, i > 7 ? '' : '?', bf, i > 7 ? '' : 'off');
    s += '4242'.split('').map(function (q, i) { return dg(8 + i, q, { on: 2, off: '3@index', now: ['2@four'], wait: L(2, '@last', i * 90) }, 'blue'); }).join('') + t.tx(80, 400, 'the front: not known', { on: 1, off: '3@index', now: [], wait: '@only' }, { c: 'k' }) + t.tx(494, 400, 'the end', { on: 1, off: '3@index', now: [], wait: '@end' }, B);
    var cu = { on: 2, off: '3@index', now: ['2@customer'], wait: 0 };
    s += part(k.halo(860, 560, 62, 17) + k.draw('Figure', 860, 560, 3, { pose: 'phone', top: '#7C93A3', topD: '#637987', hair: '#4A3325', pants: '#4A5568', pantsD: '#3A4456' }), KP(cu)) + t.tx(860, 604, 'A customer', Object.assign({}, cu, { now: [] }), { a: 'middle', c: 'k' }) + part('<path class="own" d="M952,300 h180 a14,14 0 0 1 14,14 v46 a14,14 0 0 1 -14,14 h-164 l-26,20 l6,-26 a14,14 0 0 1 -10,-14 v-40 a14,14 0 0 1 14,-14 Z" fill="#fff" stroke="#B9C6DC" stroke-width="1.700"/>' + text(1042, 346, '“... 4242”', { a: 'middle', s: 'font-size:26px;font-weight:650' }), KP({ on: 2, off: '3@index', now: [], wait: '@tells' }));
    s += t.cell(80, 168, 540, 50, 'A phone number that ends with 4242', { on: 2, now: ['2@four'], wait: '@last' }, 'blue');
    s += t.tx(80, 254, 'Sorted from the first digit on', { on: 3, now: ['3@sorted'], wait: L(3, '@index', 260) }, B);
    for (i = 0; i < 7; i++) s += i % 2 ? t.entry(80, Y(i), 30, [['...', 540]], { on: 3, now: [], wait: L(3, '@index', 260 + i * 70) }) : num(80, Y(i), 540, P[i / 2], '4242', { on: 3, wait: L(3, '@index', 260 + i * 70) }, '') + num(80, Y(i), 540, P[i / 2], '4242', { on: 4, wait: L(4, '@many', i * 90) }, 'bad');
    s += t.ter(80, 506, 1120, 3, COPY, [['   -&gt;  Parallel ' + t.red('Seq Scan') + ' on customers (... rows=16.67 loops=3)', { on: 4, off: '5@make', now: ['4@whole'], wait: '@database' }], ["         Filter: (phone ~~ '%4242'::text)", { on: 4, off: '5@make', now: [], wait: L(4, '@database', 150) }], [t.sql('CREATE INDEX customers_phone_end ON customers (reverse(phone) text_pattern_ops);'), { on: 5, now: ['5@make'], wait: L(5, '@make', 250) }, 0, 0], [' ...', { on: 6, now: [], wait: 0 }, 0, 1], [' ' + t.green('Index Scan') + ' using customers_phone_end on customers (... rows=50.00 loops=1)', { on: 6, now: ['6@becomes'], wait: 0 }, 0, 2]], { on: 4, now: [], wait: '@database' }, 26);
    s += t.tx(660, 254, 'Written from the end to the front', { on: 5, now: ['5@end'], wait: '@written' }, B) + [0, 1, 2, 3].map(function (i) { return num(660, Y(i), 540, RV[i], '2424', { on: 5, wait: L(5, '@written', i * 150) }, 'ok'); }).join('') + t.cell(660, Y(4) + 10, 540, 50, 'Side by side: one place', { on: 5, now: ['5@front'], wait: '@front' }, 'ok');
    s += t.cell(660, 168, 540, 50, 'The question too: 4242 is now 2424', { on: 6, now: ['6@twenty'], wait: '@turn' }, 'blue');
    return { s: s, dy: 0 };
  };

  // step 21: 1 second = 11 points
  S[21] = function () {
    var s = why(3, { on: 1, now: ['1@fourth'], wait: '@fourth' }), i, z = 11, X = 236, h = '';
    s += t.cell(80, 166, 540, 48, 'All payments of €50 or more', { on: 1, now: ['1@list'], wait: '@list' }, 'blue') + t.cell(660, 166, 540, 48, 'Is the database wrong?', { on: 2, off: '6@so', now: ['2@wrong'], wait: '@is' }, 'blue') + t.cell(660, 166, 540, 48, 'The database was right', { on: 6, now: ['6@right'], wait: '@so' }, 'ok');
    s += t.ter(80, 230, 1120, 3, COPY, [[t.sql('CREATE INDEX payments_amount_idx ON payments (amount);'), { on: 2, now: ['2@makes'], wait: '@makes' }], [' ...', { on: 2, now: [], wait: '@but' }], [' Seq Scan on payments (... rows=5052316.00 loops=1)', { on: 2, now: ['2@scan'], wait: '@but' }]], { on: 2, now: [], wait: '@makes' }, 27);
    for (i = 0; i < 20; i++) h += t.tile(80 + i * 31, 392, 26, 52, '') + [0, 1, 2, 3].map(function (j) { return '<rect class="own" x="' + (84 + i * 31) + '" y="' + (407 + j * 8.6) + '" width="18" height="5.600" rx="2" fill="' + ((i * 7 + j * 3 + (i >> 2)) % 4 < 2 ? '#8FA9D6' : '#E1E6EF') + '"/>'; }).join('');
    s += part(h, KP({ on: 3, now: [], wait: '@page' })) + t.cell(720, 394, 480, 48, 'half of the rows, in each page', { on: 3, now: ['3@many'], wait: '@half' }, 'blue');
    s += t.tx(80, 491, 'The scan', { on: 4, now: [], wait: '@scan' }, B) + t.cell(X, 462, 2.5 * z, 44, '', { on: 4, now: [], wait: '@scan' }, 'ok') + t.tx(X + 44, 491, '2.5 s: 222,272 pages, one after the other', { on: 4, now: ['4@three'], wait: '@needs' }, G);
    s += t.tx(80, 547, 'Forced index', { on: 5, now: [], wait: '@index' }, B) + t.cell(X, 518, 74 * z, 44, '5,045,509 looks at pages', { on: 5, now: ['5@five'], wait: '@five' }, 'bad') + t.tx(X + 74 * z + 14, 547, '74 s', { on: 5, now: [], wait: '@minute' }, R);
    s += t.cell(80, 584, 1120, 54, 'An index is for a few rows out of many', { on: 6, now: ['6@few'], wait: '@few' }, 'ok');
    return { s: s, dy: -2 };
  };

  // step 22: 1 second = 46 points. An index is drawn as a small tree
  var tree = function (x, y, kind) { var c = t.C[kind || ''], b = function (X, Y, w) { return '<rect class="own" x="' + X + '" y="' + Y + '" width="' + w + '" height="13" rx="3" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.5"/>'; }; return '<path class="own" d="M' + x + ',' + (y + 13) + ' L' + (x - 24) + ',' + (y + 30) + ' M' + x + ',' + (y + 13) + ' V' + (y + 30) + ' M' + x + ',' + (y + 13) + ' L' + (x + 24) + ',' + (y + 30) + '" stroke="' + c[1] + '" stroke-width="1.5"/>' + b(x - 10, y, 20) + b(x - 34, y + 30, 20) + b(x - 10, y + 30, 20) + b(x + 14, y + 30, 20); };
  S[22] = function () {
    var s = '', z = 46, X = 250, g = 102.6, y = 226, i, box = function (i, name, o, l) { var x = 80 + i * g, c = x + 47; return t.line('M640,160 C640,196 ' + c + ',180 ' + c + ',' + (y - 6), l || o, '#8FA9D6', 2.6) + t.cell(x, y, 94, 92, '', Object.assign({ now: [] }, o), i ? '' : 'blue') + part((i ? tree(c, y + 14) : t.tile(c - 22, y + 10, 44, 46, '')) + text(c, y + 82, name, { a: 'middle', s: 'font-size:20px;font-weight:650' }), KP(Object.assign({ now: [] }, o))); };
    s += t.cell(80, 104, 370, 52, 'Ten indexes?', { on: 1, now: ['1@ten'], wait: '@ten' }, 'blue');
    s += t.cell(500, 104, 280, 52, 'a new payment', { on: 2, now: ['2@payment'], wait: 0 }, 'blue') + box(0, 'table', { on: 0 }, { on: 2, wait: '@table' }); for (i = 1; i < 11; i++) s += box(i, 'index ' + i, i < 2 ? { on: 0 } : { on: 3, wait: L(3, '@ten', i * 60) }, i < 2 ? { on: 2, wait: '@index' } : 0);
    s += t.cell(80, 380, 1120, 70, 'One row for the table, and ten entries', { on: 3, off: '4@puts', now: ['3@row'], wait: '@row' }, '');
    s += t.cell(830, 104, 370, 52, '11 places to write', { on: 3, now: ['3@eleven'], wait: '@eleven' }, 'bad');
    s += t.tx(80, 366, '1,000,000 new payments, into an empty table', { on: 4, now: ['4@million'], wait: '@million' }, B) + t.tx(1200, 366, 'the middle one of five runs', { on: 4, now: [], wait: '@takes' }, Object.assign({ a: 'end' }, K21));
    s += t.tx(80, 412, '1 index', { on: 4, now: [], wait: '@index' }, B) + t.cell(X, 382, .94 * z, 48, '', { on: 4, now: [], wait: '@takes' }, 'ok') + t.tx(X + 60, 412, '0.9 s', { on: 4, now: ['4@second'], wait: '@takes' }, G);
    s += t.tx(80, 470, '10 indexes', { on: 5, now: [], wait: 0 }, B) + t.cell(X, 440, 19 * z, 48, '19 s', { on: 5, now: ['5@nineteen'], wait: '@takes' }, 'bad');
    s += t.cell(80, 520, 540, 60, 'Some questions get quick', { on: 6, now: ['6@quick'], wait: '@makes' }, 'ok') + t.cell(660, 520, 540, 60, 'Each new row gets slower', { on: 6, now: ['6@slower'], wait: '@each#2' }, 'bad');
    return { s: s, dy: 12 };
  };

  S[23] = function () {
    var s = '', ROW = [['payments_amount_idx  ', '0'], ['payments_open_idx    ', '5'], ['payments_shop_idx    ', '50'], ['payments_customer_idx', '100'], ['payments_pkey        ', '120']], q = [[t.sql('SELECT indexrelname, idx_scan FROM pg_stat_user_indexes'), { on: 2, now: ['2@counts'], wait: '@database' }], [t.sql("  WHERE relname = 'payments' ORDER BY idx_scan;"), { on: 2, now: [], wait: '@database' }], ['     indexrelname      | idx_scan', { on: 2, now: [], wait: '@times' }], ['-----------------------+----------', { on: 2, now: [], wait: '@times' }]];
    ROW.forEach(function (r, i) { q.push([' ' + r[0] + ' | ' + '        '.slice(r[1].length) + (i ? r[1] : t.red(r[1])), { on: 3, now: i === 4 ? ['6@keep'] : i ? [] : ['3@zero'], wait: i ? L(3, '@looks', i * 120) : '@looks' }]); });
    s += t.cell(80, 104, 540, 52, 'An old index: no question uses it', { on: 1, now: ['1@uses'], wait: '@years' }, 'off') + t.cell(660, 104, 540, 52, 'But each new row pays for it', { on: 1, now: ['1@pays'], wait: '@but' }, 'bad');
    s += t.ter(80, 174, 1120, 9, 'Grace’s SQL console: the real database, some weeks after the new indexes', q, { on: 2, now: [], wait: '@database' }, 28) + t.tx(1180, 310, 'idx_scan: how often it was used', { on: 2, now: ['2@times'], wait: '@times' }, { a: 'end', s: 'font-size:21px;font-weight:600;fill:#E9EBEE' }) + t.tx(1180, 480, 'A test: 278 questions, 3 of them used no index', { on: 3, now: [], wait: '@looks' }, { a: 'end', s: 'font-size:20px;fill:#B9C2D0' });
    s += t.cell(540, 334, 330, 36, '0 uses: nobody asks it', { on: 3, now: [], wait: '@zero' }, 'bad');
    s += t.cell(80, 516, 1120, 50, 'The list of large payments reads the whole table, so it never uses the index', { on: 4, now: ['4@always'], wait: '@list' }, '');
    s += t.cell(80, 584, 540, 54, 'Wait for the end of a month', { on: 5, now: ['5@wait'], wait: '@wait' }, 'blue') + t.cell(660, 584, 540, 54, 'Keep payments_pkey: no number two times', { on: 6, now: ['6@keep'], wait: '@keep' }, 'ok');
    return { s: s, dy: 0 };
  };

  S[24] = function () {
    var s = '', X = [80, 366, 652, 938], w = 262, y = 104, NM = ['The question', 'The plan', 'The index', 'The entries'], c = function (i, v, h, q, o, kind) { return t.cell(X[i] + 16, v, w - 32, h, q, o, kind, { s: 'font-size:22px;font-weight:650;fill:' + t.C[kind || ''][2] }); };
    var at = [{ on: 0, now: [] }, { on: 1, now: [], wait: '@plan' }, { on: 3, now: [], wait: '@then' }, { on: 4, now: [], wait: '@now' }];
    NM.forEach(function (n, i) { s += t.sheet(X[i], y, w, 344, at[i]) + t.num(X[i] + 34, y + 36, i + 1, at[i]) + t.tx(X[i] + 62, y + 44, n, at[i], B); });
    s += c(0, 172, 56, 'shop 1000', { on: 0, now: ['1@question'] }, 'blue') + c(0, 240, 56, 'December', { on: 0, now: ['1@question'] }, 'blue') + c(0, 308, 56, 'slow: 2.6 s', { on: 1, now: [], wait: '@slow' }, 'bad');
    s += c(1, 172, 42, 'Gather Merge', { on: 1, now: [], wait: L(1, '@bottom', 500) }, '') + c(1, 222, 42, 'Sort', { on: 1, now: [], wait: L(1, '@bottom', 250) }, '') + c(1, 272, 42, 'Seq Scan', { on: 1, now: ['1@bottom'], wait: '@read' }, 'blue') + c(1, 330, 46, '9,999,600 removed', { on: 2, now: ['2@removed'], wait: '@removed' }, 'bad') + c(1, 384, 46, '222,272 pages', { on: 2, now: ['2@pages'], wait: '@pages' }, 'bad');
    s += c(2, 172, 56, 'shop_id: equal', { on: 3, now: ['3@equal'], wait: '@equal' }, 'blue') + c(2, 240, 56, 'then paid_at: range', { on: 3, now: ['3@range'], wait: '@range' }, 'blue') + c(2, 308, 56, '+  amount', { on: 4, now: ['4@index'], wait: '@make' }, '');
    s += [0, 1, 2, 3, 4].map(function (i) { return c(3, 172 + i * 42, 38, i === 4 ? '...' : 'shop 1000', { on: 4, now: [], wait: L(4, '@entries', i * 110) }, 'ok'); }).join('') + c(3, 384, 46, '400, side by side', { on: 4, now: ['4@side'], wait: '@stand' }, 'ok');
    s += t.line('M783,454 C783,506 497,506 497,466', { on: 4, wait: '@read' }, '#5F7FB8', 3.4) + t.line('M489,475 L497,465 L505,475', { on: 4, wait: '@read' }, '#5F7FB8', 3.4) + t.tx(640, 524, 'read the plan again', { on: 4, now: ['4@again'], wait: '@read' }, Object.assign({ a: 'middle' }, B));
    s += t.cell(80, 552, 540, 60, 'Before: 222,272 pages', { on: 2, now: [], wait: '@pages' }, 'bad') + t.cell(660, 552, 540, 60, 'With the index: 7 pages', { on: 4, now: ['4@stand'], wait: '@now' }, 'ok');
    return { s: s, dy: 6 };
  };

  S[25] = function () {
    var s = '', X = [80, 461, 842], w = 358, y = 184, c = function (i, v, h, q, o, kind) { return t.cell(X[i] + 20, v, w - 40, h, q, o, kind); }, hd = [['A small table', 2, '@one'], ['Nearly all rows', 3, '@list'], ['Nobody searches', 4, 0]], h = '', i;
    s += t.cell(80, 104, 1120, 60, 'Sometimes the right answer is: no index', { on: 1, now: ['1@no'], wait: '@right' }, 'blue');
    hd.forEach(function (q, i) { var o = { on: q[1], now: [], wait: q[2] }; if (!i) o = { on: 0, now: [] }; s += t.sheet(X[i], y, w, 322, o) + t.num(X[i] + 38, y + 38, i + 1, o) + t.tx(X[i] + 68, y + 46, q[0], o, B); });
    s += t.tx(X[0] + 20, 272, '1,000 rows: 23 pages', { on: 0, now: ['2@thousand'] }, { c: 'k' }) + [0, 1].map(function (r) { return t.tiles(X[0] + 20, 288 + r * 46, r ? 11 : 12, 26.6, 21, 38, { on: 0 }); }).join('') + c(0, 388, 46, 'a scan: 0.1 ms', { on: 2, now: ['2@scan'], wait: '@scan' }, '') + c(0, 444, 46, 'no difference to see', { on: 2, now: ['2@nobody'], wait: '@nobody' }, 'ok');
    for (i = 0; i < 100; i++) h += '<rect class="own" x="' + (X[1] + 20 + (i % 20) * 15.95) + '" y="' + (288 + Math.floor(i / 20) * 17) + '" width="12" height="12" rx="3" fill="' + (i === 47 ? '#2E5FB4' : '#C9D3E4') + '"/>';
    s += t.tx(X[1] + 20, 272, 'the done payments', { on: 3, now: [], wait: '@done' }, { c: 'k' }) + part(h, KP({ on: 3, now: [], wait: '@done' })) + c(1, 388, 46, '99 of 100 are done', { on: 3, now: ['3@nearly'], wait: '@nearly' }, '') + c(1, 444, 46, 'an index does not help', { on: 3, now: ['3@help'], wait: '@not' }, 'bad');
    s += t.tx(X[2] + 20, 272, 'a log: written all day', { on: 4, now: [], wait: '@log' }, { c: 'k' }) + [0, 1, 2].map(function (i) { return part('<rect class="own" x="' + (X[2] + 20) + '" y="' + (290 + i * 29) + '" width="318" height="23" rx="5" fill="#fff" stroke="#B9C6DC" stroke-width="1.4"/><rect class="own" x="' + (X[2] + 32) + '" y="' + (298 + i * 29) + '" width="' + [210, 250, 180][i] + '" height="7" rx="3.500" fill="#D3DBE8"/>', KP({ on: 4, now: [], wait: L(4, '@log', i * 180) })); }).join('') + c(2, 388, 46, 'no question reads it', { on: 4, now: [], wait: L(4, '@log', 500) }, '') + c(2, 444, 46, 'each index: only time', { on: 4, now: ['4@costs'], wait: '@each' }, 'bad');
    s += t.cell(80, 528, 540, 60, 'Begin with few indexes', { on: 5, now: ['5@few'], wait: '@begin' }, 'ok') + t.cell(660, 528, 540, 60, 'Add one when a plan shows why', { on: 5, now: ['5@plan'], wait: '@add' }, 'ok');
    return { s: s, dy: 12 };
  };

  S[26] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Read the plan before you make an index', 'The cause is often not what you think', 1, '@read', '@cause'], ['Put the equal column first', 'Its rows stand side by side', 2, '@put', '@rows'], ['Test with many customers', 'With one customer, each order looks quick', 3, '@test', '@with#2']]);
    col(652, 'Do not', 0, 4, [['Trust the words Index Scan alone', 'It can still read thousands of pages', 4, '@trust', '@still'], ['Put a function around a column', 'Its index does not know the result', 5, '@put', '@index'], ['Keep an index that nobody uses', 'Each new row pays for it', 6, '@keep', '@each']]);
    return { s: s, dy: 2 };
  };

  S[27] = function () {
    var s = '', y = 240, WL = t.WALL, P = 23.6, RH = 38, wx = 534, c, r, h = '', g = '', ROW = [['31 Dec, 21:58', '€94.01'], ['31 Dec, 18:37', '€89.84'], ['31 Dec, 14:32', '€3.11']], X = function (c) { return wx + 10 + c * P; }, Y = function (r) { return y + 7 + r * RH; };
    s += t.ter(80, 104, 1120, 2, 'Grace’s SQL console: the real database, today', [[CON[0], { on: 1, now: ['1@concurrently'], wait: 0 }, 0, null, 'ty27a', L(1, '@makes', 0), 42], [CON[1], { on: 1, now: [], wait: L(1, '@makes', 1880) }, 0, null, 'ty27b', L(1, '@makes', 1940), 42]], { on: 0, now: [] });
    s += t.cell(80, 240, 1120, 60, 'New payments do not wait for the index', { on: 1, off: '2@opens', now: ['1@wait'], wait: '@payments' }, 'ok');
    // the window of the opening again: the same statement, and now it is there at once
    s += t.sheet(80, y, 424, 236, { on: 2, now: ['2@statement'], wait: '@opens' }) + part('<path class="own" d="M81,' + (y + 32) + ' V' + (y + 14) + ' a13,13 0 0 1 13,-13 H490 a13,13 0 0 1 13,13 V' + (y + 32) + ' Z" fill="#E2EAF8"/>' + ['#E0685C', '#E3B04B', '#62B36B'].map(function (c, i) { return '<circle class="own" cx="' + (102 + i * 17) + '" cy="' + (y + 17) + '" r="5" fill="' + c + '"/>'; }).join('') + text(160, y + 24, 'Fernpay', { s: 'font-size:21px;font-weight:650' }), KP({ on: 2, now: [], wait: '@opens' })) + t.tx(102, y + 62, 'Statement, December', { on: 2, now: [], wait: '@opens' }, B) + t.tx(484, y + 62, 'Shop 1000', { on: 2, now: [], wait: '@opens' }, Object.assign({ a: 'end' }, K21)) + ROW.map(function (q, i) { return t.entry(100, y + 76 + i * 38, 34, [[q[0], 274], [q[1], 110]], { on: 2, now: [], wait: L(2, '@there', i * 60) }); }).join('') + t.cell(100, y + 193, 384, 36, '400 rows, at once', { on: 2, now: ['2@once'], wait: '@once' }, 'ok');
    // the wall of the opening: the twelve doors stand side by side
    for (r = 0; r < WL.r; r++) { h += '<rect class="own" x="' + wx + '" y="' + (Y(r) + 28) + '" width="' + (WL.c * P + 13) + '" height="5" rx="1.500" fill="#BFD0EE"/>'; for (c = 0; c < WL.c; c++) h += t.doorAt(X(c), Y(r), 16, 28, ['#F3F6FB', '#8EA3C6']); }
    for (c = 1; c < 13; c++) g += t.doorAt(X(c), Y(2), 16, 28, ['#A9D6BC', '#1F5F40']);
    s += part('<rect class="own" x="' + wx + '" y="' + y + '" width="' + (WL.c * P + 13) + '" height="236" rx="8" fill="#fff" stroke="#8EA3C6" stroke-width="1.6"/>' + h, KP({ on: 2, now: [], wait: '@opens' })) + part('<rect class="own" x="' + (X(1) - 5) + '" y="' + (Y(2) - 5) + '" width="' + (12 * P + 2) + '" height="38" rx="5" fill="#DDF0E5" stroke="#2F7D55" stroke-width="2"/>' + g, KP({ on: 2, now: [], wait: '@there' }));
    s += t.two(908, y, 292, 76, 'The plan: Index Only Scan', '7 pages', { on: 3, now: ['3@seven'], wait: '@plan' }, 'ok', [22, 24]) + t.cell(908, y + 88, 292, 66, 'less than 1 ms', { on: 3, now: ['3@millisecond'], wait: '@less' }, 'ok') + t.cell(908, y + 166, 292, 70, 'before: 222,272 pages', { on: 3, now: ['3@whole'], wait: '@before' }, 'off');
    s += t.cell(80, 492, 190, 48, 'Your turn', { on: 4, now: ['4@turn'], wait: '@turn' }, 'blue') + t.cell(290, 492, 400, 48, 'Your slowest query', { on: 4, now: ['4@slowest'], wait: '@slowest' }, '') + t.cell(710, 492, 490, 48, 'EXPLAIN ANALYZE, if it only reads', { on: 5, now: ['5@plan'], wait: '@explain' }, '');
    s += t.ter(80, 554, 1120, 1, 'The plan: begin at the bottom', [['               Rows Removed by Filter:', { on: 6, off: '7@number', now: ['6@rows'], wait: '@rows' }], ['               Rows Removed by Filter: ' + t.red('a large number'), { on: 7, now: [], wait: '@number' }, 0, 0]], { on: 6, now: [], wait: '@bottom' }, 27) + t.cell(880, 603, 296, 34, 'look here first', { on: 7, now: ['7@first'], wait: '@where' }, 'blue');
    return k.typed({ s: s, dy: 0, go: {} }, 7);
  };
})();
