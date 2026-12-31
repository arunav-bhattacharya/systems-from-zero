/* iso-objects ce95fe53ac05: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A small tea shop in the style of pro.js: shelves with tins, a counter with a cash box, a table with an open cash book and the person who writes in it, a paper bag of tea.
   Loaded after objects-clinic.js (P.room). u: right and down, v: right and up, z: up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var TIN = [['#93AB90', '#748D72'], ['#C48C7D', '#A06353'], ['#8DA3C4', '#6E86AB'], ['#D9C3A6', '#BCA283'], ['#5E9698', '#47787B'], ['#A394B8', '#84749B']];
  // a tin with a lid and a small label, flat on a wall
  function tin(x, y, w, h, i) { var c = TIN[i % 6]; return r(x, y - h, w, h, c[0], { s: 1, w: .7, rx: 1 }) + r(x - .8, y - h - 2.6, w + 1.6, 3.6, c[1], { s: 1, w: .7, rx: 1 }) + r(x + 2, y - h * .62, w - 4, h * .3, '#F6F1EA', { rx: .6 }); }
  // o.hour: the small hand of the clock, o.min: the long hand (degrees from the top)
  K.TeaShop = function (x, y, o) {
    o = o || {}; var U = 104, V = 66, H = 94, g = '', w, i, j, p = Q(x, y, -88, 48), a = (o.hour || 0) * Math.PI / 180, b = (o.min || 0) * Math.PI / 180;
    for (j = 0; j < 3; j++) { g += r(-86, 30 + j * 21, 124, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 10; i++) g += tin(-83 + i * 12.1, 30 + j * 21, 8.6, 10 + (i * 5 + j * 3) % 4, (i * 5 + j * 2) % 6); }
    g += '<circle cx="66" cy="28" r="12" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' + line('M66,28 l' + n(5.6 * Math.sin(a)) + ',' + n(-5.6 * Math.cos(a)), '#2C4273', 1.8) + line('M66,28 l' + n(8.6 * Math.sin(b)) + ',' + n(-8.6 * Math.cos(b)), '#2C4273', 1.3);
    w = r(-40, 22, 64, 40, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-8,22 V62" stroke="#F7F5F1" stroke-width="2"/>' + r(-42, 62, 68, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.sage, g, w, [-56, 66, -46, 26]) + P.plant(p[0], p[1]);
  };
  // the counter with the cash box on it. o.till: 0 = no box
  K.TeaCounter = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -13, 13, -34, 34) + box(x, y, -11, 11, -32, 32, 0, 30, { t: OAK.t, l: '#DCE4D8', r: '#C3CFBE' }) + box(x, y, -14, 14, -35, 35, 30, 33, OAK);
    if (o.till !== 0) s += box(x, y, -8, 8, -24, -4, 33, 41, { t: '#C9D1DF', l: '#8DA3C4', r: '#6E86AB' }) + box(x, y, -1.4, 1.4, -17, -11, 41, 42.6, { t: '#5B7195', l: '#465A7C', r: '#3A4B69' });
    return s;
  };
  // the open cash book: lines on both pages, two columns at the right. Around the point (x, y) on a table top
  K.CashBook = function (x, y, o) {
    o = o || {}; var s = o.s || 1, i, q = function (u, v, z) { return Q(x, y, u * s, v * s, z * s); }, l = '', L = function (a, b, c) { return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; };
    s = o.s || 1; var out = face([q(-17, -12, 0), q(17, -12, 0), q(17, 12, 0), q(-17, 12, 0)], '#5B7195', { w: .8 }) + face([q(-15.6, -10.6, .6), q(0, -10.6, 2.2), q(0, 10.6, 2.2), q(-15.6, 10.6, .6)], '#fff', { w: .8 }) + face([q(0, -10.6, 2.2), q(15.6, -10.6, .6), q(15.6, 10.6, .6), q(0, 10.6, 2.2)], '#F9F7F3', { w: .8 });
    for (i = 0; i < 5; i++) l += L(q(-13.4 + i * 2.8, -8, 1 + i * .24), q(-13.4 + i * 2.8, 8, 1 + i * .24)) + L(q(2.4 + i * 2.8, -8, 2 - i * .24), q(2.4 + i * 2.8, 8, 2 - i * .24));
    return out + '<path d="' + l + '" stroke="#9FB0CC" stroke-width="' + lw(.9) + '" fill="none"/>';
  };
  // the table of the bookkeeper: he sits behind it and writes. o.who: a Figure
  K.BookTable = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -4, 15), a = Q(x, y, -5, -1, 28.2), s = shadow(x, y, -34, 34, -15, 15), L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
    s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    s += box(x, y, -31, 31, -11, 12, 0, 25, L) + box(x, y, -34, 34, -14, 14, 25, 28, OAK) + K.CashBook(a[0], a[1]);
    return s + box(x, y, 18, 31, -4, 9, 28, 35, { t: '#C9D1DF', l: '#8DA3C4', r: '#6E86AB' }) + box(x, y, 23, 26, 1, 4, 35, 36.4, { t: '#5B7195', l: '#465A7C', r: '#3A4B69' });
  };
  // a small paper bag of tea
  K.TeaBag = function (x, y, o) { o = o || {}; var c = TIN[(o.i || 0) % 6]; return box(x, y, -6, 6, -4, 4, 0, 15, { t: '#F6F1EA', l: '#E8DFD3', r: '#D2C6B6' }) + '<g transform="' + P.onU(x, y, -4, 15) + '">' + r(-4, 4.4, 8, 6, c[0], { s: 1, w: .6, rx: .8 }) + '</g>'; };
})();
