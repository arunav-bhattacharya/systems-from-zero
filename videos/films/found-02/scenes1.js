/* Steps 2 to 10: the green screen, ten pizzas, the family in the middle, request and response, work and wait, the queue, how busy, the wait explodes, why. */
(function () {
  var k = KIT, S = k.S, t = k.tf, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 2: the message, the dashboard, the log
  S[2] = function () {
    var s = '', X = 300, w = 900;
    s += W.who('Helen', 176, 290, 1.6, { on: 0, now: ['1@helen', '5@she'] });
    s += part(t.hl(X, 104, w, 84) + '<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="84" rx="14"/>' + k.known('cost', X + 46, 146, 50) + text(X + 86, 139, 'Fernpay', B) + text(X + 86, 169, 'People pay with this app in the shop', { c: 'k' }), KP({ on: 1, off: '2@message', now: ['1@fernpay'], wait: '@fernpay' }));
    s += part(t.hl(X, 104, w, 84) + '<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="84" rx="14"/>' + k.known('message', X + 46, 146, 50) + text(X + 86, 139, 'Message from the shop', B) + text(X + 86, 169, 'A customer had to wait eight seconds for a payment', { c: 'k' }), KP({ on: 2, now: ['2@message'], wait: '@message' }));
    s += W.win(X, 208, w, 150, 'The payments of today', 'dashboard', { on: 3, now: ['3@dashboard', '4@number'], wait: '@dashboard' });
    s += t.tx(X + 28, 308, 'Average time of a payment', { on: 4, now: [], wait: '@average' }) + part('<text x="' + (X + w - 70) + '" y="322" text-anchor="end" style="font-size:52px;font-weight:700;fill:#1F5F40">209 ms</text>' + k.tick(X + w - 42, 304), KP({ on: 4, now: ['4@green', '7@green'], wait: '@number' }));
    s += t.ter(X, 378, w, 2, 'Helen’s terminal', [['$ grep pay-042 payments.log', { on: 5, now: [], wait: '@searches' }, 0, 0, 's2a', L(5, '@searches', 0), 46], ['pay-042 work=50 wait=7950 ' + t.red('ms=8000'), { on: 6, now: ['6@eight'], wait: '@eight' }]], { on: 5, wait: '@searches' });
    s += t.duo(X, 520, 430, '8,000 ms = 8 seconds', '1 ms is a thousandth of a second', { on: 6, now: ['6@millisecond'], wait: '@millisecond' }, NAVY);
    s += t.duo(X + 450, 520, 450, 'The green number is not wrong', 'But it does not show Sarah', { on: 7, now: ['7@wrong'], wait: '@green' }, GREEN, { on: 7, wait: '@but' }, R);
    return k.typed({ s: s, dy: 0, go: {} }, 7);
  };

  var DO = function (x, y, s, o) { return part('<rect class="sheet" x="' + (x - 43) + '" y="' + y + '" width="86" height="44" rx="9"/><text x="' + x + '" y="' + (y + 30.5) + '" text-anchor="middle" style="font-size:24px;font-weight:650">' + s + '</text>', KP(o)); };
  // step 3: ten deliveries in the order of the evening. The slow one is house 6
  S[3] = function () {
    var s = '', y = 500;
    s += part(k.halo(236, 240, 100, 46) + k.draw('PizzaShop', 236, 270, .72, {}), KP({ on: 1, now: ['1@pizza'], wait: 0 })) + part(label(236, 366, 'The pizza shop'), { on: 1, now: ['4@shop', '6@shop'], wait: 0 });
    t.HX.forEach(function (x, i) { var bad = i === 5; s += t.house(x, y, { on: 1, now: bad ? ['3@family', '6@family'] : [], wait: L(1, '@ten', -100) + i * 90 }, '') + (bad ? part('<g class="own"><path d="M' + (x - 43) + ',' + (y - 48) + ' L' + x + ',' + (y - 92) + ' L' + (x + 43) + ',' + (y - 48) + ' Z" fill="#B0684F" stroke="#B0684F" stroke-width="3" stroke-linejoin="round"/></g>', { on: 3, cls: 'keep', wait: '@family' }) : ''); s += t.min(x, y + 12, bad ? '120' : '20', { on: bad ? 3 : 2, now: bad ? [] : ['2@nine'], wait: bad ? '@two' : L(2, '@twenty', -200) + i * 60 }, bad ? 'bad' : ''); });
    s += t.tx(80, 592, 'Minutes until the pizza is there', { on: 2, wait: '@wait' }, { c: 'k' });
    s += t.duo(440, 104, 760, '9 x 20 + 120 = 300 minutes', '300 / 10 = 30 minutes', { on: 4, now: ['4@adds'], wait: '@adds' }, NAVY, { on: 4, wait: '@divides' });
    s += t.cell(950, 126, 220, 52, 'Average: 30', { on: 4, now: ['4@average', '5@average', '6@average'], wait: '@average' }, 'ok');
    s += t.duo(440, 226, 370, 'Nobody waited 30 minutes', 'It is the time of nobody', { on: 5, now: ['5@nobody'], wait: '@no' }, RED, { on: 5, wait: '@nobody' });
    s += t.duo(830, 226, 370, 'Is the shop too slow?', 'Average: no. One family: yes', { on: 6, now: ['6@slow'], wait: '@slow' }, NAVY, { on: 6, wait: '@average' });
    return { s: s, dy: 2 };
  };

  // step 4: the same families in a row
  S[4] = function () {
    var s = '', y = 424;
    t.HX.forEach(function (x, i) { var bad = i === 9; s += t.house(x, y, { on: 1, now: i === 4 ? ['2@family'] : bad ? ['3@last'] : [], wait: i * 100 }, bad ? 'bad' : '') + t.min(x, y + 12, bad ? '120' : '20', { on: 1, wait: 200 + i * 100 }, bad ? 'bad' : ''); });
    s += t.arrow('M96,520 H1184', 1184, 520, 'r', { on: 1, wait: '@shortest' }) + t.tx(96, 556, 'the shortest wait', { on: 1, wait: '@shortest' }, { c: 'k' }) + t.tx(1184, 556, 'the longest', { on: 1, wait: '@longest' }, { a: 'end', c: 'k' });
    s += t.line('M584,246 V318', { on: 2, wait: '@middle' }, '#5F7FB8', 3) + t.duo(424, 140, 320, 'In the middle: 20', 'A normal evening', { on: 2, now: ['2@middle', '4@two'], wait: '@middle' }, NAVY, { on: 2, wait: '@normal' });
    s += t.line('M1144,246 V318', { on: 3, wait: '@last' }, RED, 3) + t.duo(900, 140, 300, 'The last: 120', 'A bad evening', { on: 3, now: ['3@bad', '4@two'], wait: '@last' }, RED, { on: 3, wait: '@bad' });
    s += part(label(640, 612, 'For the payments: one number from the middle, one from the slow end'), { on: 4, now: ['4@payments'], wait: '@payments' });
    return { s: s, dy: 4 };
  };

  // step 5: the request, the response, the time between them
  S[5] = function () {
    var s = '', X1 = 330, X2 = 930;
    s += W.who('cu16', 190, 260, 1.5, { on: 1, now: ['1@sarah'], wait: 0 }, { who: 'cu16' }, 'Sarah') + t.sign('rack', 1060, 232, 110, 'Server', { on: 3, now: ['3@server'], wait: '@computer' });
    s += t.cell(X1 - 20, 112, 180, 48, 'Pay', { on: 1, off: 2, now: ['1@pay'], wait: '@presses' }, 'blue');
    s += t.arrow('M' + X1 + ',206 H' + X2, X2, 206, 'r', { on: 2, wait: '@sends' }) + t.cell(430, 138, 400, 48, 'Please take $23.00', { on: 2, now: ['2@question', '3@question'], wait: '@please' }, 'blue') + t.tx(630, 240, 'request', { on: 3, now: [], wait: '@request' }, { a: 'middle', s: 'font-weight:650' });
    s += t.arrow('M' + X2 + ',326 H' + X1, X1, 326, 'l', { on: 4, wait: '@answer' }, '#5C8A67') + t.cell(530, 342, 200, 48, 'Paid', { on: 4, now: ['4@answer'], wait: '@paid' }, 'ok') + t.tx(630, 312, 'response', { on: 4, now: [], wait: '@response' }, { a: 'middle', s: 'font-weight:650' });
    // the time line
    s += part(k.known('clock', 130, 482, 50) + text(170, 491, 'Time', B), KP({ on: 5, now: [], wait: '@time' })) + t.line('M260,444 V520 M1180,444 V520', { on: 5, wait: '@between' }, NAVY, 3) + t.cell(260, 458, 920, 48, 'Response time', { on: 5, now: ['5@response'], wait: '@response' }, 'blue') + t.tx(260, 552, 'she presses pay', { on: 5, wait: '@between' }, { a: 'middle', c: 'k' }) + t.tx(1200, 552, 'she sees the answer', { on: 5, wait: '@between' }, { a: 'end', c: 'k' });
    s += part(label(720, 610, 'This is what Sarah feels'), { on: 5, now: ['5@sarah'], wait: '@feels' });
    return { s: s, dy: 4 };
  };

  // step 6: 8,000 ms on a true scale. 50 ms are 7 of the 1,120 points
  S[6] = function () {
    var s = '', y = 290;
    s += t.ter(80, 104, 1120, 1, 'The log', [['pay-042 ' + t.green('work=50') + ' ' + t.red('wait=7950') + ' ms=8000', { on: 1, now: ['1@work', '4@eight'], wait: 0 }]], { on: 1, wait: 0 });
    s += t.cell(80, y, 1120, 64, '', { on: 1, now: [], wait: '@eight' }, '') + t.tx(1200, y - 16, 'eight seconds', { on: 1, wait: '@eight' }, { a: 'end', c: 'k' });
    s += t.cell(88, y, 1112, 64, 'Wait: 7,950 ms', { on: 3, now: ['3@waited', '4@wait'], wait: '@waited' }, 'bad');
    s += part('<rect x="80" y="' + y + '" width="8" height="64" rx="2" fill="#2F7D55"/>', { on: 2, cls: 'keep', wait: '@fifty' }) + t.cell(80, y - 60, 190, 46, 'Work: 50 ms', { on: 2, now: ['2@work', '5@work'], wait: '@fifty' }, 'ok');
    s += part(label(0, 420, 'Nobody works on it', null, { left: 400 }), { on: 3, now: ['3@nobody'], wait: '@nobody' }) + part(text(1200, 428, '8,000 − 50 = 7,950', { a: 'end', s: 'font-weight:650' }), KP({ on: 4, now: ['4@less'], wait: '@less' }));
    s += t.duo(80, 480, 540, 'Only the work: 50 ms', 'This looks quick', { on: 5, now: ['5@work'], wait: '@only' }, GREEN, { on: 5, wait: '@fifty' }) + t.duo(660, 480, 540, 'Work and wait: 8,000 ms', 'This is what Sarah sees', { on: 5, now: ['5@sarah'], wait: '@sarah' }, RED, { on: 5, wait: '@eight' });
    return { s: s, dy: 8 };
  };

  // step 7: three payments, one worker, a line of time in ms
  S[7] = function () {
    var s = '', X0 = 420, P = 230, y = function (i) { return 262 + i * 62; }, N = ['A', 'B', 'C'];
    s += k.duoI('thread', 80, 104, 540, 'The worker', 'It does one thing at a time', { on: 1, now: ['1@worker', '2@worker'], wait: '@worker' }, 0, { on: 1, wait: '@one' }) + t.duo(660, 104, 540, 'Each payment: 10 ms of work', 'A small example', { on: 3, now: ['3@each'], wait: '@each' }, NAVY, { on: 3, wait: '@example' });
    N.forEach(function (n, i) {
      var o = { on: 4, off: 7, wait: L(4, '@three', -100) + i * 160 };
      s += part(t.hl(80, y(i), 320, 48) + t.box(80, y(i), 320, 48, 'blue') + text(104, y(i) + 32, 'Payment ' + n, B), KP(Object.assign({ now: ['4@payments'] }, o)));
      if (i) s += t.cell(X0, y(i), P * i, 48, 'waits', { on: 5, off: 7, now: ['6@row'], wait: ['', '@second', '@third'][i] }, 'bad');
      s += t.cell(X0 + P * i, y(i), P, 48, 'work', { on: 5, off: 7, now: [], wait: ['@first', '@twenty', '@thirty'][i] }, 'ok');
    });
    s += t.line('M' + X0 + ',450 H' + (X0 + 3 * P + 20), { on: 5, off: 7, wait: '@first' }) + [0, 10, 20, 30].map(function (v, i) { return t.line('M' + (X0 + i * P) + ',444 v12', { on: 5, off: 7, wait: '@first' }) + t.tx(X0 + i * P, 484, v + (i ? ' ms' : ''), { on: 5, off: 7, now: [], wait: ['@first', '@ten', '@twenty', '@thirty'][i] }, { a: 'middle', s: 'font-weight:650' }); }).join('');
    s += part(label(0, 231, 'The queue', null, { left: 80 }), { on: 6, now: ['6@queue'], wait: '@queue' });
    // the queue of Sarah
    s += t.cell(80, 300, 930, 76, 'A long report for the shop: about 8 seconds', { on: 7, now: ['7@report'], wait: '@report' }, 'q') + t.cell(1024, 300, 176, 76, 'Sarah', { on: 7, now: ['7@sarah'], wait: '@sarah' }, 'bad') + t.tx(80, 412, 'the worker is busy with this', { on: 7, wait: '@front' }, { c: 'k' }) + t.tx(1024, 412, 'she waits', { on: 7, wait: '@front' }, { c: 'k' });
    return { s: s, dy: 2 };
  };

  // one second as 100 places of 10 ms: 4 rows of 25. which: a list of the places that are busy
  var half = [], ninety = [], i; for (i = 0; i < 100; i++) { if ((i * 37) % 100 < 50) half.push(i); if ((i * 37) % 100 < 90) ninety.push(i); }
  S[8] = function () {
    var s = '', X = 80, Y = 220, c = 42.5, place = function (i) { return [X + (i % 25) * 44.9, Y + Math.floor(i / 25) * 44]; };
    s += t.duo(80, 104, 540, 'How long is the queue?', 'It depends on how busy the worker is', { on: 1, now: ['1@queue'], wait: '@long' }, NAVY, { on: 1, wait: '@depends' }) + t.duo(660, 104, 540, '50 payments each second', '10 ms of work for each, on average', { on: 2, off: '5@ninety', now: ['2@fifty'], wait: '@fifty' }, NAVY, { on: 2, off: '5@ninety', wait: '@ten' }) + t.duo(660, 104, 540, '90 payments each second', '10 ms of work for each, on average', { on: 5, now: ['5@ninety'], wait: '@ninety' }, NAVY);
    for (var i = 0; i < 100; i++) { var q = place(i); s += part(t.box(q[0], q[1], 41, 40, '', 6), { on: 2, cls: 'keep', wait: '@second' }); }
    half.forEach(function (i, n) { var q = place(i); s += part(t.box(q[0], q[1], 41, 40, 'blue', 6), { on: 2, cls: 'keep', wait: L(2, '@work', 0) + n * 14 }); });
    ninety.forEach(function (i, n) { if (half.indexOf(i) < 0) { var q = place(i); s += part(t.box(q[0], q[1], 41, 40, 'blue', 6), { on: 5, cls: 'keep', wait: L(5, '@ninety', 0) + n * 9 }); } });
    s += t.tx(80, 428, 'One second = 100 places of 10 ms', { on: 2, wait: '@second' }, { c: 'k' }) + t.tx(1200, 428, 'blue = the worker works', { on: 2, wait: '@work' }, { a: 'end', c: 'k' });
    s += t.duo(80, 460, 540, '50 x 10 ms = 500 ms of work', 'In one second of 1,000 ms', { on: 3, off: '5@ninety', now: ['3@five'], wait: '@fifty' }, NAVY, { on: 3, off: '5@ninety', wait: '@one' }) + t.duo(80, 460, 540, '90 x 10 ms = 900 ms of work', 'In one second of 1,000 ms', { on: 5, now: [], wait: '@payments' }, NAVY);
    s += t.duo(660, 460, 540, 'Busy: 50%', 'This number is the utilization', { on: 4, off: '5@percent', now: ['4@fifty', '4@utilization'], wait: '@half' }, GREEN, { on: 4, off: '5@percent', wait: '@utilization' }) + t.duo(660, 460, 540, 'Busy: 90%', 'Only 10 of 100 places are free', { on: 5, now: ['5@percent'], wait: '@percent' }, NAVY, { on: 5, wait: '@free' });
    s += part(label(0, 606, 'It sounds good. Is it?', null, { left: 660 }), { on: 5, now: [], wait: '@good' });
    return { s: s, dy: 2 };
  };

  // step 9: the real output, and three bars on one scale: 903 ms = 860 points, and 10 ms = 9.5 points
  S[9] = function () {
    var s = '', dim = function (x) { return '<tspan fill="#8290A8">' + x + '</tspan>'; }, z = .952, y = function (i) { return 400 + i * 58; }, D = [[50, 20, 3, '@fifty', '@twenty'], [90, 99, 4, '@ninety', '@ninety#2'], [99, 903, 5, '@ninety', '@nine']];
    s += t.ter(80, 104, 1120, 7, 'Helen’s terminal', [
      ['$ ./gradlew :sim:demo -Pmain=sfz.found.l02.demo.QueueDemoKt --console=plain -q', { on: 1, now: [], wait: '@program' }, 0, 0, 's9a', L(1, '@program', 0), 22],
      ['one worker, mean service time 10 ms, 1,000,000 requests per row', { on: 2, now: ['2@ten'], wait: '@work' }], ['busy   ' + dim('formula S/(1-p)') + '   measured mean   ' + dim('measured p99   in system   rate x mean'), { on: 2, wait: '@average' }],
      [' 50%           ' + dim('20 ms') + '           ' + t.green('20 ms') + dim('           92 ms         1.0           1.0'), { on: 3, now: [], wait: '@fifty' }], [' 90%          ' + dim('100 ms') + '           ' + t.green('99 ms') + dim('          442 ms         9.1           8.9'), { on: 4, now: [], wait: '@ninety' }], [' 99%         ' + dim('1000 ms') + '          ' + t.red('903 ms') + dim('         3880 ms        89.3          89.4'), { on: 5, now: [], wait: '@ninety' }], [dim('... two more rows'), { on: 5, now: [], wait: '@nine' }]], { on: 1, wait: 0 }, 28);
    s += part(label(1120, 424, 'measured mean = the average', null, { right: 1200 }), { on: 2, now: ['2@average'], wait: '@average' });
    D.forEach(function (d, i) {
      s += t.tx(80, y(i) + 32, 'Busy ' + d[0] + '%', { on: d[2], now: [], wait: d[3] }, B);
      s += t.cell(230, y(i), d[1] * z, 46, '', { on: d[2], now: i === 2 ? ['6@rest'] : [], wait: d[4] }, 'bad') + part('<rect x="230" y="' + y(i) + '" width="9.5" height="46" rx="2" fill="#2F7D55"/>', { on: d[2], cls: 'keep', wait: d[4] });
      s += t.tx(230 + d[1] * z + 14, y(i) + 32, d[1] + ' ms', { on: d[2], now: [d[2] + d[4]], wait: d[4] }, i === 2 ? R : B);
    });
    s += part('<rect x="230" y="588" width="9.5" height="34" rx="2" fill="#2F7D55"/>' + text(252, 614, '10 ms of work: the same in each row', G), KP({ on: 6, now: ['6@work'], wait: '@work' })) + part(text(1200, 614, 'All the rest: the queue', { a: 'end', s: 'font-weight:650;fill:#8E4636' }), KP({ on: 6, now: ['6@queue'], wait: '@rest' }));
    return k.typed({ s: s, dy: -2, go: {} }, 6);
  };

  // step 10: the free time of two workers in one second
  S[10] = function () {
    var s = '', X = 80, w = 1120, Y1 = 148, Y2 = 318, busy = [[0, 90], [150, 60], [240, 130], [420, 50], [520, 90], [690, 60], [800, 80]], d = function (x, y, o, kind) { var c = t.C[kind || 'blue']; return part('<circle class="own" cx="' + x + '" cy="' + y + '" r="13" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.8"/>', KP(Object.assign({ cls: 'keep' }, o))); };
    s += t.tx(X, Y1 - 16, 'Busy 50%, one second', { on: 2, wait: '@fifty' }, B) + t.cell(X, Y1, w, 52, '', { on: 1, now: ['1@free'], wait: '@free' }, 'ok');
    busy.forEach(function (b) { s += part(t.box(X + b[0], Y1, b[1], 52, 'blue', 4), { on: 1, cls: 'keep', wait: '@worker' }); });
    s += t.tx(X + 900, Y1 + 34, 'free', { on: 2, now: [], wait: '@free' }, G);
    [0, 1].forEach(function (i) { s += d(X + 262 + i * 32, Y1 + 82, { on: 2, off: '2@gone', wait: '@short' }); }); s += t.tx(X + 420, Y1 + 90, 'the queue is gone at once', { on: 2, now: [], wait: '@gone' }, G);
    s += t.tx(X, Y2 - 16, 'Busy 99%, one second', { on: 3, wait: '@ninety' }, B) + part(t.hl(X, Y2, w, 52) + t.box(X, Y2, w, 52, 'blue', 9) + '<rect x="' + (X + 1088) + '" y="' + Y2 + '" width="11.2" height="52" fill="#79AF8E"/>', KP({ on: 3, now: ['3@each'], wait: '@ninety' })) + t.tx(X + w, Y2 - 16, 'free: 10 ms', { on: 3, now: ['3@free'], wait: '@ten' }, { a: 'end', s: 'font-weight:650;fill:#1F5F40' });
    // the queue under the second worker: three together, then more
    for (var i = 0; i < 14; i++) s += d(X + 20 + i * 36, Y2 + 86, i < 3 ? { on: 4, now: ['4@three'], wait: L(4, '@three', 0) + i * 120 } : { on: 5, now: [], wait: L(5, '@next', -200) + (i - 3) * 110 }, 'bad');
    s += t.tx(X + 530, Y2 + 94, 'the queue stays, and it is long', { on: 5, now: [], wait: '@stays' }, R);
    s += t.duo(80, 480, 540, 'A worker needs free time', 'It takes the queue away', { on: 6, now: ['6@needs'], wait: '@needs' }, GREEN, { on: 6, wait: '@free' }) + t.duo(660, 480, 540, 'A plan for 100%', 'This is a plan for a queue', { on: 6, now: ['6@plan'], wait: '@one' }, RED, { on: 6, wait: '@plan#2' });
    return { s: s, dy: 6 };
  };
})();
