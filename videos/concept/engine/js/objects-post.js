/* The way of a parcel, in the style of pro.js. PRO.K:
   FlatHall {parcel}              the hall in front of a flat: a door with a name plate, a door mat, a second door, a window; parcel: 1 a parcel stands on the mat
   ParcelBox {w}                  a closed parcel with tape and a white label
   SortBelt {n}                   a belt of a depot with n parcels (default 3) and a gate that scans the labels
   PostVan {}                     a white van with a parcel on its side, its front to the right
   Courier {flip, scan}           a person with a cap; scan: 1 a small scanner in the hand; the options of Figure
   FloorLamp {}                   a lamp on a long foot
   HomeHouse {tone, flats}        a home with a roof, a door and windows; flats: 1 a house of flats with three floors
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var CARD = { t: '#E3D3C0', l: '#D3BFA6', r: '#BCA688' }, STEEL = { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' }, RUB = { t: '#5B6785', l: '#46536E', r: '#3A4560' };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };

  function parcel(x, y, z, a, b, h) {
    a = a || 13; b = b || 10; h = h || 15;
    var s = box(x, y, -a, a, -b, b, z, z + h, CARD), t = 2.2;
    s += face([Q(x, y, -t, -b, z + h), Q(x, y, t, -b, z + h), Q(x, y, t, b, z + h), Q(x, y, -t, b, z + h)], '#EFE4D3', { s: 0 }) + face([Q(x, y, -t, -b, z + h), Q(x, y, t, -b, z + h), Q(x, y, t, -b, z + h - 5), Q(x, y, -t, -b, z + h - 5)], '#E3D3BB', { s: 0 });
    return s + g(onU(x, y, -b, z + h), r(-a + 2.5, 6, 10.5, 7, '#fff', { s: 1, w: .6 }) + line('M' + (-a + 4) + ',8.4 h7 M' + (-a + 4) + ',10.8 h5', '#8792A8', .9));
  }
  K.ParcelBox = function (x, y, o) { o = o || {}; return (o.flat ? '' : shadow(x, y, -13, 13, -10, 10)) + parcel(x, y, 0); };

  K.FlatHall = function (x, y, o) {
    o = o || {}; var U = 108, V = 66, H = 100, b, w, s, m = Q(x, y, -28, 48);
    var door = function (u, c, d, num) { return r(u - 3, 25, 42, H - 25, '#C9B08F', { s: 1 }) + r(u, 28, 36, H - 28, c, { s: 1, w: .8 }) + r(u + 5, 34, 26, 24, d, { rx: 1 }) + r(u + 5, 64, 26, 28, d, { rx: 1 }) + '<circle cx="' + (u + 31) + '" cy="66" r="2" fill="#F1E8DC"/>' + r(u + 44, 44, 13, 11, '#2C4273', { rx: 1.5 }) + '<path d="M' + (u + 47) + ',48 h7 m-7,3.4 h4.6" stroke="#fff" stroke-width="1.2" stroke-linecap="round"/>'; };
    b = door(-46, '#5E9698', '#74A8AA', '7') + door(42, '#A9BAD4', '#BAC8DE', '8');
    w = P.glass(-40, 22, 54, 40, '#D5E4F0') + line('M-13,22 V62', '#fff', 1.8) + r(-42, 62, 58, 3, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, T.teal, b, w, null);
    s += face([Q(x, y, -46, 40, .4), Q(x, y, -8, 40, .4), Q(x, y, -8, 60, .4), Q(x, y, -46, 60, .4)], '#C9CFDB', { w: .9 }) + face([Q(x, y, -42, 43, .5), Q(x, y, -12, 43, .5), Q(x, y, -12, 57, .5), Q(x, y, -42, 57, .5)], '#B3BBCB', { s: 0 });
    return s + (o.parcel ? parcel(m[0], m[1], 1) : '');
  };

  K.SortBelt = function (x, y, o) {
    o = o || {}; var N = o.n === undefined ? 3 : o.n, L = 92, s = shadow(x, y, -L, L, -15, 15), i, p, at = [-62, 0, 62];
    [-80, -26, 28, 80].forEach(function (u) { s += box(x, y, u - 2, u + 2, 9, 12, 0, 20, STEEL) + box(x, y, u - 2, u + 2, -12, -9, 0, 20, STEEL); });
    s += box(x, y, -L, L, -15, 15, 20, 26, STEEL) + face([Q(x, y, -L + 2, -11, 26.4), Q(x, y, L - 2, -11, 26.4), Q(x, y, L - 2, 11, 26.4), Q(x, y, -L + 2, 11, 26.4)], RUB.t, { w: .8 });
    // the gate that reads the labels stands around the middle of the belt
    var post = function (v) { return box(x, y, 24, 32, v, v + 4, 0, 66, { t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' }); };
    s += post(16);
    for (i = 0; i < 3; i++) if (i < N) { p = Q(x, y, at[i], 0); s += parcel(p[0], p[1], 26.6, i === 1 ? 12 : 11, 9, i === 1 ? 15 : 12); }
    s += post(-20) + box(x, y, 24, 32, -20, 20, 66, 74, { t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' });
    return s + '<path d="M' + Q(x, y, 26, -4, 66).map(n) + ' L' + Q(x, y, 8, -8, 44).map(n) + ' M' + Q(x, y, 26, 4, 66).map(n) + ' L' + Q(x, y, 8, 8, 44).map(n) + '" stroke="#C07F6E" stroke-width="' + lw(1.4) + '" stroke-dasharray="3 2.4"/>';
  };

  K.PostVan = function (x, y, o) {
    var c = T[(o && o.tone) || 'navy'], V = 19, s = shadow(x, y, -48, 46, -V, V), wh = function (u) { return g(onU(x, y, -V, 14), '<circle cx="' + u + '" cy="5" r="9.6" fill="#2B3650" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/><circle cx="' + u + '" cy="5" r="4.2" fill="#C9D1DF"/>'); };
    s += box(x, y, -48, 16, -V, V, 9, 60, { t: '#fff', l: '#F7F5F1', r: '#E0DDD6' });
    s += face([Q(x, y, 16, -V, 9), Q(x, y, 45, -V, 9), Q(x, y, 45, -V, 28), Q(x, y, 34, -V, 49), Q(x, y, 16, -V, 49)], '#F7F5F1') + face([Q(x, y, 16, -V, 49), Q(x, y, 34, -V, 49), Q(x, y, 34, V, 49), Q(x, y, 16, V, 49)], '#fff') + face([Q(x, y, 34, -V, 49), Q(x, y, 45, -V, 28), Q(x, y, 45, V, 28), Q(x, y, 34, V, 49)], '#BFD0E4') + face([Q(x, y, 45, -V, 9), Q(x, y, 45, V, 9), Q(x, y, 45, V, 28), Q(x, y, 45, -V, 28)], '#E0DDD6') + face([Q(x, y, 19, -V, 28), Q(x, y, 39.6, -V, 28), Q(x, y, 31.4, -V, 45), Q(x, y, 19, -V, 45)], '#BFD0E4');
    s += g(onU(x, y, -V, 60), r(-48, 37, 64, 6, c.m) + r(-27, 11, 22, 18, '#D3BFA6', { s: 1, rx: 1 }) + line('M-27,17 h22 M-16,11 v6', '#8A7355', 1.4));
    return s + wh(-30) + wh(30);
  };

  K.Courier = function (x, y, o) {
    o = Object.assign({ top: '#6E86AB', topD: '#566D90', hair: '#33302F', pants: '#3F4B66', pantsD: '#323D56', pose: 'carry' }, o || {}); var m = o.flip ? -1 : 1;
    var cap = '<path d="M-7,-76.4 a7.2,6.8 0 0 1 13.8,-.4 l6.4,1.6 q.6,1.8 -1.4,1.8 h-18 Z" fill="#2C4273" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.8) + '"/>';
    return K.Figure(x, y, o) + '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + m + ' 1)">' + cap + (o.scan ? '<g transform="translate(15 -38) rotate(-14)">' + r(-3, -7, 7, 13, '#46536E', { s: 1, rx: 1.6 }) + r(-1.6, -5.4, 4.2, 5, '#D6E2F0', { rx: .6 }) + '</g>' : '') + '</g>';
  };

  K.FloorLamp = function (x, y) {
    return shadow(x, y, -8, 8, -8, 8) + '<ellipse cx="' + x + '" cy="' + y + '" rx="11" ry="5.4" fill="#8792A8" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(1) + '"/>' + line('M' + x + ',' + (y - 1) + ' V' + (y - 66), '#5B6785', 2.4) + '<path d="M' + (x - 9) + ',' + (y - 82) + ' h18 l7,20 q-16,7 -32,0 Z" fill="#F1E3CF" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(1) + '"/>';
  };

  K.HomeHouse = function (x, y, o) {
    o = o || {}; var c = T[o.tone || 'brick'], U = o.flats ? 34 : 32, V = 24, H = o.flats ? 78 : 34, Z = H + (o.flats ? 14 : 20), s = shadow(x, y, -U - 3, U + 3, -V - 3, V + 3), a = '', b = '', i, j, e = 3.5, WALL = { t: '#fff', l: '#F7F5F1', r: '#E6E3DD' };
    s += box(x, y, -U - 3, U + 3, -V - 3, V + 3, 0, 2, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -U, U, -V, V, 2, H, WALL);
    // the wall under the end of the roof, then the front half of the roof
    s += face([Q(x, y, U, -V, H), Q(x, y, U, V, H), Q(x, y, U, 0, Z)], WALL.r);
    s += face([Q(x, y, -U - e, -V - e, H - 2), Q(x, y, U + e, -V - e, H - 2), Q(x, y, U + e, 0, Z + 1), Q(x, y, -U - e, 0, Z + 1)], c.m) + face([Q(x, y, U + e, -V - e, H - 2), Q(x, y, U + e, 0, Z + 1), Q(x, y, U + e, V + e, H - 2), Q(x, y, U + e, V + e, H - 4.5), Q(x, y, U + e, 0, Z - 2), Q(x, y, U + e, -V - e, H - 4.5)], c.d);
    if (o.flats) { for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) if (!(i === 2 && j === 1)) a += P.glass(-U + 7 + j * 20, 9 + i * 23, 13, 13, c.g); a += r(-6, 53, 12, 23, c.d, { s: 1 }); for (i = 0; i < 3; i++) for (j = 0; j < 2; j++) b += P.glass(-V + 7 + j * 20, 9 + i * 23, 13, 13, c.g); }
    else { a = P.glass(-U + 6, 9, 15, 13, c.g) + r(-6, 9, 12, 23, c.d, { s: 1 }) + '<circle cx="3.4" cy="21" r="1.2" fill="#fff"/>' + P.glass(U - 21, 9, 15, 13, c.g); b = P.glass(-7, 9, 14, 13, c.g); }
    return s + g(onU(x, y, -V, H), a) + g(onV(x, y, U, H), b);
  };
})();
