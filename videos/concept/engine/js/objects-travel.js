/* A trip that needs two parts: the travel agency, the desk of an airline, the reception of a hotel, the office book and a suitcase.
   Drawn with the shapes of pro.js and the parts of objects-clinic.js (P.room, P.plant, P.radiator, P.clock).
   u: right and down, v: right and up, z: up. TRAVEL.seat and TRAVEL.key: the place of the seat and of the key on the back wall. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, n = P.n, onU = P.onU, onV = P.onV, mix = P.mix, ln = P.stroke, OAK = P.OAK;
  var U = 90, V = 58, H = 80, NAVY = '#2C4273', INK = '#1B2B4D', TOP = { t: '#F0E3D1', l: '#D5C1A5', r: '#AF9878' }, STEEL = { t: '#D9DEE8', l: '#B4BDCD', r: '#98A3B7' };
  function rect(x, y, w, h, k, f, e) { return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + k + '" fill="' + f + '"' + (e || '') + '/>'; }
  function dot(x, y, k, f) { return '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + k + '" fill="' + f + '"/>'; }
  // a picture or a board on a wall: one frame of one width, round corners, the shadow of a thing that hangs
  function frame(x, y, w, h, c, f) { return P.hang(x, y, w, h, 3) + rect(x, y, w, h, 3, c, P.edge(c, 1)) + rect(x + 2, y + 2, w - 4, h - 4, 1.8, f); }
  // the picture of the house, on the middle panel of its counter
  function logo(g) { return '<g transform="translate(0 13.5) scale(.76)">' + g + '</g>'; }
  function sea(x, y0, w, h) { var y = y0 + h * .56; return rect(x, y0, w, h, 0, '#DCEAF6') + dot(x + w * .7, y0 + h * .34, n(h * .1), '#F2C9B4') + rect(x, y, w, h, 0, '#8FB4CE') + rect(x, y, w, h * .14, 0, '#A9C7DB') + ln('M' + n(x + w * .58) + ',' + n(y + h * .13) + ' h' + n(w * .22) + ' M' + n(x + w * .64) + ',' + n(y + h * .23) + ' h' + n(w * .15) + ' M' + n(x + w * .16) + ',' + n(y + h * .2) + ' h' + n(w * .12), '#FFFFFF', n(h * .022), .8); }
  function sky(x, y0, w, h) {      // a plane in the air
    var c = function (a, b, k) { return '<g fill="#fff" fill-opacity=".85" transform="translate(' + n(x + w * a) + ' ' + n(y0 + h * b) + ') scale(' + k + ')"><circle cx="-5" cy="0" r="3.4"/><circle cx="0" cy="-2" r="4.8"/><circle cx="5.4" cy="0" r="3.6"/><rect x="-8.4" y="-.6" width="17.4" height="4.2" rx="2.1"/></g>'; };
    return c(.2, .34, .8) + c(.84, .78, .9) + '<g transform="translate(' + n(x + w * .5) + ' ' + n(y0 + h * .58) + ') rotate(-9) scale(.86)"><path d="M-25,2 C-25,-2.6 -19,-4.2 -12,-4.2 H14 C20,-4.2 25,-1 25,1.6 C25,4 20,4.8 14,4.8 H-14 C-21,4.8 -25,4.4 -25,2 Z" fill="#fff" stroke="#7D8CA8" stroke-width=".9"/><path d="M-21,-2.6 L-27.6,-11 q-.6,-1.6 1,-1.6 h3.8 L-12.6,-4.2 Z" fill="#47787B"/><path d="M2,1.4 L-9,13 q-.4,.8 .6,.8 h4.6 L12,2.4 Z" fill="#C3CEDE" stroke="#7D8CA8" stroke-width=".8" stroke-linejoin="round"/><path d="M-12,-1 H12" stroke="#5E86B4" stroke-width="2" stroke-dasharray="1.9 2.4"/><path d="M17.4,-2.6 q4,.6 5.6,2.8 h-5.6 Z" fill="#5E86B4"/></g>';
  }
  // a laptop: the back of the screen looks to the viewer
  function laptop(x, y, u, v, z) {
    var a = Q(x, y, u, v, z), q = [Q(a[0], a[1], -9.4, -5, 1), Q(a[0], a[1], 9.4, -5, 1), Q(a[0], a[1], 9.4, -8.4, 13.6), Q(a[0], a[1], -9.4, -8.4, 13.6)], g = P.lin(q[0][0], q[2][0], [[0, '#A9B4C8'], [1, '#8592AA']]), c = Q(a[0], a[1], 0, -6.8, 7.4);
    return P.shade(x, y, u - 10, u + 10, v - 5, v + 7, z, .22) + box(a[0], a[1], -9.4, 9.4, -5, 6.4, 0, 1.1, STEEL, { R: 1.4, f: .3 }) + P.plate(a[0], a[1], -7.6, 7.6, -2, 4.6, 1.15, '#8D99AF', { R: .8 }) + '<defs>' + g.d + '</defs>' + P.face(q, 'url(#' + g.id + ')', { R: 1.4 }) + ln('M' + n(q[3][0] + 1) + ',' + n(q[3][1] + .4) + ' L' + n(q[2][0] - .8) + ',' + n(q[2][1] - .2), '#D5DBE6', .7) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="1.3" ry="1.4" fill="#D5DBE6"/>';
  }
  // the office book, open. wrote: the line of the story is in it
  function book(x, y, z, k, wrote) {
    var q = Q(x, y, 0, 0, z), a = function (u, v) { return Q(q[0], q[1], u * k, v * k, 2.9 * k); }, PG = { t: '#FFFFFF', l: '#DDE3EC', r: '#B9C3D4' }, L = function (u, v0, v1, c, w, o) { var f = a(u, v0), t = a(u, v1); return ln('M' + n(f[0]) + ',' + n(f[1]) + ' L' + n(t[0]) + ',' + n(t[1]), c, w * k, o); }, s;
    s = box(q[0], q[1], -9 * k, 9 * k, -14 * k, 14 * k, 0, 1.2 * k, { t: '#6484B4', l: '#4D6C9A', r: '#3A5480' }, { R: 1.8 * k, f: .3 * k }) + box(q[0], q[1], -7.9 * k, 7.9 * k, .25 * k, 13 * k, 1.2 * k, 2.9 * k, PG, { R: 1.1 * k, f: .4 * k }) + box(q[0], q[1], -7.9 * k, 7.9 * k, -13 * k, -.25 * k, 1.2 * k, 2.9 * k, PG, { R: 1.1 * k, f: .4 * k });
    [-5, -2.2, .6].forEach(function (u, i) { s += L(u, 2.8, 10.8 - i * 1.6, '#8F9CB4', .8) + L(u, -10.8, -3 - i * .9, '#8F9CB4', .8); });
    s += L(-7.9, 0, .01, '#fff', .1) + ln('M' + n(a(-7.4, 0)[0]) + ',' + n(a(-7.4, 0)[1]) + ' L' + n(a(7.4, 0)[0]) + ',' + n(a(7.4, 0)[1]), '#7D8CA8', .7 * k, .7);
    return s + (wrote ? L(4, -11, -2.4, NAVY, 1.7) : '');
  }
  function deskPhone(x, y, u, v, z) {
    var q = Q(x, y, u, v, z), s = P.shade(x, y, u - 6, u + 6, v - 5, v + 5, z, .24) + box(q[0], q[1], -5.4, 5.4, -4.8, 4.8, 0, 2.4, { t: '#5B6B8C', l: '#46536E', r: '#333F59' }, { R: 1.8, f: .6 }), i, j, p;
    for (i = 0; i < 3; i++) for (j = 0; j < 3; j++) { p = Q(q[0], q[1], .6 + i * 1.7, -2.6 + j * 2.1, 2.5); s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx=".75" ry=".42" fill="#D5DBE6"/>'; }
    return s + box(q[0], q[1], -4.8, -1.6, -5.6, 5.6, 2.8, 4.8, { t: '#6A7A9C', l: '#46536E', r: '#333F59' }, { R: 1.5, f: .7 });
  }
  function mug(x, y, u, v, z, c) { return P.shade(x, y, u - 2, u + 3, v - 2, v + 2, z, .2) + P.cyl(x, y, u, v, 1.9, z, z + 4.9, { t: '#FFFFFF', l: c || '#F6F3EE', r: mix(c || '#D3CCC0', '#6C7C96', .3) }, { in: '#8A6B52' }); }
  // a body of a desk or a counter: a dark foot, a body, a front with the same gap at each side
  function body(x, y, u0, u1, v0, v1, z, c, front) {
    return P.shade(x, y, u0 - 3, u1 + 4, v0 - 5, v1 + 1, 0, .30) + box(x, y, u0 + 1.4, u1 - 1.4, v0 + 1.4, v1 - 1, 0, 3.4, { t: mix(c.r, '#2B3A5C', .3), l: mix(c.r, '#2B3A5C', .3), r: mix(c.r, '#2B3A5C', .45) }, { R: 3, f: 0 }) + box(x, y, u0, u1, v0, v1, 3, z, c, { R: 4, f: 0 }) + '<g transform="' + onU(x, y, v0, z) + '">' + rect(u0 + 3, 0, u1 - u0 - 6, 2.6, 0, INK, ' fill-opacity=".12"') + front + '</g>';
  }
  // a counter in the colour of the house, with a wood top, and the clerk behind it
  function counter(x, y, L, c, who, over) {
    var p = Q(x, y, -4, 20), m = 3, g = 4, w = (2 * L - 4 - g * (m + 1)) / m, z = 30, i, f = '', C0 = { t: c.t, l: mix(c.t, c.m, .16), r: mix(c.t, c.m, .62) };
    for (i = 0; i < m; i++) f += rect(-L + 2 + g + i * (w + g), 5, w, z - 13, 2.4, mix(c.t, '#FFFFFF', .42), P.edge(c.m, 1.1)) + rect(-L + 2 + g + i * (w + g) + 2.4, 7.4, w - 4.8, z - 17.8, 1.4, mix(c.t, '#FFFFFF', .66));
    return (who ? '<g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ')">' + K.Figure(0, 0, who) + '</g>' : '') + body(x, y, -L, L, -9, 9, z, C0, f + (over || '')) + box(x, y, -L - 3, L + 3, -12.5, 11.5, z, z + 3.4, TOP, { R: 5, f: 1.1 });
  }
  function handle(u, y, w) { return ln('M' + n(u) + ',' + y + ' h' + w, '#7D8CA8', 1.2); }

  // the travel agency: a map of the world, a poster, a window, a low cabinet with a globe, a desk with a laptop, a phone and the office book.
  // o.agent: 0 = nobody, o.pose, o.wrote = 1: the line is in the book, o.who: a Figure, o.only: 'room' or 'desk', to put a person between the two
  K.TravelAgency = function (x, y, o) {
    o = o || {}; var c = T.blue, g, w, a = Q(x, y, -73, 41), d = Q(x, y, 6, 4), p = Q(d[0], d[1], -4, 22), s = '', b, f, q, W = { t: '#EBDFCF', l: '#E6D8C4', r: '#C3AE8F' }, FR = '#F1E7D9', i, B = { t: '#F6F8FB', l: '#DDE5F0', r: '#A9B8CF' };
    if (o.only !== 'desk') {
      g = frame(-56, 9, 88, 44, '#4D6C9A', '#E3ECF7') + '<g fill="#8AA6CC" transform="translate(-52 11.6)"><path d="M8,9 q5,-4 12,-2 q6,1 3,6 q-4,2 -4,6 q-3,3 -5,-1 q-6,-2 -6,-9 Z M20,23 q5,-1 6,3 q0,5 -4,8 q-3,0 -3,-5 Z M38,8 q6,-3 9,0 q1,4 -4,5 q-5,1 -5,-5 Z M38,17 q7,-2 10,2 q0,7 -5,11 q-4,0 -4,-6 q-3,-3 -1,-7 Z M50,8 q12,-5 21,0 q5,3 0,6 q-5,0 -6,5 q-4,3 -6,-2 q-8,0 -9,-9 Z M64,26 q6,-3 9,1 q0,4 -5,4 q-5,0 -4,-5 Z"/></g>' + '<path d="M-31,25 Q-16,12 1,23" fill="none" stroke="' + NAVY + '" stroke-width="1.3" stroke-dasharray="3 2.2" stroke-linecap="round"/>' + dot(-31, 25, 2.3, '#A8604F') + dot(-31, 25, .9, '#fff') + dot(1, 23, 2.3, '#A8604F') + dot(1, 23, .9, '#fff');
      g += frame(44, 9, 27, 33, '#FFFFFF', '#F3DDD0') + dot(57.5, 20, 4.6, '#D08E7E') + '<path d="M46,27.4 q5.6,-3 11.2,0 t11.8,0 V38.2 q0,1.8 -1.8,1.8 H47.8 q-1.8,0 -1.8,-1.8 Z" fill="#7FA6C6"/>' + ln('M49.4,33 h6 M58.4,36 h7', '#fff', .9, .8);
      w = P.view(-42, 11, 62, 37, 2) + P.radiator(-32, 56, 42, 15);
      s = P.room(x, y, U, V, H, c, g, w, [-66, 66, -46, 32], { ground: 'wood' }) + P.plant(a[0], a[1]);
      // the low cabinet at the wall: two doors, a globe, three books
      s += P.shade(x, y, 23, 83, 38, 56, 0, .26) + box(x, y, 27, 80, 43, 56.5, 0, 3, { t: '#8792A8', l: '#8FA0BC', r: '#6E7F9E' }, { R: 2, f: 0 }) + box(x, y, 26, 81, 42, 57, 2.6, 21, B, { R: 2.6, f: 0 }) + '<g transform="' + onU(x, y, 42, 21) + '">' + rect(28.4, 3, 24, 13, 1.4, '#F6F9FD', P.edge('#8F9CB4', 1.2)) + rect(54.6, 3, 24, 13, 1.4, '#F6F9FD', P.edge('#8F9CB4', 1.2)) + ln('M49.6,7.4 v4 M57.4,7.4 v4', '#7D8CA8', 1.2) + '</g>' + box(x, y, 24.6, 82.4, 40.6, 57.4, 21, 23.4, TOP, { R: 3, f: .8 });
      q = Q(x, y, 69, 48, 23.4); s += P.shade(x, y, 64, 75, 44, 53, 23.4, .2) + '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" rx="5" ry="2.4" fill="#6A7A9C"/>' + ln('M' + n(q[0]) + ',' + n(q[1]) + ' v-3.4 M' + n(q[0] + 5.6) + ',' + n(q[1] - 5.4) + ' A8,8 0 0 1 ' + n(q[0] - 5.4) + ',' + n(q[1] - 6), '#6A7A9C', 1.3) + '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 11) + '" r="7" fill="#A9C7E4" stroke="#4D6C9A" stroke-width=".9"/><path d="M' + n(q[0] - 4.6) + ',' + n(q[1] - 14) + ' q3,-3 5.4,-1.4 q.6,2.4 -2,3 q-.4,2.6 -2,2.4 q-1.8,-1.4 -1.4,-4 Z M' + n(q[0] + 1.6) + ',' + n(q[1] - 10.6) + ' q3,-1.4 4.2,.6 q-.6,3.2 -2.6,4 q-1.8,-1.6 -1.6,-4.6 Z" fill="#8FAC8C"/><circle cx="' + n(q[0] - 2.4) + '" cy="' + n(q[1] - 13.8) + '" r="2" fill="#fff" fill-opacity=".45"/>';
      [['#C07F6E', 0], ['#EBDFCF', 2], ['#6E86AB', 4]].forEach(function (e, j) { var z = 23.4 + e[1], u = 33 + j; s += box(x, y, u, u + 13 - j, 44, 53, z, z + 2, { t: mix(e[0], '#FFFFFF', .28), l: e[0], r: mix(e[0], INK, .24) }, { R: .9, f: .3 }); });
    }
    if (o.only === 'room') return s;
    if (o.only !== 'desk' && o.agent !== 0) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ')">' + K.Figure(0, 0, Object.assign({ top: '#5877A8', topD: '#446091', hair: '#7A5238', long: 1, pose: o.pose || 'stand' }, o.who)) + '</g>';
    // the desk: a wide panel at the left, three drawers at the right
    f = rect(-33.6, 4.6, 40.4, 17, 1.8, mix(FR, '#C8B69C', .2), P.edge('#B59F7F', 1.2)); for (i = 0; i < 3; i++) f += rect(10, 4.6 + i * 6, 23, 5, 1.2, FR, P.edge('#B59F7F', 1.2)) + handle(18, 7.1 + i * 6, 7);
    s += body(d[0], d[1], -37, 37, -11, 12, 27, W, f) + box(d[0], d[1], -41, 41, -15, 15, 27, 30.4, TOP, { R: 5, f: 1.1 });
    b = Q(d[0], d[1], 6, 0);
    return s + laptop(d[0], d[1], -24, 2, 30.4) + P.shade(d[0], d[1], -4, 15, -13, 13, 30.4, .18) + book(b[0], b[1], 30.4, .92, o.wrote) + deskPhone(d[0], d[1], 29, -4, 30.4) + mug(d[0], d[1], 31, 8.4, 30.4);
  };
  // the desk of an airline: the plan of the seats on the wall, a window with a plane, a counter with a clerk. o.clerk: 0 = nobody
  var SX = -6.3, SY = 21.8;      // the seat of the story: the middle of the fourth seat of the first row
  K.AirDesk = function (x, y, o) {
    o = o || {}; var c = T.teal, g = frame(-61, 11, 109, 40, '#47787B', '#F1F7F7'), i, j, w, d = Q(x, y, 10, -6), a = Q(x, y, -73, 41), tk;
    g += rect(-55, 34.4, 97, 2, 1, '#D5E3E4');
    for (i = 0; i < 7; i++) for (j = 0; j < 3; j++) { var X = -52.4 + i * 13.6, Y = 18.6 + j * 8.4 + (j > 1 ? 2 : 0), busy = (i * 5 + j * 3) % 7 < 3 && !(i === 3 && !j); g += rect(X, Y, 10.6, 6.4, 2, busy ? '#C9D3DC' : '#6FA3A5', P.edge(busy ? '#A3B0C6' : '#47787B', .9)) + rect(X + 1.2, Y + .9, 2.2, 4.6, 1, '#FFFFFF', ' fill-opacity=".55"'); }
    w = P.view(-42, 11, 66, 39, 1, { scene: sky, blind: 0 });
    tk = logo('<path d="M8.6,-5.6 q1.6,-1.8 .4,-2.8 q-1.2,-.8 -2.8,.8 L2.6,-3.8 L-6.4,-6 L-7.6,-4.6 L-.8,-.4 L-4,3 L-6.6,2.6 L-7.6,3.6 L-4.4,5.2 L-3,8.4 L-1.8,7.4 L-2.2,4.8 L1.2,1.6 L5.2,8.2 L6.6,7 L4.6,-1.8 Z" fill="' + c.d + '"/>');
    return P.room(x, y, U, V, H, c, g, w, null, { ground: 'tile' }) + P.plant(a[0], a[1]) + counter(d[0], d[1], 40, c, o.clerk === 0 ? null : Object.assign({ top: '#4B8386', topD: '#38686B', hair: '#2B2523', skin: '#A97C5F', skinD: '#946A50', flip: 1 }, o.who), tk) + laptop(d[0], d[1], 20, 0, 33.4) + mug(d[0], d[1], -30, 3, 33.4, '#DCEAEA');
  };
  // the reception of a hotel: a rack with keys on the wall, a window to the sea, a counter with a clerk and a bell. o.clerk: 0 = nobody
  var KX = 8.4, KY = 24.6;      // the key of the story
  function key(x, y, c) { return '<circle cx="' + n(x) + '" cy="' + n(y - 2) + '" r="2.1" fill="none" stroke="' + c + '" stroke-width="1.5"/>' + ln('M' + n(x) + ',' + n(y + .3) + ' v5 M' + n(x) + ',' + n(y + 4.8) + ' h1.8', c, 1.5); }
  K.HotelDesk = function (x, y, o) {
    o = o || {}; var c = T.plum, g = frame(-61, 11, 109, 40, '#A98F72', '#E9DDCD'), i, j, w, d = Q(x, y, 10, -6), a = Q(x, y, -73, 41), b, f, m;
    for (i = 0; i < 6; i++) for (j = 0; j < 2; j++) { g += rect(-53.4 + i * 15.9, 18.4 + j * 13.4, 12.4, 11.4, 2.2, '#C9B699', P.edge('#A98F72', 1)) + rect(-53.4 + i * 15.9, 18.4 + j * 13.4, 12.4, 2.2, 1.1, INK, ' fill-opacity=".12"'); if ((i * 3 + j * 5) % 4 !== 1 || (i === 3 && !j)) g += key(-47.2 + i * 15.9, 23.4 + j * 13.4, '#5F4F78'); }
    w = P.view(-38, 11, 58, 39, 2, { scene: sea, blind: 0 });
    // two curtains on a rail
    m = P.lin(0, 8, [[0, mix(c.t, c.m, .30)], [.35, mix(c.t, '#FFFFFF', .35)], [.6, mix(c.t, c.m, .34)], [1, mix(c.t, '#FFFFFF', .2)]]);
    w += '<defs>' + m.d + '</defs>' + ln('M-48,8.4 H30', '#8A7A62', 1.8) + [-47, 19.4].map(function (X) { return '<g transform="translate(' + X + ' 0)"><path d="M0,8.6 H9.6 V56 q-1.6,1.4 -3.2,0 q-1.6,1.4 -3.2,0 q-1.6,1.4 -3.2,0 Z" fill="url(#' + m.id + ')"' + P.edge(c.m, 1) + '/></g>'; }).join('');
    f = Q(d[0], d[1], 25, -1, 33.4); var bg = P.lin(f[0] - 5, f[0] + 5, [[0, '#E9D5A6'], [.4, '#F8EDCF'], [1, '#B99B62']]);
    b = P.shade(d[0], d[1], 20, 31, -5, 4, 33.4, .22) + '<ellipse cx="' + n(f[0]) + '" cy="' + n(f[1]) + '" rx="6.4" ry="3.1" fill="#5F4F78"/><defs>' + bg.d + '</defs><path d="M' + n(f[0] - 5) + ',' + n(f[1] - .6) + ' a5,5.6 0 0 1 10,0 q-5,2.6 -10,0 Z" fill="url(#' + bg.id + ')" stroke="#8A7A62" stroke-width=".7"/>' + dot(f[0], f[1] - 7, 1.3, '#5F4F78');
    return P.room(x, y, U, V, H, c, g, w, null, { ground: 'wood' }) + P.plant(a[0], a[1]) + counter(d[0], d[1], 40, c, o.clerk === 0 ? null : Object.assign({ top: '#7F6F9C', topD: '#66577F', hair: '#8C9099', flip: 1 }, o.who), logo('<path d="M-7.4,5.4 V-4.6 M-7.4,3 H7.4 V5.4 M7.4,3 V.6 q0,-2.4 -2.4,-2.4 H-2 V3" fill="none" stroke="' + c.d + '" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"/><circle cx="-4.6" cy="-.9" r="1.8" fill="' + c.d + '"/>')) + b + P.shade(d[0], d[1], -32, -16, -8, 7, 33.4, .16) + book(Q(d[0], d[1], -23, 0)[0], Q(d[0], d[1], -23, 0)[1], 33.4, .58);
  };
  // the office book, open, seen large. o.wrote = 1: with the line
  K.OfficeBook = function (x, y, o) { return P.shadow(x, y, -27, 27, -42, 42) + book(x, y, 0, 3, o && o.wrote); };
  // a suitcase: round corners, three lines, two locks, wheels, a handle
  K.Suitcase = function (x, y, o) {
    var c = o && o.f || { t: '#D59A88', l: '#BF7867', r: '#8F5141' }, a = Q(x, y, -4.8, 1, 27), b = Q(x, y, 4.8, 1, 27), s = P.shade(x, y, -11, 12, -6, 7, 0, .3), w = function (u, v) { var q = Q(x, y, u, v, 1.4); return '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" rx="1.7" ry="1.9" fill="#36425C"/>'; };
    s += w(-7, 4) + w(7.4, 4) + w(-7, -3.4) + w(7.4, -3.4) + ln('M' + n(a[0]) + ',' + n(a[1]) + ' v-10 q0,-3 2.8,-1.6 L' + n(b[0] - 2) + ',' + n(b[1] - 12.4) + ' q2,1 2,3.6 V' + n(b[1]), '#5A6884', 2.6) + ln('M' + n(a[0]) + ',' + n(a[1]) + ' v-10 q0,-3 2.8,-1.6 L' + n(b[0] - 2) + ',' + n(b[1] - 12.4) + ' q2,1 2,3.6 V' + n(b[1]), '#B9C3D4', 1.2);
    return s + box(x, y, -10.4, 10.4, -5, 6, 2.4, 28, c, { R: 3.6, f: 1.8 }) + '<g transform="' + onU(x, y, -5, 28) + '">' + ln('M-5,5.4 V21 M0,5.4 V21 M5,5.4 V21', '#7A4335', 1.5, .5) + ln('M-4.2,5.4 V21 M.8,5.4 V21 M5.8,5.4 V21', '#fff', .7, .4) + '</g><g transform="' + onV(x, y, 10.4, 28) + '">' + rect(-1.4, 9.4, 3.6, 5, 1, '#D9DEE8', P.edge('#8F9CB4', 1)) + '</g>';
  };
  var at = function (u, z) { return Q(0, 0, u, V, H - z); };
  window.TRAVEL = {
    U: U, V: V, H: H, sea: sea, frame: frame,
    glow: function (d) { return 'M' + P.at(0, 4, P.ringUV(-U - 26, U + 19, -V - 19, V + 26, 30), 0).map(function (p) { return n(p[0]) + ',' + n(p[1]); }).join(' L') + ' Z'; },
    mark: function (x, y, k, w, h, c) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ') matrix(1 .5 0 1 0 0)">' + rect(-w / 2 - 2.6, -h / 2 - 2.6, w + 5.2, h + 5.2, 4.2, '#fff', ' stroke="' + c + '" stroke-width="1.7"') + rect(-w / 2, -h / 2, w, h, 2.2, c) + '</g>'; },
    seat: function (x, y, k) { var q = at(SX, SY); return [x + q[0] * k, y + q[1] * k]; }, key: function (x, y, k) { var q = at(KX, KY); return [x + q[0] * k, y + q[1] * k]; }
  };
})();
