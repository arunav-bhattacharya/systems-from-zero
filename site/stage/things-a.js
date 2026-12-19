/* ---- JVM Workbench · more things for the lesson stage: the stories of boot, cls, perf and dop ----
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

  // begin CoffeeMachine
  // CoffeeMachine: a large coffee machine on a stand. In this course: something that takes long to set up, such as an HTTP client, or a process that is warm.
  // o: on (true: a green lamp and steam), cups (0 to 2 cups under it), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre of the machine; floor at y + 50. Outline G.coffeeMachine(x, y).
  function CoffeeMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, hu = 26, hv = 13, s = '', g, i, m = o.cups || 0;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, F - 16, hu, hv, 16, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y, hu - 2, hv - 2, 34, { top: '#f0796d', side: '#b84a40' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-20" y="12" width="40" height="20" rx="2" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-14" cy="6" r="3" fill="' + (o.on ? '#5fae72' : '#cdd5df') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="0" cy="6" r="3.6" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M0,6 l1.6,-2" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M9,6 h9" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>';
    [-9, 9].forEach(function (q) { g += '<path d="M' + (q - 4) + ',12 h8 v3 h-2 v3 h-4 v-3 h-2 z" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; });
    for (i = 0; i < m; i++) { var q = i ? 9 : -9; g += '<path d="M' + (q - 5) + ',23 h10 l-1.6,8 h-6.8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, hv - 2) + '">' + g + '</g>';
    [-12, 0, 12].forEach(function (u) { var c = Q(x, y, u, 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 2) + '" rx="5.4" ry="3" fill="#fff" stroke="' + INK + '" stroke-width="1.1"/>'; });
    if (o.on) [-5, 5].forEach(function (d) { s += '<path d="M' + P([x + d, y - 6]) + ' q-4,-4 0,-7 q3,-3 0,-5" fill="none" stroke="#b9b2aa" stroke-width="2" stroke-linecap="round"/>'; });
    return wrapG('ido-coffeemachine', s, o);
  }
  G.coffeeMachine = function (x, y) { return { x: x, y: y, a: 40, t: 50, hu: 26, hv: 13 }; };
  // end CoffeeMachine

  // begin TeaSet
  // TeaSet: a teapot and cups on a small table. In this course: the answer that one customer gets.
  // o: cups (0 to 2), steam (default true), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.teaSet(x, y).
  function TeaSet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.cups == null ? 1 : o.cups, c;
    if (o.highlight) s += ring(x, y + 26, 28, 24);
    [[-17, 11], [-17, -11], [17, 11], [17, -11]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 21, 15, 4, WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -7, 3);
    s += '<path d="M' + P([c[0] + 10, c[1] - 6]) + ' l9,-9 l3,2 l-8,13 z" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([c[0] - 10, c[1] - 15]) + ' q-11,2 -2,12" fill="none" stroke="' + INK + '" stroke-width="4.4"/><path d="M' + P([c[0] - 10, c[1] - 15]) + ' q-11,2 -2,12" fill="none" stroke="#8fc3e6" stroke-width="2"/>';
    s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 9) + '" rx="12.4" ry="10.6" fill="#a9d3ee" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 18) + '" rx="6.4" ry="2.8" fill="#d9ecf8" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 22) + '" r="2.2" fill="#f0796d" stroke="' + INK + '" stroke-width="1"/>';
    [[10, -8], [15, 7]].slice(0, m).forEach(function (q) { var k = Q(x, y, q[0], q[1]); s += cyl(k[0], k[1] - 7, 5.4, 7, { top: '#b06a34', side: '#fff', round: '#f4f1ec' }, { sw: 1.2 }); if (o.steam !== false) s += '<path d="M' + P([k[0], k[1] - 12]) + ' q-3,-4 0,-7 q3,-4 0,-7" fill="none" stroke="#b9b2aa" stroke-width="1.7" stroke-linecap="round"/>'; });
    return wrapG('ido-teaset', s, o);
  }
  G.teaSet = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 21, hv: 15 }; };
  // end TeaSet

  // begin FireEngine
  // FireEngine: a fire engine with a ladder on its roof. In this course: a program at each start, and what it has ready.
  // o: ladder (default true), lamp (true: the blue lamp shines), water (true: the tank is full, with a drop on the side), highlight, enter, dim.
  // It drives along U. (x, y) is the roof centre; floor at y + 40. Outline G.fireEngine(x, y).
  function FireEngine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, R = { top: '#f0796d', side: '#c4443b' }, hv = 14;
    if (o.highlight) s += ring(x, F, 46, hv + 8);
    function wheel(u) { var k = Q(x, F - 6, u, -hv - 1); return '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="6.4" ry="7.4" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2.6" ry="3" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"/>'; }
    c = Q(x, F - 6, -11, 0); s += prism(c[0], c[1] - 28, 28, hv, 28, R, { sdy: 10, sw: 1.5 });
    s += '<g transform="' + onLeft(c[0], c[1] - 28, hv) + '"><path d="M-28,18 h56" stroke="#fff" stroke-width="3"/><rect x="-23" y="4" width="13" height="10" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="-6" y="4" width="13" height="10" fill="#c9ced6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="17" cy="9" r="5" fill="' + (o.water ? '#7fb2d9' : '#fff') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' + (o.water ? '<path d="M17,5.6 q4,4.4 0,6.4 q-4,-2 0,-6.4 z" fill="#fff"/>' : '') + '</g>';
    var b = Q(x, F - 6, 30, 0); s += prism(b[0], b[1] - 25, 13, hv, 25, R, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(b[0], b[1] - 25, hv) + '"><rect x="-9" y="4" width="17" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/></g><g transform="matrix(1 -.5 0 1 ' + n(b[0] + 13) + ' ' + n(b[1] - 25 + 6.5) + ')"><rect x="-11" y="4" width="22" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><circle cx="-9" cy="20" r="2.4" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="9" cy="20" r="2.4" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    s += wheel(-26) + wheel(2) + wheel(30);
    var l = Q(b[0], b[1] - 25, 0, 0); if (o.lamp) s += '<circle cx="' + n(l[0]) + '" cy="' + n(l[1] - 5) + '" r="13" fill="#7fb2ff" opacity=".35"/>'; s += cyl(l[0], l[1] - 6, 4.4, 6, { top: o.lamp ? '#7fb2ff' : '#b9c4d6', side: o.lamp ? '#3f7fe0' : '#8e94a1', round: o.lamp ? '#5d97f0' : '#a3abba' }, { sw: 1.2 });
    if (o.ladder !== false) {
      var A = Q(c[0], c[1] - 33, -32, -5), B = Q(c[0], c[1] - 33, 30, -5), C = Q(c[0], c[1] - 33, -32, 5), E = Q(c[0], c[1] - 33, 30, 5), i, d = 'M' + P(A) + ' L' + P(B) + ' M' + P(C) + ' L' + P(E);
      for (i = 0; i < 8; i++) { var q1 = Q(c[0], c[1] - 33, -28 + i * 8, -5), q2 = Q(c[0], c[1] - 33, -28 + i * 8, 5); d += ' M' + P(q1) + ' L' + P(q2); }
      s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round" fill="none"/><path d="' + d + '" stroke="#e6e9ef" stroke-width="2" stroke-linecap="round" fill="none"/>';
    }
    return wrapG('ido-fireengine', '<g transform="translate(' + P([x, F]) + ') scale(.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.fireEngine = function (x, y) { return { x: x, y: y + 6, a: 44, t: 34, hu: 35, hv: 13 }; };
  // end FireEngine

  // begin CoatHooks
  // CoatHooks: a wall with three hooks for the coats and helmets of a crew, and a box in front. In this course: classes that are ready to use (on the hooks), or not (in the box).
  // o: coats (0 to 3 coats that hang ready; the others are in the box), highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge; floor at y + 52. Outline G.coatHooks(x, y).
  function CoatHooks(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 52, hu = 32, s = '', g = '', i, m = o.coats == null ? 3 : o.coats, c;
    if (o.highlight) s += ring(x, F, hu + 8, 18);
    s += prism(x, F - 4, hu, 8, 4, 'slab', { sdy: 3, sw: 1.2 }) + prism(x, y, hu, 2.5, 48, WOOD, { shadow: false, sw: 1.5 });
    for (i = 0; i < 3; i++) {
      var a = -20 + i * 20;
      g += '<path d="M' + a + ',6 v4" stroke="' + INK + '" stroke-width="2.4"' + NS + '/>';
      if (i < m) g += '<path d="M' + (a - 7) + ',17 q7,-5 14,0 l1.6,21 h-17.2 z" fill="#3f4f78" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/><path d="M' + (a - 7.8) + ',28 h15.6" stroke="#ffd45e" stroke-width="3"/><path d="M' + a + ',15 v23" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + (a - 7) + ',13 q0,-9 7,-9 q7,0 7,9 z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    }
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    if (m < 3) { c = Q(x, F, 4, -16); s += prism(c[0], c[1] - 12, 15, 9, 12, { top: '#8a5a34', side: '#c79a57' }, { shadow: false, sw: 1.3 }); for (i = 0; i < 3 - m; i++) { var q = Q(c[0], c[1] - 13, -8 + i * 8, 0); s += '<path d="M' + P([q[0] - 6, q[1] + 2]) + ' q0,-9 6,-9 q6,0 6,9 z" fill="#ffd45e" stroke="' + INK + '" stroke-width="1.2"/>'; } }
    return wrapG('ido-coathooks', s, o);
  }
  G.coatHooks = function (x, y) { return { x: x, y: y, a: 42, t: 52, hu: 32, hv: 10 }; };
  // end CoatHooks

  // begin FireHouse
  // FireHouse: the small house of House, with a fire in it. In this course: the user who waits for the first answer.
  // o: fire (default true), highlight, enter, dim. (x, y) is as in House; floor at y + 34. Outline G.fireHouse(x, y).
  function FireHouse(o) {
    o = o || {}; var x = o.x, y = o.y, s = D.House({ x: x, y: y, highlight: o.highlight }), F = y + 34, f = function (a, b, k) { return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><path d="M0,0 q-11,-5 -7,-14 q2,3 4,3 q-2,-9 5,-14 q0,7 4,9 q2,-2 2,-4 q7,11 -2,20 z" fill="#f28c38" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M0,-1 q-5,-3 -2,-8 q2,1 3,-4 q5,6 2,11 z" fill="#ffd45e"/></g>'; };
    if (o.fire !== false) s += f(x + 4, y - 10, 1.15) + f(x + 22, y + 2, .9) + f(x - 14, y + 22, .8);
    return wrapG('ido-firehouse', '<g transform="translate(' + P([x, F]) + ') scale(.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.fireHouse = function (x, y) { return { x: x, y: y + 6, a: 40, t: 28, hu: 22, hv: 17 }; };
  // end FireHouse

  // begin StreetMap
  // StreetMap: a street plan on a stand, with a river and one bridge. In this course: the code in a JAR file.
  // o: closed (true: a red cross on the bridge), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 46. Outline G.streetMap(x, y).
  function StreetMap(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, s = '', g;
    if (o.highlight) s += ring(x, y + 46, hu + 7, 16);
    s += prism(x, y + 42, hu - 5, 8, 4, 'slab', { sdy: 3, sw: 1.2 }) + prism(x, y, hu, 2.5, 42, WOOD, { shadow: false, sw: 1.5 });
    g = '<rect x="-24" y="3" width="48" height="35" fill="#eef4e4" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-24,24 q12,-7 24,-2 t24,-4 v7 q-12,6 -24,3 t-24,4 z" fill="#a9d3ee"/><path d="M-12,3 v35 M10,3 v35 M-24,12 h48 M-24,34 h48" stroke="#fff" stroke-width="4.4"/><path d="M-12,3 v35 M10,3 v35 M-24,12 h48 M-24,34 h48" stroke="#c9b48c" stroke-width="1.3"/>';
    [[-21, 5], [-7, 5], [0, 5], [15, 5], [-7, 14], [1, 14], [15, 13]].forEach(function (q, i) { g += '<rect x="' + q[0] + '" y="' + q[1] + '" width="5" height="4.4" fill="' + ['#f0796d', '#ffd45e', '#9db4c9'][i % 3] + '"/>'; });
    if (o.closed) g += '<path d="M4.6,19 l10.8,10.8 M15.4,19 l-10.8,10.8" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M4.6,19 l10.8,10.8 M15.4,19 l-10.8,10.8" stroke="#e5534b" stroke-width="3.2" stroke-linecap="round"/>';
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    return wrapG('ido-streetmap', s, o);
  }
  G.streetMap = function (x, y) { return { x: x, y: y, a: 30, t: 46, hu: 27, hv: 8 }; };
  // end StreetMap

  // begin ShopVan
  // ShopVan: a van with an open side: a counter, a seller and goods. In this course: a native image, which has only what the build put into it.
  // o: goods (0 to 4), open (default true: the side is open), seller (default true), shirt, skin, hair, highlight, enter, dim.
  // It stands along U. (x, y) is the roof centre; floor at y + 44. Outline G.shopVan(x, y).
  function ShopVan(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', c, b, hv = 15, B = { top: '#bfe3cd', side: '#5fae86' }, m = o.goods == null ? 4 : o.goods, g, i;
    if (o.highlight) s += ring(x, F, 43, hv + 10);
    c = Q(x, F - 6, -8, 0); s += prism(c[0], c[1] - 38, 28, hv, 38, B, { sdy: 9, sw: 1.5 });
    g = '<path d="M-28,30 h56" stroke="#fff" stroke-width="2.6"/>';
    if (o.open !== false) {
      g += '<rect x="-23" y="5" width="44" height="20" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
      if (o.seller !== false) g += '<path d="M9,25 v-6 q0,-3.4 5,-3.4 q5,0 5,3.4 v6 z" fill="' + (o.shirt || '#f2a65a') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="14" cy="11.4" r="4.2" fill="' + (o.skin || '#f1c9a5') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M9.6,10.8 q0,-5 4.4,-5 q4.4,0 4.4,5 q-4,-2.6 -8.8,0 z" fill="' + (o.hair || '#7a4a24') + '"/>';
      for (i = 0; i < m; i++) g += ['<rect x="-21" y="15" width="6" height="10" fill="#f0796d"/>', '<circle cx="-10" cy="21" r="4" fill="#ffd45e"/>', '<rect x="-4.6" y="17" width="5" height="8" fill="#8fc3e6"/>', '<path d="M2,25 l2.6,-9 l2.6,9 z" fill="#bfe3b4"/>'][i].replace('/>', ' stroke="' + INK + '" stroke-width=".9"' + NS + '/>');
    } else g += '<rect x="-23" y="5" width="44" height="20" fill="#cfe9da" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-23,10 h44 M-23,15 h44 M-23,20 h44" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(c[0], c[1] - 38, hv) + '">' + g + '</g>';
    b = Q(x, F - 6, 30, 0); s += prism(b[0], b[1] - 24, 10, hv, 24, B, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(b[0], b[1] - 24, hv) + '"><rect x="-7" y="3.6" width="13" height="9" rx="1.2" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g><g transform="matrix(1 -.5 0 1 ' + n(b[0] + 10) + ' ' + n(b[1] - 24 + 5) + ')"><rect x="-12" y="3.6" width="24" height="10" rx="1.4" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><circle cx="-10" cy="19" r="2.3" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="10" cy="19" r="2.3" fill="#ffd45e" stroke="' + INK + '" stroke-width="1"' + NS + '/></g>';
    [-24, 24].forEach(function (u) { var k = Q(x, F - 6, u, -hv - 1); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="6" ry="7" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2.4" ry="2.8" fill="#c9ced6" stroke="' + INK + '" stroke-width="1"/>'; });
    if (o.open !== false) { var a1 = Q(c[0], c[1] - 35, -24, -hv), a2 = Q(c[0], c[1] - 35, 22, -hv), a3 = Q(c[0], c[1] - 41, 22, -hv - 12), a4 = Q(c[0], c[1] - 41, -24, -hv - 12), C = ['#f0796d', '#fffaf0']; for (i = 0; i < 6; i++) { var f = function (p, q, t) { return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; }; s += '<path d="' + poly([f(a1, a2, i / 6), f(a1, a2, (i + 1) / 6), f(a4, a3, (i + 1) / 6), f(a4, a3, i / 6)]) + '" fill="' + C[i % 2] + '" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/>'; } }
    return wrapG('ido-shopvan', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.shopVan = function (x, y) { return { x: x, y: y + 7, a: 42, t: 37, hu: 31, hv: 14 }; };
  // end ShopVan

  // begin Factory
  // Factory: a small factory with a saw roof and a chimney. In this course: the build, which makes a finished program.
  // o: run (default true: smoke), highlight, enter, dim. Its front is along U. (x, y) is the top of the walls; floor at y + 34. Outline G.factory(x, y).
  function Factory(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 31, hv = 18, s = '', i, c, W = { top: '#d9a58b', side: '#b5674f' };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    c = Q(x, y, -20, 11); s += cyl(c[0], c[1] - 26, 5.4, 30, { top: '#3a2f3b', side: '#b5674f', round: '#c98a6b' }, { sw: 1.3 });
    if (o.run !== false) s += '<path d="M' + P([c[0], c[1] - 31]) + ' q-6,-5 1,-9 q7,-4 1,-9" fill="none" stroke="#a7a1a8" stroke-width="4" stroke-linecap="round"/>';
    s += prism(x, y, hu, hv, 34, W, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) { var u0 = -hu + i * 2 * hu / 3, u1 = u0 + 2 * hu / 3, A = Q(x, y, u0, -hv), B = Q(x, y, u1, -hv), T = Q(x, y, u1, -hv, 13), A2 = Q(x, y, u0, hv), T2 = Q(x, y, u1, hv, 13), B2 = Q(x, y, u1, hv); s += '<path d="' + poly([A, T, T2, A2]) + '" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="' + poly([A, B, T]) + '" fill="#c98a6b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>' + '<path d="' + poly([B, T, T2, B2]) + '" fill="#8fb8d9" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-26" y="12" width="24" height="22" fill="#5b4a55" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-26,17 h24 M-26,22 h24 M-26,27 h24" stroke="#fff" stroke-opacity=".3" stroke-width="1"/><rect x="5" y="12" width="8" height="8" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><rect x="17" y="12" width="8" height="8" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    return wrapG('ido-factory', '<g transform="translate(' + P([x, F]) + ') scale(0.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.factory = function (x, y) { return { x: x, y: y + 4, a: 62, t: 30, hu: 26, hv: 15 }; };
  // end Factory

  // begin Barn
  // Barn: a small red barn with a cow in its door. In this course: the user, who needs one thing from the program.
  // o: lit (true: the lamp in the barn is on), calf (true: a calf stands in front), highlight, enter, dim.
  // Its front is along U. (x, y) is the top of the walls; floor at y + 30. Outline G.barn(x, y).
  function Barn(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, hu = 25, hv = 18, s = '', g;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 10);
    s += prism(x, y, hu, hv, 30, { top: '#e07a68', side: '#b84a40' }, { sdy: 4, sw: 1.5 });
    var A = Q(x, y, -hu - 3, -hv - 3), B = Q(x, y, hu + 3, -hv - 3), C = Q(x, y, hu + 3, 0, 19), D1 = Q(x, y, -hu - 3, 0, 19), E = Q(x, y, hu + 3, hv + 3);
    s += '<path d="' + poly([Q(x, y, hu, -hv), Q(x, y, hu, 0, 18), Q(x, y, hu, hv)]) + '" fill="#a5433a" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([C, D1, Q(x, y, -hu - 3, hv + 3), E]) + '" fill="#5f6b80" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([A, B, C, D1]) + '" fill="#8b98ad" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    g = '<path d="M-13,30 v-19 h26 v19 z" fill="' + (o.lit ? '#ffe08a' : '#2f2836') + '" stroke="#fff" stroke-width="2.4"/><path d="M-13,30 v-19 h26 v19" fill="none" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    g += '<path d="M-7,30 v-8 q7,-4 14,0 v8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><ellipse cx="0" cy="19" rx="5" ry="5.6" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M-5,16 l-4,-1.4 M5,16 l4,-1.4" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/><path d="M-5,17 q0,-4 4,-4 v5 z" fill="#4a4048"/><ellipse cx="0" cy="22" rx="3.8" ry="2.6" fill="#f3b6ae" stroke="' + INK + '" stroke-width=".9"' + NS + '/><circle cx="-2" cy="18" r=".9" fill="' + INK + '"/><circle cx="2" cy="18" r=".9" fill="' + INK + '"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.calf) { var k = Q(x, F, 6, -30); s += '<g transform="translate(' + P(k) + ')"><path d="M-8,0 v-8 M-4,1 v-8 M4,2 v-8 M8,1 v-8" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M-8,0 v-8 M-4,1 v-8 M4,2 v-8 M8,1 v-8" stroke="#e9c9a4" stroke-width="1.6" stroke-linecap="round"/><rect x="-11" y="-16" width="21" height="10" rx="5" fill="#e9c9a4" stroke="' + INK + '" stroke-width="1.3"/><circle cx="-13" cy="-17" r="5" fill="#e9c9a4" stroke="' + INK + '" stroke-width="1.3"/><path d="M-9,-21 l4,-2" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/><ellipse cx="-16" cy="-15.4" rx="2.6" ry="2" fill="#f3b6ae" stroke="' + INK + '" stroke-width=".9"/><circle cx="-13" cy="-18.4" r=".9" fill="' + INK + '"/></g>'; }
    return wrapG('ido-barn', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.barn = function (x, y) { return { x: x, y: y + 5, a: 40, t: 25, hu: 22, hv: 16 }; };
  // end Barn

  // begin OldCamera
  // OldCamera: an old camera on three legs. In this course: the tool that saves a full process, a checkpoint.
  // o: flash (true: the light of the click), highlight, enter, dim. It looks along U. (x, y) is the top of the box; floor at y + 54. Outline G.oldCamera(x, y).
  function OldCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', c;
    if (o.highlight) s += ring(x, F, 24, 24);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".18"/>';
    [[0, -8], [-19, 4], [19, 6]].forEach(function (q) { var d = 'M' + P([x, y + 22]) + ' L' + P([x + q[0], F + q[1] - 2]); s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="' + d + '" stroke="#c79a57" stroke-width="2.6" stroke-linecap="round"/>'; });
    s += prism(x, y + 20, 10, 9, 3, WOOD, { shadow: false, sw: 1.2 });
    c = Q(x, y, -7, 0); s += prism(c[0], c[1], 8, 13, 22, WOOD, { shadow: false, sw: 1.4 });
    [0, 1, 2].forEach(function (i) { var k = Q(x, y + 3, 3 + i * 4, 0); s += prism(k[0], k[1], 2, 11 - i, 16 - i, { top: '#6b4a5a', side: '#3a2f3b' }, { shadow: false, sw: 1 }); });
    c = Q(x, y + 4, 15, 0); s += prism(c[0], c[1], 2.4, 9, 14, WOOD, { shadow: false, sw: 1.2 });
    c = Q(x, y + 4, 18, 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 7) + '" rx="5.6" ry="6.6" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(c[0] + .8) + '" cy="' + n(c[1] + 7.4) + '" rx="3.2" ry="4" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1"/>';
    if (o.flash) { c = Q(x, y + 4, 30, 0); for (var i = 0; i < 8; i++) { var t = Math.PI * i / 4 + .2; s += '<path d="M' + P([c[0] + Math.cos(t) * 7, c[1] + Math.sin(t) * 6]) + ' L' + P([c[0] + Math.cos(t) * 13, c[1] + Math.sin(t) * 11]) + '" stroke="#e0a526" stroke-width="2.6" stroke-linecap="round"/>'; } s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="5" fill="#ffe08a" stroke="' + INK + '" stroke-width="1.1"/>'; }
    return wrapG('ido-oldcamera', s, o);
  }
  G.oldCamera = function (x, y) { return { x: x, y: y, a: 34, t: 54, hu: 14, hv: 12 }; };
  // end OldCamera

  // begin BigPhoto
  // BigPhoto: a large photo of a coffee bar on a stand. In this course: the saved memory of a process; each restore steps into it.
  // o: black (true: the photo failed), n (1 to 3: that many photos behind each other), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 48. Outline G.bigPhoto(x, y).
  function BigPhoto(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 25, s = '', m = o.n || 1, i;
    if (o.highlight) s += ring(x, y + 48, hu + 7, 12 + m * 5);
    for (i = m - 1; i >= 0; i--) {
      var c = Q(x, y, 0, (i - (m - 1) / 2) * 13), g;
      s += prism(c[0], c[1] + 44, hu - 4, 6, 4, 'slab', { sdy: 3, sw: 1.1 }) + prism(c[0], c[1], hu, 2, 44, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1.4 });
      g = '<rect x="-21" y="4" width="42" height="32" fill="' + (o.black ? '#2b2833' : '#cfe6f5') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      if (!o.black) g += '<rect x="-21" y="27" width="42" height="9" fill="#d6ab72"/><rect x="-16" y="13" width="17" height="14" fill="#f0796d" stroke="' + INK + '" stroke-width="1"' + NS + '/><rect x="-13" y="18" width="11" height="7" fill="#3a2f3b"/><circle cx="10" cy="14" r="4" fill="#f1c9a5" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M4,27 v-5 q0,-4 6,-4 q6,0 6,4 v5 z" fill="#b79ce6" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      s += '<g transform="' + onLeft(c[0], c[1], 2) + '">' + g + '</g>';
    }
    return wrapG('ido-bigphoto', s, o);
  }
  G.bigPhoto = function (x, y) { return { x: x, y: y, a: 32, t: 48, hu: 25, hv: 9 }; };
  // end BigPhoto

  // begin CrownStand
  // CrownStand: a crown on a red cushion on a stand. In this course: a class of the program, which some step makes ready.
  // o: stones (default true: it has its stones, so it is ready), broken (true: it is in two parts, with a red tag), paper (true: a false crown), small (true: it is too small), n (2: two equal crowns), empty (true: only the cushion), highlight, enter, dim.
  // (x, y) is the top-face centre of the stand; floor at y + 34. Outline G.crownStand(x, y).
  function CrownStand(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', hu = o.n === 2 ? 27 : 17, hv = 15;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 34, { top: '#f4f1ec', side: '#cfc5d8' }, { sdy: 4, sw: 1.5 }) + prism(x, y - 5, hu - 4, hv - 4, 5, { top: '#e5534b', side: '#a5352f' }, { shadow: false, sw: 1.3 });
    function crown(a, b, k) {
      var gold = o.paper ? '#f1ead8' : '#f5c542', d = o.paper ? '#d8cdb2' : '#d79a1e', g = '';
      g += '<path d="M-12,0 L-14,-15 L-7,-8 L0,-19 L7,-8 L14,-15 L12,0 A12,4.4 0 0 1 -12,0 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M-12,-1 A12,4.4 0 0 0 12,-1 L12,3 A12,4.4 0 0 1 -12,3 Z" fill="' + d + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
      if (o.stones !== false && !o.paper) g += '<circle cx="-14" cy="-16" r="2.6" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/><circle cx="0" cy="-20" r="3" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1"/><circle cx="14" cy="-16" r="2.6" fill="#5fae72" stroke="' + INK + '" stroke-width="1"/>';
      if (o.broken) g = '<g transform="rotate(-24) translate(-5,2)"><path d="M-9,0 L-11,-14 L-4,-7 L1,-15 L-1,-8 L2,-4 L-1,2 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/></g><g transform="rotate(30) translate(6,-4)"><path d="M9,0 L11,-14 L4,-7 L0,-12 L2,-6 L-1,-2 L2,3 Z" fill="' + gold + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/></g><path d="M12,2 l14,4 l-2,9 l-14,-4 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
      return '<g transform="translate(' + P([a, b]) + ') scale(' + (o.small ? .6 : k) + ')">' + g + '</g>';
    }
    if (!o.empty) { if (o.n === 2) { var a = Q(x, y - 8, -12, 0), b = Q(x, y - 8, 13, 0); s += crown(a[0], a[1], .78) + crown(b[0], b[1], .78); } else s += crown(x, y - 8, 1.1); }
    return wrapG('ido-crownstand', s, o);
  }
  G.crownStand = function (x, y) { return { x: x, y: y - 4, a: 56, t: 38, hu: 18, hv: 15 }; };
  // end CrownStand

  // begin KingActor
  // KingActor: a person in the red robe of a king. In this course: the code that needs a class to go on.
  // o: crown ('ok' | 'small' | none), sad, skin, hair, face, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.kingActor(x, y).
  function KingActor(o) {
    o = o || {}; var x = o.x, y = o.y, f = o.face === 'right' ? 1 : -1, s, hy = y - 15;
    s = D.Person({ x: x, y: y, shirt: 'purple', skin: o.skin || 'mid', hair: o.hair || '#8d8790', face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 10, y - 2]) + ' q10,8 20,0 l6,36 q-16,8 -32,0 z" fill="#c4443b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([x - 2.4, y + 2]) + ' l-2,34 h8.8 l-2,-34 z" fill="#fff" stroke="' + INK + '" stroke-width="1"/><path d="M' + P([x - 12, y - 1]) + ' q12,10 24,0 q0,6 -12,8 q-12,-2 -12,-8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.2"/>';
    if (o.crown) { var k = o.crown === 'small' ? .42 : .74; s += '<g transform="translate(' + P([x + f * .6, hy - 3]) + ') scale(' + k + ')"><path d="M-12,0 L-14,-14 L-7,-7 L0,-18 L7,-7 L14,-14 L12,0 A12,4 0 0 1 -12,0 Z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.8" stroke-linejoin="round"/><circle cx="0" cy="-19" r="3" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.3"/></g>'; }
    return wrapG('ido-kingactor', s, o);
  }
  G.kingActor = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end KingActor

  // begin PuppetStage
  // PuppetStage: a small puppet theatre with a red roof. In this course: the result of a method that the user sees.
  // o: moon (0: none, 1: it is half up, 2: high), sun (true), dragon (true: a green dragon on two strings), open (default true), highlight, enter, dim.
  // (x, y) is the top-face centre of the roof; its face is along U; floor at y + 58. Outline G.puppetStage(x, y).
  function PuppetStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, hu = 32, hv = 11, s = '', c, g, night = o.moon && !o.sun;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, y + 2, hu, hv, 56, { top: '#e5534b', side: '#b5403a' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="' + (-hu + 6) + '" y="9" width="' + (2 * hu - 12) + '" height="32" fill="' + (night ? '#3c4f86' : '#bfe0f5') + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M' + (-hu + 6) + ',41 v-5 q8,-6 16,-1 q10,-7 18,-1 q8,-5 18,1 v6 z" fill="#7fb98a"/>';
    if (o.sun) g += '<circle cx="-12" cy="19" r="6" fill="#ffd24a" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    if (o.moon) { var my = o.moon === 1 ? 24 : 18; g += '<path d="M13,' + (my - 8) + ' a8,8 0 1 0 5,13 a7,7 0 0 1 -5,-13 z" fill="#fff6c9" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>'; }
    if (o.dragon) g += '<g transform="translate(-5,1)"><path d="M-8,9 V27 M4,9 V29" stroke="' + INK + '" stroke-width=".8"' + NS + '/><path d="M-17,30 l3,-5 h8 l2,4 l8,0 l8,-5 l-3,9 l-6,4 h-12 l-3,-4 z" fill="#5fae72" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/><circle cx="-11" cy="28" r="1.1" fill="' + INK + '"/></g>';
    if (o.open === false) g += '<rect x="' + (-hu + 6) + '" y="9" width="' + (2 * hu - 12) + '" height="32" fill="#c4443b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-16,9 v32 M-6,9 v32 M6,9 v32 M16,9 v32" stroke="#7d211c" stroke-width="1.2"/>';
    else g += '<path d="M' + (-hu + 6) + ',9 h9 q-1,16 -9,22 z M' + (hu - 6) + ',9 h-9 q1,16 9,22 z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/>';
    g += '<path d="M' + (-hu + 3) + ',5 h' + (2 * hu - 6) + ' v5 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4.2,5 -8.3,0 q-4,5 -8.2,0 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y + 2, hv) + '">' + g + '</g>';
    return wrapG('ido-puppetstage', s, o);
  }
  G.puppetStage = function (x, y) { return { x: x, y: y, a: 46, t: 58, hu: 32, hv: 11 }; };
  // end PuppetStage

  // begin CueDesk
  // CueDesk: a person behind a small desk, with a pile of cards on it. In this course: an instruction, the operand stack and its slots.
  // o: cards (0 to 4), shirt, skin, hair, bun, glasses, face, highlight, enter, dim. (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.cueDesk(x, y).
  function CueDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, m = o.cards == null ? 2 : o.cards;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 3, 27); s += D.Person({ x: c[0], y: c[1] - 13, shirt: o.shirt || 'yellow', skin: o.skin || 'light', hair: o.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 16) + '">'; [-19, 0, 19].forEach(function (u) { s += '<rect x="' + (u - 7) + '" y="6" width="14" height="13" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M' + (u - 4) + ',10 h8 M' + (u - 4) + ',14 h5" stroke="#8d8790" stroke-width="1.3"/>'; }); s += '</g>';
    for (i = 0; i < m; i++) { c = Q(x, y - 4 - i * 5, 2, -1); s += prism(c[0], c[1], 10, 8, 4, i % 2 ? { top: '#fff', side: '#d8dde6' } : { top: '#f5c542', side: '#c99a24' }, { shadow: false, sw: 1.2 }); }
    return wrapG('ido-cuedesk', s, o);
  }
  G.cueDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end CueDesk

  // begin PuppetMan
  // PuppetMan: a person with a puppet on strings in front. In this course: the method that a call reaches.
  // o: puppet ('dragon' | 'moon' | none), shirt, skin, hair, glasses, face, sad, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.puppetMan(x, y).
  function PuppetMan(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', a = x - 20;
    s = D.Person({ x: x, y: y, shirt: o.shirt || 'green', skin: o.skin || 'deep', hair: o.hair, glasses: o.glasses, face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 7, y + 7]) + ' L' + P([a + 3, y + 5]) + '" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([x - 7, y + 7]) + ' L' + P([a + 3, y + 5]) + '" stroke="#f1c9a5" stroke-width="3.4" stroke-linecap="round"/>';
    s += '<path d="M' + P([a - 8, y + 5]) + ' L' + P([a + 8, y + 1]) + ' M' + P([a - 5, y + 0]) + ' L' + P([a + 5, y + 6]) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/>';
    if (o.puppet) s += '<path d="M' + P([a - 7, y + 5]) + ' V' + n(y + 24) + ' M' + P([a + 7, y + 2]) + ' V' + n(y + 24) + '" stroke="' + INK + '" stroke-width="1"/>';
    if (o.puppet === 'moon') s += '<path transform="translate(' + P([a, y + 28]) + ')" d="M3,-9 a9,9 0 1 0 6,14 a8,8 0 0 1 -6,-14 z" fill="#fff6c9" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    if (o.puppet === 'dragon') s += '<path transform="translate(' + P([a + 2, y + 2]) + ')" d="M-16,28 l4,-6 h8 l2,4 l8,0 l7,-6 l-2,10 l-6,5 h-13 l-2,-4 z" fill="#5fae72" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    return wrapG('ido-puppetman', s, o);
  }
  G.puppetMan = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end PuppetMan

  // begin SoloStage
  // SoloStage: a small round stage with a child in a star dress. In this course: the user who waits for the first run of a line.
  // o: light (true: a lamp on a post lights the child; false: the lamp is off), sad, highlight, enter, dim. (x, y) is the outline top of a Person; floor at y + 46. Outline G.soloStage(x, y).
  function SoloStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', lx = x - 27;
    if (o.highlight) s += ring(x, F + 4, 28, 28);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F + 5) + '" rx="32" ry="15" fill="' + INK + '"/><path d="M' + P([x - 31, F - 2]) + ' v6 a31,14 0 0 0 62,0 v-6 z" fill="#c79a57" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(F - 2) + '" rx="31" ry="14" fill="' + (o.light ? '#fff0b8' : '#ecd2a6') + '" stroke="' + INK + '" stroke-width="1.4"/>';
    s += '<path d="M' + P([lx, F - 1]) + ' V' + n(y - 16) + '" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P([lx, F - 1]) + ' V' + n(y - 16) + '" stroke="#8d93a5" stroke-width="2" stroke-linecap="round"/>';
    if (o.light) s += '<path d="M' + P([lx + 8, y - 20]) + ' L' + P([x + 26, F - 10]) + ' L' + P([x - 12, F + 6]) + ' z" fill="#ffe08a" opacity=".55"/>';
    s += '<g transform="translate(' + P([lx, y - 18]) + ') rotate(38)"><rect x="-6" y="-6" width="15" height="12" rx="2" fill="#3a3f55" stroke="' + INK + '" stroke-width="1.5"/><rect x="8" y="-7" width="4" height="14" rx="1.5" fill="' + (o.light ? '#ffd24a' : '#8d93a5') + '" stroke="' + INK + '" stroke-width="1.2"/></g>';
    var k = .84, p = D.Person({ x: 0, y: 0, shirt: 'yellow', skin: 'mid', hair: '#3b2a20', bun: true, face: 'left', hold: 'none', sad: o.sad });
    s += '<g transform="translate(' + P([x + 2, y + 5]) + ') scale(' + k + ')">' + p + '<path d="M-8,10 h16 l8,20 q-16,7 -32,0 z" fill="#b79ce6" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M0,15 l1.7,3.6 3.9,.4 -2.9,2.6 .8,3.9 -3.5,-2 -3.5,2 .8,-3.9 -2.9,-2.6 3.9,-.4 z" fill="#ffd24a" stroke="' + INK + '" stroke-width=".8"/></g>';
    return wrapG('ido-solostage', s, o);
  }
  G.soloStage = function (x, y) { return { x: x, y: y, a: 50, t: 46, hu: 22, hv: 22 }; };
  // end SoloStage

  // begin LightDesk
  // LightDesk: a person behind a desk with sliders for the stage light. In this course: the thread that runs a line with invokedynamic.
  // o: slips (0 to 5 paper slips on the desk, one object each), on (0 to 5 lamps are lit), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.lightDesk(x, y).
  function LightDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, g = '';
    if (o.highlight) s += ring(x, F, 40, 24);
    c = Q(x, y, 4, 28); s += D.Person({ x: c[0], y: c[1] - 13, shirt: o.shirt || 'blue', skin: o.skin || 'light', hair: o.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, 33, 17, 26, { top: '#4a5070', side: '#2f3450' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 5; i++) { c = Q(x, y, -22 + i * 11, 0); var a = Q(x, y, -22 + i * 11, -9), b = Q(x, y, -22 + i * 11, 10), t = [.3, .7, .45, .8, .55][i], k = [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]; s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="#12162a" stroke-width="2.4" stroke-linecap="round"/>' + prism(k[0], k[1] - 2, 2.6, 1.8, 2.6, { top: '#f5c542', side: '#c99a24' }, { shadow: false, sw: .9 }); }
    g = ''; for (i = 0; i < 5; i++) g += '<circle cx="' + (-22 + i * 11) + '" cy="12" r="3.4" fill="' + (i < (o.on || 0) ? '#ffd24a' : '#6b7192') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 17) + '">' + g + '</g>';
    for (i = 0; i < (o.slips || 0); i++) { c = Q(x, y - 1 - i * 1.5, [-20, 10, -6, 20, 2][i], [4, -8, -6, 8, 6][i]); s += prism(c[0], c[1], 6, 5, 1, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1 }); }
    return wrapG('ido-lightdesk', s, o);
  }
  G.lightDesk = function (x, y) { return { x: x, y: y, a: 47, t: 26, hu: 34, hv: 18 }; };
  // end LightDesk

  // begin FilmCamera
  // FilmCamera: a film camera with two reels on three legs. In this course: the code that calls an interface.
  // o: on (true: a red lamp, it records), highlight, enter, dim. (x, y) is the top of the box; floor at y + 46. Outline G.filmCamera(x, y).
  function FilmCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', c;
    if (o.highlight) s += ring(x, F, 24, 24);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="20" ry="9" fill="' + SHADOW + '" opacity=".18"/>';
    [[0, -8], [-18, 4], [18, 6]].forEach(function (q) { var d = 'M' + P([x, y + 16]) + ' L' + P([x + q[0], F + q[1] - 2]); s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round"/><path d="' + d + '" stroke="#8d93a5" stroke-width="2.2" stroke-linecap="round"/>'; });
    s += prism(x, y, 16, 8, 18, { top: '#6b7192', side: '#3a3f55' }, { shadow: false, sw: 1.5 });
    c = Q(x, y + 4, 19, 0); s += prism(c[0], c[1], 5, 5, 8, { top: '#4a5070', side: '#23273d' }, { shadow: false, sw: 1.2 });
    [[-8, 9], [8, 7.6]].forEach(function (q) { c = Q(x, y, q[0], 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - q[1]) + '" rx="' + (q[1] * .9) + '" ry="' + q[1] + '" fill="#4a5070" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - q[1]) + '" rx="' + (q[1] * .42) + '" ry="' + (q[1] * .48) + '" fill="#cfd5e6" stroke="' + INK + '" stroke-width="1"/>'; });
    if (o.on) { c = Q(x, y + 7, 4, 8); s += '<circle cx="' + n(c[0] - 12) + '" cy="' + n(c[1] + 8) + '" r="2.8" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>'; }
    return wrapG('ido-filmcamera', s, o);
  }
  G.filmCamera = function (x, y) { return { x: x, y: y, a: 52, t: 46, hu: 15, hv: 14 }; };
  // end FilmCamera

  // begin MovieStar
  // MovieStar: an actor with a gold scarf and dark glasses. In this course: the target, or with a notebook the proxy in front of it.
  // o: note (true: holds a notebook), sad, skin, hair, face, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.movieStar(x, y).
  function MovieStar(o) {
    o = o || {}; var x = o.x, y = o.y, f = o.face === 'right' ? 1 : -1, hy = y - 13;
    var s = D.Person({ x: x, y: y, shirt: 'purple', skin: o.skin || 'mid', hair: o.hair || '#c98d3a', face: o.face || 'left', sad: o.sad, hold: 'none', highlight: o.highlight });
    s += '<path d="M' + P([x - 8, y - 2]) + ' q8,7 16,0 l1,5 q-9,6 -18,0 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M' + P([x + f * 4 - 2.5, y + 4]) + ' h5 l1.5,14 h-7 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x + f * 3 - 8, hy - .5]) + ' h6 v2 q-3,4 -6,0 z M' + P([x + f * 3 + 1, hy - .5]) + ' h6 v2 q-3,4 -6,0 z M' + P([x + f * 3 - 3, hy]) + ' h5" fill="' + INK + '" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    if (o.note) s += '<g transform="translate(' + P([x + f * 12, y + 14]) + ') rotate(-8)"><rect x="-6.5" y="-8" width="13" height="16" rx="1.5" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/><path d="M-3.5,-3 h7 M-3.5,1 h7 M-3.5,5 h4" stroke="#5d8fc7" stroke-width="1.3"/></g>';
    return wrapG('ido-moviestar', s, o);
  }
  G.movieStar = function (x, y) { return { x: x, y: y, a: 24, t: 41, hu: 13, hv: 13 }; };
  // end MovieStar

  // begin StarDesk
  // StarDesk: a counter with the sign "gate", and behind it an actor with a gold scarf and dark glasses. In this course: the proxy in front of its target.
  // o: sad, highlight, enter, dim. (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.starDesk(x, y).
  function StarDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c = Q(x, y, 4, 27);
    if (o.highlight) s += ring(x, F, 38, 22);
    s += MovieStar({ x: c[0], y: c[1] - 14, note: true, sad: o.sad });
    s += prism(x, y, 31, 14, 26, { top: '#fff', side: '#e5534b' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 14) + '"><rect x="-23" y="6" width="46" height="15" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><text x="0" y="17.4" text-anchor="middle" font-size="12" font-weight="700" fill="' + INK + '">gate</text></g>';
    return wrapG('ido-stardesk', s, o);
  }
  G.starDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 15 }; };
  // end StarDesk

  // begin LionSuit
  // LionSuit: a lion costume on a small float. In this course: a generated proxy, a subclass that adds work around a method.
  // o: roar (true: sound arcs at its mouth), pocket ('empty': an open pocket with nothing in it | 'shut': a seam), sad, highlight, enter, dim.
  // (x, y) is the top-face centre of the float; floor at y + 14. Outline G.lionSuit(x, y).
  function LionSuit(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 14, s = '', by = y - 12, hy = y - 38;
    if (o.highlight) s += ring(x, F, 32, 26);
    s += prism(x, y, 26, 20, 14, { top: '#bfe3c6', side: '#5fae72' }, { sdy: 4, sw: 1.5 });
    s += '<path d="M' + P([x + 12, by]) + ' q14,2 13,-14" fill="none" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P([x + 12, by]) + ' q14,2 13,-14" fill="none" stroke="#e0a84e" stroke-width="2.6" stroke-linecap="round"/><circle cx="' + n(x + 25) + '" cy="' + n(by - 16) + '" r="4" fill="#a5632f" stroke="' + INK + '" stroke-width="1.3"/>';
    s += '<path d="M' + P([x - 11, y + 3]) + ' v-9 h9 v9 z M' + P([x + 2, y + 4]) + ' v-9 h9 v9 z" fill="#c98d3a" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(by - 3) + '" rx="14.5" ry="16" fill="#e8b65c" stroke="' + INK + '" stroke-width="1.6"/><ellipse cx="' + n(x - 1) + '" cy="' + n(by) + '" rx="8" ry="10.5" fill="#fbe3b0"/>';
    if (o.pocket) s += '<path d="M' + P([x - 7, by + 1]) + ' h12 v7 q-6,4 -12,0 z" fill="' + (o.pocket === 'empty' ? '#3a2f3b' : '#fff') + '" stroke="' + INK + '" stroke-width="1.2"/>' + (o.pocket === 'shut' ? '<path d="M' + P([x - 5, by + 4]) + ' l2.5,3 2.5,-3 2.5,3 2.5,-3" fill="none" stroke="#e5534b" stroke-width="1.3"/>' : '');
    s += '<path d="M' + P([x - 13, by - 6]) + ' q-9,4 -8,11 M' + P([x + 13, by - 6]) + ' q8,5 6,11" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round"/><path d="M' + P([x - 13, by - 6]) + ' q-9,4 -8,11 M' + P([x + 13, by - 6]) + ' q8,5 6,11" fill="none" stroke="#e8b65c" stroke-width="4.6" stroke-linecap="round"/>';
    var m = '', i; for (i = 0; i < 11; i++) { var t = Math.PI * 2 * i / 11; m += '<circle cx="' + n(x + Math.cos(t) * 13.5) + '" cy="' + n(hy + Math.sin(t) * 13) + '" r="6" fill="#a5632f" stroke="' + INK + '" stroke-width="1.3"/>'; }
    s += m + '<circle cx="' + n(x) + '" cy="' + n(hy) + '" r="13" fill="#a5632f"/><circle cx="' + n(x) + '" cy="' + n(hy) + '" r="11" fill="#e8b65c" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(x - 5) + '" cy="' + n(hy - 3) + '" r="1.5" fill="' + INK + '"/><circle cx="' + n(x + 3) + '" cy="' + n(hy - 2.6) + '" r="1.5" fill="' + INK + '"/><path d="M' + P([x - 3.4, hy + .6]) + ' h4.8 l-2.4,2.8 z" fill="#3a2f3b"/>';
    if (o.roar) s += '<ellipse cx="' + n(x - 1) + '" cy="' + n(hy + 6) + '" rx="3.4" ry="3" fill="#7d211c" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + P([x - 23, hy - 6]) + ' q-5,7 0,14 M' + P([x - 29, hy - 10]) + ' q-8,11 0,22" fill="none" stroke="#e5534b" stroke-width="2.6" stroke-linecap="round"/>';
    else s += '<path d="M' + P([x - 5, hy + (o.sad ? 7.5 : 5)]) + ' q4,' + (o.sad ? -3.4 : 3.4) + ' 8,0" fill="none" stroke="' + INK + '" stroke-width="1.3" stroke-linecap="round"/>';
    return wrapG('ido-lionsuit', s, o);
  }
  G.lionSuit = function (x, y) { return { x: x, y: y, a: 50, t: 14, hu: 27, hv: 21 }; };
  // end LionSuit

  // begin DrumWagon
  // DrumWagon: a wagon with a large drum. In this course: what goes wrong when the extra work of a proxy is missing.
  // o: stop (true: a red flag, the wagon had to stop), highlight, enter, dim. (x, y) is the top-face centre of the wagon; floor at y + 18. Outline G.drumWagon(x, y).
  function DrumWagon(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 18, s = '', c;
    if (o.highlight) s += ring(x, F, 32, 22);
    s += prism(x, y, 25, 15, 11, WOOD, { sdy: 10, sw: 1.5 });
    [-14, 14].forEach(function (u) { c = Q(x, y + 12, u, 15); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="6" ry="7" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="2.2" ry="2.8" fill="#cfd5e6"/>'; });
    s += '<path d="M' + P([x - 19, y - 26]) + ' v22 a19,9 0 0 0 38,0 v-22 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([x - 19, y - 24]) + ' l6,25 l7,-21 l6,24 l7,-24 l7,21 l5,-25" fill="none" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 26) + '" rx="19" ry="9" fill="#fff6dd" stroke="' + INK + '" stroke-width="1.5"/>';
    if (o.stop) s += '<path d="M' + P([x + 24, y]) + ' V' + n(y - 40) + '" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/><path d="M' + P([x + 24, y - 40]) + ' h-15 l4,6 -4,6 h15 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    return wrapG('ido-drumwagon', s, o);
  }
  G.drumWagon = function (x, y) { return { x: x, y: y, a: 34, t: 18, hu: 26, hv: 16 }; };
  // end DrumWagon

  // begin CandySack
  // CandySack: an open sack of sweets. In this course: the fields of an object, filled in its constructor.
  // o: empty (true: no sweets), highlight, enter, dim. (x, y) is the top of the sack; floor at y + 30. Outline G.candySack(x, y).
  function CandySack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '';
    if (o.highlight) s += ring(x, F, 22, 22);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="22" ry="9" fill="' + SHADOW + '" opacity=".18"/><path d="M' + P([x - 14, y + 2]) + ' q-12,16 -6,26 q20,10 40,0 q6,-10 -6,-26 z" fill="#ead7b5" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><ellipse cx="' + n(x) + '" cy="' + n(y + 2) + '" rx="14.5" ry="6.4" fill="#8a6a45" stroke="' + INK + '" stroke-width="1.5"/>';
    if (!o.empty) [['#e5534b', -7, 0], ['#5d8fc7', 5, 1], ['#f5c542', -1, -4], ['#5fae72', 7, -4], ['#b79ce6', -7, -6], ['#f0796d', 1, -9]].forEach(function (q) { s += '<circle cx="' + n(x + q[1]) + '" cy="' + n(y + q[2]) + '" r="4.2" fill="' + q[0] + '" stroke="' + INK + '" stroke-width="1.2"/>'; });
    return wrapG('ido-candysack', s, o);
  }
  G.candySack = function (x, y) { return { x: x, y: y, a: 26, t: 30, hu: 16, hv: 14 }; };
  // end CandySack

  // begin SewTable
  // SewTable: the object TailorTable with room for a name over the head of the person. In this course: the tool that generates a class.
  // o: all the options of TailorTable. (x, y) is the top-face centre; floor at y + 26. Outline G.sewTable(x, y).
  function SewTable(o) { return D.TailorTable(o); }
  G.sewTable = function (x, y) { return { x: x, y: y, a: 84, t: 26, hu: 31, hv: 18 }; };
  // end SewTable

  // begin SongBook
  // SongBook: a thick song book on a small table, with a note on its cover and a round stamp. In this course: a class file with its version.
  // o: stamp (2 characters at most: the edition), tone ('green' default | 'red': the colour of the stamp), thin (true: only a few pages), highlight, enter, dim.
  // (x, y) is the top edge of the book; floor at y + 54. Outline G.songBook(x, y).
  function SongBook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', c, hv = o.thin ? 2 : 6, g;
    if (o.highlight) s += ring(x, F, 30, 22);
    s += prism(x, y + 38, 24, 14, 16, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y, 18, hv, 40, { top: '#fff6dd', side: '#3f6ea8' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-14" y="5" width="28" height="30" rx="1.5" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-9,20 V9 l7,-1.5 V18" fill="none" stroke="#fff" stroke-width="1.8"/><ellipse cx="-10.6" cy="20.4" rx="2.6" ry="2" fill="#fff"/><ellipse cx="-3.6" cy="18.4" rx="2.6" ry="2" fill="#fff"/>';
    if (o.stamp) g += '<circle cx="5" cy="26" r="9.6" fill="' + (o.tone === 'red' ? '#e5534b' : '#8fd08a') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><text x="5" y="30.6" text-anchor="middle" font-size="13.4" font-weight="700" fill="' + (o.tone === 'red' ? '#fff' : INK) + '">' + o.stamp + '</text>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-songbook', s, o);
  }
  G.songBook = function (x, y) { return { x: x, y: y, a: 28, t: 54, hu: 24, hv: 14 }; };
  // end SongBook

  // begin ChoirRow
  // ChoirRow: three singers in blue robes on a low step. In this course: the JVM that loads a class and runs it.
  // o: sing (true: open mouths and notes over them), confused (true: question marks over them), highlight, enter, dim. (x, y) is the outline top of the singer in the middle; floor at y + 46. Outline G.choirRow(x, y).
  function ChoirRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', i, c;
    if (o.highlight) s += ring(x, F, 38, 20);
    s += prism(x, y + 38, 33, 13, 8, { top: '#f4f1ec', side: '#cfc5d8' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) {
      c = Q(x, y + 34, -22 + i * 22, 1); var px = c[0], f = c[1], k = .82;
      s += '<g transform="translate(' + P([px, f - 30]) + ') scale(' + k + ')">' + D.Person({ x: 0, y: 0, shirt: 'blue', skin: ['light', 'deep', 'mid'][i], hair: ['#8a4b2a', '#2a211b', '#8d8790'][i], bun: i !== 1, face: 'left', hold: 'none' }).replace(/<ellipse[^>]*opacity[^>]*>/g, '') +
        '<path d="M-9,-2 q9,6 18,0 l5,36 q-14,7 -28,0 z" fill="#4f7fb8" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M-9,12 h14 l2,10 h-18 z" fill="#fff" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>' + (o.sing ? '<ellipse cx="-2" cy="-9.4" rx="2.4" ry="3" fill="#7d211c" stroke="' + INK + '" stroke-width=".8"/>' : '') + '</g>';
      if (o.sing) s += '<path d="M' + P([px - 13, f - 46]) + ' v-9 l5,-1.5 v3" fill="none" stroke="' + INK + '" stroke-width="1.6"/><ellipse cx="' + n(px - 14.6) + '" cy="' + n(f - 45.6) + '" rx="2.4" ry="1.9" fill="' + INK + '"/>';
      if (o.confused) s += '<text x="' + n(px + 11) + '" y="' + n(f - 42) + '" font-size="12" font-weight="800" fill="#e5534b" stroke="#fff" stroke-width="2.4" paint-order="stroke" text-anchor="middle">?</text>';
    }
    return wrapG('ido-choirrow', s, o);
  }
  G.choirRow = function (x, y) { return { x: x, y: y, a: 56, t: 46, hu: 34, hv: 14 }; };
  // end ChoirRow

  // begin IceRink
  // IceRink: a small round ice rink with a skater. In this course: a loaded class with objects, in the middle of its work.
  // o: jump (true: she is in the air), fall (true: she sits on the ice), highlight, enter, dim. (x, y) is the outline top of the skater; floor at y + 44. Outline G.iceRink(x, y).
  function IceRink(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', d = o.jump ? -12 : 0;
    if (o.highlight) s += ring(x, F + 2, 31, 31);
    s += '<path d="M' + P([x - 37, F]) + ' v7 a37,17 0 0 0 74,0 v-7 z" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="37" ry="17" fill="#e9f6ff" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([x - 24, F + 3]) + ' q14,9 34,4 M' + P([x - 10, F - 9]) + ' q18,-3 30,6" fill="none" stroke="#a9cdea" stroke-width="1.8" stroke-linecap="round"/>';
    if (o.jump) s += '<ellipse cx="' + n(x) + '" cy="' + n(F + 1) + '" rx="10" ry="4" fill="' + SHADOW + '" opacity=".2"/>';
    if (o.fall) s += '<g transform="translate(' + P([x + 2, F - 2]) + ')"><path d="M2,-3 L-16,2 M3,-1 L-12,7" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M2,-3 L-16,2 M3,-1 L-12,7" stroke="#f1c9a5" stroke-width="3.4" stroke-linecap="round"/><path d="M-6,0 l3,-9 h11 l5,9 q-9,6 -19,0 z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M-3,-8 l1.6,-11 h8 l1.4,11 z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><circle cx="3" cy="-27" r="8" fill="#f1c9a5" stroke="' + INK + '" stroke-width="1.5"/><path d="M-5,-28 a8,8 0 0 1 16,0 q-8,-5 -16,0 z" fill="#8a4b2a" stroke="' + INK + '" stroke-width="1.2"/><circle cx="8" cy="-36" r="3.6" fill="#8a4b2a" stroke="' + INK + '" stroke-width="1.2"/><path d="M-3,-22 q3,-2.6 5,0" fill="none" stroke="' + INK + '" stroke-width="1.2"/></g>';
    else s += '<g transform="translate(' + P([x, F + d - 2]) + ')"><path d="M-1,-13 L-3,1 M2,-13 L17,-16" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M-1,-13 L-3,1 M2,-13 L17,-16" stroke="#f1c9a5" stroke-width="3" stroke-linecap="round"/><path d="M-9,2.6 h12 M15,-12 l6,-7" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"/><path d="M-11,-13 L-5,-23 H6 L13,-14 Q1,-6 -11,-13 Z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M-5,-22 l1,-11 h8 l2,11 z" fill="#f0796d" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M-3,-31 L-17,-39 M4,-31 L18,-37" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M-3,-31 L-17,-39 M4,-31 L18,-37" stroke="#f1c9a5" stroke-width="2.8" stroke-linecap="round"/><circle cx="0" cy="-41" r="8" fill="#f1c9a5" stroke="' + INK + '" stroke-width="1.5"/><path d="M-8,-42 a8,8 0 0 1 16,0 q-8,-5 -16,0 z" fill="#8a4b2a" stroke="' + INK + '" stroke-width="1.2"/><circle cx="5" cy="-50" r="3.6" fill="#8a4b2a" stroke="' + INK + '" stroke-width="1.2"/><circle cx="-4" cy="-39.6" r="1" fill="' + INK + '"/><circle cx="1" cy="-39.6" r="1" fill="' + INK + '"/><path d="M-4,-36.4 q2.4,2 4.6,0" fill="none" stroke="' + INK + '" stroke-width="1.1"/></g>';
    return wrapG('ido-icerink', s, o);
  }
  G.iceRink = function (x, y) { return { x: x, y: y, a: 54, t: 47, hu: 26, hv: 26 }; };
  // end IceRink

  // begin PizzaCook
  // PizzaCook: a cook with a white hat behind a counter. In this course: the JVM that runs a method in the interpreter, in C1 or in C2.
  // o: mode ('card': she reads a recipe card | 'note': a yellow note | 'heart': nothing, only speed lines), pizzas (0 to 3 on the counter), sad, skin, hair, bun, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.pizzaCook(x, y).
  function pizzaAt(a, b, k) { return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><ellipse cx="0" cy="1.6" rx="11" ry="5.4" fill="#c98d3a" stroke="' + INK + '" stroke-width="1.2"/><ellipse cx="0" cy="0" rx="11" ry="5.4" fill="#e0a84e" stroke="' + INK + '" stroke-width="1.2"/><ellipse cx="0" cy="-.4" rx="8.4" ry="3.9" fill="#f7d774"/><circle cx="-3.6" cy="-1" r="1.7" fill="#e5534b"/><circle cx="3" cy="-1.8" r="1.7" fill="#e5534b"/><circle cx="1" cy="1.4" r="1.7" fill="#e5534b"/></g>'; }
  function PizzaCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.pizzas == null ? 1 : o.pizzas;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    if (o.mode === 'heart') s += '<path d="M' + P([px + 15, py - 8]) + ' h9 M' + P([px + 16, py]) + ' h12 M' + P([px + 15, py + 8]) + ' h8" stroke="#8d93a5" stroke-width="2.4" stroke-linecap="round"/>';
    s += D.Person({ x: px, y: py, shirt: 'white', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun !== false, face: 'left', sad: o.sad, hold: 'none' });
    s += '<path d="M' + P([px - 8, py - 19]) + ' q-7,-3 -4,-9 q3,-5 8,-3 q4,-5 9,0 q7,-1 6,6 q0,4 -4,6 z" fill="#fff" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([px - 8, py - 20]) + ' q8,4 15,0 v4 q-8,4 -15,0 z" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/>';
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#5fae72' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { c = Q(x, y - 2, m === 1 ? 4 : -18 + i * 18, 2); s += pizzaAt(c[0], c[1], .92); }
    if (o.mode === 'card' || o.mode === 'note') { c = Q(x, y, -18, 6); s += '<g transform="translate(' + P([c[0], c[1] - 13]) + ') rotate(-6)"><rect x="-9" y="-11" width="18" height="21" rx="1.6" fill="' + (o.mode === 'note' ? '#ffe08a' : '#fff') + '" stroke="' + INK + '" stroke-width="1.4"/>' + (o.mode === 'note' ? '<path d="M-5,-3 l3.6,4.4 L6,-5" fill="none" stroke="#3f9f5b" stroke-width="2.4"/>' : '<path d="M-6,-7 h12 M-6,-3.4 h12 M-6,.2 h12 M-6,3.8 h12 M-6,7 h7" stroke="#8d8790" stroke-width="1.5"/>') + '</g>'; }
    return wrapG('ido-pizzacook', s, o);
  }
  G.pizzaCook = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 32, hv: 17 }; };
  // end PizzaCook

  // begin PizzaOven
  // PizzaOven: a round stone oven with a fire in its mouth. In this course: the processor.
  // o: hot (default true: the fire burns), highlight, enter, dim. (x, y) is the top of the dome; floor at y + 46. Outline G.pizzaOven(x, y).
  function PizzaOven(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', c;
    if (o.highlight) s += ring(x, F, 30, 26);
    s += prism(x, y + 30, 25, 20, 16, { top: '#e9dcc8', side: '#b98b62' }, { sdy: 4, sw: 1.5 });
    s += '<path d="M' + P([x - 29, y + 30]) + ' C' + P([x - 30, y - 8]) + ' ' + P([x + 30, y - 8]) + ' ' + P([x + 29, y + 30]) + ' A29,13 0 0 1 ' + P([x - 29, y + 30]) + ' Z" fill="#e39a6b" stroke="' + INK + '" stroke-width="1.6"/><path d="M' + P([x - 26, y + 14]) + ' q26,12 52,0 M' + P([x - 18, y + 4]) + ' q18,8 36,0 M' + P([x + 4, y + 8]) + ' v12 M' + P([x + 17, y + 18]) + ' v13" fill="none" stroke="#a5582f" stroke-width="1.3"/>';
    s += '<path d="M' + P([x - 21, y + 37]) + ' v-9 q1,-12 11,-10 q9,2 10,13 v10 q-11,1 -21,-4 z" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    if (o.hot !== false) s += '<path d="M' + P([x - 17, y + 37]) + ' q-2,-7 3,-11 q0,4 3,5 q0,-5 4,-7 q0,6 3,8 q2,4 0,8 q-7,0 -13,-3 z" fill="#f5a623" stroke="#e5534b" stroke-width="1.3" stroke-linejoin="round"/>';
    return wrapG('ido-pizzaoven', s, o);
  }
  G.pizzaOven = function (x, y) { return { x: x, y: y, a: 30, t: 46, hu: 26, hv: 21 }; };
  // end PizzaOven

  // begin PizzaScooter
  // PizzaScooter: a red scooter with a driver and a white box behind him. In this course: the user who waits for the result.
  // o: boxes (0 to 3 pizza boxes on the rack), sad, skin, highlight, enter, dim. (x, y) is the outline top of the driver; floor at y + 44. Outline G.pizzaScooter(x, y).
  function PizzaScooter(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', i, m = o.boxes == null ? 1 : o.boxes, sk = { light: '#f7d7bd', mid: '#f1c9a5', deep: '#8a5a3c' }[o.skin || 'mid'];
    if (o.highlight) s += ring(x, F - 2, 30, 20);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="32" ry="9" fill="' + SHADOW + '" opacity=".18"/>';
    s += '<circle cx="' + n(x - 19) + '" cy="' + n(F - 7) + '" r="8" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(x - 19) + '" cy="' + n(F - 7) + '" r="3" fill="#cfd5e6"/><circle cx="' + n(x + 18) + '" cy="' + n(F - 4) + '" r="8" fill="#3a2f3b" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(x + 18) + '" cy="' + n(F - 4) + '" r="3" fill="#cfd5e6"/>';
    s += '<path d="M' + P([x - 17, F - 10]) + ' L' + P([x - 23, F - 33]) + '" stroke="' + INK + '" stroke-width="5" stroke-linecap="round"/><path d="M' + P([x - 25, F - 14]) + ' q8,-8 13,2 q5,6 13,5 q2,-12 12,-13 h12 q6,8 4,14 q-10,-6 -18,4 h-14 q-14,0 -22,-12 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([x - 28, F - 34]) + ' l10,2" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/>';
    s += '<rect x="' + n(x + 9) + '" y="' + n(F - 24) + '" width="20" height="4" fill="#8d93a5" stroke="' + INK + '" stroke-width="1.2"/>';
    for (i = 0; i < m; i++) s += '<rect x="' + n(x + 9) + '" y="' + n(F - 30 - i * 6) + '" width="20" height="6" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([x + 14, F - 27 - i * 6]) + ' h10" stroke="#e5534b" stroke-width="1.6"/>';
    s += '<path d="M' + P([x + 1, F - 21]) + ' l-8,8 2,6" fill="none" stroke="' + INK + '" stroke-width="7" stroke-linecap="round" stroke-linejoin="round"/><path d="M' + P([x + 1, F - 21]) + ' l-8,8 2,6" fill="none" stroke="#585e72" stroke-width="4.4" stroke-linecap="round" stroke-linejoin="round"/><path d="M' + P([x - 7, F - 20]) + ' q-2,-18 7,-19 q10,0 9,19 z" fill="#f7e29a" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P([x, F - 34]) + ' L' + P([x - 18, F - 31]) + '" stroke="' + INK + '" stroke-width="6.4" stroke-linecap="round"/><path d="M' + P([x, F - 34]) + ' L' + P([x - 18, F - 31]) + '" stroke="#f7e29a" stroke-width="4" stroke-linecap="round"/>';
    s += '<circle cx="' + n(x - 1) + '" cy="' + n(F - 47) + '" r="9" fill="' + sk + '" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([x - 11, F - 47]) + ' a10,10 0 0 1 20,0 l-1,3 q-8,-5 -19,-3 z" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1.4"/><circle cx="' + n(x - 6) + '" cy="' + n(F - 45) + '" r="1.1" fill="' + INK + '"/><circle cx="' + n(x - 1) + '" cy="' + n(F - 45) + '" r="1.1" fill="' + INK + '"/><path d="M' + P([x - 6.5, F - (o.sad ? 40 : 42)]) + ' q2.6,' + (o.sad ? -2.4 : 2.4) + ' 5,0" fill="none" stroke="' + INK + '" stroke-width="1.2"/>';
    return wrapG('ido-pizzascooter', s, o);
  }
  G.pizzaScooter = function (x, y) { return { x: x, y: y, a: 34, t: 46, hu: 24, hv: 16 }; };
  // end PizzaScooter

  // begin NoteWall
  // NoteWall: a short wall with yellow notes on it. In this course: the code cache, where the compiled code lives.
  // o: notes (0 to 12), old (the number of grey notes among them, from the left), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 50. Outline G.noteWall(x, y).
  function NoteWall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', i, g = '', m = o.notes == null ? 4 : o.notes;
    if (o.highlight) s += ring(x, F, 34, 12);
    s += prism(x, y, 28, 4, 50, { top: '#fff', side: '#b9c6dd' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { var a = -20 + (i % 4) * 13.3, b = 9 + Math.floor(i / 4) * 13; g += '<g transform="translate(' + P([a, b]) + ') rotate(' + [-4, 3, -2, 5][i % 4] + ')"><rect x="-5" y="-4" width="10" height="10" fill="' + (i < (o.old || 0) ? '#cfd5e6' : '#ffe08a') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-2.6,-.6 h5 M-2.6,2.6 h3.4" stroke="#8d8790" stroke-width="1"/></g>'; }
    s += '<g transform="' + onLeft(x, y, 4) + '">' + g + '</g>';
    return wrapG('ido-notewall', s, o);
  }
  G.noteWall = function (x, y) { return { x: x, y: y, a: 34, t: 50, hu: 28, hv: 5 }; };
  // end NoteWall

  // begin FryCook
  // FryCook: a cook behind a counter with a steel fryer. In this course: compiled code in a hot loop.
  // o: fish (true: a fish in the fryer), cone (true: a paper cone with chips on the counter), bowl (true: a bowl with batter), sad, skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.fryCook(x, y).
  function FryCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: 'green', skin: o.skin || 'light', hair: o.hair || '#c98d3a', bun: true, face: 'left', sad: o.sad, hold: 'none' });
    s += '<path d="M' + P([px - 8, py + 3]) + ' h16 l1,20 h-18 z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([px - 4, py + 3]) + ' v20 M' + P([px, py + 3]) + ' v20 M' + P([px + 4, py + 3]) + ' v20" stroke="#5d8fc7" stroke-width="1.8"/>';
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#5d8fc7' }, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -15, 0); s += prism(c[0], c[1] - 7, 12, 12, 7, { top: '#e0a526', side: '#8d93a5' }, { shadow: false, sw: 1.4 });
    [[-4, 2], [5, -2], [0, -5], [2, 4]].forEach(function (q) { s += '<circle cx="' + n(c[0] + q[0] * 1.6) + '" cy="' + n(c[1] - 7 + q[1] * .9) + '" r="1.5" fill="#fff1b8" stroke="#a5632f" stroke-width=".7"/>'; });
    if (o.fish) s += '<path d="M' + P([c[0] - 10, c[1] - 10]) + ' q9,-9 17,-1 l6,-5 v10 l-6,-4 q-9,8 -17,0 z" fill="#d98e3a" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><circle cx="' + n(c[0] - 6) + '" cy="' + n(c[1] - 11) + '" r="1.1" fill="' + INK + '"/>';
    c = Q(x, y, 16, 2);
    if (o.cone) s += '<path d="M' + P([c[0] - 7, c[1] - 15]) + ' l3,-9 2,8 2,-11 2,11 3,-8 1,9 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([c[0] - 9, c[1] - 16]) + ' h17 l-5,17 q-3.5,2 -7,0 z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([c[0] - 6.4, c[1] - 9]) + ' h11.6" stroke="#e5534b" stroke-width="2"/>';
    if (o.bowl) s += '<path d="M' + P([c[0] - 11, c[1] - 8]) + ' q1,11 11,11 q10,0 11,-11 z" fill="#8fc3e6" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 8) + '" rx="11" ry="4.6" fill="#fff6dd" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([c[0] + 3, c[1] - 8]) + ' l9,-13" stroke="#a5632f" stroke-width="2.6" stroke-linecap="round"/>';
    return wrapG('ido-frycook', s, o);
  }
  G.fryCook = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end FryCook

  // begin SauceTray
  // SauceTray: a small table with bottles of sauce. In this course: the type profile of a call site.
  // o: n (1 to 3 bottles, default 1), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 24. Outline G.sauceTray(x, y).
  function SauceTray(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '', m = o.n || 1, i, c, col = ['#e5534b', '#f5c542', '#5fae72'];
    if (o.highlight) s += ring(x, F, 28, 20);
    s += prism(x, y, 22, 14, 24, WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { c = Q(x, y, (i - (m - 1) / 2) * 13, 0); s += '<path d="M' + P([c[0] - 5, c[1]]) + ' v-13 q0,-5 3,-6 v-6 h4 v6 q3,1 3,6 v13 q-5,3 -10,0 z" fill="' + col[i] + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><rect x="' + n(c[0] - 5) + '" y="' + n(c[1] - 11) + '" width="10" height="6" fill="#fff" stroke="' + INK + '" stroke-width="1"/>'; }
    return wrapG('ido-saucetray', s, o);
  }
  G.sauceTray = function (x, y) { return { x: x, y: y, a: 34, t: 24, hu: 23, hv: 15 }; };
  // end SauceTray

  // begin ChipPress
  // ChipPress: a steel press with a long lever over a box of chips. In this course: an intrinsic, machine code that people wrote by hand.
  // o: full (default true: the box has chips), highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 22. Outline G.chipPress(x, y).
  function ChipPress(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', c, i;
    if (o.highlight) s += ring(x, F, 30, 22);
    s += prism(x, y, 24, 16, 22, WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 6, 0); s += prism(c[0], c[1] - 8, 12, 11, 8, { top: '#f4f1ec', side: '#5d8fc7' }, { shadow: false, sw: 1.3 });
    if (o.full !== false) for (i = 0; i < 7; i++) { var q = [[-7, 0], [-2, 3], [4, 1], [8, 4], [0, -2], [5, -3], [-4, 5]][i]; s += '<path d="M' + P([c[0] + q[0] - 3, c[1] - 9 + q[1] * .8]) + ' l7,-3" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P([c[0] + q[0] - 3, c[1] - 9 + q[1] * .8]) + ' l7,-3" stroke="#f5c542" stroke-width="2.6" stroke-linecap="round"/>'; }
    c = Q(x, y, -14, 0); s += prism(c[0], c[1] - 30, 4, 9, 30, { top: '#cfd5e6', side: '#8d93a5' }, { shadow: false, sw: 1.3 });
    s += '<path d="M' + P([c[0] + 1, c[1] - 30]) + ' l25,-13" stroke="' + INK + '" stroke-width="5.6" stroke-linecap="round"/><path d="M' + P([c[0] + 1, c[1] - 30]) + ' l25,-13" stroke="#e5534b" stroke-width="3.2" stroke-linecap="round"/><ellipse cx="' + n(c[0] + 13) + '" cy="' + n(c[1] - 24) + '" rx="8" ry="5.6" fill="#d9b27c" stroke="' + INK + '" stroke-width="1.4"/>';
    return wrapG('ido-chippress', s, o);
  }
  G.chipPress = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 25, hv: 17 }; };
  // end ChipPress

  // begin JudgeTable
  // JudgeTable: a judge with a rosette behind a table with a white cloth, a stopwatch and bowls. In this course: the benchmark, which measures and uses the result.
  // o: bowls (0 to 3 bowls with soup), empty (true: the bowls are empty), zero (true: the stopwatch shows no time), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.judgeTable(x, y).
  function soupAt(a, b, k, empty) { return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><path d="M-11,-6 q1,11 11,11 q10,0 11,-11 z" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="0" cy="-6" rx="11" ry="4.6" fill="' + (empty ? '#eef1f6' : '#f2953f') + '" stroke="' + INK + '" stroke-width="1.4"/>' + (empty ? '' : '<circle cx="-3" cy="-6.6" r="1.3" fill="#5fae72"/><circle cx="4" cy="-5.4" r="1.3" fill="#5fae72"/>') + '</g>'; }
  function JudgeTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.bowls || 0;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', glasses: true, face: 'left', hold: 'none' });
    s += '<path d="M' + P([px + 4, py + 11]) + ' l-2,9 3.4,-2 3.4,2 -2,-9 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1"/><circle cx="' + n(px + 5.4) + '" cy="' + n(py + 8) + '" r="4.4" fill="#f5c542" stroke="' + INK + '" stroke-width="1.2"/>';
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#e3dcf3' }, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, 16) + '"><path d="M-31,0 h62 v7 q-5.2,6 -10.3,0 q-5.2,6 -10.3,0 q-5.2,6 -10.4,0 q-5.2,6 -10.3,0 q-5.2,6 -10.3,0 q-5.2,6 -10.4,0 z" fill="#b79ce6" stroke="' + INK + '" stroke-width="1.1"' + NS + '/></g>';
    c = Q(x, y, -20, 1); s += '<rect x="' + n(c[0] - 2) + '" y="' + n(c[1] - 24) + '" width="4" height="5" fill="#8d93a5" stroke="' + INK + '" stroke-width="1"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 10) + '" r="10" fill="#fff" stroke="' + INK + '" stroke-width="2"/>' + (o.zero ? '' : '<path d="M' + P([c[0], c[1] - 10]) + ' v-8 a8,8 0 0 1 7.6,10.4 z" fill="#e5534b"/>') + '<path d="M' + P([c[0], c[1] - 10]) + (o.zero ? ' v-7' : ' l6.6,2') + '" stroke="' + INK + '" stroke-width="1.8" stroke-linecap="round"/>';
    for (i = 0; i < m; i++) { c = Q(x, y, -2 + i * 13, i % 2 ? -4 : 3); s += soupAt(c[0], c[1] - 2, .72, o.empty); }
    return wrapG('ido-judgetable', s, o);
  }
  G.judgeTable = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end JudgeTable

  // begin SoupBowl
  // SoupBowl: one large bowl on a small stand. In this course: the result of a benchmark, or the empty benchmark.
  // o: empty (true: no soup), steam (true), highlight, enter, dim. (x, y) is the top-face centre of the stand; floor at y + 22. Outline G.soupBowl(x, y).
  function SoupBowl(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '';
    if (o.highlight) s += ring(x, F, 25, 25);
    s += prism(x, y, 18, 18, 22, WOOD, { sdy: 4, sw: 1.5 }) + soupAt(x, y - 4, 1.7, o.empty);
    if (o.steam) [-8, 1, 10].forEach(function (d) { s += '<path d="M' + P([x + d, y - 20]) + ' q-4,-5 0,-9 q4,-4 0,-8" fill="none" stroke="#9aa0aa" stroke-width="2.2" stroke-linecap="round"/>'; });
    return wrapG('ido-soupbowl', s, o);
  }
  G.soupBowl = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 19, hv: 19 }; };
  // end SoupBowl

  // begin CutTable
  // CutTable: a long kitchen table with one or two cutting boards. In this course: the memory, and a board is one cache line.
  // o: boards (1 | 2), gap ('near' | 'far': the space between two boards), food (true: an onion on the left and a pepper on the right), knife ('left' | 'right': the side that has the board),
  //    trays (true: empty trays stand between the boards, the padding), highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 26. Outline G.cutTable(x, y).
  function CutTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, two = o.boards === 2, d = two ? (o.gap === 'near' ? 13.5 : 22) : 0;
    if (o.highlight) s += ring(x, F, 46, 24);
    s += prism(x, y, 39, 17, 26, { top: '#f4f1ec', side: '#5d8fc7' }, { sdy: 4, sw: 1.5 });
    function onion(a, b) { return '<path d="M' + P([a - 5.6, b]) + ' q0,-7 5.6,-9 q5.6,2 5.6,9 q-5.6,4 -11.2,0 z" fill="#d9a0c9" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([a, b - 9]) + ' v-4" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([a, b - 8]) + ' v9" stroke="#a5638f" stroke-width="1"/>'; }
    function pepper(a, b) { return '<path d="M' + P([a - 5.4, b - 7]) + ' q5,-3 10.8,0 q1.6,6 -2,10 q-3.4,2 -6.8,0 q-3.6,-4 -2,-10 z" fill="#5fae72" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([a, b - 8]) + ' q0,-3 2.4,-4" stroke="' + INK + '" stroke-width="1.8" fill="none"/>'; }
    function knife(a, b, m) { return '<g transform="translate(' + P([a, b]) + ') scale(' + m + ',1)"><path d="M-8,2 L4,-5 l3,1 L-3,5 q-4,0 -5,-3 z" fill="#e7ebf3" stroke="' + INK + '" stroke-width="1.1"/><path d="M5,-5 l7,-4" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/></g>'; }
    var L = [];
    if (two) L = [-d, d]; else L = [0];
    if (o.trays) [-4.4, 4.4].forEach(function (u) { c = Q(x, y, u, 0); s += prism(c[0], c[1] - 3, 3, 12, 3, { top: '#cfd5e6', side: '#8d93a5' }, { shadow: false, sw: 1.1 }); });
    L.forEach(function (u, k) {
      c = Q(x, y, u, 0); s += prism(c[0], c[1] - 3, two ? 12 : 17, 12, 3, { top: '#ecd2a6', side: '#c79a57' }, { shadow: false, sw: 1.3 });
      if (o.food !== false) { if (two) s += k ? pepper(c[0], c[1] - 4) : onion(c[0], c[1] - 4); else { var a = Q(x, y, -9, 1), b = Q(x, y, 9, 1); s += onion(a[0], a[1] - 5) + pepper(b[0], b[1] - 5); } }
    });
    if (o.knife && !two) { c = Q(x, y, o.knife === 'left' ? -4 : 4, o.knife === 'left' ? 9 : -9); s += knife(c[0], c[1] - 5, o.knife === 'left' ? -1 : 1); }
    return wrapG('ido-cuttable', s, o);
  }
  G.cutTable = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 40, hv: 18 }; };
  // end CutTable

  // begin ClockBook
  // ClockBook: a desk with a large open book, and one clock on a post behind it. In this course: the recording of JDK Flight Recorder.
  // o: lines (0 to 8 lines in the book), hot (a list of line numbers, 1 to 8, that are marked), highlight, enter, dim. (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.clockBook(x, y).
  function ClockBook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, g = '', m = o.lines == null ? 4 : o.lines, hot = o.hot || [];
    if (o.highlight) s += ring(x, F, 38, 25);
    c = Q(x, y, 0, 24); s += '<path d="M' + P([c[0], c[1] + 24]) + ' V' + n(c[1] - 24) + '" stroke="' + INK + '" stroke-width="6"/><path d="M' + P([c[0], c[1] + 24]) + ' V' + n(c[1] - 24) + '" stroke="#c79a57" stroke-width="3.2"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 30) + '" r="14" fill="#fff" stroke="' + INK + '" stroke-width="2.4"/><path d="M' + P([c[0], c[1] - 30]) + ' v-9 M' + P([c[0], c[1] - 30]) + ' l6,4" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 30) + '" r="1.7" fill="#e5534b"/>';
    s += prism(x, y, 31, 19, 26, WOOD, { sdy: 4, sw: 1.5 }) + prism(x, y - 3, 25, 14, 3, { top: '#5d8fc7', side: '#3f6ea8' }, { shadow: false, sw: 1.3 }) + prism(x, y - 5, 23, 12.4, 2, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1.1 });
    function L(u, v) { return P(Q(x, y - 5, u, v)); }
    g += '<path d="M' + L(0, -12.4) + ' L' + L(0, 12.4) + '" stroke="' + INK + '" stroke-width="1.3"/>';
    for (i = 0; i < m; i++) { var left = i < 4, v = 8 - (i % 4) * 5.2, a = left ? -20 : 4, b = left ? -4 : 20; g += '<path d="M' + L(a, v) + ' L' + L(hot.indexOf(i + 1) >= 0 ? b : b - (i % 3) * 3, v) + '" stroke="' + (hot.indexOf(i + 1) >= 0 ? '#e5534b' : '#8d8790') + '" stroke-width="' + (hot.indexOf(i + 1) >= 0 ? 3 : 2) + '" stroke-linecap="round"/>'; }
    return wrapG('ido-clockbook', s + g, o);
  }
  G.clockBook = function (x, y) { return { x: x, y: y, a: 42, t: 26, hu: 32, hv: 20 }; };
  // end ClockBook

  // begin FoodLift
  // FoodLift: the steel frame of a small food lift with a box. In this course: a lock that one thread at a time can have.
  // o: busy (true: a waiter stands in it and sleeps), bowl (true: a bowl of soup is in it), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 56. Outline G.foodLift(x, y).
  function FoodLift(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 56, s = '', g;
    if (o.highlight) s += ring(x, F, 26, 22);
    s += prism(x, y, 19, 15, 56, { top: '#e7ebf3', side: '#8d93a5' }, { sdy: 4, sw: 1.5 });
    g = '<rect x="-14" y="10" width="28" height="40" fill="#3a3f55" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    if (o.busy) g += '<path d="M-7,50 V36 q0,-8 7,-8 q7,0 7,8 V50 z" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-4,50 V38 h8 V50 z" fill="#e5534b"/><circle cx="0" cy="21" r="6.4" fill="#f1c9a5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-6.4,20 a6.4,6.4 0 0 1 12.8,0 q-6,-4 -12.8,0 z" fill="#3b2a20"/><path d="M-4,22 h2.6 M1.2,22 h2.6" stroke="' + INK + '" stroke-width="1.2"/>';
    else if (o.bowl) g += '<path d="M-9,40 h18 q-1,9 -9,9 q-8,0 -9,-9 z" fill="#fff" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><path d="M-9,40 q9,-4 18,0 z" fill="#f2953f" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 15) + '">' + g + '</g>';
    if (o.busy) { var c = Q(x, y, 12, 0); s += '<text x="' + n(c[0] + 14) + '" y="' + n(c[1] + 4) + '" font-size="13" font-weight="800" fill="#5d8fc7" stroke="#fff" stroke-width="2.4" paint-order="stroke">z</text><text x="' + n(c[0] + 22) + '" y="' + n(c[1] - 5) + '" font-size="15" font-weight="800" fill="#5d8fc7" stroke="#fff" stroke-width="2.4" paint-order="stroke">z</text>'; }
    return wrapG('ido-foodlift', s, o);
  }
  G.foodLift = function (x, y) { return { x: x, y: y, a: 34, t: 56, hu: 20, hv: 16 }; };
  // end FoodLift

  // begin CandyTable
  // CandyTable: a person with a red cap behind a table with a copper pan and sweets. In this course: the busy step of a program, which a profiler watches.
  // o: sweets (0 to 8 sweets on the table), card (true: the person reads a recipe card), wait (true: a clock over the head, the person waits), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.candyTable(x, y).
  function CandyTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.sweets == null ? 4 : o.sweets, col = ['#e5534b', '#5d8fc7', '#f5c542', '#5fae72', '#b79ce6'];
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: 'white', skin: o.skin || 'deep', hair: o.hair || '#2a211b', face: 'left', hold: 'none' });
    s += '<path d="M' + P([px - 9, py - 18]) + ' q1,-9 9,-9 q8,0 9,9 l-4,1 q-5,-3 -14,-1 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([px - 4, py + 4]) + ' h8 l2,18 h-12 z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"/>';
    s += prism(x, y, 31, 16, 26, { top: '#fff', side: '#f0a7b5' }, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -18, 0); s += '<path d="M' + P([c[0] - 13, c[1] - 11]) + ' v7 q13,11 26,0 v-7 z" fill="#c77a45" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 11) + '" rx="13" ry="6" fill="#f5b04a" stroke="' + INK + '" stroke-width="1.4"/><path d="M' + P([c[0] - 4, c[1] - 11]) + ' l-9,-12" stroke="#a5632f" stroke-width="2.8" stroke-linecap="round"/>';
    for (i = 0; i < m; i++) { c = Q(x, y, 3 + (i % 4) * 7.4, i < 4 ? 6 : -5); s += '<path d="M' + P([c[0] - 7, c[1] - 5]) + ' l3.4,2 -3.4,2.4 z M' + P([c[0] + 7, c[1] - 5]) + ' l-3.4,2 3.4,2.4 z" fill="' + col[i % 5] + '" stroke="' + INK + '" stroke-width=".9"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 3) + '" r="3.9" fill="' + col[i % 5] + '" stroke="' + INK + '" stroke-width="1.1"/>'; }
    if (o.card) s += '<g transform="translate(' + P([px - 17, py + 4]) + ') rotate(-8)"><rect x="-8" y="-10" width="16" height="20" rx="1.5" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/><path d="M-5,-6 h10 M-5,-2.4 h10 M-5,1.2 h10 M-5,4.8 h6" stroke="#8d8790" stroke-width="1.4"/></g>';
    if (o.wait) s += '<circle cx="' + n(px + 19) + '" cy="' + n(py - 19) + '" r="8" fill="#fff" stroke="#e5534b" stroke-width="2.2"/><path d="M' + P([px + 19, py - 19]) + ' v-5 M' + P([px + 19, py - 19]) + ' h4" stroke="' + INK + '" stroke-width="1.7" stroke-linecap="round"/>';
    return wrapG('ido-candytable', s, o);
  }
  G.candyTable = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end CandyTable

  // begin FlameBoard
  // FlameBoard: a board on a foot with strips of paper in layers, each layer on the one below. In this course: a flame graph.
  // o: strips (0 to 6, default 6), hot (1 to 6: the strip with the strong colour), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 54. Outline G.flameBoard(x, y).
  function FlameBoard(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', i, g = '', m = o.strips == null ? 6 : o.strips;
    if (o.highlight) s += ring(x, F, 34, 15);
    s += prism(x, y + 50, 22, 9, 4, 'slab', { sdy: 4, sw: 1.2 }) + prism(x, y, 28, 2.5, 46, WOOD, { shadow: false, sw: 1.5 });
    g = '<rect x="-25" y="4" width="50" height="38" fill="#fffdf6" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    [[-23, 31.5, 46], [-23, 22.5, 43], [-23, 13.5, 15], [-7, 13.5, 13], [7, 13.5, 11], [-23, 6, 9]].slice(0, m).forEach(function (q, k) { g += '<rect x="' + q[0] + '" y="' + q[1] + '" width="' + q[2] + '" height="' + (k === 5 ? 6 : 7.6) + '" rx="1" fill="' + (o.hot === k + 1 ? '#e5534b' : ['#f5c542', '#f2a63c', '#f5c542', '#f7d774', '#f2a63c', '#f7d774'][k]) + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; });
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    return wrapG('ido-flameboard', s, o);
  }
  G.flameBoard = function (x, y) { return { x: x, y: y, a: 32, t: 54, hu: 28, hv: 9 }; };
  // end FlameBoard

  // begin PlateWash
  // PlateWash: a person with gloves at a steel sink, with a stack of clean plates on the left and a stack of dirty plates on the right. In this course: the garbage collector.
  // o: clean (0 to 6 clean plates), dirty (0 to 6 dirty plates), stop (true: a red hand sign over the sink, all persons must wait), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the sink; floor at y + 28. Outline G.plateWash(x, y).
  function PlateWash(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 28, s = '', c, i, px, py, a = o.clean == null ? 4 : o.clean, b = o.dirty == null ? 2 : o.dirty;
    if (o.highlight) s += ring(x, F, 40, 23);
    c = Q(x, y, 0, 27); px = c[0]; py = c[1] - 12;
    s += D.Person({ x: px, y: py, shirt: 'yellow', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', face: 'left', hold: 'none' });
    s += '<circle cx="' + n(px - 12) + '" cy="' + n(py + 12) + '" r="3.8" fill="#f2c23c" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(px + 12) + '" cy="' + n(py + 12) + '" r="3.8" fill="#f2c23c" stroke="' + INK + '" stroke-width="1.2"/>';
    s += prism(x, y, 33, 16, 28, { top: '#e7ebf3', side: '#8fb4c9' }, { sdy: 4, sw: 1.5 });
    s += '<path d="M' + P(Q(x, y, -9, -10)) + ' L' + P(Q(x, y, 9, -10)) + ' L' + P(Q(x, y, 9, 10)) + ' L' + P(Q(x, y, -9, 10)) + ' Z" fill="#9fd3ea" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    [[-4, -3, 3.2], [2, 3, 2.6], [4, -4, 2.2]].forEach(function (q) { c = Q(x, y, q[0], q[1]); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="' + q[2] + '" fill="#fff" stroke="#5d8fc7" stroke-width=".9"/>'; });
    function pile(u, m, d) { var q = Q(x, y, u, 0), k; for (k = 0; k < m; k++) s += '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] - 2 - k * 3.6) + '" rx="10.5" ry="5" fill="' + (d ? '#ead9b8' : '#fff') + '" stroke="' + INK + '" stroke-width="1.2"/>'; if (m && d) s += '<path d="M' + P([q[0] - 5, q[1] - 3 - (m - 1) * 3.6]) + ' q3,-3 5,0 q3,3 5,0" stroke="#b0703a" stroke-width="2.2" fill="none" stroke-linecap="round"/>'; }
    pile(-22, a, false); pile(22, b, true);
    if (o.stop) { c = Q(x, y, 24, 20); s += '<path d="M' + P([c[0], c[1] + 14]) + ' V' + n(c[1] - 26) + '" stroke="' + INK + '" stroke-width="3"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 34) + '" r="10" fill="#e5534b" stroke="' + INK + '" stroke-width="1.6"/><path d="M' + P([c[0] - 5.4, c[1] - 34]) + ' h10.8" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>'; }
    return wrapG('ido-platewash', s, o);
  }
  G.plateWash = function (x, y) { return { x: x, y: y, a: 46, t: 28, hu: 34, hv: 17 }; };
  // end PlateWash

  // begin PancakeCook
  // PancakeCook: a cook with a striped cap behind a black hot plate with a pan and a stack of pancakes. In this course: the JVM that runs a hot method.
  // o: stack (0 to 7 pancakes on the plate), book (true: a thick book in the hand, the cook reads), blank (true: the cook throws the pancake away, a red cross), steam (true), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.pancakeCook(x, y).
  function PancakeCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.stack == null ? 3 : o.stack;
    if (o.highlight) s += ring(x, F, 37, 23);
    c = Q(x, y, 2, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: 'blue', skin: o.skin || 'light', hair: o.hair || '#a5632f', face: 'left', hold: 'none' });
    s += '<path d="M' + P([px - 8.5, py - 18]) + ' v-5 q8.5,-5 17,0 v5 q-8.5,-4 -17,0 z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M' + P([px - 4, py - 25]) + ' v5.4 M' + P([px, py - 25.6]) + ' v5.4 M' + P([px + 4, py - 25]) + ' v5.4" stroke="#5d8fc7" stroke-width="1.6"/>';
    s += prism(x, y, 30, 16, 26, { top: '#454a5c', side: '#e0b25a' }, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -14, -2); s += '<path d="M' + P([c[0] - 9, c[1] - 1]) + ' l-13,5" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 2) + '" rx="12.5" ry="6.4" fill="#8d93a5" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 3) + '" rx="8.6" ry="4.2" fill="#f2c26a" stroke="' + INK + '" stroke-width="1.1"/>';
    if (o.steam) s += '<path d="M' + P([c[0] - 4, c[1] - 11]) + ' q-3,-4 0,-7 q3,-3 0,-7 M' + P([c[0] + 4, c[1] - 11]) + ' q-3,-4 0,-7 q3,-3 0,-7" stroke="#b9b4c2" stroke-width="2.2" fill="none" stroke-linecap="round"/>';
    c = Q(x, y, 17, 0); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="13" ry="6.4" fill="#fff" stroke="' + INK + '" stroke-width="1.3"/>';
    for (i = 0; i < m; i++) s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 2 - i * 3.4) + '" rx="9.6" ry="4.6" fill="' + (i % 2 ? '#e9b15a' : '#f2c26a') + '" stroke="' + INK + '" stroke-width="1.1"/>';
    if (m) s += '<rect x="' + n(c[0] - 3) + '" y="' + n(c[1] - 5.6 - (m - 1) * 3.4) + '" width="6" height="3.6" rx="1" fill="#fff3a8" stroke="' + INK + '" stroke-width=".9"/>';
    if (o.book) s += '<g transform="translate(' + P([px - 17, py + 6]) + ') rotate(-6)"><path d="M-11,-8 q5.5,-3 11,0 q5.5,-3 11,0 v15 q-5.5,-3 -11,0 q-5.5,-3 -11,0 z" fill="#fff" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M0,-8 v15 M-8,-4 h5 M-8,-1 h5 M3,-4 h5 M3,-1 h5" stroke="#8d8790" stroke-width="1.2"/></g>';
    if (o.blank) s += '<circle cx="' + n(px + 20) + '" cy="' + n(py - 18) + '" r="8" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([px + 16.6, py - 21.4]) + ' l6.8,6.8 m0,-6.8 l-6.8,6.8" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
    return wrapG('ido-pancakecook', s, o);
  }
  G.pancakeCook = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 31, hv: 17 }; };
  // end PancakeCook

  // begin LoanForm
  // LoanForm: a large paper form in a clear plastic sleeve on a small desk. In this course: a record, and each box of the form is a component.
  // o: filled (0 to 3 boxes with text), bad (true: a red cross on the form), ok (true: a green tick), list (true: a page with titles is fastened to it), pen (true: somebody writes on that page), mask (true: the last box is black), highlight, enter, dim.
  // (x, y) is the top edge of the form; floor at y + 66. Outline G.loanForm(x, y).
  function LoanForm(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 66, s = '', g, i, m = o.filled == null ? 3 : o.filled;
    if (o.highlight) s += ring(x, F, 33, 22);
    s += prism(x, y + 46, 27, 15, 20, WOOD, { sdy: 4, sw: 1.5 });
    if (o.list) s += prism(x + 7, y - 6, 19, 1.4, 48, { top: '#fff3a8', side: '#f2dc6a' }, { shadow: false, sw: 1.3 }) ;
    s += prism(x, y, 24, 2.2, 46, { top: '#d8ecf6', side: '#b5dbea' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-20" y="4" width="40" height="39" rx="1.5" fill="#fff" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M-16,9 H4" stroke="' + INK + '" stroke-width="2.6"/>';
    for (i = 0; i < 3; i++) { g += '<rect x="-16" y="' + (14 + i * 9.4) + '" width="32" height="7.4" rx="1" fill="' + (i === 2 && o.mask ? '#2b3145' : '#eef3fa') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>'; if (i < m && !(i === 2 && o.mask)) g += '<path d="M-13,' + (17.7 + i * 9.4) + ' h' + [20, 13, 24][i] + '" stroke="#5d8fc7" stroke-width="2.4" stroke-linecap="round"/>'; }
      if (o.bad) g += '<circle cx="15" cy="36" r="8" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M11.6,32.6 l6.8,6.8 m0,-6.8 l-6.8,6.8" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
    if (o.ok) g += '<circle cx="15" cy="36" r="8" fill="#5fae72" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M11,36 l3,3.4 5,-7" stroke="#fff" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, 2.2) + '">' + g + '</g>';
    if (o.pen) { var c = Q(x + 7, y - 6, 12, 0); s += '<path d="M' + P([c[0], c[1] + 2]) + ' l13,-17" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([c[0] + 2, c[1] - 0.6]) + ' l11,-14.4" stroke="#e5534b" stroke-width="3.4" stroke-linecap="round"/>'; }
    return wrapG('ido-loanform', s, o);
  }
  G.loanForm = function (x, y) { return { x: x, y: y, a: 38, t: 66, parts: [{ hu: 27, hv: 8, t: 46 }, { z: 46, hu: 27, hv: 15, t: 20 }] }; };
  // end LoanForm

  // begin BookBus
  // BookBus: a blue bus with an open side and two shelves of books. In this course: the program that keeps the records, or the branch that gets the books.
  // o: full (false: empty shelves), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 48. Outline G.bookBus(x, y).
  function BookBus(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 48, s = '', g, i, k, col = ['#e5534b', '#f5c542', '#5fae72', '#b79ce6', '#f2a63c'];
    if (o.highlight) s += ring(x, F, 39, 20);
    s += prism(x, y + 2, 33, 13, 42, { top: '#e7f0fb', side: '#5d8fc7' }, { sdy: 8, sw: 1.5 });
    g = '<rect x="-30" y="8" width="11" height="13" rx="1.5" fill="#cfe6f5" stroke="' + INK + '" stroke-width="1.2"' + NS + '/><rect x="-15" y="6" width="43" height="27" rx="1.5" fill="#fff3d6" stroke="' + INK + '" stroke-width="1.3"' + NS + '/><path d="M-15,19.4 H28" stroke="' + INK + '" stroke-width="1.4"/>';
    if (o.full !== false) for (k = 0; k < 2; k++) for (i = 0; i < 9; i++) { var h = 8 + (i * 5 + k * 3) % 4; g += '<rect x="' + n(-13 + i * 4.4) + '" y="' + n((k ? 33 : 19.4) - h) + '" width="3.8" height="' + h + '" fill="' + col[(i + k * 2) % 5] + '" stroke="' + INK + '" stroke-width=".8"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y + 2, 13) + '">' + g + '</g>';
    [[-21, -13], [20, -13]].forEach(function (q) { var c = Q(x, F - 5, q[0], q[1]); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="6.2" ry="7.4" fill="#2b3145" stroke="' + INK + '" stroke-width="1.3"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="2.6" ry="3.2" fill="#cfd5e6"/>'; });
    return wrapG('ido-bookbus', s, o);
  }
  G.bookBus = function (x, y) { return { x: x, y: y, a: 44, t: 48, hu: 34, hv: 14 }; };
  // end BookBus

  // begin ClerkSheet
  // ClerkSheet: a large sheet of rules on a stand, one line for each kind of thing, with a coloured sign and an answer. In this course: a switch, and each line is a case.
  // o: rows (1 to 5, default 3), gap (1 to 5: this line has no answer, a red question mark), hot (1 to 5: the line that fits), other (true: the last line is grey and takes all, a default), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 66. Outline G.clerkSheet(x, y).
  function ClerkSheet(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 66, s = '', g, i, m = o.rows == null ? 3 : o.rows, col = ['#5d8fc7', '#5fae72', '#f2a63c', '#b79ce6', '#e88fa8'], h;
    if (o.highlight) s += ring(x, F, 34, 15);
    s += prism(x, y + 62, 24, 9, 4, 'slab', { sdy: 4, sw: 1.2 }) + prism(x, y, 28, 2.5, 59, { top: '#c79a57', side: '#a5763a' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-25" y="4" width="50" height="51" rx="1" fill="#fffdf6" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    for (i = 0; i < m; i++) { h = 5.6 + i * 10; var last = o.other && i === m - 1;
      g += '<rect x="-23" y="' + n(h) + '" width="46" height="8.8" rx="1" fill="' + (o.hot === i + 1 ? '#ffe08a' : last ? '#dfe2ea' : '#fff') + '" stroke="' + (o.gap === i + 1 ? '#e5534b' : INK) + '" stroke-width="' + (o.gap === i + 1 ? 1.8 : 1) + '"' + NS + '/>';
      g += i % 3 === 0 ? '<rect x="-20.6" y="' + n(h + 1.8) + '" width="5.4" height="5.4" fill="' + (last ? '#8d93a5' : col[i]) + '" stroke="' + INK + '" stroke-width=".8"/>' : i % 3 === 1 ? '<circle cx="-18" cy="' + n(h + 4.4) + '" r="3" fill="' + (last ? '#8d93a5' : col[i]) + '" stroke="' + INK + '" stroke-width=".8"/>' : '<path d="M-21.4,' + n(h + 7.2) + ' l3.4,-6 3.4,6 z" fill="' + (last ? '#8d93a5' : col[i]) + '" stroke="' + INK + '" stroke-width=".8"/>';
      if (o.gap === i + 1) g += '<path d="M2,' + n(h + 3) + ' q0,-2 2.4,-2 q2.6,0 2.4,2 q-.2,1.4 -2.4,1.9 v.9 M4.4,' + n(h + 7.2) + ' v.4" stroke="#e5534b" stroke-width="1.9" fill="none" stroke-linecap="round"/>';
      else g += '<path d="M-11,' + n(h + 4.4) + ' h' + [15, 11, 17, 12, 14][i] + '" stroke="#8d8790" stroke-width="2" stroke-linecap="round"/><path d="M14,' + n(h + 4.6) + ' l2,2.2 3.4,-4.6" stroke="#3f9a57" stroke-width="2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'; }
    s += '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>';
    return wrapG('ido-clerksheet', s, o);
  }
  G.clerkSheet = function (x, y) { return { x: x, y: y, a: 36, t: 66, hu: 28, hv: 9 }; };
  // end ClerkSheet

  // begin GameWall
  // GameWall: a shelf with closed places, one for each kind of game. In this course: a sealed type with the list of its subtypes.
  // o: kinds (1 to 4 places with games, default 3), guest (true: the last place has a green frame and other boxes, non-sealed), lock (true: a lock on the side, no new place can come), highlight, enter, dim.
  // (x, y) is the top-face centre; its front is along U; floor at y + 50. Outline G.gameWall(x, y).
  function GameWall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', g, i, m = o.kinds == null ? 3 : o.kinds, w, a, c;
    if (o.highlight) s += ring(x, F, 37, 18);
    s += prism(x, y, 31, 10, 50, { top: '#ecd2a6', side: '#c79a57' }, { sdy: 4, sw: 1.5 });
    g = '';
    for (i = 0; i < 4; i++) { a = -28 + (i % 2) * 29; w = i < 2 ? 4 : 27; var gg = o.guest && i === m - 1;
      g += '<rect x="' + a + '" y="' + w + '" width="27" height="20" rx="1" fill="' + (i < m ? '#fff3d6' : '#8a6a3f') + '" stroke="' + (gg ? '#3f9a57' : INK) + '" stroke-width="' + (gg ? 2.6 : 1.2) + '"/>';
      if (i >= m) continue;
      if (gg) g += '<rect x="' + (a + 4) + '" y="' + (w + 9) + '" width="8" height="9" fill="#b79ce6" stroke="' + INK + '" stroke-width="1"/><rect x="' + (a + 14) + '" y="' + (w + 5) + '" width="8" height="13" fill="#f2a63c" stroke="' + INK + '" stroke-width="1"/>';
      else if (i === 0) g += '<rect x="' + (a + 4) + '" y="' + (w + 12) + '" width="19" height="6" fill="#5d8fc7" stroke="' + INK + '" stroke-width="1"/><rect x="' + (a + 6) + '" y="' + (w + 6) + '" width="16" height="6" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>';
      else if (i === 1) g += '<rect x="' + (a + 6) + '" y="' + (w + 5) + '" width="8" height="12" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><rect x="' + (a + 11) + '" y="' + (w + 6) + '" width="8" height="12" rx="1" fill="#fff" stroke="' + INK + '" stroke-width="1"/><circle cx="' + (a + 15) + '" cy="' + (w + 12) + '" r="2" fill="#e5534b"/>';
      else if (i === 2) g += '<rect x="' + (a + 8) + '" y="' + (w + 7) + '" width="11" height="11" rx="2" fill="#5fae72" stroke="' + INK + '" stroke-width="1"/><circle cx="' + (a + 11) + '" cy="' + (w + 10) + '" r="1.2" fill="#fff"/><circle cx="' + (a + 13.5) + '" cy="' + (w + 12.5) + '" r="1.2" fill="#fff"/><circle cx="' + (a + 16) + '" cy="' + (w + 15) + '" r="1.2" fill="#fff"/>';
      else g += '<circle cx="' + (a + 13.5) + '" cy="' + (w + 12) + '" r="6" fill="#f2a63c" stroke="' + INK + '" stroke-width="1"/><path d="M' + (a + 13.5) + ',' + (w + 8) + ' v4 l3,2" stroke="' + INK + '" stroke-width="1.4" fill="none"/>'; }
    s += '<g transform="' + onLeft(x, y, 10) + '">' + g + '</g>';
    if (o.lock) { c = Q(x, y, 31, 0); s += '<path d="M' + P([c[0] - 5, c[1] + 22]) + ' v-5 a5,5 0 0 1 10,0 v5" fill="none" stroke="' + INK + '" stroke-width="2.6"/><rect x="' + n(c[0] - 7.5) + '" y="' + n(c[1] + 21) + '" width="15" height="12" rx="2" fill="#f5c542" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] + 27) + '" r="1.8" fill="' + INK + '"/>'; }
    return wrapG('ido-gamewall', s, o);
  }
  G.gameWall = function (x, y) { return { x: x, y: y, a: 36, t: 50, hu: 32, hv: 11 }; };
  // end GameWall

  // begin GameBox
  // GameBox: a game in a box with a dice on top, on a low table. In this course: one value, of a kind that the switch knows or does not know.
  // o: fresh (true: a star, nobody knows this kind), plain (true: a white box with no picture, it has no kind), broken (true: a crack with a plaster), highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 24. Outline G.gameBox(x, y).
  function GameBox(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '', c;
    if (o.highlight) s += ring(x, F, 31, 25);
    s += prism(x, y, 25, 19, 24, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y - 13, 18, 14, 13, o.plain ? { top: '#fff', side: '#d8dde6' } : o.broken ? { top: '#f0a7b5', side: '#c96a80' } : o.fresh ? { top: '#b79ce6', side: '#8566c2' } : { top: '#7fb2e6', side: '#4d7fb8' }, { shadow: false, sw: 1.4 });
    c = [x, y - 13];
    if (o.fresh) { var p = [], i; for (i = 0; i < 10; i++) { var r = i % 2 ? 4.4 : 10, t = -Math.PI / 2 + i * Math.PI / 5; p.push(P([c[0] + r * Math.cos(t), c[1] - 12 + r * Math.sin(t)])); } s += '<path d="M' + p.join(' L') + ' Z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>'; }
    else if (o.broken) s += '<g transform="translate(' + P(c) + ') rotate(-24)"><rect x="-12" y="-4" width="24" height="8" rx="4" fill="#fff3d6" stroke="' + INK + '" stroke-width="1.3"/><rect x="-3.6" y="-4" width="7.2" height="8" fill="#f2c9a0" stroke="' + INK + '" stroke-width="1"/></g>';
    else if (!o.plain) { s += prism(c[0], c[1] - 9, 5.6, 5.6, 9, { top: '#fff', side: '#d8dde6' }, { shadow: false, sw: 1.3 }) + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 9) + '" r="1.7" fill="#e5534b"/>'; }
    return wrapG('ido-gamebox', s, o);
  }
  G.gameBox = function (x, y) { return { x: x, y: y, a: 48, t: 24, hu: 26, hv: 20 }; };
  // end GameBox

  // begin TreeHouse
  // TreeHouse: a round tree with a platform, a ladder and a small house. In this course: the result that the user waits for.
  // o: build (0 only the tree, 1 the platform, 2 the ladder too, 3 the house, default 3), highlight, enter, dim. (x, y) is the middle of the platform; floor at y + 34. Outline G.treeHouse(x, y).
  function TreeHouse(o) {
    o = o || {}; var x = o.x, y = o.y, K = .79, F = y + 34, s = '', b = o.build == null ? 3 : o.build, c, d;
    if (o.highlight) s += ring(x, F, 30, 24);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="26" ry="11" fill="' + INK + '" opacity=".12"/>';
    s += '<path d="M' + P([x - 7, F]) + ' q3,-20 2,-56 h10 q-1,36 3,56 q-8,5 -15,0 z" fill="#a5763a" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 27, y - 18]) + ' q-9,-13 5,-20 q2,-15 18,-13 q12,-8 21,4 q14,2 11,16 q8,11 -6,17 q-24,8 -49,-4 z" fill="#6bb56f" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/><path d="M' + P([x - 12, y - 38]) + ' q5,-6 12,-4 M' + P([x + 12, y - 30]) + ' q6,0 7,6" stroke="#3f8a4d" stroke-width="2" fill="none" stroke-linecap="round"/>';
    if (b > 0) s += prism(x, y, 24, 17, 4, WOOD, { shadow: false, sw: 1.5 });
    if (b > 2) { s += prism(x, y - 20, 14, 10, 20, { top: '#f2a63c', side: '#e0b25a' }, { shadow: false, sw: 1.5 }); c = Q(x, y - 20, 0, 0); s += '<path d="M' + P(Q(x, y - 20, -17, -12)) + ' L' + P(Q(x, y - 20, 17, -12)) + ' L' + P([Q(x, y - 20, 17, 0)[0], Q(x, y - 20, 17, 0)[1] - 13]) + ' L' + P([Q(x, y - 20, -17, 0)[0], Q(x, y - 20, -17, 0)[1] - 13]) + ' Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="M' + P(Q(x, y - 20, 17, -12)) + ' L' + P([Q(x, y - 20, 17, 0)[0], Q(x, y - 20, 17, 0)[1] - 13]) + ' L' + P(Q(x, y - 20, 17, 12)) + ' Z" fill="#c7433c" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>'; s += '<g transform="' + onLeft(x, y - 20, 10) + '"><rect x="-4" y="6" width="8" height="14" fill="#6b4a2a" stroke="' + INK + '" stroke-width="1.1"/></g>'; }
    if (b > 1) { c = Q(x, y + 4, 6, -17); d = [c[0] + 4, F + 3]; s += '<path d="M' + P([c[0] - 5, c[1] - 3]) + ' L' + P([d[0] - 8, d[1] - 4]) + ' M' + P([c[0] + 5, c[1] + 2]) + ' L' + P([d[0] + 3, d[1] + 1]) + '" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>'; for (var i = 1; i < 5; i++) { var t = i / 5, p = [c[0] - 5 + (d[0] - 8 - c[0] + 5) * t, c[1] - 3 + (d[1] - 4 - c[1] + 3) * t]; s += '<path d="M' + P(p) + ' l10.5,5" stroke="#c79a57" stroke-width="2.6"/>'; } }
    s = '<g transform="translate(' + P([x * (1 - K), F * (1 - K)]) + ') scale(' + K + ')">' + s + '</g>';
  return wrapG('ido-treehouse', s, o);
  }
  G.treeHouse = function (x, y) { return { x: x, y: y - 17, a: 38, t: 51, hu: 21, hv: 18 }; };
  // end TreeHouse

  // begin ToolBench
  // ToolBench: a low bench with one tool on it. In this course: one item that goes through a switch, and its open case shows the components.
  // o: tool ('saw' | 'drill' | 'lift' | 'none', default 'saw'), open (true: the case is open and shows two small parts with labels), fresh (true: a star, the tool has a second label), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 22. Outline G.toolBench(x, y).
  function ToolBench(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', c, k = o.tool || 'saw', g = '';
    if (o.highlight) s += ring(x, F, 37, 22);
    s += prism(x, y, 31, 16, 22, { top: '#f4f1ec', side: '#5fae72' }, { sdy: 4, sw: 1.5 });
    if (o.open) { c = Q(x, y, 0, 8); s += prism(c[0], c[1] - 20, 25, 1.6, 20, { top: '#e5534b', side: '#c7433c' }, { shadow: false, sw: 1.3 }) + prism(x, y - 7, 25, 10, 7, { top: '#3a3f55', side: '#e5534b' }, { shadow: false, sw: 1.4 }); }
    var h = o.open ? 9 : 4;
    if (k === 'saw') g = '<path d="M-22,-6 L12,9 l2,-8 L-20,-12 z" fill="#e7ebf3" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/><path d="M-21,-5 l1,3 3,-1.4 1,3 3,-1.4 1,3 3,-1.4 1,3 3,-1.4 1,3 3,-1.4 1,3 3,-1.4" fill="none" stroke="' + INK + '" stroke-width="1.1"/><path d="M11,10 l3,-12 q11,0 12,8 q-1,9 -15,4 z" fill="#f2a63c" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><ellipse cx="18.6" cy="5" rx="3.4" ry="2.6" fill="#f4f1ec" stroke="' + INK + '" stroke-width="1"/>';
    else if (k === 'drill') g = '<path d="M-26,-8 l14,3" stroke="' + INK + '" stroke-width="3"/><path d="M-13,-11 l22,5 q6,2 5,8 l-28,-5 z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="M2,-1 l9,2 2,13 -8,-2 z" fill="#3a3f55" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    else if (k === 'lift') g = '<path d="M-14,9 l22,-22 M-6,13 l22,-22" stroke="' + INK + '" stroke-width="3.6" stroke-linecap="round"/><path d="M-11.5,10.6 m1,-4.6 l8,4 m-2,-10 l8,4 m-2,-10 l8,4 m-2,-10 l8,4" stroke="#c79a57" stroke-width="2.8"/>';
    s += '<g transform="translate(' + P([x, y - h]) + ')">' + g + '</g>';
    if (o.open) [[-14, '#5d8fc7'], [13, '#5fae72']].forEach(function (q) { var e = Q(x, y, q[0], -16); s += '<path d="M' + P([e[0] - 8, e[1] + 1]) + ' l16,8 v9 l-16,-8 z" fill="#fff" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([e[0] - 5, e[1] + 7]) + ' l10,5" stroke="' + q[1] + '" stroke-width="2.6"/>'; });
    if (o.fresh) { var p = [], i; c = Q(x, y, 22, 12); for (i = 0; i < 10; i++) { var r = i % 2 ? 4.2 : 9.4, t = -Math.PI / 2 + i * Math.PI / 5; p.push(P([c[0] + r * Math.cos(t), c[1] - 16 + r * Math.sin(t)])); } s += '<path d="M' + p.join(' L') + ' Z" fill="#f5c542" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>'; }
    return wrapG('ido-toolbench', s, o);
  }
  G.toolBench = function (x, y) { return { x: x, y: y, a: 40, t: 22, hu: 32, hv: 17 }; };
  // end ToolBench

  // begin CostumeRack
  // CostumeRack: a rail on two feet with up to three costumes. In this course: the records of a model, each with its own data only.
  // o: count (0 to 3: how many costumes hang there), twin (true: two equal red coats hang there), highlight, enter, dim. (x, y) is the middle of the rail; floor at y + 58. Outline G.costumeRack(x, y).
  function CostumeRack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, s = '', m = o.count == null ? 3 : o.count, A = Q(x, y, -30, 0), B = Q(x, y, 30, 0), i, c;
    if (o.highlight) s += ring(x, F, 37, 15);
    s += '<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="32" ry="13" fill="' + INK + '" opacity=".1"/>';
    [A, B].forEach(function (q) { s += '<path d="M' + P(q) + ' v58 m-7,-3.5 l14,7 m-14,0 l14,-7" stroke="' + INK + '" stroke-width="4.6" stroke-linecap="round" fill="none"/><path d="M' + P(q) + ' v58" stroke="#b9c0d0" stroke-width="2"/>'; });
    s += '<path d="M' + P(A) + ' L' + P(B) + '" stroke="' + INK + '" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P(A) + ' L' + P(B) + '" stroke="#b9c0d0" stroke-width="2.6" stroke-linecap="round"/>';
    function coat(q, body, trim, kind) { var a = q[0], b = q[1]; s += '<path d="M' + P([a, b]) + ' v5" stroke="' + INK + '" stroke-width="1.8"/><path d="M' + P([a - 3, b + 5]) + ' L' + P([a - 11, b + 11]) + ' l-2,14 5,1 1,-6 -2,20 h18 l-2,-20 1,6 5,-1 -2,-14 -8,-6 z" fill="' + body + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>' + (kind === 'pirate' ? '<path d="M' + P([a, b + 7]) + ' v32" stroke="' + trim + '" stroke-width="2.4"/><circle cx="' + n(a - 4) + '" cy="' + n(b + 18) + '" r="1.5" fill="' + trim + '"/><circle cx="' + n(a - 4) + '" cy="' + n(b + 26) + '" r="1.5" fill="' + trim + '"/><path d="M' + P([a - 8, b + 31]) + ' h16" stroke="' + INK + '" stroke-width="2.6"/>' : kind === 'lion' ? '<circle cx="' + n(a) + '" cy="' + n(b + 9) + '" r="7" fill="#a5632f" stroke="' + INK + '" stroke-width="1.2"/><circle cx="' + n(a) + '" cy="' + n(b + 9) + '" r="4" fill="' + body + '"/>' : '<path d="M' + P([a - 7, b + 23]) + ' l3,-4 4,4 4,-4 3,4" stroke="' + trim + '" stroke-width="2.2" fill="none"/><path d="M' + P([a - 8, b + 35]) + ' h16" stroke="' + trim + '" stroke-width="2.6"/>'); }
    var K = o.twin ? [['#c7433c', '#f5c542', 'pirate'], ['#c7433c', '#f5c542', 'pirate']] : [['#c7433c', '#f5c542', 'pirate'], ['#f2c26a', '#a5632f', 'lion'], ['#b79ce6', '#fff', 'queen']];
    for (i = 0; i < Math.min(m, K.length); i++) coat(Q(x, y, o.twin ? -11 + i * 24 : -19 + i * 19, 0), K[i][0], K[i][1], K[i][2]);
    return wrapG('ido-costumerack', s, o);
  }
  G.costumeRack = function (x, y) { return { x: x, y: y, a: 36, t: 58, hu: 32, hv: 9 }; };
  // end CostumeRack

  // begin PirateGuest
  // PirateGuest: a man who hires a costume. In this course: the user who waits for an answer.
  // o: pirate (true: a red coat, a black hat and a patch), half (true: the hat and no coat, a wrong mix), skin, hair, face, highlight, enter, dim. (x, y) is the outline top of a Person; feet at y + 40. Outline G.pirateGuest(x, y).
  function PirateGuest(o) {
    o = o || {}; var x = o.x, y = o.y, s = D.Person({ x: x, y: y, shirt: o.pirate ? '#c7433c' : 'blue', skin: o.skin || 'light', hair: o.hair || '#a5632f', face: o.face || 'left', hold: 'none', highlight: o.highlight });
    if (o.pirate) s += '<path d="M' + P([x, y + 3]) + ' v17" stroke="#f5c542" stroke-width="2.4"/><path d="M' + P([x - 7, y + 15]) + ' h14" stroke="' + INK + '" stroke-width="3"/>';
    if (o.pirate || o.half) s += '<path d="M' + P([x - 14, y - 15.5]) + ' q3,-13 14,-13 q11,0 14,13 q-14,-6 -28,0 z" fill="#2b3145" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><circle cx="' + n(x) + '" cy="' + n(y - 22.5) + '" r="2.6" fill="#fff"/>';
    return wrapG('ido-pirateguest', s, { enter: o.enter, dim: o.dim });
  }
  G.pirateGuest = function (x, y) { return { x: x, y: y, a: 34, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };
  // end PirateGuest

  var JVM_CATALOG = [
    { name: 'CoffeeMachine', geo: 'coffeeMachine', what: 'a large coffee machine of a shop: a slow thing that a program sets up, such as an HTTP client, or a warm process (on, cups: 0 to 2)' },
    { name: 'TeaSet', geo: 'teaSet', what: 'a teapot and cups on a small table: one answer for one customer (cups: 0 to 2, steam)' },
    { name: 'FireEngine', geo: 'fireEngine', what: 'a fire engine with a ladder: the program at each start (ladder, lamp, water)' },
    { name: 'CoatHooks', geo: 'coatHooks', what: 'hooks with the coats and helmets of a crew, or the same things in a box: classes that are ready, or not (coats: 0 to 3)' },
    { name: 'FireHouse', geo: 'fireHouse', what: 'a house with a fire in its kitchen: the user who waits for the first answer (fire, water)' },
    { name: 'StreetMap', geo: 'streetMap', what: 'a street plan of a town on a small stand: the code in a JAR (closed: a red cross on the bridge, year: a date on the cover)' },
    { name: 'ShopVan', geo: 'shopVan', what: 'a shop in a van with an open side, its seller and its goods: a native image, which has only what the build put in (goods: 0 to 4, seller, open)' },
    { name: 'Factory', geo: 'factory', what: 'a factory with two chimneys: a build, which makes a finished thing (run)' },
    { name: 'Barn', geo: 'barn', what: 'a red barn with a cow at its door: the user of a program, who needs one thing (lit, calf)' },
    { name: 'OldCamera', geo: 'oldCamera', what: 'an old camera on three legs: it saves a full scene, such as a checkpoint (flash)' },
    { name: 'BigPhoto', geo: 'bigPhoto', what: 'a large photo of a shop that stands on the floor: a saved process that you can step into (black, n: 1 to 3 copies)' },
    { name: 'CrownStand', geo: 'crownStand', what: 'a crown on a red cushion: a class, from its first step to its use (stones: false, broken, paper, n: 2, empty, small)' },
    { name: 'KingActor', geo: 'kingActor', what: 'a singer in the robe of a king, with or without a crown: the code that needs a class (crown: ok, small or none)' },
    { name: 'PuppetStage', geo: 'puppetStage', what: 'a puppet theatre with a moon or a sun and a dragon on strings: a program on its screen (moon: 0 to 2, sun, dragon, open)' },
    { name: 'CueDesk', geo: 'cueDesk', what: 'a person at a small desk with a pile of cards and three hooks: the operand stack (cards: 0 to 4)' },
    { name: 'PuppetMan', geo: 'puppetMan', what: 'a person who holds the wooden cross of a puppet on strings (puppet: dragon, moon or none)' },
    { name: 'SoloStage', geo: 'soloStage', what: 'a small round stage with a child who sings, in the light of a lamp or in the dark: a program that waits for its link (light, dress)' },
    { name: 'LightDesk', geo: 'lightDesk', what: 'a person behind a light desk with sliders, lamps and paper slips: a thread that runs a line of the code (slips, on)' },
    { name: 'FilmCamera', geo: 'filmCamera', what: 'a film camera on three legs: the caller of an interface (on: it records)' },
    { name: 'MovieStar', geo: 'movieStar', what: 'a film actor with a gold scarf and dark glasses: the target behind a proxy, or the proxy with a notebook (note, plain)' },
    { name: 'StarDesk', geo: 'starDesk', what: 'the gate of a film studio: a counter with a barrier and the stand-in of a star behind it: a dynamic proxy' },
    { name: 'LionSuit', geo: 'lionSuit', what: 'a person in a lion costume on a parade float: a generated subclass that adds work to each call (roar, pocket, hollow)' },
    { name: 'DrumWagon', geo: 'drumWagon', what: 'a wagon with a very large drum: work that goes on and needs a warning first (stop)' },
    { name: 'CandySack', geo: 'candySack', what: 'an open sack of sweets: the fields of a bean (empty)' },
    { name: 'SewTable', geo: 'sewTable', what: 'the sewing table of TailorTable, with an outline that is taller, so a name over it is clear of the head' },
    { name: 'SongBook', geo: 'songBook', what: 'a thick song book that stands on a small table, with a stamp for its edition: a class file (stamp, bad, sheet)' },
    { name: 'ChoirRow', geo: 'choirRow', what: 'three singers in blue robes behind one long song sheet: the JVM that runs a class (sing, confused)' },
    { name: 'IceRink', geo: 'iceRink', what: 'a round ice rink with a skater: a class that is in use and cannot stop (jump, fall)' },
    { name: 'PizzaCook', geo: 'pizzaCook', what: 'a cook with a white hat behind a counter with pizzas: a program that gets faster (mode: card, note or heart; pizzas)' },
    { name: 'PizzaOven', geo: 'pizzaOven', what: 'a round stone oven with a fire: the processor that does the work (hot)' },
    { name: 'PizzaScooter', geo: 'pizzaScooter', what: 'a red scooter with a box and its driver, who waits or leaves: the caller who waits for a result (boxes, gone)' },
    { name: 'NoteWall', geo: 'noteWall', what: 'a short wall with yellow notes: the code cache, or the notes of a profile (notes, old)' },
    { name: 'FryCook', geo: 'fryCook', what: 'a cook with a striped apron behind a counter with a fryer, fish and chips: a program in a hot loop (fish, chips, bowl)' },
    { name: 'SauceTray', geo: 'sauceTray', what: 'a tray on a small table with one to three bottles of sauce: the types that came to a call (n)' },
    { name: 'ChipPress', geo: 'chipPress', what: 'a steel press that cuts a potato into chips with one pull: an intrinsic, ready machine code (full)' },
    { name: 'JudgeTable', geo: 'judgeTable', what: 'a judge behind a table with a stopwatch and bowls of soup: the benchmark that uses each result (bowls, watch)' },
    { name: 'SoupBowl', geo: 'soupBowl', what: 'one large bowl on a small stand, with soup or empty: an empty benchmark next to the real one (empty)' },
    { name: 'CutTable', geo: 'cutTable', what: 'a kitchen table with one cutting board or two, and a gap between them: cache lines (boards, gap, busy, trays)' },
    { name: 'ClockBook', geo: 'clockBook', what: 'one large open book on a desk under one clock: a flight recording, one log for all (lines, hot)' },
    { name: 'FoodLift', geo: 'foodLift', what: 'a small food lift between the kitchen and the deck, with or without a waiter in it: a lock (busy, bowl)' },
    { name: 'CandyTable', geo: 'candyTable', what: 'a person behind a table with a pan of sugar and sweets in rows: a busy method (sweets, card, wait)' },
    { name: 'FlameBoard', geo: 'flameBoard', what: 'a board with paper strips in layers, wide and narrow: a flame graph (hot: the strip that is marked)' },
    { name: 'PlateWash', geo: 'plateWash', what: 'a person at a sink with two stacks of plates, clean and dirty: the garbage collector (clean, dirty, stop)' },
    { name: 'PancakeCook', geo: 'pancakeCook', what: 'a cook with a pan at a hot plate, with or without a book in the hand: a hot method (stack, book, blank)' },
    { name: 'LoanForm', geo: 'loanForm', what: 'a paper form in a clear sleeve on a desk stand: a record (filled, bad, list, pen, mask, tag)' },
    { name: 'BookBus', geo: 'bookBus', what: 'a bus full of books with an open side: a library on wheels (full)' },
    { name: 'ClerkSheet', geo: 'clerkSheet', what: 'a large sheet on a stand with one line for each kind, and one line that can be empty: a switch (rows, gap, hot, top)' },
    { name: 'GameWall', geo: 'gameWall', what: 'a shelf with one place for each kind of game, and a place for guests: a sealed type (kinds, guest, lock)' },
    { name: 'GameBox', geo: 'gameBox', what: 'one game in a box on a small table, known or new: a value of a subtype (new, plain, broken)' },
    { name: 'TreeHouse', geo: 'treeHouse', what: 'a tree with a small house on a platform, in steps of its construction: the result of the work (build)' },
    { name: 'ToolBench', geo: 'toolBench', what: 'one thing of a tool shop on a bench, with a label that opens: an item in a switch (tool, open, missing)' },
    { name: 'CostumeRack', geo: 'costumeRack', what: 'a rail on wheels with three costumes: pirate, lion, queen (n, marks)' },
    { name: 'PirateGuest', geo: 'pirateGuest', what: 'a customer, in his own clothes or as a pirate with a hat: the user of the program (pirate)' }
  ];
  Object.assign(D, { CoffeeMachine: CoffeeMachine, TeaSet: TeaSet, FireEngine: FireEngine, CoatHooks: CoatHooks, FireHouse: FireHouse, StreetMap: StreetMap, ShopVan: ShopVan, Factory: Factory, Barn: Barn, OldCamera: OldCamera, BigPhoto: BigPhoto, CrownStand: CrownStand, KingActor: KingActor, PuppetStage: PuppetStage, CueDesk: CueDesk, PuppetMan: PuppetMan, SoloStage: SoloStage, LightDesk: LightDesk, FilmCamera: FilmCamera, MovieStar: MovieStar, StarDesk: StarDesk, LionSuit: LionSuit, DrumWagon: DrumWagon, CandySack: CandySack, SewTable: SewTable, SongBook: SongBook, ChoirRow: ChoirRow, IceRink: IceRink, PizzaCook: PizzaCook, PizzaOven: PizzaOven, PizzaScooter: PizzaScooter, NoteWall: NoteWall, FryCook: FryCook, SauceTray: SauceTray, ChipPress: ChipPress, JudgeTable: JudgeTable, SoupBowl: SoupBowl, CutTable: CutTable, ClockBook: ClockBook, FoodLift: FoodLift, CandyTable: CandyTable, FlameBoard: FlameBoard, PlateWash: PlateWash, PancakeCook: PancakeCook, LoanForm: LoanForm, BookBus: BookBus, ClerkSheet: ClerkSheet, GameWall: GameWall, GameBox: GameBox, TreeHouse: TreeHouse, ToolBench: ToolBench, CostumeRack: CostumeRack, PirateGuest: PirateGuest });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
