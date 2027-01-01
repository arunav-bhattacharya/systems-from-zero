/* Steps 2 to 8: the plan of the scan, the table with no order, the hotel without and with signs, the search by halves, how many looks, the trips to the disk. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[2] = function () {
    var s = '', X = 300, i;
    s += W.who('Emma', 176, 250, 1.6, { on: 0, now: ['1@emma'] });
    s += t.ter(X, 104, 900, 7, 'Emma’s SQL console', [[t.sql('EXPLAIN (ANALYZE, COSTS OFF) SELECT * FROM payments'), { on: 1, now: ['1@plan'], wait: '@asks' }], [t.sql('  WHERE payment_no = 4242424;'), { on: 1, now: [], wait: '@asks' }], [' ' + t.red('Seq Scan') + ' on payments (... rows=1.00 loops=1)', { on: 2, now: ['2@scan', '4@found'], wait: '@shows' }], ['   Filter: (payment_no = 4242424)', { on: 2, now: ['3@compares'], wait: L(2, '@shows', 150) }], ['   Rows Removed by Filter: ' + t.red('9999999'), { on: 2, now: ['4@threw'], wait: L(2, '@shows', 300) }], [' ...', { on: 2, now: [], wait: L(2, '@shows', 400) }], [' Execution Time: 3291.361 ms', { on: 2, now: ['6@three'], wait: L(2, '@shows', 450) }]], { on: 0 });
    s += t.tx(80, 426, 'The table', { on: 3, now: [], wait: '@reads' }, B) + t.tiles(X, 388, 30, 30.2, 24, 60, { on: 3, wait: '@reads' });
    for (i = 0; i < 29; i++) s += t.tiles(X + i * 30.2, 388, 1, 0, 24, 60, { on: 3, wait: L(3, '@start', i * 80) }, 'bad');
    s += t.tiles(X + 29 * 30.2, 388, 1, 0, 24, 60, { on: 4, wait: '@found' }, 'ok') + t.line('M' + X + ',470 H1194 m-9,-8 l9,8 l-9,8', { on: 3, wait: '@start' }, '#B4553F', 3.4);
    s += t.cell(80, 520, 300, 66, '1.4 GB', { on: 5, now: ['5@one'], wait: '@one' }, '') + t.tx(405, 562, '÷', { on: 5, now: [], wait: '@half' }, { a: 'middle', s: 'font-size:32px;font-weight:650' }) + t.cell(430, 520, 320, 66, '0.5 GB each second', { on: 5, now: ['5@half'], wait: '@half' }, '') + t.tx(775, 562, '=', { on: 6, now: [], wait: '@three' }, { a: 'middle', s: 'font-size:32px;font-weight:650' }) + t.cell(800, 520, 400, 66, 'about 3 s, for each search', { on: 6, now: ['6@three'], wait: '@three' }, 'bad');
    return { s: s, dy: 8 };
  };

  S[3] = function () {
    var s = '', X = 620, w = 580, row = function (i) { return 150 + i * 46; }, V = [['1886', '6180340', '@six'], ['1189', '2360679', '@two'], ['493', '8541018', '@eight']], q = '', i;
    s += t.cell(80, 104, 480, 58, 'On which page is 4242424?', { on: 1, now: ['1@where'], wait: 0 }, 'blue') + t.cell(80, 180, 480, 58, 'no index on the payment number', { on: 2, now: ['2@nobody'], wait: '@index' }, 'off');
    s += t.sheet(80, 262, 480, 330, { on: 2, now: ['2@table', '3@table'], wait: '@table' }) + t.tx(104, 302, 'The table: a file of pages', { on: 2, now: [], wait: '@table' }, B);
    for (i = 0; i < 5; i++) s += t.tiles(104, 322 + i * 51, 10, 44, 36, 43, { on: 2, off: '7@nothing', wait: L(2, '@table', 80 + i * 60) });
    s += t.tiles(104, 322, 1, 44, 36, 43, { on: 3, off: '7@nothing', wait: '@block' }, 'blue');
    for (i = 0; i < 50; i++) { var a = 104 + (i % 10) * 44, b = 322 + Math.floor(i / 10) * 51; q += t.tile(a, b, 36, 43, 'bad') + text(a + 18, b + 34, '?', { a: 'middle', s: 'font-size:22px;font-weight:650;fill:#8E4636' }); }
    s += part(q, KP({ on: 7, now: [], wait: '@nothing' }));
    // one page, open: 55 rows
    s += t.page(X, 104, w, 330, 'page 0', { on: 3, now: ['3@block'], wait: '@block' }, 'blue', '8 KB');
    V.forEach(function (v, i) { s += t.tx(X + 24, row(i) + 30, 'shop ' + v[0], { on: 5, now: ['5@shop'], wait: L(5, '@shop', i * 200) }, {}) + t.cell(X + 190, row(i) + 2, 180, 40, v[1], { on: 6, now: ['6' + v[2]], wait: v[2] }, '') + part('<rect class="own" x="' + (X + 24) + '" y="' + (row(i) + 18) + '" width="130" height="8" rx="4" fill="#D3DBE8"/><rect class="own" x="' + (X + 190) + '" y="' + (row(i) + 18) + '" width="150" height="8" rx="4" fill="#D3DBE8"/>', KP({ on: 3, off: '5@shop', now: [], wait: '@rows' })); });
    s += part([0, 1, 2].map(function (i) { return '<rect class="own" x="' + (X + 24) + '" y="' + (row(3) + 16 + i * 24) + '" width="130" height="8" rx="4" fill="#D3DBE8"/><rect class="own" x="' + (X + 190) + '" y="' + (row(3) + 16 + i * 24) + '" width="150" height="8" rx="4" fill="#D3DBE8"/>'; }).join(''), KP({ on: 3, now: [], wait: '@rows' }));
    s += t.tx(X + w - 24, 178, '55 rows', { on: 3, now: ['3@rows'], wait: '@rows' }, Object.assign({ a: 'end' }, B));
    s += t.cell(X + 20, 376, 340, 44, 'a new row', { on: 4, now: ['4@row'], wait: '@goes' }, 'blue') + t.arrow('M' + (X + 440) + ',196 V406 H' + (X + 372), X + 372, 406, 'l', { on: 4, wait: '@lie' }) + t.tx(X + w - 24, 300, 'as they', { on: 4, now: [], wait: '@lie' }, { a: 'end', c: 'k' }) + t.tx(X + w - 24, 330, 'came', { on: 4, now: [], wait: '@lie' }, { a: 'end', c: 'k' });
    s += t.cell(X, 458, w, 50, 'Each shop: 100 numbers in advance', { on: 5, off: '8@test', now: ['5@blocks'], wait: '@advance' }, '') + t.cell(X, 524, w, 50, 'So the numbers come mixed', { on: 5, off: '8@test', now: ['5@mixed'], wait: '@mixed' }, 'bad');
    s += t.duo(X, 474, w, 'The test table: 1,000 rows', 'A scan takes 0.2 ms, and nobody sees it', { on: 8, now: ['8@test'], wait: '@test' }, NAVY, { on: 8, wait: '@scan' });
    return { s: s, dy: 14 };
  };

  // steps 4 and 5: one hotel. The house at the left, one corridor and the entrance hall at the right
  var HX = 80, HY = 104, CX = 370, CY = 104, CW = 830, CH = 214, EX = 370, EY = 346, EW = 400, EH = 204, DX = [460, 570, 680, 790, 900], FL = CY + CH - 42, GY = CY + CH - 14, NX = 800;
  var guy = function (id, mv, keys) { k.fly(id, mv, mv ? keys : [[0, keys[keys.length - 1][1], keys[keys.length - 1][2]]]); };
  S[4] = function () {
    var s = t.DEF, i, n, T0 = L(2, '@walk', 300), T1 = L(2, '@each', 500);
    s += t.hotel(HX, HY, { on: 0 }, 0);
    for (n = 1; n < 7; n++) s += t.floor(HX, HY, n, { on: n > 1 ? 3 : 2, wait: n > 1 ? L(3, '@walk', (n - 2) * 260) : '@walk' }, 'bad');
    s += t.cell(NX, 346, 400, 50, '6,000 rooms', { on: 1, now: ['1@six'], wait: '@six' }, '') + t.room(EX, EY, EW, EH, { on: 1, now: [], wait: '@look' }, 'Entrance hall') + t.guest(440, EY + EH - 14, 1.4, { on: 1, off: '2@walk', now: ['1@room'], wait: '@look' });
    s += t.cell(556, EY + 54, 190, 62, 'no sign', { on: 2, now: ['2@signs'], wait: '@no' }, 'off');
    s += t.room(CX, CY, CW, CH, { on: 2, now: [], wait: '@walk' }, '') + t.doors(DX, FL, { on: 2, wait: '@walk' });
    DX.forEach(function (x, i) { s += t.plate(x, CY + 10, ['3187', '1052', '5420', '2716', '1909'][i], { on: 2, now: [], wait: T0 + (T1 - T0) * (x - 405) / 620 }, 'bad'); });
    s += t.tx(956, CY + 30, '...', { on: 2, now: [], wait: '@walk' }, B) + t.guest(405, GY, 1.4, { on: 2, now: ['2@walk'], wait: '@walk' }, 'g4b');
    s += t.cell(NX, 414, 400, 50, '10 rooms: fine', { on: 3, now: ['3@ten'], wait: '@ten' }, 'ok') + t.cell(NX, 482, 400, 50, '6,000 rooms: all evening', { on: 3, now: ['3@evening'], wait: '@thousand' }, 'bad');
    s += t.cell(CX, 584, CW, 56, 'A scan does this with the rows of a table', { on: 4, now: ['4@scan'], wait: '@scan' }, 'bad');
    var z = [620, 0], go = { 0: function () { k.fly('g4b', false, [[0, [0, 0], 1]]); }, 2: function (mv) { guy('g4b', mv, [[0, [0, 0], 1], [T0, [0, 0], 1, 'linear'], [T1, z, 1]]); } };
    [1, 3, 4].forEach(function (j) { go[j] = function () { k.fly('g4b', false, [[0, j === 1 ? [0, 0] : z, 1]]); }; });
    return { s: s, dy: 0, go: go };
  };
  S[5] = function () {
    var s = t.DEF, n, z = [-232, 0];
    s += t.hotel(HX, HY, { on: 0 }, 0) + t.digits(HX, HY, { on: 1, wait: '@signs' }) + t.room(EX, EY, EW, EH, { on: 0, now: [] }, '') + t.tx(EX + 18, EY + 31, 'Entrance hall', { on: 0, now: [] }, B) + t.guest(440, EY + EH - 14, 1.3, { on: 0, off: '2@floor', now: [] });
    s += t.board(560, EY, 190, '4000 to 4999', 'floor 4', { on: 1, now: ['1@sign'], wait: '@sign' }) + t.floor(HX, HY, 4, { on: 1, wait: '@floor' }, 'ok');
    s += t.room(CX, CY, CW, CH, { on: 2, now: [], wait: 0 }, '') + t.doors(DX, FL, { on: 2, wait: 0 }) + t.tx(956, CY + 30, '...', { on: 2, now: [], wait: 0 }, B) + t.board(996, CY, 190, '4200 to 4299', 'to the left', { on: 2, now: ['2@sign'], wait: '@sign' }) + t.guest(962, GY, 1.3, { on: 2, now: ['3@stand#2'], wait: '@floor' }, 'g5b', 0);
    DX.forEach(function (x, i) { if (i !== 2) s += t.plate(x, CY + 10, '' + (4240 + i), { on: 3, now: [], wait: L(3, '@doors', i * 120) }, ''); });
    s += t.plate(DX[2], CY + 10, '4242', { on: 3, now: ['3@room'], wait: L(3, '@doors', 240) }, 'ok') + t.ring(DX[2] - 38, FL - 122, 76, 124, { on: 3, now: [], wait: '@stand#2' });
    [['The sign in the hall', '@two'], ['The sign on the floor', '@signs'], ['The corridor', '@corridor']].forEach(function (q, i) { var y = 346 + i * 52; s += t.cell(NX + 46, y, 354, 44, q[0], { on: 4, now: ['4' + q[1]], wait: q[1] }, 'ok') + t.num(NX + 18, y + 22, i + 1, { on: 4, wait: q[1] }); });
    for (n = 1; n < 7; n++) if (n !== 4) s += t.floor(HX, HY, n, { on: 5, wait: '@leave' }, 'off');
    s += t.cell(NX, 504, 400, 46, 'One look: five floors are out', { on: 5, now: ['5@one'], wait: '@enough' }, 'ok') + t.cell(CX, 584, CW, 56, 'Can a table with 10,000,000 rows have such signs?', { on: 6, now: ['6@table'], wait: '@table' }, 'blue');
    var go = { 3: function (mv) { guy('g5b', mv, [[0, [0, 0], 1], [L(3, '@order', 0), [0, 0], 1], [L(3, '@stand#2', 0), z, 1]]); } };
    [0, 1, 2, 4, 5, 6].forEach(function (j) { go[j] = function () { k.fly('g5b', false, [[0, j < 3 ? [0, 0] : z, 1]]); }; });
    return { s: s, dy: 0, go: go };
  };

  // step 6: a number n of 1 to 100 stands at X(n)
  S[6] = function () {
    var s = '', X = function (n) { return 200 + (n - .5) * 8.1; }, Y = function (i) { return 176 + i * 50; }, Q = [[1, 100, 50, 'too high', '3@fifty', '3@high'], [1, 49, 25, 'too low', '4@twenty', '4@low'], [26, 49, 37, 'too low', '5@thirty'], [38, 49, 43, 'too high', '5@forty'], [38, 42, 40, 'too low', '5@forty#2'], [41, 42, 41, 'too low', '5@one'], [42, 42, 42, 'found', '5@seventh']];
    s += t.tx(80, 138, 'A list in order', { on: 1, off: '2@small', now: [], wait: '@list' }, B) + ['1', '2', '3', '4', '5', '6', '...', '10,000,000'].map(function (q, i) { return t.cell(300 + i * 92, 104, i === 7 ? 170 : 80, 54, q, { on: 1, off: '2@small', now: i === 7 ? ['1@large'] : i ? [] : ['1@small'], wait: i < 7 ? L(1, '@numbers', i * 90) : '@large' }, ''); }).join('');
    s += t.tx(80, 138, '1 to 100', { on: 2, now: [], wait: '@small' }, B) + t.cell(200, 112, 810, 38, '', { on: 2, now: ['2@list'], wait: '@small' }, '') + t.tx(214, 139, '1', { on: 2, now: [], wait: '@small' }, { c: 'k' }) + t.tx(998, 139, '100', { on: 2, now: [], wait: '@small' }, { a: 'end', c: 'k' });
    s += t.line('M' + X(42) + ',152 V' + (Y(7) - 8), { on: 2, wait: '@forty' }, '#3F8F5F', 3, '3 8') + t.cell(X(42) - 27, 108, 54, 46, '42', { on: 2, now: ['2@forty'], wait: '@forty' }, 'ok');
    Q.forEach(function (q, i) {
      var b = +q[4][0], w = q[4].slice(1), y = Y(i), o = { on: b, now: [], wait: w }, a = X(q[0] - .5), z = X(q[1] + .5), m = X(q[2]);
      s += t.tx(80, y + 29, 'Look ' + (i + 1), o, { c: 'k' }) + part('<rect class="own" x="200" y="' + (y + 15) + '" width="810" height="10" rx="5" fill="#E6EAF1"/>', KP(o)) + part('<rect class="own" x="' + a + '" y="' + (y + 9) + '" width="' + (z - a) + '" height="22" rx="5" fill="#BBD0F2"/>', KP(o));
      // the part that is out gets grey at its words; the last two ranges are short, so their numbers stand beside them
      if (i < 2) { var g0 = i ? a : m, g1 = i ? m : z; s += part('<rect class="own" x="' + (g0 - 1) + '" y="' + (y + 7) + '" width="' + (g1 - g0 + 2) + '" height="26" fill="#fff"/><rect class="own" x="' + g0 + '" y="' + (y + 9) + '" width="' + (g1 - g0) + '" height="22" rx="5" fill="#E1E6EF"/>', KP({ on: b, now: [], wait: i ? '@lower' : '@upper' })); }
      if (i === 4 || i === 5) s += part('<rect class="own" x="562" y="' + (y + 5) + '" width="104" height="30" fill="#fff"/>' + text(614, y + 27, q[0] + ' to ' + q[1], { a: 'middle', c: 'k', s: 'font-size:22px' }), KP(o));
      s += t.cell(m - 25, y + 1, 50, 38, '' + q[2], { on: b, now: [q[4]], wait: w }, i === 6 ? 'ok' : 'blue') + t.tx(1050, y + 29, q[3], { on: b, now: [], wait: q[5] ? q[5].slice(1) : L(b, w, 250) }, i === 6 ? G : B);
    });
    s += t.cell(80, 550, 1120, 58, 'Search by halves: each look throws away half of the rest', { on: 6, now: ['6@halves'], wait: '@halves' }, 'ok');
    return { s: s, dy: 6 };
  };

  S[7] = function () {
    var s = '', Y = function (i) { return 150 + i * 62; }, dots = function (i, a, b, o, kind) { var h = ''; for (var j = a; j < b; j++) h += '<rect class="own" x="' + (320 + j * 31) + '" y="' + (Y(i) + 8) + '" width="24" height="32" rx="6" fill="' + (kind === 'b' ? '#7FA3E0' : '#C6D5EE') + '"/>'; return part(h, KP(Object.assign({ now: [] }, o))); };
    var row = function (i, n, c, o, oc) { return t.tx(290, Y(i) + 33, n, o, Object.assign({ a: 'end' }, B)) + t.tx(1200, Y(i) + 33, c + ' looks', oc, Object.assign({ a: 'end' }, B)); };
    s += t.tx(290, 128, 'Numbers', { on: 0, now: [] }, { a: 'end', c: 'k' }) + t.tx(320, 128, 'One box = one look', { on: 0, now: [] }, { c: 'k' });
    s += row(0, '100', 7, { on: 0, now: [] }, { on: 0, now: [] }) + dots(0, 0, 7, { on: 0 });
    s += t.tx(290, Y(1) + 33, '200', { on: 1, now: ['1@two'], wait: '@two' }, Object.assign({ a: 'end' }, B)) + t.tx(320, Y(1) + 33, '?', { on: 1, off: '2@first', now: ['1@looks'], wait: '@many' }, B) + dots(1, 7, 8, { on: 2, wait: '@first' }, 'b') + dots(1, 0, 7, { on: 2, wait: '@hundred' }) + t.tx(1200, Y(1) + 33, '8 looks', { on: 2, now: ['2@eight'], wait: '@eight' }, Object.assign({ a: 'end' }, B));
    s += row(2, '1,000', 10, { on: 4, now: [], wait: '@thousand' }, { on: 4, now: ['4@ten'], wait: '@ten' }) + dots(2, 0, 10, { on: 4, wait: '@ten' });
    s += row(3, '1,000,000', 20, { on: 4, now: [], wait: '@times' }, { on: 5, now: ['5@twenty'], wait: '@twenty' }) + dots(3, 0, 10, { on: 4, wait: '@double' }) + dots(3, 10, 20, { on: 4, wait: '@double' }, 'b');
    s += row(4, '10,000,000', 24, { on: 5, now: [], wait: '@million#2' }, { on: 5, now: ['5@twenty#2'], wait: '@twenty#2' }) + dots(4, 0, 20, { on: 5, wait: '@million#2' }) + dots(4, 20, 24, { on: 5, wait: '@twenty#2' }, 'b');
    s += t.cell(80, 490, 1120, 56, 'A list twice as long: one look more', { on: 3, now: ['3@one'], wait: '@twice' }, 'blue');
    s += t.cell(80, 566, 540, 56, '24 looks, and not 10,000,000', { on: 6, now: ['6@better'], wait: '@better' }, 'ok') + t.cell(660, 566, 540, 56, 'Is it good enough?', { on: 6, now: ['6@enough'], wait: '@good' }, 'blue');
    return { s: s, dy: 4 };
  };

  S[8] = function () {
    var s = '', P = function (i) { return 80 + i * 40.15; }, M = function (i) { return P(i) + 18; }, J = [14, 7, 10, 12, 11], y = 186, i, h;
    s += t.tx(80, 128, 'The sorted list, on the disk', { on: 0, now: ['1@disk'] }, B) + t.tiles(P(0), y, 28, 40.15, 36, 62, { on: 1, wait: 0 });
    J.forEach(function (p, i) { var w = i < 4 ? L(2, '@far', i * 520 - 300) : '@one', o = { on: i < 4 ? 2 : 5, wait: w }; if (i) { var a = M(J[i - 1]), b = M(p), g = b > a ? -12 : 12; s += t.line('M' + a + ',' + (y - 24) + ' C' + a + ',' + (y - 40 - Math.abs(b - a) * .1) + ' ' + b + ',' + (y - 40 - Math.abs(b - a) * .1) + ' ' + b + ',' + (y - 24), o, '#8FA9D6', 2.6); } s += t.tiles(P(p), y, 1, 0, 36, 62, o, i < 4 ? 'bad' : 'blue') + t.num(M(p), y + 38, i + 1, o); });
    // one page, open: 366 numbers as dots
    h = ''; for (i = 0; i < 366; i++) h += '<circle class="own" cx="' + (102 + (i % 61) * 8.35) + '" cy="' + (350 + Math.floor(i / 61) * 24) + '" r="2.700" fill="#A9B8D2"/>';
    s += t.line('M' + M(11) + ',' + (y + 66) + ' V286', { on: 3, wait: '@page' }, '#8FA9D6', 2.6) + t.tx(M(11) + 12, y + 86, 'the last page', { on: 3, off: 5, now: [], wait: '@page' }, { s: 'font-size:21px;fill:#4A5670' }) + t.tx(M(11) + 12, y + 86, 'look 5', { on: 5, now: [], wait: '@one' }, { s: 'font-size:21px;fill:#4A5670' }) + t.page(80, 290, 540, 210, 'One page of the list', { on: 3, now: ['3@page', '5@pages'], wait: '@page' }, 'blue', '8 KB') + part(h, KP({ on: 3, now: [], wait: '@page' }));
    s += t.cell(80, 522, 260, 50, '366 numbers', { on: 5, now: ['5@hundred'], wait: '@three' }, '') + t.cell(360, 522, 260, 50, 'we used one', { on: 5, now: ['5@one'], wait: '@used' }, 'bad') + part('<circle class="own" cx="' + (102 + 30 * 8.35) + '" cy="398" r="9" fill="#2E5FB4"/>', KP({ on: 5, now: [], wait: '@one#2' }));
    s += part('<rect class="own" x="86" y="330" width="532" height="58" rx="6" fill="#fff" fill-opacity=".78"/><rect class="own" x="86" y="388" width="254" height="22" fill="#fff" fill-opacity=".78"/>', KP({ on: 6, now: [], wait: '@half' }));
    s += t.duo(660, 290, 540, '24 looks: about 15 pages', 'The last looks stay inside one page', { on: 3, now: ['3@fifteen'], wait: '@twenty' }, NAVY, { on: 3, wait: '@twenty' }) + t.duo(660, 404, 540, 'Each page: a trip to the disk', 'The search waits', { on: 4, now: ['4@trip'], wait: '@trip' }, RED, { on: 4, wait: '@waits' }, R) + t.cell(660, 522, 540, 50, 'One answer: higher, or lower', { on: 6, now: ['6@higher'], wait: '@higher' }, '');
    s += t.cell(80, 592, 1120, 50, 'How can one page throw away more?', { on: 7, now: ['7@more'], wait: 0 }, 'blue');
    return { s: s, dy: 0 };
  };
})();
