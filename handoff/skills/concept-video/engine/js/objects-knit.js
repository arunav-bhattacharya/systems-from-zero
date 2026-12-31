/* iso-objects 451b32f420b4: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Wool, knitted hats and the room where a person knits, in the style of pro.js. PRO.K:
   YarnBall {c, r}                                  a ball of wool; c: teal, blue, navy, plum, olive, brick, sand, sage or a hex value; r: its radius (8)
   WoolBasket {c}                                   a round basket with three balls of wool and two needles; c: a list of three colours
   KnitHat {c, s, torn, buttons, loose, pom, far}   one knitted hat from the front, 100 wide; s: its size; torn: 1 = a broken seam; buttons: 1 = two wooden buttons; loose: 1 = one of them hangs on a thread; pom: 0 = no pompom; far: 1 = without the fine lines
   HatStack {n, c, s, d}                            knitted hats that stand one in the other: the height shows the number; n: how many (5), c: a list of colours, s: the size, d: the step from hat to hat
   LongTable {U, V, H}                              a long wooden table with nothing on it; U, V: half of its length and of its depth (72, 20), H: its height (32)
   KnitRoom {chair}                                 a room with shelves of wool, hats on hooks, a window and a rug; chair: 0 = without the armchair and the basket
   KnitChair {who, tone}                            a person in an armchair who knits a striped blanket and looks to the left; who: a Figure, tone: the colour of the chair
   FoldedBlanket {}                                 a folded blanket with stripes
   ClothBag {full}                                  a cloth bag with two handles; full: 1 = a blanket and a paper look out of it
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var WOOL = { teal: '#5E9698', blue: '#8DA3C4', navy: '#4D659A', plum: '#A394B8', olive: '#8E9F66', brick: '#C07F6E', sand: '#D9C3A6', sage: '#93AB90' };
  // a ball of wool; c: teal, blue, navy, plum, olive, brick, sand, sage or a hex value; r: its radius (8)
  K.YarnBall = function (x, y, o) {
    o = o || {}; var R = o.r || 8, c = WOOL[o.c] || o.c || WOOL.teal, d = mix(c, '#2B3A5C', .34), l = mix(c, '#FFFFFF', .4), g = P.rg(x - R * .35, y - R * 1.4, R * 1.7, [[0, l], [.5, c], [1, mix(c, '#2B3A5C', .2)]]), cy = y - R, A = function (a, q, col) { return '<g transform="rotate(' + a + ' ' + n(x) + ' ' + n(cy) + ')">' + ln('M' + n(x - R * .9) + ',' + n(cy - R * q * .5) + ' Q' + n(x) + ',' + n(cy + R * q) + ' ' + n(x + R * .9) + ',' + n(cy - R * q * .5), col, Math.max(.6, R * .085), .75) + '</g>'; };
    return '<defs>' + g.d + '</defs>' + (o.flat ? '' : P.shade(x, y - R * .3, -R * .6, R * .6, -R * .6, R * .6, 0, .24)) + '<circle cx="' + n(x) + '" cy="' + n(cy) + '" r="' + R + '" fill="url(#' + g.id + ')" stroke="' + d + '" stroke-width="' + n(Math.max(.6, R * .07)) + '"/>' + A(-28, .62, d) + A(-28, .2, d) + A(-28, -.24, d) + A(58, .5, l) + A(58, .1, l);
  };
  // a round basket with three balls of wool and two needles; c: a list of three colours
  K.WoolBasket = function (x, y, o) {
    o = o || {}; var c = o.c || ['brick', 'sand', 'blue'], s = P.shadow(x, y, -11, 11, -11, 11) + P.cyl(x, y, 0, 0, 12, 0, 15, { t: '#CDB38E', l: '#DCC6A4', r: '#AE9068' }, { r0: 10, in: '#8D7455' });
    s += ln('M' + n(x + 3) + ',' + n(y - 17) + ' L' + n(x + 13) + ',' + n(y - 39) + ' M' + n(x - 1) + ',' + n(y - 17) + ' L' + n(x + 4) + ',' + n(y - 42), '#A98862', 1.4) + '<circle cx="' + n(x + 13) + '" cy="' + n(y - 39) + '" r="1.6" fill="#8A6A48"/><circle cx="' + n(x + 4) + '" cy="' + n(y - 42) + '" r="1.6" fill="#8A6A48"/>';
    return s + K.YarnBall(x - 5, y - 12, { r: 7, c: c[0], flat: 1 }) + K.YarnBall(x + 6, y - 12.5, { r: 6.6, c: c[1], flat: 1 }) + K.YarnBall(x + .5, y - 9, { r: 6.4, c: c[2], flat: 1 }) + ln('M' + n(x - 11.6) + ',' + n(y - 13.4) + ' A12,6 0 0 0 ' + n(x + 11.6) + ',' + n(y - 13.4), '#B79A72', 2.4);
  };
  // one knitted hat from the front, 100 wide and 106 high, around the middle of its lower edge
  function hat(o) {
    var c = WOOL[o.c] || o.c || WOOL.teal, d = mix(c, '#2B3A5C', .42), l = mix(c, '#FFFFFF', .36), s = '', i, g = P.lin(-46, 46, [[0, mix(c, '#2B3A5C', .16)], [.4, mix(c, '#FFFFFF', .12)], [.7, c], [1, mix(c, '#2B3A5C', .2)]]), h = P.lin(-49, 49, [[0, mix(c, '#2B3A5C', .06)], [.4, mix(c, '#FFFFFF', .34)], [.75, mix(c, '#FFFFFF', .12)], [1, mix(c, '#2B3A5C', .14)]]), w = o.far ? 2 : 1.3;
    s += '<defs>' + g.d + h.d + '</defs>' + (o.flat ? '' : '<ellipse cx="3" cy="0" rx="50" ry="8" fill="#1B2B4D" fill-opacity=".2" filter="url(#soft2)"/>');
    if (o.pom !== 0) { var p = P.rg(-5, -98, 24, [[0, '#FFFFFF'], [.6, '#F1ECE3'], [1, '#D3CABB']]), a = ''; for (i = 0; i < 20; i++) { var t = i * Math.PI / 10, q = i % 2 ? 16.4 : 14.6; a += (i ? ' L' : 'M') + n(q * Math.cos(t)) + ',' + n(-93 + q * Math.sin(t)); } s += '<defs>' + p.d + '</defs><path d="' + a + ' Z" fill="url(#' + p.id + ')" stroke="#A99E8C" stroke-width="' + w + '" stroke-linejoin="round"/>' + (o.far ? '' : ln('M-8,-98 l3,3 M2,-103 l1,4 M7,-94 l-4,1 M-3,-90 l1,-4 M-9,-89 l3,-2 M5,-86 l-2,-3', '#B9AE9C', 1)); }
    s += '<path d="M-44,-20 C-47,-56 -30,-82 0,-82 C30,-82 47,-56 44,-20 Z" fill="url(#' + g.id + ')" stroke="' + d + '" stroke-width="' + w + '"/>';
    if (!o.far) {
      for (i = -3; i <= 3; i++) s += ln('M' + n(i * 12.6) + ',-24 Q' + n(i * 13.6) + ',-58 ' + n(i * 3.4) + ',-80', d, 1, .34);
      for (i = -3; i < 3; i++) for (var j = 0; j < 6; j++) { var f = 1 - Math.pow(j / 7.2, 2.4), X = (i + .5) * 13 * f, Y = -30 - j * 8.4, z = 3.6 * f; s += ln('M' + n(X - z) + ',' + n(Y - 3.4) + ' L' + n(X) + ',' + n(Y) + ' L' + n(X + z) + ',' + n(Y - 3.4), j === 2 || j === 3 ? '#FFFFFF' : l, 1.5, j === 2 || j === 3 ? .85 : .6); }
    }
    s += '<path d="M-45,-27 Q0,-20 45,-27 Q50,-27 50,-21 L49,-4 Q48.6,1 44,1.4 Q0,7 -44,1.4 Q-48.6,1 -49,-4 L-50,-21 Q-50,-27 -45,-27 Z" fill="url(#' + h.id + ')" stroke="' + d + '" stroke-width="' + w + '"/>';
    for (i = -7; i <= 7; i++) if (!o.far || i % 3 === 0) s += ln('M' + n(i * 6.1) + ',' + n(-22.4 - Math.abs(i) * .3) + ' V' + n(2.4 - Math.abs(i) * .3), d, 1, .34);
    if (o.torn) s += '<path d="M22,3.6 L19,-8 L24,-16 L20,-26 L26,-38 L25,-50 L33,-39 L31,-27 L36,-17 L31,-8 L34,2.6 Z" fill="#FBFAF7" stroke="' + d + '" stroke-width="1.6" stroke-linejoin="round"/>' + ln('M22,-16 h5 M20,-8 h6 M35,-17 h-5 M31,-27 h-5 M20,-26 h5 M26,-38 h3 M32,-38 h-3', d, 1.3);
    if (o.buttons) { var bt = function (x, y) { return '<circle cx="' + x + '" cy="' + y + '" r="7.4" fill="#C79A6B" stroke="#7F5C3A" stroke-width="1.4"/><circle cx="' + x + '" cy="' + y + '" r="5" fill="none" stroke="#A47A50" stroke-width="1"/><circle cx="' + (x - 1.7) + '" cy="' + y + '" r="1.1" fill="#6B4A2E"/><circle cx="' + (x + 1.7) + '" cy="' + y + '" r="1.1" fill="#6B4A2E"/>'; }; s += bt(-16, -11) + (o.loose ? ln('M16,-13 q5,8 2,15 t3,12', '#F4EFE6', 3) + ln('M16,-13 q5,8 2,15 t3,12', '#8A7A66', 1.3) + ln('M13,-15 l5,4 M18,-15 l-5,4', '#8A7A66', 1.3) + bt(21, 21) : bt(16, -11)); }
    return s;
  }
  // one knitted hat from the front, 100 wide; s: its size; torn: 1 = a broken seam; buttons: 1 = two wooden buttons; loose: 1 = one of them hangs on a thread; pom: 0 = no pompom; far: 1 = without the fine lines
  K.KnitHat = function (x, y, o) { o = o || {}; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + hat(o) + '</g>'; };
  // knitted hats that stand one in the other: the height shows the number; n: how many (5), c: a list of colours, s: the size, d: the step from hat to hat
  K.HatStack = function (x, y, o) { o = o || {}; var s = '', i, m = o.n || 5, z = o.s || .7, d = o.d || z * 15.7, c = o.c || ['teal', 'blue', 'sand', 'plum', 'olive', 'brick']; for (i = 0; i < m; i++) s += K.KnitHat(x + [0, 1.4, -1, .6, -1.6][i % 5], y - i * d, { s: z, c: c[i % c.length], flat: i > 0, pom: i === m - 1 ? 1 : 0, far: i < m - 1 }); return s; };
  // a long wooden table with nothing on it; U, V: half of its length and of its depth (72, 20), H: its height (32)
  K.LongTable = function (x, y, o) { o = o || {}; var U = o.U || 72, V = o.V || 20, H = o.H || 32, s = P.shadow(x, y, -U, U, -V, V), L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }; [[-U + 4, V - 8], [U - 8, V - 8], [-U + 4, -V + 4], [U - 8, -V + 4]].forEach(function (p) { s += box(x, y, p[0], p[0] + 4, p[1], p[1] + 4, 0, H - 3, L); }); return s + box(x, y, -U, U, -V, V, H - 4, H, OAK); };
  // a room with shelves of wool, hats on hooks, a window and a rug; chair: 0 = without the armchair and the basket
  K.KnitRoom = function (x, y, o) {
    o = o || {}; var U = 118, V = 76, H = 100, g, w, s, i, j, cs = ['teal', 'blue', 'sand', 'brick', 'plum', 'olive', 'navy', 'sage'], q;
    g = r(-92, 14, 78, 66, '#E9DDCD', { s: 1, rx: 1.4 }) + [0, 1, 2].map(function (a) { return r(-89, 17 + a * 21, 72, 18, '#C9B494', { rx: 1 }); }).join('');
    for (i = 0; i < 3; i++) for (j = 0; j < 5; j++) g += K.YarnBall(-81.6 + j * 14.2, 34.6 + i * 21, { r: 6.4, c: cs[(i * 3 + j * 2 + (j > 2 ? 1 : 0)) % 8], flat: 1 });
    g += r(18, 16, 60, 44, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M19,59 V47 h10 v-6 h9 v9 h12 v-12 h10 v7 h17 V59 Z" fill="#BCD0DD"/><path d="M48,16 V60" stroke="#F7F5F1" stroke-width="2.4"/>' + r(15, 60, 66, 2.8, '#fff', { s: 1 });
    w = r(-50, 22, 78, 5, '#C9B08F', { s: 1, rx: 1 }) + [['brick', -38], ['blue', -11], ['sand', 16]].map(function (a) { return ln('M' + a[1] + ',26 v6', '#8A6A48', 1.6) + '<g transform="translate(' + a[1] + ' 53) scale(.21)">' + hat({ c: a[0], far: 1, flat: 1 }) + '</g>'; }).join('');
    s = P.room(x, y, U, V, H, T.teal, g, w, [-62, 74, -50, 30]);
    if (o.chair !== 0) { q = Q(x, y, -88, 34); s += K.Armchair(q[0], q[1], { empty: 1, tone: 'brick' }); q = Q(x, y, -92, -8); s += K.WoolBasket(q[0], q[1]); }
    return s;
  };
  // a person in an armchair who knits a striped blanket and looks to the left; who: a Figure, tone: the colour of the chair
  K.KnitChair = function (x, y, o) {
    o = o || {};
    var c = T[o.tone || 'teal'], s = P.shadow(x, y, -17, 17, -16, 16) + box(x, y, -16, 16, -13, 14, 3, 17, { t: c.t, l: c.m, r: c.d }) + box(x, y, -16, 16, 8, 15, 17, 54, { t: c.t, l: c.g, r: c.d }) + box(x, y, -18, -13, -13, 9, 3, 27, { t: c.t, l: c.m, r: c.d });
    var f = '<g transform="translate(-1 17)">' + K.Figure(0, 0, Object.assign({ pose: 'type' }, o.who, { sit: 'legs' })) + '</g>', cs = ['teal', 'sand', 'blue', 'brick', 'plum', 'sand', 'teal', 'blue', 'sand'], i, N = cs.length, b = '', id = P.newId();
    // the blanket: from the needles over the knees and down to the floor
    var out = 'M5,-24 Q14,-27 24,-25 Q29,-22 29.4,-14 L30.5,6 Q31,11 27,12.4 Q16,16 7,13.4 Q3.6,12.6 3.6,8 L4,-14 Z';
    for (i = 0; i < N; i++) { var a = -26 + i * 4.7; b += '<path d="M0,' + n(a) + ' Q16,' + n(a - 2 + i * .55) + ' 34,' + n(a + .6) + ' V' + n(a + 5.6) + ' Q16,' + n(a + 3 + i * .55) + ' 0,' + n(a + 5) + ' Z" fill="' + WOOL[cs[i]] + '"/>'; }
    f += '<defs><clipPath id="' + id + '"><path d="' + out + '"/></clipPath></defs><path d="' + out + '" fill="none" stroke="#5B6B88" stroke-width="1.6" stroke-linejoin="round"/><g clip-path="url(#' + id + ')">' + b + '<path d="M20,-26 Q25,-8 24,14 L34,14 V-28 Z" fill="#1F2A44" fill-opacity=".1"/><path d="M8,-20 Q6,0 8,14" stroke="#FFFFFF" stroke-opacity=".35" stroke-width="2" fill="none"/></g>';
    f += ln('M8,-22.6 L27,-31 M25,-22.6 L9.6,-31.6', '#8A6A48', 1.5) + '<circle cx="27" cy="-31" r="1.3" fill="#8A6A48"/><circle cx="9.6" cy="-31.6" r="1.3" fill="#8A6A48"/>';
    return s + '<g transform="translate(' + n(x) + ' ' + n(y - 2) + ') scale(-1 1)">' + f + '</g>' + box(x, y, 13, 18, -13, 9, 3, 27, { t: c.t, l: c.m, r: c.d });
  };
  // a folded blanket with stripes
  K.FoldedBlanket = function (x, y, o) {
    o = o || {}; var i, s = P.shadow(x, y, -21, 21, -15, 15), L = [['blue', 0], ['sand', 1], ['teal', 2], ['brick', 3]], z = 0;
    for (i = 0; i < 4; i++) { var c = WOOL[L[i][0]]; s += box(x, y, -20 + i * .4, 20 - i * .4, -14, 14, z, z + 5, { t: mix(c, '#FFFFFF', .2), l: c, r: mix(c, '#2B3A5C', .22) }); z += 5; }
    s += [['blue', -14], ['sand', -7], ['teal', 0], ['plum', 7]].map(function (q) { var a = Q(x, y, q[1], -13.4, z + .2), b = Q(x, y, q[1] + 4, -13.4, z + .2), c1 = Q(x, y, q[1] + 4, 13.4, z + .2), d = Q(x, y, q[1], 13.4, z + .2); return '<path d="M' + a.map(n) + ' L' + b.map(n) + ' L' + c1.map(n) + ' L' + d.map(n) + ' Z" fill="' + WOOL[q[0]] + '"/>'; }).join('');
    return s;
  };
  // a cloth bag with two handles; full: 1 = a blanket and a paper look out of it
  K.ClothBag = function (x, y, o) {
    o = o || {}; var C = { t: '#D9CDB8', l: '#EFE6D6', r: '#CDBFA6' }, a = Q(x, y, -19, 9, 30), b = Q(x, y, 13, 9, 30), h = function (v, c) { var p = Q(x, y, -9, v, 30), q = Q(x, y, 9, v, 30); return ln('M' + n(p[0]) + ',' + n(p[1]) + ' C' + n(p[0] + 1) + ',' + n(p[1] - 26) + ' ' + n(q[0] - 1) + ',' + n(q[1] - 28) + ' ' + n(q[0]) + ',' + n(q[1]), c, 2.6); };
    var s = P.shadow(x, y, -19, 19, -10, 10) + h(10, '#B7A586');
    s += box(x, y, -19, 19, -10, 10, 0, 28, C) + box(x, y, -17, 17, -8.4, 8.4, 28, 28.4, { t: '#8F7D60', l: '#8F7D60', r: '#8F7D60' });
    if (o.full) s += box(x, y, -15, 15, -7, 7, 26, 33, { t: WOOL.sand, l: WOOL.teal, r: '#4C7C7E' }) + box(x, y, -15, 15, -7, 7, 33, 38, { t: WOOL.blue, l: WOOL.brick, r: '#A3695A' }) + (function () { var p = Q(x, y, 4, 5, 36); return '<g transform="' + P.onU(x, y, 5, 36) + '"><rect x="0" y="-13" width="13" height="16" rx="1" fill="#FFFDF5" stroke="#B9A888" stroke-width=".8"/>' + ln('M2.4,-9 h5 M2.4,-5.6 h5 M2.4,-2.2 h5', '#8793AC', 1) + ln('M9,-9.4 l1,1 l1.8,-2.2 M9,-6 l1,1 l1.8,-2.2', '#5C8A67', .9) + '</g>'; })();
    return s + '<g transform="' + P.onU(x, y, -10, 28) + '"><circle cx="0" cy="13" r="6.6" fill="' + WOOL.teal + '"/>' + ln('M-5.6,10.4 q5.6,5 11,-.6 M-6,14 q6,5 12,-.6 M-3,7.6 q-3,6 1,11', '#D5E6E5', .9) + '</g>' + h(-10, '#CDBFA6');
  };
})();
