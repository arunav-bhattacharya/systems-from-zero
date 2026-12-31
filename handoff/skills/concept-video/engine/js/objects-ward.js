/* iso-objects 4c56c1e3f736: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a hospital room with a bed and a clipboard, the room of the ward doctor, crutches, stairs.
   PRO.K: WardRoom, WardBed, WardOffice, WardDesk, OnCrutches, StairStep. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var line = function (d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' opacity="' + o + '"' : '') + '/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var STEEL = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' }, WHITE = { t: '#FFFFFF', l: '#F1F2F6', r: '#DDE1E9' };
  // a clipboard on a wall or a board, 24 wide and 32 high, its top at 0,0
  var clip = function (x, y, pages) { return r(x - 12, y, 24, 32, '#C9B08F', { s: 1, rx: 1.6 }) + (pages ? r(x - 9.6, y + 4, 19.2, 25.6, '#fff', { s: 1, w: .7, rx: .6 }) + line('M' + (x - 6.6) + ',' + (y + 11) + ' h13 m-13,5 h13 m-13,5 h8', '#8DA3C4', 1.4) : '') + r(x - 5, y - 1.6, 10, 5, '#5A6884', { rx: 1.4 }); };

  // the room: a rail with a lamp over the bed, a small cupboard, a wide window
  K.WardRoom = function (x, y) {
    var U = 104, V = 66, H = 92, b, w, s;
    b = r(-94, 20, 92, 9, '#E4E9F2', { s: 1, rx: 2 }) + r(-88, 22.6, 30, 3.8, '#FFF9EC', { s: 1, w: .6, rx: 1.6 }) + '<circle cx="-46" cy="24.6" r="1.7" fill="#5C8A67"/><circle cx="-40" cy="24.6" r="1.7" fill="#8DA3C4"/><circle cx="-34" cy="24.6" r="1.7" fill="#8DA3C4"/>';
    b += '<circle cx="24" cy="24" r="8.6" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' + line('M24,24 V18.6 M24,24 L28,26', '#36425C', 1.5) + r(48, 22, 40, 66, '#EFE7DB', { s: 1 }) + line('M68,22 V88 M64,54 v7 M72,54 v7', '#A38D70', 1.3);
    w = r(-46, 16, 76, 42, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-45,57.5 V46 Q-36,34 -27,44 Q-18,30 -7,43 Q4,34 12,45 Q20,38 29.5,47 V57.5 Z" fill="#B9CFC0"/><path d="M-21,16 V58 M5,16 V58" stroke="#F7F5F1" stroke-width="2"/>' + r(-48, 58, 80, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.blue, b, w, null);
  };
  // the bed along u with its head at the left. o.who: the person in it; o.cast: 1 one leg in plaster on the blanket; o.clip: a clipboard at the foot (0 none, 1 with pages)
  K.WardBed = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -50, 50, -17, 19), h = Q(x, y, -26, 3, 27), i, p, c = { t: '#C3D3E8', l: '#8DA3C4', r: '#6E86AB' }, wh = [[-42, -13], [42, -13], [42, 14]];
    wh.forEach(function (q) { p = Q(x, y, q[0], q[1], 3); s += '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="3.2" fill="#46536E"/>'; });
    s += box(x, y, -50, -47, -16, 18, 6, 50, STEEL) + box(x, y, -47, 47, -15, 17, 8, 15, STEEL) + box(x, y, -47, 47, -15, 17, 15, 24, WHITE);
    s += box(x, y, -46, -36, -11, 13, 24, 45, WHITE);
    if (o.who) s += g('translate(' + n(h[0]) + ' ' + n(h[1]) + ') scale(.92)', g('translate(0 37)', K.Figure(0, 0, Object.assign({ sit: 1, pose: 'carry' }, o.who))));
    if (o.who) s += box(x, y, -18, 47, -16, 18, 13, 28.5, c) + face([Q(x, y, -18, -16, 28.7), Q(x, y, -9, -16, 28.7), Q(x, y, -9, 18, 28.7), Q(x, y, -18, 18, 28.7)], '#FFFFFF', { o: .4 });
    else s += box(x, y, 8, 47, -16, 18, 13, 26.5, c);
    if (o.cast) {      // one leg in plaster, on a cushion, the foot up
      var q = function (u, z) { var e = Q(x, y, u, -3, z); return n(e[0]) + ',' + n(e[1]); }, leg = 'M' + q(-6, 34) + ' L' + q(30, 37.5) + ' L' + q(32, 46);
      s += box(x, y, 10, 30, -11, 5, 28.5, 32, { t: '#fff', l: '#ECEEF3', r: '#DDE1E9' }) + line(leg, '#8D97AA', 11.6) + line(leg, '#FFFFFF', 10) + line('M' + q(4, 39) + ' l2.6,8 M' + q(16, 40) + ' l2.6,8', '#D3D7E0', 1.2);
    }
    s += box(x, y, 47, 50, -16, 18, 6, 40, STEEL);
    if (o.clip !== undefined && o.clip !== null) s += g(onV(x, y, 50.4, 38), clip(1, 1, o.clip));
    return s;
  };
  // the room of the ward doctor: shelves with files, a window
  K.WardOffice = function (x, y) {
    var U = 104, V = 66, H = 92, b = '', w, i, j, F = ['#8DA3C4', '#93AB90', '#C9B08F', '#A394B8', '#7E93B8', '#C07F6E'];
    for (j = 0; j < 2; j++) { b += r(-64, 34 + j * 22, 78, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 12; i++) b += r(-62 + i * 6.2, 17 + j * 22 + ((i * 5 + j) % 3), 5.2, 17 - ((i * 5 + j) % 3), F[(i * 5 + j * 2) % 6], { s: 1, w: .5 }) + r(-60.8 + i * 6.2, 23 + j * 22, 2.8, 4, '#fff'); }
    b += r(34, 16, 26, 26, '#5F9A93', { s: 1, rx: 2 }) + line('M47,22 v14 M40,29 h14', '#fff', 5);
    w = r(-46, 16, 76, 42, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-45,57.5 V46 Q-36,34 -27,44 Q-18,30 -7,43 Q4,34 12,45 Q20,38 29.5,47 V57.5 Z" fill="#B9CFC0"/><path d="M-21,16 V58 M5,16 V58" stroke="#F7F5F1" stroke-width="2"/>' + r(-48, 58, 80, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.mint || T.teal, b, w, [-60, 60, -44, 20]);
  };
  // the desk of the doctor with the full file: a folder with a pile of pages. o.who: the person behind it; o.open: 1 one page lies beside the file
  K.WardDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 6, 17), s = shadow(x, y, -42, 42, -16, 17), a = Q(x, y, -14, -1, 28), b = Q(x, y, 16, -4, 28.2), i, L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
    if (o.who) s += g('translate(' + n(p[0]) + ' ' + n(p[1] + 9) + ')', K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type', flip: 1 }, o.who)));
    s += box(x, y, -38, 38, -12, 13, 0, 25, L) + box(x, y, -42, 42, -15, 16, 25, 28, OAK);
    s += box(a[0], a[1], -13, 13, -9, 9, 0, 1.4, { t: '#8DA3C4', l: '#6E86AB', r: '#5A7298' }, { w: .7 });
    for (i = 0; i < 6; i++) s += box(a[0], a[1], -11.4, 11.4, -7.6, 7.6, 1.4 + i * 1.3, 2.7 + i * 1.3, { t: '#fff', l: '#F1EEE8', r: '#DDD8CF' }, { w: .5 });
    if (o.open) s += face([Q(b[0], b[1], -8, -8, .3), Q(b[0], b[1], 8, -8, .3), Q(b[0], b[1], 8, 8, .3), Q(b[0], b[1], -8, 8, .3)], '#F6E9E4', { w: .8 }) + face([Q(b[0], b[1], -8, 5, .4), Q(b[0], b[1], 8, 5, .4), Q(b[0], b[1], 8, 8, .4), Q(b[0], b[1], -8, 8, .4)], '#C07F6E', { w: .5 });
    return s;
  };
  // a person on two crutches, one leg in plaster. o.who, o.flip
  K.OnCrutches = function (x, y, o) {
    o = o || {}; var m = o.flip ? -1 : 1, cr = function (a, b) { return line('M' + a + ',-52 L' + b + ',-1', '#8792A8', 2.6) + line('M' + (a - 2.4) + ',-52 h5', '#46536E', 3) + '<circle cx="' + b + '" cy="-.6" r="1.8" fill="#36425C"/>'; };
    return g('translate(' + n(x) + ' ' + n(y) + ') scale(' + m + ' 1)', cr(-9, -15) + K.Figure(0, 0, Object.assign({ hand: 'fist', pose: 'walk0', arm: 'type' }, o.who)) + '<path d="M-6.6,-19 Q-6.8,-20.6 -5.2,-20.9 Q-2.6,-21.5 0,-20.9 Q1.5,-20.6 1.4,-19 L1.2,-4.6 Q5,-3.6 7.6,-1.2 Q9.2,.6 8.2,2 Q7.6,2.7 6.4,2.5 L-5.8,.3 Q-7,0 -7,-1.4 Z" fill="#FDFDFB" stroke="#8D97AA" stroke-width=".9" stroke-linejoin="round"/>' + line('M-6.4,-15 Q-2.6,-13.8 1.2,-15 M-6.6,-10.4 Q-2.6,-9.2 1.1,-10.4 M-6.7,-5.8 Q-3,-4.8 1,-5.6', '#C9D0DC', .8) + line('M11,-52 L17,-3', '#8792A8', 2.6) + line('M8.6,-52 h5', '#46536E', 3) + '<circle cx="17" cy="-2.6" r="1.8" fill="#36425C"/>');
  };
  // three steps with a hand-rail: patients practise stairs on it
  K.StairStep = function (x, y) {
    var s = shadow(x, y, -34, 34, -18, 18), i, c = { t: '#E9DDCD', l: '#D6C5AF', r: '#C0AD95' }, rail = function (v) { var a = Q(x, y, 33, v, 38), b = Q(x, y, -12, v, 62), d = Q(x, y, -32, v, 62); return line('M' + n(a[0]) + ',' + n(a[1] + 30) + ' V' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' L' + n(d[0]) + ',' + n(d[1]) + ' V' + n(d[1] + 32) + ' M' + n(b[0]) + ',' + n(b[1]) + ' v32', '#8792A8', 2.4); };
    s += rail(17); for (i = 0; i < 3; i++) s += box(x, y, -34, 34 - i * 20, -18, 18, i * 10, 10 + i * 10, c);
    return s;
  };
  P.clipFace = clip;
})();
