/* iso-objects d23d701c18d6: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- JVM Workbench · more things for the lesson stage: the stories of io, gen and cap1 ----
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

  // a person with the feet at p, k times the usual size; a name: "over" a thing needs no person at the back edge
  function man(p, o, k) {
    k = k || 1; var a = Object.assign({ shirt: 'blue', skin: 'mid', hair: '#3A2F2B', face: 'left', hold: 'none' }, o); delete a.highlight; delete a.enter; delete a.dim; delete a.id; a.x = p[0]; a.y = p[1] - 40;
    return '<g transform="translate(' + P(p) + ') scale(' + k + ') translate(' + P([-p[0], -p[1]]) + ')">' + D.Person(a) + '</g>';
  }
  // the options of a person that a thing passes on
  function who(o, d) { var r = {}; ['shirt', 'skin', 'hair', 'bun', 'glasses', 'face', 'sad'].forEach(function (k) { var v = o[k] != null ? o[k] : (d || {})[k]; if (v != null) r[k] = v; }); return r; }
  // thing: a small piece of fruit or a different thing; its middle is at p, r is about its half width
  function thing(p, kind, r) {
    r = r || 6; var x = p[0], y = p[1], s = '', k = n(r);
    if (kind === 'apple') s = dot(p, r, '#D86557', 1.2) + '<path d="M' + P([x, y - r + 1]) + ' q0,-4 3,-5" fill="none" stroke="#7A6048" stroke-width="1" stroke-linecap="round"/><path d="M' + P([x + 1, y - r]) + ' q5,-5 7,-1 q-3,3 -7,1 Z" fill="#86AC68" stroke="#607C63" stroke-width="0.6"/>';
    else if (kind === 'lemon') s = '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(r * 1.2) + '" ry="' + n(r * .8) + '" transform="rotate(-18 ' + P(p) + ')" fill="#F3D36A" stroke="#9E9368" stroke-width="0.74"/>';
    else if (kind === 'pear') s = '<path d="M' + P([x, y - r * 1.3]) + ' q' + n(r * .7) + ',' + n(r * .5) + ' ' + n(r) + ',' + n(r * 1.4) + ' q0,' + n(r) + ' -' + k + ',' + k + ' q-' + k + ',0 -' + k + ',-' + k + ' q' + n(r * .3) + ',-' + n(r * .9) + ' ' + k + ',-' + n(r * 1.4) + ' Z" fill="#AFCD81" stroke="#788F71" stroke-width="0.74"/>';
    else if (kind === 'note') s = '<path d="' + poly([[x - r * 1.1, y - r * .9], [x + r, y - r * 1.1], [x + r * 1.1, y + r * .8], [x - r, y + r]]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"/>' + line([[x - r * .6, y - r * .3], [x + r * .6, y - r * .4]], 1.1) + line([[x - r * .5, y + r * .4], [x + r * .5, y + r * .3]], 1.1);
    else if (kind === 'hammer') s = rod([[x - r, y + r], [x + r * .6, y - r * .6]], 2.2, '#CFA170') + rod([[x - r * .2, y - r * 1.3], [x + r * 1.3, y + r * .2]], 3.8, '#A9B2C4');
    else if (kind === 'stone') s = '<path d="M' + P([x - r, y + r * .6]) + ' l' + n(r * .4) + ',-' + n(r * 1.2) + ' l' + n(r * .9) + ',-' + n(r * .3) + ' l' + n(r * .7) + ',' + n(r * .8) + ' l0,' + n(r * .8) + ' Z" fill="#a7adb8" stroke="#737D91" stroke-width="0.74" stroke-linejoin="round"/>';
    else if (kind === 'brown') s = dot(p, r, '#A07349', 1.2) + dot([x - r * .3, y + r * .1], r * .3, '#774F31', .3);
    else if (kind === 'empty') s = '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + k + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-dasharray="3 2.4"/>';
    return s;
  }
  // s at k times its size, about the floor point (x, F)
  function scaled(x, F, k, s) { return '<g transform="translate(' + P([x, F]) + ') scale(' + k + ') translate(' + P([-x, -F]) + ')">' + s + '</g>'; }
  function rect(x, y, w, h, f, o) { o = o || {}; return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (o.r == null ? 1.6 : o.r) + '" fill="' + f + '" stroke="' + (o.s || PRO.tone(f)) + '" stroke-width="' + (o.w ? n(o.w * .85) : .85) + '"' + NS + '/>'; }
  function flat(x, y, hu, hv, f, st) { return '<path d="' + PRO.ringD(x, y, -hu, hu, -hv, hv, PRO.rad(-hu, hu, -hv, hv) * .7, 0) + '" fill="' + f + '" stroke="' + (st || PRO.tone(f)) + '" stroke-width=".9" stroke-linejoin="round"/>'; }
  function dot(p, r, f, w) { return '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="' + r + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="' + n(.62 * (w || 1.1)) + '"/>'; }
  function line(a, w, c) { return '<path d="M' + a.map(P).join(' L') + '" fill="none" stroke="' + (c || '#6E7F9F') + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; }
  // ---- small parts in the approved look ----
  // a drawing on the front face of a block (local x = u, y goes down from the top edge), and on its right face (local x = v)
  function onL(x, y, hv, g) { return '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>'; }
  function onR(x, y, hu, g) { return '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')">' + g + '</g>'; }
  // a rod, a leg or a cable with a body: points on the screen or a path, its width, its colour
  function rod(a, w, c) {
    var d = typeof a === 'string' ? a : 'M' + a.map(P).join(' L'), q = '<path d="' + d + '" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke="';
    return q + PRO.tone(c) + '" stroke-width="' + n(w + 1.5) + '"/>' + q + c + '" stroke-width="' + n(w) + '"/>' + (w > 1.5 ? q + PRO.mix(c, '#FFFFFF', .55) + '" stroke-width="' + n(w * .3) + '" transform="translate(' + n(-w * .16) + ' ' + n(-w * .14) + ')"/>' : '');
  }
  // an open box in a front face: its back, its left side and its floor. d: how deep, c: the colour of the wood round it
  function nook(x, y, w, h, d, c, r) {
    var K = function (k) { return PRO.mix(c, '#3F4358', k); };
    return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r == null ? 1.4 : r) + '" fill="' + K(.42) + '"/><path d="M' + n(x + .4) + ',' + n(y + .6) + ' h' + n(d - .4) + ' v' + n(h - d) + ' l' + n(-d + .4) + ',' + n(d - 1) + ' Z" fill="' + K(.54) + '"/><path d="M' + n(x + .8) + ',' + n(y + h - .4) + ' l' + n(d - .6) + ',' + n(-d + .4) + ' h' + n(w - d - .4) + ' v' + n(d - .6) + ' Z" fill="' + K(.2) + '"/><rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r == null ? 1.4 : r) + '" fill="none" stroke="' + K(.5) + '" stroke-width=".8"/>';
  }
  // a line round the front of a block at the height z, between two boards. R comes from PRO.rad
  function slit(x, F, hu, hv, z, c) { var d = 'M' + PRO.frontD(x, F, -hu, hu, -hv, hv, PRO.rad(-hu, hu, -hv, hv), z), e = 'M' + PRO.frontD(x, F, -hu, hu, -hv, hv, PRO.rad(-hu, hu, -hv, hv), z - 1); return PRO.stroke(d, PRO.tone(c), .9, .7) + PRO.stroke(e, '#FFFFFF', .7, .35); }
  // a lamp: with a glow when it is on
  function bulb(x, y, r, on, c) { c = on ? c || '#F6B646' : c || '#C3C8D2'; return (on ? '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + n(r * 2.1) + '" fill="' + c + '" opacity=".28"/>' : '') + dot([x, y], r, c, 1.3) + '<circle cx="' + n(x - r * .3) + '" cy="' + n(y - r * .32) + '" r="' + n(r * .28) + '" fill="#fff" fill-opacity=".75"/>'; }
  // the open inside of a block; (x, y): the middle of its top face
  function hole(x, y, hu, hv, dz, c) { var R = PRO.rad(-hu, hu, -hv, hv) * .8; return PRO.well(x, y, -hu, hu, -hv, hv, 0, dz, R, PRO.mix(c, '#3F4358', .34), PRO.mix(c, '#3F4358', .16)) + '<path d="' + PRO.ringD(x, y, -hu, hu, -hv, hv, R, 0) + '" fill="none"' + PRO.line(c, .9) + '/>'; }
  // a board that is fixed on a front face, for a word; F: the floor, v: the place of the face, z0 to z1: its height
  function sign(x, F, u0, u1, v, z0, z1, t, c, size) { var f = c || '#FFFFFF', m = { t: PRO.mix(f, '#FFFFFF', .5), l: f, r: PRO.mix(f, '#7486A6', .28) }; return PRO.box(x, F, u0, u1, v - 1.6, v + 2.4, z0, z1, m, { R: 1.3, f: .5 }) + (PRO.far(f) < 12 ? onL(x, F - z1, -v + 1.6, '<rect x="' + n(u0 + 1.6) + '" y="1.4" width="' + n(u1 - u0 - 3.2) + '" height="' + n(z1 - z0 - 2.6) + '" rx="1.4" fill="#FFFFFF"/>') : '') + (t ? onL(x, F - z1, -v + 1.6, txt((u0 + u1) / 2, (z1 - z0) / 2 + (size || 13.4) * .35, t, size || 13.4, { weight: 800, max: u1 - u0 - 5 })) : ''); }
  // a person who sits, at a small size: the head and the shoulders, no face; p: the middle of the seat on the screen
  function bust(p, shirt, hair, k, skin) {
    var c = skin || '#D9A987', sh = PRO.tone(shirt);
    return '<g transform="translate(' + P(p) + ') scale(' + (k || 1) + ')"><path d="M-6,0 Q-6.4,-11.4 -1.8,-12.2 H1.8 Q6.4,-11.4 6,0 Q0,2.6 -6,0 Z" fill="' + shirt + '" stroke="' + sh + '" stroke-width=".8"/><path d="M3,.8 Q3.6,-6 2.4,-9" fill="none" stroke="' + sh + '" stroke-width=".6" stroke-opacity=".6"/><path d="M-1.5,-15 h3 v3.4 q-1.5,1.4 -3,0 Z" fill="' + PRO.mix(c, '#5A3A2A', .22) + '"/><ellipse cy="-18" rx="3.5" ry="4.3" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width=".5"/><path d="M-3.9,-16.6 Q-5,-23.4 .4,-23.4 Q4.6,-23.2 3.9,-19.2 Q.4,-19 -1.4,-20.4 Q-2.2,-18.6 -2.4,-16 Z" fill="' + hair + '" stroke="' + PRO.tone(hair) + '" stroke-width=".5"/></g>';
  }
  // the light and dark tones of a flat colour, for PRO.box and PRO.run
  function ton(c) { return { t: PRO.mix(c, '#FFFFFF', .4), l: c, m: c, r: PRO.mix(c, '#2B3A5C', .18), d: PRO.mix(c, '#2B3A5C', .18) }; }
  var LAMP = '#FAD579', DARKLAMP = '#b9b2a6', GREEN = { top: '#D1E9BC', side: '#96BE83' }, BLUE = { top: '#cde0f5', side: '#92B3D9' }, STEEL = { top: '#e6e9ef', side: '#b9c0ca' }, RED = { top: '#E38176', side: '#AD5348' }, SAND = { top: '#F2CE8F', side: '#C28C45' };

  // begin LightWall
  // LightWall: a wall with fifteen boxes and a lamp over each box. In this course: a selector and the sockets that it watches.
  // o: lit (a list of boxes, 0 to 14, from the upper left: the lamp is on), kind ('post' default: boxes with letters | 'cabin': doors of cabins),
  //    highlight, enter, dim. Its front is along U. (x, y) is the top edge; floor at y + 76. Outline G.lightWall(x, y).
  function LightWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 4, h = 76, s = '', g = '', i, lit = o.lit || [], cab = o.kind === 'cabin';
    if (o.highlight) s += ring(x, y + h, hu + 7, 17);
    s += prism(x, y, hu, hv, h, cab ? { top: '#f4f8fb', side: '#AAC5E7' } : WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 15; i++) {
      var cx = -31.2 + (i % 5) * 15.6, cy = 5 + Math.floor(i / 5) * 23.2, on = lit.indexOf(i) >= 0;
      if (cab) g += rect(cx - 6, cy + 6.4, 12, 14.4, '#F7FAFD') + '<path d="M' + n(cx - 3.6) + ',' + n(cy + 9.4) + ' h7.2 M' + n(cx - 3.6) + ',' + n(cy + 11.4) + ' h7.2" stroke="#A9B9D2" stroke-width=".8" stroke-linecap="round"/><circle cx="' + n(cx + 3.6) + '" cy="' + n(cy + 15) + '" r="1.1" fill="#6E86AB"/>';
      else g += nook(cx - 6, cy + 6.4, 12, 14.4, 3, WOOD.side) + (on ? rect(cx - 2.8, cy + 12.2, 8, 5.4, '#FFFFFF', { r: .7 }) + '<path d="M' + n(cx - 2.6) + ',' + n(cy + 12.5) + ' l3.8,2.8 l3.8,-2.8" fill="none" stroke="#8F9CB4" stroke-width=".7"/>' : '');
      g += bulb(cx, cy + 1.8, 2.6, on);
    }
    return wrapG('ido-lightwall', s + onL(x, y, hv, g), o);
  }
  G.lightWall = function (x, y) { return { x: x, y: y, a: 50, t: 76, hu: 42, hv: 6 }; };
  // end LightWall

  // begin ClerkRow
  // ClerkRow: clerks who stand side by side at small counters. In this course: the platform threads of a server, one for each customer.
  // o: n (0 to 8 clerks), idle (true: all of them wait, with a clock over each head), highlight, enter, dim.
  // (x, y) is the middle, 46 px over the floor. Outline G.clerkRow(x, y).
  function ClerkRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = o.n == null ? 4 : o.n, i, p, c, SH = ['green', 'green', 'green', 'green'], SK = ['light', 'deep', 'mid', 'light', 'mid', 'deep', 'light', 'mid'], HA = ['#3A2F2B', '#2B2523', '#9E663B', '#8a8f99', '#593A26', '#2B2523', '#D3A658', '#3A2F2B'];
    if (o.highlight) s += ring(x, F, 45, 27);
    for (i = 0; i < m; i++) {
      p = Q(x, F, (i % 4) * 22 - 33, i < 4 && m > 4 ? 15 : m > 4 ? -13 : 3); c = Q(p[0], p[1], 0, -8);
      s += man(p, { shirt: SH[i % 4], skin: SK[i], hair: HA[i], bun: i % 3 === 1 }, .72);
      s += prism(c[0], c[1] - 12.4, 7.4, 3, 12.4, WOOD) + onL(c[0], c[1] - 12.4, 3, rect(-5.4, 3, 10.8, 7.4, '#E3CDAA', { r: 1 })) + PRO.box(c[0], c[1], -8.6, 8.6, -4.2, 4, 12.2, 14.4, ton('#E2CBA6'), { R: 1.4, f: .8 });
      if (o.idle) s += dot([p[0] + 12, p[1] - 47], 5, '#fff', 1.2) + line([[p[0] + 12, p[1] - 50], [p[0] + 12, p[1] - 47], [p[0] + 14.4, p[1] - 46]], 1);
    }
    return wrapG('ido-clerkrow', scaled(x, F, .84, s), o);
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
    s += PRO.shade(x, y + 28, -hu, hu, -hv, hv, 0, .16);
    [[-hu + 5, hv - 3], [hu - 5, hv - 3], [-hu + 5, -hv + 3], [hu - 5, -hv + 3]].forEach(function (q) { var e = Q(x, y + 8, q[0], q[1]); s += prism(e[0], e[1], 2.6, 2.6, 20, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 9, { top: '#d3dbe6', side: '#9fabbb' }, { shadow: false });
    function at(k) { return Q(x, y, -38.5 + (k % 8) * 11, k < 8 ? 7 : -7); }
    for (i = 0; i < 16; i++) { c = at(i); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="5.2" ry="2.8" fill="#97A4B9" stroke="#74839D" stroke-width="0.6"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + .8) + '" rx="4" ry="1.7" fill="#B4BFCF"/>'; }
    for (i = 0; i < 16; i++) { if (!((i >= a && i < b) || (i >= t[0] && i < t[1]))) continue; c = at(i); var f = o.bad ? '#B9B4AB' : i % 3 ? '#F7EAD6' : '#EFCDA6'; s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 5) + '" rx="4.5" ry="5.9" fill="' + f + '"' + PRO.line(PRO.mix(f, '#B08A60', .3), .7) + '/><ellipse cx="' + n(c[0] - 1.4) + '" cy="' + n(c[1] - 7.4) + '" rx="1.2" ry="1.9" fill="#fff" fill-opacity=".7"/>'; }
    if (o.mark != null) { c = o.mark > 15 ? Q(x, y, 49, -7) : at(o.mark); s += rod([[c[0], c[1] + 1], [c[0], c[1] - 25]], 1.6, '#A9B2C4') + '<path d="' + poly([[c[0] + .8, c[1] - 26], [c[0] + 13, c[1] - 21.5], [c[0] + .8, c[1] - 17]]) + '" fill="#D56157"' + PRO.line('#D56157', .8) + '/>'; }
    return wrapG('ido-eggtray', s, o);
  }
  G.eggTray = function (x, y) { return { x: x, y: y, a: 56, t: 28, hu: 45, hv: 15 }; };
  // end EggTray

  // begin HenHouse
  // HenHouse: three small hen houses in a row, with a lamp on each roof. In this course: the channels that a selector watches.
  // o: lit (a list, 0 to 2: the lamp is on, eggs are ready), eggs (true: eggs in front of each lit house), shut (true: the farm gate in front is closed), highlight, enter, dim.
  // Long along U. (x, y) is the edge of the roofs; floor at y + 44. Outline G.henHouse(x, y).
  function HenHouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', i, c, lit = o.lit || [], M = ['#D2766B', '#E4B768', '#8DBB7E'];
    if (o.highlight) s += ring(x, F, 49, 20);
    for (i = 0; i < 3; i++) {
      c = Q(x, F, -31 + i * 31, 0); var on = lit.indexOf(i) >= 0;
      s += prism(c[0], c[1] - 24, 10.4, 9.6, 24, { top: '#F3E2C0', side: '#DCC094' }, { sdy: 3 });
      s += PRO.roof(c[0], c[1], 10.4, 9.6, 24, 11, { top: PRO.mix(M[i], '#FFFFFF', .28), side: M[i] }, '#CDB187', { e: 2.6, th: 2.8, rows: 4 });
      s += onL(c[0], c[1] - 24, 9.6, '<path d="M-5.6,21.4 v-8 a5.2,5.2 0 0 1 10.4,0 v8 Z" fill="#F3E5CB" stroke="#A89474" stroke-width=".7"/><path d="M-4.2,21.4 v-7.8 a3.8,3.8 0 0 1 7.6,0 v7.8 Z" fill="#7A6A58"/><path d="M-4.2,21.4 l2.4,-2.4 h5.2 v2.4 Z" fill="#B59E7C"/>');
      var l = Q(c[0], c[1] - 45, 0, 0);
      s += rod([[l[0], l[1] + 7], l], 1.4, '#A9B2C4') + bulb(l[0], l[1] - 1, 4.4, on);
      if (on && o.eggs !== false) [[-4, -17], [4, -17]].forEach(function (q) { var e = Q(c[0], c[1], q[0], q[1]); s += '<ellipse cx="' + n(e[0]) + '" cy="' + n(e[1] - 3) + '" rx="3.6" ry="4.6" fill="#F9EFE0" stroke="#B3A48E" stroke-width="0.7"/>'; });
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
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', m = o.mat || BLUE, f = o.fill || 0, i, c, b = Q(x, F, -13, 0), cab = Q(x, F, 30, 0), W = function (u) { var w = Q(x, F, u, -14.6, 6.2); return PRO.wheel(w[0], w[1], 6, {}); };
    if (o.highlight) s += ring(x, F, 49, 22);
    s += PRO.shade(x, F, -43, 43, -14, 14, 0, .3) + PRO.box(x, F, -42, 40, -9, 11, 6, 11, { t: '#A9B2C4', l: '#8D99AF', r: '#74829C' }, { R: 2 });
    s += PRO.box(x, F, -43, 17, -14, 14, 10, 15, { t: '#E9ECF2', l: '#C3CBD8', r: '#A6B1C4' }, { R: 3 });
    var back = Q(b[0], b[1] - 12, 0, 12.6);
    s += prism(back[0], back[1] - 14, 30, 1.4, 11, m, { shadow: false }) + prism(Q(b[0], b[1], 28.6, 0)[0], Q(b[0], b[1], 28.6, 0)[1] - 30, 1.4, 13, 15, m, { shadow: false });
    if (o.load === 'plank') for (i = 0; i < f; i++) { c = Q(b[0], b[1] - 20 - i * 5.4, -2, .4); s += prism(c[0], c[1], 25.6, 8.5, 4.8, i % 2 ? WOOD : { top: '#F3DCB4', side: '#CBA878' }, { shadow: false }); }
    else for (i = 0; i < f; i++) {
      c = Q(b[0], b[1] - 15, -22 + i * 13.4, 0);
      s += prism(c[0], c[1] - 13, 5.8, 8.6, 13, o.load === 'egg' ? { top: '#d3dbe6', side: '#9fabbb' } : [WOOD, BLUE, WOOD, GREEN][i], { shadow: false });
      if (o.load === 'egg') [-5, 0, 5].forEach(function (v) { var e = Q(c[0], c[1] - 13, 0, v); s += '<ellipse cx="' + n(e[0]) + '" cy="' + n(e[1] - 2.6) + '" rx="3" ry="3.9" fill="#F9EFE0" stroke="#B3A48E" stroke-width="0.6"/>'; });
      else s += line([Q(c[0], c[1] - 13, 0, 8), Q(c[0], c[1] - 13, 0, -8)], 2, '#C79F6C');
    }
    var fr = Q(b[0], b[1] - 14, 0, -12.8); s += prism(fr[0], fr[1] - 8, 30, 1.4, 9, m, { shadow: false }) + onL(fr[0], fr[1] - 8, 1.4, '<path d="M-10,2 v5 M10,2 v5" stroke="' + PRO.tone('#7FA0C8') + '" stroke-opacity=".5" stroke-width=".9" stroke-linecap="round"/>');
    if (o.shut) s += onL(fr[0], fr[1] - 8, 1.4, rect(-11, -2.4, 22, 12.4, '#D56157') + '<path d="M-6,3.8 h12" stroke="#fff" stroke-width="3" stroke-linecap="round"/>');
    s += prism(cab[0], cab[1] - 34, 12, 14, 27, m, { shadow: false }) + PRO.box(cab[0], cab[1], -12.4, 13.4, -14.4, 14.4, 6, 10, { t: '#D9DFEA', l: '#B4BECE', r: '#98A4B9' }, { R: 5, f: .8 });
    s += onL(cab[0], cab[1] - 34, 14, PRO.glass2(-6.4, 4.4, 12.4, 9.6, '#C3D9EC', { bar: 0, sill: 0 }) + '<path d="M-6.6,16.4 h12.8 M3.2,18.6 h2.6" stroke="' + PRO.tone('#7FA0C8') + '" stroke-opacity=".55" stroke-width=".9" stroke-linecap="round" fill="none"/>');
    s += onR(cab[0], cab[1] - 34, 12, PRO.glass2(-9.4, 4, 18.8, 11, '#C3D9EC', { bar: 0, sill: 0 }) + rect(-9.4, 19.4, 4.6, 3, '#FFF4D2', { r: 1.2 }) + rect(4.8, 19.4, 4.6, 3, '#FFF4D2', { r: 1.2 }) + '<path d="M-2.6,20 h5.2 M-2.6,21.8 h5.2" stroke="#5F7391" stroke-width=".9" stroke-linecap="round"/>');
    s += [-32, 3, 31].map(W).join('');
    return wrapG('ido-loadtruck', scaled(x, F, 0.88, s), o);
  }
  G.loadTruck = function (x, y) { return { x: x, y: y, a: 44, t: 36, hu: 38, hv: 13 }; };
  // end LoadTruck

  // begin StationRow
  // StationRow: a long table with four stations: open the box, read the letter, wrap, repair. In this course: the handlers of a channel pipeline.
  // o: at (0 to 3: the doll lies at this station), doll ('hurt' | 'good'), late (true: the wrap station is after the repair station), signs (true: new signs on the stations), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 26. Outline G.stationRow(x, y).
  function StationRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 58, hv = 13, s = '', i, c, C = ['#F5C79E', '#bcd3ef', '#C5E0B6', '#D9CBEE'];
    if (o.highlight) s += ring(x, y + 26, hu + 7, hv + 8);
    s += prism(x, y + 4, hu - 1.6, hv - 1.4, 22, WOOD) + PRO.box(x, y + 26, -hu, hu, -hv, hv, 21.6, 26, { t: '#F0E2CC', l: '#DDC4A0', r: '#C2A77F' }, { R: 4.6 });
    var g = ''; for (i = 0; i < 4; i++) {
      var gx = -39.6 + i * 26.4, late = o.late && i === 3; g += rect(gx - 11, 6.4, 22, 16.4, o.signs ? '#fff8d8' : C[i], late ? { s: '#B24838', w: 2 } : {});
      g += '<g transform="translate(0 1)">' + [ '<path d="M' + (gx - 6) + ',11 l6,-3 l6,3 v7 h-12 Z" fill="#DCC09A" stroke="#93806A" stroke-width=".7" stroke-linejoin="round"/><path d="M' + (gx - 6) + ',11 h12 M' + gx + ',11 v2.6" stroke="#93806A" stroke-width=".7"/>',
        rect(gx - 6, 9, 12, 9, '#fff', { r: .8 }) + '<path d="M' + (gx - 5.6) + ',9.4 l5.6,4.8 l5.6,-4.8" fill="none" stroke="#8F9CB4" stroke-width=".8" stroke-linejoin="round"/>',
        '<path d="M' + (gx - 6) + ',18 l11,-10" stroke="#8894AC" stroke-width="1.5" stroke-linecap="round"/><path d="M' + (gx + 4) + ',9 q5,6 -3,9 q-6,2 -5,-3" fill="none" stroke="#C2564B" stroke-width="1.1" stroke-linecap="round"/>',
        rect(gx - 6, 9, 12, 9, '#F2C0CC', { r: .8 }) + '<path d="M' + gx + ',9 v9" stroke="#D56157" stroke-width="1.8"/><path d="M' + gx + ',9 q-5,-4 -1,-4 q1,1 1,4 q0,-3 1,-4 q4,0 -1,4" fill="#D56157" stroke="#8A535A" stroke-width=".6"/>' ][o.late ? [0, 1, 2, 3][i] : [0, 1, 3, 2][i]] + '</g>';
    }
    s += onL(x, y, hv - 1.4, g);
    for (i = 1; i < 4; i++) s += line([Q(x, y, -58 + i * 29, hv - 2.4), Q(x, y, -58 + i * 29, -hv + 2.4)], .9, '#C3A67E');
    if (o.at != null) { c = Q(x, y, -43.5 + o.at * 29, 0); s += doll(c, o.doll === 'good', .82); }
    return wrapG('ido-stationrow', scaled(x, y + 26, 0.88, s), o);
  }
  // a doll that sits at p: with a patch and one arm (hurt), or whole
  function doll(p, good, k) {
    var x = p[0], y = p[1], s = '', B = '#F7DAC2', H = '#D9B069', L = function (a) { return rod(a, 3, B); };
    s += PRO.shade(x, y + 1, -9, 9, -6, 6, 0, .16) + L([[x - 4, y - 2], [x - 9, y + 2]]) + L([[x + 4, y - 2], [x + 9, y + 2]]);
    s += '<path d="' + poly([[x - 2.6, y - 18], [x + 2.6, y - 18], [x + 9.4, y - 2], [x, y], [x - 9.4, y - 2]], 2.4) + '" fill="#E691A5"' + PRO.line('#E691A5', .8) + '/><path d="M' + P([x - 7, y - 4.4]) + ' q7,2.6 14,0" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1" stroke-linecap="round"/>';
    s += L([[x - 4, y - 13], [x - 11, y - 8]]) + L(good ? [[x + 4, y - 13], [x + 11, y - 8]] : [[x + 12, y + 5], [x + 18, y + 2]]);
    s += dot([x - 8, y - 22], 3.8, H) + dot([x + 8, y - 22], 3.8, H) + dot([x, y - 23], 7.8, B) + '<path d="M' + P([x - 7.9, y - 23.4]) + ' a7.9,7.9 0 0 1 15.8,0 q-7.9,-4 -15.8,0 Z" fill="' + H + '"' + PRO.line(H, .7) + '/>' + '<circle cx="' + n(x - 2.6) + '" cy="' + n(y - 21.6) + '" r=".8" fill="#6B5A48"/><circle cx="' + n(x + 2.6) + '" cy="' + n(y - 21.6) + '" r=".8" fill="#6B5A48"/>';
    s += '<path d="M' + P([x - 2.2, good ? y - 19 : y - 18]) + ' q2.2,' + (good ? 1.8 : -1.8) + ' 4.4,0" fill="none" stroke="#9A6E5A" stroke-width=".7" stroke-linecap="round"/>';
    return '<g transform="translate(' + P(p) + ') scale(' + (k || 1) + ') translate(' + P([-x, -y]) + ')">' + s + '</g>';
  }
  G.stationRow = function (x, y) { return { x: x, y: y, a: 58, t: 26, hu: 51, hv: 12 }; };
  // end StationRow

  // begin DollShelf
  // DollShelf: a bench with dolls that wait. In this course: the channels of one event loop.
  // o: n (0 to 4 dolls), good (true: they are whole), parts (true: the first doll is in pieces, in two open parcels), box (true: one very large box, with no end), highlight, enter, dim.
  // Long along U. (x, y) is 10 px over the bench; floor at y + 30. Outline G.dollShelf(x, y).
  function DollShelf(o) {
    o = o || {}; var x = o.x, y = o.y + 10, hu = 46, hv = 11, s = '', i, c, m = o.n == null ? 3 : o.n, B = '#F7DAC2', H = '#D9B069';
    if (o.highlight) s += ring(x, y + 20, hu + 4, hv + 4);
    s += prism(x, y, hu, hv, 20, o.mat || BLUE, { sdy: 4, sw: 1.5 }) + PRO.stroke('M' + PRO.frontD(x, y + 20, -hu, hu, -hv, hv, PRO.rad(-hu, hu, -hv, hv), 14.6), '#FFFFFF', .9, .45) + onL(x, y, hv, [-27, 0, 27].map(function (u) { return '<path d="M' + (u - 9) + ',11.4 h18" stroke="#fff" stroke-opacity=".4" stroke-width="4" stroke-linecap="round"/>'; }).join(''));
    if (o.box) { c = Q(x, y, 0, 1); s += prism(c[0], c[1] - 36, 38, 9, 36, WOOD, { shadow: false }) + onL(c[0], c[1] - 36, 9, '<path d="M-30,9 h22 M-30,16 h60 M-30,23 h60 M-30,30 h60" stroke="#A48A66" stroke-width="1.1" stroke-dasharray="7 4" stroke-linecap="round"/>'); }
    else if (o.parts) [-24, 2, 27].forEach(function (u, j) {
      c = Q(x, y, u, 0); s += prism(c[0], c[1] - 11, 10, 7.6, 11, WOOD, { shadow: false }) + hole(c[0], c[1] - 11, 8.2, 6, 5, WOOD.side);
      if (j === 0) s += dot([c[0], c[1] - 17], 6.6, B) + '<path d="M' + P([c[0] - 6.7, c[1] - 17.6]) + ' a6.7,6.7 0 0 1 13.4,0 q-6.7,-3.8 -13.4,0 Z" fill="' + H + '"' + PRO.line(H, .7) + '/>';
      if (j === 1) s += '<path d="' + poly([[c[0] - 2.4, c[1] - 24], [c[0] + 2.4, c[1] - 24], [c[0] + 7.4, c[1] - 11], [c[0], c[1] - 9], [c[0] - 7.4, c[1] - 11]], 2) + '" fill="#E691A5"' + PRO.line('#E691A5', .8) + '/>';
      if (j === 2) s += rod([[c[0] - 4, c[1] - 11], [c[0] - 5, c[1] - 21]], 2.8, B) + rod([[c[0] + 4, c[1] - 10], [c[0] + 5, c[1] - 19]], 2.8, B);
    });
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
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 14, h = 80, F = y + h, s = '', g = '', i, j, l = (o.lift || 0), R = PRO.rad(-hu, hu, -hv, hv), k = '#D9A68C';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    s += PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 1.4, hv + 1.4, 0, 2.6, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: R + 1.2, f: .8 }) + PRO.shade(x, F, -hu, hu, -hv, hv, 0, .28) + PRO.box(x, F, -hu, hu, -hv, hv, 2, h - 3, { t: '#F2D9C9', l: '#DDB09A', r: '#C08F79' }, { f: 0 });
    for (i = 1; i < 5; i++) s += PRO.groove(x, F, -hu, hu, -hv, hv, R, h - 2.4 - i * 14.6, '#A0705C');
    for (i = 0; i < 5; i++) for (j = 0; j < 2; j++) if (i < 4 || !j) g += PRO.glass2(-20.6 + j * 13.6, 5.6 + i * 14.6, 9, 9, o.home && i === 0 ? '#FFD873' : '#B9CADF', { bar: 0 });
    g += PRO.door(-7.4, 64.6, 9.4, 77.4, '#A06F55') + '<circle cx="-.2" cy="71.6" r=".7" fill="#F1D9AD"/>';
    g += '<rect x="7" y="4" width="13.6" height="73.4" rx="1.8" fill="#E9EEF5" stroke="#8F9CB4" stroke-width=".9"/><rect x="8.6" y="5.4" width="10.4" height="70.6" rx="1" fill="#C5CFDD"/>';
    var ly = 63.4 - l * 13; g += '<path d="M13.8,5.6 V' + n(ly) + '" stroke="#7D8AA3" stroke-width=".9"/>' + rect(8, ly, 11.6, 12, '#F5F0E6', { r: 1.2 }) + (o.box ? rect(10, ly + 4, 7.6, 6.8, '#DCC09A', { r: .7 }) + '<path d="M13.8,' + n(ly + 4.2) + ' v6.4" stroke="#B08A60" stroke-width="1.2"/>' : '<path d="M13.8,' + n(ly + 1.6) + ' v8.8" stroke="#B9B3A4" stroke-width=".8"/>');
    s += onL(x, y, hv, g) + onR(x, y, hu, [0, 1, 2, 3, 4].map(function (q) { return PRO.glass2(-4.6, 5.6 + q * 14.6, 9.2, 9, '#A9BCD4', { bar: 0 }); }).join(''));
    s += PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 1.4, hv + 1.4, h - 3.4, h, { t: '#F6E6DA', l: k, r: '#BE8B74' }, { R: R + 1.2, f: .8 }) + PRO.well(x, y, -hu + 1.6, hu - 1.6, -hv + 1.6, hv - 1.6, 0, 2.4, 4, '#C99A84', '#F0E4DA');
    return wrapG('ido-towerflat', s, o);
  }
  G.towerFlat = function (x, y) { return { x: x, y: y, a: 41, t: 80, hu: 27, hv: 14 }; };
  // end TowerFlat

  // begin CrateStack
  // CrateStack: blue crates that a company lends, in three stacks. In this course: the memory of the allocator, which comes back when the count is 0.
  // o: n (0 to 9 crates on the stacks, default 9), highlight, enter, dim. Empty places have a dashed line.
  // (x, y) is the middle; floor at y + 34. Outline G.crateStack(x, y).
  function CrateStack(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', m = o.n == null ? 9 : o.n, i, c, k, B = { top: '#ABCDF0', side: '#7C9FCB' };
    if (o.highlight) s += ring(x, F, 43, 20);
    s += PRO.shade(x, F, -38, 38, -15, 15, 0, .14) + PRO.box(x, F, -38, 38, -15, 15, 0, 1.4, { t: '#F1E8DA', l: '#D9CBB4', r: '#C3B499' }, { R: 5, f: .4 });
    for (k = 0; k < 3; k++) {
      c = Q(x, F - 1.4, -24 + k * 24, 0); s += '<path d="' + PRO.ringD(c[0], c[1], -9.5, 9.5, -11, 11, 3, 0) + '" fill="none" stroke="#B7A98F" stroke-width="1" stroke-dasharray="3.4 2.8"/>';
      for (i = 0; i < 3; i++) if (i * 3 + k < m) s += prism(c[0], c[1] - 13 - i * 13, 9.2, 10.6, 13, B, { shadow: false }) + (i * 3 + k + 3 >= m || i === 2 ? hole(c[0], c[1] - 13 - i * 13, 7, 8.4, 5, B.side) : '') + onL(c[0], c[1] - 13 - i * 13, 10.6, nook(-4, 3.6, 8, 3.6, 1, B.side, 1.6));
    }
    return wrapG('ido-cratestack', s, o);
  }
  G.crateStack = function (x, y) { return { x: x, y: y, a: 50, t: 34, hu: 38, hv: 15 }; };
  // end CrateStack

  // begin TubeDesk
  // TubeDesk: a desk of a store with a clerk, drawers and a mail tube that goes up. In this course: a verticle with its fields and its one event loop.
  // o: sign (8 characters at most), count (a short number on the paper on the desk), capsule (true: a capsule is in the tube), nobody (true: no clerk), and the options of a person, highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 28. Outline G.tubeDesk(x, y).
  function TubeDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 13, s = '', c, g, F = y + 28, M = o.mat || { top: '#FFFFFF', side: '#D3AC74' };
    if (o.highlight) s += ring(x, y + 28, hu + 8, hv + 10);
    s += PRO.cyl(x, F, 24, 8, 4.6, 26, 92, { t: '#EAF5FA', l: '#D3E8F2', r: '#A9CBDD' }, { in: '#9DBFD2' });
    if (o.capsule) s += PRO.cyl(x, F, 24, 8, 4, 54, 68, ton('#D2766B'));
    s += [34, 86].map(function (z) { return PRO.cyl(x, F, 24, 8, 5.2, z, z + 2.6, { t: '#C9D1DF', l: '#B4BECE', r: '#8D99AF' }); }).join('');
    if (!o.nobody) s += man([x - 4, y + 22], who(o, { shirt: 'purple' }), .92);
    s += prism(x, y + 3.6, hu - 1.4, hv - 1.2, 24.4, M) + PRO.box(x, F, -hu, hu, -hv, hv, 24.2, 28, { t: '#F8F9FB', l: '#DDE3EC', r: '#BCC7D7' }, { R: 5 });
    g = ''; [0, 1].forEach(function (r) { [0, 1].forEach(function (k) { if (r === 0 && o.sign) return; g += PRO.drawer(-25 + k * 25.6, 6 + r * 10.4, 24.4, 8.8, '#F1DDB8', { c: '#A08560' }); }); });
    if (o.sign) g += rect(-25, 5.4, 50, 10.8, '#fff') + txt(0, 15, o.sign, 12.6, { weight: 800, max: 46 });
    s += onL(x, y, hv - 1.2, g);
    if (o.count != null) { c = Q(x, y, -15, -1); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect rx="1.8" x="-13" y="-9" width="26" height="18" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.8"/><path d="M-9,-4 h18 M-9,0 h18 M-9,4 h11" stroke="#A9B4C8" stroke-width="1.1" stroke-linecap="round"/></g>'; }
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
    c = Q(x, F, 0, 16); s += prism(c[0], c[1] - 52, 36, 2.4, 52, { top: '#f4f1ec', side: '#D6DCE4' }) + PRO.box(c[0], c[1], -36.6, 36.6, -3.4, 2.4, 0, 4, { t: '#C9D1DF', l: '#B4BECE', r: '#98A4B9' }, { R: 1.4, f: .6 });
    var g = rect(-33, 7.4, 66, 3.4, '#A9B4C6', { r: 1.7 }); for (i = 0; i < 4; i++) g += i < m ? rect(-29 + i * 15.6, 8.6, 11, 14, '#FAD5B1') + '<path d="M' + (-27 + i * 15.6) + ',13.6 h7 M' + (-27 + i * 15.6) + ',17.4 h5" stroke="#B08D68" stroke-width=".9" stroke-linecap="round"/>' : '<path d="M' + (-23.5 + i * 15.6) + ',9.4 v3.4 q0,1.8 -1.8,1.6" fill="none" stroke="#6E7F9F" stroke-width="1.3" stroke-linecap="round"/>';
    s += onL(c[0], c[1] - 52, 2.4, g);
    for (i = 0; i < 4; i++) { var p = Q(x, F, -28 + i * 19, 2); s += man(p, { shirt: i < b ? 'orange' : { top: '#e6e9ef', side: '#b9c0ca', round: '#d3d9e1' }, skin: SK[i], hair: ['#3A2F2B', '#9E663B', '#2B2523', '#8a8f99'][i], face: 'left', bun: i === 1 }, .76); if (i < b) { var t = Q(x, F, -28 + i * 19, -8); s += prism(t[0], t[1] - 15, 7.4, 4, 15, WOOD, { shadow: false }) + flat(t[0], t[1] - 15, 4.6, 2.6, '#FAD5B1'); } }
    return wrapG('ido-workerbench', scaled(x, F, .94, s), o);
  }
  G.workerBench = function (x, y) { return { x: x, y: y, a: 50, t: 44, hu: 37, hv: 19 }; };
  // end WorkerBench

  // begin DentChair
  // DentChair: a dentist's chair with a patient and a lamp. In this course: the IO thread and the request that it works on.
  // o: empty (true: nobody sits in it), sad (default true: a hurt tooth, with a cloth), mat, light (true: the lamp is on), and the skin and hair of the patient, highlight, enter, dim.
  // Long along U. (x, y) is 46 px over the floor. Outline G.dentChair(x, y).
  function DentChair(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = ton(o.mat ? o.mat.side || o.mat : '#7DBBB4'), c, d;
    if (o.highlight) s += ring(x, F, 38, 24);
    s += PRO.shade(x, F, -20, 24, -13, 13, 0, .28) + PRO.box(x, F, -20, 24, -13, 13, 0, 3.4, { t: '#EEF1F6', l: '#C9D1DF', r: '#A9B4C6' }, { R: 6, f: 1 });
    d = Q(x, F, -20, 11); s += rod([[d[0], d[1] - 3], [d[0], d[1] - 68], [d[0] + 5, d[1] - 74], [d[0] + 24, d[1] - 77]], 2.6, '#D9DFEA') + (o.light ? '<path d="M' + P([d[0] + 18, d[1] - 71]) + ' l-11,28 h36 l-9,-28 Z" fill="' + LAMP + '" opacity=".3"/>' : '') + '<ellipse cx="' + n(d[0] + 26) + '" cy="' + n(d[1] - 74.4) + '" rx="10" ry="5" fill="#C9D1DF" stroke="#8F9CB4" stroke-width=".9"/><ellipse cx="' + n(d[0] + 26) + '" cy="' + n(d[1] - 72.6) + '" rx="7.6" ry="3.2" fill="' + (o.light ? '#FFE9AE' : '#F6F8FB') + '" stroke="#A9B4C8" stroke-width=".6"/>';
    s += PRO.cyl(x, F, 0, 0, 4.6, 3, 22, { t: '#D9DFEA', l: '#C9D1DF', r: '#98A4B9' });
    s += PRO.run(x, F, 'v', [[-28, 58, 3], [-23, 59, 3], [-9, 28, 2], [-15, 23, 4]], -9, 9, m, 3);
    s += PRO.run(x, F, 'v', [[-15, 21, 4], [-14, 28, 4], [9, 28, 6], [24, 15, 3], [21.4, 11, 2], [7, 21, 4]], -9.4, 9.4, m, 3) + PRO.box(x, F, 16, 28, -9, 9, 8, 11.6, m, { R: 3 });
    if (!o.empty) {
      c = Q(x, F, -9, 1, 29); s += '<g transform="rotate(-17 ' + P(c) + ')">' + D.Person({ x: c[0], y: c[1] - 26.6, sit: true, shirt: o.shirt || '#E9BE7C', skin: o.skin || 'light', hair: o.hair || '#9E663B' }) + (o.sad !== false ? '<g transform="translate(' + P([c[0], c[1] + 13.4]) + ') scale(.74) translate(0 14)">' + PRO.wear('M-1.6,-81.2 Q-2.8,-73 .8,-64.8 L4.2,-64.8 Q.6,-73 1.8,-81.2 Z', '#FFFFFF') + PRO.wear('M.2,-80.6 L-3.8,-84.8 L-.6,-85.2 L.4,-82.6 L2.6,-85.6 L4.6,-84.2 Z', '#FFFFFF') + '</g>' : '') + '</g>';
    }
    s += PRO.box(x, F, -14, 4, -11.4, -9, 31, 34, { t: '#EEF1F6', l: '#C9D1DF', r: '#A9B4C6' }, { R: 1.1, f: .5 });
    return wrapG('ido-dentchair', s, o);
  }
  G.dentChair = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 26, hv: 14 }; };
  // end DentChair

  // begin BackRooms
  // BackRooms: four small rooms in a row, each with a chair. In this course: the worker threads, or virtual threads when the helpers are pale.
  // o: busy (0 to 4 rooms with a patient and a helper), light (true: the helpers are pale), highlight, enter, dim.
  // Long along U, open to the front. (x, y) is the top edge of the walls; floor at y + 50. Outline G.backRooms(x, y).
  function BackRooms(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 50, s = '', i, c, b = o.busy || 0, W = { top: '#F7F8FA', side: '#DCE2EA' }, SK = ['light', 'deep', 'mid', 'light'], T = { top: '#B9DFDA', side: '#7DBBB4' };
    if (o.highlight) s += ring(x, F + 7, 51, 21);
    s += PRO.shade(x, F + 3, -43, 43, -13, 15, 0, .24) + PRO.box(x, F, -44, 44, -14, 14, -PRO.base(44, 14), 0, { t: '#F1E8DA', l: '#D9CBB4', r: '#C3B499' }, { R: 4, f: .8 });
    c = Q(x, F, 0, 12); s += prism(c[0], c[1] - 40, 42, 1.6, 40, W, { shadow: false });
    for (i = 0; i < 4; i++) {
      c = Q(x, F, -42 + i * 21, 0); s += prism(c[0] + .6, c[1] - 17.4, 1.3, 11.4, 17, W, { shadow: false });
      s += onL(Q(x, F, 0, 10.4)[0], Q(x, F, 0, 10.4)[1] - 40, 0, rect(-36.4 + i * 21, 8, 9, 7, '#C9DDEC', { r: 1 }));
      c = Q(x, F, -31 + i * 21, 0);
      if (i < b) s += man(Q(c[0], c[1], -1, 7), { shirt: o.light ? '#C9D6E6' : 'green', skin: SK[i], hair: o.light ? '#b9c0ca' : '#3A2F2B', face: 'right' }, .66);
      c = Q(c[0], c[1], 1, -4); s += PRO.box(c[0], c[1], -5.6, 5.6, 2.4, 4.6, 0, 19, ton('#7DBBB4'), { R: 1.1 }) + prism(c[0], c[1] - 9, 5.6, 4.6, 9, T, { shadow: false });
      if (i < b) s += bust([c[0] + 1, c[1] - 9], ['#EBC58A', '#E9A9BA', '#A9C7EA', '#C7B5E2'][i], ['#5A4636', '#2B2523', '#9E663B', '#8a8f99'][i], .86, ['#E9C3A3', '#D9A987', '#E9C3A3', '#9C6C4C'][i]);
    }
    c = Q(x, F, 42, 0); s += prism(c[0], c[1] - 17.4, 1.3, 11.4, 17, W, { shadow: false });
    return wrapG('ido-backrooms', s, o);
  }
  G.backRooms = function (x, y) { return { x: x, y: y, a: 54, t: 50, hu: 42, hv: 13 }; };
  // end BackRooms

  // begin RuleCard
  // RuleCard: a large paper card with a coloured band and a word, on a foot. In this course: the label of an endpoint or of a handler: its return type, its annotation, its superclass.
  // o: word (8 characters at most), tone ('green' default | 'red' | 'blue' | 'grey'), stamp (true: a round stamp on it, an annotation), lines (0 to 3), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 54. Outline G.ruleCard(x, y).
  function RuleCard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, C = { green: '#98CE93', red: '#E38176', blue: '#92B3D9', grey: '#c9c2b6' }[o.tone || 'green'], l = o.lines == null ? 2 : o.lines;
    if (o.highlight) s += ring(x, y + 54, 35, 15);
    var b = Q(x, y + 50, 0, 0); s += prism(b[0], b[1], 18, 8, 4, 'slab', { sdy: 3 });
    s += PRO.shade(x, y + 50, -26, 26, -2, 2, 0, .2) + prism(x, y, 27, 2, 50, PAPER, { shadow: false });
    g = rect(-24.4, 3, 48.8, 15.4, C, { r: 2 }) + txt(0, 15.2, o.word || '', 13, { weight: 800, max: 45 });
    for (i = 0; i < l; i++) g += '<path d="M-21,' + (26 + i * 8) + ' h' + [40, 32, 24][i] + '" stroke="#B4BFD0" stroke-width="1.8" stroke-linecap="round"/>';
    if (o.stamp) g += '<circle cx="13" cy="35" r="9.6" fill="#F6D3CD" fill-opacity=".6" stroke="#C2564B" stroke-width="1.8"/><circle cx="13" cy="35" r="6" fill="none" stroke="#C2564B" stroke-width=".9"/><path d="M9.8,35 l2.4,2.6 l4.4,-5" fill="none" stroke="#C2564B" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>';
    return wrapG('ido-rulecard', s + onL(x, y, 2, g), o);
  }
  G.ruleCard = function (x, y) { return { x: x, y: y, a: 32, t: 54, hu: 27, hv: 4 }; };
  // end RuleCard

  // begin PlankPile
  // PlankPile: a pile of fresh planks with a tree trunk behind it. In this course: the file on the disk, whose bytes go out as they are.
  // o: n (0 to 5 layers, default 5), highlight, enter, dim.
  // Long along U. (x, y) is the top of a full pile; floor at y + 36. Outline G.plankPile(x, y).
  function PlankPile(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', i, m = o.n == null ? 5 : o.n, c, k, L = '#B28A58';
    if (o.highlight) s += ring(x, F, 43, 23);
    s += PRO.shade(x, F, -34, 36, -13, 14, 0, m ? .3 : .12);
    [-24, 24].forEach(function (u) { c = Q(x, F, u, 0); s += prism(c[0], c[1] - 5, 3, 14, 5, WOOD, { shadow: false }); });
    for (i = 0; i < m; i++) s += PRO.box(x, F, -36 + (i % 2), 36 - (i % 2) * .6, -13, 13, 5 + i * 6, 11 + i * 6, { t: '#F1DCB8', l: i % 2 ? '#DDB986' : '#D6AF79', r: i % 2 ? '#C09A68' : '#B99160' }, { R: 1.8, f: 1 }) + onR(x, F - 11 - i * 6, 36 - (i % 2) * .6, '<path d="M-6.4,1.4 v4 M0,1.4 v4 M6.4,1.4 v4" stroke="' + L + '" stroke-width=".9" stroke-linecap="round"/><path d="M-11,3.6 q1.4,-1.6 2.8,0 M-4.6,3.8 q1.4,-1.6 2.8,0 M1.8,3.6 q1.4,-1.6 2.8,0 M8.2,3.8 q1.4,-1.6 2.8,0" fill="none" stroke="' + L + '" stroke-opacity=".6" stroke-width=".7"/>') + onL(x, F - 11 - i * 6, 13, '<path d="M' + (-26 + (i * 17) % 23) + ',3.4 h16 M' + (4 + (i * 11) % 13) + ',2.6 h12" stroke="' + L + '" stroke-opacity=".5" stroke-width=".7" stroke-linecap="round"/>');
    if (m) for (k = -1; k < 2; k++) s += line([Q(x, F - 5 - m * 6, -34, k * 6.4), Q(x, F - 5 - m * 6, 34, k * 6.4)], .9, L);
    return wrapG('ido-plankpile', s, o);
  }
  G.plankPile = function (x, y) { return { x: x, y: y, a: 47, t: 36, hu: 36, hv: 14 }; };
  // end PlankPile

  // begin PlankSlide
  // PlankSlide: a wooden slide with a motor, high at the left and low at the right. In this course: transferTo, which moves the bytes past your program.
  // o: planks (0 to 3 planks on it), motor ('petrol' default: orange | 'electric': blue | 'none'), stop (true: a red bar across the end), highlight, enter, dim.
  // Long along U. (x, y) is 46 px over the floor. Outline G.plankSlide(x, y).
  function PlankSlide(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', k, c, hi = 50, lo = 13, U = 40, V = 9, W = { t: '#F6E2C0', m: '#E0BF8E', d: '#C49C68' };
    function z(u) { return hi + (lo - hi) * (u + U) / (2 * U); }
    function bar(u0, u1, v0, v1, a, b, m, r) { return PRO.run(x, F, 'v', [[u0, z(u0) + a, r], [u0, z(u0) + b, r], [u1, z(u1) + b, r], [u1, z(u1) + a, r]], v0, v1, m, r); }
    function leg(u, v) { return PRO.box(x, F, u - 1.6, u + 1.6, v - 1.6, v + 1.6, 0, z(u) - 1, { t: '#E0C096', l: '#CFA877', r: '#B28A5A' }, { R: 1, f: 0 }); }
    if (o.highlight) s += ring(x, F, 48, 18);
    s += PRO.shade(x, F, -34, 40, -9, 10, 0, .2) + leg(-31, 7) + leg(14, 7) + rod([Q(x, F, -29.6, 7, 10), Q(x, F, 12.6, 7, 10)], 1.8, '#CFA877');
    s += bar(-U, U, V, V + 2, -4, 7.4, W, 1.6) + bar(-U + 1, U - 1, -V, V, -2.6, 0, W, .8);
    for (k = 0; k < (o.planks || 0); k++) s += bar(-30 + k * 24, -13 + k * 24, -4.6, 4.6, .4, 4.4, { t: '#E9C48E', m: '#CFA36A', d: '#B2854E' }, .8);
    s += leg(-31, -8) + leg(14, -8) + rod([Q(x, F, -29.6, -8, 10), Q(x, F, 12.6, -8, 10)], 1.8, '#CFA877');
    s += bar(-U, U, -V - 2, -V, -4, 7.4, W, 1.6);
    if (o.stop) s += rod([Q(x, F, U - 1, -V - 1, z(U) + 11), Q(x, F, U - 1, V + 1, z(U) + 11)], 4.4, '#D2766B');
    if (o.motor !== 'none') { c = Q(x, F, -8, -21); var M = o.motor === 'electric' ? { top: '#ABCDF0', side: '#7C9FCB' } : { top: '#F2C493', side: '#DB955F' }; s += prism(c[0], c[1] - 14, 11, 6.6, 14, M) + onL(c[0], c[1] - 14, 6.6, '<circle cx="-1.6" cy="7.4" r="4.4" fill="#F6F8FB" stroke="#8F9CB4" stroke-width=".9"/><circle cx="-1.6" cy="7.4" r="1.3" fill="#8F9CB4"/><path d="M5.4,5 h2.6 M5.4,7.4 h2.6 M5.4,9.8 h2.6" stroke="' + PRO.tone(M.side) + '" stroke-width=".9" stroke-linecap="round"/>') + PRO.cyl(c[0], c[1], -5, 0, 1.6, 14, 19, { t: '#C9D1DF', l: '#B4BECE', r: '#8D99AF' }); }
    return wrapG('ido-plankslide', s, o);
  }
  G.plankSlide = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 32, hv: 13 }; };
  // end PlankSlide

  // begin SawTable
  // SawTable: a long table with four round saws. In this course: a service that permits four calls at the same moment.
  // o: busy (0 to 4 saws with a plank), hot (true: smoke, too many at the same time), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 24. Outline G.sawTable(x, y).
  function SawTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, j, c, b = o.busy || 0, F = y + 24, g = '', teeth = 'M-9,0', a, f = o.hot ? '#E38176' : '#E4E9F1';
    for (j = 0; j <= 12; j++) { a = Math.PI * (1 - j / 12); teeth += ' L' + n(Math.cos(a) * 8.2) + ',' + n(-Math.sin(a) * 8.2) + (j < 12 ? ' L' + n(Math.cos(a - .06) * 9.6) + ',' + n(-Math.sin(a - .06) * 9.6) : ''); }
    if (o.highlight) s += ring(x, y + 24, 44, 24);
    s += prism(x, y + 4, 35.4, 12.6, 20, { top: '#DCE2EB', side: '#A3AFC2' }) + PRO.box(x, F, -37, 37, -14, 14, 20, 24, { t: '#EDF0F5', l: '#C9D1DF', r: '#A6B1C4' }, { R: 5 });
    for (i = 0; i < 4; i++) g += rect(-27.6 + i * 14.4, 7.4, 12, 11, '#B9C3D2', { r: 1.4 }) + bulb(-24.4 + i * 14.4, 11, 1.6, i < b, i < b ? '#79B889' : '#D9DFEA') + '<path d="M' + n(-21 + i * 14.4) + ',11 h3.4 M' + n(-25.4 + i * 14.4) + ',15 h7.8" stroke="#8592AA" stroke-width=".9" stroke-linecap="round"/>';
    s += onL(x, y, 12.6, g);
    for (i = 0; i < 4; i++) {
      c = Q(x, y, -27 + i * 18, 0);
      if (i < b) s += PRO.box(c[0], c[1], -4.6, 4.6, .6, 13, 0, 3, { t: '#F4DCB2', l: '#D9B27E', r: '#C09764' }, { R: 1, f: .5 });
      s += line([Q(c[0], c[1], 0, -10.4), Q(c[0], c[1], 0, 10.4)], 1.8, '#8D99AF');
      s += '<g transform="matrix(1 -.5 0 1 ' + P(c) + ')"><path d="' + teeth + ' Z" fill="' + PRO.mix(f, '#2B3A5C', .2) + '" transform="translate(.9 .5)"/><path d="' + teeth + ' Z" fill="' + f + '"' + PRO.line(PRO.mix(f, '#6E7F9F', .3), .8) + '/><path d="M-2.6,0 a2.6,2.6 0 0 1 5.2,0 Z" fill="#8D99AF"/><path d="M-5.8,-1.4 a6,6 0 0 1 3.4,-4" fill="none" stroke="#fff" stroke-width="1" stroke-linecap="round" stroke-opacity=".9"/></g>';
      if (i < b) s += PRO.box(c[0], c[1], -4.6, 4.6, -13, -.6, 0, 3, { t: '#F4DCB2', l: '#D9B27E', r: '#C09764' }, { R: 1, f: .5 });
      if (o.hot) s += '<path d="M' + P([c[0], c[1] - 14]) + ' q-6,-7 0,-13 q6,-6 0,-12" fill="none" stroke="#B3B4BF" stroke-width="3.4" opacity=".7" stroke-linecap="round"/>';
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
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 18, s = '', i, c, g = '', F = y + 30, R = PRO.rad(-hu, hu, -hv, hv), L = o.goods || [], M = o.steel ? { top: '#dfe4ec', side: '#A3AFC2' } : o.old ? { top: '#C6A47F', side: '#A17C56' } : { top: '#EFD0A2', side: '#D3A66F' }, T = { white: '#FFFFFF', green: '#C2E5B8', blue: '#b9d6f3', red: '#F3B6AD', grey: '#d3d0ca' }[o.tone || 'white'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 30, M) + hole(x, y, hu - 3, hv - 3, 9, M.side);
    if (!o.steel) s += slit(x, F, hu, hv, 20, M.side) + slit(x, F, hu, hv, 10, M.side);
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, y, -16 + (i % 3) * 16, i < 3 ? 6.4 : -5.4); s += thing([c[0], c[1] - 3], L[i], 6.4); }
    if (o.label != null) g += rect(-23, 5.4, 46, 18.6, T, { r: 2 }) + (o.label === '' ? '<path d="M-15,18 h30" stroke="#8F9CB4" stroke-width="1.4" stroke-linecap="round"/>' : txt(0, 19.4, o.label, 13.4, { weight: 800, max: 42 }));
    else if (!o.steel) g += '<rect x="-7" y="12.4" width="14" height="4.6" rx="2.3" fill="' + PRO.mix(M.side, '#3F4358', .45) + '"/>';
    if (!o.steel) g += [-20.6, 20.6].map(function (u) { return o.label != null ? '' : [5.4, 15, 25].map(function (q) { return '<circle cx="' + u + '" cy="' + q + '" r=".9" fill="' + PRO.tone(M.side) + '"/>'; }).join(''); }).join('');
    s += onL(x, y, hv, g);
    if (o.steel) { c = Q(x, y, 25.4, 14.4); s += (o.bell ? dot([c[0], c[1] - 9], 10, '#F3B6AD', .01) : '') + rod([[c[0], c[1]], [c[0], c[1] - 6]], 2, '#C9D1DF') + bulb(c[0], c[1] - 9, 4.4, o.bell, o.bell ? '#D86557' : null); }
    return wrapG('ido-fruitcrate', s, o);
  }
  G.fruitCrate = function (x, y) { return { x: x, y: y, a: 43, t: 30, hu: 29, hv: 18 }; };
  // end FruitCrate

  // begin SignDoor
  // SignDoor: a doorway with one or two signs over it, and with a lamp. In this course: the compiler, and a sign is a bound.
  // o: signs (a list of 0 to 2 words, 8 characters at most), state ('open' default | 'stop': a red bar and a red lamp | 'go': a green lamp), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 78. Outline G.signDoor(x, y).
  function SignDoor(o) {
    o = o || {}; var x = o.x, y = o.y, h = 78, hu = 29, hv = 4, s = '', g = '', S = o.signs || [], st = o.state || 'open', K = '#C99E6E';
    if (o.highlight) s += ring(x, y + h, hu + 8, 17);
    s += prism(x, y, hu, hv, h, { top: '#FFFFFF', side: '#D9C7AC' });
    g += '<path d="M-18.6,77.4 V34 q0,-2 2,-2 h29.2 q2,0 2,2 v43.4 Z" fill="#F3EADB" stroke="#A89474" stroke-width=".9"/><path d="M-15.6,77.4 V36.4 q0,-1.4 1.4,-1.4 h24.4 q1.4,0 1.4,1.4 v41 Z" fill="' + (st === 'stop' ? '#A98960' : '#7C8BA5') + '"/>';
    if (st === 'stop') g += rect(-12.6, 38.4, 21.2, 14.6, '#B4946B') + rect(-12.6, 62, 21.2, 13, '#B4946B') + '<circle cx="8.4" cy="59.6" r="1.2" fill="#F1D9AD"/><path d="M-16.4,57.4 h28.8" stroke="#8A535A" stroke-width="7" stroke-linecap="round"/><path d="M-16.4,57.4 h28.8" stroke="#E38176" stroke-width="5.4" stroke-linecap="round"/><path d="M-15.6,56 h27" stroke="#fff" stroke-opacity=".5" stroke-width="1" stroke-linecap="round"/>';
    else g += '<path d="M-15.6,77.4 l6,-6 h21.2 v6 Z" fill="#C9BFB0"/><path d="M-9.6,71.4 V35" stroke="#66758F" stroke-width=".8"/><path d="' + poly([[-15.4, 35.4], [-4.4, 40.6], [-4.4, 82.4], [-15.4, 77.2]], 1.8) + '" fill="' + K + '"' + PRO.line(K, .9) + '/><path d="' + poly([[-4.4, 40.6], [-3, 39.6], [-3, 81.4], [-4.4, 82.4]], .4) + '" fill="' + PRO.mix(K, '#FFFFFF', .4) + '"' + PRO.line(K, .7) + '/><path d="' + poly([[-13, 40.2], [-6.8, 43.2], [-6.8, 57], [-13, 54]], 1) + ' ' + poly([[-13, 59], [-6.8, 62], [-6.8, 76], [-13, 73]], 1) + '" fill="' + PRO.mix(K, '#FFFFFF', .22) + '"' + PRO.line(K, .6) + '/><circle cx="-6" cy="60.2" r="1" fill="#F6E3B8"' + PRO.line(K, .6) + '/>';
    S.forEach(function (w, i) { g += rect(-26, 3 + i * 14.6, 52, 13.6, i ? '#b9d6f3' : '#C2E5B8', { r: 2 }) + txt(0, 14.4 + i * 14.6, w, 13.4, { weight: 800, max: 48 }); });
    g += bulb(21.2, 44, 3.6, st === 'stop' || st === 'go', st === 'stop' ? '#E38176' : st === 'go' ? '#79B889' : null) + rect(18, 52, 6.4, 9, '#EEF1F6', { r: 1.2 }) + '<path d="M19.6,54.4 h3.2 M19.6,56.4 h3.2 M19.6,58.4 h3.2" stroke="#A9B4C8" stroke-width=".7" stroke-linecap="round"/>';
    return wrapG('ido-signdoor', s + onL(x, y, hv, g), o);
  }
  G.signDoor = function (x, y) { return { x: x, y: y, a: 36, t: 78, hu: 29, hv: 6 }; };
  // end SignDoor

  // begin PairScale
  // PairScale: a pair of scales on a table, with two plates. In this course: the body of a function, which compares two values.
  // o: left, right (a thing of FruitCrate, or nothing), low ('left' | 'right': the heavy side), card (a short word on the table), highlight, enter, dim.
  // (x, y) is 34 px over the table top; floor at y + 62. Outline G.pairScale(x, y).
  function PairScale(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', T = y + 36, F = y + 62, d = o.low === 'left' ? 7 : o.low === 'right' ? -7 : 0, l, r, B = '#DDB968';
    if (o.highlight) s += ring(x, F, 37, 25);
    s += PRO.shade(x, F, -28, 28, -14, 14, 0, .2);
    [[-24, 11], [24, 11], [-24, -11], [24, -11]].forEach(function (p) { var c = Q(x, F, p[0], p[1]); s += prism(c[0], c[1] - 22, 2.6, 2.6, 22, WOOD, { shadow: false }); });
    s += prism(x, T, 30, 16, 5, WOOD, { shadow: false });
    if (o.card) s += sign(x, F, -23, 23, -16, 13, 28, o.card);
    s += PRO.shade(x, T, -8, 8, -6, 6, 0, .2) + prism(x, T - 4, 8, 6, 4, STEEL, { shadow: false }) + rod([[x, T - 5], [x, y - 7]], 3, '#C3CBD8');
    l = [x - 25, y - 8 - 12.5 + d]; r = [x + 25, y - 8 + 12.5 - d]; l[1] += 7; r[1] -= 7; s += rod([l, r], 2.6, B) + bulb(x, y - 8, 3.2, false, B);
    [[l, o.left], [r, o.right]].forEach(function (q) {
      var c = [q[0][0], q[0][1] + 21], e = [n(c[0]), n(c[1])]; s += line([q[0], [c[0] - 11.4, c[1]]], .9, '#94A0B6') + line([q[0], [c[0] + 11.4, c[1]]], .9, '#94A0B6') + dot(q[0], 1.6, B);
      s += '<path d="M' + n(e[0] - 12.5) + ',' + e[1] + ' q2,7.4 12.5,7.4 q10.5,0 12.5,-7.4 Z" fill="#B9C3D2" stroke="#8F9CB4" stroke-width=".9" stroke-linejoin="round"/><ellipse cx="' + e[0] + '" cy="' + e[1] + '" rx="12.5" ry="4.8" fill="#EDF0F5" stroke="#8F9CB4" stroke-width=".9"/><ellipse cx="' + e[0] + '" cy="' + n(e[1] + .6) + '" rx="9.6" ry="3.2" fill="#D3DAE5"/>' + (q[1] ? thing([c[0], c[1] - 5.4], q[1], 7) : '');
    });
    return wrapG('ido-pairscale', s, o);
  }
  G.pairScale = function (x, y) { return { x: x, y: y, a: 42, t: 62, hu: 30, hv: 16 }; };
  // end PairScale

  // begin CrateRack
  // CrateRack: a store shelf with six small crates, each with a label. In this course: the many types that one generic class gives, or the code that still has no type argument.
  // o: labels (a list of six: 'apple' | 'lemon' | 'pear' | 'note' | '' a white label with nothing | null no label), lost (a list of places with a red label), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 68. Outline G.crateRack(x, y).
  function CrateRack(o) {
    o = o || {}; var x = o.x, y = o.y, h = 68, hu = 36, hv = 10, s = '', g = '', i, L = o.labels || ['apple', 'lemon', 'pear', 'apple', 'note', 'lemon'], C = { apple: '#F3B6AD', lemon: '#F9E6A6', pear: '#D0E5BB', note: '#FFFFFF' }, B = { apple: '#D86557', lemon: '#F3D36A', pear: '#AFCD81' }, K = '#C79F6E';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, h, { top: '#E9CFAB', side: K });
    for (i = 0; i < 6; i++) {
      var cx = -20.8 + (i % 3) * 20.8, cy = 5 + Math.floor(i / 3) * 30, w = L[i];
      g += nook(cx - 9.6, cy, 19.2, 27, 4, K) + rect(cx - 8.4, cy + 9.4, 16.8, 16.4, '#E3BC88', { r: 1.4 }) + '<path d="M' + n(cx - 7.4) + ',' + n(cy + 11) + ' h14.8" stroke="#fff" stroke-opacity=".55" stroke-width=".9" stroke-linecap="round"/>';
      if (w !== null && w !== undefined) g += rect(cx - 6.6, cy + 13, 13.2, 9.8, o.lost && o.lost.indexOf(i) >= 0 ? '#E38176' : C[w] || '#FFFFFF', { r: 1.2 });
      if (B[w]) g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 17.9) + '" r="3.1" fill="' + B[w] + '"' + PRO.line(B[w], .7) + '/>'; else if (w === 'note') g += '<path d="M' + n(cx - 4) + ',' + n(cy + 16.4) + ' h8 m-8,3.2 h5.4" stroke="#A9B4C8" stroke-width="1.1" stroke-linecap="round"/>';
    }
    return wrapG('ido-craterack', s + onL(x, y, hv, g), o);
  }
  G.crateRack = function (x, y) { return { x: x, y: y, a: 46, t: 68, hu: 36, hv: 10 }; };
  // end CrateRack

  // begin FruitMachine
  // FruitMachine: a tall machine with a lever and a window, which gives one fruit. In this course: a producer, a type that only gives values out.
  // o: goods (a list of up to 6 behind the window), sign (8 characters at most), out (a thing in the tray), slot (true: an open slot on its front, marked red), key (true: a small door at its side is open), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 82. Outline G.fruitMachine(x, y).
  function FruitMachine(o) {
    o = o || {}; var x = o.x, y = o.y, h = 82, F = y + h, hu = 23, hv = 15, s = '', g = '', i, L = o.goods || ['apple', 'apple', 'apple', 'apple', 'apple', 'apple'], c, K = '#CB7467';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, { top: '#F3B6AD', side: K }) + sign(x, F, -21, 21, -hv, 65, 80, o.sign || '', '#FFFFFF');
    if (!o.sign) s += onL(x, y, hv + 1.6, '<path d="M-12,7.4 h24 M-7,11.4 h14" stroke="#E0A59C" stroke-width="2" stroke-linecap="round"/>');
    g += PRO.glass2(-17.4, 19.6, 26, 34.6, '#D9E9F3', { bar: 0, sill: 0 }) + '<path d="M-15.6,36.4 h22.4 M-15.6,52 h22.4" stroke="#A9BCD0" stroke-width="1.4" stroke-linecap="round"/>' + nook(-17.4, 59, 26, 16, 4, K, 2);
    g += o.slot ? nook(11.4, 44, 6.6, 10, 2, K, 1) + '<rect x="9.8" y="42" width="9.8" height="14" rx="2.2" fill="none" stroke="#B24838" stroke-width="1.5"/>' : rect(11.6, 45, 6, 9, '#EBC2BB', { r: 1.2 }) + '<path d="M14.6,47 v4.4" stroke="#9A5B52" stroke-width="1.2" stroke-linecap="round"/>';
    s += onL(x, y, hv, g);
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, y, -12.6 + (i % 3) * 8.2, -hv); s += thing([c[0], c[1] + 31.4 + Math.floor(i / 3) * 15.6], L[i], 3.9); }
    if (o.out) { c = Q(x, y, -4, -hv); s += thing([c[0], c[1] + 69], o.out, 5.6); }
    c = Q(x, y, 14.6, -hv); s += dot([c[0], c[1] + 31], 2.8, '#D9DFEA') + rod([[c[0], c[1] + 31], [c[0] + 5, c[1] + 22]], 2, '#D9DFEA') + bulb(c[0] + 5.8, c[1] + 20, 3.6, false, '#F0C95F');
    if (o.key) s += onR(x, y, hu, nook(-7, 30, 14, 26, 3, K, 1.6) + '<path d="' + poly([[7, 30], [13, 24], [13, 52], [7, 56]], 1.2) + '" fill="#E3998D"' + PRO.line(K, .9) + '/>');
    return wrapG('ido-fruitmachine', s, o);
  }
  G.fruitMachine = function (x, y) { return { x: x, y: y, a: 38, t: 82, hu: 23, hv: 15 }; };
  // end FruitMachine

  // begin CompostBox
  // CompostBox: a green box for old fruit, with an open lid. In this course: a consumer, a type that only takes values in.
  // o: sign (8 characters at most), goods (a list of up to 3 on the top), tone ('green' default | 'blue' | 'grey'), hole (true: an open door at the bottom, marked red), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 44. Outline G.compostBox(x, y).
  function CompostBox(o) {
    o = o || {}; var x = o.x, y = o.y, h = 44, F = y + h, hu = 24, hv = 17, s = '', i, c, L = o.goods || [], M = { green: { top: '#D0E5BB', side: '#8DB072' }, blue: { top: '#ABCDF0', side: '#7C9FCB' }, grey: { top: '#dfe4ec', side: '#A3AFC2' } }[o.tone || 'green'], R = PRO.rad(-hu, hu, -hv, hv);
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, M) + hole(x, y, hu - 3, hv - 3, 9, M.side);
    s += PRO.run(x, F, 'u', [[hv - 2.4, h - .6, 1], [hv + 6.4, h + 30, 2.4], [hv + 8.8, h + 29.4, 2.4], [hv, h - 1, 1]], -hu + .6, hu - .6, { t: PRO.mix(M.top, '#FFFFFF', .4), m: M.top, d: PRO.mix(M.top, M.side, .6) }, 2);
    s += line([Q(x, F, -hu + 6, hv + .6, h + 9), Q(x, F, hu - 6, hv + .6, h + 9)], .9, PRO.mix(M.side, M.top, .4)) + line([Q(x, F, -hu + 6, hv + 3.6, h + 20), Q(x, F, hu - 6, hv + 3.6, h + 20)], .9, PRO.mix(M.side, M.top, .4));
    for (i = 0; i < Math.min(3, L.length); i++) { c = Q(x, y, -12 + i * 12, i % 2 ? -3 : 3); s += thing([c[0], c[1] - 1], L[i], 6); }
    s += slit(x, F, hu, hv, 31, M.side) + slit(x, F, hu, hv, 18, M.side);
    if (o.sign) s += sign(x, F, -19.4, 19.4, -hv, 24.4, 39, o.sign);
    if (o.hole) s += onL(x, y, hv, nook(-10, 28, 20, 13, 4, M.side, 1.6) + '<rect x="-12.4" y="25.8" width="24.8" height="17" rx="2.6" fill="none" stroke="#B24838" stroke-width="1.5"/>');
    else s += onL(x, y, hv, '<rect x="-7" y="' + (o.sign ? 32 : 18) + '" width="14" height="3.4" rx="1.7" fill="' + PRO.mix(M.side, '#3F4358', .4) + '"/>');
    return wrapG('ido-compostbox', s, o);
  }
  G.compostBox = function (x, y) { return { x: x, y: y, a: 37, t: 44, hu: 24, hv: 17 }; };
  // end CompostBox

  // begin StampPress
  // StampPress: a machine that prints a word on a paper, with a wheel at its side. In this course: an inline function with a reified type parameter, copied at each call.
  // o: word (on the paper in front, 8 characters at most; '' is a gap), on (true: the lamp is on), grey (true: the machine is off, without a word), highlight, enter, dim.
  // Long along U. (x, y) is the top-face centre; floor at y + 58. Outline G.stampPress(x, y).
  function StampPress(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', c, i, F = y + 58, M = o.grey ? { top: '#dfe4ec', side: '#A3AFC2' } : { top: '#D9CBEE', side: '#A08DC0' };
    if (o.highlight) s += ring(x, y + 58, 38, 27);
    s += prism(x, y + 40, 30, 19, 18, WOOD) + PRO.shade(x, F, -22, 23, -4, 17, 18, .2);
    c = Q(x, y, 0, 9); s += prism(c[0], c[1], 22, 8, 40, M, { shadow: false });
    c = Q(x, y + 40, 0, -9); s += PRO.plate(c[0], c[1], -20, 20, -7.6, 7.6, .4, '#FFFFFF', { R: 1.6, e: .9 }) + line([Q(c[0], c[1], -14, 3), Q(c[0], c[1], 10, 3)], 1.2, '#B4BFD0') + line([Q(c[0], c[1], -14, -2), Q(c[0], c[1], 14, -2)], 1.2, '#B4BFD0');
    c = Q(x, y, 0, -4); s += prism(c[0], c[1] + 2, 20, 12, 13, M, { shadow: false }) + onL(c[0], c[1] + 2, 12, rect(-14, 4.6, 28, 5.4, PRO.mix(M.side, '#FFFFFF', .28), { r: 2.7 }));
    s += onL(x, y + 40, 19, rect(-23, 2.8, 46, 12.8, '#FFFFFF') + (o.word === '' ? '<path d="M-15,11.4 h30" stroke="#8F9CB4" stroke-width="1.4" stroke-linecap="round"/>' : o.word ? txt(0, 13.6, o.word, 13, { weight: 800, max: 42 }) : ''));
    c = Q(x, y, 22, 9); for (i = 0; i < 3; i++) g += 'M' + n(-Math.cos(i * 1.047) * 9) + ',' + n(-Math.sin(i * 1.047) * 9) + ' L' + n(Math.cos(i * 1.047) * 9) + ',' + n(Math.sin(i * 1.047) * 9) + ' ';
    s += '<g transform="matrix(1 -.5 0 1 ' + P([c[0] + 2.4, c[1] + 19]) + ')"><circle r="9.6" fill="none" stroke="#9E8A5C" stroke-width="3.8"/><path d="' + g + '" stroke="#9E8A5C" stroke-width="2.6"/><path d="' + g + '" stroke="#EBCB79" stroke-width="1.4"/><circle r="9.6" fill="none" stroke="#EBCB79" stroke-width="2.4"/><circle r="2.8" fill="#D9DFEA" stroke="#8F9CB4" stroke-width=".9"/></g>';
    c = Q(x, y, -12, 9); s += bulb(c[0], c[1] - 3, 4, o.on);
    return wrapG('ido-stamppress', s, o);
  }
  G.stampPress = function (x, y) { return { x: x, y: y, a: 43, t: 58, hu: 30, hv: 19 }; };
  // end StampPress

  // begin BellBoard
  // BellBoard: a board with six bells, each with a small picture. In this course: an event bus, and a bell is a listener.
  // o: ring (a list of bells, 0 to 5, that ring), marks (a list of six: 'apple' | 'lemon' | 'pear' | 'note' | null: no bell), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 74. Outline G.bellBoard(x, y).
  function BellBoard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', i, R = o.ring || [], M = o.marks || ['apple', 'apple', 'lemon', 'pear', 'note', 'note'], B = { apple: '#D86557', lemon: '#F3D36A', pear: '#AFCD81', note: '#ffffff' };
    if (o.highlight) s += ring(x, y + 74, 43, 16);
    s += PRO.shade(x, y + 74, -34, 34, -3, 3, 0, .2);
    [-28, 28].forEach(function (u) { var c = Q(x, y + 74, u, 0); s += prism(c[0], c[1] - 24, 2.6, 2.6, 24, WOOD, { shadow: false }); });
    s += prism(x, y, 36, 3, 54, { top: '#EBD3B0', side: '#C39B6C' }, { shadow: false }); g += rect(-33, 4, 66, 46.6, '#B1885B', { r: 2.4 });
    for (i = 0; i < 6; i++) {
      if (M[i] === null) continue;
      var cx = -21.6 + (i % 3) * 21.6, cy = 5.4 + Math.floor(i / 3) * 23, on = R.indexOf(i) >= 0, f = on ? '#F6C75F' : '#E0C27E';
      if (on) g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 7) + '" r="10.6" fill="' + LAMP + '" opacity=".4"/><path d="M' + n(cx - 9.6) + ',' + n(cy + 3) + ' q-2.6,5 0,9 M' + n(cx + 9.6) + ',' + n(cy + 3) + ' q2.6,5 0,9" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round"/>';
      g += '<circle cx="' + n(cx) + '" cy="' + n(cy + 13) + '" r="1.7" fill="#A48A5A"/><path d="M' + n(cx - 7) + ',' + n(cy + 12.4) + ' q-.6,-1.2 .6,-2 q1.4,-1.4 1.4,-4.4 q0,-5 5,-5 q5,0 5,5 q0,3 1.4,4.4 q1.2,.8 .6,2 Z" fill="' + f + '"' + PRO.line(f, .8) + ' stroke-linejoin="round"/><path d="M' + n(cx - 3) + ',' + n(cy + 8.6) + ' q.2,-4.6 2,-5.4" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.2" stroke-linecap="round"/><path d="M' + n(cx - 5.4) + ',' + n(cy + 10.6) + ' h10.8" stroke="' + PRO.tone(f) + '" stroke-opacity=".5" stroke-width=".7"/>';
      g += M[i] === 'note' ? rect(cx - 3.6, cy + 15.6, 7.2, 5, '#fff', { r: .8 }) : '<circle cx="' + n(cx) + '" cy="' + n(cy + 18) + '" r="2.6" fill="' + B[M[i]] + '"' + PRO.line(B[M[i]], .7) + '/>';
    }
    return wrapG('ido-bellboard', s + onL(x, y, 3, g), o);
  }
  G.bellBoard = function (x, y) { return { x: x, y: y, a: 43, t: 74, hu: 36, hv: 5 }; };
  // end BellBoard

  // begin GlassCase
  // GlassCase: a glass case on a wooden foot, closed on all sides, with fruit in it. In this course: a read-only list, a type that only gives values out.
  // o: goods (a list of up to 6, as in FruitCrate), label (8 characters at most), highlight, enter, dim.
  // (x, y) is the top of the glass; floor at y + 62. Outline G.glassCase(x, y).
  function GlassCase(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 17, s = '', i, c, L = o.goods || [], B = y + 40, U = hu - 1.6, V = hv - 1.6, R = 4.4;
    if (o.highlight) s += ring(x, y + 62, hu + 8, hv + 8);
    s += prism(x, B, hu, hv, 22, WOOD) + PRO.plate(x, B, -U + 1.4, U - 1.4, -V + 1.4, V - 1.4, .2, '#F6F8FB', { R: 4, e: .9 });
    s += PRO.stroke(PRO.seg(x, B, [[-U + 1.4, V - 1.4, 0, -U + 1.4, V - 1.4, 40]]), '#A9BCD0', .9, .8);
    for (i = 0; i < Math.min(6, L.length); i++) { c = Q(x, B, -15 + (i % 3) * 15, i < 3 ? 6 : -6); s += PRO.shade(c[0], c[1], -4, 4, -4, 4, 0, .14) + thing([c[0], c[1] - 6], L[i], 7); }
    s += '<path d="' + PRO.strip(x, B, -U, U, -V, V, R, 0, 40) + '" fill="#C4DFEE" fill-opacity=".36" stroke="#8AA0B5" stroke-width=".9" stroke-linejoin="round"/><path d="' + PRO.ringD(x, B, -U, U, -V, V, R, 40) + '" fill="#EAF6FB" fill-opacity=".6" stroke="#8AA0B5" stroke-width=".9"/><path d="' + PRO.ringD(x, B, -U + 1.6, U - 1.6, -V + 1.6, V - 1.6, R - 1, 40) + '" fill="none" stroke="#fff" stroke-width=".9"/>';
    s += onL(x, y, V, '<path d="M-18,8 L-22,20 M-12,7 L-20,31" stroke="#fff" stroke-opacity=".85" stroke-width="1.8" stroke-linecap="round"/>') + PRO.stroke('M' + PRO.frontD(x, B, -U, U, -V, V, R, .6), '#8D7A5E', 1.6, .55);
    if (o.label) s += onL(x, B, hv, rect(-22.4, 3.4, 44.8, 15.6, '#C2E5B8', { r: 2 }) + txt(0, 15.8, o.label, 13.4, { weight: 800, max: 41 }));
    else s += onL(x, B, hv, '<path d="M-20,11.6 h40" stroke="#B2966D" stroke-opacity=".7" stroke-width=".9" stroke-linecap="round"/>');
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
    s += PRO.box(x, y + 72, -hu + 2, hu - 2, -hv + 2, hv - 2, 0, 4, { t: '#B89A72', l: '#A98B64', r: '#957852' }, { R: 4, f: 0 }) + PRO.shade(x, y + 72, -hu, hu, -hv, hv, 0, .3) + prism(x, y, hu, hv, 69.4, WOOD, { shadow: false });
    function front(i, q, h, k) {
      var w = W[i], g = rect(-27.6 * k, 3, 55.2 * k, 18.6, '#F2DFC0', { r: 2 }) + (w == null ? '<path d="M-6,8.4 h12" stroke="#A08560" stroke-width="2" stroke-linecap="round"/>' : rect(-25 * k, 5, 42.6 * k, 14.6, o.bad === i ? '#F3B6AD' : '#FFFFFF') + (w ? txt(-3.7 * k, 16.8, w, 13.4, { weight: 800, max: 39 * k }) : '') + bulb(22.4 * k, 12, 2, false, '#D4B36C'));
      return onL(q[0], q[1], h, g);
    }
    for (i = 2; i >= 0; i--) {
      var top = y + 1.6 + i * 22, q;
      if (o.open === i) { s += onL(x, top, hv, nook(-27.6, 3, 55.2, 18.6, 3, WOOD.side, 2)); q = Q(x, top + 3, 0, -hv - 6); s += prism(q[0], q[1], 28, 8, 19.4, { top: '#EAD9C0', side: '#D8BC92' }, { shadow: false }) + hole(q[0], q[1], 25.6, 5.6, 6, WOOD.side); if (T[i]) s += thing([q[0], q[1] - 4], T[i], 6.6); s += front(i, [q[0], q[1] - 2], 8, .94); }
      else s += front(i, [x, top], hv, 1);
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
    o = o || {}; var x = o.x, y = o.y, hu = 24, hv = 18, s = '', K = o.ribbon === '' ? null : o.ribbon === 'blue' ? '#8FAFD6' : '#CF7267', F = y + 36, S;
    if (o.highlight) s += ring(x, y + 36, hu + 8, hv + 8);
    S = K && PRO.mix(K, '#2B3A5C', .14);
    // the ribbon on a front face and on the right face, from h0 to h1 under the top edge
    function band(X, Y, U, V, h) { return K ? onL(X, Y, V, '<path d="M-3.6,1 h7.2 v' + (h - 1.4) + ' h-7.2 Z" fill="' + K + '"/><path d="M-3.6,1 v' + (h - 1.4) + ' M3.6,1 v' + (h - 1.4) + '" stroke="' + PRO.tone(K) + '" stroke-width=".7"/>') + onR(X, Y, U, '<path d="M-3.6,1 h7.2 v' + (h - 1.4) + ' h-7.2 Z" fill="' + S + '"/><path d="M-3.6,1 v' + (h - 1.4) + ' M3.6,1 v' + (h - 1.4) + '" stroke="' + PRO.tone(K) + '" stroke-width=".7"/>') : ''; }
    s += prism(x, y, hu, hv, 36, { top: '#FFF6E0', side: '#EBD5AE' }) + band(x, y, hu, hv, 36);
    if (o.open) s += hole(x, y, hu - 3, hv - 3, 9, '#E0C594');
    else {
      var T = y - 2, U = hu + 2.4, V = hv + 2.4, t = function (a) { return a.map(function (p) { return Q(x, T, p[0], p[1]); }); };
      s += prism(x, T, U, V, 9, { top: '#FBF6EA', side: '#EFDDB8' }, { shadow: false }) + band(x, T, U, V, 9);
      if (K) {
        s += '<path d="M' + t([[-3.6, -V + .8], [3.6, -V + .8], [3.6, V - .8], [-3.6, V - .8]]).map(P).join(' L') + ' Z M' + t([[-U + .8, -3.6], [U - .8, -3.6], [U - .8, 3.6], [-U + .8, 3.6]]).map(P).join(' L') + ' Z" fill="' + PRO.mix(K, '#FFFFFF', .18) + '"/>' + PRO.stroke(PRO.seg(x, T, [[-3.6, -V + 1, 0, -3.6, -3.6, 0], [-3.6, 3.6, 0, -3.6, V - 1, 0], [3.6, -V + 1, 0, 3.6, -3.6, 0], [3.6, 3.6, 0, 3.6, V - 1, 0], [-U + 1, -3.6, 0, -3.6, -3.6, 0], [3.6, -3.6, 0, U - 1, -3.6, 0], [-U + 1, 3.6, 0, -3.6, 3.6, 0], [3.6, 3.6, 0, U - 1, 3.6, 0]]), PRO.tone(K), .7);
        var q = '" fill="' + K + '"' + PRO.line(K, .9) + ' stroke-linejoin="round"/>';
        s += '<g transform="translate(' + P([x, T - 2]) + ')"><path d="M-1,1 L-9,8.6 L-4.6,8.4 L-3.6,11 L1.6,2 Z' + q + '<path d="M1,1 L9.6,7 L5.4,7.8 L4.8,10.4 L-.8,2 Z' + q + '<path d="M0,0 C-5,-10 -17,-12 -17,-4.6 C-17,1.6 -6,3 0,0 Z' + q + '<path d="M0,0 C5,-10 17,-12 17,-4.6 C17,1.6 6,3 0,0 Z' + q + '<path d="M-3.4,-1.6 C-6.6,-6 -12.6,-7 -12.8,-4.2 C-12.8,-1.4 -7,-.6 -3.4,-1.6 Z M3.4,-1.6 C6.6,-6 12.6,-7 12.8,-4.2 C12.8,-1.4 7,-.6 3.4,-1.6 Z" fill="' + PRO.mix(K, '#2B3A5C', .24) + '"/><rect x="-3" y="-3.4" width="6" height="6" rx="2.4' + q + '</g>';
      }
    }
    if (o.label) s += onL(x, y, hv, rect(-18.6, 13, 37.2, 15.6, '#FFFFFF', { r: 2 }) + txt(0, 25.6, o.label, 13.4, { weight: 800, max: 34 }));
    return wrapG('ido-giftbox', s, o);
  }
  G.giftBox = function (x, y) { return { x: x, y: y - 6, a: 37, t: 42, hu: 27, hv: 21 }; };
  // end GiftBox

  // begin KeyWall
  // KeyWall: a steel wall with six boxes in a strong room; each box has a number and a key on a hook. In this course: the accounts of a ledger, and the key is the lock of the account.
  // o: nums (a list of six texts, 3 characters at most), gone (a list of boxes, 0 to 5: the key is not on its hook), open (a list of boxes that are open), bad (a list of boxes with a red door), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 74. Outline G.keyWall(x, y).
  function KeyWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 43, hv = 9, s = '', g = '', i, N = o.nums || ['03', '07', '12', '26', '34', '40'], has = function (k, v) { return (o[k] || []).indexOf(v) >= 0; }, B = '#EBC46A';
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, 74, { top: '#E6EAF1', side: '#B1BDCE' });
    for (i = 0; i < 6; i++) {
      var cx = -37.6 + (i % 3) * 25.6, cy = 5 + Math.floor(i / 3) * 34, op = has('open', i), bd = has('bad', i);
      if (op) g += nook(cx, cy, 24, 18.5, 4, '#B1BDCE', 2) + rect(cx + 5, cy + 9, 11, 6.4, '#fff', { r: .8 }) + rect(cx + 9, cy + 6.4, 11, 6.4, '#fff', { r: .8 });
      else g += rect(cx, cy, 24, 18.5, bd ? '#F3B6AD' : '#F5F8FB', { r: 2 }) + txt(cx + 12, cy + 14, N[i], 13.4, { weight: 800, max: 21 });
      g += '<path d="M' + n(cx + 12) + ',' + n(cy + 20.6) + ' v2" stroke="#74839D" stroke-width="1.6" stroke-linecap="round"/>';
      if (!has('gone', i)) g += '<path d="M' + n(cx + 12) + ',' + n(cy + 27) + ' v5.2 m0,-2 h2.6" fill="none" stroke="' + PRO.tone(B) + '" stroke-width="2.7" stroke-linecap="round"/><circle cx="' + n(cx + 12) + '" cy="' + n(cy + 24.8) + '" r="2.5" fill="#B1BDCE" stroke="' + PRO.tone(B) + '" stroke-width="2.7"/><circle cx="' + n(cx + 12) + '" cy="' + n(cy + 24.8) + '" r="2.5" fill="none" stroke="' + B + '" stroke-width="1.5"/><path d="M' + n(cx + 12) + ',' + n(cy + 27) + ' v5.2 m0,-2 h2.6" fill="none" stroke="' + B + '" stroke-width="1.5" stroke-linecap="round"/>';
    }
    return wrapG('ido-keywall', s + onL(x, y, hv, g), o);
  }
  G.keyWall = function (x, y) { return { x: x, y: y, a: 52, t: 74, hu: 43, hv: 11 }; };
  // end KeyWall

  // begin ChairRoom
  // ChairRoom: a floor with twenty chairs in four rows, and people on some of them. In this course: a queue with a limit, or the permits of a semaphore.
  // o: n (people on the chairs, 0 to 20), red (the last n of them do not move: red), standing (0 to 3 people who stand in front, with no chair), tone (the floor: 'blue' default | 'sand' | 'green'), highlight, enter, dim.
  // (x, y) is the middle, 34 px over the floor. Outline G.chairRoom(x, y).
  function ChairRoom(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', m = o.n || 0, r, c, i, k, p, T = { blue: { top: '#dcebf8', side: '#AAC5E7' }, sand: { top: '#f6ecd6', side: '#D7C39D' }, green: { top: '#dff0d2', side: '#ADCE99' } }[o.tone || 'blue'], SH = ['#E3A08C', '#92B3D9', '#A9C68C', '#E9C56F', '#BCA3D3'], HA = ['#3A2F2B', '#8a8f99', '#9E663B', '#2B2523'], SK = ['#D9A987', '#E9C3A3', '#9C6C4C'], id = PRO.newId();
    if (o.highlight) s += ring(x, F + 4, 48, 36);
    s += prism(x, F - 4, 40, 28, PRO.base(40, 28), T);
    // one chair, used twenty times: its legs, the back, the seat
    s += '<defs><g id="' + id + '">' + PRO.box(0, 0, -4, 4, 2.4, 4, 0, 13, { t: '#F0E2CC', l: '#D9BE96', r: '#BFA27A' }, { R: .8, f: .4 }) + PRO.box(0, 0, -4.4, 4.4, -4, 3, 3.6, 5.4, { t: '#F0E2CC', l: '#D9BE96', r: '#BFA27A' }, { R: 1.6, f: .5 }) + '<path d="M-7,3.4 v-4 M.6,7 v-3.8 M6.4,4 v-3.8" transform="translate(0 -1.8)" stroke="#A48A66" stroke-width="1.5" stroke-linecap="round"/></g></defs>';
    for (r = 3; r >= 0; r--) for (c = 0; c < 5; c++) {
      i = (3 - r) * 5 + c; p = Q(x, F - 4, -31 + c * 15.4, -19 + r * 13);
      s += '<use href="#' + id + '" x="' + n(p[0]) + '" y="' + n(p[1]) + '"/>';
      if (i < m) { k = i >= m - (o.red || 0); s += bust([p[0] + .4, p[1] - 5], k ? '#D2665A' : SH[i % 5], HA[i % 4], .82, SK[i % 3]); }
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
