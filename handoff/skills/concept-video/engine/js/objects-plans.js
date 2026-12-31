/* iso-objects b8e9bbe1e862: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The plans of a house, the office of an architect and a city office, in the style of pro.js. PRO.K:
   PlanOffice                     a wide room: a window, a wall with pinned plans, a cabinet with flat drawers
   PlanTable {sheet, who}         a drawing table with a sheet on it; who: the look of the person behind it
   PlanDrawers {open}             the cabinet alone, with wide flat drawers; open: 1..5 one drawer is open
   CityOffice                     a wide room: a counter window, a shelf with rolled plans, a clock
   CityCounter {who, stamp}       the counter with a tray, a stamp (stamp: 1) and a person behind it
   PlanPerson {role, flip, pose}  role: 'architect' | 'clerk' | 'water' | 'wires' | 'heat' (each with the tool of the trade)
   PlanSheet {p, bad, wide, c}    one sheet from the front, 160 x 120 from its top left corner: p 'floor' | 'water' | 'wires' | 'heat' | 'set';
                                  bad: the thin pipe; wide: the wide door; c: 1 an empty box in the corner for the version
   CityStamp {}                   the mark of a stamp, a ring of 60 with a tick
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, W = P.W, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var SLATE = { t: '#D5DFEE', l: '#8DA3C4', r: '#6E86AB' }, INK = '#3A4F7E', BLUE = '#4F7FB5', RED = '#C07F6E', PLUM = '#84749B';
  var line = function (d, c, w, x) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (x || '') + '/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };

  // the drawing of the house in a field of 160 x 120; f: which lines it shows
  function plan(o) {
    var p = o.p, wall = p === 'floor' || p === 'set' ? INK : '#B4BFD0', s = '';
    if (p === 'floor' || p === 'set') s += r(98, 16, 44, 32, '#DCE8F2');
    // the outer walls with a door opening below, the inner walls with their openings
    var d = o.wide ? 40 : 56, q = 72 - d;
    s += line('M' + d + ',84 H18 V16 H142 V84 H72', wall, 2.8) + line('M66,16 V40 M66,54 V62 M98,16 V34 M98,48 H112 M126,48 H142 M66,62 H84 M18,50 H44 M58,50 H66', wall, 2);
    if (p === 'floor' || p === 'set') s += line('M' + d + ',84 v' + q + ' M72,84 a' + q + ',' + q + ' 0 0 1 -' + q + ',' + q, '#8DA3C4', 1.2);
    if (p === 'floor') s += r(104, 20, 20, 9, '#fff', { s: 1, rx: 3, w: .8 }) + '<circle cx="134" cy="26" r="4.4" fill="#fff" stroke="#8DA3C4" stroke-width="1.2"/>';
    if (p === 'water' || p === 'set') s += line('M26,24 H58 V74 H110', BLUE, p === 'set' ? 1.8 : 3) + line('M110,74 V40 H134 V26', o.bad ? RED : BLUE, o.bad ? 1.3 : p === 'set' ? 1.8 : 3) + [[26, 24], [110, 74], [134, 26]].map(function (c) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + (p === 'set' ? 2.6 : 4) + '" fill="#fff" stroke="' + (o.bad && c[0] === 134 ? RED : BLUE) + '" stroke-width="1.8"/>'; }).join('');
    if (p === 'wires' || p === 'set') s += line('M30,74 V34 H82 V28 H120 M82,34 V70 H130', RED, p === 'set' ? 1.3 : 2, ' stroke-dasharray="5 3.4"') + (p === 'set' ? '' : [[30, 34], [120, 28], [130, 70], [82, 52]].map(function (c) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="5" fill="#fff" stroke="' + RED + '" stroke-width="1.8"/>' + line('M' + (c[0] - 3) + ',' + (c[1] - 3) + ' l6,6 m0,-6 l-6,6', RED, 1.4); }).join(''));
    if (p === 'heat') s += [[24, 20, 26], [74, 20, 18], [104, 38, 24], [24, 74, 30], [100, 72, 30]].map(function (c) { var i, w = ''; for (i = 0; i <= c[2]; i += 5) w += 'M' + (c[0] + i) + ',' + c[1] + ' v7 '; return line(w + 'M' + c[0] + ',' + c[1] + ' h' + (c[2] - c[2] % 5) + ' m0,7 h-' + (c[2] - c[2] % 5), PLUM, 1.7); }).join('');
    return s;
  }
  K.PlanSheet = function (x, y, o) {
    var s = '', one = function (dx, dy, in_) { return '<g transform="translate(' + dx + ' ' + dy + ')">' + r(0, 0, 160, 120, '#FFFFFF', { s: 1, o: .5, rx: 3, w: 1 }) + in_ + '</g>'; };
    if (o.p === 'set') s += one(10, -10, '') + one(5, -5, '');
    s += one(0, 0, plan(o) + (o.c ? r(100, 97, 54, 18, '#EEF2F8', { s: 1, o: .5, rx: 2, w: .8 }) : line('M112,104 h36 M112,110 h24', '#B4BFD0', 2)));
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')">' + s + '</g>';
  };
  K.CityStamp = function (x, y, o) {
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') rotate(-10)"><circle r="30" fill="#EAF1E8" fill-opacity=".92" stroke="#5B8260" stroke-width="3"/><circle r="24" fill="none" stroke="#5B8260" stroke-width="1.3"/>' + line('M-11,1 l8,8 l15,-17', '#5B8260', 4.4) + '</g>';
  };

  // the cabinet with wide drawers, 60 wide
  function drawers(x, y, o) {
    var s = shadow(x, y, -32, 32, -15, 15) + box(x, y, -30, 30, -13, 13, 0, 46, SLATE), f = '', i;
    for (i = 0; i < 5; i++) f += r(-27.5, 3 + i * 8.4, 55, 7, '#A9BAD4', { s: 1, w: .7, rx: .8 }) + r(-5, 5.4 + i * 8.4, 10, 2.2, '#F4F5F3', { rx: 1 });
    s += g(onU(x, y, -13, 46), f) + box(x, y, -32, 32, -15, 15, 46, 49, OAK);
    if (o.open) { i = 46 - 3 - (o.open - 1) * 8.4; s += box(x, y, -27.5, 27.5, -27, -13, i - 7, i, SLATE, { w: .9 }) + face([Q(x, y, -25, -25, i + .3), Q(x, y, 25, -25, i + .3), Q(x, y, 25, -13, i + .3), Q(x, y, -25, -13, i + .3)], '#fff', { w: .8 }) + line('M' + Q(x, y, -18, -21, i + .5).map(n) + ' L' + Q(x, y, 16, -21, i + .5).map(n) + ' M' + Q(x, y, -18, -17, i + .5).map(n) + ' L' + Q(x, y, 4, -17, i + .5).map(n), '#8DA3C4', 1); }
    return s;
  }
  K.PlanDrawers = function (x, y, o) { return drawers(x, y, o || {}); };

  var pin = function (x, y, z, p) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')">' + K.PlanSheet(0, 0, { p: p }) + '</g>'; };
  K.PlanOffice = function (x, y) {
    var U = 134, V = 78, H = 98, b = pin(-100, 18, .33, 'floor') + pin(-40, 18, .33, 'water') + pin(-40, 62, .2, 'heat') + pin(18, 18, .33, 'wires'), w;
    w = P.glass(-46, 20, 62, 44, '#D5E4F0') + line('M-15,20 V64', '#fff', 1.8) + r(-48, 64, 66, 3, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.navy, b, w, null) + (function () { var c = Q(x, y, 100, 60); return drawers(c[0], c[1], {}); })();
  };
  K.PlanTable = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 2, 28), s = shadow(x, y, -40, 40, -20, 20), top = function (u, v, z) { return Q(x, y, u, v, 32 + (v + 17) * .22 + (z || 0)); }, board = function (z, f, e) { return '<path d="M' + P.soften([[-39, -19], [39, -19], [39, 19], [-39, 19]], 8).map(function (q) { return top(q[0], q[1], z).map(n).join(','); }).join(' L') + ' Z" fill="' + f + '"' + e + '/>'; };
    if (o.who) s += K.PlanPerson(p[0], p[1], Object.assign({ flip: 1 }, o.who));
    s += box(x, y, -33, -27, -13, 13, 0, 32, OAK) + box(x, y, 27, 33, -13, 13, 0, 32, OAK) + box(x, y, -28, 28, -2, 1, 8, 12, OAK);
    s += board(0, '#B9A98F', ' stroke="#7E7463" stroke-width="' + P.lw(1.8) + '"') + board(-3.6, '#B9A98F', ' stroke="#7E7463" stroke-width="' + P.lw(1.8) + '"') + [-3, -2.4, -1.8, -1.2, -.6].map(function (z) { return board(z, '#CDBFAC', ''); }).join('') + board(0, '#F0E8DC', ' stroke="#fff" stroke-opacity=".7" stroke-width="' + P.lw(.9) + '"');
    if (o.sheet !== 0) {
      s += face([top(-24, -14, .3), top(22, -14, .3), top(22, 14, .3), top(-24, 14, .3)], '#fff', { w: .9 });
      var L = function (a) { return 'M' + a.map(function (q) { return top(q[0], q[1], .5).map(n).join(','); }).join(' L'); };
      s += line(L([[-19, 10], [17, 10], [17, -9], [-19, -9], [-19, 10]]) + L([[-6, 10], [-6, 1], [-19, 1]]) + L([[6, 10], [6, -2], [17, -2]]), INK, 1.1) + line(L([[-14, 6], [-1, 6], [-1, -5], [12, -5]]), BLUE, 1.2);
    }
    return s;
  };

  K.CityOffice = function (x, y) {
    var U = 134, V = 78, H = 98, i, b, w;
    // the shelf with rolled plans, a notice board and a clock on the back wall
    b = r(-108, 24, 92, 70, '#C0AD95', { s: 1 });
    for (i = 0; i < 3; i++) { b += r(-105, 27 + i * 22, 86, 18.6, '#EFE7DB'); for (var j = 0; j < 9; j++) if ((j + i * 4) % 7 !== 5) b += '<circle cx="' + (-99 + j * 9.2) + '" cy="' + (40.6 + i * 22) + '" r="4" fill="' + ['#fff', '#E3EAF4', '#F1E6E1'][(i + j) % 3] + '" stroke="#8793AC" stroke-width=".9"/><circle cx="' + (-99 + j * 9.2) + '" cy="' + (40.6 + i * 22) + '" r="1.5" fill="none" stroke="#8793AC" stroke-width=".8"/>'; }
    b += r(14, 22, 52, 34, '#D9E2EE', { s: 1 }) + r(18, 26, 14, 18, '#fff', { s: 1, w: .6 }) + r(35, 26, 12, 12, '#fff', { s: 1, w: .6 }) + r(50, 30, 12, 18, '#fff', { s: 1, w: .6 });
    b += '<circle cx="98" cy="36" r="11" fill="#fff" stroke="#46536E" stroke-width="2"/>' + line('M98,36 V29 M98,36 L103,39', '#46536E', 1.6);
    w = P.glass(-46, 20, 62, 44, '#D5E4F0') + line('M-25,20 V64 M-4,20 V64', '#fff', 1.8) + r(-48, 64, 66, 3, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.olive, b, w, null);
  };
  K.CityCounter = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -2, 24), a = Q(x, y, -20, 0, 37), b = Q(x, y, 26, 2, 37), s = shadow(x, y, -46, 46, -13, 13);
    if (o.who) s += K.PlanPerson(p[0], p[1], Object.assign({ role: 'clerk', flip: 1 }, o.who));
    s += box(x, y, -43, 43, -10, 10, 0, 34, { t: OAK.t, l: '#F4F1EB', r: '#DDD8CF' }) + g(onU(x, y, -10, 34), r(-43, 0, 86, 5, T.olive.m) + line('M-14,5 V34 M14,5 V34', 'rgba(70,83,110,.3)', .9)) + box(x, y, -46, 46, -13, 13, 34, 37, OAK);
    s += face([Q(a[0], a[1], -12, -8, .3), Q(a[0], a[1], 12, -8, .3), Q(a[0], a[1], 12, 8, .3), Q(a[0], a[1], -12, 8, .3)], '#fff', { w: .8 }) + line('M' + Q(a[0], a[1], -8, 5, .5).map(n) + ' L' + Q(a[0], a[1], 8, 5, .5).map(n) + ' L' + Q(a[0], a[1], 8, -5, .5).map(n) + ' L' + Q(a[0], a[1], -8, -5, .5).map(n) + ' Z M' + Q(a[0], a[1], 0, 5, .5).map(n) + ' L' + Q(a[0], a[1], 0, 0, .5).map(n), INK, 1);
    if (o.stamp !== 0) s += box(b[0], b[1], -9, 9, -6, 6, 0, 2, { t: '#5B8260', l: '#4C6F51', r: '#3F5E44' }, { w: .7 }) + '<path d="M' + n(b[0] - 4) + ',' + n(b[1] - 4) + ' h8 l-2,-7 q3,-6 -2,-8 q-5,2 -2,8 Z" fill="#8B5B4C"' + edge(.9) + '/>';
    return s;
  };

  var LOOK = {
    architect: { top: '#EFEDE8', topD: '#D9D5CC', pants: '#46536E', pantsD: '#36425C', hair: '#8C9099', long: 1, glasses: 1 },
    clerk: { top: '#5B8260', topD: '#4A6C4F', pants: '#46536E', pantsD: '#36425C', hair: '#3A2C28', skin: '#8F6750', skinD: '#7C5743' },
    water: { top: '#5C83AE', topD: '#486B92', pants: '#46536E', pantsD: '#36425C', hair: '#4A3A32' },
    wires: { top: '#B57666', topD: '#97604F', pants: '#5A6884', pantsD: '#46536E', hair: '#241D1B', long: 1, skin: '#A97C5F', skinD: '#946A50' },
    heat: { top: '#84749B', topD: '#6C5E82', pants: '#46536E', pantsD: '#36425C', hair: '#B08A5A' }
  };
  K.PlanPerson = function (x, y, o) {
    var role = o.role || 'architect', t = '';
    if (role === 'water') t = line('M14,-52 L21,-68', '#8793AC', 3) + '<path d="M18,-70 q-2,-6 4,-8 l1,4 l3,-1 l1,-4 q4,5 -2,9 Z" fill="#8793AC"' + edge(.7) + '/>';
    if (role === 'wires') t = '<path d="M13,-54 l3,-12 h4 l-1,-6 l-6,10 h4 Z" fill="#6E86AB"' + edge(.8) + '/>' + line('M12,-56 q12,8 14,-2 q1,-8 8,-5', RED, 1.6);
    if (role === 'heat') t = r(11, -68, 15, 12, '#F4F5F3', { s: 1, rx: 1.4, w: .9 }) + line('M14,-66 v8 M17,-66 v8 M20,-66 v8 M23,-66 v8', PLUM, 1.3);
    return K.Figure(x, y, Object.assign({}, LOOK[role], { pose: o.pose || (role === 'clerk' || role === 'architect' ? 'type' : 'hold'), flip: o.flip, behind: t }));
  };
})();
