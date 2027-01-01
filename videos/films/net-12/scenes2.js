/* Steps 10 to 16: the open connection, the quiet night, half past five, a night of seven seconds, a safe second try, a number for each purchase, the pool is first. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED, LG = '#2F7D55';

  // the ticket program with its pool
  var pool = function (x, y, o, dead) { return part(t.hl(x, y, 380, 150) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="380" height="150" rx="14"/>' + k.known('service', x + 36, y + 36, 42) + text(x + 68, y + 45, 'Ticket program', B) + '<rect x="' + (x + 20) + '" y="' + (y + 72) + '" width="340" height="60" rx="10" fill="#EAF1FC" stroke="#8FA9D6" stroke-width="1.6" stroke-dasharray="6 5"/>' + k.known('connection-pool', x + 52, y + 102, 38) + text(x + 80, y + 110, 'Pool'), KP(o)); };
  S[10] = function () {
    var s = '', tk = function (x, n, on, w, off) { return t.cell(x, 340, 200, 56, 'ticket ' + n, { on: on, off: off, now: [], wait: w }, 'blue'); };
    s += pool(80, 130, { on: 1, now: ['2@box', '4@pool'], wait: 0 }) + t.sign('load-balancer', 1110, 200, 84, 'Balancer', { on: 1, now: [], wait: '@connection' });
    s += t.line('M446,232 H1040', { on: 2, wait: '@one' }, '#5C8A67', 7) + t.lamp(420, 232, LG, { on: 2, wait: '@one' }) + t.tx(740, 214, 'one open connection', { on: 2, now: ['4@connection'], wait: '@one' }, Object.assign({ a: 'middle' }, G));
    s += tk(80, 1, 2, '@ticket') + t.cell(300, 340, 420, 56, 'takes it, uses it, gives it back', { on: 2, now: ['2@takes'], wait: '@takes' }, '') + tk(740, 2, 2, '@gives') + t.cell(960, 340, 240, 56, 'the same one', { on: 2, now: [], wait: '@back' }, 'ok');
    s += t.duo(80, 440, 540, 'Connection pool', 'It saves the hello at the start', { on: 4 - 1, now: ['3@pool'], wait: '@pool' }, GREEN, { on: 3, wait: '@saves' }) + t.duo(660, 440, 540, 'The pool believes: it is good', 'Nobody checks it', { on: 4, now: ['4@believes'], wait: '@believes' }, RED, { on: 4, wait: '@good' });
    return { s: s, dy: 14 };
  };

  // step 11: from 01:00 to 05:30. 16,200 s = 900 points, 350 s = 19.4
  S[11] = function () {
    var s = '', X = 290, w = 900, z = w / 16200, Y = 176;
    s += t.tx(X, Y - 36, '01:00', { on: 1, now: ['1@one'], wait: '@one' }, B) + t.tx(X + w, Y - 36, '05:30', { on: 1, now: [], wait: '@half' }, Object.assign({ a: 'end' }, B)) + t.line('M' + X + ',' + (Y - 20) + ' H' + (X + w), { on: 1, wait: '@one' });
    s += t.tx(X + 92, Y - 36, 'last ticket', { on: 1, now: [], wait: '@last' }, { c: 'k' });
    s += t.cell(X, Y, w, 52, '16,200 seconds with no ticket', { on: 2, now: ['2@seconds'], wait: '@sixteen' }, 'q');
    s += part(k.known('load-balancer', 104, 296, 46) + text(136, 305, 'Balancer', B), KP({ on: 3, now: ['3@balancer'], wait: '@balancer' })) + t.cell(X, 268, 350 * z, 56, '', { on: 4, now: [], wait: '@rule' }, 'ok') + t.cell(X + 350 * z + 4, 268, w - 350 * z - 4, 56, 'forgotten: dead', { on: 5, now: ['5@dead'], wait: '@dead' }, 'bad');
    s += t.tx(X + 350 * z + 10, 352, '350 s: the idle timeout', { on: 4, now: ['4@three', '5@idle'], wait: '@three' }, R);
    s += part(k.known('connection-pool', 104, 412, 46) + text(136, 421, 'Pool', B), KP({ on: 6, now: ['6@pool'], wait: '@not' })) + t.cell(X, 384, w, 56, 'open', { on: 6, now: ['6@lamp'], wait: '@pool' }, 'ok') + t.lamp(X + 34, 412, LG, { on: 6, wait: '@lamp' });
    s += t.duo(80, 500, 540, 'Each connection costs memory', 'The balancer must remember each one', { on: 3, now: ['3@memory'], wait: '@remember' }, NAVY, { on: 3, wait: '@connection' }) + t.duo(660, 500, 540, 'The balancer does not tell the app', 'The pool still has a green lamp', { on: 6, now: ['6@tell'], wait: '@tell' }, RED, { on: 6, wait: '@green' });
    return { s: s, dy: 2 };
  };

  // step 12: the first ticket of the morning
  S[12] = function () {
    var s = '', YA = 170, YB = 350, YM = 232;
    s += pool(80, 130, { on: 1, now: ['1@pool', '5@pool'], wait: 0 }) + t.lamp(420, 232, LG, { on: 1, off: '3@reset', wait: 0 }) + t.lamp(420, 232, '#B4553F', { on: 3, off: '5@new', wait: '@reset' }) + t.lamp(420, 232, LG, { on: 5, wait: '@new' }) + t.tx(398, 240, 'new', { on: 5, now: [], wait: '@new' }, Object.assign({ a: 'end' }, G)) + t.sign('load-balancer', 760, YM, 84, 'Balancer', { on: 1, now: ['2@balancer'], wait: 0 }) + t.sign('rack', 1120, YA, 72, 'ticket-a', { on: 1, now: [], wait: 0 }) + t.sign('rack', 1120, YB, 72, 'ticket-b', { on: 1, now: [], wait: 0 });
    s += t.arrow('M474,214 H690', 690, 214, 'r', { on: 1, wait: '@gives' }) + t.cell(520, 156, 130, 44, 'ticket', { on: 1, now: ['1@customer'], wait: '@customer' }, 'blue') + t.cell(820, 156, 60, 52, '?', { on: 2, off: 5, now: ['2@not'], wait: '@not' }, 'bad');
    s += t.arrow('M690,256 H474', 474, 256, 'l', { on: 3, off: 5, wait: '@reset' }, '#B4553F') + t.cell(520, 270, 130, 44, 'reset', { on: 3, off: 5, now: ['3@reset'], wait: '@reset' }, 'bad');
    s += t.arrow('M690,256 H474', 474, 256, 'l', { on: 5, wait: '@works' }, '#5C8A67') + t.arrow('M826,' + YM + ' H940 V' + YA + ' H1056', 1056, YA, 'r', { on: 5, wait: '@new' }, '#5C8A67') + t.cell(520, 270, 130, 44, '200', { on: 5, now: ['5@works'], wait: '@works' }, 'ok');
    s += t.duo(80, 452, 360, '05:30, first ticket', 'It takes the old one', { on: 1, now: ['3@ticket'], wait: '@first' }, RED, { on: 1, wait: '@its' }) + part(k.xmark(440, 452), { on: 3, cls: 'keep', wait: '@fails' }) + t.duo(460, 452, 360, 'The logs of both servers', 'Clean: no request came', { on: 4, now: ['4@logs'], wait: '@server' }, NAVY, { on: 4, wait: '@clean' }) + t.duo(840, 452, 360, 'The second try', 'A new connection: it works', { on: 5, now: ['5@again'], wait: '@presses' }, GREEN, { on: 5, wait: '@new' }, G);
    return { s: s, dy: 4 };
  };

  // step 13: the night of 7 seconds
  S[13] = function () {
    var s = '', P = ['02:57:39  t= 0.0 s  POST  ', '02:57:41  t= 2.0 s  POST  ', '02:57:48  t= 9.0 s  POST  '], X = 200, z = 100;
    s += t.cell(80, 120, 1120, 56, 'A real night: 16,200 seconds', { on: 1, off: 3, now: ['1@night'], wait: '@full' }, 'q') + t.cell(80, 196, 16, 56, '', { on: 1, off: 3, now: ['1@short'], wait: '@makes' }, 'ok') + t.tx(112, 232, '7 seconds: the night of the test', { on: 1, off: 3, now: [], wait: '@makes' }, G);
    s += t.ter(80, 104, 1120, 4, 'The ticket program', [['$ java $D/Caller.java $U POST 0,2,9', { on: 3, now: ['3@sends'], wait: '@sends' }, 0, 0, 's13a', L(3, '@sends', 0), 40], [P[0] + t.green('200') + '  ticket-a', { on: 4, now: ['4@two'], wait: '@first' }], [P[1] + t.green('200') + '  ticket-a', { on: 4, now: ['4@two'], wait: '@two' }], [P[2] + t.red('failed: ... Connection reset'), { on: 4, now: ['4@reset'], wait: '@third' }]], { on: 3, wait: 0 });
    s += t.ter(80, 300, 1120, 3, 'The balancer', [['02:57:38  lb: L4 on :8080 ..., idle timeout ' + t.red('5 s'), { on: 2, now: ['2@five'], wait: '@balancer' }], ['02:57:46  lb: connection 1: idle for 5 s, ' + t.red('forgotten') + ' (backend side closed, client not told)', { on: 5, now: ['5@forgets'], wait: '@forgets' }], ['02:57:48  lb: connection 1: data after the idle timeout, ' + t.red('sending a reset'), { on: 5, now: ['5@sends'], wait: '@sends' }]], { on: 2, wait: 0 });
    s += t.duo(80, 490, 540, 'The short night', 'Seven quiet seconds, and the limit is five', { on: 4, now: ['4@seven'], wait: '@seven' }, RED, { on: 4, wait: '@quiet' }) + t.duo(660, 490, 540, 'The fault comes at each try', 'Now Emma can test a cure', { on: 6, now: ['6@fault'], wait: '@fault' }, GREEN, { on: 6, wait: '@test' }, G);
    return k.typed({ s: s, dy: 2, go: {} }, 6);
  };

  // step 14: two requests, two times each
  S[14] = function () {
    var s = '', col = function (x, on, head, kind, rows, res, now) { return part(t.hl(x, 250, 540, 250) + '<rect class="sheet" x="' + x + '" y="250" width="540" height="250" rx="14"/>' + text(x + 24, 292, head, B), KP({ on: on, now: now, wait: 0 })) + rows.map(function (r, i) { return t.cell(x + 24, 316 + i * 58, 250, 48, r, { on: on, now: [], wait: i ? '@times' : 400 }, 'blue'); }).join('') + t.arrow('M' + (x + 286) + ',369 H' + (x + 322), x + 322, 369, 'r', { on: on, wait: '@times' }) + t.cell(x + 334, 338, 182, 62, res[0], { on: on, now: [], wait: res[1] }, kind) + t.tx(x + 24, 470, res[2], { on: on, wait: res[3] }, kind === 'ok' ? G : R); };
    s += t.cell(80, 112, 300, 56, 'A ticket failed', { on: 1, now: ['1@fails'], wait: '@fails' }, 'bad') + t.arrow('M392,140 H468', 468, 140, 'r', { on: 1, wait: '@sends' }) + t.cell(480, 112, 300, 56, 'Send it again', { on: 1, now: ['1@again'], wait: '@sends' }, 'blue') + t.cell(820, 112, 380, 56, 'Did the first one arrive?', { on: 2, now: ['2@know'], wait: '@know' }, 'bad');
    s += col(80, 3, '“Set the seat to 14”', 'ok', ['seat = 14', 'seat = 14'], ['seat 14', '@seat', 'Safe: the same result', '@safe'], ['3@set']) + col(660, 4, '“Sell one ticket”', 'bad', ['sell 1', 'sell 1'], ['2 tickets', '@pays', 'The customer pays two times', '@pays'], ['4@sell']);
    s += part(label(640, 556, 'Idempotent: two times has the same effect as one time'), { on: 5, now: ['5@idempotent'], wait: '@idempotent' }) + t.tx(80, 226, 'Is a second try safe?', { on: 2, now: [], wait: '@far' }, B);
    return { s: s, dy: 6 };
  };

  // step 15: purchase 7001
  S[15] = function () {
    var s = '', y = 176;
    s += t.sign('service', 150, y + 26, 80, 'App', { on: 1, now: ['1@app'], wait: 0 }) + t.sign('rack', 700, y, 72, 'ticket-a', { on: 1, now: [], wait: 0 }) + t.sign('rack', 700, 384, 72, 'ticket-b', { on: 1, now: [], wait: 0 });
    s += part(t.hl(860, 130, 340, 330) + '<rect class="sheet" x="860" y="130" width="340" height="330" rx="14"/>' + k.known('table', 898, 168, 44) + text(930, 177, 'One list for both', B) + text(890, 232, 'Purchase', { c: 'k' }) + text(1060, 232, 'Ticket', { c: 'k' }), KP({ on: 2, now: ['2@list'], wait: '@list' })) + t.cell(884, 250, 150, 52, '7001', { on: 2, now: ['2@writes', '4@number'], wait: '@writes' }, 'blue') + t.cell(1046, 250, 130, 52, '4711', { on: 2, now: ['2@ticket', '4@same'], wait: '@ticket' }, 'ok');
    s += t.cell(270, y - 54, 220, 46, 'purchase 7001', { on: 1, now: ['1@number'], wait: '@number' }, 'blue') + t.arrow('M214,' + y + ' H636', 636, y, 'r', { on: 1, wait: '@number' });
    s += t.arrow('M636,' + (y + 36) + ' H470', 470, y + 36, 'l', { on: 3, wait: '@answer' }, '#B4553F') + part(k.xmark(446, y + 36), { on: 3, cls: 'keep', wait: '@lost' }) + t.tx(284, y + 44, 'answer lost', { on: 3, now: ['3@lost'], wait: '@lost' }, R);
    s += t.arrow('M150,' + (y + 116) + ' V372 H636', 636, 372, 'r', { on: 3, wait: '@sends' }) + t.cell(270, 318, 220, 46, 'purchase 7001', { on: 3, now: ['3@same'], wait: '@same' }, 'blue') + t.arrow('M636,410 H214', 214, 410, 'l', { on: 4, wait: '@gives' }, '#5C8A67') + t.cell(270, 422, 220, 46, 'ticket 4711', { on: 4, now: ['4@ticket'], wait: '@ticket' }, 'ok');
    s += t.duo(80, 516, 540, 'Paid one time', 'A second try is safe now', { on: 5, now: ['5@safe'], wait: '@now' }, GREEN, { on: 5, wait: '@safe' }, G) + t.duo(660, 516, 540, 'But the error still comes each morning', 'Better: no error at all', { on: 5, now: ['5@error'], wait: '@but' }, NAVY, { on: 5, wait: '@not' });
    return { s: s, dy: 0 };
  };

  // step 16: who is first? 30 s = 720 points above, 5 s = 720 below
  S[16] = function () {
    var s = '', X = 300, bar = function (y, name, ic, w, tx, kind, on, now, wt) { return part(k.known(ic, 104, y + 24, 40) + text(134, y + 32, name, B), KP({ on: on, now: [], wait: wt })) + t.cell(X, y, w, 48, tx, { on: on, now: now, wait: wt }, kind); };
    s += bar(104, 'Pool', 'connection-pool', 720, '30 s', 'bad', 1, ['1@pool', '2@thirty'], '@pool') + bar(160, 'Balancer', 'load-balancer', 120, '5 s', '', 2, ['2@five'], '@balancer') + t.tx(440, 192, 'the balancer is first, and the pool does not know', { on: 3, now: [], wait: '@first' }, R);
    s += bar(236, 'Pool', 'connection-pool', 96, '4 s', 'ok', 4, ['4@four'], '@four') + bar(292, 'Balancer', 'load-balancer', 120, '5 s', '', 4, [], '@four') + t.tx(440, 268, 'the pool is first', { on: 4, now: [], wait: '@never' }, G);
    s += t.ter(80, 362, 1120, 3, 'The ticket program, with a pool of 4 seconds', [['02:58:00  t= 0.0 s  POST  ' + t.green('200') + '  ticket-a', { on: 5, now: [], wait: 0 }], ['02:58:02  t= 2.0 s  POST  ' + t.green('200') + '  ticket-a', { on: 5, now: [], wait: 150 }], ['02:58:09  t= 9.0 s  POST  ' + t.green('200') + '  ticket-b', { on: 5, now: ['5@third'], wait: '@third' }]], { on: 4, wait: '@after' });
    s += t.duo(80, 536, 540, 'Cityline: the balancer waits 350 s', 'So the pool gets 300 s', { on: 6, now: ['6@balancer'], wait: '@balancer' }, NAVY, { on: 6, wait: '@pool' }, G) + t.duo(660, 536, 540, 'No reset', 'A new connection after a quiet time', { on: 5, now: ['5@no'], wait: '@no' }, GREEN, { on: 5, wait: '@no' });
    return { s: s, dy: -4 };
  };
})();
