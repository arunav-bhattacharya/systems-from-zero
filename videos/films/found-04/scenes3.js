/* Steps 10 to 13: the stage. Collect when somebody reads (no queue, no server, no home list), its work, copy when somebody writes, and both counted. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, RY = t.RY;
  var ON = O(0, 0), yourPhone = function (o, s) { return part(t.hl(930, 364, 270, 276) + t.bigP(930, 364, 270, 276, text(1065, 412, s || 'your phone', SM(22)) + t.path('M950,424 H1180', '#DCE4F0', 2)), KP(t.now0(o))); };

  S[10] = function () {
    var s = '', F = t.flights('s10'), M = t.movers('s10m'), i, y, g, e1, e2;
    s += t.writers(ON) + t.posts(O(1, '@place', '2@record'), 1) + t.posts(O(2, '@record', 0, ['2@record'])) + t.w1(O(1, '@place')) + t.post(0, O(1, '@row'), 'sun');
    t.write(F, 2, L(2, '@writes'), 1, 'bike', 700); s += t.post(1, O(2, '@writes+700'), 'bike');
    s += t.phones(O(3, '@open', 0, ['3@open']), t.YOU) + t.look([[3, '@open', ['wait', 'idle', 'idle', 'idle', 'idle']], [4, '@order', ['paid', 'idle', 'idle', 'idle', 'idle']]], 1);
    s += t.lane(0, O(3, '@row', '3@then'), 0, 1) + t.rowLit(0, O(3, '@ana', '3@then+300')) + t.lane(1, O(3, '@row#2', 5), 0, 1) + t.rowLit(1, O(3, '@ben', 4));
    t.readP(F, 3, L(3, '@row'), 0, 'sun', 430, 1); t.readP(F, 3, L(3, '@row#2'), 1, 'bike', 430, 1);
    // below: the question, the counters, your phone with the list
    s += t.cell(80, 364, 820, 96, 'How do we make the list?', O(1, '@how', 2), 'blue', SZ(31, 'blue')) + t.cell(80, 480, 820, 96, 'one post = one place, in the row of its author', O(1, '@stays', 2), '', SZ(28));
    s += t.count(80, 364, 400, 84, 'writes', O(2, '@ben', 5), [[2, '@ben', '0'], [2, '@writes+700', '1', 'ok', ['2@write']], [5, 0, null]]) + t.count(500, 364, 400, 84, 'lookups', O(3, '@open', 5), [[3, '@open', '0'], [3, '@ana', '1'], [3, '@ben', '2', 'sing', ['5@two']], [5, 0, null]]);
    s += part(t.hl(80, 472, 820, 76) + t.box(80, 472, 820, 76, 'blue', 14) + text(490, 519, 'lookup = one look into a row', SM(28, 'blue')), KP(t.now0(O(4, '@lookup', 5, ['4@lookup'])))) + t.cell(80, 564, 820, 76, 'then: in order, the newest first', O(4, '@order', 5), '', SZ(27));
    s += yourPhone(O(3, '@open')) + M.add(t.item(0, 0, 234, 'Ana', '12:01', 'sun'), [[3, '@row+1020', 948, 440, 10], [4, '@order', 948, 496, 500]]) + M.add(t.item(0, 0, 234, 'Ben', '12:03', 'bike'), [[3, '@row#2+1020', 948, 496, 10], [4, '@order', 948, 440, 500]]);
    // two hundred rows
    s += t.panel(80, 364, 820, 276, 'You follow 200 people', O(5, '@two#2')); g = ''; for (i = 0; i < 200; i++) { y = 410 + i * 1.1; g += 'M780,519 L402,' + y.toFixed(1) + ' '; }
    s += p('<path class="own" d="' + g + '" stroke="#4F7FCB" stroke-width=".8" fill="none"/>' + t.dotG(376, 410, 1, 200, 1, 1.1, .5, '#84749B'), O(5, '@needs')) + p('<rect class="own" x="352" y="404" width="46" height="232" rx="6" fill="#E8E0F2" stroke="#84749B" stroke-width="2"/>' + t.path(Array.apply(null, Array(33)).map(function (_, i) { return 'M358,' + (411 + i * 6.8).toFixed(1) + ' H392'; }).join(' '), '#84749B', 1.4), O(5, '@two#2')) + p(t.mph(800, 519, 2, 'wait'), O(5, '@two#2')) + t.tx(868, 396, '200 rows', O(5, '@two#2'), { a: 'end', s: 'font-size:21px;font-weight:650;fill:#4A3A66' });
    s += p('<path class="own" d="M780,519 L402,410 M780,519 L402,629" stroke="#2F62C4" stroke-width="4" fill="none"/>', O(6, '@becomes')) + t.tx(212, 440, '200 lookups', O(5, '@needs', 0, ['5@lookups', '6@many']), SM(28, 'blue')) + p(t.fanG(212, 600, 118, 12), O(6, '@paper'));
    s += t.design(500, 500, 'fan-out on read', 'collect at each read', O(6, '@called', 0, ['6@called']));
    return t.end(s, 6, [M.go], F);
  };

  S[11] = function () {
    var s = '', i, g = '', F = t.flights('s11'), rn = function (i) { var q = Math.sin(i * 12.9898) * 43758.5453; return 14 + (q - Math.floor(q)) * 44; };
    s += t.writers(ON) + t.posts(ON) + t.w1(ON) + t.post(0, ON, 'sun') + t.post(1, ON, 'bike') + t.phones(ON, t.YOU) + t.look([[0, 0, 'idle'], [2, '@reads', 'wait'], [5, 0, 'idle']], 1) + t.rateW(ON) + t.rateR(O(2, '@thousand', 0, ['2@reads']));
    s += [0, 1].map(function (i) { return t.lane(i, O(2, '@lookups'), 0, 1); }).join('');
    for (i = 0; i < 6; i++) { F.add(2, L(2, '@lookups', i * 170), t.qd('blue'), t.lanePath(i % 2, 0, 1), 1000); F.add(3, L(3, '@lookups', i * 170), t.qd('blue'), t.lanePath(i % 2, 0, 1), 1000); }
    s += t.design(460, 600, 'fan-out on read', 'collect at each read', O(0, 0, '3@makes')) + part(t.hl(460, 148, 600, 92) + t.box(460, 148, 600, 92, 'blue', 14) + text(760, 204, '400,000 lookups in a second', SM(31, 'blue')), KP(t.now0(O(3, '@four', 0, ['3@four']))));
    // the two sides of a follow
    s += t.sheet(80, 364, 1120, 276, O(1, 0, 2)) + t.face(220, 540, 1.3, 'cu20', O(1, 0, 2)) + t.face(1060, 540, 1.3, 'cu15', O(1, 0, 2)) + t.arrow('M298,484 H978', 984, 484, 'r', O(1, '@follow', 2), '#2F62C4') + t.tx(330, 462, 'follows', O(1, '@two', 2), SZ(26, 'blue')) + t.tx(950, 462, 'is followed', O(1, '@sides', 2), { a: 'end', s: 'font-size:26px;font-weight:650;fill:#22468F' }) + t.cell(330, 548, 620, 62, 'on average: 200 followers, follows 200', O(1, '@average', 2, ['1@hundred']), 'blue', SZ(27, 'blue'));
    // the work
    s += t.panel(80, 364, 1120, 276, 'How much work is it in one second?', O(2, 0, 4), 24) + t.cell(112, 430, 330, 80, '2,000 reads', O(2, '@thousand', 4, ['2@reads']), '', SZ(30)) + t.tx(482, 482, 'x', O(2, '@hundred', 4), SM(34)) + t.cell(522, 430, 330, 80, '200 lookups', O(2, '@hundred', 4, ['2@lookups']), '', SZ(30)) + t.cell(112, 532, 1056, 82, '2,000 x 200 = 400,000 lookups', O(3, '@four', 4, ['3@thousand']), '', SZ(34));
    // the slowest one decides
    s += t.panel(80, 364, 1120, 276, 'The 200 lookups of one read: the height is the time', O(4, 0, 5)); for (i = 0; i < 200; i++) if (i !== 141) g += 'M' + (122 + i * 5) + ',622 v-' + rn(i).toFixed(0) + ' '; s += p(t.path(g, '#8FA9D6', 3), O(4, '@read', 5)) + p(t.path('M' + (122 + 705) + ',622 V436', '#C4674F', 7), O(4, '@slowest', 5)) + p(t.path('M112,432 H1140', '#22304F', 2.6, '8 7') + text(1140, 420, 'only now is the read ready', { a: 'end', s: 'font-size:22px;font-weight:650;fill:#22304F' }), O(4, '@slowest', 5, [])) + t.tx(812, 492, 'the slowest one', O(4, '@slowest', 5), { a: 'end', s: 'font-size:23px;font-weight:650;fill:#8E4636' });
    // two times the same list
    [[0, 10, '12:10', '@ten', [5, '@ten']], [1, 11, '12:11', '@again', [6, '@hundred']]].forEach(function (q) { var x = 80 + q[0] * 380; s += t.sheet(x, 364, 360, 276, O(5, q[3], 0)) + t.face(x + 48, 438, .62, 'cu9', O(5, q[3])) + t.tx(x + 88, 420, 'Ana', O(5, q[3]), SZ(23)) + t.clk(x + 230, 412, 24, 12, q[1], O(5, q[3], 0, ['5' + q[3]])) + t.tx(x + 264, 420, q[2], O(5, q[3]), SZ(23)) + p(t.item(x + 24, 460, 312, 'Ben', '12:03', 'bike') + t.item(x + 24, 510, 312, 'Cleo', '12:02', 'any'), O(5, q[3] + '+300')) + t.cell(x + 24, 570, 312, 54, '200 lookups', O(q[4][0], q[4][1]), q[0] ? 'bad' : '', SZ(25, q[0] ? 'bad' : '')); });
    s += t.cell(840, 364, 360, 76, 'nothing is new', O(5, '@nothing'), '', SZ(26)) + t.cell(840, 456, 360, 76, 'the same list', O(6, '@same', 0, ['6@same']), 'bad', SZ(27, 'bad')) + part(t.hl(840, 548, 360, 92) + t.box(840, 548, 360, 92, 'blue', 12) + text(1020, 586, '100 reads for 1 post', SM(24, 'blue')), KP(t.now0(O(7, 0, '7@can')))) + part(t.hl(840, 548, 360, 92) + t.box(840, 548, 360, 92, 'blue', 12) + text(1020, 586, '100 reads for 1 post:', SM(23, 'blue')) + text(1020, 618, 'make it one time?', SM(25, 'blue')), KP(t.now0(O(7, '@can', 0, ['7@make']))));
    return t.end(s, 7, [], F);
  };

  S[12] = function () {
    var s = '', F = t.flights('s12'), i, H = t.HL;
    s += t.writers(ON) + t.posts(ON) + t.w1(ON) + t.post(0, ON, 'sun') + t.phones(ON, t.YOU) + t.look([[0, 0, 'idle'], [4, '@open', ['wait', 'idle', 'idle', 'idle', 'idle']], [4, '@list+1000', ['paid', 'idle', 'idle', 'idle', 'idle']]], 1);
    s += t.homes(O(1, '@home', 0, ['1@home'])) + t.w5(O(1, '@ready'));
    t.write(F, 2, L(2, '@writes'), 1, 'bike', 700); s += t.post(1, O(2, '@writes+700', 0, ['3@stays']), 'bike', 1);
    var wy = function (i) { return 'M' + t.PX + ',' + RY(1) + ' C560,' + RY(1) + ' 760,' + RY(i) + ' ' + t.CX + ',' + RY(i); };
    s += p([0, 1, 2, 3].map(function (i) { return t.path('M414,' + RY(1) + ' C560,' + RY(1) + ' 760,' + RY(i) + ' 904,' + RY(i), '#8FA9D6', 2.4, '3 9'); }).join(''), O(2, '@follower', '5@called'));
    // the list "you" gets lost, and comes again out of the two rows of the record; the other lists do not change
    var back = [[0, '811', t.CX - 52, RY(0) - 7], [1, '812', t.CX, RY(0) + 7]]; s += p(back.map(function (q) { return t.path('M414,' + RY(q[0]) + ' C560,' + RY(q[0]) + ' 760,' + q[3] + ' 904,' + q[3], '#8FA9D6', 2.8, '3 9'); }).join(''), O(6, '@builds'));
    back.forEach(function (q, i) { F.add(6, L(6, '@builds', i * 260), t.numC(0, 0, q[1]), 'M' + t.PX + ',' + RY(q[0]) + ' C560,' + RY(q[0]) + ' 760,' + RY(0) + ' ' + q[2] + ',' + RY(0), 900); s += p(t.numC(q[2], RY(0), q[1]), O(6, '@builds+' + (960 + i * 260))); });
    for (i = 0; i < 4; i++) { F.add(2, L(2, '@gets', i * 170), t.pic(0, 0, 40, 27, 'bike'), wy(i), 850); s += p(t.pic(t.CX, RY(i), 38, 25, 'bike'), O(2, '@gets+' + (900 + i * 170), '3@number')) + t.chip(i, O(3, '@number', i ? 0 : '6@lost', i ? [] : ['4@list'])); }
    // the row "you": the post of Ana from the start; the one of Ben comes beside it
    s += p(t.pic(t.CX - 48, RY(0), 38, 25, 'sun'), O(1, '@ready', '3@number')) + p(t.numC(t.CX - 52, RY(0), '811'), O(3, '@number', '6@lost'));
    s += t.cell(548, 272, 224, 36, 'Ben: 200 followers', O(2, '@follower', '5@called'), 'blue', SZ(20.5, 'blue'));
    t.readH(F, 4, L(4, '@needs'), 0, 500);
    s += t.design(450, 420, 'fan-out on write', 'copy at each post', O(5, '@called', '6@builds', ['5@called']));
    s += p('<rect class="own" x="' + (H.x + 3) + '" y="' + (RY(0) - 16) + '" width="' + (H.w - 6) + '" height="32" rx="7" fill="#F8E4DC" stroke="#B4553F" stroke-width="3"/>' + text(H.x + 12, RY(0) + 7, 'you', SZ(20.5, 'bad')) + text(t.CX - 22, RY(0) + 7, 'lost', SM(21, 'bad')), O(6, '@lost', '6@builds')) + t.tx(992, 340, 'built again', O(6, '@builds+900'), SM(22, 'ok'));
    // below
    s += t.cell(80, 364, 820, 96, 'home list = always ready', O(1, '@home', 2), 'blue', SZ(31, 'blue'));
    s += t.count(80, 364, 262, 76, 'writes', O(2, 0), [[2, 0, '0'], [2, '@writes+700', '1', 'sing', ['5@write']]]) + t.count(359, 364, 262, 76, 'copies', O(2, 0), [[2, 0, '0'], [2, '@gets+900', '1'], [2, '@gets+1070', '2'], [2, '@gets+1240', '3'], [2, '@gets+1410', '4'], [2, '@gets+1640', '200', 'sing', ['5@copies']]]) + t.count(638, 364, 262, 76, 'lookups', O(4, 0), [[4, 0, '0'], [4, '@list+500', '1', 'ok', ['4@one#2']]]);
    s += t.panel(80, 456, 541, 184, 0, O(3, 0)) + p(t.pic(200, 548, 190, 132, 'bike'), O(3, '@photo')) + t.tx(316, 506, 'post 812', O(3, '@photo'), SZ(25)) + t.tx(316, 540, '2,000,000 bytes', O(3, '@large', 0, ['3@large']), SZ(23)) + t.tx(316, 574, 'stays in the record', O(3, '@stays'), SZ(23, 'blue'));
    s += t.panel(638, 456, 262, 184, 0, O(3, '@copy')) + p('<g transform="translate(769 528) scale(1.9) translate(-769 -528)">' + t.numC(769, 528, '812') + '</g>', O(3, '@number')) + t.tx(769, 604, 'only a number', O(3, '@number', 0, ['3@number']), SM(24, 'blue'));
    s += yourPhone(ON) + t.tx(1065, 530, '...', O(0, 0, '4@list+1000'), SM(30)) + p(t.item(948, 440, 234, 'Ben', '12:03', 'bike') + t.item(948, 496, 234, 'Ana', '12:01', 'sun'), O(4, '@list+1000'));
    return t.end(s, 6, [], F);
  };

  S[13] = function () {
    var s = '', i, j, g = '', E = 5;
    // one true scale: 400,000 is 1,000 wide
    s += t.panel(80, 104, 1120, 240, 'the work in one second, one scale for both', O(0, 0, 7)) + t.tx(104, 182, 'copy at each post', O(0, 0, 7), SZ(23)) + t.bar(104, 196, 38, [[2, '@four', 10, 'blue', ['2@four']], [7, 0, null]]) + p('<rect class="own" x="115" y="196" width="5" height="38" rx="2" fill="#3F8F5F"/>', O(3, '@lookup', 7)) + t.tx(136, 223, '4,000', O(2, '@four', '3@six'), SZ(25, 'blue')) + t.tx(136, 223, '6,000', O(3, '@six', 7, ['3@six']), SZ(25, 'blue'));
    s += t.tx(104, 276, 'collect at each read', O(0, 0, 7), SZ(23)) + t.bar(104, 290, 38, [[0, 0, 1000, 'bad', ['4@before']], [7, 0, null]]) + t.tx(1104, 276, '400,000', O(0, 0, 7, ['4@four']), { a: 'end', s: 'font-size:25px;font-weight:650;fill:#8E4636' }) + t.cell(720, 186, 456, 56, 'more than 60 times less', O(4, '@more', 7, ['4@less']), 'ok', SZ(27, 'ok'));
    // the calculation
    s += t.panel(80, 360, 1120, 280, 'Copy at each post: is this less work?', O(1, 0, E), 24) + t.cell(104, 420, 340, 62, '20 posts x 200', O(1, '@twenty', '2@four', ['1@hundred']), '', SZ(27)) + t.cell(104, 420, 540, 62, '20 x 200 = 4,000 copies', O(2, '@four', E, ['2@four']), '', SZ(27)) + t.cell(660, 420, 516, 62, '2,000 x 1 = 2,000 lookups', O(3, '@lookup', E, ['3@thousand']), '', SZ(27)) + t.cell(104, 496, 1072, 62, '4,000 + 2,000 = 6,000', O(3, '@six', E, ['3@six']), 'blue', SZ(29, 'blue')) + t.cell(104, 572, 1072, 54, '400,000 / 6,000 = 67 times', O(4, '@sixty', E, ['4@sixty']), 'ok', SZ(26, 'ok'));
    // the reason, for one post
    s += t.panel(80, 360, 1120, 280, 'One post and its 100 reads', O(5, 0, 7), 24) + p(t.pic(160, 510, 84, 58, 'any'), O(5, 0, 7)) + t.tx(160, 566, '1 post', O(5, 0, 7), SM(21)); for (i = 0; i < 10; i++) for (j = 0; j < 10; j++) g += t.mph(250 + j * 22, 420 + i * 21.6, .55, 'wait'); s += p(g, O(5, '@hundred', 7));
    var two = function (y, a, b, kind, o, o2) { return part(t.hl(500, y, 676, 100) + t.box(500, y, 676, 100, '', 12) + text(520, y + 36, a, SZ(22)), KP(t.now0(o))) + t.tx(520, y + 80, b, o2, SZ(28, kind)); };
    s += two(412, 'collect', '100 x 200 = 20,000 lookups', 'bad', O(5, '@collect', 7), O(5, '@twenty', 7)) + two(526, 'copy', '200 copies', 'ok', O(6, '@copy', 7), O(6, '@copies', '6@one')) + t.tx(520, 606, '200 copies + 100 lookups = 300', O(6, '@one', 7), SZ(28, 'ok'));
    // the other way round
    (function (Y) {
    s += t.panel(80, 200, 1120, 280, 'A thermometer: the other way round', O(7, 0), 24) + p('<g class="own"><rect x="140" y="' + (414 - Y) + '" width="26" height="150" rx="13" fill="#fff" stroke="#6E86AB" stroke-width="3"/><circle cx="153" cy="' + (580 - Y) + '" r="25" fill="#C4674F" stroke="#6E86AB" stroke-width="3"/><rect x="147" y="' + (480 - Y) + '" width="12" height="90" rx="6" fill="#C4674F"/></g>', O(7, 0));
    ['19.8', '19.8', '19.9', '20.0', '20.0', '20.1'].forEach(function (v, i) { s += part('<rect class="own" x="' + (236 + i * 84) + '" y="' + (470 - Y) + '" width="76" height="44" rx="8" fill="#E8E0F2" stroke="#84749B" stroke-width="1.800"/>' + text(274 + i * 84, 499 - Y, v, SM(21)), KP(t.now0(O(7, L(7, '@write', i * 120))))); });
    s += t.tx(236, 448 - Y, 'one write in each second', O(7, '@write', 0, ['7@often']), SZ(24)) + t.face(850, 540 - Y, 1.1, 'cu2', O(7, '@read')) + t.tx(906, 488 - Y, 'one read in a day', O(7, '@read', 0, ['7@rarely']), SZ(24)) + t.cell(236, 560 - Y, 940, 58, 'here, collect at each read is better', O(7, '@other', 0, ['7@way']), 'blue', SZ(27, 'blue'));
    })(160);
    return { s: s, dy: 0 };
  };
})();
