/* Steps 17 to 22: the second request, the repair, the full way, when it is important, dos and don'ts, Ivo again. */
(function () {
  var k = KIT, S = k.S, t = k.tn, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  // step 17: two requests in one curl. One scale: 2.03 s = 1,090 points
  S[17] = function () {
    var s = '', TW = 220, Y1 = 308, Y2 = 398;
    s += t.ter(80, 104, 1120, 4, 'On the phone', [['$ U=https://tickets.cityline.test/ticket', { on: 1, now: [], wait: 200 }], ['$ curl -s -o /dev/null -o /dev/null -w "$F" $U $U', { on: 1, now: ['1@two'], wait: '@sends' }], ['name 0.501284  connection 1.001956  key 1.505802  answer ' + t.red('2.026600'), { on: 1, now: [], wait: '@command' }], ['name ' + t.green('0.000015') + '  connection ' + t.green('0.000000') + '  key ' + t.green('0.000000') + '  answer ' + t.green('0.521036'), { on: 2, now: ['2@name', '3@answer'], wait: '@second' }]], { on: 1, wait: 0 });
    s += t.tx(80, Y1 + 40, 'First', { on: 1, now: [], wait: '@command' }, B) + [0, 1, 2, 3].map(function (i) { return t.trip(i, 190 + i * TW, Y1, TW - 4, 64, { on: 1, now: [], wait: L(1, '@command', 0) + i * 120 }, i === 3 ? 'blue' : 'bad'); }).join('') + t.tx(190 + 4 * TW + 12, Y1 + 40, '2.03 s', { on: 1, now: [], wait: '@command' }, R);
    s += t.tx(80, Y2 + 40, 'Second', { on: 1, now: [], wait: '@second' }, B) + t.trip(3, 190, Y2, TW - 4, 64, { on: 3, now: ['3@one'], wait: '@answer' }, 'blue') + t.tx(190 + TW + 12, Y2 + 40, '0.52 s', { on: 3, now: [], wait: '@five' }, G);
    s += t.tx(570, Y2 + 40, 'Name: 0 s', { on: 2, now: [], wait: '@name' }, G) + t.tx(740, Y2 + 40, 'Connection: 0 s', { on: 2, now: [], wait: '@connection' }, G) + t.tx(990, Y2 + 40, 'Key: 0 s', { on: 2, now: [], wait: '@key' }, G);
    s += t.duo(80, 496, 540, 'Keep-alive', 'It stays open for the next request', { on: 4, now: ['4@keep'], wait: '@connection' }, GREEN, { on: 4, wait: '@open' }) + t.duo(660, 496, 540, 'As on the telephone', 'Stay on the line, and only ask', { on: 5, now: ['5@telephone'], wait: '@telephone' }, NAVY, { on: 5, wait: '@stay' });
    return { s: s, dy: 2 };
  };

  // step 18: two forms of the code, and the three trips while Ivo reads
  S[18] = function () {
    var s = '', Y = 452, code = function (x, title, rows, o) { return W.term(x, 104, 550, 62 + 6 * 30, title, o).replace('>zsh</text>', '>Kotlin</text>') + rows.map(function (r, i) { return r ? W.cmd(x + 12, 170 + i * 30, 526, r[0], r[1]) : ''; }).join(''); };
    s += code(80, 'Before', [['fun ticket(): String {', { on: 1, now: [], wait: '@part' }], [t.red('    val client = HttpClient.newHttpClient()'), { on: 1, now: ['2@new'], wait: '@client' }], ['    return client.send(request, ...)', { on: 1, now: ['1@talks'], wait: '@talks' }], ['}', { on: 1, wait: '@part' }]], { on: 1, wait: 0 });
    s += code(650, 'After', [[t.green('val client = HttpClient.newHttpClient()'), { on: 3, now: ['3@one'], wait: '@one' }], [t.green('fun openPage() { client.send(hello, ...) }'), { on: 4, now: ['4@connects'], wait: '@connects' }], null, ['fun ticket(): String {', { on: 3, wait: '@app' }], ['    return client.send(request, ...)', { on: 3, wait: '@app' }], ['}', { on: 3, wait: '@app' }]], { on: 3, wait: '@changes' });
    s += part(label(0, 372, 'A new client for each click: no open connection', null, { left: 80 }), { on: 2, now: ['2@no'], wait: '@no' }) + part(label(0, 372, 'One client keeps its connection', null, { left: 650 }), { on: 3, now: ['3@keeps'], wait: '@keeps' });
    s += t.line('M80,' + (Y + 84) + ' H1200', { on: 4, wait: '@connects' }) + [0, 1, 2].map(function (i) { return t.trip(i, 244 + i * 200, Y, 196, 60, { on: 4, now: [], wait: L(4, '@opens', 0) + i * 200 }, 'ok'); }).join('') + t.trip(3, 976, Y, 196, 60, { on: 5, now: ['5@one'], wait: '@after' }, 'blue');
    s += t.cell(80, Y + 6, 150, 48, 'Open page', { on: 4, now: ['4@opens'], wait: '@opens' }, '') + t.cell(856, Y + 6, 106, 48, 'Click', { on: 4, now: ['4@presses', '5@click'], wait: '@presses' }, '') + t.tx(542, Y + 120, 'while Ivo reads', { on: 5, now: [], wait: '@reads' }, { a: 'middle', s: 'font-weight:650;fill:#1F5F40' }) + t.tx(1074, Y + 120, 'only one trip', { on: 5, now: [], wait: '@only' }, { a: 'middle', s: 'font-weight:650;fill:#1F5F40' });
    return { s: s, dy: 2 };
  };

  // step 19: the map
  S[19] = function () {
    var s = '', y = 380;
    s += W.who('cu21', 150, y, 1.25, { on: 1, now: [], wait: 0 }, { who: 'cu21' }, 'Ivo') + t.sign('router', 640, y, 84, 'Router', { on: 1, now: ['4@router'], wait: 200 }) + t.sign('rack', 1100, y, 84, 'Server', { on: 1, now: [], wait: 400 }) + t.line('M236,' + y + ' H578 M702,' + y + ' H1034', { on: 1, wait: 200 }, '#9AA7BF', 6);
    [['dns', 'DNS: name to IP address', '@dns', 380], ['connection', 'TCP: connection', '@tcp', 290], ['key', 'TLS: key', '@tls', 200]].reduce(function (x, q, i) { s += part(t.hl(x, 104, q[3], 60) + t.box(x, 104, q[3], 60, 'bad') + k.known(q[0], x + 32, 134, 36) + text(x + 60, 142, q[1], R), KP({ on: 2, now: ['2' + q[2]], wait: q[2] })); return x + q[3] + 14; }, 80);
    s += part(t.hl(1006, 104, 194, 60) + t.box(1006, 104, 194, 60, 'blue') + k.known('message', 1038, 134, 36) + text(1066, 142, 'Request', B), KP({ on: 3, now: ['3@request'], wait: '@request' }));
    ['MAC', 'IP', 'Port', 'x9 #q 7f &amp;k'].reduce(function (x, n, i) { var w = [84, 70, 84, 180][i]; s += t.cell(x, 226, w - 4, 52, n, { on: 3, now: i < 3 ? [['3@mac', '3@ip', '3@port'][i]] : [], wait: ['@mac', '@ip', '@port', '@packet'][i] }, i === 3 ? 'ok' : 'blue'); return x + w; }, 200);
    s += t.arrow('M410,290 V352', 410, 352, 'd', { on: 3, wait: '@packet' }) + t.tx(640, 314, 'reads the IP address', { on: 4, now: [], wait: '@reads' }, { a: 'middle', c: 'k' }) + t.arrow('M730,' + (y + 44) + ' H1020', 1020, y + 44, 'r', { on: 4, wait: '@sends' }) + t.tx(868, y + 80, 'new MAC address', { on: 4, now: [], wait: '@next' }, { a: 'middle', c: 'k' });
    s += [['80', 'browser', 'Web pages'], ['443', 'lock', 'With encryption'], ['5432', 'database', 'PostgreSQL']].map(function (q, i) { return part(t.hl(80 + i * 380, 520, 360, 76) + t.box(80 + i * 380, 520, 360, 76, i === 1 ? 'ok' : '') + k.known(q[1], 120 + i * 380, 558, 46) + text(156 + i * 380, 551, 'Port ' + q[0], B) + text(156 + i * 380, 581, q[2], { c: 'k' }), KP({ on: 5, now: i === 1 ? ['5@right'] : [], wait: L(5, '@port', 0) + i * 100 })); }).join('');
    s += t.tx(1196, 500, 'programs on the server', { on: 5, wait: '@port' }, { a: 'end', c: 'k' });
    return { s: s, dy: 2 };
  };

  // step 20: where to look first
  S[20] = function () {
    var s = '', y = function (i) { return 184 + i * 108; }, RR = [['The server is far away, or the signal is weak', 'count the trips', 2, '@far', '@count'], ['Two servers in one building, a trip under 1 ms', 'look at the work', 3, '@building', '@look'], ['One request in an hour', 'no gain', 4, '@one', '@not']];
    ['phone', 'service', 'rack'].forEach(function (n, i) { s += part(t.hl(80 + i * 380, 104, 360, 54) + k.known(n, 112 + i * 380, 131, 42) + text(146 + i * 380, 140, ['An app', 'A service', 'Another service'][i], B), KP({ on: 1, now: [], wait: ['@app', '@service', '@another'][i] })); });
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 90) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="90" rx="12"/>' + text(154, y(i) + 54, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 45, i + 1, { on: r[2], wait: 0 }) + t.cell(900, y(i) + 20, 276, 50, r[1], { on: r[2], wait: r[4] }, i === 2 ? 'q' : 'ok'); });
    s += t.duo(80, 522, 1120, 'An open connection closes after a quiet time', 'So the next request makes a new one', { on: 4, now: ['4@closes'], wait: '@closes' }, NAVY);
    return { s: s, dy: 4 };
  };

  // step 21: dos and don'ts
  S[21] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Measure at the phone', 'The log of the server does not see the way', 1, '@measure', '@log'], ['Use one client for the full app', 'It keeps its connections open', 2, '@use', '@keeps'], ['Connect before the click', 'Then only one trip is left', 3, '@connect', '@only']]);
    col(652, 'Do not', 0, 4, [['A new client for each request', 'It pays again for connection and key', 4, '@make', '@pays'], ['Test only in the office', 'A trip is short there', 5, '@test', '@short'], ['A card number without encryption', 'Each router can read it', 6, '@send', '@router']]);
    return { s: s, dy: 2 };
  };

  // step 22: the three things are there before the click
  S[22] = function () {
    var s = '', X = 300;
    s += W.who('cu21', 170, 236, 1.45, { on: 0, now: ['1@ivo', '2@he'] }, { who: 'cu21' }, 'Ivo');
    s += t.cell(X, 116, 190, 56, 'Ticket page', { on: 1, now: ['1@page'], wait: '@page' }, '') + [0, 1, 2].map(function (i) { return t.trip(i, X + 206 + i * 234, 112, 226, 64, { on: 1, now: [], wait: L(1, '@connects', 0) + i * 180 }, 'ok'); }).join('');
    s += t.cell(X, 206, 190, 56, 'Click', { on: 2, now: ['2@presses'], wait: '@presses' }, '') + t.trip(3, X + 206, 202, 226, 64, { on: 2, now: [], wait: '@button' }, 'blue') + t.cell(X + 440, 206, 200, 56, '0.52 s', { on: 2, now: ['2@half'], wait: '@half' }, 'ok') + t.cell(X + 656, 206, 244, 56, 'Ticket 4711', { on: 2, now: ['2@ticket'], wait: '@ticket' }, 'ok');
    s += t.duo(X, 292, 900, 'The doors are still open', 'Ivo is on his train', { on: 3, now: ['3@doors'], wait: '@doors' }, GREEN, { on: 3, wait: '@open' }, G);
    s += t.ter(80, 410, 1120, 3, 'Your turn', [["$ F='name %{time_namelookup}  connection %{time_connect}'", { on: 4, now: [], wait: '@turn' }], ['$ F="$F  key %{time_appconnect}  answer %{time_total}\\n"', { on: 4, now: [], wait: L(4, '@turn', 300) }], ['$ curl -s -o /dev/null -w "$F" https://example.com/', { on: 4, now: ['4@run'], wait: '@run' }, 0, 2, 's22a', L(4, '@run', 0), 40]], { on: 4, wait: '@your' });
    s += part(label(0, 590, 'Which part is the way?', null, { left: 80 }), { on: 5, now: ['5@way'], wait: '@which' }) + part(label(0, 590, 'Which part is work?', null, { left: 420 }), { on: 5, now: ['5@work'], wait: '@which#2' });
    return k.typed({ s: s, dy: 2, go: {} }, 5);
  };
})();
