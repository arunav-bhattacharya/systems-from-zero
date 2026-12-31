/* iso-objects 71ce00b44351: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Places of a town, in the style of pro.js. PRO.K:
   CityBlock {}      a part of a city on a slab of stone: three blocks of flats and trees. The village next to it is the object Village of the store
   HouseEntry {no}   the entrance of a house: a front door, a panel with three bells, six letter boxes, a notice; no: the house number, two signs
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var put = function (s, x, y, z) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ')">' + s + '</g>'; };
  function tree(x, y) { return '<ellipse cx="' + n(x + 3) + '" cy="' + n(y + 1) + '" rx="12" ry="5" fill="#17233F" fill-opacity=".14" filter="url(#soft2)"/><path d="M' + n(x) + ',' + n(y) + ' v-16" stroke="#8A6F55" stroke-width="3.2" stroke-linecap="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 28) + '" rx="12" ry="16" fill="#93AB90" stroke="#55714F" stroke-opacity=".5" stroke-width=".9"/><path d="M' + n(x - 6) + ',' + n(y - 34) + ' q3,-7 9,-7" fill="none" stroke="#C9D8C5" stroke-width="2.2" stroke-linecap="round"/>'; }
  // a part of a city on a slab of stone: three blocks of flats and trees. The village next to it is the object Village of the store
  K.CityBlock = function (x, y) {
    var U = 78, V = 56, a = function (u, v) { return Q(x, y, u, v, 0); }, p, s = P.shadow(x, y + 7, -U, U, -V, V) + box(x, y, -U, U, -V, V, -9, 0, { t: '#EFECE6', l: '#D3CDC2', r: '#B9B1A4' });
    p = a(-42, 26); s += put(K.HomeHouse(0, 0, { tone: 'blue', flats: 1 }), p[0], p[1], .74); p = a(34, 26); s += put(K.HomeHouse(0, 0, { tone: 'plum', flats: 1 }), p[0], p[1], .74);
    p = a(-48, -30); s += tree(p[0], p[1]); p = a(4, -26); s += put(K.HomeHouse(0, 0, { tone: 'teal', flats: 1 }), p[0], p[1], .6); p = a(64, -26); return s + tree(p[0], p[1]);
  };
  // the entrance of a house: a front door, a panel with three bells, six letter boxes, a notice; no: the house number, two signs
  K.HouseEntry = function (x, y, o) {
    var g, w, i, j, no = (o || {}).no === undefined ? 14 : o.no;
    g = r(-59, 16, 52, 78, '#C9B08F', { s: 1 }) + r(-55, 20, 44, 74, '#A06353', { s: 1, w: .8 }) + r(-49, 26, 32, 30, '#E4ECF6', { s: 1, rx: 1 }) + ln('M-33,26 V56', '#C9B08F', 1.6) + r(-49, 62, 32, 26, '#B4796A', { rx: 1 }) + '<circle cx="-15.4" cy="60" r="2" fill="#F1E8DC"/>';
    g += P.hang(2, 38, 16, 30, 1.4) + r(2, 38, 16, 30, '#D5DAE4', { s: 1, rx: 1.2 }); for (i = 0; i < 3; i++) g += r(4, 41 + i * 8.6, 8, 5.4, '#fff', { s: 1 }) + '<circle cx="15" cy="' + n(43.7 + i * 8.6) + '" r="1.5" fill="#2C4273"/>';
    g += P.hang(30, 32, 56, 38, 1.6) + r(30, 32, 56, 38, '#7F92AF', { s: 1, rx: 1.4 }); for (i = 0; i < 3; i++) for (j = 0; j < 2; j++) g += r(32.4 + i * 17.8, 34.4 + j * 17.2, 16, 15.4, '#C9D3E6', { s: 1 }) + r(34.6 + i * 17.8, 36.6 + j * 17.2, 11.6, 2, '#46536E') + r(36 + i * 17.8, 42.4 + j * 17.2, 9, 4, '#fff');
    w = r(-34, 22, 24, 20, '#2C4273', { s: 1, rx: 2 }) + '<text x="-22" y="37" text-anchor="middle" style="font-size:14px;font-weight:700;fill:#fff">' + String(no).slice(0, 2) + '</text>' + P.hang(8, 22, 34, 44, 2) + r(8, 22, 34, 44, '#F6F8FB', { s: 1, rx: 1.4 }) + r(12, 27, 26, 14, '#C9D3E6', { s: 1 }) + ln('M12,47 h26 M12,52 h26 M12,57 h16', '#A9B5CD', 1.8);
    return P.room(x, y, 98, 62, 96, T.blue, g, w, null, { ground: 'tile' }) + P.face([Q(x, y, -58, 40, .4), Q(x, y, -10, 40, .4), Q(x, y, -10, 58, .4), Q(x, y, -58, 58, .4)], '#B3BBCB', { w: .9 });
  };
})();
