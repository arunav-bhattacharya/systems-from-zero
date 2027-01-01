/* Steps 15 to 21: the four promises, two programs and one number, two payments and one rule, one after the other, the table of the levels, the loop. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, PR = '<tspan fill="#3CCFE0">fernpay=#</tspan>';
  var C0 = 'first console: a test, shortened', CN = 'a new first console, shortened', LX = function (i) { return 80 + i * 285; };
  // a letter of ACID: always in the lower row
  var let1 = function (i, c, word, lim, o, o2, now) { var x = LX(i), on = word ? 1 : 0; return part(t.hl(x, 552, 265, 84) + t.box(x, 552, 265, 84, on ? 'blue' : 'old', 12) + text(x + 34, 610, c, { a: 'middle', s: 'font-size:46px;font-weight:700;fill:' + (on ? '#2E5FB4' : '#8A94A6') }) + (word ? text(x + 70, lim ? 588 : 603, word, { s: 'font-size:24px;font-weight:650' }) : ''), KP(Object.assign({}, o, { now: now || [] }))) + (lim ? t.tx(x + 70, 618, lim, t.now0(o2), { s: 'font-size:20px;fill:#4A5670' }) : ''); };
  S[15] = function () {
    var s = '', i;
    s += t.cell(80, 104, 1120, 60, 'a database makes four promises', O(1, 0, 2, ['1@promises']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' });
    s += ['A', 'C', 'I', 'D'].map(function (c, i) { return part(t.hl(LX(i), 184, 265, 330) + t.box(LX(i), 184, 265, 330, '', 18) + text(LX(i) + 132.5, 410, c, { a: 'middle', s: 'font-size:190px;font-weight:700;fill:#2E5FB4' }), KP(O(1, L(1, '@letters', i * 220), 2, ['1@acid']))); }).join('') + t.cell(80, 540, 1120, 64, 'ACID: the first letters', O(1, '@word', 2), '', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' });
    s += let1(0, 'A', 'atomic', '', O(2, 0), 0, ['2@atomic']) + let1(1, 'C', '', '', O(2, 0, 3)) + let1(2, 'I', '', '', O(2, 0)) + let1(3, 'D', '', '', O(2, 0)) + let1(1, 'C', 'consistent', '', O(3, 0), 0, ['3@consistent']);
    s += t.st(O(2, 0), ['4@accounts'], ['4@accounts']) + t.bal('main', 50, O(2, 0, '5@saved')) + t.bal('savings', 50, O(2, 0, '5@saved')) + t.sumR('100', O(2, 0, '5@saved'));
    k.dir = ''; s += t.con(1, 236, 3, C0, [[Q.begin, O(2, 0)], [t.upd('- 20', 'savings'), O(2, 0)]], O(2, 0, 3), 26) + t.kill(80, 236, 550, 140, 'killed', O(2, '@none', 3)) + t.con(1, 392, 3, CN, [[Q.all, O(2, '@none')], [t.two2(50, 50), O(2, L(2, '@none', 300), 0, ['2@none']), 'g']], O(2, '@none', 3), 26);
    s += t.cell(650, 236, 550, 60, 'after the crash: none of the changes', O(2, '@none', 3, ['2@none']), 'ok') + t.two(650, 316, 550, 96, 'the transfer did not happen', 'somebody must try again', O(2, '@somebody', 3, ['2@again']), 'warn', [24, 24]);
    // the rules
    s += t.cell(650, 236, 550, 50, 'consistent: your rules hold', O(3, '@rules', 0, ['3@hold']), 'blue') + part('<rect class="hl" x="644" y="298" width="562" height="62" rx="14"/><rect class="own" x="650" y="304" width="550" height="50" rx="10" fill="#15171A"/><text class="mono" x="672" y="336" style="font-size:20px;fill:#E9EBEE"><tspan fill="#9FE0B4">CHECK</tspan> (balance &gt;= 0)</text>', KP(O(3, '@table', 0, ['3@balance']))) + t.cell(940, 312, 244, 34, 'not below zero', O(3, '@below'), '', SZ(21));
    s += t.con(1, 236, 5, C0, [[t.upd('- 60', 'savings'), O(4, '@takes')], [['ERROR:  new row for relation "ivy"', 'violates check constraint', '"ivy_balance_check"'], O(4, '@refuses'), 'r']], O(3, 0, 5, ['4@takes']), 28) + W.cmd(92, 302, 526, PR, O(3, 0, '4@takes'));
    s += t.cell(650, 374, 550, 50, '50 - 60 = -10: refused', O(4, '@database', 5, ['4@refuses']), 'ok');
    s += t.con(1, 236, 8, C0, [[Q.begin, O(5, 0)], [t.upd('- 20', 'savings'), O(5, '@takes')], [t.upd('+ 30', 'main'), O(5, '@puts', 0, ['5@thirty'])], [Q.commit, O(5, '@saved')], [Q.sum, O(6, 0)], [[' 110'], O(6, '@sum', 0, ['6@sum']), 'r']], O(5, 0, 0, ['5@takes']), 27);
    s += t.pen('savings', 30, O(5, '@takes', '5@saved')) + t.pen('main', 80, O(5, '@thirty', '5@saved')) + t.bal('savings', 30, O(5, '@saved')) + t.bal('main', 80, O(5, '@saved')) + t.sumR('110', O(5, '@saved'), 'bad');
    s += t.cell(650, 374, 550, 50, 'both are over zero: saved', O(5, '@saved', 0, []), 'warn') + t.cell(650, 444, 550, 50, 'no rule for the sum', O(6, '@nobody', 0, ['6@sum']), 'bad');
    return { s: s, dy: 0 };
  };

  S[16] = function () {
    var s = '', K = L(3, '@kills'), i;
    s += let1(0, 'A', 'atomic', 'not that it happens', O(0, 0), O(6, '@word')) + let1(1, 'C', 'consistent', 'only your rules', O(0, 0), O(6, L(6, '@word', 300))) + let1(2, 'I', 'isolated', 'as far as the level', O(1, 0), O(6, L(6, '@word', 600)), ['1@isolated']) + let1(3, 'D', '', '', O(0, 0, 2)) + let1(3, 'D', 'durable', 'with a good disk', O(2, 0), O(6, L(6, '@word', 900)), ['2@durable']);
    // I: two programs, one table, and the level
    s += t.sheet(80, 104, 550, 400, O(1, 0, 2)) + p(k.known('table', 355, 240, 110) + text(355, 330, 'one table', SM(23)), O(1, 0, 2)) + [[150, 'you', '@you'], [560, 'others', '@others']].map(function (q) { return p(t.pg(q[0], 240, 2.6, '') + text(q[0], 330, q[1], SM(23)), O(1, 0, 2)) + t.arrow(q[0] < 300 ? 'M196,240 H282' : 'M514,240 H428', q[0] < 300 ? 290 : 420, 240, q[0] < 300 ? 'r' : 'l', O(1, 0, 2)); }).join('') + t.cell(104, 392, 502, 60, 'others do not disturb you', O(1, '@disturb', 2, ['1@disturb']), 'ok');
    s += t.sheet(650, 104, 550, 400, O(1, '@level', 2, ['1@level'])) + t.tx(674, 146, 'the level: how far?', O(1, '@level', 2), B) + [['Read Committed', 167], ['Repeatable Read', 334], ['the strongest level', 502]].map(function (q, i) { return t.tx(674, 206 + i * 96, q[0], O(1, L(1, '@far', i * 160), 2), SZ(23)) + p('<rect class="own" x="674" y="' + (220 + i * 96) + '" width="502" height="26" rx="7" fill="#EDF1F8"/><rect class="own" x="674" y="' + (220 + i * 96) + '" width="' + q[1] + '" height="26" rx="7" fill="#6F9BE6"/>', O(1, L(1, '@far', i * 160), 2)); }).join('');
    // D
    s += t.st(O(2, 0)) + t.bal('main', 50, O(2, 0, '3@right')) + t.bal('savings', 50, O(2, 0, '3@right')) + t.bal('main', 70, O(3, '@right')) + t.bal('savings', 30, O(3, '@right')) + t.sumR('100', O(2, 0));
    k.dir = ''; s += t.con(2, 236, 7, 'second console: Ivy, shortened', [[Q.begin, O(3, 0)], [t.upd('- 20', 'savings'), O(3, '@makes')], [t.upd('+ 20', 'main'), O(3, '@transfer')], [Q.commit, O(3, '@right', 0, ['3@commit'])], [['COMMIT'], O(3, '@right'), 'g']], O(2, 0, 0, ['3@makes']), 26) + W.cmd(662, 302, 526, PR, O(2, 0, 3));
    s += t.cell(80, 236, 550, 54, 'durable: the change stays', O(2, '@stays', 0, ['2@stays']), 'blue') + t.srvAt(80, 306, 265, 110, 'the database', O(2, '@answer', 0)) + part(t.srvAt(80, 306, 265, 110, 'the database', O(3, '@kills', 4), 'bad') + t.killG(80, 306, 265, 110, 'killed'), KP(O(3, '@kills', 4))) + t.cell(100, 360, 225, 44, 'starts again', O(4, '@starts', 0, ['4@starts']), 'blue', SZ(22, 'blue'));
    s += t.conAt(80, 432, 550, 0, 1, '', [], O(9), 20).replace(/^[\s\S]*$/, '') + t.two(365, 306, 265, 110, 'main 70', 'savings 30', O(4, '@seventy', 0, ['4@thirty']), 'ok', [25, 25]);
    s += t.sheet(80, 432, 550, 78, O(5, 0, 0, ['5@disk'])) + p(k.known('disk', 122, 471, 48) + text(156, 479, 'a good disk', B), O(5, '@disk')) + t.sheet(650, 498, 0.1, 0.1, O(9)).replace(/^[\s\S]*$/, '') + t.cell(330, 448, 284, 46, 'wait for the disk: on', O(5, '@setting', 0, ['5@waits']), 'ok', SZ(22, 'ok')) + t.cell(650, 492, 550, 38, 'synchronous_commit = on', O(5, '@setting'), '', { c: 'mono', s: 'font-size:20px;font-weight:600' });
    s += '';
    return { s: s, dy: 0 };
  };

  var lv = function (x, y, w, name, o, kind) { return t.cell(x, y, w, 42, name, o, kind || 'blue', SZ(23, kind || 'blue')); };
  S[17] = function () {
    var s = '', T1 = 'first program, shortened', T2 = 'second program, shortened', rc = 'BEGIN ISOLATION LEVEL READ COMMITTED;', rr = 'BEGIN ISOLATION LEVEL REPEATABLE READ;', err = ['ERROR:  could not serialize access due', 'to concurrent update'];
    s += t.st(O(0, 0), ['2@main', '5@forty']) + t.bal('savings', 50, O(0, 0)) + t.bal('main', 50, O(0, 0, '3@writes')) + t.bal('main', 70, O(3, '@writes', '4@writes')) + t.bal('main', 40, O(4, '@writes', 6)) + t.bal('main', 50, O(6, 0, '6@second')) + t.bal('main', 70, O(6, '@second'));
    s += t.sumR('60', O(2, '@sixty', 0), 'ok', 'main: right is');
    s += t.cell(80, 236, 550, 60, 'first program: + 20', O(1, '@two', 3, ['2@twenty']), 'c1', { nf: 1, s: 'font-size:27px;font-weight:650;fill:#22304F' }) + t.cell(650, 236, 550, 60, 'second program: - 10', O(1, '@programs', 3, ['2@ten']), 'c2', { nf: 1, s: 'font-size:27px;font-weight:650;fill:#5E4A2C' });
    s += [['1  read', '@read'], ['2  calculate', '@number'], ['3  write', '@write']].map(function (q, i) { return t.cell(80, 316 + i * 66, 550, 50, q[0], O(1, q[1], 3), '') + t.cell(650, 316 + i * 66, 550, 50, q[0], O(1, q[1], 3), ''); }).join('') + t.cell(80, 530, 1120, 64, '50 + 20 - 10 = 60', O(2, '@sixty', 3, ['2@right']), 'ok', { nf: 1, s: 'font-size:30px;font-weight:700;fill:#1F5F40' });
    k.dir = ''; var con = function (side, title, lvl, v, calc, bR, wR, bW, wW, o, extra) { return t.con(side, 236, 8, title, [[lvl, O(bR, 0)], [Q.selM, O(bR, wR)], [t.val(50), O(bR, L(bR, wR, 250), 0, bR === 3 ? ['3@fifty'] : []), 'g'], [t.upd(String(v), 'main'), O(bW, wW)]].concat(extra), o, 26); };
    s += con(1, T1, rc, 70, 0, 3, '@read', 3, '@writes', O(3, 0, 6, ['3@first']), [[Q.commit, O(3, L(3, '@writes', 300))]]) + con(2, T2, rc, 40, 0, 3, '@read', 4, '@writes', O(3, 0, 6, ['4@second']), [[Q.commit, O(4, L(4, '@writes', 300))]]);
    s += t.cell(80, 520, 550, 44, '50 + 20 = 70', O(3, '@calculates', 6, ['3@seventy']), 'c1', SZ(24, 'c1')) + t.cell(650, 520, 550, 44, '50 - 10 = 40', O(4, '@calculates', 6, ['4@forty']), 'c2', SZ(24, 'c2'));
    s += lv(80, 580, 265, 'Read Committed', O(5, 0, 6, ['5@read'])) + t.cell(365, 580, 265, 42, '40 stays, no error', O(5, '@forty', 6, ['5@error']), 'bad', SZ(22, 'bad')) + t.cell(650, 580, 550, 42, 'a lost change: the 20 dollars', O(5, '@twenty', 6, ['5@lost']), 'bad', SZ(23, 'bad'));
    s += con(1, T1, rr, 70, 0, 6, '@read', 6, '@second', O(6, 0), [[Q.commit, O(6, '@second')]]) + t.con(2, 236, 8, T2, [[rr, O(6, 0)], [Q.selM, O(6, '@read')], [t.val(50), O(6, L(6, '@read', 250)), 'g'], [t.upd('40', 'main'), O(6, '@second')], [err, O(6, '@error'), 'r']], O(6, 0, 0, ['6@second']), 26);
    s += lv(80, 520, 550, 'Repeatable Read', O(6, 0, 0, ['6@repeatable'])) + t.cell(650, 520, 550, 42, 'this row changed after your snapshot', O(6, '@changed', 0, ['6@changed']), 'warn', SZ(22, 'warn')) + t.cell(80, 580, 550, 42, '70 stays: nothing is lost', O(6, '@error', 0, []), 'ok', SZ(23, 'ok')) + t.cell(650, 580, 550, 42, 'begin again: read 70, write 60', O(6, L(6, '@snapshot', 300)), '', SZ(23));
    return { s: s, dy: 0 };
  };

  var cardG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect width="120" height="76" rx="9" fill="#3E5A8F" stroke="#24345A" stroke-width="1.600"/><rect x="12" y="16" width="22" height="17" rx="3.500" fill="#E9CF7E" stroke="#A3803F" stroke-width="1.200"/><path d="M12,56 h60" stroke="#9FB4DA" stroke-width="4" stroke-linecap="round" stroke-dasharray="11 6"/></g>'; };
  var rule = function (x, y, w, o) { return part(t.hl(x, y, w, 50) + t.box(x, y, w, 50, 'blue', 10) + text(x + w / 2, y + 33, 'both accounts together: 50 or more', { a: 'middle', s: 'font-size:24px;font-weight:650' }), KP(o)); };
  S[18] = function () {
    var s = '', RR = 'BEGIN ISOLATION LEVEL REPEATABLE READ;', T1 = 'payment one, shortened', T2 = 'payment two, shortened';
    s += t.st(O(0, 0), ['1@row'], []) + t.bal('main', 50, O(0, 0, '6@commit')) + t.bal('savings', 50, O(0, 0, '6@commit')) + t.bal('main', 10, O(6, '@commit')) + t.bal('savings', 10, O(6, '@commit')) + t.sumR('100', O(0, 0, '6@commit')) + t.sumR('20', O(6, '@commit', '7@only')) + t.sumR('20', O(7, '@only'), 'bad');
    s += lv(80, 236, 550, 'Repeatable Read', O(1, 0, 3, ['1@repeatable'])) + t.cell(80, 298, 550, 54, 'protects one row', O(1, '@protects', 3, ['1@single']), 'ok') + t.cell(650, 236, 550, 116, 'some rules need more than one row', O(1, '@rules', 3, ['1@more']), 'warn');
    s += p(cardG(80, 384, 2.1) + text(284, 424, 'Ivy', { s: 'font-size:24px;font-weight:650;fill:#fff' }).replace('<text', '<text class="own"'), O(2, '@card', 3)) + part(t.hl(370, 384, 830, 160) + t.box(370, 384, 830, 160, 'blue', 12) + text(785, 444, 'the rule of the card', SM(24)) + text(785, 496, 'both accounts together: 50 dollars or more', SM(30)), KP(O(2, '@rule', 3, ['2@together'])));
    k.dir = ''; var con = function (side, title, n, u, c) { return t.con(side, 236, 7, title, [[RR, O(3, side === 1 ? 0 : 200)], [Q.sum, O(3, '@adds')], [[' 100'], O(3, '@hundred', 0, ['3@hundred']), 'g'], [t.upd('- 40', n), O(5, u)], [Q.commit, O(6, '@commit', 0, [])], [['COMMIT'], O(6, L(6, '@commit', 300)), 'g']], O(3, 0, 0, side === 1 ? ['5@one'] : ['5@two']), 26); };
    s += con(1, T1, 'main', '@takes', 0) + con(2, T2, 'savings', '@payment#2', 0) + t.pen('main', 10, O(5, '@main', '6@commit')) + t.pen('savings', 10, O(5, '@savings', '6@commit'));
    s += [80, 650].map(function (x, i) { return t.cell(x, 496, 340, 44, '100 - 40 = 60', O(4, L(4, '@minus', i * 200), 0, ['4@sixty']), i ? 'c2' : 'c1', SZ(24, i ? 'c2' : 'c1')) + t.cell(x + 356, 496, 194, 44, 'allowed', O(4, '@allowed', 0, ['4@allowed']), 'ok', SZ(23, 'ok')); }).join('');
    s += rule(80, 556, 550, O(3, 0, 0, ['7@rule'])) + t.cell(650, 556, 550, 50, 'no row has two writers', O(6, '@no', '7@only', ['6@writers']), '') + t.cell(650, 556, 550, 50, '10 + 10 = 20: the rule is broken', O(7, '@only', 0, ['7@break']), 'bad');
    return { s: s, dy: 0 };
  };

  S[19] = function () {
    var s = '', SR = 'BEGIN ISOLATION LEVEL SERIALIZABLE;', T1 = 'payment one, shortened', T2 = 'payment two, shortened', cy = [552, 602];
    k.LINES[SR] = t.sql(SR);
    s += t.st(O(0, 0), [], []) + t.bal('main', 50, O(0, 0, '3@commits')) + t.bal('savings', 50, O(0, 0)) + t.bal('main', 10, O(3, '@commits')) + t.sumR('100', O(0, 0, '3@commits')) + t.sumR('60', O(3, '@commits'), 'ok') + t.pen('main', 10, O(3, '@write', '3@commits')) + t.pen('savings', 10, O(3, '@write', '4@error'));
    // the idea: one after the other
    s += lv(80, 236, 1120, 'Serializable: the strongest level', O(1, '@name', 3, ['1@serializable']), 'blue') + t.sheet(80, 296, 1120, 330, O(2, 0, 3)) + t.tx(104, 336, 'as if they ran one after the other', O(2, 0, 3, ['2@result']), B);
    s += [['payment one', '100 - 40 = 60', 'allowed', 'c1', 'ok', '@one'], ['payment two', '60 - 40 = 20', 'not allowed', 'c2', 'warn', '@after']].map(function (q, i) { var x = 104 + i * 548, o = O(2, L(2, q[5], i * 300), 3); return t.cell(x, 366, 502, 60, q[0], o, q[3], SZ(26, q[3])) + t.cell(x, 444, 502, 60, q[1], o, '', SZ(26)) + t.cell(x, 522, 502, 60, q[2], o, q[4], SZ(24, q[4])); }).join('') + t.arrow('M612,396 H640', 646, 396, 'r', O(2, '@after', 3));
    k.dir = ''; var rows = function (n, nm) { return [[SR, O(3, nm === 2 ? 200 : 0)], [Q.sum, O(3, '@read')], [[' 100'], O(3, '@hundred', 0, ['3@hundred']), 'g'], [t.upd('- 40', n), O(3, '@write')]]; };
    s += t.con(1, 236, 9, T1, rows('main', 1).concat([[Q.commit, O(3, '@commits', 0, ['3@commits'])], [['COMMIT'], O(3, L(3, '@commits', 250)), 'g']]), O(3, 0), 25);
    s += t.con(2, 236, 9, T2, rows('savings', 2).concat([[Q.commit, O(4, '@commit', 0, ['4@commit'])], [['ERROR:  could not serialize access due', 'to read/write dependencies among', 'transactions'], O(4, '@error'), 'r']]), O(3, 0, 6, ['4@payment']), 25);
    s += t.cell(650, 544, 550, 54, 'the error with the number 40001', O(4, '@number', 5, ['4@40001']), 'warn') + t.cell(80, 544, 550, 54, 'payment one is saved', O(3, '@commits', 5), 'ok');
    // who read what the other one changed
    var A = [['one: read savings', 'two: read main'], ['one: changed main', 'two: changed savings']];
    A.forEach(function (r, i) { s += t.cell(80, cy[i], 330, 42, r[0], O(5, i ? '@changed' : '@read', 6), 'c1', SZ(22, 'c1')) + t.cell(870, cy[i], 330, 42, r[1], O(5, i ? '@changed' : '@read', 6), 'c2', SZ(22, 'c2')); });
    s += t.arrow('M862,' + (cy[0] + 21) + ' L426,' + (cy[1] + 21), 420, cy[1] + 21, 'l', O(5, '@other', 6), '#B4553F') + t.arrow('M418,' + (cy[0] + 21) + ' L854,' + (cy[1] + 21), 860, cy[1] + 21, 'r', O(5, '@other', 6), '#B4553F') + t.cell(520, 538, 240, 34, 'no order fits', O(5, '@no', 6, ['5@order']), 'bad', SZ(21, 'bad'));
    s += t.con(2, 236, 9, 'payment two again, shortened', [[SR, O(6, '@begins', 0, ['6@begins'])], [Q.sum, O(6, '@reads')], [['  60'], O(6, '@sixty', 0, ['6@sixty']), 'g'], [['ROLLBACK;'], O(6, '@not')]], O(6, 0, 0, ['6@payment']), 25);
    s += t.cell(650, 552, 550, 50, '60 - 40 = 20: not allowed', O(6, '@minus', 0, ['6@twenty']), 'ok') + t.cell(80, 552, 550, 50, 'the rule holds: 10 + 50 = 60', O(6, '@not', 0, []), 'ok');
    return { s: s, dy: 0 };
  };

  S[20] = function () {
    var s = '', X = [80, 556, 774, 992], CW = 208, HY = 104, y = function (i) { return 160 + i * 87; }, c = function (i, j, v, o, kind, now) { return t.cell(X[j], y(i), CW, 74, v, Object.assign(o, { now: now || [] }), kind, SZ(22, kind)); }, r = function (i, s1, o) { return t.cell(80, y(i), 460, 74, s1, o, '', SZ(22.5)); };
    s += t.cell(80, HY, 460, 46, 'the tests of Grace', O(1, 0, 6, ['1@table']), '') + t.cell(80, HY, 460, 46, 'PostgreSQL 18, measured', O(6, 0, 0, ['6@postgresql']), 'blue') + ['Read Committed', 'Repeatable Read', 'Serializable'].map(function (q, j) { return t.cell(X[j + 1], HY, CW, 46, q, O(1, L(1, '@tests', j * 160 - 200)), 'blue', SZ(22, 'blue')); }).join('');
    for (var i = 0; i < 4; i++) for (var j = 0; j < 4; j++) s += p(t.box(X[j], y(i), j ? CW : 460, 74, 'off', 9), O(1, '@table', ['2@level', '3@read', '4@read', '5@two'][i]));
    s += r(0, 'sees changes before COMMIT', O(2, '@level')) + [1, 2, 3].map(function (j) { return c(0, j, 'no', O(2, L(2, '@shows', j * 130)), 'ok'); }).join('');
    s += r(1, 'a later query sees something new', O(3, '@read')) + c(1, 1, 'yes', O(3, '@new'), 'warn', ['3@rows']) + c(1, 2, 'no', O(3, '@two'), 'ok') + c(1, 3, 'no', O(3, L(3, '@two', 200)), 'ok');
    s += r(2, 'a change gets lost', O(4, '@read')) + c(2, 1, 'yes', O(4, '@loses'), 'bad', ['4@change']) + c(2, 2, 'no: 40001', O(4, '@two'), 'ok') + c(2, 3, 'no: 40001', O(4, L(4, '@two', 200)), 'ok');
    s += r(3, 'two payments break a rule', O(5, 0)) + c(3, 1, 'yes', O(5, '@rule'), 'bad') + c(3, 2, 'yes', O(5, L(5, '@rule', 200)), 'bad') + c(3, 3, 'no: 40001', O(5, '@serializable'), 'ok', ['5@serializable']);
    s += t.sheet(80, 512, 1120, 124, O(6, '@other', 0, ['6@other'])) + t.tx(104, 546, 'the same name, another database', O(6, '@databases'), B) + p(k.known('mysql', 130, 596, 50) + text(168, 604, 'MySQL', { s: 'font-size:26px;font-weight:650' }), O(7, '@mysql')) + t.cell(290, 568, 230, 54, 'Repeatable Read', O(6, '@same', 0, ['6@same', '7@repeatable']), 'blue', SZ(22, 'blue')) + t.two(540, 558, 300, 68, 'main: 50, then 70, then 40', 'no error', O(7, '@lost', 0, ['7@error']), '', [21, 22]) + t.cell(860, 568, 316, 54, 'a change gets lost: yes', O(7, '@lost', 0, ['7@lost']), 'bad', SZ(22, 'bad')) + t.tx(1176, 546, 'from the tests of Hermitage', O(7, '@mysql'), { a: 'end', s: 'font-size:20.5px;fill:#4A5670' });
    return { s: s, dy: 0 };
  };

  S[21] = function () {
    var s = '', T = [['for (number in 1..5) {', 2, '@loop'], ['  try {', 2, '@loop'], ['    val answer = work()  // from BEGIN', 2, '@begins'], ['    db.commit()', 2, '@begins'], ['    return answer', 2, '@begins'], ['  } catch (e: SQLException) {', 2, '@again'], ['    db.rollback()', 2, '@again'], ['    if (e.sqlState != "40001" || number == 5)', 4, '@five'], ['      throw e', 4, '@stops'], ['    Thread.sleep(Random.nextLong(10L * number))', 3, '@waits'], ['  }', 2, '@loop'], ['}', 2, '@loop']], now = { 0: ['4@five'], 2: ['2@begins'], 6: [], 7: ['4@stops'], 9: ['3@random'] };
    s += t.sheet(80, 104, 1120, 380, O(1, 0, 2)) + t.cell(104, 128, 1072, 64, 'error 40001', O(1, '@error', 2, ['1@error']), 'warn', { nf: 1, s: 'font-size:30px;font-weight:700;fill:#6B5417' }) + [['no fault in your program', '@fault'], ['nothing was saved', '@nothing'], ['please try again', '@please']].map(function (q, i) { return t.cell(104, 214 + i * 84, 1072, 64, q[0], O(1, q[1], 2, ['1' + q[1]]), i === 2 ? 'blue' : '', SZ(26)); }).join('');
    s += t.ed(80, 104, 690, 'the loop, shortened', T.map(function (q, i) { return [q[0], O(q[1], q[2], 0, now[i] || [])]; }), O(2, 0, 0, ['2@loop']), 24);
    s += t.cell(790, 104, 410, 48, 'again from BEGIN', O(2, '@begin', 0, ['2@begin']), 'blue') + t.cell(790, 162, 410, 48, 'because all numbers are old', O(2, '@because'), '', SZ(23));
    s += p(t.stcG(820, 240, 21, 12, 2) + text(856, 249, 'wait: 3 ms, 17 ms, 8 ms ...', SZ(23)), O(3, '@random')) + t.cell(790, 272, 410, 46, 'two programs meet less often', O(3, '@meet', 0, ['3@less']), 'ok', SZ(23, 'ok'));
    s += part(t.hl(790, 332, 410, 120) + '<rect class="sheet" x="790" y="332" width="410" height="120" rx="14"/>' + t.phG(826, 392, 1.3, '') + text(866, 370, 'after try 5: stop', B) + text(866, 402, 'not done, nothing was taken', { s: 'font-size:21px;font-weight:650' }), KP(O(4, '@stops', 0, ['4@ivy']))) + t.tx(866, 434, 'and a message to the team', O(4, '@team'), { s: 'font-size:21px;fill:#4A5670' });
    k.dir = ''; s += t.conAt(80, 468, 550, 0, 2, 'a test on a laptop, shortened', [['1,000 customers: 8,000 transactions', O(5, '@test'), 'out'], ['Refused one time or more: 223', O(5, '@customers'), 'out']], O(5, 0), 26) + t.cell(80, 592, 550, 42, 'at most 3 of 100', O(5, '@most', 0, ['5@hundred']), 'ok', SZ(24, 'ok'));
    s += t.conAt(650, 468, 550, 0, 2, 'a test on a laptop, shortened', [['10 customers: 8,000 transactions', O(6, '@ten'), 'out'], ['Refused: 2,025', O(6, '@customers'), 'out']], O(6, 0), 26) + W.cmd(950, 560, 238, 'not done: ' + t.red('40'), O(6, '@fail')) + t.cell(650, 592, 550, 42, 'about 1 of 4', O(6, '@about', 0, ['6@four']), 'warn', SZ(24, 'warn'));
    return { s: s, dy: 0 };
  };
})();
