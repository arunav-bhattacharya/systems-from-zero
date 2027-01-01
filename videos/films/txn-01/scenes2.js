/* Steps 8 to 14: the program dies, one transaction, who takes the minus back, nobody sees half, BEGIN is not enough, one snapshot, one hundred nights. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, CT = t.CT, CI = t.CI;
  var C0 = 'first console: a test, shortened', CN = 'a new first console, shortened';
  // the group of changes at the right: what happened of it
  S[8] = function () {
    var s = '', F = t.flights('s8'), D = L(4, '@kills'), x = 650;
    s += t.st(O(0, 0), ['3@accounts'], ['3@accounts']) + t.bal('main', 50, O(0, 0)) + t.bal('savings', 50, O(0, 0, '4@first')) + t.bal('savings', 30, O(4, '@first')) + t.sumR('100', O(0, 0, '4@first')) + t.sumR('80', O(4, '@first'), '');
    k.dir = ''; s += t.con(1, 236, 4, C0, [[t.upd('- 20', 'savings'), O(4, 0)], [['UPDATE 1'], O(4, '@change'), 'g']], Object.assign(O(1, '@hand', 0, ['1@hand']), { bw: 350 }), 26);
    s += W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(1, '@hand', 4)) + t.kill(80, 236, 550, 166, 'killed', O(4, '@kills'));
    s += t.con(1, 420, 5, CN, [[Q.all, O(4, '@new')], [t.two2(50, 30), O(4, '@fifty', 0, ['4@thirty']), 'g'], [Q.sum, O(5, '@eighty')], [['  80'], O(5, '@right', 0, ['5@right']), 'g']], O(4, '@new', 0, ['4@console']), 25);
    // the two changes
    s += t.sheet(x, 236, 550, 398, O(1, '@database')) + t.tx(x + 24, 274, 'a transfer: two changes for the database', O(1, '@database', 0, ['1@two']), B);
    s += t.chg(x + 24, 296, 502, 76, 'savings - 20', 'savings', O(2, '@savings', 0, ['2@savings', '4@first'])) + t.chg(x + 24, 536, 502, 76, 'main + 20', 'main', O(2, '@main', '5@twenty', ['2@main'])) + t.chg(x + 24, 536, 502, 76, 'main + 20: did not happen', 'main', O(5, '@twenty', 0), 'off');
    s += t.cell(x + 84, 426, 382, 56, 'the program dies here?', O(3, '@dies', '4@kills', ['3@dies']), 'warn') + t.cell(x + 84, 426, 382, 56, 'the program died here', O(4, '@kills'), 'bad');
    s += p('<path class="own" d="M' + (x + 275) + ',376 V418" stroke="#8794AE" stroke-width="3.400" stroke-linecap="round"/><path class="own" d="M' + (x + 275) + ',488 V528" stroke="#8794AE" stroke-width="3.400" stroke-linecap="round" stroke-dasharray="7 7"/>', O(3, '@between'));
    s += t.cell(x + 300, 490, 226, 38, '20 dollars are gone', O(5, '@really', 0, []), 'bad', SZ(21, 'bad')); F.add(5, L(5, '@twenty'), t.coinG(20), 'M' + (x + 48) + ',392 V470 C' + (x + 48) + ',500 ' + (x + 80) + ',508 ' + (x + 120) + ',508', 900); s += p('<g transform="translate(' + (x + 120) + ' 508)">' + t.coinG(20) + '</g>', O(5, L(5, '@twenty', 940)));
    return F.out({ s: s, dy: 0 }, 5);
  };

  S[9] = function () {
    var s = '', F = t.flights('s9'), x = 650, K = L(4, '@kills');
    s += t.st(O(0, 0)) + t.bal('main', 50, O(0, 0, '5@stay')) + t.bal('savings', 30, O(0, 0, '1@puts')) + t.bal('savings', 50, O(1, '@puts', '5@stay')) + t.sumR('80', O(0, 0, '1@puts')) + t.sumR('100', O(1, '@puts'));
    F.add(1, L(1, '@puts', -560), t.coinG(20), 'M1010,213 C940,216 850,214 790,211', 620);
    s += t.pen('savings', 30, O(3, '@twenty', '4@kills+500'));
    k.dir = ''; s += t.con(1, 236, 7, C0, [[Q.begin, O(2, L(2, '@writes', -60), 0, ['2@begin']), 0, { typ: 'ty9a', at: L(2, '@writes', -60) }], [t.upd('- 20', 'savings'), O(3, 0)], [Q.all, O(3, '@console')], [t.two2(50, 30), O(3, '@thirty', 0, ['3@thirty']), 'g']], Object.assign(O(1, 0, 5, ['2@begin', '3@reads']), { bw: 350 }), 26) + t.kill(80, 236, 550, 244, 'killed', O(4, '@kills', 5));
    s += W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(1, 0, 2));
    s += t.con(1, 496, 3, CN, [[Q.all, O(4, '@opens')], [t.two2(50, 50), O(4, '@fifty', 0, ['4@fifty#2']), 'g']], O(4, '@opens', 5, ['4@console']), 26);
    // again, with no crash
    var T = L(5, '@begin', -500); s += t.con(1, 236, 8, C0, [[Q.begin, O(5, '@begin', 0, [])], [t.upd('- 20', 'savings'), O(5, '@both')], [t.upd('+ 20', 'main'), O(5, '@changes')], [Q.commit, O(5, L(5, '@commit', -200), 0, ['5@commit']), 0, { typ: 'ty9b', at: L(5, '@commit', -200) }], [['COMMIT'], O(5, '@stay'), 'g']], O(5, 0, 0, ['5@begin']), 26) + W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(5, 0, '5@begin'));
    s += t.pen('savings', 30, O(5, '@both', '5@stay')) + t.pen('main', 70, O(5, '@changes', '5@stay')) + t.bal('savings', 30, O(5, '@stay')) + t.bal('main', 70, O(5, '@stay'));
    // the group at the right
    s += t.sheet(x, 236, 550, 398, O(1, 0)) + t.tx(x + 24, 274, 'both changes, or none of them', O(1, '@both', '6@transaction', ['1@both', '1@none']), B) + t.tx(x + 24, 274, 'a transaction', O(6, '@transaction'), { s: 'font-size:26px;font-weight:700;fill:#2E5FB4' });
    s += t.brk(x + 30, 318, 540, O(2, '@together', '5@commit'), 0, 1) + t.brk(x + 30, 318, 540, O(5, '@commit')) + t.cell(x + 54, 298, 200, 42, 'BEGIN', O(2, '@begin', 0, ['2@begin']), 'blue', { c: 'mono', s: 'font-size:22px;font-weight:600;fill:#22304F' });
    s += t.chg(x + 54, 352, 472, 74, 'savings - 20', 'savings', O(1, 0, 0, ['3@takes'])) + t.chg(x + 54, 440, 472, 74, 'main + 20', 'main', O(1, '@changes'));
    s += t.cell(x + 54, 526, 200, 42, 'COMMIT', O(5, '@commit', 0, ['5@commit']), 'blue', { c: 'mono', s: 'font-size:22px;font-weight:600;fill:#22304F' });
    s += t.cell(x + 274, 298, 252, 42, 'together from here', O(2, '@here', 0, []), '', SZ(21)) + t.cell(x + 54, 582, 472, 42, 'no COMMIT: none of them', O(4, '@fifty', 5, ['4@fifty#2']), 'ok', SZ(22, 'ok')) + t.cell(x + 274, 526, 252, 42, 'both stay', O(5, '@now', 0, []), 'ok', SZ(22, 'ok')) + t.cell(x + 54, 582, 472, 42, 'atomic: all or nothing', O(6, '@atomic', 0, ['6@atomic']), 'blue', SZ(23, 'blue'));
    return k.typed(F.out({ s: s, dy: 0 }, 6), 6);
  };

  // the database, its log, and the program at the other end of the line
  var lg = function (x, y, w, s, kind, o) { var c = { off: ['#F6F8FC', '#B4C0D6', '#7C89A3'], '': ['#E6EAF1', '#A3AEC2', '#4A5670'], blue: ['#BCD0F4', '#5B88CF', '#1D3566'], ok: t.C.ok, none: ['#fff', '#B4553F', '#8E4636'] }[kind]; return part(t.hl(x, y, w, 44) + '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="44" rx="6" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.800"' + (kind === 'none' || kind === 'off' ? ' stroke-dasharray="7 6"' : '') + '/>' + text(x + w / 2, y + 29.5, s, { a: 'middle', s: 'font-size:21px;font-weight:650;fill:' + c[2] }), KP(t.now0(o))); };
  var brk10 = function (o) { return p('<path class="own" d="M426,319 H506 M564,319 H644" stroke="#C07F6E" stroke-width="4" stroke-linecap="round"/><path class="own" d="M510,309 l10,20 M560,309 l-10,20" stroke="#C07F6E" stroke-width="4" stroke-linecap="round"/>', o); };
  S[10] = function () {
    var s = '', F = t.flights('s10'), y = 244, prog = function (o, kind) { return part(t.hl(80, y, 340, 150) + (kind === 'off' ? t.box(80, y, 340, 150, 'off', 14) : '<rect class="sheet" x="80" y="' + y + '" width="340" height="150" rx="14"/>') + '<g' + (kind === 'off' ? ' opacity=".5"' : '') + '>' + t.pg(116, y + 34, 1.3) + '</g>' + text(146, y + 42, 'the program', { s: 'font-size:23px;font-weight:650' + (kind === 'off' ? ';fill:#7C89A3' : '') }), KP(t.now0(o))); };
    s += t.st(O(0, 0), [], ['2@change']) + t.bal('main', 50, O(0, 0, '5@works')) + t.bal('savings', 50, O(0, 0, '5@works')) + t.bal('main', 70, O(5, '@works')) + t.bal('savings', 30, O(5, '@works')) + t.sumR('100', O(0, 0)) + t.pen('savings', 30, O(0, 0, '2@away')) + t.pen('savings', 30, O(3, '@database', '4@count'));
    s += prog(O(0, 0, '3@database', ['1@program']), 'off') + t.cell(104, y + 74, 292, 50, 'dead: it did nothing', O(1, '@dead', '3@database'), 'off', SZ(22, 'off')) + prog(O(3, '@database', 0, ['5@program'])) + t.cell(104, y + 74, 292, 50, 'BEGIN, savings - 20', O(3, '@database', '3@kills'), 'blue', SZ(22, 'blue')) + t.cell(104, y + 74, 292, 50, 'the line is broken', O(3, '@kills', 5), 'warn', SZ(22, 'warn')) + t.cell(104, y + 74, 292, 50, 'COMMIT: yes or no?', O(5, '@know', 0, ['5@know']), 'warn', SZ(22, 'warn')) + t.cell(104, y + 74, 292, 50, 'waits for the answer', O(5, 0, '5@know'), '', SZ(22));
    s += t.srvAt(650, y, 550, 150, 'the database', O(0, 0, 0, ['2@database', '3@database'])) + part(t.srvAt(650, y, 550, 150, 'the database', O(3, '@kills', '3@starts'), 'bad') + t.killG(650, y, 550, 150, 'the computer is dead'), KP(O(3, '@kills', '3@starts')));
    s += t.cell(674, y + 74, 502, 50, 'who took the minus back?', O(1, 0, 2, ['1@who']), 'blue') + t.cell(674, y + 74, 502, 50, 'no COMMIT came: throw it away', O(2, '@commit', 3, ['2@threw']), 'ok') + t.cell(674, y + 74, 502, 50, 'in the middle: no COMMIT yet', O(3, '@database', '3@kills'), 'blue') + t.cell(674, y + 74, 502, 50, 'starts again, and reads its log', O(3, '@starts', 5, ['3@starts']), 'blue') + t.cell(674, y + 74, 502, 50, 'COMMIT works', O(5, '@commit', 0, ['5@works']), 'ok');
    s += t.line('M426,' + (y + 75) + ' H644', O(0, 0, '2@ended'), '#8794AE', 4) + p('<path class="own" d="M426,' + (y + 75) + ' H506 M564,' + (y + 75) + ' H644" stroke="#C07F6E" stroke-width="4" stroke-linecap="round"/><path class="own" d="M510,' + (y + 65) + ' l10,20 M560,' + (y + 65) + ' l-10,20" stroke="#C07F6E" stroke-width="4" stroke-linecap="round"/>', O(2, '@ended', '3@database')).concat(brk10(O(3, '@kills', 5)), brk10(O(5, '@lost'))) + t.lbl(535, y + 116, 'ended', O(2, '@ended', '3@database'), 'bad') + t.line('M426,' + (y + 75) + ' H644', O(3, '@database', '3@kills'), '#8794AE', 4) + t.line('M426,' + (y + 75) + ' H644', O(5, 0, '5@lost'), '#8794AE', 4);
    // the dead console of the step before
    k.dir = ''; s += t.con(1, 412, 7, C0, [[Q.begin, O(0, 0)], [t.upd('- 20', 'savings'), O(0, 0)], [Q.all, O(0, 0)], [t.two2(50, 30), O(0, 0), 'g']], O(0, 0, '3@database'), 23) + t.kill(80, 412, 550, 223, 'killed', O(0, 0, '3@database')) + t.cell(650, 412, 550, 60, 'the minus is gone: 50 and 50', O(2, '@threw', '3@database', ['2@away']), 'ok');
    // the log
    s += t.sheet(650, 412, 550, 130, O(3, '@log', 0, ['4@log'])) + p(k.known('log', 690, 442, 34) + text(718, 450, 'the log: all changes, on its disk', SZ(22)), O(3, '@log'));
    s += lg(674, 478, 240, 'savings - 20', '', O(4, '@changes', '4@count')) + lg(674, 478, 240, 'savings - 20', 'off', O(4, '@count', 5)) + lg(934, 478, 242, 'no COMMIT', 'none', O(4, '@no', 5, ['4@commit'])) + lg(674, 478, 160, 'savings - 20', 'blue', O(5, '@commit')) + lg(845, 478, 160, 'main + 20', 'blue', O(5, '@commit')) + lg(1016, 478, 160, 'COMMIT', 'ok', O(5, '@commit'));
    k.dir = ''; s += t.conAt(80, 412, 550, 0, 4, 'the database starts again, shortened', [[['LOG:  database system was not properly', '      shut down; automatic recovery in', '      progress'], O(3, '@starts'), 'out'], [['LOG:  redo done'], O(4, '@list'), 'g']], O(3, '@starts', 5, ['3@starts']), 26);
    s += t.cell(650, 560, 550, 64, 'a change with no COMMIT does not count', O(4, '@not', 5, ['4@count']), 'ok', SZ(23, 'ok')) + t.cell(80, 244 - 40 + 0, 0.1, 0.1, '', O(9)).replace(/^[\s\S]*$/, '');
    // the lost answer
    var let10 = function (lost) { return '<g class="own"><rect x="-80" y="-20" width="160" height="40" rx="6" fill="' + (lost ? '#F6F8FC' : '#fff') + '" stroke="' + (lost ? '#9AA7BF' : '#3F8F5F') + '" stroke-width="2"' + (lost ? ' stroke-dasharray="7 6"' : '') + '/></g><text class="own" y="7" text-anchor="middle" style="font-size:20.5px;font-weight:650;fill:' + (lost ? '#7C89A3' : '#1F5F40') + '">answer: saved</text>'; };
    F.add(5, L(5, '@answer', -60), let10(0), 'M566,319 H535 V440', 1000);
    s += p('<g transform="translate(535 440)">' + let10(1) + '</g>', O(5, L(5, '@answer', 960))) + t.cell(80, 412, 340, 56, 'the answer gets lost', O(5, '@gets', 0, ['5@lost']), 'bad', SZ(23, 'bad'));
    s += t.cell(80, 490, 340, 64, 'transfer number 311', O(6, '@number', 0, ['6@number']), 'blue', { nf: 1, s: 'font-size:27px;font-weight:650;fill:#22304F' }) + t.cell(440, 490, 190, 64, 'a key', O(6, '@key', 0, ['6@key']), 'blue') + t.cell(80, 570, 550, 54, 'the next try has the same number', O(6, '@key'), '') + t.cell(650, 570, 550, 54, 'another video shows the key', O(6, '@another', 0, ['6@video']), '');
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[11] = function () {
    var s = '', CO = 'first console: another program, shortened';
    s += t.st(O(0, 0), ['1@accounts'], ['1@accounts']) + t.bal('main', 70, O(0, 0, '1@fifty')) + t.bal('savings', 30, O(0, 0, '1@fifty')) + t.bal('main', 50, O(1, '@fifty', '4@commit')) + t.bal('savings', 50, O(1, '@fifty', '4@commit')) + t.bal('main', 70, O(4, '@commit')) + t.bal('savings', 30, O(4, '@commit')) + t.sumR('100', O(0, 0));
    s += t.pen('savings', 30, O(1, '@takes', '4@commit')) + t.pen('main', 70, O(3, '@adds', '4@commit'));
    k.dir = ''; s += t.con(2, 236, 9, CI, [[Q.begin, O(1, '@begin', 0, ['1@begin'])], [t.upd('- 20', 'savings'), O(1, '@takes')], [t.upd('+ 20', 'main'), O(3, '@adds')], [Q.commit, O(4, 0, 0, ['4@commit'])], [['COMMIT'], O(4, '@commit'), 'g']], O(0, 0, 0, ['1@second', '3@second']), 26);
    s += t.con(1, 236, 9, CO, [[Q.all, O(2, '@console')], [t.two2(50, 50), O(2, '@fifty', 0, ['2@fifty']), 'g'], [Q.all, O(3, '@first')], [t.two2(50, 50), O(3, '@fifty', 0, ['3@fifty']), 'g'], [Q.all, O(4, '@sees')], [t.two2(70, 30), O(4, '@seventy', 0, ['4@both']), 'g']], O(0, 0, 0, ['2@first', '3@first', '4@sees']), 26);
    s += W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(0, 0, 2)) + W.cmd(662, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(0, 0, '1@begin'));
    s += t.cell(80, 544, 550, 34, 'never before COMMIT', O(5, '@never', 0, ['5@never']), 'ok', SZ(21, 'ok')) + t.cell(650, 544, 550, 34, 'each move is complete, or not there', O(5, '@half', 0, ['5@half']), 'ok', SZ(21, 'ok'));
    s += t.tl(619, [[2, '- 20', O(1, '@takes')], [1, 'sees 50, 50', O(2, '@fifty')], [2, '+ 20', O(3, '@adds')], [1, 'sees 50, 50', O(3, '@fifty')], [2, 'COMMIT', O(4, '@commit')], [1, 'sees 70, 30', O(4, '@seventy')]], O(1, '@begin'));
    return { s: s, dy: 0 };
  };

  var PAP = [80, 496, 550, 42];
  S[12] = function () {
    var s = '', F = t.flights('s12'), GR = { c: 'k' };
    // the code: left the report, right the planned transfers
    s += t.ed(650, 104, 550, 'the planned transfers, shortened', [['BEGIN', O(1, 0)], ['  savings - 20', O(1, 0)], ['  main + 20', O(1, 0)], ['COMMIT', O(1, 0)]], O(1, 0, 3, ['1@planned']), 40, 5).replace(/<\/?x>/g, '') + t.cell(650, 388, 550, 58, 'already a transaction', O(1, '@transactions', 3, ['1@transactions']), 'ok') + t.cell(650, 460, 550, 58, 'not the fault', O(1, '@not', 3, ['1@fault']), 'ok') + t.brk(700 - 30, 176, 334, O(9), 0).replace(/^[\s\S]*$/, '');
    s += t.ed(80, 104, 550, 'the report, shortened', [['BEGIN', O(2, '@puts', 3), 'add'], ['  for each account:', O(1, 0, 3)], ['    SELECT balance', O(1, 0, 3)], ['  add up the balances', O(1, 0, 3)], ['COMMIT', O(2, '@transaction', 3), 'add']], O(1, 0, 3, ['2@report']), 40);
    s += t.cell(80, 388, 550, 58, 'no BEGIN', O(2, '@no', '2@puts', ['2@begin']), 'bad') + t.cell(80, 388, 550, 58, 'now a transaction too', O(2, '@puts', 3, ['2@transaction']), 'blue') + t.two(80, 460, 550, 70, 'the first change is no help:', 'the sum is still wrong?', O(9), '').replace(/^[\s\S]*$/, '') + t.cell(80, 460, 550, 58, 'is this enough?', O(2, '@too', 3), '');
    s = s.replace(/O\(1, 0\)/g, '');
    // by hand
    s += t.st(O(3, 0), ['3@both'], ['3@both']) + t.bal('main', 50, O(3, 0, '3@commits')) + t.bal('savings', 50, O(3, 0, '3@commits')) + t.bal('main', 70, O(3, '@commits')) + t.bal('savings', 30, O(3, '@commits')) + t.sumR('100', O(3, 0));
    t.coin(F, 3, L(3, '@commits', -500), 'sm', 640);
    k.dir = ''; s += t.con(1, 236, 7, CT, [[Q.begin, O(3, '@tries', 0, ['5@transaction'])], [Q.selM, O(3, '@hand')], [t.val(50), O(3, '@fifty#2', 0, ['3@fifty#2']), 'g'], [Q.selS, O(4, 0)], [t.val(30), O(4, '@thirty', 0, ['4@thirty']), 'g']], Object.assign(O(3, 0, 0, ['3@main', '4@report']), { bw: 322 }), 26);
    s += t.con(2, 236, 7, CI, [[Q.begin, O(3, '@then')], [t.upd('- 20', 'savings'), O(3, L(3, '@then', 250))], [t.upd('+ 20', 'main'), O(3, L(3, '@then', 500))], [Q.commit, O(3, '@commits', 0, [])]], O(3, 0, 0, ['3@transfer']), 26);
    s += t.cell(80, 496, 550, 42, '50 + 30 = 80', O(4, '@eighty', 0, ['4@eighty']), 'bad', SZ(26, 'bad')) + t.cell(650, 496, 550, 42, 'why? the report has its BEGIN', O(4, '@why', '7@normal', ['4@why']), 'warn', SZ(22, 'warn'));
    // one photo for each query
    s += t.snap(436, 306, 50, 50, O(5, '@query', 0, ['5@query', '6@photo']), '', .87) + t.snap(436, 391, 70, 30, O(5, L(5, '@query', 500), 0, ['5@query', '6@photo']), '', .87);
    s += t.cell(650, 552, 265, 36, 'a snapshot: one photo', O(6, '@snapshot', '7@normal', ['6@snapshot']), 'blue', SZ(21, 'blue')) + t.cell(935, 552, 265, 36, 'all rows, one moment', O(6, '@rows', '7@normal', ['6@moment']), 'blue', SZ(21, 'blue')) + t.cell(80, 549, 550, 33, 'a new photo for each query', O(5, '@new', 0, ['5@new', '7@new']), 'blue', SZ(21, 'blue'));
    s += t.conAt(650, 494, 550, 1, 1, 'first console, shortened', [[['SHOW transaction_isolation;'], O(7, '@normal')]], O(7, '@normal'), 24) + p('<text class="mono" x="1012" y="567" style="font-size:20px;fill:#9FE0B4">read committed</text>', O(7, '@name'));
    s += t.tl(615, [[1, 'read main: 50', O(3, '@fifty#2')], [2, 'the transfer, COMMIT', O(3, '@commits')], [1, 'read savings: 30', O(4, '@thirty')]], O(3, '@main'));
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[13] = function () {
    var s = '', F = t.flights('s13'), RR = 'BEGIN ISOLATION LEVEL REPEATABLE READ;';
    k.LINES[RR] = t.sql(RR);
    s += t.st(O(0, 0), ['3@accounts'], ['3@accounts']) + t.bal('main', 70, O(0, 0, '3@fifty')) + t.bal('savings', 30, O(0, 0, '3@fifty')) + t.bal('main', 50, O(3, '@fifty', '4@commits')) + t.bal('savings', 50, O(3, '@fifty', '4@commits')) + t.bal('main', 70, O(4, '@commits')) + t.bal('savings', 30, O(4, '@commits')) + t.sumR('100', O(0, 0));
    k.dir = ''; s += t.con(1, 236, 8, CT, [[RR, O(1, L(1, '@writes', -200), 0, ['3@level']), 0, { typ: 'ty13', at: L(1, '@writes', -200) }], [Q.selM, { on: 3, wait: '@reads', bw: 310 }], [t.val(50), Object.assign(O(3, '@fifty#2', 0, ['3@fifty#2', '5@fifty']), { bw: 310 }), 'g'], [Q.selS, { on: 4, wait: '@reads', bw: 310 }], [t.val(50), Object.assign(O(4, '@fifty', 0, ['4@fifty', '5@fifty']), { bw: 310 }), 'g'], [Q.commit, O(5, '@sum')]], O(0, 0, 0, ['1@begin', '3@first', '4@first']), 26) + W.cmd(92, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(0, 0, '1@writes'));
    s += t.cell(650, 236, 550, 60, 'one snapshot for all queries', O(1, '@one', 3, ['1@one']), 'blue') + t.duo(650, 316, 550, 'isolation level', 'what may it see from the work of others?', O(2, 0, 3, ['2@level']), '#3F7BD8') + [['not all', 'Read Committed: a new photo each time'], ['', 'Repeatable Read: one photo for all']].map(function (q, i) { return t.cell(650, 430 + i * 62, 550, 48, q[1], O(2, i ? '@others' : '@much', 3), i ? 'blue' : '', SZ(22, i ? 'blue' : '')); }).join('');
    s += t.con(2, 236, 8, CI, [[Q.begin, O(4, 0)], [t.upd('- 20', 'savings'), O(4, L(4, '@transfer', -100))], [t.upd('+ 20', 'main'), O(4, L(4, '@transfer', 250))], [Q.commit, O(4, '@commits', 0, [])]], O(3, 0, 0, ['4@transfer']), 26) + W.cmd(662, 302, 526, '<tspan fill="#3CCFE0">fernpay=#</tspan>', O(3, 0, 4));
    t.coin(F, 4, L(4, '@commits', -500), 'sm', 640);
    // the photo stays
    s += t.cam(590, 446, .8, O(3, '@fifty#2'), 1) + t.snap(414, 328, 50, 50, O(3, '@fifty#2', 0, ['4@reads', '6@snapshot']), 'blue') + p('<path class="own" d="M412,434 C434,444 456,440 470,424" fill="none" stroke="#8FB0EA" stroke-width="3.400" stroke-linecap="round"/><path class="own" d="M458,422 l13,1 l-5,12" fill="none" stroke="#8FB0EA" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>', O(4, L(4, '@still', -100)));
    s += t.cell(80, 518, 550, 48, '50 + 50 = 100', O(5, '@fifty', 0, ['5@hundred']), 'ok', SZ(28, 'ok')) + t.cell(650, 518, 550, 48, 'the report sees its photo, not the transfer', O(4, '@still', 0, []), 'blue', SZ(22, 'blue'));
    s += t.tl(605, [[1, 'BEGIN', O(3, '@level')], [1, 'first query: the photo', O(3, '@fifty#2', 0, ['6@first']), 'blue'], [2, 'the transfer, COMMIT', O(4, '@commits')], [1, 'read savings: 50', O(4, '@fifty')]], O(3, '@level')) + t.cell(960, 584, 240, 42, 'not with BEGIN', O(6, '@not', 0, ['6@begin']), 'warn', SZ(22, 'warn'));
    return k.typed(F.out({ s: s, dy: 0 }, 6), 6);
  };

  // the hundred nights of the log: l too low, h too high, . right
  var N = 'llhl.l.lh.h.h.lllh.h.hlhh..llh.hhlh..hhll.h..lh.hh.lh.hlll....h.ll..hhl.hlllhh...lh.l.l.hlll.l.h..l.';
  if (N.length !== 100 || N.replace(/[^l]/g, '').length !== 33 || N.replace(/[^h]/g, '').length !== 30) throw new Error('the nights are not as in the log: ' + N.length + ' ' + N.replace(/[^l]/g, '').length + ' ' + N.replace(/[^h]/g, '').length);
  S[14] = function () {
    var s = '', i, X = [80, 650], sq = function (x, kinds, fn) { var d = ''; for (var i = 0; i < 100; i++) { var q = fn(N[i]); if (!q) continue; var a = x + 15 + (i % 20) * 26, b = 372 + Math.floor(i / 20) * 26, c = t.C[q]; d += '<rect x="' + a + '" y="' + b + '" width="22" height="22" rx="3" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.200"/>'; if (kinds && N[i] !== '.') d += '<path d="M' + (a + 11) + ',' + (N[i] === 'l' ? b + 5 : b + 17) + ' v' + (N[i] === 'l' ? 12 : -12) + ' m-4,' + (N[i] === 'l' ? -4 : 4) + ' l4,' + (N[i] === 'l' ? 4 : -4) + ' l4,' + (N[i] === 'l' ? -4 : 4) + '" fill="none" stroke="' + c[2] + '" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>'; } return '<g class="own">' + d + '</g>'; };
    k.dir = ''; s += t.two(820, 104, 380, 192, 'each night: two reports', 'at the same time', O(0, 0, 4, ['1@side']), '', [24, 24]) + t.conAt(80, 104, 720, 0, 5, 'one hundred nights, a test on a laptop, shortened', [['night      Read Committed  Repeatable Read', O(0, 0), 'out']].concat([['1                  99,955', '          100,000'], ['2                  99,970', '          100,000'], ['3                 100,010', '          100,000'], ['4                  99,980', '          100,000']].map(function (q, i) { return [q[0].replace(/(\d+,\d+)$/, t.red('$1')) + t.green(q[1]), O(1, L(1, '@two', i * 250)), 'out']; })), O(0, 0, 4, ['1@test']), 26);
    ['Read Committed', 'Repeatable Read'].forEach(function (q, j) { s += t.sheet(X[j], 316, 550, 206, O(1, j ? '@reports' : '@two', 0, [(j + 2) + '@' + (j ? 'repeatable' : 'read')])) + t.tx(X[j] + 20, 354, q, O(1, j ? '@reports' : '@two'), B) + p(sq(X[j], 0, function () { return 'old'; }), O(1, '@hundred', j ? '3@hundred' : '2@sixty')); });
    s += p(sq(80, 0, function (c) { return c === '.' ? 'ok' : 'bad'; }), O(2, '@sixty')) + p(sq(80, 1, function (c) { return c === 'l' ? 'bad' : 0; }), O(2, '@low')) + p(sq(80, 1, function (c) { return c === 'h' ? 'bad' : 0; }), O(2, '@high')) + p(sq(650, 0, function () { return 'ok'; }), O(3, '@hundred'));
    s += t.cell(80, 538, 176, 60, '63 wrong', O(2, '@sixty', 0, []), 'bad') + t.cell(267, 538, 176, 60, '33 too low', O(2, '@low', 0, []), 'bad', SZ(23, 'bad')) + t.cell(454, 538, 176, 60, '30 too high', O(2, '@high', 0, []), 'bad', SZ(23, 'bad')) + t.cell(650, 538, 550, 60, 'all 100 are right', O(3, '@all', 0, ['3@right']), 'ok');
    // the price
    s += t.sheet(80, 104, 550, 196, O(4, 0, 0, ['4@price'])) + t.tx(104, 142, 'the price: old versions of rows', O(4, 0), B);
    s += p(t.box(132, 224, 250, 46, 'off', 8) + text(150, 254, 'savings', SZ(22, 'off')) + text(364, 254, '50', { a: 'end', s: 'font-size:24px;font-weight:650;fill:#7C89A3' }), O(4, '@old#2', 0)) + p(t.box(104, 160, 250, 50, 'sav', 8) + text(122, 193, 'savings', SZ(22, 'sav')) + text(336, 193, '30', { a: 'end', s: 'font-size:25px;font-weight:700;fill:#4A3A66' }), O(4, 0)) + t.lbl(400, 193, 'now', O(4, 0), '', 'start') + t.lbl(400, 254, 'old version', O(4, '@versions'), '', 'start');
    s += p('<g class="own" transform="translate(588 190)"><path d="M14,-50 L-4,20" stroke="#A98D66" stroke-width="6" stroke-linecap="round"/><path d="M-16,18 L8,24 L0,62 L-34,54 Z" fill="#E2CDAE" stroke="#8F7857" stroke-width="1.800" stroke-linejoin="round"/><path d="M-18,34 l-6,22 M-8,36 l-5,22" stroke="#8F7857" stroke-width="1.600"/></g>', O(5, '@clean')) + t.cell(300 + 0, 274 - 0, .1, .1, '', O(9)).replace(/^[\s\S]*$/, '');
    s += t.sheet(650, 104, 550, 196, O(5, 0, 0, ['5@open'])) + t.tx(674, 142, 'the report is open', O(5, 0), B) + t.cell(674, 158, 502, 42, 'nobody can clean them up', O(5, '@nobody', 6, ['5@clean']), 'warn', SZ(22, 'warn'));
    var pile = function (x, n, kind) { var d = ''; for (var i = 0; i < n; i++) d += '<rect x="' + (x + (i % 2 ? 3 : 0)) + '" y="' + (278 - i * 9) + '" width="92" height="7" rx="2" fill="' + t.C[kind][0] + '" stroke="' + t.C[kind][1] + '" stroke-width="1.300"/>'; return '<g class="own">' + d + '</g>'; };
    s += t.cell(674, 236, 130, 44, '4 seconds', O(6, '@four', 0, ['6@seconds']), 'ok', SZ(22, 'ok')) + p(pile(816, 1, 'old'), O(6, '@four')) + t.cell(940, 236, 120, 44, '6 hours', O(6, '@six', 0, ['6@hours']), 'bad', SZ(22, 'bad')) + p(pile(1080, 16, 'bad'), O(6, '@large'));
    return { s: s, dy: 0 };
  };
})();
