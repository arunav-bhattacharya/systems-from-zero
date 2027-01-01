/* The place of the comparison (steps 6 and 7): the ticket counter of a small theatre with two cashiers and one paper between them. Drawn with the shapes of the shared store (PRO); the people are the people of the engine.
   K.TicketHall(x, y)      the room: a red curtain and two posters on the long wall
   K.TicketCounter(x, y)   the long counter with two small screens of glass, along v
   t.counter(X, Y, Z)      { room(o), desk(o), at(u, v, z), fig(id, who, o), A, B, M = the places of Anna, Ben and the paper }
   t.seats(x, y, n, o)     the seats of the hall from above, 50 of them; n are taken */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, r = P.r, part = k.part, KP = k.work.KP, U = 88, V = 150, H = 104;
  K.TicketHall = function (x, y) {
    var w = '', i; w += r(-66, 10, 132, 94, '#B2685F', { s: 1, rx: 2 }); for (i = 0; i < 11; i++) w += '<path d="M' + (-60 + i * 12) + ',20 V104" stroke="' + (i % 2 ? '#9A534C' : '#C98178') + '" stroke-width="3.200"/>';
    for (i = 0; i < 6; i++) w += '<path d="M' + (-66 + i * 22) + ',10 h22 v8 a11,9 0 0 1 -22,0 Z" fill="#C98178" stroke="#8A4740" stroke-width=".9"/>'; w += r(-70, 6, 140, 6, '#D9BE86', { s: 1, rx: 1 });
    [-112, 112].forEach(function (v) { w += r(v - 18, 22, 36, 48, '#F7F8FB', { s: 1, rx: 1 }) + '<circle cx="' + v + '" cy="40" r="9" fill="#8DA3C4"/><path d="M' + (v - 11) + ',56 h22 M' + (v - 11) + ',62 h14" stroke="#A9B8CF" stroke-width="2.600"/>'; });
    return P.room(x, y, U, V, H, T.blue, '', w, 0, { ground: 'wood' });
  };
  K.TicketCounter = function (x, y) {
    var s = box(x, y, -14, 12, -112, 112, 0, 32, { t: P.OAK.t, l: '#EEF1F6', r: '#C9D3E2' }) + box(x, y, -18, 16, -116, 116, 32, 36, P.OAK);
    return s;
  };
  t.counter = function (X, Y, Z) {
    var h = { X: X, Y: Y, Z: Z }; h.at = function (u, v, z) { var q = Q(0, 0, u, v, z || 0); return [X + Z * q[0], Y + Z * q[1]]; };
    var one = function (n, a, s, o) { return '<g class="obj">' + k.draw(n, a[0], a[1], s, o || {}) + '</g>'; };
    h.A = h.at(-46, -62); h.B = h.at(-46, 62); h.C = h.at(-58, 16); h.M = h.at(0, 0, 37); h.V1 = h.at(58, -96); h.V2 = h.at(52, 62);
    h.room = function (o) { return part(one('TicketHall', [X, Y], Z), Object.assign({ cls: 'keep' }, t.now0(o))); };
    h.desk = function (o) { return part(one('TicketCounter', [X, Y], Z), Object.assign({ cls: 'keep' }, t.now0(o))); };
    h.fig = function (a, f, o, more) { return part('<g transform="translate(' + a[0] + ' ' + a[1] + ')"><g class="obj">' + k.draw('Figure', 0, 0, Z * 1.02, f) + '</g>' + (more || '') + '</g>', Object.assign({ cls: 'keep' }, t.now0(o))); };
    // the name of a person over the head (dy: higher), no label on the head itself
    h.tag = function (a, s, o, dy) { var w = k.tw2(s, 21, 650) + 24; return t.cell(a[0] - w / 2, a[1] - 92 * Z - 40 - (dy || 0), w, 32, s, t.now0(o), '', { nf: 1, s: 'font-size:21px;font-weight:650' }); };
    // the paper: a sheet that lies on the counter. The group id moves
    h.sheetG = function () { var q = function (u, v) { var a = Q(0, 0, u, v, 0); return (a[0] * Z).toFixed(1) + ',' + (a[1] * Z).toFixed(1); }, d = ''; [-7, -1, 5].forEach(function (u) { d += 'M' + q(u, -10) + ' L' + q(u, 9) + ' '; }); return '<g class="own"><path d="M' + q(-12, -15) + ' L' + q(11, -15) + ' L' + q(11, 15) + ' L' + q(-12, 15) + ' Z" fill="#fff" stroke="#5B78AC" stroke-width="2" stroke-linejoin="round"/><path d="' + d + '" stroke="#8FA3C4" stroke-width="2.400" stroke-linecap="round"/></g>'; };
    h.paper = function (id, o) { return part('<g id="' + id + '">' + h.sheetG() + '</g>', Object.assign({ cls: 'keep' }, t.now0(o))); };
    // a thought over a head: a cloud with two small bubbles to it
    h.think = function (a, s, o, kind, side) { var c = t.C[kind || ''], w = 84, x = a[0] + (side || 1) * 26 * Z - (side < 0 ? w : 0), y = a[1] - 88 * Z - 32; return part(t.hl(x, y, w, 46) + '<g class="own"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="46" rx="22" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.800"/><circle cx="' + (x + (side < 0 ? w + 4 : -4)) + '" cy="' + (y + 46) + '" r="5.500" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.500"/></g>' + k.text(x + w / 2, y + 32, s, { a: 'middle', s: 'font-size:26px;font-weight:700;fill:' + c[2] }), Object.assign({ cls: 'keep' }, t.now0(o))); };
    return h;
  };
  t.seatsG = function (x, y, a, b) { var s = '', i; for (i = a; i < b[0]; i++) { var X = x + (i % 10) * 36, Y = y + Math.floor(i / 10) * 27, c = b[1]; s += '<path d="M' + X + ',' + (Y + 5) + ' a5,5 0 0 1 5,-5 h16 a5,5 0 0 1 5,5 v9 a5,5 0 0 1 -5,5 h-16 a5,5 0 0 1 -5,-5 Z" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="1.400"/>'; } return '<g class="own">' + s + '</g>'; };
})();
