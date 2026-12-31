/* iso-objects e4e26599c0ec: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A car workshop, in the style of pro.js. PRO.K:
   Workshop                  the room: a board with tools, a shelf with cans, a rolling door, a pile of tyres, two plates of a lift on the floor
   Car {c, wheel: 0}         a car that stands along u, its front to the right; wheel: 0 shows the brake disc in place of the front wheel
   Tyre                      one tyre that lies on the floor
   ServiceDesk {who, card}   a desk with a screen and a person behind it, who looks to the left
   BrakePad {thin}           one brake pad from the side, large
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var STEEL = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' }, GL = '#C9D9EA';
  var PAINT = { blue: { t: '#A9BDDA', m: '#8DA3C4', d: '#6E86AB' }, brick: { t: '#D9A598', m: '#C07F6E', d: '#A06353' }, sage: { t: '#B4C7B0', m: '#93AB90', d: '#748D72' }, teal: { t: '#8DBDBD', m: '#5E9698', d: '#47787B' } };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  function tyre(x, y) { return '<path d="M' + n(x - 15) + ',' + n(y - 6) + ' v6 a15,7.5 0 0 0 30,0 v-6 Z" fill="#2B3650"' + edge() + '/><ellipse cx="' + n(x) + '" cy="' + n(y - 6) + '" rx="15" ry="7.5" fill="#46536E"' + edge() + '/><ellipse cx="' + n(x) + '" cy="' + n(y - 6) + '" rx="7.6" ry="3.8" fill="#20283A"/>'; }
  K.Tyre = function (x, y) { return tyre(x, y); };
  K.Workshop = function (x, y) {
    var U = 124, V = 76, H = 100, g, w, s, i, p;
    // the board with tools
    g = r(-46, 18, 92, 42, '#DDE3EC', { s: 1, rx: 1.5 });
    [[-38, 0], [-27, 1], [-16, 0]].forEach(function (q) { g += line('M' + q[0] + ',28 v' + (q[1] ? 20 : 24), '#6E7C97', 2.6) + '<circle cx="' + q[0] + '" cy="26" r="3.4" fill="none" stroke="#6E7C97" stroke-width="2.4"/>'; });
    g += r(-4, 24, 3, 13, '#C07F6E', { rx: 1 }) + line('M-2.5,37 v15', '#6E7C97', 1.8) + r(6, 24, 3, 11, '#8DA3C4', { rx: 1 }) + line('M7.5,35 v13', '#6E7C97', 1.8) + line('M22,28 v24', '#B98A5E', 3) + r(15, 23, 14, 7, '#6E7C97', { rx: 1.4 }) + line('M38,24 v28', '#6E7C97', 2.2) + line('M34,24 h8', '#6E7C97', 2.4);
    // the shelf with cans
    g += r(60, 48, 50, 2.6, '#C0AD95', { s: 1 }) + [['#C07F6E', 64], ['#8DA3C4', 76], ['#93AB90', 88], ['#E0C9A8', 100]].map(function (q) { return r(q[1], 36, 8, 12, q[0], { s: 1, w: .7, rx: 1 }) + r(q[1], 40, 8, 4, '#fff'); }).join('');
    // the rolling door
    w = r(-54, 16, 84, 84, '#C9D5DA', { s: 1 }) + r(-50, 20, 76, 80, '#E9EDF2', { s: 1, w: .7 }) + [30, 40, 50, 60, 70, 80, 90].map(function (h) { return line('M-49,' + h + ' H25', '#B9C5DA', P.lw(1)); }).join('') + r(-24, 33, 24, 14, '#D6E2F0', { s: 1, w: .7 });
    s = P.room(x, y, U, V, H, T.teal, g, w, null);
    for (i = 0, p = Q(x, y, 98, 54); i < 3; i++) s += tyre(p[0], p[1] - i * 7);
    [[-14, -4], [20, 30]].forEach(function (v) { s += box(x, y, -74, 40, v[0], v[1], 0, 1.6, STEEL, { w: .7 }); });
    return s;
  };
  K.Car = function (x, y, o) {
    o = o || {}; var c = PAINT[o.c || 'blue'], V = 15, a = function (u, z, v) { return Q(x, y, u, v === undefined ? -V : v, z); }, s = shadow(x, y, -40, 40, -V, V + 2), q = function (u0, z0, u1, z1, f) { return face([a(u0, z0), a(u1, z1), a(u1, z1, V), a(u0, z0, V)], f); };
    var wheel = function (u) { return '<g transform="' + onU(x, y, -V, 0) + '"><circle cx="' + u + '" cy="-7.6" r="9" fill="#20283A"/>' + (u > 0 && o.wheel === 0 ? '<circle cx="' + u + '" cy="-7.6" r="5.6" fill="#C9D1DF"' + edge(.8) + '/><circle cx="' + u + '" cy="-7.6" r="2" fill="#8792A8"/><path d="M' + (u - 5.4) + ',-12 a6.4,6.4 0 0 0 -1,7.6 l2.8,-1.2 a3.6,3.6 0 0 1 .4,-4.6 Z" fill="#C07F6E"' + edge(.7) + '/>' : '<circle cx="' + u + '" cy="-7.2" r="7.4" fill="#2B3650"' + edge(.8) + '/><circle cx="' + u + '" cy="-7.2" r="3.8" fill="#D5DAE4"/><circle cx="' + u + '" cy="-7.2" r="1.3" fill="#8792A8"/>') + '</g>'; };
    s += q(-39, 21, -26, 35, GL) + face([a(39, 6), a(39, 6, V), a(39, 17, V), a(39, 17)], c.d) + q(39, 17, 18, 22, c.t) + q(18, 22, 7, 35, GL) + q(7, 35, -26, 35, c.t);
    s += face([a(-39, 6), a(39, 6), a(39, 17), a(18, 22), a(7, 35), a(-26, 35), a(-39, 21)], c.m);
    s += face([a(14.6, 22.4), a(5.6, 32.8), a(-8, 32.8), a(-8, 22.4)], GL, { w: .8 }) + face([a(-11, 22.4), a(-11, 32.8), a(-24.6, 32.8), a(-34, 22.4)], GL, { w: .8 });
    s += '<g transform="' + onU(x, y, -V, 0) + '">' + line('M-9.5,-21.4 V-7 M15,-21 V-12', c.d, P.lw(1)) + line('M-6.6,-18.6 h4.6 M-26,-18.6 h4.6', '#fff', 1.3) + '</g>';
    s += '<g transform="' + P.onV(x, y, 39, 17) + '">' + r(-13.4, 1.6, 6, 3.6, '#fff', { s: 1, w: .6, rx: 1 }) + r(7.4, 1.6, 6, 3.6, '#fff', { s: 1, w: .6, rx: 1 }) + r(-5, 2.4, 10, 2.6, '#46536E', { rx: .8 }) + r(-15, 7.4, 30, 3.4, '#E4E8EF', { s: 1, w: .6 }) + '</g>';
    return s + wheel(-24) + wheel(25);
  };
  K.ServiceDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 4, 22), a = Q(x, y, -14, 2, 37), b = Q(x, y, 20, -2, 37), s = shadow(x, y, -36, 36, -13, 13);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ')">' + K.Figure(0, 0, Object.assign({ flip: 1 }, o.who)) + '</g>';
    s += box(x, y, -33, 33, -10, 10, 0, 34, { t: OAK.t, l: '#F4F1EB', r: '#DDD8CF' }) + '<g transform="' + onU(x, y, -10, 34) + '">' + r(-33, 0, 66, 5, T.teal.m) + '</g>' + box(x, y, -36, 36, -13, 13, 34, 37, OAK);
    s += box(b[0], b[1], -5, 5, -3, 3, 0, 1.4, STEEL, { w: .7 }) + box(b[0], b[1], -9, 9, -.8, .8, 3.4, 16, { t: '#5A6884', l: '#46536E', r: '#36425C' }, { w: .8 });
    if (o.card) s += face([Q(a[0], a[1], -7, -5), Q(a[0], a[1], 7, -5), Q(a[0], a[1], 7, 6), Q(a[0], a[1], -7, 6)], '#fff') + line('M' + n(Q(a[0], a[1], -4, 3)[0]) + ',' + n(Q(a[0], a[1], -4, 3)[1]) + ' l8,4 M' + n(Q(a[0], a[1], -4, 0)[0]) + ',' + n(Q(a[0], a[1], -4, 0)[1]) + ' l6,3', '#8793AC', 1);
    return s;
  };
  K.BrakePad = function (x, y, o) {
    o = o || {}; var h = o.thin ? 5 : 20;
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><path d="M-38,1 V' + (-h + 3) + ' q0,-3.4 3.4,-3.8 q34.6,-5 69.2,0 q3.4,.4 3.4,3.8 V1 Z" fill="' + (o.thin ? '#C07F6E' : '#7D8BA6') + '"' + edge() + '/>' + (o.thin ? '' : line('M-34,' + (-h + 3.4) + ' q34,-4.6 68,0', '#FFFFFF', 1).replace('/>', ' stroke-opacity=".5"/>') + line('M0,-20 V-2', '#5A6884', 1.6)) + '<rect x="-46" y="0" width="92" height="9.6" rx="4" fill="#A9B2C4"' + edge() + '/><circle cx="-39" cy="4.8" r="1.7" fill="#6E7C98"/><circle cx="39" cy="4.8" r="1.7" fill="#6E7C98"/></g>';
  };
})();
