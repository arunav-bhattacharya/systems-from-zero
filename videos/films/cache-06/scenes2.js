/* Steps 10 to 18: a hundred phones, the line that does not look back, one list, four lists, the lock, one question, a crash, a slow owner, load before the end. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, G = t.G, R = t.R, M = t.M, RC = t.rc, MID = { a: 'middle', s: 'font-weight:650' }, K20 = t.k20, K20M = Object.assign({ a: 'middle' }, t.k20), RY = M.ry + 44;
  var TEST = 'Victor’s laptop: a test with Redis, and a database that needs 200 ms', SALE = '$ ./gradlew -q :redis:demo -Pmain=sfz.cache.l06.demo.SaleDemo -Pargs=';
  ['SET lock:concert:7 server-3 NX PX 5000'].forEach(function (q) { k.LINES[q] = t.rq(q); });
  // one server, one Redis, one database in one row: the small way of the step 10
  var box = function (x, y, w, n, name, o) { return part(t.hl(x, y, w, 76) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="76" rx="14"/>' + k.known(n, x + 36, y + 38, 44) + text(x + 68, y + 46, name, B), KP(o)); };

  S[10] = function () {
    var F = t.flights('s10'), s = '', y = 160, a, i, z = 1.2, X = 120; k.dir = '~';
    var bow = 'M330,208 C340,268 1060,268 1080,206', bak = 'M1080,206 C1060,268 340,268 330,208', gone = { off: '2@victor' };
    // one phone: ask, miss, load, answer, put
    s += box(230, 122, 200, 'rack', 'server 1', { on: 0, now: [] }) + box(520, 122, 340, 'redis', 'Redis', { on: 0, now: [] }) + box(960, 122, 240, 'database', 'Database', { on: 0, now: [] });
    s += t.slot(774, y, { on: 1, off: '1@copy', wait: '@miss' }, '(nil)'); F.add(1, L(1, '@asks'), t.qd('ok'), 'M140,' + y + ' H222', 400); F.add(1, L(1, '@asks', 560), t.qd('ok'), 'M436,' + y + ' H512', 300);
    a = F.add(1, L(1, '@one#2'), t.qd('ok'), bow, 480); a = F.add(1, a + 40, t.pgG(), bak, 480); var a2 = F.add(1, a + 40, t.pgG(), 'M222,' + y + ' H150', 320), a3 = F.add(1, Math.max(a2, L(1, '@copy', 100)), t.pgG(), 'M440,' + y + ' H510', 320);
    s += t.ph(112, y, 1.1, { on: 1, off: '2@victor', now: ['1@phone'], wait: 0 }) + t.ph(112, y, 1.1, { on: 1, off: '2@victor', now: [], wait: a2 }, 'ok') + t.line('M330,202 C340,258 1060,258 1080,202', { on: 1, off: '2@victor', wait: '@one#2' }, '#3F8F5F', 2.6) + t.copy(774, y, { on: 1, off: '2@victor', now: [], wait: a3 }, 'ok') + t.cell(460, 234, 400, 42, '1 phone: 1 question', { on: 1, off: '2@victor', now: [], wait: a3 + 150 }, 'ok');
    // a hundred phones, and the copy has ended again
    s += t.slot(774, y, { on: 2, wait: '@victor' }, 'nothing') + t.dots(78, 115, 10, 10, 10, 10, 3.4, t.DC[''], { on: 2, off: '4@one', wait: '@hundred' }) + t.dots(78, 115, 10, 10, 10, 10, 3.4, t.DC.bad, { on: 4, wait: '@one' }); [0, 1].forEach(function (i) { F.add(2, L(2, '@phones', i * 220), t.sw(5, 5, '', 10, 3.4), 'M182,' + y + ' H212', 300); F.add(2, L(2, '@phones', 420 + i * 220), t.sw(5, 5, '', 10, 3.4), 'M462,' + y + ' H494', 300); });
    s += t.line('M330,202 C340,258 1060,258 1080,202', { on: 4, wait: '@one' }, t.DC.bad, 2.6); [0, 1, 2, 3].forEach(function (i) { F.add(4, L(4, '@one', i * 260), t.sw(5, 5, 'bad', 10, 3.4), 'M340,222 C380,262 1020,262 1070,222', 760); });
    s += t.ter(80, 292, 1120, 2, TEST, [[SALE + '"plain 100 1"', { on: 2, now: ['2@sends'], wait: '@victor' }, 0, null, 'ty10', L(2, '@victor', 200), 26], ['plain, 100 phones, 1 servers: ' + t.red('100 questions') + ', slowest answer 836 ms', { on: 4, now: ['4@hundred', '4@slowest'], wait: '@one' }]], { on: 2, now: [], wait: 0 });
    s += t.cell(80, 430, 400, 50, '100 phones, one server', { on: 2, now: ['2@phones'], wait: '@phones' }, '') + t.cell(500, 430, 700, 50, 'How many questions reach the database?', { on: 3, off: 4, now: ['3@many'], wait: '@guess' }, 'blue') + t.cell(500, 430, 700, 50, '100 questions: each phone asks the database', { on: 4, now: ['4@hundred'], wait: '@one' }, 'bad');
    // four rounds of 25: 1 ms = 1.25 points
    var D = function (i, x, c, o) { return t.dots(x, 503, 13, 2, 15, 17, 5, c, o); };
    for (i = 0; i < 4; i++) { var x0 = 80 + i * 250, o = { on: 5, now: ['5@rounds'], wait: L(5, '@four', -400 + i * 240) }; s += t.cell(x0, 494, 244, 48, '', o, 'bad') + part(t.dotG(x0 + 14, 503, 13, 1, 18, 17, 4.5, t.DC.bad) + t.dotG(x0 + 14 + 9, 522, 12, 1, 18, 17, 4.5, t.DC.bad), KP(Object.assign({}, o, { now: [] }))) + t.tx(x0 + 244, 566, (i + 1) * 200 + ' ms', Object.assign({}, o, { now: [] }), Object.assign({ a: 'end' }, K20)); }
    s += t.tx(1092, 526, '4 rounds', { on: 5, now: ['5@rounds'], wait: '@rounds' }, R) + t.tx(80, 566, '25 at one time', { on: 5, now: [], wait: '@twenty' }, K20);
    s += t.cell(80, 584, 1120, 50, 'Each request did the right thing, but nobody knew about the others', { on: 6, now: ['6@nobody'], wait: '@but' }, 'bad');
    return F.out(k.typed({ s: s, dy: 2, go: {} }, 6), 6);
  };

  // step 11: the line to the database, and below it ten seconds: 1 s = 104 points
  S[11] = function () {
    var F = t.flights('s11'), s = '', T = function (q) { return 120 + q * 104; }, a, i, ck = function (v, o, kind) { return t.cell(80, 100, 190, 38, v, o, kind); }, R22 = { s: 'font-size:22px;font-weight:650;fill:#8E4636' };
    s += t.svs({ on: 0, now: [] }) + t.rd({ on: 0, now: ['1@redis', '2@redis'] }) + t.db({ on: 0, now: [] });
    for (i = 0; i < 4; i++) s += t.list6(i, { on: 0, now: [] }) + t.wayl(t.toD(i).replace('M790', 'M860'), { on: 0 }, 'off', 5);
    s += ck('after 0.2 s', { on: 1, off: 2, now: ['1@hundred'], wait: '@hundred' }, 'blue') + t.copy(M.cx, RY, { on: 1, off: 2, now: ['1@copy'], wait: '@copy' }, 'ok') + t.cell(80, 470, 700, 50, 'Why does it not help the others?', { on: 1, off: '3@stand', now: ['1@help'], wait: '@why' }, 'blue');
    s += ck('at 0 s', { on: 2, off: 4, now: ['2@first'], wait: '@first' }, 'blue') + t.lab({ on: 2, off: 6, now: [], wait: '@five' }) + t.crowd('', { on: 2, off: '3@stand', wait: '@five' }) + t.slot(M.cx, RY, { on: 2, off: 4, wait: 0 }, 'nothing');
    // all ask Redis, each one through its server
    [0, 1, 2, 3].forEach(function (i) { a = F.add(2, L(2, '@ask', i * 130), t.sw(5, 1, '', 9), 'M240,' + t.sY(i) + ' H368', 420); F.add(2, a - 40, t.sw(5, 1, '', 9), t.toR(i).replace('M392', 'M366').replace(/392,(\d+)$/, '372,$1'), 480); });
    s += t.tx(M.cx + 90, RY + 8, 'for all 5,000', { on: 2, off: 4, now: ['2@nothing'], wait: '@nothing' }, B);
    // the line in each server, directly before its 25 places. Nobody in it looks at Redis
    s += t.crowd('bad', { on: 3, off: '5@last', now: [], wait: '@stand' }) + t.crowd('ok', { on: 5, off: 6, now: [], wait: '@last' });
    for (i = 0; i < 4; i++) { s += t.full6(i, { on: 3, off: '5@last', wait: '@stand' }) + t.qline(i, 25, { on: 3, off: '4@nine', wait: L(3, '@stand', i * 90) }) + t.qline(i, 3, { on: 4, off: '5@last', wait: '@nine' }); F.add(4, L(4, '@loads', i * 90), t.sw(3, 1, 'bad', 9), t.toD(i).replace('M790', 'M866'), 520); F.add(4, L(4, '@seconds', i * 90), t.sw(3, 1, 'bad', 9), t.toD(i).replace('M790', 'M866'), 520); }
    s += t.tx(236, 292, 'the line for', { on: 3, off: '5@last', now: ['3@line'], wait: '@line' }, R22) + t.tx(236, 318, 'a connection', { on: 3, off: '5@last', now: ['3@connection'], wait: '@connection' }, R22) + t.arrow('M238,338 H386', 390, 338, 'r', { on: 3, off: '5@last', wait: '@line' }, '#B4553F') + t.cell(400, 452, 380, 38, 'nobody asks Redis again', { on: 3, now: ['3@nobody'], wait: '@nobody' }, 'bad');
    s += ck('after 9 s', { on: 4, off: '5@ends', now: ['4@nine'], wait: '@nine' }, 'blue') + ck('after 10 s', { on: 5, off: 6, now: ['5@ends'], wait: '@ends' }, 'blue') + t.copy(M.cx, RY, { on: 4, now: ['4@copy', '6@redis'], wait: 0 }, 'ok') + t.cell(M.dx, 176, M.dw, 46, 'each one loads', { on: 4, off: '5@ends', now: ['4@loads'], wait: '@loads' }, 'bad', { s: 'font-size:22px;font-weight:650;fill:#8E4636' }) + t.cell(M.dx, 176, M.dw, 46, '5,000 loads', { on: 5, now: ['5@ends'], wait: '@ends' }, 'bad', { s: 'font-size:22px;font-weight:650;fill:#8E4636' });
    // ten seconds
    var y = 570, ax = { on: 2, now: [], wait: '@first' }, F20 = function (c) { return { s: 'font-size:20px;font-weight:650;fill:' + c }; };
    s += t.line('M' + T(0) + ',' + y + ' H1196', ax, '#9AA7BF', 3) + part([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (q) { return '<path class="own" d="M' + T(q) + ',' + (y - 5) + ' v10" stroke="#9AA7BF" stroke-width="3"/>' + (q % 5 && q !== 9 ? '' : text(T(q), y + 27, q + ' s', K20M)); }).join(''), KP(ax));
    s += t.cell(T(0), y - 33, 10.3 * 104, 26, 'questions to the database', { on: 3, now: [], wait: '@connection' }, 'bad', F20('#8E4636')) + t.cell(T(.2), y - 66, 10.1 * 104, 26, 'the copy is in Redis', { on: 4, now: [], wait: '@first' }, 'ok', F20('#1F5F40'));
    s += t.cell(800, 452, 400, 38, '9 s later: still loading', { on: 4, off: '5@stampede', now: [], wait: '@after' }, 'bad') + t.cell(800, 452, 400, 38, 'This is a cache stampede', { on: 5, now: ['5@stampede'], wait: '@stampede' }, 'bad') + t.cell(T(10) - 300, y + 36, 340, 38, 'the end: the line is empty', { on: 5, now: ['5@ends'], wait: '@last' }, '');
    // a new phone: through server 1 to Redis, and the page back the same way
    a = F.add(6, L(6, '@asks'), t.qd('ok'), 'M176,320 C260,320 300,' + t.sY(0) + ' 388,' + t.sY(0), 480); F.add(6, a, t.qd('ok'), t.toR(0), 420); var b = F.add(6, Math.max(L(6, '@milliseconds'), a + 500), t.pgG(), t.fromR(0).replace(/392/g, '372'), 420), c = F.add(6, b, t.pgG(), 'M372,' + t.sY(0) + ' C300,' + t.sY(0) + ' 260,320 184,320', 420);
    s += ck('after 0.3 s', { on: 6, now: ['6@three'], wait: '@three' }, 'ok') + t.ph(150, 320, 1.15, { on: 6, now: ['6@phone'], wait: '@new' }) + t.ph(150, 320, 1.15, { on: 6, now: [], wait: c }, 'ok') + t.wayl('M180,320 C260,320 300,' + t.sY(0) + ' 390,' + t.sY(0), { on: 6, wait: '@asks' }, 'ok') + t.wayl(t.toR(0), { on: 6, wait: '@asks' }, 'ok');
    s += t.line('M' + T(.3) + ',' + (y + 8) + ' V' + (y + 36), { on: 6, wait: '@three' }, '#3F8F5F', 3) + t.cell(T(0), y + 36, 560, 38, 'a new phone at 0.3 s: it asks Redis, and has the page', { on: 6, now: ['6@once'], wait: '@gets' }, 'ok', { s: 'font-size:21.5px;font-weight:650;fill:#1F5F40' });
    return F.out({ s: s, dy: 2 }, 6);
  };

  // step 12: one server, large. Its list, and the place where the others wait
  S[12] = function () {
    var F = t.flights('s12'), s = '', a, X = 330, Y = 104, H = 310, lx = 560, ly = 128, wb = { on: 3, now: [], wait: '@wait' };
    var P = function (c, o) { return t.dots(92, 200, 10, 10, 15, 15, 4.5, c, o); };
    s += P(t.DC[''], { on: 0, off: '5@all' }) + P(t.DC.ok, { on: 5, now: [], wait: '@all' }) + t.tx(165, 386, '100 phones', { on: 0, now: [] }, MID);
    s += part(t.hl(X, Y, 560, H) + '<rect class="sheet" x="' + X + '" y="' + Y + '" width="560" height="' + H + '" rx="16"/>' + k.known('rack', X + 46, Y + 46, 54) + text(X + 84, Y + 54, 'server 1', B), KP({ on: 0, now: ['1@server'] })) + t.db({ on: 0, now: [] });
    var ls = function (o) { return part('<rect class="hl" x="' + (lx - 6) + '" y="' + (ly - 6) + '" width="322" height="122" rx="12"/><rect class="own" x="' + lx + '" y="' + ly + '" width="310" height="110" rx="10" fill="#fff" stroke="#8FA9D6" stroke-width="1.800"/><path class="own" d="M' + lx + ',' + (ly + 44) + ' h310" stroke="#8FA9D6" stroke-width="1.500"/>' + text(lx + 20, ly + 31, 'I load now', B), KP(o)); };
    s += ls({ on: 1, now: ['1@list', '2@list'], wait: '@list' }) + t.cell(lx + 20, ly + 56, 270, 42, 'concert:7', { on: 2, off: '5@goes', now: ['2@writes', '3@finds'], wait: '@writes' }, 'blue') + t.cell(lx + 20, ly + 56, 270, 42, 'empty', { on: 5, now: [], wait: '@goes' }, 'off') + t.cell(lx + 20, ly + 56, 270, 42, 'empty', { on: 1, off: '2@writes', now: [], wait: '@list' }, 'off');
    a = F.add(2, L(2, '@first'), t.qd('ok'), 'M246,214 C300,200 440,196 548,' + (ly + 76), 900); F.add(2, L(2, '@loads'), t.qd('ok'), 'M900,300 C940,300 960,324 1000,324', 620); s += t.wayl('M898,300 C940,300 960,324 1002,324', { on: 2, wait: '@loads' }, 'ok', 3) + t.cell(M.dx, 166, M.dw, 52, '1 question', { on: 2, now: ['2@loads', '6@question'], wait: '@loads' }, 'ok') + t.cell(80, 426, 550, 42, 'request 1: not in the list, so it loads', { on: 2, now: ['2@first'], wait: '@find' }, 'ok', { s: 'font-size:22.5px;font-weight:650;fill:#1F5F40' }) + t.cell(650, 426, 550, 42, 'request 2: in the list, so it waits', { on: 3, now: ['3@second'], wait: '@finds' }, 'blue', { s: 'font-size:22.5px;font-weight:650;fill:#22304F' });
    s += t.tx(X + 24, 274, 'the others wait here', { on: 3, off: '5@all', now: ['3@waits'], wait: '@waits' }, B) + part('<rect class="own" x="' + (X + 20) + '" y="288" width="520" height="112" rx="10" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.600" stroke-dasharray="7 6"/>', KP({ on: 3, off: '5@all', now: [], wait: '@finds' }));
    a = F.add(3, L(3, '@second', -200), t.qd('blue'), 'M246,214 C300,200 440,196 548,' + (ly + 76), 700); a = F.add(3, Math.max(a + 250, L(3, '@finds', 300)), t.qd('blue'), 'M548,' + (ly + 76) + ' C460,230 ' + (X + 41) + ',240 ' + (X + 41) + ',317', 620); s += t.dots(X + 36, 312, 1, 1, 15, 26, 5, t.DC.blue, { on: 3, off: '5@all', wait: a }); s += t.dots(X + 36, 312, 33, 3, 15.2, 26, 5, t.DC.blue, { on: 3, off: '5@all', wait: '@waits' }); F.add(3, L(3, '@waits', -500), t.sw(9, 4, 'blue', 14, 4.5), 'M316,344 C340,346 360,350 430,350', 620);
    s += t.cell(80, 476, 790, 42, 'to look and to write: one step, so two can never both load', { on: 4, now: ['4@one'], wait: '@one' }, 'blue');
    a = F.add(5, L(5, '@page'), t.copyG(), 'M925,330 C880,300 880,264 810,263', 560); s += t.copy(810, 263, { on: 5, now: ['5@page'], wait: a - 200 }, 'ok'); [0, 1, 2].forEach(function (i) { F.add(5, L(5, '@all', i * 200 - 250), t.sw(6, 5, 'ok', 13, 4.5), 'M' + (X + 330) + ',350 C300,' + (330 + i * 20) + ' 300,' + (225 + i * 38) + ' 250,' + (225 + i * 38), 620); });
    s += t.ter(80, 527, 1120, 2, TEST, [[SALE + '"server 100 1"', { on: 6, now: [], wait: 0 }], ['server, 100 phones, 1 servers: ' + t.green('1 questions') + ', slowest answer 237 ms', { on: 6, now: ['6@question'], wait: '@phones' }]], { on: 6, now: [], wait: 0 }, 28) + t.cell(888, 476, 312, 42, 'called single-flight', { on: 6, now: ['6@single'], wait: '@called' }, 'ok');
    return F.out({ s: s, dy: 0 }, 6);
  };

  var shop = function () { return t.svs({ on: 0, now: [] }); };
  S[13] = function () {
    var F = t.flights('s13'), s = '', i, z = 62;
    s += t.svs({ on: 0, now: ['1@servers'] }) + t.db({ on: 0, now: [] });
    for (i = 0; i < 4; i++) { s += t.list(i, '', { on: 1, now: [], wait: L(1, '@list', -300 + i * 120) }) + t.list(i, 'concert:7', { on: 1, off: '3@now', now: [], wait: L(1, '@list', -300 + i * 120) }) + t.wayl(t.toD(i), { on: 2, wait: L(2, '@loads', i * 130) }, '', 3); F.add(2, L(2, '@loads', i * 130), t.qd(), t.toD(i), 760); }
    s += t.cell(400, 120, 380, 58, 'each list: only in its own server', { on: 1, now: ['1@another'], wait: '@can' }, 'blue', { s: 'font-size:23px;font-weight:650;fill:#22304F' }) + t.cell(M.dx, 166, M.dw, 52, '4 questions', { on: 2, now: ['2@four'], wait: '@four' }, 'blue');
    s += t.cell(80, 470, 1120, 50, 'four servers: four questions, and not one', { on: 2, off: 3, now: ['2@not'], wait: '@not' }, 'blue');
    s += t.crowd('', { on: 3, off: '3@now', wait: '@five' }) + t.crowd('ok', { on: 3, now: [], wait: '@now' }) + t.lab({ on: 3, now: [], wait: '@five' });
    s += t.tx(80, 491, 'no list', { on: 3, now: [], wait: '@slowest' }, B) + t.cell(260, 462, 10 * z, 42, '', { on: 3, now: [], wait: '@slowest' }, 'bad') + t.tx(260 + 10 * z + 14, 491, '5,000 questions, 10 s', { on: 3, now: [], wait: '@slowest' }, R);
    s += t.tx(80, 541, 'a list in each', { on: 3, now: [], wait: '@waits' }, B) + t.cell(260, 512, .3 * z, 42, '', { on: 3, now: [], wait: '@waits' }, 'ok') + t.tx(294, 541, '4 questions, 0.3 s', { on: 3, now: ['3@three'], wait: '@waits' }, G);
    s += t.cell(560, 512, 640, 42, 'often good enough', { on: 4, now: ['4@yes'], wait: '@often' }, 'ok');
    s += t.cell(80, 570, 540, 64, 'Java, Caffeine: cache.get(key, load)', { on: 5, now: ['5@caffeine'], wait: '@caffeine' }, 'ok') + t.two(640, 570, 560, 64, 'A minute of work, or a hundred servers:', 'then you want exactly one', { on: 6, now: ['6@one#2'], wait: '@minute' }, 'blue', [22, 22]);
    return F.out({ s: s, dy: 0 }, 6);
  };

  // the steps 14 to 16: the map, with a lock in Redis
  var own = function (i, s, o, kind) { return t.cell(M.sx + 214, M.sy + i * M.sg + 7, 152, 40, s, o, kind, { s: 'font-size:21.5px;font-weight:650;fill:' + t.C[kind || ''][2] }); };
  S[14] = function () {
    var F = t.flights('s14'), s = '', Y = function (i) { return M.sy + i * M.sg; }, cd = function (i, a, b, o) { return part(t.hl(800, Y(i), 400, 54) + t.box(800, Y(i), 400, 54, 'blue') + text(816, Y(i) + 35.4, a, { s: 'font-weight:700' }) + text(918, Y(i) + 35.4, b, { s: 'font-size:22px' }), KP(o)); };
    s += t.svs({ on: 0, now: ['1@servers'] }) + t.rd({ on: 1, now: ['1@redis'], wait: '@redis' });
    s += t.ter(80, 462, 1120, 4, 'Victor’s laptop, a test Redis: what the two servers send', [['<tspan fill="#8E96A3">127.0.0.1:6379&gt;</tspan>', { on: 2, now: ['2@command', '6@time'], wait: 0 }], ['OK', { on: 3, now: ['3@ok'], wait: '@ok' }, 0, 1], [RC(t.rq('SET lock:concert:7 server-1 NX PX 5000')), { on: 4, now: ['4@sends'], wait: '@sends' }, 0, 2], ['(nil)', { on: 4, now: ['4@nil'], wait: '@nil' }, 0, 3]], { on: 2, now: [], wait: 0 }, 28) + W.typ('ty14', 92 + 16 * 12, 528, 890, 'SET lock:concert:7 server-3 NX PX 5000', { on: 2, now: [], cls: 'code dark keep', wait: 0 }, 300, 44);
    F.add(2, L(2, '@sends'), t.qd('blue'), t.toR(2), 800); s += t.wayl(t.toR(2), { on: 2, wait: '@sends' }, 'blue') + t.lock(M.lx, RY, 'server-3', { on: 2, now: ['2@stores', '6@key', '7@lock'], wait: '@stores' }, 0) + part(t.glass(M.lx + 56, RY + 10, .95) + text(M.lx + 74, RY + 18, '5 s', { s: 'font-size:20px;font-weight:650' }), KP({ on: 6, now: [], wait: '@time' }));
    s += cd(0, 'server-3', 'the owner', { on: 3, now: ['3@owner'], wait: '@value' }) + cd(1, 'NX', 'only if the key is not there', { on: 3, now: ['3@nx'], wait: '@nx' }) + cd(2, 'PX 5000', 'it ends after 5,000 ms', { on: 6, now: ['6@seconds'], wait: '@ends' }) + cd(3, 'a lock', 'one works, others wait', { on: 7, now: ['7@lock'], wait: '@lock' });
    s += own(2, 'OK', { on: 3, off: '7@works', now: [], wait: '@ok' }, 'ok'); F.add(4, L(4, '@sends'), t.qd('blue'), t.toR(0), 760); s += t.wayl(t.toR(0), { on: 4, wait: '@sends' }, 'off') + own(0, 'no', { on: 4, off: '7@others', now: [], wait: '@no' }, 'off');
    s += own(2, 'works', { on: 7, now: [], wait: '@works' }, 'ok') + [0, 1, 3].map(function (i) { return own(i, 'waits', { on: 7, now: [], wait: '@others' }, 'off'); }).join('');
    s += t.two(80, 204, 236, 78, 'Redis: one command', 'after the other', { on: 5, now: ['5@one'], wait: '@one' }, 'blue', [22, 22]) + t.two(80, 298, 236, 78, 'never two times OK', 'at the same time', { on: 5, now: ['5@never'], wait: '@never' }, 'ok', [22, 22]);
    return F.out(k.typed({ s: s, dy: 0, go: {} }, 7), 7);
  };

  S[15] = function () {
    var F = t.flights('s15'), s = '', a, W4 = [['look again', 1, '@looks', '@one'], ['load', 3, '@loads', '@loads'], ['put', 3, '@puts', '@puts'], ['delete the lock', 3, '@deletes', '@deletes']], DONE = L(5, '@lock', 500);
    s += shop() + t.rd({ on: 0, now: [] }) + t.db({ on: 0, now: [] }) + t.lock(M.lx, RY, 'server-3', { on: 0, off: '3@deletes', now: ['1@lock'] }) + t.slot(M.cx, RY, { on: 0, off: '3@puts' });
    W4.forEach(function (q, i) { s += t.num(98 + i * 283, 487, i + 1, { on: q[1], wait: q[2] }) + t.cell(122 + i * 283, 462, 229, 50, q[0], { on: q[1], now: [q[1] + q[3]], wait: q[2] }, 'blue'); });
    F.add(1, L(1, '@looks'), t.qd('blue'), t.toR(2), 700); s += t.wayl(t.toR(2), { on: 1, off: 5, wait: '@looks' }, 'blue');
    s += t.cell(122, 526, 1078, 44, 'Maybe another server was ready a moment ago: then the page is there', { on: 2, off: 5, now: ['2@page'], wait: '@maybe' }, '');
    // server 3 loads the page, and then puts it into Redis. The others look, and find nothing
    F.add(3, L(3, '@loads'), t.qd('ok'), t.toD(2), 440); s += t.wayl(t.toD(2), { on: 3, off: 5, wait: '@loads' }, 'ok', 3) + t.cell(M.dx, 166, M.dw, 52, '1 question', { on: 3, off: 5, now: ['3@loads'], wait: '@loads' }, 'ok');
    a = F.add(3, L(3, '@loads', 560), t.copyG(), t.pageS(2), 380); s += t.copy(690, t.sY(2), { on: 3, off: 5, now: [], wait: a }, 'ok'); a = F.add(3, Math.max(a + 150, L(3, '@puts')), t.copyG(), t.pageR(2), 520); s += t.copy(M.cx, RY, { on: 3, off: 5, now: ['4@page'], wait: a }, 'ok') + t.tx(M.lx, RY + 8, 'no lock: free', { on: 3, off: 5, now: [], wait: L(3, '@deletes', 260) }, MID);
    [0, 1, 3].forEach(function (i, n) { s += t.wayl(t.toR(i), { on: 3, off: 5, wait: '@server' }, 'off'); F.add(3, L(3, '@server', n * 110), t.qd(), t.toR(i), 480); F.add(4, L(4, '@look', n * 110), t.qd('ok'), t.toR(i), 480); F.add(4, L(4, '@fifty', n * 110), t.pgG(), t.fromR(i).replace(/392/g, '372'), 520); s += own(i, 'waits', { on: 0, off: '4@fifty', now: [] }, 'off') + own(i, 'the page', { on: 4, off: 5, now: [], wait: L(4, '@fifty', 600 + n * 110) }, 'ok'); });
    s += t.cell(122, 586, 1078, 44, 'the others look every 50 ms:  nothing, nothing, nothing, the page', { on: 4, off: 5, now: ['4@fifty'], wait: '@every' }, 'blue');
    // one more time from the moment before: four ask for the lock, one loads, and all have the page
    s += t.lab({ on: 5, now: [], wait: 0 }) + t.crowd('', { on: 5, now: [], wait: 0 }) + t.crowd('ok', { on: 5, now: [], wait: DONE }) + t.slot(M.cx, RY, { on: 5, wait: 0 }, 'nothing') + t.copy(M.cx, RY, { on: 5, now: [], wait: DONE }, 'ok') + part('<g id="l15">' + '<g transform="translate(' + M.lx + ' ' + RY + ')">' + t.lockG('server-3') + '</g></g>', KP({ on: 5, now: [], wait: L(5, '@four', 500) }));
    [0, 1, 2, 3].forEach(function (i) { s += t.list(i, '', { on: 5, now: [], wait: 0 }) + part('<g id="k15' + i + '">' + t.list(i, 'concert:7', { on: 0, now: [] }).replace(/^<g[^>]*><g class="in">|<\/g><\/g>$/g, '') + '</g>', KP({ on: 5, now: ['5@list'], wait: L(5, '@list', i * 60) })) + t.wayl(t.toR(i), { on: 5, wait: '@four' }, i === 2 ? 'blue' : 'off'); F.add(5, L(5, '@four', i * 90), t.qd('blue'), t.toR(i), 460); });
    s += t.cell(M.dx, 104, M.dw, 52, '4 ask for the lock', { on: 5, now: ['5@four'], wait: '@four' }, 'blue', { s: 'font-size:20.5px;font-weight:650;fill:#22304F' }) + t.cell(M.dx, 166, M.dw, 52, '1 question', { on: 5, now: [], wait: '@ask' }, 'ok') + t.wayl(t.toD(2), { on: 5, wait: '@ask' }, 'ok', 3);
    s += t.ter(80, 526, 1120, 2, TEST, [[SALE + '"lock 5000 4"', { on: 5, now: [], wait: 0 }], ['lock, 5000 phones, 4 servers: ' + t.green('1 questions') + ', slowest answer 302 ms', { on: 5, now: ['5@lock'], wait: DONE }]], { on: 5, now: [], wait: 0 }, 28);
    var go = {}; [0, 1, 2, 3, 4, 5].forEach(function (j) { go[j] = function (mv) { ['l15', 'k150', 'k151', 'k152', 'k153'].forEach(function (q) { k.fly(q, mv && j === 5, mv && j === 5 ? [[0, [0, 0], 1], [DONE, [0, 0], 1], [DONE + 180, [0, 0], 0]] : [[0, [0, 0], j === 5 ? 0 : 1]]); }); }; });
    return F.out({ s: s, dy: 0, go: go }, 5);
  };

  // step 16: 1 second of the ruler = 200 points
  S[16] = function () {
    var F = t.flights('s16'), s = '', i, go = {}, X = 180, y = 566;
    s += t.sv(0, { on: 0, now: ['3@server'] }) + t.sv(1, { on: 0, now: [] }) + t.sv(3, { on: 0, now: [] }) + t.sv(2, { on: 0, off: '1@crashes', now: [] }) + t.sv(2, { on: 1, now: ['1@crashes'], wait: '@crashes' }, 'bad') + t.rd({ on: 0, now: [] }) + t.db({ on: 0, now: [] }) + t.slot(M.cx, RY, { on: 0 }, 'nothing');
    s += t.wayl(t.toD(2), { on: 0, off: '1@crashes' }, 'ok', 3) + own(2, 'loads', { on: 0, off: '1@crashes', now: [] }, 'ok') + own(2, 'crashed', { on: 1, now: [], wait: '@crashes' }, 'bad');
    s += t.lock(M.lx, RY, 'server-3', { on: 0, off: '3@next', now: ['1@lock', '2@note'] }, 0);
    s += t.cell(80, 474, 1120, 60, 'nobody deletes the lock of server 3', { on: 1, off: 2, now: ['1@nobody'], wait: '@nobody' }, 'bad') + t.cell(80, 474, 1120, 60, 'without an end: the note stays, and no server can load the page', { on: 2, off: 3, now: ['2@stays'], wait: '@without' }, 'bad') + t.cell(80, 474, 1120, 60, 'with an end: it goes after 5 seconds, and server 1 gets the lock', { on: 3, off: 4, now: ['3@five'], wait: '@five' }, 'ok');
    for (i = 5; i > 0; i--) s += part('<g id="c16' + i + '">' + t.glass(M.lx + 56, RY + 10, .95) + text(M.lx + 74, RY + 18, i + ' s', { s: 'font-size:20px;font-weight:650' }) + '</g>', { on: 3, cls: 'keep', wait: 0 });
    var T0 = L(3, '@end'), T1 = L(3, '@next'), q = (T1 - T0) / 5;
    [0, 1, 2, 3, 4, 5, 6].forEach(function (j) { go[j] = function (mv) { for (var i = 5; i > 0; i--) { var a = T0 + (5 - i) * q, b = a + q; k.fly('c16' + i, mv && j === 3, mv && j === 3 ? [[0, [0, 0], i === 5 ? 1 : 0], [Math.max(1, a - 1), [0, 0], i === 5 ? 1 : 0], [a, [0, 0], 1], [b - 2, [0, 0], 1], [b, [0, 0], 0]] : [[0, [0, 0], 0]]); } }; });
    s += t.lock(M.lx, RY, 'server-1', { on: 3, now: ['3@gets'], wait: '@gets' }) + own(0, 'loads', { on: 3, now: [], wait: '@gets' }, 'ok') + t.wayl(t.toD(0), { on: 3, wait: '@gets' }, 'ok', 3); F.add(3, L(3, '@server'), t.qd('blue'), t.toR(0), 560); s += t.wayl(t.toR(0), { on: 3, wait: '@server' }, 'blue');
    // the ruler
    s += t.tx(80, 490, 'How long must a lock live?', { on: 4, now: ['4@long'], wait: '@how' }, B) + t.line('M' + X + ',' + y + ' H1196', { on: 4, wait: '@how' }, '#9AA7BF', 3) + part([0, 1, 2, 3, 4, 5].map(function (q) { return '<path class="own" d="M' + (X + q * 200) + ',' + (y - 5) + ' v10" stroke="#9AA7BF" stroke-width="3"/>' + text(X + q * 200, y + 32, q + ' s', K20M); }).join(''), KP({ on: 4, now: [], wait: '@how' }));
    s += t.cell(X, y - 48, 40, 40, '', { on: 4, now: ['4@load'], wait: '@normal' }, 'ok') + t.tx(X + 52, y - 21, 'a normal load: 0.2 s', { on: 4, now: ['6@fifth'], wait: '@normal' }, G);
    s += t.cell(620, 462, 580, 44, 'after a crash, all phones wait for this end', { on: 5, now: ['5@crash'], wait: '@crash' }, 'bad') + t.line('M' + (X + 1000) + ',' + (y - 46) + ' V' + (y - 8), { on: 5, wait: '@end' }, '#2E5FB4', 5) + t.tx(X + 988, y - 21, 'the lock ends: 5 s', { on: 5, now: [], wait: '@end' }, { a: 'end', s: 'font-weight:650' });
    s += t.cell(80, 606, 1120, 40, 'five seconds: much longer than a load, and not too long after a crash', { on: 6, now: ['6@enough'], wait: '@so' }, 'ok');
    return F.out({ s: s, dy: 0, go: go }, 6);
  };

  // step 17: seven seconds, 1 s = 130 points
  S[17] = function () {
    var s = '', T = function (q) { return 250 + q * 130; }, row = function (y, n, o) { return part(t.hl(80, y, 156, 46) + k.known('rack', 102, y + 24, 36) + text(130, y + 32.4, n, B), KP(o)); }, lb = function (x, w, a, o, kind) { return t.cell(x, 320, w, 46, a, o, kind, { s: 'font-size:21.5px;font-weight:650;fill:' + t.C[kind][2] }); };
    s += t.line('M' + T(0) + ',132 H' + T(7.2), { on: 0 }, '#9AA7BF', 3) + part([0, 1, 2, 3, 4, 5, 6, 7].map(function (q) { return '<path class="own" d="M' + T(q) + ',127 v10" stroke="#9AA7BF" stroke-width="3"/>' + text(T(q), 121, q + ' s', K20M); }).join(''), KP({ on: 0, now: [] }));
    s += row(152, 'server 3', { on: 0, now: ['1@server'] }) + t.cell(T(0), 152, 6 * 130 - 4, 46, 'loads, and needs 6 seconds', { on: 1, now: ['1@six'], wait: '@needs' }, '') + row(206, 'server 1', { on: 2, now: ['2@server'], wait: '@server' }) + t.cell(T(5), 206, 2 * 130, 46, 'loads too', { on: 2, now: ['2@two'], wait: '@gets' }, '');
    s += part(k.known('redis', 102, 343, 40) + text(130, 351.4, 'the lock', B), KP({ on: 2, now: [], wait: '@lock' })) + lb(T(0), 5 * 130 - 4, 'lock:concert:7 = server-3', { on: 2, now: ['2@ends'], wait: '@lock' }, 'blue') + lb(T(5), 2.2 * 130, '= server-1', { on: 2, off: '5@deletes', now: ['4@whose', '5@belongs'], wait: '@gets' }, 'blue') + lb(T(5), 126, '= server-1', { on: 5, off: 6, now: [], wait: '@deletes' }, 'blue') + lb(T(6), 156, 'gone', { on: 5, off: '5@third', now: [], wait: '@deletes' }, 'off') + lb(T(6), 156, '= server-2', { on: 5, off: 6, now: [], wait: '@third' }, 'bad') + lb(T(5), 2.2 * 130, '= server-1', { on: 6, now: [], wait: 0 }, 'blue') + t.line('M' + T(5) + ',140 V368', { on: 2, wait: '@ends' }, '#2E5FB4', 2.6, '6 6');
    s += t.cell(80, 380, 540, 44, 'double work, but the page is still correct', { on: 3, now: ['3@correct'], wait: '@double' }, '');
    s += t.cell(T(6), 152, 156, 46, 'an error', { on: 4, now: ['4@error'], wait: '@error' }, 'bad') + t.cell(660, 380, 540, 44, 'server 3 deletes: whose lock is it?', { on: 4, now: ['4@whose'], wait: '@deletes' }, 'blue');
    s += row(260, 'server 2', { on: 5, off: 6, now: [], wait: '@third' }) + t.cell(T(6), 260, 156, 46, 'loads too', { on: 5, off: 6, now: ['5@third'], wait: '@starts' }, 'bad');
    s += t.cell(80, 260, 800, 46, 'Delete a lock only if your own name is in it', { on: 6, now: ['6@name'], wait: '@delete' }, 'ok');
    // until the command comes: the lock itself, in Redis
    s += part('<rect class="sheet" x="80" y="446" width="1120" height="120" rx="14"/>' + k.known('redis', 128, 506, 56) + text(168, 514, 'Redis', B), KP({ on: 2, off: 7, now: [], wait: 0 })) + t.lock(460, 506, 'server-3', { on: 2, off: '2@gets', now: ['2@lock'], wait: '@lock' }) + t.lock(460, 506, 'server-1', { on: 2, off: '5@deletes', now: ['4@whose', '5@belongs'], wait: '@gets' }) + t.lock(460, 506, 'server-2', { on: 5, off: 6, now: ['5@third'], wait: '@third' }) + t.cell(336, 466, 248, 80, 'gone', { on: 5, off: '5@third', now: [], wait: '@deletes' }, 'off') + t.lock(460, 506, 'server-1', { on: 6, off: 7, now: ['6@name'], wait: 0 });
    s += t.cell(640, 474, 530, 64, 'server 3 deletes the lock of server 1', { on: 5, off: 6, now: ['5@deletes'], wait: '@deletes' }, 'bad') + t.cell(640, 474, 530, 64, 'server 3 finds another name: it stops', { on: 6, off: 7, now: ['6@own'], wait: '@own' }, 'ok');
    s += t.ter(80, 440, 700, 2, 'Victor’s laptop, a test Redis (DELEX: from Redis 8.4)', [[RC(t.rq('DELEX lock:concert:7 IFEQ server-3')), { on: 7, now: ['7@compares'], wait: '@command' }], ['(integer) 0', { on: 7, now: ['7@zero'], wait: '@zero' }]], { on: 7, now: [], wait: 0 }, 28) + t.two(800, 440, 400, 118, '0: this is not your lock', 'the lock of server 1 stays', { on: 7, now: ['7@not'], wait: '@not' }, 'ok', [24, 22]);
    s += t.cell(80, 576, 540, 52, 'This lock saves work', { on: 8, now: ['8@work'], wait: '@saves' }, 'ok') + t.cell(660, 576, 540, 52, 'It is not safe for money', { on: 8, now: ['8@money'], wait: '@not' }, 'bad');
    return { s: s, dy: 2 };
  };

  // step 18: from 7:59:50 to 8:00:02, 1 s = 80 points
  S[18] = function () {
    var s = '', T = function (q) { return 230 + q * 80; }, F = t.flights('s18'), y = 236;
    s += t.line('M' + T(0) + ',' + y + ' H1196', { on: 0 }, '#9AA7BF', 3) + part([0, 2, 4, 6, 8, 10].map(function (q) { return '<path class="own" d="M' + T(q) + ',' + (y - 5) + ' v10" stroke="#9AA7BF" stroke-width="3"/>' + text(T(q), y + 32, q === 10 ? '8:00:00' : '7:59:' + (50 + q), K20M); }).join(''), KP({ on: 0, now: [] }));
    s += t.tx(80, 209, 'the copy', { on: 0, now: [] }, B) + t.cell(T(0), 178, 800, 46, 'the copy is in Redis', { on: 0, now: ['4@copy'] }, 'ok') + t.cell(T(10) + 4, 178, 158, 46, 'ended', { on: 0, off: '3@loads', now: [] }, 'off') + t.cell(T(10) + 4, 112, 158, 50, 'all wait', { on: 1, off: '3@loads', now: ['1@wait'], wait: '@wait' }, 'bad');
    s += t.cell(T(0), 112, 790, 50, 'Can a new copy come before the old one ends?', { on: 2, now: ['2@before'], wait: '@can' }, 'blue') + t.cell(T(0), 284, 800, 46, 'the rule: fewer than 10 seconds left? Then one loads again', { on: 3, now: ['3@ten'], wait: '@fewer' }, 'blue');
    s += t.ph(T(2), 384, .95, { on: 3, now: [], wait: '@one' }) + t.tx(T(2) + 32, 378, 'one request', { on: 3, now: ['3@request'], wait: '@request' }, B) + t.tx(T(2) + 32, 405, 'at 7:59:52', { on: 3, now: [], wait: '@request' }, K20) + part('<g transform="translate(' + (T(2) + 304) + ' 388)">' + t.lockG('server-2', 0) + '</g>', KP({ on: 3, off: '4@copy', now: ['3@lock'], wait: '@lock' })) + t.cell(T(2) + 450, 364, 200, 48, 'loads: 0.2 s', { on: 3, now: ['3@loads'], wait: '@loads' }, 'ok');
    s += t.cell(T(0), 178, 172, 46, 'old copy', { on: 3, now: [], wait: L(3, '@page', 200) }, 'ok') + t.two(T(10) + 4, 108, 158, 62, 'at 8:00:', 'the new copy', { on: 5, now: ['5@none'], wait: '@none' }, 'ok', [21, 21]);
    s += t.cell(T(2.2), 178, 1196 - T(2.2), 46, 'the new copy: one hour again', { on: 3, now: [], wait: L(3, '@page', 200) }, 'ok').replace('#DDF0E5', '#B5DEC6').replace('#79AF8E', '#2F7D55');
    s += t.dots(82, 440, 50, 10, 8, 8, 2.8, t.DC.bad, { on: 1, off: '4@five', wait: '@phones' }) + t.tx(82, 430, '1 dot = 10 phones', { on: 1, now: [], wait: '@phones' }, K20) + t.tx(500, 482, 'all 5,000 phones wait', { on: 1, off: '4@five', now: [], wait: '@wait' }, R) + t.dots(82, 440, 50, 10, 8, 8, 2.8, t.DC.ok, { on: 4, now: [], wait: '@five' }) + t.tx(500, 466, 'all 5,000 phones get the old copy', { on: 4, now: ['4@phones'], wait: '@get' }, G) + t.tx(500, 512, 'they wait only in the line at Redis', { on: 5, now: ['5@redis'], wait: '@only' }, B);
    s += t.ter(80, 530, 1120, 1.8, TEST, [[SALE + '"early 5000 4"', { on: 5, now: [], wait: 0 }], ['early, 5000 phones, 4 servers: ' + t.green('1 questions') + ', slowest answer 300 ms', { on: 5, now: ['5@none'], wait: '@none' }]], { on: 5, now: [], wait: 0 }, 27);
    s += t.two(930, 436, 270, 84, 'nobody asks in time?', 'the lock helps as before', { on: 6, now: ['6@lock'], wait: '@nobody' }, 'blue', [23, 22]);
    return F.out({ s: s, dy: 0 }, 6);
  };
})();
