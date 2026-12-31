/* iso-objects f14db96d7c5a: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A kitchen at home with a tap that drips, and a hardware store, in the style of pro.js: the kitchen, a tap from near with its inner part, the part, small pictures of parts, the store, a screen for customers, a counter with a clerk.
   Loaded after objects-clinic.js (P.room) and objects-kitchen.js (K.Cook). u: right and down, v: right and up, z: up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow;
  var STEEL = { t: '#E6EAF1', l: '#C9D1DF', r: '#A9B2C4' }, CUP = { t: '#F4F1EB', l: '#EDE6DA', r: '#DDD5C8' };
  var line = function (d, c, w, a) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + n(w) + '" stroke-linecap="round" stroke-linejoin="round"' + (a || '') + '/>'; };
  var pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  // a tube with a thin outline: the dark line first, then the steel, then a light line on it
  function tube(d, w, c) { return line(d, HL, w + 1.6, ' stroke-opacity=".6"') + line(d, c || '#C9D1DF', w) + line(d, '#fff', w * .22, ' stroke-opacity=".7"'); }
  // a drop of water around (x, y), s: its size
  K.Drop = function (x, y, o) { var s = (o && o.s) || 1; return '<path d="M' + n(x) + ',' + n(y - 7 * s) + ' q' + n(5.4 * s) + ',' + n(7 * s) + ' ' + n(4.6 * s) + ',' + n(9.4 * s) + ' a' + n(4.8 * s) + ',' + n(4.8 * s) + ' 0 0 1 ' + n(-9.2 * s) + ',0 q' + n(-.8 * s) + ',' + n(-2.4 * s) + ' ' + n(4.6 * s) + ',' + n(-9.4 * s) + ' Z" fill="#8FC0DA" stroke="#4F86A6" stroke-width="' + lw(1) + '" stroke-linejoin="round"/>'; };
  // the kitchen: a counter along the back wall with a sink and a tap under the window, two cupboards, a fridge
  K.HomeKitchen = function (x, y) {
    var U = 104, V = 66, H = 94, g, w, s, a = Q(x, y, -36, 60, 33.4), i;
    g = r(-72, 12, 68, 36, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-38,12 V48" stroke="#F7F5F1" stroke-width="2"/>' + r(-75, 48, 74, 2.4, '#fff', { s: 1 });
    g += r(8, 10, 50, 32, '#EDE6DA', { s: 1 }) + '<path d="M33,10 V42" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + lw(.9) + '"/><path d="M29,30 v6 M37,30 v6" stroke="#8792A8" stroke-width="1.8" stroke-linecap="round"/>';
    w = r(-44, 24, 36, H - 24, '#C9B08F', { s: 1 }) + r(-41, 27, 30, H - 27, '#D9C3A6') + '<circle cx="-15" cy="60" r="1.8" fill="#6B7690"/>' + r(14, 26, 26, 32, '#fff', { s: 1, rx: 1 }) + r(14, 26, 26, 7, '#C07F6E') + '<path d="M18,40 h18 M18,46 h18 M18,52 h11" stroke="#B9C1D0" stroke-width="1.6" stroke-dasharray="2.6 3"/>';
    s = P.room(x, y, U, V, H, T.sage, g, w, null);
    s += box(x, y, -98, 62, 42, 64, 0, 31, CUP) + box(x, y, -99, 63, 40, 64, 31, 33.4, OAK) + face([Q(x, y, -58, 46, 33.5), Q(x, y, -58, 58, 33.5), Q(x, y, -16, 58, 33.5), Q(x, y, -16, 46, 33.5)], '#B9C2D2') + face([Q(x, y, -56, 58, 33.5), Q(x, y, -16, 58, 33.5), Q(x, y, -16, 56, 33.5), Q(x, y, -56, 56, 33.5)], '#8792A8', { w: 0 });
    s += '<g transform="' + onU(x, y, 42, 31) + '">' + [-66, -36, -2, 30].map(function (u) { return line('M' + u + ',1 V29', '#C9C0B2', lw(.9)); }).join('') + [-76, -46, -28, 6, 38].map(function (u) { return line('M' + u + ',6 h7', '#8792A8', lw(1.4)); }).join('') + '</g>';
    // the tap: a column behind the sink, its spout looks to the room
    s += tube('M' + pt(a) + ' v-19 q0,-7 -6,-4 l-6,3 q-3,1.6 -3,5', 4.4) + tube('M' + n(a[0]) + ',' + n(a[1] - 20) + ' l8,-5', 2.6);
    s += box(x, y, 68, 98, 38, 64, 0, 76, { t: '#FFFFFF', l: '#F2F2EF', r: '#D5D8DF' }) + '<g transform="' + onU(x, y, 38, 76) + '">' + line('M68,28 H98', '#B9C1D0', lw(1.1)) + line('M72,14 v9 M72,34 v14', '#8792A8', lw(1.7)) + '</g>';
    for (i = 0; i < 2; i++) { a = Q(x, y, 22 + i * 14, 54, 33.4); s += '<path d="M' + n(a[0] - 5) + ',' + n(a[1] - 9 - i * 3) + ' v' + (9 + i * 3) + ' q5,3 10,0 v' + (-9 - i * 3) + ' Z" fill="' + ['#C48C7D', '#8DA3C4'][i] + '" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.8) + '"/><ellipse cx="' + n(a[0]) + '" cy="' + n(a[1] - 9 - i * 3) + '" rx="5" ry="2" fill="#F6F1EA" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.7) + '"/>'; }
    return s;
  };
  // the end of its spout, for a drop that falls: [u, v, z]
  P.SPOUT = [-43.5, 52.5, 48];
  // the part of the tap: a cylinder with a stem and two rubber rings. s: size, plain: no rings. (x, y) is the middle of its foot. It is 60 wide and 118 high
  K.TapPart = function (x, y, o) {
    o = o || {}; var s = o.s || 1, c = o.c || '#E3C6BD', d = o.d || '#C99C8F', S = function (v) { return n(v * s); }, w = lw(1.1);
    var cyl = function (cx, yb, rx, h, f, dk) { var ry = rx * .3; return '<path d="M' + S(cx - rx) + ',' + S(yb - h) + ' V' + S(yb) + ' a' + S(rx) + ',' + S(ry) + ' 0 0 0 ' + S(2 * rx) + ',0 V' + S(yb - h) + ' Z" fill="' + f + '" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + w + '"/><path d="M' + S(cx + rx * .45) + ',' + S(yb - h) + ' V' + S(yb + ry * .86) + ' Q' + S(cx + rx) + ',' + S(yb + ry * .6) + ' ' + S(cx + rx) + ',' + S(yb) + ' V' + S(yb - h) + ' Z" fill="' + dk + '" fill-opacity=".55"/><ellipse cx="' + S(cx) + '" cy="' + S(yb - h) + '" rx="' + S(rx) + '" ry="' + S(ry) + '" fill="#F6EEE9" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + w + '"/>'; };
    var g = cyl(0, 0, 24, 14, '#D5DAE4', '#8792A8') + cyl(0, -14, 30, 66, c, d) + cyl(0, -80, 17, 8, '#D5DAE4', '#8792A8') + cyl(0, -88, 8, 22, '#D5DAE4', '#8792A8');
    if (!o.plain) g += line('M' + S(-24) + ',' + S(-7) + ' a' + S(24) + ',' + S(7.2) + ' 0 0 0 ' + S(48) + ',0', '#2F3A52', 3.4 * s);
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')">' + g + '</g>';
  };
  // the tap from near, without its handle. A window in its column shows the part inside. (x, y): the foot of the column. The water comes out at (x + 150, y - 108)
  K.BigTap = function (x, y, o) {
    var s = '<ellipse cx="' + (x + 6) + '" cy="' + (y + 6) + '" rx="66" ry="17" fill="#17233F" fill-opacity=".14" filter="url(#soft)"/>', h = 196, a = 40;
    s += '<g transform="translate(' + n(x) + ' ' + n(y) + ')">' + tube('M20,-128 C70,-176 150,-176 150,-118', 25) + '<ellipse cx="150" cy="-117" rx="13.4" ry="4.4" fill="#8792A8" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>';
    s += '<ellipse cx="0" cy="0" rx="56" ry="15" fill="#DDE2EB" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1.1) + '"/><path d="M-' + a + ',-' + h + ' V-4 a' + a + ',12 0 0 0 ' + 2 * a + ',0 V-' + h + ' Z" fill="#D5DBE6" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1.1) + '"/><path d="M22,-' + h + ' V6 Q' + a + ',2 ' + a + ',-4 V-' + h + ' Z" fill="#8792A8" fill-opacity=".45"/>';
    s += '<path d="M-31,-' + h + ' V-52 a31,9 0 0 0 62,0 V-' + h + ' Z" fill="#F7F5F1" stroke="' + HL + '" stroke-opacity=".45" stroke-width="' + lw(1) + '" stroke-dasharray="4 3"/><ellipse cx="0" cy="-' + h + '" rx="' + a + '" ry="12" fill="#EEF1F6" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1.1) + '"/><ellipse cx="0" cy="-' + h + '" rx="31" ry="9" fill="#A9B2C4" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.9) + '"/></g>';
    return s;
  };
  // small flat pictures of parts for a list, 40 x 40 around (x, y). kind: shower | tap | hose | bath | seal | long
  K.PartIcon = function (x, y, o) {
    var k = o.kind, w = lw(1.2), O = ' stroke="' + HL + '" stroke-opacity=".7" stroke-width="' + w + '" stroke-linejoin="round"', R = function (a, b, c, d, f, q) { return '<rect x="' + a + '" y="' + b + '" width="' + c + '" height="' + d + '" rx="' + (q || 1.6) + '" fill="' + f + '"' + O + '/>'; }, g;
    if (k === 'tap') g = R(-10, -8, 20, 22, '#E3C6BD') + R(-6, -13, 12, 5, '#D5DAE4') + R(-3, -19, 6, 6, '#D5DAE4') + R(-8, 14, 16, 5, '#D5DAE4') + line('M-8,16.6 h16', '#2F3A52', 1.8);
    else if (k === 'long') g = R(-6, -8, 12, 22, '#D5DAE4') + R(-9, 2, 18, 5, '#8DA3C4') + R(-3, -19, 6, 11, '#D5DAE4') + R(-6, 14, 12, 5, '#2F3A52');
    else if (k === 'shower') g = R(-13, -4, 26, 16, '#C9D3E6') + R(-7, -10, 14, 6, '#D5DAE4') + R(-3, -18, 6, 8, '#D5DAE4') + R(-9, 12, 6, 6, '#D5DAE4') + R(3, 12, 6, 6, '#D5DAE4');
    else if (k === 'hose') g = R(-19, -7, 16, 14, '#93AB90') + R(-3, -10, 9, 20, '#748D72') + R(6, -5, 13, 10, '#D9C3A6') + line('M9.6,-5 v10 M13,-5 v10', HL, 1);
    else if (k === 'bath') g = R(-14, -14, 28, 7, '#D5DAE4', 3) + R(-9, -7, 18, 20, '#C6DAD8') + R(-5, 13, 10, 6, '#D5DAE4');
    else g = '<circle cx="0" cy="0" r="15" fill="#5A6884"' + O + '/><circle cx="0" cy="0" r="8.4" fill="#FBFAF7"' + O + '/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.s ? ' scale(' + o.s + ')' : '') + '">' + g + '</g>';
  };
  // the hardware store: a board with tools and two shelves on the back wall, taps on the left wall
  K.HardwareStore = function (x, y) {
    var U = 108, V = 68, H = 96, g, w, i, j, O = ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + lw(.9) + '" stroke-linejoin="round"';
    g = r(-98, 10, 86, 46, '#EDE1D1', { s: 1, rx: 1 }); for (i = 0; i < 9; i++) for (j = 0; j < 4; j++) g += '<circle cx="' + (-93 + i * 9.5) + '" cy="' + (15 + j * 11.4) + '" r=".8" fill="#C0AD95"/>';
    // hammer, wrench, saw, two screwdrivers
    g += '<rect x="-87" y="24" width="4" height="26" rx="1.4" fill="#B98A5E"' + O + '/><path d="M-93,17 h13 q4,0 5,4 l-5,3 h-13 Z" fill="#8792A8"' + O + '/>';
    g += '<path d="M-68,19 q-5,3 -2,8 l2,2 v16 a3.4,3.4 0 0 0 6,0 v-16 l2,-2 q3,-5 -2,-8 v6 l-3,2 l-3,-2 Z" fill="#C9D1DF"' + O + '/>';
    g += '<path d="M-52,20 h9 v11 h-9 Z" fill="#C07F6E"' + O + '/><path d="M-51,31 h7 l-1,20 l-4,-2 Z" fill="#DDE2EB"' + O + '/>';
    g += [[-34, '#5E9698'], [-24, '#A394B8']].map(function (b) { return '<rect x="' + (b[0] - 2.6) + '" y="17" width="5.2" height="13" rx="2" fill="' + b[1] + '"' + O + '/><path d="M' + b[0] + ',30 v18" stroke="#8792A8" stroke-width="2"/>'; }).join('');
    // shelves with boxes of parts
    [34, 58].forEach(function (h, j) { g += r(0, h, 98, 2.6, '#C0AD95', { s: 1 }); for (i = 0; i < 6; i++) { var bh = 11 + (i * 5 + j * 3) % 6, c = ['#C9D3E6', '#E3C6BD', '#C6DAD8', '#D9CDE4', '#DDE4CB', '#E6E1D8'][(i * 5 + j * 2) % 6]; g += r(3 + i * 16, h - bh, 13, bh, c, { s: 1, w: .7 }) + r(5.4 + i * 16, h - bh * .66, 8.2, 4, '#fff'); } });
    // the left wall: three taps on a white board, under them paint tins
    w = r(-52, 16, 70, 30, '#fff', { s: 1, rx: 1 }); [-38, -16, 6].forEach(function (u, i) { w += line('M' + u + ',38 v-9 q0,-6 -6,-6 q-4,0 -4,5', HL, 4.4, ' stroke-opacity=".5"') + line('M' + u + ',38 v-9 q0,-6 -6,-6 q-4,0 -4,5', ['#A9B2C4', '#D9C3A6', '#5A6884'][i], 3); });
    w += r(-52, 66, 70, 2.6, '#C0AD95', { s: 1 }); ['#C48C7D', '#93AB90', '#8DA3C4', '#D9C3A6'].forEach(function (c, i) { w += r(-49 + i * 17, 54, 12, 12, '#E6EAF1', { s: 1, w: .7, rx: 1 }) + r(-49 + i * 17, 57.4, 12, 5, c); });
    return P.room(x, y, U, V, H, T.brick, g, w, null);
  };
  // a screen on a post, where customers search. o.on: lines on the screen
  K.StoreScreen = function (x, y, o) {
    o = o || {}; var D = { t: '#5A6884', l: '#46536E', r: '#36425C' }, i, s = shadow(x, y, -10, 10, -8, 8) + box(x, y, -10, 10, -8, 8, 0, 2.4, D) + box(x, y, -2.4, 2.4, -2, 2, 2.4, 34, { t: '#8792A8', l: '#A9B2C4', r: '#8792A8' });
    s += box(x, y, -19, 19, -2.4, 2.4, 34, 62, D) + '<g transform="' + onU(x, y, -2.4, 62) + '">' + r(-16.4, 2.6, 32.8, 22.8, '#EDF1F8') + r(-14, 5, 28.4, 4.4, '#fff', { s: 1, w: .7, rx: 2 });
    for (i = 0; i < (o.on || 0); i++) s += line('M-13,' + (13 + i * 3.2) + ' h' + (22 - i * 5 % 9), i === 1 ? '#2C4273' : '#8DA3C4', 1.7);
    return s + '</g>';
  };
  // the counter with the clerk behind it. o.who: a Figure (with an apron), o.part: parts that lie on the counter
  K.StoreCounter = function (x, y, o) {
    o = o || {}; var U = 38, p = Q(x, y, -4, 16), a, i, s = shadow(x, y, -U - 2, U + 2, -15, 12);
    s += K.Cook(p[0], p[1], Object.assign({ flip: 1, apron: '#5E9698', pose: 'hold' }, o.who));
    s += box(x, y, -U, U, -12, 8, 0, 29, { t: OAK.t, l: '#EADFD0', r: '#CDBFAC' }) + '<g transform="' + onU(x, y, -12, 29) + '">' + r(-U, 0, 2 * U, 4.6, '#C07F6E') + '<path d="M-13,5 V29 M13,5 V29" stroke="' + HL + '" stroke-opacity=".22" stroke-width="' + lw(.8) + '"/></g>' + box(x, y, -U - 2.4, U + 2.4, -14.4, 10.4, 29, 31.6, OAK);
    a = Q(x, y, 26, 0, 31.6); s += box(a[0], a[1], -8, 8, -6, 6, 0, 7, { t: '#C9D1DF', l: '#8DA3C4', r: '#6E86AB' });
    for (i = 0; i < (o.part || 0); i++) { a = Q(x, y, -26 + i * 13, -4, 31.6); s += K.TapPart(a[0], a[1], { s: .13, plain: 1, c: ['#C9D3E6', '#E3C6BD', '#C6DAD8'][i], d: ['#8DA3C4', '#C99C8F', '#7FA5A2'][i] }); }
    return s;
  };
})();
