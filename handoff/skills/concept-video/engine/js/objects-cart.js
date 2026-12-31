/* iso-objects 8f01b63f63aa: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Things of a supermarket, and a cot for a baby, in the style of pro.js. PRO.K:
   ShopGood {g}          one pack from the shelves of a supermarket; g: its name in PRO.GOODS (flour, sugar, salt, soap ...)
   ShopCart {goods, p}   a shopping cart, open at the top; goods: up to six names of PRO.GOODS that lie in it; p: 'back' or 'front' draws only one half, so that a thing can go between
   BabyCot {}            a cot for a baby, with bars on each side and a blanket
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var STEEL = { t: '#E6EAF1', l: '#C9D1DF', r: '#A9B2C4' }, sh = function (c, f) { return '#' + [1, 3, 5].map(function (i) { return ('0' + Math.round(parseInt(c.slice(i, i + 2), 16) * f).toString(16)).slice(-2); }).join(''); };
  var ln = function (x, y, a, b, c, w) { var p = Q(x, y, a[0], a[1], a[2]), q = Q(x, y, b[0], b[1], b[2]); return '<path d="M' + n(p[0]) + ',' + n(p[1]) + ' L' + n(q[0]) + ',' + n(q[1]) + '" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" fill="none"/>'; };
  // one pack from the shelves of a supermarket; g: its name in PRO.GOODS (flour, sugar, salt, soap ...)
  K.ShopGood = function (x, y, o) { var g = P.GOODS[(o && o.g) || 'flour'], w = g[0], d = g[1], h = g[2]; return (o && o.bare ? '' : P.shade(x, y, -w / 2, w / 2, -d / 2, d / 2, 0, .22)) + box(x, y, -w / 2, w / 2, -d / 2, d / 2, 0, h, { t: g[3], l: sh(g[3], .95), r: sh(g[3], .84) }) + '<g transform="' + P.onU(x, y, -d / 2, h) + '">' + P.r(-w / 2, h * .34, w, h * .3, g[4], {}) + '</g>'; };
  // the places of six packs in the cart, from the back to the front
  var SPOT = [[-12, 5], [1, 5], [13, 5], [-7, -5], [6, -5], [15, -5]];
  // a shopping cart, open at the top; goods: up to six names of PRO.GOODS that lie in it; p: 'back' or 'front' draws only one half, so that a thing can go between
  K.ShopCart = function (x, y, o) {
    var p = o && o.p, goods = p ? [] : (o && o.goods) || [], s = '', u0 = -21, u1 = 21, v = 13, a = 19, b = 35, i;
    if (p !== 'front') {
      s = P.shadow(x, y, u0, u1, -v, v) + [[-16, 10], [16, 10], [-16, -10], [16, -10]].map(function (q) { var c = Q(x, y, q[0], q[1], 3); return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="3.4" fill="#3A4866" stroke="#232D42" stroke-width=".8"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="1.2" fill="#C9D1DF"/>'; }).join('');
      s += box(x, y, u0 + 3, u1 - 3, -v + 2, v - 2, 6, 8.4, STEEL) + [[-15, 8], [15, 8], [-15, -8], [15, -8]].map(function (q) { return ln(x, y, [q[0], q[1], 8], [q[0], q[1], a], '#8792A8', 2); }).join('');
      s += box(x, y, u0, u1, -v, v, a, a + 2, STEEL) + box(x, y, u0, u1, v - 1.6, v, a + 2, b, STEEL) + box(x, y, u0, u0 + 1.6, -v, v, a + 2, b, STEEL);
      s += ln(x, y, [u0, v - 2, b], [u0 - 7, v - 2, b + 8], '#8792A8', 2.2) + ln(x, y, [u0, -v + 2, b], [u0 - 7, -v + 2, b + 8], '#8792A8', 2.2) + ln(x, y, [u0 - 7, v, b + 8], [u0 - 7, -v, b + 8], '#5E7EA8', 3.6);
    }
    goods.slice(0, 6).forEach(function (g, i) { var q = Q(x, y, SPOT[i][0], SPOT[i][1], 21); s += K.ShopGood(q[0], q[1], { g: g, bare: 1 }); });
    if (p !== 'back') {
      s += box(x, y, u0, u1, -v, -v + 1.6, a + 2, b, STEEL) + box(x, y, u1 - 1.6, u1, -v, v, a + 2, b, STEEL);
      for (i = -15; i <= 15; i += 6) s += ln(x, y, [i, -v, a + 4], [i, -v, b - 3], '#8792A8', .9);
      for (i = -8; i <= 8; i += 5.3) s += ln(x, y, [u1, i, a + 4], [u1, i, b - 3], '#7C88A0', .9);
      s += ln(x, y, [u0 + 3, -v, 27], [u1 - 3, -v, 27], '#8792A8', .9) + ln(x, y, [u1, -v + 3, 27], [u1, v - 3, 27], '#7C88A0', .9);
    }
    return s;
  };
  // a cot for a baby, with bars on each side and a blanket
  K.BabyCot = function (x, y) {
    var O = P.OAK, s = P.shadow(x, y, -23, 23, -13, 13), i, bar = function (u, v) { return box(x, y, u - .8, u + .8, v - .8, v + .8, 12, 32, O, { f: 0 }); }, post = function (u, v) { return box(x, y, u - 1.6, u + 1.6, v - 1.6, v + 1.6, 0, 36, O); };
    s += post(-21, 11) + box(x, y, -21, 21, 10, 12, 32, 34.4, O); for (i = -16; i <= 16; i += 5.4) s += bar(i, 11);
    s += post(21, 11); for (i = 6; i >= -6; i -= 4) s += bar(-21, i); s += box(x, y, -22, -20, -11, 11, 32, 34.4, O);
    s += box(x, y, -20, 20, -10, 10, 9, 13, O) + box(x, y, -19, 19, -9, 9, 13, 17, P.W) + box(x, y, -4, 19, -9.4, 9.4, 15, 19, { t: '#CCE0E0', l: '#A9CBC9', r: '#8DB4B4' });
    s += post(-21, -11); for (i = 6; i >= -6; i -= 4) s += bar(21, i); s += box(x, y, 20, 22, -11, 11, 32, 34.4, O); for (i = -16; i <= 16; i += 5.4) s += bar(i, -11);
    return s + box(x, y, -21, 21, -12, -10, 32, 34.4, O) + post(21, -11);
  };
})();
