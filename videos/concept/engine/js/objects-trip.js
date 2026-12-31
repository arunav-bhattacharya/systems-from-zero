/* The yard of a school with a bus, in the style of pro.js. PRO.K:
   SchoolYard                     a paved yard: the front of the school at the back (windows, a door, a sign), a low hedge at the left
   SchoolBus {open, kids, c}      a bus along u, its front to the right, its door on the side near us; open: 1 the door is open; kids: 0..5 heads in the windows
   Pupil {top, topD, hair, ...}   a child with a backpack; the options of Figure
   ListTeacher {flip, ...}        an adult with a list on a board; the options of Figure
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var STONE = { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' }, HEDGE = { t: '#B4C7B0', l: '#93AB90', r: '#7C9679' }, WALL = { t: '#EFE4D8', l: '#EFE8DE', r: '#D9CDBE' };
  var PAINT = { cream: { t: '#FBF8F1', l: '#F3EEE3', r: '#DDD6C7', s: '#5E9698' }, blue: { t: '#C9D8EA', l: '#A9BDDA', r: '#8DA3C4', s: '#3A4F7E' } };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };

  K.SchoolYard = function (x, y) {
    var U = 156, V = 84, H = 104, s = shadow(x, y + 5, -U, U, -V, V), f = '', i, d = '', a, b;
    s += box(x, y, -U, U, -V, V, -5, 0, STONE);
    for (i = -120; i <= 120; i += 40) { a = Q(x, y, i, -V); b = Q(x, y, i, V - 14); d += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }
    for (i = -44; i <= 36; i += 40) { a = Q(x, y, -U, i); b = Q(x, y, U, i); d += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }
    s += line(d, '#D9D3C8', .9);
    // the front of the school
    s += box(x, y, -U, U, V - 12, V, 0, H, WALL);
    for (i = 0; i < 6; i++) if (i !== 4) f += r(-144 + i * 50, 20, 34, 26, '#D6E2F0', { s: 1, rx: 1 }) + line('M' + (-127 + i * 50) + ',20 V46', '#fff', 1.8) + r(-146 + i * 50, 46, 38, 2.6, '#fff', { s: 1, w: .7 });
    for (i = 0; i < 6; i++) if (i !== 4) f += r(-144 + i * 50, 62, 34, 24, '#D6E2F0', { s: 1, rx: 1 }) + line('M' + (-127 + i * 50) + ',62 V86', '#fff', 1.8) + r(-146 + i * 50, 86, 38, 2.6, '#fff', { s: 1, w: .7 });
    f += r(54, 56, 38, 48, '#C9B08F', { s: 1 }) + r(57, 59, 15, 45, '#3F4B66') + r(74, 59, 15, 45, '#3F4B66') + r(44, 21, 58, 22, '#2C4273', { s: 1, rx: 2 }) + '<text x="73" y="36.8" text-anchor="middle" style="font:700 14.2px Nunito,sans-serif;fill:#fff">School</text>' + r(-U, 0, 2 * U, 5, '#C9B9A4');
    s += g(onU(x, y, V - 12, H), f) + box(x, y, -U - 2, U + 2, V - 15, V + 2, H, H + 5, { t: '#A9BAD4', l: '#8DA3C4', r: '#6E86AB' });
    return s + box(x, y, -U + 3, -U + 14, -V + 8, V - 16, 0, 20, HEDGE);
  };

  K.SchoolBus = function (x, y, o) {
    o = o || {}; var c = PAINT[o.c || 'cream'], L = 92, V = 25, z0 = 11, H = 78, s = shadow(x, y, -L, L, -V, V), f = '', w = '', i, skin = ['#E8BE9C', '#B9835B', '#7A4F36', '#E8BE9C', '#CF9C74'], hair = ['#4A3A33', '#2B2E3B', '#20242F', '#8A5F3F', '#33302F'];
    var wheel = function (u) { return '<circle cx="' + u + '" cy="' + (H - 9) + '" r="12" fill="#2B3650" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/><circle cx="' + u + '" cy="' + (H - 9) + '" r="5.2" fill="#C9D1DF"/>'; };
    s += box(x, y, -L, L, -V, V, z0, H, c);
    // the side near us: a coloured band, five windows, the door behind the front wheel
    f += r(-L, 46, 2 * L, 7, c.s);
    for (i = 0; i < 5; i++) f += r(-L + 7 + i * 28, 11, 24, 25, '#D6E2F0', { s: 1, rx: 2 }) + (i < (o.kids || 0) ? '<circle cx="' + (-L + 19 + i * 28) + '" cy="27" r="6.4" fill="' + skin[i] + '"/><path d="M' + (-L + 12.4 + i * 28) + ',26 a6.6,7 0 0 1 13.2,0 q-6.6,-4 -13.2,0 Z" fill="' + hair[i] + '"/><path d="M' + (-L + 10 + i * 28) + ',36 q9,-6 18,0 Z" fill="' + ['#C07F6E', '#8DA3C4', '#93AB90', '#84749B', '#5E9698'][i] + '"/>' : '');
    f += r(54, 11, 26, 52, o.open ? '#5B6785' : '#BFD0E4', { s: 1, rx: 1 }) + (o.open ? r(54, 11, 5, 52, '#D6E2F0', { s: 1 }) + r(75, 11, 5, 52, '#D6E2F0', { s: 1 }) + r(59, 56, 16, 7, '#A9B2C4') : line('M67,11 V63', '#8792A8', 1.6));
    f += wheel(-56) + wheel(38);
    s += g(onU(x, y, -V, H), f);
    // the front: the wide window and two lamps
    w = r(-V + 4, 9, 2 * V - 8, 28, '#BFD0E4', { s: 1, rx: 2 }) + r(-V, 46, 2 * V, 7, c.s) + '<circle cx="' + (-V + 8) + '" cy="59" r="3.4" fill="#fff" stroke="#8792A8"/><circle cx="' + (V - 8) + '" cy="59" r="3.4" fill="#fff" stroke="#8792A8"/>' + r(-V + 4, 2, 2 * V - 8, 5.4, '#2C4273', { rx: 1 });
    return s + g(onV(x, y, L, H), w);
  };

  K.Pupil = function (x, y, o) {
    o = o || {}; var z = .74, bag = '<path d="M-13,-46 q-7,1 -7,9 v11 q0,4 4,4 h5 Z" fill="' + (o.bag || '#C07F6E') + '" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(1) + '"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ')">' + (o.flip ? '<g transform="scale(-1 1)">' + bag + '</g>' : bag) + K.Figure(0, 0, o) + '</g>';
  };
  K.ListTeacher = function (x, y, o) {
    o = Object.assign({ pose: 'carry', top: '#84749B', topD: '#6B5D82', hair: '#8A8F9C', pants: '#3F4B66', pantsD: '#323D56', glasses: 1 }, o || {}); var m = o.flip ? -1 : 1;
    return K.Figure(x, y, o) + '<g transform="translate(' + n(x + 13 * m) + ' ' + n(y - 40) + ') scale(' + m + ' 1) rotate(8)">' + r(-7, -10, 15, 20, '#B98A5E', { s: 1, rx: 1 }) + r(-5.4, -7.6, 11.8, 16, '#fff', { s: 1, w: .6 }) + line('M-3.4,-3.6 h7.4 M-3.4,0 h7.4 M-3.4,3.6 h5', '#8DA3C4', 1.1) + r(-2.4, -11.6, 6, 3, '#6E7C97', { rx: 1 }) + '</g>';
  };
})();
