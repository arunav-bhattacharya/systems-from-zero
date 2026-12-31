/* iso-objects 181f93c629e3: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- JVM Workbench · more things for the lesson stage: the stories of pat and cap2 to cap5 ----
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
  function rect(a, b, w, h, fill, r, sw) { return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || PRO.n(Math.min(1.8, .2 * Math.min(w, h)))) + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (sw || 1.2)) + '"' + NS + '/>'; }
  function line(d, w, c, op) { return '<path d="' + d + '" fill="none" stroke="' + (c || '#6E7F9F') + '" stroke-width="' + (w || 1.4) + '"' + (op ? ' stroke-opacity="' + op + '"' : '') + ' stroke-linecap="round" stroke-linejoin="round"/>'; }
  function shape(d, fill, w) { return '<path d="' + d + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (w || 1.3)) + '" stroke-linejoin="round"/>'; }
  function dot(c, r, fill, w) { return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="' + r + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (w || 1.2)) + '"/>'; }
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
  // the open inside of a block; (x, y): the middle of its top face
  function hole(x, y, hu, hv, dz, c) { var R = PRO.rad(-hu, hu, -hv, hv) * .8; return PRO.well(x, y, -hu, hu, -hv, hv, 0, dz, R, PRO.mix(c, '#3F4358', .34), PRO.mix(c, '#3F4358', .16)) + '<path d="' + PRO.ringD(x, y, -hu, hu, -hv, hv, R, 0) + '" fill="none"' + PRO.line(c, .9) + '/>'; }
  // a board that is fixed on a front face, for a word; F: the floor, v: the place of the face, z0 to z1: its height
  function sign(x, F, u0, u1, v, z0, z1, t, c, size) { var f = c || '#FFFFFF', m = { t: PRO.mix(f, '#FFFFFF', .5), l: f, r: PRO.mix(f, '#7486A6', .28) }; return PRO.box(x, F, u0, u1, v - 1.6, v + 2.4, z0, z1, m, { R: 1.3, f: .5 }) + (PRO.far(f) < 12 ? onL(x, F - z1, -v + 1.6, '<rect x="' + n(u0 + 1.6) + '" y="1.4" width="' + n(u1 - u0 - 3.2) + '" height="' + n(z1 - z0 - 2.6) + '" rx="1.4" fill="#FFFFFF"/>') : '') + (t ? onL(x, F - z1, -v + 1.6, txt((u0 + u1) / 2, (z1 - z0) / 2 + (size || 13.4) * .35, t, size || 13.4, { weight: 800, max: u1 - u0 - 5 })) : ''); }
  // the light and dark tones of a flat colour, for PRO.box and PRO.run
  function ton(c) { return { t: PRO.mix(c, '#FFFFFF', .4), l: c, m: c, r: PRO.mix(c, '#2B3A5C', .18), d: PRO.mix(c, '#2B3A5C', .18) }; }
  function pan(x, y, w, h, f, r) { return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r == null ? 1.6 : r) + '" fill="' + f + '"' + PRO.line(f, .85) + NS + '/>'; }
  // a stroke in a soft tone: d is a path or a list of points
  function ln(d, w, c, op) { return PRO.stroke(typeof d === 'string' ? d : 'M' + d.map(P).join(' L'), c || '#6E7F9F', w, op); }
  // a table or a counter with a top that goes over the body; front: 'two' drawers, 'one' or a drawing
  function table(x, y, hu, hv, h, mat, front) {
    var m = mat || WOOD, top = PRO.mix(m.top, '#FFFFFF', .22), sd = PRO.mix(m.side, m.top, .35), f = PRO.mix(m.side, m.top, .62), a = hu - 1.4 - PRO.rad(-hu, hu, -hv, hv) - 1, c = PRO.mix(PRO.tone(m.side), m.side, .2);
    return prism(x, y + 3.6, hu - 1.4, hv - 1.2, h - 3.6, m) + PRO.box(x, y + h, -hu, hu, -hv, hv, h - 3.8, h, { t: top, l: sd, r: PRO.mix(sd, '#2B3A5C', .16) }, {}) + onL(x, y, hv - 1.2, front === 'two' ? PRO.drawer(-a, 7, a - 1, h - 11.4, f, { c: c }) + PRO.drawer(1, 7, a - 1, h - 11.4, f, { c: c }) : front === 'one' ? PRO.drawer(-a, 7, 2 * a, h - 11.4, f, { c: c }) : front || '');
  }
  // an upright card or a board of paper: 2 px thick, its face at v = -1; draw on it with onL(x, y, 1, ...)
  function leaf(x, F, u0, u1, z0, z1, c, th) { th = th || 1; return PRO.box(x, F, u0, u1, -th, th, z0, z1, ton2(c || '#FFFFFF'), { R: .9, f: .4 }) + (PRO.far(c || '#FFFFFF') < 14 ? onL(x, F - z1, th, '<rect x="' + n(u0 + 1.1) + '" y="1.1" width="' + n(u1 - u0 - 2.2) + '" height="' + n(z1 - z0 - 2.2) + '" rx="1.2" fill="#fff"/>') : ''); }
  function ton2(c) { return PRO.far(c) < 14 ? { t: '#FFFFFF', l: '#FFFFFF', r: '#C3CDDC' } : ton(c); }
  // a round roof with a point: (x, y) the middle of its foot, rx its half width, h its height
  function cone(x, y, rx, h, c) { var g = PRO.across([[0, PRO.mix(c, '#FFFFFF', .12)], [.34, PRO.mix(c, '#FFFFFF', .3)], [.62, c], [1, PRO.mix(c, '#2B3A5C', .22)]]); return '<defs>' + g.d + '</defs><path d="M' + P([x - rx + 1, y - 1.4]) + ' Q' + P([x - rx - .4, y + .4]) + ' ' + P([x - rx + 1.6, y + 1.4]) + ' Q' + P([x, y + rx * .82]) + ' ' + P([x + rx - 1.6, y + 1.4]) + ' Q' + P([x + rx + .4, y + .4]) + ' ' + P([x + rx - 1, y - 1.4]) + ' L' + P([x + 1.2, y - h + 1.6]) + ' Q' + P([x, y - h]) + ' ' + P([x - 1.2, y - h + 1.6]) + ' Z" fill="url(#' + g.id + ')"' + PRO.line(c, 1) + ' stroke-linejoin="round"/>'; }
  // a flag on a pole; (x, y): the foot of the pole on the screen, h: its height
  function flag(x, y, h, c) { return rod([[x, y], [x, y - h]], 1.5, '#A9B2C4') + '<path d="' + poly([[x + .9, y - h + .4], [x + 13.6, y - h + 5], [x + .9, y - h + 9.6]]) + '" fill="' + c + '"' + PRO.line(c, .8) + '/>'; }
  // basket work on the two front faces: soft rows, and a light strand in each second place of a row
  function weave(x, F, hu, hv, h, c) {
    var R = PRO.rad(-hu, hu, -hv, hv), d = '', l = [], z, k = 0, u;
    for (z = 4.6; z < h - 2; z += 4.6) d += 'M' + PRO.frontD(x, F, -hu, hu, -hv, hv, R, z) + ' ';
    for (z = 2.3; z < h - 2; z += 4.6, k++) { for (u = -hu + R + (k % 2 ? 5 : 0); u < hu - R - 3; u += 10) l.push([u, -hv, z, u + 4.6, -hv, z]); for (u = -hv + R + (k % 2 ? 5 : 0); u < hv - R - 3; u += 10) l.push([hu, u, z, hu, u + 4.6, z]); }
    return PRO.stroke(d, PRO.tone(c), .8, .4) + PRO.stroke(PRO.seg(x, F, l), '#FFF3DC', 1.9, .5);
  }
  // a round mark: 'ok' | 'bad' | 'warn' | 'wait'
  function mark(x, y, k, r) { var C = { ok: '#5BA271', bad: '#D2665A', warn: '#E6B04A', wait: '#98A2B5' }[k], S = { ok: 'M-3.6,0 l2.8,3 l4.6,-6', bad: 'M-3,-3 l6,6 m0,-6 l-6,6', warn: 'M0,-4 v4.6 M0,3.6 v.2', wait: 'M-3.4,0 h.2 M0,0 h.2 M3.4,0 h.2' }[k]; r = r || 8; return '<g transform="translate(' + P([x, y]) + ') scale(' + n(r / 8) + ')"><circle r="8" fill="' + C + '"' + PRO.line(C, .9) + '/><path d="' + S + '" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></g>'; }
  // a round tower with a point on it; the foot at (u, v); w: heights of its windows over the floor
  function tower(x, F, u, v, h, roof, w, lit) {
    var q = Q(x, F, u, v), M = { top: '#EBE6DD', side: '#CBC2B4' }; return PRO.shade(q[0], q[1], -8, 9, -8, 8, 0, .24) + cyl(q[0], q[1] - h, 11, h, M) + ln('M' + P([q[0] - 10.8, q[1] - h + 10]) + ' a10.9,5.5 0 0 0 21.6,0', .9, '#A69D8E', .7) + w.map(function (z) { var a = q[0], b = q[1] - z; return '<path d="M' + P([a - 3, b]) + ' v-6.4 a3,3 0 0 1 6,0 v6.4 Z" fill="' + (lit ? '#FBD86F' : '#74829C') + '" stroke="#F3EFE8" stroke-width="1.5"/><path d="M' + P([a - 3.8, b + .8]) + ' v-7.2 a3.8,3.8 0 0 1 7.6,0 v7.2 Z" fill="none" stroke="#9C9486" stroke-width=".7"/>'; }).join('') + cone(q[0], q[1] - h + 1, 14, 26, roof);
  }
  // a small box to tick; a, b: its corner; w: its side
  function tick(a, b, w, on, bad) { return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + w + '" height="' + w + '" rx="1.6" fill="' + (on ? (bad ? '#F8C9C2' : '#D1E9BC') : '#fff') + '" stroke="' + (on ? PRO.tone(bad ? '#F0A79E' : '#9CCB84') : '#8F9CB4') + '" stroke-width=".9"' + NS + '/>' + (on ? ln('M' + n(a + w * .22) + ',' + n(b + w * .54) + ' l' + n(w * .24) + ',' + n(w * .27) + ' l' + n(w * .4) + ',' + n(-w * .56), 1.8, bad ? '#C0584D' : '#4C8A46') : ''); }
  // a parcel with a band of tape; (u, v, z): the middle of its foot
  function parcel(x, F, u, v, z, hu, hv, h) { var K = '#C49A68', T = '#E4A79B'; return PRO.box(x, F, u - hu, u + hu, v - hv, v + hv, z, z + h, { t: '#E3C194', l: K, r: '#A67F50' }, { R: 1.7 }) + '<path d="' + poly([Q(x, F, u - 1.4, v - hv + .4, z + h), Q(x, F, u - 1.4, v + hv - .4, z + h), Q(x, F, u + 1.4, v + hv - .4, z + h), Q(x, F, u + 1.4, v - hv + .4, z + h)], .3) + '" fill="' + PRO.mix(T, '#FFFFFF', .3) + '"/><path d="' + poly([Q(x, F, u - 1.4, v - hv, z + h - .3), Q(x, F, u + 1.4, v - hv, z + h - .3), Q(x, F, u + 1.4, v - hv, z + .8), Q(x, F, u - 1.4, v - hv, z + .8)], .3) + '" fill="' + T + '"/>'; }
  function sized(c, k, s) { return '<g transform="translate(' + P(c) + ') scale(' + k + ') translate(' + P([-c[0], -c[1]]) + ')">' + s + '</g>'; }
  // a person whose feet are at (u, v); w: the options of Person
  function who(x, F, u, v, w, k) { var c = Q(x, F, u, v); return sized(c, k || .9, D.Person(Object.assign({ x: c[0], y: c[1] - 40, hold: 'none' }, w))); }
  function look(o, d) { var r = Object.assign({}, d); ['shirt', 'skin', 'hair', 'bun', 'glasses', 'face', 'sad'].forEach(function (k) { if (o[k] != null) r[k] = o[k]; }); return r; }
  var WALL = { top: '#f6ead6', side: '#DBC7A5' }, STONE = { top: '#EBE6DD', side: '#CBC2B4' }, GREY = { top: '#e6e9ef', side: '#b9c0ca' }, GREENM = { top: '#96BE83', side: '#658F59' }, REDM = { top: '#E38176', side: '#AD5348' }, BROWN = { top: '#CDA276', side: '#AD7F52' }, GOLD = { top: '#FAD579', side: '#CD9C48' }, STEEL = { top: '#b9c8da', side: '#7f93ab' }, BLUEM = { top: '#AAC9E9', side: '#668EBF' };

  // PieCounter: a counter with three pies and a person behind it. In this course: a thread that needs the one price list.
  // o: pies (0 to 3, default 3), the options of Person, highlight, enter, dim. Its front is along U; floor at y + 30. Outline G.pieCounter(x, y).
  var PieCounter = made('piecounter', 'pieCounter', 30, 36, 17, 48, 42, function (o, x, F) {
    var s = who(x, F, 2, 25, look(o, { shirt: 'green', face: 'left' })), i, c, k = o.pies == null ? 3 : o.pies, g = '', C = ['#C25E4F', '#F3CF6B', '#9A78B4'];
    for (i = 0; i < 3; i++) g += '<rect x="' + n(-28 + i * 19) + '" y="7" width="17.6" height="15.6" rx="1.8" fill="#FFF3D6"' + PRO.line(WOOD.side, .9) + '/><path d="M' + n(-27.2 + i * 19) + ',18.4 h16 v2.4 q0,1 -1,1 h-14 q-1,0 -1,-1 Z" fill="#EBD8B2"/>' + '<path d="M' + n(-25 + i * 19) + ',18.4 q.6,-5.4 5.8,-5.4 q5.2,0 5.8,5.4 Z" fill="#DDAF78"' + PRO.line('#DDAF78', .6) + '/>' + ln('M' + n(-25.6 + i * 19) + ',9.4 l3.4,0', 1.1, '#FFFFFF');
    s += table(x, F - 28, 36, 15.4, 28, WOOD, g);
    for (i = 0; i < k; i++) { c = Q(x, F, -22 + i * 22, 0, 34); s += PRO.shade(c[0], c[1] + 6, -7.6, 7.6, -7.6, 7.6, 0, .18) + cyl(c[0], c[1], 10.5, 6, { top: '#E6BC84', side: '#B9C3D2', round: '#cfd5de' }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="7.8" ry="3.8" fill="' + C[i] + '"' + PRO.line(C[i], .8) + '/>' + ln('M' + P([c[0] - 6, c[1] - 1.6]) + ' l9,4.6 M' + P([c[0] - 1.5, c[1] - 3.4]) + ' l8,4.2 M' + P([c[0] + 5.6, c[1] - 2]) + ' l-9,4.4 M' + P([c[0] + 1, c[1] - 3.6]) + ' l-8,4', 1.5, '#F0D3A2'); }
    return s;
  });
  // ListRoom: a small room with one door, where one list hangs. In this course: a class that the JVM initializes one time, and its static field.
  // o: open (the door), list (default false: the wall is empty), lock (a padlock on the door), highlight, enter, dim. Floor at y + 60. Outline G.listRoom(x, y).
  var ListRoom = made('listroom', 'listRoom', 60, 30, 20, 40, 32, function (o, x, F) {
    var s = '', g = '';
    s += PRO.box(x, F, -31.4, 31.4, -19.4, 19.4, 0, 2.4, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 6.6, f: .6 }) + bx(x, F, 0, 0, 1.6, 30, 18, 58.4, WALL);
    g += nook(-22.4, 9, 20.4, 30, 3, '#A9B4C8', 1.8) + '<rect x="-19.4" y="9.6" width="17" height="26.6" fill="#C9D1DF"/>';
    if (o.list) g += pan(-18.6, 11.4, 15.2, 22, '#FFFFFF', 1.2) + ln('M-15.8,17 h9.6 M-15.8,21 h9.6 M-15.8,25 h6.4 M-15.8,29 h8.4', 1.3, '#8FA0BD') + '<circle cx="-11" cy="12.4" r="1.4" fill="#D2665A"/>';
    else g += '<circle cx="-11" cy="15" r="1.1" fill="#8592AA"/>';
    g += pan(2.4, 9.4, 21, 49, '#F6EFDF', 1.8);
    if (o.open) g += '<path d="M4.4,58 V12.8 q0,-1.4 1.4,-1.4 h14.4 q1.4,0 1.4,1.4 V58 Z" fill="#74829C"/><path d="M4.4,58 l3.4,-3.6 h13.8 V58 Z" fill="#B9C0CD"/><path d="' + poly([[21.6, 11.6], [15, 14.6], [15, 57], [21.6, 58]], 1) + '" fill="#86AC78"' + PRO.line('#658F59', .9) + '/>';
    else g += PRO.door(4.4, 11.4, 17.2, 58, '#7FA672', { k: 1.8 }) + ln('M18.6,34 v4.6', 2.4, PRO.tone('#E8D9A8')) + ln('M18.6,34 v4.6', 1.2, '#F3E6BE');
    if (o.lock) g += '<path d="M9.4,34 v-2.6 a3.8,3.8 0 0 1 7.6,0 v2.6" fill="none" stroke="#74839D" stroke-width="3"/><path d="M9.4,34 v-2.6 a3.8,3.8 0 0 1 7.6,0 v2.6" fill="none" stroke="#DDE3EC" stroke-width="1.6"/>' + pan(6.4, 33.4, 13.6, 10.4, '#F0C868', 2) + '<circle cx="13.2" cy="37.6" r="1.2" fill="#8D6E3C"/>' + ln('M13.2,38 v2.4', 1, '#8D6E3C');
    s += '<g transform="' + onLeft(x, F - 60, 18) + '">' + g + '</g>' + PRO.shade(x, F, -30, 30, -18, 18, 59.8, .1);
    return s + PRO.box(x, F, -34, 34, -22, 22, 59, 65, { t: '#E3A79C', l: '#C98074', r: '#A9655A' }, { R: 6.4, f: 1.7 }) + ln(PRO.seg(x, F, [-20, 0, 20].map(function (u) { return [u, -22, 65, u, 22, 65]; })), .9, '#B5736A', .4);
  });

  // a padlock, drawn upright: c is the middle of its lower edge
  function padlock(c, k, m, paper, open) {
    var x = c[0], y = c[1], d = 'M' + P([x - 7.4, y - (open ? 20 : 17)]) + ' v-9 a7.4,7.4 0 0 1 14.8,0 v' + (open ? 3 : 9), M = PRO.mix(m, '#2B3A5C', .24), s;
    s = ln(d, 5.6, paper ? '#8F9CB4' : '#74839D') + ln(d, 4.1, paper ? '#FFFFFF' : '#CBD3E0') + '<path d="' + d + '" transform="translate(-.8 -.4)" fill="none" stroke="#fff" stroke-width="1.1" stroke-linecap="round" stroke-opacity=".9"/>';
    s += '<rect x="' + n(x - 11.4) + '" y="' + n(y - 20.4) + '" width="26" height="19.6" rx="4" fill="' + M + '"' + PRO.line(m, 1) + '/><rect x="' + n(x - 13.6) + '" y="' + n(y - 19.4) + '" width="26" height="19.6" rx="4" fill="' + m + '"' + PRO.line(m, 1) + '/>' + ln('M' + P([x - 10, y - 17.8]) + ' h19', 1.2, '#FFFFFF', .6);
    s += paper ? '<path d="M' + P([x - 9.6, y - 14.6]) + ' h18 v10.4 h-18 Z" fill="none" stroke="#A98A3E" stroke-opacity=".6" stroke-width=".9" stroke-dasharray="2 1.8" stroke-linejoin="round"/>' : '';
    s += '<path d="M' + P([x - .6, y - 13.4]) + ' a2.7,2.7 0 0 1 1.5,4.9 l.7,3.7 h-4.4 l.7,-3.7 a2.7,2.7 0 0 1 1.5,-4.9 Z" fill="' + PRO.mix(m, '#2B3A5C', .66) + '"/>';
    return sized(c, k, s);
  }
  function keyAt(c, m) {
    var d = 'M' + P([c[0] + 2, c[1] + 1]) + ' l16,8 M' + P([c[0] + 12.4, c[1] + 6.2]) + ' v4.6 M' + P([c[0] + 16.8, c[1] + 8.4]) + ' v4.2', e = '<ellipse cx="' + n(c[0] - 3) + '" cy="' + n(c[1] - 1.5) + '" rx="5.4" ry="4.4" fill="none" stroke="';
    return '<g transform="translate(1 2)" opacity=".16">' + ln(d, 3.6, '#1B2B4D') + '</g>' + ln(d, 4, PRO.tone(m)) + e + PRO.tone(m) + '" stroke-width="4.2"/>' + ln(d, 2.7, m) + e + m + '" stroke-width="2.9"/>' + ln('M' + P([c[0] + 3, c[1] + .9]) + ' l13,6.5', .8, '#FFFFFF', .7);
  }
  // LockBench: a locksmith behind a bench with a vice and keys. In this course: the factory, which picks the class.
  // o: lock ('steel' | 'paper' | 'none'), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.lockBench(x, y).
  var LockBench = made('lockbench', 'lockBench', 30, 34, 17, 46, 42, function (o, x, F) {
    var s = who(x, F, 3, 25, look(o, { shirt: 'orange', face: 'left' }));
    s += table(x, F - 28, 34, 15.4, 28, BROWN, 'two');
    if (o.lock !== 'none') { var c = Q(x, F, -17, -1, 28); s += PRO.shade(c[0], c[1], -9, 9, -4, 4, 0, .22) + PRO.box(c[0], c[1], -9.6, 9.6, -4, 4, 0, 2.4, { t: '#A9B4C6', l: '#8592AA', r: '#6E7C98' }, { R: 1.8, f: .5 }) + padlock([c[0], c[1] - 1.4], .95, o.lock === 'paper' ? '#FFF3D6' : '#8FA6C0', o.lock === 'paper'); }
    return s + keyAt(Q(x, F, 9, 1, 29), '#F3CF6B');
  });
  // BigLock: a lock on a stand with its key. In this course: two objects of one set that must match (a booker and a tracker).
  // o: m (the colour of the lock), k (the colour of the key; none: no key), paper (true: a toy lock), open, highlight, enter, dim. Floor at y + 22. Outline G.bigLock(x, y).
  var BigLock = made('biglock', 'bigLock', 22, 26, 16, 36, 38, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 26, 15, 18, 'slab') + slit(x, F, 26, 15, 5, '#C9C4BA'), c = Q(x, F, -7, 2, 18), t = Q(x, F, 0, 0, 18);
    s += PRO.plate(t[0], t[1], -21, 21, -10, 10, .1, '#DCE3EE', { R: 4.4, e: .7 }) + PRO.shade(c[0], c[1], -12, 12, -3, 4, 0, .22);
    s += padlock([c[0], c[1] + 1], 1.2, o.m || '#8FA6C0', o.paper, o.open);
    if (o.k) s += keyAt(Q(x, F, 7, -5, 19), o.k);
    return s;
  });

  // TickForm: a large paper form on a stand with a row of boxes to tick. In this course: the arguments of a call.
  // o: ticks (a list of 1 and 0, seven at most), names (true: each box has its own word), stamp (true: the check is done), bad, note (6 characters at most), highlight, enter, dim.
  // Floor at y + 56. Outline G.tickForm(x, y).
  var TickForm = made('tickform', 'tickForm', 56, 27, 10, 36, 16, function (o, x, F) {
    var t = o.ticks || [0, 0, 0, 0, 0, 0, 0], g = pan(-23.4, 4, 46.8, 44.6, '#FFFFFF', 2), i;
    for (i = 0; i < t.length; i++) { var a = -20.6 + (i % 4) * 11, b = 9 + Math.floor(i / 4) * 17; g += tick(a, b, 8.2, t[i], o.bad) + ln('M' + n(a + .4) + ',' + n(b + 11.7) + ' h7.4', o.names ? 2.1 : 1.3, o.names ? '#668EBF' : '#D3DAE5'); }
    if (o.note) g += txt(0, 46, o.note, 12.6, { max: 42, weight: 800 });
    if (o.stamp) g += '<circle cx="15" cy="33" r="7.6" fill="#fff" fill-opacity=".7" stroke="#C0584D" stroke-width="1.9"/>' + ln('M11.4,33 l2.8,3 l4.8,-6', 2.1, '#C0584D');
    return bx(x, F, 0, 0, 0, 20, 9, 4, 'slab') + PRO.shade(x, F, -25, 25, -3, 3, 4, .2) + bx(x, F, 0, 0, 4, 27, 2.5, 52, WOOD, g);
  });
  // CopyMachine: a photocopier with a sheet on its tray. In this course: copy(), which makes an object from an object.
  // o: sheets (0 to 3 copies on the tray, default 1), highlight, enter, dim. Floor at y + 42. Outline G.copyMachine(x, y).
  var CopyMachine = made('copymachine', 'copyMachine', 42, 29, 19, 42, 28, function (o, x, F) {
    var s, i, m = o.sheets == null ? 1 : o.sheets, c, f = '#D3DAE5', K = '#7D8AA3';
    s = bx(x, F, 0, 0, 0, 27, 18, 34, { top: '#EDF0F5', side: '#BFC8D6' }) + slit(x, F, 27, 18, 21, '#BFC8D6');
    s += onL(x, F - 34, 18, PRO.drawer(-19.6, 15.4, 39.2, 7.4, f, { c: '#8592AA' }) + PRO.drawer(-19.6, 24, 39.2, 7.4, f, { c: '#8592AA' }) + pan(9.4, 3, 10.4, 6.4, '#E4F0E4', 1.2) + '<circle cx="4.8" cy="6.2" r="1.7" fill="#6CAC79"' + PRO.line('#6CAC79', .6) + '/><circle cx="0" cy="6.2" r="1.3" fill="#E6B04A"' + PRO.line('#E6B04A', .6) + '/>');
    s += onR(x, F - 34, 27, '<rect x="-13.6" y="9.4" width="24" height="5" rx="2.2" fill="' + K + '"/><path d="M-12,10.2 h20.8" stroke="#5F6E8A" stroke-width="1" stroke-linecap="round"/>');
    s += PRO.box(x, F, -26, 22, -12, 17, 33.6, 36, { t: '#C3CBD8', l: '#A9B4C6', r: '#8592AA' }, { R: 3.4, f: .4 }) + PRO.box(x, F, -27, 21, -13, 17, 35.6, 42, { t: '#93A5BE', l: '#74879F', r: '#5D6F86' }, { R: 3.8 }) + PRO.stroke(PRO.seg(x, F, [[-10, -13, 38.8, 4, -13, 38.8]]), '#C9D1DF', 1.9, .9);
    s += PRO.shade(x, F, 28, 45, -11, 8, 0, .16) + PRO.box(x, F, 26.4, 45, -11, 8, 15, 17, { t: '#DDE3EC', l: '#B4BECE', r: '#98A4B9' }, { R: 2.6, f: .5 });
    for (i = 0; i < m; i++) { c = [x, F - 17 - i * 2.6]; s += PRO.box(c[0], c[1], 25.6 + i * .8, 42.6 + i * .8, -9.4, 6.4, 0, 1.4, { t: '#FFFFFF', l: '#EDF0F5', r: '#C3CDDC' }, { R: 1, f: .3 }); }
    if (m) s += '<g transform="' + onTop(x, F - 18.4 - (m - 1) * 2.6) + '">' + ln('M30,-5 h8 M30,-1.4 h9 M30,2.2 h6', 1, '#B4BFD0') + '</g>';
    return s;
  });
  // StampDesk: a person at a desk with a large stamp. In this course: the code that checks, through which each object must go.
  // o: down (the stamp is on the paper), paper (default true), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.stampDesk(x, y).
  var StampDesk = made('stampdesk', 'stampDesk', 30, 34, 17, 46, 42, function (o, x, F) {
    var s = who(x, F, 3, 25, look(o, { shirt: 'purple', face: 'left' })), c, K = '#CFA170';
    s += table(x, F - 28, 34, 15.4, 28, WOOD, 'one');
    if (o.paper !== false) s += PRO.shade(x, F, -27, 0, -9, 9, 28, .12) + PRO.box(x, F, -27, 0, -9, 9, 28, 29, { t: '#FFFFFF', l: '#EDF0F5', r: '#C3CDDC' }, { R: 1.4, f: .3 }) + '<g transform="' + onTop(x, F - 29) + '">' + ln('M-23.6,-5 h11 M-23.6,-1 h8 M-23.6,3 h9', 1.1, '#B4BFD0') + (o.down ? '' : '<circle cx="-6.4" cy="3" r="3.8" fill="none" stroke="#D2766B" stroke-width="1.3" stroke-opacity=".75"/>') + '</g>';
    c = Q(x, F, o.down ? -13 : 17, 0, o.down ? 29 : 28);
    s += PRO.shade(c[0], c[1], -7.6, 7.6, -5.6, 5.6, 0, .22) + PRO.box(c[0], c[1], -7, 7, -5, 5, 0, 2, { t: '#8592AA', l: '#74829C', r: '#56637F' }, { R: 1.8, f: .3 }) + PRO.box(c[0], c[1], -7, 7, -5, 5, 1.8, 6.4, { t: '#E3A79C', l: '#C9695C', r: '#A54E43' }, { R: 1.8 });
    return s + PRO.cyl(c[0], c[1], 0, 0, 2, 6.2, 16, ton(K)) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 18.4) + '" rx="5.2" ry="4.4" fill="' + K + '"' + PRO.line(K, 1) + '/><ellipse cx="' + n(c[0] - 1.5) + '" cy="' + n(c[1] - 20.2) + '" rx="1.8" ry="1.1" fill="#fff" fill-opacity=".6"/>';
  });

  // Tent: a tent with a small light. In this course: the code that calls, and knows no outside program.
  // o: rip (true: a hole in it), m (its colour), highlight, enter, dim. Floor at y + 36. Outline G.tent(x, y).
  var Tent = made('tent', 'tent', 36, 34, 22, 44, 27, function (o, x, F) {
    var q = function (u, v, z) { return Q(x, F, u, v, z); }, m = o.m || '#F5C79E', e = o.m2 || PRO.mix(m, '#2B3A5C', .16), s = PRO.shade(x, F, -32, 32, -21, 21, 0, .34), T = PRO.tone(m), L = PRO.mix(m, '#FFFFFF', .42);
    // the floor, the open front with a warm light, the two flaps
    s += PRO.box(x, F, -33, 33, -21, 21, 0, 1.6, { t: '#C9D3BE', l: '#A9B69A', r: '#8E9C80' }, { R: 3, f: .4 });
    s += '<path d="' + poly([q(32, 19.4, 1.6), q(32, 0, 46), q(32, -19.4, 1.6)], 1.6) + '" fill="#7E88A0" stroke="#66718C" stroke-width=".9"/><path d="' + poly([q(32, 9, 1.8), q(32, 1, 30), q(32, -7, 1.8)], 1.6) + '" fill="#A9A4A0"/><circle cx="' + n(q(32, 2, 14)[0]) + '" cy="' + n(q(32, 2, 14)[1]) + '" r="6.6" fill="#FBDD86" fill-opacity=".45"/><circle cx="' + n(q(32, 2, 14)[0]) + '" cy="' + n(q(32, 2, 14)[1]) + '" r="2.7" fill="#FFF0C0"/>';
    s += '<path d="M' + P(q(32, 20, 1)) + ' L' + P(q(32, 11.4, 1)) + ' Q' + P(q(32, 5.6, 17)) + ' ' + P(q(32, 0, 45.6)) + ' Z" fill="' + e + '"' + PRO.line(m, .9) + ' stroke-linejoin="round"/><path d="M' + P(q(32, -20, 1)) + ' L' + P(q(32, -10, 1)) + ' Q' + P(q(32, -4.4, 17)) + ' ' + P(q(32, 0, 45.6)) + ' Z" fill="' + PRO.mix(m, '#2B3A5C', .08) + '"' + PRO.line(m, .9) + ' stroke-linejoin="round"/>';
    // the long side
    s += '<path d="M' + P(q(-31.6, -20.6, .6)) + ' Q' + P(q(0, -20, 1.6)) + ' ' + P(q(32.6, -20.6, .6)) + ' Q' + P(q(32.8, -8.4, 21)) + ' ' + P(q(33, 0, 46.6)) + ' Q' + P(q(0, 0, 43.6)) + ' ' + P(q(-32.4, 0, 46.6)) + ' Q' + P(q(-32, -8.4, 21)) + ' ' + P(q(-31.6, -20.6, .6)) + ' Z" fill="' + m + '"' + PRO.line(m, 1.1) + ' stroke-linejoin="round"/>';
    s += '<path d="M' + P(q(-31.4, -.8, 45)) + ' Q' + P(q(0, -.8, 42)) + ' ' + P(q(32, -.8, 45)) + ' L' + P(q(32.6, -4, 34)) + ' Q' + P(q(0, -4, 33)) + ' ' + P(q(-32, -4, 34)) + ' Z" fill="' + L + '" fill-opacity=".7"/>' + ln('M' + P(q(-10.6, 0, 44)) + ' Q' + P(q(-10.6, -9, 21)) + ' ' + P(q(-10.6, -20, 1.4)) + ' M' + P(q(11, 0, 44)) + ' Q' + P(q(11, -9, 21)) + ' ' + P(q(11, -20, 1.4)), .9, T, .5) + ln('M' + P(q(-30, -18.4, 4)) + ' Q' + P(q(0, -18, 5)) + ' ' + P(q(31, -18.4, 4)), .9, T, .4);
    if (o.rip) s += '<path d="M' + P(q(-12, -12, 18)) + ' l6,-8 l4.4,4.6 l7,-3 l-4.6,9 l-7.6,4 Z" fill="' + PRO.mix(m, '#46536E', .7) + '" stroke="' + L + '" stroke-width="1.3" stroke-linejoin="round"/>';
    s += rod([q(33, 0, 46), q(33, 0, 50)], 1.5, '#A9B2C4') + rod([q(-32, 0, 46), q(-32, 0, 50)], 1.5, '#A9B2C4');
    [[-31, -20, -8, -4], [32, -20, 1, -8]].forEach(function (a) { var b = q(a[0], a[1], 1), c = q(a[0] + a[2], a[1] + a[3], 0); s += ln([b, c], 1.1, '#94866F') + rod([[c[0], c[1] - 2.4], [c[0] + .6, c[1] + 1.4]], 1.5, '#CFA170'); });
    return s;
  });
  // CampHut: the reception of a campsite: a hut with a window, a person and a bell. In this course: the facade, one call for a job with steps.
  // o: the options of Person, sign (8 characters at most), highlight, enter, dim. Floor at y + 74. Outline G.campHut(x, y).
  var CampHut = made('camphut', 'campHut', 74, 33, 20, 44, 34, function (o, x, F) {
    var s = '', c, K = '#C98074';
    s += PRO.shade(x, F, -32, 32, -18, 18, 0, .2) + PRO.box(x, F, -33, 33, -19, 19, 0, 2, { t: '#EDE4D3', l: '#CDBFA6', r: '#B3A58C' }, { R: 4, f: .5 }) + bx(x, F, 0, 14, 2, 31, 3, 69, WALL, pan(-24, 10, 15, 12, '#D5E3F0') + pan(9, 10, 15, 12, '#D8E7C8'));
    s += who(x, F, -5, -3, look(o, { shirt: 'blue', face: 'left' }), .8);
    s += bx(x, F, 0, -13, 1.6, 31, 5, 22.4, { top: '#A9CB98', side: '#7FA672' }, pan(-26, 4, 52, 15.4, '#FFFFFF', 2) + txt(0, 16.2, o.sign || 'camp', 12.6, { max: 47, weight: 800 })) + PRO.box(x, F, -32, 32, -19, -7.4, 23.4, 26, { t: '#F3E6D2', l: '#D9BE96', r: '#BF9F74' }, { R: 2.4, f: .7 });
    c = Q(x, F, 19, -13, 26); s += PRO.cyl(c[0], c[1], 0, 0, 4.4, 0, 1.4, { t: '#8D99AF', l: '#74829C', r: '#56637F' }) + '<path d="M' + P([c[0] - 5.4, c[1] - 1.2]) + ' a5.4,5.6 0 0 1 10.8,0 q-5.4,2.6 -10.8,0 Z" fill="#F3CF6B"' + PRO.line('#F3CF6B', .9) + '/>' + dot([c[0], c[1] - 7.4], 1.3, '#E3B75F', 1) + ln('M' + P([c[0] - 3.2, c[1] - 3]) + ' q.8,-2 2.4,-2.4', 1, '#FFFFFF', .8);
    [-29, 29].forEach(function (u) { s += rod([Q(x, F, u, -13, 26), Q(x, F, u, -13, 73)], 2.8, '#D3B68F'); });
    c = Q(x, F, 0, -1.4); return s + PRO.roof(c[0], c[1], 31, 17.4, 71, 12, { top: '#E39B90', side: K }, '#EAD9BC', { e: 2.8, rows: 4 });
  });
  // Interpreter: a person with a green and a blue speech bubble. In this course: the adapter, which translates a request, an answer and an error.
  // o: says ('ok' | 'no'; none: two plain bubbles), m (the colour of the bubble of the other language), the options of Person, highlight, enter, dim. Floor at y + 40. Outline G.interpreter(x, y).
  var Interpreter = made('interpreter', 'interpreter', 40, 22, 22, 30, 29, function (o, x, F) {
    var s = who(x, F, 0, 0, look(o, { shirt: 'yellow', face: 'right' }), 1);
    var b = function (cx, cy, k, f, t) { var d = poly(k < 0 ? [[cx - 14, cy - 10], [cx + 14, cy - 10], [cx + 14, cy + 8], [cx + 11, cy + 8], [cx + 12, cy + 15], [cx + 4, cy + 8], [cx - 14, cy + 8]] : [[cx - 14, cy - 10], [cx + 14, cy - 10], [cx + 14, cy + 8], [cx - 4, cy + 8], [cx - 12, cy + 15], [cx - 11, cy + 8], [cx - 14, cy + 8]], 2.4); return '<path d="' + d + '" transform="translate(1.6 1.8)" fill="' + PRO.mix(f, '#2B3A5C', .24) + '"/><path d="' + d + '" fill="' + f + '"' + PRO.line(f, 1) + '/>' + t; };
    var bar = function (cx, cy, c) { return ln('M' + P([cx - 8.4, cy - 4.4]) + ' h16.8 M' + P([cx - 8.4, cy + 1.6]) + ' h10.6', 2.4, c); };
    var m = o.says === 'ok' ? function (cx, cy) { return ln('M' + P([cx - 6, cy - 1]) + ' l4.5,4.5 l8,-9', 3, '#4C8A46'); } : o.says === 'no' ? function (cx, cy) { return ln('M' + P([cx - 5, cy - 5.6]) + ' l10,9.4 m0,-9.4 l-10,9.4', 3, '#C0584D'); } : function (cx, cy) { return bar(cx, cy, '#79A565'); };
    return s + b(x - 29, F - 58, -1, '#DDF0D0', m(x - 29, F - 58)) + b(x + 29, F - 58, 1, o.m || '#CDE0F5', o.says ? m(x + 29, F - 58) : bar(x + 29, F - 58, o.m ? PRO.tone(o.m) : '#6E94C2'));
  });
  // LunchTable: a table with lunch boxes. In this course: the stock that a facade reserves and gives back.
  // o: boxes (0 to 4, default 3), held (true: one box has a name card), highlight, enter, dim. Floor at y + 26. Outline G.lunchTable(x, y).
  var LunchTable = made('lunchtable', 'lunchTable', 26, 34, 19, 46, 32, function (o, x, F) {
    var s = '', i, k = o.boxes == null ? 3 : o.boxes, c;
    s += PRO.shade(x, F, -32, 32, -17, 17, 0, .16);
    [[-29, 14], [-29, -14], [29, 14], [29, -14]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.4, 2.4, 20, WOOD); });
    s += PRO.box(x, F, -34, 34, -18, 18, 20, 24.4, { t: '#FBF8F2', l: '#DDD0BC', r: '#C3B49C' }, {}) + PRO.stroke(PRO.ringD(x, F, -30, 30, -14, 14, 4.6, 24.4), '#DDD0BC', .8, .8);
    [[-17, 8], [13, 8], [-17, -8], [13, -8]].forEach(function (q, i) {
      if (i >= k) return; var K = i % 2 ? '#8DBB7E' : '#E3A574', h, a = Q(x, F, q[0], q[1], 33.4);
      s += PRO.shade(x, F, q[0] - 9, q[0] + 9, q[1] - 5.5, q[1] + 5.5, 24.4, .18) + PRO.box(x, F, q[0] - 9, q[0] + 9, q[1] - 5.5, q[1] + 5.5, 24.4, 33.4, ton(K), { R: 2.4 }) + slit(a[0], a[1] + 9, 9, 5.5, 5.8, K) + onL(a[0], a[1], 5.5, pan(-2, 2.2, 4, 3.4, '#FBF3E2', 1));
      h = 'M' + P(Q(x, F, q[0] - 4.4, q[1], 33.2)) + ' q.4,-6.6 3.4,-5 l2.6,1.3 q3,1.6 2.8,8.2'; s += ln(h, 3, PRO.tone(K)) + ln(h, 1.8, PRO.mix(K, '#FFFFFF', .35));
      if (o.held && i === k - 1) s += rod([[a[0] + 1, a[1]], [a[0] + 1, a[1] - 13]], 1.5, '#A9B2C4') + pan(a[0] - 9, a[1] - 27, 20, 14, '#FFFFFF', 1.8) + ln('M' + P([a[0] - 5, a[1] - 22]) + ' h12', 2, '#668EBF') + ln('M' + P([a[0] - 5, a[1] - 17.6]) + ' h7', 1.3, '#C3CDDC');
    });
    return s;
  });

  // CastleGate: a gate tower with a guard and a toll sign. In this course: a decorator, one layer with one rule around the object in it.
  // o: sign (6 characters at most), m (the colour of its flag), guard (default true), the options of Person, highlight, enter, dim. Floor at y + 66. Outline G.castleGate(x, y).
  var CastleGate = made('castlegate', 'castleGate', 66, 30, 15, 40, 33, function (o, x, F) {
    var K = function (k) { return PRO.mix('#CBC2B4', '#3F4A66', k); }, s, c, g;
    g = '<path d="M-14,65.4 V46 Q-14,30.6 0,30.6 Q14,30.6 14,46 V65.4 Z" fill="#EDE7DC" stroke="#A69D8E" stroke-width=".9"/>' + ln('M-14,46 h2.8 M-12.4,38.6 l2.4,1.4 M-7.4,33 l1.6,2.4 M0,30.8 v2.8 M7.4,33 l-1.6,2.4 M12.4,38.6 l-2.4,1.4 M14,46 h-2.8 M-14,56 h2.8 M14,56 h-2.8', .8, '#A69D8E', .8) + '<path d="M-11,65.4 V46.4 Q-11,33.8 0,33.8 Q11,33.8 11,46.4 V65.4 Z" fill="' + K(.52) + '"/><path d="M-11,65.4 l4,-4.4 h18 v4.4 Z" fill="' + K(.18) + '"/>';
    g += ln('M-6,36.4 V44 M0,34.4 V44 M6,36.4 V44 M-10,41 H10', 1.6, K(.24)) + pan(-21.6, 10, 43.2, 16, '#FFFFFF', 2) + (o.sign ? txt(0, 22.8, o.sign, 12.6, { max: 39, weight: 800 }) : ln('M-14,16 h28 M-14,20.4 h18', 1.7, '#C3CDDC'));
    s = PRO.shade(x, F, -30, 30, -13, 13, 0, .3) + bx(x, F, 0, 0, 0, 30, 13, 66, STONE) + ln(PRO.seg(x, F, [[-24, -13, 24, -17, -13, 24], [17, -13, 30, 23, -13, 30], [18, -13, 12, 24, -13, 12], [30, -7, 20, 30, 0, 20], [30, 1, 42, 30, 7, 42], [30, -6, 54, 30, 0, 54]]), 1, '#A69D8E', .7) + onL(x, F - 66, 13, g);
    s += PRO.box(x, F, -31.4, 31.4, -14.4, 14.4, 63.4, 67.4, { t: '#F1EDE5', l: '#D6CEC1', r: '#B3AA9B' }, { R: 6, f: .8 });
    [10.4, -10.4].forEach(function (v) { [-26, -9, 9, 26].forEach(function (u) { s += PRO.box(x, F, u - 4.6, u + 4.6, v - 3, v + 3, 67, 74, { t: '#F1EDE5', l: '#CBC2B4', r: '#A9A092' }, { R: 1.6 }); }); if (v > 0) { c = Q(x, F, 24, 6, 67.4); s += flag(c[0], c[1], 32, o.m || '#E38176'); } });
    if (o.guard !== false) s += who(x, F, 33, -13, look(o, { shirt: 'purple', face: 'left' }), .8);
    return s;
  });
  // Castle: a small castle or an old town hall with three towers. In this course: the real object behind the layers, or behind the proxy.
  // o: open (the door), busy (true: a red flag), highlight, enter, dim. Floor at y + 50. Outline G.castle(x, y).
  var Castle = made('castle', 'castle', 50, 34, 24, 46, 54, function (o, x, F) {
    var s, c = Q(x, F, 0, 0, 42), B = '#8FA6C4', D1 = '#B48A5E', g;
    s = tower(x, F, -24, 18, 58, B, [36]) + tower(x, F, 26, 18, 62, B, [40, 22]) + PRO.shade(x, F, -30, 30, -18, 18, 0, .3) + bx(x, F, 0, 0, 0, 30, 18, 42, STONE) + slit(x, F, 30, 18, 35, STONE.side);
    s += ln(PRO.seg(x, F, [[-14, -18, 24, -8, -18, 24], [10, -18, 8, 16, -18, 8], [15, -18, 30, 21, -18, 30], [30, -8, 14, 30, -2, 14], [30, 2, 26, 30, 8, 26]]), 1, '#A69D8E', .7) + flag(c[0], c[1], 32, o.busy ? '#D2665A' : '#F3CF6B');
    [-24, -12, 0, 12, 24].forEach(function (u) { s += PRO.box(x, F, u - 3.8, u + 3.8, -17.4, -11.4, 41.6, 48, { t: '#F1EDE5', l: '#CBC2B4', r: '#A9A092' }, { R: 1.6 }); });
    g = '<path d="M-8,41.4 V26 Q-8,13.6 3,13.6 Q14,13.6 14,26 V41.4 Z" fill="#EDE7DC" stroke="#A69D8E" stroke-width=".9"/><path d="M-5.2,41.4 V26.4 Q-5.2,16.6 3,16.6 Q11.2,16.6 11.2,26.4 V41.4 Z" fill="' + (o.open ? '#FBE3A0' : D1) + '"' + PRO.line(o.open ? '#E3B75F' : D1, .9) + '/>';
    g += o.open ? '<path d="M-4.8,41 V26.4 Q-4.8,22 -2.6,19.4 V37.4 Z" fill="' + D1 + '"' + PRO.line(D1, .7) + '/><path d="M11,41 V26.4 Q11,22 8.8,19.4 V37.4 Z" fill="' + PRO.mix(D1, '#FFFFFF', .2) + '"' + PRO.line(D1, .7) + '/>' : ln('M3,17 V41 M-1.4,19 V41 M7.4,19 V41', .8, '#7E6144', .7) + ln('M-4.6,28 h15.2 M-4.6,36 h15.2', 1.2, '#7E6144', .5);
    g += [18.2].map(function (a) { return '<path d="M' + a + ',26 v-5.6 a2.7,2.7 0 0 1 5.4,0 v5.6 Z" fill="#74829C" stroke="#F3EFE8" stroke-width="1.3"/>'; }).join('');
    return s + onL(x, F - 42, 18, g) + tower(x, F, -30, -18, 50, '#D98A7E', [28, 10]);
  });
  // FarmCart: a farmer with a cart. In this course: a call that goes through the layers, with its value.
  // o: load (0 to 3 sacks, default 2), the options of Person, highlight, enter, dim. Floor at y + 34. Outline G.farmCart(x, y).
  var FarmCart = made('farmcart', 'farmCart', 34, 36, 16, 46, 36, function (o, x, F) {
    var s = '', i, c, k = o.load == null ? 2 : o.load, W = '#C49567';
    function wheel(u, v, back) { var c = Q(x, F, u, v, 9.6), i, d = '', a, f = back ? PRO.mix(W, '#2B3A5C', .2) : W; for (i = 0; i < 4; i++) { a = i * .7854 + .2; d += 'M' + n(-Math.cos(a) * 6.8) + ',' + n(-Math.sin(a) * 6.8) + ' L' + n(Math.cos(a) * 6.8) + ',' + n(Math.sin(a) * 6.8) + ' '; }
      return '<g transform="matrix(1 .5 0 1 ' + P([c[0] + 1.8, c[1] - .9]) + ')"><circle r="8.2" fill="none" stroke="' + PRO.tone(W) + '" stroke-width="3.6"/><circle r="8.2" fill="none" stroke="' + PRO.mix(W, '#2B3A5C', .3) + '" stroke-width="2.4"/></g><g transform="matrix(1 .5 0 1 ' + P(c) + ')">' + ln(d, 2.4, PRO.tone(W)) + ln(d, 1.3, PRO.mix(f, '#FFFFFF', .2)) + '<circle r="8.2" fill="none" stroke="' + PRO.tone(W) + '" stroke-width="3.8"/><circle r="8.2" fill="none" stroke="' + f + '" stroke-width="2.5"/><circle r="2.5" fill="#E8B95F"' + PRO.line('#E8B95F', .9) + '/></g>'; }
    s += PRO.shade(x, F, -30, 8, -12, 12, 0, .26) + wheel(-11, 13, true) + who(x, F, 27, 3, look(o, { shirt: 'orange', face: 'right' }), .95);
    s += rod([Q(x, F, 9, 8, 15), Q(x, F, 25, 6, 23)], 2.4, W) + bx(x, F, -11, 0, 11.4, 21, 11, 9.6, { top: '#DDB98E', side: W });
    c = Q(x, F, -11, 0, 21); s += slit(c[0], c[1] + 9.6, 21, 11, 5, W) + PRO.plate(c[0], c[1], -18.4, 18.4, -8.4, 8.4, .1, '#C9A172', { R: 2.6, e: .8 }) + ln(PRO.seg(x, F, [[-25, -11, 12.6, -25, -11, 20], [3, -11, 12.6, 3, -11, 20]]), 1.9, PRO.mix(W, '#6B5A48', .25), .6);
    for (i = 0; i < k; i++) { c = Q(x, F, [-22, -3, -12.6][i], [1, 0, 0][i], [21, 21, 33][i]); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + .6) + '" rx="10" ry="4" fill="#1B2B4D" fill-opacity=".12"/><path d="M' + P([c[0] - 9.4, c[1] - .6]) + ' q-3,-11 5.4,-14.6 l-2.4,-4 q-.6,-1.4 1,-1.4 h10.8 q1.6,0 1,1.4 l-2.4,4 q9,4 5.6,15 q-9,4.6 -19,-.4 Z" fill="#EBD8B6"' + PRO.line('#DCC296', 1) + ' stroke-linejoin="round"/><path d="M' + P([c[0] + 5, c[1] - 14]) + ' q6.6,4 4,13.4 q-3,1.8 -6.4,2 q5.4,-6 2.4,-15.4 Z" fill="#C9AC7E" fill-opacity=".45"/>' + ln('M' + P([c[0] - 4.4, c[1] - 15]) + ' q4.4,1.8 8.8,0', 1.9, '#B08A5C') + ln('M' + P([c[0] - 6.4, c[1] - 9]) + ' q-1,3.4 -.4,6', 1.3, '#FFFFFF', .7); }
    return s + rod([Q(x, F, 9, -9, 15), Q(x, F, 24.4, -5.6, 21.4)], 2.4, W) + wheel(-12, -13);
  });

  // Hamper: an open picnic hamper with bread, jam and a small box. In this course: a composite, a box that asks its contents, and a flyweight that many orders share.
  // o: small (default true: the small box), champagne (true: a bottle in it), closed (the lid, with tape), card (6 characters at most: a name card on it), highlight, enter, dim.
  // Floor at y + 28. Outline G.hamper(x, y).
  var Hamper = made('hamper', 'hamper', 28, 34, 22, 48, 56, function (o, x, F) {
    var W = { top: '#DDB780', side: '#C79B63' }, g = '', s = '', c, L = '#E3C08F';
    if (o.card) g += pan(-24, 6, 48, 16, '#FFFFFF', 2) + txt(0, 18.4, o.card, 12.6, { max: 44, weight: 800 });
    if (!o.closed) { s += PRO.run(x, F, 'u', [[20, 25, 1], [25, 51, 2.4], [27.6, 50.4, 2.4], [22.6, 24.6, 1]], -33.6, 33.6, { t: PRO.mix(L, '#FFFFFF', .4), m: L, d: PRO.mix(L, '#2B3A5C', .18) }, 2); [.3, .55, .8].forEach(function (k) { s += ln([Q(x, F, -30, 20 + 5 * k, 25 + 26 * k), Q(x, F, 30, 20 + 5 * k, 25 + 26 * k)], .9, PRO.tone(L), .55); }); }
    s += bx(x, F, 0, 0, 0, 34, 22, 28, W) + weave(x, F, 34, 22, 28, W.side) + g;
    if (o.card) s = s.slice(0, -g.length) + onL(x, F - 28, 22, g);
    if (o.closed) { s += PRO.box(x, F, -35, 35, -23, 23, 27.6, 33, { t: '#E9CDA0', l: '#D3AA72', r: '#B08B5C' }, {}); return s + '<path d="' + poly([Q(x, F, -5, -22.6, 33), Q(x, F, -5, 22.6, 33), Q(x, F, 5, 22.6, 33), Q(x, F, 5, -22.6, 33)], .6) + '" fill="#CFE6EE" stroke="#8FB4C4" stroke-width=".8"/><path d="' + poly([Q(x, F, -5, -23, 32.6), Q(x, F, 5, -23, 32.6), Q(x, F, 5, -23, 23), Q(x, F, -5, -23, 23)], .6) + '" fill="#B7D6E0" stroke="#8FB4C4" stroke-width=".8"/>'; }
    // the cloth, with soft checks
    c = Q(x, F, 0, 0, 28); s += PRO.plate(c[0], c[1], -30.4, 30.4, -18.4, 18.4, .1, '#F4CBD5', { R: 5, e: .9 }) + '<g transform="' + onTop(c[0], c[1]) + '"><path d="M-20,-18 V18 M-7,-18 V18 M7,-18 V18 M20,-18 V18 M-30,-9 H30 M-30,1 H30 M-30,11 H30" stroke="#FFFFFF" stroke-opacity=".6" stroke-width="2.2"/></g>';
    c = Q(x, F, -18, 6, 30); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 3) + '" rx="13.4" ry="4.6" fill="#1B2B4D" fill-opacity=".12"/><path d="M' + P([c[0] - 13, c[1] + 1]) + ' q0,-12 13,-12 q14,1 13,11 q-1,4.4 -13,4.4 q-13,0 -13,-3.4 Z" fill="#DCAE74"' + PRO.line('#DCAE74', 1) + '/>' + ln('M' + P([c[0] - 5.6, c[1] - 7]) + ' l3,5 M' + P([c[0] + .6, c[1] - 8.6]) + ' l3,5 M' + P([c[0] + 6.6, c[1] - 7.4]) + ' l2.4,4', 1.8, '#F3DDB4');
    if (o.small !== false) { s += PRO.shade(x, F, 4, 28, -2, 14, 28, .16) + PRO.box(x, F, 5, 27, -1, 13, 28, 37, ton('#D3AE7C'), { R: 2.4 }) + slit(Q(x, F, 16, 6)[0], Q(x, F, 16, 6)[1] - 28, 11, 7, 6, '#D3AE7C'); if (!o.champagne) s += PRO.box(x, F, 11, 21, 2, 10, 37, 44, ton('#8DBB7E'), { R: 1.8 }); }
    if (o.champagne) { c = Q(x, F, 16, 6, o.small !== false ? 37 : 28); s += '<path d="M' + P([c[0] - 5.5, c[1]]) + ' v-16 q0,-5 3,-8 v-8 h5 v8 q3,3 3,8 v16 q-5.5,4 -11,0 Z" fill="#6FA78A"' + PRO.line('#6FA78A', 1) + ' stroke-linejoin="round"/>' + pan(c[0] - 3.2, c[1] - 34, 6.4, 8.4, '#F0C868', 1.4) + pan(c[0] - 5, c[1] - 13, 10, 8, '#FFFFFF', 1) + ln('M' + P([c[0] - 3.6, c[1] - 15.4]) + ' q.2,-4 2,-6', 1.1, '#FFFFFF', .7); }
    c = Q(x, F, -3, -9, 28); return s + PRO.shade(c[0], c[1], -5, 5, -5, 5, 0, .16) + PRO.cyl(c[0], c[1], 0, 0, 4.7, 0, 10, { t: '#E9A99F', l: '#D3796C', r: '#AF584C' }) + PRO.cyl(c[0], c[1], 0, 0, 5.1, 9.6, 13, { t: '#FFFFFF', l: '#EDF0F5', r: '#C3CDDC' }) + ln('M' + P([c[0] - 3.8, c[1] - 1.6]) + ' v-3.4', 1.2, '#FFFFFF', .5);
  });
  // TagDrawer: a cabinet with ready number tags. In this course: the pool of a flyweight, such as the cache of Integer.
  // o: tags (a list of two texts of 3 characters at most on the two tags in front), open (a drawer is open), highlight, enter, dim. Floor at y + 50. Outline G.tagDrawer(x, y).
  var TagDrawer = made('tagdrawer', 'tagDrawer', 50, 28, 17, 38, 36, function (o, x, F) {
    var g = '', i, j, c, s, M = { top: '#B3D1A4', side: '#8DB57F' }, f = '#D9E9CC';
    for (i = 0; i < 3; i++) for (j = 0; j < 2; j++) g += PRO.drawer(-21.4 + j * 22.2, 5 + i * 14.2, 20.6, 12, f, { c: '#7D9A72' }) + pan(-15 + j * 22.2, 11.4 + i * 14.2, 7.8, 3.6, '#FFFFFF', .8);
    s = bx(x, F, 0, 0, 0, 28, 16, 50, M) + onL(x, F - 50, 16, g);
    if (o.open) { c = Q(x, F, -11, -21.4, 45); s += PRO.shade(c[0], c[1] + 12, -10, 10, -5, 5, 0, .14) + PRO.box(x, F, -21.4, -.8, -26, -15.6, 33, 45, { t: '#EEF5E7', l: f, r: '#A9C09C' }, { R: 1.2 }) + PRO.well(c[0], c[1], -8.6, 8.6, -3.4, 4.6, 0, 3, 1, '#9CB28E', '#C7D8BA') + onL(c[0], c[1], 4.6, pan(-3.9, 5.6, 7.8, 3.6, '#FFFFFF', .8)); }
    (o.tags || []).forEach(function (t, i) { c = Q(x, F, -11 + i * 27, i * 2, 50); s += PRO.cyl(c[0], c[1], 0, 0, 3, 0, 2, { t: '#C9D1DF', l: '#A9B4C6', r: '#7D8AA3' }) + rod([[c[0], c[1] - 2], [c[0], c[1] - 11]], 1.6, '#A9B2C4') + pan(c[0] - 13, c[1] - 26.4, 28, 17.4, '#D9BC72', 2.4) + pan(c[0] - 14, c[1] - 27.4, 28, 17.4, '#FCE3A6', 2.4) + txt(c[0], c[1] - 14.2, t, 12.6, { max: 24, weight: 800 }); });
    return s;
  });

  // PostCounter: a post counter with scales, a parcel and a person. In this course: the context, the code that stays the same and asks a strategy.
  // o: parcel (default true), the options of Person, highlight, enter, dim. Floor at y + 30. Outline G.postCounter(x, y).
  var PostCounter = made('postcounter', 'postCounter', 30, 36, 17, 48, 42, function (o, x, F) {
    var s = who(x, F, 5, 25, look(o, { shirt: 'blue', face: 'left' })), c;
    s += table(x, F - 28, 36, 15.4, 28, { top: '#F6D88E', side: '#DDB25E' }, pan(-28, 7, 56, 15.6, '#FFF6DF', 2.2) + pan(-9.4, 9.2, 18.8, 11.4, '#FFFFFF', 1.4) + ln('M-8.4,10.4 L0,16.2 L8.4,10.4', 1.1, '#8F9CB4') + ln('M-24,12.4 h8 M-24,17 h8 M16,12.4 h8 M16,17 h8', 1.3, '#E3CB96'));
    // the scales: a foot with a dial, and the plate on it
    s += PRO.shade(x, F, -28, -6, -8, 8, 28, .2) + PRO.box(x, F, -27, -7, -7.6, 7.6, 28, 32, { t: '#C3CBD8', l: '#A9B4C6', r: '#7D8AA3' }, { R: 2.4 }) + PRO.box(x, F, -29, -5, -9, 9, 32.6, 34.4, { t: '#F4F6FA', l: '#D3DAE5', r: '#A9B4C6' }, { R: 2.8, f: .5 });
    if (o.parcel !== false) s += parcel(x, F, -17, 0, 34.4, 8.6, 6.8, 12);
    c = Q(x, F, 20, -3, 28); return s + PRO.shade(c[0], c[1], -9, 9, -2, 3, 0, .2) + leaf(c[0], c[1], -8.6, 8.6, 0, 14.6, '#FFFFFF', .8) + onL(c[0], c[1] - 14.6, .8, pan(3.2, 2.2, 3.8, 4.4, '#E38C80', .7) + ln('M-6,7 h7 M-6,10 h5', 1.1, '#A9B4C8'));
  });
  // Drone: a drone with a parcel, over its landing mat. In this course: a new constant of an enum, a case with no price.
  // o: mark (true: a question mark), load (default true), highlight, enter, dim. Floor at y + 34. Outline G.drone(x, y).
  var Drone = made('drone', 'drone', 34, 28, 22, 40, 40, function (o, x, F) {
    var s, c = Q(x, F, 0, 0, 34), q, V = '#CBB9E6';
    s = PRO.plate(x, F, -26, 26, -20, 20, .1, '#E9E0F6', { R: 7, e: 1 }) + '<g transform="' + onTop(x, F) + '"><rect x="-21.6" y="-15.6" width="43.2" height="31.2" rx="5" fill="none" stroke="' + V + '" stroke-width="1.2" stroke-dasharray="4 3"/><circle r="11" fill="none" stroke="' + V + '" stroke-width="1.8"/></g>' + PRO.shade(x, F, -10, 10, -8, 8, 0, .2);
    function arm(a) { q = Q(x, F, a[0], a[1], 36); return rod([c, q], 2.6, '#B4BECE') + PRO.cyl(q[0], q[1] + 2.4, 0, 0, 2.2, 0, 6, { t: '#8D99AF', l: '#74829C', r: '#56637F' }) + '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] - 5.4) + '" rx="12" ry="4" fill="#CDE0F5" fill-opacity=".6" stroke="#8FB0D3" stroke-opacity=".7" stroke-width=".8"/>' + ln('M' + P([q[0] - 10, q[1] - 6.8]) + ' L' + P([q[0] + 10, q[1] - 4]), 2, '#8592AA') + '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 5.6) + '" r="1.5" fill="#56637F"/>'; }
    s += [[-23, 15], [23, 15]].map(arm).join('');
    if (o.load !== false) s += parcel(x, F, 0, 0, 7, 9, 7, 12) + rod([Q(x, F, -5, 0, 19), Q(x, F, -5, 0, 31)], 1.2, '#A9B2C4') + rod([Q(x, F, 5, 0, 19), Q(x, F, 5, 0, 31)], 1.2, '#A9B2C4');
    s += PRO.box(x, F, -9.6, 9.6, -8, 8, 30.4, 39, { t: '#FFFFFF', l: '#DDE3EC', r: '#A9B4C6' }, { R: 4.4 }) + onL(x, F - 39, 8, '<circle cx="0" cy="4.6" r="2.6" fill="#56637F"/><circle cx="0" cy="4.6" r="1.5" fill="#D2766B"/><circle cx="-.6" cy="4" r=".5" fill="#fff"/>');
    s += [[-23, -15], [23, -15]].map(arm).join('');
    if (o.mark) s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 26) + '" r="11" fill="#FDE3DF"' + PRO.line('#E9A79D', 1.1) + '/>' + txt(c[0], c[1] - 20.8, '?', 15, { weight: 800 });
    return s;
  });
  // StepCard: a large card with the steps of a job, and one blank. In this course: a template method with its hook.
  // o: blank (8 characters at most: the words in the blank), bad (true: the blank is red), done (0 to 3 ticks), highlight, enter, dim. Floor at y + 62. Outline G.stepCard(x, y).
  var StepCard = made('stepcard', 'stepCard', 62, 30, 10, 40, 19, function (o, x, F) {
    var g = pan(-26.4, 4, 52.8, 50.4, '#FFFFFF', 2.2), k = o.done || 0;
    [[10, 0], [42, 2]].forEach(function (q) { g += tick(-22, q[0], 8.2, q[1] < k) + ln('M-9,' + (q[0] + 4) + ' h30', 2.6, '#7FA3CF'); });
    g += '<rect x="-23" y="22" width="46" height="16.6" rx="2.2" fill="' + (o.bad ? '#F8C9C2' : o.blank ? '#FFF1CC' : '#F6F8FB') + '" stroke="' + (o.bad ? '#D98A7E' : o.blank ? '#DDBB6A' : '#A9B4C8') + '" stroke-width=".9"' + (o.blank ? '' : ' stroke-dasharray="3 2"') + '/>' + (o.blank ? txt(0, 34.6, o.blank, 12.6, { max: 42, weight: 800 }) : ln('M-16,30.4 h32', 1.5, '#C3CDDC'));
    return bx(x, F, 0, 0, 0, 22, 9, 4, 'slab') + PRO.shade(x, F, -28, 28, -3, 3, 4, .2) + bx(x, F, 0, 0, 4, 30, 2.5, 58, { top: '#A9CB98', side: '#7FA672' }, g);
  });

  // Windmill: a windmill. In this course: the order desk, the subject that rings one time.
  // o: lit (light in the window), highlight, enter, dim. Floor at y + 62. Outline G.windmill(x, y).
  var Windmill = made('windmill', 'windmill', 62, 26, 24, 40, 42, function (o, x, F) {
    var t = F - 62, c = [x - 3, t + 3], i, W = '#F6ECDA', R = '#D98A7E', g, r, s;
    s = PRO.shade(x, F + 2, -23, 23, -23, 23, 0, .22) + PRO.cyl(x, F + 2, 0, 0, 23.4, 0, 3, { t: '#CFE5C1', l: '#A9CB98', r: '#8DB07C' }) + PRO.shade(x, F, -14, 15, -14, 14, 0, .22);
    g = PRO.across([[0, PRO.mix(W, '#2B3A5C', .06)], [.3, '#FFFBF3'], [.6, '#EBDCC2'], [1, '#C9B593']]); r = PRO.across([[0, PRO.mix(R, '#FFFFFF', .14)], [.32, PRO.mix(R, '#FFFFFF', .34)], [.66, R], [1, PRO.mix(R, '#2B3A5C', .2)]]);
    s += '<defs>' + g.d + r.d + '</defs><path d="M' + P([x - 20.6, F - 2]) + ' L' + P([x - 13.4, t]) + ' H' + n(x + 13.4) + ' L' + P([x + 20.6, F - 2]) + ' q.2,1.4 -1,2.6 q-7.6,6.6 -19.6,6.6 q-12,0 -19.6,-6.6 q-1.2,-1.2 -1,-2.6 Z" fill="url(#' + g.id + ')"' + PRO.line('#E3D2B4', 1.1) + ' stroke-linejoin="round"/>' + ln('M' + P([x - 18.4, F - 17]) + ' q18.4,11 36.8,0 M' + P([x - 15.8, F - 41]) + ' q15.8,9 31.6,0', .9, '#C3AE8A', .6);
    s += '<path d="M' + P([x - 15.6, t + 1.6]) + ' Q' + P([x - 11, t - 18]) + ' ' + P([x, t - 19]) + ' Q' + P([x + 11, t - 18]) + ' ' + P([x + 15.6, t + 1.6]) + ' q-15.6,9.4 -31.2,0 Z" fill="url(#' + r.id + ')"' + PRO.line(R, 1.1) + ' stroke-linejoin="round"/>';
    s += '<path d="M' + P([x - 8.4, F + 5.2]) + ' v-14.4 a8.4,8.4 0 0 1 16.8,0 v14.4 q-8.4,1.8 -16.8,0 Z" fill="#EDE2CC" stroke="#B9A47E" stroke-width=".8"/><path d="M' + P([x - 6, F + 5.4]) + ' v-14 a6,6 0 0 1 12,0 v14 q-6,1.2 -12,0 Z" fill="#B48A5E"' + PRO.line('#B48A5E', .9) + '/>' + ln('M' + P([x, F + 5.6]) + ' v-19', .8, '#7E6144', .7) + pan(x - 6.4, F - 38.6, 12.8, 12.8, '#FBF6EA', 2) + pan(x - 4.6, F - 36.8, 9.2, 9.2, o.lit ? '#FBD86F' : '#BCCDE0', 1.2) + ln('M' + P([x, F - 36.4]) + ' v8.4 M' + P([x - 4.2, F - 32.2]) + ' h8.4', .9, '#FBF6EA');
    for (i = 0; i < 4; i++) s += '<g transform="translate(' + P(c) + ') rotate(' + (20 + i * 90) + ')"><rect x="1" y="-37" width="10" height="28" rx="1.4" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".9"/>' + ln('M1.4,-30 h9.2 M1.4,-23 h9.2 M1.4,-16 h9.2 M6,-36.6 v27.2', .8, '#B4BFD0') + rod('M0,-1 V-38', 2, '#C49A68') + '</g>';
    return s + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="4.2" fill="#D3A566"' + PRO.line('#D3A566', 1) + '/><circle cx="' + n(c[0] - 1) + '" cy="' + n(c[1] - 1.2) + '" r="1.3" fill="#fff" fill-opacity=".6"/>';
  });
  // SlipPin: a wooden block with a metal pin and the paper slips on it. In this course: the history of commands, or the outbox table.
  // o: slips (a list of texts of 8 characters at most, the top one last, 3 at most), bad (the index of a wrong slip), highlight, enter, dim. Floor at y + 24. Outline G.slipPin(x, y).
  var SlipPin = made('slippin', 'slipPin', 24, 22, 16, 34, 50, function (o, x, F) {
    var s = '', L = o.slips || [], c = Q(x, F, 0, 0, 7), y0 = c[1] - 4;
    s += bx(x, F, 0, 0, 0, 22, 16, 7, WOOD) + PRO.shade(c[0], c[1], -8, 8, -8, 8, 0, .18) + PRO.cyl(c[0], c[1], 0, 0, 7.8, 0, 3.4, { t: '#A9B4C6', l: '#8592AA', r: '#647391' }) + PRO.cyl(c[0], c[1], 0, 0, 2.6, 3.4, 5.4, { t: '#C9D1DF', l: '#A9B4C6', r: '#7D8AA3' }) + rod([[c[0], y0 - 1], [c[0], y0 - 57]], 2, '#A9B2C4') + '<circle cx="' + n(c[0]) + '" cy="' + n(y0 - 58) + '" r="2.6" fill="#D2766B"' + PRO.line('#D2766B', .9) + '/><circle cx="' + n(c[0] - .8) + '" cy="' + n(y0 - 58.8) + '" r=".8" fill="#fff" fill-opacity=".7"/>';
    L.forEach(function (t, i) { var b = y0 - 4 - i * 19; s += '<g transform="rotate(' + [-2, 2.4, -1.5][i % 3] + ' ' + P([c[0], b]).replace(',', ' ') + ')"><rect x="' + n(c[0] - 30) + '" y="' + n(b - 15.6) + '" width="62" height="17" rx="2.2" fill="#1B2B4D" fill-opacity=".12"/>' + pan(c[0] - 31, b - 17, 62, 17, o.bad === i ? '#F8C9C2' : '#FFFFFF', 2.2) + txt(c[0], b - 4, t, 12.6, { max: 55, weight: 700 }) + '</g>'; });
    return s;
  });

  // Teapot: a teapot on a small table. In this course: the thing that a request is about.
  // o: crack (true), wrap (true: it is in paper), n (1 or 2 teapots), m (its colour), gone (true: an empty table), highlight, enter, dim. Floor at y + 24. Outline G.teapot(x, y).
  var Teapot = made('teapot', 'teapot', 24, 28, 18, 40, 30, function (o, x, F) {
    var s = PRO.shade(x, F, -26, 26, -16, 16, 0, .16), m = o.m || '#AAC9E9', T = PRO.tone(m), D2 = PRO.mix(m, '#2B3A5C', .2);
    function pot(c) {
      var X = c[0], Y = c[1], g = PRO.rg(X - 5, Y - 14, 21, [[0, PRO.mix(m, '#FFFFFF', .5)], [.5, m], [1, D2]]), r, h = 'M' + P([X + 11, Y - 15]) + ' q11,-3.4 10.4,5 q-.8,7.6 -11,6.6';
      r = '<ellipse cx="' + n(X + 1) + '" cy="' + n(Y + 1.6) + '" rx="12" ry="4" fill="#1B2B4D" fill-opacity=".13"/><defs>' + g.d + '</defs>' + ln(h, 4.4, T) + ln(h, 3, m) + '<path d="M' + P([X - 10, Y - 3.6]) + ' q-9,-1.4 -12.4,-14 q-.4,-1.6 1.2,-2 l2.4,-.5 q1.4,-.2 2,1.2 q2.6,6.6 8,7.4 Z" fill="' + m + '"' + PRO.line(m, 1) + ' stroke-linejoin="round"/>';
      r += '<path d="M' + P([X - 13.4, Y - 9.4]) + ' q0,-12.6 13.4,-12.6 q13.4,0 13.4,12.6 q0,8.4 -6.4,11 q-7,2 -14,0 q-6.4,-2.6 -6.4,-11 Z" fill="url(#' + g.id + ')"' + PRO.line(m, 1.1) + '/>' + ln('M' + P([X - 12.6, Y - 7]) + ' q12.6,5.4 25.2,0', 1.3, '#FFFFFF', .7) + '<path d="M' + P([X - 8.4, Y - 20]) + ' q1,-5 8.4,-5 q7.4,0 8.4,5 q-8.4,4.4 -16.8,0 Z" fill="' + PRO.mix(m, '#FFFFFF', .45) + '"' + PRO.line(m, 1) + ' stroke-linejoin="round"/>' + dot([X, Y - 26.2], 2.3, '#F0C868', 1.2);
      if (o.crack) r += ln('M' + P([X - 2, Y - 18.4]) + ' l4.4,4.4 l-4.4,3.8 l3.6,5 l-1.6,3', 1.7, '#B8584C');
      return r;
    }
    [[-23, 13], [-23, -13], [23, 13], [23, -13]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.2, 2.2, 20, WOOD); });
    s += PRO.box(x, F, -28, 28, -17, 17, 20, 24.4, { t: '#F0E2CC', l: '#D9BE96', r: '#BF9F74' }, {});
    if (o.gone) { var c0 = Q(x, F, 0, -2, 24.4); return s + '<ellipse cx="' + n(c0[0]) + '" cy="' + n(c0[1]) + '" rx="11" ry="5.4" fill="none" stroke="#D3B68F" stroke-width="1.4" stroke-opacity=".7"/>'; }
    if (o.n === 2) return s + sized(Q(x, F, 14, 4, 26), .8, pot(Q(x, F, 14, 4, 26))) + sized(Q(x, F, -14, -3, 26), .8, pot(Q(x, F, -14, -3, 26)));
    return s + pot(Q(x, F, 0, -2, 26)) + (o.wrap ? ln('M' + P([x - 14, F - 33.6]) + ' q13,4.4 26,0', 3.4, '#D98A7E') + ln('M' + P([x - 1, F - 32]) + ' q-7,-6.6 -7,-1.6 q1,3 7,1.6 q7,-6.4 7,-1.6 q-1,3 -7,1.6', 1.7, '#D98A7E') : '');
  });
  // PlanBoard: a board with five columns and one card. In this course: the states of an order, and the transition function.
  // o: at (1 to 5: the column of the card), bad (true: the card is red), card (6 characters at most: a name under the columns), highlight, enter, dim. Floor at y + 60. Outline G.planBoard(x, y).
  var PlanBoard = made('planboard', 'planBoard', 60, 36, 10, 44, 22, function (o, x, F) {
    var g = pan(-32.4, 4, 64.8, 47, '#FFFFFF', 2.2), i, C = ['#CDE0F5', '#FFEFC4', '#F7D3B0', '#D1E9BC', '#E7DDF5'];
    for (i = 0; i < 5; i++) g += pan(-30.4 + i * 12.4, 6.6, 11.2, 6.4, C[i], 1.6) + (i ? ln('M' + n(-31 + i * 12.4) + ',16.4 v' + (o.card ? 15.4 : 31), 1, '#C3CDDC') : '');
    if (o.at) { i = -30.2 + (o.at - 1) * 12.4; g += '<rect x="' + n(i + .9) + '" y="18" width="10.6" height="13" rx="1.6" fill="#1B2B4D" fill-opacity=".14"/>' + pan(i, 17, 10.8, 13, o.bad ? '#DE8478' : '#FBD86F', 1.6) + ln('M' + n(i + 2.4) + ',21.6 h6 M' + n(i + 2.4) + ',25 h4', 1.4, o.bad ? '#FFFFFF' : '#A98A3E'); }
    if (o.card) g += txt(0, 46, o.card, 12.6, { max: 58, weight: 800 });
    return bx(x, F, -24, 0, 0, 5, 9, 4, 'slab') + bx(x, F, 24, 0, 0, 5, 9, 4, 'slab') + bx(x, F, 0, 0, 4, 36, 2.5, 56, WOOD, g);
  });

  // PantryShelf: a shelf with bread, jam and milk. In this course: a structure with different kinds, or the state that a memento keeps.
  // o: bread, jam, milk, peas (true: the thing is there; default bread, jam and milk), sign (6 characters at most), highlight, enter, dim. Floor at y + 56. Outline G.pantryShelf(x, y).
  var PantryShelf = made('pantryshelf', 'pantryShelf', 56, 31, 12, 42, 40, function (o, x, F) {
    var on = function (k) { return o[k] == null ? k !== 'peas' : o[k]; }, S = '#EAD9C0', g, s, c, i, d, sh = function (y) { return '<path d="M-24.6,' + y + ' l3.4,-3.6 h45.8 v3.6 Z" fill="#F3E8D6"/>' + pan(-24.8, y, 49.6, 3, S, .8); };
    g = nook(-25, 5, 50, 47, 3.6, '#B79A78', 1.8) + sh(26.4) + '<path d="M-24.6,51.6 l3.4,-3.6 h45.8 v3.6 Z" fill="#F3E8D6"/>';
    if (o.bread == null || o.bread) g += '<path d="M-20.6,26 q-1.6,-11.6 9,-11.6 q10.6,0 9,11.6 Z" fill="#DCAE74"' + PRO.line('#DCAE74', 1) + ' stroke-linejoin="round"/>' + ln('M-15.4,17.6 l2,4 M-10.8,17 l2,4 M-6.6,18 l1.6,3.4', 1.6, '#F3DDB4');
    if (on('jam')) [2.4, 13.6].forEach(function (a, i) { g += pan(a, 14.4, 9, 11.8, i ? '#E0A45E' : '#D97B72', 2.2) + pan(a - .6, 11.6, 10.2, 3.6, '#FFFFFF', 1.2) + pan(a + 1.6, 18.2, 5.8, 4.6, '#FFF6E6', .8) + ln('M' + (a + 1.2) + ',16.6 v1', 1, '#FFFFFF', .7); });
    if (on('milk')) g += '<path d="M-20,50.6 v-13.4 l3.6,-4.8 h5 l3.6,4.8 v13.4 Z" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".9" stroke-linejoin="round"/><path d="M-19.6,41 h11.4 v5.4 h-11.4 Z" fill="#7FA3CF"/>' + pan(-17, 30.8, 6.2, 2.4, '#7FA3CF', .8);
    if (on('peas')) { g += pan(1.6, 36.6, 19, 14, '#CFE6EE', 2); [[6, 46.4], [10.6, 44], [15.4, 46.6], [12, 47.8], [8.4, 41.4], [16, 41.6]].forEach(function (p) { g += '<circle cx="' + p[0] + '" cy="' + p[1] + '" r="2.1" fill="#86BD6F"' + PRO.line('#86BD6F', .6) + '/>'; }); }
    s = bx(x, F, 0, 0, 0, 31, 11, 56, WOOD) + onL(x, F - 56, 11, g) + PRO.box(x, F, -32, 32, -12, 12, 53.6, 57, { t: '#F0E2CC', l: '#DDC49E', r: '#C3A47A' }, { R: 5, f: .8 });
    if (o.sign) { c = Q(x, F, 0, 0, 57); s += rod([[c[0] - 16, c[1] + 1], [c[0] - 16, c[1] - 9]], 1.7, '#CFA170') + rod([[c[0] + 16, c[1] + 1], [c[0] + 16, c[1] - 9]], 1.7, '#CFA170') + pan(c[0] - 26, c[1] - 25, 54, 17, '#D9A273', 2.4) + pan(c[0] - 27, c[1] - 26, 54, 17, '#F7D3B0', 2.4) + txt(c[0], c[1] - 13, o.sign, 12.6, { max: 49, weight: 800 }); }
    return s;
  });

  // TreeYard: a yard with small fir trees. In this course: the stock that a job counts.
  // o: trees (0 to 9, default 9), sign (true: a red sign "a count is on"), highlight, enter, dim. Floor at y + 14. Outline G.treeYard(x, y).
  var TreeYard = made('treeyard', 'treeYard', 14, 38, 28, 54, 42, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 38, 28, 5, { top: '#D6E9C5', side: '#A9C296' }), i, j, k = o.trees == null ? 9 : o.trees, c, m = 0, A = '#6FA978', id = PRO.newId();
    // one fir tree, drawn one time and used at each place
    s += '<defs><g id="' + id + '"><ellipse cx="1.4" cy=".6" rx="8.4" ry="3.6" fill="#1B2B4D" fill-opacity=".14"/>' + rod([[0, 0], [0, -6]], 3, '#A67C54') + [[5, 10.4, 16], [13, 8.4, 14], [20.4, 6.2, 12.4]].map(function (t, i) { return cone(0, -t[0], t[1], t[2], i ? PRO.mix(A, '#CBE3A6', .2 * i) : A); }).join('') + '</g></defs>';
    for (j = 2; j >= 0; j--) for (i = 0; i < 3; i++) { if (m++ >= k) continue; c = Q(x, F, -24 + i * 24, -17 + j * 17, 5); s += '<use href="#' + id + '" x="' + n(c[0]) + '" y="' + n(c[1]) + '"/>'; }
    if (o.sign) { c = Q(x, F, 38, -28, 0); s += PRO.shade(c[0], c[1], -3, 3, -3, 3, 0, .2) + rod([c, [c[0], c[1] - 20]], 2.1, '#A9B2C4') + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 28) + '" r="10" fill="#D2665A"' + PRO.line('#D2665A', 1.1) + '/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 28) + '" r="8" fill="none" stroke="#F3C6C0" stroke-width=".9"/>' + ln('M' + P([c[0] - 4.6, c[1] - 28]) + ' h9.2', 3.2, '#FFFFFF'); }
    return s;
  });
  // FuseBox: a fuse box with one large switch. In this course: a circuit breaker.
  // o: state ('closed': power flows | 'open' | 'half'), word (7 characters at most, default the state), highlight, enter, dim. Floor at y + 64. Outline G.fuseBox(x, y).
  var FuseBox = made('fusebox', 'fuseBox', 64, 27, 12, 37, 20, function (o, x, F) {
    var k = o.state || 'closed', C = { closed: '#7CBF8A', open: '#DE7F73', half: '#F3CF6B' }[k], a = { closed: 31.6, open: 43, half: 37.2 }[k], g;
    g = pan(-20.6, 5, 41.2, 54, '#F8F6F1', 2.6) + pan(-18.4, 8, 36.8, 16, { closed: '#D8ECC8', open: '#F8D0CA', half: '#FDEDBD' }[k], 2) + txt(0, 20.4, o.word || k, 12.6, { max: 33, weight: 800 });
    g += pan(-8, 28, 16, 28, '#C3CBD8', 3) + pan(-4.6, 31, 9.2, 22, '#8592AA', 2.4) + '<rect x="-6" y="' + n(a + 1) + '" width="12" height="10" rx="2.4" fill="#1B2B4D" fill-opacity=".2"/>' + pan(-6.4, a, 12.8, 9.6, C, 2.4) + ln('M-3.4,' + n(a + 2.4) + ' h6.8', 1.2, '#FFFFFF', .75) + ln('M-3.4,' + n(a + 5.6) + ' h6.8', .9, PRO.tone(C), .6);
    [[-14, k === 'closed' ? '#7CBF8A' : '#C9D1DF'], [14, k === 'open' ? '#DE7F73' : '#C9D1DF']].forEach(function (p) { g += '<circle cx="' + p[0] + '" cy="42" r="3" fill="' + p[1] + '"' + PRO.line(p[1], .9) + '/><circle cx="' + (p[0] - .9) + '" cy="41" r=".9" fill="#fff" fill-opacity=".75"/>'; });
    return bx(x, F, 0, 0, 0, 27, 11, 64, { top: '#C6D2E1', side: '#93A5BE' }, g) + onR(x, F - 64, 27, ln('M-5,12 h10 M-5,16 h10 M-5,20 h10 M-5,24 h10', 1.4, '#647391', .6));
  });
  // TreePacker: a person who puts a fir tree into a net. In this course: a consumer thread at its work.
  // o: tree (default true), the options of Person, highlight, enter, dim. Floor at y + 24. Outline G.treePacker(x, y).
  var TreePacker = made('treepacker', 'treePacker', 24, 34, 16, 46, 45, function (o, x, F) {
    var s = who(x, F, 3, 24, look(o, { shirt: 'orange', face: 'left' })), i, A = '#83B884', T = PRO.tone(A), p = [], b = [], u, w, d = '', e = '';
    s += PRO.shade(x, F, -32, 32, -13, 13, 0, .16);
    [[-28, 11], [-28, -11], [28, 11], [28, -11]].forEach(function (q) { s += bx(x, F, q[0], q[1], 0, 2.2, 2.2, 18, WOOD); });
    s += PRO.box(x, F, -34, 34, -14, 14, 18, 22.4, { t: '#F0E2CC', l: '#D9BE96', r: '#BF9F74' }, {});
    if (o.tree !== false) {
      // the tree lies along U: its point at the left, the foot of the trunk at the right
      s += PRO.shade(x, F, -26, 22, -8, 5, 22.4, .2) + rod([Q(x, F, 14, -1, 29), Q(x, F, 28, -1, 27.6)], 4.2, '#A67C54');
      for (i = 0; i <= 4; i++) { u = -29 + i * 11.6; w = 1 + i * 2.7; if (i) { p.push(Q(x, F, u + 1, -1, 28 + w)); if (i < 4) p.push(Q(x, F, u - 1.4, -1, 28 + w * .74)); b.unshift(Q(x, F, u + 1, -3, 27 - w * .5)); if (i < 4) b.unshift(Q(x, F, u - 1.4, -3, 27 - w * .3)); } else p.push(Q(x, F, u, -1, 27)); }
      s += '<path d="' + poly(p.concat(b), 2) + '" fill="' + A + '"' + PRO.line(A, 1.1) + '/><path d="' + poly([p[0]].concat(p.slice(1), [Q(x, F, 18, -1, 33)]), 1.6) + '" fill="#fff" fill-opacity=".26"/>';
      for (i = 1; i < 5; i++) { u = -24 + i * 8.6; w = 1 + (u + 29) / 11.6 * 2.7; d += 'M' + P(Q(x, F, u - 5, -1, 27.4 + w * .7)) + ' L' + P(Q(x, F, u + 3, -3, 27.6 - w * .3)) + ' '; e += 'M' + P(Q(x, F, u + 3, -1, 27.4 + w * .8)) + ' L' + P(Q(x, F, u - 5, -3, 27.4 - w * .24)) + ' '; }
      s += ln(d + e, 1.2, '#FFFFFF', .85);
    }
    return s;
  });
  // Generator: an electric generator on two wheels, with a lamp. In this course: the one shared object, or the second copy of it that nobody wants.
  // o: n (1 or 2 generators), on (default true: the lamp is green), m (its colour), highlight, enter, dim. Floor at y + 30. Outline G.generator(x, y).
  var Generator = made('generator', 'generator', 30, 34, 22, 46, 16, function (o, x, F) {
    var one = function (u, v, m) {
      var c = Q(x, F, u, v, 25), S = m.side, s, f, w = function (a, b) { return Q(x, F, u + a, v + b, 5.4); };
      s = PRO.shade(x, F, u - 18, u + 18, v - 11, v + 11, 0, .3) + PRO.box(x, F, u - 17, u + 17, v - 9.6, v + 9.6, 3.4, 6.4, { t: '#8592AA', l: '#7D8AA3', r: '#5F6E8A' }, { R: 3, f: .4 }) + bx(x, F, u, v, 6, 18, 11, 19, m);
      f = pan(-13, 4, 12.6, 11, PRO.mix(S, '#46536E', .55), 1.8) + ln('M-10.6,6.8 h7.8 M-10.6,9.6 h7.8 M-10.6,12.4 h7.8', 1.3, PRO.mix(S, '#FFFFFF', .4)) + '<circle cx="6.4" cy="8" r="3.4" fill="#FBFAF7" stroke="' + PRO.tone(S) + '" stroke-width=".8"/><circle cx="6.4" cy="8" r="2" fill="' + (o.on === false ? '#DE7F73' : '#7CBF8A') + '"/>' + pan(2, 13, 9.6, 3.2, '#FFFFFF', 1);
      s += onL(c[0], c[1], 11, f) + PRO.wheel(w(-9.6, -11.4)[0], w(-9.6, -11.4)[1], 5, {}) + PRO.wheel(w(9.6, -11.4)[0], w(9.6, -11.4)[1], 5, {});
      s += PRO.cyl(c[0], c[1], -10, -1, 2.6, 0, 7.6, { t: '#C3CBD8', l: '#A9B4C6', r: '#7D8AA3' }, { in: '#6E7C98' }) + PRO.cyl(c[0], c[1], 9, 4, 3, 0, 1.8, { t: '#A9B4C6', l: '#8592AA', r: '#647391' }) + rod('M' + P(Q(c[0], c[1], -3, -6)) + ' q.4,-6 3,-4.8 l9,4.5 q2.6,1.4 2.8,7.6', 1.7, '#A9B2C4');
      return s;
    };
    var Y = { top: '#F6D88E', side: '#DDB25E' };
    return o.n === 2 ? one(-17, 8, o.m || Y) + one(19, -8, { top: '#EBB0A6', side: '#CF8074' }) : one(0, 0, o.m || Y);
  });

  // MusicStage: an open stage with a high back wall and two loudspeakers. In this course: the part of a program that needs many other parts.
  // o: band (true: two people play), lit (true: the wall is bright), sign (7 characters at most), highlight, enter, dim. Floor at y + 54. Outline G.musicStage(x, y).
  var MusicStage = made('musicstage', 'musicStage', 54, 34, 20, 48, 22, function (o, x, F) {
    var g, s, i, B = o.lit ? { top: '#FBE3A0', side: '#EFC76A' } : { top: '#C1D7EF', side: '#86AAD3' }, d = '';
    s = bx(x, F, 0, 0, 0, 34, 20, 8, WOOD) + ln(PRO.seg(x, F, [-10, 0, 10].map(function (v) { return [-31, v, 8, 31, v, 8]; })), .8, PRO.tone(WOOD.side), .4);
    for (i = 0; i < 7; i++) d += 'M' + n(-25.5 + i * 8.5) + ',4 V42 ';
    g = ln(d, 1, PRO.tone(B.side), o.sign ? .14 : .32) + (o.sign ? pan(-27, 13.4, 54, 16, '#FFFFFF', 2.4) + txt(0, 26, o.sign, 12.6, { max: 50, weight: 800 }) : '');
    s += bx(x, F, 0, 18, 8, 33, 2, 46, B, g);
    s += rod([Q(x, F, -32, 14, 53), Q(x, F, 32, 14, 53)], 1.9, '#A9B2C4') + [-22, -7.4, 7.4, 22].map(function (u, i) { var c = Q(x, F, u, 13, 50); return (o.lit ? '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] + 1) + '" r="5" fill="#FBD86F" fill-opacity=".45"/>' : '') + PRO.cyl(c[0], c[1], 0, 0, 1.9, 0, 3.6, { t: '#8D99AF', l: '#74829C', r: '#56637F' }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + .4) + '" rx="2.5" ry="1.3" fill="' + (o.lit ? '#FFF0C0' : ['#F3CF6B', '#E9A79D', '#A9CB98', '#CBB9E6'][i]) + '"/>'; }).join('');
    [-27, 27].forEach(function (u) { var c = Q(x, F, u, 8, 28); s += PRO.shade(x, F, u - 5, u + 5, 3, 13, 8, .2) + PRO.box(x, F, u - 5.4, u + 5.4, 3, 13, 8, 28, { t: '#A9B4C6', l: '#74829C', r: '#56637F' }, { R: 2 }) + onL(c[0], c[1], 5, [[5.4, 2.1], [13.4, 3.1]].map(function (p) { return '<circle cx="0" cy="' + p[0] + '" r="' + p[1] + '" fill="#D3DAE5" stroke="#56637F" stroke-width=".8"/><circle cx="0" cy="' + p[0] + '" r="' + n(p[1] * .45) + '" fill="#74829C"/>'; }).join('')); });
    if (o.band) s += who(x, F - 8, -10, -4, { shirt: 'pink', hair: '#2B2523', skin: 'mid' }, .7) + who(x, F - 8, 11, -4, { shirt: 'blue', hair: '#C28C45', skin: 'light' }, .7);
    return s;
  });

  // SchoolBus: a yellow bus, long along U, with its door at the front. In this course: the object that a plan builds near its end, because it needs a driver and a route.
  // o: driver (true: a driver sits in it), kids (true: heads in the windows), highlight, enter, dim. Floor at y + 34. Outline G.schoolBus(x, y).
  var SchoolBus = made('schoolbus', 'schoolBus', 34, 40, 17, 56, 14, function (o, x, F) {
    var f = '', i, skin = ['#F1CAA9', '#C4916B', '#A97A58', '#F1CAA9'], hair = ['#5B4634', '#2B2523', '#3A2F2B', '#C28C45'], G1 = { t: '#FBE3A0', l: '#EFC25A', r: '#CF9F45' }, W = '#D3E5F4', R = PRO.rad(-40, 40, -17, 17), s;
    s = PRO.shade(x, F, -40, 40, -17, 17, 0, .32) + PRO.box(x, F, -38, 38, -15.6, 15.6, 2.4, 6, { t: '#8592AA', l: '#7D8AA3', r: '#5F6E8A' }, { R: R - 1, f: 0 }) + PRO.box(x, F, -40, 40, -17, 17, 4.4, 34, G1, { f: 2.4 });
    for (i = 0; i < 4; i++) f += pan(-33.4 + i * 13.4, 5.4, 11.2, 10.6, W, 2) + (o.kids ? '<path d="M' + n(-31.4 + i * 13.4) + ',15.8 q0,-3 3.6,-3 q3.6,0 3.6,3 Z" fill="' + ['#8FB1D6', '#E3A574', '#A9CB98', '#CBB9E6'][i] + '"/><circle cx="' + n(-27.8 + i * 13.4) + '" cy="10.6" r="2.9" fill="' + skin[i] + '"/><path d="M' + n(-30.8 + i * 13.4) + ',10.4 a3,3 0 0 1 6,0 q-3,-1.8 -6,0 Z" fill="' + hair[i] + '"/>' : ln('M' + n(-31 + i * 13.4) + ',12 l3,-4', 1.2, '#FFFFFF', .8));
    f += pan(20.6, 5.4, 13, 22.6, '#FBF3DE', 2) + pan(22, 6.8, 4.7, 19.8, W, 1.2) + pan(27.5, 6.8, 4.7, 19.8, W, 1.2) + (o.driver ? '<circle cx="28" cy="13.4" r="3" fill="#F1CAA9"/><path d="M24.8,12.8 a3.2,3.2 0 0 1 6.4,0 l1.4,.6 h-7.8 Z" fill="#56637F"/><path d="M24,20.4 q0,-3.8 4,-3.8 q4,0 4,3.8 Z" fill="#8FB1D6"/>' : '');
    s += PRO.stroke('M' + PRO.frontD(x, F, -40, 40, -17, 17, R, 13.4), '#74829C', 1.9) + PRO.stroke('M' + PRO.frontD(x, F, -40, 40, -17, 17, R, 7), PRO.tone(G1.l), .9, .6) + onL(x, F - 34, 17, f);
    s += onR(x, F - 34, 40, pan(-11, 5.4, 22, 11.6, W, 2.4) + ln('M-7.6,13.4 l3.4,-5', 1.3, '#FFFFFF', .85) + pan(-6, 1.2, 12, 2.6, '#FFFFFF', 1) + '<circle cx="-8.4" cy="22.6" r="2.1" fill="#FFF6D8" stroke="#A97F36" stroke-width=".8"/><circle cx="8.4" cy="22.6" r="2.1" fill="#FFF6D8" stroke="#A97F36" stroke-width=".8"/>' + ln('M-4,21.6 h8 M-4,24.4 h8', 1.2, '#A97F36', .7)) + PRO.box(x, F, 39.4, 42, -13, 13, 4, 7.4, { t: '#C9D1DF', l: '#A9B4C6', r: '#8592AA' }, { R: 1.1, f: .3 });
    [-23, 11].forEach(function (u) { var c = Q(x, F, u, -17, 5.4); s += PRO.wheel(c[0], c[1], 5.6, { arch: '#A97F36' }); });
    return s;
  });

  // MapEnvelope: a large paper envelope that stands on a foot, with one or two road maps in it and a label on its front. In this course: a module, which builds an object of a class that you cannot change.
  // o: maps (0 to 2), label (8 characters at most), highlight, enter, dim. Floor at y + 46. Outline G.mapEnvelope(x, y).
  var MapEnvelope = made('mapenvelope', 'mapEnvelope', 46, 34, 10, 44, 24, function (o, x, F) {
    var m = o.maps == null ? 1 : o.maps, E = '#EAD3A8', T = PRO.tone(E), road = function (c, b) { return '<path d="M-10.6,4 h9 l-3,13 h-6 Z" fill="' + b + '"/>' + ln('M-8,18 q5,-4 3.4,-8 t8.6,-6', 3.6, '#FFFFFF') + ln('M-8,18 q5,-4 3.4,-8 t8.6,-6', 2, c) + '<circle cx="6.4" cy="9" r="1.7" fill="#D2665A"/>'; };
    var f = '<path d="' + poly([[-28.4, 1.6], [28.4, 1.6], [0, 21.4]], 3) + '" fill="#F3E3C3"' + PRO.line(E, 1) + '/>' + ln('M-27.6,36 L-13,25.4 M27.6,36 L13,25.4', .9, T, .5) + (o.label ? pan(-24.6, 19.4, 49.2, 15.8, '#FFFFFF', 2) + txt(0, 31.6, o.label, 12.6, { max: 45, weight: 800 }) : '<circle cx="0" cy="19.4" r="3.4" fill="#D2766B"' + PRO.line('#D2766B', .8) + '/>');
    var s = bx(x, F, 0, 0, 0, 34, 10, 5, WOOD) + PRO.shade(x, F, -30, 30, -1, 5, 5, .2), card = function (u, v, h, c, k, b) { var q = Q(x, F, u, v, h); return leaf(q[0], q[1] + h, -13, 13, h - 28, h, c) + onL(q[0], q[1], 1, road(k, b)); };
    if (m > 1) s += card(13, 4, 60, '#E3F1E0', '#D98A7E', '#C5E0B6');
    if (m > 0) s += card(-13, 3, 57, '#FFFFFF', '#7FA3CF', '#DCEBD0');
    return s + PRO.box(x, F, -31, 31, -3, 3, 5, 43, ton(E), { R: 2 }) + onL(x, F - 43, 3, f);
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
