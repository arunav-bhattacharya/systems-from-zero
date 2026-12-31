/* iso-objects 019043279725: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- JVM Workbench · more things for the lesson stage: the stories of kt, fp and ksp ----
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

  // ---- parts that more than one thing uses ----
  // a person behind a table: the person first, then the table. The front edge of the table is along U.
  function atTable(x, y, hu, hv, h, o, d, mat, front) {
    var c = Q(x, y + h, 0, hv + 8), s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 12);
    if (o.person !== false) s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || d.shirt, skin: o.skin || d.skin, hair: o.hair || d.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    return s + table(x, y, hu, hv, h, mat, front);
  }
  // grey lines of text on a paper: x0, width, and the y of each line
  function lines(x0, w, ys, c) { return ys.map(function (b, k) { return ln('M' + n(x0) + ',' + n(b) + ' h' + n(k % 2 ? w * .78 : w), 1.4, c || '#B4BFD0'); }).join(''); }
  function rect(x, y, w, h, f, r, sw) { return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 1.4) + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="' + n(.62 * (sw || 1.2)) + '"' + NS + '/>'; }
  // ---- small parts in the approved look ----
  // a drawing on the front face of a block (local x = u, y goes down from the top edge), and on its right face (local x = v)
  function onL(x, y, hv, g) { return '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>'; }
  function onR(x, y, hu, g) { return '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')">' + g + '</g>'; }
  // a rod, a leg or a cable with a body: points on the screen or a path, its width, its colour
  function rod(a, w, c) {
    var d = typeof a === 'string' ? a : 'M' + a.map(P).join(' L'), q = '<path d="' + d + '" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke="';
    return q + PRO.tone(c) + '" stroke-width="' + n(w + 1.5) + '"/>' + q + c + '" stroke-width="' + n(w) + '"/>' + (w > 1.5 ? q + PRO.mix(c, '#FFFFFF', .55) + '" stroke-width="' + n(w * .3) + '" transform="translate(' + n(-w * .16) + ' ' + n(-w * .14) + ')"/>' : '');
  }
  // a stone with a light and a dark side; (a, b): its foot, r: half its width
  function stone(a, b, r, c) { var p = [[-r, -r * .3], [-r * .56, -r * 1.05], [r * .3, -r * 1.2], [r, -r * .5], [r * .8, r * .3], [-r * .66, r * .36]].map(function (q) { return [a + q[0], b + q[1]]; }); return '<path d="' + poly(p, r * .3) + '" fill="' + c + '"' + PRO.line(c, .9) + '/><path d="' + poly([p[1], p[2], [a + r * .24, b - r * .5], [a - r * .5, b - r * .4]], r * .2) + '" fill="#fff" fill-opacity=".42"/><path d="' + poly([p[2], p[3], p[4], [a + r * .24, b - r * .5]], r * .2) + '" fill="#2B3A5C" fill-opacity=".1"/>'; }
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
  function dot(p, r, f, w) { return '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="' + n(r) + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="' + n(.62 * (w || 1.1)) + '"/>'; }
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
  // rows of bricks on the two front faces: the lines follow the round corner, the joints stay on the flat parts
  function bricks(x, F, hu, hv, z0, z1, step, c) {
    var R = PRO.rad(-hu, hu, -hv, hv), l = [], z, k = 0, u, d = '', t = PRO.tone(c);
    for (z = z0 + step; z < z1 - 1; z += step) d += 'M' + PRO.frontD(x, F, -hu, hu, -hv, hv, R, z) + ' ';
    for (z = z0; z < z1 - 2; z += step, k++) { for (u = -hu + R + (k % 2 ? 5 : 11); u < hu - R - 1; u += 13) l.push([u, -hv, z + .5, u, -hv, Math.min(z + step, z1) - .5]); for (u = -hv + R + (k % 2 ? 4 : 10); u < hv - R - 1; u += 13) l.push([hu, u, z + .5, hu, u, Math.min(z + step, z1) - .5]); }
    return PRO.stroke(d, t, .75, .5) + PRO.stroke(PRO.seg(x, F, l), t, .75, .42);
  }
  // two notes of music in the air
  function notes(l) { return l.map(function (p) { return '<path d="M' + P(p) + ' v-11 l7,-2 v11" fill="none" stroke="#C9794A" stroke-width="1.4" stroke-linejoin="round" stroke-linecap="round"/><ellipse cx="' + n(p[0] - 2.2) + '" cy="' + n(p[1]) + '" rx="2.9" ry="2.2" fill="#DB8E5E"' + PRO.line('#DB8E5E', .6) + '/><ellipse cx="' + n(p[0] + 4.8) + '" cy="' + n(p[1] - 2) + '" rx="2.9" ry="2.2" fill="#DB8E5E"' + PRO.line('#DB8E5E', .6) + '/>'; }).join(''); }
  // soft smoke that goes up from p
  function smoke(p, h, w) { h = h / 2; return '<path d="M' + P(p) + ' c-6,' + n(-h * .36) + ' 5,' + n(-h * .64) + ' 0,' + n(-h) + ' c-5,' + n(-h * .36) + ' 6,' + n(-h * .64) + ' 1,' + n(-h) + '" fill="none" stroke="#C3C4CD" stroke-width="' + (w || 3.4) + '" stroke-linecap="round"/>'; }
  // a round mark: 'ok' | 'bad' | 'warn' | 'wait'
  function mark(x, y, k, r) { var C = { ok: '#5BA271', bad: '#D2665A', warn: '#E6B04A', wait: '#98A2B5' }[k], S = { ok: 'M-3.6,0 l2.8,3 l4.6,-6', bad: 'M-3,-3 l6,6 m0,-6 l-6,6', warn: 'M0,-4 v4.6 M0,3.6 v.2', wait: 'M-3.4,0 h.2 M0,0 h.2 M3.4,0 h.2' }[k]; r = r || 8; return '<g transform="translate(' + P([x, y]) + ') scale(' + n(r / 8) + ')"><circle r="8" fill="' + C + '"' + PRO.line(C, .9) + '/><path d="' + S + '" fill="none" stroke="#fff" stroke-width="2.3" stroke-linecap="round" stroke-linejoin="round"/></g>'; }

  // begin SongStand
  // SongStand: a singer behind a music stand with an open folder. In this course: a caller, with the code that it runs.
  // o: rows (a list of 4 at most: 'old' a plain line, 'own' her own line, 'copy' a line that you copied, 'stop' a red line, 'nod' a green line), slip (true: she holds a slip),
  //    sing (true: notes in the air), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top of the folder; floor at y + 46. Outline G.songStand(x, y).
  function SongStand(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', c = Q(x, F, 0, 15), R = o.rows || ['old', 'old'], g, C = { old: '#C3BBAF', own: '#E38752', copy: '#5E8EC5', stop: '#C85348', nod: '#519965' };
    if (o.highlight) s += ring(x, F, 25, 24);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += PRO.shade(x, F, -8, 8, -8, 8, 0, .24) + PRO.cyl(x, F, 0, 0, 6.6, 0, 3, { t: '#7D8AA3', l: '#6E7C98', r: '#56637F' }) + rod([[x, F - 3.4], [x, y + 24]], 2.4, '#8D99AF');
    s += PRO.box(x, F, -21, 21, -1.2, 1.2, 14.6, 46, { t: '#8D99AF', l: '#66748F', r: '#51607C' }, { R: 1.1, f: .5 }) + PRO.box(x, F, -20, 20, -4, -1, 14, 16.4, { t: '#8D99AF', l: '#74829C', r: '#51607C' }, { R: 1, f: .5 });
    g = pan(-18.8, 2.2, 18.4, 26, '#FFFFFF', 1.4) + pan(.4, 2.2, 18.4, 26, '#FFFFFF', 1.4);
    for (var i = 0; i < Math.min(8, R.length); i++) { var a = i < 4 ? -16.2 : 3, b = 7 + (i % 4) * 5.4; g += '<path d="M' + a + ',' + n(b) + ' h13.2" stroke="' + C[R[i]] + '" stroke-width="' + (R[i] === 'old' ? 1.8 : 3.4) + '" stroke-linecap="round"' + NS + '/>'; }
    s += onL(x, y, 1.2, g);
    if (o.slip) { var q = Q(x, y + 18, -27, 12); s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 12) + ') rotate(-10)">' + pan(-9, -7, 18, 14, '#FCE3A6') + ln('M-5,-2 h10 M-5,2 h7', 2, '#E38752') + '</g>'; }
    if (o.sing) s += notes([[c[0] + 20, c[1] - 62], [c[0] + 33, c[1] - 74]]);
    return wrapG('ido-songstand', s, o);
  }
  G.songStand = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 20, hv: 18 }; };
  // end SongStand

  // begin MasterBook
  // MasterBook: one large open book on a table. In this course: the one body of a function that all the callers use.
  // o: label (a text of 5 characters at most, on the front of the table), fix (true: a corrected line, in green), bad (true: a wrong line, in red), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 28. Outline G.masterBook(x, y).
  function MasterBook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 17, s = '', F = y;
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 9);
    s += table(x, y, hu, hv, 28, WOOD, o.label ? pan(-19, 7, 38, 16, '#fff', 2) + txt(0, 19.6, o.label, 13, { weight: 800, max: 34 }) : 'two');
    s += PRO.shade(x, F, -22, 22, -14, 14, 0, .2) + PRO.box(x, F, -22, 22, -13.6, 13.6, 0, 2.2, { t: '#A9647C', l: '#8F5068', r: '#74405A' }, { R: 2, f: .6 }) + PRO.box(x, F, -20, 20, -12, 12, 2.2, 5, { t: '#FFFFFF', l: '#E4E9F1', r: '#C3CDDC' }, { R: 1.6, f: .6 });
    var g = ln('M0,-11.4 V11.4', .9, '#A9B4C8'), i;
    for (i = 0; i < 4; i++) g += ln('M-17,' + n(-7.4 + i * 4.8) + ' h13 M4,' + n(-7.4 + i * 4.8) + ' h13', 1.1, '#B4BFD0');
    if (o.fix || o.bad) g += ln('M4.6,2.2 h12', 3.4, o.fix ? '#5BA271' : '#D2665A');
    s += '<g transform="' + onTop(x, F - 5) + '">' + g + '</g><path d="' + poly([Q(x, F, -9, -12, 5), Q(x, F, -5.6, -12, 5), Q(x, F, -5.6, -12.4, -4), Q(x, F, -7.3, -12.4, -1.8), Q(x, F, -9, -12.4, -4)], .6) + '" fill="#D2766B"' + PRO.line('#D2766B', .7) + '/>';
    return wrapG('ido-masterbook', s, o);
  }
  G.masterBook = function (x, y) { return { x: x, y: y, a: 43, t: 28, hu: 29, hv: 19 }; };
  // end MasterBook

  // begin PipeOrgan
  // PipeOrgan: an organ with its pipes and its player. In this course: the helper that does the real work, behind a small door.
  // o: play (true: notes come out), shirt, skin, hair, glasses, highlight, enter, dim.
  // (x, y) is the top-face centre of the case; floor at y + 40. Outline G.pipeOrgan(x, y).
  function PipeOrgan(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 29, hv = 9, s = '', i, c, K = '#C08B5A', g = '';
    if (o.highlight) s += ring(x, y + 40, hu + 9, hv + 19);
    s += prism(x, y, hu, hv, 40, { top: '#DDB184', side: K });
    for (i = 0; i < 7; i++) { var h = [20, 27, 34, 40, 34, 27, 20][i]; c = Q(x, y, -22.8 + i * 7.6, 1); s += PRO.cyl(c[0], c[1], 0, 0, 2.5, 0, h, { t: '#EDF0F5', l: '#D3DAE5', r: '#9CA8BC' }, { in: '#8592AA' }) + '<path d="M' + P([c[0] - 1.6, c[1] - 4]) + ' q1.6,-5 3.2,0 Z" fill="#74839D"/>'; }
    s += PRO.box(x, F, -hu + .6, hu - .6, -hv + .6, hv - 1, 40, 43.4, { t: '#E6C096', l: K, r: '#A17246' }, { R: 3.4, f: .8 }).replace(/^/, '');
    s += onL(x, y, hv, pan(-22.4, 4, 44.8, 6, PRO.mix(K, '#FFFFFF', .22)) + pan(-22.4, 25, 44.8, 11.4, PRO.mix(K, '#FFFFFF', .14)) + ln('M0,25.6 v10.4', .8, PRO.tone(K), .6));
    s += PRO.box(x, F, -22, 22, -hv - 6, -hv + 2, 17, 20.4, { t: '#FFFFFF', l: K, r: '#A17246' }, { R: 1.4, f: .3 });
    for (i = 0; i < 12; i++) g += 'M' + P(Q(x, F, -18.8 + i * 3.4, -hv - 5, 20.4)) + ' L' + P(Q(x, F, -18.8 + i * 3.4, -hv - .4, 20.4)) + ' ';
    s += ln(g, .8, '#A9B4C8') + ln([2, 3, 6, 7, 8, 11].map(function (k) { return 'M' + P(Q(x, F, -20.4 + k * 3.4, -hv - 2.4, 20.6)) + ' L' + P(Q(x, F, -20.4 + k * 3.4, -hv - .6, 20.6)); }).join(' '), 1.6, '#56637F');
    c = Q(x, y + 40, -2, -hv - 13); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'light', hair: o.hair || '#8d8d93', glasses: o.glasses, face: 'right', hold: 'none' });
    if (o.play) s += notes([[x + 33, y - 32], [x + 45, y - 20]]);
    return wrapG('ido-pipeorgan', s, o);
  }
  G.pipeOrgan = function (x, y) { return { x: x, y: y, a: 74, t: 40, parts: [{ hu: 29, hv: 9, t: 40 }] }; };
  // end PipeOrgan

  // begin CheeseTable
  // CheeseTable: a person behind a table with a cheese and a scale. In this course: the JVM, which sees only a number.
  // o: value (the number on the scale, 5 characters at most), cheese (0 to 3: the size of the piece), knife (false: no knife), person (false: nobody), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.cheeseTable(x, y).
  function CheeseTable(o) {
    o = o || {}; var x = o.x, y = o.y, k = o.cheese == null ? 2 : o.cheese, a = Q(x, y, 15, -2), b = Q(x, y, -14, 0), s, H = '#8D7A9E';
    s = atTable(x, y, 31, 17, 26, o, { shirt: 'blue', skin: 'mid', hair: '#3A2F2B' }, null, pan(-23, 6.4, 46, 15.4, '#46536E', 2.4) + '<text x="0" y="18.8" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#BEEEC4">' + esc(o.value == null ? '0' : o.value) + '</text>');
    s += PRO.shade(b[0], b[1], -9, 9, -9, 9, 0, .2) + cyl(b[0], b[1] - 4, 15, 4, { top: '#EDF0F5', side: '#A9B4C6', round: '#b9c0ca' });
    if (k) { var r = [0, 6, 10, 13][k], h = 6 + k * 2, t = b[1] - 4 - h; s += cyl(b[0], t, r, h, { top: '#FCE4A6', side: '#E3B75F' }) + [[-.36, -.1, 1.7], [.4, .06, 1.9], [.02, .28, 1.2]].map(function (q) { return '<ellipse cx="' + n(b[0] + r * q[0]) + '" cy="' + n(t + r * q[1]) + '" rx="' + q[2] + '" ry="' + n(q[2] * .56) + '" fill="#E3B960"/>'; }).join('') + '<circle cx="' + n(b[0] - r * .4) + '" cy="' + n(t + h * .72 + 2) + '" r="1.3" fill="#D3A24A"/><circle cx="' + n(b[0] + r * .24) + '" cy="' + n(t + h * .6 + 4) + '" r="1" fill="#D3A24A"/>'; }
    if (o.knife !== false) s += '<path d="' + poly([[a[0] - 11, a[1] + 3], [a[0] + 4.4, a[1] - 4.8], [a[0] + 7, a[1] - 3.4], [a[0] - 3, a[1] + 2.4]], 2) + '" fill="#EDF0F5" stroke="#8F9CB4" stroke-width=".9" stroke-linejoin="round"/>' + rod([[a[0] + 7, a[1] - 5], [a[0] + 14, a[1] - 8.6]], 2.4, H);
    return wrapG('ido-cheesetable', s, o);
  }
  G.cheeseTable = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 33, hv: 19 }; };
  // end CheeseTable

  // begin CheeseShelf
  // CheeseShelf: two boards with places for cheeses, loose or each in a box. In this course: the place where a value goes, plain or as an object.
  // o: items (a list of 6 at most: 'c' a loose cheese, 'b' a cheese in a box, '' an empty place), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 74. Outline G.cheeseShelf(x, y).
  function CheeseShelf(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 74, hu = 33, hv = 8, s = '', L = o.items || [], i, c, r;
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 9);
    s += PRO.shade(x, F, -hu, hu, -hv * 2, 2, 0, .26) + prism(x, y + 8, hu, 2, 66, { top: '#EAD9C0', side: '#CFA97A' }, { shadow: false }) + onL(x, y + 8, 2, pan(-29, 18, 58, 15, '#C2996A', 2) + pan(-29, 39, 58, 18, '#C2996A', 2));
    for (r = 0; r < 2; r++) {
      c = Q(x, y + 42 + r * 26, 0, -hv); s += prism(c[0], c[1], hu, hv, 4, WOOD, { shadow: false });
      for (i = 0; i < 3; i++) { var k = L[r * 3 + i], q = Q(x, y + 42 + r * 26, -21 + i * 21, -hv);
        if (k) s += PRO.shade(q[0], q[1], -7, 7, -6, 6, 0, .16);
        if (k === 'b') s += prism(q[0], q[1] - 15, 8, 6.4, 15, { top: '#F1D3A9', side: '#DDB98A' }, { shadow: false }) + onL(q[0], q[1] - 15, 6.4, pan(-5, 4.4, 10, 6.6, '#fff', 1.2) + ln('M-3,7 h6 M-3,9 h3.6', .8, '#B4BFD0'));
        else if (k === 'c') s += cyl(q[0], q[1] - 9, 8, 9, { top: '#FCE4A6', side: '#E3B75F' }) + '<ellipse cx="' + n(q[0] - 3) + '" cy="' + n(q[1] - 9.4) + '" rx="1.4" ry=".8" fill="#E3B960"/><ellipse cx="' + n(q[0] + 2.6) + '" cy="' + n(q[1] - 8.4) + '" rx="1.6" ry=".9" fill="#E3B960"/>'; }
    }
    s += sign(x, F, -27, 27, -2, 56.6, 72.4, o.sign || 'shelf', null, 13);
    return wrapG('ido-cheeseshelf', s, o);
  }
  G.cheeseShelf = function (x, y) { return { x: x, y: y, a: 40, t: 74, parts: [{ hu: 33, hv: 16, t: 74 }] }; };
  // end CheeseShelf

  // begin NameBook
  // NameBook: a small book on a high stand, with one name in it. In this course: a final field that keeps one reference.
  // o: name (a text of 6 characters at most), old (true: the name is crossed out), lock (true: the ink is dry, with a small padlock), highlight, enter, dim.
  // (x, y) is the top of the book; its face is along U; floor at y + 54. Outline G.nameBook(x, y).
  function NameBook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', g;
    if (o.highlight) s += ring(x, y + 54, 26, 19);
    s += prism(x, y + 49, 13, 9, 5, WOOD) + PRO.shade(x, y + 49, -4, 4, -4, 4, 0, .2) + prism(x, y + 24, 3, 3, 25, WOOD, { shadow: false });
    s += PRO.box(x, F, -26, 26, -1.6, 1.6, 20.6, 54, { t: '#B07A92', l: '#8F5A72', r: '#74455C' }, { R: 1.4, f: .6 });
    g = pan(-22.6, 3.4, 45.2, 26.4, '#FFFFFF', 1.6) + ln('M-22,27.6 h44 M-22,25.6 h44', .6, '#C3CDDC') + (o.name ? txt(0, 20.8, o.name, 14, { weight: 800, max: 41 }) : ln('M-16,16 h32', 1.6, '#C3CDDC'));
    if (o.old) g += ln('M-19,16 H19', 2.4, '#D2665A');
    if (o.lock) g += '<path d="M15.4,29 v-3 a3.6,3.6 0 0 1 7.2,0 v3" fill="none" stroke="#7D8AA3" stroke-width="2.6"/><path d="M15.4,29 v-3 a3.6,3.6 0 0 1 7.2,0 v3" fill="none" stroke="#D3DAE5" stroke-width="1.3"/>' + pan(13, 28, 12, 9, '#E8B95F', 1.8) + '<circle cx="19" cy="31.6" r="1.1" fill="#8D6E3C"/><path d="M19,32 v2" stroke="#8D6E3C" stroke-width="1" stroke-linecap="round"/>';
    return wrapG('ido-namebook', s + onL(x, y, 1.6, g), o);
  }
  G.nameBook = function (x, y) { return { x: x, y: y, a: 30, t: 54, parts: [{ hu: 26, hv: 2, t: 34 }, { z: 48, hu: 13, hv: 9, t: 6 }] }; };
  // end NameBook

  // begin RoomKeeper
  // RoomKeeper: a servant with a lantern at a small desk with a book. In this course: a delegate, the object that keeps the value of one property.
  // o: value (the text in the book, 6 characters at most), lamp (false: the lantern is dark), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.roomKeeper(x, y).
  function RoomKeeper(o) {
    o = o || {}; var x = o.x, y = o.y, q = Q(x, y, 17, 2), on = o.lamp !== false, X = q[0], Y = q[1], s, S = { t: '#8D99AF', l: '#74829C', r: '#56637F' };
    s = atTable(x, y, 26, 14, 26, o, { shirt: 'green', skin: 'light', hair: '#5b4634' }, { top: '#DDB39C', side: '#B98468' }, pan(-19.4, 6.2, 38.8, 16.4, '#FFFFFF', 2) + (o.value ? txt(0, 19, o.value, 13, { weight: 800, max: 35 }) : ln('M-14,12 h28 M-14,16.6 h20', 1.6, '#C3CDDC')));
    if (on) s += '<circle cx="' + n(X) + '" cy="' + n(Y - 12) + '" r="13" fill="#FBD86F" opacity=".32"/>';
    s += PRO.shade(X, Y, -4, 4, -4, 4, 0, .2) + PRO.cyl(X, Y, 0, 0, 4.2, 0, 3, S) + PRO.cyl(X, Y, 0, 0, 3.2, 3, 16, on ? { t: '#FFF6D8', l: '#FFEBB0', r: '#F2C766' } : { t: '#E4E9F1', l: '#D3DAE5', r: '#A9B4C6' }) + (on ? '<path d="M' + P([X, Y - 4]) + ' q-3,-3 0,-8 q3,5 0,8 Z" fill="#F0A24C"/>' : '') + ln('M' + P([X - 4.4, Y - 3]) + ' v-13 M' + P([X + 4.4, Y - 3]) + ' v-13', 1, '#74829C') + PRO.cyl(X, Y, 0, 0, 4.2, 16, 18, S) + cone(X, Y - 18, 5, 5, '#74829C') + '<path d="M' + P([X - 3, Y - 21]) + ' q3,-6 6,0" fill="none" stroke="#74829C" stroke-width="1.1" stroke-linecap="round"/>';
    return wrapG('ido-roomkeeper', s, o);
  }
  G.roomKeeper = function (x, y) { return { x: x, y: y, a: 40, t: 26, hu: 28, hv: 16 }; };
  // end RoomKeeper

  // begin ClipForm
  // ClipForm: a large form on a clipboard, with the sheet of one section on top of the main sheet. In this course: a builder, and the builder around it.
  // o: main (3 texts of 8 characters at most on the main sheet), top (the texts of the front sheet, 2 at most; none: no front sheet), head (the title of the front sheet, 7 characters at most),
  //    bad (the index of a wrong row of the main sheet), cover (true: a red cover is on the main sheet), shut (true: a seal on the clip), highlight, enter, dim.
  // (x, y) is the top edge of the board; its face is along U; floor at y + 88. Outline G.clipForm(x, y).
  function ClipForm(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, s = '', M = o.main || [], T = o.top, g, i;
    if (o.highlight) s += ring(x, y + 88, hu + 8, 17);
    s += prism(x, y + 84, hu - 6, 9, 4, 'slab') + PRO.shade(x, y + 84, -36, 36, -3, 3, 0, .2) + prism(x, y + 4, hu, 2.6, 80, { top: '#DDBE94', side: '#C09768' }, { shadow: false });
    g = pan(-35.4, 5.4, 70.8, 72, '#FFFFFF', 2);
    for (i = 0; i < 3; i++) { var b = 9.6 + i * 12; if (o.cover) continue; g += (o.bad === i ? '<rect x="-33" y="' + n(b) + '" width="66" height="12" rx="2" fill="#F8C9C4"/>' : '') + (M[i] ? txt(0, b + 10, M[i], 12.6, { weight: 700, max: 64 }) : ln('M-28,' + n(b + 7) + ' h' + [50, 38, 44][i], 1.6, '#C3CDDC')); }
    if (!T && !o.cover) g += ln('M-28,56 h50 M-28,64 h30', 1.6, '#D3DAE5');
    if (o.cover) g += pan(-32, 10, 64, 36, '#DE958E', 2.4) + '<path d="M-23,17 L23,39 M23,17 L-23,39" stroke="#fff" stroke-width="2.6" stroke-opacity=".75" stroke-linecap="round"/>';
    if (T) { g += '<rect x="-36.6" y="48" width="74" height="36" rx="2" fill="#1B2B4D" fill-opacity=".10"/>' + pan(-37.6, 46, 75.2, 36.6, '#E6F0FB', 2.4) + '<path d="M-37.2,58.4 V48.2 q0,-1.8 1.8,-1.8 h70.8 q1.8,0 1.8,1.8 v10.2 Z" fill="#AAC9E9"/>' + txt(0, 56.4, o.head || '', 12.6, { weight: 800, max: 70 }); for (i = 0; i < Math.min(2, T.length); i++) g += txt(0, 69 + i * 11.4, T[i], 12.6, { weight: 700, max: 70 }); }
    g += pan(-12.4, -1.6, 24.8, 8.6, '#B4BECE', 2.8) + pan(-6, -4.6, 12, 5.6, '#C9D1DF', 2.4) + ln('M-9.6,.6 h19.2', 1, '#FFFFFF', .8);
    if (o.shut) g += '<circle cx="0" cy="3" r="7" fill="#D2665A"' + PRO.line('#D2665A', .9) + '/><circle cx="0" cy="3" r="4.4" fill="none" stroke="#F0B4AC" stroke-width="1"/>';
    return wrapG('ido-clipform', s + onL(x, y + 4, 2.6, g), o);
  }
  G.clipForm = function (x, y) { return { x: x, y: y, a: 46, t: 88, parts: [{ y: 4, hu: 40, hv: 2.6, t: 84 }, { z: 84, hu: 34, hv: 9, t: 4 }] }; };
  // end ClipForm

  // begin WeddingTable
  // WeddingTable: a long table with a white cloth, plates and a cake. In this course: the result that the user gets.
  // o: plates (0 to 8), cake (false: no cake), flowers (true), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 26. Outline G.weddingTable(x, y).
  function WeddingTable(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, hu = 36, hv = 17, s = '', i, c, m = o.plates == null ? 8 : o.plates, W = { top: '#ffffff', side: '#ECE8E1' }, d = '', K = '#D796AA', e = '';
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, W) + PRO.stroke('M' + PRO.frontD(x, F, -hu, hu, -hv, hv, PRO.rad(-hu, hu, -hv, hv), 3), '#C9C4BA', .9, .8);
    for (i = 0; i < 5; i++) { d += 'M' + n(-29 + i * 11.6) + ',5 q5.8,8.4 11.6,0 '; e += '<circle cx="' + n(-29 + i * 11.6) + '" cy="5" r="1.7" fill="#E9B4C3"' + PRO.line(K, .5) + '/>'; }
    e += '<circle cx="29" cy="5" r="1.7" fill="#E9B4C3"' + PRO.line(K, .5) + '/>'; s += onL(x, y, hv, ln(d, 1.3, K) + e) + onR(x, y, hu, ln('M-10.4,5 q5.2,8 10.4,0 q5.2,8 10.4,0', 1.3, PRO.mix(K, '#2B3A5C', .12)) + [-10.4, 0, 10.4].map(function (v) { return '<circle cx="' + v + '" cy="5" r="1.7" fill="#D9A3B3"' + PRO.line(K, .5) + '/>'; }).join(''));
    function plate(c) { return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + .9) + '" rx="6.6" ry="3.3" fill="#A9BCD6"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="6.6" ry="3.3" fill="#E3ECF7" stroke="#8F9CB4" stroke-width=".8"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="3.8" ry="1.8" fill="#fff" stroke="#C3D0E2" stroke-width=".6"/>'; }
    for (i = 0; i < Math.min(4, m); i++) s += plate(Q(x, y, (i - 1.5) * 17, 10.5));
    if (o.cake !== false) s += PRO.shade(x, y, -7, 7, -7, 7, 0, .16) + cyl(x, y - 10, 11, 10, W) + cyl(x, y - 18, 7.6, 8, { top: '#fbd9e2', side: '#EBB9C7' }) + cyl(x, y - 25, 4.4, 7, W) + '<path d="M' + P([x, y - 25.4]) + ' q-5.4,-5.6 -2.6,-7.6 q2,-.8 2.6,1.6 q.6,-2.4 2.6,-1.6 q2.8,2 -2.6,7.6 Z" fill="#D2665A"' + PRO.line('#D2665A', .7) + '/>' + ln('M' + P([x - 10.4, y - 6.4]) + ' q2.6,6 5.2,3.6 q2.6,3 5.2,1.4 q2.6,1.6 5.2,-1.4 q2.6,2.4 5.2,-3.6', 1, '#E3B8C4');
    for (i = 4; i < m; i++) s += plate(Q(x, y, (i % 4 - 1.5) * 17, -10.5));
    return wrapG('ido-weddingtable', s, o);
  }
  G.weddingTable = function (x, y) { return { x: x, y: y, a: 52, t: 26, hu: 38, hv: 19 }; };
  // end WeddingTable

  // begin Balloon
  // Balloon: a hot-air balloon with its basket. In this course: the code that trusts a check.
  // o: fly (true: it is in the air), flat (true: it has no air and lies on the grass), fire (true: the burner is on), color, highlight, enter, dim.
  // (x, y) is the top edge of the basket on the ground; floor at y + 22. Outline G.balloon(x, y).
  function Balloon(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', up = o.fly ? 20 : 0, b = y - up, C = o.color || '#E38752', t = b - 62, X = x + (o.flat ? 18 : 0), B = { top: '#D9B68C', side: '#BF9566' }, g;
    if (o.highlight) s += ring(x, y + 22, 30, 30);
    if (o.fly) s += '<ellipse class="iso-shadow" cx="' + n(x) + '" cy="' + n(y + 22) + '" rx="20" ry="8" fill="' + SHADOW + '" opacity=".22" filter="url(#soft2)"/>';
    if (o.flat) s += '<path d="M' + P([x - 44, y + 12]) + ' Q' + P([x - 46, y - 4]) + ' ' + P([x - 22, y - 2]) + ' Q' + P([x - 2, y - 10]) + ' ' + P([x + 8, y + 6]) + ' Q' + P([x - 6, y + 20]) + ' ' + P([x - 44, y + 12]) + ' Z" fill="' + C + '"' + PRO.line(C, 1) + ' stroke-linejoin="round"/>' + ln('M' + P([x - 37, y + 8]) + ' q16,-8 38,-2', 4, '#FCE3A6') + ln('M' + P([x - 34, y + 2]) + ' q14,-4 28,-3', 1.2, '#FFFFFF', .6);
    else {
      g = PRO.rg(x - 12, t - 12, 58, [[0, PRO.mix(C, '#FFFFFF', .34)], [.5, C], [1, PRO.mix(C, '#2B3A5C', .2)]]);
      s += ln('M' + P([x - 9, b + 3]) + ' L' + P([x - 12, b - 20]) + ' M' + P([x + 9, b + 3]) + ' L' + P([x + 12, b - 20]) + ' M' + P([x, b - 3]) + ' V' + n(b - 20), 1, '#94866F');
      s += '<defs>' + g.d + '</defs><path d="M' + P([x - 10.6, b - 23]) + ' C' + P([x - 22, b - 34]) + ' ' + P([x - 36, t + 18]) + ' ' + P([x - 36, t]) + ' A36,36 0 0 1 ' + P([x + 36, t]) + ' C' + P([x + 36, t + 18]) + ' ' + P([x + 22, b - 34]) + ' ' + P([x + 10.6, b - 23]) + ' Q' + P([x, b - 20]) + ' ' + P([x - 10.6, b - 23]) + ' Z" fill="url(#' + g.id + ')"' + PRO.line(C, 1.1) + ' stroke-linejoin="round"/>';
      s += '<path d="M' + P([x - 5, b - 21.8]) + ' C' + P([x - 11, b - 40]) + ' ' + P([x - 14, t + 14]) + ' ' + P([x - 13, t - 4]) + ' Q' + P([x - 10, t - 29]) + ' ' + P([x, t - 35.6]) + ' Q' + P([x + 10, t - 29]) + ' ' + P([x + 13, t - 4]) + ' C' + P([x + 14, t + 14]) + ' ' + P([x + 11, b - 40]) + ' ' + P([x + 5, b - 21.8]) + ' Q' + P([x, b - 21]) + ' ' + P([x - 5, b - 21.8]) + ' Z" fill="#FBE6B8" fill-opacity=".94"/>';
      s += ln('M' + P([x, t - 35.6]) + ' Q' + P([x - 27, t - 26]) + ' ' + P([x - 26, t + 2]) + ' C' + P([x - 26, t + 18]) + ' ' + P([x - 14, b - 36]) + ' ' + P([x - 8, b - 23]) + ' M' + P([x, t - 35.6]) + ' Q' + P([x + 27, t - 26]) + ' ' + P([x + 26, t + 2]) + ' C' + P([x + 26, t + 18]) + ' ' + P([x + 14, b - 36]) + ' ' + P([x + 8, b - 23]), .9, PRO.tone(C), .5);
      if (o.fire) s += '<path d="M' + P([x, b - 4]) + ' q-7,-6 0,-16 q7,10 0,16 Z" fill="#F6B354"' + PRO.line('#E38752', .9) + '/><path d="M' + P([x, b - 5]) + ' q-3,-3 0,-7 q3,4 0,7 Z" fill="#FFF0C0"/>';
    }
    s += prism(X, b, 11, 11, 18, B, { shadow: !o.fly }) + hole(X, b, 8.6, 8.6, 6, B.side) + slit(X, b + 18, 11, 11, 13, B.side) + slit(X, b + 18, 11, 11, 8.6, B.side) + slit(X, b + 18, 11, 11, 4.2, B.side);
    if (!o.flat) s += ln('M' + P(Q(X, b, -9.6, -9.6)) + ' v-3 M' + P(Q(X, b, 9.6, 9.6)) + ' v-3', 1.4, '#94866F');
    return wrapG('ido-balloon', s, o);
  }
  G.balloon = function (x, y) { return { x: x, y: y, a: 40, t: 22, hu: 13, hv: 13 }; };
  // end Balloon

  // begin GasBottle
  // GasBottle: a gas bottle with a gauge and a place for a stamp. In this course: a value that can be null, and the contract of its check.
  // o: full (false: the needle is at zero), stamp (true: a green stamp OK), dark (true: nobody can read the gauge), highlight, enter, dim.
  // (x, y) is the top of the bottle; floor at y + 46. Outline G.gasBottle(x, y).
  function GasBottle(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', f = o.full !== false, a, X = x + 17, Y = y - 1;
    if (o.highlight) s += ring(x, y + 46, 24, 24);
    s += PRO.shade(x, F, -10, 10, -10, 10, 0, .3) + PRO.cyl(x, F, 0, 0, 10, 0, 4, { t: '#A9B4C6', l: '#A9B4C6', r: '#7D8AA3' }) + PRO.cyl(x, F, 0, 0, 10.6, 3, 40, { t: '#EFB6A2', l: '#D98C76', r: '#B4644F' }) + PRO.cyl(x, F, 0, 0, 4.4, 39, 46, { t: '#DDE3EC', l: '#C3CBD8', r: '#8D99AF' }) + rod([[x + 4, y + 2.4], [X - 6, y + .4]], 2.2, '#C3CBD8');
    s += '<path d="M' + P([x - 14.6, y + 34]) + ' a14.9,7.4 0 0 0 29.2,0" fill="none" stroke="#F6D5CB" stroke-opacity=".8" stroke-width="1.6"/>';
    s += '<circle cx="' + n(X) + '" cy="' + n(Y) + '" r="10.4" fill="#C3CBD8" stroke="#74839D" stroke-width="1"/><circle cx="' + n(X) + '" cy="' + n(Y) + '" r="8.2" fill="' + (o.dark ? '#C3BDB4' : '#fff') + '" stroke="#8F9CB4" stroke-width=".7"/>';
    if (!o.dark) { a = f ? -.7 : -2.6; s += ln('M' + P([X - 5.6, Y + 2.8]) + ' a6.2,6.2 0 0 1 3,-8.4', 2.2, '#D2665A') + ln('M' + P([X - .4, Y - 6.2]) + ' a6.2,6.2 0 0 1 6,8.8', 2.2, '#8DBB7E') + ln('M' + P([X, Y]) + ' l' + n(5.6 * Math.cos(a)) + ',' + n(5.6 * Math.sin(a)), 1.4, '#56637F') + '<circle cx="' + n(X) + '" cy="' + n(Y) + '" r="1.4" fill="#56637F"/>'; }
    else s += ln('M' + P([X - 3, Y - 2]) + ' q3.2,-4 5.8,0 q0,2 -2.6,3 v1.4', 1.3, '#6E6A74') + '<circle cx="' + n(X + .2) + '" cy="' + n(Y + 5) + '" r="1" fill="#6E6A74"/>';
    if (o.stamp) s += '<g transform="translate(' + n(x) + ' ' + n(y + 26) + ') rotate(-9)"><rect x="-13" y="-9" width="26" height="17" rx="3" fill="#E6F5E3" stroke="#5BA271" stroke-width="1.5"/><text x="0" y="4.2" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#3E7B4D">OK</text></g>';
    return wrapG('ido-gasbottle', s, o);
  }
  G.gasBottle = function (x, y) { return { x: x, y: y, a: 34, t: 46, hu: 15, hv: 15 }; };
  // end GasBottle

  // begin LogBook
  // LogBook: a thick book with a cover and a ribbon, on a low table. In this course: a context value, such as a logbook, that goes from function to function.
  // o: label (a text of 6 characters at most), lines (0 to 4: the lines on the open page), color (the cover), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 24. Outline G.logBook(x, y).
  function LogBook(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', C = o.color || '#5E8EC5', i, g = '', K = '#D2766B';
    if (o.highlight) s += ring(x, y + 24, 31, 25);
    s += table(x, y, 24, 16, 24, WOOD, pan(-16.4, 5.4, 32.8, 15, '#fff', 2) + txt(0, 17.4, o.label || 'log', 13, { weight: 800, max: 29 }));
    s += PRO.shade(x, y, -18, 19, -12, 12, 0, .2) + PRO.box(x, y, -19, 19, -11.8, 11.8, 0, 2.2, ton(C), { R: 2, f: .6 }) + PRO.box(x, y, -17.2, 17.2, -10.4, 10.4, 2.2, 6, { t: '#FFFFFF', l: '#E4E9F1', r: '#C3CDDC' }, { R: 1.6, f: .6 });
    for (i = 0; i < (o.lines == null ? 2 : o.lines); i++) g += ln('M' + (i < 2 ? -14 : 3) + ',' + n(-4 + (i % 2) * 6) + ' h11', 1.5, '#7D8FB0');
    g += ln('M0,-9.8 V9.8', .8, '#A9B4C8');
    s += '<g transform="' + onTop(x, y - 6) + '">' + g + '</g><path d="' + poly([Q(x, y, 4, -10.2, 6), Q(x, y, 7.6, -10.2, 6), Q(x, y, 7.6, -12, -3), Q(x, y, 5.8, -12, -.8), Q(x, y, 4, -12, -3)], .6) + '" fill="' + K + '"' + PRO.line(K, .7) + '/>';
    return wrapG('ido-logbook', s, o);
  }
  G.logBook = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 26, hv: 18 }; };
  // end LogBook

  // begin Suitcase
  // Suitcase: a suitcase with a paper note. In this course: a class file, and the note is its annotation.
  // o: note (a text of 6 characters at most; none: no note), open (true: the lid is up), shirt (true: full), form (true: an empty form lies in it), list (true: a packing list is on the lid), pocket (true: a sewn pocket), locked (true: a padlock),
  //    color, highlight, enter, dim. (x, y) is the top-face centre of the case; floor at y + 24. Outline G.suitcase(x, y).
  function Suitcase(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 17, H = 24, F = y + H, s = '', C = o.color || { top: '#9CC3E0', side: '#6E9AC0' }, a, c, g, S = typeof C === 'string' ? C : C.side, L = '#F6E8D2';
    if (o.highlight) s += ring(x, y + H, hu + 8, hv + 8);
    if (o.open) {
      s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.run(x, F, 'u', [[hv - 1, H - 1, 1], [hv + 7, H + 31, 3], [hv + 11.4, H + 30, 3], [hv + 3, H - 2, 1]], -hu + .4, hu - .4, { t: PRO.mix(S, '#FFFFFF', .4), m: L, d: PRO.mix(S, '#2B3A5C', .1) }, 2);
      if (o.list) { a = function (u, k) { return Q(x, F, u, hv - 1.4 + 8 * k, H - 1 + 32 * k); }; s += '<path d="' + poly([a(-13, .88), a(13, .88), a(13, .2), a(-13, .2)], 1.6) + '" fill="#fff" stroke="#8F9CB4" stroke-width=".9"/>' + [.7, .53, .36].map(function (k) { return ln([a(-8, k), a(8, k)], 1.5, '#5BA271'); }).join(''); }
    }
    s += prism(x, y, hu, hv, H, C, { shadow: !o.open }) + slit(x, F, hu, hv, 13, S);
    if (o.open) {
      s += PRO.well(x, y, -hu + 2.6, hu - 2.6, -hv + 2.6, hv - 2.6, 0, 6, 4.6, PRO.mix(L, '#6B5A48', .3), L) + '<path d="' + PRO.ringD(x, y, -hu + 2.6, hu - 2.6, -hv + 2.6, hv - 2.6, 4.6, 0) + '" fill="none"' + PRO.line(S, .9) + '/>';
      if (o.shirt) { c = Q(x, y, -11.4, 0); s += PRO.box(c[0], c[1], -9.6, 9.6, -10, 10, -2, 4, ton('#E7B878'), { R: 2.4 }) + ln([Q(c[0], c[1], 0, -7, 4), Q(c[0], c[1], 0, 7, 4)], .9, PRO.tone('#E7B878'), .6); c = Q(x, y, 12.4, 0); s += PRO.box(c[0], c[1], -8.6, 8.6, -9.4, 9.4, -2, 3, ton('#A9CB98'), { R: 2.4 }) + ln([Q(c[0], c[1], 0, -7, 3), Q(c[0], c[1], 0, 7, 3)], .9, PRO.tone('#A9CB98'), .6); }
      if (o.form) s += '<g transform="' + onTop(x, y + .4) + '">' + pan(-16, -9, 32, 18, '#fff') + ln('M-12,-4 h9 M-12,1 h9 M-12,6 h9', 1.1, '#B4BFD0') + '<path d="M2,-4 h10 M2,1 h10 M2,6 h10" stroke="#D2665A" stroke-width="1.3" stroke-dasharray="2 1.6"/></g>';
    } else {
      [-14.4, 14.4].forEach(function (u) { s += '<path d="' + poly([Q(x, y, u - 2.6, -hv + 1), Q(x, y, u - 2.6, hv - 1), Q(x, y, u + 2.6, hv - 1), Q(x, y, u + 2.6, -hv + 1)], .8) + '" fill="#D9BE96" stroke="#A48A66" stroke-width=".8"/>'; });
    }
    g = o.open ? '' : [-14.4, 14.4].map(function (u) { return '<path d="M' + (u - 2.6) + ',1.4 h5.2 v20.4 h-5.2 Z" fill="#CDAE82" stroke="#A48A66" stroke-width=".8"/>' + (o.note && u < 0 || o.locked && u > 0 || o.pocket && u > 0 ? '' : pan(u - 1.7, 8, 3.4, 4, '#F1E3C4', 1)); }).join('');
    g += '<path d="M-6,9.4 v3.4 q0,3.4 3.4,3.4 h5.2 q3.4,0 3.4,-3.4 v-3.4" fill="none" stroke="' + PRO.tone('#A9825A') + '" stroke-width="3.6" stroke-linecap="round"/><path d="M-6,9.4 v3.4 q0,3.4 3.4,3.4 h5.2 q3.4,0 3.4,-3.4 v-3.4" fill="none" stroke="#C9A06F" stroke-width="2.2" stroke-linecap="round"/>';
    if (o.pocket) g += pan(6.4, 9, 16.4, 12.4, '#F0C388', 2) + '<path d="M8.6,12 h12" stroke="#A07A48" stroke-width=".9" stroke-dasharray="2 1.6"/>';
    if (o.locked) g += '<path d="M9.6,12 v-2.4 a4,4 0 0 1 8,0 v2.4" fill="none" stroke="#7D8AA3" stroke-width="2.8"/><path d="M9.6,12 v-2.4 a4,4 0 0 1 8,0 v2.4" fill="none" stroke="#DDE3EC" stroke-width="1.4"/>' + pan(6.8, 11.4, 13.6, 9.6, '#E8B95F', 2) + '<circle cx="13.6" cy="15.4" r="1.2" fill="#8D6E3C"/><path d="M13.6,15.8 v2.2" stroke="#8D6E3C" stroke-width="1" stroke-linecap="round"/>';
    s += onL(x, y, hv, g);
    if (o.note) s += onL(x, y, hv, pan(-22.4, 3.8, 40, 16.8, '#FCE3A6') + txt(-2.4, 16.8, o.note, 13, { weight: 800, max: 36 }));
    return wrapG('ido-suitcase', s, o);
  }
  G.suitcase = function (x, y) { return { x: x, y: y, a: 46, t: 24, hu: 31, hv: 19 }; };
  // end Suitcase

  // begin CaseMachine
  // CaseMachine: a machine like a small gate over a belt, with a lamp and a sign. In this course: a plugin that the compiler loads, or a program of the build.
  // o: sign (a text of 8 characters at most), on (true: the lamp is green), off (true: the lamp is red), item (false: nothing is in it), highlight, enter, dim.
  // (x, y) is the top-face centre of the machine; floor at y + 58. Outline G.caseMachine(x, y).
  function CaseMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 58, hu = 33, hv = 15, s = '', L = o.on ? '#7CC58A' : o.off ? '#D2665A' : '#C9D1DF', M = { top: '#F6EDDC', side: '#D9C9A8' }, K = function (k) { return PRO.mix(M.side, '#3F4A66', k); }, i, d = '';
    if (o.highlight) s += ring(x, y + 58, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 58, M) + slit(x, F, hu, hv, 34.6, M.side);
    s += onL(x, y, hv, pan(-25.6, 5, 51.2, 15.6, '#fff', 2.2) + (o.sign ? txt(0, 17.6, o.sign, 13, { weight: 800, max: 47 }) : ln('M-16,11 h32 M-16,15 h20', 1.6, '#C3CDDC')) + '<path d="M-20,53.6 V35.6 Q-20,28.6 -13,28.6 H13 Q20,28.6 20,35.6 V53.6 Z" fill="' + K(.5) + '" stroke="' + K(.55) + '" stroke-width="1"/><path d="M-19.4,53 V36 Q-19.4,31 -14.6,29.4 V48.6 Z" fill="' + K(.62) + '"/><path d="M-19,53.6 l4.4,-4.6 h34.2 v4.6 Z" fill="' + K(.24) + '"/>');
    // the belt that comes out of the opening
    s += PRO.box(x, F, -19, 19, -hv - 5, -hv + 1, 1, 6, { t: '#A9B4C6', l: '#C9D1DF', r: '#98A4B9' }, { R: 1.4, f: .4 }); for (i = 0; i < 7; i++) d += 'M' + P(Q(x, F, -15.6 + i * 5.2, -hv - 4, 6)) + ' L' + P(Q(x, F, -15.6 + i * 5.2, -hv + .4, 6)) + ' ';
    s += ln(d, .8, '#7D8AA3', .7);
    if (o.item !== false) s += PRO.box(x, F, -9, 9, -hv - 2.8, -hv + 1.4, 6, 17, ton('#84B2D4'), { R: 1.6 }) + ln('M' + P(Q(x, F, -3, -hv - 1, 17)) + ' v-2.6 q0,-1.4 1.4,-.8 l3.4,1.8 q1.2,.6 1.2,2 v2.4', 1.4, '#5B83A6') + ln([Q(x, F, -8, -hv - 2.8, 11.6), Q(x, F, 8, -hv - 2.8, 11.6)], .9, '#5B83A6', .6);
    s += PRO.cyl(x, F, -16, 2, 2.9, 58, 71, { t: '#C3CBD8', l: '#C3CBD8', r: '#8D99AF' }, { in: '#7D8AA3' }) + PRO.cyl(x, F, 22, 3, 4, 58, 60.4, { t: '#C3CBD8', l: '#C3CBD8', r: '#8D99AF' }) + PRO.cyl(x, F, 22, 3, 3, 60.4, 69, { t: PRO.mix(L, '#FFFFFF', .5), l: L, r: PRO.mix(L, '#2B3A5C', .16) });
    return wrapG('ido-casemachine', s, o);
  }
  G.caseMachine = function (x, y) { return { x: x, y: y, a: 50, t: 58, hu: 35, hv: 17 }; };
  // end CaseMachine

  // begin OldCastle
  // OldCastle: a small castle with two towers and a gate. In this course: the place of a story, or the object that the code builds.
  // o: lit (0 to 4: the windows with light), flag (a colour), highlight, enter, dim.
  // (x, y) is the top-face centre of the wall; floor at y + 44. Outline G.oldCastle(x, y).
  function OldCastle(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, hu = 34, hv = 16, s = '', L = o.lit || 0, M = { top: '#EBE6DD', side: '#CBC2B4' }, i, c, V = '#9A80B5';
    if (o.highlight) s += ring(x, y + 44, hu + 14, hv + 13);
    function tower(u, v, a, b) {
      var q = Q(x, y, u, v), w = function (dy, on) { return '<path d="M' + P([q[0] - 3.4, q[1] + dy + 11]) + ' v-7.4 a3.4,3.4 0 0 1 6.8,0 v7.4 Z" fill="' + (on ? '#FBD86F' : '#74829C') + '" stroke="#F3EFE8" stroke-width="1.6"/><path d="M' + P([q[0] - 4.3, q[1] + dy + 11.8]) + ' v-8.2 a4.3,4.3 0 0 1 8.6,0 v8.2 Z" fill="none" stroke="#9C9486" stroke-width=".7"/>'; };
      return PRO.shade(q[0], q[1] + 44, -8, 9, -8, 8, 0, .26) + cyl(q[0], q[1] - 18, 12, 62, M) + ln('M' + P([q[0] - 11.8, q[1] - 6]) + ' a11.9,6 0 0 0 23.6,0', .9, '#A69D8E', .7) + w(0, a) + w(22, b) + cone(q[0], q[1] - 17, 15, 30, V);
    }
    s += tower(-hu, 6, L > 0, L > 2) + prism(x, y, hu, hv, 44, M);
    s += slit(x, F, hu, hv, 36, M.side) + ln(PRO.seg(x, F, [[-15, -hv, 12, -9 - 12, -hv, 12], [14, -hv, 26, 20, -hv, 26], [-22, -hv, 28, -16, -hv, 28], [15, -hv, 9, 21, -hv, 9], [hu, -6, 14, hu, 0, 14], [hu, 2, 25, hu, 8, 25]]), 1, '#A69D8E', .7);
    for (i = 0; i < 5; i++) { c = Q(x, y, -25.6 + i * 11.6, -hv + 3); s += prism(c[0], c[1] - 6.4, 3.6, 2.6, 7, M, { shadow: false }); }
    s += onL(x, y, hv, '<path d="M-11.6,43.4 V24 Q0,6 11.6,24 V43.4 Z" fill="#E9E3D9" stroke="#A69D8E" stroke-width=".9"/><path d="M-8.8,43.4 V25 Q0,11.6 8.8,25 V43.4 Z" fill="#B48A5E"' + PRO.line('#B48A5E', .9) + '/>' + ln('M-3,42.6 V19.8 M3,42.6 V19.8', .8, '#7E6144', .7) + ln('M-8,29 h16 M-8,38 h16', 1.2, '#7E6144', .55));
    s += tower(hu, -6, L > 1, L > 3); c = Q(x, y, hu, -6); s += flag(c[0], c[1] - 46, 14, o.flag || '#D2766B');
    return wrapG('ido-oldcastle', s, o);
  }
  G.oldCastle = function (x, y) { return { x: x, y: y, a: 66, t: 44, hu: 44, hv: 22 }; };
  // end OldCastle

  // begin HeadCook
  // HeadCook: the cook of the object Chef, with room for a name over the tall hat. In this course: the object behind an interface.
  // o: the options of Chef. (x, y) is the centre of the body, floor at y + 40. Outline G.headCook(x, y).
  function HeadCook(o) { o = o || {}; return wrapG('ido-headcook', D.Person({ x: o.x, y: o.y, shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', glasses: o.glasses, face: o.face || 'right', hat: 'chef', apron: true, hold: 'none', highlight: o.highlight }), o); }
  G.headCook = function (x, y) { return { x: x, y: y, a: 68, t: 23, parts: [{ hu: 10, hv: 10, t: 40 }] }; };
  // end HeadCook

  // begin Hotel
  // Hotel: the house of the object House, with a sign on its roof. In this course: the user who waits for the result.
  // o: the options of House. (x, y) is the top-face centre of the walls, as for House. Outline G.hotel(x, y).
  function Hotel(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 27, hv = 21, s = '', K = '#D2766B', lit = o.smoke ? '#FFDD8C' : '#BCD0E4', c;
    if (o.highlight) s += ring(x, y + 34, hu + 9, hv + 9);
    s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu - 1, hu + 1, -hv - 1, hv + 1, 0, 2, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 6.4, f: .6 }) + PRO.box(x, F, -hu, hu, -hv, hv, 1.6, 34, { t: '#F3E3C8', l: '#EBD7B4', r: '#CDB78F' }, { f: 0 });
    s += onR(x, y, hu, PRO.glass2(-12.6, 9, 10, 12.4, lit) + PRO.glass2(2.6, 9, 10, 12.4, lit));
    c = Q(x, F, -13, 5, 0); s += PRO.box(x, F, -18, -9, 1, 9, 40, 69, { t: '#DDB39C', l: '#C08A70', r: '#A26E56' }, { R: 1.6 }) + PRO.box(x, F, -19, -8, 0, 10, 66, 69.6, { t: '#E9CBB8', l: '#CF9E86', r: '#B07E66' }, { R: 1.8, f: .7 });
    if (o.smoke) s += smoke([c[0], c[1] - 71], 28);
    s += PRO.roof(x, F, hu, hv, 34, 23, { top: '#E39B90', side: K }, '#D6C29C', { e: 5 });
    s += onL(x, y, hv, PRO.glass2(5, 9.4, 13.6, 13, lit) + pan(-18.4, 9, 13, 23.4, '#F3EADB', 1.4) + PRO.door(-16.8, 10.6, 9.8, 32.2, '#A9785A', { k: 1.6 }) + '<circle cx="-9" cy="22" r=".9" fill="#F1D9AD"/>') + PRO.box(x, F, -19.6, -4.4, -hv - 5, -hv, 1.6, 3.4, { t: '#F6F3EE', l: '#DEDAD2', r: '#CBC5BA' }, { R: 1.2, f: .4 });
    // the sign on the front of the roof: a bed
    s += PRO.box(x, F, -9, 13, -hv + 2, -hv + 4, 42, 55, { t: '#FFFFFF', l: '#FFFFFF', r: '#C3CDDC' }, { R: 1, f: .4 }) + onL(x, F - 55, hv - 2, ln('M-4,3.6 v6 M-4,8 h12 v1.6 M8,8 v-1 q0,-1.6 -1.6,-1.6 h-5', 1.4, '#6E86AB') + '<circle cx="-1.2" cy="5.6" r="1.3" fill="#6E86AB"/>');
    return wrapG('ido-hotel', s, o).replace('<g ', '<g data-k="hotel" ');
  }
  G.hotel = function (x, y) { var g = G.house(x, y); return Object.assign({}, g, { a: (g.a || 60) + 34, t: g.t }); };
  // end Hotel

  // begin WorkTable
  // WorkTable: a person behind a table with one thing on it and a label on the front. In this course: a function at its work, with the value that it has in its hands.
  // o: label (a text of 7 characters at most), item (a text: 'gears' | 'sand' | 'violin' | 'papers' | 'stones' | 'pan' | 'labels' | 'alarm' | 'masks' | 'lamp' | 'none'),
  //    person (false: the table is empty), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.workTable(x, y).
  function WorkTable(o) {
    o = o || {}; var x = o.x, y = o.y, q = Q(x, y, -7, 0), i, I = o.item || 'none', s;
    s = atTable(x, y, 29, 16, 26, o, { shirt: 'blue', skin: 'mid', hair: '#3A2F2B' }, null, o.label ? pan(-21.6, 6, 43.2, 16.4, '#fff', 2) + txt(0, 18.8, o.label, 13, { weight: 800, max: 39 }) : 'two');
    if (I !== 'none') s += PRO.shade(q[0], q[1], -10, 10, -7, 7, 0, .14);
    function gear(cx, cy, r, f) { var d = '', k, t, e = function (a, m) { return P([cx + Math.cos(a) * r * m, cy + Math.sin(a) * r * m * .56]); }; for (k = 0; k < 9; k++) { t = k * .698; d += (k ? ' L' : 'M') + e(t - .2, 1) + ' L' + e(t - .15, 1.28) + ' L' + e(t + .15, 1.28) + ' L' + e(t + .2, 1); } return '<path d="' + d + ' Z" transform="translate(0 2.6)" fill="' + PRO.mix(f, '#2B3A5C', .26) + '"' + PRO.line(f, 1) + ' stroke-linejoin="round"/><path d="' + d + ' Z" fill="' + f + '"' + PRO.line(f, .8) + ' stroke-linejoin="round"/><ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + n(r * .66) + '" ry="' + n(r * .37) + '" fill="' + PRO.mix(f, '#FFFFFF', .35) + '"/><ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + n(r * .26) + '" ry="' + n(r * .15) + '" fill="' + PRO.mix(f, '#2B3A5C', .5) + '"/>'; }
    if (I === 'gears') s += gear(q[0] - 9, q[1] - 4, 8.6, '#E8B95F') + gear(q[0] + 9, q[1] + 3, 7, '#C3CBD8');
    if (I === 'sand') s += cyl(q[0] - 4, q[1] - 9, 10, 9, { top: '#F4E3B9', side: '#B9C3D2', round: '#d5dae1' }) + '<path d="M' + P([q[0] - 12.4, q[1] - 9]) + ' q8.4,-13 16.8,0 q-8.4,5 -16.8,0 Z" fill="#F1DDAE"' + PRO.line('#E3C98E', .8) + '/>' + PRO.cyl(q[0] + 15, q[1] + 3, 0, 0, 3.6, 0, 8, { t: '#92D0D7', l: '#8CC4CB', r: '#5F9FA8' }, { in: '#C6E6EA' });
    if (I === 'violin') s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 3) + ') rotate(24)"><path d="M-17,0 c0,-8 8,-8 11,-4 c3,-3 11,-3 11,4 c0,7 -8,7 -11,4 c-3,4 -11,4 -11,-4 Z" transform="translate(-.6 1.8)" fill="#8A5230"/><path d="M-17,0 c0,-8 8,-8 11,-4 c3,-3 11,-3 11,4 c0,7 -8,7 -11,4 c-3,4 -11,4 -11,-4 Z" fill="#C27C4C"' + PRO.line('#C27C4C', .9) + '/><ellipse cx="-11" cy="-1.6" rx="3" ry="2.2" fill="#fff" fill-opacity=".22"/>' + ln('M3,0 H21', 2.6, '#6B4A38') + ln('M19,-2.6 v5.2', 1.4, '#6B4A38') + ln('M-10,-.8 H18 M-10,.8 H18', .5, '#FCE3A6') + '</g>';
    if (I === 'papers') for (i = 0; i < 4; i++) s += PRO.box(q[0] + (i % 2) * 1.6, q[1], -12, 12, -9, 9, i * 2, i * 2 + 1.8, { t: '#FFFFFF', l: '#EDF0F5', r: '#C3CDDC' }, { R: 1.2, f: .3 }) + (i === 3 ? '<g transform="' + onTop(q[0] + 1.6, q[1] - 7.8) + '">' + ln('M-9,-5 h14 M-9,-1 h18 M-9,3 h16', 1.1, '#B4BFD0') + '</g>' : '');
    if (I === 'stones') [[-12, 0, 6, '#B4BECE'], [6, -4, 4.4, '#B4BECE'], [2, 5, 5, '#F3CF6B'], [16, 7, 5, '#F3CF6B']].forEach(function (p) { s += stone(q[0] + p[0], q[1] + p[1] - 1, p[2], p[3]); });
    if (I === 'pan') s += rod([[q[0] + 12, q[1] - 2], [q[0] + 26, q[1] + 5]], 2.8, '#7D8AA3') + PRO.cyl(q[0], q[1], 0, 0, 9.2, 0, 7, { t: '#C9D1DF', l: '#C3CBD8', r: '#8D99AF' }, { in: '#E39A6C' }) + '<ellipse cx="' + n(q[0] - 3) + '" cy="' + n(q[1] - 7.4) + '" rx="3" ry="1.2" fill="#fff" fill-opacity=".45"/>';
    if (I === 'labels') [[-12, -3], [0, 3], [12, 9]].forEach(function (p) { s += '<g transform="' + onTop(q[0] + p[0], q[1] + p[1] - 1) + '">' + pan(-8, -5, 16, 10, '#fff', 1.2) + ln('M-4.6,0 h9', 2, '#E0986C') + '</g>'; });
    if (I === 'alarm') s += PRO.cyl(q[0], q[1], 0, 0, 8.6, 0, 6, { t: '#FFFFFF', l: '#EDF0F5', r: '#C3CDDC' }) + '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] - 6) + '" rx="7" ry="3.5" fill="none" stroke="#C3CDDC" stroke-width=".8"/>' + bulb(q[0], q[1] - 7, 2.4, false, '#D2665A');
    if (I === 'masks') [[-11, -3, '#D2766B'], [8, 5, '#7C9FCB']].forEach(function (p) { s += '<g transform="' + onTop(q[0] + p[0], q[1] + p[1] - 2) + '"><path d="M-9,-4 h18 q1,9 -5,8 q-3,0 -4,-3 q-1,3 -4,3 q-6,1 -5,-8 Z" fill="' + p[2] + '"' + PRO.line(p[2], .9) + ' stroke-linejoin="round"/><circle cx="-4" cy="-1" r="1.7" fill="#fff"/><circle cx="4" cy="-1" r="1.7" fill="#fff"/></g>'; });
    if (I === 'lamp') s += PRO.cyl(q[0], q[1], 0, 0, 5.6, 0, 2.6, { t: '#8D99AF', l: '#74829C', r: '#56637F' }) + rod([[q[0], q[1] - 3], [q[0], q[1] - 19], [q[0] + 10, q[1] - 24]], 1.7, '#8D99AF') + '<path d="' + poly([[q[0] + 6, q[1] - 30], [q[0] + 14, q[1] - 26], [q[0] + 18.6, q[1] - 13], [q[0] + .6, q[1] - 21]], 2.4) + '" fill="#F3CF6B"' + PRO.line('#F3CF6B', .9) + '/>' + ln('M' + P([q[0] + 6.6, q[1] - 26.6]) + ' l-2.4,5', 1.2, '#FFFFFF', .7);
    return wrapG('ido-worktable', s, o);
  }
  G.workTable = function (x, y) { return { x: x, y: y, a: 43, t: 26, hu: 31, hv: 18 }; };
  // end WorkTable

  // begin NoteCard
  // NoteCard: a large card on a stand, with a title and some lines. In this course: the arguments, a recipe, a label or a report that somebody reads.
  // o: title (a text of 9 characters at most), rows (3 texts of 10 characters at most), mark (a text: 'ok' a green tick, 'bad' a red cross), color (the bar of the title), blank (true: no lines), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 74. Outline G.noteCard(x, y).
  function NoteCard(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 74, s = '', R = o.rows || [], g, i, C = o.color || '#F0CA74';
    if (o.highlight) s += ring(x, y + 74, 41, 17);
    s += prism(x, y + 70, 22, 9, 4, 'slab') + prism(x, y + 54, 2.6, 2.2, 17, WOOD, { shadow: false }) + leaf(x, F, -37, 37, 11, 74);
    g = '<path d="M-34.4,17 V4.6 q0,-2 2,-2 H32.4 q2,0 2,2 V17 Z" fill="' + C + '"' + PRO.line(C, .8) + '/>' + (o.title ? txt(0, 14.6, o.title, 13, { weight: 800, max: 64 }) : ln('M-27,9.8 h26', 2.2, '#FFFFFF', .75));
    for (i = 0; i < 3; i++) { if (R[i]) g += txt(0, 31.5 + i * 12.2, R[i], 12.8, { weight: 600, max: 66 }); else if (!o.blank && !R.length) g += ln('M-27,' + n(28 + i * 11) + ' h' + [54, 40, 48][i], 1.8, '#C3CDDC'); }
    if (o.mark) g += mark(32, 58, o.mark === 'ok' ? 'ok' : 'bad', 9);
    return wrapG('ido-notecard', s + onL(x, y, 1, g), o);
  }
  G.noteCard = function (x, y) { return { x: x, y: y, a: 42, t: 74, parts: [{ hu: 37, hv: 2, t: 58 }, { z: 70, hu: 22, hv: 9, t: 4 }] }; };
  // end NoteCard

  // begin DayLeaf
  // DayLeaf: a calendar on a low stand, with one day on its page. In this course: a hidden input, the date that a function reads with no parameter.
  // o: month (a text of 5 characters at most), day (a text of 2 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 62. Outline G.dayLeaf(x, y).
  function DayLeaf(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 62, s = '', g, K = '#D2665A';
    if (o.highlight) s += ring(x, y + 62, 30, 17);
    s += prism(x, y + 57, 20, 9, 5, WOOD) + PRO.shade(x, y + 57, -18, 18, -3, 3, 0, .2) + leaf(x, F, -25, 25, 5, 62, '#FFFFFF', 1.6);
    g = '<path d="M-23,18 V4.6 q0,-2 2,-2 H21 q2,0 2,2 V18 Z" fill="' + K + '"' + PRO.line(K, .8) + '/><text x="0" y="14.8" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">' + esc(o.month || 'March') + '</text>' + txt(0, 46.4, o.day || '31', 27, { weight: 800, max: 40 }) + ln('M-20,53.6 h40', .8, '#D3DAE5');
    s += onL(x, y, 1.6, g); [-13, 13].forEach(function (u) { var c = Q(x, y, u, -1); s += '<path d="M' + P([c[0], c[1] + 3]) + ' v-5 q0,-3 2,-2.4" fill="none" stroke="#7D8AA3" stroke-width="2.6" stroke-linecap="round"/><path d="M' + P([c[0], c[1] + 3]) + ' v-5 q0,-3 2,-2.4" fill="none" stroke="#D3DAE5" stroke-width="1.3" stroke-linecap="round"/>'; });
    return wrapG('ido-dayleaf', s, o);
  }
  G.dayLeaf = function (x, y) { return { x: x, y: y, a: 34, t: 62, parts: [{ hu: 25, hv: 2, t: 57 }, { z: 57, hu: 20, hv: 9, t: 5 }] }; };
  // end DayLeaf

  // begin IceCounter
  // IceCounter: the counter of an ice cream parlour with tubs of ice cream, an awning and a person. In this course: the shell of a program, which meets the world.
  // o: tubs (0 to 4: the tubs that are full), open (false: the awning is closed), shirt, skin, hair, bun, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 28. Outline G.iceCounter(x, y).
  function IceCounter(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 28, hu = 33, hv = 17, s = '', i, c, m = o.tubs == null ? 4 : o.tubs, C = ['#EDA9BD', '#A97B58', '#F6E6B7', '#AED6A6'], g = '';
    if (o.highlight) s += ring(x, y + 28, hu + 8, hv + 12);
    c = Q(x, y + 28, 0, hv + 7); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, face: 'left', hold: 'none' });
    for (i = 0; i < 6; i++) g += '<path d="M' + n(-24 + i * 8) + ',6.4 h4 v16.4 h-4 Z" fill="#fff" fill-opacity=".55"/>';
    s += prism(x, y + 3.6, hu - 1.4, hv - 1.2, 24.4, { top: '#f5f1ea', side: '#E8B6C4' }) + onL(x, y, hv - 1.2, g) + PRO.box(x, F, -hu, hu, -hv, hv, 24, 28, { t: '#FBF9F5', l: '#E9E4DB', r: '#CBC5BA' }, {}) + PRO.plate(x, y, -30, 21, -7.4, 9.4, .1, '#E4E9F1', { R: 4, e: .8 });
    for (i = 0; i < 4; i++) { c = Q(x, y, -23 + i * 12.4, 1); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="7.8" ry="4.2" fill="#A9B4C6" stroke="#74839D" stroke-width=".9"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + .5) + '" rx="6.4" ry="3.1" fill="#8592AA"/>' + (i < m ? '<path d="M' + P([c[0] - 6.4, c[1] + .4]) + ' q0,-7 6.4,-7.4 q6.4,.4 6.4,7.4 q-6.4,4.8 -12.8,0 Z" fill="' + C[i] + '"' + PRO.line(C[i], .8) + '/>' + ln('M' + P([c[0] - 3.6, c[1] - 2]) + ' q1,-3 3.6,-3.4', 1.3, '#FFFFFF', .6) : ''); }
    s += onL(x, y, hv, '<path d="M-5.4,10.6 h10.8 l-4.4,12.4 q-1,1.4 -2,0 Z" fill="#E3B987"' + PRO.line('#E3B987', .9) + ' stroke-linejoin="round"/>' + ln('M-3.4,13 l4.4,5 M3.4,13 l-4.4,5', .7, '#A97F52', .7) + '<path d="M-7,9.4 a7,6.6 0 0 1 14,0 q0,2.4 -2.4,1.6 q-2.2,1.6 -4.6,.2 q-2.4,1.4 -4.6,-.2 q-2.4,.8 -2.4,-1.6 Z" fill="#EDA9BD"' + PRO.line('#EDA9BD', .9) + '/>' + ln('M-4.4,7.4 q.8,-2.6 3,-3', 1.2, '#FFFFFF', .7));
    return wrapG('ido-icecounter', s, o);
  }
  G.iceCounter = function (x, y) { return { x: x, y: y, a: 50, t: 28, hu: 35, hv: 19 }; };
  // end IceCounter

  // begin RollerCoaster
  // RollerCoaster: a small roller coaster with a hill, a loop and a car. In this course: the thing that a program protects with its checks.
  // o: car (0 to 2: at the station, on the hill, in the valley), highlight, enter, dim.
  // (x, y) is the centre of the platform; floor at y + 20. Outline G.rollerCoaster(x, y).
  function RollerCoaster(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', hu = 40, hv = 16, f = y + 12, i, K = '#D2766B', p;
    if (o.highlight) s += ring(x, y + 20, hu + 7, hv + 7);
    s += prism(x, y + 12, hu, hv, 8, { top: '#C9E3B7', side: '#9ABF80' });
    var T = 'M' + P([x - 46, f - 10]) + ' C' + P([x - 30, f - 10]) + ' ' + P([x - 34, f - 66]) + ' ' + P([x - 18, f - 66]) + ' C' + P([x - 2, f - 66]) + ' ' + P([x - 6, f - 12]) + ' ' + P([x + 12, f - 4]) + ' C' + P([x + 24, f + 1]) + ' ' + P([x + 22, f - 34]) + ' ' + P([x + 34, f - 34]) + ' C' + P([x + 42, f - 34]) + ' ' + P([x + 40, f + 2]) + ' ' + P([x + 48, f + 10]);
    [[-31, -38, -11], [-18, -64, -5], [-5, -40, 0], [12, -4, 7], [33, -33, 10]].forEach(function (p) { s += '<ellipse cx="' + n(x + p[0]) + '" cy="' + n(f + p[2] + 6) + '" rx="4" ry="2" fill="#B9C3D2" stroke="#74839D" stroke-width=".7"/>' + rod([[x + p[0], f + p[1]], [x + p[0], f + p[2] + 5.6]], 1.9, '#C3CBD8'); });
    s += ln([[x - 18, f - 34], [x - 6, f - 28]], 1.2, '#94A0B6') + ln([[x - 30, f - 30], [x - 18, f - 34]], 1.2, '#94A0B6');
    s += '<path d="' + T + '" transform="translate(4 2)" fill="none" stroke="' + PRO.mix(K, '#2B3A5C', .3) + '" stroke-width="1.7" stroke-linecap="round"/><path d="' + T + '" transform="translate(2 1)" fill="none" stroke="#B0606A" stroke-width="4.4" stroke-dasharray="1.1 4"/>' + rod(T, 2.6, K);
    p = [[-41, -11, 0], [-17, -67, 4], [12, -5, 20]][o.car || 0];
    s += '<g transform="translate(' + n(x + p[0]) + ' ' + n(f + p[1]) + ') rotate(' + p[2] + ')">' + bust([-4.6, -5], '#E9C56F', '#3A2F2B', .74) + bust([5, -5], '#A9C68C', '#9E663B', .74, '#E9C3A3') + '<path d="M-13,-8.6 q0,-1.8 1.8,-1.8 h1.6 q1.4,0 1.6,1.4 q.4,2 2.4,2 h12.8 q8,.6 9,5 q.2,1.6 -1.4,1.6 h-26 q-1.8,0 -1.8,-1.8 Z" fill="#7C9FCB"' + PRO.line('#7C9FCB', 1) + ' stroke-linejoin="round"/>' + ln('M-10.4,-3.2 H12', 1.1, '#FFFFFF', .7) + [-7, 7].map(function (a) { return '<circle cx="' + a + '" cy="0" r="2.3" fill="#56637F"/><circle cx="' + a + '" cy="0" r="1" fill="#D3DAE5"/>'; }).join('') + '</g>';
    return wrapG('ido-rollercoaster', s, o);
  }
  G.rollerCoaster = function (x, y) { return { x: x, y: y, a: 96, t: 20, parts: [{ y: 12, hu: 40, hv: 16, t: 8 }] }; };
  // end RollerCoaster

  // begin CardRing
  // CardRing: a ring with cards on a stand, each card with one rule. In this course: a list of function values.
  // o: cards (1 to 4), word (the text on the front card, 7 characters at most), note (true: a small yellow note sits on the front card), highlight, enter, dim.
  // (x, y) is the top of the cards; floor at y + 62. Outline G.cardRing(x, y).
  function CardRing(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 62, s = '', m = o.cards || 3, i, C = ['#AAC9E9', '#BCDEB4', '#F2C0CC', '#FCE3A6'];
    if (o.highlight) s += ring(x, y + 62, 24, 18);
    s += PRO.shade(x, F, -8, 8, -8, 8, 0, .24) + PRO.cyl(x, F, 0, 0, 8.4, 0, 3.4, { t: '#8D99AF', l: '#7D8AA3', r: '#5F6E8A' }) + rod([[x, y + 58], [x, y - 8], [x - 5, y - 8.6]], 2.2, '#A9B2C4');
    for (i = m - 1; i >= 0; i--) s += leaf(x + i * 7, y + 38 - i * 4, -25, 25, 0, 38, i ? C[i] : '#FFFFFF', .8) + (i ? '' : onL(x, y, .8, '<path d="M-23,9.6 V4 q0,-1.8 1.8,-1.8 H21.2 q1.8,0 1.8,1.8 V9.6 Z" fill="#AAC9E9"' + PRO.line('#AAC9E9', .8) + '/>' + (o.word ? txt(0, 27.4, o.word, 13, { weight: 800, max: 44 }) : ln('M-18,17 h32 M-18,23 h26 M-18,29 h30', 1.6, '#C3CDDC'))));
    if (o.note) s += '<g transform="translate(' + n(x + 14) + ' ' + n(y + 37) + ') matrix(1 .5 0 1 0 0)">' + pan(-9, 0, 18, 14, '#FBD86F', 1.2) + ln('M-5,5 h10 M-5,9 h6', 1.2, '#A98A3E') + '</g>';
    s += '<circle cx="' + n(x - 6) + '" cy="' + n(y - 5) + '" r="6.6" fill="none" stroke="#7D8AA3" stroke-width="3.4"/><circle cx="' + n(x - 6) + '" cy="' + n(y - 5) + '" r="6.6" fill="none" stroke="#C9D1DF" stroke-width="2"/><path d="M' + P([x - 11, y - 7.4]) + ' a5.6,5.6 0 0 1 4,-3.6" fill="none" stroke="#fff" stroke-width=".9" stroke-linecap="round"/>';
    return wrapG('ido-cardring', s, o);
  }
  G.cardRing = function (x, y) { return { x: x, y: y, a: 46, t: 62, parts: [{ hu: 25, hv: 8, t: 38 }, { z: 58, hu: 12, hv: 12, t: 4 }] }; };
  // end CardRing

  // begin Telescope
  // Telescope: a large telescope on a round base. In this course: a slow call that can fail, such as a web site.
  // o: cloud (true: a cloud is in front of it), star (true: it sees the comet), highlight, enter, dim.
  // (x, y) is the top of the base; floor at y + 30. Outline G.telescope(x, y).
  function Telescope(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', S = { t: '#E9ECF2', l: '#D3DAE5', r: '#9CA8BC' };
    if (o.highlight) s += ring(x, y + 30, 30, 30);
    function tube(a, h, w, c, r) { var g = PRO.def('linearGradient', ' gradientUnits="userSpaceOnUse" x1="0" y1="' + n(-h / 2) + '" x2="0" y2="' + n(h / 2) + '"><stop offset="0" stop-color="' + PRO.mix(c, '#FFFFFF', .3) + '"/><stop offset=".3" stop-color="' + PRO.mix(c, '#FFFFFF', .5) + '"/><stop offset=".62" stop-color="' + c + '"/><stop offset="1" stop-color="' + PRO.mix(c, '#2B3A5C', .24) + '"/>'); return '<defs>' + g.d + '</defs><rect x="' + a + '" y="' + n(-h / 2) + '" width="' + w + '" height="' + h + '" rx="' + r + '" fill="url(#' + g.id + ')"' + PRO.line(c, 1) + '/>'; }
    s += PRO.shade(x, F, -16, 16, -16, 16, 0, .3) + PRO.cyl(x, F, 0, 0, 16.2, 0, 30, S) + '<path d="M' + P([x - 22.8, y + 7]) + ' a22.8,11.4 0 0 0 45.6,0 M' + P([x - 22.8, y + 25]) + ' a22.8,11.4 0 0 0 45.6,0" fill="none" stroke="#8D99AF" stroke-width=".9" stroke-opacity=".6"/>';
    s += PRO.door(x - 6, y + 17, 12, y + 41.4, '#B4BECE', { k: 3 }) + '<circle cx="' + n(x + 3.2) + '" cy="' + n(y + 30) + '" r=".9" fill="#74839D"/>' + PRO.cyl(x, F, 0, 0, 7, 30, 33, S) + PRO.cyl(x, F, 0, 0, 4.8, 33, 47, { t: '#C3CBD8', l: '#B4BECE', r: '#8592AA' });
    s += '<g transform="translate(' + n(x) + ' ' + n(y - 24) + ') rotate(-36)">' + tube(-29, 8, 9, '#8592AA', 2.2) + tube(-21, 11, 9, '#A9B4C6', 2) + tube(-14, 18, 46, '#EFEBE3', 3) + tube(28, 23, 9, '#7C9FCB', 3.4) + tube(-4, 20, 5, '#C3CBD8', 1.6) + '</g>' + bulb(x, y - 21, 3.4, false, '#A9B4C6');
    if (o.star) s += ln('M' + P([x + 44, y - 62]) + ' q-16,2 -30,-6', 4.4, '#FBE3A0') + '<path d="' + poly([[47, -70], [49.8, -64.4], [55.6, -64], [51.2, -60], [52.4, -54.2], [47, -57.2], [41.6, -54.2], [42.8, -60], [38.4, -64], [44.2, -64.4]].map(function (q) { return [x + q[0], y + q[1]]; }), 1.2) + '" fill="#FBD86F"' + PRO.line('#E3B75F', .9) + '/>';
    if (o.cloud) s += '<path d="M' + P([x + 20, y - 46]) + ' q-9,0 -8,-8 q1,-7 9,-6 q4,-10 14,-7 q8,-2 10,6 q9,0 8,8 q-1,7 -9,7 Z" fill="#EDF1F6" stroke="#A9B4C8" stroke-width="1"/>' + ln('M' + P([x + 19, y - 50]) + ' h22', 1.4, '#D3DAE5');
    return wrapG('ido-telescope', s, o);
  }
  G.telescope = function (x, y) { return { x: x, y: y, a: 52, t: 30, hu: 18, hv: 18 }; };
  // end Telescope

  // begin StoneRow
  // StoneRow: a long tray with stones from a river, gold or grey. In this course: the elements of a list.
  // o: stones (a list of 6 at most: 'g' gold, 'r' raw and grey, 'b' black, 'G' a large gold one, 'R' a large raw one), label (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the tray; floor at y + 18. Outline G.stoneRow(x, y).
  function StoneRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 12, s = '', L = o.stones || ['g', 'r', 'g', 'G', 'b'], C = { g: '#F3CF6B', G: '#F3CF6B', r: '#B9C3D2', R: '#B9C3D2', b: '#74829C' };
    if (o.highlight) s += ring(x, y + 18, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 18, WOOD) + PRO.well(x, y, -hu + 3, hu - 3, -hv + 3, hv - 3, 0, 4, 4, '#B0926A', '#E9DCC6') + '<path d="' + PRO.ringD(x, y, -hu + 3, hu - 3, -hv + 3, hv - 3, 4, 0) + '" fill="none"' + PRO.line(WOOD.side, .9) + '/>';
    L.slice(0, 6).forEach(function (k, i) { var c = Q(x, y, L.length === 1 ? 0 : -hu + 9 + i * (2 * hu - 18) / Math.max(1, Math.min(6, L.length) - 1), 0), r = k === 'G' || k === 'R' ? 7.4 : 4.8; if (C[k]) s += '<ellipse cx="' + n(c[0] + 1) + '" cy="' + n(c[1] + 3.4) + '" rx="' + r + '" ry="' + n(r * .4) + '" fill="#6B5A48" fill-opacity=".22"/>' + stone(c[0], c[1] + 2.4, r, C[k]); });
    s += o.label ? onL(x, y, hv, pan(-24, 2.4, 48, 13.4, '#fff', 2) + txt(0, 13.4, o.label, 12.6, { weight: 800, max: 44 })) : slit(x, y + 18, hu, hv, 7, WOOD.side);
    return wrapG('ido-stonerow', s, o);
  }
  G.stoneRow = function (x, y) { return { x: x, y: y, a: 48, t: 18, hu: 38, hv: 14 }; };
  // end StoneRow

  // begin TallClock
  // TallClock: a tall wooden clock with a pendulum. In this course: the object that a chain of calls works on.
  // o: go (false: it does not work), paper (a text of 6 characters at most, on a paper that hangs on it), clean (true: it shines), highlight, enter, dim.
  // (x, y) is the top-face centre of the head; floor at y + 92. Outline G.tallClock(x, y).
  function TallClock(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 92, s = '', M = o.clean ? { top: '#E9BD8F', side: '#C98B58' } : { top: '#C4A88A', side: '#A38263' }, g, b = o.go !== false, B = '#EBC46A', S = M.side, i, d = '';
    if (o.highlight) s += ring(x, y + 92, 24, 21);
    s += prism(x, y + 78, 17, 13, 14, M) + onL(x, y + 78, 13, pan(-11, 3.4, 22, 7.4, PRO.mix(S, M.top, .45))) + PRO.shade(x, y + 78, -13, 14, -10, 10, 0, .2) + prism(x, y + 30, 13, 10, 48, M, { shadow: false }) + PRO.box(x, F, -14.6, 14.6, -11.4, 11.4, 58, 62, ton(PRO.mix(S, M.top, .4)), { R: 3, f: .6 }) + prism(x, y + 1, 17, 13, 29, M, { shadow: false });
    s += PRO.run(x, F, 'v', [[-18, 90, .8], [-18, 93.4, 1.4], [-10, 95.4, 5], [0, 101, 6], [10, 95.4, 5], [18, 93.4, 1.4], [18, 90, .8]], -14, 14, { t: PRO.mix(M.top, '#FFFFFF', .2), m: PRO.mix(S, M.top, .5), d: S }, 2);
    for (i = 0; i < 12; i++) d += 'M' + n(Math.cos(i * .5236) * 9.6) + ',' + n(16 + Math.sin(i * .5236) * 9.6) + ' l' + n(-Math.cos(i * .5236) * 1.4) + ',' + n(-Math.sin(i * .5236) * 1.4) + ' ';
    g = '<circle cx="0" cy="16" r="11.8" fill="' + B + '"' + PRO.line(B, .9) + '/><circle cx="0" cy="16" r="10.4" fill="#FFFFFF" stroke="#C3A766" stroke-width=".6"/>' + ln(d, .9, '#8F9CB4') + (b ? ln('M0,16 V9 M0,16 L5.2,18.6', 1.4, '#46557A') : ln('M0,16 L-4.8,21.4 M0,16 L3.6,22.6', 1.6, '#D2665A')) + '<circle cx="0" cy="16" r="1.2" fill="#46557A"/>';
    s += onL(x, y, 13, g) + onL(x, y + 30, 10, nook(-7.6, 6, 15.2, 37, 2.6, S, 2) + ln('M0,6.8 L' + (b ? 2.6 : 0) + ',30', 1.4, B) + '<circle cx="' + (b ? 3 : 0) + '" cy="33" r="4" fill="' + B + '"' + PRO.line(B, .9) + '/><circle cx="' + (b ? 2 : -1) + '" cy="31.8" r="1.1" fill="#fff" fill-opacity=".7"/>' + ln('M-4.4,10 L-6,18', 1.2, '#FFFFFF', .4));
    if (o.paper) s += '<g transform="translate(' + n(x + 16) + ' ' + n(y + 48) + ') rotate(-5)">' + pan(-25, -9, 50, 19, '#FCE3A6', 2) + txt(0, 5, o.paper, 13, { weight: 800, max: 46 }) + '</g>';
    return wrapG('ido-tallclock', s, o);
  }
  G.tallClock = function (x, y) { return { x: x, y: y, a: 44, t: 92, parts: [{ hu: 17, hv: 13, t: 92 }] }; };
  // end TallClock

  // begin GlassOven
  // GlassOven: an oven for glass with a fire in its mouth and a chimney. In this course: one step of a chain that can go wrong.
  // o: fire (0 to 2, default 1), off (true: it is cold), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the oven; floor at y + 42. Outline G.glassOven(x, y).
  function GlassOven(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 42, hu = 27, hv = 18, s = '', c = Q(x, y, 12, -4), g, K = '#C6866D';
    if (o.highlight) s += ring(x, y + 42, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 42, { top: '#E3BBA8', side: K }) + bricks(x, F, hu, hv, 0, 41, 8.2, K) + PRO.shade(c[0], c[1], -6, 6, -6, 6, 0, .18) + PRO.cyl(c[0], c[1], 0, 0, 4.6, 0, 22, { t: '#DDA892', l: K, r: '#A2654E' }) + PRO.cyl(c[0], c[1], 0, 0, 5.6, 21, 25, { t: '#E3BBA8', l: '#D39A83', r: '#AD6F58' }, { in: '#8A6A5E' });
    g = '<path d="M-16.4,41.4 V25 Q-16.4,10.4 0,10.4 Q16.4,10.4 16.4,25 V41.4 Z" fill="#F0E2D6" stroke="#A9897A" stroke-width=".9"/><path d="M-12.6,41.4 V25.4 Q-12.6,14 0,14 Q12.6,14 12.6,25.4 V41.4 Z" fill="' + (o.off ? '#8A7770' : '#7C5A50') + '"/><path d="M-12.6,41.4 l4,-4 h21.2 v4 Z" fill="#B0948A"/>' + ln('M-13.6,17.4 l-2,-2 M-7,12.8 l-1.4,-2 M7,12.8 l1.4,-2 M13.6,17.4 l2,-2 M0,13.4 v-2.4', .8, '#A9897A');
    if (!o.off) g += '<ellipse cx="0" cy="30" rx="10.6" ry="10.6" fill="#F6B354" fill-opacity=".28"/><path d="M-9,39 q-1,-9 3.6,-14 q1,5 3.6,4 q-1,-8 3.6,-12 q0,8 4.6,11 q3.6,5 1.8,11 Z" fill="#EE9450"' + PRO.line('#E07A48', .8) + ' stroke-linejoin="round"/><path d="M-4,39 q0,-6 4,-9 q4,4 4,9 Z" fill="#FBDD86"/>';
    s += onL(x, y, hv, g);
    if (o.sign) s += sign(x, F, -24, 24, -hv, 38.6, 53.6, o.sign, null, 13);
    if (o.fire === 2) s += smoke([c[0] - 1, c[1] - 27], 26, 4);
    return wrapG('ido-glassoven', s, o);
  }
  G.glassOven = function (x, y) { return { x: x, y: y, a: 78, t: 42, hu: 29, hv: 20 }; };
  // end GlassOven

  // begin GlassVase
  // GlassVase: a glass vase on a small table. In this course: the good result at the end of a chain, or the error in its place.
  // o: broken (true: pieces), note (a text of 7 characters at most: a red note in place of the vase), n (1 or 3 vases), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.glassVase(x, y).
  function GlassVase(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    if (o.highlight) s += ring(x, y + 26, 30, 23);
    s += table(x, y, 23, 15, 26, WOOD, 'one');
    function vase(a, b, f) { return PRO.shade(a, b, -6, 6, -5, 5, 0, .2) + '<path d="M' + P([a - 7, b - 30]) + ' q3,3 2,8 q-9,6 -6,16 q2,7 11,7 q9,0 11,-7 q3,-10 -6,-16 q-1,-5 2,-8 Z" fill="' + f + '" fill-opacity=".86"' + PRO.line(f, 1) + ' stroke-linejoin="round"/><path d="M' + P([a + 7.4, b - 17]) + ' q3.4,6 1,11.6 q-2,4.4 -7,5" fill="none" stroke="' + PRO.mix(f, '#2B3A5C', .3) + '" stroke-opacity=".35" stroke-width="2.4" stroke-linecap="round"/><ellipse cx="' + n(a) + '" cy="' + n(b - 30) + '" rx="7" ry="2.8" fill="' + PRO.mix(f, '#FFFFFF', .72) + '"' + PRO.line(f, .9) + '/><path d="M' + P([a - 5.4, b - 13]) + ' q-2.4,5 .8,8.6" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round" stroke-opacity=".9"/>'; }
    if (o.note) s += '<g transform="translate(' + n(x) + ' ' + n(y - 12) + ') rotate(-5)">' + pan(-29, -11, 58, 21, '#F8C9C4', 2.4) + txt(0, 4.4, o.note, 13, { weight: 800, max: 54 }) + '</g>';
    else if (o.broken) [[-12, 0, 0], [-2, 4, 40], [8, -3, 80], [13, 6, 20], [-4, -5, 130]].forEach(function (p) { s += '<g transform="translate(' + n(x + p[0]) + ' ' + n(y + p[1]) + ') rotate(' + p[2] + ')"><path d="' + poly([[-6, 3], [0, -5], [6, 2]], 1) + '" fill="#A4D6DC"' + PRO.line('#7FBAC3', .8) + '/>' + ln('M-2.6,.8 L0,-2.6', .9, '#FFFFFF', .8) + '</g>'; });
    else if (o.n === 3) s += vase(x + 11, y - 5, '#EDA9BD') + vase(x - 11, y - 4, '#92D0D7') + vase(x + 1, y + 5, '#BCDEB4');
    else s += vase(x, y + 1, '#92D0D7');
    return wrapG('ido-glassvase', s, o);
  }
  G.glassVase = function (x, y) { return { x: x, y: y, a: 70, t: 26, hu: 25, hv: 17 }; };
  // end GlassVase

  // begin Fridge
  // Fridge: a tall fridge with two doors. In this course: the world outside, or a real service that a test does not use.
  // o: open (true: the door is open), food (0 to 3, default 3: what lies in it), note (a text of 6 characters at most on the door), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 74. Outline G.fridge(x, y).
  function Fridge(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 74, hu = 20, hv = 16, s = '', g, m = o.food == null ? 3 : o.food, M = { top: '#F4F7FA', side: '#C9D5E0' };
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu + 2, hu - 2, -hv + 2, hv - 2, 0, 3, { t: '#8D99AF', l: '#8D99AF', r: '#74829C' }, { f: 0 }) + PRO.box(x, F, -hu, hu, -hv, hv, 2.6, 74, { t: M.top, l: M.side, r: '#A6B6C6' }, {});
    if (o.open) {
      g = nook(-15, 5, 30, 62, 5, '#EAF3F8', 2) + '<rect x="-14.4" y="5.4" width="29" height="61.2" rx="1.6" fill="#EEF7FB" fill-opacity=".72"/>';
      g += [26, 47].map(function (k) { return '<path d="M-14.4,' + k + ' l4,-4 h24.6 v4 Z" fill="#fff" fill-opacity=".85"/>' + ln('M-14,' + k + ' H14.2', 1.3, '#A9BCD0'); }).join('');
      if (m > 0) g += pan(-10, 13, 7.6, 12.4, '#FFFFFF', 1.4) + '<path d="M-9.6,17 h6.8 v4 h-6.8 Z" fill="#A9C7EA"/><circle cx="5.4" cy="21" r="4.4" fill="#D2665A"' + PRO.line('#D2665A', .8) + '/>' + ln('M5.4,16.6 q0,-1.8 1.6,-2.4', 1, '#7A6048');
      if (m > 1) g += '<path d="M-10,46.4 v-6 q0,-1 1,-1 h11 l6,7 Z" fill="#F3CF6B"' + PRO.line('#F3CF6B', .8) + ' stroke-linejoin="round"/><circle cx="-5" cy="43.4" r="1.1" fill="#DDB04E"/><circle cx="0" cy="44.2" r=".8" fill="#DDB04E"/>';
      if (m > 2) g += '<ellipse cx="-4.6" cy="62.4" rx="6.8" ry="4.4" fill="#BCDEB4"' + PRO.line('#BCDEB4', .8) + '/><circle cx="7.4" cy="61.8" r="4.4" fill="#E39A6C"' + PRO.line('#E39A6C', .8) + '/>';
      s += onL(x, y, hv, g) + PRO.box(x, F, -hu - .6, -hu + 2.4, -hv - 23, -hv - .6, 4, 72, { t: '#F4F7FA', l: '#DCE5ED', r: '#E9EFF4' }, { R: 1.2, f: .5 }) + onR(x, F - 72, -hu + 2.4, pan(-hv - 20, 12, 16, 9, '#F6F9FB') + pan(-hv - 20, 34, 16, 9, '#F6F9FB'));
    } else {
      s += slit(x, F, hu, hv, 47, M.side);
      function grip(a, b) { return ln('M12,' + a + ' v' + b, 3.6, '#7D8AA3') + ln('M12,' + a + ' v' + b, 2.2, '#EDF1F6'); }
      g = grip(11.4, 9) + grip(33, 14) + ln('M-14,7 h7', 1.4, '#8D99AF') + (o.note ? pan(-14.4, 36, 24, 17, '#FCE3A6') + txt(-2.4, 48.8, o.note, 12.8, { weight: 800, max: 21 }) + '<circle cx="-2.4" cy="36.4" r="1.7" fill="#D2766B"' + PRO.line('#D2766B', .6) + '/>' : '');
      s += onL(x, y, hv, g);
    }
    return wrapG('ido-fridge', s, o);
  }
  G.fridge = function (x, y) { return { x: x, y: y, a: 40, t: 74, hu: 22, hv: 18 }; };
  // end Fridge

  // begin FoundShelf
  // FoundShelf: a tall shelf with lost things, in front of the wall of an office. In this course: a source with many elements.
  // o: full (0 to 3: the boards that are full, default 3), find (true: the violin is in view), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 88. Outline G.foundShelf(x, y).
  function FoundShelf(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 88, hu = 34, hv = 8, s = '', r, c, i, q, k, m = o.full == null ? 3 : o.full, C = ['#DE958E', '#9ABEDC', '#F0C895', '#BCDEB4', '#C9B9E3'];
    if (o.highlight) s += ring(x, y + 88, hu + 8, hv + 9);
    s += PRO.shade(x, F, -hu, hu, -hv * 2, 2, 0, .26) + prism(x, y + 8, hu, 2, 80, { top: '#EAD9C0', side: '#CFA97A' }, { shadow: false });
    for (r = 0; r < 3; r++) { c = Q(x, y + 36 + r * 24, 0, -hv); s += prism(c[0], c[1], hu, hv, 3.6, WOOD, { shadow: false });
      if (r < m) for (i = 0; i < 4; i++) { q = Q(x, y + 36 + r * 24, -25 + i * 16.6, -hv); k = C[(i + r * 2) % 5]; s += PRO.shade(q[0], q[1], -5, 5, -4, 4, 0, .16);
        if (o.find && r === 1 && i === 2) { s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 9) + ') rotate(-62)"><path d="M-9,0 c0,-5 5,-5 7,-3 c2,-2 8,-2 8,3 c0,5 -6,5 -8,3 c-2,2 -7,2 -7,-3 Z" fill="#C27C4C"' + PRO.line('#C27C4C', .9) + '/>' + ln('M5,0 h10', 1.8, '#6B4A38') + ln('M-5,0 h18', .5, '#FCE3A6') + '</g>'; continue; }
        if ((i + r) % 3 === 0) s += PRO.cyl(q[0], q[1], 0, 0, 3.6, 0, 11, { t: PRO.mix(k, '#FFFFFF', .4), l: k, r: PRO.mix(k, '#2B3A5C', .18) });
        else if ((i + r) % 3 === 1) s += prism(q[0], q[1] - 12, 6, 4.6, 12, { top: PRO.mix(k, '#FFFFFF', .4), side: k }, { shadow: false }) + ln([Q(q[0], q[1], -4.4, -4.6, 8), Q(q[0], q[1], 4.4, -4.6, 8)], .9, PRO.tone(k), .6);
        else s += '<path d="M' + P([q[0] - 3, q[1] - 8]) + ' q0,-6 3,-6 q3,0 3,6" fill="none" stroke="' + PRO.tone(k) + '" stroke-width="1.5"/><path d="M' + P([q[0] - 6.4, q[1] + .6]) + ' q-.6,-1 .2,-7.4 q.4,-2.4 2.6,-2.4 h7.2 q2.2,0 2.6,2.4 q.8,6.4 .2,7.4 q-6.4,3 -12.8,0 Z" fill="' + k + '"' + PRO.line(k, .9) + ' stroke-linejoin="round"/>' + ln('M' + P([q[0] - 4.6, q[1] - 5.8]) + ' h9.2', .8, '#FFFFFF', .55); } }
    s += sign(x, F, -28, 28, -2, 69.6, 86, o.sign || 'lost', null, 13);
    return wrapG('ido-foundshelf', s, o);
  }
  G.foundShelf = function (x, y) { return { x: x, y: y, a: 42, t: 88, parts: [{ hu: 34, hv: 16, t: 88 }] }; };
  // end FoundShelf

  // begin TrickBox
  // TrickBox: a purple box with stars and a lid. In this course: a class that another program must describe.
  // o: label (a text of 7 characters at most), open (true: the lid is up, and a rabbit looks out), highlight, enter, dim.
  // (x, y) is the top-face centre of the box; floor at y + 30. Outline G.trickBox(x, y).
  function TrickBox(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, hu = 27, hv = 18, s = '', M = { top: '#B9A3D9', side: '#947CB8' }, b, g, K = '#F3CF6B';
    if (o.highlight) s += ring(x, y + 30, hu + 9, hv + 9);
    if (o.open) { b = Q(x, y, 0, hv + 1); s += prism(b[0], b[1] - 24, hu + 2, 2.5, 26, M, { shadow: false }) + onL(b[0], b[1] - 24, 2.5, pan(-hu + 2, 3.4, 2 * hu - 4, 18, '#C9B9E3', 2)); }
    s += prism(x, y, hu, hv, 30, M);
    if (o.open) {
      s += hole(x, y, hu - 3.4, hv - 3.4, 9, M.side);
      s += '<g stroke="#8F9CB4" stroke-width=".9" fill="#fff" stroke-linejoin="round"><path d="M' + P([x - 6, y - 10]) + ' q-7,-17 -1,-19 q6,2 4,18 Z M' + P([x + 3, y - 10]) + ' q0,-18 6,-18 q5,4 -2,19 Z"/></g>' + ln('M' + P([x - 6, y - 14]) + ' q-2.4,-8 -.6,-11.4 M' + P([x + 6, y - 14]) + ' q.4,-8 2.4,-10.6', 1.9, '#F2C0CC') + '<path d="M' + P([x - 11, y + 3]) + ' q-1,-16 11,-16 q12,0 11,16 q-11,6 -22,0 Z" fill="#fff" stroke="#8F9CB4" stroke-width=".9"/><circle cx="' + n(x - 4) + '" cy="' + n(y - 4) + '" r="1.3" fill="#46557A"/><circle cx="' + n(x + 4) + '" cy="' + n(y - 4) + '" r="1.3" fill="#46557A"/><path d="M' + P([x - 1.6, y - 1.2]) + ' h3.2 l-1.6,1.8 Z" fill="#E9A9BA" stroke="#C98A9E" stroke-width=".5" stroke-linejoin="round"/>' + ln('M' + P([x, y + .6]) + ' q-1.4,1.8 -2.8,.6 M' + P([x, y + .6]) + ' q1.4,1.8 2.8,.6', .6, '#8F9CB4');
    } else s += prism(x, y - 5, hu + 3, hv + 3, 7, { top: '#C9B6E6', side: '#A48CC6' }, { shadow: false });
    g = o.label ? pan(-20, 8, 40, 16, '#FFFFFF', 2) + txt(0, 20.4, o.label, 13, { weight: 800, max: 36 }) : [[-13, 15, 1], [0, 20, 1.1], [13, 13.6, 1]].map(function (p) { var a = [], i, t, r; for (i = 0; i < 10; i++) { t = -1.571 + i * .6283; r = (i % 2 ? 2.4 : 5.2) * p[2]; a.push([p[0] + Math.cos(t) * r, p[1] + Math.sin(t) * r]); } return '<path d="' + poly(a, .9) + '" fill="' + K + '"' + PRO.line(K, .7) + '/>'; }).join('');
    return wrapG('ido-trickbox', s + onL(x, y, hv, g), o);
  }
  G.trickBox = function (x, y) { return { x: x, y: y, a: 34, t: 30, hu: 30, hv: 21 }; };
  // end TrickBox

  // begin SweepMan
  // SweepMan: a chimney sweep with a tall hat and a round brush. In this course: the processor, who goes from house to house.
  // o: shirt, skin, hair, face, highlight, enter, dim. (x, y) is the centre of the body, floor at y + 40. Outline G.sweepMan(x, y).
  function SweepMan(o) {
    o = o || {}; var i, t, d = '', T = '#8592AA', br;
    for (i = 0; i < 16; i++) { t = i * Math.PI / 8; d += 'M' + n(16.6 + Math.cos(t) * 5) + ',' + n(-102 + Math.sin(t) * 5) + ' L' + n(16.6 + Math.cos(t) * 14.6) + ',' + n(-102 + Math.sin(t) * 14.6) + ' '; }
    br = rod([[16.6, -4], [16.6, -100]], 2.8, '#CFA170') + ln(d, 3, '#6E7C98') + ln(d, 1.6, '#A9B4C6') + '<circle cx="16.6" cy="-102" r="5.4" fill="' + T + '"' + PRO.line(T, 1) + '/><circle cx="15.2" cy="-103.6" r="1.5" fill="#fff" fill-opacity=".55"/>';
    return wrapG('ido-sweepman', D.Person({ x: o.x, y: o.y, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#2B2523', face: o.face || 'right', hold: 'none', hat: 'top', scarf: true, pose: 'hold', thing: br, highlight: o.highlight }), o);
  }
  G.sweepMan = function (x, y) { return { x: x, y: y, a: 52, t: 23, parts: [{ hu: 10, hv: 10, t: 40 }] }; };
  // end SweepMan

  // begin RoofRow
  // RoofRow: a row of three small houses with a chimney each. In this course: the classes of a project, and the work that is done at each one.
  // o: clean (0 to 3: houses with a green tick, from the left), bad (1 to 3: this house has a red cross), soot (true: black chimneys), smoke (true: smoke goes up), highlight, enter, dim.
  // (x, y) is the top-face centre of the walls; floor at y + 30. Outline G.roofRow(x, y).
  function RoofRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, hu = 42, hv = 15, s = '', i, c, g = '', C = ['#F3E6CE', '#D5E3F0', '#F6DCCE'], R = '#8494B8', K = o.soot ? '#7D8AA3' : '#C08A70', DR = ['#A9785A', '#7C93B8', '#B0786A'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu, hu, -hv, hv, 0, .3) + PRO.box(x, F, -hu, hu, -hv, hv, 0, 30, { t: '#F3E6CE', l: '#F0DEC0', r: '#D3BF9C' }, { f: 0, R: 2.6 });
    for (i = 0; i < 3; i++) g += '<path d="M' + n(-hu + i * 28 + (i ? .4 : 2.4)) + ',0 h' + (i === 1 ? 27.2 : 25.2) + ' V29.6 h-' + (i === 1 ? 27.2 : 25.2) + ' Z" fill="' + C[i] + '"/>' + (i ? ln('M' + (-hu + i * 28) + ',2 V29.4', .9, '#B7A98F') : '') + pan(-hu + 4 + i * 28, 11.6, 9.4, 18, '#FBF7EF', 1.2) + PRO.door(-hu + 5.2 + i * 28, 13, 7, 29.6, DR[i], { k: 1.4 }) + '<circle cx="' + n(-hu + 10.6 + i * 28) + '" cy="22" r=".7" fill="#F1D9AD"/>' + PRO.glass2(-hu + 16 + i * 28, 12, 8.4, 9, '#FBE0A0', { bar: 0 });
    s += onL(x, y, hv, g);
    for (i = 0; i < 3; i++) { s += PRO.box(x, F, -32 + i * 28, -24 + i * 28, 2, 9, 36, 60, ton(K), { R: 1.4 }) + PRO.box(x, F, -33 + i * 28, -23 + i * 28, 1, 10, 57.6, 60.6, ton(PRO.mix(K, '#FFFFFF', .2)), { R: 1.6, f: .6 }); if (o.smoke) { c = Q(x, F, -28 + i * 28, 5.5, 62); s += smoke(c, 24, 3.2); } }
    s += PRO.roof(x, F, hu, hv, 30, 15, { top: PRO.mix(R, '#FFFFFF', .3), side: R }, '#D9C6A3', { e: 3.4, th: 3.2, rows: 4 });
    for (i = 0; i < 3; i++) { c = Q(x, y, -28 + i * 28, -hv / 2 - 1, 10); if (o.bad === i + 1) s += mark(c[0], c[1], 'bad'); else if (i < (o.clean || 0)) s += mark(c[0], c[1], 'ok'); }
    return wrapG('ido-roofrow', s, o);
  }
  G.roofRow = function (x, y) { return { x: x, y: y, a: 70, t: 30, hu: 45, hv: 18 }; };
  // end RoofRow

  // begin BorderBar
  // BorderBar: a small guard house with a red and white bar. In this course: the border between a Kotlin file and a Java file, or a check that lets a thing go on.
  // o: open (true: the bar is up), sign (a text of 6 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the guard house; floor at y + 44. Outline G.borderBar(x, y).
  function BorderBar(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '', b = Q(x, F, 20, -16), e, a, W = { t: '#F8EDC4', l: '#EBD58E', r: '#CBB470' }, i, l, dx, dy, q, V = '#D2665A';
    if (o.highlight) s += ring(x, y + 44, 28, 26);
    s += PRO.shade(x, F, -19, 19, -14, 14, 0, .3) + PRO.box(x, F, -20, 20, -15, 15, 0, 2.4, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 5, f: .5 }) + PRO.box(x, F, -19, 19, -14, 14, 2, 44, W, { f: 0 }) + PRO.box(x, F, -22, 22, -17, 17, 43.4, 49, { t: '#8494B8', l: '#74829C', r: '#5F6E8A' }, { R: 5, f: 1.4 });
    s += onL(x, y, 14, PRO.glass2(-13, 9, 26, 15, '#C3D9EC')) + onR(x, y, 19, pan(-7.4, 9, 14.8, 32, '#F6EFDC', 1.4) + PRO.door(-6, 10.4, 12, 41.4, '#A9835A', { k: 1.6 }) + '<circle cx="3.4" cy="26" r=".9" fill="#F1D9AD"/>');
    if (o.sign) s += sign(x, F, -21, 21, -14, 46, 62, o.sign, null, 13);
    e = o.open ? [b[0] + 13, b[1] - 66] : [b[0] - 50, b[1] - 39]; a = [b[0], b[1] - 14];
    l = Math.hypot(e[0] - a[0], e[1] - a[1]); dx = (e[0] - a[0]) / l; dy = (e[1] - a[1]) / l; q = function (k) { return [a[0] + dx * k, a[1] + dy * k]; };
    s += PRO.stroke('M' + P(a) + ' L' + P(e), '#8F9CB4', 6.4) + PRO.stroke('M' + P(a) + ' L' + P(e), '#FFFFFF', 4.8);
    for (i = 9; i < l - 3; i += 17) s += '<path d="M' + P(q(i)) + ' L' + P(q(Math.min(i + 8.5, l))) + '" stroke="' + V + '" stroke-width="4.8"/>';
    s += PRO.stroke('M' + P(q(6)) + ' L' + P(q(l)), '#FFFFFF', 1, .5) + prism(b[0], b[1] - 18, 4, 4, 18, { top: '#C9D1DF', side: '#98A4B9' }) + bulb(a[0], a[1] + 1, 2, false, '#F3CF6B');
    return wrapG('ido-borderbar', s, o);
  }
  G.borderBar = function (x, y) { return { x: x, y: y, a: 40, t: 44, hu: 24, hv: 24 }; };
  // end BorderBar

  // begin TeaTins
  // TeaTins: two large tins with tea and a label on each one. In this course: generated files, or the values that go into them.
  // o: labels (two texts of 6 characters at most; an empty text is a tin with no label), bad (1 | 2: this label has a red cross), highlight, enter, dim.
  // (x, y) is the top of the board between the tins; floor at y + 34. Outline G.teaTins(x, y).
  function TeaTins(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', L = o.labels || ['', ''], C = ['#7FB591', '#D2946C'];
    if (o.highlight) s += ring(x, y + 34, 42, 21);
    s += prism(x, y + 28, 35, 14, 6, WOOD);
    [-19, 19].forEach(function (u, i) {
      var c = Q(x, y + 28, u, 0), k = C[i], m = { t: PRO.mix(k, '#FFFFFF', .45), l: k, r: PRO.mix(k, '#2B3A5C', .24) }, X = c[0], Y = c[1] - 28;
      s += PRO.shade(X, c[1], -12, 12, -12, 12, 0, .2) + PRO.cyl(X, c[1], 0, 0, 12.6, 0, 38, m) + ln('M' + P([X - 17.6, Y - 6]) + ' a17.8,8.9 0 0 0 35.2,0 M' + P([X - 17.6, Y + 24]) + ' a17.8,8.9 0 0 0 35.2,0', 1, m.t, .8) + PRO.cyl(X, c[1], 0, 0, 9.2, 38, 42, m) + '<ellipse cx="' + n(X) + '" cy="' + n(Y - 14) + '" rx="8" ry="4" fill="none" stroke="' + PRO.tone(k) + '" stroke-opacity=".5" stroke-width=".8"/>';
      if (L[i]) s += pan(X - 17, Y + 5, 34, 17, '#FFFFFF', 2) + txt(X, Y + 17.8, L[i], 12.8, { weight: 800, max: 31 });
      else s += '<path d="M' + P([X - 3.4, Y + 21]) + ' q-7,-9 3.4,-16 q10.4,7 3.4,16 q-3.4,2.6 -6.8,0 Z" fill="' + m.t + '" fill-opacity=".9"/>' + ln('M' + P([X, Y + 23]) + ' v-13', 1, PRO.tone(k), .7);
      if (o.bad === i + 1) s += mark(X + 14, Y + 25, 'bad', 7.4);
    });
    return wrapG('ido-teatins', s, o);
  }
  G.teaTins = function (x, y) { return { x: x, y: y, a: 36, t: 34, hu: 36, hv: 15 }; };
  // end TeaTins

  // begin LabelMachine
  // LabelMachine: a small machine with a roll of paper; a printed label comes out at the front. In this course: a library that writes correct code from a description.
  // o: label (the text on the label, 7 characters at most; none: no label comes out), off (true: no light), highlight, enter, dim.
  // (x, y) is the top-face centre of the machine; floor at y + 34. Outline G.labelMachine(x, y).
  function LabelMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', c = Q(x, y, -4, 4), q = Q(x, y, 21, 4), K = '#76B4BC', M = { t: '#8D99AF', l: '#74829C', r: '#56637F' }, a = [c[0], c[1] - 12];
    if (o.highlight) s += ring(x, y + 34, 39, 28);
    s += prism(x, y, 30, 18, 34, { top: '#B4DFE3', side: K }) + slit(x, F, 30, 18, 7, K) + PRO.shade(c[0], c[1], -13, 13, -5, 5, 0, .2) + PRO.box(x, y, -18, 10, -.6, 8.6, 0, 3, M, { R: 1.8, f: .5 });
    // the roll of paper: its back, its width, its face
    s += '<g transform="matrix(1 .5 0 1 ' + P([a[0] + 4, a[1] - 2]) + ')"><circle r="11.6" fill="#D3DAE5" stroke="#8F9CB4" stroke-width="1"/></g><g transform="matrix(1 .5 0 1 ' + P([a[0] - 4, a[1] + 2]) + ')"><path d="M8.2,-8.2 L16.2,-16.2 M-8.2,8.2 L-.2,.2" stroke="#D3DAE5" stroke-width="0"/><circle r="11.6" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="1"/><circle r="8.4" fill="none" stroke="#DDE3EC" stroke-width=".8"/><circle r="4" fill="#D9BE96"' + PRO.line('#D9BE96', .9) + '/><circle r="2" fill="#A48A66"/></g>';
    s += PRO.cyl(q[0], q[1], 0, 0, 4.6, 0, 1.6, { t: '#EDF0F5', l: '#C9D1DF', r: '#8D99AF' }) + PRO.cyl(q[0], q[1], 0, 0, 3.4, 1.6, 4.6, o.off ? { t: '#C3CBD8', l: '#A9B4C6', r: '#8592AA' } : { t: '#A9DDB4', l: '#79B889', r: '#5B9A6C' });
    s += onL(x, y, 18, '<rect x="-22" y="7" width="44" height="5.4" rx="2.7" fill="#4F7F88"/><path d="M-20.4,8 h40.8" stroke="#3E666E" stroke-width="1.2" stroke-linecap="round"/>' + (o.label ? pan(-20.6, 9.8, 41.2, 17.6, '#FFFFFF', 2) + txt(0, 23, o.label, 13, { weight: 800, max: 37 }) : ln('M-20,19 h12', 2, '#D3EDF0', .9)));
    return wrapG('ido-labelmachine', s, o);
  }
  G.labelMachine = function (x, y) { return { x: x, y: y, a: 34, t: 34, hu: 33, hv: 21 }; };
  // end LabelMachine

  // begin FlatBlock
  // FlatBlock: a block of flats with four floors; a mark at each floor says how the check went. In this course: the classes of one build.
  // o: marks (a list from the ground up: 'ok' | 'bad' | 'warn' | 'wait' | ''), smoke (true: smoke at the top floor), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 92. Outline G.flatBlock(x, y).
  function FlatBlock(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 92, hu = 30, hv = 17, s = '', g = '', M = o.marks || [], i, Y, m, W = '#E3C8B2', R = PRO.rad(-hu, hu, -hv, hv), r = '';
    if (o.highlight) s += ring(x, y + 92, hu + 9, hv + 9);
    s += PRO.box(x, F, -hu - 1.2, hu + 1.2, -hv - 1.2, hv + 1.2, 0, 2.6, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: R + 1, f: .6 }) + PRO.shade(x, F, -hu, hu, -hv, hv, 0, .28) + PRO.box(x, F, -hu, hu, -hv, hv, 2, 90, { t: '#F0E4D4', l: W, r: '#C2A48E' }, { f: 0 });
    for (i = 0; i < 4; i++) {
      Y = 70 - i * 21.4; m = M[i]; if (i) s += PRO.groove(x, F, -hu, hu, -hv, hv, R, 2 + i * 21.8, '#A98B76');
      [-23.4, -8.4].forEach(function (a) { g += PRO.glass2(a, Y, 11, 13, m === 'bad' ? '#EBA790' : '#FBE0A0'); }); r += PRO.glass2(-10.6, Y, 8.6, 13, m === 'bad' ? '#D99A86' : '#EFD28E', { bar: 0 }) + PRO.glass2(2, Y, 8.6, 13, m === 'bad' ? '#D99A86' : '#EFD28E', { bar: 0 });
      if (m) g += mark(15.4, Y + 7, m, 7.6); else g += i ? PRO.glass2(9, Y, 11, 13, '#BCCDE0') : PRO.door(9, Y - 1, 11, 90, '#A9785A', { k: 2 }) + '<circle cx="17.6" cy="80" r=".8" fill="#F1D9AD"/>';
    }
    s += onL(x, y, hv, g) + onR(x, y, hu, r) + PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 1.4, hv + 1.4, 88.4, 92, { t: '#F6EEE2', l: '#D3B49C', r: '#B0917A' }, { R: R + 1, f: .8 }) + PRO.well(x, y, -hu + 1.6, hu - 1.6, -hv + 1.6, hv - 1.6, 0, 2.4, 5, '#C2A48E', '#EFE8DD');
    if (o.smoke) s += smoke(Q(x, y, -10, -8, 0), 32, 5);
    return wrapG('ido-flatblock', s, o);
  }
  G.flatBlock = function (x, y) { return { x: x, y: y, a: 32, t: 92, hu: 33, hv: 20 }; };
  // end FlatBlock

  // begin HorseStall
  // HorseStall: a stable with two doors, a horse behind each one, and a name plate over each door. In this course: classes that wait for their files.
  // o: names (two texts of 5 characters at most), horses (0 to 2, default 2), foal (true: the second horse is small), marks (two of 'ok' | 'bad' | 'wait' | ''), highlight, enter, dim.
  // (x, y) is the top-face centre of the stable; floor at y + 56. Outline G.horseStall(x, y).
  function HorseStall(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 56, hu = 39, hv = 15, s = '', g = '', N = o.names || ['', ''], H = o.horses == null ? 2 : o.horses, K = o.marks || [], W = '#D3A67E', V = '#C98074', i, l = [];
    if (o.highlight) s += ring(x, y + 56, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, 56, { top: W, side: W });
    for (i = 0; i < 4; i++) l.push([hu, -7.6 + i * 5.4, 2, hu, -7.6 + i * 5.4, 53]); s += ln(PRO.seg(x, F, l), .8, PRO.tone(W), .4);
    s += PRO.box(x, F, -hu - 3, hu + 3, -hv - 3, hv + 3, 54, 60, { t: '#E3A79C', l: V, r: '#A9655A' }, { R: 5.4, f: 1.6 }) + ln(PRO.seg(x, F, [-24, -8, 8, 24].map(function (u) { return [u, -hv, 60, u, hv, 60]; })), 1, '#B5736A', .45);
    [-17, 17].forEach(function (a, i) {
      var f = i === 1 && o.foal, k = f ? .74 : .94, c = f ? '#DDB286' : '#B07F56', t = PRO.tone(c);
      g += pan(a - 14.6, 21, 29.2, 35, '#EAD3B4', 1.8) + '<path d="M' + (a - 12.4) + ',56 V24.4 q0,-1.4 1.4,-1.4 h22 q1.4,0 1.4,1.4 V56 Z" fill="#84695A"/><path d="M' + (a - 12.4) + ',56 V24.4 q0,-1.4 1.4,-1.4 h2.4 V52 Z" fill="#715849"/>';
      if (i < H) g += '<g transform="translate(' + (a + 1) + ' ' + (f ? 40 : 36) + ') scale(' + k + ')"><path d="M-4.6,-10 q4.6,-6.6 9.2,0 l3,14 h-15.2 Z" fill="#8B6243"/><path d="M-7.6,-8 q-1.8,-5.6 .4,-8.4 q3.2,1.6 4,6 h6.4 q.8,-4.4 4,-6 q2.2,2.8 .4,8.4 q1.2,6.4 -1.4,11.6 q-1.2,5.4 -2.2,7 q-1.4,2.4 -4,2.4 q-2.6,0 -4,-2.4 q-1,-1.6 -2.2,-7 q-2.6,-5.2 -1.4,-11.6 Z" fill="' + c + '" stroke="' + t + '" stroke-width=".9" stroke-linejoin="round"/><path d="M-1.8,-8 q1.8,-1.8 3.6,0 l.6,12 q-2.4,3 -4.8,0 Z" fill="#FBF0E0"/><path d="M-3.4,-11.4 q3.4,-4 6.8,0 q-1,4 -3.4,5.4 q-2.4,-1.4 -3.4,-5.4 Z" fill="#7A5539"/><circle cx="-4.6" cy="-2.6" r="1.2" fill="#46382F"/><circle cx="4.6" cy="-2.6" r="1.2" fill="#46382F"/><circle cx="-1.8" cy="9.4" r=".7" fill="#6B4A38"/><circle cx="1.8" cy="9.4" r=".7" fill="#6B4A38"/></g>';
      g += pan(a - 13, 44, 26, 12, '#C2905F', 1.4) + ln('M' + (a - 11) + ',46 L' + (a + 11) + ',54 M' + (a - 11) + ',54 L' + (a + 11) + ',46', 1.6, '#DDB286') + pan(a - 14, 42.6, 28, 2.6, '#DDB286', 1.2);
      if (N[i]) g += pan(a - 16, 4.6, 32, 15, '#FFFFFF', 2) + txt(a, 16.2, N[i], 12.8, { weight: 800, max: 29 });
      if (K[i]) g += mark(a + 11, 26, K[i], 6.6);
    });
    return wrapG('ido-horsestall', s + onL(x, y, hv, g), o);
  }
  G.horseStall = function (x, y) { return { x: x, y: y, a: 34, t: 56, hu: 42, hv: 18 }; };
  // end HorseStall

  // begin CanalBoats
  // CanalBoats: a piece of a canal with house boats. In this course: the source files of a project; a boat with light is one that the program reads again.
  // o: boats (0 to 4), lit (a list of the boats with light, from 1), fresh (true: the last boat is new and yellow), highlight, enter, dim.
  // (x, y) is the centre of the water; the floor is y + 6. Outline G.canalBoats(x, y).
  function CanalBoats(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 6, s = '', N = o.boats == null ? 3 : o.boats, L = o.lit || [], C = ['#D2766B', '#7C9FCB', '#8DBB7E', '#A48CC6'], A = [[-20, 9], [17, 9], [-17, -10], [20, -10]], H = { t: '#E9DCC6', m: '#B98F63', d: '#977049' };
    if (o.highlight) s += ring(x, y + 6, 48, 28);
    s += prism(x, y, 42, 22, 6, { top: '#B4DDEA', side: '#8CBFD1' });
    [[-34, 2], [2, 1], [24, 17], [-2, -17]].forEach(function (p) { s += ln('M' + P(Q(x, y, p[0], p[1])) + ' q3.4,-2.4 6.8,0 t6.8,0', 1.2, '#FFFFFF', .9); });
    [0, 1, 2, 3].slice(0, N).sort(function (a, b) { return (A[b][1] - A[a][1]) || a - b; }).forEach(function (i) {
      var q = Q(x, y, A[i][0], A[i][1]), c = o.fresh && i === N - 1 ? '#EFD07A' : C[i], on = L.indexOf(i + 1) >= 0, w = on ? '#FFE9A0' : '#C3D6E8';
      s += PRO.shade(q[0], q[1], -13, 15, -6, 6, 0, .16) + PRO.run(q[0], q[1], 'v', [[-13.4, 0, .6], [12.6, 0, 1], [17.4, 7, 1.4], [-15, 7, 1.4]], -6.4, 6.4, H, 1.4);
      s += PRO.box(q[0], q[1], -12, 8, -4.8, 4.8, 6.6, 16.6, ton(c), { R: 1.8, f: .4 }) + PRO.box(q[0], q[1], -13.2, 9.2, -5.8, 5.8, 16.4, 18.6, { t: '#FBFAF7', l: '#E4E0D8', r: '#C3BEB4' }, { R: 2.2, f: .7 });
      s += onL(q[0], q[1] - 16.4, 4.8, [-10, -3.4, 3.2].map(function (a) { return pan(a, 2.6, 4, 4.4, w, 1); }).join(''));
      if (on) s += rod([Q(q[0], q[1], -2, 0, 19), Q(q[0], q[1], -2, 0, 26)], 1.2, '#A9B2C4') + bulb(Q(q[0], q[1], -2, 0)[0], Q(q[0], q[1], -2, 0, 29)[1], 3.6, true);
    });
    return wrapG('ido-canalboats', s, o);
  }
  G.canalBoats = function (x, y) { return { x: x, y: y, a: 34, t: 6, hu: 44, hv: 24 }; };
  // end CanalBoats

  // begin TestUmbrella
  // TestUmbrella: an open umbrella on a test stand. In this course: the generated code under test, or the golden copy.
  // o: gold (true: the golden copy), hole (true: a hole in the cloth), rain (true: water falls on it), color, label (on the stand, 6 characters at most), highlight, enter, dim.
  // (x, y) is the centre of the open cloth; floor at y + 62. Outline G.testUmbrella(x, y).
  function TestUmbrella(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = o.gold ? '#F3CF6B' : (o.color || '#6E9AD0'), i, g = PRO.across([[0, PRO.mix(c, '#FFFFFF', .2)], [.35, PRO.mix(c, '#FFFFFF', .3)], [.65, c], [1, PRO.mix(c, '#2B3A5C', .18)]]), W = 'M' + P([x - 38, y + 8]) + ' Q' + P([x - 32, y - 20]) + ' ' + P([x, y - 24]) + ' Q' + P([x + 32, y - 20]) + ' ' + P([x + 38, y + 8]) + ' q-9,-7 -19,0 q-9,-7 -19,1 q-10,-8 -19,-1 q-10,-7 -19,0 Z';
    if (o.highlight) s += ring(x, y + 62, 28, 22);
    s += prism(x, y + 46, 21, 14, 16, WOOD) + PRO.cyl(x, y + 46, 0, 0, 3.6, 0, 3, { t: '#EDF0F5', l: '#C9D1DF', r: '#8D99AF' });
    if (o.label) s += onL(x, y + 46, 14, pan(-15.4, 1.8, 30.8, 12.8, '#fff') + txt(0, 12.4, o.label, 12.6, { weight: 800, max: 28 }));
    s += '<path d="' + W + '" transform="translate(0 2.6)" fill="' + PRO.mix(c, '#2B3A5C', .34) + '"/>' + rod([[x, y - 20], [x, y + 44]], 2.2, '#CFA170');
    s += '<defs>' + g.d + '</defs><path d="' + W + '" fill="url(#' + g.id + ')"' + PRO.line(c, 1) + ' stroke-linejoin="round"/>' + ln('M' + P([x, y - 24]) + ' Q' + P([x - 18, y - 14]) + ' ' + P([x - 19, y + 7.4]) + ' M' + P([x, y - 24]) + ' Q' + P([x + 18, y - 14]) + ' ' + P([x + 19, y + 7.4]) + ' M' + P([x, y - 24]) + ' V' + n(y + 8), .9, PRO.tone(c), .7) + ln('M' + P([x - 29, y - 6]) + ' Q' + P([x - 21, y - 17]) + ' ' + P([x - 11, y - 20]), 1.6, '#FFFFFF', .5) + rod([[x, y - 24], [x, y - 29]], 1.5, '#A9B2C4');
    if (o.hole) s += '<path d="' + poly([[5, -10], [10, -14], [14, -11], [19, -12], [18, -6], [21, -1], [14, 0], [9, 2], [7, -4]].map(function (q) { return [x + q[0], y + q[1]]; }), 1.2) + '" fill="' + PRO.mix(c, '#2B3A5C', .62) + '" stroke="' + PRO.mix(c, '#FFFFFF', .5) + '" stroke-width=".9"/>';
    if (o.rain) for (i = 0; i < 7; i++) s += ln('M' + P([x - 34 + i * 11.4, y - 46 + (i % 3) * 7]) + ' l-3,9', 1.9, '#86B4DA');
    if (o.rain && o.hole) s += ln('M' + P([x + 11, y + 16]) + ' l-1,7 M' + P([x + 14, y + 28]) + ' l-1,7', 1.9, '#86B4DA');
    return wrapG('ido-testumbrella', s, o);
  }
  G.testUmbrella = function (x, y) { return { x: x, y: y, a: 48, t: 62, hu: 22, hv: 15 }; };
  // end TestUmbrella

  // begin NewHouse
  // NewHouse: a house that people build: walls, then a roof; a new window, or a small room next to it. In this course: your class, and what a tool can change in it.
  // o: roof (true), window (true: a large new window in the wall), shed (true: a small wooden room at its side), smoke (true: the chimney works), highlight, enter, dim.
  // (x, y) is the top-face centre of the walls; floor at y + 34. Outline G.newHouse(x, y).
  function NewHouse(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 20, h = 34, F = y + h, s = '', W = { top: '#EBCBB9', side: '#D09A82' }, c, q, T = '#E3C195', V = '#86AC90';
    if (o.highlight) s += ring(x, y + h, hu + 12, hv + 12);
    s += prism(x, y, hu, hv, h, W) + bricks(x, F, hu, hv, 0, 33, 6.8, W.side);
    s += onL(x, y, hv, pan(.6, 9, 12.8, 25, '#F3EADB', 1.2) + PRO.door(2, 10.6, 10, 33.6, '#A9785A', { k: 1.6 }) + '<circle cx="10" cy="23" r=".9" fill="#F1D9AD"/>' + (o.window ? PRO.glass2(-20, 8, 16.6, 16, '#C3DDEE') : ''));
    if (!o.roof) {
      s += hole(x, y, hu - 4.4, hv - 4.4, 9, W.side);
      [-19, 0, 19].forEach(function (u, i) { var a = Q(x, y, u, -hv + 2), b = Q(x, y, u, hv - 2), t = Q(x, y, u, 0, 21); if (i) s += rod([Q(x, y, u - 19, 0, 21), t], 2.4, T); s += rod([b, t], 2.4, PRO.mix(T, '#2B3A5C', .1)) + rod([a, t], 2.6, T) + ln([Q(x, y, u, -hv * .42, 11.4), Q(x, y, u, hv * .42, 11.4)], 1.6, PRO.mix(T, '#6B5A48', .4)); });
    } else {
      s += PRO.box(x, F, -17, -8, 2, 10, 42, 70, ton('#C08A70'), { R: 1.4 }) + PRO.box(x, F, -18, -7, 1, 11, 67.4, 70.6, ton('#CF9E86'), { R: 1.6, f: .6 }); if (o.smoke) { c = Q(x, F, -12.5, 6, 72); s += smoke(c, 28); }
      s += PRO.roof(x, F, hu, hv, 34, 21, { top: PRO.mix(V, '#FFFFFF', .3), side: V }, '#B98068', { e: 5 });
    }
    if (o.shed) { q = Q(x, y + 34, hu + 11, -hv - 2); s += prism(q[0], q[1] - 20, 13, 10, 20, WOOD) + ln(PRO.seg(q[0], q[1], [[-9, -10, 1, -9, -10, 18], [8.4, -10, 1, 8.4, -10, 18], [13, -4, 1, 13, -4, 18], [13, 3, 1, 13, 3, 18]]), .8, PRO.tone(WOOD.side), .45) + PRO.box(q[0], q[1], -15, 15, -12, 12, 19.6, 24, { t: '#B4CDE8', l: '#8FB1D6', r: '#6E92BA' }, { R: 3, f: 1 }) + onL(q[0], q[1] - 20, 10, PRO.door(-5.4, 5, 10.6, 19.6, '#A9785A', { k: 1.4 })); }
    return wrapG('ido-newhouse', s, o);
  }
  G.newHouse = function (x, y) { return { x: x, y: y, a: 60, t: 34, hu: 32, hv: 25 }; };
  // end NewHouse

  var JVM_CATALOG = [
    { name: 'SongStand', geo: 'songStand', what: 'a singer behind a music stand with an open folder: a caller, with the code that it runs' },
    { name: 'MasterBook', geo: 'masterBook', what: 'one large open book on a table: the one body of a function that all the callers use' },
    { name: 'PipeOrgan', geo: 'pipeOrgan', what: 'an organ with its pipes and its player: the helper that does the real work, behind a small door' },
    { name: 'CheeseTable', geo: 'cheeseTable', what: 'a person behind a table with a cheese and a scale: the JVM, which sees only a number' },
    { name: 'CheeseShelf', geo: 'cheeseShelf', what: 'two boards with places for cheeses, loose or each in a box: the place where a value goes, plain or as an object' },
    { name: 'NameBook', geo: 'nameBook', what: 'a small book on a high stand, with one name in it: a final field that keeps one reference' },
    { name: 'RoomKeeper', geo: 'roomKeeper', what: 'a servant with a lantern at a small desk with a book: a delegate, the object that keeps the value of one property' },
    { name: 'ClipForm', geo: 'clipForm', what: 'a large form on a clipboard, with the sheet of one section on top of the main sheet: a builder, and the builder around it' },
    { name: 'WeddingTable', geo: 'weddingTable', what: 'a long table with a white cloth, plates and a cake: the result that the user gets' },
    { name: 'Balloon', geo: 'balloon', what: 'a hot-air balloon with its basket: the code that trusts a check' },
    { name: 'GasBottle', geo: 'gasBottle', what: 'a gas bottle with a gauge and a place for a stamp: a value that can be null, and the contract of its check' },
    { name: 'LogBook', geo: 'logBook', what: 'a thick book with a cover and a ribbon, on a low table: a context value, such as a logbook, that goes from function to function' },
    { name: 'Suitcase', geo: 'suitcase', what: 'a suitcase with a paper note: a class file, and the note is its annotation' },
    { name: 'CaseMachine', geo: 'caseMachine', what: 'a machine like a small gate over a belt, with a lamp and a sign: a plugin that the compiler loads, or a program of the build' },,
    { name: 'OldCastle', geo: 'oldCastle', what: 'a small castle with two towers and a gate: the place of a story, or the object that the code builds' },
    { name: 'HeadCook', geo: 'headCook', what: 'the cook of the object Chef, with room for a name over the tall hat: the object behind an interface' },
    { name: 'Hotel', geo: 'hotel', what: 'the house of the object House, with a sign on its roof: the user who waits for the result' },
    { name: 'WorkTable', geo: 'workTable', what: 'a person behind a table with one thing on it and a label on the front: a function at its work, with the value that it has in its hands' },
    { name: 'NoteCard', geo: 'noteCard', what: 'a large card on a stand, with a title and some lines: the arguments, a recipe, a label or a report that somebody reads' },
    { name: 'DayLeaf', geo: 'dayLeaf', what: 'a calendar on a low stand, with one day on its page: a hidden input, the date that a function reads with no parameter' },
    { name: 'IceCounter', geo: 'iceCounter', what: 'the counter of an ice cream parlour with tubs of ice cream, an awning and a person: the shell of a program, which meets the world' },
    { name: 'RollerCoaster', geo: 'rollerCoaster', what: 'a small roller coaster with a hill, a loop and a car: the thing that a program protects with its checks' },
    { name: 'CardRing', geo: 'cardRing', what: 'a ring with cards on a stand, each card with one rule: a list of function values' },
    { name: 'Telescope', geo: 'telescope', what: 'a large telescope on a round base: a slow call that can fail, such as a web site' },
    { name: 'StoneRow', geo: 'stoneRow', what: 'a long tray with stones from a river, gold or grey: the elements of a list' },
    { name: 'TallClock', geo: 'tallClock', what: 'a tall wooden clock with a pendulum: the object that a chain of calls works on' },
    { name: 'GlassOven', geo: 'glassOven', what: 'an oven for glass with a fire in its mouth and a chimney: one step of a chain that can go wrong' },
    { name: 'GlassVase', geo: 'glassVase', what: 'a glass vase on a small table: the good result at the end of a chain, or the error in its place' },
    { name: 'Fridge', geo: 'fridge', what: 'a tall fridge with two doors: the world outside, or a real service that a test does not use' },
    { name: 'FoundShelf', geo: 'foundShelf', what: 'a tall shelf with lost things, in front of the wall of an office: a source with many elements' },
    { name: 'TrickBox', geo: 'trickBox', what: 'a purple box with stars and a lid: a class that another program must describe' },
    { name: 'SweepMan', geo: 'sweepMan', what: 'a chimney sweep with a tall hat and a round brush: the processor, who goes from house to house' },
    { name: 'RoofRow', geo: 'roofRow', what: 'a row of three small houses with a chimney each: the classes of a project, and the work that is done at each one' },
    { name: 'BorderBar', geo: 'borderBar', what: 'a small guard house with a red and white bar: the border between a Kotlin file and a Java file, or a check that lets a thing go on' },
    { name: 'TeaTins', geo: 'teaTins', what: 'two large tins with tea and a label on each one: generated files, or the values that go into them' },
    { name: 'LabelMachine', geo: 'labelMachine', what: 'a small machine with a roll of paper; a printed label comes out at the front: a library that writes correct code from a description' },
    { name: 'FlatBlock', geo: 'flatBlock', what: 'a block of flats with four floors; a mark at each floor says how the check went: the classes of one build' },
    { name: 'HorseStall', geo: 'horseStall', what: 'a stable with two doors, a horse behind each one, and a name plate over each door: classes that wait for their files' },
    { name: 'CanalBoats', geo: 'canalBoats', what: 'a piece of a canal with house boats: the source files of a project; a boat with light is one that the program reads again' },
    { name: 'TestUmbrella', geo: 'testUmbrella', what: 'an open umbrella on a test stand: the generated code under test, or the golden copy' },
    { name: 'NewHouse', geo: 'newHouse', what: 'a house that people build: walls, then a roof; a new window, or a small room next to it: your class, and what a tool can change in it' }
  ];
  Object.assign(D, {SongStand: SongStand, MasterBook: MasterBook, PipeOrgan: PipeOrgan, CheeseTable: CheeseTable, CheeseShelf: CheeseShelf, NameBook: NameBook, RoomKeeper: RoomKeeper, ClipForm: ClipForm, WeddingTable: WeddingTable, Balloon: Balloon, GasBottle: GasBottle, LogBook: LogBook, Suitcase: Suitcase, CaseMachine: CaseMachine, OldCastle: OldCastle, HeadCook: HeadCook, Hotel: Hotel, WorkTable: WorkTable, NoteCard: NoteCard, DayLeaf: DayLeaf, IceCounter: IceCounter, RollerCoaster: RollerCoaster, CardRing: CardRing, Telescope: Telescope, StoneRow: StoneRow, TallClock: TallClock, GlassOven: GlassOven, GlassVase: GlassVase, Fridge: Fridge, FoundShelf: FoundShelf, TrickBox: TrickBox, SweepMan: SweepMan, RoofRow: RoofRow, BorderBar: BorderBar, TeaTins: TeaTins, LabelMachine: LabelMachine, FlatBlock: FlatBlock, HorseStall: HorseStall, CanalBoats: CanalBoats, TestUmbrella: TestUmbrella, NewHouse: NewHouse });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
