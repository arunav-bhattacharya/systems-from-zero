/* Steps 8 to 15: one worker, two workers on a line of time, the gap, the unique rule, do nothing, two workers again, do update, only forward. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var Z2 = [['77', 24], ['{"amount": 450, ...}', 110]], COL = [['uid', 24], ['body', 110]];

  S[8] = function () {
    var s = '', X = 820;
    s += t.ter(80, 104, 700, 6, 'Worker 1', [['SELECT count(*) ... WHERE uid = 77;', { on: 2, now: ['2@looks'], wait: '@looks' }], [' ' + t.green('0'), { on: 2, now: ['2@zero'], wait: '@zero' }], ['INSERT INTO messages_loose ...', { on: 2, now: ['2@writes'], wait: '@writes' }], [' INSERT 0 1', { on: 2, now: [], wait: L(2, '@writes', 350) }], ['SELECT count(*) ... WHERE uid = 77;', { on: 2, now: ['2@again'], wait: '@again' }], [' ' + t.green('1'), { on: 2, now: ['2@row'], wait: '@one' }]], { on: 1, wait: '@max' });
    s += t.tab(X, 104, 380, 'messages_loose', COL, 2, { on: 1, wait: '@one' }) + t.tr(X, 104, 380, 0, Z2, { on: 2, now: [], wait: '@writes' }, 'ok') + t.tx(X, 338, 'No rule for uid', { on: 1, now: [], wait: L(1, '@one', 200) }, { c: 'k' });
    s += t.msg(80, 404, '450', { on: 3, now: ['3@message'], wait: '@message' }, '') + t.arrow('M282,433 H316', 316, 433, 'r', { on: 3, wait: '@again' }) + t.cell(328, 404, 452, 58, 'Is 77 there? Yes: 1 row', { on: 3, now: ['3@check'], wait: '@check' }, 'blue') + t.arrow('M792,433 H808', 808, 433, 'r', { on: 3, wait: '@stops' }) + t.cell(X, 404, 380, 58, 'The check stops it', { on: 3, now: ['3@stops'], wait: '@stops' }, 'ok');
    s += t.cell(80, 510, 1120, 58, 'This is what the test sees: one message after the other', { on: 3, now: ['3@test'], wait: '@test' }, '');
    return { s: s, dy: 14 };
  };

  // steps 9 and 18: a line of time, 0.0 to 0.5 seconds. 1 second = 1,680 points
  var X0 = 330, ZT = 1680, AT = function (v) { return X0 + v * ZT; }, MARK = ['0.0', '0.1', '0.2', '0.3', '0.4', '0.5 s'].map(function (q, i) { return [i / 10, q]; });
  var lane = function (y, name, o) { return t.tx(80, y + 34, name, Object.assign({ now: [] }, o), B) + t.line('M' + X0 + ',' + (y + 26) + ' H1170', Object.assign({ now: [] }, o), '#D3DBE8', 2.4); };
  S[9] = function () {
    var s = '';
    s += lane(112, 'Worker 1', { on: 1, wait: '@workers' }) + lane(188, 'Worker 2', { on: 1, wait: L(1, '@workers', 200) }) + t.time(X0, 276, ZT, .5, MARK, { on: 1, wait: '@tenth' });
    s += t.cell(AT(0), 112, 148, 52, 'looks: 0', { on: 2, now: ['2@first'], wait: '@looks' }, 'blue') + t.cell(AT(.1), 188, 148, 52, 'looks: 0', { on: 2, now: ['2@second'], wait: '@looks#2' }, 'blue') + t.cell(AT(.3), 112, 148, 52, 'writes', { on: 3, now: ['3@first'], wait: '@writes' }, 'ok') + t.cell(AT(.4), 188, 148, 52, 'writes', { on: 3, now: ['3@second'], wait: '@writes#2' }, 'bad');
    s += t.tab(80, 352, 540, 'messages_loose', COL, 2, { on: 3, wait: 0 }) + t.tr(80, 352, 540, 0, Z2, { on: 3, now: [], wait: '@writes' }, '') + t.tr(80, 352, 540, 1, Z2, { on: 3, now: ['4@two'], wait: '@writes#2' }, 'bad');
    s += t.duo(660, 352, 540, 'Two rows, 900 cents', 'For one coffee', { on: 4, now: ['4@hundred'], wait: '@two' }, RED, { on: 4, wait: '@coffee' }, R) + t.cell(660, 484, 540, 58, 'Both saw zero, and both were right', { on: 4, now: [], wait: '@this' }, '');
    return { s: s, dy: 30 };
  };

  S[10] = function () {
    var s = '', GAP = function (x, w, o, kind) { return t.cell(x, 118, w, 60, 'gap', o, kind); };
    s += t.cell(80, 118, 170, 60, 'look', { on: 1, now: [], wait: 0 }, 'blue') + GAP(262, 520, { on: 1, off: '2@smaller', now: ['1@gap'], wait: '@gap' }, 'bad') + t.cell(794, 118, 170, 60, 'write', { on: 1, off: '2@smaller', now: ['1@write'], wait: 200 }, 'blue') + GAP(262, 120, { on: 2, now: ['2@smaller'], wait: '@smaller' }, 'bad') + t.cell(394, 118, 170, 60, 'write', { on: 2, now: [], wait: '@smaller' }, 'blue') + t.tx(590, 156, 'Smaller, and never zero', { on: 2, now: ['2@zero'], wait: '@never' }, R);
    s += t.cell(262, 196, 520, 52, 'Here, another worker can write', { on: 1, off: '2@smaller', now: ['1@old'], wait: '@old' }, '');
    s += [['Computer 1', 80, '@two'], ['Computer 2', 660, L(3, '@two', 200)]].map(function (q, i) { return t.sheet(q[1], 284, 540, 130, { on: 3, now: ['3@computers'], wait: q[2] }) + part(k.known('process', q[1] + 62, 349, 76), KP({ on: 3, wait: q[2] })) + t.tx(q[1] + 124, 336, q[0], { on: 3, now: [], wait: q[2] }, B) + part(k.known('lock', q[1] + 480, 349, 56), KP({ on: 3, now: [], wait: '@lock' })) + t.tx(q[1] + 124, 376, 'sees only worker ' + (i + 1), { on: 3, now: [], wait: q[2] }, { c: 'k' }); }).join('');
    s += t.cell(80, 440, 1120, 54, 'Two locks: each one stops only its own worker', { on: 3, off: '4@sees', now: ['3@help'], wait: '@help' }, 'bad');
    s += t.line('M350,418 V484 H588', { on: 4, wait: '@sees' }, '#5C8A67', 3.4) + t.line('M930,418 V484 H692', { on: 4, wait: '@sees' }, '#5C8A67', 3.4) + part(k.known('database', 640, 484, 92), KP({ on: 4, now: [], wait: '@database' })) + t.cell(450, 548, 380, 52, 'The database sees both', { on: 4, now: ['4@database'], wait: '@database' }, 'ok');
    return { s: s, dy: 2 };
  };

  S[11] = function () {
    var s = '', X = 860;
    s += t.cell(80, 104, 760, 58, 'The rule: each number one time only', { on: 1, now: ['1@rule', '1@one'], wait: '@rule' }, 'blue') + t.tab(X, 104, 340, 'messages', COL, 1, { on: 1, wait: '@database' }) + t.tr(X, 104, 340, 0, Z2, { on: 3, now: ['3@row'], wait: '@writes' }, 'ok');
    s += t.cell(80, 180, 760, 58, 'uid int PRIMARY KEY', { on: 2, now: ['2@primary'], wait: '@primary' }, 'blue') + t.tx(X, 290, 'primary key: unique', { on: 2, now: ['2@unique'], wait: '@unique' }, B);
    s += t.ter(80, 264, 760, 4, 'Max’s SQL console', [['INSERT INTO messages VALUES (77, ...);', { on: 3, now: [], wait: '@writes' }], [' INSERT 0 1', { on: 3, now: [], wait: L(3, '@writes', 400) }], ['INSERT INTO messages VALUES (77, ...);', { on: 3, now: ['3@second'], wait: '@second' }], [' ' + t.red('ERROR:  duplicate key value ...'), { on: 3, now: ['3@error'], wait: '@error' }, 1]], { on: 3, wait: 0 });
    s += t.cell(X, 326, 340, 58, 'Daniel is safe', { on: 4, now: ['4@safe'], wait: '@safe' }, 'ok');
    s += t.duo(80, 486, 1120, 'An error for something normal', 'The same message again is no fault', { on: 4, now: ['4@bad'], wait: '@but' }, RED, { on: 4, wait: '@normal' });
    return { s: s, dy: 8 };
  };

  S[12] = function () {
    var s = ''; k.LINES['ON CONFLICT (uid) DO NOTHING;'] = t.green('ON CONFLICT (uid) DO NOTHING;');      // typed in the console of PostgreSQL, so it has no prompt of the shell
    s += t.ter(80, 104, 1120, 3, 'Max’s SQL console', [['INSERT INTO messages VALUES (77, \'{"uid": 77, "amount": 450}\')', { on: 1, now: [], wait: 0 }], ['ON CONFLICT (uid) DO NOTHING;', { on: 1, now: ['1@conflict'], wait: '@conflict' }, 0, null, 'ty12', L(1, '@conflict', -100), 44], [' ' + t.green('INSERT 0 0'), { on: 2, now: ['2@zero'], wait: '@answer' }]], { on: 0 }) + t.cell(340, 210, 360, 36, 'the last number: the rows', { on: 2, now: [], wait: '@zero' }, 'ok', { z: 1 });
    s += t.duo(80, 288, 540, '0 rows: it was here before', 'Say thank you, and stop', { on: 3, now: ['3@zero'], wait: '@zero' }, GREEN, { on: 3, wait: '@thank' }) + t.duo(660, 288, 540, '1 row: it is new', 'Go on with the payment', { on: 4, now: ['4@one'], wait: '@one' }, NAVY, { on: 4, wait: '@saves' });
    s += t.sheet(660, 404, 540, 96, { on: 4, now: ['4@together'], wait: '@number' }) + t.cell(680, 424, 240, 56, 'the number', { on: 4, now: [], wait: '@number' }, 'ok') + t.cell(940, 424, 240, 56, 'the payment', { on: 4, now: [], wait: '@payment' }, 'ok') + t.tx(80, 462, 'Both, or none of them', { on: 4, now: ['4@none'], wait: '@none' }, B);
    s += t.cell(80, 540, 1120, 58, 'Look and write: one step, with no gap', { on: 5, now: ['5@step', '5@gap'], wait: '@step' }, 'ok');
    return k.typed({ s: s, dy: 2, go: {} }, 5);
  };

  // step 13: 0 to 1.5 seconds. 1 second = 480 points
  S[13] = function () {
    var s = '', z = 480, at = function (v) { return X0 + v * z; };
    s += lane(112, 'Worker 1', { on: 1, wait: '@two' }) + lane(188, 'Worker 2', { on: 1, wait: L(1, '@two', 200) }) + t.time(X0, 276, z, 1.5, [[0, '0.0'], [.5, '0.5'], [1, '1.0'], [1.5, '1.5 s']], { on: 1, wait: '@first' });
    s += t.cell(at(0), 112, 130, 52, 'writes', { on: 1, now: ['1@writes'], wait: '@writes' }, 'blue') + t.cell(at(0) + 136, 112, at(1.5) - at(0) - 142, 52, 'not finished yet', { on: 1, now: ['1@finish'], wait: '@finish' }, 'off') + t.cell(at(1.5), 112, 130, 52, 'finished', { on: 3, now: ['3@finished'], wait: '@finished' }, 'ok');
    s += t.cell(at(.5), 188, 130, 52, 'writes', { on: 2, now: ['2@writes'], wait: '@writes' }, 'blue') + t.cell(at(.5) + 136, 188, at(1.5) - at(.5) - 142, 52, 'waits', { on: 2, now: ['2@waits'], wait: '@waits' }, 'q') + t.cell(at(1.5), 188, 130, 52, '0 rows', { on: 3, now: ['3@zero'], wait: '@zero' }, 'ok');
    s += t.tab(80, 356, 540, 'messages', COL, 1, { on: 4, wait: 0 }) + t.tr(80, 356, 540, 0, Z2, { on: 4, now: ['4@row'], wait: '@one' }, 'ok') + t.duo(660, 356, 540, 'One row, one payment', 'The database put the two in a line', { on: 4, now: ['4@payment'], wait: '@payment' }, GREEN, { on: 4, wait: '@line' }, G);
    return { s: s, dy: 36 };
  };

  var PAY = [['uid', 24], ['status', 160], ['amount', 370]], ST = function (a) { return [['77', 24], [a, 160], ['450', 370]]; };
  S[14] = function () {
    var s = '', X = 700;
    s += t.tx(80, 128, 'Two messages for payment 77', { on: 1, now: ['1@messages'], wait: '@seventy' }, B) + t.msg(80, 148, 'open', { on: 1, now: ['2@open'], wait: '@two' }, '', 250) + t.arrow('M342,177 H376', 376, 177, 'r', { on: 2, wait: '@news' }) + t.msg(388, 148, 'paid', { on: 1, now: ['2@paid'], wait: L(1, '@two', 200) }, '', 250);
    s += t.tab(X, 104, 500, 'payments', PAY, 1, { on: 2, wait: '@payment' }) + t.tr(X, 104, 500, 0, ST('open'), { on: 2, off: '4@changed', now: ['3@lost'], wait: '@open' }, '') + t.tr(X, 104, 500, 0, ST('paid'), { on: 4, now: ['4@changed'], wait: '@changed' }, 'ok');
    s += t.cell(80, 262, 558, 56, 'Do nothing: the news gets lost', { on: 3, now: ['3@nothing'], wait: '@wrong' }, 'bad');
    s += t.ter(80, 344, 1120, 3, 'Max’s SQL console', [['INSERT INTO payments AS p VALUES (77, \'paid\', 450)', { on: 4, now: [], wait: '@writes' }], [t.green('ON CONFLICT (uid) DO UPDATE') + ' SET status = EXCLUDED.status;', { on: 4, now: ['4@conflict'], wait: '@conflict' }], [' INSERT 0 1', { on: 4, now: [], wait: '@changed' }]], { on: 4, wait: 0 });
    s += t.cell(80, 528, 360, 58, 'new: insert', { on: 4, now: ['4@inserted'], wait: '@new' }, '') + t.cell(460, 528, 360, 58, 'known: update', { on: 4, now: ['4@known'], wait: '@known' }, '') + t.cell(840, 528, 360, 58, 'the name: upsert', { on: 5, now: ['5@upsert'], wait: '@upsert' }, 'blue');
    return { s: s, dy: 2 };
  };

  S[15] = function () {
    var s = '', X = 700;
    s += t.tx(80, 128, 'In the wrong order', { on: 1, now: ['1@order'], wait: '@wrong' }, R) + t.msg(80, 148, 'paid', { on: 1, now: [], wait: '@paid' }, '', 250) + t.arrow('M342,177 H376', 376, 177, 'r', { on: 1, wait: '@late' }) + t.msg(388, 148, 'open, late', { on: 1, now: ['1@late'], wait: '@late' }, 'bad', 250);
    s += t.tab(X, 104, 500, 'payments', PAY, 1, { on: 1, wait: 0 }) + t.tr(X, 104, 500, 0, ST('paid'), { on: 1, off: '2@back', now: [], wait: '@paid' }, 'ok') + t.tr(X, 104, 500, 0, ST('open'), { on: 2, off: 3, now: ['2@unpaid'], wait: '@back' }, 'bad') + t.tr(X, 104, 500, 0, ST('paid'), { on: 3, off: '4@stays', now: [], wait: 0 }, '') + t.tx(X, 300, 'Again, from paid', { on: 3, now: [], wait: 0 }, { c: 'k' }) + t.tr(X, 104, 500, 0, ST('paid'), { on: 4, now: ['4@stays'], wait: '@stays' }, 'ok');
    s += t.cell(80, 262, 558, 56, 'A simple update turns it back', { on: 2, now: ['2@simple'], wait: '@simple' }, 'bad');
    s += t.ter(80, 344, 1120, 4, 'Max’s SQL console', [['INSERT INTO payments AS p VALUES (77, \'open\', 450)', { on: 3, now: [], wait: 200 }], ['ON CONFLICT (uid) DO UPDATE SET status = EXCLUDED.status', { on: 3, now: ['3@update'], wait: '@update' }], [t.green('WHERE p.status = \'open\';'), { on: 3, now: ['3@condition', '3@status'], wait: '@condition' }], [' ' + t.green('INSERT 0 0'), { on: 4, now: ['4@zero'], wait: '@zero' }]], { on: 3, wait: 0 });
    s += t.cell(80, 556, 1120, 52, 'The payment stays paid', { on: 4, now: ['4@paid'], wait: '@stays' }, 'ok');
    return { s: s, dy: -4 };
  };
})();
