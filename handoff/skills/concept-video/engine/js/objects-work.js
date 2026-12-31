/* iso-objects eb7ab4f7dc07: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Offices and desks, in the style of pro.js. PRO.K:
   WorkDesk {who, kind, full}     a person who works at a desk; kind: laptop, or exam = two sheets of paper; full: 1 = the left sheet has notes; who: a Figure, 0 = nobody
   SortingDesk {who, trays}       a wide desk with trays for letters; trays: [[blue, sage or sand, how many letters, 1 = a red letter on top], ...]
   MeetingTable {who, papers}     a long table with papers; who: up to three Figures that sit behind it; papers: how many (3)
   MeetingRoom {board}            a room with a whiteboard, a window and a rug; board: 1 = a design on the whiteboard
   OfficeRoom {tone}              a calm office: a shelf with binders, a window, a clock
   MailRoom {n}                   a mail room with a rack of six trays; n: letters in the trays, 0 to 18
   ParcelShop {gone}              a shop with shelves of parcels; gone: 1 = the three parcels with a blue label are not there
   FrontDesk {}                   the front desk of an office with a screen; it lies along v
   TaskBoard {n, done, legs}      a board with task cards; n: 0 to 3 cards; done: how many have a tick; legs: 0 = for a wall
   PaperStack {n}                 sheets of paper on top of each other
   BookRow {order}                a low shelf with a row of books; order: [[height, colour], ...], 8 at most; colours: b, s, r, t, v, o
   GuestBook {l, r, gone, s}      a large open book on a board; l, r: the numbers of the two pages; gone: 1 = a page in the middle is torn out
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, onU = P.onU, r = P.r, n = P.n, ln = P.stroke;
  var FRONT = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, C6 = ['#C48C7D', '#7FB3AC', '#A9B27E', '#8DA3C4', '#A595BE', '#C9A27E'];
  var put = function (x, y, s) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')">' + s + '</g>'; }, wall = function (x, y, v, z, s) { return '<g transform="' + onU(x, y, v, z) + '">' + s + '</g>'; };
  // a person who works at a desk; kind: laptop, or exam = two sheets of paper; full: 1 = the left sheet has notes; who: a Figure, 0 = nobody
  K.WorkDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -4, 15), s = o.who ? put(p[0], p[1] + 11, K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 }))) : '';
    if (o.kind !== 'exam') return s + K.Desk(x, y, {});
    return s + K.TeacherDesk(x, y, {}) + [[-17, 0], [10, 1]].map(function (c, i) {
      var f = function (u, v) { var q = Q(x, y, c[0] + u, c[1] + v, 28.4); return n(q[0]) + ',' + n(q[1]); }, l = '', j;
      if (i || o.full) for (j = 0; j < (i ? 1 : 5); j++) l += ln('M' + f(-7, 6 - j * 3) + ' L' + f(i ? 1 : [7, 5, 8, 4, 6][j], 6 - j * 3), i ? '#2C4273' : '#9AA8C0', 1);
      return '<path d="M' + f(-10, -9) + ' L' + f(10, -9) + ' L' + f(10, 9) + ' L' + f(-10, 9) + ' Z" fill="' + (i ? '#fff' : '#F6EFD9') + '" stroke="#8793AC" stroke-width=".8" stroke-linejoin="round"/>' + l;
    }).join('');
  };
  // one flat tray with m letters; bad: a red letter on top
  function tray(x, y, c, m, bad) {
    c = { blue: { t: '#C3D3E8', l: '#8DA3C4', r: '#6E86AB' }, sage: { t: '#C9DAC7', l: '#93AB90', r: '#748D72' }, sand: { t: '#E6D5BC', l: '#CDB48F', r: '#B59A73' } }[c] || T.blue;
    var s = box(x, y, -12, 12, -9.5, 9.5, 0, 1.4, c, { w: .7 }) + box(x, y, -12, 12, 8.6, 9.5, 1.4, 7, c, { w: .7 }) + box(x, y, -12, -11.1, -9.5, 8.6, 1.4, 7, c, { w: .7 }), i, a, red;
    for (i = 0; i < (m || 0); i++) { a = Q(x, y, i % 2 ? .6 : -.5, i % 2 ? -.4 : .5, 2 + i * 1.5); red = bad && i === m - 1; s += K.Sheet(a[0], a[1], { s: .42, c: red ? '#C07F6E' : '#9FB0CC', f: red ? '#F4E2DD' : '#fff' }); }
    return s + box(x, y, -11.1, 12, -9.5, -8.6, 1.4, 4.4, c, { w: .7 }) + box(x, y, 11.1, 12, -8.6, 8.6, 1.4, 4.4, c, { w: .7 });
  }
  // a wide desk with trays for letters; trays: [[blue, sage or sand, how many letters, 1 = a red letter on top], ...]; who: the Figure behind it
  K.SortingDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -2, 18), s = P.shadow(x, y, -52, 52, -15, 15);
    if (o.who) s += put(p[0], p[1] + 9, K.Figure(0, 0, Object.assign({ pose: 'type' }, o.who)));
    s += box(x, y, -48, 48, -11, 12, 0, 25, FRONT) + box(x, y, -52, 52, -14, 14, 25, 28, OAK);
    return s + (o.trays || [['blue', 3], ['sage', 2], ['sand', 2, 1]]).map(function (q, i) { var a = Q(x, y, -34 + i * 34, 0, 28.2); return tray(a[0], a[1], q[0], q[1], q[2]); }).join('');
  };
  // a long table with papers; who: up to three Figures that sit behind it; papers: how many (3)
  K.MeetingTable = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -56, 56, -16, 15), leg = function (u, v) { return box(x, y, u, u + 4, v, v + 4, 0, 25, FRONT); }, a, i, m = o.papers === undefined ? 3 : o.papers;
    s += leg(-52, 9) + leg(48, 9);
    (o.who || []).slice(0, 3).forEach(function (w, j) { var p = Q(x, y, -34 + j * 32, 17); if (w) s += put(p[0], p[1] + 11, K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, w, { flip: 1 }))); });
    s += leg(-52, -13) + leg(48, -13) + box(x, y, -56, 56, -16, 15, 25, 28, OAK);
    for (i = 0; i < Math.min(3, m); i++) { a = Q(x, y, -34 + i * 32, -4, 28.2); s += K.Sheet(a[0], a[1], { s: .42, c: ['#8DA3C4', '#C48C7D', '#93AB90'][i] }); }
    return s;
  };
  // a room with a whiteboard, a window and a rug; board: 1 = a design on the whiteboard
  K.MeetingRoom = function (x, y, o) {
    var p = Q(x, y, 92, 50), w = P.hang(-52, 18, 92, 48, 2) + r(-52, 18, 92, 48, '#CBD2DF', { s: 1, rx: 2 }) + r(-49, 21, 86, 42, '#fff', { rx: 1 });
    if (o && o.board) w += r(-42, 28, 18, 12, '#C3D3E8', { rx: 1.5 }) + r(-15, 28, 18, 12, '#C9DAC7', { rx: 1.5 }) + r(12, 28, 18, 12, '#C3D3E8', { rx: 1.5 }) + r(-15, 47, 18, 11, '#E6D5BC', { rx: 1.5 }) + ln('M-23,34 h7 M4,34 h7 M-6,46 v-5', '#5B7195', 1.6);
    return P.room(x, y, 104, 62, 100, T.plum, w, P.view(-34, 26, 56, 42, 3, {}), [-62, 72, -44, 24]) + P.plant(p[0], p[1]);
  };
  // a calm office: a shelf with binders, a window, a clock; tone: the colour of the walls
  K.OfficeRoom = function (x, y, o) {
    var b = '', i, j, F = ['#8DA3C4', '#93AB90', '#C9B08F', '#A394B8', '#7E93B8', '#C07F6E'];
    for (j = 0; j < 2; j++) { b += r(-54, 32 + j * 22, 66, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 9; i++) b += r(-52 + i * 7, 14 + j * 22 + (i * 5 + j) % 3, 6, 18 - (i * 5 + j) % 3, F[(i * 5 + j * 2) % 6], { s: 1, w: .5 }) + r(n(-50.8 + i * 7), 20 + j * 22, 3.4, 5, '#fff'); }
    b += '<circle cx="42" cy="26" r="11" fill="#fff" stroke="#8793AC" stroke-width="2"/>' + ln('M42,26 V19 M42,26 L47,29', '#46536E', 1.6);
    return P.room(x, y, 92, 60, 88, T[(o || {}).tone] || T.blue, b, P.view(-34, 16, 58, 36, 2), 0, { ground: 'tile' });
  };
  // a mail room with a rack of six trays, a door and a window; n: letters in the trays, 0 to 18
  K.MailRoom = function (x, y, o) {
    var m = o && o.n !== undefined ? o.n : 9, i, j, c, q, k, p = Q(x, y, -70, 46), s, w = r(-44, 22, 36, 72, '#C9B08F', { s: 1 }) + r(-41, 25, 30, 69, '#D9C3A6') + '<circle cx="-15" cy="58" r="1.8" fill="#6B7690"/>', g = '';
    s = P.room(x, y, 98, 60, 94, T.sage, P.view(-84, 14, 40, 30, 2), w, 0, { ground: 'tile' }) + P.plant(p[0], p[1]) + box(x, y, -24, 78, 44, 58, 0, 70, OAK, { R: 2 });
    for (i = 0; i < 6; i++) {
      c = -19 + i % 3 * 33; q = i < 3 ? 6 : 38; k = Math.min(3, Math.floor(m / 6) + (i < m % 6 ? 1 : 0)); g += r(c, q, 28, 24, '#8D7455', { rx: 1.6 });
      for (j = k - 1; j >= 0; j--) g += r(c + 4 + j, q + 9.6 - j * 3, 19, 10, '#fff', { s: 1, rx: .8 });
      g += r(c + 2, q + 14, 24, 8, '#F4F1EB', { rx: .8 }) + r(c + 2, q + 17, 24, 1, '#C9C0B2') + r(c + 6, q - 4.4, 16, 3.4, C6[i], { rx: 1 });
    }
    return s + wall(x, y, 44, 70, g);
  };
  // a shop with shelves of parcels; gone: 1 = the three parcels with a blue label are not there
  K.ParcelShop = function (x, y, o) {
    var p = Q(x, y, 92, 50), s = P.hang(-78, 14, 142, 62, 3) + r(-78, 14, 142, 62, '#EDE3D3', { s: 1, rx: 2 }), i, j, u, b, m = 0, W = [22, 17, 24, 18, 21, 23, 19, 20, 24, 18, 22, 17], H = [17, 21, 14, 19, 16, 20, 18, 15, 20, 21, 14, 18], B = { 1: 1, 5: 1, 10: 1 };
    for (j = 0; j < 2; j++) { u = -74; b = 43 + j * 30; for (i = 0; i < 6; i++, m++) { if (!(o && o.gone && B[m])) s += r(u, b - H[m], W[m], H[m], ['#DCC7A6', '#CDB48F', '#D6BE9B'][m % 3], { s: 1, w: .6, rx: 1 }) + r(u + 4, b - H[m] + 4, W[m] - 8, 6, B[m] ? '#2C4273' : '#fff', { rx: .8 }); u += W[m] + 2; } s += r(-78, b, 142, 3, OAK.t, { s: 1, w: .6 }); }
    return P.room(x, y, 104, 62, 100, T.blue, s, P.view(-34, 26, 56, 42, 3, {}), [-62, 72, -44, 24]) + P.plant(p[0], p[1]);
  };
  // the front desk of an office with a screen; it lies along v
  K.FrontDesk = function (x, y) {
    return P.shadow(x, y, -11, 11, -30, 30) + box(x, y, -9, 9, -28, 28, 0, 31, { t: '#E9DDC9', l: '#C9B08F', r: '#B49A78' }, { R: 3 }) + box(x, y, -11, 11, -30, 30, 31, 34, { t: '#F3EBDD', l: '#D9C3A6', r: '#C9B08F' }, { R: 3 }) + box(x, y, -6, 0, 11, 19, 34, 35, { t: '#6B7690', l: '#4E5B78', r: '#46536E' }, { R: 1 }) + box(x, y, -4, -2, 6, 24, 36, 50, { t: '#6B7690', l: '#4E5B78', r: '#5E7093' }, { R: 1 });
  };
  // a board with task cards; n: 0 to 3 cards; done: how many of them have a tick; legs: 0 = for a wall
  K.TaskBoard = function (x, y, o) {
    o = o || {}; var i, u, d, m = o.n === undefined ? 3 : Math.min(3, o.n), z = o.legs === 0 ? 0 : 16, W = { t: '#D9C3A2', l: '#CDB592', r: '#B59A78' }, s = '', g = r(-39, 4, 78, 40, '#EDE1CE', { rx: 1 });
    if (z) s += P.shadow(x, y, -38, 38, -7, 7) + [-32, 32].map(function (a) { return box(x, y, a - 2, a + 2, -8, 8, 0, 3, OAK, { R: 1 }) + box(x, y, a - 1.6, a + 1.6, 0, 3, 3, 40, OAK, { R: .8 }); }).join('');
    s += box(x, y, -43, 43, -2, 1, z, z + 48, W, { R: 1 });
    for (i = 0; i < m; i++) { u = -35 + i * 25; d = i < (o.done || 0); g += r(u, 9, 20, 29, d ? '#DDEBDA' : '#fff', { s: 1, w: .6, rx: 1 }) + '<circle cx="' + (u + 10) + '" cy="10.6" r="1.7" fill="' + ['#8DA3C4', '#C48C7D', '#93AB90'][i] + '"/>' + ln('M' + (u + 4) + ',19 h12 M' + (u + 4) + ',24 h9', '#9FB0CC', 1.8) + (d ? ln('M' + (u + 5.4) + ',31 l3.4,3.4 l6,-7', '#5E8B6A', 2.2) : ''); }
    return s + wall(x, y, -2, z + 48, g);
  };
  // sheets of paper on top of each other; n: how many (6)
  K.PaperStack = function (x, y, o) { var i, s = P.shadow(x, y, -9, 9, -7, 7), m = (o && o.n) || 6; for (i = 0; i < m; i++) s += box(x + (i % 2), y, -9, 9, -7, 7, i * 1.5, i * 1.5 + 1.3, { t: '#fff', l: '#DDE3EC', r: '#B4BFD0' }); return s; };
  // a low shelf with a row of books; order: [[height, colour], ...], 8 at most; colours: b blue, s green, r red, t teal, v violet, o sand
  K.BookRow = function (x, y, o) {
    var W = { t: '#E3D2B8', l: '#CDB592', r: '#BC9F78' }, C = { b: { t: '#A9BDDA', l: '#8DA3C4', r: '#6E86AB' }, s: { t: '#B4C7B0', l: '#93AB90', r: '#748D72' }, r: { t: '#D9A598', l: '#C07F6E', r: '#A06353' }, t: { t: '#8DBDBD', l: '#6FA3A4', r: '#558788' }, v: { t: '#B3A6C6', l: '#978AAE', r: '#7B6E93' }, o: { t: '#E6D3B4', l: '#D2BA94', r: '#BDA27A' } }, s;
    s = P.shadow(x, y, -104, 104, -20, 20) + box(x, y, -104, 104, -20, 20, 0, 5, W) + box(x, y, -104, -98, -20, 20, 5, 34, W) + box(x, y, 98, 104, -20, 20, 5, 34, W) + box(x, y, -104, 104, -20, 20, 34, 40, W);
    ((o && o.order) || [[24, 'o'], [28, 't'], [31, 'b'], [35, 'r'], [39, 's'], [43, 'v'], [47, 'b'], [52, 't']]).slice(0, 8).forEach(function (q, i) {
      var u = -88 + i * 22.6, U = u + 17, c = C[q[1]] || C.b, z = 40 + q[0], pt = function (a, b, d) { var e = Q(x, y, a, b, d); return n(e[0]) + ',' + n(e[1]); };
      s += box(x, y, u, U, -14, 14, 40, z, c) + '<path d="' + P.poly([Q(x, y, u + 3, -12, z), Q(x, y, U - 3, -12, z), Q(x, y, U - 3, 12, z), Q(x, y, u + 3, 12, z)], .8) + '" fill="#F4EDDD"/>';                       // the pages, seen from above
      s += '<path d="M' + pt(u + 2, -14, z - 7) + ' L' + pt(U - 2, -14, z - 7) + ' M' + pt(u + 2, -14, z - 10) + ' L' + pt(U - 2, -14, z - 10) + '" stroke="#FAF6EC" stroke-width="1.1" stroke-opacity=".8"/>';   // two lines on the spine
    });
    return s;
  };
  // a large open book on a board; l, r: the numbers of the two pages; gone: 1 = a page in the middle is torn out; s: its size
  K.GuestBook = function (x, y, o) {
    o = o || {}; var W = { t: '#E3D2B8', l: '#CDB592', r: '#BC9F78' }, c = Q(0, 0, 0, 0, 19), i, l = '', w = '', b, no = function (u, t) { return '<text x="' + u + '" y="39" text-anchor="middle" style="font-size:14px;font-weight:700;fill:#22345C">' + String(t).slice(0, 4) + '</text>'; };
    var s = P.shadow(0, 0, -92, 92, -62, 62) + box(0, 0, -92, 92, -62, 62, 0, 10, W) + box(0, 0, -70, 70, -46, 46, 10, 13, { t: '#5B7195', l: '#465A7C', r: '#3A4B69' }) + box(0, 0, -66, -1, -42, 42, 13, 19, { t: '#FFFFFF', l: '#E6E1D6', r: '#D8D1C3' }) + box(0, 0, 1, 66, -42, 42, 13, 19, { t: '#FCFAF5', l: '#E6E1D6', r: '#D8D1C3' });
    for (i = 0; i < 6; i++) { b = n(-28.6 + i * 9.4); l += 'M-60,' + n(b + 2.6) + ' H-7 M7,' + n(b + 2.6) + ' H60 '; w += 'M-58,' + b + ' h' + (14 + (i * 7) % 11) + ' M-34,' + b + ' h' + (18 - (i * 5) % 9) + ' M9,' + b + ' h' + (12 + (i * 5) % 12) + ' M33,' + b + ' h' + (20 - (i * 7) % 10) + ' '; }
    s += '<g transform="matrix(1 .5 -1 .5 ' + n(c[0]) + ' ' + n(c[1]) + ')"><path d="' + l + '" stroke="#C9D3E6" stroke-width=".8"/><path d="' + w + '" stroke="#6E86AB" stroke-width="2" stroke-linecap="round"/>' + no(-34, o.l === undefined ? 42 : o.l) + no(34, o.r === undefined ? 43 : o.r) + (o.gone ? '<path d="M-1,-42 L4,-38 L1.5,-31 L6,-25 L2,-18 L5.5,-10 L1.5,-3 L6,5 L2.5,12 L5.5,20 L2,27 L5,35 L1,42 L-1,42 Z" fill="#F4E2DD" stroke="#C07F6E" stroke-width="1.2" stroke-linejoin="round"/>' : '<path d="M0,-42 V42" stroke="#C9C0B0" stroke-width="1"/>') + '</g>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '</g>';
  };
})();
