/* Steps 11 to 17: one hundred payments, p50 and p99, ten servers, the boxes, the speed test, its pause, send by the clock. */
(function () {
  var k = KIT, S = k.S, t = k.tf, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 11: one square for each payment. 42 is Sarah, 77 is the other one
  S[11] = function () {
    var s = '', X = 80, Y = 108, z = 42, X2 = 524, w = 676;
    for (var i = 0; i < 100; i++) { var x = X + (i % 10) * z, y = Y + Math.floor(i / 10) * z, bad = i === 41 || i === 76; s += part(t.box(x, y, 37, 37, 'blue', 6), { on: 1, cls: 'keep', wait: L(1, '@one', -200) + i * 8 }); if (bad) s += t.cell(x, y, 37, 37, '', { on: 2, now: ['2@two'], wait: '@two' }, 'bad'); }
    s += t.tx(X, 566, '100 payments of the log', { on: 1, now: [], wait: '@hundred' }, { c: 'k' });
    s += t.duo(X2, 104, 328, '98 quick ones', '50 ms each', { on: 2, now: ['2@fifty'], wait: '@ninety' }, NAVY, { on: 2, wait: '@fifty' }) + t.duo(X2 + 348, 104, 328, '2 slow ones', '8,000 ms each', { on: 2, now: ['2@two'], wait: '@two' }, RED, { on: 2, wait: '@eight' });
    s += part(t.hl(X2, 222, w, 116) + '<rect class="sheet" x="' + X2 + '" y="222" width="' + w + '" height="116" rx="12"/>' + text(X2 + 24, 262, '98 x 50 + 2 x 8,000 = 20,900', B), KP({ on: 3, now: ['3@adds'], wait: '@adds' })) + t.tx(X2 + 24, 312, '20,900 / 100 = 209 ms', { on: 3, now: [], wait: '@divides' }, G);
    s += t.ter(X2, 358, w, 2, 'Helen’s terminal', [["$ awk '{sum += $1} END {print sum / NR}' times.txt", { on: 3, wait: '@average' }], [t.green('209'), { on: 3, now: ['4@green'], wait: '@nine' }]], { on: 3, wait: '@average' });
    s += t.duo(X2, 498, w, 'No payment took 209 ms', 'It is the time of nobody', { on: 4, now: ['4@no', '5@nobody'], wait: '@but' }, RED, { on: 5, wait: '@nobody' });
    return { s: s, dy: 0 };
  };

  // step 12: the same payments in a row, the quickest first. The height of a bar is its time
  S[12] = function () {
    var s = '', Y = 340, z = 11.2, X = 80, x = function (n) { return X + (n - 1) * z; };
    for (var n = 1; n <= 100; n++) s += part('<rect x="' + x(n) + '" y="' + (Y - (n > 98 ? 126 : 14)) + '" width="8.4" height="' + (n > 98 ? 126 : 14) + '" rx="2" fill="' + (n > 98 ? '#C07F6E' : '#8FA9D6') + '"/>', { on: 1, cls: 'keep', wait: L(1, '@sorts', 0) + n * 9 });
    s += t.line('M' + X + ',' + (Y + 5) + ' H1200', { on: 1, wait: '@sorts' }) + t.tx(X, Y + 34, 'the quickest', { on: 1, wait: '@quickest' }, { c: 'k' }) + t.tx(1196, Y + 34, 'the slowest', { on: 1, wait: '@quickest' }, { a: 'end', c: 'k' });
    s += t.line('M' + (x(50) + 4) + ',216 V' + (Y - 20), { on: 2, wait: '@number' }, '#5F7FB8', 3) + t.duo(x(50) - 150, 112, 308, 'Number 50: 50 ms', 'This is p50', { on: 2, now: ['2@fifty', '3@called'], wait: '@number' }, NAVY, { on: 3, wait: '@p' });
    s += t.line('M' + (x(99) + 4) + ',200 V' + (Y - 130), { on: 4, wait: '@number' }, RED, 3) + t.duo(880, 104, 320, 'Number 99: 8,000', 'This is p99', { on: 4, now: ['4@number', '6@p'], wait: '@number' }, RED, { on: 4, wait: '@this' });
    s += part('<path d="M' + X + ',' + (Y + 54) + ' v10 H' + (x(50) + 8) + ' v-10" fill="none" stroke="#5F7FB8" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' + text((X + x(50)) / 2, Y + 92, 'half: 50 ms or less', { a: 'middle' }), { on: 3, off: '5@ninety', now: [], cls: 'keep', wait: '@half' }) + part('<path d="M' + X + ',' + (Y + 54) + ' v10 H' + (x(99) + 8) + ' v-10" fill="none" stroke="#C07F6E" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' + text(640, Y + 92, '99 of 100: 8,000 ms or less', { a: 'middle' }), { on: 5, now: [], cls: 'keep', wait: '@ninety' });
    s += t.ter(80, 462, 640, 3, 'Helen’s terminal', [["$ sort -n times.txt | sed -n '50p;99p'", { on: 1, wait: '@sorts' }], [t.green('50'), { on: 2, now: ['2@fifty'], wait: '@middle' }], [t.red('8000'), { on: 4, now: ['4@eight'], wait: '@eight' }]], { on: 1, wait: '@sorts' });
    s += t.duo(760, 462, 440, 'Percentiles', 'p50 and p99 are two of them', { on: 6, now: ['6@percentiles'], wait: '@percentiles' }, NAVY) + part(label(0, 596, 'p99 shows Sarah', null, { left: 760 }), { on: 6, now: ['6@sarah'], wait: '@shows' });
    return { s: s, dy: 0 };
  };

  // step 13: ten servers and the real p99
  S[13] = function () {
    var s = '';
    t.HX.forEach(function (x, i) { var bad = i === 9; s += part(t.hl(x - 44, 104, 88, 120) + k.known('rack', x, 140, 56), KP({ on: 1, now: bad ? ['5@server', '6@server'] : [], wait: L(1, '@many', 0) + i * 70 })) + (bad ? part(k.known('rack', x, 140, 56, { c: '#B0684F' }), { on: 2, cls: 'keep', wait: '@nine#2' }) : '') + t.cell(x - 47, 178, 94, 42, bad ? '900' : '25', { on: 2, now: [], wait: bad ? '@nine#2' : L(2, '@nine', 0) + i * 50 }, bad ? 'bad' : ''); });
    s += t.tx(80, 256, 'p99 of each server, in ms', { on: 2, wait: '@nine' }, { c: 'k' });
    s += t.ter(80, 278, 1120, 3, 'Helen’s terminal', [['$ ./gradlew :sim:demo -Pmain=sfz.found.l02.demo.PercentileDemoKt --console=plain -q', { on: 2, wait: '@tries' }], ['average of the ten p99s:  ' + t.red('113 ms'), { on: 3, now: ['3@average', '7@average'], wait: '@average' }], ['p99 of all 100,000 requests: ' + t.green('900 ms'), { on: 4, now: ['4@real'], wait: '@real' }]], { on: 2, wait: '@tries' });
    // the slowest 2% of all requests, from near: 280 points are 1%
    var X = 640, Y = 484, u = 280;
    s += part(t.box(X, Y, u * .5, 48, 'blue', 4) + text(X + u * .25, Y + 32, 'quick', { a: 'middle' }), { on: 5, cls: 'keep', wait: '@requests' }) + t.cell(X + u * .5, Y, u * 1.5, 48, 'slow: 1.5% of all', { on: 5, now: ['5@one'], wait: '@one' }, 'bad') + t.tx(X, Y - 14, 'The slowest 2% of all requests', { on: 5, wait: '@requests' }, { c: 'k' });
    s += t.line('M' + (X + u) + ',' + (Y + 50) + ' v34', { on: 6, wait: '@p' }, NAVY, 3) + t.tx(X + u, Y + 110, 'p99', { on: 6, now: ['6@p'], wait: '@p' }, { a: 'middle', s: 'font-weight:650' }) + part('<path d="M' + (X + u + 8) + ',' + (Y + 60) + ' v8 H1198 v-8" fill="none" stroke="#C07F6E" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>' + text(1198, Y + 110, 'the slowest 1%', { a: 'end' }), { on: 6, now: [], cls: 'keep', wait: '@slowest' });
    s += t.duo(80, 484, 520, 'On the slow server', '15 of 100 requests are slow', { on: 5, off: 7, now: ['5@slow'], wait: '@slow' }, NAVY, { on: 5, off: 7, wait: '@fifteen' }) + t.duo(80, 484, 520, 'The average of p99 values', 'Again the time of nobody', { on: 7, now: ['7@never'], wait: '@never' }, RED, { on: 7, wait: '@nobody' });
    return { s: s, dy: 2 };
  };

  // step 14: the boxes of two servers and their sum
  S[14] = function () {
    var s = '', CX = [360, 650, 940], cw = 260, RY = [176, 262, 376], A = [98, 0, 2], Q = [97, 0, 3], Z = [195, 0, 5];
    ['up to 100 ms', 'up to 1 second', 'more'].forEach(function (h, i) { s += t.tx(CX[i] + cw / 2, 140, h, { on: 1, now: i === 0 ? ['2@quick'] : i === 2 ? ['2@slow'] : [], wait: L(1, '@boxes', 0) + i * 140 }, { a: 'middle', s: 'font-weight:650' }); });
    [['Server A', A, '@ninety', '@two'], ['Server B', Q, '@ninety#2', '@three']].forEach(function (r, j) {
      s += part(k.known('rack', 108, RY[j] + 30, 48) + text(146, RY[j] + 39, r[0], B), KP({ on: 1, now: [], wait: '@server' }));
      CX.forEach(function (x, i) { s += t.cell(x, RY[j], cw, 62, '', { on: 1, wait: L(1, '@boxes', 0) + i * 140 }, '') + t.cell(x, RY[j], cw, 62, '' + r[1][i], { on: 3, now: [], wait: i === 2 ? r[3] : r[2] }, i === 2 ? 'bad' : i ? '' : 'blue'); });
    });
    s += t.line('M80,350 H1200', { on: 4, wait: '@add' }, NAVY, 2.4) + t.tx(146, RY[2] + 39, 'Sum', { on: 4, now: [], wait: '@add' }, B) + CX.map(function (x, i) { return t.cell(x, RY[2], cw, 62, '' + Z[i], { on: 4, now: i === 2 ? ['6@slow', '7@box'] : [], wait: i === 2 ? '@five' : '@one' }, i === 2 ? 'bad' : i ? '' : 'blue'); }).join('');
    s += t.tx(CX[0] + cw / 2, 470, 'number 1 to 195', { on: 5, now: [], wait: '@ninety' }, { a: 'middle', c: 'k' }) + t.tx(CX[2] + cw / 2, 470, 'number 196 to 200', { on: 5, now: ['6@number'], wait: '@ninety' }, { a: 'middle', c: 'k' });
    s += t.duo(80, 510, 540, '99% of 200 = 198', 'Which box has number 198?', { on: 5, off: '6@slow', now: ['5@two', '6@payment'], wait: '@two' }, NAVY, { on: 5, off: '6@slow', wait: '@one' }) + t.duo(80, 510, 540, '99% of 200 = 198', 'Payment number 198 is slow', { on: 6, now: [], wait: '@slow' }, NAVY, { on: 6, wait: '@slow' }) + t.duo(660, 510, 540, 'A histogram', 'Counts in boxes: you can add them', { on: 7, now: ['7@histogram'], wait: '@histogram' }, GREEN, { on: 7, wait: '@add' });
    return { s: s, dy: 2 };
  };

  var HEAD = '                               count        p50        p90        p99      p99.9        max';
  // step 15: the load test and its result
  S[15] = function () {
    var s = '';
    s += t.duo(80, 104, 540, 'The long reports', 'They get a worker of their own', { on: 1, now: ['1@repairs'], wait: '@repairs' }, GREEN, { on: 1, wait: '@worker' }) + t.duo(660, 104, 540, 'How quick is the app now?', 'Helen runs a speed test', { on: 2, now: ['2@quick'], wait: '@quick' }, NAVY, { on: 2, wait: '@speed' });
    [['Payments', 'Worker 1', 'blue', 232], ['Reports', 'Worker 2', 'q', 312]].forEach(function (r, i) { var o = { on: 1, off: 3, now: [], wait: i ? '@get' : '@repairs' }; s += t.cell(330, r[3], 220, 56, r[0], o, r[2]) + t.arrow('M562,' + (r[3] + 28) + ' H718', 718, r[3] + 28, 'r', { on: 1, off: 3, wait: o.wait }) + t.cell(730, r[3], 220, 56, r[1], o, 'ok'); });
    s += t.sign('test', 150, 262, 72, 'Load test', { on: 3, now: ['3@test', '4@load'], wait: '@test' }) + t.sign('rack', 1130, 262, 72, 'Server', { on: 3, now: [], wait: '@requests' });
    s += t.arrow('M240,262 H1050', 1050, 262, 'r', { on: 3, wait: '@sends' }) + t.cell(330, 236, 290, 52, 'What is my balance?', { on: 4, now: ['4@balance'], wait: '@balance' }, 'blue') + t.cell(650, 236, 330, 52, '1,000 requests a second', { on: 5, now: ['5@thousand'], wait: '@thousand' }, 'blue') + t.tx(645, 326, 'for 30 seconds: 30,000 requests', { on: 5, now: [], wait: '@thirty' }, { a: 'middle', c: 'k' });
    s += t.ter(80, 368, 1120, 4, 'Helen’s terminal', [['$ ./gradlew :sim:demo -Pmain=sfz.found.l02.demo.LyingLoadTestDemoKt --console=plain -q', { on: 5, wait: '@sends' }], ['-- server frozen for 1.4 s at t=10 s', { on: 6, now: ['7@fit'], wait: '@result' }], [HEAD, { on: 6, wait: '@result' }], ['closed, timed from send        30000    0.54 ms    4.58 ms    ' + t.green('9.02 ms') + '   12.79 ms     ' + t.red('1.40 s'), { on: 6, now: ['6@p'], wait: '@result' }]], { on: 5, wait: '@sends' });
    s += part(label(0, 590, 'p99: 9 ms', null, { left: 80 }), { on: 6, now: ['6@nine'], wait: '@nine' }) + part(label(0, 590, 'The slowest: 1.4 seconds', null, { left: 660 }), { on: 7, now: ['7@slowest'], wait: '@slowest' });
    return { s: s, dy: 2 };
  };

  // the line of time of the pause. Points: 1 second is 360. The pause is from 560 to 1064 (1.4 s)
  var P0 = 560, P1 = 1064, X0 = 320, X1 = 1200;
  var pause = function (o) { return part(t.hl(P0, 104, P1 - P0, 52) + t.box(P0, 104, P1 - P0, 52, 'bad', 8) + text((P0 + P1) / 2, 138, 'The server stops: 1.4 seconds', { a: 'middle', s: 'font-weight:650;fill:#8E4636' }), KP(o)); };
  var tick = function (x, y, h, c, o) { return part('<path d="M' + x + ',' + y + ' v' + h + '" stroke="' + c + '" stroke-width="4" stroke-linecap="round"/>', Object.assign({ cls: 'keep' }, o)); };
  // step 16: the test waits, the customers do not
  S[16] = function () {
    var s = '', y = function (i) { return 196 + i * 13; }, i, x, Y2 = 378;
    s += pause({ on: 1, now: ['1@stopped'], wait: '@one' }) + t.line('M' + P0 + ',160 V420 M' + P1 + ',160 V420', { on: 1, wait: '@one' }, '#CF8F7C', 2.2, '4 7');
    s += part(t.hl(80, 200, 220, 106) + k.known('test', 112, 236, 46) + text(146, 232, 'The test', B) + text(146, 262, '10 connections', { c: 'k' }), KP({ on: 2, now: ['2@test', '7@test'], wait: '@test' }));
    for (i = 0; i < 10; i++) {
      s += t.line('M' + X0 + ',' + y(i) + ' H' + P0, { on: 2, wait: L(2, '@ten', 0) + i * 40 }, '#8FA9D6', 4) + part('<path d="M' + P0 + ',' + y(i) + ' H' + P1 + '" stroke="#CF8F7C" stroke-width="2.4" stroke-dasharray="3 7" stroke-linecap="round"/><circle cx="' + P0 + '" cy="' + y(i) + '" r="5" fill="#B24A31"/>', { on: 3, cls: 'keep', wait: L(3, '@each', 0) + i * 40 }) + t.line('M' + P1 + ',' + y(i) + ' H' + X1, { on: 7, wait: L(7, '@after', -200) + i * 30 }, '#8FA9D6', 4);
    }
    s += part('<rect class="hl" x="640" y="228" width="344" height="52" rx="10"/>' + t.box(646, 234, 332, 40, '', 8) + text(812, 262, 'Only ten slow times', { a: 'middle', s: 'font-weight:650' }), KP({ on: 3, now: ['3@ten'], wait: '@ten' }));
    s += part(t.hl(80, Y2 - 10, 220, 52) + k.known('browser', 112, Y2 + 16, 46) + text(146, Y2 + 24, 'Customers', B), KP({ on: 5, now: ['5@customer'], wait: '@customer' }));
    for (i = 0; i < 63; i++) { x = X0 + 6 + i * 14; s += tick(x, Y2, 32, x > P0 && x < P1 ? '#B24A31' : '#8FA9D6', { on: x > P0 && x < P1 ? 6 : 5, wait: x > P0 && x < P1 ? L(6, '@fourteen', 0) + (i - 17) * 26 : '@wait' }); }
    s += t.tx((P0 + P1) / 2, Y2 + 62, '1,400 customers', { on: 6, now: ['6@fourteen'], wait: '@fourteen' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' });
    s += t.duo(80, 486, 540, '10 of 30,000 = 0.03%', 'p99 does not show them', { on: 4, now: ['4@ten'], wait: '@ten' }, NAVY, { on: 4, wait: '@not' });
    s += t.duo(660, 486, 540, 'Coordinated omission', 'The test leaves out the bad moment', { on: 8, now: ['8@coordinated'], wait: '@coordinated' }, RED, { on: 8, wait: '@leaves' });
    s += part(label(0, 612, 'These requests go out only after the pause', null, { left: 660 }), { on: 7, now: ['7@after'], wait: '@only' });
    return { s: s, dy: 0 };
  };

  // step 17: one request at each tick of the clock, also in the pause
  S[17] = function () {
    var s = '', i, x, Y = 236;
    s += pause({ on: 0, now: ['3@pause'] }) + t.line('M' + P0 + ',160 V330 M' + P1 + ',160 V330', { on: 0 }, '#CF8F7C', 2.2, '4 7');
    s += part(t.hl(80, 200, 220, 106) + k.known('clock', 112, 236, 46) + text(146, 232, 'The test', B) + text(146, 262, 'by the clock', { c: 'k' }), KP({ on: 1, now: ['1@clock'], wait: '@clock' }));
    for (i = 0; i < 63; i++) { x = X0 + 6 + i * 14; s += tick(x, Y, 34, x > P0 && x < P1 ? '#B24A31' : '#8FA9D6', { on: 1, wait: L(1, '@one', -300) + i * 22 }); }
    // the wait of five of them, from the planned time to the end of the pause
    [0, 1, 2, 3, 4].forEach(function (n) { var x = X0 + 6 + (18 + n * 7) * 14; s += part('<path d="M' + x + ',' + (Y + 36) + ' V' + (Y + 52 + n * 9) + ' H' + P1 + '" fill="none" stroke="#C07F6E" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>', { on: 2, cls: 'keep', wait: L(2, '@planned', 0) + n * 120 }); });
    s += t.tx(X0, 322, 'from the planned time', { on: 2, now: ['2@measure'], wait: '@measure' }, B);
    s += t.ter(80, 356, 1120, 2, 'Helen’s terminal', [[HEAD, { on: 3, wait: '@tests' }], ['open, fixed arrival rate       30000    0.54 ms     0.18 s     ' + t.red('1.28 s') + '     1.39 s     1.40 s', { on: 4, now: ['4@p'], wait: '@now' }]], { on: 3, wait: '@tests' });
    s += t.duo(80, 500, 350, 'The old test: 9 ms', 'It hides the pause', { on: 4, now: ['4@not'], wait: '@not' }, RED, { on: 4, wait: '@nine' }) + t.duo(450, 500, 360, 'By the clock: 1.28 s', 'It tells the truth', { on: 4, now: ['5@test'], wait: '@one' }, GREEN, { on: 4, wait: '@not' }, G) + t.duo(830, 500, 370, 'Helen finds the pause', 'Before the customers do', { on: 6, now: ['6@finds'], wait: '@finds' }, GREEN, { on: 6, wait: '@before' });
    return { s: s, dy: 4 };
  };
})();
