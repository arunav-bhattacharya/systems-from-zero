/* Steps 2 to 7: the two logs, the three timers, the lock, the limit, the real night on the line of time, and the lock of somebody else. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C;
  var LOG = function (x) { return x; };

  S[2] = function () {
    var s = '', i; k.dir = '';
    s += W.who('Tom', 126, 184, .9, O(0, 0, 0, ['1@tom']), {}, 0) + t.tx(126, 212, 'Tom', O(0, 0), { a: 'middle', s: 'font-size:22px;font-weight:650' }) + t.two(216, 104, 300, 82, 'Fernpay', 'an app to pay with the phone', O(1, '@fernpay', 0, ['1@fernpay']), 'blue', [26, 20.5]);
    s += p([0, 1, 2, 3, 4, 5].map(function (i) { return '<g class="own"><rect x="' + (552 + i * 34) + '" y="112" width="23" height="40" rx="5" fill="#33405E"/><rect x="' + (555 + i * 34) + '" y="117" width="17" height="28" rx="2" fill="#DCE7FA"/></g>'; }).join('') + text(552, 181, 'many people', { s: 'font-size:20.5px;font-weight:600;fill:#4A5670' }), O(1, '@many', 0, ['1@people']));
    [1, 2, 3].forEach(function (i) { var X = L(1, '@three', i * 160 - 160); s += t.srvP(i, '', 'a computer', O(1, X, i === 1 ? '4@needs' : i === 2 ? '5@begins' : 0, ['1@three'])); });
    s += t.srvP(1, 'work', 'the job: 40 seconds', O(4, '@needs', 0, ['4@forty'])) + t.srvP(2, 'work', 'the job: 40 seconds', O(5, '@begins', 0, ['5@begins']));
    // the job and its clock
    s += t.sheet(790, 98, 410, 94, O(2, '@two', 0, ['2@job'])) + t.clk(840, 145, 34, 2, 0, O(2, '@two')) + t.tx(892, 138, '2 o’clock at night', O(2, '@two'), { s: 'font-size:23px;font-weight:650' }) + t.tx(892, 170, 'a job: it starts by itself', O(2, '@job'), { s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    // the letters: one pile for each server
    var pile = function (x, b, w, who, o) { return t.sheet(x, 324, 550, 120, O(b, w, 0, o)) + p(t.pileG(x + 30, 342, 40, 10, C['s' + who][1]), O(b, w)) + t.tx(x + 330, 372, '4,000 letters', O(b, w), { s: 'font-size:25px;font-weight:650' }); };
    s += pile(80, 3, '@invoice', 1, ['3@letter']) + t.tx(410, 406, '4,000 customers', O(3, '@each'), { s: 'font-size:21.5px;font-weight:600;fill:#4A5670' }) + pile(650, 5, '@too', 2, ['5@too']) + t.tx(980, 406, '4,000 customers', O(5, '@too'), { s: 'font-size:21.5px;font-weight:600;fill:#4A5670' });
    s += t.tx(98, 436, '1 small letter = 100 letters', O(3, '@letter'), { s: 'font-size:20px;fill:#4A5670' });
    s += t.ter(80, 458, 550, 2, 'the real server one, log, shortened', [['02:00:00 begins with customer 1', O(4, '@begins', 0, ['4@begins'])], ['02:00:40 done, 4,000 invoices made here', O(4, '@needs', 0, ['4@forty'])]], O(4, '@log', 0, ['4@log']), 29);
    s += t.ter(650, 458, 550, 2, 'the real server two, log, shortened', [['02:00:30 begins with customer 1', O(5, '@begins', 0, ['5@thirty'])], ['02:01:10 done, 4,000 invoices made here', O(5, '@later')]], O(5, 0), 29);
    s += t.cell(80, 594, 730, 44, '2 letters for each customer', O(6, '@two', 0, ['6@two']), 'bad', t.S(24, 'bad')) + t.cell(830, 594, 370, 44, 'errors in both logs: 0', O(6, '@no', 0, ['6@error']), '', t.S(23));
    return t.end(s, 6, []);
  };

  // the timer of a server, in its card
  var timer = function (i, o) { var x = t.slot(i) + 326; return p('<circle class="hl" cx="' + x + '" cy="265" r="33"/>' + t.stcG(x, 265, 26, 2, 0), o); };
  S[3] = function () {
    var s = '', i, X = t.slot, col = function (i, o) { return t.sheet(X(i), 330, 360, 130, o); }, pl = function (i, o) { return p(t.pileG(X(i) + 46, 354, 40, 10, C['s' + i][1]), o); };
    s += t.big(320, 98, 480, 94, 'why two servers?', O(1, '@two', '2@first', ['1@why']), 'blue', 30);
    s += t.srvP(1, '', '', O(0, 0, '2@down', ['2@server'])) + t.srvP(1, 'dead', 'down', O(2, '@down', 3, ['2@down'])) + t.srvP(1, '', '', O(3, 0, '3@down')) + t.srvP(1, 'dead', 'down', O(3, '@down', 4, ['3@down'])) + t.srvP(1, 'work', 'at work', O(4, 0, 5, ['4@begin'])) + t.srvP(1, '', '', O(5, 0));
    s += t.srvP(2, '', '', O(0, 0, '3@another')) + t.srvP(2, 'work', 'at work', O(3, '@another', 5, ['3@work', '4@begin'])) + t.srvP(2, '', '', O(5, 0)) + t.srvP(3, '', '', O(0, 0, '4@all')) + t.srvP(3, 'work', 'at work', O(4, '@all', 5, ['4@begin'])) + t.srvP(3, '', '', O(5, 0));
    s += timer(1, O(2, '@timer', 0, ['2@timer', '3@timer'])) + timer(2, O(3, '@all', 0, ['3@timer', '4@two'])) + timer(3, O(3, L(3, '@all', 200), 0, ['3@timer', '4@two']));
    // the letters below each server
    s += [1, 2].map(function (i) { return t.cell(X(i), 330, 360, 130, 'the same job', O(1, L(1, '@same', i * 160 - 160), 2, ['1@job']), 's' + i, t.S(26, 's' + i)); }).join('') + t.big(80, 330, 1120, 150, 'no letter went out', O(2, '@no', 3, ['2@letter']), 'bad', 40);
    s += col(2, O(3, '@does', 5, ['3@work'])) + pl(2, O(3, '@does', 5)) + [1, 3].map(function (i) { return col(i, O(4, '@begin', 5)) + pl(i, O(4, '@begin', 5)); }).join('');
    s += t.big(320, 98, 480, 84, 'no lock', O(4, '@no', 5, ['4@no']), 'off', 28) + t.cell(80, 490, 1120, 60, '3 letters for each customer', O(4, '@three', 5, ['4@three']), 'bad', t.S(27, 'bad'));
    s += t.big(320, 98, 480, 84, 'only one timer', O(2, '@only', 3, ['2@only']), '', 28) + t.big(320, 98, 480, 84, 'the same timer, three times', O(3, '@same', '4@no', ['3@same']), '', 28) + t.big(320, 98, 480, 84, 'a variable is not enough', O(5, '@not', '6@one', ['5@not']), 'bad', 28);
    // a variable in the memory of server one
    s += t.sheet(80, 330, 360, 210, O(5, '@first', 0, ['5@variable'])) + t.tx(104, 366, 'the memory of server one', O(5, '@first'), { s: 'font-size:22px;font-weight:650' }) + W.ide(100, 386, 320, 92, 'job.py', O(5, '@variable'), '') + W.src(112, 456, 296, 1, 'taken = <tspan fill="#CF8E6D">True</tspan>', O(5, '@variable', 0, ['5@program']), '') + t.cell(100, 490, 320, 40, '“I do it”', O(5, '@i', 0, ['5@i']), 's1', t.S(22, 's1'));
    s += [2, 3].map(function (i) { var x = X(i); return p('<g class="own"><rect x="' + (x - 14) + '" y="330" width="9" height="210" rx="3" fill="#8A94A6"/></g>', O(6, '@others')) + t.cell(x + 14, 400, 346, 60, 'sees nothing of it', O(6, L(6, '@cannot', (i - 2) * 200), 0, ['6@cannot']), 'off', t.S(23, 'q')); }).join('');
    s += t.big(320, 98, 480, 84, 'one place: who does it?', O(6, '@one', 0, ['6@place']), 'blue', 28) + ['M560,188 C560,214 260,200 260,226', 'M560,188 V226', 'M560,188 C560,214 1020,200 1020,226'].map(function (d, i) { return t.line(d, O(6, L(6, '@all', i * 150)), '#4F7FCB', 3); }).join('');
    s += t.cell(80, 570, 1120, 56, 'all three must see it', O(6, '@see', 0, ['6@see']), 'blue', t.S(25, 'blue'));
    return t.end(s, 6, []);
  };

  S[4] = function () {
    var s = '', M = t.movers('a4'), g = t.GY; k.dir = '';
    s += t.redis(O(0, 0, 0, ['1@redis', '5@redis'])) + p(text(593, 152, 'no entry', { a: 'middle', s: 'font-size:21px;font-weight:600;fill:#7C89A3' }), O(2, 0, '3@answers'));
    s += p(t.box(410, 120, 186, 50, 'off', 8) + text(503, 152, 'a name', t.SM(22, 'q')), O(1, '@name', 2)) + p(t.box(610, 120, 166, 50, 'off', 8) + text(693, 152, 'a value', t.SM(22, 'q')), O(1, '@value', 2));
    s += t.ent(1, 'one', O(3, '@answers', '7@deletes+900', ['4@no', '5@lock'])) + t.nobody(O(7, '@deletes+900', '8@gets')) + t.ent(2, 'two', O(8, '@gets', 0, ['8@lock']));
    [1, 2, 3].forEach(function (i) { var F = t.NAMES[i]; if (i === 1) s += t.srvP(1, '', '', O(0, 0, '3@answers')) + t.srvP(1, 'work', 'has the lock, at work', O(3, '@answers', '7@writes', ['3@ok', '5@only'])) + t.srvP(1, 'done', 'done', O(7, '@writes', 0, ['7@done'])); });
    s += t.srvP(2, '', '', O(0, 0, '4@no')) + t.srvP(2, 'ask', 'no', O(4, '@no', '6@ask', ['4@no'])) + t.srvP(2, 'ask', 'asks again each second', O(6, '@ask', '8@gets', ['6@second'])) + t.srvP(2, 'ask', 'has the lock', O(8, '@gets', '8@no', ['8@sees'])) + t.srvP(2, 'done', 'November is done: no work', O(8, '@no', 0, ['8@work']));
    s += t.srvP(3, '', '', O(0, 0, '6@ask')) + t.srvP(3, 'ask', 'asks again each second', O(6, '@ask', 0, ['6@second']));
    s += t.cell(80, 330, 1120, 54, 'a program that keeps small entries', O(1, '@program', 2, ['1@keeps']), 'blue', t.S(25, 'blue'));
    // the messages
    s += M.add(t.msgG('SET ... one NX', 's1'), [[2, '@command', 250, g], [3, '@mean', 250, g], [3, '@redis', 420, g, 500], [3, '@answers', 420, g, 1, 0]]) + M.add(t.msgG('OK', 'ok'), [[3, '@ok', 400, g], [3, '@ok+200', 260, g, 500], [4, 0, 260, g, 160, 0]]);
    s += M.add(t.msgG('SET ... two NX', 's2'), [[4, '@sends', 640, g], [4, '@moment', 590, g, 400], [4, '@answer', 590, g, 1, 0]]) + M.add(t.msgG('(nil)', 'q'), [[4, '@nil', 640, g], [5, 0, 640, g, 160, 0]]);
    s += M.add(t.msgG('DEL lock:invoices', 's1'), [[7, '@deletes', 250, g], [7, '@deletes+300', 410, g, 600], [7, '@deletes+900', 410, g, 1, 0]]) + M.add(t.msgG('SET ... two NX', 's2'), [[8, '@next', 640, g], [8, '@gets', 640, g, 1, 0]]);
    s += t.dbase(O(7, '@database', 0, ['7@database'])) + t.dbc('November: done', O(7, '@november', 0, ['7@november', '8@sees']), 'ok') + t.line('M436,242 C500,222 760,214 856,200', O(7, '@database', '7@deletes'), '#3F6FBF', 2.6);
    // the consoles
    var Q = 'SET lock:invoices one NX', at = L(2, '@sets', 120);
    s += t.ter(80, 330, 550, 4, t.TS, [['$ ' + Q, O(2, '@sets', 0, ['2@nx']), 0, null, 'ty4', at, 46], ['OK', O(3, '@answers', 0, ['3@ok'])], ['$ DEL lock:invoices', O(7, '@deletes', 0, ['7@deletes'])], ['(integer) 1', O(7, '@deletes+900')]], O(2, '@sets'), 29);
    s += t.ter(650, 330, 550, 4, t.TW, [['$ SET lock:invoices two NX', O(4, '@sends', 0, ['4@sends'])], ['(nil)', O(4, '@answer', 0, ['4@nil'])], ['$ SET lock:invoices two NX', O(8, '@next')], ['OK', O(8, '@gets', 0, ['8@gets'])]], O(4, 0), 29);
    s += t.cell(80, 526, 550, 44, 'the name: lock:invoices', O(2, '@entry', '3@mean', ['2@entry']), '', t.S(23)) + t.cell(80, 586, 550, 46, 'the value: one', O(2, '@value', '3@mean', ['2@value']), '', t.S(23));
    s += t.two(80, 530, 550, 100, 'NX', 'only if this entry is not there', O(3, '@mean', 0, ['3@only', '4@no']), 'blue', [28, 23]);
    s += t.cell(650, 530, 550, 44, 'this entry is the lock', O(5, '@lock', 0, ['5@lock']), 'blue', t.S(23.5, 'blue')) + t.cell(650, 586, 550, 44, 'one command after the other', O(5, '@after', 0, ['5@one']), '', t.S(23.5));
    return k.typed(t.end(s, 8, [M.go]), 8);
  };

  // the servers that only ask
  var ASK = 'asks again each second';
  S[5] = function () {
    var s = '', g = t.GY, M = t.movers('a5'), a = t.night('na5', [[0, 0, 0], [1, 0, 21, 1700], [1, '@dies', 22, 300], [2, '@wait', 90, 2400]]), b = t.night('nb5', [[0, 0, 0], [3, '@after', 30, Math.max(900, L(3, '@deletes') - L(3, '@after'))]]), c = t.night('nc5', [[0, 0, 0], [5, 0, 22, 1200], [5, '@second', 30, 900], [5, '@gets', 30.5, 100], [6, 0, 54, 2600]]); k.dir = '';
    s += t.redis(O(0, 0, 0, ['3@redis'])) + t.dbase(O(0, 0)) + t.dbc('November: not done', O(0, 0, 0, []), 'off');
    // no limit
    s += t.sec(a, O(0, 0, 3), function (v) { if (v <= 85) return 0; var q = Math.round(85 + (v - 85) * 13); return ['02:0' + Math.floor(q / 60) + ':' + ('0' + q % 60).slice(-2), 'second ' + q]; }) + t.ents(a, [[0, 1e9, 1, 'one', { none: 1 }]], O(0, 0, 3), ['1@lock', '2@nobody']);
    s += t.srvs(a, { 1: [[0, 22, 'work', t.cust(0)], [22, 1e9, 'dead', 'dead']], 2: [[0, 1e9, 'ask', ASK]], 3: [[0, 1e9, 'ask', ASK]] }, O(0, 0, 3), { 1: [[0, 22, 'one']] }, { 1: ['1@dies'], 2: ['2@others'], 3: ['2@others'] });
    s += t.line9(a, O(0, 0, 3), { bars: [['lock', 0, 90, '1', 'one'], [1, 0, 22, '1', 'at work'], [1, 22, 90, 'dead' && 'stop', 'dead'], [2, 0, 90, 'wait', 'nil, nil, nil'], [3, 0, 90, 'wait', 'nil, nil, nil']], brk: '150 s' }) + t.frame(t.X(22), 330, t.X(90) - t.X(22) - 2, 29, O(2, '@wait+2400', 3));
    s += t.cell(80, 498, 550, 56, 'who deletes its lock?', O(1, '@who', 3, ['1@who']), 'blue', t.S(25, 'blue')) + t.cell(650, 498, 550, 56, 'nobody', O(2, '@nobody', 3, ['2@nobody']), 'bad', t.S(25, 'bad'));
    s += t.cell(650, 572, 550, 56, 'no letter goes out any more', O(2, '@no', 3, ['2@letter']), 'bad', t.S(25, 'bad')) + t.cell(80, 572, 550, 56, 'still taken after 150 seconds', O(2, '@wait+2400', 3, []), 'bad', t.S(25, 'bad'));
    // the limit, in the same command
    var Q = 'SET lock:invoices one NX PX 30000', T0 = L(3, '@lock', -260), T1 = T0 + Q.length * 42 + 130;
    s += t.nobody(O(3, 0, '3@milliseconds')) + [1, 2, 3].map(function (i) { return t.srvP(i, '', '', O(3, 0, i === 1 ? '3@milliseconds' : 5)); }).join('') + t.srvP(1, 'ask', 'has the lock', O(3, '@milliseconds', '3@deletes')) + t.srvP(1, '', '', O(3, '@deletes', '4@same')) + t.srvP(1, 'work', 'has the lock', O(4, '@same', '4@die')) + t.srvP(1, 'dead', 'dead', O(4, '@die', 5, ['4@die']));
    s += t.sec(b, O(3, '@milliseconds', '4@same')) + t.ents(b, [[0, 30, 1, 'one']], O(3, '@milliseconds', '4@same'), ['3@seconds']) + t.ent(1, 'one', O(4, '@same', 5, ['4@between']), 'no limit');
    s += t.ter(80, 330, 550, 3, t.TS, [['$ ' + Q, O(3, 0, 0, ['3@px', '4@same']), 0, null, 'ty5', T0, 40], ['OK', O(3, '@milliseconds')]], O(3, 0, 4), 29);
    s += t.two(650, 330, 550, 72, 'PX 30000', '30,000 milliseconds = 30 seconds', O(3, '@px', 4, ['3@px']), 'blue', [25, 21.5]) + t.cell(650, 418, 550, 50, 'after this, Redis deletes it', O(3, '@after', 4, ['3@deletes']), 'ok', t.S(23.5, 'ok'));
    s += t.ter(80, 318, 1120, 1, 'one command', [['$ ' + Q, O(4, 0, 0, ['4@same'])]], O(4, 0, 5), 26);
    s += t.ter(80, 424, 800, 5, 'a test: the limit in a command of its own, shortened', [['$ SET lock:invoices one NX', O(4, 0)], ['OK', O(4, '@same')], ['<tspan fill="#FFA79C">(server one dies here, before: PEXPIRE lock:invoices 30000)</tspan>', O(4, '@die', 0, ['4@die'])], ['server two> PTTL lock:invoices', O(4, '@between')], ['(integer) -1', O(4, '@between+500', 0, ['4@commands'])]], O(4, 0, 5), 29) + t.big(900, 424, 300, 207, 'no limit', O(4, '@between+500', 5, []), 'bad', 32);
    // server one dies again
    s += t.sec(c, O(5, 0)) + t.ents(c, [[0, 30, 1, 'one'], [30.5, 60, 2, 'two']], O(5, 0), ['5@lock', '7@lock']);
    s += t.srvs(c, { 1: [[0, 22, 'work', t.cust(0)], [22, 1e9, 'dead', 'dead']], 2: [[0, 30.5, 'ask', ASK], [30.5, 1e9, 'work', t.cust(30)]], 3: [[0, 1e9, 'ask', ASK]] }, O(5, 0), { 1: [[0, 22, 'one']], 2: [[30.5, 1e9, 'two']] }, { 1: ['5@dies'], 2: ['5@gets', '6@begins'] });
    s += t.line9(c, O(5, 0), { bars: [['lock', 0, 30, '1', 'one'], ['lock', 30, 60, '2', 'two'], [1, 0, 22, '1', 'at work'], [1, 22, 90, 'stop', 'dead'], [2, 0, 30, 'wait', 'nil, nil, nil'], [2, 30, 70, '2', 'at work, from customer 1'], [3, 0, 90, 'wait', 'nil, nil, nil']] });
    s += t.cell(80, 498, 550, 56, 'the lock is free after 30 seconds', O(5, '@thirty', 0, ['5@lock']), 'ok', t.S(24, 'ok')) + t.two(80, 568, 550, 70, 'lease', 'a lock with a limit', O(7, 0, 0, ['7@lease']), 'blue', [27, 21.5]);
    s += p('<g class="own"><rect x="654" y="500" width="546" height="138" rx="6" fill="#FBF3D9" stroke="#D6BC6A" stroke-width="1.700"/></g>' + text(676, 534, 'a note of Tom', { s: 'font-size:21px;font-weight:600;fill:#6B5417' }) + text(676, 576, 'customers 1 to 2,300: two letters!', { s: 'font-size:26px;font-weight:650' }) + text(676, 614, 'for later', { s: 'font-size:21px;font-weight:600;fill:#6B5417' }), O(6, '@tom', 0, ['6@note']));
    return k.typed(t.end(s, 7, [M.go, a.go, b.go, c.go]), 7);
  };

  // the real night: from step 6 on
  var NB = [['lock', 0, 30, '1', 'one'], ['lock', 30, 40, '2', 'two'], [1, 0, 30, '1', 'at work'], [1, 30, 40, 'late', 'no lock'], [2, 0, 30, 'wait', 'nil, nil, nil']];
  S[6] = function () {
    var s = '', n = t.night('na6', [[0, 0, 0], [4, 0, 29, 1100], [4, '@deletes', 30, 250], [5, '@gets', 30.5, 100], [5, '@begins', 40, 800], [7, 0, 70, 1500]], 70), x0 = 440, U = 15, i; k.dir = '';
    // the bars of the job
    s += t.sheet(80, 104, 1120, 420, O(0, 0, 4)) + t.tx(108, 146, 'how long the job needs', O(0, 0, 4), { s: 'font-size:25px;font-weight:650' });
    [['when Tom chose the limit', 15, 2, '@fifteen', '15 s'], ['September', 22, 2, '@then', '22 s'], ['October', 28, 3, '@twenty', '28 s'], ['November', 40, 3, '@forty', '40 s']].forEach(function (q, i) { var y = 196 + i * 70, bad = i === 3; s += t.tx(x0 - 20, y + 31, q[0], i ? O(q[2], q[3], 4) : O(2, '@when', 4), { a: 'end', s: 'font-size:22.5px;font-weight:650' }) + part('<rect class="hl" x="' + (x0 - 5) + '" y="' + (y - 5) + '" width="' + (q[1] * U + 10) + '" height="54" rx="12"/><rect class="own" x="' + x0 + '" y="' + y + '" width="' + q[1] * U + '" height="44" rx="8" fill="' + (bad ? '#F0C4B6' : '#B9CDEF') + '" stroke="' + (bad ? '#B4553F' : '#3F6FBF') + '" stroke-width="1.600"/>' + text(x0 + q[1] * U - 14, y + 30, q[4], { a: 'end', s: 'font-size:23px;font-weight:700;fill:' + (bad ? '#7A3323' : '#1D3566') }), KP(O(q[2], q[3], 4, [q[2] + q[3]]))); });
    s += t.line('M' + (x0 + 30 * U) + ',180 V478', O(1, '@limit', 4), '#24345A', 3, '9 7') + t.tx(x0 + 30 * U, 508, 'the limit: 30 s', O(1, '@limit', 4, ['1@short']), { a: 'middle', s: 'font-size:22.5px;font-weight:650' }) + t.cell(80, 548, 550, 60, 'the real night: nobody died', O(1, '@nobody', 4, ['1@nobody']), '', t.S(25)) + t.cell(650, 548, 550, 60, 'the limit was too short', O(1, '@short', 4, ['1@short']), 'bad', t.S(25, 'bad'));
    s += t.tx(700, 146, 'more customers, more time', O(2, '@more', 4), { s: 'font-size:22.5px;font-weight:600;fill:#4A5670' });
    // the stage
    s += t.sec(n, O(4, 0, 6)) + t.redis(O(4, 0, 6)) + t.ents(n, [[0, 30, 1, 'one'], [30.5, 60, 2, 'two']], O(4, 0, 6), ['4@deletes', '5@ok']) + t.dbase(O(4, 0, 6)) + t.dbc('November: not done', O(4, 0, 6));
    s += t.srvs(n, { 1: [[0, 30, 'work', t.cust(0)], [30, 40, 'late', function (v) { return v < 30.5 ? 'at work, and no lock' : t.cust(0)(v); }], [40, 1e9, 'done', 'at work, second 0 to 40']], 2: [[0, 30.5, 'ask', ASK], [30.5, 41, 'work', t.cust(30)], [41, 1e9, 'work', 'at work, second 30 to 70']] }, O(4, 0), { 1: [[0, 30, 'one'], [30, 40, 'one', 1]], 2: [[30.5, 41, 'two']] }, { 1: ['4@still'], 2: ['5@too'] });
    s += t.srvP(3, 'ask', ASK, O(4, 0, 6)) + t.srvP(3, '', '', O(6, 0));
    s += t.line9(n, O(4, 0), { bars: NB.concat([[2, 30, 70, '2', 'at work'], [3, 0, 90, 'wait', 'nil, nil, nil']]) }) + t.frame(t.X(30), 360, 10 * 10.8, 62, O(5, '@begins+800'));
    s += t.cell(80, 498, 550, 50, 'Redis deletes the lock of server one', O(4, '@deletes', 6, ['4@deletes']), '', t.S(23.5)) + t.cell(650, 498, 550, 50, 'server one gets no message', O(4, '@nobody', 6, ['4@nobody']), 'bad', t.S(23.5, 'bad')) + t.cell(80, 566, 1120, 56, 'ten seconds: two servers do the same job', O(5, '@begins', 6, ['5@too']), 'bad', t.S(25, 'bad'));
    // Paula
    s += t.sheet(80, 98, 1120, 94, O(6, 0)) + t.tx(110, 138, 'one server: 100 letters in a second', O(6, '@one'), { s: 'font-size:22.5px;font-weight:650' }) + t.tx(110, 172, '4,000 customers : 100 = 40 seconds', O(6, '@second'), { s: 'font-size:21.5px;font-weight:600;fill:#4A5670' }) + W.who('cu9', 672, 186, .8, O(6, '@paula', 0, ['6@paula']), { who: 'cu9' }, 0) + t.tx(728, 138, 'Paula, customer 1,500', O(6, '@fifteen'), { s: 'font-size:22.5px;font-weight:650' }) + t.tx(728, 172, '1,500 : 100 = second 15 of the job', O(6, '@hundred#2'), { s: 'font-size:21.5px;font-weight:600;fill:#4A5670' });
    [[15, '@fifteen', 1, 376], [45, '@forty', 2, 407]].forEach(function (q) { var x = t.X(q[0]); s += p('<circle cx="' + x + '" cy="' + q[3] + '" r="17" fill="#fff" stroke="#B4553F" stroke-width="3" class="own"/>' + t.letG(x, q[3], .95, C['s' + q[2]][1]), O(7, q[1], 0, ['7' + q[1]])); });
    s += t.ter(80, 496, 550, 2, 'the real server one, log, shortened', [['02:00:00 begins with customer 1', O(6, 0)], ['02:00:40 done, 4,000 invoices made here', O(6, 0)]], O(6, 0), 27) + t.ter(650, 496, 550, 2, 'the real server two, log, shortened', [['02:00:30 begins with customer 1', O(6, 0)], ['02:01:10 done, 4,000 invoices made here', O(6, 0)]], O(6, 0), 27);
    return t.end(s, 7, [n.go]);
  };

  S[7] = function () {
    var s = '', M = t.movers('a7'), g = t.GY, a = t.night('na7', [[0, 0, 38], [1, 0, 39.5, 500], [1, '@forty', 40, 300], [3, '@deletes', 40.25, 60], [4, '@gets', 40.5, 60], [5, '@november', 40.75, 60]], 41), b = t.night('nb7', [[0, 0, 0], [6, 0, 38.5, 900], [6, '@error', 39, 200], [6, '@writes', 39.5, 200], [6, '@then', 79, 1700]], 79); k.dir = '';
    s += t.redis(O(0, 0, 0, ['3@redis']));
    s += t.sec(a, O(0, 0, 6)) + t.ents(a, [[30, 40.25, 2, 'two'], [40.5, 40.75, 3, 'three']], O(0, 0, 6), ['2@this', '3@deletes', '4@gets']) + t.dbase(O(0, 0, 6)) + t.dbc('November: not done', O(0, 0, '1@done')) + t.dbc('November: done', O(1, '@done', 6, ['5@november']), 'ok');
    s += t.srvs(a, { 1: [[0, 40, 'late', t.cust(0)], [40, 1e9, 'done', 'done']], 2: [[0, 40.25, 'work', t.cust(30)], [40.25, 1e9, 'late', 'at work, and no lock']], 3: [[0, 40.5, 'ask', ASK], [40.5, 40.75, 'ask', 'has the lock'], [40.75, 1e9, 'done', 'November is done: no work']] }, O(0, 0, 6), { 1: [[0, 1e9, 'one', 1]], 2: [[0, 40.25, 'two'], [40.25, 1e9, 'two', 1]], 3: [[40.5, 40.75, 'three']] }, { 1: ['1@done'], 2: ['4@two'], 3: ['4@asks', '5@saw'] });
    s += t.line9(a, O(0, 0, 6), { bars: NB.concat([[2, 30, 40, '2', 'at work'], [3, 0, 40, 'wait', 'nil, nil, nil']]) }) + t.frame(t.X(0), 330, 30 * 10.8, 29, O(2, '@own', 3), '#3F6FBF') + t.frame(t.X(30), 330, 10 * 10.8, 29, O(2, '@this', 4));
    s += M.add(t.msgG('DEL lock:invoices', 's1'), [[1, '@last', 250, g], [1, '@deletes', 480, g, 700], [3, '@deletes', 480, g, 1, 0]]) + M.add(t.msgG('SET ... three NX', 's3'), [[4, '@three', 1000, g], [4, '@asks', 720, g, 500], [4, '@gets', 720, g, 1, 0]]) + M.add(t.msgG('OK', 'ok'), [[4, '@ok', 800, g], [5, 0, 800, g, 160, 0]]);
    s += t.ter(80, 492, 720, 4, 'the real servers, log, shortened', [['02:00:40 server one: done, 4,000 invoices made here', O(1, '@done', 0, ['1@done'])], ['02:00:40 server one: DEL lock:invoices: 1', O(3, '@deletes', 0, ['3@deletes'])], ['02:00:40 server three: has the lock', O(4, '@gets', 0, ['4@gets'])], ['02:00:40 server three: November is done, so nothing to do', O(5, '@saw', 0, ['5@saw'])]], O(1, '@done', 6), 23);
    s += t.cell(820, 494, 380, 44, 'its own lock: gone for 10 s', O(2, '@gone', 6, ['2@gone']), '', t.S(22)) + t.cell(820, 548, 380, 40, 'it is the lock of server two', O(2, '@lock#2', 6, ['2@lock']), 'bad', t.S(22.5, 'bad'));
    s += t.cell(820, 598, 380, 40, 'Redis does not ask whose it is', O(3, '@whose', 5), '', t.S(22)) + p(t.box(820, 598, 380, 40, 'blue', 9) + '<g class="own" transform="translate(846 619)" fill="#5C9A72" stroke="#2F7D55" stroke-width="1.200"><path d="M0,0 C-3,-12 -16,-10 -9,-1 Z M0,0 C12,-3 10,-16 1,-9 Z M0,0 C3,12 16,10 9,1 Z M0,0 C-12,3 -10,16 -1,9 Z"/></g>' + text(1022, 626, 'luck: November was done', { a: 'middle', s: 'font-size:22.5px;font-weight:650;fill:#1D3566' }), O(5, 0, 6, ['5@luck']));
    // the test with an error
    s += t.sec(b, O(6, 0)) + t.ents(b, [[0, 30, 1, 'one'], [30.5, 39, 2, 'two'], [39.5, 69.5, 3, 'three']], O(6, 0), ['6@error']) + t.dbase(O(6, 0)) + t.dbv(b, [[0, 70, 'November: not done'], [70, 1e9, 'November: done', 'ok']], O(6, 0), ['6@done']);
    s += t.srvs(b, { 1: [[0, 30, 'work', t.cust(0)], [30, 39, 'late', t.cust(0)], [39, 1e9, 'err', 'ends with an error']], 2: [[0, 30.5, 'ask', ASK], [30.5, 39, 'work', t.cust(30)], [39, 70, 'late', t.cust(30)], [70, 1e9, 'done', 'done']], 3: [[0, 39.5, 'ask', ASK], [39.5, 69.5, 'work', t.cust(39)], [69.5, 79, 'late', t.cust(39)], [79, 1e9, 'done', 'done']] }, O(6, 0), { 1: [[0, 30, 'one'], [30, 39, 'one', 1]], 2: [[30.5, 39, 'two'], [39, 70, 'two', 1]], 3: [[39.5, 69.5, 'three'], [69.5, 79, 'three', 1]] }, { 1: ['6@error'], 3: ['6@three'] });
    s += t.line9(b, O(6, 0), { bars: [['lock', 0, 30, '1', 'one'], ['lock', 30, 39, '2', 'two'], ['lock', 39, 69, '3', 'three'], [1, 0, 30, '1', 'at work'], [1, 30, 39, 'late', 'no lock'], [2, 0, 30, 'wait', 'nil, nil, nil'], [2, 30, 39, '2', 'at work'], [2, 39, 70, 'late', 'no lock'], [3, 0, 39, 'wait', 'nil, nil, nil'], [3, 39, 69, '3', 'at work, from customer 1'], [3, 69, 79, 'late', 'no lock']] });
    s += t.ter(80, 494, 896, 3, 'a test, log, shortened', [['02:00:39 server one: error: the print company refuses the last letters', O(6, '@error', 0, ['6@error'])], ['02:00:39 server one: DEL lock:invoices: 1', O(6, '@writes')], ['02:00:39 server three: begins with customer 1', O(6, '@done')]], O(6, '@error'), 28);
    s += t.two(992, 494, 208, 142, '3 letters', '3,900 customers', O(6, '@three', 0, []), 'bad', [33, 23]);
    return t.end(s, 6, [M.go, a.go, b.go]);
  };
})();
