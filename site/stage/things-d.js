/* ---- JVM Workbench · more things for the lesson stage: the stories of pat and cap2 to cap5 ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism, cyl = D.cyl;
  var INK = '#211e1b', SHADOW = '#6b5236';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var PAPER = { top: '#fdfaf5', side: '#e7ddd0' }, WOOD = { top: '#ecd2a6', side: '#d6ab72' }, DARK = { top: '#3d3947', side: '#2b2833' };
  var PEN = '#b79ce6';   // the colour of the pen, and of the packet "mine": the thing that moves is the pen
  // the left face (front, along U) of a prism at (x, y): local (a along U, z down from the top edge)
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  // the green floor mark of an active thing, the same as in library.js (the page gives it the accent)
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // a text that stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + INK + fit + '">' + esc(t) + '</text>';
  }

  /* ---- short ways to draw: each thing below is drawn from the middle of its floor (x, F) ----
     made(cls, geo, H, hu, hv, a, up, draw): the function of a thing, and its outline in G. H: the height of (x, y) over the floor.
     up: how far the drawing goes over (x, y), so that a name above the thing does not touch it. */
  function made(cls, geo, H, hu, hv, a, up, draw) {
    var b = Math.max(a, 2 * up - 2);
    G[geo] = function (x, y) { return { x: x, y: y, a: b, t: H - (b - a) / 2, parts: [{ hu: hu, hv: hv, t: H }] }; };
    return function (o) { o = o || {}; var F = o.y + H; return wrapG('ido-' + cls, (o.highlight ? ring(o.x, F, hu + 8, hv + 8) : '') + draw(o, o.x, F), o); };
  }
  // a box on the floor (or z px over it), its middle at (u, v); `g` is drawn on its front face (a along U, z down from the top edge)
  function bx(x, F, u, v, z, hu, hv, h, mat, g, sw) { var c = Q(x, F, u, v, z + h); return prism(c[0], c[1], hu, hv, h, mat, { shadow: z === 0, sdy: 3, sw: sw || 1.4 }) + (g ? '<g transform="' + onLeft(c[0], c[1], hv) + '">' + g + '</g>' : ''); }
  function rect(a, b, w, h, fill, r, sw) { return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 0) + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (sw || 1.2) + '"' + NS + '/>'; }
  function line(d, w, c, op) { return '<path d="' + d + '" fill="none" stroke="' + (c || INK) + '" stroke-width="' + (w || 1.4) + '"' + (op ? ' stroke-opacity="' + op + '"' : '') + ' stroke-linecap="round" stroke-linejoin="round"/>'; }
  function shape(d, fill, w) { return '<path d="' + d + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (w || 1.3) + '" stroke-linejoin="round"/>'; }
  function dot(c, r, fill, w) { return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="' + r + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (w || 1.2) + '"/>'; }
  function sized(c, k, s) { return '<g transform="translate(' + P(c) + ') scale(' + k + ') translate(' + P([-c[0], -c[1]]) + ')">' + s + '</g>'; }
  // a person whose feet are at (u, v); w: the options of Person
  function who(x, F, u, v, w, k) { var c = Q(x, F, u, v); return sized(c, k || .9, D.Person(Object.assign({ x: c[0], y: c[1] - 40, hold: 'none' }, w))); }
  function look(o, d) { var r = Object.assign({}, d); ['shirt', 'skin', 'hair', 'bun', 'glasses', 'face', 'sad'].forEach(function (k) { if (o[k] != null) r[k] = o[k]; }); return r; }
  var WALL = { top: '#f6ead6', side: '#dcc7a4' }, STONE = { top: '#dcd9d3', side: '#b3aea5' }, GREY = { top: '#e6e9ef', side: '#b9c0ca' }, GREENM = { top: '#8fc07a', side: '#5d9150' }, REDM = { top: '#f0796d', side: '#b84a40' }, BROWN = { top: '#b07a45', side: '#8a5a34' }, GOLD = { top: '#ffd45e', side: '#d39a2b' }, STEEL = { top: '#b9c8da', side: '#7f93ab' }, BLUEM = { top: '#a9c9ea', side: '#5d8fc7' };

  // PieCounter: a counter with three pies and a person behind it. In this course: a thread that needs the one price list.
  // o: pies (0 to 3, default 3), the options of Person, highlight, enter, dim. Its front is along U; floor at y + 30. Outline G.pieCounter(x, y).
  var PieCounter = made('piecounter', 'pieCounter', 30, 36, 17, 48, 42, function (o, x, F) {
    var s = who(x, F, 2, 25, look(o, { shirt: 'green', face: 'left' })), i, c, k = o.pies == null ? 3 : o.pies;
    s += bx(x, F, 0, 0, 0, 36, 15, 28, WOOD, rect(-32, 6, 64, 18, '#fff3d6', 2) + line('M-11,6 v18 M11,6 v18', 1));
    for (i = 0; i < k; i++) { c = Q(x, F, -22 + i * 22, 0, 35); s += cyl(c[0], c[1], 10.5, 6, { top: '#e8b36a', side: '#b7bec9', round: '#cfd5de' }, { sw: 1.2 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="7.6" ry="3.7" fill="' + ['#c0392b', '#ffd45e', '#8e5bb0'][i] + '" stroke="' + INK + '" stroke-width=".9"/>' + line('M' + P([c[0] - 6, c[1] - 1.6]) + ' l9,4.6 M' + P([c[0] - 1.5, c[1] - 3.4]) + ' l8,4.2 M' + P([c[0] + 5.6, c[1] - 2]) + ' l-9,4.4 M' + P([c[0] + 1, c[1] - 3.6]) + ' l-8,4', 1.5, '#f0c98a'); }
    return s;
  });
  // ListRoom: a small room with one door, where one list hangs. In this course: a class that the JVM initializes one time, and its static field.
  // o: open (the door), list (default false: the wall is empty), lock (a padlock on the door), highlight, enter, dim. Floor at y + 60. Outline G.listRoom(x, y).
  var ListRoom = made('listroom', 'listRoom', 60, 30, 20, 40, 32, function (o, x, F) {
    var g = rect(-27, 5, 25, 33, '#4a4754', 1);
    if (o.list) g += rect(-24.5, 8, 20, 27, '#fffdf7', 1) + line('M-21,14 h13 M-21,19 h13 M-21,24 h9 M-21,29 h12', 1.4, INK, .6);
    g += rect(2, 8, 22, 52, o.open ? '#3d3947' : '#5d9150', 1) + (o.open ? rect(17, 8, 7, 52, '#8fc07a', 1) : line('M19,36 v4', 2.2));
    if (o.lock) g += rect(7, 33, 12, 10, '#ffd45e', 1.5) + line('M9.5,33 v-3 a3.5,3.5 0 0 1 7,0 v3', 1.8);
    return bx(x, F, 0, 0, 0, 30, 18, 60, WALL, g) + bx(x, F, 0, 0, 60, 33, 21, 5, REDM);
  });

  // a padlock, drawn upright: c is the middle of its lower edge
  function padlock(c, k, m, paper, open) {
    var x = c[0], y = c[1], s = line('M' + P([x - 7, y - 18]) + ' v-7 a7,7 0 0 1 14,0 v' + (open ? 0 : 7), 6.4) + line('M' + P([x - 7, y - 18]) + ' v-7 a7,7 0 0 1 14,0 v' + (open ? 0 : 7), 3.4, paper ? '#fff' : '#dfe5ec');
    s += shape('M' + P([x - 13, y - 19]) + ' h26 v19 h-26 Z', m, 1.5) + (paper ? line('M' + P([x - 9, y - 14]) + ' h18 M' + P([x - 9, y - 5]) + ' h18', 1, INK, .35) : '') + dot([x, y - 11], 2.6, INK, .5) + line('M' + P([x, y - 11]) + ' v5', 2.2);
    return sized(c, k, s);
  }
  function keyAt(c, m) { return line('M' + P([c[0], c[1]]) + ' l17,8.5 m-5,-2.5 v6 m4,-3.8 v5', 4.6) + line('M' + P([c[0], c[1]]) + ' l17,8.5 m-5,-2.5 v6 m4,-3.8 v5', 2.2, m) + dot([c[0] - 3, c[1] - 1.5], 6, m, 1.3) + dot([c[0] - 3, c[1] - 1.5], 2, '#fffdf7', 1); }
  // LockBench: a locksmith behind a bench with a vice and keys. In this course: the factory, which picks the class.
  // o: lock ('steel' | 'paper' | 'none'), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.lockBench(x, y).
  var LockBench = made('lockbench', 'lockBench', 30, 34, 17, 46, 42, function (o, x, F) {
    var s = who(x, F, 3, 25, look(o, { shirt: 'orange', face: 'left' }));
    s += bx(x, F, 0, 0, 0, 34, 15, 28, BROWN, rect(-28, 7, 24, 14, '#d99a5b', 1.5) + rect(4, 7, 24, 14, '#d99a5b', 1.5) + dot([-16, 14], 1.6, INK) + dot([16, 14], 1.6, INK));
    if (o.lock !== 'none') s += padlock(Q(x, F, -17, -1, 28), .95, o.lock === 'paper' ? '#fff3d6' : '#8fa6c0', o.lock === 'paper');
    s += keyAt(Q(x, F, 9, 1, 30), '#ffd45e');
    return s;
  });
  // BigLock: a lock on a stand with its key. In this course: two objects of one set that must match (a booker and a tracker).
  // o: m (the colour of the lock), k (the colour of the key; none: no key), paper (true: a toy lock), open, highlight, enter, dim. Floor at y + 22. Outline G.bigLock(x, y).
  var BigLock = made('biglock', 'bigLock', 22, 26, 16, 36, 38, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 26, 15, 18, 'slab');
    s += padlock(Q(x, F, -7, 2, 17), 1.2, o.m || '#8fa6c0', o.paper, o.open);
    if (o.k) s += keyAt(Q(x, F, 7, -5, 19), o.k);
    return s;
  });

  // TickForm: a large paper form on a stand with a row of boxes to tick. In this course: the arguments of a call.
  // o: ticks (a list of 1 and 0, seven at most), names (true: each box has its own word), stamp (true: the check is done), bad, note (6 characters at most), highlight, enter, dim.
  // Floor at y + 56. Outline G.tickForm(x, y).
  var TickForm = made('tickform', 'tickForm', 56, 27, 10, 36, 16, function (o, x, F) {
    var t = o.ticks || [0, 0, 0, 0, 0, 0, 0], g = rect(-25, 3, 50, 46, '#fffdf7', 1.5), i;
    for (i = 0; i < t.length; i++) { var a = -21 + (i % 4) * 11, b = 9 + Math.floor(i / 4) * 17; g += rect(a, b, 8, 8, t[i] ? (o.bad ? '#f8c9c2' : '#cfeab8') : '#fff', 1, 1) + (t[i] ? line('M' + n(a + 1.6) + ',' + n(b + 4.2) + ' l2,2.4 l3.6,-5', 1.7, o.bad ? '#b84a40' : '#2f6b2a') : '') + (o.names ? line('M' + n(a) + ',' + n(b + 11.5) + ' h8', 2, '#5d8fc7') : ''); }
    if (o.note) g += txt(0, 47, o.note, 12.6, { max: 46, weight: 800 });
    if (o.stamp) g += '<circle cx="15" cy="33" r="8" fill="none" stroke="#b84a40" stroke-width="2.4"/>' + line('M11,33 l3,3.4 l5.4,-6.8', 2.2, '#b84a40');
    return bx(x, F, 0, 0, 0, 20, 9, 4, 'slab') + bx(x, F, 0, 0, 4, 27, 2.5, 52, WOOD, g);
  });
  // CopyMachine: a photocopier with a sheet on its tray. In this course: copy(), which makes an object from an object.
  // o: sheets (0 to 3 copies on the tray, default 1), highlight, enter, dim. Floor at y + 42. Outline G.copyMachine(x, y).
  var CopyMachine = made('copymachine', 'copyMachine', 42, 29, 19, 42, 28, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 27, 18, 34, GREY, rect(-22, 15, 44, 14, '#cdd4de', 1.5) + line('M-8,22 h16', 2)), i, m = o.sheets == null ? 1 : o.sheets, c;
    s += bx(x, F, -3, 3, 34, 24, 14, 8, { top: '#7f93ab', side: '#5d6f86' });
    c = Q(x, F, 18, -13, 35); s += shape('M' + P([c[0] - 8, c[1] - 2]) + ' l12,6 l6,-3 l-12,-6 Z', '#fffdf7', 1) + dot([c[0] - 1, c[1]], 1.8, '#5fae72', .9);
    for (i = 0; i < m; i++) { c = Q(x, F, 34, -2, 18 + i * 3); s += shape(poly([Q(c[0], c[1], -10, -9), Q(c[0], c[1], -10, 9), Q(c[0], c[1], 10, 9), Q(c[0], c[1], 10, -9)]), '#fffdf7', 1.1); }
    return s;
  });
  // StampDesk: a person at a desk with a large stamp. In this course: the code that checks, through which each object must go.
  // o: down (the stamp is on the paper), paper (default true), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.stampDesk(x, y).
  var StampDesk = made('stampdesk', 'stampDesk', 30, 34, 17, 46, 42, function (o, x, F) {
    var s = who(x, F, 3, 25, look(o, { shirt: 'purple', face: 'left' })), c;
    s += bx(x, F, 0, 0, 0, 34, 15, 28, WOOD, rect(-28, 7, 56, 15, '#f6e2bd', 1.5));
    if (o.paper !== false) s += shape(poly([Q(x, F, -27, -9, 28.6), Q(x, F, -27, 9, 28.6), Q(x, F, 0, 9, 28.6), Q(x, F, 0, -9, 28.6)]), '#fffdf7', 1.1);
    c = Q(x, F, o.down ? -13 : 17, 0, o.down ? 29 : 28); s += bx(c[0], c[1], 0, 0, 0.1, 7, 5, 5, REDM, '', 1.2) + line('M' + P([c[0], c[1] - 6]) + ' v-9', 5.4) + line('M' + P([c[0], c[1] - 6]) + ' v-9', 3, '#c98a2e') + dot([c[0], c[1] - 18], 4.6, '#d99a5b');
    return s;
  });

  // Tent: a tent with a small light. In this course: the code that calls, and knows no outside program.
  // o: rip (true: a hole in it), m (its colour), highlight, enter, dim. Floor at y + 36. Outline G.tent(x, y).
  var Tent = made('tent', 'tent', 36, 34, 22, 44, 27, function (o, x, F) {
    var q = function (u, v, z) { return Q(x, F, u, v, z); }, m = o.m || '#f9c697', e = o.m2 || '#e39a5c', s = '<path d="' + poly([q(-34, -22), q(-34, 22), q(34, 22), q(34, -22)]) + '" transform="translate(0 3)" fill="' + SHADOW + '" opacity=".2"/>';
    s += shape(poly([q(-32, 20), q(32, 20), q(32, 0, 46), q(-32, 0, 46)]), e) + shape(poly([q(32, -20), q(32, 20), q(32, 0, 46)]), '#4a4754') + shape(poly([q(32, -20), q(32, -6), q(32, 0, 46)]), m) + shape(poly([q(32, 20), q(32, 8), q(32, 0, 46)]), m);
    s += shape(poly([q(-32, -20), q(32, -20), q(32, 0, 46), q(-32, 0, 46)]), m, 1.5);
    if (o.rip) s += shape('M' + P(q(-12, -12, 18)) + ' l7,-9 l4,6 l7,-3 l-5,11 l-8,4 Z', '#4a4754', 1.2);
    s += line('M' + P(q(-32, -20)) + ' l-9,2 M' + P(q(32, -20)) + ' l1,8', 1.4);
    return s;
  });
  // CampHut: the reception of a campsite: a hut with a window, a person and a bell. In this course: the facade, one call for a job with steps.
  // o: the options of Person, sign (8 characters at most), highlight, enter, dim. Floor at y + 74. Outline G.campHut(x, y).
  var CampHut = made('camphut', 'campHut', 74, 33, 20, 44, 34, function (o, x, F) {
    var s = bx(x, F, 0, 14, 0, 31, 4, 70, WALL), c;
    s += who(x, F, 0, 1, look(o, { shirt: 'blue', face: 'left' }), .92);
    s += bx(x, F, 0, -13, 0, 31, 5, 25, GREENM, rect(-26, 5, 52, 15, '#fffdf7', 2) + txt(0, 17, o.sign || 'camp', 12.6, { max: 48, weight: 800 }));
    c = Q(x, F, 20, -13, 25); s += shape('M' + P([c[0] - 6, c[1]]) + ' a6,6 0 0 1 12,0 Z', '#ffd45e', 1.2) + dot([c[0], c[1] - 7], 1.5, '#d39a2b', 1);
    [-29, 29].forEach(function (u) { c = Q(x, F, u, -13, 25); s += line('M' + P(c) + ' v-46', 4.2) + line('M' + P(c) + ' v-46', 2, '#d6ab72'); });
    return s + bx(x, F, 0, -1, 70, 36, 20, 5, REDM);
  });
  // Interpreter: a person with a green and a blue speech bubble. In this course: the adapter, which translates a request, an answer and an error.
  // o: says ('ok' | 'no'; none: two plain bubbles), m (the colour of the bubble of the other language), the options of Person, highlight, enter, dim. Floor at y + 40. Outline G.interpreter(x, y).
  var Interpreter = made('interpreter', 'interpreter', 40, 22, 22, 30, 29, function (o, x, F) {
    var s = who(x, F, 0, 0, look(o, { shirt: 'yellow', face: 'right' }), 1), b = function (cx, cy, k, fill, t) { return shape('M' + P([cx - 13, cy - 9]) + ' h26 v17 ' + (k < 0 ? 'h-3 l1,7 l-7,-7 h-17' : 'h-17 l-7,7 l1,-7 h-3') + ' Z', fill, 1.3) + t; };
    var bar = function (cx, cy) { return line('M' + P([cx - 8, cy - 3]) + ' h16 M' + P([cx - 8, cy + 3]) + ' h10', 2); };
    var m = o.says === 'ok' ? function (cx, cy) { return line('M' + P([cx - 6, cy]) + ' l4.5,4.5 l8,-9', 2.8, '#2f6b2a'); } : o.says === 'no' ? function (cx, cy) { return line('M' + P([cx - 5, cy - 4.6]) + ' l10,9.4 m0,-9.4 l-10,9.4', 2.8, '#b84a40'); } : bar;
    return s + b(x - 29, F - 58, -1, '#e2f2d7', m(x - 29, F - 58)) + b(x + 29, F - 58, 1, o.m || '#cde0f5', o.says ? m(x + 29, F - 58) : bar(x + 29, F - 58));
  });
  // LunchTable: a table with lunch boxes. In this course: the stock that a facade reserves and gives back.
  // o: boxes (0 to 4, default 3), held (true: one box has a name card), highlight, enter, dim. Floor at y + 26. Outline G.lunchTable(x, y).
  var LunchTable = made('lunchtable', 'lunchTable', 26, 34, 19, 46, 32, function (o, x, F) {
    var s = '', i, k = o.boxes == null ? 3 : o.boxes, c;
    [[-29, 14], [-29, -14], [29, 14], [29, -14]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.4, 2.4, 20, WOOD, '', 1.1); });
    s += bx(x, F, 0, 0, 20, 34, 18, 4, { top: '#fffdf9', side: '#d8cfc2' });
    [[-17, 8], [13, 8], [-17, -8], [13, -8]].forEach(function (q, i) { if (i >= k) return; s += bx(x, F, q[0], q[1], 24, 9, 5.5, 9, i % 2 ? GREENM : { top: '#f9c697', side: '#d98a4b' }, line('M-9,3 h18', 1, '#fff')); c = Q(x, F, q[0], q[1], 33); s += line('M' + P([c[0] - 4, c[1] + 1]) + ' q4,-9 8,-2', 2); if (o.held && i === k - 1) s += shape('M' + P([c[0] - 8, c[1] - 24]) + ' h18 v13 h-18 Z', '#fffdf7', 1.2) + line('M' + P([c[0] - 4, c[1] - 18]) + ' h10', 2, '#5d8fc7') + line('M' + P([c[0] + 1, c[1] - 11]) + ' v10', 1.4); });
    return s;
  });

  // CastleGate: a gate tower with a guard and a toll sign. In this course: a decorator, one layer with one rule around the object in it.
  // o: sign (6 characters at most), m (the colour of its flag), guard (default true), the options of Person, highlight, enter, dim. Floor at y + 66. Outline G.castleGate(x, y).
  var CastleGate = made('castlegate', 'castleGate', 66, 30, 15, 40, 33, function (o, x, F) {
    var g = '<path d="M-11,66 v-22 a11,11 0 0 1 22,0 v22 Z" fill="#4a4754" stroke="' + INK + '" stroke-width="1.3"/>' + rect(-25, 12, 50, 16, '#fffdf7', 1.5) + (o.sign ? txt(0, 25, o.sign, 12.6, { max: 47, weight: 800 }) : line('M-17,20 h34', 2, INK, .4));
    var s = bx(x, F, 0, 0, 0, 30, 13, 66, STONE, g), c;
    [-24, -8, 8, 24].forEach(function (u) { s += bx(x, F, u, 0, 66, 4.6, 13, 7, STONE, '', 1.2); });
    c = Q(x, F, 24, 6, 73); s += line('M' + P(c) + ' v-26', 2.4) + shape('M' + P([c[0], c[1] - 26]) + ' l15,4.5 l-15,5 Z', o.m || '#f0796d', 1.2);
    if (o.guard !== false) s += who(x, F, 33, -13, look(o, { shirt: 'purple', face: 'left' }), .8);
    return s;
  });
  // Castle: a small castle or an old town hall with three towers. In this course: the real object behind the layers, or behind the proxy.
  // o: open (the door), busy (true: a red flag), highlight, enter, dim. Floor at y + 50. Outline G.castle(x, y).
  var Castle = made('castle', 'castle', 50, 34, 24, 46, 54, function (o, x, F) {
    var s = '', tower = function (u, v, h, roof) { var c = Q(x, F, u, v, h); return cyl(c[0], c[1], 11, h, { top: '#dcd9d3', side: '#b3aea5', round: '#c9c5bd' }, { sw: 1.4 }) + shape('M' + P([c[0] - 13, c[1] + 1]) + ' L' + P([c[0], c[1] - 24]) + ' L' + P([c[0] + 13, c[1] + 1]) + ' A13,6 0 0 1 ' + P([c[0] - 13, c[1] + 1]) + ' Z', roof, 1.4) + rect(c[0] - 2.5, c[1] + 14, 5, 9, '#4a4754', 2, 1); };
    s += tower(-24, 18, 58, '#8fa6c0') + tower(26, 18, 62, '#8fa6c0');
    s += bx(x, F, 0, 0, 0, 30, 18, 42, STONE, '<path d="M-9,42 v-15 a9,9 0 0 1 18,0 v15 Z" fill="' + (o.open ? '#ffe9a8' : '#8a5a34') + '" stroke="' + INK + '" stroke-width="1.3"/>' + rect(-23, 13, 7, 10, '#4a4754', 3) + rect(16, 13, 7, 10, '#4a4754', 3));
    [-26, -13, 0, 13, 26].forEach(function (u) { s += bx(x, F, u, -14, 42, 3.8, 4, 6, STONE, '', 1.1); });
    s += tower(-30, -18, 50, '#f0796d'); var c = Q(x, F, 0, 0, 42); s += line('M' + P(c) + ' v-32', 2.4) + shape('M' + P([c[0], c[1] - 32]) + ' l17,5 l-17,5.5 Z', o.busy ? '#e5534b' : '#ffd45e', 1.2);
    return s;
  });
  // FarmCart: a farmer with a cart. In this course: a call that goes through the layers, with its value.
  // o: load (0 to 3 sacks, default 2), the options of Person, highlight, enter, dim. Floor at y + 34. Outline G.farmCart(x, y).
  var FarmCart = made('farmcart', 'farmCart', 34, 36, 16, 46, 36, function (o, x, F) {
    var s = who(x, F, 27, 3, look(o, { shirt: 'orange', face: 'right' }), .95), i, c, k = o.load == null ? 2 : o.load;
    c = Q(x, F, -12, 14, 10); s += dot(c, 9, '#8a5a34', 1.6);
    s += bx(x, F, -11, 0, 12, 22, 12, 9, BROWN, line('M-20,4.5 h40', 1, INK, .5)) + line('M' + P(Q(x, F, 10, -6, 16)) + ' L' + P(Q(x, F, 25, -5, 22)), 3.4);
    for (i = 0; i < k; i++) { c = Q(x, F, [-23, -3, -13][i], [2, 1, 0][i], [21, 21, 34][i]); s += shape('M' + P([c[0] - 10, c[1]]) + ' q-3,-12 5,-15 l-2,-5 h12 l-2,5 q10,4 6,16 q-9,5 -19,-1 Z', '#e7cfa6', 1.3); }
    c = Q(x, F, -12, -13, 9); s += dot(c, 9, '#b07a45', 1.8) + dot(c, 2.4, '#ffd45e', 1) + line('M' + P([c[0] - 8, c[1]]) + ' h16 M' + P([c[0], c[1] - 8]) + ' v16', 1, INK, .6);
    return s;
  });

  // Hamper: an open picnic hamper with bread, jam and a small box. In this course: a composite, a box that asks its contents, and a flyweight that many orders share.
  // o: small (default true: the small box), champagne (true: a bottle in it), closed (the lid, with tape), card (6 characters at most: a name card on it), highlight, enter, dim.
  // Floor at y + 28. Outline G.hamper(x, y).
  var Hamper = made('hamper', 'hamper', 28, 34, 22, 48, 56, function (o, x, F) {
    var g = line('M-33,9 h66 M-33,17 h66 M-22,1 v26 M-11,1 v26 M0,1 v26 M11,1 v26 M22,1 v26', 1.1, INK, .3), s = '', c, W = { top: '#d9a866', side: '#c08a48' };
    if (o.card) g += rect(-25, 5, 50, 17, '#fffdf7', 2) + txt(0, 18, o.card, 12.6, { max: 46, weight: 800 });
    if (!o.closed) { c = Q(x, F, 0, 21, 26); s += shape(poly([Q(x, F, -34, 22, 26), Q(x, F, 34, 22, 26), Q(x, F, 34, 27, 52), Q(x, F, -34, 27, 52)]), '#e3b877', 1.5) + line('M' + P(Q(x, F, -32, 24, 34)) + ' L' + P(Q(x, F, 32, 24, 34)) + ' M' + P(Q(x, F, -32, 25.5, 43)) + ' L' + P(Q(x, F, 32, 25.5, 43)), 1.1, INK, .35); }
    s += bx(x, F, 0, 0, 0, 34, 22, 28, W, g, 1.6);
    if (o.closed) { s += bx(x, F, 0, 0, 28, 35, 23, 5, { top: '#e3b877', side: '#c08a48' }) + shape(poly([Q(x, F, -6, -23, 33), Q(x, F, -6, 23, 33), Q(x, F, 6, 23, 33), Q(x, F, 6, -23, 33)]), '#bfe0ee', 1.1); return s; }
    s += shape(poly([Q(x, F, -30, -18, 28), Q(x, F, -30, 18, 28), Q(x, F, 30, 18, 28), Q(x, F, 30, -18, 28)]), '#f3c0cc', 1.2);
    c = Q(x, F, -18, 6, 32); s += shape('M' + P([c[0] - 13, c[1] + 2]) + ' q0,-13 13,-13 q14,1 13,12 q-12,7 -26,1 Z', '#e0a862', 1.4) + line('M' + P([c[0] - 5, c[1] - 7]) + ' l3,5 M' + P([c[0] + 3, c[1] - 8]) + ' l3,5', 1.6, '#a5713f');
    if (o.small !== false) { s += bx(x, F, 16, 6, 26, 12, 8, 12, { top: '#e3b877', side: '#c08a48' }, line('M-12,6 h24', 1, INK, .4)); c = Q(x, F, 16, 6, 38); s += o.champagne ? '' : bx(x, F, 16, 6, 36, 5, 4, 7, GREENM, '', 1.1); }
    if (o.champagne) { c = Q(x, F, 16, 6, 38); s += shape('M' + P([c[0] - 5.5, c[1] + 2]) + ' v-17 q0,-5 3,-8 v-8 h5 v8 q3,3 3,8 v17 q-5,3 -11,0 Z', '#3f8f68', 1.3) + rect(c[0] - 3, c[1] - 33, 6, 8, '#ffd45e', 1, 1.1) + rect(c[0] - 5, c[1] - 12, 10, 8, '#fffdf7', .5, 1); }
    c = Q(x, F, -3, -9, 40); s += cyl(c[0], c[1], 7, 12, { top: '#fffdf7', side: '#c0392b', round: '#e5736a' }, { sw: 1.2 });
    return s;
  });
  // TagDrawer: a cabinet with ready number tags. In this course: the pool of a flyweight, such as the cache of Integer.
  // o: tags (a list of two texts of 3 characters at most on the two tags in front), open (a drawer is open), highlight, enter, dim. Floor at y + 50. Outline G.tagDrawer(x, y).
  var TagDrawer = made('tagdrawer', 'tagDrawer', 50, 28, 17, 38, 36, function (o, x, F) {
    var g = '', i, j, c, s;
    for (i = 0; i < 3; i++) for (j = 0; j < 2; j++) g += rect(-25 + j * 25.5, 4 + i * 15, 24, 13, '#cfe6b8', 1.5) + dot([-13 + j * 25.5, 11 + i * 15], 1.7, INK, .5);
    s = bx(x, F, 0, 0, 0, 28, 16, 50, GREENM, g, 1.5);
    if (o.open) s += bx(x, F, -12.5, -21, 29, 12, 6, 12, { top: '#4a4754', side: '#b7d99b' }, dot([0, 6], 1.8, INK, .5));
    (o.tags || []).forEach(function (t, i) { c = Q(x, F, -11 + i * 27, i * 2, 50); s += line('M' + P([c[0], c[1] - 2]) + ' v-8', 2) + shape('M' + P([c[0] - 14, c[1] - 27]) + ' h28 v17 h-28 Z', '#ffe08a', 1.3) + txt(c[0], c[1] - 14, t, 12.6, { max: 25, weight: 800 }); });
    return s;
  });

  // PostCounter: a post counter with scales, a parcel and a person. In this course: the context, the code that stays the same and asks a strategy.
  // o: parcel (default true), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.postCounter(x, y).
  var PostCounter = made('postcounter', 'postCounter', 30, 36, 17, 48, 42, function (o, x, F) {
    var s = who(x, F, 5, 25, look(o, { shirt: 'blue', face: 'left' })), c;
    s += bx(x, F, 0, 0, 0, 36, 15, 28, { top: '#ffe08a', side: '#d39a2b' }, rect(-31, 6, 62, 17, '#fff3d6', 2) + shape('M-9,9.5 h18 v10 h-18 Z', '#fffdf7', 1.1) + line('M-9,9.5 l9,6 l9,-6', 1.2));
    c = Q(x, F, -17, 0, 28); s += bx(x, F, -17, 0, 28, 12, 9, 4, GREY, '', 1.2);
    if (o.parcel !== false) s += bx(x, F, -17, 0, 32, 9, 7, 13, { top: '#d9a866', side: '#b0803f' }, line('M0,0 v13', 2.4, '#f0796d'), 1.3);
    c = Q(x, F, 20, -3, 28); s += shape('M' + P([c[0] - 9, c[1] + 2]) + ' v-15 l16,8 v15 Z', '#fffdf7', 1.2) + line('M' + P([c[0] - 1, c[1] - 1]) + ' l4,-4', 1.8, '#e5534b');
    return s;
  });
  // Drone: a drone with a parcel, over its landing mat. In this course: a new constant of an enum, a case with no price.
  // o: mark (true: a question mark), load (default true), highlight, enter, dim. Floor at y + 34. Outline G.drone(x, y).
  var Drone = made('drone', 'drone', 34, 28, 22, 40, 40, function (o, x, F) {
    var s = shape(poly([Q(x, F, -26, -20), Q(x, F, -26, 20), Q(x, F, 26, 20), Q(x, F, 26, -20)]), '#e7ddf5', 1.3), c = Q(x, F, 0, 0, 34), q;
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="18" ry="8" fill="' + SHADOW + '" opacity=".25"/>';
    if (o.load !== false) s += line('M' + P([c[0] - 5, c[1] + 6]) + ' v8 M' + P([c[0] + 5, c[1] + 6]) + ' v8', 1.4) + bx(x, F, 0, 0, 7, 9, 7, 12, { top: '#d9a866', side: '#b0803f' }, line('M0,0 v12', 2.4, '#f0796d'), 1.3);
    [[-23, 15], [23, 15], [-23, -15], [23, -15]].forEach(function (a) { q = Q(x, F, a[0], a[1], 36); s += line('M' + P(c) + ' L' + P(q), 4.4) + line('M' + P(c) + ' L' + P(q), 2, '#b9c0ca') + line('M' + P(q) + ' v-6', 2.4) + '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] - 7) + '" rx="12" ry="3.6" fill="#cde0f5" fill-opacity=".85" stroke="' + INK + '" stroke-width="1.1"/>'; });
    s += bx(x, F, 0, 0, 31, 9, 8, 8, { top: '#fffdf9', side: '#b9c0ca' }, dot([0, 4], 2, '#e5534b', .8));
    if (o.mark) s += dot([c[0], c[1] - 26], 11, '#fde3df', 1.4) + txt(c[0], c[1] - 21, '?', 15, { weight: 800 });
    return s;
  });
  // StepCard: a large card with the steps of a job, and one blank. In this course: a template method with its hook.
  // o: blank (8 characters at most: the words in the blank), bad (true: the blank is red), done (0 to 3 ticks), highlight, enter, dim. Floor at y + 62. Outline G.stepCard(x, y).
  var StepCard = made('stepcard', 'stepCard', 62, 30, 10, 40, 19, function (o, x, F) {
    var g = rect(-28, 3, 56, 52, '#fffdf7', 2), k = o.done || 0;
    [[10, 0], [43, 2]].forEach(function (q) { g += rect(-24, q[0], 8, 8, q[1] < k ? '#cfeab8' : '#fff', 1, 1) + line('M-11,' + (q[0] + 4) + ' h32', 2.6, '#5d8fc7') + (q[1] < k ? line('M-22.4,' + (q[0] + 4) + ' l2,2.4 l3.6,-5', 1.7, '#2f6b2a') : ''); });
    g += rect(-25, 22, 50, 17, o.bad ? '#f8c9c2' : o.blank ? '#fff3d6' : '#fff', 2) + (o.blank ? txt(0, 35, o.blank, 12.6, { max: 46, weight: 800 }) : line('M-19,30.5 h38', 1.4, INK, .4));
    return bx(x, F, 0, 0, 0, 22, 9, 4, 'slab') + bx(x, F, 0, 0, 4, 30, 2.5, 58, { top: '#8fc07a', side: '#5d9150' }, g);
  });

  // Windmill: a windmill. In this course: the order desk, the subject that rings one time.
  // o: lit (light in the window), highlight, enter, dim. Floor at y + 62. Outline G.windmill(x, y).
  var Windmill = made('windmill', 'windmill', 62, 26, 24, 40, 42, function (o, x, F) {
    var s = '<ellipse cx="' + n(x) + '" cy="' + n(F + 2) + '" rx="34" ry="16" fill="#c3e1b2" stroke="#8fc07a" stroke-width="1.4"/>', t = F - 62, c = [x - 3, t + 3], i;
    s += shape('M' + P([x - 23, F - 2]) + ' L' + P([x - 14, t]) + ' H' + n(x + 14) + ' L' + P([x + 23, F - 2]) + ' A23,10 0 0 1 ' + P([x - 23, F - 2]) + ' Z', '#f6ead6', 1.6) + shape('M' + P([x + 5, t]) + ' H' + n(x + 14) + ' L' + P([x + 23, F - 2]) + ' A23,10 0 0 1 ' + P([x + 8, F + 7]) + ' Z', '#dcc7a4', 0.01);
    s += shape('M' + P([x - 16, t + 2]) + ' Q' + P([x, t - 28]) + ' ' + P([x + 16, t + 2]) + ' A16,6 0 0 1 ' + P([x - 16, t + 2]) + ' Z', '#f0796d', 1.5) + shape('M' + P([x - 7, F + 7]) + ' v-18 a7,7 0 0 1 14,0 v18 Z', '#8a5a34', 1.3) + rect(x - 5, F - 41, 10, 10, o.lit ? '#ffd45e' : '#4a4754', 1.5);
    for (i = 0; i < 4; i++) s += '<g transform="translate(' + P(c) + ') rotate(' + (20 + i * 90) + ')"><path d="M0,0 V-38" stroke="' + INK + '" stroke-width="3"/><path d="M1,-9 h10 v-28 h-10 Z" fill="#fffdf7" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M1,-18 h10 M1,-27 h10" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/></g>';
    return s + dot(c, 3.6, '#c98a2e');
  });
  // SlipPin: a wooden block with a metal pin and the paper slips on it. In this course: the history of commands, or the outbox table.
  // o: slips (a list of texts of 8 characters at most, the top one last, 3 at most), bad (the index of a wrong slip), highlight, enter, dim. Floor at y + 24. Outline G.slipPin(x, y).
  var SlipPin = made('slippin', 'slipPin', 24, 22, 16, 34, 50, function (o, x, F) {
    var s = '', L = o.slips || [], c = Q(x, F, 0, 0, 7), y0 = c[1] - 4;
    s += bx(x, F, 0, 0, 0, 22, 16, 7, WOOD) + cyl(c[0], c[1] - 3, 11, 4, { top: '#5d6579', side: '#343b57', round: '#4a5268' }, { sw: 1.2 }) + line('M' + P([c[0], y0]) + ' v-58', 2.6) + dot([c[0], y0 - 58], 2.2, '#b9c0ca', 1);
    L.forEach(function (t, i) { var b = y0 - 4 - i * 19; s += '<g transform="rotate(' + [-2, 2.4, -1.5][i % 3] + ' ' + P([c[0], b]).replace(',', ' ') + ')">' + shape('M' + P([c[0] - 31, b - 17]) + ' h62 v17 h-62 Z', o.bad === i ? '#f8c9c2' : '#fffdf7', 1.2) + txt(c[0], b - 4, t, 12.6, { max: 57, weight: 700 }) + '</g>'; });
    return s;
  });

  // Teapot: a teapot on a small table. In this course: the thing that a request is about.
  // o: crack (true), wrap (true: it is in paper), n (1 or 2 teapots), m (its colour), gone (true: an empty table), highlight, enter, dim. Floor at y + 24. Outline G.teapot(x, y).
  var Teapot = made('teapot', 'teapot', 24, 28, 18, 40, 30, function (o, x, F) {
    var s = '', m = o.m || '#a9c9ea', pot = function (c) { var r = line('M' + P([c[0] + 11, c[1] - 14]) + ' q12,-3 10,7 q-2,7 -11,5', 5) + line('M' + P([c[0] + 11, c[1] - 14]) + ' q12,-3 10,7 q-2,7 -11,5', 2.4, m) + shape('M' + P([c[0] - 11, c[1] - 5]) + ' q-9,-1 -12,-13 l5,-1 q3,7 9,7 Z', m, 1.3) + shape('M' + P([c[0] - 13, c[1] - 9]) + ' q0,-13 13,-13 q13,0 13,13 q0,11 -8,12 h-10 q-8,-1 -8,-12 Z', m, 1.5) + shape('M' + P([c[0] - 8, c[1] - 20]) + ' q8,-6 16,0 q-8,4 -16,0 Z', '#fffdf7', 1.2) + dot([c[0], c[1] - 25], 2.4, '#ffd45e', 1.1); if (o.crack) r += line('M' + P([c[0] - 3, c[1] - 19]) + ' l5,5 l-5,4 l4,5', 2, '#b84a40'); return r; };
    [[-23, 13], [-23, -13], [23, 13], [23, -13]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.2, 2.2, 20, WOOD, '', 1.1); });
    s += bx(x, F, 0, 0, 20, 28, 17, 4, WOOD);
    if (o.gone) return s;
    if (o.n === 2) return s + sized(Q(x, F, 14, 4, 26), .8, pot(Q(x, F, 14, 4, 26))) + sized(Q(x, F, -14, -3, 26), .8, pot(Q(x, F, -14, -3, 26)));
    return s + pot(Q(x, F, 0, -2, 26)) + (o.wrap ? line('M' + P([x - 12, F - 37]) + ' l24,0', 2.2, '#f0796d') : '');
  });
  // PlanBoard: a board with five columns and one card. In this course: the states of an order, and the transition function.
  // o: at (1 to 5: the column of the card), bad (true: the card is red), card (6 characters at most: a name under the columns), highlight, enter, dim. Floor at y + 60. Outline G.planBoard(x, y).
  var PlanBoard = made('planboard', 'planBoard', 60, 36, 10, 44, 22, function (o, x, F) {
    var g = rect(-33, 4, 66, 46, '#fffdf7', 1.5), i, C = ['#cde0f5', '#fff3d6', '#f9c697', '#cfeab8', '#e7ddf5'];
    for (i = 0; i < 5; i++) g += rect(-31 + i * 12.6, 6, 11.6, 7, C[i], 1, 1) + (i ? line('M' + n(-32 + i * 12.6) + ',15 v' + (o.card ? 17 : 33), 1, INK, .35) : '');
    if (o.at) g += rect(-30.4 + (o.at - 1) * 12.6, 17, 10.4, 13, o.bad ? '#e5534b' : '#ffd45e', 1.2, 1.3) + line('M' + n(-28 + (o.at - 1) * 12.6) + ',22 h5.6', 1.6);
    if (o.card) g += txt(0, 46, o.card, 12.6, { max: 60, weight: 800 });
    return bx(x, F, -24, 0, 0, 5, 9, 4, 'slab') + bx(x, F, 24, 0, 0, 5, 9, 4, 'slab') + bx(x, F, 0, 0, 4, 36, 2.5, 56, WOOD, g);
  });

  // PantryShelf: a shelf with bread, jam and milk. In this course: a structure with different kinds, or the state that a memento keeps.
  // o: bread, jam, milk, peas (true: the thing is there; default bread, jam and milk), sign (6 characters at most), highlight, enter, dim. Floor at y + 56. Outline G.pantryShelf(x, y).
  var PantryShelf = made('pantryshelf', 'pantryShelf', 56, 31, 12, 42, 40, function (o, x, F) {
    var g = rect(-28, 4, 56, 48, '#8a5a34', 1), on = function (k) { return o[k] == null ? k !== 'peas' : o[k]; };
    if (o.bread == null || o.bread) g += shape('M-25,25 q0,-12 10,-12 q11,0 10,12 Z', '#e0a862', 1.2) + line('M-18,16 l2,4 M-13,15.4 l2,4', 1.4, '#a5713f');
    if (on('jam')) g += rect(2, 13, 9, 12, '#e5736a', 1.5) + rect(1, 10, 11, 4, '#fffdf7', 1, 1) + rect(14, 13, 9, 12, '#e5736a', 1.5) + rect(13, 10, 11, 4, '#fffdf7', 1, 1);
    if (on('milk')) g += shape('M-24,48 v-14 l4,-5 h5 l4,5 v14 Z', '#fffdf7', 1.2) + rect(-23, 37, 11, 6, '#5d8fc7', 0, .8);
    if (on('peas')) g += rect(3, 33, 20, 15, '#bfe0ee', 1.5) + dot([9, 41], 2.4, '#79c05f', .8) + dot([14, 39], 2.4, '#79c05f', .8) + dot([17, 43], 2.4, '#79c05f', .8);
    g += line('M-28,26.5 h56 M-28,50 h56', 3.4, '#ecd2a6');
    var s = bx(x, F, 0, 0, 0, 31, 11, 56, WOOD, g, 1.5), c;
    if (o.sign) { c = Q(x, F, 0, 0, 56); s += line('M' + P(c) + ' v-9', 2.4) + shape('M' + P([c[0] - 27, c[1] - 26]) + ' h54 v17 h-54 Z', '#f9c697', 1.3) + txt(c[0], c[1] - 13, o.sign, 12.6, { max: 50, weight: 800 }); }
    return s;
  });

  // TreeYard: a yard with small fir trees. In this course: the stock that a job counts.
  // o: trees (0 to 9, default 9), sign (true: a red sign "a count is on"), highlight, enter, dim. Floor at y + 14. Outline G.treeYard(x, y).
  var TreeYard = made('treeyard', 'treeYard', 14, 38, 28, 54, 42, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 38, 28, 5, { top: '#d6e9c4', side: '#a5b98a' }), i, j, k = o.trees == null ? 9 : o.trees, c, m = 0;
    for (j = 2; j >= 0; j--) for (i = 0; i < 3; i++) { if (m++ >= k) continue; c = Q(x, F, -24 + i * 24, -17 + j * 17, 5); s += line('M' + P(c) + ' v-6', 3.6, '#8a5a34') + shape('M' + P([c[0] - 10, c[1] - 5]) + ' L' + P([c[0], c[1] - 22]) + ' L' + P([c[0] + 10, c[1] - 5]) + ' Z', '#4f9a5c', 1.2) + shape('M' + P([c[0] - 7.5, c[1] - 15]) + ' L' + P([c[0], c[1] - 31]) + ' L' + P([c[0] + 7.5, c[1] - 15]) + ' Z', '#79c05f', 1.2); }
    if (o.sign) { c = Q(x, F, 38, -28, 0); s += line('M' + P(c) + ' v-20', 2.6) + dot([c[0], c[1] - 28], 10, '#e5534b', 1.5) + line('M' + P([c[0] - 5.5, c[1] - 28]) + ' h11', 3.4, '#fff'); }
    return s;
  });
  // FuseBox: a fuse box with one large switch. In this course: a circuit breaker.
  // o: state ('closed': power flows | 'open' | 'half'), word (7 characters at most, default the state), highlight, enter, dim. Floor at y + 64. Outline G.fuseBox(x, y).
  var FuseBox = made('fusebox', 'fuseBox', 64, 27, 12, 37, 20, function (o, x, F) {
    var k = o.state || 'closed', g = rect(-23, 5, 46, 54, '#f4f1ec', 2);
    g += rect(-22, 8, 44, 16, { closed: '#cfeab8', open: '#f8c9c2', half: '#ffe9a8' }[k], 1.5) + txt(0, 20.6, o.word || k, 12.6, { max: 41, weight: 800 });
    g += rect(-9, 29, 18, 26, '#5d6579', 3) + rect(-6, { closed: 31, open: 43, half: 37 }[k], 12, 10, { closed: '#5fae72', open: '#e5534b', half: '#ffd45e' }[k], 2) + dot([-16, 42], 2.6, k === 'closed' ? '#5fae72' : '#b9c0ca', 1) + dot([16, 42], 2.6, k === 'open' ? '#e5534b' : '#b9c0ca', 1);
    return bx(x, F, 0, 0, 0, 27, 11, 64, STEEL, g, 1.5);
  });
  // TreePacker: a person who puts a fir tree into a net. In this course: a consumer thread at its work.
  // o: tree (default true), the options of Person, highlight, enter, dim. Floor at y + 24. Outline G.treePacker(x, y).
  var TreePacker = made('treepacker', 'treePacker', 24, 34, 16, 46, 45, function (o, x, F) {
    var s = who(x, F, 3, 24, look(o, { shirt: 'orange', face: 'left' })), a = Q(x, F, -27, 0, 30), b = Q(x, F, 26, 0, 30), i;
    [[-28, 11], [-28, -11], [28, 11], [28, -11]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.2, 2.2, 18, WOOD, '', 1.1); });
    s += bx(x, F, 0, 0, 18, 34, 14, 4, WOOD);
    if (o.tree !== false) { s += shape('M' + P([a[0] - 4, a[1] - 1]) + ' L' + P([b[0] - 12, b[1] - 16]) + ' Q' + P([b[0] + 3, b[1] - 8]) + ' ' + P([b[0] - 9, b[1] + 4]) + ' Z', '#79c05f', 1.4) + line('M' + P([b[0] - 4, b[1] - 5]) + ' l9,4.5', 4.4, '#8a5a34'); for (i = 1; i < 5; i++) s += line('M' + P([a[0] + i * 9, a[1] + i * 3.2 - 1 - i * 1.4]) + ' l' + n(-2 + i * .4) + ',' + n(2 + i * 2.6), 1.3, '#fff'); }
    return s;
  });
  // Generator: an electric generator on two wheels, with a lamp. In this course: the one shared object, or the second copy of it that nobody wants.
  // o: n (1 or 2 generators), on (default true: the lamp is green), m (its colour), highlight, enter, dim. Floor at y + 30. Outline G.generator(x, y).
  var Generator = made('generator', 'generator', 30, 34, 22, 46, 16, function (o, x, F) {
    var one = function (u, v, m) {
      var f = rect(-15, 4, 13, 12, '#343b57', 1.5) + line('M-12,7 v6 M-8.5,7 v6 M-5,7 v6', 1.2, '#b9c0ca') + dot([6, 8], 3, o.on === false ? '#f0796d' : '#8fc07a', 1.1) + rect(3, 13, 9, 3.5, '#fffdf7', 1, 1);
      return cyl.apply(null, [Q(x, F, u + 9, v + 11, 5)[0], Q(x, F, u + 9, v + 11, 5)[1], 4.5, 4, { top: '#5d6579', side: '#343b57', round: '#4a5268' }, { sw: 1 }]) + bx(x, F, u, v, 5, 18, 11, 20, m, f) + bx(x, F, u - 9, v - 2, 25, 3, 3, 8, DARK, '', 1);
    };
    return o.n === 2 ? one(-17, 8, o.m || GOLD) + one(19, -8, REDM) : one(0, 0, o.m || GOLD);
  });

  // MusicStage: an open stage with a high back wall and two loudspeakers. In this course: the part of a program that needs many other parts.
  // o: band (true: two people play), lit (true: the wall is bright), sign (7 characters at most), highlight, enter, dim. Floor at y + 54. Outline G.musicStage(x, y).
  var MusicStage = made('musicstage', 'musicStage', 54, 34, 20, 48, 22, function (o, x, F) {
    var box = dot([0, 6], 2.4, '#b9c0ca', 1) + dot([0, 14], 3.4, '#b9c0ca', 1), s = bx(x, F, 0, 0, 0, 34, 20, 8, WOOD);
    s += bx(x, F, 0, 18, 8, 33, 2, 46, o.lit ? GOLD : BLUEM, o.sign ? txt(0, 14, o.sign, 12.6, { max: 58, weight: 800 }) : '');
    s += bx(x, F, -27, 10, 8, 5, 5, 20, DARK, box, 1.1) + bx(x, F, 27, 10, 8, 5, 5, 20, DARK, box, 1.1);
    if (o.band) s += who(x, F - 8, -10, -4, { shirt: 'pink', hair: '#2a211b', skin: 'mid' }, .7) + who(x, F - 8, 11, -4, { shirt: 'blue', hair: '#c98a2e', skin: 'light' }, .7);
    return s;
  });

  // SchoolBus: a yellow bus, long along U, with its door at the front. In this course: the object that a plan builds near its end, because it needs a driver and a route.
  // o: driver (true: a driver sits in it), kids (true: heads in the windows), highlight, enter, dim. Floor at y + 34. Outline G.schoolBus(x, y).
  var SchoolBus = made('schoolbus', 'schoolBus', 34, 40, 17, 56, 14, function (o, x, F) {
    var f = '', i, skin = ['#f3c9a5', '#c98f63', '#8a5a3c', '#f3c9a5'];
    for (i = 0; i < 4; i++) f += rect(-35 + i * 14, 5, 11, 11, '#dcebf7', 1.5) + (o.kids ? dot([-29.5 + i * 14, 12], 3.4, skin[i], 1) : '');
    f += rect(22, 5, 12, 22, '#dcebf7', 1.5) + (o.driver ? dot([28, 12], 3.6, '#f3c9a5', 1) + rect(24.4, 6.6, 7.2, 3, '#343b57', 1, .8) : '') + rect(-35, 20, 53, 3, '#343b57', 0, .8) + dot([-24, 30], 5.4, '#343b57') + dot([-24, 30], 2, '#b9c0ca', .8) + dot([14, 30], 5.4, '#343b57') + dot([14, 30], 2, '#b9c0ca', .8);
    return bx(x, F, 0, 0, 3, 40, 17, 31, GOLD, f);
  });

  // MapEnvelope: a large paper envelope that stands on a foot, with one or two road maps in it and a label on its front. In this course: a module, which builds an object of a class that you cannot change.
  // o: maps (0 to 2), label (8 characters at most), highlight, enter, dim. Floor at y + 46. Outline G.mapEnvelope(x, y).
  var MapEnvelope = made('mapenvelope', 'mapEnvelope', 46, 34, 10, 44, 24, function (o, x, F) {
    var n = o.maps == null ? 1 : o.maps, road = function (c) { return line('M-9,16 q6,-5 4,-9 t9,-5', 2.2, c); };
    var f = line('M-31,2 L0,20 L31,2', 1.4) + (o.label ? rect(-26, 20, 52, 16, '#fffdf7', 2, 1.1) + txt(0, 32.5, o.label, 12.6, { max: 47, weight: 800 }) : '');
    var s = bx(x, F, 0, 0, 0, 34, 10, 5, WOOD);
    if (n > 1) s += bx(x, F, 13, -3, 30, 13, 1.2, 30, { top: '#eaf6ee', side: '#cfead6' }, road('#b84a40'), 1.1);
    if (n > 0) s += bx(x, F, -13, -3, 30, 13, 1.2, 27, { top: '#fffdf7', side: '#f1ece0' }, road('#2f6fb0'), 1.1);
    return s + bx(x, F, 0, 2, 5, 31, 3, 38, { top: '#f3e3c3', side: '#e3c890' }, f);
  });

  var JVM_CATALOG = [
    { name: 'PieCounter', geo: 'pieCounter', what: 'a counter with three pies and a person behind it. a thread that needs the one price list (pies (0 to 3, default 3), the options of Person)' },
    { name: 'ListRoom', geo: 'listRoom', what: 'a small room with one door, where one list hangs. a class that the JVM initializes one time, and its static field (open (the door), list (default false: the wall is empty), lock (a padlock on the door))' },
    { name: 'LockBench', geo: 'lockBench', what: 'a locksmith behind a bench with a vice and keys. the factory, which picks the class (lock (\'steel\' | \'paper\' | \'none\'), the options of Person)' },
    { name: 'BigLock', geo: 'bigLock', what: 'a lock on a stand with its key. two objects of one set that must match (a booker and a tracker) (m (the colour of the lock), k (the colour of the key; none: no key), paper (true: a toy lock), open)' },
    { name: 'TickForm', geo: 'tickForm', what: 'a large paper form on a stand with a row of boxes to tick. the arguments of a call (ticks (a list of 1 and 0, seven at most), names (true: each box has its own word), stamp (true: the check is done), bad, note (6 characters at most))' },
    { name: 'CopyMachine', geo: 'copyMachine', what: 'a photocopier with a sheet on its tray. copy(), which makes an object from an object (sheets (0 to 3 copies on the tray, default 1))' },
    { name: 'StampDesk', geo: 'stampDesk', what: 'a person at a desk with a large stamp. the code that checks, through which each object must go (down (the stamp is on the paper), paper (default true), the options of Person)' },
    { name: 'Tent', geo: 'tent', what: 'a tent with a small light. the code that calls, and knows no outside program (rip (true: a hole in it), m (its colour))' },
    { name: 'CampHut', geo: 'campHut', what: 'the reception of a campsite: a hut with a window, a person and a bell. the facade, one call for a job with steps (the options of Person, sign (8 characters at most))' },
    { name: 'Interpreter', geo: 'interpreter', what: 'a person with a green and a blue speech bubble. the adapter, which translates a request, an answer and an error (says (\'ok\' | \'no\'; none: two plain bubbles), m (the colour of the bubble of the other language), the options of Person)' },
    { name: 'LunchTable', geo: 'lunchTable', what: 'a table with lunch boxes. the stock that a facade reserves and gives back (boxes (0 to 4, default 3), held (true: one box has a name card))' },
    { name: 'CastleGate', geo: 'castleGate', what: 'a gate tower with a guard and a toll sign. a decorator, one layer with one rule around the object in it (sign (6 characters at most), m (the colour of its flag), guard (default true), the options of Person)' },
    { name: 'Castle', geo: 'castle', what: 'a small castle or an old town hall with three towers. the real object behind the layers, or behind the proxy (open (the door), busy (true: a red flag))' },
    { name: 'FarmCart', geo: 'farmCart', what: 'a farmer with a cart. a call that goes through the layers, with its value (load (0 to 3 sacks, default 2), the options of Person)' },
    { name: 'Hamper', geo: 'hamper', what: 'an open picnic hamper with bread, jam and a small box. a composite, a box that asks its contents, and a flyweight that many orders share (small (default true: the small box), champagne (true: a bottle in it), closed (the lid, with tape), card (6 characters at most: a name card on it))' },
    { name: 'TagDrawer', geo: 'tagDrawer', what: 'a cabinet with ready number tags. the pool of a flyweight, such as the cache of Integer (tags (a list of two texts of 3 characters at most on the two tags in front), open (a drawer is open))' },
    { name: 'PostCounter', geo: 'postCounter', what: 'a post counter with scales, a parcel and a person. the context, the code that stays the same and asks a strategy (parcel (default true), the options of Person)' },
    { name: 'Drone', geo: 'drone', what: 'a drone with a parcel, over its landing mat. a new constant of an enum, a case with no price (mark (true: a question mark), load (default true))' },
    { name: 'StepCard', geo: 'stepCard', what: 'a large card with the steps of a job, and one blank. a template method with its hook (blank (8 characters at most: the words in the blank), bad (true: the blank is red), done (0 to 3 ticks))' },
    { name: 'Windmill', geo: 'windmill', what: 'a windmill. the order desk, the subject that rings one time (lit (light in the window))' },
    { name: 'SlipPin', geo: 'slipPin', what: 'a wooden block with a metal pin and the paper slips on it. the history of commands, or the outbox table (slips (a list of texts of 8 characters at most, the top one last, 3 at most), bad (the index of a wrong slip))' },
    { name: 'Teapot', geo: 'teapot', what: 'a teapot on a small table. the thing that a request is about (crack (true), wrap (true: it is in paper), n (1 or 2 teapots), m (its colour), gone (true: an empty table))' },
    { name: 'PlanBoard', geo: 'planBoard', what: 'a board with five columns and one card. the states of an order, and the transition function (at (1 to 5: the column of the card), bad (true: the card is red), card (6 characters at most: a name under the columns))' },
    { name: 'PantryShelf', geo: 'pantryShelf', what: 'a shelf with bread, jam and milk. a structure with different kinds, or the state that a memento keeps (bread, jam, milk, peas (true: the thing is there; default bread, jam and milk), sign (6 characters at most))' },
    { name: 'TreeYard', geo: 'treeYard', what: 'a yard with small fir trees. the stock that a job counts (trees (0 to 9, default 9), sign (true: a red sign "a count is on"))' },
    { name: 'FuseBox', geo: 'fuseBox', what: 'a fuse box with one large switch. a circuit breaker (state (\'closed\': power flows | \'open\' | \'half\'), word (7 characters at most, default the state))' },
    { name: 'TreePacker', geo: 'treePacker', what: 'a person who puts a fir tree into a net. a consumer thread at its work (tree (default true), the options of Person)' },
    { name: 'Generator', geo: 'generator', what: 'an electric generator on two wheels, with a lamp. the one shared object, or the second copy of it that nobody wants (n (1 or 2 generators), on (default true: the lamp is green), m (its colour))' },
    { name: 'MusicStage', geo: 'musicStage', what: 'an open stage with a high back wall and two loudspeakers. the part of a program that needs many other parts (band (true: two people play), lit (true: the wall is bright), sign (7 characters at most))' },
    { name: 'SchoolBus', geo: 'schoolBus', what: 'a yellow bus, long along U, with its door at the front. the object that a plan builds near its end, because it needs a driver and a route (driver (true: a driver sits in it), kids (true: heads in the windows))' },
    { name: 'MapEnvelope', geo: 'mapEnvelope', what: 'a large paper envelope that stands on a foot, with one or two road maps in it and a label on its front. a module, which builds an object of a class that you cannot change (maps (0 to 2), label (8 characters at most))' }
  ];
  Object.assign(D, { PieCounter: PieCounter, ListRoom: ListRoom, LockBench: LockBench, BigLock: BigLock, TickForm: TickForm, CopyMachine: CopyMachine, StampDesk: StampDesk, Tent: Tent, CampHut: CampHut, Interpreter: Interpreter, LunchTable: LunchTable, CastleGate: CastleGate, Castle: Castle, FarmCart: FarmCart, Hamper: Hamper, TagDrawer: TagDrawer, PostCounter: PostCounter, Drone: Drone, StepCard: StepCard, Windmill: Windmill, SlipPin: SlipPin, Teapot: Teapot, PlanBoard: PlanBoard, PantryShelf: PantryShelf, TreeYard: TreeYard, FuseBox: FuseBox, TreePacker: TreePacker, Generator: Generator, MusicStage: MusicStage, SchoolBus: SchoolBus, MapEnvelope: MapEnvelope });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
