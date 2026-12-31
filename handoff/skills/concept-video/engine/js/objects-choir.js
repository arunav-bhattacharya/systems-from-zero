/* iso-objects 94780ef5f528: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Music: a room to practise, a concert hall and its doors, in the style of pro.js. PRO.K:
   UprightPiano {}                  an upright piano in the size of a person; its keys look at us. Piano of the store is larger and has a card on it
   ChoirRoom {}                     the room where a choir practises: a piano, a window, a poster with a note, a board, a rug
   MoneyTable {who, env, list}      a table for the money of a group; env: 1 = an envelope lies on it; list: 1 = a list of costs lies on it; who: a Figure that sits behind it
   ConcertHall {main, side, ring}   a concert hall with a stage and a piano, a main door at the left and a side door at the back; main, side: 'shut', 'open' or 'stuck' (chairs stand in the way); ring: 1 = the alarm bell rings
   ChairPile {n}                    wooden chairs on top of each other; n: how many (5)
   HallCorridor {side, pile}        a corridor behind a fire door; side: the door as in ConcertHall; pile: 1 = chairs stand in front of the door
   WallPiece {kind}                 a piece of a wall; kind: sign = with a sign that forbids something, door = with a real door that is shut
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke, line = P.stroke, shadow = P.shadow;
  var WOOD = { t: '#B98A6A', l: '#A5785A', r: '#855C44' };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  // an upright piano in the size of a person; its keys look at us. Piano of the store is larger and has a card on it
  K.UprightPiano = function (x, y) {
    var s = shadow(x, y, -32, 32, -20, 9), i, w = '';
    s += box(x, y, -30, 30, -8, 8, 0, 46, WOOD, { R: 2.4 }) + g(onU(x, y, -8, 46), r(-25, 6, 50, 12, '#C49A7C', { s: 1, w: .6, rx: 1.4 }) + r(-25, 31, 50, 10, '#B0805F', { s: 1, w: .6, rx: 1.4 }) + r(-9, 5, 18, 12, '#fff', { s: 1, w: .6, rx: .8 }) + line('M0,5.4 V16.6 M-6.6,9 h4.4 M-6.6,12 h4.4 M2.4,9 h4.4 M2.4,12 h4.4', '#9FB0CC', .8));
    [-26, 26].forEach(function (u) { s += box(x, y, u - 2, u + 2, -19, -15, 0, 20, WOOD, { R: 1 }); });
    s += box(x, y, -30, 30, -20, -8, 20, 25, WOOD, { R: 1.6 });
    for (i = 0; i < 14; i++) w += face([Q(x, y, -26 + i * 3.72, -18.6, 25.3), Q(x, y, -22.6 + i * 3.72, -18.6, 25.3), Q(x, y, -22.6 + i * 3.72, -10, 25.3), Q(x, y, -26 + i * 3.72, -10, 25.3)], '#fff', { R: .3 });
    for (i = 0; i < 13; i++) if (i % 7 !== 2 && i % 7 !== 6) w += face([Q(x, y, -23.4 + i * 3.72, -15, 25.7), Q(x, y, -21.4 + i * 3.72, -15, 25.7), Q(x, y, -21.4 + i * 3.72, -10, 25.7), Q(x, y, -23.4 + i * 3.72, -10, 25.7)], '#2B3750', { R: .2 });
    return s + w;
  };
  // the room where a choir practises: a piano, a window, a poster with a note, a board, a rug
  K.ChoirRoom = function (x, y) {
    var U = 112, V = 72, H = 98, b, w, p = Q(x, y, -46, 58), q = Q(x, y, 96, 56);
    b = r(4, 18, 34, 42, '#fff', { s: 1, w: .8, rx: 1.4 }) + r(7, 21, 28, 36, '#CFD3E8', { rx: 1 }) + line('M17,46 V30 l10,-3 V43', '#2C4273', 1.8) + '<ellipse cx="14.6" cy="46.4" rx="2.9" ry="2.2" fill="#2C4273"/><ellipse cx="24.6" cy="43.4" rx="2.9" ry="2.2" fill="#2C4273"/>' + r(54, 26, 40, 30, '#D9C3A2', { s: 1, w: .8, rx: 1.6 }) + [[58, 30, '#fff'], [73, 30, '#E3C9C0'], [58, 43, '#C6DAD8'], [73, 43, '#fff']].map(function (a) { return r(a[0], a[1], 12, 9.6, a[2], { s: 1, w: .5, rx: .8 }); }).join('');
    w = P.view(-44, 20, 64, 40, 2, { green: 1 });
    return P.room(x, y, U, V, H, T.plum, b, w, [-36, 74, -50, 20]) + K.UprightPiano(p[0], p[1]) + P.plant(q[0], q[1]);
  };
  // a table for the money of a group; env: 1 = an envelope lies on it; list: 1 = a list of costs lies on it; who: a Figure that sits behind it
  K.MoneyTable = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 4, 16), s = shadow(x, y, -36, 36, -15, 15), W = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, z = 28.3, sh = function (u0, u1, v0, v1, f, h) { return face([Q(x, y, u0, v0, h || z), Q(x, y, u1, v0, h || z), Q(x, y, u1, v1, h || z), Q(x, y, u0, v1, h || z)], f, { R: 1 }); };
    if (o.who) s += g('translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')', K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type', flip: 1 }, o.who)));
    s += box(x, y, -33, -28, -11, 11, 0, 25, W) + box(x, y, 28, 33, -11, 11, 0, 25, W) + box(x, y, -36, 36, -14, 14, 25, 28, OAK);
    if (o.env) s += sh(12, 30, -8, 7, '#DDB980') + line('M' + pt(Q(x, y, 12.6, 6.6, z)) + ' L' + pt(Q(x, y, 21, -1.6, z)) + ' L' + pt(Q(x, y, 29.4, 6.6, z)), '#8F6C3C', 1.1);
    if (o.list) { s += sh(-22, -6, -9, 9, '#fff'); [5, 1.6, -1.8, -5.2].forEach(function (v) { s += line('M' + pt(Q(x, y, -19.6, v, z)) + ' L' + pt(Q(x, y, -8.6, v, z)), '#A7B0C2', 1); }); }
    return s;
  };
  var WOOD = { t: '#B98A6A', l: '#A5785A', r: '#855C44' }, LEAF = { f: '#7E9FA6', d: '#567880', g: '#93B1B7' };
  // ---- a door on a wall, drawn in the plane of the wall. X: its left edge, H: the height of the wall, w and h: the size of the opening
  //      st: 'shut' | 'open' | 'stuck' (a small gap, and chairs in the gap); two: a door with two leaves; bar: a bar to push
  function door(X, H, w, h, st, o) {
    o = o || {}; var y = H - h, s = r(X - 4, y - 4, w + 8, h + 4, '#8FA6AC', { s: 1, rx: 1.4 }) + r(X, y, w, h, '#41505F'), leaf = function (a, b, far) {
      var d = far ? 5 : 0, m = (a + b) / 2;
      return '<path d="M' + a + ',' + y + ' L' + b + ',' + n(y + d) + ' V' + n(H - d * .4) + ' L' + a + ',' + H + ' Z" fill="' + (far ? LEAF.g : LEAF.f) + '" stroke="' + LEAF.d + '" stroke-width=".9" stroke-linejoin="round"/>' + (Math.abs(b - a) > 12 ? '<rect x="' + n(Math.min(a, b) + 5) + '" y="' + (y + 8) + '" width="' + n(Math.abs(b - a) - 10) + '" height="17" rx="1.4" fill="#D6E2F0" stroke="' + LEAF.d + '" stroke-width=".7"/>' + ln('M' + n(Math.min(a, b) + 4) + ',' + n(y + h * .56) + ' H' + n(Math.max(a, b) - 4), '#F4F6FA', 3.4) + ln('M' + n(Math.min(a, b) + 4) + ',' + n(y + h * .56) + ' H' + n(Math.max(a, b) - 4), LEAF.d, .6) : '');
    };
    if (st === 'open') { s += r(X + 1, y + 1, w - 2, h - 1, '#E9F0E4') + '<path d="M' + (X + 1) + ',' + H + ' L' + (X + 8) + ',' + (H - 9) + ' H' + (X + w - 1) + ' V' + H + ' Z" fill="#CFC9BC"/>' + leaf(X + w, X + w - 11, 1); if (o.two) s += leaf(X, X + 11, 1); }
    else if (st === 'stuck') { s += r(X + 1, y + 1, w - 2, h - 1, '#5B6878') + [0, 1, 2, 3, 4].map(function (i) { var b = H - 14 - i * 7; return ln('M' + (X + 1.6) + ',' + b + ' h10', '#D9B98F', 3) + ln('M' + (X + 2.6) + ',' + b + ' v-9', '#B98F64', 1.6); }).join('') + ln('M' + (X + 3.6) + ',' + (H - 13) + ' V' + (H - 2) + ' M' + (X + 9.6) + ',' + (H - 13) + ' V' + (H - 2), '#8A6A48', 1.8) + leaf(X + w, X + 11, 0); }
    else s += o.two ? leaf(X, X + w / 2, 0) + leaf(X + w / 2, X + w, 0) : leaf(X, X + w, 0);
    return s;
  }
  // the green sign over a way out
  function exit(cx, y) { return r(cx - 13, y, 26, 11, '#5C8A67', { s: 1, rx: 1.6 }) + ln('M' + (cx - 7) + ',' + (y + 5.5) + ' h12 m-4,-3 l4,3 l-4,3', '#fff', 1.7); }
  // the bell of the alarm on a wall; ring: with waves
  function bell(cx, cy, ring) { return (ring ? ln('M' + (cx - 13) + ',' + (cy - 8) + ' q-5,8 0,16 M' + (cx + 13) + ',' + (cy - 8) + ' q5,8 0,16 M' + (cx - 19) + ',' + (cy - 11) + ' q-7,11 0,22 M' + (cx + 19) + ',' + (cy - 11) + ' q7,11 0,22', '#A06353', 1.8) : '') + '<circle cx="' + cx + '" cy="' + cy + '" r="8.6" fill="#C07F6E" stroke="#8E4F41" stroke-width=".9"/><circle cx="' + cx + '" cy="' + cy + '" r="3.2" fill="#F4E2DD" stroke="#8E4F41" stroke-width=".7"/>'; }
  // a concert hall with a stage and a piano, a main door at the left and a side door at the back; main, side: 'shut', 'open' or 'stuck' (chairs stand in the way); ring: 1 = the alarm bell rings
  K.ConcertHall = function (x, y, o) {
    o = o || {}; var U = 124, V = 82, H = 104, b, w, p = Q(x, y, -58, 56, 9), i;
    // the back wall: a curtain behind the stage, the bell, the side door
    b = ''; for (i = 0; i < 9; i++) b += '<path d="M' + (-112 + i * 12) + ',10 h12 V94 q-6,4 -12,0 Z" fill="' + (i % 2 ? '#A394B8' : '#8E7FA6') + '"/>';
    b = '<g>' + b + '</g>' + r(-115, 6, 114, 6, '#6F6187', { s: 1, rx: 1.4 }) + bell(27, 30, o.ring) + door(50, H, 40, 66, o.side || 'shut') + exit(70, 18);
    w = door(-62, H, 46, 66, o.main || 'shut', { two: 1 }) + exit(-39, 18) + P.view(22, 20, 44, 34, 2, {});
    var s = P.room(x, y, U, V, H, T.blue, b, w, 0) + box(x, y, -118, -8, 22, 78, 0, 9, { t: '#DDC4A2', l: '#C6A880', r: '#A98A63' }) + K.UprightPiano(p[0], p[1]);
    return s;
  };
  // wooden chairs on top of each other; n: how many (5)
  K.ChairPile = function (x, y, o) {
    var m = (o || {}).n || 5, C = { t: '#E4C9A3', l: '#CFAE84', r: '#B28E64' }, L = { t: '#A98A63', l: '#8F7250', r: '#775D40' }, s = shadow(x, y, -11, 11, -11, 11), i;
    [[-8, 8], [8, 8], [-8, -8], [8, -8]].forEach(function (q) { s += box(x, y, q[0] - 1.3, q[0] + 1.3, q[1] - 1.3, q[1] + 1.3, 0, 15, L, { R: .6 }); });
    for (i = 0; i < m; i++) { var z = 14 + i * 7; s += box(x, y, -9.6, 9.6, 7, 9.6, z + 1, z + 24, C, { R: 1 }) + box(x, y, -10, 10, -10, 9, z, z + 3.2, C, { R: 1.6 }); }
    return s;
  };
  // a corridor behind a fire door; side: the door as in ConcertHall; pile: 1 = chairs stand in front of the door
  K.HallCorridor = function (x, y, o) {
    o = o || {}; var U = 74, V = 46, H = 92, a = Q(x, y, -26, 26), b = Q(x, y, -2, 24), c = Q(x, y, 24, 22), s;
    s = P.room(x, y, U, V, H, T.blue, door(-26, H, 40, 66, o.side || 'shut') + exit(-6, 8), r(-30, 24, 40, 28, '#fff', { s: 1, rx: 1.4 }) + ln('M-24,32 h28 M-24,38 h22 M-24,44 h26', '#B9C3D4', 1.6), 0);
    if (o.pile) s += K.ChairPile(a[0], a[1], { n: 5 }) + K.ChairPile(b[0], b[1], { n: 6 }) + K.ChairPile(c[0], c[1], { n: 4 });
    return s;
  };
  // a piece of a wall; kind: sign = with a sign that forbids something, door = with a real door that is shut
  K.WallPiece = function (x, y, o) {
    var H = 96, d = (o || {}).kind === 'door' ? door(-21, H, 42, 70, 'shut') + exit(0, 10) : r(-21, 20, 42, 42, '#fff', { s: 1, rx: 1.8 }) + '<circle cx="0" cy="41" r="14.4" fill="#fff" stroke="#A06353" stroke-width="3.4"/>' + r(-9.4, 38.8, 15, 4.4, '#fff', { s: 1, w: .8 }) + r(5, 38.8, 4.6, 4.4, '#C07F6E') + ln('M-9.8,31.2 L9.8,50.8', '#A06353', 3.2);
    return shadow(x, y, -38, 38, -6, 6) + box(x, y, -38, 38, -4, 4, 0, H, { t: '#F7F9FC', l: '#DFE6F1', r: '#B9C6DB' }, { R: 1.6 }) + g(onU(x, y, -4, H), d);
  };
})();
