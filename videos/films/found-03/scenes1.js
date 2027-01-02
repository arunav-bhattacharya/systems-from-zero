/* Steps 2 to 4: both servers are green; the radio quiz with one phone line; where Fernpay is different. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, V = t.SV;

  S[2] = function () {
    var s = '', M = t.movers('s2m'), i;
    s += t.who(80, 104, 'Max', 'Max', 'developer at Fernpay', O(0, 0, 0, ['1@max']));
    s += part(t.hl(80, 204, 290, 84) + t.box(80, 204, 290, 84, 'blue', 14) + text(150, 240, 'on call', SZ(25, 'blue')) + text(150, 270, 'his phone can ring', SZ(20.5, 'blue')), KP(t.now0(O(1, '@call', 0, ['1@call'])))) + p(t.mph(114, 246, 1.5, 'wait'), O(1, '@call')) + p('<g class="own" fill="none" stroke="#2F62C4" stroke-width="3" stroke-linecap="round"><path d="M94,234 q-6,12 0,24 M134,234 q6,12 0,24"/></g>', O(1, '@rings'));
    var ck = function (m, o) { return p(t.stcG(604, 126, 20, 9, m) + text(634, 135, 'Friday, 21:' + (m < 10 ? '0' : '') + m, SZ(24)), o); }; s += ck(0, O(2, '@nine', '3@since')) + ck(10, O(3, '@since'));
    s += t.who(470, 176, t.COL, 'A colleague', 0, O(2, '@colleague', 0, ['2@colleague']));
    var land = '@version+750';
    s += t.servers(O(0, 0)) + t.srv(1, [[0, 0, 'works', ''], [3, '@busy', '100% busy', '', ['3@busy']]]) + t.srv(2, [[0, 0, 'works', ''], [2, land, 'starts again', 'off'], [3, '@green', 'works', '', ['3@green']], [3, '@busy', '100% busy', '', ['3@busy']]]);
    s += t.cap([[0, 0, 'the two servers'], [2, '@thirty', '30 seconds'], [3, '@green', 'both are green', 'ok']]);
    s += M.add(t.parcelG('new version', 136), [[2, '@version', 640, 262, 10], [2, '@version', 950, 262, 640], [2, '@version', 980, 262, 150, 0]]);
    // the graph of the evening: minutes from 20:40 to 22:00 are enough here
    var G = t.graph({ id: 's2g', w: 560, h: 262, y: 378, X: [-10, 10], max: 900, ys: [0], ticks: [[-10, '20:50', 'start'], [0, '21:00'], [10, '21:10', 'end']], title: 'phones that see “paid”, in one second' });
    s += G.base(O(2, '@nine')) + G.line([[-10, 800], [0, 800]], 'good', O(2, '@nine')) + G.say(-5, 800, '800', O(4, '@eight'), 'ok', 'middle', 32) + G.line([[0, 800], [.6, 0], [10, 0]], 'bad', O(4, '@now')) + G.say(5, 0, '0', O(4, '@zero'), 'bad', 'middle', -16);
    // the restaurant: a table, the guest, the phone
    s += t.sheet(664, 378, 536, 262, O(5, 0)) + t.tx(688, 414, 'in a restaurant', O(5, '@restaurant'), SZ(23)) + t.who(688, 430, t.GUEST, 'A guest', 'presses “pay”', O(5, '@guest', 0, ['5@guest']));
    s += p('<path class="own" d="M700,592 H930 M736,592 v28 M894,592 v28" stroke="#A88A5E" stroke-width="7" stroke-linecap="round"/><ellipse class="own" cx="770" cy="580" rx="34" ry="8" fill="#fff" stroke="#8FA3C4" stroke-width="2"/><path class="own" d="M846,560 h26 l-4,26 h-18 z" fill="#E8EFFA" stroke="#8FA3C4" stroke-width="2"/>', O(5, '@restaurant'));
    s += t.bigPh(1010, 394, 150, 230, [[5, '@guest', 'pay', 'idle'], [5, '@wheel', 'one moment', 'wait'], [5, '@no', 'No answer', 'gone']]);
    for (i = 1; i <= 8; i++) s += M.add(text(980, 530, i + ' s', { a: 'end', s: 'font-size:30px;font-weight:700;fill:#22304F' }), [[5, L(5, '@turns', (i - 1) * 300), 0, 0, 10]].concat(i < 8 ? [[5, L(5, '@turns', i * 300 - 40), 0, 0, 60, 0]] : []));
    s += t.arrow('M924,318 H800', 794, 318, 'l', O(6, 0), '#5F7FB8') + part(t.hl(600, 290, 180, 56) + t.box(600, 290, 180, 56, 'blue', 28) + text(690, 326, 'for whom?', SM(25, 'blue')), KP(t.now0(O(6, '@whom', 0, ['6@whom']))));
    return t.end(s, 6, [M.go]);
  };

  // the houses of the listeners: one house is 100 listeners
  var H = [[132, 196], [268, 176], [128, 308], [258, 300], [180, 412], [1148, 196], [1012, 176], [1152, 308], [1022, 300], [1100, 412]], TX = 648, TY = 322;
  var way = function (h, i) { var a = h[0] < 640 ? 34 : -34; return 'M' + (h[0] + a) + ',' + (h[1] - 20) + ' Q' + (h[0] + (TX - h[0]) * .5) + ',' + (h[1] * .5 + TY * .5 - 50) + ' ' + (TX + (h[0] < 640 ? -44 : 44)) + ',' + (TY + (i % 5 - 2) * 7); };
  S[3] = function () {
    var s = '', F = t.flights('s3'), M = t.movers('s3m'), i, chip = function (h, a, kind, o, w) { w = w || 66; return part('<g transform="translate(' + h[0] + ' ' + (h[1] + 38) + ')">' + t.chipG(a, w, kind) + '</g>', KP(t.now0(o))); };
    var wave = function (b, w, d, kind) { H.forEach(function (h, i) { F.add(b, L(b, w, d + (i * 37) % 90), t.qd(kind || 'blue'), way(h, i), 700); }); };
    // the station: a floor, the desk of the radio, the one telephone, the prize
    s += part(k.halo(640, 300, 190, 92) + '<g class="obj">' + PRO.shadow(640, 292, -128, 128, -86, 86) + PRO.box(640, 292, -128, 128, -86, 86, 0, 8, { t: '#F1ECE2', l: '#DCD5C6', r: '#CBC2B0' }) + '</g>', KP(O(0, 0, 0, ['1@radio'])));
    H.forEach(function (h, i) { s += p('<path class="own" d="' + way(h, i) + '" fill="none" stroke="#C3D1E8" stroke-width="2.400" stroke-dasharray="2 8" stroke-linecap="round"/>', O(2, '@call')); });
    s += p('<path class="own" d="' + way(H[8], 8) + '" fill="none" stroke="#8A94A6" stroke-width="5" stroke-linecap="round"/>', O(5, '@all'));
    s += p('<path class="own" d="' + way(H[3], 3) + '" fill="none" stroke="#3F8F5F" stroke-width="5" stroke-linecap="round"/>', O(2, '@one', '5@goes'));
    s += part(k.draw('RadioDesk', 560, 244, 1.25), KP(O(0, 0)));
    s += part(k.halo(640, 330, 60, 30) + k.draw('RadioPhone', 648, 348, 1.15), KP(O(1, '@phone', 0, ['1@phone', '6@line']))) + part(k.halo(704, 232, 56, 30) + k.draw('PrizeBike', 712, 244, 1.1), KP(O(1, '@bicycle', '5@goes', ['1@bicycle']))) + p('<path class="own" d="M662,234 l44,-22 l52,26 l-44,22 Z" fill="#F6F8FC" stroke="#8A94A6" stroke-width="2" stroke-dasharray="7 6" stroke-linejoin="round"/>', O(5, '@goes'));
    s += part(k.label(560, 122, 'Radio station'), { on: 0, cls: 'keep' }) + part(k.label(640, 428, 'One phone line'), { on: 1, cls: 'keep', wait: '@one' }) + part(k.label(800, 150, 'The prize', [738, 188]), { on: 1, off: '5@goes', cls: 'keep', wait: '@bicycle' }) + part(k.label(820, 150, 'The prize is gone'), { on: 5, cls: 'keep', wait: '@goes' });
    H.forEach(function (h, i) { s += part(k.halo(h[0], h[1], 50, 26) + k.draw('HomeHouse', h[0], h[1], .78, {}) , KP(O(2, L(2, '@thousand', i * 50)))) + p(t.mph(h[0] + (h[0] < 640 ? 46 : -46), h[1] - 2, .9, 'wait'), O(2, '@call')); });
    wave(2, '@same', 0); wave(4, '@same', 0); wave(4, '@again', 0); wave(4, '@again#2', 250); wave(5, '@all', 0); wave(5, '@press', 0);
    s += chip(H[3], 'through', 'ok', O(2, '@one', '5@goes'), 88); H.forEach(function (h, i) { if (i !== 3) s += chip(h, 'busy', 'q', O(2, '@busy', '4@same')); else s += chip(h, 'busy', 'q', O(5, '@all')); if (i !== 3) s += chip(h, 'redial', 'blue', O(4, '@same', '5@all'), 74) + (i === 8 ? chip(h, 'through', 'q', O(5, '@all'), 88) : chip(h, 'busy', 'q', O(5, '@all'))); });
    s += t.tx(80, 490, 'one house: 100 listeners', O(2, '@thousand'), GR);
    // one listener from near: the key "redial"
    s += part(t.hl(80, 510, 420, 130) + '<rect class="sheet" x="80" y="510" width="420" height="130" rx="16"/>', KP(t.now0(O(2, '@all', 0, ['2@busy'])))) + p(t.mph(128, 575, 2.9, 'idle') + text(174, 566, 'You hear: busy', SZ(23)), O(2, '@all')) + part('<rect class="hl" x="346" y="538" width="138" height="74" rx="20"/><rect class="own" x="352" y="544" width="126" height="62" rx="14" fill="#2F62C4"/><text class="own" x="415" y="583" text-anchor="middle" style="font-size:25px;font-weight:650;fill:#fff">redial</text>', KP(t.now0(O(3, '@redial', 0, ['3@redial', '5@redial'])))) + t.tx(174, 598, 'what now?', O(3, '@what', '3@alone'), SZ(22)) + t.tx(174, 598, 'right for you', O(3, '@alone', 4), SZ(22, 'ok')) + t.tx(174, 598, 'all press it', O(4, '@same'), SZ(22));
    s += M.add(t.fingerG(0, 0, 1.3), [[3, '@press', 440, 632, 10], [3, '@redial', 440, 598, 260], [3, '@once', 440, 620, 260], [4, 0, 440, 620, 10, 0]]);
    s += t.two(524, 510, 250, 130, 'the first caller', 'wins the bicycle', O(1, '@first', '4@thousand'), 'blue', [25, 22]) + t.two(524, 510, 250, 130, '1,000 x redial', 'again and again', O(4, '@thousand', '5@minute'), 'bad', [26, 22]) + t.two(524, 510, 250, 130, 'after one minute', 'the radio says nothing', O(5, '@minute', 6), 'bad', [25, 22]);
    // the road with the accident, and the woman who calls
    var x = 860, y = 566; s += part('<g class="obj">' + PRO.box(980, 560, -150, 150, -34, 34, 0, 5, { t: '#D3D8E1', l: '#B9C0CC', r: '#A9B1BE' }) + '</g>', KP(O(6, '@accident'))) + part(k.halo(975, 560, 90, 44) + k.draw('CrashCarA', 940, 556, .95) + k.draw('CrashCarB', 996, 585, .95), KP(O(6, '@accident', 0, ['6@accident']))) + p('<path class="own" transform="translate(974 564) scale(.66) translate(-972 -563)" d="M972,536 l5,12 12,-5 -5,12 12,5 -12,5 5,12 -12,-5 -5,12 -5,-12 -12,5 5,-12 -12,-5 12,-5 -5,-12 12,5 Z" fill="#B24A31" stroke="#fff" stroke-width="2" stroke-linejoin="round"/>', O(6, '@accident'));
    s += part(k.halo(820, 600, 30, 15) + k.draw('Figure', 820, 600, 1.15, { who: 'cu1', nr: 2 }), KP(O(6, '@woman', 0, ['6@woman']))) + t.tx(820, 634, 'a woman', O(6, '@woman'), SM(21));
    s += p('<path class="own" d="M836,514 C826,450 770,400 704,352" fill="none" stroke="#C4674F" stroke-width="4" stroke-dasharray="9 8" stroke-linecap="round"/>', O(6, '@busy')) + part('<g transform="translate(850 462)">' + t.chipG('busy', 78, 'bad') + '</g>' + t.BAD(892, 450, 14), KP(t.now0(O(6, '@busy', 0, ['6@busy']))));
    return F.out(t.end(s, 6, [M.go]), 6);
  };

  S[4] = function () {
    var s = '', E = '5@build', F = t.flights('s4'), M = t.movers('s4m'), X2 = 660, W2 = 540, y = function (i) { return 154 + i * 90; }, i;
    var half = function (x, name, o) { return part(t.hl(x, 104, W2, 328) + '<rect class="sheet" x="' + x + '" y="104" width="' + W2 + '" height="328" rx="18"/>' + text(x + 24, 140, name, SZ(25)), KP(t.now0(o))); };
    s += half(80, 'Radio station', O(0, 0, E)) + half(X2, 'Fernpay', O(1, '@fernpay', E, ['1@fernpay']));
    var low = function (x, w, o) { return part(t.hl(x, 448, w, 192) + '<rect class="sheet" x="' + x + '" y="448" width="' + w + '" height="192" rx="18"/>', KP(t.now0(o))); };
    s += low(80, 1120, O(1, 0, 3)) + p(k.draw('PrizeBike', 190, 590, 1.35), O(1, '@bicycle', 3)) + t.tx(300, 530, 'The bicycle only started it', O(1, '@bicycle', 3), SZ(27)) + t.tx(300, 582, 'Redial keeps the line busy', O(1, '@keeps', 3), SZ(27, 'blue')) + low(80, W2, O(3, 0, E)) + low(X2, W2, O(4, 0, E));
    var row = function (x, i, a, o, g) { return part(t.hl(x + 20, y(i), W2 - 40, 80) + t.box(x + 20, y(i), W2 - 40, 80, 'off', 12).replace('stroke-dasharray="7 6"', '') + g + text(x + 190, y(i) + 48, a, SZ(24)), KP(t.now0(o))); };
    s += row(80, 0, 'one phone line', O(0, 0, E, ['1@line', '2@line']), k.draw('RadioPhone', 176, y(0) + 64, .82)) + row(80, 1, 'the listeners', O(1, 0, E, ['2@listeners']), k.draw('Figure', 150, y(1) + 70, .64, { who: 'Jack', nr: 2 }) + k.draw('Figure', 196, y(1) + 70, .64, { who: 'Helen', nr: 2 })) + row(80, 2, 'redial', O(1, '@redial', E, ['1@redial', '2@redial']), '<rect class="own" x="126" y="' + (y(2) + 20) + '" width="96" height="42" rx="11" fill="#2F62C4"/><text class="own" x="174" y="' + (y(2) + 48) + '" text-anchor="middle" style="font-size:21px;font-weight:650;fill:#fff">redial</text>');
    s += row(X2, 0, 'the two servers', O(2, '@servers', E, ['2@servers']), k.known('rack', X2 + 76, y(0) + 40, 54) + k.known('rack', X2 + 140, y(0) + 40, 54)) + row(X2, 1, 'the phones of the guests', O(2, '@guests', E, ['2@guests']), [0, 1, 2].map(function (i) { return t.mph(X2 + 66 + i * 40, y(1) + 40, 1.6, 'wait'); }).join('')) + row(X2, 2, 'asking again', O(2, '@press', E, ['2@press']), '<path class="own" d="M' + (X2 + 84) + ',' + (y(2) + 40) + ' a24,24 0 1 0 8,-18 m0,-14 v15 h15" fill="none" stroke="#2F62C4" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>');
    ['@servers', '@guests', '@press'].forEach(function (w, i) { s += p('<path class="own" d="M606,' + (y(i) + 40) + ' H674" stroke="#4F7FCB" stroke-width="4" stroke-linecap="round"/><circle class="own" cx="606" cy="' + (y(i) + 40) + '" r="6" fill="#4F7FCB"/><circle class="own" cx="674" cy="' + (y(i) + 40) + '" r="6" fill="#4F7FCB"/>', O(2, w, E)); });
    // what happens with one caller, and with one request
    s += t.tx(104, 486, 'a call', O(3, 0, E), SZ(22)) + part('<g transform="translate(470 536)">' + k.draw('RadioPhone', 0, 44, .95) + '</g>', KP(O(3, 0, E))) + t.arrow('M176,546 H398', 404, 546, 'r', O(3, '@busy', '3@more'), '#8FA3C4');
    s += M.add(t.mph(0, 0, 1.7, 'wait'), [[3, '@one', 140, 546, 10], [3, '@more', 140, 546, 200, 0]]) + t.cell(226, 496, 130, 40, 'busy: no', O(3, '@no', '3@more'), 'q', SZ(22, 'q')) + t.tx(104, 612, 'nothing waits here', O(3, '@more', E), SZ(23, 'ok'));
    F.add(3, L(3, '@busy'), t.qd('blue'), 'M166,546 H400', 500); F.add(3, L(3, '@no'), t.qd('q'), 'M400,546 H166', 450);
    s += t.tx(X2 + 24, 486, 'a request', O(4, 0, E), SZ(22)) + part(k.known('rack', X2 + 480, 532, 64), KP(O(4, 0, E))) + part('<rect class="own" x="' + (X2 + 100) + '" y="505" width="330" height="54" rx="12" fill="#FBFCFE" stroke="#8FA3C4" stroke-width="2.200"/>', KP(O(4, 0, E)));
    for (i = 0; i < 6; i++) (function (i) { s += p('<rect class="own" x="' + (X2 + 380 - i * 53) + '" y="513" width="42" height="38" rx="7" fill="' + (i === 5 ? '#DCE7FA' : '#E6EAF1') + '" stroke="' + (i === 5 ? '#2F62C4' : '#8A94A6') + '" stroke-width="2.200"/>', O(4, L(4, '@takes', i * 190), E)); })(i);
    s += M.add(t.mph(0, 0, 1.7, 'wait'), [[4, 0, X2 + 54, 532, 10], [5, '@even', X2 + 54, 532, 10, 0]]) + M.add(t.mph(0, 0, 1.7, 'gone'), [[5, '@even', X2 + 54, 532, 10], [5, '@went', X2 + 54, 606, 600], [5, '@home', X2 + 54, 606, 300, 0]]) + t.tx(X2 + 100, 590, 'each request waits in the row', O(4, '@wait', '5@even'), SZ(23)) + t.tx(X2 + 100, 590, 'the guest went home', O(5, '@guest', E), SZ(23)) + t.tx(X2 + 100, 622, 'the request still waits', O(5, '@home', E), SZ(23, 'bad'));
    // the empty stage
    [[t.PH, 'phones'], [t.GT, ''], [t.QU, ''], [t.SV, 'servers'], [{ x: 80, y: 364, w: 500, h: 276 }, '']].forEach(function (q, i) { var b = q[0]; s += p('<rect class="own" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="14" fill="#F9FBFD" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>', O(5, '@build+300')); });
    return F.out(t.end(s, 5, [M.go]), 5);
  };
})();
