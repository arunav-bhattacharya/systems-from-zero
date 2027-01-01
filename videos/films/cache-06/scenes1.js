/* Steps 2 to 9: the parts of the shop, the office kitchen (3 to 5), the evening of the database, ask load put, four reads, the end of a copy. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, M = t.M, K = t.K;
  var PAGE = ['Concert 7', 'City Hall', '45 euros'], RC = t.rc, MID = { a: 'middle', s: 'font-weight:650' };
  // the typed lines: the commands of redis-cli have their prompt and colours here
  ['SET concert:7 "Concert 7, City Hall, 45 euros" EX 3600'].forEach(function (q) { k.LINES[q] = t.rq(q); });

  S[2] = function () {
    var F = t.flights('s2'), s = '', X = 860, Y = 462, at, row = function (i, w) { return t.tx(X + 24, Y + 72 + i * 36, PAGE[i], { on: 3, now: [], wait: w }, { s: 'font-size:23px' }); };
    s += W.who('Victor', 150, 172, .85, { on: 0, now: ['1@victor'] }) + t.cell(80, 470, 440, 50, 'Ticketbox sells tickets', { on: 1, now: ['1@ticketbox'], wait: '@ticketbox' }, '');
    s += t.ph(150, 320, 1.15, { on: 2, now: ['2@phone'], wait: '@phone' }) + t.svs({ on: 2, now: ['2@servers', '5@servers'], w0: L(2, '@four') }, 110) + t.cell(540, 470, 290, 50, 'server: a computer', { on: 2, now: ['2@computer'], wait: '@computer' }, 'blue');
    F.add(2, L(2, '@server'), t.qd(), 'M184,320 C260,320 300,' + t.sY(1) + ' 388,' + t.sY(1), 800); s += t.wayl('M184,320 C260,320 300,' + t.sY(1) + ' 388,' + t.sY(1), { on: 2, wait: L(2, '@server', 500) }, 'off');
    s += t.sheet(X, Y, 340, 182, { on: 3, now: ['3@page', '4@page'], wait: '@page' }) + t.tx(X + 24, Y + 34, 'The page', { on: 3, now: [], wait: '@page' }, B) + row(0, '@name') + row(1, '@hall') + row(2, '@price') + t.db({ on: 3, now: ['3@database', '4@it'], wait: '@database' });
    s += t.cell(M.dx + 20, M.dy + 128, 150, 38, '200 ms', { on: 4, now: ['4@two'], wait: '@two' }, 'blue') + t.line('M1105,456 V418', { on: 3, wait: '@keeps' }, '#9AA7BF', 3);
    at = F.add(5, L(5, '@servers'), t.copyG('ok'), t.pageS(1), 520); s += t.copy(690, t.sY(1), { on: 5, off: 6, now: [], wait: at }, 'ok'); at = F.add(5, Math.max(at + 250, L(5, '@copy')), t.copyG('ok'), t.pageR(1), 620);
    s += t.rd({ on: 5, now: ['5@redis'], wait: '@keep' }) + t.slot(M.cx, M.ry + 44, { on: 5, wait: '@keep' }) + t.copy(M.cx, M.ry + 44, { on: 5, now: [], wait: at }, 'ok') + t.cell(800, M.ry + 22, 180, 44, '1 ms', { on: 5, now: ['5@one'], wait: '@one' }, 'ok');
    s += t.cell(540, 532, 290, 50, '212 tickets are free', { on: 6, now: ['6@tickets'], wait: '@tickets' }, 'blue') + t.cell(80, 532, 440, 50, 'an old copy: seats that are gone', { on: 7, off: 8, now: ['7@promises'], wait: '@promises' }, 'bad') + t.cell(540, 594, 290, 50, 'only from the database', { on: 7, now: ['7@server'], wait: '@server' }, 'ok');
    var d = t.toD(1), back = '<g class="own"><rect x="-32" y="-17" width="64" height="34" rx="8" fill="#DDF0E5" stroke="#79AF8E" stroke-width="1.800"/></g>' + text(0, 7.6, '212', { a: 'middle', s: 'font-size:22px;font-weight:650;fill:#1F5F40' }), ph = 'M184,320 C260,320 300,' + t.sY(1) + ' 388,' + t.sY(1); F.add(7, L(7, '@tap'), t.qd('ok'), ph, 620);
    s += t.arrow(d, 1000, M.dy + 88, 'r', { on: 7, wait: '@server' }, '#3F8F5F'); at = F.add(7, Math.max(L(7, '@asks'), L(7, '@tap', 800)), t.qd('ok'), d, 560); at = F.add(7, at + 250, back, t.fromD(1).replace('M998', 'M960').replace('790,', '830,'), 560); F.add(7, at + 100, back, 'M352,' + t.sY(1) + ' C300,' + t.sY(1) + ' 260,320 210,320', 560);
    s += t.tx(80, 569, 'the page', { on: 8, now: [], wait: '@page' }, B) + t.cell(218, 540, 220, 42, '', { on: 8, now: [], wait: '@page' }, 'bad') + t.tx(450, 569, '200 ms', { on: 8, now: [], wait: '@slow' }, R) + t.tx(80, 627, 'free tickets', { on: 8, now: [], wait: '@question' }, B) + t.cell(218, 598, 2.2, 42, '', { on: 8, now: [], wait: '@question' }, 'ok') + t.tx(250, 627, 'less than 1 ms', { on: 8, now: ['8@quick'], wait: '@quick' }, G);
    return F.out({ s: s, dy: 2 }, 8);
  };

  // ---- the kitchen. Below it, a second row: a scale of minutes, or what the voice says
  var z0 = { on: 0, now: [] };
  S[3] = function () {
    var s = t.DEF, X = 300, go = {}, far = [-222, 0], sink = [-319, 0], pot = [-97, 0], put = function (ids, at) { ids.forEach(function (q) { k.fly(q, false, [[0, at, 1]]); }); }, M3 = ['m3', 'c3a', 'c3b'], P3 = ['p3a', 'p3b'];
    // the person goes to the pot, fills the cup there, and carries the old coffee to the sink
    go[0] = go[1] = function () { put(M3, [0, 0]); put(P3, [0, 0]); }; go[3] = function () { put(M3, far); put(P3, [0, 0]); };
    go[2] = function (mv) { put(P3, [0, 0]); M3.forEach(function (q) { t.go(q, mv, [[0, [0, 0], 1], [L(2, '@coffee'), [0, 0], 1, 'ease-in-out'], [Math.max(L(2, '@fill'), L(2, '@coffee', 900)), far, 1]]); }); };
    go[4] = function (mv) { var a = L(4, '@somebody'), b = Math.max(L(4, '@pours', 100), a + 500); put(['c3a', 'c3b'], far); t.go('m3', mv, [[0, far, 1], [a, far, 1, 'ease-in-out'], [b, sink, 1]]); P3.forEach(function (q) { t.go(q, mv, [[0, [0, 0], 1], [a, [0, 0], 1, 'ease-in-out'], [b, pot, 1]]); }); };
    s += t.room(z0) + t.wclock('7:00', { on: 0, off: '4@hour', now: [] }) + t.wclock('8:00', { on: 4, now: ['4@hour'], wait: '@hour' }) + t.mach({ on: 0, now: ['1@machine'] });
    s += t.pot(K.pot, 330, 1, 1, { on: 1, off: '4@pours', now: ['1@pot', '3@full'], wait: '@pot' }, 'p3a') + t.pot(K.pot, 330, 1, 0, { on: 4, now: [], wait: '@pours' }, 'p3b');
    s += t.man(0, { on: 2, now: [], wait: 0 }, 'm3') + part('<g id="c3a">' + t.cupG(K.px(0) - 25, 408, 1, 0) + '</g>', KP({ on: 2, off: '2@pot', now: [], wait: 0 })) + part('<g id="c3b">' + t.cupG(K.px(0) - 25, 408, 1, 1) + '</g>', KP({ on: 2, off: '4@somebody', now: [], wait: '@pot' }));
    s += t.cell(760, 190, 380, 54, 'one pot, for all people', { on: 1, now: ['1@all'], wait: '@all' }, 'blue');
    // one true scale: 1 second = 2.56 points
    s += t.tx(80, 528, 'Fill a cup', { on: 2, now: [], wait: '@fill' }, B) + t.cell(X, 500, 12.8, 42, '', { on: 2, now: [], wait: '@five' }, 'ok') + t.tx(X + 28, 529, '5 seconds', { on: 2, now: ['2@seconds'], wait: '@five' }, G);
    s += t.tx(80, 578, 'Make a new pot', { on: 3, now: [], wait: '@new' }, B) + t.cell(X, 550, 768, 42, '', { on: 3, now: [], wait: '@five' }, 'bad') + t.tx(X + 782, 579, '5 minutes', { on: 3, now: ['3@minutes'], wait: '@five' }, R);
    s += t.cell(80, 602, 1120, 44, 'After one hour, the coffee is too old: it goes into the sink', { on: 4, now: ['4@old'], wait: '@old' }, 'off', { s: 'font-weight:650;fill:#4A5670' });
    s += part('<rect class="own" x="225" y="332" width="80" height="7" rx="3" fill="#70472F"/>', { on: 4, cls: 'keep', wait: '@pours' });
    return { s: s, dy: 0, go: go };
  };

  var bub = function (i, o) { var x = K.px(i), y = 274; return part('<g class="own"><circle cx="' + x + '" cy="' + y + '" r="26" fill="#fff" stroke="#B9C6DC" stroke-width="1.600"/><circle cx="' + x + '" cy="' + (y + 34) + '" r="4.500" fill="#fff" stroke="#B9C6DC" stroke-width="1.400"/></g>' + t.potG(x - 3, y + 17, .58, 1), KP(Object.assign({ now: [] }, o))); };
  S[4] = function () {
    var s = t.DEF, i, sx = function (i) { return 80 + i * 112.5; }, slot = function (i, on, w, now, kind) { var x = sx(i); return t.cell(x, 500, 107, 94, '', { on: on, now: now, wait: w }, kind) + part(t.potG(x + 50, 558, .78, 1) + text(x + 53, 586, (i + 1) * 5 + ' min', { a: 'middle', s: 'font-size:21px;font-weight:650;fill:' + t.C[kind || ''][2] }), KP({ on: on, now: [], wait: w })); };
    s += t.room(z0) + t.wclock('8:00', { on: 0, off: '4@five', now: [] }) + t.wclock('8:05', { on: 4, off: '4@ten', now: ['4@five'], wait: '@five' }) + t.wclock('8:10', { on: 4, off: '5@fifty', now: ['4@ten'], wait: '@ten' }) + t.wclock('8:50', { on: 5, now: ['5@fifty'], wait: '@fifty' }) + t.mach({ on: 0, now: ['3@machine'] }) + t.pot(K.pot, 330, 1, 0, { on: 0, now: ['1@empty'] });
    for (i = 0; i < 10; i++) s += t.man(i, { on: 1, wait: L(1, '@ten', i * 60) }) + bub(i, { on: 2, wait: L(2, '@decides', i * 90) });
    s += t.cell(624, 124, 531, 46, 'each one: “I make a new pot”', { on: 2, now: ['2@new'], wait: '@new' }, '');
    s += t.line('M1172,474 H584 m11,-8 l-11,8 l11,8', { on: 3, wait: '@line' }, '#B4553F', 3.4);
    for (i = 0; i < 10; i++) s += part('<rect class="own" x="' + sx(i) + '" y="500" width="107" height="94" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.500" stroke-dasharray="7 6"/>', KP({ on: 1, off: 6, now: [], wait: L(1, '@ten', i * 60) })) + part(t.potG(sx(i) + 50, 558, .78, 1), KP({ on: 3, now: [], wait: L(3, '@ten', i * 60) }));
    s += slot(0, 4, '@five', ['4@first'], '') + slot(1, 4, '@ten', ['4@second'], ''); for (i = 2; i < 10; i++) s += slot(i, 5, i === 9 ? L(5, '@ten', 900) : L(5, '@last', i * 130), i === 9 ? ['5@fifty'] : [], i === 9 ? 'bad' : '');
    s += t.cell(80, 602, 1120, 44, 'They did not know about each other', { on: 6, now: ['6@know'], wait: '@but' }, 'bad');
    return { s: s, dy: 0 };
  };

  S[5] = function () {
    var s = t.DEF, i, go = {}, out = -470, mx = 436, my = 194, nt = ['I make it', 'until 8:10'], n2 = ['I make it', 'until 8:20'];
    s += t.room(z0) + t.wclock('8:00', { on: 0, off: '3@minutes', now: [] }) + t.wclock('8:05', { on: 3, now: ['3@minutes'], off: '5@after', wait: '@minutes' }) + t.wclock('8:10', { on: 5, now: ['5@ten'], wait: '@after' }) + t.mach(z0) + t.pot(K.pot, 330, 1, 0, { on: 0, off: '3@ready', now: [] }) + t.pot(K.pot, 330, 1, 1, { on: 3, off: '4@what', now: ['3@pot'], wait: '@ready' }) + t.pot(K.pot, 330, 1, 0, { on: 4, now: [], wait: '@what' });
    for (i = 0; i < 10; i++) s += t.man(i, { on: 0 }, i ? 0 : 'm5') + part(t.cupG(K.px(i) - 22, 410, .8, 1), KP({ on: 3, off: '4@what', now: [], wait: L(3, '@all', i * 70) }));
    s += t.memo(mx, my, 104, 42, [nt[0]], { on: 1, off: '5@time', now: ['1@goes'], wait: '@goes' }) + t.memo(mx, my, 104, 62, nt, { on: 5, off: '5@after', now: ['5@time'], wait: '@time' }) + t.memo(mx, my, 104, 62, n2, { on: 5, now: ['5@next'], wait: '@next' });
    s += t.memo(80, 500, 210, 74, [nt[0]], { on: 1, off: '5@time', now: ['1@make'], wait: '@make' }, 1.3) + t.memo(80, 500, 210, 96, nt, { on: 5, off: '5@after', now: ['5@time'], wait: '@time' }, 1.3) + t.memo(80, 500, 210, 96, n2, { on: 5, now: ['5@next'], wait: '@next' }, 1.3);
    var c = function (x, y, w, q, o, kind) { return t.cell(x, y, w, 46, q, o, kind); };
    s += c(310, 500, 435, 'the others read it, and they wait', { on: 2, now: ['2@wait'], wait: '@wait' }, 'blue') + c(765, 500, 435, 'one pot, and ten full cups', { on: 3, off: '4@what', now: ['3@ten'], wait: '@all' }, 'ok');
    s += c(310, 550, 435, 'The first one goes home ...', { on: 4, now: ['4@home'], wait: '@goes' }, '') + c(765, 550, 435, '... and they wait for ever', { on: 4, off: '5@counts', now: ['4@ever'], wait: '@wait' }, 'bad') + c(765, 550, 435, '... and the note ends at 8:10', { on: 5, now: ['5@counts'], wait: '@counts' }, 'ok');
    s += c(80, 602, 1120, 'After 8:10, the next person may write a new note', { on: 5, now: ['5@next'], wait: '@next' }, 'ok');
    [0, 1, 2, 3].forEach(function (j) { go[j] = function () { k.fly('m5', false, [[0, [0, 0], 1]]); }; }); go[5] = function () { k.fly('m5', false, [[0, [out, 0], 0]]); };
    go[4] = function (mv) { k.fly('m5', mv, mv ? [[0, [0, 0], 1], [L(4, '@goes'), [0, 0], 1, 'ease-in-out'], [L(4, '@goes', 2300), [out, 0], 1], [L(4, '@goes', 2650), [out, 0], 0]] : [[0, [out, 0], 0]]); };
    return { s: s, dy: 0, go: go };
  };

  // step 6: first the evening as bars, 500 = 250 points. Then the shop, and 50 rounds on a scale of ten seconds
  S[6] = function () {
    var F = t.flights('s6'), s = '', H = [400, 500, 500, 500, 400, 500, 500, 500, 500, 402, 298], X = 560, by = 532, g = 56, i, z = .56, ch = { off: '4@server' }, o = function (on, w, now) { return { on: on, off: '4@server', now: now || [], wait: w }; };
    s += W.who('Victor', 150, 172, .85, { on: 0, off: '4@server', now: ['1@victor'] });
    s += t.sheet(280, 104, 920, 492, { on: 0, off: '4@server', now: [] }) + part(k.known('dashboard', 314, 138, 40) + text(346, 146, 'Questions to the database, for the page of concert 7', B), KP(o(0, 0)));
    s += t.line('M310,' + by + ' H1176', o(0, 0), '#9AA7BF', 2) + t.cell(310, by - 2.5, 236, 2.5, '', o(1, '@seven'), 'ok') + t.tx(428, by - 50, 'until 8:00', o(1, '@seven'), MID) + t.tx(428, by - 20, '1 question', o(1, '@one', ['1@one']), Object.assign({ a: 'middle' }, G)) + t.tx(310, by + 32, '7:00', o(1, '@seven'), t.k20);
    s += t.line('M553,180 V' + by, o(2, '@eight'), '#B4553F', 2.4, '6 6') + t.tx(X, by + 32, '8:00:00', o(2, '@eight'), t.k20) + t.tx(X + 11 * g - 6, by + 32, '8:00:10', o(3, '@second'), Object.assign({ a: 'end' }, t.k20)) + t.cell(X + 10, 176, 290, 52, '5,000 questions', o(2, '@five', ['2@five']), 'bad');
    for (i = 0; i < 11; i++) s += t.cell(X + i * g, by - H[i] * z, g - 8, H[i] * z, '', o(3, L(3, '@about', -200 + i * 110)), 'bad');
    s += t.line('M' + X + ',' + (by - 500 * z) + ' H1176', o(3, '@five'), '#8E4636', 2, '5 6') + t.cell(X + 312, 176, 300, 52, '500 answers in a second', o(3, '@second', ['3@second']), 'bad');
    // the shop: 25 places of each server
    s += t.svs({ on: 4, now: ['4@server'], w0: L(4, '@server', 250) }, 90) + t.db({ on: 4, now: ['4@database'], wait: '@open' });
    for (i = 0; i < 4; i++) { var y = t.sY(i); s += t.list6(i, { on: 4, now: [], wait: L(4, '@twenty', i * 110) }) + t.wayl(t.toD(i).replace('M790', 'M860'), { on: 4, wait: L(4, '@connections', i * 90) }, 'off', 5); }
    s += t.cell(400, 112, 380, 62, '25 open connections for each', { on: 4, now: ['4@connections'], wait: '@connections' }, 'blue') + t.cell(M.dx, 166, M.dw, 52, '100 at one time', { on: 5, now: ['5@hundred#2'], wait: '@hundred' }, 'blue', { s: 'font-size:22px;font-weight:650;fill:#22304F' });
    s += t.crowd('bad', { on: 5, wait: 0 }) + t.lab({ on: 5, now: [], wait: 0 }); for (i = 0; i < 4; i++) { F.add(5, L(5, '@so', i * 120), t.sw(3, 1, 'bad', 9, 3), 'M230,' + (230 + i * 62) + ' L376,' + t.sY(i), 620); s += t.full6(i, { on: 5, wait: L(5, '@so', 900 + i * 120) }) + t.qline(i, 25, { on: 6, wait: L(6, '@stand', i * 90) }); }
    s += t.tx(236, 292, 'all others:', { on: 6, now: ['6@line'], wait: '@all' }, { s: 'font-size:22px;font-weight:650;fill:#8E4636' }) + t.tx(236, 318, 'in a line', { on: 6, now: ['6@line'], wait: '@line' }, { s: 'font-size:22px;font-weight:650;fill:#8E4636' }) + t.arrow('M238,338 H386', 390, 338, 'r', { on: 6, wait: '@line' }, '#B4553F');
    for (i = 0; i < 50; i++) s += part('<rect class="own" x="' + (80 + i * 22.4) + '" y="526" width="19" height="40" rx="4" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="1.400"/>', KP({ on: 7, now: [], wait: L(7, '@fifty', i * 22) }));
    s += t.cell(80, 464, 362, 48, '4 × 25 = 100 connections', { on: 5, now: ['5@hundred'], wait: '@four' }, 'blue') + t.cell(459, 464, 362, 48, '5,000 / 100 = 50 rounds', { on: 7, now: ['7@rounds'], wait: '@fifty' }, 'bad') + t.tx(80, 592, '0 s', { on: 8, now: [], wait: '@round' }, t.k20) + t.tx(1200, 592, '10 s', { on: 8, now: [], wait: '@ten' }, Object.assign({ a: 'end' }, t.k20)) + t.cell(838, 464, 362, 48, '50 × 200 ms = 10 seconds', { on: 8, now: ['8@ten'], wait: '@milliseconds' }, 'bad') + t.cell(360, 602, 560, 44, 'Why did all of them ask?', { on: 8, now: ['8@why'], wait: '@why' }, 'blue');
    return F.out({ s: s, dy: 0 }, 8);
  };

  // ---- step 7: the code, and beside it the way: Redis above, the program in the middle, the database below
  S[7] = function () {
    var F = t.flights('s7'), c = k.tokd, s = '', cx = 1010, src = [['String page = redis.get(' + c.s('"concert:7"') + ');', ['2@asks']], [c.k('if') + ' (page == ' + c.k('null') + ') {', ['4@miss']], ['    page = askDatabase(' + c.s('"concert:7"') + ');', ['4@loads']], ['    redis.set(' + c.s('"concert:7"') + ', page, ...);', ['5@puts']], ['}', []], [c.k('return') + ' page;', ['3@phone']]];
    s += W.ide(80, 104, 566, 274, 'the program of the shop', { on: 0 }) + src.map(function (l, i) { return W.src(92, 180 + i * 34, 542, i + 1, l[0], { on: 0, now: l[1] }); }).join('');
    var box = function (y, n, name, o) { return part(t.hl(800, y, 400, 92) + '<rect class="sheet" x="800" y="' + y + '" width="400" height="92" rx="14"/>' + k.known(n, 842, y + 46, 50) + text(880, y + 54, name, B), KP(o)); };
    s += box(104, 'redis', 'Redis', { on: 1, now: ['1@redis'], wait: 0 }) + t.slot(1110, 150, { on: 1, wait: 0 }) + box(286, 'rack', 'server 1', { on: 1, now: ['1@program'], wait: '@program' }) + box(468, 'database', 'Database', { on: 1, now: [], wait: '@database' });
    s += t.cell(80, 400, 566, 48, 'The program asks. Redis never asks the database', { on: 1, now: ['1@never'], wait: '@never' }, '');
    s += t.arrow('M900,282 V204', 900, 200, 'u', { on: 2, wait: '@asks' }) + t.tx(884, 250, 'concert:7?', { on: 2, now: ['2@key'], wait: '@concert' }, { a: 'end', s: 'font-weight:650' }); F.add(2, L(2, '@asks'), t.qd(), 'M900,276 V206', 620);
    s += t.cell(80, 466, 276, 48, 'hit: it is there', { on: 3, now: ['3@hit'], wait: '@hit' }, 'ok') + t.copy(1110, 150, { on: 3, off: '4@nothing', now: [], wait: L(3, '@page', -100) }, 'ok') + t.ph(716, 332, 1, { on: 2, off: '3@work', now: ['3@phone'], wait: 0 }) + t.ph(716, 332, 1, { on: 3, off: '4@nothing', now: [], wait: '@work' }, 'ok');
    var h = F.add(3, L(3, '@there', 150), t.copyG(), 'M1110,176 V304', 520); s += t.copy(1110, 332, { on: 3, off: '4@nothing', now: [], wait: h }, 'ok'); F.add(3, Math.max(L(3, '@gets'), h + 200), t.pgG(), 'M792,332 H744', 420);
    s += t.cell(370, 466, 276, 48, 'miss: nothing is there', { on: 4, now: ['4@miss'], wait: '@miss' }, 'blue') + t.slot(1110, 150, { on: 4, off: '5@copy', wait: '@nothing' }, 'nothing');
    s += t.arrow('M900,382 V460', 900, 464, 'd', { on: 4, wait: '@loads' }) + t.tx(884, 430, '200 ms', { on: 4, now: [], wait: '@loads' }, { a: 'end', s: 'font-weight:650' }); F.add(4, L(4, '@loads'), t.qd(), 'M900,386 V458', 500); var a = F.add(4, L(4, '@loads', 640), t.copyG(), 'M1110,452 V392', 560); s += t.copy(1110, 332, { on: 4, now: [], wait: a }, 'ok');
    a = F.add(5, L(5, '@puts'), t.copyG(), 'M1110,304 V176', 760); s += t.copy(1110, 150, { on: 5, now: ['5@copy'], wait: a }, 'ok') + t.arrow('M1110,282 V204', 1110, 200, 'u', { on: 5, wait: '@puts' }, '#3F8F5F');
    s += [['ask', '@ask', 80], ['load', '@load', 218], ['put', '@put', 356]].map(function (q, i) { return t.num(q[2] + 18, 560, i + 1, { on: 6, wait: q[1] }) + t.cell(q[2] + 42, 534, 86, 52, q[0], { on: 6, now: ['6' + q[1]], wait: q[1] }, 'blue'); }).join('') + t.cell(492, 534, 154, 52, 'cache-aside', { on: 6, now: ['6@aside'], wait: '@aside' }, 'ok', { s: 'font-size:22px;font-weight:650;fill:#1F5F40' });
    s += t.cell(80, 600, 1120, 46, 'The cache stands at the side, and your program works', { on: 6, now: ['6@works'], wait: '@side' }, '');
    return F.out({ s: s, dy: 0 }, 6);
  };

  S[8] = function () {
    var s = '', r = function (i, a, on, w, now) { return ['read ' + i + ': ' + a + ' ms  questions to the database: 1  (Concert 7, City Hall, 45 euros)', { on: on, now: now, wait: w }]; }, CMD = '$ ./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.PageDemo', X = 210, z = 3.6; k.dir = '~';
    s += t.ter(80, 104, 1120, 5, 'Victor’s laptop: a test with Redis, and a database that needs 200 ms', [[CMD, { on: 0, now: ['1@tests'] }, 0, null, 'ty8', 300, 40], r(1, ' 208.5', 2, '@first', ['2@first']), r(2, '   1.2', 3, '@second', ['3@second']), r(3, '   0.4', 4, '@after', []), r(4, '   0.3', 4, L(4, '@after', 200), [])], { on: 0, now: [] }, 31);
    s += t.tx(80, 407, 'read 1', { on: 2, now: [], wait: '@takes' }, B) + t.cell(X, 378, 208.5 * z, 48, '', { on: 2, now: [], wait: '@takes' }, 'bad') + t.tx(X + 208.5 * z + 16, 409, '208.5 ms', { on: 2, now: ['2@milliseconds'], wait: '@milliseconds' }, R);
    s += t.tx(80, 473, 'read 2', { on: 3, now: [], wait: '@second' }, B) + t.cell(X, 444, 1.2 * z, 48, '', { on: 3, now: [], wait: '@copy' }, 'ok') + t.tx(X + 24, 475, '1.2 ms: the copy is there', { on: 3, now: ['3@millisecond'], wait: '@copy' }, G);
    s += t.cell(80, 530, 1120, 64, 'four reads, and one question to the database', { on: 4, now: ['4@one'], wait: '@database' }, 'ok');
    return k.typed({ s: s, dy: 8, go: {} }, 4);
  };

  // step 9: redis-cli, and the hour from seven to eight: 1 minute = 14 points
  S[9] = function () {
    var s = '', X = 200, m = 14, y = 566, E = X + 60 * m, i, q = 'SET concert:7 "Concert 7, City Hall, 45 euros" EX 3600';
    s += t.cell(80, 104, 1120, 48, 'Does the copy know the new price? No. So it needs an end', { on: 1, now: ['1@price'], wait: '@price' }, 'blue');
    s += t.ter(80, 168, 1120, 4, 'Victor’s laptop, a test Redis: redis-cli', [['<tspan fill="#8E96A3">127.0.0.1:6379&gt;</tspan>', { on: 1, now: ['2@ex'], wait: 0 }], ['OK', { on: 2, now: [], wait: '@seconds' }, 0, 1], [RC(t.rq('TTL concert:7')), { on: 4, now: ['4@ttl'], wait: '@ttl' }, 0, 2], ['(integer) 3600', { on: 4, now: ['4@seconds'], wait: '@seconds' }, 0, 3]], { on: 1, now: [], wait: 0 }, 28) + W.typ('ty9', 92 + 16 * 12, 168 + 66, 890, q, { on: 2, now: [], cls: 'code dark keep', wait: 0 }, 250, 42);
    s += t.cell(80, 362, 376, 48, 'EX 3600 = 3,600 seconds', { on: 2, now: ['2@number'], wait: '@number' }, 'blue') + t.cell(470, 362, 150, 48, '= 1 hour', { on: 3, now: ['3@hour'], wait: '@hour' }, 'blue') + t.cell(80, 422, 540, 48, 'TTL = time to live: how long it still has', { on: 4, now: ['4@live'], wait: '@letters' }, 'blue');
    s += t.ter(640, 362, 560, 2, 'Victor’s laptop, a test Redis: one hour later', [[RC(t.rq('GET concert:7')), { on: 3, now: [], wait: '@after' }], ['(nil)', { on: 3, now: ['3@nil'], wait: '@nil' }]], { on: 3, now: [], wait: '@after' }, 27);
    s += t.line('M' + X + ',' + y + ' H1180', { on: 5, wait: '@seven' }, '#9AA7BF', 3) + [0, 15, 30, 45, 60].map(function (q) { return t.line('M' + (X + q * m) + ',' + (y - 6) + ' v12', { on: 5, wait: '@seven' }, '#9AA7BF', 3); }).join('');
    s += t.tx(X, y + 34, '7:00', { on: 5, now: [], wait: '@seven' }, MID) + part(k.known('mail9', 112, y - 22, 52), KP({ on: 5, now: ['5@mail'], wait: '@mail' })) + t.cell(X, y - 42, 60 * m, 34, '', { on: 5, now: [], wait: '@put' }, 'ok') + t.copy(X + 90, y - 25, { on: 5, now: ['5@page'], wait: '@put' }, 'ok').replace(/<rect class="hl"[^>]*>/, '') + t.tx(X + 60 * m / 2 + 60, y - 17, 'the copy lives for one hour', { on: 5, now: [], wait: '@redis' }, Object.assign({ a: 'middle' }, G));
    s += t.tx(E, y + 34, '8:00', { on: 6, now: ['6@eight'], wait: '@eight' }, { a: 'middle', s: 'font-weight:650;fill:#8E4636' }) + t.cell(E + 8, y - 42, 150, 34, 'ended', { on: 6, now: ['6@ended'], wait: '@ended' }, 'off') + t.cell(X + 420, y + 16, 380, 48, 'the sale starts at 8:00 too', { on: 6, now: ['6@sale'], wait: '@when' }, 'bad');
    return k.typed({ s: s, dy: 0, go: {} }, 6);
  };
})();
