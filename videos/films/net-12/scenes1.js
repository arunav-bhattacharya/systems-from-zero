/* Steps 2 to 9: thirty mornings, the taxi, the office, one address, four requests, one server dies, two kinds, who is the caller. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var N = function (x, y, n, o, kind) { return t.cell(x, y, 44, 44, '' + n, o, kind || 'blue'); };

  // step 2: the log of 30 days, and one day as a line. 24 hours = 900 points
  S[2] = function () {
    var s = '', X = 300, w = 900, h = w / 24, Y = 404;
    s += W.who('Emma', 176, 290, 1.6, { on: 0, now: ['1@emma'] });
    s += t.ter(X, 104, w, 4, 'The log of thirty days', ['Dec 01 05:30:12', 'Dec 02 05:28:40', 'Dec 03 05:41:03', '...'].map(function (q, i) { return [q + (i < 3 ? '  first ticket  ' + t.red('failed: Connection reset') : ''), { on: 2, now: i < 3 ? ['3@reset'] : [], wait: L(2, '@errors', -200) + i * 160 }]; }), { on: 1, wait: '@log' });
    s += t.cell(X, 300, 290, 52, '30 errors, 30 mornings', { on: 2, now: ['2@errors'], wait: '@each' }, 'bad') + t.cell(X + 310, 300, 590, 52, 'The other side threw the connection away', { on: 3, now: ['3@other'], wait: '@other' }, '');
    s += t.tx(X, Y + 0, 'One day', { on: 4, now: [], wait: 0 }, B) + t.cell(X, Y + 14, h * 5.5, 50, 'quiet', { on: 4, now: ['5@quiet'], wait: 0 }, 'q') + t.cell(X + h * 5.5 + 12, Y + 14, h * 18.5 - 12, 50, 'a ticket each second', { on: 4, now: ['4@second'], wait: '@second' }, 'ok') + part('<rect x="' + (X + h * 5.5 + 1) + '" y="' + (Y + 8) + '" width="9" height="62" rx="2" fill="#B4553F"/>', { on: 4, cls: 'keep', wait: '@day' });
    s += t.tx(X + h * 5.5 + 5, Y + 98, '05:30', { on: 4, now: [], wait: '@day' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' });
    s += t.duo(X, 524, w, 'The fault needs a quiet time', 'No test of the team waits so long', { on: 5, now: ['5@fault'], wait: '@fault' }, RED, { on: 5, wait: '@test' });
    return { s: s, dy: 0 };
  };

  // step 3: one call for a taxi
  S[3] = function () {
    var s = '', Y = 356, ord = function (x, n, o, kind) { return t.cell(x, 484, 220, 54, n, o, kind); };
    s += W.who('cu12', 176, 206, 1.35, { on: 1, now: ['1@you'], wait: 0 }, { who: 'cu12' }, 'You') + W.who('cu9', 1104, 206, 1.35, { on: 1, now: ['1@office'], wait: '@office' }, { who: 'cu9' }, 'Taxi office') + t.cell(440, 170, 400, 56, '“A taxi, please”', { on: 1, now: ['1@call'], wait: '@call' }, 'blue');
    s += t.cell(80, Y, 300, 64, 'No answer: 1 minute', { on: 2, now: ['2@minute'], wait: '@minute' }, 'bad') + t.cell(392, Y, 110, 64, 'pause', { on: 3, now: ['3@pause'], wait: '@pause' }, 'q') + t.cell(514, Y, 300, 64, 'You call again', { on: 3, now: ['3@again'], wait: '@call' }, 'blue') + t.cell(840, Y, 360, 64, 'not 1 hour', { on: 2, off: 4, now: ['2@hour'], wait: '@hour' }, 'off');
    s += t.line('M80,' + (Y + 86) + ' H1200', { on: 2, wait: '@minute' }) + t.tx(80, Y - 16, 'You wait, with a limit', { on: 2, now: ['2@limit'], wait: '@limit' }, B);
    s += ord(80, 'Order', { on: 4, off: 5, now: [], wait: '@order' }, 'blue') + ord(514, 'Order', { on: 4, off: 5, now: [], wait: '@if' }, 'blue') + t.cell(900, 484, 300, 54, '2 taxis come', { on: 4, off: 5, now: ['4@two'], wait: '@taxis' }, 'bad');
    s += ord(80, 'Order 12', { on: 5, now: ['5@number'], wait: '@number' }, 'blue') + ord(514, 'Order 12', { on: 5, now: ['5@number'], wait: L(5, '@number', 200) }, 'blue') + t.cell(900, 484, 300, 54, '1 taxi comes', { on: 5, now: ['5@one'], wait: '@one' }, 'ok');
    return { s: s, dy: 6 };
  };

  // step 4: the office and its taxis
  S[4] = function () {
    var s = '', y = function (i) { return 150 + i * 106; }, T3 = [['Driver 1', 'free', 'ok', '@free'], ['Driver 2', 'busy', 'q', '@free'], ['Driver 3', 'broken engine', 'bad', '@broken']];
    s += W.who('cu12', 176, 268, 1.35, { on: 1, now: ['1@you'], wait: 0 }, { who: 'cu12' }, 'You') + W.who('cu9', 560, 268, 1.35, { on: 1, now: ['1@office', '2@office', '4@office'], wait: '@office' }, { who: 'cu9' }, 'Taxi office') + t.arrow('M262,250 H474', 474, 250, 'r', { on: 1, wait: '@office' }) + t.tx(368, 232, 'one number', { on: 1, now: [], wait: '@office' }, { a: 'middle', s: 'font-weight:650' });
    T3.forEach(function (d, i) { s += part(t.hl(820, y(i), 380, 84) + '<rect class="sheet" x="820" y="' + y(i) + '" width="380" height="84" rx="12"/>' + text(844, y(i) + 51, d[0], B), KP({ on: 1, now: i ? [] : ['1@drivers'], wait: L(1, '@drivers', 0) + i * 150 })) + t.cell(976, y(i) + 18, 206, 48, d[1], { on: 2, now: i === 2 ? ['2@broken'] : [], wait: d[3] }, d[2]); });
    s += t.arrow('M650,250 H700 V192 H808', 808, 192, 'r', { on: 3, wait: '@gives' }, '#5C8A67') + t.tx(700, 290, 'a good one', { on: 3, now: [], wait: '@good' }, Object.assign({ a: 'middle' }, G));
    s += t.cell(80, 508, 300, 60, 'One app', { on: 4, now: ['4@app'], wait: '@app' }, 'blue') + t.arrow('M392,538 H468', 468, 538, 'r', { on: 4, wait: '@office' }) + t.cell(480, 508, 300, 60, 'One in the middle', { on: 4, now: ['4@middle'], wait: '@office' }, '') + t.arrow('M792,538 H868', 868, 538, 'r', { on: 4, wait: '@two' }) + t.cell(880, 508, 320, 60, 'Two ticket servers', { on: 4, now: ['4@two'], wait: '@two' }, 'ok');
    return { s: s, dy: 2 };
  };

  // the three places: the app at the left, the balancer in the middle, two servers at the right
  var YA = 200, YB = 410, YM = 305;
  S[5] = function () {
    var s = '', q = function (x, y, n, w) { return N(x, y, n, { on: 4, now: n < 3 ? ['4@' + (n === 1 ? 'first' : 'second')] : [], wait: w }); };
    s += t.sign('service', 150, YM, 84, 'App', { on: 1, now: ['2@app'], wait: 0 }) + t.sign('rack', 1110, YA, 84, 'ticket-a', { on: 1, now: [], wait: 0 }) + t.line('M220,' + YM + ' H520 L760,' + YA + ' H1040', { on: 1, off: 3, wait: 0 }, '#9AA7BF', 4) + part(k.xmark(1110, YA - 54), { on: 1, off: 2, cls: 'keep', wait: '@stop' }) + t.cell(480, 130, 320, 52, 'All customers wait', { on: 1, off: 2, now: ['1@customers'], wait: '@customers' }, 'bad');
    s += t.sign('rack', 1110, YB, 84, 'ticket-b', { on: 2, now: ['2@two'], wait: '@ticket' }) + t.tx(80, YM + 112, 'knows one address', { on: 2, now: [], wait: '@knows' }, { c: 'k' });
    s += t.sign('load-balancer', 640, YM, 96, '10.10.1.2', { on: 3, now: ['3@computer', '5@balancer'], wait: '@computer' }) + t.arrow('M226,' + YM + ' H562', 562, YM, 'r', { on: 3, wait: '@gives' }) + t.arrow('M718,' + (YM - 20) + ' H860 V' + YA + ' H1036', 1036, YA, 'r', { on: 3, wait: '@two' }) + t.arrow('M718,' + (YM + 20) + ' H860 V' + YB + ' H1036', 1036, YB, 'r', { on: 3, wait: '@two' });
    s += q(884, YA - 56, 1, '@first') + q(884, YB + 12, 2, '@second') + q(938, YA - 56, 3, '@starts') + q(938, YB + 12, 4, L(4, '@starts', 250));
    s += t.duo(80, 524, 1120, 'Load balancer', 'It shares the load among the servers', { on: 5, now: ['5@load'], wait: '@load' }, GREEN, { on: 5, wait: '@shares' });
    return { s: s, dy: 2 };
  };

  // step 6: four requests
  S[6] = function () {
    var s = '', A = [['a', '47282'], ['b', '35906'], ['a', '47290'], ['b', '35922']], wt = ['@ticket', '@ticket#2', '@ticket#3', '@ticket#4'];
    s += t.ter(80, 104, 1120, 5, 'Emma’s terminal', [['$ for i in 1 2 3 4; do curl -s http://10.10.1.2:8080/ticket; done', { on: 1, now: ['2@address'], wait: '@sends' }, 0, 0, 's6a', L(1, '@sends', 0), 40]].concat(A.map(function (q, i) { return [t.green('ticket-' + q[0]) + ' GET /ticket from 10.10.2.2:' + q[1] + ', X-Forwarded-For: (none)', { on: 2, now: ['2@word'], wait: L(2, '@answer', -300) + i * 180 }]; })), { on: 1, wait: 0 }, 32);
    A.forEach(function (q, i) { var x = 80 + i * 285; s += part(t.hl(x, 356, 265, 96) + '<rect class="sheet" x="' + x + '" y="356" width="265" height="96" rx="12"/>' + k.known('rack', x + 48, 404, 54) + text(x + 88, 396, 'Request ' + (i + 1), { c: 'k' }) + text(x + 88, 430, 'ticket-' + q[0], B), KP({ on: 3, now: ['3' + wt[i]], wait: wt[i] })); });
    s += t.duo(80, 490, 540, 'The balancer takes turns', 'a, b, a, b', { on: 3, now: ['3@balancer'], wait: '@balancer' }, NAVY, { on: 3, wait: '@turns' }) + t.duo(660, 490, 540, 'The app sees one address', 'It does not know the two servers', { on: 4, now: ['4@app'], wait: '@app' }, NAVY, { on: 4, wait: '@two' });
    return k.typed({ s: s, dy: 2, go: {} }, 4);
  };

  // step 7: the health check
  S[7] = function () {
    var s = '', cell4 = function (y, on, w, v) { return [0, 1, 2, 3].map(function (i) { var bad = v && i % 2; return t.cell(300 + i * 228, y, 216, 56, bad ? 'empty reply' : 'ticket-a', { on: on, now: bad ? ['2@empty'] : [], wait: L(on, w, 0) + i * 130 }, bad ? 'bad' : 'ok'); }).join(''); };
    s += t.sign('rack', 180, 156, 76, 'ticket-b', { on: 1, now: [], wait: 0 }) + part(k.xmark(222, 124), { on: 1, cls: 'keep', wait: '@stops' });
    s += t.tx(300, 138, 'Four requests, directly after the stop', { on: 1, now: [], wait: '@balancer' }, B) + cell4(156, 2, '@second', 1);
    s += t.duo(300, 236, 912 - 12, '“Are you well?”', 'The balancer asks each server, every five seconds', { on: 3, now: ['3@well', '6@question'], wait: '@asks' }, NAVY, { on: 3, wait: '@five' });
    s += t.ter(80, 350, 1120, 2, 'The log of the balancer', [['02:57:22  lb: health check 10.10.2.20:8082: no answer, ' + t.red('1 of 2'), { on: 4, now: ['4@first'], wait: '@first' }], ['02:57:27  lb: health check 10.10.2.20:8082: no answer, ' + t.red('2 of 2, out of the list'), { on: 4, now: ['4@second', '5@two'], wait: '@second' }]], { on: 4, wait: 0 });
    s += t.tx(80, 564, 'After the check', { on: 6, now: [], wait: '@after' }, B) + cell4(528, 6, '@after', 0);
    return { s: s, dy: 2 };
  };

  // step 8: layer 4 and layer 7
  S[8] = function () {
    var s = '', lane = function (y, on, name, to, o) { var z = '';
      z += t.cell(80, y, 180, 60, 'App', { on: on, now: [], wait: 0 }, '') + part('<rect x="260" y="' + (y + 18) + '" width="330" height="24" fill="#DCE7FA" stroke="#8FA9D6" stroke-width="1.7"/>', { on: on, cls: 'keep', wait: 0 }) + [1, 2, 3, 4].map(function (n, i) { return N(500 - i * 64, y + 8, n, { on: on, now: [], wait: L(on, o.w, 0) + i * 120 }); }).join('');
      z += part(t.hl(590, y, 190, 60) + t.box(590, y, 190, 60, '') + text(685, y + 38, name, { a: 'middle', s: 'font-weight:650' }), KP({ on: o.n, now: o.nn, wait: o.nw }));
      return z + to.map(function (q, i) { return t.cell(830 + i * 93, y, 84, 60, q, { on: o.a, now: o.an, wait: L(o.a, o.aw, 0) + i * 130 }, q === 'a' ? 'blue' : 'ok'); }).join(''); };
    s += t.tx(260, 142, 'one connection, four requests', { on: 1, now: ['1@four'], wait: '@four' }, B) + t.tx(830, 142, 'the server of each request', { on: 2, now: [], wait: 0 }, { c: 'k' });
    s += lane(160, 1, 'Layer 4', ['a', 'a', 'a', 'a'], { w: '@four', n: 1, nn: ['3@balancer', '4@layer'], nw: 0, a: 2, an: ['2@ticket'], aw: '@ticket' });
    s += t.duo(80, 246, 540, 'It chooses when a connection opens', 'Then it only passes the bytes on', { on: 3, now: ['3@chooses'], wait: '@chooses' }, NAVY, { on: 3, wait: '@passes' }) + t.duo(660, 246, 540, 'It shares connections', 'ticket-b gets nothing here', { on: 4, now: ['4@shares'], wait: '@shares' }, RED, { on: 4, wait: '@not' });
    s += lane(378, 5, 'Layer 7', ['a', 'b', 'a', 'b'], { w: 0, n: 5, nn: ['5@layer'], nw: 0, a: 5, an: ['5@each'], aw: '@time' });
    s += t.duo(80, 464, 540, 'It reads each request', 'So it can choose each time', { on: 5, now: ['5@reads'], wait: '@reads' }, GREEN, { on: 5, wait: '@chooses' }) + t.duo(660, 464, 540, 'Layer 4 with few long connections', 'One server can get too much work', { on: 6, now: ['6@few'], wait: '@few' }, RED, { on: 6, wait: '@one' });
    return { s: s, dy: 8 };
  };

  // step 9: two connections, and the header
  S[9] = function () {
    var s = '', y = 168;
    s += t.sign('service', 150, y, 76, 'App', { on: 1, now: [], wait: 0 }) + t.sign('load-balancer', 640, y, 76, 'Balancer', { on: 1, now: ['2@balancer'], wait: '@app' }) + t.sign('rack', 1130, y, 76, 'ticket-a', { on: 1, now: [], wait: '@server' });
    s += t.arrow('M212,' + y + ' H576', 576, y, 'r', { on: 1, wait: '@app' }) + t.arrow('M704,' + y + ' H1066', 1066, y, 'r', { on: 1, wait: '@balancer#2' }) + t.tx(394, y - 18, 'connection 1', { on: 1, now: [], wait: '@app' }, { a: 'middle', s: 'font-weight:650' }) + t.tx(886, y - 18, 'connection 2', { on: 1, now: [], wait: '@balancer#2' }, { a: 'middle', s: 'font-weight:650' });
    s += t.tx(394, y + 36, '10.10.1.10', { on: 3, now: ['3@address'], wait: '@real' }, { a: 'middle', s: 'font-weight:650;fill:#1F5F40' }) + t.tx(886, y + 36, '10.10.2.2', { on: 2, now: [], wait: '@caller' }, { a: 'middle', c: 'k' });
    s += t.ter(80, 274, 1120, 4, 'The logs of the servers', [['ticket-a GET /ticket from ' + t.red('10.10.2.2') + ':47282, X-Forwarded-For: (none)', { on: 2, now: ['2@line'], wait: '@log' }], ['ticket-a GET /ticket from ' + t.red('10.10.2.2') + ':47290, X-Forwarded-For: ' + t.red('(none)'), { on: 2, now: ['2@line', '3@not'], wait: L(2, '@log', 200) }], ['ticket-a GET /ticket from 10.10.2.2:33734, X-Forwarded-For: ' + t.green('10.10.1.10'), { on: 4, now: ['4@writes'], wait: '@writes' }], ['ticket-b GET /ticket from 10.10.2.2:58068, X-Forwarded-For: ' + t.red('203.0.113.7') + ', ' + t.green('10.10.1.10'), { on: 5, now: ['5@caller'], wait: '@caller' }]], { on: 2, wait: 0 });
    s += t.duo(80, 480, 540, 'X-Forwarded-For', 'The header with the real address', { on: 5, now: ['5@header'], wait: '@header' }, GREEN, { on: 5, wait: '@called' }) + t.duo(660, 480, 540, '203.0.113.7 is false: the caller wrote it', 'Trust only the last one, from your balancer', { on: 5, now: ['5@trust'], wait: '@write' }, RED, { on: 5, wait: '@trust' });
    return { s: s, dy: 2 };
  };
})();
