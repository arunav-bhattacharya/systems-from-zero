/* Steps 11 to 19: the clock that runs when nobody pays, a large change, a long report, three simple ideas, the token, the wait with its end, two copies. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, MID = t.MID, M = t.M, Z = { on: 0, now: [] }, O = k.O3, c = k.tokd;
  // an arrow in one line, to the right
  var right = function (x0, x1, y, o, col) { return t.arrow('M' + x0 + ',' + y + ' H' + (x1 - 4), x1, y, 'r', o, col); };
  // a bar with its name at the left and its value at the right
  var bar = function (y, h, x, w, name, val, o, on2, kind, now) { var v = Object.assign({}, o, on2); w = Math.max(2, w); return t.tx(80, y + h / 2 + 8.4, name, o, B) + t.cell(x, y, w, h, '', Object.assign({}, v, { now: now || [] }), kind) + t.tx(x + w + 14, y + h / 2 + 8.4, val, v, kind === 'bad' ? R : kind === 'ok' ? G : B); };
  t.barr = bar; t.right = right;

  // step 11: 1 second = 60 points
  S[11] = function () {
    var F = t.flights('s11'), s = '', y = 530;
    s += t.ter(80, 104, 1120, 7, 'Rosa’s SQL console: copy A, now with no extra wait', [[t.sql('SELECT round(extract(epoch FROM now() - pg_last_xact_replay_timestamp()), 1) AS seconds,'), O(1, '@ask', 0, ['1@age'])], [t.sql('       pg_last_wal_replay_lsn() AS copy;'), O(1, '@ask')], [' seconds |    copy', O(2, '@one')], ['---------+------------', O(2, '@one')], ['     1.1 | 0/167430A0', O(2, '@one#2', 0, ['2@one#2'])], [' ...', O(3, '@again')], ['    ' + t.red('11.2') + ' | 0/167430D8', O(3, '@eleven', 0, ['3@eleven'])]], O(1, 0), 25);
    s += t.cell(80, 380, 1120, 70, 'the age of the last change = how far the copy is behind?', O(1, '@age', 2, ['1@age']), 'blue');
    s += bar(354, 36, 400, 66, '1 second after a payment', '1.1 s', O(2, '@second'), { wait: '@one#2' }, '', ['2@one#2']) + bar(398, 36, 400, 672, '10 seconds, no payment', '11.2 s', O(3, '@nobody'), { wait: '@eleven' }, 'bad', ['3@eleven']);
    s += t.cell(80, 443, 360, 42, 'main: 0/167430D8', O(4, '@both', 0, ['4@positions']), 'ok') + t.tx(462, 476, '=', O(4, '@equal'), { a: 'middle', s: 'font-size:34px;font-weight:700;fill:#1F5F40' }) + t.cell(484, 443, 360, 42, 'copy A: 0/167430D8', O(4, '@both', 0, ['4@positions']), 'ok') + t.cell(864, 443, 336, 42, 'nothing is missing', O(4, '@nothing', 0, ['4@nothing']), 'ok');
    s += part('<path class="own" d="M400,566 H1160" stroke="#9AA7BF" stroke-width="2.400"/>' + [0, 2, 4, 6, 8, 10, 12].map(function (v) { return '<path class="own" d="M' + (400 + v * 60) + ',561 v10" stroke="#9AA7BF" stroke-width="2"/>' + text(400 + v * 60, 594, '' + v, { a: 'middle', s: 'font-size:20px;fill:#4A5670' }); }).join('') + text(80, 594, 'seconds after the payment', { s: 'font-size:20.5px;fill:#4A5670' }) + '<circle class="own" cx="400" cy="566" r="11" fill="#4F7FCB" stroke="#fff" stroke-width="2"/>' + text(392, 544, 'a payment', { a: 'end', s: 'font-size:22px;font-weight:650' }), KP(O(2, '@second', 5))) + [[1.1, 2, '@one#2'], [11.2, 3, '@again']].map(function (q) { return part('<path class="own" d="M' + (400 + q[0] * 60) + ',524 v42" stroke="#2C4273" stroke-width="3.400"/>' + text(400 + q[0] * 60 + (q[0] < 2 ? -8 : 8), 517, 'she asks', { a: q[0] < 2 ? 'start' : 'end', s: 'font-size:22px;font-weight:650' }), KP(O(q[1], q[2], 5))); }).join('') + t.cell(476, 526, 586, 32, 'nobody pays', O(3, '@nobody', 5, ['3@nobody']), 'q', t.S22('q'));
    // better: a row with the time
    s += t.cell(80, y, 240, 50, 'a small program', O(5, '@small', 0, ['5@program']), 'blue') + right(326, 434, y + 32, O(5, '@writes')) + t.tx(380, y + 16, 'each 1 s', O(5, '@each'), { a: 'middle', s: 'font-size:20.5px;font-weight:650' }) + t.cell(440, y, 310, 50, 'main: a row with the time', O(5, '@writes', 0, ['5@time']), 'blue', t.S22('blue')) + right(756, 884, y + 32, O(6, '@copy')) + t.tx(820, y + 16, 'the log', O(6, '@log'), { a: 'middle', s: 'font-size:20.5px;font-weight:650' }) + t.cell(890, y, 310, 50, 'copy A: the same row', O(6, '@copy', 0, ['6@copy']), 'blue', t.S22('blue'));
    F.add(6, L(6, '@log', 100), t.qd('blue'), 'M760,' + (y + 32) + ' H880', 600);
    s += t.cell(80, 594, 360, 48, 'its age on copy A: 1.0 s', O(7, '@age', 0, ['7@age']), 'ok') + t.cell(460, 594, 380, 48, 'with the 3 seconds: 4.0 s', O(7, '@far', 0, ['7@far']), 'ok') + t.cell(860, 594, 340, 48, 'at most 1 s too high', O(7, '@high', 0, ['7@high']), '');
    return F.out({ s: s, dy: 0 }, 7);
  };

  // step 12: 2,036 ms = 700 points. The log: the newest entry at the right end, and copy A works from the left
  S[12] = function () {
    var s = '', go = {}, j, i, y = 176, e = '', q = '', z = .344, D = [14, 27, 40, 53], x = 92, pays = [];
    for (i = 0; i < 9; i++) q += '<g transform="translate(' + (150 + i * 122) + ' ' + (y + 32) + ')">' + t.entG(66, 'pay', 'blue') + '</g>';
    for (i = 0; i < 60; i++) { if (D.indexOf(i) >= 0) { e += '<g transform="translate(' + (x + 29) + ' ' + (y + 32) + ')">' + t.entG(56, 'pay', 'blue') + '</g>'; pays.push(x + 29); x += 62; } else { e += '<rect class="own" x="' + x + '" y="' + (y + 14) + '" width="11.500" height="36" rx="2.500" fill="#E6EAF1" stroke="#A3AEC2" stroke-width="1.300"/>'; x += 15.2; } }
    s += part('<rect class="hl" x="74" y="' + (y - 6) + '" width="1132" height="76" rx="14"/><rect class="own" x="80" y="' + y + '" width="1120" height="64" rx="10" fill="#F6F8FC" stroke="#C3CEE0" stroke-width="1.600"/>', KP(O(0, 0, 0, ['3@log'])));
    s += t.tx(80, 150, 'The log: old entries here', O(0, 0), B) + t.tx(1200, 150, 'the newest at this end', O(0, 0), { a: 'end', s: 'font-weight:650' });
    s += part(q, KP(O(1, 0, '3@now'))) + part(e, KP(O(3, '@now', 0, ['3@between'])));
    s += part('<g id="wk12"><path class="own" d="M0,' + (y - 6) + ' V' + (y + 66) + ' l-9,14 h18 l-9,-14" fill="#2C4273" stroke="#2C4273" stroke-width="3.400" stroke-linejoin="round"/>' + text(14, y + 88, 'copy A works here', { s: 'font-size:22px;font-weight:650' }) + '</g>', { on: 1, cls: 'keep', wait: 0 });
    for (j = 0; j <= 5; j++) (function (j) { go[j] = function (mv) { var q = { 1: [[0, 92, L(1, '@real', -200)], 942, 2000], 4: [[0, 86, L(4, '@one')], pays[0] - 34, 2600] }[j], end = j < 3 ? 942 : j === 3 ? 86 : pays[0] - 34; if (!q || !mv) { k.fly('wk12', false, [[0, [end, 0], 1]]); return; } var at = Math.max(60, q[0][2]); k.fly('wk12', mv, [[0, [q[0][1], 0], 1], [at, [q[0][1], 0], 1], [at + q[2], [q[1], 0], 1]]); }; })(j);
    s += t.ter(80, 300, 690, 1, 'Rosa’s SQL console: main database, a test', [[t.sql('UPDATE cards SET balance = balance;'), O(2, '@changes', 0, ['2@changes'])]], O(2, 0)) + t.cell(790, 314, 410, 62, '2,000,000 cards, one command', O(2, '@two', 4, ['2@two']), 'blue') + t.cell(790, 314, 410, 62, 'a payment waits for all before it', O(4, '@waits', 0, ['4@waits']), 'bad');
    s += [1, 2, 3].map(function (i) { return t.tx(80, 472.4 + i * 50, 'test ' + i + ': the longest', O(2, '@changes', i < 3 ? '5@tests+' + (i - 1) * 300 : '5@one'), { s: 'font-weight:650;fill:#7C89A3' }) + t.cell(340, 444 + i * 50, 700, 40, '', O(2, '@changes', i < 3 ? '5@tests+' + (i - 1) * 300 : '5@one'), 'off'); }).join('');
    s += t.tx(80, 426, 'How long until copy A shows a payment', O(1, '@half'), B) + [['quiet: the middle one', 6, '6 ms', 'ok', 1, '@six', '@six'], ['test 1: the longest', 291, '291 ms', 'bad', 5, '@tests', ''], ['test 2: the longest', 1652, '1,652 ms', 'bad', 5, '@tests+300', ''], ['test 3: the longest', 2036, '2,036 ms', 'bad', 5, '@one', '@two']].map(function (q, i) { return bar(444 + i * 50, 40, 340, q[1] * z, q[0], q[2], O(q[4], q[5]), {}, q[3], q[6] ? [q[4] + q[6]] : []); }).join('');
    return { s: s, dy: 0, go: go };
  };

  // step 13: 1 second = 24 points
  S[13] = function () {
    var s = '', y = 284, u = 24, en = function (cx, w, q, o, kind) { return part('<g transform="translate(' + cx + ' ' + (y + 30) + ')">' + t.entG(w, q, kind) + '</g>', KP(o)); };
    s += part(t.hl(470, 104, 730, 150) + '<rect class="sheet" x="470" y="104" width="730" height="150" rx="14"/>' + k.known('postgres', 504, 142, 44), KP(O(1, '@copy', 0, ['1@copy']))) + t.tx(536, 150, 'copy A, at 17:05', O(1, '@copy', '7@longer'), B) + t.tx(536, 150, 'copy A, in the test: a longer report', O(7, '@longer'), B) + t.cell(490, 180, 690, 56, 'a long report', O(1, '@report', '2@see', ['1@report', '2@reads']), 'blue') + t.cell(490, 180, 690, 56, 'the report sees all rows as they were at its start', O(2, '@see', '7@stops', ['2@start', '4@report']), 'blue') + t.cell(490, 180, 690, 56, 'the report is stopped, with an error', O(7, '@stops', 0, ['7@stops']), 'bad');
    s += t.sheet(80, 104, 370, 150, O(2, '@rows', 0, ['3@row'])) + t.tx(100, 138, 'one row on main', O(2, '@rows'), B) + t.cell(100, 154, 160, 40, 'balance 0', O(2, '@rows', '3@changes'), '', t.S21()) + t.cell(100, 154, 160, 40, 'balance 0', O(3, '@changes', '3@cleans'), 'q', t.S21('q')) + t.tx(274, 182, 'old version', O(3, '@old', '3@cleans', ['3@old']), { s: 'font-size:21px;fill:#4A5670' }) + t.cell(100, 202, 160, 40, 'balance 50', O(3, '@changes'), 'ok', t.S21('ok')) + t.tx(274, 230, 'new version', O(3, '@changes'), { s: 'font-size:21px;fill:#4A5670' }) + part(t.box(100, 154, 160, 40, 'off', 9) + text(274, 182, 'cleaned up', { s: 'font-size:21px;font-weight:650' }), KP(O(3, '@cleans', 0, ['3@cleans'])));
    // before the log comes: what Ivo did, and the rows that the report reads
    s += t.sheet(80, 290, 370, 330, O(1, 0, 4, ['1@ivo'])) + t.tx(104, 330, 'Ivo, at 17:05', O(1, 0, 4), B) + t.cell(104, 354, 322, 68, 'paid: 50', O(1, 0, 4), 'ok') + t.cell(104, 440, 322, 68, 'his page: 0', O(1, 0, 4), 'bad') + t.tx(104, 556, 'his page reads', O(1, '@minute', 4), { s: 'font-size:23px' }) + t.tx(104, 588, 'from copy A', O(1, '@minute', 4), { s: 'font-size:23px' });
    s += t.sheet(470, 290, 730, 330, O(1, '@report', 4)) + t.tx(494, 330, 'The rows that the report reads on copy A', O(1, '@report', 4), B) + [5, 6, 7, 8, 9].map(function (n, i) { var yy = 350 + i * 50, v = n === 7; return part(t.hl(494, yy, 540, 42) + t.box(494, yy, 540, 42, v ? 'blue' : '', 7) + text(510, yy + 29, 'card ' + n, { s: 'font-size:22px;font-weight:650' }) + (v ? text(1018, yy + 29, 'balance 0', { a: 'end', s: 'font-size:22px;font-weight:650' }) : '<path class="own" d="M900,' + (yy + 21) + ' h116" stroke="#B9C6DC" stroke-width="6" stroke-linecap="round"/>'), KP(O(1, '@report', 4, v ? ['2@start'] : []))) + part(i < 2 ? '<path class="own" d="M1054,' + (yy + 21) + ' l8,9 l17,-20" fill="none" stroke="#3F6CB8" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>' + text(1092, yy + 29, 'read', { s: 'font-size:22px' }) : text(1050, yy + 29, 'not read yet', { s: 'font-size:22px;fill:#4A5670' }), KP(O(2, L(2, '@reads', i < 2 ? i * 500 : 200), 4))); }).join('');
    // the log of copy A: it works from the left
    s += part('<rect class="hl" x="74" y="' + (y - 6) + '" width="1132" height="72" rx="14"/><rect class="own" x="80" y="' + y + '" width="1120" height="60" rx="10" fill="#F6F8FC" stroke="#C3CEE0" stroke-width="1.600"/>', KP(O(4, 0, 0, ['4@log']))) + t.tx(100, y + 38, 'the log', O(4, 0), B);
    s += en(300, 190, 'clean up', O(4, '@clean', '5@waits', ['4@clean']), 'blue') + en(300, 190, 'clean up: waits', O(5, '@waits', '7@stops', ['5@waits']), 'bad') + en(300, 190, 'clean up', O(7, '@stops'), 'q');
    s += [0, 1, 2, 3].map(function (i) { return en(510 + i * 180, 160, i ? 'payment' : 'Ivo: + 50', O(5, L(5, '@payments', i * 160), i ? '7@stops+300' : '7@longer', i ? [] : ['5@payments']), 'bad') + (i ? '' : en(510, 160, 'payment', O(7, '@longer', '7@stops+300'), 'bad')) + en(510 + i * 180, 160, 'payment', O(7, '@stops+300'), 'ok'); }).join('') + t.arrow('M300,' + (y - 6) + ' C300,266 430,268 560,268 C590,268 600,262 600,244', 600, 240, 'u', O(4, '@needs', '5@payments'), '#B4553F') + t.tx(430, y + 38, 'it takes away rows that the report still needs', O(4, '@needs', '5@waits'), R);
    s += t.sheet(80, 372, 1120, 248, O(4, '@report', 6)) + part(k.known('postgres', 120, 414, 44) + text(154, 422, 'copy A now', B), KP(O(4, '@report', 6))) + t.cell(104, 450, 520, 64, 'card 7, the old version: balance 0', O(4, '@old', 6, ['4@old']), 'blue') + t.tx(648, 490, 'the report still needs it', O(4, '@old', 6), { s: 'font-size:23px;font-weight:650' }) + t.cell(104, 532, 520, 64, 'card 7, the new version: balance 50', O(5, '@payments', 6), 'off', { s: 'font-weight:650;fill:#4A5670' }) + t.tx(648, 572, 'waits behind the clean-up, so the page of Ivo says 0', O(5, '@payments', 6, ['5@after']), { s: 'font-size:22px;font-weight:650;fill:#8E4636' });
    s += t.cell(80, 470, 1120, 64, 'Ivo: paid 50, his page says 0, for some seconds', O(6, '@ivo', 7, ['6@ivo']), 'bad');
    s += t.tx(80, 384, 'The longest wait of one payment', O(6, '@payment'), B) + bar(398, 36, 340, 3.566 * u, 'a report of 6 seconds', '3.6 s', O(6, '@report'), { wait: '@three' }, 'bad', ['6@three']) + bar(442, 36, 340, 30.197 * u, 'a longer report', '30.2 s', O(7, '@longer'), { wait: '@thirty' }, 'bad', ['7@thirty']) + bar(486, 36, 340, 2, 'copy B, no report', '0.01 s', O(7, '@longer'), { wait: '@thirty' }, 'ok');
    s += t.ter(80, 538, 760, 1, 'Rosa’s SQL console: copy A, the report', [[t.red('ERROR:  canceling statement due to conflict with recovery'), O(7, '@stops', 0, ['7@error'])]], O(7, '@stops'), 30);
    s += [['some milliseconds', '@some'], ['half a minute', '@half'], ['or more', '@more']].map(function (q, i) { return t.cell(860, 536 + i * 37, 340, 33, q[0], O(8, q[1], 0, ['8' + q[1]]), i ? 'bad' : '', t.S21(i ? 'bad' : '')); }).join('');
    return { s: s, dy: 0 };
  };

  // the map with the logs: main up to 41, copy A and copy B up to a and b
  var map = function (a, b, o) { return t.rows(o) + [0, 1, 2].map(function (r) { var e = [41, a, b][r]; return t.logs(r, o) + t.ents(r, 36, e, o) + (r && e < 41 ? t.ents(r, e + 1, 41, o, 'arr') : ''); }).join(''); };
  t.map = map;
  // the same map with a payment that comes: at the start, main ends at 40. m = [sentence, word] when main has 41, b = when copy B has made it
  t.map2 = function (m, b) { var s = t.rows(Z); [0, 1, 2].forEach(function (r) { s += t.logs(r, Z); }); return s + t.ents(0, 36, 40, Z) + t.ents(1, 36, 38, Z) + t.ents(1, 39, 40, Z, 'arr') + t.ents(2, 36, 40, Z) + t.ent(0, 41, 'blue', O(m[0], m[1], 0, [m[0] + '@' + m[2]])) + t.ent(1, 41, 'arrb', O(b[0], b[1])) + t.ent(2, 41, 'blue', O(b[0], b[1])); };

  S[14] = function () {
    var F = t.flights('s14'), s = '', i, P = ['my card', 'my trips', 'my tickets'];
    s += map(38, 38, Z) + t.ph(Z) + t.prg(Z) + t.lb(Z) + '';
    s += t.ways(['ph', 'main'], O(1, '@reads'), 'ok'); t.trip(F, 1, L(1, '@reads'), t.qd('blue'), ['ph', 'main'], 300); var a2 = t.at(2, t.trip(F, 2, 0, t.qd('ok'), ['niam', 'hp'], 200), '@right');
    s += t.bal(0, '50', O(1, '@main', 0, ['1@main']), 'ok') + t.phs('My card', '...', { on: 0, off: t.offAt(2, a2, '@right'), now: [] }, '') + t.phs('Balance', '50', O(2, a2, 0, ['2@right']), 'ok', 34);
    s += t.tx(80, 478, 'payments in one second, in the test', O(2, '@test'), B) + bar(492, 36, 400, 4659 * .135, 'main alone', '4,659', O(2, '@test'), {}, 'ok') + bar(536, 36, 400, 462 * .135, 'main with many readers', '462', O(2, '@many'), { wait: '@fewer' }, 'bad', ['2@fewer']);
    s += P.map(function (q, i) { return t.cell(80 + i * 190, 588, 176, 50, q, O(3, L(3, i ? '@each' : '@one', i * 260), 0, i ? ['3@each'] : ['3@one']), i ? '' : 'ok'); }).join('') + right(652, 752, 613, O(4, 0), '#B4553F') + t.cell(760, 588, 440, 50, 'all of them ask main', O(4, '@all', 0, ['4@all']), 'bad');
    for (i = 0; i < 3; i++) { F.add(4, L(4, '@all', i * 260), t.qd('bad'), t.W.ph, 200); F.add(4, L(4, '@all', i * 260 + 260), t.qd('bad'), t.W.main, 260); }
    s += [1, 2].map(function (r) { return t.cell(M.bx, M.y[r] + 12, M.bbw, 76, 'no work', O(4, '@nothing', 0, ['4@nothing']), 'off', t.S22('off')); }).join('');
    return F.out({ s: s, dy: 0 }, 4);
  };

  // step 15: 1 second = 9 points, second 0 = the payment
  S[15] = function () {
    var s = '', X = function (v) { return 260 + v * 9; }, h = 44, y = [108, 162, 216], lab = function (i, q, o) { return t.tx(80, y[i] + 31, q, o, B); }, ax = '';
    [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100].forEach(function (v) { ax += '<path class="own" d="M' + X(v) + ',274 v10" stroke="#9AA7BF" stroke-width="2"/>' + text(X(v), 306, '' + v, { a: 'middle', s: 'font-size:20px;fill:#4A5670' }); });
    s += lab(0, 'the page asks', O(0, 0)) + part('<path class="own" d="M' + X(0) + ',279 H' + X(103) + '" stroke="#9AA7BF" stroke-width="2"/>' + ax + text(80, 306, 'seconds after', { s: 'font-size:20px;fill:#4A5670' }) + text(80, 330, 'the payment', { s: 'font-size:20px;fill:#4A5670' }), KP(O(0, 0)));
    s += t.cell(X(0), y[0], 540, h, 'main, for one minute', O(1, '@one', 0, ['1@one']), 'blue') + t.cell(X(60), y[0], 43 * 9, h, 'a copy again', O(1, '@then', 0, ['1@copy']), '');
    s += t.cell(80, 364, 550, 46, 'why one minute? somebody guessed it', O(2, '@guessed', 0, ['2@guessed']), 'q') + t.cell(650, 364, 550, 46, 'a clock does not know where the copy is', O(2, '@clock', 0, ['2@know']), 'bad');
    s += t.cell(80, 422, 1120, 44, 'the limit of 30 seconds: off, so the long reports come to an end', O(3, '@off', 0, ['3@off']), '');
    s += t.cell(X(0), y[1] + 10, 540, 66, 'the clock: 60 seconds', O(1, '@minute', 4), '') + part(t.stcG(306, y[1] + 43, 25, 12, 0, ''), KP(O(1, '@minute', 4)));
    s += t.sheet(80, 490, 1120, 126, O(2, '@clock', 4)) + part(t.stcG(160, 553, 46, 12, 0, ''), KP(O(2, '@clock', 4))) + t.tx(230, 562, 'one minute is over', O(2, '@clock', 4), B) + part(k.known('postgres', 620, 553, 58) + text(662, 562, 'copy A', B), KP(O(2, '@know', 4))) + t.cell(800, 526, 370, 54, 'is the payment there?', O(2, '@where', 4), 'q');
    s += lab(1, 'copy A', O(4, '@starts')) + t.cell(X(0), y[1], 720, h, 'a report of 80 seconds', O(4, '@report', 0, ['4@report']), 'q') + lab(2, 'its balance', O(5, 0)) + t.cell(X(0), y[2], 720, h, '0', O(5, 0, 0, ['5@zero']), 'bad') + t.cell(X(80), y[2], 23 * 9, h, '50', O(5, '@still'), 'ok');
    s += part('<path class="own" d="M' + X(61) + ',154 V279" stroke="#B4553F" stroke-width="3.400"/><circle class="own" cx="' + X(61) + '" cy="279" r="8" fill="#B4553F"/>', KP(O(5, '@sixty'))) + t.cell(X(61) - 100, 318, 200, 34, '61: the page asks', O(5, '@asks', 0, ['5@asks']), '', t.S21());
    s += t.ter(80, 482, 1120, 3, 'Rosa’s computer: a payment, and a report of 80 seconds on copy A', [['second 1: main 50, copy A 0', O(4, '@report')], ['second 61: main 50, copy A ' + t.red('0'), O(5, '@still', 0, ['5@zero'])], ['second 90: main 50, copy A 50', O(5, L(5, '@zero', 500))]], O(4, 0), 27);
    return { s: s, dy: 0 };
  };

  S[16] = function () {
    var s = '', y = [104, 170, 236], h = 44, D = [['the app', 'phone'], ['main database', 'postgres'], ['copy A', 'postgres']];
    s += D.map(function (q, i) { return part(k.known(q[1], 102, y[i] + 22, 40) + text(134, y[i] + 30.4, q[0], B), KP(O(0, 0))) + t.line('M316,' + (y[i] + 22) + ' H1196', O(0, 0), '#D5DDEA', 2.4); }).join('');
    s += t.cell(316, y[0], 90, h, 'pay', O(1, 0), 'blue') + t.arrow('M361,150 V164', 361, 166, 'd', O(1, '@idea')) + t.cell(330, y[1], 200, h, '41 into its log', O(1, '@idea'), 'blue', t.S22('blue')) + t.arrow('M532,192 H556 C572,192 575,197 575,222', 575, 232, 'd', O(1, '@says')) + t.cell(545, y[2], 300, h, 'copy A shows the payment', O(1, '@shows', '4@report', ['1@shows']), 'blue', t.S22('blue')) + t.arrow('M832,234 V220', 832, 218, 'u', O(1, L(1, '@shows', 300), '4@report'), '#3F8F5F') + t.cell(810, y[1], 110, h, 'saved', O(1, L(1, '@shows', 400), '4@report'), 'ok') + t.arrow('M900,168 V154', 900, 152, 'u', O(1, L(1, '@shows', 600), '4@report'), '#3F8F5F') + t.cell(880, y[0], 130, h, 'Paid', O(1, L(1, '@shows', 700), '4@report', ['1@payment']), 'ok') + t.cell(545, y[2], 300, h, 'copy A shows the payment', O(4, '@report'), 'off', t.S22('off')) + t.cell(810, y[1], 110, h, 'saved', O(4, '@report'), 'off') + t.cell(880, y[0], 130, h, 'Paid', O(4, '@report'), 'off');
    s += W.ide(80, 298, 590, 140, 'two settings of the main database', O(2, 0, 0, ['2@settings'])) + [['synchronous_standby_names = ' + c.s("'copy_a'"), 0], ['synchronous_commit = ' + c.k('remote_apply'), '@two']].map(function (q, i) { return W.src(92, 372 + i * 34, 566, i + 1, q[0], O(2, q[1])); }).join('');
    s += t.tx(700, 322, 'one payment, in a quiet time', O(3, '@quiet'), B) + t.tx(700, 418, 'before', O(3, '@two'), { s: 'font-size:22px' }) + t.cell(790, 392, 200, 38, '2 ms', O(3, '@two', 0, ['3@two']), 'ok') + t.tx(700, 368, 'now', O(3, '@three'), { s: 'font-size:22px' }) + t.cell(790, 342, 300, 38, '3 ms', O(3, '@three', 0, ['3@three']), 'ok');
    [['before', '@idea', ['main has it', 'Paid', 'copy A has it']], ['now', '@only', ['main has it', 'copy A shows it', 'Paid']]].forEach(function (q, i) { var yy = 462 + i * 92; s += t.tx(80, yy + 44, q[0], O(1, q[1], 4), { s: 'font-size:28px;font-weight:650' }) + q[2].map(function (v, j) { return t.cell(230 + j * 340, yy, 290, 70, v, O(1, L(1, q[1], j * 220), 4, i && j === 1 ? ['1@shows'] : []), v === 'Paid' ? 'ok' : 'blue') + (j ? right(230 + j * 340 - 46, 230 + j * 340 - 5, yy + 35, O(1, L(1, q[1], j * 220), 4)) : ''); }).join(''); });
    s += t.tx(80, 490, 'a report on copy A', O(4, '@report'), B) + t.cell(340, 462, 600, 42, '20 s', O(4, '@twenty', 0, ['4@report']), 'q') + t.tx(80, 540, 'one payment', O(4, '@payment'), B) + t.cell(340, 512, 592, 42, 'waits for 19.7 s', O(4, '@waited', 0, ['4@waited']), 'bad');
    s += t.tx(80, 606, 'copy A is off', O(5, '@off', 0, ['5@off']), B) + part(k.known('postgres', 290, 598, 42, { state: 'dead' }), KP(O(5, '@off'))) + t.cell(340, 576, 750, 46, 'no payment ends, until somebody helps', O(5, '@no', 0, ['5@no']), 'bad') + right(1098, 1196, 599, O(5, '@no'), '#B4553F');
    return { s: s, dy: 0 };
  };

  S[17] = function () {
    var F = t.flights('s17'), s = '', a;
    s += t.map2([2, L(2, '@payment'), 'saved'], [2, L(2, '@saved', 900)]) + t.logway(Z) + t.ph(Z) + t.prg({ on: 0, now: ['2@program'] }) + t.lb(Z) + t.phs('Load 50', '...', { on: 0, off: '4@paid', now: [] }, '');
    s += t.cell(80, 458, 550, 50, 'How many seconds is it behind?', O(1, '@how'), 'off', { s: 'font-weight:650;fill:#4A5670' }) + t.line('M140,483 H570', O(1, L(1, '@seconds', 200)), '#B4553F', 3) + t.cell(650, 458, 550, 50, 'Does this copy have the payment of Ivo?', O(1, '@does', 3, ['1@payment']), 'blue') + t.cell(650, 458, 550, 50, 'Does this copy have 41?', O(3, 0, 0, ['3@each']), 'blue');
    s += t.ways(['ph', 'main'], O(2, 0), 'blue'); t.trip(F, 2, 0, t.qd('blue'), ['ph', 'main'], 200); t.trip(F, 2, L(2, '@saved', 0), t.qd('ok'), ['niam'], 260); t.trip(F, 2, L(2, '@asks'), t.qd('blue'), ['main'], 340);
    s += t.ter(80, 524, 760, 1, 'the program asks the main database', [[t.sql('SELECT pg_current_wal_insert_lsn();'), O(2, '@asks', 0, ['2@asks'])]], O(2, '@program'), 27) + t.mark(0, 41, 'the end: 41', O(3, 0, 0, ['3@forty']), '');
    F.add(3, L(3, '@forty', 0), t.tkG('41', .9), t.W.niam, 520);
    s += t.cell(856, 524, 344, 50, 'the answer: 41', O(3, '@forty', 0, ['3@forty']), 'blue') + t.mark(2, 41, 'done up to 41', O(3, '@later'), 'ok') + t.mark(1, 38, 'done up to 38', O(3, L(3, '@later', 300)), 'bad') + t.bal(2, '50', O(3, '@payment'), 'ok') + t.bal(1, '0', O(3, L(3, '@payment', 200)), 'bad');
    t.trip(F, 4, L(4, '@paid', -460), t.tkG('41', .7), ['hp'], 320); s += t.phs('Paid', '50 dollars', O(4, '@paid', '5@opens', ['4@paid']), 'ok', 26) + t.tk(t.TK[0], t.TK[1], '41', O(4, '@forty', 0, ['4@forty', '5@forty', '6@token']), 'blue', 1.25);
    s += t.phs('My card', '...', O(5, '@opens'), '') + t.way('lb', O(5, '@sends'), 'blue'); a = F.add(5, L(5, '@sends'), t.tkG('41', .9), 'M' + t.TK[0] + ',' + (t.TK[1] - 30) + ' C' + t.TK[0] + ',330 230,154 290,154', 700); F.add(5, a + 60, t.tkG('41', .9), t.W.lb, 420);
    s += t.tx(t.TK[0], t.TK[1] - 36, 'token', O(6, '@token', 0, ['6@token']), { a: 'middle', s: 'font-size:23px;font-weight:700;fill:#1D3566' }) + t.cell(856, 590, 344, 50, '“I have seen episode 6”', O(7, '@seen', 0, ['7@episode']), 'ok');
    return F.out({ s: s, dy: 0 }, 7);
  };

  // step 18: the code at the left, main and copy A at the right (the map, 70 to the right); 1 ms = 3 points
  S[18] = function () {
    var F = t.flights('s18'), s = '', g = '', X = function (v) { return 572 + v * 3; }, src = [[c.k('while') + ' (!ready(token)) {', ['1@asks']], ['  ' + c.k('if') + ' (waited() &gt; ' + c.n('200') + ')', ['3@needs']], ['    ' + c.k('return') + ' balance(main, card);', ['4@reads']], ['  Thread.sleep(' + c.n('10') + ');', ['2@waits']], ['}', []], [c.k('return') + ' balance(copy, card);', ['2@reads']]];
    s += W.ide(80, 104, 440, 262, 'the program of the page, in Java', O(0, 0)) + src.map(function (l, i) { return W.src(92, 180 + i * 31, 416, i + 1, l[0], { on: 0, now: l[1] }); }).join('');
    [0, 1].forEach(function (r) { g += t.row(r, O(0, 0, 0, r ? ['1@copy'] : ['4@main'])) + t.logs(r, Z); }); g += t.ents(0, 36, 41, Z) + t.ents(1, 36, 38, Z) + t.bal(0, '50', O(4, '@right', 0, ['4@right']), 'ok');
    g += t.ents(1, 39, 41, { on: 0, off: '2@yes', now: [] }, 'arr') + t.mark(1, 38, 'done up to 38', O(1, '@forty', '2@yes'), 'bad') + t.ents(1, 39, 41, O(2, '@yes', '2@no')) + t.mark(1, 41, 'done up to 41', O(2, '@yes', '2@no'), 'ok') + t.bal(1, '50', O(2, '@balance', '2@no'), 'ok') + t.ents(1, 39, 41, O(2, '@no'), 'arr') + t.mark(1, 38, 'done up to 38', O(2, '@no'), 'bad');
    s += '<g transform="translate(109.55 3.640) scale(.965)">' + g.replace(/font-size:20px/g, 'font-size:21px').replace(/font-size:20.5px/g, 'font-size:21.3px') + '</g>';
    // the wait: 0 to 200 ms
    s += part('<path class="own" d="M' + X(0) + ',420 H' + X(208) + '" stroke="#9AA7BF" stroke-width="2"/>' + [0, 50, 100, 150, 200].map(function (v) { return '<path class="own" d="M' + X(v) + ',415 v10" stroke="#9AA7BF" stroke-width="2"/>' + text(X(v), 446, v + (v ? '' : ' ms'), { a: 'middle', s: 'font-size:20px;fill:#4A5670' }); }).join(''), KP(O(2, '@no'))) + t.tx(540, 356, 'the program waits for copy A', O(2, '@no'), { s: 'font-size:22px;font-weight:650' });
    s += [0, 1, 2].map(function (i) { return t.cell(X(i * 10), 374, 28, 36, '', O(2, L(2, i ? '@again' : '@ten', i * 260), '3@half'), 'blue'); }).join('') + t.tx(X(33), 400, '10 ms, and ask again', O(2, '@ten', '3@half', ['2@ten']), { s: 'font-size:21px;font-weight:650' }) + t.cell(X(0), 374, 600, 36, '', O(3, '@half'), 'blue') + t.tx(X(150), 400, 'the end', O(3, '@end'), { a: 'middle', s: 'font-size:21px;font-weight:650' }) + part('<path class="own" d="M' + X(200) + ',366 V424" stroke="#1D3566" stroke-width="5" stroke-linecap="round"/>', KP(O(3, '@two'))) + t.tx(X(200), 356, '200 ms', O(3, '@two', 0, ['3@two', '5@two']), { a: 'end', s: 'font-size:23px;font-weight:700' });
    s += part('<path class="own" d="M' + X(6) + ',374 V410" stroke="#2F7D55" stroke-width="4"/>' + text(X(10), 400, 'normal: ready after 6 ms', { s: 'font-size:21px;font-weight:650;fill:#1F5F40' }), KP(O(5, '@normal', '6@three', ['5@sooner']))) + part(t.glass(1106, 276, 1.1) + text(1128, 285, '3 s', { s: 'font-size:26px;font-weight:700' }), KP(O(6, '@three', 0, ['6@three'])));
    F.add(4, L(4, '@reads'), t.qd('ok'), 'M526,236 C546,236 530,152 552,152', 460); s += t.arrow('M526,236 C548,236 528,152 550,152', 556, 152, 'r', O(4, '@reads', 5), '#3F8F5F');
    // what the program does, in words, until the result comes
    var q5 = function (x, yy, w, v, b, wd, now, kind) { return t.cell(x, yy, w, 52, v, O(b, wd, 6, [b + now]), kind); };
    s += q5(80, 462, 1120, 'copy A: are you at 41 or later?', 1, '@asks', '@forty', 'blue') + q5(80, 526, 550, 'yes: read the balance there', 2, '@yes', '@reads', 'ok') + q5(650, 526, 550, 'no: wait 10 ms, and ask again', 2, '@no', '@waits', '') + q5(80, 590, 550, 'after 200 ms: read from main', 4, '@after', '@main', 'ok') + q5(650, 590, 550, 'for a person, this wait is short', 5, '@person', '@short', '');
    // the result
    s += t.ter(80, 453, 1120, 3, 'Rosa’s computer: the result of the program', [['3 s behind: 1000 payments. No token: ' + t.red('1000 old balances.'), O(6, '@one', 0, ['6@thousand', '7@no'])], ['  With the token: ' + t.green('0 old balances') + ',', O(7, '@none', 0, ['7@none'])], ['  1000 times from main, ...', O(7, '@main')]], O(6, 0), 31);
    s += t.tx(80, 636, 'PostgreSQL 19, from its documentation:', O(8, '@since', 0, ['8@nineteen']), B) + W.chip(560, 628, 640, t.sql("WAIT FOR LSN '...' WITH (TIMEOUT '200ms', NO_THROW);"), O(8, '@command', 0, ['8@command']));
    return F.out({ s: s, dy: 0 }, 8);
  };

  // who sees the card: the wife of Ivo
  t.wife = function (x, y, z, o) { return W.who('cu3', x, y, z, o, { who: 'cu3' }, 'the wife of Ivo'); };
  S[19] = function () {
    var F = t.flights('s19'), s = '', m1, m2, m3, e1, e2, e3, look = function (b, at, w, back, kind, ms) { var m = t.trip(F, b, Math.max(0, at), t.qd('blue'), ['ph', 'lb', w], ms); return [m, t.trip(F, b, m + 40, t.qd(kind), [back, 'bl', 'hp'], ms)]; };
    // three looks. m = the question is at the copy, e = the answer is in the phone
    m1 = look(2, L(2, '@fifty', -1500), 'a', 'aR', 'ok', 150); m2 = look(3, 0, 'b', 'bR', 'bad', 130); m3 = look(3, Math.max(m2[1] + 200, L(3, '@fifty', -1100)), 'a', 'aR', 'ok', 90);
    e1 = t.at(2, m1[1], '@fifty'); e2 = t.at(3, m2[1], '@zero'); e3 = t.at(3, m3[1], '@fifty');
    s += t.rows(Z) + t.ph(Z) + t.prg(Z) + t.lb({ on: 0, now: ['4@balancer'] }) + t.ways(['ph', 'lb'], Z) + [0, 1, 2].map(function (r) { return t.rw(r, { on: 0, off: r ? '4@load' : 5, now: [] }); }).join('') + t.wife(180, 556, 1.1, O(1, 0, 0, ['1@person', '2@wife']));
    s += t.cell(300, 462, 560, 60, 'she changed nothing', O(1, '@changed', '2@card', ['1@changed']), '') + t.phs('My card', '...', { on: 0, off: t.offAt(2, e1, '@fifty'), now: [] }, '');
    s += t.way('a', O(2, '@opens'), 'ok') + t.bal(1, '50', O(2, m1[0]), 'ok') + t.phs('Balance', '50', O(2, e1, t.offAt(3, e2, '@zero'), ['2@fifty']), 'ok', 34);
    s += t.way('b', O(3, 0), 'bad') + t.bal(2, '0', O(3, m2[0]), 'bad') + t.phs('Balance', '0', O(3, e2, t.offAt(3, e3, '@fifty'), ['3@zero']), 'bad', 34) + t.phs('Balance', '50', O(3, e3, 0, ['3@fifty']), 'ok', 34);
    s += t.ter(300, 462, 560, 4, 'Rosa’s computer: four looks', [['copy_a: 50 at 0/167B1278', O(2, e1, 0, ['4@first'])], ['copy_b: ' + t.red('0') + ' at 0/167B1250', O(3, e2, 0, ['4@second'])], ['copy_a: 50 at 0/167B1278', O(3, e3)], [' ...', O(4, 0)]], O(2, '@opens'), 29);
    s += [[1, 1, '@copy'], [2, 2, '@second']].map(function (q) { return t.cell(M.lx, M.y[q[0]] + 28, 200, 44, 'look ' + q[1], O(4, q[2], 5, ['4' + q[2]]), q[1] === 1 ? 'ok' : 'bad'); }).join('');
    s += [0, 1, 2].map(function (r) { var e = r === 2 ? 38 : 41; return t.logs(r, O(5, 0)) + t.ents(r, 36, e, O(5, 0)) + (r === 2 ? t.ents(r, 39, 41, O(5, 0), 'arr') : ''); }).join('') + t.mark(1, 41, 'done up to 41', O(5, '@forty', 0, ['5@forty']), 'ok') + t.mark(2, 38, 'done up to 38', O(5, '@only', 0, ['5@thirty']), 'bad');
    s += t.cell(880, 462, 320, 52, 'for her, time went back', O(6, '@back', 0, ['6@back']), 'bad', t.S22('bad')) + t.cell(880, 526, 320, 52, 'two televisions: 6, then 5', O(7, '@televisions', 0, ['7@televisions']), 'q', t.S22('q')) + t.cell(880, 590, 320, 50, 'no token: she paid nothing', O(7, '@token', 0, ['7@token']), 'bad', t.S22('bad'));
    return F.out({ s: s, dy: 0 }, 7);
  };
})();
