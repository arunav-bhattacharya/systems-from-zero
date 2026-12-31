/* iso-objects 50d64ce7f6e8: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A swimming club in the style of pro.js: an indoor pool with lanes, and the table with the paper member book, the pad and the phone.
   Loaded after objects-clinic.js (P.room) and objects-tea.js (K.CashBook). u: right and down, v: right and up, z: up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow;
  var line = function (d, c, w, a) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + lw(w) + '" stroke-linecap="round" stroke-linejoin="round"' + (a || '') + '/>'; };
  var pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  // the hall: windows with daylight, a clock, small flags, a door. The pool is a hole in the floor with four lanes. o.swim: number of swimmers (0 to 4)
  K.SwimHall = function (x, y, o) {
    o = o || {}; var U = 116, V = 78, H = 92, g = '', w = '', i, s, z = -7, a = -92, b = 96, c = -58, d = 34, q = function (u, v, h) { return Q(x, y, u, v, h || 0); };
    for (i = 0; i < 4; i++) g += r(-104 + i * 40, 14, 34, 40, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M' + (-87 + i * 40) + ',14 V54 M' + (-104 + i * 40) + ',34 h34" stroke="#F7F5F1" stroke-width="1.8"/>';
    g += '<circle cx="80" cy="32" r="12" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' + '<path d="M80,32 V24 M80,32 L86,35" stroke="#2C4273" stroke-width="1.8" stroke-linecap="round"/>';
    w = r(-60, 24, 34, H - 24, '#8DA3C4', { s: 1 }) + r(-57, 27, 28, H - 27, '#D6E2F0') + r(4, 26, 52, 26, '#2C4273', { s: 1, rx: 2 }) + '<path d="M10,39 q5,-6 10,0 t10,0 t10,0 t10,0 M10,45 q5,-6 10,0 t10,0 t10,0 t10,0" fill="none" stroke="#fff" stroke-width="2"/>';
    s = P.room(x, y, U, V, H, T.blue, g, w, 0);
    s += face([q(a - 5, c - 5), q(b + 5, c - 5), q(b + 5, d + 5), q(a - 5, d + 5)], '#F7F5F1', { w: .9 });
    // the rim is filled with water. The two far walls stand above it, cut where the near rim hides them
    s += face([q(a, c), q(b, c), q(b, d), q(a, d)], '#A9CFE2', { w: 0 }) + face([q(a, d), q(b, d), q(b, d + z), q(a, d, z)], '#6E9DBB', { w: .5 }) + face([q(a, c), q(a, d), q(a, d, z), q(a - z, c)], '#86B2CC', { w: .5 });
    for (i = 1; i < 4; i++) s += line('M' + pt(q(a - z, c + i * 23)) + ' L' + pt(q(b - 1, c + i * 23)), i === 2 ? '#C07F6E' : '#F7F5F1', 2.2, ' stroke-dasharray="7 4"');
    s += line('M' + pt(q(a, c)) + ' L' + pt(q(b, c)) + ' L' + pt(q(b, d)) + ' L' + pt(q(a, d)) + ' Z', HL, 1.1, ' stroke-opacity=".55"');
    for (i = 0; i < 4; i++) { var e = q(a - 11, c + 11.5 + i * 23); s += box(e[0], e[1], -4, 4, -5, 5, 0, 7, { t: '#fff', l: '#DCE3EE', r: '#B9C6DA' }); }
    for (i = 0; i < (o.swim === undefined ? 3 : o.swim); i++) { e = q([-8, 44, -46, 66][i], c + 11.5 + [3, 1, 2, 0][i] * 23, z / 2); s += K.Swimmer(e[0], e[1], { c: ['#C07F6E', '#2C4273', '#93AB90', '#B98A5E'][i] }); }
    return s;
  };
  // a room at home in the evening: a window with the moon, a shelf, a picture, a plant
  K.EveningRoom = function (x, y) {
    var U = 104, V = 66, H = 92, g, w, p = Q(x, y, 92, 54);
    g = r(-84, 14, 56, 42, '#2C4273', { s: 1, rx: 1 }) + '<path d="M-42,20 a8,8 0 1 0 7,12 a7,7 0 0 1 -7,-12 Z" fill="#F6F1EA"/><path d="M-56,14 V56" stroke="#F7F5F1" stroke-width="2"/>' + r(-87, 56, 62, 2.4, '#fff', { s: 1 }) + r(2, 30, 62, 3, '#D9C3A6', { s: 1 });
    g += [[5, 17, '#5E9698'], [11, 15, '#C07F6E'], [17, 18, '#8DA3C4'], [23, 14, '#E6E1D8'], [29, 17, '#5B7195'], [48, 10, '#93AB90']].map(function (b) { return r(b[0], 30 - b[1], b[0] === 48 ? 12 : 5, b[1], b[2], { s: 1, w: .6 }); }).join('');
    w = r(-44, 24, 38, H - 24, '#C9B08F', { s: 1 }) + r(-41, 27, 32, H - 27, '#D9C3A6') + '<circle cx="-14" cy="60" r="1.8" fill="#6B7690"/>' + r(16, 24, 34, 26, '#fff', { s: 1, rx: 1 }) + r(19, 27, 28, 20, '#A9CFE2') + '<path d="M21,41 q3.4,-4 6.6,0 t6.6,0 t6.6,0" fill="none" stroke="#fff" stroke-width="1.8"/>';
    return P.room(x, y, U, V, H, T.navy, g, w, [-70, 66, -44, 30]) + P.plant(p[0], p[1]);
  };
  // a swimmer in the water who moves right and down. o.c: the cap
  K.Swimmer = function (x, y, o) {
    o = o || {}; return '<path d="M' + (x - 26) + ',' + (y - 13) + ' q8,1 12,6 M' + (x - 21) + ',' + (y - 16) + ' q9,2 13,7" fill="none" stroke="#A9C9DE" stroke-width="' + lw(1.6) + '" stroke-linecap="round"/><ellipse cx="' + (x - 7) + '" cy="' + (y - 4) + '" rx="8" ry="3.6" transform="rotate(27 ' + (x - 7) + ' ' + (y - 4) + ')" fill="#A97C5F"/><path d="M' + (x - 4) + ',' + (y - 5) + ' q7,-10 15,-3" fill="none" stroke="#A97C5F" stroke-width="' + lw(3.4) + '" stroke-linecap="round"/><circle cx="' + (x + 3) + '" cy="' + (y - 3) + '" r="5" fill="#A97C5F"/><path d="M' + (x - 2.4) + ',' + (y - 3.4) + ' a5.4,5.4 0 0 1 10.8,-.6 q-5,-2.4 -10.8,.6 Z" fill="' + (o.c || '#2C4273') + '" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + lw(.7) + '"/>';
  };
  // a phone that lies flat
  K.FlatPhone = function (x, y, o) { var s = (o && o.s) || 1; return box(x, y, -5 * s, 5 * s, -9 * s, 9 * s, 0, 1.6 * s, { t: '#2F3A52', l: '#232D42', r: '#1B2435' }) + face([Q(x, y, -4 * s, -8 * s, 1.6 * s), Q(x, y, 4 * s, -8 * s, 1.6 * s), Q(x, y, 4 * s, 8 * s, 1.6 * s), Q(x, y, -4 * s, 8 * s, 1.6 * s)], (o && o.on) ? '#BFD0E4' : '#5B6785', { w: 0 }); };
  // a small pad with a few lines. o.m: number of lines
  K.NotePad = function (x, y, o) {
    o = o || {}; var s = o.s || 1, i, d = '', q = function (u, v, z) { return Q(x, y, u * s, v * s, z * s); };
    for (i = 0; i < (o.m === undefined ? 3 : o.m); i++) d += 'M' + pt(q(-5 + i * 4, -6, 2.6)) + ' L' + pt(q(-5 + i * 4, 6 - (i * 3) % 5, 2.6)) + ' ';
    return box(x, y, -10 * s, 10 * s, -8 * s, 8 * s, 0, 2.6 * s, { t: '#FFFDF8', l: '#EDE7DB', r: '#D9D0BF' }) + face([q(-10, -8, 2.6), q(-7.4, -8, 2.6), q(-7.4, 8, 2.6), q(-10, 8, 2.6)], '#C07F6E', { w: .6 }) + '<path d="' + d + '" stroke="#7E92B5" stroke-width="' + lw(1) + '" fill="none" stroke-linecap="round"/>';
  };
  // the table at home: a person writes in the member book. o.who: a Figure, o.two: a second, new book, o.pad and o.phone: the things for a call
  K.ClubTable = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -6, 15), s = shadow(x, y, -46, 46, -16, 15), a, L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, leg = function (u, v) { return box(x, y, u, u + 4, v, v + 4, 0, 25, L); };
    s += leg(-43, 9) + leg(39, 9);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    s += leg(-43, -13) + leg(39, -13) + box(x, y, -46, 46, -16, 15, 25, 28, OAK);
    if (o.book !== 0 && o.book !== 'new') { a = Q(x, y, o.two ? -24 : -9, -2, 28.2); s += K.CashBook(a[0], a[1], { s: .96 }); }
    if (o.two || o.book === 'new') { a = Q(x, y, 14, -2, 28.2); s += K.CashBook(a[0], a[1], { s: .96 }); }
    if (o.pad) { a = Q(x, y, 21, -4, 28); s += K.NotePad(a[0], a[1], { m: o.pad === true ? 3 : o.pad }); }
    if (o.phone) { a = Q(x, y, 37, 0, 28); s += K.FlatPhone(a[0], a[1], { on: o.phone === 'on' }); }
    return s;
  };
})();
