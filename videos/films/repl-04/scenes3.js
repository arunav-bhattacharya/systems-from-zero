/* Steps 14 to 20: the backup of the night, the stored log, the second of the mistake, the restore up to one second before, one second too late, only the lost rows, and how long it takes. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, MID = t.MID, O = k.O3, Z = { on: 0, now: [] }, S22 = t.S22, S21 = t.S21, right = t.right;
  var OLD = 'DE9502800012', NEW = 'DE9900000012', CNT = 'SELECT count(*) FROM bank_accounts;';
  // the store: the card, the box, the pieces 07 to 0A
  var PC = ['07', '08', '09', '0A'], store = function (o) { return t.db('store', o); }, pcs = function (o, kind) { return PC.map(function (q, i) { return t.pc(i, q, o, kind); }).join(''); };

  S[14] = function () {
    var F = t.flights('s14'), s = '', i;
    s += t.time(80, 104, '14:35', O(1, 0, 0, ['1@afternoon'])) + t.tx(244, 134, 'December', O(1, '@december'), t.k20) + W.who('Mia', 140, 236, .95, O(1, 0), {}, 0) + t.tx(200, 212, 'Mia', O(1, 0), B);
    s += t.db('main', O(0, 0, 0, ['1@zero', '2@main'])) + t.db('copy', O(0, 0)) + t.strip('main', O(0, 0)) + t.strip('copy', O(0, 0)) + t.way('log', O(0, 0)) + t.acc('main', '0', O(1, '@zero'), 'bad') + t.acc('copy', '0', O(1, L(1, '@zero', 200)), 'bad') + t.e('main', 0, 'pay', 'q', Z) + t.e('main', 1, 'DELETE', 'bad', Z, 2) + t.e('main', 3, 'pay', 'q', Z) + t.e('copy', 0, 'pay', 'q', Z) + t.e('copy', 1, 'DELETE', 'bad', Z, 2) + t.e('copy', 3, 'pay', 'q', Z);
    s += store(O(2, '@another', 0, ['2@store'])) + t.way('file', O(2, '@takes')) + part(t.moonG(408, 270, .7) + text(428, 277, '02:00', { s: 'font-size:20.5px;font-weight:650' }), KP(O(2, '@night'))) + t.lbl(516, 277, 'all files', O(2, '@files'), 0, 'start');
    for (i = 0; i < 3; i++) F.add(2, L(2, '@files', i * 340), t.flG(-15, -18, 30, 36, 'ok'), 'M500,210 V360', 560);
    s += t.bk(O(2, L(2, '@files', 500), 0, ['3@backup', '4@files', '6@backup']));
    s += t.two(850, 294, 350, 64, 'the same command', 'pg_basebackup', O(3, '@command', 0, ['3@same']), 'blue', [21, 21]) + t.cell(850, 372, 350, 62, 'no log goes to this box', O(3, '@follow', 0, ['3@nobody']), 'q', S22('q'));
    s += t.db('rest', O(4, 0, '4@starts', ['4@empty']), 'off', 'empty computer', 'rack') + t.db('rest', O(4, '@starts', 0, ['5@shop'])) + t.way('rest', O(4, '@starts'));
    for (i = 0; i < 3; i++) F.add(4, L(4, '@starts', -400 + i * 260), t.flG(-15, -18, 30, 36, 'ok'), 'M440,364 H230', 480);
    s += t.acc('rest', '40,000', O(4, '@there'), 'ok') + t.q12('rest', 'shop 12: ' + OLD, O(5, '@twelve', 0, ['6@old']), '');
    s += t.ter(80, 456, 550, 4, 'restored database', [[t.sql(CNT), O(4, '@starts', 5)], ['     ' + t.green('40000'), O(4, '@accounts', 5, ['4@there'])], [t.sql('SELECT * FROM bank_accounts'), O(5, 0), 0, 0], [t.sql('WHERE shop_id = 12;'), O(5, 0), 0, 1], ['      12 | ' + OLD, O(5, '@twelve', 0, ['5@twelve', '6@old']), 0, 2.1]], O(4, '@starts'), 29);
    s += t.sheet(650, 456, 550, 170, O(5, '@morning')) + t.tx(674, 490, 'Shop 12 this morning', O(5, '@morning'), B) + t.cell(674, 506, 112, 44, '10:15', O(5, '@morning', 0, ['5@morning']), '', S22()) + right(794, 826, 528, O(5, '@changed')) + t.cell(834, 506, 342, 44, 'new: ' + NEW, O(5, '@changed', 0, ['5@changed']), 'ok', S22('ok')) + t.cell(674, 564, 502, 48, 'the money goes to the old account', O(6, '@money', 0, ['6@wrong']), 'bad');
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[15] = function () {
    var F = t.flights('s15'), s = '', go = {}, j, i, px = function (i) { return t.sx('main', 0) + 37 + i * 81; }, ent = function (i, o, kind) { return t.entAt(px(i), 184, 75, PC[i], kind || 'blue', o, 21); };
    s += t.db('main', O(0, 0, '5@burns', ['1@log'])) + t.db('main', O(5, '@burns', 0, ['5@burns']), 'bad', 'main burns') + t.db('copy', O(0, 0, '5@copy')) + t.db('copy', O(5, '@copy', 0, ['5@copy']), 'bad', 'the copy too') + t.strip('main', O(0, 0)) + store(O(0, 0, 0, ['3@store'])) + t.bk(O(0, 0, 0, ['3@backup', '6@photo']));
    s += t.cell(80, 104, 270, 46, 'since 02:00', O(1, '@since', 0, ['1@since']), 'blue') + t.cell(866, 168, 318, 52, 'follows the log', O(0, 0, '5@copy'), 'q', S22('q')) + t.cell(866, 168, 318, 52, 'gone', O(5, '@copy'), 'bad', S22('bad'));
    s += '<g>' + part('<g id="pc15">' + t.entG(75, '07', 'blue', 21) + '</g>', { on: 1, off: 3, cls: 'keep', wait: '@all' }) + '</g>' + [1, 2, 3].map(function (i) { return ent(i, O(1, L(1, '@all', i * 160), i === 9 ? 0 : 0, ['1@log'])); }).join('');
    s += ent(0, O(3, '@setting'));
    // the paper basket
    s += part('<g class="own"><path d="M250,176 h90 l-10,60 h-70 Z" fill="#E6EAF1" stroke="#6E7F9E" stroke-width="2" stroke-linejoin="round"/><path d="M268,186 l5,42 M286,186 l2,42 M305,186 l-2,42 M322,186 l-5,42" stroke="#A3AEC2" stroke-width="2"/></g>', KP(O(2, '@throws', '3@setting', ['2@old']))) + t.lbl(86, 212, 'thrown away', O(2, '@away', '3@setting'), 'bad', 'start');
    s += t.way('piece', O(3, '@each'), '#4F7FCB') + t.lbl(706, 277, 'each full piece', O(3, '@full'), 0, 'start');
    [0, 1, 2].forEach(function (i) { F.add(3, L(3, '@goes', i * 300), t.entG(50, PC[i], 'blue'), 'M' + px(i) + ',206 C' + px(i) + ',260 ' + (579 + i * 56) + ',260 ' + (579 + i * 56) + ',360', 560); s += t.pc(i, PC[i], O(3, L(3, '@goes', 640 + i * 300), 0, ['6@stored']), 'blue'); });
    F.add(4, L(4, '@goes', 0), t.entG(50, PC[3], 'arrb'), 'M' + px(3) + ',206 C' + px(3) + ',260 747,260 747,360', 560); s += t.pc(3, PC[3], O(4, L(4, '@goes', 640), 0, ['4@empty', '6@stored']), 'off');
    s += t.two(850, 294, 350, 64, 'one more setting:', 'keep each piece', O(3, '@setting', 0, ['3@setting']), 'blue', [21, 21]) + t.ter(80, 456, 550, 1, 'the store', [['000000010000000000000009  16 MB', O(4, '@piece', 0, ['4@sixteen'])]], O(4, 0), 30) + t.clk(700, 502, 38, 0, 15, O(4, '@quiet')) + t.tx(756, 492, 'after one minute,', O(4, '@minute', 0, ['4@minute']), B) + t.tx(756, 526, 'also a half empty piece', O(4, '@half'), B);
    s += t.cell(850, 372, 350, 62, 'lost: about one minute', O(5, '@minute', 0, ['5@lost']), 'blue', S22('blue'));
    // the picture of the camera again
    s += part(t.hl(80, 562, 130, 76) + t.mini(80, 562, 130, 76, {}), KP(O(6, '@photo', 0, ['6@photo']))) + [0, 1, 2].map(function (i) { var X = 226 + i * 134; return part('<rect class="own" x="' + X + '" y="562" width="135" height="76" fill="#33405E"/>' + t.mini(X + 7, 571, 121, 58, [{ flower: 1 }, { book: 1 }, { cat: 1, book: 1 }][i]), KP(O(6, L(6, '@film', i * 160)))); }).join('') + t.cell(650, 570, 550, 60, 'the film begins at the photo', O(6, '@begins', 0, ['6@film']), 'blue');
    for (j = 0; j <= 6; j++) (function (j) { go[j] = function (mv) { var m = mv && j === 2, w = Math.max(60, L(2, '@throws')), a = [px(0), 184]; k.fly('pc15', m, m ? [[0, a, 1], [w, a, 1], [w + 320, [430, 266], 1], [w + 620, [330, 266], 1], [w + 860, [295, 212], 1], [w + 1000, [295, 206], 0]] : [[0, j > 1 ? [295, 206] : a, j > 1 ? 0 : 1]]); }; })(j);
    return F.out({ s: s, dy: 0, go: go }, 6);
  };

  S[16] = function () {
    var s = '', X = function (h) { return 500 + (h - 2) * 52; }, dy = 206, sx = function (v) { return 186 + v * 191; }, LR = [0, 1, 2, 3.3, 4.6, 5.6], y = 262, tx = function (id, w, tm) { return 'tx: ' + id + ', ... desc: ' + w + (tm ? ' 2026-12-14 ' + tm + ' UTC' : ''); };
    s += W.who('Mia', 136, 196, 1.1, O(1, 0, 0, ['1@mia']), {}, 0) + t.cell(204, 142, 240, 52, 'about 14:30?', O(1, '@about', 0, ['1@about']), 'q');
    s += part('<path class="own" d="M500,' + dy + ' H1196" stroke="#8794AE" stroke-width="3" stroke-linecap="round"/>' + [[2, '02:00'], [10.25, '10:15']].map(function (q) { return '<path class="own" d="M' + X(q[0]) + ',' + (dy - 8) + ' v16" stroke="#4A5E85" stroke-width="3"/>' + text(X(q[0]), dy + 34, q[1], { a: 'middle', s: 'font-size:21px;font-weight:650' }); }).join('') + text(500, 130, 'the day', { s: 'font-size:20.5px;fill:#4A5670' }), KP(O(0, 0, 0, ['1@stop']))) + t.tx(X(2), dy - 20, 'backup', O(0, 0), { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }) + t.tx(X(10.25), dy - 20, 'shop 12', O(0, 0), { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' });
    s += part('<rect class="own" x="' + X(14.1) + '" y="' + (dy - 17) + '" width="' + (X(14.95) - X(14.1)) + '" height="34" rx="8" fill="#F6E3B4" fill-opacity=".7" stroke="#C9A94C" stroke-width="1.600"/>' + text(1200, dy - 27, 'somewhere here', { a: 'end', s: 'font-size:20.5px;font-weight:650' }), KP(O(1, '@half', 4))) + part('<path class="own" d="M' + X(14.52) + ',' + (dy - 16) + ' v32" stroke="#B4553F" stroke-width="5" stroke-linecap="round"/>' + text(X(14.52), dy + 38, '14:31:08', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#8E4636' }), KP(O(4, '@fourteen')));
    k.dir = 'log';
    s += t.ter(80, y, 1120, 6.7, 'the store', [['$ pg_waldump 00000001000000000000000A', O(2, '@tool', 0, ['2@tool'])], [tx(809, 'COMMIT', '14:31:05.111716'), O(2, '@entries')], [tx(810, 'COMMIT', '14:31:05.456763'), O(2, L(2, '@entries', 300), 0, ['2@commit'])], [tx(811, 'DELETE'), O(3, '@one', 0, ['3@deletes'])], [t.red(tx(811, 'COMMIT', '14:31:08.124922')), O(4, 0, 0, ['4@commit'])], [tx(812, 'COMMIT', '14:45:00.115611'), O(4, L(4, 0, 500))]].map(function (q, i) { return [q[0], q[1], 0, LR[i]]; }), O(2, 0), 27);
    s += t.cell(640, y + 66 + LR[3] * 27 - 17, 330, 34, '40,000 lines like this one', O(3, '@forty', 0, ['3@forty']), 'bad', { s: 'font-size:21px;font-weight:650;fill:#8E4636' }) + t.cell(990, y + 66 + LR[3] * 27 - 17, 190, 34, 'this is hers', O(3, '@hers', 0, ['3@hers']), 'bad', { s: 'font-size:21px;font-weight:650;fill:#8E4636' });
    // the seconds, near
    s += part('<path class="own" d="M130,602 H1190" stroke="#8794AE" stroke-width="3" stroke-linecap="round"/>' + [5, 6, 7, 8, 9, 10].map(function (v, i) { return '<path class="own" d="M' + sx(i) + ',594 v16" stroke="#4A5E85" stroke-width="3"/>' + text(sx(i), 636, '14:31:' + (v < 10 ? '0' : '') + v, { a: 'middle', s: 'font-size:21px;font-weight:600' }); }).join('') + [0.1, .45].map(function (v) { return '<circle class="own" cx="' + sx(v) + '" cy="602" r="7" fill="#8A94A6" stroke="#fff" stroke-width="1.500"/>'; }).join('') + text(sx(.27), 584, 'pay', { a: 'middle', s: 'font-size:20px;fill:#4A5670' }), KP(O(4, 0)));
    s += t.flag(sx(3.12), 602, 84, 'the DELETE', O(4, '@eight', 0, ['4@eight']), 'bad') + t.flag(sx(2), 602, 84, 'stop here', O(5, '@seven', 0, ['5@good']), 'ok', 'l');
    return { s: s, dy: 0 };
  };

  S[17] = function () {
    var F = t.flights('s17'), s = '', i, T2 = "recovery_target_time = '2026-12-14 14:31:07+00'", kw = function (q) { return q.replace(/'[^']*'/, function (w) { return '<tspan fill="#6AAB73">' + w + '</tspan>'; }); };
    s += [0, 1, 2].map(function (i) { return t.cm(112 + i * 70, 180, .8, 'ok', O(0, 0, 0, i === 1 ? ['1@payments'] : [])); }).join('') + t.way('pay', Z, '#3F8F5F') + t.db('main', O(0, 0, 0, ['1@real'])) + t.strip('main', Z) + t.e('main', 0, 'pay', 'q', Z) + t.e('main', 1, 'DELETE', 'bad', Z, 2) + t.es('main', 3, 4, Z) + t.e('main', 5, 'pay', 'ok', O(1, '@payments')) + t.e('main', 6, 'pay', 'ok', O(1, '@right')) + t.acc('main', '0', Z, 'bad');
    F.add(1, L(1, '@takes', 0), t.qd('ok'), 'M262,184 H380', 420);
    s += store(Z) + t.bk(O(0, 0, 0, ['1@backup', '2@files'])) + pcs(O(0, 0, 0, ['3@stored']), 'blue') + t.arrow('M534,346 V256', 534, 250, 'u', O(1, '@over', 2), '#C4674F') + t.cell(554, 250, 246, 38, 'never over the real one', O(1, '@never', 2, ['1@never']), 'bad', { nf: 1, s: 'font-size:21px;font-weight:650;fill:#8E4636' });
    s += t.db('rest', O(2, '@empty', '4@starts', ['2@computer']), 'off', 'empty computer', 'rack') + t.db('rest', O(4, '@starts', 0, ['4@database', '6@waits'])) + t.way('rest', O(2, '@files'));
    for (i = 0; i < 3; i++) F.add(2, L(2, '@files', i * 300), t.flG(-15, -18, 30, 36, 'ok'), 'M440,364 H200', 520);
    s += t.cell(96, 352, 238, 52, 'the files of 02:00', O(2, L(2, '@files', 700), '4@changes'), 'ok', S21('ok')) + t.cell(96, 352, 238, 52, 'makes the changes', O(4, '@changes', '6@forty'), 'blue', S21('blue'));
    s += W.ide(80, 456, 640, 180, 'restored database: its folder', O(3, 0), '') + W.src(92, 528, 616, 1, '<tspan fill="#7A7E85"># recovery.signal: an empty file</tspan>', O(3, '@empty', 0, ['3@restore'])) + W.src(92, 564, 616, 2, kw("restore_command = 'cp /store/log/%f %p'"), O(3, '@where', 0, ['3@where'])) + W.src(92, 600, 616, 3, kw(T2), O(3, '@when', 0, ['3@stop']));
    // the changes that it makes, one after the other
    s += t.sheet(850, 294, 350, 140, O(4, '@makes')) + t.tx(868, 328, 'it makes these changes', O(4, '@makes'), S22());
    [['10:15 shop 12', 150, 941, 'blue', 4, '@changes'], ['pay', 56, 1052, 'q', 4, '@stored'], ['DELETE', 94, 1135, 'bad', 5, '@large']].forEach(function (q) { s += t.entAt(q[2], 364, q[1], q[0], q[3], O(q[4], q[5], 0, q[4] === 5 ? ['5@transaction'] : [])); });
    s += part('<path class="own" d="M1084,340 V392" stroke="#2F7D55" stroke-width="5" stroke-linecap="round"/>' + text(1084, 420, 'stop: 14:31:07', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:#1F5F40' }), KP(O(5, '@stops', 0, ['5@stops'])));
    [0, 1, 2, 3].forEach(function (i) { var b = i < 3 ? 4 : 5; F.add(b, i < 3 ? L(4, '@makes', i * 360) : L(5, '@large', -300), t.flG(-15, -18, 30, 36, 'blue'), 'M' + (579 + i * 56) + ',340 C' + (579 + i * 56) + ',262 300,262 240,300', 620); });
    s += t.ter(740, 456, 460, 4, 'restored database', [['starting point-in-time recovery', O(4, '@starts')], ['recovery stopping before commit', O(5, '@stops', 0, ['5@before'])], [' of transaction 811', O(5, '@stops', 0, ['5@before'])], ['pausing at the end of recovery', O(6, '@waits', 0, ['6@waits'])]], O(4, 0), 28);
    s += t.acc('rest', '40,000', O(6, '@forty', 0, ['6@forty']), 'ok') + t.q12('rest', 'shop 12: ' + NEW, O(7, '@twelve', 0, ['7@new']), 'ok');
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[18] = function () {
    var s = '', P = { b: 250, a: 420, p1: 590, p2: 680, d: 830, n: 1010, e: 1110 }, y = 150, bar = function (x0, x1, yy, kind, o, tip) { var c = t.DC[kind]; return part('<path class="own" d="M' + x0 + ',' + yy + ' H' + (x1 - 4) + '" stroke="' + c + '" stroke-width="9" stroke-linecap="round"/><path class="own" d="M' + x1 + ',' + (yy - 17) + ' v34" stroke="' + c + '" stroke-width="6" stroke-linecap="round"/>', Object.assign({ cls: 'keep' }, o)); };
    s += part('<rect class="own" x="140" y="126" width="1060" height="48" rx="8" fill="#F6F8FC" stroke="#C3CEE0" stroke-width="1.400"/>' + text(80, 158, 'log', B), KP(Z));
    [['backup', P.b - 52, 104, 'ok', '02:00'], ['shop 12', P.a, 104, 'blue', '10:15'], ['pay', P.p1, 60, 'q', '14:31:05'], ['pay', P.p2 - 20, 60, 'q', ''], ['DELETE', P.d, 110, 'bad', '14:31:08'], ['pay', P.n, 60, 'q', '14:45'], ['pay', P.e, 60, 'q', '']].forEach(function (q) { s += t.entAt(q[1], y, q[2], q[0], q[3], O(0, 0, 0, q[0] === 'DELETE' ? ['2@mistake'] : q[0] === 'backup' ? ['3@backup'] : []), 21) + (q[4] ? t.tx(q[0] === 'pay' && q[1] === P.p1 ? 625 : q[1], 202, q[4], Z, { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }) : ''); });
    var stop = function (x, yy, v, o, kind) { return t.tx(x + 14, yy + 7, v, o, { s: 'font-size:22px;font-weight:650;fill:' + t.C[kind][2] }); };
    // try 1
    s += t.sheet(80, 226, 1120, 100, O(1, 0, 0, ['1@tries'])) + t.tx(100, 268, '1. too late', O(1, 0), B) + bar(P.b, 904, 262, 'bad', O(1, '@second')) + stop(904, 262, 'stop: 14:31:09', O(1, '@after', 0), 'bad') + t.cell(P.b, 284, 400, 34, 'it made the mistake again', O(2, '@made', 0, ['2@again']), 'bad', S21('bad')) + t.cell(920, 284, 264, 34, 'accounts: 0', O(2, '@zero', 0, ['2@zero']), 'bad', S21('bad'));
    // no way back
    s += t.sheet(80, 340, 1120, 84, O(3, 0, 0, ['3@log'])) + t.tx(100, 390, 'no way back', O(3, 0), B) + t.arrow('M904,384 H640', 634, 384, 'l', O(3, '@log'), '#C4674F') + part('<g class="own"><circle cx="760" cy="384" r="17" fill="#B24A31" stroke="#fff" stroke-width="3"/><path d="M754,378 l12,12 m0,-12 l-12,12" stroke="#fff" stroke-width="3.400" stroke-linecap="round"/></g>', KP(O(3, '@forward'))) + t.cell(P.b, 360, 340, 46, 'begin again with the files', O(3, '@begin', 0, ['3@begin']), 'blue', S22('blue'));
    // try 2
    s += t.sheet(80, 438, 1120, 100, O(4, 0, 0, ['4@tries'])) + t.tx(100, 480, '2. too early', O(4, 0), B) + bar(P.b, 524, 474, 'blue', O(4, '@half')) + stop(524, 474, 'stop: 14:00:00', O(4, '@early', '5@go'), 'blue') + t.cell(P.b, 494, 264, 36, 'accounts: 40,000', O(4, '@accounts', 0, ['4@accounts']), 'ok', S21('ok')) + t.cell(534, 494, 370, 36, 'two payments are missing', O(4, '@last', '5@go', ['4@missing']), 'bad', S21('bad')) + bar(534, 756, 474, 'ok', O(5, '@go')) + stop(756, 474, '14:31:07', O(5, '@on'), 'ok') + t.cell(534, 494, 370, 36, 'now they are there too', O(5, '@on'), 'ok', S21('ok'));
    s += t.cell(80, 556, 1120, 60, 'rather too early: from there, you can go on', O(5, '@rather', 0, ['5@rather']), 'ok', { s: 'font-size:26px;font-weight:650;fill:#1F5F40' });
    return { s: s, dy: 0 };
  };

  S[19] = function () {
    var F = t.flights('s19'), s = '', i;
    s += [0, 1, 2].map(function (i) { return t.cm(112 + i * 70, 180, .8, 'ok', O(1, '@people', 0, ['1@paid'])); }).join('') + t.way('pay', O(1, '@paid'), '#3F8F5F') + t.db('main', O(0, 0, 0, ['2@real', '4@main'])) + t.db('copy', O(0, 0)) + t.strip('copy', Z) + t.strip('main', Z) + t.way('log', Z) + t.e('main', 0, 'DELETE', 'bad', Z, 2) + t.e('copy', 0, 'DELETE', 'bad', Z, 2);
    s += t.entAt(t.exy('main', 2, 4)[0], 184, t.ew(4), '500 payments', 'ok', O(2, 0, 0, ['2@payments'])) + t.entAt(t.exy('copy', 2, 4)[0], 184, t.ew(4), '500 payments', 'ok', O(2, L(2, 0, 400))) + t.acc('main', '0', O(0, 0, '6@typed'), 'bad') + t.acc('main', '2', O(6, '@typed', '7@has'), '') + t.acc('main', '40,000', O(7, '@has', 0, ['7@forty']), 'ok') + t.acc('copy', '0', O(0, 0, '6@typed+200'), 'bad') + t.acc('copy', '2', O(6, L(6, '@typed', 200), '7@copy'), '') + t.acc('copy', '40,000', O(7, '@copy', 0, ['7@copy']), 'ok');
    s += t.db('rest', O(0, 0, 0, ['1@restored', '3@restored'])) + t.acc('rest', '40,000', Z, 'ok') + t.cell(96, 388, 238, 36, 'payments: 500 missing', O(2, '@only', 0, ['2@only']), 'bad', { nf: 1, s: 'font-size:20.5px;font-weight:650;fill:#8E4636' });
    s += t.way('back', O(1, 0, 3), '#C4674F') + t.cell(390, 294, 410, 64, 'the new main database?', O(1, 0, 3, ['1@new']), 'q') + t.cell(390, 372, 410, 62, 'no: it does not have all payments', O(1, '@no', 3, ['1@no']), 'bad', S22('bad'));
    // the file and the extra table
    s += t.arrow('M354,364 H404', 410, 364, 'r', O(3, '@writes'), '#3F8F5F') + t.fl(418, 314, 92, 100, 'file', O(3, '@file', 0, ['3@file', '4@file']), 'ok', 22) + t.tx(464, 434, '40,000 rows', O(3, '@file'), { a: 'middle', s: 'font-size:20.5px;font-weight:650' });
    s += t.arrow('M518,364 H546', 552, 364, 'r', O(4, '@loads'), '#3F8F5F') + t.sheet(560, 314, 240, 100, O(4, '@extra', 0, ['4@extra'])) + part(k.known('table', 594, 346, 40), KP(O(4, '@extra'))) + t.tx(624, 354, 'extra table', O(4, '@table'), S22()) + t.tx(624, 392, '40,000 rows', O(4, '@table'), { s: 'font-size:21px;font-weight:650;fill:#1F5F40' });
    s += t.arrow('M680,308 V256', 680, 250, 'u', O(5, '@takes'), '#3F8F5F') + t.lbl(694, 286, 'shops with no account', O(5, '@no'), 'ok', 'start');
    for (i = 0; i < 4; i++) F.add(5, L(5, '@takes', i * 300), t.entG(70, 'row', 'ok'), 'M680,350 V204', 480);
    s += t.sheet(850, 306, 350, 128, O(6, 0, 0, ['6@shops'])) + t.tx(870, 338, 'typed again at 14:45', O(6, '@typed'), S22()) + t.cell(870, 352, 150, 40, 'shop 300', O(6, '@two', 0, ['6@rows']), 'blue', S21('blue')) + t.cell(1032, 352, 150, 40, 'shop 301', O(6, '@two', 0, ['6@rows']), 'blue', S21('blue')) + t.tx(870, 422, 'these rows stay', O(6, '@stay'), { s: 'font-size:22px;font-weight:650;fill:#1F5F40' });
    s += t.ter(80, 456, 460, 2, 'restored database', [[t.sql('COPY bank_accounts TO STDOUT;'), O(3, '@writes', 0, ['3@file'])], ['  ... 40,000 lines', O(3, '@file')]], O(3, 0), 28);
    s += t.ter(560, 456, 640, 4, 'main database, real', [['COPY 40000', O(4, '@loads', 0, ['4@table'])], [t.sql('INSERT INTO bank_accounts SELECT * FROM back'), O(5, 0, 0, ['5@command'])], [t.sql('ON CONFLICT (shop_id) DO NOTHING;'), O(5, 0, 0, ['5@account'])], [t.green('INSERT 0 39998'), O(7, '@puts', 0, ['7@two'])]], O(4, 0), 28);
    s += t.cell(80, 590, 460, 44, '40,000 - 2 = 39,998', O(7, '@two', 0, ['7@two']), 'ok', S22('ok'));
    return F.out({ s: s, dy: 0 }, 7);
  };

  S[20] = function () {
    var F = t.flights('s20'), s = '', i, X = function (m) { return 106 + (m - 31) * 13.3; }, y = 430, seg = function (a, b, q, o, kind, now) { return t.cell(X(a), y, X(b) - X(a) - 3, 52, q, o, kind, S21(kind)); };
    s += t.sheet(80, 104, 1120, 74, O(1, 0)) + part(k.known('stopwatch', 114, 141, 42) + text(146, 149, 'a test: 1.5 GB', B), KP(O(1, 0, 0, ['1@test']))) + [['files: 1.2 s', '@files'], ['log: 1.9 s', '@log'], ['rows: 0.3 s', '@rows']].map(function (q, i) { return t.cell(350 + i * 210, 118, 196, 46, q[0], O(1, q[1], 0, ['1' + q[1]]), 'blue', S22('blue')); }).join('') + t.cell(990, 118, 196, 46, 'under 4 s', O(1, '@less', 0, ['1@four']), 'ok', S22('ok'));
    s += part(t.hl(80, 200, 330, 92) + '<rect class="sheet" x="80" y="200" width="330" height="92" rx="14"/>' + k.known('object-store', 122, 246, 50) + text(160, 238, 'the store', S22()) + text(160, 272, '90 GB: example', { s: 'font-size:25px;font-weight:650' }), KP(O(2, 0, 0, ['2@ninety']))) + t.line('M424,246 H848', O(2, '@network'), '#8FA3C4', 4) + t.tx(636, 232, 'the network', O(2, '@network', 0, ['2@network']), MID) + part(t.hl(870, 200, 330, 92) + '<rect class="sheet" x="870" y="200" width="330" height="92" rx="14"/>' + k.known('postgres', 912, 246, 50) + text(950, 254, 'restored database', S22()), KP(O(2, '@files')));
    for (i = 0; i < 3; i++) F.add(3, L(3, '@one', i * 260), t.flG(-14, -17, 28, 34, 'ok'), 'M430,246 H850', 900);
    s += t.tx(636, 280, '100 MB in a second', O(3, '@hundred', 0, ['3@megabytes']), { a: 'middle', s: 'font-size:22px;font-weight:650' }) + t.cell(80, 312, 1120, 50, '90,000 MB : 100 = 900 seconds = 15 minutes', O(3, '@need', 0, ['3@fifteen']), 'blue');
    // the afternoon, an example
    s += t.tx(80, 402, 'The afternoon, minute by minute: an example', O(4, 0), B) + part('<path class="own" d="M' + X(31) + ',494 H1196" stroke="#8794AE" stroke-width="3"/>' + [[31, '14:31'], [60, '15:00'], [75, '15:15'], [80, '15:20'], [101, '15:41']].map(function (q) { return '<path class="own" d="M' + X(q[0]) + ',486 v16" stroke="#4A5E85" stroke-width="3"/>' + (q[0] === 80 ? '' : text(X(q[0]), 524, q[1], { a: 'middle', s: 'font-size:20.5px;font-weight:600' })); }).join('') + '<rect class="own" x="1044" y="488" width="14" height="12" fill="#fff"/><path class="own" d="M1040,503 l8,-18 M1054,503 l8,-18" stroke="#8794AE" stroke-width="2.600" stroke-linecap="round"/>' + text(1196, 524, '18:00', { a: 'end', s: 'font-size:20.5px;font-weight:600' }), KP(O(4, 0)));
    s += seg(60, 75, 'files: 15 min', O(4, 0), 'blue') + seg(75, 80, '5', O(4, '@five', 0, ['4@five']), 'blue') + seg(31, 60, 'people search: 29 min', O(5, '@fifty', 0, ['5@search']), 'q') + seg(80, 101, 'people: 21 min', O(5, '@talk', 0, ['5@talk']), 'q') + part('<path class="own" d="M1182,494 V432" stroke="#2E5FB4" stroke-width="3.400"/><rect class="own" x="1064" y="430" width="120" height="52" rx="6" fill="#2E5FB4"/>' + text(1124, 453, 'money to', { a: 'middle', s: 'font-size:20px;font-weight:650;fill:#fff' }) + text(1124, 475, 'the shops', { a: 'middle', s: 'font-size:20px;font-weight:650;fill:#fff' }), KP(O(4, 0)));
    s += t.cell(80, 538, 360, 42, '70 minutes in all', O(5, '@seventy', 0, ['5@seventy']), '', S22()) + t.cell(460, 538, 360, 42, 'the computer: 20', O(5, '@twenty', 0, ['5@computer']), 'blue', S22('blue')) + t.cell(840, 538, 360, 42, 'people: 50', O(5, '@fifty', 0, ['5@fifty']), 'q', S22('q'));
    s += t.cell(80, 594, 550, 46, 'how long can we wait?', O(6, '@how', 0, ['6@wait']), 'blue') + t.cell(650, 594, 550, 46, 'how much may we lose?', O(6, '@much', 0, ['6@lose']), 'blue');
    return F.out({ s: s, dy: 0 }, 6);
  };
})();
