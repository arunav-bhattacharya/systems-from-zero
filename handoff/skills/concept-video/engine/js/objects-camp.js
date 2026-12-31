/* iso-objects 811d6a1b70fa: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A camp of a youth group: a meadow, a large tent, its bag and its parts, in the style of pro.js. PRO.K:
   CampMeadow {store}             a meadow on a base with trees, and a store hut at its left with an open front: the help pages of a bot, where the search takes texts; store: 0 = no hut
   CampHut                        the store hut alone
   CampTent {state, ropes, hold}  a large tent: the answer of a model. state: up, lean (it hangs to one side), down (it lies on the ground); ropes: 1 = with ropes; hold: 'pegs' (default), 'stones' (a right answer by luck), 0
   CampBag {open, c}              a long kit bag: the texts in the prompt; open: 1 = its top is open and empty
   CampPoles, CampCloth, CampPegs, CampRopes   the four parts of the tent: poles in a bundle, the folded cloth, six pegs, a coil of rope: the texts that a question needs
   CampBall, CampRadio            a football and an old radio: texts that nobody needs
   CampStone {s}                  a large stone from a meadow
   CampStorm {w, h}               a dark cloud with rain, (x, y) is the middle of the cloud: a change that shows a weak place
   Loaded after objects-clinic.js. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, box = P.box, onU = P.onU, r = P.r, n = P.n, shadow = P.shadow, mix = P.mix, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R === undefined ? 2 : R }); };
  var GRASS = { t: '#DCE6DA', l: '#B9C9B4', r: '#93AB90' }, WOOD = { t: '#DDC3A0', l: '#C7A67F', r: '#A98862' }, CL = '#A3B8D8', BAG = { t: '#BBAECB', l: '#A394B8', r: '#84749B' }, ROPE = '#C9AE86', ROPED = '#8C7252';
  // a rod or a rope: a dark edge, its colour, and a light line for a thick one
  function rod(d, c, w, e) { return line(d, e || mix(c, '#2B3A5C', .45), w + 1.2) + line(d, c, w) + (w > 2.4 ? g('translate(' + n(-w * .12) + ' ' + n(-w * .2) + ')', line(d, mix(c, '#FFFFFF', .55), w * .26)) : ''); }
  function P3(x, y) { var q = function (u, v, z) { var a = Q(x, y, u, v, z); return n(a[0]) + ',' + n(a[1]); }; return q; }
  function soft(x, y, rx, ry, k) { return '<ellipse cx="' + n(x + 2) + '" cy="' + n(y + 2) + '" rx="' + rx + '" ry="' + ry + '" fill="#1B2B4D" fill-opacity="' + (k || .24) + '" filter="url(#soft2)"/>'; }
  function shape(d, f, w) { return '<path d="' + d + '" fill="' + f + '" stroke="' + mix(f, '#2B3A5C', .42) + '" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"/>'; }

  function stone(x, y, s) {
    var G = P.rg(x - 4 * s, y - 11 * s, 17 * s, [[0, '#E4E4E3'], [.5, '#BFC2C6'], [1, '#8F959F']]), p = function (a, b) { return n(x + a * s) + ',' + n(y + b * s); };
    return soft(x, y, 12 * s, 5 * s) + '<defs>' + G.d + '</defs><path d="M' + p(-11, -1) + ' Q' + p(-13, -7) + ' ' + p(-7, -10.6) + ' Q' + p(-2, -14.4) + ' ' + p(4, -11.6) + ' Q' + p(11.6, -9) + ' ' + p(11.4, -2) + ' Q' + p(10, 3.4) + ' ' + p(0, 3.6) + ' Q' + p(-9, 3.6) + ' ' + p(-11, -1) + ' Z" fill="url(#' + G.id + ')" stroke="#6F7683" stroke-width="' + n(.8 * Math.min(1, s)) + '"/>' + line('M' + p(-5, -8.6) + ' Q' + p(0, -11.4) + ' ' + p(4, -9.2), '#fff', 1.2 * s, .6);
  }
  K.CampStone = function (x, y, o) { return stone(x, y, (o || {}).s || 1); };
  function peg(x, y) { return line('M' + n(x) + ',' + n(y + 1.6) + ' L' + n(x - 1.8) + ',' + n(y - 5.4) + ' l3,-.6', '#5E6B85', 2.2); }
  function tree(x, y, s) {
    var c = [[-9, -34, 12], [9, -35, 12], [0, -48, 13], [0, -36, 12]];
    return soft(x + 4, y, 15 * s, 6 * s, .2) + rod('M' + n(x) + ',' + y + ' V' + n(y - 26 * s), '#A88A6C', 4.4 * s) + c.map(function (b) { return '<circle cx="' + n(x + b[0] * s) + '" cy="' + n(y + b[1] * s) + '" r="' + n((b[2] + .8) * s) + '" fill="#64845F"/>'; }).join('') + c.map(function (b) { var q = P.rg(x + (b[0] - 5) * s, y + (b[1] - 6) * s, b[2] * 1.7 * s, [[0, '#BCD2B6'], [.5, '#95B190'], [1, '#789873']]); return '<defs>' + q.d + '</defs><circle cx="' + n(x + b[0] * s) + '" cy="' + n(y + b[1] * s) + '" r="' + n(b[2] * s) + '" fill="url(#' + q.id + ')"/>'; }).join('');
  }

  // the hut: its front is one wide opening with two shelves
  function hut(x, y) {
    var U = 46, V = 30, H = 78, f = '', i, q = P3(x, y), s = shadow(x, y, -U, U, -V, V) + box(x, y, -U, U, -V, V, 0, H, { t: '#E2CCAC', l: '#CDAE88', r: '#B08E68' }, { R: 2.4, f: 0 }), bag = function (a, b, w, c) { return pr(a, b, w, 9, c, 3.4) + line('M' + (a + w * .3) + ',' + (b + 1) + ' q' + n(w * .2) + ',-5 ' + n(w * .4) + ',0', mix(c, '#2B3A5C', .4), 1); };
    f = pr(-36, 12, 72, 66, '#F3EADB', 2.4) + pr(-32, 16, 64, 62, '#6B5A48', 1.6);
    f += r(-32, 37, 64, 3, '#C9A87C', {}) + r(-32, 58, 64, 3, '#C9A87C', {});
    f += bag(-29, 28, 18, '#A394B8') + bag(-7, 28, 18, '#A394B8') + bag(14, 28, 15, '#8DA3C4') + pr(-29, 49, 15, 9, CL, 2) + pr(-11, 49, 15, 9, CL, 2);
    f += [0, 1].map(function (j) { var a = 13 + j * 11; return '<ellipse cx="' + a + '" cy="53.6" rx="4.6" ry="4.2" fill="none" stroke="' + ROPE + '" stroke-width="2.4"/>'; }).join('') + pr(-28, 64, 22, 14, '#D9BE9A', 2) + bag(0, 69, 20, '#A394B8');
    for (i = 0; i < 3; i++) f += line('M' + (24 + i * 3) + ',77 V' + (62 - i), '#B7C1D2', 1.6);
    s += g(onU(x, y, -V, H), f) + g(P.onV(x, y, U, H), [-20, -10, 0, 10, 20].map(function (a) { return line('M' + a + ',4 V' + (H - 1), '#8D6E4E', .7, .6); }).join(''));
    return s + P.roof(x, y, U, V, H, 26, { t: '#B9C4D6', m: '#8C9AB4', d: '#74829E' }, '#B08E68', { e: 6, th: 3.8, rows: 5 });
  }

  K.CampHut = function (x, y) { return hut(x, y); };

  P.CAMP = { U: 178, V: 106 };
  K.CampMeadow = function (x, y, o) {
    o = o || {}; var U = P.CAMP.U, V = P.CAMP.V, b = P.base(U, V), s = shadow(x, y + b, -U, U, -V, V) + box(x, y, -U, U, -V, V, -b, 0, GRASS, { R: 18, f: 3 }), q, at = function (u, v) { return Q(x, y, u, v); };
    s += '<path d="' + P.ringD(x, y, -U + 14, U - 14, -V + 12, V - 12, 20, .1) + '" fill="#E4ECE0"/>';
    [[-40, 60], [-20, -80], [40, 70], [120, -70], [150, 30], [-150, -30], [80, -92], [-100, -84], [10, 20], [160, -30]].forEach(function (a) { q = at(a[0], a[1]); s += line('M' + n(q[0] - 3) + ',' + n(q[1]) + ' l-2,-5 M' + n(q[0]) + ',' + n(q[1]) + ' v-6.4 M' + n(q[0] + 3) + ',' + n(q[1]) + ' l2,-5', '#8FAA8B', 1.3); });
    [[-20, 88, 1.15], [24, 90, 1], [70, 86, 1.2], [118, 88, 1.02], [158, 78, 1.15]].forEach(function (a) { q = at(a[0], a[1]); s += tree(q[0], q[1], a[2]); });
    if (o.store !== 0) { q = at(-112, 44); s += hut(q[0], q[1]); }
    return s;
  };

  K.CampTent = function (x, y, o) {
    o = o || {}; var U = 58, V = 42, W = 20, st = o.state || 'up', q = P3(x, y), m = CL, side = mix(m, '#2B3A5C', .15), lt = mix(m, '#FFFFFF', .45), s = '', i, dk = mix(m, '#2B3A5C', .5), up = st === 'up', hold = o.hold === undefined ? 'pegs' : o.hold;
    if (st === 'down') {
      s = shadow(x, y, -U, U, -V + 4, V - 6) + rod('M' + q(-40, 30, 4) + ' L' + q(-74, 34, 26), '#C6CFDD', 3);
      s += shape('M' + q(-66, -30, 0) + ' Q' + q(-74, 4, 10) + ' ' + q(-50, 24, 14) + ' Q' + q(-32, 36, 26) + ' ' + q(-6, 30, 18) + ' Q' + q(20, 30, 34) + ' ' + q(44, 28, 14) + ' Q' + q(70, 28, 6) + ' ' + q(68, 2, 0) + ' Q' + q(72, -20, 0) + ' ' + q(56, -34, 0) + ' Q' + q(40, -46, 0) + ' ' + q(16, -38, 0) + ' Q' + q(-10, -50, 0) + ' ' + q(-34, -40, 0) + ' Q' + q(-54, -46, 0) + ' ' + q(-66, -30, 0) + ' Z', m, 1.2);
      s += '<path d="M' + q(-58, -14, 8) + ' Q' + q(-44, 16, 20) + ' ' + q(-28, 24, 24) + ' Q' + q(-10, 22, 20) + ' ' + q(-14, -4, 12) + ' Q' + q(-36, -20, 6) + ' ' + q(-58, -14, 8) + ' Z M' + q(4, 0, 12) + ' Q' + q(16, 24, 30) + ' ' + q(36, 22, 18) + ' Q' + q(34, 0, 10) + ' ' + q(4, 0, 12) + ' Z" fill="' + lt + '" fill-opacity=".75"/><path d="M' + q(-14, -4, 12) + ' Q' + q(-6, 14, 16) + ' ' + q(4, 0, 12) + ' Q' + q(0, -22, 4) + ' ' + q(14, -37, 1) + ' Q' + q(-8, -30, 2) + ' ' + q(-14, -4, 12) + ' Z M' + q(36, 22, 18) + ' Q' + q(52, 6, 8) + ' ' + q(66, 2, 1) + ' Q' + q(70, -18, 0) + ' ' + q(54, -33, 0) + ' Q' + q(48, -8, 6) + ' ' + q(36, 22, 18) + ' Z" fill="' + side + '"/>';
      s += line('M' + q(-50, -38, 1) + ' Q' + q(-44, -20, 8) + ' ' + q(-30, -8, 10) + ' M' + q(30, -40, 1) + ' Q' + q(26, -18, 8) + ' ' + q(34, -2, 10), dk, 1.1, .5);
      return s + rod('M' + q(18, -10, 16) + ' L' + q(78, -36, 5), '#C6CFDD', 3) + (hold ? [[-34, -46], [16, -44], [62, -36]].map(function (a) { a = Q(x, y, a[0], a[1]); return peg(a[0], a[1]); }).join('') : '');
    }
    var A = up ? [-U, 0, 88] : [-U + 30, -14, 74], B = up ? [U, 0, 88] : [U + 30, -20, 60], e0 = up ? [-U - 1, -V - 5, W - 2] : [-U + 12, -V - 8, W - 7], e1 = up ? [U + 2, -V - 5, W - 2] : [U + 14, -V - 14, 9], eb = up ? [U + 2, V + 5, W - 2] : [U + 12, V - 6, W + 2], mid = up ? 86 : 54, Z = function (a) { return q(a[0], a[1], a[2]); }, L = function (a, b, k) { return [a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k]; };
    s = shadow(x, y, -U, U, -V, V) + (o.ropes ? line('M' + Z(eb) + ' L' + q(U + 8, V + 26, 0) + ' M' + Z(A) + ' L' + q(-U - 34, 4, 0), ROPED, 1.5) + (hold === 'stones' ? [[U + 8, V + 27], [-U - 36, 4]].map(function (a) { a = Q(x, y, a[0], a[1]); return stone(a[0], a[1] + 1, .8); }).join('') : [[U + 8, V + 26], [-U - 34, 4]].map(function (a) { a = Q(x, y, a[0], a[1]); return peg(a[0], a[1]); }).join('')) : '');
    // the open end: the inside, the pole, two flaps
    s += shape('M' + q(U, V, 0) + ' L' + Z(eb) + ' L' + Z(B) + ' L' + Z(e1) + ' L' + q(U, -V, 0) + ' Z', side, 1.2);
    s += '<path d="M' + q(U, 22, 0) + ' Q' + Z(L([U, 8, 40], B, .3)) + ' ' + Z(L([U, 0, 0], B, .86)) + ' Q' + Z(L([U, -8, 40], B, .3)) + ' ' + q(U, -22, 0) + ' Z" fill="#56637F"/>' + rod('M' + q(U, 0, 0) + ' L' + Z(L([U, 0, 0], B, .84)), '#C6CFDD', 2.6);
    s += line('M' + q(U, 22, 0) + ' Q' + Z(L([U, 8, 40], B, .3)) + ' ' + Z(L([U, 0, 0], B, .86)) + ' Q' + Z(L([U, -8, 40], B, .3)) + ' ' + q(U, -22, 0), mix(m, '#FFFFFF', .5), 1.6);
    // the low wall, then the long side of the roof
    s += shape('M' + q(-U, -V, 0) + ' L' + q(U, -V, 0) + ' L' + Z(e1) + ' L' + Z(e0) + ' Z', side, 1);
    var c1 = L(e1, B, .5), c0 = L(e0, A, .5), k = up ? 3 : 12; c1[2] -= k; c0[2] -= k;
    s += shape('M' + Z(e0) + ' Q' + q((e0[0] + e1[0]) / 2, e0[1] + (up ? 1 : -3), (e0[2] + e1[2]) / 2 - (up ? 2 : 8)) + ' ' + Z(e1) + ' Q' + Z(c1) + ' ' + Z(B) + ' Q' + q((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, mid - 2) + ' ' + Z(A) + ' Q' + Z(c0) + ' ' + Z(e0) + ' Z', m, 1.2);
    var a2 = L(A, e0, .2), b2 = L(B, e1, .2), dn = up ? 2 : 12; s += '<path d="M' + Z(A) + ' Q' + q((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, mid - 2) + ' ' + Z(B) + ' L' + Z(b2) + ' Q' + q((a2[0] + b2[0]) / 2, (a2[1] + b2[1]) / 2, (a2[2] + b2[2]) / 2 - dn) + ' ' + Z(a2) + ' Z" fill="' + lt + '" fill-opacity=".75"/>';
    [.33, .67].forEach(function (t) { var a = L(A, B, t), b = L(e0, e1, t), c = L(a, b, .5); a[2] -= up ? 1 : 6; c[2] -= up ? 2 : 12; b[2] -= up ? .5 : 3; s += line('M' + Z(a) + ' Q' + Z(c) + ' ' + Z(b), dk, 1, .5); });
    if (!up) s += line('M' + Z(L(A, e0, .3)) + ' Q' + q(4, -30, 28) + ' ' + Z(L(e0, e1, .62)) + ' M' + Z(L(B, e1, .35)) + ' Q' + q(26, -32, 24) + ' ' + Z(L(e0, e1, .4)), dk, 1.2, .5);
    s += rod('M' + Z(A) + ' L' + q(A[0], A[1], A[2] + 7), '#C6CFDD', 2.4) + rod('M' + Z(B) + ' L' + q(B[0], B[1], B[2] + 7), '#C6CFDD', 2.4);
    // ropes and what holds them; without ropes the cloth has pegs at its foot
    var F = [[-U, -V - 28], [0, -V - 28], [U, -V - 28]];
    if (o.ropes) { s += line(F.map(function (f, i) { return 'M' + Z(L(e0, e1, i / 2)) + ' L' + q(f[0], f[1], 1); }).join(' ') + ' M' + Z(B) + ' L' + q(U + 42, -4, 1), ROPED, 1.5); F.push([U + 42, -4]); } else F = [[-U, -V - 3], [-20, -V - 3], [20, -V - 3], [U, -V - 3]];
    if (hold) F.forEach(function (f) { var a = Q(x, y, f[0], f[1]); s += hold === 'stones' ? stone(a[0], a[1] + 2, 1) : peg(a[0], a[1]); });
    if (hold === 'stones') [[-30, -V - 4, .8], [30, -V - 4, .86], [U + 4, 32, .8]].forEach(function (f) { var a = Q(x, y, f[0], f[1]); s += stone(a[0], a[1] + 1, f[2]); });
    return s;
  };

  K.CampBag = function (x, y, o) {
    o = o || {}; var c = o.c || BAG, U = 30, V = 13, H = 21, q = P3(x, y), s = shadow(x, y, -U, U, -V, V) + box(x, y, -U, U, -V, V, 0, H, c, { R: 9, f: o.open ? 1.6 : 6 }), d = c.r, st = mix(c.r, '#2B3A5C', .25);
    if (o.open) s += P.well(x, y, -U + 3.4, U - 3.4, -V + 3.2, V - 3.2, H, 11, 7, '#6C5F82', '#8E80A3') + line('M' + q(-10, 13, 21) + ' Q' + q(-8, 17, 33) + ' ' + q(2, 17, 33) + ' T' + q(10, 13, 21), st, 2.4);
    else s += line('M' + q(-22, 0, H + .4) + ' L' + q(22, 0, H + .4), '#F1EDF6', 1.6) + line('M' + q(-10, 3, H) + ' Q' + q(-8, 3, H + 12) + ' ' + q(1, 3, H + 12) + ' T' + q(12, 3, H), st, 2.4);
    s += line('M' + q(-13, -V, 1) + ' V' + n(Q(x, y, -13, -V, H - (o.open ? 1 : 5))[1]) + ' M' + q(13, -V, 1) + ' V' + n(Q(x, y, 13, -V, H - (o.open ? 1 : 5))[1]), d, 3.4) + g(onU(x, y, -V, H), pr(-7, 8, 14, 7, '#F1EDF6', 2));
    return s + line('M' + q(-13, -V, H - 3) + ' Q' + q(-9, -V - 3, H - 14) + ' ' + q(0, -V - 3, H - 14) + ' T' + q(13, -V, H - 3), st, 2.4);
  };

  K.CampPoles = function (x, y) {
    var q = P3(x, y), s = P.shade(x, y, -36, 36, -7, 7, 0, .26), i; [[4.5, 2], [-4.5, 2], [0, 2.4], [2.4, 5.6], [-2.4, 5.6]].forEach(function (a, i) { s += rod('M' + q(-36 + i * 1.4, a[0], a[1]) + ' L' + q(36 - i, a[0], a[1]), '#CBD3E0', 4); });
    [-20, 20].forEach(function (u) { s += line('M' + q(u, 6.6, 3) + ' Q' + q(u, 2, 11) + ' ' + q(u, -4, 8) + ' T' + q(u, -7, 1.6), '#5E6B85', 3.4); }); return s;
  };
  K.CampCloth = function (x, y) {
    var s = shadow(x, y, -20, 20, -14, 14), i, c = { t: mix(CL, '#FFFFFF', .4), l: CL, r: mix(CL, '#2B3A5C', .2) }; for (i = 0; i < 3; i++) s += box(x, y, -20 + i * .7, 20 - i * .7, -14 + i * .5, 14 - i * .5, i * 6, i * 6 + 6, c, { R: 5, f: 2.6 });
    return s + line('M' + P3(x, y)(-2, -13.6, 0) + ' L' + P3(x, y)(-2, -13, 17) + ' L' + P3(x, y)(-2, 13, 18), '#5E6B85', 2.2);
  };
  K.CampPegs = function (x, y) {
    var s = P.shade(x, y, -15, 17, -14, 14, 0, .2), i, q = P3(x, y); for (i = 5; i >= 0; i--) { var v = -13 + i * 5.2, k = (i % 2) * 3; s += rod('M' + q(-15 + k, v, 1.4) + ' L' + q(14 + k, v, 1.4), '#A9B5C9', 2.6) + rod('M' + q(-15 + k, v, 1.4) + ' q1,-5 5,-3.6', '#A9B5C9', 2.2); } return s;
  };
  K.CampRopes = function (x, y) {
    var s = soft(x, y + 1, 26, 12, .18), i; s += rod('M' + n(x + 14) + ',' + n(y + 4) + ' q12,2 14,8 q2,4 9,3', ROPE, 3.2, ROPED);
    for (i = 0; i < 4; i++) s += '<ellipse cx="' + n(x) + '" cy="' + n(y - i * 3.2) + '" rx="' + (20 - i * .5) + '" ry="' + (9.6 - i * .2) + '" fill="none" stroke="' + ROPED + '" stroke-width="5"/><ellipse cx="' + n(x) + '" cy="' + n(y - i * 3.2) + '" rx="' + (20 - i * .5) + '" ry="' + (9.6 - i * .2) + '" fill="none" stroke="' + mix(ROPE, '#FFFFFF', i * .08) + '" stroke-width="3.6"/>';
    return s + line('M' + n(x - 5) + ',' + n(y - 4) + ' l-2,14 M' + n(x + 1) + ',' + n(y - 3) + ' l-2,14', ROPED, 5.6) + line('M' + n(x - 5) + ',' + n(y - 4) + ' l-2,14 M' + n(x + 1) + ',' + n(y - 3) + ' l-2,14', '#E0CBA8', 4);
  };
  K.CampBall = function (x, y) {
    var R = 13, Y = y - R, id = P.newId(), G = P.rg(x - 5, Y - 6, 22, [[0, '#FFFFFF'], [.55, '#EBEEF4'], [1, '#B4BED0']]), i, s = soft(x, y, 13, 5), pent = function (cx, cy, k, a) { var d = [], j; for (j = 0; j < 5; j++) { var t = a + j * 1.2566; d.push([cx + k * Math.sin(t), cy - k * Math.cos(t)]); } return d; }, sp = '', p = pent(x - 1, Y - 1, 4.8, .1);
    for (i = 0; i < 5; i++) { var t = .1 + i * 1.2566, o = [x - 1 + 13.4 * Math.sin(t), Y - 1 - 13.4 * Math.cos(t)]; sp += '<path d="' + P.poly(pent(o[0], o[1], 5, t + 3.14)) + '" fill="#46536E"/>' + line('M' + n(p[i][0]) + ',' + n(p[i][1]) + ' L' + n(o[0]) + ',' + n(o[1]), '#7E8AA3', .9); }
    return s + '<defs>' + G.d + '<clipPath id="' + id + '"><circle cx="' + n(x) + '" cy="' + n(Y) + '" r="' + R + '"/></clipPath></defs><circle cx="' + n(x) + '" cy="' + n(Y) + '" r="' + R + '" fill="url(#' + G.id + ')"/><g clip-path="url(#' + id + ')">' + sp + '<path d="' + P.poly(p) + '" fill="#46536E"/></g><circle cx="' + n(x) + '" cy="' + n(Y) + '" r="' + R + '" fill="none" stroke="#6C7892" stroke-width="1"/>';
  };
  K.CampRadio = function (x, y) {
    var s = shadow(x, y, -20, 20, -7, 7) + rod('M' + P3(x, y)(14, 4, 27) + ' L' + P3(x, y)(30, 4, 56), '#B7C1D2', 1.6) + box(x, y, -20, 20, -7, 7, 0, 28, { t: '#D9B79C', l: '#B98A6C', r: '#956B50' }, { R: 3.4, f: 2 });
    return s + g(onU(x, y, -7, 28), pr(-17, 5, 34, 19, '#F1E8DA', 2) + '<circle cx="-7.4" cy="14.6" r="7.2" fill="#6B5A48"/><circle cx="-7.4" cy="14.6" r="4.6" fill="none" stroke="#A98B68" stroke-width="1"/><circle cx="-7.4" cy="14.6" r="1.6" fill="#A98B68"/>' + pr(3.4, 8, 11, 5, '#C9D8EA', 1) + '<circle cx="6" cy="18.6" r="2.3" fill="#956B50"/><circle cx="12.4" cy="18.6" r="2.3" fill="#956B50"/>') + line('M' + P3(x, y)(-13, 0, 28) + ' Q' + P3(x, y)(-12, 0, 36) + ' ' + P3(x, y)(-4, 0, 36) + ' T' + P3(x, y)(6, 0, 28), '#6F4E39', 2.4);
  };
  K.CampStorm = function (x, y, o) {
    o = o || {}; var w = o.w || 200, h = o.h || 170, i, d = '', s, a, B = [[-.3, 4, 24], [-.1, -10, 33], [.14, -6, 29], [.33, 6, 21], [0, 8, 24]]; for (i = 0; i < 26; i++) { a = [x - w * .42 + (i % 7) * w * .135 + (i * 5 % 3) * 6, y + 40 + Math.floor(i / 7) * h * .26 + (i * 11 % 7) * h * .036]; d += 'M' + n(a[0]) + ',' + n(a[1]) + ' l-5,14 '; }
    s = line(d, '#7F97BC', 2, .8) + B.map(function (b) { return '<circle cx="' + n(x + b[0] * w) + '" cy="' + n(y + b[1]) + '" r="' + (b[2] + 1) + '" fill="#5E6B85"/>'; }).join('') + '<rect x="' + n(x - w * .36) + '" y="' + (y + 4) + '" width="' + n(w * .74) + '" height="25" rx="12" fill="#8A97B0" stroke="#5E6B85" stroke-width="1"/>';
    return s + B.map(function (b) { var q = P.rg(x + b[0] * w - 6, y + b[1] - 10, b[2] * 1.7, [[0, '#C3CBDA'], [.6, '#9AA6BC'], [1, '#8A97B0']]); return '<defs>' + q.d + '</defs><circle cx="' + n(x + b[0] * w) + '" cy="' + n(y + b[1]) + '" r="' + b[2] + '" fill="url(#' + q.id + ')"/>'; }).join('');
  };
})();
