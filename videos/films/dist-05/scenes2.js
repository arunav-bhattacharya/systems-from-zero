/* Steps 8 to 11: the meeting room (3D, one time), the door with a code, the mark in the lock, and the script. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C;
  var YOU = 'Nina', TEAM = ['Leo', 'Emma', 'Daniel'], ASK = 'asks again each second';
  var h = t.talk(400, 418, 1.5), IN = h.at(-64, 4), OUT = h.at(66, -62), DOOR = h.at(60, 2), T3 = [h.at(-66, 62), h.at(-50, 20), h.at(-64, -18)], FAR = h.at(74, 70), WP = h.at(-54, -90);
  var board = function (o) { return t.sheet(820, 372, 380, 200, o) + t.tx(840, 404, 'the board', o, { s: 'font-size:21px;font-weight:600;fill:#4A5670' }); };
  var clock = function (hh, m, s, o, now) { return t.clk(888, 178, 46, hh, m, Object.assign({}, o, { now: now || [] })) + t.tx(966, 192, s, o, { s: 'font-size:40px;font-weight:700' }); };
  var team = function (o, n) { return TEAM.map(function (w, i) { return h.fig(T3[i], { who: w, nr: i === 1 ? 3 : 1 }, Object.assign({}, o, { wait: typeof o.wait === 'string' ? L(o.on, o.wait, i * 180) : o.wait })); }).join(''); };

  S[8] = function () {
    var s = h.room(O(0, 0)), M = t.movers('a8');
    s += h.wall(t.drawn(1), O(1, '@you', '4@draws')) + h.wall(t.drawn(2), O(4, '@draws', '6@wipe')) + h.wall(t.drawn(2, 1) + t.spongeG(-42, 46, .62), O(6, '@wipe')) + h.wall('<rect class="own" x="-80" y="22" width="45" height="46" rx="3" fill="none" stroke="#B4553F" stroke-width="2.600"/>', O(7, '@destroy'));
    s += h.fig(IN, { who: YOU, nr: 1 }, O(1, '@you', '3@go')) + team(O(4, '@next')) + h.fig(WP, { who: YOU, nr: 4, flip: 1 }, O(6, '@wipe'));
    s += h.front('open', O(0, 0));
    s += h.fig(FAR, { who: YOU, nr: 2 }, O(3, '@go', '5@back')) + h.fig(DOOR, { who: YOU, nr: 1 }, O(5, '@back', '6@wipe'));
    s += h.tag(IN, 'you', O(1, '@you', '3@go')) + h.tag(FAR, 'you, on the phone', O(3, '@phone', '5@back')) + h.tag(DOOR, 'you', O(5, '@back', '6@wipe')) + h.tag(T3[0], 'the next team', O(4, '@team', 0));
    s += t.cell(WP[0] - 26, WP[1] + 12, 52, 30, 'you', O(6, '@wipe'), '', { nf: 1, s: 'font-size:21px;font-weight:650' });
    // the clock, the plate and the board, large
    s += t.sheet(820, 104, 380, 148, O(0, 0, 0, ['5@back'])) + clock(14, 0, '2:00', O(0, 0, '3@ten')) + clock(14, 50, '2:50', O(3, '@ten', 4)) + clock(15, 0, '3:00', O(4, 0, 5)) + clock(15, 10, '3:10', O(5, 0)) + t.tx(966, 230, 'a room for one hour', O(0, 0, 4), { s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    s += t.plate('2 to 3: you', 'the plate at the door', O(1, '@book', 4, ['1@book', '2@team'])) + t.plate('3 to 4: the next team', 'the plate at the door', O(4, 0, 0, ['4@next', '5@hour']));
    s += board(O(1, '@you', 0, ['4@board', '6@board'])) + p(t.planG(1, 850, 420, 320, 136), O(1, '@you', '4@draws')) + p(t.planG(2, 850, 420, 320, 136), O(4, '@draws', '6@wipe')) + p(t.planG(2, 850, 420, 320, 136, 1) + t.spongeG(966, 520, 1.3), O(6, '@wipe')) + p('<rect class="own" x="842" y="414" width="146" height="148" rx="10" fill="none" stroke="#B4553F" stroke-width="3.600"/>', O(7, '@destroy'));
    s += t.cell(820, 590, 380, 46, 'only one team', O(2, '@only', '2@after', ['2@team']), 'blue', t.S(23.5, 'blue')) + t.cell(820, 590, 380, 46, 'at 3, the room is free again', O(2, '@after', 4, ['2@free']), 'ok', t.S(23.5, 'ok'));
    s += t.cell(820, 590, 380, 46, 'nobody told you', O(5, '@nobody', '6@wipe', ['5@nobody']), 'bad', t.S(23.5, 'bad')) + t.cell(820, 590, 380, 46, 'the work of others: destroyed', O(7, '@destroy', 0, ['7@destroy']), 'bad', t.S(23.5, 'bad'));
    s += p('<g class="own"><rect x="' + (DOOR[0] + 48) + '" y="' + (DOOR[1] - 148) + '" width="176" height="44" rx="21" fill="#fff" stroke="#8FA9D6" stroke-width="1.800"/><circle cx="' + (DOOR[0] + 40) + '" cy="' + (DOOR[1] - 104) + '" r="5" fill="#fff" stroke="#8FA9D6" stroke-width="1.600"/></g>' + text(DOOR[0] + 136, DOOR[1] - 119, 'my room', { a: 'middle', s: 'font-size:23px;font-weight:650' }), O(6, 0, '6@wipe')) + t.cell(600, 590, 200, 46, 'honest', O(7, '@honest', 0, ['7@honest']), 'ok', t.S(23.5, 'ok'));
    return t.end(s, 7, [M.go]);
  };

  // the cards with a code
  var code = function (x, y, v, who, o, kind) { return p('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="182" height="66" rx="13"/><g class="own"><rect x="' + x + '" y="' + y + '" width="170" height="54" rx="9" fill="' + C[kind][0] + '" stroke="' + C[kind][1] + '" stroke-width="2"/></g>' + text(x + 16, y + 35, who, { s: 'font-size:21px;font-weight:600;fill:' + C[kind][2] }) + text(x + 154, y + 38, v, { a: 'end', s: 'font-size:31px;font-weight:700;fill:' + C[kind][2] }), o); };
  S[9] = function () {
    var s = h.room(O(0, 0, 0)), pv = function (v, o, c) { return t.tx(1115, 158, v, t.now0(o), { a: 'middle', s: 'font-size:34px;font-weight:700;fill:' + (c || '#22304F') }); };
    s += h.wall(t.drawn(1), O(0, 0, '2@types')) + h.wall(t.drawn(2), O(2, '@types+500')) + team(O(2, '@types'));
    s += h.front('shut', O(0, 0, '2@types'), 1) + h.front('open', O(2, '@types', 3), 1) + h.front('shut', O(3, 0), 1);
    [[15, 0, '3:00', O(2, 0, 3)], [15, 10, '3:10', O(3, 0, 0)]].forEach(function (q) { s += t.clk(718, 132, 30, q[0], q[1], q[3]) + t.tx(718, 192, q[2], q[3], { a: 'middle', s: 'font-size:25px;font-weight:700' }); });
    s += h.fig(FAR, { who: YOU, nr: 1 }, O(2, 0, '3@come')) + h.fig(DOOR, { who: YOU, nr: 1 }, O(3, '@come')) + h.tag(FAR, 'you', O(2, 0, '3@come')) + h.tag(DOOR, 'you', O(3, '@come')) + h.tag(T3[0], 'the next team', O(2, '@types'));
    // the box with digits, large
    s += p('<rect class="hl" x="1034" y="98" width="162" height="202" rx="20"/>' + t.padG(1040, 104, 1), O(1, '@door', 5, ['1@door', '3@door'])) + pv('–', O(1, '@door', '2@types'), '#7C89A3') + pv('34', O(2, '@types', '3@type')) + pv('33', O(3, '@type', 5), '#8E4636');
    s += code(820, 104, '33', 'you', O(2, '@thirty', 5, ['2@thirty', '3@code']), 's1') + code(820, 176, '34', 'next team', O(2, '@types', 5, ['2@types']), 's3') + t.cell(820, 104, 170, 54, 'a code', O(1, '@code', '2@thirty', ['1@code']), '', t.S(23)) + t.cell(820, 176, 170, 54, 'a higher one', O(1, '@higher', '2@types', ['1@higher']), '', t.S(22));
    s += t.cell(820, 312, 380, 52, 'the highest code: 34', O(2, '@remembers', 5, ['2@remembers', '4@compares']), 'blue', t.S(25, 'blue')) + t.cell(820, 382, 380, 52, '33 is too old: closed', O(3, '@old', 5, ['3@closed']), '', t.S(25)) + t.cell(820, 452, 380, 52, 'the plan is safe', O(3, '@stays', 5, ['3@stays']), 'ok', t.S(25, 'ok'));
    s += t.cell(820, 522, 380, 52, '33 < 34', O(4, '@compares', 5, ['4@compares']), 'blue', { nf: 1, s: 'font-size:29px;font-weight:700;fill:#1D3566' }) + t.cell(820, 590, 380, 46, 'it does not ask: honest?', O(4, '@ask', 5, ['4@honest']), '', t.S(23));
    // the two worlds
    [['your hour', 'the lock', '@hour'], ['the code', 'a number', '@code'], ['the door', 'the database', '@door']].forEach(function (q, i) { var y = 104 + i * 74, o = O(5, q[2], 0, ['5' + q[2]]); s += t.cell(820, y, 168, 58, q[0], o, '', t.S(23.5)) + t.tx(1010, y + 37, '=', O(5, q[2]), { a: 'middle', s: 'font-size:28px;font-weight:700' }) + t.cell(1032, y, 168, 58, q[1], o, 'blue', t.S(23.5, 'blue')); });
    s += t.sheet(820, 340, 380, 292, O(6, '@you', 0, ['6@you'])) + t.tx(844, 380, 'you see the closed door', O(6, '@you'), { s: 'font-size:23.5px;font-weight:650' }) + p('<path class="own" d="M844,402 H1176" stroke="#DCE4F0" stroke-width="1.800"/>' + t.pg(872, 444, 1.5, '') + text(908, 452, 'a program', { s: 'font-size:23.5px;font-weight:650' }), O(6, '@program', 0)) + t.cell(840, 482, 340, 54, 'the database answers: no', O(6, '@program', 0, []), '', t.S(23.5)) + t.cell(840, 556, 340, 58, 'it must look at the answer', O(6, '@look', 0, ['6@look']), 'blue', t.S(23.5, 'blue'));
    return t.end(s, 6, []);
  };

  S[10] = function () {
    var s = '', n = t.night('na10', [[0, 0, 0], [3, 0, 29, 900], [3, '@thirty', 30, 200], [3, '@writes', 30.5, 100], [4, 0, 39.5, 800], [4, '@forty', 40, 150]], 40), g = t.GY, M = t.movers('a10'); k.dir = '';
    s += t.sec(n, O(0, 0)) + t.redis(O(0, 0)) + t.dbase(O(0, 0)) + t.dbv(n, [[0, 40, 'November: not done'], [40, 1e9, 'November: done', 'ok']], O(0, 0));
    s += t.ents(n, [[0, 30, 1, 'one']], O(0, 0, '1@writes')) + t.ents(n, [[0, 30, 1, '6f1e'], [30.5, 60, 2, '9c22']], O(1, '@writes'), ['1@mark', '3@mark', '4@mark']);
    s += t.srvP(1, 'work', 'has the lock, at work', O(0, 0, 3)) + t.srvP(2, 'ask', ASK, O(0, 0, 3)) + t.srvP(3, 'ask', ASK, O(0, 0, 3)) + p(t.holdG(1, 'one'), O(0, 0, '1@writes')) + p(t.holdG(1, '6f1e'), O(1, '@writes', 3, []));
    s += t.srvs(n, { 1: [[0, 30, 'work', t.cust(0)], [30, 40, 'late', t.cust(0)], [40, 1e9, 'done', 'done']], 2: [[0, 30.5, 'ask', ASK], [30.5, 1e9, 'work', t.cust(30)]], 3: [[0, 1e9, 'ask', ASK]] }, O(3, 0), { 1: [[0, 30, '6f1e'], [30, 1e9, '6f1e', 1]], 2: [[30.5, 1e9, '9c22']] }, { 1: ['4@looks'], 2: ['3@writes'] });
    // why not the name
    s += t.sheet(80, 326, 1120, 156, O(1, '@each', 3, ['1@own'])) + t.tx(104, 366, 'each server: its own mark, a random text', O(1, '@own', 2), { s: 'font-size:24px;font-weight:650' }) + [['6f1e', 1], ['9c22', 2], ['3b58', 3]].map(function (q, i) { return t.cell(104 + i * 200, 394, 180, 60, q[0], O(1, L(1, '@random', i * 160), 2, i ? [] : ['1@text']), 's' + q[1], { nf: 1, s: 'font-size:28px;font-weight:700;fill:' + C['s' + q[1]][2] }); }).join('');
    var prg = function (x, a, o, kind) { return p(t.hl(x, 344, 340, 120) + t.box(x, 344, 340, 120, kind, 10) + t.pg(x + 34, 376, 1.5, kind) + text(x + 66, 384, a, { s: 'font-size:22.5px;font-weight:650' }), o); };
    s += prg(104, 'the old program', O(2, '@old', 3, ['2@old']), 'off') + prg(464, 'the new program', O(2, '@new#2', 3, ['2@new']), '') + t.cell(824, 344, 352, 54, 'the same computer', O(2, '@start', 3), '', t.S(23.5));
    s += t.cell(124, 406, 130, 44, 'one', O(2, '@old', 3), 's1', t.S(24, 's1')) + t.cell(484, 406, 130, 44, 'one', O(2, '@new#2', 3), 's1', t.S(24, 's1')) + t.cell(286, 406, 138, 44, '6f1e', O(2, '@beside', 3), 's1', t.S(24, 's1')) + t.cell(646, 406, 138, 44, 'b07d', O(2, '@new#2+250', 3), 's1', t.S(24, 's1')) + t.cell(824, 410, 352, 54, 'two marks: different', O(2, '@new#2+450', 3), 'ok', t.S(23.5, 'ok'));
    s += t.cell(80, 502, 1120, 50, 'the name “one” can mean two programs', O(2, '@run', 3, []), 'bad', t.S(24.5, 'bad'));
    s += t.line9(n, O(3, 0), { bars: [['lock', 0, 30, '1', '6f1e'], ['lock', 30, 60, '2', '9c22'], [1, 0, 30, '1', 'at work'], [1, 30, 40, 'late', 'no lock'], [2, 0, 30, 'wait', 'nil, nil, nil'], [2, 30, 70, '2', 'at work'], [3, 0, 90, 'wait', 'nil, nil, nil']] });
    s += t.sheet(80, 500, 760, 132, O(4, '@looks', 0, ['4@looks'])) + t.cell(104, 538, 150, 56, '6f1e', O(4, '@looks'), 's1', t.S(26, 's1')) + t.tx(276, 575, '=', O(4, '@looks'), { a: 'middle', s: 'font-size:30px;font-weight:700' }) + t.cell(298, 538, 150, 56, '9c22', O(4, '@looks'), 's2', t.S(26, 's2')) + t.tx(466, 575, '?', O(4, '@looks'), { s: 'font-size:30px;font-weight:700' }) + t.tx(510, 575, 'no: this is not its mark', O(4, '@not', 0, []), { s: 'font-size:24px;font-weight:650' }) + t.big(860, 500, 340, 132, 'it deletes nothing', O(4, '@deletes', 0, ['4@nothing']), 'ok', 27);
    return t.end(s, 4, [M.go, n.go]);
  };

  S[11] = function () {
    var s = '', n = t.night('na11', [[0, 0, 24], [2, 0, 29, 900], [2, '@thirty', 29.5, 100], [3, '@limit', 30, 100], [3, '@takes', 30.5, 100], [4, '@delete', 30.75, 0], [4, '@hits', 31, 60]], 31), m = t.night('nb11', [[0, 0, 40]], 40), g = t.GY, M = t.movers('a11'); k.dir = '';
    s += t.redis(O(0, 0, 0, ['5@redis'])) + t.dbase(O(0, 0)) + t.dbc('November: done', O(2, '@ends'), 'ok') + t.dbc('November: not done', O(0, 0, '2@ends')) + t.sec(n, O(0, 0, 5)) + t.ents(n, [[0, 30, 1, '6f1e'], [30.5, 31, 2, '9c22']], O(0, 0, 5), ['2@own', '3@lock', '4@wrong']);
    s += t.srvs(n, { 1: [[0, 29.5, 'work', 'at work'], [29.5, 30.75, 'done', 'done, looks at the lock'], [30.75, 1e9, 'done', 'done, deletes']], 2: [[0, 30.5, 'ask', ASK], [30.5, 31, 'work', 'has the lock'], [31, 1e9, 'late', 'its lock is gone']], 3: [[0, 1e9, 'ask', ASK]] }, O(0, 0, 5), { 1: [[0, 30, '6f1e'], [30, 1e9, '6f1e', 1]], 2: [[30.5, 31, '9c22'], [31, 1e9, '9c22', 1]] }, { 1: ['2@looks'], 2: ['3@takes'] });
    s += M.add(t.msgG('GET', 's1'), [[2, '@looks', 250, g], [2, '@looks+260', 420, g, 400], [2, '@own', 420, g, 1, 0]]) + M.add(t.msgG('6f1e', 'ok'), [[2, '@own', 410, g], [2, '@own+200', 260, g, 400], [3, 0, 260, g, 120, 0]]) + M.add(t.msgG('DEL lock:invoices', 's1'), [[3, '@moment', 250, g], [4, '@arrives', 480, g, 400], [4, '@hits', 480, g, 1, 0]]);
    // the two commands and the gap
    s += t.sheet(80, 326, 1120, 130, O(0, 0, 5, ['1@two'])) + t.big(110, 356, 300, 70, 'GET: look', O(1, '@look', 5, ['1@look', '2@looks']), 's1', 26) + t.big(870, 356, 300, 70, 'DEL: delete', O(1, '@delete', 5, ['1@delete', '4@delete']), 's1', 26);
    s += p('<path class="own" d="M420,391 H860" stroke="#8794AE" stroke-width="2.400" stroke-dasharray="8 7"/>', O(1, '@gap', 5)) + t.cell(570, 364, 140, 54, 'a gap', O(1, '@gap', '3@moment', ['1@gap']), 'off', t.S(25, 'q')) + t.cell(436, 364, 196, 54, 'the limit is over', O(3, '@limit', 5, ['3@limit']), '', t.S(22)) + t.cell(648, 364, 196, 54, '9c22 is set', O(3, '@takes', 5, ['3@takes']), 's2', t.S(22.5, 's2'));
    s += t.ter(80, 472, 620, 4, 'a test, server one', [['$ GET lock:invoices', O(2, '@looks')], ['"6f1e"', O(2, '@own', 0, ['2@own'])], ['$ DEL lock:invoices', O(4, '@delete')], ['(integer) 1', O(4, '@hits', 0, ['4@hits'])]], O(2, '@looks', 5), 27);
    s += t.big(720, 476, 480, 74, 'another test: the job ends at 30', O(2, '@another', 5, ['2@thirty']), '', 24) + t.big(720, 566, 480, 72, 'the lock of server two is gone', O(4, '@wrong', 5, ['4@wrong']), 'bad', 25);
    // the script
    s += t.srvP(1, '', '', O(5, 0, '5@script')) + t.srvP(1, 'done', 'sends the script', O(5, '@script', 0, ['6@my'])) + t.srvP(2, '', '', O(5, 0, '6@value')) + t.srvP(2, 'work', 'at work, customer 1,000', O(6, '@value', 0, ['7@two'])) + t.srvP(3, 'ask', ASK, O(5, 0)) + p(t.holdG(1, '6f1e', 1), O(5, 0, 0)) + p(t.holdG(2, '9c22'), O(6, '@value')) + t.nobody(O(5, 0, '6@value')) + t.ents(m, [[30, 60, 2, '9c22']], O(6, '@value'), ['6@value', '7@stays']) + t.sec(m, O(6, '@value'));
    var Q = ["if redis.call('GET', KEYS[1]) == ARGV[1] then", "  return redis.call('DEL', KEYS[1])", 'end', 'return 0'].map(t.lua);
    s += t.edl(80, 326, 740, 'a script in Redis', [[Q[0], O(5, '@script', 0, ['6@value', '6@mark'])], [Q[1], O(5, '@script', 0, ['6@delete'])], [Q[2], O(5, '@script')], [Q[3], O(5, '@script', 0, ['6@zero'])]], O(5, '@script'), 29);
    s += p('<path class="own" d="M838,388 h16 v112 h-16" fill="none" stroke="#3F7BD8" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>', O(5, '@one')) + t.cell(874, 402, 326, 76, 'one step, no gap', O(5, '@one', 0, ['5@step']), 'ok', t.S(25, 'ok'));
    s += t.ter(80, 524, 740, 1, 'a test: the script of server one, with 6f1e', [['(integer) 0', O(6, '@zero', 0, ['6@zero'])]], O(6, '@not'), 29) + t.cell(874, 326, 326, 56, '9c22 = 6f1e? no', O(6, '@not', 0, ['6@not']), '', t.S(24)) + t.cell(874, 496, 326, 52, 'the lock stays', O(7, '@stays', 0, ['7@stays']), 'ok', t.S(24.5, 'ok')) + t.cell(874, 566, 326, 56, 'still open: two at work', O(7, '@still', 0, ['7@still']), 'bad', t.S(23.5, 'bad'));
    return t.end(s, 7, [M.go, n.go, m.go]);
  };
})();
