/* iso-objects a1c9a1bbb1dc: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A classroom in the style of pro.js: a blackboard, a clock, a door, the desk of the teacher, the small desks of the class, and a folder with pages that gets thicker.
   Loaded after objects-clinic.js (P.room). u: right and down, v: right and up, z: up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var DESK = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
  // o.hour: the small hand of the clock, o.min: the long hand (degrees from the top)
  K.Classroom = function (x, y, o) {
    o = o || {}; var U = 106, V = 72, H = 96, g, w, a = (o.hour === undefined ? 240 : o.hour) * Math.PI / 180, b = (o.min || 0) * Math.PI / 180;
    g = r(-58, 18, 96, 46, '#B08C66', { s: 1, rx: 1 }) + r(-55, 21, 90, 40, '#4C6A63') + line('M-48,30 H-14 M-48,38 H-24 M-48,46 H-18', '#E9F0EC', 1.7) + line('M2,50 L14,30 L26,50 Z', '#E9F0EC', 1.5) + r(-50, 64, 80, 2.8, '#D9C3A6', { s: 1 }) + r(-30, 62.4, 9, 1.8, '#fff') + r(-16, 62.4, 6, 1.8, '#C48C7D');
    g += '<circle cx="66" cy="28" r="12" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' + line('M66,28 l' + n(5.6 * Math.sin(a)) + ',' + n(-5.6 * Math.cos(a)), '#2C4273', 1.8) + line('M66,28 l' + n(8.6 * Math.sin(b)) + ',' + n(-8.6 * Math.cos(b)), '#2C4273', 1.3);
    w = r(-46, 24, 40, H - 24, '#C9B08F', { s: 1 }) + r(-43, 27, 34, H - 27, '#2F3A52') + r(18, 22, 44, 36, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M40,22 V58" stroke="#F7F5F1" stroke-width="2"/>' + r(16, 58, 48, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.blue, g, w, 0);
  };
  // a folder: two covers and a pile of pages. o.h: height of the pile, o.s: size, o.open: without the front cover, o.top: lines on the first page
  K.SchoolFolder = function (x, y, o) {
    o = o || {}; var s = o.s || 1, h = o.h === undefined ? 3 : o.h, B = function (u0, u1, v0, v1, z0, z1, c, f) { return box(x, y, u0 * s, u1 * s, v0 * s, v1 * s, z0 * s, z1 * s, c, f); }, C = { t: '#8DA3C4', l: '#6E86AB', r: '#5B7195' }, i, d = '', g = '', q = function (u, v, z) { return Q(x, y, u * s, v * s, z * s); };
    g = B(-26, 26, -18, 18, 0, 1.4, C) + B(-30, -26, -12, -2, 0, 1.4, { t: '#C48C7D', l: '#A06353', r: '#8E4F41' });
    if (h) { g += B(-23, 23, -16, 16, 1.4, 1.4 + h, { t: '#fff', l: '#EDF0F5', r: '#D9DFEA' }); for (i = 1; i * 1.7 < h; i++) { var a = q(-23, -16, 1.4 + i * 1.7), b = q(23, -16, 1.4 + i * 1.7), c = q(23, 16, 1.4 + i * 1.7); d += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' L' + n(c[0]) + ',' + n(c[1]) + ' '; } g += '<path d="' + d + '" fill="none" stroke="#A9B4C8" stroke-width="' + lw(.7) + '"/>'; }
    if (o.open !== 0 && h) { d = ''; for (i = 0; i < 6; i++) { var e = q(-18 + i * 6, -11, 1.6 + h), f = q(-18 + i * 6, 11 - (i * 5) % 9, 1.6 + h); d += 'M' + n(e[0]) + ',' + n(e[1]) + ' L' + n(f[0]) + ',' + n(f[1]) + ' '; } g += '<path d="' + d + '" fill="none" stroke="#9FB0CC" stroke-width="' + lw(1.1) + '" stroke-linecap="round"/>'; }
    if (o.open === 0) g += B(-26, 26, -18, 18, 1.4 + h, 2.8 + h, C);
    return g;
  };
  // the desk of the teacher. o.who: a Figure that sits behind it, o.h: height of the pages in the folder, 0 = no folder
  K.TeacherDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -4, 15), a = Q(x, y, 1, -1, 28), s = shadow(x, y, -36, 36, -15, 15);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    s += box(x, y, -33, 33, -11, 12, 0, 25, DESK) + box(x, y, -36, 36, -14, 14, 25, 28, OAK);
    return s + (o.h ? K.SchoolFolder(a[0], a[1], { h: o.h, s: .62 }) : '');
  };
  // one sheet of paper that lies flat, with lines. o.s: size, o.c: colour of a mark at its corner
  K.Sheet = function (x, y, o) {
    o = o || {}; var s = o.s || 1, q = function (u, v) { return Q(x, y, u * s, v * s, 0); }, d = '', i, a, b;
    for (i = 0; i < 6; i++) { a = q(-18 + i * 6, -11); b = q(-18 + i * 6, 11 - (i * 5) % 9); d += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }
    return face([q(-23, -16), q(23, -16), q(23, 16), q(-23, 16)], o.f || '#fff', { w: .9 }) + '<path d="' + d + '" fill="none" stroke="' + (o.c || '#9FB0CC') + '" stroke-width="' + lw(1.1) + '" stroke-linecap="round"/>';
  };
  // a paper bin. o.full: a sheet looks out of it
  K.PaperBin = function (x, y, o) {
    o = o || {}; var e = function (z, a, b) { return '<ellipse cx="' + x + '" cy="' + n(y - z) + '" rx="' + a + '" ry="' + b + '" '; }, st = ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + lw(1) + '"/>';
    return shadow(x, y, -11, 11, -11, 11) + '<path d="M' + (x - 13) + ',' + y + ' A13,6.5 0 0 0 ' + (x + 13) + ',' + y + ' L' + (x + 17) + ',' + (y - 32) + ' H' + (x - 17) + ' Z" fill="#8792A8"' + st + e(32, 17, 8) + 'fill="#5B6785"' + st + (o.full ? '<path d="M' + (x - 9) + ',' + (y - 30) + ' l3,-15 l13,4 l1,12 Z" fill="#fff"' + st : '');
  };
  // a small desk with a chair for one child
  K.PupilDesk = function (x, y) {
    var L = { t: '#DDE2EB', l: '#8792A8', r: '#6B7690' }, leg = function (u, v) { return box(x, y, u, u + 1.6, v, v + 1.6, 0, 17, L); };
    return shadow(x, y, -14, 14, -20, 9) + leg(-12, 5) + leg(10, 5) + leg(-12, -9) + leg(10, -9) + box(x, y, -14, 14, -11, 9, 17, 19, OAK) + box(x, y, -7, 7, -26, -16, 9, 11, { t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' }) + box(x, y, -7, -5.4, -26, -24.4, 0, 9, L) + box(x, y, 5.4, 7, -26, -24.4, 0, 9, L) + box(x, y, -7, 7, -27.4, -26, 11, 24, { t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' });
  };
})();
