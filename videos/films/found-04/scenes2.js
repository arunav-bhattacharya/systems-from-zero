/* Steps 5 to 9: the rates, the sizes, two people and one average, the middle and the largest, one list for each person. The sheet "Postly: the load" gets its first lines here. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY;
  var ON = O(0, 0);

  S[5] = function () {
    var s = '', i, j, g = '';
    s += t.who(80, 104, t.FACE.boss, 'The boss', 'of Emma', O(1, 0, 2)) + part(t.hl(300, 110, 380, 74) + '<path class="own" d="M314,110 H666 a14,14 0 0 1 14,14 V170 a14,14 0 0 1 -14,14 H314 a14,14 0 0 1 -14,-14 V162 L284,154 L300,142 V124 a14,14 0 0 1 14,-14 Z" fill="#E6EAF1" stroke="#A3AEC2" stroke-width="2"/>' + text(490, 156, 'a lot of traffic!', SM(27, 'q')), KP(t.now0(O(1, '@lot', 2)))) + t.cell(300, 216, 600, 84, 'a lot / a lot = ?', O(1, '@calculate', 2, ['1@nobody']), 'off', SZ(34, 'q'));
    // the people, Postly, the phones
    s += t.panel(80, 104, 300, 236, '20,000,000 people', O(2, '@twenty', 0, ['2@people'])) + p(t.dotG(112, 168, 20, 10, 12.4, 13, 3.6, '#4F7FCB'), O(2, '@twenty')) + t.tx(230, 326, '1 dot = 100,000 people', O(2, '@twenty'), t.K20M);
    s += part(t.hl(560, 152, 180, 140) + '<rect class="own" x="560" y="152" width="180" height="140" rx="20" fill="#2E5FB4"/><rect class="own" x="618" y="176" width="64" height="48" rx="7" fill="#fff"/><path class="own" d="M624,220 l17,-20 12,11 9,-9 16,18 Z" fill="#8FB0EA"/><circle class="own" cx="665" cy="190" r="5" fill="#EBC873"/><text class="own" x="650" y="264" text-anchor="middle" style="font-size:28px;font-weight:700;fill:#fff">Postly</text>', KP(t.now0(O(2, '@postly'))));
    s += t.arrow('M392,222 H546', 552, 222, 'r', O(2, '@write'), '#5F7FB8') + p(t.pic(428, 222, 36, 25, 'any') + t.pic(482, 222, 36, 25, 'any'), O(2, '@write')) + t.tx(470, 190, '20 posts', O(2, '@twenty#2', 0, ['2@posts']), SM(24)) + t.tx(470, 268, 'in a second', O(2, '@second', 4), SM(21));
    s += t.arrow('M748,222 H900', 906, 222, 'r', O(3, '@thousand'), '#5F7FB8') + t.tx(828, 190, '2,000 reads', O(3, '@thousand', 0, ['3@read']), SM(24)) + t.tx(828, 268, 'in a second', O(3, '@second', 4), SM(21));
    s += t.panel(916, 104, 284, 236, 'people open the app', O(3, '@opens')); for (i = 0; i < 20; i++) g += t.mph(946 + (i % 10) * 25, 186 + Math.floor(i / 10) * 54, 1.15, 'wait'); s += p(g, O(3, '@opens')) + t.tx(1058, 312, '1 phone = 100 reads', O(3, '@opens'), t.K20M);
    [470, 828].forEach(function (x) { s += part('<rect class="hl" x="' + (x - 66) + '" y="244" width="132" height="36" rx="9"/><rect class="own" x="' + (x - 60) + '" y="248" width="120" height="30" rx="8" fill="#DCE7FA" stroke="#2F62C4" stroke-width="2"/>' + text(x, 269, 'in a second', SM(20.5, 'blue')), KP(t.now0(O(4, 0, 0, ['4@rate'])))); });
    s += part(t.hl(486, 300, 328, 42) + t.box(486, 300, 328, 42, 'blue', 20) + text(650, 328, 'rate = how many in one second', SM(21, 'blue')), KP(t.now0(O(4, '@rate', 0, ['4@rate']))));
    // the calculation
    s += t.who(80, 380, 'Emma', 'Emma', 'counts', O(2, 0, 5, ['2@emma'])) + part(t.hl(80, 364, 636, 276) + '<rect class="sheet" x="80" y="364" width="636" height="276" rx="14"/>' + text(104, 400, 'How many reads for one post?', SZ(23)), KP(O(5, 0))) + t.cell(104, 424, 320, 64, '2,000 / 20', O(5, '@thousand', '5@hundred'), '', SZ(30)) + t.cell(104, 424, 320, 64, '2,000 / 20 = 100', O(5, '@hundred', 0, ['5@hundred']), 'blue', SZ(30, 'blue')) + t.tx(200, 618, '1 post', O(5, '@post'), SM(21));
    s += p(t.pic(200, 560, 66, 45, 'any'), O(5, '@post')) + t.arrow('M312,552 H440', 446, 552, 'r', O(5, '@reads'), '#4F7FCB') + t.tx(376, 586, '100 reads', O(5, '@reads'), SM(21)); g = ''; for (i = 0; i < 10; i++) for (j = 0; j < 10; j++) g += t.mph(472 + j * 24, 382 + i * 23.4, .66, 'wait'); s += p(g, O(5, '@hundred')) + t.tx(580, 628, '1 phone = 1 read', O(5, '@hundred', 0, []), t.K20M);
    s += t.load(O(2, '@emma'), [O(2, '@twenty#2', 0, ['2@posts']), O(3, '@thousand', 0, ['3@read'])]);
    return { s: s, dy: 0 };
  };

  S[6] = function () {
    var s = '', i;
    s += t.cell(80, 104, 636, 100, 'posts: 20 in a second', O(1, 0, 2), '', SZ(31)) + t.cell(740, 104, 460, 100, 'Is this enough?', O(1, '@enough', 2), 'blue', SZ(29, 'blue')) + t.cell(80, 224, 1120, 90, 'size = how many bytes', O(1, '@size', 2, ['1@size']), 'blue', SZ(31, 'blue'));
    var lane = function (b, y, n, sz, kind, cap) { var g = ''; for (i = 0; i < 20; i++) g += t.pic(312 + i * 33, y + 70, 28, 38, kind); return t.sheet(80, y, 1120, 112, O(b, 0)) + t.cell(98, y + 34, 176, 44, '20 in a second', O(b, 0, 0, ['4@rate']), '', SZ(21)) + p(g, O(b, 0)) + t.tx(298, y + 36, n, O(b, sz), SZ(22)) + t.tx(1184, y + 36, cap[0], O(b, cap[1]), { a: 'end', s: 'font-size:22px;font-weight:650;fill:#22304F' }); };
    s += lane(2, 104, '20 texts, 200 bytes each', '@two', 'text', ['4,000 bytes', '@four']) + lane(3, 228, '20 photos, 2,000,000 bytes each', '@two', 'any', ['40,000,000 bytes', '@forty']);
    s += p(t.path('M980,174 H1118', '#4F7FCB', 4), O(2, '@four')) + p(t.mph(1152, 174, 1.3, 'idle'), O(2, '@phone')) + p(t.GOOD(1174, 192, 11), O(2, '@can'));
    s += p('<rect class="own" x="980" y="272" width="204" height="58" rx="8" fill="#4F7FCB"/>' + '<text class="own" x="1082" y="308" text-anchor="middle" style="font-size:21px;font-weight:650;fill:#fff">not to scale</text>', O(3, '@forty'));
    // one letter is one byte
    s += t.panel(80, 364, 636, 276, 'how a computer counts the size', O(1, '@computer', 2)); 'Good'.split('').forEach(function (c, i) { var o = O(1, L(1, '@letter', i * 110), 2); s += t.cell(124 + i * 140, 420, 120, 96, c, o, '', { s: 'font-size:52px;font-weight:650;fill:#22304F' }) + t.tx(184 + i * 140, 552, '1 byte', O(1, L(1, '@byte', i * 110 - 200), 2), SM(23, 'blue')); }); s += t.tx(398, 606, '4 letters = 4 bytes', O(1, '@byte', 2), SM(25, 'blue'));
    // the calculation
    s += t.panel(80, 364, 636, 276, 'How many bytes in one second?', O(2, 0, '5@load')) + t.cell(104, 416, 588, 58, '20 x 200 = 4,000 bytes', O(2, '@four', '5@load', ['2@four']), '', SZ(25)) + t.cell(104, 486, 588, 58, '20 x 2,000,000 = 40,000,000 bytes', O(3, '@forty', '5@load', ['3@forty']), '', SZ(25)) + t.cell(104, 556, 588, 58, '40,000,000 / 4,000 = 10,000 times more', O(4, '@ten', '5@load', ['4@ten']), 'blue', SZ(25, 'blue'));
    s += part(t.hl(80, 364, 636, 276) + t.box(80, 364, 636, 276, 'blue', 16) + text(398, 446, 'load = all this work together', SM(29, 'blue')), KP(t.now0(O(5, '@load')))) + part(t.hl(108, 490, 580, 116) + t.box(108, 490, 580, 116, '', 12) + text(398, 538, 'load parameter', SM(34, 'blue')) + text(398, 580, 'a number that describes it', SM(24)), KP(t.now0(O(5, '@number', 0, ['5@called']))));
    s += t.load(ON, [O(0, 0, 0, ['5@number']), O(0, 0, 0, ['5@number']), O(4, '@size', 0, ['4@size', '5@number'])]);
    return { s: s, dy: 0 };
  };

  S[7] = function () {
    var s = '', M = t.movers('s7m'), i, X = function (v) { return 180 + v * 2.3; };
    // to follow
    s += part(t.hl(80, 176, 330, 236) + '<rect class="sheet" x="80" y="176" width="330" height="236" rx="18"/>' + text(245, 380, 'David', SM(28)), KP(O(1, 0, 2))) + t.face(245, 336, 1.5, 'cu8', O(1, 0, 2));
    s += part(t.hl(760, 176, 440, 236) + '<rect class="sheet" x="760" y="176" width="440" height="236" rx="18"/>' + text(930, 228, 'the page of Ana', SZ(25)), KP(O(1, 0, 2))) + t.face(844, 304, 1.2, 'cu9', O(1, 0, 2)) + part('<rect class="hl" x="926" y="248" width="156" height="60" rx="16"/><rect class="own" x="930" y="252" width="148" height="52" rx="13" fill="#2F62C4"/><text class="own" x="1004" y="287" text-anchor="middle" style="font-size:25px;font-weight:650;fill:#fff">Follow</text>', KP(t.now0(O(1, '@follow', 2, ['1@follow'])))) + M.add(t.fingerG(0, 0, 1.3), [[1, '@follow', 1060, 330, 10], [1, '@person', 1060, 290, 300], [1, '@see', 1060, 330, 300], [1, '@new', 1060, 330, 200, 0]]);
    s += t.arrow('M424,294 H738', 744, 294, 'r', O(1, '@person', 2), '#2F62C4') + t.tx(584, 272, 'David follows Ana', O(1, '@person', 2), SM(25, 'blue')) + t.cell(784, 340, 392, 52, 'follower: David', O(1, '@then', 2, ['1@follower']), 'blue', SZ(25, 'blue'));
    // five, and three million
    s += t.sheet(80, 104, 340, 236, O(2, 0, 0, ['2@david'])) + t.face(140, 200, .92, 'cu8', O(2, 0)) + t.tx(196, 156, 'David', O(2, 0), SZ(25)) + t.tx(196, 190, '5 followers', O(2, '@five', 0, ['2@five']), SZ(25, 'blue')); for (i = 0; i < 5; i++) s += t.face(128 + i * 61, 306, .6, t.FRIENDS[i], O(2, L(2, '@five', i * 80)));
    s += t.sheet(444, 104, 756, 236, O(2, '@singer', 0, ['2@singer'])) + t.face(504, 200, .92, 'cu14', O(2, '@singer')) + t.tx(560, 156, 'the singer', O(2, '@singer'), SZ(25)) + t.tx(560, 190, '3,000,000 followers', O(2, '@three', 0, ['2@three']), SZ(25, 'blue')) + p(t.markG(1178, 220, 300, '#2F62C4', 23.6, 7), O(2, '@three')) + t.tx(1180, 156, '1 mark = 10,000 people', O(2, '@three'), { a: 'end', s: 'font-size:20.5px;fill:#4A5670' });
    // last week and today
    s += t.sheet(80, 364, 1120, 100, O(3, 0, 5)) + part(t.hl(104, 382, 500, 64) + t.box(104, 382, 500, 64, '', 12) + text(128, 422, 'last week:', { s: 'font-size:23px;fill:#4A5670' }) + text(580, 422, 'the singer joins Postly', { a: 'end', s: 'font-size:24px;font-weight:650;fill:#22304F' }), KP(t.now0(O(3, '@came', 5, ['3@came'])))) + t.arrow('M614,414 H660', 666, 414, 'r', O(3, '@today', 5), '#5F7FB8') + part(t.hl(676, 382, 500, 64) + t.box(676, 382, 500, 64, 'blue', 12) + text(700, 422, 'today:', { s: 'font-size:23px;fill:#4A5670' }) + t.pic(890, 414, 62, 42, 'singer') + text(1152, 422, 'the first photo', { a: 'end', s: 'font-size:24px;font-weight:650;fill:#22468F' }), KP(t.now0(O(3, '@today', 5, ['3@first']))));
    s += t.sheet(80, 364, 1120, 100, O(5, 0)) + t.cell(104, 382, 700, 64, '3,000,000 / 20,000,000', O(5, '@three', '5@zero'), '', SZ(29)) + t.cell(104, 382, 700, 64, '3,000,000 / 20,000,000 = 0.15', O(5, '@zero', 0, ['5@zero']), 'blue', SZ(29, 'blue')) + t.tx(830, 424, '0.15 more for each person', O(5, '@each'), SZ(25, 'blue'));
    // the average on a scale
    s += t.sheet(80, 480, 1120, 160, O(4, 0)) + t.tx(104, 516, 'followers, on average', O(4, 0), SZ(22)) + p(t.path('M' + X(0) + ',584 H' + X(400), '#8FA3C4', 4) + [0, 100, 200, 300, 400].map(function (v) { return t.path('M' + X(v) + ',576 v16', '#8FA3C4', 3) + text(X(v), 622, String(v), { a: 'middle', s: 'font-size:21px;fill:#4A5670' }); }).join(''), O(4, 0));
    s += M.add('<path class="own" d="M0,0 L-13,-26 H13 Z" fill="#2F62C4" stroke="#fff" stroke-width="2"/>', [[4, '@two', X(200), 578, 10], [6, '@point', X(200.15), 578, 600]]) + t.tx(X(200), 540, 'before the singer: 200', O(4, '@two', '6@went', ['4@two']), SM(25, 'blue')) + t.tx(X(200), 540, 'from 200 to 200.15', O(6, '@went', 7, ['6@point']), SM(25, 'blue')) + t.tx(X(200), 540, 'the average: 200.15', O(7, 0), SM(25, 'blue')) + part(t.hl(884, 504, 292, 62) + t.box(884, 504, 292, 62, 'bad', 12) + text(1030, 543, 'where is the singer?', SM(24, 'bad')), KP(t.now0(O(7, '@not', 0, ['7@singer']))));
    return t.end(s, 7, [M.go]);
  };

  S[8] = function () {
    var s = '', M = t.movers('s8m'), i, X0 = 112, PXX = 4.5, Y0 = 594, K8 = .33, P0 = [[1, 1], [50, 21], [90, 130], [99, 457]];
    var f = function (n) { for (var j = 1; j < 4; j++) if (n <= P0[j][0]) { var a = P0[j - 1], b = P0[j], u = (n - a[0]) / (b[0] - a[0]); return a[1] * Math.pow(b[1] / a[1], u); } return 457; }, bar = function (i, n, c) { var h = Math.max(2, f(n) * K8); return 'M' + (X0 + i * PXX).toFixed(1) + ',' + Y0 + ' v-' + h.toFixed(1) + ' h3.4 V' + Y0 + ' Z '; };
    s += t.con({ M: M, main: 'TimelineCostDemoKt', x: 80, y: 104, w: 1120, H: 33, n: 5, at: [1, '@builds'], tab: [2, '@program'], typ: 's8c', title: 'Emma: a small network on her laptop, 100,000 people, shortened', head: 'load parameters of the network', rows: [['  users                  100,000', O(2, '@program+300')], ['  followers per account  mean 50.8   p50 21   p99 457   p99.9 2,733   max 67,725', O(2, '@counts+500', 0, ['2@fifty', '3@twenty', '4@four', '5@sixty'])]] });
    s += t.panel(80, 364, 636, 276, 'a sample: 100 people, one bar each', O(2, '@counts', 3)) + t.panel(80, 364, 636, 276, 'the same people, sorted by followers', O(3, 0));
    var d1 = '', d2 = '', rnd = function (v) { var q = Math.sin(v * 12.9898) * 43758.5453; return q - Math.floor(q); }, MIX = []; for (i = 1; i <= 99; i++) MIX.push(i); MIX.sort(function (a, b) { return rnd(a) - rnd(b); }); for (i = 1; i <= 99; i++) { d1 += bar(MIX.indexOf(i) + 1, i); d2 += bar(i, i); }
    s += p('<path class="own" d="' + d1 + '" fill="#8FA3C4"/>', O(2, '@counts', '3@sorts')) + p('<path class="own" d="' + d2 + '" fill="#8FA3C4"/>', O(3, '@sorts')) + p(t.path('M104,' + Y0 + ' H704', '#8FA3C4', 2.4) + text(398, 624, 'the bars are a sketch, the numbers are measured', t.K20M), O(2, '@counts'));
    s += p(t.path('M104,' + (Y0 - 51 * K8) + ' H706', '#C98A2B', 2.4, '7 6') + text(706, Y0 - 51 * K8 - 10, 'average: 51', { a: 'end', s: 'font-size:20.5px;font-weight:650;fill:#7A5316' }), O(2, '@fifty', 0, ['2@fifty']));
    var mk = function (i, n, lab, x, y, o) { return part('<rect class="hl" x="' + (x - 76) + '" y="' + (y - 26) + '" width="152" height="36" rx="8"/>' + text(x, y, lab, SM(22, 'blue')), KP(t.now0(o))) + p('<path class="own" d="' + bar(i, n) + '" fill="#2F62C4" stroke="#2F62C4" stroke-width="2"/>' + t.path(n === 99 ? 'M522,462 H552' : 'M' + x + ',' + (y + 12) + ' L' + (X0 + i * PXX + 2) + ',' + (Y0 - f(n) * K8 - 8), '#2F62C4', 2), Object.assign({}, o, { now: [] })); };
    s += mk(50, 50, 'middle: 21', 339, 520, O(3, '@middle', 0, ['3@twenty'])) + mk(99, 99, 'p99: 457', 466, 470, O(4, '@four', 0, ['4@ninety#2']));
    s += p('<path class="own" d="M574,' + Y0 + ' V478 l16,-8 V' + Y0 + ' Z M574,462 l16,-8 V412 H574 Z" fill="#C4674F"/>' + text(706, 404, 'largest: 67,725', { a: 'end', s: 'font-size:23px;font-weight:700;fill:#8E4636' }), O(5, '@largest', 0));
    s += t.load(ON, [ON, ON, ON, O(6, '@write')], { slots: [O(6, '@middle', 0, ['6@middle']), O(6, '@p', 0, ['6@p']), O(6, '@largest', 0, ['6@largest'])], empty: 1 }) + t.tx(t.LS.x + 20, t.loadY(4) + 24, 'numbers of Postly, not of the small network', O(6, '@write', 0, []), { s: 'font-size:20.5px;fill:#4A5670' });
    return k.typed(t.end(s, 6, [M.go]), 6);
  };

  S[9] = function () {
    var s = '', i, g = '', row = function (x, y, w, who, name, tm, kind, cap, o) { return part('<rect class="hl" x="' + x + '" y="' + y + '" width="' + w + '" height="132" rx="12"/><rect class="own" x="' + (x + 3) + '" y="' + (y + 3) + '" width="' + (w - 6) + '" height="126" rx="10" fill="#fff" stroke="#B9C6DC" stroke-width="1.700"/>' + t.mini(x + 28, y + 42, .38, who) + text(x + 52, y + 34, name, SZ(21)) + text(x + w - 14, y + 34, tm, { a: 'end', s: 'font-size:20px;fill:#4A5670' }) + t.pic(x + w / 2 - 44, y + 86, 100, 66, kind) + text(x + w / 2 + 18, y + 94, cap, SZ(21)), KP(t.now0(o))); };
    // your phone, and the first page
    s += p(t.bigP(80, 104, 270, 536, text(215, 156, 'Postly', SM(25)) + t.path('M100,172 H330', '#DCE4F0', 2)), ON) + part('<rect class="hl" x="150" y="290" width="130" height="130" rx="65"/>' + t.askG(215, 355, 50), KP(t.now0(O(1, '@show', 3, ['1@what'])))) + t.tx(215, 612, 'your phone', ON, SM(21));
    // whom you follow, and what they write
    s += t.panel(376, 104, 500, 236, 'You follow two people', O(1, '@follow', 0, ['1@follow']));
    [['cu9', 'Ana', '@ana', 12, 1, '12:01', 'sun', 'sun!', [2, '@ana'], '@one'], ['cu4', 'Ben', '@ben', 12, 3, '12:03', 'bike', 'new bike', [2, '@ben'], '@two']].forEach(function (q, i) { var y = 156 + i * 92; s += p(t.box(394, y, 464, 80, 'off', 12).replace('stroke-dasharray="7 6"', ''), O(1, q[2])) + t.face(438, y + 66, .62, q[0], O(1, q[2])) + t.tx(480, y + 48, q[1], O(1, q[2]), SZ(24)) + t.clk(590, y + 40, 24, q[3], q[4], O(2, q[9], 0, ['2' + q[9]])) + t.tx(622, y + 48, q[5], O(2, q[9]), SZ(22)) + part('<rect class="hl" x="690" y="' + (y + 6) + '" width="164" height="68" rx="9"/>' + t.pic(728, y + 40, 62, 44, q[6]) + text(766, y + 47, q[7], SZ(20.5)), KP(t.now0(O(2, q[8][1], 0, ['2' + q[8][1]])))); });
    s += row(96, 186, 238, 'cu4', 'Ben', '12:03', 'bike', 'new bike', O(3, '@top', 0, ['3@ben'])) + row(96, 322, 238, 'cu9', 'Ana', '12:01', 'sun', 'sun!', O(3, '@ana', 0, ['3@ana']));
    s += t.tx(215, 486, 'newest first', O(3, '@newest'), SM(21, 'blue'));
    // the name
    s += p(t.path('M358,190 H366 V454 H358', '#2F62C4', 4) + t.path('M366,396 H380', '#2F62C4', 4), O(4, '@called')) + part(t.hl(384, 358, 492, 78) + t.box(384, 358, 492, 78, 'blue', 14) + text(408, 406, 'home timeline', SZ(27, 'blue')), KP(t.now0(O(4, '@home', 0, ['4@timeline'])))) + t.tx(856, 405, 'here: home list', O(4, '@say', 0, ['4@list#2']), { a: 'end', s: 'font-size:25px;font-weight:650;fill:#22468F' });
    // the phone of Ben, and the phones of all
    s += part(t.hl(930, 104, 270, 536) + t.bigP(930, 104, 270, 536, text(1065, 156, 'Postly', SM(25)) + t.path('M950,172 H1180', '#DCE4F0', 2)) + text(1065, 612, 'the phone of Ben', SM(21)), KP(t.now0(O(5, '@ben', 0, ['5@home'])))) + row(946, 186, 238, 'cu3', 'Cleo', '12:02', 'any', 'hello!', O(5, '@follows')) + row(946, 322, 238, 'cu8', 'David', '12:00', 'noodles', 'eat here!', O(5, '@other'));
    for (i = 0; i < 60; i++) { var x = 396 + (i % 20) * 24.4, y = 482 + Math.floor(i / 20) * 38; g += '<g class="own" transform="translate(' + x.toFixed(1) + ' ' + y + ')"><rect x="-8" y="-15" width="16" height="30" rx="3.500" fill="#fff" stroke="#5F7FB8" stroke-width="2"/><path d="M-4,-8 h' + (4 + i * 7 % 5) + ' M-4,-2 h' + (3 + i * 5 % 6) + ' M-4,4 h' + (4 + i * 3 % 5) + '" stroke="' + ['#2F62C4', '#C4674F', '#3F8F5F', '#C98A2B'][(i * 7 + i % 3) % 4] + '" stroke-width="2.600"/></g>'; }
    s += p(g, O(5, '@each')) + t.tx(628, 618, '20,000,000 people, 20,000,000 lists', O(5, '@each', 0, ['5@own']), SM(24, 'blue'));
    return { s: s, dy: 0 };
  };
})();
