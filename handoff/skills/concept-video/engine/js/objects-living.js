/* iso-objects 2b9d5c7f6a41: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a living room by day, with a television.
   PRO.K: LivingRoom. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, Q = P.Q, T = P.T, K = P.K, W = P.W, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL;
  // a living room by day: a window with curtains, two pictures, a cupboard with a television, a rug
  K.LivingRoom = function (x, y) {
    var c = T.olive, U = 104, V = 66, H = 92, g, w, p = Q(x, y, -86, 46), s;
    g = r(-74, 20, 30, 24, '#fff', { s: 1 }) + '<path d="M-71,41 l8,-10 l5,5 l4,-4 l7,9 Z" fill="#93AB90"/>' + r(-36, 14, 22, 30, '#fff', { s: 1 }) + '<circle cx="-25" cy="27" r="6" fill="#C07F6E" fill-opacity=".7"/>' + r(30, 12, 56, 42, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M31,53.5 V40 h9 v-6 h10 v10 h12 v-13 h9 v8 h14 V53.5 Z" fill="#BCD0DD"/><path d="M58,12 V54" stroke="#F7F5F1" stroke-width="2"/><path d="M24,8 H92" stroke="#A9B2C4" stroke-width="2"/><path d="M25,9 h13 q-1,24 -5,47 h-8 Z M91,9 h-13 q1,24 5,47 h8 Z" fill="#DDE4CB" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + P.lw(.8) + '"/>';
    w = r(-34, 24, 58, 34, '#3A4866', { s: 1, rx: 1.4 }) + r(-31, 27, 52, 28, '#C3D3E8', { s: 1, w: .6 });
    s = P.room(x, y, U, V, H, c, g, w, [-58, 66, -44, 26]);
    s += box(x, y, -102, -86, -36, 26, 0, 20, { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' });
    return s + P.plant(p[0], p[1] + 4);
  };
})();
