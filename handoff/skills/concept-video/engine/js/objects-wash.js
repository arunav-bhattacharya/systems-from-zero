/* iso-objects b2decdfcf9d2: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a car wash with four stations, a gate, a card reader.
   PRO.K: CarWash, WashArch, WashGate, CardReader, CarMore, Bucket. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var STEEL = { t: '#E3E7EE', l: '#C9D1DF', r: '#A9B2C4' }, DARK = { t: '#5A6884', l: '#46536E', r: '#36425C' };
  var ln = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var W = { U: 172, V: 72, H: 96, L: 26, V0: 3, V1: 49, D: 12, AT: { soap: -34, brush: 6, water: 46, air: 86 }, TONE: { soap: T.blue, brush: T.brick, water: T.teal, air: T.sage } };
  P.WASH = W;
  var flat = function (x, y, u0, u1, v0, v1, f, o) { return face([Q(x, y, u0, v0), Q(x, y, u1, v0), Q(x, y, u1, v1), Q(x, y, u0, v1)], f, o || { s: 0 }); };
  K.CarWash = function (x, y, o) {
    o = o || {}; var U = W.U, V = W.V, H = W.H, g, w, s, i, a, b;
    g = r(-U, H - 26, 2 * U, 26, '#DCE7F0') + [-26, -13].map(function (h) { return ln('M' + -U + ',' + (H + h) + ' H' + U, '#C3D0DF', P.lw(.8)); }).join('');
    for (i = -U + 20; i < U; i += 20) g += ln('M' + i + ',' + (H - 26) + ' V' + H, '#C3D0DF', P.lw(.7));
    g += [-120, -20, 80].map(function (q) { return P.glass(q, 16, 58, 28, '#C9D9EA') + ln('M' + (q + 29) + ',16 V44', '#F7F5F1', 1.8); }).join('');
    w = r(-2, 24, 58, 72, '#C9D5DA', { s: 1 }) + r(2, 30, 50, 66, '#D6E2F0', { s: 1, w: .7 }) + '<path d="M2,82 q14,-10 26,-4 q12,-10 24,-2 V96 H2 Z" fill="#C6D8C4"/>' + r(-2, 22, 58, 9, '#8792A8', { s: 1, w: .7 });
    s = P.room(x, y, U, V, H, T.blue, g, w, null);
    s += flat(x, y, -U + 4, U - 2, 8, 44, '#E3E4E6') + flat(x, y, -52, 112, 13, 39, '#5A6884', { w: .8 });
    for (i = -44; i < 112; i += 8) { a = Q(x, y, i, 13); b = Q(x, y, i, 39); s += ln('M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]), '#7C89A3', P.lw(1.2)); }
    if (o.lane !== 0) { s += flat(x, y, -70, U - 4, -66, -30, '#E9E2D2') + face([Q(x, y, -70, -66), Q(x, y, U - 4, -66), Q(x, y, U - 4, -30), Q(x, y, -70, -30)], 'none', { o: .3 }); [-54, -36].forEach(function (u) { var p = Q(x, y, u, -40), q = Q(x, y, u + 9, -48), z = Q(x, y, u, -56); s += ln('M' + n(p[0]) + ',' + n(p[1]) + ' L' + n(q[0]) + ',' + n(q[1]) + ' L' + n(z[0]) + ',' + n(z[1]), '#fff', 3); }); }
    return s;
  };
  // (x, y) is the origin of the room, as for CarWash
  K.WashArch = function (x, y, o) {
    var k = o.kind, c = W.TONE[k], u = W.AT[k], d = u + W.D, v0 = W.V0, v1 = W.V1, z = 62, h = 78, s = '', i, p, roll = function (v) { var a = Q(x, y, u + 6, v, 4), t = ''; for (i = 0; i < 6; i++) t += ln('M' + n(a[0] - 6) + ',' + n(a[1] - 5 - i * 9) + ' l12,-6', '#fff', 1.5); return '<path d="M' + n(a[0] - 7) + ',' + n(a[1]) + ' v-56 a7,3.5 0 0 1 14,0 v56 a7,3.5 0 0 1 -14,0 Z" fill="' + c.m + '" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(.9) + '"/><g opacity=".5">' + t + '</g>'; };
    if (!o.front) {
      s = box(x, y, u, d, v1 - 4, v1, 0, z, STEEL);
      return s + (k === 'brush' ? roll(39) : '');
    }
    // what comes down from the beam
    var at = function (v, q) { return Q(x, y, u + 6, v, q); };
    if (k === 'soap') [[12, 54, 3.4], [19, 47, 2.6], [25, 55, 4], [31, 48, 3], [38, 54, 3.6], [15, 41, 2], [28, 40, 2.4], [36, 42, 2]].forEach(function (b) { p = at(b[0], b[1]); s += '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="' + b[2] + '" fill="#fff" fill-opacity=".9" stroke="' + c.m + '" stroke-width="' + P.lw(1) + '"/>'; });
    if (k === 'water') [11, 17, 23, 29, 35, 41].forEach(function (v, j) { p = at(v, 58 - (j % 2) * 4); s += ln('M' + n(p[0]) + ',' + n(p[1]) + ' v8 M' + n(p[0]) + ',' + n(p[1] + 13) + ' v7', '#6FA3BE', 1.9); });
    if (k === 'air') [14, 24, 34].forEach(function (v) { p = at(v, 56); s += ln('M' + n(p[0] - 4) + ',' + n(p[1]) + ' q4,4 0,8 t0,8 M' + n(p[0] + 3) + ',' + n(p[1] - 1) + ' q4,4 0,8 t0,8', c.m, 1.7); });
    if (k === 'brush') s += roll(13);
    s += box(x, y, u, d, v0, v0 + 4, 0, z, STEEL) + box(x, y, u - 1, d + 1, v0 - 1, v1 + 1, z, h, { t: c.t, l: c.m, r: c.d });
    var I = { soap: '<circle cx="-7" cy="1" r="3.6"/><circle cx="0" cy="-2" r="3"/><circle cx="6.4" cy="1.6" r="3.8"/>', brush: '<path d="M-9,-3.6 h18 M-9,0 h18 M-9,3.6 h18"/>', water: '<path d="M-7,-4.4 q5,7 0,8 q-5,-1 0,-8 M6,-4.4 q5,7 0,8 q-5,-1 0,-8"/>', air: '<path d="M-10,-2.4 q5,-4 10,0 t10,0 M-10,3 q5,-4 10,0 t10,0"/>' };
    return s + '<g transform="' + onV(x, y, d + 1, h) + '"><g transform="translate(' + (v0 + v1) / 2 + ' 8)" fill="none" stroke="#fff" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + I[k] + '</g></g>';
  };
  K.WashGate = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -4, 4, -4, 4) + box(x, y, -4, 4, -4, 4, 0, 30, { t: T.brick.t, l: T.brick.m, r: T.brick.d }), a = Q(x, y, 0, 0, 26), b = o.open ? [a[0], a[1] - 46] : Q(x, y, 0, 42, 26), i, m = function (f) { return n(a[0] + (b[0] - a[0]) * f) + ',' + n(a[1] + (b[1] - a[1]) * f); };
    s += ln('M' + m(0) + ' L' + m(1), HL, 5.4) + ln('M' + m(0) + ' L' + m(1), '#fff', 4); for (i = 0; i < 3; i++) s += '<path d="M' + m(.1 + i * .32) + ' L' + m(.24 + i * .32) + '" stroke="' + T.brick.m + '" stroke-width="4"/>';
    return s;
  };
  K.CardReader = function (x, y, o) {
    var st = (o || {}).state, s = shadow(x, y, -7, 7, -4, 4) + box(x, y, -2.4, 2.4, -2, 2, 0, 26, STEEL) + box(x, y, -9, 9, -4, 4, 24, 50, DARK);
    return s + '<g transform="' + onU(x, y, -4, 50) + '">' + r(-6.6, 3, 13.2, 11.4, st === 'yes' ? '#DCE6DA' : st === 'no' ? '#F4E2DD' : '#D6E2F0', { rx: 1 }) + (st === 'yes' ? ln('M-3.4,9 l2.6,2.8 l4.6,-5.6', '#5C8A67', 1.9) : st === 'no' ? ln('M-2.8,6 l5.6,5.6 m0,-5.6 l-5.6,5.6', '#A06353', 1.9) : '') + ln('M-5.4,20 h10.8', '#A9B2C4', 1.8) + '</g>';
  };
  K.CarMore = function (x, y, o) {
    o = o || {}; var s = '', m = '#8C7355';
    if (o.dirt) s += '<g fill="' + m + '" transform="' + onU(x, y, -15, 0) + '"><path fill-opacity=".62" d="M-14.6,-6 H15 L14,-9.4 q-3,-2.6 -6,-.8 q-3,-3.4 -7,-.6 q-4,-2.4 -7,.4 q-4,-3.4 -8,.6 Z M-39,-6.4 h5.4 l-1,-8.6 q-3,-2 -4.4,-.6 Z M34.8,-6.6 h4.2 v-6 q-2.6,-1.6 -4.2,.6 Z"/><circle cx="-18" cy="-18.4" r="1.7" fill-opacity=".5"/><circle cx="2" cy="-15.6" r="1.5" fill-opacity=".5"/><circle cx="23" cy="-17.6" r="1.4" fill-opacity=".5"/><circle cx="-30" cy="-19" r="1.3" fill-opacity=".5"/><circle cx="9.4" cy="-19" r="1.2" fill-opacity=".5"/></g><g fill="' + m + '" fill-opacity=".55" transform="' + onV(x, y, 39, 17) + '"><path d="M-15,11 h30 v-3 q-5,-3 -9,0 q-6,-3.4 -11,0 q-5,-3 -10,0 Z"/></g>';
    if (o.box) s += box(x, y, -24, -21, -10, 10, 35, 37, DARK, { w: .6 }) + box(x, y, 0, 3, -10, 10, 35, 37, DARK, { w: .6 }) + box(x, y, -29, 9, -9, 9, 37, 50, { t: '#8792A8', l: '#6E7C97', r: '#5A6884' });
    return s;
  };
  K.Bucket = function (x, y) {
    return '<ellipse cx="' + n(x + 1) + '" cy="' + n(y + 1) + '" rx="10" ry="4.6" fill="#17233F" fill-opacity=".16" filter="url(#soft2)"/><path d="M' + n(x - 8) + ',' + n(y - 14) + ' l2,14 q6,3 12,0 l2,-14 Z" fill="#8DA3C4" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(.9) + '"/><ellipse cx="' + n(x) + '" cy="' + n(y - 14) + '" rx="8" ry="3.4" fill="#F4F8FC" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(.9) + '"/><path d="M' + n(x - 4) + ',' + n(y - 17) + ' h8 v3 h-8 Z" fill="#E0C9A8"/>';
  };
})();
