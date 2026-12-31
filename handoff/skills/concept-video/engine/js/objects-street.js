/* iso-objects 62d85b62000b: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A street with food, and a small city, in the style of pro.js. PRO.K:
   Restaurant {tone}                a small model of a restaurant with a sign (a fork and a knife) on its roof
   FoodTruck {closed, tone, cook, recipe}   a food truck with a cook at the stove; closed: 1 = its shutter is down; cook: 0 = nobody inside; recipe: 0 = no recipe on the wall
   MenuBoard {}                     a board with the menu, in front of a door
   CityModel {stairs}               a model of a city: a river with a bridge, a park, a tower, houses, a station; stairs: 1 = a stairway blocks the road
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, ln = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  // a small model of a restaurant with a sign (a fork and a knife) on its roof; tone: its colour
  K.Restaurant = function (x, y, o) {
    var c = T[(o || {}).tone] || T.brick, U = 42, V = 26, H = 48, s = P.shadow(x, y, -U - 3, U + 3, -V - 3, V + 3), a, i;
    s += box(x, y, -U - 3, U + 3, -V - 3, V + 3, 0, 2.5, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -U, U, -V, V, 2.5, H, P.W);
    a = P.glass(-U + 5, 12, 46, 22, c.g) + r(-U + 12, 27, 32, 2, '#8A6F55', { s: 1 }); for (i = 0; i < 3; i++) a += '<path d="M' + (-U + 16 + i * 11) + ',26.6 q3,-5 6,0 Z" fill="#fff" stroke="#8792A8" stroke-width=".7"/>';
    a += r(U - 25, 11, 18, 34.5, '#8A5F4E', { s: 1 }) + P.glass(U - 22.5, 14, 13, 17, c.g);
    s += g(onU(x, y, -V, H), a) + g(onV(x, y, U, H), P.glass(-V + 7, 12, 15, 18, c.g) + P.glass(6, 12, 15, 18, c.g)) + box(x, y, -U - 2, U + 2, -V - 2, V + 2, H, H + 5, { t: c.t, l: c.m, r: c.d });
    return s + box(x, y, -22, 22, -V + 2, -V + 5, H + 5, H + 28, { t: '#C9D3E6', l: '#2C4273', r: '#22345C' }) + g(onU(x, y, -V + 2, H + 28), ln('M-6,5 v5 q0,3 3,3 q3,0 3,-3 v-5 M-3,5 v14 M6,19 V5 q4,1.4 4,7.6 h-4', '#fff', 1.6));
  };
  // a food truck with a cook at the stove; closed: 1 = its shutter is down; cook: 0 = nobody inside; recipe: 0 = no recipe on the wall
  K.FoodTruck = function (x, y, o) {
    o = o || {}; var V = 19, id = P.newId(), s = K.PostVan(x, y, { tone: o.tone || 'brick' }), i = s.indexOf('<rect x="-30" y="9"'), a = s.lastIndexOf('<g ', i), b = s.indexOf('</g>', i) + 4, u0 = -42, u1 = 10, z0 = 28, z1 = 53, w, c, j, ua, ub;   // the parcel on the side of the van goes, the window takes its place
    var q = function (u, v, z) { return pt(Q(x, y, u, v, z)); }, hole = 'M' + q(u0, -V, z0) + ' L' + q(u1, -V, z0) + ' L' + q(u1, -V, z1) + ' L' + q(u0, -V, z1) + ' Z';
    if (o.closed) w = g(onU(x, y, -V, 60), r(-42, 7, 52, 25, '#D5DBE6', { s: 1, rx: 2 }) + ln('M-42,13 h52 M-42,19 h52 M-42,25 h52', '#A9B2C4', 1));
    else {
      w = '<clipPath id="' + id + '"><path d="' + hole + '"/></clipPath><path d="' + hole + '" fill="#EFE5D6"/><g clip-path="url(#' + id + ')">';
      w += g(onU(x, y, -V, 60), r(-42, 7, 52, 4, '#D9C9B2') + (o.recipe === 0 ? '' : r(-38, 12, 9, 11, '#fff', { s: 1, w: .7, rx: 1 }) + ln('M-36,15.4 h5 M-36,17.8 h5 M-36,20.2 h3', '#8792A8', .8)));
      if (o.cook !== 0) { c = Q(x, y, -17, -V + 3, -3); w += '<g transform="translate(' + pt(c) + ') scale(.6)">' + K.Cook(0, 0, { cap: 1, top: '#8792A8', topD: '#6E7B94' }) + '</g>'; }
      w += '</g><path d="' + hole + '" fill="none" stroke="#6E7B94" stroke-width="1.2" stroke-linejoin="round"/>' + box(x, y, u0 - 2, u1 + 2, -V - 9, -V, 25.4, 28, OAK, { f: 0 });
      c = Q(x, y, 1, -V - 4, 28); w += '<path d="M' + n(c[0] - 5.4) + ',' + n(c[1] - 7) + ' v6 q5.4,3.6 10.8,0 v-6 Z" fill="#8DA3C4" stroke="#46536E" stroke-width=".8"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 7) + '" rx="5.4" ry="2.3" fill="#D99F62" stroke="#46536E" stroke-width=".8"/>';
      for (j = 0; j < 7; j++) { ua = u0 - 3 + j * 8.3; ub = ua + 8.3; w += '<path d="M' + q(ua, -V, 57) + ' L' + q(ub, -V, 57) + ' L' + q(ub, -V - 12, 61) + ' L' + q(ua, -V - 12, 61) + ' Z" fill="' + (j % 2 ? '#F7F5F1' : '#C07F6E') + '" stroke="#8E5A4C" stroke-width=".5" stroke-linejoin="round"/>'; }
    }
    return s.slice(0, a) + w + s.slice(b);
  };
  // a board with the menu, in front of a door
  K.MenuBoard = function (x, y) {
    return P.shadow(x, y, -13, 13, -5, 5) + box(x, y, -12, -10, -3, 3, 0, 8, OAK) + box(x, y, 10, 12, -3, 3, 0, 8, OAK) + box(x, y, -14, 14, -1.8, 1.8, 6, 44, { t: '#C9AE8E', l: '#B99A78', r: '#A08463' }) + g(onU(x, y, -1.8, 44), r(-11.5, 3, 23, 32, '#33415F', { rx: 1.4 }) + ln('M-6,8.4 H6', '#fff', 2) + ln('M-8,15 H2 M-8,20.4 H4 M-8,25.8 H0 M-8,31 H3', '#D6DEEC', 1.5) + ln('M6,15 H8 M6,20.4 H8 M6,25.8 H8 M6,31 H8', '#E3C6BD', 1.5));
  };
  // a model of a city: a river with a bridge, a park, a tower, houses, a station; stairs: 1 = a stairway blocks the road
  K.CityModel = function (x, y, o) {
    var U = 124, V = 76, CR = { t: '#F6F1E8', l: '#EFE3D4', r: '#DCCBB8' }, id = P.newId(), s, L;
    var F = function (l, c) { return P.face(l.map(function (q) { return Q(x, y, q[0], q[1], 0); }), c); }, at = function (u, v, f) { return [u, v, function () { var p = Q(x, y, u, v, 0); return f(p[0], p[1]); }]; };
    var road = function (l, w) { return ln('M' + l.map(function (q) { return pt(Q(x, y, q[0], q[1], 0)); }).join(' L'), '#fff', w || 7); };
    var tree = function (u, v) { return at(u, v, function (X, Y) { return '<ellipse cx="' + n(X + 2) + '" cy="' + n(Y + 1) + '" rx="8" ry="3.4" fill="#17233F" fill-opacity=".13"/>' + ln('M' + pt([X, Y]) + ' v-9', '#8A6F55', 2.4) + '<ellipse cx="' + n(X) + '" cy="' + n(Y - 17) + '" rx="8" ry="10.5" fill="#93AB90" stroke="#5E7A5C" stroke-opacity=".5" stroke-width=".8"/>'; }); };
    var house = function (u, v, c) { return at(u, v, function (X, Y) { return box(X, Y, -12, 12, -9, 9, 0, 17, CR) + g(onU(X, Y, -9, 17), r(-8, 5, 5, 5, '#C3D3E8') + r(2, 5, 5, 12, '#8A6F55')) + P.hip(X, Y, 14, 11, 17, 11, c); }); };
    s = P.shadow(x, y + 6, -U, U, -V, V) + box(x, y, -U, U, -V, V, -9, 0, { t: '#EBE4D7', l: '#DDD5C8', r: '#C9BFAF' }) + '<clipPath id="' + id + '"><path d="' + P.ringD(x, y, -U + 1, U - 1, -V + 1, V - 1, P.rad(-U, U, -V, V), 0) + '"/></clipPath><g clip-path="url(#' + id + ')">';
    s += F([[-70, V], [-44, V], [-44, -52], [U, -52], [U, -V], [-70, -V]], '#C6DAEA') + F([[-24, -32], [30, -32], [30, 36], [-24, 36]], '#D5E2D1') + road([[-U, -14], [U, -14]]) + road([[-34, V], [-34, -42], [U, -42]]) + road([[36, V], [36, -42]], 5) + road([[-34, 46], [U, 46]], 5) + '</g>';
    L = [house(-102, 44, T.sage), house(-104, -46, T.brick), house(-10, 62, T.sage), house(82, 62, T.brick), tree(-14, 24), tree(12, 26), tree(24, 8), tree(-14, -25), tree(58, -30),
      at(56, 20, function (X, Y) { return '<g transform="translate(' + pt([X, Y]) + ') scale(.5)">' + K.Tower(0, 0, {}) + '</g>'; }),
      [-57, -14, function () { return box(x, y, -74, -40, -20, -8, 0, 3, { t: '#F4EFE6', l: '#DDD5C8', r: '#C9BFAF' }) + box(x, y, -74, -40, -9.6, -8, 3, 8, CR); }],
      at(98, 12, function (X, Y) { return box(X, Y, -20, 20, -12, 12, 0, 22, CR) + g(onU(X, Y, -12, 22), r(-15, 8, 7, 14, '#C3D3E8') + r(-5, 8, 10, 14, '#8792A8') + r(8, 8, 7, 14, '#C3D3E8')) + box(X, Y, -22, 22, -14, 14, 22, 25, { t: '#8DA3C4', l: '#7088AE', r: '#5B7092' }) + box(X, Y, -7, 7, -13, -9, 25, 37, CR) + g(onU(X, Y, -13, 37), '<circle cx="0" cy="6" r="4.4" fill="#fff" stroke="#5B7092" stroke-width="1"/>' + ln('M0,6 V3 M0,6 H2', '#2C4273', 1)); })];
    if (o && o.stairs) L.push(at(4, -14, function (X, Y) { return [0, 1, 2, 3].map(function (i) { return box(X, Y, -10 + i * 5, 10, -6, 6, i * 3, 3 + i * 3, { t: '#F1EBE0', l: '#D9CEBB', r: '#BFB29B' }, { w: .7 }); }).join(''); }));
    return s + L.sort(function (a, b) { return (a[0] - a[1]) - (b[0] - b[1]); }).map(function (q) { return q[2](); }).join('');
  };
})();
