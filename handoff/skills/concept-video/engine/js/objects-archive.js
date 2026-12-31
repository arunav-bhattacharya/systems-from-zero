/* iso-objects 75d03fcb8ae8: a copy from the store (iso.py pull). Change it in the store, not here. */
/* An archive for the papers of many firms, in the style of pro.js. PRO.K:
   ArchiveBox {c, open}           one box with a lid and a label; open: no lid, papers to see. c: blue, sage, plum, brick, sand, teal, navy, grey
   ArchiveRack {fill}             a rack with three shelves of four places; fill: 12 colours or 0, from the top shelf down, left to right
   ArchiveRoom {left, right}      the archive room with two racks at the back wall (left and right: their fill), a door at the left
   ArchiveDesk {box, lamp}        a small desk; box: 1 = one open box on it (or a colour)
   HotelOffice {}                 the small office of a hotel: shelves full of files, keys, a desk, and boxes on the floor because nothing fits
   PRO.boxFront(x, y, w, c)       one archive box from the front (flat, w units wide, its lower edge at y)
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var C = { blue: ['#B9C9E0', '#A3B7D4', '#8DA3C4'], sage: ['#C3D1C0', '#AEC1AA', '#93AB90'], plum: ['#CDC3DA', '#B9ACCB', '#A394B8'], brick: ['#E0B9AE', '#D2A093', '#C07F6E'], sand: ['#EFE3CF', '#E3D3BB', '#CDB999'], teal: ['#A9CBCB', '#8DB6B6', '#6E9E9F'], navy: ['#5F74A0', '#46598A', '#2C4273'], grey: ['#D8DCE5', '#C6CCD9', '#AEB6C7'] };
  var tone = function (c) { c = C[c] || C.sand; return { t: c[0], l: c[1], r: c[2] }; };
  var STEEL = { t: '#D5DBE6', l: '#A9B5CD', r: '#8D9AB5' };

  // a box: W wide (u), D deep (v), 13 high; the lid is a little wider
  function abox(x, y, u, v, z, c, o) {
    o = o || {}; var W = 8.4, D = 7.4, t = tone(c), s;
    if (o.open) {
      s = box(x, y, u - W, u + W, v - D, v + D, z, z + 12, t) + face([Q(x, y, u - W + 1.2, v - D + 1.2, z + 12.1), Q(x, y, u + W - 1.2, v - D + 1.2, z + 12.1), Q(x, y, u + W - 1.2, v + D - 1.2, z + 12.1), Q(x, y, u - W + 1.2, v + D - 1.2, z + 12.1)], '#7C6F5C', { w: .5 });
      [4, 1.6, -.8, -3.2].forEach(function (d, i) { s += face([Q(x, y, u - W + 2, v + d, z + 9), Q(x, y, u + W - 2, v + d, z + 9), Q(x, y, u + W - 2, v + d, z + 15 + (i % 2)), Q(x, y, u - W + 2, v + d, z + 15 + (i % 2))], i % 2 ? '#F1EFEA' : '#fff', { w: .5 }); });
      s += box(x, y, u - W, u + W, v - D, v - D + .8, z, z + 12, t);
    } else s = box(x, y, u - W, u + W, v - D, v + D, z, z + 10.4, t) + box(x, y, u - W - .8, u + W + .8, v - D - .8, v + D + .8, z + 10.4, z + 14, t);
    return s + g(onU(x, y, v - D, z + 10), r(u - 5, 2, 10, 5, '#fff', { s: 1, w: .45 }));
  }
  K.ArchiveBox = function (x, y, o) { o = o || {}; return shadow(x, y, -10, 10, -9, 9) + abox(x, y, 0, 0, 0, o.c, o); };

  // three shelves; the top shelf is the first four of the list
  var Z = [60, 32, 4];
  function rack(x, y, u, v, fill) {
    var s = '', i, j, W = 44, D = 9, post = function (a, b) { return box(x, y, u + a - 1.1, u + a + 1.1, v + b - 1.1, v + b + 1.1, 0, 86, STEEL); };
    s += post(-W, D) + post(W, D);
    for (j = 2; j >= 0; j--) { s += box(x, y, u - W, u + W, v - D, v + D, Z[j] - 2.4, Z[j], STEEL); for (i = 0; i < 4; i++) if (fill && fill[j * 4 + i]) s += abox(x, y, u - 32.4 + i * 21.6, v, Z[j], fill[j * 4 + i]); }
    return s + post(-W, -D) + post(W, -D);
  }
  K.ArchiveRack = function (x, y, o) { return shadow(x, y, -46, 46, -11, 11) + rack(x, y, 0, 0, (o || {}).fill); };

  K.ArchiveRoom = function (x, y, o) {
    o = o || {}; var U = 106, V = 60, H = 104, b, w;
    b = r(-60, 5, 50, 3, '#fff', { s: 1, w: .6 }) + r(30, 5, 50, 3, '#fff', { s: 1, w: .6 });
    w = r(-34, 34, 32, H - 34, '#8D9AB5', { s: 1 }) + r(-31.5, 36.5, 27, H - 36.5, '#C9D3E6', { s: 1, w: .8 }) + '<circle cx="-8.4" cy="74" r="1.8" fill="#46536E"/>' + r(12, 30, 32, 22, '#2C4273', { s: 1, rx: 1.5 }) + line('M17,37 H38 M17,43 H32', '#C9D3E6', 2);
    return P.room(x, y, U, V, H, T.blue, b, w, null) + shadow(x, y, -98, -6, 34, 56) + rack(x, y, -52, 46, o.left) + shadow(x, y, 2, 94, 34, 56) + rack(x, y, 48, 46, o.right);
  };

  K.ArchiveDesk = function (x, y, o) {
    o = o || {}; var L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, leg = function (u, v) { return box(x, y, u, u + 2.6, v, v + 2.6, 0, 25, L); }, s, a = function (u, v) { return Q(x, y, u, v, 28.2); };
    s = shadow(x, y, -30, 30, -13, 13) + leg(-27, 9) + leg(24, 9) + leg(-27, -11.6) + leg(24, -11.6) + box(x, y, -29, 29, -13, 13, 25, 28, OAK);
    s += face([a(12, -9), a(25, -9), a(25, 5), a(12, 5)], '#fff', { w: .6 }) + [[0, 9], [-3, 9], [-6, 6]].map(function (q) { var c = a(14, q[0]), d = a(14 + q[1], q[0]); return line('M' + n(c[0]) + ',' + n(c[1]) + ' L' + n(d[0]) + ',' + n(d[1]), '#A9B5CD', 1); }).join('');
    if (o.box) s += abox(x, y, -10, 0, 28, o.box === 1 ? 'navy' : o.box, { open: 1 });
    return s;
  };

  K.HotelOffice = function (x, y) {
    var U = 88, V = 54, H = 96, b = '', w, i, j, F = ['#8DA3C4', '#C07F6E', '#93AB90', '#A394B8', '#C9B08F', '#7E93B8'], s;
    for (j = 0; j < 3; j++) { b += r(-66, 32 + j * 20, 92, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 15; i++) b += r(-64.6 + i * 6, 15.4 + j * 20 + ((i * 7 + j) % 3), 5.2, 16.4 - ((i * 7 + j) % 3), F[(i * 5 + j * 2) % 6], { s: 1, w: .5 }) + r(-63.4 + i * 6, 21 + j * 20, 2.8, 4, '#fff'); }
    b += r(40, 18, 34, 32, '#C9B08F', { s: 1, rx: 1 }); for (i = 0; i < 9; i++) b += '<circle cx="' + (46 + (i % 3) * 11) + '" cy="' + (23 + Math.floor(i / 3) * 10) + '" r="1.5" fill="#46536E"/>' + line('M' + (46 + (i % 3) * 11) + ',' + (24.6 + Math.floor(i / 3) * 10) + ' v3.6', '#7C6F5C', 1.4);
    w = P.glass(-26, 22, 44, 36, '#D5E4F0') + r(-28, 58, 48, 3, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, T.plum, b, w, null);
    // boxes on the floor
    s += shadow(x, y, 32, 80, 26, 48) + abox(x, y, 42, 38, 0, 'sand') + abox(x, y, 42, 38, 14, 'sand') + abox(x, y, 42, 38, 28, 'sand') + abox(x, y, 64, 38, 0, 'sand') + abox(x, y, 64, 38, 14, 'sand') + shadow(x, y, 54, 76, -26, -8) + abox(x, y, 66, -18, 0, 'sand') + abox(x, y, 66, -18, 14, 'sand');
    return s;
  };

  // one box from the front: a lid, a label with two lines, a hole for the hand
  P.boxFront = function (x, y, w, c) {
    var t = tone(c), f = w / 60, L = c === 'navy' ? '#22345C' : '#7F8CA6';
    return g('translate(' + n(x) + ' ' + n(y) + ') scale(' + n(f) + ')', '<rect x="-28" y="-44" width="56" height="44" rx="2" fill="' + t.l + '" stroke="' + L + '" stroke-width="' + n(1.3 / f) + '"/><rect x="-30" y="-52" width="60" height="13" rx="2" fill="' + t.t + '" stroke="' + L + '" stroke-width="' + n(1.3 / f) + '"/><rect x="-15" y="-33" width="30" height="16" rx="1.5" fill="#fff" stroke="' + L + '" stroke-width="' + n(.9 / f) + '"/>' + line('M-10,-28 H10 M-10,-22 H4', '#A9B5CD', 2) + '<rect x="-7" y="-11" width="14" height="5" rx="2.5" fill="' + t.r + '"/>');
  };
})();
