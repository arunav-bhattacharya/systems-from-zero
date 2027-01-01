/* Steps 2 to 10: the table, the line at the bakery, one person goes home, LIMIT and OFFSET, a row leaves, a row comes two times, remember the row, the SQL, the same second. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var CUT = function (x, y, w, on, wait) { return t.line('M' + x + ',' + y + ' h' + w, { on: on, wait: wait || 0 }, '#5F7FB8', 3, '9 7'); };

  S[2] = function () {
    var s = '', X = 300;
    s += W.who('Emma', 176, 270, 1.6, { on: 0, now: ['1@emma'] });
    s += t.ter(X, 104, 900, 4, 'The table of the payments', [[' id |   text   | amount |        paid_at', { on: 1, now: [], wait: '@table' }], [' 41 | Pharmacy |     12 | 2026-03-13 08:00:00', { on: 1, now: [], wait: L(1, '@table', 150) }], [' ' + t.green('40 | Doctor  ') + ' |     40 | 2026-03-13 08:00:00', { on: 1, now: ['2@forty', '2@doctor'], wait: L(1, '@table', 300) }], [' 39 | Shop 4   |     38 | 2026-03-12 18:00:00', { on: 1, now: [], wait: L(1, '@table', 450) }]], { on: 1, wait: '@looks' });
    s += t.duo(X, 326, 440, 'Emma, now', 'The doctor is on page 1, row 20', { on: 3, now: ['3@opens'], wait: '@opens' }, GREEN, { on: 3, wait: '@doctor' }, G) + t.duo(X + 460, 326, 440, 'Miriam, before', 'The doctor was on no page', { on: 4, now: ['4@miriam'], wait: '@fault' }, RED, { on: 4, wait: '@sometimes' }, R);
    s += t.cell(X, 458, 900, 60, 'What was different for Miriam?', { on: 4, now: ['4@different'], wait: '@different' }, 'blue');
    return { s: s, dy: 22 };
  };

  // the line: 24 heads, one each 46 points. Number n stands at X(n)
  var HX = function (n) { return 104 + (n - 1) * 47; }, head = function (x, y, c, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="11" fill="' + c + '"/><path d="M' + (x - 17) + ',' + (y + 36) + ' v-6 a17,15 0 0 1 34,0 v6 z" fill="' + c + '"/>', Object.assign({ cls: 'keep' }, o)); };
  S[3] = function () {
    var s = '', i, Y = 330;
    for (i = 1; i <= 24; i++) s += head(HX(i), Y, '#8FA9D6', { on: 1, wait: L(1, '@line', 0) + i * 25 }) + ((i === 1 || i % 5 === 0 || i === 21) ? t.tx(HX(i), Y + 66, '' + i, { on: 1, now: i === 21 ? ['3@one'] : [], wait: L(1, '@line', 0) + i * 25 }, { a: 'middle', c: 'k' }) : '');
    s += W.who('cu9', 160, 206, 1.1, { on: 1, now: ['1@helper', '2@helper', '3@helper'], wait: '@helper' }, { who: 'cu9' }, 'The helper') + t.cell(960, 130, 240, 64, 'The kitchen', { on: 2, now: ['2@kitchen'], wait: '@kitchen' }, '');
    s += t.cell(300, 130, 300, 64, '“What do you want?”', { on: 1, now: ['1@asks'], wait: '@asks' }, 'ok') + t.arrow('M612,162 H946', 946, 162, 'r', { on: 2, wait: '@brings' });
    s += t.line('M' + (HX(1) - 20) + ',416 v16 H' + (HX(20) + 20) + ' v-16', { on: 1, wait: '@twenty' }) + t.tx((HX(1) + HX(20)) / 2, 464, 'the first 20', { on: 1, now: ['1@first'], wait: '@twenty' }, Object.assign({ a: 'middle' }, B)) + CUT(HX(20) + 23.5, 290, 0, 3).replace('h0', 'v130') + t.arrow('M' + HX(21) + ',470 V416', HX(21), 416, 'u', { on: 3, wait: '@asks' }, '#5C8A67') + t.tx(HX(21), 500, 'the next', { on: 3, now: [], wait: '@asks' }, Object.assign({ a: 'middle' }, G));
    s += t.duo(80, 530, 1120, 'Count 20 heads, and ask number 21', 'This works as long as the line stands still', { on: 3, now: ['3@counts'], wait: '@counts' }, NAVY, { on: 4, wait: '@works' });
    return { s: s, dy: -4 };
  };
  S[4] = function () {
    var s = '', i, Y = 176, BL = '#8FA9D6', CL = '#B4553F', GR = '#3F8F5F';
    s += t.tx(80, 130, 'The line before', { on: 1, now: [], wait: 0 }, B);
    for (i = 1; i <= 24; i++) s += i === 5 ? head(HX(5), Y, BL, { on: 1, off: '1@home', wait: 0 }) + part(k.xmark(HX(5), Y + 14), { on: 1, cls: 'keep', wait: '@home' }) : i === 21 ? head(HX(21), Y, BL, { on: 1, off: '2@old', wait: 0 }) + head(HX(21), Y, CL, { on: 2, off: '4@next', wait: '@old' }) + head(HX(21), Y, GR, { on: 4, wait: '@next' }) : head(HX(i), Y, BL, { on: 1, wait: 0 });
    s += t.hat(HX(20), Y - 6, .8, { on: 1, wait: 0 }) + [5, 20, 21].map(function (n) { return t.tx(HX(n), Y + 64, '' + n, { on: 1, now: [], wait: 0 }, { a: 'middle', c: 'k' }); }).join('');
    s += t.tx(80, 300, 'The line after', { on: 1, now: [], wait: '@move' }, B);
    for (i = 1; i <= 23; i++) s += i === 20 ? head(HX(20), Y + 170, BL, { on: 1, off: '2@old', wait: L(1, '@move', 400) }) + head(HX(20), Y + 170, CL, { on: 2, off: '4@next', wait: '@old' }) + head(HX(20), Y + 170, GR, { on: 4, wait: '@next' }) : head(HX(i), Y + 170, BL, { on: 1, wait: L(1, '@move', 0) + i * 20 });
    s += t.hat(HX(19), Y + 164, .8, { on: 1, wait: L(1, '@move', 380) }) + [19, 20, 21].map(function (n) { return t.tx(HX(n), Y + 234, '' + n, { on: n === 20 ? 2 : 3, now: n === 20 ? ['2@old'] : [], wait: n === 20 ? '@old' : '@counts' }, { a: 'middle', c: 'k' }); }).join('');
    s += t.line('M' + HX(21) + ',248 L' + (HX(20) + 2) + ',324', { on: 2, wait: '@now' }, '#5F7FB8', 3.4) + t.line('M' + (HX(20) + 23.5) + ',310 v84', { on: 3, off: '4@remember', wait: '@starts' }, '#5F7FB8', 3, '9 7');
    s += t.cell(560, 434, 400, 56, 'nobody asks this person', { on: 3, off: '4@remember', now: ['3@nobody'], wait: '@nobody' }, 'bad') + t.line('M' + HX(20) + ',420 L940,434', { on: 3, off: '4@remember', wait: '@nobody' }, '#B4553F', 3);
    s += t.cell(560, 434, 400, 56, 'the next one after the green hat', { on: 4, now: ['4@ask'], wait: '@next' }, 'ok') + t.arrow('M' + HX(20) + ',462 V420', HX(20), 420, 'u', { on: 4, wait: '@next' }, '#5C8A67') + t.line('M964,462 H' + HX(20), { on: 4, wait: '@next' }, '#5C8A67', 3.4);
    s += W.who('cu16', 168, 540, 1.05, { on: 4, now: ['4@green'], wait: '@remember' }, { who: 'cu16' }, 'Green hat') + t.hat(168, 459, 1.7, { on: 4, wait: '@remember' }) + t.duo(290, 526, 910, 'Remember the last person, and ask the next one', 'Nobody counts any more', { on: 4, now: ['4@remember'], wait: '@remember' }, GREEN, { on: 4, wait: '@next' });
    return { s: s, dy: 0 };
  };

  S[5] = function () {
    var s = '', X = 300, z = 14.4, y = 150;
    s += t.tx(X, y - 18, 'newest', { on: 1, now: ['1@newest'], wait: '@newest' }, { c: 'k' }) + t.tx(X + 60 * z, y - 18, 'oldest', { on: 1, now: [], wait: '@newest' }, { a: 'end', c: 'k' }) + t.tx(80, y + 40, '60 payments', { on: 1, now: ['1@sixty'], wait: '@sixty' }, B) + part((function () { var q = '', i; for (i = 0; i < 60; i++) q += '<rect x="' + (X + i * z + 1.5) + '" y="' + y + '" width="' + (z - 3) + '" height="60" rx="3" fill="#DCE7FA" stroke="#8FA9D6" stroke-width="1.3"/>'; return q; })(), { on: 1, cls: 'keep', wait: '@sixty' });
    s += [['Page 1', 'OFFSET 0', '@one'], ['Page 2', 'OFFSET 20', '@two'], ['Page 3', 'OFFSET 40', '@three']].map(function (q, i) { var x = X + i * 20 * z; return t.line('M' + (x + 3) + ',' + (y + 72) + ' v14 H' + (x + 20 * z - 3) + ' v-14', { on: 4, wait: q[2] }) + t.cell(x + 12, y + 100, 20 * z - 24, 54, q[0], { on: 4, now: ['4' + q[2]], wait: q[2] }, 'blue') + t.cell(x + 12, y + 164, 20 * z - 24, 54, q[1], { on: 4, now: [], wait: q[2] }, ''); }).join('');
    s += t.duo(80, 410, 540, 'LIMIT 20', 'How many rows you want', { on: 2, now: ['2@limit'], wait: '@limit' }, NAVY, { on: 2, wait: '@many' }) + t.duo(660, 410, 540, 'OFFSET 20', 'How many rows the database skips first', { on: 3, now: ['3@offset'], wait: '@offset' }, NAVY, { on: 3, wait: '@skips' });
    s += t.cell(80, 534, 1120, 56, 'The app needs only the number of the page', { on: 5, now: ['5@number'], wait: '@number' }, '');
    return { s: s, dy: 6 };
  };

  // steps 6 and 7: two lists side by side, with fixed places and a cut between row 20 and row 21
  var PL = [1, 6, 19, 20, 21, 22], RY = [146, 212, 278, 330, 402, 454], list = function (x, name, rows, on, wait, each) {
    return t.tx(x, 128, name, { on: on, now: [], wait: wait }, B) + PL.map(function (n, i) { return t.pl(x + 40, RY[i], n, { on: on, wait: wait }); }).join('') + CUT(x - 6, 388, 440, on, wait) + [RY[0] + 57, RY[1] + 57].map(function (y) { return part([-16, 0, 16].map(function (d) { return '<circle cx="' + (x + 230 + d) + '" cy="' + (y - 2) + '" r="3.2" fill="#7C89A3"/>'; }).join(''), { on: on, cls: 'keep', wait: wait }); }).join('') + rows.map(function (r, i) { return r ? t.row(x + 40, RY[i], 380, r[0], r[1], Object.assign({ on: on, now: [], wait: each ? L(on, each, 0) + i * 110 : wait }, r[3]), r[2]) : ''; }).join(''); };
  S[6] = function () {
    var s = '';
    s += list(110, 'Miriam reads page 1', [[60, 'Shop 7'], null, [42, 'Shop 7'], [41, 'Pharmacy'], [40, 'Doctor', 'ok', { now: ['1@doctor'] }], [39, 'Shop 4']], 1, 0) + t.row(150, RY[1], 380, 55, 'Hotel', { on: 1, off: '2@leaves', now: ['2@hotel'], wait: 0 }, 'blue') + t.row(150, RY[1], 380, 55, 'Hotel, gone', { on: 2, now: [], wait: '@leaves' }, 'off');
    s += list(700, 'The list after that', [[60, 'Shop 7'], [54, 'Shop 1'], [41, 'Pharmacy'], null, [39, 'Shop 4'], [38, 'Shop 3']], 3, '@move', '@move') + t.row(740, RY[3], 380, 40, 'Doctor', { on: 3, off: '4@doctor', now: ['3@twenty'], wait: '@doctor' }, 'blue') + t.row(740, RY[3], 380, 40, 'Doctor, skipped', { on: 4, now: ['4@doctor'], wait: '@doctor' }, 'bad');
    s += t.line('M536,' + (RY[4] + 22) + ' C620,' + (RY[4] + 22) + ' 610,' + (RY[3] + 22) + ' 690,' + (RY[3] + 22), { on: 3, wait: '@doctor' }, '#B4553F', 3.4);
    s += t.tx(1126, 128, 'OFFSET 20', { on: 4, now: ['4@skips'], wait: '@skips' }, Object.assign({ a: 'end' }, B));
    s += t.duo(80, 526, 540, 'Page 1 on the phone', 'Without the doctor', { on: 5, now: ['5@page'], wait: '@page' }, NAVY, { on: 5, wait: '@without' }) + t.duo(660, 526, 540, 'Page 2 starts at Shop 4', 'Miriam never sees the doctor', { on: 5, now: ['5@never'], wait: '@without' }, RED, { on: 5, wait: '@never' }, R);
    return { s: s, dy: 0 };
  };
  S[7] = function () {
    var s = '';
    s += list(110, 'Miriam reads page 1', [[60, 'Shop 7'], [55, 'Hotel'], [42, 'Shop 7'], [41, 'Pharmacy', 'blue', { now: ['2@pharmacy'] }], [40, 'Doctor'], [39, 'Shop 4']], 1, 0);
    s += list(700, 'The list after that', [null, [56, 'Shop 3'], [43, 'Shop 8'], [42, 'Shop 7'], null, [40, 'Doctor']], 2, '@move', '@move') + t.row(740, RY[0], 380, 61, 'Shop 3, new', { on: 1, now: ['1@new', '1@top'], wait: '@new' }, 'ok') + t.row(740, RY[4], 380, 41, 'Pharmacy', { on: 2, off: '3@again', now: [], wait: '@pharmacy' }, 'blue') + t.row(740, RY[4], 380, 41, 'Pharmacy, again', { on: 3, now: ['3@again'], wait: '@again' }, 'bad');
    s += t.line('M536,' + (RY[3] + 22) + ' C620,' + (RY[3] + 22) + ' 610,' + (RY[4] + 22) + ' 690,' + (RY[4] + 22), { on: 2, wait: '@pharmacy' }, '#B4553F', 3.4);
    s += t.duo(80, 526, 540, 'On a phone', 'Ugly, one row two times', { on: 4, now: ['4@phone'], wait: '@phone' }, NAVY, { on: 4, wait: '@ugly' }) + t.duo(660, 526, 540, 'In a program that adds up money', '12 euros are counted two times', { on: 4, now: ['4@program'], wait: '@program' }, RED, { on: 4, wait: '@error' }, R);
    return { s: s, dy: 0 };
  };

  S[8] = function () {
    var s = '';
    s += t.cell(80, 116, 540, 74, 'A position: row 20', { on: 1, now: ['1@position'], wait: '@position' }, 'bad') + t.tx(660, 162, 'It moves when a row leaves', { on: 1, now: [], wait: '@moves' }, R);
    s += t.cell(80, 214, 540, 74, 'A row: 13 March 8:00, number 41', { on: 2, now: ['2@row'], wait: '@row' }, 'ok') + t.tx(660, 260, 'Its values stay the same', { on: 2, now: [], wait: '@stay' }, G);
    s += t.tx(80, 344, 'The app', { on: 3, now: [], wait: '@app' }, B) + t.cell(80, 360, 430, 64, 'last row: Pharmacy, 41', { on: 3, now: ['3@last'], wait: '@last' }, 'ok') + t.arrow('M522,392 H676', 676, 392, 'r', { on: 4, wait: '@asks' }) + t.cell(690, 360, 510, 64, '“Give me 20 rows after this one”', { on: 4, now: ['4@twenty'], wait: '@give' }, 'blue');
    s += W.who('cu16', 168, 540, 1.05, { on: 5, now: ['5@person'], wait: '@person' }, { who: 'cu16' }, 'Green hat') + t.hat(168, 459, 1.7, { on: 5, wait: '@person' }) + t.duo(290, 478, 910, 'Cursor', 'The last row that somebody saw', { on: 5, now: ['5@cursor'], wait: '@called' }, NAVY, { on: 5, wait: '@cursor' });
    return { s: s, dy: 6 };
  };

  S[9] = function () {
    var s = '', X = 660;
    s += t.ter(80, 104, 1120, 8, 'Emma’s SQL console', [['lists=> SELECT id, text FROM payments', { on: 1, now: [], wait: '@sql' }], ['lists-> WHERE ' + t.green('(paid_at, id) &lt; (\'2026-03-13 08:00+00\', 41)'), { on: 1, now: ['1@time', '2@smaller'], wait: '@time' }], ['lists-> ORDER BY paid_at DESC, id DESC LIMIT 20;', { on: 2, now: ['2@new'], wait: '@new' }], [' id |  text', { on: 4, now: [], wait: 0 }], [' ' + t.green('40 | Doctor'), { on: 4, now: ['4@doctor'], wait: '@first' }], [' 39 | Shop 4', { on: 4, now: [], wait: L(4, '@first', 150) }], [' 38 | Shop 3', { on: 4, now: [], wait: L(4, '@first', 300) }], [' ...', { on: 4, now: [], wait: L(4, '@first', 450) }]], { on: 1, wait: 0 });
    s += t.cell(80, 424, 360, 60, 'Hotel, gone again', { on: 3, now: ['3@hotel'], wait: '@cancels' }, 'off') + t.cell(460, 424, 360, 60, 'the last row: 41', { on: 1, now: [], wait: '@last' }, 'blue') + t.cell(840, 424, 360, 60, 'next: the doctor', { on: 4, now: ['4@nothing'], wait: '@doctor' }, 'ok');
    s += t.duo(80, 522, 1120, 'A new payment at the top changes nothing', 'Nobody counts from the top', { on: 5, now: ['5@new'], wait: '@new' }, GREEN, { on: 5, wait: '@nobody' });
    return { s: s, dy: 0 };
  };

  S[10] = function () {
    var s = '', X = 300;
    s += t.row(X, 116, 400, 41, 'Pharmacy', { on: 1, now: ['2@pharmacy'], wait: 0 }, 'blue') + t.row(X, 170, 400, 40, 'Doctor', { on: 1, now: ['2@doctor'], wait: 150 }, 'blue') + t.row(X, 224, 400, 39, 'Shop 4', { on: 1, now: [], wait: 300 }, '');
    s += [['13 March, 8:00:00', 116], ['13 March, 8:00:00', 170], ['12 March, 18:00:00', 224]].map(function (q, i) { return t.cell(X + 420, q[1], 300, 44, q[0], { on: i < 2 ? 2 : 1, now: i < 2 ? ['2@same'] : [], wait: i < 2 ? '@payments' : 300 }, i < 2 ? 'bad' : ''); }).join('') + t.tx(80, 146, 'last row', { on: 1, now: [], wait: 0 }, B) + t.tx(X + 740, 174, 'the same', { on: 2, now: [], wait: '@same' }, R);
    s += t.tx(80, 326, 'Only the time', { on: 3, now: ['3@alone'], wait: '@time' }, B) + t.cell(300, 296, 420, 48, 'older than 8:00:00', { on: 3, now: [], wait: '@older' }, '') + t.cell(740, 296, 460, 48, 'page 2 starts at 39: the doctor is lost', { on: 3, now: ['3@lost'], wait: '@doctor' }, 'bad');
    s += t.tx(80, 396, 'Time and number', { on: 4, now: ['4@both'], wait: '@both' }, B) + t.cell(300, 366, 420, 48, 'same time, and 40 is less than 41', { on: 4, now: ['4@equal'], wait: '@equal' }, '') + t.cell(740, 366, 460, 48, 'page 2 starts at 40: the doctor', { on: 4, now: ['4@number'], wait: '@number' }, 'ok');
    s += t.duo(80, 466, 1120, 'The number is different for each row', 'So each row has one clear place', { on: 5, now: ['5@number'], wait: '@number' }, GREEN, { on: 5, wait: '@place' });
    return { s: s, dy: 12 };
  };
})();
