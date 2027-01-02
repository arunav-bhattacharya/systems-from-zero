/* Steps 2 to 4: one queue for all copies; the newspaper: to each door, or on one board; where Postly is different. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY;

  S[2] = function () {
    var s = '', F = t.flights('s2'), i, X = 620, W = 580, srv = function (i) { return [972 + (i % 2) * 112, 410 + (i >> 1) * 92]; };
    s += t.who(80, 104, 'Emma', 'Emma', 'developer at Postly', O(0, 0, 0, ['1@emma']));
    s += t.face(118, 306, .84, 'cu8', O(1, '@david', 0, ['1@david'])) + part(t.hl(180, 232, 400, 74) + '<path class="own" d="M194,232 H566 a14,14 0 0 1 14,14 V292 a14,14 0 0 1 -14,14 H194 a14,14 0 0 1 -14,-14 V284 L164,276 L180,264 V246 a14,14 0 0 1 14,-14 Z" fill="#DCE7FA" stroke="#8FA9D6" stroke-width="2"/>' + text(380, 277, '5 minutes for 5 friends?', SM(25, 'blue')), KP(t.now0(O(1, '@wrote', 0, ['1@why']))));
    // the servers, green
    s += t.panel(950, 364, 250, 276, 'four servers', O(2, '@servers', 0, ['2@servers', '6@four']));
    for (i = 0; i < 4; i++) { var q = srv(i); s += p(t.box(q[0], q[1], 100, 82, '', 10) + k.known('rack', q[0] + 36, q[1] + 41, 48), O(2, L(2, '@servers', i * 120))) + p(t.GOOD(q[0] + 78, q[1] + 41, 13), O(2, '@green')); }
    s += t.tx(1075, 622, '10,000 in a second', O(6, '@ten', 0, ['6@ten']), SM(21, 'blue'));
    s += part(t.hl(X, 104, W, 90) + t.box(X, 104, W, 90, '', 14) + t.stcG(X + 52, 149, 26, 1, 0) + text(X + 96, 158, 'the last hour', SZ(25)) , KP(t.now0(O(2, '@last', 3)))) + t.cell(X + 330, 122, 226, 54, 'all servers worked', O(2, '@worked', 3), 'ok', SZ(22, 'ok'));
    // what a follower is, and a copy for each one
    s += t.panel(X, 104, W, 236, 0, O(3, 0, 7)) + p(t.postG(X + 24, 124, 196, 196, 'cu9', 'Ana', 'sun', 0, 'a new post'), O(3, '@posts', 7));
    for (i = 0; i < 3; i++) { var y = 164 + i * 66; s += t.face(X + 386, y + 26, .62, ['cu22', 'cu15', 'cu20'][i], O(3, L(3, '@person', i * 130), 7)) + p(t.path('M' + (X + 232) + ',222 C' + (X + 290) + ',222 ' + (X + 290) + ',' + y + ' ' + (X + 344) + ',' + y, '#8FA3C4', 2.6, '3 9'), O(3, '@gets', 7)) + t.tx(X + 426, y + 7, 'follower', O(3, '@follower', 7, ['3@follower']), SZ(21, 'blue')) + part(t.hl(X + 521, y - 14, 42, 28) + t.pic(X + 542, y, 42, 28, 'sun'), KP(O(3, t.at(3, L(3, '@copies') + 700, '@copies') + i * 260, 7))); F.add(3, L(3, '@copies', i * 260), t.pic(0, 0, 42, 28, 'sun'), 'M' + (X + 200) + ',222 C' + (X + 290) + ',222 ' + (X + 290) + ',' + (y - 26) + ' ' + (X + 420) + ',' + (y - 26) + ' H' + (X + 510) + ' L' + (X + 542) + ',' + y, 900); }
    s += t.tx(X + 542, 139, 'copies', O(3, '@copies', 7), SM(20.5));
    // the queue, from the side
    var QX = 80, QY = 420, QW = 832; s += t.panel(80, 364, 850, 276, 'one queue', O(4, '@queue', 0, ['4@queue'])) + t.tx(908, 400, 'the servers take here', O(4, '@queue'), { a: 'end', s: 'font-size:20.5px;fill:#4A5670' });
    s += p('<rect class="own" x="96" y="' + QY + '" width="818" height="98" rx="12" fill="#FBFCFE" stroke="#8FA3C4" stroke-width="2.200"/>', O(4, '@queue')) + part('<rect class="hl" x="262" y="' + (QY + 2) + '" width="650" height="94" rx="10"/>' + t.markG(906, QY + 4, 300, '#2F62C4', 21.4, 7), KP(t.now0(O(4, '@three', 0, ['4@three', '7@three'])))) + part('<rect class="hl" x="196" y="' + (QY + 2) + '" width="44" height="94" rx="8"/>' + t.cardsG(203, QY + 7, 5), KP(t.now0(O(5, '@five', 0, ['5@five']))));
    s += p(t.path('M272,530 V538 H906 V530', '#2F62C4', 3), O(4, '@million')) + t.tx(589, 568, 'the singer: 3,000,000 copies', O(4, '@million'), SM(24, 'blue')) + p(t.path('M203,530 V538 H233 V530', '#2F7D55', 3), O(5, '@five')) + t.tx(176, 568, 'David: 5 copies', O(5, '@five'), SM(22, 'ok')) + t.tx(104, 618, '1 mark = 10,000 copies', O(4, '@three'), GR) + t.tx(372, 618, '1 card = 1 copy', O(5, '@five'), GR) + t.arrow('M918,469 H940', 946, 469, 'r', O(6, '@make'), '#5F7FB8');
    // the calculation
    s += t.panel(X, 104, W, 236, 'How long do five copies wait?', O(7, 0, 8)) + t.cell(X + 24, 156, W - 48, 50, '3,000,000 / 10,000', O(7, '@divided', 8), '', SZ(26)) + t.cell(X + 24, 214, W - 48, 50, '= 300 seconds', O(7, '@hundred', 8, ['7@hundred']), 'blue', SZ(26, 'blue')) + t.cell(X + 24, 272, W - 48, 50, '300 / 60 = 5 minutes', O(7, '@five', 8, ['7@minutes']), 'bad', SZ(26, 'bad'));
    s += part(t.hl(X, 104, W, 236) + t.box(X, 104, W, 236, 'blue', 16) + t.pic(X + 150, 222, 150, 100, 'singer') + t.askG(X + 268, 222, 46) + text(X + 344, 214, 'Why does it make', SZ(25, 'blue')) + text(X + 344, 248, 'copies at all?', SZ(25, 'blue')), KP(t.now0(O(8, 0, 0, ['8@why']))));
    return F.out({ s: s, dy: 0 }, 8);
  };

  var H = [[392, 262], [640, 210], [890, 262], [1080, 408], [890, 560], [392, 560]], TONE = ['brick', 'sage', 'teal', 'olive', 'sage', 'teal'], door = function (i) { return [H[i][0] - 30, H[i][1] + 22]; };
  S[3] = function () {
    var s = '', M = t.movers('s3m'), i, E = '6@three', ob = function (n, x, y, z, o, op) { return part(k.halo(x, y, 44 * z, 22 * z) + k.draw(n, x, y, z, op || {}), KP(o)); };
    var count = function (x, name, list, o) { return part(t.hl(x, 104, 290, 76) + t.box(x, 104, 290, 76, '', 14) + text(x + 18, 149, name, SZ(21)), KP(t.now0(o))) + t.seq(list, function (v, o2, kind) { return part(text(x + 262, 153, v, { a: 'middle', s: 'font-size:32px;font-weight:700;fill:' + C[kind || ''][2] }), KP(o2)); }); };
    s += part('<g class="obj">' + PRO.shadow(640, 380, -118, 118, -82, 82) + PRO.box(640, 380, -118, 118, -82, 82, 0, 6, { t: '#F1ECE2', l: '#DCD5C6', r: '#CBC2B0' }) + '</g>', KP(O(0, 0, E)));
    s += ob('HomeHouse', 184, 372, 1.25, O(0, 0, 0, ['1@newspaper', '2@newspaper']), { tone: 'navy', flats: 1 }) + part(k.label(184, 440, 'The newspaper'), { on: 0, cls: 'keep' });
    H.forEach(function (h, i) { s += ob('HomeHouse', h[0], h[1], 1.1, O(1, L(1, '@town', i * 70), E), { tone: TONE[i] }); });
    // way one: a paper at each door
    var D = H.map(function (h, i) { return door(i); }), T1 = [[1, '@carries'], [1, '@each#2'], [1, '@door'], [2, '@reader+900'], [2, '@pays'], [2, '@door']];
    D.forEach(function (d, i) { s += part(k.draw('Newspaper', d[0] - 4, d[1] + 8, .82), KP(O(T1[i][0], L(T1[i][0], T1[i][1], 560), 3))); });
    s += count(80, 'walks of the newspaper', [[1, '@somebody', '0']].concat(T1.map(function (q, i) { return [q[0], q[1].replace(/\+\d+/, '') + '+' + (560 + (+(/\+(\d+)/.exec(q[1]) || [0, 0])[1])), String(i + 1)]; })).concat([[3, 0, '0'], [3, '@one', '1', 'ok', ['3@walk']], [4, 0, null]]), O(1, '@somebody', 4, ['2@pays']));
    s += M.add(k.draw('Figure', 0, 0, 1, { who: 'cu24', nr: 4 }), [[1, '@somebody', 296, 446, 10]].concat([[330, 330], [576, 276], [818, 330], [1010, 486], [812, 622], [320, 622]].map(function (q, i) { return [T1[i][0], T1[i][1], q[0], q[1], 620]; })).concat([[3, '@newspaper', 320, 560, 300], [3, '@hangs', 590, 470, 700], [4, 0, 590, 470, 10, 0]]));
    s += ob('Figure', 340, 300, .8, O(2, '@reader', 3, ['2@reader']), { who: 'cu20', nr: 2 }) + t.cell(284, 322, 176, 36, 'reader: no work', O(2, '@no', 3), 'ok', SZ(21, 'ok'));
    // way two: one paper on the board
    s += part(k.halo(656, 392, 60, 30) + k.draw('PaperBoard', 656, 392, 1.3), KP(O(3, '@board', E, ['3@board']))) + p(k.draw('PaperBoard', 656, 392, 1.3, { paper: 1 }), O(3, '@hangs+900', E)) + part(k.label(640, 526, 'One board on the square'), { on: 3, off: 5, cls: 'keep', wait: '@board' });
    [[560, 420], [600, 452], [640, 476], [740, 420], [700, 452], [540, 466]].forEach(function (q, i) { s += M.add(k.draw('Figure', 0, 0, .78, { who: ['cu20', 'cu15', 'cu22', 'cu21', 'cu25', 'cu3'][i], nr: 1 }), [[4, L(4, '@reader', i * 60), D[i][0] - 4, D[i][1] + 14, 10], [4, L(4, '@walk', i * 90), q[0], q[1] + 20, 900], [4, L(4, '@each#2', i * 60), D[i][0] - 4, D[i][1] + 14, 600], [5, 0, D[i][0], D[i][1], 10, 0]]); });
    s += count(910, 'walks of the readers', [[4, '@now', '0'], [4, '@walk', '6'], [4, '@time', '12', 'bad', ['4@time']], [5, 0, null]], O(4, '@now', 5));
    // five neighbours
    D.slice(0, 5).forEach(function (d, i) { s += part(k.draw('FloorLetter', d[0] - 8, d[1] + 14, 1.7), KP(O(5, L(5, '@neighbours', i * 90), E))) + p(t.GOOD(H[i][0] + 6, H[i][1] - 66, 15), O(5, L(5, '@doors', i * 110), E)); });
    s += t.cell(80, 104, 420, 60, 'Which way is better?', O(5, 0, '5@letter'), 'blue', SZ(25, 'blue')) + t.cell(80, 104, 420, 60, 'a letter to five neighbours: 5 doors', O(5, '@letter', E, ['5@five']), 'ok', SZ(23, 'ok'));
    // three million doors: rows up to the horizon
    var far = '', rows = [[236, .2, 27], [262, .27, 22], [296, .36, 17], [340, .48, 13], [398, .64, 10], [474, .84, 8], [574, 1.08, 6]]; rows.forEach(function (r, j) { for (i = 0; i < r[2]; i++) { var gx = 860 / r[2]; far += k.draw('FarHouse', 372 + gx * (i + .5) - (j % 2 ? 0 : gx * .12), r[0], r[1], { tone: TONE[(i * 5 + j * 2) % 4] }); } });
    s += p(far, O(6, '@three')) + t.cell(372, 112, 420, 64, '3,000,000 doors', O(6, '@million', 0, ['6@million']), 'bad', SZ(30, 'bad')) + ob('Figure', 118, 600, 1.25, O(6, '@one', 0, ['6@one']), { who: 'cu24', nr: 3 }) + ob('PaperHeap', 216, 606, 1.7, O(6, '@one'), { n: 16 }) + ob('PaperHeap', 276, 636, 1.5, O(6, '@one'), { n: 11 }) + t.cell(812, 112, 388, 64, 'never in one morning', O(6, '@never'), 'bad', SZ(26, 'bad'));
    return t.end(s, 6, [M.go]);
  };

  S[4] = function () {
    var s = '', E = '5@build', X2 = 660, W = 540, y = [156, 292], i;
    var half = function (x, name, o) { return part(t.hl(x, 104, W, 316) + '<rect class="sheet" x="' + x + '" y="104" width="' + W + '" height="316" rx="18"/>' + text(x + 22, 139, name, SZ(24)), KP(t.now0(o))); };
    var cellp = function (x, y, h, o, g) { return part(t.hl(x + 16, y, W - 32, h) + t.box(x + 16, y, W - 32, h, 'off', 12).replace('stroke-dasharray="7 6"', '') + g, KP(t.now0(o))); };
    s += half(80, 'The newspaper', O(0, 0, E)) + half(X2, 'Postly', O(1, 0, E, ['1@postly']));
    s += cellp(80, y[0], 124, O(0, 0, E, ['1@paper']), k.draw('HomeHouse', 168, 232, .95, { tone: 'brick' }) + k.draw('Newspaper', 138, 262, .8) + text(246, 212, 'a paper', SZ(25)) + text(246, 244, 'at each door', SZ(25)));
    s += cellp(X2, y[0], 124, O(1, '@copy', E, ['1@copy']), [0, 1, 2].map(function (i) { return t.bigP(X2 + 34 + i * 62, 168, 52, 100, t.pic(X2 + 60 + i * 62, 214, 38, 26, 'any')); }).join('') + text(X2 + 232, 212, 'a copy', SZ(25)) + text(X2 + 232, 244, 'for each follower', SZ(25)));
    s += cellp(80, y[1], 112, O(0, 0, E, ['2@board']), k.draw('PaperBoard', 168, 386, .84, { paper: 1 }) + text(246, 342, 'one paper', SZ(25)) + text(246, 374, 'on the square', SZ(25))) + cellp(X2, y[1], 112, O(2, 0, E, ['2@post']), t.box(X2 + 34, 304, 176, 88, 'rec', 10) + t.pic(X2 + 122, 348, 80, 54, 'any') + text(X2 + 232, 342, 'one post', SZ(25)) + text(X2 + 232, 374, 'in one place', SZ(25)));
    [['@copy', 218], ['@one', 348]].forEach(function (q, i) { s += p('<path class="own" d="M604,' + q[1] + ' H676" stroke="#4F7FCB" stroke-width="4" stroke-linecap="round"/><circle class="own" cx="604" cy="' + q[1] + '" r="6" fill="#4F7FCB"/><circle class="own" cx="676" cy="' + q[1] + '" r="6" fill="#4F7FCB"/>', O(i + 1, q[0], E)); });
    // one day: the newspaper one time, the app again and again
    s += t.cell(80, 436, 1120, 64, 'Two ways for one app. Which one is better for Postly?', O(2, '@square', 3), 'blue', SZ(25, 'blue'));
    var lo = function (x, o) { return t.sheet(x, 436, W, 204, o); }, x1 = 236, DX = X2 + 130, DW = 384;
    s += lo(80, O(3, 0, E)) + p('<rect class="own" x="104" y="470" width="96" height="104" rx="10" fill="#fff" stroke="#6E86AB" stroke-width="2.200"/><path class="own" d="M104,496 V480 a10,10 0 0 1 10,-10 h76 a10,10 0 0 1 10,10 v16 Z" fill="#4F7FCB"/>' + text(152, 548, 'one', SM(22)) + text(152, 604, 'day', SM(21)), O(3, '@day', E)) + part(k.halo(300, 556, 50, 25) + k.draw('Newspaper', 300, 560, 1.5), KP(O(3, '@newspaper', E))) + t.tx(372, 536, 'read', O(3, '@read', E), SZ(25)) + t.tx(372, 572, 'one time in a day', O(3, '@one#2', E, ['3@time']), SZ(25, 'blue'));
    s += lo(X2, O(4, 0, E)) + p(t.bigP(X2 + 22, 458, 84, 162, t.pic(X2 + 64, 536, 62, 42, 'any')), O(4, '@app', E));
    s += p(t.path('M' + DX + ',536 H' + (DX + DW), '#8FA3C4', 3) + text(DX, 566, 'morning', { s: 'font-size:20px;fill:#4A5670' }) + text(DX + DW, 566, 'night', { a: 'end', s: 'font-size:20px;fill:#4A5670' }), O(4, '@app', E));
    for (i = 0; i < 9; i++) s += p(t.path('M' + (DX + 20 + i * 42 + (i * 7 % 5) * 3) + ',536 v-34', '#2F62C4', 7), O(4, i < 4 ? L(4, '@again', i * 130) : L(4, '@read', (i - 4) * 120), E));
    s += p(t.path('M' + (DX + 218) + ',536 v34', '#C98A2B', 7), O(4, '@write', E)) + t.tx(DX, 488, 'reads: very often', O(4, '@read', E, ['5@reads']), SZ(23, 'blue')) + t.tx(DX, 612, 'writes: only sometimes', O(4, '@write', E, ['5@writes']), { s: 'font-size:23px;font-weight:650;fill:#7A5316' });
    s += t.glow(DX - 12, 462, 200, 38, O(5, '@reads', E)) + t.glow(DX - 12, 586, 260, 38, O(5, '@writes', E), '#C98A2B') + t.tx(640, 341, 'Postly, empty', O(5, '@build+500'), SM(25, 'blue'));
    // the empty stage
    [t.WR, t.PO, t.QU, t.SV, t.HL, t.RE, { x: 80, y: 364, w: 636, h: 276 }, t.LS].forEach(function (b) { s += p('<rect class="own" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="14" fill="#F9FBFD" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>', O(5, '@build+300')); });
    return { s: s, dy: 0 };
  };
})();
