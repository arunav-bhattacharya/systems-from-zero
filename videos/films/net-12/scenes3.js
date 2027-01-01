/* Steps 17 to 23: three waits, ten seconds and no limit, 27 requests, all clocks, when you do not need this, dos and don'ts, the next morning. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 17: one call, and a clock for each wait
  S[17] = function () {
    var s = '', Y = 232;
    s += t.tx(80, 136, 'One call', { on: 1, now: ['1@call'], wait: '@call' }, B) + t.line('M80,' + (Y + 76) + ' H1200', { on: 1, wait: '@call' });
    s += t.cell(80, Y, 220, 60, 'connect', { on: 1, off: 2, now: [], wait: '@call' }, '') + t.cell(306, Y, 560, 60, 'wait for the answer', { on: 1, off: 3, now: [], wait: '@waits' }, '');
    s += t.cell(80, Y, 220, 60, 'connect', { on: 2, now: ['2@connection'], wait: '@connection' }, 'blue') + t.clk(80, Y - 88, 220, 'limit', '0.3 s', { on: 2, now: ['2@limit'], wait: '@limit' }, 'ok');
    s += t.cell(306, Y, 560, 60, 'wait for the answer', { on: 3, now: ['3@answer'], wait: '@answer' }, 'blue') + t.clk(306, Y - 88, 560, 'limit', '1 s', { on: 4, now: ['4@limit'], wait: '@limit' }, 'ok') + t.cell(872, Y, 328, 60, 'read the answer', { on: 1, now: [], wait: '@more' }, '');
    // 100 answers on one scale: 1 s = 900 points
    s += t.tx(80, 380, '100 answers', { on: 3, now: [], wait: '@hundred' }, B) + t.cell(300, 350, 360, 50, '99 come before 0.4 s', { on: 3, now: ['3@ninety'], wait: '@ninety' }, 'ok') + part('<rect x="1128" y="342" width="6" height="66" rx="2" fill="#2F7D55"/>' + text(1120, 384, 'limit: 1 s', { a: 'end', s: 'font-weight:650;fill:#1F5F40' }), KP({ on: 4, now: [], wait: '@second' })) + t.line('M300,410 H1200', { on: 3, wait: '@hundred' });
    s += t.duo(80, 462, 540, 'A limit of one second is enough', 'A longer wait has little hope', { on: 4, now: ['4@enough'], wait: '@enough' }, GREEN, { on: 4, wait: '@longer' }) + t.duo(660, 462, 540, 'No limit', 'The program waits for minutes', { on: 5, now: ['5@without'], wait: '@without' }, RED, { on: 5, wait: '@minutes' }, R);
    return { s: s, dy: 14 };
  };

  // step 18: Timeouts.java, and the answer in twenty pieces
  S[18] = function () {
    var s = '', r = function (a, b, c, o) { return [a + b + c, o]; }, i, X = 300;
    s += t.ter(80, 104, 1120, 5, 'Emma’s terminal', [['$ java $D/Timeouts.java 10.10.1.99', { on: 1, now: ['1@tests'], wait: '@tests' }, 0, 0, 's18a', L(1, '@tests', 0), 40],
      r('1. connect to a silent address           ', t.green('1.0 s'), '  HttpConnectTimeoutException: ...', { on: 2, now: ['2@stops'], wait: '@address' }), r('2. a server that takes 3 s to answer     ', t.green('1.0 s'), '  HttpTimeoutException: request timed out', { on: 3, now: ['3@stops'], wait: '@server' }),
      r('3. a body that trickles in              ', t.red('10.0 s'), '  200, 20 bytes of body', { on: 4, now: ['4@ten'], wait: '@third' }), r('4. the same, with a 2 s deadline         ', t.green('2.0 s'), '  TimeoutException: null', { on: 7, now: ['7@two'], wait: '@limit' })], { on: 1, wait: 0 });
    s += t.tx(80, 372, 'Call 3', { on: 5, now: [], wait: '@answer' }, B) + t.line('M' + X + ',390 H1200', { on: 5, wait: '@answer' }); for (i = 0; i < 20; i++) s += part('<rect x="' + (X + 36 + i * 44) + '" y="346" width="26" height="38" rx="5" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="1.7"/>', { on: 5, cls: 'keep', wait: L(5, '@twenty', 0) + i * 60 });
    s += t.cell(X - 64, 346, 88, 38, 'start', { on: 5, now: ['5@starts', '6@starts'], wait: '@starts' }, 'blue') + t.tx(X + 10, 420, 'the limit ends here', { on: 6, now: [], wait: '@ends' }, { s: 'font-weight:650;fill:#8E4636' }) + t.tx(1196, 420, 'nobody looks at the rest: 10 s', { on: 6, now: ['6@nobody'], wait: '@nobody' }, { a: 'end', s: 'font-weight:650;fill:#8E4636' });
    s += t.tx(80, 490, 'Call 4', { on: 7, now: [], wait: '@full' }, B) + t.cell(X - 64, 458, 230, 52, 'full call: 2 s', { on: 7, now: ['7@full'], wait: '@full' }, 'ok') + part('<rect x="' + (X + 160) + '" y="450" width="6" height="68" rx="2" fill="#2F7D55"/>', { on: 7, cls: 'keep', wait: '@stops' });
    s += t.duo(560, 452, 640, 'Deadline', 'It covers the call from the start to the last byte', { on: 7, now: ['7@deadline'], wait: '@deadline' }, GREEN, { on: 7, wait: '@called' });
    return k.typed({ s: s, dy: 10, go: {} }, 7);
  };

  // step 19: 1, 3, 9, 27
  S[19] = function () {
    var s = '', X = [80, 370, 660, 950], nm = ['Shop', 'Ticket program', 'Seat program', 'Last server'], i, j, dots = function (x, n, o) { var z = ''; for (j = 0; j < n; j++) z += part('<rect x="' + (x + 8 + (j % 9) * 26) + '" y="' + (262 + Math.floor(j / 9) * 30) + '" width="20" height="22" rx="4" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="1.6"/>', { on: 3, cls: 'keep', off: o.off, wait: L(3, o.w, 0) + j * 22 }); return z; };
    nm.forEach(function (n, q) { s += part(t.hl(X[q], 116, 250, 78) + t.box(X[q], 116, 250, 78, q === 3 ? 'bad' : '') + k.known(q === 3 ? 'rack' : 'service', X[q] + 38, 155, 48) + text(X[q] + 72, 163, n, q === 3 ? R : B), KP({ on: q === 3 ? 2 : 1, now: q === 3 ? ['2@server', '4@server'] : [], wait: q === 3 ? '@server' : L(1, '@three', 0) + q * 150 })); if (q) s += t.arrow('M' + (X[q] - 36) + ',155 H' + (X[q] - 6), X[q] - 6, 155, 'r', { on: q === 3 ? 2 : 1, wait: q === 3 ? '@server' : '@call' }); });
    s += t.cell(X[0], 262, 250, 48, 'one click', { on: 3, now: ['3@click'], wait: '@click' }, 'blue') + dots(X[1], 3, { w: '@three' }) + dots(X[2], 9, { w: '@nine' }) + dots(X[3], 27, { w: '@twenty' });
    [['3 requests', '@three'], ['9 requests', '@nine'], ['27 requests', '@twenty']].forEach(function (q, n) { s += t.tx(X[n + 1] + 8, 236, q[0], { on: 3, now: [], wait: q[1] }, R); });

    s += t.tx(80, 228, 'each one tries 3 times', { on: 2, now: ['2@tries'], wait: '@tries' }, { c: 'k' });
    s += t.duo(80, 388, 540, '27 times the work', 'An ill server cannot get well', { on: 4, now: ['4@twenty'], wait: '@twenty' }, RED, { on: 4, wait: '@cannot' }, R) + t.duo(660, 388, 540, 'Only the seat program tries again', 'It is directly before the fault', { on: 5, now: ['5@one'], wait: '@one' }, GREEN, { on: 5, wait: '@directly' }, G);
    s += t.duo(80, 506, 1120, 'A pause with a random length', 'So not all requests come at the same time', { on: 6, now: ['6@pause'], wait: '@pause' }, GREEN, { on: 6, wait: '@not' });
    return { s: s, dy: 4 };
  };

  // step 20: six clocks
  S[20] = function () {
    var s = '', Y = 168;
    s += ['balancer', 'answer', 'server', 'connect', 'pool', 'full call'].map(function (n, i) { return t.clk(80 + i * 190, Y, 170, n, '?', { on: 1, off: 2, now: ['1@clocks'], wait: L(1, '@all', 0) + i * 110 }, ''); }).join('');
    s += t.tx(80, Y - 22, 'One call', { on: 2, now: ['2@call'], wait: 0 }, B) + t.clk(80, Y, 260, 'connection', '0.3 s', { on: 2, now: ['2@connection'], wait: '@connection' }, '') + t.clk(390, Y, 260, 'one answer', '1 s', { on: 2, now: ['2@answer'], wait: '@answer' }, '') + t.clk(700, Y, 500, 'full call', '2.1 s', { on: 2, now: ['2@full', '3@two'], wait: '@full' }, 'ok');
    [[365, 0], [675, 0]].forEach(function (q) { s += t.tx(q[0], Y + 48, '&lt;', { on: 2, now: [], wait: q[0] > 400 ? '@full' : '@answer' }, { a: 'middle', s: 'font-size:32px;font-weight:700' }); });
    s += t.tx(80, 306, 'Full call', { on: 3, now: [], wait: '@full' }, B) + t.cell(300, 276, 380, 50, 'first try: 1 s', { on: 3, now: ['3@one'], wait: '@second' }, 'blue') + t.cell(686, 276, 38, 50, '', { on: 3, now: ['3@pause'], wait: '@pause' }, 'q') + t.cell(730, 276, 380, 50, 'second try: 1 s', { on: 3, now: [], wait: '@more' }, 'blue') + t.tx(705, 352, 'pause 0.1 s', { on: 3, now: [], wait: '@pause' }, { a: 'middle', c: 'k' });
    s += t.tx(80, 400, 'A quiet connection', { on: 4, now: ['4@quiet'], wait: '@quiet' }, B) + t.clk(80, 420, 340, 'pool', '300 s', { on: 4, now: ['4@pool', '5@first'], wait: '@pool' }, 'ok') + t.clk(470, 420, 340, 'balancer', '350 s', { on: 4, now: ['4@balancer'], wait: '@balancer' }, '') + t.clk(860, 420, 340, 'server', '400 s', { on: 4, now: ['4@server'], wait: '@server' }, '') + [445, 835].map(function (x) { return t.tx(x, 468, '&lt;', { on: 4, now: [], wait: x > 500 ? '@server' : '@balancer' }, { a: 'middle', s: 'font-size:32px;font-weight:700' }); }).join('');
    s += t.duo(80, 530, 1120, 'The side that sends next must be first', 'Then nobody sends into a dead connection', { on: 5, now: ['5@side'], wait: '@side' }, GREEN, { on: 5, wait: '@nobody' }, G);
    return { s: s, dy: 2 };
  };

  // step 21: where you need it
  S[21] = function () {
    var s = '', y = function (i) { return 184 + i * 108; }, RR = [['Two servers or more', 'a balancer with a health check', 2, '@two', '@need', 'ok'], ['One server, and a short stop is allowed', 'no balancer', 3, '@one', '@need', 'q'], ['Few requests in an hour', 'no pool', 4, '@few', '@need', 'q']];
    ['service', 'service'].forEach(function (n, i) { s += part(t.hl(80 + i * 480, 104, 360, 54) + k.known(n, 112 + i * 480, 131, 42) + text(146 + i * 480, 140, ['A service', 'Another service'][i], B), KP({ on: 1, now: [], wait: ['@service', '@another'][i] })); });
    s += t.arrow('M330,131 H540', 540, 131, 'r', { on: 1, wait: '@calls' });
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 90) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="90" rx="12"/>' + text(154, y(i) + 54, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 45, i + 1, { on: r[2], wait: 0 }) + t.cell(780, y(i) + 20, 396, 50, r[1], { on: r[2], wait: r[4] }, r[5]); });
    s += t.duo(80, 522, 1120, 'No pool: slower, but no quiet connection', 'So no connection can die in the night', { on: 4, now: ['4@quiet'], wait: '@quiet' }, NAVY, { on: 4, wait: '@die' });
    return { s: s, dy: 4 };
  };

  // step 22: dos and don'ts
  S[22] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['A limit for the full call', 'Small pieces pass all other limits', 1, '@limit', '@pieces'], ['Let the pool be first', 'The balancer does not tell you', 2, '@pool', '@balancer'], ['A number for each purchase', 'Then a second try is safe', 3, '@number', '@safe']]);
    col(652, 'Do not', 0, 4, [['Try again in each program', '3 x 3 x 3 = 27 requests', 4, '@try', '@three'], ['Trust a header from outside', 'Each caller can write it', 5, '@trust', '@caller'], ['Test only with traffic', 'This fault needs a quiet time', 6, '@test', '@quiet']]);
    return { s: s, dy: 2 };
  };

  // step 23: the first ticket works
  S[23] = function () {
    var s = '', X = 300;
    s += W.who('Emma', 170, 236, 1.5, { on: 0, now: ['1@emma'] });
    s += t.ter(X, 104, 900, 2, 'The log', [['Dec 31 05:30:12  first ticket  ' + t.green('200'), { on: 1, now: ['1@works'], wait: '@first' }], ['errors in this night: ' + t.green('0'), { on: 1, now: [], wait: '@works' }]], { on: 1, wait: '@log' });
    s += t.duo(X, 250, 440, '01:05  The pool is first', 'It does not use the old one', { on: 2, now: ['2@pool'], wait: '@pool' }, GREEN, { on: 2, wait: '@old' }) + t.duo(X + 460, 250, 440, '05:30  The first ticket', 'gets a new one', { on: 2, now: ['2@ticket'], wait: '@ticket' }, GREEN, { on: 2, wait: '@new' }, G);
    s += part(label(0, 394, 'Your turn: three numbers', null, { left: 80 }), { on: 3, now: ['3@numbers'], wait: '@turn' }) + t.clk(80, 424, 340, 'pool', '?', { on: 4, now: ['4@pool', '5@pool'], wait: '@pool' }, 'ok') + t.clk(470, 424, 340, 'balancer', '?', { on: 4, now: ['4@balancer'], wait: '@balancer' }, '') + t.clk(860, 424, 340, 'server', '?', { on: 4, now: ['4@server'], wait: '@server' }, '');
    s += [445, 835].map(function (x) { return t.tx(x, 472, '&lt;', { on: 5, now: [], wait: '@smallest' }, { a: 'middle', s: 'font-size:32px;font-weight:700' }); }).join('') + t.tx(80, 552, 'Is the pool the smallest one?', { on: 5, now: [], wait: '@pool' }, B);
    return { s: s, dy: 6 };
  };
})();
