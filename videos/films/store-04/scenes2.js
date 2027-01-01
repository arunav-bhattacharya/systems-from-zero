/* Steps 9 to 18: a page full of signs, signs for the signs, the B+tree, the index of Emma, the way of the number, four pages, the walk along the leaves, room in a leaf, the split, the new root. */
(function () {
  var k = KIT, S = k.S, t = k.tl, T = t.T, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED, OK = '#3F8F5F';
  // the two typed lines are SQL, and no shell commands: their key words are green
  ['CREATE INDEX payments_no_idx ON payments (payment_no);', 'EXPLAIN (ANALYZE, COSTS OFF) SELECT * FROM payments WHERE payment_no = 4242424;'].forEach(function (q) { k.LINES[q] = t.sql(q); });

  S[9] = function () {
    var s = '', X = 420, w = 340, Y = 104, P = function (i) { return 80 + i * 11.23; }, y = 440, r = function (i) { return Y + 37 + i * 32; }, p43 = P(42) + 4.3;
    s += t.tiles(80, y, 100, 11.23, 8.6, 66, { on: 1, wait: '@pages' }) + [['page 1', 80, 'start', '@pages'], ['page 100', 1200, 'end', '@pages']].map(function (q) { return t.tx(q[1], y - 16, q[0], { on: 1, now: [], wait: q[3] }, { a: q[2], c: 'k' }); }).join('') + t.tx(80, y + 98, '100 numbers in each page', { on: 1, now: ['1@put'], wait: '@put' }, { c: 'k' }) + t.tx(1200, y + 98, '10,000 numbers in order', { on: 1, now: [], wait: 0 }, { a: 'end', c: 'k' });
    s += t.page(X, Y, w, 236, 'a page of signs', { on: 2, now: ['2@page', '5@page'], wait: '@write' }, 'blue', '8 KB') + [['from 1: page 1', '@signs', 0], ['from 101: page 2', '@signs', 150], ['...', '@signs', 300], ['from 4,201: page 43', '@signs', 450], ['from 4,301: page 44', '@signs', 600], ['...', '@signs', 750]].map(function (q, i) { return t.sg(X, Y, w, i, q[0], 0, { on: 2, now: i === 0 ? ['2@number'] : i === 4 ? ['4@next'] : [], wait: L(2, q[1], q[2]) }); }).join('');
    s += t.cell(80, 104, 300, 56, 'Look for 4,242', { on: 3, now: ['3@look'], wait: '@look' }, 'blue') + t.sg(X, Y, w, 3, 'from 4,201: page 43', 0, { on: 3, now: ['3@from'], wait: '@from' }, 'ok') + t.cell(800, r(4) - 2, 180, 42, 'too high', { on: 4, now: ['4@high'], wait: '@high' }, '') + t.cell(800, r(3) - 20, 180, 42, 'this one', { on: 4, now: ['4@right'], wait: '@right' }, 'ok');
    s += t.line('M' + (X + 90) + ',342 C' + (X + 90) + ',390 ' + p43 + ',380 ' + p43 + ',' + (y - 6), { on: 4, wait: '@right' }, OK, 5) + t.tiles(P(42), y, 1, 0, 8.6, 66, { on: 4, wait: '@right' }, 'ok') + t.tx(p43 + 14, y - 16, 'page 43', { on: 4, now: [], wait: '@right' }, G);
    s += t.cell(800, 104, 400, 46, '100 signs in one page', { on: 2, now: ['2@hundred'], wait: '@hundred' }, 'blue') + t.cell(800, 158, 400, 46, 'Quick: the page is in memory', { on: 5, now: ['5@quick'], wait: '@quick' }, 'ok');
    s += part('<rect class="own" x="78" y="' + (y - 3) + '" width="' + (P(42) - 80) + '" height="73" fill="#fff" fill-opacity=".74"/><rect class="own" x="' + (P(43) - 1) + '" y="' + (y - 3) + '" width="' + (1203 - P(43)) + '" height="73" fill="#fff" fill-opacity=".74"/>', KP({ on: 6, now: [], wait: '@ninety' }));
    s += t.cell(80, 564, 540, 56, '1 page of signs read', { on: 6, now: ['6@one'], wait: '@read' }, 'blue') + t.cell(660, 564, 540, 56, '99 of 100 pages are out', { on: 6, now: ['6@out'], wait: '@ninety' }, 'ok');
    return { s: s, dy: 6 };
  };

  S[10] = function () {
    var s = '', X = 540, w = 660, Y = function (i) { return 104 + i * 104; }, i, ln = '';
    var M = function (i) { return 80 + i * 84; }, Z = [['1 page', '100 numbers', 3, '@one', '@hundred', '1 look'], ['1 level of signs', '100 x 100 = 10,000', 4, '@level', '@hundred', '2 looks'], ['2 levels of signs', '100 x 10,000 = 1,000,000', 5, '@two', '@hundred', '3 looks'], ['3 levels of signs', '100 x 1,000,000 = 100,000,000', 5, '@three', '@hundred#2', '4 looks']];
    for (i = 0; i < 5; i++) ln += 'M' + (M(i) + 32) + ',334 V404 ';
    s += t.tx(80, 128, 'Pages of signs', { on: 0, now: [] }, B) + t.tiles(80, 408, 27, 14.9, 11, 66, { on: 0 }) + t.tx(80, 506, 'Pages with numbers', { on: 0, now: [] }, { c: 'k' });
    s += t.line('M' + (M(2) + 32) + ',334 V404', { on: 0 }) + t.tiles(M(2), 262, 1, 0, 64, 70, { on: 0 }, 'blue') + [0, 1, 3, 4].map(function (j, n) { var o = { on: 1, wait: L(1, '@many', n * 130) }; return t.line('M' + (M(j) + 32) + ',334 V404', o) + t.tiles(M(j), 262, 1, 0, 64, 70, o, 'blue'); }).join('');
    s += t.line([0, 1, 2, 3, 4].map(function (j) { return 'M' + (M(2) + 32) + ',222 C' + (M(2) + 32) + ',244 ' + (M(j) + 32) + ',238 ' + (M(j) + 32) + ',258'; }).join(' '), { on: 2, wait: '@signs#2' }, '#3F8F5F', 3) + t.tiles(M(2), 150, 1, 0, 64, 70, { on: 2, wait: '@page#2' }, 'ok') + ['signs for', 'the signs'].map(function (q, i) { return t.tx(M(2) + 80, 180 + i * 30, q, { on: 2, now: [], wait: '@signs#2' }, G); }).join('');
    Z.forEach(function (q, i) { var b = q[2]; s += t.sheet(X, Y(i), w, 84, { on: b, now: [b + q[3]], wait: q[3] }) + t.tx(X + 22, Y(i) + 51, q[0], { on: b, now: [], wait: q[3] }, B) + part('<text x="' + (X + 540) + '" y="' + (Y(i) + 51) + '" text-anchor="end" style="font-size:' + (i === 3 ? 21.5 : 22) + 'px;font-weight:600">' + q[1].replace(/ x /g, ' × ') + '</text>', KP({ on: b, now: [], wait: q[4] })) + t.cell(X + 556, Y(i) + 20, 92, 44, q[5], { on: 6, now: [], wait: L(6, '@costs', i * 160) }, 'blue', { s: 'font-size:21px;font-weight:650' }); });
    s += t.cell(80, 552, 1120, 58, 'One look more, and 100 times as many numbers', { on: 6, now: ['6@hundred'], wait: '@gives' }, 'ok');
    return { s: s, dy: 6 };
  };

  S[11] = function () {
    var s = t.DEF, z = .48;
    s += t.tree({ r: { on: 1, now: ['1@top', '4@root'], wait: '@top' }, m: { on: 1, now: ['1@more'], wait: '@more' }, l: { on: 2, now: ['5@leaves'], wait: '@bottom' }, n: { on: 2, now: [], wait: '@bottom' }, a: { on: 3, now: ['3@address'], wait: '@address' }, t: { on: 6, now: ['6@table'], wait: '@rows' } });
    s += t.cell(80, 98, 350, 46, 'This is a B+tree', { on: 4, now: ['4@tree'], wait: '@plus' }, 'blue') + t.cell(80, 152, 350, 42, 'A normal index in PostgreSQL', { on: 6, now: ['6@postgresql'], wait: '@postgresql' }, '');
    s += t.cell(810, 126, 108, 46, 'The root', { on: 4, now: ['4@root'], wait: '@root' }, 'blue', { s: 'font-size:22px;font-weight:650' }) + t.room(934, 98, 266, 102, { on: 4, now: ['4@sign'], wait: '@sign' }, '', 11) + t.board(972, 96, 190, '4000 to 4999', 'floor 4', { on: 4, now: [], wait: '@sign' });
    s += t.cell(660, 582, 130, 46, 'The leaves', { on: 5, now: ['5@leaves'], wait: '@leaves' }, 'blue', { s: 'font-size:22px;font-weight:650' }) + t.room(810, 566, 390, 78, { on: 5, now: ['5@corridors'], wait: '@corridors' }, '', 14) + part([0, 1, 2, 3, 4, 5].map(function (i) { return '<g transform="translate(' + (846 + i * 64) + ' 632) scale(' + z + ')">' + t.door(0, 0) + '</g>'; }).join(''), KP({ on: 5, now: [], wait: '@corridors' }));
    s += t.line('M700,510 C700,540 570,536 570,576', { on: 6, wait: '@rows' }, '#3F8F5F', 4) + t.tiles(t.TX(7), T.t[1] + 14, 1, 0, 36, 50, { on: 6, wait: '@rows' }, 'ok');
    return { s: s, dy: 0 };
  };

  S[12] = function () {
    var s = '', o = function (b, w, now) { return { on: b, off: '4@root', now: now || [], wait: w }; };
    s += t.ter(80, 104, 1120, 3, 'Emma’s SQL console', [['CREATE INDEX payments_no_idx ON payments (payment_no);', { on: 1, off: '4@root', now: ['1@line'], wait: 0 }, 0, null, 'ty12', L(1, '@one', 0), 46], ['CREATE INDEX', o(2, '@writes')], ['Time: 12178.294 ms (00:12.178)', o(2, '@takes', ['2@twelve'])]], { on: 0, off: '4@root', now: [] });
    s += [['read all rows', '@reads', 80], ['sort the numbers', '@sorts', 466], ['write the pages', '@writes', 852]].map(function (q, i) { return t.cell(q[2], 296, 348, 64, q[0], o(2, q[1], ['2' + q[1]]), 'blue') + (i < 2 ? t.arrow('M' + (q[2] + 354) + ',328 h20', q[2] + 376, 328, 'r', o(2, L(2, q[1], 200))) : ''); }).join('');
    s += t.page(80, 400, 540, 140, 'a real page', o(3, 0, ['3@page']), 'blue', '8 KB') + t.tx(350, 498, 'room for about 400 entries', o(3, '@room', ['3@hundred']), Object.assign({ a: 'middle' }, B)) + t.cell(660, 430, 540, 80, 'How many levels does this tree have?', o(3, '@many', ['3@levels']), 'blue');
    s += t.tree({ r: { on: 4, now: ['4@root'], wait: L(4, '@root', 300) }, m: { on: 4, now: ['4@pages'], wait: '@pages' }, l: { on: 5, now: ['5@leaves'], wait: '@leaves' }, n: { on: 5, now: [], wait: '@leaves' }, a: { on: 6, now: [], wait: '@leaf' } });
    s += t.cell(80, 98, 380, 46, 'The root: 97 signs', { on: 4, now: ['4@ninety'], wait: '@ninety' }, 'blue') + t.cell(80, 154, 380, 46, '97 pages of signs', { on: 4, now: ['4@pages'], wait: '@pages' }, 'blue') + t.cell(820, 98, 380, 46, 'Each: about 280 leaves', { on: 5, now: ['5@two'], wait: '@two' }, 'blue') + t.cell(820, 154, 380, 46, 'Together: 27,323 leaves', { on: 5, now: ['5@twenty'], wait: '@together' }, 'blue');
    s += t.cell(660, 530, 540, 48, 'Each leaf: 366 numbers', { on: 6, now: ['6@three'], wait: '@three' }, 'blue') + t.cell(660, 590, 540, 52, '27,323 × 366 = about 10,000,000', { on: 6, now: ['6@ten'], wait: '@together' }, 'ok') + t.cell(80, 530, 540, 112, 'Three levels are enough', { on: 7, now: ['7@three'], wait: '@three' }, 'ok');
    return k.typed({ s: s, dy: 0, go: {} }, 7);
  };

  S[13] = function () {
    var s = '', z = { on: 0, now: [] };
    s += t.tree({ r: z, m: z, l: z, n: z, a: z, t: z });
    s += t.cell(80, 98, 340, 46, 'Look for 4242424', { on: 1, now: ['1@number'], wait: '@number' }, 'blue') + t.ring(T.r[0], T.r[1], T.r[2], T.r[3], { on: 1, now: [], wait: '@root' });
    s += t.sg(T.r[0], T.r[1], 300, 0, 'from 4157761: page 11405', 0, { on: 2, now: ['2@last'], wait: '@last' }, 'ok') + t.cell(820, 98, 380, 46, '4157761 is not too high', { on: 2, now: ['2@higher'], wait: '@higher' }, 'ok') + t.cell(820, 154, 380, 46, '4261705 is too high', { on: 2, now: [], wait: L(2, '@higher', 500) }, '') + t.way(T.r, T.m[1], { on: 2, wait: '@leads' }) + t.ring(T.m[1][0], T.m[1][1], 300, 102, { on: 2, now: [], wait: '@page' });
    s += t.sg(T.m[1][0], T.m[1][1], 300, 0, 'from 4242307: page 11634', 0, { on: 3, now: ['3@same'], wait: '@same' }, 'ok') + t.way(T.m[1], T.l[1], { on: 3, wait: '@leads' }) + t.ring(T.l[1][0], T.l[1][1], 256, 134, { on: 3, now: [], wait: '@leaf' });
    s += t.sg(T.l[1][0], T.l[1][1], 256, 1, '4242424', '(178599, 12)', { on: 4, now: ['4@number', '4@address'], wait: '@number' }, 'ok');
    s += t.line('M700,512 C700,540 570,536 570,576', { on: 5, wait: '@says' }, OK, 5) + t.tiles(t.TX(7), T.t[1] + 14, 1, 0, 36, 50, { on: 5, wait: '@page' }, 'ok') + t.duo(660, 566, 540, 'page 178599, slot 12', 'shop 7, 24 November 2026, €53.24', { on: 5, now: ['5@slot'], wait: '@page' }, GREEN, { on: 5, now: ['5@row'], wait: '@reads' }, null, 78);
    s += [[467, 149, '@three'], [467, 287, L(6, '@three', 250)], [748, 391, L(6, '@three', 500)], [602, 605, '@one']].map(function (q, i) { return t.num(q[0], q[1], i + 1, { on: 6, wait: q[2] }); }).join('') + t.cell(80, 154, 340, 46, '3 + 1 = 4 pages', { on: 6, now: ['6@four'], wait: '@four' }, 'ok');
    return { s: s, dy: 0 };
  };

  // step 14: 181,824 pages = 800 points
  S[14] = function () {
    var s = '', X = 300;
    s += t.ter(80, 104, 1120, 5, 'Emma’s SQL console', [['EXPLAIN (ANALYZE, COSTS OFF) SELECT * FROM payments WHERE payment_no = 4242424;', { on: 1, now: ['1@runs'], wait: 0 }, 0, null, 'ty14', L(1, '@own', 0), 42], [' ' + t.green('Index Scan') + ' using payments_no_idx on payments (... rows=1.00 loops=1)', { on: 2, now: [], wait: 0 }], ['   Buffers: shared ' + t.green('read=4'), { on: 2, now: ['2@buffers', '2@four'], wait: 150 }], [' ...', { on: 2, now: [], wait: 300 }], [' Execution Time: ' + t.green('0.270 ms'), { on: 2, now: ['4@milliseconds'], wait: 450 }]], { on: 0, now: [] });
    s += t.tx(80, 376, 'With a scan', { on: 3, now: [], wait: '@before' }, B) + t.cell(X, 342, 800, 52, '181,824 pages', { on: 3, now: ['3@hundred'], wait: '@nearly' }, 'bad') + t.tx(80, 442, 'With the tree', { on: 2, now: [], wait: '@counts' }, B) + t.cell(X, 408, 4, 52, '', { on: 2, now: [], wait: '@four' }, 'ok') + t.tx(X + 20, 442, '4 pages', { on: 2, now: [], wait: '@four' }, G);
    s += t.duo(80, 500, 360, '0.3 milliseconds', 'Before: 3 seconds', { on: 4, now: ['4@milliseconds'], wait: '@zero' }, GREEN, { on: 4, wait: '@place' }) + t.duo(460, 500, 360, '100,000,000 rows', 'No room in the root', { on: 5, now: ['5@hundred'], wait: '@hundred' }, NAVY, { on: 5, wait: '@room' }) + t.duo(840, 500, 360, 'One more level', '5 pages, calculated', { on: 6, now: ['6@level'], wait: '@level' }, GREEN, { on: 6, wait: '@calculate' });
    return k.typed({ s: s, dy: 6, go: {} }, 6);
  };

  S[15] = function () {
    var s = '', z = { on: 0, now: [] }, V = [['...', '4242000', '...'], ['4242307', '...', '4242672'], ['...', '4242999', '4243000']];
    s += t.tree({ r: z, m: z, l: { on: 0, now: ['3@leaf'] }, ms: ['...: page 11633', 'from 4242307: page 11634'], k: { on: 3, now: ['3@link'], wait: '@link' }, t: { on: 5, now: ['5@rows'], wait: '@rows' } });
    V.forEach(function (v, i) { v.forEach(function (n, j) { s += t.sg(T.l[i][0], T.l[i][1], 256, j, n, n === '...' ? 0 : 100, n === '4243000' ? { on: 0, off: '4@high', now: [] } : z); }); });
    s += t.sg(T.l[2][0], T.l[2][1], 256, 2, '4243000', 'too high', { on: 4, now: ['4@high'], wait: '@high' }, 'q') + t.sg(T.r[0], T.r[1], 300, 0, 'from 4157761: page 11405', 0, { on: 2, now: [], wait: '@once' }, 'ok') + t.sg(T.m[1][0], T.m[1][1], 300, 0, '...: page 11633', 0, { on: 2, now: [], wait: L(2, '@once', 300) }, 'ok');
    s += t.duo(80, 98, 380, '1,000 payments in a row', '4242000 to 4242999', { on: 1, now: ['1@thousand'], wait: '@thousand' }, NAVY, { on: 1, wait: '@numbers' });
    s += t.cell(820, 98, 380, 46, 'not 1,000 times down', { on: 2, now: ['2@thousand'], wait: '@no' }, 'off') + t.cell(820, 154, 380, 46, 'one time down', { on: 2, now: ['2@once'], wait: '@once' }, 'ok') + t.way(T.r, T.m[1], { on: 2, wait: '@once' }) + t.way(T.m[1], T.l[0], { on: 2, wait: L(2, '@once', 450) }) + t.sg(T.l[0][0], T.l[0][1], 256, 1, '4242000', 100, { on: 2, now: ['2@first'], wait: '@first' }, 'ok');
    s += t.line('M356,526 H924 m-10,-9 l10,9 l-10,9', { on: 3, wait: '@walks' }, OK, 5.5) + t.sg(T.l[2][0], T.l[2][1], 256, 1, '4242999', 100, { on: 4, now: ['4@stops'], wait: '@stops' }, 'ok');
    s += t.duo(660, 566, 540, '5 pages of the tree', '2 pages of signs and 3 leaves', { on: 4, now: ['4@five'], wait: '@two' }, GREEN, { on: 4, wait: '@two' }, null, 78);
    s += t.tiles(t.TX(0), T.t[1] + 14, 8, 46, 36, 50, { on: 5, wait: '@thousand' }, 'blue') + t.tx(104, T.t[1] + 62, '1,000 pages', { on: 5, now: [], wait: '@thousand' }, { s: 'font-size:20px;font-weight:650' });
    return { s: s, dy: 0 };
  };

  S[16] = function () {
    var s = '', X = 200, Y = 218, c = function (i) { return X + 17 + i * 179; }, N = ['10', '20', '40', '50', '60', '70', '80', '90', '100'], LY = 462, lx = function (i) { return 80 + i * 113; };
    s += t.cell(80, 104, 440, 54, 'How does the tree stay sorted?', { on: 1, now: ['1@sorted'], wait: '@how' }, 'blue') + t.cell(c(2), 104, 168, 84, '', { on: 1, off: 3, now: [], wait: '@come' }, 'blue') + t.tx(c(2) + 84, 155, 'new', { on: 1, off: 3, now: [], wait: '@come' }, Object.assign({ a: 'middle' }, B));
    s += t.page(X, Y, 740, 152, 'a leaf: four places', { on: 2, now: ['2@page', '5@page'], wait: '@page' }, 'blue') + [0, 1, 2, 3].map(function (i) { return t.key(c(i), Y + 50, 168, 84, '', { on: 2, now: [], wait: '@places' }, 'off'); }).join('') + t.key(c(0), Y + 50, 168, 84, '10', { on: 2, now: [], wait: '@ten' }) + t.key(c(1), Y + 50, 168, 84, '20', { on: 2, now: ['3@twenty'], wait: '@twenty' }) + t.key(c(2), Y + 50, 168, 84, '40', { on: 2, now: ['3@forty'], wait: '@forty' }, '', 'k16a');
    s += t.key(c(2), 104, 168, 84, '30', { on: 3, now: ['3@thirty', '4@thirty'], wait: 0 }, 'blue', 'k16b') + t.cell(800, 104, 400, 54, 'after 20, before 40', { on: 3, now: ['3@place'], wait: '@after' }, '') + t.tx(80, Y + 102, 'The tree', { on: 2, now: [], wait: '@small' }, B) + t.cell(970, Y + 62, 230, 60, 'one page', { on: 5, now: ['5@one#2'], wait: '@one#2' }, 'ok');
    s += t.tx(80, 438, 'One long list', { on: 5, now: [], wait: '@long' }, B) + N.map(function (n, i) { return t.key(lx(i), LY, 100, 62, n, { on: 5, now: [], wait: L(5, '@long', i * 40) }, ''); }).join('') + N.slice(2).map(function (n, i) { return t.key(lx(i + 3), LY, 100, 62, n, { on: 5, now: [], wait: L(5, '@move', i * 90) }, 'bad'); }).join('') + t.key(lx(2), LY, 100, 62, '30', { on: 5, now: [], wait: '@later' }, 'blue');
    s += t.line('M' + lx(3) + ',548 H1194 m-9,-8 l9,8 l-9,8', { on: 5, wait: '@move' }, '#B4553F', 3.4) + t.tx(lx(3), 584, 'all later numbers move', { on: 5, now: [], wait: '@move' }, R);
    var go = { 4: function (mv) { t.go('k16a', mv, [[0, [0, 0], 1], [L(4, '@forty', 0), [0, 0], 1], [L(4, '@forty', 600), [179, 0], 1]]); t.go('k16b', mv, [[0, [0, 0], 1], [L(4, '@thirty', 0), [0, 0], 1], [L(4, '@thirty', 600), [0, Y + 50 - 104], 1]]); } };
    [0, 1, 2, 3, 5].forEach(function (j) { go[j] = function () { k.fly('k16a', false, [[0, j < 4 ? [0, 0] : [179, 0], 1]]); k.fly('k16b', false, [[0, j < 4 ? [0, 0] : [0, Y + 50 - 104], 1]]); }; });
    return { s: s, dy: 10, go: go };
  };

  S[17] = function () {
    var s = '', Y = 340, A = 80, Z = 660, c = function (x, i) { return x + 16 + i * 128; }, K = function (x, i, n, o, kind, id) { return t.key(c(x, i), Y + 46, 120, 62, n, o, kind, id); }, d = Z - A;
    s += [0, 1, 2, 3].map(function (i) { return K(A, i, '', { on: 3, now: [], wait: '@room' }, 'off'); }).join('');
    s = t.page(A, Y, 540, 126, 'the old page', { on: 0, now: ['1@page'] }, '') + t.page(Z, Y, 540, 126, 'the new page', { on: 2, now: ['2@page', '4@page'], wait: '@new' }, 'blue') + [0, 1, 2, 3].map(function (i) { return K(Z, i, '', { on: 2, now: [], wait: '@new' }, 'off'); }).join('') + [2, 3].map(function (i) { return K(A, i, '', { on: 3, now: [], wait: '@go' }, 'off'); }).join('');
    s += K(A, 0, '10', { on: 0, now: ['3@ten'] }) + K(A, 1, '20', { on: 0, now: ['3@ten'] }) ;
    var K25 = t.key(c(A, 1) + 64, 236, 120, 62, '25', { on: 1, now: ['1@twenty', '3@twenty'], wait: '@twenty' }, 'blue', 'k17a');
    s += K25 + K(A, 2, '30', { on: 0, now: ['3@thirty'] }, '', 'k17b') + K(A, 3, '40', { on: 0, now: ['3@forty'] }, '', 'k17c');
    s += t.cell(424, 236, 196, 62, 'the page is full', { on: 1, off: 3, now: ['1@full'], wait: '@full' }, 'bad') + t.line('M' + (c(A, 2) - 4) + ',' + (Y - 12) + ' V' + (Y + 138), { on: 2, off: 3, wait: '@cuts' }, '#B4553F', 4, '9 8');
    s += t.arrow('M623,' + (Y + 63) + ' H652', 655, Y + 63, 'r', { on: 3, wait: '@both' });
    s += t.cell(80, 510, 540, 58, 'How does a search find the new page?', { on: 4, now: ['4@find'], wait: '@how' }, 'blue') + t.cell(660, 510, 540, 58, 'It needs a sign in a page above', { on: 4, now: ['4@sign'], wait: '@sign' }, '');
    s += t.line('M560,186 C560,260 350,250 350,' + (Y - 5), { on: 5, wait: '@makes' }) + t.page(470, 104, 340, 80, 'a page above', { on: 5, now: ['5@makes'], wait: '@makes' }, 'blue') + t.sg(470, 104, 340, 0, 'from 25: the new page', 0, { on: 5, now: ['5@sign'], wait: '@sign' }, 'ok') + t.line('M720,188 C720,262 930,250 930,' + (Y - 5), { on: 5, wait: '@from' }, OK, 5);
    s += t.cell(80, 584, 1120, 54, 'A page split', { on: 6, now: ['6@split'], wait: '@called' }, 'ok');
    var g = function (id, mv, w, z) { t.go(id, mv, [[0, [0, 0], 1], [L(3, w, 0), [0, 0], 1], [L(3, w, 700), z, 1]]); }, E = { k17a: [c(Z, 0) - c(A, 1) - 64, Y + 46 - 236], k17b: [c(Z, 1) - c(A, 2), 0], k17c: [c(Z, 2) - c(A, 3), 0] };
    // 30 and 40 go together in a bow below the pages, so that no number runs through another one
    var bow = function (id, mv, w, z) { t.go(id, mv, [[0, [0, 0], 1], [L(3, w, 0), [0, 0], 1], [L(3, w, 260), [z[0] * 0.22, 92], 1], [L(3, w, 640), [z[0] * 0.78, 92], 1], [L(3, w, 900), z, 1]]); };
    var go = { 3: function (mv) { g('k17a', mv, '@twenty#2', E.k17a); bow('k17b', mv, '@thirty', E.k17b); bow('k17c', mv, '@thirty', E.k17c); } };
    [0, 1, 2, 4, 5, 6].forEach(function (j) { go[j] = function () { Object.keys(E).forEach(function (id) { k.fly(id, false, [[0, j < 3 ? [0, 0] : E[id], 1]]); }); }; });
    return { s: s, dy: -2, go: go };
  };

  S[18] = function () {
    var s = '', LX = function (i) { return 80 + i * 190; }, LY = 388, PY = 236, PW = 368, C0 = 456, CL = 176, CR = 736, ky = function (x, i) { return x + 9 + i * 88; };
    var leaf = function (i, V, o, kind) { return t.page(LX(i), LY, 170, 80, '', o, kind || '') + V.map(function (v, j) { return !v ? '' : t.sgk(LX(i) + 5 + j * 40.5, LY + 38, v, o); }).join(''); };
    t.sgk = function (x, y, v, o) { return t.key(x, y, 39, 34, v, Object.assign({}, o, { now: [] }), v === '120' ? 'blue' : ''); };
    var sig = function (x, V, o, kind, name) { return t.page(x, PY, PW, 80, name || 'signs', o, kind || '') + [0, 1, 2, 3].map(function (i) { return t.key(ky(x, i), PY + 38, 84, 34, V[i] || '', Object.assign({}, o, { now: [] }), V[i] ? '' : 'off'); }).join(''); };
    var ln = function (x, A, o) { return t.line(A.map(function (i) { var a = x + PW / 2, b = LX(i) + 85; return 'M' + a + ',' + (PY + 82) + ' C' + a + ',' + (PY + 118) + ' ' + b + ',' + (LY - 36) + ' ' + b + ',' + (LY - 3); }).join(' '), o); };
    var D = [['10', '20'], ['25', '30'], ['', '50'], ['60', '70']], cut = '4@cut';
    s += D.map(function (v, i) { var o = i < 2 ? { on: 0, now: [] } : { on: 1, now: [], wait: L(1, '@split', (i - 2) * 300) }; return leaf(i, v, o) + ln(C0, [i], Object.assign({}, o, { off: cut })); }).join('') + t.key(LX(2) + 5, LY + 38, 39, 34, '40', { on: 0, now: [] }, '', 'k18c') + leaf(4, ['80', '90', '100', '110'], { on: 1, off: '2@splits', now: [], wait: L(1, '@split', 600) }) + ln(C0, [4], { on: 1, off: cut, wait: L(1, '@split', 600) });
    s += t.page(C0, PY, PW, 80, 'signs', { on: 0, off: cut, now: ['1@page', '3@places'] }) + ['25', '40', '60', '80'].map(function (v, i) { return t.key(ky(C0, i), PY + 38, 84, 34, v, { on: i ? 1 : 0, off: cut, now: i === 2 ? ['3@sixty'] : [], wait: i ? L(1, '@split', (i - 1) * 300) : 0 }, ''); }).join('') + t.cell(850, PY + 12, 150, 46, 'full', { on: 1, off: '2@fifth', now: ['1@full'], wait: '@full' }, 'bad');
    s += t.key(1085, 322, 60, 40, '120', { on: 2, off: '2@splits', now: ['2@twenty'], wait: 0 }, 'blue') + leaf(4, ['80', '90'], { on: 2, now: [], wait: '@splits' }) + leaf(5, ['100', '110', '120'], { on: 2, now: ['2@leaf'], wait: '@splits' });
    s += t.key(850, PY + 38, 84, 34, '100', { on: 2, off: cut, now: ['2@fifth', '3@hundred'], wait: '@fifth' }, 'bad') + t.tx(968, PY + 62, 'no place', { on: 2, off: cut, now: [], wait: '@must' }, R);
    s += sig(CL, ['25', '40'], { on: 4, now: ['4@two'], wait: '@cut' }) + sig(CR, ['80', '100'], { on: 4, now: ['4@two'], wait: '@cut' }) + ln(CL, [0, 1, 2], { on: 4, wait: '@cut' }) + ln(CR, [3, 4, 5], { on: 4, wait: '@cut' });
    s += t.line('M600,182 C600,214 360,204 360,232 M680,182 C680,214 920,204 920,232', { on: 5, wait: '@goes' }, '#3F8F5F', 4) + t.page(C0, 100, PW, 80, 'the new root', { on: 5, now: ['5@root'], wait: '@goes' }, 'ok') + [0, 1, 2, 3].map(function (i) { return t.key(ky(C0, i), 138, 84, 34, '', { on: 5, now: [], wait: '@goes' }, 'off'); }).join('') + t.key(ky(C0, 2), PY + 38, 84, 34, '60', { on: 4, now: ['4@sixty'], wait: '@cut' }, 'ok', 'k18');
    s += t.cell(80, 502, 540, 50, 'New leaves: the tree gets wider', { on: 6, now: ['6@wider'], wait: '@leaves' }, '') + t.cell(660, 502, 540, 50, 'A new level: only at the top', { on: 6, now: ['6@top'], wait: '@level' }, 'blue') + t.cell(80, 570, 1120, 54, 'All leaves are equally far: the same number of looks', { on: 7, now: ['7@equally'], wait: '@leaves' }, 'ok');
    // the number 40 stands in the second leaf first, as at the end of step 17
    var c0 = [LX(1) + 81 - LX(2), 0], c40 = function (j, mv) { if (j === 1) t.go('k18c', mv, [[0, c0, 1], [L(1, '@split', 0), c0, 1], [L(1, '@split', 600), [0, 0], 1]]); else k.fly('k18c', false, [[0, j ? [0, 0] : c0, 1]]); };
    var up = [-176, -136], mid = [0, -56], go = { 4: function (mv) { t.go('k18', mv, [[0, [0, 0], 1], [L(4, '@goes', 0), [0, 0], 1], [L(4, '@goes', 500), mid, 1]]); }, 5: function (mv) { t.go('k18', mv, [[0, mid, 1], [L(5, '@goes', 0), mid, 1], [L(5, '@goes', 600), up, 1]]); } };
    [0, 1, 2, 3, 6, 7].forEach(function (j) { go[j] = function () { k.fly('k18', false, [[0, j < 4 ? [0, 0] : up, 1]]); }; });
    [0, 1, 2, 3, 4, 5, 6, 7].forEach(function (j) { var old = go[j]; go[j] = function (mv) { old(mv); c40(j, mv); }; });
    return { s: s, dy: 6, go: go };
  };
})();
