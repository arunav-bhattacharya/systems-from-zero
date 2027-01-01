/* Steps 8 to 13: who knows the server, the date, the twelve cards, the test that was green, the hash, and what is left after a division by four. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, X = t.X, p = t.p, MX = t.MX;
  var DROP = 'DROP TABLE m_2025_10;'; k.LINES[DROP] = t.sql(DROP).replace('DROP TABLE', t.green('DROP TABLE'));
  var MO = ['January to March', 'April to June', 'July to September', 'October to December'];
  t.FN = { day: 'int serverFor(LocalDate day) {', day2: '  return (day.getMonthValue() - 1) / 3 + 1;', num: 'int serverFor(long payment) {', num2: '  return hash(payment) % 4 + 1;', shop: 'int serverFor(int shop) {', shop2: '  return hash(shop) % 4 + 1;' };

  S[8] = function () {
    var s = '', F = t.flights('s8'), i, H = 130, PX = 775, PY = 262, heads = ['the day', 'its month', 'minus 1', 'divided by 3', 'plus 1', 'the server'], cx = [80, 270, 460, 650, 840, 1030], cw = [176, 176, 176, 176, 176, 170];
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 1 ? ['5@server'] : i === 4 ? ['6@server'] : [])) + t.tx20(X(i) + 20, 178, 'this one?', O(1, L(1, '@knows', (i - 1) * 130), '2@normal')) + t.tx20(X(i) + 20, 178, 'only my own rows', O(2, L(2, '@normal', (i - 1) * 130), 7)) + t.tx20(X(i) + 20, 178, MO[i - 1], O(7, L(7, '@each', (i - 1) * 160)), '#22304F');
    s += t.two(80, 262, 250, 90, 'a payment', 'server ?', O(1, '@payment', '4@march', ['1@payment']), 'blue', [22, 28]) + t.two(80, 262, 250, 90, 'a payment of', '3 March', O(4, '@march', '6@october'), 'blue', [22, 28]) + t.two(80, 262, 250, 90, 'a payment of', '5 October', O(6, '@october'), 'blue', [22, 28]);
    s += t.fnc(350, 262, 850, [[t.FN.day, O(3, '@function', 0, ['3@date'])], [t.FN.day2, O(3, '@function', 0, ['3@server'])], ['}', O(3, '@function')]], O(3, '@program', 0, ['3@program']), 29);
    heads.forEach(function (h, i) { s += t.lbl(cx[i] + cw[i] / 2, 440, h, O(4, i < 2 ? '@march' : i === 2 ? '@minus' : i === 3 ? '@divided' : 0 && 0, 0)).replace('data-on="4"', i > 3 ? 'data-on="5"' : 'data-on="4"'); });
    var row = function (y, a, ws) { return a.map(function (q, i) { return t.cell(cx[i], y, cw[i], 52, q, O(ws[i][0], ws[i][1], 0, [ws[i][0] + ws[i][1]].filter(function (v) { return /@/.test(v); })), i === 5 ? 'ok' : i ? '' : 'blue', { nf: 1, s: 'font-size:24px;font-weight:650;fill:' + (i === 5 ? '#1F5F40' : '#22304F') }); }).join(''); };
    s += row(456, ['3 March', '3', '3 - 1 = 2', '2 / 3 = 0', '0 + 1 = 1', 'server 1'], [[4, '@march'], [4, '@month'], [4, '@minus'], [4, '@divided'], [5, '@plus'], [5, '@server']]) + row(520, ['5 October', '10', '10 - 1 = 9', '9 / 3 = 3', '3 + 1 = 4', 'server 4'], [[6, '@october'], [6, '@month'], [6, '@minus'], [6, '@divided'], [6, '@plus'], [6, '@server']]);
    s += t.cell(460, 588, 556, 44, 'only whole numbers count: 2 / 3 is 0', O(4, '@whole', 0, ['4@whole']), 'blue', t.S(22.5, 'blue'));
    F.add(5, L(5, '@server', 100), t.chipG('3 March', 100, 'blue'), t.wayD(1, PX, PY - 4, 234), 700); F.add(6, L(6, '@server', 100), t.chipG('5 October', 112, 'blue'), t.wayD(4, PX, PY - 4, 234), 700);
    s += t.chip(X(1) + 72, 210, '3 March', 104, O(5, L(5, '@server', 800)), 'blue') + t.chip(X(4) + 78, 210, '5 October', 116, O(6, L(6, '@server', 800)), 'blue');
    return t.end(s, 7, [], F);
  };

  S[9] = function () {
    var s = '', F = t.flights('s9'), i, LM = {}, a = {}, b = {}, H = 104, tl = function (v) { return 110 + v * 490; };
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 1 ? ['3@one'] : []));
    s += part('<rect class="sheet" x="80" y="240" width="550" height="140" rx="14"/>' + k.known('postgres', 110, 268, 34) + text(136, 276, 'the old database', { s: 'font-size:22px;font-weight:650' }), KP(O(1, '@old', '3@all', [])));
    t.MON.forEach(function (m, i) { LM[m] = t.monG(-39, -16, m, 'old'); a[m] = [144 + (i % 6) * 85, 312 + Math.floor(i / 6) * 40]; b[m] = [X(Math.floor(i / 3) + 1) + 50 + (i % 3) * 83, 178]; });
    var D9 = t.deck('m9', LM, { 1: [a, L(1, '@month'), 40, 300], 2: [b, L(2, '@three'), 150, 620] }); s += D9.s;
    s += t.cell(650, 240, 550, 46, 'each month had its own table', O(1, '@month', 3, ['1@table']), '') + t.cell(650, 300, 550, 46, 'three tables to each server', O(2, '@three', 3, ['2@three']), '');
    // one day: one server
    s += t.prog(80, 262, 550, 158, 'the program', O(3, '@all', 0, ['3@program'])) + t.cell(104, 312, 502, 42, 'all payments of 3 March?', O(3, '@all', 0, ['3@third']), 'blue') + t.way(1, 355, 262, 208, O(3, '@asks'), '#4F7FCB');
    t.OLD.forEach(function (n, i) { s += t.chip(160 + i * 127, 388, n, 84, O(3, L(3, '@one', 500 + i * 110)), 'old'); }); [0, 1].forEach(function (i) { F.add(3, L(3, '@one', i * 180), t.qd('blue'), t.wayB(1, 355, 262, 208), 480); });
    // a range on a line of time
    s += t.sheet(80, 440, 550, 194, O(4, 0, 0, ['4@range'])) + t.line('M110,540 H600', O(4, 0), '#5A6884', 3) + [['2 March', 0], ['3 March', 1 / 3], ['4 March', 2 / 3]].map(function (q) { return p('<path class="own" d="M' + tl(q[1]) + ',530 v20" stroke="#5A6884" stroke-width="3"/>' + text(tl(q[1] + 1 / 6), 578, q[0], { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }), O(4, 0)); }).join('');
    s += p('<path class="own" d="M' + tl(1 / 3) + ',526 v-14 H' + tl(2 / 3) + ' v14" fill="none" stroke="#3F7BD8" stroke-width="5" stroke-linejoin="round"/>', O(4, '@from')) + t.lbl(tl(1 / 3) - 8, 500, 'here: 00:00', O(4, '@here'), 'blue', 'end') + t.lbl(tl(2 / 3) + 8, 500, 'there: 24:00', O(4, '@there'), 'blue', 'start') + t.tx(tl(.5), 500, 'a range', O(4, '@range'), t.SM(24, 'blue')) + [0, 1, 2, 3].map(function (i) { return p('<circle class="own" cx="' + (tl(1 / 3) + 22 + i * 40) + '" cy="540" r="8" fill="#6E86AB" stroke="#fff" stroke-width="2"/>', O(4, '@values')); }).join('') + t.cell(104, 592, 502, 34, 'neighbours in time live together', O(4, '@neighbours', 0, ['4@together']), 'ok', t.S(21, 'ok'));
    // an old month goes
    var bx = 1130;
    s += t.ter(650, 224, 550, 3, 'one table for each month, a test', [[DROP, O(5, '@old', 0, ['5@command']), 0, 0, 'ty9', L(5, '@old', 60), 42], [t.green('DROP TABLE'), O(5, '@throws')], [t.green('Time: 1.824 ms'), O(5, '@throws', 0, ['5@away#2'])]], O(5, 0), 25) + t.ter(650, 420, 550, 4, 'one table for all months, a test', [[t.sql("DELETE FROM payments"), O(5, '@full')], [t.sql("WHERE paid_at &lt; '2025-11-01';"), O(5, '@full')], ['DELETE 169864', O(5, '@table')], ['Time: 54.839 ms', O(5, '@table')]], O(5, '@full'), 25);
    s += t.cell(664, 370, 250, 40, 'October 2025', O(5, 0, '5@throws'), 'old') + p('<g class="own"><path d="M' + (bx - 30) + ',366 h60 l-7,48 h-46 Z" fill="#EAEFF7" stroke="#6E86AB" stroke-width="2.200" stroke-linejoin="round"/><path d="M' + (bx - 16) + ',375 l3,31 M' + bx + ',375 v31 M' + (bx + 16) + ',375 l-3,31" stroke="#B9C6DC" stroke-width="2.400" stroke-linecap="round"/></g>', O(5, 0));
    F.add(5, L(5, '@throws', -80), t.chipG('October 2025', 150, 'old'), 'M800,390 H1130', 620);
    s += t.cell(650, 592, 550, 42, 'this way: a split by range', O(6, '@split', 0, ['6@range']), 'blue');
    return k.typed(t.end(s, 6, [D9.go], F), 6);
  };

  // ---- the desk with the four boxes
  t.pal = function (way, L0, ST) { var m = {}; t.OLD.concat(t.NEW).forEach(function (n) { m[n] = t.cardG(n); }); return t.deck(L0, m, ST); };
  S[10] = function () {
    var s = '', i, st0 = {}, st1 = {}, P10 = t.pile('date', 1), one, two, all, jan = {}, JL = {}, JP = {};
    t.NEW.forEach(function (n, i) { st0[n] = [X(1 + (i % 3)) + 132, 292 + Math.floor(i / 3) * 42]; });
    st1 = Object.assign({}, st0); t.OLD.forEach(function (n) { st1[n] = P10[n]; }); all = Object.assign({}, st1); t.NEW.forEach(function (n) { all[n] = P10[n]; });
    s += t.desk(O(0, 0)) + [1, 2, 3, 4].map(function (i) { return t.tray(i, O(0, 0), ''); }).join('') + t.tray(4, O(3, '@twelve', '6@one'), 'bad');
    var D = t.pal('date', 'c10', { 1: [st0, L(1, '@payments'), 60, 300], 2: [st1, L(2, '@date'), 90, 300], 3: [all, L(3, '@server', 100), Math.max(120, (L(3, '@server#2', 0) - L(3, '@server', 0))), 520, [6001, 6002]] });
    // the first two cards one by one, all others quickly
    var go0 = D.go, T2 = L(3, '@twelve'); D.go = function (j, mv) { go0(j, mv); if (j === 3 && mv) t.NEW.forEach(function (n, i) { var a = i === 0 ? L(3, '@server') : i === 1 ? L(3, '@server#2') : T2 + (i - 2) * 90; k.fly('c10' + n, true, [[0, st1[n], 1], [a, st1[n], 1, 'cubic-bezier(.45,0,.2,1)'], [a + 480, all[n], 1]]); }); };
    s += D.s;
    s += t.cell(80, 104, 265, 46, 'today: 5 October', O(1, '@today', '6@january', ['1@today']), 'blue', t.S(23, 'blue')) + t.cell(80, 104, 265, 46, 'January', O(6, L(6, '@january', 230), 0, ['6@january']), 'blue');
    // one card, large
    s += part(t.hl(80, 162, 265, 100) + '<rect class="sheet" x="80" y="162" width="265" height="100" rx="8"/>', KP(O(2, 0, '4@people', ['2@card']))) + t.tx(98, 190, 'payment 6001', O(2, '@payment', '4@people', ['2@payment']), t.S(22)) + t.tx(98, 219, 'shop 12', O(2, '@shop', '4@people', ['2@shop']), t.S(22)) + t.tx(98, 248, '5 October', O(2, '@date', '4@people', ['2@date']), t.S(22));
    s += t.fnc(357, 104, 602, [[t.FN.day, O(2, '@function')], [t.FN.day2, O(2, '@function')]], O(2, '@function', 0, ['2@function']), 27);
    s += t.cell(974, 104, 226, 46, 'month 10: server 4', O(3, '@month', '6@january', ['3@month', '3@month#2']), '', t.S(21.5)) + t.cell(974, 104, 226, 46, 'month 1: server 1', O(6, '@one', 0, ['6@one']), '', t.S(21.5)) + t.cntr(4, 12, O(3, '@same', '6@one'), 'bad') + t.cntr(4, 12, O(6, '@one'));
    [1, 2, 3].forEach(function (i) { s += t.cntr(i, 0, O(3, '@same', i === 1 ? '6@january' : 0)).replace('0 cards', '0 new'); });
    s += t.cell(365, 290, 550, 50, 'people pay today: the newest date', O(4, '@people', 0, ['4@newest']), 'blue') + t.cell(365, 354, 550, 50, 'a value that grows with the time:', O(5, '@grows', 0, ['5@grows']), 'bad') + t.cell(365, 418, 550, 50, 'all new rows go to one place', O(5, '@all', 0, ['5@one']), 'bad');
    for (i = 0; i < 7; i++) s += p('<g transform="translate(' + MX(1) + ' ' + t.pos(1, 4 + i)[1] + ')"><g class="own"><rect x="-122.500" y="-14" width="245" height="26.500" rx="4" fill="#F8E4DC" stroke="#CF8F7C" stroke-width="1.500"/></g>' + text(0, 6.6, 'a payment of January', { a: 'middle', s: 'font-size:20px;font-weight:600;fill:#8E4636' }) + '</g>', O(6, L(6, '@place', i * 130)));
    s += t.tray(1, O(6, '@one'), 'bad') + t.cell(365, 482, 550, 50, 'the fault moves, and stays', O(6, '@moves', 0, ['6@moves']), 'bad');
    return t.end(s, 6, [D.go]);
  };

  S[11] = function () {
    var s = '', F = t.flights('s11'), i, j, Y4 = ['24.6', '25.2', '25.0', '25.2'], H = 150, SX = 500, sw = function (o, on) { return p(t.box(104, 322, 352, 54, '', 27) + '<rect class="own" x="' + (on ? 282 : 108) + '" y="326" width="170" height="46" rx="23" fill="' + (on ? '#CF6D57' : '#4F7FCB') + '"/>' + text(193, 357, 'full year', { a: 'middle', s: 'font-size:22px;font-weight:650;fill:' + (on ? '#4A5670' : '#fff') }) + text(367, 357, 'today', { a: 'middle', s: 'font-size:22px;font-weight:650;fill:' + (on ? '#fff' : '#4A5670') }), o); };
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, i === 4 ? '6@server' : 0)) + t.tx20(X(i) + 20, 180, MO[i - 1], O(0, 0, '4@gets')); s += t.srv(4, H, O(6, '@server', 0, ['6@server']), 'bad');
    s += t.cell(80, 276, 400, 52, 'the test before: green', O(1, '@test', 2, ['1@test']), 'ok') + t.cell(80, 342, 400, 52, 'why?', O(1, '@why', 2, ['1@why']), 'blue');
    s += t.sheet(80, 274, 400, 180, O(2, 0, 0, ['5@changes'])) + t.tx(104, 308, 'the days of the payments', O(2, 0), t.S(22)) + sw(O(2, '@full', '5@today'), 0) + sw(O(5, '@today'), 1) + t.cell(104, 392, 352, 46, '15,000 come in each second', O(3, '@fifteen', 0, ['3@fifteen']), '', t.S(22));
    // the months of a year go to all four
    for (i = 0; i < 12; i++) F.add(2, L(2, '@all', i * 110), t.chipG(t.MON[i], 54, 'blue'), t.wayD(Math.floor(i / 3) + 1, 280, 268, 254), 560);
    for (i = 0; i < 12; i++) F.add(4, L(4, '@days', i * 90), t.qd('blue'), t.wayD(i % 4 + 1, 280, 268, 254), 560); for (i = 0; i < 12; i++) F.add(6, i * 130, t.qd('bad'), t.wayD(4, 280, 268, 254), 560);
    for (i = 1; i < 5; i++) s += t.load(i, Y4[i - 1], O(4, L(4, '@gets', (i - 1) * 110), '5@today'), '', 152) + t.load(i, i < 4 ? '0.0' : '100.0', O(6, i < 4 ? '@server' : '@four'), i < 4 ? '' : 'bad', 152, i < 4 ? 50 : 100);
    var con = function (y, d, b, l1, l2, o2) { return t.ter(SX, y, 700, 4, 'test on a laptop: four small servers, shortened', [['$ java Load by_date ' + d + ' 15000 10', O(b, 0)], ['by_date, days: ' + d + ', 15,000 come in each second', o2[0]], [l1[0], o2[1]], [l1[1], o2[2]]], O(b, 0), 28); };
    k.dir = ''; s += con(274, 'year', 3, [t.green('saved 14,998 in a second,'), t.green('17 still wait after 10 s')], 0, [O(3, '@fifteen'), O(4, '@gets', 0, ['4@gets']), O(4, '@nobody', 0, ['4@nobody'])]);
    s += con(458, 'today', 5, [t.red('saved 6,465 in a second,'), t.red('85,343 still wait after 10 s')], 0, [O(5, '@today'), O(6, '@six', 0, ['6@six']), O(6, '@eighty', 0, ['6@eighty'])]);
    s += t.dots(92, 468, 17, 5, 23, 16, 5.4, t.HOT, O(6, '@eighty')) + t.lbl(280, 566, 'one dot: 1,000 payments', O(6, '@eighty')) + t.cell(80, 584, 400, 48, 'over 80,000 wait', O(6, '@wait', 0, ['6@wait']), 'bad');
    return t.end(s, 6, [], F);
  };

  S[12] = function () {
    var s = '', F = t.flights('s12'), i, MXX = 480, MY = 226, V = { 6001: 59928, 6002: 19201, 6003: 31435 }, f = function (n) { return n.toLocaleString('en-US'); }, px = function (v) { return 110 + v / 65535 * 1060; }, ry = function (i) { return 214 + i * 66; }, rows = [[6001, 4, '@6001', '@59928'], [6002, 4, '@6002', '@19201'], [6003, 4, 0, 0], [6001, 5, '@same', '@number']];
    s += t.cell(80, 104, 360, 52, 'the shard key: the date', O(0, 0, '1@payment'), '') + part('<path class="own" d="M176,130 H414" stroke="#B4553F" stroke-width="3.400"/>', KP(O(1, '@not', '1@payment'))) + t.cell(80, 104, 560, 52, 'the shard key: the payment number', O(1, '@payment', 0, ['1@number']), 'blue');
    s += t.cell(660, 104, 540, 52, 'a date grows with the time', O(1, '@grow', '2@grows'), 'bad') + t.cell(660, 104, 540, 52, 'this number grows too', O(2, '@grows', '4@19201', ['2@grows']), 'bad') + t.cell(660, 104, 540, 52, 'mixed: far from each other', O(4, '@19201'), 'ok');
    [6001, 6002, 6003].forEach(function (n, i) { s += t.cell(80, ry(i), 200, 50, n, O(2, L(2, '@6001', i * 420), 0, i < 2 ? ['4@' + n] : []), i ? '' : '', { nf: 1, s: 'font-size:26px;font-weight:700' }); });
    // the machine
    s += part(t.hl(400, 200, 300, 262) + '<g class="own"><rect x="400" y="200" width="300" height="262" rx="18" fill="#DCE7FA" stroke="#5B7FBF" stroke-width="2.400"/><path d="M400,222 l-26,-12 v52 l26,-12 Z M700,222 l26,-12 v52 l-26,-12 Z" fill="#8FA9D6" stroke="#5B7FBF" stroke-width="2"/><path d="M470,352 c40,-50 120,50 160,0 M470,378 c40,50 120,-50 160,0" fill="none" stroke="#4F7FCB" stroke-width="6" stroke-linecap="round"/></g>' + text(550, 262, 'hash', { a: 'middle', s: 'font-size:38px;font-weight:700' }) + text(550, 440, 'the first 2 bytes of MD5', { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }), KP(O(2, '@mixes', 0, ['2@mixes', '3@hash'])));
    s += t.lbl(300, 188, 'a text goes in', O(3, '@text'), 'blue').replace('x="300"', 'x="180"') + t.lbl(900, 188, 'a number comes out', O(3, '@number'), 'blue');
    rows.forEach(function (q, i) { var v = f(V[q[0]]), y = ry(i), a = i === 2 ? L(4, '@19201', -60) : L(q[1], q[2]), b = i === 2 ? L(4, '@19201', 480) : Math.max(a + 700, L(q[1], q[3])); if (i === 3) s += t.cell(80, y, 200, 50, q[0], O(5, '@same', 0, ['5@same']), 'blue', { nf: 1, s: 'font-size:26px;font-weight:700' });
      F.add(q[1], a, t.chipG(q[0], 62, 'blue'), 'M290,' + (y + 25) + ' L372,' + 236 + ' H420', 420); s += t.cell(790, y, 220, 50, v, O(q[1], b, 0, []), i === 3 ? 'ok' : 'blue', { nf: 1, s: 'font-size:27px;font-weight:700;fill:' + (i === 3 ? '#1F5F40' : '#22304F') }); F.add(q[1], Math.max(0, b - 420), t.qd('blue'), 'M700,236 H728 L786,' + (y + 25), 300); });
    s += t.cell(1030, 412, 170, 50, 'the same', O(5, '@number', 0, ['5@number']), 'ok') + p('<path class="own" d="M1014,239 H1116 V404" fill="none" stroke="#3F8F5F" stroke-width="3" stroke-dasharray="7 6"/>', O(5, '@number'));
    // the line of all numbers
    s += t.line('M110,560 H1170', O(3, '@number'), '#5A6884', 4) + t.lbl(110, 596, '0', O(3, '@number')) + t.lbl(1170, 596, '65,535', O(3, '@number'), 0, 'middle').replace('x="1170"', 'x="1160"');
    [6001, 6002, 6003].forEach(function (n, i) { var w = i === 2 ? O(4, L(4, '@19201', 640)) : O(4, i ? '@19201' : '@59928'); s += p('<path class="own" d="M' + px(V[n]) + ',532 V572" stroke="#3F7BD8" stroke-width="5" stroke-linecap="round"/>' + text(px(V[n]), 522, n, t.SM(22, 'blue')), w) + t.lbl(px(V[n]), 596, f(V[n]), w, 'blue'); });
    s += t.p('<circle class="own" cx="' + px(59928) + '" cy="552" r="24" fill="none" stroke="#3F8F5F" stroke-width="4"/>', O(5, '@finds'));
    return t.end(s, 5, [], F);
  };

  S[13] = function () {
    var s = '', F = t.flights('s13'), i, j, H = 150, HY = 272, big = function (x, a, b, on, w, g) { var z = 'font-size:46px;font-weight:700;fill:'; return p(text(x, HY + 52, a + b, { s: z + '#22304F' }), O(on, w, g)) + p('<text x="' + x + '" y="' + (HY + 52) + '" style="' + z + '#B9C6DC">' + a + '<tspan style="' + z + '#2E5FB4">' + b + '</tspan></text>', O(g[0] === '3' ? 3 : 5, '@' + g.split('@')[1])); };
    for (i = 1; i < 5; i++) s += t.srv(i, H, O(0, 0, 0, i === 1 ? ['4@server'] : i === 2 ? ['5@server'] : [])) + t.tx20(X(i) + 20, 184, 'this one?', O(1, ['@one', '@two', '@three', '@four'][i - 1], '2@zero')) + t.cell(X(i) + 20, 156, 225, 36, 'left: ' + (i - 1), O(2, ['@zero', '@one', '@two', '@three'][i - 1], 0, ['2' + ['@zero', '@one', '@two', '@three'][i - 1]]), 'blue', { nf: 1, s: 'font-size:22px;font-weight:650' });
    s += t.sheet(80, HY, 550, 212, O(0, 0, 0, ['1@hash'])) + t.lbl(606, HY + 36, 'hash of 6001', O(0, 0), 0, 'end') + big(104, '59,9', '28', 0, 0, '3@last');
    s += t.cell(330, HY + 74, 276, 46, 'divide by 4', O(2, '@divide', '3@enough', ['2@divide']), 'blue') + t.cell(330, HY + 74, 276, 46, '100 = 25 x 4', O(3, '@hundred', 4, ['3@hundred']), '') ;
    // small numbers show that only 0, 1, 2 and 3 can be left; and why two digits are enough
    s += t.lbl(80, 541, 'a number', O(2, '@look', 6), 0, 'start') + t.lbl(80, 601, 'what is left', O(2, '@left', 6), 'blue', 'start'); for (i = 0; i < 11; i++) s += t.cell(212 + i * 90, 510, 80, 48, '' + (i + 4), O(2, L(2, '@look', i * 50), 6), '', t.S(24)) + t.cell(212 + i * 90, 570, 80, 48, '' + i % 4, O(2, i < 8 ? ['@zero', '@one', '@two', '@three'][i % 4] : '@three', 6), 'blue', t.S(24, 'blue'));
    s += t.cell(650, HY, 550, 66, '59,928 = 599 x 100 + 28', O(3, '@enough', 5, ['3@enough']), '', t.S(28)) + t.cell(650, HY + 82, 550, 66, '599 x 100: nothing is left', O(3, '@twenty', 5, ['3@twenty']), 'blue', t.S(26, 'blue'));
    // 28 points: seven columns of four
    for (i = 0; i < 7; i++) { var d = ''; for (j = 0; j < 4; j++) d += '<circle cx="' + (122 + i * 40) + '" cy="' + (HY + 92 + j * 28) + '" r="10" fill="#6F9BE6"/>'; s += p('<g class="own">' + d + '<rect x="' + (106 + i * 40) + '" y="' + (HY + 76) + '" width="32" height="116" rx="12" fill="none" stroke="#A9BDDA" stroke-width="2"/></g>', O(4, L(4, '@seven', (i - 7) * 60))); }
    s += t.cell(400, HY + 54, 206, 42, '28 = 7 x 4', O(4, '@seven', 0, ['4@seven']), '', t.S(23)) + t.cell(400, HY + 104, 206, 42, 'left: 0', O(4, '@zero', 0, ['4@zero']), 'blue', t.S(23, 'blue')) + t.cell(400, HY + 154, 206, 42, '0 + 1 = 1', O(4, '@plus', 0, ['4@plus']), '', t.S(23));
    s += t.sheet(650, HY, 550, 212, O(5, 0, 0, ['5@next'])) + t.lbl(1176, HY + 36, 'hash of 6002', O(5, 0), 0, 'end') + big(674, '19,2', '01', 5, 0, '5@ends') + p('<g class="own"><circle cx="692" cy="' + (HY + 92) + '" r="10" fill="#6F9BE6"/></g>', O(5, '@one')) + t.lbl(720, HY + 99, 'only one point', O(5, '@one'), 0, 'start');
    s += t.cell(970, HY + 54, 206, 42, '1 = 0 x 4 + 1', O(5, '@one', 0, []), '', t.S(23)) + t.cell(970, HY + 104, 206, 42, 'left: 1', O(5, '@left', 0, ['5@left']), 'blue', t.S(23, 'blue')) + t.cell(970, HY + 154, 206, 42, '1 + 1 = 2', O(5, '@plus', 0, ['5@plus']), '', t.S(23));
    s += p('<g transform="translate(' + MX(1) + ' 222)">' + t.cardG(6001, 'blue') + '</g>', O(4, L(4, '@server', 620))) + p('<g transform="translate(' + MX(2) + ' 222)">' + t.cardG(6002, 'blue') + '</g>', O(5, L(5, '@server', 620)));
    F.add(4, L(4, '@server', 40), t.chipG('6001', 64, 'blue'), 'M220,276 V226', 480); F.add(5, L(5, '@server', 40), t.chipG('6002', 64, 'blue'), 'M700,300 C640,262 498,280 498,226', 480);
    s += t.fnc(80, 500, 690, [[t.FN.day2, O(6, 0), 'del'], [t.FN.num2, O(6, '@changes', 0, []), 'add']], O(6, 0, 0, ['6@program']), 34) + t.two(790, 500, 410, 62, '% 4', 'what is left after the division by 4', O(6, '@line', 0, ['6@line']), '', [22, 20.5]) + t.cell(790, 576, 410, 54, 'a split by hash', O(6, '@split', 0, ['6@hash']), 'blue');
    return t.end(s, 6, [], F);
  };
})();
