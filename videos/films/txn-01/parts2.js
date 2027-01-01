/* The house of the comparison (steps 6 and 7): a front room, a back room and a corridor, five boxes in each room. Drawn with the shapes of the shared store (PRO); the box is MoveBox of the store, the people are the people of the engine.
   K.TwoRooms(x, y)     the house with no roof. The rooms lie along v: the front room at v < 0 (left), the back room at v > 0 (right); the corridor in front of both
   t.house(X, Y, Z)     { room(o), at(u, v, z), box(id, u, v), F, B = the places of the boxes in the two rooms, fig(id, who, flip), carry(id) = the helper with two boxes }
   t.plan(x, y, n, o)   the photo from above: n = { f: boxes in front, b: in the back, c: on the way } */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, r = P.r, part = k.part, KP = k.work.KP, U = 95, V = 165, H = 92;
  var WL = { t: '#F4F7F3', l: '#C6D5C4', r: '#A9BDA6' };
  K.TwoRooms = function (x, y) {
    var w = '', i, s; [-118, -58, 48, 108].forEach(function (v) { w += r(v - 17, 18, 34, 38, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M' + v + ',18 V56 M' + (v - 17) + ',37 h34" stroke="#F7F8FB" stroke-width="2"/>'; });
    s = P.room(x, y, U, V, H, T.sage, '', w, 0, { ground: 'wood' });
    s += P.plate(x, y, 26, U - 2, -V + 2, V - 2, .6, '#DDE4EA', { R: 2 });                       // the corridor
    s += box(x, y, -U, 22, -3, 3, 0, 46, WL, { R: 1 });                                          // the wall between the rooms
    return s;
  };
  // the low wall before the rooms, with two doors; it stands before the boxes
  K.RoomKerb = function (x, y) { return [[96, V], [-12, 42], [-V, -66]].map(function (q) { return box(x, y, 21, 26, q[0], q[1], 0, 9, WL, { R: 1 }); }).join(''); };
  K.SmallBox = function (x, y, o) { return K.MoveBox(x, y, Object.assign({ w: 12, d: 10, h: 17, label: 0 }, o)); };
  t.house = function (X, Y, Z) {
    var h = { X: X, Y: Y, Z: Z }; h.at = function (u, v, z) { var q = Q(0, 0, u, v, z || 0); return [X + Z * q[0], Y + Z * q[1]]; };
    var R = function (c) { return [[-68, c + 54], [-68, c + 18], [-68, c - 18], [-30, c + 34], [-30, c - 2], [-68, c - 54], [-30, c - 38]]; };
    h.F = R(-84); h.B = R(84);
    var one = function (name, a, s, o) { return '<g class="obj">' + k.draw(name, a[0], a[1], s, o || {}) + '</g>'; };
    h.room = function (o) { return part(one('TwoRooms', [X, Y], Z), Object.assign({ cls: 'keep', now: [] }, o)); };
    h.kerb = function (o) { return part(one('RoomKerb', [X, Y], Z), Object.assign({ cls: 'keep', now: [] }, o)); };
    h.boxes = function (L, o) { return part(L.slice().sort(function (a, b) { return a[0] - a[1] - b[0] + b[1]; }).map(function (q) { return one('SmallBox', h.at(q[0], q[1]), Z); }).join(''), Object.assign({ cls: 'keep', now: [] }, o)); };
    // a person at 0 0; the place comes from go
    h.fig = function (id, f, o, more) { return part('<g id="' + id + '"><g class="obj">' + k.draw('Figure', 0, 0, Z * .98, f) + (more || '') + '</g></g>', Object.assign({ cls: 'keep', now: [] }, o)); };
    h.load = function () { return k.draw('SmallBox', -23 * Z, -37 * Z, Z * .84, { flat: 1 }) + k.draw('SmallBox', -23 * Z, -37 * Z - 17 * .84 * Z, Z * .84, { flat: 1 }); };
    // the name of a person, with a thin line: 0 above the head, 1 below the feet
    h.tag = function (s1, below) { var w = k.tw2(s1, 21, 650) + 24, y = below ? 24 : -93 * Z - 44; return '<path class="own" d="M0,' + (below ? 5 : -93 * Z - 2) + ' V' + (below ? y : y + 32) + '" stroke="#4A5E85" stroke-width="2"/><rect class="own" x="' + -w / 2 + '" y="' + y + '" width="' + w + '" height="32" rx="9" fill="#fff" stroke="#8FA3C4" stroke-width="1.600"/>' + k.text(0, y + 23, s1, { a: 'middle', s: 'font-size:21px;font-weight:650' }); };
    h.sign = function (v, s, o, kind) { var a = h.at(-U, v, H + 20); return t.cell(a[0] - 66, a[1] - 18, 132, 36, s, t.now0(o), kind || '', { nf: 1, s: 'font-size:21px;font-weight:650;fill:' + t.C[kind || ''][2] }); };
    return h;
  };
  // the photo from above: 190 x h
  t.planG = function (x, y, w, n, o) {
    o = o || {}; var rw = (w - 30) / 2, rh = rw * .74, s = '<rect class="own" x="' + (x + 4) + '" y="' + (y + 5) + '" width="' + w + '" height="' + (rh + 92) + '" rx="6" fill="#1B2B4D" fill-opacity=".15"/><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + (rh + 92) + '" rx="6" fill="#fff" stroke="#8FA3C4" stroke-width="1.600"/>', q = rw / 4.6, g = (rw - 3 * q) / 4;
    var b = function (X, Y, bad) { return '<g class="own"><rect x="' + X.toFixed(1) + '" y="' + Y.toFixed(1) + '" width="' + q.toFixed(1) + '" height="' + q.toFixed(1) + '" rx="2.500" fill="' + (bad ? '#E3A08E' : '#E2CDAE') + '" stroke="' + (bad ? '#A03E28' : '#8F7857') + '" stroke-width="1.600"/><path d="M' + (X + q / 2).toFixed(1) + ',' + Y.toFixed(1) + ' v' + q.toFixed(1) + '" stroke="' + (bad ? '#F8DDD3' : '#F6ECDC') + '" stroke-width="3.400"/></g>'; };
    ['front', 'back'].forEach(function (nm, i) { var X = x + 10 + i * (rw + 10), Y = y + 10, c = i ? n.b : n.f, j; s += '<rect class="own" x="' + X + '" y="' + Y + '" width="' + rw + '" height="' + rh + '" fill="#F1E7D8" stroke="#93AB90" stroke-width="3"/>'; for (j = 0; j < c; j++) s += b(X + g + (j % 3) * (q + g), Y + 8 + Math.floor(j / 3) * (q + 7)); s += k.text(X + rw / 2, y + rh + 82, nm, { a: 'middle', s: 'font-size:21px;font-weight:650' }); });
    s += '<rect class="own" x="' + (x + 10) + '" y="' + (y + rh + 16) + '" width="' + (w - 20) + '" height="42" fill="#DDE4EA" stroke="#B4C0D6" stroke-width="1.400"/>';
    for (var j = 0; j < (n.c || 0); j++) s += b(x + w / 2 - q - 3 + j * (q + 6), y + rh + 37 - q / 2, 1);
    return s;
  };
  t.planH = function (w) { return (w - 30) / 2 * .74 + 92; };
  t.plan = function (x, y, w, n, o) { return part(t.hl(x, y, w, t.planH(w)) + t.planG(x, y, w, n), KP(t.now0(o))); };
})();
