/* Steps 8 to 13: the lock comes too late, the database calculates, why it takes the seven, not below zero, lock the row first, who waits. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, GR = { s: 'font-size:20.5px;fill:#4A5670' };
  var C1 = t.C1, C2 = t.C2, left = t.left;
  // a command as a dark strip on the page
  var strip = t.strip = function (x, y, w, q, o, now) { return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="60" rx="14"/><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="48" rx="10" fill="#15171A"/><text class="mono" xml:space="preserve" x="' + (x + 16) + '" y="' + (y + 31) + '" style="font-size:20px;fill:#E9EBEE">' + t.sql(q) + '</text>', KP(Object.assign({}, o, { now: now || [] }))); };
  // the four marks of one console on its line of time; first = the lock stands before all others
  t.four = function (y, o, first, at, now) { var M = first ? [['lock', 'c2'], ['look: 7', ''], ['calculate: 5', ''], ['write: 5', '']] : [['look: 10', ''], ['calculate: 8', ''], ['lock', 'c2'], ['write: 8', '']], x = 306, w = 200, g = 31;
    return p(text(80, y + 33, 'second console:', SZ(23)) + '<path class="own" d="M' + (x - 14) + ',' + (y + 25) + ' H1200" stroke="#9AA7BF" stroke-width="3" stroke-linecap="round"/>', o) + M.map(function (m, i) { var q = at[i], lk = m[0] === 'lock'; return t.cell(x + i * (w + g), y, w, 50, lk ? '     lock' : m[0], Object.assign(q, { now: now && now[i] || [] }), m[1], SZ(23, m[1])) + (lk ? p(t.lockG(x + i * (w + g) + 62, y + 20, .62, 0).replace(/#8A94A6/g, t.DISC[2]), t.now0(q)) : ''); }).join(''); };

  S[8] = function () {
    var s = '', CM = '6@commit', E8 = '@eight';
    s += t.stage(O(0, 0), ['2@row']) + t.nr(8, O(0, 0, '4@ten')) + t.nr(10, O(4, '@ten', CM, ['4@ten'])) + t.nr(7, O(6, '@commit', '6@eight')) + t.nr(8, O(6, E8)) + left(O(0, 0, '2@locks')) + t.lock(1, O(2, '@locks', '2@end', ['2@locks'])) + left(O(4, 0, '5@seven')) + left(O(6, E8));
    // a lock, and a transaction
    s += t.sheet(80, 236, 550, 380, O(0, 0, 4)) + t.tx(104, 278, 'does a database have locks?', O(0, 0, 4), SZ(25)) + p(t.lockG(190, 400, 3, 0), O(1, '@lock', 4)) + t.cell(310, 330, 296, 60, 'one may change it', O(1, '@one', 4, ['1@one']), 'c1', SZ(24, 'c1')) + t.cell(310, 406, 296, 60, 'the others wait', O(1, '@others', 4, ['1@others']), 'warn', SZ(24, 'warn')) + p(t.glass(334, 436, 1, '#6B5417'), O(1, '@wait', 4));
    s += t.cell(104, 500, 502, 92, 'each UPDATE locks its row', O(2, '@each', 4, ['2@update']), 'blue', SZ(26));
    s += t.sheet(650, 236, 550, 380, O(2, '@transaction', 4, ['3@transaction'])) + t.tx(674, 278, 'a transaction', O(2, '@transaction', 4), SZ(25)) + t.brk(684, 326, 576, O(3, '@group', 4));
    s += [['BEGIN', '@transaction', 'blue'], ['UPDATE: locks its row', '@transaction', 'c1'], ['more commands', '@commands', '']].map(function (q, i) { return t.cell(712, 302 + i * 68, 464, 54, q[0], O(i < 2 ? 2 : 3, q[1], 4, i < 2 ? [] : ['3@belong']), q[2], SZ(24, q[2])); }).join('') + t.cell(712, 506, 220, 92, 'COMMIT', O(3, '@commit', 4, ['3@commit']), 'blue', SZ(25)) + t.two(948, 506, 228, 92, 'ends it', 'and saves it', O(3, '@ends', 4, ['3@saves']), 'ok', [24, 24]);
    // the two consoles
    var H = 27, CH = 62 + 27 * 8;
    k.dir = ''; s += t.con(1, 236, 8, C1, [[Q.begin, O(4, '@begin')], [Q.sel, O(4, '@look')], [t.val(10), O(4, '@ten#2', 0, ['4@ten#2']), 'g'], [t.up('7'), O(5, '@writes')], [['UPDATE 1'], O(5, '@seven'), 'g'], [Q.commit, O(6, 0, 0, ['6@commit'])], [['COMMIT'], O(6, '@commit'), 'g']], O(4, 0, 0, ['5@first', '6@first']), H) + t.ask(1, 236, O(4, 0, '4@begin'));
    s += t.con(2, 236, 8, C2, [[Q.begin, O(4, '@begin')], [Q.sel, O(4, '@look')], [t.val(10), O(4, '@ten#2', 0, ['4@ten#2']), 'g'], [t.up('8'), O(5, '@wants')], [['UPDATE 1'], O(6, '@goes'), 'g'], [Q.commit, O(6, '@writes')], [['COMMIT'], O(6, E8), 'g']], O(4, 0, 0, ['5@second', '6@goes']), H) + t.ask(2, 236, O(4, 0, '4@begin'));
    s += t.saw(1, 'saw 10', O(4, '@ten#2', '6@goes')) + t.saw(2, 'saw 10', O(4, '@ten#2')) + t.pen(7, 1, O(5, '@seven', CM)) + t.lock(1, O(5, '@seven', CM)) + t.pen(8, 2, O(6, '@goes', '6@eight')) + t.lock(2, O(6, '@commit', '6@eight')) + t.wait(2, 236, CH, O(5, '@waits', CM));
    s += t.four(542, O(4, '@ten#2'), 0, [O(4, '@ten#2'), O(5, '@eight'), O(6, '@commit'), O(6, '@goes')], [['7@ready'], ['7@ready'], ['7@late'], []]) + t.cell(80, 604, 1120, 36, 'the eight was ready before the lock', O(7, '@eight', 0, ['7@before']), 'warn', SZ(22, 'warn'));
    s += t.wrong(O(0, 0, '4@ten')) + t.wrong(O(6, '@eight'));
    return { s: s, dy: 0 };
  };

  S[9] = function () {
    var s = '', F = t.flights('s9'), T1 = L(2, '@first', -100), N = t.at(2, T1 + 41 * 42 + 200, '@away'), CM = '4@commit', H = 27, CH = 62 + 27 * 6;
    s += t.stage(O(0, 0)) + t.nr(8, O(0, 0, '2@ten')) + t.nr(10, O(2, '@ten', CM, ['2@ten'])) + t.nr(7, O(4, '@commit', '4@five')) + t.nr(5, O(4, '@five')) + left(O(0, 0, 2)) + left(O(4, '@five'));
    s += t.way(1, 80, 236, O(1, 0, 2, ['1@one'])) + t.ed(368, 236, 832, 'the server, shortened', [['UPDATE plants SET n = 7 WHERE id = 7', O(1, 0, '1@database')], ['UPDATE plants SET n = 7 WHERE id = 7', O(1, '@database', 2), 'del', 0], ['UPDATE plants SET n = n - 3 WHERE id = 7', O(1, '@database', 2, ['1@line']), 'add', 1]], O(1, 0, 2), 32, 2);
    s += t.cell(368, 380, 832, 56, 'the database takes its own number, and calculates', O(1, '@database', 2, ['1@database']), 'blue');
    k.dir = ''; s += t.con(1, 236, 6, C1, [[Q.begin, O(2, 0)], [t.up('n - 3'), O(2, T1), 0, { typ: 'ty9a', at: T1 }], [['UPDATE 1'], O(2, N), 'g'], [Q.commit, O(4, 0, 0, ['4@commit'])], [['COMMIT'], O(4, '@commit'), 'g']], O(2, 0, 0, ['2@first']), H);
    s += t.con(2, 236, 6, C2, [[Q.begin, O(3, 0)], [t.up('n - 2'), O(3, '@takes')], [['UPDATE 1'], O(4, '@goes'), 'g'], [Q.commit, O(4, '@now')], [['COMMIT'], O(4, '@five'), 'g']], O(2, 0, 0, ['3@second', '4@goes']), H) + t.ask(2, 236, O(2, 0, 3));
    s += t.pen(7, 1, O(2, N, CM, ['2@no'])) + t.lock(1, O(2, N, CM)) + t.pen(5, 2, O(4, '@goes', '4@five')) + t.lock(2, O(4, '@commit', '4@five')) + t.wait(2, 236, CH, O(3, '@waits', CM));
    s += t.cell(80, 476, 550, 44, 'no console remembers a ten', O(3, 0, 5), '', SZ(22)) + t.cell(650, 476, 550, 44, '10 - 3 - 2 = 5', O(4, '@five', 5, ['4@five']), '', SZ(24));
    s += t.tl(570, [[1, 'minus 3', O(2, N)], [2, 'minus 2: waits', O(3, '@waits')], [1, 'COMMIT: 7', O(4, '@commit')], [2, '7 - 2 = 5', O(4, '@five')]].map(function (q) { q[2].off = 5; return q; }), O(2, N, 5));
    // the page stays, the server changes
    var y = 476; s += t.sheet(80, y, 330, 160, O(5, 0, 0, ['5@page'])) + t.tx(104, y + 38, 'the page: as before', O(5, 0), SZ(23)) + t.cell(104, y + 54, 282, 42, 'sold: 3', O(5, 0), '', SZ(22)) + t.cell(104, y + 104, 282, 42, 'new number: 7', O(5, 0), '', SZ(22)) + t.arrow('M420,' + (y + 80) + ' H522', 530, y + 80, 'r', O(5, '@is'));
    s += t.sheet(540, y, 660, 160, O(5, '@server', 0, ['5@server'])) + p(k.known('source', 572, y + 30, 32) + text(598, y + 38, 'the server', SZ(23)), O(5, '@server')) + t.cell(564, y + 54, 300, 42, 'sold: 3', O(5, '@server', 0, ['5@three']), 'ok', SZ(22, 'ok')) + t.cell(564, y + 104, 300, 42, 'new number: 7', O(5, '@server', '5@not'), '', SZ(22)) + t.cell(564, y + 104, 300, 42, 'new number: 7', O(5, '@not'), 'off', SZ(22, 'off')) + p('<path class="own" d="M630,' + (y + 125) + ' H798" stroke="#7C89A3" stroke-width="3" stroke-linecap="round"/>', O(5, '@not')) + t.tx(884, y + 83, 'takes n - 3', O(5, '@three'), SZ(23, 'ok')) + t.tx(884, y + 133, 'does not use it', O(5, '@seven'), { s: 'font-size:22px;font-weight:600;fill:#7C89A3' });
    s += t.wrong(O(0, 0, '2@ten'));
    return k.typed(F.out({ s: s, dy: 0 }, 5), 5);
  };

  // a photo of the card: what a snapshot has
  t.photo = function (x, y, v, o, kind, z) { z = z || 1; var c = kind === 'off' ? '#B4C0D6' : '#3F7BD8'; return part(t.hl(x, y, 176 * z, 104 * z) + '<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect class="own" x="3" y="4" width="176" height="104" rx="6" fill="#1B2B4D" fill-opacity=".16"/><rect class="own" width="176" height="104" rx="6" fill="#fff" stroke="' + c + '" stroke-width="2.600"/><rect class="own" x="9" y="9" width="158" height="86" rx="4" fill="' + (kind === 'off' ? '#F1F3F7' : '#DFEFE2') + '"/>' + text(88, 36, 'rose', { a: 'middle', s: 'font-size:' + (z < .9 ? 27 : 21) + 'px;font-weight:600;fill:' + (kind === 'off' ? '#7C89A3' : '#1F4F33') }) + text(88, 84, String(v), { a: 'middle', s: 'font-size:' + (z < .9 ? 46 : 40) + 'px;font-weight:700;fill:' + (kind === 'off' ? '#7C89A3' : '#1F2A44') }) + '</g>', KP(t.now0(o))); };
  S[10] = function () {
    var s = '', CM = '4@wait', H = 27, CH = 62 + 27 * 6, RET = ['UPDATE plants SET n = n - 2', '  WHERE id = 7 RETURNING n;'];
    s += t.stage(O(0, 0)) + t.nr(10, O(0, 0, CM, ['2@ten'])) + t.nr(7, O(4, '@wait', '5@five', ['4@newest', '5@seven'])) + t.nr(5, O(5, '@five')) + left(O(5, '@five')) + t.pen(7, 1, O(0, 0, CM, ['3@seven'])) + t.lock(1, O(0, 0, CM)) + t.lock(2, O(4, '@wait', '5@five'));
    k.dir = ''; s += t.con(1, 236, 6, C1, [[Q.begin, O(0, 0)], [t.up('n - 3'), O(0, 0)], [['UPDATE 1'], O(0, 0), 'g'], [Q.commit, O(4, '@after')], [['COMMIT'], O(4, '@wait'), 'g']], O(0, 0, 0, ['2@first']), H);
    s += t.con(2, 236, 6, C2, [[Q.sel, O(2, '@looks')], [t.val(10), O(2, '@ten', 0, ['2@ten']), 'g'], [RET, O(3, '@its')], [['  5'], O(5, '@five', 0, ['5@five']), 'g'], [['UPDATE 1'], O(5, '@five'), 'g']], O(0, 0, 0, ['2@second']), H) + t.ask(2, 236, O(0, 0, '2@looks')) + t.wait(2, 236, CH, O(3, L(3, '@update', 300), CM));
    // the snapshot
    var y = 478; s += t.photo(80, y, '10', O(1, '@rows', '4@old', ['1@snapshot', '2@ten'])) + t.photo(80, y, '10', O(4, '@old'), 'off') + t.cam(300, y + 40, 1.2, O(1, '@snapshot'), 1) + t.tx(344, y + 36, 'a snapshot', O(1, '@snapshot'), SZ(24)) + t.tx(344, y + 68, 'saved rows, one moment', O(1, '@saved'), { s: 'font-size:21px;fill:#4A5670' });
    s += t.cell(274, y + 84, 356, 38, 'an UPDATE must not build on this', O(4, '@old', 0, ['4@old']), 'warn', SZ(21, 'warn'));
    s += t.cell(650, y, 550, 50, '? - 2 = ?', O(3, '@calculate', '4@newest', ['3@seven']), 'warn', SZ(26, 'warn')) + t.cell(650, y, 550, 50, 'the newest saved row: 7', O(4, '@newest', '5@two', ['4@newest']), 'blue', SZ(25)) + t.cell(650, y, 550, 50, '7 - 2 = 5', O(5, '@two', 0, ['5@five']), 'ok', SZ(28, 'ok'));
    s += t.cell(650, y + 66, 550, 44, 'level: how much it sees from others', O(6, 0, 0, ['6@level']), '', SZ(22)) + t.cell(650, y + 118, 262, 44, 'Read Committed', O(6, '@read', 0, ['6@read']), 'blue', SZ(23)) + t.cell(924, y + 118, 276, 44, 'the normal one', O(6, '@normal'), '', SZ(23));
    return { s: s, dy: 0 };
  };

  S[11] = function () {
    var s = '', CO = 'the program of the server, shortened', H = 27, CH = 62 + 27 * 6, CM = '8@gets#2';
    s += t.stage(O(0, 0), []) + t.nr(5, O(0, 0, CM, ['1@five'])) + t.nr(2, O(8, '@gets#2', 0, ['8@gets#2'])) + left(O(0, 0, '8@three')) + left(O(8, '@gets#2+260'));
    // a customer wants six
    s += t.face(1136, 330, .98, 'cu6', O(1, '@customer', 7)) + t.says2(812, 262, 246, 'six, please', O(1, '@six', 7));
    s += t.cell(650, 356, 550, 52, '5 - 6 = -1', O(1, '@six', '2@gets', []), 'bad', SZ(27, 'bad')) + t.cell(650, 356, 550, 52, 'change it only if n is 6 or more', O(2, '@condition', 7, ['2@condition']), 'blue', SZ(24));
    k.dir = ''; s += t.conAt(80, 236, 550, 1, 5, CO, [[['UPDATE plants SET n = n - 6'], O(2, 0)], [['  WHERE id = 7 AND n &gt;= 6;'], O(2, '@gets', 0, ['2@only'])], [['UPDATE 0'], O(3, '@zero', 0, ['3@zero', '4@zero']), 'out']], O(1, 0, 7), H) + t.ask(1, 236, O(1, 0, 2));
    s += t.cell(80, 452, 550, 52, 'no row was changed, and no error', O(3, '@no', 7, ['3@no#2']), 'warn', SZ(24, 'warn')) + t.cell(80, 452, .1, .1, '', O(9)).replace(/^[\s\S]*$/, '');
    s += t.cell(650, 424, 550, 52, 'the program looks at the number of rows', O(4, '@program', 7, ['4@look']), 'blue', SZ(24)) + t.cell(650, 492, 550, 46, 'or it sells plants that are not there', O(4, '@not', 5, ['4@sells']), 'bad', SZ(23, 'bad'));
    s += t.sheet(650, 492, 265, 144, O(5, 0, 7, ['5@customer'])) + p(t.phG(692, 566, 1.5, ''), O(5, 0, 7)) + t.tx(732, 534, '0 rows:', O(5, 0, 7), SZ(23)) + t.tx(732, 568, 'only 5', O(5, '@only', 7), SZ(23)) + t.tx(732, 598, 'are left', O(5, '@only', 7), SZ(23));
    s += t.sheet(935, 492, 265, 144, O(6, 0, 7, ['6@transaction'])) + t.tx(980, 522, '1 row:  BEGIN', O(6, 0, 7), SZ(21)) + t.brk(956, 514, 619, O(6, '@same', 7)) + t.tx(980, 626, 'COMMIT', O(6, '@same', 7), SZ(21)) + t.cell(980, 530, 206, 34, 'the UPDATE', O(6, '@one', 7), 'ok', SZ(21, 'ok')) + t.cell(980, 570, 206, 34, 'the sale, a row', O(6, '@saves', 7), 'ok', SZ(21, 'ok'));
    s += t.cell(80, 520, 550, 52, 'BEGIN ... COMMIT: both count, or none', O(6, '@both', 7, ['6@none']), 'blue', SZ(24));
    s += p(t.tableG(680, 540, 490, 46) + [0, 1, 2, 3, 4].map(function (i) { return t.roseG(741 + i * 92, 540, .92); }).join(''), O(1, 0, 4)) + t.tx(925, 626, 'only five plants stand there', O(1, '@left', 4), SM(23));
    // two customers, three each
    var U = t.upc('n - 3', 'n &gt;= 3');
    s += t.con(1, 236, 6, 'first console: customer one, shortened', [[Q.begin, O(7, 0)], [U, O(8, 0)], [['UPDATE 1'], O(8, '@three'), 'g'], [Q.commit, O(8, '@gets#2')]], O(7, 0, 0, ['8@one']), H) + t.con(2, 236, 6, 'second console: customer two, shortened', [[U, O(8, '@other')], [['UPDATE 0'], O(8, '@zero', 0, ['8@zero']), 'out']], O(7, 0, 0, ['8@other']), H) + t.ask(2, 236, O(7, 0, '8@other'));
    s += t.pen(2, 1, O(8, '@three', CM)) + t.lock(1, O(8, '@three', CM)) + t.wait(2, 236, CH, O(8, L(8, '@other', 200), CM));
    s += t.face(124, 590, .95, 'cu6', O(7, 0)) + t.says2(182, 508, 300, 'three, please', O(7, '@three'), 1) + t.face(1156, 590, .95, 'cu5', O(7, 0)) + t.says2(798, 508, 300, 'three, please', O(7, '@three'));
    s += t.cell(182, 574, 300, 50, 'gets three', O(8, '@three', 0, ['8@gets']), 'ok', SZ(24, 'ok')) + t.cell(798, 574, 300, 50, 'only 2 are left', O(8, '@zero', 0, ['8@zero']), 'warn', SZ(24, 'warn'));
    return { s: s, dy: 0 };
  };
  // words of a customer, in quotes
  t.says2 = function (x, y, w, q, o) { return part(t.hl(x, y, w, 52) + '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="52" rx="25" fill="#F2F5FA" stroke="#A3AEC2" stroke-width="1.700"/>' + text(x + w / 2, y + 34, '“' + q + '”', SM(24)), KP(t.now0(o))); };

  S[12] = function () {
    var s = '', T1 = L(4, '@select', -100), CM = '6@commits', H = 25, CH = 62 + 25 * 8;
    s += t.stage(O(0, 0)) + t.nr(2, O(0, 0, '5@ten')) + t.nr(10, O(5, '@ten', CM, ['5@ten'])) + t.nr(7, O(6, '@commits', '7@five')) + t.nr(5, O(7, '@five')) + left(O(0, 0, 5)) + left(O(7, '@five'));
    // the rule
    s += t.sheet(650, 236, 550, 242, O(0, 0, 6, ['1@program'])) + p(k.known('source', 682, 264, 32) + text(708, 272, 'the program of the server', SZ(23)), O(0, 0, 6)) + t.cell(674, 292, 502, 50, 'needs n for its own calculation', O(1, '@needs', 6, ['1@number']), '', SZ(23)) + [['8 roses or more: 9 dollars each', '@eight'], ['fewer than 8: 10 dollars each', '@fewer']].map(function (q, i) { return t.cell(674, 352 + i * 60, 502, 50, q[0], O(2, q[1], 6, ['2' + q[1]]), 'blue', SZ(24)); }).join('');
    s += t.way(1, 80, 236, O(0, 0, 3)) + t.two(362, 236, 268, 112, 'enough for', 'plus and minus', O(0, 0, 3), '', [24, 24]);
    s += t.sheet(80, 366, 550, 112, O(2, 0, 3)) + t.face(142, 470, 1, t.OSKAR, O(2, 0, 3)) + t.tx(200, 420, 'Oskar sells many roses', O(2, 0, 3), SZ(24)) + t.tx(200, 452, 'for a smaller price', O(2, '@each', 3), SZ(24));
    s += t.ed(80, 236, 550, 'the program, shortened', [['val n = read()', O(3, 0, 4, ['3@read'])], ['val price = if (n &gt;= 8) 9 else 10', O(3, 0, 4, ['3@rule'])], ['val bill = sold * price', O(3, 0, 4, ['3@calculate'])]], O(3, 0, 4), 32) + t.cell(80, 412, 265, 66, '1  read', O(3, '@read', 4, ['3@first']), '', SZ(26)) + t.cell(365, 412, 265, 66, '2  calculate', O(3, '@calculate', 4, []), '', SZ(26));
    s += t.cell(80, 498, 1120, 60, 'who changes n between the read and the write?', O(3, '@calculate', 4), 'warn', SZ(26, 'warn'));
    // way two
    s += t.way(2, 650, 496, O(4, 0, 6, ['4@paper'])) + t.two(932, 496, 268, 112, 'reads the row,', 'and locks it', O(4, '@reads', 6, ['4@locks']), 'blue', [25, 25]);
    k.dir = ''; s += t.con(1, 236, 8, C1, [[Q.begin, O(4, 0)], [['SELECT n FROM plants WHERE id = 7'], O(4, '@select')], [['  FOR UPDATE;'], O(4, L(4, '@for', 0)), 0, { typ: 'ty12', at: L(4, '@for', 0) }], [t.val(10), O(5, '@gets', 0, ['5@gets']), 'g'], [t.up('7'), O(6, '@writes')], [['UPDATE 1'], O(6, '@seven'), 'g'], [Q.commit, O(6, L(6, '@commits', -250))], [['COMMIT'], O(6, '@commits'), 'g']], O(4, 0, 0, ['5@first', '6@first']), H);
    s += t.con(2, 236, 8, C2, [[Q.begin, O(6, 0)], [Q.forup, O(6, '@asks')], [t.val(7), O(7, '@seven', 0, ['7@seven']), 'g'], [t.up('5'), O(7, '@two')], [['UPDATE 1'], O(7, L(7, '@two', 250)), 'g'], [Q.commit, O(7, '@twenty')], [['COMMIT'], O(7, '@five'), 'g']], O(6, 0, 0, ['6@second', '7@second']), H);
    s += t.lock(1, O(5, '@gets', CM, ['5@lock'])) + t.pen(7, 1, O(6, '@seven', CM)) + t.lock(2, O(6, '@commits', '7@five')) + t.pen(5, 2, O(7, L(7, '@two', 250), '7@five')) + t.wait(2, 236, CH, O(6, '@waits', CM));
    s += t.cell(80, 512, 550, 46, '10 is 8 or more: 3 x 9 = 27 dollars', O(5, '@three', 0, ['5@twenty']), 'c1', SZ(23, 'c1')) + t.cell(650, 512, 550, 46, '7 is fewer than 8: 2 x 10 = 20 dollars', O(7, '@fewer', 0, ['7@twenty']), 'c2', SZ(23, 'c2'));
    s += t.four(578, O(6, 0), 1, [O(6, '@commits'), O(7, '@seven'), O(7, '@two'), O(7, '@five')]);
    return k.typed({ s: s, dy: 0 }, 7);
  };

  S[13] = function () {
    var s = '', rows, H = 25, CH = 62 + 25 * 7, CM = '4@and-250';
    s += t.stage(O(0, 0), []) + t.nr(10, O(0, 0, CM, ['1@ten'])) + t.nr(7, O(4, '@and-250', '4@eight')) + t.nr(8, O(4, '@eight')) + t.lock(1, O(1, '@lock', CM, ['1@lock'])) + left(O(0, 0, 4)) + left(O(4, '@eight'));
    // who waits at the lock
    rows = [[1, '@who', 'UPDATE plants SET n = n - 2 WHERE id = 7;', 'waits', 'warn', '@needs'], [1, L(1, '@who', 300), 'SELECT n FROM plants WHERE id = 7 FOR UPDATE;', 'waits', 'warn', '@too'], [2, '@plain', 'SELECT n FROM plants WHERE id = 7;', 'sees 10, at once', 'ok', '@sees'], [3, 0, 'UPDATE plants SET n = n - 1 WHERE id = 8;', 'another plant: its own lock', 'ok', '@own']];
    rows.forEach(function (q, i) { var y = 242 + i * 88, o = O(q[0], q[1], 4); s += t.sheet(80, y, 1120, 74, o) + p(t.pg(116, y + 38, 1.45), o) + strip(150, y + 13, 580, q[2], o) + t.cell(806, y + 13, 370, 48, q[3], O(q[0], q[5], 4, [q[0] + q[5]]), q[4], SZ(23, q[4])) + (q[3] === 'waits' ? p(t.glass(832, y + 37, .95, '#6B5417'), O(q[0], q[5], 4)) : '') + t.arrow('M738,' + (y + 37) + ' H786', 794, y + 37, 'r', O(q[0], q[5], 4)); });
    // an old program
    k.dir = ''; s += t.con(1, 236, 7, C1, [[Q.begin, O(4, 0)], [Q.forup, O(4, 0)], [t.val(10), O(4, 0), 'g'], [t.up('7'), O(4, '@update-500')], [Q.commit, O(4, '@and-250')]], O(4, 0), H);
    s += t.con(2, 236, 7, 'second console: old program, shortened', [[Q.sel, O(4, '@looks')], [t.val(10), O(4, L(4, '@looks', 250)), 'g'], [t.up('8'), O(4, '@waits')], [['UPDATE 1'], O(4, '@eight'), 'g']], O(4, 0, 0, ['4@old']), H) + t.ask(2, 236, O(4, 0, '4@looks')) + t.wait(2, 236, CH, O(4, L(4, '@waits', 60), CM));
    s += t.saw(2, 'saw 10', O(4, L(4, '@looks', 400), 0, [])) + t.pen(7, 1, O(4, '@update-500', CM)) + t.lock(2, O(4, '@and-250', '4@eight')) + t.wrong(O(4, '@eight')) + t.cell(80, 488, 550, 44, 'the 7 is lost', O(4, '@eight', 5), 'bad', SZ(22, 'bad'));
    s += t.cell(650, 488, 550, 44, 'it never asked for the lock', O(4, '@no', 0, []), 'bad', SZ(22, 'bad')) + t.cell(80, 488, 550, 44, 'each program: one of the four ways', O(5, '@each', 0, ['5@must']), 'blue', SZ(22)) ;
    s += [1, 2, 3, 4].map(function (n) { return p('<circle class="own" cx="' + (606 - (4 - n) * 0) + '" cy="0" r="0"/>', O(9)).replace(/^[\s\S]*$/, ''); }).join('');
    // be quick
    s += t.sheet(80, 548, 1120, 88, O(6, 0)) + p(t.lockG(122, 588, 1, 0), O(6, 0)) + t.cell(170, 568, 330, 48, 'hold it: milliseconds', O(6, '@quick', 0, ['6@quick']), 'ok', SZ(23, 'ok')) + t.cell(520, 568, 656, 48, 'all other sales of the rose wait here', O(6, '@other', 0, ['6@wait']), 'warn', SZ(23, 'warn'));
    return { s: s, dy: 0 };
  };
})();
