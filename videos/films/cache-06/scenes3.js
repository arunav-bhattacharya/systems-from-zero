/* Steps 19 to 27: many ends in one minute, the word nothing, a new price, five ways, eight o'clock again, the map, when not, dos and don'ts, the page is there. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, M = t.M, RC = t.rc, MID = { a: 'middle', s: 'font-weight:650' }, K20 = t.k20, K20M = Object.assign({ a: 'middle' }, t.k20), RY = M.ry + 44;
  var box = function (x, y, w, n, name, o) { return part(t.hl(x, y, w, 76) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="76" rx="14"/>' + k.known(n, x + 36, y + 38, 44) + text(x + 68, y + 46, name, B), KP(o)); };

  // step 19: 1 minute = 15.6 points, 10,000 pages = 228 points
  S[19] = function () {
    var s = '', T = function (m) { return 120 + m * 15.6; }, y = 410, z = .0228, i, V = [878, 799, 852, 850, 846, 791, 828, 800, 832, 849, 802, 861];
    s += part(k.known('redis', 104, 130, 44), KP({ on: 1, now: [], wait: '@redis' })) + t.cell(142, 106, 400, 48, 'Redis starts again: it is empty', { on: 1, now: ['1@empty'], wait: '@redis' }, 'blue');
    s += t.line('M' + T(0) + ',' + y + ' H' + T(68), { on: 1, wait: '@evening' }, '#9AA7BF', 3) + part([0, 10, 20, 30, 40, 50, 60].map(function (q) { return '<path class="own" d="M' + T(q) + ',' + (y - 4) + ' v9" stroke="#9AA7BF" stroke-width="3"/>' + text(T(q), y + 30, q ? q + ' min' : '0', K20M); }).join(''), KP({ on: 1, now: [], wait: '@evening' }));
    s += t.cell(T(0), y - 228, 15, 228, '', { on: 2, now: ['2@pages'], wait: '@minute' }, 'blue') + t.tx(T(1) + 10, y - 190, '10,000 pages in one minute', { on: 2, now: [], wait: '@pages' }, B) + t.line('M' + T(2) + ',' + (y - 60) + ' H' + T(58) + ' m-10,-8 l10,8 l-10,8', { on: 2, wait: '@ends' }, '#5F7FB8', 3) + t.cell(T(24), y - 84, 200, 48, 'EX 3600', { on: 2, off: '7@random', now: ['2@hour'], wait: '@ends' }, '');
    s += t.cell(T(60), y - 228, 15, 228, '', { on: 3, off: '7@random', now: ['3@same'], wait: '@end' }, 'bad') + t.tx(T(59) - 30, y - 190, '10,000 ends', { on: 3, off: '7@random', now: [], wait: '@end' }, Object.assign({ a: 'end' }, R));
    s += t.cell(80, 454, 1120, 42, 'The lock does not help: 10,000 different pages', { on: 4, now: ['4@different'], wait: '@not' }, 'bad');
    s += t.cell(80, 502, 400, 42, '10,000 / 60 = 167 in a second', { on: 5, now: ['5@seventy'], wait: '@hundred' }, 'bad') + t.cell(500, 502, 440, 42, '', { on: 6, now: [], wait: '@all' }, '') + t.cell(500, 502, 440 * 167 / 500, 42, '167', { on: 6, now: ['6@third'], wait: '@third' }, 'bad') + t.tx(956, 531, 'of 500: all it can do', { on: 6, now: [], wait: '@all' }, { s: 'font-size:22px;font-weight:650' });
    s += t.cell(T(60), y - 228, 15, 228, '', { on: 7, now: [], wait: '@random' }, 'off') + t.cell(T(24) - 50, y - 84, 300, 48, 'EX 3240 to 3960', { on: 7, now: ['7@random'], wait: '@random' }, 'ok') + V.map(function (v, i) { return part('<rect class="own" x="' + T(54 + i) + '" y="' + (y - v * z) + '" width="13.400" height="' + v * z + '" rx="2" fill="#8CC7A3" stroke="#2F7D55" stroke-width="1.300"/>', KP({ on: 7, now: [], wait: L(7, '@between', i * 90) })); }).join('');
    s += t.cell(80, 550, 540, 42, 'a random end, from minute 54 to 66', { on: 7, now: ['7@sixty'], wait: '@between' }, 'ok') + t.cell(640, 550, 560, 42, 'about 830 in a minute, 14 in a second', { on: 8, now: ['8@fourteen'], wait: '@eight' }, 'ok') + t.cell(80, 598, 1120, 42, 'jitter = a random part', { on: 9, now: ['9@jitter'], wait: '@jitter' }, 'blue');
    return { s: s, dy: 0 };
  };

  S[20] = function () {
    var F = t.flights('s20'), s = '', y = 242;
    s += t.sheet(80, 104, 1120, 66, { on: 1, now: ['1@mail'], wait: '@mail' }) + part(k.known('mail9', 116, 137, 44) + text(150, 145, 'An old mail:', B) + '<text x="300" y="145" style="font-weight:650;fill:#2E5FB4;text-decoration:underline">Tickets for concert 999</text>', KP({ on: 1, now: [], wait: '@mail' })) + t.cell(780, 112, 400, 50, 'this concert does not exist', { on: 1, now: ['1@exist'], wait: '@not' }, 'bad');
    s += box(230, y - 38, 200, 'rack', 'server 1', { on: 1, now: [], wait: 0 }) + box(520, y - 38, 340, 'redis', 'Redis', { on: 1, now: [], wait: 0 }) + box(960, y - 38, 240, 'database', 'Database', { on: 1, now: [], wait: 0 }) + t.ph(112, y, 1.1, { on: 1, now: [], wait: '@link' }) + part('<circle class="own" cx="112" cy="248" r="15" fill="#4F7FCB" fill-opacity=".28" stroke="#2E5FB4" stroke-width="2.400"/>', { on: 1, off: 2, cls: 'keep', wait: L(1, '@link', 500) }); F.add(1, L(1, '@link', 800), t.qd('bad'), 'M140,' + y + ' H222', 420);
    F.add(2, L(2, '@redis', -250), t.qd('bad'), 'M436,' + y + ' H512', 340); s += t.slot(770, y, { on: 2, off: '4@stores', wait: '@nothing' }, 'nothing') + t.slot(1080, y + 62, { on: 2, wait: '@nothing#2' }, 'no row'); F.add(2, L(2, '@database', -300), t.qd('bad'), 'M330,286 C340,330 900,340 1000,288', 560);
    s += t.line('M330,282 C340,326 900,338 1006,284', { on: 2, off: '4@no', wait: '@database' }, '#C4674F', 2.6) + [['Redis: nothing', '@redis', ''], ['database: no row', '@database', ''], ['so the program puts nothing into Redis', '@puts', 'bad']].map(function (q, i) { return t.num(100, 387 + i * 76, i + 1, { on: 2, off: 3, wait: q[1] }) + t.cell(136, 360 + i * 76, 1064, 54, q[0], { on: 2, off: 3, now: ['2' + q[1]], wait: q[1] }, q[2]); }).join('');
    [0, 1, 2].forEach(function (i) { s += t.ph(112 + i * 64, 400, 1, { on: 3, off: '4@concert', now: [], wait: L(3, '@each', i * 200) }, 'bad') + t.ph(112 + i * 64, 400, 1, { on: 4, now: [], wait: '@concert' }, 'ok') + t.cell(80 + i * 378, 456, 364, 96, 'tap ' + (i + 1) + ': 1 question', { on: 3, off: 4, now: [], wait: L(3, '@each', i * 260) }, 'bad'); F.add(3, L(3, '@tap', i * 260), t.qd('bad'), 'M330,286 C340,330 900,340 1000,288', 620); });
    s += t.cell(300, 374, 900, 50, 'each tap: one more question to the database', { on: 3, off: '4@concert', now: ['3@question'], wait: '@question' }, 'bad') + t.cell(300, 374, 900, 50, 'each tap ends at Redis: no question to the database', { on: 4, now: [], wait: '@concert' }, 'ok');
    s += t.ter(80, 446, 724, 2, 'Victor’s laptop, a test Redis: redis-cli', [[RC(t.rq('SET concert:999 "&lt;no such concert&gt;" EX 60')), { on: 4, now: ['4@stores'], wait: '@stores' }], ['OK', { on: 4, now: [], wait: L(4, '@stores', 500) }]], { on: 4, now: [], wait: 0 }, 28);
    s += t.cell(664, y - 21, 184, 42, 'no such concert', { on: 4, now: ['4@sign'], wait: '@no' }, 'ok', { s: 'font-size:21px;font-weight:650;fill:#1F5F40' }) + t.cell(520, 292, 340, 44, 'the next tap ends here', { on: 4, now: [], wait: '@concert' }, 'ok'); F.add(4, L(4, '@concert', 200), t.qd('ok'), 'M436,' + y + ' H512', 340);
    s += t.two(820, 446, 380, 118, 'only 60 seconds', 'then a new concert can be seen', { on: 5, now: ['5@sixty'], wait: '@sixty' }, 'blue', [26, 22]);
    s += t.cell(80, 584, 1120, 50, 'names on the internet: a “no” is stored too, for a short time', { on: 6, now: ['6@stored'], wait: '@names' }, '');
    return F.out({ s: s, dy: 2 }, 6);
  };

  S[21] = function () {
    var F = t.flights('s21'), s = '', y = 142, V = function (x, w, v, o, kind) { return t.cell(x, 196, w, 48, v, o, kind); }, DX = 960, RX = 520;
    s += box(230, 104, 200, 'rack', 'server 1', { on: 0, now: [] }) + box(RX, 104, 340, 'redis', 'Redis', { on: 0, now: [] }) + box(DX, 104, 240, 'database', 'Database', { on: 0, now: [] });
    s += V(RX, 340, '45 euros', { on: 1, off: '2@writes', now: [], wait: '@forty' }, '') + V(DX, 240, '45 euros', { on: 1, off: '2@writes', now: [], wait: '@forty' }, '') + t.cell(80, 262, 256, 48, '45 euros  →  48 euros', { on: 1, now: ['1@eight'], wait: '@eight' }, 'blue');
    var a, toD = 'M350,186 C400,344 900,344 1060,258', toR = 'M436,142 H512'; F.add(2, L(2, '@program'), t.qd(), toD, 700);
    s += V(DX, 240, '48 euros', { on: 2, now: ['2@price'], wait: '@writes' }, 'ok') + V(RX, 340, '45 euros: old', { on: 2, off: '2@deletes', now: [], wait: '@writes' }, 'bad'); F.add(2, L(2, '@then', 200), t.qd(), toR, 380);
    s += V(RX, 340, 'nothing', { on: 2, off: 4, now: ['2@deletes'], wait: '@deletes' }, 'off') + W.chip(RX, 272, 340, t.green('DEL') + ' concert:7', { on: 2, now: [], wait: '@deletes' });
    s += t.ph(112, y, 1, { on: 3, now: ['3@phone'], wait: '@phone' }) + t.ph(112, y, 1, { on: 3, now: [], wait: L(3, '@sees', 200) }, 'ok'); s += t.cell(80, 352, 1120, 64, 'until now: all phones only read', { on: 1, off: 2, now: ['1@read'], wait: '@read' }, '') + t.cell(80, 438, 1120, 64, 'now: the price changes, and the copy in Redis does not know it', { on: 1, off: 2, now: ['1@price'], wait: '@price' }, 'blue');
    F.add(3, L(3, '@phone'), t.qd('ok'), 'M140,142 H222', 340); F.add(3, L(3, '@finds'), t.qd('ok'), toR, 320); a = F.add(3, L(3, '@loads', -260), t.qd('ok'), toD, 420); a = F.add(3, a, t.pgG(), 'M1060,262 C900,344 400,344 350,196', 560); var a2 = F.add(3, a + 40, t.pgG(), 'M440,142 H510', 320), a3 = F.add(3, Math.max(a2, L(3, '@sees', -300)), t.pgG(), 'M222,142 H150', 300);
    s += V(RX, 340, '48 euros', { on: 3, now: ['3@price'], wait: a2 }, 'ok');
    [['write the new price into the database', 2, '@writes'], ['delete the copy in Redis', 2, '@deletes'], ['the next phone: nothing in Redis, so it loads the new price', 3, '@nothing']].forEach(function (q, i) { s += t.num(100, 384 + i * 86, i + 1, { on: q[1], off: 4, wait: q[2] }) + t.cell(136, 352 + i * 86, 1064, 64, q[0], { on: q[1], off: 4, now: [q[1] + q[2]], wait: q[2] }, i > 1 ? 'ok' : 'blue'); });
    // the replay: two changes, and their copies come in the wrong order
    var P = function (x, yy, v, o, kind) { return t.cell(x, yy, 240, 44, v, o, kind); };
    s += t.cell(80, 334, 1120, 44, 'And when the program writes the new price into Redis too?', { on: 4, now: ['4@why'], wait: '@why' }, 'blue') + t.tx(360, 412, 'first', { on: 4, now: [], wait: '@two' }, MID) + t.tx(640, 412, 'then', { on: 4, now: [], wait: '@two' }, MID);
    s += t.tx(80, 453, 'Database', { on: 4, now: [], wait: '@two' }, B) + P(240, 424, '48 euros', { on: 4, now: [], wait: '@two' }, '') + P(520, 424, '50 euros', { on: 4, now: [], wait: '@changes' }, 'ok') + t.tx(80, 507, 'Redis', { on: 4, now: [], wait: '@arrive' }, B) + P(240, 478, '50 euros', { on: 4, now: ['4@wrong'], wait: '@wrong' }, '') + P(520, 478, '48 euros', { on: 4, now: ['4@wrong'], wait: L(4, '@order', -100) }, 'bad');
    s += t.two(800, 424, 400, 98, 'the old price stays', 'for up to one hour', { on: 5, now: ['5@stays'], wait: '@stays' }, 'bad', [25, 23]);
    s += t.cell(80, 542, 1120, 48, 'two deletes: the place is empty, in each order', { on: 6, now: ['6@empty'], wait: '@two' }, 'ok') + t.cell(80, 600, 1120, 44, 'a small gap stays: another lesson closes it', { on: 6, now: ['6@gap'], wait: '@gap' }, 'off', { s: 'font-weight:650;fill:#4A5670' });
    return F.out({ s: s, dy: 0 }, 6);
  };

  // step 22: five cards. In each one the way of the data: p = the program, c = the cache, d = the database
  S[22] = function () {
    var s = '', X = [200, 540, 880], w = 320, H = 200, IC = { p: 'rack', c: 'cache', d: 'database' };
    var card = function (i, y, name, way, a, b, o, good) { var x = X[i], n = way.length, q = function (j) { return x + w / 2 + (j - (n - 1) / 2) * 92; }, h = ''; for (var j = 0; j < n; j++) { h += k.known(IC[way[j]], q(j), y + 84, 42); if (j) h += '<path class="own" d="M' + (q(j - 1) + 28) + ',' + (y + 84) + ' H' + (q(j) - 29) + ' m-8,-7 l8,7 l-8,7" fill="none" stroke="#5F7FB8" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>'; }
      return part(t.hl(x, y, w, H) + (good ? '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '" rx="14" fill="#F4FBF7" stroke="#3F8F5F" stroke-width="2.600"/>' : '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '" rx="14"/>') + text(x + w / 2, y + 38, name, MID) + h + text(x + w / 2, y + 144, a, { a: 'middle', s: 'font-size:22px;fill:#22304F' }) + text(x + w / 2, y + 174, b, { a: 'middle', s: 'font-size:22px;fill:#22304F' }), KP(o)); };
    s += t.cell(200, 104, 1000, 50, '“Use a cache” can mean five different things', { on: 1, now: ['1@five'], wait: '@use' }, '') + t.two(80, 170, 108, 200, 'Who', 'loads?', { on: 1, now: ['1@loads', '2@read'], wait: '@loads' }, 'blue', [23, 23]) + t.two(80, 386, 108, 200, 'Who', 'writes?', { on: 1, now: ['1@writes', '4@write'], wait: '@writes' }, 'blue', [23, 23]);
    s += [[0, 170], [1, 170], [0, 386], [1, 386], [2, 386]].map(function (q, i) { return part('<rect class="own" x="' + X[q[0]] + '" y="' + q[1] + '" width="' + w + '" height="' + H + '" rx="14" fill="#F9FBFE" stroke="#B4C0D6" stroke-width="1.600" stroke-dasharray="7 6"/>' + text(X[q[0]] + w / 2, q[1] + 112, '' + (i + 1), { a: 'middle', s: 'font-size:34px;font-weight:650;fill:#8794AE' }), KP({ on: 1, off: [2, 3, 4, 5, 6][i] + (i % 2 || i === 4 ? '@cache' : '@your'), now: [], wait: L(1, '@five', i * 120) })); }).join('');
    s += card(0, 170, 'Your program loads', 'pd', 'and it puts the copy', 'as in the shop of Victor', { on: 2, now: ['2@loads'], wait: '@your' }, 1) + card(1, 170, 'read-through', 'pcd', 'the cache loads', 'the copy itself', { on: 3, now: ['3@read'], wait: '@cache' });
    s += card(0, 386, 'Your program writes', 'pd', 'the database,', 'and deletes the copy', { on: 4, now: ['4@deletes'], wait: '@your' }, 1) + card(1, 386, 'write-through', 'pcd', 'first the database,', 'then the cache says OK', { on: 5, now: ['5@through'], wait: '@cache' }) + card(2, 386, 'write-behind', 'pcd', 'the cache says OK at once', 'and writes later', { on: 6, now: ['6@behind'], wait: '@cache' });
    s += part(k.known('cache', 912, 200, 34) + text(938, 208, '= the cache, like Redis', { s: 'font-size:21px;fill:#4A5670' }), KP({ on: 3, now: [], wait: '@cache' }));
    s += part('<path class="own" d="M1096,436 l-11,20 h10 l-6,20 l17,-25 h-10 l6,-15 Z" fill="#B4553F" stroke="#fff" stroke-width="2"/>', { on: 7, cls: 'keep', wait: '@crashes' }) + t.cell(880, 594, 320, 48, 'a crash: the change is lost', { on: 7, now: ['7@lost'], wait: '@lost' }, 'bad', { s: 'font-size:22.5px;font-weight:650;fill:#8E4636' }) + t.cell(200, 594, 660, 48, 'write-behind is quick, but not for money', { on: 7, now: ['7@money'], wait: '@money' }, 'bad');
    return { s: s, dy: 0 };
  };

  // step 23: 5,000 questions = 280 points, 10 s = 200 points
  S[23] = function () {
    var s = '', Q = 480, T = 920, row = function (y, a, b, nq, tq, n, sec, on, w1, w2, kind) { var o = function (w, now) { return { on: on, now: now || [], wait: w }; }, f = kind === 'ok' ? G : R; return t.tx(280, y + (b ? 24 : 39), a, { on: 1, now: [on + w1], wait: '@eight' }, B) + (b ? t.tx(280, y + 53, b, { on: 1, now: [on + w1], wait: '@eight' }, B) : '') + t.cell(Q, y, Math.max(2, n * .056), 60, '', o(w2), kind) + t.tx(Q + Math.max(2, n * .056) + 14, y + 39, nq, o(w2, [on + w2]), f) + t.cell(T, y, sec * 20, 60, '', o(w2), kind) + t.tx(T + sec * 20 + 24, y + 39, tq, o(w2), f); };
    s += t.crowd('', { on: 1, off: '2@waits', wait: '@five' }) + t.crowd('bad', { on: 2, off: 3, now: [], wait: '@waits' }) + t.crowd('', { on: 3, off: 4, wait: 0 }) + t.crowd('ok', { on: 4, now: [], wait: 0 }) + t.lab({ on: 1, now: ['1@phones'], wait: '@five' });
    s += t.tx(Q, 138, 'questions to the database', { on: 1, now: [], wait: '@eight' }, K20) + t.tx(T, 138, 'the last phone', { on: 1, now: [], wait: '@eight' }, K20) + t.line('M280,154 H1200', { on: 1, wait: '@eight' }, '#C3CEE0', 2);
    s += row(184, 'nothing', '', '5,000', '10 s', 5000, 10, 2, '@nothing', '@five', 'bad') + row(284, 'a list in', 'each server', '4', '0.3 s', 4, .3, 3, '@list', '@four', 'ok') + row(384, 'the list', 'and the lock', '1', '0.3 s', 1, .3, 3, '@lock', '@one', 'ok');
    s += t.cell(80, 500, 1120, 64, 'both times: all phones have the page after 0.3 s', { on: 4, now: ['4@third'], wait: '@after' }, 'ok');
    return { s: s, dy: 10 };
  };

  S[24] = function () {
    var F = t.flights('s24'), s = '', i, a, st = function (i, n, o) { return t.num(98 + i * 283, 490, i + 1, { on: o.on, wait: o.wait }) + t.cell(122 + i * 283, 464, 235, 52, n, o, 'blue', { s: 'font-size:22.5px;font-weight:650;fill:#22304F' }); };
    s += t.svs({ on: 0, now: ['1@server'] }) + t.rd({ on: 0, now: ['1@redis'] }) + t.db({ on: 0, now: [] }) + t.crowd('', { on: 0, off: '4@read', now: [] }) + t.lab({ on: 0, now: [] }) + t.crowd('ok', { on: 4, now: [], wait: '@read' });
    for (i = 0; i < 4; i++) { s += t.list(i, '', { on: 0, now: [] }) + t.list(i, 'concert:7', { on: 2, off: '4@read', now: [], wait: L(2, '@each', i * 90) }); F.add(1, L(1, '@asks', i * 110), t.qd(), t.toR(i), 560); if (i !== 2) F.add(4, L(4, '@same', -300 + i * 80), t.qd('ok'), t.fromR(i), 560); }
    s += st(0, 'ask Redis', { on: 1, now: ['1@asks'], wait: '@asks' }) + t.copy(M.cx, RY, { on: 1, off: 2, now: ['1@page'], wait: '@page' }, 'ok') + t.slot(M.cx, RY, { on: 2, off: '3@puts', wait: 0 }, 'nothing');
    F.add(2, L(2, '@server#2', 0), t.qd('blue'), t.toR(2), 560); s += t.wayl(t.toR(2), { on: 2, wait: '@one#2' }, 'blue') + st(1, 'one gets the lock', { on: 2, now: ['2@lock'], wait: '@lock' }) + t.lock(M.lx, RY, 'server-3', { on: 2, off: '4@read', now: ['2@lock'], wait: '@gets' });
    F.add(3, L(3, '@asks'), t.qd('ok'), t.toD(2), 560); s += t.wayl(t.toD(2), { on: 3, wait: '@asks' }, 'ok', 3) + t.cell(M.dx, 166, M.dw, 52, '1 question', { on: 3, now: [], wait: '@asks' }, 'ok') + st(2, 'load the page', { on: 3, now: ['3@asks'], wait: '@asks' });
    a = F.add(3, L(3, '@asks', 640), t.copyG(), t.pageS(2), 420); a = F.add(3, Math.max(a, L(3, '@puts')), t.copyG(), t.pageR(2), 560); s += t.copy(M.cx, RY, { on: 3, now: ['3@page', '4@page'], wait: a }, 'ok') + st(3, 'put: a random end', { on: 3, now: ['3@random'], wait: '@random' });
    s += t.cell(80, 540, 1120, 64, 'all others wait, and then they read the same page', { on: 4, now: ['4@wait'], wait: '@wait' }, 'ok');
    return F.out({ s: s, dy: 6 }, 4);
  };

  S[25] = function () {
    var s = '', y = 104, T = function (m) { return 712 + m * 6.6; }, i;      // from 7:50 to 9:02, 1 minute = 6.6 points
    s += t.sheet(80, y, 560, 366, { on: 1, now: ['1@phone'], wait: 0 }) + t.num(118, y + 40, 1, { on: 1, wait: 0 }) + t.tx(148, y + 48, 'One phone in a minute', { on: 1, now: [], wait: 0 }, B);
    for (i = 0; i < 4; i++) s += t.ph(150 + i * 138, y + 130, 1.1, { on: 1, now: [], wait: L(1, '@one', i * 130) }, 'ok') + t.tx(150 + i * 138, y + 196, 'minute ' + (i + 1), { on: 1, now: [], wait: L(1, '@minute', i * 130) }, K20M);
    s += t.cell(104, y + 222, 512, 50, 'nobody else waits', { on: 1, now: ['1@nobody'], wait: '@nobody' }, '') + t.cell(104, y + 288, 512, 54, 'no lock: it has no work here', { on: 1, now: ['1@no'], wait: '@no' }, 'off', { s: 'font-weight:650;fill:#4A5670' });
    s += t.sheet(660, y, 540, 366, { on: 2, now: ['2@moment'], wait: 0 }) + t.num(698, y + 40, 2, { on: 2, wait: 0 }) + t.tx(728, y + 48, 'You know the busy moment', { on: 2, now: [], wait: 0 }, B);
    s += t.line('M' + T(0) + ',' + (y + 190) + ' H1184', { on: 2, wait: '@moment' }, '#9AA7BF', 3) + part('<path class="own" d="M' + T(10) + ',' + (y + 84) + ' V' + (y + 190) + '" stroke="#2E5FB4" stroke-width="3" stroke-dasharray="6 5"/>' + text(T(10) + 12, y + 106, '8:00: the sale', { s: 'font-size:22px;font-weight:650' }), KP({ on: 2, now: [], wait: '@moment' }));
    s += t.cell(T(5), y + 134, 65 * 6.6, 46, 'the copy is there', { on: 3, now: ['3@nothing'], wait: '@eight' }, 'ok') + t.tx(T(5), y + 222, '7:55: load', { on: 3, now: ['3@load'], wait: '@eight' }, MID) + t.tx(T(70) + 4, y + 222, '9:00: the end', { on: 3, now: [], wait: '@end' }, Object.assign({}, MID, { a: 'end' })) + t.cell(684, y + 288, 492, 54, 'nothing ends at eight', { on: 3, now: ['3@nothing'], wait: '@nothing' }, 'ok');
    s += t.cell(80, 490, 550, 60, 'begin with: ask, load, put', { on: 4, now: ['4@ask'], wait: '@ask' }, 'ok') + t.cell(650, 490, 550, 60, 'a lock: only where many ask', { on: 4, now: ['4@lock'], wait: '@lock' }, 'blue');
    return { s: s, dy: 14 };
  };

  S[26] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Give each copy an end', 'It does not know that the truth changed', 1, '@give', '@because'], ['Add a random part to the end', 'Copies start together, and end together', 2, '@add', '@because'], ['Let one request load for all', 'All others only repeat the same work', 3, '@let', '@because']]);
    col(652, 'Do not', 0, 4, [['Use a lock without an end', 'A crashed server never deletes it', 4, '@use', '@because'], ['Delete a lock without a look at the name', 'It can belong to another server', 5, '@delete', '@because'], ['Take the free tickets from a cache', 'An old number promises too much', 6, '@take', '@because']]);
    return { s: s, dy: 2 };
  };

  // step 27: the page of the opening again, and the pot with its ring of cups
  S[27] = function () {
    var F = t.flights('s27'), a, s = '', y = 104, PX = 300, pw = 330, c = k.tokd;
    s += W.who('cu8', 170, 236, 1.5, { on: 0, now: ['1@david'] }, { who: 'cu8' }, 'David') + t.cell(80, 318, 196, 48, '8:00', { on: 1, now: ['1@eight'], wait: '@eight' }, 'blue');
    s += t.sheet(PX, y, pw, 300, { on: 0, now: ['1@page'] }) + part('<path class="own" d="M' + (PX + 1) + ',' + (y + 44) + ' V' + (y + 14) + ' a13,13 0 0 1 13,-13 H' + (PX + pw - 14) + ' a13,13 0 0 1 13,13 V' + (y + 44) + ' Z" fill="#E2EAF8"/>' + text(PX + 22, y + 31, 'Ticketbox', B), KP({ on: 0, now: [] }));
    s += t.tx(PX + 22, y + 84, 'Concert 7', { on: 1, now: [], wait: '@page' }, { s: 'font-size:27px;font-weight:700' }) + t.tx(PX + 22, y + 118, 'City Hall, 45 euros', { on: 1, now: [], wait: '@page' }, { s: 'font-size:23px' }) + t.cell(PX + 22, y + 138, pw - 44, 46, 'in less than 0.5 s', { on: 1, now: ['1@half'], wait: '@less' }, 'ok') + t.cell(PX + 22, y + 196, pw - 44, 46, 'Buy', { on: 1, now: ['3@buy'], wait: '@page' }, 'blue') + t.tx(PX + pw / 2, y + 278, '2 seats are free', { on: 3, now: ['3@two'], wait: L(3, '@two', 500) }, Object.assign({}, G, { a: 'middle' }));
    // the tap on Buy goes through a server to the database, and the answer comes back the same way
    s += part('<circle class="own" cx="560" cy="' + (y + 222) + '" r="17" fill="#4F7FCB" fill-opacity=".28" stroke="#2E5FB4" stroke-width="2.400"/>', { on: 3, off: '3@asks', cls: 'keep', wait: '@taps' }) + box(700, y + 182, 200, 'rack', 'server 1', { on: 3, off: 4, now: ['3@server'], wait: '@server' }) + t.wayl('M636,' + (y + 220) + ' H692', { on: 3, off: 4, wait: '@server' }, 'ok', 3) + t.wayl('M906,' + (y + 220) + ' C960,' + (y + 220) + ' 990,' + (y + 176) + ' 1046,' + (y + 176), { on: 3, off: 4, wait: '@asks' }, 'ok', 3);
    F.add(3, L(3, '@server', 100), t.qd('ok'), 'M630,' + (y + 220) + ' H692', 360); a = F.add(3, L(3, '@asks'), t.qd('ok'), 'M906,' + (y + 220) + ' C960,' + (y + 220) + ' 990,' + (y + 176) + ' 1046,' + (y + 176), 480); F.add(3, L(3, '@two', -500), t.qd('ok'), 'M1046,' + (y + 176) + ' C990,' + (y + 176) + ' 960,' + (y + 220) + ' 906,' + (y + 220), 420); F.add(3, L(3, '@two', 60), t.qd('ok'), 'M692,' + (y + 220) + ' H630', 360); s += '';
    s += t.sheet(650, y, 300, 300, { on: 2, off: '3@server', now: [], wait: 0 }) + part(t.ringG(800, y + 150, 116, 116, 18, 1.9, 1), KP({ on: 2, off: '3@server', now: ['2@phones'], wait: '@all' })) + t.sheet(650, y, 300, 300, { on: 4, now: [], wait: 0 }) + part(t.ringG(800, y + 150, 116, 116, 18, 1.9, 1), KP({ on: 4, now: [], wait: 0 })) + t.cell(970, y, 230, 64, '1 question', { on: 2, now: ['2@one'], wait: '@one' }, 'ok') + t.tx(1085, y + 96, 'for this page', { on: 2, now: [], wait: '@page' }, K20M);
    s += part(k.known('database', 1085, y + 176, 62) + text(1085, y + 238, 'Database', MID), KP({ on: 3, now: ['3@database'], wait: '@server' })) + t.cell(970, y + 254, 230, 46, '2 seats are free', { on: 3, now: ['3@seats'], wait: L(3, '@two', -700) }, 'ok', { s: 'font-size:22px;font-weight:650;fill:#1F5F40' });
    [['before: 10 seconds, and sold out', 'now: less than 0.5 seconds', 1, '@less'], ['before: 5,000 questions', 'now: 1 question', 2, '@one']].forEach(function (q, i) { var o = { on: q[2], off: 4, now: [], wait: q[3] }; s += t.cell(80, 428 + i * 70, 550, 58, q[0], o, 'off', { s: 'font-weight:650;fill:#4A5670' }) + t.cell(650, 428 + i * 70, 550, 58, q[1], Object.assign({}, o, { now: [q[2] + q[3]] }), 'ok'); });
    s += t.cell(80, 568, 1120, 58, 'free seats: always from the database, never from the copy', { on: 3, off: 4, now: ['3@copy'], wait: '@copy' }, 'blue');
    s += t.cell(80, 424, 190, 50, 'Your turn', { on: 4, now: ['4@turn'], wait: '@turn' }, 'blue') + t.cell(290, 424, 910, 50, 'Which copy in your app do all people ask for?', { on: 4, now: ['4@copy'], wait: '@which' }, '') + t.cell(290, 486, 910, 50, 'Its end: can it fall on a busy moment, such as 8:00?', { on: 5, now: ['5@end'], wait: '@end' }, '') + part(k.known('timeout', 230, 511, 50), KP({ on: 5, now: [], wait: '@hour' }));
    s += W.ide(80, 550, 1120, 94, 'Java, with the library Caffeine', { on: 6, wait: 0 }) + W.src(92, 622, 1096, 1, 'String page = cache.get(key, load);  ' + c.c('// one loads, the others wait'), { on: 6, now: ['6@caffeine'], wait: '@let' });
    return F.out({ s: s, dy: 0 }, 6);
  };
})();
