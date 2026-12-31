/* iso-objects 05617124803b: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A party in a living room, in the style of pro.js, and a washing machine that leaks. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, OAK = P.OAK, U = 118, V = 76, H = 98;
  var FLAG = ['#8DA3C4', '#C07F6E', '#93AB90', '#A394B8', '#5E9698', '#E0C9A8'];
  // a string with flags from a to b that hangs down in the middle
  function flags(a, b, y, d, k) { var i, p, x, s = '<path d="M' + a + ',' + y + ' Q' + (a + b) / 2 + ',' + (y + 2 * d) + ' ' + b + ',' + y + '" fill="none" stroke="#8792A8" stroke-width="1"/>'; for (i = 0; i < k; i++) { p = (i + .5) / k; x = a + (b - a) * p; s += '<path d="M' + n(x - 4.6) + ',' + n(y + 4 * d * p * (1 - p)) + ' h9.2 l-4.6,9 Z" fill="' + FLAG[i % 6] + '"/>'; } return s; }
  function glass(x, y, c) { return '<path d="M' + n(x - 2.6) + ',' + n(y - 8) + ' h5.2 l-.8,8 h-3.6 Z" fill="' + c + '" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.7) + '"/>'; }
  K.PartyRoom = function (x, y, o) {
    var c = T.plum, g, w, s, p;
    g = r(-46, 14, 52, 36, '#3A4F7E', { s: 1, rx: 1 }) + '<path d="M-18,20 A8,8 0 1 0 -11,32 A7,7 0 0 1 -18,20 Z" fill="#F3EADB"/><path d="M-20,14 V50" stroke="#F7F5F1" stroke-width="1.8"/>' + r(-48, 50, 56, 2.4, '#fff', { s: 1 }) + flags(-112, 112, 6, 7, 20) + r(50, 22, 30, 24, '#fff', { s: 1 }) + '<path d="M54,42 l8,-11 l6,6 l4,-4 l6,9 Z" fill="#93AB90"/>';
    // the door is open: a dark frame in the left wall
    w = r(-56, 22, 38, 76, '#C9D5DA', { s: 1 }) + r(-53, 25, 32, 73, '#8792A8') + flags(-14, 74, 8, 5, 9);
    s = P.room(x, y, U, V, H, c, g, w, [-58, 58, -44, 34]);
    s += box(x, y, -56, 44, 48, 72, 0, 14, { t: '#CCE0E0', l: '#8FB4B4', r: '#6E9A9B' }) + box(x, y, -56, 44, 64, 73, 14, 36, { t: '#DDEBEA', l: '#A9C7C6', r: '#6E9A9B' }) + box(x, y, -58, -50, 47, 73, 0, 22, { t: '#DDEBEA', l: '#A9C7C6', r: '#6E9A9B' }) + box(x, y, 38, 46, 47, 73, 0, 22, { t: '#DDEBEA', l: '#A9C7C6', r: '#6E9A9B' });
    s += box(x, y, 72, 110, 26, 66, 0, 26, { t: '#fff', l: '#EFE6D6', r: '#D6C5AF' }) + box(x, y, 70, 112, 24, 68, 26, 28.6, OAK);
    p = Q(x, y, 84, 56, 28.6); s += '<path d="M' + n(p[0] - 9) + ',' + n(p[1] - 5) + ' q9,14 18,0 Z" fill="#8DA3C4" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.8) + '"/><ellipse cx="' + n(p[0]) + '" cy="' + n(p[1] - 5) + '" rx="9" ry="3" fill="#E3D3C0" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.8) + '"/>';
    [[84, 34, '#BFD6E8'], [92, 40, '#E3C6BD'], [101, 34, '#BFD6E8'], [103, 50, '#E3C6BD']].forEach(function (q) { p = Q(x, y, q[0], q[1], 28.6); s += glass(p[0], p[1], q[2]); });
    p = Q(x, y, -102, 60); return s + P.plant(p[0], p[1]);
  };
  // a washing machine. o.leak: water on the floor
  K.Washer = function (x, y, o) {
    var s = P.shadow(x, y, -24, 24, -22, 22), p = Q(x, y, 6, -36);
    if (o && o.leak) s += '<path d="M' + n(p[0] - 34) + ',' + n(p[1] - 6) + ' q-14,10 6,16 q10,9 30,4 q20,6 34,-4 q18,-8 2,-16 q-30,8 -72,0 Z" fill="#BFD6E8" stroke="#7FA3C0" stroke-width="' + P.lw(.9) + '"/><path d="M' + n(p[0] - 14) + ',' + n(p[1] + 5) + ' q12,5 26,1" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>';
    s += box(x, y, -22, 22, -20, 20, 0, 58, { t: '#FFFFFF', l: '#F4F3EF', r: '#D9DDE5' });
    s += '<g transform="' + onU(x, y, -20, 58) + '">' + r(-17.6, 4.4, 14, 5, '#8792A8', { rx: 1.4 }) + '<path d="M-19,12.4 H16" stroke="#B9C3D3" stroke-width="1.1" stroke-linecap="round"/><circle cx="12" cy="7" r="3.2" fill="#8792A8"/><circle cx="4" cy="7" r="1.4" fill="#A9B7CB"/><circle cx="0" cy="33" r="15" fill="#C3CBD9" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '"/><circle cx="0" cy="33" r="11" fill="#8FB0CC"/><path d="M-10.4,36 q5,-4 10.4,0 t10.4,0 a11,11 0 0 1 -20.8,0 Z" fill="#5F87A8"/></g>';
    return s + (o && o.leak ? [[-12, 0], [8, 3], [16, -2]].map(function (d) { var q = Q(x, y, d[0], -20, 5 + d[1]); return '<path d="M' + n(q[0]) + ',' + n(q[1]) + ' q3.4,5 0,7 q-3.4,-2 0,-7" fill="#7FA3C0"/>'; }).join('') : '');
  };
  P.PARTY = { U: U, V: V, H: H };
})();
