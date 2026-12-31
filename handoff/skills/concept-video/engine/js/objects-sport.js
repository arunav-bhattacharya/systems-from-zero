/* iso-objects f259aa6bf19f: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A school gym, in the style of pro.js: the room with the floor lines, the ring on its stand, a ball.
   The projection is the same: u right and down, v right and up, z up. Loaded after objects-clinic.js (P.room). */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var poly = function (x, y, a, z) { return a.map(function (p, i) { var q = Q(x, y, p[0], p[1], z || 0); return (i ? 'L' : 'M') + n(q[0]) + ',' + n(q[1]); }).join(' '); };
  var arc = function (cu, cv, R, a0, a1) { var o = [], i; for (i = 0; i <= 24; i++) { var a = (a0 + (a1 - a0) * i / 24) * Math.PI / 180; o.push([cu + R * Math.cos(a), cv + R * Math.sin(a)]); } return o; };
  // the ring on its stand; the ring is at (u - 14, v 0, z 118) from the foot of the stand. o.big: thicker lines for a large picture
  K.Hoop = function (x, y, o) {
    var c = T.navy, s = shadow(x, y, -4, 14, -9, 9), R = Q(x, y, -14, 0, 118), i, net = '', lw = P.lw(1);
    s += box(x, y, -3, 13, -8, 8, 0, 5, { t: '#C9D0DE', l: '#A9B2C4', r: '#8792A8' }) + box(x, y, 4, 7.4, -1.7, 1.7, 5, 118, { t: '#A9B2C4', l: '#A9B2C4', r: '#8792A8' }) + box(x, y, -2, 6, -1.4, 1.4, 112, 116, { t: '#C9D0DE', l: '#A9B2C4', r: '#8792A8' });
    s += box(x, y, -4, -2, -24, 24, 106, 146, { t: '#fff', l: '#FFFFFF', r: '#D7DCE6' }) + face([Q(x, y, -4, -8, 118), Q(x, y, -4, 8, 118), Q(x, y, -4, 8, 132), Q(x, y, -4, -8, 132)], 'none', { o: .9 });
    for (i = 0; i < 7; i++) { var a = Math.PI * i / 6, b = [R[0] - 13 * Math.cos(a), R[1] + 6.4 * Math.sin(a)], d = [R[0] - 7.4 * Math.cos(a), R[1] + 19 + 3 * Math.sin(a)]; net += 'M' + n(b[0]) + ',' + n(b[1]) + ' L' + n(d[0]) + ',' + n(d[1]) + ' '; if (i < 6) { var a2 = Math.PI * (i + 1) / 6; net += 'M' + n(R[0] - 10.4 * Math.cos(a)) + ',' + n(R[1] + 9 + 4.6 * Math.sin(a)) + ' L' + n(R[0] - 10.4 * Math.cos(a2)) + ',' + n(R[1] + 9 + 4.6 * Math.sin(a2)) + ' '; } }
    return s + '<path d="' + net + '" fill="none" stroke="#8793AC" stroke-width="' + lw + '"/><ellipse cx="' + n(R[0]) + '" cy="' + n(R[1]) + '" rx="13" ry="6.4" fill="none" stroke="#A06353" stroke-width="' + n(lw * 2.6) + '"/>';
  };
  // a basketball at its centre (x, y)
  K.Ball = function (x, y, o) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><circle r="7.2" fill="#C98B6B" stroke="#7D4B3A" stroke-width="1.1"/><circle cx="1.2" cy="1.4" r="5.7" fill="none" stroke="#7D4B3A" stroke-opacity=".18" stroke-width="2.4"/><ellipse cx="-2.4" cy="-3" rx="2.9" ry="2.1" fill="#fff" fill-opacity=".34"/><path d="M-7,-1.4 Q0,2 7,-1.4 M-1.6,-7 Q2.6,0 -1.2,7.1" fill="none" stroke="#7D4B3A" stroke-width="1"/></g>'; };
  // the gym: high windows, bars on the left wall, a bench, the lines of the floor. The ring stands at u 134
  K.Gym = function (x, y) {
    var U = 150, V = 84, H = 122, i, g = '', w = '', s, L;
    for (i = 0; i < 4; i++) g += r(-118 + i * 62, 14, 48, 30, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M' + (-94 + i * 62) + ',14 v30" stroke="#F7F5F1" stroke-width="2"/>';
    g += r(-U, 84, 2 * U, 5, '#C3D3E8');
    for (i = 0; i < 9; i++) w += r(-58, 26 + i * 9.6, 74, 2.6, '#C0AD95', { s: 1, w: .5 });
    [-58, -34, -9, 14].forEach(function (u) { w += r(u, 22, 3, 90, '#D6C5AF', { s: 1, w: .5 }); });
    s = P.room(x, y, U, V, H, T.blue, g, w, null);
    s += face([Q(x, y, -U + 8, -V + 8), Q(x, y, -U + 8, V - 8), Q(x, y, U - 6, V - 8), Q(x, y, U - 6, -V + 8)], '#EBDCC6', { o: .3 });
    L = poly(x, y, [[U - 6, -26], [60, -26], [60, 26], [U - 6, 26]]) + ' ' + poly(x, y, arc(60, 0, 26, 90, 270)) + ' ' + poly(x, y, [[U - 6, -70]].concat(arc(104, 0, 70, 270, 90)).concat([[U - 6, 70]]));
    return s + '<path d="' + poly(x, y, [[U - 6, -26], [60, -26], [60, 26], [U - 6, 26]]) + ' Z" fill="#D5DFEE" fill-opacity=".75"/><path d="' + L + '" fill="none" stroke="#fff" stroke-width="' + P.lw(2.4) + '" stroke-linejoin="round"/>' + box(x, y, -96, -20, 64, 76, 0, 15, { t: '#E9DDCD', l: '#D6C5AF', r: '#C0AD95' });
  };
})();
