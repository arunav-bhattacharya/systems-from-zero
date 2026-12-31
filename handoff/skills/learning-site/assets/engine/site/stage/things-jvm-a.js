/* iso-objects ebabd4e7df7d: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- JVM Workbench · more things for the lesson stage: the stories of boot, cls, perf and dop ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. */
(function () {
  'use strict';
  var PRO = window.PRO, D = window.IsoDiagram, G = D.geo, prism = D.prism, cyl = D.cyl;
  var INK = '#52618A', TXT = '#24314F', SHADOW = '#1B2B4D';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = PRO.poly;
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var PAPER = { top: '#FFFFFF', side: '#D9DFEA' }, WOOD = { top: '#EAD9C0', side: '#D3B68F' }, DARK = { top: '#4C5A78', side: '#36425C' };
  var PEN = '#B59EDC';   // the colour of the pen, and of the packet "mine": the thing that moves is the pen
  // the left face (front, along U) of a prism at (x, y): local (a along U, z down from the top edge)
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  // the green floor mark of an active thing, the same as in library.js (the page gives it the accent)
  function ring(x, fy, hu, hv) { return PRO.mark(x, fy, hu, hv); }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // a text that stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + TXT + fit + '">' + esc(t) + '</text>';
  }

  /* ---- parts that several things here use ---- */
  var ST = PRO.stroke, STEEL = { t: '#EEF2F7', l: '#D3DBE6', r: '#A9B6CA' }, GREY = { t: '#C3CDDC', l: '#A9B6CA', r: '#8595B0' }, OAKW = { t: '#EAD9C0', l: '#DCC5A2', r: '#BFA37C' }, SLAB = { t: '#F0EDE7', l: '#D9D2C6', r: '#BDB4A6' };
  var REDS = { t: '#EFA79E', l: '#DC857B', r: '#BF6358' }, GOLDS = { t: '#F8E2AE', l: '#EBC67C', r: '#CFA04F' }, BLUES = { t: '#C6D9EE', l: '#93B2D6', r: '#6F92BC' }, GREENS = { t: '#CFE5C2', l: '#A3C594', r: '#7FA571' };
  var at = function (x, y, s, k) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (k && k !== 1 ? ' scale(' + k + ')' : '') + '">' + s + '</g>'; };
  // the drawings on a front face along U (at v) and on a face along V (at u); local y goes down from z
  var faceU = function (x, F, v, z, s) { return '<g transform="' + PRO.onU(x, F, v, z) + '">' + s + '</g>'; };
  var faceV = function (x, F, u, z, s) { return '<g transform="' + PRO.onV(x, F, u, z) + '">' + s + '</g>'; };
  // a flat area on the drawing: c3 [[u, v, z] ...] with round corners
  var quad = function (x, F, pts, f, R, sw) { return '<path d="' + poly(pts.map(function (p) { return Q(x, F, p[0], p[1], p[2]); }), R === undefined ? 1.4 : R) + '" fill="' + f + '"' + (sw === 0 ? '' : PRO.line(f, sw || .7)) + ' stroke-linejoin="round"/>'; };
  // steam over a cup, puffs of smoke over a chimney, a flame; the foot of each is at (x, y)
  var steam = function (x, y, k) { return at(x, y, ST('M0,0 q-3,-3.6 0,-6.6 q3,-3.6 0,-6.6', '#A9B7CB', 1.7, .75), k); };
  var smoke = function (x, y, k) { return at(x, y, [[0, -3, 3.4], [2.6, -9, 4.4], [-.6, -16, 5.4]].map(function (c, i) { return '<circle cx="' + c[0] + '" cy="' + c[1] + '" r="' + c[2] + '" fill="#C3CCDA" fill-opacity="' + [.95, .8, .6][i] + '"/><circle cx="' + (c[0] - 1) + '" cy="' + (c[1] - 1) + '" r="' + n(c[2] * .62) + '" fill="#E3E9F1" fill-opacity=".9"/>'; }).join(''), k); };
  var flame = function (x, y, k) { return at(x, y, '<path d="M0,0 Q-10,-3 -7.4,-12.6 Q-5.4,-10 -3.6,-10.4 Q-5,-18.6 1,-24 Q1.4,-17.6 4.6,-15 Q6,-16.4 6,-18.6 Q11.6,-9 6.4,-2.6 Q4,0 0,0 Z" fill="#EC9A5A" stroke="#C9723A" stroke-width=".9" stroke-linejoin="round"/><path d="M.2,-1 Q-5,-2.6 -3,-8.6 Q-1,-7.4 0,-12 Q5.4,-7 3.4,-3 Q2.4,-1 .2,-1 Z" fill="#FBDD92"/>', k); };
  // a cup, w wide, that stands at (x, y)
  var cup = function (x, y, w, c, tea) { var h = w * .82, g = PRO.across([[0, PRO.mix(c || '#FFFFFF', '#A9B7CB', .2)], [.35, c || '#FFFFFF'], [1, PRO.mix(c || '#FFFFFF', '#7D8CA8', .45)]]), q = w / 2; return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><defs>' + g.d + '</defs>' + ST('M' + n(q - .4) + ',' + n(-h * .8) + ' q' + n(w * .34) + ',' + n(h * .1) + ' ' + n(-w * .06) + ',' + n(h * .55), '#8F9CB4', 1.5) + '<path d="M' + n(-q) + ',' + n(-h) + ' Q' + n(-q) + ',' + n(-h * .1) + ' ' + n(-q * .5) + ',0 Q0,' + n(q * .22) + ' ' + n(q * .5) + ',0 Q' + n(q) + ',' + n(-h * .1) + ' ' + n(q) + ',' + n(-h) + ' Z" fill="url(#' + g.id + ')" stroke="#8F9CB4" stroke-width=".8"/><ellipse cy="' + n(-h) + '" rx="' + n(q) + '" ry="' + n(q * .46) + '" fill="#F6F8FB" stroke="#8F9CB4" stroke-width=".7"/><ellipse cy="' + n(-h + .2) + '" rx="' + n(q * .76) + '" ry="' + n(q * .32) + '" fill="' + (tea || '#B98A62') + '"/></g>'; };
  // head and shoulders of somebody behind a counter or a window (no face); the shoulders stand at (x, y)
  var bust = function (x, y, k, o) { var h = o.hair || '#5B4032', sk = o.skin || '#EFCAA8', c = o.shirt || '#E9A96C'; return at(x, y, '<path d="M-6.6,0 V-4.6 Q-6.4,-8.2 -2.4,-8.6 H2.4 Q6.4,-8.2 6.6,-4.6 V0 Z" fill="' + c + '"' + PRO.line(c, .7) + '/><path d="M-1.8,-11.4 h3.6 v2.8 q-1.8,2 -3.6,0 Z" fill="' + PRO.mix(sk, '#8A5A40', .22) + '"/><ellipse cy="-14.6" rx="3.9" ry="4.7" fill="' + sk + '"' + PRO.line(sk, .6) + '/><path d="M-4.2,-14.6 Q-4.8,-20.2 .2,-20 Q5,-19.8 4.2,-13.6 Q3,-14.6 2.8,-16.6 Q0,-16 -2.8,-17.2 Q-3.4,-16 -4.2,-14.6 Z" fill="' + h + '"/>', k); };

  // clothes for D.Person, in the space of the figure (use them as "over"): a long robe, a wide skirt
  var robe = function (c, trim, hem) { var d = PRO.tone(c), y1 = hem || -5, g = PRO.across([[0, PRO.mix(c, '#2B3A5C', .2)], [.5, c], [1, PRO.mix(c, '#FFFFFF', .14)]]); return '<defs>' + g.d + '</defs><path d="M-3.4,-62.6 Q-7.6,-61 -8,-55 L-8.4,-40 L-11,' + (y1 - 1.6) + ' Q-11,' + y1 + ' -9.4,' + (y1 + .5) + ' Q1,' + (y1 + 3.4) + ' 11.4,' + (y1 + .5) + ' Q12.8,' + y1 + ' 12.6,' + (y1 - 1.6) + ' L8.8,-40 L8.4,-55 Q7.6,-61 5.2,-62.6 Q1.4,-59.6 -3.4,-62.6 Z" fill="url(#' + g.id + ')" stroke="' + d + '" stroke-width=".8" stroke-linejoin="round"/>' + ST('M-4.6,-30 L-6.4,' + (y1 - 3) + ' M8.4,-32 L9.6,' + (y1 - 3), d, .7, .5) + (trim ? '<path d="M1.4,-60 H4.4 L6,' + (y1 + 1.6) + ' Q2.6,' + (y1 + 2.4) + ' .2,' + (y1 + 1.8) + ' Z" fill="' + trim + '"' + PRO.line(trim, .6) + '/>' : ''); };
  var skirt = function (c, y1) { var d = PRO.tone(c), g = PRO.across([[0, PRO.mix(c, '#2B3A5C', .2)], [.5, c], [1, PRO.mix(c, '#FFFFFF', .2)]]); return '<defs>' + g.d + '</defs><path d="M-7.4,-42 Q.4,-40.4 8,-42 L13.6,' + y1 + ' Q13.8,' + (y1 + 1.6) + ' 12,' + (y1 + 2) + ' Q.6,' + (y1 + 4.8) + ' -11,' + (y1 + 2) + ' Q-12.8,' + (y1 + 1.6) + ' -12.6,' + y1 + ' Z" fill="url(#' + g.id + ')" stroke="' + d + '" stroke-width=".8" stroke-linejoin="round"/>' + ST('M-3.6,-38 L-6,' + y1 + ' M1,-38 L1.4,' + (y1 + 1) + ' M5,-38 L8,' + y1, d, .7, .5); };
  // three legs under a camera: from (x, y) to the floor F
  var tripod = function (x, y, F, c) { return PRO.pool(x, F - 1, 13, .22) + [[0, -9], [-18, 3], [18, 5]].map(function (q) { return PRO.rod('M' + P([x, y]) + ' L' + P([x + q[0], F + q[1] - 1]), 2.6, c); }).join(''); };

  // a counter: a coloured body under a white top; its front lies at v = -hv + 1.4
  var counter = function (x, F, hu, hv, h, c, top) { return PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu + 1.4, hu - 1.4, -hv + 1.4, hv - 1.4, 0, h - 4, c, { R: 3.4, f: 0 }) + PRO.box(x, F, -hu, hu, -hv, hv, h - 4.4, h, top || { t: '#FFFFFF', l: '#E6EBF2', r: '#C3CDDC' }, { R: 4, f: .8 }); };
  // a card for the far hand of a D.Person (use it as "thing"): white with lines, or a yellow note with a tick
  var handCard = function (note) { return PRO.rr(13.6, -63, 14.6, 17.6, note ? '#FBE3A2' : '#FFFFFF', 1.8, .9) + (note ? ST('M17,-54.4 l3,3.4 5,-7.4', '#5C9A5A', 2.2) : ST('M16.6,-59 h8.6 M16.6,-55.8 h8.6 M16.6,-52.6 h8.6 M16.6,-49.4 h5', '#A9B4C8', 1.2)); };
  // a round badge with a white sign: 'bad' a cross, 'ok' a tick, 'stop' a bar
  var badge = function (x, y, r, k) { var c = k === 'ok' ? '#7DBB74' : '#E07A6E', d = k === 'ok' ? 'M-.42,.04 L-.1,.36 L.44,-.34' : k === 'stop' ? 'M-.5,0 H.5' : 'M-.36,-.36 L.36,.36 M.36,-.36 L-.36,.36'; return at(x, y, '<circle r="' + r + '" fill="' + c + '"' + PRO.line(c, .9) + '/><g transform="scale(' + r + ')">' + ST(d, '#FFFFFF', .3) + '</g>'); };

  // begin CoffeeMachine
  // CoffeeMachine: a large coffee machine on a stand. In this course: something that takes long to set up, such as an HTTP client, or a process that is warm.
  // o: on (true: a green lamp and steam), cups (0 to 2 cups under it), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre of the machine; floor at y + 50. Outline G.coffeeMachine(x, y).
  function CoffeeMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, hu = 26, hv = 13, s = '', g, i, m = o.cups || 0, IN = { b: '#8290AA', s: '#66758F', f: '#C3CDDC' };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu + 1, hu - 1, -hv + 1, hv - 1, 0, 14, OAKW, { R: 3, f: 0 }) + faceU(x, F, -hv + 1, 14, PRO.drawer(-21, 3.4, 20, 7.4, '#F0E2CB', { c: '#8A7A64' }) + PRO.drawer(1, 3.4, 20, 7.4, '#F0E2CB', { c: '#8A7A64' })) + PRO.box(x, F, -hu, hu, -hv, hv, 13, 16, SLAB, { R: 3.4, f: .6 });
    s += PRO.shade(x, F, -24, 24, -11, 11, 16, .2) + PRO.box(x, F, -24, 24, -11, 11, 16, 50, REDS, { R: 4, f: 1 });
    // the front: a lamp, a clock, two knobs; under them the open place with two spouts and a grid
    g = PRO.rr(-20, 3.4, 39.6, 6.6, '#F6F8FB', 2.4, .7) + '<circle cx="-15.4" cy="6.7" r="2" fill="' + (o.on ? '#7DBB74' : '#C3CDDC') + '"' + PRO.line(o.on ? '#7DBB74' : '#C3CDDC', .6) + '/><circle cy="6.7" r="2.5" fill="#fff" stroke="#7D8CA8" stroke-width=".7"/>' + ST('M0,6.7 l1.2,-1.4', '#46536E', .8) + ST('M8.4,6.7 h7', '#A9B4C8', 1.8);
    g += PRO.hole(-19, 12.6, 38, 18, 5, IN, { R: 2 });
    for (i = 0; i < 6; i++) g += ST('M' + n(-14 + i * 5.6) + ',29.4 l2.6,-2.6', '#8595B0', .8);
    [-7, 9].forEach(function (q) { g += PRO.rr(q - 4.4, 12.4, 8.8, 4, '#E6EBF2', 1.2, .7) + PRO.rr(q - 1.6, 16.2, 3.2, 3, '#C3CDDC', .8, .6); });
    s += faceU(x, F, -11, 50, g);
    for (i = 0; i < Math.min(2, m); i++) { var q = Q(x, F, i ? 10 : -6, -11.4, 20.6); s += cup(q[0] + 1, q[1], 8.4); }
    [-13, 0, 13].forEach(function (u) { var c = Q(x, F, u, 0, 50); s += cup(c[0], c[1] + 1, 9.4, '#FFFFFF', '#D9E0EA'); });
    if (o.on) s += steam(x - 13, y - 16, .9) + steam(x, y - 9.4, .9);
    return wrapG('ido-coffeemachine', s, o);
  }
  G.coffeeMachine = function (x, y) { return { x: x, y: y, a: 40, t: 50, hu: 26, hv: 13 }; };
  // end CoffeeMachine

  // begin TeaSet
  // TeaSet: a teapot and cups on a small table. In this course: the answer that one customer gets.
  // o: cups (0 to 2), steam (default true), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.teaSet(x, y).
  function TeaSet(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', m = o.cups == null ? 1 : o.cups, c, g = PRO.rg(-4, -13, 17, [[0, '#E3F1FA'], [.5, '#B9D9EE'], [1, '#86AFCD']]), L = '#5F87A8';
    if (o.highlight) s += ring(x, F, 28, 24);
    s += PRO.shade(x, F, -20, 20, -14, 14, 0, .08);
    [[-17, 11], [-17, -11], [17, 11], [17, -11]].forEach(function (q) { s += PRO.box(x, F, q[0] - 2, q[0] + 2, q[1] - 2, q[1] + 2, 0, 23, OAKW, { R: 1.2, f: 0 }); });
    s += PRO.box(x, F, -21, 21, -15, 15, 22, 26, OAKW, { R: 4, f: 1 });
    c = Q(x, y, -7, 3); s += PRO.pool(c[0], c[1] - .4, 11, .24);
    // the pot: the handle, the spout, the body, a band, the lid
    s += at(c[0], c[1], PRO.rod('M-9.6,-15 q-10.6,1.4 -1.4,11', 2.2, '#A9CFE8') + '<path d="M8.4,-5 Q14,-7.6 16,-14.4 Q16.6,-15.8 18.4,-15.2 L20.4,-14.4 Q21.4,-13.8 20.8,-12.6 Q17.4,-3.4 9,-.6 Z" fill="#9CC6E2" stroke="' + L + '" stroke-width=".9" stroke-linejoin="round"/><defs>' + g.d + '</defs><path d="M-7.2,-.2 Q-12.6,-3.4 -12.4,-9.4 Q-11.4,-18.4 0,-18.6 Q11.4,-18.4 12.4,-9.4 Q12.6,-3.4 7.2,-.2 Q0,2.2 -7.2,-.2 Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width=".9"/>' + ST('M-11.6,-7 Q0,-2.4 11.6,-7', '#FFFFFF', 1.6, .8) + '<ellipse cy="-17.6" rx="7" ry="2.7" fill="#CFE5F4" stroke="' + L + '" stroke-width=".8"/><path d="M-5.4,-18 Q-4.6,-21 0,-21 Q4.6,-21 5.4,-18 Q0,-16 -5.4,-18 Z" fill="#DCEDF8" stroke="' + L + '" stroke-width=".7"/><circle cy="-22.4" r="2" fill="#E08D82" stroke="#A9574C" stroke-width=".7"/>' + ST('M-8.8,-9 q.6,-4 3.6,-5.6', '#fff', 1.6, .8));
    [[10, -8], [15, 7]].slice(0, m).forEach(function (q) { var k = Q(x, y, q[0], q[1]); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1] - .4) + '" rx="7.4" ry="3.6" fill="#EEF2F7" stroke="#8F9CB4" stroke-width=".7"/>' + cup(k[0], k[1] - .6, 10); if (o.steam !== false) s += steam(k[0], k[1] - 11, 1); });
    return wrapG('ido-teaset', s, o);
  }
  G.teaSet = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 21, hv: 15 }; };
  // end TeaSet

  // begin FireEngine
  // FireEngine: a fire engine with a ladder on its roof. In this course: a program at each start, and what it has ready.
  // o: ladder (default true), lamp (true: the blue lamp shines), water (true: the tank is full, with a drop on the side), highlight, enter, dim.
  // It drives along U. (x, y) is the roof centre; floor at y + 40. Outline G.fireEngine(x, y).
  function FireEngine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', hv = 14, i, g, a = [], GL = '#C5DDF0';
    if (o.highlight) s += ring(x, F, 46, hv + 8);
    s += PRO.shadow(x, F, -39, 42, -hv, hv) + PRO.box(x, F, -38, 41, -hv + 1, hv - 1, 3.4, 8, { t: '#66758F', l: '#66758F', r: '#55637F' }, { R: 2, f: 0 });
    // the body with two shutters, a white band and the gauge of the tank
    s += PRO.box(x, F, -40, 17, -hv, hv, 6, 35, REDS, { R: 3.4, f: 1 });
    g = [-36, -19].map(function (u) { return PRO.rr(u, 4.6, 14.4, 11, '#EEF2F7', 1.4, .8) + ST('M' + (u + 1.4) + ',8.2 h11.6 M' + (u + 1.4) + ',10.6 h11.6 M' + (u + 1.4) + ',13 h11.6', '#A9B4C8', .8); }).join('') + ST('M-37.6,18.6 H14.4', '#FFFFFF', 2.4) + '<circle cx="5.6" cy="10" r="5" fill="#EEF2F7" stroke="#7D8CA8" stroke-width=".8"/><circle cx="5.6" cy="10" r="3.7" fill="' + (o.water ? '#7FB0D6' : '#FFFFFF') + '"/>' + (o.water ? '<path d="M5.6,7 q3,3.4 1.6,4.8 q-1.6,1.4 -3.2,0 q-1.4,-1.4 1.6,-4.8 z" fill="#fff"/>' : ST('M5.6,10 l2,-2', '#8F9CB4', .9));
    s += faceU(x, F, -hv, 35, g);
    // the cab: a slope with the windscreen, a side window, lamps and a grille
    s += PRO.run(x, F, 'v', [[17.6, 6, 1], [17.6, 32, 3], [36, 32, 4], [42.6, 20, 3], [42.6, 6, 2]], -hv, hv, { t: REDS.t, m: REDS.l, d: REDS.r }, 3);
    s += quad(x, F, [[37.4, -hv + 3.4, 30.2], [37.4, hv - 3.4, 30.2], [42.4, hv - 3.4, 21], [42.4, -hv + 3.4, 21]], GL, 1.8) + quad(x, F, [[37.8, -4, 29.4], [37.8, 1, 29.4], [42, -5, 21.6], [42, -9, 21.6]].slice(0, 4), '#FFFFFF', .6, 0).replace('fill="#FFFFFF"', 'fill="#FFFFFF" fill-opacity=".5"');
    s += quad(x, F, [[21, -hv, 29], [34.6, -hv, 29], [39.4, -hv, 20], [21, -hv, 20]], GL, 1.6) + faceU(x, F, -hv, 32, ST('M19.4,15.6 H40', '#FFFFFF', 2.4) + ST('M22,18.4 h3', '#A9574C', 1));
    s += faceV(x, F, 42.6, 20, PRO.rr(-6, 4, 12, 5, '#E6EBF2', 1.2, .7) + ST('M-4,6.6 h8', '#8F9CB4', .9) + '<circle cx="-9.6" cy="6.4" r="2.1" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/><circle cx="9.6" cy="6.4" r="2.1" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/>') + PRO.box(x, F, 41.6, 44.4, -hv, hv, 5.4, 9.4, STEEL, { R: 1.2, f: 0 });
    [-25, 0, 29].forEach(function (u) { var k = Q(x, F, u, -hv, 6.6); s += PRO.wheel(k[0], k[1], 6.6, { arch: true }); });
    var l = Q(x, F, 27, 0, 32); if (o.lamp) s += '<circle cx="' + n(l[0]) + '" cy="' + n(l[1] - 4) + '" r="14" fill="#8BB2F2" opacity=".35" filter="url(#ido-blur-sm)"/>'; s += PRO.cyl(x, F, 27, 0, 3.6, 32, 38, o.lamp ? { t: '#C4DAFB', l: '#8BB2F2', r: '#577FCD' } : { t: '#D5DEEA', l: '#A9BAD2', r: '#7F93B2' });
    if (o.ladder !== false) {
      // the ladder lies on two supports
      s += PRO.box(x, F, -33, -30, -6, 6, 35, 38, GREY, { R: .8, f: 0 }) + PRO.box(x, F, 8, 11, -6, 6, 35, 38, GREY, { R: .8, f: 0 });
      a = [[-37, 5, 40, 24, 5, 40]]; for (i = 0; i < 9; i++) a.push([-33 + i * 6.8, -5, 40, -33 + i * 6.8, 5, 40]); a.push([-37, -5, 40, 24, -5, 40]);
      s += PRO.rod(PRO.seg(x, F, a), 1.9, '#E6EBF2');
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
    o = o || {}; var x = o.x, y = o.y, F = y + 52, hu = 32, s = '', g = '', i, m = o.coats == null ? 3 : o.coats, NV = '#5A6D96', ln = '#3F5078';
    if (o.highlight) s += ring(x, F, hu + 8, 18);
    s += prism(x, F - 4, hu, 8, 4, 'slab') + prism(x, y, hu, 2.5, 48, WOOD, { shadow: false });
    g = PRO.rr(-28.4, 8.4, 56.4, 3.4, '#C7A87E', 1.2, .6);
    var helmet = function (a, z) { return '<path d="M' + n(a - 6.4) + ',' + z + ' q0,-8.6 6.4,-8.6 q6.4,0 6.4,8.6 z" fill="#F4D184" stroke="#B08A42" stroke-width=".8" stroke-linejoin="round"/>' + PRO.rr(a - 8, z - 1.2, 16, 2.4, '#EBC067', 1.2, .7) + PRO.rr(a - 1.8, z - 6, 3.6, 3.6, '#E08D82', 1, .6) + ST('M' + n(a - 4) + ',' + n(z - 3.4) + ' q.6,-2.4 2,-3.4', '#fff', .9, .8); };
    for (i = 0; i < 3; i++) {
      var a = -18.6 + i * 18.6;
      g += '<circle cx="' + n(a) + '" cy="10" r="1.4" fill="#EEF2F7" stroke="#7D8CA8" stroke-width=".6"/>';
      if (i < m) g += '<rect x="' + n(a - 7) + '" y="17" width="14.6" height="26" rx="4" fill="#1B2B4D" fill-opacity=".16" filter="url(#hang)"/><path d="M' + n(a - 3) + ',14.6 Q' + n(a) + ',16.6 ' + n(a + 3) + ',14.6 Q' + n(a + 6) + ',15.4 ' + n(a + 6.8) + ',18.4 L' + n(a + 8.2) + ',33 Q' + n(a + 8.2) + ',34.6 ' + n(a + 6.4) + ',34.6 V40.4 Q' + n(a + 6.4) + ',42 ' + n(a + 4.8) + ',42 H' + n(a - 4.8) + ' Q' + n(a - 6.4) + ',42 ' + n(a - 6.4) + ',40.4 V34.6 Q' + n(a - 8.2) + ',34.6 ' + n(a - 8.2) + ',33 L' + n(a - 6.8) + ',18.4 Q' + n(a - 6) + ',15.4 ' + n(a - 3) + ',14.6 Z" fill="' + NV + '" stroke="' + ln + '" stroke-width=".8" stroke-linejoin="round"/>' + ST('M' + n(a - 5.4) + ',22 L' + n(a - 5.8) + ',34 M' + n(a + 5.4) + ',22 L' + n(a + 5.8) + ',34 M' + n(a) + ',18 V41', ln, .7) + ST('M' + n(a - 5.6) + ',30 H' + n(a + 5.6) + ' M' + n(a - 5.6) + ',37.6 H' + n(a + 5.6), '#F4D184', 1.8) + helmet(a, 11.4);
    }
    s += faceU(x, F, -2.5, 52, g);
    if (m < 3) {
      // the box for the rest: open on top
      var B = { t: '#EAD9C0', l: '#D3B68F', r: '#B3936A' }; s += PRO.shade(x, F, -11, 19, -25, -7, 0, .26) + PRO.box(x, F, -11, 19, -25, -7, 0, 12, B, { R: 2.4, f: 0 }) + PRO.plate(x, F, -9.4, 17.4, -23.4, -8.6, 12, '#8A725A', { R: 1.6, e: .8 });
      for (i = 0; i < 3 - m; i++) { var q = Q(x, F, -4 + i * 8, -16, 12); s += at(q[0], q[1] + 2.4, helmet(0, 0), .95); }
    }
    return wrapG('ido-coathooks', s, o);
  }
  G.coatHooks = function (x, y) { return { x: x, y: y, a: 42, t: 52, hu: 32, hv: 10 }; };
  // end CoatHooks

  // begin FireHouse
  // FireHouse: the small house of House, with a fire in it. In this course: the user who waits for the first answer.
  // o: fire (default true), highlight, enter, dim. (x, y) is as in House; floor at y + 34. Outline G.fireHouse(x, y).
  function FireHouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 22, hv = 17, H = 26, s = '', gl = o.fire === false ? '#BFD3EA' : '#F6D08A', p;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += PRO.shadow(x, F, -hu - 1, hu + 1, -hv - 1, hv + 1) + PRO.box(x, F, -hu - 2, hu + 2, -hv - 2, hv + 2, 0, 2.4, SLAB, { R: 4, f: .6 }) + PRO.box(x, F, -hu, hu, -hv, hv, 2, H, { t: '#F6EFE3', l: '#F5ECDD', r: '#DDCFB9' }, { R: 2.6, f: 0 });
    s += faceU(x, F, -hv, H, PRO.glass(-18, 7, 11, 11, gl) + PRO.glass(7, 7, 11, 11, gl) + PRO.door(-5, 7, 10, 23.8, '#8DA98A', { k: 2 }) + '<circle cx="3" cy="16" r=".9" fill="#F8E2AE"/>') + faceV(x, F, hu, H, PRO.glass(-6, 7, 12, 11, gl));
    s += PRO.box(x, F, 8, 14, 5, 10, H + 6, H + 23, { t: '#D9B49E', l: '#C89A82', r: '#A97C66' }, { R: 1, f: 0 });
    if (o.fire !== false) { p = Q(x, F, -9, 7, H + 9); s += flame(p[0], p[1], .8); }
    s += PRO.roof(x, F, hu, hv, H, 15, { top: '#DDA092', side: '#B9705F' }, '#DDCFB9', { e: 4, rows: 5 });
    if (o.fire !== false) { p = Q(x, F, 11, 7.6, H + 24); s += smoke(p[0], p[1], .7); p = Q(x, F, 3, -7, H + 12); s += flame(p[0], p[1], 1.05); p = Q(x, F, -12.4, -hv, H - 16); s += flame(p[0], p[1], .62); p = Q(x, F, hu, 1, H - 16); s += flame(p[0], p[1], .62); }
    return wrapG('ido-firehouse', s, o);
  }
  G.fireHouse = function (x, y) { return { x: x, y: y + 6, a: 40, t: 28, hu: 22, hv: 17 }; };
  // end FireHouse

  // begin StreetMap
  // StreetMap: a street plan on a stand, with a river and one bridge. In this course: the code in a JAR file.
  // o: closed (true: a red cross on the bridge), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 46. Outline G.streetMap(x, y).
  function StreetMap(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, s = '', g, id = PRO.newId();
    if (o.highlight) s += ring(x, y + 46, hu + 7, 16);
    s += prism(x, y + 42, hu - 5, 8, 4, 'slab') + prism(x, y, hu, 2.5, 42, WOOD, { shadow: false });
    var rd = 'M-11,0 V42 M9.6,0 V42 M-26,12.4 H26 M-26,33 H26';
    g = '<defs><clipPath id="' + id + '"><rect x="-23.6" y="3.4" width="47" height="35" rx="2"/></clipPath></defs><g clip-path="url(#' + id + ')"><rect x="-24" y="3" width="48" height="36" fill="#E6F0DA"/><path d="M-26,23 q13,-6 25,-1 t27,-4 v7.4 q-13,5 -26,1.6 t-26,3.4 z" fill="#A9D0EA"/>' + ST(rd, '#C9BFAE', 5) + ST(rd, '#FFFFFF', 3.8) + ST(rd, '#D9CDB6', .7) + '</g>';
    // houses with a little roof line, trees, the rail of the bridge
    [[-20.6, 5.4], [-6, 5.4], [.6, 5.4], [14, 5.4], [-6.6, 15.6], [14, 15.4], [-20.6, 15.6]].forEach(function (q, i) { g += PRO.rr(q[0], q[1], 5.4, 4.6, ['#E3A08F', '#F1D592', '#9FB9DA'][i % 3], 1.1, .6); });
    [[1.4, 16.8], [17.6, 28.6], [-17.6, 34.8], [2, 36.4]].forEach(function (q) { g += '<circle cx="' + q[0] + '" cy="' + q[1] + '" r="1.9" fill="#9CC08C" stroke="#7FA571" stroke-width=".5"/>'; });
    g += ST('M7,18.4 V28.4 M12.2,18 V28', '#8F9CB4', 1.1) + '<rect x="-23.6" y="3.4" width="47" height="35" rx="2" fill="none" stroke="#A58A66" stroke-width=".8"/>';
    if (o.closed) g += ST('M5,18.4 l9.4,9.4 M14.4,18.4 l-9.4,9.4', '#A3453C', 4.2) + ST('M5,18.4 l9.4,9.4 M14.4,18.4 l-9.4,9.4', '#E07A6E', 2.9);
    return wrapG('ido-streetmap', s + '<g transform="' + onLeft(x, y, 2.5) + '">' + g + '</g>', o);
  }
  G.streetMap = function (x, y) { return { x: x, y: y, a: 30, t: 46, hu: 27, hv: 8 }; };
  // end StreetMap

  // begin ShopVan
  // ShopVan: a van with an open side: a counter, a seller and goods. In this course: a native image, which has only what the build put into it.
  // o: goods (0 to 4), open (default true: the side is open), seller (default true), shirt, skin, hair, highlight, enter, dim.
  // It stands along U. (x, y) is the roof centre; floor at y + 44. Outline G.shopVan(x, y).
  function ShopVan(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', hv = 15, B = { t: '#D3EBDD', l: '#A5D0B7', r: '#7DB095' }, m = o.goods == null ? 4 : o.goods, i, k, GL = '#C5DDF0', V = -hv - 3;
    if (o.highlight) s += ring(x, F, 43, hv + 10);
    s += PRO.shadow(x, F, -36, 40, -hv, hv) + PRO.box(x, F, -35, 38, -hv + 1, hv - 1, 3.4, 8, { t: '#66758F', l: '#66758F', r: '#55637F' }, { R: 2, f: 0 });
    // the cab, then the high body in front of its rear wall
    s += PRO.box(x, F, -36, 20, -hv, hv, 6, 44, B, { R: 4, f: 1 });
    s += PRO.run(x, F, 'v', [[20.4, 6, 1], [20.4, 33, 2], [27, 33, 4], [34, 20, 4], [40, 17, 3], [40, 6, 2]], -hv, hv, { t: B.t, m: B.l, d: B.r }, 3);
    s += quad(x, F, [[28.8, -hv + 3.4, 31], [28.8, hv - 3.4, 31], [33.6, hv - 3.4, 21.6], [33.6, -hv + 3.4, 21.6]], GL, 1.8) + quad(x, F, [[22.6, -hv, 30], [26.4, -hv, 30], [31.4, -hv, 20.4], [22.6, -hv, 20.4]], GL, 1.4);
    s += faceV(x, F, 40, 17, PRO.rr(-6, 3, 12, 4.4, '#E6EBF2', 1.2, .7) + '<circle cx="-10.4" cy="5.2" r="2" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/><circle cx="10.4" cy="5.2" r="2" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/>') + PRO.box(x, F, 39, 41.8, -hv, hv, 5.4, 9, STEEL, { R: 1.2, f: 0 });
    s += faceU(x, F, -hv, 44, ST('M-33,32 H17 M22.6,32 H37', '#FFFFFF', 2.2));
    if (o.open !== false) {
      s += faceU(x, F, -hv, 44, PRO.hole(-32, 5, 48, 22, 6, { b: '#B9A78F', s: '#8F7C64', f: '#DCCBB2' }, { R: 1.6 }) + ST('M-24,13.6 H14.6', '#EAD9C0', 1.6));
      if (o.seller !== false) { k = Q(x, F, 9, -hv + 1, 17); s += bust(k[0], k[1], .92, o); }
      // the counter with the goods
      s += PRO.box(x, F, -32.6, 16.6, V, -hv + 1, 15.6, 18, { t: '#F6EAD6', l: '#DCC5A2', r: '#BFA37C' }, { R: 1.2, f: 0 });
      for (i = 0; i < Math.min(4, m); i++) { k = Q(x, F, -27 + i * 8, V + 2, 18); s += at(k[0], k[1], [PRO.rr(-2.6, -9, 5.2, 9.4, '#E3A08F', 1, .7) + PRO.rr(-1.6, -6.6, 3.2, 2.6, '#FFFFFF', .6, 0), '<circle cy="-3.2" r="3.6" fill="#F4D184" stroke="#B08A42" stroke-width=".7"/><circle cx="-1.2" cy="-4.4" r=".9" fill="#fff" fill-opacity=".8"/>', PRO.rr(-2.4, -7, 4.8, 7.4, '#9FC3E0', 1.4, .7) + PRO.rr(-1.7, -8.8, 3.4, 2.4, '#F6F8FB', .7, .6), '<path d="M-2.8,-.4 L-.5,-8 Q0,-9 .5,-8 L2.8,-.4 Q0,1 -2.8,-.4 Z" fill="#B7D9A8" stroke="#7FA571" stroke-width=".7"/>'][i]); }
      s += PRO.awning(x, F, -34, 18, -hv - 12, -hv, 47.6, 43, ['#DC857B', '#FFFFFF'], 7);
    } else s += faceU(x, F, -hv, 44, PRO.rr(-32, 5, 48, 22, '#E3F1E9', 1.8, .9) + ST('M-29,10.4 H13 M-29,16 H13 M-29,21.6 H13', '#9CC3AE', 1));
    [-23, 28].forEach(function (u) { k = Q(x, F, u, -hv, 6.6); s += PRO.wheel(k[0], k[1], 6.6, { arch: true }); });
    return wrapG('ido-shopvan', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.shopVan = function (x, y) { return { x: x, y: y + 7, a: 42, t: 37, hu: 31, hv: 14 }; };
  // end ShopVan

  // begin Factory
  // Factory: a small factory with a saw roof and a chimney. In this course: the build, which makes a finished program.
  // o: run (default true: smoke), highlight, enter, dim. Its front is along U. (x, y) is the top of the walls; floor at y + 34. Outline G.factory(x, y).
  function Factory(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 31, hv = 18, s = '', i, c, WL = { t: '#E8C6B4', l: '#D9A88F', r: '#B98269' }, w = 2 * hu / 3;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += PRO.shadow(x, F, -hu - 1, hu + 1, -hv - 1, hv + 1) + PRO.box(x, F, -hu - 2, hu + 2, -hv - 2, hv + 2, 0, 2.2, SLAB, { R: 4, f: .6 });
    c = Q(x, F, -21, 12, 62); if (o.run !== false) s += smoke(c[0], c[1] + 1, 1);
    s += PRO.cyl(x, F, -21, 12, 4, 20, 62, { t: '#8A725A', l: WL.l, r: WL.r }) + PRO.cyl(x, F, -21, 12, 4.7, 54, 57.4, { t: '#F6F1E8', l: '#F6F1E8', r: '#CFC4B4' });
    s += PRO.box(x, F, -hu, hu, -hv, hv, 2, 35, WL, { R: 2, f: 0 });
    // the saw roof: three slopes, each with a tall window on its high side
    for (i = 0; i < 3; i++) { var a = -hu + i * w, b = a + w; s += PRO.run(x, F, 'v', [[a, 32.6, .4], [a, 35, .8], [b - .6, 47.6, 1.6], [b, 46.6, 1], [b, 32.6, .4]], -hv - .4, hv + .4, { t: '#E6EBF2', m: WL.l, d: '#C3CDDC' }, 1.2) + faceV(x, F, b, 46, PRO.rr(-hv + 2.4, 1.8, 2 * hv - 4.8, 9, '#A9CCE6', 1.4, .8) + ST('M-5.4,2.4 V10.4 M5.4,2.4 V10.4', '#fff', 1.1) + ST('M-12,9 l5,-5.4', '#fff', 1.3, .6)); }
    s += faceU(x, F, -hv, 35, PRO.rr(-27, 9, 25, 24, '#F6F1E8', 1.8, .7) + PRO.rr(-25.2, 10.8, 21.4, 22, '#C3CDDC', 1, .7) + ST('M-23.6,15 h18.2 M-23.6,19.4 h18.2 M-23.6,23.8 h18.2 M-23.6,28.2 h18.2', '#93A2BA', .9) + PRO.glass(4, 11, 9.6, 10, '#F6D08A') + PRO.glass(17, 11, 9.6, 10, '#F6D08A')) + faceV(x, F, hu, 35, PRO.glass(-13, 13, 9.6, 10, '#F6D08A') + PRO.glass(3.4, 13, 9.6, 10, '#F6D08A'));
    return wrapG('ido-factory', '<g transform="translate(' + P([x, F]) + ') scale(0.82) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.factory = function (x, y) { return { x: x, y: y + 4, a: 62, t: 30, hu: 26, hv: 15 }; };
  // end Factory

  // begin Barn
  // Barn: a small red barn with a cow in its door. In this course: the user, who needs one thing from the program.
  // o: lit (true: the lamp in the barn is on), calf (true: a calf stands in front), highlight, enter, dim.
  // Its front is along U. (x, y) is the top of the walls; floor at y + 30. Outline G.barn(x, y).
  function Barn(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, hu = 25, hv = 18, s = '', g, i, bd = '', W = { t: '#E8A79B', l: '#D98A7D', r: '#BC6A5D' }, cl = '#7A6F6A';
    if (o.highlight) s += ring(x, F, hu + 8, hv + 10);
    s += PRO.shadow(x, F, -hu - 1, hu + 1, -hv - 1, hv + 1) + PRO.box(x, F, -hu, hu, -hv, hv, 0, 30, W, { R: 2, f: 0 });
    for (i = -21; i <= 21; i += 5.2) bd += 'M' + n(i) + ',3 V28 ';
    // the front: boards, a white frame, the open door with the cow in it
    g = ST(bd, W.r, .7, .55) + PRO.rr(-14.6, 7.6, 29.2, 23.4, '#FBF8F2', 1.6, .8) + PRO.hole(-12.4, 9.8, 24.8, 20.4, 4, o.lit ? { b: '#F8DC9C', s: '#E3BC6C', f: '#EAD0A0' } : { b: '#8A725A', s: '#6B5A48', f: '#C2A98A' }, { R: 1 });
    if (o.lit) g += ST('M2,10 V12.6', '#8A7A64', .9) + '<circle cx="2" cy="14" r="1.8" fill="#FFF6DC" stroke="#B98F4C" stroke-width=".6"/>';
    s += faceU(x, F, -hv, 30, g);
    bd = ''; for (i = -13; i <= 13; i += 5.2) bd += 'M' + n(i) + ',3 V28 '; s += faceV(x, F, hu, 30, ST(bd, '#96493D', .7, .4));
    g = Q(x, F, 1.4, -hv, .4);
    s += at(g[0], g[1], ST('M-6.4,-14.6 l-3.6,-1 M6.4,-14.6 l3.6,-1', '#D8C9BC', 2.6) + '<path d="M-6.4,0 V-8 Q-6,-11.6 0,-11.6 Q6,-11.6 6.4,-8 V0 Q0,2.4 -6.4,0 Z" fill="#FBF8F4" stroke="' + cl + '" stroke-width=".7"/><path d="M2,-11.4 Q6,-11 6.3,-8 V-4 Q2.4,-5 2,-11.4 Z" fill="#8E817B"/><path d="M-4.6,-15 Q-4.8,-20 0,-20 Q4.8,-20 4.6,-15 L3.8,-9.6 Q0,-6.6 -3.8,-9.6 Z" fill="#FBF8F4" stroke="' + cl + '" stroke-width=".7"/><path d="M-4.5,-15 Q-4.6,-19.8 -.6,-20 Q-.6,-15.4 -4.3,-13.4 Z" fill="#8E817B"/><ellipse cy="-9.8" rx="4" ry="2.7" fill="#F3C6BF" stroke="#B98880" stroke-width=".6"/><circle cx="-1.4" cy="-9.8" r=".6" fill="#9E6B64"/><circle cx="1.4" cy="-9.8" r=".6" fill="#9E6B64"/><circle cx="-2.3" cy="-14.8" r=".9" fill="' + TXT + '"/><circle cx="2.3" cy="-14.8" r=".9" fill="' + TXT + '"/>' + ST('M-2.6,-19.6 q-1.6,-.6 -1.6,-2.4 M2.6,-19.6 q1.6,-.6 1.6,-2.4', '#CDBFA9', 1.3), .84);
    s += PRO.roof(x, F, hu, hv, 30, 17, { top: '#B4BFD0', side: '#7F8DA8' }, W.r, { e: 4.4, rows: 5, gable: faceV(x, F, hu, 36, PRO.rr(-4, 0, 8, 7.4, '#FBF8F2', 1.2, .7) + PRO.rr(-2.7, 1.3, 5.4, 6, o.lit ? '#F8DC9C' : '#6B5A48', .7, 0)) });
    if (o.calf) { var k = Q(x, F, -9, -33); s += PRO.pool(k[0], k[1] + 1, 11, .26) + at(k[0], k[1], [-8, 5].map(function (a) { return ST('M' + a + ',-7 V.6 M' + (a + 3.6) + ',-7 V1.6', '#A98A6A', 2.6) + ST('M' + a + ',-7 V.6 M' + (a + 3.6) + ',-7 V1.6', '#E3C4A0', 1.6); }).join('') + ST('M10,-13 q3.4,1 2.6,6', '#C9A37E', 1.3) + '<path d="M-10,-12 Q-10,-16.4 -5,-16.4 H6 Q10.6,-16.4 10.6,-11.6 Q10.6,-6 6,-5.8 H-5.6 Q-10,-6 -10,-12 Z" fill="#EACDAB" stroke="#A98A6A" stroke-width=".8"/><path d="M0,-16.2 H5 Q7.4,-12 3.4,-10.6 Q-.6,-11 0,-16.2 Z" fill="#FBF3E8"/><path d="M-8.6,-20.8 l3.4,-1.6 q1,1.8 -1.8,3 z" fill="#DDB890" stroke="#A98A6A" stroke-width=".6"/><path d="M-17.6,-14.4 Q-17.8,-21.6 -12,-21.8 Q-7.2,-21.6 -7.6,-16 Q-8.4,-12.4 -12,-12.2 Q-17,-11.6 -17.6,-14.4 Z" fill="#EACDAB" stroke="#A98A6A" stroke-width=".8"/><ellipse cx="-15.6" cy="-14.4" rx="2.8" ry="2.2" fill="#F3C6BF"/><circle cx="-12.4" cy="-17.6" r=".9" fill="' + TXT + '"/>'); }
    return wrapG('ido-barn', '<g transform="translate(' + P([x, F]) + ') scale(0.84) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.barn = function (x, y) { return { x: x, y: y + 5, a: 40, t: 25, hu: 22, hv: 16 }; };
  // end Barn

  // begin OldCamera
  // OldCamera: an old camera on three legs. In this course: the tool that saves a full process, a checkpoint.
  // o: flash (true: the light of the click), highlight, enter, dim. It looks along U. (x, y) is the top of the box; floor at y + 54. Outline G.oldCamera(x, y).
  function OldCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', c, i, LE = { t: '#A9B4C8', l: '#8290AA', r: '#66758F' };
    if (o.highlight) s += ring(x, F, 24, 24);
    s += tripod(x, y + 22, F, '#D3B68F') + PRO.box(x, F, -10, 10, -9, 9, 31, 34, OAKW, { R: 2, f: 0 });
    // the wooden box at the back, the folds, the front board with the lens; its floor is at z 34
    s += PRO.box(x, F, -15, 0, -13, 13, 34, 55, OAKW, { R: 2.4, f: .8 }) + faceU(x, F, -13, 55, PRO.rr(-12.4, 4, 9.4, 12, '#F0E2CB', 1.4, .7) + '<circle cx="-7.8" cy="10" r="1.3" fill="#EBC067" stroke="#A9833F" stroke-width=".5"/>');
    for (i = 0; i < 4; i++) s += PRO.box(x, F, i * 3.2, 3 + i * 3.2, -10.6 + i * .8, 10.6 - i * .8, 36 + i * .4, 52.4 - i * .6, LE, { R: 1.2, f: 0 });
    s += PRO.box(x, F, 13, 17, -9.4, 9.4, 34.6, 51.4, OAKW, { R: 1.6, f: 0 });
    s += faceV(x, F, 20.4, 43, PRO.disc(6, 3.4, { f: '#F0D49A', s: '#C99A4E' }, -1) + '<circle r="4.4" fill="#46536E"/><circle r="3.4" fill="#7FA6CC"/><circle cx="-1.4" cy="-1.4" r="1.2" fill="#fff"/>');
    if (o.flash) { c = Q(x, F, 32, 0, 43); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="12" fill="#FBE3A2" opacity=".5" filter="url(#ido-blur-sm)"/>'; for (i = 0; i < 8; i++) { var t = Math.PI * i / 4 + .2; s += ST('M' + P([c[0] + Math.cos(t) * 7.4, c[1] + Math.sin(t) * 6.6]) + ' L' + P([c[0] + Math.cos(t) * 12.4, c[1] + Math.sin(t) * 11]), '#E3AE4E', 2.4); } s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="4.6" fill="#FFF1C4" stroke="#D9A74A" stroke-width=".8"/>'; }
    return wrapG('ido-oldcamera', s, o);
  }
  G.oldCamera = function (x, y) { return { x: x, y: y, a: 34, t: 54, hu: 14, hv: 12 }; };
  // end OldCamera

  // begin BigPhoto
  // BigPhoto: a large photo of a coffee bar on a stand. In this course: the saved memory of a process; each restore steps into it.
  // o: black (true: the photo failed), n (1 to 3: that many photos behind each other), highlight, enter, dim. Its face is along U. (x, y) is the top edge; floor at y + 48. Outline G.bigPhoto(x, y).
  function BigPhoto(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 25, s = '', m = o.n || 1, i, id;
    if (o.highlight) s += ring(x, y + 48, hu + 7, 12 + m * 5);
    for (i = m - 1; i >= 0; i--) {
      var c = Q(x, y, 0, (i - (m - 1) / 2) * 13), g, F = c[1] + 48;
      s += PRO.shade(c[0], F, -hu + 4, hu - 4, -6, 6, 0, .28) + PRO.box(c[0], F, -hu + 4, hu - 4, -6, 6, 0, 4, SLAB, { R: 2.4, f: .6 }) + PRO.box(c[0], F, -hu, hu, -2, 2, 3.4, 48, { t: '#FFFFFF', l: '#EEF2F7', r: '#B9C5D8' }, { R: 1.4, f: 0 });
      id = PRO.newId(); g = '<defs><clipPath id="' + id + '"><rect x="-20.6" y="4.4" width="41" height="31" rx="1.8"/></clipPath></defs><g clip-path="url(#' + id + ')">';
      if (o.black) g += '<rect x="-21" y="4" width="42" height="32" fill="#55637F"/>' + ST('M-24,30 L6,0 M-12,40 L26,2', '#66758F', 5);
      // a coffee bar: a wall with a shelf, the machine, a clerk behind the counter
      else g += '<rect x="-21" y="4" width="42" height="32" fill="#E3EDF6"/>' + PRO.rr(-17, 11.6, 34, 1.8, '#D3B68F', .6, 0) + [-15, -10.6, 9, 13].map(function (a, k) { return PRO.rr(a, 8, 3, 3.6, ['#E3A08F', '#9FB9DA', '#F1D592', '#B7D0A8'][k], .8, 0); }).join('') + PRO.rr(-16.4, 15.4, 15, 11.6, '#DC857B', 1.6, .6) + PRO.rr(-13.6, 19.4, 9.4, 6, '#66758F', 1, 0) + '<circle cx="-12.6" cy="17.5" r=".8" fill="#fff"/>' + bust(8, 27, .86, { shirt: '#A394B8', skin: '#E3B892', hair: '#5B4032' }) + PRO.rr(-22, 26.4, 44, 11, '#DCC5A2', 0, .6) + '<rect x="-22" y="26.4" width="44" height="2.2" fill="#F3E6D0"/>' + PRO.rr(-1.4, 23, 3.6, 3.6, '#FFFFFF', .8, .5);
      g += '</g><rect x="-20.6" y="4.4" width="41" height="31" rx="1.8" fill="none" stroke="#8F9CB4" stroke-width=".7"/>' + ST('M-8,40 H8', '#B9C3D4', 1.6);
      s += faceU(c[0], F, -2, 48, g);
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
    s += prism(x, y, hu, hv, 34, { top: '#f4f1ec', side: '#cfc5d8' }, { sdy: 4, sw: 1.5 }) + prism(x, y - 5, hu - 4, hv - 4, 5, { top: '#E9A39A', side: '#CB6A5E' }, { shadow: false, sw: 1.3 });
    function crown(a, b, k) {
      var gold = o.paper ? '#f1ead8' : '#F0C663', d = o.paper ? '#d8cdb2' : '#D9AC54', gg = PRO.across([[0, PRO.mix(gold, '#FFFFFF', .12)], [.3, PRO.mix(gold, '#FFFFFF', .5)], [.65, gold], [1, d]]), g = '<defs>' + gg.d + '</defs>';
      g += '<path d="M-12,0 L-14,-15 L-7,-8 L0,-19 L7,-8 L14,-15 L12,0 A12,4.4 0 0 1 -12,0 Z" fill="url(#' + gg.id + ')" stroke="' + PRO.tone(gold) + '" stroke-width="0.93" stroke-linejoin="round"/><path d="M-12,-1 A12,4.4 0 0 0 12,-1 L12,3 A12,4.4 0 0 1 -12,3 Z" fill="' + d + '" stroke="' + PRO.tone(d) + '" stroke-width="0.81" stroke-linejoin="round"/>';
      if (o.stones !== false && !o.paper) g += '<circle cx="-14" cy="-16" r="2.6" fill="#DC7F74" stroke="#A3453C" stroke-width="0.62"/><circle cx="0" cy="-20" r="3" fill="#8FB2DA" stroke="#516B91" stroke-width="0.62"/><circle cx="14" cy="-16" r="2.6" fill="#9CC9A0" stroke="#517C6D" stroke-width="0.62"/>';
      // broken: two halves that lean apart, with a rough edge where it broke, and one stone that fell off
      if (o.broken) { var q = 'fill="url(#' + gg.id + ')"' + PRO.line(gold, .93) + ' stroke-linejoin="round"', w = 'fill="' + d + '"' + PRO.line(d, .8) + ' stroke-linejoin="round"'; g = '<defs>' + gg.d + '</defs><g transform="translate(-6 -1) rotate(-17)"><path d="M-11,0 L-13,-15 L-6,-8 L0,-18 L1.6,-12 L-1,-8 L2,-4 L0,2.6 Q-6.6,2.6 -11,0 Z" ' + q + '/><path d="M-11,-1 Q-6.6,1.6 .6,1.8 L0,5.4 Q-7,5.2 -11,2.8 Z" ' + w + '/><circle cx="-13" cy="-16" r="2.6" fill="#DC7F74" stroke="#A3453C" stroke-width=".62"/></g><g transform="translate(6 -1) rotate(17)"><path d="M11,0 L13,-15 L6,-8 L2.6,-13 L0,-8.4 L3,-4.4 L.6,2.6 Q6.6,2.6 11,0 Z" ' + q + '/><path d="M11,-1 Q6.6,1.6 1,1.8 L.4,5.4 Q7,5.2 11,2.8 Z" ' + w + '/><circle cx="13" cy="-16" r="2.6" fill="#9CC9A0" stroke="#517C6D" stroke-width=".62"/></g><circle cx="1" cy="6.4" r="2.8" fill="#8FB2DA" stroke="#516B91" stroke-width=".62"/>' + ST('M13,-2 Q17,-1 18,2.6', '#A3453C', .8) + '<g transform="translate(18 2.4) rotate(10)"><path d="' + poly([[-3.6, 2.6], [0, -.6], [3.6, 2.6], [3.6, 11.4], [-3.6, 11.4]], 1.2) + '" fill="#DC7F74" stroke="#A3453C" stroke-width=".8" stroke-linejoin="round"/><circle cy="2.8" r=".9" fill="#fff"/>' + ST('M-1.6,6 h3.2 M-1.6,8.6 h3.2', '#fff', 1) + '</g>'; }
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
    o = o || {}; var x = o.x, y = o.y, ov, s;
    ov = robe('#CB6A5E', '#F4F6F9') + '<path d="M-5,-63 Q1.4,-59.4 6.6,-63 Q9.6,-60.6 9.8,-55.4 Q1.4,-50.6 -8.6,-55.4 Q-8.6,-60.6 -5,-63 Z" fill="#F6F8FB" stroke="#8F9CB4" stroke-width=".8" stroke-linejoin="round"/>' + [[-4.6, -57], [0, -55.6], [5, -56.4], [-1.8, -59], [4, -59.4]].map(function (q) { return ST('M' + q[0] + ',' + q[1] + ' v1.2', '#5A6884', .9); }).join('');
    s = D.Person({ x: x, y: y, shirt: '#CB6A5E', legs: '#5A6884', skin: o.skin || 'mid', hair: o.hair || '#8d8790', beard: true, face: o.face || 'left', hold: 'none', hat: o.crown ? 'crown' : null, hatS: o.crown === 'small' ? .62 : 0, mood: o.sad ? 'sad' : '', over: ov, highlight: o.highlight });
    return wrapG('ido-kingactor', s, o);
  }
  G.kingActor = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end KingActor

  // begin PuppetStage
  // PuppetStage: a small puppet theatre with a red roof. In this course: the result of a method that the user sees.
  // o: moon (0: none, 1: it is half up, 2: high), sun (true), dragon (true: a green dragon on two strings), open (default true), highlight, enter, dim.
  // (x, y) is the top-face centre of the roof; its face is along U; floor at y + 58. Outline G.puppetStage(x, y).
  function PuppetStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, hu = 32, hv = 11, s = '', g, i, night = o.moon && !o.sun, id = PRO.newId(), a = -23.6, w = 47.2, z0 = 8, h = 30, cu = '#DC857B', cd = '#B9594D', sky = PRO.lin(0, 0, night ? [[0, '#5B6FA3'], [1, '#93A6CF']] : [[0, '#B4D6F0'], [1, '#EAF4FB']], z0, z0 + h);
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu, hu, -hv, hv, 0, 52, { t: '#F0C9B8', l: '#E9B7A2', r: '#C98E78' }, { R: 3, f: 0 }) + PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 1.4, hv + 1.4, 51, 57, REDS, { R: 4, f: 1 });
    // the open place: the sky, two hills, what the play needs, then the curtains and a gold border
    g = '<defs>' + sky.d + '<clipPath id="' + id + '"><rect x="' + a + '" y="' + z0 + '" width="' + w + '" height="' + h + '" rx="2"/></clipPath></defs>' + PRO.rr(a - 2, z0 - 2, w + 4, h + 4, '#F6E7C6', 3, .8) + '<g clip-path="url(#' + id + ')"><rect x="' + a + '" y="' + z0 + '" width="' + w + '" height="' + h + '" fill="url(#' + sky.id + ')"/>';
    if (night) g += [[-13, 17], [-3, 14], [4, 21], [-8, 23]].map(function (q) { return '<circle cx="' + q[0] + '" cy="' + q[1] + '" r=".8" fill="#fff"/>'; }).join('');
    if (o.sun) g += '<circle cx="-9" cy="20" r="5" fill="#F6D27C" stroke="#D9A74A" stroke-width=".7"/>';
    if (o.moon) g += '<path transform="translate(9 ' + (o.moon === 1 ? 26 : 19.6) + ') scale(.8)" d="M1,-8 A8.4,8.4 0 1 0 7.6,4.6 A7.6,7.6 0 0 1 1,-8 Z" fill="#FFF4CC" stroke="#C9B577" stroke-width=".8" stroke-linejoin="round"/>';
    g += '<path d="M-26,34 Q-14,25 -2,32 T26,30 V40 H-26 Z" fill="#9DC59A"/><path d="M-26,36.6 Q-10,31 6,35.4 T26,34.6 V40 H-26 Z" fill="#B7D9A8"/>';
    if (o.dragon) g += '<g transform="translate(-1 25)">' + ST('M-6.6,1 V-18 M5,1 V-18', '#7D8CA8', .7) + '<path d="M-13.6,2.6 Q-13.6,-1.6 -9.4,-1.8 Q-6,-2 -5,1 L-2,2.6 Q1,-1.6 5,1 Q8.6,3.4 12.6,-2.4 Q14,5 7.6,7.6 Q0,9.6 -4,7.4 L-6.4,5 Q-10,6.6 -12.6,5.2 Q-13.6,4.4 -13.6,2.6 Z" fill="#8CC29A" stroke="#4E8A66" stroke-width=".9" stroke-linejoin="round"/><path d="M-1.6,2.2 l1.6,-3 1.6,1.8 1.6,-2.2 1.4,2.4" fill="#F1D592" stroke="#B08A42" stroke-width=".5" stroke-linejoin="round"/><circle cx="-9.4" cy="1" r=".9" fill="' + TXT + '"/></g>';
    if (o.open === false) { g += '<rect x="' + a + '" y="' + z0 + '" width="' + w + '" height="' + h + '" fill="' + cu + '"/>'; for (i = 0; i < 8; i++) g += ST('M' + n(a + 4 + i * 5.8) + ',14 V38', cd, i === 3 ? 1.4 : .9, .7); }
    else [1, -1].forEach(function (q) { g += '<g transform="scale(' + q + ' 1)"><path d="M-24,6 H-12.6 Q-13,20 -19.4,26 Q-17.6,32 -17.6,40 H-24 Z" fill="' + cu + '" stroke="' + cd + '" stroke-width=".8"/>' + ST('M-16.4,10 Q-17,20 -21.4,25.6 M-20.4,10 Q-20.6,18 -22.6,23 M-20.6,29 V38', cd, .7, .6) + ST('M-24,26.6 L-19,26', '#F1D592', 1.5) + '</g>'; });
    var sc = 'M' + a + ',' + (z0 - 1) + ' H' + n(a + w) + ' V' + (z0 + 3); for (i = 0; i < 8; i++) sc += ' q' + n(-w / 16) + ',4.6 ' + n(-w / 8) + ',0'; g += '<path d="' + sc + ' Z" fill="#F1D592" stroke="#B98F4C" stroke-width=".7" stroke-linejoin="round"/></g><rect x="' + a + '" y="' + z0 + '" width="' + w + '" height="' + h + '" rx="2" fill="none" stroke="#B98F4C" stroke-width=".7"/>' + PRO.star(0, 46, 2.7, '#F1D592') + ST('M-20,46 H-6 M6,46 H20', '#C98E78', 1.2);
    s += faceU(x, F, -hv, 52, g);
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
    s += counter(x, F, 31, 16, 26, OAKW);
    s += '<g transform="' + onLeft(x, y, 14.6) + '">'; [-19, 0, 19].forEach(function (u) { s += PRO.rr(u - 7, 7, 14, 13, '#FFFFFF', 1.8, .7) + '<path d="M' + (u - 4) + ',11.4 h8 M' + (u - 4) + ',15.4 h5" stroke="#A9B4C8" stroke-width="1.3" stroke-linecap="round"/>'; }); s += '</g>';
    for (i = 0; i < m; i++) { c = Q(x, y - 4 - i * 5, 2, -1); s += prism(c[0], c[1], 10, 8, 4, i % 2 ? { top: '#fff', side: '#d8dde6' } : { top: '#F5DDA2', side: '#D9B565' }, { shadow: false, sw: 1.2 }); }
    return wrapG('ido-cuedesk', s, o);
  }
  G.cueDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end CueDesk

  // begin PuppetMan
  // PuppetMan: a person with a puppet on strings in front. In this course: the method that a call reaches.
  // o: puppet ('dragon' | 'moon' | none), shirt, skin, hair, glasses, face, sad, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.puppetMan(x, y).
  function PuppetMan(o) {
    o = o || {}; var x = o.x, y = o.y, t, pu = '', c = '#C9A06E';
    // the wooden cross in the far hand, and the puppet on its strings
    if (o.puppet) pu = ST(o.puppet === 'moon' ? 'M11.6,-50.6 L20.4,-32.6 M28.6,-54 L22.4,-31.6' : 'M9.6,-50.4 V-31 M28.6,-54 V-31', '#7D8CA8', .8);
    if (o.puppet === 'moon') pu += '<g transform="translate(19 -20) scale(1.5)"><path d="M1.6,-8 A8.2,8.2 0 1 0 8,4 A7.6,7.6 0 0 1 1.6,-8 Z" fill="#FBE8AE" stroke="#C39A45" stroke-width=".7" stroke-linejoin="round"/></g>';
    if (o.puppet === 'dragon') pu += '<g transform="translate(20 -30) scale(-1.2 1.2)"><path d="M-13.6,2.6 Q-13.6,-1.6 -9.4,-1.8 Q-6,-2 -5,1 L-2,2.6 Q1,-1.6 5,1 Q8.6,3.4 12.6,-2.4 Q14,5 7.6,7.6 Q0,9.6 -4,7.4 L-6.4,5 Q-10,6.6 -12.6,5.2 Q-13.6,4.4 -13.6,2.6 Z" fill="#8CC29A" stroke="#4E8A66" stroke-width=".8" stroke-linejoin="round"/><path d="M-1.6,2.2 l1.6,-3 1.6,1.8 1.6,-2.2 1.4,2.4" fill="#F1D592" stroke="#B08A42" stroke-width=".5" stroke-linejoin="round"/>' + ST('M-1,8.4 v3 M4.6,8 v3', '#4E8A66', 1.8) + '<circle cx="-9.4" cy="1" r=".9" fill="' + TXT + '"/></g>';
    t = pu + PRO.rod('M12,-56 L25.6,-49', 2, c) + PRO.rod('M8.6,-50.4 L29.4,-54.6', 2, c);
    return wrapG('ido-puppetman', D.Person({ x: x, y: y, shirt: o.shirt || 'green', skin: o.skin || 'deep', hair: o.hair, glasses: o.glasses, face: o.face || 'left', hold: 'none', pose: 'carry', thing: t, highlight: o.highlight }), o);
  }
  G.puppetMan = function (x, y) { return { x: x, y: y, a: 24, t: 41 }; };
  // end PuppetMan

  // begin SoloStage
  // SoloStage: a small round stage with a child in a star dress. In this course: the user who waits for the first run of a line.
  // o: light (true: a lamp on a post lights the child; false: the lamp is off), sad, highlight, enter, dim. (x, y) is the outline top of a Person; floor at y + 46. Outline G.soloStage(x, y).
  function SoloStage(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', lx = x - 25, ly = y - 14, p, bm = PRO.lin(0, 0, [[0, '#FBDD92'], [1, '#FBE9B8']], y - 14, y + 44);
    if (o.highlight) s += ring(x, F - 2, 28, 28);
    s += PRO.pool(x, F, 28, .34) + PRO.cyl(x, F, 0, 0, 21.6, 0, 7, OAKW) + '<ellipse cx="' + n(x) + '" cy="' + n(F - 7) + '" rx="27" ry="13.4" fill="' + (o.light ? '#FFF0C4' : '#F3E6D0') + '" stroke="#C9AE86" stroke-width=".7"/>';
    s += PRO.pool(lx, F - 8, 4, .2) + PRO.rod('M' + P([lx, F - 8]) + ' V' + n(ly), 2, '#A9B4C8');
    s += D.Person({ x: x + 4, y: F - 7 - 40 + 1.4, shirt: '#B7A6D2', legs: '#F1E9F5', skin: 'mid', hair: '#3A2F2B', bun: true, face: 'left', hold: 'none', over: skirt('#B7A6D2', -22) + PRO.star(1.4, -49, 5, '#F1D592') });
    if (o.light) s += '<defs>' + bm.d + '</defs><path d="M' + P([lx + 6, ly]) + ' L' + P([x + 26, F - 12]) + ' Q' + P([x + 14, F + 2]) + ' ' + P([x - 12, F + 1]) + ' Z" fill="url(#' + bm.id + ')" opacity=".42" filter="url(#sun)"/>';
    s += at(lx, ly - 2, '<g transform="rotate(40)">' + PRO.rr(-7, -5.4, 14, 10.8, '#8290AA', 3.2, 1) + ST('M-4.6,-2.6 H3', '#C3CDDC', 1.4) + PRO.rr(6, -6.6, 4, 13.2, o.light ? '#FBDD92' : '#DDE4EE', 1.6, .9) + '</g><circle r="1.8" fill="#DDE4EE" stroke="#5A6884" stroke-width=".7"/>');
    return wrapG('ido-solostage', s, o);
  }
  G.soloStage = function (x, y) { return { x: x, y: y, a: 50, t: 46, hu: 22, hv: 22 }; };
  // end SoloStage

  // begin LightDesk
  // LightDesk: a person behind a desk with sliders for the stage light. In this course: the thread that runs a line with invokedynamic.
  // o: slips (0 to 5 paper slips on the desk, one object each), on (0 to 5 lamps are lit), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.lightDesk(x, y).
  function LightDesk(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, g = '', a, b, k, t;
    if (o.highlight) s += ring(x, F, 40, 24);
    c = Q(x, y, 4, 28); s += D.Person({ x: c[0], y: c[1] - 13, shirt: o.shirt || 'blue', skin: o.skin || 'light', hair: o.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += PRO.shade(x, F, -33, 33, -17, 17, 0, .3) + PRO.box(x, F, -33, 33, -17, 17, 0, 26, { t: '#DDE4EE', l: '#B4BFD0', r: '#8F9CB4' }, { R: 4, f: 1 });
    s += PRO.plate(x, F, -29, 29, -13, 13, 26, '#6F7E99', { R: 3, e: 1 });
    // five sliders: a slot, its marks, a yellow knob
    for (i = 0; i < 5; i++) { var u = -22 + i * 11; a = Q(x, y, u, -9); b = Q(x, y, u, 9); t = [.3, .7, .45, .8, .55][i]; k = -9 + 18 * t; s += ST('M' + P(a) + ' L' + P(b), '#46536E', 2.2) + ST(PRO.seg(x, F, [[u + 3, -6, 26, u + 4.6, -6, 26], [u + 3, 0, 26, u + 4.6, 0, 26], [u + 3, 6, 26, u + 4.6, 6, 26]]), '#A9B6CA', .8) + PRO.box(x, F, u - 2.8, u + 2.8, k - 2, k + 2, 26, 29.4, GOLDS, { R: 1, f: 0 }); }
    for (i = 0; i < 5; i++) g += '<circle cx="' + (-22 + i * 11) + '" cy="13" r="3.4" fill="' + (i < (o.on || 0) ? '#FBD98A' : '#DDE4EE') + '" stroke="#66758F" stroke-width=".8"/><circle cx="' + (-23.1 + i * 11) + '" cy="11.9" r="1" fill="#fff" fill-opacity=".9"/>';
    s += faceU(x, F, -17, 26, PRO.rr(-28.4, 7.6, 56.8, 10.8, '#93A2BA', 3, .7) + g);
    for (i = 0; i < (o.slips || 0); i++) { a = [-20, 10, -6, 20, 2][i]; b = [4, -6, -6, 6, 6][i]; s += PRO.box(x, F, a - 6, a + 6, b - 5, b + 5, 27 + i * 1.5, 28.4 + i * 1.5, { t: '#FFFFFF', l: '#DDE4EE', r: '#C3CDDC' }, { R: 1, f: 0 }); }
    return wrapG('ido-lightdesk', s, o);
  }
  G.lightDesk = function (x, y) { return { x: x, y: y, a: 47, t: 26, hu: 34, hv: 18 }; };
  // end LightDesk

  // begin FilmCamera
  // FilmCamera: a film camera with two reels on three legs. In this course: the code that calls an interface.
  // o: on (true: a red lamp, it records), highlight, enter, dim. (x, y) is the top of the box; floor at y + 46. Outline G.filmCamera(x, y).
  function FilmCamera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', c, i, B = { t: '#B4BFD0', l: '#8E9BB4', r: '#6F7E99' };
    if (o.highlight) s += ring(x, F, 24, 24);
    s += tripod(x, y + 18, F, '#B4BFD0') + PRO.box(x, F, -7, 7, -5, 5, 25, 28, GREY, { R: 1.4, f: 0 });
    s += PRO.box(x, F, -16, 16, -8, 8, 28, 46, B, { R: 3, f: .8 });
    // the two reels stand on the box
    [[-8.4, 9], [8.4, 7.8]].forEach(function (q) { var g = PRO.disc(q[1], 3, { f: '#D3DBE6', s: '#7F8DA8' }); for (i = 0; i < 5; i++) { var t = i * 1.2566 - .5; g += '<circle cx="' + n(Math.cos(t) * q[1] * .6) + '" cy="' + n(Math.sin(t) * q[1] * .6) + '" r="' + n(q[1] * .2) + '" fill="#7F8DA8"/>'; } s += '<g transform="' + PRO.onU(x, F, -1.4, 45.4 + q[1]) + ' translate(' + q[0] + ' 0)">' + g + '<circle r="1.5" fill="#5A6884"/></g>'; });
    s += faceU(x, F, -8, 46, PRO.rr(-12, 4, 11, 9.6, '#A9B6CA', 1.6, .7) + ST('M3,6.6 h8 M3,9.8 h5', '#66758F', 1.1) + (o.on ? '<circle cx="11.4" cy="14.2" r="3.6" fill="#E9A39A" fill-opacity=".6"/><circle cx="11.4" cy="14.2" r="2" fill="#D9594C"/>' : ''));
    // the lens: a tube and a wide ring with the glass
    s += faceV(x, F, 21, 37, PRO.disc(4.6, 5, { f: '#6F7E99', s: '#5A6884' }, -1)) + faceV(x, F, 24, 37, PRO.disc(6.2, 3, { f: '#7F8DA8', s: '#5A6884' }, -1) + '<circle r="4.6" fill="#3F4D6B"/><circle r="3.2" fill="#7FA6CC"/><circle cx="-1.4" cy="-1.4" r="1.2" fill="#fff"/>');
    return wrapG('ido-filmcamera', s, o);
  }
  G.filmCamera = function (x, y) { return { x: x, y: y, a: 52, t: 46, hu: 15, hv: 14 }; };
  // end FilmCamera

  // begin MovieStar
  // MovieStar: an actor with a gold scarf and dark glasses. In this course: the target, or with a notebook the proxy in front of it.
  // o: note (true: holds a notebook), sad, skin, hair, face, highlight, enter, dim. (x, y) is as in Person; floor at y + 40. Outline G.movieStar(x, y).
  function MovieStar(o) {
    o = o || {}; var x = o.x, y = o.y, book = '<rect x="13.4" y="-62" width="13" height="16.4" rx="1.8" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".9"/>' + ST('M16.4,-57.6 h7.4 M16.4,-54.2 h7.4 M16.4,-50.8 h4.4', '#7FA6CC', 1.2) + ST('M13.6,-59.4 h-1.6 M13.6,-55 h-1.6 M13.6,-50.6 h-1.6', '#8F9CB4', 1);
    var s = D.Person({ x: x, y: y, shirt: 'purple', skin: o.skin || 'mid', hair: o.hair || '#C28F4E', face: o.face || 'left', hold: 'none', scarf: '#E9BC5E', glasses: 'sun', thing: o.note ? book : null, highlight: o.highlight });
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
    s += MovieStar({ x: c[0], y: c[1] - 14, note: true });
    s += PRO.shade(x, F, -31, 31, -14, 14, 0, .3) + PRO.box(x, F, -29.6, 29.6, -12.6, 12.6, 0, 22, REDS, { R: 3.4, f: 0 }) + PRO.box(x, F, -31, 31, -14, 14, 22, 26, { t: '#FFFFFF', l: '#E6EBF2', r: '#C3CDDC' }, { R: 4, f: .8 });
    s += faceU(x, F, -12.6, 22, PRO.rr(-22, 3.6, 44, 14, '#FFFFFF', 2.4, .9) + '<text x="0" y="14.4" text-anchor="middle" font-size="11.5" font-weight="700" fill="' + TXT + '">gate</text>');
    return wrapG('ido-stardesk', s, o);
  }
  G.starDesk = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 15 }; };
  // end StarDesk

  // begin LionSuit
  // LionSuit: a lion costume on a small float. In this course: a generated proxy, a subclass that adds work around a method.
  // o: roar (true: sound arcs at its mouth), pocket ('empty': an open pocket with nothing in it | 'shut': a seam), sad, highlight, enter, dim.
  // (x, y) is the top-face centre of the float; floor at y + 14. Outline G.lionSuit(x, y).
  function LionSuit(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 14, s = '', i, L = '#B98A4E', DK = '#9A6A45', g = PRO.rg(-4, -22, 24, [[0, '#F8E0B0'], [.6, '#EBC586'], [1, '#D3A562']]), h = PRO.rg(-4, -46, 17, [[0, '#FBE8C2'], [.6, '#F0CD90'], [1, '#DDB16E']]), m = '', b = '';
    if (o.highlight) s += ring(x, F, 32, 26);
    // the float with a border of flags
    s += PRO.shade(x, F, -26, 26, -20, 20, 0, .3) + PRO.box(x, F, -26, 26, -20, 20, 0, 14, GREENS, { R: 4, f: 1 });
    for (i = 0; i < 5; i++) m += '<path d="M' + n(-19 + i * 7.6) + ',4.4 h6 l-3,5.4 Z" fill="' + ['#FBE3A2', '#FFFFFF', '#EFA79E'][i % 3] + '" stroke="#7FA571" stroke-width=".5" stroke-linejoin="round"/>';
    s += faceU(x, F, -20, 14, ST('M-20,4.2 H20', '#7FA571', .9) + m); m = ''; for (i = 0; i < 4; i++) m += '<path d="M' + n(-14 + i * 7.4) + ',4.4 h6 l-3,5.4 Z" fill="' + ['#FBE3A2', '#FFFFFF', '#EFA79E'][i % 3] + '" stroke="#6C8F60" stroke-width=".5" stroke-linejoin="round"/>'; s += faceV(x, F, 26, 14, ST('M-15,4.2 H15', '#6C8F60', .9) + m);
    // the suit: the tail, the feet, the body, the arms, the mane, the head
    b += PRO.rod('M10,-8 Q22,-6 21,-20', 2.6, '#E9C182') + '<path d="M17.4,-21 Q17,-27.6 21.4,-30 Q25.6,-27 24.4,-20.6 Q21,-18 17.4,-21 Z" fill="#B9835A" stroke="' + DK + '" stroke-width=".8" stroke-linejoin="round"/>';
    b += [[-7, 0], [7, 1.4]].map(function (q) { return '<ellipse cx="' + q[0] + '" cy="' + q[1] + '" rx="7" ry="4.4" fill="#E9C182" stroke="' + L + '" stroke-width=".9"/>' + ST('M' + (q[0] - 3) + ',' + (q[1] + 1.4) + ' v2 M' + q[0] + ',' + (q[1] + 2) + ' v2 M' + (q[0] + 3) + ',' + (q[1] + 1.4) + ' v2', L, .7, .8); }).join('');
    b += '<defs>' + g.d + h.d + '</defs><path d="M-13,-10 Q-13.6,-32 0,-32 Q13.6,-32 13,-10 Q12,-.6 0,-.6 Q-12,-.6 -13,-10 Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width=".9"/><ellipse cx="-1" cy="-13" rx="7.6" ry="9.6" fill="#FBEBCB"/>';
    if (o.pocket) b += '<path d="M-7,-15 H5 V-8.4 Q4.4,-4.6 -1,-4.4 Q-6.4,-4.6 -7,-8.4 Z" fill="' + (o.pocket === 'empty' ? '#8A725A' : '#FFFFFF') + '" stroke="' + L + '" stroke-width=".9" stroke-linejoin="round"/>' + (o.pocket === 'shut' ? ST('M-5.2,-12 l2.2,2.4 2.2,-2.4 2.2,2.4 2,-2.4', '#D0685E', 1.1) : ST('M-7,-15 H5', '#FBEBCB', 1.4));
    b += [-1, 1].map(function (q) { return ST('M' + q * 11.6 + ',-24 Q' + q * 18.4 + ',-20 ' + q * 17 + ',-12', L, 7.6) + ST('M' + q * 11.6 + ',-24 Q' + q * 18.4 + ',-20 ' + q * 17 + ',-12', '#EBC586', 6) + '<circle cx="' + q * 16.8 + '" cy="-11.4" r="3.6" fill="#FBEBCB" stroke="' + L + '" stroke-width=".8"/>'; }).join('');
    var pm = ''; for (i = 0; i <= 13; i++) { var t = Math.PI * 2 * i / 13 - Math.PI / 2, p = [Math.cos(t) * 14.6, -42 + Math.sin(t) * 14.2]; pm += i ? ' A4.4,4.4 0 0 1 ' + P(p) : 'M' + P(p); }
    b += '<path d="' + pm + ' Z" fill="#C08A5F" stroke="' + DK + '" stroke-width=".9" stroke-linejoin="round"/>' + [-1, 1].map(function (q) { return '<circle cx="' + q * 9.4 + '" cy="-51.4" r="3.6" fill="#F0CD90" stroke="' + L + '" stroke-width=".8"/><circle cx="' + q * 9.4 + '" cy="-51.2" r="1.7" fill="#E3A78F"/>'; }).join('') + '<circle cy="-42" r="11" fill="url(#' + h.id + ')" stroke="' + L + '" stroke-width=".9"/>';
    b += '<ellipse cx="-1" cy="-37.4" rx="5.4" ry="4" fill="#FBEFD8"/><circle cx="-5" cy="-44" r="1.4" fill="' + TXT + '"/><circle cx="3" cy="-44" r="1.4" fill="' + TXT + '"/><circle cx="-4.6" cy="-44.5" r=".45" fill="#fff"/><circle cx="3.4" cy="-44.5" r=".45" fill="#fff"/><path d="M-3.2,-40.6 H1.2 Q1.8,-40.4 1.2,-39.6 L-.4,-38 Q-1,-37.6 -1.6,-38 L-3.2,-39.6 Q-3.8,-40.4 -3.2,-40.6 Z" fill="#8A5A48"/>';
    if (o.roar) b += '<path d="M-4,-36.8 Q-1,-38 2,-36.8 Q2,-32.4 -1,-32.2 Q-4,-32.4 -4,-36.8 Z" fill="#A9574C" stroke="#7E3E36" stroke-width=".6"/>' + ST('M-22,-47 q-4.4,7 0,14 M-27.6,-50.4 q-6.6,10.6 0,21', '#DC7F74', 2.2);
    else b += ST(o.sad ? 'M-4,-34.6 q3,-2.6 6,0' : 'M-1,-37.6 v1.2 M-4,-36.4 q1.4,1.8 3,0 q1.6,1.8 3,0', '#8A5A48', .9);
    return wrapG('ido-lionsuit', s + PRO.pool(x, y + 2, 15, .22) + at(x, y - 1, b), o);
  }
  G.lionSuit = function (x, y) { return { x: x, y: y, a: 50, t: 14, hu: 27, hv: 21 }; };
  // end LionSuit

  // begin DrumWagon
  // DrumWagon: a wagon with a large drum. In this course: what goes wrong when the extra work of a proxy is missing.
  // o: stop (true: a red flag, the wagon had to stop), highlight, enter, dim. (x, y) is the top-face centre of the wagon; floor at y + 18. Outline G.drumWagon(x, y).
  function DrumWagon(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 18, s = '', c, i, d = '', t;
    if (o.highlight) s += ring(x, F, 32, 22);
    s += PRO.shadow(x, F, -25, 25, -15, 15) + PRO.box(x, F, -22, 22, -13, 13, 4, 8, { t: '#66758F', l: '#66758F', r: '#55637F' }, { R: 2, f: 0 }) + PRO.box(x, F, -25, 25, -15, 15, 7, 18, OAKW, { R: 3.4, f: 1 }) + faceU(x, F, -15, 18, ST('M-19.6,5 H19.6', '#F3E6D0', 1.6)) + faceV(x, F, 25, 18, ST('M-10,5 H10', '#DCC5A2', 1.6));
    [-14.6, 14.6].forEach(function (u) { c = Q(x, F, u, -15, 6); s += PRO.wheel(c[0], c[1], 6, {}); });
    // the drum: two gold hoops, a white cord, the skin
    s += PRO.shade(x, F, -13, 13, -13, 13, 18, .22) + PRO.cyl(x, F, 0, 0, 13.4, 18, 43, { t: '#FFFDF6', l: REDS.l, r: REDS.r });
    var arc = function (z, w, col) { var cy = F - z; return ST('M' + P([x - 18.6, cy]) + ' A18.8,9.4 0 0 0 ' + P([x + 18.6, cy]), col, w); }, pt = function (a, z) { return [x + 18.8 * Math.sin(a), F - z + 9.4 * Math.cos(a)]; };
    for (i = -4; i <= 4; i++) { t = i * .33; d += (i > -4 ? ' L' : 'M') + P(pt(t, i % 2 ? 21.6 : 39)); }
    s += ST(d, '#FFFFFF', 1.4, .95) + arc(40, 4.2, '#B98F4C') + arc(40, 2.8, '#F1D592') + arc(20.6, 4.2, '#B98F4C') + arc(20.6, 2.8, '#F1D592') + '<ellipse cx="' + n(x) + '" cy="' + n(F - 43) + '" rx="18.8" ry="9.3" fill="#FFFDF6" stroke="#8F9CB4" stroke-width=".9"/><ellipse cx="' + n(x) + '" cy="' + n(F - 42.8) + '" rx="15.4" ry="7.4" fill="none" stroke="#DCD6C8" stroke-width=".9"/>';
    if (o.stop) { c = Q(x, F, 21, -1, 18); s += PRO.rod('M' + P(c) + ' v-40', 1.7, '#B4BFD0') + '<path d="M' + P([c[0] - 1, c[1] - 39.4]) + ' q-7,-2.6 -15,.6 l2.6,5.4 l-2.6,5.4 q8,-3 15,-.4 z" fill="#E07A6E" stroke="#A3453C" stroke-width=".9" stroke-linejoin="round"/>'; }
    return wrapG('ido-drumwagon', s, o);
  }
  G.drumWagon = function (x, y) { return { x: x, y: y, a: 34, t: 18, hu: 26, hv: 16 }; };
  // end DrumWagon

  // begin CandySack
  // CandySack: an open sack of sweets. In this course: the fields of an object, filled in its constructor.
  // o: empty (true: no sweets), highlight, enter, dim. (x, y) is the top of the sack; floor at y + 30. Outline G.candySack(x, y).
  function CandySack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', g = PRO.across([[0, '#DCC5A0'], [.35, '#F3E3C8'], [1, '#C7AA80']]), L = '#A08560', C = ['#E08D82', '#8FB2DA', '#F1CF85', '#9CC9A0', '#BBA9D6', '#EDB48C', '#8FC4C4'];
    if (o.highlight) s += ring(x, F, 22, 22);
    s += PRO.pool(x, F + 1, 18) + '<defs>' + g.d + '</defs><path d="M' + P([x - 13, y + 3]) + ' Q' + P([x - 24, y + 17]) + ' ' + P([x - 20, y + 27]) + ' Q' + P([x - 18.4, y + 32]) + ' ' + P([x - 9, y + 33.6]) + ' Q' + P([x, y + 35.4]) + ' ' + P([x + 9, y + 33.6]) + ' Q' + P([x + 18.4, y + 32]) + ' ' + P([x + 20, y + 27]) + ' Q' + P([x + 24, y + 17]) + ' ' + P([x + 13, y + 3]) + ' Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width=".9" stroke-linejoin="round"/>' + ST('M' + P([x - 9, y + 11]) + ' Q' + P([x - 14, y + 18]) + ' ' + P([x - 13.6, y + 25]) + ' M' + P([x + 9.6, y + 11]) + ' Q' + P([x + 14, y + 17]) + ' ' + P([x + 14.4, y + 23]) + ' M' + P([x + 3, y + 12]) + ' Q' + P([x + 5, y + 16]) + ' ' + P([x + 5, y + 20]), L, .8, .55);
    // the round patch with a heart, the rolled edge, the inside
    s += '<circle cx="' + n(x - 1.6) + '" cy="' + n(y + 23) + '" r="5" fill="#FBF3E4" stroke="' + L + '" stroke-width=".7"/><path d="M' + P([x - 1.6, y + 26]) + ' q-4,-2.8 -2.6,-4.8 q1.4,-1.4 2.6,.4 q1.2,-1.8 2.6,-.4 q1.4,2 -2.6,4.8 Z" fill="#E08D82"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 3) + '" rx="15.6" ry="7" fill="#F6EAD4" stroke="' + L + '" stroke-width=".9"/><ellipse cx="' + n(x) + '" cy="' + n(y + 2.6) + '" rx="12.4" ry="5" fill="#8A725A"/>';
    if (!o.empty) [[-7.6, -1.6, 4], [1, -4.6, 0], [8, -1.4, 2], [-3, -8, 1], [5.6, -7.4, 5], [-5.4, 2, 6], [1.8, 2.8, 3], [8, 2.6, 1]].forEach(function (q) { var f = C[q[2]]; s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="4.1" fill="' + f + '"' + PRO.line(f, .8) + '/>' + ST('M' + P([x + q[0] - 2, y + q[1] - 1.4]) + ' q.6,-1 1.6,-1.2', '#fff', 1.1, .85); });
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
    s += prism(x, y, 18, hv, 40, { top: '#FFF8E6', side: '#7E9CC8' }, { shadow: false, sw: 1.5 });
    g = PRO.rr(-13.6, 4.4, 27.2, 31.2, '#9DB8DD', 2.2, .7) + '<path d="M-9,20 V9 l7,-1.5 V18" fill="none" stroke="#fff" stroke-width="1.44"/><ellipse cx="-10.6" cy="20.4" rx="2.6" ry="2" fill="#fff"/><ellipse cx="-3.6" cy="18.4" rx="2.6" ry="2" fill="#fff"/>';
    if (o.stamp) g += '<circle cx="5" cy="26" r="9.6" fill="' + (o.tone === 'red' ? '#DC7F74' : '#A9D3A4') + '" stroke="' + PRO.tone((o.tone === 'red' ? '#DC7F74' : '#A9D3A4')) + '" stroke-width="0.74"' + NS + '/><text x="5" y="30.6" text-anchor="middle" font-size="13.4" font-weight="700" fill="' + (o.tone === 'red' ? '#fff' : TXT) + '">' + o.stamp + '</text>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-songbook', s, o);
  }
  G.songBook = function (x, y) { return { x: x, y: y, a: 28, t: 54, hu: 24, hv: 14 }; };
  // end SongBook

  // begin ChoirRow
  // ChoirRow: three singers in blue robes on a low step. In this course: the JVM that loads a class and runs it.
  // o: sing (true: open mouths and notes over them), confused (true: question marks over them), highlight, enter, dim. (x, y) is the outline top of the singer in the middle; floor at y + 46. Outline G.choirRow(x, y).
  function ChoirRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', i, c, book = PRO.rr(12.6, -57.4, 15, 9.6, '#D28C80', 1.6, .8) + PRO.rr(13.8, -58.8, 12.6, 8.4, '#FFFFFF', 1.2, .6) + ST('M20,-58.4 V-50.6', '#A9B4C8', .8);
    if (o.highlight) s += ring(x, F, 38, 20);
    s += PRO.shade(x, F, -33, 33, -13, 13, 0, .3) + PRO.box(x, F, -33, 33, -13, 13, 0, 8, { t: '#F3EEE6', l: '#D5CCDD', r: '#B5A9C2' }, { R: 4, f: 1 });
    for (i = 0; i < 3; i++) {
      c = Q(x, F, -22 + i * 22, 1, 8); var px = c[0], f = c[1];
      s += at(px, f, D.Person({ x: 0, y: -40, shirt: '#7E9CC8', legs: '#46536E', skin: ['light', 'deep', 'mid'][i], hair: ['#844E32', '#2B2523', '#8d8790'][i], bun: i !== 1, face: 'left', hold: 'none', pose: 'carry', thing: book, over: robe('#7E9CC8', null, -8) + '<path d="M-5,-62.8 Q1.4,-59 6.6,-62.8 Q9,-60.6 9.2,-55 L9.6,-44 Q1,-40.6 -8.6,-44 L-8.4,-55 Q-8.4,-60.6 -5,-62.8 Z" fill="#F6F8FB" stroke="#8F9CB4" stroke-width=".8" stroke-linejoin="round"/>' }), .8);
      if (o.sing) s += '<g transform="translate(' + P([px - 13, f - 46]) + ')">' + ST('M0,0 V-8.4 L5.4,-10 V-2', '#5A6D96', 1.3) + '<ellipse cx="-1.6" cy=".4" rx="2.3" ry="1.8" fill="#5A6D96"/><ellipse cx="3.8" cy="-1.6" rx="2.3" ry="1.8" fill="#5A6D96"/></g>';
      if (o.confused) s += '<text x="' + n(px + 11) + '" y="' + n(f - 44) + '" font-size="13" font-weight="800" fill="#D0685E" stroke="#fff" stroke-width="2.4" paint-order="stroke" text-anchor="middle">?</text>';
    }
    return wrapG('ido-choirrow', s, o);
  }
  G.choirRow = function (x, y) { return { x: x, y: y, a: 56, t: 46, hu: 34, hv: 14 }; };
  // end ChoirRow

  // begin IceRink
  // IceRink: a small round ice rink with a skater. In this course: a loaded class with objects, in the middle of its work.
  // o: jump (true: she is in the air), fall (true: she sits on the ice), highlight, enter, dim. (x, y) is the outline top of the skater; floor at y + 44. Outline G.iceRink(x, y).
  function IceRink(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', d = o.jump ? 12 : 0, g = PRO.rg(x - 10, F - 6, 44, [[0, '#FFFFFF'], [.6, '#EAF5FC'], [1, '#CBE3F3']]), p, i;
    if (o.highlight) s += ring(x, F + 2, 31, 31);
    // a low white wall round the ice; the ice lies a little lower
    s += PRO.pool(x, F + 6, 36, .34) + PRO.cyl(x, F + 7, 0, 0, 26, 0, 8, { t: '#F6F8FB', l: '#DCE8F2', r: '#A9C3D8' }) + '<ellipse cx="' + n(x) + '" cy="' + n(F - .4) + '" rx="33" ry="15.6" fill="#9DBBD2"/><defs>' + g.d + '</defs><ellipse cx="' + n(x) + '" cy="' + n(F + .6) + '" rx="32.6" ry="14.8" fill="url(#' + g.id + ')"/>';
    s += ST('M' + P([x - 23, F + 4]) + ' q14,8 33,3.4 M' + P([x - 8, F - 8]) + ' q16,-2.4 27,5 M' + P([x - 16, F + 8.6]) + ' q9,4 20,3', '#B4D2E8', 1.2);
    for (i = 0; i < 3; i++) s += PRO.rr(x - 18 + i * 15, F + 13 + (i === 1 ? 1.6 : 0) - .6, 6, 2.6, ['#E9A39A', '#F1CF85', '#9CC9A0'][i], 1, 0);
    p = D.Person({ x: 0, y: -40, shirt: '#DC7F74', legs: '#DC7F74', skin: 'light', hair: '#844E32', bun: true, shorts: true, face: 'left', hold: 'none', pose: o.fall ? 'raise' : 'throw', over: skirt('#E39A90', -26) });
    var blade = PRO.onPerson({ x: 0, y: -40, face: 'left' }, ST('M-6.4,.8 L6,3.2 M1,-2 L13.4,.4', '#7D8CA8', 1.2));
    if (o.fall) s += PRO.pool(x + 4, F + 3, 22, .2) + '<g transform="translate(' + P([x - 20, F + 1]) + ') rotate(76) scale(.86)">' + p.replace(/<ellipse[^>]*filter="url\(#soft2\)"[^>]*>/, '') + blade + '</g>';
    else { if (o.jump) { s += PRO.pool(x, F + 1, 9, .26); p = p.replace(/<ellipse[^>]*filter="url\(#soft2\)"[^>]*>/, ''); } s += '<g transform="translate(' + P([x + 1, F - d]) + ')' + (o.jump ? ' rotate(-9)' : '') + '">' + p + blade + '</g>'; if (o.jump) s += ST('M' + P([x - 9, F - 5]) + ' q8,4 17,0', '#A9C3D8', 1.4); }
    return wrapG('ido-icerink', s, o);
  }
  G.iceRink = function (x, y) { return { x: x, y: y, a: 54, t: 47, hu: 26, hv: 26 }; };
  // end IceRink

  // begin PizzaCook
  // PizzaCook: a cook with a white hat behind a counter. In this course: the JVM that runs a method in the interpreter, in C1 or in C2.
  // o: mode ('card': she reads a recipe card | 'note': a yellow note | 'heart': nothing, only speed lines), pizzas (0 to 3 on the counter), sad, skin, hair, bun, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.pizzaCook(x, y).
  function pizzaAt(a, b, k) { return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><ellipse cx="1" cy="3" rx="11.6" ry="5.2" fill="#1B2B4D" fill-opacity=".16"/><path d="M-11,0 V1.8 A11,5.4 0 0 0 11,1.8 V0 Z" fill="#C99A5E" stroke="#A47A45" stroke-width=".8"/><ellipse rx="11" ry="5.4" fill="#E9BE80" stroke="#A47A45" stroke-width=".8"/><ellipse cy="-.1" rx="8.8" ry="4.1" fill="#F6DC94"/>' + [[-4, -1.2], [2.6, -2.2], [4.6, .8], [-1, 1.8]].map(function (q) { return '<ellipse cx="' + q[0] + '" cy="' + q[1] + '" rx="1.8" ry="1.1" fill="#DC7F74"/>'; }).join('') + [[-1, -1], [1.8, .4], [-5.4, 1]].map(function (q) { return '<ellipse cx="' + q[0] + '" cy="' + q[1] + '" rx=".9" ry=".5" fill="#8DB97C"/>'; }).join('') + '</g>'; }
  function PizzaCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.pizzas == null ? 1 : o.pizzas, h = o.mode === 'card' || o.mode === 'note';
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    if (o.mode === 'heart') s += ST('M' + P([px + 13, py - 6]) + ' h8 M' + P([px + 14, py + 1]) + ' h12 M' + P([px + 13, py + 8]) + ' h8', '#A9B4C8', 2.2);
    s += D.Person({ x: px, y: py, shirt: '#CBD9EA', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun !== false, face: 'left', hold: 'none', hat: 'chef', apron: '#9CC3A0', thing: h ? handCard(o.mode === 'note') : null });
    s += counter(x, F, 31, 16, 26, GREENS) + faceU(x, F, -14.6, 22, PRO.rr(-25, 4, 22.6, 13.4, '#BFD9B2', 1.6, .7) + PRO.rr(2, 4, 22.6, 13.4, '#BFD9B2', 1.6, .7) + ST('M-6,8.4 v3.6 M5.6,8.4 v3.6', '#7FA571', 1.3));
    for (i = 0; i < m; i++) { c = Q(x, y - 2, m === 1 ? 4 : -18 + i * 18, 0); s += pizzaAt(c[0], c[1], .92); }
    return wrapG('ido-pizzacook', s, o);
  }
  G.pizzaCook = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 32, hv: 17 }; };
  // end PizzaCook

  // begin PizzaOven
  // PizzaOven: a round stone oven with a fire in its mouth. In this course: the processor.
  // o: hot (default true: the fire burns), highlight, enter, dim. (x, y) is the top of the dome; floor at y + 46. Outline G.pizzaOven(x, y).
  function PizzaOven(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', g = PRO.rg(x - 9, y + 4, 44, [[0, '#F3CDB2'], [.5, '#E0A98A'], [1, '#BC7F61']]), L = '#94614A', m;
    if (o.highlight) s += ring(x, F, 30, 26);
    s += PRO.shade(x, F, -25, 25, -20, 20, 0, .3) + PRO.box(x, F, -24, 24, -19, 19, 0, 13, { t: '#EFE4D3', l: '#DCC9AE', r: '#BBA283' }, { R: 5, f: 0 }) + PRO.box(x, F, -26, 26, -21, 21, 12.6, 16, SLAB, { R: 6, f: .8 });
    s += PRO.cyl(x, F, 6, 8, 3.4, 40, 50.6, { t: '#8A725A', l: '#D9B49E', r: '#A97C66' });
    s += '<defs>' + g.d + '</defs><path d="M' + P([x - 27, y + 30]) + ' C' + P([x - 28, y - 7]) + ' ' + P([x + 28, y - 7]) + ' ' + P([x + 27, y + 30]) + ' A27,12.4 0 0 1 ' + P([x - 27, y + 30]) + ' Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width="1"/>';
    s += ST('M' + P([x - 6, y + 9.6]) + ' Q' + P([x + 12, y + 10]) + ' ' + P([x + 22.6, y + 13]) + ' M' + P([x + 4, y + 21]) + ' Q' + P([x + 17, y + 22]) + ' ' + P([x + 26, y + 22]) + ' M' + P([x - 12, y + 4.6]) + ' Q' + P([x, y + 7]) + ' ' + P([x + 14, y + 4.4]) + ' M' + P([x + 7, y + 10.4]) + ' v10 M' + P([x + 15, y + 21.6]) + ' v13 M' + P([x + 18, y + 12]) + ' v9.4', L, .8, .45);
    // the mouth: a stone arch, the dark place in it, wood and the fire
    m = '<path d="M-14,24.6 V13 Q-13.4,.6 0,.6 Q13.4,.6 14,13 V24.6 Z" fill="#EFE4D3" stroke="#A58F72" stroke-width=".9" stroke-linejoin="round"/>' + ST('M-13.6,12 l3.8,.8 M-9.4,4.6 l2.8,3 M0,.8 V4.6 M9.4,4.6 l-2.8,3 M13.6,12 l-3.8,.8', '#A58F72', .8) + '<path d="M-9.8,24.6 V14 Q-9.4,4.8 0,4.8 Q9.4,4.8 9.8,14 V24.6 Z" fill="' + (o.hot !== false ? '#8E5F46' : '#7A6654') + '"/><path d="M-9.8,24.6 V14 Q-9.4,4.8 0,4.8 Q-5.6,7 -5.8,16 V20.6 Z" fill="#6B5A48"/><path d="M-9.8,24.6 L-5.8,20.6 H9.8 V24.6 Z" fill="#C2A98A"/>' + ST('M-3.4,22.4 L6.6,21 M-2,20.4 L7,22.8', '#8A6242', 2);
    s += faceU(x, F, -17, 40.6, m);
    if (o.hot !== false) { m = Q(x, F, 2, -17, 18); s += flame(m[0], m[1], .62); }
    return wrapG('ido-pizzaoven', s, o);
  }
  G.pizzaOven = function (x, y) { return { x: x, y: y, a: 30, t: 46, hu: 26, hv: 21 }; };
  // end PizzaOven

  // begin PizzaScooter
  // PizzaScooter: a red scooter with a driver and a white box behind him. In this course: the user who waits for the result.
  // o: boxes (0 to 3 pizza boxes on the rack), sad, skin, highlight, enter, dim. (x, y) is the outline top of the driver; floor at y + 44. Outline G.pizzaScooter(x, y).
  function PizzaScooter(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', i, m = o.boxes == null ? 1 : o.boxes, tyre = { f: '#46536E', s: '#2F3B56' }, a;
    if (o.highlight) s += ring(x, F - 2, 30, 20);
    var wheel = function (u) { return '<g transform="' + PRO.onU(x, F, -2.4, 7) + ' translate(' + u + ' 0)">' + PRO.disc(7, 4, tyre) + '<circle r="4.2" fill="#DDE4EE" stroke="#2F3B56" stroke-width=".6"/><circle r="1.5" fill="#8290AA"/></g>'; };
    s += PRO.shade(x, F, -25, 24, -5, 5, 0, .2) + wheel(-22) + wheel(19);
    // the front with its lamp, the floor, the body under the seat, the seat
    s += PRO.run(x, F, 'v', [[-27, 14.6, 2], [-20.6, 17.4, 3], [-15, 13, 2], [-15, 10, 1], [-20.6, 14, 3]], -3.4, 3.4, { t: REDS.t, m: REDS.l, d: REDS.r }, 1.6);
    s += PRO.rod('M' + P(Q(x, F, -16.4, 0, 14)) + ' L' + P(Q(x, F, -11.4, 0, 35)), 2.4, '#C3CDDC');
    s += PRO.run(x, F, 'v', [[-17.4, 7, 1.4], [-14.4, 27, 2], [-11.6, 27, 2], [-13.4, 10.4, 2], [6, 10.4, 1], [6, 7, 1]], -5.4, 5.4, { t: REDS.t, m: REDS.l, d: REDS.r }, 1.6);
    s += PRO.run(x, F, 'v', [[3, 8, 2], [5.4, 25, 3], [26, 25, 3], [28.6, 14, 4], [22, 9, 3]], -5.4, 5.4, { t: REDS.t, m: REDS.l, d: REDS.r }, 2) + faceU(x, F, -5.4, 25, ST('M8.4,6 H22', '#FBE9E5', 1.7));
    s += PRO.box(x, F, 2.6, 17, -4.8, 4.8, 24.6, 28.6, { t: '#8290AA', l: '#66758F', r: '#55637F' }, { R: 2, f: .4 }) + wheel(19).replace(/<path[^>]*>/, '');
    s += PRO.rod('M' + P(Q(x, F, -11.4, 7.4, 35)) + ' L' + P(Q(x, F, -11.4, -7.4, 35)), 2, '#66758F');
    a = Q(x, F, -14.6, -1, 31); s += '<circle cx="' + n(a[0] - 1) + '" cy="' + n(a[1]) + '" r="3" fill="#FBE3A2" stroke="#A9833F" stroke-width=".8"/>';
    s += D.Person({ x: x + 6, y: F - 14.4 - 40, shirt: '#E9C98C', legs: '#5A6884', skin: o.skin || 'mid', hair: '#5B4032', face: 'left', hold: 'none', sit: true, pose: 'carry', hat: 'helmet', hatC: '#7E9CD0' });
    // the rack behind the seat, and the boxes
    s += PRO.box(x, F, 16, 32, -7, 7, 25, 27, GREY, { R: 1.6, f: 0 });
    for (i = 0; i < m; i++) s += PRO.box(x, F, 16.6, 31.4, -6.6, 6.6, 27 + i * 5, 31.8 + i * 5, { t: '#FFFFFF', l: '#EEF2F7', r: '#C3CDDC' }, { R: 1.4, f: 0 }) + faceU(x, F, -6.6, 31.8 + i * 5, ST('M20.4,2.4 h7', '#DC7F74', 1.4));
    return wrapG('ido-pizzascooter', '<g transform="translate(' + P([x, F]) + ') scale(.9) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.pizzaScooter = function (x, y) { return { x: x, y: y, a: 34, t: 46, hu: 24, hv: 16 }; };
  // end PizzaScooter

  // begin NoteWall
  // NoteWall: a short wall with yellow notes on it. In this course: the code cache, where the compiled code lives.
  // o: notes (0 to 12), old (the number of grey notes among them, from the left), highlight, enter, dim. (x, y) is the top edge; its face is along U; floor at y + 50. Outline G.noteWall(x, y).
  function NoteWall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', i, g, m = o.notes == null ? 4 : o.notes;
    if (o.highlight) s += ring(x, F, 34, 12);
    s += PRO.shade(x, F, -28, 28, -4, 4, 0, .3) + PRO.box(x, F, -28, 28, -4, 4, 0, 50, { t: '#EEF2F7', l: '#C9D3E2', r: '#9FADC3' }, { R: 2.6, f: 0 });
    g = PRO.rr(-23.6, 4.4, 47.2, 41, '#F6F8FB', 2.4, .7);
    for (i = 0; i < Math.min(12, m); i++) { var a = -16.8 + (i % 4) * 11.2, b = 11.6 + Math.floor(i / 4) * 13.2, f = i < (o.old || 0) ? '#D3DBE6' : '#FBE09A'; g += '<g transform="translate(' + P([a, b]) + ') rotate(' + [-3, 2, -2, 3][i % 4] + ')"><rect x="-4.2" y="-3.6" width="9.4" height="9.8" rx="1.2" fill="#1B2B4D" fill-opacity=".14"/>' + PRO.rr(-4.6, -4.6, 9.2, 9.8, f, 1.2, .6) + ST('M-2.4,-1 h4.8 M-2.4,1.8 h3.2', '#9A8F78', .9) + '<circle cy="-3.4" r=".9" fill="' + (i < (o.old || 0) ? '#8290AA' : '#DC7F74') + '"/></g>'; }
    return wrapG('ido-notewall', s + faceU(x, F, -4, 50, g), o);
  }
  G.noteWall = function (x, y) { return { x: x, y: y, a: 34, t: 50, hu: 28, hv: 5 }; };
  // end NoteWall

  // begin FryCook
  // FryCook: a cook behind a counter with a steel fryer. In this course: compiled code in a hot loop.
  // o: fish (true: a fish in the fryer), cone (true: a paper cone with chips on the counter), bowl (true: a bowl with batter), sad, skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.fryCook(x, y).
  function FryCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, g;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27);
    s += D.Person({ x: c[0], y: c[1] - 13, shirt: 'green', skin: o.skin || 'light', hair: o.hair || '#C28F4E', bun: true, face: 'left', hold: 'none', apron: '#E3ECF7', over: ST('M-4,-42 L-4.4,-28 M.4,-42 L.4,-27.4 M4.8,-42 L5.2,-28', '#8FB2DA', 1.4) });
    s += counter(x, F, 31, 16, 26, BLUES);
    // the steel fryer with hot oil
    s += PRO.shade(x, F, -28, -4, -11, 11, 26, .2) + PRO.box(x, F, -27, -4, -11, 11, 26, 34, STEEL, { R: 3, f: .6 }) + PRO.plate(x, F, -24.4, -6.6, -8.4, 8.4, 34, '#EBBF62', { R: 2.4, e: 1 }) + faceU(x, F, -11, 34, '<circle cx="-20" cy="4" r="1.5" fill="#DC7F74"/><circle cx="-15" cy="4" r="1.5" fill="#8290AA"/>');
    [[-21, -4], [-16, 4], [-11, -3], [-10, 5], [-17, -1], [-20, 5]].forEach(function (q, i) { c = Q(x, F, q[0], q[1], 34); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + (i % 2 ? 1.6 : 2.1) + '" ry="' + (i % 2 ? .9 : 1.2) + '" fill="#FBE9B8"/>'; });
    if (o.fish) { c = Q(x, F, -15.5, 0, 34); s += at(c[0], c[1] - 3, '<path d="M-11,.6 Q-4,-7 6,-1.6 L10.4,-5 Q12,-5.8 11.8,-4 L11,.6 L12,4.4 Q12.2,6 10.6,5.2 L6,2.4 Q-3,7 -11,.6 Z" fill="#E3A86C" stroke="#A8733E" stroke-width=".9" stroke-linejoin="round"/>' + ST('M-1,-2.4 q2,2.4 0,5 M3,-1.8 q1.6,1.8 0,3.8 M-6,-1.6 q1.4,1.8 .2,3.8', '#A8733E', .8, .7) + '<circle cx="-7.8" cy="-.2" r=".8" fill="#5A4030"/>'); }
    c = Q(x, y, 16, 0);
    if (o.cone) s += PRO.pool(c[0], c[1], 6, .2) + at(c[0], c[1], [[-5, -23, 3], [-2, -26, -2], [1.4, -24.4, 2], [4.6, -25.6, -3], [6.6, -22, 1]].map(function (q) { return '<g transform="translate(' + q[0] + ' ' + q[1] + ') rotate(' + q[2] * 4 + ')">' + PRO.rr(-1.4, 0, 2.8, 12, '#F1CF85', .8, .7) + '</g>'; }).join('') + '<path d="M-8.6,-16 Q0,-12.6 8.6,-16 L3.4,.2 Q0,2 -3.4,.2 Z" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".9" stroke-linejoin="round"/>' + ST('M-6.2,-9.4 Q0,-6.6 6.2,-9.4', '#DC7F74', 2));
    if (o.bowl) s += soupAt(c[0], c[1] - 1, .86, false, '#FBEBC6', '#9FC3E0') + PRO.rod('M' + P([c[0] + 2, c[1] - 6]) + ' l8,-13', 2, '#D3B68F');
    return wrapG('ido-frycook', s, o);
  }
  G.fryCook = function (x, y) { return { x: x, y: y, a: 46, t: 26, hu: 32, hv: 17 }; };
  // end FryCook

  // begin SauceTray
  // SauceTray: a small table with bottles of sauce. In this course: the type profile of a call site.
  // o: n (1 to 3 bottles, default 1), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 24. Outline G.sauceTray(x, y).
  function SauceTray(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '', m = o.n || 1, i, c, col = ['#DC7F74', '#EBC063', '#8DBB80'], W = m === 1 ? 9 : 6.4 * m + 3.4;
    if (o.highlight) s += ring(x, F, 28, 20);
    s += PRO.shade(x, F, -22, 22, -14, 14, 0, .3) + PRO.box(x, F, -20.6, 20.6, -12.6, 12.6, 0, 21, OAKW, { R: 3.4, f: 0 }) + PRO.box(x, F, -22, 22, -14, 14, 20.6, 24, { t: '#F3E6D0', l: '#E2CDAE', r: '#C2A67F' }, { R: 4, f: .8 }) + faceU(x, F, -12.6, 20.6, PRO.drawer(-15.4, 4.6, 30.8, 8.6, '#EBD9BC', { c: '#8A7A64' }));
    // a low tray under the bottles
    s += PRO.box(x, F, -W, W, -7.4, 7.4, 24, 26, STEEL, { R: 3, f: .5 });
    for (i = 0; i < m; i++) { var f = col[i], g = PRO.across([[0, PRO.mix(f, '#2B3A5C', .16)], [.35, PRO.mix(f, '#FFFFFF', .28)], [1, PRO.mix(f, '#2B3A5C', .12)]]); c = Q(x, F, (i - (m - 1) / 2) * 12.4, 0, 26); s += PRO.pool(c[0], c[1], 4.6, .24) + at(c[0], c[1], '<defs>' + g.d + '</defs><path d="M-5.4,-1 V-13.4 Q-5.2,-18 -2.2,-19.2 V-23 H2.2 V-19.2 Q5.2,-18 5.4,-13.4 V-1 Q0,3 -5.4,-1 Z" fill="url(#' + g.id + ')"' + PRO.line(f, .9) + ' stroke-linejoin="round"/><path d="M-5.4,-12.6 Q0,-9.8 5.4,-12.6 V-4.8 Q0,-2 -5.4,-4.8 Z" fill="#FFFFFF"' + PRO.line(f, .6) + '/><circle cy="-7.4" r="1.7" fill="' + f + '"/>' + PRO.rr(-3, -26.6, 6, 4.4, '#F6F8FB', 1.4, .8) + ST('M-3,-16.4 q-.8,1 -.8,2.4', '#fff', 1, .8)); }
    return wrapG('ido-saucetray', s, o);
  }
  G.sauceTray = function (x, y) { return { x: x, y: y, a: 34, t: 24, hu: 23, hv: 15 }; };
  // end SauceTray

  // begin ChipPress
  // ChipPress: a steel press with a long lever over a box of chips. In this course: an intrinsic, machine code that people wrote by hand.
  // o: full (default true: the box has chips), highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 22. Outline G.chipPress(x, y).
  function ChipPress(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', c, i, g = PRO.rg(-2, -2, 11, [[0, '#F0D7AC'], [1, '#CFA76C']]);
    if (o.highlight) s += ring(x, F, 30, 22);
    s += PRO.shade(x, F, -24, 24, -16, 16, 0, .3) + PRO.box(x, F, -24, 24, -16, 16, 0, 22, OAKW, { R: 4, f: 1 });
    // the foot and the post of the press at the back, the box in front of it
    s += PRO.box(x, F, -21, 20, -12.6, 12.6, 22, 24, STEEL, { R: 3, f: .5 }) + PRO.box(x, F, -18, -10, -7, 7, 24, 53, GREY, { R: 2, f: .6 }) + faceU(x, F, -7, 53, '<circle cx="-14" cy="6" r="1.8" fill="#F6F8FB" stroke="#66758F" stroke-width=".6"/>') + PRO.box(x, F, -6, 18, -11, 11, 24, 31, BLUES, { R: 2.6, f: 0 }) + PRO.plate(x, F, -4, 16, -9, 9, 31, '#5F7FA8', { R: 1.8, e: .7 });
    if (o.full !== false) [[-1, 4], [6, 5], [12, 3], [1, -1], [8, -2], [4, 1], [13, -5], [3, -6], [9, -6]].forEach(function (q, k) { c = Q(x, F, q[0], q[1], 31 + (k % 3)); s += PRO.rod('M' + P([c[0] - 3.2, c[1] + (k % 2 ? 1 : -.6)]) + ' l6.4,' + (k % 2 ? -3 : 1.4), 2, '#F1CF85'); });
    c = Q(x, F, -14, 0, 51);
    s += PRO.rod('M' + P([c[0] + 12.6, c[1] - 6.4]) + ' v7', 2, '#A9B6CA') + at(c[0] + 12.8, c[1] + 5, '<defs>' + g.d + '</defs><path d="M-8,.4 Q-8,-5.6 -1,-5.8 Q8.2,-6 8.4,.2 Q8,5.8 .4,5.6 Q-7.6,5.4 -8,.4 Z" fill="url(#' + g.id + ')" stroke="#A47F4B" stroke-width=".9"/><circle cx="-3" cy="1" r=".6" fill="#A47F4B"/><circle cx="3" cy="-2" r=".6" fill="#A47F4B"/><circle cx="3.6" cy="2.4" r=".6" fill="#A47F4B"/>') + PRO.rod('M' + P(c) + ' l14,-7.4', 3, '#C3CDDC') + PRO.rod('M' + P([c[0] + 14, c[1] - 7.4]) + ' l12,-6.2', 4, '#E08D82') + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="2.6" fill="#F6F8FB" stroke="#66758F" stroke-width=".8"/>';
    return wrapG('ido-chippress', s, o);
  }
  G.chipPress = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 25, hv: 17 }; };
  // end ChipPress

  // begin JudgeTable
  // JudgeTable: a judge with a rosette behind a table with a white cloth, a stopwatch and bowls. In this course: the benchmark, which measures and uses the result.
  // o: bowls (0 to 3 bowls with soup), empty (true: the bowls are empty), zero (true: the stopwatch shows no time), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.judgeTable(x, y).
  function soupAt(a, b, k, empty, soup, bowl) { var c = bowl || '#FFFFFF', g = PRO.across([[0, PRO.mix(c, '#8FA0BC', .28)], [.35, c], [1, PRO.mix(c, '#7D8CA8', .42)]]), f = empty ? '#DDE4EE' : soup || '#EBA66C', L = bowl ? PRO.tone(c) : '#8F9CB4'; return '<g transform="translate(' + P([a, b]) + ') scale(' + k + ')"><defs>' + g.d + '</defs><ellipse cx="1" cy="4.6" rx="8" ry="2.8" fill="#1B2B4D" fill-opacity=".16"/><path d="M-4.4,3 H4.4 L5,5 Q0,7 -5,5 Z" fill="' + PRO.mix(c, '#8FA0BC', .4) + '" stroke="' + L + '" stroke-width=".7" stroke-linejoin="round"/><path d="M-11,-6 Q-10,4 0,4.6 Q10,4 11,-6 Z" fill="url(#' + g.id + ')" stroke="' + L + '" stroke-width=".9" stroke-linejoin="round"/><ellipse cy="-6" rx="11" ry="4.8" fill="' + PRO.mix(c, '#FFFFFF', .5) + '" stroke="' + L + '" stroke-width=".9"/><ellipse cy="-5.6" rx="9.2" ry="3.7" fill="' + f + '"/>' + (empty ? '<ellipse cy="-4.6" rx="7" ry="2.4" fill="#EEF2F7"/>' : soup ? '' : '<ellipse cx="-3" cy="-6" rx="1.3" ry=".8" fill="#8DBB80"/><ellipse cx="3.6" cy="-5" rx="1.3" ry=".8" fill="#8DBB80"/><ellipse cx=".6" cy="-7" rx="1.2" ry=".7" fill="#F6D9A8"/>') + '</g>'; }
  function JudgeTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, m = o.bowls || 0, g;
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27);
    s += D.Person({ x: c[0], y: c[1] - 13, shirt: 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', glasses: true, face: 'left', hold: 'none', over: '<path d="M1.6,-49 L.4,-41.4 L3.2,-43 L6,-41.4 L4.8,-49 Z" fill="#DC7F74" stroke="#A3453C" stroke-width=".6" stroke-linejoin="round"/><circle cx="3.2" cy="-51" r="3.5" fill="#F1CF85" stroke="#A9833F" stroke-width=".8"/>' + PRO.star(3.2, -51, 1.7, '#FFFFFF') });
    // the table under a white cloth that hangs in soft points
    var V = { t: '#C9BCE0', l: '#AE9CCB', r: '#8E7BAE' };
    s += PRO.shade(x, F, -31, 31, -16, 16, 0, .3) + PRO.box(x, F, -30, 30, -15, 15, 0, 24, V, { R: 4, f: 0 }) + PRO.box(x, F, -31, 31, -16, 16, 22.6, 26, { t: '#FFFFFF', l: '#EEF2F7', r: '#CBD5E3' }, { R: 4.4, f: 0 });
    var hem = function (a, k, w) { var d = 'M' + n(a) + ',0 V4'; for (i = 0; i < k; i++) d += ' q' + n(w / 2) + ',6.4 ' + n(w) + ',0'; return d + ' V0 Z'; };
    s += faceU(x, F, -16, 23, '<path d="' + hem(-26, 5, 10.4) + '" fill="#EEF2F7"/>' + ST(hem(-26, 5, 10.4).replace(' V0 Z', '').replace('0 V4', '4'), '#8F9CB4', .8)) + faceV(x, F, 31, 23, '<path d="' + hem(-11, 2, 11) + '" fill="#CBD5E3"/>' + ST(hem(-11, 2, 11).replace(' V0 Z', '').replace('0 V4', '4'), '#7D8CA8', .8));
    // the stopwatch stands on the table
    c = Q(x, F, -19, 0, 26); s += PRO.pool(c[0] + 1, c[1], 7, .24);
    g = PRO.rr(-1.8, -14.4, 3.6, 5, '#A9B6CA', .8, .7) + PRO.rr(-3.2, -16.2, 6.4, 3, '#C3CDDC', 1.3, .7) + PRO.disc(10, 2.4, { f: '#C3CDDC', s: '#8290AA' }) + '<circle r="8.2" fill="#fff" stroke="#8F9CB4" stroke-width=".6"/>' + (o.zero ? ST('M0,0 V-6', '#D0685E', 1.4) : '<path d="M0,0 V-7.4 A7.4,7.4 0 0 1 7,2.4 Z" fill="#F2B5AD"/>' + ST('M0,0 L6,2', '#D0685E', 1.4)) + ST('M0,-7 v1 M7,0 h-1 M0,7 v-1 M-7,0 h1', '#5A6884', .8) + '<circle r="1.2" fill="#46536E"/>';
    s += '<g transform="' + PRO.onU(x, F, -1, 36.4) + ' translate(-19 0)">' + g + '</g>';
    for (i = 0; i < m; i++) { c = Q(x, y, 0 + i * 12.6, i % 2 ? -5 : 4); s += soupAt(c[0], c[1] - 3, .72, o.empty); }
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
    s += PRO.shade(x, F, -18, 18, -18, 18, 0, .3) + PRO.box(x, F, -18, 18, -18, 18, 0, 22, OAKW, { R: 4, f: 1 }) + faceU(x, F, -18, 22, PRO.drawer(-13, 5, 26, 10, '#EBD9BC', { c: '#8A7A64' })) + PRO.plate(x, F, -15, 15, -15, 15, 22, '#C6D9EE', { R: 3, e: .8 }) + soupAt(x, y - 6, 1.6, o.empty);
    if (o.steam) [-8, 1, 10].forEach(function (d, i) { s += steam(x + d, y - (i === 1 ? 18 : 16), 1.15); });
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
    s += counter(x, F, 39, 17, 26, BLUES) + faceU(x, F, -15.6, 22, [-33.6, -10.8, 12].map(function (u) { return PRO.drawer(u, 4, 21.4, 12.6, '#B4CBE5', { c: '#5F7FA8' }); }).join(''));
    function onion(a, b) { return at(a, b, '<ellipse cx=".6" cy="1.4" rx="6" ry="2.4" fill="#1B2B4D" fill-opacity=".16"/><path d="M0,-12.6 Q.6,-9.4 3.4,-7.8 Q6.4,-5.8 5.8,-2.2 Q4.6,1.6 0,1.6 Q-4.6,1.6 -5.8,-2.2 Q-6.4,-5.8 -3.4,-7.8 Q-.6,-9.4 0,-12.6 Z" fill="#DDB3D0" stroke="#A3769A" stroke-width=".8" stroke-linejoin="round"/>' + ST('M-.6,-9 Q-4,-4 -1.6,1 M.6,-9 Q4,-4 1.6,1', '#A3769A', .7, .7) + ST('M-4.4,-4.4 q.4,-1.4 1.4,-2', '#fff', 1, .8)); }
    function pepper(a, b) { return at(a, b, '<ellipse cx=".6" cy="1.8" rx="6" ry="2.4" fill="#1B2B4D" fill-opacity=".16"/>' + ST('M0,-7.6 Q0,-10.4 2.2,-11', '#5C8A4C', 1.7) + '<path d="M0,-7.4 Q3.4,-9.4 5.4,-7 Q6.6,-4 4.6,0 Q3.4,2.6 1.6,1.8 Q0,2.8 -1.6,1.8 Q-3.4,2.6 -4.6,0 Q-6.6,-4 -5.4,-7 Q-3.4,-9.4 0,-7.4 Z" fill="#8CC48F" stroke="#4E8A5E" stroke-width=".8" stroke-linejoin="round"/>' + ST('M0,-6.6 Q-1.2,-2 -.4,1.4', '#4E8A5E', .7, .7) + ST('M-4,-4.6 q.2,-1.2 1,-1.8', '#fff', 1, .85)); }
    function knife(a, b, m) { return '<g transform="translate(' + P([a, b]) + ') scale(' + m + ' 1)"><path d="M-10,3.6 Q-8.6,.4 3,-5 L5.4,-3.6 L-4,2.6 Q-8,4.8 -10,3.6 Z" fill="#E6EBF2" stroke="#7D8CA8" stroke-width=".8" stroke-linejoin="round"/>' + PRO.rod('M5,-4.8 l6.4,-3.6', 2.4, '#8A6A54') + '</g>'; }
    if (o.trays) [-4.4, 4.4].forEach(function (u) { s += PRO.box(x, F, u - 3, u + 3, -11, 11, 26, 29, GREY, { R: 1.2, f: .4 }); });
    (two ? [-d, d] : [0]).forEach(function (u, k) {
      var w = two ? 11.6 : 17; s += PRO.shade(x, F, u - w, u + w, -12, 12, 26, .18) + PRO.box(x, F, u - w, u + w, -12, 12, 26, 29, OAKW, { R: 3, f: .7 }); c = Q(x, F, u - w + 3.4, 0, 29); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="1.7" ry=".9" fill="#A58A66"/>';
      if (o.food !== false) { if (two) { c = Q(x, F, u + 1, 0, 29); s += k ? pepper(c[0], c[1]) : onion(c[0], c[1]); } else { var a = Q(x, F, -8, 1, 29), b = Q(x, F, 9, 1, 29); s += onion(a[0], a[1]) + pepper(b[0], b[1]); } }
    });
    if (o.knife && !two) { c = Q(x, F, o.knife === 'left' ? -8 : 4, o.knife === 'left' ? -9.4 : -9, 29); s += knife(c[0], c[1] - 1, o.knife === 'left' ? -1 : 1); }
    return wrapG('ido-cuttable', s, o);
  }
  G.cutTable = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 40, hv: 18 }; };
  // end CutTable

  // begin ClockBook
  // ClockBook: a desk with a large open book, and one clock on a post behind it. In this course: the recording of JDK Flight Recorder.
  // o: lines (0 to 8 lines in the book), hot (a list of line numbers, 1 to 8, that are marked), highlight, enter, dim. (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.clockBook(x, y).
  function ClockBook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, g = '', m = o.lines == null ? 4 : o.lines, hot = o.hot || [], l = [], lh = [];
    if (o.highlight) s += ring(x, F, 38, 25);
    // the clock on its post
    c = Q(x, y, 0, 24); s += PRO.pool(c[0], c[1] + 26, 8, .2) + PRO.rod('M' + P([c[0], c[1] + 25]) + ' V' + n(c[1] - 18), 3.4, '#D3B68F');
    g = PRO.disc(13.4, 3, { f: '#D3B68F', s: '#A98F72' }) + '<circle r="11" fill="#fff" stroke="#A98F72" stroke-width=".7"/>'; for (i = 0; i < 12; i++) { var t = i * Math.PI / 6, q = i % 3 ? 9 : 8.2; g += ST('M' + n(Math.sin(t) * 9.8) + ',' + n(Math.cos(t) * 9.8) + ' L' + n(Math.sin(t) * q) + ',' + n(Math.cos(t) * q), '#7D8CA8', i % 3 ? .7 : 1.1); }
    g += ST('M0,0 V-7 M0,0 L4.8,2.4', '#46536E', 1.5) + '<circle r="1.5" fill="#DC7F74"/>'; s += '<g transform="matrix(1 .5 0 1 ' + n(c[0]) + ' ' + n(c[1] - 30) + ')">' + g + '</g>';
    s += PRO.shade(x, F, -31, 31, -19, 19, 0, .3) + PRO.box(x, F, -31, 31, -19, 19, 0, 26, OAKW, { R: 4, f: 1 }) + faceU(x, F, -19, 26, PRO.drawer(-26, 5, 24.6, 13, '#EBD9BC', { c: '#8A7A64' }) + PRO.drawer(1.4, 5, 24.6, 13, '#EBD9BC', { c: '#8A7A64' }));
    // the open book: a blue cover, two halves of pages
    s += PRO.shade(x, F, -25, 25, -14, 14, 26, .2) + PRO.box(x, F, -25, 25, -14, 14, 26, 28, BLUES, { R: 2, f: 0 });
    [-1, 1].forEach(function (k) { s += PRO.box(x, F, k < 0 ? -23.4 : .3, k < 0 ? -.3 : 23.4, -12.4, 12.4, 28, 30.6, { t: '#FFFFFF', l: '#DDE4EE', r: '#C3CDDC' }, { R: 1.6, f: 0 }); });
    for (i = 0; i < m; i++) { var left = i < 4, v = 8 - (i % 4) * 5.2, h = hot.indexOf(i + 1) >= 0, a = left ? -20 : 4, b = left ? -4 : 20; (h ? lh : l).push([a, v, 30.6, h ? b : b - (i % 3) * 3, v, 30.6]); }
    s += ST(PRO.seg(x, F, l), '#A9B4C8', 1.9) + (lh.length ? ST(PRO.seg(x, F, lh), '#E07A6E', 2.8) : '');
    return wrapG('ido-clockbook', s, o);
  }
  G.clockBook = function (x, y) { return { x: x, y: y, a: 42, t: 26, hu: 32, hv: 20 }; };
  // end ClockBook

  // begin FoodLift
  // FoodLift: the steel frame of a small food lift with a box. In this course: a lock that one thread at a time can have.
  // o: busy (true: a waiter stands in it and sleeps), bowl (true: a bowl of soup is in it), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 56. Outline G.foodLift(x, y).
  function FoodLift(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 56, s = '', c;
    if (o.highlight) s += ring(x, F, 26, 22);
    s += PRO.shade(x, F, -19, 19, -15, 15, 0, .3) + PRO.box(x, F, -19, 19, -15, 15, 0, 56, { t: '#E6EBF2', l: '#C3CDDC', r: '#97A6BE' }, { R: 4, f: 1 });
    // the open place, the lamp and two buttons over it
    s += faceU(x, F, -15, 56, PRO.hole(-13.6, 11, 27.2, 40, 6, { b: '#A9B6CA', s: '#7F8DA8', f: '#DDE4EE' }, { R: 2.2 }) + PRO.rr(-9, 3.8, 12, 3.8, '#F6F8FB', 1.4, .6) + '<circle cx="-6" cy="5.7" r="1.1" fill="' + (o.busy ? '#E07A6E' : '#7DBB74') + '"/>' + ST('M-3,5.7 h4', '#8F9CB4', 1.1) + '<circle cx="8.4" cy="5.7" r="1.5" fill="#F6F8FB" stroke="#7D8CA8" stroke-width=".6"/>') + faceV(x, F, 19, 56, ST('M-7,38 H7 M-7,41.6 H7 M-7,45.2 H7', '#7F8DA8', 1, .8));
    c = Q(x, F, 1.6, -14, 7);
    if (o.busy) s += at(c[0], c[1], D.Person({ x: 0, y: -40, shirt: 'white', legs: '#46536E', skin: 'mid', hair: '#3A2F2B', face: 'right', hold: 'none', apron: '#DC857B' }), .6);
    else if (o.bowl) s += soupAt(c[0], c[1] - 2.6, .78, false);
    if (o.busy) { c = Q(x, y, 12, 0); s += [[14, 4, 12], [21.6, -5, 15]].map(function (q) { return '<text x="' + n(c[0] + q[0]) + '" y="' + n(c[1] + q[1]) + '" font-size="' + q[2] + '" font-weight="800" fill="#7FA6CC" stroke="#fff" stroke-width="2.4" paint-order="stroke">z</text>'; }).join(''); }
    return wrapG('ido-foodlift', s, o);
  }
  G.foodLift = function (x, y) { return { x: x, y: y, a: 34, t: 56, hu: 20, hv: 16 }; };
  // end FoodLift

  // begin CandyTable
  // CandyTable: a person with a red cap behind a table with a copper pan and sweets. In this course: the busy step of a program, which a profiler watches.
  // o: sweets (0 to 8 sweets on the table), card (true: the person reads a recipe card), wait (true: a clock over the head, the person waits), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.candyTable(x, y).
  function CandyTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.sweets == null ? 4 : o.sweets, col = ['#E08D82', '#8FB2DA', '#F1CF85', '#9CC9A0', '#BBA9D6'], g = PRO.across([[0, '#C98A62'], [.35, '#EDBE9C'], [1, '#B5744E']]);
    if (o.highlight) s += ring(x, F, 38, 23);
    c = Q(x, y, 4, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: '#CBD9EA', skin: o.skin || 'deep', hair: o.hair || '#2B2523', face: 'left', hold: 'none', hat: 'cap', hatC: '#CB6A5E', apron: '#DC857B', thing: o.card ? handCard() : null });
    s += counter(x, F, 31, 16, 26, { t: '#F6D3DA', l: '#EDB6C1', r: '#CF8E9C' }) + faceU(x, F, -14.6, 22, ST('M-25,6 H25', '#FBE9ED', 1.6) + [-18, -6, 6, 18].map(function (u) { return '<circle cx="' + u + '" cy="12" r="2.6" fill="#FBE9ED"/>'; }).join(''));
    // the copper pan with a spoon
    c = Q(x, y, -18, 0); s += PRO.pool(c[0], c[1] + 1, 11, .26) + at(c[0], c[1], '<defs>' + g.d + '</defs>' + ST('M-12.4,-7.6 q-4.6,-.4 -4.2,3 q.8,2.4 4.6,1.8 M12.4,-7.6 q4.6,-.4 4.2,3 q-.8,2.4 -4.6,1.8', '#8E5B3C', 2) + '<path d="M-13,-11 V-3 Q-11,3.6 0,3.8 Q11,3.6 13,-3 V-11 Z" fill="url(#' + g.id + ')" stroke="#8E5B3C" stroke-width=".9" stroke-linejoin="round"/><ellipse cy="-11" rx="13" ry="6" fill="#EFC5A6" stroke="#8E5B3C" stroke-width=".9"/><ellipse cy="-10.6" rx="10.8" ry="4.6" fill="#F3CB82"/>' + ST('M-6,-11.4 q3,-2 6,-.6 q3,1.4 5.4,-.4', '#FBE6B8', 1.4)) + PRO.rod('M' + P([c[0] + 1, c[1] - 11]) + ' l-8,-12', 2.2, '#D3B68F');
    for (i = 0; i < m; i++) { c = Q(x, y, 3 + (i % 4) * 7.4, i < 4 ? 6 : -5); var f = col[i % 5]; s += at(c[0], c[1] - 3, (m > 4 ? '<g transform="scale(.82)">' : '<g>') + '<path d="M-2.6,0 L-7,-2.6 Q-7.8,-2.6 -7.4,-1.6 L-6.8,0 L-7.4,1.6 Q-7.8,2.6 -7,2.6 Z M2.6,0 L7,-2.6 Q7.8,-2.6 7.4,-1.6 L6.8,0 L7.4,1.6 Q7.8,2.6 7,2.6 Z" fill="' + PRO.mix(f, '#FFFFFF', .3) + '"' + PRO.line(f, .6) + ' stroke-linejoin="round"/><circle r="3.7" fill="' + f + '"' + PRO.line(f, .7) + '/>' + ST('M-1.8,-1 q.6,-1 1.6,-1.2', '#fff', 1, .85) + '</g>'); }
    if (o.wait) s += at(px + 16, py - 21, '<circle r="7.6" fill="#fff" stroke="#DC7F74" stroke-width="1.8"/>' + ST('M0,0 V-4.4 M0,0 H3.4', '#46536E', 1.4));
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
    g = PRO.rr(-25, 3.6, 50, 38.6, '#FFFFFF', 2, .7);
    [[-23, 31.5, 46], [-23, 22.5, 43], [-23, 13.5, 15], [-7, 13.5, 13], [7, 13.5, 11], [-23, 6, 9]].slice(0, m).forEach(function (q, k) { g += '<rect x="' + q[0] + '" y="' + q[1] + '" width="' + q[2] + '" height="' + (k === 5 ? 6 : 7.6) + '" rx="1.4" fill="' + (o.hot === k + 1 ? '#E07A6E' : ['#F1CF85', '#EDB278', '#F1CF85', '#F5DDA2', '#EDB278', '#F5DDA2'][k]) + '" stroke="' + (o.hot === k + 1 ? '#A3453C' : '#B98F4C') + '" stroke-width=".7"/>' + ST('M' + (q[0] + 2.4) + ',' + (q[1] + 3.6) + ' h' + Math.round(q[2] * .3), '#FFFFFF', 1.3, .75); });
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
    o = o || {}; var x = o.x, y = o.y, F = y + 28, s = '', c, a = o.clean == null ? 4 : o.clean, b = o.dirty == null ? 2 : o.dirty, k;
    if (o.highlight) s += ring(x, F, 40, 23);
    c = Q(x, y, 0, 27);
    s += D.Person({ x: c[0], y: c[1] - 12, shirt: 'yellow', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', face: 'left', hold: 'none', apron: '#9FC3E0' });
    s += counter(x, F, 33, 16, 28, { t: '#CFE2EE', l: '#A9C8DC', r: '#85AAC3' }, STEEL) + faceU(x, F, -14.6, 24, PRO.rr(-27, 4, 25, 15.4, '#C6DCE9', 1.6, .7) + PRO.rr(2, 4, 25, 15.4, '#C6DCE9', 1.6, .7) + ST('M-6,9 v4 M6,9 v4', '#66899F', 1.3));
    // the basin with water and foam, the tap at the back
    s += PRO.well(x, F, -10, 10, -11, 11, 28, 5, 3, '#A9B6CA', '#A8D3EA');
    [[-5, -4, 2.8], [-1, -7, 2.2], [3, 1, 2.6], [-6, 2, 2.1], [5, -5, 2], [-2, -1, 1.7]].forEach(function (q) { c = Q(x, F, q[0], q[1], 24); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + q[2] + '" ry="' + n(q[2] * .72) + '" fill="#FFFFFF" stroke="#8FB9D3" stroke-width=".6"/>'; });
    c = Q(x, F, 1, 13.4, 28); s += PRO.rod('M' + P(c) + ' v-8.6 q0,-4 -4,-2.6 l-3.4,1.6 q-1.6,.8 -1.6,3', 2, '#C3CDDC');
    function pile(u, m, d) {
      var q = Q(x, y, u, 0), f = d ? '#EBDDC2' : '#FFFFFF', L = d ? '#A8937A' : '#8F9CB4'; if (m) s += PRO.pool(q[0], q[1], 9.4, .24);
      for (k = 0; k < m; k++) { var z = q[1] - 1.4 - k * 3.2; s += '<path d="M' + P([q[0] - 10.4, z]) + ' Q' + P([q[0] - 8, z + 5.4]) + ' ' + P([q[0], z + 6]) + ' Q' + P([q[0] + 8, z + 5.4]) + ' ' + P([q[0] + 10.4, z]) + ' Z" fill="' + PRO.mix(f, L, .3) + '" stroke="' + L + '" stroke-width=".8" stroke-linejoin="round"/><ellipse cx="' + n(q[0]) + '" cy="' + n(z) + '" rx="10.4" ry="4.8" fill="' + f + '" stroke="' + L + '" stroke-width=".8"/>'; }
      if (m) { z = q[1] - 1.4 - (m - 1) * 3.2; s += '<ellipse cx="' + n(q[0]) + '" cy="' + n(z + .4) + '" rx="6.4" ry="2.7" fill="none" stroke="' + L + '" stroke-opacity=".55" stroke-width=".7"/>'; if (d) s += '<path d="M' + P([q[0] - 4, z + .6]) + ' q-1.4,-2.2 1.6,-2.2 q1.8,-1.2 3.4,.2 q3.4,-.2 2.6,1.6 q-.4,1.8 -3,1.2 q-3,1.4 -4.6,-.8 Z" fill="#C48C5E"/>'; }
    }
    pile(-22, a, false); pile(22, b, true);
    if (o.stop) { c = Q(x, y, 30, 15); s += PRO.rod('M' + P([c[0], c[1] + 15]) + ' V' + n(c[1] - 26), 1.9, '#B4BFD0') + badge(c[0], c[1] - 31, 8.2, 'stop'); }
    return wrapG('ido-platewash', s, o);
  }
  G.plateWash = function (x, y) { return { x: x, y: y, a: 46, t: 28, hu: 34, hv: 17 }; };
  // end PlateWash

  // begin PancakeCook
  // PancakeCook: a cook with a striped cap behind a black hot plate with a pan and a stack of pancakes. In this course: the JVM that runs a hot method.
  // o: stack (0 to 7 pancakes on the plate), book (true: a thick book in the hand, the cook reads), blank (true: the cook throws the pancake away, a red cross), steam (true), skin, hair, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 26. Outline G.pancakeCook(x, y).
  function PancakeCook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', c, i, px, py, m = o.stack == null ? 3 : o.stack, L = '#B5854A';
    if (o.highlight) s += ring(x, F, 37, 23);
    c = Q(x, y, 2, 27); px = c[0]; py = c[1] - 13;
    s += D.Person({ x: px, y: py, shirt: 'blue', skin: o.skin || 'light', hair: o.hair || '#9E663B', face: 'left', hold: o.book ? 'book' : 'none', hat: 'cap', hatC: '#7E9CD0', apron: true });
    s += counter(x, F, 30, 16, 26, OAKW) + faceU(x, F, -14.6, 22, PRO.drawer(-25, 4, 24, 12.6, '#EBD9BC', { c: '#8A7A64' }) + PRO.drawer(1, 4, 24, 12.6, '#EBD9BC', { c: '#8A7A64' }));
    // the hot plate, the pan on it with a pancake
    s += PRO.box(x, F, -27, 1, -12.6, 12.6, 26, 28, { t: '#7F8DA8', l: '#66758F', r: '#55637F' }, { R: 3, f: .6 });
    c = Q(x, F, -13, 0, 28); s += PRO.rod('M' + P([c[0] - 10, c[1] + 1.6]) + ' l-9,4.4', 2.4, '#5A6884') + at(c[0], c[1], '<path d="M-12,-3.4 Q-11.4,2.6 0,3.4 Q11.4,2.6 12,-3.4 Z" fill="#A9B4C8" stroke="#55637F" stroke-width=".9" stroke-linejoin="round"/><ellipse cy="-3.4" rx="12" ry="5.8" fill="#D3DBE6" stroke="#55637F" stroke-width=".9"/><ellipse cy="-2.8" rx="10" ry="4.5" fill="#8E9BB4"/><ellipse cy="-3" rx="8" ry="3.6" fill="#F0CB8C" stroke="' + L + '" stroke-width=".7"/><ellipse cx="-1" cy="-3.4" rx="5" ry="2" fill="#E5B26C"/>');
    if (o.steam) s += steam(c[0] - 4, c[1] - 9, 1) + steam(c[0] + 5, c[1] - 9, 1);
    // the plate with the stack, butter on top
    c = Q(x, y, 16, 0); s += PRO.pool(c[0], c[1], 11, .2) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - .4) + '" rx="12.6" ry="6" fill="#F6F8FB" stroke="#8F9CB4" stroke-width=".9"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - .2) + '" rx="9.4" ry="4.2" fill="#E6EBF2"/>';
    for (i = 0; i < m; i++) { var z = c[1] - 3.4 - i * 3.4, f = i % 2 ? '#E9BB74' : '#F0CB8C', a = c[0] + (i % 3 - 1) * .5; s += '<path d="M' + P([a - 9.2, z]) + ' v2.4 a9.2,4.4 0 0 0 18.4,0 v-2.4 Z" fill="#F6E0B4" stroke="' + L + '" stroke-width=".8"/><ellipse cx="' + n(a) + '" cy="' + n(z) + '" rx="9.2" ry="4.4" fill="' + f + '" stroke="' + L + '" stroke-width=".8"/>'; }
    if (m) s += prism(c[0], c[1] - 5.4 - (m - 1) * 3.4, 1.9, 1.9, 1.8, { top: '#FFF3B8', side: '#EBCF72' }, { shadow: false });
    if (o.blank) s += badge(px + 17, py - 18, 7.6, 'bad');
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
    if (o.list) s += prism(x + 7, y - 6, 19, 1.4, 48, { top: '#FEF3B3', side: '#F0DC82' }, { shadow: false, sw: 1.3 }) ;
    s += prism(x, y, 24, 2.2, 46, { top: '#d8ecf6', side: '#b5dbea' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-20" y="4" width="40" height="39" rx="1.5" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><path d="M-16,9 H4" stroke="#7D8CA8" stroke-width="2" stroke-linecap="round"/>';
    for (i = 0; i < 3; i++) { g += '<rect x="-16" y="' + (14 + i * 9.4) + '" width="32" height="7.4" rx="1" fill="' + (i === 2 && o.mask ? '#66758F' : '#eef3fa') + '" stroke="' + PRO.tone((i === 2 && o.mask ? '#66758F' : '#eef3fa')) + '" stroke-width="0.62"/>'; if (i < m && !(i === 2 && o.mask)) g += '<path d="M-13,' + (17.7 + i * 9.4) + ' h' + [20, 13, 24][i] + '" stroke="#7FA6CC" stroke-width="2.4" stroke-linecap="round"/>'; }
    if (o.bad || o.ok) g += badge(14, 35.6, 7.4, o.bad ? 'bad' : 'ok');
    s += '<g transform="' + onLeft(x, y, 2.2) + '">' + g + '</g>';
    if (o.pen) { var c = Q(x + 7, y - 6, 12, 0); s += PRO.rod('M' + P([c[0] + 1.6, c[1]]) + ' l11.4,-15', 3.4, '#E08D82') + ST('M' + P([c[0], c[1] + 2]) + ' l1.2,-1.6', '#46536E', 2); }
    return wrapG('ido-loanform', s, o);
  }
  G.loanForm = function (x, y) { return { x: x, y: y, a: 38, t: 66, parts: [{ hu: 27, hv: 8, t: 46 }, { z: 46, hu: 27, hv: 15, t: 20 }] }; };
  // end LoanForm

  // begin BookBus
  // BookBus: a blue bus with an open side and two shelves of books. In this course: the program that keeps the records, or the branch that gets the books.
  // o: full (false: empty shelves), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 48. Outline G.bookBus(x, y).
  function BookBus(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 48, s = '', g, i, k, GL = '#C5DDF0', col = ['#E08D82', '#F1CF85', '#9CC9A0', '#BBA9D6', '#EDB48C'];
    if (o.highlight) s += ring(x, F, 39, 20);
    s += PRO.shadow(x, F, -33, 33, -13, 13) + PRO.box(x, F, -31, 31, -12, 12, 3.4, 8, { t: '#66758F', l: '#66758F', r: '#55637F' }, { R: 2, f: 0 });
    s += PRO.run(x, F, 'v', [[-33, 6, 2], [-33, 46, 5], [29.6, 46, 6], [33, 30, 4], [33, 6, 2]], -13, 13, { t: '#D3E1F1', m: BLUES.l, d: BLUES.r }, 4);
    s += quad(x, F, [[30.2, -10, 43], [30.2, 10, 43], [32.9, 10, 28], [32.9, -10, 28]], GL, 2.2) + quad(x, F, [[30.6, -3, 41.4], [30.6, 1.4, 41.4], [32.7, -3, 29.4], [32.7, -7, 29.4]], '#FFFFFF', .6, 0).replace('fill="#FFFFFF"', 'fill="#FFFFFF" fill-opacity=".5"');
    s += faceV(x, F, 33, 26, PRO.rr(-5.4, 9, 10.8, 5, '#E6EBF2', 1.2, .7) + ST('M-3,11.6 h6', '#8F9CB4', .9) + '<circle cx="-9" cy="11.4" r="2.1" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/><circle cx="9" cy="11.4" r="2.1" fill="#FBE3A2" stroke="#B98F4C" stroke-width=".6"/>') + PRO.box(x, F, 31.6, 34.4, -13, 13, 5.4, 9, STEEL, { R: 1.2, f: 0 });
    // the open side: two shelves with books; a window for the driver
    g = ST('M-29.6,36 H29', '#FFFFFF', 2) + PRO.hole(-29, 5.4, 44, 26, 3.4, { b: '#C9B597', s: '#9C8769', f: '#EAD9C0' }, { R: 1.8 }) + '<path d="M-25.6,17.6 H14.8" stroke="#F3E6D0" stroke-width="2"/><path d="M-25.6,18.8 H14.8" stroke="#1B2B4D" stroke-opacity=".16" stroke-width=".8"/>' + PRO.rr(18.4, 7, 9.4, 12, GL, 1.8, .8) + ST('M20.4,16 L24.4,9', '#fff', 1.2, .7);
    if (o.full !== false) for (k = 0; k < 2; k++) for (i = 0; i < 9; i++) { var h = 7.8 + (i * 5 + k * 3) % 4 * .7, f = col[(i + k * 2) % 5], z = k ? 29.8 : 16.8; if (k === 0 && i === 6) continue; g += PRO.rr(-25 + i * 4.3, z - h, 3.7, h, f, .8, .6) + ST('M' + n(-24 + i * 4.3) + ',' + n(z - h + 2) + ' h1.6', '#fff', .8, .8); }
    s += faceU(x, F, -13, 46, g);
    [-20, 21].forEach(function (u) { var c = Q(x, F, u, -13, 6.4); s += PRO.wheel(c[0], c[1], 6.4, { arch: true }); });
    return wrapG('ido-bookbus', s, o);
  }
  G.bookBus = function (x, y) { return { x: x, y: y, a: 44, t: 48, hu: 34, hv: 14 }; };
  // end BookBus

  // begin ClerkSheet
  // ClerkSheet: a large sheet of rules on a stand, one line for each kind of thing, with a coloured sign and an answer. In this course: a switch, and each line is a case.
  // o: rows (1 to 5, default 3), gap (1 to 5: this line has no answer, a red question mark), hot (1 to 5: the line that fits), other (true: the last line is grey and takes all, a default), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 66. Outline G.clerkSheet(x, y).
  function ClerkSheet(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 66, s = '', g, i, m = o.rows == null ? 3 : o.rows, col = ['#8FB2DA', '#9CC9A0', '#EDB48C', '#BBA9D6', '#E9A6B8'], h;
    if (o.highlight) s += ring(x, F, 34, 15);
    s += prism(x, y + 62, 24, 9, 4, 'slab') + prism(x, y, 28, 2.5, 59, WOOD, { shadow: false });
    g = PRO.rr(-24.6, 3.6, 49, 51.6, '#F6F8FB', 2, .7);
    for (i = 0; i < m; i++) { h = 5.8 + i * 9.6; var last = o.other && i === m - 1, gap = o.gap === i + 1, f = o.hot === i + 1 ? '#FBE3A2' : last ? '#DDE4EE' : '#FFFFFF', c = last ? '#A9B4C8' : col[i];
      g += '<rect x="-22" y="' + n(h) + '" width="43.8" height="8.4" rx="1.8" fill="' + f + '" stroke="' + (gap ? '#D0685E' : o.hot === i + 1 ? '#B98F4C' : '#A9B4C8') + '" stroke-width="' + (gap ? 1.4 : .8) + '"/>';
      g += i % 3 === 0 ? PRO.rr(-19.8, h + 1.7, 5, 5, c, 1.1, .7) : i % 3 === 1 ? '<circle cx="-17.3" cy="' + n(h + 4.2) + '" r="2.7"' + ' fill="' + c + '"' + PRO.line(c, .7) + '/>' : '<path d="' + poly([[-20.4, h + 6.8], [-17.3, h + 1.4], [-14.2, h + 6.8]], .8) + '" fill="' + c + '"' + PRO.line(c, .7) + ' stroke-linejoin="round"/>';
      if (gap) g += '<g transform="translate(16.4 ' + n(h + 4.2) + ')">' + ST('M-1.7,-1.3 q0,-1.7 1.8,-1.7 q1.8,0 1.7,1.5 q-.1,1.1 -1.7,1.6 v.6 M.1,2.8 v.1', '#D0685E', 1.3) + '</g>';
      else g += ST('M14,' + n(h + 4.4) + ' l1.9,2 3.1,-4.2', '#5C9A5A', 1.5);
      g += ST('M-10.4,' + n(h + 4.2) + ' h' + [15, 11, 17, 12, 14][i], gap ? '#C3CDDC' : '#8F9CB4', 1.6); }
    return wrapG('ido-clerksheet', s + faceU(x, F, -2.5, 66, g), o);
  }
  G.clerkSheet = function (x, y) { return { x: x, y: y, a: 36, t: 66, hu: 28, hv: 9 }; };
  // end ClerkSheet

  // begin GameWall
  // GameWall: a shelf with closed places, one for each kind of game. In this course: a sealed type with the list of its subtypes.
  // o: kinds (1 to 4 places with games, default 3), guest (true: the last place has a green frame and other boxes, non-sealed), lock (true: a lock on the side, no new place can come), highlight, enter, dim.
  // (x, y) is the top-face centre; its front is along U; floor at y + 50. Outline G.gameWall(x, y).
  function GameWall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', g = '', i, m = o.kinds == null ? 3 : o.kinds, w, a, c;
    if (o.highlight) s += ring(x, F, 37, 18);
    s += PRO.shade(x, F, -31, 31, -10, 10, 0, .3) + PRO.box(x, F, -31, 31, -10, 10, 0, 50, OAKW, { R: 3.4, f: 1 });
    for (i = 0; i < 4; i++) { a = -26.6 + (i % 2) * 27.6; w = i < 2 ? 5 : 26; var gg = o.guest && i === m - 1, b = w + 18, W = 25;
      g += PRO.hole(a, w, W, 19.4, 3.6, i < m ? { b: '#E9D9BE', s: '#BFA786', f: '#F6EAD6' } : { b: '#A58F72', s: '#85705A', f: '#C2A98A' }, gg ? { line: '#5E974B', lw: 2 } : {});
      if (i >= m) continue;
      a += 1.4;
      if (gg) g += PRO.rr(a + 4, b - 9, 8, 9, '#BBA9D6', 1.2, .7) + PRO.rr(a + 13.4, b - 13, 7.6, 13, '#EDB48C', 1.2, .7) + ST('M' + (a + 6) + ',' + (b - 5) + ' h4 M' + (a + 15.4) + ',' + (b - 9) + ' h3.6', '#fff', 1.3);
      else if (i === 0) g += PRO.rr(a + 3.4, b - 6, 18, 6, '#8FB2DA', 1.2, .7) + PRO.rr(a + 5, b - 11.8, 15, 5.8, '#E08D82', 1.2, .7) + ST('M' + (a + 6) + ',' + (b - 3) + ' h6 M' + (a + 7.6) + ',' + (b - 9) + ' h5', '#fff', 1.4);
      else if (i === 1) g += '<g transform="rotate(-8 ' + (a + 9) + ' ' + b + ')">' + PRO.rr(a + 5, b - 13, 8, 12.4, '#FFFFFF', 1.4, .8) + '</g><g transform="rotate(8 ' + (a + 16) + ' ' + b + ')">' + PRO.rr(a + 11.6, b - 13, 8, 12.4, '#FFFFFF', 1.4, .8) + '<circle cx="' + (a + 15.6) + '" cy="' + (b - 6.8) + '" r="2" fill="#E07A6E"/></g>';
      else if (i === 2) g += PRO.rr(a + 6.6, b - 11.4, 11.4, 11.4, '#9CC9A0', 2.4, .8) + [[9.4, -8.6], [12.3, -5.7], [15.2, -2.8]].map(function (q) { return '<circle cx="' + n(a + q[0]) + '" cy="' + n(b + q[1]) + '" r="1.2" fill="#fff"/>'; }).join('');
      else g += '<circle cx="' + (a + 12) + '" cy="' + (b - 6.2) + '" r="6" fill="#EDB48C"' + PRO.line('#EDB48C', .8) + '/><circle cx="' + (a + 12) + '" cy="' + (b - 6.2) + '" r="4.2" fill="#fff"/>' + ST('M' + (a + 12) + ',' + (b - 9) + ' v2.8 l2,1.4', '#5A6884', 1); }
    s += faceU(x, F, -10, 50, g);
    if (o.lock) s += faceV(x, F, 31, 32, ST('M-4,1 V-3.4 a4,4 0 0 1 8,0 V1', '#66758F', 3) + ST('M-4,1 V-3.4 a4,4 0 0 1 8,0 V1', '#C3CDDC', 1.6) + PRO.rr(-6.6, 0, 13.2, 11, '#F1CF85', 2.4, .9) + '<circle cy="4.6" r="1.5" fill="#8A6A34"/>' + ST('M0,5 v2.4', '#8A6A34', 1.2));
    return wrapG('ido-gamewall', s, o);
  }
  G.gameWall = function (x, y) { return { x: x, y: y, a: 36, t: 50, hu: 32, hv: 11 }; };
  // end GameWall

  // begin GameBox
  // GameBox: a game in a box with a dice on top, on a low table. In this course: one value, of a kind that the switch knows or does not know.
  // o: fresh (true: a star, nobody knows this kind), plain (true: a white box with no picture, it has no kind), broken (true: a crack with a plaster), highlight, enter, dim. (x, y) is the top-face centre of the table; floor at y + 24. Outline G.gameBox(x, y).
  function GameBox(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '', c = [x, y - 13], C = o.plain ? { t: '#FFFFFF', l: '#DDE4EE', r: '#B9C5D8' } : o.broken ? { t: '#F3C3CC', l: '#E3A0AD', r: '#C67F8E' } : o.fresh ? { t: '#D3C6E8', l: '#B5A3D3', r: '#957FB8' } : BLUES;
    if (o.highlight) s += ring(x, F, 31, 25);
    s += PRO.shade(x, F, -25, 25, -19, 19, 0, .3) + PRO.box(x, F, -25, 25, -19, 19, 0, 24, OAKW, { R: 4, f: 1 });
    // the box and its lid
    s += PRO.shade(x, F, -18, 18, -14, 14, 24, .22) + PRO.box(x, F, -17.2, 17.2, -13.2, 13.2, 24, 31, C, { R: 2.4, f: 0 }) + PRO.box(x, F, -18, 18, -14, 14, 30, 37, C, { R: 2.8, f: .6 });
    if (!o.plain) s += '<path d="' + PRO.ringD(x, F, -14.6, 14.6, -10.6, 10.6, 2.4, 37) + '" fill="#fff" fill-opacity=".32"/>' + faceU(x, F, -14, 37, ST('M-12,3.6 H2', '#FFFFFF', 1.8, .85));
    if (o.fresh) s += PRO.pool(c[0], c[1], 6, .2) + PRO.star(c[0], c[1] - 11, 10, '#F1CF85') + ST('M' + P([c[0] - 3, c[1] - 12.6]) + ' l1.6,-3', '#fff', 1.2, .8);
    else if (o.broken) s += '<g transform="' + onTop(c[0], c[1]) + ' rotate(-20)">' + PRO.rr(-11, -3.8, 22, 7.6, '#FBEBCB', 3.8, .8) + PRO.rr(-3.6, -3.8, 7.2, 7.6, '#EFCFA8', 1.2, .6) + '<circle cx="-7.4" r=".7" fill="#C9A37E"/><circle cx="7.4" r=".7" fill="#C9A37E"/></g>';
    else if (!o.plain) s += D.Dice({ x: c[0], y: c[1] - 9, value: 1 }).replace(/^<g/, '<g transform="translate(' + P([c[0], c[1]]) + ') scale(.52) translate(' + P([-c[0], -c[1] - 9 + .4]) + ')"');
    return wrapG('ido-gamebox', s, o);
  }
  G.gameBox = function (x, y) { return { x: x, y: y, a: 48, t: 24, hu: 26, hv: 20 }; };
  // end GameBox

  // begin TreeHouse
  // TreeHouse: a round tree with a platform, a ladder and a small house. In this course: the result that the user waits for.
  // o: build (0 only the tree, 1 the platform, 2 the ladder too, 3 the house, default 3), highlight, enter, dim. (x, y) is the middle of the platform; floor at y + 34. Outline G.treeHouse(x, y).
  function TreeHouse(o) {
    o = o || {}; var x = o.x, y = o.y, K = .79, F = y + 34, s = '', b = o.build == null ? 3 : o.build, i, a, c, L = '#5F8A5A', g = PRO.across([[0, '#A9835C'], [.4, '#C9A47A'], [1, '#8F6C48']]), h = PRO.rg(x - 9, y - 40, 42, [[0, '#C3DFB4'], [.5, '#A0C893'], [1, '#7BA873']]);
    if (o.highlight) s += ring(x, F, 30, 24);
    s += PRO.pool(x, F, 22, .34) + '<defs>' + g.d + h.d + '</defs>' + '<path d="M' + P([x - 6, y - 24]) + ' Q' + P([x - 3.4, F - 14]) + ' ' + P([x - 11, F + .6]) + ' Q' + P([x - 6, F + 3.6]) + ' ' + P([x - 3, F + 1.4]) + ' Q' + P([x + 1, F + 5]) + ' ' + P([x + 5, F + 1.6]) + ' Q' + P([x + 9, F + 3]) + ' ' + P([x + 12, F]) + ' Q' + P([x + 5, F - 14]) + ' ' + P([x + 7, y - 24]) + ' Z" fill="url(#' + g.id + ')" stroke="#7A5C3E" stroke-width="1" stroke-linejoin="round"/>' + ST('M' + P([x - 1.4, F - 20]) + ' q.4,8 -1.4,13 M' + P([x + 3, F - 22]) + ' q-.6,7 1,12', '#7A5C3E', .8, .5);
    // the leaves: one round shape, with light and dark bows in it
    s += '<path d="M' + P([x - 25, y - 15]) + ' Q' + P([x - 35, y - 18]) + ' ' + P([x - 32, y - 28]) + ' Q' + P([x - 32, y - 37]) + ' ' + P([x - 22, y - 38]) + ' Q' + P([x - 20, y - 50]) + ' ' + P([x - 6, y - 49]) + ' Q' + P([x + 3, y - 57]) + ' ' + P([x + 13, y - 49]) + ' Q' + P([x + 25, y - 49]) + ' ' + P([x + 26, y - 37]) + ' Q' + P([x + 35, y - 32]) + ' ' + P([x + 31, y - 23]) + ' Q' + P([x + 31, y - 14]) + ' ' + P([x + 20, y - 14]) + ' Q' + P([x, y - 7]) + ' ' + P([x - 25, y - 15]) + ' Z" fill="url(#' + h.id + ')" stroke="' + L + '" stroke-width="1" stroke-linejoin="round"/>' + ST('M' + P([x - 26, y - 30]) + ' q2,-5 7,-5 M' + P([x - 12, y - 42]) + ' q4,-5 10,-3 M' + P([x + 11, y - 42]) + ' q6,0 8,5', '#E3F1D9', 1.7, .9) + ST('M' + P([x + 17, y - 26]) + ' q6,-1 8,-6 M' + P([x - 27, y - 21]) + ' q4,3 8,1 M' + P([x - 5, y - 34]) + ' q5,2 9,-1', L, 1.3, .55);
    if (b > 0) {
      s += [[-18, -12], [18, -12]].map(function (q) { return PRO.rod('M' + P(Q(x, y, q[0], q[1], -3)) + ' L' + P([x + q[0] * .1, y + 21]), 2, '#C9A47A'); }).join('') + PRO.box(x, F, -24, 24, -17, 17, 30, 34, OAKW, { R: 3, f: .8 });
      a = []; for (i = -2; i <= 2; i++) a.push([-21, i * 5.6, 34, 21, i * 5.6, 34]); s += ST(PRO.seg(x, F, a), '#B3936A', .8, .6);
    }
    if (b > 2) {
      s += PRO.shade(x, F, -13, 13, -8, 12, 34, .2) + PRO.box(x, F, -13, 13, -8, 11, 34, 53, { t: '#F3DDB8', l: '#EDD1A4', r: '#CFAA77' }, { R: 1.8, f: 0 }) + faceU(x, F, -8, 53, PRO.door(-9.4, 5, 7.6, 19, '#8FB2DA', { k: 2.6 }) + '<circle cx="-3.4" cy="12.6" r=".7" fill="#FBE3A2"/>' + PRO.glass(2, 5.4, 8, 7.4, '#BFD3EA')) + faceV(x, F, 13, 53, PRO.glass(-3, 5.4, 8, 7.4, '#BFD3EA'));
      s += PRO.roof(x + 1.5, F - .75, 13, 9.5, 53, 11, { top: '#E3A093', side: '#BF7466' }, '#CFAA77', { e: 3.4, th: 3, rows: 4 });
    }
    if (b > 1) { c = Q(x, F, 14, -17, 33); a = [[c[0] - 4, c[1] - 1.4], [c[0] + 3.4, c[1] + 2.2]]; var d = [[a[0][0] - 5, F + 6.4], [a[1][0] - 5, F + 10]], f = function (p, q, t) { return [p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t]; }, rg = ''; for (i = 1; i < 6; i++) rg += 'M' + P(f(a[0], d[0], i / 6)) + ' L' + P(f(a[1], d[1], i / 6)) + ' '; s += PRO.rod(rg, 1.4, '#E2CDAE') + PRO.rod('M' + P(a[0]) + ' L' + P(d[0]) + ' M' + P(a[1]) + ' L' + P(d[1]), 1.9, '#D3B68F'); }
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
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', k = o.tool || 'saw', g = '', i, d, lift = o.open ? 32 : 22;
    if (o.highlight) s += ring(x, F, 37, 22);
    s += counter(x, F, 31, 16, 22, GREENS, OAKW) + faceU(x, F, -14.6, 18, [-26, -8, 10].map(function (u) { return PRO.drawer(u, 3.4, 16, 10, '#BFD9B2', { c: '#5F8455' }); }).join(''));
    if (o.open) s += PRO.shade(x, F, -25, 25, -11, 11, 22, .2) + PRO.box(x, F, -25, 25, 8.4, 11, 28, 46, REDS, { R: 1.2, f: 0 }) + faceU(x, F, 8.4, 46, PRO.rr(-21.6, 3.4, 43, 11, '#F3C7C0', 1.8, .6)) + PRO.box(x, F, -25, 25, -10, 10, 22, 31, REDS, { R: 3, f: 0 }) + PRO.plate(x, F, -22.6, 22.6, -7.8, 7.8, 31, '#66758F', { R: 2, e: .8 });
    // the tool lies flat: u along the bench, v to the back. Each one has a side of 1.6 under it
    var flat = function (pts, f, e, R) { var p = pts.map(function (q) { return Q(x, F, q[0], q[1], lift); }), dn = p.map(function (q) { return [q[0], q[1] - e]; }), dk = PRO.mix(f, '#2B3A5C', .24); return '<path d="' + poly(p, R || .8) + '" fill="' + dk + '" stroke="' + PRO.tone(f) + '" stroke-width="1.2" stroke-linejoin="round"/><path d="' + poly(dn, R || .8) + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width=".7" stroke-linejoin="round"/>'; };
    if (k === 'saw') {
      d = [[-23, 3.4]]; d.push([7, 6]); d.push([7, -4.4]); for (i = 0; i < 10; i++) { d.push([5.4 - i * 2.9, -4.4 + i * .4]); d.push([4 - i * 2.9, -6 + i * .4]); } d.push([-23, -.4]);
      g = PRO.shade(x, F, -21, 21, -5, 5, lift, .16) + flat(d, '#DDE4EE', 1.2, .4) + ST(PRO.seg(x, F, [[-19, 2.4, lift + 1.2, 4, 4.4, lift + 1.2]]), '#FFFFFF', 1.1);
      g += flat([[5.4, 7.6], [15, 8], [21.4, 4.6], [21.4, -5], [16, -7.6], [6.4, -6]], '#E3B27C', 3, 2.6) + '<path d="' + PRO.ringD(x, F, 10.6, 17.4, -3.8, 4, 2.4, lift + 3) + '" fill="' + (o.open ? '#66758F' : '#C9AE86') + '" stroke="#9A7347" stroke-width=".8"/>' + [[8, 4.6], [8, -3]].map(function (q) { var c = Q(x, F, q[0], q[1], lift + 3); return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r=".9" fill="#F6F8FB" stroke="#9A7347" stroke-width=".4"/>'; }).join('');
    } else if (k === 'drill') {
      g = PRO.shade(x, F, -20, 16, -6, 6, lift, .16) + PRO.box(x, F, 2, 9, -11, 2, lift, lift + 5, { t: '#7F8DA8', l: '#66758F', r: '#55637F' }, { R: 2, f: .4 }) + PRO.rod('M' + P(Q(x, F, -24, 3, lift + 4)) + ' L' + P(Q(x, F, -12, 3, lift + 4)), 1.8, '#C3CDDC') + PRO.box(x, F, -14, -8, .4, 5.6, lift + 1, lift + 7, GREY, { R: 1.8, f: .4 }) + PRO.box(x, F, -9, 14, -2, 8, lift, lift + 9, GOLDS, { R: 3.4, f: 1 }) + faceU(x, F, -2, lift + 9, ST('M4,3.6 v3 M7,3.6 v3 M10,3.6 v3', '#A9833F', 1.1) + '<circle cx="-4" cy="4.6" r="1.3" fill="#DC7F74"/>');
    } else if (k === 'lift') {
      d = []; for (i = 0; i < 7; i++) d.push([-18 + i * 6, -5, lift + 2, -18 + i * 6, 5, lift + 2]);
      g = PRO.shade(x, F, -22, 22, -6, 6, lift, .16) + PRO.rod(PRO.seg(x, F, [[-22, 5, lift + 2, 22, 5, lift + 2]]), 2.4, '#D3B68F') + PRO.rod(PRO.seg(x, F, d), 2, '#E9D9BE') + PRO.rod(PRO.seg(x, F, [[-22, -5, lift + 2, 22, -5, lift + 2]]), 2.4, '#D3B68F');
    }
    s += g;
    if (o.open) s += faceU(x, F, -16.2, 22, [[-24, '#8FB2DA'], [4, '#9CC9A0']].map(function (q) { return PRO.rr(q[0], -3, 19, 9.4, '#FFFFFF', 1.8, .8) + ST('M' + (q[0] + 4) + ',1.7 h11', q[1], 2.4); }).join(''));
    if (o.fresh) { var c = Q(x, F, 25, 11, 22); s += PRO.pool(c[0], c[1], 5, .2) + PRO.star(c[0], c[1] - 10.4, 9.2, '#F1CF85') + ST('M' + P([c[0] - 2.8, c[1] - 12]) + ' l1.4,-2.8', '#fff', 1.1, .8); }
    return wrapG('ido-toolbench', s, o);
  }
  G.toolBench = function (x, y) { return { x: x, y: y, a: 40, t: 22, hu: 32, hv: 17 }; };
  // end ToolBench

  // begin CostumeRack
  // CostumeRack: a rail on two feet with up to three costumes. In this course: the records of a model, each with its own data only.
  // o: count (0 to 3: how many costumes hang there), twin (true: two equal red coats hang there), highlight, enter, dim. (x, y) is the middle of the rail; floor at y + 58. Outline G.costumeRack(x, y).
  function CostumeRack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, s = '', m = o.count == null ? 3 : o.count, i, r = function (u) { return PRO.rod('M' + P(Q(x, F, u, 0, 3)) + ' L' + P(Q(x, F, u, 0, 58)), 2.4, '#C3CDDC'); };
    if (o.highlight) s += ring(x, F, 37, 15);
    s += PRO.shade(x, F, -30, 30, -7, 7, 0, .2) + PRO.box(x, F, -32, -28, -9, 9, 0, 3, GREY, { R: 1.8, f: .4 }) + r(-30);
    // a costume on its hanger, seen from the front; its rail point is (0, 0)
    function coat(q, body, trim, kind) {
      var dk = PRO.tone(body), g = PRO.across([[0, PRO.mix(body, '#FFFFFF', .16)], [.55, body], [1, PRO.mix(body, '#2B3A5C', .16)]]), h;
      h = ST('M0,5.4 V2 q0,-1.4 1.4,-1.4', '#66758F', 1.2) + '<defs>' + g.d + '</defs><path d="M-3,6 Q0,7.8 3,6 Q8.6,7 10,11.6 L12.8,24.6 Q13,26.4 11.2,26.6 Q9.4,26.8 9,25.2 L8,20 L9.6,38.4 Q9.6,40 8,40.4 Q0,42 -8,40.4 Q-9.6,40 -9.6,38.4 L-8,20 L-9,25.2 Q-9.4,26.8 -11.2,26.6 Q-13,26.4 -12.8,24.6 L-10,11.6 Q-8.6,7 -3,6 Z" fill="url(#' + g.id + ')" stroke="' + dk + '" stroke-width=".9" stroke-linejoin="round"/>' + ST('M-7.8,14 V20 M7.8,14 V20', dk, .8, .6);
      if (kind === 'pirate') h += ST('M0,8 V41', dk, .9) + ST('M-2.4,8 L-2.4,40.8 M2.4,8 L2.4,40.8', trim, 1.5) + [15, 21, 33].map(function (z) { return '<circle cx="-5" cy="' + z + '" r="1.1" fill="' + trim + '"/><circle cx="5" cy="' + z + '" r="1.1" fill="' + trim + '"/>'; }).join('') + ST('M-8.4,27 H8.4', '#5A4A44', 2.4) + PRO.rr(-2, 25.4, 4, 3.4, trim, .8, .6);
      else if (kind === 'lion') h += '<path d="M-7.6,9.4 q-2.4,3 .6,4.4 q0,3.4 3.4,2.8 q1.6,2.8 4,.6 q3,1.4 3.8,-1.6 q3.6,-.4 2.6,-3.6 q1.6,-3 -1.8,-3.8 q-5,-3 -9.4,-.6 q-2.4,-.2 -3.2,1.8 Z" fill="' + trim + '"' + PRO.line(trim, .8) + '/><ellipse cy="28" rx="5" ry="7.4" fill="#FBEBCB"/>';
      else h += '<path d="M-3,6 Q0,7.8 3,6 Q8,7 9.6,11 Q0,18 -9.6,11 Q-8,7 -3,6 Z" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".7"/>' + ST('M-8.4,25 l2.8,-2.6 2.8,2.6 2.8,-2.6 2.8,2.6 2.8,-2.6 2.8,2.6', trim, 1.4) + ST('M-8.4,37.4 Q0,39.2 8.4,37.4', trim, 2.2);
      s += at(q[0], q[1], h);
    }
    s += PRO.rod('M' + P(Q(x, F, -31, 0, 58)) + ' L' + P(Q(x, F, 31, 0, 58)), 2.8, '#C3CDDC');
    var R = '#CB6A5E', G = '#F1CF85', T = o.twin ? [[R, G, 'pirate'], [R, G, 'pirate']] : [[R, G, 'pirate'], ['#EFCB8E', '#B9835A', 'lion'], ['#BBA9D6', '#FFFFFF', 'queen']];
    for (i = 0; i < Math.min(m, T.length); i++) coat(Q(x, F, o.twin ? -11 + i * 24 : -19 + i * 19, 0, 58), T[i][0], T[i][1], T[i][2]);
    s += PRO.box(x, F, 28, 32, -9, 9, 0, 3, GREY, { R: 1.8, f: .4 }) + r(30) + [-31, 31].map(function (u) { var c = Q(x, F, u, 0, 58); return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="2.3" fill="#EEF2F7" stroke="#66758F" stroke-width=".8"/>'; }).join('');
    return wrapG('ido-costumerack', s, o);
  }
  G.costumeRack = function (x, y) { return { x: x, y: y, a: 36, t: 58, hu: 32, hv: 9 }; };
  // end CostumeRack

  // begin PirateGuest
  // PirateGuest: a man who hires a costume. In this course: the user who waits for an answer.
  // o: pirate (true: a red coat, a black hat and a patch), half (true: the hat and no coat, a wrong mix), skin, hair, face, highlight, enter, dim. (x, y) is the outline top of a Person; feet at y + 40. Outline G.pirateGuest(x, y).
  function PirateGuest(o) {
    o = o || {}; var x = o.x, y = o.y, s, G = '#F1CF85', R = '#CB6A5E', ov = null;
    // the red coat: a gold border, buttons, a belt
    if (o.pirate) ov = '<path d="M-3.4,-62.6 Q-7.6,-61 -8,-55 L-8.2,-42 L-10,-22 Q-10,-20.4 -8.4,-20 Q-3,-18.6 1.4,-19.4 V-60 Z M4.6,-60 V-19.6 Q8,-19.4 10.8,-20.6 Q12,-21 11.8,-22.4 L8.8,-42 L8.4,-55 Q7.6,-61 5.2,-62.6 Z" fill="' + R + '"' + PRO.line(R, .8) + ' stroke-linejoin="round"/>' + ST('M1,-59.6 V-20 M5,-59.6 V-20.2', G, 1.3) + '<circle cx="-1.6" cy="-53" r=".9" fill="' + G + '"/><circle cx="-1.6" cy="-48" r=".9" fill="' + G + '"/>' + ST('M-8,-41 Q.4,-39.4 8.6,-41', '#5A4A44', 2.4) + PRO.rr(1, -42, 4, 3.6, G, .8, .7);
    s = D.Person({ x: x, y: y, shirt: o.pirate ? R : 'blue', skin: o.skin || 'light', hair: o.hair || '#9E663B', face: o.face || 'left', hold: 'none', hat: o.pirate || o.half ? 'pirate' : null, patch: o.pirate, over: ov, highlight: o.highlight });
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
