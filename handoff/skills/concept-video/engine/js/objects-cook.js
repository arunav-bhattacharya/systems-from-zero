/* iso-objects e40b42ca6372: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a cook at a counter, a cold store, boxes of cream, a bowl of soup.
   PRO.K: CreamBox, Veg, Salt, CreamSoup, CookCounter, ColdStore. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  var STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' }, CARTON = { t: '#FFFFFF', l: '#FBFAF7', r: '#DDE2EB' }, OLDC = '#A06353', NEWC = '#5C8A67';
  // a box of cream with a gable top, 14 wide and 25 high. o.c: colour of its label
  K.CreamBox = function (x, y, o) {
    o = o || {}; var a = 7, h = 18, t = 24, w = { w: .8 }, q = function (u, v, z) { return Q(x, y, u, v, z); };
    return '<ellipse cx="' + n(x + 2) + '" cy="' + n(y + 1) + '" rx="14" ry="6.4" fill="#17233F" fill-opacity=".13" filter="url(#soft2)"/>' + box(x, y, -a, a, -a, a, 0, h, CARTON, w) + face([q(-a, -a, h), q(a, -a, h), q(a, 0, t), q(-a, 0, t)], '#FFFFFF', w) + face([q(a, -a, h), q(a, a, h), q(a, 0, t)], '#C9CEDA', w) + face([q(-a, 0, t), q(a, 0, t), q(a, 0, t + 3), q(-a, 0, t + 3)], '#EEF1F6', w) +
      '<path d="' + P.strip(x, y, -a, a, -a, a, P.rad(-a, a, -a, a), 5, 14.6) + '" fill="' + (o.c || '#8DA3C4') + '"/><g transform="' + onU(x, y, -a, h) + '">' + line('M-4,6.4 h8 M-4,9.8 h5', '#fff', 1.3) + '</g>';
  };
  K.Veg = function (x, y) { return [[-6, 1, -14], [1, 3, 6], [6, -1, 20]].map(function (q) { return '<g transform="translate(' + n(x + q[0]) + ' ' + n(y + q[1]) + ') rotate(' + q[2] + ')"><path d="M-9,0 Q-2,-3.6 6,-2.6 Q8,0 6,2.4 Q-2,3 -9,0 Z" fill="#C98A5E"' + edge(.8) + '/>' + line('M6.4,-1 L12,-3.6 M6.6,0 L12.6,.4 M6.4,1 L11.4,3.4', '#748D72', 1.7) + '</g>'; }).join(''); };
  K.Salt = function (x, y) { return '<path d="M' + n(x - 4.4) + ',' + n(y) + ' v-9 q0,-2.6 4.4,-2.6 q4.4,0 4.4,2.6 v9 q-4.4,2.6 -8.8,0 Z" fill="#EEF1F6"' + edge(.8) + '/><path d="M' + n(x - 4.4) + ',' + n(y - 9) + ' q0,-4.6 4.4,-4.6 q4.4,0 4.4,4.6 q-4.4,2 -8.8,0 Z" fill="#8792A8"' + edge(.8) + '/>'; };
  K.CreamSoup = function (x, y, o) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="0" cy="2.4" rx="13" ry="5.6" fill="#E3DED5"' + edge(.8) + '/><path d="M-9.6,-4.4 Q-9,3.6 -3.4,4.2 H3.4 Q9,3.6 9.6,-4.4 Z" fill="#F7F5F1"' + edge() + '/><ellipse cx="0" cy="-4.4" rx="9.6" ry="4.2" fill="#fff"' + edge() + '/><ellipse cx="0" cy="-4" rx="7.8" ry="3.1" fill="#E3CE9F"/><path d="M-2,-4.6 l3,1 M1.4,-5 l1.8,.7" stroke="#748D72" stroke-width="1" stroke-linecap="round"/>' + (o && o.steam ? line('M-3.4,-10 q-2,-3 0,-5.6 q2,-2.6 0,-5.4 M2.8,-10 q-2,-3 0,-5.6 q2,-2.6 0,-5.4', '#B9C1D0', 1.2) : '') + '</g>'; };
  // the counter where the cook works. o.items: 1 = vegetables, salt and cream on it; o.cream: colour of the label of the cream, 0 = no cream; o.soup
  K.CookCounter = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -40, 40, -16, 16) + box(x, y, -38, 38, -14, 14, 0, 27, { t: '#EDE6DA', l: '#F4F1EB', r: '#DDD5C8' }) + '<g transform="' + onU(x, y, -14, 27) + '">' + line('M-12.6,1 V25 M12.6,1 V25', '#C9C0B2', P.lw(.8)) + line('M-29,6 h8 M-4,6 h8 M21,6 h8', '#8792A8', P.lw(1.3)) + '</g>' + box(x, y, -40, 40, -16, 16, 27, 30, STEEL), p;
    if (o.items) { p = Q(x, y, -24, 2, 30); s += K.Veg(p[0], p[1]); p = Q(x, y, 0, 4, 30); s += K.Salt(p[0], p[1]); }
    if (o.cream) { p = Q(x, y, 23, 2, 30); s += K.CreamBox(p[0], p[1], { c: o.cream }); }
    if (o.soup) { p = Q(x, y, 6, -9, 30); s += K.CreamSoup(p[0], p[1]); }
    return s;
  };
  // the cold store: grey-blue walls, a thermometer, and shelves with boxes along the back wall. The place of the cream is free: P.CREAM = [u, v, z]
  P.CREAM = [[16, 40, 30], [42, 40, 30]];
  K.ColdStore = function (x, y) {
    var U = 104, V = 68, H = 100, w, s, i, Z = [4, 28, 58], C = [T.sage, T.brick, T.olive, T.plum, T.teal], b = function (u, z, a, h, c) { return box(x, y, u, u + a, 42, 58, z, z + h, { t: c.t, l: c.m, r: c.d }, { w: .8 }); };
    w = r(-44, 24, 50, H - 24, '#B9C5D6', { s: 1 }) + r(-41, 27, 44, H - 27, '#D6DEEA', { s: 1 }) + line('M-4,60 V72', '#5A6884', 3) + r(-28, 34, 18, 14, '#EEF3F9', { s: 1 });
    s = P.room(x, y, U, V, H, T.blue, r(66, 16, 22, 14, '#36425C', { s: 1, rx: 2 }) + r(71, 21, 8, 4, '#C9D8F0', { rx: 1 }), w, null);
    s += shadow(x, y, -84, 86, 34, 62);
    [[-84, 58], [-84, 34], [84, 58]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2, p[1], p[1] + 2, 0, 84, STEEL, { w: .8 }); });
    for (i = 0; i < 3; i++) {
      s += box(x, y, -84, 86, 34, 62, Z[i] - 2, Z[i], STEEL, { w: .8 });
      if (i === 0) s += b(-76, 4, 30, 16, OAK_(0)) + b(-36, 4, 26, 14, C[2]) + b(2, 4, 34, 17, OAK_(0)) + b(48, 4, 26, 13, C[0]);
      if (i === 1) s += b(-76, 28, 22, 17, C[4]) + b(-46, 28, 26, 13, C[1]);
      if (i === 2) s += b(-74, 58, 26, 14, C[3]) + b(-38, 58, 20, 18, OAK_(0)) + b(-6, 58, 30, 12, C[0]) + b(36, 58, 24, 16, C[4]);
    }
    return s + box(x, y, 84, 86, 34, 36, 0, 84, STEEL, { w: .8 });
  };
  function OAK_() { return { t: OAK.t, m: OAK.l, d: OAK.r }; }
})();
