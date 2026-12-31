/* iso-objects 102a3b5b30e8: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A pizza shop, in the style of pro.js. PRO.K:
   PizzaPie {s}          a round pizza that lies flat; (x, y) is its middle; s: its size
   PizzaBox {s}          a flat pizza box, closed; s: its size
   StoneOven {}          a round stone oven with a fire, for the room below. The object of the store is PizzaOven
   PizzaShop {}          the room of a pizza shop: a stone oven, a shelf with boxes, a menu on the left wall
   PizzaCounter {pies}   the counter of the shop with a pad for the orders; pies: 0 to 2 pizzas on it. Draw the worker first, behind it
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke, RED = '#C07F6E';
  // a round pizza that lies flat; (x, y) is its middle; s: its size
  K.PizzaPie = function (x, y, o) {
    var z = (o && o.s) || 1, E = function (a, b, p, q, f, s) { return '<ellipse cx="' + n(x + a * z) + '" cy="' + n(y + b * z) + '" rx="' + n(p * z) + '" ry="' + n(q * z) + '" fill="' + f + '"' + (s ? ' stroke="' + s + '" stroke-width="' + n(.8 * z) + '"' : '') + '/>'; };
    return P.shade(x, y + 2 * z, -8 * z, 8 * z, -8 * z, 8 * z, 0, .2) + '<path d="M' + n(x - 12 * z) + ',' + n(y) + ' v' + n(2 * z) + ' a' + n(12 * z) + ',' + n(5.8 * z) + ' 0 0 0 ' + n(24 * z) + ',0 v' + n(-2 * z) + ' Z" fill="#C99A5E" stroke="#9A7342" stroke-width="' + n(.8 * z) + '"/>' + E(0, 0, 12, 5.8, '#E3B679', '#9A7342') + E(0, -.1, 9.6, 4.5, '#EFD9A4') + [[-4.4, -1.4], [2.6, -2.4], [5, .8], [-1.2, 2], [-6.4, 1]].map(function (q) { return E(q[0], q[1], 1.8, 1, RED); }).join('') + [[-.8, -.6], [2, .8], [-3.6, .8]].map(function (q) { return E(q[0], q[1], 1, .55, '#748D72'); }).join('');
  };
  // a flat pizza box, closed; s: its size
  K.PizzaBox = function (x, y, o) { var s = (o && o.s) || 1, a = 13 * s, q = Q(x, y, 0, 0, 5 * s); return P.shadow(x, y, -a, a, -a, a) + box(x, y, -a, a, -a, a, 0, 5 * s, { t: '#FFFFFF', l: '#EEF1F5', r: '#C7D0DE' }) + '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" rx="' + n(9 * s) + '" ry="' + n(4.4 * s) + '" fill="none" stroke="' + RED + '" stroke-width="' + n(1.5 * s) + '"/>'; };
  // a round stone oven with a fire, for the room below. The object of the store is PizzaOven
  K.StoneOven = function (x, y) {
    var g = P.rg(x - 9, y - 42, 48, [[0, '#EBC9B2'], [.5, '#D3A289'], [1, '#B07A62']]), L = '#8A6250', s = box(x, y, -26, 26, -21, 21, 0, 26, { t: '#EFE4D3', l: '#E2D3BE', r: '#BFA98D' }) + box(x, y, -28, 28, -23, 23, 26, 29, { t: '#EDF0F5', l: '#D2D9E4', r: '#A9B4C8' }), b = y - 29, m;
    s += box(x, b, 6, 12, 6, 12, 34, 62, { t: '#8A725A', l: '#D9B49E', r: '#A97C66' });
    s += '<defs>' + g.d + '</defs><path d="M' + n(x - 28) + ',' + n(b) + ' C' + n(x - 29) + ',' + n(b - 42) + ' ' + n(x + 29) + ',' + n(b - 42) + ' ' + n(x + 28) + ',' + n(b) + ' A28,13 0 0 1 ' + n(x - 28) + ',' + n(b) + ' Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width="1"/>' + ln('M' + n(x + 3) + ',' + n(b - 22) + ' q13,.6 21,5 M' + n(x + 8) + ',' + n(b - 10) + ' q12,.6 19,2 M' + n(x + 12) + ',' + n(b - 21) + ' v10 M' + n(x + 18) + ',' + n(b - 9) + ' v14', L, .8, .5);
    m = '<path d="M-14,24.6 V13 Q-13.4,.6 0,.6 Q13.4,.6 14,13 V24.6 Z" fill="#EFE4D3" stroke="#A58F72" stroke-width=".9" stroke-linejoin="round"/>' + ln('M-13.6,12 l3.8,.8 M-9.4,4.6 l2.8,3 M0,.8 V4.6 M9.4,4.6 l-2.8,3 M13.6,12 l-3.8,.8', '#A58F72', .8) + '<path d="M-9.8,24.6 V14 Q-9.4,4.8 0,4.8 Q9.4,4.8 9.8,14 V24.6 Z" fill="#7C5442"/>';
    m += '<path d="M-5.6,23.6 Q-8,17 -3,12.6 Q-2.6,15.4 -.8,16 Q-1.4,11 2.6,8.6 Q2.4,12.6 5,15.4 Q7.6,19.4 5.4,23.6 Z" fill="#D9905F"/><path d="M-2.6,23.6 Q-3.4,19.6 .2,17 Q3.6,20 2.8,23.6 Z" fill="#F1D6A6"/>';
    return s + '<g transform="' + onU(x, b, -18, 24.6) + '">' + m + '</g>';
  };
  // the room of a pizza shop: a stone oven, a shelf with boxes, a menu on the left wall
  K.PizzaShop = function (x, y, o) {
    o = o || {}; var U = 118, V = 76, H = 100, g, w, i, s, p = Q(x, y, -104, -60);
    g = r(-4, 40, 104, 3, '#C0AD95', { s: 1 }) + [[2, 4], [34, 3], [66, 4]].map(function (a) { var t = '', j; for (j = 0; j < a[1]; j++) t += r(a[0], 35.6 - j * 5, 26, 4.4, j % 2 ? '#F4F1EB' : '#FFFFFF', { s: 1, w: .7, rx: .8 }) + r(a[0] + 9, 37 - j * 5, 8, 1.6, RED, { rx: .6 }); return t; }).join('');
    w = r(-46, 16, 64, 42, '#46536E', { s: 1, rx: 1.4 }) + '<ellipse cx="-30" cy="30" rx="8.6" ry="8.6" fill="#EFD9A4" stroke="#C99A5E" stroke-width="2"/><circle cx="-33" cy="28" r="1.7" fill="' + RED + '"/><circle cx="-27" cy="29" r="1.7" fill="' + RED + '"/><circle cx="-30" cy="34" r="1.7" fill="' + RED + '"/>' + ln('M-14,25 h22 M-14,32 h16 M-14,39 h20 M-38,49 h40', '#D5DDEA', 2);
    s = P.room(x, y, U, V, H, T.brick, g, w, null);
    i = Q(x, y, -66, 44); s += K.StoneOven(i[0], i[1]);
    return s;
  };
  // the counter of the shop with a pad for the orders; pies: 0 to 2 pizzas on it. Draw the worker first, behind it
  K.PizzaCounter = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -46, 46, -14, 14) + box(x, y, -44, 44, -12, 12, 0, 30, { t: '#EDE6DA', l: '#E8CFC6', r: '#C39C8E' }) + box(x, y, -47, 47, -15, 15, 30, 33.4, { t: '#F6F8FB', l: '#DDE3EC', r: '#B4BFD0' }), i, q;
    s += '<g transform="' + onU(x, y, -12, 30) + '">' + ln('M-15,2 V28 M15,2 V28', '#B98F8C', 1) + '</g>';
    q = Q(x, y, -32, 0, 33.8); s += face([Q(q[0], q[1], -8, -7), Q(q[0], q[1], 8, -7), Q(q[0], q[1], 8, 7), Q(q[0], q[1], -8, 7)], '#fff') + ln([-3.4, 0, 3.4].map(function (v) { var a = Q(q[0], q[1], v, 4.6), b = Q(q[0], q[1], v, -4.6); return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]); }).join(' '), '#8DA3C4', 1.2);
    for (i = 0; i < (o.pies || 0); i++) { q = Q(x, y, (o.pies === 1 ? 12 : 0) + i * 27, 0, 35); s += K.PizzaPie(q[0], q[1], { s: 1.05 }); }
    return s;
  };
})();
