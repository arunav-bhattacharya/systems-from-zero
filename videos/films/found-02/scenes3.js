/* Steps 18 to 23: one page and one hundred answers, the second server, the full way, when the average is enough, dos and don'ts, Sarah again. */
(function () {
  var k = KIT, S = k.S, t = k.tf, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 18: 100 services at the left, 100 pages at the right. 63 of the pages wait
  S[18] = function () {
    var s = '', z = 36, X = 330, Y = 148, X2 = 840, i, x, y, slow = [];
    s += part(t.hl(80, 148, 200, 200) + '<rect class="sheet" x="80" y="148" width="200" height="200" rx="14"/>' + k.known('phone', 180, 206, 64) + text(180, 276, 'Start page', { a: 'middle', s: 'font-weight:650' }), KP({ on: 1, now: ['1@page', '3@page'], wait: '@start' }));
    s += t.arrow('M288,248 H318', 318, 248, 'r', { on: 1, wait: '@asks' });
    for (i = 0; i < 100; i++) { x = X + (i % 10) * z; y = Y + Math.floor(i / 10) * z; s += part(t.box(x, y, 32, 32, 'blue', 6), { on: 1, cls: 'keep', wait: L(1, '@one#2', 0) + i * 7 }); if (i !== 64) s += part(t.box(x, y, 32, 32, 'ok', 6), { on: 3, cls: 'keep', wait: i * 12 }); else s += t.cell(x, y, 32, 32, '', { on: 3, now: ['3@last', '6@slow'], wait: '@last' }, 'bad'); }
    // one service: one hundred questions, one of them is slow
    s += t.sheet(X2 - 10, 148, 370, 190, { on: 2, off: 4, now: ['2@service'], wait: '@each' }) + t.tx(X2 + 14, 190, 'One service, 100 questions', { on: 2, off: 4, now: [], wait: '@each' }, B);
    for (i = 0; i < 100; i++) s += part(t.box(X2 + 14 + (i % 20) * 16.2, 212 + Math.floor(i / 20) * 21, 13, 17, i === 73 ? 'bad' : 'ok', 3), { on: 2, off: 4, cls: 'keep', wait: L(2, '@ninety', 0) + i * 8 });
    s += t.tx(X + 178, 524, 'one is slow this time', { on: 3, off: 5, now: [], wait: '@last' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' });
    s += t.tx(X + 178, 132, '100 small services', { on: 1, now: [], wait: '@services' }, { a: 'middle', s: 'font-weight:650' }) + t.tx(180, 322, 'it waits ...', { on: 3, now: [], wait: '@last' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' });
    for (i = 0; i < 100; i++) if ((i * 63) % 100 < 63) slow.push(i);
    for (i = 0; i < 100; i++) { x = X2 + (i % 10) * z; y = Y + Math.floor(i / 10) * z; s += part(t.box(x, y, 32, 32, slow.indexOf(i) < 0 ? 'ok' : 'bad', 6), { on: 6, cls: 'keep', wait: L(6, '@sixty', -200) + i * 8 }); }
    s += t.tx(X2 + 178, 132, '100 pages: 63 wait', { on: 6, now: [], wait: '@sixty' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' });
    s += part(t.hl(X2 - 10, 148, 370, 190) + '<rect class="sheet" x="' + (X2 - 10) + '" y="148" width="370" height="190" rx="14"/>' + text(X2 + 14, 192, 'All 100 must be quick', B) + text(X2 + 14, 240, '0.99 x 0.99 x 0.99 x ...', {}), KP({ on: 4, off: 6, now: ['4@all'], wait: '@all' })) + t.tx(X2 + 14, 302, '100 times = 0.37', { on: 5, off: 6, now: [], wait: '@thirty' }, R);
    s += t.duo(80, 530, 540, '37 of 100 pages are quick', 'Each service is quick 99 times in 100', { on: 5, now: ['5@thirty'], wait: '@only' }, NAVY) + t.duo(660, 530, 540, 'A rare thing becomes normal', 'One page asks so many times', { on: 7, now: ['7@rare'], wait: '@rare' }, RED, { on: 7, wait: '@because' });
    return { s: s, dy: 2 };
  };

  // step 19: the second request after 15 ms
  S[19] = function () {
    var s = '';
    s += part(t.hl(80, 180, 200, 140) + '<rect class="sheet" x="80" y="180" width="200" height="140" rx="14"/>' + k.known('phone', 180, 230, 58) + text(180, 298, 'The page', { a: 'middle', s: 'font-weight:650' }), KP({ on: 1, now: ['2@page', '3@takes'], wait: 0 }));
    s += t.duo(900, 120, 300, 'Server 1', 'The balances', { on: 1, now: ['1@two'], wait: '@two' }, NAVY) + t.duo(900, 290, 300, 'Server 2', 'The same data', { on: 1, now: ['1@same', '2@second'], wait: '@two' }, NAVY, { on: 1, wait: '@same' });
    s += t.arrow('M290,206 H890', 890, 206, 'r', { on: 2, wait: '@waits' }) + t.cell(470, 148, 240, 40, 'no answer', { on: 2, now: ['2@no'], wait: '@no' }, 'q');
    s += t.arrow('M290,300 H890', 890, 300, 'r', { on: 2, wait: '@asks' }) + t.cell(470, 246, 240, 42, 'after 15 ms', { on: 2, now: ['2@fifteen'], wait: '@asks' }, 'blue');
    s += t.arrow('M890,352 H290', 290, 352, 'l', { on: 3, wait: '@takes' }, '#5C8A67') + t.cell(470, 364, 240, 42, 'the first answer', { on: 3, now: ['3@first'], wait: '@first' }, 'ok');
    s += t.duo(80, 430, 360, 'p99 of the page', '1,000 ms goes to 30 ms', { on: 4, now: ['4@p'], wait: '@p' }, GREEN, { on: 4, wait: '@thirty' }, G) + t.duo(460, 430, 360, 'A hedged request', 'Only 1% more requests', { on: 5, now: ['5@hedged'], wait: '@costs' }, NAVY, { on: 5, wait: '@one' });
    s += t.duo(840, 430, 360, 'A condition', 'Not slow for the same reason', { on: 6, now: ['6@helps'], wait: '@only' }, NAVY, { on: 6, wait: '@same' });
    s += t.duo(80, 540, 540, 'A question: you can ask two times', 'For example: what is my balance?', { on: 7, now: ['7@read'], wait: '@read' }, GREEN) + t.duo(660, 540, 540, 'A payment: never ask two servers', 'The customer pays two times', { on: 7, now: ['7@payment'], wait: '@payment' }, RED, { on: 7, wait: '@customer' });
    return { s: s, dy: 0 };
  };

  // step 20: all parts on one map
  S[20] = function () {
    var s = '', y = 190;
    s += W.who('cu16', 160, y + 10, 1.25, { on: 1, now: ['2@phone'], wait: 0 }, { who: 'cu16' }, 'Sarah') + t.sheet(430, 120, 270, 140, { on: 1, now: ['2@queue'], wait: 200 }) + t.tx(565, 156, 'Queue', { on: 1, wait: 200 }, { a: 'middle', s: 'font-weight:650' }) + [0, 1, 2].map(function (i) { return t.cell(454 + i * 78, 184, 66, 52, '', { on: 1, now: [], wait: 200 }, 'q'); }).join('') + t.cell(610, 184, 66, 52, '', { on: 2, off: '3@work', now: [], wait: '@waits' }, 'bad');
    s += t.sign('thread', 1000, 166, 84, 'Worker', { on: 1, now: ['3@worker'], wait: 300 });
    s += t.arrow('M256,176 H420', 420, 176, 'r', { on: 2, wait: '@request' }) + t.tx(338, 160, 'request', { on: 2, now: [], wait: '@request' }, { a: 'middle', s: 'font-weight:650' }) + t.arrow('M710,176 H930', 930, 176, 'r', { on: 3, wait: '@worker' });
    s += t.arrow('M1000,262 V340 H160 V304', 160, 304, 'u', { on: 3, wait: '@response' }, '#5C8A67') + t.cell(760, 318, 160, 44, 'response', { on: 3, now: ['3@response'], wait: '@response' }, 'ok');
    // the boxes
    ['up to 100 ms', 'up to 1 second', 'more'].forEach(function (h, i) { var x = 80 + i * 190; s += t.cell(x, 412, 178, 56, ['195', '0', '5'][i], { on: 4, now: i === 2 ? ['4@box'] : [], wait: L(4, '@time', 0) + i * 80 }, i === 2 ? 'bad' : i ? '' : 'blue') + t.tx(x + 89, 498, h, { on: 4, wait: '@histogram' }, { a: 'middle', c: 'k' }); });
    s += t.tx(80, 394, 'Histogram: counts of full times', { on: 4, now: ['4@histogram'], wait: '@time' }, B);
    s += t.duo(690, 380, 510, 'p50: the normal payment', 'Half of them took this time or less', { on: 5, now: ['5@fifty'], wait: '@fifty' }, NAVY, { on: 5, wait: '@normal' }) + t.duo(690, 496, 510, 'p99: the slow one', '99% of them took this time or less', { on: 5, now: ['5@ninety'], wait: '@ninety' }, RED, { on: 5, wait: '@slow' });
    s += t.duo(80, 530, 558, 'The full time = wait + work', 'From the request to the response', { on: 4, now: ['4@full'], wait: '@full' }, NAVY);
    return { s: s, dy: 2 };
  };

  // step 21: which number for which question
  S[21] = function () {
    var s = '', y = function (i) { return 176 + i * 92; }, RR = [['A person waits', 'p50 and p99', 2, '@person', '@take'], ['You need a sum, for example the cost of a month', 'the average', 3, '@sum', '@average'], ['You have only ten requests a day', 'each one', 4, '@ten', '@each']];
    ['dashboard', 'alarm', 'test'].forEach(function (n, i) { s += part(t.hl(80 + i * 380, 104, 360, 54) + k.known(n, 112 + i * 380, 131, 42) + text(146 + i * 380, 140, ['Each graph', 'Each alarm', 'Each speed test'][i], B), KP({ on: 1, now: [], wait: ['@graph', '@alarm', '@speed'][i] })); });
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 78) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="78" rx="12"/>' + text(154, y(i) + 48, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 39, i + 1, { on: r[2], wait: 0 }) + t.cell(900, y(i) + 14, 276, 50, r[1], { on: r[2], wait: r[4] }, 'ok'); });
    s += t.duo(80, 484, 540, '100 payments', 'This was a small example', { on: 5, now: ['5@hundred'], wait: '@one' }, NAVY, { on: 5, wait: '@example' }) + t.duo(660, 484, 540, 'For a real p99', 'Take thousands of values', { on: 5, now: ['5@real'], wait: '@real' }, GREEN, { on: 5, wait: '@thousands' }, G);
    return { s: s, dy: 6 };
  };

  // step 22: dos and don'ts
  S[22] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154, better = !good && r[5]; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(better ? '<g transform="translate(' + (x + 41) + ' ' + (y + 96) + ') scale(.8)">' + k.tick(0, 0) + '</g>' + text(x + 62, y + 104, r[1], G) : text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Show p50 and p99', 'The average hides the slow ones', 1, '@show', '@average'], ['Leave the worker some free time', 'The wait explodes when it has none', 2, '@give', '@explodes'], ['Send a load test by the clock', 'A new customer does not wait', 3, '@send', '@customer']]);
    col(652, 'Do not', 0, 4, [['Take the average of percentiles', 'Add the counts of the boxes', 4, '@average', '@add', 1], ['Trust only the p99 of a test', 'Look at the slowest request too', 5, '@trust', '@look', 1], ['Ask two servers for one payment', 'The customer can pay two times', 6, '@ask', '@customer']]);
    return { s: s, dy: 2 };
  };

  // step 23: the graph of p99 over the morning, with the alarm line at one second
  S[23] = function () {
    var s = '', X = 300, Y = 104, w = 900;
    s += W.who('Helen', 170, 250, 1.45, { on: 0, now: ['1@helen', '4@she'] });
    s += W.win(X, Y, w, 300, 'The payments of today', 'dashboard', { on: 0, now: ['1@dashboard'] });
    var gx = X + 110, gy = 372, gw = 700;
    s += t.tx(X + 28, 184, 'p99', { on: 1, now: ['1@p'], wait: '@p' }, B) + t.line('M' + gx + ',' + gy + ' H' + (gx + gw + 60), { on: 1, wait: '@p' }) + t.line('M' + gx + ',252 H' + (gx + gw + 60), { on: 1, wait: '@alarm' }, '#CF8F7C', 2.4, '6 8') + t.tx(gx, 240, 'alarm: 1 second', { on: 1, now: ['1@alarm'], wait: '@alarm' }, R);
    s += t.line('M' + gx + ',354 L' + (gx + 120) + ',350 L' + (gx + 240) + ',355 L' + (gx + 300) + ',351', { on: 1, wait: '@p' }, '#2F7D55', 4) + t.line('M' + (gx + 300) + ',351 L' + (gx + 360) + ',290 L' + (gx + 410) + ',206 L' + (gx + 450) + ',198', { on: 2, wait: '@red' }, '#B24A31', 4) + t.line('M' + (gx + 450) + ',198 L' + (gx + 500) + ',300 L' + (gx + 540) + ',352 L' + (gx + 740) + ',350', { on: 4, wait: '@green' }, '#2F7D55', 4);
    s += t.cell(gx + 470, 174, 150, 44, 'Alarm', { on: 2, off: '4@green', now: ['2@red'], wait: '@red' }, 'bad') + t.cell(gx + 590, 290, 170, 44, 'Green again', { on: 4, now: ['4@green'], wait: '@green' }, 'ok');
    s += t.cell(X, 424, 430, 46, 'A new report', { on: 3, off: '4@moves', now: ['3@report'], wait: '@report' }, 'q') + [0, 1, 2, 3, 4, 5].map(function (i) { return t.cell(X + 446 + i * 76, 424, 66, 46, '', { on: 3, off: '4@moves', wait: L(3, '@payments#2', 0) + i * 90 }, 'bad'); }).join('');
    s += t.duo(X, 424, 430, 'The report has its own worker', 'No payment waits behind it', { on: 4, now: ['4@moves'], wait: '@moves' }, GREEN, { on: 4, wait: '@green' });
    s += t.duo(X + 450, 424, 450, 'Sarah: paid at once', 'She can leave', { on: 5, now: ['5@sarah'], wait: '@presses' }, GREEN, { on: 5, wait: '@leave' }, G) + W.who('cu16', 170, 486, 1.05, { on: 5, now: ['5@sarah'], wait: '@sarah' }, { who: 'cu16' }, 'Sarah');
    s += part(t.hl(X, 542, w, 84) + '<rect class="sheet" x="' + X + '" y="542" width="' + w + '" height="84" rx="12"/>' + k.known('dashboard', X + 46, 584, 50) + text(X + 86, 577, 'Your turn: open one graph of your service', B), KP({ on: 6, now: ['6@turn'], wait: '@turn' })) + t.tx(X + 86, 607, 'Only the average? Put p99 beside it', { on: 7, now: [], wait: '@average' }, { c: 'k' });
    return { s: s, dy: 0 };
  };
})();
