/* Steps 10 to 16: the packet on the cable, what a router changes, there and back, the connection, the key, count the trips, four times in one line. */
(function () {
  var k = KIT, S = k.S, t = k.tn, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var dim = function (x) { return '<tspan fill="#8290A8">' + x + '</tspan>'; };

  // step 10: 156 bytes = 1,120 points
  S[10] = function () {
    var s = '', z = 1120 / 156, Y = 368, X = 80, q = [[14, 'MAC', '14', 'mac'], [20, 'IP', '20', 'ip'], [32, 'Ports', '32', 'ports'], [90, 'GET /ticket ...', '90', 'text']], x = X;
    s += t.ter(80, 104, 1120, 6, 'On the phone', [['$ tcpdump -i eth0 -nn -e -v -c 1 "tcp[13] = 24"', { on: 1, now: [], wait: '@tcpdump' }, 0, 0, 's10a', L(1, '@tcpdump', 0), 26],
      [dim('92:04:2f:66:5a:55 > 52:2a:18:df:58:8c, ethertype IPv4 (0x0800), ') + 'length 156' + dim(': ...'), { on: 3, now: ['3@packet'], wait: '@packet' }],
      [t.green('GET /ticket HTTP/1.1'), { on: 2, now: ['2@request'], wait: '@request' }], [t.green('Host: tickets.cityline.test'), { on: 2, wait: '@request' }], [t.green('User-Agent: curl/8.5.0'), { on: 2, wait: '@request' }], [t.green('Accept: */*'), { on: 2, wait: '@request' }]], { on: 1, wait: 0 }, 27);
    q.forEach(function (c, i) { var w = c[0] * z; s += t.cell(x, Y, w - 3, 60, c[1], { on: i === 3 ? 2 : 4, now: i === 3 ? ['2@text'] : ['4@' + c[3], '6@headers'], wait: i === 3 ? '@short' : '@' + c[3] }, i === 3 ? 'ok' : 'blue') + t.tx(x + w / 2, Y + 92, c[2], { on: i === 3 ? 2 : 5, now: [], wait: i === 3 ? '@ninety' : ['@fourteen', '@twenty', '@thirty'][i] }, { a: 'middle', s: 'font-weight:650' }); x += w; });
    s += part('<path d="M80,' + (Y + 104) + ' v8 H' + (80 + 66 * z - 4) + ' v-8" fill="none" stroke="#5F7FB8" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>', { on: 5, cls: 'keep', wait: '@together' });
    s += t.duo(80, 500, 540, '14 + 20 + 32 = 66 bytes', 'Three headers', { on: 5, now: ['5@header'], wait: '@together' }, NAVY, { on: 5, wait: '@together' }) + t.duo(660, 500, 540, 'The router reads some headers', 'It does not need the ticket', { on: 6, now: ['6@router'], wait: '@router' }, NAVY, { on: 6, wait: '@not' });
    s += t.tx(1196, Y - 14, 'the text of the request', { on: 2, wait: '@text' }, { a: 'end', c: 'k' }) + t.tx(80, Y - 14, 'in front of it: 66 bytes more', { on: 3, off: 4, now: [], wait: '@what' }, R);
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };

  // step 11: the packet before the router and behind it
  S[11] = function () {
    var s = '', X1 = 330, X2 = 790, w = 410, y = function (i) { return 180 + i * 72; }, D = [['MAC addresses', '5a:55 to 58:8c', 'fa:1c to 5e:ed', 2, '@mac', 'blue', '@new'], ['IP addresses', '10.10.1.10 to 10.10.2.20', '10.10.1.10 to 10.10.2.20', 3, '@ip', '', '@same'], ['Ports', '57280 to 80', '57280 to 80', 3, '@ports', '', '@same'], ['Text', 'GET /ticket ...', 'GET /ticket ...', 3, '@text', '', '@same'], ['Small number', '64', '63', 4, '@number', 'blue', '@changed']];
    s += part(k.known('phone', X1 + 32, 140, 44) + text(X1 + 66, 149, 'Before the router', B), KP({ on: 1, now: ['1@before'], wait: '@before' })) + part(k.known('rack', X2 + 32, 140, 44) + text(X2 + 66, 149, 'Behind the router', B), KP({ on: 1, now: ['1@behind'], wait: '@behind' }));
    D.forEach(function (d, i) { s += t.tx(80, y(i) + 40, d[0], { on: d[3], now: [], wait: d[4] }, B) + t.cell(X1, y(i), w, 60, d[1], { on: d[3], now: [], wait: d[4] }, '') + t.cell(X2, y(i), w, 60, d[2], { on: d[3], now: [d[3] + d[6]], wait: d[3] === 2 ? '@new' : d[3] === 4 ? '@sixty#2' : d[4] }, d[5] || ''); });
    s += t.duo(80, 552, 1120, 'Each router takes one away', 'At zero, the packet is deleted: no endless circle', { on: 5, now: ['5@each'], wait: '@each' }, NAVY, { on: 5, wait: '@zero' });
    return { s: s, dy: -6 };
  };

  // the line from the phone to the server, with a way there and a way back
  var ends = function (y, o) { return t.sign('phone', 130, y, 72, 'Phone', o) + t.sign('rack', 1150, y, 72, 'Server', o); };
  S[12] = function () {
    var s = '', y = 168, z = 1.8;
    s += ends(y, { on: 1, now: [], wait: 0 }) + t.arrow('M200,140 H1080', 1080, 140, 'r', { on: 2, wait: '@way' }) + t.arrow('M1080,206 H200', 200, 206, 'l', { on: 2, wait: '@back' }, '#5C8A67') + t.tx(640, 130, 'there', { on: 2, now: [], wait: '@way' }, { a: 'middle', s: 'font-weight:650' }) + t.tx(640, 236, 'and back', { on: 2, now: [], wait: '@back' }, { a: 'middle', s: 'font-weight:650' });
    s += t.cell(480, 150, 320, 46, 'One round trip', { on: 3, now: ['3@round'], wait: '@round' }, 'blue');
    s += t.cell(300, 140, 680, 64, '2 seconds: where?', { on: 1, off: 2, now: ['1@where'], wait: '@where' }, 'bad');
    s += t.ter(80, 296, 1120, 4, 'On the phone', [['$ ping -c 3 tickets.cityline.test', { on: 4, now: [], wait: '@measures' }], ['rtt min/avg/max/mdev = 10.523/' + t.green('10.729') + '/10.917/0.161 ms', { on: 5, now: ['5@eleven'], wait: '@eleven' }], ['$ ping -c 3 tickets.cityline.test', { on: 6, now: [], wait: '@platform' }], ['rtt min/avg/max/mdev = 500.533/' + t.red('500.687') + '/500.868/0.137 ms', { on: 6, now: ['6@five'], wait: '@five' }]], { on: 4, wait: '@program' });
    s += t.tx(80, 518, 'Office', { on: 5, now: [], wait: '@office' }, B) + t.cell(230, 488, 11 * z, 44, '', { on: 5, now: [], wait: '@eleven' }, 'ok') + t.tx(230 + 11 * z + 14, 518, '11 ms', { on: 5, now: ['5@eleven'], wait: '@eleven' }, G);
    s += t.tx(80, 578, 'Platform', { on: 6, now: [], wait: '@platform' }, B) + t.cell(230, 548, 501 * z * .93, 44, '', { on: 6, now: [], wait: '@five' }, 'bad') + t.tx(230 + 501 * z * .93 + 14, 578, '501 ms', { on: 6, now: ['6@five'], wait: '@five' }, R);
    s += part(label(640, 268, 'From now on: trip = there and back'), { on: 3, now: ['3@trip'], wait: '@trip' });
    return { s: s, dy: -2 };
  };

  // step 13: lost and mixed packets, numbers for the bytes, two hellos
  S[13] = function () {
    var s = '', P = function (x, n, o, kind) { return t.cell(x, 150, 100, 52, 'part ' + n, o, kind || 'q'); };
    s += t.tx(80, 132, 'Sent', { on: 1, now: [], wait: 0 }, B) + [1, 2, 3].map(function (n, i) { return P(80 + i * 112, n, { on: 1, now: [], wait: i * 120 }); }).join('') + t.arrow('M440,176 H600', 600, 176, 'r', { on: 1, wait: '@lost' });
    s += t.tx(640, 132, 'Received', { on: 1, now: [], wait: '@lost' }, B) + P(640, 3, { on: 1, now: ['1@wrong'], wait: '@come' }, 'bad') + P(752, 1, { on: 1, now: ['1@wrong'], wait: '@come' }, 'bad') + t.cell(864, 150, 100, 52, 'lost', { on: 1, now: ['1@lost'], wait: '@lost' }, 'off');
    s += t.duo(80, 232, 540, 'Each byte gets a number', 'Byte 1 to 1,440, byte 1,441 to 2,880 ...', { on: 2, now: ['2@number'], wait: '@number' }, NAVY) + t.duo(660, 232, 540, 'The other side answers', '“I have all bytes up to 1,440”', { on: 2, now: ['2@other'], wait: '@other' }, NAVY, { on: 2, wait: '@has' });
    s += ends(410, { on: 3, now: [], wait: '@both' }) + t.arrow('M200,388 H1080', 1080, 388, 'r', { on: 4, wait: '@sends' }) + t.cell(520, 346, 240, 38, 'Hello', { on: 4, now: ['4@phone'], wait: '@hello' }, 'blue') + t.arrow('M1080,440 H200', 200, 440, 'l', { on: 4, wait: '@back' }, '#5C8A67') + t.cell(520, 446, 240, 38, 'Hello', { on: 4, now: ['4@server'], wait: '@hello#2' }, 'ok');
    s += t.trip(1, 80, 534, 540, 64, { on: 4, now: ['4@round'], wait: '@round' }, 'bad').replace('>Connection<', '>Trip 2: the connection<') + t.duo(660, 520, 540, 'A connection, with the rules of TCP', 'Both sides count the bytes', { on: 5, now: ['5@connection', '5@tcp'], wait: '@connection' }, GREEN, { on: 5, wait: '@rules' });
    return { s: s, dy: 0 };
  };

  // step 14: who can read the text
  S[14] = function () {
    var s = '', y = 190;
    s += t.sign('phone', 130, y, 76, 'Phone', { on: 1, now: [], wait: 0 }) + t.sign('router', 640, y, 76, 'Router', { on: 1, now: ['1@router'], wait: '@router' }) + t.sign('rack', 1150, y, 76, 'Server', { on: 1, now: [], wait: 0 }) + t.line('M210,' + y + ' H560 M720,' + y + ' H1070', { on: 1, wait: 0 }, '#9AA7BF', 5);
    s += t.cell(262, y - 74, 250, 50, 'card 4242', { on: 2, off: '5@change', now: ['2@bank'], wait: '@number' }, 'bad') + t.cell(262, y - 74, 250, 50, 'x9 #q 7f &amp;k', { on: 5, now: ['5@text'], wait: '@change' }, 'ok');
    s += t.cell(768, y - 74, 250, 50, 'card 4242', { on: 2, off: '5@change', now: [], wait: '@number' }, 'bad') + t.cell(768, y - 74, 250, 50, 'x9 #q 7f &amp;k', { on: 5, now: [], wait: '@change' }, 'ok');
    s += t.duo(440, 284, 400, 'The router can read it', 'It sees the card number', { on: 1, off: '5@change', now: ['1@read'], wait: '@read' }, RED, { on: 2, off: '5@change', wait: '@card' }) + t.duo(440, 284, 400, 'The router sees only signs', 'They mean nothing to it', { on: 5, now: ['5@only'], wait: '@change' }, GREEN, { on: 5, wait: '@only' });
    s += part(k.known('key', 130, 326, 52) + text(168, 335, 'Key', B), KP({ on: 3, now: ['3@key', '4@key'], wait: '@key' })) + part(k.known('key', 1060, 326, 52) + text(1098, 335, 'Key', B), KP({ on: 3, now: ['3@key', '4@key'], wait: '@key' }));
    s += t.trip(2, 80, 414, 540, 64, { on: 3, now: ['3@round'], wait: '@costs' }, 'bad').replace('>Key<', '>Trip 3: the key<') + t.duo(660, 400, 540, 'They never send the key itself', 'So no router can read it', { on: 4, now: ['4@never'], wait: '@never' }, NAVY, { on: 4, wait: '@no' });
    s += t.duo(80, 516, 540, 'Encryption, with the rules of TLS', 'Only the two ends can read the text', { on: 6, now: ['6@encryption'], wait: '@encryption' }, GREEN, { on: 6, wait: '@rules' }) + t.duo(660, 516, 540, 'Port 443', 'Web pages with encryption', { on: 7, now: ['7@port'], wait: '@port' }, NAVY, { on: 7, wait: '@four' });
    return { s: s, dy: 2 };
  };

  // step 15 and 16: 500 ms = 270 points
  var TW = 270, trips = function (y, h, o, last, sub) { return [0, 1, 2, 3].map(function (i) { return t.trip(i, 80 + i * TW, y, TW - 4, h, o(i), i === 3 ? 'blue' : 'bad', sub); }).join('') + part('<rect x="' + (80 + 4 * TW) + '" y="' + y + '" width="10.8" height="' + h + '" rx="2" fill="#2F7D55"/>', KP(last)); };
  S[15] = function () {
    var s = '', Y = 150;
    s += t.tx(80, Y - 20, 'On the platform', { on: 1, now: [], wait: 0 }, B) + trips(Y, 84, function (i) { return { on: i === 3 ? 2 : 1, now: [['1@name', '1@connection', '1@key', '2@request'][i]], wait: ['@name', '@connection', '@key', '@request'][i] }; }, { on: 3, now: [], wait: '@work' }, '500 ms');
    s += t.tx(1196, Y + 118, '20 ms of work', { on: 3, now: ['3@work'], wait: '@work' }, { a: 'end', s: 'font-weight:650;fill:#1F5F40' });
    s += t.duo(80, 292, 540, '4 x 500 + 20 = 2,020 ms', 'Four trips, and the work', { on: 3, now: ['3@four'], wait: '@four' }, RED, { on: 3, wait: '@trips' }) + t.duo(660, 292, 540, 'Tom measured 2,029 ms', 'It fits', { on: 4, now: ['4@tom'], wait: '@tom' }, NAVY, { on: 4, wait: '@tom' }, G);
    s += t.tx(80, 438, 'In the office', { on: 5, now: [], wait: '@office' }, B) + [0, 1, 2, 3].map(function (i) { return t.cell(80 + i * 7.5, 454, 6.5, 52, '', { on: 5, now: [], wait: '@four' }, i === 3 ? 'blue' : 'bad'); }).join('') + part('<rect x="111" y="454" width="10.8" height="52" rx="2" fill="#2F7D55"/>', { on: 5, cls: 'keep', wait: '@four' }) + t.tx(140, 488, '4 x 11 = 44 ms, and 20 ms of work: nobody sees it', { on: 5, now: ['5@nobody'], wait: '@forty' }, B);
    s += t.duo(80, 528, 1120, 'The next click', 'If the phone still knows the name: three trips', { on: 6, now: ['6@next'], wait: '@name' }, NAVY, { on: 6, wait: '@next' });
    return { s: s, dy: 2 };
  };

  var OUT = function (a, o) { return o.map(function (q, i) { return q ? dim(['name ', '  connection ', '  key ', '  answer '][i]) + t.red(a[i]) : dim(['name ', '  connection ', '  key ', '  answer '][i]) + a[i]; }).join(''); };
  S[16] = function () {
    var s = '', Y = 372, M = ['0.50 s', '1.00 s', '1.51 s', '2.03 s'], at = [[2, '@half'], [2, '@one'], [3, '@one'], [3, '@two']];
    s += t.ter(80, 104, 1120, 4, 'On the phone', [["$ F='name %{time_namelookup}  connection %{time_connect}'", { on: 1, now: [], wait: 200 }], ['$ F="$F  key %{time_appconnect}  answer %{time_total}\\n"', { on: 1, now: [], wait: 500 }], ['$ curl -s -o /dev/null -w "$F" https://tickets.cityline.test/ticket', { on: 1, now: ['1@curl'], wait: '@curl' }, 0, 2, 's16a', L(1, '@curl', 200), 30], ['name 0.501606  connection 1.002381  key 1.508075  answer 2.029117', { on: 1, now: ['2@name', '3@key'], wait: '@prints' }]], { on: 1, wait: 0 });
    s += trips(Y, 84, function (i) { return { on: at[i][0], now: [['2@name', '2@connection', '3@key', '3@answer'][i]], wait: ['@name', '@connection', '@key', '@answer'][i] }; }, { on: 5, now: [], wait: '@work' }, '+ 0.5 s');
    s += t.tx(80, Y - 20, 'start', { on: 2, now: ['4@start'], wait: '@name' }, { c: 'k' }) + M.map(function (m, i) { return t.tx(80 + (i + 1) * TW - 4, Y - 20, m, { on: at[i][0], now: [], wait: at[i][1] }, { a: 'end', s: 'font-weight:650' }); }).join('');
    s += t.duo(80, 496, 540, 'Each number counts from the start', 'So each step is half a second more', { on: 4, now: ['4@each'], wait: '@number' }, NAVY, { on: 4, wait: '@half' }) + t.duo(660, 496, 540, 'The server: 20 ms', 'Only here, in the last step', { on: 5, now: ['5@server'], wait: '@server' }, GREEN, { on: 5, wait: '@last' }, G);
    return k.typed({ s: s, dy: 2, go: {} }, 5);
  };
})();
