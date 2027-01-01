/* Steps 2 to 6: zero and zero, the mirror and the album, the photo and the film, what the copy is for, the log. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, MID = t.MID, O = k.O3, Z = { on: 0, now: [] }, S22 = t.S22;
  var DEL = 'DELETE FROM bank_accounts;', CNT = 'SELECT count(*) FROM bank_accounts;';
  [DEL, CNT].forEach(function (q) { k.LINES[q] = t.sql(q); });

  S[2] = function () {
    var s = '', i, ry = function (i) { return 342 + i * 32; }, ids = [5, 6, 7, 8, 9], ac = ['DE3959500005', 'DE4751400006', 'DE5543300007', 'DE6335200008', 'DE7127100009'];
    s += W.who('Mia', 170, 206, 1.35, O(0, 0, 0, ['1@mia', '6@she']));
    s += t.cell(300, 104, 400, 52, 'Fernpay: card payments', O(1, '@fernpay', 0, ['1@fernpay']), '') + t.cm(770, 134, .78, 'ok', O(1, '@card', 0, ['1@payments'])) + part(t.shopG(890, 140, .92), KP(O(1, '@forty', 0, ['1@shops']))) + t.tx(950, 146, '40,000 shops', O(1, '@forty'), { s: 'font-size:28px;font-weight:650' });
    // the full command in an editor, and the rows that it takes
    s += W.ide(80, 284, 550, 138, 'the full command', O(2, 0), '') + W.src(92, 352, 526, 1, t.sql('DELETE FROM bank_accounts'), O(2, 0, 0, ['2@delete'])) + W.src(92, 388, 526, 2, t.sql('WHERE shop_id = 7;'), O(2, '@where', 0, ['2@where', '3@where']));
    s += part('<path class="own" d="M132,388 H374" stroke="#FFA79C" stroke-width="3"/>', KP(O(3, '@no')));
    s += part('<rect class="sheet" x="650" y="284" width="550" height="222" rx="14"/>' + text(674, 320, 'bank_accounts', { s: 'font-size:22px;font-weight:650' }) + text(1176, 320, '5 of 40,000 rows', { a: 'end', s: 'font-size:20.5px;fill:#4A5670' }), KP(O(2, 0, 5)));
    ids.forEach(function (d, i) { s += part(t.box(674, ry(i), 502, 27, '', 5) + text(690, ry(i) + 20.5, 'shop ' + d, { s: 'font-size:20px;font-weight:600' }) + text(1160, ry(i) + 20.5, ac[i], { a: 'end', s: 'font-size:20px' }), KP(O(2, 0, '3@takes+' + (300 + i * 120)))); s += part(t.box(674, ry(i), 502, 27, 'off', 5), KP(O(3, L(3, '@takes', 420 + i * 120), 5))); });
    s += part('<rect x="671" y="' + (ry(2) - 3) + '" width="508" height="33" rx="8" fill="none" stroke="#3F7BD8" stroke-width="3.400"/>', KP(O(2, '@which', '3@no')));
    s += part('<rect x="671" y="' + (ry(0) - 3) + '" width="508" height="' + (ry(4) - ry(0) + 33) + '" rx="8" fill="none" stroke="#B4553F" stroke-width="3.400"/>', KP(O(3, '@all', 5)));
    s += t.ter(80, 446, 550, 4, 'main database, real', [[DEL, O(3, '@this'), 0, 0, 'ty2', L(3, '@this', 60), 42], [t.red('DELETE 40000'), O(4, 0, 0, ['4@main'])], [t.sql(CNT), O(4, '@change')], ['     ' + t.red('0'), O(4, '@first')]], O(3, '@this', 0, ['4@main']), 30);
    s += t.cell(650, 526, 550, 44, 'each change goes here first', O(4, '@each', 5, ['4@each']), 'blue') + t.arrow('M646,548 H640', 636, 548, 'l', O(4, '@each', 5));
    s += t.ter(650, 446, 550, 4, 'copy, on another computer', [[t.sql(CNT), O(5, '@copy')], [' count', O(5, '@says')], ['-------', O(5, '@says')], ['     ' + t.red('0'), O(5, '@zero', 0, ['5@zero'])]], O(5, 0, 0, ['5@copy']), 30);
    s += t.two(650, 284, 550, 138, 'another database, another computer', 'with the same rows', O(5, '@database', 0, ['5@another']), 'blue', [26, 24]);
    s += t.cell(300, 188, 620, 48, 'on duty: may change the real database', O(6, '@duty', 0, ['6@duty']), '') + part('<g class="own"><circle cx="958" cy="212" r="21" fill="#F7EBC0" stroke="#C9A94C" stroke-width="1.600"/></g>' + text(958, 221, '?', { a: 'middle', s: 'font-size:26px;font-weight:700;fill:#6B5417' }), KP(O(6, '@may'))) + t.tx(992, 220, 'we come back to it', O(6, '@come'), t.k20);
    return k.typed({ s: s, dy: 0 }, 6);
  };

  // ---- steps 3 and 4: the room
  var q0 = t.at3(6, t.TB.v, t.TB.z), qf = t.at3(38, t.TB.v, 0), qc = t.at3(-30, t.TB.v, t.TB.z), mv2 = function (q, m) { return m ? [q[0] + t.MV[0], q[1] + t.MV[1]] : q; };
  var vase = function (id, m) { var q = mv2(q0, m); return '<g id="' + id + '">' + t.vaseG(q[0], q[1], 1.05) + '</g>'; }, bits = function (m) { var q = mv2(qf, m); return t.pieceG(q[0], q[1], 1.15); }, cat = function (id, m) { var q = mv2(qc, m); return '<g id="' + id + '">' + t.catG(q[0], q[1], .95) + '</g>'; };
  var KE = function (o) { return Object.assign({ cls: 'keep', now: [] }, o); };
  // the album, large: 430 wide. The left page has small old photos, the right one the photo of yesterday
  var album = function (x, y, o, o2) { return part(t.albumG(x, y, 430, 290) + t.mini(x + 28, y + 34, 72, 62, { book: 1 }) + t.mini(x + 116, y + 34, 72, 62, { flower: 1 }) + t.mini(x + 28, y + 120, 72, 62, { f: '#8FB59A' }) + t.mini(x + 116, y + 120, 72, 62, {}) + '<path class="own" d="M' + (x + 30) + ',' + (y + 212) + ' h150 M' + (x + 30) + ',' + (y + 230) + ' h104" stroke="#C3CEE0" stroke-width="4" stroke-linecap="round"/>', KP(o)) + part(t.mini(x + 238, y + 40, 168, 160, { line: '#2F7D55', lw: 5 }) + k.tick(x + 404, y + 42) + text(x + 322, y + 238, 'yesterday', { a: 'middle', s: 'font-size:24px;font-weight:650;fill:#1F5F40' }), KP(o2)); };
  S[3] = function () {
    var s = '', go = {}, j, X = 412, Y = 446, z = 1.75, w = Math.max(700, L(3, '@pushes')), D = L(3, '@pushes', 640) > 1340 ? L(3, '@pushes', 640) : 1340;
    s += part(t.room(X, Y, z), KE({ on: 0 }));
    s += part('<ellipse class="halo" cx="270" cy="238" rx="52" ry="44"/>' + t.inRoom(X, Y, z, t.shelfAlbum()), { on: 0, off: '5@photo', cls: 'keep', now: ['5@shelf'] }) + part(t.inMirror(X, Y, z, vase('vb3', 1)), KE({ on: 1, off: 4, wait: '@blue' })) + part(t.inMirror(X, Y, z, cat('cb3', 1)), KE({ on: 3 })) + part(t.inMirror(X, Y, z, bits(1)), KE({ on: 3, wait: D }));
    s += part(t.inRoom(X, Y, z, cat('ca3')), KE({ on: 3 })) + part(t.inRoom(X, Y, z, vase('va3')), KE({ on: 1, off: 4, wait: '@blue' })) + part(t.inRoom(X, Y, z, bits()), KE({ on: 3, wait: D }));
    s += t.cell(770, 104, 430, 46, 'before the mirror: a blue vase', O(1, '@blue', '3@pushes', ['1@vase']), '') + t.cell(770, 162, 430, 46, 'in the mirror: the same vase', O(2, '@same', '3@pushes', ['2@same']), '') + t.cell(770, 104, 430, 46, 'broken', O(3, L(3, '@broken'), 0, ['3@broken']), 'bad') + t.cell(770, 162, 430, 46, 'broken in the mirror too', O(3, '@mirror', 0, ['3@mirror']), 'bad');
    s += t.cell(770, 220, 430, 46, 'a mirror shows what is now', O(4, '@shows', 0, ['4@now']), 'blue') + t.cell(770, 278, 430, 46, 'it cannot show what was before', O(4, '@cannot', 0, ['4@before']), 'bad');
    s += album(770, 342, O(5, '@album', 0, ['5@album', '6@album']), O(5, '@photo', 0, ['5@whole', '6@open']));
    for (j = 0; j <= 6; j++) (function (j) { go[j] = function (mv) { var m = mv && j === 3; ['va3', 'vb3'].forEach(function (id) { k.fly(id, m, m ? [[0, [0, 0], 1], [w, [0, 0], 1], [w + 240, [11, 5.5], 1], [w + 600, [32, 41], 1], [w + 620, [32, 41], 0]] : [[0, [0, 0], j > 2 ? 0 : 1]]); }); ['ca3', 'cb3'].forEach(function (id) { k.fly(id, m, m ? [[0, [-14, -7], 0], [160, [-14, -7], 1], [w, [4, 2], 1], [w + 260, [12, 6], 1]] : [[0, [12, 6], j > 2 ? 1 : 0]]); }); }; })(j);
    return { s: s, dy: 0, go: go };
  };

  // the strip of film: the photo, then four pictures, then a long way is over
  S[4] = function () {
    var s = '', X = 282, Y = 316, z = 1.05, FW = 232, FR = [['', {}], ['new flowers', { flower: 1 }], ['a book', { book: 1 }], ['the cat comes', { cat: 1, book: 1 }], ['broken', { broken: 1, cat: 1, book: 1 }]], i, y = 478;
    s += part(t.room(X, Y, z) + t.inRoom(X, Y, z, t.shelfAlbum()), KE({ on: 0 })) + part(t.inMirror(X, Y, z, cat('cb4', 1) + bits(1)), KE({ on: 0 })) + part(t.inRoom(X, Y, z, cat('ca4') + bits()), KE({ on: 0 }));
    s += part(t.inRoom(X, Y, z, PRO.K.WallCam(0, 0)), { on: 3, now: [], cls: 'keep', wait: '@camera' });
    s += part(t.inRoom(X, Y, z, '<path d="' + t.mirD + '" fill="none" stroke="#3F7BD8" stroke-width="3.400" stroke-linejoin="round"/>'), { on: 1, off: 2, now: [], cls: 'keep', wait: '@mirror' });
    s += t.cell(520, 104, 330, 46, 'the mirror = the copy', O(1, '@copy', 0, ['1@copy']), 'blue') + t.cell(870, 104, 330, 46, 'it follows each change', O(1, '@follows', '1@mistake'), '') + t.cell(870, 104, 330, 46, 'also a mistake', O(1, '@mistake', 0, ['1@mistake']), 'bad');
    s += t.cell(520, 166, 330, 46, 'the photo = the backup', O(2, '@backup', 0, ['2@backup']), 'blue') + t.cell(870, 166, 330, 46, 'all files, at one moment', O(2, '@files', 0, ['2@moment']), '');
    s += t.cell(520, 228, 330, 46, 'the film = the stored log', O(4, '@stored', 0, ['4@stored']), 'blue') + t.cell(870, 228, 330, 46, 'from the photo until now', O(3, '@until', 0, ['3@until']), '');
    // the photo and the film
    s += part(t.hl(96, y, 156, 140) + '<rect class="own" x="96" y="' + y + '" width="156" height="140" rx="6" fill="#fff" stroke="#8FA3C4" stroke-width="1.600"/>' + t.mini(106, y + 10, 136, 92, {}) + text(174, y + 128, 'the photo', { a: 'middle', s: 'font-size:21px;font-weight:650' }), KP(O(2, '@photo', 0, ['2@photo', '5@photo'])));
    for (i = 1; i < 5; i++) (function (i) { var x = 272 + (i - 1) * FW, h = '', d; for (d = 0; d < 11; d++) h += '<rect x="' + (x + 6 + d * 21) + '" y="' + (y + 5) + '" width="10" height="8" rx="2" fill="#E9EEF6"/><rect x="' + (x + 6 + d * 21) + '" y="' + (y + 101) + '" width="10" height="8" rx="2" fill="#E9EEF6"/>'; s += part('<g class="own"><rect x="' + x + '" y="' + y + '" width="' + (FW + 1) + '" height="114" fill="#33405E"/>' + h + '</g>' + t.mini(x + 10, y + 17, FW - 20, 80, FR[i][1]), KP(O(3, L(3, '@films', (i - 1) * 420)))) + t.tx(x + FW / 2, y + 138, FR[i][0], O(3, L(3, '@films', (i - 1) * 420)), { a: 'middle', s: 'font-size:20.5px;font-weight:650;fill:' + (i === 4 ? '#8E4636' : '#22304F') }); })(i);
    s += t.arrow('M104,458 H670', 676, 458, 'r', O(5, '@play'), '#2F7D55') + part('<path class="own" d="M736,440 V604" stroke="#2F7D55" stroke-width="6" stroke-linecap="round"/><rect class="own" x="676" y="412" width="120" height="36" rx="8" fill="#2F7D55"/>' + text(736, 438, 'stop', { a: 'middle', s: 'font-size:23px;font-weight:700;fill:#fff' }), KP(O(5, '@stop')));
    // one thing is different
    s += t.sheet(520, 290, 330, 110, O(6, '@photo', 0, ['6@photo'])) + part(t.mini(536, 304, 100, 82, {}), KP(O(6, '@photo'))) + t.tx(652, 332, 'a photo:', O(6, '@photo'), S22()) + t.tx(652, 376, 'no vase', O(6, '@no'), { s: 'font-size:25px;font-weight:650;fill:#8E4636' });
    s += t.sheet(870, 290, 330, 110, O(6, '@backup', 0, ['6@backup'])) + part(k.known('backup', 912, 345, 54), KP(O(6, '@backup'))) + t.tx(956, 332, 'a backup:', O(6, '@backup'), S22()) + t.tx(956, 376, 'the real rows', O(6, '@real'), { s: 'font-size:25px;font-weight:650;fill:#1F5F40' });
    var go = {}, j; for (j = 0; j <= 6; j++) go[j] = function () { ['ca4', 'cb4'].forEach(function (id) { k.fly(id, false, [[0, [12, 6], 1]]); }); };
    return { s: s, dy: 0, go: go };
  };

  S[5] = function () {
    k.dir = ''; var F = t.flights('s5'), s = '', i, PG = '$ pg_basebackup -h main -U sfz -D $PGDATA -R -c fast';
    s += t.cell(80, 104, 270, 46, 'two years ago', O(1, '@two', '3@so', ['1@two']), '') + t.cell(80, 104, 270, 46, 'then', O(3, '@so', 0), '');
    [0, 1, 2].forEach(function (i) { s += t.cm(112 + i * 70, 202, .9, 'ok', O(1, '@stood', '2@night')) + t.cm(112 + i * 70, 202, .9, 'bad', O(2, '@night', '3@so', ['2@shop'])) + t.cm(112 + i * 70, 202, .9, 'ok', O(3, '@so', 0, ['4@work'])); });
    s += t.db('main', O(1, '@database', '2@broke', ['1@database']), '', 'its only database') + t.db('main', O(2, '@broke', '3@so', ['2@disk']), 'bad', 'its only database') + t.db('main', O(3, '@so', 0, ['4@main']), '');
    s += part(k.known('disk', 448, 200, 52) + text(486, 208, 'its disk', S22()), KP(O(1, '@one', '2@broke'))) + part(k.known('disk', 448, 200, 52, { state: 'dead' }) + '<path class="own" d="M452,170 l-9,20 l12,8 l-8,26" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round"/><path class="own" d="M452,170 l-9,20 l12,8 l-8,26" fill="none" stroke="#7A3424" stroke-width="2.400" stroke-linejoin="round"/>' + text(486, 208, 'its disk broke', S22('bad')), KP(O(2, '@broke', '3@so')));
    s += part(t.moonG(648, 200, 1.1) + text(680, 208, 'a full night', S22('bad')), KP(O(2, '@full', '3@so')));
    // the files, and the second computer
    for (i = 0; i < 4; i++) s += part(t.flG(410 + i * 62, 158, 50, 60, 'ok') + '<path class="own" d="M' + (420 + i * 62) + ',182 h26 M' + (420 + i * 62) + ',194 h18" stroke="#79AF8E" stroke-width="3" stroke-linecap="round"/>', KP(O(3, '@builds')));
    s += t.tx(668, 196, 'its files', O(3, '@builds'), { s: 'font-size:21px;font-weight:650' });
    s += t.db('copy', O(3, '@second', '4@it', ['3@second']), 'off', 'empty computer', 'rack') + t.db('copy', O(4, '@it', 0, ['6@copy']), '', 'the new computer', 'rack');
    for (i = 0; i < 4; i++) { F.add(4, L(4, '@takes', i * 420), t.flG(-20, -24, 40, 48, 'ok'), 'M' + (440 + i * 62) + ',188 C620,120 800,120 ' + (896 + i * 62) + ',188', 760); s += part(t.flG(870 + i * 62, 158, 50, 60, 'ok') + '<path class="own" d="M' + (880 + i * 62) + ',182 h26 M' + (880 + i * 62) + ',194 h18" stroke="#79AF8E" stroke-width="3" stroke-linecap="round"/>', KP(O(4, L(4, '@takes', 840 + i * 420)))); }
    s += t.way('pay', O(3, '@so'), '#3F8F5F'); [0, 1].forEach(function (i) { F.add(4, L(4, '@goes', i * 500), t.qd('ok'), 'M262,184 H380', 460); });
    s += t.ter(80, 276, 1120, 1, 'the new computer', [[PG, O(3, '@one'), 0, 0, 'ty5', L(3, '@one', 240), 42]], O(3, '@one', 0, ['3@command']), 34);
    s += t.two(80, 396, 360, 84, '-h main', 'take the files from main', O(4, 0, 0, ['4@files']), 'blue', [23, 21]) + t.two(460, 396, 360, 84, '-D $PGDATA', 'put them into this folder', O(4, '@over', 0, ['4@over']), 'blue', [23, 21]);
    s += t.sheet(840, 396, 360, 84, O(5, '@test', 0, ['5@three'])) + part(k.known('stopwatch', 882, 438, 46) + text(916, 423, 'a test: 1.5 GB', S22()) , KP(O(5, '@gigabytes'))) + t.tx(916, 465, '3 seconds', O(5, '@three'), { s: 'font-size:26px;font-weight:700;fill:#1F5F40' });
    s += t.sheet(80, 500, 1120, 136, O(6, 0, 0, ['6@file'])) + t.tx(104, 536, 'In the new folder, made by -R', O(6, 0), B) + t.fl(104, 554, 56, 64, '', O(6, '@empty'), 'blue') + t.tx(176, 582, 'standby.signal', O(6, '@empty'), { c: 'mono', s: 'font-size:22px;font-weight:600' }) + t.tx(176, 612, 'an empty file', O(6, '@empty'), t.k20) + t.cell(420, 562, 220, 50, 'you are a copy', O(6, '@says', 0, ['6@copy']), 'blue');
    s += part('<rect class="own" x="664" y="562" width="512" height="50" rx="8" fill="#15171A"/><text class="mono" x="680" y="594" style="font-size:20px;fill:#E9EBEE">primary_conninfo = \'... <tspan fill="#E9CF5E">host=main</tspan> ...\'</text>', KP(O(6, '@name')));
    return k.typed(F.out({ s: s, dy: 0 }, 6), 6);
  };

  S[6] = function () {
    var F = t.flights('s6'), s = '', i, INS = "INSERT INTO shops VALUES (40001, 'Flower shop');", QS = 'SELECT * FROM shops WHERE id = 40001;', y = 294;
    s += [0, 1, 2].map(function (i) { return t.cm(112 + i * 70, 180, .78, 'ok', O(1, L(1, '@changes', i * 160), 0, i ? [] : ['1@changes'])); }).join('') + t.way('pay', O(1, '@come'), '#8794AE') + t.db('main', O(0, 0, 0, ['2@database'])) + t.db('copy', O(0, 0, 0, ['3@copy', '5@copy']));
    for (i = 0; i < 5; i++) s += part(t.flG(408 + i * 50, 160, 38, 44, ''), KP(O(1, '@files', 2))) + part(t.flG(868 + i * 50, 160, 38, 44, ''), KP(O(1, '@files', 2)));
    s += t.tx(672, 190, 'the files', O(1, '@files', 2), t.k20);
    s += t.strip('main', O(2, '@log', 0, ['2@log'])) + t.e('main', 0, 'pay', 'q', O(2, '@log')) + t.e('main', 1, 'pay', 'q', O(2, '@end', 0, ['2@end']));
    s += t.strip('copy', O(3, '@gets')) + t.way('log', O(3, '@gets', 0)) + t.lbl(824, 166, 'log', O(3, '@gets'));
    [0, 1].forEach(function (i) { F.add(3, L(3, '@gets', i * 260), t.entG(42, 'pay', 'q'), 'M560,184 H' + (t.exy('copy', i)[0]), 420); s += t.e('copy', i, 'pay', 'q', O(3, L(3, '@gets', 500 + i * 260))); });
    s += t.cell(80, y, 550, 46, 'a list on the disk: it grows at its end', O(2, '@list', 0, ['2@list']), 'blue') + t.cell(650, y, 550, 46, 'the same changes, in the same order', O(3, '@same', 0, ['3@order']), 'blue');
    // the test
    s += t.ter(80, 356, 550, 4, 'main database, a test', [[t.sql('INSERT INTO shops'), O(4, 0)], [t.sql("  VALUES (40001, 'Flower shop');"), O(4, 0, 0, ['4@adds'])], ['INSERT 0 1', O(4, '@shop')], [t.sql('DELETE FROM bank_accounts;'), O(6, 0, 0, ['6@delete'])]], O(4, 0), 28);
    s += t.ter(650, 356, 550, 4, 'copy, a test', [[' 40001 | ' + t.green('Flower shop'), O(4, '@copy#1', 0, ['4@copy'])], [t.sql('DELETE FROM shops WHERE id = 40001;'), O(5, '@refuses')], [t.red('ERROR:  cannot execute DELETE in a'), O(5, '@all')], [t.red('read-only transaction'), O(5, '@all')]], O(4, 0), 28);
    s += t.e('main', 2, '+ shop', 'blue', O(4, '@adds'), 2); F.add(4, L(4, '@two', 0), t.entG(88, '+ shop', 'blue'), 'M600,184 H' + t.exy('copy', 2, 2)[0], 420); s += t.e('copy', 2, '+ shop', 'blue', O(4, '@copy'), 2);
    s += t.two(80, 548, 265, 84, 'a new shop', '2 ms later', O(4, '@two', 0, ['4@two']), 'blue', [22, 25]) + t.cell(650, 548, 550, 84, 'only from the log: all others are refused', O(5, '@only', 0, ['5@only']), 'blue', { s: 'font-size:23px;font-weight:650;fill:#22304F' });
    s += t.e('main', 4, 'DELETE', 'bad', O(6, '@delete', 0, ['6@delete']), 2); F.add(6, L(6, '@goes', 0), t.entG(88, 'DELETE', 'bad'), 'M690,184 H' + t.exy('copy', 4, 2)[0], 480); s += t.e('copy', 4, 'DELETE', 'bad', O(6, L(6, '@goes', 500)), 2);
    s += t.acc('main', '40,000', O(5, 0, '6@delete'), 'ok') + t.acc('copy', '40,000', O(5, 0, '6@gone'), 'ok') + t.acc('main', '0', O(6, '@delete'), 'bad') + t.acc('copy', '0', O(6, '@gone'), 'bad') + t.two(365, 548, 265, 84, '40,000 deletes', '16 ms later: 0 rows', O(6, '@sixteen', 0, ['6@sixteen']), 'bad', [22, 25]);
    return F.out({ s: s, dy: 0 }, 6);
  };
})();
