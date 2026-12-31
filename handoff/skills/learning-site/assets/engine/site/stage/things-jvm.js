/* iso-objects 566da8722b6f: a copy from the store (iso.py pull). Change it in the store, not here. */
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
  // ---- shared parts of this file ----
  var mix = PRO.mix, U1 = PRO.onU, V1 = PRO.onV;
  var LN = function (c, w) { return ' stroke="' + PRO.tone(c) + '" stroke-width="' + (w || .8) + '" stroke-linejoin="round"'; };
  // the soft shadow of a round thing on the ground: a wide one and a small dark one
  function gs(cx, cy, rx, ry) { var e = function (k, dx, dy, op, f) { return '<ellipse class="iso-shadow" cx="' + n(cx + dx) + '" cy="' + n(cy + dy) + '" rx="' + n(rx * k) + '" ry="' + n(ry * k) + '" fill="' + SHADOW + '" fill-opacity="' + op + '" filter="url(#' + f + ')"/>'; }; return e(1.02, 2.4, 2, .1, 'soft2') + e(.9, 1, .8, .17, 'soft2'); }
  function el(cx, cy, rx, ry, f, w) { return '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + n(rx) + '" ry="' + n(ry) + '" fill="' + f + '"' + (w === 0 ? '' : LN(f, w)) + '/>'; }
  // a closed shape with light on its left side and shade on its right side
  function vol(d, c, w, k) { var g = PRO.across([[0, mix(c, '#2B3A5C', .06)], [.3, mix(c, '#FFFFFF', .28)], [.6, c], [1, mix(c, '#2B3A5C', k || .2)]]); return '<defs>' + g.d + '</defs><path d="' + d + '" fill="url(#' + g.id + ')"' + LN(c, w || .9) + '/>'; }
  // a round bar along a path: a line in its own tone, the body, a thin light
  function pipe(d, c, w) { var p = function (col, q, op, m) { return '<path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + n(q) + '" stroke-linecap="round" stroke-linejoin="round"' + (op ? ' stroke-opacity="' + op + '" transform="translate(' + m + ')"' : '') + '/>'; }; return p(PRO.tone(c), w + 1.3) + p(c, w) + (w > 1.8 ? p('#FFFFFF', w * .28, .5, n(-w * .2) + ' ' + n(-w * .16)) : ''); }
  var seg = function (a, b) { return 'M' + P(a) + ' L' + P(b); }, p1 = function (p) { return Math.round(p[0] * 10) / 10 + ',' + Math.round(p[1] * 10) / 10; };
  // the head and the shoulders of a small person who sits in a car or a boat; (x, y) = the middle of the line where the body goes behind the edge
  function bust(x, y, k, p) {
    var sk = { light: ['#E6BD9E', '#CDA083'], mid: ['#C99B7C', '#B08262'], deep: ['#A3775A', '#8C6248'] }[p.skin || 'mid'], c = p.shirt || '#7E9CC6', h = p.hair || '#3A2F2B';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (p.left ? -k : k) + ' ' + k + ') translate(-1 49)">' + vol('M-7.8,-49 V-55 Q-8.2,-58.6 -6.9,-60.3 Q-4.8,-61.6 -2.6,-63 H4.8 Q6.4,-61.8 8.1,-60.5 Q8.8,-57.4 8.4,-49 Z', c, .9) +
      '<path d="M-1.3,-69 h5 v5.8 q-2.5,2.8 -5.2,.2 Z" fill="' + sk[1] + '"/><path d="M-3.2,-74 Q-3.2,-79.2 1.8,-79.2 Q6.7,-79 6.8,-74.2 L7.5,-72 Q7.7,-71.3 6.9,-71.1 L6.7,-69.2 Q6.2,-65.7 3.1,-65.7 Q-.6,-65.8 -2.2,-69.6 Z" fill="' + sk[0] + '"/><path d="M-3.6,-69.4 Q-6.3,-80 1.4,-80.5 Q8.7,-80.4 7.3,-74.5 Q5.4,-76.9 1.8,-76.4 Q-.2,-76 -.6,-73.2 Q-1.4,-73.8 -2.3,-73.2 Q-3,-72.4 -2.5,-70 Q-3,-68.9 -3.6,-69.4 Z" fill="' + h + '"/></g>';
  }
  // a shape with round corners that is drawn on one side and pulled along an axis, as PRO.run, with fewer pieces: cars, cabs, hoods. pts: [a, z, radius]
  function sweep(x, F, ax, pts, a0, a1, c) {
    var o = [], m = pts.length, near = ax === 'u' ? a1 : a0, far = ax === 'u' ? a0 : a1, area = 0, at = function (p, k) { return ax === 'u' ? Q(x, F, k, p[0], p[1]) : Q(x, F, p[0], k, p[1]); }, line = function (l) { return 'M' + l.map(p1).join(' L') + ' Z'; }, list = [], face = ax === 'u' ? c.m : c.d;
    pts.forEach(function (q, i) { var p = pts[(i + m - 1) % m], w = pts[(i + 1) % m], l1 = Math.hypot(p[0] - q[0], p[1] - q[1]), l2 = Math.hypot(w[0] - q[0], w[1] - q[1]), k = Math.min(q[2] === undefined ? 2 : q[2], l1 * .48, l2 * .48); [0, .3, .7, 1].forEach(function (e) { o.push([0, 1].map(function (j) { return (1 - e) * (1 - e) * (q[j] + (p[j] - q[j]) * k / l1) + 2 * e * (1 - e) * q[j] + e * e * (q[j] + (w[j] - q[j]) * k / l2); })); }); });
    o.forEach(function (p, i) { var q = o[(i + 1) % o.length]; area += p[0] * q[1] - q[0] * p[1]; });
    o.forEach(function (p, i) { var q = o[(i + 1) % o.length], du = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(du, dz); if (L < 1e-3) return; var nh = dz / L, nz = -du / L; if (area < 0) { nh = -nh; nz = -nz; } var f = ax === 'u' ? -nh : nh; if (f + nz * .8 <= .02 && nz < .05 || f < -.02 && nz < .7) return; list.push([(p[0] + q[0]) * (ax === 'u' ? -1 : 1), line([at(p, far), at(q, far), at(q, near), at(p, near)]), f < 0 ? mix(c.t, face, -f * .3) : mix(face, c.t, Math.min(1, Math.max(0, nz) * Math.max(0, nz) * 1.05))]); });
    list.sort(function (a, b) { return a[0] - b[0]; });
    // neighbours of one colour become one path
    var cap = line(o.map(function (p) { return at(p, near); })), s = '', i, j; for (i = 0; i < list.length; i = j) { var d = ''; for (j = i; j < list.length && list[j][2] === list[i][2]; j++) d += list[j][1]; s += '<path d="' + d + '" fill="' + list[i][2] + '" stroke="' + list[i][2] + '" stroke-width=".7" stroke-linejoin="round"/>'; }
    return '<path d="' + list.map(function (q) { return q[1]; }).join('') + cap + '" fill="none" stroke="' + mix(c.d, '#2B3A5C', .42) + '" stroke-width="1.7" stroke-linejoin="round" class="iso-rim"/>' + s + '<path d="' + cap + '" fill="' + (ax === 'u' ? c.d : c.m) + '" stroke="' + mix(ax === 'u' ? c.d : c.m, '#FFFFFF', .5) + '" stroke-opacity=".75" stroke-width=".7" stroke-linejoin="round"/>';
  }
  // the colours of a body: { t: top, m: front, d: right side }
  function body3(m) { var N = { blue: ['#D3E1F3', '#9DB9DD'], green: ['#DCEBD4', '#A9C79D'], orange: ['#F7DFC9', '#E6B48E'], purple: ['#E7DDF2', '#BDA9DA'], yellow: ['#FAEBC6', '#E8CA88'], slab: ['#EFEBE4', '#CFC8BC'] }[m], t = N ? N[0] : m.top || mix(m, '#FFFFFF', .45), s = N ? N[1] : m.side || m.top || m; return { t: mix(t, s, .2), m: s, d: mix(s, '#2B3A5C', .2) }; }
  // a small wheel on the front side, with few bytes; (cx, cy) on the screen
  function tyre(cx, cy, r, ax) { return '<g transform="matrix(1 ' + (ax === 'v' ? -.5 : .5) + ' 0 1 ' + n(cx) + ' ' + n(cy) + ')"><circle r="' + n(r) + '" fill="#2F3B56"/><circle r="' + n(r * .56) + '" fill="#DDE4EE" stroke="#8F9CB4" stroke-width="' + n(r * .14) + '"/><circle r="' + n(r * .16) + '" fill="#6E7C98"/></g>'; }
  // a curved boat: stern at u0, bow at u1, hw = half of its width, h = its height over the water, w = the colour inside
  function hull(x, F, u0, u1, hw, h, c, o) {
    o = o || {}; var top = [], low = [], i, t2, N = 9, L = u1 - u0, wd = function (q) { return q < .5 ? 1 - .12 * Math.pow(1 - q / .5, 2) : Math.sqrt(Math.max(0, 1 - Math.pow((q - .5) / .5, 2.3))); }, ring2 = function (k, a, b, z) { var l = []; for (i = 0; i <= N; i++) { t2 = Math.pow(i / N, .8); l.push(Q(x, F, a + (b - a) * t2, -hw * k * wd(t2), z + (z ? h * .22 * t2 * t2 : 0))); } for (i = N - 1; i >= 0; i--) { t2 = Math.pow(i / N, .8); l.push(Q(x, F, a + (b - a) * t2, hw * k * wd(t2), z + (z ? h * .22 * t2 * t2 : 0))); } return l; };
    top = ring2(1, u0, u1, h); low = ring2(.76, u0 + L * .05, u1 - L * .13, 0);
    var g = PRO.across([[0, mix(c.m, '#FFFFFF', .16)], [.55, c.m], [1, c.d]]), dp = function (l) { return PRO.poly(l, 1.6); };
    // the side: from the left end of the stern over the front to the bow
    var fr = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9], d = 'M' + fr.map(function (k) { return p1(top[k]); }).join(' L') + ' L' + fr.slice().reverse().map(function (k) { return p1(low[k]); }).join(' L') + ' Z';
    return '<defs>' + g.d + '</defs><path d="' + d + '" fill="url(#' + g.id + ')" stroke="' + mix(c.d, '#2B3A5C', .4) + '" stroke-width="1" stroke-linejoin="round"/><path d="' + dp(top) + '" fill="' + c.t + '" stroke="' + mix(c.d, '#2B3A5C', .4) + '" stroke-width=".8" stroke-linejoin="round"/>' + (o.deck === 0 ? '' : '<path d="' + dp(ring2(.76, u0 + L * .07, u1 - L * .16, h - .4)) + '" fill="' + (o.deck || mix(c.m, '#2B3A5C', .25)) + '"/>');
  }
  // a calm open inside on the front of a cupboard (in the plane of the front): x, y, w, h, the wood, the heights of the boards
  function inside(x, y, w, h, c, boards) { var dk = mix(c, '#4A4F66', .5), s = '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="2" fill="' + dk + '"' + LN(c, .7) + '/><path d="M' + n(x + 1.4) + ',' + n(y + 1.6) + ' h' + n(w - 2.8) + '" stroke="' + mix(dk, '#2B3A5C', .35) + '" stroke-width="2.4" stroke-opacity=".5" stroke-linecap="round"/>'; (boards || []).forEach(function (b) { s += '<rect x="' + n(x) + '" y="' + n(b) + '" width="' + n(w) + '" height="2.6" fill="' + mix(c, '#FFFFFF', .35) + '"/><rect x="' + n(x) + '" y="' + n(b + 2.6) + '" width="' + n(w) + '" height="1.6" fill="#2B3A5C" fill-opacity=".16"/>'; }); return s; }
  // a sheet of water with round corners and a few waves: [u, v]
  function water(x, F, hu, hv, waves) { return PRO.box(x, F, -hu, hu, -hv, hv, -2, 0, { t: '#C7E2F0', l: '#9CC9DF', r: '#86B7D0' }, { R: 7, f: .8 }) + '<path d="' + (waves || []).map(function (q) { var c = Q(x, F, q[0], q[1]); return 'M' + P([c[0] - 6, c[1]]) + ' q3,-2.6 6,0 t6,0'; }).join(' ') + '" fill="none" stroke="#fff" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'; }
  // a railing with a body: k posts between the points a and b (on the screen), h high
  function rail(a, b, k, h, c) { var d = '', i; for (i = 0; i <= k; i++) { var q = [a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k]; d += 'M' + P(q) + ' v' + n(-h) + ' '; } return pipe(d, c || '#C3CCDA', 1.5) + pipe(seg([a[0], a[1] - h * .5], [b[0], b[1] - h * .5]), c || '#C3CCDA', 1.1) + pipe(seg([a[0], a[1] - h], [b[0], b[1] - h]), c || '#C3CCDA', 2.4); }
  // a cloud or a puff: circles that become one shape. list: [x, y, r]
  function puff(list, f, c) { var g = function (q, more) { return '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="' + n(q[2]) + '"' + more + '/>'; }; return '<g fill="' + f + '" stroke="' + (c || PRO.tone(f)) + '" stroke-width="1.8">' + list.map(function (q) { return g(q, ''); }).join('') + '</g><g fill="' + f + '">' + list.map(function (q) { return g(q, ''); }).join('') + '</g>'; }
  // a hole through a wall, in the plane of its front: we see the left side and the sill of the wall (d thick), and the room behind it
  function hole(x, y, w, h, d, c, see) { var id = PRO.newId(), a = 'x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="2.4"', pt = function (l) { return 'M' + l.map(P).join(' L') + ' Z'; }; return '<defs><clipPath id="' + id + '"><rect ' + a + '/></clipPath></defs><g clip-path="url(#' + id + ')"><rect ' + a + ' fill="' + see + '"/><path d="' + pt([[x, y], [x + d, y - d], [x + d, y + h - d], [x, y + h]]) + '" fill="' + mix(c, '#2B3A5C', .34) + '"/><path d="' + pt([[x, y + h], [x + d, y + h - d], [x + w + d, y + h - d], [x + w, y + h]]) + '" fill="' + mix(c, '#FFFFFF', .45) + '"/></g><rect ' + a + ' fill="none"' + LN(c, .9) + '/>'; }
  // a person who sits, a little larger than the other people. (x, y) is the front edge of the seat; the feet are at y + 20.
  // o: shirt, skin, hair, bun, glasses, legs, shoes (colours), look (-1: to the left, 1: to the right), sad, and all options of Person
  function seated(x, y, o) {
    var f = o.look || 1, k = Object.assign({}, o, { x: 0, y: 0, sit: true, face: f < 0 ? 'left' : 'right', enter: false, dim: false, highlight: false }), s = mini(x - f * 2, y + 21, 1.2, k);
    // shoes in their own colour
    if (o.shoes) s += '<g transform="translate(' + n(x - f * 2) + ' ' + n(y + 21) + ') scale(' + (f < 0 ? -.888 : .888) + ' .888)">' + [[10, -4.6], [14.6, -3.4]].map(function (q) { return '<path d="M' + P(q) + ' h5.6 q1.1,1.7 3.7,2.3 q2.5,.6 2.5,2.6 q0,.8 -.9,.8 h-11 q-1,0 -1,-1 q0,-2.6 1.1,-4.7 Z" fill="' + o.shoes + '"' + LN(o.shoes, .7) + '/>'; }).join('') + '</g>';
    if (o.sad) s += '<path d="M' + P([x - f * 9, y - 34]) + ' q-3,4.4 0,5.4 q3,-1 0,-5.4 Z" fill="#9CC9DF"' + LN('#9CC9DF', .6) + '/>';
    return s;
  }
  // a gradient from left to right with an opacity for each stop: [[place, colour, opacity]]
  function veil(l) { var id = PRO.newId(); return { id: id, d: '<linearGradient id="' + id + '">' + l.map(function (q) { return '<stop offset="' + q[0] + '" stop-color="' + q[1] + '" stop-opacity="' + q[2] + '"/>'; }).join('') + '</linearGradient>' }; }
  // a round tent with stripes: a wall of height h, a roof up to T with a soft bend, a short frill, a flag (fl)
  function tent(x, F, R, h, T, fl) {
    var g = '', C = ['#E08E84', '#FBF7F2'], i, m = 8, q = function (t, r, z) { return [x + Math.cos(t) * r, F + Math.sin(t) * r / 2 - z]; }, e = R * 1.1, sh = veil([[0, '#FFFFFF', .22], [.35, '#FFFFFF', 0], [1, '#2B3A5C', .24]]);
    var bow = function (t) { return q(t, R * .36, h + (T - h) * .4); }, top = [x, F - T], rim = '<path d="M' + P(q(0, R, h)) + ' L' + P(q(0, R, 0)) + ' A' + n(R) + ',' + n(R / 2) + ' 0 0 1 ' + P(q(Math.PI, R, 0)) + ' L' + P(q(Math.PI, R, h)) + '" ';
    for (i = 0; i < m; i++) { var a = Math.PI * i / m, b = Math.PI * (i + 1) / m; g += '<path d="M' + P(q(a, R, 0)) + ' Q' + P(q((a + b) / 2, R * 1.02, 0)) + ' ' + P(q(b, R, 0)) + ' V' + n(q(b, R, h)[1]) + ' L' + P(q(a, R, h)) + ' Z" fill="' + C[i % 2] + '"/>'; }
    g += '<path d="M' + P(q(0, R, h)) + ' L' + P(q(0, R, 0)) + ' A' + n(R) + ',' + n(R / 2) + ' 0 0 1 ' + P(q(Math.PI, R, 0)) + ' L' + P(q(Math.PI, R, h)) + ' Z" fill="url(#' + sh.id + ')" stroke="#B0776F" stroke-width=".9" stroke-linejoin="round"/>';
    for (i = 0; i < m; i++) { a = Math.PI * i / m; b = Math.PI * (i + 1) / m; g += '<path d="M' + P(q(a, e, h - 1)) + ' Q' + P(bow(a)) + ' ' + P(top) + ' Q' + P(bow(b)) + ' ' + P(q(b, e, h - 1)) + ' Q' + P(q((a + b) / 2, e, h - R * .2)) + ' ' + P(q(a, e, h - 1)) + ' Z" fill="' + C[(i + 1) % 2] + '" stroke="#B0776F" stroke-width=".7" stroke-linejoin="round"/>'; }
    g += '<path d="M' + P(q(0, e, h - 1)) + ' Q' + P(bow(0)) + ' ' + P(top) + ' Q' + P(bow(Math.PI)) + ' ' + P(q(Math.PI, e, h - 1)) + ' A' + n(e) + ',' + n(e / 2) + ' 0 0 0 ' + P(q(0, e, h - 1)) + ' Z" fill="url(#' + sh.id + ')"/>';
    return '<defs>' + sh.d + '</defs>' + (fl ? pipe('M' + P(top) + ' v-15', '#A9B4C8', 1.6) + '<path d="M' + P([x + .8, F - T - 16]) + ' q7,-1.6 14,3.8 q-7,1.6 -14,6 Z" fill="#EFC36C" stroke="#B48A45" stroke-width=".8" stroke-linejoin="round"/>' : '') + g + el(x, F - T, R * .06, R * .05, '#EFC36C', .7);
  }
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
    var g = '<rect x="' + n(-hu + 3) + '" y="5" width="' + n(2 * hu - 6) + '" height="' + n(h - 9) + '" rx="1.2" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.62"' + NS + '/>';
    // the strokes: four upright and one across, in two groups
    for (var i = 0; i < marks; i++) {
      var grp = Math.floor(i / 5), k = i % 5, gx = -hu + 9 + grp * 21;
      g += k < 4 ? '<path d="M' + n(gx + k * 3.4) + ',10 V19"' + ' stroke="' + INK + '" stroke-width="0.81" stroke-linecap="round"' + NS + '/>'
        : '<path d="M' + n(gx - 2) + ',17.6 L' + n(gx + 12.2) + ',11.4" stroke="' + INK + '" stroke-width="0.81" stroke-linecap="round"' + NS + '/>';
    }
    g += '<path d="M' + n(-hu + 7) + ',23.5 H' + n(hu - 7) + '" stroke="' + INK + '" stroke-opacity=".45" stroke-width="0.62" stroke-dasharray="2 1.6"' + NS + '/>';
    g += o.total != null && o.total !== '' ? txt(0, 37.6, o.total, 13, { weight: 800, max: 2 * hu - 12 })
      : '<rect x="-9" y="30.5" width="18" height="2.4" rx="1.2" fill="#A9B4C8"/>';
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
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 31) + '" rx="24" ry="12"');
    s += gs(x, y + 31.5, 15, 7);
    s += cyl(x, ry, 10, 16, o.mat || 'slab', { sw: 1.4 });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(ry) + '" rx="7.4" ry="3.7" fill="#4C5A78" stroke="#3F4D6B" stroke-width="0.62"/>';   // the dark inside
    if (o.state !== 'out') {
      var a = [x - 1.5, ry + 1], b = [x + 9, ry - 27], d = 'M' + P(a) + ' L' + P(b);
      s += '<path d="' + d + '" stroke="' + INK + '" stroke-width="5.6" stroke-linecap="round"/><path d="' + d + '" stroke="' + PEN + '" stroke-width="4" stroke-linecap="round"/>';
      s += '<path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="' + PRO.tone('#4C5A78') + '" stroke-width="5.3" stroke-linecap="round"/><path d="M' + P([x + 6.2, ry - 19.6]) + ' L' + P(b) + '" stroke="#4C5A78" stroke-width="4" stroke-linecap="round"/>';   // the cap
      s += '<path d="M' + P([x + 10.6, ry - 24.4]) + ' L' + P([x + 8.6, ry - 17]) + '" stroke="' + INK + '" stroke-width="0.99" stroke-linecap="round"/>';   // the clip of the cap
      // the front of the rim, over the pen
      s += '<path d="M' + P([x - 7.4, ry]) + ' A7.4,3.7 0 0 0 ' + P([x + 7.4, ry]) + ' L' + P([x + 10, ry]) + ' A10,5 0 0 1 ' + P([x - 10, ry]) + ' Z" fill="#f0e7dc" stroke="#8F9CB4" stroke-width="0.62"/>';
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
    s += prism(x, y, hu, hv, h, o.mat || 'orange', { R: 3 });
    // the drawer on the front face, with its handle
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 3.4) + '" y="7.8" width="' + n(2 * hu - 6.8) + '" height="5.4" rx="1.2" fill="' + PAPER.side + '" stroke="' + PRO.tone(PAPER.side) + '" stroke-width="0.6"' + NS + '/>' +
      '<path d="M-3,10.5 H3" stroke="' + INK + '" stroke-width="0.87" stroke-linecap="round"' + NS + '/></g>';
    // the keys on the top face: three rows of three, at the front
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 3; c++) keys += '<rect x="' + n(-1.5 + r * 4.4) + '" y="' + n(-6.4 + c * 4.4) + '" width="3.2" height="3.2" rx=".7"/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.6">' + keys + '</g>';
    // the display at the back, with one lit line
    var dc = Q(x, y, -7.5, 0);
    s += prism(dc[0], dc[1] - 9, 3, 9, 9, DARK, { shadow: false, sw: 1.1 });
    s += '<g transform="' + 'matrix(1 -.5 0 1 ' + n(dc[0] + 3) + ' ' + n(dc[1] - 9 + 1.5) + ')' + '"><rect x="-6.6" y="2" width="13.2" height="4.6" rx=".8" fill="#A6D097" stroke="#72917E" stroke-width="0.6"' + NS + '/></g>';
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
    s += prism(x, y, hu, hv, h, o.mat || 'blue', { R: 3 });
    var face = function (k, full) {
      return '<rect x="' + n(-hu + 3.4) + '" y="' + n(4 + k * 17) + '" width="' + n(2 * hu - 6.8) + '" height="14" rx="1.5" fill="' + (full ? PAPER.top : PAPER.side) + '" stroke="' + PRO.tone((full ? PAPER.top : PAPER.side)) + '" stroke-width="0.62"' + NS + '/>' +
        '<rect x="-5" y="' + n(6 + k * 17) + '" width="10" height="4" rx=".6" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/>' +
        '<path d="M-5,' + n(14 + k * 17) + ' H5" stroke="' + INK + '" stroke-width="1.18" stroke-linecap="round"' + NS + '/>';
    };
    s += '<g transform="' + onLeft(x, y, hv) + '">' + face(0) + face(1) + face(2) + '</g>';
    var k = o.open ? Math.max(1, Math.min(3, o.open)) - 1 : -1;
    if (k >= 0) {
      // the open drawer: a low box in front of the face, with the tops of the papers in it
      var c = Q(x, y, 0, -hv - 7, 0), dy = c[1] + 4 + k * 17;
      s += prism(c[0], dy, hu - 2.5, 7, 14, { top: '#4C5A78', side: PAPER.side }, { shadow: false, sw: 1.2 });
      for (var i = 0; i < 4; i++) { var q = Q(c[0], dy, -hu + 6.5 + i * 6.4, 0); s += '<path d="' + poly([Q(q[0], q[1], 0, -5), Q(q[0], q[1], 0, 5), Q(q[0], q[1], 0, 5, 5), Q(q[0], q[1], 0, -5, 5)]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.6" stroke-linejoin="round"/>'; }
      s += '<g transform="' + onLeft(c[0], dy, 7) + '"><rect x="-5" y="3" width="10" height="4" rx=".6" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/><path d="M-5,10.5 H5" stroke="' + INK + '" stroke-width="1.18" stroke-linecap="round"' + NS + '/></g>';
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
    s += prism(x, y, hu, hv, h, o.mat || 'green', {});
    s += '<path d="' + poly([Q(b[0], b[1], 0, -6), Q(b[0], b[1], 0, 6), Q(b[0], b[1], -2, 6, 25), Q(b[0], b[1], -2, -6, 25)]) + '" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.74" stroke-linejoin="round"/>';
    for (var i = 0; i < 3; i++) s += '<path d="M' + P(Q(b[0], b[1], -1, -3.4, 19 - i * 5)) + ' L' + P(Q(b[0], b[1], -1, i === 2 ? 1 : 3.4, 19 - i * 5)) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.68"/>';
    s += prism(b[0], b[1] - 4, 3, 9, 4, DARK, { shadow: false, sw: 1.1 });
    var keys = '';
    for (var r = 0; r < 3; r++) for (var c = 0; c < 4; c++) keys += '<rect x="' + n(-1.6 + r * 5) + '" y="' + n(-9 + c * 4.8) + '" width="3.6" height="3.4" rx=".8"' + (r === 2 && c === 3 ? ' fill="#EDB689"' : '') + '/>';
    s += '<g transform="' + onTop(x, y) + '" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.6">' + keys + '</g>';
    // the crank on the right side
    var a = Q(x, y, 2, hv, -5), e = [a[0] + 8, a[1] - 13];
    s += pipe('M' + P(a) + ' L' + P([a[0] + 8, a[1] + 1]) + ' L' + P(e), '#A9B4C8', 1.8) + '<circle cx="' + n(e[0]) + '" cy="' + n(e[1] - 1) + '" r="3.2" fill="#EDB689" stroke="#9C8276" stroke-width="0.74"/>';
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
    // the cook: the Person of the library with a hat, one step behind the station
    var py = y - 38;
    if (o.person !== false) s += D.Person({ x: x, y: py, role: 'person', shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', glasses: o.glasses, face: o.face, hold: 'none', hat: 'chef', apron: true, scarf: o.scarf ? '#E49053' : null });
    if (st === 'none') return wrapG('ido-cook', s, o);
    s += prism(x, y, hu, hv, h, st === 'board' ? WOOD : 'slab', { sdy: 3, sw: 1.5 });
    if (st === 'board') {
      // a pale board with a knife; chopped pieces when the cook works
      s += prism(x, y - 2, 11, 12, 2.4, { top: '#f7e8c8', side: '#D7BD92' }, { shadow: false, sw: 1.1 });
      var k0 = Q(x, y - 2, 7, -8), k1 = Q(x, y - 2, 7, 1.5), k2 = Q(x, y - 2, 7, 8);
      s += pipe(seg(k0, k1), '#5A6884', 2) + '<path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="#dfe6ee" stroke-width="2.4" stroke-linecap="round"/>';
      (work ? [[-6, -8], [-6, -3.4], [-6, 1.2], [-1, -6], [-1, -1]] : []).forEach(function (q) { var c = Q(x, y - 2, q[0], q[1]); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - .8) + '" rx="2.5" ry="1.5" fill="#E49053" stroke="#946D59" stroke-width="0.6"/>'; });
      if (!work) { var c0 = Q(x, y - 2, -4, -8), c1 = Q(x, y - 2, -4, 4); s += '<path d="M' + P(c0) + ' L' + P(c1) + '" stroke="' + PRO.tone('#E49053') + '" stroke-width="4.5" stroke-linecap="round"/><path d="M' + P(c0) + ' L' + P(c1) + '" stroke="#E49053" stroke-width="3.2" stroke-linecap="round"/>'; }
    } else {
      // the hob, the flames, the pan with its handle, and the steam
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="13" ry="6.5" fill="#4C5A78" stroke="#3F4D6B" stroke-width="0.62"/>';
      if (work) s += '<path d="' + [-9, -4.5, 0, 4.5, 9].map(function (d) { var b = y + 4.6 - Math.abs(d) * .22; return 'M' + P([x + d - 2.2, b]) + ' Q' + P([x + d - 1.6, b - 4]) + ' ' + P([x + d, b - 6]) + ' Q' + P([x + d + 1.6, b - 4]) + ' ' + P([x + d + 2.2, b]) + ' Z'; }).join(' ') + '" fill="#E99E57" stroke="#AA592E" stroke-width=".9" stroke-linejoin="round"/>';
      s += pipe(seg([x + 8, y - 6], [x + 20, y - 11]), '#5A6884', 2.6);
      s += cyl(x, y - 8, 9.5, 6, DARK, { shadow: false, sw: 1.2 });
      s += '<ellipse cx="' + n(x) + '" cy="' + n(y - 8) + '" rx="7.2" ry="3.5" fill="' + (work ? '#EDB689' : '#7382A0') + '" stroke="' + PRO.tone((work ? '#EDB689' : '#7382A0')) + '" stroke-width="0.6"/>';
      if (work) s += '<path d="M' + P([x - 3, y - 14]) + ' q-2.6,-3 0,-6 M' + P([x + 3, y - 14]) + ' q-2.6,-3 0,-6" fill="none" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.93" stroke-linecap="round"/>';
    }
    // the front of the station (along U): the ticket of the order, or two knobs
    var g = '';
    if (o.order != null && o.order !== '') g += '<rect rx="1.2" x="-12" y="3" width="' + (String(o.order).length > 1 ? 20 : 14) + '" height="16" rx="1.2" fill="#FAD5B1" stroke="#A3948D" stroke-width="0.62"' + NS + '/>' + txt(String(o.order).length > 1 ? -2 : -5, 15.6, o.order, 12.6, { weight: 800 });
    else if (st === 'stove') g += [-7, 0, 7].map(function (q) { return '<circle cx="' + q + '" cy="8" r="2.2" fill="' + PAPER.side + '" stroke="' + PRO.tone(PAPER.side) + '" stroke-width="0.6"' + NS + '/>'; }).join('');
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    // the note of the manager, on the other face (along V)
    if (o.note) s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><rect x="-9" y="3" width="18" height="15" rx="1" fill="#D56157" stroke="#59201A" stroke-width="0.96"' + NS + '/><path d="M-5,7.6 H5 M-5,11 H5 M-5,14.4 H1" stroke="#fff" stroke-width="1.2" stroke-linecap="round"' + NS + '/></g>';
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
        g += '<rect x="' + n(cx - w / 2) + '" y="8" width="' + n(w) + '" height="20" rx="1.1" fill="' + (stop ? '#D56157' : '#FAD5B1') + '" stroke="' + (stop ? '#59201A' : kind === 'late' ? '#B24838' : INK) + '" stroke-width="' + (kind === 'late' ? 2 : 1) + '"' + NS + '/>';
        if (stop) g += '<path d="M' + n(cx - 2.8) + ',15.4 l5.6,5.6 M' + n(cx + 2.8) + ',15.4 l-5.6,5.6" stroke="#fff" stroke-width="1.76" stroke-linecap="round"' + NS + '/>';
        else if (t !== '') g += txt(cx, 23, t, 12.6, { weight: 800 });
      } else g += '<rect x="' + n(cx - w / 2) + '" y="9" width="' + n(w) + '" height="18" rx="1.1" fill="none" stroke="' + INK + '" stroke-opacity=".28" stroke-width="0.62" stroke-dasharray="2 2"' + NS + '/>';
      }
    g += '<rect x="' + n(-hu + 1) + '" y="3" width="' + n(2 * hu - 2) + '" height="7" rx="1.5" fill="' + DARK.top + '" stroke="' + PRO.tone(DARK.top) + '" stroke-width="0.62"' + NS + '/>';   // the bar that holds the tickets
    if (o.closed) g += '<path d="M0,-6 V3" stroke="' + INK + '" stroke-width="1.24"' + NS + '/><circle cx="0" cy="-12" r="9" fill="#C85448" stroke="#824B51" stroke-width="0.81"' + NS + '/><rect x="-5.6" y="-14" width="11.2" height="4" rx="1" fill="#fff"/>';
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
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 40, 22, 22);
    s += D.Person({ x: x, y: y, role: 'person', shirt: o.shirt || (o.customer ? 'orange' : 'blue'), skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', glasses: o.glasses, bun: o.bun, face: o.face, hold: o.hold || (o.manager ? 'book' : o.customer ? 'phone' : 'none'),
      apron: o.manager || o.customer ? null : '#4C5A78', over: o.manager ? '<path d="M1.5,-57.6 h2.5 l-.5,2.2 l1.3,9 l-2.1,2.4 l-2.1,-2.4 l1.4,-9 Z" fill="#A7404F" stroke="#703F53" stroke-width=".5" stroke-linejoin="round"/>' : '' });
    return wrapG('ido-waiter', s, o);
  }
  G.waiter = function (x, y) { return { x: x, y: y, a: 38, t: 31, parts: [{ hu: 10, hv: 10, t: 40 }] }; };

  // an envelope on a face: w wide and h high, with its top left corner at (a, b) in the local coordinates of the face
  function letter(a, b, w, h) {
    return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx=".8" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"' + NS + '/><path d="M' + n(a) + ',' + n(b) + ' L' + n(a + w / 2) + ',' + n(b + h * .58) + ' L' + n(a + w) + ',' + n(b) + '" fill="none" stroke="' + INK + '" stroke-width="0.6" stroke-linejoin="round"' + NS + '/>';
  }

  // MailDesk: the desk of one clerk, long along U, with a place for a note. In this course: the state that a thread
  // looks at, for example the interrupt flag (a note on the desk: the flag is set).
  // o: note (a short text on a card, 5 characters or fewer, such as "STOP"; none: the desk has no note), mat (the top),
  //    highlight, enter, dim. (x, y) is the top-face centre, floor at y + 30. Outline G.mailDesk(x, y).
  function MailDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 16, s = '';
    if (o.highlight) s += ring(x, y + 30, hu + 7, hv + 7);
    s += prism(x, y + 4, hu - 3, hv - 3, 26, WOOD, { R: 3 });
    s += '<g transform="' + onLeft(x, y + 4, hv - 3) + '"><rect x="-27" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + PRO.tone(PAPER.side) + '" stroke-width="0.6"' + NS + '/><rect x="3" y="5" width="24" height="9" rx="1" fill="' + PAPER.side + '" stroke="' + PRO.tone(PAPER.side) + '" stroke-width="0.6"' + NS + '/><path d="M-18,9.5 H-12 M12,9.5 H18" stroke="' + INK + '" stroke-width="0.99" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y, hu, hv, 4, o.mat || { top: '#F6E3C1', side: '#D3B68F' }, { shadow: false });
    if (o.note) {
      var c = Q(x, y, 0, -6);
      s += prism(c[0], c[1] - 19, 21, 1.2, 19, { top: '#FCE09A', side: '#FAD579' }, { shadow: false, sw: 1.3 });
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
    s += prism(x, y + 12, hu - 5, hv - 4, 18, WOOD, {});
    s += prism(x, y + 4, hu, hv, 8, o.mat || 'purple', { shadow: false });
    s += '<g transform="' + onTop(x, y + 4) + '"><rect x="' + (-hu + 2.5) + '" y="' + (-hv + 2.5) + '" width="' + (2 * hu - 5) + '" height="' + (2 * hv - 5) + '" rx="1" fill="#4C5A78" fill-opacity=".8"/></g>';
    for (var i = 0; i < k; i++) s += prism(x, y + 2 - i * 3.6, hu - 4, hv - 4, 2.4, PAPER, { shadow: false, R: 2 }) + (i === k - 1 ? '<g transform="' + onTop(x, y + 2 - i * 3.6) + '">' + '<path d="M' + (-hu + 5.4) + ',' + (-hv + 5) + ' L0,1.4 L' + (hu - 5.4) + ',' + (-hv + 5) + '" fill="none" stroke="#8F9CB4" stroke-width=".8" stroke-linejoin="round" stroke-linecap="round"/>' + '</g>' : '');
    return wrapG('ido-lettertray', s, o);
  }
  G.letterTray = function (x, y) { return { x: x, y: y, a: 30, t: 30, hu: 17, hv: 13 }; };

  // PostBox: a post box with a slot. In this course: the place where finished work goes (a broker, a remote service).
  // o: mat (the box, default orange), highlight, enter, dim. (x, y) is the top-face centre, floor at y + 46.
  // Outline G.postBox(x, y).
  function PostBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 13, hv = 12, h = 46, s = '', m = o.mat || 'orange';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y + h - 4, hu + 1, hv + 1, 4, { top: '#6B7890', side: '#5A6884' }, {});
    s += prism(x, y + 2, hu, hv, h - 6, m, { shadow: false });
    s += prism(x, y, hu + 2, hv + 2, 4, m, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(x, y + 2, hv) + '"><rect x="-8" y="8" width="16" height="3.6" rx="1.6" fill="#4C5A78" stroke="#3F4D6B" stroke-width="0.6"' + NS + '/>' + letter(-7.5, 17, 15, 10) + '</g>';
    return wrapG('ido-postbox', s, o);
  }
  G.postBox = function (x, y) { return { x: x, y: y, a: 28, t: 46, hu: 14, hv: 13 }; };

  // AlarmClock: a clock with two bells on two feet, its face along U. In this course: the end of a timed wait (a sleep,
  // a timeout). o: ringing (true: the clock makes sound), mat (the case, default green), highlight, enter, dim.
  // (x, y) is the outline top; the centre of the face is at y + 17, the floor at y + 36. Outline G.alarmClock(x, y).
  function AlarmClock(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 17, R = 15, s = '', m = o.mat || { top: '#CFE9C9', side: '#A6D097' };
    if (o.highlight) s += ring(x, y + 36, 22, 14);
    s += gs(x + 2, y + 35, 15, 6.5);
    var face = function (cx, c) { return 'matrix(1 .5 0 1 ' + n(cx) + ' ' + n(c) + ')'; }, hv = 3.4, c0 = Q(x, cy, 0, hv), c1 = Q(x, cy, 0, -hv), g = '';
    // two short feet, then the case with its thickness
    s += pipe(seg(Q(x, cy, -9, 0, -10), Q(x, cy, -12, 0, -19)), '#8792A8', 2.6) + pipe(seg(Q(x, cy, 8, 0, -11), Q(x, cy, 10.6, 0, -19)), '#8792A8', 2.6);
    s += '<g transform="' + face(c0[0], c0[1]) + '"><circle r="' + R + '" fill="' + mix(m.side, '#2B3A5C', .16) + '"' + LN(m.side, 1) + '/></g><path d="' + poly([Q(c0[0], c0[1], 11, 0, 10.6), Q(c1[0], c1[1], 11, 0, 10.6), Q(c1[0], c1[1], -11, 0, -10.6), Q(c0[0], c0[1], -11, 0, -10.6)]) + '" fill="' + mix(m.side, '#2B3A5C', .16) + '"/>';
    // the bells and the hammer
    [-1, 1].forEach(function (k) { g += '<g transform="rotate(' + k * 30 + ')"><path d="M0,-15 V-17" stroke="#8792A8" stroke-width="2"/><path d="M-6.4,-16.6 A6.4,6 0 0 1 6.4,-16.6 Q6.4,-15.6 5.4,-15.6 H-5.4 Q-6.4,-15.6 -6.4,-16.6 Z" fill="#E8B25D"' + LN('#E8B25D', .8) + '/><path d="M-4,-18.4 q1.2,-2.4 3.6,-2.8" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1" stroke-linecap="round"/></g>'; });
    g += '<path d="M0,-14.6 V-20" stroke="#8792A8" stroke-width="1.6"/><rect x="-2.6" y="-22" width="5.2" height="3" rx="1.4" fill="#8792A8"/>';
    g += '<circle r="' + R + '" fill="' + m.top + '"' + LN(m.side, 1) + '/><circle r="' + (R - 2.6) + '" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".7"/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6, k = i % 3 ? 9.6 : 8.6; g += '<path d="M' + n(Math.sin(a) * 10.8) + ',' + n(-Math.cos(a) * 10.8) + ' L' + n(Math.sin(a) * k) + ',' + n(-Math.cos(a) * k) + '" stroke="#8F9CB4" stroke-width="' + (i % 3 ? .7 : 1.1) + '" stroke-linecap="round"/>'; }
    g += '<path d="M0,0 V-7.6 M0,0 L5,2.6" stroke="#36425C" stroke-width="1.4" stroke-linecap="round"/><circle r="1.4" fill="#C2564B"/>';
    if (o.ringing) g += '<path d="M-16.5,-20 Q-21,-16 -20,-10 M-20,-24 Q-26.5,-18 -25,-10 M16.5,-20 Q21,-16 20,-10 M20,-24 Q26.5,-18 25,-10" fill="none" stroke="#D08E3F" stroke-width="1.28" stroke-linecap="round"/>';
    s += '<g transform="' + face(c1[0], c1[1]) + '">' + g + '</g>';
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
    s += prism(x, y + h - 5, hu + 2, hv + 2, 5, STEEL, { R: 4.6 });                                  // the floor
    var at = function (u, v, z) { return Q(x, y + h - 5, u, v, z); }, H = h - 10;
    var wall = function (a, b, op) { return '<path d="' + poly([at(a[0], a[1], 0), at(b[0], b[1], 0), at(b[0], b[1], H), at(a[0], a[1], H)]) + '" fill="' + GLASS.side + '" fill-opacity="' + op + '" stroke="' + PRO.tone(GLASS.side) + '" stroke-width="0.74" stroke-linejoin="round"/>'; };
    s += wall([-hu, -hv], [-hu, hv], .5) + wall([-hu, hv], [hu, hv], .5);                            // the two walls at the back
    // the stand and the open book
    var c = at(0, 0, 18);
    s += prism(c[0], c[1], 8, 8, 18, WOOD, { shadow: false, sw: 1.3 });
    s += prism(c[0], c[1] - 3, 20, 14, 3, 'purple', { shadow: false, sw: 1.3 }) + prism(c[0], c[1] - 5, 18.5, 12.5, 2, PAPER, { shadow: false, sw: 1 });
    var pg = '<path d="M0,-12.5 V12.5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.62"' + NS + '/>';
    if (o.book != null && o.book !== '') pg += txt(0, 4.6, o.book, 13, { weight: 800, max: 33 });
    else [-6.5, -2, 2.5, 7].forEach(function (v) { pg += '<path d="M-15,' + v + ' H-4 M4,' + v + ' H15" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.68" stroke-linecap="round"' + NS + '/>'; });
    s += '<g transform="' + onTop(c[0], c[1] - 5) + '">' + pg + '</g>';
    s += wall([-hu, -hv], [hu, -hv], .28) + wall([hu, -hv], [hu, hv], .28);                          // the two walls in front
    // light on the glass
    s += '<path d="M' + P(at(hu, -14, 12)) + ' L' + P(at(hu, 4, 44)) + ' M' + P(at(hu, -4, 12)) + ' L' + P(at(hu, 10, 37)) + '" stroke="#fff" stroke-opacity=".9" stroke-width="2.4" stroke-linecap="round"/>';
    // the door in the front wall (along U), with its handle
    s += '<path d="' + poly([at(-24, -hv, 0), at(-2, -hv, 0), at(-2, -hv, 43), at(-24, -hv, 43)]) + '" fill="' + GLASS.top + '" fill-opacity=".45" stroke="' + PRO.tone(GLASS.top) + '" stroke-width="0.99" stroke-linejoin="round"/>';
    s += '<path d="M' + P(at(-6, -hv, 17)) + ' L' + P(at(-6, -hv, 26)) + '" stroke="' + INK + '" stroke-width="1.61" stroke-linecap="round"/>';
    // the roof: a steel frame
    s += prism(x, y, hu + 1.5, hv + 1.5, 5, STEEL, { shadow: false, R: 4.6 });
    s += '<g transform="' + onTop(x, y) + '"><rect x="' + n(-hu + 5) + '" y="' + n(-hv + 5) + '" width="' + n(2 * hu - 10) + '" height="' + n(2 * hv - 10) + '" rx="1" fill="' + GLASS.top + '" stroke="' + PRO.tone(GLASS.top) + '" stroke-opacity=".6" stroke-width="0.62"' + NS + '/></g>';
    // the hook board next to the door, with the key
    var k = at(15, -hv - 1, 37);
    s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-9" y="-8" width="18" height="31" rx="1.6" fill="#EAD9C0" stroke="#9A9696" stroke-width="0.81"' + NS + '/><path d="M0,-4.5 V-1.4" stroke="' + INK + '" stroke-width="1.24" stroke-linecap="round"' + NS + '/>';
    if (o.key !== 'out') s += '<circle cy="3" r="4.6" fill="#E8B25D" stroke="#98805F" stroke-width="0.81"' + NS + '/><circle cy="3" r="1.6" fill="#EAD9C0" stroke="#9A9696" stroke-width="0.6"' + NS + '/><path d="M-1.5,7.4 H1.5 V19.5 H-1.5 Z M1.5,13 H4.6 V15.2 H1.5 Z M1.5,17 H4.6 V19.5 H1.5 Z" fill="#E8B25D" stroke="#98805F" stroke-width="0.68" stroke-linejoin="round"' + NS + '/>';
    s += '</g>';
    return wrapG('ido-glassvault' + (o.key === 'out' ? ' ido-glassvault--out' : ''), s, o);
  }
  G.glassVault = function (x, y) { return { x: x, y: y, a: 64, t: 64, hu: 35, hv: 31 }; };

  // Bin: an open waste bin with a foot pedal. In this course: work that a pool drops, with no error (a discard policy).
  // o: ticket (the number of the order that lies in it, 2 characters at most), highlight, enter, dim.
  // (x, y) is the centre of the rim; floor at y + 26. Outline G.bin(x, y).
  function Bin(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', F = y + 26;
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="28" ry="14"');
    s += gs(x, F, 14, 6.6);
    // the pedal, the body (a little narrower at the foot), two bands and the rim with the dark inside
    s += PRO.box(x, F, -3, 3, -12.6, -7, 0, 1.8, { t: '#8792A8', l: '#6E7C98', r: '#5A6884' }, { R: 1.4, f: .5 });
    s += PRO.cyl(x, F, 0, 0, 9.9, 0, 26, { t: '#D9DFE8', l: '#B4BDCB', r: '#8F9AAF' }, { r0: 8.4 });
    s += '<path d="M' + P([x - 12.2, y + 20]) + ' A12.2,6.1 0 0 0 ' + P([x + 12.2, y + 20]) + ' M' + P([x - 13.6, y + 5]) + ' A13.6,6.8 0 0 0 ' + P([x + 13.6, y + 5]) + '" fill="none" stroke="#6E7C98" stroke-opacity=".6" stroke-width=".8"/>';
    s += el(x, y, 11.4, 5.5, '#6B7890', .7) + '<path d="M' + P([x - 11.2, y + .6]) + ' A11.2,5.4 0 0 1 ' + P([x + 11.2, y + .6]) + ' A11.2,3.6 0 0 0 ' + P([x - 11.2, y + .6]) + ' Z" fill="#46536E" fill-opacity=".55"/>';
    if (o.ticket != null && o.ticket !== '') s += '<g transform="translate(' + n(x) + ' ' + n(y - 9) + ') rotate(-9)"><rect x="-8" y="-10" width="16" height="20" rx="1.8" fill="#FAD5B1" stroke="#B24838" stroke-width="1.2"/>' + txt(0, 4.4, o.ticket, 12.6, { weight: 800, max: 14 }) + '</g>' +
      '<path d="M' + P([x - 11.4, y]) + ' A11.4,5.5 0 0 0 ' + P([x + 11.4, y]) + ' L' + P([x + 14, y]) + ' A14,7 0 0 1 ' + P([x - 14, y]) + ' Z" fill="#c9d0da" stroke="#8791A5" stroke-width="0.62"/>';
    return wrapG('ido-bin', s, o);
  }
  G.bin = function (x, y) { return { x: x, y: y, a: 18, t: 26 }; };

  // Bell: a brass bell on a post. In this course: a signal to threads that wait (notify, notifyAll, signal).
  // o: ringing (true: the bell makes sound), highlight, enter, dim. (x, y) is the outline top; the dome is at y + 8, the
  // floor at y + 40. Outline G.bell(x, y).
  function Bell(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b = y + 15;
    if (o.highlight) s += ring(x, y + 40, 18, 18);
    s += gs(x, y + 41, 14, 7);
    s += cyl(x, y + 36, 12, 4, 'slab', { sw: 1.3 }) + cyl(x, b + 2, 4.5, 20, WOOD, { sw: 1.3 }) + cyl(x, b, 17, 3, { top: '#7C8AA6', side: '#5A6884' }, { sw: 1.3 });
    s += vol('M' + P([x - 14, b - 1]) + ' C' + P([x - 14, b - 21]) + ' ' + P([x + 14, b - 21]) + ' ' + P([x + 14, b - 1]) + ' A14,7 0 0 1 ' + P([x - 14, b - 1]) + ' Z', '#E8B25D', .9);
    s += '<path d="M' + P([x - 8.5, b - 4]) + ' C' + P([x - 8, b - 12]) + ' ' + P([x - 4, b - 14]) + ' ' + P([x - 1, b - 14.5]) + '" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.76" stroke-linecap="round"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(b - 18) + '" r="3" fill="#F3D698" stroke="#9F947F" stroke-width="0.81"/>';
    if (o.ringing) s += '<path d="M' + P([x - 19, b - 14]) + ' Q' + P([x - 23, b - 8]) + ' ' + P([x - 20, b - 1]) + ' M' + P([x - 24, b - 18]) + ' Q' + P([x - 30, b - 9]) + ' ' + P([x - 26, b + 2]) + ' M' + P([x + 19, b - 14]) + ' Q' + P([x + 23, b - 8]) + ' ' + P([x + 20, b - 1]) + ' M' + P([x + 24, b - 18]) + ' Q' + P([x + 30, b - 9]) + ' ' + P([x + 26, b + 2]) + '" fill="none" stroke="#D08E3F" stroke-width="1.44" stroke-linecap="round"/>';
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
    [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 10), 0); s += prism(c[0], c[1], 3, hv - 2, 14, 'slab', {}); });
    s += prism(x, y, hu, hv, 4, WOOD, { shadow: false }) + '<path d="' + seg(Q(x, y, -hu + 5, 0), Q(x, y, hu - 5, 0)) + '" stroke="#B99F7C" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/>';
    list.forEach(function (who, i) { var p = Q(x, y + 18, (i - (list.length - 1) / 2) * 26 + 2, -1), cook = who === 'cook'; s += mini(p[0], p[1] + 1, 1, { sit: true, face: 'left', shirt: cook ? 'green' : 'blue', skin: i % 2 ? 'light' : 'deep', hair: ['#1f1a17', '#9E663B', '#3A2F2B', '#593A26'][i], hat: cook ? 'chef' : null, apron: cook ? null : '#4C5A78' }); });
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
    s += prism(x, y, hu, hv, h, { top: '#dfe4ea', side: '#b4bcc9' }, { R: 3.4 });
    var g = '<rect x="' + (-hu + 4.6) + '" y="3.8" width="' + (o.count != null && o.count !== '' ? 26 : 15) + '" height="13" rx="1.6" fill="#36425C" stroke="#313F5B" stroke-width="0.62"' + NS + '/>';
    if (o.count != null && o.count !== '') g += '<text x="-10" y="14.4" class="ido-t-obj" text-anchor="middle" font-size="12.6" font-weight="800" fill="#FAD38B">' + esc(o.count) + '</text>';
    else g += '<path d="M' + (-hu + 8) + ',10 h7" stroke="#FAD38B" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    g += [9.5, 15.5, 21.5].map(function (q) { return '<circle cx="' + q + '" cy="10" r="2.3" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.62"' + NS + '/>'; }).join('');
    g += '<rect x="' + (-hu + 4.6) + '" y="20" width="' + (2 * hu - 9.2) + '" height="29.6" rx="2.4" fill="#A3AFC2" stroke="#7382A0" stroke-width="0.68"' + NS + '/><path d="M-15,23 H15" stroke="' + INK + '" stroke-width="1.49" stroke-linecap="round"' + NS + '/>';
    g += '<rect x="' + (-hu + 8) + '" y="26.4" width="' + (2 * hu - 16) + '" height="21" rx="1.6" fill="' + (k ? '#EBA761' : '#7382A0') + '" stroke="' + PRO.tone((k ? '#EBA761' : '#7382A0')) + '" stroke-width="0.62"' + NS + '/>';
    g += '<path d="M' + (-hu + 9) + ',36.4 H' + (hu - 9) + ' M' + (-hu + 9) + ',46 H' + (hu - 9) + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.62"' + NS + '/>';
    for (var i = 0; i < k; i++) g += '<path d="M' + n(-18.4 + (i % 5) * 7.5) + ',' + (i < 5 ? 36 : 45.6) + ' a3.3,5 0 0 1 6.6,0 Z" fill="#FAE3C1" stroke="#A39C97" stroke-width="0.6" stroke-linejoin="round"' + NS + '/>';
    if (!k) g += '<path d="M-15,47 L-5,27 H1 L-9,47 Z" fill="#fff" fill-opacity=".14"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="0" cy="23" r="11.5" fill="#fff" stroke="#C85448" stroke-width="4"/><circle cx="0" cy="23" r="13.5" fill="none" stroke="' + INK + '" stroke-width="0.62"' + NS + '/>' + txt(0, 27.8, o.limit, 13.5, { weight: 800, max: 17 }) + '</g>';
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
    var C = { amber: '#FAD38B', green: '#99DDA3', red: '#F59F95', grey: '#cfd3dc' };
    if (o.highlight) s += ring(x, y + 74, hu + 5, 17);
    [-1, 1].forEach(function (e) { var c = Q(x, y + h, e * (hu - 8), 0); s += prism(c[0], c[1] + 16, 5, 9, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(c[0], c[1], 2, 2, 17, DARK, { shadow: false, sw: 1.1 }); });
    s += prism(x, y, hu, hv, h, DARK, { shadow: false, sw: 1.4 });
    var g = '<rect x="' + (-hu + 3) + '" y="3" width="' + (2 * hu - 6) + '" height="48" rx="2" fill="#2F3B56" stroke="#26314A" stroke-width="0.62"' + NS + '/>';
    if (o.ticket != null && o.ticket !== '') g += '<text x="0" y="25" class="ido-t-obj" text-anchor="middle" font-size="21" font-weight="800" fill="#fff">' + esc(o.ticket) + '</text>';
    g += '<path d="M' + (-hu + 8) + ',30.6 H' + (hu - 8) + '" stroke="#fff" stroke-opacity=".3" stroke-width="0.8"' + NS + '/>';
    if (o.word) g += '<text x="0" y="43.6" class="ido-t-obj" text-anchor="middle" font-size="12.2" font-weight="800" fill="' + (C[o.tone] || C.amber) + '">' + esc(o.word) + '</text>';
    g += '<path d="M' + (-hu + 9) + ',3.6 h14 L' + (-hu + 9) + ',38 q-5,0 -5,-1 V5 q0,-1.4 5,-1.4 Z" fill="#fff" fill-opacity=".06"/>';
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
    [-20, 0, 20].forEach(function (u) { g += '<circle cx="' + u + '" cy="13" r="4" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.74"' + NS + '/><path d="M' + u + ',13 V9.8" stroke="' + INK + '" stroke-width="0.87"' + NS + '/>'; });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 1.5, hu - 3, hv - 3, 1.5, DARK, { shadow: false, sw: 1 });
    for (var i = 0; i < 6; i++) {
      var u = (i % 3 - 1) * 19, v = i < 3 ? 10 : -10, c = Q(x, y - 1.5, u, v), kind = list[i];
      if (i === 5 && o.timer) {
        var r = o.timer === 'ring', b = Q(x, y - 1.5, u, v, 3);
        s += cyl(b[0], b[1], 7.4, 3, DARK, { shadow: false, sw: 1.1 }) + '<path d="M' + P([b[0] - 7, b[1]]) + ' C' + P([b[0] - 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1] - 15]) + ' ' + P([b[0] + 7, b[1]]) + ' A7,3.5 0 0 1 ' + P([b[0] - 7, b[1]]) + ' Z" fill="#D56157" stroke="#8A535A" stroke-width="0.87" stroke-linejoin="round"/><path d="M' + P([b[0], b[1] - 11.4]) + ' v-4 M' + P([b[0] - 3.4, b[1] - 15]) + ' h6.8" stroke="' + INK + '" stroke-width="1.61" stroke-linecap="round"/><path d="M' + P([b[0] - 3.6, b[1] - 4]) + ' q1,-4 3.4,-4.8" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.44" stroke-linecap="round"/>';
        if (r) s += '<path d="M' + P([b[0] - 9, b[1] - 15]) + ' q-4,4 -2.4,9 M' + P([b[0] + 9, b[1] - 15]) + ' q4,4 2.4,9 M' + P([b[0] - 14, b[1] - 18]) + ' q-5.6,6 -3,13 M' + P([b[0] + 14, b[1] - 18]) + ' q5.6,6 3,13" fill="none" stroke="#D08E3F" stroke-width="1.44" stroke-linecap="round"/>';
        continue;
      }
      if (!kind) { s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="8" ry="4" fill="none" stroke="#8C97B0" stroke-width="1.04"/>'; continue; }
      var t = [c[0], c[1] - 11], burnt = kind === 'burnt';
      s += pipe('M' + P([t[0] - 13, t[1] + 2.4]) + ' h26', '#8792A8', 2);
      s += cyl(t[0], t[1], 9.4, 11, burnt ? DARK : { top: '#e8edf3', side: '#b9c6d6' }, { shadow: false, sw: 1.3 });
      s += '<ellipse cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" rx="7.4" ry="3.6" fill="' + (burnt ? '#3B4357' : kind === 'still' ? '#cfd9e4' : '#E7A461') + '" stroke="' + PRO.tone((burnt ? '#3B4357' : kind === 'still' ? '#cfd9e4' : '#E7A461')) + '" stroke-width="0.62"/>';
      if (kind === 'still') s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 1.6) + '" r="2" fill="' + DARK.top + '" stroke="' + PRO.tone(DARK.top) + '" stroke-width="0.62"/>';
      else s += '<path d="M' + P([t[0] - 3, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7 M' + P([t[0] + 3.4, t[1] - 5]) + ' q-3,-4 0,-7 t0,-7" fill="none" stroke="' + (burnt ? '#B24838' : '#a39aa8') + '" stroke-width="' + (burnt ? 2.4 : 1.7) + '" stroke-linecap="round"/>';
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
    s += prism(x, y, hu, hv, h, { top: '#D88E82', side: '#BD6053' }, { shadow: false, sw: 1.4 });
    var g = '<path d="M-29,4 Q-15,0.6 0,4.6 Q15,0.6 29,4 V36 Q15,32.6 0,36.6 Q-15,32.6 -29,36 Z" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.68" stroke-linejoin="round"' + NS + '/><path d="M0,4.6 V36.6" stroke="' + INK + '" stroke-width="0.68"' + NS + '/>';
    g += '<circle cx="-15" cy="12.4" r="5.4" fill="#E7A461" stroke="#977760" stroke-width="0.62"' + NS + '/><path d="M-22.6,12.4 h2 M-9.4,12.4 h2" stroke="' + INK + '" stroke-width="0.99" stroke-linecap="round"' + NS + '/>';
    g += '<path d="M-25,22 H-5 M-25,26.4 H-5 M-25,30.8 H-11 M' + (m ? '19' : '5') + ',10 H25 M' + (m ? '19' : '5') + ',15 H25 M' + (m ? '19' : '5') + ',20 H25 M' + (m ? '19' : '5') + ',25 H25 M5,30.4 H19" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.74" stroke-linecap="round"' + NS + '/>';
    if (m) g += '<path d="M3,-7 H17 V26 L10,21 L3,26 Z" fill="#D56157" stroke="#8A535A" stroke-width="0.81" stroke-linejoin="round"' + NS + '/><circle cx="10" cy="10.6" r="6.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"' + NS + '/>' + txt(10, 15, o.mark, 12.6, { weight: 800, max: 11 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-recipebook', s, o);
  }
  G.recipeBook = function (x, y) { return { x: x, y: y, a: 36, t: 46, parts: [{ hu: 32, hv: 3, t: 40 }, { z: 40, hu: 26, hv: 10, t: 6 }] }; };

  // Telephone: a telephone on a small table. In this course: a call to a library or a service, and its callback.
  // o: state 'down' (default) | 'ring' (the callback comes) | 'up' (no receiver: somebody is on the line), highlight,
  //    enter, dim. (x, y) is the top-face centre of the telephone; floor at y + 38. Outline G.telephone(x, y).
  function Telephone(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', F = y + 11, B = { t: '#A9C6E8', l: '#7299CB', r: '#5680B4' }, g = '', i;
    if (o.highlight) s += ring(x, y + 38, 28, 24);
    [[-15, 11], [-15, -11], [15, 11], [15, -11]].forEach(function (q) { var c = Q(x, y + 14, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 24, WOOD, { shadow: false }); });
    s += prism(x, y + 11, 20, 16, 4, WOOD, {});
    // the body slopes down to the front; the dial lies on the slope
    s += PRO.shade(x, F, -13, 15, -10, 11, 0, .24) + sweep(x, F, 'u', [[-11, 0, 1.6], [10, 0, 1.6], [10, 9, 3], [3, 9, 2], [-11, 3.4, 1.8]], -14, 14, { t: B.t, m: B.l, d: B.r });
    for (i = 0; i < 9; i++) g += '<circle cx="' + n(4.1 * Math.cos(i * .62 + .4)) + '" cy="' + n(4.1 * Math.sin(i * .62 + .4)) + '" r=".95" fill="#8FA3C4"/>';
    var d = Q(x, F, 0, -4, 6.6); s += '<g transform="matrix(1 .5 .72 -.76 ' + n(d[0]) + ' ' + n(d[1]) + ')"><circle r="6" fill="#fff"' + LN('#7299CB', .7) + '/>' + g + '<circle r="1.9" fill="#5680B4"/></g>';
    if (o.state !== 'up') {
      // the receiver: two round ends and a bar between them, on the back of the body
      var l = o.state === 'ring' ? 4 : 0, H = { t: '#8FB0DA', l: '#668EBF', r: '#4F77AB' }, bx = function (a, b, z0, z1, R) { return PRO.box(x, F, a, b, 3, 9.4, z0 + l, z1 + l, H, { R: R, f: 1.4 }); };
      s += bx(-17, -8.6, 9.6, 15, 3) + bx(-12, 13, 13.4, 17.4, 2.6) + bx(8.6, 17, 9.6, 15, 3).replace(/^/, '') + bx(6, 15.4, 13.4, 17.4, 2.6);
    } else s += PRO.box(x, F, -9, -6, 4, 8, 9, 11.4, B, { R: 1, f: .5 }) + PRO.box(x, F, 6, 9, 4, 8, 9, 11.4, B, { R: 1, f: .5 });
    if (o.state === 'ring') s += '<path d="M' + P([x - 22, y - 22]) + ' q-5,7 -2.4,15 M' + P([x - 28, y - 25]) + ' q-7,10 -3.4,21 M' + P([x + 28, y - 19]) + ' q5,7 2.4,15 M' + P([x + 34, y - 22]) + ' q7,10 3.4,21" fill="none" stroke="#D08E3F" stroke-width="1.52" stroke-linecap="round"/>';
    return wrapG('ido-telephone', s, o);
  }
  G.telephone = function (x, y) { return { x: x, y: y, a: 18, t: 38, hu: 20, hv: 16 }; };

  // Stall: a market stall with a striped awning and a crate of tomatoes. In this course: a slow service that does its own
  // work while a coroutine waits for it.
  // o: mat (the colour of the stripes, default red), answer (true: a green price tag hangs at the front), closed (true: the
  //    shutter is down, a red sign: the call fails), highlight, enter, dim.
  // (x, y) is the centre of the awning; floor at y + 56. Outline G.stall(x, y).
  function Stall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 18, s = '', col = o.mat || '#D56157';
    if (o.highlight) s += ring(x, y + 56, hu + 7, hv + 8);
    [[-hu + 4, hv - 3], [hu - 4, hv - 3]].forEach(function (q) { var c = Q(x, y - 1, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 57, WOOD, { shadow: false, sw: 1.1 }); });
    s += prism(x, y + 36, hu - 2, hv - 4, 20, WOOD, { R: 3.4 }) + '<g transform="' + onLeft(x, y + 36, hv - 4) + '"><path d="M-22,7 H22 M-22,13.4 H22" stroke="#A98F6C" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/></g>';
    if (!o.closed) {
      var c0 = Q(x, y + 36, 0, 0); s += prism(c0[0], c0[1] - 5, hu - 7, hv - 8, 5, { top: '#B08D62', side: '#967047' }, { shadow: false, sw: 1.2 });
      for (var r = 0; r < 2; r++) for (var i = 0; i < 5; i++) { var t = Q(x, y + 30, -15 + i * 7.5, 4 - r * 8); s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1] - 2) + '" r="4.5" fill="#D96C59" stroke="#A5493F" stroke-width="0.68"/><circle cx="' + n(t[0] - 1.6) + '" cy="' + n(t[1] - 3.4) + '" r="1.2" fill="#fff" fill-opacity=".45"/><path d="M' + P([t[0] - 1.6, t[1] - 5.4]) + ' h3.2" stroke="#4A7B44" stroke-width="1.6" stroke-linecap="round"/>'; }
    }
    [[-hu + 4, -hv + 3], [hu - 4, -hv + 3]].forEach(function (q) { var c = Q(x, y + 6, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 50, WOOD, { shadow: false, sw: 1.1 }); });
    if (o.closed) s += '<g transform="' + onLeft(x, y + 8, hv - 3) + '"><rect rx="1.8" x="' + (-hu + 4) + '" y="0" width="' + (2 * hu - 8) + '" height="30" fill="#c9c4bc" stroke="#878A94" stroke-width="0.74"' + NS + '/><path d="M-22,6 H22 M-22,12 H22 M-22,18 H22 M-22,24 H22" stroke="' + INK + '" stroke-opacity=".35" stroke-width="0.62"' + NS + '/><circle cx="0" cy="15" r="10.5" fill="#C85448" stroke="#824B51" stroke-width="0.81"' + NS + '/><rect x="-6.4" y="12.8" width="12.8" height="4.4" rx="1" fill="#fff"/></g>';
    // the awning goes down to the front
    s += PRO.awning(x, y + 56, -hu - 2, hu + 2, -hv - 3, hv - 1, 47, 60, [col, '#FBFAF7'], 8);
    if (o.answer) s += '<g transform="' + onLeft(x, y + 6, hv + 3) + '"><path d="M-9,13 H15 V30 H-9 L-15,21.5 Z" fill="#6EAB61" stroke="#557B60" stroke-width="0.81" stroke-linejoin="round"' + NS + '/><path d="M-4,21.6 L1,26 L10,16.6" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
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
    s += prism(x, y, hu, hv, 9, { top: '#fffaf2', side: '#dfe7f1' }, {}) + PRO.plate(x, y, -hu + 4, hu - 4, -hv + 4, hv - 4, 0, '#EFE4D2', { R: 4 }) + PRO.plate(x, y, -hu + 5.4, hu - 5.4, -hv + 5.4, hv - 5.4, 0, '#F6EFE3', { R: 3.4 });
    list.forEach(function (k, i) {
      var c = Q(x, y, i % 2 ? 13 : -13, i < 2 ? 10 : -10), e = function (dy, rx, ry, f, w) { return '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - dy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="' + w + '"/>'; };
      if (!k) return;
      s += e(0, 11, 5.4, '#c9d6e6', 1.2) + e(1.4, 11, 5.4, '#f7fafd', 1.2) + e(1.4, 7, 3.3, '#e3eaf3', .9);
      if (k === 'full') s += '<path d="M' + P([c[0] - 6, c[1] - 1.6]) + ' q1,-7 6,-7 t6,7 q-6,3 -12,0 Z" fill="#E7A461" stroke="#977760" stroke-width="0.68"/><circle cx="' + n(c[0] + 2.4) + '" cy="' + n(c[1] - 6.4) + '" r="2.2" fill="#75A55E" stroke="#57785E" stroke-width="0.6"/>';
      if (k === 'cover') s += '<path d="M' + P([c[0] - 8.6, c[1] - 1.4]) + ' C' + P([c[0] - 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 15]) + ' ' + P([c[0] + 8.6, c[1] - 1.4]) + ' A8.6,4 0 0 1 ' + P([c[0] - 8.6, c[1] - 1.4]) + ' Z" fill="#cfd9e4" stroke="#8A96AB" stroke-width="0.81"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 12.8) + '" r="2" fill="#E8B25D" stroke="#98805F" stroke-width="0.62"/>';
    });
    if (o.note) {
      var b = Q(x, y, 0, 0); s += prism(b[0], b[1] - 2, 6, 5, 2, DARK, { shadow: false, sw: 1 });
      s += '<g transform="' + onLeft(b[0], b[1] - 26, 0) + '"><rect x="-21" y="0" width="42" height="24" rx="2" fill="#D56157" stroke="#8A535A" stroke-width="0.87"' + NS + '/><rect x="-18.4" y="2.6" width="36.8" height="18.8" rx="1.2" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/>' + txt(0, 16.8, o.note, 13, { weight: 800, max: 33 }) + '</g>';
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
    s += PRO.shade(x, y + 38, -hu, hu + 1, -hv, hv, 0, .2);
    var legs = [[-hu + 3, hv - 3], [hu - 3, hv - 3], [-hu + 3, -hv + 3], [hu - 3, -hv + 3]];
    var leg = function (q) { var c = Q(x, y + 4, q[0], q[1]); s += prism(c[0], c[1], 1.8, 1.8, 28, 'slab', { shadow: false, sw: 1.1 }) + PRO.box(c[0], c[1] + 28, -1.6, 1.6, -1.6, 1.6, -1.6, .6, { t: '#8792A8', l: '#8792A8', r: '#6E7C98' }, { R: 1, f: 0 }) + PRO.wheel(c[0], c[1] + 30.8, 3.2); };
    leg(legs[0]); leg(legs[1]);
    s += prism(x, y + 22, hu - 2, hv - 2, 3, WOOD, { shadow: false, sw: 1.2 });
    leg(legs[2]); leg(legs[3]);
    s += prism(x, y, hu, hv, 5, WOOD, { shadow: false, sw: 1.4 });
    [-20, 0, 20].forEach(function (u, i) {
      var c = Q(x, y, u, 0);
      s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="11" ry="5.4" fill="' + (list[i] ? '#f7fafd' : 'none') + '" stroke="' + PRO.tone((list[i] ? '#f7fafd' : 'none')) + '" stroke-opacity="' + (list[i] ? 1 : .35) + '" stroke-width="0.74"' + (list[i] ? '' : ' stroke-dasharray="2.4 2.4"') + '/>';
      if (list[i]) s += '<path d="M' + P([c[0] - 9, c[1] - .6]) + ' C' + P([c[0] - 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - 16]) + ' ' + P([c[0] + 9, c[1] - .6]) + ' A9,4.2 0 0 1 ' + P([c[0] - 9, c[1] - .6]) + ' Z" fill="#cfd9e4" stroke="#8A96AB" stroke-width="0.87"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 13.6) + '" r="2.2" fill="#E8B25D" stroke="#98805F" stroke-width="0.68"/><path d="M' + P([c[0] - 5.4, c[1] - 4]) + ' q.6,-5 4,-6.6" fill="none" stroke="#fff" stroke-width="1.44" stroke-linecap="round"/>';
    });
    if (o.off) { var b = Q(x, y, 0, 0); s += '<path d="M' + P([b[0], b[1]]) + ' v-12" stroke="' + INK + '" stroke-width="1.49"/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 22) + '" r="11" fill="#C85448" stroke="#824B51" stroke-width="0.87"/><rect x="' + n(b[0] - 6.6) + '" y="' + n(b[1] - 24.2) + '" width="13.2" height="4.4" rx="1" fill="#fff"/>'; }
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
    s += '<g transform="' + onLeft(x, y, 20) + '"><circle cx="-9" cy="11" r="4" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.74"' + NS + '/><path d="M-9,11 ' + (on ? 'L-6.4,8.6' : 'V7.8') + '" stroke="' + INK + '" stroke-width="0.93"' + NS + '/><path d="M2,11 H12" stroke="' + (on ? '#D56157' : '#a49daa') + '" stroke-width="3" stroke-linecap="round"' + NS + '/></g>';
    s += prism(x, y - 1.5, 17.5, 17.5, 1.5, DARK, { shadow: false, sw: 1 });
    if (on) [-9, -3, 3, 9].forEach(function (d) { s += '<path d="M' + P([x + d - 2.6, y + 3 - Math.abs(d) * .25]) + ' q2.6,-8 2.6,-8 q0,0 2.6,8 Z" fill="' + (burnt ? '#D56157' : '#E8B25D') + '" stroke="' + PRO.tone((burnt ? '#D56157' : '#E8B25D')) + '" stroke-width="0.6" stroke-linejoin="round"/>'; });
    var ty = y - 20, pot = burnt ? DARK : o.mat || { top: '#e8edf3', side: '#9fb6d0' };
    s += pipe('M' + P([x - 18.4, ty + 4]) + ' h36.8', '#8792A8', 2.6);
    s += cyl(x, ty, 14, 17, pot, { shadow: false, sw: 1.5 });
    if (on) {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty) + '" rx="11.4" ry="5.6" fill="' + (burnt ? '#3B4357' : '#E7A461') + '" stroke="' + PRO.tone((burnt ? '#3B4357' : '#E7A461')) + '" stroke-width="0.68"/>';
      s += '<path d="M' + P([x - 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty - 8]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 6, ty - 6]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#B24838' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    } else {
      s += '<ellipse cx="' + n(x) + '" cy="' + n(ty - .6) + '" rx="14" ry="6.8" fill="#dbe3ec" stroke="#8F9CB4" stroke-width="0.81"/><circle cx="' + n(x) + '" cy="' + n(ty - 3.4) + '" r="3" fill="' + DARK.top + '" stroke="' + PRO.tone(DARK.top) + '" stroke-width="0.68"/>';
      if (st === 'done') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 17) + '" r="9.4" fill="#6EAB61" stroke="#557B60" stroke-width="0.87"/><path d="M' + P([x - 4.4, ty - 17]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    }
    return wrapG('ido-burner', s, o);
  }
  G.burner = function (x, y) { return { x: x, y: y, a: 48, t: 24, hu: 20, hv: 20 }; };

  // House: the small house of a neighbour, with a chimney. In this course: work outside the job tree, which nobody here
  // can see or stop (GlobalScope).
  // o: smoke (true: a pot still cooks in the house), highlight, enter, dim.
  // (x, y) is the centre of the walls at their top; floor at y + 34, the ridge at y - 26. Outline G.house(x, y).
  function House(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 21, h = 34, s = '', WALL = { top: '#f3e3c8', side: '#DFC7A0' };
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, h, WALL, { R: 3.4 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-20,33.4 V14.6 Q-20,12.6 -18,12.6 H-9 Q-7,12.6 -7,14.6 V33.4 Z" fill="#A9744F"' + LN('#A9744F', .8) + '/><rect x="-17.6" y="15.4" width="8.2" height="7" rx=".8" fill="#fff" fill-opacity=".18"/><circle cx="-9.4" cy="25" r="1.1" fill="#F0CE8C"/><rect x="2" y="10" width="17" height="13" rx="1" fill="' + (o.smoke ? '#FAD38B' : '#A9C3DE') + '" stroke="' + PRO.tone((o.smoke ? '#FAD38B' : '#A9C3DE')) + '" stroke-width="0.74"' + NS + '/><path d="M10.5,10.6 V22.4 M2.6,16.5 H18.4" stroke="#fff" stroke-width="1.2"/><rect x="1" y="23" width="19" height="2" rx="1" fill="#fff"' + LN('#fff', .6) + '/></g>';
    s += PRO.roof(x, y + h, hu, hv, h, 22, { t: '#E3A296', m: '#CF8174', d: '#A96255' }, '#D1B488', { e: 4.4, th: 3.4, rows: 5 });
    var c = Q(x, y, -14, -7, 35); s += prism(c[0], c[1], 4.6, 4.6, 16, { top: '#C48C70', side: '#A26A50' }, { shadow: false, sw: 1.3 });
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
    var SK = ['deep', 'light', 'mid'], HAIR = ['#1f1a17', '#9E663B', '#3A2F2B'], SHIRT = ['green', 'orange', 'blue'];
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 9);
    var clock = function (px, py) { return '<circle cx="' + n(px) + '" cy="' + n(py) + '" r="6.2" fill="#fff" stroke="#C85448" stroke-width="1.7"/><path d="M' + P([px, py - 3.4]) + ' v3.6 h2.6" fill="none" stroke="#C85448" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round"/>'; };
    var man = function (i, px, fy, more) { return mini(px, fy, 1, Object.assign({ shirt: SHIRT[i], skin: SK[i], hair: HAIR[i], face: 'left' }, more)) + (list[i] === 'wait' ? clock(px - 1, fy - (bench ? 58 : 71)) : ''); };
    var spot = function (i, v) { return Q(x, y, (i - 1) * 25, v); };
    if (bench) {
      [-1, 1].forEach(function (e) { var c = Q(x, y + 4, e * (hu - 8), 0); s += prism(c[0], c[1], 3, hv - 3, 20, 'slab', { sdy: 3, sw: 1.2 }); });
      s += prism(x, y, hu, hv, 4, WOOD, { shadow: false, sw: 1.4 });
      for (var i = 0; i < 3; i++) if (list[i]) { var p = Q(x, y + h, (i - 1) * 25 + 2, -2); s += '<g transform="translate(0 -6)">' + man(i, p[0], p[1], { sit: true }) + '</g>'; }
    } else {
      for (var j = 0; j < 3; j++) if (list[j]) { var q = Q(x, y + h, (j - 1) * 25, 19); s += man(j, q[0], q[1], list[j] === 'chop' ? { pose: 'type' } : {}); }
      s += prism(x, y, hu, hv, h, WOOD, { sdy: 4, sw: 1.5 });
      for (var b = 0; b < 3; b++) {
        var c = spot(b, 0); s += prism(c[0], c[1] - 2, 10, 9, 2, { top: '#f7e8c8', side: '#D7BD92' }, { shadow: false, sw: 1.1 });
        if (list[b] === 'chop') [[-4, 3], [0, 3], [4, 3], [-4, -2], [0, -2]].forEach(function (z) { var r = Q(c[0], c[1] - 2, z[0], z[1]); s += '<ellipse cx="' + n(r[0]) + '" cy="' + n(r[1] - .8) + '" rx="2.2" ry="1.3" fill="#E49053" stroke="#946D59" stroke-width="0.6"/>'; });
        var k0 = Q(c[0], c[1] - 2, 7, -6), k1 = Q(c[0], c[1] - 2, 7, 2), k2 = Q(c[0], c[1] - 2, 7, 6.6);
        s += '<path d="M' + P(k0) + ' L' + P(k1) + '" stroke="' + PRO.tone('#dfe5ec') + '" stroke-width="2.66" stroke-linecap="round"/><path d="M' + P(k0) + ' L' + P(k1) + '" stroke="#dfe5ec" stroke-width="1.36" stroke-linecap="round"/><path d="M' + P(k1) + ' L' + P(k2) + '" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>';
      }
    }
    if (o.limit != null && o.limit !== '') s += '<g transform="matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')"><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 15.6 : 12.6) + '" fill="#fff" stroke="#C85448" stroke-width="3.6"/><circle cx="2" cy="11" r="' + (String(o.limit).length > 2 ? 17.4 : 14.4) + '" fill="none" stroke="' + INK + '" stroke-width="0.62"/>' + txt(2, 15.6, o.limit, 12.8, { weight: 800, max: String(o.limit).length > 2 ? 27 : 20 }) + '</g>';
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
    s += prism(x, y, hu, hv, h, { top: '#E8D4B4', side: '#CEB088' }, { sdy: 4, sw: 1.5 });
    var g = '<rect rx="1.8" x="-16" y="7" width="32" height="' + (h - 7) + '" fill="' + (o.open ? '#FDE9BD' : '#578E6E') + '" stroke="' + PRO.tone((o.open ? '#FDE9BD' : '#578E6E')) + '" stroke-width="0.81"' + NS + '/>';
    if (!o.open) g += '<rect x="-11" y="12" width="22" height="16" rx="1" fill="#cfe6f1" stroke="#8A9EB2" stroke-width="0.68"' + NS + '/><path d="M0,12 V28" stroke="' + INK + '" stroke-width="0.62"' + NS + '/><rect x="-11" y="35" width="22" height="18" rx="1" fill="none" stroke="' + INK + '" stroke-opacity=".55" stroke-width="0.68"' + NS + '/><circle cx="12" cy="36" r="2.2" fill="#E8B25D" stroke="#98805F" stroke-width="0.62"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) { var a = Q(x, y + 7, -16, -hv), b = Q(x, y + 7, -16, -hv - 24); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 7], [a[0], a[1] + h - 7]]) + '" fill="#578E6E" stroke="#456B66" stroke-width="0.93" stroke-linejoin="round"/><circle cx="' + n(b[0] + 5) + '" cy="' + n(b[1] + 26) + '" r="2.2" fill="#E8B25D" stroke="#98805F" stroke-width="0.62"/>'; }
    var m = Q(x, y + h, 0, -14); s += PRO.shade(m[0], m[1], -15, 15, -7, 7, 0, .16) + PRO.box(m[0], m[1], -15, 15, -7, 7, 0, 1.4, { t: '#C9A184', l: '#A87F63', r: '#94694E' }, { R: 2.4, f: .5 }) + PRO.plate(m[0], m[1], -12.4, 12.4, -4.6, 4.6, 1.5, '#D8B69B', { R: 1.4 });
    if (o.parcel) { var q = Q(x, y + h, 2, -14, 13); s += prism(q[0], q[1], 9, 8, 13, { top: '#F1D3A9', side: '#D8AF7C' }, { shadow: false, sw: 1.3 }) + '<path d="M' + P(Q(q[0], q[1], 0, -8)) + ' L' + P(Q(q[0], q[1], 0, 8)) + '" stroke="#D56157" stroke-width="2.4"/>'; }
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
    s += prism(x, y, 20, 18, 26, o.mat || 'slab', { R: 3.4 });
    var cy = y - 2;
    s += '<ellipse cx="' + n(x) + '" cy="' + n(cy + 1.6) + '" rx="20" ry="9.4" fill="#c9d6e6" stroke="#8794AC" stroke-width="0.81"/><ellipse cx="' + n(x) + '" cy="' + n(cy) + '" rx="20" ry="9.4" fill="#f7fafd" stroke="#8F9CB4" stroke-width="0.81"/>';
    s += vol('M' + P([x - 15.6, cy - .6]) + ' C' + P([x - 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - 25]) + ' ' + P([x + 15.6, cy - .6]) + ' A15.6,7.2 0 0 1 ' + P([x - 15.6, cy - .6]) + ' Z', '#C6D2E0', .9) + '<circle cx="' + n(x) + '" cy="' + n(cy - 21.6) + '" r="3" fill="#E8B25D" stroke="#98805F" stroke-width="0.74"/><path d="M' + P([x - 9.6, cy - 6]) + ' q1,-8.4 7,-10.6" fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
    var g = '<rect x="-15.6" y="3.4" width="31.2" height="20" rx="1.4" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.81"' + NS + '/><circle cx="0" cy="4" r="2" fill="#D56157" stroke="#8A535A" stroke-width="0.6"' + NS + '/>';
    g += o.note != null && o.note !== '' ? txt(0, 18.2, o.note, 13, { weight: 800, max: 27.6 }) : '<path d="M-11.4,10.8 H11.4 M-11.4,15 H11.4 M-11.4,19 H3" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.74" stroke-linecap="round"' + NS + '/>';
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
    s += el(ax + 1, ay + .6, 12, 5, 'rgba(27,43,77,.16)', 0) + vol('M' + P([ax - 10, ay - 1]) + ' C' + P([ax - 15, ay - top * .5]) + ' ' + P([ax - 10, ay - top + 2]) + ' ' + P([ax - 9, ay - top]) + ' L' + P([ax + 9, ay - top]) + ' C' + P([ax + 10, ay - top + 2]) + ' ' + P([ax + 15, ay - top * .5]) + ' ' + P([ax + 10, ay - 1]) + ' A10.5,5 0 0 1 ' + P([ax - 10, ay - 1]) + ' Z', '#DCC59F', .9) + '<path d="M' + P([ax - 6.4, ay - top + 6]) + ' q-1.6,' + n(top * .24) + ' -.4,' + n(top * .46) + ' M' + P([ax + 5.4, ay - top + 7]) + ' q1.4,' + n(top * .2) + ' .2,' + n(top * .4) + '" fill="none" stroke="#A98F6C" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/>';
    s += '<ellipse cx="' + n(ax) + '" cy="' + n(ay - top) + '" rx="10" ry="4.6" fill="#F3E3C2" stroke="#9F9C97" stroke-width="0.87"/><ellipse cx="' + n(ax) + '" cy="' + n(ay - top + .6) + '" rx="7.4" ry="3.1" fill="' + (k === 'empty' ? '#897352' : '#AB5E39') + '" stroke="' + PRO.tone((k === 'empty' ? '#897352' : '#AB5E39')) + '" stroke-width="0.6"/>';
    if (k !== 'empty') [[-3.6, 0], [0, -1.2], [3.6, .2], [.4, 1.5]].forEach(function (q) { s += '<circle cx="' + n(ax + q[0]) + '" cy="' + n(ay - top + .5 + q[1]) + '" r="1" fill="#E7A461"/>'; });
    var b = Q(x, y, 9, -2), m = Math.max(0, Math.min(5, o.stones == null ? 2 : o.stones));
    s += el(b[0] + 1, b[1] + .8, 7.4, 3, 'rgba(27,43,77,.16)', 0) + vol('M' + P([b[0] - 8.6, b[1] - 6]) + ' C' + P([b[0] - 7, b[1] + 3.4]) + ' ' + P([b[0] + 7, b[1] + 3.4]) + ' ' + P([b[0] + 8.6, b[1] - 6]) + ' Z', '#93B6DC', .8) + '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 6) + '" rx="8.6" ry="3.8" fill="#e9f1fa" stroke="#8F9CB4" stroke-width="0.81"/>';
    [[-3, .2], [2.6, .6], [0, -1], [4.6, -.6], [-5, -.6]].slice(0, m).forEach(function (q) { s += '<circle cx="' + n(b[0] + q[0]) + '" cy="' + n(b[1] - 6.4 + q[1]) + '" r="1.7" fill="#8d8894" stroke="#64677C" stroke-width="0.6"/>'; });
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
    s += prism(x, y + .5, hu - 2.4, hv - 2.4, .5, { top: '#6a6576', side: '#4C5A78' }, { shadow: false, sw: .8 });
    var fill = burnt ? '#36425C' : raw ? '#f3e6cd' : { cookies: '#D59D5E', scones: '#EECD8F', muffins: '#E2AB6C', cake: '#f6d9e2' }[what];
    var e = function (cx, cy, rx, ry, f, w) { return '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + rx + '" ry="' + ry + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="' + n(.62 * (w || 1.1)) + '"/>'; };
    if (what === 'cake') {
      s += cyl(x, y - 12, 14, 12, burnt ? DARK : raw ? { top: '#f7ecd8', side: '#E6D5B4' } : { top: '#fdf3f6', side: '#E6ABBD' }, { shadow: false, sw: 1.4 });
      if (!burnt) [[-7, 0], [0, -3], [7, 0], [0, 3]].forEach(function (q) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y - 14 + q[1]) + '" r="2.2" fill="' + (raw ? '#E6D5B4' : '#D56157') + '" stroke="' + PRO.tone((raw ? '#E6D5B4' : '#D56157')) + '" stroke-width="0.6"/>'; });
    } else [[-12, 8], [0, 8], [12, 8], [-12, -7], [0, -7], [12, -7]].forEach(function (q) {
      var c = Q(x, y, q[0], q[1]), cx = c[0], cy = c[1];
      if (what === 'cookies') { s += e(cx, cy - .8, 6.6, 3.4, fill, 1.2); if (!burnt) [[-2.4, -.6], [1.4, -1.6], [2, .8]].forEach(function (d) { s += '<circle cx="' + n(cx + d[0]) + '" cy="' + n(cy - 1 + d[1]) + '" r=".95" fill="#593A26"/>'; }); }
      else if (what === 'scones') s += '<path d="M' + P([cx - 6, cy]) + ' V' + n(cy - 5) + ' A6,3 0 0 1 ' + P([cx + 6, cy - 5]) + ' V' + n(cy) + ' A6,3 0 0 1 ' + P([cx - 6, cy]) + ' Z" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + P([cx - 6, cy - 5]) + ' A6,3 0 0 0 ' + P([cx + 6, cy - 5]) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.62"/>';
      else s += '<path d="M' + P([cx - 5.4, cy - 5]) + ' L' + P([cx - 3.8, cy + 1]) + ' A4,2 0 0 0 ' + P([cx + 3.8, cy + 1]) + ' L' + P([cx + 5.4, cy - 5]) + ' Z" fill="' + (burnt ? '#3B4357' : '#B59EDC') + '" stroke="' + PRO.tone((burnt ? '#3B4357' : '#B59EDC')) + '" stroke-width="0.68" stroke-linejoin="round"/><path d="M' + P([cx - 6.4, cy - 4.6]) + ' C' + P([cx - 7, cy - 12]) + ' ' + P([cx + 7, cy - 12]) + ' ' + P([cx + 6.4, cy - 4.6]) + ' Q' + P([cx, cy - 2.4]) + ' ' + P([cx - 6.4, cy - 4.6]) + ' Z" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="0.74" stroke-linejoin="round"/>';
    });
    var ty = y - (what === 'cake' ? 24 : 18);
    if (st === 'baking' || burnt) s += '<path d="M' + P([x - 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9 M' + P([x, ty]) + ' q-4,-5 0,-9 t0,-9 M' + P([x + 9, ty + 3]) + ' q-4,-5 0,-9 t0,-9" fill="none" stroke="' + (burnt ? '#B24838' : '#a39aa8') + '" stroke-width="' + (burnt ? 3 : 1.9) + '" stroke-linecap="round"/>';
    if (st === 'baked') s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#6EAB61" stroke="#557B60" stroke-width="0.87"/><path d="M' + P([x - 4.4, ty - 8]) + ' l3.2,3.4 l5.8,-6.6" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>';
    if (raw) s += '<circle cx="' + n(x) + '" cy="' + n(ty - 8) + '" r="9.4" fill="#D56157" stroke="#8A535A" stroke-width="0.87"/><path d="M' + P([x - 5, ty - 8]) + ' h10" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>';
    return wrapG('ido-baketray', s, o);
  }
  G.bakeTray = function (x, y) { return { x: x, y: y, a: 34, t: 22, hu: 22, hv: 18 }; };

  // ---- The objects of the lessons conc-06 to conc-13 ----
  // a text in a colour of its own (txt is always ink)
  var ctxt = function (x, y, t, size, fill, max) { return txt(x, y, t, size, { weight: 800, max: max }).replace('fill="' + TXT + '"', 'fill="' + fill + '"').replace('fill="' + TXT, 'fill="' + fill); };
  // the right face (front, along V) of a prism at (x, y): local (a along V, z down from the top edge)
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  // a small person with the feet at (x, fy), k times the size of Person
  var mini = function (x, fy, k, p) { return '<g transform="translate(' + n(x) + ' ' + n(fy) + ') scale(' + k + ') translate(0 -40)">' + D.Person(Object.assign({ x: 0, y: 0, hold: 'none' }, p)) + '</g>'; };
  var FOLK = [{ shirt: 'blue', skin: 'mid', hair: '#3A2F2B' }, { shirt: 'orange', skin: 'light', hair: '#9E663B', bun: true }, { shirt: 'green', skin: 'deep', hair: '#1f1a17' }, { shirt: 'purple', skin: 'light', hair: '#593A26' },
    { shirt: 'yellow', skin: 'deep', hair: '#1f1a17', bun: true }, { shirt: 'blue', skin: 'light', hair: '#C49B53' }, { shirt: 'orange', skin: 'mid', hair: '#2B2523' }, { shirt: 'green', skin: 'light', hair: '#8a8f99', glasses: true }];
  var folk = function (i, face) { return Object.assign({}, FOLK[i % 8], { face: face || 'right' }); };
  // a red sign on a pole: no entry. (x, y) is the foot of the pole
  var stopSign = function (x, y, h) { return '<path d="M' + P([x, y]) + ' V' + n(y - h) + '" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/><circle cx="' + n(x) + '" cy="' + n(y - h - 7) + '" r="9" fill="#D56157" stroke="#8A535A" stroke-width="0.87"/><path d="M' + P([x - 5, y - h - 7]) + ' h10" stroke="#fff" stroke-width="3.2" stroke-linecap="round"/>'; };

  // a car with its floor centre at (x, fy), long along U. dir: 1 goes down-right, -1 goes up-left
  function carAt(x, fy, mat, dir, load, o) {
    o = o || {}; var b = body3(mat), d = dir, pr = [[-16, 3, 1.4], [16, 3, 1.4], [16, 9.4, 2.6], [8.6, 11.4, 2], [4, 19, 2.6], [-8.4, 19, 3], [-13, 11.8, 2], [-16, 10.6, 2]].map(function (q) { return [q[0] * d, q[1], q[2]]; });
    var s = PRO.shade(x, fy, -16, 17, -8, 8, 0, .3) + sweep(x, fy, 'v', pr, -8, 8, b), q = function (u, v, z) { return Q(x, fy, u, v, z); }, gl = function (l, c) { return '<path d="' + PRO.poly(l, 1.2) + '" fill="' + (c || '#DDEBF7') + '" stroke="#7D8CA8" stroke-width=".6"/>'; };
    // the window at the end that we see: the windscreen, or the back window
    s += d > 0 ? gl([q(8.3, -6.2, 12), q(8.3, 6.2, 12), q(4.7, 5.6, 17.9), q(4.7, -5.6, 17.9)]) : gl([q(12.7, -6.2, 12.4), q(12.7, 6.2, 12.4), q(9.1, 5.6, 18), q(9.1, -5.6, 18)]);
    // the side: two windows, the door line, a handle
    var w = function (l) { return l.map(function (p) { return P([p[0] * d, 19 - p[1]]); }).join(' L'); }, g = '<path d="M' + w([[-11.2, 12.2], [-8, 17.2], [-3, 17.2], [-3, 12.2]]) + ' Z M' + w([[-1.6, 12.2], [-1.6, 17.2], [3.4, 17.2], [6.6, 12.2]]) + ' Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".6" stroke-linejoin="round"/>';
    if (o.driver) g += '<path d="M' + P([1.6 * d - 2.2, 6.8]) + ' q0,-1.6 2.2,-1.6 q2.2,0 2.2,1.6 Z" fill="#7E9CC6"/><circle cx="' + n(1.6 * d) + '" cy="4" r="1.5" fill="#C99B7C"/><path d="M' + P([1.6 * d - 1.6, 4]) + ' a1.6,1.7 0 0 1 3.2,-.4 q-1.4,-.7 -3.2,.4 Z" fill="#3A2F2B"/>';
    g += '<path d="M' + P([-2.3 * d, 7.4]) + ' V15" stroke="' + PRO.tone(b.m) + '" stroke-width=".5" stroke-opacity=".6"/><path d="M' + P([-4.6 * d, 9]) + ' h1.8 M' + P([3.4 * d, 9]) + ' h1.8" stroke="' + PRO.tone(b.m) + '" stroke-width=".8" stroke-linecap="round"/>' + (o.side || '');
    s += '<g transform="' + U1(x, fy, -8, 19) + '">' + g + '</g>';
    // lamps and the bumper on the end that we see
    s += '<g transform="' + V1(x, fy, 16, 19) + '">' + [-5.4, 5.4].map(function (v) { return '<circle cx="' + v + '" cy="11.4" r="1.4" fill="' + (d > 0 ? '#FCE9B0' : '#D56157') + '" stroke="' + PRO.tone(b.d) + '" stroke-width=".5"/>'; }).join('') + '<path d="M-2.8,11.6 H2.8" stroke="' + PRO.tone(b.d) + '" stroke-width="1" stroke-opacity=".6" stroke-linecap="round"/></g>';
    [-9, 9].forEach(function (u) { var c = q(u, -8.4, 3.8); s += tyre(c[0], c[1], 3.8); });
    if (load) { var r = q(-d * 2, 0, 19.4); s += prism(r[0], r[1] - 4, 6, 5, 4, WOOD, { shadow: false }); [[-3, 0], [0, 0], [3, 0]].forEach(function (k) { var e = Q(r[0], r[1] - 4, k[0], k[1]); s += el(e[0], e[1] - 1.4, 3.4, 1.9, load === 'fish' ? '#a9c9de' : '#D9A264', .6); }); }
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
    o = o || {}; var x = o.x, y = o.y, hv = 13, F = y + 24, s = '', BL = '#AAC5E7', OR = '#EDB689';
    if (o.highlight) s += ring(x, F, 76, 32);
    s += water(x, F, 42, 38, [[-24, 28], [12, 30], [-12, -30], [24, -27], [-30, -20]]);
    var b = Q(x, y, -55, 0); s += prism(b[0], b[1], 13, 18, 24, 'green', { shadow: false, sw: 1.4 });
    s += prism(x, y + 5, 4, 9, 19, 'slab', { shadow: false, sw: 1.3 });
    var c1 = Q(x, y, -32, 0), c2 = Q(x, y, 32, 0);
    b = Q(x, y, 55, 0); s += prism(b[0], b[1] + .5, 13, 18, 23.5, 'green', { shadow: false, sw: 1.4 });
    s += prism(c1[0], c1[1], 32, hv, 6, o.north ? { top: '#dfebf9', side: BL } : PAPER, { shadow: false, sw: 1.4 });
    s += prism(c2[0], c2[1], 32, hv, 6, o.south ? { top: '#fee6cc', side: OR } : PAPER, { shadow: false, sw: 1.4 });
    var side = function (v) { return rail(Q(x, y, -61, v), Q(x, y, 61, v), 6, 8.6); };
    s += side(hv);
    // the middle line of the road
    s += '<path d="' + seg(Q(x, y, -56, 0), Q(x, y, 56, 0)) + '" stroke="#fff" stroke-width="1.6" stroke-dasharray="7 6" stroke-linecap="round"/>';
    if (o.numbers) [[-34, '1'], [34, '2']].forEach(function (q) { var a = Q(x, y, q[0], hv); s += pipe('M' + P(a) + ' V' + n(a[1] - 20), '#B9C3D4', 2) + '<circle cx="' + n(a[0]) + '" cy="' + n(a[1] - 27) + '" r="9.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.93"/>' + txt(a[0], a[1] - 22.4, q[1], 13, { weight: 800 }); });
    var k;
    if (o.north) { k = Q(x, y, -20, 0); s += carAt(k[0], k[1], 'blue', 1, 'bread'); }
    if (o.south) { k = Q(x, y, 20, 0); s += carAt(k[0], k[1], 'orange', -1, 'fish'); }
    return wrapG('ido-bridge', s + side(-hv), o);
  }
  G.bridge = function (x, y) { return { x: x, y: y, a: 74, t: 24, hu: 68, hv: 18 }; };

  // KeyRack: a board with one or two hooks and their keys. In this course: the locks that a thread takes before it starts.
  // o: keys (a list for the hooks, 1 or 2: the number on the tag of the key, '*' for a key with no number, '' for an empty hook),
  //    highlight, enter, dim. (x, y) is the top edge of the board; its face is along U; floor at y + 56. Outline G.keyRack(x, y).
  function KeyRack(o) {
    o = o || {}; var x = o.x, y = o.y, L = o.keys || ['1', '2'], hu = L.length > 1 ? 25 : 15, s = '';
    if (o.highlight) s += ring(x, y + 56, hu + 9, 17);
    s += prism(x, y + 52, hu - 5, 9, 4, 'slab', { sdy: 3, sw: 1.3 });
    s += prism(x, y, hu, 2.5, 52, WOOD, { shadow: false }) + '<g transform="' + onLeft(x, y, 2.5) + '"><rect x="' + (-hu + 3.4) + '" y="3.6" width="' + (2 * hu - 6.8) + '" height="44.6" rx="2" fill="#E3CFB2" stroke="#B99F7C" stroke-width=".7"/></g>';
    var g = '';
    L.forEach(function (t, i) {
      var cx = L.length > 1 ? (i ? 12 : -12) : 0;
      g += '<path d="M' + n(cx) + ',6 V11" stroke="#8792A8" stroke-width="2.2" stroke-linecap="round"' + NS + '/>';
      if (t === '') { g += '<circle cx="' + n(cx) + '" cy="20" r="9" fill="none" stroke="' + INK + '" stroke-opacity=".4" stroke-width="0.74" stroke-dasharray="2.4 2.2"' + NS + '/>'; return; }
      g += '<path d="M' + n(cx - 1.9) + ',27 V45.4 Q' + n(cx) + ',48 ' + n(cx + 1.9) + ',45.4 V44.4 H' + n(cx + 6.4) + ' V41 H' + n(cx + 1.9) + ' V38.6 H' + n(cx + 5) + ' V35.2 H' + n(cx + 1.9) + ' V27 Z" fill="#E8B25D"' + LN('#E8B25D', .8) + '/>';
      g += '<circle cx="' + n(cx) + '" cy="20" r="9.4" fill="#F2CE8F" stroke="#A88A52" stroke-width="0.87"' + NS + '/>' + (t === '*' ? '<circle cx="' + n(cx) + '" cy="18" r="3.4" fill="#A37C50" stroke="#716055" stroke-width="0.68"' + NS + '/>' : txt(cx, 24.6, t, 13, { weight: 800, max: 15 }));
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
    if (o.highlight) s += ring(x, y + 12, hu + 9, hv + 9);
    // the floor and two thick walls; X, Y = the middle of the free floor
    var X = x, Y = y + 2, RU = 48, RV = 38; s += PRO.shell(X, Y, RU, RV, wh, { t: '#EFE7F7', m: '#C9BCDD', d: '#A797C2' }, { t: 4, floor: '#EADBC6' });
    var d = '<rect rx="2.6" x="-15" y="13" width="30" height="' + (wh - 13) + '" fill="' + (o.closed ? '#578E6E' : '#FDE9BD') + '" stroke="' + PRO.tone((o.closed ? '#578E6E' : '#FDE9BD')) + '" stroke-width="0.81"' + NS + '/>';
    if (o.sign != null && o.sign !== '') d += '<rect x="-13" y="20" width="26" height="17" rx="1.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 33, o.sign, 13, { weight: 800, max: 22 });
    s += '<g transform="' + V1(X, Y, -RU, wh) + '">' + d + '</g>';
    var g = '<rect rx="1.8" x="-42" y="7" width="84" height="36" fill="#A98B68" stroke="#8B7354" stroke-width="0.81"' + NS + '/>', col = ['#C97B6E', '#8DA9CF', '#DDB36E', '#93B78D', '#AE9CCB', '#E0B08A'];
    for (var r = 0; r < 2; r++) for (i = 0; i < 13; i++) { var bh = 11 + (i * 7 + r * 3) % 4; g += '<rect rx="1.04" x="' + n(-40 + i * 6.2) + '" y="' + n(23.5 + r * 17.6 - bh) + '" width="5.2" height="' + bh + '" fill="' + col[(i * 5 + r * 2) % 6] + '" stroke="' + PRO.tone(col[(i * 5 + r * 2) % 6]) + '" stroke-width="0.5"/>'; }
    g += '<rect x="-41.4" y="23.4" width="82.8" height="2" fill="#E3CDAE"/>';
    s += '<g transform="' + U1(X, Y, RV, wh) + '">' + g + '</g>';
    var m = Math.max(0, Math.min(8, o.readers || 0)), T = Q(x, y, 3, -2), at = [-27, -9, 9, 27];
    var order = [0, 2, 4, 6];   // the back row first
    order.forEach(function (k, j) { if (k < m) { c = Q(T[0], T[1], at[j], 15); s += mini(c[0], c[1], .62, folk(k, 'right')); } });
    s += prism(T[0], T[1] - 13, 36, 8, 13, WOOD, { sdy: 3, sw: 1.4 });
    for (i = 0; i < 3; i++) { c = Q(T[0], T[1] - 13, -22 + i * 22, 0); s += prism(c[0], c[1] - 1.4, 6, 4, 1.4, PAPER, { shadow: false, sw: 1 }) + '<path d="M' + P(Q(c[0], c[1] - 1.4, 0, -4)) + ' L' + P(Q(c[0], c[1] - 1.4, 0, 4)) + '" stroke="' + INK + '" stroke-width="0.6"/>'; }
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
    s += PRO.shade(x, y + 28, -hu, hu, -11, 11, 0, .22);
    [[-1, 1], [1, 1]].forEach(function (q) { var c = Q(x, y + 24.6, q[0] * (hu - 5), 9); s += tyre(c[0], c[1], 3.6); });
    s += prism(x, y + 6, hu, 11, 15, WOOD, { shadow: false, R: 3.4 }) + PRO.well(x, y + 21, -hu + 2.4, hu - 2.4, -8.6, 8.6, 15, 7, 2.4, '#B99A72', '#8F7656');
    s += '<g transform="' + onLeft(x, y + 6, 11) + '"><path d="M' + (-hu + 4) + ',7.6 H' + (hu - 4) + '" stroke="#A98F6C" stroke-width=".8" stroke-opacity=".8" stroke-linecap="round"/></g>';
    [-1, 1].forEach(function (e) { var c = Q(x, y + 24.6, e * (hu - 5), -11.4); s += tyre(c[0], c[1], 3.8); });
    for (var i = 0; i < sl; i++) if (i < m) { var c = Q(x, y + 6, (i - (sl - 1) / 2) * 16, 0, 12); s += prism(c[0], c[1], 5, 7, 14, [{ top: '#fff', side: '#D56157' }, { top: '#fff', side: '#84A6D1' }, { top: '#fff', side: '#B59EDC' }][i], { shadow: false, sw: 1.3 }); }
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
    var g = '<rect x="' + n(-hu + 4) + '" y="5" width="' + n(2 * hu - 8) + '" height="' + (h - 10) + '" rx="1" fill="#4A6B60" stroke="#3C574F" stroke-width="0.68"' + NS + '/>', st = o.stamp != null && o.stamp !== '';
    if (o.value != null && o.value !== '') g += ctxt(0, st ? 25 : 33.5, o.value, st ? 18 : 21, o.bad ? '#F5A298' : '#FFFFFF', 2 * hu - 14);
    if (st) g += '<rect x="-15" y="29" width="30" height="16" rx="1.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"' + NS + '/>' + txt(0, 41.6, o.stamp, 12.8, { weight: 800, max: 26 });
    s += '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>';
    // a ledge with a piece of chalk
    var l = Q(x, y + h - 5, 0, -5); s += prism(l[0], l[1], hu - 8, 2.4, 2, WOOD, { shadow: false, R: 1.2 }) + pipe(seg(Q(l[0], l[1] - 1, 8, 0), Q(l[0], l[1] - 1, 14, 0)), '#F4F6FA', 1.8);
    return wrapG('ido-bidboard', s, o);
  }
  G.bidBoard = function (x, y) { return { x: x, y: y, a: 42, t: 72, parts: [{ hu: 38, hv: 2.6, t: 52 }, { z: 69, hu: 34, hv: 10, t: 3 }] }; };

  // Bidder: a person with a numbered paddle. In this course: a thread that wants to write its value.
  // o: bid (the text on the paddle, 4 characters at most; none: the paddle is down), shirt, skin, hair, bun, glasses, face,
  //    highlight, enter, dim. (x, y) is the outline top of a Person: feet at y + 40. Outline G.bidder(x, y).
  function Bidder(o) {
    o = o || {}; var x = o.x, y = o.y, e = (o.face || 'right') === 'right' ? 1 : -1, up = o.bid != null && o.bid !== '';
    // the paddle is in the hand that acts; its sign is over the head, so that the text is never mirrored
    var s = D.Person(Object.assign({}, o, { enter: false, dim: false, hold: 'none', thing: up ? pipe('M16.4,-46 L15,-82', '#D9BE95', 3) : null }));
    if (up) { var b = [x + e * 9, y - 22]; s += '<rect x="' + n(b[0] - 19) + '" y="' + n(b[1] - 21) + '" width="38" height="22" rx="7" fill="#fff" stroke="#8F9CB4" stroke-width="1.1"/><rect x="' + n(b[0] - 17) + '" y="' + n(b[1] - 19) + '" width="34" height="18" rx="5.4" fill="none" stroke="#C3CCDA" stroke-width=".7"/>' + txt(b[0], b[1] - 5.4, o.bid, 13.4, { weight: 800, max: 31 }); }
    return wrapG('ido-bidder', s, o);
  }
  G.bidder = function (x, y) { return { x: x, y: y, a: 34, t: 38, hu: 10, hv: 10 }; };

  // PictureStack: framed pictures that lie one on the other. In this course: a stack of nodes behind one reference to its top.
  // o: list (the letters, the top one first, 3 at most), highlight, enter, dim. (x, y) is the top face of a full stack; floor
  //    at y + 52. Outline G.pictureStack(x, y).
  function PictureStack(o) {
    o = o || {}; var x = o.x, y = o.y, L = (o.list || ['A', 'B', 'C']).slice(0, 3), s = '', C = { A: '#F2CE8F', B: '#AAC5E7', C: '#B6D6A5' };
    if (o.highlight) s += ring(x, y + 52, 34, 28);
    s += prism(x, y + 48, 25, 19, 4, 'slab', { sdy: 4, sw: 1.4 });
    for (var i = L.length - 1; i >= 0; i--) {
      var ty = y + 48 - 16 * (L.length - i), m = C[L[i]] || '#CABBE3';
      s += prism(x, ty, 25, 19, 16, { top: '#FFFFFF', side: m }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(x, ty, 19) + '">' + txt(0, 12.8, L[i], 13.6, { weight: 800 }) + '</g>';
      if (i === 0) s += '<path d="' + poly([Q(x, ty, -20, -14), Q(x, ty, -20, 14), Q(x, ty, 20, 14), Q(x, ty, 20, -14)]) + '" fill="' + m + '" stroke="' + PRO.tone(m) + '" stroke-width="0.68"/><path d="' + poly([Q(x, ty, -16, 9), Q(x, ty, -2, -6), Q(x, ty, 6, 2), Q(x, ty, 16, -9), Q(x, ty, 16, 9)]) + '" fill="#fff" fill-opacity=".55" stroke="#8F9CB4" stroke-width="0.6" stroke-linejoin="round"/>';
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
    s += prism(x, y, hu, hv, h, 'green', { R: 3 });
    var g = '', i, cx, ry;
    for (i = 0; i < 6; i++) { cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26; g += '<rect x="' + n(cx - 12.4) + '" y="' + ry + '" width="24.8" height="23" rx="1.4" fill="' + (i in out ? '#4C5A78' : PAPER.top) + '" stroke="' + PRO.tone((i in out ? '#4C5A78' : PAPER.top)) + '" stroke-width="0.68"' + NS + '/>'; if (!(i in out)) g += '<rect x="' + n(cx - 7) + '" y="' + (ry + 4) + '" width="14" height="6" rx=".8" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/><path d="M' + n(cx - 5) + ',' + (ry + 16) + ' h10" stroke="' + INK + '" stroke-width="1.36" stroke-linecap="round"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    for (i = 0; i < 6; i++) if (i in out) {
      cx = -28 + (i % 3) * 28; ry = 4 + Math.floor(i / 3) * 26;
      var c = Q(x, y + ry + 7, cx, -hv - 9);
      s += prism(c[0], c[1], 12, 9, 16, { top: '#4C5A78', side: PAPER.side }, { shadow: false, sw: 1.3 });
      var k = [c[0], c[1] - 13];
      s += '<g transform="matrix(1 .5 0 1 ' + n(k[0]) + ' ' + n(k[1]) + ')"><rect x="-15" y="-7" width="30" height="20" rx="1.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + (out[i] !== '' ? txt(0, 7.6, out[i], 13, { weight: 800, max: 26 }) : '<path d="M-10,0 H10 M-10,5 H6" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.74"' + NS + '/>') + '</g>';
      s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><path d="M-5,11 h10" stroke="' + INK + '" stroke-width="1.36" stroke-linecap="round"' + NS + '/></g>';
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
    var g = '<rect x="' + n(-hu + 3.4) + '" y="4" width="' + n(2 * hu - 6.8) + '" height="' + (h - 8) + '" rx="1" fill="' + PAPER.top + '" stroke="' + (o.torn ? '#C85448' : INK) + '" stroke-width="' + (o.torn ? 2.4 : 1.1) + '"' + NS + '/>';
    R.forEach(function (t, i) {
      var nw = String(t).charAt(0) === '!', tx = nw ? String(t).slice(1) : t, ry = 6 + i * 15;
      if (nw) g += '<rect x="' + n(-hu + 5.4) + '" y="' + n(ry + .6) + '" width="' + n(2 * hu - 10.8) + '" height="13.6" rx="1.4" fill="#C5E0B6"/>';
      g += tx !== '' ? txt(0, ry + 12, tx, 12.8, { weight: 800, max: 2 * hu - 13 }) : '<path d="M' + n(-hu + 9) + ',' + n(ry + 8) + ' H' + n(hu - 9) + '" stroke="' + INK + '" stroke-opacity=".28" stroke-width="0.99" stroke-linecap="round"' + NS + '/>';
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
    s += prism(x, y, hu, hv, h, { top: '#f2eaf9', side: '#CABBE3' }, { sdy: 5, sw: 1.6 });
    var g = '<rect x="-17" y="3.4" width="34" height="20" rx="2" fill="#2F3B56" stroke="#26314A" stroke-width="0.68"' + NS + '/>' + (o.count != null && o.count !== '' ? ctxt(0, 19, o.count, 16, o.open ? '#9DDD97' : '#F9CA6B', 30) : '');
    g += '<rect rx="1.8" x="-25" y="28" width="50" height="' + (h - 28) + '" fill="' + (o.open ? '#FDE9BD' : '#578E6E') + '" stroke="' + PRO.tone((o.open ? '#FDE9BD' : '#578E6E')) + '" stroke-width="0.87"' + NS + '/>';
    if (!o.open) g += '<path d="M0,28.6 V' + h + '" stroke="#3F6B53" stroke-width="1.1"/><path d="M-20,60 h11 v13 h-11 Z M9,60 h11 v13 H9 Z" fill="none" stroke="#3F6B53" stroke-width=".8" stroke-opacity=".7" stroke-linejoin="round"/><rect x="-21" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="#8A9EB2" stroke-width="0.62"' + NS + '/><rect x="4" y="33" width="17" height="20" rx="1" fill="#cfe6f1" stroke="#8A9EB2" stroke-width="0.62"' + NS + '/><circle cx="-4" cy="61" r="2" fill="#E8B25D" stroke="#98805F" stroke-width="0.6"' + NS + '/><circle cx="4" cy="61" r="2" fill="#E8B25D" stroke="#98805F" stroke-width="0.6"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) [-25, 25].forEach(function (u) { var a = Q(x, y + 28, u, -hv), b = Q(x, y + 28, u, -hv - 18); s += '<path d="' + poly([a, b, [b[0], b[1] + h - 28], [a[0], a[1] + h - 28]]) + '" fill="#578E6E" stroke="#456B66" stroke-width="0.87" stroke-linejoin="round"/>'; });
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
    s += prism(x, y, hu, hv, 8, o.crack ? { top: '#fbe3df', side: '#EBB4AD' } : 'slab', { shadow: false, sw: 1.6 });
    var K = [Q(x, y, -hu + 2, hv - 2), Q(x, y, hu - 2, hv - 2), Q(x, y, hu - 2, -hv + 2), Q(x, y, -hu + 2, -hv + 2)];
    s += rail(K[0], K[1], 5, 13) + rail(K[3], K[0], 3, 13);
    for (i = 0; i < m; i++) { c = i < 4 ? Q(x, y, -28 + i * 19, 11) : Q(x, y, -28 + (i - 4) * 19, -9); s += mini(c[0], c[1], .72, folk(i)); }
    s += rail(K[3], K[2], 5, 13) + rail(K[1], K[2], 3, 13);
    if (o.crack) { c = Q(x, y, 0, -hv); s += '<path d="M' + P([c[0] - 14, c[1] - 6]) + ' l5,5 l-2,4 l6,4 M' + P([c[0] + 14, c[1] + 8]) + ' l4,5 l-3,3 l5,5" fill="none" stroke="#B24838" stroke-width="1.76" stroke-linejoin="round" stroke-linecap="round"/>'; }
    c = Q(x, y, hu, 0); s += '<g transform="matrix(1 -.5 0 1 ' + n(c[0] + .6) + ' ' + n(c[1] + 9) + ')"><circle r="12.6" fill="#fff" stroke="#C85448" stroke-width="3.6"/><circle r="14.4" fill="none" stroke="' + INK + '" stroke-width="0.62"/>' + txt(0, 4.8, o.limit == null ? '5' : o.limit, 13.4, { weight: 800, max: 19 }) + '</g>';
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
    s += prism(x, y, hu, 2.6, 40, WOOD, { shadow: false }) + '<g transform="' + onLeft(x, y, 2.6) + '"><rect x="' + (-hu + 2.6) + '" y="2.8" width="' + (2 * hu - 5.2) + '" height="34.2" rx="2" fill="#E3CFB2" stroke="#B99F7C" stroke-width=".7"/></g>';
    for (var i = 0; i < 8; i++) { var cx = -21 + (i % 4) * 14, cy = 11.5 + Math.floor(i / 4) * 17; g += i < m ? '<circle cx="' + cx + '" cy="' + cy + '" r="6.2" fill="' + (i > 4 ? '#D56157' : '#E8B25D') + '" stroke="' + PRO.tone((i > 4 ? '#D56157' : '#E8B25D')) + '" stroke-width="0.81"' + NS + '/><circle cx="' + cx + '" cy="' + cy + '" r="3.4" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="1"/>' : '<circle cx="' + cx + '" cy="' + cy + '" r="2" fill="#B08D62" stroke="#8B7354" stroke-width=".6"/>'; }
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
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 24) + '" rx="106" ry="53"');
    var seat = function (k) { var p = at(ang(k), 92), g = ''; if (k < N) g = mini(p[0], p[1] + 22, .84, Object.assign(folk(k), { face: Math.cos(ang(k)) > .1 ? 'left' : 'right' })); else g = cyl(p[0], p[1] + 12, 10, 12, WOOD, { sw: 1.3 }); return g; };
    [0, 1, 4].forEach(function (k) { s += seat(k); });
    s += cyl(x, y + 5, 9, 18, 'slab', { sw: 1.3 }) + cyl(x, y, R, 6, WOOD, {}) + '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + (R - 4) + '" ry="' + (R / 2 - 2) + '" fill="none" stroke="#C9AE88" stroke-width=".9" stroke-opacity=".7"/>';
    for (i = 0; i < 5; i++) {
      var b = at(ang(i), 54), on = eat.indexOf(i) >= 0;
      s += el(b[0] + 1, b[1] + 3.6, 6.4, 2.4, 'rgba(27,43,77,.14)', 0) + vol('M' + P([b[0] - 8, b[1] - 4]) + ' q1,8.4 8,8.4 t8,-8.4 Z', on ? '#B6D6A5' : '#93B6DC', .8) + '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 4) + '" rx="8" ry="3.8" fill="' + (on ? '#EFD28A' : '#fff') + '" stroke="' + PRO.tone((on ? '#EFD28A' : '#fff')) + '" stroke-width="0.74"/>';
      if (on) s += '<path d="M' + P([b[0] - 2, b[1] - 10]) + ' q-3,-4 0,-7 M' + P([b[0] + 3, b[1] - 10]) + ' q-3,-4 0,-7" fill="none" stroke="#8d8894" stroke-width="1.2" stroke-linecap="round"/>';
    }
    for (i = 0; i < 5; i++) {
      // chopstick i lies between person i - 1 and person i; in a hand it moves to that person and takes the colour
      var w = hold[i], a0 = ang(i - .5), a1 = w == null ? a0 : ang(w) + (w === i ? -.36 : .36), p1 = at(a1, w == null ? 69 : 72, w == null ? 1 : 7), p2 = at(a1, w == null ? 49 : 46, w == null ? 1 : 18);
      s += pipe(seg(p1, p2), w == null ? '#C08E5E' : '#D56157', 2.4);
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
    if (o.clerk !== false) { var c = Q(x, y + 28, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
      if (o.sleep) s += ctxt(c[0] + 19, c[1] - 22, 'z', 14, '#6992CF') + ctxt(c[0] + 27, c[1] - 32, 'z', 17, '#6992CF'); }
    s += prism(x, y, hu, hv, 28, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y - 2, hu + 2, hv + 2, 3, PAPER, { shadow: false, sw: 1.4 });
    if (o.sign != null && o.sign !== '') s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 4) + '" y="5.4" width="' + n(2 * hu - 8) + '" height="18" rx="1.6" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#B24838' : INK) + '" stroke-width="1.04"' + NS + '/>' + txt(0, 19, o.sign, 13, { weight: 800, max: 2 * hu - 13 }) + '</g>';
    return wrapG('ido-servicedesk', s, o);
  }
  G.serviceDesk = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 34, hv: 16 }; };

  // ---- the lighthouse of exec-05 ----
  // Lighthouse: a tower with a lamp and a fog horn. In this course: a repeating task that a ScheduledExecutorService runs; one
  // signal of the horn is one run.
  // o: horn ('quiet' default | 'sound': waves | 'stuck': a red horn with a cross), lamp (false: the lamp is off), highlight, enter,
  //    dim. (x, y) is the centre of the roof; floor at y + 92. Outline G.lighthouse(x, y).
  function Lighthouse(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 92, s = '', st = o.horn || 'quiet', RED = { top: '#E58F85', side: '#CA6155' };
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="42" ry="21"');
    s += cyl(x, F - 8, 30, 8, { top: '#d9d3cb', side: '#aaa296' }, { sw: 1.5 });
    s += cyl(x, F - 28, 20, 20, PAPER, { shadow: false, sw: 1.5 }) + cyl(x, F - 44, 18, 16, RED, { shadow: false, sw: 1.5 }) + cyl(x, F - 60, 16, 16, PAPER, { shadow: false, sw: 1.5 });
    s += '<path d="M' + P([x - 5, F - 10.6]) + ' v-13 q5,-6 10,0 v13 Z" fill="#578E6E" stroke="#456B66" stroke-width="0.81" stroke-linejoin="round"/>';
    s += cyl(x, F - 64, 21, 4, 'slab', { shadow: false, sw: 1.4 });
    s += cyl(x, F - 80, 11, 16, o.lamp === false ? { top: '#8d8894', side: '#6f6a78' } : { top: '#FEF3C7', side: '#FBD978' }, { shadow: false, sw: 1.4 });
    s += vol('M' + P([x - 14, F - 80]) + ' Q' + P([x - 12, F - 89]) + ' ' + P([x, F - 95]) + ' Q' + P([x + 12, F - 89]) + ' ' + P([x + 14, F - 80]) + ' A14,6 0 0 1 ' + P([x - 14, F - 80]) + ' Z', '#CA6155', .9) + '<circle cx="' + n(x) + '" cy="' + n(F - 95) + '" r="1.8" fill="#CA6155"' + LN('#CA6155', .7) + '/><path d="M' + P([x - 5, F - 66]) + ' v-12 M' + P([x + 4, F - 65.6]) + ' v-12" stroke="#B9A15E" stroke-width=".9" stroke-opacity=".7"/><rect x="' + n(x - 3) + '" y="' + n(F - 52) + '" width="6" height="8" rx="2.6" fill="#A9C3DE"' + LN('#A9C3DE', .7) + '/>';
    // the horn on the balcony, at the right
    var hx = x + 16, hy = F - 72, c = st === 'stuck' ? '#D56157' : '#E8B25D';
    s += pipe('M' + P([hx, hy + 7]) + ' V' + n(hy + 1), '#8792A8', 2) + '<path d="M' + P([hx - 5, hy - 2.4]) + ' Q' + P([hx + 6, hy - 3]) + ' ' + P([hx + 12, hy - 8]) + ' V' + n(hy + 8) + ' Q' + P([hx + 6, hy + 3]) + ' ' + P([hx - 5, hy + 2.4]) + ' Z" fill="' + c + '"' + LN(c, .9) + '/>' + el(hx + 12, hy, 3.2, 8, mix(c, '#FFFFFF', .35), .8) + el(hx + 12.2, hy, 2, 5.4, mix(c, '#2B3A5C', .45), 0);
    if (st === 'sound') [0, 1, 2].forEach(function (i) { s += '<path d="M' + P([hx + 20 + i * 7, hy - 6 - i * 3]) + ' q' + (6 + i) + ',' + (6 + i * 3) + ' 0,' + (12 + i * 6) + '" fill="none" stroke="#C0784B" stroke-width="2.6" stroke-linecap="round"/>'; });
    if (st === 'stuck') s += '<path d="M' + P([hx + 20, hy - 5]) + ' l10,10 m0,-10 l-10,10" fill="none" stroke="#C85448" stroke-width="3" stroke-linecap="round"/>';
    return wrapG('ido-lighthouse', s, o);
  }
  G.lighthouse = function (x, y) { return { x: x, y: y, a: 40, t: 92, hu: 21, hv: 21 }; };

  // a shape from points on the floor plane, h high, with its top at z: only the faces to the front get a side
  function slabOf(x, y, pts, h, top, side) {
    var T = pts.map(function (q) { return Q(x, y, q[0], q[1]); }), s = '';
    T.forEach(function (a, i) { var b = T[(i + 1) % T.length]; if (b[0] < a[0]) return; s += '<path d="' + poly([a, b, [b[0], b[1] + h], [a[0], a[1] + h]]) + '" fill="' + side + '" stroke="' + PRO.tone(side) + '" stroke-width="0.87" stroke-linejoin="round"/>'; });
    return s + '<path d="' + poly(T) + '" fill="' + top + '" stroke="' + PRO.tone(top) + '" stroke-width="0.93" stroke-linejoin="round"/>';
  }
  // Ship: a small ship on the water, long along U, with its bow at the front. In this course: the code that depends on a
  // signal (a bank that waits for a heartbeat), or a thing that arrives one time.
  // o: mat ({top, side} of the hull, default blue), load (true: boxes on the deck), highlight, enter, dim.
  // (x, y) is the outline top; the water is at y + 40. Outline G.ship(x, y).
  function Ship(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', m = o.mat || { top: '#AAC9E9', side: '#668EBF' };
    if (o.highlight) s += ring(x, F, 35, 22);
    s += water(x, F, 29, 16, [[-13, -12], [11, -12.5], [-17, 11], [16, 11]]);
    var B = body3(m); s += hull(x, F, -23, 26, 9.6, 12, { t: B.t, m: B.m, d: B.d }, { deck: mix(B.t, '#FFFFFF', .35) });
    var c = Q(x, F - 24, -9, 0); s += prism(c[0], c[1], 9, 5.6, 11, PAPER, { shadow: false });
    s += '<g transform="' + onLeft(c[0], c[1], 5.6) + '"><circle cx="-4.6" cy="5.6" r="2.2" fill="#90C1D5" stroke="#6688A2" stroke-width="0.62"/><circle cx="4" cy="5.6" r="2.2" fill="#90C1D5" stroke="#6688A2" stroke-width="0.62"/></g>';
    c = Q(x, F - 24, -12, 1); s += cyl(c[0], c[1] - 10, 4, 10, { top: '#E58F85', side: '#CA6155' }, { in: '#6B4A48' });
    if (o.load) [[7, 3], [7, -4]].forEach(function (q) { var b = Q(x, F - 12, q[0], q[1]); s += prism(b[0], b[1] - 8, 4.6, 3.2, 8, WOOD, { shadow: false, sw: 1.1 }); });
    return wrapG('ido-ship', s, o);
  }
  G.ship = function (x, y) { return { x: x, y: y, a: 45, t: 40, hu: 29, hv: 16 }; };

  // ---- the piano shop of exec-06 ----
  // Piano: an upright piano with a price label on its top. In this course: a CompletableFuture; the label is its value.
  // o: label (6 characters at most; none: the label is empty), tone ('wait': yellow, 'ok': green, 'bad': red), mat, highlight, enter,
  //    dim. (x, y) is the top edge of the label; the top of the piano is at y + 24, the floor at y + 70. Outline G.piano(x, y).
  function Piano(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 70, s = '', hu = 30, hv = 9, m = o.mat || { top: '#B98A6A', side: '#94654A' }, g = '';
    if (o.highlight) s += ring(x, F, hu + 8, hv + 13);
    s += prism(x, F - 46, hu, hv, 46, m, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, F - 46, hv) + '"><rect x="-25" y="5" width="50" height="13" rx="1.4" fill="#AC7D5E" stroke="#7E5742" stroke-width="0.6"' + NS + '/><rect x="-25" y="32" width="50" height="10" rx="1.4" fill="#AC7D5E" stroke="#7E5742" stroke-width="0.6"' + NS + '/></g>';
    var c = Q(x, F - 24, 0, -hv - 5); s += prism(c[0], c[1], hu, 6, 5, m, { shadow: false, sw: 1.3 });
    [-1, 1].forEach(function (e) { var q = Q(x, F - 19, e * (hu - 3), -hv - 8); s += prism(q[0], q[1], 2, 2, 19, m, { shadow: false, sw: 1.1 }); });
    for (var i = 0; i < 13; i++) g += '<rect rx="0.8" x="' + n(-26 + i * 4) + '" y="-4.4" width="4" height="8.8" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/>';
    for (i = 0; i < 12; i++) if (i % 7 !== 2 && i % 7 !== 6) g += '<rect rx="0.56" x="' + n(-23.4 + i * 4) + '" y="-.4" width="2.8" height="5" fill="' + TXT + '"/>';
    s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    var f = { wait: '#FDE9B1', ok: '#D4EBC7', bad: '#f8d5cf' }[o.tone] || '#fff', k = Q(x, y, 0, 2);
    s += prism(k[0], k[1], 25, 1.4, 22, { top: '#fff', side: '#D9DFEA' }, { shadow: false, sw: 1.3 });
    s += '<g transform="' + onLeft(k[0], k[1], 1.4) + '"><rect x="-23.6" y="1.8" width="47.2" height="18.6" rx="1.4" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width="0.62"' + NS + '/>' + (o.label ? txt(0, 16, o.label, 13.4, { weight: 800, max: 42 }) : '<path d="M-14,11.4 H14" stroke="' + INK + '" stroke-opacity=".3" stroke-width="1.12" stroke-linecap="round"' + NS + '/>') + '</g>';
    return wrapG('ido-piano', s, o);
  }
  G.piano = function (x, y) { return { x: x, y: y, a: 42, t: 70, hu: 32, hv: 21 }; };

  // ---- the summer camp of exec-07 ----
  // CampFire: a fire with stones and a grill. In this course: the first step of a pipeline, which can throw.
  // o: meat ('ok' default | 'burnt': black, with smoke | 'none'), highlight, enter, dim. (x, y) is the grill, in the middle; floor at
  //    y + 30. Outline G.campFire(x, y).
  function CampFire(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, s = '', st = o.meat || 'ok', i, a;
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(F) + '" rx="44" ry="22"');
    s += gs(x, F + 2, 35, 17) + el(x, F, 30, 15, '#A3988B', .7) + el(x, F + 1, 22, 10, '#857A70', 0);
    var stone = function (k) { a = k * Math.PI / 5; var c = k % 2 ? '#CFC9C1' : '#B4BECF', q = [x + 29 * Math.cos(a), F - 2 + 14.5 * Math.sin(a)], e = k % 3 - 1; return vol('M' + P([q[0] - 7, q[1] + 1]) + ' q-.4,-' + n(5 + e * .6) + ' 4.4,-' + n(6.2 + e * .5) + ' q5.6,-1.2 8.4,2 q2.6,3.4 .8,6.6 q-2.4,3 -7,2.8 q-6,0 -6.6,-' + n(5.2 - e) + ' Z', c, .8); };
    for (i = 5; i < 10; i++) s += stone(i);
    s += '<path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="' + PRO.tone('#A47253') + '" stroke-width="6.7" stroke-linecap="round"/><path d="M' + P([x - 15, F + 3]) + ' L' + P([x + 14, F - 5]) + ' M' + P([x - 13, F - 6]) + ' L' + P([x + 15, F + 4]) + '" stroke="#A47253" stroke-width="5.4" stroke-linecap="round"/>';
    s += '<path d="M' + P([x - 13, F - 2]) + ' q-3,-12 5,-19 q1,6 4,7 q0,-9 6,-13 q1,9 6,12 q2,-3 2,-5 q6,9 1,18 q-11,5 -24,0 Z" fill="#EBA863" stroke="#C97F3D" stroke-width="0.8" stroke-linejoin="round"/><path d="M' + P([x - 6, F - 1]) + ' q-2,-9 4,-12 q1,4 4,4 q4,4 1,8 q-4.4,2 -9,0 Z" fill="#FBDD93"/>';
    for (i = 0; i < 5; i++) s += stone(i);
    // the grill: two posts, a ring and its bars
    s += pipe('M' + P([x - 25, F - 2]) + ' V' + n(y) + ' M' + P([x + 25, F - 2]) + ' V' + n(y), '#8792A8', 2.2);
    var bars = ''; [-18, -9, 0, 9, 18].forEach(function (d) { var h = 13.5 * Math.sqrt(1 - d * d / 729); bars += 'M' + P([x + d, y - h]) + ' V' + n(y + h) + ' '; });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="27" ry="13.5" fill="#E9EDF3" fill-opacity=".45"/>' + pipe(bars, '#A9B4C8', 1.1) + pipe('M' + P([x - 27, y]) + ' A27,13.5 0 1 1 ' + P([x + 27, y]) + ' A27,13.5 0 1 1 ' + P([x - 27, y]), '#8792A8', 2.2);
    if (st !== 'none') s += '<path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" transform="translate(0 3)" fill="' + (st === 'burnt' ? '#33302F' : '#8E5544') + '"/><path d="M' + P([x - 14, y - 1]) + ' q2,-9 13,-8 q12,0 14,6 q1,7 -10,7 q-16,2 -17,-5 Z" fill="' + (st === 'burnt' ? '#57504D' : '#AD6652') + '" stroke="' + PRO.tone((st === 'burnt' ? '#57504D' : '#AD6652')) + '" stroke-width="0.87"/>' + (st === 'burnt' ? '' : '<ellipse cx="' + n(x + 5) + '" cy="' + n(y - 3) + '" rx="4" ry="2.2" fill="#f3d9c4" stroke="#9F9698" stroke-width="0.6"/>');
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
    var COL = [{ top: '#cfe3f6', side: '#93B6DC' }, { top: '#f6d9c0', side: '#DBA77F' }, { top: '#D4EBC7', side: '#99BE85' }, { top: '#e6dcf6', side: '#B59EDC' }, { top: '#FDE9B1', side: '#E8B25D' }];
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 13);
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, -14, 0);
    L.forEach(function (h, i) { z += h; s += prism(c[0], c[1] - z, 11, 8, h, COL[i % 5], { shadow: false, sw: 1.2 }); });
    if (o.work) { c = Q(x, y, 15, -1); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-10" y="-8" width="9" height="13" rx="1" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><rect x="2" y="-7" width="9" height="13" rx="1" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><path d="M-8,-4.5 h5 M-8,-1.5 h5 M4,-3.5 h5 M4,-.5 h5" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.62"/></g>'; }
    return wrapG('ido-counttable', s, o);
  }
  G.countTable = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 34, hv: 16 }; };

  // BallotBox: a box with a slot and a vote that goes in. In this course: the data that a job splits.
  // o: big (true: a large heap of votes lies next to the slot), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at
  //    y + 32. Outline G.ballotBox(x, y).
  function BallotBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = o.big ? 24 : 15, hv = o.big ? 18 : 13, h = 32, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, o.mat || { top: '#cfe3f6', side: '#84A9D1' }, { sdy: 4, sw: 1.5 });
    s += '<path d="' + poly([Q(x, y, -9, -1.8), Q(x, y, -9, 1.8), Q(x, y, 9, 1.8), Q(x, y, 9, -1.8)]) + '" fill="#36425C" stroke="#313F5B" stroke-width="0.62"/>';
    s += '<path d="' + poly([Q(x, y, -6, 0), Q(x, y, 6, 0), Q(x, y, 6, 0, 15), Q(x, y, -6, 0, 15)]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-10" y="8" width="20" height="17" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/><path d="M-5,16.4 l3.6,4 l7,-8.4" fill="none" stroke="#51975C" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"' + NS + '/></g>';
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
    s += prism(x, y, hu, hv, h, PAPER, { R: 3.6 });
    g = '<path d="M' + (-hu + 3) + ',12 H' + (hu - 4.4) + ' M' + (-hu + 3) + ',44 H' + (hu - 4.4) + '" stroke="#A9B4C8" stroke-width=".8" stroke-linecap="round"/><rect x="-15.6" y="3.4" width="11" height="5" rx="1.2" fill="#cfe6f1" stroke="#8A9EB2" stroke-width="0.6"' + NS + '/><circle cx="4.6" cy="6" r="2" fill="' + (st === 'bad' ? '#D56157' : '#A6D097') + '" stroke="' + PRO.tone((st === 'bad' ? '#D56157' : '#A6D097')) + '" stroke-width="0.6"' + NS + '/><circle cx="11.4" cy="6" r="2" fill="#E8B25D" stroke="#98805F" stroke-width="0.6"' + NS + '/>';
    g += '<circle cx="-.6" cy="28.4" r="13.4" fill="#cdd5df" stroke="#8994A8" stroke-width="0.93"' + NS + '/><circle cx="-.6" cy="28.4" r="10.2" fill="' + (st === 'off' ? '#7F92B2' : '#eaf6fb') + '" stroke="' + PRO.tone((st === 'off' ? '#7F92B2' : '#eaf6fb')) + '" stroke-width="0.74"' + NS + '/>';
    if (st !== 'off') g += '<path d="M-10.2,29.5 q5,-4 10,0 t10.2,0 a10.4,10.4 0 0 1 -20.2,0 Z" fill="' + (st === 'bad' ? '#E08F86' : '#92C1DE') + '"/><path d="M-4,33 l3,-4 l4,3 l3,-2 l-1,6 h-8 Z" fill="' + (st === 'bad' ? '#B24838' : '#fff') + '" stroke="' + PRO.tone((st === 'bad' ? '#B24838' : '#fff')) + '" stroke-width="0.6"' + NS + '/>';
    g += '<path d="M-7.6,24 q2,-4 6,-4.8" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.6" stroke-linecap="round"/><path d="M12.4,26.4 v4" stroke="#7D8CA8" stroke-width="1.8" stroke-linecap="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-washer', s, o);
  }
  G.washer = function (x, y) { return { x: x, y: y, a: 38, t: 48, hu: 20, hv: 16 }; };

  // Basket: a laundry basket with shirts and an order ticket. In this course: one task with its context (the request id).
  // o: tag (6 characters at most), bad (true: the ticket is red), empty (true: no shirts), n (more baskets behind it: 0 to 2),
  //    highlight, enter, dim. (x, y) is the centre of the rim; floor at y + 26. Outline G.basket(x, y).
  function Basket(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 27) + '" rx="' + (o.n ? 46 : 34) + '" ry="' + (o.n ? 23 : 17) + '"');
    var one = function (bx, by) {
      var g = gs(bx, by + 27, 22, 10);
      if (!o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#B99A72" stroke="#8B7354" stroke-width="0.87"/><path d="M' + P([bx - 18, by]) + ' q1,-15 11,-13 q5,-7 12,-1 q12,0 13,14 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.81" stroke-linejoin="round"/><path d="M' + P([bx - 8, by - 12]) + ' q3,6 10,4 M' + P([bx + 6, by - 12]) + ' q0,7 6,10" fill="none" stroke="' + INK + '" stroke-opacity=".45" stroke-width="0.68"/>';
      g += vol('M' + P([bx - 22, by]) + ' L' + P([bx - 17, by + 25]) + ' A17,7 0 0 0 ' + P([bx + 17, by + 25]) + ' L' + P([bx + 22, by]) + ' A22,9 0 0 1 ' + P([bx - 22, by]) + ' Z', '#E3C596', .9);
      // the slats, two bands and the rim
      g += '<path d="' + [-15, -7.6, 0, 7.6, 15].map(function (d) { var e = Math.sqrt(1 - d * d / 484) * 9; return seg([bx + d, by + e + 2], [bx + d * .78, by + 24.6 + e * .72]); }).join(' ') + '" stroke="#B48B5A" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/>';
      g += '<path d="M' + P([bx - 20, by + 8.6]) + ' A20,8.4 0 0 0 ' + P([bx + 20, by + 8.6]) + ' M' + P([bx - 18.2, by + 17.4]) + ' A18.2,7.6 0 0 0 ' + P([bx + 18.2, by + 17.4]) + '" fill="none" stroke="#B9905E" stroke-width="2.4"/>' + pipe('M' + P([bx - 21.6, by + .8]) + ' A22,9 0 0 0 ' + P([bx + 21.6, by + .8]), '#D9B47E', 2);
      if (o.empty) g += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="22" ry="9" fill="#B99A72" stroke="#8B7354" stroke-width="0.87"/>';
      return g;
    };
    for (i = Math.min(2, o.n || 0); i > 0; i--) s += one(x + i * 20, y - i * 5);
    s += one(x, y);
    if (o.tag) s += '<rect x="' + n(x - 25) + '" y="' + n(y + 6) + '" width="50" height="18" rx="2.4" fill="' + (o.bad ? '#f8d5cf' : '#fff') + '" stroke="' + (o.bad ? '#B24838' : INK) + '" stroke-width="1.12"/>' + txt(x, y + 19.6, o.tag, 13, { weight: 800, max: 44 });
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
    if (o.person !== false) { c = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 1, 0);
    s += prism(c[0], c[1] - 6, 14, 9, 6, { top: '#A3B4D0', side: '#7388AD' }, { shadow: false });
    c = [c[0], c[1] - 6];
    s += prism(Q(c[0], c[1], 0, 4)[0], Q(c[0], c[1], 0, 4)[1] - 7, 15, 3.4, 7, { top: '#A3B4D0', side: '#7388AD' }, { shadow: false });
    for (i = 0; i < 8; i++) { var k = Q(c[0], c[1], -9 + (i % 4) * 6, i < 4 ? -2.4 : -6); s += '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1]) + '" rx="2" ry="1.2" fill="#fff" stroke="#5F7498" stroke-width=".4"/>'; }
    var p = Q(c[0], c[1] - 7, 0, 4), g = '<path d="' + (o.torn ? 'M-11,0 V-19 l4,4 l4,-6 l5,7 l4,-5 l5,4 V0 Z' : 'M-11,0 V-23.4 Q-11,-25 -9.4,-25 H9.4 Q11,-25 11,-23.4 V0 Z') + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.81" stroke-linejoin="round"' + NS + '/>';
    for (i = 0; i < Math.min(4, L); i++) g += '<path d="M-7.5,' + (-4.6 - i * 4.4) + ' h' + [15, 12, 15, 10][i] + '" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.93"' + NS + '/>';
    s += '<g transform="' + onLeft(p[0], p[1], 0) + '">' + g + '</g>';
    return wrapG('ido-typist', s, o);
  }
  G.typist = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 30, hv: 18 }; };

  // FloorLamp: a lamp on a long foot. In this course: the code that runs at each end, such as onCompletion or finally.
  // o: on (default true), highlight, enter, dim. (x, y) is the centre of the shade; floor at y + 46. Outline G.floorLamp(x, y).
  function FloorLamp(o) {
    o = o || {}; var x = o.x, y = o.y, on = o.on !== false, s = '';
    if (o.highlight) s += ring(x, y + 46, 20, 20);
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="38" ry="19" fill="#FDE9B1" opacity=".55"/>';
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="26" ry="13" fill="#FFF4D2" opacity=".8"/>';
    s += cyl(x, y + 42, 11, 4, { top: '#A9B4C8', side: '#7E8CA8' }) + pipe('M' + P([x, y + 41]) + ' V' + n(y + 8), '#A9B4C8', 2.6);
    if (on) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 10) + '" rx="14" ry="6" fill="#FEF3C7" stroke="#A5A59A" stroke-width="0.62"/>';
    s += vol('M' + P([x - 10, y - 12]) + ' L' + P([x - 19, y + 8]) + ' Q' + P([x - 19.4, y + 9.4]) + ' ' + P([x - 18, y + 10]) + ' A19,7.6 0 0 0 ' + P([x + 18, y + 10]) + ' Q' + P([x + 19.4, y + 9.4]) + ' ' + P([x + 19, y + 8]) + ' L' + P([x + 10, y - 12]) + ' A10,4 0 0 0 ' + P([x - 10, y - 12]) + ' Z', on ? '#F6D079' : '#AEB7C6', .9) + '<ellipse cx="' + n(x) + '" cy="' + n(y - 12) + '" rx="10" ry="4" fill="' + (on ? '#FEF3C7' : '#7d848e') + '" stroke="' + PRO.tone((on ? '#FEF3C7' : '#7d848e')) + '" stroke-width="0.81"/>';
    return wrapG('ido-floorlamp', s, o);
  }
  G.floorLamp = function (x, y) { return { x: x, y: y, a: 24, t: 48, hu: 13, hv: 13 }; };

  // ---- the beach of co-08 ----
  // BeachFlag: a flag on a mast that stands in the sand. In this course: a StateFlow, which has one value at each point in time.
  // o: color ('yellow' default | 'green' | 'red' | 'blue'), box (true: the rope is in a locked box: a read-only type for callers), highlight,
  //    enter, dim. (x, y) is the top of the mast; floor at y + 86. Outline G.beachFlag(x, y).
  function BeachFlag(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = { yellow: ['#FAD579', '#DAAB4E'], green: ['#98CE93', '#5C985F'], red: ['#E38176', '#B24838'], blue: ['#A0C4EA', '#5C85BC'] }[o.color || 'yellow'];
    if (o.highlight) s += ring(x, y + 86, 26, 26);
    // a low heap of sand, the mast with a knob, the rope, the flag with its folds
    s += gs(x, y + 87, 27, 12.6) + vol('M' + P([x - 27, y + 86]) + ' Q' + P([x - 25, y + 81]) + ' ' + P([x - 14, y + 78.6]) + ' Q' + P([x, y + 74]) + ' ' + P([x + 14, y + 78.6]) + ' Q' + P([x + 25, y + 81]) + ' ' + P([x + 27, y + 86]) + ' A27,13 0 0 1 ' + P([x - 27, y + 86]) + ' Z', '#EBD6A9', .8) + '<path d="M' + P([x - 15, y + 89]) + ' h1 M' + P([x - 8, y + 93]) + ' h1 M' + P([x + 9, y + 91]) + ' h1 M' + P([x + 16, y + 86]) + ' h1 M' + P([x - 18, y + 84]) + ' h1" stroke="#B9A172" stroke-width="1.3" stroke-linecap="round"/>';
    s += pipe('M' + P([x, y + 82]) + ' V' + n(y + 1), '#DDE3EC', 3) + '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="2.4" fill="#E8B25D"' + LN('#E8B25D', .7) + '/><path d="M' + P([x + 3.6, y + 74]) + ' V' + n(y + 6) + '" stroke="#8F9CB4" stroke-width=".7"/>';
    var gr = PRO.across([[0, mix(c[0], c[1], .35)], [.22, mix(c[0], '#FFFFFF', .2)], [.5, mix(c[0], c[1], .45)], [.74, mix(c[0], '#FFFFFF', .12)], [1, mix(c[0], c[1], .3)]]);
    s += '<defs>' + gr.d + '</defs><path d="M' + P([x + 2, y + 5]) + ' q0,-2 2,-2.6 q10,-3.4 20,1.4 q9,4 18,1.6 q2,-.6 2,1.4 v22 q0,2 -2,2.4 q-9,3 -18,-1.2 q-10,-4.4 -20,-1.4 q-2,.6 -2,-1.4 Z" fill="url(#' + gr.id + ')" stroke="' + PRO.tone(c[1]) + '" stroke-width=".9" stroke-linejoin="round"/>';
    if (o.box) { s += prism(x, y + 54, 8, 6, 14, { top: '#7C8AA6', side: '#5A6884' }, { shadow: false }); s += '<g transform="' + onLeft(x, y + 54, 6) + '"><path d="M-3,6 v-2 a3,3 0 0 1 6,0 v2" fill="none" stroke="#FAD579" stroke-width="1.28"' + NS + '/><rect x="-4" y="5.6" width="8" height="5.6" rx="1" fill="#FAD579"/></g>'; }
    return wrapG('ido-beachflag', s, o);
  }
  G.beachFlag = function (x, y) { return { x: x + 6, y: y, a: 34, t: 88, hu: 18, hv: 18 }; };

  // Horn: a loudspeaker on a post. In this course: a SharedFlow, which gives an event to the listeners of that time.
  // o: on (true: sound comes out), highlight, enter, dim. (x, y) is the top; floor at y + 60. Outline G.horn(x, y).
  function Horn(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', C = '#E8A381';
    if (o.highlight) s += ring(x, y + 60, 20, 20);
    s += gs(x, y + 60, 12, 6) + cyl(x, y + 56, 12, 4, { top: '#A9B4C8', side: '#7E8CA8' }) + pipe('M' + P([x + 3, y + 55.6]) + ' V' + n(y + 18), '#A9B4C8', 3);
    // the driver at the back, the cone, its round edge and the dark middle
    s += vol('M' + P([x + 11, y + 6]) + ' H' + n(x + 19) + ' Q' + P([x + 22.4, y + 6]) + ' ' + P([x + 22.4, y + 9.4]) + ' V' + n(y + 18.6) + ' Q' + P([x + 22.4, y + 22]) + ' ' + P([x + 19, y + 22]) + ' H' + n(x + 11) + ' Z', '#7E8CA8', .9) + '<path d="M' + P([x + 17, y + 8.6]) + ' V' + n(y + 19.4) + ' M' + P([x + 14.6, y + 8.6]) + ' V' + n(y + 19.4) + '" stroke="#5A6884" stroke-width=".9" stroke-linecap="round"/>';
    var g = PRO.lin(0, 0, [[0, mix(C, '#FFFFFF', .4)], [.45, C], [1, mix(C, '#2B3A5C', .24)]], y - 2, y + 30);
    s += '<defs>' + g.d + '</defs><path d="M' + P([x + 12, y + 8]) + ' Q' + P([x - 2, y + 6]) + ' ' + P([x - 12, y - 2]) + ' V' + n(y + 30) + ' Q' + P([x - 2, y + 22]) + ' ' + P([x + 12, y + 20]) + ' Z" fill="url(#' + g.id + ')"' + LN(C, .9) + '/>';
    s += el(x - 12, y + 14, 6.8, 16.6, '#F7D2B9', .9) + el(x - 11.6, y + 14, 5, 13.2, '#D28E6E', 0) + el(x - 10.6, y + 14, 3, 8, '#A9694E', 0) + el(x - 10.8, y + 14, 1.7, 4, '#F0C08E', .6);
    if (o.on) s += '<path d="M' + P([x - 23, y + 4]) + ' q-6,10 0,20 M' + P([x - 30, y - 2]) + ' q-9,16 0,32" fill="none" stroke="#D47D46" stroke-width="2.2" stroke-linecap="round"/>';
    return wrapG('ido-horn', s, o);
  }
  G.horn = function (x, y) { return { x: x, y: y, a: 34, t: 62, hu: 16, hv: 14 }; };

  // Visitor: the person of the object Person, with an outline that is taller, so a name "over" it is clear of the head. In this
  // course: a thread or a coroutine at the back of the drawing.
  // o: all the options of Person, and cap (a colour: a cap on the head). (x, y) is as in Person. Outline G.visitor(x, y).
  function Visitor(o) {
    o = o || {}; var k = {}, q;
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'cap') k[q] = o[q];
    if (o.cap) { k.hat = 'cap'; k.hatC = o.cap; }
    return wrapG('ido-visitor', D.Person(k), o);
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
    s += prism(x, y, hu, hv, 24, o.mat || WOOD, {});
    // a round hole for each bunch, and the slats of the front
    for (i = 0; i < m; i++) { c = Q(x, y, -hu + (i + .5) * w, 0); s += el(c[0], c[1], 8.4, 4.2, '#A98B68', .7) + '<path d="M' + P([c[0] - 8, c[1] + .4]) + ' A8.2,4 0 0 1 ' + P([c[0] + 8, c[1] + .4]) + ' A8.4,2.6 0 0 0 ' + P([c[0] - 8, c[1] + .4]) + ' Z" fill="#7F6850" fill-opacity=".7"/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-21.6,8.4 H21.6 M-21.6,15.4 H21.6" stroke="#A98F6C" stroke-width=".9" stroke-opacity=".75" stroke-linecap="round"/></g>';
    for (i = 0; i < Math.min(m, o.full || 0); i++) { c = Q(x, y, -hu + (i + .5) * w, 0); s += bunch(c[0], c[1], i); }
    if (o.closed) s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-17" y="4" width="34" height="16" rx="1.6" fill="#fff" stroke="#B24838" stroke-width="1.12"' + NS + '/>' + txt(0, 16.6, 'end', 13, { weight: 800 }) + '</g>';
    return wrapG('ido-flowershelf', s, o);
  }
  function bunch(x, y, i) {
    var C = [['#E38176', '#FAD579'], ['#EFABC7', '#fff'], ['#B59EDC', '#FAD579'], ['#FAD579', '#E38176']][i % 4], s = '<path d="M' + P([x - 6, y - 9]) + ' L' + P([x - 3.6, y + 2]) + ' H' + n(x + 3.6) + ' L' + P([x + 6, y - 9]) + ' Z" fill="#79AC6E" stroke="#597C66" stroke-width="0.74" stroke-linejoin="round"/>';
    [[-6.6, -12], [6.6, -12], [0, -17], [0, -10.4]].forEach(function (q, k) { s += '<circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="4.8" fill="' + C[k % 2 && k > 1 ? 1 : 0] + '" stroke="' + PRO.tone(C[k % 2 && k > 1 ? 1 : 0]) + '" stroke-width="0.74"/><circle cx="' + n(x + q[0]) + '" cy="' + n(y + q[1]) + '" r="1.5" fill="' + (k === 3 ? C[0] : '#FDE9B1') + '"/>'; });
    return s;
  }
  G.flowerShelf = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 28, hv: 14 }; };

  // Van: a delivery van with its side to the front. In this course: the caller that waits for the end of a loop, or for a full result.
  // o: load (true: flowers stand on its roof rack), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 40.
  //    Outline G.van(x, y).
  function Van(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, B = body3(o.mat || { top: '#e6f0fb', side: '#A0C4EA' }), g = '', hv = 14;
    if (o.highlight) s += ring(x, F, 42, 22);
    s += PRO.shade(x, F, -30, 36, -hv, hv, 0, .3);
    s += sweep(x, F, 'v', [[-30, 5, 2.4], [35, 5, 2.4], [35, 17, 4], [29, 21.4, 3], [22, 39, 5], [-30, 40, 4]], -hv, hv, B);
    // the windscreen, the lamps and the bumper
    s += '<path d="' + PRO.poly([Q(x, F, 28.4, -hv + 2.6, 23), Q(x, F, 28.4, hv - 2.6, 23), Q(x, F, 23, hv - 3, 36.8), Q(x, F, 23, -hv + 3, 36.8)], 2) + '" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7"/><g transform="' + V1(x, F, 35, 17) + '"><rect x="-10.6" y="2.6" width="4.4" height="3" rx="1.4" fill="#FCE9B0"' + LN(B.d, .6) + '/><rect x="6.2" y="2.6" width="4.4" height="3" rx="1.4" fill="#FCE9B0"' + LN(B.d, .6) + '/><path d="M-9,8.6 H9" stroke="' + mix(B.d, '#2B3A5C', .3) + '" stroke-width="2" stroke-linecap="round"/></g>';
    // the side: a sign with a flower, a window, the line of the door
    g = '<rect x="-26" y="6" width="31" height="15" rx="2.4" fill="#fff"' + LN('#fff', .7) + '/>';
    [0, 72, 144, 216, 288].forEach(function (r) { g += '<ellipse cx="-15.4" cy="10.4" rx="2.1" ry="2.9" transform="rotate(' + r + ' -15.4 13.5)" fill="#E38176"/>'; });
    g += '<circle cx="-15.4" cy="13.5" r="1.9" fill="#FDE9B1"/><path d="M-8,11.4 H1 M-8,15.6 H-2" stroke="#B9C3D4" stroke-width="1.5" stroke-linecap="round"/><path d="M10,5.4 H18.6 L24,18 Q24.4,19.2 23,19.2 H11 Q9.4,19.2 9.4,17.6 V6 Q9.4,5.4 10,5.4 Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/><path d="M7.4,5 V31 M11,23.4 h3" stroke="' + PRO.tone(B.m) + '" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/><path d="M-27,27 H7 M27,27 H31" stroke="' + mix(B.m, '#FFFFFF', .5) + '" stroke-width="1.4" stroke-linecap="round"/>';
    s += '<g transform="' + U1(x, F, -hv, 40) + '">' + g + '</g>';
    [-18, 21].forEach(function (u) { var p = Q(x, F, u, -hv - .4, 6.2); s += PRO.wheel(p[0], p[1], 6.2, { arch: mix(B.d, '#2B3A5C', .25) }); });
    if (o.load) [-22, -7, 8].forEach(function (u, i) { c = Q(x, y, u, 0); s += bunch(c[0], c[1], i); });
    return wrapG('ido-van', s, o);
  }
  G.van = function (x, y) { return { x: x, y: y, a: 46, t: 40, hu: 34, hv: 16 }; };

  // ---- the theatre of co-10 ----
  // TheatreStage: a small theatre stage with red curtains. In this course: a test that runs in the test scope.
  // o: open (true: the curtains are at the sides), crown (true: a crown lies on a stand in the middle), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 80. Outline G.theatreStage(x, y).
  function TheatreStage(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 10, s = '', g = '', i, R = '#CB6356', E = '#9E4439';
    if (o.highlight) s += ring(x, y + 80, hu + 8, hv + 12);
    s += prism(x, y + 68, hu, hv + 5, 12, WOOD, { sdy: 4, sw: 1.5 });
    // the frame of the stage, then the opening with the curtains
    var fr = Q(x, y, 0, 1); s += prism(fr[0], fr[1] - .5, hu, 2.6, 68, { top: '#F6E2A8', side: '#E9C878' }, { shadow: false, R: 2.4 });
    var id = PRO.newId(), W0 = 34; g += '<defs><clipPath id="' + id + '"><path d="M-34,66 V8 Q-34,4 -30,4 H30 Q34,4 34,8 V66 Z"/></clipPath></defs><g clip-path="url(#' + id + ')"><rect x="-34" y="4" width="68" height="62" fill="#6A6390"/>';
    if (o.open) {
      g += '<ellipse cx="0" cy="62" rx="20" ry="4" fill="#FDE9B1" opacity=".8"/><path d="M-9,4 L-20,62 H20 L9,4 Z" fill="#FDE9B1" opacity=".22"/>';
      if (o.crown) g += '<path d="M-5,62 V48 H5 V62 Z" fill="#c9ced6" stroke="#8790A3" stroke-width="0.74"' + NS + '/><path d="M-10,47 V32 l5,6 l5,-9 l5,9 l5,-6 V47 Z" fill="#FAD579" stroke="#A2946F" stroke-width="0.87" stroke-linejoin="round"' + NS + '/><circle cx="0" cy="42" r="2" fill="#D56157"/>';
      [-1, 1].forEach(function (k) { g += '<path d="M' + k * 36 + ',4 H' + k * 11 + ' q' + k * 3 + ',30 ' + k * 14 + ',34 q' + k * 1 + ',14 ' + k * -1 + ',30 H' + k * 36 + ' Z" fill="' + R + '" stroke="' + E + '" stroke-width=".8" stroke-linejoin="round"/><path d="M' + k * 29 + ',8 V66 M' + k * 22 + ',8 q' + k * 2 + ',20 ' + k * 5 + ',26" fill="none" stroke="' + E + '" stroke-width="2.4" stroke-opacity=".35"/><path d="M' + k * 23.4 + ',38.4 l' + k * 9 + ',-1.4" stroke="#F0CE8C" stroke-width="2.4" stroke-linecap="round"/>'; });
    } else {
      g += '<rect x="-34" y="4" width="68" height="62" fill="' + R + '"/>';
      for (i = 0; i < 9; i++) { var q = -34 + i * 7.6; if (i === 4) q = -3.6; g += '<rect x="' + n(q + 4.6) + '" y="4" width="2.6" height="62" fill="' + E + '" fill-opacity=".42"/><rect x="' + n(q + 1.2) + '" y="4" width="1.8" height="62" fill="#fff" fill-opacity=".16"/>'; }
      g += '<path d="M0,8 V66" stroke="' + E + '" stroke-width="1.2"/>';
    }
    // the short curtain at the top
    var sc = 'M-35,3 H35 V11'; for (i = 0; i < 6; i++) sc += ' q-5.8,8 -11.66,0'; g += '<path d="' + sc + ' Z" fill="#D9786B" stroke="' + E + '" stroke-width=".8" stroke-linejoin="round"/><path d="' + sc.slice(9).replace('V11', 'M35,11') + '" fill="none" stroke="#F0CE8C" stroke-width="1.5" stroke-linejoin="round"/></g><path d="M-34,66 V8 Q-34,4 -30,4 H30 Q34,4 34,8 V66" fill="none" stroke="#B9965A" stroke-width=".9"/>';
    s += '<g transform="' + U1(fr[0], fr[1] + 67.5, -2.6, 68) + '">' + g + '</g>';
    return wrapG('ido-theatrestage', s, o);
  }
  G.theatreStage = function (x, y) { return { x: x, y: y, a: 44, t: 80, hu: 40, hv: 14 }; };

  // FogMachine: a box on wheels that blows fog. In this course: a coroutine that never ends (a poll loop, a collector).
  // o: on (true: fog comes out), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.fogMachine(x, y).
  function FogMachine(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 18, hv = 12, s = '', c, F = y + 26, L = o.on ? '#98CE93' : '#E38176';
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 9);
    s += PRO.shade(x, F, -hu, hu + 1, -hv, hv, 0, .26);
    [-12, 12].forEach(function (u) { c = Q(x, F, u, hv - 2, 3.6); s += tyre(c[0], c[1], 3.4); });
    s += prism(x, y, hu, hv, 21.4, { top: '#D5DBE5', side: '#A3AEC1' }, { shadow: false, R: 3.4 }) + pipe('M' + P(Q(x, y, -8, 0)) + ' v-5 L' + P(Q(x, y, 8, 0, 5)) + ' v5', '#8792A8', 2);
    s += '<g transform="' + onLeft(x, y, hv) + '"><circle cx="-7.6" cy="10.6" r="6.2" fill="#8593AE"' + LN('#8593AE', .8) + '/><circle cx="-7.6" cy="10.6" r="4" fill="#5A6884"/><circle cx="4.6" cy="6.4" r="1.9" fill="' + L + '"' + LN(L, .6) + '/><path d="M2.8,11.4 h9.4 M2.8,14 h9.4 M2.8,16.6 h9.4" stroke="#76839C" stroke-width="1" stroke-linecap="round"/></g>';
    [-12, 12].forEach(function (u) { c = Q(x, F, u, -hv - .4, 3.6); s += tyre(c[0], c[1], 3.6); });
    if (o.on) { c = Q(x, y, -8, hv); s += puff([[-9, 15, 6], [-18, 20, 8], [-30, 19, 8], [-25, 28, 8], [-13, 27, 6]].map(function (q) { return [c[0] + q[0], c[1] + q[1], q[2]]; }), '#EEF3F8', '#A9B7C9'); }
    return wrapG('ido-fogmachine', s, o);
  }
  G.fogMachine = function (x, y) { return { x: x, y: y, a: 34, t: 28, hu: 20, hv: 14 }; };

  // ---- the bicycle shop of co-11 ----
  // Bicycle: a bicycle on a low stand, with its side along U. In this course: the job that the code must end (a request).
  // o: wheel (false: the front wheel is missing), color, flag (true: a start number is on it: it is ready for the race), highlight,
  //    enter, dim. (x, y) is the top edge; floor at y + 56. Outline G.bicycle(x, y).
  function Bicycle(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', c = o.color || '#D56157';
    if (o.highlight) s += ring(x, y + 56, 42, 16);
    s += prism(x, y + 52, 30, 7, 4, WOOD, { sdy: 3, sw: 1.3 });
    var wh = function (cx) { var i, d = ''; for (i = 0; i < 5; i++) d += 'M' + n(cx - 12.6 * Math.cos(i * Math.PI / 5)) + ',' + n(36 - 12.6 * Math.sin(i * Math.PI / 5)) + ' L' + n(cx + 12.6 * Math.cos(i * Math.PI / 5)) + ',' + n(36 + 12.6 * Math.sin(i * Math.PI / 5)) + ' '; return '<path d="' + d + '" stroke="#A9B4C8" stroke-width=".7"/><circle cx="' + cx + '" cy="36" r="14" fill="none" stroke="#3B4866" stroke-width="3"/><circle cx="' + cx + '" cy="36" r="12.2" fill="none" stroke="#C3CCDA" stroke-width="1.3"/><circle cx="' + cx + '" cy="36" r="2.4" fill="#C3CCDA" stroke="#7D8CA8" stroke-width=".7"/>'; };
    g += wh(-21) + (o.wheel === false ? '<circle cx="21" cy="36" r="14" fill="none" stroke="#B24838" stroke-width="1.28" stroke-dasharray="3.4 3"/>' : wh(21));
    var F = 'M-21,36 L-9,18 H12 L-2,36 Z M-2,36 L-11,14 M21,36 L11,12';
    g += pipe('M-9,18 L-11,13 M12,18 L10,10', '#A9B4C8', 1.8) + pipe(F, c, 2.8);
    // the saddle, the bar, the pedals
    g += '<path d="M-17.6,11.4 Q-17.8,9.6 -15.6,9.8 L-6.4,10.8 Q-4.4,11.4 -5.6,12.8 Q-9,13.4 -12,14.6 Q-16.8,14.8 -17.6,11.4 Z" fill="#5A6884"' + LN('#5A6884', .6) + '/>' + pipe('M10,9.6 L9.6,7.6 H16 q4,.6 3,5', '#5A6884', 1.8) + '<circle cx="-2" cy="36" r="4" fill="#C3CCDA" stroke="#7D8CA8" stroke-width=".8"/><path d="M-2,36 L1.6,42 M-.6,42.4 h4.6" stroke="#5A6884" stroke-width="1.7" stroke-linecap="round"/>';
    if (o.flag) g += '<rect x="-7" y="17" width="16" height="13" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.81"/><path d="M-3.4,23.6 l3,3.4 l5.4,-6.6" fill="none" stroke="#51975C" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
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
    if (o.person !== false) { c = Q(x, y + 26, -16, hv + 8); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'right', hold: 'none' }); }
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, o.mat || PAPER, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { c = Q(x, y, 6 + Math.floor(i / 3) * 13, 4); s += prism(c[0], c[1] - 10 * (i % 3 + 1), 6, 8, 10, { top: '#E3C29A', side: '#C79C6E' }, { shadow: false, sw: 1.2 }) + '<path d="M' + P(Q(c[0], c[1] - 10 * (i % 3 + 1), 0, -8)) + ' L' + P(Q(c[0], c[1] - 10 * (i % 3 + 1), 0, 8)) + '" stroke="#E38176" stroke-width="1.76"/>'; }
    if (o.tray) { c = Q(x, y, 22, 0); s += prism(c[0], c[1] - 5, 12, 10, 5, 'purple', { shadow: false, sw: 1.3 }); s += '<path d="' + poly([Q(c[0], c[1] - 7, -9, -7), Q(c[0], c[1] - 7, -9, 7), Q(c[0], c[1] - 7, 9, 7), Q(c[0], c[1] - 7, 9, -7)]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + P(Q(c[0], c[1] - 7, -9, -7)) + ' L' + P(Q(c[0], c[1] - 7, 0, 1)) + ' L' + P(Q(c[0], c[1] - 7, 9, -7)) + '" fill="none" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.68"/>'; }
    if (o.water) { c = Q(x, y, 7, -10); s += cyl(c[0], c[1] - 18, 5, 18, { top: '#e3f3fb', side: '#a9d4ea' }, { sw: 1.3 }) + cyl(c[0], c[1] - 24, 2.6, 5, 'blue', { sw: 1.2 }); }
    if (o.pad != null && o.pad !== '') { c = Q(x, y, -17, -11); s += prism(c[0], c[1] - 20, 18, 1.6, 20, { top: '#E8B25D', side: '#FDE9B1' }, { shadow: false, sw: 1.4 });
      s += '<g transform="' + onLeft(c[0], c[1] - 20, 1.6) + '">' + txt(0, 15, o.pad, 13, { weight: 800, max: 32 }) + '<path d="M-14,3 H14" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.99" stroke-dasharray="1.6 2.4"/></g>'; }
    return wrapG('ido-packdesk', s, o);
  }
  G.packDesk = function (x, y) { return { x: x, y: y, a: 56, t: 26, hu: 40, hv: 18 }; };
  // end PackDesk

  // begin Nurse
  // Nurse: a person with a cap with a red cross, who holds a clipboard. In this course: a thread and the value that it sees.
  // o: note (the word on the clipboard, 4 characters at most; none: an empty sheet), sleep (true: the thread waits and uses no core), and
  //    all the options of Person. (x, y) is the outline top of a Person: feet at y + 40. Outline G.nurse(x, y).
  function Nurse(o) {
    o = o || {}; var x = o.x, y = o.y, k = {}, q, s;
    for (q in o) if (q !== 'enter' && q !== 'dim' && q !== 'note' && q !== 'sleep') k[q] = o[q];
    k.hold = 'none'; k.hat = 'nurse'; k.pose = 'type'; s = D.Person(k);
    // the clipboard in front of the body: a board, a sheet and a clip; the hands are behind it
    s += '<rect x="' + n(x - 17) + '" y="' + n(y + 4) + '" width="34" height="22" rx="2.6" fill="#D9BE95"' + LN('#D9BE95', .9) + '/><rect x="' + n(x - 15) + '" y="' + n(y + 6.4) + '" width="30" height="17.6" rx="1.4" fill="#fff" stroke="#A9B4C8" stroke-width=".7"/><rect x="' + n(x - 5) + '" y="' + n(y + 2.2) + '" width="10" height="4.6" rx="1.6" fill="#A9B4C8"' + LN('#A9B4C8', .7) + '/>';
    s += o.note != null && o.note !== '' ? txt(x, y + 20.6, o.note, 13, { weight: 800, max: 27 }) : '<path d="M' + P([x - 10.6, y + 12.4]) + ' h21 M' + P([x - 10.6, y + 18]) + ' h14" stroke="#A9B4C8" stroke-width="1.2" stroke-linecap="round"/>';
    if (o.sleep) s += ctxt(x + 17, y - 18, 'z', 14, '#6992CF') + ctxt(x + 25, y - 28, 'z', 17, '#6992CF');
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
    s += prism(x, y, hu, hv, h, o.mat || { top: '#ffffff', side: '#dfe6ee' }, { R: 3.2 });
    if (o.open) {
      g = '<rect rx="1.8" x="-20" y="5" width="39.6" height="56" fill="#A9B8CC" stroke="#7D8BA2" stroke-width="0.74"' + NS + '/><path d="M-20,24 H20 M-20,43 H20" stroke="' + INK + '" stroke-width="0.99"' + NS + '/>';
      for (i = 0; i < Math.min(3, o.sheets || 0); i++) g += '<rect rx="1.8" x="-10" y="' + (9 + i * 19) + '" width="18" height="14" fill="#fff" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/><path d="M-7,' + (13.4 + i * 19) + ' h12 M-7,' + (17.6 + i * 19) + ' h8" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.81"/>';
    } else g = '<rect x="-20" y="5" width="39.6" height="56" rx="2.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/><path d="M-.4,13.4 v14.4 M-7.6,20.6 h14.4" stroke="#C96A5E" stroke-width="5.4" stroke-linecap="round"/><path d="M-16,36 H15.6" stroke="#C3CCDA" stroke-width=".9" stroke-linecap="round"/><circle cx="13" cy="45" r="4.4" fill="#E8B25D" stroke="#98805F" stroke-width="0.74"' + NS + '/><path d="M13,44 v3.4" stroke="' + INK + '" stroke-width="0.99"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.open) { a = Q(x, y + 5, -20, -hv); b = Q(x, y + 5, -20, -hv - 24); w = 57; s += '<path d="' + poly([a, b, [b[0], b[1] + w], [a[0], a[1] + w]]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.87" stroke-linejoin="round"/>'; }
    s += cyl(x, y - 6, 5, 6, 'slab', { sw: 1.2 });
    if (o.lamp === 'on') s += '<circle cx="' + n(x) + '" cy="' + n(y - 12) + '" r="15" fill="#9DDD97" opacity=".4"/>';
    s += '<path d="M' + P([x - 6, y - 7]) + ' V' + n(y - 13) + ' A6,6 0 0 1 ' + P([x + 6, y - 13]) + ' V' + n(y - 7) + ' A6,3 0 0 1 ' + P([x - 6, y - 7]) + ' Z" fill="' + (o.lamp === 'on' ? '#6EAB61' : '#cdd5df') + '" stroke="' + PRO.tone((o.lamp === 'on' ? '#6EAB61' : '#cdd5df')) + '" stroke-width="0.87"/>';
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
    if (!o.empty) {   // the head lies on the pillow and looks up
      c = Q(x, y, -hu + 15, 0); s += '<g transform="translate(' + n(c[0] - 4.4) + ' ' + n(c[1] - 9.4) + ') rotate(-62) scale(1.1) translate(-1.6 72)"><path d="M-3.4,-69 h8.4 v9 h-9 Z" fill="' + (o.bad ? '#E2A98C' : '#CDA083') + '"/><path d="M-3.2,-74 Q-3.2,-79.2 1.8,-79.2 Q6.7,-79 6.8,-74.2 L7.5,-72 Q7.7,-71.3 6.9,-71.1 L6.7,-69.2 Q6.2,-65.7 3.1,-65.7 Q-.6,-65.8 -2.2,-69.6 Z" fill="' + (o.bad ? '#EFB59C' : '#E6BD9E') + '"/><path d="M-3.6,-69.4 Q-6.3,-80 1.4,-80.5 Q8.7,-80.4 7.3,-74.5 Q5.4,-76.9 1.8,-76.4 Q-.2,-76 -.6,-73.2 Q-1.4,-73.8 -2.3,-73.2 Q-3,-72.4 -2.5,-70 Q-3,-68.9 -3.6,-69.4 Z" fill="#9E663B"/></g>';
    }
    c = Q(x, y, 10, 0); s += prism(c[0], c[1] - (o.empty ? 2 : 7), hu - 11, hv + 1, o.empty ? 4 : 10, { top: '#cfe3f6', side: '#93B6DC' }, { shadow: false, sw: 1.4 });
    c = Q(x, y, 10, 0); s += PRO.box(c[0], c[1] - (o.empty ? 2 : 7), -hu + 10.4, -hu + 18, -hv - 1.4, hv + 1.4, -(o.empty ? 3 : 7), .9, { t: '#FFFFFF', l: '#E3EAF3', r: '#C7D3E3' }, { R: 3, f: 1.2 });
    if (o.bad && !o.empty) { c = Q(x, y, -hu + 15, 0); s += '<path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-18" stroke="' + INK + '" stroke-width="6" stroke-linecap="round"/><path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-18" stroke="#fff" stroke-width="4.4" stroke-linecap="round"/><path d="M' + P([c[0] + 14, c[1] - 14]) + ' v-13" stroke="#C85448" stroke-width="2.6" stroke-linecap="round"/><circle cx="' + n(c[0] + 14) + '" cy="' + n(c[1] - 12) + '" r="4.6" fill="#C85448" stroke="#824B51" stroke-width="0.81"/>'; }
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
    s += pipe('M' + P([x, y + 54]) + ' V' + n(y + 37), o.fresh ? '#B9C3D4' : '#CDB08A', 4.4);
    s += prism(x, y + 22, 13, 13, 15, o.fresh ? 'blue' : WOOD, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(x, y + 22, 13) + '">' + (o.fresh ? '<path d="M1.6,2.6 L-4,8.4 H0 L-2,13 L4.6,6.8 H.6 Z" fill="#FAD579" stroke="#A2946F" stroke-width="0.62"' + NS + ' stroke-linejoin="round"/>' : '<path d="M-7.6,5 H7.6 M-7.6,10 H7.6" stroke="#A98F6C" stroke-width=".9" stroke-linecap="round"/>') + '</g>';
    if (o.on) s += '<circle cx="' + n(c.x) + '" cy="' + n(c.y) + '" r="21" fill="#E38176" opacity=".38"/>';
    s += cyl(x, y + 20.4, 13, 2.6, { top: '#A9B4C8', side: '#7E8CA8' }) + vol('M' + P([x - 11, y + 20]) + ' V' + n(y + 11) + ' A11,11 0 0 1 ' + P([x + 11, y + 11]) + ' V' + n(y + 20) + ' A11,5 0 0 1 ' + P([x - 11, y + 20]) + ' Z', o.on ? '#D56157' : '#CFD8E6', .9) + '<path d="M' + P([x - 5.6, y + 17]) + ' V' + n(y + 11) + ' q.4,-4 4,-5.4" fill="none" stroke="#fff" stroke-opacity=".8" stroke-width="1.76" stroke-linecap="round"/>';
    return wrapG('ido-signallamp', s, o);
  }
  G.signalLamp = function (x, y) { return { x: x, y: y, a: 26, t: 58, hu: 12, hv: 12 }; };
  // end SignalLamp

  // begin Tiger
  // Tiger: a tiger on its way, with its keeper behind it. In this course: the work that must not run at the same time as a second thread.
  // o: keeper (the options of Person; none: the tiger alone), highlight, enter, dim. (x, y) is the outline top; floor at y + 40.
  //    Outline G.tiger(x, y).
  function Tiger(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', T = '#E8A458', g = '', tx = x + 7, k;
    if (o.highlight) s += ring(x, F, 36, 24);
    if (o.keeper) s += D.Person(Object.assign({ x: x - 19, y: y - 9, hold: 'none' }, o.keeper));
    s += gs(tx, F + 3, 30, 11);
    var D2 = mix(T, '#5B3A1E', .22), dk = mix(T, '#4A3326', .62), cream = '#FFF3E0', at = '<g transform="translate(' + P([tx, F]) + ')">', leg = function (a, b, c) { return pipe('M' + a + ',' + (b - 13) + ' V' + b, c || T, 6.2) + '<path d="M' + n(a - 3) + ',' + n(b + 2) + ' q-.6,-4 3.4,-4 q5,0 4.8,3.6 q0,1.4 -1.6,1.4 h-5.4 q-1.2,0 -1.2,-1 Z" fill="' + cream + '"' + LN(T, .7) + '/>'; };
    g += at + leg(-14, -4, D2) + leg(14, 1, D2) + pipe('M-20,-20 q-12,-4 -10,-18', T, 4.2) + pipe('M-30.4,-35 q.1,-2 .4,-3', dk, 3.8);
    g += vol('M-23,-17 Q-23.6,-32 -8,-31.4 Q2,-31 12,-27.4 Q23,-23 20.6,-11 Q18,-5.4 8,-5 Q-4,-5 -14,-7.6 Q-23,-9.4 -23,-17 Z', T, .9) + '<path d="M-17,-9 Q-4,-5 8,-6 Q15,-6.4 18,-9.4 Q8,-9.8 -2,-11 Q-10,-12 -17,-9 Z" fill="' + cream + '" fill-opacity=".85"/>';
    g += '<path d="M-17,-28.6 q-1.6,5 .4,10 M-10.6,-30.6 q-1.4,6 .8,12 M-3.6,-30.6 q-1,6 1.2,12 M3.6,-29.4 q-.8,5 1.4,10" fill="none" stroke="' + dk + '" stroke-width="2" stroke-linecap="round"/>' + leg(-8, 0) + leg(8, 4);
    g += '<path d="M-10.8,-8 h4.6 M5.4,-5 h4.6" stroke="' + dk + '" stroke-width="1.4" stroke-linecap="round"/>';
    // the head: ears, cheeks, muzzle, a calm face
    g += '<g transform="translate(23 -28)">' + el(-8, -8.8, 4, 4, T, .8) + el(7.6, -8.6, 4, 4, T, .8) + el(-8, -8.6, 2, 2.1, '#F2C9A2', 0) + el(7.6, -8.4, 2, 2.1, '#F2C9A2', 0) + vol('M0,-11.4 Q10.6,-11 11.4,-1.4 Q12.8,3 10.2,6.4 Q6,11 .8,11 Q-6,11 -9.6,6.6 Q-12.4,3 -11.2,-1.6 Q-10,-11 0,-11.4 Z', T, .9);
    g += '<path d="M1.2,1 Q7.6,.8 7.8,5.4 Q7,10 1.2,10 Q-5,10 -5.8,5.6 Q-5.6,.8 1.2,1 Z" fill="' + cream + '"/><path d="M0,-10.6 v3.8 M-4,-9.8 l.8,3.2 M4,-9.8 l-.8,3.2 M-10.4,-1 h3 M-10,3 h2.6 M11.2,-1 h-3 M10.8,3 h-2.4" stroke="' + dk + '" stroke-width="1.3" stroke-linecap="round"/><circle cx="-3.4" cy="-1.6" r="1.3" fill="#3A3F55"/><circle cx="5.6" cy="-1.6" r="1.3" fill="#3A3F55"/><path d="M-.6,2.4 h3.8 q-.3,2.2 -1.9,2.4 q-1.6,-.2 -1.9,-2.4 Z" fill="#8A5648"/><path d="M1.3,4.8 v1.2 q-1.8,2 -3.6,.6 M1.3,6 q1.8,2 3.6,.6" fill="none" stroke="#8A5648" stroke-width=".7" stroke-linecap="round"/></g></g>';
    return wrapG('ido-tiger', s + g, o);
  }
  G.tiger = function (x, y) { return { x: x, y: y, a: 46, t: 40, hu: 26, hv: 16 }; };
  // end Tiger

  // begin ZooTrain
  // ZooTrain: a small open train with four seats, long along U. In this course: a limit that a check and a write protect together.
  // o: people (0 to 5; the fifth person has no seat and stands on the roof of the engine), highlight, enter, dim. (x, y) is the
  //    top-face centre of the wagon; floor at y + 26. Outline G.zooTrain(x, y).
  function ZooTrain(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', i, m = Math.max(0, Math.min(5, o.people || 0)), g, gr = body3('green'), rd = body3({ top: '#F2B5AC', side: '#DA7F74' }), bx = function (u0, u1, v0, v1, z0, z1, c, k) { return PRO.box(x, F, u0, u1, v0, v1, z0, z1, c, k || { R: 2, f: .8 }); }, G2 = { t: gr.t, l: gr.m, r: gr.d };
    if (o.highlight) s += ring(x, F, 62, 21);
    s += PRO.shade(x, F, -52, 57, -13, 13, 0, .28);
    // the wagon: floor, back side, seats with people, front side
    s += bx(-51, 19, -12, 12, 5, 8, { t: '#EFE3CF', l: '#C9AE88', r: '#B49A76' }) + bx(-51, 19, 10, 12.6, 8, 18, G2);
    for (i = 0; i < 4; i++) { s += bx(-50 + i * 17, -46.6 + i * 17, -10, 10, 8, 23, { t: '#F3E6D0', l: '#D9BE95', r: '#C6AA80' }); if (i < m) { g = Q(x, F, -41 + i * 17, 0, 8); s += mini(g[0], g[1], .7, folk(i + 1, 'right')); } }
    s += bx(-51, 19, -13, -10.6, 5, 18, G2) + '<g transform="' + U1(x, F, -13, 18) + '"><rect x="-47" y="3" width="62" height="6.6" rx="2" fill="none" stroke="' + mix(gr.m, '#FFFFFF', .55) + '" stroke-width="1.1"/></g>';
    // the engine: one body with a cab, its window, the chimney
    s += bx(19, 23, -3, 3, 6, 9, { t: '#A9B4C8', l: '#7E8CA8', r: '#6E7C98' });
    s += sweep(x, F, 'v', [[22, 5, 2], [55, 5, 2.4], [55, 19, 5], [40, 21, 1.4], [40, 36, 1.4], [22, 36, 1.4]], -11, 11, rd) + bx(20, 42.6, -12.6, 12.6, 36, 39, { t: rd.t, l: rd.m, r: rd.d }, { R: 3, f: 1 });
    s += '<g transform="' + U1(x, F, -11, 36) + '"><rect x="25.6" y="3" width="10.8" height="10" rx="1.8" fill="#DDEBF7"' + LN(rd.m, .7) + '/><path d="M26,19.6 H51" stroke="#F6E2A8" stroke-width="1.8" stroke-linecap="round"/></g><path d="' + PRO.poly([Q(x, F, 40, -8, 25), Q(x, F, 40, 8, 25), Q(x, F, 40, 8, 33.6), Q(x, F, 40, -8, 33.6)], 1.4) + '" fill="#DDEBF7"' + LN(rd.d, .7) + '/>';
    g = Q(x, F, 55, 0, 13); s += '<g transform="matrix(1 -.5 0 1 ' + P(g) + ')"><circle r="3" fill="#FCE9B0"' + LN(rd.d, .7) + '/></g>';
    s += PRO.cyl(x, F, 48.6, 0, 2.6, 19, 29, { t: '#8E9BB8', l: '#7E8CA8', r: '#5F6D8A' }, { in: '#55617C' }) + PRO.cyl(x, F, 48.6, 0, 3.3, 28, 31, { t: '#A9B4C8', l: '#8E9BB8', r: '#6E7C98' }, { in: '#55617C' });
    if (m > 4) { g = Q(x, F, 31, 0, 39); s += mini(g[0], g[1], .7, folk(5, 'left')); }
    [-40, 8, 29, 47].forEach(function (u) { g = Q(x, F, u, -13.4, 5); s += tyre(g[0], g[1], 5); });
    return wrapG('ido-zootrain', s, o);
  }
  G.zooTrain = function (x, y) { return { x: x, y: y, a: 72, t: 26, hu: 54, hv: 14 }; };
  // end ZooTrain

  // begin Plane
  // Plane: a small plane with one propeller, long along U. In this course: the code that uses a shared object.
  // o: fly (true: it is in the air, and the propeller turns), highlight, enter, dim. (x, y) is the middle of the body; floor at y + 30.
  //    Outline G.plane(x, y).
  function Plane(o) {
    o = o || {}; var x = o.x, y = o.y - (o.fly ? 14 : 0), s = '', g = '', B = '#D9796D', W = body3({ top: '#F6CFC8', side: '#D9796D' });
    if (o.highlight) s += ring(x, o.y + 30, 46, 30);
    s += '<ellipse class="iso-shadow" cx="' + n(x) + '" cy="' + n(o.y + 31) + '" rx="46" ry="17" fill="' + SHADOW + '" opacity="' + (o.fly ? .12 : .17) + '" filter="url(#soft2)"/>';
    // a wing: a thin plate with round ends
    var wing = function (l, z) { var p = l.map(function (q) { return Q(x, y, q[0], q[1], z); }), d = PRO.poly(p, 5); return '<path d="' + d + '" transform="translate(0 2.6)" fill="' + W.d + '" stroke="' + PRO.tone(W.d) + '" stroke-width=".9"/><path d="' + d + '" fill="' + W.t + '" stroke="' + mix(W.d, '#FFFFFF', .2) + '" stroke-width=".8"/>'; };
    s += wing([[-6, 2], [-3, 46], [9, 46], [15, 2]], 2);
    [[-10, -12], [-10, 12], [26, 0]].forEach(function (q) { var w = Q(x, y + 25, q[0], q[1]), t = Q(x, y + 8, q[0] * .8, q[1] * .4); s += pipe(seg(t, w), '#A9B4C8', 1.7) + tyre(w[0], w[1], 4.6); });
    var bd = PRO.lin(0, 0, [[0, '#FFFFFF'], [.45, '#F2F5F9'], [1, '#CBD5E3']], -23, 11);
    g += '<defs>' + bd.d + '</defs>' + vol('M-43,-4 L-49.4,-24 Q-50,-27 -47,-27 H-42 Q-40.4,-27 -39.4,-25.4 L-28,-8 Z', B, .9);
    g += '<path d="M-46,-6 Q-20,-12 -6,-12 Q0,-24 14,-23 Q24,-22 27,-11 Q38,-9 40,0 Q39,10 24,11 H-4 Q-28,8 -46,-1 Q-48,-3.6 -46,-6 Z" fill="url(#' + bd.id + ')" stroke="#8F9CB4" stroke-width=".9" stroke-linejoin="round"/><path d="M-45.4,-1.6 Q-20,2 0,3 H38.8 Q36,10 24,10.6 H-4 Q-28,7.6 -45.4,-1.6 Z" fill="' + B + '" fill-opacity=".92"/><path d="M-36,-2.6 Q-10,.4 34,.4" fill="none" stroke="#E8B25D" stroke-width="1.3" stroke-linecap="round"/>';
    g += '<path d="M-1,-12.4 Q3,-20 11,-20.2 V-12.4 Z M14,-20.2 Q21,-19 23,-12.4 H14 Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, 5) + '">' + g + '</g>' + wing([[-49, -3], [-48, -21], [-39, -21], [-35, -3]], 5) + wing([[-6, -5], [-3, -46], [9, -46], [15, -5]], 2);
    var p = Q(x, y, 42, 0); s += o.fly ? '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="9" ry="17" fill="#DDE4EE" opacity=".6" stroke="#A9B4C8" stroke-width="0.8"/>' : '<path d="M' + P(p) + ' q-6,8 -5.6,14.4 q3.6,2.4 5,-1 q1.4,-6 .6,-13.4 q6,-8 5.6,-14.4 q-3.6,-2.4 -5,1 q-1.4,6 -.6,13.4 Z" fill="#D9BE95"' + LN('#D9BE95', .8) + '/>';
    s += el(p[0], p[1], 3.6, 4, '#E8B25D', .8);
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
    s += prism(x, y, hu, hv, h, { top: '#f2eaf9', side: '#CABBE3' }, { R: 3.6 });
    g = '<rect x="-24" y="17" width="48" height="34" rx="3.4" fill="#F6F1FB"' + LN('#CABBE3', .8) + '/>' + (o.seal ? '<rect x="-21" y="20" width="42" height="28" rx="2.4" fill="#dff0d8"' + LN('#dff0d8', .9) + '/>' : hole(-21, 20, 42, 28, 9, '#CABBE3', '#A3B2CE'));
    if (o.folder === 'in') g += '<path d="M-14,26 h10 l3,3.4 h15 v16 h-28 Z" fill="#E8B25D" stroke="#98805F" stroke-width="0.81"' + NS + ' stroke-linejoin="round"/>';
    g += '<rect x="-25" y="48" width="50" height="5" rx="1.8" fill="#EAD9C0" stroke="#A98F6C" stroke-width="0.74"' + NS + '/>';
    if (o.seal) g += '<circle cx="0" cy="11" r="5" fill="#6EAB61" stroke="#557B60" stroke-width="0.81"' + NS + '/><path d="M18,20 V48" stroke="#C96A5E" stroke-width="4.4" stroke-linecap="round"/><circle cx="18" cy="34" r="6" fill="#C96A5E" stroke="#8E4A44" stroke-width="0.74"' + NS + '/><circle cx="18" cy="34" r="2.8" fill="none" stroke="#fff" stroke-width="0.96"/>';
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
    s += prism(x, y, hu, 2.4, 53, { top: '#FDE9B1', side: '#E8B25D' }, { shadow: false, R: 2.2 });
    for (i = 0; i < 4; i++) {
      a = -27 + (i % 2) * 28; b = 4 + Math.floor(i / 2) * 24; bad = !o.none && i >= m;
      g += '<rect x="' + a + '" y="' + b + '" width="26" height="21.6" rx="1.6" fill="#fff" stroke="' + (bad ? '#C85448' : '#8F9CB4') + '" stroke-width="' + (bad ? 2 : .8) + '"' + NS + '/>';
      if (o.none) continue;
      g += bad ? txt(a + 13, b + 16, '?', 15, { weight: 800 }).replace(TXT, '#B24838') : '<path d="M' + (a + 4) + ',' + (b + 6) + ' h17 M' + (a + 4) + ',' + (b + 11) + ' h13 M' + (a + 4) + ',' + (b + 16) + ' h16" stroke="#A9B4C8" stroke-width="1.2" stroke-linecap="round"/>';
      if (o.glue && !bad) g += '<path d="M' + (a + 18) + ',' + (b + .6) + ' h7.4 v7.4 Z" fill="#6992CF" stroke="#546D99" stroke-width="0.62"' + NS + '/>';
    }
    g += '<path d="M0,1.6 V51.6" stroke="#B4853C" stroke-width="1.2" stroke-linecap="round"/>';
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
    o = o || {}; var x = o.x, y = o.y + 30, F = y + 46, hv = 17, s = '', g = '', W = '#A98B68', S = '#B7B1A8', w2 = function (d, c, k) { return '<path d="' + d + '" fill="' + c + '"' + LN(c, k || .8) + '/>'; };
    if (o.highlight) s += ring(x, y + 46, 46, 25);
    // the rock is one round body; a cap of grass lies on it
    s += PRO.shade(x, F, -42, 44, -hv, hv, 0, .3) + sweep(x, F, 'v', [[-42, 0, 5], [42, 0, 6], [42, 27, 12], [35, 46, 14], [23, 63, 12], [7, 76, 12], [-13, 73, 12], [-31, 60, 13], [-42, 37, 13]], -hv, hv, { t: '#DDD8CF', m: '#CFC9BF', d: '#B2ABA1' });
    g += w2('M-33.4,-10.6 Q-24,-24 -13.4,-26 Q-2,-29.4 6,-28.6 Q15,-24.6 19.6,-17.4 Q14,-15 11,-20 Q6,-15.6 2,-20.4 Q-3,-15 -8,-19.6 Q-12,-12 -17,-16 Q-22,-7 -26.6,-11.4 Q-31,-7 -33.4,-10.6 Z', '#B5D09B');
    g += '<path d="M-37,8 q4,-3 7,1 M-36,28 q4,3 8,0 M27,-3 q3,5 8,5 M27,34 q5,-3 10,1 M-30,40 q4,-3 7,0 M29,14 q4,2 7,0" fill="none" stroke="#9C958B" stroke-width="1.1" stroke-linecap="round"/>';
    var A = 'M-19,45 V16 Q-19,-2 0,-2 Q19,-2 19,16 V45 Z', deep = o.light ? '#FCE09A' : '#5A6884';
    g += w2('M-22.4,45 V16 Q-22.4,-5.6 0,-5.6 Q22.4,-5.6 22.4,16 V45 Z', '#BDB6AB') + w2(A, o.open ? deep : W);
    if (o.open) {
      var ic = o.light ? '#E9BC70' : '#7C8AA6';
      g += '<path d="M-14,5 q2,10 3.4,11 q2,-6 3.4,-14 Z M-3,-1.4 q2,13 3.4,14 q2,-6 3.4,-14 Z M8.6,.4 q2,10 3,11 q2,-3 3,-8 Z M-15,45 q2,-9 4,-9 q2,0 4,9 Z M6,45 q2,-12 4.4,-12 q2.4,0 4.6,12 Z" fill="' + ic + '"/>';
      if (o.light) g += '<path d="M1,-1 V20" stroke="#8792A8" stroke-width="1"/><circle cx="1" cy="26" r="11" fill="#fff" opacity=".55"/>' + w2('M-4,21 h10 l2,10 h-14 Z', '#FFFBEA') + '<path d="M-5,20.6 h12" stroke="#8792A8" stroke-width="2" stroke-linecap="round"/>';
      if (!o.stone) g += w2('M-19,17 V45 L-32,49.4 V15 Q-30,5 -19,3 Z', W) + '<path d="M-25.6,10 V46" stroke="#8B7354" stroke-width=".8"/><circle cx="-29" cy="32" r="1.9" fill="#E8B25D"' + LN('#E8B25D', .6) + '/>';
      else g += el(-31, 27, 17, 17, S, .9) + '<circle cx="-31" cy="27" r="10.4" fill="none" stroke="#938C83" stroke-width="1"/><path d="M-39,20 q3,-6 9,-6.4" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.6" stroke-linecap="round"/>';
    } else if (o.stone) g += el(0, 23, 21.6, 21.6, S, .9) + '<circle cx="0" cy="23" r="14" fill="none" stroke="#938C83" stroke-width="1"/>' + el(0, 23, 4.4, 4.4, '#D5CFC6', .8) + '<path d="M-15,12 q5,-8 13,-8.4" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.8" stroke-linecap="round"/>';
    else g += '<path d="M-7,1 V44 M7,1 V44" stroke="#8B7354" stroke-width=".9"/><path d="M-17,16 H17 M-17,36 H17" stroke="#7E8CA8" stroke-width="3" stroke-linecap="round"/><circle cx="12" cy="27" r="2.4" fill="#E8B25D"' + LN('#E8B25D', .6) + '/>';
    if (o.sign) g += '<path d="M-14,-8 L0,-19 L14,-8" fill="none" stroke="#8792A8" stroke-width="1" stroke-linejoin="round"/><rect x="-22" y="-10" width="44" height="17" rx="3" fill="#4E8847" stroke="#416751" stroke-width="0.8"/>' + txt(0, 3, 'OPEN', 13, { weight: 800 }).replace(TXT, '#fff');
    if (o.blocked) g += [['M-24,45 Q-25,34 -17,31 Q-8,29 -5,38 Q-3,43 -5,45 Z', '#B2ABA1'], ['M8,45 Q6,35 14,32 Q23,30 27,39 Q29,43 27,45 Z', '#A8A197'], ['M-9,45 Q-11,29 1,24 Q12,23 14,34 Q15,42 13,45 Z', '#C4BEB4']].map(function (q) { return w2(q[0], q[1], .9); }).join('') + '<path d="M-8,5 L8,17 M8,5 L-8,17" stroke="#C96A5E" stroke-width="4.6" stroke-linecap="round"/>';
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
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 21, h = 40, s = '', g = '', T = { plain: '#fff', mint: '#D0E9C2', sand: '#FCE09A', violet: '#D8C8F0' };
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 9);
    var C = '#C96A5E', tape = function (l) { return '<path d="M' + l.map(P).join(' L') + ' Z" fill="' + C + '" stroke="' + PRO.tone(C) + '" stroke-width=".6" stroke-linejoin="round"/>'; };
    s += prism(x, y, hu, hv, h, { top: '#EAD9C0', side: '#CEA675' }, { R: 4 });
    if (o.empty) {
      s += PRO.well(x, y + h, -hu + 3, hu - 3, -hv + 3, hv - 3, h, 14, 3, '#B99A72', '#97795A');
      s += '<path d="' + PRO.poly([Q(x, y, -hu + 2, hv - 1), Q(x, y, hu - 2, hv - 1), Q(x, y + 1, hu - 3, hv + 12), Q(x, y + 1, -hu + 3, hv + 12)], 2.6) + '" fill="#F0E2CD"' + LN('#CEA675', .9) + '/>';
    } else {
      s += tape([Q(x, y, -1.8, -hv), Q(x, y, -1.8, hv - .6), Q(x, y, 1.8, hv - .6), Q(x, y, 1.8, -hv)]) + tape([Q(x, y, -hu + .6, -1.8), Q(x, y, -hu + .6, 1.8), Q(x, y, hu, 1.8), Q(x, y, hu, -1.8)]);
      s += '<path d="M' + P([x, y - 1]) + ' q-6,-10 -14,-8 q-5,2 -1,6 q5,4 15,2 Z M' + P([x, y - 1]) + ' q6,-10 14,-8 q5,2 1,6 q-5,4 -15,2 Z" fill="#D98479"' + LN(C, .8) + '/>' + el(x, y - 1, 2.8, 2.4, C, .7);
    }
    var r = Q(x, y, hu, 0); s += tape([[r[0] - 1.8, r[1] + .9], [r[0] + 1.8, r[1] - .9], [r[0] + 1.8, r[1] + h - 1.4], [r[0] - 1.8, r[1] + h + .4]]);
    g += '<rect x="-1.8" y="0" width="3.6" height="' + (h - .6) + '" fill="' + C + '"' + LN(C, .6) + '/>';
    if (o.label) g += '<rect x="-23" y="10" width="46" height="20" rx="2" fill="' + (T[o.tone] || '#fff') + '" stroke="' + PRO.tone((T[o.tone] || '#fff')) + '" stroke-width="0.93"' + NS + '/>' + txt(0, 24.6, o.label, 14, { weight: 700 });
    return wrapG('ido-parcel', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.parcel = function (x, y) { return { x: x, y: y, a: 50, t: 40, hu: 29, hv: 21 }; };
  // end Parcel

  // begin Taxi
  // Taxi: one to three yellow taxis side by side, long along U. In this course: a platform thread that carries one request.
  // o: n (1 to 3 taxis), rider (true: a passenger sits in the first one), wait (true: the sign on the roof is off, and the engine rests),
  //    highlight, enter, dim. (x, y) is the top of the roof of the middle taxi; floor at y + 30. Outline G.taxi(x, y).
  function Taxi(o) {
    o = o || {}; var x = o.x, y = o.y, m = Math.max(1, Math.min(3, o.n || 1)), s = '', i;
    var one = function (c, first) {
      var a = c[0], F = c[1] + 30, g = '', k, w, bd = body3({ top: '#FBE4A0', side: '#EDC468' }), gl = function (l) { return '<path d="' + PRO.poly(l, 1.8) + '" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7"/>'; };
      w = PRO.shade(a, F, -29, 30, -11, 11, 0, .3) + sweep(a, F, 'v', [[-29, 5, 2.4], [29, 5, 2.4], [29, 16, 4.4], [15, 19, 3], [8, 30, 4.4], [-14, 30, 5], [-22, 19.4, 3], [-29, 18, 3.4]], -11, 11, bd);
      w += gl([Q(a, F, 14, -8.4, 20.4), Q(a, F, 14, 8.4, 20.4), Q(a, F, 9, 7.6, 28.4), Q(a, F, 9, -7.6, 28.4)]);
      g += '<path d="M-19.4,10.4 L-13.4,2.4 H-4.4 V10.4 Z M-1.8,10.4 V2.4 H6.4 L11.6,10.4 Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/>';
      // the people behind the windows: head and shoulders
      var man = function (cx, hr, sh, sk) { return '<path d="M' + (cx - 3) + ',10 q0,-2.6 3,-2.6 q3,0 3,2.6 Z" fill="' + sh + '"/><circle cx="' + cx + '" cy="5.4" r="2.1" fill="' + sk + '"/><path d="M' + (cx - 2.3) + ',5.4 a2.3,2.4 0 0 1 4.6,-.5 q-2,-1 -4.6,.5 Z" fill="' + hr + '"/>'; };
      if (first && o.rider) g += man(-9.6, '#6B4A33', '#8FB58A', '#C99B7C');
      g += man(3.4, '#3A2F2B', '#7E9CC6', '#E6BD9E');
      for (k = 0; k < 10; k++) g += '<rect x="' + n(-21.4 + k * 4.2) + '" y="' + (k % 2 ? 14.9 : 12.6) + '" width="4.2" height="2.3" fill="#3B4866"/>';
      g += '<path d="M-3.1,11.4 V23.6 M-9,18.8 h3 M7,18.8 h3" fill="none" stroke="' + PRO.tone(bd.m) + '" stroke-width=".8" stroke-opacity=".75" stroke-linecap="round"/>';
      w += '<g transform="' + U1(a, F, -11, 30) + '">' + g + '</g>';
      var q = Q(a, F, -3, 0, 30); w += prism(q[0], q[1] - 5, 4, 3, 5, o.wait ? { top: '#DDE3EC', side: '#A9B4C8' } : { top: '#EAFFDD', side: '#99CD87' }, { shadow: false, R: 1.4 });
      w += '<g transform="' + V1(a, F, 29, 16) + '">' + [-7, 7].map(function (v) { return '<circle cx="' + v + '" cy="4.6" r="2" fill="' + (o.wait ? '#DDE3EC' : '#FFF6CC') + '"' + LN(bd.d, .7) + '/>'; }).join('') + '<path d="M-7.6,9 H7.6" stroke="' + mix(bd.d, '#2B3A5C', .3) + '" stroke-width="1.8" stroke-linecap="round"/></g>';
      [-17, 17].forEach(function (u) { q = Q(a, F, u, -11.4, 5.8); w += tyre(q[0], q[1], 5.8); });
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
      s += prism(c[0], c[1], 25, 1.6, 51, { top: '#eaf7e2', side: '#AECD90' }, { shadow: false, R: 2.2 });
      g = '<rect rx="2.2" x="-23.6" y="1.6" width="47.2" height="15.6" fill="#4E8847" stroke="#416751" stroke-width="0.74"' + NS + '/>';
      if (i === 0) {
        g += txt(0, 13, o.name || 'ride', 13, { weight: 700, max: 46 }).replace(TXT, '#fff');
        for (k = 0; k < 3; k++) g += '<rect rx="1.4" x="-19" y="' + (21 + k * 9.6) + '" width="7" height="7" fill="#fff" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/><path d="M-8,' + (25 + k * 9.6) + ' h' + (k === 1 ? 20 : 25) + '" stroke="#8DAE74" stroke-width="1.5" stroke-linecap="round"/>' + (k < (o.done || 0) ? '<path d="M-18.6,' + (24.4 + k * 9.6) + ' l2.6,3 l5,-7" fill="none" stroke="#3F7836" stroke-width="1.76" stroke-linecap="round" stroke-linejoin="round"/>' : '');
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
    s += '<g transform="translate(' + P(c) + ') skewY(-26.57)"><rect x="-9" y="-9" width="18" height="18" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.81"/><path d="M0,-6 V6 M-6,0 H6" stroke="#C85448" stroke-width="3.8"/></g>';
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
    o = o || {}; var x = o.x, y = o.y, f = y + 78, s = '', st = o.state || 'plain', H = o.hair || '#9E663B', cape = o.cape || { top: '#d9ecfb', side: '#94BBE2' };
    if (o.highlight) s += ring(x, f, 32, 32);
    // the mirror stands at the back, with its face along U
    var m = Q(x, y, 0, 18); s += prism(m[0], m[1] + 64, 24, 6, 5, WOOD, { sdy: 3, sw: 1.3 }) + prism(m[0], m[1], 23, 2, 64, WOOD, { shadow: false, sw: 1.5 });
    s += '<g transform="' + onLeft(m[0], m[1], 2) + '"><rect x="-18" y="5" width="36" height="46" rx="4" fill="#DCEBF5" stroke="#8F9CB4" stroke-width="0.81"' + NS + '/><path d="M-12,30 L4,10 M-4,34 L10,16" stroke="#fff" stroke-width="3" stroke-linecap="round"/></g>';
    var c = Q(x, f, 0, -6), cx = c[0], cy = c[1];
    var RD = { top: '#A3B1CC', side: '#7688AB' };
    s += cyl(cx, cy - 4, 15, 4, 'slab', {}) + pipe('M' + P([cx, cy - 5]) + ' V' + n(cy - 15), '#B9C3D4', 4.6);
    s += prism(cx, cy - 21, 13, 13, 6, RD, { shadow: false, R: 4 });
    if (o.empty) { var e = Q(cx, cy, 0, 10); return wrapG('ido-salonchair', s + prism(e[0], e[1] - 46, 12, 3, 26, RD, { shadow: false, R: 3 }), o); }
    // the customer sits; the cape lies over the body and the knees
    var cp = cape.side, sk = o.skin || 'light', hc = st === 'done' ? '#C96A5E' : H;
    s += '<g transform="translate(' + P([cx + 1, cy - 3]) + ') scale(-.95 .95) translate(0 14)">' + PRO.K.Figure(0, 0, { top: cp, topD: mix(cp, '#2B3A5C', .2), pants: '#5B6C8F', pantsD: '#4A5A7C', skin: { light: '#E6BD9E', mid: '#C99B7C', deep: '#A3775A' }[sk] || sk, skinD: { light: '#CDA083', mid: '#B08262', deep: '#8C6248' }[sk] || sk, hair: hc, long: st === 'plain', sit: 'legs' });
    s += vol('M-2,-63.4 Q-8.4,-61.6 -9.4,-56 Q-12,-44 -11.4,-31 Q-3,-27.4 6,-27.6 Q14,-27 17.6,-29.4 Q18.4,-37 13.8,-42 Q9.6,-49 8.8,-57 Q7.4,-62 4.4,-63.4 Q1,-61.6 -2,-63.4 Z', cp, .9) + '<path d="M-2.4,-50 Q-4.4,-40 -3.6,-30 M5,-46 Q6.4,-38 6,-29" fill="none" stroke="' + PRO.tone(cp) + '" stroke-width=".8" stroke-opacity=".6" stroke-linecap="round"/><path d="M-2,-63 Q1,-60.6 4.6,-63" fill="none" stroke="' + cape.top + '" stroke-width="2.4" stroke-linecap="round"/>';
    if (st === 'soak') s += vol('M-4.4,-70 Q-7,-82.6 1.8,-83.2 Q9.6,-83 8.4,-74 Q4,-76.4 -.4,-74.4 Q-2.4,-72.6 -4.4,-70 Z', '#ECAAC2', .9) + '<path d="M-1,-76 l.6,-4.4 M3,-76.8 l.4,-4.6 M6.4,-76 l-.2,-4" stroke="#B9768F" stroke-width=".8" stroke-linecap="round"/>';
    if (st === 'braid') s += '<path d="M-3,-70 Q-12,-62 -10.6,-48 T-14,-20" fill="none" stroke="' + PRO.tone(H) + '" stroke-width="7.4" stroke-linecap="round"/><path d="M-3,-70 Q-12,-62 -10.6,-48 T-14,-20" fill="none" stroke="' + H + '" stroke-width="6" stroke-linecap="round"/><path d="M-3,-70 Q-12,-62 -10.6,-48 T-14,-20" fill="none" stroke="' + mix(H, '#FFFFFF', .35) + '" stroke-width="3.4" stroke-dasharray="2.6 3.2"/><circle cx="-14" cy="-19" r="2.8" fill="#E38176"/>';
    s += '</g>';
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
    s += prism(x, y, hu, hv, 8, { top: '#D5E8C4', side: '#AECD90' }, { R: 9 });
    var sh = 'M-58,2 Q-50,-18 -22,-22 Q-6,-34 18,-29 Q36,-27 44,-13 Q62,-6 56,8 Q50,20 26,22 Q8,36 -16,29 Q-36,29 -42,17 Q-56,14 -58,2 Z';
    s += '<g transform="translate(' + P([x, y]) + ')"><path d="' + sh + '" fill="#E9DEBF" stroke="#C9BE97" stroke-width=".8"/><path d="' + sh + '" transform="translate(0 1.4) scale(.945 .93)" fill="#C7E2F0" stroke="#86B7D0" stroke-width=".9"/><path d="M-30,-8 q5,-3 10,0 t10,0 M12,14 q5,-3 10,0 t10,0 M-18,20 q4,-3 8,0 M24,-15 q4,-3 8,0" fill="none" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/></g>';
    var pier = Q(x, y - 3, 30, -28); s += prism(pier[0], pier[1], 5, 14, 3, WOOD, { shadow: false, R: 1.6 }) + '<path d="' + [-8, -3, 2, 7].map(function (v) { return seg(Q(pier[0], pier[1], -4, v), Q(pier[0], pier[1], 4, v)); }).join(' ') + '" stroke="#B99F7C" stroke-width=".8"/>';
    var boat = function (bx, by, k) {
      var C = ['#D9796D', '#7D9ED0', '#E8B96C', '#9C86C2'][k % 4], H = ['#3A2F2B', '#9E663B', '#D3A658', '#3A2F2B'][k % 4], F = by + 7, q;
      var g = hull(bx, F, -12, 14, 5.4, 6, body3(C), { deck: '#C9A87C' }); q = Q(bx, F, -1, 0, 5.4);
      g += bust(q[0], q[1], .62, { skin: ['light', 'deep', 'mid', 'light'][k % 4], shirt: '#E69251', hair: H });
      return g + pipe(seg(Q(bx, F, 1, 5, 7), Q(bx, F, -1, 15, 1)), '#D9BE95', 1.2) + pipe(seg(Q(bx, F, 1, -5, 7), Q(bx, F, -1, -14, 1)), '#D9BE95', 1.2);
    };
    var S0 = [[0, -14], [-26, 1], [24, 4], [-2, 16], [-12, -6], [12, -8], [10, 8], [-16, 12]];
    var L = S0.slice(0, m).map(function (p, k) { return [p[0], p[1], k]; }).sort(function (a, b) { return a[1] - b[1]; });
    for (i = 0; i < L.length; i++) s += boat(x + L[i][0], y + L[i][1], L[i][2]);
    if (o.crash) s += '<path d="M' + P([x + 2, y - 34]) + ' l3,7 l7,-3 l-3,7 l7,3 l-7,3 l3,7 l-7,-3 l-3,7 l-3,-7 l-7,3 l3,-7 l-7,-3 l7,-3 l-3,-7 l7,3 Z" transform="translate(0 2)" fill="#FBD86F" stroke="#D9884E" stroke-width="1.2" stroke-linejoin="round"/>';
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
    var vest = function (a, b, c) { return '<path d="M' + (a - 6) + ',' + b + ' h4 l2,4 l2,-4 h4 l1.4,7 v9.5 h-14.8 v-9.5 Z" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + a + ',' + (b + 4) + ' v12.5 M' + (a - 7) + ',' + (b + 10) + ' h14" stroke="#FCE9B0" stroke-width="1.3"/>'; };
    [-30, 30].forEach(function (u) { var q = Q(x, y + 48, u, 0); s += prism(q[0], q[1] + 12, 3, 12, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(q[0], q[1], 2.4, 2.4, 13, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, 2.4, 50, WOOD, { shadow: false, R: 2.4 });
    for (i = 0; i < 8; i++) { a = -27 + (i % 4) * 18; b = 5 + Math.floor(i / 4) * 23; g += '<circle cx="' + a + '" cy="' + (b - 1) + '" r="1.7" fill="#B08D62" stroke="#8B7354" stroke-width=".6"/>'; if (i < m) g += vest(a, b, '#E69251'); }
    for (i = 0; i < Math.min(3, o.extra || 0); i++) g += vest(-18 + i * 18, -17, '#EE786D');
    return wrapG('ido-vestrack', s + '<g transform="' + onLeft(x, y, 2.4) + '">' + g + '</g>', o);
  }
  G.vestRack = function (x, y) { return { x: x, y: y, a: 44, t: 66, parts: [{ hu: 37, hv: 2.4, t: 50 }, { z: 50, hu: 34, hv: 12, t: 16 }] }; };
  // end VestRack

  // begin Pet
  // A pet that sits and looks at the reader, for Pet and VetTable. (x, f) is the point on the floor between its feet.
  function petFig(x, f, o) {
    var cat = o.pet === 'cat', C = cat ? '#E8AB6A' : '#C2946B', D2 = cat ? '#D08F4C' : '#865B3C', s = '';
    var cr = '#FFF3E0', F2 = '#4A4456', paw = function (cx) { return '<path d="M' + (cx - 5) + ',.6 q-.6,-4.6 4.6,-4.8 q5.6,0 5.4,4.4 q0,1.8 -2,1.8 h-6 q-1.8,0 -2,-1.4 Z" fill="' + cr + '"' + LN(C, .7) + '/>'; };
    s += gs(0, 1, 15, 5) + (cat ? pipe('M11,-6 Q24,-6 21,-20 Q20,-27 15,-25', C, 4.8) : pipe('M11,-8 Q19,-11 21,-19', C, 4));
    s += vol('M-9,-23 Q-15.4,-9 -13,-3 Q-12.4,0 -9,0 H9 Q12.4,0 13,-3 Q15.4,-9 9,-23 Z', C, .9) + '<path d="M-5,-20 Q-7.4,-9 -4.6,-3 H4.6 Q7.4,-9 5,-20 Z" fill="' + cr + '"/>' + paw(-6);
    s += o.hurt ? '<rect x="1.4" y="-10" width="10" height="11.6" rx="4.4" fill="#fff" stroke="#8F9CB4" stroke-width=".8"/><path d="M2,-6.4 l9,2 M2,-2.6 l9,2" stroke="#A9B4C8" stroke-width=".8"/><circle cx="6.6" cy="-4" r="1.8" fill="#C96A5E"/>' : paw(6);
    if (cat) s += '<path d="M-11.4,-31 L-11.8,-43 Q-11.6,-46 -9.2,-44.4 L-2,-39 H2 L9.2,-44.4 Q11.6,-46 11.8,-43 L11.4,-31 Z" fill="' + C + '"' + LN(C, .9) + '/><path d="M-9.4,-41.6 L-9,-36 L-5,-38.4 Z M9.4,-41.6 L9,-36 L5,-38.4 Z" fill="#F2C3AE"/>';
    s += vol('M0,-40.6 Q11.4,-40.4 12.4,-30.6 Q12.8,-24 7,-21 Q0,-18 -7,-21 Q-12.8,-24 -12.4,-30.6 Q-11.4,-40.4 0,-40.6 Z', C, .9);
    s += cat ? '<path d="M-3.4,-39.4 v4 M0,-40 v5 M3.4,-39.4 v4" stroke="' + D2 + '" stroke-width="1.6" stroke-linecap="round"/><ellipse cx="0" cy="-25" rx="5" ry="3.4" fill="' + cr + '"/><path d="M-15.6,-27.6 l6,.8 M-15.6,-23.8 l6,-.8 M15.6,-27.6 l-6,.8 M15.6,-23.8 l-6,-.8" stroke="#A9927C" stroke-width=".7" stroke-linecap="round"/>' : '<path d="M-9,-38.6 Q-17.6,-38 -16.8,-26 Q-16,-20.6 -12.6,-22 Q-9.6,-24.6 -9.4,-30 Z M9,-38.6 Q17.6,-38 16.8,-26 Q16,-20.6 12.6,-22 Q9.6,-24.6 9.4,-30 Z" fill="' + D2 + '"' + LN(D2, .8) + '/><ellipse cx="0" cy="-25.6" rx="6" ry="4.6" fill="' + cr + '"/>';
    s += o.hurt ? '<path d="M-6.6,-31.6 q2,1.8 4,.6 M6.6,-31.6 q-2,1.8 -4,.6" fill="none" stroke="' + F2 + '" stroke-width="1" stroke-linecap="round"/><path d="M-2.6,-22.4 q2.6,-2 5.2,0" fill="none" stroke="' + F2 + '" stroke-width=".8" stroke-linecap="round"/>' : '<circle cx="-4.6" cy="-31" r="1.4" fill="' + F2 + '"/><circle cx="4.6" cy="-31" r="1.4" fill="' + F2 + '"/><path d="M-2.8,-24.4 q1.4,1.6 2.8,0 q1.4,1.6 2.8,0" fill="none" stroke="' + F2 + '" stroke-width=".8" stroke-linecap="round"/>';
    s += '<path d="M-1.8,-28.2 h3.6 q-.3,2 -1.8,2.4 q-1.5,-.4 -1.8,-2.4 Z" fill="#8A5648"/><path d="M-9.2,-19.8 Q0,-15.4 9.2,-19.8" fill="none" stroke="#C96A5E" stroke-width="2.8" stroke-linecap="round"/>';
    if (o.tag) s += '<rect x="-6" y="-17.6" width="12" height="11" rx="2.6" fill="#FBD86F" stroke="#B9965A" stroke-width=".8"/><circle cx="0" cy="-13.4" r="1.9" fill="none" stroke="#8A6A2E" stroke-width="1"/><path d="M0,-11.4 v3" stroke="#8A6A2E" stroke-width="1" stroke-linecap="round"/>';
    return '<g transform="translate(' + P([x, f]) + ')">' + s + '</g>';
  }
  // Pet: a dog or a cat on a cushion. In this course: a virtual thread that needs its carrier.
  // o: pet ('dog' default | 'cat'), hurt (a bandage on one paw), tag (the yellow tag of the lock hangs on its collar), highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 48. Outline G.pet(x, y).
  function Pet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 48, 27, 27);
    s += prism(x, y + 43, 19, 19, 5, { top: '#E3D8F2', side: '#B8A5D6' }, { R: 8 }) + PRO.plate(x, y + 48, -15.4, 15.4, -15.4, 15.4, 5.1, '#EDE5F7', { R: 7 }) + petFig(x, y + 46, o);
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
    s += prism(x, y + 44, 33, 21, 7, { top: '#eef3f8', side: '#AAC9E9' }, { shadow: false, sw: 1.5 });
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
    k.coat = true; s = D.Person(k);
    if (o.tag) s += '<rect x="' + n(x - 12) + '" y="' + n(t - 35) + '" width="13" height="13" rx="2" fill="#FBD86F" stroke="#B9965A" stroke-width="0.8"/><circle cx="' + n(x - 5.5) + '" cy="' + n(t - 30.4) + '" r="2.4" fill="none" stroke="#8A6A2E" stroke-width="1"/><path d="M' + P([x - 5.5, t - 28]) + ' v4" stroke="#8A6A2E" stroke-width="1"/>';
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
    function fig(a, b) { return mini(x + a, y + b + 1, .44, { pose: 'walk', shirt: '#E17D47', hat: 'knit', hatC: '#4A6FBD', skin: 'light' }); }
    if (o.highlight) s += ring(x, f - 22, 44, 44);
    s += PRO.shade(x, f - 23, -26, 27, -26, 26, 0, .26);
    var q = function (l) { return l.map(function (p) { return [x + p[0], y + p[1]]; }); }, id = PRO.newId(), out = PRO.poly(q([[0, -1], [-14, 23], [-25, 35], [-36, 52], [-53, 69], [-28, 81], [2, 93], [30, 81], [53, 69], [37, 53], [25, 38], [16, 25]]), 6), ga = PRO.across([[0, '#C6D0DF'], [1, '#AAB7CC']]), gb = PRO.across([[0, '#8E9DB8'], [1, '#7788A6']]);
    s += '<defs>' + ga.d + gb.d + '<clipPath id="' + id + '"><path d="' + out + '"/></clipPath></defs><g clip-path="url(#' + id + ')"><path d="' + out + '" fill="url(#' + ga.id + ')"/>';
    s += '<path d="M' + P([x, y - 4]) + ' Q' + P([x + 5, y + 14]) + ' ' + P([x + 3, y + 28]) + ' Q' + P([x + 11, y + 46]) + ' ' + P([x + 6, y + 62]) + ' Q' + P([x + 8, y + 80]) + ' ' + P([x + 2, y + 96]) + ' H' + n(x + 60) + ' V' + n(y - 4) + ' Z" fill="url(#' + gb.id + ')"/>';
    s += '<path d="M' + P([x - 30, y + 56]) + ' q6,-6 10,-2 M' + P([x - 38, y + 68]) + ' q8,-6 12,0 M' + P([x + 16, y + 56]) + ' q6,-2 10,4 M' + P([x + 22, y + 72]) + ' q6,-4 12,0" fill="none" stroke="#fff" stroke-opacity=".4" stroke-width="1.6" stroke-linecap="round"/>';
    // the snow: white on the side in the light, blue in the shade
    var sn2 = 'M' + P([x, y - 4]) + ' L' + P([x - 34, y + 34]) + ' Q' + P([x - 22, y + 40]) + ' ' + P([x - 17, y + 34]) + ' Q' + P([x - 12, y + 32]) + ' ' + P([x - 9, y + 39]) + ' Q' + P([x - 6, y + 43]) + ' ' + P([x - 2, y + 35]) + ' Q' + P([x + 1, y + 31]) + ' ' + P([x + 5, y + 40]) + ' Q' + P([x + 8, y + 45]) + ' ' + P([x + 12, y + 36]) + ' Q' + P([x + 16, y + 33]) + ' ' + P([x + 20, y + 38]) + ' Q' + P([x + 24, y + 42]) + ' ' + P([x + 34, y + 38]) + ' Z';
    s += '<path d="' + sn2 + '" fill="#FFFFFF" stroke="#A9B7CD" stroke-width=".7"/><path d="M' + P([x, y - 4]) + ' Q' + P([x + 5, y + 14]) + ' ' + P([x + 3, y + 28]) + ' L' + P([x + 5, y + 40]) + ' Q' + P([x + 8, y + 45]) + ' ' + P([x + 12, y + 36]) + ' Q' + P([x + 16, y + 33]) + ' ' + P([x + 20, y + 38]) + ' Q' + P([x + 24, y + 42]) + ' ' + P([x + 34, y + 38]) + ' Z" fill="#D9E4F2"/></g>';
    s += '<path d="' + out + '" fill="none" stroke="#66769A" stroke-width="1"/>';
    s += '<path d="M' + P([x - 12, f - 8]) + ' Q' + P([x - 28, f - 17]) + ' ' + P([x - 24, f - 23]) + ' Q' + P([x - 18, f - 28]) + ' ' + P([x - 7, f - 31]) + ' Q' + P([x - 6, f - 37]) + ' ' + P([x - 16, f - 43]) + ' Q' + P([x - 17, f - 48]) + ' ' + P([x - 9, f - 52]) + '" fill="none" stroke="#FFF3D6" stroke-width="2.8" stroke-linecap="round" stroke-dasharray="4.6 4.4"/>';
    if (o.flag) s += pipe('M' + P([x, y + 1]) + ' V' + n(y - 17), '#A9B4C8', 1.2) + '<path d="M' + P([x, y - 17]) + ' q7,-1.4 14,3.4 q-7,1.4 -14,5.6 Z" fill="#EFB95C" stroke="#B48A45" stroke-width="0.74" stroke-linejoin="round"/>';
    if (o.climber === 'low') s += fig(-16, 78); else if (o.climber) s += fig(-13, 49);
    if (o.storm) {
      s += puff([[-26, 5, 11], [-10, -3, 13], [10, -3, 13], [27, 3, 11], [-4, 7, 9], [12, 7, 9]].map(function (c) { return [x + c[0], y + c[1], c[2]]; }), '#8E9DB8', '#6A7A9A') + '<path d="M' + P([x - 32, y]) + ' q4,-7 11,-6 M' + P([x - 14, y - 10]) + ' q5,-5 12,-3" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.8" stroke-linecap="round"/>';
      for (i = 0; i < 8; i++) s += '<circle cx="' + n(x + sn[i][0]) + '" cy="' + n(y + sn[i][1]) + '" r="2.1" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"/>';
    }
    return wrapG('ido-mountain', s, o);
  }
  G.mountain = function (x, y) { return { x: x, y: y, a: 54, t: 70, hu: 34, hv: 34 }; };
  // end Mountain

  // begin Helicopter
  // Helicopter: a red rescue helicopter that looks to the right. In this course: the job that the code can start only when each check is good.
  // o: fly (true: it is in the air, and the blades turn), highlight, enter, dim. (x, y) is the top of the mast; floor at y + 56. Outline G.helicopter(x, y).
  function Helicopter(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', k = o.fly ? -12 : 0, C = '#D9796D';
    if (o.highlight) s += ring(x, y + 56, 32, 26);
    s += prism(x, y + 53, 26, 20, 3, { top: '#DFE5EE', side: '#A9B4C4' }, {});
    s += '<path d="M' + P([x - 11, y + 50]) + ' L' + P([x, y + 44.5]) + ' M' + P([x - 5, y + 47.2]) + ' L' + P([x + 8, y + 53.5]) + ' M' + P([x + 1, y + 57]) + ' L' + P([x + 14, y + 50.5]) + '" stroke="#EFB95C" stroke-width="2.4" stroke-linecap="round"/>';
    s += '<g transform="translate(' + P([x, y + k]) + ')">' + pipe('M-10,38 L-12,46 M10,38 L12,46', '#A9B4C8', 1.8) + pipe('M-22,46 H20 Q25,46 26,42', '#A9B4C8', 2);
    // the tail with its fin and the small propeller
    s += vol('M-14,18 L-45,14.6 Q-48,14.6 -48,17.6 Q-48,20.4 -45,21 L-14,32 Z', C, .9, .1) + vol('M-43,16.6 L-50,6.4 Q-50.6,4.6 -48.4,4.6 H-45 Q-43.4,4.6 -42.4,6 L-36.6,16.6 Z', '#EEF2F7', .8) + '<circle cx="-46" cy="17.6" r="5.6" fill="#DDE4EE" fill-opacity=".75" stroke="#A9B4C8" stroke-width=".8"/><circle cx="-46" cy="17.6" r="1.5" fill="#7E8CA8"/>';
    s += vol('M-19,26 Q-19,12 -4,12 H8 Q25,12 30,28 Q31,40 16,41 H-8 Q-19,40 -19,26 Z', C, 1) + '<path d="M-18.6,29 Q4,34 30,31 Q28.6,40.4 16,40.6 H-8 Q-18,39.6 -18.6,29 Z" fill="#F7E3DF" fill-opacity=".85"/>';
    s += '<path d="M8,14.6 Q22,14.6 27.4,28 H9.6 Q8,28 8,26.4 Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".8" stroke-linejoin="round"/><path d="M12,25.6 L17.6,17" stroke="#fff" stroke-width="2" stroke-linecap="round"/>';
    s += '<rect x="-14" y="16.4" width="16" height="16" rx="3" fill="#fff"' + LN('#fff', .8) + '/><path d="M-6,20.2 v8.4 M-10.2,24.4 h8.4" stroke="#C96A5E" stroke-width="3.2" stroke-linecap="round"/><path d="M4.8,15 V38" stroke="' + PRO.tone(C) + '" stroke-width=".7" stroke-opacity=".6"/>';
    s += pipe('M0,12 V3', '#A9B4C8', 2.4) + '<path d="M-6,12.6 Q-5,9.6 0,9.6 Q5,9.6 6,12.6 Z" fill="#C5CEDC"' + LN('#C5CEDC', .7) + '/>';
    s += o.fly ? '<ellipse cx="0" cy="2" rx="46" ry="7" fill="#B9C9E0" opacity=".45"/>' + pipe('M-43,0 L43,4 M-29,7 L29,-3', '#DDE4EE', 1.8) : pipe('M-43,0 L43,4', '#C3CCDA', 2.6);
    s += el(0, 2, 2.8, 2.6, '#EEF2F7', .8) + '</g>';
    return wrapG('ido-helicopter', s, o);
  }
  G.helicopter = function (x, y) { return { x: x, y: y, a: 46, t: 56, hu: 26, hv: 20 }; };
  // end Helicopter

  // begin SnowSeat
  // SnowSeat: a hiker who sits in the snow with a red hat. In this course: the request that waits for its answer.
  // o: warm (true: no snow, a blanket and a hot cup), highlight, enter, dim. (x, y) is the top of the hat; floor at y + 44. Outline G.snowSeat(x, y).
  function SnowSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', w = o.warm, S0 = { top: '#F6FAFF', side: '#C3D3E8' }, flake = function (a, b) { return '<circle cx="' + n(x + a) + '" cy="' + n(y + b) + '" r="1.9" fill="#fff" stroke="#A9B7CD" stroke-width="0.7"/>'; };
    if (o.highlight) s += ring(x, y + 44, 28, 28);
    s += prism(x, y + 40, 20, 20, 4, w ? { top: '#EBD5AF', side: '#C6A67A' } : S0, { R: 8 });
    // the snow behind, the hiker, the snow over the legs (or a blanket and a cup)
    if (!w) s += vol('M' + P([x - 21, y + 41]) + ' Q' + P([x - 20, y + 25]) + ' ' + P([x - 9, y + 25]) + ' Q' + P([x + 4, y + 20]) + ' ' + P([x + 12, y + 27]) + ' Q' + P([x + 21, y + 28]) + ' ' + P([x + 21, y + 41]) + ' Z', '#E9F0F9', .8);
    s += mini(x - 2, y + 48, 1.02, { sit: true, face: 'right', shirt: w ? '#E8B96C' : '#6F8FC4', legs: '#6B7894', skin: 'light', hat: 'knit', hatC: '#C96A5E', scarf: w ? null : '#48689E', pose: w ? 'hold' : null, thing: w ? '<path d="M12,-56 h9 v5 q0,4 -4.5,4 q-4.5,0 -4.5,-4 Z" fill="#fff" stroke="#8F9CB4" stroke-width=".9"/><path d="M14.6,-59 q-1.6,-2 0,-4 M18.4,-59 q-1.6,-2 0,-4" fill="none" stroke="#A9B4C8" stroke-width="1" stroke-linecap="round"/>' : null });
    s += w ? vol('M' + P([x - 6, y + 28]) + ' Q' + P([x + 5, y + 25.4]) + ' ' + P([x + 13, y + 29.6]) + ' Q' + P([x + 15.6, y + 33]) + ' ' + P([x + 15.4, y + 42]) + ' Q' + P([x + 9, y + 45.4]) + ' ' + P([x + 1, y + 43]) + ' Q' + P([x + 1, y + 37]) + ' ' + P([x - 4, y + 36.4]) + ' Q' + P([x - 8.4, y + 34]) + ' ' + P([x - 6, y + 28]) + ' Z', '#8FB58A', .8) + '<path d="M' + P([x + 2.4, y + 36]) + ' q6,2.6 12.4,.4 M' + P([x + 2.4, y + 40]) + ' q6,2.6 12.4,.4" fill="none" stroke="#E9F2E4" stroke-width="1.2" stroke-linecap="round"/>' :
      vol('M' + P([x - 21, y + 43]) + ' Q' + P([x - 20, y + 32]) + ' ' + P([x - 11, y + 34]) + ' Q' + P([x - 2, y + 28]) + ' ' + P([x + 8, y + 33]) + ' Q' + P([x + 20, y + 31]) + ' ' + P([x + 21, y + 43]) + ' Q' + P([x, y + 53]) + ' ' + P([x - 21, y + 43]) + ' Z', '#F4F8FD', .8) + flake(-20, 8) + flake(19, 14) + flake(15, -4) + flake(-13, -3);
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
    s += prism(x, y + 5, 20, 13, 19, { top: '#E6C99A', side: '#BE9B6C' }, { sdy: 4, sw: 1.4 }) + prism(x, y, 25, 17, 5, { top: '#F2DDB7', side: '#CCA874' }, { shadow: false, sw: 1.4 });
    s += cyl(x, y - 1.6, 12.4, 3, { top: '#DFE5EE', side: '#8E9DB8' }, { shadow: false }) + el(x, y - 1.6, 13, 5.6, '#EDF1F7', 0);
    if (k === 'broken') s += '<g transform="translate(' + P([x, y]) + ')"><path d="M-12,0 L-10,-12 L-5,-7 L-1,-11 L1,1 Q-6,5 -12,0 Z M4,2 L5,-8 L9,-5 L12,-9 L12,-1 Q9,3 4,2 Z M-5,6 l5,-3 l3,4 Z" fill="#b9b2a8" stroke="#7D8088" stroke-width="0.87" stroke-linejoin="round"/></g>';
    else if (m) {
      s += '<g transform="translate(' + P([x, y - 2]) + ')">' + pipe('M9,-19 Q20,-19 18,-10 Q16,-4 8,-5', m, 2.8) + vol('M-11,-23 L-9.4,-2 Q-9,0 -7,1 Q0,3.6 7,1 Q9,0 9.4,-2 L11,-23 Z', m, .9) + el(0, -23, 11, 4, mix(m, '#FFFFFF', .4), .9) + el(0, -22.6, 9, 3, k === 'done' ? '#F0CDB8' : '#A39C92', 0);
      s += k === 'paint' ? '<path d="M-10,-15 Q0,-11 10,-15 M-9.4,-8 Q0,-4 9.4,-8" fill="none" stroke="#507CBB" stroke-width="2.6"/>' : k === 'done' ? '<path d="M0,-3.6 C-9,-9 -6,-16 0,-12.4 C6,-16 9,-9 0,-3.6 Z" fill="#C85448" stroke="#824B51" stroke-width="0.68"/><path d="M-17,-27 l-4,-4 M-18,-20 h-5 M16,-27 l4,-4" stroke="#D9A74A" stroke-width="1.6" stroke-linecap="round"/>' : '';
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
    s += prism(x, y, 30, 8, 62, { top: '#F2DDB7', side: '#C9A87C' }, { R: 3.4 });
    g += inside(-26.4, 3.6, 52.8, 55, '#C9A87C', [20, 39]);
    for (i = 0; i < m; i++) { a = -20.5 + (i % 4) * 13.2; b = 58.2 - Math.floor(i / 4) * 19; g += '<path d="M' + (a + 4) + ',' + (b - 9) + ' q5,0 4,3.6 q-1,2.6 -4.4,2" fill="none" stroke="#d9d2c6" stroke-width="1.28"/><path d="M' + (a - 4.6) + ',' + (b - 11) + ' h9.2 l-1,11 h-7.2 Z" fill="' + ['#d9d2c6', '#EEC9AB', '#cfe0f2', '#d9d2c6'][(i * 3) % 4] + '" stroke="' + PRO.tone(['#d9d2c6', '#EEC9AB', '#cfe0f2', '#d9d2c6'][(i * 3) % 4]) + '" stroke-width="0.68" stroke-linejoin="round"/>'; }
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
    s += prism(x, y, 28, 18, 56, { top: '#E3A489', side: '#BF6F54' }, { R: 3.8 }) + PRO.shade(x, y + 56, 4, 22, -14, 4, 56, .2) + prism(c[0], c[1] - 15, 7, 7, 15, { top: '#D99A80', side: '#B8705A' }, { shadow: false, R: 3 }) + '<path d="' + PRO.poly([Q(c[0], c[1] - 15, -4, -4), Q(c[0], c[1] - 15, -4, 4), Q(c[0], c[1] - 15, 4, 4), Q(c[0], c[1] - 15, 4, -4)], 2) + '" fill="#7A5146"/>';
    for (i = 1; i < 7; i++) { g += 'M-25.4,' + i * 8 + ' H24.8 '; for (j = -21 + (i % 2) * 7; j < 24; j += 14) g += 'M' + j + ',' + ((i - 1) * 8 + (i === 1 ? 2.4 : 0)) + ' v' + (i === 1 ? 5.6 : 8) + ' '; }
    g = '<path d="' + g + '" stroke="#E3B09C" stroke-opacity=".8" stroke-width="0.9" stroke-linecap="round" fill="none"/>';
    g += '<path d="M-24,52 V31 Q-24,15 0,15 Q24,15 24,31 V52 Z" fill="#D9D2C8" stroke="#A39A8E" stroke-width="0.93" stroke-linejoin="round"/><path d="M-20.5,50 V32 Q-20.5,18.5 0,18.5 Q20.5,18.5 20.5,32 V50 Z" fill="' + (hot ? '#EA9F56' : '#7A6A66') + '" stroke="' + PRO.tone((hot ? '#EA9F56' : '#7A6A66')) + '" stroke-width="0.74"/>';
    if (hot) g += '<path d="M-17,50 q2,-9 5,-3 q3,-10 6,-2 q3,-10 6,-1 q3,-10 6,-1 q3,-9 6,-1 q3,-5 5,8 Z" fill="#FAD579" opacity=".85"/>';
    g += '<path d="M-20,35.6 H20" stroke="#A98F7C" stroke-width="1.8"/>';
    for (i = 0; i < m; i++) { a = -15 + (i % 5) * 7.5; b = i < 5 ? 49.4 : 35; g += '<path d="M' + (a - 2.9) + ',' + (b - 8) + ' h5.8 l-.7,8 h-4.4 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.62" stroke-linejoin="round"/>'; }
    if (o.count) g += '<rect x="-12" y="1.5" width="24" height="12.5" rx="3" fill="#2F3B56" stroke="#26314A" stroke-width="0.68"/>' + txt(0, 12.4, o.count, 12.5, { weight: 700, max: 21 }).replace(TXT, '#FAD579');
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
    [-22, 22].forEach(function (u) { e = Q(x, y, u, 0); s += prism(e[0], e[1] + 52, 5, 8, 4, 'slab', { sdy: 2, sw: 1.2 }) + prism(e[0], e[1] + 30, 2.4, 2.4, 22, { top: '#F2DDB7', side: '#BE9B6C' }, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 31, 2.4, 36, { top: '#F2DDB7', side: '#D4AC77' }, { shadow: false, R: 2.4 }); g += '<rect x="-28.4" y="2.4" width="56.8" height="31" rx="2" fill="#E6D0AE" stroke="#B99F7C" stroke-width=".7"/>';
    for (i = 0; i < 10; i++) {
      a = -23.6 + (i % 5) * 11.8; b = 10 + Math.floor(i / 5) * 16;
      g += '<circle cx="' + a + '" cy="' + (b - 4) + '" r="1.8" fill="#B08D62" stroke="#8B7354" stroke-width=".6"/>';
      if (i < m) g += '<circle cx="' + a + '" cy="' + b + '" r="5" fill="#EFB95C" stroke="#9C8460" stroke-width="0.74"/><circle cx="' + a + '" cy="' + b + '" r="2.2" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1"/>';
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
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', m = Math.max(0, Math.min(9, o.boxes == null ? 9 : o.boxes)), i, a, b, C = ['#EDB38C', '#AAC9E9', '#C2E2B8'];
    if (o.highlight) s += ring(x, y + 66, 40, 22);
    s += prism(x, y, 32, 10, 66, { top: '#F2DDB7', side: '#C9A87C' }, { R: 3.4 });
    g += inside(-28.4, 3.6, 56.8, 59, o.dark ? '#7C87A0' : '#C9A87C', [21.6, 42]);
    for (i = 0; i < m; i++) { a = -26.6 + (i % 3) * 18.2; b = 62 - Math.floor(i / 3) * 20.4; g += '<g' + (o.dark ? ' opacity=".5"' : '') + '><rect rx="1.8" x="' + a + '" y="' + (b - 10) + '" width="16.8" height="10" fill="' + C[(i * 2) % 3] + '" stroke="' + PRO.tone(C[(i * 2) % 3]) + '" stroke-width="0.68"' + NS + '/><rect x="' + (a - .8) + '" y="' + (b - 13) + '" width="18.4" height="4" rx=".8" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"' + NS + '/></g>'; }
    s += '<g transform="' + onLeft(x, y, 10) + '">' + g + '</g>';
    return wrapG('ido-shoestore', s, o);
  }
  G.shoeStore = function (x, y) { return { x: x, y: y, a: 36, t: 66, hu: 32, hv: 10 }; };
  // end ShoeStore

  // begin ShoeSeat
  // ShoeSeat: a customer of a shoe shop on a stool. In this course: the collector of a flow, who gets one value at a time.
  // o: shoes ('none' default: only socks | a colour), box (true: an open box next to the stool), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.shoeSeat(x, y).
  function ShoeSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b, k = Object.assign({}, o, { shoes: !o.shoes || o.shoes === 'none' ? '#F4F6FA' : o.shoes });
    if (o.highlight) s += ring(x, y + 64, 30, 26);
    s += prism(x, y + 64, 23, 21, 2, { top: '#F5E3DF', side: '#D8B2AB' }, { R: 8 }) + prism(x, y + 44, 13, 11, 16, { top: '#E09A90', side: '#C97468' }, { shadow: false, R: 5 });
    s += seated(x, y + 47, k);
    if (o.box) { b = Q(x, y + 54, 19, 3); s += prism(b[0], b[1], 8, 5, 8, { top: '#F2C9A8', side: '#EDB38C' }, { shadow: false, R: 1.8 }) + PRO.well(b[0], b[1] + 8, -6.6, 6.6, -3.6, 3.6, 8, 4, 1, '#D9A27C', '#B07C5A'); }
    return wrapG('ido-shoeseat', s, o);
  }
  G.shoeSeat = function (x, y) { return { x: x, y: y, a: 40, t: 66, hu: 23, hv: 21 }; };
  // end ShoeSeat

  // begin DressRack
  // dress: a dress on a hanger, flat. (x, y) is the hook; the hem is at y + 36. c is its colour.
  function dress(x, y, c) {
    var g = function (d, c2, w) { return '<path d="' + d + '" fill="none" stroke="' + c2 + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
    return g('M' + P([x, y]) + ' v3 M' + P([x - 7, y + 7]) + ' L' + P([x, y + 3]) + ' L' + P([x + 7, y + 7]), '#A98F6C', 1.3) + vol('M' + P([x - 5, y + 6]) + ' Q' + P([x, y + 11]) + ' ' + P([x + 5, y + 6]) + ' Q' + P([x + 3.4, y + 11]) + ' ' + P([x + 4, y + 17]) + ' Q' + P([x + 8, y + 25]) + ' ' + P([x + 10, y + 34]) + ' Q' + P([x + 10, y + 35.4]) + ' ' + P([x + 8.6, y + 35.8]) + ' Q' + P([x, y + 38.6]) + ' ' + P([x - 8.6, y + 35.8]) + ' Q' + P([x - 10, y + 35.4]) + ' ' + P([x - 10, y + 34]) + ' Q' + P([x - 8, y + 25]) + ' ' + P([x - 4, y + 17]) + ' Q' + P([x - 3.4, y + 11]) + ' ' + P([x - 5, y + 6]) + ' Z', c, .9) +
      g('M' + P([x - 4, y + 17]) + ' q4,2 8,0 M' + P([x - 2, y + 22]) + ' q-1.6,6 -2.4,12.4 M' + P([x + 2.4, y + 22]) + ' q1.6,6 2.2,12.4', PRO.tone(c), .7);
  }
  // DressRack: a rack on wheels with dresses. In this course: the values that a producer can still give.
  // o: dresses (0 to 4), highlight, enter, dim. It stands along U. (x, y) is the middle of the bar; floor at y + 54. Outline G.dressRack(x, y).
  function DressRack(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.dresses == null ? 4 : o.dresses, i, a, b, C = ['#fff', '#E38176', '#94B8E3', '#FAD579'];
    if (o.highlight) s += ring(x, y + 54, 42, 18);
    [-31, 31].forEach(function (u) { a = Q(x, y, u, 0); b = Q(x, y + 51, u, 0); var e = Q(b[0], b[1], 0, 9), f = Q(b[0], b[1], 0, -9); s += gs(b[0], b[1] + 3, 11, 5) + tyre(e[0], e[1] + 1.4, 2.4, 'v') + tyre(f[0], f[1] + 1.4, 2.4, 'v') + pipe(seg(e, f), '#B9C3D4', 2.6) + pipe(seg(a, b), '#C3CCDA', 2.8); });
    a = Q(x, y, -31, 0); b = Q(x, y, 31, 0);
    for (i = 0; i < m; i++) { var q = Q(x, y, -22 + (4 - m + i) * 14.6, 0); s += dress(q[0], q[1], C[(4 - m + i) % 4]); }
    s += pipe(seg(a, b), '#DDE3EC', 3);
    return wrapG('ido-dressrack', s, o);
  }
  G.dressRack = function (x, y) { return { x: x, y: y, a: 38, t: 54, hu: 32, hv: 9 }; };
  // end DressRack

  // begin CurtainDoor
  // CurtainDoor: a door with a red curtain, and a guard in front of it. In this course: the checker before the collector of a flow.
  // o: guard (false: nobody stands there), open (true: the curtain is at the side), and the options of Person for the guard, highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 82. Outline G.curtainDoor(x, y).
  function CurtainDoor(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, c, i, k = { shirt: o.shirt || 'blue', skin: o.skin || 'deep', hair: o.hair || '#2B2523', glasses: o.glasses, bun: o.bun, face: o.face || 'left', hold: 'none' };
    if (o.highlight) s += ring(x, y + 82, 32, 26);
    s += prism(x, y, 24, 4, 82, { top: '#F6E2A8', side: '#E9C878' }, { R: 3 });
    var id = PRO.newId(), C = '#D9786B', E = '#A8534A';
    g = '<defs><clipPath id="' + id + '"><path d="M-18,79 V13 Q-18,9 -14,9 H14 Q18,9 18,13 V79 Z"/></clipPath></defs><g clip-path="url(#' + id + ')"><rect x="-18" y="9" width="36" height="70" fill="#7A7398"/><rect x="-18" y="9" width="6" height="70" fill="#5F5980"/>';
    if (o.open) g += '<path d="M-20,9 H4 q1,28 -11,35 q-3,18 -1,36 H-20 Z" fill="' + C + '" stroke="' + E + '" stroke-width=".8"/><path d="M-13,10 V79 M-6,10 q-1,20 -5,30" fill="none" stroke="' + E + '" stroke-width="2.2" stroke-opacity=".35"/><path d="M-17,44.6 l9.6,-1" stroke="#F0CE8C" stroke-width="2.4" stroke-linecap="round"/>';
    else { g += '<rect x="-18" y="9" width="36" height="70" fill="' + C + '"/>'; for (i = 0; i < 6; i++) g += '<rect x="' + n(-14.6 + i * 6) + '" y="9" width="2.2" height="70" fill="' + E + '" fill-opacity=".42"/><rect x="' + n(-17.2 + i * 6) + '" y="9" width="1.5" height="70" fill="#fff" fill-opacity=".16"/>'; }
    g += '<path d="M-19,12.4 H19" stroke="#F0CE8C" stroke-width="2.6"/></g><path d="M-18,79 V13 Q-18,9 -14,9 H14 Q18,9 18,13 V79" fill="none" stroke="#B9965A" stroke-width=".9"/>';
    s += '<g transform="' + onLeft(x, y, 4) + '">' + g + '</g>';
    if (o.guard !== false) { c = Q(x, y + 82, 5, -15); k.x = c[0]; k.y = c[1] - 40; k.over = '<path d="M-6.4,-59 L7.6,-40" stroke="#F0CE8C" stroke-width="2.6"/>'; s += D.Person(k); }
    return wrapG('ido-curtaindoor', s, o);
  }
  G.curtainDoor = function (x, y) { return { x: x, y: y, a: 34, t: 86, hu: 26, hv: 18 }; };
  // end CurtainDoor

  // begin ShowSeat
  // ShowSeat: a guest on a golden chair, who can hold up a card. In this course: the collector of a flow, who likes a value or refuses it.
  // o: card ('yes': a heart | 'no': a red cross | 'end': a stop sign | none), gone (true: the chair is empty), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.showSeat(x, y).
  function ShowSeat(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = { top: '#F6E2A8', side: '#E3BE74' }, k = o.card, f = o.look || 1, p = {};
    if (o.highlight) s += ring(x, y + 64, 30, 26);
    s += prism(x, y + 64, 23, 21, 2, { top: '#E3D8F2', side: '#B8A5D6' }, { R: 8 });
    // the chair: three legs, a round back, the seat with a cushion
    s += PRO.shade(x, y + 64, -13, 14, -11, 11, 0, .24);
    [[-10.4, 8.4], [-10.4, -8.4], [10.4, -8.4], [10.4, 8.4]].forEach(function (q) { var b = Q(x, y + 50, q[0], q[1]); s += pipe('M' + P(b) + ' v13', '#E3BE74', 2.4); });
    var c = Q(x, y + 45, -9 * f, f > 0 ? 6 : -6);
    s += vol('M' + P([c[0] - 13, c[1] + 2]) + ' V' + n(y + 19) + ' Q' + P([c[0] - 13, y + 7]) + ' ' + P([c[0], y + 6]) + ' Q' + P([c[0] + 13, y + 7]) + ' ' + P([c[0] + 13, y + 19]) + ' V' + n(c[1] + 2) + ' Z', '#E9C878', .9) + '<path d="M' + P([c[0] - 9.4, c[1]]) + ' V' + n(y + 20) + ' Q' + P([c[0] - 9.4, y + 11]) + ' ' + P([c[0], y + 10]) + ' Q' + P([c[0] + 9.4, y + 11]) + ' ' + P([c[0] + 9.4, y + 20]) + ' V' + n(c[1]) + ' Z" fill="#D9857A" stroke="#B9965A" stroke-width=".7"/>';
    s += prism(x, y + 45, 13, 11, 5, g, { shadow: false, R: 4 }) + prism(x, y + 43, 11, 9, 2.4, { top: '#E8A198', side: '#CF7A6E' }, { shadow: false, R: 4 });
    if (o.gone) return wrapG('ido-showseat', s, o);
    var t = null;
    if (k) {
      var h = f < 0 ? -1 : 1, sg = k === 'yes' ? '<path d="M0,5.6 C-9.6,-1 -5.4,-8 0,-3.6 C5.4,-8 9.6,-1 0,5.6 Z" fill="#D9685E"/>' : k === 'no' ? '<path d="M-4.4,-4.4 L4.4,4.4 M4.4,-4.4 L-4.4,4.4" stroke="#C96A5E" stroke-width="3.2" stroke-linecap="round"/>' : '<circle r="6.6" fill="#C96A5E"/><path d="M-3.8,0 h7.6" stroke="#fff" stroke-width="2.6" stroke-linecap="round"/>';
      t = pipe('M16.4,-47 V-64', '#D9BE95', 1.8) + '<g transform="translate(18.4 -72) scale(' + h + ' 1)"><rect x="-9.6" y="-9.6" width="19.2" height="19.2" rx="3.4" fill="#fff" stroke="#8F9CB4" stroke-width="1"/>' + sg + '</g>';
    }
    s += seated(x, y + 47, Object.assign({}, o, { thing: t }));
    return wrapG('ido-showseat', s, o);
  }
  G.showSeat = function (x, y) { return { x: x, y: y, a: 42, t: 66, hu: 23, hv: 21 }; };
  // end ShowSeat

  // begin WallHatch
  // WallHatch: a piece of a wall with a hatch and a shelf in it. In this course: the channel that flowOn, buffer or channelFlow puts between two coroutines.
  // o: items (0 to 6 small bottles on the shelf), sign (a text of 4 characters at most over the hatch: the places), shut (true: the hatch is closed), paper (true: papers with a curve, and not bottles), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 82. Outline G.wallHatch(x, y).
  function WallHatch(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, m = Math.min(6, o.items || 0), C = ['#EDB38C', '#AAC9E9', '#C2E2B8', '#D8C8F0'], c;
    if (o.highlight) s += ring(x, y + 82, 46, 22);
    var W = { top: '#F8F6F2', side: '#D5DCE7' };
    s += prism(x, y, 38, 6, 82, W, { R: 3.6 });
    g = '<rect x="-32" y="20.4" width="64" height="35" rx="3.4" fill="#FFFFFF"' + LN('#D5DCE7', .8) + '/>' + (o.shut ? '<rect x="-29" y="23" width="58" height="30" rx="2.4" fill="#CDB08A"' + LN('#CDB08A', .9) + '/>' : hole(-29, 23, 58, 30, 8, '#C3CDDC', '#9FAECB'));
    if (o.shut) g += '<path d="M-26,30.5 H26 M-26,38 H26 M-26,45.5 H26" stroke="#A48660" stroke-width="1.1" stroke-linecap="round"/><path d="M-5,49.6 h10" stroke="#8792A8" stroke-width="2" stroke-linecap="round"/>';
    if (o.sign) g += '<rect x="-17" y="3.5" width="34" height="16" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 16, o.sign, 13, { weight: 800, max: 30 });
    s += '<g transform="' + onLeft(x, y, 6) + '">' + g + '</g>';
    c = Q(x, y + 53, 0, -12); s += prism(c[0], c[1], 32, 6, 4, WOOD, { shadow: false, R: 2.4 });
    if (!o.shut) for (i = 0; i < m; i++) { var b = Q(c[0], c[1], -25 + i * 10, 0); if (o.paper) { s += '<path d="M' + P([b[0] - 4, b[1]]) + ' v-11 l9,-3 v11 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + P([b[0] - 2.4, b[1] - 5]) + ' l2,-4 l2,3 l2,-5" fill="none" stroke="#B24838" stroke-width="0.88"/>'; continue; } s += '<path d="M' + P([b[0] - 4, b[1] + 1]) + ' V' + n(b[1] - 9) + ' Q' + P([b[0] - 4, b[1] - 12]) + ' ' + P([b[0] - 2, b[1] - 12]) + ' V' + n(b[1] - 15) + ' H' + n(b[0] + 2) + ' V' + n(b[1] - 12) + ' Q' + P([b[0] + 4, b[1] - 12]) + ' ' + P([b[0] + 4, b[1] - 9]) + ' V' + n(b[1] + 1) + ' Q' + P([b[0], b[1] + 3.4]) + ' ' + P([b[0] - 4, b[1] + 1]) + ' Z" fill="' + C[i % 4] + '" stroke="' + PRO.tone(C[i % 4]) + '" stroke-width="0.74" stroke-linejoin="round"/><rect rx="1" x="' + n(b[0] - 4) + '" y="' + n(b[1] - 8) + '" width="8" height="5" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"/>'; }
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
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y + 4, 18, 11, 30, { top: '#cfe6da', side: '#90B8A2' }, { sdy: 4, sw: 1.5 }) + prism(x, y, 21, 14, 4, { top: '#F2DDB7', side: '#CCA874' }, { shadow: false, sw: 1.4 });
    for (i = 0; i < m; i++) s += prism(Q(x, y, -4, 0)[0], Q(x, y, -4, 0)[1] - 1.8 - i * 2.4, 9, 9, 1.8, PAPER, { shadow: false, R: 1.4 });
    if (m) { t = Q(x, y - (m - 1) * 2.4, -4, 0); s += '<path d="M' + P([t[0] - 9, t[1] + 1]) + ' q3,-4 5,0 t5,0 t5,0 M' + P([t[0] - 5, t[1] + 5]) + ' q3,-4 5,0 t4,0" fill="none" stroke="#8F9CB4" stroke-width="0.9" stroke-linecap="round"/>'; }
    t = Q(x, y - 2, 15, -5); s += pipe('M' + P([t[0] - 2.6, t[1] + .4]) + ' l5.6,4.8', '#B98A5E', 2.4) + '<ellipse cx="' + n(t[0] - 7) + '" cy="' + n(t[1] - 3) + '" rx="5.4" ry="4.2" fill="#E3F0FA" stroke="#8592AB" stroke-width="1.8"/><path d="M' + P([t[0] - 10, t[1] - 4]) + ' q1.4,-1.8 3.4,-1.8" fill="none" stroke="#fff" stroke-width="1.1" stroke-linecap="round"/>';
    return wrapG('ido-notereader', s, o);
  }
  G.noteReader = function (x, y) { return { x: x, y: y, a: 44, t: 34, hu: 21, hv: 16 }; };
  // end NoteReader

  // begin SushiBelt
  // plate: a small plate with two pieces of sushi. k changes the colour of the plate.
  function plate(x, y, k) {
    var C = ['#94B8E3', '#EAA69D', '#C2E2B8', '#FAD579'][k % 4];
    return el(x, y + 1.8, 8.6, 4.6, mix(C, '#2B3A5C', .22), .7) + el(x, y, 8.6, 4.6, C, 0) + el(x, y - .2, 6.4, 3.2, mix(C, '#FFFFFF', .4), 0) +
      [[-2.8, -.6], [3, .6]].map(function (q) { return '<rect x="' + n(x + q[0] - 2.8) + '" y="' + n(y + q[1] - 4) + '" width="5.6" height="4.2" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><path d="M' + P([x + q[0] - 2.8, y + q[1] - 3]) + ' q2.8,-3.6 5.6,0" fill="#E5906B" stroke="#966C65" stroke-width="0.62" stroke-linejoin="round"/>'; }).join('');
  }
  // SushiBelt: a belt for plates in front of the guests. In this course: the channel of a buffer, with its places.
  // o: plates (0 to 10), places (10 default | 1: a lid is on the belt, and one place is free), sign (a text of 4 characters at most), highlight, enter, dim.
  // It runs along U. (x, y) is the top-face centre; floor at y + 26. Outline G.sushiBelt(x, y).
  function SushiBelt(o) {
    o = o || {}; var x = o.x, y = o.y, one = o.places === 1, hu = 48, hv = 15, s = '', i, c, m = Math.min(one ? 1 : 10, o.plates || 0);
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 26, { top: '#EBD5AF', side: '#C9A87C' }, { R: 5 }) + PRO.plate(x, y + 26, -hu + 3.4, hu - 3.4, -hv + 3.4, hv - 3.4, 26, '#A9B4C8', { R: 5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M' + (-hu + 5) + ',22 H' + (hu - 6) + '" stroke="#B08D62" stroke-width="1" stroke-linecap="round"/></g>';
    if (one) { [-1, 1].forEach(function (k) { c = Q(x, y, k * 29, 0); s += prism(c[0], c[1] - 5, 16, hv - 3, 5, { top: '#F2DDB7', side: '#CCA874' }, { shadow: false, sw: 1.2 }); }); }
    else for (i = -hu + 11; i < hu - 4; i += 9) s += '<path d="M' + P(Q(x, y, i, -hv + 5)) + ' L' + P(Q(x, y, i, hv - 5)) + '" stroke="#8E9BB4" stroke-width="0.9" stroke-linecap="round"/>';
    for (i = m - 1; i >= 0; i--) if (i % 2 === 1 || one) { c = one ? [x, y] : Q(x, y, 38 - (i >> 1) * 19, 6); s += plate(c[0], c[1] - 1, i); }
    for (i = m - 1; i >= 0; i--) if (i % 2 === 0 && !one) { c = Q(x, y, 38 - (i >> 1) * 19, -6); s += plate(c[0], c[1] - 1, i); }
    if (o.sign) s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-17" y="5" width="34" height="16" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 17.6, o.sign, 13, { weight: 800, max: 30 }) + '</g>';
    return wrapG('ido-sushibelt', s, o);
  }
  G.sushiBelt = function (x, y) { return { x: x, y: y, a: 64, t: 26, hu: 48, hv: 15 }; };
  // end SushiBelt

  // begin BarGuest
  // BarGuest: a guest on a stool next to a small table. In this course: the collector behind a buffer.
  // o: phone (true: the guest is on the phone), plate (true: a plate on the table), half (true: a plate that is half eaten), wipe (true: a cloth), and the options of seated, highlight, enter, dim.
  // (x, y) is the top of the head; floor at y + 66. Outline G.barGuest(x, y).
  function BarGuest(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', t = [x + 24, y + 38], k = Object.assign({}, o, o.phone ? { pose: 'phone' } : {});
    if (o.highlight) s += ring(x + 6, y + 64, 34, 24);
    s += cyl(x, y + 45, 12, 17, { top: '#C08E6A', side: '#A3714F', round: '#A3714F' }, {});
    s += seated(x, y + 46, k);
    if (o.phone) { var f = o.look || 1; s += '<path transform="translate(' + P([x + f * 12, y + 4]) + ') scale(' + f + ' 1)" d="M4,0 q5,5 1,11 M9,-3 q8,8 2,17" fill="none" stroke="#D9A74A" stroke-width="1.6" stroke-linecap="round"/>'; }
    s += cyl(t[0], t[1] + 4, 3, 24, { top: '#cdd5df', side: '#9aa3b2', round: '#b5bdca' }, { sw: 1.2 }) + cyl(t[0], t[1], 14, 4, { top: '#F2DDB7', side: '#CCA874', round: '#DFC191' }, { sw: 1.4 });
    if (o.plate) s += plate(t[0], t[1] - 1, 0);
    if (o.half) s += '<ellipse cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" rx="8.6" ry="4.6" fill="#EAA69D" stroke="#9A7982" stroke-width="0.74"/><path d="M' + P([t[0] - 4, t[1]]) + ' q2,-5 5,0 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><path d="M' + P([t[0] + 2, t[1] + 1]) + ' h1 m2,-2 h1" stroke="#8A7A6C" stroke-width="1.1" stroke-linecap="round"/>';
    if (o.wipe) s += vol('M' + P([t[0] - 9, t[1] + 1]) + ' q3.4,-5.6 9,-3 q6,-1 8,3.6 q-3.4,3.6 -8.6,2 q-5,1.6 -8.4,-2.6 Z', '#AAC9E9', .8) + '<path d="M' + P([t[0] - 4, t[1] + .6]) + ' q4,-1.6 8,1" fill="none" stroke="#fff" stroke-width="1.1" stroke-linecap="round"/>';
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
    s += PRO.box(x, y + 30, -48, 48, -38, 38, -2, 0, { t: '#E9EDF3', l: '#B9C3D4', r: '#A3AEC1' }, { R: 7, f: .8 });
    [-1, 1].forEach(function (k) { s += '<path d="' + seg(Q(x, y + 30, -43, k * 8), Q(x, y + 30, 43, k * 8)) + '" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'; });
    [[-24, 19], [24, 19], [-24, -19], [24, -19]].forEach(function (q, k) {
      var c = Q(x, y + 30, q[0], q[1]), on = k < m;
      s += prism(c[0], c[1] - (on ? 18 : 3), 4, 4, on ? 18 : 3, { top: '#cdd5df', side: '#8a93a3' }, { shadow: false, sw: 1.2 });
      s += prism(c[0], c[1] - (on ? 22 : 7), 18, 8, 4, { top: '#FAD579', side: '#D3A755' }, { shadow: false, sw: 1.3 });
      if (on) { s += carAt(c[0], c[1] - 22, M[k], 1); if (o.bad === k + 1) s += '<path d="M' + P([c[0] + 12, c[1] - 34]) + ' q-5,-5 0,-9 q5,-5 0,-10 M' + P([c[0] + 19, c[1] - 32]) + ' q-5,-5 0,-9 q4,-4 0,-8" fill="none" stroke="#A3AEC1" stroke-width="3.4" stroke-linecap="round"/>'; }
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
    s += PRO.box(x, y + 22, -54, 54, -13, 13, -2, 0, { t: '#D5DBE5', l: '#A9B4C8', r: '#97A3BA' }, { R: 5, f: .8 }) + '<path d="' + seg(Q(x, y + 22, -50, 10.4), Q(x, y + 22, 50, 10.4)) + '" stroke="#fff" stroke-width="1.5" stroke-linecap="round"/>';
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
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 15, s = '', c, h, p, B = { top: '#E8958B', side: '#CC6F64' };
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    if (o.person !== false) { p = Q(x, y + 26, 0, hv + 8); s += D.Person({ x: p[0], y: p[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none', pose: o.talk ? 'phone' : null }); }
    s += prism(x, y, hu, hv, 26, o.mat || WOOD, { sdy: 4, sw: 1.5 });
    c = Q(x, y, 4, -2); s += prism(c[0], c[1] - 7, 9, 7, 7, B, { shadow: false, sw: 1.2 });
    s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 7) + '" rx="5" ry="2.9" fill="#fff" stroke="#8F9CB4" stroke-width="0.62"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 7) + '" r="1.4" fill="#C3CCDA"/>';
    if (o.talk && p) { h = [p[0] + ((o.face || 'left') === 'left' ? -9 : 9), p[1] - 40]; s += '<path d="M' + P([c[0] - 9, c[1] - 3]) + ' q-9,-3 -4,-9 q6,-5 ' + n(h[0] - c[0] + 12) + ',' + n(h[1] - c[1] + 19) + '" fill="none" stroke="#CC6F64" stroke-width="1.2" stroke-linecap="round"/>'; }
    else { h = Q(c[0], c[1] - 13, -9, 2); p = Q(c[0], c[1] - 13, 9, 2); s += '<path d="M' + P(h) + ' L' + P(p) + '" stroke="' + PRO.tone('#E38176') + '" stroke-width="6.1" stroke-linecap="round"/><path d="M' + P(h) + ' L' + P(p) + '" stroke="#E38176" stroke-width="4.8" stroke-linecap="round"/>'; }
    if (o.ring) s += '<path d="M' + P([c[0] - 16, c[1] - 24]) + ' q-5,6 -2,13 M' + P([c[0] + 18, c[1] - 18]) + ' q5,6 2,13" fill="none" stroke="#D08E3F" stroke-width="1.52" stroke-linecap="round"/>';
    return wrapG('ido-calldesk', s, o);
  }
  G.callDesk = function (x, y) { return { x: x, y: y, a: 44, t: 26, hu: 30, hv: 17 }; };
  // end CallDesk

  // begin TowTruck
  // TowTruck: a truck with a crane and a hook, long along U. In this course: the remote service that a flow calls.
  // o: load (0 to 5 boxes on its back), crane (false: a flat back with no crane), mat (the cab: 'orange' default), dir (1), highlight, enter, dim.
  // (x, y) is the outline top; floor at y + 34. Outline G.towTruck(x, y).
  function TowTruck(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', c, i, L = o.load || 0, b = body3(o.mat || 'orange'), Y = '#EDC468';
    if (o.highlight) s += ring(x, F, 43, 20);
    s += PRO.shade(x, F, -34, 35, -11, 11, 0, .3) + PRO.box(x, F, -34, 34, -11, 11, 5, 10.6, { t: '#D5DBE5', l: '#A3AEC1', r: '#8E9BB4' }, { R: 2.6, f: 1 });
    if (!L && o.crane !== false) {
      s += PRO.box(x, F, -8, 3, -6, 6, 10.6, 20, { t: b.t, l: b.m, r: b.d }, { R: 2.4, f: .8 });
      var a = Q(x, F, -3, 0, 20), e = Q(x, F, -32, 0, 44);
      s += pipe(seg(Q(x, F, -14, 0, 11), [(a[0] + e[0]) / 2, (a[1] + e[1]) / 2]), '#A9B4C8', 1.8) + pipe(seg(a, e), Y, 4.4) + el(e[0], e[1], 2.6, 2.6, '#C3CCDA', .7) + '<path d="M' + P([e[0], e[1] + 2]) + ' v13 q0,5 4,4 q3,-1 2,-4" fill="none" stroke="#7D8CA8" stroke-width="1.5" stroke-linecap="round"/>';
    } else for (i = 0; i < Math.min(5, L); i++) { c = Q(x, F - 11, [-24, -8, -24, -8, -16][i], 0); s += prism(c[0], c[1] - [9, 9, 18, 18, 27][i], 7, 7, 9, WOOD, { shadow: false, R: 2 }); }
    // the cab
    s += sweep(x, F, 'v', [[8, 6, 1.4], [35, 6, 2.4], [35, 15, 3.4], [30.4, 17.6, 2], [26, 29, 4], [8, 29, 3]], -11, 11, b);
    s += '<path d="' + PRO.poly([Q(x, F, 30, -8.4, 18.6), Q(x, F, 30, 8.4, 18.6), Q(x, F, 26.6, 7.8, 27), Q(x, F, 26.6, -7.8, 27)], 1.6) + '" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7"/><g transform="' + U1(x, F, -11, 29) + '"><path d="M12.6,3 H24 L27.4,11.4 H12.6 Z" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/><path d="M11,3 V21 M14,15 h3" stroke="' + PRO.tone(b.m) + '" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/></g><g transform="' + V1(x, F, 35, 15) + '"><circle cx="-7" cy="3.6" r="1.7" fill="#FCE9B0"' + LN(b.d, .6) + '/><circle cx="7" cy="3.6" r="1.7" fill="#FCE9B0"' + LN(b.d, .6) + '/></g>';
    s += PRO.box(x, F, 14, 19, -5, 5, 29, 32, { t: '#FBE4A0', l: Y, r: '#CFA64E' }, { R: 1.4, f: .6 });
    [-23, -10, 22].forEach(function (u) { c = Q(x, F, u, -11.4, 5.6); s += tyre(c[0], c[1], 5.6); });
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
      s += PRO.shade(c[0], c[1], -8, 9, -6, 6, 0, .22) + prism(c[0], c[1] - 34, 8, 6, 34, o.mat || { top: '#F8D3CD', side: '#DE8A7F' }, { shadow: false, R: 2.6 });
      s += '<g transform="' + onLeft(c[0], c[1] - 34, 6) + '"><rect x="-5.6" y="4" width="11" height="9.4" rx="1.6" fill="#3F4F70"' + LN('#3F4F70', .6) + '/><path d="M-3.4,7.2 h6.4 M-3.4,10.2 h4.4" stroke="#B9EBCB" stroke-width="1.2" stroke-linecap="round"/><rect x="-4" y="17" width="8" height="10" rx="1.4" fill="#fff"' + LN('#fff', .7) + '/><path d="M-2,20.4 h4 M-2,23.4 h2.6" stroke="#B9C3D4" stroke-width="1" stroke-linecap="round"/></g>';
      var h = Q(c[0], c[1] - 24, 8, -2); s += pipe('M' + P(h) + ' q9,4 5,16 q-3,7 -7,2', '#7E8CA8', 1.7) + pipe('M' + P([h[0] + .4, h[1] - 1.4]) + ' l3.4,1', '#5F6D8A', 2.4);
    });
    return wrapG('ido-fuelpump', s, o);
  }
  G.fuelPump = function (x, y) { return { x: x, y: y, a: 30, t: 44, hu: 28, hv: 10 }; };
  // end FuelPump

  // begin Train
  // Train: an engine and one coach of a railway, long along U, on a piece of track. It shows the place of a story (a railway station).
  // o: mat (the engine: 'green' default), lit (true: the windows are lit), highlight, enter, dim. (x, y) is the outline top; floor at y + 36. Outline G.train(x, y).
  function Train(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 36, s = '', c, g, i, W = o.lit === false ? '#CFE0F0' : '#FDE9B1', b = body3(o.mat || { top: '#A9D6BB', side: '#6FAE8B' }), k = { t: '#FBF1DF', m: '#EBCFA3', d: '#CFB080' }, R0 = '#D9857A';
    if (o.highlight) s += ring(x, F, 58, 18);
    // the bed, the sleepers, two rails
    s += PRO.box(x, F, -54, 54, -13, 13, -2, 0, { t: '#E6E1D8', l: '#C3BCB0', r: '#AFA79A' }, { R: 5, f: .8 });
    var d = ''; for (i = -48; i <= 48; i += 12) d += seg(Q(x, F, i, -9.4), Q(x, F, i, 9.4)) + ' ';
    s += '<path d="' + d + '" stroke="#B08D6C" stroke-width="3" stroke-linecap="round"/>' + [6.6, -6.6].map(function (v) { return pipe(seg(Q(x, F, -51, v, 1), Q(x, F, 51, v, 1)), '#A9B4C8', 1); }).join('') + PRO.shade(x, F, -48, 48, -8, 8, 1, .22);
    // the coach
    s += PRO.box(x, F, -4, 3, -3, 3, 6, 9, { t: '#A9B4C8', l: '#7E8CA8', r: '#6E7C98' }, { R: 1, f: .5 }) + sweep(x, F, 'u', [[-9, 5, 1.6], [9, 5, 1.6], [9, 32, 5], [-9, 32, 5]], -48, -3, k);
    g = ''; [-15, -5, 5, 15].forEach(function (u) { g += '<rect x="' + (u - 3.6) + '" y="6.6" width="7.2" height="8.6" rx="1.6" fill="' + W + '"' + LN('#C9A87C', .7) + '/>'; });
    s += '<g transform="' + U1(x - 25.5, F - 12.75, -9, 32) + '">' + g + '<path d="M-21,19.4 H21" stroke="' + R0 + '" stroke-width="2.6" stroke-linecap="round"/></g>';
    [-14, 13].forEach(function (u) { [-3.6, 3.6].forEach(function (e) { c = Q(x, F, -25.5 + u + e, -9.4, 4); s += tyre(c[0], c[1], 3.4); }); });
    // the engine: the round boiler, the cab with its roof, the chimney
    s += sweep(x, F, 'u', [[-7.6, 7, 3], [7.6, 7, 3], [7.6, 23, 7.4], [-7.6, 23, 7.4]], 20, 48, b);
    [27, 36].forEach(function (u) { s += '<path d="M' + [-7.6, -5.4, 0, 5.4, 7.6].map(function (v) { return p1(Q(x, F, u, v, [13, 21, 23, 21, 13][Math.round((v + 7.6) / 3.8)])); }).join(' L') + '" fill="none" stroke="#F0CE8C" stroke-width="1.4" stroke-linejoin="round"/>'; });
    s += '<g transform="' + V1(x, F, 48, 23) + '"><circle cx="0" cy="7.6" r="5" fill="none" stroke="' + PRO.tone(b.d) + '" stroke-width=".7" stroke-opacity=".6"/><circle cx="0" cy="7.4" r="2.8" fill="#FCE9B0"' + LN(b.d, .7) + '/></g>' + PRO.box(x, F, 46, 50, -9, 9, 5, 8, { t: '#E8A198', l: R0, r: '#BC6A60' }, { R: 1.4, f: .6 });
    s += PRO.cyl(x, F, 40, 0, 2.5, 21, 32, { t: '#8E9BB8', l: '#7E8CA8', r: '#5F6D8A' }, { in: '#55617C' }) + PRO.cyl(x, F, 40, 0, 3.4, 31, 34, { t: '#A9B4C8', l: '#8E9BB8', r: '#6E7C98' }, { in: '#55617C' });
    s += sweep(x, F, 'u', [[-9, 5, 1.6], [9, 5, 1.6], [9, 33, 1.6], [-9, 33, 1.6]], 3, 20, b) + PRO.box(x, F, 1.6, 22, -10.6, 10.6, 33, 36, { t: '#E8A198', l: R0, r: '#BC6A60' }, { R: 2.6, f: .9 });
    s += '<g transform="' + U1(x, F, -9, 33) + '"><rect x="6.4" y="4" width="10.4" height="9.6" rx="1.8" fill="' + W + '"' + LN(b.m, .7) + '/><path d="M6,18 H17.4" stroke="#F0CE8C" stroke-width="1.6" stroke-linecap="round"/></g>';
    [[11.5, 5, -9.4], [26, 4.4, -8.4], [37, 4.4, -8.4]].forEach(function (q) { c = Q(x, F, q[0], q[2], q[1]); s += '<g transform="matrix(1 .5 0 1 ' + P(c) + ')"><circle r="' + q[1] + '" fill="' + R0 + '"' + LN(R0, .9) + '/><circle r="' + (q[1] * .62).toFixed(1) + '" fill="#F6CFC8"/><circle r="1.1" fill="#8E4A44"/></g>'; });
    c = Q(x, F, 40, 0, 40); s += puff([[c[0] - 2, c[1], 4], [c[0] + 3, c[1] - 3, 5], [c[0] - 4, c[1] - 6, 4.4]], '#F4F7FB', '#A9B7CD');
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
    else s += gs(x, F - 2, 58, 20);
    var w = o.toy ? 34 : 52, B = F - (o.toy ? 9 : 4);
    s += vol('M' + P([x - 13, y + 2]) + ' C' + P([x - 18, y + 24]) + ' ' + P([x - w * .7, B - 14]) + ' ' + P([x - w, B - 2]) + ' Q' + P([x - w - 2, B + 2]) + ' ' + P([x - w + 4, B + 3.4]) + ' Q' + P([x, B + 18]) + ' ' + P([x + w - 4, B + 3.4]) + ' Q' + P([x + w + 2, B + 2]) + ' ' + P([x + w, B - 2]) + ' C' + P([x + w * .7, B - 14]) + ' ' + P([x + 18, y + 24]) + ' ' + P([x + 13, y + 2]) + ' Z', '#C4A796', 1, .3);
    s += '<path d="M' + P([x - 17, y + 26]) + ' q-4,8 -9,12 M' + P([x + 15, y + 22]) + ' q4,9 9,13 M' + P([x + 9, y + 36]) + ' q3,6 6,9 M' + P([x - 9, y + 38]) + ' q-2,6 -5,9" fill="none" stroke="#93756A" stroke-opacity=".55" stroke-width="1.4" stroke-linecap="round"/>';
    if (o.lava !== false) s += vol('M' + P([x - 9, y + 3]) + ' q-1.4,10 -5,17 q-.6,5 3.4,4.6 q3,-.4 4,-3 q.6,9 3,14 q1.8,4 4,.4 q2.6,-6 2,-14.4 q2.4,3 5.4,1.6 q2.6,-1.4 1,-4.6 q-3.4,-7 -4.4,-15.6 Z', '#EE9A5E', .8, .1) + '<path d="M' + P([x - 1, y + 8]) + ' q-1.4,8 .6,16" fill="none" stroke="#FBD38A" stroke-width="2.4" stroke-linecap="round"/>';
    s += el(x, y + 2, 13, 5, '#D8BFAF', .9) + el(x, y + 2.6, 10.4, 3.6, o.lava === false ? '#8E7268' : '#F4B96A', 0);
    for (i = 0; i < k; i++) { var c = [[x - 19, y - 4, 7], [x - 33, y - 11, 8], [x - 47, y - 19, 7]][i]; s += puff([[c[0] - 4.6, c[1], c[2] * .7], [c[0] + 1, c[1] - 3, c[2] * .86], [c[0] + 6, c[1] + 1, c[2] * .62]], '#EEF1F6', '#A9B7CD'); }
    var q = [x + w * .5, B - 8];
    s += prism(q[0], q[1] - 8, 7, 6, 9, { top: '#fff', side: '#c9ced6' }, { shadow: false, sw: 1.3 });
    s += pipe('M' + P([q[0], q[1] - 9]) + ' v-13', '#A9B4C8', 1.5) + '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 24) + '" r="3" fill="' + (o.signal ? '#FAD579' : '#cdd5df') + '" stroke="' + PRO.tone((o.signal ? '#FAD579' : '#cdd5df')) + '" stroke-width="0.74"/>';
    if (o.signal) s += '<path d="M' + P([q[0] + 7, q[1] - 30]) + ' q5,6 0,12 M' + P([q[0] + 12, q[1] - 33]) + ' q8,9 0,18" fill="none" stroke="#D08E3F" stroke-width="1.52" stroke-linecap="round"/>';
    return wrapG('ido-volcano', s, o);
  }
  G.volcano = function (x, y) { return { x: x, y: y, a: 50, t: 56, hu: 26, hv: 26 }; };
  // end Volcano

  // begin Village
  // Village: three small houses and a church tower. In this course: the code that needs each value (the user of the result).
  // o: lit (true: the windows are lit), highlight, enter, dim. (x, y) is the outline top; floor at y + 60. Outline G.village(x, y).
  function Village(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 60, s = '', W = o.lit ? '#FAD579' : '#cfe6f1';
    if (o.highlight) s += ring(x, F, 42, 36);
    function hut(u, v, w, d, h, col) {
      var c = Q(x, F, u, v), r = PRO.shade(c[0], c[1], -w, w + 1, -d, d, 0, .22) + prism(c[0], c[1] - h, w, d, h, { top: '#F6E6C8', side: '#E3CCA4' }, { shadow: false, R: 1.6 }), b = body3({ top: col, side: col });
      r += PRO.roof(c[0], c[1], w, d, h, d * 1.05, { t: mix(col, '#FFFFFF', .18), m: col, d: b.d }, '#CDB692', { e: 2, th: 1.6, rows: 1 });
      return r + '<g transform="' + onLeft(c[0], c[1] - h, d) + '"><rect x="' + n(-w + 3) + '" y="4.4" width="5.6" height="5.6" rx="1" fill="' + W + '" stroke="#A98F6C" stroke-width=".7"/><path d="M' + n(w - 8) + ',' + n(h - .6) + ' V' + n(h - 8.4) + ' q0,-1.6 1.6,-1.6 h1.8 q1.6,0 1.6,1.6 V' + n(h - .6) + ' Z" fill="#A9714F" stroke="#7E5239" stroke-width=".7"/></g>';
    }
    var c = Q(x, F, -20, 12); s += PRO.shade(c[0], c[1], -7, 8, -7, 7, 0, .22) + prism(c[0], c[1] - 34, 7, 7, 34, { top: '#F4F1EC', side: '#C9D2E0' }, { shadow: false, R: 1.6 }) + PRO.hip(c[0], c[1], 7, 7, 34, 17, { top: '#8FA0C0', side: '#6E80A4' }, 0);
    s += '<g transform="' + onLeft(c[0], c[1] - 34, 7) + '"><circle cx="0" cy="8.6" r="3.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.8"/><path d="M0,8.6 V6.4 M0,8.6 h1.6" stroke="#5F6D8A" stroke-width=".8" stroke-linecap="round"/><path d="M-2,22 v-4 q0,-2 2,-2 q2,0 2,2 v4 Z" fill="' + W + '" stroke="#8F9CB4" stroke-width=".7"/></g>';
    s += hut(14, 16, 13, 9, 15, '#D58070') + hut(-16, -14, 13, 9, 15, '#85C29E') + hut(19, -18, 12, 9, 14, '#E2AB64');
    return wrapG('ido-village', s, o);
  }
  G.village = function (x, y) { return { x: x, y: y - 4, a: 44, t: 64, hu: 34, hv: 28 }; };
  // end Village

  // begin AppleMachine
  // apple: one apple at (x, y). c is its colour.
  function apple(x, y, c, r) { r = r || 4; return el(x, y, r, r * .96, c || '#D56157', .7) + '<path d="M' + P([x - r * .55, y - r * .1]) + ' q0,-' + n(r * .45) + ' ' + n(r * .5) + ',-' + n(r * .5) + '" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="' + n(r * .22) + '" stroke-linecap="round"/><path d="M' + P([x, y - r + .6]) + ' q.6,-2.6 2.6,-3" fill="none" stroke="#4B8D6C" stroke-width="1.12" stroke-linecap="round"/>'; }
  // AppleMachine: a machine that picks apples, with its driver. In this course: a fast producer (a publisher).
  // o: apples (0 to 3 apples that are ready on its slide), skin, shirt, hair, highlight, enter, dim.
  // It is long along U. (x, y) is the top of the body; floor at y + 34. Outline G.appleMachine(x, y).
  function AppleMachine(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 34, s = '', c, i, B = body3({ top: '#B4DDD3', side: '#7DB8AA' }), m = o.apples || 0, b2 = { t: B.t, l: B.m, r: B.d };
    if (o.highlight) s += ring(x, F, 44, 22);
    s += PRO.shade(x, F, -30, 32, -13, 13, 0, .3);
    // the arm with its picker, then the body with an open place for the driver
    c = Q(x, F, -24, 0, 46); s += pipe('M' + P(Q(x, F, -24, 0, 18)) + ' V' + n(c[1]), '#8E9BB8', 3.6) + pipe('M' + P([c[0] - 12, c[1] - 11]) + ' q12,14 24,0 M' + P(c) + ' v-14 M' + P([c[0] - 7, c[1] - 4]) + ' l-4,-9 M' + P([c[0] + 7, c[1] - 4]) + ' l4,-9', '#C3CCDA', 1.7);
    s += PRO.box(x, F, -30, 30, -13, 13, 7, 24, b2, { R: 4, f: 1.2 });
    s += PRO.box(x, F, -12, -8, -8, 8, 24, 36, { t: '#8E9BB8', l: '#7E8CA8', r: '#6E7C98' }, { R: 2, f: .8 });
    c = Q(x, F, -1, 0, 24); s += bust(c[0], c[1], .98, { skin: { light: 'light', mid: 'mid' }[o.skin] || 'deep', shirt: o.shirt || '#E8A877', hair: o.hair || '#2B2523' }) + '<g transform="translate(' + P([c[0] - .4, c[1] - 27.6]) + ')">' + el(1.6, .6, 11.4, 3.2, '#ECCB82', .8) + vol('M-4.6,.2 Q-4.4,-6.4 1.6,-6.4 Q7.4,-6.4 7.6,.2 Q1.6,2 -4.6,.2 Z', '#ECCB82', .8) + '</g>';
    s += PRO.box(x, F, 11, 30, -11, 11, 24, 32, b2, { R: 3.4, f: 1 }) + pipe(seg(Q(x, F, 11, 0, 32), Q(x, F, 6, 0, 37)), '#7E8CA8', 1.6);
    s += '<g transform="' + U1(x, F, -13, 24) + '"><path d="M-6,5 h30 M-6,9 h30" stroke="' + mix(B.m, '#FFFFFF', .5) + '" stroke-width="1.5" stroke-linecap="round"/></g>';
    // the slide
    var sl = [Q(x, F, 30, -7, 12), Q(x, F, 30, 7, 12), Q(x, F, 50, 7, 3), Q(x, F, 50, -7, 3)]; s += '<path d="' + PRO.poly(sl, 1.6) + '" transform="translate(0 2.4)" fill="#C9A87C"' + LN('#C9A87C', .8) + '/><path d="' + PRO.poly(sl, 1.6) + '" fill="#F2DDB7"' + LN('#D9BE95', .7) + '/>' + pipe(seg(sl[1], sl[2]) + ' ' + seg(sl[0], sl[3]), '#D9BE95', 1.8);
    for (i = 0; i < m; i++) { c = Q(x, F - 10 - i * 5, 45 - i * 6.5, 0); s += apple(c[0], c[1] - 4); }
    [-18, 18].forEach(function (u) { c = Q(x, F, u, -13.6, 7.6); s += tyre(c[0], c[1], 7.6); });
    return wrapG('ido-applemachine', s, o);
  }
  G.appleMachine = function (x, y) { return { x: x, y: y, a: 44, t: 34, hu: 28, hv: 14 }; };
  // end AppleMachine

  // begin AppleHeap
  // AppleHeap: apples on the floor, or in a crate with places. In this course: the queue between a producer and a consumer.
  // o: size (0 to 4: how high the heap is), crate (true: a crate with a limit), apples (0 to 8 in the crate), lost (0 to 3 apples on the floor next to it), sign, highlight, enter, dim.
  // (x, y) is the top of a low heap; floor at y + 26. Outline G.appleHeap(x, y).
  function AppleHeap(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, s = '', i, j, c, C = ['#D56157', '#C85348', '#A6C46E', '#E2836D'], k = 0;
    if (o.highlight) s += ring(x, F, 34, 26);
    if (o.crate) {
      s += prism(x, F - 20, 28, 16, 20, WOOD, { R: 4 });
      s += PRO.well(x, F, -25.4, 25.4, -13.4, 13.4, 20, 8, 3, '#B99A72', '#97795A');
      for (i = 0; i < Math.min(8, o.apples || 0); i++) { c = Q(x, F - 20, -18 + (i % 4) * 12, i < 4 ? 6 : -6); s += apple(c[0], c[1] - 1, C[i % 4], 5); }
      s += '<g transform="' + onLeft(x, F - 20, 16) + '">' + (o.sign ? '<rect x="-17" y="2.4" width="34" height="15" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 14.4, o.sign, 13, { weight: 800, max: 30 }) : '<path d="M-25,7 H24.4 M-25,13.4 H24.4" stroke="#B08D62" stroke-width="0.9" stroke-linecap="round"/>') + '</g>';
    } else {
      var R = [0, 2, 3, 5, 6][Math.min(4, o.size || 0)], rows = [0, 2, 3, 5, 7][Math.min(4, o.size || 0)];
      if (rows) s += gs(x, F + 3, 5.4 * (R + 2) + 3, 8);
      for (j = 0; j < rows; j++) for (i = 0; i <= R + 1 - j; i++) { k++; s += apple(x + (i - (R + 1 - j) / 2) * 10.4, F - 2 - j * 8 + ((i + j) % 2) * 2.4, j === 0 && (o.size || 0) > 2 ? ['#B9574C', '#C96A55', '#8FB05C'][i % 3] : C[(i * 3 + j) % 4], 6); }
    }
    for (i = 0; i < Math.min(3, o.lost || 0); i++) s += apple(x + [30, 40, 22][i], F + [4, 14, 16][i], '#B98A5E', 5);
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
    s += gs(x, F, 30, 12);
    s += vol('M' + P([x - 6, F - 1]) + ' Q' + P([x - 2, F - 14]) + ' ' + P([x - 4, F - 26]) + ' L' + P([x - 11, F - 38]) + ' H' + n(x + 12) + ' L' + P([x + 5, F - 26]) + ' Q' + P([x + 3, F - 14]) + ' ' + P([x + 7.6, F - 1]) + ' Q' + P([x + 1, F + 4]) + ' ' + P([x - 6, F - 1]) + ' Z', '#B98C66', .9) + '<path d="M' + P([x - .4, F - 7]) + ' q1,-8 .2,-15" fill="none" stroke="#8E6849" stroke-width=".9" stroke-linecap="round"/>';
    s += puff([[x - 17, F - 38, 13], [x + 1, F - 34, 12], [x + 18, F - 38, 13], [x - 14, F - 54, 14], [x + 13, F - 55, 14], [x, F - 61, 13], [x, F - 48, 12]], '#A5CF99') + '<path d="M' + P([x - 29, F - 34]) + ' q7,9 17,6 q8,7 17,4 q10,2 16,-5 q9,-1 10,-9 q-7,6 -13,4 q-6,6 -14,3 q-8,5 -16,1 q-10,3 -17,-4 Z" fill="#7FB584" fill-opacity=".7"/><path d="M' + P([x - 22, F - 58]) + ' q3,-8 11,-8 M' + P([x + 4, F - 66]) + ' q8,-2 13,4" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="2" stroke-linecap="round"/>';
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
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'pink', skin: o.skin || 'light', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 24, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 4, PAPER, { sdy: 4, sw: 1.5 });
    b = Q(x, y, 9, 0); s += prism(b[0], b[1] - 8, 13, 10, 8, WOOD, { shadow: false, R: 2.6 }) + PRO.well(b[0], b[1], -11.2, 11.2, -8.2, 8.2, 8, 5, 1.6, '#B99A72', '#97795A');
    for (i = 0; i < Math.min(6, o.apples || 0); i++) { c = Q(b[0], b[1] - 8, -7 + (i % 3) * 7, i < 3 ? 3.6 : -3.6); s += apple(c[0], c[1] - 1, 0, 3.8); }
    if (o.card != null && o.card !== '') { c = Q(x, y, -16, -4); s += '<g transform="' + onLeft(c[0], c[1] - 18, 0) + '"><rect x="-9" y="0" width="18" height="18" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.81"' + NS + '/>' + txt(0, 14, o.card, 14, { weight: 800, max: 15 }) + '</g>'; }
    return wrapG('ido-applepacker', s, o);
  }
  G.applePacker = function (x, y) { return { x: x, y: y, a: 42, t: 28, hu: 28, hv: 17 }; };
  // end ApplePacker

  // begin TailorTable
  // TailorTable: a person behind a table with a sewing machine. In this course: the source of a Reactor chain, which does the work.
  // o: work (true: cloth goes through the machine), shirt, skin, hair, bun, glasses, face, highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.tailorTable(x, y).
  function TailorTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 16, s = '', c = Q(x, y + 26, 0, hv + 8), M = { top: '#A9B8D6', side: '#7688AE' };
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, { top: '#F2DDB7', side: '#CCA874' }, { sdy: 4, sw: 1.5 });
    if (o.work) s += '<path d="' + poly([Q(x, y, -27, -13), Q(x, y, -27, 3), Q(x, y, 12, 3), Q(x, y, 12, -13)]) + '" fill="#8E7DB8" stroke="#6C5C96" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + P(Q(x, y, -22, -5)) + ' L' + P(Q(x, y, 8, -5)) + '" stroke="#FAD579" stroke-width="1.12" stroke-dasharray="3 2.4"/>';
    c = Q(x, y, 2, -2); s += prism(c[0], c[1] - 3, 17, 6, 3, M, { shadow: false, sw: 1.2 });
    var e = Q(x, y - 3, 14, -2), f = Q(x, y - 3, -9, -2);
    s += prism(e[0], e[1] - 19, 4.6, 4.6, 19, M, { shadow: false, sw: 1.2 }) + prism(f[0], f[1] - 17, 3.4, 3.6, 8, M, { shadow: false, sw: 1.1 });
    c = Q(x, y - 25, 3, -2); s += prism(c[0], c[1], 16, 4.4, 8, M, { shadow: false, R: 3 }) + '<g transform="' + onLeft(c[0], c[1], 4.4) + '"><path d="M-11,4 H9" stroke="#F0CE8C" stroke-width="1.4" stroke-linecap="round"/></g>';
    s += '<path d="M' + P([f[0], f[1] - 9]) + ' v8" stroke="#cdd5df" stroke-width="1.44"/>';
    c = Q(x, y - 16, 20, -2); s += '<ellipse cx="' + n(c[0] + 2) + '" cy="' + n(c[1]) + '" rx="4.6" ry="6.6" fill="#FAD579" stroke="#A2946F" stroke-width="0.74"/>';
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
      var r = gs(a, b, 12, 5.4) + cyl(a, b - 3, 10, 3, WOOD, {});
      r += pipe('M' + P([a, b - 4]) + ' V' + n(b - 50), '#C9A478', 3) + '<circle cx="' + n(a) + '" cy="' + n(b - 53) + '" r="4" fill="#CCA874" stroke="#887A6A" stroke-width="0.81"/>';
      if (!on) return r + pipe('M' + P([a - 11, b - 40]) + ' Q' + P([a, b - 52]) + ' ' + P([a + 11, b - 40]), '#C9A478', 3);
      var N = '#5F7198';
      // two sleeves, the jacket with its waist, the lapels and the pockets
      [-1, 1].forEach(function (k) { r += vol('M' + P([a + k * 10, b - 46]) + ' Q' + P([a + k * 15, b - 44]) + ' ' + P([a + k * 15.6, b - 38]) + ' L' + P([a + k * 17.4, b - 21]) + ' Q' + P([a + k * 17.4, b - 19]) + ' ' + P([a + k * 15.4, b - 18.6]) + ' Q' + P([a + k * 12.6, b - 18.4]) + ' ' + P([a + k * 12.2, b - 20.6]) + ' L' + P([a + k * 9.6, b - 38]) + ' Z', N, .9); });
      r += vol('M' + P([a - 5, b - 48]) + ' Q' + P([a - 10.6, b - 47]) + ' ' + P([a - 11.4, b - 42]) + ' Q' + P([a - 9.4, b - 32]) + ' ' + P([a - 10.4, b - 26]) + ' L' + P([a - 12, b - 12.4]) + ' Q' + P([a - 12, b - 10.6]) + ' ' + P([a - 10, b - 10]) + ' Q' + P([a, b - 6.6]) + ' ' + P([a + 10, b - 10]) + ' Q' + P([a + 12, b - 10.6]) + ' ' + P([a + 12, b - 12.4]) + ' L' + P([a + 10.4, b - 26]) + ' Q' + P([a + 9.4, b - 32]) + ' ' + P([a + 11.4, b - 42]) + ' Q' + P([a + 10.6, b - 47]) + ' ' + P([a + 5, b - 48]) + ' Z', N, .9) + '<path d="M' + P([a - 8.6, b - 20]) + ' h4.6 M' + P([a + 4.6, b - 20]) + ' h4.4 M' + P([a + 5.6, b - 34.6]) + ' h3.4" stroke="#A9B8D6" stroke-width="1" stroke-linecap="round"/><path d="M' + P([a - 5, b - 48]) + ' L' + P([a - 7.6, b - 42]) + ' L' + P([a - 5.4, b - 40.4]) + ' L' + P([a, b - 29.6]) + ' L' + P([a + 5.4, b - 40.4]) + ' L' + P([a + 7.6, b - 42]) + ' L' + P([a + 5, b - 48]) + ' Z" fill="#7488B0" stroke="#4A5A7C" stroke-width=".6" stroke-linejoin="round"/>';
      r += '<path d="M' + P([a - 5, b - 48]) + ' L' + P([a, b - 31]) + ' L' + P([a + 5, b - 48]) + ' Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/><path d="M' + P([a - 3.4, b - 44]) + ' l6.8,4 v-4 l-6.8,4 Z" fill="#C96A5E" stroke="#8E4A44" stroke-width="0.6"/><path d="M' + P([a, b - 31]) + ' V' + n(b - 8.6) + '" stroke="#A9B8D6" stroke-width="0.9"/>';
      [0, 6, 12].forEach(function (k) { r += '<circle cx="' + n(a + 3) + '" cy="' + n(b - 27 + k) + '" r="' + (o.gold ? 1.9 : 1.2) + '" fill="' + (o.gold ? '#FAD579' : '#8B93B4') + '"' + (o.gold ? ' stroke="' + PRO.tone((o.gold ? '#FAD579' : '#8B93B4')) + '" stroke-width="0.6"' : '') + '/>'; });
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
    o = o || {}; var x = o.x, y = o.y, hu = 26, hv = 15, s = '', i, m = o.rolls == null ? 5 : o.rolls, C = ['#36425C', '#AD5348', '#6CAC79', '#7693C7', '#D9A74A'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += prism(x, y + 12, hu, hv, 18, WOOD, { R: 4 }) + '<g transform="' + onLeft(x, y + 12, hv) + '"><path d="M-21.6,6 H21 M-21.6,12 H21" stroke="#A98F6C" stroke-width=".9" stroke-opacity=".75" stroke-linecap="round"/></g>';
    C = ['#6F82AC', '#C9766B', '#8FBF95', '#9DB4DB', '#E3BC6E'];
    // a roll: a round bar of cloth along V, with the end of its tube at the front
    function roll(u, z, c) { var r = 5.6, pt = []; for (var k = 0; k < 9; k++) pt.push([u + r * Math.cos(k * Math.PI / 4.5), z + r * Math.sin(k * Math.PI / 4.5), 1]); var e = Q(x, y + 12, u, -15, z); return sweep(x, y + 12, 'v', pt, -15, 13, { t: mix(c, '#FFFFFF', .28), m: c, d: mix(c, '#2B3A5C', .24) }) + '<g transform="matrix(1 .5 0 1 ' + P(e) + ')"><circle r="3.4" fill="none" stroke="' + mix(c, '#2B3A5C', .25) + '" stroke-width=".7"/><circle r="2.1" fill="#F6E6C8" stroke="#A98F6C" stroke-width=".7"/></g>'; }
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
    if (o.copy) { b = Q(x, y - 5, 9, 9); s += prism(b[0], b[1], 21, 1.4, 50, { top: '#fff', side: '#FDE9B1' }, { shadow: false, sw: 1.2 }); }
    s += prism(x, y, 22, 2, 57, { top: '#E6C99A', side: '#BE9B6C' }, { shadow: false, R: 2.6 });
    g = '<rect x="-18" y="5" width="36" height="47" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/>';
    for (i = 0; i < m; i++) g += '<circle cx="-12.4" cy="' + (12 + i * 7) + '" r="1.9" fill="#6992CF"/><path d="M-7.6,' + (12 + i * 7) + ' h' + [19, 15, 20, 13][i % 4] + '" stroke="' + (o.gold && i === m - 1 ? '#D9A74A' : '#A3AEC1') + '" stroke-width="' + (o.gold && i === m - 1 ? 3 : 1.8) + '"' + NS + '/>';
    g += '<path d="M-13,47 H13" stroke="#8F9CB4" stroke-width="0.8" stroke-dasharray="2 1.6"/>';
    if (o.signed) g += '<path d="M-11,45 q4,-9 5,-2 t5,-1 q3,-6 4,0 t8,-2" fill="none" stroke="#4A6FBD" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, 2) + '">' + g + '</g>';
    return wrapG('ido-orderpaper', s, o);
  }
  G.orderPaper = function (x, y) { return { x: x, y: y, a: 24, t: 60, hu: 22, hv: 8 }; };
  // end OrderPaper

  // begin PhotoPile
  // PhotoPile: photographs on a small table. In this course: the items of a stream before the work.
  // o: photos (0 to 5), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 26. Outline G.photoPile(x, y).
  function PhotoPile(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, m = o.photos == null ? 5 : o.photos, C = ['#AAC9E9', '#EDB38C', '#C2E2B8', '#D8C8F0', '#FAD579'], V = [[-2, 2], [3, -2], [-4, -3], [4, 3], [0, 0]];
    if (o.highlight) s += ring(x, y + 26, 30, 26);
    [[-18, 13], [-18, -13], [18, 13], [18, -13]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 22, 17, 4, WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) { var u = V[i][0], v = V[i][1], z = y - i * 3; s += prism(Q(x, z, u, v)[0], Q(x, z, u, v)[1] - 2, 14, 10, 2, { top: '#fff', side: '#dfe5ee' }, { shadow: false, sw: 1.1 }); s += '<path d="' + poly([Q(x, z - 2, u - 11, v - 7), Q(x, z - 2, u - 11, v + 7), Q(x, z - 2, u + 11, v + 7), Q(x, z - 2, u + 11, v - 7)]) + '" fill="' + C[i] + '" stroke="' + PRO.tone(C[i]) + '" stroke-width="0.6"/>'; }
    if (m) { var c = Q(x, y - m * 3 + 1, V[m - 1][0], V[m - 1][1]); s += '<circle cx="' + n(c[0] - 4) + '" cy="' + n(c[1] - 1) + '" r="2.4" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"/><circle cx="' + n(c[0] + 3) + '" cy="' + n(c[1] + .6) + '" r="2.4" fill="#7E9CC6" stroke="#56719C" stroke-width="0.6"/>'; }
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
    s += PRO.box(x, F, -40, 40, -33, 33, -2, 0, { t: '#E9EDF3', l: '#B9C3D4', r: '#A3AEC1' }, { R: 7, f: .8 });
    [[-19, 17], [19, 17], [-19, -15], [19, -15]].forEach(function (q, i) {
      var c = Q(x, F, q[0], q[1]), on = i < m && !o.dark, B = o.dark ? { top: '#A7B0C2', side: '#8792A8' } : { top: '#F4F1EC', side: '#D3D9E3' }, e, L = o.dark ? '#6E7C98' : on ? '#86C08C' : '#C3CCDA', p = ['#AAC9E9', '#EDB38C', '#C2E2B8', '#D8C8F0'][i];
      s += PRO.shade(c[0], c[1], -13, 14, -9, 9, 0, .22) + prism(c[0], c[1] - 18, 13, 9, 18, B, { shadow: false, R: 3 });
      e = Q(c[0], c[1] - 18, 0, 4); s += prism(e[0], e[1] - 5, 11, 3, 5, B, { shadow: false, R: 2 });
      e = Q(c[0], c[1] - 18, 8, -5); s += el(e[0], e[1], 2.6, 1.8, L, .7);
      s += '<g transform="' + onLeft(c[0], c[1] - 18, 9) + '"><rect rx="1.6" x="-9" y="4.6" width="18" height="4" fill="#5A6884"/><path d="M-9,13.4 H9" stroke="' + PRO.tone(B.side) + '" stroke-width=".7" stroke-opacity=".6" stroke-linecap="round"/></g>';
      if (on) { e = Q(c[0], c[1] - 10, 0, -9); var f = Q(c[0], c[1] - 5, 0, -18); s += '<path d="' + PRO.poly([[e[0] - 6, e[1] - 3], [e[0] + 6, e[1] + 3], [f[0] + 6, f[1] + 3], [f[0] - 6, f[1] - 3]], 1.2) + '" fill="' + p + '"' + LN(p, .8) + '/><path d="M' + P([(e[0] + f[0]) / 2 - 3.6, (e[1] + f[1]) / 2 - 1.6]) + ' l7,3.4" stroke="#fff" stroke-width="1.4" stroke-linecap="round"/>'; }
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
    o = o || {}; var x = o.x, y = o.y, s = '', g, i, p = o.pages || ['', '', ''], C = { '1': '#AAC9E9', '2': '#C2E2B8', '3': '#EDB38C' }, one = o.cover != null, W = one ? 22 : 42;
    if (o.highlight) s += ring(x, y + 46, W + 7, 16);
    s += prism(x, y + 42, W - 8, 9, 4, WOOD, { sdy: 3, sw: 1.2 }) + prism(x, y, W, 3, 42, { top: '#E0B4C2', side: '#C08A9C' }, { shadow: false, R: 2.6 });
    if (one) g = '<rect rx="1.8" x="-16" y="6" width="32" height="30" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/><rect rx="1.8" x="-13.4" y="8.6" width="26.8" height="24.8" fill="#FDE9B1"/>' + txt(0, 25.6, o.cover, 13, { weight: 800, max: 25 });
    else {
      g = '<rect x="-39" y="4" width="78" height="34" rx="1.4" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/>';
      for (i = 0; i < 3; i++) { var cx = -25.6 + i * 25.6, t = p[i]; g += '<rect rx="1.8" x="' + n(cx - 10.6) + '" y="8" width="21.2" height="26" fill="' + (t ? (o.tickets ? '#fff' : C[t] || '#D8C8F0') : 'none') + '" stroke="' + (t ? PRO.tone(o.tickets ? '#fff' : C[t] || '#D8C8F0') : '#8F9CB4') + '" stroke-opacity="' + (t ? 1 : .8) + '" stroke-width="0.68"' + (t ? '' : ' stroke-dasharray="3 2"') + NS + '/>'; if (t) g += o.tickets ? '<path d="M' + n(cx - 6) + ',15 h12 M' + n(cx - 6) + ',21 h9 M' + n(cx - 6) + ',27 h11" stroke="#A3AEC1" stroke-width="1.3" stroke-linecap="round"/>' : txt(cx, 26.4, t, 15, { weight: 800, max: 18 }); }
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
    o = o || {}; var x = o.x, y = o.y, s = '', i, c, m = Math.min(4, o.items == null ? 4 : o.items), hu = 32, hv = 13, k = o.goods || 'honey', B = { honey: { top: '#FDE9B1', side: '#E3BC6E' }, tea: { top: '#cfe6da', side: '#8FC09B' }, card: { top: '#e3d6f5', side: '#B8A5D6' } }[k];
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, B, { R: 4 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-23" y="5" width="46" height="16" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 17.4, o.sign || k, 13, { weight: 800, max: 42 }) + '</g>';
    for (i = 0; i < m; i++) {
      c = Q(x, y, -23 + i * 15.4, 0);
      if (k === 'honey') s += (o.broken && i === m - 1) ? '<path d="M' + P([c[0] - 8, c[1]]) + ' q8,5 16,0 q-3,-6 -8,-3 q-6,-3 -8,3 Z" fill="#EBB85C" stroke="#99835F" stroke-width="0.74"/><path d="M' + P([c[0] - 5, c[1] - 2]) + ' l2,-6 l3,4 l3,-6 l2,7" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/>'
        : cyl(c[0], c[1] - 12, 6.4, 12, { top: '#EBB85C', side: '#C28A39', round: '#E2A84E' }, { sw: 1.2 }) + cyl(c[0], c[1] - 15, 5.6, 3.4, { top: '#fff', side: '#c9ced6', round: '#e6e9ef' }, { sw: 1.1 });
      else if (k === 'tea') s += prism(c[0], c[1] - 16, 5.4, 5, 16, { top: '#85C29E', side: '#4B8D6C' }, { shadow: false, sw: 1.2 }) + '<circle cx="' + n(c[0] - 2.6) + '" cy="' + n(c[1] - 5.4) + '" r="2" fill="#fff"/>';
      else s += '<g transform="' + onLeft(c[0], c[1] - 16, 0) + '"><rect x="-6" y="0" width="12" height="16" rx="1" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/><path d="M0,11 q-5,-4 -2.6,-6.4 q2,-1.4 2.6,.8 q.6,-2.2 2.6,-.8 q2.4,2.4 -2.6,6.4 Z" fill="#D56157"/></g>';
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
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    [[-hu + 4, hv - 4], [-hu + 4, -hv + 4], [hu - 4, hv - 4], [hu - 4, -hv + 4]].forEach(function (q) { var k = Q(x, y + 5, q[0], q[1]); s += prism(k[0], k[1], 2.4, 2.4, 21, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, PAPER, { sdy: 4, sw: 1.5 });
    if (!o.empty) {
      b = [x, y + 1];
      s += pipe('M' + P([b[0] - 15, b[1] - 12]) + ' Q' + P([b[0], b[1] - 44]) + ' ' + P([b[0] + 15, b[1] - 12]), '#D3AE7C', 2.6);
      s += '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] - 12) + '" rx="17" ry="7" fill="#A98B68" stroke="#8B7354" stroke-width="0.81"/>';
      if (o.tea) s += prism(b[0] + 6, b[1] - 24, 5, 4.6, 15, { top: '#85C29E', side: '#4B8D6C' }, { shadow: false, sw: 1.2 });
      if (o.honey) s += cyl(b[0] - 7, b[1] - 21, 5.8, 12, { top: '#EBB85C', side: '#C28A39', round: '#E2A84E' }, { sw: 1.2 }) + cyl(b[0] - 7, b[1] - 24, 5, 3.2, { top: '#fff', side: '#c9ced6', round: '#e6e9ef' }, { sw: 1 });
      s += vol('M' + P([b[0] - 17, b[1] - 12]) + ' Q' + P([b[0], b[1] - 1]) + ' ' + P([b[0] + 17, b[1] - 12]) + ' L' + P([b[0] + 12.6, b[1] + 2]) + ' Q' + P([b[0], b[1] + 10]) + ' ' + P([b[0] - 12.6, b[1] + 2]) + ' Z', '#E3C596', .9) + '<path d="M' + P([b[0] - 8, b[1] - 6]) + ' l1.8,11.4 M' + P([b[0], b[1] - 5]) + ' v11.6 M' + P([b[0] + 8, b[1] - 6]) + ' l-1.8,11.4" stroke="#B48B5A" stroke-width=".8" stroke-opacity=".7" stroke-linecap="round"/><path d="M' + P([b[0] - 14.6, b[1] - 4]) + ' Q' + P([b[0], b[1] + 5]) + ' ' + P([b[0] + 14.6, b[1] - 4]) + '" fill="none" stroke="#B9905E" stroke-width="2"/>' + pipe('M' + P([b[0] - 16.8, b[1] - 11.6]) + ' Q' + P([b[0], b[1] - 1]) + ' ' + P([b[0] + 16.8, b[1] - 11.6]), '#D9B47E', 1.8);
      if (o.card) s += '<path d="M' + P([b[0] + 2, b[1] - 8]) + ' l12,-4 l2,11 l-12,4 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.74" stroke-linejoin="round"/><circle cx="' + n(b[0] + 9) + '" cy="' + n(b[1] - 3) + '" r="2.4" fill="#D56157"/>';
      if (o.ribbon) s += '<path d="M' + P([b[0], b[1] - 29]) + ' q-10,-9 -10,0 q2,5 10,0 q10,-9 10,0 q-2,5 -10,0 Z" fill="#D56157" stroke="#8A535A" stroke-width="0.74" stroke-linejoin="round"/>';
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
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c, i, B = { top: '#C3D3E4', side: '#8FA8C2' }, roll = o.roll !== false, L = o.stop ? '#D9685E' : o.run ? '#86C08C' : '#C3CCDA';
    if (o.highlight) s += ring(x, F, 46, 22);
    s += PRO.shade(x, F, -40, 41, -13, 13, 0, .24);
    // the roll of paper lies between two arms
    [9, -11].forEach(function (v, k) {
      s += PRO.box(x, F, -33, -14, v, v + 2.4, 0, 6, { t: '#B9C3D4', l: '#8792A8', r: '#76839C' }, { R: 1, f: .6 });
      if (k === 0) { var pt = [], r = roll ? 11 : 3.4; for (i = 0; i < 16; i++) pt.push([-28 + r * Math.cos(i * Math.PI / 8), 15 + r * Math.sin(i * Math.PI / 8), 1.4]); s += sweep(x, F, 'v', pt, -8, 8, roll ? { t: '#FFFFFF', m: '#E3E9F1', d: '#C3CEDE' } : { t: '#E6CFA9', m: '#C9A87C', d: '#A98B68' }); c = Q(x, F, -28, -8, 15); s += '<g transform="matrix(1 .5 0 1 ' + P(c) + ')">' + (roll ? '<circle r="7.6" fill="none" stroke="#B9C3D4" stroke-width=".8"/><circle r="3" fill="#C9A87C" stroke="#8B7354" stroke-width=".7"/>' : '<circle r="1.2" fill="#8B7354"/>') + '</g>'; }
    });
    c = Q(x, F, -28, -9.6, 0); s += pipe('M' + P(c) + ' V' + n(c[1] - 15), '#A9B4C8', 2.6) + el(c[0], c[1] - 15, 2.2, 2.4, '#C3CCDA', .7);
    // the press: a round body with a window, two inked rolls behind it, and buttons
    s += sweep(x, F, 'v', [[-15, 1, 2], [21, 1, 2], [21, 26, 6], [15, 40, 6], [-15, 40, 6]], -14, 14, body3(B));
    s += '<g transform="' + U1(x, F, -14, 40) + '"><rect x="-10" y="6" width="24" height="15" rx="3" fill="#F4F7FB"' + LN(B.side, .8) + '/><rect x="-7.4" y="8" width="18.8" height="4.6" rx="2.3" fill="#7E9CC6"/><rect x="-7.4" y="14.2" width="18.8" height="4.6" rx="2.3" fill="#D9857A"/><path d="M-6,9.4 h16 M-6,15.6 h16" stroke="#fff" stroke-opacity=".5" stroke-width="1" stroke-linecap="round"/><path d="M-11,26 H17 M-11,33.6 H17" stroke="' + mix(B.side, '#2B3A5C', .28) + '" stroke-width="1" stroke-linecap="round" stroke-opacity=".7"/><circle cx="-8" cy="29.8" r="1.7" fill="#F0CE8C"/><circle cx="-2.6" cy="29.8" r="1.7" fill="#fff"/></g>';
    c = Q(x, F, 0, 0, 40); s += cyl(c[0], c[1] - 1.6, 4.6, 1.6, { top: '#DDE3EC', side: '#A9B4C8' }, { shadow: false }) + vol('M' + P([c[0] - 3.4, c[1] - 2]) + ' v-3.4 q0,-3.4 3.4,-3.4 q3.4,0 3.4,3.4 v3.4 q-3.4,2 -6.8,0 Z', L, .8);
    // the tray with the papers
    c = Q(x, F, 31, 0); s += prism(c[0], c[1] - 8, 11, 10, 8, WOOD, { shadow: false, R: 3 });
    if (o.stop) s += '<path d="M' + P([c[0] - 13, c[1] - 12]) + ' l8,-6 l4,4 l5,-6 l3,6 l7,1 l-9,8 l-6,-2 l-4,3 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.8" stroke-linejoin="round"/>';
    else if (o.run) for (i = 0; i < 3; i++) { s += prism(c[0], c[1] - 11 - i * 3, 9, 8, 3, PAPER, { shadow: false, R: 1.6 }); if (i === 2) s += '<g transform="' + onTop(c[0], c[1] - 17) + '"><path d="M-6,-5 h12 M-6,0 h7 M-6,4 h7" stroke="#A3AEC1" stroke-width="1.3" stroke-linecap="round"/><rect x="3" y="-.6" width="3.6" height="4.8" rx=".6" fill="#AAC9E9"/></g>'; }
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
    s += prism(x, y, hu, hv, 44, { top: '#E3B49E', side: '#C98D74' }, { R: 4 });
    g = '<path d="M-30,20 H29 M-30,28 H29 M-30,36 H29" stroke="#E0B49E" stroke-width=".8" stroke-opacity=".7"/><rect x="-27" y="16" width="53.6" height="27" rx="2.4" fill="' + (o.shut ? '#A9B4C8' : '#7C87A0') + '"' + LN('#A9705A', .9) + '/>';
    if (o.shut) for (i = 0; i < 4; i++) g += '<path d="M-25,' + (21 + i * 5) + ' h49.6" stroke="#8792A8" stroke-width="0.9" stroke-linecap="round"/>';
    else { g += '<path d="M-25,18.2 h49.6" stroke="#5F6D8A" stroke-width="2.6" stroke-opacity=".5" stroke-linecap="round"/><path d="M-26.6,42.4 h52.8 v-3 h-52.8 Z" fill="#D9D3C9"/>'; for (i = 0; i < m; i++) g += '<path d="M' + n(-23.6 + i * 16.2) + ',24 V40 q7.1,3.6 14.2,0 V24 Z" fill="#EDF1F6" stroke="#A3AEC1" stroke-width=".8"/><path d="M' + n(-12.8 + i * 16.2) + ',26 V41" stroke="#C3CEDE" stroke-width="3"/><ellipse cx="' + n(-16.5 + i * 16.2) + '" cy="24" rx="7.1" ry="2.6" fill="#fff" stroke="#A3AEC1" stroke-width="0.8"/><ellipse cx="' + n(-16.5 + i * 16.2) + '" cy="24" rx="2" ry=".9" fill="#C9A87C"/>'; }
    g += '<rect x="-21" y="1.6" width="42" height="11.6" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/>' + txt(0, 11.6, o.sign || 'paper', 12, { weight: 800, max: 38 });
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
    o = o || {}; var x = o.x, y = o.y, F = y + 22, s = '', H = ['#2B2523', '#C28D55', '#844E32'], S = ['deep', 'light', 'mid'], C = ['blue', 'yellow', 'green'];
    if (o.highlight) s += ring(x, F, 46, 24);
    [-30, 0, 30].forEach(function (u, i) {
      var c = Q(x, y, u, -3), p = Q(x, F, u, 17), e;
      s += '<g transform="translate(' + P([p[0], p[1]]) + ') scale(.8) translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: C[i], skin: S[i], hair: H[i], face: 'left', sad: o.phone, hold: 'none' }) + '</g>';
      s += prism(c[0], c[1], 12, 9, 22, WOOD, { sdy: 3, sw: 1.4 });
      if (o.phone) { s += prism(c[0], c[1] - 5, 6, 5, 5, { top: '#E8958B', side: '#CC6F64' }, { shadow: false, R: 2 }) + '<path d="M' + P([c[0] - 7, c[1] - 11]) + ' l14,7" stroke="' + PRO.tone('#E38176') + '" stroke-width="4.9" stroke-linecap="round"/><path d="M' + P([c[0] - 7, c[1] - 11]) + ' l14,7" stroke="#E38176" stroke-width="3.6" stroke-linecap="round"/>'; }
      else { s += prism(c[0], c[1] - 3, 6, 6, 3, { top: '#fff', side: '#c9ced6' }, { shadow: false, sw: 1.1 }) + '<g transform="' + onTop(c[0], c[1] - 3) + '"><rect rx="0.6" x="-4" y="-4.4" width="8" height="3" fill="#6CAC79"/><path d="M-3.4,1 h1.6 M-.8,1 h1.6 M1.8,1 h1.6 M-3.4,3.8 h1.6 M-.8,3.8 h1.6 M1.8,3.8 h1.6" stroke="#8F9CB4" stroke-width="1.2" stroke-linecap="round"/></g>'; }
      e = Q(c[0], c[1], 0, 9); s += '<g transform="' + onLeft(c[0], c[1], 9) + '"><circle cx="0" cy="11" r="3.6" fill="' + (o.phone ? '#D56157' : '#6CAC79') + '" stroke="' + PRO.tone((o.phone ? '#D56157' : '#6CAC79')) + '" stroke-width="0.68"' + NS + '/></g>';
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
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 32, hv = 28, s = '', m = o.calls || 0, i, K = 50, X = x, Y = F, U = 30, V = 26, R0 = '#D9857A';
    if (o.highlight) s += ring(x, F + PRO.base(U, V), hu + 8, hv + 8);
    s += PRO.shell(X, Y, U, V, K, { t: '#E9F3EC', m: '#C6DDCF', d: '#A3C2B0' }, { t: 3.4, floor: '#F0E3CC' });
    var ph = '<path d="M-6.4,29 v5 q0,3 3,3 h5 q3,0 3,-4 V22" fill="none" stroke="#B9857D" stroke-width="1.1" stroke-linecap="round"/><rect x="-7" y="11" width="14" height="19" rx="3" fill="' + R0 + '"' + LN(R0, .8) + '/><circle cx="1.6" cy="22" r="3.6" fill="#fff" stroke="#B9857D" stroke-width=".7"/><circle cx="1.6" cy="22" r="1.3" fill="#C3CCDA"/>' + pipe('M-4.6,15 V26', '#EDB3AB', 2.6) + '<path d="M-1,14.6 h5.4" stroke="#F6CFC8" stroke-width="1.5" stroke-linecap="round"/>';
    [-13, 13].forEach(function (v) { s += '<g transform="' + 'matrix(1 -.5 0 1 ' + P(Q(X, Y, -U, v, K)).replace(',', ' ') + ')' + '">' + ph + '</g>'; });
    [-14, 14].forEach(function (u) { s += '<g transform="matrix(1 .5 0 1 ' + P(Q(X, Y, u, V, K)).replace(',', ' ') + ')">' + ph + '</g>'; });
    var W = [[-18, 13, 'orange', 'mid', '#3A2F2B'], [14, 13, 'purple', 'light', '#C28D55'], [-18, -14, 'green', 'deep', '#2B2523'], [14, -14, 'yellow', 'light', '#8d8790']];
    for (i = 0; i < m; i++) { var p = Q(x, F, W[i][0], W[i][1]); s += '<g opacity="' + (o.light ? .6 : 1) + '">' + mini(p[0], p[1], .74, { shirt: W[i][2], skin: W[i][3], hair: W[i][4], face: i % 2 ? 'right' : 'left', pose: 'phone', thing: pipe('M9.4,-75 q3.6,4.4 .4,9.4', R0, 3) }) + '</g>'; }
    return wrapG('ido-phoneroom', '<g transform="translate(' + P([x, F]) + ') scale(.86) translate(' + P([-x, -F]) + ')">' + s + '</g>', o);
  }
  G.phoneRoom = function (x, y) { return { x: x, y: y - 11, a: 52, t: 45, hu: 26, hv: 22 }; };
  // end PhoneRoom

  // begin FishTable
  // FishTable: a person behind a table with ice and fish. In this course: a subscriber that has room for some items only.
  // o: fish (0 to 4), over (true: fish also lie on the floor), sad, shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 28. Outline G.fishTable(x, y).
  function FishTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 16, s = '', c = Q(x, y + 28, 0, hv + 8), i, m = o.fish == null ? 2 : o.fish, C = ['#84B2D5', '#E9A691', '#A0CBB1', '#B8A8D2'];
    function fish(px, py, col, k) { return '<g transform="translate(' + P([px, py]) + ') rotate(' + (k || 24) + ')"><path d="M-9,0 q6,-7 14,0 l5,-4 v8 l-5,-4 q-8,7 -14,0 Z" fill="' + col + '" stroke="' + PRO.tone(col) + '" stroke-width="0.74" stroke-linejoin="round"/><circle cx="-5" cy="-.6" r="1.1" fill="#4A5A7C"/><path d="M-1,-2.4 q2,2.4 0,4.6" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1"/></g>'; }
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', sad: o.sad, hold: 'none' });
    s += prism(x, y, hu, hv, 28, { top: '#e6f4fb', side: '#8FB8CF' }, { R: 4 });
    [[-26, 8], [-12, -10], [4, 11], [20, -8], [27, 9], [-2, -2], [12, 2], [-20, -4]].forEach(function (q) { var k = Q(x, y, q[0], q[1]); s += '<path d="M' + P([k[0] - 3, k[1]]) + ' l3,-3 l3,3 l-3,2 Z" fill="#fff" stroke="#8FB8CF" stroke-width="0.72"/>'; });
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
    if (o.highlight) s += ring(x, F + (o.cold ? PRO.base(hu, hv) : 0), hu + 9, hv + 9);
    if (o.cold) {
      s += PRO.shell(x, F, hu - 1, hv - 1, K, { t: '#E3F0FA', m: '#BDD8EC', d: '#98BDD8' }, { t: 3.4, floor: '#E6F1FA' });
      s += '<g transform="matrix(1 .5 0 1 ' + P(Q(x, F, 14, hv - 1, K)).replace(',', ' ') + ')"><path d="M0,6 v14 M-6,9.5 l12,7 M6,9.5 l-12,7" stroke="#6FA3CB" stroke-width="2.2" stroke-linecap="round"/></g>';
    } else s += PRO.box(x, F, -hu, hu, -hv, hv, -2, 0, { t: '#EFE4CE', l: '#CDBB98', r: '#B9A682' }, { R: 7, f: .8 });
    [[-14, 12], [14, 12], [-14, -12], [14, -12]].forEach(function (q, j) {
      var n4 = Math.floor(m / 4) + (j < m % 4 ? 1 : 0);
      for (i = 0; i < n4; i++) { var c = Q(x, F, q[0], q[1]); s += prism(c[0], c[1] - (i + 1) * 11, 12, 10, 11, { top: '#EEC596', side: '#C28C59' }, { shadow: false, sw: 1.3 }); if (i === n4 - 1) { var z = c[1] - (i + 1) * 11; s += '<path d="' + poly([Q(c[0], z, -9, -7), Q(c[0], z, -9, 7), Q(c[0], z, 9, 7), Q(c[0], z, 9, -7)]) + '" fill="#e6f4fb" stroke="#8F9CB4" stroke-width="0.62"/><g transform="translate(' + P([c[0], z]) + ') rotate(24) scale(.9)"><path d="M-9,0 q6,-6 14,0 l5,-4 v8 l-5,-4 q-8,6 -14,0 Z" fill="' + ['#84B2D5', '#E9A691', '#A0CBB1', '#B8A8D2'][j] + '" stroke="' + PRO.tone(['#84B2D5', '#E9A691', '#A0CBB1', '#B8A8D2'][j]) + '" stroke-width="0.74" stroke-linejoin="round"/></g>'; } }
    });
    if (o.smell) [-20, 0, 20].forEach(function (d) { s += '<path d="M' + P([x + d, F - 46 - (d ? 0 : 8)]) + ' q5,-5 0,-10 q-5,-5 0,-10" fill="none" stroke="#819959" stroke-width="2.4" stroke-linecap="round"/>'; });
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
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'light', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', sad: o.sad, headset: true, hold: 'none' });
    s += prism(x, y, hu, hv, 28, { top: '#DDD0EE', side: '#A893CC' }, { R: 4 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="-21" y="8" width="42" height="13" rx="2" fill="' + (o.air ? '#F9B5AC' : '#cdd5df') + '" stroke="' + PRO.tone((o.air ? '#F9B5AC' : '#cdd5df')) + '" stroke-width="0.74"' + NS + '/>' + txt(0, 18.6, 'on air', 12, { weight: 800, max: 38 }) + '</g>';
    k = Q(x, y, 18, 0); s += cyl(k[0], k[1] - 2.4, 10, 2.4, { top: '#5F7198', side: '#46557A' }, {}) + '<ellipse cx="' + n(k[0]) + '" cy="' + n(k[1] - 2.4) + '" rx="3.6" ry="1.8" fill="' + (o.record ? '#EEB645' : '#C3CCDA') + '" stroke="' + PRO.tone((o.record ? '#EEB645' : '#C3CCDA')) + '" stroke-width="0.62"/>';
    k = Q(x, y, -10, 2); s += cyl(k[0], k[1] - 1.4, 5, 1.4, { top: '#A9B4C8', side: '#7E8CA8' }, { shadow: false }) + pipe('M' + P([k[0], k[1] - 2]) + ' v-9', '#A9B4C8', 1.8) + '<rect x="' + n(k[0] - 4.4) + '" y="' + n(k[1] - 24) + '" width="8.8" height="14" rx="4.4" fill="#e6e9ef" stroke="#8F9CB4" stroke-width="0.81"/><path d="M' + P([k[0] - 4, k[1] - 17]) + ' h8 M' + P([k[0] - 4, k[1] - 20]) + ' h8" stroke="#A9B4C8" stroke-width="0.9"/>';
    if (o.noise) s += '<path d="M' + P([k[0] - 20, k[1] - 26]) + ' l5,6 l4,-9 l4,11 l5,-14 l4,12 l5,-8 l3,5" fill="none" stroke="#D56157" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"/>';
    return wrapG('ido-studiodesk', s, o);
  }
  G.studioDesk = function (x, y) { return { x: x, y: y, a: 48, t: 28, hu: 32, hv: 18 }; };
  // end StudioDesk

  // begin RadioSet
  // RadioSet: a radio on a small table. In this course: a subscriber of a hot publisher.
  // o: on (default true: sound comes out), noise (true: the sound is bad), mat ({top, side}), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.radioSet(x, y).
  function RadioSet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', on = o.on !== false, m = o.mat || { top: '#E0B48E', side: '#BC8A64' };
    if (o.highlight) s += ring(x, y + 26, 32, 24);
    [[-18, 11], [-18, -11], [18, 11], [18, -11]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 23, 15, 4, WOOD, { sdy: 4, sw: 1.5 });
    var c = Q(x, y, 0, 2), a = Q(x, y - 24, 14, -2);
    s += pipe('M' + P([a[0], a[1] + 1]) + ' l9,-14', '#A9B4C8', 1.3) + el(a[0] + 9, a[1] - 13, 2, 2, '#C3CCDA', .7);
    s += prism(c[0], c[1] - 24, 19, 7, 24, m, { shadow: false, R: 3.2 });
    s += '<g transform="' + onLeft(c[0], c[1] - 24, 7) + '"><circle cx="-8" cy="12" r="7.4" fill="#fff4dc" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/><path d="M-13,10 h10 M-14,13 h12 M-12,16 h8" stroke="#B99F7C" stroke-width="1.3" stroke-linecap="round"/><rect x="3" y="5" width="12" height="5.6" rx="1" fill="' + (on ? '#FAD579' : '#C3CCDA') + '" stroke="' + PRO.tone((on ? '#FAD579' : '#C3CCDA')) + '" stroke-width="0.68"' + NS + '/><circle cx="5.6" cy="16.6" r="2.2" fill="#F4E3CB" stroke="#8B7354" stroke-width=".7"/><circle cx="12.6" cy="16.6" r="2.2" fill="#F4E3CB" stroke="#8B7354" stroke-width=".7"/></g>';
    if (on) { var w = [c[0] - 30, c[1] - 20]; s += o.noise ? '<path d="M' + P([w[0] + 4, w[1] - 12]) + ' l-6,4 l7,3 l-9,4 l8,3 l-6,5" fill="none" stroke="#D56157" stroke-width="2.4" stroke-linejoin="round" stroke-linecap="round"/>' : '<path d="M' + P([w[0] + 2, w[1] - 6]) + ' q-5,7 0,14 M' + P([w[0] - 5, w[1] - 10]) + ' q-8,11 0,22" fill="none" stroke="#4B8D6C" stroke-width="2.4" stroke-linecap="round"/>'; }
    return wrapG('ido-radioset', s, o);
  }
  G.radioSet = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 24, hv: 16 }; };
  // end RadioSet

  // begin CableBoard
  // CableBoard: a board with four cables. In this course: the operators of a chain, and the checkpoint that names one of them.
  // o: tags (true: each cable has a name tag), bad (0 to 3: this cable is broken, with a spark), highlight, enter, dim.
  // Its front is along U. (x, y) is the top edge; floor at y + 50. Outline G.cableBoard(x, y).
  function CableBoard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g, C = ['#7E9CC6', '#86BD91', '#DDB05E', '#AE9BD0'], i;
    if (o.highlight) s += ring(x, y + 50, 39, 17);
    s += prism(x, y + 46, 28, 10, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y, 32, 4, 46, { top: '#E6E9EF', side: '#A9B4C8' }, { shadow: false, R: 3 });
    g = '<rect x="-29" y="3" width="58" height="40" rx="2.4" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/>';
    for (i = 0; i < 4; i++) {
      var cx = -21 + i * 14, bad = o.bad === i;
      g += '<circle cx="' + cx + '" cy="8.4" r="2.6" fill="#C3CCDA" stroke="#7D8CA8" stroke-width=".7"/><circle cx="' + cx + '" cy="38" r="2.6" fill="#C3CCDA" stroke="#7D8CA8" stroke-width=".7"/>';
      g += bad ? '<path d="M' + cx + ',9 q5,6 0,11 M' + cx + ',29 q-4,4 0,9" fill="none" stroke="' + C[i] + '" stroke-width="3.4"' + NS + ' stroke-linecap="round"/><path d="M' + (cx - 5) + ',22 l4,-2 l1,4 l4,-3 l-1,5 l3,1" fill="none" stroke="#D56157" stroke-width="1.76"' + NS + ' stroke-linejoin="round"/>' : '<path d="M' + cx + ',9 q5,14 0,29" fill="none" stroke="' + C[i] + '" stroke-width="3.4"' + NS + ' stroke-linecap="round"/>';
      if (o.tags) g += '<rect x="' + (cx - 5.6) + '" y="12" width="11.2" height="7" rx="1" fill="' + (bad ? '#FAD579' : '#fff') + '" stroke="' + PRO.tone((bad ? '#FAD579' : '#fff')) + '" stroke-width="0.62"' + NS + '/><path d="M' + (cx - 3.4) + ',15.5 h6.8" stroke="#8F9CB4" stroke-width="1"/>';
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
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 36, hv = 32, s = '', m = o.boxes == null ? 8 : o.boxes, h = o.small ? 8 : 12, C = [{ top: '#EEC596', side: '#C28C59' }, { top: '#b9d6f3', side: '#668EBF' }, { top: '#D0E5BB', side: '#86AC68' }, { top: '#F2C0CC', side: '#C58CA0' }], W = [];
    if (o.highlight) s += ring(x, F + PRO.base(hu, hv), hu + 7, hv + 7);
    s += PRO.shade(x, F + 6, -hu, hu, -hv, hv, 0, .22) + PRO.box(x, F, -hu, hu, -hv, hv, -PRO.base(hu, hv), 0, o.full ? { t: '#F9DDD8', l: '#D9857A', r: '#C46F64' } : { t: '#EEE9DF', l: '#C9C1B3', r: '#B5AC9D' }, { R: 7, f: .8 }) + '<path d="' + seg(Q(x, F, -hu + 4, 0), Q(x, F, hu - 4, 0)) + '" stroke="#E8BD62" stroke-width="1.8" stroke-dasharray="5 4" stroke-linecap="round"/>';
    [18, -18].forEach(function (v) { [-25, -8.4, 8.4, 25].forEach(function (u) { W.push([u, v]); }); });
    W.forEach(function (q, j) {
      var k = Math.floor(m / 8) + (j < m % 8 ? 1 : 0), c = Q(x, F, q[0], q[1]), i, w = o.gaps ? 8 : 6.6;
      for (i = 0; i < k; i++) { var z = c[1] - (i + 1) * h; s += prism(c[0], z, w, w + 1, h, C[(j + i) % 4], { shadow: false, R: 1.8 }); s += '<g transform="' + onLeft(c[0], z, w + 1) + '"><rect rx="1.6" x="-4" y="2" width="8" height="' + (o.small ? 3 : 5) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/></g>'; if (o.gaps && i === k - 1) { var t = Q(c[0], z, 3.6, 0); s += '<path d="' + poly([Q(c[0], z, 1, -7), Q(c[0], z, 1, 7), Q(c[0], z, 6.4, 7), Q(c[0], z, 6.4, -7)]) + '" fill="#fff" stroke="#8F9CB4" stroke-width="0.6" stroke-dasharray="2.4 1.6"/>'; } }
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
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 19, H = 34, F = y + 44, T = F - H, s = '', c, l = o.label == null ? 12 : o.label, M = { top: '#F0D6B4', side: '#D6AC80' };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, T, hu, hv, H, M, { R: 4 });
    s += PRO.well(x, F, -hu + 3, hu - 3, -hv + 3, hv - 3, H, 14, 3, '#B99A72', '#97795A');
    if (o.goods !== false) {
      c = Q(x, T, -18, 0); s += prism(c[0], c[1] - 10, 7, 10, 12, { top: '#b9d6f3', side: '#668EBF' }, { shadow: false, sw: 1.2 });
      c = Q(x, T, -3, 4); s += cyl(c[0], c[1] - 12, 6.6, 14, { top: '#F2C0CC', side: '#C58CA0', round: '#DCA2B4' }, { sw: 1.2 });
      c = Q(x, T, 8, -2); s += prism(c[0], c[1] - 6, 5, 10, 8, { top: '#D0E5BB', side: '#86AC68' }, { shadow: false, sw: 1.2 });
    }
    if (o.gap) { c = Q(x, T, 20, 0); s += prism(c[0], c[1] - 7, 6, 14, 9, { top: '#ffffff', side: '#dfe5ee' }, { shadow: false, sw: 1.2 }); }
    if (l) { var w = l >= 12 ? 40 : 26; s += '<g transform="' + onLeft(x, T, hv) + '"><rect x="' + (-hu + 3) + '" y="8" width="' + w + '" height="18" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(-hu + 3 + w / 2, 21.6, o.tag || l, 13, { weight: 800, max: w - 4 }) + '</g>'; }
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
    s += prism(x, y, hu, hv, 46, { top: '#DCEDE4', side: '#8FBBA6' }, { R: 3.4 });
    g = inside(-21, 4.6, 41.6, 37, '#8FBBA6', [22]);
    for (i = 0; i < 8; i++) { var cx = -15.6 + (i % 4) * 10.2, cy = 17 + Math.floor(i / 4) * 19.6; if (i < m) g += '<circle cx="' + n(cx) + '" cy="' + cy + '" r="4.6" fill="#b9d6f3" stroke="#7E94B3" stroke-width="0.68"' + NS + '/><circle cx="' + n(cx) + '" cy="' + cy + '" r="1.8" fill="#fff" stroke="#8F9CB4" stroke-width="0.6"/>'; }
    
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    var c = Q(x, y, 0, 0); s += '<g transform="' + onTop(c[0], c[1]) + '"><rect rx="1.8" x="-14" y="-8" width="28" height="16" fill="#b9d6f3" stroke="#7E94B3" stroke-width="0.74"' + NS + '/><path d="M-9,-4 h8 v8 h-8 z M3,-4 h7 M3,0 h7 M3,4 h5" fill="none" stroke="#fff" stroke-width="1.28"' + NS + '/></g>';
    return wrapG('ido-planroom', s, o);
  }
  G.planRoom = function (x, y) { return { x: x, y: y, a: 37, t: 46, hu: 24, hv: 13 }; };
  // end PlanRoom

  // begin VineRow
  // VineRow: a row of vines with grapes. In this course: a thread pool of work, the code that makes new objects.
  // o: grapes (0 to 6), highlight, enter, dim. The row is along U. (x, y) is the top middle; floor at y + 46. Outline G.vineRow(x, y).
  function VineRow(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 46, s = '', m = o.grapes == null ? 6 : o.grapes, i;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + PRO.tone(c) + "\" stroke-width=\".5\"/>"; }); return t; }
    if (o.highlight) s += ring(x, F, 44, 17);
    s += PRO.box(x, F, -38, 38, -10, 10, -2, 0, { t: '#E2D0B0', l: '#BFA67F', r: '#AB936D' }, { R: 5, f: .8 });
    [-28, 0, 28].forEach(function (u) { var c = Q(x, F, u, 0); s += el(c[0], c[1], 7, 3, '#C9B088', 0) + pipe('M' + P(c) + ' q-3,-12 1,-30', '#B08A66', 3.6); });
    var a = Q(x, F - 34, -36, 0), b = Q(x, F - 34, 36, 0), LF = [];
    for (i = 0; i < 7; i++) { var f = i / 6; LF.push([a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f - (i % 2) * 4, 10.6]); }
    s += puff(LF, '#A5CF99') + '<path d="' + LF.map(function (q) { return 'M' + P([q[0] - 6, q[1] - 2]) + ' q1.4,-5 6,-5.4'; }).join(' ') + '" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.8" stroke-linecap="round"/><path d="' + LF.map(function (q) { return 'M' + P([q[0] - 1, q[1] + 3]) + ' q3.4,2.6 6.4,-1'; }).join(' ') + '" fill="none" stroke="#6F9E6B" stroke-width="1.2" stroke-linecap="round"/>';
    for (i = 0; i < m; i++) { var g = (i + .5) / 6; s += grape(a[0] + (b[0] - a[0]) * g, a[1] + (b[1] - a[1]) * g + 3, '#7B5FA7', 1); }
    return wrapG('ido-vinerow', s, o);
  }
  G.vineRow = function (x, y) { return { x: x, y: y, a: 46, t: 46, hu: 36, hv: 10 }; };
  // end VineRow

  // begin PickerTeam
  // PickerTeam: three people who pick grapes. In this course: threads that make new objects, each with its own buffer (TLAB).
  // o: baskets (true: each person has a basket), fill (0 to 3: grapes in the baskets), sad, highlight, enter, dim.
  // (x, y) is the chest of the middle person; floor at y + 40. Outline G.pickerTeam(x, y).
  function PickerTeam(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', W = [[0, 19, 'blue', 'deep', '#2B2523', 'left'], [-21, -7, 'orange', 'light', '#844E32', 'left'], [21, -7, 'green', 'mid', '#C28D55', 'right']], m = o.fill || 0;
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + PRO.tone(c) + "\" stroke-width=\".5\"/>"; }); return t; }
    if (o.highlight) s += ring(x, F, 37, 32);
    W.forEach(function (w) {
      var p = Q(x, F, w[0], w[1]);
      s += '<g transform="translate(' + P([p[0], p[1]]) + ') scale(.82) translate(' + P([-p[0], -p[1]]) + ')">' + D.Person({ x: p[0], y: p[1] - 40, shirt: w[2], skin: w[3], hair: w[4], face: w[5], sad: o.sad, hold: 'none' }) + '</g>';
      if (o.baskets) { var b = [p[0] - 1, p[1] - 17]; s += pipe('M' + P([b[0] - 9, b[1]]) + ' q9,-15 18,0', '#C9A478', 1.5); if (m) s += grape(b[0] - 4, b[1] - 3, '#7B5FA7', .8) + grape(b[0] + 4, b[1] - 3 - (m > 1 ? 2 : 0), '#987BC2', .8); s += vol('M' + P([b[0] - 10, b[1]]) + ' Q' + P([b[0], b[1] + 3]) + ' ' + P([b[0] + 10, b[1]]) + ' L' + P([b[0] + 7.4, b[1] + 9]) + ' Q' + P([b[0], b[1] + 12.4]) + ' ' + P([b[0] - 7.4, b[1] + 9]) + ' Z', '#E3C596', .8) + '<path d="M' + P([b[0] - 8.6, b[1] + 4.6]) + ' Q' + P([b[0], b[1] + 8]) + ' ' + P([b[0] + 8.6, b[1] + 4.6]) + '" fill="none" stroke="#B9905E" stroke-width="1.4"/>'; }
      else if (m) s += grape(p[0] - 1, p[1] - 21, '#7B5FA7', .9);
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
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + PRO.tone(c) + "\" stroke-width=\".5\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 40, 36, 34);
    s += cyl(x, y, R, 40, { top: '#E3C596', side: '#CDA373' }, {});
    // the staves, two iron hoops, the inside with its wood
    var st = '', hp = function (d) { var p = 'M' + P([x - R + 1.6, y + d + .4]) + ' A' + (R - 1.2) + ',' + R / 2 + ' 0 0 0 ' + P([x + R - 1.6, y + d + .4]); return '<path d="' + p + '" fill="none" stroke="#7E8CA8" stroke-width="4"/><path d="' + p + '" fill="none" stroke="#B4BFD0" stroke-width="2.8"/>'; };
    [-.94, -.76, -.5, -.18, .18, .5, .76, .94].forEach(function (e) { var h = Math.sqrt(1 - e * e) * R / 2; st += 'M' + P([x + e * R, y + h + 1.6]) + ' v37 '; });
    s += '<path d="' + st + '" stroke="#A98055" stroke-width=".8" stroke-opacity=".7"/>' + hp(10) + hp(29) + el(x, y, R - 3.4, R / 2 - 1.8, '#A98B68', .8) + '<path d="M' + P([x - R + 5, y + 1]) + ' A' + n(R - 5) + ',' + n(R / 2 - 2.6) + ' 0 0 1 ' + P([x + R - 5, y + 1]) + ' A' + n(R - 4) + ',' + n(R / 2 - 6) + ' 0 0 0 ' + P([x - R + 5, y + 1]) + ' Z" fill="#7F6850" fill-opacity=".55"/>';
    if (l) { var k = 14 + l * 4.4; s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 2 - l) + '" rx="' + n(k + 1) + '" ry="' + n(k / 2) + '" fill="#8068AC" stroke="#66508E" stroke-width="0.74"/>'; for (i = 0; i < l * 5; i++) { var a = i * 2.4, r = k * .82 * Math.sqrt((i + .5) / (l * 5)); s += grape(x + Math.cos(a) * r, y - 3 - l * 1.6 + Math.sin(a) * r * .5, i % 2 ? '#7B5FA7' : '#987BC2', .9); } }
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
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + PRO.tone(c) + "\" stroke-width=\".5\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 26, hu + 9, hv + 12);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'yellow', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += prism(x, y, hu, hv, 26, WOOD, { sdy: 4, sw: 1.5 });
    b = Q(x, y, 0, 0); s += prism(b[0], b[1] - 17, 17, 7, 17, { top: '#f4f1ec', side: '#c9ced6' }, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(b[0], b[1] - 17, 7) + '"><rect x="-14" y="2.6" width="28" height="12" rx="1.4" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.68"' + NS + '/>' + txt(0, 13, o.value == null ? '0' : o.value, 12, { weight: 800, max: 26 }) + '</g>';
    s += cyl(b[0], b[1] - 22, 15, 2.4, { top: '#e6e9ef', side: '#8e94a1', round: '#b9c0ca' }, { sw: 1.2 });
    if (o.grapes) s += grape(b[0] - 5, b[1] - 30, '#7B5FA7', .9) + grape(b[0] + 5, b[1] - 29, '#987BC2', .9) + grape(b[0], b[1] - 33, '#7B5FA7', .9);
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
    function grape(px, py, c, k) { var t = "", j; [[0,0],[-4,0],[4,0],[-2,4],[2,4],[0,8]].forEach(function (q) { t += "<circle cx=\"" + n(px + q[0] * k) + "\" cy=\"" + n(py + q[1] * k) + "\" r=\"" + n(2.7 * k) + "\" fill=\"" + c + "\" stroke=\"" + PRO.tone(c) + "\" stroke-width=\".5\"/>"; }); return t; }
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, WOOD, { R: 4 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-25,9 h49 M-25,17 h49" stroke="#B08D62" stroke-width="0.9" stroke-linecap="round"/></g>';
    s += PRO.well(x, y + 26, -hu + 2.6, hu - 2.6, -hv + 2.6, hv - 2.6, 26, 8, 3, '#B99A72', '#97795A');
    if (o.full !== false) for (i = 0; i < 3; i++) for (j = 1; j >= 0; j--) {
      c = Q(x, y, -17 + i * 17, j ? 8 : -8);
      if (o.wrapped) { s += prism(c[0], c[1] - 14, 7.4, 6.6, 14, { top: '#fff', side: '#e3b7c3' }, { shadow: false, sw: 1.2 }) + '<path d="M' + P([c[0], c[1] - 15]) + ' q-7,-7 -7,0 q1,4 7,0 q7,-7 7,0 q-1,4 -7,0 Z" fill="#D56157" stroke="#8A535A" stroke-width="0.62"/>'; }
      else s += grape(c[0] - 3, c[1] - 6, '#7B5FA7', 1) + grape(c[0] + 4, c[1] - 4, '#987BC2', 1);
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
    s += water(x, y + 22, hu + 3, hv + 4, [[-20, -16], [14, -16.5], [-33, 6]]);
    [[-30, 11], [30, 11], [-30, -11], [0, -11], [30, -11]].forEach(function (q) { c = Q(x, y + 4, q[0], q[1]); s += prism(c[0], c[1], 3, 3, 17, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, hu, hv, 5, WOOD, { shadow: false, sw: 1.5 });
    for (i = -27; i <= 27; i += 9) { var a = Q(x, y, i, -hv + 1.4), b = Q(x, y, i, hv - 1.4); s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="#A98F6C" stroke-width="0.9" stroke-linecap="round"/>'; }
    if (o.person !== false) { c = Q(x, y, 6, 5); s += '<g transform="translate(' + P([c[0], c[1]]) + ') scale(.86) translate(' + P([-c[0], -c[1]]) + ')">' + D.Person({ x: c[0], y: c[1] - 38, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' }) + '</g>'; }
    [-28, 28].forEach(function (u) { c = Q(x, y, u, -9); s += cyl(c[0], c[1] - 9, 3.4, 9, { top: '#E8A198', side: '#D9857A' }, { shadow: false }) + cyl(c[0], c[1] - 11.4, 4.6, 2.6, { top: '#F0BDB6', side: '#D9857A' }, { shadow: false }); });
    return wrapG('ido-pier', s, o);
  }
  G.pier = function (x, y) { return { x: x, y: y, a: 50, t: 22, hu: 36, hv: 15 }; };
  // end Pier

  // begin SailBoat
  // SailBoat: a small sailing boat at its place, with a lamp post. In this course: one object that a reference holds, and the native memory that it owns.
  // o: mat ({top, side} of the hull), sail, gone (true: the place is empty), lamp ('on' | 'off'; none: no lamp post), card (true: a name card hangs on it), highlight, enter, dim.
  // (x, y) is the middle of the deck; the water is at y + 18. Outline G.sailBoat(x, y).
  function SailBoat(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 18, s = '', m = o.mat || { top: '#F2CE8F', side: '#C28C45' }, c, t;
    if (o.highlight) s += ring(x, F, 38, 24);
    s += water(x, F, 31, 17, [[-14, -13], [13, -13], [20, 12], [-22, 9]]);
    if (o.lamp) { c = Q(x, F, -26, 13); s += pipe('M' + P(c) + ' v-37', '#A9B4C8', 2.4) + (o.lamp === 'on' ? '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 42) + '" r="13" fill="#FAD579" opacity=".45"/>' : '') + '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 42) + '" r="6.4" fill="' + (o.lamp === 'on' ? '#FAD579' : '#C3CCDA') + '" stroke="' + PRO.tone((o.lamp === 'on' ? '#FAD579' : '#C3CCDA')) + '" stroke-width="0.81"/>'; }
    if (!o.gone) {
      var hb = { t: mix(m.top, m.side, .1), m: m.side, d: mix(m.side, '#2B3A5C', .22) }, SL = o.sail || '#FFFFFF', w = function (d) { var g = PRO.across([[0, mix(SL, '#2B3A5C', .1)], [.5, SL], [1, mix(SL, '#2B3A5C', .06)]]); return '<defs>' + g.d + '</defs><path d="' + d + '" fill="url(#' + g.id + ')"' + LN(SL, .9) + '/>'; };
      s += hull(x, F, -23, 26, 8.6, 9, hb, { deck: mix(m.top, '#FFFFFF', .4) });
      c = Q(x, F - 9, 1, 0); t = [c[0], c[1] - 53]; s += pipe(seg(c, t), '#C9A478', 2.4) + pipe(seg([c[0], c[1] - 7], [c[0] - 21, c[1] - 17]), '#C9A478', 1.4);
      s += w('M' + P([t[0] - 2.4, t[1] + 3]) + ' L' + P([c[0] - 2.4, c[1] - 9.6]) + ' Q' + P([c[0] - 12, c[1] - 13]) + ' ' + P([c[0] - 21, c[1] - 19]) + ' Q' + P([c[0] - 7, t[1] + 20]) + ' ' + P([t[0] - 2.4, t[1] + 3]) + ' Z') + w('M' + P([t[0] + 2.4, t[1] + 7]) + ' L' + P([c[0] + 2.4, c[1] - 7]) + ' Q' + P([c[0] + 9, c[1] - 4]) + ' ' + P([c[0] + 17, c[1] - 1.6]) + ' Q' + P([c[0] + 14, t[1] + 26]) + ' ' + P([t[0] + 2.4, t[1] + 7]) + ' Z');
      if (o.card) { var k = Q(x, F - 10, -6, -8); s += '<path d="M' + P([k[0] - 3, k[1] - 2]) + ' l16,8 v11 l-16,-8 Z" fill="#fff" stroke="#8F9CB4" stroke-width="0.81" stroke-linejoin="round"/><path d="M' + P([k[0], k[1] + 3.4]) + ' l10,5" stroke="' + INK + '" stroke-opacity=".6" stroke-width="0.87"/>'; }
    }
    return wrapG('ido-sailboat', s, o);
  }
  G.sailBoat = function (x, y) { return { x: x, y: y, a: 44, t: 18, hu: 30, hv: 16 }; };
  // end SailBoat

  // begin BoatRing
  // BoatRing: three small rowing boats that are tied to each other in a ring, and to nothing else. In this course: objects that no root can reach.
  // o: gone (true: only water), highlight, enter, dim. (x, y) is the middle; the water is at y + 14. Outline G.boatRing(x, y).
  function BoatRing(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 14, s = '', W = [[0, 17, '#F2C0CC', '#C58CA0'], [-19, -9, '#b9d6f3', '#668EBF'], [19, -9, '#D0E5BB', '#86AC68']];
    if (o.highlight) s += ring(x, F, 43, 36);
    s += water(x, F, 37, 30, [[-24, 20], [27, 21], [0, -23], [-3, 3]]);
    if (!o.gone) {
      W.forEach(function (w) { var c = Q(x, F, w[0], w[1]), b = body3({ top: w[2], side: w[3] }); s += hull(c[0], c[1], -14, 14.6, 5.8, 7, b); var d = Q(c[0], c[1], -3, 0, 6.6); s += pipe(seg(Q(c[0], c[1], -5, -4.6, 7), Q(c[0], c[1], -5, 4.6, 7)), '#E3C596', 2); });
      [[0, 1], [1, 2], [2, 0]].forEach(function (e) { var a = Q(x, F - 8, W[e[0]][0], W[e[0]][1]), b = Q(x, F - 8, W[e[1]][0], W[e[1]][1]); s += pipe('M' + P(a) + ' Q' + P([(a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 5]) + ' ' + P(b), '#EAD9BC', 1.3); });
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
    s += prism(x, y, hu, hv, 9, { top: '#DCC09A', side: '#BF9B70' }, { R: 5 });
    for (j = 2; j >= 0; j--) for (i = 0; i < 4; i++) { c = Q(x, y, -25.5 + i * 17, -15 + j * 15); s += '<path d="' + PRO.poly([Q(c[0], c[1], -7, -6), Q(c[0], c[1], -7, 6), Q(c[0], c[1], 7, 6), Q(c[0], c[1], 7, -6)], 2.4) + '" fill="#97775A" stroke="#7C5F45" stroke-width="0.7"/>'; }
    for (j = 2; j >= 0; j--) for (i = 0; i < 4; i++) {
      k = R[j * 4 + i]; c = Q(x, y, -25.5 + i * 17, -15 + j * 15);
      if (k === 1) s += '<path d="M' + P(c) + ' v-13" stroke="#6F9E6B" stroke-width="2"/><path d="M' + P([c[0], c[1] - 6]) + ' q-9,-1 -8,-8 q8,0 8,8 q0,-8 8,-9 q1,8 -8,9 Z" fill="#9CCB8C" stroke="#6F9E6B" stroke-width="0.62" stroke-linejoin="round"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 15) + '" r="3.6" fill="#EBA5B5" stroke="#B9768F" stroke-width="0.62"/>';
      else if (k === 2) s += pipe('M' + P(c) + ' q1,-7 6,-6 q3,1 2,4', '#D3B88C', 1.7);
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
    o = o || {}; var x = o.x, y = o.y, F = y + 34, hu = 34, hv = 21, H = 34, s = '', m = o.plants == null ? 3 : o.plants, i, c, f = o.flags || 0, B = '#F1F5FA', p = function (u, v, z) { return Q(x, F, u, v, z); };
    if (o.highlight) s += ring(x, F, hu + 8, hv + 9);
    var bars = function (l, w) { return pipe(l.map(function (q) { return seg(q[0], q[1]); }).join(' '), B, w || 1.6); }, pane = function (l, a, k) { return '<path d="' + PRO.poly(l, 1.4) + '" fill="' + k + '" fill-opacity="' + a + '"/>'; }, rp = [p(-hu, 0, H + 15), p(hu, 0, H + 15)];
    s += PRO.box(x, F, -hu - 1, hu + 1, -hv - 1, hv + 1, -2, 1.4, { t: '#E2D0B0', l: '#CFC8BC', r: '#B9B1A4' }, { R: 3.4, f: .9 });
    // the frame at the back, then the plants, then the glass at the front
    s += bars([[p(-hu, hv, 1), p(-hu, hv, H)], [p(-hu, hv, H), p(hu, hv, H)]], 1.4);
    [[-22, 9], [0, 9], [22, 9], [-22, -9], [0, -9], [22, -9]].forEach(function (q, j) { if (j >= m) return; c = p(q[0], q[1], 1); s += pipe('M' + P([c[0], c[1] - 6]) + ' v-9', '#8FB57E', 1.8) + cyl(c[0], c[1] - 7, 5.4, 7, { top: '#A98B68', side: '#D9957C' }, { shadow: false }) + puff([[c[0] - 4, c[1] - 16, 5.4], [c[0] + 4, c[1] - 16.4, 5.4], [c[0], c[1] - 21.6, 5.8]], j % 2 ? '#8FBF86' : '#A5CF99') + '<circle cx="' + n(c[0] - 3) + '" cy="' + n(c[1] - 20) + '" r="1.8" fill="#EBA5B5"/><circle cx="' + n(c[0] + 3.4) + '" cy="' + n(c[1] - 16) + '" r="1.8" fill="#EBA5B5"/>'; });
    s += pane([p(-hu, -hv, 1), p(hu, -hv, 1), p(hu, -hv, H), p(-hu, -hv, H)], .34, '#C5E3F0') + pane([p(hu, -hv, 1), p(hu, hv, 1), p(hu, hv, H), rp[1], p(hu, -hv, H)], .46, '#A9CFE2') + pane([rp[0], p(-hu, hv, H), p(hu, hv, H), rp[1]], .5, '#CFE8F3') + pane([p(-hu, -hv, H), rp[0], rp[1], p(hu, -hv, H)], .62, '#E8F5FA');
    s += '<path d="' + seg(p(-28, -hv, 12), p(-22, -hv, 27)) + ' ' + seg(p(-24, -hv, 12), p(-20.6, -hv, 20)) + ' ' + seg(p(16, -hv, 10), p(23, -hv, 26)) + '" stroke="#fff" stroke-opacity=".8" stroke-width="1.8" stroke-linecap="round"/>';
    s += bars([[p(-11, -hv, 1), p(-11, -hv, H)], [p(11, -hv, 1), p(11, -hv, H)], [p(-11, -hv, H), p(-11, 0, H + 15)], [p(11, -hv, H), p(11, 0, H + 15)], [p(hu, 0, 1), p(hu, 0, H + 15)], [p(-hu, -hv, 16), p(hu, -hv, 16)]], 1) + bars([[p(-hu, -hv, 1), p(-hu, -hv, H)], [p(hu, -hv, 1), p(hu, -hv, H)], [p(hu, hv, 1), p(hu, hv, H)], [p(-hu, -hv, H), p(hu, -hv, H)], [p(hu, -hv, H), rp[1]], [rp[1], p(hu, hv, H)], [p(-hu, -hv, H), rp[0]], [rp[0], p(-hu, hv, H)], [rp[0], rp[1]]], 1.8);
    for (i = 0; i < f; i++) { c = p(-22 + i * 22, -hv - 4, 0); s += pipe('M' + P(c) + ' v-17', '#A9B4C8', 1.3) + '<path d="M' + P([c[0] + .6, c[1] - 17.6]) + ' q5.6,-1 11,3.4 q-5.6,1.4 -11,4.8 Z" fill="#EFC36C" stroke="#B48A45" stroke-width="0.7" stroke-linejoin="round"/>'; }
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
      s += '<path d="' + PRO.poly([Q(c[0], c[1], -w + .7, -w + .7), Q(c[0], c[1], -w + .7, w - .7), Q(c[0], c[1], w - .7, w - .7), Q(c[0], c[1], w - .7, -w + .7)], 2.4) + '" fill="' + { y: '#D1E9BC', o: '#E6CFA9', t: '#e3d6f5', '.': '#FFFFFF' }[k] + '" stroke="' + PRO.tone({ y: '#D1E9BC', o: '#E6CFA9', t: '#e3d6f5', '.': '#FFFFFF' }[k]) + '" stroke-width="0.68" stroke-linejoin="round"/>';
      if (k === 'y') s += [[-3, 2], [4, -1]].map(function (d) { return '<path d="M' + P([c[0] + d[0], c[1] + d[1]]) + ' v-6" stroke="#6F9E6B" stroke-width="1.6"/><circle cx="' + n(c[0] + d[0]) + '" cy="' + n(c[1] + d[1] - 7) + '" r="3" fill="#9CCB8C" stroke="#6F9E6B" stroke-width="0.6"/>'; }).join('');
      if (k === 'o') s += '<path d="M' + P(c) + ' v-8" stroke="#B08A66" stroke-width="3" stroke-linecap="round"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 12) + '" r="7" fill="#8FBF86" stroke="#6A9268" stroke-width="0.8"/>';
      if (k === 't') T.push(c);
    }
    if (T.length) { var a = T[0], b = T[T.length - 1], f = [(a[0] + b[0]) / 2, (a[1] + b[1]) / 2]; s += pipe(seg([a[0] - 5, a[1] - 6], [b[0] - 4, b[1] - 8]), '#C09A74', 8) + puff([[a[0] - 4, a[1] - 9, 9], [a[0] + 5, a[1] - 16, 10], [a[0] + 15, a[1] - 6, 9], [a[0] + 5, a[1] - 5, 8]], '#8FBF86') + '<path d="M' + P([a[0] - 3, a[1] - 17]) + ' q3,-6 9,-6" fill="none" stroke="#fff" stroke-opacity=".5" stroke-width="1.8" stroke-linecap="round"/>'; }
    return wrapG('ido-floorplots', '<g transform="translate(' + P([x, y]) + ') scale(.86) translate(' + P([-x, -y]) + ')">' + s + '</g>', o);
  }
  G.floorPlots = function (x, y) { return { x: x, y: y + 4, a: 50, t: 10, hu: 32, hv: 25 }; };
  // end FloorPlots

  // begin Shopper
  // Shopper: a person with a shopping cart and a note. In this course: a thread of the program with a reference to an object.
  // o: sticker ('good' green | 'old' red; none: no sticker), milk (true: the thing is in the cart), sad, shirt, skin, hair, bun, glasses, highlight, enter, dim.
  // (x, y) is the chest; floor at y + 40. Outline G.shopper(x, y).
  function Shopper(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', c = Q(x, F, 15, -7), p = Q(x, F, -13, 9), S0 = o.sticker === 'good' ? '#86BD91' : '#D9857A';
    if (o.highlight) s += ring(x, F, 32, 24);
    // the note is in the hand: a sheet with two lines and a sticker
    var note = '<g transform="rotate(-5 17 -62)"><rect x="7" y="-82" width="25" height="33" rx="2.6" fill="#fff" stroke="#8F9CB4" stroke-width="1.1"/><path d="M11.4,-75.4 h16 M11.4,-69.6 h11" stroke="#A3AEC1" stroke-width="1.6" stroke-linecap="round"/>' + (o.sticker ? '<circle cx="19.4" cy="-58.6" r="6.2" fill="' + S0 + '"' + LN(S0, .9) + '/>' : '<path d="M11.4,-63.8 h14" stroke="#A3AEC1" stroke-width="1.6" stroke-linecap="round"/>') + '</g>';
    s += D.Person({ x: p[0], y: p[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'light', hair: o.hair || '#3A2F2B', bun: o.bun, glasses: o.glasses, face: 'right', sad: o.sad, hold: 'none', thing: note });
    // the cart: wheels, a frame, a basket of wire
    s += PRO.shade(c[0], c[1], -13, 14, -9, 9, 0, .22);
    var W = [[-9, 6], [9, 6], [-9, -7.6], [9, -7.6]].map(function (q) { return Q(c[0], c[1], q[0], q[1], 2.6); });
    s += tyre(W[0][0], W[0][1], 2.6) + tyre(W[1][0], W[1][1], 2.6) + PRO.box(c[0], c[1], -11, 11, -7, 7, 4, 6, { t: '#DDE3EC', l: '#A9B4C8', r: '#8E9BB4' }, { R: 2, f: .6 });
    s += pipe(seg(Q(c[0], c[1], -12, 6, 22), Q(c[0], c[1], -17, 6, 31)) + ' ' + seg(Q(c[0], c[1], -12, -6, 22), Q(c[0], c[1], -17, -6, 31)), '#A9B4C8', 1.5) + pipe(seg(Q(c[0], c[1], -17, 7, 31), Q(c[0], c[1], -17, -7, 31)), '#D9857A', 2.4);
    s += prism(c[0], c[1] - 24, 13, 9, 16, { top: '#F1F4F8', side: '#D3DAE5' }, { shadow: false, R: 3 }) + PRO.well(c[0], c[1], -11.4, 11.4, -7.4, 7.4, 24, 8, 2, '#A9B4C8', '#8E9BB4');
    s += '<g transform="' + onLeft(c[0], c[1] - 24, 9) + '"><path d="M-10.6,5 h20.6 M-10.6,9 h20.6 M-10.6,13 h20.6 M-7,2.6 v12 M-2.4,2.6 v12 M2.2,2.6 v12 M6.8,2.6 v12" stroke="#A3AEC1" stroke-width="0.8" stroke-linecap="round"/></g>';
    if (o.milk) { var m = Q(c[0], c[1] - 24, 0, 0); s += prism(m[0], m[1] - 14, 6, 5, 16, { top: '#fff', side: '#C9DDF1' }, { shadow: false, R: 1.8 }) + '<g transform="' + onLeft(m[0], m[1] - 14, 5) + '"><path d="M-4.4,7 h8" stroke="#7E9CC6" stroke-width="3" stroke-linecap="round"/></g>'; }
    s += tyre(W[2][0], W[2][1], 2.8) + tyre(W[3][0], W[3][1], 2.8);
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
    s += prism(x, y, 29, 7, 62, { top: '#F5DDB0', side: '#DBB377' }, { R: 3.4 });
    g = '<rect x="-25" y="4" width="50" height="13" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>' + txt(0, 15, o.closed ? 'closed' : 'open', 12, { weight: 800, max: 46 });
    g += o.closed ? '<rect rx="2.4" x="-17" y="21" width="34" height="40" fill="#DDEBF7" stroke="#7D8CA8" stroke-width=".9"/><path d="M-13,34 l6,-8 M-12,41 l9,-12 M5,34 l6,-8" stroke="#fff" stroke-width="2" stroke-linecap="round"/>' : hole(-17, 21, 34, 40, 6, '#DBB377', '#A9B9D3');
    if (o.closed) g += '<path d="M0,21.6 v39" stroke="#7D8CA8" stroke-width="1"/><circle cx="0" cy="41" r="8" fill="#D9685E" stroke="#8E4A44" stroke-width="0.8"/><path d="M-4.4,41 h8.8" stroke="#fff" stroke-width="2.8" stroke-linecap="round"/>';
    else g += '<rect rx="1.6" x="-17" y="21" width="7" height="40" fill="#E3F0FA" stroke="#7D8CA8" stroke-width="0.8"/><rect rx="1.6" x="10" y="21" width="7" height="40" fill="#E3F0FA" stroke="#7D8CA8" stroke-width="0.8"/><path d="M-11.6,38 v6 M11.6,38 v6" stroke="#8792A8" stroke-width="1.6" stroke-linecap="round"/>';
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
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 11, s = '', g, i, r, c, C = ['#AAC9E9', '#E38176', '#FAD579', '#96BE83', '#F2C0CC', '#B8A8D2'];
    if (o.highlight) s += ring(x, y + 48, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 48, { top: '#f4f1ec', side: '#D0D8E4' }, { R: 3.4 });
    g = inside(-23.6, 4, 46.8, 40, '#C3CCDA', [22.4]);
    for (r = 0; r < 2; r++) if (o.goods !== false) for (i = 0; i < 5; i++) { c = r === 0 ? (i < 3 ? '#FFFFFF' : C[i]) : C[(i + 2) % 6]; g += '<rect x="' + n(-21.6 + i * 8.8) + '" y="' + n(9.2 + r * 21.6) + '" width="7.2" height="13.2" rx="1.4" fill="' + c + '"' + LN(c, .7) + '/>' + (r === 0 && i < 3 ? '<rect x="' + n(-21.2 + i * 8.8) + '" y="15" width="6.4" height="3.6" fill="#8DA9CF"/>' : '<path d="M' + n(-19.6 + i * 8.8) + ',' + n(15 + r * 21.6) + ' h3.2" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'); }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.sign) { c = Q(x, y, 0, 0); s += pipe('M' + P(c) + ' v-14', '#A9B4C8', 1.8) + '<path d="M' + P([c[0] - 15, c[1] - 29]) + ' h21 q1.6,0 2.6,1 l6.4,6 q1,1 0,2 l-6.4,6 q-1,1 -2.6,1 h-21 q-2,0 -2,-2 v-12 q0,-2 2,-2 Z" fill="#FAD579" stroke="#A2946F" stroke-width="0.87" stroke-linejoin="round"/>'; }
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
    s += who(a, 'right', 'mid', '#3A2F2B');
    [[-10, 8], [10, 8], [-10, -9], [10, -9]].forEach(function (q) { var w = Q(c[0], c[1], q[0], q[1]); s += tyre(w[0], w[1] - 2, 2.8); });
    s += prism(c[0], c[1] - 8, 14, 9, 4, WOOD, { shadow: false, sw: 1.3 });
    if (o.load !== false) { s += prism(c[0], c[1] - 40, 11, 7, 32, { top: '#f4f1ec', side: '#D0D8E4' }, { shadow: false, R: 2.4 }) + '<g transform="' + onLeft(c[0], c[1] - 40, 7) + '">' + inside(-8.4, 4, 16.4, 24, '#C3CCDA') + '<rect rx="1.2" x="-7" y="6" width="6" height="9" fill="#fff"/><rect rx="1.2" x="1" y="6" width="6" height="9" fill="#FAD579"/><rect rx="1.2" x="-7" y="18" width="6" height="9" fill="#E38176"/><rect rx="1.2" x="1" y="18" width="6" height="9" fill="#96BE83"/><path d="M-8.4,16 h16.4" stroke="#EEF1F6" stroke-width="1.8"/></g>'; }
    s += who(b, 'left', 'deep', '#2B2523');
    return wrapG('ido-shelfcrew', s, o);
  }
  G.shelfCrew = function (x, y) { return { x: x, y: y, a: 48, t: 40, hu: 34, hv: 13 }; };
  // end ShelfCrew

  // begin CircusTent
  // CircusTent: a round tent with a flag, and a ring in front of its open door. In this course: the heap, and the program that works in it.
  // o: dark (true: the show stops, the door is closed), boxes (0 to 4: old boxes that stay next to the ring), size (1 default; 1.12: a larger tent), highlight, enter, dim.
  // (x, y) is the top of the wall; floor at y + 26. Outline G.circusTent(x, y).
  function CircusTent(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 26, k = (o.size || 1) * .92, s = '', g = '', R = 42, T = R / 2, i, a, b, C = ['#E38176', '#FFFFFF'];
    if (o.highlight) s += ring(x, F, 38, 38);
    g += gs(x, F + 1, R + 2, T + 2) + tent(x, F, R, 25, 68, true);
    g += '<path d="M' + P([x - 13.4, F + T - .6]) + ' V' + n(F + T - 19) + ' Q' + P([x - 12, F + T - 28]) + ' ' + P([x, F + T - 28.6]) + ' Q' + P([x + 12, F + T - 28]) + ' ' + P([x + 13.4, F + T - 19]) + ' V' + n(F + T - .6) + ' Q' + P([x, F + T + 1.4]) + ' ' + P([x - 13.4, F + T - .6]) + ' Z" fill="' + (o.dark ? '#8E9BB8' : '#FCE6AE') + '" stroke="#B0776F" stroke-width="0.9" stroke-linejoin="round"/>';
    if (o.dark) g += '<path d="M' + P([x, F + T]) + ' v-27 M' + P([x - 7, F + T - 1]) + ' q-1,-14 4,-24 M' + P([x + 7, F + T - 1]) + ' q1,-14 -4,-24" fill="none" stroke="#6E7C98" stroke-width="1" stroke-linecap="round"/>'; else g += '<path d="M' + P([x - 13, F + T - 19]) + ' Q' + P([x - 9, F + T - 8]) + ' ' + P([x - 13, F + T - 1]) + ' Z M' + P([x + 13, F + T - 19]) + ' Q' + P([x + 9, F + T - 8]) + ' ' + P([x + 13, F + T - 1]) + ' Z" fill="#E8A198"/>' + vol('M' + P([x - 6, F + T - .6]) + ' L' + P([x - 4, F + T - 6]) + ' H' + n(x + 4) + ' L' + P([x + 6, F + T - .6]) + ' Q' + P([x, F + T + 1]) + ' ' + P([x - 6, F + T - .6]) + ' Z', '#8DA9CF', .8) + el(x, F + T - 11.4, 5, 5, '#E8A877', .8) + '<path d="M' + P([x - 4.6, F + T - 13]) + ' q4.6,3 9.2,0" fill="none" stroke="#fff" stroke-width="1.3"/>';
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
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', i, m = o.lines == null ? 4 : o.lines, b = o.books || 0, c, B = ['#93B6DC', '#E8A877', '#96BE83'];
    if (o.highlight) s += ring(x, F, 30, 24);
    s += prism(x, F - 5, 15, 12, 5, WOOD, {}) + pipe('M' + P([x, F - 6]) + ' v-29', '#C9A478', 4.4);
    // the cover, the block of the pages, two pages with a soft bend
    var bk = function (w, a, b, e) { return 'M' + P([x - w, y + a]) + ' Q' + P([x - w / 2, y + a - 8]) + ' ' + P([x, y + a + 1]) + ' Q' + P([x + w / 2, y + a - 8]) + ' ' + P([x + w, y + a]) + ' q2,0 2,2 V' + n(y + b - 2) + ' q0,2 -2,1.4 Q' + P([x + w / 2, y + b - 8]) + ' ' + P([x, y + b + (e || 0)]) + ' Q' + P([x - w / 2, y + b - 8]) + ' ' + P([x - w, y + b - .6]) + ' q-2,.6 -2,-1.4 V' + n(y + a + 2) + ' q0,-2 2,-2 Z'; };
    s += vol(bk(37, -30, 10, 1), '#C08E5E', .9) + '<path d="' + bk(34.4, -32, 6.4) + '" fill="#DDE3EC" stroke="#8F9CB4" stroke-width=".8"/><path d="' + bk(34.4, -34, 4) + '" fill="#fff" stroke="#8F9CB4" stroke-width=".8"/>';
    var gp = veil([[0, '#8F9CB4', 0], [.5, '#8F9CB4', .42], [1, '#8F9CB4', 0]]); s += '<defs>' + gp.d + '</defs><path d="M' + P([x - 7, y - 36]) + ' L' + P([x, y - 32]) + ' L' + P([x + 7, y - 36]) + ' V' + n(y - 1) + ' L' + P([x, y + 3.4]) + ' L' + P([x - 7, y - 1]) + ' Z" fill="url(#' + gp.id + ')"/>';
    for (i = 0; i < m; i++) { c = [x - 30 + (i > 3 ? 35 : 0), y - 27 + (i % 4) * 7.4]; s += '<path d="M' + P(c) + ' q12,-5 25,0" fill="none" stroke="' + (o.red === i + 1 ? '#D56157' : '#A3AEC1') + '" stroke-width="' + (o.red === i + 1 ? 4 : 2.6) + '" stroke-linecap="round"/>'; }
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
    s += prism(x, y, hu, hv, 5, { top: '#AED297', side: '#8DB37A' }, { R: 6 });
    function fence(a, b) { var d = '', k; for (k = 0; k <= 5; k++) d += 'M' + P([a[0] + (b[0] - a[0]) * k / 5, a[1] + (b[1] - a[1]) * k / 5]) + ' v-10 '; return pipe(d, '#E3CBA2', 1.5) + pipe(seg([a[0], a[1] - 4], [b[0], b[1] - 4]) + ' ' + seg([a[0], a[1] - 8], [b[0], b[1] - 8]), '#EAD6B2', 1.2); }
    var A = Q(x, y, -hu, -hv), B = Q(x, y, -hu, hv), C = Q(x, y, hu, hv), E = Q(x, y, hu, -hv);
    s += fence(A, B) + fence(B, C);
    u = [0, 22, 34, 48, 62][t]; var w = -hu + 3 + u / 2; q = Q(x, y, w, 0);
    if (u) s += '<path d="' + PRO.poly([Q(q[0], q[1], -u / 2, -hv + 3), Q(q[0], q[1], -u / 2, hv - 3), Q(q[0], q[1], u / 2, hv - 3), Q(q[0], q[1], u / 2, -hv + 3)], 4) + '" fill="#F6D3CD" stroke="#C98A80" stroke-width="0.9" stroke-dasharray="4 3"/>';
    var z = 12 + t * 3.4; s += gs(q[0], q[1] + 2, z + 1, z / 2) + tent(q[0], q[1] + 2, z, z * .5, z * 1.6);
    for (i = 0; i < m; i++) { var ou = o.over && i === m - 1; c = ou ? Q(x, y, hu + 5, -8) : Q(x, y, hu - 9, 18 - i * 17); s += prism(c[0], c[1] - 11, 7, 6, 10, { top: '#FAD579', side: '#668EBF' }, { shadow: false, sw: 1.2 }); }
    s += fence(C, E) + fence(A, E);
    if (o.guard) { c = Q(x, y, hu + 2, -hv - 4); s += '<g transform="translate(' + P(c) + ') scale(.62) translate(' + P([-c[0], -c[1]]) + ')">' + D.Person({ x: c[0], y: c[1] - 36, shirt: 'blue', skin: 'mid', hair: '#21304E', face: 'left', hold: 'none' }) + '</g>'; }
    if (o.closed) { c = Q(x, y, 0, -hv); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 8) + '" r="11" fill="#D9685E" stroke="#8E4A44" stroke-width="0.9"/><path d="M' + P([c[0] - 6.4, c[1] - 8]) + ' h12.8" stroke="#fff" stroke-width="3.6" stroke-linecap="round"/>'; }
    return wrapG('ido-tentfield', s, o);
  }
  G.tentField = function (x, y) { return { x: x, y: y + 4, a: 50, t: 10, hu: 42, hv: 28 }; };
  // end TentField

  // begin LostShelf
  // LostShelf: a high shelf with lost things (umbrellas, bags, hats). In this course: the heap with its objects.
  // o: fill (0 to 12 things), bear (true: a toy bear sits in the middle), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 58. Outline G.lostShelf(x, y).
  function LostShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 12, s = '', g, i, m = o.fill == null ? 6 : o.fill, O = [5, 8, 2, 11, 0, 7, 9, 3, 6, 1, 10, 4], C = ['#E38176', '#93B6DC', '#96BE83', '#B8A8D2', '#E8A877'], cx, cy, c;
    if (o.highlight) s += ring(x, y + 58, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 58, WOOD, { R: 3.6 });
    g = inside(-29.4, 3.6, 58.4, 51, '#CDB08A', [20.4, 37.4]);
    for (i = 0; i < 12; i++) {
      var at = O.indexOf(i) < m; cx = -22.5 + (i % 4) * 15; cy = 20 + Math.floor(i / 4) * 17; c = C[(i * 2 + 1) % 5];
      if (o.bear && i === 5) continue; if (!at) continue;
      if (i % 3 === 0) g += '<path d="M' + cx + ',' + (cy - 11) + ' v-3.4 q0,-1.6 1.8,-1.4" fill="none" stroke="#E3CDAE" stroke-width="1.4" stroke-linecap="round"/><path d="M' + (cx - 3.6) + ',' + (cy - 12) + ' q3.6,-1.6 7.2,0 q-.4,7 -3,12 h-1.2 q-2.6,-5 -3,-12 Z" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width="0.7" stroke-linejoin="round"/><path d="M' + cx + ',' + (cy - 11.6) + ' v8" stroke="#fff" stroke-opacity=".5" stroke-width=".9"/>';
      else if (i % 3 === 1) g += '<path d="M' + (cx - 3) + ',' + (cy - 8) + ' q3,-6 6,0" fill="none" stroke="' + mix(c, '#FFFFFF', .3) + '" stroke-width="1.3"/><rect x="' + (cx - 6) + '" y="' + (cy - 8) + '" width="12" height="8" rx="1.4" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width="0.62"/>';
      else g += '<ellipse cx="' + cx + '" cy="' + (cy - 1.5) + '" rx="6.6" ry="2" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width="0.62"/><rect x="' + (cx - 3.6) + '" y="' + (cy - 8.4) + '" width="7.2" height="6.6" rx="2" fill="' + c + '" stroke="' + PRO.tone(c) + '" stroke-width="0.62"/>';
    }
    if (o.bear) g += '<g transform="translate(-7.5,37)"><circle cx="-3.6" cy="-12.6" r="2" fill="#C28C59" stroke="#836A5A" stroke-width="0.62"/><circle cx="3.6" cy="-12.6" r="2" fill="#C28C59" stroke="#836A5A" stroke-width="0.62"/><ellipse cx="0" cy="-3.4" rx="5" ry="4" fill="#C28C59" stroke="#836A5A" stroke-width="0.62"/><circle cx="0" cy="-9.4" r="4.4" fill="#D6A473" stroke="#8E7769" stroke-width="0.62"/><circle cx="-1.5" cy="-10" r=".7" fill="#4A3F4C"/><circle cx="1.5" cy="-10" r=".7" fill="#4A3F4C"/></g>';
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
    s += prism(x, y, hu, 3.4, 52, WOOD, { shadow: false, R: 2.8 });
    g = '<rect x="-18" y="4" width="36" height="45" rx="2" fill="#fff" stroke="#8F9CB4" stroke-width="0.74"' + NS + '/>';
    for (i = 0; i < m; i++) g += (o.hot === i + 1 ? '<rect rx="1.08" x="-16" y="' + (6 + i * 6) + '" width="32" height="5.4" fill="#FAD579"/>' : '') + '<path d="M-14,' + (9 + i * 6) + ' h' + [26, 21, 25, 18, 24, 20, 26][i] + '" stroke="#A3AEC1" stroke-width="1.9" stroke-linecap="round"/>';
    if (o.limit) g += '<path d="M-18,30.2 h36" stroke="#D56157" stroke-width="2.8"' + NS + '/>';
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
    s += prism(x, y, hu, hv, 46, { top: '#dfe7f2', side: '#9db0c9' }, { R: 3.4 });
    for (i = 0; i < 6; i++) { a = -27 + (i % 3) * 18.4; b = 4 + Math.floor(i / 3) * 20; g += '<rect x="' + n(a) + '" y="' + b + '" width="17" height="18.4" rx="2" fill="' + (i < m ? '#E38176' : '#cfe8d2') + '" stroke="' + PRO.tone((i < m ? '#E38176' : '#cfe8d2')) + '" stroke-width="0.74"' + NS + '/>' + (i < m ? '<circle cx="' + n(a + 12.6) + '" cy="' + (b + 9) + '" r="2" fill="#F6E3E0" stroke="#8E4A44" stroke-width=".7"/><path d="M' + n(a + 12.6) + ',' + (b + 11.4) + ' v3" stroke="#8E4A44" stroke-width="1.2" stroke-linecap="round"/><path d="M' + n(a + 3.4) + ',' + (b + 4) + ' h5 M' + n(a + 3.4) + ',' + (b + 6.6) + ' h5" stroke="#B9645B" stroke-width=".9" stroke-linecap="round"/>' : '<path d="M' + n(a + 4) + ',' + (b + 10) + ' l3.4,3.6 l6,-7" fill="none" stroke="#477952" stroke-width="1.76"/>'); }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.one) { var c = Q(x, y, 0, 0); s += pipe('M' + P(c) + ' v-3', '#A9B4C8', 1.6) + '<rect x="' + n(c[0] - 14) + '" y="' + n(c[1] - 21) + '" width="28" height="19" rx="3" fill="#FAD579" stroke="#A2946F" stroke-width="0.93"/><circle cx="' + n(c[0] - 6) + '" cy="' + n(c[1] - 11.5) + '" r="3.6" fill="none" stroke="#8A6A2E" stroke-width="1.5" stroke-linecap="round"/><path d="M' + P([c[0] - 2.4, c[1] - 11.5]) + ' h11 v4 m-4,-4 v3" fill="none" stroke="#8A6A2E" stroke-width="1.5" stroke-linecap="round"/>'; }
    return wrapG('ido-lockerwall', s, o);
  }
  G.lockerWall = function (x, y) { return { x: x, y: y, a: 42, t: 46, hu: 30, hv: 11 }; };
  // end LockerWall

  // begin BearChild
  // BearChild: a child who lost a toy bear. In this course: a request that needs one object.
  // o: bear (true: she holds it), sad, shirt, skin, hair, highlight, enter, dim. (x, y) is the chest; floor at y + 40. Outline G.bearChild(x, y).
  function BearChild(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, s = '', b = null, C = '#C99B6C', D2 = '#DDB48A';
    if (o.highlight) s += ring(x, F, 22, 22);
    // the toy bear is in the arm; a toy keeps its face
    if (o.bear) b = '<g transform="translate(19 -53)">' + el(-6, 11, 4, 3.4, C, .9) + el(6, 11, 4, 3.4, C, .9) + el(0, 4, 8.6, 9, C, .9) + el(0, 5, 5, 6, '#EBCFAE', 0) + el(-6.4, -15, 3.6, 3.6, C, .9) + el(6.4, -15, 3.6, 3.6, C, .9) + el(0, -9, 8.4, 7.8, D2, .9) + el(.6, -6.4, 3.8, 2.9, '#F4E3CB', 0) + '<circle cx="-3" cy="-10" r="1.1" fill="#4A3F4C"/><circle cx="3.6" cy="-10" r="1.1" fill="#4A3F4C"/><path d="M-.8,-7.8 h2.8 q-.3,1.6 -1.4,1.8 q-1.1,-.2 -1.4,-1.8 Z" fill="#8A5648"/><path d="M-5,0 q5,3 10,0" fill="none" stroke="#D9857A" stroke-width="2.4" stroke-linecap="round"/></g>';
    s += mini(x, F, 1.1, { child: true, shirt: o.shirt || 'yellow', wears: 'dress', skin: o.skin || 'light', hair: o.hair || '#C1834D', bun: true, face: 'right', mood: o.sad ? 'sad' : '', thing: b });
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
    { name: 'FrontDoor', geo: 'frontDoor', what: 'the front door of a house or a home, with a mat, as high as a person needs: the place where a slow answer comes in (open, parcel)' },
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
    { name: 'ShopDoor', geo: 'shopDoor', what: 'the door of a shop or a store, as high as a person needs: the pause of a collection (closed)' },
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
