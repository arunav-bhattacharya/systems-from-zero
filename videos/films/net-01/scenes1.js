/* Steps 2 to 9: 20 ms and two seconds, the telephone, stay on the line, name and number, ports, packets, the router, the number of a card. */
(function () {
  var k = KIT, S = k.S, t = k.tn, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 2: the log of the server, and the time on the phone. 2,029 ms = 900 points, 20 ms = 8.9
  S[2] = function () {
    var s = '', X = 300, w = 900;
    s += W.who('Tom', 176, 290, 1.6, { on: 0, now: ['1@tom', '3@tom', '5@he'] });
    s += part(t.hl(X, 104, w, 84) + '<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="84" rx="14"/>' + k.known('phone', X + 46, 146, 50) + text(X + 86, 139, 'Cityline', B) + text(X + 86, 169, 'People buy train tickets with this app', { c: 'k' }), KP({ on: 1, off: '2@message', now: ['1@cityline'], wait: '@cityline' }));
    s += part(t.hl(X, 104, w, 84) + '<rect class="sheet" x="' + X + '" y="104" width="' + w + '" height="84" rx="14"/>' + k.known('message', X + 46, 146, 50) + text(X + 86, 139, 'Message from a passenger', B) + text(X + 86, 169, 'On the platform, a ticket needs two seconds', { c: 'k' }), KP({ on: 2, now: ['2@message'], wait: '@message' }));
    s += t.ter(X, 208, w, 4, 'The log of the server', ['02:20:52', '02:20:54', '02:20:56', '02:20:56'].map(function (q, i) { return [q + ' /ticket 200 ' + t.green('20 ms'), { on: 3, now: i === 3 ? ['4@twenty'] : [], wait: L(3, '@line', -200) + i * 160 }]; }), { on: 3, wait: '@opens' });
    s += t.tx(X, 424, 'The same ticket, measured on the phone', { on: 5, now: [], wait: '@measures' }, B) + t.cell(X, 440, w, 56, '2,029 ms', { on: 5, now: ['5@two'], wait: '@two' }, 'bad') + part('<rect x="' + X + '" y="440" width="9" height="56" rx="2" fill="#2F7D55"/>', { on: 5, cls: 'keep', wait: '@two' });
    s += t.duo(X, 520, 440, 'The server: 20 ms', 'It is quick', { on: 4, now: ['4@quick'], wait: '@twenty' }, GREEN, { on: 4, wait: '@quick' }, G) + t.duo(X + 460, 520, 440, 'On the way: 2,009 ms', 'Where does this time go?', { on: 6, now: ['6@lost'], wait: '@lost' }, RED, { on: 6, wait: '@where' });
    return { s: s, dy: 0 };
  };

  // the four parts of one call, on one scale. K: the widths
  var K = [150, 176, 168, 56], KN = ['Number', 'Hello', 'Language', 'Ask'], KI = ['find', 'phone', 'key', 'message'];
  var call = function (x, y, o, h, from) { var s = ''; K.forEach(function (w, i) { if (i < (from || 0)) return; var q = o(i), c = t.C[i === 3 ? 'ok' : 'bad']; s += part(t.hl(x, y, w - 6, h) + t.box(x, y, w - 6, h, i === 3 ? 'ok' : 'bad', 7) + text(x + (w - 6) / 2, y + h / 2 + 8.4, KN[i], { a: 'middle', s: 'font-weight:650;fill:' + c[2] }), KP(q)); x += w; }); return s; };
  // step 3: one call, from near
  S[3] = function () {
    var s = '', X = [80, 380, 700, 1010], Wd = [288, 308, 298, 190], A = ['Look for the number', 'Dial, and say hello', 'A secret language', 'Ask'], on = [2, 3, 4, 5], at = ['@look', '@dial', '@language', '@ask'];
    s += W.who('cu20', 176, 206, 1.35, { on: 1, now: ['1@you'], wait: 0 }, { who: 'cu20' }, 'You') + W.who('cu17', 1104, 206, 1.35, { on: 1, now: ['1@shop'], wait: '@shop' }, { who: 'cu17' }, 'The shop');
    s += t.cell(400, 160, 480, 60, '“When do you close today?”', { on: 1, now: ['1@question', '5@ask'], wait: '@when' }, 'blue') + t.cell(540, 238, 200, 48, '“At eight”', { on: 5, now: [], wait: '@answer' }, 'ok');
    A.forEach(function (a, i) { s += part(t.hl(X[i], 372, Wd[i], 108) + t.box(X[i], 372, Wd[i], 108, i === 3 ? 'ok' : 'bad') + k.known(KI[i], X[i] + 38, 426, 44) + text(X[i] + 70, 434, a, { s: 'font-weight:650;fill:' + t.C[i === 3 ? 'ok' : 'bad'][2] }), KP({ on: on[i], now: [on[i] + at[i]], wait: at[i] })); });
    s += t.line('M80,510 H1200', { on: 2, wait: '@look' }) + t.tx(80, 544, 'time', { on: 2, wait: '@look' }, { c: 'k' });
    s += part('<path d="M84,500 v-6 M994,500 v-6" stroke="#C07F6E" stroke-width="3"/>' + text(539, 544, 'before the question: long', { a: 'middle', s: 'font-weight:650;fill:#8E4636' }), KP({ on: 6, now: ['6@three'], wait: '@three' })) + t.tx(1105, 544, 'short', { on: 6, now: ['6@short'], wait: '@short' }, { a: 'middle', s: 'font-weight:650;fill:#1F5F40' });
    return { s: s, dy: 6 };
  };

  // step 4: end the call, or stay on the line
  S[4] = function () {
    var s = '', Y1 = 156, Y2 = 356, X2 = 650;
    s += t.tx(80, Y1 - 20, 'You end the call after each question', { on: 1, now: ['1@ended'], wait: '@ended' }, B) + call(80, Y1, function (i) { return { on: 1, now: [], wait: 200 + i * 150 }; }, 64);
    s += part(k.xmark(637, Y1 + 32), { on: 1, cls: 'keep', wait: '@ended' });
    s += t.cell(X2, Y1, 544, 64, 'Your second question?', { on: 1, off: 2, now: ['1@second'], wait: '@second' }, 'blue');
    s += call(X2, Y1, function (i) { return { on: 2, now: i < 3 ? ['2@again'] : [], wait: ['@number', '@hello', '@secret', L(2, '@secret', 500)][i] }; }, 64) + t.tx(80, Y1 + 100, 'first question', { on: 1, wait: '@first' }, { c: 'k' }) + t.tx(X2, Y1 + 100, 'second question: all of it again', { on: 2, wait: '@again' }, { c: 'k' });
    s += t.tx(80, Y2 - 20, 'You stay on the line', { on: 3, now: ['3@stay'], wait: '@stay' }, B) + call(80, Y2, function (i) { return { on: 3, now: [], wait: L(3, '@stay', 0) + i * 100 }; }, 64) + t.line('M627,' + (Y2 + 32) + ' H645', { on: 3, wait: '@line' }, '#5C8A67', 4);
    s += t.cell(X2, Y2, 50, 64, 'Ask', { on: 3, now: ['3@ask'], wait: '@ask' }, 'ok') + t.tx(X2, Y2 + 100, 'second question: only ask', { on: 3, wait: '@only' }, G);
    s += t.duo(80, 500, 1120, 'The app of Ivo ends the call after each click', 'Now look at the same four parts in the network', { on: 4, now: ['4@app'], wait: '@app' }, RED, { on: 4, wait: '@now' });
    return { s: s, dy: 6 };
  };

  // step 5: the name, the number, the server with the names
  S[5] = function () {
    var s = '', X = 300;
    s += W.who('cu21', 176, 230, 1.4, { on: 1, now: ['1@ivo'], wait: 0 }, { who: 'cu21' }, 'Ivo');
    s += t.cell(X, 116, 400, 56, 'tickets.cityline.test', { on: 1, now: ['1@name'], wait: '@name' }, 'blue') + t.tx(X, 204, 'a name', { on: 1, wait: '@name' }, { c: 'k' });
    s += t.arrow('M712,144 H838', 838, 144, 'r', { on: 2, wait: '@send' }) + part(t.hl(850, 104, 350, 80) + '<rect class="sheet" x="850" y="104" width="350" height="80" rx="12"/>' + k.known('network', 894, 144, 48) + text(930, 138, 'The network', B) + text(930, 168, 'sends only to numbers', { c: 'k' }), KP({ on: 2, now: ['2@number'], wait: '@network' }));
    s += t.cell(850, 204, 350, 50, 'IP address: a number', { on: 3, now: ['3@ip'], wait: '@ip' }, 'ok');
    s += part(t.hl(X, 282, 340, 128) + '<rect class="sheet" x="' + X + '" y="282" width="340" height="128" rx="12"/>' + k.known('dns', X + 50, 346, 58) + text(X + 92, 340, 'Name server', B) + text(X + 92, 372, 'knows the numbers', { c: 'k' }), KP({ on: 4, now: ['4@server', '6@dns'], wait: '@server' })) + t.sheet(680, 282, 520, 128, { on: 4, now: ['5@number'], wait: '@which' });
    [['tickets.cityline.test', '10.10.2.20'], ['maps.cityline.test', '10.10.2.21']].forEach(function (r, i) { s += t.tx(704, 332 + i * 48, r[0], { on: 4, now: [], wait: L(4, '@which', 0) + i * 200 }) + t.tx(1176, 332 + i * 48, r[1], { on: 5, now: i ? [] : ['5@ten'], wait: i ? '@own' : '@ten' }, { a: 'end', s: 'font-weight:650;fill:#1F5F40' }); });
    s += t.ter(X, 430, 900, 2, 'On the phone', [['$ getent ahostsv4 tickets.cityline.test | head -1', { on: 4, now: [], wait: '@which' }], [t.green('10.10.2.20') + '      STREAM tickets.cityline.test', { on: 5, now: ['5@answer'], wait: '@answer' }]], { on: 4, wait: '@server' });
    s += part(label(0, 590, 'Trip 1: the name (DNS)', null, { left: X, icon: 'dns' }), { on: 6, now: ['6@first'], wait: '@first' });
    return { s: s, dy: 0 };
  };

  // step 6: one computer with three doors
  S[6] = function () {
    var s = '', X = 470, y = function (i) { return 176 + i * 104; }, D = [[22, 'shell', 'Remote login'], [80, 'browser', 'Web pages'], [5432, 'database', 'PostgreSQL']];
    s += part('<rect class="hl" x="464" y="98" width="742" height="404" rx="18"/><rect class="sheet" x="' + X + '" y="104" width="730" height="392" rx="14"/>' + k.known('rack', X + 44, 138, 44) + text(X + 78, 147, 'One computer: 10.10.2.20', B), KP({ on: 1, now: ['1@computer'], wait: 0 }));
    D.forEach(function (d, i) {
      s += part(t.hl(X + 220, y(i), 480, 84) + t.box(X + 220, y(i), 480, 84, '') + k.known(d[1], X + 266, y(i) + 42, 50) + text(X + 306, y(i) + 51, d[2], B), KP({ on: 1, now: i ? [['', '2@web', '2@database'][i]] : [], wait: L(1, '@many', 0) + i * 200 }));
      s += t.cell(X + 24, y(i) + 16, 172, 52, 'Port ' + d[0], { on: 3, now: i ? [['', '4@eighty', '4@five'][i]] : [], wait: L(3, '@number', 0) + i * 160 }, i === 1 ? 'ok' : '');
    });
    s += t.cell(80, 214, 260, 56, 'The request', { on: 2, now: ['2@request'], wait: '@which' }, 'blue') + t.arrow('M350,242 H456', 456, 242, 'r', { on: 2, off: 5, wait: '@request' }) + t.tx(403, 220, '?', { on: 2, off: 5, now: [], wait: '@request' }, { a: 'middle', s: 'font-size:30px;font-weight:700;fill:#8E4636' });
    s += t.arrow('M210,278 V322 H482', 482, 322, 'r', { on: 5, wait: '@lead' }, '#5C8A67') + t.tx(80, 356, '10.10.2.20, port 80', { on: 5, now: [], wait: '@port' }, G);
    s += t.duo(80, 520, 1120, '10.10.2.20 and port 80', 'One program on one computer', { on: 5, now: ['5@together'], wait: '@port' }, GREEN, { on: 5, wait: '@one' }, G);
    return { s: s, dy: 0 };
  };

  // step 7: one long block, or small packets
  S[7] = function () {
    var s = '', Y1 = 150, Y2 = 348, lane = function (y, o) { return part('<path d="M80,' + y + ' H1200 M80,' + (y + 76) + ' H1200" stroke="#B9C6DC" stroke-width="2.4" stroke-linecap="round"/>', Object.assign({ cls: 'keep' }, o)); }, w = 84, x = function (i) { return 1110 - i * 90 - (i > 3 ? 110 : 0); };
    s += lane(Y1, { on: 1, wait: 0 }) + t.tx(80, Y1 - 16, 'The cable', { on: 1, now: ['2@cable'], wait: 0 }, B) + t.tx(1200, Y1 - 16, 'or a radio signal', { on: 2, now: [], wait: '@radio' }, { a: 'end', c: 'k' }) + t.cell(300, Y1 + 10, 884, 56, 'A large picture, one long block', { on: 1, now: ['1@large', '3@long'], wait: '@large' }, 'q') + t.pk(190, Y1 + 38, 'ticket', { on: 1, off: '3@ticket', now: ['1@phone'], wait: 0 }) + t.pk(190, Y1 + 38, 'ticket', { on: 3, now: ['3@ticket'], wait: '@ticket' }, 'bad') + t.tx(138, Y1 + 106, 'it waits', { on: 3, now: [], wait: '@wait' }, R);
    s += t.arrow('M1040,' + (Y1 + 100) + ' H1200', 1200, Y1 + 100, 'r', { on: 1, wait: 300 }) + t.tx(1024, Y1 + 108, 'to the server', { on: 1, wait: 300 }, { a: 'end', c: 'k' });
    s += lane(Y2, { on: 4, wait: '@cuts' }) + t.tx(80, Y2 - 16, 'The same picture in packets', { on: 4, now: ['4@packet'], wait: '@cuts' }, B);
    for (var i = 0; i < 10; i++) { var lost = i === 6, xx = x(i); s += t.cell(xx, Y2 + 10, w, 56, '' + (i + 1), { on: 4, off: lost ? '7@lost' : undefined, now: [], wait: L(4, '@small', -200) + i * 90 }, 'q'); if (lost) s += t.cell(xx, Y2 + 10, w, 56, '', { on: 7, now: [], wait: '@lost' }, 'off') + part(k.xmark(xx + w / 2, Y2 + 38), { on: 7, cls: 'keep', wait: '@lost' }); }
    s += t.cell(x(3) - 106, Y2 + 10, 100, 56, 'ticket', { on: 6, now: ['6@ticket'], wait: '@ticket' }, 'blue') + t.cell(100, Y2 + 10, 84, 56, '7', { on: 7, now: ['7@one'], wait: '@sends' }, 'ok');
    s += t.duo(80, 470, 540, '14,400 bytes = 10 packets', 'At most about 1,450 bytes in each', { on: 5, now: ['5@ten'], wait: '@bytes' }, NAVY) + t.duo(660, 470, 540, 'Packet 7 is lost', 'Only packet 7 goes out again', { on: 7, now: ['7@lost'], wait: '@lost' }, NAVY, { on: 7, wait: '@only' }, G);
    return { s: s, dy: 4 };
  };

  // the way: phone, two cables, router in the middle, server
  var way = function (y, o, names) { return t.sign('phone', 150, y, 84, 'Phone', o(0)) + t.sign('router', 640, y, 84, names || 'Router', o(1)) + t.sign('rack', 1130, y, 84, 'Server', o(2)); };
  var cable = function (x1, x2, y, o) { return part('<path d="M' + x1 + ',' + y + ' H' + x2 + '" stroke="#9AA7BF" stroke-width="9" stroke-linecap="round"/><path d="M' + x1 + ',' + (y - 2) + ' H' + x2 + '" stroke="#DCE4F1" stroke-width="2.6" stroke-linecap="round"/>', Object.assign({ cls: 'keep' }, o)); };
  S[8] = function () {
    var s = '', y = 260;
    s += part('<rect class="hl" x="74" y="130" width="532" height="270" rx="20"/><rect x="80" y="136" width="520" height="258" rx="16" fill="#EAF1FC"/>' + text(104, 172, 'Network 1', B), KP({ on: 2, now: [], wait: '@two' })) + part('<rect x="680" y="136" width="520" height="258" rx="16" fill="#E6F2EC"/>' + text(1176, 172, 'Network 2', { a: 'end', s: 'font-weight:650' }), KP({ on: 2, now: [], wait: '@two' }));
    s += way(y, function (i) { return i === 1 ? { on: 2, now: ['2@computer', '4@router'], wait: '@computer' } : { on: 1, now: ['1@phone'], wait: i * 150 }; }, 'Router');
    s += t.tx(640, y + 10, '?', { on: 1, off: '2@computer', now: [], wait: '@how' }, { a: 'middle', s: 'font-size:64px;font-weight:700;fill:#8E4636' });
    s += cable(216, 578, y, { on: 2, wait: '@networks' }) + cable(702, 1064, y, { on: 2, wait: '@networks' });
    s += t.pk(400, y, 'ticket', { on: 3, off: '3@gives', now: [], wait: '@takes' }) + t.pk(880, y, 'ticket', { on: 3, now: ['3@other'], wait: '@gives' });
    s += t.duo(80, 440, 540, 'Router', 'A computer in two networks', { on: 4, now: ['4@router'], wait: '@router' }, NAVY) + t.duo(660, 440, 540, 'On the internet: 10 routers or more', 'In Tom’s small copy: one', { on: 4, now: ['5@tom'], wait: '@ten' }, NAVY, { on: 5, wait: '@tom' });
    return { s: s, dy: 8 };
  };

  // step 9: four cards. The short form of the MAC address is its end, as in the log
  S[9] = function () {
    var s = '', y = 184;
    s += way(y, function (i) { return { on: 0, now: i === 1 ? ['1@router'] : [] }; }) + cable(216, 578, y, { on: 0 }) + cable(702, 1064, y, { on: 0 });
    [[242, '5a:55', 0], [548, '58:8c', 1], [732, 'fa:1c', 0], [1038, '5e:ed', 2]].forEach(function (c, i) { s += part(t.hl(c[0] - 48, y - 62, 96, 44) + t.box(c[0] - 48, y - 62, 96, 44, c[2] ? 'blue' : '') + text(c[0], y - 32, c[1], { a: 'middle', s: 'font-weight:650' }) + '<path d="M' + c[0] + ',' + (y - 16) + ' V' + (y - 6) + '" stroke="#8FA9D6" stroke-width="3"/>', KP({ on: 2, now: ['2@number'].concat(c[2] === 1 ? ['3@number'] : c[2] === 2 ? ['4@number'] : []), wait: L(2, '@number', -200) + i * 160 })); });
    s += t.tx(395, y - 32, 'cable 1', { on: 1, now: ['1@first'], wait: '@first' }, { a: 'middle', c: 'k' }) + t.tx(885, y - 32, 'cable 2', { on: 1, wait: '@first' }, { a: 'middle', c: 'k' });
    s += t.tx(80, 306, 'Above: the last 4 characters of each MAC address', { on: 2, now: [], wait: '@mac' }, { c: 'k' });
    s += t.tx(80, 356, 'The packet says:', { on: 1, now: [], wait: '@names' }, B) + t.tx(560, 356, 'on cable 1', { on: 1, now: [], wait: '@names' }, { a: 'middle', s: 'font-weight:650' }) + t.tx(980, 356, 'on cable 2', { on: 1, now: [], wait: '@names' }, { a: 'middle', s: 'font-weight:650' });
    s += t.tx(80, 412, 'IP address, the end', { on: 1, now: [], wait: '@end' }) + t.cell(370, 378, 380, 54, '10.10.2.20', { on: 1, now: ['5@ip'], wait: '@end' }, 'ok') + t.cell(790, 378, 380, 54, '10.10.2.20', { on: 1, now: ['5@ip'], wait: '@end' }, 'ok');
    s += t.tx(80, 478, 'MAC address, next card', { on: 2, now: [], wait: '@mac' }) + t.cell(370, 444, 380, 54, '58:8c, the router', { on: 3, now: ['3@number', '5@mac'], wait: '@number' }, 'blue') + t.cell(790, 444, 380, 54, '5e:ed, the server', { on: 4, now: ['4@number', '5@mac'], wait: '@number' }, 'blue');
    s += t.duo(80, 524, 1090, 'MAC address: new on each cable', 'IP address: the same on the full way', { on: 5, now: ['5@new'], wait: '@new' }, NAVY, { on: 5, wait: '@same' });
    return { s: s, dy: 0 };
  };
})();
