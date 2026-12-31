/* iso-objects c9a3630b067f: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A shoe shop and its stockroom, in the style of pro.js. PRO.K:
   ShoeShop {open}            the shop floor: two boards with one shoe of each style, a window, a bench, and the door to the stockroom (open: 1)
   ShoeStock {gone}           the stockroom: a rack full of shoe boxes and a door; gone: 1 leaves the slot of PRO.SHOES.slot empty
   ShoeBox {c, s, open}       one box with a white tag; open: the lid stands behind it and a shoe looks out
   Shoe {c, s, flip}          one shoe from the side; (x, y) is the middle of its sole
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL;
  var STEEL = { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' };
  var BOX = [{ t: '#EFE6D8', l: '#E0D2BF', r: '#C9B79F' }, { t: '#D5DFEE', l: '#B9C8DE', r: '#9CAFCB' }, { t: '#EBD3CB', l: '#DDBDB2', r: '#C7A295' }, { t: '#DCE6DA', l: '#C1D1BE', r: '#A6BAA3' }];
  var SHOE = ['#8DA3C4', '#C07F6E', '#93AB90', '#A394B8', '#5A6884', '#E0C9A8', '#5E9698', '#B98A5E'];
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  // the heel is at the left, the toe at the right
  K.Shoe = function (x, y, o) {
    o = o || {}; var s = o.s || 1, c = o.c || SHOE[0];
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.flip ? -s : s) + ' ' + s + ')"><path d="M-9.8,-2.2 L-9.2,-10 Q-6.4,-7.8 -2.8,-10.6 L3.2,-6 Q9.8,-5.4 10.8,-2.2 Z" fill="' + c + '"' + edge(.9) + '/><path d="M4.6,-5.7 Q9.8,-5.2 10.8,-2.2 H5.8 Q6.4,-4.4 4.6,-5.7 Z" fill="#fff" fill-opacity=".55"/>' +
      line('M-1.6,-7.4 L.4,-9 M.8,-5.8 L2.6,-7.2', '#fff', 1.1) + '<path d="M-10.4,-2.4 H11.2 Q12,-.2 10,0 H-9.2 Q-10.8,-.2 -10.4,-2.4 Z" fill="#fff"' + edge(.9) + '/></g>';
  };
  K.ShoeBox = function (x, y, o) {
    o = o || {}; var s = o.s || 1, c = BOX[(o.c || 0) % 4], U = 8.4 * s, V = 5.2 * s, H = 7.6 * s, g = '', p;
    if (o.open) { g += box(x, y, -U, U, V, V + 1.4 * s, H, H + 9 * s, c) + face([Q(x, y, -U, -V, H), Q(x, y, U, -V, H), Q(x, y, U, V, H), Q(x, y, -U, V, H)], '#F7F5F1'); p = Q(x, y, 0, 0, H - 1.5 * s); g += K.Shoe(p[0], p[1], { c: o.shoe || SHOE[1], s: .72 * s }); return g + face([Q(x, y, -U, -V, H), Q(x, y, U, -V, H), Q(x, y, U, -V, 0), Q(x, y, -U, -V, 0)], c.l) + face([Q(x, y, U, -V, H), Q(x, y, U, V, H), Q(x, y, U, V, 0), Q(x, y, U, -V, 0)], c.r) + tag(x, y, V, H, s); }
    return box(x, y, -U, U, -V, V, 0, H, c, { w: .8 }) + tag(x, y, V, H, s);
  };
  function tag(x, y, V, H, s) { return '<g transform="' + onU(x, y, -V, H) + '">' + r(-4.6 * s, 1.8 * s, 9.2 * s, 4.2 * s, '#fff', { s: 1, w: .6 }) + line('M' + n(-2.8 * s) + ',' + n(3.9 * s) + ' h' + n(5.4 * s), '#2C4273', P.lw(1.1) * s) + '</g>'; }
  var shoeAt = function (u, h, c) { return '<g transform="translate(' + u + ' ' + h + ')">' + K.Shoe(0, 0, { c: c, s: .98 }) + '</g>'; };
  K.ShoeShop = function (x, y, o) {
    o = o || {}; var U = 108, V = 68, H = 96, g = '', w, s, i, p;
    [40, 64].forEach(function (h, j) { g += r(-98, h, 134, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 5; i++) g += shoeAt(-84 + i * 26.4, h, SHOE[(i * 3 + j * 4 + 1) % 8]); });
    g += r(58, 20, 40, 76, '#C9D5DA', { s: 1 }) + (o.open ? r(61, 23, 34, 73, '#4A5876') + '<path d="M61,23 L69,31 V96 H61 Z" fill="#E9DDCD"' + edge(.8) + '/>' : r(61, 23, 34, 73, '#E9DDCD', { s: 1, w: .7 }) + r(68, 31, 20, 22, '#D6E2F0', { s: 1, w: .7, rx: 1 }) + '<circle cx="66" cy="62" r="1.8" fill="#8792A8"/>');
    w = r(-44, 18, 76, 46, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-43,63.5 V52 q8,-10 16,-2 q6,-9 14,-1 q9,-8 16,0 q8,-6 28,2 V63.5 Z" fill="#C6DAD8"/><path d="M-6,18 V64" stroke="#F7F5F1" stroke-width="2.2"/>' + r(-46, 64, 80, 2.6, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, T.brick, g, w, [-78, 46, -46, 24]); p = Q(x, y, -96, 56); s += P.plant(p[0], p[1]);
    // the bench
    return s + P.shadow(x, y, -84, -34, -30, -12) + [[-82, -14], [-38, -14], [-82, -29], [-38, -29]].map(function (q) { return box(x, y, q[0], q[0] + 3, q[1], q[1] + 3, 0, 14, OAK); }).join('') + box(x, y, -84, -34, -30, -10, 14, 20, { t: T.brick.t, l: T.brick.m, r: T.brick.d });
  };
  // the rack: boards at LV, ten places on each board, two boxes on each place
  var LV = [8, 31, 54, 77], place = function (i) { return -87 + i * 19.4; }, RV = 57, SLOT = { i: 4, j: 1 };
  P.SHOES = { SHOE: SHOE, slot: [place(SLOT.i), RV, LV[SLOT.j] + 7.6], color: 2 };
  K.ShoeStock = function (x, y, o) {
    o = o || {}; var U = 112, V = 70, H = 100, w, s, i, q;
    w = r(-30, 22, 44, 78, '#C9D5DA', { s: 1 }) + r(-27, 25, 38, 75, '#F3EDE2', { s: 1, w: .7 });
    s = P.room(x, y, U, V, H, T.navy, '', w, null);
    [[-98, 66], [98, 66]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2.4, p[1] - 2, p[1], 0, 96, STEEL); });
    LV.forEach(function (z, j) {
      s += box(x, y, -98, 100, 48, 66, z - 2, z, STEEL);
      for (i = 0; i < 10; i++) { q = Q(x, y, place(i), RV, z); var c = (i * 5 + j * 3) % 4, one = (i * 7 + j * 5) % 9 === 4, hot = i === SLOT.i && j === SLOT.j; s += K.ShoeBox(q[0], q[1], { c: c }); if ((!one || hot) && !(hot && o.gone)) s += K.ShoeBox(q[0], q[1] - 7.6, { c: hot ? P.SHOES.color : (c + 1 + i % 2) % 4 }); }
    });
    [[-98, 48], [98, 48]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2.4, p[1], p[1] + 2, 0, 96, STEEL); });
    q = Q(x, y, -92, -50); return s + K.ShoeBox(q[0], q[1], { c: 1, s: 1.15 }) + K.ShoeBox(q[0], q[1] - 8.8, { c: 0, s: 1.15 });
  };
})();
