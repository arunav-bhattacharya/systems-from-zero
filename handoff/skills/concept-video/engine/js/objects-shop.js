/* iso-objects 158d128c1b64: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A party shop and its warehouse, in the style of pro.js: a shop with bunting, a warehouse with a rack of closed bags, a packing table, a parcel, a bag, a small study.
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var PAPER = { t: '#F6F1EA', l: '#E8DFD3', r: '#D2C6B6' }, STEEL = { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' }, CARD = { t: '#E3D3C0', l: '#D3BFA6', r: '#BCA688' }, TABLE = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  // small flags on a string, from x0 to x1 in the plane of a wall
  function bunting(x0, x1, y, sag) {
    var N = Math.round((x1 - x0) / 15), C = ['#C9D3E6', '#D9CDE4', '#E3C6BD', '#C6DAD8'], s = '', i, t, X, Y, f = function (t) { return y + sag * 4 * t * (1 - t); };
    for (i = 0; i < N; i++) { t = (i + .5) / N; X = x0 + (x1 - x0) * t; Y = f(t); s += '<path d="M' + n(X - 5) + ',' + n(Y) + ' h10 l-5,11 Z" fill="' + C[i % 4] + '" stroke="' + HL + '" stroke-opacity=".45" stroke-width="' + P.lw(.7) + '" stroke-linejoin="round"/>'; }
    return line('M' + n(x0) + ',' + n(y) + ' Q' + n((x0 + x1) / 2) + ',' + n(y + 2 * sag) + ' ' + n(x1) + ',' + n(y), '#8792A8', P.lw(1)) + s;
  }
  // a closed paper bag; its white tag is where the item number is
  K.Bag = function (x, y, o) { o = o || {}; var s = o.s || 1, c = PAPER; return box(x, y, -7 * s, 7 * s, -4 * s, 4 * s, 0, 15 * s, c) + '<g transform="' + onU(x, y, -4 * s, 15 * s) + '">' + r(-4.6 * s, 4.6 * s, 9.2 * s, 6 * s, '#fff', { s: 1, w: .7, rx: .8 }) + line('M' + n(-2.6 * s) + ',' + n(7.6 * s) + ' h' + n(5.2 * s), '#2C4273', P.lw(1.5) * s) + '</g>'; };
  // a rack with four boards, full of closed bags
  function rack(x, y, u0, u1, v0, v1, lv) {
    var s = '', i, u, q; [[u0, v1], [u1 - 2, v1]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2, p[1] - 2, p[1], 0, lv[lv.length - 1] + 6, STEEL); });
    lv.forEach(function (z, j) { s += box(x, y, u0, u1, v0, v1, z - 2, z, STEEL); if (j < lv.length - 1 || lv.top) for (i = 0, u = u0 + 9; u < u1 - 6; u += 15.6, i++) if ((i * 7 + j * 3) % 11 !== 5) { q = Q(x, y, u, (v0 + v1) / 2, z); s += K.Bag(q[0], q[1]); } });
    [[u0, v0], [u1 - 2, v0]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2, p[1], p[1] + 2, 0, lv[lv.length - 1] + 6, STEEL); });
    return s;
  }
  // the warehouse: a rack along the back wall, a door at the left, two closed parcels on the floor
  K.Warehouse = function (x, y) {
    var U = 112, V = 70, H = 96, w, s;
    w = r(-34, 26, 58, H - 26, '#D6DEEA', { s: 1 }) + [38, 50, 62, 74, 86].map(function (h) { return line('M-33,' + h + ' H23', '#B9C5DA', P.lw(1)); }).join('') + r(-12, 9, 14, 9, '#5C8A67', { s: 1, rx: 1 });
    s = P.room(x, y, U, V, H, T.navy, '', w, null) + rack(x, y, -98, 100, 48, 66, [10, 33, 56, 79]);
    return s + box(x, y, -98, -78, -54, -38, 0, 14, CARD) + box(x, y, -98, -78, -47, -44, 14, 14.4, { t: '#F1E8DC', l: '#F1E8DC', r: '#F1E8DC' }) + box(x, y, -74, -58, -58, -44, 0, 11, CARD);
  };
  K.PackTable = function (x, y) { var s = shadow(x, y, -34, 34, -17, 17), L = TABLE; [[-32, 13], [30, 13], [-32, -16], [30, -16]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2.6, p[1], p[1] + 2.6, 0, 25, L); }); return s + box(x, y, -35, 35, -18, 18, 25, 28, OAK); };
  // an open parcel. o.full: some bags look out of it
  K.Parcel = function (x, y, o) {
    o = o || {}; var a = 15, b = 11, h = 15, R = 3, q, i, s = '', IN = '#A98F6D', IND = '#8D7455';
    // a flap: a sheet with round corners and a line round it
    var flap = function (l, f) { return '<path d="' + P.poly(l.map(function (e) { return Q(x, y, e[0], e[1], e[2]); }), 3) + '" fill="' + f + '" stroke="#8F7857" stroke-opacity=".75" stroke-width="' + P.lw(1) + '" stroke-linejoin="round"/>'; };
    s += shadow(x, y, -a, a, -b, b) + flap([[-a + 1, b, h], [a - 1, b, h], [a - 2, b + 8, h + 6], [-a + 2, b + 8, h + 6]], '#E9DAC6') + flap([[-a, -b + 1, h], [-a, b - 1, h], [-a - 8, b - 2, h + 5], [-a - 8, -b + 2, h + 5]], '#DFCDB4');
    s += box(x, y, -a, a, -b, b, 0, h, CARD, { R: R, f: 0 }) + P.well(x, y, -a + .9, a - .9, -b + .9, b - .9, h, 11, R - .6, IND, IN);
    for (i = 0; i < (o.full || 0); i++) { q = Q(x, y, -8 + (i % 3) * 8, i < 3 ? 4 : -3, 5); s += K.Bag(q[0], q[1]); }
    if (o.full) s += P.side(x, y, P.arc(-a + R, -b + R, R, 225, 270).concat(P.arc(a - R, -b + R, R, 270, 360), P.arc(a - R, b - R, R, 0, 45)), 0, h, [[x - a - b, CARD.l], [x + a - b - 2, CARD.l], [x + a - b + 2, CARD.r], [x + a + b, CARD.r]]) + '/>';
    return s + flap([[a, -b + 1, h], [a, b - 1, h], [a + 8, b - 2, h - 2], [a + 8, -b + 2, h - 2]], '#D6C3A8') + flap([[-a + 1, -b, h], [a - 1, -b, h], [a - 2, -b - 8, h - 3], [-a + 2, -b - 8, h - 3]], '#EBDDCA');
  };
  // the shop: bunting on both walls and two boards with things for a party
  K.PartyShop = function (x, y) {
    var U = 104, V = 66, H = 92, g, w, p = Q(x, y, -88, 46), i;
    var hat = function (u, h, c) { return '<path d="M' + u + ',' + h + ' h12 l-6,-15 Z" fill="' + c + '" stroke="' + HL + '" stroke-opacity=".45" stroke-width="' + P.lw(.7) + '"/><circle cx="' + (u + 6) + '" cy="' + (h - 15.4) + '" r="1.9" fill="#fff" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + P.lw(.6) + '"/>'; }, gift = function (u, h, c, z) { return r(u, h - z, 14, z, c, { s: 1, w: .7 }) + line('M' + (u + 7) + ',' + (h - z) + ' v' + z, '#fff', 1.6); };
    g = bunting(-92, 92, 10, 5) + r(-46, 44, 104, 2.6, '#C0AD95', { s: 1 }) + r(-46, 66, 104, 2.6, '#C0AD95', { s: 1 }) + hat(-40, 44, '#C9D3E6') + hat(-24, 44, '#E3C6BD') + gift(-4, 44, '#D9CDE4', 13) + hat(16, 44, '#C6DAD8') + gift(34, 44, '#C9D3E6', 11);
    g += gift(-40, 66, '#C6DAD8', 12) + gift(-20, 66, '#E3C6BD', 9) + hat(2, 66, '#D9CDE4') + gift(20, 66, '#C9D3E6', 13) + hat(42, 66, '#E3C6BD');
    w = bunting(-58, 58, 10, 4) + r(-40, 26, 62, 36, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-9,26 V62" stroke="#F7F5F1" stroke-width="2"/>' + r(-42, 62, 66, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.plum, g, w, [-70, 40, -40, 22]) + P.plant(p[0], p[1]);
  };
  // a small study at home: a window, a picture, a board with books
  K.Study = function (x, y, o) {
    var U = 92, V = 60, H = 88, p = Q(x, y, -76, 44), g, w; o = o || {};
    g = r(-58, 16, 26, 22, '#fff', { s: 1 }) + '<path d="M-55,35 l7,-9 l5,5 l4,-4 l5,8 Z" fill="#93AB90"/>' + r(-10, 34, 74, 2.6, '#C0AD95', { s: 1 }) + [[-6, 14, '#8E78A8'], [0, 12, '#C9D3E6'], [6, 15, '#A9CAC6'], [30, 13, '#C48C7D'], [36, 15, '#C9D3E6'], [42, 11, '#8DA3C4']].map(function (b) { return r(b[0], 34 - b[1], 5, b[1], b[2], { s: 1, w: .6 }); }).join('');
    w = r(-34, 18, 58, 36, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-5,18 V54 M-34,36 H24" stroke="#F7F5F1" stroke-width="2"/>' + r(-36, 54, 62, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T[o.tone || 'plum'], g, w, [-50, 58, -38, 26]) + P.plant(p[0], p[1]);
  };
  P.bunting = bunting;
})();
