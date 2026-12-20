/* ---- Systems from Zero · things for the lesson stage (the os lessons os-05 to os-08) ----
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
  var CHROME = { top: '#e6e9ef', side: '#a9b2bf' }, WHITE = { top: '#fbfbfa', side: '#dcdcd8' };
  function puff(c, k, fill, op) { return '<path d="M' + P([c[0] - 7 * k, c[1]]) + ' a' + 5 * k + ',' + 4.6 * k + ' 0 0 1 ' + 4 * k + ',-' + 6 * k + ' a' + 5.6 * k + ',' + 5.4 * k + ' 0 0 1 ' + 9 * k + ',-' + 1 * k + ' a' + 4.6 * k + ',' + 4.4 * k + ' 0 0 1 ' + 2 * k + ',' + 8.6 * k + ' Z" fill="' + fill + '" fill-opacity="' + (op || .9) + '" stroke="' + INK + '" stroke-width="1" stroke-opacity=".55"/>'; }
  function flame(c, k) { return shape('M' + P([c[0], c[1]]) + ' q' + (-7 * k) + ',' + (-6 * k) + ' ' + (-2 * k) + ',' + (-15 * k) + ' q' + (1 * k) + ',' + (6 * k) + ' ' + (5 * k) + ',' + (5 * k) + ' q' + (1 * k) + ',' + (-6 * k) + ' ' + (4 * k) + ',' + (-9 * k) + ' q' + (5 * k) + ',' + (11 * k) + ' ' + (-7 * k) + ',' + (19 * k) + ' Z', '#f39a3c', 1.1) + shape('M' + P([c[0], c[1] - 1]) + ' q' + (-3 * k) + ',' + (-4 * k) + ' 0,' + (-8 * k) + ' q' + (3 * k) + ',' + (4 * k) + ' 0,' + (8 * k) + ' Z', '#ffd45e', .8); }
  // begin HotelRooms
  // HotelRooms: the wing of a hotel with two floors and three doors on each floor, a number on each door. In this course:
  // the frames of RAM; a door with its lamp on is a room that is made up (a page in RAM), a plain door is a room that
  // nobody uses yet (os-06, the hotel of tour groups).
  // o: rooms (a list of 6 short texts, 3 characters at most, the top floor first, left to right), ready (a list of
  //    indices of rooms that are made up; the door is yellow), hot (an index: that door is red, a room that is wrong),
  //    highlight, enter, dim. Its front is along U; floor at y + 66. Outline G.hotelRooms(x, y).
  var HotelRooms = made('hotelrooms', 'hotelRooms', 66, 50, 16, 62, 66, function (o, x, F) {
    var R = o.rooms || ['101', '102', '103', '201', '202', '203'], ready = o.ready || [], g = '', i;
    g += line('M-50,31 H50', 1.2, INK, .5);                                           // the line between the two floors
    for (i = 0; i < 6; i++) {
      var cx = -32 + (i % 3) * 32, y0 = i < 3 ? 6 : 37, on = ready.indexOf(i) >= 0, bad = o.hot === i;
      g += rect(cx - 13, y0, 26, 22, bad ? '#f8d5cf' : on ? '#ffe08a' : '#e3e7ee', 1.6, bad ? 1.6 : 1.2);
      if (R[i] != null && R[i] !== '') g += txt(cx, y0 + 16, R[i], 12.6, { weight: 800, max: 23 });
    }
    var s = bx(x, F, 0, 0, 0, 50, 16, 62, WALL, g);
    s += bx(x, F, 0, 0, 62, 53, 19, 4, { top: '#c98a5a', side: '#a86c42' });          // the flat roof
    return s;
  });
  // end HotelRooms

  var SFZ_OS_CATALOG = [
    { name: 'HotelRooms', geo: 'hotelRooms', what: 'the wing of a hotel with two floors of three numbered doors: the frames of RAM, and a door with its lamp on is a room that is made up (rooms, ready, hot)' }
  ];
  Object.assign(D, { HotelRooms: HotelRooms });
  SFZ_OS_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
