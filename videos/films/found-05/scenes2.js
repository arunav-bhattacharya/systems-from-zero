/* Step 9: the code of the job beside the stage: four workers make the reports, one worker makes the checks. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, hl = t.hl, FI = t.FI, MA = t.MA, LI = t.LI;
  S[9] = function () {
    var s = '', F = t.flights('s9'), N = O(0, 0), i, X = function (i) { return MA.x + 66 + i * 106; }, CY = 352, E = '3@part', D = '4@code', g = function (q) { return '<tspan fill=#8FBF9A#>' + q + '</tspan>'; };
    s += t.file(N) + [0, 1, 2, 3].map(function (i) { return t.fileRow(i, O(0, 0, 0, i ? [] : ['3@first'])); }).join('') + t.fileMore(O(0, 0, D)) + t.fileSum(O(0, 0, D, ['3@last'])) + t.fileSum(O(4, '@thousand'), '1,000 lines') + t.a1(N) + t.machine(O(0, 0, D), 'the machine, 4 cores') + t.machine(O(4, '@code'), 'the machine') + t.a2(N) + t.list(O(0, 0, 0, ['1@list'])) + [['rosa', '540'], ['adam', '20'], ['eli', '7']].map(function (q, i) { return t.listRow(i, q[0], q[1], N); }).join('') + t.listMore(O(0, 0, D)) + t.listSum(O(0, 0, D, ['1@shops'])) + t.a3(N) + t.bank(N) + t.until(N);
    for (i = 0; i < 4; i++) s += p(t.coreG(X(i), CY, 32), i ? O(0, 0, D) : N) + t.tx(X(i), 410, i ? 'core ' + (i + 1) : 'core 1', i ? O(0, 0, D) : N, SM(20.5));
    // the code: two parts
    s += t.ed(80, 448, 560, 'the code of the job', [[g('// part 1: the checks'), O(1, '@opens')], ['checkAll(file, workers = 1)', O(1, '@opens', 0, ['3@single'])], [g('// part 2: the reports'), O(1, '@opens', 0, ['1@part'])], ['reportAll(shops, workers = cores)', O(1, '@opens', 0, ['2@many'])]], O(1, '@opens'), 31, 4);
    // part two: each worker takes the next shop, four reports grow at the same time
    ['rosa', 'adam', 'eli', 'shop 4'].forEach(function (n, i) { var a = L(2, '@next', i * 160), x = X(i), rp = function (lay) { return t.repG(x - 42, 160, 84, 126, '', '', lay); };
      s += p(t.coreG(x, CY, 32, 'lila') + t.wkG(x, CY, .95, '', 'lila'), O(2, L(2, '@worker', i * 90), E)) + p(rp('page'), O(2, a + 700, E)) + p(rp('tab'), O(2, a + 1100, E)) + p(rp('pic'), O(2, a + 1500, E)) + t.tx(x, 308, n, O(2, a + 700, E), SM(20.5, 'lila'));
      F.add(2, a, '<g class="own"><rect x="-38" y="-15" width="76" height="30" rx="7" fill="#E9E1F3" stroke="#8E78B0" stroke-width="1.800"/></g>' + text(0, 7, n, SM(20, 'lila')), 'M' + (LI.x + 50) + ',' + (161 + i * 34) + ' C800,' + (150 + i * 20) + ' ' + (x + 60) + ',170 ' + x + ',240', 640); });
    s += t.cell(664, 470, 536, 124, '', O(2, '@four', E), 'lila') + t.tx(932, 518, '4 cores, 4 workers', O(2, '@four', E), SM(30, 'lila')) + t.tx(932, 566, 'each core has work', O(2, '@four', E), SM(22));
    // part one: a single worker, and three free places
    s += p(t.coreG(X(0), CY, 32, 'on') + t.wkG(X(0), CY, .95), O(3, '@single')); for (i = 1; i < 4; i++) s += t.tx(X(i), 306, 'free', O(3, L(3, '@single', 200 + i * 120), D), SM(21, 'off'));
    s += t.seq([[3, '@first', 'line 1'], [3, '@line', 'line 2'], [3, '@last', 'line 960,000'], [4, '@code', null], [4, '@thousand', 'line 1,000']], function (v, o, kind) { return p('<g class="own"><rect x="' + (MA.x + 20) + '" y="176" width="176" height="44" rx="8" fill="#DCE7FA" stroke="#4F7FCB" stroke-width="2"/></g>' + t.mo(MA.x + 108, 205, v, 21, '#22304F', 600, 'middle') + t.path('M' + X(0) + ',226 V300', '#4F7FCB', 3), o); });
    s += p(t.path('M' + (FI.x + 8) + ',150 V408', '#4F7FCB', 4) + t.path('M' + (FI.x + 2) + ',400 l6,9 l6,-9', '#4F7FCB', 4), O(3, '@last'));
    s += t.cell(664, 470, 536, 124, '', O(3, '@single', 4), 'blue') + t.tx(932, 518, '4 cores, 1 worker', O(3, '@single', 4), SM(30, 'blue')) + t.tx(932, 566, 'three cores are free', O(3, '@single', 4), SM(22));
    // the first day of this code
    s += t.sheet(664, 448, 536, 188, O(4, 0)) + p(t.askG(706, 542, 26), O(4, 0, '4@code')) + t.tx(752, 551, 'Why only one worker?', O(4, '@why', '4@code'), SZ(26, 'blue'));
    s += p('<rect class="own" x="688" y="470" width="116" height="112" rx="10" fill="#fff" stroke="#6E86AB" stroke-width="2.200"/><path class="own" d="M688,500 V480 a10,10 0 0 1 10,-10 h96 a10,10 0 0 1 10,10 v20 Z" fill="#4F7FCB"/>' + text(746, 550, 'day 1', SM(25)), O(4, '@code')) + t.tx(828, 498, 'the first days of Fernpay', O(4, '@new'), SZ(23)) + t.tx(828, 538, '1,000 payments in a day', O(4, '@thousand', 0, ['4@payments']), SZ(25, 'blue')) + t.cell(828, 562, 348, 54, '1,000 x 10 ms = 10 s', O(5, '@ten'), 'ok', SZ(25, 'ok'));
    return F.out({ s: s, dy: 0 }, 5);
  };
})();
