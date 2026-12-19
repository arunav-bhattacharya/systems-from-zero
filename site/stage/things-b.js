/* ---- JVM Workbench · more things for the lesson stage: the stories of io, gen and cap1 ----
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

  // a person with the feet at p, k times the usual size; a name: "over" a thing needs no person at the back edge
  function man(p, o, k) {
    k = k || 1; var a = Object.assign({ shirt: 'blue', skin: 'mid', hair: '#3b2a20', face: 'left', hold: 'none' }, o); delete a.highlight; delete a.enter; delete a.dim; delete a.id; a.x = p[0]; a.y = p[1] - 40;
    return '<g transform="translate(' + P(p) + ') scale(' + k + ') translate(' + P([-p[0], -p[1]]) + ')">' + D.Person(a) + '</g>';
  }
  // the options of a person that a thing passes on
  function who(o, d) { var r = {}; ['shirt', 'skin', 'hair', 'bun', 'glasses', 'face', 'sad'].forEach(function (k) { var v = o[k] != null ? o[k] : (d || {})[k]; if (v != null) r[k] = v; }); return r; }
  // thing: a small piece of fruit or a different thing; its middle is at p, r is about its half width
  function thing(p, kind, r) {
    r = r || 6; var x = p[0], y = p[1], s = '', k = n(r);
    if (kind === 'apple') s = dot(p, r, '#e8574a', 1.2) + '<path d="M' + P([x, y - r + 1]) + ' q0,-4 3,-5" fill="none" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([x + 1, y - r]) + ' q5,-5 7,-1 q-3,3 -7,1 Z" fill="#7fae5b" stroke="' + INK + '" stroke-width=".9"/>';
    else if (kind === 'lemon') s = '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(r * 1.2) + '" ry="' + n(r * .8) + '" transform="rotate(-18 ' + P(p) + ')" fill="#f7d348" stroke="' + INK + '" stroke-width="1.2"/>';
    else if (kind === 'pear') s = '<path d="M' + P([x, y - r * 1.3]) + ' q' + n(r * .7) + ',' + n(r * .5) + ' ' + n(r) + ',' + n(r * 1.4) + ' q0,' + n(r) + ' -' + k + ',' + k + ' q-' + k + ',0 -' + k + ',-' + k + ' q' + n(r * .3) + ',-' + n(r * .9) + ' ' + k + ',-' + n(r * 1.4) + ' Z" fill="#a9cf72" stroke="' + INK + '" stroke-width="1.2"/>';
    else if (kind === 'note') s = '<path d="' + poly([[x - r * 1.1, y - r * .9], [x + r, y - r * 1.1], [x + r * 1.1, y + r * .8], [x - r, y + r]]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2"/>' + line([[x - r * .6, y - r * .3], [x + r * .6, y - r * .4]], 1.1) + line([[x - r * .5, y + r * .4], [x + r * .5, y + r * .3]], 1.1);
    else if (kind === 'hammer') s = line([[x - r, y + r], [x + r * .6, y - r * .6]], 4.2) + line([[x - r, y + r], [x + r * .6, y - r * .6]], 2.2, '#c98a4b') + line([[x - r * .2, y - r * 1.3], [x + r * 1.3, y + r * .2]], 6.4) + line([[x - r * .2, y - r * 1.3], [x + r * 1.3, y + r * .2]], 4, '#9aa5b5');
    else if (kind === 'stone') s = '<path d="M' + P([x - r, y + r * .6]) + ' l' + n(r * .4) + ',-' + n(r * 1.2) + ' l' + n(r * .9) + ',-' + n(r * .3) + ' l' + n(r * .7) + ',' + n(r * .8) + ' l0,' + n(r * .8) + ' Z" fill="#a7adb8" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    else if (kind === 'brown') s = dot(p, r, '#a5713f', 1.2) + dot([x - r * .3, y + r * .1], r * .3, '#7a4e2b', .3);
    else if (kind === 'empty') s = '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + k + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-dasharray="3 2.4"/>';
    return s;
  }
  // s at k times its size, about the floor point (x, F)
  function scaled(x, F, k, s) { return '<g transform="translate(' + P([x, F]) + ') scale(' + k + ') translate(' + P([-x, -F]) + ')">' + s + '</g>'; }
  function rect(x, y, w, h, f, o) { o = o || {}; return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (o.r == null ? 1.2 : o.r) + '" fill="' + f + '" stroke="' + (o.s || INK) + '" stroke-width="' + (o.w || 1.1) + '"' + NS + '/>'; }
  function flat(x, y, hu, hv, f, st) { return '<path d="' + poly([Q(x, y, -hu, -hv), Q(x, y, -hu, hv), Q(x, y, hu, hv), Q(x, y, hu, -hv)]) + '" fill="' + f + '" stroke="' + (st || INK) + '" stroke-width="1.4" stroke-linejoin="round"/>'; }
  function dot(p, r, f, w) { return '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="' + r + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (w || 1.1) + '"/>'; }
  function line(a, w, c) { return '<path d="M' + a.map(P).join(' L') + '" fill="none" stroke="' + (c || INK) + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
  var LAMP = '#ffd45e', DARKLAMP = '#b9b2a6', GREEN = { top: '#cfeab8', side: '#8fc07a' }, BLUE = { top: '#cde0f5', side: '#8fb3dc' }, STEEL = { top: '#e6e9ef', side: '#b9c0ca' }, RED = { top: '#f0796d', side: '#b84a40' }, SAND = { top: '#f6cd82', side: '#c98a2e' };

  // begin LightWall
  // LightWall: a wall with fifteen boxes and a lamp over each box. In this course: a selector and the sockets that it watches.
  // o: lit (a list of boxes, 0 to 14, from the upper left: the lamp is on), kind ('post' default: boxes with letters | 'cabin': doors of cabins),
  //    highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 76. Outline G.lightWall(x, y).
  function LightWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 4, h = 76, s = '', g = '', i, lit = o.lit || [], cab = o.kind === 'cabin';
    if (o.highlight) s += ring(x, y + h, hu + 7, 17);
    s += prism(x, y, hu, hv, h, cab ? { top: '#f4f8fb', side: '#a9c5e8' } : WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 15; i++) {
      var cx = -33.5 + (i % 5) * 16.7, cy = 4 + Math.floor(i / 5) * 23.5, on = lit.indexOf(i) >= 0;
      g += rect(cx - 6.6, cy + 7.5, 13.2, 13.5, cab ? '#fdfaf5' : '#6b4a2c') + (cab ? '<circle cx="' + n(cx + 3.6) + '" cy="' + n(cy + 14.5) + '" r="1.3" fill="' + INK + '"/>' : on ? rect(cx - 4.4, cy + 12, 8.8, 6.4, '#fff', { w: .9, r: .6 }) : '');
      if (on) g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 2.6) + '" r="6.4" fill="' + LAMP + '" opacity=".5"/>';
      g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 2.6) + '" r="3.1" fill="' + (on ? '#ffb300' : DARKLAMP) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    }
    return wrapG('ido-lightwall', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.lightWall = function (x, y) { return { x: x, y: y, a: 50, t: 76, hu: 42, hv: 6 }; };
  // end LightWall

  // begin ClerkRow
  // ClerkRow: clerks who stand side by side at small counters. In this course: the platform threads of a server, one for each customer.
  // o: n (0 to 8 clerks), idle (true: all of them wait, with a clock over each head), highlight, enter, dim.
  // (x, y) is the middle, 46 px over the floor. Outline G.clerkRow(x, y).
  function ClerkRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = o.n == null ? 4 : o.n, i, p, c, SH = ['green', 'green', 'green', 'green'], SK = ['light', 'deep', 'mid', 'light', 'mid', 'deep', 'light', 'mid'], HA = ['#3b2a20', '#2a211b', '#a5632f', '#8a8f99', '#5a3a24', '#2a211b', '#d9a441', '#3b2a20'];
    if (o.highlight) s += ring(x, F, 45, 27);
    for (i = 0; i < m; i++) {
      p = Q(x, F, (i % 4) * 22 - 33, i < 4 && m > 4 ? 15 : m > 4 ? -13 : 3); c = Q(p[0], p[1], 0, -8);
      s += man(p, { shirt: SH[i % 4], skin: SK[i], hair: HA[i], bun: i % 3 === 1 }, .72);
      s += prism(c[0], c[1] - 14, 8, 3.4, 14, WOOD, { shadow: false, sw: 1.2 });
      if (o.idle) s += dot([p[0] + 12, p[1] - 47], 5, '#fff', 1.2) + line([[p[0] + 12, p[1] - 50], [p[0] + 12, p[1] - 47], [p[0] + 14.4, p[1] - 46]], 1.2);
    }
    return wrapG('ido-clerkrow', '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.clerkRow = function (x, y) { return { x: x, y: y, a: 50, t: 46, hu: 38, hv: 20 }; };
  // end ClerkRow

  // begin EggTray
  // EggTray: a tray with sixteen places for eggs, on a small table, and a red peg that marks a place. In this course: a ByteBuffer with its position.
  // o: from, to (eggs are in the places from to to - 1), bad (true: the eggs are old and grey), mark (0 to 16: the place of the peg), two (a second group: [from, to]),
  //    highlight, enter, dim. The places go along U, eight in the back row and eight in the front row.
  // (x, y) is the top-face centre; floor at y + 28. Outline G.eggTray(x, y).
  function EggTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 45, hv = 15, s = '', i, c, a = o.from || 0, b = o.to || 0, t = o.two || [0, 0];
    if (o.highlight) s += ring(x, y + 28, hu + 7, hv + 9);
    [[-hu + 5, hv - 3], [hu - 5, hv - 3], [-hu + 5, -hv + 3], [hu - 5, -hv + 3]].forEach(function (q) { var e = Q(x, y + 8, q[0], q[1]); s += prism(e[0], e[1], 2.6, 2.6, 20, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 9, { top: '#d3dbe6', side: '#9fabbb' }, { sdy: 4, sw: 1.5 });
    function at(k) { return Q(x, y, -38.5 + (k % 8) * 11, k < 8 ? 7 : -7); }
    for (i = 0; i < 16; i++) { c = at(i); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="5" ry="2.9" fill="#8391a6" stroke="' + INK + '" stroke-width=".9"/>'; }
    for (i = 0; i < 16; i++) { if (!((i >= a && i < b) || (i >= t[0] && i < t[1]))) continue; c = at(i); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 5) + '" rx="4.6" ry="6" fill="' + (o.bad ? '#b7b0a4' : i % 3 ? '#fdf3e4' : '#f2cfa6') + '" stroke="' + INK + '" stroke-width="1.1"/>'; }
    if (o.mark != null) { c = o.mark > 15 ? Q(x, y, 49, -7) : at(o.mark); s += line([[c[0], c[1] + 1], [c[0], c[1] - 25]], 2.4) + '<path d="M' + P([c[0], c[1] - 26]) + ' l12,4.5 l-12,4.5 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; }
    return wrapG('ido-eggtray', s, o);
  }
  G.eggTray = function (x, y) { return { x: x, y: y, a: 56, t: 28, hu: 45, hv: 15 }; };
  // end EggTray

  // begin HenHouse
  // HenHouse: three small hen houses in a row, with a lamp on each roof. In this course: the channels that a selector watches.
  // o: lit (a list, 0 to 2: the lamp is on, eggs are ready), eggs (true: eggs in front of each lit house), shut (true: the farm gate in front is closed), highlight, enter, dim.
  // Long along U. (x, y) is the edge of the roofs; floor at y + 44. Outline G.henHouse(x, y).
  function HenHouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', i, c, lit = o.lit || [], M = [RED, { top: '#f6cd82', side: '#c98a2e' }, { top: '#9fd28f', side: '#5f9a55' }];
    if (o.highlight) s += ring(x, F, 49, 20);
    for (i = 0; i < 3; i++) {
      c = Q(x, F, -31 + i * 31, 0); var on = lit.indexOf(i) >= 0;
      s += prism(c[0], c[1] - 25, 11, 10, 25, { top: '#f3e2c0', side: '#d9b27a' }, { sdy: 3, sw: 1.3 });
      var r1 = Q(c[0], c[1] - 37, -12.5, 0), r2 = Q(c[0], c[1] - 37, 12.5, 0);
      s += '<path d="' + poly([Q(c[0], c[1] - 24, -12.5, 11.5), Q(c[0], c[1] - 24, 12.5, 11.5), r2, r1]) + '" fill="' + M[i].side + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="' + poly([Q(c[0], c[1] - 24, -12.5, -11.5), Q(c[0], c[1] - 24, 12.5, -11.5), r2, r1]) + '" fill="' + M[i].top + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      s += '<g transform="' + onLeft(c[0], c[1] - 25, 10) + '"><path d="M-5,25 v-11 a5,5 0 0 1 10,0 v11 Z" fill="#4a3728" stroke="' + INK + '" stroke-width="1.1"/></g>';
      var l = [(r1[0] + r2[0]) / 2, (r1[1] + r2[1]) / 2 - 7];
      s += line([[l[0], l[1] + 7], l], 2) + (on ? '<circle cx="' + n(l[0]) + '" cy="' + n(l[1]) + '" r="10" fill="' + LAMP + '" opacity=".5"/>' : '') + dot(l, 4.8, on ? '#ffb300' : DARKLAMP, 1.3);
      if (on && o.eggs !== false) [[-4, -17], [4, -17]].forEach(function (q) { var e = Q(c[0], c[1], q[0], q[1]); s += '<ellipse cx="' + n(e[0]) + '" cy="' + n(e[1] - 3) + '" rx="3.8" ry="4.8" fill="#fdf3e4" stroke="' + INK + '" stroke-width="1.1"/>'; });
    }
    return wrapG('ido-henhouse', scaled(x, F, 0.88, s), o);
  }
  G.henHouse = function (x, y) { return { x: x, y: y, a: 50, t: 44, hu: 38, hv: 11 }; };
  // end HenHouse

  // begin LoadTruck
  // LoadTruck: a truck with an open back and its load. In this course: the send buffer of a socket, or the client that takes the bytes.
  // o: load ('egg' | 'plank' | 'box'), fill (0 to 4), mat (the cab), shut (true: a red bar closes the back), highlight, enter, dim.
  // Long along U, the cab in front. (x, y) is the top of the load floor; floor at y + 36. Outline G.loadTruck(x, y).
  function LoadTruck(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', m = o.mat || BLUE, f = o.fill || 0, i, c, b = Q(x, F, -13, 0), cab = Q(x, F, 30, 0);
    if (o.highlight) s += ring(x, F, 49, 22);
    [[-34, -14], [2, -14], [30, -14]].forEach(function (q) { var w = Q(x, F, q[0], q[1]); s += ''; });
    s += prism(b[0], b[1] - 12, 30, 14, 6, STEEL, { sdy: 8, sw: 1.4 });
    var back = Q(b[0], b[1] - 12, 0, 13);
    s += prism(back[0], back[1] - 12, 30, 1.4, 12, m, { shadow: false, sw: 1.2 });
    if (o.load === 'plank') for (i = 0; i < f; i++) { c = Q(b[0], b[1] - 17 - i * 6, 0, 1); s += prism(c[0], c[1], 27, 8.5, 5, i % 2 ? WOOD : { top: '#f4dcb0', side: '#c99a5e' }, { shadow: false, sw: 1.2 }); }
    else for (i = 0; i < f; i++) {
      c = Q(b[0], b[1] - 13, -20 + i * 13.4, 1);
      s += prism(c[0], c[1] - 13, 5.8, 8.6, 13, o.load === 'egg' ? { top: '#d3dbe6', side: '#9fabbb' } : [WOOD, BLUE, WOOD, GREEN][i], { shadow: false, sw: 1.2 });
      if (o.load === 'egg') [-5, 0, 5].forEach(function (v) { var e = Q(c[0], c[1] - 13, 0, v); s += '<ellipse cx="' + n(e[0]) + '" cy="' + n(e[1] - 2.6) + '" rx="3.2" ry="4" fill="#fdf3e4" stroke="' + INK + '" stroke-width="1"/>'; });
      else s += line([Q(c[0], c[1] - 13, 0, 8.6), Q(c[0], c[1] - 13, 0, -8.6)], 2.2, '#a5713f');
    }
    var fr = Q(b[0], b[1] - 12, 0, -13); s += prism(fr[0], fr[1] - 6, 30, 1.4, 8, m, { shadow: false, sw: 1.2 });
    if (o.shut) { s += '<g transform="' + onLeft(fr[0], fr[1] - 6, 1.4) + '">' + rect(-11, -2, 22, 12, '#e5534b') + '<path d="M-6,4 h12" stroke="#fff" stroke-width="3"/></g>'; }
    s += prism(cab[0], cab[1] - 32, 12, 14, 27, m, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(cab[0], cab[1] - 32, 14) + '">' + rect(-8, 4, 16, 10, '#d6ecf5') + '</g><path d="' + poly([Q(cab[0], cab[1] - 28, 12, -11), Q(cab[0], cab[1] - 28, 12, 11), Q(cab[0], cab[1] - 17, 12, 11), Q(cab[0], cab[1] - 17, 12, -11)]) + '" fill="#d6ecf5" stroke="' + INK + '" stroke-width="1.1"/>';
    [-32, 3, 31].forEach(function (u) { var w = Q(x, F, u, -14.5); s += '<ellipse cx="' + n(w[0]) + '" cy="' + n(w[1] - 5) + '" rx="5.4" ry="6.4" fill="#343b57" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(w[0]) + '" cy="' + n(w[1] - 5) + '" rx="2.1" ry="2.6" fill="#c9d0da"/>'; });
    return wrapG('ido-loadtruck', scaled(x, F, 0.88, s), o);
  }
  G.loadTruck = function (x, y) { return { x: x, y: y, a: 44, t: 36, hu: 38, hv: 13 }; };
  // end LoadTruck

  // begin StationRow
  // StationRow: a long table with four stations: open the box, read the letter, wrap, repair. In this course: the handlers of a channel pipeline.
  // o: at (0 to 3: the doll lies at this station), doll ('hurt' | 'good'), late (true: the wrap station is after the repair station), signs (true: new signs on the stations), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 26. Outline G.stationRow(x, y).
  function StationRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 58, hv = 13, s = '', i, c, C = ['#f9c697', '#bcd3ef', '#c3e1b2', '#d9cbef'];
    if (o.highlight) s += ring(x, y + 26, hu + 7, hv + 8);
    s += prism(x, y, hu, hv, 26, WOOD, { sdy: 4, sw: 1.5 });
    var g = ''; for (i = 0; i < 4; i++) {
      var gx = -43.5 + i * 29; g += rect(gx - 11, 5, 22, 17, o.signs ? '#fff8d8' : C[i], { s: o.late && i === 3 ? '#c0392b' : INK, w: o.late && i === 3 ? 2.2 : 1.1 });
      g += [ '<path d="M' + (gx - 6) + ',11 l6,-3 l6,3 v7 h-12 Z" fill="#d6ab72" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + (gx - 6) + ',11 h12" stroke="' + INK + '" stroke-width="1"/>',
        rect(gx - 6, 9, 12, 9, '#fff', { w: 1, r: .6 }) + '<path d="M' + (gx - 6) + ',9 l6,5 l6,-5" fill="none" stroke="' + INK + '" stroke-width="1.1"/>',
        '<path d="M' + (gx - 6) + ',18 l11,-10" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/><path d="M' + (gx + 4) + ',9 q5,6 -3,9 q-6,2 -5,-3" fill="none" stroke="#c0392b" stroke-width="1.3"/>',
        '<path d="M' + (gx - 6) + ',9 h12 v9 h-12 Z M' + gx + ',9 v9" fill="#f3c0cc" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + gx + ',9 q-5,-4 -1,-4 q1,1 1,4 q0,-3 1,-4 q4,0 -1,4" fill="#e5534b" stroke="' + INK + '" stroke-width=".9"/>' ][o.late ? [0, 1, 2, 3][i] : [0, 1, 3, 2][i]];
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    for (i = 1; i < 4; i++) { s += line([Q(x, y, -58 + i * 29, hv), Q(x, y, -58 + i * 29, -hv)], 1, '#a5713f'); }
    if (o.at != null) { c = Q(x, y, -43.5 + o.at * 29, 0); s += doll(c, o.doll === 'good', .82); }
    return wrapG('ido-stationrow', scaled(x, y + 26, 0.88, s), o);
  }
  // a doll that sits at p: with a patch and one arm (hurt), or whole
  function doll(p, good, k) {
    var x = p[0], y = p[1], s = '';
    s += line([[x - 4, y - 2], [x - 9, y + 2]], 5.6) + line([[x + 4, y - 2], [x + 9, y + 2]], 5.6) + line([[x - 4, y - 2], [x - 9, y + 2]], 3.4, '#fbe6d4') + line([[x + 4, y - 2], [x + 9, y + 2]], 3.4, '#fbe6d4');
    s += '<path d="M' + P([x, y - 18]) + ' l9,16 h-18 Z" fill="#f08ba4" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += line([[x - 4, y - 13], [x - 11, y - 8]], 4.6) + line([[x - 4, y - 13], [x - 11, y - 8]], 2.6, '#fbe6d4');
    if (good) s += line([[x + 4, y - 13], [x + 11, y - 8]], 4.6) + line([[x + 4, y - 13], [x + 11, y - 8]], 2.6, '#fbe6d4');
    else s += line([[x + 12, y + 5], [x + 18, y + 2]], 4.6) + line([[x + 12, y + 5], [x + 18, y + 2]], 2.6, '#fbe6d4');
    s += dot([x - 8, y - 22], 4, '#d9a441', 1.1) + dot([x + 8, y - 22], 4, '#d9a441', 1.1) + dot([x, y - 23], 8, '#fbe6d4', 1.3) + '<path d="M' + P([x - 8, y - 24]) + ' a8,8 0 0 1 16,0 q-8,-4 -16,0 Z" fill="#d9a441" stroke="' + INK + '" stroke-width="1.1"/>' + dot([x - 2.6, y - 22], .9, INK, .4) + dot([x + 2.6, y - 22], .9, INK, .4);
    s += good ? '<path d="M' + P([x - 2.4, y - 19]) + ' q2.4,2 4.8,0" fill="none" stroke="' + INK + '" stroke-width="1"/>' : '<path d="M' + P([x - 2.4, y - 18]) + ' q2.4,-2 4.8,0" fill="none" stroke="' + INK + '" stroke-width="1"/>';
    return '<g transform="translate(' + P(p) + ') scale(' + (k || 1) + ') translate(' + P([-x, -y]) + ')">' + s + '</g>';
  }
  G.stationRow = function (x, y) { return { x: x, y: y, a: 58, t: 26, hu: 51, hv: 12 }; };
  // end StationRow

  // begin DollShelf
  // DollShelf: a bench with dolls that wait. In this course: the channels of one event loop.
  // o: n (0 to 4 dolls), good (true: they are whole), parts (true: the first doll is in pieces, in two open parcels), box (true: one very large box, with no end), highlight, enter, dim.
  // Long along U. (x, y) is 10 px over the bench; floor at y + 30. Outline G.dollShelf(x, y).
  function DollShelf(o) {
    o = o || {}; var x = o.x, y = o.y + 10, hu = 46, hv = 11, s = '', i, c, m = o.n == null ? 3 : o.n;
    if (o.highlight) s += ring(x, y + 20, hu + 4, hv + 4);
    s += prism(x, y, hu, hv, 20, o.mat || BLUE, { sdy: 4, sw: 1.5 });
    if (o.box) { c = Q(x, y, 0, 1); s += prism(c[0], c[1] - 36, 38, 9, 36, WOOD, { shadow: false, sw: 1.5 }) + '<g transform="' + onLeft(c[0], c[1] - 36, 9) + '"><path d="M-30,9 h22 M-30,16 h60 M-30,23 h60 M-30,30 h60" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.6" stroke-dasharray="7 4"/></g>'; }
    else if (o.parts) { [-24, 2, 27].forEach(function (u, j) { c = Q(x, y, u, 0); s += prism(c[0], c[1] - 11, 10, 7.6, 11, WOOD, { shadow: false, sw: 1.2 }) + flat(c[0], c[1] - 11, 8, 5.8, '#7a5230'); if (j === 0) s += dot([c[0], c[1] - 18], 7, '#fbe6d4', 1.2) + '<path d="M' + P([c[0] - 7, c[1] - 19]) + ' a7,7 0 0 1 14,0 q-7,-4 -14,0 Z" fill="#d9a441" stroke="' + INK + '" stroke-width="1"/>'; if (j === 1) s += '<path d="M' + P([c[0], c[1] - 24]) + ' l8,13 h-16 Z" fill="#f08ba4" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>'; if (j === 2) s += line([[c[0] - 4, c[1] - 11], [c[0] - 5, c[1] - 21]], 5) + line([[c[0] - 4, c[1] - 11], [c[0] - 5, c[1] - 21]], 3, '#fbe6d4') + line([[c[0] + 4, c[1] - 11], [c[0] + 5, c[1] - 19]], 5) + line([[c[0] + 4, c[1] - 11], [c[0] + 5, c[1] - 19]], 3, '#fbe6d4'); }); }
    else for (i = 0; i < m; i++) { c = Q(x, y, (i - (m - 1) / 2) * 23, 1); s += doll(c, o.good, .72); }
    return wrapG('ido-dollshelf', scaled(x, y + 20, 0.9, s), o);
  }
  G.dollShelf = function (x, y) { return { x: x, y: y, a: 50, t: 30, hu: 42, hv: 10 }; };
  // end DollShelf

  // begin TowerFlat
  // TowerFlat: a house with five floors and a small lift on its front. In this course: a slow client, at the end of the outbound buffer.
  // o: lift (0 to 5: the floor of the lift, default 0), box (true: a box is in the lift), home (true: light in the flat on the fifth floor), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge of the front; floor at y + 80. Outline G.towerFlat(x, y).
  function TowerFlat(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 14, h = 80, s = '', g = '', i, j, l = (o.lift || 0);
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, h, { top: '#f2d9c9', side: '#d99a7c' }, { sdy: 5, sw: 1.5 });
    for (i = 0; i < 5; i++) for (j = 0; j < 2; j++) g += rect(-22 + j * 15, 5 + i * 14.6, 9, 9, o.home && i === 0 ? LAMP : '#5d6579', { r: .6 });
    g += '<path d="M11,2 v76 M23,2 v76" stroke="' + INK + '" stroke-width="1.4"/>';
    var ly = 66 - l * 13; g += '<path d="M17,0 v' + n(ly) + '" stroke="' + INK + '" stroke-width="1"/>' + rect(10, ly, 14, 12, '#f5f0e6') + (o.box ? rect(12.6, ly + 3.6, 8.8, 7.4, '#d6ab72', { w: 1 }) + '<path d="M17,' + n(ly + 3.6) + ' v7.4" stroke="#a5713f" stroke-width="1.6"/>' : '');
    g += rect(-9, 66, 9, 14, '#7a5230', { r: .6 });
    return wrapG('ido-towerflat', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.towerFlat = function (x, y) { return { x: x, y: y, a: 41, t: 80, hu: 27, hv: 14 }; };
  // end TowerFlat

  // begin CrateStack
  // CrateStack: blue crates that a company lends, in three stacks. In this course: the memory of the allocator, which comes back when the count is 0.
  // o: n (0 to 9 crates on the stacks, default 9), highlight, enter, dim. Empty places have a dashed line.
  // (x, y) is the middle; floor at y + 34. Outline G.crateStack(x, y).
  function CrateStack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', m = o.n == null ? 9 : o.n, i, c, k, B = { top: '#a9cdf2', side: '#5d8fc7' };
    if (o.highlight) s += ring(x, F, 43, 20);
    s += flat(x, F, 38, 15, '#f1e8da', '#b9a98f');
    for (k = 0; k < 3; k++) { c = Q(x, F, -24 + k * 24, 0); s += '<path d="' + poly([Q(c[0], c[1], -9.5, -11), Q(c[0], c[1], -9.5, 11), Q(c[0], c[1], 9.5, 11), Q(c[0], c[1], 9.5, -11)]) + '" fill="none" stroke="#8d8790" stroke-width="1.3" stroke-dasharray="4 3"/>'; for (i = 0; i < 3; i++) if (i * 3 + k < m) s += prism(c[0], c[1] - 14 - i * 14, 9.5, 11, 13, B, { shadow: false, sw: 1.3 }) + flat(c[0], c[1] - 14 - i * 14, 7, 8.4, '#3f6ea3') + '<g transform="' + onLeft(c[0], c[1] - 14 - i * 14, 11) + '">' + rect(-4, 3.5, 8, 4, '#1f3f66', { w: .8 }) + '</g>'; }
    return wrapG('ido-cratestack', s, o);
  }
  G.crateStack = function (x, y) { return { x: x, y: y, a: 50, t: 34, hu: 38, hv: 15 }; };
  // end CrateStack

  // begin TubeDesk
  // TubeDesk: a desk of a store with a clerk, drawers and a mail tube that goes up. In this course: a verticle with its fields and its one event loop.
  // o: sign (8 characters at most), count (a short number on the paper on the desk), capsule (true: a capsule is in the tube), nobody (true: no clerk), and the options of a person, highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 28. Outline G.tubeDesk(x, y).
  function TubeDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 13, s = '', c, g;
    if (o.highlight) s += ring(x, y + 28, hu + 8, hv + 10);
    c = Q(x, y, 24, 8); s += prism(c[0], c[1] - 64, 4.6, 4.6, 64, { top: '#e8f4f8', side: '#bfe0ee' }, { shadow: false, sw: 1.4 });
    if (o.capsule) s += prism(c[0], c[1] - 40, 4.6, 4.6, 14, RED, { shadow: false, sw: 1.2 });
    if (!o.nobody) s += man([x - 4, y + 22], who(o, { shirt: 'purple' }), .92);
    s += prism(x, y, hu, hv, 28, o.mat || { top: '#fffdf9', side: '#c98a2e' }, { sdy: 4, sw: 1.5 });
    g = ''; [0, 1].forEach(function (r) { [0, 1].forEach(function (k) { if (r === 0 && o.sign) return; g += rect(-28 + k * 29, 5 + r * 11.5, 27, 9, '#f3d9a8') + '<circle cx="' + (-14.5 + k * 29) + '" cy="' + (9.6 + r * 11.5) + '" r="1.5" fill="' + INK + '"/>'; }); });
    if (o.sign) g += rect(-28, 3, 56, 13.5, '#fff') + txt(0, 14, o.sign, 12.6, { weight: 800, max: 52 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.count != null) { c = Q(x, y, -15, -1); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-13" y="-9" width="26" height="18" fill="#fffdf9" stroke="' + INK + '" stroke-width="1.2"/><path d="M-9,-4 h18 M-9,0 h18 M-9,4 h11" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.6"/></g>'; }
    return wrapG('ido-tubedesk', s, o);
  }
  G.tubeDesk = function (x, y) { return { x: x, y: y, a: 45, t: 28, hu: 32, hv: 13 }; };
  // end TubeDesk

  // begin WorkerBench
  // WorkerBench: a back room with a rail for slips and workers. In this course: the worker pool of Vert.x, and the rail is the order of one context.
  // o: slips (0 to 4 slips on the rail), busy (0 to 4 workers who work), highlight, enter, dim.
  // (x, y) is the middle; floor at y + 44. Outline G.workerBench(x, y).
  function WorkerBench(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', i, c, m = o.slips || 0, b = o.busy || 0, SK = ['mid', 'light', 'deep', 'light'];
    if (o.highlight) s += ring(x, F, 43, 25);
    c = Q(x, F, 0, 16); s += prism(c[0], c[1] - 52, 36, 2.4, 52, { top: '#f4f1ec', side: '#cfd5dd' }, { shadow: false, sw: 1.4 });
    var g = '<path d="M-32,9 h64" stroke="' + INK + '" stroke-width="2.6"/>'; for (i = 0; i < 4; i++) g += i < m ? rect(-29 + i * 15.6, 8, 11, 14, '#fcd4ad') + '<path d="M' + (-27 + i * 15.6) + ',13 h7 M' + (-27 + i * 15.6) + ',17 h5" stroke="' + INK + '" stroke-width="1.1"/>' : '<circle cx="' + (-23.5 + i * 15.6) + '" cy="11" r="1.8" fill="' + INK + '"/>';
    s += '<g transform="' + onLeft(c[0], c[1] - 52, 2.4) + '">' + g + '</g>';
    for (i = 0; i < 4; i++) { var p = Q(x, F, -28 + i * 19, 2); s += man(p, { shirt: i < b ? 'orange' : { top: '#e6e9ef', side: '#b9c0ca', round: '#d3d9e1' }, skin: SK[i], hair: ['#3b2a20', '#a5632f', '#2a211b', '#8a8f99'][i], face: 'left', bun: i === 1 }, .76); if (i < b) { var t = Q(x, F, -28 + i * 19, -8); s += prism(t[0], t[1] - 15, 7.4, 4, 15, WOOD, { shadow: false, sw: 1.1 }) + flat(t[0], t[1] - 15, 4.6, 2.6, '#fcd4ad'); } }
    return wrapG('ido-workerbench', scaled(x, F, .94, s), o);
  }
  G.workerBench = function (x, y) { return { x: x, y: y, a: 50, t: 44, hu: 37, hv: 19 }; };
  // end WorkerBench

  // begin DentChair
  // DentChair: a dentist's chair with a patient and a lamp. In this course: the IO thread and the request that it works on.
  // o: empty (true: nobody sits in it), sad (default true: a hurt tooth, with a cloth), mat, light (true: the lamp is on), and the skin and hair of the patient, highlight, enter, dim.
  // Long along U. (x, y) is 46 px over the floor. Outline G.dentChair(x, y).
  function DentChair(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = o.mat || { top: '#a8dcd5', side: '#5fa8a0' }, c, d;
    if (o.highlight) s += ring(x, F, 38, 24);
    c = Q(x, F, 0, 0); s += prism(c[0], c[1] - 4, 22, 13, 4, STEEL, { sdy: 3, sw: 1.3 }) + prism(c[0], c[1] - 17, 6, 5, 14, STEEL, { shadow: false, sw: 1.2 });
    d = Q(x, F, -22, 12); s += line([[d[0], d[1]], [d[0], d[1] - 72], [d[0] + 25, d[1] - 76]], 3.4) + line([[d[0], d[1]], [d[0], d[1] - 72], [d[0] + 25, d[1] - 76]], 1.6, '#e6e9ef') + (o.light ? '<path d="M' + P([d[0] + 20, d[1] - 70]) + ' l-13,28 h34 l-9,-28 Z" fill="' + LAMP + '" opacity=".32"/>' : '') + '<ellipse cx="' + n(d[0] + 26) + '" cy="' + n(d[1] - 73) + '" rx="10" ry="5.4" fill="' + (o.light ? LAMP : '#e6e9ef') + '" stroke="' + INK + '" stroke-width="1.4"/>';
    var bk = Q(x, F - 24, -15, 0); s += '<path d="' + poly([Q(x, F - 24, -9, 10), Q(x, F - 24, -9, -10), [Q(x, F - 24, -24, -10)[0], Q(x, F - 24, -24, -10)[1] - 30], [Q(x, F - 24, -24, 10)[0], Q(x, F - 24, -24, 10)[1] - 30]]) + '" fill="' + m.top + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += prism(x, F - 24, 13, 10, 7, m, { shadow: false, sw: 1.4 });
    c = Q(x, F - 16, 22, 0); s += prism(c[0], c[1], 9, 9, 5, m, { shadow: false, sw: 1.3 });
    if (!o.empty) {
      var h = Q(x, F - 24, -18, 0); h = [h[0] + 1, h[1] - 27]; var sk = { light: '#fbe6d4', mid: '#e8b88f', deep: '#a06a45' }[o.skin || 'light'];
      s += line([Q(x, F - 28, -4, 3), Q(x, F - 23, 24, 3)], 8) + line([Q(x, F - 28, -4, -4), Q(x, F - 23, 24, -4)], 8) + line([Q(x, F - 28, -4, 3), Q(x, F - 23, 24, 3)], 5.6, '#585e72') + line([Q(x, F - 28, -4, -4), Q(x, F - 23, 24, -4)], 5.6, '#585e72');
      s += line([[h[0] + 3, h[1] + 13], Q(x, F - 30, -3, 0)], 19) + line([[h[0] + 3, h[1] + 13], Q(x, F - 30, -3, 0)], 16, o.shirt || '#f6cd82');
      s += dot(h, 9, sk, 1.5) + '<path d="M' + P([h[0] - 9.2, h[1] + 1]) + ' a9.2,9.2 0 0 1 18.4,-1 q-8,-5 -18.4,1 Z" fill="' + (o.hair || '#a5632f') + '" stroke="' + INK + '" stroke-width="1.2"/>' + dot([h[0], h[1] + 2], 1, INK, .3) + dot([h[0] + 5.6, h[1] + 2], 1, INK, .3);
      if (o.sad !== false) s += '<path d="M' + P([h[0] + .6, h[1] + 6.4]) + ' q2.6,-2.4 5,0" fill="none" stroke="' + INK + '" stroke-width="1.1"/>' + '<path d="M' + P([h[0] - 7.6, h[1] + 6]) + ' Q' + P([h[0] - 10.6, h[1] - 4]) + ' ' + P([h[0] - 3, h[1] - 10]) + '" fill="none" stroke="' + INK + '" stroke-width="5"/><path d="M' + P([h[0] - 7.6, h[1] + 6]) + ' Q' + P([h[0] - 10.6, h[1] - 4]) + ' ' + P([h[0] - 3, h[1] - 10]) + '" fill="none" stroke="#fff" stroke-width="3"/>';
      else s += '<path d="M' + P([h[0] + .6, h[1] + 5]) + ' q2.6,2.6 5,0" fill="none" stroke="' + INK + '" stroke-width="1.1"/>';
    }
    return wrapG('ido-dentchair', s, o);
  }
  G.dentChair = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 26, hv: 14 }; };
  // end DentChair

  // begin BackRooms
  // BackRooms: four small rooms in a row, each with a chair. In this course: the worker threads, or virtual threads when the helpers are pale.
  // o: busy (0 to 4 rooms with a patient and a helper), light (true: the helpers are pale), highlight, enter, dim.
  // Long along U, open to the front. (x, y) is the top edge of the walls; floor at y + 50. Outline G.backRooms(x, y).
  function BackRooms(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', i, c, b = o.busy || 0, W = { top: '#f4f1ec', side: '#d8dde4' }, SK = ['light', 'deep', 'mid', 'light'];
    if (o.highlight) s += ring(x, F, 47, 20);
    s += flat(x, F, 42, 13, '#f1e8da');
    c = Q(x, F, 0, 12); s += prism(c[0], c[1] - 42, 42, 1.6, 42, W, { shadow: false, sw: 1.3 });
    for (i = 0; i < 4; i++) {
      c = Q(x, F, -42 + i * 21, 1); s += prism(c[0], c[1] - 17, 1.2, 11, 17, W, { shadow: false, sw: 1.2 });
      c = Q(x, F, -29 + i * 21, 0);
      if (i < b) s += man(Q(c[0], c[1], -2, 6), { shirt: o.light ? { top: '#f6fbff', side: '#dfe9f2', round: '#eef5fb' } : 'green', skin: SK[i], hair: o.light ? '#b9c0ca' : '#3b2a20', face: 'right' }, .66);
      s += prism(Q(c[0], c[1], 1, -4)[0], Q(c[0], c[1], 1, -4)[1] - 10, 6.4, 4.4, 10, { top: '#a8dcd5', side: '#5fa8a0' }, { shadow: false, sw: 1.1 });
      if (i < b) { var p = Q(c[0], c[1] - 10, 1, -4); s += dot([p[0] + 1, p[1] - 12], 5.4, ['#fbe6d4', '#e8b88f', '#fbe6d4', '#a06a45'][i], 1.2) + '<path d="M' + P([p[0] - 5, p[1]]) + ' q0,-8 6,-8 q6,0 6,8 Z" fill="' + ['#f6cd82', '#f3c0cc', '#b9d6f3', '#d9cbef'][i] + '" stroke="' + INK + '" stroke-width="1.2"/>'; }
    }
    c = Q(x, F, 42, 1); s += prism(c[0], c[1] - 17, 1.2, 11, 17, W, { shadow: false, sw: 1.2 });
    return wrapG('ido-backrooms', s, o);
  }
  G.backRooms = function (x, y) { return { x: x, y: y, a: 54, t: 50, hu: 42, hv: 13 }; };
  // end BackRooms

  // begin RuleCard
  // RuleCard: a large paper card with a coloured band and a word, on a foot. In this course: the label of an endpoint or of a handler: its return type, its annotation, its superclass.
  // o: word (8 characters at most), tone ('green' default | 'red' | 'blue' | 'grey'), stamp (true: a round stamp on it, an annotation), lines (0 to 3), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 54. Outline G.ruleCard(x, y).
  function RuleCard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, C = { green: '#8fd08a', red: '#f0796d', blue: '#8fb3dc', grey: '#c9c2b6' }[o.tone || 'green'], l = o.lines == null ? 2 : o.lines;
    if (o.highlight) s += ring(x, y + 54, 35, 15);
    var b = Q(x, y + 50, 0, 0); s += prism(b[0], b[1], 18, 8, 4, 'slab', { sdy: 3 });
    s += prism(x, y, 27, 2, 50, PAPER, { shadow: false, sw: 1.5 });
    g = rect(-27, 0, 54, 18, C, { r: 0 }) + txt(0, 13.6, o.word || '', 13, { weight: 800, max: 49 });
    for (i = 0; i < l; i++) g += '<path d="M-20,' + (26 + i * 8) + ' h' + [40, 32, 24][i] + '" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.8"/>';
    if (o.stamp) g += '<circle cx="13" cy="35" r="10" fill="none" stroke="#c0392b" stroke-width="2.4"/><circle cx="13" cy="35" r="6" fill="#f0796d" opacity=".7"/>';
    return wrapG('ido-rulecard', s + '<g transform="' + onLeft(x, y, 2) + '">' + g + '</g>', o);
  }
  G.ruleCard = function (x, y) { return { x: x, y: y, a: 32, t: 54, hu: 27, hv: 4 }; };
  // end RuleCard

  // begin PlankPile
  // PlankPile: a pile of fresh planks with a tree trunk behind it. In this course: the file on the disk, whose bytes go out as they are.
  // o: n (0 to 5 layers, default 5), highlight, enter, dim.
  // Long along U. (x, y) is the top of a full pile; floor at y + 36. Outline G.plankPile(x, y).
  function PlankPile(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', i, m = o.n == null ? 5 : o.n, c, k;
    if (o.highlight) s += ring(x, F, 43, 23);
    [-24, 24].forEach(function (u) { c = Q(x, F, u, 0); s += prism(c[0], c[1] - 5, 3, 15, 5, WOOD, { shadow: false, sw: 1.2 }); });
    for (i = 0; i < m; i++) { s += prism(x, F - 11 - i * 6, 36, 13, 6, { top: '#f6dcae', side: '#d9a866' }, { shadow: i === 0, sdy: 8, sw: 1.3 }); }
    if (m) for (k = -1; k < 2; k++) s += line([Q(x, F - 11 - (m - 1) * 6, -36, k * 6.4), Q(x, F - 11 - (m - 1) * 6, 36, k * 6.4)], 1.1);
    return wrapG('ido-plankpile', s, o);
  }
  G.plankPile = function (x, y) { return { x: x, y: y, a: 47, t: 36, hu: 36, hv: 14 }; };
  // end PlankPile

  // begin PlankSlide
  // PlankSlide: a wooden slide with a motor, high at the left and low at the right. In this course: transferTo, which moves the bytes past your program.
  // o: planks (0 to 3 planks on it), motor ('petrol' default: orange | 'electric': blue | 'none'), stop (true: a red bar across the end), highlight, enter, dim.
  // Long along U. (x, y) is 46 px over the floor. Outline G.plankSlide(x, y).
  function PlankSlide(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', k, c, hi = 50, lo = 13, U = 40, V = 9;
    function at(u, v, up) { var p = Q(x, F, u, -v); return [p[0], p[1] - (hi + (lo - hi) * (u + U) / (2 * U)) - (up || 0)]; }
    if (o.highlight) s += ring(x, F, 48, 18);
    [[-30, -V], [14, -V], [-30, V], [14, V]].forEach(function (p) { s += line([Q(x, F, p[0], -p[1]), at(p[0], p[1])], 5.2) + line([Q(x, F, p[0], -p[1]), at(p[0], p[1])], 2.8, '#c98a4b'); });
    s += line([Q(x, F, -30, -V), at(14, V)], 2);
    s += '<path d="' + poly([at(-U, -V, 8), at(U, -V, 8), at(U, -V), at(-U, -V)]) + '" fill="#e8c48f" stroke="' + INK + '" stroke-width="1.3"/>';
    s += '<path d="' + poly([at(-U, -V), at(U, -V), at(U, V), at(-U, V)]) + '" fill="#f6e2bf" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    for (k = 0; k < (o.planks || 0); k++) { var a = -30 + k * 25, b = a + 18; s += '<path d="' + poly([at(a, -4, 4), at(b, -4, 4), at(b, 4, 4), at(a, 4, 4)]) + '" fill="#e0ab63" stroke="' + INK + '" stroke-width="1.2"/><path d="' + poly([at(a, 4, 4), at(b, 4, 4), at(b, 4, 0), at(a, 4, 0)]) + '" fill="#b57c3a" stroke="' + INK + '" stroke-width="1.1"/>'; }
    s += '<path d="' + poly([at(-U, V, 7), at(U, V, 7), at(U, V, -4), at(-U, V, -4)]) + '" fill="#d9a866" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    if (o.stop) s += line([at(U, -V, 12), at(U, V, 12)], 7.4) + line([at(U, -V, 12), at(U, V, 12)], 4.6, '#f0796d');
    if (o.motor !== 'none') { c = Q(x, F, -8, -19); var M = o.motor === 'electric' ? { top: '#a9cdf2', side: '#5d8fc7' } : { top: '#f6b56a', side: '#d97a2e' }; s += prism(c[0], c[1] - 15, 11, 7, 15, M, { sdy: 2, sw: 1.3 }) + '<g transform="' + onLeft(c[0], c[1] - 15, 7) + '"><circle cx="0" cy="7.6" r="4.6" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><circle cx="0" cy="7.6" r="1.4" fill="' + INK + '"/></g>'; }
    return wrapG('ido-plankslide', s, o);
  }
  G.plankSlide = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 32, hv: 13 }; };
  // end PlankSlide

  // begin SawTable
  // SawTable: a long table with four round saws. In this course: a service that permits four calls at the same moment.
  // o: busy (0 to 4 saws with a plank), hot (true: smoke, too many at the same time), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 24. Outline G.sawTable(x, y).
  function SawTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, c, b = o.busy || 0;
    if (o.highlight) s += ring(x, y + 24, 44, 24);
    s += prism(x, y, 37, 14, 24, { top: '#dfe4ec', side: '#7d8796' }, { sdy: 5, sw: 1.5 });
    for (i = 0; i < 4; i++) {
      c = Q(x, y, -27 + i * 18, 0);
      if (i < b) { var q = Q(c[0], c[1], 0, 0); s += prism(q[0], q[1] - 3, 4.6, 13, 3, { top: '#f6dcae', side: '#d9a866' }, { shadow: false, sw: 1.1 }); }
      s += '<path d="M' + P([c[0] - 8.6, c[1] - 1]) + ' a8.6,10 0 0 1 17.2,0 Z" fill="' + (o.hot ? '#f0796d' : '#f6f8fb') + '" stroke="' + INK + '" stroke-width="1.3" stroke-dasharray="2.6 1.2"/>' + dot([c[0], c[1] - 3], 1.6, INK, .2);
      if (o.hot) s += '<path d="M' + P([c[0], c[1] - 15]) + ' q-6,-7 0,-13 q6,-6 0,-12" fill="none" stroke="#8d8790" stroke-width="3.4" opacity=".75" stroke-linecap="round"/>';
    }
    return wrapG('ido-sawtable', s, o);
  }
  G.sawTable = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 31, hv: 14 }; };
  // end SawTable

  // begin FruitCrate
  // FruitCrate: an open wooden crate with a large paper label. In this course: a generic type, and the word on the label is the type argument.
  // o: label (a word of 8 characters at most; '' is a gap with a line; null is no label at all), tone (of the label: 'white' default | 'green' | 'blue' | 'red' | 'grey'),
  //    goods (a list of up to 6: 'apple' | 'lemon' | 'pear' | 'note' | 'hammer' | 'stone' | 'brown' | 'empty'), old (true: dark wood), steel (true: a steel box with a lamp), bell (true: the lamp is red), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 30. Outline G.fruitCrate(x, y).
  function FruitCrate(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 18, s = '', i, c, g = '', L = o.goods || [], M = o.steel ? { top: '#dfe4ec', side: '#8d97a6' } : o.old ? { top: '#c9a37a', side: '#94683c' } : { top: '#f2cf9b', side: '#d0964f' }, T = { white: '#fffdf9', green: '#bfe6b4', blue: '#b9d6f3', red: '#f7b4ab', grey: '#d3d0ca' }[o.tone || 'white'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 30, M, { sdy: 4, sw: 1.5 }) + flat(x, y, hu - 3, hv - 3, '#7a4e2b');
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, y, -17 + (i % 3) * 17, i < 3 ? 7 : -6); s += thing([c[0], c[1] - 4], L[i], 6.6); }
    s += '<path d="' + poly([Q(x, y, -hu, -hv), Q(x, y, hu, -hv), [Q(x, y, hu, -hv)[0], Q(x, y, hu, -hv)[1] + 30], [Q(x, y, -hu, -hv)[0], Q(x, y, -hu, -hv)[1] + 30]]) + '" fill="' + M.side + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    g = '<path d="M-29,10 h58 M-29,20 h58" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.2"/>';
    if (o.label != null) g += rect(-25, 5, 50, 19, T, { r: 1.6 }) + (o.label === '' ? '<path d="M-17,19 h34" stroke="' + INK + '" stroke-width="2"/>' : txt(0, 19.4, o.label, 13.4, { weight: 800, max: 46 }));
    if (o.steel) { c = Q(x, y, 27, 16); s += (o.bell ? dot([c[0], c[1] - 9], 10, '#f7b4ab', .01) : '') + line([[c[0], c[1]], [c[0], c[1] - 6]], 3) + dot([c[0], c[1] - 9], 4.6, o.bell ? '#e8574a' : DARKLAMP, 1.3); }
    return wrapG('ido-fruitcrate', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.fruitCrate = function (x, y) { return { x: x, y: y, a: 43, t: 30, hu: 29, hv: 18 }; };
  // end FruitCrate

  // begin SignDoor
  // SignDoor: a doorway with one or two signs over it, and with a lamp. In this course: the compiler, and a sign is a bound.
  // o: signs (a list of 0 to 2 words, 8 characters at most), state ('open' default | 'stop': a red bar and a red lamp | 'go': a green lamp), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 78. Outline G.signDoor(x, y).
  function SignDoor(o) {
    o = o || {}; var x = o.x, y = o.y, h = 78, hu = 29, hv = 4, s = '', g = '', S = o.signs || [], st = o.state || 'open';
    if (o.highlight) s += ring(x, y + h, hu + 8, 17);
    s += prism(x, y, hu, hv, h, { top: '#fffdf9', side: '#c9b08e' }, { sdy: 4, sw: 1.5 });
    g += rect(-16, 34, 32, 44, st === 'stop' ? '#8d6a45' : '#5d6579', { r: 0 });
    if (st === 'stop') g += '<path d="M-16,58 h32" stroke="' + INK + '" stroke-width="8"/><path d="M-16,58 h32" stroke="#f0796d" stroke-width="5.4"/>';
    else g += '<path d="M-16,34 l10,5 v44 l-10,-5 Z" fill="#c98a4b" stroke="' + INK + '" stroke-width="1.2"/>';
    S.forEach(function (w, i) { g += rect(-27, 2 + i * 15.6, 54, 15, i ? '#b9d6f3' : '#bfe6b4', { r: 1.4 }) + txt(0, 14 + i * 15.6, w, 13.4, { weight: 800, max: 51 }); });
    g += '<circle cx="22.5" cy="44" r="4" fill="' + (st === 'stop' ? '#f0796d' : st === 'go' ? '#8fd08a' : DARKLAMP) + '" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-signdoor', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.signDoor = function (x, y) { return { x: x, y: y, a: 36, t: 78, hu: 29, hv: 6 }; };
  // end SignDoor

  // begin PairScale
  // PairScale: a pair of scales on a table, with two plates. In this course: the body of a function, which compares two values.
  // o: left, right (a thing of FruitCrate, or nothing), low ('left' | 'right': the heavy side), card (a short word on the table), highlight, enter, dim.
  // (x, y) is 34 px over the table top; floor at y + 62. Outline G.pairScale(x, y).
  function PairScale(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', T = y + 36, F = y + 62, d = o.low === 'left' ? 7 : o.low === 'right' ? -7 : 0, l, r;
    if (o.highlight) s += ring(x, F, 37, 25);
    [[-24, 11], [24, 11], [-24, -11], [24, -11]].forEach(function (p) { var c = Q(x, F, p[0], p[1]); s += prism(c[0], c[1] - 22, 2.6, 2.6, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, T, 30, 16, 5, WOOD, { sdy: 22, sw: 1.5 });
    if (o.card) s += '<g transform="' + onLeft(x, T, 16) + '">' + rect(-26, -3, 52, 16, '#fffdf9') + txt(0, 9.8, o.card, 13.4, { weight: 800, max: 49 }) + '</g>';
    s += prism(x, T - 5, 8, 6, 5, STEEL, { shadow: false, sw: 1.2 }) + line([[x, T - 5], [x, y - 8]], 4.6) + line([[x, T - 5], [x, y - 8]], 2.2, '#b9c2cf');
    l = [x - 25, y - 8 - 12.5 + d]; r = [x + 25, y - 8 + 12.5 - d]; l[1] += 7; r[1] -= 7; s += line([l, r], 4.4) + line([l, r], 2, '#f7d348') + dot([x, y - 8], 3, '#f7d348', 1.2);
    [[l, o.left], [r, o.right]].forEach(function (q) { var c = [q[0][0], q[0][1] + 21]; s += line([q[0], [c[0] - 11, c[1]]], 1.2) + line([q[0], [c[0] + 11, c[1]]], 1.2) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="12.5" ry="5" fill="#dfe4ec" stroke="' + INK + '" stroke-width="1.4"/>' + (q[1] ? thing([c[0], c[1] - 6.4], q[1], 7) : ''); });
    return wrapG('ido-pairscale', s, o);
  }
  G.pairScale = function (x, y) { return { x: x, y: y, a: 42, t: 62, hu: 30, hv: 16 }; };
  // end PairScale

  // begin CrateRack
  // CrateRack: a store shelf with six small crates, each with a label. In this course: the many types that one generic class gives, or the code that still has no type argument.
  // o: labels (a list of six: 'apple' | 'lemon' | 'pear' | 'note' | '' a white label with nothing | null no label), lost (a list of places with a red label), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 68. Outline G.crateRack(x, y).
  function CrateRack(o) {
    o = o || {}; var x = o.x, y = o.y, h = 68, hu = 36, hv = 10, s = '', g = '', i, L = o.labels || ['apple', 'lemon', 'pear', 'apple', 'note', 'lemon'], C = { apple: '#f7b4ab', lemon: '#fbe69a', pear: '#cfe6b8', note: '#fffdf9' }, B = { apple: '#e8574a', lemon: '#f7d348', pear: '#a9cf72' };
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, h, { top: '#e7c79c', side: '#a5713f' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 6; i++) {
      var cx = -23.4 + (i % 3) * 23.4, cy = 4 + Math.floor(i / 3) * 31, w = L[i];
      g += rect(cx - 10.6, cy, 21.2, 27, '#5a3d24', { r: .6 }) + rect(cx - 9.4, cy + 9, 18.8, 17, '#e0ab63', { r: .6 });
      if (w !== null && w !== undefined) g += rect(cx - 7, cy + 12.4, 14, 10, o.lost && o.lost.indexOf(i) >= 0 ? '#f0796d' : C[w] || '#fffdf9', { r: .8, w: 1 });
      if (B[w]) g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 17.4) + '" r="3.2" fill="' + B[w] + '" stroke="' + INK + '" stroke-width=".9"/>'; else if (w === 'note') g += '<path d="M' + n(cx - 4.4) + ',' + n(cy + 15.6) + ' h8.8 m-8.8,3.4 h6" stroke="' + INK + '" stroke-width="1.1"/>';
    }
    return wrapG('ido-craterack', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.crateRack = function (x, y) { return { x: x, y: y, a: 46, t: 68, hu: 36, hv: 10 }; };
  // end CrateRack

  // begin FruitMachine
  // FruitMachine: a tall machine with a lever and a window, which gives one fruit. In this course: a producer, a type that only gives values out.
  // o: goods (a list of up to 6 behind the window), sign (8 characters at most), out (a thing in the tray), slot (true: an open slot on its front, marked red), key (true: a small door at its side is open), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 82. Outline G.fruitMachine(x, y).
  function FruitMachine(o) {
    o = o || {}; var x = o.x, y = o.y, h = 82, hu = 23, hv = 15, s = '', g = '', i, L = o.goods || ['apple', 'apple', 'apple', 'apple', 'apple', 'apple'], c;
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, { top: '#f7b4ab', side: '#c9584c' }, { sdy: 5, sw: 1.5 });
    g += rect(-21.6, 2, 43.2, 15.4, '#fffdf9') + txt(0, 14.2, o.sign || '', 13.4, { weight: 800, max: 41 });
    g += rect(-20, 19, 29, 35, '#e3f2f8');
    g += rect(-20, 59, 29, 16, '#3b2a20');
    if (o.slot) g += rect(12, 44, 8, 10, '#3b2a20', { r: 1 }) + '<rect x="10" y="41.6" width="12" height="15" rx="2" fill="none" stroke="#c0392b" stroke-width="2"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, y, -14 + (i % 3) * 9, -hv); s += thing([c[0], c[1] + 28 + Math.floor(i / 3) * 16], L[i], 4.4); }
    if (o.out) { c = Q(x, y, -5, -hv); s += thing([c[0], c[1] + 69], o.out, 6); }
    c = Q(x, y, 16, -hv); s += line([[c[0], c[1] + 30], [c[0] + 5, c[1] + 22]], 4.4) + line([[c[0], c[1] + 30], [c[0] + 5, c[1] + 22]], 2, '#dfe4ec') + dot([c[0] + 6, c[1] + 20], 4, '#f7d348', 1.2);
    if (o.key) { c = Q(x, y, hu, 0); s += '<path d="' + poly([[c[0] - 6, c[1] + 30], [c[0] + 8, c[1] + 23], [c[0] + 8, c[1] + 52], [c[0] - 6, c[1] + 59]]) + '" fill="#3b2a20" stroke="' + INK + '" stroke-width="1.3"/>'; }
    return wrapG('ido-fruitmachine', s, o);
  }
  G.fruitMachine = function (x, y) { return { x: x, y: y, a: 38, t: 82, hu: 23, hv: 15 }; };
  // end FruitMachine

  // begin CompostBox
  // CompostBox: a green box for old fruit, with an open lid. In this course: a consumer, a type that only takes values in.
  // o: sign (8 characters at most), goods (a list of up to 3 on the top), tone ('green' default | 'blue' | 'grey'), hole (true: an open door at the bottom, marked red), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 44. Outline G.compostBox(x, y).
  function CompostBox(o) {
    o = o || {}; var x = o.x, y = o.y, h = 44, hu = 24, hv = 17, s = '', g = '', i, c, L = o.goods || [], M = { green: { top: '#cfe6b8', side: '#6f9f4f' }, blue: { top: '#a9cdf2', side: '#5d8fc7' }, grey: { top: '#dfe4ec', side: '#8d97a6' } }[o.tone || 'green'];
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    var b = Q(x, y, 0, hv); s += '<path d="' + poly([Q(x, y, -hu, hv), Q(x, y, hu, hv), [Q(x, y, hu, hv)[0] + 8, Q(x, y, hu, hv)[1] - 30], [Q(x, y, -hu, hv)[0] + 8, Q(x, y, -hu, hv)[1] - 30]]) + '" fill="' + M.top + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += prism(x, y, hu, hv, h, M, { sdy: 5, sw: 1.5 }) + flat(x, y, hu - 3, hv - 3, '#4a3526');
    for (i = 0; i < Math.min(3, L.length); i++) { c = Q(x, y, -13 + i * 13, i % 2 ? -3 : 4); s += thing([c[0], c[1] - 2], L[i], 6.4); }
    s += '<path d="' + poly([Q(x, y, -hu, -hv), Q(x, y, hu, -hv), [Q(x, y, hu, -hv)[0], Q(x, y, hu, -hv)[1] + h], [Q(x, y, -hu, -hv)[0], Q(x, y, -hu, -hv)[1] + h]]) + '" fill="' + M.side + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    if (o.sign) g += rect(-21, 6, 42, 15, '#fffdf9') + txt(0, 18.4, o.sign, 13.4, { weight: 800, max: 40 });
    if (o.hole) g += rect(-10, 27, 20, 14, '#3b2a20') + '<rect x="-12.4" y="24.8" width="24.8" height="18" rx="2" fill="none" stroke="#c0392b" stroke-width="2"/>';
    return wrapG('ido-compostbox', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.compostBox = function (x, y) { return { x: x, y: y, a: 37, t: 44, hu: 24, hv: 17 }; };
  // end CompostBox

  // begin StampPress
  // StampPress: a machine that prints a word on a paper, with a wheel at its side. In this course: an inline function with a reified type parameter, copied at each call.
  // o: word (on the paper in front, 8 characters at most; '' is a gap), on (true: the lamp is on), grey (true: the machine is off, without a word), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 58. Outline G.stampPress(x, y).
  function StampPress(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', c, M = o.grey ? { top: '#dfe4ec', side: '#8d97a6' } : { top: '#d9cbef', side: '#8f78b8' };
    if (o.highlight) s += ring(x, y + 58, 38, 27);
    s += prism(x, y + 40, 30, 19, 18, WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 0, 9); s += prism(c[0], c[1], 22, 8, 40, M, { shadow: false, sw: 1.5 });
    c = Q(x, y, 0, -4); s += prism(c[0], c[1] + 2, 20, 12, 13, M, { shadow: false, sw: 1.4 });
    c = Q(x, y + 40, 0, -8); s += flat(c[0], c[1], 21, 8.5, '#fffdf9') + '<g transform="' + onLeft(x, y + 40, 19) + '">' + rect(-25, 2.4, 50, 13.6, '#fffdf9') + (o.word === '' ? '<path d="M-15,12 h30" stroke="' + INK + '" stroke-width="2"/>' : o.word ? txt(0, 14, o.word, 13.4, { weight: 800, max: 47 }) : '') + '</g>';
    c = Q(x, y, 22, 9); s += '<ellipse cx="' + n(c[0] + 3) + '" cy="' + n(c[1] + 18) + '" rx="7.4" ry="12" fill="#f7d348" stroke="' + INK + '" stroke-width="1.5"/>' + dot([c[0] + 3, c[1] + 18], 2.2, INK, .2);
    c = Q(x, y, -12, 9); s += dot([c[0], c[1] - 3], 4.4, o.on ? LAMP : DARKLAMP, 1.2);
    return wrapG('ido-stamppress', s, o);
  }
  G.stampPress = function (x, y) { return { x: x, y: y, a: 43, t: 58, hu: 30, hv: 19 }; };
  // end StampPress

  // begin BellBoard
  // BellBoard: a board with six bells, each with a small picture. In this course: an event bus, and a bell is a listener.
  // o: ring (a list of bells, 0 to 5, that ring), marks (a list of six: 'apple' | 'lemon' | 'pear' | 'note' | null: no bell), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 74. Outline G.bellBoard(x, y).
  function BellBoard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', i, R = o.ring || [], M = o.marks || ['apple', 'apple', 'lemon', 'pear', 'note', 'note'], B = { apple: '#e8574a', lemon: '#f7d348', pear: '#a9cf72', note: '#ffffff' };
    if (o.highlight) s += ring(x, y + 74, 43, 16);
    [-28, 28].forEach(function (u) { var c = Q(x, y + 74, u, 0); s += prism(c[0], c[1] - 24, 2.6, 2.6, 24, WOOD, { shadow: false, sw: 1.3 }); });
    s += prism(x, y, 36, 3, 54, { top: '#e7c79c', side: '#8a5a2b' }, { sdy: 24, sw: 1.5 });
    for (i = 0; i < 6; i++) {
      if (M[i] === null) continue;
      var cx = -23 + (i % 3) * 23, cy = 5 + Math.floor(i / 3) * 25, on = R.indexOf(i) >= 0;
      if (on) g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 7) + '" r="11" fill="' + LAMP + '" opacity=".45"/><path d="M' + n(cx - 10.6) + ',' + n(cy + 3) + ' q-3,5 0,9 M' + n(cx + 10.6) + ',' + n(cy + 3) + ' q3,5 0,9" fill="none" stroke="#fff" stroke-width="1.6"/>';
      g += '<path d="M' + n(cx - 7.4) + ',' + n(cy + 12) + ' q2,-2 2,-6 q0,-5.6 5.4,-5.6 q5.4,0 5.4,5.6 q0,4 2,6 Z" fill="' + (on ? '#ffc93c' : '#d8b25a') + '" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(cx) + '" cy="' + n(cy + 13.4) + '" r="1.9" fill="' + INK + '"/>';
      g += M[i] === 'note' ? rect(cx - 3.6, cy + 17, 7.2, 5.4, '#fff', { w: .9, r: .4 }) : '<circle cx="' + n(cx) + '" cy="' + n(cy + 19.6) + '" r="2.8" fill="' + B[M[i]] + '" stroke="' + INK + '" stroke-width=".9"/>';
    }
    return wrapG('ido-bellboard', s + '<g transform="' + onLeft(x, y, 3) + '">' + g + '</g>', o);
  }
  G.bellBoard = function (x, y) { return { x: x, y: y, a: 43, t: 74, hu: 36, hv: 5 }; };
  // end BellBoard

  // begin GlassCase
  // GlassCase: a glass case on a wooden foot, closed on all sides, with fruit in it. In this course: a read-only list, a type that only gives values out.
  // o: goods (a list of up to 6, as in FruitCrate), label (8 characters at most), highlight, enter, dim.
  // (x, y) is the top of the glass; floor at y + 62. Outline G.glassCase(x, y).
  function GlassCase(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 17, s = '', i, c, L = o.goods || [], B = y + 40;
    if (o.highlight) s += ring(x, y + 62, hu + 8, hv + 8);
    s += prism(x, B, hu, hv, 22, WOOD, { sdy: 4, sw: 1.5 }) + flat(x, B, hu - 3, hv - 3, '#fffdf9');
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, B, -16 + (i % 3) * 16, i < 3 ? 6 : -7); s += thing([c[0], c[1] - 6], L[i], 7); }
    var a = Q(x, y, -hu, -hv), b = Q(x, y, hu, -hv), d = Q(x, y, hu, hv);
    s += '<path d="' + poly([a, b, [b[0], b[1] + 40], [a[0], a[1] + 40]]) + '" fill="#cfeaf5" fill-opacity=".34" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([b, d, [d[0], d[1] + 40], [b[0], b[1] + 40]]) + '" fill="#b4dcec" fill-opacity=".42" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    s += '<path d="' + poly([a, b, d, Q(x, y, -hu, hv)]) + '" fill="#e9f7fc" fill-opacity=".5" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>' + line([[a[0] + 6, a[1] + 12], [a[0] + 14, a[1] + 30]], 2, '#fff');
    if (o.label) s += '<g transform="' + onLeft(x, B, hv) + '">' + rect(-25, 3, 50, 16, '#bfe6b4') + txt(0, 15.6, o.label, 13.4, { weight: 800, max: 47 }) + '</g>';
    return wrapG('ido-glasscase', s, o);
  }
  G.glassCase = function (x, y) { return { x: x, y: y, a: 42, t: 62, hu: 28, hv: 17 }; };
  // end GlassCase

  // begin DrawerWall
  // DrawerWall: an office cabinet with three wide drawers, each with a word on it. In this course: a map, and the word on a drawer is the key.
  // o: words (a list of 0 to 3 words, 6 characters at most; '' is an empty label), goods (a list of 0 to 3 things as in FruitCrate, the thing at each word), open (0 to 2: this drawer is pulled out), bad (0 to 2: this label is red), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 72. Outline G.drawerWall(x, y).
  function DrawerWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 12, s = '', i, W = o.words || [], T = o.goods || [];
    if (o.highlight) s += ring(x, y + 72, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, 72, WOOD, { sdy: 5, sw: 1.5 });
    function front(i, q, h) {
      var w = W[i], g = rect(-30, 3, 60, 18, '#f3dcb6') + (w == null ? '' : rect(-27, 4.6, 48, 14.8, o.bad === i ? '#f7b4ab' : '#fffdf9') + (w ? txt(-3, 16.6, w, 13.4, { weight: 800, max: 45 }) : '')) + '<circle cx="25.4" cy="12" r="2.4" fill="#d8b25a" stroke="' + INK + '" stroke-width="1"/>';
      return '<g transform="' + onLeft(q[0], q[1], h) + '">' + g + '</g>';
    }
    for (i = 2; i >= 0; i--) {
      var top = y + 2 + i * 23, q;
      if (o.open === i) { q = Q(x, top + 2, 0, -hv - 7); s += prism(q[0], q[1], 30, 7, 20, { top: '#7a4f2a', side: '#c98a4b' }, { shadow: false, sw: 1.4 }); if (T[i]) s += thing([q[0], q[1] - 5], T[i], 7); s += front(i, [q[0], q[1] - 2], 7); }
      else { s += front(i, [x, top], hv); }
    }
    return wrapG('ido-drawerwall', s, o);
  }
  G.drawerWall = function (x, y) { return { x: x, y: y, a: 46, t: 72, hu: 34, hv: 14 }; };
  // end DrawerWall

  // begin GiftBox
  // GiftBox: a paper box with a lid and a ribbon. In this course: the thing that a builder makes.
  // o: ribbon ('red' default | 'blue' | '' no ribbon), label (6 characters at most), open (true: no lid, an empty box), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 36. Outline G.giftBox(x, y).
  function GiftBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 24, hv = 18, s = '', R = o.ribbon === '' ? null : o.ribbon === 'blue' ? '#8fb3dc' : '#e8574a', c, g = '';
    if (o.highlight) s += ring(x, y + 36, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 36, { top: '#fff6e0', side: '#efd29a' }, { sdy: 4, sw: 1.5 });
    if (o.open) s += flat(x, y, hu - 3, hv - 3, '#8a6a3e');
    else {
      s += prism(x, y - 2, hu + 2.4, hv + 2.4, 9, { top: '#fffaf0', side: '#f3dcab' }, { shadow: false, sw: 1.5 });
      if (R) {
        var T = y - 2, U = hu + 2.4, V = hv + 2.4;
        s += '<path d="' + poly([Q(x, T, -4, -V), Q(x, T, 4, -V), Q(x, T, 4, V), Q(x, T, -4, V)]) + '" fill="' + R + '" stroke="' + INK + '" stroke-width="1.1"/><path d="' + poly([Q(x, T, -U, -4), Q(x, T, U, -4), Q(x, T, U, 4), Q(x, T, -U, 4)]) + '" fill="' + R + '" stroke="' + INK + '" stroke-width="1.1"/>';
        c = [x, T]; s += '<path d="M' + P(c) + ' q-16,-15 -17,-3 q1,8 17,3 q16,-15 17,-3 q-1,8 -17,3 Z" fill="' + R + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>' + dot(c, 3, R, 1.1);
      }
    }
    if (o.label) s += '<g transform="' + onLeft(x, y, hv) + '">' + rect(-22, 13, 44, 16, '#fffdf9') + txt(0, 25.8, o.label, 13.4, { weight: 800, max: 41 }) + '</g>';
    return wrapG('ido-giftbox', s, o);
  }
  G.giftBox = function (x, y) { return { x: x, y: y - 6, a: 37, t: 42, hu: 27, hv: 21 }; };
  // end GiftBox

  // begin KeyWall
  // KeyWall: a steel wall with six boxes in a strong room; each box has a number and a key on a hook. In this course: the accounts of a ledger, and the key is the lock of the account.
  // o: nums (a list of six texts, 3 characters at most), gone (a list of boxes, 0 to 5: the key is not on its hook), open (a list of boxes that are open), bad (a list of boxes with a red door), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 74. Outline G.keyWall(x, y).
  function KeyWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 43, hv = 9, s = '', g = '', i, N = o.nums || ['03', '07', '12', '26', '34', '40'], has = function (k, v) { return (o[k] || []).indexOf(v) >= 0; };
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, 74, { top: '#dfe4ec', side: '#9aa7ba' }, { sdy: 5, sw: 1.5 });
    for (i = 0; i < 6; i++) {
      var cx = -39 + (i % 3) * 26.5, cy = 5 + Math.floor(i / 3) * 34, op = has('open', i), bd = has('bad', i);
      g += rect(cx, cy, 25, 18.5, op ? '#4a3524' : bd ? '#f7b4ab' : '#f5f8fb', { w: 1.3 });
      if (op) g += rect(cx + 4, cy + 9, 12, 7, '#fff', { w: .9, r: .5 }) + rect(cx + 8, cy + 6, 12, 7, '#fff', { w: .9, r: .5 }); else g += txt(cx + 12.5, cy + 14, N[i], 13.4, { weight: 800, max: 23 });
      g += '<circle cx="' + n(cx + 12.5) + '" cy="' + n(cy + 21.6) + '" r="1.5" fill="' + INK + '"/>';
      if (!has('gone', i)) g += '<circle cx="' + n(cx + 12.5) + '" cy="' + n(cy + 24.4) + '" r="2.9" fill="#ffc93c" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + n(cx + 12.5) + ',' + n(cy + 27) + ' v5 m0,-2 h2.6" fill="none" stroke="' + INK + '" stroke-width="3"/><path d="M' + n(cx + 12.5) + ',' + n(cy + 27) + ' v5 m0,-2 h2.6" fill="none" stroke="#ffc93c" stroke-width="1.4"/>';
    }
    return wrapG('ido-keywall', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.keyWall = function (x, y) { return { x: x, y: y, a: 52, t: 74, hu: 43, hv: 11 }; };
  // end KeyWall

  // begin ChairRoom
  // ChairRoom: a floor with twenty chairs in four rows, and people on some of them. In this course: a queue with a limit, or the permits of a semaphore.
  // o: n (people on the chairs, 0 to 20), red (the last n of them do not move: red), standing (0 to 3 people who stand in front, with no chair), tone (the floor: 'blue' default | 'sand' | 'green'), highlight, enter, dim.
  // (x, y) is the middle, 34 px over the floor. Outline G.chairRoom(x, y).
  function ChairRoom(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', m = o.n || 0, r, c, i, k, p, T = { blue: { top: '#dcebf8', side: '#a9c5e8' }, sand: { top: '#f6ecd6', side: '#d8c39a' }, green: { top: '#dff0d2', side: '#a9cf92' } }[o.tone || 'blue'], SH = ['#f4a38c', '#8fb3dc', '#a9cf72', '#f7d348', '#c9a7e0'], HA = ['#3b2a20', '#8a8f99', '#a5632f', '#2a211b'];
    if (o.highlight) s += ring(x, F, 47, 35);
    s += prism(x, F - 4, 40, 28, 4, T, { sdy: 3, sw: 1.4 });
    for (r = 3; r >= 0; r--) for (c = 0; c < 5; c++) {
      i = (3 - r) * 5 + c; p = Q(x, F - 4, -31 + c * 15.4, -19 + r * 13);
      s += prism(p[0], p[1] - 5, 4.6, 4, 5, WOOD, { shadow: false, sw: 1 });
      if (i < m) { k = i >= m - (o.red || 0); s += '<path d="M' + P([p[0] - 4.4, p[1] - 5]) + ' q0,-9 4.4,-9 q4.4,0 4.4,9 Z" fill="' + (k ? '#e8574a' : SH[i % 5]) + '" stroke="' + INK + '" stroke-width="1.1"/>' + dot([p[0], p[1] - 17.4], 3.9, '#f1c9a5', 1.1) + '<path d="M' + P([p[0] - 3.9, p[1] - 18]) + ' a3.9,3.9 0 0 1 7.8,0 Z" fill="' + HA[i % 4] + '" stroke="' + INK + '" stroke-width=".8"/>'; }
      else { var q = Q(p[0], p[1] - 5, 0, 4); s += line([[q[0] - 3, q[1] + 1], [q[0] - 3, q[1] - 7]], 1.6) + line([[q[0] + 3, q[1] + 1], [q[0] + 3, q[1] - 7]], 1.6) + line([[q[0] - 3, q[1] - 6], [q[0] + 3, q[1] - 6]], 3, '#c98a4b'); }
    }
    for (i = 0; i < Math.min(3, o.standing || 0); i++) s += man(Q(x, F, -22 + i * 20, -36), { shirt: ['orange', 'blue', 'violet'][i], skin: ['mid', 'light', 'deep'][i], hair: HA[i], face: 'right' }, .62);
    return wrapG('ido-chairroom', s, o);
  }
  G.chairRoom = function (x, y) { return { x: x, y: y, a: 50, t: 34, hu: 42, hv: 30 }; };
  // end ChairRoom

  var JVM_CATALOG = [
    { name: 'LightWall', geo: 'lightWall', what: 'a wall with fifteen boxes and a lamp over each box: a selector and the sockets that it watches' },
    { name: 'ClerkRow', geo: 'clerkRow', what: 'clerks who stand side by side at small counters: the platform threads of a server, one for each customer' },
    { name: 'EggTray', geo: 'eggTray', what: 'a tray with sixteen places for eggs, on a small table, and a red peg that marks a place: a ByteBuffer with its position' },
    { name: 'HenHouse', geo: 'henHouse', what: 'three small hen houses in a row, with a lamp on each roof: the channels that a selector watches' },
    { name: 'LoadTruck', geo: 'loadTruck', what: 'a truck with an open back and its load: the send buffer of a socket, or the client that takes the bytes' },
    { name: 'StationRow', geo: 'stationRow', what: 'a long table with four stations: open the box, read the letter, wrap, repair: the handlers of a channel pipeline' },
    { name: 'DollShelf', geo: 'dollShelf', what: 'a bench with dolls that wait: the channels of one event loop' },
    { name: 'TowerFlat', geo: 'towerFlat', what: 'a house with five floors and a small lift on its front: a slow client, at the end of the outbound buffer' },
    { name: 'CrateStack', geo: 'crateStack', what: 'blue crates that a company lends, in three stacks: the memory of the allocator, which comes back when the count is 0' },
    { name: 'TubeDesk', geo: 'tubeDesk', what: 'a desk of a store with a clerk, drawers and a mail tube that goes up: a verticle with its fields and its one event loop' },
    { name: 'WorkerBench', geo: 'workerBench', what: 'a back room with a rail for slips and workers: the worker pool of Vert.x, and the rail is the order of one context' },
    { name: 'DentChair', geo: 'dentChair', what: 'a dentist\'s chair with a patient and a lamp: the IO thread and the request that it works on' },
    { name: 'BackRooms', geo: 'backRooms', what: 'four small rooms in a row, each with a chair: the worker threads, or virtual threads when the helpers are pale' },
    { name: 'RuleCard', geo: 'ruleCard', what: 'a large paper card with a coloured band and a word, on a foot: the label of an endpoint or of a handler: its return type, its annotation, its superclass' },
    { name: 'PlankPile', geo: 'plankPile', what: 'a pile of fresh planks with a tree trunk behind it: the file on the disk, whose bytes go out as they are' },
    { name: 'PlankSlide', geo: 'plankSlide', what: 'a wooden slide with a motor, high at the left and low at the right: transferTo, which moves the bytes past your program' },
    { name: 'SawTable', geo: 'sawTable', what: 'a long table with four round saws: a service that permits four calls at the same moment' },
    { name: 'FruitCrate', geo: 'fruitCrate', what: 'an open wooden crate with a large paper label: a generic type, and the word on the label is the type argument' },
    { name: 'SignDoor', geo: 'signDoor', what: 'a doorway with one or two signs over it, and with a lamp: the compiler, and a sign is a bound' },
    { name: 'PairScale', geo: 'pairScale', what: 'a pair of scales on a table, with two plates: the body of a function, which compares two values' },
    { name: 'CrateRack', geo: 'crateRack', what: 'a store shelf with six small crates, each with a label: the many types that one generic class gives, or the code that still has no type argument' },
    { name: 'FruitMachine', geo: 'fruitMachine', what: 'a tall machine with a lever and a window, which gives one fruit: a producer, a type that only gives values out' },
    { name: 'CompostBox', geo: 'compostBox', what: 'a green box for old fruit, with an open lid: a consumer, a type that only takes values in' },
    { name: 'StampPress', geo: 'stampPress', what: 'a machine that prints a word on a paper, with a wheel at its side: an inline function with a reified type parameter, copied at each call' },
    { name: 'BellBoard', geo: 'bellBoard', what: 'a board with six bells, each with a small picture: an event bus, and a bell is a listener' },
    { name: 'GlassCase', geo: 'glassCase', what: 'a glass case on a wooden foot, closed on all sides, with fruit in it: a read-only list, a type that only gives values out' },
    { name: 'DrawerWall', geo: 'drawerWall', what: 'an office cabinet with three wide drawers, each with a word on it: a map, and the word on a drawer is the key' },
    { name: 'GiftBox', geo: 'giftBox', what: 'a paper box with a lid and a ribbon: the thing that a builder makes' },
    { name: 'KeyWall', geo: 'keyWall', what: 'a steel wall with six boxes in a strong room; each box has a number and a key on a hook: the accounts of a ledger, and the key is the lock of the account' },
    { name: 'ChairRoom', geo: 'chairRoom', what: 'a floor with twenty chairs in four rows, and people on some of them: a queue with a limit, or the permits of a semaphore' }
  ];
  Object.assign(D, { LightWall: LightWall, ClerkRow: ClerkRow, EggTray: EggTray, HenHouse: HenHouse, LoadTruck: LoadTruck, StationRow: StationRow, DollShelf: DollShelf, TowerFlat: TowerFlat, CrateStack: CrateStack, TubeDesk: TubeDesk, WorkerBench: WorkerBench, DentChair: DentChair, BackRooms: BackRooms, RuleCard: RuleCard, PlankPile: PlankPile, PlankSlide: PlankSlide, SawTable: SawTable, FruitCrate: FruitCrate, SignDoor: SignDoor, PairScale: PairScale, CrateRack: CrateRack, FruitMachine: FruitMachine, CompostBox: CompostBox, StampPress: StampPress, BellBoard: BellBoard, GlassCase: GlassCase, DrawerWall: DrawerWall, GiftBox: GiftBox, KeyWall: KeyWall, ChairRoom: ChairRoom });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
