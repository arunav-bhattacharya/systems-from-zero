/* ---- JVM Workbench · things for the lesson stage ----
   Real things that the object library (site/stage/library.js) does not have. They are drawn in the same way and with the
   same look: house materials, ink outlines, parts from IsoDiagram.prism and IsoDiagram.cyl, {x, y} = the top-face centre
   of the outline on a grid node, an outline geo.<name>(x, y) for Connect and geo.under, and a catalog entry.
   Load after library.js. Look in the catalog of library.js before you draw a new thing. Add a thing here, not in a lesson:
   the function, its outline, and its entry in JVM_CATALOG (what it stands for in this course). Then draw it next to its
   neighbours and look at it, light and dark.

   A text on a thing is 12.6 units or more (the page shows a unit as 1 px or more), so keep it short. */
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

  // Tally: a paper tally on a board that stands upright, with its face along U: strokes in groups of five, a rule, and
  // the total in large digits. In this course: one shared variable (a counter, a balance, a list of records) that
  // more than one thread reads and writes.
  // o: total (a short text, 5 characters or fewer: "41", "42", "2 × p7"; none: the place of the total stays empty),
  //    marks (the number of strokes, 0 to 10, default 7), mat (the board), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 54. Outline G.tally(x, y).
  function Tally(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 2.5, h = 50, s = '';
    var marks = Math.max(0, Math.min(10, o.marks == null ? 7 : o.marks));
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 7, 9, 4, 'slab', { sdy: 3 });                         // the foot
    s += prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false, sw: 1.4 });           // the board
    var g = '<rect x="' + n(-hu + 3) + '" y="5" width="' + n(2 * hu - 6) + '" height="' + n(h - 9) + '" rx="1.2" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    // the strokes: four upright and one across, in two groups
    for (var i = 0; i < marks; i++) {
      var grp = Math.floor(i / 5), k = i % 5, gx = -hu + 9 + grp * 21;
      g += k < 4 ? '<path d="M' + n(gx + k * 3.4) + ',10 V19"' + ' stroke="' + INK + '" stroke-width="1.3" stroke-linecap="round"' + NS + '/>'
        : '<path d="M' + n(gx - 2) + ',17.6 L' + n(gx + 12.2) + ',11.4" stroke="' + INK + '" stroke-width="1.3" stroke-linecap="round"' + NS + '/>';
    }
    g += '<path d="M' + n(-hu + 7) + ',23.5 H' + n(hu - 7) + '" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1" stroke-dasharray="2 1.6"' + NS + '/>';
    g += o.total != null && o.total !== '' ? txt(0, 37.6, o.total, 13, { weight: 800, max: 2 * hu - 12 })
      : '<rect x="-9" y="30.5" width="18" height="2.4" rx="1.2" fill="#cfc5b8"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 2, 7, hv + 1.2, 4, DARK, { shadow: false, sw: 1.1 });         // the clip on the top edge
    return wrapG('ido-tally', s, o);
  }
  // the board (a sheet along U) and its foot; a and t are the whole thing, for geo.under
  G.tally = function (x, y) { return { x: x, y: y, a: 30, t: 54, parts: [{ hu: 27, hv: 2.5, t: 50 }, { z: 50, hu: 20, hv: 9, t: 4 }] }; };

  // Pen: one pen in a holder. In this course: a lock. A thread reads and writes the shared thing only while it has the
  // pen, and there is only one pen. The packet kind "mine" has the colour of the pen: move it from the holder to a
  // person to show that the person takes the lock.
  // o: state 'in' (default: the pen is in the holder) | 'out' (the holder is empty: a thread has the pen), mat (the
  //    holder), highlight, enter, dim. (x, y) is the outline top; the rim of the holder is at y + 14, the floor at y + 30.
  function Pen(o) {
    o = o || {}; var x = o.x, y = o.y, ry = y + 14, s = '';
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 31) + '" rx="24" ry="12" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 31.5) + '" rx="15" ry="7" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, ry, 10, 16, o.mat || 'slab', { sw: 1.4 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(ry) + '" rx="7.4" ry="3.7" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';   // the dark inside
    if (o.state !== 'out') {
      var a = [x - 1.5, ry + 1], b = [x + 9, ry - 27], d = 'M' + P(a) + ' L' + P(b);
      s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="6.6" stroke-linecap="round"/><path d="' + d + '" stroke="' + PEN + '" stroke-width="4" stroke-linecap="round"/>';
      s += '<path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="6.6" stroke-linecap="round"/><path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="#3d3947" stroke-width="4" stroke-linecap="round"/>';   // the cap
      s += '<path d="M' + P([x + 10.6, ry - 24.4]) + ' L' + P([x + 8.6, ry - 17]) + '" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';   // the clip of the cap
      // the front of the rim, over the pen
      s += '<path d="M' + P([x - 7.4, ry]) + ' A7.4,3.7 0 0 0 ' + P([x + 7.4, ry]) + ' L' + P([x + 10, ry]) + ' A10,5 0 0 1 ' + P([x - 10, ry]) + ' Z" fill="#f0e7dc" stroke="' + INK + '" stroke-width="1"/>';
    }
    return wrapG('ido-pen' + (o.state === 'out' ? ' ido-pen--out' : ''), s, o);
  }
  // the holder as drawn: a drum of radius 10 from the rim (14 px under y) to the floor
  G.pen = function (x, y) { var e = 10 * (Math.SQRT1_2 - .5); return { x: x, y: y, a: 12, t: 30, parts: [{ z: 14 - e, hu: 5, hv: 5, t: 16 + 2 * e }] }; };

  // Till: a cash register: a body with a drawer, keys on its top and a small display. In this course: the work of one
  // thread (a sale, a request, a task) before it touches the shared thing. It stands next to its cashier, with no link.
  // o: mat (the body, default orange: input), highlight, enter, dim. (x, y) is the top-face centre of the body; the
  // display stands 9 px over it; floor at y + 16. Outline G.till(x, y).
  function Till(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 13, hv = 11, h = 16, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'orange', { sdy: 4 });
    // the drawer on the front face, with its handle
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 2.5) + '" y="8.4" width="' + n(2 * hu - 5) + '" height="5.4" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>' +
      '<path d="M-3.4,11.1 H3.4" stroke="' + INK + '" stroke-width="1.4" stroke-linecap="round"' + NS + '/></g>';
    // the keys on the top face: three rows of three, at the front
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) keys += '<rect x="' + n(-1.5 + r * 4.4) + '" y="' + n(-6.4 + c * 4.4) + '" width="3.2" height="3.2" rx=".7"/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width=".8">' + keys + '</g>';
    // the display at the back, with one lit line
    var dc = Q(x, y, -7.5, 0);
    s += prism(dc[0], dc[1] - 9, 3, 9, 9, DARK, { shadow: false, sw: 1.1 });
    s += '<g transform="' + 'matrix(1 -.5 0 1 ' + n(dc[0] + 3) + ' ' + n(dc[1] - 9 + 1.5) + ')' + '"><rect x="-6.6" y="2" width="13.2" height="4.6" rx=".8" fill="#9fd28f" stroke="' + INK + '" stroke-width=".8"' + NS + '/></g>';
    return wrapG('ido-till', s, o);
  }
  G.till = function (x, y) { return { x: x, y: y, a: 24, t: 16, hu: 13, hv: 11 }; };

  // Cabinet: a filing cabinet with three drawers on its front face (along U), each with a card and a handle. In this
  // course: the heap, the store that all threads of a process share.
  // o: open (the number of the drawer that is pulled out, 1 to 3 from the top; none: all are closed), mat (the body),
  //    highlight, enter, dim. (x, y) is the top-face centre, floor at y + 56. Outline G.cabinet(x, y).
  function Cabinet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 14, h = 56, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || 'blue', { sdy: 4 });
    var face = function (k, full) {
      return '<rect x="' + n(-hu + 2.5) + '" y="' + n(3.5 + k * 17) + '" width="' + n(2 * hu - 5) + '" height="14.5" rx="1.2" fill="' + (full ? PAPER.top : PAPER.side) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>' +
        '<rect x="-5" y="' + n(6 + k * 17) + '" width="10" height="4" rx=".6" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/>' +
        '<path d="M-5,' + n(14 + k * 17) + ' H5" stroke="' + INK + '" stroke-width="1.9" stroke-linecap="round"' + NS + '/>';
    };
    s += '<g transform="' + onLeft(x, y, hv) + '">' + face(0) + face(1) + face(2) + '</g>';
    var k = o.open ? Math.max(1, Math.min(3, o.open)) - 1 : -1;
    if (k >= 0) {
      // the open drawer: a low box in front of the face, with the tops of the papers in it
      var c = Q(x, y, 0, -hv - 7, 0), dy = c[1] + 4 + k * 17;
      s += prism(c[0], dy, hu - 2.5, 7, 14, { top: '#3d3947', side: PAPER.side }, { shadow: false, sw: 1.2 });
      for (var i = 0; i < 4; i++) { var q = Q(c[0], dy, -hu + 6.5 + i * 6.4, 0); s += '<path d="' + poly([Q(q[0], q[1], 0, -5), Q(q[0], q[1], 0, 5), Q(q[0], q[1], 0, 5, 5), Q(q[0], q[1], 0, -5, 5)]) + '" fill="#fff" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>'; }
      s += '<g transform="' + onLeft(c[0], dy, 7) + '"><rect x="-5" y="3" width="10" height="4" rx=".6" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/><path d="M-5,10.5 H5" stroke="' + INK + '" stroke-width="1.9" stroke-linecap="round"' + NS + '/></g>';
    }
    return wrapG('ido-cabinet', s, o);
  }
  G.cabinet = function (x, y) { return { x: x, y: y, a: 30, t: 56, hu: 16, hv: 14 }; };

  // Adder: an adding machine: keys on a slope, a paper strip at the back and a crank on the side. In this course: a
  // core of the processor. A thread that works needs one, and a thread that waits needs none.
  // o: mat (the body, default green), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 14.
  // Outline G.adder(x, y).
  function Adder(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 12, h = 14, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    // the paper strip, behind the keys
    var b = Q(x, y, -9, 0);
    s += prism(x, y, hu, hv, h, o.mat || 'green', { sdy: 4 });
    s += '<path d="' + poly([Q(b[0], b[1], 0, -6), Q(b[0], b[1], 0, 6), Q(b[0], b[1], -2, 6, 25), Q(b[0], b[1], -2, -6, 25)]) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    for (var i = 0; i < 3; i++) s += '<path d="M' + P(Q(b[0], b[1], -1, -3.4, 19 - i * 5)) + ' L' + P(Q(b[0], b[1], -1, i === 2 ? 1 : 3.4, 19 - i * 5)) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.1"/>';
    s += prism(b[0], b[1] - 4, 3, 9, 4, DARK, { shadow: false, sw: 1.1 });
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 4; c++) keys += '<rect x="' + n(-1.6 + r * 5) + '" y="' + n(-9 + c * 4.8) + '" width="3.6" height="3.4" rx=".8"' + (r === 2 && c === 3 ? ' fill="#f3b47f"' : '') + '/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width=".8">' + keys + '</g>';
    // the crank on the right side
    var a = Q(x, y, 2, hv, -5), e = [a[0] + 8, a[1] - 13];
    s += '<path d="M' + P(a) + ' L' + P([a[0] + 8, a[1] + 1]) + ' L' + P(e) + '" fill="none" stroke="' + INK + '" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/><circle cx="' + n(e[0]) + '" cy="' + n(e[1] - 1) + '" r="3.2" fill="#f3b47f" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-adder', s, o);
  }
  G.adder = function (x, y) { return { x: x, y: y, a: 27, t: 14, hu: 15, hv: 12 }; };


  // ---- The kitchen of the track on executors (exec-01 and the lessons after it) ----
  // Cook: a cook with a white hat behind a station. In this course: a worker thread of a pool.
  // o: station 'stove' (default: a pan on a hob) | 'board' (a chopping board) | 'none' (no station: a cook who only
  //    waits or who arrives), state 'idle' (default) | 'work' (flames and steam, or chopped pieces on the board),
  //    order (the number of the order that the cook makes now, on a ticket at the front of the station, 2 characters at
  //    most), note (true: a red note on the station: an interrupt), scarf (true: an orange scarf: a temporary cook),
  //    person (false: only the station, for a person who stands behind it), skin, hair, glasses, face, shirt (default
  //    green), highlight, enter, dim.
  // (x, y) is the top-face centre of the station (32 x 32, 22 high); floor at y + 22. The cook stands behind it, so the
  // hat is at y - 72. Links reach the station. Outline G.cook(x, y).
  function Cook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 16, h = 22, st = o.station || 'stove', work = o.state === 'work', s = '';
    if (o.highlight) s += st === 'none' ? ring(x, y + 2, 22, 22) : ring(x, y + h - 4, hu + 11, hv + 11);
    // the cook: the Person of the library, one step behind the station, and the hat
    var py = y - 38, hx = x + (o.face === 'left' ? -.6 : .6), hy = py - 14.5;
    if (o.person !== false) {
    s += D.Person({ x: x, y: py, role: 'person', shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', glasses: o.glasses, face: o.face, hold: 'none' });
    var band = hy - 5.4, puff = band - 6.6;
    s += '<path d="M' + P([hx - 7.4, band]) + ' V' + n(puff + 1) + ' C' + P([hx - 14, puff - 1]) + ' ' + P([hx - 10.5, puff - 9.6]) + ' ' + P([hx - 4.6, puff - 7.4]) + ' C' + P([hx - 2.6, puff - 11.4]) + ' ' + P([hx + 2.6, puff - 11.4]) + ' ' + P([hx + 4.6, puff - 7.4]) +
      ' C' + P([hx + 10.5, puff - 9.6]) + ' ' + P([hx + 14, puff - 1]) + ' ' + P([hx + 7.4, puff + 1]) + ' V' + n(band) + ' A7.4,2.6 0 0 1 ' + P([hx - 7.4, band]) + ' Z" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="M' + P([hx - 3, band - 2]) + ' V' + n(puff + 1) + ' M' + P([hx + 3, band - 2]) + ' V' + n(puff + 1) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1" stroke-linecap="round"/>';
    if (o.scarf) s += '<path d="M' + P([x - 6.5, py - 5]) + ' Q' + P([x, py - .6]) + ' ' + P([x + 6.5, py - 5]) + ' L' + P([x + 5.4, py - 1.4]) + ' Q' + P([x + 3, py + .8]) + ' ' + P([x + 1.6, py + 1]) + ' L' + P([x, py + 7]) + ' L' + P([x - 1.6, py + 1]) + ' Q' + P([x - 3, py + .8]) + ' ' + P([x - 5.4, py - 1.4]) + ' Z" fill="#f08a3c" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>';
    }
    if (st === 'none') return wrapG('ido-cook', s, o);
    s += prism(x, y, hu, hv, h, st === 'board' ? WOOD : 'slab', { sdy: 3, sw: 1.5 });
    if (st === 'board') {
      // a pale board with a knife; chopped pieces when the cook works
      s += prism(x, y - 2, 11, 12, 2.4, { top: '#f7e8c8', side: '#d9bd8c' }, { shadow: false, sw: 1.1 });
      var k0 = Q(x, y - 2, 7, -8), k1 = Q(x, y - 2, 7, 1.5), k2 = Q(x, y - 2, 7, 8);
      s += '<path d="M' + P(k0) + ' L' + P(k1) + '" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="#dfe6ee" stroke-width="2.4" stroke-linecap="round"/>';
      (work ? [[-6, -8], [-6, -3.4], [-6, 1.2], [-1, -6], [-1, -1]] : []).forEach(function (q) { var c = Q(x, y - 2, q[0], q[1]); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - .8) + '" rx="2.5" ry="1.5" fill="#f08a3c" stroke="' + INK + '" stroke-width=".8"/>'; });
      if (!work) { var c0 = Q(x, y - 2, -4, -8), c1 = Q(x, y - 2, -4, 4); s += '<path d="M' + P(c0) + ' L' + P(c1) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P(c0) + ' L' + P(c1) + '" stroke="#f08a3c" stroke-width="3.2" stroke-linecap="round"/>'; }
    } else {
      // the hob, the flames, the pan with its handle, and the steam
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="13" ry="6.5" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';
      if (work) s += '<path d="' + [-9, -4.5, 0, 4.5, 9].map(function (d) { var b = y + 4.6 - Math.abs(d) * .22; return 'M' + P([x + d - 2.2, b]) + ' Q' + P([x + d - 1.6, b - 4]) + ' ' + P([x + d, b - 6]) + ' Q' + P([x + d + 1.6, b - 4]) + ' ' + P([x + d + 2.2, b]) + ' Z'; }).join(' ') + '" fill="#f39a3d" stroke="#b5521b" stroke-width=".9" stroke-linejoin="round"/>';
      s += '<path d="M' + P([x + 8, y - 6]) + ' L' + P([x + 20, y - 11]) + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      s += cyl(x, y - 8, 9.5, 6, DARK, { shadow: false, sw: 1.2 });
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y - 8) + '" rx="7.2" ry="3.5" fill="' + (work ? '#f3b47f' : '#57525f') + '" stroke="' + INK + '" stroke-width=".9"/>';
      if (work) s += '<path d="M' + P([x - 3, y - 14]) + ' q-2.6,-3 0,-6 M' + P([x + 3, y - 14]) + ' q-2.6,-3 0,-6" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.5" stroke-linecap="round"/>';
    }
    // the front of the station (along U): the ticket of the order, or two knobs
    var g = '';
    if (o.order != null && o.order !== '') g += '<rect x="-12" y="3" width="' + (String(o.order).length > 1 ? 20 : 14) + '" height="16" rx="1.2" fill="#fcd4ad" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(String(o.order).length > 1 ? -2 : -5, 15.6, o.order, 12.6, { weight: 800 });
    else if (st === 'stove') g += [-9, -2, 5].map(function (q) { return '<circle cx="' + q + '" cy="7" r="2.2" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>'; }).join('');
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    // the note of the manager, on the other face (along V)
    if (o.note) s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><rect x="-9" y="3" width="18" height="15" rx="1" fill="#e5534b" stroke="#5e1b16" stroke-width="1.2"' + NS + '/><path d="M-5,7.6 H5 M-5,11 H5 M-5,14.4 H1" stroke="#fff" stroke-width="1.5" stroke-linecap="round"' + NS + '/></g>';
    return wrapG('ido-cook', s, o);
  }
  G.cook = function (x, y) { return { x: x, y: y, a: 32, t: 22, hu: 16, hv: 16 }; };

  // Rail: the rail of a kitchen, with the tickets of the orders. In this course: the work queue of a pool.
  // o: orders [text | {n, kind: 'stop' | 'late'}] (the tickets from the left, the first one leaves the
  //    rail first; 'stop' is a red ticket with a cross, 'late' has a red edge), slots (the places of the rail, 0 to 6, default
  //    6; 0 is a rail with no room: a direct handoff), closed (true: a red no-entry sign on the rail), highlight, enter, dim.
  // (x, y) is the top-face centre of the rail; its face is along U; floor at y + 50. Outline G.rail(x, y).
  function Rail(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 2.5, h = 34, s = '', list = o.orders || [];
    var k = Math.max(0, Math.min(6, o.slots == null ? 6 : o.slots)), step = (2 * hu - 6) / Math.max(1, k), w = Math.min(19, step - 1);
    if (o.highlight) s += ring(x, y + 50, hu + 7, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h, e * (hu - 6), 0); s += prism(c[0], c[1] + 12, 4, 8, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(c[0], c[1], 2, 2, 13, DARK, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, h, 'slab', { shadow: false, sw: 1.4 });
    var g = '';
    for (var i = 0; i < k; i++) {
      var cx = -hu + 3 + step * (i + .5), it = list[i], has = it != null && it !== '';
      if (has) {
        var kind = it.kind, t = it.n != null ? it.n : typeof it === 'object' ? '' : it, stop = kind === 'stop';
        g += '<rect x="' + n(cx - w / 2) + '" y="8" width="' + n(w) + '" height="20" rx="1.1" fill="' + (stop ? '#e5534b' : '#fcd4ad') + '" stroke="' + (stop ? '#5e1b16' : kind === 'late' ? '#c0392b' : INK) + '" stroke-width="' + (kind === 'late' ? 2 : 1) + '"' + NS + '/>';
        if (stop) g += '<path d="M' + n(cx - 2.8) + ',15.4 l5.6,5.6 M' + n(cx + 2.8) + ',15.4 l-5.6,5.6" stroke="#fff" stroke-width="2.2" stroke-linecap="round"' + NS + '/>';
        else if (t !== '') g += txt(cx, 23, t, 12.6, { weight: 800 });
      } else g += '<rect x="' + n(cx - w / 2) + '" y="9" width="' + n(w) + '" height="18" rx="1.1" fill="none" stroke="' + INK + '" stroke-opacity=".28" stroke-width="1" stroke-dasharray="2 2"' + NS + '/>';
      }
    g += '<rect x="' + n(-hu + 1) + '" y="3" width="' + n(2 * hu - 2) + '" height="7" rx="1.5" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';   // the bar that holds the tickets
    if (o.closed) g += '<path d="M0,-6 V3" stroke="' + INK + '" stroke-width="2"' + NS + '/><circle cx="0" cy="-12" r="9" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><rect x="-5.6" y="-14" width="11.2" height="4" rx="1" fill="#fff"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-rail', s, o);
  }
  G.rail = function (x, y) { return { x: x, y: y, a: 38.5, t: 50, parts: [{ hu: 36, hv: 2.5, t: 34 }] }; };

  // Waiter: a person of the kitchen who gives work: a waiter with an apron, or the manager with a tie. In this course:
  // the code that sends tasks to a pool, or that opens and closes the pool.
  // o: manager (true: a tie and a book, no apron), customer (true: an orange shirt and a phone, no apron), shirt (default
  //    blue: your code), skin, hair, glasses, bun, face, hold,
  //    highlight, enter, dim. (x, y) is the outline top of a Person: feet at y + 40. The outline is higher than that of a
  //    Person, so a name "over" it is clear of the head. Outline G.waiter(x, y).
  function Waiter(o) {
    o = o || {}; var x = o.x, y = o.y, tt = y - 5, s = '';
    if (o.highlight) s += ring(x, y + 40, 22, 22);
    s += D.Person({ x: x, y: y, role: 'person', shirt: o.shirt || (o.customer ? 'orange' : 'blue'), skin: o.skin || 'mid', hair: o.hair || '#3b2a20', glasses: o.glasses, bun: o.bun, face: o.face, hold: o.hold || (o.manager ? 'book' : o.customer ? 'phone' : 'none') });
    if (o.manager) s += '<path d="M' + P([x - 2, tt + 3]) + ' h4 l-.8,2.6 l1.6,7 l-2.8,2.4 l-2.8,-2.4 l1.6,-7 Z" fill="#b5304a" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>';
    else if (!o.customer) s += '<path d="M' + P([x - 5.4, tt + 8]) + ' H' + n(x + 5.4) + ' L' + P([x + 8.2, tt + 14]) + ' V' + n(tt + 30) + ' Q' + P([x, tt + 34]) + ' ' + P([x - 8.2, tt + 30]) + ' V' + n(tt + 14) + ' Z" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>' +
      '<path d="M' + P([x - 5.4, tt + 8]) + ' L' + P([x - 4.4, tt + 1]) + ' M' + P([x + 5.4, tt + 8]) + ' L' + P([x + 4.4, tt + 1]) + '" stroke="' + INK + '" stroke-width="1.5" stroke-linecap="round"/><path d="M' + P([x - 4, tt + 19]) + ' H' + n(x + 4) + ' V' + n(tt + 24) + ' H' + n(x - 4) + ' Z" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1"/>';
    return wrapG('ido-waiter', s, o);
  }
  G.waiter = function (x, y) { return { x: x, y: y, a: 38, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };

  // an envelope on a face: w wide and h high, with its top left corner at (a, b) in the local coordinates of the face
  function letter(a, b, w, h) {
    return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx=".8" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + n(a) + ',' + n(b) + ' L' + n(a + w / 2) + ',' + n(b + h * .58) + ' L' + n(a + w) + ',' + n(b) + '" fill="none" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"' + NS + '/>';
  }

  // MailDesk: the desk of one clerk, long along U, with a place for a note. In this course: the state that a thread
  // looks at, for example the interrupt flag (a note on the desk: the flag is set).
  // o: note (a short text on a card, 5 characters or fewer, such as "STOP"; none: the desk has no note), mat (the top),
  //    highlight, enter, dim. (x, y) is the top-face centre, floor at y + 30. Outline G.mailDesk(x, y).
  function MailDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 16, s = '';
    if (o.highlight) s += ring(x, y + 30, hu + 7, hv + 7);
    s += prism(x, y + 4, hu - 3, hv - 3, 26, WOOD, { sdy: 4 });
    s += '<g transform="' + onLeft(x, y + 4, hv - 3) + '"><rect x="-27" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><rect x="3" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-18,9.5 H-12 M12,9.5 H18" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y, hu, hv, 4, o.mat || { top: '#f6e3c0', side: '#d6ab72' }, { shadow: false });
    if (o.note) {
      var c = Q(x, y, 0, -6);
      s += prism(c[0], c[1] - 19, 21, 1.2, 19, { top: '#ffe08a', side: '#ffd45e' }, { shadow: false, sw: 1.3 });
      s += '<g transform="' + onLeft(c[0], c[1] - 19, 1.2) + '">' + txt(0, 14, o.note, 13, { weight: 800, max: 37 }) + '</g>';
    }
    return wrapG('ido-maildesk', s, o);
  }
  G.mailDesk = function (x, y) { return { x: x, y: y, a: 50, t: 30, hu: 34, hv: 16 }; };

  // LetterTray: a tray with letters on a small stand. In this course: the work that waits for a thread (an outbox).
  // o: letters (0 to 3, default 3), mat (the tray), highlight, enter, dim. (x, y) is the top of the tray, floor at
  // y + 30. Outline G.letterTray(x, y).
  function LetterTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 17, hv = 13, s = '', k = Math.max(0, Math.min(3, o.letters == null ? 3 : o.letters));
    if (o.highlight) s += ring(x, y + 30, hu + 7, hv + 7);
    s += prism(x, y + 12, hu - 5, hv - 4, 18, WOOD, { sdy: 4 });
    s += prism(x, y + 4, hu, hv, 8, o.mat || 'purple', { shadow: false });
    s += '<g transform="' + onTop(x, y + 4) + '"><rect x="' + (-hu + 2.5) + '" y="' + (-hv + 2.5) + '" width="' + (2 * hu - 5) + '" height="' + (2 * hv - 5) + '" rx="1" fill="#3d3947" fill-opacity=".8"/></g>';
    for (var i = 0; i < k; i++) s += prism(x, y + 2 - i * 3.6, hu - 4, hv - 4, 2.4, PAPER, { shadow: false, sw: 1 }) + (i === k - 1 ? '<g transform="' + onTop(x, y + 2 - i * 3.6) + '">' + letter(-hu + 4, -hv + 4, 2 * hu - 8, 2 * hv - 8) + '</g>' : '');
    return wrapG('ido-lettertray', s, o);
  }
  G.letterTray = function (x, y) { return { x: x, y: y, a: 30, t: 30, hu: 17, hv: 13 }; };

  // PostBox: a post box with a slot. In this course: the place where finished work goes (a broker, a remote service).
  // o: mat (the box, default orange), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 46.
  // Outline G.postBox(x, y).
  function PostBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 13, hv = 12, h = 46, s = '', m = o.mat || 'orange';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y + h - 4, hu + 1, hv + 1, 4, DARK, { sdy: 4, sw: 1.2 });
    s += prism(x, y + 2, hu, hv, h - 6, m, { shadow: false });
    s += prism(x, y, hu + 2, hv + 2, 4, m, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(x, y + 2, hv) + '"><rect x="-8" y="8" width="16" height="3.6" rx="1.6" fill="#3d3947" stroke="' + INK + '" stroke-width=".8"' + NS + '/>' + letter(-7.5, 17, 15, 10) + '</g>';
    return wrapG('ido-postbox', s, o);
  }
  G.postBox = function (x, y) { return { x: x, y: y, a: 28, t: 46, hu: 14, hv: 13 }; };

  // AlarmClock: a clock with two bells on two feet, its face along U. In this course: the end of a timed wait (a sleep,
  // a timeout). o: ringing (true: the clock makes sound), mat (the case, default green), highlight, enter, dim.
  // (x, y) is the outline top; the centre of the face is at y + 17, the floor at y + 36. Outline G.alarmClock(x, y).
  function AlarmClock(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 17, R = 15, s = '', m = o.mat || { top: '#cfe9c9', side: '#9fd28f' };
    if (o.highlight) s += ring(x, y + 36, 22, 14);
    s += '<ellipse cx="' + n(x + 1) + '" cy="' + n(y + 36) + '" rx="17" ry="8" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    var face = function (cx, c) { return 'matrix(1 .5 0 1 ' + n(cx) + ' ' + n(c) + ')'; };
    s += '<g transform="' + face(x, cy) + '"><path d="M-8,11 L-12,19 M8,11 L12,19" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"' + NS + '/></g>';
    s += '<g transform="' + face(x + 4, cy - 2) + '"><circle r="' + R + '" fill="' + m.side + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/></g>';
    var g = '<path d="M-4,-17 A5.4,5.4 0 0 0 -13.6,-12 Z M4,-17 A5.4,5.4 0 0 1 13.6,-12 Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><path d="M0,-15 V-21" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
    g += '<circle r="' + R + '" fill="' + m.top + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><circle r="' + (R - 3) + '" fill="#fffdf8" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6; g += '<path d="M' + n(Math.sin(a) * 10.8) + ',' + n(-Math.cos(a) * 10.8) + ' L' + n(Math.sin(a) * 9) + ',' + n(-Math.cos(a) * 9) + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>'; }
    g += '<path d="M0,0 V-7.6 M0,0 L5,2.6" stroke="' + INK + '" stroke-width="1.7" stroke-linecap="round"' + NS + '/><circle r="1.6" fill="' + INK + '"/>';
    if (o.ringing) g += '<path d="M-16.5,-20 Q-21,-16 -20,-10 M-20,-24 Q-26.5,-18 -25,-10 M16.5,-20 Q21,-16 20,-10 M20,-24 Q26.5,-18 25,-10" fill="none" stroke="#d98a1f" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + face(x, cy) + '">' + g + '</g>';
    return wrapG('ido-alarmclock', s, o);
  }
  G.alarmClock = function (x, y) { return { x: x, y: y, a: 30, t: 36, hu: 15, hv: 6 }; };

  // GlassVault: a vault with glass walls, a door with a handle, one key on a hook, and a balance book on a stand in it.
  // In this course: shared data behind a monitor. Who takes the key comes in alone; who does not take it can still look
  // through the glass.
  // o: key 'in' (default: the key is on its hook) | 'out' (a thread has it), book (a short text on the open page, 5
  //    characters or fewer; none: lines), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 64.
  // Outline G.glassVault(x, y).
  function GlassVault(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 29, h = 64, s = '';
    var GLASS = { top: '#dff0f6', side: '#c5e2ee' }, STEEL = { top: '#e9edf2', side: '#bcc6d2' };
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y + h - 5, hu + 2, hv + 2, 5, STEEL, { sdy: 5 });                                  // the floor
    var at = function (u, v, z) { return Q(x, y + h - 5, u, v, z); }, H = h - 10;
    var wall = function (a, b, op) { return '<path d="' + poly([at(a[0], a[1], 0), at(b[0], b[1], 0), at(b[0], b[1], H), at(a[0], a[1], H)]) + '" fill="' + GLASS.side + '" fill-opacity="' + op + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; };
    s += wall([-hu, -hv], [-hu, hv], .5) + wall([-hu, hv], [hu, hv], .5);                            // the two walls at the back
    // the stand and the open book
    var c = at(0, 0, 18);
    s += prism(c[0], c[1], 8, 8, 18, WOOD, { shadow: false, sw: 1.3 });
    s += prism(c[0], c[1] - 3, 20, 14, 3, 'purple', { shadow: false, sw: 1.3 }) + prism(c[0], c[1] - 5, 18.5, 12.5, 2, PAPER, { shadow: false, sw: 1 });
    var pg = '<path d="M0,-12.5 V12.5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/>';
    if (o.book != null && o.book !== '') pg += txt(0, 4.6, o.book, 13, { weight: 800, max: 33 });
    else [-6.5, -2, 2.5, 7].forEach(function (v) { pg += '<path d="M-15,' + v + ' H-4 M4,' + v + ' H15" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.1" stroke-linecap="round"' + NS + '/>'; });
    s += '<g transform="' + onTop(c[0], c[1] - 5) + '">' + pg + '</g>';
    s += wall([-hu, -hv], [hu, -hv], .28) + wall([hu, -hv], [hu, hv], .28);                          // the two walls in front
    // light on the glass
    s += '<path d="M' + P(at(hu, -14, 12)) + ' L' + P(at(hu, 4, 44)) + ' M' + P(at(hu, -4, 12)) + ' L' + P(at(hu, 10, 37)) + '" stroke="#fff" stroke-opacity=".9" stroke-width="2.4" stroke-linecap="round"/>';
    // the door in the front wall (along U), with its handle
    s += '<path d="' + poly([at(-24, -hv, 0), at(-2, -hv, 0), at(-2, -hv, 43), at(-24, -hv, 43)]) + '" fill="' + GLASS.top + '" fill-opacity=".45" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    s += '<path d="M' + P(at(-6, -hv, 17)) + ' L' + P(at(-6, -hv, 26)) + '" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    // the roof: a steel frame
    s += prism(x, y, hu + 1.5, hv + 1.5, 5, STEEL, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onTop(x, y) + '"><rect x="' + n(-hu + 5) + '" y="' + n(-hv + 5) + '" width="' + n(2 * hu - 10) + '" height="' + n(2 * hv - 10) + '" rx="1" fill="' + GLASS.top + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/></g>';
    // the hook board next to the door, with the key
    var k = at(15, -hv - 1, 37);
    s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-9" y="-8" width="18" height="31" rx="1.6" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M0,-4.5 V-1.4" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    if (o.key !== 'out') s += '<circle cy="3" r="4.6" fill="#efb041" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cy="3" r="1.6" fill="#ecd2a6" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-1.5,7.4 H1.5 V19.5 H-1.5 Z M1.5,13 H4.6 V15.2 H1.5 Z M1.5,17 H4.6 V19.5 H1.5 Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/>';
    s += '</g>';
    return wrapG('ido-glassvault' + (o.key === 'out' ? ' ido-glassvault--out' : ''), s, o);
  }
  G.glassVault = function (x, y) { return { x: x, y: y, a: 64, t: 64, hu: 35, hv: 31 }; };

  // Bin: an open waste bin with a foot pedal. In this course: work that a pool drops, with no error (a discard policy).
  // o: ticket (the number of the order that lies in it, 2 characters at most), highlight, enter, dim.
  // (x, y) is the centre of the rim; floor at y + 26. Outline G.bin(x, y).
  function Bin(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="28" ry="14" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27.5) + '" rx="18" ry="8" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, y, 14, 26, { top: '#c9d0da', side: '#9aa3b2', round: '#b4bcc9' }, { shadow: false, sw: 1.5 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="11.4" ry="5.5" fill="#3d3947" stroke="' + INK + '" stroke-width="1"/>';
    if (o.ticket != null && o.ticket !== '') s += '<g transform="translate(' + n(x) + ' ' + n(y - 9) + ') rotate(-9)"><rect x="-8" y="-10" width="16" height="20" rx="1.2" fill="#fcd4ad" stroke="#c0392b" stroke-width="1.8"/>' + txt(0, 4.4, o.ticket, 12.6, { weight: 800, max: 14 }) + '</g>' +
      '<path d="M' + P([x - 11.4, y]) + ' A11.4,5.5 0 0 0 ' + P([x + 11.4, y]) + ' L' + P([x + 14, y]) + ' A14,7 0 0 1 ' + P([x - 14, y]) + ' Z" fill="#c9d0da" stroke="' + INK + '" stroke-width="1"/>';
    return wrapG('ido-bin', s, o);
  }
  G.bin = function (x, y) { return { x: x, y: y, a: 18, t: 26 }; };

  // Bell: a brass bell on a post. In this course: a signal to threads that wait (notify, notifyAll, signal).
  // o: ringing (true: the bell makes sound), highlight, enter, dim. (x, y) is the outline top; the dome is at y + 8, the
  // floor at y + 40. Outline G.bell(x, y).
  function Bell(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b = y + 15;
    if (o.highlight) s += ring(x, y + 40, 18, 18);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 41) + '" rx="14" ry="7" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    s += cyl(x, y + 36, 12, 4, 'slab', { sw: 1.3 }) + cyl(x, b + 2, 4.5, 20, WOOD, { sw: 1.3 }) + cyl(x, b, 17, 3, DARK, { sw: 1.3 });
    s += '<path d="M' + P([x - 14, b - 1]) + ' C' + P([x - 14, b - 21]) + ' ' + P([x + 14, b - 21]) + ' ' + P([x + 14, b - 1]) + ' A14,7 0 0 1 ' + P([x - 14, b - 1]) + ' Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 8.5, b - 4]) + ' C' + P([x - 8, b - 12]) + ' ' + P([x - 4, b - 14]) + ' ' + P([x - 1, b - 14.5]) + '" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2.2" stroke-linecap="round"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(b - 18) + '" r="3" fill="#f7d58c" stroke="' + INK + '" stroke-width="1.3"/>';
    if (o.ringing) s += '<path d="M' + P([x - 19, b - 14]) + ' Q' + P([x - 23, b - 8]) + ' ' + P([x - 20, b - 1]) + ' M' + P([x - 24, b - 18]) + ' Q' + P([x - 30, b - 9]) + ' ' + P([x - 26, b + 2]) + ' M' + P([x + 19, b - 14]) + ' Q' + P([x + 23, b - 8]) + ' ' + P([x + 20, b - 1]) + ' M' + P([x + 24, b - 18]) + ' Q' + P([x + 30, b - 9]) + ' ' + P([x + 26, b + 2]) + '" fill="none" stroke="#d98a1f" stroke-width="1.8" stroke-linecap="round"/>';
    return wrapG('ido-bell', s, o);
  }
  G.bell = function (x, y) { return { x: x, y: y, a: 30, t: 40, parts: [{ hu: 8, hv: 8, t: 40 }] }; };

  // Bench: a bench, long along U, with the people who sit on it. In this course: the wait set of a monitor, the threads
  // that are in wait().
  // o: sit (a list of 'cook' | 'waiter' from the left, 4 at most, default none), highlight, enter, dim. (x, y) is the
  // top-face centre of the seat, floor at y + 18. Outline G.bench(x, y).
  function Bench(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 54, hv = 10, s = '', list = (o.sit || []).slice(0, 4);
    if (o.highlight) s += ring(x, y + 18, hu + 7, hv + 12);
    [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 10), 0); s += prism(c[0], c[1], 3, hv - 2, 14, 'slab', { sdy: 3, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 4, WOOD, { shadow: false });
    list.forEach(function (who, i) {
      var p = Q(x, y, (i - (list.length - 1) / 2) * 26, 1), px = p[0], py = p[1], cook = who === 'cook', shirt = cook ? '#9fd28f' : '#a9cdf2';
      // the legs: over the front edge of the seat, and down
      [5, -3].forEach(function (d) {
        var a = [px + d * .9, py - 2 + d * .45], k = [a[0] - 9, a[1] + 4.5], f = [k[0], k[1] + 11], pth = 'M' + P(a) + ' L' + P(k) + ' L' + P(f);
        s += '<path d="' + pth + '" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round" stroke-linejoin="round"/><path d="' + pth + '" fill="none" stroke="#585e72" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="' + n(f[0] - 1.6) + '" cy="' + n(f[1] + 2) + '" rx="4.2" ry="2.3" fill="' + INK + '"/>';
      });
      s += '<path d="M' + P([px - 9, py]) + ' L' + P([px - 9, py - 15]) + ' C' + P([px - 9, py - 23]) + ' ' + P([px + 9, py - 23]) + ' ' + P([px + 9, py - 15]) + ' L' + P([px + 9, py]) + ' A9,4 0 0 1 ' + P([px - 9, py]) + ' Z" fill="' + shirt + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      if (!cook) s += '<path d="M' + P([px - 6.5, py - 12]) + ' H' + n(px + 4) + ' V' + n(py + 2) + ' H' + n(px - 6.5) + ' Z" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>';
      var hx = px - 1, hy = py - 28, skin = i % 2 ? 'url(#ido-skin-light)' : 'url(#ido-skin-deep)';
      s += '<circle cx="' + n(hx) + '" cy="' + n(hy) + '" r="8" fill="' + skin + '" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(hx - 4.4) + '" cy="' + n(hy + 1.6) + '" r="1" fill="' + INK + '"/><circle cx="' + n(hx + .8) + '" cy="' + n(hy + 1.6) + '" r="1" fill="' + INK + '"/>';
      if (cook) s += '<path d="M' + P([hx - 6.6, hy - 3.6]) + ' V' + n(hy - 9) + ' C' + P([hx - 13, hy - 12]) + ' ' + P([hx - 8, hy - 19]) + ' ' + P([hx - 3.4, hy - 16.6]) + ' C' + P([hx - 1, hy - 21]) + ' ' + P([hx + 4, hy - 20]) + ' ' + P([hx + 4.6, hy - 16.4]) + ' C' + P([hx + 10, hy - 17.6]) + ' ' + P([hx + 12, hy - 11]) + ' ' + P([hx + 6.6, hy - 9]) + ' V' + n(hy - 3.6) + ' Q' + P([hx, hy - 1.4]) + ' ' + P([hx - 6.6, hy - 3.6]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      else s += '<path d="M' + P([hx - 8, hy - .4]) + ' A8,8 0 0 1 ' + P([hx + 8, hy - .4]) + ' Q' + P([hx + 1, hy - 5]) + ' ' + P([hx - 8, hy - .4]) + ' Z" fill="#3b2a20" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    });
    return wrapG('ido-bench', s, o);
  }
  G.bench = function (x, y) { return { x: x, y: y, a: 64, t: 20, hu: 54, hv: 12 }; };

  // Oven: a large oven with a window, a display and two racks. In this course: something that a thread waits for: a slow
  // service, a database, its connection pool. A cook who waits for the oven needs no chopping board.
  // o: dishes (the number of the dishes inside, 0 to 10: two racks of five places), count (a short text on the display,
  //    3 characters at most), limit (a number on a round sign at the side: the largest number of users at one time),
  //    highlight, enter, dim.
  // (x, y) is the top-face centre (54 x 34, 54 high); floor at y + 54. Outline G.oven(x, y).
  function Oven(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 17, h = 54, s = '', k = Math.max(0, Math.min(10, o.dishes || 0));
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, { top: '#dfe4ea', side: '#b4bcc9' }, { sdy: 4, sw: 1.5 });
    var g = '<rect x="' + (-hu + 4) + '" y="3.4" width="' + (o.count != null && o.count !== '' ? 26 : 15) + '" height="13" rx="1.6" fill="#2b2833" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    if (o.count != null && o.count !== '') g += '<text x="-10" y="14.4" class="ido-t-obj" text-anchor="middle" font-size="12.6" font-weight="800" fill="#ffd27a">' + esc(o.count) + '</text>';
    else g += '<path d="M' + (-hu + 8) + ',10 h7" stroke="#ffd27a" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    g += [9.5, 15.5, 21.5].map(function (q) { return '<circle cx="' + q + '" cy="10" r="2.3" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; }).join('');
    g += '<rect x="' + (-hu + 4) + '" y="20" width="' + (2 * hu - 8) + '" height="30" rx="2" fill="#8d96a5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-15,23 H15" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
    g += '<rect x="' + (-hu + 8) + '" y="26.4" width="' + (2 * hu - 16) + '" height="21" rx="1.6" fill="' + (k ? '#f5a34a' : '#4a4552') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += '<path d="M' + (-hu + 9) + ',36.4 H' + (hu - 9) + ' M' + (-hu + 9) + ',46 H' + (hu - 9) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"' + NS + '/>';
    for (var i = 0; i < k; i++) g += '<path d="M' + n(-18.4 + (i % 5) * 7.5) + ',' + (i < 5 ? 36 : 45.6) + ' a3.3,5 0 0 1 6.6,0 Z" fill="#fbe3c0" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="0" cy="23" r="11.5" fill="#fff" stroke="#d8443b" stroke-width="4"/><circle cx="0" cy="23" r="13.5" fill="none" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(0, 27.8, o.limit, 13.5, { weight: 800, max: 17 }) + '</g>';
    return wrapG('ido-oven', s, o);
  }
  G.oven = function (x, y) { return { x: x, y: y, a: 44, t: 54, hu: 27, hv: 17 }; };

  // Chef: the cook of the object Cook with no station, on the floor level of Person and Waiter. In this course: a consumer
  // thread next to a Waiter, its producer.
  // o: shirt, skin, hair, glasses, face, highlight, enter, dim. (x, y) is the centre of the body, floor at y + 40.
  // Outline G.chef(x, y).
  function Chef(o) {
    o = o || {};
    return wrapG('ido-chef', Cook({ x: o.x, y: o.y + 38, station: 'none', shirt: o.shirt, skin: o.skin, hair: o.hair, glasses: o.glasses, face: o.face, highlight: o.highlight }), o);
  }
  G.chef = function (x, y) { return { x: x, y: y, a: 52, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };

  // OrderScreen: the screen over the counter of a takeaway, with the number of a ticket and one word of state. In this
  // course: a Future and its state.
  // o: ticket (2 characters at most), word (the state, 9 characters at most, e.g. 'CANCELLED'), tone ('amber' default |
  //    'green' | 'red' | 'grey': the colour of the word), highlight, enter, dim.
  // (x, y) is the top-face centre of the screen; its face is along U; floor at y + 74. Outline G.orderScreen(x, y).
  function OrderScreen(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 3, h = 54, s = '';
    var C = { amber: '#ffd27a', green: '#8be09a', red: '#ff9a8f', grey: '#cfd3dc' };
    if (o.highlight) s += ring(x, y + 74, hu + 5, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h, e * (hu - 8), 0); s += prism(c[0], c[1] + 16, 5, 9, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(c[0], c[1], 2, 2, 17, DARK, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, h, DARK, { shadow: false, sw: 1.4 });
    var g = '<rect x="' + (-hu + 3) + '" y="3" width="' + (2 * hu - 6) + '" height="48" rx="2" fill="#1c1a24" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    if (o.ticket != null && o.ticket !== '') g += '<text x="0" y="25" class="ido-t-obj" text-anchor="middle" font-size="21" font-weight="800" fill="#fff">' + esc(o.ticket) + '</text>';
    g += '<path d="M' + (-hu + 8) + ',30.6 H' + (hu - 8) + '" stroke="#fff" stroke-opacity=".3" stroke-width="1"' + NS + '/>';
    if (o.word) g += '<text x="0" y="43.6" class="ido-t-obj" text-anchor="middle" font-size="12.2" font-weight="800" fill="' + (C[o.tone] || C.amber) + '">' + esc(o.word) + '</text>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-orderscreen', s, o);
  }
  G.orderScreen = function (x, y) { return { x: x, y: y, a: 45, t: 74, parts: [{ hu: 42, hv: 3, t: 54 }] }; };

  // Hob: a wide hob with six places for pots, and a kitchen timer that can stand in the last place. In this course: the
  // coroutines of one cook, and the timer that resumes them.
  // o: pots (a list for the places, 6 at most, the back row from the left first: 'boil' steam | 'still' a lid | 'burnt'
  //    dark smoke | '' an empty place), timer ('set' | 'ring': a timer in the last place), highlight, enter, dim.
  // (x, y) is the top-face centre (64 x 44, 26 high); floor at y + 26. Outline G.hob(x, y).
  function Hob(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 22, h = 26, s = '', list = (o.pots || []).slice(0, 6);
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, 'slab', { sdy: 4, sw: 1.5 });
    var g = '';
    [-20, 0, 20].forEach(function (u) { g += '<circle cx="' + u + '" cy="13" r="4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M' + u + ',13 V9.8" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>'; });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 1.5, hu - 3, hv - 3, 1.5, DARK, { shadow: false, sw: 1 });
    for (var i = 0; i < 6; i++) {
      var u = (i % 3 - 1) * 19, v = i < 3 ? 10 : -10, c = Q(x, y - 1.5, u, v), kind = list[i];
      if (i === 5 && o.timer) {
        var r = o.timer === 'ring', b = Q(x, y - 1.5, u, v, 3);
        s += cyl(b[0], b[1], 7.4, 3, DARK, { shadow: false, sw: 1.1 }) + '<path d="M' + P([b[0] - 7, b[1]]) + ' C' + P([b[0] - 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1]]) + ' A7,3.5 0 0 1 ' + P([b[0] - 7, b[1]]) + ' Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([b[0], b[1] - 11.4]) + ' v-4 M' + P([b[0] - 3.4, b[1] - 15]) + ' h6.8" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/><path d="M' + P([b[0] - 3.6, b[1] - 4]) + ' q1,-4 3.4,-4.8" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.8" stroke-linecap="round"/>';
        if (r) s += '<path d="M' + P([b[0] - 9, b[1] - 15]) + ' q-4,4 -2.4,9 M' + P([b[0] + 9, b[1] - 15]) + ' q4,4 2.4,9 M' + P([b[0] - 14, b[1] - 18]) + ' q-5.6,6 -3,13 M' + P([b[0] + 14, b[1] - 18]) + ' q5.6,6 3,13" fill="none" stroke="#d98a1f" stroke-width="1.8" stroke-linecap="round"/>';
        continue;
      }
      if (!kind) { s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="8" ry="4" fill="none" stroke="#8d86a0" stroke-width="1.3"/>'; continue; }
      var t = [c[0], c[1] - 11], burnt = kind === 'burnt';
      s += '<path d="M' + P([t[0] - 13, t[1] + 2.4]) + ' h26" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      s += cyl(t[0], t[1], 9.4, 11, burnt ? DARK : { top: '#e8edf3', side: '#b9c6d6' }, { shadow: false, sw: 1.3 });
      s += '<ellipse cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" rx="7.4" ry="3.6" fill="' + (burnt ? '#1d1a22' : kind === 'still' ? '#cfd9e4' : '#f0a04b') + '" stroke="' + INK + '" stroke-width="1"/>';
      if (kind === 'still') s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 1.6) + '" r="2" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1"/>';
      else s += '<path d="M' + P([t[0] - 3, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7 M' + P([t[0] + 3.4, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 2.4 : 1.7) + '" stroke-linecap="round"/>';
    }
    return wrapG('ido-hob', s, o);
  }
  G.hob = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 32, hv: 22 }; };

  // RecipeBook: an open recipe book that stands on a wooden rest, with its pages along U. In this course: the steps of a
  // suspend function; the red bookmark is its continuation.
  // o: mark (the text on the bookmark: the number of the next step, 2 characters at most; none: no bookmark), highlight,
  //    enter, dim. (x, y) is the top edge of the book; floor at y + 46. Outline G.recipeBook(x, y).
  function RecipeBook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 3, h = 40, s = '', m = o.mark != null && o.mark !== '';
    if (o.highlight) s += ring(x, y + h + 6, hu + 7, 17);
    s += prism(x, y + h, hu - 6, 10, 6, WOOD, { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, hv, h, { top: '#e08a7d', side: '#c9584a' }, { shadow: false, sw: 1.4 });
    var g = '<path d="M-29,4 Q-15,0.6 0,4.6 Q15,0.6 29,4 V36 Q15,32.6 0,36.6 Q-15,32.6 -29,36 Z" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/><path d="M0,4.6 V36.6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    g += '<circle cx="-15" cy="12.4" r="5.4" fill="#f0a04b" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-22.6,12.4 h2 M-9.4,12.4 h2" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    g += '<path d="M-25,22 H-5 M-25,26.4 H-5 M-25,30.8 H-11 M' + (m ? '19' : '5') + ',10 H25 M' + (m ? '19' : '5') + ',15 H25 M' + (m ? '19' : '5') + ',20 H25 M' + (m ? '19' : '5') + ',25 H25 M5,30.4 H19" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"' + NS + '/>';
    if (m) g += '<path d="M3,-7 H17 V26 L10,21 L3,26 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><circle cx="10" cy="10.6" r="6.4" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(10, 15, o.mark, 12.6, { weight: 800, max: 11 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-recipebook', s, o);
  }
  G.recipeBook = function (x, y) { return { x: x, y: y, a: 36, t: 46, parts: [{ hu: 32, hv: 3, t: 40 }, { z: 40, hu: 26, hv: 10, t: 6 }] }; };

  // Telephone: a telephone on a small table. In this course: a call to a library or a service, and its callback.
  // o: state 'down' (default) | 'ring' (the callback comes) | 'up' (no receiver: somebody is on the line), highlight,
  //    enter, dim. (x, y) is the top-face centre of the telephone; floor at y + 38. Outline G.telephone(x, y).
  function Telephone(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', RED = { top: '#8fbbe8', side: '#5d8fc7' };
    if (o.highlight) s += ring(x, y + 38, 28, 24);
    [[-15, 11], [-15, -11], [15, 11], [15, -11]].forEach(function (q) { var c = Q(x, y + 14, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 24, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 11, 20, 16, 4, WOOD, { sw: 1.3 });
    s += prism(x, y, 13, 10, 11, RED, { shadow: false, sw: 1.4 });
    var g = '<circle cx="0" cy="2" r="5.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="0" cy="2" r="1.7" fill="' + INK + '"/>';
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    if (o.state !== 'up') {
      var a = Q(x, y, -14, 5, 6), b = Q(x, y, 14, 5, 6), lift = o.state === 'ring' ? 4 : 0;
      s += '<path d="M' + P([a[0], a[1] - lift]) + ' L' + P([b[0], b[1] - lift]) + '" stroke="' + INK + '" stroke-width="9" stroke-linecap="round"/><path d="M' + P([a[0], a[1] - lift]) + ' L' + P([b[0], b[1] - lift]) + '" stroke="#5d8fc7" stroke-width="6.2" stroke-linecap="round"/>';
      [a, b].forEach(function (p) { s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1] + 2.4 - lift) + '" rx="6.6" ry="4.4" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.3"/>'; });
    }
    if (o.state === 'ring') s += '<path d="M' + P([x - 22, y - 22]) + ' q-5,7 -2.4,15 M' + P([x - 28, y - 25]) + ' q-7,10 -3.4,21 M' + P([x + 22, y - 18]) + ' q5,7 2.4,15 M' + P([x + 28, y - 21]) + ' q7,10 3.4,21" fill="none" stroke="#d98a1f" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-telephone', s, o);
  }
  G.telephone = function (x, y) { return { x: x, y: y, a: 18, t: 38, hu: 20, hv: 16 }; };

  // Stall: a market stall with a striped awning and a crate of tomatoes. In this course: a slow service that does its own
  // work while a coroutine waits for it.
  // o: mat (the colour of the stripes, default red), answer (true: a green price tag hangs at the front), closed (true: the
  //    shutter is down, a red sign: the call fails), highlight, enter, dim.
  // (x, y) is the centre of the awning; floor at y + 56. Outline G.stall(x, y).
  function Stall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 18, s = '', col = o.mat || '#e5534b';
    if (o.highlight) s += ring(x, y + 56, hu + 7, hv + 8);
    [[-hu + 4, hv - 3], [hu - 4, hv - 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 50, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 36, hu - 2, hv - 4, 20, WOOD, { sdy: 4, sw: 1.4 });
    if (!o.closed) {
      var c0 = Q(x, y + 36, 0, 0); s += prism(c0[0], c0[1] - 5, hu - 7, hv - 8, 5, { top: '#b98a52', side: '#9a6f3f' }, { shadow: false, sw: 1.2 });
      for (var r = 0; r < 2; r++) for (var i = 0; i < 5; i++) { var t = Q(x, y + 30, -15 + i * 7.5, 4 - r * 8); s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 2) + '" r="4.5" fill="#e8604c" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([t[0] - 1.6, t[1] - 5.4]) + ' h3.2" stroke="#3f7d3a" stroke-width="2" stroke-linecap="round"/>'; }
    }
    [[-hu + 4, -hv + 3], [hu - 4, -hv + 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 50, WOOD, { shadow: false, sw: 1.1 }); });
    if (o.closed) s += '<g transform="' + onLeft(x, y + 8, hv - 3) + '"><rect x="' + (-hu + 4) + '" y="0" width="' + (2 * hu - 8) + '" height="30" fill="#c9c4bc" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-22,6 H22 M-22,12 H22 M-22,18 H22 M-22,24 H22" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/><circle cx="0" cy="15" r="10.5" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><rect x="-6.4" y="12.8" width="12.8" height="4.4" rx="1" fill="#fff"/></g>';
    // the awning: a flat roof with stripes and a scalloped front edge
    s += prism(x, y, hu + 3, hv + 3, 6, { top: '#fffaf2', side: '#e9dfd2' }, { shadow: false, sw: 1.4 });
    var g = ''; for (var k = 0; k < 4; k++) g += '<rect x="' + n(-hu - 3 + k * 2 * 7.75) + '" y="' + (-hv - 3) + '" width="7.75" height="' + (2 * hv + 6) + '" fill="' + col + '"/>';
    s += '<g transform="' + onTop(x, y) + '">' + g + '<rect x="' + (-hu - 3) + '" y="' + (-hv - 3) + '" width="' + (2 * hu + 6) + '" height="' + (2 * hv + 6) + '" fill="none" stroke="' + INK + '" stroke-width="1.4"' + NS + '/></g>';
    var e = ''; for (var j = 0; j < 8; j++) e += '<path d="M' + n(-hu - 3 + j * 7.75) + ',0 h7.75 v8 a3.875,4 0 0 1 -7.75,0 Z" fill="' + (j % 2 ? '#fffaf2' : col) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv + 3) + '">' + e + '</g>';
    if (o.answer) s += '<g transform="' + onLeft(x, y + 6, hv + 3) + '"><path d="M-9,13 H15 V30 H-9 L-15,21.5 Z" fill="#5fae52" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/><path d="M-4,21.6 L1,26 L10,16.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
    return wrapG('ido-stall', s, o);
  }
  G.stall = function (x, y) { return { x: x, y: y, a: 20, t: 56, hu: 31, hv: 21 }; };

  // DinnerTable: a table with a cloth, for the plates of one course, or for a note that all persons in the kitchen can
  // read. In this course: a scope that ends when each child is done, or the place of a cancel.
  // o: plates (a list, 4 at most: 'empty' | 'full' | 'cover' a silver lid), note (a short word on a red card, 5 characters
  //    at most), highlight, enter, dim. (x, y) is the top-face centre (56 x 44, 24 high); floor at y + 24.
  // Outline G.dinnerTable(x, y).
  function DinnerTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 22, s = '', list = (o.plates || []).slice(0, 4);
    if (o.highlight) s += ring(x, y + 24, hu + 8, hv + 8);
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 2.4, 2.4, 18, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, 9, { top: '#fffaf2', side: '#dfe7f1' }, { sdy: 16, sw: 1.4 });
    list.forEach(function (k, i) {
      var c = Q(x, y, i % 2 ? 13 : -13, i < 2 ? 10 : -10), e = function (dy, rx, ry, f, w) { return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - dy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + w + '"/>'; };
      if (!k) return;
      s += e(0, 11, 5.4, '#c9d6e6', 1.2) + e(1.4, 11, 5.4, '#f7fafd', 1.2) + e(1.4, 7, 3.3, '#e3eaf3', .9);
      if (k === 'full') s += '<path d="M' + P([c[0] - 6, c[1] - 1.6]) + ' q1,-7 6,-7 t6,7 q-6,3 -12,0 Z" fill="#f0a04b" stroke="' + INK + '" stroke-width="1.1"/><circle cx="' + n(c[0] + 2.4) + '" cy="' + n(c[1] - 6.4) + '" r="2.2" fill="#6aa84f" stroke="' + INK + '" stroke-width=".9"/>';
      if (k === 'cover') s += '<path d="M' + P([c[0] - 8.6, c[1] - 1.4]) + ' C' + P([c[0] - 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 1.4]) + ' A8.6,4 0 0 1 ' + P([c[0] - 8.6, c[1] - 1.4]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 12.8) + '" r="2" fill="#efb041" stroke="' + INK + '" stroke-width="1"/>';
    });
    if (o.note) {
      var b = Q(x, y, 0, 0); s += prism(b[0], b[1] - 2, 6, 5, 2, DARK, { shadow: false, sw: 1 });
      s += '<g transform="' + onLeft(b[0], b[1] - 26, 0) + '"><rect x="-21" y="0" width="42" height="24" rx="2" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"' + NS + '/><rect x="-18.4" y="2.6" width="36.8" height="18.8" rx="1.2" fill="#fff" stroke="' + INK + '" stroke-width=".8"' + NS + '/>' + txt(0, 16.8, o.note, 13, { weight: 800, max: 33 }) + '</g>';
    }
    return wrapG('ido-dinnertable', s, o);
  }
  G.dinnerTable = function (x, y) { return { x: x, y: y, a: 26, t: 24, hu: 28, hv: 22 }; };

  // Trolley: a serving trolley with three places for dishes. In this course: a node of the job tree that waits for its
  // children.
  // o: dishes (a list of 3: 'cover' a dish under a silver lid, '' an empty place), off (true: a red no-entry sign: the
  //    course is cancelled), highlight, enter, dim.
  // (x, y) is the top-face centre (64 x 30, 34 high); floor at y + 38. Outline G.trolley(x, y).
  function Trolley(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 15, s = '', list = o.dishes || [];
    if (o.highlight) s += ring(x, y + 38, hu + 8, hv + 8);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 39) + '" rx="40" ry="17" fill="' + SHADOW + '" opacity=".18" filter="url(#ido-blur-md)"/>';
    var legs = [[-hu + 3, hv - 3], [hu - 3, hv - 3], [-hu + 3, -hv + 3], [hu - 3, -hv + 3]];
    var leg = function (q) { var c = Q(x, y + 4, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 28, 'slab', { shadow: false, sw: 1.1 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 31) + '" rx="3.4" ry="4" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.2"/>'; };
    leg(legs[0]); leg(legs[1]);
    s += prism(x, y + 22, hu - 2, hv - 2, 3, WOOD, { shadow: false, sw: 1.2 });
    leg(legs[2]); leg(legs[3]);
    s += prism(x, y, hu, hv, 5, WOOD, { shadow: false, sw: 1.4 });
    [-20, 0, 20].forEach(function (u, i) {
      var c = Q(x, y, u, 0);
      s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="11" ry="5.4" fill="' + (list[i] ? '#f7fafd' : 'none') + '" stroke="' + INK + '" stroke-opacity="' + (list[i] ? 1 : .35) + '" stroke-width="1.2"' + (list[i] ? '' : ' stroke-dasharray="2.4 2.4"') + '/>';
      if (list[i]) s += '<path d="M' + P([c[0] - 9, c[1] - .6]) + ' C' + P([c[0] - 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - .6]) + ' A9,4.2 0 0 1 ' + P([c[0] - 9, c[1] - .6]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 13.6) + '" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([c[0] - 5.4, c[1] - 4]) + ' q.6,-5 4,-6.6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>';
    });
    if (o.off) { var b = Q(x, y, 0, 0); s += '<path d="M' + P([b[0], b[1]]) + ' v-12" stroke="' + INK + '" stroke-width="2.4"/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 22) + '" r="11" fill="#d8443b" stroke="' + INK + '" stroke-width="1.4"/><rect x="' + n(b[0] - 6.6) + '" y="' + n(b[1] - 24.2) + '" width="13.2" height="4.4" rx="1" fill="#fff"/>'; }
    return wrapG('ido-trolley', s, o);
  }
  G.trolley = function (x, y) { return { x: x, y: y, a: 42, t: 38, hu: 32, hv: 15 }; };

  // Burner: a small stove with one large pot. In this course: one coroutine, a child in the job tree.
  // o: state 'on' (default: flames and steam) | 'off' (no flame, a lid) | 'burnt' (red smoke) | 'done' (a green tick: the
  //    child is complete), mat (the pot: a colour pair), highlight, enter, dim.
  // (x, y) is the top-face centre (40 x 40, 24 high); floor at y + 24. Outline G.burner(x, y).
  function Burner(o) {
    o = o || {}; var x = o.x, y = o.y, h = 24, s = '', st = o.state || 'on', burnt = st === 'burnt', on = st === 'on' || burnt;
    if (o.highlight) s += ring(x, y + h, 27, 27);
    s += prism(x, y, 20, 20, h, 'slab', { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 20) + '"><circle cx="-9" cy="11" r="4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-9,11 ' + (on ? 'L-6.4,8.6' : 'V7.8') + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><path d="M2,11 H12" stroke="' + (on ? '#e5534b' : '#a49daa') + '" stroke-width="3" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y - 1.5, 17.5, 17.5, 1.5, DARK, { shadow: false, sw: 1 });
    if (on) [-9, -3, 3, 9].forEach(function (d) { s += '<path d="M' + P([x + d - 2.6, y + 3 - Math.abs(d) * .25]) + ' q2.6,-8 2.6,-8 q0,0 2.6,8 Z" fill="' + (burnt ? '#e5534b' : '#efb041') + '" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>'; });
    var ty = y - 20, pot = burnt ? DARK : o.mat || { top: '#e8edf3', side: '#9fb6d0' };
    s += '<path d="M' + P([x - 19, ty + 4]) + ' h38" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/>';
    s += cyl(x, ty, 14, 17, pot, { shadow: false, sw: 1.5 });
    if (on) {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty) + '" rx="11.4" ry="5.6" fill="' + (burnt ? '#1d1a22' : '#f0a04b') + '" stroke="' + INK + '" stroke-width="1.1"/>';
      s += '<path d="M' + P([x - 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty - 8]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    } else {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty - .6) + '" rx="14" ry="6.8" fill="#dbe3ec" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(x) + '" cy="' + n(ty - 3.4) + '" r="3" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.1"/>';
      if (st === 'done') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 17) + '" r="9.4" fill="#5fae52" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 4.4, ty - 17]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    }
    return wrapG('ido-burner', s, o);
  }
  G.burner = function (x, y) { return { x: x, y: y, a: 48, t: 24, hu: 20, hv: 20 }; };

  // House: the small house of a neighbour, with a chimney. In this course: work outside the job tree, which nobody here
  // can see or stop (GlobalScope).
  // o: smoke (true: a pot still cooks in the house), highlight, enter, dim.
  // (x, y) is the centre of the walls at their top; floor at y + 34, the ridge at y - 26. Outline G.house(x, y).
  function House(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 21, h = 34, s = '', WALL = { top: '#f3e3c8', side: '#e0c79d' };
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, WALL, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-20,34 V13 H-7 V34 Z" fill="#8a5a3c" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-10" cy="24" r="1.4" fill="#efb041"/><rect x="2" y="10" width="17" height="13" rx="1" fill="' + (o.smoke ? '#ffd27a' : '#9fb3c4') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M10.5,10 V23 M2,16.5 H19" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    // the roof: the ridge is along U
    var ov = 5, r0 = Q(x, y, -hu - ov, 0, 26), r1 = Q(x, y, hu + ov, 0, 26), f0 = Q(x, y, -hu - ov, -hv - ov, -3), f1 = Q(x, y, hu + ov, -hv - ov, -3), b1 = Q(x, y, hu + ov, hv + ov, -3), b0 = Q(x, y, -hu - ov, hv + ov, -3);
    s += '<path d="' + poly([r0, r1, b1, b0]) + '" fill="#b94a3e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="' + poly([Q(x, y, hu, -hv, 0), Q(x, y, hu, hv, 0), Q(x, y, hu, 0, 23)]) + '" fill="#d3b482" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += '<path d="' + poly([r0, r1, f1, f0]) + '" fill="#e07060" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    [1, 2].forEach(function (k) { var a = [r0[0] + (f0[0] - r0[0]) * k / 3, r0[1] + (f0[1] - r0[1]) * k / 3], b = [r1[0] + (f1[0] - r1[0]) * k / 3, r1[1] + (f1[1] - r1[1]) * k / 3]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.1"/>'; });
    var c = Q(x, y, -14, -6, 36); s += prism(c[0], c[1], 5, 5, 16, { top: '#c98a6a', side: '#a8674a' }, { shadow: false, sw: 1.3 });
    if (o.smoke) s += '<path d="M' + P([c[0], c[1] - 4]) + ' q-6,-5 0,-10 t0,-10 t4,-8" fill="none" stroke="#a39aa8" stroke-width="3.4" stroke-linecap="round"/>';
    return wrapG('ido-house', s, o);
  }
  G.house = function (x, y) { return { x: x, y: y, a: 48, t: 34, hu: 27, hv: 21 }; };

  // HelperRow: three helpers in a row, behind a counter with cutting boards or on a bench. In this course: the threads of
  // a dispatcher: the boards are Dispatchers.Default, the bench is Dispatchers.IO.
  // o: place 'boards' (default) | 'bench', people (a list of 3: 'chop' | 'wait' with a red clock over the head | 'idle' | ''
  //    an empty place), limit (a number on a round sign at the side, 3 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the counter or of the seat (76 x 26); floor at y + 24. Outline G.helperRow(x, y).
  function HelperRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 13, h = 24, s = '', bench = o.place === 'bench', list = o.people || ['idle', 'idle', 'idle'];
    var SKIN = ['deep', 'light', 'mid'], HAIR = ['#1f1a17', '#a5632f', '#3b2a20'], SHIRT = ['#9fd28f', '#f3c48f', '#a9cdf2'];
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    var body = function (i, px, py) {
      var who = list[i], t = '', hx = px - 1, hy = py - 27;
      t += '<path d="M' + P([px - 9, py]) + ' L' + P([px - 9, py - 14]) + ' C' + P([px - 9, py - 22]) + ' ' + P([px + 9, py - 22]) + ' ' + P([px + 9, py - 14]) + ' L' + P([px + 9, py]) + ' A9,4 0 0 1 ' + P([px - 9, py]) + ' Z" fill="' + SHIRT[i] + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      t += '<circle cx="' + n(hx) + '" cy="' + n(hy) + '" r="8" fill="url(#ido-skin-' + SKIN[i] + ')" stroke="' + INK + '" stroke-width="1.4"/>';
      var e = who === 'wait' ? 2.4 : -2;
      t += '<circle cx="' + n(hx + e - 2.6) + '" cy="' + n(hy + (who === 'wait' ? .4 : 2)) + '" r="1" fill="' + INK + '"/><circle cx="' + n(hx + e + 2.6) + '" cy="' + n(hy + (who === 'wait' ? .4 : 2)) + '" r="1" fill="' + INK + '"/>';
      t += '<path d="M' + P([hx - 8, hy - .4]) + ' A8,8 0 0 1 ' + P([hx + 8, hy - .4]) + ' Q' + P([hx + 1, hy - 5]) + ' ' + P([hx - 8, hy - .4]) + ' Z" fill="' + HAIR[i] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
      if (who === 'wait') t += '<circle cx="' + n(hx) + '" cy="' + n(hy - 17) + '" r="6.6" fill="#fff" stroke="#d8443b" stroke-width="2.2"/><path d="M' + P([hx, hy - 20.6]) + ' v3.8 h2.8" fill="none" stroke="#d8443b" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/>';
      return t;
    };
    var spot = function (i, v) { return Q(x, y, (i - 1) * 25, v); };
    if (bench) {
      [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 8), 0); s += prism(c[0], c[1], 3, hv - 3, 20, 'slab', { sdy: 3, sw: 1.2 }); });
      s += prism(x, y, hu, hv, 4, WOOD, { shadow: false, sw: 1.4 });
      for (var i = 0; i < 3; i++) if (list[i]) {
        var p = spot(i, 2), L = '';
        [5, -3].forEach(function (d) {
          var a = [p[0] + d * .9, p[1] - 2 + d * .45], k = [a[0] - 10, a[1] + 5], f = [k[0], k[1] + 14], pth = 'M' + P(a) + ' L' + P(k) + ' L' + P(f);
          L += '<path d="' + pth + '" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round" stroke-linejoin="round"/><path d="' + pth + '" fill="none" stroke="#585e72" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/><ellipse cx="' + n(f[0] - 1.6) + '" cy="' + n(f[1] + 2) + '" rx="4.2" ry="2.3" fill="' + INK + '"/>';
        });
        s += L + body(i, p[0], p[1]);
      }
    } else {
      for (var j = 0; j < 3; j++) if (list[j]) { var q = spot(j, 19); s += body(j, q[0], q[1] + 2); }
      s += prism(x, y, hu, hv, h, WOOD, { sdy: 4, sw: 1.5 });
      for (var b = 0; b < 3; b++) {
        var c = spot(b, 0); s += prism(c[0], c[1] - 2, 10, 9, 2, { top: '#f7e8c8', side: '#d9bd8c' }, { shadow: false, sw: 1.1 });
        if (list[b] === 'chop') [[-4, 3], [0, 3], [4, 3], [-4, -2], [0, -2]].forEach(function (z) { var r = Q(c[0], c[1] - 2, z[0], z[1]); s += '<ellipse cx="' + n(r[0]) + '" cy="' + n(r[1] - .8) + '" rx="2.2" ry="1.3" fill="#f08a3c" stroke="' + INK + '" stroke-width=".8"/>'; });
        var k0 = Q(c[0], c[1] - 2, 7, -6), k1 = Q(c[0], c[1] - 2, 7, 2), k2 = Q(c[0], c[1] - 2, 7, 6.6);
        s += '<path d="M' + P(k0) + ' L' + P(k1) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + P(k0) + ' L' + P(k1) + '" stroke="#dfe5ec" stroke-width="1.7" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>';
      }
    }
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 15.6 : 12.6) + '" fill="#fff" stroke="#d8443b" stroke-width="3.6"/><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 17.4 : 14.4) + '" fill="none" stroke="' + INK + '" stroke-width="1"/>' + txt(2, 15.6, o.limit, 12.8, { weight: 800, max: String(o.limit).length > 2 ? 27 : 20 }) + '</g>';
    return wrapG('ido-helperrow', s, o);
  }
  G.helperRow = function (x, y) { return { x: x, y: y, a: 50, t: 24, hu: 38, hv: 13 }; };

  // FrontDoor: a front door in its frame, with a mat. In this course: the place where the answer of a slow system comes
  // in. A helper who waits for it blocks a thread.
  // o: open (true: the door is open), parcel (true: a parcel on the mat), highlight, enter, dim.
  // (x, y) is the top edge of the frame; its face is along U; floor at y + 66. Outline G.frontDoor(x, y).
  function FrontDoor(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 3, h = 66, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, 20);
    s += prism(x, y, hu, hv, h, { top: '#e8d4b4', side: '#d0b083' }, { sdy: 4, sw: 1.5 });
    var g = '<rect x="-16" y="7" width="32" height="' + (h - 7) + '" fill="' + (o.open ? '#ffe9b8' : '#4f8f6b') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (!o.open) g += '<rect x="-11" y="12" width="22" height="16" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M0,12 V28" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-11" y="35" width="22" height="18" rx="1" fill="none" stroke="' + INK + '" stroke-opacity=".55" stroke-width="1.1"' + NS + '/><circle cx="12" cy="36" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) { var a = Q(x, y + 7, -16, -hv), b = Q(x, y + 7, -16, -hv - 24); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 7], [a[0], a[1] + h - 7]]) + '" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><circle cx="' + n(b[0] + 5) + '" cy="' + n(b[1] + 26) + '" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width="1"/>'; }
    var m = Q(x, y + h, 0, -14); s += '<path d="' + poly([Q(m[0], m[1], -15, -7), Q(m[0], m[1], -15, 7), Q(m[0], m[1], 15, 7), Q(m[0], m[1], 15, -7)]) + '" fill="#b98a6a" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    if (o.parcel) { var q = Q(x, y + h, 2, -14, 13); s += prism(q[0], q[1], 9, 8, 13, { top: '#f3d3a4', side: '#dcae72' }, { shadow: false, sw: 1.3 }) + '<path d="M' + P(Q(q[0], q[1], 0, -8)) + ' L' + P(Q(q[0], q[1], 0, 8)) + '" stroke="#e5534b" stroke-width="2.4"/>'; }
    return wrapG('ido-frontdoor', s, o);
  }
  G.frontDoor = function (x, y) { return { x: x, y: y, a: 14, t: 66, parts: [{ hu: 22, hv: 3, t: 66 }] }; };

  // NotedDish: a dish under a lid on a small table, with a paper note at its front. In this course: a coroutine and its
  // context, which travels with it.
  // o: note (a short word on the note, 5 characters at most; none: lines), mat (the table), highlight, enter, dim.
  // (x, y) is the top-face centre of the table (40 x 36, 26 high); floor at y + 26. Outline G.notedDish(x, y).
  function NotedDish(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 26, 28, 26);
    s += prism(x, y, 20, 18, 26, o.mat || 'slab', { sdy: 4, sw: 1.5 });
    var cy = y - 2;
    s += '<ellipse cx="' + n(x) + '" cy="' + n(cy + 1.6) + '" rx="20" ry="9.4" fill="#c9d6e6" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(x) + '" cy="' + n(cy) + '" rx="20" ry="9.4" fill="#f7fafd" stroke="' + INK + '" stroke-width="1.3"/>';
    s += '<path d="M' + P([x - 15.6, cy - .6]) + ' C' + P([x - 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - .6]) + ' A15.6,7.2 0 0 1 ' + P([x - 15.6, cy - .6]) + ' Z" fill="#cfd9e4" stroke="' + INK + '" stroke-width="1.6"/><circle cx="' + n(x) + '" cy="' + n(cy - 21.6) + '" r="3" fill="#efb041" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([x - 9.6, cy - 6]) + ' q1,-8.4 7,-10.6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
    var g = '<rect x="-17.4" y="3" width="36" height="20" rx="1.4" fill="' + PAPER.top + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cx="0.6" cy="3.6" r="2" fill="#e5534b" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += o.note != null && o.note !== '' ? txt(.6, 18, o.note, 13, { weight: 800, max: 31 }) : '<path d="M-12,10.6 H13 M-12,15 H13 M-12,19 H4" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 18) + '">' + g + '</g>';
    return wrapG('ido-noteddish', s, o);
  }
  G.notedDish = function (x, y) { return { x: x, y: y, a: 28, t: 26, hu: 20, hv: 18 }; };

  // LentilTable: a helper at a table with a sack of lentils and a bowl of stones. In this course: a calculation with no
  // pause in it, a loop that reads its job only when you put a check in it.
  // o: sack 'full' (default) | 'half' | 'empty', stones (0 to 5 in the bowl, default 2), skin, hair, glasses, face, shirt
  //    (default blue), highlight, enter, dim.
  // (x, y) is the top-face centre of the table (40 x 32, 22 high); floor at y + 22. Outline G.lentilTable(x, y).
  function LentilTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 20, hv = 16, h = 22, s = '', k = o.sack || 'full', py = y - 38;
    if (o.highlight) s += ring(x, y + h - 2, hu + 10, hv + 10);
    s += D.Person({ x: x, y: py, role: 'person', shirt: o.shirt || 'blue', skin: o.skin || 'deep', hair: o.hair || '#1f1a17', glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, hu, hv, h, WOOD, { sdy: 3, sw: 1.5 });
    var a = Q(x, y, -9, 3), top = k === 'full' ? 19 : k === 'half' ? 14 : 8, ax = a[0], ay = a[1];
    s += '<path d="M' + P([ax - 10, ay - 1]) + ' C' + P([ax - 15, ay - top * .5]) + ' ' + P([ax - 10, ay - top + 2]) + ' ' + P([ax - 9, ay - top]) + ' L' + P([ax + 9, ay - top]) + ' C' + P([ax + 10, ay - top + 2]) + ' ' + P([ax + 15, ay - top * .5]) + ' ' + P([ax + 10, ay - 1]) + ' A10.5,5 0 0 1 ' + P([ax - 10, ay - 1]) + ' Z" fill="#d9bd8c" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += '<ellipse cx="' + n(ax) + '" cy="' + n(ay - top) + '" rx="10" ry="4.6" fill="#f3e3c2" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(ax) + '" cy="' + n(ay - top + .6) + '" rx="7.4" ry="3.1" fill="' + (k === 'empty' ? '#8a7350' : '#b5582a') + '" stroke="' + INK + '" stroke-width=".9"/>';
    if (k !== 'empty') [[-3.6, 0], [0, -1.2], [3.6, .2], [.4, 1.5]].forEach(function (q) { s += '<circle cx="' + n(ax + q[0]) + '" cy="' + n(ay - top + .5 + q[1]) + '" r="1" fill="#f0a04b"/>'; });
    var b = Q(x, y, 9, -2), m = Math.max(0, Math.min(5, o.stones == null ? 2 : o.stones));
    s += '<path d="M' + P([b[0] - 8.6, b[1] - 6]) + ' C' + P([b[0] - 7, b[1] + 3.4]) + ' ' + P([b[0] + 7, b[1] + 3.4]) + ' ' + P([b[0] + 8.6, b[1] - 6]) + ' Z" fill="#8fb6e0" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 6) + '" rx="8.6" ry="3.8" fill="#e9f1fa" stroke="' + INK + '" stroke-width="1.3"/>';
    [[-3, .2], [2.6, .6], [0, -1], [4.6, -.6], [-5, -.6]].slice(0, m).forEach(function (q) { s += '<circle cx="' + n(b[0] + q[0]) + '" cy="' + n(b[1] - 6.4 + q[1]) + '" r="1.7" fill="#8d8894" stroke="' + INK + '" stroke-width=".7"/>'; });
    return wrapG('ido-lentiltable', s, o);
  }
  G.lentilTable = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 20, hv: 16 }; };

  // BakeTray: a baking tray on a wire stand. In this course: one child of a scope, with a result of its own.
  // o: what 'cookies' (default) | 'scones' | 'muffins' | 'cake', state 'baking' (default: steam) | 'baked' (a green check)
  //    | 'burnt' (black, red smoke) | 'stopped' (pale, a red no-entry sign: cancelled), highlight, enter, dim.
  // (x, y) is the top-face centre of the tray (44 x 36, 22 high); floor at y + 22. Outline G.bakeTray(x, y).
  function BakeTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 18, s = '', what = o.what || 'cookies', st = o.state || 'baking', burnt = st === 'burnt', raw = st === 'stopped';
    if (o.highlight) s += ring(x, y + 22, hu + 9, hv + 9);
    [[-hu + 3, -hv + 3], [-hu + 3, hv - 3], [hu - 3, -hv + 3], [hu - 3, hv - 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 2, 2, 16, 'slab', { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 2, hu, hv, 4, DARK, { sdy: 17, sw: 1.4 });
    s += prism(x, y + .5, hu - 2.4, hv - 2.4, .5, { top: '#6a6576', side: '#3d3947' }, { shadow: false, sw: .8 });
    var fill = burnt ? '#2b2833' : raw ? '#f3e6cd' : { cookies: '#dc9b4c', scones: '#f2cc82', muffins: '#e9a95b', cake: '#f6d9e2' }[what];
    var e = function (cx, cy, rx, ry, f, w) { return '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (w || 1.1) + '"/>'; };
    if (what === 'cake') {
      s += cyl(x, y - 12, 14, 12, burnt ? DARK : raw ? { top: '#f7ecd8', side: '#e6d5b4' } : { top: '#fdf3f6', side: '#eaa9bd' }, { shadow: false, sw: 1.4 });
      if (!burnt) [[-7, 0], [0, -3], [7, 0], [0, 3]].forEach(function (q) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y - 14 + q[1]) + '" r="2.2" fill="' + (raw ? '#e6d5b4' : '#e5534b') + '" stroke="' + INK + '" stroke-width=".9"/>'; });
    } else [[-12, 8], [0, 8], [12, 8], [-12, -7], [0, -7], [12, -7]].forEach(function (q) {
      var c = Q(x, y, q[0], q[1]), cx = c[0], cy = c[1];
      if (what === 'cookies') { s += e(cx, cy - .8, 6.6, 3.4, fill, 1.2); if (!burnt) [[-2.4, -.6], [1.4, -1.6], [2, .8]].forEach(function (d) { s += '<circle cx="' + n(cx + d[0]) + '" cy="' + n(cy - 1 + d[1]) + '" r=".95" fill="#5a3a24"/>'; }); }
      else if (what === 'scones') s += '<path d="M' + P([cx - 6, cy]) + ' V' + n(cy - 5) + ' A6,3 0 0 1 ' + P([cx + 6, cy - 5]) + ' V' + n(cy) + ' A6,3 0 0 1 ' + P([cx - 6, cy]) + ' Z" fill="' + fill + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([cx - 6, cy - 5]) + ' A6,3 0 0 0 ' + P([cx + 6, cy - 5]) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"/>';
      else s += '<path d="M' + P([cx - 5.4, cy - 5]) + ' L' + P([cx - 3.8, cy + 1]) + ' A4,2 0 0 0 ' + P([cx + 3.8, cy + 1]) + ' L' + P([cx + 5.4, cy - 5]) + ' Z" fill="' + (burnt ? '#1d1a22' : '#b79ce6') + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/><path d="M' + P([cx - 6.4, cy - 4.6]) + ' C' + P([cx - 7, cy - 12]) + ' ' + P([cx + 7, cy - 12]) + ' ' + P([cx + 6.4, cy - 4.6]) + ' Q' + P([cx, cy - 2.4]) + ' ' + P([cx - 6.4, cy - 4.6]) + ' Z" fill="' + fill + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    });
    var ty = y - (what === 'cake' ? 24 : 18);
    if (st === 'baking' || burnt) s += '<path d="M' + P([x - 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#c0392b' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    if (st === 'baked') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#5fae52" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 4.4, ty - 8]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    if (raw) s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 5, ty - 8]) + ' h10" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>';
    return wrapG('ido-baketray', s, o);
  }
  G.bakeTray = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 22, hv: 18 }; };

  // ---- The objects of the lessons conc-06 to conc-13 ----
  // a text in a colour of its own (txt is always ink)
  var ctxt = function (x, y, t, size, fill, max) { return txt(x, y, t, size, { weight: 800, max: max }).replace('fill="' + INK + '"', 'fill="' + fill + '"').replace('fill="' + INK, 'fill="' + fill); };
  // the right face (front, along V) of a prism at (x, y): local (a along V, z down from the top edge)
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  // a small person with the feet at (x, fy), k times the size of Person
  var mini = function (x, fy, k, p) { return '<g transform="translate(' + n(x) + ' ' + n(fy) + ') scale(' + k + ') translate(0 -40)">' + D.Person(Object.assign({ x: 0, y: 0, hold: 'none' }, p)) + '</g>'; };
  var FOLK = [{ shirt: 'blue', skin: 'mid', hair: '#3b2a20' }, { shirt: 'orange', skin: 'light', hair: '#a5632f', bun: true }, { shirt: 'green', skin: 'deep', hair: '#1f1a17' }, { shirt: 'purple', skin: 'light', hair: '#5a3a24' },
    { shirt: 'yellow', skin: 'deep', hair: '#1f1a17', bun: true }, { shirt: 'blue', skin: 'light', hair: '#c99a3f' }, { shirt: 'orange', skin: 'mid', hair: '#2a211b' }, { shirt: 'green', skin: 'light', hair: '#8a8f99', glasses: true }];
  var folk = function (i, face) { return Object.assign({}, FOLK[i % 8], { face: face || 'right' }); };
  // a red sign on a pole: no entry. (x, y) is the foot of the pole
  var stopSign = function (x, y, h) { return '<path d="M' + P([x, y]) + ' V' + n(y - h) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><circle cx="' + n(x) + '" cy="' + n(y - h - 7) + '" r="9" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 5, y - h - 7]) + ' h10" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'; };

  // a car with its floor centre at (x, fy), long along U. dir: 1 goes down-right, -1 goes up-left
  function carAt(x, fy, mat, dir, load) {
    var s = '<ellipse cx="' + n(x) + '" cy="' + n(fy + 1) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>', y = fy - 12;
    var wheel = function (u, v) { var c = Q(x, fy - 3.4, u, v); return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="3.4" ry="4.2" fill="#2b2833" stroke="' + INK + '" stroke-width="1.1"/><circle cx="' + n(c[0] - .4) + '" cy="' + n(c[1]) + '" r="1.3" fill="#cfd6df"/>'; };
    s += prism(x, y, 16, 8, 8, mat, { shadow: false, sw: 1.4 });
    var c = Q(x, y - 7, -dir * 2, 0);
    s += prism(c[0], c[1], 8, 7, 7, mat, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(c[0], c[1], 7) + '"><rect x="-6.4" y="1.4" width="12.8" height="4.8" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M0,1.4 V6.2" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    s += '<g transform="' + onRight(c[0], c[1], 8) + '"><rect x="-5.6" y="1.4" width="11.2" height="4.8" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    if (dir > 0) s += '<g transform="' + onRight(x, y, 16) + '"><circle cx="-5" cy="3.6" r="1.6" fill="#ffe08a" stroke="' + INK + '" stroke-width=".8"/><circle cx="5" cy="3.6" r="1.6" fill="#ffe08a" stroke="' + INK + '" stroke-width=".8"/></g>';
    s += wheel(-9, -8) + wheel(9, -8);
    if (load) { var b = Q(c[0], c[1] - 5, 0, 0); s += prism(b[0], b[1], 6, 5, 5, WOOD, { shadow: false, sw: 1.1 }); [[-3, 0], [0, 0], [3, 0]].forEach(function (q) { var r = Q(b[0], b[1], q[0], q[1]); s += '<ellipse cx="' + n(r[0]) + '" cy="' + n(r[1] - 1.4) + '" rx="3.4" ry="1.9" fill="' + (load === 'fish' ? '#a9c9de' : '#e0a052') + '" stroke="' + INK + '" stroke-width=".8"/>'; }); }
    return s;
  }
  // Car: a small car with a load on its roof. In this course: a thread that wants two locks, one after the other.
  // o: mat (the body, default blue), dir (1 default: it goes down-right, -1: up-left), load ('bread' | 'fish'), highlight,
  //    enter, dim. (x, y) is the outline top; floor at y + 22. Outline G.car(x, y).
  function Car(o) {
    o = o || {}; var s = o.highlight ? ring(o.x, o.y + 22, 24, 16) : '';
    return wrapG('ido-car', s + carAt(o.x, o.y + 22, o.mat || 'blue', o.dir || 1, o.load), o);
  }
  G.car = function (x, y) { return { x: x, y: y, a: 26, t: 22, hu: 17, hv: 9 }; };

  // Bridge: a bridge with one lane over a river, long along U, in two halves. In this course: two locks, one for each half.
  // o: north (true: the blue car is on the first half), south (true: the orange car is on the second half), numbers (true:
  //    a sign 1 and a sign 2 on the halves), highlight, enter, dim.
  // (x, y) is the top-face centre of the road; the water is at y + 24. Outline G.bridge(x, y).
  function Bridge(o) {
    o = o || {}; var x = o.x, y = o.y, hv = 13, F = y + 24, s = '', BL = '#a9c5e8', OR = '#f3b47f';
    if (o.highlight) s += ring(x, F, 76, 32);
    s += '<path d="' + poly([Q(x, F, -42, -38), Q(x, F, -42, 38), Q(x, F, 42, 38), Q(x, F, 42, -38)]) + '" fill="#bfe0f2" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [[-24, 28], [12, 30], [-12, -30], [24, -27], [-30, -20]].forEach(function (q) { var c = Q(x, F, q[0], q[1]); s += '<path d="M' + P([c[0] - 8, c[1]]) + ' q4,-3 8,0 t8,0" fill="none" stroke="#5d9cc0" stroke-width="1.5" stroke-linecap="round"/>'; });
    var b = Q(x, y, -55, 0); s += prism(b[0], b[1], 13, 18, 24, 'green', { shadow: false, sw: 1.4 });
    s += prism(x, y + 5, 4, 9, 19, 'slab', { shadow: false, sw: 1.3 });
    var c1 = Q(x, y, -32, 0), c2 = Q(x, y, 32, 0);
    b = Q(x, y, 55, 0); s += prism(b[0], b[1] + .5, 13, 18, 23.5, 'green', { shadow: false, sw: 1.4 });
    s += prism(c1[0], c1[1], 32, hv, 6, o.north ? { top: '#dfebf9', side: BL } : PAPER, { shadow: false, sw: 1.4 });
    s += prism(c2[0], c2[1], 32, hv, 6, o.south ? { top: '#fee6cc', side: OR } : PAPER, { shadow: false, sw: 1.4 });
    var rail = function (v) { var g = ''; for (var u = -60; u <= 60; u += 20) { var a = Q(x, y, u, v); g += '<path d="M' + P(a) + ' V' + n(a[1] - 8) + '" stroke="' + INK + '" stroke-width="1.6"/>'; } return g + '<path d="M' + P(Q(x, y, -62, v, 8)) + ' L' + P(Q(x, y, 62, v, 8)) + '" stroke="' + INK + '" stroke-width="3.2" stroke-linecap="round"/><path d="M' + P(Q(x, y, -62, v, 8)) + ' L' + P(Q(x, y, 62, v, 8)) + '" stroke="#ecd2a6" stroke-width="1.5" stroke-linecap="round"/>'; };
    s += rail(hv);
    if (o.numbers) [[-34, '1'], [34, '2']].forEach(function (q) { var a = Q(x, y, q[0], hv); s += '<path d="M' + P(a) + ' V' + n(a[1] - 20) + '" stroke="' + INK + '" stroke-width="3.6"/><path d="M' + P(a) + ' V' + n(a[1] - 20) + '" stroke="#cdd5df" stroke-width="1.6"/><circle cx="' + n(a[0]) + '" cy="' + n(a[1] - 27) + '" r="9.4" fill="#fff" stroke="' + INK + '" stroke-width="1.5"/>' + txt(a[0], a[1] - 22.4, q[1], 13, { weight: 800 }); });
    var k;
    if (o.north) { k = Q(x, y, -20, 0); s += carAt(k[0], k[1], 'blue', 1, 'bread'); }
    if (o.south) { k = Q(x, y, 20, 0); s += carAt(k[0], k[1], 'orange', -1, 'fish'); }
    return wrapG('ido-bridge', s + rail(-hv), o);
  }
  G.bridge = function (x, y) { return { x: x, y: y, a: 74, t: 24, hu: 68, hv: 18 }; };

  // KeyRack: a board with one or two hooks and their keys. In this course: the locks that a thread takes before it starts.
  // o: keys (a list for the hooks, 1 or 2: the number on the tag of the key, '*' for a key with no number, '' for an empty hook),
  //    highlight, enter, dim. (x, y) is the top edge of the board; its face is along U; floor at y + 56. Outline G.keyRack(x, y).
  function KeyRack(o) {
    o = o || {}; var x = o.x, y = o.y, L = o.keys || ['1', '2'], hu = L.length > 1 ? 25 : 15, s = '';
    if (o.highlight) s += ring(x, y + 56, hu + 9, 17);
    s += prism(x, y + 52, hu - 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, 2.5, 52, WOOD, { shadow: false, sw: 1.4 });
    var g = '';
    L.forEach(function (t, i) {
      var cx = L.length > 1 ? (i ? 12 : -12) : 0;
      g += '<path d="M' + n(cx) + ',6 V11" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"' + NS + '/>';
      if (t === '') { g += '<circle cx="' + n(cx) + '" cy="20" r="9" fill="none" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.2" stroke-dasharray="2.4 2.2"' + NS + '/>'; return; }
      g += '<path d="M' + n(cx) + ',26 V45 M' + n(cx) + ',39 h5 M' + n(cx) + ',44 h5" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"' + NS + '/><path d="M' + n(cx) + ',26 V45 M' + n(cx) + ',39 h5 M' + n(cx) + ',44 h5" stroke="#efb041" stroke-width="2.4" stroke-linecap="round"' + NS + '/>';
      g += '<circle cx="' + n(cx) + '" cy="20" r="9.4" fill="#f6cd82" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>' + (t === '*' ? '<circle cx="' + n(cx) + '" cy="18" r="3.4" fill="#a77b47" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' : txt(cx, 24.6, t, 13, { weight: 800, max: 15 }));
    });
    return wrapG('ido-keyrack', s + '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>', o);
  }
  G.keyRack = function (x, y) { return { x: x, y: y, a: 28, t: 56, parts: [{ hu: 25, hv: 2.5, t: 52 }, { z: 52, hu: 20, hv: 9, t: 4 }] }; };

  // ReadingRoom: a room of a library with its two front walls cut away: bookshelves, a door, and a long table. In this
  // course: shared data behind a read-write lock.
  // o: readers (0 to 8 people at the table), keeper (true: the librarian works alone in the room), sign (a short text on the
  //    door, 3 characters at most: the stamp), closed (true: a red sign: nobody can come in), highlight, enter, dim.
  // (x, y) is the top-face centre of the floor of the room; the ground is at y + 7. Outline G.readingRoom(x, y).
  function ReadingRoom(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 52, hv = 42, wh = 50, s = '', i, c;
    if (o.highlight) s += ring(x, y + 7, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 7, WOOD, { sdy: 6, sw: 1.5 });
    c = Q(x, y, -hu + 2, 0, wh); s += prism(c[0], c[1], 2, hv, wh, { top: '#f2eaf9', side: '#e6dbf4' }, { shadow: false, sw: 1.4 });
    var d = '<rect x="-15" y="13" width="30" height="' + (wh - 13) + '" fill="' + (o.closed ? '#4f8f6b' : '#ffe9b8') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.sign != null && o.sign !== '') d += '<rect x="-13" y="20" width="26" height="17" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 33, o.sign, 13, { weight: 800, max: 22 });
    s += '<g transform="' + onRight(c[0], c[1], 2) + '">' + d + '</g>';
    c = Q(x, y, 2, hv - 2, wh); s += prism(c[0], c[1], hu - 2, 2, wh, { top: '#f2eaf9', side: '#e6dbf4' }, { shadow: false, sw: 1.4 });
    var g = '<rect x="-42" y="7" width="84" height="36" fill="#c99a62" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>', col = ['#e5534b', '#7fa6d6', '#efb041', '#7fc278', '#b79ce6', '#f3b47f'];
    for (var r = 0; r < 2; r++) for (i = 0; i < 13; i++) { var bh = 11 + (i * 7 + r * 3) % 4; g += '<rect x="' + n(-40 + i * 6.2) + '" y="' + n(23.5 + r * 17.6 - bh) + '" width="5.2" height="' + bh + '" fill="' + col[(i * 5 + r * 2) % 6] + '" stroke="' + INK + '" stroke-width=".7"' + NS + '/>'; }
    g += '<path d="M-42,24.4 H42" stroke="' + INK + '" stroke-width="1.6"' + NS + '/>';
    s += '<g transform="' + onLeft(c[0], c[1], 2) + '">' + g + '</g>';
    var m = Math.max(0, Math.min(8, o.readers || 0)), T = Q(x, y, 3, -2), at = [-27, -9, 9, 27];
    var order = [0, 2, 4, 6];   // the back row first
    order.forEach(function (k, j) { if (k < m) { c = Q(T[0], T[1], at[j], 15); s += mini(c[0], c[1], .62, folk(k, 'right')); } });
    s += prism(T[0], T[1] - 13, 36, 8, 13, WOOD, { sdy: 3, sw: 1.4 });
    for (i = 0; i < 3; i++) { c = Q(T[0], T[1] - 13, -22 + i * 22, 0); s += prism(c[0], c[1] - 1.4, 6, 4, 1.4, PAPER, { shadow: false, sw: 1 }) + '<path d="M' + P(Q(c[0], c[1] - 1.4, 0, -4)) + ' L' + P(Q(c[0], c[1] - 1.4, 0, 4)) + '" stroke="' + INK + '" stroke-width=".8"/>'; }
    order.forEach(function (k, j) { if (k + 1 < m) { c = Q(T[0], T[1], at[j], -20); s += mini(c[0], c[1], .62, folk(k + 1, 'right')); } });
    if (o.keeper) { c = Q(x, y, 14, -24); s += mini(c[0], c[1], .78, { role: 'librarian', hold: 'books', skin: 'light', face: 'left' }); }
    if (o.closed) { c = Q(x, y, hu - 8, -hv + 8); s += stopSign(c[0], c[1], 26); }
    return wrapG('ido-readingroom', s, o);
  }
  G.readingRoom = function (x, y) { return { x: x, y: y, a: 94, t: 7, hu: 52, hv: 42 }; };

  // BookCart: a cart for the books that come back. In this course: a bounded buffer with its two reasons to wait.
  // o: books (0 to 3), slots (1 to 3, default 3), highlight, enter, dim. (x, y) is the top of the cart; floor at y + 28.
  // Outline G.bookCart(x, y).
  function BookCart(o) {
    o = o || {}; var x = o.x, y = o.y, sl = o.slots || 3, hu = 8 * sl + 3, m = Math.min(sl, o.books || 0), s = '';
    if (o.highlight) s += ring(x, y + 28, hu + 9, 20);
    [[-1, 1], [-1, -1], [1, 1], [1, -1]].forEach(function (q) { var c = Q(x, y + 24, q[0] * (hu - 3), q[1] * 8); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="3.6" fill="#3d3947" stroke="' + INK + '" stroke-width="1.1"/>'; });
    s += prism(x, y + 6, hu, 11, 15, WOOD, { sdy: 8, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y + 6, -hu + 2, -9), Q(x, y + 6, -hu + 2, 9), Q(x, y + 6, hu - 2, 9), Q(x, y + 6, hu - 2, -9)]) + '" fill="#a77b47" stroke="' + INK + '" stroke-width="1"/>';
    for (var i = 0; i < sl; i++) if (i < m) { var c = Q(x, y + 6, (i - (sl - 1) / 2) * 16, 0, 12); s += prism(c[0], c[1], 5, 7, 14, [{ top: '#fff', side: '#e5534b' }, { top: '#fff', side: '#7fa6d6' }, { top: '#fff', side: '#b79ce6' }][i], { shadow: false, sw: 1.3 }); }
    return wrapG('ido-bookcart', s, o);
  }
  G.bookCart = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 26, hv: 11 }; };

  // BidBoard: a blackboard on legs, with one number. In this course: an atomic variable. Its clerk changes the number only
  // when you say the number that it shows now.
  // o: value (6 characters at most), stamp (a short text on a white card under the number, 3 characters at most), bad (true:
  //    the number is red), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 74. G.bidBoard(x, y).
  function BidBoard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, h = 52, s = '';
    if (o.highlight) s += ring(x, y + 72, hu + 8, 20);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h - 2, e * (hu - 7), 0); s += prism(c[0], c[1], 2.4, 2.4, 22, WOOD, { shadow: false, sw: 1.2 }); var f = Q(x, y + 71, e * (hu - 7), 0); s += prism(f[0], f[1], 3, 10, 3, WOOD, { sdy: 2, sw: 1.2 }); });
    s += prism(x, y, hu, 2.6, h, WOOD, { shadow: false, sw: 1.5 });
    var g = '<rect x="' + n(-hu + 4) + '" y="5" width="' + n(2 * hu - 8) + '" height="' + (h - 10) + '" rx="1" fill="#2f4a43" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>', st = o.stamp != null && o.stamp !== '';
    if (o.value != null && o.value !== '') g += ctxt(0, st ? 25 : 33.5, o.value, st ? 18 : 21, o.bad ? '#ff9d92' : '#fbf6ef', 2 * hu - 14);
    if (st) g += '<rect x="-15" y="29" width="30" height="16" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + txt(0, 41.6, o.stamp, 12.8, { weight: 800, max: 26 });
    return wrapG('ido-bidboard', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.bidBoard = function (x, y) { return { x: x, y: y, a: 42, t: 72, parts: [{ hu: 38, hv: 2.6, t: 52 }, { z: 69, hu: 34, hv: 10, t: 3 }] }; };

  // Bidder: a person with a numbered paddle. In this course: a thread that wants to write its value.
  // o: bid (the text on the paddle, 4 characters at most; none: the paddle is down), shirt, skin, hair, bun, glasses, face,
  //    highlight, enter, dim. (x, y) is the outline top of a Person: feet at y + 40. Outline G.bidder(x, y).
  function Bidder(o) {
    o = o || {}; var x = o.x, y = o.y, e = (o.face || 'right') === 'right' ? -1 : 1, s = D.Person(Object.assign({}, o, { enter: false, dim: false, hold: 'none' }));
    if (o.bid != null && o.bid !== '') { var a = [x + e * 12.4, y + 18], b = [x + e * 27, y - 18]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="#ecd2a6" stroke-width="2.6" stroke-linecap="round"/><circle cx="' + n(a[0]) + '" cy="' + n(a[1]) + '" r="2.9" fill="url(#ido-skin-' + (o.skin || 'mid') + ')" stroke="' + INK + '" stroke-width="1.1"/><rect x="' + n(b[0] - 19) + '" y="' + n(b[1] - 21) + '" width="38" height="22" rx="7" fill="#fff" stroke="' + INK + '" stroke-width="1.6"/>' + txt(b[0], b[1] - 5.4, o.bid, 13.4, { weight: 800, max: 32 }); }
    return wrapG('ido-bidder', s, o);
  }
  G.bidder = function (x, y) { return { x: x, y: y, a: 34, t: 38, hu: 10, hv: 10 }; };

  // PictureStack: framed pictures that lie one on the other. In this course: a stack of nodes behind one reference to its top.
  // o: list (the letters, the top one first, 3 at most), highlight, enter, dim. (x, y) is the top face of a full stack; floor
  //    at y + 52. Outline G.pictureStack(x, y).
  function PictureStack(o) {
    o = o || {}; var x = o.x, y = o.y, L = (o.list || ['A', 'B', 'C']).slice(0, 3), s = '', C = { A: '#f6cd82', B: '#a9c5e8', C: '#b3d79f' };
    if (o.highlight) s += ring(x, y + 52, 34, 28);
    s += prism(x, y + 48, 25, 19, 4, 'slab', { sdy: 4, sw: 1.4 });
    for (var i = L.length - 1; i >= 0; i--) {
      var ty = y + 48 - 16 * (L.length - i), m = C[L[i]] || '#cbbae6';
      s += prism(x, ty, 25, 19, 16, { top: '#fbf6ef', side: m }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(x, ty, 19) + '">' + txt(0, 12.8, L[i], 13.6, { weight: 800 }) + '</g>';
      if (i === 0) s += '<path d="' + poly([Q(x, ty, -20, -14), Q(x, ty, -20, 14), Q(x, ty, 20, 14), Q(x, ty, 20, -14)]) + '" fill="' + m + '" stroke="' + INK + '" stroke-width="1.1"/><path d="' + poly([Q(x, ty, -16, 9), Q(x, ty, -2, -6), Q(x, ty, 6, 2), Q(x, ty, 16, -9), Q(x, ty, 16, 9)]) + '" fill="#fff" fill-opacity=".55" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>';
    }
    return wrapG('ido-picturestack', s, o);
  }
  G.pictureStack = function (x, y) { return { x: x, y: y, a: 44, t: 52, hu: 25, hv: 19 }; };

  // CardCabinet: a wide cabinet with six drawers of cards. In this course: a hash map with its bins; a drawer is a bin.
  // o: open (a list of [drawer, text]: the drawers that are out, 0 to 5, the upper row from the left first; the text stands on
  //    the card in front, 4 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 58. Outline G.cardCabinet(x, y).
  function CardCabinet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 44, hv = 15, h = 58, s = '', out = {};
    (o.open || []).forEach(function (q) { out[q[0]] = q[1] == null ? '' : q[1]; });
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 12);
    s += prism(x, y, hu, hv, h, 'green', { sdy: 5, sw: 1.5 });
    var g = '', i, cx, ry;
    for (i = 0; i < 6; i++) { cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26; g += '<rect x="' + n(cx - 12.4) + '" y="' + ry + '" width="24.8" height="23" rx="1.4" fill="' + (i in out ? '#3d3947' : PAPER.top) + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>'; if (!(i in out)) g += '<rect x="' + n(cx - 7) + '" y="' + (ry + 4) + '" width="14" height="6" rx=".8" fill="#fff" stroke="' + INK + '" stroke-width=".8"' + NS + '/><path d="M' + n(cx - 5) + ',' + (ry + 16) + ' h10" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    for (i = 0; i < 6; i++) if (i in out) {
      cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26;
      var c = Q(x, y + ry + 7, cx, -hv - 9);
      s += prism(c[0], c[1], 12, 9, 16, { top: '#3d3947', side: PAPER.side }, { shadow: false, sw: 1.3 });
      var k = [c[0], c[1] - 13];
      s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-15" y="-7" width="30" height="20" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + (out[i] !== '' ? txt(0, 7.6, out[i], 13, { weight: 800, max: 26 }) : '<path d="M-10,0 H10 M-10,5 H6" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"' + NS + '/>') + '</g>';
      s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><path d="M-5,11 h10" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"' + NS + '/></g>';
    }
    return wrapG('ido-cardcabinet', s, o);
  }
  G.cardCabinet = function (x, y) { return { x: x, y: y, a: 60, t: 58, hu: 44, hv: 15 }; };

  // WallBoard: a white board on two posts with up to four lines. In this course: data that many threads read and few write
  // (a price list, a list of listeners, a plan).
  // o: rows (a list of short texts, 7 characters at most; a text that starts with '!' is new: green), torn (true: the rest is in
  //    the middle of a change: a red frame), mat (the frame, default wood), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 84. Outline G.wallBoard(x, y).
  function WallBoard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, h = 70, R = (o.rows || ['', '', '', '']).slice(0, 4), s = '';
    if (o.highlight) s += ring(x, y + 84, hu + 8, 18);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h - 2, e * (hu - 5), 0); s += prism(c[0], c[1], 2.6, 2.6, 13, 'slab', { shadow: false, sw: 1.2 }); c = Q(x, y + 80, e * (hu - 5), 0); s += prism(c[0], c[1], 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 }); });
    s += prism(x, y, hu, 2.6, h, o.mat || WOOD, { shadow: false, sw: 1.5 });
    var g = '<rect x="' + n(-hu + 3.4) + '" y="4" width="' + n(2 * hu - 6.8) + '" height="' + (h - 8) + '" rx="1" fill="' + PAPER.top + '" stroke="' + (o.torn ? '#d8443b' : INK) + '" stroke-width="' + (o.torn ? 2.4 : 1.1) + '"' + NS + '/>';
    R.forEach(function (t, i) {
      var nw = String(t).charAt(0) === '!', tx = nw ? String(t).slice(1) : t, ry = 6 + i * 15;
      if (nw) g += '<rect x="' + n(-hu + 5.4) + '" y="' + n(ry + .6) + '" width="' + n(2 * hu - 10.8) + '" height="13.6" rx="1.4" fill="#c3e1b2"/>';
      g += tx !== '' ? txt(0, ry + 12, tx, 12.8, { weight: 800, max: 2 * hu - 13 }) : '<path d="M' + n(-hu + 9) + ',' + n(ry + 8) + ' H' + n(hu - 9) + '" stroke="' + INK + '" stroke-opacity=".28" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    });
    return wrapG('ido-wallboard', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.wallBoard = function (x, y) { return { x: x, y: y, a: 38, t: 84, parts: [{ hu: 34, hv: 2.6, t: 70 }, { z: 80, hu: 34, hv: 9, t: 4 }] }; };

  // CountGate: a wide door with a number over it. In this course: a CountDownLatch (the number of events that are missing) or
  // a CyclicBarrier (the number of parties that are missing).
  // o: count (the number over the door, 3 characters at most), open (true: the door is open), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 82. Outline G.countGate(x, y).
  function CountGate(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 5, h = 82, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, 20);
    s += prism(x, y, hu, hv, h, { top: '#f2eaf9', side: '#cbbae6' }, { sdy: 5, sw: 1.6 });
    var g = '<rect x="-17" y="3.4" width="34" height="20" rx="2" fill="#1f1d26" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + (o.count != null && o.count !== '' ? ctxt(0, 19, o.count, 16, o.open ? '#8fe08a' : '#ffc94d', 30) : '');
    g += '<rect x="-25" y="28" width="50" height="' + (h - 28) + '" fill="' + (o.open ? '#ffe9b8' : '#4f8f6b') + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
    if (!o.open) g += '<path d="M0,28 V' + h + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><rect x="-21" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="4" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="-4" cy="61" r="2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="4" cy="61" r="2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) [-25, 25].forEach(function (u) { var a = Q(x, y + 28, u, -hv), b = Q(x, y + 28, u, -hv - 18); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 28], [a[0], a[1] + h - 28]]) + '" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; });
    return wrapG('ido-countgate', s, o);
  }
  G.countGate = function (x, y) { return { x: x, y: y, a: 39, t: 82, hu: 34, hv: 5 }; };

  // Balcony: a balcony on four posts, with people on it and a sign with its limit. In this course: a service that accepts only
  // some calls at one time.
  // o: people (0 to 8), limit (the number on the sign, default '5'), crack (true: too many people: red cracks), highlight,
  //    enter, dim. (x, y) is the top-face centre of the floor of the balcony; the ground is at y + 34. Outline G.balcony(x, y).
  function Balcony(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 24, s = '', m = Math.max(0, Math.min(8, o.people || 0)), i, c;
    if (o.highlight) s += ring(x, y + 34, hu + 9, hv + 9);
    [[-1, 1], [-1, -1], [1, 1], [1, -1]].forEach(function (q) { c = Q(x, y + 6, q[0] * (hu - 5), q[1] * (hv - 5)); s += prism(c[0], c[1], 3, 3, 28, 'slab', { sdy: 2, sw: 1.3 }); });
    s += prism(x, y, hu, hv, 8, o.crack ? { top: '#fbe3df', side: '#eeb3ab' } : 'slab', { shadow: false, sw: 1.6 });
    var rail = function (a, b) { var g = '', k; for (k = 0; k <= 5; k++) { var q = [a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5]; g += '<path d="M' + P(q) + ' v-13" stroke="' + INK + '" stroke-width="1.5"/>'; } return g + '<path d="M' + P([a[0], a[1] - 13]) + ' L' + P([b[0], b[1] - 13]) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + P([a[0], a[1] - 13]) + ' L' + P([b[0], b[1] - 13]) + '" stroke="#cdd5df" stroke-width="1.6" stroke-linecap="round"/>'; };
    var K = [Q(x, y, -hu + 2, hv - 2), Q(x, y, hu - 2, hv - 2), Q(x, y, hu - 2, -hv + 2), Q(x, y, -hu + 2, -hv + 2)];
    s += rail(K[0], K[1]) + rail(K[3], K[0]);
    for (i = 0; i < m; i++) { c = i < 4 ? Q(x, y, -28 + i * 19, 11) : Q(x, y, -28 + (i - 4) * 19, -9); s += mini(c[0], c[1], .72, folk(i)); }
    s += rail(K[3], K[2]) + rail(K[1], K[2]);
    if (o.crack) { c = Q(x, y, 0, -hv); s += '<path d="M' + P([c[0] - 14, c[1] - 6]) + ' l5,5 l-2,4 l6,4 M' + P([c[0] + 14, c[1] + 8]) + ' l4,5 l-3,3 l5,5" fill="none" stroke="#c0392b" stroke-width="2.2" stroke-linejoin="round" stroke-linecap="round"/>'; }
    c = Q(x, y, hu, 0); s += '<g transform="matrix(1 -.5 0 1 ' + n(c[0] + .6) + ' ' + n(c[1] + 9) + ')"><circle r="12.6" fill="#fff" stroke="#d8443b" stroke-width="3.6"/><circle r="14.4" fill="none" stroke="' + INK + '" stroke-width="1"/>' + txt(0, 4.8, o.limit == null ? '5' : o.limit, 13.4, { weight: 800, max: 19 }) + '</g>';
    return wrapG('ido-balcony', s, o);
  }
  G.balcony = function (x, y) { return { x: x, y: y, a: 66, t: 34, hu: 42, hv: 24 }; };

  // TokenRack: a board with hooks for eight round tokens. In this course: a Semaphore; a token is a permit.
  // o: tokens (0 to 8 on the hooks, default 5), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at
  //    y + 58. Outline G.tokenRack(x, y).
  function TokenRack(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, m = o.tokens == null ? 5 : o.tokens, s = '', g = '';
    if (o.highlight) s += ring(x, y + 58, hu + 8, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + 38, e * (hu - 5), 0); s += prism(c[0], c[1], 2.6, 2.6, 17, 'slab', { shadow: false, sw: 1.2 }); c = Q(x, y + 54, e * (hu - 5), 0); s += prism(c[0], c[1], 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 }); });
    s += prism(x, y, hu, 2.6, 40, WOOD, { shadow: false, sw: 1.5 });
    for (var i = 0; i < 8; i++) { var cx = -21 + (i % 4) * 14, cy = 11.5 + Math.floor(i / 4) * 17; g += i < m ? '<circle cx="' + cx + '" cy="' + cy + '" r="6.2" fill="' + (i > 4 ? '#e5534b' : '#efb041') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><circle cx="' + cx + '" cy="' + cy + '" r="3.4" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"' + NS + '/>' : '<circle cx="' + cx + '" cy="' + cy + '" r="1.9" fill="#3d3947"/>'; }
    return wrapG('ido-tokenrack', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.tokenRack = function (x, y) { return { x: x, y: y, a: 34, t: 58, parts: [{ hu: 30, hv: 2.6, t: 40 }, { z: 54, hu: 30, hv: 9, t: 4 }] }; };

  // RoundTable: a round table with five people, five bowls and five chopsticks, one between each two neighbours. In this
  // course: five threads and five locks; each thread needs the two locks next to it.
  // o: hold (a list of 5: the number of the person, 0 to 4, who holds chopstick i, or null: it lies on the table), eat (a list of
  //    the people who eat), seats (how many people sit, default 5), numbers (true: the number of each chopstick), highlight,
  //    enter, dim. (x, y) is the centre of the table top; floor at y + 24. Outline G.roundTable(x, y).
  function RoundTable(o) {
    o = o || {}; var x = o.x, y = o.y, R = 72, s = '', hold = o.hold || [], eat = o.eat || [], N = o.seats == null ? 5 : o.seats, i;
    var ang = function (k) { return (-90 + 72 * k) * Math.PI / 180; }, at = function (a, r, z) { return [x + r * Math.cos(a), y + r * .5 * Math.sin(a) - (z || 0)]; };
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 24) + '" rx="106" ry="53" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    var seat = function (k) { var p = at(ang(k), 92), g = ''; if (k < N) g = mini(p[0], p[1] + 22, .84, Object.assign(folk(k), { face: Math.cos(ang(k)) > .1 ? 'left' : 'right' })); else g = cyl(p[0], p[1] + 12, 10, 12, WOOD, { sw: 1.3 }); return g; };
    [0, 1, 4].forEach(function (k) { s += seat(k); });
    s += cyl(x, y + 5, 9, 18, 'slab', { sw: 1.3 }) + cyl(x, y, R, 6, WOOD, { sw: 1.6 }) + '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + (R - .8) + '" ry="' + (R / 2 - .8) + '" fill="#ecd2a6"/>';
    for (i = 0; i < 5; i++) {
      var b = at(ang(i), 54), on = eat.indexOf(i) >= 0;
      s += '<path d="M' + P([b[0] - 8, b[1] - 4]) + ' q1,8.4 8,8.4 t8,-8.4 Z" fill="' + (on ? '#b3d79f' : '#8fb6e0') + '" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 4) + '" rx="8" ry="3.8" fill="' + (on ? '#f3d27a' : '#fff') + '" stroke="' + INK + '" stroke-width="1.2"/>';
      if (on) s += '<path d="M' + P([b[0] - 2, b[1] - 10]) + ' q-3,-4 0,-7 M' + P([b[0] + 3, b[1] - 10]) + ' q-3,-4 0,-7" fill="none" stroke="#8d8894" stroke-width="1.5" stroke-linecap="round"/>';
    }
    for (i = 0; i < 5; i++) {
      // chopstick i lies between person i - 1 and person i; in a hand it moves to that person and takes the colour
      var w = hold[i], a0 = ang(i - .5), a1 = w == null ? a0 : ang(w) + (w === i ? -.36 : .36), p1 = at(a1, w == null ? 69 : 72, w == null ? 1 : 7), p2 = at(a1, w == null ? 49 : 46, w == null ? 1 : 18);
      s += '<path d="M' + P(p1) + ' L' + P(p2) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P(p1) + ' L' + P(p2) + '" stroke="' + (w == null ? '#fff' : '#e5534b') + '" stroke-width="2.6" stroke-linecap="round"/>';
      if (o.numbers) { var q = at(a0, 26, 1); s += txt(q[0], q[1] + 4.5, i, 13, { weight: 800 }); }
    }
    [2, 3].forEach(function (k) { s += seat(k); });
    return wrapG('ido-roundtable', s, o);
  }
  G.roundTable = function (x, y) { return { x: x, y: y, a: 92, t: 34, hu: 58, hv: 58 }; };

  // Crowd: people who stand close together, in two rows. In this course: many threads that come at the same time.
  // o: people (1 to 8, default 8), from (the first figure of the list of people, 0 to 7), face, highlight, enter, dim.
  // (x, y) is the outline top of a Person in the middle; the feet are at y + 40. Outline G.crowd(x, y).
  function Crowd(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(8, o.people || 8)), s = '', per = m > 4 ? Math.ceil(m / 2) : m, i;
    if (o.highlight) s += ring(x, y + 40, 10 + per * 9, m > 4 ? 28 : 20);
    for (i = 0; i < m; i++) { var r = Math.floor(i / per), c = Q(x, y + 40, (i % per - (per - 1) / 2) * 18, m > 4 ? (r ? -12 : 12) : 0); s += mini(c[0], c[1], .84, folk(i + (o.from || 0), o.face)); }
    return wrapG('ido-crowd', s, o);
  }
  G.crowd = function (x, y) { return { x: x, y: y, a: 44, t: 40, hu: 40, hv: 20 }; };

  // ServiceDesk: a counter with a clerk behind it and a sign on its front. In this course: a thread with its own work, or the
  // code under test.
  // o: sign (a short text on the front, 8 characters at most), bad (true: the sign is red), clerk (false: nobody is behind the
  //    desk), sleep (true: the clerk does no work now), mat (the counter), skin, hair, bun, glasses, shirt, face, highlight, enter,
  //    dim. (x, y) is the top-face centre (64 x 28, 28 high); floor at y + 28. Outline G.serviceDesk(x, y).
  function ServiceDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 14, s = '';
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 13);
    if (o.clerk !== false) { var c = Q(x, y + 28, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
      if (o.sleep) s += ctxt(c[0] + 19, c[1] - 22, 'z', 14, '#5b92dc') + ctxt(c[0] + 27, c[1] - 32, 'z', 17, '#5b92dc'); }
    s += prism(x, y, hu, hv, 28, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y - 2, hu + 2, hv + 2, 3, PAPER, { shadow: false, sw: 1.4 });
    if (o.sign != null && o.sign !== '') s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 4) + '" y="5.4" width="' + n(2 * hu - 8) + '" height="18" rx="1.6" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#c0392b' : INK) + '" stroke-width="1.3"' + NS + '/>' + txt(0, 19, o.sign, 13, { weight: 800, max: 2 * hu - 13 }) + '</g>';
    return wrapG('ido-servicedesk', s, o);
  }
  G.serviceDesk = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 34, hv: 16 }; };

  // ---- the lighthouse of exec-05 ----
  // Lighthouse: a tower with a lamp and a fog horn. In this course: a repeating task that a ScheduledExecutorService runs; one
  // signal of the horn is one run.
  // o: horn ('quiet' default | 'sound': waves | 'stuck': a red horn with a cross), lamp (false: the lamp is off), highlight, enter,
  //    dim. (x, y) is the centre of the roof; floor at y + 92. Outline G.lighthouse(x, y).
  function Lighthouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 92, s = '', st = o.horn || 'quiet', RED = { top: '#ef8a7f', side: '#d8564b' };
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="42" ry="21" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += cyl(x, F - 8, 30, 8, { top: '#d9d3cb', side: '#aaa296' }, { sw: 1.5 });
    s += cyl(x, F - 28, 20, 20, PAPER, { shadow: false, sw: 1.5 }) + cyl(x, F - 44, 18, 16, RED, { shadow: false, sw: 1.5 }) + cyl(x, F - 60, 16, 16, PAPER, { shadow: false, sw: 1.5 });
    s += '<path d="M' + P([x - 5, F - 10.6]) + ' v-13 q5,-6 10,0 v13 Z" fill="#4f8f6b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += cyl(x, F - 64, 21, 4, 'slab', { shadow: false, sw: 1.4 });
    s += cyl(x, F - 80, 11, 16, o.lamp === false ? { top: '#8d8894', side: '#6f6a78' } : { top: '#fff3c4', side: '#ffd95c' }, { shadow: false, sw: 1.4 });
    s += '<path d="M' + P([x - 14, F - 80]) + ' Q' + P([x - 12, F - 89]) + ' ' + P([x, F - 95]) + ' Q' + P([x + 12, F - 89]) + ' ' + P([x + 14, F - 80]) + ' A14,6 0 0 1 ' + P([x - 14, F - 80]) + ' Z" fill="#d8564b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    // the horn on the balcony, at the right
    var hx = x + 16, hy = F - 72, c = st === 'stuck' ? '#e5534b' : '#efb041';
    s += '<path d="M' + P([hx, hy + 7]) + ' V' + n(hy + 1) + '" stroke="' + INK + '" stroke-width="3"/><path d="M' + P([hx - 5, hy - 2.4]) + ' L' + P([hx + 12, hy - 8]) + ' V' + n(hy + 8) + ' L' + P([hx - 5, hy + 2.4]) + ' Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="' + n(hx + 12) + '" cy="' + n(hy) + '" rx="3.2" ry="8" fill="#3d3947" stroke="' + INK + '" stroke-width="1.3"/>';
    if (st === 'sound') [0, 1, 2].forEach(function (i) { s += '<path d="M' + P([hx + 20 + i * 7, hy - 6 - i * 3]) + ' q' + (6 + i) + ',' + (6 + i * 3) + ' 0,' + (12 + i * 6) + '" fill="none" stroke="#c9733c" stroke-width="2.6" stroke-linecap="round"/>'; });
    if (st === 'stuck') s += '<path d="M' + P([hx + 20, hy - 5]) + ' l10,10 m0,-10 l-10,10" fill="none" stroke="#d8443b" stroke-width="3" stroke-linecap="round"/>';
    return wrapG('ido-lighthouse', s, o);
  }
  G.lighthouse = function (x, y) { return { x: x, y: y, a: 40, t: 92, hu: 21, hv: 21 }; };

  // a shape from points on the floor plane, h high, with its top at z: only the faces to the front get a side
  function slabOf(x, y, pts, h, top, side) {
    var T = pts.map(function (q) { return Q(x, y, q[0], q[1]); }), s = '';
    T.forEach(function (a, i) { var b = T[(i + 1) % T.length]; if (b[0] < a[0]) return; s += '<path d="' + poly([a, b, [b[0], b[1] + h], [a[0], a[1] + h]]) + '" fill="' + side + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; });
    return s + '<path d="' + poly(T) + '" fill="' + top + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
  }
  // Ship: a small ship on the water, long along U, with its bow at the front. In this course: the code that depends on a
  // signal (a bank that waits for a heartbeat), or a thing that arrives one time.
  // o: mat ({top, side} of the hull, default blue), load (true: boxes on the deck), highlight, enter, dim.
  // (x, y) is the outline top; the water is at y + 40. Outline G.ship(x, y).
  function Ship(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', m = o.mat || { top: '#a9c9ea', side: '#5d8fc7' };
    if (o.highlight) s += ring(x, F, 35, 22);
    s += '<path d="' + poly([Q(x, F, -29, -16), Q(x, F, -29, 16), Q(x, F, 29, 16), Q(x, F, 29, -16)]) + '" fill="#bfe0ee" stroke="#8fc1d6" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-13, -12], [11, -12.5], [-17, 11], [16, 11]].forEach(function (q) { var c = Q(x, F, q[0], q[1]); s += '<path d="M' + P([c[0] - 6, c[1]]) + ' q3,-2.6 6,0 t6,0" fill="none" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'; });
    s += slabOf(x, F - 12, [[-22, -9], [12, -9], [25, 0], [12, 9], [-22, 9]], 12, m.top, m.side);
    var c = Q(x, F - 24, -9, 0); s += prism(c[0], c[1], 9, 6, 12, PAPER, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(c[0], c[1], 6) + '"><circle cx="-4.6" cy="5.6" r="2.2" fill="#8fc1d6" stroke="' + INK + '" stroke-width="1"/><circle cx="4" cy="5.6" r="2.2" fill="#8fc1d6" stroke="' + INK + '" stroke-width="1"/></g>';
    c = Q(x, F - 24, -12, 1); s += cyl(c[0], c[1] - 10, 4, 10, { top: '#3d3947', side: '#d8564b' }, { shadow: false, sw: 1.2 });
    if (o.load) [[7, 3], [7, -4]].forEach(function (q) { var b = Q(x, F - 12, q[0], q[1]); s += prism(b[0], b[1] - 8, 4.6, 3.2, 8, WOOD, { shadow: false, sw: 1.1 }); });
    return wrapG('ido-ship', s, o);
  }
  G.ship = function (x, y) { return { x: x, y: y, a: 45, t: 40, hu: 29, hv: 16 }; };

  // ---- the piano shop of exec-06 ----
  // Piano: an upright piano with a price label on its top. In this course: a CompletableFuture; the label is its value.
  // o: label (6 characters at most; none: the label is empty), tone ('wait': yellow, 'ok': green, 'bad': red), mat, highlight, enter,
  //    dim. (x, y) is the top edge of the label; the top of the piano is at y + 24, the floor at y + 70. Outline G.piano(x, y).
  function Piano(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 70, s = '', hu = 30, hv = 9, m = o.mat || { top: '#8d5a3b', side: '#6b4029' }, g = '';
    if (o.highlight) s += ring(x, F, hu + 8, hv + 13);
    s += prism(x, F - 46, hu, hv, 46, m, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, F - 46, hv) + '"><rect x="-25" y="5" width="50" height="13" rx="1.4" fill="#a9704c" stroke="' + INK + '" stroke-width=".9"' + NS + '/><rect x="-25" y="32" width="50" height="10" rx="1.4" fill="#a9704c" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>';
    var c = Q(x, F - 24, 0, -hv - 5); s += prism(c[0], c[1], hu, 6, 5, m, { shadow: false, sw: 1.3 });
    [-1, 1].forEach(function (e) { var q = Q(x, F - 19, e * (hu - 3), -hv - 8); s += prism(q[0], q[1], 2, 2, 19, m, { shadow: false, sw: 1.1 }); });
    for (var i = 0; i < 13; i++) g += '<rect x="' + n(-26 + i * 4) + '" y="-4.4" width="4" height="8.8" fill="#fff" stroke="' + INK + '" stroke-width=".7"' + NS + '/>';
    for (i = 0; i < 12; i++) if (i % 7 !== 2 && i % 7 !== 6) g += '<rect x="' + n(-23.4 + i * 4) + '" y="-.4" width="2.8" height="5" fill="' + INK + '"/>';
    s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    var f = { wait: '#ffe9a8', ok: '#d3ebc6', bad: '#f8d5cf' }[o.tone] || '#fff', k = Q(x, y, 0, 2);
    s += prism(k[0], k[1], 25, 1.4, 22, { top: '#fff', side: '#e7ddd0' }, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(k[0], k[1], 1.4) + '"><rect x="-23.6" y="1.8" width="47.2" height="18.6" rx="1.4" fill="' + f + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + (o.label ? txt(0, 16, o.label, 13.4, { weight: 800, max: 42 }) : '<path d="M-14,11.4 H14" stroke="' + INK + '" stroke-opacity=".3" stroke-width="1.8" stroke-linecap="round"' + NS + '/>') + '</g>';
    return wrapG('ido-piano', s, o);
  }
  G.piano = function (x, y) { return { x: x, y: y, a: 42, t: 70, hu: 32, hv: 21 }; };

  // ---- the summer camp of exec-07 ----
  // CampFire: a fire with stones and a grill. In this course: the first step of a pipeline, which can throw.
  // o: meat ('ok' default | 'burnt': black, with smoke | 'none'), highlight, enter, dim. (x, y) is the grill, in the middle; floor at
  //    y + 30. Outline G.campFire(x, y).
  function CampFire(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', st = o.meat || 'ok', i, a;
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="44" ry="22" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="30" ry="15" fill="#57504a" stroke="' + INK + '" stroke-width="1.2"/>';
    var stone = function (k) { a = k * Math.PI / 5; return '<ellipse cx="' + n(x + 29 * Math.cos(a)) + '" cy="' + n(F - 2 + 14.5 * Math.sin(a)) + '" rx="7" ry="5.4" fill="' + (k % 2 ? '#cfc9c1' : '#b9b1a7') + '" stroke="' + INK + '" stroke-width="1.3"/>'; };
    for (i = 5; i < 10; i++) s += stone(i);
    s += '<path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="' + INK + '" stroke-width="8" stroke-linecap="round"/><path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="#a9704c" stroke-width="5.4" stroke-linecap="round"/>';
    s += '<path d="M' + P([x - 13, F - 2]) + ' q-3,-12 5,-19 q1,6 4,7 q0,-9 6,-13 q1,9 6,12 q2,-3 2,-5 q6,9 1,18 Z" fill="#f2a03d" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([x - 6, F - 2]) + ' q-2,-8 4,-11 q1,4 4,4 q4,4 1,7 Z" fill="#ffe08a"/>';
    for (i = 0; i < 5; i++) s += stone(i);
    [-24, 24].forEach(function (d) { s += '<path d="M' + P([x + d, F - 2]) + ' V' + n(y - 1) + '" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>'; });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="27" ry="13.5" fill="#8d8894" fill-opacity=".35" stroke="' + INK + '" stroke-width="2.2"/>';
    [-14, -5, 5, 14].forEach(function (d) { var h = 13.5 * Math.sqrt(1 - d * d / 729); s += '<path d="M' + P([x + d, y - h]) + ' V' + n(y + h) + '" stroke="' + INK + '" stroke-width="1.2"/>'; });
    if (st !== 'none') s += '<path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" transform="translate(0 3)" fill="' + (st === 'burnt' ? '#1c1a18' : '#7a3b28') + '"/><path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" fill="' + (st === 'burnt' ? '#3a3634' : '#b5624a') + '" stroke="' + INK + '" stroke-width="1.4"/>' + (st === 'burnt' ? '' : '<ellipse cx="' + n(x + 5) + '" cy="' + n(y - 3) + '" rx="4" ry="2.2" fill="#f3d9c4" stroke="' + INK + '" stroke-width=".8"/>');
    if (st === 'burnt') s += '<path d="M' + P([x - 8, y - 13]) + ' q-5,-6 0,-12 t0,-11 M' + P([x + 1, y - 13]) + ' q-5,-6 0,-12 t0,-13 M' + P([x + 10, y - 13]) + ' q-5,-6 0,-12 t0,-9" fill="none" stroke="#8d8894" stroke-width="2.8" stroke-linecap="round"/>';
    return wrapG('ido-campfire', s, o);
  }
  G.campFire = function (x, y) { return { x: x, y: y, a: 40, t: 34, hu: 22, hv: 22 }; };

  // ---- the vote count of exec-08 ----
  // CountTable: a person behind a table with a stack of bundles; the largest bundle is at the bottom. In this course: a worker of a
  // ForkJoinPool and its deque.
  // o: stack (a list of heights in px, the bottom one first, 5 at most, default [9, 6, 4, 3]), work (true: an open bundle in front of
  //    the person), person (false: nobody), shirt, skin, hair, bun, glasses, face, mat, highlight, enter, dim.
  // (x, y) is the top-face centre of the table (64 x 28); floor at y + 26. Outline G.countTable(x, y).
  function CountTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 14, s = '', L = (o.stack || [9, 6, 4, 3]).slice(0, 5), z = 0, c;
    var COL = [{ top: '#cfe3f6', side: '#8fb6e0' }, { top: '#f6d9c0', side: '#e0a577' }, { top: '#d3ebc6', side: '#93c07c' }, { top: '#e6dcf6', side: '#b79ce6' }, { top: '#ffe9a8', side: '#efb041' }];
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 13);
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -14, 0);
    L.forEach(function (h, i) { z += h; s += prism(c[0], c[1] - z, 11, 8, h, COL[i % 5], { shadow: false, sw: 1.2 }); });
    if (o.work) { c = Q(x, y, 15, -1); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-10" y="-8" width="9" height="13" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><rect x="2" y="-7" width="9" height="13" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M-8,-4.5 h5 M-8,-1.5 h5 M4,-3.5 h5 M4,-.5 h5" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/></g>'; }
    return wrapG('ido-counttable', s, o);
  }
  G.countTable = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 34, hv: 16 }; };

  // BallotBox: a box with a slot and a vote that goes in. In this course: the data that a job splits.
  // o: big (true: a large heap of votes lies next to the slot), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at
  //    y + 32. Outline G.ballotBox(x, y).
  function BallotBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = o.big ? 24 : 15, hv = o.big ? 18 : 13, h = 32, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || { top: '#cfe3f6', side: '#7fa9d6' }, { sdy: 4, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y, -9, -1.8), Q(x, y, -9, 1.8), Q(x, y, 9, 1.8), Q(x, y, 9, -1.8)]) + '" fill="#2b2833" stroke="' + INK + '" stroke-width="1"/>';
    s += '<path d="' + poly([Q(x, y, -6, 0), Q(x, y, 6, 0), Q(x, y, 6, 0, 15), Q(x, y, -6, 0, 15)]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-10" y="8" width="20" height="17" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-5,16.4 l3.6,4 l7,-8.4" fill="none" stroke="#3f9a52" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
    return wrapG('ido-ballotbox', s, o);
  }
  G.ballotBox = function (x, y) { return { x: x, y: y, a: 38, t: 32, hu: 22, hv: 18 }; };

  // ---- the laundry of exec-09 ----
  // Washer: a washing machine with a round window. In this course: the work of a pool, one task at a time.
  // o: state ('off' default | 'run': water in the window | 'bad': red water, a task that failed), highlight, enter, dim.
  // (x, y) is the top-face centre (36 x 30); floor at y + 48. Outline G.washer(x, y).
  function Washer(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 20, hv = 16, h = 48, s = '', st = o.state || 'off', g;
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, PAPER, { sdy: 4, sw: 1.6 });
    g = '<path d="M' + (-hu) + ',11 H' + hu + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-16" y="3.4" width="12" height="4.6" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="6" cy="5.8" r="2.2" fill="' + (st === 'bad' ? '#e5534b' : '#9fd28f') + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="13" cy="5.8" r="2.2" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += '<circle cx="0" cy="28.5" r="14" fill="#cdd5df" stroke="' + INK + '" stroke-width="1.5"' + NS + '/><circle cx="0" cy="28.5" r="10.4" fill="' + (st === 'off' ? '#57606b' : '#eaf6fb') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    if (st !== 'off') g += '<path d="M-10.2,29.5 q5,-4 10,0 t10.2,0 a10.4,10.4 0 0 1 -20.2,0 Z" fill="' + (st === 'bad' ? '#e98a80' : '#8fc1e0') + '"/><path d="M-4,33 l3,-4 l4,3 l3,-2 l-1,6 h-8 Z" fill="' + (st === 'bad' ? '#c0392b' : '#fff') + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-washer', s, o);
  }
  G.washer = function (x, y) { return { x: x, y: y, a: 38, t: 48, hu: 20, hv: 16 }; };

  // Basket: a laundry basket with shirts and an order ticket. In this course: one task with its context (the request id).
  // o: tag (6 characters at most), bad (true: the ticket is red), empty (true: no shirts), n (more baskets behind it: 0 to 2),
  //    highlight, enter, dim. (x, y) is the centre of the rim; floor at y + 26. Outline G.basket(x, y).
  function Basket(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="' + (o.n ? 46 : 34) + '" ry="' + (o.n ? 23 : 17) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    var one = function (bx, by) {
      var g = '<ellipse cx="' + n(bx) + '" cy="' + n(by + 27) + '" rx="22" ry="10" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
      if (!o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#a9814c" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([bx - 18, by]) + ' q1,-15 11,-13 q5,-7 12,-1 q12,0 13,14 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([bx - 8, by - 12]) + ' q3,6 10,4 M' + P([bx + 6, by - 12]) + ' q0,7 6,10" fill="none" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1.1"/>';
      g += '<path d="M' + P([bx - 22, by]) + ' L' + P([bx - 17, by + 25]) + ' A17,7 0 0 0 ' + P([bx + 17, by + 25]) + ' L' + P([bx + 22, by]) + ' A22,9 0 0 1 ' + P([bx - 22, by]) + ' Z" fill="#e6c48f" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      g += '<path d="M' + P([bx - 20.6, by + 9]) + ' A20.6,8.6 0 0 0 ' + P([bx + 20.6, by + 9]) + ' M' + P([bx - 19, by + 17]) + ' A19,8 0 0 0 ' + P([bx + 19, by + 17]) + '" fill="none" stroke="#b98a4f" stroke-width="1.4"/>';
      if (o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#a9814c" stroke="' + INK + '" stroke-width="1.4"/>';
      return g;
    };
    for (i = Math.min(2, o.n || 0); i > 0; i--) s += one(x + i * 20, y - i * 5);
    s += one(x, y);
    if (o.tag) s += '<rect x="' + n(x - 25) + '" y="' + n(y + 6) + '" width="50" height="18" rx="2.4" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#c0392b' : INK) + '" stroke-width="1.4"/>' + txt(x, y + 19.6, o.tag, 13, { weight: 800, max: 44 });
    return wrapG('ido-basket', s, o);
  }
  G.basket = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 18, hv: 18 }; };

  // ---- the attic of co-07 ----
  // Typist: a person behind a table with a typewriter. In this course: the collector of a flow, which handles one value at a time.
  // o: lines (0 to 4 typed lines on the paper, default 1), torn (true: the paper is torn), person (false: nobody), shirt, skin, hair,
  //    bun, glasses, face, mat, highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 26. Outline G.typist(x, y).
  function Typist(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 16, s = '', c, i, L = o.lines == null ? 1 : o.lines;
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 1, 0);
    s += prism(c[0], c[1] - 6, 14, 9, 6, DARK, { shadow: false, sw: 1.2 });
    c = [c[0], c[1] - 6];
    s += prism(Q(c[0], c[1], 0, 4)[0], Q(c[0], c[1], 0, 4)[1] - 7, 15, 3.4, 7, DARK, { shadow: false, sw: 1.2 });
    for (i = 0; i < 8; i++) { var k = Q(c[0], c[1], -9 + (i % 4) * 6, i < 4 ? -2.4 : -6); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2" ry="1.2" fill="#f4f1ec"/>'; }
    var p = Q(c[0], c[1] - 7, 0, 4), g = '<path d="' + (o.torn ? 'M-11,0 V-19 l4,4 l4,-6 l5,7 l4,-5 l5,4 V0 Z' : 'M-11,0 V-25 H11 V0 Z') + '" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/>';
    for (i = 0; i < Math.min(4, L); i++) g += '<path d="M-7.5,' + (-4.6 - i * 4.4) + ' h' + [15, 12, 15, 10][i] + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.5"' + NS + '/>';
    s += '<g transform="' + onLeft(p[0], p[1], 0) + '">' + g + '</g>';
    return wrapG('ido-typist', s, o);
  }
  G.typist = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 30, hv: 18 }; };

  // FloorLamp: a lamp on a long foot. In this course: the code that runs at each end, such as onCompletion or finally.
  // o: on (default true), highlight, enter, dim. (x, y) is the centre of the shade; floor at y + 46. Outline G.floorLamp(x, y).
  function FloorLamp(o) {
    o = o || {}; var x = o.x, y = o.y, on = o.on !== false, s = '';
    if (o.highlight) s += ring(x, y + 46, 20, 20);
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="38" ry="19" fill="#ffe9a8" opacity=".55"/>';
    s += cyl(x, y + 42, 11, 4, DARK.top, DARK.side) + '<path d="M' + P([x, y + 42]) + ' V' + n(y + 8) + '" stroke="' + INK + '" stroke-width="5"/><path d="M' + P([x, y + 42]) + ' V' + n(y + 8) + '" stroke="#8b929c" stroke-width="2.4"/>';
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 10) + '" rx="14" ry="6" fill="#fff3c4" stroke="' + INK + '" stroke-width="1"/>';
    s += '<path d="M' + P([x - 10, y - 12]) + ' L' + P([x - 19, y + 9]) + ' A19,7.6 0 0 0 ' + P([x + 19, y + 9]) + ' L' + P([x + 10, y - 12]) + ' A10,4 0 0 0 ' + P([x - 10, y - 12]) + ' Z" fill="' + (on ? '#ffd45e' : '#9aa1ab') + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 12) + '" rx="10" ry="4" fill="' + (on ? '#fff3c4' : '#7d848e') + '" stroke="' + INK + '" stroke-width="1.3"/>';
    return wrapG('ido-floorlamp', s, o);
  }
  G.floorLamp = function (x, y) { return { x: x, y: y, a: 24, t: 48, hu: 13, hv: 13 }; };

  // ---- the beach of co-08 ----
  // BeachFlag: a flag on a mast that stands in the sand. In this course: a StateFlow, which has one value at each point in time.
  // o: color ('yellow' default | 'green' | 'red' | 'blue'), box (true: the rope is in a locked box: a read-only type for callers), highlight,
  //    enter, dim. (x, y) is the top of the mast; floor at y + 86. Outline G.beachFlag(x, y).
  function BeachFlag(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = { yellow: ['#ffd45e', '#e0a92c'], green: ['#8fd08a', '#4f9a55'], red: ['#f0796d', '#c0392b'], blue: ['#9cc4ee', '#4f86c6'] }[o.color || 'yellow'];
    if (o.highlight) s += ring(x, y + 86, 26, 26);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 86) + '" rx="27" ry="13" fill="#f0dcae" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(y + 83) + '" rx="15" ry="6.5" fill="#f9ecca"/>';
    s += '<path d="M' + P([x, y + 84]) + ' V' + n(y) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P([x, y + 84]) + ' V' + n(y) + '" stroke="#e8e4dc" stroke-width="2.8" stroke-linecap="round"/><path d="M' + P([x + 4.6, y + 74]) + ' V' + n(y + 6) + '" stroke="' + INK + '" stroke-width="1" stroke-opacity=".6"/>';
    s += '<path d="M' + P([x + 2, y + 3]) + ' q12,-5 22,1 t20,1 v25 q-10,4 -20,-1 t-22,-1 Z" fill="' + c[0] + '" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M' + P([x + 24, y + 4.5]) + ' q10,5 20,.6 v24.6 q-10,4 -20,-.8 Z" fill="' + c[1] + '" opacity=".45"/>';
    if (o.box) { s += prism(x, y + 54, 8, 6, 14, DARK, { shadow: false, sw: 1.3 }); s += '<g transform="' + onLeft(x, y + 54, 6) + '"><path d="M-3,6 v-2 a3,3 0 0 1 6,0 v2" fill="none" stroke="#ffd45e" stroke-width="1.6"' + NS + '/><rect x="-4" y="5.6" width="8" height="5.6" rx="1" fill="#ffd45e"/></g>'; }
    return wrapG('ido-beachflag', s, o);
  }
  G.beachFlag = function (x, y) { return { x: x + 6, y: y, a: 34, t: 88, hu: 18, hv: 18 }; };

  // Horn: a loudspeaker on a post. In this course: a SharedFlow, which gives an event to the listeners of that time.
  // o: on (true: sound comes out), highlight, enter, dim. (x, y) is the top; floor at y + 60. Outline G.horn(x, y).
  function Horn(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 60, 20, 20);
    s += cyl(x, y + 56, 12, 4, DARK.top, DARK.side) + '<path d="M' + P([x, y + 56]) + ' V' + n(y + 16) + '" stroke="' + INK + '" stroke-width="5.4"/><path d="M' + P([x, y + 56]) + ' V' + n(y + 16) + '" stroke="#8b929c" stroke-width="2.8"/>';
    s += '<path d="M' + P([x + 13, y + 8]) + ' L' + P([x - 12, y - 2]) + ' L' + P([x - 12, y + 30]) + ' L' + P([x + 13, y + 20]) + ' Z" fill="#f0a077" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><rect x="' + n(x + 12) + '" y="' + n(y + 6) + '" width="10" height="16" rx="2.4" fill="#57606b" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(x - 12) + '" cy="' + n(y + 14) + '" rx="6.6" ry="16.4" fill="#f8d2b8" stroke="' + INK + '" stroke-width="1.6"/><ellipse cx="' + n(x - 11) + '" cy="' + n(y + 14) + '" rx="2.6" ry="6.6" fill="#57606b"/>';
    if (o.on) s += '<path d="M' + P([x - 23, y + 4]) + ' q-6,10 0,20 M' + P([x - 30, y - 2]) + ' q-9,16 0,32" fill="none" stroke="#e0762f" stroke-width="2.6" stroke-linecap="round"/>';
    return wrapG('ido-horn', s, o);
  }
  G.horn = function (x, y) { return { x: x, y: y, a: 34, t: 62, hu: 16, hv: 14 }; };

  // Visitor: the person of the object Person, with an outline that is taller, so a name "over" it is clear of the head. In this
  // course: a thread or a coroutine at the back of the drawing.
  // o: all the options of Person, and cap (a colour: a cap on the head). (x, y) is as in Person. Outline G.visitor(x, y).
  function Visitor(o) {
    o = o || {}; var x = o.x, y = o.y, k = {}, q, s = '';
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'cap') k[q] = o[q];
    s = D.Person(k);
    if (o.cap) s += '<path d="M' + P([x - 9.4, y - 12.5]) + ' a9.4,9.6 0 0 1 18.8,0 Z" fill="' + o.cap + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([o.face === 'left' ? x - 15 : x + 15, y - 12.2]) + ' H' + n(x) + '" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/>';
    return wrapG('ido-visitor', s, o);
  }
  G.visitor = function (x, y) { return { x: x, y: y, a: 44, t: 40, hu: 11, hv: 11 }; };

  // ---- the flower shop of co-09 ----
  // FlowerShelf: a low shelf with places for bunches of flowers. In this course: a channel with its capacity.
  // o: places (1 to 4, default 2), full (how many places have flowers, default 0), closed (true: a card that says "end" hangs at the
  //    front: the channel is closed), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 24. Outline
  //    G.flowerShelf(x, y).
  function FlowerShelf(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(4, o.places || 2)), hu = 27, hv = 13, s = '', i, c, w = 2 * hu / m;
    if (o.highlight) s += ring(x, y + 24, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 24, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    for (i = 1; i < m; i++) s += '<path d="M' + P(Q(x, y, -hu + i * w, -hv)) + ' L' + P(Q(x, y, -hu + i * w, hv)) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2" stroke-dasharray="3 2.4"/>';
    for (i = 0; i < Math.min(m, o.full || 0); i++) { c = Q(x, y, -hu + (i + .5) * w, 0); s += bunch(c[0], c[1], i); }
    if (o.closed) s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-17" y="4" width="34" height="16" rx="1.6" fill="#fff" stroke="#c0392b" stroke-width="1.4"' + NS + '/>' + txt(0, 16.6, 'end', 13, { weight: 800 }) + '</g>';
    return wrapG('ido-flowershelf', s, o);
  }
  function bunch(x, y, i) {
    var C = [['#f0796d', '#ffd45e'], ['#f6a8c8', '#fff'], ['#b79ce6', '#ffd45e'], ['#ffd45e', '#f0796d']][i % 4], s = '<path d="M' + P([x - 6, y - 9]) + ' L' + P([x - 3.6, y + 2]) + ' H' + n(x + 3.6) + ' L' + P([x + 6, y - 9]) + ' Z" fill="#6fae63" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    [[-6.6, -12], [6.6, -12], [0, -17], [0, -10.4]].forEach(function (q, k) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="4.8" fill="' + C[k % 2 && k > 1 ? 1 : 0] + '" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="1.5" fill="' + (k === 3 ? C[0] : '#ffe9a8') + '"/>'; });
    return s;
  }
  G.flowerShelf = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 28, hv: 14 }; };

  // Van: a delivery van with its side to the front. In this course: the caller that waits for the end of a loop, or for a full result.
  // o: load (true: flowers stand on its roof rack), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 40.
  //    Outline G.van(x, y).
  function Van(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 14, s = '', c, m = o.mat || { top: '#e6f0fb', side: '#9cc4ee' }, g;
    if (o.highlight) s += ring(x, y + 40, hu + 12, hv + 8);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 38) + '" rx="42" ry="20" fill="' + SHADOW + '" opacity=".18" filter="url(#ido-blur-md)"/>';
    c = Q(x, y, hu + 4, 0); s += prism(Q(x, y, -5, 0)[0], Q(x, y, -5, 0)[1], hu - 5, hv, 33, m, { shadow: false, sw: 1.5 });
    c = Q(x, y, hu - 2, 0); s += prism(c[0], c[1] + 14, 8, hv, 19, m, { shadow: false, sw: 1.5 });
    g = '<rect x="-29" y="6" width="32" height="15" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="-13" cy="13.5" r="5" fill="#f0796d" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="-13" cy="13.5" r="1.8" fill="#ffe9a8"/><rect x="7" y="5" width="11" height="10" rx="1.4" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    [-20, 20].forEach(function (q) { g += '<circle cx="' + q + '" cy="33.6" r="6.6" fill="#39414b" stroke="' + INK + '" stroke-width="1.4"' + NS + '/><circle cx="' + q + '" cy="33.6" r="2.6" fill="#cdd5df"/>'; });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.load) [-22, -7, 8].forEach(function (u, i) { c = Q(x, y, u, 0); s += bunch(c[0], c[1], i); });
    return wrapG('ido-van', s, o);
  }
  G.van = function (x, y) { return { x: x, y: y, a: 46, t: 40, hu: 34, hv: 16 }; };

  // ---- the theatre of co-10 ----
  // TheatreStage: a small theatre stage with red curtains. In this course: a test that runs in the test scope.
  // o: open (true: the curtains are at the sides), crown (true: a crown lies on a stand in the middle), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 80. Outline G.theatreStage(x, y).
  function TheatreStage(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 10, s = '', g = '', i, R = '#d9584c', E = '#a93a30';
    if (o.highlight) s += ring(x, y + 80, hu + 8, hv + 12);
    s += prism(x, y + 68, hu, hv + 5, 12, WOOD, { sdy: 4, sw: 1.5 });
    g += '<rect x="' + -hu + '" y="4" width="' + 2 * hu + '" height="62" fill="#3a3350" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
    if (o.open) {
      g += '<ellipse cx="0" cy="62" rx="20" ry="4" fill="#ffe9a8" opacity=".8"/><path d="M-9,4 L-20,62 H20 L9,4 Z" fill="#ffe9a8" opacity=".22"/>';
      if (o.crown) g += '<path d="M-5,62 V48 H5 V62 Z" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-10,47 V32 l5,6 l5,-9 l5,9 l5,-6 V47 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/><circle cx="0" cy="42" r="2" fill="#e5534b"/>';
      [-1, 1].forEach(function (k) { g += '<path d="M' + k * hu + ',4 H' + k * 13 + ' q' + k * 3 + ',30 ' + k * 14 + ',34 q' + k * 1 + ',14 ' + k * -1 + ',28 H' + k * hu + ' Z" fill="' + R + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/><path d="M' + k * 31 + ',8 V62 M' + k * 24 + ',8 q' + k * 2 + ',20 ' + k * 5 + ',26" fill="none" stroke="' + E + '" stroke-width="1.4"' + NS + '/>'; });
    } else {
      g += '<rect x="' + -hu + '" y="4" width="' + 2 * hu + '" height="62" fill="' + R + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';
      for (i = -3; i <= 3; i++) g += '<path d="M' + i * 9.6 + ',12 V65" stroke="' + (i ? E : INK) + '" stroke-width="1.5"' + NS + '/>';
    }
    g += '<path d="M' + -hu + ',2 H' + hu + ' V12 q-6.3,7 -12.6,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.7,0 q-6.3,7 -12.6,0 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv - 8) + '">' + g + '</g>';
    return wrapG('ido-theatrestage', s, o);
  }
  G.theatreStage = function (x, y) { return { x: x, y: y, a: 44, t: 80, hu: 40, hv: 14 }; };

  // FogMachine: a box on wheels that blows fog. In this course: a coroutine that never ends (a poll loop, a collector).
  // o: on (true: fog comes out), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.fogMachine(x, y).
  function FogMachine(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 18, hv = 12, s = '', c;
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 24, { top: '#cdd5df', side: '#8b95a3' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><circle cx="-8" cy="11" r="6" fill="#39414b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="7" cy="8" r="2.4" fill="' + (o.on ? '#8fd08a' : '#f0796d') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M2,16 h11" stroke="' + INK + '" stroke-width="1.6"' + NS + '/></g>';
    if (o.on) { c = Q(x, y, -8, hv); [[-9, 15, 6], [-18, 20, 8], [-30, 19, 8], [-25, 28, 8], [-13, 27, 6]].forEach(function (q) { s += '<circle cx="' + n(c[0] + q[0]) + '" cy="' + n(c[1] + q[1]) + '" r="' + q[2] + '" fill="#eef3f8" stroke="#9aa7b6" stroke-width="1.2"/>'; }); }
    return wrapG('ido-fogmachine', s, o);
  }
  G.fogMachine = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 20, hv: 14 }; };

  // ---- the bicycle shop of co-11 ----
  // Bicycle: a bicycle on a low stand, with its side along U. In this course: the job that the code must end (a request).
  // o: wheel (false: the front wheel is missing), color, flag (true: a start number is on it: it is ready for the race), highlight,
  //    enter, dim. (x, y) is the top edge; floor at y + 56. Outline G.bicycle(x, y).
  function Bicycle(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', c = o.color || '#e5534b';
    if (o.highlight) s += ring(x, y + 56, 42, 16);
    s += prism(x, y + 52, 30, 7, 4, WOOD, { sdy: 3, sw: 1.3 });
    var wh = function (cx) { var k = '<circle cx="' + cx + '" cy="36" r="14" fill="none" stroke="' + INK + '" stroke-width="4.6"/><circle cx="' + cx + '" cy="36" r="14" fill="none" stroke="#6b7480" stroke-width="1.8"/>', i; for (i = 0; i < 4; i++) k += '<path d="M' + n(cx - 12.6 * Math.cos(i * Math.PI / 4)) + ',' + n(36 - 12.6 * Math.sin(i * Math.PI / 4)) + ' L' + n(cx + 12.6 * Math.cos(i * Math.PI / 4)) + ',' + n(36 + 12.6 * Math.sin(i * Math.PI / 4)) + '" stroke="#8b95a3" stroke-width=".9"/>'; return k + '<circle cx="' + cx + '" cy="36" r="2.6" fill="#cdd5df" stroke="' + INK + '" stroke-width="1"/>'; };
    g += wh(-21) + (o.wheel === false ? '<circle cx="21" cy="36" r="14" fill="none" stroke="#c0392b" stroke-width="1.6" stroke-dasharray="3.4 3"/>' : wh(21));
    var F = 'M-21,36 L-9,18 H12 L-2,36 Z M-2,36 L-11,14 M21,36 L11,12';
    g += '<path d="' + F + '" fill="none" stroke="' + INK + '" stroke-width="5.6" stroke-linejoin="round" stroke-linecap="round"/><path d="' + F + '" fill="none" stroke="' + c + '" stroke-width="3" stroke-linejoin="round" stroke-linecap="round"/>';
    g += '<path d="M-17,12.6 H-6" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/><path d="M11,12 L10,8 H17 q4,1 3,5" fill="none" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/><circle cx="-2" cy="36" r="4" fill="#cdd5df" stroke="' + INK + '" stroke-width="1.4"/>';
    if (o.flag) g += '<rect x="-7" y="17" width="16" height="13" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M-3.4,23.6 l3,3.4 l5.4,-6.6" fill="none" stroke="#3f9a52" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    return wrapG('ido-bicycle', s, o);
  }
  G.bicycle = function (x, y) { return { x: x, y: y, a: 46, t: 56, hu: 36, hv: 8 }; };

  // begin PackDesk
  // PackDesk: a person behind a packing table, with a notepad that stands at its front. In this course: a worker thread in a loop; the
  // notepad is a register, which no rule updates, and the out tray is a store buffer.
  // o: pad (the word on the notepad, 5 characters at most; none: no notepad), boxes (0 to 9 packed boxes), tray (true: an out tray with
  //    a letter in it), water (true: a bottle of water), person (false: nobody), shirt, skin, hair, bun, glasses, face, mat, highlight,
  //    enter, dim. (x, y) is the top-face centre of the table (76 x 32); floor at y + 26. Outline G.packDesk(x, y).
  function PackDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 16, s = '', c, i, m = Math.max(0, Math.min(9, o.boxes || 0));
    if (o.highlight) s += ring(x, y + 26, hu + 5, hv + 10);
    if (o.person !== false) { c = Q(x, y + 26, -16, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'right', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { c = Q(x, y, 6 + Math.floor(i / 3) * 13, 4); s += prism(c[0], c[1] - 10 * (i % 3 + 1), 6, 8, 10, { top: '#d9a679', side: '#8a5a3b' }, { shadow: false, sw: 1.2 }) + '<path d="M' + P(Q(c[0], c[1] - 10 * (i % 3 + 1), 0, -8)) + ' L' + P(Q(c[0], c[1] - 10 * (i % 3 + 1), 0, 8)) + '" stroke="#f0796d" stroke-width="2.2"/>'; }
    if (o.tray) { c = Q(x, y, 22, 0); s += prism(c[0], c[1] - 5, 12, 10, 5, 'purple', { shadow: false, sw: 1.3 }); s += '<path d="' + poly([Q(c[0], c[1] - 7, -9, -7), Q(c[0], c[1] - 7, -9, 7), Q(c[0], c[1] - 7, 9, 7), Q(c[0], c[1] - 7, 9, -7)]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P(Q(c[0], c[1] - 7, -9, -7)) + ' L' + P(Q(c[0], c[1] - 7, 0, 1)) + ' L' + P(Q(c[0], c[1] - 7, 9, -7)) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.1"/>'; }
    if (o.water) { c = Q(x, y, 7, -10); s += cyl(c[0], c[1] - 18, 5, 18, { top: '#e3f3fb', side: '#a9d4ea' }, { sw: 1.3 }) + cyl(c[0], c[1] - 24, 2.6, 5, 'blue', { sw: 1.2 }); }
    if (o.pad != null && o.pad !== '') { c = Q(x, y, -17, -11); s += prism(c[0], c[1] - 20, 18, 1.6, 20, { top: '#efb041', side: '#ffe9a8' }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(c[0], c[1] - 20, 1.6) + '">' + txt(0, 15, o.pad, 13, { weight: 800, max: 32 }) + '<path d="M-14,3 H14" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.6" stroke-dasharray="1.6 2.4"/></g>'; }
    return wrapG('ido-packdesk', s, o);
  }
  G.packDesk = function (x, y) { return { x: x, y: y, a: 56, t: 26, hu: 40, hv: 18 }; };
  // end PackDesk

  // begin Nurse
  // Nurse: a person with a cap with a red cross, who holds a clipboard. In this course: a thread and the value that it sees.
  // o: note (the word on the clipboard, 4 characters at most; none: an empty sheet), sleep (true: the thread waits and uses no core), and
  //    all the options of Person. (x, y) is the outline top of a Person: feet at y + 40. Outline G.nurse(x, y).
  function Nurse(o) {
    o = o || {}; var x = o.x, y = o.y, k = {}, q, s, hx = x + (o.face === 'left' ? -.6 : .6), hy = y - 14.5;
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'note' && q !== 'sleep') k[q] = o[q];
    k.hold = 'none'; s = D.Person(k);
    s += '<path d="M' + P([hx - 7.6, hy - 5]) + ' L' + P([hx - 9.4, hy - 14]) + ' Q' + P([hx, hy - 18.6]) + ' ' + P([hx + 9.4, hy - 14]) + ' L' + P([hx + 7.6, hy - 5]) + ' Q' + P([hx, hy - 8.4]) + ' ' + P([hx - 7.6, hy - 5]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([hx, hy - 14.6]) + ' v6 M' + P([hx - 3, hy - 11.6]) + ' h6" stroke="#d8443b" stroke-width="2.2"/>';
    s += '<rect x="' + n(x - 17) + '" y="' + n(y + 5.5) + '" width="34" height="20" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.5"/><rect x="' + n(x - 5) + '" y="' + n(y + 3.2) + '" width="10" height="4.4" rx="1.4" fill="#8b95a3" stroke="' + INK + '" stroke-width="1"/>';
    s += o.note != null && o.note !== '' ? txt(x, y + 21, o.note, 13, { weight: 800, max: 29 }) : '<path d="M' + P([x - 11, y + 13]) + ' h22 M' + P([x - 11, y + 18.6]) + ' h15" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.5" stroke-linecap="round"/>';
    if (o.sleep) s += ctxt(x + 17, y - 18, 'z', 14, '#5b92dc') + ctxt(x + 25, y - 28, 'z', 17, '#5b92dc');
    return wrapG('ido-nurse', s, o);
  }
  G.nurse = function (x, y) { return { x: x, y: y, a: 26, t: 40, hu: 13, hv: 13 }; };
  // end Nurse

  // begin DrugCabinet
  // DrugCabinet: a white steel cabinet with a red cross, one lock and a lamp on its top. In this course: a lock that two threads share, or
  // a volatile flag (the lamp).
  // o: open (true: the door is open), sheets (0 to 3 sheets inside), lamp ('off' default | 'on': green), mat (the body), highlight, enter,
  //    dim. (x, y) is the top-face centre (48 x 30); floor at y + 66. Outline G.drugCabinet(x, y).
  function DrugCabinet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 24, hv = 15, h = 66, s = '', g = '', i, a, b, w;
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || { top: '#ffffff', side: '#dfe6ee' }, { sdy: 4, sw: 1.5 });
    if (o.open) {
      g = '<rect x="-20" y="5" width="40" height="57" fill="#b9c6d4" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-20,24 H20 M-20,43 H20" stroke="' + INK + '" stroke-width="1.6"' + NS + '/>';
      for (i = 0; i < Math.min(3, o.sheets || 0); i++) g += '<rect x="-10" y="' + (9 + i * 19) + '" width="18" height="14" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-7,' + (13.4 + i * 19) + ' h12 M-7,' + (17.6 + i * 19) + ' h8" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.3"/>';
    } else g = '<rect x="-20" y="5" width="40" height="57" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M0,12 v18 M-9,21 h18" stroke="#d8443b" stroke-width="6"/><circle cx="13" cy="45" r="4.4" fill="#efb041" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M13,44 v3.4" stroke="' + INK + '" stroke-width="1.6"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) { a = Q(x, y + 5, -20, -hv); b = Q(x, y + 5, -20, -hv - 24); w = 57; s += '<path d="' + poly([a, b, [b[0], b[1] + w], [a[0], a[1] + w]]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; }
    s += cyl(x, y - 6, 5, 6, 'slab', { sw: 1.2 });
    if (o.lamp === 'on') s += '<circle cx="' + n(x) + '" cy="' + n(y - 12) + '" r="15" fill="#8fe08a" opacity=".4"/>';
    s += '<path d="M' + P([x - 6, y - 7]) + ' V' + n(y - 13) + ' A6,6 0 0 1 ' + P([x + 6, y - 13]) + ' V' + n(y - 7) + ' A6,3 0 0 1 ' + P([x - 6, y - 7]) + ' Z" fill="' + (o.lamp === 'on' ? '#5fae52' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1.4"/>';
    return wrapG('ido-drugcabinet', s, o);
  }
  G.drugCabinet = function (x, y) { return { x: x, y: y, a: 42, t: 66, hu: 25, hv: 16 }; };
  // end DrugCabinet

  // begin SickBed
  // SickBed: a hospital bed, long along U, with a child in it. In this course: the code that needs a correct value.
  // o: bad (true: the child has a fever: a red thermometer), empty, highlight, enter, dim. (x, y) is the top-face centre (84 x 36); floor
  //    at y + 24. Outline G.sickBed(x, y).
  function SickBed(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, hv = 17, s = '', c;
    if (o.highlight) s += ring(x, y + 24, hu + 7, hv + 8);
    [[-hu + 3, hv - 3], [-hu + 3, -hv + 3], [hu - 3, hv - 3], [hu - 3, -hv + 3]].forEach(function (q) { c = Q(x, y + 8, q[0], q[1]); s += prism(c[0], c[1], 2, 2, 16, 'slab', { shadow: false, sw: 1.2 }); });
    c = Q(x, y - 18, -hu, 0); s += prism(c[0], c[1], 2, hv, 28, 'slab', { shadow: false, sw: 1.3 });
    s += prism(x, y, hu, hv, 9, PAPER, { sdy: 5, sw: 1.5 });
    c = Q(x, y, -hu + 13, 0); s += prism(c[0], c[1] - 5, 9, 12, 5, { top: '#ffffff', side: '#e3e9f0' }, { shadow: false, sw: 1.2 });
    if (!o.empty) {
      c = Q(x, y, -hu + 15, 0); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 11) + '" r="8" fill="url(#ido-skin-light)" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([c[0] - 8, c[1] - 11]) + ' a8,8 0 0 1 16,-1 q-6,-3.4 -16,1 Z" fill="#a5632f" stroke="' + INK + '" stroke-width="1.1"/>';
      s += o.bad ? '<circle cx="' + n(c[0] - 2) + '" cy="' + n(c[1] - 9) + '" r="1.1" fill="' + INK + '"/><circle cx="' + n(c[0] + 4) + '" cy="' + n(c[1] - 9) + '" r="1.1" fill="' + INK + '"/><path d="M' + P([c[0] - 1.6, c[1] - 4.8]) + ' q2.6,-2 5.2,0" fill="none" stroke="' + INK + '" stroke-width="1.1"/>' : '<path d="M' + P([c[0] - 3.6, c[1] - 9]) + ' q1.6,1.6 3.2,0 M' + P([c[0] + 2.6, c[1] - 9]) + ' q1.6,1.6 3.2,0 M' + P([c[0] - 1, c[1] - 5.4]) + ' q2,1.8 4,0" fill="none" stroke="' + INK + '" stroke-width="1.1" stroke-linecap="round"/>';
    }
    c = Q(x, y, 10, 0); s += prism(c[0], c[1] - (o.empty ? 2 : 7), hu - 11, hv + 1, o.empty ? 4 : 10, { top: '#cfe3f6', side: '#8fb6e0' }, { shadow: false, sw: 1.4 });
    if (o.bad && !o.empty) { c = Q(x, y, -hu + 15, 0); s += '<path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-18" stroke="' + INK + '" stroke-width="7" stroke-linecap="round"/><path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-18" stroke="#fff" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-13" stroke="#d8443b" stroke-width="2.6" stroke-linecap="round"/><circle cx="' + n(c[0] + 14) + '" cy="' + n(c[1] - 12) + '" r="4.6" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"/>'; }
    return wrapG('ido-sickbed', s, o);
  }
  G.sickBed = function (x, y) { return { x: x, y: y, a: 58, t: 24, hu: 41, hv: 18 }; };
  // end SickBed

  // begin SignalLamp
  // SignalLamp: a lamp on a post. In this course: one flag that two threads read and write. The old lamp has a wooden box: a plain field.
  // The new lamp has a metal box with a flash of electricity: a volatile field.
  // o: on (true: red light), fresh (true: the new lamp), highlight, enter, dim. (x, y) is the top of the lamp; floor at y + 58.
  //    Outline G.signalLamp(x, y).
  function SignalLamp(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = { x: x, y: y + 13 };
    if (o.highlight) s += ring(x, y + 58, 23, 23);
    s += cyl(x, y + 54, 14, 4, 'slab', { sw: 1.3, shadow: true });
    s += '<path d="M' + P([x, y + 54]) + ' V' + n(y + 36) + '" stroke="' + INK + '" stroke-width="7"/><path d="M' + P([x, y + 54]) + ' V' + n(y + 36) + '" stroke="' + (o.fresh ? '#cdd5df' : '#d6ab72') + '" stroke-width="4"/>';
    s += prism(x, y + 22, 13, 13, 15, o.fresh ? 'blue' : WOOD, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(x, y + 22, 13) + '">' + (o.fresh ? '<path d="M1.6,2.6 L-4,8.4 H0 L-2,13 L4.6,6.8 H.6 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + ' stroke-linejoin="round"/>' : '<path d="M-9,5 H9 M-9,10 H9" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.2"/>') + '</g>';
    if (o.on) s += '<circle cx="' + n(c.x) + '" cy="' + n(c.y) + '" r="21" fill="#f0796d" opacity=".38"/>';
    s += '<path d="M' + P([x - 11, y + 22]) + ' V' + n(y + 11) + ' A11,11 0 0 1 ' + P([x + 11, y + 11]) + ' V' + n(y + 22) + ' A11,5 0 0 1 ' + P([x - 11, y + 22]) + ' Z" fill="' + (o.on ? '#e5534b' : '#e7ddd0') + '" stroke="' + INK + '" stroke-width="1.5"/>' + '<path d="M' + P([x - 5.6, y + 17]) + ' V' + n(y + 11) + ' q.4,-4 4,-5.4" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="2.2" stroke-linecap="round"/>';
    return wrapG('ido-signallamp', s, o);
  }
  G.signalLamp = function (x, y) { return { x: x, y: y, a: 26, t: 58, hu: 12, hv: 12 }; };
  // end SignalLamp

  // begin Tiger
  // Tiger: a tiger on its way, with its keeper behind it. In this course: the work that must not run at the same time as a second thread.
  // o: keeper (the options of Person; none: the tiger alone), highlight, enter, dim. (x, y) is the outline top; floor at y + 40.
  //    Outline G.tiger(x, y).
  function Tiger(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', T = '#f2a03d', g = '', tx = x + 7, k;
    if (o.highlight) s += ring(x, F, 36, 24);
    if (o.keeper) s += D.Person(Object.assign({ x: x - 19, y: y - 9, hold: 'none' }, o.keeper));
    s += '<ellipse cx="' + n(tx) + '" cy="' + n(F + 4) + '" rx="30" ry="9" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>';
    var leg = function (a, b, c) { return '<path d="M' + P([tx + a, F - 12 + b]) + ' v13" stroke="' + INK + '" stroke-width="8.4" stroke-linecap="round"/><path d="M' + P([tx + a, F - 12 + b]) + ' v13" stroke="' + (c || T) + '" stroke-width="5.4" stroke-linecap="round"/>'; };
    g += leg(-15, -4, '#d98a2c') + leg(13, 1, '#d98a2c');
    k = 'M' + P([tx - 20, F - 20]) + ' q-12,-4 -10,-18'; g += '<path d="' + k + '" fill="none" stroke="' + INK + '" stroke-width="7" stroke-linecap="round"/><path d="' + k + '" fill="none" stroke="' + T + '" stroke-width="4" stroke-linecap="round"/>';
    g += '<path d="M' + P([tx - 23, F - 18]) + ' Q' + P([tx - 22, F - 33]) + ' ' + P([tx - 6, F - 30]) + ' L' + P([tx + 14, F - 25]) + ' Q' + P([tx + 24, F - 20]) + ' ' + P([tx + 19, F - 8]) + ' Q' + P([tx, F - 3]) + ' ' + P([tx - 17, F - 9]) + ' Q' + P([tx - 23, F - 12]) + ' ' + P([tx - 23, F - 18]) + ' Z" fill="' + T + '" stroke="' + INK + '" stroke-width="1.5"/>';
    g += '<path d="M' + P([tx - 14, F - 31]) + ' q3,7 0,13 M' + P([tx - 6, F - 30]) + ' q3,7 1,13 M' + P([tx + 3, F - 27.6]) + ' q3,6 1,12" fill="none" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/>';
    g += leg(-9, 0) + leg(8, 4);
    var hx = tx + 23, hy = F - 28;
    g += '<circle cx="' + n(hx - 7.6) + '" cy="' + n(hy - 9) + '" r="4" fill="' + T + '" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(hx + 7) + '" cy="' + n(hy - 8.6) + '" r="4" fill="' + T + '" stroke="' + INK + '" stroke-width="1.4"/>';
    g += '<circle cx="' + n(hx) + '" cy="' + n(hy) + '" r="11.4" fill="' + T + '" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(hx + 1.4) + '" cy="' + n(hy + 5.2) + '" rx="6.2" ry="4.4" fill="#fff6e6"/>';
    g += '<circle cx="' + n(hx - 3.4) + '" cy="' + n(hy - 1) + '" r="1.5" fill="' + INK + '"/><circle cx="' + n(hx + 5.4) + '" cy="' + n(hy - 1) + '" r="1.5" fill="' + INK + '"/><path d="M' + P([hx - .6, hy + 3]) + ' h4 l-2,2.4 Z" fill="' + INK + '"/><path d="M' + P([hx + 1.4, hy + 5.4]) + ' q-2,3 -4,1.4 M' + P([hx + 1.4, hy + 5.4]) + ' q2,3 4,1.4" fill="none" stroke="' + INK + '" stroke-width="1"/><path d="M' + P([hx, hy - 10.6]) + ' v4 M' + P([hx - 4, hy - 9.6]) + ' l1,3.4 M' + P([hx + 4, hy - 9.6]) + ' l-1,3.4" stroke="' + INK + '" stroke-width="1.7" stroke-linecap="round"/>';
    return wrapG('ido-tiger', s + g, o);
  }
  G.tiger = function (x, y) { return { x: x, y: y, a: 46, t: 40, hu: 26, hv: 16 }; };
  // end Tiger

  // begin ZooTrain
  // ZooTrain: a small open train with four seats, long along U. In this course: a limit that a check and a write protect together.
  // o: people (0 to 5; the fifth person has no seat and stands on the roof of the engine), highlight, enter, dim. (x, y) is the
  //    top-face centre of the wagon; floor at y + 26. Outline G.zooTrain(x, y).
  function ZooTrain(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c, i, m = Math.max(0, Math.min(5, o.people || 0)), g;
    if (o.highlight) s += ring(x, y + 26, 62, 21);
    var wheels = function (u0, list) { return list.map(function (u) { var w = Q(x, y + 20, u0 + u, -13); return '<circle cx="' + n(w[0]) + '" cy="' + n(w[1]) + '" r="5.4" fill="#39414b" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(w[0]) + '" cy="' + n(w[1]) + '" r="2" fill="#cdd5df"/>'; }).join(''); };
    c = Q(x, y, -16, 0); s += prism(c[0], c[1] + 8, 35, 13, 12, 'green', { sdy: 5, sw: 1.5 });
    for (i = 0; i < Math.min(4, m); i++) { g = Q(x, y + 14, -42 + i * 17, 0); s += mini(g[0], g[1], .7, folk(i + 1, 'right')); }
    for (i = 0; i <= 4; i++) { g = Q(x, y + 8, -50 + i * 17, 0); s += '<path d="' + poly([Q(g[0], g[1], 0, -12), Q(g[0], g[1], 0, 12), Q(g[0], g[1], 0, 12, 4), Q(g[0], g[1], 0, -12, 4)]) + '" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.1"/>'; }
    c = Q(x, y + 8, -16, 0); s += '<path d="' + poly([Q(c[0], c[1], -35, -13, 5), Q(c[0], c[1], 35, -13, 5), Q(c[0], c[1], 35, -13, -12), Q(c[0], c[1], -35, -13, -12)]) + '" fill="#93c07c" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    c = Q(x, y, 38, 0); s += prism(c[0], c[1], 17, 12, 20, { top: '#f6b3aa', side: '#e5534b' }, { sdy: 4, sw: 1.5 }); c = Q(x, y, 30, 0); s += prism(c[0], c[1] - 15, 9, 12, 15, { top: '#f6b3aa', side: '#e5534b' }, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(c[0], c[1] - 15, 12) + '"><rect x="-6" y="3" width="12" height="8" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    g = Q(x, y, 49, 0); s += cyl(g[0], g[1] - 14, 4.4, 13, 'slab', { sw: 1.3 });
    if (m > 4) { g = Q(x, y - 15, 30, 0); s += mini(g[0], g[1] + 1, .7, folk(5, 'left')); }
    s += wheels(-16, [-24, 24]) + wheels(38, [-9, 9]);
    return wrapG('ido-zootrain', s, o);
  }
  G.zooTrain = function (x, y) { return { x: x, y: y, a: 72, t: 26, hu: 54, hv: 14 }; };
  // end ZooTrain

  // begin Plane
  // Plane: a small plane with one propeller, long along U. In this course: the code that uses a shared object.
  // o: fly (true: it is in the air, and the propeller turns), highlight, enter, dim. (x, y) is the middle of the body; floor at y + 30.
  //    Outline G.plane(x, y).
  function Plane(o) {
    o = o || {}; var x = o.x, y = o.y - (o.fly ? 14 : 0), s = '', g = '', B = '#e5534b';
    if (o.highlight) s += ring(x, o.y + 30, 46, 30);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(o.y + 31) + '" rx="46" ry="19" fill="' + SHADOW + '" opacity="' + (o.fly ? .14 : .22) + '" filter="url(#ido-blur-md)"/>';
    var wing = function (v0, v1) { return '<path d="' + poly([Q(x, y - 2, -5, v0), Q(x, y - 2, -3, v1), Q(x, y - 2, 9, v1), Q(x, y - 2, 14, v0)]) + '" fill="#f6b3aa" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="' + poly([Q(x, y - 2, 9, v1), Q(x, y - 2, 14, v0), Q(x, y + 1, 14, v0), Q(x, y + 1, 9, v1)]) + '" fill="#c9443d" stroke="' + INK + '" stroke-width="1"/>'; };
    s += wing(5, 46);
    [[-10, -12], [-10, 12], [26, 0]].forEach(function (q) { var w = Q(x, y + 26, q[0], q[1]), t = Q(x, y + 8, q[0] * .8, q[1] * .4); s += '<path d="M' + P(t) + ' L' + P(w) + '" stroke="' + INK + '" stroke-width="2.6"/><ellipse cx="' + n(w[0]) + '" cy="' + n(w[1]) + '" rx="4" ry="5" fill="#39414b" stroke="' + INK + '" stroke-width="1.2"/>'; });
    g += '<path d="M-44,-5 L-50,-27 H-40 L-28,-9 Z" fill="' + B + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    g += '<path d="M-46,-6 Q-20,-12 -6,-12 Q0,-24 14,-23 Q24,-22 27,-11 Q38,-9 40,0 Q39,10 24,11 H-4 Q-28,8 -46,-1 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M-45,-2 Q-20,2 0,3 H39 Q36,10 24,11 H-4 Q-28,8 -45,-1 Z" fill="' + B + '"/>';
    g += '<path d="M-1,-12 Q3,-20 11,-20 V-12 Z M14,-20 Q21,-19 23,-12 H14 Z" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, 5) + '">' + g + '</g>';
    var t0 = Q(x, y - 5, -44, -3); s += '<path d="' + poly([Q(t0[0], t0[1], -5, 0), Q(t0[0], t0[1], -4, -18), Q(t0[0], t0[1], 5, -18), Q(t0[0], t0[1], 9, 0)]) + '" fill="#f6b3aa" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += wing(-5, -46);
    var p = Q(x, y, 42, 0); s += o.fly ? '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="9" ry="17" fill="#cdd5df" opacity=".6" stroke="' + INK + '" stroke-width="1"/>' : '<path d="M' + P([p[0] - 4, p[1] + 15]) + ' L' + P([p[0] + 4, p[1] - 15]) + '" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/><path d="M' + P([p[0] - 4, p[1] + 15]) + ' L' + P([p[0] + 4, p[1] - 15]) + '" stroke="#ecd2a6" stroke-width="2" stroke-linecap="round"/>';
    s += '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="3.6" fill="#efb041" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-plane', s, o);
  }
  G.plane = function (x, y) { return { x: x, y: y, a: 62, t: 30, hu: 42, hv: 20 }; };
  // end Plane

  // begin PassBox
  // PassBox: a hatch in a short wall between two rooms. In this course: the field through which one thread gives an object to another one.
  // o: folder ('none' default | 'in': a folder lies in the hatch), seal (true: the hatch has a red seal and a green lamp: a volatile field),
  //    highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 72. Outline G.passBox(x, y).
  function PassBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 7, h = 72, s = '', g;
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 13);
    s += prism(x, y, hu, hv, h, { top: '#f2eaf9', side: '#cbbae6' }, { sdy: 5, sw: 1.6 });
    g = '<rect x="-21" y="20" width="42" height="28" rx="2" fill="' + (o.seal ? '#dff0d8' : '#3d3947') + '" stroke="' + INK + '" stroke-width="1.6"' + NS + '/>';
    if (o.folder === 'in') g += '<path d="M-14,26 h10 l3,3.4 h15 v16 h-28 Z" fill="#efb041" stroke="' + INK + '" stroke-width="1.3"' + NS + ' stroke-linejoin="round"/>';
    g += '<rect x="-25" y="48" width="50" height="5" rx="1.4" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    if (o.seal) g += '<circle cx="0" cy="11" r="5" fill="#5fae52" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M19,16 V52" stroke="#d8443b" stroke-width="5"/><circle cx="19" cy="34" r="6.4" fill="#d8443b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="19" cy="34" r="3" fill="none" stroke="#fff" stroke-width="1.2"/>';
    return wrapG('ido-passbox', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.passBox = function (x, y) { return { x: x, y: y, a: 37, t: 72, hu: 30, hv: 7 }; };
  // end PassBox

  // begin FlightFolder
  // FlightFolder: an open folder that stands, with four pages. In this course: an object and its fields, as one thread sees them.
  // o: pages (0 to 4: how many pages have text, the rest are blank with a red frame), none (true: nothing arrived: four empty places), glue (true: the pages are printed and glued in: final
  //    fields), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 58. Outline G.flightFolder(x, y).
  function FlightFolder(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 31, s = '', g = '', m = o.pages == null ? 4 : o.pages, i, a, b, bad;
    if (o.highlight) s += ring(x, y + 58, hu + 7, 17);
    s += prism(x, y + 53, hu - 4, 9, 5, WOOD, { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, 2.4, 53, { top: '#ffe9a8', side: '#efb041' }, { shadow: false, sw: 1.5 });
    for (i = 0; i < 4; i++) {
      a = -27 + (i % 2) * 28; b = 4 + Math.floor(i / 2) * 24; bad = !o.none && i >= m;
      g += '<rect x="' + a + '" y="' + b + '" width="26" height="21.6" rx="1" fill="#fff" stroke="' + (bad ? '#d8443b' : INK) + '" stroke-width="' + (bad ? 2.2 : 1) + '"' + NS + '/>';
      if (o.none) continue;
      g += bad ? txt(a + 13, b + 16, '?', 15, { weight: 800 }).replace(INK, '#c0392b') : '<path d="M' + (a + 4) + ',' + (b + 6) + ' h17 M' + (a + 4) + ',' + (b + 11) + ' h13 M' + (a + 4) + ',' + (b + 16) + ' h16" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.7" stroke-linecap="round"/>';
      if (o.glue && !bad) g += '<path d="M' + (a + 18) + ',' + (b + .6) + ' h7.4 v7.4 Z" fill="#5b92dc" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    }
    g += '<path d="M0,0 V53" stroke="' + INK + '" stroke-width="2"' + NS + '/>';
    return wrapG('ido-flightfolder', s + '<g transform="' + onLeft(x, y, 2.4) + '">' + g + '</g>', o);
  }
  G.flightFolder = function (x, y) { return { x: x, y: y, a: 34, t: 58, parts: [{ hu: 31, hv: 2.4, t: 53 }, { z: 53, hu: 27, hv: 9, t: 5 }] }; };
  // end FlightFolder

  // begin CaveDoor
  // CaveDoor: the door of a show cave in a mountain. In this course: a value that the program builds at its first use.
  // o: open, light (the lamps inside are on: the object is complete), sign (the board OPEN hangs over the door: a volatile write),
  //    stone (a round stone door that moves by itself: a holder class), blocked (rocks lie in front of it: the build failed for good),
  //    highlight, enter, dim. (x, y) is the top of the rock; floor at y + 76. Its face is along U. Outline G.caveDoor(x, y).
  function CaveDoor(o) {
    o = o || {}; var x = o.x, y = o.y + 30, hv = 17, s = '', g = '', i, a, b, C = ['#c9c2b4', '#ded8cb', '#e9e4d9', '#d5cebf', '#b9b1a1', '#a79f8f'];
    var R = [[-42, 46], [-42, 8], [-31, -14], [-13, -27], [7, -30], [24, -16], [36, 3], [42, 20], [42, 46]];
    if (o.highlight) s += ring(x, y + 46, 46, 25);
    s += '<ellipse cx="' + n(x + 6) + '" cy="' + n(y + 49) + '" rx="54" ry="27" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
    for (i = 1; i < R.length - 1; i++) { a = R[i]; b = R[i + 1]; s += '<path d="' + poly([Q(x, y + a[1], a[0], -hv), Q(x, y + b[1], b[0], -hv), Q(x, y + b[1], b[0], hv), Q(x, y + a[1], a[0], hv)]) + '" fill="' + C[Math.min(5, i - 1)] + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>'; }
    g += '<path d="M' + R.map(function (p) { return p[0] + ',' + p[1]; }).join(' L') + ' Z" fill="#cfc8ba" stroke="' + INK + '" stroke-width="1.7" stroke-linejoin="round"/>';
    g += '<path d="M-36,6 L-27,-8 L-20,2 M22,-10 L28,4 L36,8 M-38,30 L-30,24" fill="none" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.3" stroke-linejoin="round" stroke-linecap="round"/><path d="M-31,-14 L-13,-27 L7,-30 L12,-26 L4,-21 L-4,-24 L-12,-17 L-20,-17 Z" fill="#a9cf86" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    var A = 'M-19,46 V16 Q-19,-2 0,-2 Q19,-2 19,16 V46 Z';
    g += '<path d="' + A + '" fill="' + (o.open ? (o.light ? '#ffe08a' : '#1d2430') : '#8a6238') + '" stroke="' + INK + '" stroke-width="2.6" stroke-linejoin="round"/>';
    if (o.open) {
      g += '<path d="M-14,5 l3,12 l4,-15 Z M-3,-1 l3.4,15 l4,-15 Z M9,1 l3,11 l3.4,-7 Z M-15,46 l4,-9 l4,9 Z M6,46 l4,-12 l5,12 Z" fill="' + (o.light ? '#e8a53a' : '#39414b') + '" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>';
      if (o.light) g += '<path d="M1,-1 V20" stroke="' + INK + '" stroke-width="1.3"/><circle cx="1" cy="26" r="11" fill="#fff" opacity=".55"/><path d="M-4,20 h10 l2,11 h-14 Z" fill="#fffdf2" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M-5,20 h12" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/>';
      if (!o.stone) g += '<path d="M-19,16 V46 L-33,50 V14 Q-31,4 -19,2 Z" fill="#8a6238" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><circle cx="-29" cy="32" r="1.9" fill="#efb041" stroke="' + INK + '" stroke-width=".9"/>';
      else g += '<circle cx="-31" cy="26" r="17" fill="#a79f8f" stroke="' + INK + '" stroke-width="1.6"/><circle cx="-31" cy="26" r="8" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.4"/>';
    } else if (o.stone) g += '<circle cx="0" cy="23" r="22" fill="#a79f8f" stroke="' + INK + '" stroke-width="1.8"/><circle cx="0" cy="23" r="12" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.5"/><circle cx="0" cy="23" r="4" fill="#cfc8ba" stroke="' + INK + '" stroke-width="1.2"/>';
    else g += '<path d="M-7,0 V46 M7,0 V46" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1.3"/><path d="M-18,16 H18 M-18,36 H18" stroke="#39414b" stroke-width="3"/><circle cx="12" cy="27" r="2.6" fill="#efb041" stroke="' + INK + '" stroke-width="1"/>';
    if (o.sign) g += '<path d="M-14,-8 L0,-19 L14,-8" fill="none" stroke="' + INK + '" stroke-width="1.3"/><rect x="-22" y="-10" width="44" height="17" rx="2" fill="#3f8a3a" stroke="' + INK + '" stroke-width="1.5"' + NS + '/>' + txt(0, 3, 'OPEN', 13, { weight: 800 }).replace(INK, '#fff');
    if (o.blocked) g += '<path d="M-24,46 L-20,32 L-9,30 L-5,40 L-3,24 L10,22 L15,34 L24,34 L28,46 Z" fill="#8f8778" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M-5,40 L-1,46 M15,34 L11,46" stroke="' + INK + '" stroke-width="1.2"/><path d="M-9,4 L9,18 M9,4 L-9,18" stroke="#d8443b" stroke-width="5" stroke-linecap="round"/>';
    return wrapG('ido-cavedoor', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.caveDoor = function (x, y) { return { x: x, y: y, a: 64, t: 76, hu: 42, hv: 22 }; };
  // end CaveDoor

  // begin Parcel
  // Parcel: a parcel with a string and a label. In this course: one write to a shared variable, and its label is the access mode.
  // o: label (a word of 5 characters at most on the front, or none), tone ('plain' | 'mint' | 'sand' | 'violet': the colour of the label),
  //    empty (true: the lid is open and nothing is inside), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 40. Outline G.parcel(x, y).
  function Parcel(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 21, h = 40, s = '', g = '', T = { plain: '#fff', mint: '#cfeac0', sand: '#ffe08a', violet: '#d9c8f2' };
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, { top: '#ecd2a6', side: '#d2a56b' }, { sdy: 4, sw: 1.6 });
    if (o.empty) {
      s += '<path d="' + poly([Q(x, y, -hu + 4, -hv + 4), Q(x, y, -hu + 4, hv - 4), Q(x, y, hu - 4, hv - 4), Q(x, y, hu - 4, -hv + 4)]) + '" fill="#3d3947" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      s += '<path d="' + poly([Q(x, y, -hu, hv), Q(x, y, hu, hv), Q(x, y + 3, hu - 2, hv + 12), Q(x, y + 3, -hu + 2, hv + 12)]) + '" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    } else {
      s += '<path d="M' + P(Q(x, y, 0, -hv)) + ' L' + P(Q(x, y, 0, hv)) + ' M' + P(Q(x, y, -hu, 0)) + ' L' + P(Q(x, y, hu, 0)) + '" stroke="#d8443b" stroke-width="3"/>';
      s += '<path d="M' + P([x, y]) + ' q-13,-13 -15,-3 q1,6 15,3 q13,-13 15,-3 q-1,6 -15,3" fill="none" stroke="#d8443b" stroke-width="2.6" stroke-linejoin="round"/>';
    }
    var r = Q(x, y, hu, 0); s += '<path d="M' + P(r) + ' V' + n(r[1] + h) + '" stroke="#d8443b" stroke-width="3"/>';
    g += '<path d="M0,0 V' + h + '" stroke="#d8443b" stroke-width="3"/>';
    if (o.label) g += '<rect x="-23" y="10" width="46" height="20" rx="2" fill="' + (T[o.tone] || '#fff') + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/>' + txt(0, 24.6, o.label, 14, { weight: 700 });
    return wrapG('ido-parcel', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.parcel = function (x, y) { return { x: x, y: y, a: 50, t: 40, hu: 29, hv: 21 }; };
  // end Parcel

  // begin Taxi
  // Taxi: one to three yellow taxis side by side, long along U. In this course: a platform thread that carries one request.
  // o: n (1 to 3 taxis), rider (true: a passenger sits in the first one), wait (true: the sign on the roof is off, and the engine rests),
  //    highlight, enter, dim. (x, y) is the top of the roof of the middle taxi; floor at y + 30. Outline G.taxi(x, y).
  function Taxi(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(3, o.n || 1)), s = '', i, Y = { top: '#ffdf70', side: '#f2b632' };
    var wheel = function (cx, cy) { return '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="5" ry="6.4" fill="#39414b" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="2" ry="2.8" fill="#cdd5df"/>'; };
    var one = function (c, first) {
      var a = c[0], b = c[1], g = '', k, w = '';
      w += wheel.apply(null, Q(a, b + 25, 17, 11)) + prism(a, b + 11, 29, 11, 13, Y, { sdy: 4, sw: 1.5 });
      for (k = 0; k < 8; k++) g += '<rect x="' + (-28 + k * 7) + '" y="' + (k % 2 ? 3.5 : 0) + '" width="7" height="3.5" fill="#17233f"/>';
      w += '<g transform="' + onLeft(a, b + 14, 11) + '">' + g + '</g>';
      w += wheel.apply(null, Q(a, b + 24.5, -17, -11)) + wheel.apply(null, Q(a, b + 24.5, 17, -11));
      w += prism(a - 3, b - 1, 15, 9.5, 11.5, Y, { shadow: false, sw: 1.4 });
      var win = '<rect x="-12.4" y="2" width="11" height="7.6" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="1" y="2" width="11" height="7.6" rx="1" fill="#cfe6f1" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      if (first && o.rider) win += '<circle cx="-7" cy="6" r="3.2" fill="#c98d62" stroke="' + INK + '" stroke-width=".9"/><path d="M-10.3,5.4 a3.4,3.4 0 0 1 6.6,0 Z" fill="#cdd5df" stroke="' + INK + '" stroke-width=".8"/>';
      win += '<circle cx="6.5" cy="6" r="3.2" fill="#f0c9a0" stroke="' + INK + '" stroke-width=".9"/><path d="M3,5.4 a3.5,3.5 0 0 1 7,0 Z" fill="#39414b"/>';
      w += '<g transform="' + onLeft(a - 3, b - 1, 9.5) + '">' + win + '</g>';
      w += prism(a - 3, b - 6, 4, 3, 5, o.wait ? { top: '#cdd5df', side: '#9aa3b2' } : { top: '#eaffdc', side: '#8fd07a' }, { shadow: false, sw: 1.2 });
      var f = Q(a, b + 17, 29, -6), r = Q(a, b + 17, 29, 6); w += '<circle cx="' + n(f[0]) + '" cy="' + n(f[1]) + '" r="2.3" fill="' + (o.wait ? '#cdd5df' : '#fff6c9') + '" stroke="' + INK + '" stroke-width="1"/><circle cx="' + n(r[0]) + '" cy="' + n(r[1]) + '" r="2.3" fill="' + (o.wait ? '#cdd5df' : '#fff6c9') + '" stroke="' + INK + '" stroke-width="1"/>';
      return w;
    };
    if (o.highlight) s += ring(x, y + 30, 38, 18 + (m - 1) * 15);
    for (i = m - 1; i >= 0; i--) s += one(Q(x, y, 0, (i - (m - 1) / 2) * 30), i === 0);
    return wrapG('ido-taxi', s, o);
  }
  G.taxi = function (x, y) { return { x: x, y: y, a: 46, t: 30, hu: 30, hv: 14 }; };
  // end Taxi

  // begin RideCard
  // RideCard: a card that stands in a small foot, with three stops. In this course: a virtual thread, which keeps its place in the code.
  // o: name (6 characters at most), done (0 to 3 stops with a check mark), n (1 to 3 cards, one behind the other), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 56. Outline G.rideCard(x, y).
  function RideCard(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(3, o.n || 1)), s = '', i, k, g, c;
    if (o.highlight) s += ring(x, y + 56, 32, 18 + (m - 1) * 7);
    for (i = m - 1; i >= 0; i--) {
      c = Q(x, y, 0, (i - (m - 1) / 2) * 15);
      s += prism(c[0], c[1] + 51, 15, 7, 5, 'slab', { sdy: 2, sw: 1.2 });
      s += prism(c[0], c[1], 25, 1.6, 51, { top: '#eaf7e2', side: '#a9cf86' }, { shadow: false, sw: 1.4 });
      g = '<rect x="-25" y="0" width="50" height="17" fill="#3f8a3a" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
      if (i === 0) {
        g += txt(0, 13, o.name || 'ride', 13, { weight: 700, max: 46 }).replace(INK, '#fff');
        for (k = 0; k < 3; k++) g += '<rect x="-19" y="' + (21 + k * 9.6) + '" width="7" height="7" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-8,' + (25 + k * 9.6) + ' h' + (k === 1 ? 20 : 25) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>' + (k < (o.done || 0) ? '<path d="M-18.6,' + (24.4 + k * 9.6) + ' l2.6,3 l5,-7" fill="none" stroke="#2f7a27" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' : '');
      }
      s += '<g transform="' + onLeft(c[0], c[1], 1.6) + '">' + g + '</g>';
    }
    return wrapG('ido-ridecard', s, o);
  }
  G.rideCard = function (x, y) { return { x: x, y: y, a: 34, t: 56, hu: 25, hv: 14 }; };
  // end RideCard

  // begin TaxiRow
  // TaxiRow: three taxis side by side, with an outline for the full row. In this course: a pool of platform threads.
  // o: the options of Taxi (rider, wait, highlight, enter, dim). (x, y) is as in Taxi. Outline G.taxiRow(x, y).
  function TaxiRow(o) { return Taxi(Object.assign({}, o || {}, { n: 3 })); }
  G.taxiRow = function (x, y) { return { x: x, y: y, a: 72, t: 30, hu: 30, hv: 43 }; };
  // end TaxiRow

  // begin DoctorHouse
  // DoctorHouse: the House with the sign of a doctor, and with an outline that is taller, so a name "over" it is clear of the chimney.
  // In this course: a slow service that each request waits for. o: highlight, enter, dim.
  // (x, y) is the outline top; the House starts at y + 12. Outline G.doctorHouse(x, y).
  function DoctorHouse(o) {
    o = o || {}; var x = o.x, y = o.y + 12, s = D.House({ x: x, y: y, highlight: o.highlight }), c = Q(x, y + 16, 27, 0);
    s += '<g transform="translate(' + P(c) + ') skewY(-26.57)"><rect x="-9" y="-9" width="18" height="18" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M0,-6 V6 M-6,0 H6" stroke="#d8443b" stroke-width="3.8"/></g>';
    return wrapG('ido-doctorhouse', s, o);
  }
  G.doctorHouse = function (x, y) { return { x: x, y: y, a: 48, t: 46, hu: 27, hv: 21 }; };
  // end DoctorHouse

  // begin SalonChair
  // SalonChair: a chair of a hair salon with its mirror, and a customer under a cape. In this course: a task on the carrier that works on it.
  // o: state ('plain' default | 'soak': the colour soaks under a cap | 'braid': a very long braid | 'done': a new haircut), empty (nobody),
  //    cape ({top, side} colours), hair (a colour), skin, highlight, enter, dim.
  // (x, y) is the top of the mirror; floor at y + 78. Outline G.salonChair(x, y).
  function SalonChair(o) {
    o = o || {}; var x = o.x, y = o.y, f = y + 78, s = '', st = o.state || 'plain', H = o.hair || '#a5632f', cape = o.cape || { top: '#d9ecfb', side: '#8fbbe6' };
    if (o.highlight) s += ring(x, f, 32, 32);
    // the mirror stands at the back, with its face along U
    var m = Q(x, y, 0, 18); s += prism(m[0], m[1] + 64, 24, 6, 5, WOOD, { sdy: 3, sw: 1.3 }) + prism(m[0], m[1], 23, 2, 64, WOOD, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(m[0], m[1], 2) + '"><rect x="-18" y="5" width="36" height="46" rx="3" fill="#dff1f8" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M-12,30 L4,10 M-4,34 L10,16" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>';
    var c = Q(x, f, 0, -6), cx = c[0], cy = c[1];
    s += cyl(cx, cy - 4, 17, 4, 'slab', { sw: 1.3 }) + '<path d="M' + P([cx, cy - 4]) + ' V' + n(cy - 14) + '" stroke="' + INK + '" stroke-width="7"/><path d="M' + P([cx, cy - 4]) + ' V' + n(cy - 14) + '" stroke="#cdd5df" stroke-width="4"/>';
    s += prism(cx, cy - 20, 14, 14, 7, { top: '#8d94a6', side: '#585e72' }, { shadow: false, sw: 1.4 });
    if (o.empty) return wrapG('ido-salonchair', s + prism(cx + 3, cy - 44, 3, 13, 25, { top: '#8d94a6', side: '#585e72' }, { shadow: false, sw: 1.4 }), o);
    var t = cy - 51, hy = t - 8;
    if (st === 'braid') s += '<path d="M' + P([cx - 7, hy]) + ' Q' + P([cx - 24, hy + 8]) + ' ' + P([cx - 22, hy + 24]) + ' T' + P([cx - 26, cy - 8]) + '" fill="none" stroke="' + INK + '" stroke-width="10" stroke-linecap="round"/><path d="M' + P([cx - 7, hy]) + ' Q' + P([cx - 24, hy + 8]) + ' ' + P([cx - 22, hy + 24]) + ' T' + P([cx - 26, cy - 8]) + '" fill="none" stroke="' + H + '" stroke-width="7" stroke-linecap="round" stroke-dasharray="5 4.5"/>';
    s += '<path d="M' + P([cx - 7, t]) + ' Q' + P([cx - 19, t + 10]) + ' ' + P([cx - 20, cy - 17]) + ' Q' + P([cx, cy - 8]) + ' ' + P([cx + 20, cy - 17]) + ' Q' + P([cx + 19, t + 10]) + ' ' + P([cx + 7, t]) + ' Z" fill="' + cape.side + '" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M' + P([cx - 7, t]) + ' Q' + P([cx - 18, t + 10]) + ' ' + P([cx - 19, cy - 18]) + ' Q' + P([cx - 9, cy - 13.5]) + ' ' + P([cx - 2, cy - 13]) + ' L' + P([cx, t + 2]) + ' Z" fill="' + cape.top + '"/>';
    s += '<circle cx="' + n(cx) + '" cy="' + n(hy) + '" r="9" fill="url(#ido-skin-' + (o.skin || 'light') + ')" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(cx - 5) + '" cy="' + n(hy + 1.4) + '" r="1" fill="' + INK + '"/><circle cx="' + n(cx + .6) + '" cy="' + n(hy + 1.4) + '" r="1" fill="' + INK + '"/><path d="M' + P([cx - 4.6, hy + 4.6]) + ' q2.4,1.8 4.6,0" fill="none" stroke="' + INK + '" stroke-width="1" stroke-linecap="round"/>';
    if (st === 'soak') s += '<path d="M' + P([cx - 10.5, hy - .5]) + ' Q' + P([cx - 11, hy - 14]) + ' ' + P([cx, hy - 14]) + ' Q' + P([cx + 11.5, hy - 14]) + ' ' + P([cx + 10.5, hy + 2]) + ' Q' + P([cx, hy - 6]) + ' ' + P([cx - 10.5, hy - .5]) + ' Z" fill="#f2a7c3" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([cx - 6, hy - 6]) + ' l2,-5 M' + P([cx, hy - 6]) + ' l1,-6 M' + P([cx + 6, hy - 4]) + ' l0,-6" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"/>';
    else s += '<path d="M' + P([cx - 9.4, hy + (st === 'done' ? 0 : 5)]) + ' Q' + P([cx - 12, hy - 12]) + ' ' + P([cx, hy - 11.5]) + ' Q' + P([cx + 12, hy - 11]) + ' ' + P([cx + 10, hy + (st === 'done' ? 5 : 12)]) + ' Q' + P([cx + 6, hy + 3]) + ' ' + P([cx + 5.4, hy - 4]) + ' Q' + P([cx - 4, hy - 2]) + ' ' + P([cx - 9.4, hy + (st === 'done' ? 0 : 5)]) + ' Z" fill="' + (st === 'done' ? '#d8443b' : H) + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    return wrapG('ido-salonchair', s, o);
  }
  G.salonChair = function (x, y) { return { x: x, y: y, a: 48, t: 78, hu: 27, hv: 25 }; };
  // end SalonChair

  // begin Lake
  // Lake: a small lake with rowing boats and a pier. In this course: a resource with a limit, such as a database with its connections.
  // o: boats (0 to 8: boats on the water), crash (true: two boats hit each other and one person is in the water), highlight, enter, dim.
  // (x, y) is the middle of the water; floor at y + 8. Outline G.lake(x, y).
  function Lake(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = Math.max(0, Math.min(8, o.boats == null ? 3 : o.boats)), i, hu = 46, hv = 38;
    if (o.highlight) s += ring(x, y + 8, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 8, { top: '#cfe8b8', side: '#a9cf86' }, { sdy: 3, sw: 1.5 });
    s += '<g transform="translate(' + P([x, y]) + ')"><path d="M-58,2 Q-50,-18 -22,-22 Q-6,-34 18,-29 Q36,-27 44,-13 Q62,-6 56,8 Q50,20 26,22 Q8,36 -16,29 Q-36,29 -42,17 Q-56,14 -58,2 Z" fill="#bfe1f2" stroke="#6fb0cf" stroke-width="1.8"/><path d="M-30,-8 q5,-3 10,0 t10,0 M12,14 q5,-3 10,0 t10,0 M-18,20 q4,-3 8,0 M24,-15 q4,-3 8,0" fill="none" stroke="#fff" stroke-width="2" stroke-linecap="round"/></g>';
    var pier = Q(x, y - 3, 30, -28); s += prism(pier[0], pier[1], 5, 14, 3, WOOD, { shadow: false, sw: 1.2 });
    var boat = function (bx, by, k) {
      var C = ['#e5534b', '#5b92dc', '#efb041', '#7a5bb5'][k % 4], H = ['#2a211b', '#a5632f', '#d9a441', '#3b2a20'][k % 4], g = '';
      g += '<path d="M-13,-3 Q-12,5 -4,7 L8,10 Q14,10 15,4 Q8,3 -13,-3 Z" fill="' + C + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M-13,-3 Q-4,-6 6,-2 Q13,0 15,4 Q5,6 -4,2.6 Z" fill="#ecd2a6" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
      g += '<path d="M-5,7 L-13,13 M7,-1 L15,-6" stroke="' + INK + '" stroke-width="1.8" stroke-linecap="round"/><path d="M-4,1 Q-4,-7 1,-7 Q6,-7 6,2 Z" fill="#f28c38" stroke="' + INK + '" stroke-width="1.2"/><circle cx="1" cy="-11" r="4.4" fill="url(#ido-skin-' + ['light', 'deep', 'mid', 'light'][k % 4] + ')" stroke="' + INK + '" stroke-width="1.1"/><path d="M-3.6,-11 a4.6,4.6 0 0 1 9.2,0 q-4,-2.4 -9.2,0 Z" fill="' + H + '"/>';
      return '<g transform="translate(' + P([bx, by]) + ')">' + g + '</g>';
    };
    var S0 = [[0, -14], [-26, 1], [24, 4], [-2, 16], [-12, -6], [12, -8], [10, 8], [-16, 12]];
    var L = S0.slice(0, m).map(function (p, k) { return [p[0], p[1], k]; }).sort(function (a, b) { return a[1] - b[1]; });
    for (i = 0; i < L.length; i++) s += boat(x + L[i][0], y + L[i][1], L[i][2]);
    if (o.crash) s += '<path d="M' + P([x + 2, y - 34]) + ' l3,7 l7,-3 l-3,7 l7,3 l-7,3 l3,7 l-7,-3 l-3,7 l-3,-7 l-7,3 l3,-7 l-7,-3 l7,-3 l-3,-7 l7,3 Z" transform="translate(0 2)" fill="#ffd84d" stroke="#d8443b" stroke-width="2" stroke-linejoin="round"/>';
    return wrapG('ido-lake', s, o);
  }
  G.lake = function (x, y) { return { x: x, y: y, a: 76, t: 8, hu: 46, hv: 38 }; };
  // end Lake

  // begin VestRack
  // VestRack: a board with hooks and orange life vests. In this course: a Semaphore, and each vest is one permit.
  // o: vests (0 to 8: how many hang there), extra (0 to 3: vests on top of the board that must not be there), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 66. Outline G.vestRack(x, y).
  function VestRack(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 37, s = '', g = '', m = Math.max(0, Math.min(8, o.vests == null ? 8 : o.vests)), i, a, b;
    if (o.highlight) s += ring(x, y + 66, hu + 6, 18);
    var vest = function (a, b, c) { return '<path d="M' + (a - 6) + ',' + b + ' h4 l2,4 l2,-4 h4 l1.4,7 v9.5 h-14.8 v-9.5 Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + a + ',' + (b + 4) + ' v12.5 M' + (a - 7) + ',' + (b + 10) + ' h14" stroke="' + INK + '" stroke-opacity=".55" stroke-width="1.2"/>'; };
    [-30, 30].forEach(function (u) { var q = Q(x, y + 48, u, 0); s += prism(q[0], q[1] + 12, 3, 12, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(q[0], q[1], 2.4, 2.4, 13, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, 2.4, 50, WOOD, { shadow: false, sw: 1.5 });
    for (i = 0; i < 8; i++) { a = -27 + (i % 4) * 18; b = 5 + Math.floor(i / 4) * 23; g += '<circle cx="' + a + '" cy="' + (b - 1) + '" r="1.8" fill="' + INK + '"/>'; if (i < m) g += vest(a, b, '#f28c38'); }
    for (i = 0; i < Math.min(3, o.extra || 0); i++) g += vest(-18 + i * 18, -17, '#ff6b62');
    return wrapG('ido-vestrack', s + '<g transform="' + onLeft(x, y, 2.4) + '">' + g + '</g>', o);
  }
  G.vestRack = function (x, y) { return { x: x, y: y, a: 44, t: 66, parts: [{ hu: 37, hv: 2.4, t: 50 }, { z: 50, hu: 34, hv: 12, t: 16 }] }; };
  // end VestRack

  // begin Pet
  // A pet that sits and looks at the reader, for Pet and VetTable. (x, f) is the point on the floor between its feet.
  function petFig(x, f, o) {
    var cat = o.pet === 'cat', C = cat ? '#f0a857' : '#c79263', D2 = cat ? '#d98b35' : '#8a5a36', s = '';
    s += cat ? '<path d="M11,-6 Q24,-6 21,-20 Q20,-27 15,-25" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round"/><path d="M11,-6 Q24,-6 21,-20 Q20,-27 15,-25" fill="none" stroke="' + C + '" stroke-width="4.8" stroke-linecap="round"/>' : '<path d="M11,-8 Q19,-11 21,-19" fill="none" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M11,-8 Q19,-11 21,-19" fill="none" stroke="' + C + '" stroke-width="3.8" stroke-linecap="round"/>';
    s += '<path d="M-9,-22 Q-15,-8 -13,-1 H13 Q15,-8 9,-22 Z" fill="' + C + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M-5,-18 Q-7,-8 -5,-2 H5 Q7,-8 5,-18 Z" fill="#fff3e0"/>';
    s += '<path d="M-7,-9 V-1 M7,-9 V-1" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"/><ellipse cx="-6" cy="-1" rx="5" ry="3" fill="#fff3e0" stroke="' + INK + '" stroke-width="1.2"/>';
    s += o.hurt ? '<rect x="1.4" y="-10" width="10" height="11" rx="4" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M2,-6.4 l9,2 M2,-2.6 l9,2" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1"/><circle cx="6.6" cy="-4" r="1.8" fill="#d8443b"/>' : '<ellipse cx="6" cy="-1" rx="5" ry="3" fill="#fff3e0" stroke="' + INK + '" stroke-width="1.2"/>';
    s += cat ? '<path d="M-11,-31 L-12,-46 L-3,-39 H3 L12,-46 L11,-31 Z" fill="' + C + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>' : '';
    s += '<ellipse cx="0" cy="-30" rx="12.4" ry="10.6" fill="' + C + '" stroke="' + INK + '" stroke-width="1.5"/>';
    s += cat ? '<path d="M-3,-40 v5 M0,-41 v6 M3,-40 v5" stroke="' + D2 + '" stroke-width="1.8" stroke-linecap="round"/><path d="M-17,-29 l7,1 M-17,-25 l7,-1 M17,-29 l-7,1 M17,-25 l-7,-1" stroke="' + INK + '" stroke-width=".9"/>' : '<path d="M-10,-38 Q-18,-36 -17,-24 Q-13,-20 -10,-28 Z M10,-38 Q18,-36 17,-24 Q13,-20 10,-28 Z" fill="' + D2 + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="0" cy="-26" rx="6" ry="4.6" fill="#fff3e0"/>';
    s += o.hurt ? '<path d="M-7,-32 l4,1.4 M7,-32 l-4,1.4" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/><path d="M-3,-22.4 q3,-2.4 6,0" fill="none" stroke="' + INK + '" stroke-width="1.1" stroke-linecap="round"/>' : '<circle cx="-4.6" cy="-31" r="1.5" fill="' + INK + '"/><circle cx="4.6" cy="-31" r="1.5" fill="' + INK + '"/><path d="M-3,-24 q1.5,1.6 3,0 q1.5,1.6 3,0" fill="none" stroke="' + INK + '" stroke-width="1.1" stroke-linecap="round"/>';
    s += '<path d="M-2,-28 h4 l-2,2.4 Z" fill="' + INK + '"/><path d="M-9.6,-21 Q0,-15.6 9.6,-21" fill="none" stroke="#d8443b" stroke-width="3"/>';
    if (o.tag) s += '<rect x="-6" y="-18" width="12" height="11" rx="2" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.3"/><circle cx="0" cy="-13.6" r="2" fill="none" stroke="' + INK + '" stroke-width="1.3"/><path d="M0,-11.6 v3.2" stroke="' + INK + '" stroke-width="1.3"/>';
    return '<g transform="translate(' + P([x, f]) + ')">' + s + '</g>';
  }
  // Pet: a dog or a cat on a cushion. In this course: a virtual thread that needs its carrier.
  // o: pet ('dog' default | 'cat'), hurt (a bandage on one paw), tag (the yellow tag of the lock hangs on its collar), highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 48. Outline G.pet(x, y).
  function Pet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 48, 27, 27);
    s += prism(x, y + 43, 19, 19, 5, { top: '#d9c8f2', side: '#a98fd0' }, { sdy: 3, sw: 1.4 }) + petFig(x, y + 46, o);
    return wrapG('ido-pet', s, o);
  }
  G.pet = function (x, y) { return { x: x, y: y, a: 33, t: 48, hu: 19, hv: 19 }; };
  // end Pet

  // begin VetTable
  // VetTable: the table of an animal doctor, with a pet on it. In this course: the code that runs inside a lock.
  // o: pet ('cat' default | 'dog' | 'none'), hurt, tag (as in Pet), highlight, enter, dim.
  // (x, y) is the top of the head of the pet; floor at y + 74. Outline G.vetTable(x, y).
  function VetTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', k = { pet: o.pet || 'cat', hurt: o.hurt, tag: o.tag };
    if (o.highlight) s += ring(x, y + 74, 38, 28);
    s += prism(x, y + 66, 18, 12, 8, 'slab', { sdy: 4, sw: 1.4 }) + prism(x, y + 51, 7, 6, 15, { top: '#cdd5df', side: '#9aa3b2' }, { shadow: false, sw: 1.4 });
    s += prism(x, y + 44, 33, 21, 7, { top: '#eef3f8', side: '#a9c9ea' }, { shadow: false, sw: 1.5 });
    if (k.pet !== 'none') s += petFig(x, y + 48, k);
    return wrapG('ido-vettable', s, o);
  }
  G.vetTable = function (x, y) { return { x: x, y: y, a: 54, t: 74, hu: 33, hv: 21 }; };
  // end VetTable

  // begin Vet
  // Vet: the person of the object Person in a white coat. In this course: the one carrier that all virtual threads share.
  // o: the options of Person, and tag (true: the yellow tag of the lock hangs on the coat, so she cannot leave).
  // (x, y) is as in Person. Outline G.vet(x, y).
  function Vet(o) {
    o = o || {}; var x = o.x, y = o.y, k = {}, q, s = '', t = y + 40;
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'tag') k[q] = o[q];
    s = D.Person(k);
    s += '<path d="M' + P([x - 9.6, t - 38]) + ' Q' + P([x - 8, t - 44]) + ' ' + P([x - 3.6, t - 44.6]) + ' L' + P([x, t - 37]) + ' L' + P([x + 3.6, t - 44.6]) + ' Q' + P([x + 8, t - 44]) + ' ' + P([x + 9.6, t - 38]) + ' L' + P([x + 10.6, t - 13]) + ' Q' + P([x, t - 8]) + ' ' + P([x - 10.6, t - 13]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([x, t - 37]) + ' V' + n(t - 10.6) + '" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([x + 3.4, t - 22]) + ' h5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.2"/>';
    if (o.tag) s += '<rect x="' + n(x - 12) + '" y="' + n(t - 35) + '" width="13" height="13" rx="2" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(x - 5.5) + '" cy="' + n(t - 30.4) + '" r="2.4" fill="none" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([x - 5.5, t - 28]) + ' v4" stroke="' + INK + '" stroke-width="1.4"/>';
    return wrapG('ido-vet', s, o);
  }
  G.vet = function (x, y) { return { x: x, y: y, a: 20, t: 40, hu: 11, hv: 11 }; };
  // end Vet

  // begin Mountain
  // Mountain: a high mountain with snow and a path. In this course: one task that takes a long time, on its way.
  // o: climber (how far the person on the path is: 'top' | 'low' | none), storm (a dark cloud with snow), flag (the landing place at the top), highlight, enter, dim.
  // (x, y) is the top of the rock; floor at y + 92. Outline G.mountain(x, y).
  function Mountain(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', f = y + 92, i, sn = [[-26, 22], [-14, 30], [-2, 23], [10, 31], [22, 22], [-20, 40], [4, 41], [17, 40]];
    function fig(a, b) { return '<g transform="translate(' + P([x + a, y + b]) + ')"><path d="M7,-14 L10,2" stroke="' + INK + '" stroke-width="1.4" stroke-linecap="round"/><path d="M-5,0 Q-6,-13 0,-14 Q6,-13 5,0 Z" fill="#f0742e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M4,-9 L7.6,-6" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/><circle cx="0" cy="-18" r="5" fill="#e8b48f" stroke="' + INK + '" stroke-width="1.4"/><path d="M-5.4,-18.6 Q-5,-25 0,-25 Q5,-25 5.4,-18.6 Z" fill="#2f6fd0" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/></g>'; }
    if (o.highlight) s += ring(x, f - 22, 44, 44);
    s += '<path d="M' + P([x - 54, f - 22]) + ' L' + P([x, f + 5]) + ' L' + P([x + 54, f - 22]) + ' L' + P([x, f - 46]) + ' Z" fill="' + INK + '" opacity=".1"/>';
    s += '<path d="M' + P([x, y]) + ' L' + P([x - 15, y + 24]) + ' L' + P([x - 25, y + 34]) + ' L' + P([x - 52, f - 23]) + ' L' + P([x + 2, f]) + ' L' + P([x + 8, y + 50]) + ' Z" fill="#aab6c8"/><path d="M' + P([x, y]) + ' L' + P([x + 16, y + 26]) + ' L' + P([x + 24, y + 38]) + ' L' + P([x + 52, f - 23]) + ' L' + P([x + 2, f]) + ' L' + P([x + 8, y + 50]) + ' Z" fill="#7f8ea6"/>';
    s += '<path d="M' + P([x, y]) + ' L' + P([x - 15, y + 24]) + ' L' + P([x - 25, y + 34]) + ' L' + P([x - 14, y + 33]) + ' L' + P([x - 9, y + 41]) + ' L' + P([x - 1, y + 32]) + ' L' + P([x + 6, y + 43]) + ' L' + P([x + 13, y + 33]) + ' L' + P([x + 24, y + 38]) + ' L' + P([x + 16, y + 26]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x, y]) + ' L' + P([x - 15, y + 24]) + ' L' + P([x - 25, y + 34]) + ' L' + P([x - 52, f - 23]) + ' L' + P([x + 2, f]) + ' L' + P([x + 52, f - 23]) + ' L' + P([x + 24, y + 38]) + ' L' + P([x + 16, y + 26]) + ' Z" fill="none" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 12, f - 8]) + ' L' + P([x - 26, f - 22]) + ' L' + P([x - 6, f - 31]) + ' L' + P([x - 18, f - 44]) + ' L' + P([x - 8, f - 52]) + '" fill="none" stroke="#fff3d6" stroke-width="3" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="5 4"/>';
    if (o.flag) s += '<path d="M' + P([x, y + 1]) + ' V' + n(y - 17) + '" stroke="' + INK + '" stroke-width="1.6"/><path d="M' + P([x, y - 17]) + ' l14,4 l-14,5 Z" fill="#f6b73c" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    if (o.climber === 'low') s += fig(-16, 78); else if (o.climber) s += fig(-13, 49);
    if (o.storm) {
      s += '<path d="M' + P([x - 30, y + 14]) + ' Q' + P([x - 42, y + 12]) + ' ' + P([x - 38, y + 2]) + ' Q' + P([x - 34, y - 8]) + ' ' + P([x - 22, y - 5]) + ' Q' + P([x - 14, y - 19]) + ' ' + P([x + 3, y - 13]) + ' Q' + P([x + 18, y - 19]) + ' ' + P([x + 24, y - 5]) + ' Q' + P([x + 39, y - 7]) + ' ' + P([x + 39, y + 4]) + ' Q' + P([x + 40, y + 14]) + ' ' + P([x + 28, y + 14]) + ' Z" fill="#5f6f8d" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      for (i = 0; i < 8; i++) s += '<circle cx="' + n(x + sn[i][0]) + '" cy="' + n(y + sn[i][1]) + '" r="2.1" fill="#fff" stroke="' + INK + '" stroke-width=".8"/>';
    }
    return wrapG('ido-mountain', s, o);
  }
  G.mountain = function (x, y) { return { x: x, y: y, a: 54, t: 70, hu: 34, hv: 34 }; };
  // end Mountain

  // begin Helicopter
  // Helicopter: a red rescue helicopter that looks to the right. In this course: the job that the code can start only when each check is good.
  // o: fly (true: it is in the air, and the blades turn), highlight, enter, dim. (x, y) is the top of the mast; floor at y + 56. Outline G.helicopter(x, y).
  function Helicopter(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', k = o.fly ? -12 : 0;
    if (o.highlight) s += ring(x, y + 56, 32, 26);
    s += prism(x, y + 53, 26, 20, 3, { top: '#dfe5ee', side: '#a9b4c4' }, { sdy: 3, sw: 1.3 });
    s += '<path d="M' + P([x - 11, y + 50]) + ' L' + P([x, y + 44.5]) + ' M' + P([x - 5, y + 47.2]) + ' L' + P([x + 8, y + 53.5]) + ' M' + P([x + 1, y + 57]) + ' L' + P([x + 14, y + 50.5]) + '" stroke="#f6b73c" stroke-width="2.6" stroke-linecap="round"/>';
    s += '<g transform="translate(' + P([x, y + k]) + ')"><path d="M-12,40 V46 M11,40 V46" stroke="' + INK + '" stroke-width="2"/><path d="M-22,46 H20 Q25,46 26,42" fill="none" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    s += '<path d="M-14,19 L-47,15 L-47,21 L-14,32 Z" fill="#c23b2e" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M-44,17 L-51,5 L-43,5 L-38,16 Z" fill="#f4f6f9" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="M-19,26 Q-19,12 -4,12 H8 Q25,12 30,28 Q31,40 16,41 H-8 Q-19,40 -19,26 Z" fill="#e4503f" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M8,14.5 H9 Q22,15 27,28 H8 Z" fill="#cfe6fa" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<rect x="-14" y="16.5" width="16" height="16" rx="2.4" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M-6,19.5 v10 M-11,24.5 h10" stroke="#d8443b" stroke-width="3.4"/>';
    s += '<path d="M0,12 V2" stroke="' + INK + '" stroke-width="2.6"/>' + (o.fly ? '<ellipse cx="0" cy="2" rx="46" ry="7" fill="#9fb3d1" opacity=".45"/><path d="M-44,-1 L44,3 V5 L-44,1 Z M-30,6 L30,-4 V-2 L-30,8 Z" fill="#e6ebf2" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>' : '<path d="M-43,-2 L43,2 V6 L-43,2 Z" fill="#cdd5df" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>') + '<circle cx="0" cy="2" r="2.6" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/></g>';
    return wrapG('ido-helicopter', s, o);
  }
  G.helicopter = function (x, y) { return { x: x, y: y, a: 46, t: 56, hu: 26, hv: 20 }; };
  // end Helicopter

  // begin SnowSeat
  // SnowSeat: a hiker who sits in the snow with a red hat. In this course: the request that waits for its answer.
  // o: warm (true: no snow, a blanket and a hot cup), highlight, enter, dim. (x, y) is the top of the hat; floor at y + 44. Outline G.snowSeat(x, y).
  function SnowSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', w = o.warm;
    if (o.highlight) s += ring(x, y + 44, 28, 28);
    s += w ? prism(x, y + 40, 20, 20, 4, { top: '#e9c893', side: '#c79a57' }, { sdy: 3, sw: 1.4 }) : prism(x, y + 40, 20, 20, 4, { top: '#f4f9ff', side: '#b9cfe8' }, { sdy: 3, sw: 1.4 });
    if (!w) s += '<path d="M' + P([x - 20, y + 43]) + ' Q' + P([x - 19, y + 31]) + ' ' + P([x - 9, y + 33]) + ' Q' + P([x + 2, y + 27]) + ' ' + P([x + 11, y + 33]) + ' Q' + P([x + 20, y + 32]) + ' ' + P([x + 20, y + 43]) + ' Q' + P([x, y + 52]) + ' ' + P([x - 20, y + 43]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<g transform="translate(' + P([x, y]) + ')"><path d="M-11,41 Q-13,20 0,20 Q13,20 11,41 Q0,46 -11,41 Z" fill="' + (w ? '#f6b73c' : '#4f7fc4') + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += w ? '<path d="M-9,27 L9,36 M9,27 L-9,36" stroke="#c9822a" stroke-width="1.6"/><path d="M-4,30 h8 v6 q-4,3 -8,0 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M-1.6,27.4 q-1.6,-2 0,-4 M2,27.4 q-1.6,-2 0,-4" fill="none" stroke="' + INK + '" stroke-width="1" stroke-linecap="round"/>' : '<path d="M-10,31 Q0,38 10,31" fill="none" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M-10,31 Q0,38 10,31" fill="none" stroke="#3d68a8" stroke-width="3" stroke-linecap="round"/>';
    s += '<circle cx="0" cy="13" r="8.4" fill="#e8b48f" stroke="' + INK + '" stroke-width="1.5"/><path d="M-8.8,11 Q-9,0 0,0 Q9,0 8.8,11 Q0,7.4 -8.8,11 Z" fill="#d8443b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><circle cx="0" cy="-1" r="3" fill="#fff" stroke="' + INK + '" stroke-width="1.2"/><circle cx="-3" cy="14" r="1.2" fill="' + INK + '"/><circle cx="3" cy="14" r="1.2" fill="' + INK + '"/>' + (w ? '<path d="M-2.6,17 q2.6,2.4 5.2,0" ' : '<path d="M-2.4,18.2 q2.4,-1.8 4.8,0" ') + 'fill="none" stroke="' + INK + '" stroke-width="1.1" stroke-linecap="round"/></g>';
    if (!w) s += '<circle cx="' + n(x - 20) + '" cy="' + n(y + 8) + '" r="2" fill="#fff" stroke="' + INK + '" stroke-width=".8"/><circle cx="' + n(x + 19) + '" cy="' + n(y + 14) + '" r="2" fill="#fff" stroke="' + INK + '" stroke-width=".8"/><circle cx="' + n(x + 15) + '" cy="' + n(y - 4) + '" r="2" fill="#fff" stroke="' + INK + '" stroke-width=".8"/>';
    return wrapG('ido-snowseat', s, o);
  }
  G.snowSeat = function (x, y) { return { x: x, y: y, a: 34, t: 44, hu: 20, hv: 20 }; };
  // end SnowSeat

  // begin CupTable
  // CupTable: a person behind a small table, with a clay cup on it. In this course: one request, from its start to its result.
  // o: cup ('clay' default: grey and wet | 'paint': with blue bands | 'broken' | 'done': it shines, with a red heart | 'none'),
  //    skin, hair, bun, glasses, shirt, face (as in Person), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 24. Outline G.cupTable(x, y).
  function CupTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', k = o.cup || 'clay', c = Q(x, y + 24, 0, 25), m = { clay: '#b9b2a8', paint: '#d9d2c6', done: '#fff' }[k];
    if (o.highlight) s += ring(x, y + 24, 32, 28);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'orange', skin: o.skin || 'mid', hair: o.hair || '#8d8d93', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y + 5, 20, 13, 19, { top: '#e9c893', side: '#c79a57' }, { sdy: 4, sw: 1.4 }) + prism(x, y, 25, 17, 5, { top: '#f3ddb5', side: '#d0a76a' }, { shadow: false, sw: 1.4 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 1) + '" rx="17" ry="7.6" fill="#7f8ea6" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(y - 1.6) + '" rx="17" ry="7.6" fill="#dfe5ee" stroke="' + INK + '" stroke-width="1.4"/>';
    if (k === 'broken') s += '<g transform="translate(' + P([x, y]) + ')"><path d="M-12,0 L-10,-12 L-5,-7 L-1,-11 L1,1 Q-6,5 -12,0 Z M4,2 L5,-8 L9,-5 L12,-9 L12,-1 Q9,3 4,2 Z M-5,6 l5,-3 l3,4 Z" fill="#b9b2a8" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/></g>';
    else if (m) {
      s += '<g transform="translate(' + P([x, y - 2]) + ')"><path d="M9,-19 Q20,-19 18,-10 Q16,-4 8,-5" fill="none" stroke="' + INK + '" stroke-width="5.6" stroke-linecap="round"/><path d="M9,-19 Q20,-19 18,-10 Q16,-4 8,-5" fill="none" stroke="' + m + '" stroke-width="2.8" stroke-linecap="round"/><path d="M-11,-23 L-9,0 Q0,5 9,0 L11,-23 Z" fill="' + m + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><ellipse cx="0" cy="-23" rx="11" ry="4" fill="' + (k === 'done' ? '#f7d7c4' : '#8f887d') + '" stroke="' + INK + '" stroke-width="1.5"/>';
      s += k === 'paint' ? '<path d="M-10,-15 Q0,-11 10,-15 M-9.4,-8 Q0,-4 9.4,-8" fill="none" stroke="#3d7cc9" stroke-width="2.6"/>' : k === 'done' ? '<path d="M0,-3.6 C-9,-9 -6,-16 0,-12.4 C6,-16 9,-9 0,-3.6 Z" fill="#d8443b" stroke="' + INK + '" stroke-width="1.1"/><path d="M-17,-27 l-4,-4 M-18,-20 h-5 M16,-27 l4,-4" stroke="#e0a526" stroke-width="2" stroke-linecap="round"/>' : '';
      s += '</g>';
    }
    return wrapG('ido-cuptable', s, o);
  }
  G.cupTable = function (x, y) { return { x: x, y: y, a: 44, t: 24, hu: 25, hv: 17 }; };
  // end CupTable

  // begin CupShelf
  // CupShelf: an open shelf with clay cups that wait for the kiln. In this course: the line of requests in front of a semaphore.
  // o: cups (0 to 12), highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 62. Outline G.cupShelf(x, y).
  function CupShelf(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', m = Math.max(0, Math.min(12, o.cups == null ? 4 : o.cups)), i, a, b;
    if (o.highlight) s += ring(x, y + 62, 38, 20);
    s += prism(x, y, 30, 8, 62, { top: '#f3ddb5', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) g += '<rect x="-27" y="' + (4 + i * 19) + '" width="54" height="16" fill="#6b4a2a" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (i = 0; i < m; i++) { a = -20.5 + (i % 4) * 13.2; b = 58 - Math.floor(i / 4) * 19; g += '<path d="M' + (a + 4) + ',' + (b - 9) + ' q5,0 4,3.6 q-1,2.6 -4.4,2" fill="none" stroke="#d9d2c6" stroke-width="1.6"/><path d="M' + (a - 4.6) + ',' + (b - 11) + ' h9.2 l-1,11 h-7.2 Z" fill="' + ['#d9d2c6', '#f0c9a8', '#cfe0f2', '#d9d2c6'][(i * 3) % 4] + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>'; }
    s += '<g transform="' + onLeft(x, y, 8) + '">' + g + '</g>';
    return wrapG('ido-cupshelf', s, o);
  }
  G.cupShelf = function (x, y) { return { x: x, y: y, a: 34, t: 62, hu: 30, hv: 8 }; };
  // end CupShelf

  // begin Kiln
  // Kiln: a brick oven for clay cups, with a round opening and ten places. In this course: a resource with a limit, such as a connection pool.
  // o: cups (0 to 10 cups in it), count (a text of 3 characters at most on its sign), hot (false: no fire), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre (56 x 36, 56 high); floor at y + 56. Outline G.kiln(x, y).
  function Kiln(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', i, j, m = Math.max(0, Math.min(10, o.cups || 0)), a, b, c = Q(x, y, 14, -6), hot = o.hot !== false;
    if (o.highlight) s += ring(x, y + 56, 37, 27);
    s += prism(x, y, 28, 18, 56, { top: '#e9a183', side: '#c9694a' }, { sdy: 4, sw: 1.6 }) + prism(c[0], c[1] - 15, 7, 7, 15, { top: '#7a3f2c', side: '#b55a3d' }, { shadow: false, sw: 1.4 });
    for (i = 1; i < 7; i++) { g += 'M-28,' + i * 8 + ' H28 '; for (j = -21 + (i % 2) * 7; j < 28; j += 14) g += 'M' + j + ',' + (i - 1) * 8 + ' v8 '; }
    g = '<path d="' + g + '" stroke="#8d3f28" stroke-opacity=".55" stroke-width="1" fill="none"/>';
    g += '<path d="M-24,52 V31 Q-24,15 0,15 Q24,15 24,31 V52 Z" fill="#8d8d93" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M-20.5,50 V32 Q-20.5,18.5 0,18.5 Q20.5,18.5 20.5,32 V50 Z" fill="' + (hot ? '#f59a3c' : '#4a3a34') + '" stroke="' + INK + '" stroke-width="1.2"/>';
    if (hot) g += '<path d="M-17,50 q2,-9 5,-3 q3,-10 6,-2 q3,-10 6,-1 q3,-10 6,-1 q3,-9 6,-1 q3,-5 5,8 Z" fill="#ffd45e" opacity=".85"/>';
    g += '<path d="M-20.5,35.5 H20.5" stroke="' + INK + '" stroke-width="1.4"/>';
    for (i = 0; i < m; i++) { a = -15 + (i % 5) * 7.5; b = i < 5 ? 49.4 : 35; g += '<path d="M' + (a - 2.9) + ',' + (b - 8) + ' h5.8 l-.7,8 h-4.4 Z" fill="#fff" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>'; }
    if (o.count) g += '<rect x="-12" y="1.5" width="24" height="12.5" rx="2" fill="#26222b" stroke="' + INK + '" stroke-width="1.1"/>' + txt(0, 12.4, o.count, 12.5, { weight: 700, max: 21 }).replace(INK, '#ffd45e');
    s += '<g transform="' + onLeft(x, y, 18) + '">' + g + '</g>';
    return wrapG('ido-kiln', s, o);
  }
  G.kiln = function (x, y) { return { x: x, y: y, a: 46, t: 56, hu: 28, hv: 18 }; };
  // end Kiln

  // begin TokenBoard
  // TokenBoard: a board with ten hooks and round tokens. In this course: a semaphore with ten permits.
  // o: tokens (0 to 10 tokens on the board), highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 56. Outline G.tokenBoard(x, y).
  function TokenBoard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', m = Math.max(0, Math.min(10, o.tokens == null ? 10 : o.tokens)), i, a, b, e;
    if (o.highlight) s += ring(x, y + 56, 38, 18);
    [-22, 22].forEach(function (u) { e = Q(x, y, u, 0); s += prism(e[0], e[1] + 52, 5, 8, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(e[0], e[1] + 30, 2.4, 2.4, 22, { top: '#f3ddb5', side: '#c79a57' }, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 31, 2.4, 36, { top: '#f3ddb5', side: '#d9ab6c' }, { shadow: false, sw: 1.5 });
    for (i = 0; i < 10; i++) {
      a = -23.6 + (i % 5) * 11.8; b = 10 + Math.floor(i / 5) * 16;
      g += '<circle cx="' + a + '" cy="' + (b - 4) + '" r="1.5" fill="' + INK + '"/>';
      if (i < m) g += '<circle cx="' + a + '" cy="' + b + '" r="5" fill="#f6b73c" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + a + '" cy="' + b + '" r="2.2" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1"/>';
    }
    s += '<g transform="' + onLeft(x, y, 2.4) + '">' + g + '</g>';
    return wrapG('ido-tokenboard', s, o);
  }
  G.tokenBoard = function (x, y) { return { x: x, y: y, a: 33, t: 56, hu: 31, hv: 8 }; };
  // end TokenBoard

  // begin ShoeStore
  // ShoeStore: the shelf of the store room of a shoe shop, with boxes. In this course: the values that a producer can still give.
  // o: boxes (0 to 9), dark (true: the light of the store is off), highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 66. Outline G.shoeStore(x, y).
  function ShoeStore(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', m = Math.max(0, Math.min(9, o.boxes == null ? 9 : o.boxes)), i, a, b, C = ['#f4b183', '#a9c9ea', '#bfe3b4'];
    if (o.highlight) s += ring(x, y + 66, 40, 22);
    s += prism(x, y, 32, 10, 66, { top: '#f3ddb5', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) g += '<rect x="-29" y="' + (4 + i * 20.4) + '" width="58" height="17.4" fill="' + (o.dark ? '#2b2833' : '#6b4a2a') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (i = 0; i < m; i++) { a = -27 + (i % 3) * 18.4; b = 62.2 - Math.floor(i / 3) * 20.4; g += '<g' + (o.dark ? ' opacity=".5"' : '') + '><rect x="' + a + '" y="' + (b - 10) + '" width="16.8" height="10" fill="' + C[(i * 2) % 3] + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="' + (a - .8) + '" y="' + (b - 13) + '" width="18.4" height="4" rx=".8" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>'; }
    s += '<g transform="' + onLeft(x, y, 10) + '">' + g + '</g>';
    return wrapG('ido-shoestore', s, o);
  }
  G.shoeStore = function (x, y) { return { x: x, y: y, a: 36, t: 66, hu: 32, hv: 10 }; };
  // end ShoeStore

  // begin ShoeSeat
  // seated: a person who sits, seen from the front. (x, y) is the front edge of the seat; the feet are at y + 20, the top of the head is at y - 46.
  // o: shirt, skin ('light' | 'mid' | 'deep'), hair, bun, glasses, legs, shoes (colours), look (-1: to the left, 1: to the right), sad, arms (false: no arms)
  function seated(x, y, o) {
    var K = { light: '#f3cfae', mid: '#dba67c', deep: '#9a6847' }[o.skin || 'mid'], T = o.shirt || '#8fb8e8', L = o.legs || '#4a5568', H = o.hair || '#3b2a20', f = o.look || 1, s = '', e = 2 * f;
    [-1, 1].forEach(function (k) {
      var d = 'M' + P([x + k * 4.6, y - 3]) + ' L' + P([x + k * 6, y + 3]) + ' V' + n(y + 17);
      s += '<path d="' + d + '" fill="none" stroke="' + INK + '" stroke-width="8.4" stroke-linejoin="round"/><path d="' + d + '" fill="none" stroke="' + L + '" stroke-width="5.6" stroke-linejoin="round"/>';
      s += '<ellipse cx="' + n(x + k * 6 + f) + '" cy="' + n(y + 18.6) + '" rx="5.2" ry="3" fill="' + (o.shoes || INK) + '" stroke="' + INK + '" stroke-width="1.2"/>';
    });
    s += '<path d="M' + P([x - 10.5, y]) + ' L' + P([x - 10.5, y - 18]) + ' C' + P([x - 10.5, y - 27]) + ' ' + P([x + 10.5, y - 27]) + ' ' + P([x + 10.5, y - 18]) + ' L' + P([x + 10.5, y]) + ' Q' + P([x, y + 4]) + ' ' + P([x - 10.5, y]) + ' Z" fill="' + T + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    if (o.arms !== false) [-1, 1].forEach(function (k) { var d = 'M' + P([x + k * 9.6, y - 18]) + ' Q' + P([x + k * 14, y - 8]) + ' ' + P([x + k * 5, y - 3]); s += '<path d="' + d + '" fill="none" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="' + d + '" fill="none" stroke="' + T + '" stroke-width="4" stroke-linecap="round"/><circle cx="' + n(x + k * 4.4) + '" cy="' + n(y - 2.8) + '" r="2.5" fill="' + K + '" stroke="' + INK + '" stroke-width="1.1"/>'; });
    if (o.bun) s += '<circle cx="' + n(x - f * 3) + '" cy="' + n(y - 43.5) + '" r="3.8" fill="' + H + '" stroke="' + INK + '" stroke-width="1.2"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(y - 34) + '" r="8.8" fill="' + K + '" stroke="' + INK + '" stroke-width="1.5"/>';
    s += '<path d="M' + P([x - 9, y - 33]) + ' A9,9 0 0 1 ' + P([x + 9, y - 33]) + ' Q' + P([x + f * 4, y - 38.4]) + ' ' + P([x - f * 1.5, y - 37.4]) + ' Q' + P([x - f * 6, y - 36.4]) + ' ' + P([x - 9, y - 33]) + ' Z" fill="' + H + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<circle cx="' + n(x + e - 2.8) + '" cy="' + n(y - 32) + '" r="1.1" fill="' + INK + '"/><circle cx="' + n(x + e + 2.8) + '" cy="' + n(y - 32) + '" r="1.1" fill="' + INK + '"/>';
    if (o.glasses) s += '<circle cx="' + n(x + e - 3) + '" cy="' + n(y - 32) + '" r="2.6" fill="none" stroke="' + INK + '" stroke-width="1"/><circle cx="' + n(x + e + 3) + '" cy="' + n(y - 32) + '" r="2.6" fill="none" stroke="' + INK + '" stroke-width="1"/>';
    s += '<path d="M' + P([x + e - 2.4, y - (o.sad ? 27.6 : 28.6)]) + ' q2.4,' + (o.sad ? -1.8 : 2) + ' 4.8,0" fill="none" stroke="' + INK + '" stroke-width="1.1" stroke-linecap="round"/>';
    return s;
  }
  // ShoeSeat: a customer of a shoe shop on a stool. In this course: the collector of a flow, who gets one value at a time.
  // o: shoes ('none' default: only socks | a colour), box (true: an open box next to the stool), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.shoeSeat(x, y).
  function ShoeSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b, k = Object.assign({}, o, { shoes: !o.shoes || o.shoes === 'none' ? '#fff' : o.shoes });
    if (o.highlight) s += ring(x, y + 64, 30, 26);
    s += prism(x, y + 64, 23, 21, 2, { top: '#f2d9d4', side: '#d9a79d' }, { sdy: 2, sw: 1.2 }) + prism(x, y + 44, 13, 11, 16, { top: '#d9584c', side: '#a93a30' }, { shadow: false, sw: 1.5 });
    s += seated(x, y + 47, k);
    if (o.box) { b = Q(x, y + 54, 19, 3); s += prism(b[0], b[1], 8, 5, 8, { top: '#5c4630', side: '#f4b183' }, { shadow: false, sw: 1.2 }); }
    return wrapG('ido-shoeseat', s, o);
  }
  G.shoeSeat = function (x, y) { return { x: x, y: y, a: 40, t: 66, hu: 23, hv: 21 }; };
  // end ShoeSeat

  // begin DressRack
  // dress: a dress on a hanger, flat. (x, y) is the hook; the hem is at y + 36. c is its colour.
  function dress(x, y, c) {
    return '<path d="M' + P([x, y]) + ' v3 M' + P([x - 7, y + 7]) + ' L' + P([x, y + 3]) + ' L' + P([x + 7, y + 7]) + '" fill="none" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([x - 5, y + 6]) + ' Q' + P([x, y + 11]) + ' ' + P([x + 5, y + 6]) + ' L' + P([x + 4, y + 17]) + ' L' + P([x + 10, y + 35]) + ' Q' + P([x, y + 39]) + ' ' + P([x - 10, y + 35]) + ' L' + P([x - 4, y + 17]) + ' Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([x - 4.2, y + 17]) + ' Q' + P([x, y + 19]) + ' ' + P([x + 4.2, y + 17]) + '" fill="none" stroke="' + INK + '" stroke-width="1.3"/>';
  }
  // DressRack: a rack on wheels with dresses. In this course: the values that a producer can still give.
  // o: dresses (0 to 4), highlight, enter, dim. It stands along U. (x, y) is the middle of the bar; floor at y + 54. Outline G.dressRack(x, y).
  function DressRack(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.dresses == null ? 4 : o.dresses, i, a, b, C = ['#fff', '#f0796d', '#8fb8e8', '#ffd45e'];
    if (o.highlight) s += ring(x, y + 54, 42, 18);
    [-31, 31].forEach(function (u) { a = Q(x, y, u, 0); b = Q(x, y + 54, u, 0); s += '<path d="M' + P(Q(b[0], b[1], 0, 9)) + ' L' + P(Q(b[0], b[1], 0, -9)) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="5"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="#cdd5df" stroke-width="2.6"/>'; });
    a = Q(x, y, -31, 0); b = Q(x, y, 31, 0);
    for (i = 0; i < m; i++) { var q = Q(x, y, -22 + (4 - m + i) * 14.6, 0); s += dress(q[0], q[1], C[(4 - m + i) % 4]); }
    s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="#e6ebf2" stroke-width="2.8" stroke-linecap="round"/>';
    return wrapG('ido-dressrack', s, o);
  }
  G.dressRack = function (x, y) { return { x: x, y: y, a: 38, t: 54, hu: 32, hv: 9 }; };
  // end DressRack

  // begin CurtainDoor
  // CurtainDoor: a door with a red curtain, and a guard in front of it. In this course: the checker before the collector of a flow.
  // o: guard (false: nobody stands there), open (true: the curtain is at the side), and the options of Person for the guard, highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 82. Outline G.curtainDoor(x, y).
  function CurtainDoor(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, c, i, k = { shirt: o.shirt || 'blue', skin: o.skin || 'deep', hair: o.hair || '#2a211b', glasses: o.glasses, bun: o.bun, face: o.face || 'left', hold: 'none' };
    if (o.highlight) s += ring(x, y + 82, 32, 26);
    s += prism(x, y, 24, 4, 82, { top: '#ffd45e', side: '#d9a53c' }, { sdy: 3, sw: 1.5 });
    g = '<rect x="-19" y="9" width="38" height="71" fill="#3a3350" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.open) g += '<path d="M-19,9 H2 q1,30 -12,36 q-1,18 0,35 H-19 Z" fill="#d9584c" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"' + NS + '/>';
    else { g += '<path d="M-19,9 H19 V80 H-19 Z" fill="#d9584c" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>'; for (i = -2; i <= 2; i++) g += '<path d="M' + i * 6.4 + ',12 V79" stroke="#a93a30" stroke-width="1.6"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, 4) + '">' + g + '</g>';
    if (o.guard !== false) { c = Q(x, y + 82, 5, -15); k.x = c[0]; k.y = c[1] - 40; s += D.Person(k) + '<path d="M' + P([c[0] - 10, c[1] - 34]) + ' L' + P([c[0] + 9, c[1] - 22]) + '" stroke="' + INK + '" stroke-width="4.6"/><path d="M' + P([c[0] - 10, c[1] - 34]) + ' L' + P([c[0] + 9, c[1] - 22]) + '" stroke="#ffd45e" stroke-width="2.4"/>'; }
    return wrapG('ido-curtaindoor', s, o);
  }
  G.curtainDoor = function (x, y) { return { x: x, y: y, a: 34, t: 86, hu: 26, hv: 18 }; };
  // end CurtainDoor

  // begin ShowSeat
  // ShowSeat: a guest on a golden chair, who can hold up a card. In this course: the collector of a flow, who likes a value or refuses it.
  // o: card ('yes': a heart | 'no': a red cross | 'end': a stop sign | none), gone (true: the chair is empty), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.showSeat(x, y).
  function ShowSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = { top: '#ffe7a3', side: '#d9a53c' }, c = [x + 21, y + 4], k = o.card;
    if (o.highlight) s += ring(x, y + 64, 30, 26);
    s += prism(x, y + 64, 23, 21, 2, { top: '#d9c8f2', side: '#a98fd0' }, { sdy: 2, sw: 1.2 });
    s += '<path d="M' + P([x - 15, y + 48]) + ' V' + n(y + 14) + ' Q' + P([x - 15, y + 6]) + ' ' + P([x, y + 6]) + ' Q' + P([x + 15, y + 6]) + ' ' + P([x + 15, y + 14]) + ' V' + n(y + 48) + ' Z" fill="#d9584c" stroke="' + INK + '" stroke-width="5"/><path d="M' + P([x - 15, y + 48]) + ' V' + n(y + 14) + ' Q' + P([x - 15, y + 6]) + ' ' + P([x, y + 6]) + ' Q' + P([x + 15, y + 6]) + ' ' + P([x + 15, y + 14]) + ' V' + n(y + 48) + '" fill="none" stroke="#ffd45e" stroke-width="2.4"/>';
    s += prism(x, y + 45, 13, 11, 5, g, { shadow: false, sw: 1.4 });
    [[-11, -9], [11, -9], [11, 9]].forEach(function (q) { var b = Q(x, y + 50, q[0], q[1]); s += '<path d="M' + P(b) + ' v13" stroke="' + INK + '" stroke-width="3.6"/><path d="M' + P(b) + ' v13" stroke="#ffd45e" stroke-width="1.6"/>'; });
    if (!o.gone) s += seated(x, y + 47, o);
    if (k && !o.gone) {
      s += '<path d="M' + P([x + 9.6, y + 30]) + ' L' + P([x + 19, y + 24]) + '" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M' + P([x + 9.6, y + 30]) + ' L' + P([x + 19, y + 24]) + '" stroke="' + (o.shirt || '#8fb8e8') + '" stroke-width="4" stroke-linecap="round"/><path d="M' + P([c[0], c[1] + 8]) + ' v14" stroke="' + INK + '" stroke-width="2.4"/><rect x="' + n(c[0] - 10) + '" y="' + n(c[1] - 10) + '" width="20" height="20" rx="3" fill="#fff" stroke="' + INK + '" stroke-width="1.5"/>';
      s += k === 'yes' ? '<path transform="translate(' + P(c) + ')" d="M0,6.4 C-11,-1 -6,-9 0,-4 C6,-9 11,-1 0,6.4 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>' : k === 'no' ? '<path d="M' + P([c[0] - 5, c[1] - 5]) + ' l10,10 m0,-10 l-10,10" stroke="#d8443b" stroke-width="3.6" stroke-linecap="round"/>' : '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="7" fill="#d8443b" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([c[0] - 4, c[1]]) + ' h8" stroke="#fff" stroke-width="3"/>';
    }
    return wrapG('ido-showseat', s, o);
  }
  G.showSeat = function (x, y) { return { x: x, y: y, a: 42, t: 66, hu: 23, hv: 21 }; };
  // end ShowSeat

  // begin WallHatch
  // WallHatch: a piece of a wall with a hatch and a shelf in it. In this course: the channel that flowOn, buffer or channelFlow puts between two coroutines.
  // o: items (0 to 6 small bottles on the shelf), sign (a text of 4 characters at most over the hatch: the places), shut (true: the hatch is closed), paper (true: papers with a curve, and not bottles), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 82. Outline G.wallHatch(x, y).
  function WallHatch(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, m = Math.min(6, o.items || 0), C = ['#f4b183', '#a9c9ea', '#bfe3b4', '#d9c8f2'], c;
    if (o.highlight) s += ring(x, y + 82, 46, 22);
    s += prism(x, y, 38, 6, 82, { top: '#f4f1ec', side: '#cfc5b8' }, { sdy: 3, sw: 1.5 });
    g = '<path d="M-38,66 H38" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.2"' + NS + '/><rect x="-29" y="23" width="58" height="30" fill="' + (o.shut ? '#b98b55' : '#3a3350') + '" stroke="' + INK + '" stroke-width="1.5"' + NS + '/>';
    if (o.shut) g += '<path d="M-27,30.5 H27 M-27,38 H27 M-27,45.5 H27" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"' + NS + '/>';
    if (o.sign) g += '<rect x="-17" y="3.5" width="34" height="16" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 16, o.sign, 13, { weight: 800, max: 30 });
    s += '<g transform="' + onLeft(x, y, 6) + '">' + g + '</g>';
    c = Q(x, y + 53, 0, -12); s += prism(c[0], c[1], 32, 6, 4, WOOD, { shadow: false, sw: 1.4 });
    if (!o.shut) for (i = 0; i < m; i++) { var b = Q(c[0], c[1], -25 + i * 10, 0); if (o.paper) { s += '<path d="M' + P([b[0] - 4, b[1]]) + ' v-11 l9,-3 v11 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([b[0] - 2.4, b[1] - 5]) + ' l2,-4 l2,3 l2,-5" fill="none" stroke="#c0392b" stroke-width="1.1"/>'; continue; } s += '<path d="M' + P([b[0] - 4, b[1] + 1]) + ' V' + n(b[1] - 9) + ' Q' + P([b[0] - 4, b[1] - 12]) + ' ' + P([b[0] - 2, b[1] - 12]) + ' V' + n(b[1] - 15) + ' H' + n(b[0] + 2) + ' V' + n(b[1] - 12) + ' Q' + P([b[0] + 4, b[1] - 12]) + ' ' + P([b[0] + 4, b[1] - 9]) + ' V' + n(b[1] + 1) + ' Q' + P([b[0], b[1] + 3.4]) + ' ' + P([b[0] - 4, b[1] + 1]) + ' Z" fill="' + C[i % 4] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><rect x="' + n(b[0] - 4) + '" y="' + n(b[1] - 8) + '" width="8" height="5" fill="#fff" stroke="' + INK + '" stroke-width=".8"/>'; }
    return wrapG('ido-wallhatch', s, o);
  }
  G.wallHatch = function (x, y) { return { x: x, y: y, a: 40, t: 82, hu: 38, hv: 12 }; };
  // end WallHatch

  // begin NoteReader
  // NoteReader: a person who stands at a high desk and reads a paper with a lens. In this course: a slow producer that blocks its thread.
  // o: papers (0 to 4 on the desk), wait (true: the person holds one bottle and waits), and the options of Person, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 34. Outline G.noteReader(x, y).
  function NoteReader(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = Q(x, y + 34, 0, 22), m = o.papers == null ? 3 : o.papers, i, t = Q(x, y, 0, 0);
    if (o.highlight) s += ring(x, y + 34, 30, 28);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y + 4, 18, 11, 30, { top: '#cfe6da', side: '#8fb8a2' }, { sdy: 4, sw: 1.5 }) + prism(x, y, 21, 14, 4, { top: '#f3ddb5', side: '#d0a76a' }, { shadow: false, sw: 1.4 });
    for (i = 0; i < m; i++) s += '<path d="' + poly([Q(x, y - i * 2.4, -13, -9), Q(x, y - i * 2.4, -13, 9), Q(x, y - i * 2.4, 5, 9), Q(x, y - i * 2.4, 5, -9)]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    if (m) { t = Q(x, y - (m - 1) * 2.4, -4, 0); s += '<path d="M' + P([t[0] - 9, t[1] + 1]) + ' q3,-4 5,0 t5,0 t5,0 M' + P([t[0] - 5, t[1] + 5]) + ' q3,-4 5,0 t4,0" fill="none" stroke="' + INK + '" stroke-width="1.1"/>'; }
    t = Q(x, y - 2, 15, -5); s += '<path d="M' + P([t[0] - 4, t[1]]) + ' l7,6" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/><ellipse cx="' + n(t[0] - 7) + '" cy="' + n(t[1] - 3) + '" rx="5.6" ry="4.4" fill="#cfe6fa" stroke="' + INK + '" stroke-width="1.6"/>';
    return wrapG('ido-notereader', s, o);
  }
  G.noteReader = function (x, y) { return { x: x, y: y, a: 44, t: 34, hu: 21, hv: 16 }; };
  // end NoteReader

  // begin SushiBelt
  // plate: a small plate with two pieces of sushi. k changes the colour of the plate.
  function plate(x, y, k) {
    var C = ['#8fb8e8', '#f0a39a', '#bfe3b4', '#ffd45e'][k % 4];
    return '<ellipse cx="' + n(x) + '" cy="' + n(y + 1.4) + '" rx="8.6" ry="4.6" fill="' + INK + '"/><ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="8.6" ry="4.6" fill="' + C + '" stroke="' + INK + '" stroke-width="1.2"/>' +
      [[-2.8, -.6], [3, .6]].map(function (q) { return '<rect x="' + n(x + q[0] - 2.8) + '" y="' + n(y + q[1] - 4) + '" width="5.6" height="4.2" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M' + P([x + q[0] - 2.8, y + q[1] - 3]) + ' q2.8,-3.6 5.6,0" fill="#f08a5d" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>'; }).join('');
  }
  // SushiBelt: a belt for plates in front of the guests. In this course: the channel of a buffer, with its places.
  // o: plates (0 to 10), places (10 default | 1: a lid is on the belt, and one place is free), sign (a text of 4 characters at most), highlight, enter, dim.
  // It runs along U. (x, y) is the top-face centre; floor at y + 26. Outline G.sushiBelt(x, y).
  function SushiBelt(o) {
    o = o || {}; var x = o.x, y = o.y, one = o.places === 1, hu = 48, hv = 15, s = '', i, c, m = Math.min(one ? 1 : 10, o.plates || 0);
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 26, { top: '#e9c893', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y, -hu + 3, -hv + 3), Q(x, y, -hu + 3, hv - 3), Q(x, y, hu - 3, hv - 3), Q(x, y, hu - 3, -hv + 3)]) + '" fill="#4a4754" stroke="' + INK + '" stroke-width="1.2"/>';
    if (one) { [-1, 1].forEach(function (k) { c = Q(x, y, k * 29, 0); s += prism(c[0], c[1] - 5, 16, hv - 3, 5, { top: '#f3ddb5', side: '#d0a76a' }, { shadow: false, sw: 1.2 }); }); }
    else for (i = -hu + 11; i < hu - 4; i += 9) s += '<path d="M' + P(Q(x, y, i, -hv + 3)) + ' L' + P(Q(x, y, i, hv - 3)) + '" stroke="#77738a" stroke-width="1"/>';
    for (i = m - 1; i >= 0; i--) if (i % 2 === 1 || one) { c = one ? [x, y] : Q(x, y, 38 - (i >> 1) * 19, 6); s += plate(c[0], c[1] - 1, i); }
    for (i = m - 1; i >= 0; i--) if (i % 2 === 0 && !one) { c = Q(x, y, 38 - (i >> 1) * 19, -6); s += plate(c[0], c[1] - 1, i); }
    if (o.sign) s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-17" y="5" width="34" height="16" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 17.6, o.sign, 13, { weight: 800, max: 30 }) + '</g>';
    return wrapG('ido-sushibelt', s, o);
  }
  G.sushiBelt = function (x, y) { return { x: x, y: y, a: 64, t: 26, hu: 48, hv: 15 }; };
  // end SushiBelt

  // begin BarGuest
  // BarGuest: a guest on a stool next to a small table. In this course: the collector behind a buffer.
  // o: phone (true: the guest is on the phone), plate (true: a plate on the table), half (true: a plate that is half eaten), wipe (true: a cloth), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.barGuest(x, y).
  function BarGuest(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', t = [x + 24, y + 38], k = Object.assign({}, o);
    if (o.highlight) s += ring(x + 6, y + 64, 34, 24);
    s += cyl(x, y + 45, 12, 17, { top: '#8a4b2a', side: '#6b3a20', round: '#7a4226' }, { sw: 1.4 });
    s += seated(x, y + 46, k);
    if (o.phone) s += '<path d="M' + P([x + 9.6, y + 29]) + ' Q' + P([x + 19, y + 24]) + ' ' + P([x + 11, y + 15]) + '" fill="none" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M' + P([x + 9.6, y + 29]) + ' Q' + P([x + 19, y + 24]) + ' ' + P([x + 11, y + 15]) + '" fill="none" stroke="' + (o.shirt || '#8fb8e8') + '" stroke-width="4" stroke-linecap="round"/><rect x="' + n(x + 7.6) + '" y="' + n(y + 6) + '" width="6" height="12" rx="1.6" fill="#3d3947" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([x + 18, y + 4]) + ' q5,5 1,11 M' + P([x + 23, y + 1]) + ' q8,8 2,17" fill="none" stroke="#e0a526" stroke-width="1.8" stroke-linecap="round"/>';
    s += cyl(t[0], t[1] + 4, 3, 24, { top: '#cdd5df', side: '#9aa3b2', round: '#b5bdca' }, { sw: 1.2 }) + cyl(t[0], t[1], 14, 4, { top: '#f3ddb5', side: '#d0a76a', round: '#e2c08a' }, { sw: 1.4 });
    if (o.plate) s += plate(t[0], t[1] - 1, 0);
    if (o.half) s += '<ellipse cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" rx="8.6" ry="4.6" fill="#f0a39a" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([t[0] - 4, t[1]]) + ' q2,-5 5,0 Z" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M' + P([t[0] + 2, t[1] + 1]) + ' h1 m2,-2 h1" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';
    if (o.wipe) s += '<path d="M' + P([t[0] - 9, t[1] + 1]) + ' q4,-6 9,-3 q6,-1 8,4 q-8,5 -17,-1 Z" fill="#a9c9ea" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    return wrapG('ido-barguest', s, o);
  }
  G.barGuest = function (x, y) { return { x: x, y: y, a: 44, t: 66, hu: 14, hv: 12 }; };
  // end BarGuest

  // begin LiftRow
  // LiftRow: four car lifts of a garage, two by two. In this course: the lanes of flatMapMerge, where each lift is one inner flow.
  // o: cars (0 to 4 lifts with a car), bad (1 to 4: this car smokes), highlight, enter, dim. (x, y) is the middle of the floor, 30 px up; floor at y + 30. Outline G.liftRow(x, y).
  function LiftRow(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.cars == null ? 4 : o.cars, i, M = ['blue', 'orange', 'green', 'purple'];
    if (o.highlight) s += ring(x, y + 30, 54, 44);
    s += '<path d="' + poly([Q(x, y + 30, -48, -38), Q(x, y + 30, -48, 38), Q(x, y + 30, 48, 38), Q(x, y + 30, 48, -38)]) + '" fill="#dfe5ee" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-24, 19], [24, 19], [-24, -19], [24, -19]].forEach(function (q, k) {
      var c = Q(x, y + 30, q[0], q[1]), on = k < m;
      s += prism(c[0], c[1] - (on ? 18 : 3), 4, 4, on ? 18 : 3, { top: '#cdd5df', side: '#8a93a3' }, { shadow: false, sw: 1.2 });
      s += prism(c[0], c[1] - (on ? 22 : 7), 18, 8, 4, { top: '#ffd45e', side: '#d9a53c' }, { shadow: false, sw: 1.3 });
      if (on) { s += carAt(c[0], c[1] - 22, M[k], 1).replace(/<ellipse[^>]*filter[^>]*>/, ''); if (o.bad === k + 1) s += '<path d="M' + P([c[0] + 12, c[1] - 34]) + ' q-5,-5 0,-9 q5,-5 0,-10 M' + P([c[0] + 19, c[1] - 32]) + ' q-5,-5 0,-9 q4,-4 0,-8" fill="none" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P([c[0] + 12, c[1] - 34]) + ' q-5,-5 0,-9 q5,-5 0,-10 M' + P([c[0] + 19, c[1] - 32]) + ' q-5,-5 0,-9 q4,-4 0,-8" fill="none" stroke="#9aa3b2" stroke-width="2.8" stroke-linecap="round"/>'; }
    });
    return wrapG('ido-liftrow', s, o);
  }
  G.liftRow = function (x, y) { return { x: x, y: y, a: 72, t: 30, hu: 48, hv: 38 }; };
  // end LiftRow

  // begin CarQueue
  // CarQueue: cars that wait in a line. In this course: the values of an outer flow, or the tasks that come in.
  // o: cars (0 to 3), highlight, enter, dim. The line goes along U. (x, y) is the middle, 22 px over the floor. Outline G.carQueue(x, y).
  function CarQueue(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.cars == null ? 3 : o.cars, i, c, M = ['green', 'orange', 'blue'];
    if (o.highlight) s += ring(x, y + 22, 58, 16);
    s += '<path d="' + poly([Q(x, y + 22, -54, -13), Q(x, y + 22, -54, 13), Q(x, y + 22, 54, 13), Q(x, y + 22, 54, -13)]) + '" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    for (i = 3 - m; i < 3; i++) { c = Q(x, y + 22, -36 + i * 36, 0); s += carAt(c[0], c[1], M[i], 1); }
    return wrapG('ido-carqueue', s, o);
  }
  G.carQueue = function (x, y) { return { x: x, y: y, a: 54, t: 22, hu: 54, hv: 13 }; };
  // end CarQueue

  // begin CallDesk
  // CallDesk: a desk with a telephone, and a person behind it. In this course: the operators of a flow between the upstream and the collector.
  // o: person (false: nobody, a machine makes the call), talk (true: the receiver is at the ear), ring (true), and the person options of ServiceDesk, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 26. Outline G.callDesk(x, y).
  function CallDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 15, s = '', c, h, p, B = { top: '#f0796d', side: '#b84a40' };
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    if (o.person !== false) { p = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: p[0], y: p[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    s += prism(x, y, hu, hv, 26, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 4, -2); s += prism(c[0], c[1] - 7, 9, 7, 7, B, { shadow: false, sw: 1.2 });
    s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 7) + '" rx="5" ry="2.9" fill="#fff" stroke="' + INK + '" stroke-width="1"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 7) + '" r="1.2" fill="' + INK + '"/>';
    if (o.talk && p) { h = [p[0] + 10, p[1] - 32]; s += '<path d="M' + P([c[0] - 9, c[1] - 3]) + ' q-9,-3 -4,-9 q6,-5 ' + n(h[0] - c[0] + 12) + ',' + n(h[1] - c[1] + 19) + '" fill="none" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([h[0] + 1, h[1] - 6]) + ' q5,6 -1,13" fill="none" stroke="' + INK + '" stroke-width="7" stroke-linecap="round"/><path d="M' + P([h[0] + 1, h[1] - 6]) + ' q5,6 -1,13" fill="none" stroke="#f0796d" stroke-width="4.4" stroke-linecap="round"/>'; }
    else { h = Q(c[0], c[1] - 13, -9, 2); p = Q(c[0], c[1] - 13, 9, 2); s += '<path d="M' + P(h) + ' L' + P(p) + '" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round"/><path d="M' + P(h) + ' L' + P(p) + '" stroke="#f0796d" stroke-width="4.8" stroke-linecap="round"/>'; }
    if (o.ring) s += '<path d="M' + P([c[0] - 16, c[1] - 24]) + ' q-5,6 -2,13 M' + P([c[0] + 18, c[1] - 18]) + ' q5,6 2,13" fill="none" stroke="#d98a1f" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-calldesk', s, o);
  }
  G.callDesk = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 30, hv: 17 }; };
  // end CallDesk

  // begin TowTruck
  // TowTruck: a truck with a crane and a hook, long along U. In this course: the remote service that a flow calls.
  // o: load (0 to 5 boxes on its back), crane (false: a flat back with no crane), mat (the cab: 'orange' default), dir (1), highlight, enter, dim.
  // (x, y) is the outline top; floor at y + 34. Outline G.towTruck(x, y).
  function TowTruck(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 34, hv = 11, s = '', c, i, m = o.mat || 'orange', L = o.load || 0;
    if (o.highlight) s += ring(x, F, hu + 9, hv + 9);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="40" ry="18" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
    s += prism(x, F - 11, hu, hv, 6, { top: '#cdd5df', side: '#8a93a3' }, { shadow: false, sw: 1.4 });
    if (!L && o.crane !== false) {
      c = Q(x, F - 11, -2, 0); s += prism(c[0], c[1] - 9, 5, 6, 9, m, { shadow: false, sw: 1.2 });
      var a = [c[0], c[1] - 9], b = Q(x, F - 46, -34, 0);
      s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="#ffd45e" stroke-width="4" stroke-linecap="round"/><path d="M' + P(b) + ' v16 q0,5 4,4 q3,-1 2,-4" fill="none" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';
    } else for (i = 0; i < Math.min(5, L); i++) { c = Q(x, F - 11, [-24, -8, -24, -8, -16][i], 0); s += prism(c[0], c[1] - [9, 9, 18, 18, 27][i], 7, 7, 9, WOOD, { shadow: false, sw: 1.1 }); }
    c = Q(x, F - 11, 20, 0); s += prism(c[0], c[1] - 17, 11, hv, 17, m, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(c[0], c[1] - 17, hv) + '"><rect x="-7" y="3" width="14" height="7" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width="1"' + NS + '/></g><g transform="' + onRight(c[0], c[1] - 17, 11) + '"><rect x="-8" y="3" width="16" height="7" rx="1" fill="#e6f4fb" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    s += prism(c[0], c[1] - 20, 2.4, 5, 3, { top: '#ffd45e', side: '#e0a526' }, { shadow: false, sw: 1.1 });
    [-20, 20].forEach(function (u) { var w = Q(x, F - 5, u, -hv); s += '<ellipse cx="' + n(w[0]) + '" cy="' + n(w[1]) + '" rx="5" ry="6.2" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(w[0] - .5) + '" cy="' + n(w[1]) + '" r="2" fill="#cfd6df"/>'; });
    return wrapG('ido-towtruck', s, o);
  }
  G.towTruck = function (x, y) { return { x: x, y: y, a: 44, t: 34, hu: 34, hv: 11 }; };
  // end TowTruck

  // begin FuelPump
  // FuelPump: two petrol pumps on an island. It shows the place of a story (a petrol station).
  // o: mat, highlight, enter, dim. (x, y) is the outline top; floor at y + 44. Outline G.fuelPump(x, y).
  function FuelPump(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 44, 36, 18);
    s += prism(x, y + 40, 28, 10, 4, 'slab', { sdy: 3, sw: 1.3 });
    [-14, 14].forEach(function (u) {
      var c = Q(x, y + 40, u, 0);
      s += prism(c[0], c[1] - 34, 8, 6, 34, o.mat || { top: '#ffc4bd', side: '#e5675b' }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(c[0], c[1] - 34, 6) + '"><rect x="-5.6" y="4" width="11.2" height="9" rx="1" fill="#26343f" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-3.6,7 h7 M-3.6,10 h5" stroke="#8ff0b5" stroke-width="1.4"' + NS + '/><rect x="-4" y="17" width="8" height="10" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
      var h = Q(c[0], c[1] - 24, 8, -2); s += '<path d="M' + P(h) + ' q9,4 5,16 q-3,8 -8,2" fill="none" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/>';
    });
    return wrapG('ido-fuelpump', s, o);
  }
  G.fuelPump = function (x, y) { return { x: x, y: y, a: 30, t: 44, hu: 28, hv: 10 }; };
  // end FuelPump

  // begin Train
  // Train: an engine and one coach of a railway, long along U, on a piece of track. It shows the place of a story (a railway station).
  // o: mat (the engine: 'green' default), lit (true: the windows are lit), highlight, enter, dim. (x, y) is the outline top; floor at y + 36. Outline G.train(x, y).
  function Train(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', c, g, i, W = o.lit === false ? '#cfe6f1' : '#ffe9a8', m = o.mat || { top: '#7cc49a', side: '#3f8f68' };
    if (o.highlight) s += ring(x, F, 58, 18);
    s += '<path d="' + poly([Q(x, F, -54, -13), Q(x, F, -54, 13), Q(x, F, 54, 13), Q(x, F, 54, -13)]) + '" fill="#d8d3ca" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    for (i = -48; i <= 48; i += 12) s += '<path d="M' + P(Q(x, F, i, -10)) + ' L' + P(Q(x, F, i, 10)) + '" stroke="#8a5a34" stroke-width="3"/>';
    c = Q(x, F - 33, -25, 0); s += prism(c[0], c[1], 23, 9, 28, { top: '#fff3df', side: '#e0b070' }, { shadow: false, sw: 1.4 });
    g = ''; [-15, -5, 5, 15].forEach(function (u) { g += '<rect x="' + (u - 3.6) + '" y="5" width="7.2" height="9" rx="1" fill="' + W + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; }); g += '<path d="M-23,19 H23" stroke="#b84a40" stroke-width="3"' + NS + '/>';
    [-13, 13].forEach(function (u) { g += '<circle cx="' + u + '" cy="28.6" r="4" fill="#2b2833" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; });
    s += '<g transform="' + onLeft(c[0], c[1], 9) + '">' + g + '</g>';
    c = Q(x, F - 35, 11, 0); s += prism(c[0], c[1], 9, 9, 30, m, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><rect x="-5" y="5" width="10" height="9" rx="1" fill="' + W + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="0" cy="30.4" r="4.4" fill="#b84a40" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    c = Q(x, F - 22, 34, 0); s += prism(c[0], c[1], 14, 7.5, 17, m, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(c[0], c[1], 7.5) + '"><circle cx="-6" cy="17" r="4.4" fill="#b84a40" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="6" cy="17" r="4.4" fill="#b84a40" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g><g transform="' + onRight(c[0], c[1], 14) + '"><circle cx="0" cy="6.6" r="3.4" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    c = Q(x, F - 22, 40, 0); s += cyl(c[0], c[1] - 13, 3.4, 13, DARK, { sw: 1.2 });
    s += '<path d="M' + P([c[0] - 1, c[1] - 19]) + ' q-7,-2 -5,-8 q5,-5 9,0 q6,1 3,6 q-3,4 -7,2 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    return wrapG('ido-train', s, o);
  }
  G.train = function (x, y) { return { x: x, y: y, a: 58, t: 36, hu: 54, hv: 13 }; };
  // end Train

  // begin Volcano
  // Volcano: a volcano with a sensor on its side. In this course: the library that calls a listener, and each signal is one value.
  // o: smoke (0 to 3), lava (true), signal (true: the sensor sends), toy (true: a small model on a table, for a test), highlight, enter, dim.
  // (x, y) is the crater; floor at y + 56; the smoke goes to the left. Outline G.volcano(x, y).
  function Volcano(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 56, s = '', i, k = o.smoke == null ? 1 : o.smoke;
    if (o.highlight) s += ring(x, F, 44, 30);
    if (o.toy) s += prism(x, F - 5, 36, 26, 5, WOOD, { sdy: 3, sw: 1.4 });
    else s += '<ellipse cx="' + n(x) + '" cy="' + n(F - 2) + '" rx="58" ry="20" fill="' + SHADOW + '" opacity=".18" filter="url(#ido-blur-md)"/>';
    var w = o.toy ? 34 : 52, B = F - (o.toy ? 9 : 4);
    s += '<path d="M' + P([x - 13, y + 2]) + ' C' + P([x - 20, y + 24]) + ' ' + P([x - w * .7, B - 14]) + ' ' + P([x - w, B]) + ' Q' + P([x, B + 22]) + ' ' + P([x + w, B]) + ' C' + P([x + w * .7, B - 14]) + ' ' + P([x + 20, y + 24]) + ' ' + P([x + 13, y + 2]) + ' Z" fill="#b99a86" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x + 13, y + 2]) + ' C' + P([x + 20, y + 24]) + ' ' + P([x + w * .7, B - 14]) + ' ' + P([x + w, B]) + ' Q' + P([x + w * .5, B + 12]) + ' ' + P([x + 10, B + 10.6]) + ' Q' + P([x + 16, y + 30]) + ' ' + P([x + 3, y + 6]) + ' Z" fill="#93756a" opacity=".75"/>';
    if (o.lava !== false) s += '<path d="M' + P([x - 8, y + 4]) + ' q-2,10 -6,17 q3,6 7,1 q1,10 5,14 q5,-5 3,-14 q4,3 6,-2 q-4,-8 -5,-15 Z" fill="#f0803c" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 2) + '" rx="13" ry="5" fill="#f6a13c" stroke="' + INK + '" stroke-width="1.4"/>';
    for (i = 0; i < k; i++) { var c = [[x - 19, y - 4, 7], [x - 33, y - 11, 8], [x - 47, y - 19, 7]][i]; s += '<path d="M' + P([c[0] - c[2], c[1] + 3]) + ' a6,6 0 0 1 3,-9 a7,7 0 0 1 12,1 a5,5 0 0 1 1,9 q-8,4 -16,-1 Z" fill="#e3e1e6" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>'; }
    var q = [x + w * .5, B - 8];
    s += prism(q[0], q[1] - 8, 7, 6, 9, { top: '#fff', side: '#c9ced6' }, { shadow: false, sw: 1.3 });
    s += '<path d="M' + P([q[0], q[1] - 8]) + ' v-15" stroke="' + INK + '" stroke-width="2"/><circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 24) + '" r="3" fill="' + (o.signal ? '#ffd45e' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1.2"/>';
    if (o.signal) s += '<path d="M' + P([q[0] + 7, q[1] - 30]) + ' q5,6 0,12 M' + P([q[0] + 12, q[1] - 33]) + ' q8,9 0,18" fill="none" stroke="#d98a1f" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-volcano', s, o);
  }
  G.volcano = function (x, y) { return { x: x, y: y, a: 50, t: 56, hu: 26, hv: 26 }; };
  // end Volcano

  // begin Village
  // Village: three small houses and a church tower. In this course: the code that needs each value (the user of the result).
  // o: lit (true: the windows are lit), highlight, enter, dim. (x, y) is the outline top; floor at y + 60. Outline G.village(x, y).
  function Village(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 60, s = '', W = o.lit ? '#ffd45e' : '#cfe6f1';
    if (o.highlight) s += ring(x, F, 42, 36);
    function hut(u, v, w, d, h, col) {
      var c = Q(x, F - h, u, v), a = Q(c[0], c[1], -w - 2, d + 1), b = Q(c[0], c[1], w + 2, d + 1), e = Q(c[0], c[1], w + 2, -d - 1), f = Q(c[0], c[1], -w - 2, -d - 1), t1 = Q(c[0], c[1] - d * 1.1, -w - 2, 0), t2 = Q(c[0], c[1] - d * 1.1, w + 2, 0);
      var r = prism(c[0], c[1], w, d, h, { top: '#f6e6c8', side: '#dcb98a' }, { shadow: false, sw: 1.3 });
      r += '<path d="' + poly([b, t2, e]) + '" fill="#cfae7e" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="' + poly([f, t1, t2, e]) + '" fill="' + col + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      r += '<g transform="' + onLeft(c[0], c[1], d) + '"><rect x="' + n(-w + 3) + '" y="4" width="5.6" height="6" fill="' + W + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="' + n(w - 8) + '" y="' + n(h - 10) + '" width="5" height="10" fill="#8a4b2a" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
      return r;
    }
    var c = Q(x, F - 34, -20, 12); s += prism(c[0], c[1], 7, 7, 34, { top: '#f4f1ec', side: '#cfc5b8' }, { shadow: false, sw: 1.3 });
    s += '<path d="' + poly([Q(c[0], c[1], -8, -8), [c[0], c[1] - 20], Q(c[0], c[1], 8, -8)]) + '" fill="#5f6f8d" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="' + poly([Q(c[0], c[1], 8, -8), [c[0], c[1] - 20], Q(c[0], c[1], 8, 8)]) + '" fill="#47566f" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(c[0], c[1], 7) + '"><circle cx="0" cy="9" r="3.4" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    s += hut(14, 16, 13, 9, 15, '#e07a68') + hut(-16, -14, 13, 9, 15, '#7cc49a') + hut(19, -18, 12, 9, 14, '#e9a94f');
    return wrapG('ido-village', s, o);
  }
  G.village = function (x, y) { return { x: x, y: y - 4, a: 44, t: 64, hu: 34, hv: 28 }; };
  // end Village

  // begin AppleMachine
  // apple: one apple at (x, y). c is its colour.
  function apple(x, y, c, r) { r = r || 4; return '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + r + '" fill="' + (c || '#e5534b') + '" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([x, y - r + .6]) + ' q.6,-2.6 2.6,-3" fill="none" stroke="#3f8f68" stroke-width="1.4" stroke-linecap="round"/>'; }
  // AppleMachine: a machine that picks apples, with its driver. In this course: a fast producer (a publisher).
  // o: apples (0 to 3 apples that are ready on its slide), skin, shirt, hair, highlight, enter, dim.
  // It is long along U. (x, y) is the top of the body; floor at y + 34. Outline G.appleMachine(x, y).
  function AppleMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', c, i, B = { top: '#9fd3c7', side: '#4d9a8a' }, m = o.apples || 0;
    if (o.highlight) s += ring(x, F, 44, 22);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="46" ry="20" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
    c = Q(x, F - 9, -24, 0); s += prism(c[0], c[1] - 38, 3, 3, 38, DARK, { shadow: false, sw: 1.1 });
    s += '<path d="M' + P([c[0] - 12, c[1] - 48]) + ' q12,14 24,0 M' + P([c[0], c[1] - 37]) + ' v-14 M' + P([c[0] - 7, c[1] - 41]) + ' l-4,-9 M' + P([c[0] + 7, c[1] - 41]) + ' l4,-9" fill="none" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    s += prism(x, F - 26, 30, 13, 18, B, { shadow: false, sw: 1.4 });
    c = Q(x, F - 26, 0, 0); s += '<g transform="translate(' + P([c[0], c[1] - 9]) + ')"><path d="M-8,10 Q-9,-4 0,-5 Q9,-4 8,10 Z" fill="' + (o.shirt || '#f6b27a') + '" stroke="' + INK + '" stroke-width="1.4"/><circle cx="0" cy="-12" r="7.4" fill="' + (o.skin || '#8a5a3c') + '" stroke="' + INK + '" stroke-width="1.4"/><path d="M-8,-13 q8,-12 16,0 l4,1.6 h-20 Z" fill="#f2c14e" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><circle cx="1" cy="-10.6" r=".9" fill="' + INK + '"/><circle cx="5" cy="-10.4" r=".9" fill="' + INK + '"/></g>';
    c = Q(x, F - 26, 13, 0); s += prism(c[0], c[1] - 9, 3, 10, 9, B, { shadow: false, sw: 1.2 });
    var a = Q(x, F - 22, 30, 7), b = Q(x, F - 22, 30, -7), d = Q(x, F - 6, 50, -7), e = Q(x, F - 6, 50, 7);
    s += '<path d="' + poly([a, b, d, e]) + '" fill="#f3ddb5" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    for (i = 0; i < m; i++) { c = Q(x, F - 10 - i * 5, 45 - i * 6.5, 0); s += apple(c[0], c[1] - 4); }
    [-18, 18].forEach(function (u) { var w = Q(x, F - 7, u, -13); s += '<ellipse cx="' + n(w[0]) + '" cy="' + n(w[1]) + '" rx="7" ry="8.6" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(w[0] - .6) + '" cy="' + n(w[1]) + '" r="3" fill="#ffd45e" stroke="' + INK + '" stroke-width=".8"/>'; });
    return wrapG('ido-applemachine', s, o);
  }
  G.appleMachine = function (x, y) { return { x: x, y: y, a: 44, t: 34, hu: 28, hv: 14 }; };
  // end AppleMachine

  // begin AppleHeap
  // AppleHeap: apples on the floor, or in a crate with places. In this course: the queue between a producer and a consumer.
  // o: size (0 to 4: how high the heap is), crate (true: a crate with a limit), apples (0 to 8 in the crate), lost (0 to 3 apples on the floor next to it), sign, highlight, enter, dim.
  // (x, y) is the top of a low heap; floor at y + 26. Outline G.appleHeap(x, y).
  function AppleHeap(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', i, j, c, C = ['#e5534b', '#d8433c', '#9fc65a', '#ef7b62'], k = 0;
    if (o.highlight) s += ring(x, F, 34, 26);
    if (o.crate) {
      s += prism(x, F - 20, 28, 16, 20, WOOD, { sw: 1.5, sdy: 3 });
      s += '<path d="' + poly([Q(x, F - 20, -25, -13), Q(x, F - 20, -25, 13), Q(x, F - 20, 25, 13), Q(x, F - 20, 25, -13)]) + '" fill="#8a5a34" stroke="' + INK + '" stroke-width="1.2"/>';
      for (i = 0; i < Math.min(8, o.apples || 0); i++) { c = Q(x, F - 20, -18 + (i % 4) * 12, i < 4 ? 6 : -6); s += apple(c[0], c[1] - 1, C[i % 4], 5); }
      s += '<g transform="' + onLeft(x, F - 20, 16) + '">' + (o.sign ? '<rect x="-17" y="2.4" width="34" height="15" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 14.4, o.sign, 13, { weight: 800, max: 30 }) : '<path d="M-26,7 H26 M-26,13.4 H26" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1.1"' + NS + '/>') + '</g>';
    } else {
      var R = [0, 2, 3, 5, 6][Math.min(4, o.size || 0)], rows = [0, 2, 3, 5, 7][Math.min(4, o.size || 0)];
      for (j = 0; j < rows; j++) for (i = 0; i <= R + 1 - j; i++) { k++; s += apple(x + (i - (R + 1 - j) / 2) * 10.4, F - 2 - j * 8 + ((i + j) % 2) * 2.4, j === 0 && (o.size || 0) > 2 ? '#9a6a44' : C[(i * 3 + j) % 4], 6); }
    }
    for (i = 0; i < Math.min(3, o.lost || 0); i++) s += apple(x + [30, 40, 22][i], F + [4, 14, 16][i], '#9a6a44', 5);
    return wrapG('ido-appleheap', s, o);
  }
  G.appleHeap = function (x, y) { return { x: x, y: y, a: 36, t: 26, hu: 26, hv: 18 }; };
  // end AppleHeap

  // begin AppleTree
  // AppleTree: an apple tree. It shows the place of a story (an orchard).
  // o: highlight, enter, dim. (x, y) is the top of the leaves; floor at y + 74. Outline G.appleTree(x, y).
  function AppleTree(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 74, s = '';
    if (o.highlight) s += ring(x, F, 26, 26);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="30" ry="12" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>';
    s += '<path d="M' + P([x - 5, F]) + ' Q' + P([x - 2, F - 16]) + ' ' + P([x - 5, F - 32]) + ' H' + n(x + 6) + ' Q' + P([x + 3, F - 16]) + ' ' + P([x + 7, F]) + ' Q' + P([x + 1, F + 4]) + ' ' + P([x - 5, F]) + ' Z" fill="#a8703f" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 22, F - 26]) + ' q-14,-4 -9,-17 q-5,-14 10,-17 q6,-15 21,-13 q16,-3 21,12 q14,5 8,18 q4,14 -11,17 q-19,9 -40,0 Z" fill="#8fcf8a" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([x - 22, F - 26]) + ' q20,9 40,0 q15,-3 11,-17 q-8,11 -24,10 q-18,2 -27,7 Z" fill="#5fae72" opacity=".8"/>';
    [[-18, -46], [-4, -58], [10, -44], [20, -54], [-9, -36], [5, -33], [23, -38]].forEach(function (q) { s += apple(x + q[0], F + q[1], 0, 4); });
    return wrapG('ido-appletree', s, o);
  }
  G.appleTree = function (x, y) { return { x: x, y: y, a: 32, t: 74, hu: 18, hv: 18 }; };
  // end AppleTree

  // begin ApplePacker
  // ApplePacker: a person behind a table with a box for apples. In this course: a slow consumer (a subscriber).
  // o: apples (0 to 6 in the box), card (a text of 2 characters at most: the number of apples that the person asks for), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 28. Outline G.applePacker(x, y).
  function ApplePacker(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 26, hv = 15, s = '', c = Q(x, y + 28, 0, hv + 8), i, b;
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'pink', skin: o.skin || 'light', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 24, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 4, PAPER, { sdy: 4, sw: 1.5 });
    b = Q(x, y, 9, 0); s += prism(b[0], b[1] - 8, 13, 10, 8, WOOD, { shadow: false, sw: 1.3 }) + '<path d="' + poly([Q(b[0], b[1] - 8, -11, -8), Q(b[0], b[1] - 8, -11, 8), Q(b[0], b[1] - 8, 11, 8), Q(b[0], b[1] - 8, 11, -8)]) + '" fill="#8a5a34" stroke="' + INK + '" stroke-width="1"/>';
    for (i = 0; i < Math.min(6, o.apples || 0); i++) { c = Q(b[0], b[1] - 8, -7 + (i % 3) * 7, i < 3 ? 3.6 : -3.6); s += apple(c[0], c[1] - 1, 0, 3.8); }
    if (o.card != null && o.card !== '') { c = Q(x, y, -16, -4); s += '<g transform="' + onLeft(c[0], c[1] - 18, 0) + '"><rect x="-9" y="0" width="18" height="18" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>' + txt(0, 14, o.card, 14, { weight: 800, max: 15 }) + '</g>'; }
    return wrapG('ido-applepacker', s, o);
  }
  G.applePacker = function (x, y) { return { x: x, y: y, a: 42, t: 28, hu: 28, hv: 17 }; };
  // end ApplePacker

  // begin TailorTable
  // TailorTable: a person behind a table with a sewing machine. In this course: the source of a Reactor chain, which does the work.
  // o: work (true: cloth goes through the machine), shirt, skin, hair, bun, glasses, face, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.tailorTable(x, y).
  function TailorTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 16, s = '', c = Q(x, y + 26, 0, hv + 8), M = { top: '#57506a', side: '#2f2a3d' };
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, { top: '#f3ddb5', side: '#d0a76a' }, { sdy: 4, sw: 1.5 });
    if (o.work) s += '<path d="' + poly([Q(x, y, -27, -13), Q(x, y, -27, 3), Q(x, y, 12, 3), Q(x, y, 12, -13)]) + '" fill="#3d4666" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P(Q(x, y, -22, -5)) + ' L' + P(Q(x, y, 8, -5)) + '" stroke="#ffd45e" stroke-width="1.4" stroke-dasharray="3 2.4"/>';
    c = Q(x, y, 2, -2); s += prism(c[0], c[1] - 3, 17, 6, 3, M, { shadow: false, sw: 1.2 });
    var e = Q(x, y - 3, 14, -2), f = Q(x, y - 3, -9, -2);
    s += prism(e[0], e[1] - 19, 4.6, 4.6, 19, M, { shadow: false, sw: 1.2 }) + prism(f[0], f[1] - 17, 3.4, 3.6, 8, M, { shadow: false, sw: 1.1 });
    c = Q(x, y - 25, 3, -2); s += prism(c[0], c[1], 16, 4.4, 8, M, { shadow: false, sw: 1.2 });
    s += '<path d="M' + P([f[0], f[1] - 9]) + ' v8" stroke="#cdd5df" stroke-width="1.8"/>';
    c = Q(x, y - 16, 20, -2); s += '<ellipse cx="' + n(c[0] + 2) + '" cy="' + n(c[1]) + '" rx="4.6" ry="6.6" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-tailortable', s, o);
  }
  G.tailorTable = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 31, hv: 18 }; };
  // end TailorTable

  // begin SuitStand
  // SuitStand: a black suit on a stand. In this course: the value that a chain gives.
  // o: suits (0, 1 or 2), gold (true: gold buttons), highlight, enter, dim. (x, y) is the outline top; floor at y + 58. Outline G.suitStand(x, y).
  function SuitStand(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, s = '', m = o.suits == null ? 1 : o.suits;
    if (o.highlight) s += ring(x, F, 28, 22);
    function one(a, b, on) {
      var r = '<ellipse cx="' + n(a) + '" cy="' + n(b) + '" rx="12" ry="5.4" fill="' + SHADOW + '" opacity=".2" filter="url(#ido-blur-md)"/>' + cyl(a, b - 3, 10, 3, WOOD, { sw: 1.2 });
      r += '<path d="M' + P([a, b - 3]) + ' V' + n(b - 50) + '" stroke="#b98b55" stroke-width="3.6" stroke-linecap="round"/><circle cx="' + n(a) + '" cy="' + n(b - 53) + '" r="4" fill="#d0a76a" stroke="' + INK + '" stroke-width="1.3"/>';
      if (!on) return r + '<path d="M' + P([a - 11, b - 40]) + ' Q' + P([a, b - 52]) + ' ' + P([a + 11, b - 40]) + '" fill="none" stroke="#b98b55" stroke-width="3.6" stroke-linecap="round"/>';
      r += '<path d="M' + P([a - 5, b - 48]) + ' L' + P([a - 14, b - 43]) + ' L' + P([a - 17, b - 19]) + ' l5,1 L' + P([a - 10.6, b - 33]) + ' L' + P([a - 12, b - 11]) + ' Q' + P([a, b - 6]) + ' ' + P([a + 12, b - 11]) + ' L' + P([a + 10.6, b - 33]) + ' L' + P([a + 12, b - 18]) + ' l5,-1 L' + P([a + 14, b - 43]) + ' L' + P([a + 5, b - 48]) + ' Z" fill="#343b57" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      r += '<path d="M' + P([a - 5, b - 48]) + ' L' + P([a, b - 31]) + ' L' + P([a + 5, b - 48]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([a - 3.4, b - 44]) + ' l6.8,4 v-4 l-6.8,4 Z" fill="#b84a40" stroke="' + INK + '" stroke-width=".8"/><path d="M' + P([a, b - 31]) + ' V' + n(b - 8.6) + '" stroke="#8b93b5" stroke-width="1.2"/>';
      [0, 6, 12].forEach(function (k) { r += '<circle cx="' + n(a + 3) + '" cy="' + n(b - 27 + k) + '" r="' + (o.gold ? 1.9 : 1.2) + '" fill="' + (o.gold ? '#ffd45e' : '#8b93b5') + '"' + (o.gold ? ' stroke="' + INK + '" stroke-width=".7"' : '') + '/>'; });
      return r;
    }
    s += m > 1 ? one(x - 19, F - 4, 1) + one(x + 19, F + 2, 1) : one(x, F, m);
    return wrapG('ido-suitstand', s, o);
  }
  G.suitStand = function (x, y) { return { x: x, y: y, a: 26, t: 58, hu: 16, hv: 14 }; };
  // end SuitStand

  // begin ClothShelf
  // ClothShelf: rolls of cloth on a low shelf. In this course: the data that the source needs (a supplier, a stock).
  // o: rolls (0 to 5), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 30. Outline G.clothShelf(x, y).
  function ClothShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 26, hv = 15, s = '', i, m = o.rolls == null ? 5 : o.rolls, C = ['#343b57', '#b84a40', '#5fae72', '#6f93cf', '#e0a526'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += prism(x, y + 12, hu, hv, 18, WOOD, { sdy: 4, sw: 1.5 });
    function roll(u, z, c) { var a = Q(x, y + 12 - z, u, 13), b = Q(x, y + 12 - z, u, -15); return '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-width="12.6" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(b) + '" stroke="' + c + '" stroke-width="10" stroke-linecap="round"/><ellipse cx="' + n(b[0] - 1) + '" cy="' + n(b[1] + .4) + '" rx="4.4" ry="4.8" fill="#f6e6c8" stroke="' + INK + '" stroke-width="1.1"/><circle cx="' + n(b[0] - 1) + '" cy="' + n(b[1] + .4) + '" r="1.5" fill="' + c + '"/>'; }
    for (i = 0; i < m; i++) s += i < 3 ? roll(-16 + i * 15, 6, C[i]) : roll(-8 + (i - 3) * 15, 16, C[i]);
    return wrapG('ido-clothshelf', s, o);
  }
  G.clothShelf = function (x, y) { return { x: x, y: y, a: 36, t: 30, hu: 26, hv: 15 }; };
  // end ClothShelf

  // begin OrderPaper
  // OrderPaper: an order form on a stand. In this course: a Mono or a Flux, which is only a plan before somebody subscribes.
  // o: lines (0 to 4 wishes), signed (true), gold (true: a yellow line, the new wish), copy (true: a second form stands behind it), highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge; floor at y + 60. Outline G.orderPaper(x, y).
  function OrderPaper(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, m = o.lines == null ? 2 : o.lines, b;
    if (o.highlight) s += ring(x, y + 60, 30, 16);
    s += prism(x, y + 57, 18, 8, 3, 'slab', { sdy: 3, sw: 1.2 });
    if (o.copy) { b = Q(x, y - 5, 9, 9); s += prism(b[0], b[1], 21, 1.4, 50, { top: '#fff', side: '#ffe9a8' }, { shadow: false, sw: 1.2 }); }
    s += prism(x, y, 22, 2, 57, { top: '#e9c893', side: '#c79a57' }, { shadow: false, sw: 1.4 });
    g = '<rect x="-18" y="5" width="36" height="47" rx="1.4" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    for (i = 0; i < m; i++) g += '<circle cx="-12.4" cy="' + (12 + i * 7) + '" r="1.9" fill="#5b92dc"/><path d="M-7.6,' + (12 + i * 7) + ' h' + [19, 15, 20, 13][i % 4] + '" stroke="' + (o.gold && i === m - 1 ? '#e0a526' : INK) + '" stroke-opacity="' + (o.gold && i === m - 1 ? 1 : .6) + '" stroke-width="' + (o.gold && i === m - 1 ? 3 : 1.8) + '"' + NS + '/>';
    g += '<path d="M-13,47 H13" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1" stroke-dasharray="2 1.6"' + NS + '/>';
    if (o.signed) g += '<path d="M-11,45 q4,-9 5,-2 t5,-1 q3,-6 4,0 t8,-2" fill="none" stroke="#2f6fd0" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 2) + '">' + g + '</g>';
    return wrapG('ido-orderpaper', s, o);
  }
  G.orderPaper = function (x, y) { return { x: x, y: y, a: 24, t: 60, hu: 22, hv: 8 }; };
  // end OrderPaper

  // begin PhotoPile
  // PhotoPile: photographs on a small table. In this course: the items of a stream before the work.
  // o: photos (0 to 5), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.photoPile(x, y).
  function PhotoPile(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, m = o.photos == null ? 5 : o.photos, C = ['#a9c9ea', '#f4b183', '#bfe3b4', '#d9c8f2', '#ffd45e'], V = [[-2, 2], [3, -2], [-4, -3], [4, 3], [0, 0]];
    if (o.highlight) s += ring(x, y + 26, 30, 26);
    [[-18, 13], [-18, -13], [18, 13], [18, -13]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 22, 17, 4, WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { var u = V[i][0], v = V[i][1], z = y - i * 3; s += prism(Q(x, z, u, v)[0], Q(x, z, u, v)[1] - 2, 14, 10, 2, { top: '#fff', side: '#dfe5ee' }, { shadow: false, sw: 1.1 }); s += '<path d="' + poly([Q(x, z - 2, u - 11, v - 7), Q(x, z - 2, u - 11, v + 7), Q(x, z - 2, u + 11, v + 7), Q(x, z - 2, u + 11, v - 7)]) + '" fill="' + C[i] + '" stroke="' + INK + '" stroke-width=".9"/>'; }
    if (m) { var c = Q(x, y - m * 3 + 1, V[m - 1][0], V[m - 1][1]); s += '<circle cx="' + n(c[0] - 4) + '" cy="' + n(c[1] - 1) + '" r="2.4" fill="#fff" stroke="' + INK + '" stroke-width=".9"/><circle cx="' + n(c[0] + 3) + '" cy="' + n(c[1] + .6) + '" r="2.4" fill="#343b57" stroke="' + INK + '" stroke-width=".9"/>'; }
    return wrapG('ido-photopile', s, o);
  }
  G.photoPile = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 22, hv: 17 }; };
  // end PhotoPile

  // begin PrintRow
  // PrintRow: four print machines, two by two. In this course: the inner publishers of flatMap that run at the same time.
  // o: busy (0 to 4 machines that print), dark (true: no light, the machines stopped), highlight, enter, dim.
  // (x, y) is the middle, 30 px over the floor. Outline G.printRow(x, y).
  function PrintRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', m = o.busy || 0;
    if (o.highlight) s += ring(x, F, 44, 37);
    s += '<path d="' + poly([Q(x, F, -40, -33), Q(x, F, -40, 33), Q(x, F, 40, 33), Q(x, F, 40, -33)]) + '" fill="#dfe5ee" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [[-19, 17], [19, 17], [-19, -15], [19, -15]].forEach(function (q, i) {
      var c = Q(x, F, q[0], q[1]), on = i < m && !o.dark, B = o.dark ? { top: '#77738a', side: '#4a4754' } : { top: '#f4f1ec', side: '#c9ced6' }, e;
      s += prism(c[0], c[1] - 18, 13, 9, 18, B, { shadow: false, sw: 1.3 });
      e = Q(c[0], c[1] - 18, 0, 4); s += prism(e[0], e[1] - 5, 11, 3, 5, B, { shadow: false, sw: 1.1 });
      e = Q(c[0], c[1] - 18, 8, -5); s += '<circle cx="' + n(e[0]) + '" cy="' + n(e[1]) + '" r="2.4" fill="' + (o.dark ? '#2b2833' : on ? '#5fae72' : '#cdd5df') + '" stroke="' + INK + '" stroke-width=".9"/>';
      s += '<g transform="' + onLeft(c[0], c[1] - 18, 9) + '"><rect x="-9" y="5" width="18" height="4" fill="#2b2833"/></g>';
      if (on) { e = Q(c[0], c[1] - 10, 0, -9); var f = Q(c[0], c[1] - 5, 0, -18); s += '<path d="' + poly([[e[0] - 6, e[1] - 3], [e[0] + 6, e[1] + 3], [f[0] + 6, f[1] + 3], [f[0] - 6, f[1] - 3]]) + '" fill="' + ['#a9c9ea', '#f4b183', '#bfe3b4', '#d9c8f2'][i] + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>'; }
    });
    return wrapG('ido-printrow', '<g transform="translate(' + P([x, F]) + ') scale(.76) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.printRow = function (x, y) { return { x: x, y: y - 6, a: 48, t: 36, hu: 29, hv: 25 }; };
  // end PrintRow

  // begin PhotoAlbum
  // PhotoAlbum: an open album that stands, with three places for pictures. In this course: the output of a stream, where the order counts.
  // o: pages (a list of up to 3 short texts, '' is an empty place), tickets (true: paper tickets and no pictures), cover (one text: only the cover is there), highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge; floor at y + 46. Outline G.photoAlbum(x, y).
  function PhotoAlbum(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, p = o.pages || ['', '', ''], C = { '1': '#a9c9ea', '2': '#bfe3b4', '3': '#f4b183' }, one = o.cover != null, W = one ? 22 : 42;
    if (o.highlight) s += ring(x, y + 46, W + 7, 16);
    s += prism(x, y + 42, W - 8, 9, 4, WOOD, { sdy: 3, sw: 1.2 }) + prism(x, y, W, 3, 42, { top: '#c98aa0', side: '#8f4a63' }, { shadow: false, sw: 1.5 });
    if (one) g = '<rect x="-16" y="6" width="32" height="30" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><rect x="-13.4" y="8.6" width="26.8" height="24.8" fill="#ffe9a8"/>' + txt(0, 25.6, o.cover, 13, { weight: 800, max: 25 });
    else {
      g = '<rect x="-39" y="4" width="78" height="34" rx="1.4" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      for (i = 0; i < 3; i++) { var cx = -25.6 + i * 25.6, t = p[i]; g += '<rect x="' + n(cx - 10.6) + '" y="8" width="21.2" height="26" fill="' + (t ? (o.tickets ? '#fff' : C[t] || '#d9c8f2') : 'none') + '" stroke="' + INK + '" stroke-opacity="' + (t ? 1 : .4) + '" stroke-width="1.1"' + (t ? '' : ' stroke-dasharray="3 2"') + NS + '/>'; if (t) g += o.tickets ? '<path d="M' + n(cx - 6) + ',15 h12 M' + n(cx - 6) + ',21 h9 M' + n(cx - 6) + ',27 h11" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.5"' + NS + '/>' : txt(cx, 26.4, t, 15, { weight: 800, max: 18 }); }
    }
    s += '<g transform="' + onLeft(x, y, 3) + '">' + g + '</g>';
    return wrapG('ido-photoalbum', s, o);
  }
  G.photoAlbum = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 34, hv: 9 }; };
  // end PhotoAlbum

  // begin GoodsShelf
  // GoodsShelf: a stand with one kind of goods and a sign. In this course: one source of a combined stream.
  // o: goods ('honey' | 'tea' | 'card'), items (0 to 4), sign (a text of 5 characters at most), broken (true: the first item is broken), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre of the lower step; floor at y + 26. Outline G.goodsShelf(x, y).
  function GoodsShelf(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, c, m = Math.min(4, o.items == null ? 4 : o.items), hu = 32, hv = 13, k = o.goods || 'honey', B = { honey: { top: '#ffe9a8', side: '#e0a526' }, tea: { top: '#cfe6da', side: '#5fae72' }, card: { top: '#e3d6f5', side: '#a58bd0' } }[k];
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, B, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-23" y="5" width="46" height="16" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 17.4, o.sign || k, 13, { weight: 800, max: 42 }) + '</g>';
    for (i = 0; i < m; i++) {
      c = Q(x, y, -23 + i * 15.4, 0);
      if (k === 'honey') s += (o.broken && i === m - 1) ? '<path d="M' + P([c[0] - 8, c[1]]) + ' q8,5 16,0 q-3,-6 -8,-3 q-6,-3 -8,3 Z" fill="#f2b63c" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([c[0] - 5, c[1] - 2]) + ' l2,-6 l3,4 l3,-6 l2,7" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'
        : cyl(c[0], c[1] - 12, 6.4, 12, { top: '#f2b63c', side: '#c98718', round: '#eaa52d' }, { sw: 1.2 }) + cyl(c[0], c[1] - 15, 5.6, 3.4, { top: '#fff', side: '#c9ced6', round: '#e6e9ef' }, { sw: 1.1 });
      else if (k === 'tea') s += prism(c[0], c[1] - 16, 5.4, 5, 16, { top: '#7cc49a', side: '#3f8f68' }, { shadow: false, sw: 1.2 }) + '<circle cx="' + n(c[0] - 2.6) + '" cy="' + n(c[1] - 5.4) + '" r="2" fill="#fff"/>';
      else s += '<g transform="' + onLeft(c[0], c[1] - 16, 0) + '"><rect x="-6" y="0" width="12" height="16" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M0,11 q-5,-4 -2.6,-6.4 q2,-1.4 2.6,.8 q.6,-2.2 2.6,-.8 q2.4,2.4 -2.6,6.4 Z" fill="#e5534b"/></g>';
    }
    return wrapG('ido-goodsshelf', s, o);
  }
  G.goodsShelf = function (x, y) { return { x: x, y: y, a: 38, t: 26, hu: 32, hv: 13 }; };
  // end GoodsShelf

  // begin GiftTable
  // GiftTable: a person behind a table with a gift basket. In this course: the operator that combines sources (zip, merge, concat, combineLatest).
  // o: honey, tea, card, ribbon (true: it is in the basket), empty (true: the basket is gone), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.giftTable(x, y).
  function GiftTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 16, s = '', c = Q(x, y + 26, 0, hv + 8), b;
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, PAPER, { sdy: 4, sw: 1.5 });
    if (!o.empty) {
      b = [x, y + 1];
      s += '<path d="M' + P([b[0] - 15, b[1] - 12]) + ' Q' + P([b[0], b[1] - 44]) + ' ' + P([b[0] + 15, b[1] - 12]) + '" fill="none" stroke="' + INK + '" stroke-width="4.6"/><path d="M' + P([b[0] - 15, b[1] - 12]) + ' Q' + P([b[0], b[1] - 44]) + ' ' + P([b[0] + 15, b[1] - 12]) + '" fill="none" stroke="#c79a57" stroke-width="2.4"/>';
      s += '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 12) + '" rx="17" ry="7" fill="#8a5a34" stroke="' + INK + '" stroke-width="1.3"/>';
      if (o.tea) s += prism(b[0] + 6, b[1] - 24, 5, 4.6, 15, { top: '#7cc49a', side: '#3f8f68' }, { shadow: false, sw: 1.2 });
      if (o.honey) s += cyl(b[0] - 7, b[1] - 21, 5.8, 12, { top: '#f2b63c', side: '#c98718', round: '#eaa52d' }, { sw: 1.2 }) + cyl(b[0] - 7, b[1] - 24, 5, 3.2, { top: '#fff', side: '#c9ced6', round: '#e6e9ef' }, { sw: 1 });
      s += '<path d="M' + P([b[0] - 17, b[1] - 12]) + ' Q' + P([b[0], b[1] - 1]) + ' ' + P([b[0] + 17, b[1] - 12]) + ' L' + P([b[0] + 12, b[1] + 3]) + ' Q' + P([b[0], b[1] + 10]) + ' ' + P([b[0] - 12, b[1] + 3]) + ' Z" fill="#e0b070" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([b[0] - 14, b[1] - 5]) + ' Q' + P([b[0], b[1] + 5]) + ' ' + P([b[0] + 14, b[1] - 5]) + '" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.2"/>';
      if (o.card) s += '<path d="M' + P([b[0] + 2, b[1] - 8]) + ' l12,-4 l2,11 l-12,4 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><circle cx="' + n(b[0] + 9) + '" cy="' + n(b[1] - 3) + '" r="2.4" fill="#e5534b"/>';
      if (o.ribbon) s += '<path d="M' + P([b[0], b[1] - 29]) + ' q-10,-9 -10,0 q2,5 10,0 q10,-9 10,0 q-2,5 -10,0 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    }
    return wrapG('ido-gifttable', s, o);
  }
  G.giftTable = function (x, y) { return { x: x, y: y, a: 43, t: 26, hu: 29, hv: 18 }; };
  // end GiftTable

  // begin PrintPress
  // PrintPress: a newspaper press with a paper roll at its back and papers at its front. In this course: the work of a stream that can stop with an error.
  // o: roll (default true: there is paper), run (true: papers come out), stop (true: a torn sheet and a red lamp), highlight, enter, dim.
  // It is long along U. (x, y) is the top-face centre; floor at y + 40. Outline G.printPress(x, y).
  function PrintPress(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, B = { top: '#9db4c9', side: '#4a6079' }, roll = o.roll !== false;
    if (o.highlight) s += ring(x, F, 46, 22);
    if (roll) { c = Q(x, F - 14, -30, 0); s += cyl(c[0], c[1], 13, 14, { top: '#fff', side: '#c9ced6', round: '#f4f1ec' }, { sw: 1.4 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="4" ry="2" fill="#8a5a34" stroke="' + INK + '" stroke-width="1"/>'; }
    else { c = Q(x, F - 3, -30, 0); s += cyl(c[0], c[1], 9, 3, { top: '#c9ced6', side: '#8e94a1', round: '#b3b9c4' }, { sw: 1.3 }) + cyl(c[0], c[1] - 12, 2.2, 12, { top: '#b98b55', side: '#8a5a34', round: '#a5713f' }, { sw: 1.1 }); }
    c = Q(x, F, 3, 0); s += prism(c[0], c[1] - 40, 18, 14, 40, B, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(c[0], c[1] - 40, 14) + '"><circle cx="-7" cy="13" r="6.4" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="7" cy="13" r="6.4" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-7" cy="13" r="1.8" fill="' + INK + '"/><circle cx="7" cy="13" r="1.8" fill="' + INK + '"/><rect x="-12" y="25" width="24" height="5" fill="#343b57"/></g>';
    s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 44) + '" r="4" fill="' + (o.stop ? '#e5534b' : o.run ? '#5fae72' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1.2"/>';
    c = Q(x, F, 30, 0); s += prism(c[0], c[1] - 8, 11, 10, 8, WOOD, { shadow: false, sw: 1.3 });
    if (o.stop) s += '<path d="M' + P([c[0] - 13, c[1] - 12]) + ' l8,-6 l4,4 l5,-6 l3,6 l7,1 l-9,8 l-6,-2 l-4,3 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    else if (o.run) for (var i = 0; i < 3; i++) { s += prism(c[0], c[1] - 11 - i * 3, 9, 8, 3, { top: '#fffaf0', side: '#d8cdb8' }, { shadow: false, sw: 1 }); if (i === 2) s += '<g transform="' + onTop(c[0], c[1] - 17) + '"><path d="M-6,-5 h12 M-6,0 h7 M-6,4 h7 M3.6,0 h3 v4 h-3 z" stroke="' + INK + '" stroke-width="1.4" fill="none"' + NS + '/></g>'; }
    return wrapG('ido-printpress', s, o);
  }
  G.printPress = function (x, y) { return { x: x, y: y, a: 52, t: 40, hu: 30, hv: 14 }; };
  // end PrintPress

  // begin PaperStore
  // PaperStore: the store of a paper mill, with paper rolls behind an open gate. In this course: a service on a different computer that can fail or stay silent.
  // o: rolls (0 to 3), shut (true: the gate is down and it is dark), sign (a short text), highlight, enter, dim.
  // Its front is along U. (x, y) is the roof-base centre; floor at y + 44. Outline G.paperStore(x, y).
  function PaperStore(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, hu = 34, hv = 20, s = '', g, i, m = o.rolls == null ? 3 : o.rolls;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 44, { top: '#c98a6b', side: '#8f5640' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="-27" y="15" width="54" height="28" fill="' + (o.shut ? '#6b7280' : '#3a2f3b') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.shut) for (i = 0; i < 5; i++) g += '<path d="M-27,' + (20 + i * 5) + ' h54" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1"' + NS + '/>';
    else for (i = 0; i < m; i++) g += '<rect x="' + n(-24 + i * 16.6) + '" y="23" width="14.6" height="20" rx="1.5" fill="#f4f1ec" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><ellipse cx="' + n(-16.7 + i * 16.6) + '" cy="24" rx="7.3" ry="2.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    g += '<rect x="-21" y="1.6" width="42" height="11.6" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + txt(0, 11.6, o.sign || 'paper', 12, { weight: 800, max: 38 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-paperstore', s, o);
  }
  G.paperStore = function (x, y) { return { x: x, y: y, a: 46, t: 44, hu: 34, hv: 20 }; };
  // end PaperStore

  // begin DeskRow
  // DeskRow: three front desks with a calculator and a person each. In this course: the threads of the parallel scheduler.
  // o: phone (true: each person waits at a telephone, with a red lamp), highlight, enter, dim.
  // The desks stand along U. (x, y) is the top-face centre of the middle desk; floor at y + 22. Outline G.deskRow(x, y).
  function DeskRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', H = ['#2a211b', '#c98b45', '#8a4b2a'], S = ['deep', 'light', 'mid'], C = ['blue', 'yellow', 'green'];
    if (o.highlight) s += ring(x, F, 46, 24);
    [-30, 0, 30].forEach(function (u, i) {
      var c = Q(x, y, u, -3), p = Q(x, F, u, 17), e;
      s += '<g transform="translate(' + P([p[0], p[1]]) + ') scale(.8) translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: C[i], skin: S[i], hair: H[i], face: 'left', sad: o.phone, hold: 'none' }) + '</g>';
      s += prism(c[0], c[1], 12, 9, 22, WOOD, { sdy: 3, sw: 1.4 });
      if (o.phone) { s += prism(c[0], c[1] - 5, 6, 5, 5, { top: '#f0796d', side: '#b84a40' }, { shadow: false, sw: 1.1 }) + '<path d="M' + P([c[0] - 7, c[1] - 11]) + ' l14,7" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([c[0] - 7, c[1] - 11]) + ' l14,7" stroke="#f0796d" stroke-width="3.6" stroke-linecap="round"/>'; }
      else { s += prism(c[0], c[1] - 3, 6, 6, 3, { top: '#fff', side: '#c9ced6' }, { shadow: false, sw: 1.1 }) + '<g transform="' + onTop(c[0], c[1] - 3) + '"><rect x="-4" y="-4.4" width="8" height="3" fill="#5fae72"/><path d="M-3.4,1 h1.6 M-.8,1 h1.6 M1.8,1 h1.6 M-3.4,3.8 h1.6 M-.8,3.8 h1.6 M1.8,3.8 h1.6" stroke="' + INK + '" stroke-width="1.6"/></g>'; }
      e = Q(c[0], c[1], 0, 9); s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><circle cx="0" cy="11" r="3.6" fill="' + (o.phone ? '#e5534b' : '#5fae72') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    });
    return wrapG('ido-deskrow', '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.deskRow = function (x, y) { return { x: x, y: y, a: 46, t: 22, hu: 31, hv: 12 }; };
  // end DeskRow

  // begin PhoneRoom
  // PhoneRoom: a back room with four telephones on its walls and people who can wait there. In this course: the boundedElastic scheduler, for blocking calls.
  // o: calls (0 to 4 people on the telephone), light (true: they are pale, as virtual threads), highlight, enter, dim.
  // (x, y) is the middle, 34 px over the floor. Outline G.phoneRoom(x, y).
  function PhoneRoom(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 32, hv = 28, s = '', m = o.calls || 0, i;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += '<path d="' + poly([Q(x, F, -hu, -hv), Q(x, F, -hu, hv), Q(x, F, hu, hv), Q(x, F, hu, -hv)]) + '" fill="#f1e3cb" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    var A = Q(x, F, -hu, -hv), T = Q(x, F, -hu, hv), B = Q(x, F, hu, hv), K = 52;
    s += '<path d="' + poly([A, T, [T[0], T[1] - K], [A[0], A[1] - K]]) + '" fill="#b4d5c5" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="' + poly([T, B, [B[0], B[1] - K], [T[0], T[1] - K]]) + '" fill="#cfe6da" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    var ph = '<rect x="-6" y="10" width="12" height="17" rx="1.6" fill="#f0796d" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="0" cy="20" r="3" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-5,13 h10" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    [-14, 14].forEach(function (v) { var c = Q(x, F - K, -hu, v); s += '<g transform="' + onRight(c[0], c[1], 0) + '">' + ph + '</g>'; });
    [-14, 14].forEach(function (u) { var c = Q(x, F - K, u, hv); s += '<g transform="' + onLeft(c[0], c[1], 0) + '">' + ph + '</g>'; });
    var W = [[-18, 13, 'orange', 'mid', '#3b2a20'], [14, 13, 'purple', 'light', '#c98b45'], [-18, -14, 'green', 'deep', '#2a211b'], [14, -14, 'yellow', 'light', '#8d8790']];
    for (i = 0; i < m; i++) { var p = Q(x, F, W[i][0], W[i][1]); s += '<g opacity="' + (o.light ? .6 : 1) + '" transform="translate(' + P([p[0], p[1]]) + ') scale(.74) translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: W[i][2], skin: W[i][3], hair: W[i][4], face: i % 2 ? 'right' : 'left', hold: 'none' }) + '<path d="M' + P([p[0] + (i % 2 ? 8 : -8), p[1] - 62]) + ' q' + (i % 2 ? 5 : -5) + ',6 0,12" fill="none" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([p[0] + (i % 2 ? 8 : -8), p[1] - 62]) + ' q' + (i % 2 ? 5 : -5) + ',6 0,12" fill="none" stroke="#f0796d" stroke-width="3.6" stroke-linecap="round"/></g>'; }
    return wrapG('ido-phoneroom', '<g transform="translate(' + P([x, F]) + ') scale(.86) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.phoneRoom = function (x, y) { return { x: x, y: y - 11, a: 52, t: 45, hu: 26, hv: 22 }; };
  // end PhoneRoom

  // begin FishTable
  // FishTable: a person behind a table with ice and fish. In this course: a subscriber that has room for some items only.
  // o: fish (0 to 4), over (true: fish also lie on the floor), sad, shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 28. Outline G.fishTable(x, y).
  function FishTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 16, s = '', c = Q(x, y + 28, 0, hv + 8), i, m = o.fish == null ? 2 : o.fish, C = ['#7fb2d9', '#f0a38b', '#9ecbb0', '#b9a7d6'];
    function fish(px, py, col, k) { return '<g transform="translate(' + P([px, py]) + ') rotate(' + (k || 24) + ')"><path d="M-9,0 q6,-7 14,0 l5,-4 v8 l-5,-4 q-8,7 -14,0 Z" fill="' + col + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><circle cx="-5" cy="-.6" r="1.1" fill="' + INK + '"/></g>'; }
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', sad: o.sad, hold: 'none' });
    s += prism(x, y, hu, hv, 28, { top: '#e6f4fb', side: '#8fb8cf' }, { sdy: 4, sw: 1.5 });
    [[-26, 8], [-12, -10], [4, 11], [20, -8], [27, 9], [-2, -2], [12, 2], [-20, -4]].forEach(function (q) { var k = Q(x, y, q[0], q[1]); s += '<path d="M' + P([k[0] - 3, k[1]]) + ' l3,-3 l3,3 l-3,2 Z" fill="#fff" stroke="#8fb8cf" stroke-width=".9"/>'; });
    for (i = 0; i < Math.min(4, m); i++) { var q = [[-20, 2], [-6, 2], [8, 2], [22, 2]][i], k = Q(x, y, q[0], q[1]); s += fish(k[0], k[1] - 2, C[i], -28); }
    if (o.over) [[-24, -27], [2, -28], [24, -26]].forEach(function (q, j) { var k = Q(x, y + 28, q[0], q[1]); s += fish(k[0], k[1], C[j], j % 2 ? 26 : -20); });
    return wrapG('ido-fishtable', s, o);
  }
  G.fishTable = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 32, hv: 18 }; };
  // end FishTable

  // begin FishBoxes
  // FishBoxes: boxes of fish, two by two, in a cold store or in a yard. In this course: a source that waits for requests, or a buffer in memory.
  // o: boxes (0 to 12), cold (true: a blue floor with a low wall and snow), smell (true: it is warm), highlight, enter, dim.
  // (x, y) is the middle, 40 px over the floor. Outline G.fishBoxes(x, y).
  function FishBoxes(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 32, hv = 28, s = '', m = o.boxes == null ? 4 : o.boxes, i, a = Q(x, F, -hu, -hv), t = Q(x, F, -hu, hv), b = Q(x, F, hu, hv), r = Q(x, F, hu, -hv), K = 34;
    if (o.highlight) s += ring(x, F, hu + 7, hv + 7);
    s += '<path d="' + poly([a, t, b, r]) + '" fill="' + (o.cold ? '#dcecf8' : '#ecdfc6') + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    if (o.cold) {
      s += '<path d="' + poly([a, t, [t[0], t[1] - K], [a[0], a[1] - K]]) + '" fill="#9cc4de" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="' + poly([t, b, [b[0], b[1] - K], [t[0], t[1] - K]]) + '" fill="#bcdcf0" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      var w = Q(x, F - K, 14, hv); s += '<g transform="' + onLeft(w[0], w[1], 0) + '"><path d="M0,5 v14 M-6,8.5 l12,7 M6,8.5 l-12,7" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/></g>';
    }
    [[-14, 12], [14, 12], [-14, -12], [14, -12]].forEach(function (q, j) {
      var n4 = Math.floor(m / 4) + (j < m % 4 ? 1 : 0);
      for (i = 0; i < n4; i++) { var c = Q(x, F, q[0], q[1]); s += prism(c[0], c[1] - (i + 1) * 11, 12, 10, 11, { top: '#f2c48d', side: '#c98a4b' }, { shadow: false, sw: 1.3 }); if (i === n4 - 1) { var z = c[1] - (i + 1) * 11; s += '<path d="' + poly([Q(c[0], z, -9, -7), Q(c[0], z, -9, 7), Q(c[0], z, 9, 7), Q(c[0], z, 9, -7)]) + '" fill="#e6f4fb" stroke="' + INK + '" stroke-width="1"/><g transform="translate(' + P([c[0], z]) + ') rotate(24) scale(.9)"><path d="M-9,0 q6,-6 14,0 l5,-4 v8 l-5,-4 q-8,6 -14,0 Z" fill="' + ['#7fb2d9', '#f0a38b', '#9ecbb0', '#b9a7d6'][j] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/></g>'; } }
    });
    if (o.smell) [-20, 0, 20].forEach(function (d) { s += '<path d="M' + P([x + d, F - 46 - (d ? 0 : 8)]) + ' q5,-5 0,-10 q-5,-5 0,-10" fill="none" stroke="#7d9a4e" stroke-width="2.4" stroke-linecap="round"/>'; });
    return wrapG('ido-fishboxes', '<g transform="translate(' + P([x, F]) + ') scale(.86) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.fishBoxes = function (x, y) { return { x: x, y: y, a: 51, t: 38, hu: 26, hv: 23 }; };
  // end FishBoxes

  // begin StudioDesk
  // StudioDesk: a radio host with headphones at a desk with a microphone. In this course: a hot publisher or a sink.
  // o: air (true: the red lamp is on), noise (true: many voices at the same time), record (true: a record turns, the recorded show), sad, shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 28. Outline G.studioDesk(x, y).
  function StudioDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 16, s = '', c = Q(x, y + 28, 0, hv + 8), k, h = [c[0], c[1] - 55];
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'light', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', sad: o.sad, hold: 'none' });
    s += '<path d="M' + P([h[0] - 11, h[1] + 2]) + ' q0,-15 11,-15 q11,0 11,15" fill="none" stroke="' + INK + '" stroke-width="3.4"/><rect x="' + n(h[0] - 14.5) + '" y="' + n(h[1] - 1) + '" width="6" height="11" rx="2.6" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"/><rect x="' + n(h[0] + 8.5) + '" y="' + n(h[1] - 1) + '" width="6" height="11" rx="2.6" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"/>';
    s += prism(x, y, hu, hv, 28, { top: '#cdb6ea', side: '#7a5fa8' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-21" y="8" width="42" height="13" rx="2" fill="' + (o.air ? '#ffb3a8' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 18.6, 'on air', 12, { weight: 800, max: 38 }) + '</g>';
    k = Q(x, y, 18, 0); s += cyl(k[0], k[1] - 2.4, 10, 2.4, { top: '#343b57', side: '#1d2238', round: '#2a3050' }, { sw: 1.2 }) + '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1] - 2.4) + '" rx="3.6" ry="1.8" fill="' + (o.record ? '#f5b400' : '#8d8790') + '" stroke="' + INK + '" stroke-width="1"/>';
    k = Q(x, y, -10, 2); s += '<path d="M' + P(k) + ' v-12" stroke="' + INK + '" stroke-width="3"/><ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="5" ry="2.6" fill="#343b57" stroke="' + INK + '" stroke-width="1"/><rect x="' + n(k[0] - 4.4) + '" y="' + n(k[1] - 24) + '" width="8.8" height="14" rx="4.4" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([k[0] - 4, k[1] - 17]) + ' h8 M' + P([k[0] - 4, k[1] - 20]) + ' h8" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/>';
    if (o.noise) s += '<path d="M' + P([k[0] - 20, k[1] - 26]) + ' l5,6 l4,-9 l4,11 l5,-14 l4,12 l5,-8 l3,5" fill="none" stroke="#e5534b" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
    return wrapG('ido-studiodesk', s, o);
  }
  G.studioDesk = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 32, hv: 18 }; };
  // end StudioDesk

  // begin RadioSet
  // RadioSet: a radio on a small table. In this course: a subscriber of a hot publisher.
  // o: on (default true: sound comes out), noise (true: the sound is bad), mat ({top, side}), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.radioSet(x, y).
  function RadioSet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', on = o.on !== false, m = o.mat || { top: '#e0a06a', side: '#a9683a' };
    if (o.highlight) s += ring(x, y + 26, 32, 24);
    [[-18, 11], [-18, -11], [18, 11], [18, -11]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 23, 15, 4, WOOD, { sdy: 4, sw: 1.5 });
    var c = Q(x, y, 0, 2), a = Q(x, y - 24, 14, -2);
    s += '<path d="M' + P(a) + ' l9,-13" stroke="' + INK + '" stroke-width="2"/><circle cx="' + n(a[0] + 9) + '" cy="' + n(a[1] - 13) + '" r="2.2" fill="' + INK + '"/>';
    s += prism(c[0], c[1] - 24, 19, 7, 24, m, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(c[0], c[1] - 24, 7) + '"><circle cx="-8" cy="12" r="7.4" fill="#fff4dc" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-13,10 h10 M-14,13 h12 M-12,16 h8" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.1"' + NS + '/><rect x="3" y="5" width="12" height="5.6" rx="1" fill="' + (on ? '#ffd45e' : '#8d8790') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="5.6" cy="16.6" r="2.4" fill="' + INK + '"/><circle cx="12.6" cy="16.6" r="2.4" fill="' + INK + '"/></g>';
    if (on) { var w = [c[0] - 30, c[1] - 20]; s += o.noise ? '<path d="M' + P([w[0] + 4, w[1] - 12]) + ' l-6,4 l7,3 l-9,4 l8,3 l-6,5" fill="none" stroke="#e5534b" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>' : '<path d="M' + P([w[0] + 2, w[1] - 6]) + ' q-5,7 0,14 M' + P([w[0] - 5, w[1] - 10]) + ' q-8,11 0,22" fill="none" stroke="#3f8f68" stroke-width="2.4" stroke-linecap="round"/>'; }
    return wrapG('ido-radioset', s, o);
  }
  G.radioSet = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 24, hv: 16 }; };
  // end RadioSet

  // begin CableBoard
  // CableBoard: a board with four cables. In this course: the operators of a chain, and the checkpoint that names one of them.
  // o: tags (true: each cable has a name tag), bad (0 to 3: this cable is broken, with a spark), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 50. Outline G.cableBoard(x, y).
  function CableBoard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, C = ['#5d8fc7', '#5fae72', '#e0a526', '#a58bd0'], i;
    if (o.highlight) s += ring(x, y + 50, 39, 17);
    s += prism(x, y + 46, 28, 10, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y, 32, 4, 46, { top: '#e6e9ef', side: '#8e94a1' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-29" y="3" width="58" height="40" rx="1.6" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    for (i = 0; i < 4; i++) {
      var cx = -21 + i * 14, bad = o.bad === i;
      g += '<circle cx="' + cx + '" cy="8.4" r="2.6" fill="' + INK + '"/><circle cx="' + cx + '" cy="38" r="2.6" fill="' + INK + '"/>';
      g += bad ? '<path d="M' + cx + ',9 q5,6 0,11 M' + cx + ',29 q-4,4 0,9" fill="none" stroke="' + C[i] + '" stroke-width="3.4"' + NS + ' stroke-linecap="round"/><path d="M' + (cx - 5) + ',22 l4,-2 l1,4 l4,-3 l-1,5 l3,1" fill="none" stroke="#e5534b" stroke-width="2.2"' + NS + ' stroke-linejoin="round"/>' : '<path d="M' + cx + ',9 q5,14 0,29" fill="none" stroke="' + C[i] + '" stroke-width="3.4"' + NS + ' stroke-linecap="round"/>';
      if (o.tags) g += '<rect x="' + (cx - 5.6) + '" y="12" width="11.2" height="7" rx="1" fill="' + (bad ? '#ffd45e' : '#fff') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + (cx - 3.4) + ',15.5 h6.8" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    }
    s += '<g transform="' + onLeft(x, y, 4) + '">' + g + '</g>';
    return wrapG('ido-cableboard', s, o);
  }
  G.cableBoard = function (x, y) { return { x: x, y: y, a: 38, t: 50, hu: 28, hv: 9 }; };
  // end CableBoard

  // begin BoxHall
  // BoxHall: the floor of a warehouse with boxes in rows. In this course: the heap with its objects.
  // o: boxes (0 to 16), gaps (true: the boxes are wide, with white filler that is only empty space), small (true: thin lids, the boxes are smaller), full (true: a red border), highlight, enter, dim.
  // (x, y) is the middle, 40 px over the floor. Outline G.boxHall(x, y).
  function BoxHall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 36, hv = 32, s = '', m = o.boxes == null ? 8 : o.boxes, h = o.small ? 8 : 12, C = [{ top: '#f2c48d', side: '#c98a4b' }, { top: '#b9d6f3', side: '#5d8fc7' }, { top: '#cfe6b8', side: '#7fae5b' }, { top: '#f3c0cc', side: '#c98aa0' }], W = [];
    if (o.highlight) s += ring(x, F, hu + 7, hv + 7);
    s += '<path d="' + poly([Q(x, F, -hu, -hv), Q(x, F, -hu, hv), Q(x, F, hu, hv), Q(x, F, hu, -hv)]) + '" fill="' + (o.full ? '#f9d5d0' : '#e6e1d6') + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    [-11, 11].forEach(function (v) { var a = Q(x, F, -hu + 3, v - v), b = Q(x, F, hu - 3, 0); s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="#f5b400" stroke-width="1.6" stroke-dasharray="5 4"/>'; });
    [18, -18].forEach(function (v) { [-25, -8.4, 8.4, 25].forEach(function (u) { W.push([u, v]); }); });
    W.forEach(function (q, j) {
      var k = Math.floor(m / 8) + (j < m % 8 ? 1 : 0), c = Q(x, F, q[0], q[1]), i, w = o.gaps ? 8 : 6.6;
      for (i = 0; i < k; i++) { var z = c[1] - (i + 1) * h; s += prism(c[0], z, w, w + 1, h, C[(j + i) % 4], { shadow: false, sw: 1.2 }); s += '<g transform="' + onLeft(c[0], z, w + 1) + '"><rect x="-4" y="2" width="8" height="' + (o.small ? 3 : 5) + '" fill="#fff" stroke="' + INK + '" stroke-width=".9"' + NS + '/></g>'; if (o.gaps && i === k - 1) { var t = Q(c[0], z, 3.6, 0); s += '<path d="' + poly([Q(c[0], z, 1, -7), Q(c[0], z, 1, 7), Q(c[0], z, 6.4, 7), Q(c[0], z, 6.4, -7)]) + '" fill="#fff" stroke="' + INK + '" stroke-width=".9" stroke-dasharray="2.4 1.6"/>'; } }
    });
    return wrapG('ido-boxhall', '<g transform="translate(' + P([x, F]) + ') scale(.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.boxHall = function (x, y) { return { x: x, y: y + 6, a: 55, t: 32, hu: 29, hv: 26 }; };
  // end BoxHall

  // begin BigBox
  // BigBox: one open box, drawn large, with a label on its front and things in it. In this course: one object with its header, its fields and its gap.
  // o: label (12 | 8: the size of the label in bytes, or 0 for no label), goods (default true: the fields are in it), gap (true: white filler), tag (a short text on the label), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 44. Outline G.bigBox(x, y).
  function BigBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 19, H = 34, F = y + 44, T = F - H, s = '', c, l = o.label == null ? 12 : o.label, M = { top: '#f2c48d', side: '#c98a4b' };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, T, hu, hv, H, M, { sdy: 4, sw: 1.5 });
    s += '<path d="' + poly([Q(x, T, -hu + 3, -hv + 3), Q(x, T, -hu + 3, hv - 3), Q(x, T, hu - 3, hv - 3), Q(x, T, hu - 3, -hv + 3)]) + '" fill="#7a4e2b" stroke="' + INK + '" stroke-width="1.2"/>';
    if (o.goods !== false) {
      c = Q(x, T, -18, 0); s += prism(c[0], c[1] - 10, 7, 10, 12, { top: '#b9d6f3', side: '#5d8fc7' }, { shadow: false, sw: 1.2 });
      c = Q(x, T, -3, 4); s += cyl(c[0], c[1] - 12, 6.6, 14, { top: '#f3c0cc', side: '#c98aa0', round: '#e0a0b4' }, { sw: 1.2 });
      c = Q(x, T, 8, -2); s += prism(c[0], c[1] - 6, 5, 10, 8, { top: '#cfe6b8', side: '#7fae5b' }, { shadow: false, sw: 1.2 });
    }
    if (o.gap) { c = Q(x, T, 20, 0); s += prism(c[0], c[1] - 7, 6, 14, 9, { top: '#ffffff', side: '#dfe5ee' }, { shadow: false, sw: 1.2 }); }
    s += '<path d="' + poly([Q(x, T, -hu, hv), [Q(x, T, -hu, hv)[0] + 5, Q(x, T, -hu, hv)[1] - 13], [Q(x, T, hu, hv)[0] + 5, Q(x, T, hu, hv)[1] - 13], Q(x, T, hu, hv)]) + '" fill="#e0b070" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round" opacity="0"/>';
    if (l) { var w = l >= 12 ? 40 : 26; s += '<g transform="' + onLeft(x, T, hv) + '"><rect x="' + (-hu + 3) + '" y="8" width="' + w + '" height="18" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(-hu + 3 + w / 2, 21.6, o.tag || l, 13, { weight: 800, max: w - 4 }) + '</g>'; }
    return wrapG('ido-bigbox', s, o);
  }
  G.bigBox = function (x, y) { return { x: x, y: y, a: 46, t: 44, hu: 30, hv: 19 }; };
  // end BigBox

  // begin PlanRoom
  // PlanRoom: a cabinet with paper plans in rolls. In this course: metaspace, with the description of each class.
  // o: plans (0 to 8), highlight, enter, dim. Its front is along U.
  // (x, y) is the top-face centre; floor at y + 46. Outline G.planRoom(x, y).
  function PlanRoom(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 24, hv = 13, s = '', m = o.plans == null ? 6 : o.plans, g = '', i;
    if (o.highlight) s += ring(x, y + 46, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 46, { top: '#cfe6da', side: '#5c9a80' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="-21" y="5" width="42" height="36" fill="#2f4a40" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (i = 0; i < 8; i++) { var cx = -15.4 + (i % 4) * 10.3, cy = 14 + Math.floor(i / 4) * 17; if (i < m) g += '<circle cx="' + n(cx) + '" cy="' + cy + '" r="4.6" fill="#b9d6f3" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="' + n(cx) + '" cy="' + cy + '" r="1.8" fill="#fff" stroke="' + INK + '" stroke-width=".8"/>'; }
    g += '<path d="M-21,22.6 h42" stroke="#5c9a80" stroke-width="2.6"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    var c = Q(x, y, 0, 0); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-14" y="-8" width="28" height="16" fill="#b9d6f3" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-9,-4 h8 v8 h-8 z M3,-4 h7 M3,0 h7 M3,4 h5" fill="none" stroke="#fff" stroke-width="1.6"' + NS + '/></g>';
    return wrapG('ido-planroom', s, o);
  }
  G.planRoom = function (x, y) { return { x: x, y: y, a: 37, t: 46, hu: 24, hv: 13 }; };
  // end PlanRoom

  // begin VineRow
  // VineRow: a row of vines with grapes. In this course: a thread pool of work, the code that makes new objects.
  // o: grapes (0 to 6), highlight, enter, dim. The row is along U. (x, y) is the top middle; floor at y + 46. Outline G.vineRow(x, y).
  function VineRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = o.grapes == null ? 6 : o.grapes, i;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + INK + "\" stroke-width=\".8\"/>"; }); return t; }
    if (o.highlight) s += ring(x, F, 44, 17);
    s += '<path d="' + poly([Q(x, F, -38, -10), Q(x, F, -38, 10), Q(x, F, 38, 10), Q(x, F, 38, -10)]) + '" fill="#d9c29a" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [-28, 0, 28].forEach(function (u) { var c = Q(x, F, u, 0); s += '<path d="M' + P(c) + ' q-3,-12 1,-30" fill="none" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M' + P(c) + ' q-3,-12 1,-30" fill="none" stroke="#8a5a34" stroke-width="4" stroke-linecap="round"/>'; });
    var a = Q(x, F - 34, -36, 0), b = Q(x, F - 34, 36, 0);
    for (i = 0; i < 7; i++) { var f = i / 6, cx = a[0] + (b[0] - a[0]) * f, cy = a[1] + (b[1] - a[1]) * f; s += '<circle cx="' + n(cx) + '" cy="' + n(cy - (i % 2) * 4) + '" r="11" fill="' + (i % 2 ? '#8fc07a' : '#79ad63') + '" stroke="' + INK + '" stroke-width="1.3"/>'; }
    for (i = 0; i < m; i++) { var g = (i + .5) / 6; s += grape(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g + 3, '#7d5bb5', 1); }
    return wrapG('ido-vinerow', s, o);
  }
  G.vineRow = function (x, y) { return { x: x, y: y, a: 46, t: 46, hu: 36, hv: 10 }; };
  // end VineRow

  // begin PickerTeam
  // PickerTeam: three people who pick grapes. In this course: threads that make new objects, each with its own buffer (TLAB).
  // o: baskets (true: each person has a basket), fill (0 to 3: grapes in the baskets), sad, highlight, enter, dim.
  // (x, y) is the chest of the middle person; floor at y + 40. Outline G.pickerTeam(x, y).
  function PickerTeam(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', W = [[0, 19, 'blue', 'deep', '#2a211b', 'left'], [-21, -7, 'orange', 'light', '#8a4b2a', 'left'], [21, -7, 'green', 'mid', '#c98b45', 'right']], m = o.fill || 0;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + INK + "\" stroke-width=\".8\"/>"; }); return t; }
    if (o.highlight) s += ring(x, F, 37, 32);
    W.forEach(function (w) {
      var p = Q(x, F, w[0], w[1]);
      s += '<g transform="translate(' + P([p[0], p[1]]) + ') scale(.82) translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: w[2], skin: w[3], hair: w[4], face: w[5], sad: o.sad, hold: 'none' }) + '</g>';
      if (o.baskets) { var b = [p[0] - 1, p[1] - 17]; s += '<path d="M' + P([b[0] - 9, b[1]]) + ' q9,-15 18,0" fill="none" stroke="#8a5a34" stroke-width="2.2"/>'; if (m) s += grape(b[0] - 4, b[1] - 3, '#7d5bb5', .8) + grape(b[0] + 4, b[1] - 3 - (m > 1 ? 2 : 0), '#9a78cf', .8); s += '<path d="M' + P([b[0] - 10, b[1]]) + ' h20 l-3,10 h-14 Z" fill="#e0b070" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; }
      else if (m) s += grape(p[0] - 1, p[1] - 21, '#7d5bb5', .9);
    });
    return wrapG('ido-pickerteam', s, o);
  }
  G.pickerTeam = function (x, y) { return { x: x, y: y, a: 47, t: 40, hu: 30, hv: 26 }; };
  // end PickerTeam

  // begin GrapeTub
  // GrapeTub: a large wooden tub for all the grapes. In this course: eden, the shared part of the heap for new objects.
  // o: level (0 to 4), highlight, enter, dim. (x, y) is the top middle; floor at y + 40. Outline G.grapeTub(x, y).
  function GrapeTub(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', l = o.level || 0, i, R = 38;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + INK + "\" stroke-width=\".8\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 40, 36, 34);
    s += cyl(x, y, R, 40, { top: '#7a4e2b', side: '#b07a45', round: '#d29a5e' }, { sw: 1.5 });
    [12, 28].forEach(function (d) { s += '<path d="M' + P([x - R, y + d]) + ' a' + R + ',' + R / 2 + ' 0 0 0 ' + 2 * R + ',0" fill="none" stroke="' + INK + '" stroke-width="4.4"/><path d="M' + P([x - R, y + d]) + ' a' + R + ',' + R / 2 + ' 0 0 0 ' + 2 * R + ',0" fill="none" stroke="#8e94a1" stroke-width="2.2"/>'; });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + R + '" ry="' + R / 2 + '" fill="#7a4e2b" stroke="' + INK + '" stroke-width="1.5"/>';
    if (l) { var k = 14 + l * 4.4; s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 2 - l) + '" rx="' + n(k + 1) + '" ry="' + n(k / 2) + '" fill="#5f4391" stroke="' + INK + '" stroke-width="1.2"/>'; for (i = 0; i < l * 5; i++) { var a = i * 2.4, r = k * .82 * Math.sqrt((i + .5) / (l * 5)); s += grape(x + Math.cos(a) * r, y - 3 - l * 1.6 + Math.sin(a) * r * .5, i % 2 ? '#7d5bb5' : '#9a78cf', .9); } }
    return wrapG('ido-grapetub', s, o);
  }
  G.grapeTub = function (x, y) { return { x: x, y: y, a: 40, t: 40, hu: 26, hv: 26 }; };
  // end GrapeTub

  // begin GrapeScale
  // GrapeScale: a person behind a table with a scale. In this course: the counter of allocated bytes for one thread.
  // o: value (a short text on the dial), grapes (true: a basket is on it), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 26. Outline G.grapeScale(x, y).
  function GrapeScale(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 16, s = '', c = Q(x, y + 26, 0, hv + 8), b;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + INK + "\" stroke-width=\".8\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'yellow', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, hu, hv, 26, WOOD, { sdy: 4, sw: 1.5 });
    b = Q(x, y, 0, 0); s += prism(b[0], b[1] - 17, 17, 7, 17, { top: '#f4f1ec', side: '#c9ced6' }, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(b[0], b[1] - 17, 7) + '"><rect x="-14" y="2.6" width="28" height="12" rx="1.4" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + txt(0, 13, o.value == null ? '0' : o.value, 12, { weight: 800, max: 26 }) + '</g>';
    s += cyl(b[0], b[1] - 22, 15, 2.4, { top: '#e6e9ef', side: '#8e94a1', round: '#b9c0ca' }, { sw: 1.2 });
    if (o.grapes) s += grape(b[0] - 5, b[1] - 30, '#7d5bb5', .9) + grape(b[0] + 5, b[1] - 29, '#9a78cf', .9) + grape(b[0], b[1] - 33, '#7d5bb5', .9);
    return wrapG('ido-grapescale', s, o);
  }
  G.grapeScale = function (x, y) { return { x: x, y: y, a: 43, t: 26, hu: 29, hv: 18 }; };
  // end GrapeScale

  // begin GrapeCrate
  // GrapeCrate: a crate of grapes, loose or each in its own gift box. In this course: primitive values in an array, or boxed objects.
  // o: wrapped (true: each grape is in a box with a ribbon), full (default true), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 26. Outline G.grapeCrate(x, y).
  function GrapeCrate(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 19, s = '', i, j, c;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + INK + "\" stroke-width=\".8\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, WOOD, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-27,9 h54 M-27,17 h54" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.4"/></g>';
    s += '<path d="' + poly([Q(x, y, -hu + 3, -hv + 3), Q(x, y, -hu + 3, hv - 3), Q(x, y, hu - 3, hv - 3), Q(x, y, hu - 3, -hv + 3)]) + '" fill="#7a4e2b" stroke="' + INK + '" stroke-width="1.1"/>';
    if (o.full !== false) for (i = 0; i < 3; i++) for (j = 1; j >= 0; j--) {
      c = Q(x, y, -17 + i * 17, j ? 8 : -8);
      if (o.wrapped) { s += prism(c[0], c[1] - 14, 7.4, 6.6, 14, { top: '#fff', side: '#e3b7c3' }, { shadow: false, sw: 1.2 }) + '<path d="M' + P([c[0], c[1] - 15]) + ' q-7,-7 -7,0 q1,4 7,0 q7,-7 7,0 q-1,4 -7,0 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>'; }
      else s += grape(c[0] - 3, c[1] - 6, '#7d5bb5', 1) + grape(c[0] + 4, c[1] - 4, '#9a78cf', 1);
    }
    return wrapG('ido-grapecrate', s, o);
  }
  G.grapeCrate = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 29, hv: 19 }; };
  // end GrapeCrate

  // begin Pier
  // Pier: a wooden pier with posts, and a harbour master on it. In this course: a GC root, from which all paths start.
  // o: person (default true), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // It is long along U. (x, y) is the top-face centre; the water is at y + 22. Outline G.pier(x, y).
  function Pier(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 15, s = '', i, c;
    if (o.highlight) s += ring(x, y + 22, hu + 8, hv + 9);
    s += '<path d="' + poly([Q(x, y + 22, -hu - 3, -hv - 4), Q(x, y + 22, -hu - 3, hv + 4), Q(x, y + 22, hu + 3, hv + 4), Q(x, y + 22, hu + 3, -hv - 4)]) + '" fill="#bfe0ee" stroke="#8fc1d6" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-30, 11], [30, 11], [-30, -11], [0, -11], [30, -11]].forEach(function (q) { c = Q(x, y + 4, q[0], q[1]); s += prism(c[0], c[1], 3, 3, 17, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, WOOD, { shadow: false, sw: 1.5 });
    for (i = -27; i <= 27; i += 9) { var a = Q(x, y, i, -hv), b = Q(x, y, i, hv); s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.1"/>'; }
    if (o.person !== false) { c = Q(x, y, 6, 5); s += '<g transform="translate(' + P([c[0], c[1]]) + ') scale(.86) translate(' + P([-c[0], -c[1]]) + ')">' + D.Person({ x: c[0], y: c[1] - 38, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }) + '</g>'; }
    [-28, 28].forEach(function (u) { c = Q(x, y, u, -9); s += cyl(c[0], c[1] - 10, 4.4, 10, { top: '#f0796d', side: '#b84a40', round: '#d9625a' }, { sw: 1.2 }); });
    return wrapG('ido-pier', s, o);
  }
  G.pier = function (x, y) { return { x: x, y: y, a: 50, t: 22, hu: 36, hv: 15 }; };
  // end Pier

  // begin SailBoat
  // SailBoat: a small sailing boat at its place, with a lamp post. In this course: one object that a reference holds, and the native memory that it owns.
  // o: mat ({top, side} of the hull), sail, gone (true: the place is empty), lamp ('on' | 'off'; none: no lamp post), card (true: a name card hangs on it), highlight, enter, dim.
  // (x, y) is the middle of the deck; the water is at y + 18. Outline G.sailBoat(x, y).
  function SailBoat(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 18, s = '', m = o.mat || { top: '#f6cd82', side: '#c98a2e' }, c, t;
    if (o.highlight) s += ring(x, F, 38, 24);
    s += '<path d="' + poly([Q(x, F, -31, -17), Q(x, F, -31, 17), Q(x, F, 31, 17), Q(x, F, 31, -17)]) + '" fill="#bfe0ee" stroke="#8fc1d6" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-12, -13], [13, -12.5], [20, 11]].forEach(function (q) { var k = Q(x, F, q[0], q[1]); s += '<path d="M' + P([k[0] - 6, k[1]]) + ' q3,-2.6 6,0 t6,0" fill="none" stroke="#fff" stroke-width="1.6"/>'; });
    if (o.lamp) { c = Q(x, F, -26, 13); s += '<path d="M' + P(c) + ' v-38" stroke="#8d8790" stroke-width="3.4"/>' + (o.lamp === 'on' ? '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 42) + '" r="13" fill="#ffd45e" opacity=".45"/>' : '') + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 42) + '" r="6.4" fill="' + (o.lamp === 'on' ? '#ffd45e' : '#8d8790') + '" stroke="' + INK + '" stroke-width="1.3"/>'; }
    if (!o.gone) {
      s += slabOf(x, F - 10, [[-22, -8], [10, -8], [25, 0], [10, 8], [-22, 8]], 10, m.top, m.side);
      c = Q(x, F - 10, 1, 0); t = [c[0], c[1] - 52];
      s += '<path d="M' + P(c) + ' L' + P(t) + '" stroke="#a5713f" stroke-width="3.6"/>';
      s += '<path d="M' + P([t[0] - 2, t[1] + 2]) + ' L' + P([c[0] - 2, c[1] - 8]) + ' L' + P([c[0] - 21, c[1] - 17]) + ' Z" fill="' + (o.sail || '#fff') + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([t[0] + 2, t[1] + 8]) + ' L' + P([c[0] + 2, c[1] - 6]) + ' L' + P([c[0] + 15, c[1]]) + ' Z" fill="' + (o.sail || '#fff') + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
      if (o.card) { var k = Q(x, F - 10, -6, -8); s += '<path d="M' + P([k[0] - 3, k[1] - 2]) + ' l16,8 v11 l-16,-8 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([k[0], k[1] + 3.4]) + ' l10,5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.4"/>'; }
    }
    return wrapG('ido-sailboat', s, o);
  }
  G.sailBoat = function (x, y) { return { x: x, y: y, a: 44, t: 18, hu: 30, hv: 16 }; };
  // end SailBoat

  // begin BoatRing
  // BoatRing: three small rowing boats that are tied to each other in a ring, and to nothing else. In this course: objects that no root can reach.
  // o: gone (true: only water), highlight, enter, dim. (x, y) is the middle; the water is at y + 14. Outline G.boatRing(x, y).
  function BoatRing(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 14, s = '', W = [[0, 17, '#f3c0cc', '#c98aa0'], [-19, -9, '#b9d6f3', '#5d8fc7'], [19, -9, '#cfe6b8', '#7fae5b']];
    if (o.highlight) s += ring(x, F, 43, 36);
    s += '<path d="' + poly([Q(x, F, -37, -30), Q(x, F, -37, 30), Q(x, F, 37, 30), Q(x, F, 37, -30)]) + '" fill="#bfe0ee" stroke="#8fc1d6" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-24, 18], [26, 20], [0, -22], [0, 2]].forEach(function (q) { var k = Q(x, F, q[0], q[1]); s += '<path d="M' + P([k[0] - 6, k[1]]) + ' q3,-2.6 6,0 t6,0" fill="none" stroke="#fff" stroke-width="1.6"/>'; });
    if (!o.gone) {
      W.forEach(function (w) { var c = Q(x, F - 7, w[0], w[1]); s += slabOf(c[0], c[1], [[-13, -5], [7, -5], [14, 0], [7, 5], [-13, 5]], 7, w[2], w[3]); var d = Q(c[0], c[1], -2, 0); s += '<path d="M' + P([d[0] - 4, d[1] + 2]) + ' l8,-4" stroke="' + INK + '" stroke-width="2.4"/>'; });
      [[0, 1], [1, 2], [2, 0]].forEach(function (e) { var a = Q(x, F - 8, W[e[0]][0], W[e[0]][1]), b = Q(x, F - 8, W[e[1]][0], W[e[1]][1]); s += '<path d="M' + P(a) + ' Q' + P([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 5]) + ' ' + P(b) + '" fill="none" stroke="' + INK + '" stroke-width="3.2"/><path d="M' + P(a) + ' Q' + P([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 5]) + ' ' + P(b) + '" fill="none" stroke="#f1e3cb" stroke-width="1.5"/>'; });
    }
    return wrapG('ido-boatring', '<g transform="translate(' + P([x, F]) + ') scale(.88) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.boatRing = function (x, y) { return { x: x, y: y, a: 48, t: 14, hu: 29, hv: 23 }; };
  // end BoatRing

  // begin SeedTray
  // SeedTray: a tray with twelve young plants on legs. In this course: eden or a survivor space, with live and dead objects.
  // o: live (0 to 12 green plants), dead (0 to 12 brown ones, after the live ones), empty places have only earth, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 24. Outline G.seedTray(x, y).
  function SeedTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 35, hv = 23, s = '', l = o.live == null ? 3 : o.live, d = o.dead || 0, O = [5, 2, 9, 0, 7, 10, 3, 6, 1, 8, 11, 4], R = {}, i, j, k, c;
    if (o.highlight) s += ring(x, y + 24, hu + 7, hv + 7);
    O.forEach(function (p, r) { R[p] = r < l ? 1 : r < l + d ? 2 : 0; });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var e = Q(x, y + 8, q[0], q[1]); s += prism(e[0], e[1], 2.4, 2.4, 16, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 9, { top: '#b07a45', side: '#8a5a34' }, { sdy: 4, sw: 1.5 });
    for (j = 2; j >= 0; j--) for (i = 0; i < 4; i++) { c = Q(x, y, -25.5 + i * 17, -15 + j * 15); s += '<path d="' + poly([Q(c[0], c[1], -7, -6), Q(c[0], c[1], -7, 6), Q(c[0], c[1], 7, 6), Q(c[0], c[1], 7, -6)]) + '" fill="#5a3d26" stroke="' + INK + '" stroke-width=".9"/>'; }
    for (j = 2; j >= 0; j--) for (i = 0; i < 4; i++) {
      k = R[j * 4 + i]; c = Q(x, y, -25.5 + i * 17, -15 + j * 15);
      if (k === 1) s += '<path d="M' + P(c) + ' v-13" stroke="#3f7a35" stroke-width="2.4"/><path d="M' + P([c[0], c[1] - 6]) + ' q-9,-1 -8,-8 q8,0 8,8 q0,-8 8,-9 q1,8 -8,9 Z" fill="#79c05f" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 15) + '" r="3.6" fill="#f08ba4" stroke="' + INK + '" stroke-width="1"/>';
      else if (k === 2) s += '<path d="M' + P(c) + ' q1,-7 6,-6 q3,1 2,4" fill="none" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/><path d="M' + P(c) + ' q1,-7 6,-6 q3,1 2,4" fill="none" stroke="#b08a52" stroke-width="2" stroke-linecap="round"/>';
    }
    return wrapG('ido-seedtray', '<g transform="translate(' + P([x, y + 24]) + ') scale(.86) translate(' + P([-x, -y - 24]) + ')">' + s + '</g>', o);
  }
  G.seedTray = function (x, y) { return { x: x, y: y - 4, a: 46, t: 28, hu: 30, hv: 19 }; };
  // end SeedTray

  // begin GreenHouse
  // GreenHouse: a glass house with large plants. In this course: the old generation of the heap.
  // o: plants (0 to 6), flags (0 to 3: small flags at the front, the marked cards), highlight, enter, dim.
  // Its front is along U. (x, y) is the middle of the roof edge; floor at y + 34. Outline G.greenHouse(x, y).
  function GreenHouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 34, hv = 21, H = 34, s = '', m = o.plants == null ? 3 : o.plants, i, c, f = o.flags || 0;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 9);
    function p(u, v, z) { var q = Q(x, F, u, v); return [q[0], q[1] - z]; }
    s += '<path d="' + poly([p(-hu, -hv, 0), p(-hu, hv, 0), p(hu, hv, 0), p(hu, -hv, 0)]) + '" fill="#c9b48a" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    [[-22, 9], [0, 9], [22, 9], [-22, -9], [0, -9], [22, -9]].forEach(function (q, j) { if (j >= m) return; c = p(q[0], q[1], 0); s += '<path d="M' + P(c) + ' v-14" stroke="#3f7a35" stroke-width="3"/>' + cyl(c[0], c[1] - 7, 5.6, 7, { top: '#8a5a34', side: '#b85f3c', round: '#d9774f' }, { sw: 1.1 }) + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 18) + '" r="9" fill="' + (j % 2 ? '#5fa14c' : '#79c05f') + '" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(c[0] - 3) + '" cy="' + n(c[1] - 20) + '" r="2" fill="#f08ba4"/><circle cx="' + n(c[0] + 3.4) + '" cy="' + n(c[1] - 16) + '" r="2" fill="#f08ba4"/>'; });
    var g = 'fill="#bfe6f2" fill-opacity=".38" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"', r = [p(-hu, 0, H + 15), p(hu, 0, H + 15)];
    s += '<path d="' + poly([p(-hu, -hv, 0), p(hu, -hv, 0), p(hu, -hv, H), p(-hu, -hv, H)]) + '" ' + g + '/><path d="' + poly([p(hu, -hv, 0), p(hu, hv, 0), p(hu, hv, H), r[1], p(hu, -hv, H)]) + '" ' + g + '/>';
    s += '<path d="' + poly([p(-hu, -hv, H), r[0], r[1], p(hu, -hv, H)]) + '" fill="#e6f7fb" fill-opacity=".6" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="' + poly([r[0], p(-hu, hv, H), p(hu, hv, H), r[1]]) + '" fill="#d3eef6" fill-opacity=".5" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [-11, 11].forEach(function (u) { var a = p(u, -hv, 0), b = p(u, -hv, H), e = p(u, 0, H + 15); s += '<path d="M' + P(a) + ' L' + P(b) + ' L' + P(e) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.2"/>'; });
    for (i = 0; i < f; i++) { c = p(-22 + i * 22, -hv - 4, 0); s += '<path d="M' + P(c) + ' v-17" stroke="' + INK + '" stroke-width="2"/><path d="M' + P([c[0], c[1] - 17]) + ' l11,4 l-11,4 Z" fill="#f5b400" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>'; }
    return wrapG('ido-greenhouse', s, o);
  }
  G.greenHouse = function (x, y) { return { x: x, y: y - 4, a: 50, t: 38, hu: 33, hv: 21 }; };
  // end GreenHouse

  // begin FloorPlots
  // FloorPlots: a floor of twelve squares. In this course: the regions of G1.
  // o: list (12 characters: 'y' young plants, 'o' old plants, 't' a part of one large tree, '.' a free square), rows (3 default; 4: a larger floor, then 16 characters), highlight, enter, dim.
  // (x, y) is the middle of the floor. Outline G.floorPlots(x, y).
  function FloorPlots(o) {
    o = o || {}; var x = o.x, y = o.y + 10, s = '', r = o.rows || 3, L = (o.list || '............').split(''), w = 9.6, i, j, c, T = [];
    var hu = w * 4, hv = w * r; if (o.highlight) s += ring(x, y + 3, hu + 6, hv + 6);
    s += prism(x, y, hu + 1, hv + 1, 4, 'slab', { sdy: 3, sw: 1.3 });
    for (j = r - 1; j >= 0; j--) for (i = 0; i < 4; i++) {
      c = Q(x, y, -hu + w + i * 2 * w, -hv + w + j * 2 * w); var k = L[(r - 1 - j) * 4 + i] || '.';
      s += '<path d="' + poly([Q(c[0], c[1], -w, -w), Q(c[0], c[1], -w, w), Q(c[0], c[1], w, w), Q(c[0], c[1], w, -w)]) + '" fill="' + { y: '#cfeab8', o: '#e7cfa6', t: '#e3d6f5', '.': '#fffaf0' }[k] + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>';
      if (k === 'y') s += [[-3, 2], [4, -1]].map(function (d) { return '<path d="M' + P([c[0] + d[0], c[1] + d[1]]) + ' v-6" stroke="#3f7a35" stroke-width="2"/><circle cx="' + n(c[0] + d[0]) + '" cy="' + n(c[1] + d[1] - 7) + '" r="3" fill="#79c05f" stroke="' + INK + '" stroke-width=".9"/>'; }).join('');
      if (k === 'o') s += '<path d="M' + P(c) + ' v-8" stroke="#8a5a34" stroke-width="3"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 12) + '" r="7" fill="#5fa14c" stroke="' + INK + '" stroke-width="1.1"/>';
      if (k === 't') T.push(c);
    }
    if (T.length) { var a = T[0], b = T[T.length - 1], f = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; s += '<path d="M' + P([a[0] - 5, a[1] - 6]) + ' L' + P([b[0] - 4, b[1] - 8]) + '" stroke="' + INK + '" stroke-width="11" stroke-linecap="round"/><path d="M' + P([a[0] - 5, a[1] - 6]) + ' L' + P([b[0] - 4, b[1] - 8]) + '" stroke="#8a5a34" stroke-width="8" stroke-linecap="round"/><circle cx="' + n(a[0] + 2) + '" cy="' + n(a[1] - 11) + '" r="13" fill="#3f8f68" stroke="' + INK + '" stroke-width="1.3"/><circle cx="' + n(a[0] + 14) + '" cy="' + n(a[1] - 5) + '" r="9" fill="#5fa14c" stroke="' + INK + '" stroke-width="1.2"/>'; }
    return wrapG('ido-floorplots', '<g transform="translate(' + P([x, y]) + ') scale(.86) translate(' + P([-x, -y]) + ')">' + s + '</g>', o);
  }
  G.floorPlots = function (x, y) { return { x: x, y: y + 4, a: 50, t: 10, hu: 32, hv: 25 }; };
  // end FloorPlots

  // begin Shopper
  // Shopper: a person with a shopping cart and a note. In this course: a thread of the program with a reference to an object.
  // o: sticker ('good' green | 'old' red; none: no sticker), milk (true: the thing is in the cart), sad, shirt, skin, hair, bun, glasses, highlight, enter, dim.
  // (x, y) is the chest; floor at y + 40. Outline G.shopper(x, y).
  function Shopper(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, p = Q(x, F, -12, 10), i;
    if (o.highlight) s += ring(x, F, 32, 24);
    s += D.Person({ x: p[0], y: p[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'light', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: 'right', sad: o.sad, hold: 'none' });
    s += '<g transform="translate(' + P([p[0] - 21, p[1] - 55]) + ') rotate(-6)"><rect x="-13" y="-17" width="26" height="33" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/><path d="M-8,-10 h16 M-8,-4 h12" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.6"/>' + (o.sticker ? '<circle cx="0" cy="7" r="6" fill="' + (o.sticker === 'good' ? '#5fae72' : '#e5534b') + '" stroke="' + INK + '" stroke-width="1.2"/>' : '') + '</g>';
    c = Q(x, F, 14, -6);
    [[-9, 6], [9, 6], [-9, -6], [9, -6]].forEach(function (q) { var k = Q(c[0], c[1], q[0], q[1]); s += '<circle cx="' + n(k[0]) + '" cy="' + n(k[1] - 2) + '" r="3" fill="#343b57" stroke="' + INK + '" stroke-width="1"/>'; });
    var h = Q(c[0], c[1] - 26, -13, 0); s += '<path d="M' + P([h[0], h[1] + 6]) + ' l-9,-9" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>';
    s += prism(c[0], c[1] - 24, 13, 9, 18, { top: '#e6e9ef', side: '#b9c0ca' }, { shadow: false, sw: 1.4 });
    s += '<path d="' + poly([Q(c[0], c[1] - 24, -11, -7), Q(c[0], c[1] - 24, -11, 7), Q(c[0], c[1] - 24, 11, 7), Q(c[0], c[1] - 24, 11, -7)]) + '" fill="#5d6579"/><g transform="' + onLeft(c[0], c[1] - 24, 9) + '"><path d="M-13,6 h26 M-13,12 h26 M-6.5,0 v18 M0,0 v18 M6.5,0 v18" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1"/></g>';
    if (o.milk) { var m = Q(c[0], c[1] - 24, 0, 0); s += prism(m[0], m[1] - 14, 6, 5, 16, { top: '#fff', side: '#a9c9ea' }, { shadow: false, sw: 1.2 }) + '<path d="M' + P([m[0] - 8, m[1] - 5]) + ' l8,4" stroke="#5d8fc7" stroke-width="3"/>'; }
    return wrapG('ido-shopper', s, o);
  }
  G.shopper = function (x, y) { return { x: x, y: y, a: 40, t: 40, hu: 28, hv: 22 }; };
  // end Shopper

  // begin ShopDoor
  // ShopDoor: the front of a shop with a glass door. In this course: the pause of a collection (the door is closed).
  // o: closed (true), highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 62. Outline G.shopDoor(x, y).
  function ShopDoor(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g;
    if (o.highlight) s += ring(x, y + 62, 36, 16);
    s += prism(x, y, 29, 7, 62, { top: '#f6cd82', side: '#c98a2e' }, { sdy: 3, sw: 1.5 });
    g = '<rect x="-25" y="4" width="50" height="13" rx="1.6" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + txt(0, 15, o.closed ? 'closed' : 'open', 12, { weight: 800, max: 46 });
    g += '<rect x="-17" y="21" width="34" height="41" fill="' + (o.closed ? '#a9bccb' : '#4a4754') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.closed) g += '<path d="M0,21 v41" stroke="' + INK + '" stroke-width="1.6"/><circle cx="0" cy="40" r="8" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3"/><path d="M-4.6,40 h9.2" stroke="#fff" stroke-width="3"/>';
    else g += '<rect x="-17" y="21" width="8" height="41" fill="#d6ecf5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="9" y="21" width="8" height="41" fill="#d6ecf5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="-8" y="50" width="16" height="12" fill="#ffe9a8" opacity=".7"/>';
    s += '<g transform="' + onLeft(x, y, 7) + '">' + g + '</g>';
    return wrapG('ido-shopdoor', s, o);
  }
  G.shopDoor = function (x, y) { return { x: x, y: y, a: 36, t: 62, hu: 29, hv: 9 }; };
  // end ShopDoor

  // begin ShopShelf
  // ShopShelf: a supermarket shelf with milk and other things. In this course: an object, and the address where it is now.
  // o: goods (default true), sign (true: an arrow sign "new place" stands on it), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 48. Outline G.shopShelf(x, y).
  function ShopShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 11, s = '', g, i, r, C = ['#a9c9ea', '#f0796d', '#ffd45e', '#8fc07a', '#f3c0cc', '#b9a7d6'];
    if (o.highlight) s += ring(x, y + 48, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 48, { top: '#f4f1ec', side: '#b9c0ca' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="-24" y="4" width="48" height="40" fill="#5d6579" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (r = 0; r < 2; r++) { if (o.goods !== false) for (i = 0; i < 5; i++) g += '<rect x="' + n(-22 + i * 9) + '" y="' + (9 + r * 20) + '" width="7.4" height="13" rx="1" fill="' + (r === 0 ? (i < 3 ? '#fff' : C[i]) : C[(i + 2) % 6]) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>' + (r === 0 && i < 3 ? '<rect x="' + n(-22 + i * 9) + '" y="15" width="7.4" height="4" fill="#5d8fc7"/>' : ''); g += '<path d="M-24,' + (23 + r * 20) + ' h48" stroke="#f4f1ec" stroke-width="2.6"/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.sign) { var c = Q(x, y, 0, 0); s += '<path d="M' + P(c) + ' v-14" stroke="' + INK + '" stroke-width="2.6"/><path d="M' + P([c[0] - 15, c[1] - 29]) + ' h22 l9,8 l-9,8 h-22 Z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; }
    return wrapG('ido-shopshelf', s, o);
  }
  G.shopShelf = function (x, y) { return { x: x, y: y, a: 38, t: 48, hu: 27, hv: 11 }; };
  // end ShopShelf

  // begin ShelfCrew
  // ShelfCrew: two people who move a shelf on a board with wheels. In this course: a garbage collector that moves objects.
  // o: load (default true: the shelf is on the board), shirt (the colour of the crew), highlight, enter, dim.
  // It is long along U. (x, y) is the middle, 40 px over the floor. Outline G.shelfCrew(x, y).
  function ShelfCrew(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', a = Q(x, F, -26, 2), b = Q(x, F, 26, -1), c = Q(x, F, 0, 2), k = .84;
    function who(p, f, sk, h) { return '<g transform="translate(' + P([p[0], p[1]]) + ') scale(' + k + ') translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: o.shirt || 'orange', skin: sk, hair: h, face: f, hold: 'none' }) + '</g>'; }
    if (o.highlight) s += ring(x, F, 42, 17);
    s += who(a, 'right', 'mid', '#3b2a20');
    [[-10, 8], [10, 8], [-10, -6], [10, -6]].forEach(function (q) { var w = Q(c[0], c[1], q[0], q[1]); s += '<circle cx="' + n(w[0]) + '" cy="' + n(w[1] - 2) + '" r="3" fill="#343b57" stroke="' + INK + '" stroke-width="1"/>'; });
    s += prism(c[0], c[1] - 8, 14, 9, 4, WOOD, { shadow: false, sw: 1.3 });
    if (o.load !== false) { s += prism(c[0], c[1] - 40, 11, 7, 32, { top: '#f4f1ec', side: '#b9c0ca' }, { shadow: false, sw: 1.4 }) + '<g transform="' + onLeft(c[0], c[1] - 40, 7) + '"><rect x="-8.6" y="4" width="17.2" height="24" fill="#5d6579" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-7" y="6" width="6" height="9" fill="#fff"/><rect x="1" y="6" width="6" height="9" fill="#ffd45e"/><rect x="-7" y="18" width="6" height="9" fill="#f0796d"/><rect x="1" y="18" width="6" height="9" fill="#8fc07a"/><path d="M-8.6,16 h17.2" stroke="#f4f1ec" stroke-width="2"/></g>'; }
    s += who(b, 'left', 'deep', '#2a211b');
    return wrapG('ido-shelfcrew', s, o);
  }
  G.shelfCrew = function (x, y) { return { x: x, y: y, a: 48, t: 40, hu: 34, hv: 13 }; };
  // end ShelfCrew

  // begin CircusTent
  // CircusTent: a round tent with a flag, and a ring in front of its open door. In this course: the heap, and the program that works in it.
  // o: dark (true: the show stops, the door is closed), boxes (0 to 4: old boxes that stay next to the ring), size (1 default; 1.12: a larger tent), highlight, enter, dim.
  // (x, y) is the top of the wall; floor at y + 26. Outline G.circusTent(x, y).
  function CircusTent(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, k = (o.size || 1) * .92, s = '', g = '', R = 42, T = R / 2, i, a, b, C = ['#f0796d', '#fffaf0'];
    if (o.highlight) s += ring(x, F, 38, 38);
    g += '<ellipse cx="' + x + '" cy="' + (F + 3) + '" rx="' + (R + 3) + '" ry="' + (T + 3) + '" fill="' + INK + '" opacity=".12"/>';
    function p(t, r, z) { return [x + Math.cos(t) * r, F + Math.sin(t) * r / 2 - z]; }
    for (i = 0; i < 8; i++) { a = Math.PI * i / 8; b = Math.PI * (i + 1) / 8; g += '<path d="' + poly([p(a, R, 0), p(b, R, 0), p(b, R, 26), p(a, R, 26)]) + '" fill="' + C[i % 2] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; }
    for (i = 0; i < 8; i++) { a = Math.PI * i / 8; b = Math.PI * (i + 1) / 8; g += '<path d="' + poly([p(a, R + 4, 25), p(b, R + 4, 25), [x, F - 68]]) + '" fill="' + C[(i + 1) % 2] + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; }
    g += '<path d="M' + P([x - R - 4, F - 25]) + ' L' + P([x, F - 68]) + ' L' + P([x + R + 4, F - 25]) + '" fill="none" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    g += '<path d="M' + P([x, F - 68]) + ' v-16" stroke="' + INK + '" stroke-width="2.4"/><path d="M' + P([x, F - 84]) + ' l15,5 l-15,5 Z" fill="#f5b400" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    g += '<path d="M' + P([x - 13, F + T]) + ' v-20 q13,-15 26,0 v20 Z" fill="' + (o.dark ? '#343b57' : '#ffe08a') + '" stroke="' + INK + '" stroke-width="1.5"/>';
    if (o.dark) g += '<path d="M' + P([x, F + T]) + ' v-27" stroke="#8d95b5" stroke-width="1.6"/>'; else g += '<circle cx="' + x + '" cy="' + (F + T - 12) + '" r="5" fill="#f0796d" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([x - 5, F + T]) + ' l5,-8 l5,8 Z" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.1"/>';
    s += '<g transform="translate(' + P([x, F]) + ') scale(' + n(k) + ') translate(' + P([-x, -F]) + ')">' + g + '</g>';
    var m = o.boxes || 0; for (i = 0; i < m; i++) { var c = [x - 35 + i * 23.5, F + 17 + (i === 1 || i === 2 ? 7 : 0)]; s += prism(c[0], c[1] - 11, 7, 6, 11, WOOD, { shadow: false, sw: 1.2 }); }
    return wrapG('ido-circustent', s, o);
  }
  G.circusTent = function (x, y) { return { x: x, y: y, a: 46, t: 28, hu: 32, hv: 32 }; };
  // end CircusTent

  // begin LogStand
  // LogStand: a large open book on a stand. In this course: the log file of the garbage collector.
  // o: lines (0 to 8), red (number of the line that is red, 1 to 8), books (0 to 3: old books at the foot of the stand), highlight, enter, dim.
  // (x, y) is the middle of the stand; floor at y + 40. Outline G.logStand(x, y).
  function LogStand(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', i, m = o.lines == null ? 4 : o.lines, b = o.books || 0, c, B = ['#8fb6e0', '#f0a56a', '#8fc07a'];
    if (o.highlight) s += ring(x, F, 30, 24);
    s += prism(x, F - 5, 15, 12, 5, WOOD, { sw: 1.3 }) + '<path d="M' + P([x, F - 5]) + ' v-30" stroke="' + INK + '" stroke-width="8"/><path d="M' + P([x, F - 5]) + ' v-30" stroke="#a5713f" stroke-width="5"/>';
    s += '<path d="M' + P([x - 38, y - 33]) + ' q19,-9 38,0 q19,-9 38,0 l0,38 q-19,-9 -38,0 q-19,-9 -38,0 Z" fill="#8a5a34" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round" transform="translate(0,4)"/>';
    s += '<path d="M' + P([x - 35, y - 33]) + ' q18,-8 35,0 q17,-8 35,0 l0,36 q-18,-8 -35,0 q-17,-8 -35,0 Z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([x, y - 33]) + ' v36" stroke="' + INK + '" stroke-width="1.3"/>';
    for (i = 0; i < m; i++) { c = [x - 30 + (i > 3 ? 35 : 0), y - 27 + (i % 4) * 7.4]; s += '<path d="M' + P(c) + ' q12,-5 25,0" fill="none" stroke="' + (o.red === i + 1 ? '#e5534b' : '#5d6579') + '" stroke-width="' + (o.red === i + 1 ? 4 : 2.6) + '" stroke-linecap="round"/>'; }
    for (i = 0; i < b; i++) s += prism(x + 22, F + 4 - 6 - i * 7, 11, 8, 7, { top: '#fff', side: B[i] }, { shadow: i === 0, sw: 1.2 });
    return wrapG('ido-logstand', '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.logStand = function (x, y) { return { x: x, y: y, a: 36, t: 40, hu: 24, hv: 18 }; };
  // end LogStand

  // begin TentField
  // TentField: a rented field with a fence, seen from above, with the place of the tent on it. In this course: the memory limit of a container.
  // o: tent (1 to 4: how many quarters the tent takes), wagons (0 to 3: the other things that need a place), over (true: the last wagon stands across the fence), guard (true: a guard stands at the gate), closed (true: a red sign), highlight, enter, dim.
  // (x, y) is the middle of the field. Outline G.tentField(x, y).
  function TentField(o) {
    o = o || {}; var x = o.x, y = o.y + 10, hu = 33, hv = 29, s = '', t = o.tent == null ? 1 : o.tent, m = o.wagons == null ? 1 : o.wagons, i, c, q, u;
    if (o.highlight) s += ring(x, y + 4, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 5, { top: '#a9d48e', side: '#6f9f57' }, { sdy: 3, sw: 1.5 });
    function fence(a, b) { var r = '', k; for (k = 0; k <= 5; k++) { var f = [a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5]; r += '<path d="M' + P(f) + ' v-10" stroke="' + INK + '" stroke-width="2.4"/>'; } return '<path d="M' + P([a[0], a[1] - 7]) + ' L' + P([b[0], b[1] - 7]) + '" stroke="' + INK + '" stroke-width="3.4"/><path d="M' + P([a[0], a[1] - 7]) + ' L' + P([b[0], b[1] - 7]) + '" stroke="#e9c48a" stroke-width="1.8"/>' + r; }
    var A = Q(x, y, -hu, -hv), B = Q(x, y, -hu, hv), C = Q(x, y, hu, hv), E = Q(x, y, hu, -hv);
    s += fence(A, B) + fence(B, C);
    u = [0, 22, 34, 48, 62][t]; var w = -hu + 3 + u / 2; q = Q(x, y, w, 0);
    s += '<path d="' + poly([Q(q[0], q[1], -u / 2, -hv + 3), Q(q[0], q[1], -u / 2, hv - 3), Q(q[0], q[1], u / 2, hv - 3), Q(q[0], q[1], u / 2, -hv + 3)]) + '" fill="#f7b9b2" stroke="' + INK + '" stroke-width="1.2" stroke-dasharray="4 3"/>';
    var z = 12 + t * 3.4; s += '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] + 2) + '" rx="' + z + '" ry="' + z / 2 + '" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([q[0] - z - 1, q[1]]) + ' L' + P([q[0], q[1] - z * 1.5]) + ' L' + P([q[0] + z + 1, q[1]]) + ' q' + P([-z - 1, z * .9]) + ' ' + P([-2 * z - 2, 0]) + ' Z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([q[0], q[1] - z * 1.5]) + ' L' + P([q[0] - z * .4, q[1] + z * .4]) + ' L' + P([q[0] + z * .4, q[1] + z * .4]) + ' Z" fill="#fffaf0" stroke="' + INK + '" stroke-width="1"/>';
    for (i = 0; i < m; i++) { var ou = o.over && i === m - 1; c = ou ? Q(x, y, hu + 5, -8) : Q(x, y, hu - 9, 18 - i * 17); s += prism(c[0], c[1] - 11, 7, 6, 10, { top: '#ffd45e', side: '#5d8fc7' }, { shadow: false, sw: 1.2 }); }
    s += fence(C, E) + fence(A, E);
    if (o.guard) { c = Q(x, y, hu + 2, -hv - 4); s += '<g transform="translate(' + P(c) + ') scale(.62) translate(' + P([-c[0], -c[1]]) + ')">' + D.Person({ x: c[0], y: c[1] - 36, shirt: 'blue', skin: 'mid', hair: '#20304f', face: 'left', hold: 'none' }) + '</g>'; }
    if (o.closed) { c = Q(x, y, 0, -hv); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 8) + '" r="11" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([c[0] - 6.4, c[1] - 8]) + ' h12.8" stroke="#fff" stroke-width="4"/>'; }
    return wrapG('ido-tentfield', s, o);
  }
  G.tentField = function (x, y) { return { x: x, y: y + 4, a: 50, t: 10, hu: 42, hv: 28 }; };
  // end TentField

  // begin LostShelf
  // LostShelf: a high shelf with lost things (umbrellas, bags, hats). In this course: the heap with its objects.
  // o: fill (0 to 12 things), bear (true: a toy bear sits in the middle), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 58. Outline G.lostShelf(x, y).
  function LostShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 12, s = '', g, i, m = o.fill == null ? 6 : o.fill, O = [5, 8, 2, 11, 0, 7, 9, 3, 6, 1, 10, 4], C = ['#f0796d', '#8fb6e0', '#8fc07a', '#b9a7d6', '#f0a56a'], cx, cy, c;
    if (o.highlight) s += ring(x, y + 58, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 58, WOOD, { sdy: 4, sw: 1.5 });
    g = '<rect x="-30" y="4" width="60" height="51" fill="#6b4a2e" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (i = 0; i < 12; i++) {
      var at = O.indexOf(i) < m; cx = -22.5 + (i % 4) * 15; cy = 20 + Math.floor(i / 4) * 17; c = C[(i * 2 + 1) % 5];
      if (o.bear && i === 5) continue; if (!at) continue;
      if (i % 3 === 0) g += '<path d="M' + cx + ',' + cy + ' v-13" stroke="' + INK + '" stroke-width="1.6"/><path d="M' + (cx - 4) + ',' + (cy - 1) + ' L' + cx + ',' + (cy - 14) + ' L' + (cx + 4) + ',' + (cy - 1) + ' Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1"/>';
      else if (i % 3 === 1) g += '<path d="M' + (cx - 3) + ',' + (cy - 8) + ' q3,-6 6,0" fill="none" stroke="' + INK + '" stroke-width="1.4"/><rect x="' + (cx - 6) + '" y="' + (cy - 8) + '" width="12" height="8" rx="1.4" fill="' + c + '" stroke="' + INK + '" stroke-width="1"/>';
      else g += '<ellipse cx="' + cx + '" cy="' + (cy - 1.5) + '" rx="6.6" ry="2" fill="' + c + '" stroke="' + INK + '" stroke-width="1"/><rect x="' + (cx - 3.6) + '" y="' + (cy - 8.4) + '" width="7.2" height="6.6" rx="2" fill="' + c + '" stroke="' + INK + '" stroke-width="1"/>';
    }
    if (o.bear) g += '<g transform="translate(-7.5,37)"><circle cx="-3.6" cy="-12.6" r="2" fill="#c98a4b" stroke="' + INK + '" stroke-width="1"/><circle cx="3.6" cy="-12.6" r="2" fill="#c98a4b" stroke="' + INK + '" stroke-width="1"/><ellipse cx="0" cy="-3.4" rx="5" ry="4" fill="#c98a4b" stroke="' + INK + '" stroke-width="1"/><circle cx="0" cy="-9.4" r="4.4" fill="#dca268" stroke="' + INK + '" stroke-width="1"/><circle cx="-1.5" cy="-10" r=".7" fill="' + INK + '"/><circle cx="1.5" cy="-10" r=".7" fill="' + INK + '"/></g>';
    for (i = 0; i < 3; i++) g += '<path d="M-30,' + (20.8 + i * 17) + ' h60" stroke="#e9c48a" stroke-width="2"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-lostshelf', s, o);
  }
  G.lostShelf = function (x, y) { return { x: x, y: y, a: 45, t: 58, hu: 33, hv: 12 }; };
  // end LostShelf

  // begin NameList
  // NameList: a long paper list on a board with two legs. In this course: a static map, the root that holds the objects.
  // o: lines (0 to 7), limit (true: a red line under line 4), hot (number of the line that is marked), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 66. Outline G.nameList(x, y).
  function NameList(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 23, s = '', g, i, m = o.lines == null ? 4 : o.lines;
    if (o.highlight) s += ring(x, y + 66, hu + 8, 15);
    [-hu + 4, hu - 4].forEach(function (u) { var e = Q(x, y + 48, u, 0); s += prism(e[0], e[1], 2.4, 2.4, 18, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, 3.4, 52, WOOD, { shadow: false, sw: 1.5 });
    g = '<rect x="-18" y="4" width="36" height="45" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    for (i = 0; i < m; i++) g += (o.hot === i + 1 ? '<rect x="-16" y="' + (6 + i * 6) + '" width="32" height="5.4" fill="#ffd45e"/>' : '') + '<path d="M-14,' + (9 + i * 6) + ' h' + [26, 21, 25, 18, 24, 20, 26][i] + '" stroke="#5d6579" stroke-width="2.2"' + NS + '/>';
    if (o.limit) g += '<path d="M-18,30.2 h36" stroke="#e5534b" stroke-width="2.8"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 3.4) + '">' + g + '</g>';
    return wrapG('ido-namelist', s, o);
  }
  G.nameList = function (x, y) { return { x: x, y: y, a: 30, t: 66, hu: 24, hv: 8 }; };
  // end NameList

  // begin LockerWall
  // LockerWall: six lockers with doors. In this course: memory outside the heap (direct buffers).
  // o: used (0 to 6: red and locked), one (true: one card on top opens all of them, an arena), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 46. Outline G.lockerWall(x, y).
  function LockerWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 11, s = '', g = '', i, m = o.used || 0, a, b;
    if (o.highlight) s += ring(x, y + 46, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 46, { top: '#dfe7f2', side: '#9db0c9' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 6; i++) { a = -27 + (i % 3) * 18.4; b = 4 + Math.floor(i / 3) * 20; g += '<rect x="' + n(a) + '" y="' + b + '" width="17" height="18.4" rx="1" fill="' + (i < m ? '#f0796d' : '#cfe8d2') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' + (i < m ? '<circle cx="' + n(a + 12.6) + '" cy="' + (b + 9) + '" r="2" fill="' + INK + '"/><path d="M' + n(a + 12.6) + ',' + (b + 9) + ' v5" stroke="' + INK + '" stroke-width="1.8"/>' : '<path d="M' + n(a + 4) + ',' + (b + 10) + ' l3.4,3.6 l6,-7" fill="none" stroke="#3f7a4e" stroke-width="2.2"/>'); }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.one) { var c = Q(x, y, 0, 0); s += '<path d="M' + P(c) + ' v-3" stroke="' + INK + '" stroke-width="2.4"/><rect x="' + n(c[0] - 14) + '" y="' + n(c[1] - 21) + '" width="28" height="19" rx="3" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(c[0] - 6) + '" cy="' + n(c[1] - 11.5) + '" r="3.6" fill="none" stroke="' + INK + '" stroke-width="2"/><path d="M' + P([c[0] - 2.4, c[1] - 11.5]) + ' h11 v4 m-4,-4 v3" fill="none" stroke="' + INK + '" stroke-width="2"/>'; }
    return wrapG('ido-lockerwall', s, o);
  }
  G.lockerWall = function (x, y) { return { x: x, y: y, a: 42, t: 46, hu: 30, hv: 11 }; };
  // end LockerWall

  // begin BearChild
  // BearChild: a child who lost a toy bear. In this course: a request that needs one object.
  // o: bear (true: she holds it), sad, shirt, skin, hair, highlight, enter, dim. (x, y) is the chest; floor at y + 40. Outline G.bearChild(x, y).
  function BearChild(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', b;
    if (o.highlight) s += ring(x, F, 22, 22);
    s += '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + D.Person({ x: x, y: y, shirt: o.shirt || 'yellow', skin: o.skin || 'light', hair: o.hair || '#c9803c', bun: true, face: 'right', sad: o.sad, hold: 'none' });
    if (o.bear) { b = [x + 2, y + 15]; s += '<circle cx="' + n(b[0] - 7) + '" cy="' + n(b[1] - 17) + '" r="4" fill="#c98a4b" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(b[0] + 7) + '" cy="' + n(b[1] - 17) + '" r="4" fill="#c98a4b" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] + 3) + '" rx="10" ry="9.5" fill="#c98a4b" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 11) + '" r="9" fill="#dca268" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(b[0] - 3) + '" cy="' + n(b[1] - 12) + '" r="1.3" fill="' + INK + '"/><circle cx="' + n(b[0] + 3) + '" cy="' + n(b[1] - 12) + '" r="1.3" fill="' + INK + '"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 8) + '" rx="2" ry="1.4" fill="' + INK + '"/><path d="M' + P([b[0] - 13, b[1] + 1]) + ' q6,6 12,3" fill="none" stroke="' + INK + '" stroke-width="7" stroke-linecap="round"/><path d="M' + P([b[0] - 13, b[1] + 1]) + ' q6,6 12,3" fill="none" stroke="#ffe08a" stroke-width="4.4" stroke-linecap="round"/>'; }
    s += '</g>';
    return wrapG('ido-bearchild', s, o);
  }
  G.bearChild = function (x, y) { return { x: x, y: y + 2, a: 24, t: 38, hu: 16, hv: 16 }; };
  // end BearChild

  // The catalog of this course: the things above, and what each thing of library.js stands for in the JVM lessons.
  var JVM_CATALOG = [
    { name: 'Tally', geo: 'tally', what: 'a paper tally with its total: one shared variable (a counter, a balance, a list of records)' },
    { name: 'Pen', geo: 'pen', what: 'one pen in a holder: a lock (state in | out); the packet "mine" is the pen on its way to a thread' },
    { name: 'Till', geo: 'till', what: 'a cash register: the own work of one thread, next to its cashier' },
    { name: 'Cabinet', geo: 'cabinet', what: 'a filing cabinet with three drawers: the heap, the store that all threads share (open: the drawer that is out)' },
    { name: 'Adder', geo: 'adder', what: 'an adding machine: a core of the processor, which a thread needs while it works' },
    { name: 'Cook', geo: 'cook', what: 'a cook with a white hat behind a stove or a chopping board: a worker thread (state idle | work, order: the task that it runs, note: an interrupt)' },
    { name: 'Rail', geo: 'rail', what: 'a kitchen rail with order tickets: the work queue of a pool (orders, slots: its capacity, closed: the pool takes no new task; a red ticket is a poison pill)' },
    { name: 'Waiter', geo: 'waiter', what: 'a waiter with an apron, or the manager with a tie (manager: true): the code that sends tasks to a pool, or that closes the pool' },
    { name: 'MailDesk', geo: 'mailDesk', what: 'the desk of one clerk, with a place for a note: the interrupt flag of a thread (note: a short text, or none)' },
    { name: 'LetterTray', geo: 'letterTray', what: 'a tray with letters: the work that waits for a thread, an outbox (letters: 0 to 3)' },
    { name: 'PostBox', geo: 'postBox', what: 'a post box: the place where finished work goes, a broker or a remote service' },
    { name: 'AlarmClock', geo: 'alarmClock', what: 'an alarm clock: the end of a timed wait, a sleep or a timeout (ringing: true)' },
    { name: 'GlassVault', geo: 'glassVault', what: 'a vault with glass walls, one door, one key on a hook and a balance book: shared data behind a monitor (key in | out, book: a short value)' },
    { name: 'Bin', geo: 'bin', what: 'an open waste bin (ticket: the order in it): work that a pool drops with no error' },
    { name: 'Bell', geo: 'bell', what: 'a brass bell on a post: a signal to threads that wait, notify or notifyAll (ringing: true)' },
    { name: 'Bench', geo: 'bench', what: 'a bench with the people who sit on it: the wait set of a monitor (sit: a list of cook | waiter)' },
    { name: 'Oven', geo: 'oven', what: 'an oven with ten places: a slow service or a connection pool that a thread waits for (dishes: how many are inside, count: a number on the display, limit: a bulkhead)' },
    { name: 'Chef', geo: 'chef', what: 'a cook with no station, on the same floor level as Waiter: a consumer thread next to its producers' },
    { name: 'OrderScreen', geo: 'orderScreen', what: 'the screen of a takeaway counter: a Future and its state (ticket, word, tone)' },
    { name: 'Hob', geo: 'hob', what: 'a hob with six places: the coroutines of one thread (pots: a list of boil | still | burnt), and the timer that resumes them (timer: set | ring)' },
    { name: 'RecipeBook', geo: 'recipeBook', what: 'an open recipe book with a red bookmark: a suspend function and its continuation (mark: the number of the next step)' },
    { name: 'Telephone', geo: 'telephone', what: 'a telephone on a small table: a call to a library or a slow service, and its callback (state down | ring | up)' },
    { name: 'Stall', geo: 'stall', what: 'a market stall with a striped awning: a slow service that answers later (answer: true, closed: the call fails)' },
    { name: 'DinnerTable', geo: 'dinnerTable', what: 'a table with the plates of one course: a scope that ends when each child is done (plates: empty | full | cover), or the place of a cancel (note)' },
    { name: 'Trolley', geo: 'trolley', what: 'a serving trolley with three places: a node of the job tree that waits for its children (dishes: cover or empty, off: cancelled)' },
    { name: 'Burner', geo: 'burner', what: 'a small stove with one pot: one coroutine, a child in the job tree (state on | off | burnt | done)' },
    { name: 'House', geo: 'house', what: 'the house of a neighbour: work outside the job tree, GlobalScope (smoke: it still works)' },
    { name: 'HelperRow', geo: 'helperRow', what: 'three helpers behind a counter with cutting boards, or on a bench: the threads of a dispatcher (place: boards | bench, people: chop | wait | idle, limit: the number on its sign)' },
    { name: 'FrontDoor', geo: 'frontDoor', what: 'a front door with a mat: the place where a slow answer comes in (open, parcel)' },
    { name: 'NotedDish', geo: 'notedDish', what: 'a dish with a paper note: a coroutine and its context (note: a short word)' },
    { name: 'LentilTable', geo: 'lentilTable', what: 'a helper with a sack of lentils: a long calculation with no pause, which hears a cancel only at a check (sack: full | half | empty, stones: 0 to 5)' },
    { name: 'BakeTray', geo: 'bakeTray', what: 'a baking tray: one child of a scope with a result of its own (what: cookies | scones | muffins | cake, state: baking | baked | burnt | stopped)' },
    { name: 'Car', geo: 'car', what: 'a small car with a load: a thread that wants two locks, one after the other (mat, dir: 1 | -1, load: bread | fish)' },
    { name: 'Bridge', geo: 'bridge', what: 'a bridge with one lane, in two halves: two locks (north, south: the car that holds a half, numbers: the order of the locks)' },
    { name: 'KeyRack', geo: 'keyRack', what: 'a board with one or two keys on hooks: the locks that a thread takes before it starts (keys: a short text, or an empty hook)' },
    { name: 'ReadingRoom', geo: 'readingRoom', what: 'a room of a library with a table: shared data behind a read-write lock (readers: 0 to 8, keeper: the writer alone, sign: the stamp on the door, closed)' },
    { name: 'BookCart', geo: 'bookCart', what: 'a cart for books that come back: a bounded buffer (books: 0 to 3, slots: 1 to 3)' },
    { name: 'BidBoard', geo: 'bidBoard', what: 'a blackboard with one number: an atomic variable (value, stamp, bad)' },
    { name: 'Bidder', geo: 'bidder', what: 'a person with a numbered paddle: a thread that wants to write its value (bid)' },
    { name: 'PictureStack', geo: 'pictureStack', what: 'framed pictures, one on the other: a stack of nodes behind one reference (list: the letters, the top one first)' },
    { name: 'CardCabinet', geo: 'cardCabinet', what: 'a wide cabinet with six drawers of cards: a hash map and its bins (open: a list of [drawer, text])' },
    { name: 'WallBoard', geo: 'wallBoard', what: 'a white board with up to four lines: data that many threads read and few write (rows, torn: in the middle of a change)' },
    { name: 'CountGate', geo: 'countGate', what: 'a wide door with a number over it: a CountDownLatch or a CyclicBarrier (count, open)' },
    { name: 'Balcony', geo: 'balcony', what: 'a balcony with people and a limit: a service that accepts only some calls at one time (people: 0 to 8, limit, crack: too many)' },
    { name: 'TokenRack', geo: 'tokenRack', what: 'a board with round tokens on hooks: a Semaphore and its permits (tokens: 0 to 8)' },
    { name: 'RoundTable', geo: 'roundTable', what: 'a round table with five people and five chopsticks: five threads and five locks (hold, eat, seats, numbers)' },
    { name: 'Crowd', geo: 'crowd', what: 'people who stand close together: many threads that come at the same time (people: 1 to 8)' },
    { name: 'ServiceDesk', geo: 'serviceDesk', what: 'a counter with a clerk and a sign: a thread with its own work, or the code under test (sign, bad, clerk, sleep)' },
    { name: 'Lighthouse', geo: 'lighthouse', what: 'a lighthouse with a fog horn: a repeating task of a scheduler (horn: quiet | sound | stuck, lamp)' },
    { name: 'Ship', geo: 'ship', what: 'a small ship on the water: the code that depends on a signal, or a thing that arrives one time (mat, load)' },
    { name: 'Piano', geo: 'piano', what: 'a piano with a price label: a CompletableFuture and its value (label, tone: wait | ok | bad)' },
    { name: 'CampFire', geo: 'campFire', what: 'a camp fire with a grill: the first step of a pipeline, which can throw (meat: ok | burnt | none)' },
    { name: 'CountTable', geo: 'countTable', what: 'a table with a person and a stack of bundles, the largest one at the bottom: a worker of a ForkJoinPool and its deque (stack, work)' },
    { name: 'BallotBox', geo: 'ballotBox', what: 'a box with votes: the data that a job splits (big)' },
    { name: 'Washer', geo: 'washer', what: 'a washing machine: the work of a pool (state: off | run | bad)' },
    { name: 'Basket', geo: 'basket', what: 'a laundry basket with an order ticket: one task with its context, the request id (tag, bad, empty, n: more baskets behind it)' },
    { name: 'Typist', geo: 'typist', what: 'a person behind a table with a typewriter: the collector of a flow (lines, torn, person)' },
    { name: 'FloorLamp', geo: 'floorLamp', what: 'a lamp on a long foot: the code that runs at each end (on)' },
    { name: 'BeachFlag', geo: 'beachFlag', what: 'a flag on a mast: a StateFlow, which has one value at each point in time (color, box)' },
    { name: 'Horn', geo: 'horn', what: 'a loudspeaker on a post: a SharedFlow, which gives an event to the listeners of that time (on)' },
    { name: 'Visitor', geo: 'visitor', what: 'a person whose name can be over the head, also with a cap (cap, and all the options of Person)' },
    { name: 'FlowerShelf', geo: 'flowerShelf', what: 'a shelf with places for flowers: a channel with its capacity (places, full, closed)' },
    { name: 'Van', geo: 'van', what: 'a delivery van: the caller that waits for the full result (load)' },
    { name: 'TheatreStage', geo: 'theatreStage', what: 'a theatre stage with curtains: a test in its test scope (open, crown)' },
    { name: 'FogMachine', geo: 'fogMachine', what: 'a machine that blows fog: a coroutine that never ends (on)' },
    { name: 'Bicycle', geo: 'bicycle', what: 'a bicycle on a stand: the job that the code must end (wheel, flag)' },
    { name: 'PackDesk', geo: 'packDesk', what: 'a person behind a packing table with a notepad: a worker thread in a loop, its register and its store buffer (pad, boxes, tray, water)' },
    { name: 'Nurse', geo: 'nurse', what: 'a nurse with a clipboard: a thread and the value that it sees (note, sleep)' },
    { name: 'DrugCabinet', geo: 'drugCabinet', what: 'a steel cabinet with a lock and a lamp: a lock that two threads share, or a volatile flag (open, sheets, lamp)' },
    { name: 'SickBed', geo: 'sickBed', what: 'a hospital bed with a child: the code that needs a correct value (bad, empty)' },
    { name: 'SignalLamp', geo: 'signalLamp', what: 'a lamp on a post: a flag that two threads use (on, fresh: a new lamp is a volatile field)' },
    { name: 'Tiger', geo: 'tiger', what: 'a tiger with its keeper: work that must not run next to a second thread (keeper)' },
    { name: 'ZooTrain', geo: 'zooTrain', what: 'a small train with four seats: a limit that needs a check and a write as one step (people: 0 to 5)' },
    { name: 'Plane', geo: 'plane', what: 'a small plane: the code that uses a shared object (fly)' },
    { name: 'PassBox', geo: 'passBox', what: 'a hatch between two rooms: the field through which one thread gives an object to another one (folder, seal: volatile)' },
    { name: 'FlightFolder', geo: 'flightFolder', what: 'an open folder with four pages: an object and its fields, as one thread sees them (pages, glue: final fields)' },
    { name: 'CaveDoor', geo: 'caveDoor', what: 'the door of a show cave: a value that the program builds at its first use (open, light, sign, stone, blocked)' },
    { name: 'Parcel', geo: 'parcel', what: 'a parcel with a label: one write, and the label is its access mode (label, tone, empty)' },
    { name: 'Taxi', geo: 'taxi', what: 'one to three taxis: a platform thread that carries one request (n, rider, wait)' },
    { name: 'RideCard', geo: 'rideCard', what: 'a card with three stops: a virtual thread, which keeps its place in the code (name, done, n)' },
    { name: 'TaxiRow', geo: 'taxiRow', what: 'three taxis side by side: a pool of platform threads (the options of Taxi)' },
    { name: 'DoctorHouse', geo: 'doctorHouse', what: 'the house of a doctor: a slow service that each request waits for' },
    { name: 'SalonChair', geo: 'salonChair', what: 'a chair of a hair salon with a customer: a task that a carrier works on (state, empty)' },
    { name: 'Lake', geo: 'lake', what: 'a lake with rowing boats: a resource with a limit, such as a database (boats, crash)' },
    { name: 'VestRack', geo: 'vestRack', what: 'hooks with life vests: a Semaphore, and each vest is one permit (vests, extra)' },
    { name: 'Pet', geo: 'pet', what: 'a dog or a cat: a virtual thread that needs its carrier (pet, hurt, tag)' },
    { name: 'VetTable', geo: 'vetTable', what: 'the table of an animal doctor with a pet on it: the code inside a lock (pet, tag)' },
    { name: 'Vet', geo: 'vet', what: 'a person in a white coat: the one carrier that all virtual threads share (tag)' },
    { name: 'Mountain', geo: 'mountain', what: 'a high mountain: one long task on its way (climber, storm, flag)' },
    { name: 'Helicopter', geo: 'helicopter', what: 'a rescue helicopter: the job that starts only when each check is good (fly)' },
    { name: 'SnowSeat', geo: 'snowSeat', what: 'a hiker in the snow: the request that waits for its answer (warm)' },
    { name: 'CupTable', geo: 'cupTable', what: 'a person with a clay cup on a small table: one request, from its start to its result (cup)' },
    { name: 'CupShelf', geo: 'cupShelf', what: 'a shelf with clay cups that wait: the line of requests in front of a semaphore (cups)' },
    { name: 'Kiln', geo: 'kiln', what: 'a brick oven for clay cups with ten places: a resource with a limit, such as a connection pool (cups, count)' },
    { name: 'TokenBoard', geo: 'tokenBoard', what: 'a board with ten hooks and tokens: a semaphore with ten permits (tokens)' },
    { name: 'ShoeStore', geo: 'shoeStore', what: 'the shelf of a store room with shoe boxes: the values that a producer can still give (boxes: 0 to 9, dark)' },
    { name: 'ShoeSeat', geo: 'shoeSeat', what: 'a customer on a stool in a shoe shop: the collector of a flow, one value at a time (shoes, box)' },
    { name: 'DressRack', geo: 'dressRack', what: 'a rack with dresses: the values that a producer can still give (dresses: 0 to 4)' },
    { name: 'CurtainDoor', geo: 'curtainDoor', what: 'a door with a red curtain and a guard: the checker before the collector of a flow (guard, open)' },
    { name: 'ShowSeat', geo: 'showSeat', what: 'a guest on a golden chair with a card: a collector that likes a value, refuses it or wants no more (card: yes | no | end, gone)' },
    { name: 'WallHatch', geo: 'wallHatch', what: 'a wall with a hatch and a shelf: the channel between two coroutines (items: 0 to 6, sign: the places, shut)' },
    { name: 'NoteReader', geo: 'noteReader', what: 'a person at a high desk who reads papers: a slow producer (papers: 0 to 4)' },
    { name: 'SushiBelt', geo: 'sushiBelt', what: 'a belt with plates of sushi: the channel of a buffer with its places (plates: 0 to 10, places: 10 or 1, sign)' },
    { name: 'BarGuest', geo: 'barGuest', what: 'a guest on a stool with a small table: the collector behind a buffer (phone, plate, half, wipe)' },
    { name: 'LiftRow', geo: 'liftRow', what: 'four car lifts: the lanes of flatMapMerge (cars: 0 to 4, bad: the car that fails)' },
    { name: 'CarQueue', geo: 'carQueue', what: 'cars that wait in a line: the values of an outer flow (cars: 0 to 3)' },
    { name: 'CallDesk', geo: 'callDesk', what: 'a desk with a telephone and a person: the operators of a flow between upstream and collector (talk, ring, person: false)' },
    { name: 'TowTruck', geo: 'towTruck', what: 'a tow truck: the remote service that a flow calls (load: 0 to 5 boxes, mat)' },
    { name: 'FuelPump', geo: 'fuelPump', what: 'two petrol pumps: the place of a story' },
    { name: 'Train', geo: 'train', what: 'an engine and one coach on a track: the place of a story' },
    { name: 'Volcano', geo: 'volcano', what: 'a volcano with a sensor on its side: the library that calls a listener (smoke: 0 to 3, signal, lava, toy: a model for a test)' },
    { name: 'Village', geo: 'village', what: 'three small houses and a church tower: the user of the result (lit)' },
    { name: 'AppleMachine', geo: 'appleMachine', what: 'a machine that picks apples, with its driver: a fast producer, the publisher (apples: 0 to 3, stop)' },
    { name: 'AppleHeap', geo: 'appleHeap', what: 'apples in a heap or in a crate: the queue between producer and consumer (size: 0 to 4, crate, apples, lost, sign)' },
    { name: 'AppleTree', geo: 'appleTree', what: 'an apple tree: the place of a story' },
    { name: 'ApplePacker', geo: 'applePacker', what: 'a person who packs apples: a slow consumer, the subscriber (apples: 0 to 6, card)' },
    { name: 'TailorTable', geo: 'tailorTable', what: 'a person with a sewing machine: the source of a Reactor chain (work)' },
    { name: 'SuitStand', geo: 'suitStand', what: 'a suit on a stand: the value that a chain gives (suits: 0 to 2, gold)' },
    { name: 'ClothShelf', geo: 'clothShelf', what: 'rolls of cloth: the data that the source needs (rolls: 0 to 5)' },
    { name: 'OrderPaper', geo: 'orderPaper', what: 'an order form on a stand: a Mono or a Flux before somebody subscribes (lines: 0 to 4, signed, gold, copy)' },
    { name: 'PhotoPile', geo: 'photoPile', what: 'photographs on a table: the items of a stream before the work (photos: 0 to 5)' },
    { name: 'PrintRow', geo: 'printRow', what: 'four print machines: the inner publishers of flatMap (busy: 0 to 4, dark)' },
    { name: 'PhotoAlbum', geo: 'photoAlbum', what: 'an album with three places: an output where the order counts (pages, tickets, cover)' },
    { name: 'GoodsShelf', geo: 'goodsShelf', what: 'a stand with one kind of goods: one source of a combined stream (goods: honey, tea or card; items: 0 to 4, sign, broken)' },
    { name: 'GiftTable', geo: 'giftTable', what: 'a person with a gift basket: the operator that combines sources (honey, tea, card, ribbon, empty)' },
    { name: 'PrintPress', geo: 'printPress', what: 'a newspaper press: the work of a stream that can stop with an error (roll, run, stop)' },
    { name: 'PaperStore', geo: 'paperStore', what: 'the store of a paper mill: a service on a different computer (rolls: 0 to 3, shut, sign)' },
    { name: 'DeskRow', geo: 'deskRow', what: 'three front desks: the threads of the parallel scheduler (phone)' },
    { name: 'PhoneRoom', geo: 'phoneRoom', what: 'a back room with telephones: the boundedElastic scheduler (calls: 0 to 4, light)' },
    { name: 'FishTable', geo: 'fishTable', what: 'a person with a table of ice and fish: a subscriber that has room for some items only (fish: 0 to 4, over, sad)' },
    { name: 'FishBoxes', geo: 'fishBoxes', what: 'boxes of fish: a source that waits for requests, or a buffer in memory (boxes: 0 to 12, cold, smell)' },
    { name: 'StudioDesk', geo: 'studioDesk', what: 'a radio host at a desk with a microphone: a hot publisher or a sink (air, noise, record, sad)' },
    { name: 'RadioSet', geo: 'radioSet', what: 'a radio on a small table: a subscriber of a hot publisher (on, noise, mat)' },
    { name: 'CableBoard', geo: 'cableBoard', what: 'a board with four cables: the operators of a chain, and the checkpoint that names one (tags, bad)' },
    { name: 'BoxHall', geo: 'boxHall', what: 'the floor of a warehouse with boxes: the heap with its objects (boxes: 0 to 16, gaps, small, full)' },
    { name: 'BigBox', geo: 'bigBox', what: 'one open box with a label: one object with its header, fields and gap (label, goods, gap, tag)' },
    { name: 'PlanRoom', geo: 'planRoom', what: 'a cabinet with paper plans: metaspace (plans: 0 to 8)' },
    { name: 'VineRow', geo: 'vineRow', what: 'a row of vines: the code that makes new objects (grapes: 0 to 6)' },
    { name: 'PickerTeam', geo: 'pickerTeam', what: 'three people who pick grapes: threads that allocate, each with its own buffer (baskets, fill)' },
    { name: 'GrapeTub', geo: 'grapeTub', what: 'a large tub for all the grapes: eden, shared by all threads (level: 0 to 4)' },
    { name: 'GrapeScale', geo: 'grapeScale', what: 'a person with a scale: the counter of allocated bytes (value, grapes)' },
    { name: 'GrapeCrate', geo: 'grapeCrate', what: 'a crate of grapes, loose or each in a gift box: primitive values, or boxed objects (wrapped, full)' },
    { name: 'Pier', geo: 'pier', what: 'a pier with a harbour master: a GC root, where all paths start' },
    { name: 'SailBoat', geo: 'sailBoat', what: 'a small boat at its place: one object that a reference holds (gone, lamp, card, mat)' },
    { name: 'BoatRing', geo: 'boatRing', what: 'three boats tied in a ring: objects that no root can reach (gone)' },
    { name: 'SeedTray', geo: 'seedTray', what: 'a tray with young plants: eden or a survivor space (live, dead: 0 to 12)' },
    { name: 'GreenHouse', geo: 'greenHouse', what: 'a glass house: the old generation (plants: 0 to 6, flags: the marked cards)' },
    { name: 'FloorPlots', geo: 'floorPlots', what: 'a floor of squares: the regions of G1 (list, rows)' },
    { name: 'Shopper', geo: 'shopper', what: 'a person with a cart and a note: a thread with a reference (sticker, milk, sad)' },
    { name: 'ShopDoor', geo: 'shopDoor', what: 'the door of a shop: the pause of a collection (closed)' },
    { name: 'ShopShelf', geo: 'shopShelf', what: 'a supermarket shelf: an object and the address where it is now (goods, sign)' },
    { name: 'ShelfCrew', geo: 'shelfCrew', what: 'two people who move a shelf: a collector that moves objects (load, shirt)' },
    { name: 'CircusTent', geo: 'circusTent', what: 'a circus tent: the heap and the program in it (dark: the show stops, boxes, size)' },
    { name: 'LogStand', geo: 'logStand', what: 'a large open book on a stand: the GC log (lines, red, books)' },
    { name: 'TentField', geo: 'tentField', what: 'a rented field with a fence: the memory limit of a container (tent, wagons, over, guard, closed)' },
    { name: 'LostShelf', geo: 'lostShelf', what: 'a shelf with lost things: the heap with its objects (fill: 0 to 12, bear)' },
    { name: 'NameList', geo: 'nameList', what: 'a paper list on a board: a static map, the root that holds the objects (lines, limit, hot)' },
    { name: 'LockerWall', geo: 'lockerWall', what: 'six lockers: memory outside the heap (used, one: an arena)' },
    { name: 'BearChild', geo: 'bearChild', what: 'a child with or without a toy bear: a request that needs one object (bear, sad)' }
  ];
  Object.assign(D, { Tally: Tally, Pen: Pen, Till: Till, Cabinet: Cabinet, Adder: Adder, Cook: Cook, Rail: Rail, Waiter: Waiter, MailDesk: MailDesk, LetterTray: LetterTray, PostBox: PostBox, AlarmClock: AlarmClock, GlassVault: GlassVault, Bin: Bin, Bell: Bell, Bench: Bench, Oven: Oven, Chef: Chef, OrderScreen: OrderScreen, Hob: Hob, RecipeBook: RecipeBook, Telephone: Telephone, Stall: Stall, DinnerTable: DinnerTable, Trolley: Trolley, Burner: Burner, House: House, HelperRow: HelperRow, FrontDoor: FrontDoor, NotedDish: NotedDish, LentilTable: LentilTable, BakeTray: BakeTray,
    Car: Car, Bridge: Bridge, KeyRack: KeyRack, ReadingRoom: ReadingRoom, BookCart: BookCart, BidBoard: BidBoard, Bidder: Bidder, PictureStack: PictureStack, CardCabinet: CardCabinet, WallBoard: WallBoard, CountGate: CountGate, Balcony: Balcony, TokenRack: TokenRack, RoundTable: RoundTable, Crowd: Crowd, ServiceDesk: ServiceDesk,
    Lighthouse: Lighthouse, Ship: Ship,
    Piano: Piano,
    CampFire: CampFire,
    CountTable: CountTable, BallotBox: BallotBox,
    Washer: Washer, Basket: Basket,
    Typist: Typist, FloorLamp: FloorLamp,
    BeachFlag: BeachFlag, Horn: Horn,
    Visitor: Visitor,
    FlowerShelf: FlowerShelf, Van: Van,
    TheatreStage: TheatreStage, FogMachine: FogMachine,
    Bicycle: Bicycle,
    PackDesk: PackDesk,
    Nurse: Nurse,
    DrugCabinet: DrugCabinet,
    SickBed: SickBed,
    SignalLamp: SignalLamp,
    Tiger: Tiger,
    ZooTrain: ZooTrain,
    Plane: Plane,
    PassBox: PassBox,
    FlightFolder: FlightFolder,
    CaveDoor: CaveDoor,
    Parcel: Parcel,
    Taxi: Taxi,
    RideCard: RideCard,
    TaxiRow: TaxiRow,
    DoctorHouse: DoctorHouse,
    SalonChair: SalonChair,
    Lake: Lake,
    VestRack: VestRack,
    Pet: Pet,
    VetTable: VetTable,
    Vet: Vet,
    Mountain: Mountain,
    Helicopter: Helicopter,
    SnowSeat: SnowSeat,
    CupTable: CupTable,
    CupShelf: CupShelf,
    Kiln: Kiln,
    TokenBoard: TokenBoard,
    ShoeStore: ShoeStore,
    ShoeSeat: ShoeSeat,
    DressRack: DressRack,
    CurtainDoor: CurtainDoor,
    ShowSeat: ShowSeat,
    WallHatch: WallHatch,
    NoteReader: NoteReader,
    SushiBelt: SushiBelt,
    BarGuest: BarGuest,
    LiftRow: LiftRow,
    CarQueue: CarQueue,
    CallDesk: CallDesk,
    TowTruck: TowTruck,
    FuelPump: FuelPump,
    Train: Train,
    Volcano: Volcano,
    Village: Village,
    AppleMachine: AppleMachine,
    AppleHeap: AppleHeap,
    AppleTree: AppleTree,
    ApplePacker: ApplePacker,
    TailorTable: TailorTable,
    SuitStand: SuitStand,
    ClothShelf: ClothShelf,
    OrderPaper: OrderPaper,
    PhotoPile: PhotoPile,
    PrintRow: PrintRow,
    PhotoAlbum: PhotoAlbum,
    GoodsShelf: GoodsShelf,
    GiftTable: GiftTable,
    PrintPress: PrintPress,
    PaperStore: PaperStore,
    DeskRow: DeskRow,
    PhoneRoom: PhoneRoom,
    FishTable: FishTable,
    FishBoxes: FishBoxes,
    StudioDesk: StudioDesk,
    RadioSet: RadioSet,
    CableBoard: CableBoard,
    BoxHall: BoxHall,
    BigBox: BigBox,
    PlanRoom: PlanRoom,
    VineRow: VineRow,
    PickerTeam: PickerTeam,
    GrapeTub: GrapeTub,
    GrapeScale: GrapeScale,
    GrapeCrate: GrapeCrate,
    Pier: Pier,
    SailBoat: SailBoat,
    BoatRing: BoatRing,
    SeedTray: SeedTray,
    GreenHouse: GreenHouse,
    FloorPlots: FloorPlots,
    Shopper: Shopper,
    ShopDoor: ShopDoor,
    ShopShelf: ShopShelf,
    ShelfCrew: ShelfCrew,
    CircusTent: CircusTent,
    LogStand: LogStand,
    TentField: TentField,
    LostShelf: LostShelf,
    NameList: NameList,
    LockerWall: LockerWall,
    BearChild: BearChild });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
