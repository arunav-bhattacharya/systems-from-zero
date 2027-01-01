/* Steps 14 to 19: a version, zero rows, the database refuses, MySQL, one thousand sales, and the table of the four ways. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, GR = { s: 'font-size:20.5px;fill:#4A5670' };
  var C1 = t.C1, C2 = t.C2, left = t.left;
  var upv = function (n, v, w) { return ['UPDATE plants SET n = ' + n + ', version = ' + v, '  WHERE id = 7 AND version = ' + w + ';']; };

  S[14] = function () {
    var s = '', H = 26, D5 = L(5, '@one'), i;
    s += t.stage(O(0, 0)) + t.nr(8, O(0, 0, '4@ten')) + t.nr(10, O(4, '@ten', '5@one', ['4@ten'])) + t.nr(7, O(5, '@one')) + left(O(0, 0, '3@column')) + t.ver(1, O(3, '@column', '5@one', ['3@version', '4@one'])) + t.ver(2, O(5, '@one', 0, ['6@version']));
    // a page with no minus
    s += t.sheet(80, 236, 550, 380, O(0, 0, 4)) + t.tx(104, 278, 'the page of the rose', O(0, 0, 4), SZ(25)) + t.face(176, 440, 1.5, t.OSKAR, O(1, '@oskar', 4)) + t.tx(176, 480, 'counts by hand', O(1, '@counts', 4), SM(22));
    s += [['text', 'red, one meter'], ['price', '10 dollars']].map(function (q, i) { return t.tx(280, 350 + i * 66, q[0], O(0, 0, 4), GR) + t.cell(360, 320 + i * 66, 246, 48, q[1], O(0, 0, 4), '', SZ(22)); }).join('') + t.tx(280, 482, 'number', O(0, 0, 4), { s: 'font-size:20.5px;fill:#4A5670' }) + t.cell(360, 452, 246, 48, '', O(0, 0, 4)) + t.tx(483, 485, '5', O(1, '@found', 4), SM(27, 'blue')) + t.tx(176, 508, 'types the number', O(1, '@types', 4), SM(21));
    s += p([0, 1, 2, 3, 4].map(function (i) { return t.roseG(155 + i * 100, 602, .84); }).join(''), O(1, '@roses', 4));
    s += t.sheet(650, 236, 550, 176, O(2, 0, 4)) + p(t.stcG(706, 292, 32, 10, 10), O(2, 0, 4)) + t.tx(756, 302, 'open for minutes', O(2, '@open', 4), SZ(25)) + t.cell(674, 340, 502, 54, 'a lock must not stay so long', O(2, '@no', 4, ['2@lock']), 'warn', SZ(24, 'warn'));
    s += t.sheet(650, 428, 550, 188, O(3, 0, 4)) + t.tx(674, 468, 'each change makes it one higher', O(3, '@each#2', 4), SZ(23)) + [['version 1', '@version', 674], ['version 2', '@higher', 852], ['version 3', '@sale', 1030]].map(function (q, i) { return t.cell(q[2], 486, 146, 50, q[0], O(3, q[1], 4), 'blue', SZ(23)) + (i ? t.arrow('M' + (q[2] - 28) + ',511 H' + (q[2] - 14), q[2] - 8, 511, 'r', O(3, q[1], 4)) + t.lbl(q[2] + 73, 572, i === 1 ? 'a count' : 'a sale', O(3, q[1], 4)) : ''); }).join('');
    k.dir = ''; s += t.con(1, 236, 7, C1, [[Q.selv, O(4, '@ten')], [[' 10 |       1'], O(4, '@see', 0, ['4@see']), 'g'], [upv(7, 2, 1), O(5, '@writes')], [['UPDATE 1'], O(5, '@one'), 'g']], O(4, 0, 0, ['5@first']), H);
    s += t.con(2, 236, 7, C2, [[Q.selv, O(4, '@ten')], [[' 10 |       1'], O(4, '@see', 0, ['4@see']), 'g'], [upv(8, 2, 1), O(6, '@same')], [['UPDATE 0'], O(6, '@zero', 0, ['6@zero']), 'out']], O(4, 0, 0, ['6@second']), H);
    s += t.ask(1, 236, O(4, 0, '4@ten')) + t.ask(2, 236, O(4, 0, '4@ten'));
    s += t.saw(1, 'version 1', O(4, '@see+200')) + t.saw(2, 'version 1', O(4, '@see+200', 0, ['6@now']));
    s += t.cell(80, 500, 1120, 50, 'the same two sales: minus 3, and minus 2', O(4, '@same', 5), '', SZ(24));
    s += t.way(3, 80, 500, O(5, '@only', 0, ['5@only'])) + t.cell(366, 500, 264, 112, '1 = 1: write', O(5, '@still', 0, ['5@one']), 'ok', SZ(26, 'ok'));
    s += t.cell(650, 500, 264, 50, 'it saw: 1', O(6, '@but', 0, []), 'c2', SZ(24, 'c2')) + t.cell(936, 500, 264, 50, 'the row: 2', O(6, '@two', 0, ['6@two']), '', SZ(24)) + t.cell(650, 562, 550, 50, '1 is not 2: nothing is written', O(6, '@zero', 7, ['6@rows']), 'warn', SZ(24, 'warn')) + t.cell(650, 562, 550, 50, 'check and write: one command', O(7, 0, 0, ['7@one']), 'blue', SZ(24));
    s += t.wrong(O(0, 0, '4@ten'));
    return { s: s, dy: 0 };
  };

  S[15] = function () {
    var s = '', H = 24;
    s += t.stage(O(0, 0)) + t.nr(7, O(0, 0, '3@is#2', ['1@seven', '2@seven'])) + t.ver(2, O(0, 0, '3@is#2', ['1@version'])) + t.nr(5, O(3, '@is#2')) + t.ver(3, O(3, '@is#2'));
    k.dir = ''; s += t.con(2, 236, 9, C2, [[upv(8, 2, 1), O(0, 0)], [['UPDATE 0'], O(0, 0, 0, ['1@zero']), 'out'], [Q.selv, O(1, '@looks')], [['  7 |       2'], O(1, '@seven', 0, ['1@seven']), 'g'], [upv(5, 3, 2), O(3, '@saves')], [['UPDATE 1'], O(3, '@is#2', 0, ['3@is#2']), 'g']], O(0, 0, 0, ['1@row']), H) + W.cmd(662, 236 + 66 + 8 * 26 - 26 + 26 - 26, 526, '', O(9)).replace(/^[\s\S]*$/, '');
    s += t.cell(650, 530, 550, 46, 'one row was changed', O(3, '@is#2', 5), 'ok', SZ(23, 'ok')) + t.tl(610, [[2, 'zero rows', O(1, 0, 5)], [2, 'looks again: 7, version 2', O(1, '@seven', 5)], [2, 'writes 5, version 3', O(3, '@is#2', 5)]], O(1, 0, 5));
    // the page of Mila
    s += t.sheet(80, 236, 550, 268, O(0, 0, 4, ['2@page'])) + t.face(128, 304, .66, t.MILA, O(0, 0, 4)) + t.tx(168, 282, 'the page of Mila: rose', O(0, 0, 4), SZ(24)) + t.cell(104, 316, 502, 46, 'saves ...', O(0, 0, 2), '', SZ(23)) + t.cell(104, 316, 502, 46, 'somebody saved before you', O(2, 0, 4), 'warn', SZ(23, 'warn'));
    s += t.cell(104, 374, 158, 54, 'you saw: 10', O(2, '@saw', 4, ['2@ten']), '', SZ(21.5)) + t.cell(276, 374, 158, 54, 'now: 7', O(2, '@now', 4, ['2@seven']), 'blue', SZ(23)) + t.cell(448, 374, 158, 54, 'you sold: 2', O(3, '@two', 4, ['3@two']), '', SZ(21.5));
    s += part(t.hl(104, 440, 244, 48) + '<rect class="own" x="104" y="440" width="244" height="48" rx="24" fill="#2E5FB4"/><text class="own" x="226" y="472" text-anchor="middle" style="font-size:23px;font-weight:650;fill:#fff">save 5</text>', KP(O(3, '@so', 4, ['3@saves']))) + part('<rect class="own" x="362" y="440" width="244" height="48" rx="24" fill="#E4EAF4" stroke="#9AA7BF" stroke-width="1.600"/><text class="own" x="484" y="472" text-anchor="middle" style="font-size:23px;font-weight:650;fill:#33405E">stop</text>', KP(t.now0(O(3, '@so', 4))));
    s += t.cell(80, 530, 550, 46, '7 - 2 = 5', O(3, '@five', 4, ['3@five']), 'c2', SZ(26, 'c2'));
    // why ask
    s += t.sheet(80, 236, 550, 130, O(4, 0)) + p(t.pg(128, 300, 2.2), O(4, 0)) + t.tx(186, 290, 'minus 2: 7 - 2', O(4, '@minus'), SZ(25)) + t.cell(186, 306, 420, 46, 'a program can do this alone', O(4, '@easy', 0, ['4@program']), 'ok', SZ(23, 'ok'));
    s += t.sheet(80, 382, 550, 130, O(4, '@but')) + t.face(128, 488, 1, t.OSKAR, O(4, '@but')) + t.tx(186, 436, 'a count by hand', O(4, '@count'), SZ(25)) + t.cell(186, 452, 420, 46, 'only a person can decide', O(4, '@person', 0, ['4@decide']), 'blue', SZ(23));
    s += t.sheet(80, 530, 1120, 106, O(5, 0)) + p(t.phG(122, 583, 1.35, 'off'), O(5, 0)) + t.tx(160, 576, 'a program that', O(5, 0), SZ(22)) + t.tx(160, 606, 'does not look', O(5, '@look'), SZ(22)) + t.cell(340, 556, 200, 54, 'UPDATE 0', O(5, '@zero'), 'warn', SZ(24, 'warn')) + t.cell(560, 556, 200, 54, '“saved”', O(5, '@saved', 0, ['5@saved']), '', SZ(25)) + t.cell(780, 556, 396, 54, 'the sale of 2 is lost', O(5, '@lost', 0, ['5@lost']), 'bad', SZ(24, 'bad'));
    return { s: s, dy: 0 };
  };

  S[16] = function () {
    var s = '', H = 25, CH = 62 + 25 * 8, CM = '4@commit', rr = Q.rr, E1 = 'ERROR:  could not serialize access due', E2 = 'to concurrent update', N = '6@begin';
    s += t.stage(O(0, 0)) + t.nr(5, O(0, 0, '3@ten')) + t.nr(10, O(3, '@ten', CM, ['3@ten'])) + t.nr(7, O(4, '@commit', '6@five#2', ['6@seven'])) + t.nr(5, O(6, '@five#2')) + left(O(0, 0, '3@seven')) + left(O(4, '@commit', '6@and')) + left(O(6, '@five#2'));
    s += t.way(4, 80, 236, O(1, 0, 3, ['1@person'])) + t.cell(366, 236, 834, 112, 'a stronger level: the database watches', O(1, '@database', 3, ['1@stronger']), 'blue', SZ(28));
    s += t.cell(80, 368, 550, 60, 'Read Committed: the normal one', O(1, '@level', 3), '', SZ(24)) + t.cell(80, 444, 550, 60, 'Repeatable Read: stronger', O(2, '@repeatable', 3, ['2@repeatable']), 'blue', SZ(24)) + t.sheet(650, 368, 550, 136, O(2, '@all', 3, ['2@snapshot'])) + t.cam(706, 436, 1.4, O(2, '@snapshot', 3), 1) + t.tx(766, 428, 'all commands', O(2, '@all', 3), SZ(25)) + t.tx(766, 462, 'see one snapshot', O(2, '@see', 3), SZ(25));
    k.dir = ''; s += t.con(1, 236, 8, C1, [[rr, O(3, 0)], [Q.sel, O(3, '@both')], [t.val(10), O(3, '@see'), 'g'], [t.up('7'), O(3, '@writes')], [['UPDATE 1'], O(3, '@seven'), 'g'], [Q.commit, O(4, '@after', 0, ['4@commit'])], [['COMMIT'], O(4, '@commit'), 'g']], O(3, 0, 0, ['3@first']), H);
    s += t.con(2, 236, 8, C2, [[rr, O(3, 0)], [Q.sel, O(3, '@both')], [t.val(10), O(3, '@see'), 'g'], [t.up('8'), O(4, '@eight')], [[t.yel(E1), t.yel(E2)], O(4, '@error', 0, ['4@error']), 'out'], [['\\echo :SQLSTATE'], O(4, '@40001-300'), 'out'], [[t.yel('40001')], O(4, '@40001', 0, ['4@40001']), 'out']], O(3, 0, N, ['4@second']), H);
    s += t.photo(262, 112, '10', O(3, '@see', '6@begin'), '', .78) + t.photo(880, 112, '10', O(3, '@see', N), '', .78);
    s += t.pen(7, 1, O(3, '@seven', CM)) + t.lock(1, O(3, '@seven', CM)) + t.wait(2, 236, CH, O(4, '@waits', CM));
    s += t.cell(80, 512, 550, 56, 'this row changed after your snapshot', O(5, '@row', 6, ['5@changed']), 'warn', SZ(23, 'warn')) + t.cell(650, 512, 550, 56, 'nothing of the second one was saved', O(5, '@nothing', 6, ['5@nothing']), '', SZ(23));
    s += t.tl(614, [[1, 'looks: 10', O(3, '@see')], [2, 'looks: 10', O(3, '@see')], [1, 'COMMIT: 7', O(4, '@commit')], [2, 'error: 40001', O(4, '@40001'), 'warn'], [2, 'try 2, looks: 7', O(6, '@seven')], [2, 'writes 5', O(6, '@five#2')]], O(3, '@see'));
    // the loop
    s += t.con(2, 236, 8, 'second console: try 2, shortened', [[rr, O(6, '@begin')], [Q.sel, O(6, L(6, '@now', -250))], [t.val(7), O(6, '@seven', 0, ['6@seven']), 'g'], [t.up('5'), O(6, '@seven+250')], [['UPDATE 1'], O(6, '@and'), 'g'], [Q.commit, O(6, '@five#2')], [['COMMIT'], O(6, '@five#2'), 'g']], O(6, '@begin', 0, ['6@begin']), H) + t.photo(880, 112, '7', O(6, '@seven'), '', .78);
    s += t.pen(5, 2, O(6, '@and', '6@five#2')) + t.lock(2, O(6, '@and', '6@five#2'));
    s += t.sheet(80, 510, 1120, 70, O(6, '@loop', 0, ['6@loop'])) + t.tx(104, 554, 'the loop: again from BEGIN, at most five times', O(6, '@loop'), SZ(24)) + [1, 2, 3, 4, 5].map(function (n) { return t.cell(680 + (n - 1) * 102, 524, 90, 42, 'try ' + n, O(6, L(6, '@most', n * 60)), n === 1 ? 'warn' : n === 2 ? 'blue' : 'off', SZ(21, n === 1 ? 'warn' : n === 2 ? 'blue' : 'off')); }).join('');
    return { s: s, dy: 0 };
  };

  S[17] = function () {
    var s = '', H = 25, CH = 62 + 25 * 8, CM = '4@commit', M1 = 'MySQL, first console, shortened', M2 = 'MySQL, second console, shortened', OK1 = ['Query OK, 1 row affected'], pr = function (x, o) { return W.cmd(x + 12, 302, 526, '<tspan fill="#3CCFE0">mysql&gt;</tspan>', o); };
    s += t.oskar(O(0, 0)) + t.mila(O(0, 0)) + t.card(O(3, 0), 'MySQL, row 7: rose') + p(k.known('mysql', 500, 116, 26), O(3, 0)) + t.nr(10, O(3, '@ten', CM, ['3@ten'])) + t.nr(7, O(4, '@commit', '4@eight')) + t.nr(8, O(4, '@eight')) + left(O(3, '@ten', '3@seven')) + left(O(4, '@eight'));
    // the same name
    [['postgres', 'PostgreSQL', 80], ['mysql', 'MySQL', 650]].forEach(function (q, i) { var o = i ? O(1, '@mysql', 3) : O(0, 0, 3); s += t.sheet(q[2], 236, 550, 268, o) + p(k.known(q[0], q[2] + 54, 290, 62) + text(q[2] + 104, 300, q[1], { s: 'font-size:30px;font-weight:650' }), o) + t.cell(q[2] + 24, 346, 502, 58, 'Repeatable Read', i ? O(2, '@repeatable', 3, ['2@name']) : O(0, 0, 3, ['2@same']), 'blue', SZ(25)) + t.cell(q[2] + 24, 420, 502, 58, i ? 'its normal level' : 'stronger than the normal one', i ? O(2, '@normal', 3, ['2@normal']) : O(0, 0, 3), '', SZ(24)); });
    k.dir = ''; s += t.con(1, 236, 8, M1, [[Q.start, O(3, 0)], [Q.sel, O(3, '@both')], [['|   10 |'], O(3, '@see'), 'g'], [t.up('7'), O(3, '@writes')], [OK1, O(3, '@seven'), 'g'], [Q.commit, O(4, '@after', 0, ['4@commit'])], [['Query OK, 0 rows affected'], O(4, '@commit'), 'g']], O(3, 0, 0, ['3@first']), H);
    s += t.con(2, 236, 8, M2, [[Q.start, O(3, 0)], [Q.sel, O(3, '@both')], [['|   10 |'], O(3, '@see'), 'g'], [t.up('8'), O(4, '@second')], [OK1, O(4, '@writes', 0, ['4@error']), 'g'], [Q.commit, O(4, '@writes')], [['Query OK, 0 rows affected'], O(4, '@eight'), 'g']], O(3, 0, 0, ['4@second']), H);
    s += t.saw(1, 'saw 10', O(3, '@see')) + t.saw(2, 'saw 10', O(3, '@see')) + t.pen(7, 1, O(3, '@seven', CM)) + t.lock(1, O(3, '@seven', CM)) + t.pen(8, 2, O(4, '@writes', '4@eight')) + t.lock(2, O(4, '@commit', '4@eight')) + t.wait(2, 236, CH, O(4, '@waits', CM));
    s += t.tl(606, [[1, 'looks: 10', O(3, '@see', 5)], [2, 'looks: 10', O(3, '@see', 5)], [1, 'writes 7', O(3, '@seven', 5)], [2, 'waits', O(4, '@waits', 5)], [1, 'COMMIT', O(4, '@commit', 5)], [2, 'writes 8', O(4, '@eight', 5)]], O(3, '@see', 5));
    s += t.cell(650, 512, 550, 50, 'MySQL: no error, the 3 are lost', O(4, '@no', 6, ['4@lost']), '', SZ(23)) + t.cell(80, 512, 550, 50, 'PostgreSQL: error 40001, nothing is lost', O(5, 0, 6), '', SZ(23)) + t.cell(80, 576, 1120, 52, 'do not trust the name of a level: try it', O(5, '@trust', 6, ['5@try']), 'blue', SZ(25));
    s += t.wrong(O(4, '@eight'));
    s += t.sheet(80, 512, 1120, 120, O(6, 0)) + p(k.known('mysql', 132, 572, 62) + text(180, 581, 'MySQL', SZ(26)), O(6, 0)) + t.two(300, 530, 430, 84, 'way one: SET n = n - 2', '10 - 3 - 2 = 5', O(6, '@one', 0, ['6@one']), 'ok', [23, 25]) + t.two(750, 530, 430, 84, 'way two: FOR UPDATE', '10 - 3 - 2 = 5', O(6, '@two', 0, ['6@two']), 'ok', [23, 25]);
    return { s: s, dy: 0 };
  };

  S[18] = function () {
    var s = '', i, H = 24, NM = ['no cure', 'database calculates', 'lock at the read', 'version', 'Repeatable Read'], CX = [80, 390, 540, 700, 880, 1060], CW = [300, 140, 150, 170, 160, 140], Y0 = 348, RH = 43, y = function (i) { return Y0 + 38 + i * (RH + 6); };
    // twenty programs and one plant
    s += t.sheet(80, 104, 500, 232, O(0, 0)) + t.tx(104, 150, 'one thousand sales', O(0, 0), SZ(26)) + p(t.roseG(510, 312, 1.9), O(1, '@plant', '8@plants')) + p([0, 1, 2, 3, 4, 5].map(function (i) { return t.roseG(484 + i % 2 * 56, 176 + Math.floor(i / 2) * 70, .62); }).join(''), O(8, '@plants')) + t.tx(104, 190, 'of one plant', O(1, '@one', '8@plants'), SZ(24)) + t.tx(104, 190, 'of 200 plants', O(8, '@plants'), SZ(24)) + t.tx(104, 230, '20 programs at once', O(1, '@twenty'), SZ(24));
    s += t.cell(104, 262, 330, 50, '19 of 20 are lost', O(3, '@nineteen', '4@each'), 'bad', SZ(24, 'bad')) + t.cell(104, 262, 330, 50, 'no sale is lost', O(4, '@no', '8@rarely'), 'ok', SZ(24, 'ok')) + t.cell(104, 262, 330, 50, 'the sales rarely meet', O(8, '@rarely'), 'ok', SZ(24, 'ok'));
    s += t.sheet(80, 356, 1120, 290, O(1, '@with', 4)); for (i = 0; i < 20; i++) s += p(t.pg(140 + (i % 10) * 72, 406 + Math.floor(i / 10) * 124, 1.7), O(1, L(1, '@twenty', i * 30), 4)) + t.tx(140 + (i % 10) * 72, 458 + Math.floor(i / 10) * 124, '1,000', O(3, L(3, '@see', i * 15), 4), SM(21, 'blue'));
    s += t.cell(104, 602, 720, 30, 'all see the same number', O(3, '@same', 4, ['3@same']), 'blue', SZ(21, 'blue')) + t.arrow('M836,484 H900', 908, 484, 'r', O(3, '@only', 4)) + t.tx(1048, 400, 'n', O(1, '@one', 4), SM(24)) + t.cell(924, 414, 248, 110, '1,000', O(1, '@one', '3@one'), '', { nf: 1, s: 'font-size:46px;font-weight:700;fill:#1F2A44' }) + t.cell(924, 414, 248, 110, '999', O(3, '@one', 4, ['3@stays']), '', { nf: 1, s: 'font-size:46px;font-weight:700;fill:#1F2A44' }) + t.cell(924, 542, 248, 50, 'one write stays', O(3, '@write', 4), '', SZ(23));
    // the log
    var pad = function (q, n) { q = String(q); while (q.length < n) q = ' ' + q; return q; }, lg = function (n, ta, lo) { return (n + '                    ').slice(0, 20) + ' taken ' + pad(ta, 5) + '  lost ' + pad(lo, 4); };
    k.dir = ''; s += t.conAt(600, 104, 600, 0, 7, 'a test on a laptop, three times, shortened', [[['no cure              taken    56  lost  '.replace(/  lost  $/, '   lost  ') + t.red('944')], O(2, '@no', 0, []), 'out'], [['no cure              taken    50   lost  ' + t.red('950')], O(2, '@nine'), 'out'], [['no cure              taken    51   lost  ' + t.red('949')], O(2, '@lost'), 'out']].concat(['database calculates ', 'lock at the read    ', 'version             ', 'Repeatable Read     '].map(function (q, i) { return [[q + ' taken 1,000   lost    ' + t.green('0')], O(4, L(4, '@four', i * 180)), 'out']; })), O(2, 0), H);
    // the table
    var hd = function (j, q, o) { return t.tx(CX[j] + CW[j] / 2, Y0 + 26, q, o, { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:#4A5670' }); };
    s += hd(1, 'lost', O(4, 0)) + hd(2, 'time', O(5, 0)) + hd(3, 'tries', O(6, '@more')) + hd(4, 'not done, 5 tries', O(7, '@five')) + t.tx(1198, Y0 + 26, 'time, 200 plants', O(8, 0), { a: 'end', s: 'font-size:20.5px;font-weight:650;fill:#4A5670' });
    NM.forEach(function (q, i) { var o = i ? O(4, L(4, '@four', i * 180 - 180)) : O(4, 0), c = function (j, v, o2, kind, now) { return t.cell(CX[j], y(i), CW[j], RH, v, Object.assign(o2, { now: now || [] }), kind || '', SZ(21, kind || '')); };
      s += c(0, q, o, 'old') + c(1, i ? '0' : 'about 950', i ? O(4, L(4, '@no', i * 90)) : O(4, 0), i ? 'ok' : 'bad', []);
      if (i) s += c(2, ['', '0.5 to 0.6 s', '4.4 to 4.7 s', '4.4 to 4.7 s', '4.4 to 4.5 s'][i], i === 1 ? O(5, '@half') : i === 2 ? O(5, '@over') : O(6, i === 3 ? '@version' : '@level'), i === 1 ? 'ok' : '', []) + (i < 3 ? c(3, '1,000', O(6, '@more'), '') : c(3, i === 3 ? '3,180 to 3,323' : '3,150 to 3,366', O(6, '@three'), 'warn')) + (i < 3 ? c(4, '0', O(7, '@five'), '') : c(4, i === 3 ? '400 to 411' : '414 to 423', O(7, '@four'), 'warn')) + c(5, ['', '0.2 to 0.3 s', '0.3 s', '0.3 to 0.4 s', '0.3 to 0.7 s'][i], O(8, '@each'), 'ok', []); });
    s += p('<path class="own" d="M' + (CX[2] + 75) + ',0"/>', O(9)).replace(/^[\s\S]*$/, '');
    s += p('<rect class="own" x="' + (CX[4] - 3) + '" y="' + (y(3) - 3) + '" width="' + (CW[4] + 6) + '" height="' + (2 * RH + 12) + '" rx="11" fill="none" stroke="#B4553F" stroke-width="4"/>' + k.xmark(CX[4] + CW[4] + 3, y(3) - 3), O(7, '@done'));
    return { s: s, dy: 0 };
  };

  S[19] = function () {
    var s = '', X = [80, 372, 646, 920], W3 = [280, 262, 262, 280], y = function (i) { return 154 + i * 121; }, i;
    ['way', 'when', 'what waits', 'the program must'].forEach(function (q, j) { s += t.cell(X[j], 104, W3[j], 40, q, O(0, 0), 'old', SZ(22)); });
    var two = function (i, j, a, b, o, kind, now) { return b ? t.two(X[j], y(i), W3[j], 109, a, b, Object.assign(o, { now: now || [] }), kind || '', [22, 22]) : t.cell(X[j], y(i), W3[j], 109, a, Object.assign(o, { now: now || [] }), kind || '', SZ(22, kind || '')); };
    for (i = 0; i < 4; i++) for (var j = 0; j < 4; j++) s += p(t.box(X[j], y(i), W3[j], 109, 'off', 9), O(0, 0, (i + 1) + '@' + ['which', 'does', 'is', 'does'][i]));
    var nm = function (i, a, o) { var d = i ? 14 : 0; return part(t.hl(X[0], y(i), W3[0], 109) + t.box(X[0], y(i), W3[0], 109, 'blue', 9) + '<circle class="own" cx="' + (X[0] + 32) + '" cy="' + (y(i) + 40 + d) + '" r="18" fill="#2E5FB4"/><text class="own" x="' + (X[0] + 32) + '" y="' + (y(i) + 48 + d) + '" text-anchor="middle" style="font-size:24px;font-weight:700;fill:#fff">' + (i + 1) + '</text>' + text(X[0] + 62, y(i) + 48 + d, a, SZ(23)), KP(o)); };
    s += nm(0, 'n = n - 3', O(1, '@database', 0, ['1@database'])) + t.tx(X[0] + 62, y(0) + 84, 'first choice', O(1, '@quickest'), SZ(22, 'ok')) + two(0, 1, 'plus or minus', '', O(1, '@plus'), '', ['1@plus']) + two(0, 2, 'the others,', 'very short', O(1, '@quickest')) + two(0, 3, 'look at UPDATE 0', '', O(1, '@way#2'));
    s += two(1, 1, 'the program', 'needs the number', O(2, '@program'), '', ['2@program']) + nm(1, 'FOR UPDATE', O(2, '@lock', 0, ['2@lock'])) + two(1, 2, 'the others, as long', 'as you hold it', O(2, '@row')) + two(1, 3, 'be quick', '', O(2, '@read'));
    s += two(2, 1, 'a person', 'is in between', O(3, '@person'), '', ['3@person']) + nm(2, 'a version', O(3, '@version', 0, ['3@version'])) + two(2, 2, 'nobody,', 'while a person thinks', O(3, '@take')) + two(2, 3, 'look at 0 rows,', 'show both numbers', O(3, '@show'), '', ['3@numbers']);
    s += two(3, 1, 'you need one', 'snapshot anyway', O(4, '@snapshot'), '', ['4@snapshot']) + nm(3, 'Repeatable Read', O(4, '@stronger', 0, ['4@stronger'])) + two(3, 2, 'the other writer', '', O(4, '@level')) + two(3, 3, 'catch 40001,', 'and begin again', O(4, '@loop'), '', ['4@loop']);
    return { s: s, dy: 0 };
  };
})();
