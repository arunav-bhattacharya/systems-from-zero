/* Steps 2 to 10: two payments, why there are copies, the log, the gap, two televisions, and the fault on Rosa's computer. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, K20 = t.k20, K20M = t.K20M, MID = t.MID, M = t.M, Z = { on: 0, now: [] };
  var PAY = 'SELECT id, card, amount, at::time(0) AS at FROM payments WHERE card = 7 ORDER BY id;', DEL = "ALTER SYSTEM SET recovery_min_apply_delay = '3s';", BAL = 'SELECT balance FROM cards WHERE id = 7;', POS = 'SELECT pg_current_wal_insert_lsn();', REP = 'SELECT pg_last_wal_replay_lsn();';
  [PAY, DEL, BAL, POS, REP].forEach(function (q) { k.LINES[q] = t.sql(q); });
  var O = function (on, wait, off, now) { var o = { on: on, now: now || [], wait: wait === undefined ? 0 : wait }; if (off) o.off = off; return o; };
  k.O3 = O;

  S[2] = function () {
    var s = '', y = 312, r = function (i) { return y + 66 + i * 29; };
    s += W.who('Rosa', 170, 206, 1.35, { on: 0, now: ['1@rosa'] });
    s += t.cell(300, 104, 900, 52, 'Cityline: the company of this app', O(1, '@cityline', 0, ['1@cityline']), '');
    s += t.sheet(300, 174, 900, 104, O(2, '@desk', 0, ['2@message'])) + part(k.known('document', 346, 226, 50), KP(O(2, '@desk'))) + t.tx(390, 212, 'The help desk, the next morning', O(2, '@desk'), { s: 'font-size:22px;fill:#4A5670' }) + t.tx(390, 252, '“I paid two times.” Ivo', O(2, '@ivo'), { s: 'font-size:28px;font-weight:650' });
    s += t.ter(80, y, 1120, 6, 'Rosa’s SQL console: the main database, table payments', [[PAY, O(3, 0, 0, ['3@table']), 0, 0, 'ty2', L(3, '@rosa', 150), 26], ['  id  | card | amount |    at', O(3, '@each')], ['------+------+--------+----------', O(3, '@each')], [' 9001 |    7 |     50 | 17:05:10', O(3, '@each')], [' 9002 |    7 |     50 | 17:05:50', O(3, '@row')], ['(2 rows)', O(3, '@row')]], O(3, 0));
    s += t.cell(620, r(3) - 17, 200, 62, 'each: one row', O(3, '@one', 4), 'blue', t.S22('blue'));
    s += part('<path class="own" d="M492,' + (r(3) - 2) + ' h18 v33 h-18" fill="none" stroke="#9DBBF0" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>', KP(O(4, '@forty'))) + t.cell(528, r(3) - 19, 240, 38, '40 seconds apart', O(4, '@forty', 0, ['4@forty']), 'blue');
    s += W.who('cu21', 170, 432, 1.35, { on: 2, off: 3, now: [], wait: '@ivo' }, { who: 'cu21' }, 'Ivo') + [0, 1].map(function (i) { return t.sheet(300 + i * 460, 326, 440, 200, O(2, L(2, '@ivo', 200 + i * 300), 3)) + part(t.phG(376 + i * 460, 426, 2.1, 'ok') + text(440 + i * 460, 414, 'Paid', { s: 'font-size:28px;font-weight:650;fill:#1F5F40' }) + text(440 + i * 460, 454, '50 dollars', { s: 'font-size:28px;font-weight:650' }), KP(O(2, L(2, '@ivo', 200 + i * 300), 3))); }).join('');
    var X = [80, 462, 844], b = 566, tap = function (x, a, w) { return part(t.hl(x, b, 356, 74) + t.box(x, b, 356, 74, '', 12) + t.phG(x + 42, b + 37, .95, 'ok') + '<circle class="own" cx="' + (x + 52) + '" cy="' + (b + 50) + '" r="11" fill="#4F7FCB" fill-opacity=".3" stroke="#2E5FB4" stroke-width="2.200"/>' + text(x + 82, b + 46, a, B), KP(O(5, w, 0, ['5@tapped']))); };
    s += tap(X[0], 'tap 1: 17:05:10', '@he') + tap(X[1], 'tap 2: 17:05:50', '@tapped');
    s += part(t.hl(X[2], b, 356, 74) + t.box(X[2], b, 356, 74, 'bad', 12) + t.phG(X[2] + 42, b + 37, .95, 'bad') + text(X[2] + 82, b + 46, 'the page: 0 dollars', R), KP(O(6, '@page', 0, ['6@zero'])));
    return k.typed({ s: s, dy: 0 }, 6);
  };

  // step 3: first one database for all, and its test; then the three databases. Bars: 4,864 payments = 700 points
  S[3] = function () {
    var F = t.flights('s3'), s = '', i, j, z = .1419, d = { on: 1, off: 5 }, b = [484, 538, 592], X = 430, NB = [['alone', 4659, '4,659', 'ok', 3, '@alone', '@four'], ['many pages read there too', 462, '462', 'bad', 4, '@pages', '@less'], ['the pages read on a copy', 4864, '4,864', 'ok', 6, '@only', '@answer']];
    s += t.cell(80, 104, 330, 58, '2,000,000 cards', O(1, '@two', 5, ['1@cards']), '');
    s += part(t.box(90, 196, 110, 74, 'ok', 9) + text(145, 241, 'payment', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#1F5F40' }), KP(O(1, '@payment', 5, ['1@payment'])));
    s += t.tx(145, 308, '1 payment', O(1, '@payment', 5), MID) + t.tx(470, 394, 'about 20 pages', O(1, '@twenty', 5), MID);
    for (i = 0; i < 20; i++) s += part(t.box(290 + (i % 5) * 74, 180 + Math.floor(i / 5) * 47, 64, 39, 'blue', 6) + '<path class="own" d="M' + (302 + (i % 5) * 74) + ',' + (193 + Math.floor(i / 5) * 47) + ' h40 m-40,12 h26" stroke="#6E8CC4" stroke-width="3" stroke-linecap="round"/>', KP(O(1, L(1, '@twenty', i * 45), 5)));
    s += part(t.hl(900, 176, 300, 190) + '<rect class="sheet" x="900" y="176" width="300" height="190" rx="14"/>' + k.known('postgres', 1050, 240, 76) + text(1050, 318, 'one database', MID), KP(O(1, 0, 5, ['2@one'])));
    s += t.arrow('M676,268 H884', 888, 268, 'r', O(2, '@all', 5), '#5F7FB8') + t.tx(782, 250, 'all of it?', O(2, '@all', 5), MID);
    // the test
    s += t.tx(80, 470, 'Rosa’s computer, a test: payments in one second', O(2, '@tests', 0, ['2@tests']), B) + NB.map(function (q, i) { var w = q[1] * z, c = t.C[q[3]]; return t.tx(80, b[i] + 30, q[0], O(q[4], q[5]), B) + t.cell(X, b[i], w, 44, '', O(q[4], q[6], 0, [q[4] + q[6]]), q[3]) + t.tx(X + w + 14, b[i] + 30, q[2], O(q[4], q[6]), q[3] === 'ok' ? G : R); }).join('');
    // the map, with rows in place of the log
    var rw = function (r, o) { var x = M.lx, y = M.y[r] + 14, h = ''; for (j = 0; j < 3; j++) h += t.box(x, y + j * 24, 476, 20, j === 1 ? 'blue' : '', 4) + '<path class="own" d="M' + (x + 12) + ',' + (y + 10 + j * 24) + ' h46 M' + (x + 120) + ',' + (y + 10 + j * 24) + ' h80 M' + (x + 260) + ',' + (y + 10 + j * 24) + ' h60" stroke="' + (j === 1 ? '#6E8CC4' : '#B4C0D6') + '" stroke-width="4" stroke-linecap="round"/>'; return part(h, KP(o)); };
    s += t.row(0, O(5, '@three', 0, ['5@main'])) + t.row(1, O(5, L(5, '@three', 250), 0, ['6@copy'])) + t.row(2, O(5, L(5, '@three', 500), 0, ['6@copy#2'])) + [0, 1, 2].map(function (r) { return rw(r, O(5, L(5, '@same', r * 200))); }).join('');
    s += part(t.phG(168, 154, 1.05, 'ok') + text(168, 212, 'a payment', MID), KP(O(5, '@takes', 0, ['5@changes']))) + t.ways(['main'], O(5, '@takes'), 'ok') + t.line('M196,154 H284', O(5, '@takes'), t.DC.ok, 2.8) + t.prg(O(5, '@takes'));
    F.add(5, L(5, '@takes', 60), t.qd('ok'), 'M196,154 H284', 320); F.add(5, L(5, '@takes', 440), t.qd('ok'), t.W.main, 300);
    for (i = 0; i < 3; i++) s += part(t.phG(110 + i * 58, 331, .9, ''), KP(O(7, L(7, '@page', i * 90))));
    s += t.tx(168, 387, 'pages', O(7, '@page', 0, ['7@page']), MID) + t.lb(O(7, '@load', 0, ['7@balancer'])) + t.line('M256,331 H318', O(7, '@asks'), t.DC.blue, 2.8) + t.ways(['a', 'b'], O(7, '@sends'), 'blue');
    F.add(7, L(7, '@asks', 100), t.qd('blue'), 'M256,331 H318', 300); F.add(7, L(7, '@sends', 0), t.qd('blue'), t.W.a, 460); F.add(7, L(7, '@sends', 620), t.qd('blue'), t.W.b, 460);
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[4] = function () {
    var F = t.flights('s4'), s = '';
    s += t.row(0, O(1, 0, 0, ['1@main'])) + t.row(1, O(1, 0, 0, ['1@copy', '6@copy'])) + t.row(2, O(1, 0)) + t.logs(0, O(1, '@log', 0, ['1@log'])) + t.ents(0, 36, 38, O(2, '@list')) + t.logs(1, O(1, '@log')) + t.logs(2, O(1, '@log')) + t.ents(1, 36, 38, O(2, '@list')) + t.ents(2, 36, 38, O(2, '@list'));
    s += t.mark(0, 38, 'the end: 38', O(3, '@last', '4@thirty'));
    // who pays: two other people, and then Ivo
    s += t.ent(0, 39, 'q', O(4, '@thirty', 0, ['4@thirty'])) + t.ent(0, 40, 'q', O(4, '@forty', 0, ['4@forty'])) + t.ent(0, 41, 'blue', O(4, '@forty#2', 0, ['4@forty#2'])) + t.bal(0, '50', O(4, '@forty#2'), 'ok');
    [['39: card 12', 'another person', '@thirty', 'q'], ['40: card 30', 'another person', '@forty', 'q'], ['41: card 7, + 50', 'Ivo', '@ivo', 'blue']].forEach(function (q, i) { s += t.two(80, 104 + i * 92, 340, 78, q[0], q[1], O(4, q[2], 0, ['4' + q[2]]), q[3], [24, 21]); });
    s += t.tx(250, 176, 'How does a copy', O(1, 0, 4, ['1@how']), { a: 'middle', s: 'font-size:28px;font-weight:650' }).replace('176', '230') + t.tx(250, 268, 'get a new payment?', O(1, 0, 4), { a: 'middle', s: 'font-size:28px;font-weight:650' });
    // what a log is
    [['a list on the disk', 2, '@disk'], ['each change goes to its end', 2, '@end'], ['nobody changes an old entry', 2, '@nobody'], ['position: the number of an entry', 3, '@position']].forEach(function (q, i) { s += t.cell(80 + (i % 2) * 570, 458 + (i >> 1) * 62, 550, 50, q[0], O(q[1], q[2], 0, [q[1] + q[2]]), i === 3 ? 'blue' : ''); });
    // the log goes to each copy
    s += t.logway(O(5, '@sends'));
    [39, 40, 41].forEach(function (p, i) { [1, 2].forEach(function (r) { F.add(5, L(5, '@sends', i * 420), t.entG(46, p, p === 41 ? 'blue' : 'q'), t.fLog(r), 560); s += t.ent(r, p, p === 41 ? 'arrb' : 'arr', O(5, L(5, '@sends', i * 420 + 640))); }); });
    s += t.cell(80, 582, 550, 50, 'the same changes, in the same order', O(5, '@same', 0, ['5@order']), 'blue');
    s += t.mark(1, 38, 'done up to 38', O(6, '@thirty', 0, ['6@thirty']), 'bad') + t.cell(650, 582, 550, 50, 'copy A: three changes behind', O(6, '@three', 0, ['6@three']), 'bad') + t.bal(1, '0', O(7, '@balance', 0, ['7@zero']), 'bad');
    return F.out({ s: s, dy: 0 }, 7);
  };

  // step 5: the order of things, from left to right; no scale
  S[5] = function () {
    var F = t.flights('s5'), s = '', y = [140, 222, 304], h = 56, o1 = O(1, 0, 2), i, D = [['the app', 'phone'], ['main database', 'postgres'], ['copy A', 'postgres']];
    s += t.tel(200, 110, 240, 330, o1) + t.scr(220, 190, 200, 96, 'Paid', '50 dollars', O(1, '@paid', 2, ['1@paid']), 'ok') + part(t.hl(640, 190, 420, 130) + '<rect class="sheet" x="640" y="190" width="420" height="130" rx="14"/>' + k.known('postgres', 696, 255, 64) + text(744, 264, 'copy A', { s: 'font-size:28px;font-weight:650' }), KP(O(1, 0, 2, ['1@copy']))) + part(t.box(890, 212, 148, 86, 'bad', 10) + text(964, 244, 'card 7', { a: 'middle', s: 'font-size:21px;fill:#8E4636' }) + text(964, 280, '0', { a: 'middle', s: 'font-size:30px;font-weight:700;fill:#8E4636' }), KP(O(1, '@not', 2, ['1@not'])));
    s += t.cell(200, 480, 860, 64, 'Why does the app say paid?', O(1, '@why', 2, ['1@why']), 'blue');
    s += D.map(function (q, i) { return part(k.known(q[1], 102, y[i] + 28, 42) + text(134, y[i] + 36.4, q[0], B), KP(O(2, 0))) + t.line('M316,' + (y[i] + h / 2) + ' H1196', O(2, 0), '#D5DDEA', 2.4); }).join('') + t.tx(1196, 126, 'time goes to the right, with no scale', O(2, 0), { a: 'end', s: 'font-size:20px;fill:#4A5670' });
    s += t.cell(316, y[0], 90, h, 'pay', O(2, 0), 'blue') + t.arrow('M361,200 V216', 361, 218, 'd', O(2, '@main')) + t.cell(330, y[1], 300, h, '41 into its own log', O(2, '@writes', 0, ['2@log', '2@disk']), 'blue') + t.arrow('M664,222 V202', 664, 200, 'u', O(2, '@says'), '#3F8F5F') + t.cell(640, y[1], 100, h, 'saved', O(2, '@saved', 0, ['2@saved']), 'ok') + t.cell(640, y[0], 130, h, 'Paid', O(2, L(2, '@saved', 420)), 'ok');
    s += t.arrow('M1040,278 V298', 1040, 300, 'd', O(3, '@copies')) + t.cell(985, y[1], 110, h, 'sends 41', O(3, '@copies'), '', t.S22()) + t.cell(1000, y[2], 200, h, '41 is here', O(3, L(3, '@copies', 400)), 'blue') + t.cell(80, 392, 550, 54, 'main does not wait for the copies', O(3, '@wait', 0, ['3@wait']), '') + t.cell(650, 392, 550, 54, 'this is called asynchronous', O(3, '@asynchronous', 0, ['3@asynchronous']), 'blue');
    s += t.sheet(80, 410, 1120, 200, O(2, 0, 3)) + part(k.known('postgres', 150, 490, 76), KP(O(2, 0, 3))) + t.tx(214, 452, 'The log of the main database, on its own disk', O(2, 0, 3), B) + [36, 37, 38, 39, 40, 41].map(function (p, i) { return part('<g transform="translate(' + (270 + i * 120) + ' 520) scale(1.5)">' + t.entG(68, p, p === 41 ? 'blue' : 'q') + '</g>', KP(O(2, p === 41 ? '@log' : 0, 3, p === 41 ? ['2@log'] : []))); }).join('') + t.tx(1000, 528, 'card 7: + 50', O(2, '@disk', 3), B);
    // the other way: main waits
    s += t.sheet(80, 466, 550, 168, O(4, '@reason', 0, ['4@day'])) + t.tx(104, 502, 'A bad day: copy A is off', O(4, '@bad'), B) + part(t.phG(140, 572, 1, 'ok') + text(180, 580, 'Paid', G), KP(O(4, '@people', 0, ['4@pay']))) + part(k.known('postgres', 330, 570, 52) + text(330, 620, 'main', { a: 'middle', s: 'font-size:21px;font-weight:650' }), KP(O(4, '@bad'))) + t.line('M250,570 H296', O(4, '@people'), t.DC.ok, 3) + part(k.known('postgres', 520, 570, 52, { state: 'dead' }) + text(520, 620, 'copy A', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#8E4636' }), KP(O(4, '@off'))) + t.line('M366,570 H484', O(4, '@off'), '#C4674F', 2.6, '7 7') + t.tx(425, 556, 'no way', O(4, '@off'), { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:#8E4636' });
    s += t.cell(770, y[2], 230, h, 'not here yet', O(5, '@copy', 0, ['5@not']), 'bad') + part('<path class="own" d="M770,' + (y[2] - 4) + ' V212 M1000,' + (y[2] - 4) + ' V292" stroke="#C4674F" stroke-width="2.400" stroke-dasharray="6 6"/>', KP(O(5, '@gap'))) + t.cell(810, y[0] + 6, 130, 44, 'the gap', O(5, '@gap', 0, ['5@gap']), 'bad');
    s += t.sheet(650, 466, 550, 168, O(6, '@team', 0, ['6@team'])) + t.tx(674, 502, 'The test of the team', O(6, '@team'), B) + part(k.known('postgres', 750, 570, 52) + text(750, 620, 'one database', { a: 'middle', s: 'font-size:21px;font-weight:650' }), KP(O(6, '@one', 0, ['6@one']))) + t.two(870, 536, 306, 76, 'no copy, so no gap', 'nobody saw it', O(6, '@nobody', 0, ['6@nobody']), 'q', [24, 21]);
    return F.out({ s: s, dy: 0 }, 6);
  };

  // ---- the series: your home at the left, the home of the friend at the right
  var you = function (i, o) { return part(t.sit(i, 0, 'sit', 1), KP(Object.assign({ now: [] }, o))); }, friend = function (o) { return part(t.sit(1, 1, 'sit', 4), KP(Object.assign({ now: [] }, o))); }, room = function (i, o) { return part(t.roomG(i) + t.sofaG(i), KP(o)); }, tv = function (i, n, o) { return part(t.scene(i, n), KP(Object.assign({ now: [] }, o))); };
  var wide = function (y, x, w, q, o, kind) { return t.cell(x, y, w, 44, q, o, kind); };
  // the man on the bridge, and his hat on the water
  var hatOnly = function (x, y) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(1.1)"><path d="M-7,-3 V-11 a3,3 0 0 1 3,-3 H4 a3,3 0 0 1 3,3 V-3 Z" fill="#8F5A40"/><path d="M-13,-2 H13" stroke="#7A4A33" stroke-width="3.600" stroke-linecap="round"/><path d="M-20,3 q5,-3 10,0 q5,3 10,0 q5,-3 10,0 q5,3 10,0" fill="none" stroke="#fff" stroke-width="2"/></g>'; };
  var BX = t.RM.x[0] + t.RM.tx + 8, BY = t.RM.ty + 8;

  S[6] = function () {
    var s = t.DEF, go = {}, j, K = function (mv, a) { k.fly('fallm', mv, a); };
    s += room(0, O(0, 0, 0, ['1@home'])) + tv(0, 6, O(1, '@episode')) + t.eps(0, 5, 0, O(1, '@series')) + t.eps(0, 6, 6, O(1, '@six'), 6) + you(0, O(0, 0, '3@visit'));
    s += part('<g id="fallm">' + '<g class="own">' + t.hatG(0, 0, .78) + '</g></g>', { on: 1, off: '2@dead+300', cls: 'keep', wait: '@episode' }) + part(hatOnly(BX + 196, BY + 112), KP(O(2, L(2, '@falls', 800))));
    s += wide(490, 80, 550, 'at home: episode 6', O(1, '@watch', 0, ['1@six']), '') + wide(540, 80, 550, 'the man with the hat is dead', O(2, '@dead', 0, ['2@dead']), '');
    s += t.sheet(650, 104, 550, 372, O(1, '@series', '3@visit')) + t.tx(674, 144, 'The series: a new episode each evening', O(1, '@series', '3@visit'), B) + [1, 2, 3, 4, 5, 6].map(function (n, i) { var x = 674 + (i % 3) * 172, y = 172 + (i > 2 ? 146 : 0), c = i === 5; return part(t.box(x, y, 158, 128, c ? 'blue' : '', 10) + '<circle class="own" cx="' + (x + 79) + '" cy="' + (y + 38) + '" r="17" fill="' + (c ? '#3F6CB8' : '#8FA3C4') + '"/><path class="own" d="M' + (x + 74) + ',' + (y + 30) + ' v16 l13,-8 Z" fill="#fff"/>' + text(x + 79, y + 82, 'evening ' + n, { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }) + text(x + 79, y + 110, 'episode ' + n, { a: 'middle', s: 'font-size:22px;font-weight:650' }), KP(O(1, L(1, '@series', 100 + i * 150), '3@visit', c ? ['1@six'] : []))); }).join('');
    s += room(1, O(3, '@visit', 0, ['3@friend'])) + friend(O(3, '@visit')) + you(1, O(3, L(3, '@visit', 300), '6@home')) + t.eps(1, 5, 0, O(3, '@five', 4)) + tv(1, 5, O(4, '@play')) + t.eps(1, 5, 5, O(4, '@play'));
    s += wide(490, 650, 550, 'at your friend’s home: episode 5', O(3, '@five', 0, ['3@five']), '') + wide(540, 650, 550, 'the man opens a door and smiles', O(4, '@opens', 0, ['4@smiles']), '') + wide(590, 80, 550, 'for you, the story went back', O(4, '@story', 0, ['4@back']), 'bad') + wide(590, 650, 550, 'all is right, up to episode 5', O(5, '@right', 0, ['5@right']), 'ok');
    s += you(0, O(6, L(6, '@home', 200))) + part('<g class="own"><circle cx="640" cy="290" r="30" fill="#fff" stroke="#B4553F" stroke-width="2.600"/><path d="M627,283 h26 M627,297 h26 M649,272 l-18,36" stroke="#B4553F" stroke-width="4" stroke-linecap="round"/></g>', KP(O(6, '@not', 0)));
    for (j = 0; j <= 6; j++) (function (j) { go[j] = function (mv) { var a = [BX + 90, BY + 35], b = [BX + 160, BY + 35], c = [BX + 196, BY + 35], w = L(2, '@falls'); if (j < 2) K(false, [[0, a, 1]]); else if (j > 2) K(false, [[0, [BX + 196, BY + 92], 0]]); else if (!mv) K(false, [[0, [BX + 196, BY + 92], 0]]); else K(mv, [[0, a, 1], [Math.max(50, w - 500), a, 1], [Math.max(100, w - 60), [BX + 148, BY + 35], 1], [Math.max(200, w + 180), c, 1], [Math.max(300, w + 760), [BX + 196, BY + 96], 1], [Math.max(400, w + 900), [BX + 196, BY + 96], 0]]); }; })(j);
    return { s: s, dy: 0, go: go };
  };

  S[7] = function () {
    var s = t.DEF, e = t.epx(1, 6), T = [['the studio', 'main database', '@studio', '@main'], ['two televisions', 'copy A and copy B', '@two', '@copies'], ['episode 6', 'position 41', '@episode', '@position']];
    s += room(0, O(0, 0)) + tv(0, 6, Z) + t.eps(0, 6, 6, Z) + part(hatOnly(BX + 196, BY + 112), KP(Z)) + room(1, O(0, 0, 0, ['1@friend'])) + tv(1, 5, O(0, 0)) + t.eps(1, 5, 5, Z) + friend(Z) + you(1, Z);
    s += part('<path class="own" d="M672,109 H892 a9,9 0 0 1 9,9 V141 a9,9 0 0 1 -9,9 H752 l-10,9 l-10,-9 H672 a9,9 0 0 1 -9,-9 V118 a9,9 0 0 1 9,-9 Z" fill="#fff" stroke="#5B88CF" stroke-width="2"/>' + text(782, 137, 'I have seen episode 6', { a: 'middle', s: 'font-size:21.5px;font-weight:650' }), O(1, '@seen', '2@go', ['1@seen']));
    s += part('<rect class="own" x="' + (e[0] - 17) + '" y="' + (e[1] - 15) + '" width="34" height="30" rx="5" fill="none" stroke="#DCE7FA" stroke-width="2" stroke-dasharray="4 4"/>', KP(O(1, '@need', '2@there'))) + part('<rect class="own" x="' + (e[0] - 17) + '" y="' + (e[1] - 15) + '" width="34" height="30" rx="5" fill="#CFE8DF" stroke="#2F7D55" stroke-width="2"/>' + text(e[0], e[1] + 7.500, '6', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#1F5F40' }), KP(O(2, '@there')));
    s += part(t.glass(736, 522, 1.5) + text(774, 531, 'wait until number 6 is there', { s: 'font-weight:650' }), KP(O(2, '@wait', 3, ['2@wait']))) + wide(576, 650, 550, 'number 6 is there', O(2, '@there', 3, ['2@there']), 'ok') + t.cell(80, 500, 550, 44, 'or go to a television that has it', O(2, '@go', 3, ['2@go']), 'ok') + t.arrow('M668,318 C648,318 648,236 620,236', 614, 236, 'l', O(2, '@go', 3), '#3F8F5F') + ['at home', 'at your friend’s home'].map(function (q, i) { return t.cell(t.RM.x[i] + 284, 428, 250, 36, q, Z, '', t.S21()); }).join('') + t.ring(t.RM.x[0] + t.RM.tx, t.RM.ty, t.RM.tw, t.RM.th + 12, O(2, '@has', 3)) + wide(576, 80, 550, 'number 6 is there already', O(2, '@already', 3), 'ok');
    s += T.map(function (q, i) { var x = 80 + i * 380, b = i < 2 ? 3 : 4; return wide(490, x, 360, q[0], O(b, q[2], 0, [b + q[2]]), '') + part('<path class="own" d="M' + (x + 170) + ',539 h20 M' + (x + 170) + ',545 h20" stroke="#5F7FB8" stroke-width="3"/>', KP(O(b, q[3]))) + wide(550, x, 360, q[1], O(b, q[3], 0, [b + q[3]]), 'blue'); }).join('');
    s += wide(602, 80, 550, 'only a copy that is as far as you are', O(4, '@only', 0, ['4@far']), 'ok') + wide(602, 650, 550, 'different: Ivo paid 50 dollars', O(5, '@but', 0, ['5@ivo']), 'bad');
    return { s: s, dy: 0 };
  };

  S[8] = function () {
    var F = t.flights('s8'), s = '', y = 446, H = 23, d; t.b = 35;      // the strip starts at 35: the 41 of the next steps is not here yet
    s += W.who('Rosa', 255, 212, 1.3, O(0, 0, 0, ['1@rosa'])) + t.cell(80, 292, 350, 46, 'a test on Rosa’s computer', O(1, '@computer', 0, ['1@computer']), '') + [0, 1, 2].map(function (r) { return t.row(r, O(0, 0, 0, r === 1 ? ['1@three', '3@copy'] : ['1@three'])) + t.logs(r, O(1, '@databases')) + t.ents(r, 35, 37, O(1, '@databases')); }).join('');
    s += t.logway(O(2, '@copy')) + t.cell(80, 352, 350, 78, '', O(2, '@milliseconds', 3, ['2@milliseconds']), '') + part(text(255, 384, 'normal: a copy is behind by', { a: 'middle', s: 'font-size:22px;font-weight:600' }) + text(255, 415, 'some milliseconds', MID), KP(O(2, '@milliseconds', 3)));
    s += t.two(80, 352, 350, 78, 'the new setting of copy A:', 'each change 3 seconds later', O(3, '@later', 0, ['3@seconds']), 'blue', [22, 22]);
    s += t.sheet(80, 458, 550, 170, O(1, '@fault', 3)) + t.tx(104, 496, 'The fault that she wants to see', O(1, '@fault', 3), B) + t.cell(104, 520, 240, 80, 'paid: 50', O(1, '@fault', 3), 'ok') + t.cell(366, 520, 240, 80, 'the page: 0', O(1, '@fault', 3), 'bad') + t.sheet(650, 458, 550, 170, O(2, '@copy', 3)) + t.tx(674, 496, 'But here, the copy is too quick', O(2, '@copy', 3), B) + t.cell(674, 520, 502, 80, 'nobody can see some milliseconds', O(2, '@nobody', 3, ['2@nobody']), 'q');
    s += t.ter(80, y, 780, 6, 'Rosa’s SQL console: copy A, a test', [[DEL, O(3, '@console'), 0, 0, 'ty8', L(3, '@console', 250), 42], ['SELECT pg_reload_conf();', O(3, '@make')], [' ...', O(3, '@make')], [t.sql('SHOW recovery_min_apply_delay;'), O(3, '@later')], [' ...', O(3, '@later')], [' 3s', O(3, '@later')]], O(3, 0), H);
    s += t.tx(M.bx, M.y[1] + 34, 'applies after', O(3, '@later'), { s: 'font-size:20px;fill:#4A5670' }) + part(t.glass(M.bx + 16, M.y[1] + 64, 1.05) + text(M.bx + 36, M.y[1] + 73, '3 s', { s: 'font-size:26px;font-weight:700' }), KP(O(3, '@later', 0, ['4@three'])));
    s += t.ent(0, 38, 'q', O(4, 0)) + t.ent(0, 39, 'q', O(4, '@once'));
    [38, 39].forEach(function (p, i) { var w = i ? '@once' : 0; F.add(4, L(4, w, 200), t.entG(46, p, 'q'), t.fLog(1), 480); F.add(4, L(4, w, 200), t.entG(46, p, 'q'), t.fLog(2), 620); s += t.ent(1, p, 'arr', O(4, L(4, w, 720), i ? 0 : 5, ['4@waits'])) + t.ent(2, p, 'q', O(4, L(4, w, 860))); });
    s += t.mark(1, 37, 'done up to 37', O(4, '@waits', 5), '') + t.ent(1, 38, 'q', O(5, 0)) + t.mark(1, 38, 'done up to 38', O(5, 0), '') + t.cell(880, y + 60, 320, 64, 'never on the real database', O(5, '@only', 0, ['5@test']), 'bad', t.S22('bad'));
    d = k.typed(F.out({ s: s, dy: 0 }, 5), 5); t.b = 36; return d;
  };

  // step 9: 1 second = 170 points, second 0 = the payment
  S[9] = function () {
    var s = '', X = function (v) { return 236 + v * 170; }, y = 412, H = 26;
    s += t.ter(80, 104, 550, 8, 'Rosa’s SQL console: main database', [['BEGIN;', O(1, 0)], ['INSERT INTO payments (card, amount)', O(1, '@pays', 0, ['1@pays'])], ['  VALUES (7, 50);', O(1, '@pays', 0, ['1@pays'])], ['UPDATE cards SET balance = balance + 50', O(1, '@card')], ['  WHERE id = 7 RETURNING balance;', O(1, '@card')], [' ...', O(1, '@new')], ['      50', O(1, '@fifty#2', 0, ['1@fifty#2'])], ['COMMIT;', O(1, L(1, '@fifty#2', 350))]].map(function (q) { return [/^ +\d|^ \./.test(q[0]) ? q[0] : t.sql(q[0]), q[1]]; }), O(0, 0), H);
    s += t.ter(650, 104, 550, 8, 'Rosa’s SQL console: copy A, 3 seconds behind', [[BAL, O(2, 0, 0, ['2@asks']), 0, 0, 'ty9', L(2, 0, 120), 40], [' balance', O(2, '@zero')], ['---------', O(2, '@zero')], ['       ' + t.red('0'), O(2, '@zero', 0, ['2@zero'])], [' ...', O(3, 0)], [t.sql(BAL), O(3, 0)], [' ...', O(3, '@fifty')], ['      ' + t.green('50'), O(3, '@fifty', 0, ['3@fifty'])]], O(2, 0), H);
    s += t.tx(80, y + 27, 'main', O(1, '@new'), B) + t.cell(X(0), y, 5.5 * 170, 38, '50', O(1, '@fifty#2'), 'ok') + t.tx(80, y + 75, 'copy A', O(2, 0), B) + t.cell(X(0), y + 48, 3 * 170, 38, '0', O(2, '@zero'), 'bad') + t.cell(X(3), y + 48, 2.5 * 170, 38, '50', O(3, '@fifty'), 'ok');
    s += part('<path class="own" d="M' + X(0) + ',' + (y + 104) + ' H' + X(5.5) + '" stroke="#9AA7BF" stroke-width="2"/>' + [0, 1, 2, 3, 4, 5].map(function (i) { return '<path class="own" d="M' + X(i) + ',' + (y + 99) + ' v10" stroke="#9AA7BF" stroke-width="2"/>' + text(X(i), y + 130, i ? i : '0: pay', { a: 'middle', s: 'font-size:20px;fill:#4A5670' }); }).join('') + text(80, y + 130, 'seconds', { s: 'font-size:20.5px;fill:#4A5670' }), KP(O(1, '@new')));
    [[1, 2, '@second', 'she asks'], [4, 3, '@later', 'she asks again']].forEach(function (q) { s += part('<path class="own" d="M' + X(q[0]) + ',' + (y + 44) + ' V' + (y + 104) + '" stroke="#2E5FB4" stroke-width="3"/><circle class="own" cx="' + X(q[0]) + '" cy="' + (y + 104) + '" r="7" fill="#2E5FB4"/>' + text(X(q[0]) + 8, y + 130, ': look', { s: 'font-size:20px;font-weight:650;fill:#22304F' }), KP(O(q[1], q[2]))); });
    s += t.cell(80, 562, 550, 42, 'Ivo looked too early', O(4, '@looked', 0, ['4@early']), 'bad') + t.cell(650, 562, 550, 42, 'no error: nobody gets a warning', O(5, '@error', 0, ['5@error']), 'q') + t.cell(80, 608, 1120, 34, 'the first surprise: your own change is not there', O(5, '@first', 0, ['5@change']), 'blue');
    return k.typed({ s: s, dy: 0 }, 5);
  };

  S[10] = function () {
    var s = '', H = 27, big = function (r, tail, o, o2, kind) { var y = 292 + r * 84, c = t.C[kind]; var o1 = O(1, '@both', 0, ['1@position']), oq = O(1, '@both', r ? '5@position' : '2@looks'); return t.tx(80, y + 46, r ? 'copy A' : 'main', o1, { s: 'font-size:28px;font-weight:650' }) + part('<rect class="sheet" x="210" y="' + y + '" width="460" height="70" rx="12"/>', KP(o1)) + t.tx(236, y + 45, 'position?', oq, { s: 'font-size:28px;font-weight:600;fill:#7C89A3' }) + part('<text class="mono" x="236" y="' + (y + 49) + '" style="font-size:44px;font-weight:600;fill:#22304F">0/16742E</text>', KP(o)) + part('<rect class="own" x="444" y="' + (y + 7) + '" width="66" height="56" rx="9" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2"/>', KP(Object.assign({}, o2, { now: [] }))) + part('<text class="mono" x="450" y="' + (y + 49) + '" style="font-size:44px;font-weight:700;fill:' + c[2] + '">' + tail + '</text>', KP(o)); };
    s += t.ter(80, 104, 550, 3, 'Rosa’s SQL console: main database', [[POS, O(1, 0, 0, ['1@both']), 0, 0, 'ty10', 250, 44], [' ...', O(2, '@real')], [' 0/16742E90', O(2, '@looks', 0, ['2@looks', '4@end'])]], O(0, 0), H) + t.ter(650, 104, 550, 3, 'Rosa’s SQL console: copy A, 1 second later', [[t.sql(REP), O(1, '@both', 0, ['1@both'])], [' ...', O(5, '@position')], [' 0/16742E68', O(5, '@position', 0, ['5@position'])]], O(0, 0), H);
    s += big(0, '90', O(2, '@looks', 0, ['2@looks']), O(4, '@end'), 'ok') + big(1, '68', O(5, '@position', 0, ['5@value']), O(5, '@smaller'), 'bad');
    s += t.cell(700, 298, 500, 58, 'the end of the log, after the payment', O(4, '@end', 0, ['4@end']), 'blue') + t.cell(700, 382, 500, 58, 'all changes up to here are made', O(5, '@up', 0, ['5@made']), 'blue');
    // the log as a row of bytes: the value only grows
    s += t.tx(80, 520, 'the bytes of the log', O(3, '@bytes', 0, ['3@bytes']), B) + t.cell(80, 536, 1120, 34, '', O(3, '@bytes'), 'q') + t.arrow('M330,512 H1186', 1190, 512, 'r', O(3, '@grows')) + part('<rect class="own" x="890" y="500" width="160" height="28" fill="#fff"/>', KP(O(3, '@grows'))) + t.tx(970, 520, 'only grows', O(3, '@grows', 0, ['3@grows']), MID);
    s += part('<path class="own" d="M1190,530 V576 l-8,13 h16 l-8,-13" fill="#2F7D55" stroke="#2F7D55" stroke-width="3.400" stroke-linejoin="round"/>' + text(1174, 606, 'main: 41', { a: 'end', s: 'font-weight:650;fill:#1F5F40' }), KP(O(4, '@end'))) + part('<path class="own" d="M860,530 V576 l-8,13 h16 l-8,-13" fill="#B4553F" stroke="#B4553F" stroke-width="3.400" stroke-linejoin="round"/>' + text(844, 606, 'copy A: 38', { a: 'end', s: 'font-weight:650;fill:#8E4636' }), KP(O(5, '@smaller'))) + t.cell(864, 536, 322, 34, 'something is missing', O(6, '@something', 0, ['6@missing']), 'bad', { s: 'font-size:22px;font-weight:650;fill:#8E4636' });
    return k.typed({ s: s, dy: 0 }, 6);
  };
})();
