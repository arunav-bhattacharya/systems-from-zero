/* iso-objects 6d17ea2df09c: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Bottles of juice, their boxes and a village shop, in the style of pro.js. PRO.K:
   JuiceBottle {cap, no, bad, empty, s, far}   a bottle of apple juice from the front, 56 wide and 176 high, (x, y) is its foot; cap: old (green), new (plum), best (blue) or a hex value, nothing = open; no: a number on the label in place of the apple; bad: 1 = cloudy juice with bubbles; empty: 1; s: its size; far: 1 = without the fine lines
   BottleCrate {n, cap, no, bad}               a wooden crate with bottles of juice; n: 0 to 6; cap, bad: as in JuiceBottle; no: a number on its front, three signs
   VillageShop {c}                             a small shop as a house, with a striped awning, a window and a door; c: a tone: blue, sage, brick, teal, plum, olive
   CapBox {cap, shut, s}                       a cardboard box with bottle caps, from near; cap: their colour; shut: 1 = closed with tape; s: its size
   BottleTable {n, cap, no, bad}               a work table with bottles in a row; n: 0 to 6; cap, no, bad: as in JuiceBottle
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var CAP = { old: '#748D72', new: '#84749B', best: '#5B7195' }, WOOD = { t: '#DDC3A0', l: '#C7A67F', r: '#A98862' }, PAPER = { t: '#E6D3B6', l: '#CDB38E', r: '#B09470' };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  // a bottle of apple juice from the front, 56 wide and 176 high, (x, y) is its foot; cap: old (green), new (plum), best (blue) or a hex value, nothing = open; no: a number on the label in place of the apple; bad: 1 = cloudy juice with bubbles; empty: 1; s: its size; far: 1 = without the fine lines
  K.JuiceBottle = function (x, y, o) {
    o = o || {}; var bad = o.bad, J = bad ? ['#B9A987', '#A08F6B', '#85754F'] : ['#E2B384', '#CB9460', '#AC7646'], w = o.far ? 2.4 : 1.3, L = '#7B5B3C', s = '', c = CAP[o.cap] || o.cap, i;
    var body = 'M-10,-150 H10 V-134 C10,-120 28,-116 28,-98 V-8 Q28,0 20,0 H-20 Q-28,0 -28,-8 V-98 C-28,-116 -10,-120 -10,-134 Z', j = 'M-9,-131 H9 C10,-119 26,-114 26,-98 V-9 Q26,-2 19,-2 H-19 Q-26,-2 -26,-9 V-98 C-26,-114 -10,-119 -9,-131 Z';
    var gj = P.lin(-26, 26, [[0, J[2]], [.35, J[0]], [.7, J[1]], [1, J[2]]]);
    if (!o.flat) s += '<ellipse cx="3" cy="0" rx="31" ry="6" fill="#1B2B4D" fill-opacity=".2"' + (o.far ? '' : ' filter="url(#soft2)"') + '/>';
    s += '<defs>' + gj.d + '</defs><path d="' + body + '" fill="#EEF3F6" stroke="' + (o.empty ? '#8793AC' : L) + '" stroke-width="' + w + '" stroke-linejoin="round"/>';
    if (!o.empty) s += '<path d="' + j + '" fill="url(#' + gj.id + ')"/>';
    if (!o.far) s += '<path d="M-19,-96 V-14" stroke="#fff" stroke-opacity=".5" stroke-width="4" stroke-linecap="round"/>';
    if (bad) for (i = 0; i < 9; i++) s += '<circle cx="' + [-14, -4, 9, 17, 2, -9, 12, -2, 5][i] + '" cy="' + [-92, -99, -95, -88, -108, -104, -106, -119, -126][i] + '" r="' + (o.far ? 3 : [2.4, 3, 2.6, 2, 2.4, 1.8, 2, 2.2, 1.8][i]) + '" fill="#F6F2E6" stroke="#85754F" stroke-width=".8"/>';
    s += '<rect x="-27" y="-74" width="54" height="48" fill="#FFFDF8" stroke="#B9A98C" stroke-width="' + w * .8 + '"/>';
    s += o.no ? '<text x="0" y="-40" text-anchor="middle" style="font:700 30px Nunito,sans-serif;fill:#2C4273">' + String(o.no).slice(0, 3) + '</text>' : P.apple(0, -48, 13, 'red');
    if (c) s += '<rect x="-13" y="-166" width="26" height="19" rx="4" fill="' + c + '" stroke="' + mix(c, '#2B3A5C', .45) + '" stroke-width="' + w + '"/>' + (o.far ? '' : ln('M-7,-162 V-151 M-2.4,-162 V-151 M2.4,-162 V-151 M7,-162 V-151', mix(c, '#2B3A5C', .35), 1.2) + ln('M-9,-164 H9', '#fff', 1.4, .45));
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '</g>';
  };
  // a wooden crate with bottles of juice; n: 0 to 6; cap, bad: as in JuiceBottle; no: a number on its front, three signs
  K.BottleCrate = function (x, y, o) {
    o = o || {}; var U = 25, V = 15, H = 20, k0 = o.n === undefined ? 6 : o.n, i, q, s = P.shadow(x, y, -U, U, -V, V) + box(x, y, -U, U, -V, V, 0, H, WOOD, { R: 2.6, f: 1 }) + P.well(x, y, -U + 2.6, U - 2.6, -V + 2.6, V - 2.6, H, 10, 1.6, '#97795A', '#7F6247'), id = P.newId();
    // the bottles stand in the crate: the part below its front edge is cut off
    var a = Q(x, y, -U + 2, -V + 2, H - 1), b = Q(x, y, U - 2, -V + 2, H - 1), c = Q(x, y, U - 2, V - 2, H - 1);
    s += '<clipPath id="' + id + '"><path d="M' + n(a[0] - 3) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' L' + n(c[0] + 3) + ',' + n(c[1]) + ' V' + n(y - 120) + ' H' + n(a[0] - 3) + ' Z"/></clipPath><g clip-path="url(#' + id + ')">';
    for (i = 0; i < k0; i++) { q = Q(x, y, -15 + (i % 3) * 15, i < 3 ? 6.4 : -6, 4); s += K.JuiceBottle(q[0], q[1], { s: .235, cap: o.cap || 'old', bad: o.bad, far: 1, flat: 1 }); }
    return s + '</g>' + g(onU(x, y, -V, H), o.no ? r(-17, 1.4, 34, 18, '#fff', { s: 1, w: .7, rx: 2 }) + '<text x="0" y="17" text-anchor="middle" style="font:700 18.4px Nunito,sans-serif;fill:#2C4273">' + String(o.no).slice(0, 3) + '</text>' : ln('M' + (-U + 2) + ',7 H' + (U - 2) + ' M' + (-U + 2) + ',13.4 H' + (U - 2), WOOD.r, 1.2)) + g(onV(x, y, U, H), ln('M' + (-V + 2) + ',7 H' + (V - 2) + ' M' + (-V + 2) + ',13.4 H' + (V - 2), '#8F7150', 1.1));
  };
  // a small shop as a house, with a striped awning, a window and a door; c: a tone: blue, sage, brick, teal, plum, olive
  K.VillageShop = function (x, y, o) {
    var c = T[(o && o.c) || 'blue'], U = 42, V = 28, H = 50, s = P.shadow(x, y, -U - 3, U + 3, -V - 3, V + 3), a, b, i, w = '';
    s += box(x, y, -U - 4, U + 4, -V - 5, V + 4, 0, 2.6, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -U, U, -V, V, 2.6, H, { t: '#F6F1E8', l: '#F1E9DC', r: '#D6CAB8' });
    for (i = 0; i < 4; i++) w += '<circle cx="' + (-U + 13 + i * 9.6) + '" cy="35.6" r="2.5" fill="' + ['#C2655A', '#9DB06A', '#CB9460', '#C2655A'][i] + '"/>';
    a = P.glass(-U + 6, 18, 44, 22, c.g) + w + r(-U + 7.5, 38, 41, 1.6, '#C7A67F') + P.door(U - 24, 16, 17, H - 2.6, c.d, { k: 1.6 }) + P.glass(U - 21.4, 19, 11.8, 13, c.g);
    b = P.glass(-14, 17, 28, 18, c.g);
    s += g(onU(x, y, -V, H), a) + g(onV(x, y, U, H), b);
    s += P.hip(x, y, U + 4, V + 4, H, 31, { t: c.t, m: c.m, d: c.d }, 17);
    return s + P.awning(x, y, -U - 1, U + 1, -V - 13, -V, 38, 47, [c.m, '#FBFAF7'], 9);
  };
  // a cardboard box with bottle caps, from near; cap: their colour; shut: 1 = closed with tape; s: its size
  K.CapBox = function (X, Y, o) {
    o = o || {}; var x = 0, y = 0, U = 46, V = 32, H = 40, c = CAP[o.cap] || o.cap || CAP.old, s = P.shadow(x, y, -U, U, -V, V), i, q, cs = [];
    s += box(x, y, -U, U, -V, V, 0, H, PAPER, { R: 3, f: 1.4 });
    if (o.shut) s += P.plate(x, y, -U + 1, U - 1, -4, 4, H + .3, '#D9C29D', { R: 1 }) + ln('M' + Q(x, y, -U + 2, 0, H + .4).map(n).join(',') + ' L' + Q(x, y, U - 2, 0, H + .4).map(n).join(','), '#9C8159', 1);
    else {
      s += P.well(x, y, -U + 4, U - 4, -V + 4, V - 4, H, 12, 2, '#A98862', '#8D7253');
      for (i = 0; i < 20; i++) { q = Q(x, y, -33 + (i % 5) * 15 + (Math.floor(i / 5) % 2 ? 4 : 0), 20 - Math.floor(i / 5) * 11.4, H - 6 + (i * 7 % 3)); cs.push(q); }
      cs.sort(function (a, b) { return a[1] - b[1]; }).forEach(function (a) { var d = mix(c, '#2B3A5C', .42); s += '<path d="M' + n(a[0] - 9) + ',' + n(a[1] - 4) + ' v5.6 a9,4.6 0 0 0 18,0 v-5.6 Z" fill="' + mix(c, '#2B3A5C', .16) + '" stroke="' + d + '" stroke-width=".9"/><ellipse cx="' + n(a[0]) + '" cy="' + n(a[1] - 4) + '" rx="9" ry="4.6" fill="' + mix(c, '#fff', .28) + '" stroke="' + d + '" stroke-width=".9"/>'; });
    }
    s += g(onU(x, y, -V, H), r(-16, 11, 32, 18, '#FFFDF8', { s: 1, w: .8, rx: 2 }) + '<ellipse cx="0" cy="20" rx="8" ry="6" fill="' + c + '"/>');
    return '<g transform="translate(' + n(X) + ' ' + n(Y) + ') scale(' + (o.s || 1) + ')">' + s + '</g>';
  };
  // a work table with bottles in a row; n: 0 to 6; cap, no, bad: as in JuiceBottle
  K.BottleTable = function (x, y, o) {
    o = o || {}; var U = 52, V = 16, H = 27, s = P.shadow(x, y, -U, U, -V, V), i, q, k0 = o.n === undefined ? 5 : o.n;
    [[-U + 3, V - 8], [U - 8, V - 8], [-U + 3, -V + 3], [U - 8, -V + 3]].forEach(function (p) { s += box(x, y, p[0], p[0] + 5, p[1], p[1] + 5, 0, H - 3, WOOD, { R: 1.4, f: .6 }); });
    s += box(x, y, -U, U, -V, V, H - 5, H, WOOD, { R: 3, f: 1 });
    for (i = 0; i < k0; i++) { q = Q(x, y, -40 + i * 15, 1, H); s += K.JuiceBottle(q[0], q[1], { s: .235, cap: o.cap, no: o.no, bad: o.bad, far: 1 }); }
    return s;
  };
})();
