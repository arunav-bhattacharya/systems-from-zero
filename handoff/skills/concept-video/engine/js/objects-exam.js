/* iso-objects 5aff70b7c41d: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A person who learns, a school and a test, in the style of pro.js. PRO.K:
   LearnerRoom {signs}        the room at home of a person who learns: a shelf with books, a board with road signs, a window, a rug, a plant; signs: 0 = no board
   TestRoom {kind, lockers}   an empty room for lessons or a test; kind: 'school' = a driving school with road signs, 'centre' = a test centre with a clock, a door and lockers; lockers: 0 = no lockers
   TabletDesk {who}           a desk with a tablet; who: a Figure that sits behind it
   TestBooth {who}            one desk of a test with a screen at each side, so that nobody looks at the neighbour, and a tablet; who: a Figure that sits behind it
   RoadPic {from, s}          a crossing from above with two cars, 300 wide, (x, y) is its middle; from: where the other car comes from: 'left', 'right' or 'ring' (a roundabout); s: its size
   LockerBank {open, phone}   six lockers on the floor; open: 1 = the middle upper door is open; phone: 1 = a phone lies in it
   BagBench {bag, c}          a bench at a wall with a backpack on it; bag: 0 = the bench alone; c: the colour of the backpack: brick, teal, plum, blue, olive
   ExamScreen {marks}         a screen on a small cabinet with one question and three answers; marks: 1 = a list of answers with ticks
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var RED = '#C07F6E', WHITE = { t: '#F3F6FA', l: '#CBD5E3', r: '#9DACC3' }, DARK = { t: '#5A6884', l: '#46536E', r: '#36425C' };
  // three road signs, about 20 wide, around 0,0
  var SIGN = [
    '<path d="M0,-10 L10.5,8 H-10.5 Z" fill="#fff" stroke="#B4604F" stroke-width="2.6" stroke-linejoin="round"/><path d="M-3.6,3.6 L3.6,-1.4 M-3.6,-1.4 L3.6,3.6" stroke="#36425C" stroke-width="1.6" stroke-linecap="round"/>',
    '<circle r="10" fill="#fff" stroke="#B4604F" stroke-width="2.8"/><path d="M-5,0 H5" stroke="#36425C" stroke-width="2.4" stroke-linecap="round"/>',
    '<circle r="10.4" fill="#4D659A"/><path d="M0,6 V-5 M-4,-1.4 L0,-5.6 L4,-1.4" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>'];
  var board = function (x, y, w, h, list, z) { return P.hang(x, y, w, h, 2) + r(x, y, w, h, '#F6F8FB', { s: 1, rx: 1.6 }) + list.map(function (i, j) { return '<g transform="translate(' + n(x + w * (j + .5) / list.length) + ' ' + n(y + h / 2) + ') scale(' + z + ')">' + SIGN[i] + '</g>'; }).join(''); };
  var clock = function (x, y, R) { return P.hang(x - R, y - R, 2 * R, 2 * R, R) + '<circle cx="' + x + '" cy="' + y + '" r="' + R + '" fill="#fff" stroke="#4A5A7A" stroke-width="1.6"/>' + ln('M' + x + ',' + y + ' V' + n(y - R * .66) + ' M' + x + ',' + y + ' h' + n(R * .48), '#2C4273', 1.5); };
  // the room at home of a person who learns: a shelf with books, a board with road signs, a window, a rug, a plant; signs: 0 = no board
  K.LearnerRoom = function (x, y, o) {
    var g = o && o.signs === 0 ? '' : board(-76, 14, 60, 30, [0, 1, 2], .68), w, i, H = [13, 11, 14, 10, 12, 13], C = ['#8DA3C4', '#C07F6E', '#93AB90', '#D9C3A6', '#A394B8', '#5E9698'], p = Q(x, y, 82, 44);
    for (i = 0; i < 6; i++) g += r(8 + i * 6.4, 38 - H[i], 5.4, H[i], C[i], { s: 1 });
    g += r(2, 38, 74, 3, '#C0AD95', { s: 1 }) + r(54, 26, 14, 12, '#fff', { s: 1 }) + ln('M57,35 l3.4,-5 l3,3.6 l2,-1.8', '#93AB90', 1.3);
    w = P.view(-36, 14, 62, 40, 2);
    return P.room(x, y, 98, 62, 94, T.sage, g, w, [-62, 62, -46, 30], { ground: 'wood' }) + P.plant(p[0], p[1]);
  };
  // an empty room for lessons or a test; kind: 'school' = a driving school with road signs, 'centre' = a test centre with a clock, a door and lockers; lockers: 0 = no lockers
  K.TestRoom = function (x, y, o) {
    o = o || {}; var c = o.kind === 'centre', g, w, i, j;
    if (c) {
      g = o.lockers === 0 ? clock(40, 26, 11) : clock(4, 24, 10); w = r(20, 20, 32, 74, '#8792A8', { s: 1, rx: 1.4 }) + r(23, 23, 26, 71, '#4D659A') + '<circle cx="45" cy="60" r="1.6" fill="#D5DAE4"/>';
      if (o.lockers !== 0) { g += r(38, 34, 50, 60, '#A9B2C4', { s: 1, rx: 1.4 }); for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) g += r(40 + i * 15.8, 36.4 + j * 19, 14.4, 17.4, (i + j) % 2 ? '#DCE4EE' : '#EEF2F7', { s: 1 }) + '<circle cx="' + n(51.4 + i * 15.8) + '" cy="' + n(45.6 + j * 19) + '" r="1.1" fill="#5A6884"/>'; }
      w += P.view(-46, 18, 48, 34, 2);
    } else { g = board(-74, 14, 92, 38, [0, 1, 2], .95) + clock(52, 28, 9); w = P.view(-42, 16, 66, 38, 2); }
    return P.room(x, y, 98, 62, 94, c ? T.blue : T.teal, g, w, 0, { ground: 'tile' });
  };
  // a desk with a person behind it (o.who). top(a): what lies on it, a = the middle of its plate
  function desk(x, y, o, C, top) {
    var p = Q(x, y, -4, 15), a = Q(x, y, 0, -1, 28), s = P.shadow(x, y, -34, 34, -15, 15);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    return s + box(x, y, -31, 31, -11, 12, 0, 25, C[0]) + box(x, y, -34, 34, -14, 14, 25, 28, C[1]) + top(a);
  }
  var plate = function (a, u0, u1, v0, v1, f, z) { return P.face([Q(a[0], a[1], u0, v0, z || .3), Q(a[0], a[1], u1, v0, z || .3), Q(a[0], a[1], u1, v1, z || .3), Q(a[0], a[1], u0, v1, z || .3)], f, { w: .8 }); };
  var rows = function (a, u, v, l, c) { return l.map(function (w, i) { var p = Q(a[0], a[1], u, v - i * 3.4, .5), q = Q(a[0], a[1], u + w, v - i * 3.4, .5); return ln('M' + n(p[0]) + ',' + n(p[1]) + ' L' + n(q[0]) + ',' + n(q[1]), c, 1.1); }).join(''); };
  // a desk with a tablet; who: a Figure that sits behind it
  K.TabletDesk = function (x, y, o) { o = o || {}; return desk(x, y, o, [WHITE, OAK], function (a) { return box(a[0], a[1], -16, 10, -10, 9, 0, 1.6, DARK, { R: 2, f: .4 }) + plate(a, -13.6, 7.6, -7.8, 6.8, '#EAF1FA', 1.8) + rows([a[0], a[1] - 1.5], -10, 4, [14, 10, 13], '#4D659A'); }); };
  // one desk of a test with a screen at each side, so that nobody looks at the neighbour, and a tablet; who: a Figure that sits behind it
  K.TestBooth = function (x, y, o) {
    o = o || {}; var G = { t: '#C9D3E6', l: '#A9B9D3', r: '#8DA3C4' };
    return box(x, y, -38, -34, -14, 14, 0, 52, G, { R: 2 }) + desk(x, y, o, [WHITE, WHITE], function (a) { return box(a[0], a[1], -16, 10, -10, 9, 0, 1.6, DARK, { R: 2, f: .4 }) + plate(a, -13.6, 7.6, -7.8, 6.8, '#EAF1FA', 1.8) + rows([a[0], a[1] - 1.5], -10, 4, [14, 10, 13], '#4D659A'); }) + box(x, y, 34, 38, -14, 14, 0, 52, G, { R: 2 });
  };
  // a crossing from above with two cars, 300 wide, (x, y) is its middle; from: where the other car comes from: 'left', 'right' or 'ring' (a roundabout); s: its size
  K.RoadPic = function (x, y, o) {
    o = o || {}; var id = P.newId(), R = '#C3C9D4', s, car = function (cx, cy, a, c, d) { return '<g transform="translate(' + cx + ' ' + cy + ') rotate(' + a + ')"><rect x="-15" y="-27" width="33" height="58" rx="10" fill="#1B2B4D" fill-opacity=".18"/><rect x="-16" y="-29" width="32" height="58" rx="10" fill="' + c + '" stroke="' + d + '" stroke-width="1.6"/><path d="M-11.5,-10 Q0,-17 11.5,-10 L9.5,-2 H-9.5 Z" fill="#E4ECF6"/><path d="M-9.5,14 H9.5 L11,20 Q0,24 -11,20 Z" fill="#E4ECF6"/><rect x="-10" y="0" width="20" height="12" rx="3" fill="#fff" fill-opacity=".22"/><path d="M-11,-25.4 h5 M6,-25.4 h5" stroke="#FFF4D2" stroke-width="3" stroke-linecap="round"/></g>'; }, dash = function (d) { return '<path d="' + d + '" stroke="#fff" stroke-width="2.6" stroke-dasharray="11 9" fill="none"/>'; }, way = function (d, tx, ty, a) { return '<path d="' + d + '" fill="none" stroke="#2C4273" stroke-width="3" stroke-linecap="round"/><path d="M0,0 L-13,-7 L-13,7 Z" transform="translate(' + tx + ' ' + ty + ') rotate(' + a + ')" fill="#2C4273"/>'; };
    s = '<clipPath id="' + id + '"><rect x="-150" y="-110" width="300" height="220" rx="10"/></clipPath><g clip-path="url(#' + id + ')"><rect x="-150" y="-110" width="300" height="220" fill="#D6E2D1"/><path d="M-150,0 H150 M0,-110 V110" stroke="#EDEFF3" stroke-width="102"/><path d="M-150,0 H150 M0,-110 V110" stroke="' + R + '" stroke-width="88"/>';
    if (o.from === 'ring') s += '<circle r="88" fill="' + R + '" stroke="#EDEFF3" stroke-width="7"/><path d="M-150,0 H-80 M80,0 H150 M0,-110 V-78 M0,78 V110" stroke="' + R + '" stroke-width="88"/><circle r="34" fill="#D6E2D1" stroke="#EDEFF3" stroke-width="6"/><circle r="12" fill="#A9C2A3"/>' + car(24, 78, 0, '#A3A86F', '#6A6F41') + car(-58, -26, 200, RED, '#8E5546');
    else {
      s += dash('M-150,0 H-52 M52,0 H150 M0,-110 V-52 M0,52 V110') + car(23, 76, 0, '#A3A86F', '#6A6F41') + (o.from === 'right' ? car(106, -22, -90, RED, '#8E5546') + way('M70,-22 H44', 32, -22, 180) : car(-106, 22, 90, RED, '#8E5546') + way('M-70,22 H-46', -32, 22, 0)) + way('M23,40 V24', 23, 10, -90);
    }
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '</g><rect x="-150" y="-110" width="300" height="220" rx="10" fill="none" stroke="#AEB8CB" stroke-width="1.6"/></g>';
  };
  var CASE = { t: '#E3E9F1', l: '#B9C5D6', r: '#93A2BB' };
  // six lockers on the floor; open: 1 = the middle upper door is open; phone: 1 = a phone lies in it
  K.LockerBank = function (x, y, o) {
    o = o || {}; var U = 30, V = 11, H = 66, s = P.shadow(x, y, -U, U, -V, V) + box(x, y, -U, U, -V, V, 0, H, CASE, { R: 2 }), f = '', i, j, X, Y;
    for (j = 0; j < 2; j++) for (i = 0; i < 3; i++) {
      X = -27 + i * 18.4; Y = 4 + j * 30.4;
      if (o.open && i === 1 && !j) {
        f += r(X, Y, 17.2, 28, '#5B6878', { s: 1, rx: 1 }) + '<path d="M' + X + ',' + (Y + 28) + ' l4,-5 h13.2 v5 Z" fill="#8996A8"/>';
        if (o.phone) f += '<rect x="' + (X + 6) + '" y="' + (Y + 7) + '" width="8.4" height="16.6" rx="1.8" fill="#1B2435" stroke="#0F1624" stroke-width=".6"/><rect x="' + (X + 7) + '" y="' + (Y + 8.6) + '" width="6.4" height="13" rx=".8" fill="#A9C1DE"/>';
        f += '<path d="M' + X + ',' + Y + ' l-8,4.6 v28 l8,-4.6 Z" fill="#F6F8FB" stroke="#7E8CA6" stroke-width=".9" stroke-linejoin="round"/>';
      } else f += r(X, Y, 17.2, 28, (i + j) % 2 ? '#DCE4EE' : '#EEF2F7', { s: 1, rx: 1 }) + ln('M' + (X + 4) + ',' + (Y + 5) + ' h9 M' + (X + 4) + ',' + (Y + 7.6) + ' h9', '#A9B5CD', .9) + '<circle cx="' + (X + 13.8) + '" cy="' + (Y + 15) + '" r="1.3" fill="#5A6884"/>';
    }
    return s + '<g transform="' + onU(x, y, -V, H) + '">' + f + '</g>';
  };
  // a bench at a wall with a backpack on it; bag: 0 = the bench alone; c: the colour of the backpack: brick, teal, plum, blue, olive
  K.BagBench = function (x, y, o) {
    var s = P.shadow(x, y, -28, 28, -9, 9), p = Q(x, y, 2, 0, 20);
    [-23, 20].forEach(function (u) { s += box(x, y, u, u + 3, 4, 7, 0, 17, DARK, { f: 0 }) + box(x, y, u, u + 3, -7, -4, 0, 17, DARK, { f: 0 }); });
    s += box(x, y, -28, 28, -9, 9, 17, 20, OAK, { R: 2.4 });
    return s + (o && o.bag === 0 ? '' : K.Backpack(p[0], p[1], { c: (o && o.c) || 'brick' }));
  };
  // a screen on a small cabinet with one question and three answers; marks: 1 = a list of answers with ticks
  K.ExamScreen = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -24, 24, -10, 10) + box(x, y, -22, 22, -10, 10, 0, 22, WHITE, { R: 2 }), f = r(-21, 2.4, 42, 29, '#F6F8FB', { rx: 1 }), i;
    s += box(x, y, -7, 7, -3, 3, 22, 24, DARK, { R: 1 }) + box(x, y, -2, 2, -1, 1, 24, 30, DARK, { f: 0 }) + box(x, y, -23.4, 23.4, -2, 1.4, 29, 63, DARK, { R: 1.6 });
    if (o.marks) for (i = 0; i < 4; i++) f += ln('M-16,' + (8 + i * 6) + ' h' + [18, 14, 20, 16][i], '#9AA8C0', 1.7) + ln('M10,' + (8 + i * 6) + ' l2,2 l3.8,-4.4', '#5C8A67', 1.6);
    else f += ln('M-16,8 h26 M-16,12 h18', '#4D659A', 1.8) + [0, 1, 2].map(function (j) { return '<circle cx="-14.4" cy="' + (18 + j * 4.8) + '" r="1.7" fill="' + (j === 1 ? '#2C4273' : '#fff') + '" stroke="#4D659A" stroke-width=".8"/>' + ln('M-10,' + (18 + j * 4.8) + ' h' + [16, 20, 13][j], '#9AA8C0', 1.5); }).join('');
    return s + '<g transform="' + onU(x, y, -2, 63) + '">' + f + '</g>';
  };
})();
