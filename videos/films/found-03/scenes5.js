/* Steps 23 to 27: why and not who, a repair with a name, when no retry is right, dos and don'ts, another Friday. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY;
  var sheet = function (x, y, w, h, title, o, z) { return t.sheet(x, y, w, h, o) + (title ? t.tx(x + 24, y + 36, title, Object.assign({}, o, { now: [] }), SZ(z || 23)) : ''); };
  var line = function (d, c, w, dash) { return '<path class="own" d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (dash ? ' stroke-dasharray="' + dash + '"' : '') + '/>'; };
  // the team at the table: five faces. Two of them have a part in the story
  var TEAM = ['Max', t.COL, 'Tom', 'Kate', 'Sam'];
  var team = function (o, now) { var s = ''; TEAM.forEach(function (q, i) { s += t.face(128 + i * 126, 184, .9, q, Object.assign({}, o, { now: now && now[i] || [] })); }); return s + t.tx(128, 214, 'Max', o, SM(21)) + t.tx(254, 214, 'the colleague', o, SM(21)) + t.tx(506, 214, 'the team', o, SM(21)); };
  // the storm: a circle of three arrows
  var storm = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')" fill="none" stroke="#B4553F" stroke-width="5" stroke-linecap="round" stroke-linejoin="round">' + [0, 120, 240].map(function (a) { return '<path transform="rotate(' + a + ')" d="M4,-26 A26,26 0 0 1 25,8 m-10,-5 l10,6 l7,-10"/>'; }).join('') + '</g>'; };
  var QA = [['Why was one server too few?', '500 is less than 800'], ['Why did it grow?', 'the retries had no limit'], ['Why two hours?', 'no graph showed the requests']];

  S[23] = function () {
    var s = '', M = t.movers('s23m');
    s += team(O(0, 0), [['3@max'], ['2@colleague'], ['1@team']]) + part('<g class="own"><rect x="956" y="110" width="76" height="76" rx="9" fill="#fff" stroke="#6E86AB" stroke-width="2.200"/><path d="M956,132 V119 a9,9 0 0 1 9,-9 h58 a9,9 0 0 1 9,9 v13 Z" fill="#4F7FCB"/></g>' + text(994, 172, 'Mon', SM(24)) + text(1052, 142, 'Monday', SZ(24)) + text(1052, 172, 'by day', GR), KP(O(0, 0, 0)));
    s += part(t.hl(80, 244, 1120, 396) + '<rect class="own" x="80" y="244" width="1120" height="396" rx="14" fill="#fff" stroke="#8FA3C4" stroke-width="4"/>' + text(1172, 286, 'The board: Friday, 21:00', { a: 'end', s: 'font-size:24px;font-weight:650' }), KP(t.now0(O(0, 0))));
    s += t.cell(108, 306, 1064, 74, 'Who stopped the server?', O(1, '@who', '3@why'), 'bad', SZ(33, 'bad')) + t.cell(108, 306, 1064, 74, 'Why was it possible?', O(3, '@why', 0, ['3@why']), 'ok', SZ(33, 'ok'));
    // a finger points at one person
    s += M.add('<g class="own" transform="rotate(-90)"><path d="M0,0 h36 m-13,-11 l13,11 l-13,11" fill="none" stroke="#B4553F" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/></g>', [[2, '@colleague', 254, 268, 10], [3, 0, 254, 268, 10, 0]]) + p(t.BAD(288, 236, 12), O(2, '@stop', 3));
    s += t.cell(108, 400, 1064, 70, 'The colleague, for the new version', O(2, '@version', 3), '', SZ(26)) + t.cell(108, 490, 1064, 70, 'this repairs nothing', O(2, '@nothing', 3), 'bad', SZ(26, 'bad'));
    s += t.cell(108, 404, 420, 88, 'next time: a disk breaks', O(3, '@disk', '4@why'), '', SZ(25)) + t.arrow('M540,448 H610', 616, 448, 'r', O(3, '@same', '4@why'), '#C4674F') + part(t.hl(630, 404, 542, 88) + t.box(630, 404, 542, 88, 'bad', 10) + storm(686, 448, .95) + text(732, 457, 'the same storm comes', SZ(25, 'bad')), KP(O(3, '@storm', '4@why')));
    QA.forEach(function (q, i) { var y = 396 + i * 80, b = 4 + i, a = ['@few', '@grow', '@take'][i], r = ['@five', '@retries', '@graph'][i]; s += part(t.hl(108, y, 1064, 68) + t.box(108, y, 1064, 68, '', 10) + text(132, y + 43, q[0], SZ(25)), KP(t.now0(O(b, i ? a : '@why', 0, [b + a])))) + t.tx(620, y + 43, q[1], O(b, r), SZ(25, 'bad')); });
    return t.end(s, 6, [M.go]);
  };

  S[24] = function () {
    var s = '', y = function (i) { return 312 + i * 72; }, F = t.flights('s24');
    s += team(O(0, 0, 5), [[], [], ['4@team']]);
    s += part(t.hl(80, 244, 1120, 300) + '<rect class="own" x="80" y="244" width="1120" height="300" rx="14" fill="#fff" stroke="#8FA3C4" stroke-width="4"/>' + text(108, 288, 'Why was it possible?', SZ(26, 'ok')) + text(620, 288, 'The repair', SZ(26, 'blue')), KP(t.now0(O(0, 0, 5))));
    [['one server was too few', 'a third server', 'next month'], ['the retries had no limit', 'budget, throw old away', 'Max, until Friday'], ['no graph of the requests', 'one graph: both lines', 'the team']].forEach(function (q, i) { s += t.cell(108, y(i), 470, 60, q[0], O(0, 0, 5), 'bad', SZ(23, 'bad')) + t.arrow('M584,' + (y(i) + 30) + ' H604', 610, y(i) + 30, 'r', O(1, L(1, '@repair', i * 220), 5), '#4F7FCB') + t.cell(620, y(i), 320, 60, q[1], O(1, L(1, '@repair', i * 220), 5, i === 1 ? ['1@budget'] : []), 'blue', SZ(23, 'blue')) + part(t.hl(952, y(i), 224, 60) + t.noteG(952, y(i), 224, 60, [q[2]]), KP(t.now0(O(1, i === 1 ? '@until' : L(1, '@date', i * 120), 5, i === 1 ? ['1@until'] : [])))); });
    s += part(t.hl(80, 566, 480, 72) + t.box(80, 566, 480, 72, 'off', 12) + text(320, 611, '“Be more careful”', SM(26, 'gone')) + line('M206,604 H434', '#B4553F', 4), KP(t.now0(O(2, 0, 5, ['2@careful'])))) + t.cell(580, 566, 620, 72, 'tomorrow another person sits there', O(2, '@tomorrow', '3@called'), '', SZ(25));
    s += part(t.hl(580, 566, 620, 72) + t.box(580, 566, 620, 72, 'blue', 12) + text(600, 611, 'blameless review', SZ(29, 'blue')) + text(840, 610, 'finds the gap, not the person', SZ(23, 'blue')), KP(t.now0(O(3, '@called', 5, ['3@blameless', '3@gap']))));
    s += p('<path class="own" d="M730,118 h420 a14,14 0 0 1 14,14 v56 a14,14 0 0 1 -14,14 h-420 a14,14 0 0 1 -14,-14 v-14 l-22,-14 l22,-12 v-16 a14,14 0 0 1 14,-14 z" fill="#DDF0E5" stroke="#79AF8E" stroke-width="2"/>' + text(940, 169, 'we can say what happened', SM(25, 'ok')), O(4, '@hide', 5));
    // the money goes back: a list of payments that were made too late
    s += sheet(80, 104, 540, 536, 'payments made too late', O(5, 0), 25) + sheet(660, 104, 540, 536, 'guests who paid in cash', O(5, 0), 25);
    [['payment 7001', '23 dollars', t.GUEST], ['payment 7214', '41 dollars', 'cu23'], ['payment 7390', '18 dollars', 'cu22']].forEach(function (q, i) { var yy = 168 + i * 124; s += part(t.hl(104, yy, 492, 100) + t.box(104, yy, 492, 100, '', 12) + text(128, yy + 58, q[0], SZ(25)) + text(430, yy + 58, q[1], SZ(25)), KP(t.now0(O(5, L(5, '@finds', i * 200))))) + part(t.box(684, yy, 492, 100, '', 12), KP(O(5, 0))) + t.face(742, yy + 88, .86, q[2], O(5, 0)) + t.tx(800, yy + 58, '+ ' + q[1], O(5, L(5, '@gives', 620 + i * 260)), SZ(27, 'ok')) + p(t.GOOD(1140, yy + 50, 16), O(5, L(5, '@gives', 620 + i * 260))); F.add(5, L(5, '@gives', i * 260), '<g class="own"><rect x="-46" y="-24" width="92" height="48" rx="6" fill="#DDF0E5" stroke="#3F8F5F" stroke-width="2.200"/><circle r="13" fill="#fff" stroke="#3F8F5F" stroke-width="2"/></g>' + text(0, 7, '$', SM(20, 'ok')), 'M560,' + (yy + 50) + ' H860', 560); });
    s += t.tx(104, 576, 'three examples of the list', O(5, '@finds'), GR) + t.tx(684, 576, 'the money goes back', O(5, '@gives'), SZ(24, 'ok'));
    return F.out({ s: s, dy: 0 }, 5);
  };

  S[25] = function () {
    var s = '', F = t.flights('s25'), X = [80, 464, 848], W = 352;
    ['a clear no', 'no number', 'two times retries'].forEach(function (n, i) { var b = i + 1; s += part(t.hl(X[i], 104, W, 356) + '<rect class="sheet" x="' + X[i] + '" y="104" width="' + W + '" height="356" rx="16"/>' + t.numG(X[i] + 36, 140, i + 1) + text(X[i] + 64, 149, n, SZ(26)), KP(t.now0(O(b, i ? 0 : '@wrong', 0, [[b + '@clear'], [b + '@number'], [b + '@retries']][i])))); });
    // 1: the same question, the same no
    [[0, '@answer'], [1, '@stays']].forEach(function (q, j) { var y = 184 + j * 104; s += t.req1(178, y + 22, 148, j ? 'retry' : 'request', O(1, q[1]), 'blue') + t.arrow('M260,' + (y + 22) + ' H284', 290, y + 22, 'r', O(1, q[1]), '#5F7FB8') + t.cell(298, y, 114, 44, 'no', O(1, q[1]), 'bad', SZ(24, 'bad')) + t.tx(104, y + 74, j ? 'again: not enough money' : 'not enough money', O(1, j ? '@stays' : '@enough'), SZ(21)); });
    s += t.cell(104, 396, 304, 46, 'it stays no', O(1, '@stays'), 'bad', SZ(23, 'bad'));
    // 2: no number, so two payments
    [0, 1].forEach(function (j) { var y = 184 + j * 80; s += t.req1(562, y + 22, 148, j ? 'retry' : 'request', O(2, j ? '@two' : '@request'), 'blue') + t.cell(648, y, 144, 44, 'no number', O(2, j ? '@two' : '@own'), 'off', SZ(21, 'off')); }); s += t.tx(640, 372, '40 + 40 dollars', O(2, '@two'), SM(29, 'bad')) + t.cell(488, 396, 304, 46, 'the guest pays two times', O(2, '@times'), 'bad', SZ(22, 'bad'));
    // 3: each one of two becomes four
    s += p(t.mph(880, 262, 1.9, 'wait'), O(3, 0)) + part(t.box(960, 232, 100, 60, 'fp', 10) + text(1010, 269, 'program', SM(20.5, 'fp')), KP(O(3, '@program'))) + part(k.known('rack', 1160, 262, 56), KP(O(3, '@behind')));
    s += p([0, 1].map(function (j) { return line('M902,' + (252 + j * 22) + ' H950', '#2F62C4', 3.4); }).join(''), O(3, '@yours')) + p([0, 1, 2, 3, 4, 5, 6, 7].map(function (j) { return line('M1068,' + (222 + j * 11.6) + ' H1122', j < 2 ? '#2F62C4' : '#C4573F', 3); }).join(''), O(3, '@multiply')) + t.tx(1024, 200, 'you: 1 retry. It: 3 retries', O(3, '@sends'), SM(21)) + t.tx(1024, 372, '2 x 4 = 8 requests', O(3, '@multiply'), SM(27, 'bad')) + t.cell(872, 396, 304, 46, 'your retries multiply', O(3, '@multiply'), 'bad', SZ(23, 'bad'));
    s += t.two(80, 496, 1120, 120, 'When is a retry wrong?', 'three cases', O(0, 0, 4), 'blue', [30, 23]);
    // one small script
    s += t.sheet(80, 480, 1120, 158, O(4, 0, 0, ['4@script'])) + p(k.known('shell', 160, 559, 70) + text(216, 552, 'one small script', SZ(25)) + text(216, 584, 'one server', GR), O(4, '@small')) + part(k.known('rack', 760, 559, 70), KP(O(4, '@server'))) + t.cell(840, 520, 336, 76, 'no budget needed', O(4, '@needs'), 'ok', SZ(26, 'ok'));
    s += [0, 1, 2].map(function (j) { return p(t.mailG('', 46, 'ok').replace(/<text[^>]*><\/text>/, '').replace('<g class="own">', '<g class="own" transform="translate(' + (450 + [0, 62, 168][j]) + ' 554)">'), O(5, L(5, '@three', j * 200))); }).join('') + p(line('M424,594 H700 m-12,-9 l12,9 l-12,9', '#3F8F5F', 3.4), O(5, '@three')) + t.tx(560, 626, '2 or 3 retries with a pause', O(5, '@pause'), SM(20.5, 'ok'));
    return F.out({ s: s, dy: 0 }, 5);
  };

  S[26] = function () {
    var s = '', row = function (x, y, pic, a, b, o, kind) { var c = C[kind]; return part(t.hl(x, y, 552, 146) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="552" height="146" rx="14"/><rect class="own" x="' + (x + 12) + '" y="' + (y + 12) + '" width="130" height="122" rx="10" fill="' + c[0] + '"/>' + pic(x + 77, y + 73) + text(x + 164, y + 64, a, SZ(26)) + text(x + 164, y + 98, b, { s: 'font-size:22px;fill:#4A5670' }), KP(t.now0(o))); };
    var hd = function (x, a, o, kind) { return p((kind === 'ok' ? t.GOOD : t.BAD)(x + 20, 124, 17) + text(x + 50, 133, a, SZ(29, kind)), o); };
    s += hd(80, 'Do', O(0, 0), 'ok') + hd(648, 'Do not', O(4, 0), 'bad');
    s += row(80, 160, function (x, y) { return t.stcG(x, y, 40, 12, 10) + line('M' + x + ',' + y + ' L' + (x + 34) + ',' + (y - 20), '#B4553F', 5); }, 'Give each wait a timeout', 'no answer looks like a slow one', O(1, '@timeout'), 'ok');
    s += row(80, 322, function (x, y) { return t.jarG(x, y + 4, 1.15, t.coinG(-12, 26, 9) + t.coinG(10, 26, 9) + t.coinG(-1, 10, 9)); }, 'Count retries in one place', 'no phone sees the others', O(2, '@count'), 'ok');
    s += row(80, 484, function (x, y) { return '<g class="own"><rect x="' + (x - 24) + '" y="' + (y - 44) + '" width="48" height="40" rx="6" fill="#E3E7EF" stroke="#8A94A6" stroke-width="2.200"/></g>' + t.basketG(x, y + 16, 1.25); }, 'Throw old requests away', 'they take the time of the new ones', O(3, '@throw'), 'ok');
    // what each "do" means, in one picture
    var pic = function (b) { return t.sheet(648, 160, 552, 308, O(b, 0, b + 1)); }, i;
    s += pic(1) + t.bigPh(684, 184, 150, 260, [[1, 0, 'one moment', 'wait'], [1, '@answer', 'gave up', 'gone'], [2, 0, null]]) + t.cell(866, 204, 304, 64, 'lost?', O(1, '@answer', 2), '', SZ(26)) + t.cell(866, 282, 304, 64, 'or only slow?', O(1, '@slow', 2), '', SZ(26)) + t.cell(866, 360, 304, 64, 'after 2 seconds: stop', O(1, '@timeout', 2), 'ok', SZ(24, 'ok'));
    s += pic(2) + p([0, 1, 2, 3].map(function (i) { return t.mph(704, 200 + i * 76, 1.7, 'wait') + line('M732,' + (200 + i * 76) + ' C820,' + (200 + i * 76) + ' 820,314 904,314', '#8FA3C4', 3, '3 9'); }).join(''), O(2, 0, 3)) + part(t.head({ x: 920, y: 200, w: 240, h: 228 }, 'front program', 'fp') + t.jarG(1040, 338, 1.7, t.coinG(-14, 24, 11) + t.coinG(12, 24, 11) + t.coinG(-2, 6, 11)), KP(t.now0(O(2, '@where', 3, ['2@together']))));
    s += pic(3) + p([0, 1, 2, 3, 4, 5].map(function (i) { return '<rect class="own" x="' + (1108 - i * 84) + '" y="200" width="70" height="70" rx="9" fill="' + (i < 4 ? '#E3E7EF' : '#DCE7FA') + '" stroke="' + (i < 4 ? '#8A94A6' : '#2F62C4') + '" stroke-width="2.400"/>'; }).join(''), O(3, 0, 4)) + p(line('M850,292 V304 H1178 V292', '#8A94A6', 3) + line('M1014,304 V340 m-9,-10 l9,10 l9,-10', '#8A94A6', 3.4) + t.basketG(1014, 392, 1.7), O(3, '@away', 4)) + t.tx(724, 312, 'new', O(3, '@new', 4), SM(23, 'blue')) + t.tx(1110, 402, 'old', O(3, '@old', 4), SM(23, 'gone'));
    s += row(648, 160, function (x, y) { return storm(x, y, 1.55); }, 'Retries with no limit', 'the queue stays full after the fault', O(4, '@send'), 'bad');
    s += row(648, 322, function (x, y) { return t.mph(x - 32, y, 2, 'paid') + t.row8(x + 2, y - 20, 'gone', 7, .62) + t.row8(x + 2, y + 16, 'gone', 7, .62); }, 'Trust a test with one phone', 'the storm comes only with many', O(5, '@trust'), 'bad');
    s += row(648, 484, function (x, y) { return '<path class="own" d="M' + (x - 34) + ',' + y + ' h58 m-18,-16 l18,16 l-18,16" fill="none" stroke="#B4553F" stroke-width="9" stroke-linecap="round" stroke-linejoin="round"/>'; }, 'Ask who did it', 'ask why it was possible', O(6, '@who'), 'bad');
    return { s: s, dy: 0 };
  };

  S[27] = function () {
    var s = '', F = t.flights('s27'), E = 4;
    s += t.stage(O(0, 0, E), { bare: 1, nob: 1 }) + t.jarIn(O(0, 0, E), O(0, 0, E)) + t.clock([[0, 0, 'Friday, 21:00'], [3, 0, 'Friday, 21:01'], [E, 0, null]]) + t.wb(O(0, 0, E)) + t.w4(O(0, 0, E)) + t.arrow('M886,190 C910,190 906,156 932,156', 937, 156, 'r', O(0, 0, '1@stops'), '#5F7FB8') + t.arrow('M886,190 C910,190 906,156 932,156', 937, 156, 'r', O(3, 0, E), '#5F7FB8');
    s += t.srv(1, [[0, 0, 'works', ''], [1, '@stops', 'stopped: 30 s', 'off', ['1@stops']], [3, 0, 'works again', ''], [E, 0, null]]) + t.srv(2, [[0, 0, 'works', '', ['1@two']], [E, 0, null]]) + t.cap([[0, 0, 'still two servers', '', ['1@two']], [1, '@stops', 'only 500 now'], [3, 0, 'together: 1,000'], [E, 0, null]]);
    s += t.reqs([[0, 0, '800 requests', 'blue'], [2, 0, '880 requests', 'blue'], [3, 0, '800 requests', 'blue'], [E, 0, null]]) + t.goods([[0, 0, '800 good', 'ok'], [1, '@stops', null], [2, '@five', '500 good', 'ok'], [3, 0, '1,000 good', 'ok'], [3, '@eight', '800 good', 'ok', ['3@eight']], [E, 0, null]]) + t.look8([[0, 0, 'paid'], [2, '@some', [5, 'paid', 'gone']], [3, '@eight', 'paid'], [E, 0, null]]);
    s += t.waits([[0, 0, '0 wait'], [2, 0, '1,761 wait'], [3, 0, '1,560 wait'], [3, '@eight', '0 wait', 'ok'], [E, 0, null]]) + t.fill([[2, 0, [1761, 800]], [3, 0, [1560, 1560]], [3, '@eight', [0]], [E, 0, [0]]]);
    t.many(4, 340, function (i, d) { t.back(F, 2, L(2, '@down', d), 'ok', 650); t.back(F, 3, L(3, '@eight', d), 'ok', 650); });
    var G = t.graph({ id: 's27', X: [-20, 70], max: 1200, ys: [0, 500, 800], ticks: [[0, '21:00'], [30, '30 s'], [60, '21:01']] });
    s += G.base(O(0, 0, E)) + G.name('req', O(0, 0, E)) + G.name('good', O(0, 0, E)) + G.line([[-20, 800], [0, 800]], 'req', O(0, 0, E), 1) + G.line([[-20, 790], [0, 790]], 'good', O(0, 0, E), 1) + G.band(0, 30, 0, O(1, '@thirty', E)) + G.line([[0, 800], [4, 800], [6, 880], [30, 880]], 'req', O(2, 0, E)) + G.line([[0, 790], [0, 500], [30, 500]], 'good', O(2, '@goes', E)) + G.say(15, 500, '500', O(2, '@five', E), 'ok', 'middle', 28) + G.line([[30, 880], [31, 800], [70, 800]], 'req', O(3, 0, E)) + G.line([[30, 500], [30, 1000], [38, 1000], [39, 790], [70, 790]], 'good', O(3, 0, E)) + G.say(54, 800, '800', O(3, '@eight', E), 'ok', 'middle', 30);
    s += t.sheet(584, 364, 616, 276, O(0, 0, E)) + t.who(608, 378, 'Max', 'Max', 'two Fridays later', O(0, 0, E, ['3@max'])) + part(t.hl(608, 498, 568, 62) + t.box(608, 498, 568, 62, '', 10) + text(632, 537, 'a third server:', SZ(24)) + text(1152, 537, 'next month', { a: 'end', s: 'font-size:24px;font-weight:650;fill:#4A5670' }), KP(t.now0(O(0, 0, '2@some', ['1@still'])))) + t.who(608, 470, t.GUEST, 'Some guests', 'get no answer, for 30 seconds', O(2, '@some', 3)) + t.cell(608, 562, 568, 58, 'some get no answer, most are paid', O(2, '@answer', 3), 'late', SZ(24, 'late'));
    // Max closes his laptop; the guest pays
    s += p('<g class="own"><rect x="1000" y="386" width="120" height="76" rx="8" fill="#fff" stroke="#46536E" stroke-width="5"/><path d="M984,466 h152 l-8,11 h-136 Z" fill="#A9B4C8" stroke="#46536E" stroke-width="2"/></g>', O(0, 0, '3@closes')) + p('<g class="own"><path d="M988,458 h144 a5,5 0 0 1 5,5 v3 h-154 v-3 a5,5 0 0 1 5,-5 Z" fill="#DDE4EF" stroke="#46536E" stroke-width="2.400"/><path d="M984,466 h152 l-8,11 h-136 Z" fill="#A9B4C8" stroke="#46536E" stroke-width="2"/></g>', O(3, '@closes', E)) + t.who(608, 500, t.GUEST, 'The guest', 'presses “pay”', O(3, 0, E)) + t.cell(900, 506, 276, 76, 'paid', O(3, '@eight', E), 'ok', SZ(32, 'ok'));
    // your turn
    var ln = function (y, a, o) { return part(t.hl(180, y, 920, 78) + t.box(180, y, 920, 78, 'blue', 12) + text(212, y + 49, a, SZ(27, 'blue')) + line('M' + (230 + k.tw2(a, 27, 650) * 1.03) + ',' + (y + 55) + ' H1068', '#5F7FB8', 2.6, '3 8'), KP(t.now0(o))); };
    s += t.sheet(120, 104, 1040, 534, O(4, 0)) + t.tx(180, 168, 'Your turn', O(4, 0), SZ(40)) + part(t.hl(180, 200, 920, 82) + t.box(180, 200, 920, 82, '', 12) + k.known('find', 226, 241, 46) + text(268, 250, 'find the word “retry” in your own code', SZ(27)), KP(t.now0(O(4, '@search', 0, ['4@retry']))));
    s += ln(298, 'requests for one call:', O(5, '@requests', 0, ['5@requests'])) + ln(430, 'calls in one second:', O(5, '@calls', 0, ['5@calls'])) + part('<circle class="own" cx="640" cy="403" r="19" fill="#33456B"/>' + text(640, 411, '×', { a: 'middle', s: 'font-size:26px;font-weight:700;fill:#fff' }), KP(t.now0(O(6, '@multiply'))));
    s += t.cell(180, 528, 450, 88, 'more than the server can do?', O(6, '@more', 0, ['6@more']), 'late', SZ(25, 'late')) + t.arrow('M640,572 H658', 664, 572, 'r', O(6, '@give'), '#3F8F5F') + part(t.hl(672, 528, 428, 88) + t.box(672, 528, 428, 88, 'ok', 12) + t.jarG(724, 572, .8, t.coinG(-10, 26, 9) + t.coinG(10, 26, 9)) + text(776, 581, 'give them a budget', SZ(27, 'ok')), KP(t.now0(O(6, '@give', 0, ['6@budget']))));
    return F.out({ s: s, dy: 0 }, 6);
  };
})();
