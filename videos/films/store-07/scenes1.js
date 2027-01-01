/* Steps 2 to 9: the table and its index, the telephone book (3 to 5), six entries of the index, EXPLAIN, a small plan from the bottom, and its pages. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var TITLE = 'Grace’s SQL console', EW = t.EW;
  // the typed lines are SQL, and no shell commands: their key words are green. \d is a command of the console
  k.LINES['\\d payments'] = t.green('\\d') + ' payments';
  ['  WHERE customer_id = 4242 ORDER BY paid_at DESC;'].forEach(function (q) { k.LINES[q] = t.sql(q); });

  S[2] = function () {
    var s = '', X = 300, ROW = [['31 December, 21:58', '€94.01'], ['31 December, 18:37', '€89.84'], ['31 December, 14:32', '€3.11']];
    s += W.who('Grace', 176, 226, 1.45, { on: 0, now: ['1@grace'] });
    s += t.cell(X, 104, 300, 54, '10,000,000 payments', { on: 1, now: ['1@ten'], wait: '@ten' }, '') + t.cell(X + 318, 104, 282, 54, '500,000 customers', { on: 2, now: ['2@five'], wait: '@five' }, '') + t.cell(X + 618, 104, 282, 54, '2,000 shops', { on: 2, now: ['2@two'], wait: '@two' }, '');
    s += t.sheet(X, 174, 900, 158, { on: 3, now: ['3@statement'], wait: '@statement' }) + t.tx(X + 24, 214, 'The statement', { on: 3, now: [], wait: '@statement' }, B) + t.tx(X + 24, 252, 'shop 1000, December 2026', { on: 3, now: [], wait: '@shop' }, { c: 'k' }) + t.cell(X + 24, 272, 216, 46, '400 payments', { on: 3, now: ['3@four'], wait: '@four' }, 'ok');
    s += t.tx(X + 400, 204, 'time', { on: 4, now: [], wait: '@time' }, { s: 'font-size:21px;font-weight:600;fill:#4A5670' }) + t.tx(X + 870, 204, 'amount', { on: 4, now: [], wait: '@amount' }, { a: 'end', s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    ROW.forEach(function (r, i) { var y = 214 + i * 37, o = { on: 4, now: [], wait: L(4, '@time', i * 160) }, o2 = { on: 4, now: [], wait: L(4, '@amount', i * 160) }; s += part('<path class="own" d="M' + (X + 400) + ',' + (y + 34) + ' h470" stroke="#DCE3EE" stroke-width="1.2"/>', KP(o)) + t.tx(X + 400, y + 26, r[0], o, { s: 'font-size:22.5px' }) + t.tx(X + 870, y + 26, r[1], o2, { a: 'end', s: 'font-size:22.5px;font-weight:650' }); });
    s += t.cell(X + 690, 216, 96, 34, 'newest', { on: 4, now: ['4@newest'], wait: '@newest' }, 'blue', { s: 'font-size:20px;font-weight:650' });
    var COL = [['payment_no', 190], ['customer_id', 190], ['shop_id', 160], ['paid_at', 250], ['amount', 160], ['status', 130]], cx = 100;
    s += t.sheet(80, 348, 1120, 207, { on: 1, off: '5@asks', now: ['1@table'], wait: '@table' });
    COL.forEach(function (c, i) { var X1 = cx, o = { on: 1, off: '5@asks', now: [], wait: '@table' }; cx += c[1]; s += t.tx(X1 + 12, 384, c[0], o, B) + part([0, 1, 2, 3].map(function (j) { return '<rect class="own" x="' + (X1 + 12) + '" y="' + (411 + j * 35) + '" width="' + (c[1] * (.5 + ((i * 3 + j * 5) % 4) * .06)) + '" height="8" rx="4" fill="#D3DBE8"/>'; }).join(''), KP(o)); if (i === 1 || i === 2) s += t.cell(X1, 358, c[1] - 14, 184, '', { on: 2, off: i === 1 ? 3 : 4, now: [], wait: i === 1 ? '@customers' : '@shops' }, 'blue').replace(/<rect class="own"([^>]*)fill="#DCE7FA"/, '<rect class="own"$1fill="#8FA9D6" fill-opacity=".16"'); });
    s += t.ter(80, 348, 1120, 5, TITLE, [['\\d payments', { on: 5, now: ['5@asks'], wait: '@asks' }, 0, null, 'ty2', L(5, '@asks', 420), 60], [' ...', { on: 5, now: [], wait: '@indexes' }], ['Indexes:', { on: 5, now: [], wait: L(5, '@indexes', 120) }], ['    "payments_pkey" PRIMARY KEY, btree (payment_no)', { on: 5, now: [], wait: L(5, '@indexes', 240) }], ['    "payments_customer_idx" btree (customer_id, shop_id, paid_at)', { on: 6, now: ['6@three', '8@two'], wait: '@one' }]], { on: 5, now: [], wait: L(5, '@asks', 180) });
    s += t.cell(80, 572, 550, 54, 'Made for: all payments of one customer', { on: 7, now: ['7@customer'], wait: '@made' }, '') + t.cell(650, 572, 550, 54, 'Shop and time are in it. Why no help?', { on: 8, now: ['8@help'], wait: '@question' }, 'blue');
    return k.typed({ s: s, dy: 0, go: {} }, 8);
  };

  // ---- the telephone book. One place for the open book in the steps 3 and 4
  var BX = 100, BY = 116, BW = 700, BH = 320, PW = 318, LX = BX + 16, RX = BX + BW / 2 + 16, AZY = 500, NY = function (i) { return BY + 50 + i * 42; };
  var head = function (x, l, o) { return t.tx(x + 13, BY + 36, l, o, { s: 'font-size:28px;font-weight:700;fill:#22304F' }); };
  var side = function (y, a, o, kind) { return t.cell(860, y, 340, 58, a, o, kind); };
  S[3] = function () {
    var s = t.DEF, l = ['Marsh, Ida', 'Martin, Leo', 'Mason, Carl', 'Mayer, Nora', 'Meyer, Paul', 'Miles, Rosa'], r = ['Miller, Adam', 'Miller, Anna', 'Miller, Ben', 'Mills, Olga', 'Morgan, Ian', 'Moss, Ella'], op = { on: 2, now: [], wait: '@open' };
    s += t.shut(BX + 205, BY - 4, 270, 330, 'teal', 'Telephone book', 'from A to Z', { on: 0, off: '2@open', now: ['1@book'] });
    s += t.tx(BX - 20, AZY - 12, 'The order of the book', { on: 1, now: [], wait: '@sorted' }, { c: 'k' }) + t.az(BX - 20, AZY, 1124, 46, { on: 1, now: ['1@sorted'], wait: '@sorted' });
    s += t.num(877, 133, 1, { on: 1, wait: '@last' }) + t.tx(908, 141, 'the last name: Miller', { on: 1, now: [], wait: '@last' }, B) + t.num(877, 181, 2, { on: 1, wait: '@first' }) + t.tx(908, 189, 'the first name: Adam', { on: 1, now: [], wait: '@first' }, B);
    s += side(222, 'All people named Miller', { on: 2, now: ['2@miller'], wait: '@miller' }, 'blue');
    s += t.book(BX, BY, BW, BH, 'teal', op) + head(LX, 'M', op) + head(RX, 'M', op) + l.map(function (q, i) { return t.nm(LX, NY(i), PW, q, op); }).join('') + r.map(function (q, i) { return t.nm(RX, NY(i), PW, q, op); }).join('') + t.azc(BX - 20, AZY, 1124, 46, 'M', { on: 2, wait: '@letter' }, 'blue');
    s += [0, 1, 2].map(function (i) { return t.nm(RX, NY(i), PW, r[i], { on: 3, now: [], wait: L(3, '@stand', i * 260) }, 'ok'); }).join('') + side(296, 'One after the other', { on: 3, now: ['3@other'], wait: '@one' }, 'ok');
    s += side(370, 'Miller, Anna: one line', { on: 4, now: ['4@first'], wait: '@first' }, 'ok') + t.nm(RX, NY(1), PW, 'Miller, Anna', { on: 4, now: [], wait: '@first' }, 'deep');
    s += t.cell(80, 574, 1120, 56, 'You have the last name: you open one place', { on: 4, now: ['4@quicker'], wait: '@quicker' }, 'ok');
    return { s: s, dy: 2 };
  };

  S[4] = function () {
    var s = t.DEF, W1 = 1124, Q = [['Adams, Anna', 'A', LX, 3, '@letter'], ['Baker, Anna', 'B', RX, 1, '@b'], ['Miller, Anna', 'M', LX, 1, '@y'], ['Young, Anna', 'Y', RX, 2, '@y']];
    var P = { A: ['Abbott, Kim', 'Adams, Adam', 'Adams, Alex', 'Adams, Anna', 'Adams, Ben', 'Allen, Tom'], B: ['Bailey, Eva', 'Baker, Anna', 'Baker, Ben', 'Barnes, Lea', 'Bell, Hugo', 'Bishop, Ada'], M: ['Miller, Adam', 'Miller, Anna', 'Miller, Ben', 'Mills, Olga', 'Morgan, Ian', 'Moss, Ella'], Y: ['Yates, Jon', 'York, Lisa', 'Young, Anna', 'Young, Carl', 'Young, Mia', 'Yule, Sam'] };
    var z = { on: 0, now: [] }, pg = function (x, l, o) { return head(x, l, o) + P[l].map(function (q, i) { return t.nm(x, NY(i), PW, q, o); }).join(''); };
    var op = { on: 2, now: [], wait: L(2, '@letter', -250) }, opn = Object.assign({ off: '2@y' }, op);
    s += t.shut(BX + 205, BY - 4, 270, 330, 'teal', 'Telephone book', 'from A to Z', { on: 0, off: '2@letter', now: [] }) + t.book(BX, BY, BW, BH, 'teal', op) + pg(LX, 'A', opn) + pg(RX, 'B', opn) + pg(LX, 'M', { on: 2, now: [], wait: L(2, '@y', 240) }) + pg(RX, 'Y', { on: 2, now: [], wait: L(2, '@y', 240) });
    s += t.tx(BX - 20, AZY - 12, 'The order of the book', z, { c: 'k' }) + t.az(BX - 20, AZY, W1, 46, z);
    s += side(104, 'All people named Anna', { on: 1, now: ['1@anna'], wait: '@anna' }, 'blue') + side(178, 'Where to open the book?', { on: 1, now: ['1@open'], wait: '@where' }, 'blue');
    Q.forEach(function (q, i) { var w = i === 2 ? L(2, '@y', 480) : i === 3 ? L(2, '@y', 620) : i ? q[4] : L(2, '@letter', 420); s += t.nm(q[2], NY(q[3]), PW, q[0], i < 2 ? { on: 2, off: '2@y', now: [], wait: w } : { on: 2, now: [], wait: w }, 'bad') + t.azc(BX - 20, AZY, W1, 46, q[1], { on: 2, wait: w }, 'bad'); });
    s += side(252, 'One Anna here, one there', { on: 2, now: ['2@everywhere'], wait: '@everywhere' }, 'bad');
    s += t.num(877, 347, 1, { on: 3, wait: '@last' }) + t.tx(908, 355, 'the last name', { on: 3, now: ['3@last'], wait: '@last' }, B) + t.num(877, 395, 2, { on: 3, wait: '@name' }) + t.tx(908, 403, 'the first name: Anna', { on: 3, now: [], wait: '@name' }, B);
    s += t.line('M80,562 H1196 m-10,-9 l10,9 l-10,9', { on: 4, wait: '@read' }, '#B4553F', 4) + t.cell(80, 584, 1120, 54, 'You read the whole book', { on: 4, now: ['4@end'], wait: '@start' }, 'bad');
    return { s: s, dy: 2 };
  };

  S[5] = function () {
    var s = t.DEF, A = 100, Z = 664, w = 516, h = 262, y = 146, ny = function (i) { return y + 5 + i * 36; }, z = { on: 0, now: [] }, sec = { on: 1, now: ['1@second'], wait: '@second' }, se = { on: 1, now: [], wait: '@second' }, go = {};
    var half = function (x, i, a, o, kind, side, id) { return t.nm(x + (side ? w / 2 + 10 : 10), ny(i), w / 2 - 20, a, o, kind, id); };
    s += t.tx(A - 13, 126, 'Sorted by the last name', z, B) + t.book(A, y, w, h, 'teal', z) + ['Marsh, Ida', 'Martin, Leo', 'Mason, Carl', 'Mayer, Nora', 'Meyer, Paul', 'Miles, Rosa'].map(function (q, i) { return half(A, i, q, z, '', 0); }).join('') + ['Miller, Adam', 'Miller, Anna', 'Miller, Ben', 'Mills, Olga', 'Morgan, Ian', 'Moss, Ella'].map(function (q, i) { return half(A, i, q, z, '', 1, i > 3 ? 'k5' + i : 0); }).join('');
    s += t.tx(Z - 13, 126, 'Sorted by the first name', { on: 1, now: ['1@first'], wait: '@sorted' }, B) + t.book(Z, y, w, h, 'plum', sec) + ['Adam Miller', 'Alex Adams', 'Anna Adams', 'Anna Baker', 'Anna Miller', 'Anna Young'].map(function (q, i) { return half(Z, i, q, i === 5 ? Object.assign({ off: '3@both' }, se) : se, '', 0); }).join('') + ['Ben Adams', 'Ben Baker', 'Ben Miller', 'Carl Mason', 'Carl Young', 'Ella Moss', 'Eva Bailey'].map(function (q, i) { return half(Z, i, q, se, '', 1); }).join('');
    s += ['Anna Adams', 'Anna Baker', 'Anna Miller', 'Anna Young'].map(function (q, i) { return half(Z, i + 2, q, { on: 2, now: [], wait: L(2, '@stand', i * 200) }, 'ok', 0, i === 3 ? 'k5y' : 0); }).join('') + t.cell(660, 444, 540, 52, 'All Annas: one place', { on: 2, now: ['2@place'], wait: '@one' }, 'ok');
    s += t.cell(80, 444, 540, 52, 'A new person: Anna Moore', { on: 3, now: ['3@person'], wait: '@person' }, 'blue') + half(A, 4, 'Moore, Anna', { on: 3, now: [], wait: L(3, '@write', 420) }, 'blue', 1) + half(Z, 5, 'Anna Moore', { on: 3, now: [], wait: L(3, '@both', 420) }, 'blue', 0) + t.cell(80, 512, 1120, 52, 'The price: you write each new name into both books', { on: 3, now: ['3@both'], wait: '@both' }, 'bad');
    s += t.cell(80, 580, 1120, 52, 'A third book? Only when somebody asks for it', { on: 4, now: ['4@third'], wait: '@third' }, 'off');
    // the later names move down one line, and the new name goes into the free line
    var ID = [['k54', '@write'], ['k55', '@write'], ['k5y', '@both']];
    [0, 1, 2, 3, 4].forEach(function (j) { go[j] = function (mv) { ID.forEach(function (q) { if (j === 3) t.go(q[0], mv, [[0, [0, 0], 1], [L(3, q[1], 0), [0, 0], 1], [L(3, q[1], 420), [0, 36], 1]]); else k.fly(q[0], false, [[0, [0, j > 3 ? 36 : 0], 1]]); }); }; });
    return { s: s, dy: 0, go: go };
  };

  var SIX = t.SIX = [[1, 7, 10], [1, 1000, 12], [2, 30, 3], [2, 1000, 20], [3, 12, 15], [3, 1000, 5]];
  S[6] = function () {
    var s = '', X = 158, H = 46, Y = function (i) { return 150 + i * 50; }, cols = function (q) { return [['customer ' + q[0], EW.c], ['shop ' + q[1], EW.s], [q[2] + ' December', EW.d]]; }, CW = EW.c + EW.s + EW.d, RXX = 690, rw = 510;
    s += SIX.map(function (q, i) { return t.tx(80, Y(i) + 31, 'line ' + (i + 1), { on: 1, now: [], wait: L(1, '@six', i * 110) }, { c: 'k' }) + t.entry(X, Y(i), H, cols(q), { on: 1, now: i ? [] : ['1@entries'], wait: L(1, '@six', i * 110) }); }).join('');
    [['customer', 0, '@customer'], ['shop', EW.c, '@shop'], ['day', EW.c + EW.s, '@day']].forEach(function (q, i) { s += t.num(X + 24 + q[1], 124, i + 1, { on: 2, wait: q[2] }) + t.tx(X + 50 + q[1], 131, q[0], { on: 1, now: ['2' + q[2]], wait: L(1, '@column', i * 160) }, B); });
    s += [0, 1].map(function (i) { return t.entry(X, Y(i), H, cols(SIX[i]), { on: 3, now: [], off: '4@line', wait: L(3, '@side', i * 200) }, 'ok'); }).join('') + t.cell(RXX, 150, rw, 56, 'One index, three columns', { on: 1, off: '3@side', now: ['1@index'], wait: '@index' }, 'blue') + t.cell(RXX, 150, rw, 56, 'Customer 1: side by side', { on: 3, now: ['3@side'], wait: '@side' }, 'ok');
    s += t.entry(X, Y(0), H, cols(SIX[0]), { on: 4, now: [], wait: '@line' }, 'ok') + t.entry(X, Y(1), H, cols(SIX[1]).slice(0, 1), { on: 4, now: [], wait: '@line' }, 'ok') + t.entry(X + EW.c, Y(1), H, cols(SIX[1]).slice(1), { on: 4, now: [], wait: '@line' }, 'bad') + [[3, '@four'], [5, '@six']].map(function (q) { return t.entry(X, Y(q[0]), H, cols(SIX[q[0]]), { on: 4, now: [], wait: q[1] }, 'bad'); }).join('') + t.cell(RXX, 222, rw, 56, 'Shop 1000: lines 2, 4 and 6', { on: 4, now: ['4@six'], wait: '@line' }, 'bad');
    s += t.cell(RXX, 294, rw, 56, '400 payments, from 400 customers', { on: 5, now: ['5@customers'], wait: '@four' }, '');
    s += t.tx(80, 486, 'The real index: one entry here, one there', { on: 6, now: [], wait: '@lie' }, B) + t.strip(80, 500, 1122, 50, 40, { on: 6, wait: '@lie' }) + t.marks(80, 500, 1122, 50, 40, { on: 6, wait: '@four' }) + t.tx(1168, 486, '400 places', { on: 6, now: ['6@places'], wait: '@places' }, Object.assign({ a: 'end' }, R));
    s += t.cell(RXX, 366, 168, 56, 'customer ?', { on: 7, now: ['7@customer'], wait: '@no' }, 'off') + t.cell(RXX + 180, 366, 150, 56, 'shop 1000', { on: 7, now: [], wait: '@question' }, 'blue') + t.cell(RXX + 342, 366, 168, 56, 'December', { on: 7, now: [], wait: '@question' }, 'blue');
    s += t.cell(80, 572, 540, 54, 'Where to begin?', { on: 7, now: ['7@begin'], wait: '@where' }, 'blue') + t.cell(660, 572, 540, 54, 'Only an idea: now the proof', { on: 8, now: ['8@proof'], wait: '@idea' }, 'blue');
    return { s: s, dy: 0 };
  };

  S[7] = function () {
    var s = '', y = 104;
    s += t.cell(560, y, 640, 66, 'your query: SELECT ...', { on: 0, now: [] }, '') + t.cell(80, y, 220, 66, 'EXPLAIN', { on: 1, now: ['1@explain'], wait: '@explain' }, 'blue') + t.cell(320, y, 220, 66, 'ANALYZE', { on: 3, now: ['3@analyze'], wait: '@analyze' }, 'blue');
    s += t.duo(80, 190, 540, 'EXPLAIN: show the plan', 'One part for each step of the work', { on: 2, now: ['2@plan'], wait: '@plan' }, NAVY, { on: 2, wait: '@part' });
    s += t.cell(420, 304, 200, 124, 'no rows', { on: 2, now: ['2@rows'], wait: '@not' }, 'off') + t.cell(80, 304, 286, 56, 'one step', { on: 2, now: ['2@step'], wait: '@part' }, 'blue') + t.cell(120, 372, 286, 56, 'one step', { on: 2, now: ['2@step'], wait: L(2, '@part', 200) }, 'blue');
    s += t.duo(660, 190, 540, 'ANALYZE: run it, and count', 'The plan has real numbers', { on: 3, now: ['3@run'], wait: '@run' }, NAVY, { on: 3, wait: '@count' });
    s += t.cell(660, 304, 540, 56, 'UPDATE, DELETE: rows really change', { on: 4, now: ['4@changes#2'], wait: '@changes' }, 'bad');
    s += t.cell(660, 372, 540, 56, 'The list of customer 4242', { on: 5, now: ['5@payments'], wait: '@begins' }, 'blue') + t.ter(80, 462, 1120, 2, TITLE, [[t.sql('EXPLAIN (ANALYZE, COSTS OFF) SELECT paid_at, amount FROM payments'), { on: 5, now: [], wait: '@begins' }], ['  WHERE customer_id = 4242 ORDER BY paid_at DESC;', { on: 5, now: [], wait: '@begins' }, 0, null, 'ty7b', L(5, '@begins', 700), 44]], { on: 5, now: [], wait: '@begins' });
    return k.typed({ s: s, dy: 4, go: {} }, 5);
  };

  // ---- the plans. > is written as &gt;
  var IS = '   -&gt;  Index Scan using payments_customer_idx on payments (... rows=14.00 loops=1)';
  var bars = function (x, y, n, w, g, h) { var c = t.C.ok, s = ''; for (var i = 0; i < n; i++) s += '<rect class="own" x="' + (x + i * g) + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="4" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.5"/>'; return s; };
  S[8] = function () {
    var s = '', Y = [364, 470, 576], X = 760, w = 440, up = function (i, o) { return t.arrow('M' + (X + 36) + ',' + (Y[i] - 5) + ' V' + (Y[i] - 38), X + 36, Y[i] - 42, 'u', o, '#3F8F5F') + part(bars(X + 72, Y[i] - 32, 14, 18, 25, 16), KP(Object.assign({}, o, { now: [] }))); };
    s += t.ter(80, 104, 1120, 6, TITLE, [[' Sort (... rows=14.00 loops=1)', { on: 0, now: ['5@sort'] }], ['   Sort Key: paid_at DESC', { on: 0, now: ['5@newest'] }], ['   ...', { on: 0, now: [] }], [IS, { on: 0, now: ['2@lowest', '3@index', '4@fourteen'] }], ['         Index Cond: (customer_id = 4242)', { on: 0, now: ['3@customer'] }], ['   ...', { on: 0, now: [] }]], { on: 0, now: [] });
    s += part('<rect class="own" x="92" y="155" width="1096" height="30" rx="5" fill="#fff" fill-opacity=".2"/>', KP({ on: 1, off: '2@furthest', now: [], wait: L(1, '@which', 0) })) + t.cell(80, Y[0], 520, 58, 'Which step runs first?', { on: 1, now: ['1@first'], wait: '@which' }, 'blue');
    s += t.num(726, Y[2] + 29, 1, { on: 2, wait: '@lowest' }) + t.cell(X, Y[2], w, 58, 'Index Scan', { on: 2, now: ['2@lowest'], wait: '@lowest' }, 'blue') + t.cell(80, Y[2], 520, 58, 'Go down to customer 4242', { on: 3, now: ['3@goes'], wait: '@goes' }, '') + t.arrow('M608,' + (Y[2] + 29) + ' H690', 696, Y[2] + 29, 'r', { on: 3, wait: '@goes' });
    s += up(2, { on: 4, wait: '@fourteen' }) + t.num(726, Y[1] + 29, 2, { on: 5, wait: '@sort' }) + t.cell(X, Y[1], w, 58, 'Sort', { on: 5, now: ['5@sort'], wait: '@sort' }, 'blue') + up(1, { on: 5, wait: '@puts' }) + t.cell(X, Y[0], w, 58, 'The list: newest first', { on: 5, now: ['5@newest'], wait: L(5, '@puts', 250) }, 'ok');
    s += t.cell(80, Y[1], 520, 58, 'Read it from the bottom to the top', { on: 6, now: ['6@bottom'], wait: '@bottom' }, 'ok');
    return { s: s, dy: 2 };
  };

  S[9] = function () {
    var s = '', X = 80, i, lv = [[322, 1, 0], [374, 3, 2], [426, 5, 3], [478, 9, 5]], cx = 350, tp = function (l, j) { var n = l[1], g = n > 5 ? 46 : 52; return cx + (j - (n - 1) / 2) * g - 17; };
    s += t.ter(80, 104, 1120, 4, TITLE, [[IS, { on: 0, now: [] }], ['         Index Cond: (customer_id = 4242)', { on: 0, now: [] }], ['         ...', { on: 0, now: [] }], ['         Buffers: shared ' + t.green('hit=4 read=14'), { on: 1, now: ['1@buffers', '3@buffers'], wait: '@line' }]], { on: 0, now: [] });
    // a page of 8 KB, before the tree comes
    s += t.tx(80, 334, 'A table and an index: files of pages', { on: 2, off: 4, now: [], wait: '@table' }, B) + t.tiles(80, 354, 11, 64, 54, 96, { on: 2, off: 4, wait: '@files' }) + t.page(830, 312, 370, 138, 'a page', { on: 2, off: 4, now: ['2@page'], wait: '@page' }, 'blue', '8 KB') + [0, 1, 2].map(function (q) { return t.sg(830, 312, 370, q, 250 - q * 40, 0, { on: 2, off: 4, now: [], wait: '@page' }); }).join('');
    // the tree: four levels, one page of each is used
    lv.forEach(function (l, r) { var o = { on: 4, now: [], wait: L(4, '@tree', r * 130) }; if (r) for (i = 0; i < l[1]; i++) { var p = lv[r - 1], up = Math.round(i * (p[1] - 1) / Math.max(1, l[1] - 1)); s += t.line('M' + (tp(p, up) + 17) + ',' + (p[0] + 36) + ' L' + (tp(l, i) + 17) + ',' + (l[0] - 2), o, '#C3CEE0', 1.6); } });
    lv.forEach(function (l, r) { var o = { on: 4, now: [], wait: L(4, '@tree', r * 130) }; for (i = 0; i < l[1]; i++) s += t.tiles(tp(l, i), l[0], 1, 0, 34, 34, o); });
    lv.forEach(function (l, r) { if (r) s += t.line('M' + (tp(lv[r - 1], lv[r - 1][2]) + 17) + ',' + (lv[r - 1][0] + 36) + ' L' + (tp(l, l[2]) + 17) + ',' + (l[0] - 2), { on: 5, wait: L(5, '@way', r * 150) }, '#3F8F5F', 4); s += t.tiles(tp(l, l[2]), l[0], 1, 0, 34, 34, { on: 5, wait: L(5, '@way', r * 150) }, 'ok'); });
    s += t.tx(80, 322, 'The index', { on: 4, now: ['4@index'], wait: '@index' }, B) + t.tx(80, 354, '4 levels', { on: 4, now: ['4@levels'], wait: '@four' }, { c: 'k' });
    s += t.tx(660, 322, 'The table', { on: 6, now: [], wait: '@row' }, B);
    for (i = 0; i < 14; i++) { var a = 660 + (i % 7) * 78, b = 336 + Math.floor(i / 7) * 92; s += t.tiles(a, b, 1, 0, 66, 80, { on: 6, wait: L(6, '@row', i * 60) }) + part('<rect class="own" x="' + (a + 8) + '" y="' + (b + 25 + (i * 5) % 4 * 11) + '" width="50" height="11" rx="4" fill="#BFE0CC" stroke="#79AF8E" stroke-width="1.4"/>', KP({ on: 6, now: [], wait: L(6, '@row', i * 60) })); }
    s += t.cell(80, 532, 340, 50, '4 pages of the index', { on: 5, now: ['5@four'], wait: '@four' }, 'ok') + t.cell(660, 532, 540, 50, '14 pages of the table', { on: 6, now: ['6@page'], wait: '@another' }, 'ok') + t.cell(434, 532, 212, 50, '14 addresses', { on: 5, now: ['5@fourteen'], wait: '@addresses' }, 'blue');
    s += t.cell(80, 492, 1120, 64, '18 pages', { on: 3, off: 4, now: ['3@eighteen'], wait: '@eighteen' }, 'blue') + t.tx(80, 592, 'hit: already in the memory, read: from outside', { on: 3, off: 4, now: [], wait: '@eighteen' }, { c: 'k' }) + t.cell(80, 594, 340, 50, '4 + 14 = 18 pages', { on: 6, now: ['6@eighteen'], wait: '@four' }, 'blue') + t.cell(434, 594, 376, 50, 'First run: hit=4 read=14, 0.766 ms', { on: 7, now: [], wait: '@counts' }, '', { s: 'font-size:20.5px;font-weight:600;fill:#22304F' }) + t.cell(824, 594, 376, 50, 'Second run: hit=18, 0.017 ms', { on: 7, now: [], wait: '@changes' }, '', { s: 'font-size:20.5px;font-weight:600;fill:#22304F' });
    return { s: s, dy: -2 };
  };
})();
