/* Steps 2 to 7: both sales are saved, the page calculates, two minutes, two consoles, and the two cashiers with one paper. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, GR = { s: 'font-size:20.5px;fill:#4A5670' };

  S[2] = function () {
    var s = '', F = t.flights('s2'), i;
    s += t.face(124, 190, .84, 'Olivia', O(0, 0, 0, ['1@olivia'])) + t.tx(172, 152, 'Olivia', O(0, 0), { s: 'font-size:24px;font-weight:650' }) + t.tx(172, 182, 'developer', O(1, '@developer'), GR);
    s += t.two(300, 116, 152, 70, 'Greenleaf', 'the app', O(1, '@greenleaf', 0, ['1@greenleaf']), 'rose', [23, 20.5]);
    // what the team makes, before the console comes
    s += t.sheet(80, 236, 1120, 398, O(1, '@team', 2)) + t.tx(104, 278, 'Greenleaf: an app for plant shops', O(1, '@team', 2), SZ(26)) + p(t.tableG(150, 520, 980, 74) + [0, 1, 2, 3, 4].map(function (i) { return t.roseG(260 + i * 190, 520, 1.5); }).join(''), O(1, '@app', 2));
    k.dir = ''; s += t.conAt(80, 236, 580, 0, 11, 'greenleaf, the real database, shortened', [
      [['SELECT seller, pieces, opened::time(0),', '  saved::time(0) FROM sales', '  WHERE plant = 7 ORDER BY saved;'], O(3, 0)], [' seller | pieces |  opened  |  saved', O(3, '@there'), 'out'],
      [' Oskar  |      3 | 10:14:10 | 10:16:10', O(3, '@oskar', 0, ['3@oskar']), 'out'], [' Mila   |      2 | 10:14:40 | 10:16:40', O(3, '@mila', 0, ['3@mila']), 'out'],
      [['SELECT id, name, n FROM plants', '  WHERE id = 7;'], O(5, 0)], [' id | name | n', O(5, '@rose'), 'out'], ['  7 | rose | 8', O(5, '@eight', 0, ['5@eight']), 'out']], O(2, '@opens', 0, ['2@console']), 27) + t.ask(1, 236, O(2, '@opens', 3));
    s += t.cell(80, 612, 580, 30, '', O(9)).replace(/^[\s\S]*$/, '') + t.cell(690, 236, 510, 64, 'a window for commands to the database', O(2, '@window', 3, ['2@commands']), 'blue', SZ(23, 'blue'));
    // the two sales
    s += t.sheet(690, 236, 510, 186, O(3, 0)) + p(k.known('table', 722, 264, 32) + text(748, 272, 'sales', B), O(3, 0));
    [['Oskar', '3 roses', '10:16:10', '@oskar', t.OSKAR], ['Mila', '2 roses', '10:16:40', '@mila', t.MILA]].forEach(function (q, i) { var y = 292 + i * 62; s += part(t.hl(704, y, 482, 54) + t.box(704, y, 482, 54, '', 9) + '<g class="obj">' + k.ink.portrait(736, y + 47, .5, q[4], 1, {}) + '</g>' + text(768, y + 35, q[0], SZ(23)) + text(880, y + 35, q[1], SZ(23)) + text(1172, y + 35, 'saved', { a: 'end', s: 'font-size:22px;font-weight:650;fill:#1F5F40' }), KP(t.now0(O(3, q[3])))); });
    // the plants: one row for each kind
    s += t.sheet(690, 436, 510, 198, O(4, 0)) + p(k.known('table', 722, 464, 32) + text(748, 472, 'plants', B) + text(980, 472, 'n = how many are left', { a: 'start', s: 'font-size:20.5px;fill:#4A5670' }).replace('x="980"', 'x="966"'), O(4, 0));
    [['6', 'plant 6', '904'], ['7', 'rose', '8'], ['12', 'plant 12', '568']].forEach(function (q, i) { var y = 490 + i * 46, r = i === 1; s += part(t.hl(704, y, 482, 38) + t.box(704, y, 482, 38, r ? 'rose' : 'old', 6) + text(722, y + 27, q[0], SZ(22)) + text(790, y + 27, q[1], SZ(22)) + (r ? '' : text(1168, y + 27, q[2], { a: 'end', s: 'font-size:22px;font-weight:650' })), KP(O(4, L(4, '@each', i * 200), 0, r ? ['5@row'] : []))) + (r ? t.tx(1168, y + 27, '8', O(5, '@eight'), { a: 'end', s: 'font-size:24px;font-weight:700' }) : ''); });
    // the card of the rose comes for the first time
    s += t.card(O(5, '@rose', 0, ['5@rose'])) + t.nr(8, O(5, '@eight', 0, ['5@left'])) + t.tx(604, 180, 'left', O(5, '@eight'), SZ(24));
    s += t.cell(828, 112, 178, 42, 'the sales', O(6, '@sales', 0, ['6@sales']), 'ok', SZ(22, 'ok')) + t.cell(1022, 112, 178, 42, 'the number', O(6, '@number', 0, ['6@number']), '', SZ(22)) + t.cell(828, 170, 372, 42, 'who writes this number?', O(6, '@who', 0, ['6@who']), 'warn', SZ(22, 'warn'));
    s += t.wrong(O(6, '@wrong'));
    return { s: s, dy: 0 };
  };

  // the page of a plant on a phone: a window of 262
  var page = function (x, name, face, o, op, now) { return part(t.hl(x, 236, 262, 398) + '<rect class="sheet" x="' + x + '" y="236" width="262" height="398" rx="26"/><path class="own" d="M' + (x + 98) + ',252 h66" stroke="#33405E" stroke-width="7" stroke-linecap="round"/>' + text(x + 22, 290, 'the page: rose', SZ(23)), KP(Object.assign({}, o, { now: now || [] }))) + t.tx(x + 22, 318, op, o, GR); };
  var rowP = function (x, i, a, v, o, kind, now) { return t.cell(x + 16, 332 + i * 50, 230, 42, a + v, Object.assign(o, { now: now || [] }), kind || '', SZ(22, kind || '')); };
  S[3] = function () {
    var s = '', F = t.flights('s3'), a1 = L(3, '@sends', 200), a2 = L(6, '@eight', 150), X1 = 80, X2 = 938, H = 30;
    s += t.oskar(O(0, 0, 0, ['2@oskar'])) + t.mila(O(5, 0, 0, ['5@mila'])) + t.card(O(1, '@page')) + t.nr(10, O(1, '@number', '4@seven')) + t.nr(7, O(4, '@seven', '6@goes')) + t.nr(8, O(6, '@goes')) + t.tx(604, 180, 'left', O(1, '@number'), SZ(24));
    // the code in the middle
    s += t.ed(362, 462, 556, 'the code of the page, shortened', [['val n = load(7)', O(0, 0, 0, ['1@loads', '5@opened'])], ['val sold = typed()', O(0, 0, 0, ['2@types'])], ['val new = n - sold', O(0, 0, 0, ['2@calculates', '6@minus'])], ['save(sold, new)', O(0, 0, 0, ['3@sends', '6@sends'])]], O(0, 0, 0, ['1@code']), 28);
    s += page(X1, 'Oskar', 0, O(1, '@page'), 'opened 10:14:10', ['1@page']) + rowP(X1, 0, 'left: ', '10', O(1, '@ten'), '', ['1@ten']) + rowP(X1, 1, 'sold: ', '3', O(2, '@three'), '', ['2@three', '3@three']) + rowP(X1, 2, '10 - 3 = ', '7', O(2, '@ten', '3@sends-200'), 'blue', ['2@seven']) + rowP(X1, 2, 'new number: ', '7', O(3, '@sends-200'), 'blue', ['3@new']);
    s += page(X2, 'Mila', 0, O(5, '@opened'), 'opened 10:14:40', ['5@opened']) + rowP(X2, 0, 'left: ', '10', O(5, L(5, '@opened', 200)), '', ['5@still']) + rowP(X2, 1, 'sold: ', '2', O(6, 0), '', []) + rowP(X2, 2, '10 - 2 = ', '8', O(6, '@minus', '6@eight-60'), 'blue', ['6@eight']) + rowP(X2, 2, 'new number: ', '8', O(6, '@eight-60'), 'blue', []);
    [[X1, 3, '@saves', '10:16:10'], [X2, 6, a2, '10:16:40']].forEach(function (q) { var o1 = O(q[1] === 3 ? 2 : 6, q[1] === 3 ? '@seven' : 0), y = 500; s += part(t.hl(q[0] + 16, y, 230, 46) + '<rect class="own" x="' + (q[0] + 16) + '" y="' + y + '" width="230" height="46" rx="23" fill="#2E5FB4"/><text class="own" x="' + (q[0] + 131) + '" y="' + (y + 31) + '" text-anchor="middle" style="font-size:23px;font-weight:650;fill:#fff">Save</text>', KP(Object.assign(o1, { now: q[1] === 3 ? ['3@saves'] : ['6@sends'] }))) + t.tx(q[0] + 131, 580, 'sends ...', O(q[1], q[2], q[1] === 3 ? '4@sale' : '6@eight+1470'), { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#4A5670' }) + t.tx(q[0] + 131, 580, 'saved ' + q[3], q[1] === 3 ? O(4, '@sale') : O(6, '@eight+1470'), { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#1F5F40' }); });
    // the server between the page and the row
    s += t.sheet(362, 262, 556, 184, O(3, 0, 0, ['3@server', '4@server'])) + p(k.known('source', 394, 290, 34) + text(420, 299, 'the server', B), O(3, 0)) + t.arrow('M640,258 V226', 640, 220, 'u', O(4, '@changes'));
    s += t.cell(378, 318, 250, 46, 'sold: 3', O(3, a1 + 900, '6@eight+770', ['4@saves']), '', SZ(22)) + t.cell(652, 318, 250, 46, 'new number: 7', O(3, a1 + 900, '6@eight+770', ['4@changes']), 'blue', SZ(22, 'blue')) + t.cell(378, 318, 250, 46, 'sold: 2', O(6, a2 + 620), '', SZ(22)) + t.cell(652, 318, 250, 46, 'new number: 8', O(6, a2 + 620), 'blue', SZ(22, 'blue'));
    s += t.cell(652, 274, 250, 34, 'sale of 3: saved', O(4, '@sale', '6@eight+770', []), 'ok', SZ(21, 'ok')) + t.cell(652, 274, 250, 34, 'sale of 2: saved', O(6, a2 + 620), 'ok', SZ(21, 'ok'));
    var sq = function (v, o) { return part('<rect class="hl" x="372" y="372" width="536" height="62" rx="14"/><rect class="own" x="378" y="378" width="524" height="50" rx="10" fill="#15171A"/><text class="mono" x="396" y="410" style="font-size:20px;fill:#E9EBEE">' + t.sql('UPDATE plants SET n = ' + v + ' WHERE id = 7;') + '</text>', KP(o)); };
    s += sq(7, O(4, '@changes', '6@eight+770', ['4@update'])) + sq(8, O(6, a2 + 620));
    var let3 = function (a, b) { return '<g class="own"><rect x="-62" y="-30" width="124" height="60" rx="7" fill="#fff" stroke="#4F7FCB" stroke-width="2"/></g>' + text(0, -5, a, SM(20.5)) + text(0, 20, b, SM(20.5, 'blue')); };
    F.add(3, a1, let3('sold: 3', 'new: 7'), 'M300,400 C330,370 380,344 430,342', 760); F.add(6, a2, let3('sold: 2', 'new: 8'), 'M980,400 C950,370 900,344 850,342', 520);
    s += t.wrong(O(6, '@goes')) + t.tx(716, 184, '7', O(6, '@goes'), SM(34, 'off')) + p('<path class="own" d="M700,173 H732" stroke="#7C89A3" stroke-width="3.400" stroke-linecap="round"/>', O(6, '@goes'));
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[4] = function () {
    var s = '', i, X = function (v) { return 320 + v * 410; }, Z = function (v) { return 130 + v * 51; };
    var ax = function (y, o) { return p('<path class="own" d="M300,' + y + ' H1160" stroke="#C3CCDA" stroke-width="4" stroke-linecap="round"/>', o); };
    s += t.sheet(80, 104, 1120, 252, O(0, 0)) + ax(190, O(0, 0)) + ax(296, O(0, 0)) + p(t.pg(122, 184, 1.7) + text(158, 193, 'a program', SZ(23)), O(0, 0, 0)) + p('<g class="obj">' + k.ink.portrait(122, 318, .62, t.MILA, 2, {}) + '</g>' + text(158, 303, 'a person', SZ(23)), O(0, 0));
    s += t.cell(560, 124, 340, 46, 'look ... how long? ... save', O(1, '@time', 2, ['1@time']), 'warn', SZ(23, 'warn'));
    s += p('<path class="own" d="M' + X(0) + ',172 v36" stroke="#2E5FB4" stroke-width="5" stroke-linecap="round"/>', O(2, '@program')) + t.tx(338, 172, 'some milliseconds', O(2, '@milliseconds'), SZ(23, 'blue'));
    s += part(t.hl(X(0), 276, X(2) - X(0), 40) + '<rect class="own" x="' + X(0) + '" y="276" width="' + (X(2) - X(0)) + '" height="40" rx="8" fill="#F2DFA9" stroke="#C9A94C" stroke-width="1.700"/>' + text(X(1), 303, '2 minutes: talks to a customer', SM(23)), KP(O(2, '@talks', 0, ['2@minutes']))) + t.lbl(X(0), 262, 'look', O(2, '@talks')) + t.lbl(X(2), 262, 'save', O(2, '@minutes'));
    // twenty minutes
    s += t.sheet(80, 372, 1120, 152, O(3, 0)) + p(t.roseG(1150, 510, 1.15) + text(104, 412, 'a plant that sells well: one sale each 20 minutes', SZ(23)), O(3, 0)) + p('<rect class="own" x="' + Z(0) + '" y="446" width="' + 51 * 18 + '" height="34" rx="7" fill="#E6EAF1" stroke="#A3AEC2" stroke-width="1.600"/>' + text(Z(9), 470, '20 minutes', SM(22)), O(3, '@twenty')).replace('width="918"', 'width="918"');
    s += part(t.hl(Z(0), 446, 91.8, 34) + '<rect class="own" x="' + Z(0) + '" y="446" width="91.800" height="34" rx="7" fill="#F2DFA9" stroke="#C9A94C" stroke-width="2"/>' + text(Z(0) + 46, 470, '2', SM(23)), KP(O(4, 0, 0, ['4@two']))) + t.tx(Z(0), 508, '2 of 20 minutes: a tenth', O(4, '@tenth'), { s: 'font-size:22px;font-weight:650;fill:#6B5417' });
    for (i = 0; i < 10; i++) s += i < 9 ? p('<circle class="own" cx="' + (640 + i * 34) + '" cy="500" r="11" fill="#A3AEC2"/>', O(4, L(4, '@about', i * 40))) : p('<circle class="own" cx="' + (640 + i * 34) + '" cy="500" r="13" fill="#C9A94C" stroke="#6B5417" stroke-width="2"/>', O(4, '@meets'));
    s += t.tx(972, 508, '1 of 10 sales', O(4, '@ten'), SZ(21));
    // the test of the team
    s += t.sheet(80, 540, 1120, 96, O(5, 0, 0, ['5@test'])) + p(k.known('test', 120, 588, 46) + text(156, 596, 'the test', SZ(23)), O(5, 0)) + t.cell(280, 564, 200, 48, 'sale one', O(5, '@sold', 0, []), 'c1', SZ(22, 'c1')) + t.cell(540, 564, 200, 48, 'sale two', O(5, '@after', 0, []), 'c2', SZ(22, 'c2')) + t.arrow('M488,588 H522', 530, 588, 'r', O(5, '@after')) + t.cell(780, 564, 396, 48, 'never at the same time', O(5, '@never', 0, ['5@never']), 'warn', SZ(23, 'warn'));
    return { s: s, dy: 0 };
  };

  t.C1 = 'first console: page of Oskar, shortened'; t.C2 = 'second console: page of Mila, shortened';
  S[5] = function () {
    var s = '', T1 = L(3, '@both', -150), N = t.at(3, T1 + 37 * 42 + 200, '@ten');
    s += t.stage(O(0, 0)) + t.nr(10, O(1, '@test', '4@seven')) + t.nr(7, O(4, '@seven', '4@eight')) + t.nr(8, O(4, '@eight')) + t.tx(604, 180, 'left', O(1, '@test'), SZ(24));
    s += t.sheet(80, 236, 1120, 200, O(0, 0, 2)) + t.face(190, 400, 1.3, 'Olivia', O(0, 0, 2, ['1@olivia'])) + t.tx(280, 320, 'Olivia plays both pages by hand', O(0, 0, 2), SZ(27)) + t.cell(280, 346, 560, 56, 'a test database, and not the real shop', O(1, '@test', 2, ['1@database']), 'blue');
    k.dir = ''; s += t.con(1, 236, 5, t.C1, [[Q.sel, O(3, T1), 0, { typ: 'ty5a', at: T1 }], [t.val(10), O(3, N, 0, ['3@ten']), 'g'], [t.up('7'), O(4, '@writes')], [['UPDATE 1'], O(4, '@seven'), 'g']], O(2, 0, 0, ['2@first', '4@first']), 27) + t.ask(1, 236, O(2, 0, 3));
    s += t.con(2, 236, 5, t.C2, [[Q.sel, O(3, L(3, '@rose'))], [t.val(10), O(3, N + 150, 0, ['3@ten']), 'g'], [t.up('8'), O(4, '@writes#2')], [['UPDATE 1'], O(4, '@eight'), 'g']], O(2, '@second', 0, ['2@second', '4@second']), 27) + t.ask(2, 236, O(2, '@second', '3@rose'));
    s += t.saw(1, 'saw 10', O(3, N + 300)) + t.saw(2, 'saw 10', O(3, N + 450));
    s += t.cell(80, 452, 360, 56, '10 - 3 - 2 = 5', O(5, '@five', 0, ['5@right']), 'ok', SZ(27, 'ok')) + t.cell(460, 452, 360, 56, 'the row says: 8', O(5, '@eight', 0, ['5@eight']), '', SZ(25)) + t.cell(840, 452, 360, 56, 'the sale of 3 is missing', O(5, '@sale', 0, ['5@missing']), 'bad', SZ(23, 'bad'));
    s += t.cell(80, 524, 1120, 52, 'a lost change', O(6, '@lost', 0, ['6@lost']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' }) + t.tx(1180, 559, 'also: lost update', O(6, '@change'), { a: 'end', s: 'font-size:21px;fill:#4A5670' });
    s += t.tl(610, [[1, 'looks: 10', O(3, N, 0, ['6@look'])], [2, 'looks: 10', O(3, N + 150, 0, ['6@look'])], [1, 'writes 7', O(4, '@seven')], [2, 'writes 8', O(4, '@eight', 0, ['6@last'])]], O(3, 0));
    s += t.wrong(O(5, '@eight'));
    return k.typed({ s: s, dy: 0 }, 6);
  };

  // ---- the counter of the theatre
  S[6] = function () {
    var s = '', H = t.counter(394, 404, 1.3), who = function (q, f) { return Object.assign({ who: q }, f); }, nk = ['4@still'], X = 790, W2 = 410;
    s += H.room(O(0, 0)) + H.fig(H.B, { who: t.BEN, flip: 1 }, O(1, '@ben')) + H.fig(H.A, { who: t.ANNA }, O(1, '@anna')) + H.desk(O(0, 0)) + part('<g transform="translate(' + H.M[0] + ' ' + H.M[1] + ')">' + H.sheetG() + '</g>', Object.assign({ cls: 'keep' }, O(1, '@share')));
    s += H.tag(H.A, 'Anna', O(1, '@anna')) + H.tag(H.B, 'Ben', O(1, '@ben'));
    s += H.think([H.A[0] - 30, H.A[1]], '50', O(2, '@fifty#2', '3@writes'), '', -1) + H.think([H.B[0] + 14, H.B[1]], '50', O(2, '@fifty#3', 0, ['4@still', '6@head']), '', 1);
    s += H.fig(H.V1, { who: 'cu1', flip: 1 }, O(3, 0, '5@visitor')) + H.fig(H.V2, { who: 'cu19', flip: 1 }, O(4, 0, '5@visitor'));
    var tick1 = function (a, o) { return p('<g class="own" transform="translate(' + a[0] + ' ' + a[1] + ')"><rect x="-34" y="-17" width="68" height="34" rx="5" fill="#CFE0FA" stroke="#3F6FBF" stroke-width="1.800"/><path d="M14,-15 v30" stroke="#3F6FBF" stroke-width="1.600" stroke-dasharray="4 4"/></g>' + text(a[0] - 9, a[1] + 7, '1', SM(21, 'blue')), o); };
    s += tick1([H.V1[0] + 44, H.V1[1] - 52], O(3, '@ticket', '5@visitor')) + tick1([H.V2[0] + 44, H.V2[1] - 52], O(4, '@ticket', '5@visitor'));
    s += [[H.V1, O(3, 0, '5@visitor')], [H.V2, O(4, 0)]].map(function (q) { return t.cell(q[0][0] + 16, q[0][1] - 30, 84, 30, 'visitor', q[1], '', { nf: 1, s: 'font-size:20.5px;font-weight:650' }); }).join('');
    // the paper from near
    s += t.sheet(X, 104, W2, 232, O(1, '@paper', 0, ['1@paper'])) + t.tx(X + 24, 144, 'the paper: free seats', O(1, '@paper'), SZ(24));
    var ln = function (i, v, who, o, now) { var y = 158 + i * 57; return part(t.hl(X + 20, y, W2 - 40, 48) + t.box(X + 20, y, W2 - 40, 48, '', 8) + text(X + 44, y + 34, v, SZ(29)) + text(X + W2 - 40, y + 32, who, { a: 'end', s: 'font-size:21px;fill:#4A5670' }), KP(Object.assign(o, { now: now || [] }))); }, cut = function (i, o) { return p('<path class="own" d="M' + (X + 36) + ',' + (182 + i * 57) + ' h52" stroke="#8794AE" stroke-width="4" stroke-linecap="round"/>', o); };
    s += ln(0, '50', '', O(2, '@fifty'), ['2@fifty']) + cut(0, O(3, '@forty')) + ln(1, '49', 'Anna', O(3, '@forty'), ['3@nine']) + cut(1, O(4, '@forty')) + ln(2, '49', 'Ben', O(4, '@forty'), ['4@nine']);
    // the hall from above
    s += t.sheet(X, 352, W2, 284, O(2, '@seats')) + t.tx(X + 24, 390, 'the hall: 50 seats', O(2, '@seats'), SZ(23)) + p(t.seatsG(X + 26, 408, 0, [50, ['#F4F7FC', '#8FA3C4']]), O(2, '@seats')) + p(t.seatsG(X + 26, 408, 0, [1, ['#8FB0E0', '#2E5FB4']]), O(3, '@ticket')) + p(t.seatsG(X + 26, 408, 1, [2, ['#8FB0E0', '#2E5FB4']]), O(4, '@ticket')) + p(t.seatsG(X + 26, 408, 2, [50, ['#8FB0E0', '#2E5FB4']]), O(5, '@visitor'));
    s += t.cell(X + 20, 552, 176, 68, 'sold: 0', O(2, '@seats', '3@ticket'), '', SZ(24)) + t.cell(X + 20, 552, 176, 68, 'sold: 1', O(3, '@ticket', '4@ticket'), '', SZ(24)) + t.cell(X + 20, 552, 176, 68, 'sold: 2', O(4, '@ticket', '5@visitor', ['5@two']), '', SZ(24)) + t.cell(X + 208, 552, 182, 68, 'paper: - 1', O(5, '@one', '5@visitor', ['5@one']), '', SZ(24)) + t.cell(X + 20, 552, 176, 68, '51 tickets', O(5, '@visitor', '6@but'), 'warn', SZ(24, 'warn')) + t.cell(X + 208, 552, 182, 68, '50 seats', O(5, '@visitor', '6@but'), '', SZ(24));
    s += t.cell(X + 20, 552, 370, 68, 'the 50 in his head was old', O(6, '@old', 0, ['6@old']), 'warn', SZ(24, 'warn'));
    // the evening: one visitor stands there with a ticket
    s += H.fig(H.V2, { who: 'cu19', nr: 3, flip: 1 }, O(5, '@visitor')) + tick1([H.V2[0] + 44, H.V2[1] - 52], O(5, '@visitor')) + t.cell(506, 566, 264, 50, 'the evening: no seat', O(5, '@gets', 6, ['5@seat']), 'bad', SZ(24, 'bad'));
    s += t.cell(506, 536, 264, 46, 'Anna: 50 - 1 = 49', O(6, '@both', 0, ['6@calculated']), 'ok', SZ(22, 'ok')) + t.cell(506, 594, 264, 46, 'Ben: 50 - 1 = 49', O(6, L(6, '@both', 250), 0, ['6@calculated']), 'ok', SZ(22, 'ok'));
    return { s: s, dy: 0 };
  };

  S[7] = function () {
    var s = '', H = t.counter(345, 342, 1.08), X = 652, go = {}, j, hand = [H.A[0] + 26, H.A[1] - 56], F = H.M;
    s += H.room(O(0, 0)) + H.fig(H.C, { who: t.CAP, nr: 4 }, O(5, '@third')) + H.fig(H.B, { who: t.BEN, flip: 1 }, O(0, 0)) + H.fig(H.A, { who: t.ANNA }, O(0, 0)) + H.desk(O(0, 0)) + H.paper('pa7', O(0, 0));
    s += H.tag(H.A, 'Anna', O(0, 0)) + H.tag(H.B, 'Ben', O(0, 0));
    s += H.think([H.B[0] + 14, H.B[1]], '50?', O(4, '@fifty', '5@third', ['4@fifty']), '', 1) + H.think([H.B[0] + 14, H.B[1]], '50', O(5, '@his', '6@but'), 'warn', 1);
    s += t.cell(H.B[0] + 32, H.B[1] - 128, 122, 42, '    waits', O(3, '@wait', '3@back'), 'warn', { nf: 1, s: 'font-size:22px;font-weight:650;fill:#6B5417' }) + p(t.glass(H.B[0] + 54, H.B[1] - 107, .8, '#6B5417'), O(3, '@wait', '3@back'));
    s += p('<path class="own" d="M' + H.C[0] + ',134 V' + (H.C[1] - 97) + '" stroke="#4A5E85" stroke-width="2"/>', O(5, '@third')) + t.cell(H.C[0] - 150, 102, 176, 32, 'the third person', O(5, '@third'), '', { nf: 1, s: 'font-size:21px;font-weight:650' });
    // the paper from near
    var y = 524, pl = function (v, o, kind, x, w, now) { return t.cell(x, y + 46, w, 52, v, Object.assign(o, { now: now || [] }), kind, SZ(26, kind)); };
    s += t.sheet(80, y, 550, 112, O(0, 0, 0, ['1@stop'])) + t.tx(104, y + 34, 'the paper: free seats', O(0, 0), SZ(22));
    s += pl('50', O(0, 0, '3@puts'), '', 104, 120) + pl('- 1', O(2, '@minus', 3, ['2@minus']), 'blue', 244, 120) + pl('- 1', O(2, '@one#2', 3, ['2@one#2']), 'blue', 384, 120) + t.tx(528, y + 80, '= 48', O(2, L(2, '@one#2', 400), 3), SZ(28, 'ok'));
    s += pl('in the hand of Anna', O(3, '@hand', '3@back', ['3@hand']), 'blue', 244, 366) + pl('now Ben can take it', O(3, '@back', 4, ['3@back']), '', 244, 366);
    s += pl('49', O(3, '@puts'), '', 104, 120) + pl('is it still 50? no', O(4, '@still', '4@begins', ['4@still']), 'blue', 244, 366) + pl('Ben begins again, with 49', O(4, '@begins', 5, ['4@again']), 'blue', 244, 366) + pl('Ben saw 50: stop!', O(5, '@stops', '6@sees', ['5@stops']), 'blue', 244, 366) + pl('in the hand of Anna', O(6, '@sees', 0, ['6@hand']), 'blue', 244, 366);
    // the four ways
    s += [1, 2, 3, 4].map(function (n) { return t.way(n, X + ((n - 1) % 2) * 280, 104 + (n > 2 ? 126 : 0), O(n + 1, 0, 0, [n + 1, '1@four'])); }).join('');
    s += [1, 2, 3, 4].map(function (n) { return p(t.box(X + ((n - 1) % 2) * 280, 104 + (n > 2 ? 126 : 0), 268, 112, 'off', 14) + text(X + ((n - 1) % 2) * 280 + 134, 104 + (n > 2 ? 126 : 0) + 68, 'way ' + n, SM(25, 'off')), O(1, L(1, '@four', n * 120 - 120), n + 1)); }).join('');
    // a program sees nothing
    s += t.cell(X, 356, 548, 54, 'and a database has all four', O(1, '@database', 6, ['1@database']), 'blue') + t.cell(X, 356, 548, 54, 'Ben sees that Anna has the paper', O(6, '@sees', 0, ['6@hand']), '', SZ(24));
    k.dir = ''; s += t.conAt(X, 424, 268, 1, 1, 'a program', [[['holds the row'], O(6, '@program'), 'out']], O(6, '@program', 0, ['6@program']), 30) + t.conAt(X + 280, 424, 268, 2, 1, 'a program', [[['sees nothing'], O(6, '@nothing'), 'out']], O(6, '@program', 0, ['6@nothing']), 30);
    s += t.cell(X, 532, 548, 104, 'a program must ask for it', O(6, '@ask', 0, ['6@ask']), 'blue', { nf: 1, s: 'font-size:28px;font-weight:650;fill:#22304F' });
    for (j = 0; j <= 6; j++) (function (j) { go[j] = function (mv) { var A = [F[0], F[1]];
      if (j === 3 && mv) { var a = L(3, '@takes'), b = L(3, '@puts'); k.fly('pa7', true, [[0, A, 1], [a, A, 1], [a + 500, hand, 1], [b, hand, 1], [b + 500, A, 1]]); }
      else if (j === 6) k.fly('pa7', mv, mv ? [[0, A, 1], [L(6, '@sees'), A, 1], [L(6, '@sees') + 400, hand, 1]] : [[0, hand, 1]]); else k.fly('pa7', false, [[0, A, 1]]); }; })(j);
    return { s: s, dy: 0, go: go };
  };
})();
