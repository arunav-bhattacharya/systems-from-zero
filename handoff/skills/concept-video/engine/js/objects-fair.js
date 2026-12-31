/* iso-objects cf8ea6a2e974: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A fair and a climbing gym, in the style of pro.js. PRO.K:
   SwingRide {}             a chain ride: a round floor, a pole, a round roof and eight seats on chains
   HeightBar {h}            a post with a bar: only a child who is taller than the bar goes in; h: its height (56)
   FairGround {}            a piece of grass with a path and a fence with an opening
   ClimbingGym {}           a climbing gym: a wall with holds, a rope, a mat, a poster with a knot
   RopeKnot {simple, c, s}  a rope with a figure-eight knot; simple: 1 = a simple loop; c: the colour of the rope
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, cyl = P.cyl, onU = P.onU, r = P.r, n = P.n, ln = P.stroke, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  // a chain ride: a round floor, a pole, a round roof and eight seats on chains
  K.SwingRide = function (x, y) {
    var s = P.shadow(x, y, -34, 34, -34, 34) + cyl(x, y, 0, 0, 34, 0, 5, { t: '#EFE9DE', l: '#D8CDBB', r: '#BFB29C' }), i, a, b, far = [], near = [], R = 34 * 1.414, A = Q(x, y, 0, 0, 100), B = Q(x, y, 0, 0, 130);
    var seat = function (j) { var e = j / 8 * 6.2832 + .3, p = Q(x, y, Math.cos(e) * 26, Math.sin(e) * 26, 96), q = Q(x, y, Math.cos(e) * 42, Math.sin(e) * 42, 44); return ln('M' + pt(p) + ' L' + n(q[0] - 3) + ',' + n(q[1] - 6) + ' M' + pt(p) + ' L' + n(q[0] + 3) + ',' + n(q[1] - 6), '#8792A8', .9) + '<path d="M' + n(q[0] - 5.4) + ',' + n(q[1] - 7) + ' h10.8 q1.4,0 1.4,1.6 v9 q0,3 -3,3 h-7.6 q-3,0 -3,-3 v-9 q0,-1.6 1.4,-1.6 Z" fill="' + ['#C48C7D', '#8DA3C4', '#93AB90', '#A394B8'][j % 4] + '" stroke="#5B6478" stroke-opacity=".6" stroke-width=".8"/>'; };
    for (i = 0; i < 8; i++) { a = i / 8 * 6.2832 + .3; (Math.sin(a) - Math.cos(a) > 0 ? far : near).push(i); }
    s += far.map(seat).join('') + cyl(x, y, 0, 0, 5, 5, 104, { t: '#F4F1EA', l: '#E3DACB', r: '#C9BDA9' }) + cyl(x, y, 0, 0, 10, 5, 14, { t: '#A9BDDA', l: '#8DA3C4', r: '#6E86AB' }) + near.map(seat).join('');
    s += '<path d="M' + n(A[0] - R) + ',' + n(A[1]) + ' v5 A' + n(R) + ',' + n(R / 2) + ' 0 0 0 ' + n(A[0] + R) + ',' + n(A[1] + 5) + ' v-5 Z" fill="#6E86AB" stroke="#4F668C" stroke-width=".9" stroke-linejoin="round"/>';
    for (i = 0; i < 12; i++) { a = i / 12 * 6.2832; b = (i + 1) / 12 * 6.2832; if (Math.sin((a + b) / 2) > -.2) s += '<path d="M' + pt(B) + ' L' + n(A[0] + Math.cos(a) * R) + ',' + n(A[1] + Math.sin(a) * R / 2) + ' A' + n(R) + ',' + n(R / 2) + ' 0 0 1 ' + n(A[0] + Math.cos(b) * R) + ',' + n(A[1] + Math.sin(b) * R / 2) + ' Z" fill="' + (i % 2 ? '#8DA3C4' : '#EEF1F6') + '"/>'; }
    return s + '<path d="M' + pt(B) + ' L' + n(A[0] - R) + ',' + n(A[1]) + ' A' + n(R) + ',' + n(R / 2) + ' 0 0 0 ' + n(A[0] + R) + ',' + n(A[1]) + ' Z" fill="none" stroke="#4F668C" stroke-width=".9" stroke-linejoin="round"/><circle cx="' + n(B[0]) + '" cy="' + n(B[1] - 2) + '" r="3.4" fill="#C48C7D" stroke="#A06353" stroke-width=".7"/>';
  };
  // a post with a bar: only a child who is taller than the bar goes in; h: its height
  K.HeightBar = function (x, y, o) {
    var h = (o || {}).h || 56, s = P.shadow(x, y, -4, 4, -4, 4), a = Q(x, y, 0, 2, h), b = Q(x, y, 0, 34, h), i, m = function (f) { return n(a[0] + (b[0] - a[0]) * f) + ',' + n(a[1] + (b[1] - a[1]) * f); };
    s += box(x, y, -4, 4, -4, 4, 0, 4, { t: '#8792A8', l: '#7683A0', r: '#5A6884' }) + box(x, y, -2.4, 2.4, -2.4, 2.4, 4, 72, { t: '#FFFFFF', l: '#EEF1F6', r: '#CDD5E2' });
    for (i = 0; i < 6; i++) s += ln('M' + pt(Q(x, y, -1, -2.4, 14 + i * 9)) + ' L' + pt(Q(x, y, i % 2 ? .6 : 1.8, -2.4, 14 + i * 9)), '#5B7195', 1.1);
    s += ln('M' + m(0) + ' L' + m(1), '#A06353', 6.4) + ln('M' + m(0) + ' L' + m(1), '#fff', 4.8); for (i = 0; i < 4; i++) s += '<path d="M' + m(.06 + i * .25) + ' L' + m(.18 + i * .25) + '" stroke="#C07F6E" stroke-width="4.8"/>';
    return s;
  };
  // a piece of grass with a path and a fence with an opening
  K.FairGround = function (x, y) {
    var U = 104, V = 62, b = P.base(U, V), s = P.shadow(x, y + b, -U, U, -V, V) + box(x, y, -U, U, -V, V, -b, 0, { t: '#D5E0CF', l: '#C9BDA9', r: '#AFA28C' }, { R: 14 });
    var fence = function (v0, v1) { var g = '', v; [10, 21].forEach(function (z) { g += ln('M' + pt(Q(x, y, -14, v1, z)) + ' L' + pt(Q(x, y, -14, v0, z)), '#A98F6C', 3.4) + ln('M' + pt(Q(x, y, -14, v1, z)) + ' L' + pt(Q(x, y, -14, v0, z)), '#D3BC9A', 2); }); for (v = v1; v >= v0; v -= 9) g += box(x, y, -15.2, -12.8, v - 1.2, v + 1.2, 0, 27, { t: '#EAD9C0', l: '#D3BC9A', r: '#B59A78' }, { R: .8, f: 0 }); return g; };
    return s + P.plate(x, y, -U + 3, 20, -14, 16, .2, '#EFE7D8', { R: 5 }) + fence(20, 56) + fence(-56, -20);
  };
  // the way of the rope: a figure-eight knot, or a simple loop. 100 wide
  function knot(simple, c) {
    var d = simple ? 'M-46,34 C-10,30 34,18 30,-12 C26,-40 -26,-40 -30,-12 C-33,14 10,30 46,34' : 'M-50,40 C-20,38 26,30 26,8 C26,-12 -24,-6 -24,-28 C-24,-52 24,-52 24,-28 C24,-6 -26,-12 -26,8 C-26,30 20,38 50,40', e = P.mix(c, '#3A1A12', .5);
    var over = function (a, b, w0) { return '<path d="' + a + '" stroke="' + e + '" stroke-width="15"/><path d="' + b + '" stroke="' + c + '" stroke-width="' + (w0 || 11.5) + '"/>'; };
    return ln(d, e, 15) + ln(d, c, 11.5) + '<path d="' + d + '" fill="none" stroke="' + P.mix(c, '#FFFFFF', .42) + '" stroke-width="2" stroke-dasharray="2.4 5.6" stroke-linecap="round"/>' + (simple ? over('M-10,31 L10,24', 'M-13,32 L13,23') : over('M-12,-15 L12,-5', 'M-15,-16 L15,-4') + over('M-12,30 L10,24', 'M-15,31 L13,23'));
  }
  // a rope with a figure-eight knot; simple: 1 = a simple loop; c: the colour of the rope; s: its size
  K.RopeKnot = function (x, y, o) { o = o || {}; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')"><ellipse cx="0" cy="46" rx="52" ry="7" fill="#1B2B4D" fill-opacity=".14"/>' + knot(o.simple, o.c || '#C48C7D') + '</g>'; };
  // a climbing gym: a wall with holds, a rope, a mat, a poster with a knot
  K.ClimbingGym = function (x, y) {
    var H = 104, C = ['#C48C7D', '#7FB3AC', '#A9B27E', '#8DA3C4', '#A595BE'], w = P.hang(-42, 26, 34, 48, 2) + r(-42, 26, 34, 48, '#8A6F55', { rx: 1.6 }) + r(-39.4, 28.6, 28.8, 42.8, '#F6F3EE', { rx: 1 }) + '<g transform="translate(-25 50) scale(.24)">' + knot(0, '#C48C7D') + '</g>', s, i, a, b, d;
    s = P.room(x, y, 104, 60, H, T.sage, '', w, 0, { ground: 'tile' }) + box(x, y, -20, 92, 50, 58, 0, 98, { t: '#EFE7DA', l: '#E4D8C6', r: '#C9BBA5' }, { R: 2 }) + '<g transform="' + onU(x, y, 50, 98) + '">';
    for (i = 0; i < 30; i++) { a = -13 + i % 6 * 19.6 + Math.floor(i / 6) % 2 * 7; b = 12 + Math.floor(i / 6) * 17.6 + i * 7 % 5; if (a < 86) s += '<ellipse cx="' + n(a) + '" cy="' + n(b) + '" rx="' + n(3.4 + i % 3) + '" ry="' + n(2.8 + i % 2) + '" fill="' + C[i * 3 % 5] + '" stroke="#17233F" stroke-opacity=".25" stroke-width=".7"/>'; }
    a = Q(x, y, 40, 49, 98); b = Q(x, y, 40, 40, 6); d = 'M' + pt(a) + ' C' + n(a[0] - 4) + ',' + n(a[1] + 40) + ' ' + n(b[0] + 3) + ',' + n(b[1] - 40) + ' ' + pt(b);
    return s + '</g>' + box(x, y, -20, 92, 16, 48, 0, 5, { t: '#A9BBD6', l: '#8DA3C4', r: '#7088AE' }, { R: 2 }) + ln(d, '#8E4636', 2.6) + ln(d, '#C48C7D', 1.5);
  };
})();
