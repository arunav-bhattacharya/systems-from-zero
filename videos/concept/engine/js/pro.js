/* The refined drawing set: hairlines, three tones of a muted colour for each object, adult figures, soft ground shadows.
   Projection as in the iso-objects store: u goes right and down, v goes right and up, z goes up. (x, y) is the floor centre. */
(function () {
  'use strict';
  var n = function (v) { return Math.round(v * 100) / 100; }, LW = 1;
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var path = function (a) { return 'M' + a.map(function (p) { return n(p[0]) + ',' + n(p[1]); }).join(' L') + ' Z'; };
  var HL = '#3A4866';
  var T = {
    blue:  { t: '#D5DFEE', m: '#8DA3C4', d: '#6E86AB', g: '#C3D3E8' }, plum: { t: '#E2DAEA', m: '#A394B8', d: '#84749B', g: '#CFD3E8' },
    sage:  { t: '#DCE6DA', m: '#93AB90', d: '#748D72', g: '#C6DAD8' }, brick: { t: '#EBD3CB', m: '#C07F6E', d: '#A06353', g: '#E3C9C0' },
    teal:  { t: '#CCE0E0', m: '#5E9698', d: '#47787B', g: '#BBD6D6' }, olive: { t: '#DDE4CB', m: '#8E9F66', d: '#72824E', g: '#CDD7B4' },
    navy:  { t: '#C9D3E6', m: '#3A4F7E', d: '#2A3C64', g: '#B9C7DF' }
  };
  var W = { t: '#F6F8FB', l: '#E6EBF2', r: '#C7D0DE' }, OAK = { t: '#E9DDCD', l: '#D6C5AF', r: '#C0AD95' };
  // ---- the soft look: rounded plan corners, a soft top edge, light in place of outlines ----
  var ST = window.PRO_STYLE || { line: 0 }, GID = 0;
  function hex(c) { if (!/^#[0-9a-f]{3,6}$/i.test(c)) return null; c = c.slice(1); if (c.length === 3) c = c.replace(/./g, '$&$&'); return [0, 2, 4].map(function (i) { return parseInt(c.substr(i, 2), 16); }); }
  function mix(a, b, k) { var p = hex(a), q = hex(b); if (!p || !q) return a; return '#' + p.map(function (v, i) { return ('0' + Math.round(v + (q[i] - v) * k).toString(16)).slice(-2); }).join(''); }
  var PAGE = '#FBFAF7';
  function lab(c) { var q = hex(c); if (!q) return null; q = q.map(function (v) { v /= 255; return v > .04045 ? Math.pow((v + .055) / 1.055, 2.4) : v / 12.92; }); var f = function (t) { return t > .008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116; }, X = f((q[0] * .4124 + q[1] * .3576 + q[2] * .1805) / .9505), Y = f(q[0] * .2126 + q[1] * .7152 + q[2] * .0722), Z = f((q[0] * .0193 + q[1] * .1192 + q[2] * .9505) / 1.089); return [116 * Y - 16, 500 * (X - Y), 200 * (Y - Z)]; }
  // how far a colour is from the page (CIE76): below 5 it melts into the page, from 10 it is clear
  function far(c) { var a = lab(c), b = lab(PAGE); return a ? Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) : 99; }
  // the same colour, but at least d away from the page: pale colours get a cool grey
  function apart(c, d) { var i = 0; var q = hex(c), hue = q && Math.max.apply(0, q) - Math.min.apply(0, q) > 12, to = hue ? '#' + q.map(function (v) { var m = Math.max.apply(0, q); return ('0' + Math.max(0, Math.round(m * .62 - (m - v) * 2.4)).toString(16)).slice(-2); }).join('') : '#7A8DAE'; while (far(c) < d && i++ < 30) c = mix(c, to, .04); return c; }
  function lin(x0, x1, stops, y0, y1) { var id = 'g' + (++GID), v = y0 !== undefined; return { id: id, d: '<linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="' + n(x0) + '" y1="' + n(v ? y0 : 0) + '" x2="' + n(x1) + '" y2="' + n(v ? y1 : 0) + '">' + stops.map(function (q) { return '<stop offset="' + n(Math.max(0, Math.min(1, q[0]))) + '" stop-color="' + q[1] + '"/>'; }).join('') + '</linearGradient>' }; }
  // points of an arc in the plan (degrees; 0 is along u, 90 along v)
  function arc(cu, cv, R, a0, a1) { var m = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 11)), o = [], i, a; for (i = 0; i <= m; i++) { a = (a0 + (a1 - a0) * i / m) * Math.PI / 180; o.push([cu + R * Math.cos(a), cv + R * Math.sin(a)]); } return o; }
  function ringUV(u0, u1, v0, v1, R) { return arc(u0 + R, v0 + R, R, 180, 270).concat(arc(u1 - R, v0 + R, R, 270, 360), arc(u1 - R, v1 - R, R, 0, 90), arc(u0 + R, v1 - R, R, 90, 180)); }
  function frontUV(u0, u1, v0, v1, R) { return arc(u0 + R, v0 + R, R, 225, 270).concat(arc(u1 - R, v0 + R, R, 270, 360), arc(u1 - R, v1 - R, R, 0, 45)); }
  function at(x, y, uv, z) { return uv.map(function (p) { return Q(x, y, p[0], p[1], z); }); }
  function open(a) { return 'M' + a.map(function (p) { return n(p[0]) + ',' + n(p[1]); }).join(' L'); }
  function edge(c, k) { return ST.line ? ' stroke="' + HL + '" stroke-opacity="' + (.42 * (k || 1)) + '" stroke-width="' + n(LW * .9) + '" stroke-linejoin="round"' : (typeof c === 'number' ? ' stroke="#5A6A8A" stroke-opacity="' + n(Math.min(1, .8 * c)) + '"' : ' stroke="' + mix(c, '#2B3A5C', .42) + '" stroke-opacity="' + n(Math.min(1, (far(c) < 12 ? .95 : .66) * (k || 1))) + '"') + ' stroke-width="' + n(LW * .85) + '" stroke-linejoin="round"'; }
  // the line round the whole of a thing, drawn behind it: half of it stays in sight
  function rim(d, c) { return '<path d="' + d + '" fill="none" stroke="' + mix(apart(c, 20), '#2B3A5C', .45) + '" stroke-opacity=".9" stroke-width="' + n(LW * 1.7) + '" stroke-linejoin="round"/>'; }
  // a side that goes round: its colour depends only on the place on the screen from left to right
  function side(x, y, uv, z0, z1, stops) { var g = lin(stops[0][0], stops[stops.length - 1][0], stops.map(function (q, i, a) { return [(q[0] - a[0][0]) / ((a[a.length - 1][0] - a[0][0]) || 1), q[1]]; })); return '<defs>' + g.d + '</defs><path d="' + path(at(x, y, uv, z0).concat(at(x, y, uv, z1).reverse())) + '" fill="url(#' + g.id + ')"'; }
  function rad(u0, u1, v0, v1) { var m = Math.min(u1 - u0, v1 - v0); return Math.min(m * .5, m < 6 ? m * .42 : m < 16 ? m * .24 : Math.min(9, 2.2 + m * .11)); }
  // a face with softly rounded corners
  function face(a, f, o) {
    o = o || {}; var R = o.R === undefined ? 2.2 : o.R, m = a.length, d = '', i, p, q, w, l1, l2, k;
    for (i = 0; i < m; i++) { p = a[(i + m - 1) % m]; q = a[i]; w = a[(i + 1) % m]; l1 = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1; l2 = Math.hypot(w[0] - q[0], w[1] - q[1]) || 1; k = Math.min(R, l1 * .28, l2 * .28); d += (i ? 'L' : 'M') + n(q[0] + (p[0] - q[0]) * k / l1) + ',' + n(q[1] + (p[1] - q[1]) * k / l1) + ' Q' + n(q[0]) + ',' + n(q[1]) + ' ' + n(q[0] + (w[0] - q[0]) * k / l2) + ',' + n(q[1] + (w[1] - q[1]) * k / l2) + ' '; }
    return '<path d="' + d + 'Z" fill="' + f + '"' + (ST.line && o.s !== 0 ? edge(f) : (far(f) < 12 ? edge('#A3B0C6', 1) : ' stroke="' + f + '" stroke-width="' + n(LW * .7) + '" stroke-linejoin="round"')) + '/>';
  }
  function plate(x, y, u0, u1, v0, v1, z, f, o) { o = o || {}; var R = o.R === undefined ? rad(u0, u1, v0, v1) : o.R; return '<path d="' + path(at(x, y, ringUV(u0, u1, v0, v1, R), z)) + '" fill="' + f + '"' + (o.e ? edge(far(f) < 12 ? '#A3B0C6' : f, Math.max(.9, o.e)) : '') + '/>'; }
  // a block with round vertical edges and a soft top edge
  function box(x, y, u0, u1, v0, v1, z0, z1, c, o) {
    o = o || {}; var t; if (u1 < u0) { t = u0; u0 = u1; u1 = t; } if (v1 < v0) { t = v0; v0 = v1; v1 = t; } if (z1 < z0) { t = z0; z0 = z1; z1 = t; }
    c = { t: apart(c.t, 5), l: apart(c.l || c.m, 10), r: apart(c.r || c.d, 20) }; var l = c.l, r2 = c.r, R = Math.min(o.R === undefined ? rad(u0, u1, v0, v1) : o.R, (u1 - u0) / 2, (v1 - v0) / 2), h = z1 - z0, f = o.f === undefined ? Math.min(2.4, h * .3, R * .6) : o.f;
    var X = function (u, v) { return x + u + v; }, st = function (k) { var L = mix(l, c.t, k), D = mix(r2, c.t, k); return [[X(u0 + R * .29, v0 + R * .29), mix(L, r2, .28 * (1 - k))], [X(u0 + R, v0), L], [X(u1 - R, v0), L], [X(u1, v0 + R), D], [X(u1, v1 - R), D], [X(u1 - R * .29, v1 - R * .29), mix(D, '#2B3A5C', .06 * (1 - k))]]; };
    var ends = [X(u0 + R * .29, v0 + R * .29), X(u1 - R * .29, v1 - R * .29)], grad = function (k) { var a = st(k), w = ends[1] - ends[0] || 1; return lin(ends[0], ends[1], a.map(function (e) { return [(e[0] - ends[0]) / w, e[1]]; })); };
    var fr = frontUV(u0, u1, v0, v1, R), s = rim(path(at(x, y, fr, z0).concat(at(x, y, fr, z1 - f).reverse())) + ' ' + path(at(x, y, ringUV(u0, u1, v0, v1, R), z1 - f)) + ' ' + path(at(x, y, ringUV(u0 + f, u1 - f, v0 + f, v1 - f, Math.max(.1, R - f)), z1)), r2) + side(x, y, fr, z0, z1 - f, st(0)) + edge(r2) + '/>', N = f > 1.5 ? 8 : f > .5 ? 4 : 1, i, a, q, w, w0 = z1 - f, g;
    // the soft top edge: thin slabs, each a little smaller and a little lighter
    for (i = 1; i <= N; i++) {
      a = i / N * Math.PI / 2; q = f * (1 - Math.cos(a)); w = z1 - f + f * Math.sin(a); var Rq = Math.max(.1, R - q), top = path(at(x, y, ringUV(u0 + q, u1 - q, v0 + q, v1 - q, Rq), w));
      if (N === 1) { s += '<path d="' + top + '" fill="' + c.t + '"/>'; break; }
      g = grad(Math.pow(i / N, .8)); s += '<defs>' + g.d + '</defs><path d="' + path(at(x, y, frontUV(u0 + q, u1 - q, v0 + q, v1 - q, Rq), w0 - .25).concat(at(x, y, frontUV(u0 + q, u1 - q, v0 + q, v1 - q, Rq), w).reverse())) + ' ' + top + '" fill="' + (i === N ? c.t : 'url(#' + g.id + ')') + '"' + (i === 1 ? edge(r2, .9) : '') + '/>'; w0 = w;
    }
    if (N > 1) s += '<path d="' + open(at(x, y, frontUV(u0 + f * .3, u1 - f * .3, v0 + f * .3, v1 - f * .3, Math.max(.1, R - f * .3)), z1 - f * .28)) + '" fill="none" stroke="#fff" stroke-opacity=".42" stroke-width="' + n(LW * .8) + '" stroke-linecap="round"/>';
    return s;
  }
  // corners of a profile made round; pts: [a, b, radius]
  function soften(pts, R) { var o = [], m = pts.length; pts.forEach(function (q, i) { var p = pts[(i + m - 1) % m], w = pts[(i + 1) % m], l1 = Math.hypot(p[0] - q[0], p[1] - q[1]), l2 = Math.hypot(w[0] - q[0], w[1] - q[1]), k = Math.min(q[2] === undefined ? R : q[2], l1 * .48, l2 * .48), a = [q[0] + (p[0] - q[0]) * k / l1, q[1] + (p[1] - q[1]) * k / l1], b = [q[0] + (w[0] - q[0]) * k / l2, q[1] + (w[1] - q[1]) * k / l2], j; if (k < .05) { o.push([q[0], q[1]]); return; } for (j = 0; j <= 6; j++) { var e = j / 6; o.push([(1 - e) * (1 - e) * a[0] + 2 * e * (1 - e) * q[0] + e * e * b[0], (1 - e) * (1 - e) * a[1] + 2 * e * (1 - e) * q[1] + e * e * b[1]]); } }); return o; }
  // ---- details: light, depth and small parts ----
  function rg(cx, cy, r, stops) { var id = 'r' + (++GID); return { id: id, d: '<radialGradient id="' + id + '" gradientUnits="userSpaceOnUse" cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r) + '">' + stops.map(function (q) { return '<stop offset="' + q[0] + '" stop-color="' + q[1] + '"' + (q[2] === undefined ? '' : ' stop-opacity="' + q[2] + '"') + '/>'; }).join('') + '</radialGradient>' }; }
  function stroke(d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + n(w) + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' stroke-opacity="' + o + '"' : '') + '/>'; }
  function seg(x, y, list) { return list.map(function (e) { var a = Q(x, y, e[0], e[1], e[2]), b = Q(x, y, e[3], e[4], e[5]); return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]); }).join(' '); }
  // the soft shadow of a thing that hangs on a wall
  function hang(x, y, w, h, k) { return '<rect x="' + n(x + 1.4) + '" y="' + n(y + 2.6) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (k || 2.4) + '" fill="#1B2B4D" fill-opacity=".17" filter="url(#hang)"/>'; }
  // a round body: bin, mug, planter, lamp
  function cyl(x, y, u, v, r1, z0, z1, c, o) {
    o = o || {}; var r0 = o.r0 || r1, a = Q(x, y, u, v, z0), b = Q(x, y, u, v, z1), X0 = r0 * 1.414, X1 = r1 * 1.414, g = lin(a[0] - X1, a[0] + X1, [[0, mix(c.l, c.r, .25)], [.28, mix(c.l, '#FFFFFF', .25)], [.55, c.l], [1, c.r]]);
    var s = '<defs>' + g.d + '</defs><path d="M' + n(b[0] - X1) + ',' + n(b[1]) + ' L' + n(a[0] - X0) + ',' + n(a[1]) + ' A' + n(X0) + ',' + n(X0 / 2) + ' 0 0 0 ' + n(a[0] + X0) + ',' + n(a[1]) + ' L' + n(b[0] + X1) + ',' + n(b[1]) + ' Z" fill="url(#' + g.id + ')"' + edge(c.r, 1.2) + '/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1]) + '" rx="' + n(X1) + '" ry="' + n(X1 / 2) + '" fill="' + c.t + '"' + edge(c.r, .9) + '/>';
    return o.in ? s + '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] + .3) + '" rx="' + n(X1 * .8) + '" ry="' + n(X1 * .4) + '" fill="' + o.in + '"/>' : s;
  }
  // a small round bush
  function bush(x, y, k, c) { c = c || ['#B4CCAE', '#86A583', '#6B8C69']; return [[-4.6, -4.4, 5.2], [4.4, -4, 5], [0, -7.6, 6.4]].map(function (b) { var g = rg(x + (b[0] - 1.8) * k, y + (b[1] - 2.6) * k, b[2] * 1.6 * k, [[0, c[0]], [.55, c[1]], [1, c[2]]]); return '<defs>' + g.d + '</defs><circle cx="' + n(x + b[0] * k) + '" cy="' + n(y + b[1] * k) + '" r="' + n(b[2] * k) + '" fill="url(#' + g.id + ')"/>'; }).join(''); }
  function planter(x, y, u, v, k, z) { var p = Q(x, y, u, v, (z || 0) + 7 * k); return cyl(x, y, u, v, 4.2 * k, z || 0, (z || 0) + 7 * k, { t: '#F2EEE6', l: '#E9E2D6', r: '#BFB4A2' }, { r0: 3.4 * k, in: '#7D6B58' }) + bush(p[0], p[1] + 1, .92 * k); }
  // a flat roof that lies lower than its edge
  function well(x, y, u0, u1, v0, v1, z, dz, R, wall, floor) { var id = 'w' + (++GID), a = path(at(x, y, ringUV(u0, u1, v0, v1, R), z)), g = lin(x + u0 + v0, x + u1 + v1, [[0, mix(floor, '#6C7C96', .16)], [.5, floor], [1, mix(floor, '#FFFFFF', .4)]]); return '<defs><clipPath id="' + id + '"><path d="' + a + '"/></clipPath>' + g.d + '</defs><path d="' + a + '" fill="' + wall + '"/><g clip-path="url(#' + id + ')"><path d="' + path(at(x, y, ringUV(u0, u1, v0, v1, R), z - dz)) + '" fill="url(#' + g.id + ')"/><path d="' + a + '" fill="none" stroke="#1B2B4D" stroke-opacity=".10" stroke-width="3"/></g>'; }
  // a machine on a roof, with a round fan
  function vent(x, y, u, v, z, w, d, h) { var c = Q(x, y, u + w / 2, v + d / 2, z + h), k = Math.min(w, d) * .36; return shade(x, y, u - 1, u + w + 2, v - 2, v + d + 1, z) + box(x, y, u, u + w, v, v + d, z, z + h, { t: '#FBFAF8', l: '#E9E7E2', r: '#CFCBC3' }, { R: 2, f: .9 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + n(k * 1.414) + '" ry="' + n(k * .707) + '" fill="#C6CCD6"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + n(k * .92) + '" ry="' + n(k * .46) + '" fill="#8F9AAF"/><g transform="' + onU(x, y, v, z + h) + '">' + stroke('M' + n(u + 2) + ',' + n(h * .42) + ' H' + n(u + w - 2) + ' M' + n(u + 2) + ',' + n(h * .68) + ' H' + n(u + w - 2), '#A9B0BC', .6, .8) + '</g>'; }
  function shade(x, y, u0, u1, v0, v1, z, k) { return '<path d="' + path(at(x, y, ringUV(u0, u1, v0, v1, Math.min(8, Math.min(u1 - u0, v1 - v0) * .3)), z || 0)) + '" transform="translate(1.5 2)" fill="#1B2B4D" fill-opacity="' + (k || .17) + '" filter="url(#soft2)"/>'; }
  // small dark bands at the foot of a wall: it stands on the ground
  function foot(x, y, u0, u1, v0, v1, R, z) { return [.8, 1.6, 2.5, 3.5, 4.6, 5.8, 7.1, 8.5, 10].map(function (h) { return '<path d="' + path(at(x, y, frontUV(u0, u1, v0, v1, R), z).concat(at(x, y, frontUV(u0, u1, v0, v1, R), z + h).reverse())) + '" fill="#2B3A5C" fill-opacity=".017"/>'; }).join(''); }
  // a fine line round a block, for example between two floors of a house
  function groove(x, y, u0, u1, v0, v1, R, z, c, o) { return stroke(open(at(x, y, frontUV(u0, u1, v0, v1, R), z)), c || '#8A93A6', LW * .8, o || .38) + stroke(open(at(x, y, frontUV(u0, u1, v0, v1, R), z - .9)), '#FFFFFF', LW * .7, .8); }
  // a drawer front with a handle
  function drawer(x, y, w, h, f, o) { o = o || {}; return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(Math.min(1.4, h * .2)) + '" fill="' + f + '"' + edge(mix(f, '#5B6B88', .3), 1.2) + '/>' + (o.v ? stroke('M' + n(o.v) + ',' + n(y + h * .36) + ' v' + n(h * .24), o.c || '#8792A8', 1.1) : stroke('M' + n(x + w / 2 - Math.min(3.4, w * .2)) + ',' + n(y + (o.hy || Math.min(h * .34, 3.2))) + ' h' + n(Math.min(6.8, w * .4)), o.c || '#8792A8', 1.1)); }
  // a shape that is drawn on one side and goes back: along 'u' (profile in v and z) or along 'v' (profile in u and z). c: t top, m the slope to the front, d the shaded end
  function run(x, y, ax, pts, a0, a1, c, R) {
    var P2 = (c = { t: apart(c.t, 5), m: apart(c.m, 10), d: apart(c.d, 20) }, soften(pts, R === undefined ? 3 : R)), P3 = function (p, k) { return ax === 'u' ? Q(x, y, k, p[0], p[1]) : Q(x, y, p[0], k, p[1]); }, s = '', i, near = ax === 'u' ? a1 : a0, far = ax === 'u' ? a0 : a1, cap = ax === 'u' ? c.d : c.m, face2 = ax === 'u' ? c.m : c.d, area = 0;
    P2.forEach(function (p, j) { var q = P2[(j + 1) % P2.length]; area += p[0] * q[1] - q[0] * p[1]; });
    P2.map(function (p, j) { return j; }).sort(function (i, j) { var d = function (k) { return (P2[k][0] + P2[(k + 1) % P2.length][0]) * (ax === 'u' ? -1 : 1); }; return d(i) - d(j); }).forEach(function (j) { var p = P2[j], q = P2[(j + 1) % P2.length], du = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(du, dz); if (L < 1e-6) return; var nh = dz / L, nz = -du / L; if (area < 0) { nh = -nh; nz = -nz; } var f = ax === 'u' ? -nh : nh; if (f + nz * .8 <= .02 && nz < .05) return; if (f < -.02 && nz < .75) return; var up = Math.max(0, nz), col = mix(face2, c.t, Math.min(1, up * up * 1.05)); if (f < 0) col = mix(c.t, face2, -f * .3); s += '<path d="' + path([P3(p, far), P3(q, far), P3(q, near), P3(p, near)]) + '" fill="' + col + '" stroke="' + col + '" stroke-width=".7" stroke-linejoin="round"/>'; });
    var back = s.replace(/fill="[^"]*" stroke="[^"]*" stroke-width=".7"/g, 'fill="none" stroke="' + mix(c.d, '#2B3A5C', .42) + '" stroke-width="' + n(LW * 2) + '"') + '<path d="' + path(P2.map(function (p) { return P3(p, near); })) + '" fill="none" stroke="' + mix(c.d, '#2B3A5C', .42) + '" stroke-width="' + n(LW * 1.7) + '" stroke-linejoin="round"/>';
    return '<g opacity=".9">' + back + '</g>' + s + '<path d="' + path(P2.map(function (p) { return P3(p, near); })) + '" fill="' + cap + '" stroke="' + mix(cap, '#FFFFFF', .55) + '" stroke-opacity=".8" stroke-width="' + n(LW * .8) + '" stroke-linejoin="round"/>';
  }
  // two thick walls on a floor plate: the same margin on each side, all corners round. The inner sides stay at u = -U and v = V
  function shell(x, y, U, V, H, c, o) {
    o = o || {}; var t = o.t || 7, p = o.p === undefined ? 5 : o.p, e = t * .3, ri = 4, Ro = 9, A = o.left || mix(c.t, c.m, .10), B = o.back || mix(c.t, '#FFFFFF', .42), s = '', k = 1.3;
    var st = arc(-U - t + e, -V + e, e, 225, 270).concat(arc(-U - e, -V + e, e, 270, 360), arc(-U + ri, V - ri, ri, 180, 90), arc(U - e, V + e, e, 270, 360), arc(U - e, V + t - e, e, 0, 45));
    var top = arc(-U - t + e, -V + e, e, 180, 270).concat(arc(-U - e, -V + e, e, 270, 360), arc(-U + ri, V - ri, ri, 180, 90), arc(U - e, V + e, e, 270, 360), arc(U - e, V + t - e, e, 0, 90), arc(-U - t + Ro, V + t - Ro, Ro, 90, 180));
    var X = function (u, v) { return x + u + v; }, E1 = mix(c.m, c.t, .55), E2 = mix(c.d, c.m, .6), sk = [[-U + k, -V + .6]].concat(arc(-U + ri + k, V - ri - k, ri, 180, 90), [[U - 2.4, V - k]]);
    s += box(x, y, -U - t - p, U + p, -V - p, V + t + p, -8, 0, { t: o.floor || (o.ground === 'wood' ? '#E8D9C3' : '#E9E5DE'), l: o.ground === 'wood' ? '#CDB99C' : '#CFC8BC', r: o.ground === 'wood' ? '#B39D7E' : '#B3AA9B' }, { R: Ro + p, f: 2.2 }) + floor(x, y, U, V, o.ground || 'tile');
    s += side(x, y, st, 0, H, [[X(-U - t + e * .29, -V + e * .29), E1], [X(-U - e, -V), E1], [X(-U, -V + e), mix(A, '#7C90B0', .13)], [X(-U, V - V * .9), A], [X(-U, V - ri), mix(A, '#7C90B0', .17)], [X(-U + ri, V), mix(B, '#8E9BB2', .20)], [X(-U + U * .42, V), B], [X(U - e * 1.2, V), mix(B, '#FFFFFF', .5)], [X(U, V + e), E2], [X(U - e * .29, V + t - e * .29), E2]]) + '/>';
    s += '<path d="' + path(at(x, y, top, H)) + '" fill="' + mix(c.m, c.t, .62) + '" stroke="' + mix(c.d, c.m, .5) + '" stroke-opacity=".6" stroke-width="' + n(LW * .7) + '"/><path d="' + open(at(x, y, st, H)) + '" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="' + n(LW * .9) + '" stroke-linecap="round"/>';
    s += '<g transform="' + onU(x, y, V, H) + '"><rect x="' + (-U) + '" y="' + (H - 24) + '" width="' + (2 * U - 1) + '" height="24" fill="url(#ao)"/></g><g transform="' + onV(x, y, -U, H) + '"><rect x="' + (-V + 1) + '" y="' + (H - 24) + '" width="' + (2 * V - 1) + '" height="24" fill="url(#ao)"/></g>';
    // the skirting board, and the dark line where the walls meet the ground
    s += '<path d="' + open(at(x, y, sk, 0)) + '" fill="none" stroke="#1B2B4D" stroke-opacity=".20" stroke-width="3" filter="url(#sun)" transform="translate(1 1.4)"/>';
    s += side(x, y, sk, 0, 5, [[X(-U, -V), '#F3F6FA'], [X(-U, V - ri), '#DFE5EE'], [X(-U + ri, V), '#EEF0F2'], [X(U * .1, V), '#FFFFFF'], [X(U, V), '#FFFFFF']]) + edge('#8F9CB4', .9) + '/>' + stroke(open(at(x, y, sk, 5)), '#fff', LW * .9);
    return s + (o.rug ? rug(x, y, o.rug[0], o.rug[1], o.rug[2], o.rug[3], c) : '');
  }
  var onU = function (x, y, v, z) { return 'matrix(1 .5 0 1 ' + n(x + v) + ' ' + n(y - v / 2 - z) + ')'; };   // a face along u: local x = u, local y goes down from z
  var onV = function (x, y, u, z) { return 'matrix(1 -.5 0 1 ' + n(x + u) + ' ' + n(y + u / 2 - z) + ')'; };
  function shadow(x, y, u0, u1, v0, v1) { var R = Math.min(10, Math.min(u1 - u0, v1 - v0) * .3), a = path(at(x, y, ringUV(u0, u1, v0, v1, R), 0)); return '<path d="' + a + '" transform="translate(6 13)" fill="#1B2B4D" fill-opacity=".21" filter="url(#soft)"/><path d="' + a + '" transform="translate(1.6 3.4)" fill="#1B2B4D" fill-opacity=".30" filter="url(#soft2)"/>'; }
  function r(x, y, w, h, f, o) { o = o || {}; var q = Math.min(w, h), k = Math.max(o.rx ? Math.min(q * .22, o.rx * 1.7) : 0, Math.min(2, q * (q > 8 ? .1 : .25))); return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="' + n(k) + '" fill="' + f + '"' + (o.s ? edge(far(f) < 12 ? '#A3B0C6' : f, 1.1) : '') + '/>'; }
  function glass(x, y, w, h, g, o) {
    o = o || {}; var q = Math.min(w, h), b = Math.min(1.3, q * .1), k = Math.min(2, q * .13), X = x + b, Y = y + b, W = w - 2 * b, H = h - 2 * b, d = lin(0, 0, [[0, mix(g, '#6F8DB4', .30)], [.5, mix(g, '#FFFFFF', .08)], [1, mix(g, '#FFFFFF', .42)]], Y, Y + H), P = function (l) { return 'M' + l.map(function (e) { return n(X + e[0] * W) + ',' + n(Y + e[1] * H); }).join(' L') + ' Z'; };
    var s = '<defs>' + d.d + '</defs><rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(k) + '" fill="#fff"' + edge('#8F9CB4', 1.1) + '/><rect x="' + n(X) + '" y="' + n(Y) + '" width="' + n(W) + '" height="' + n(H) + '" rx="' + n(k * .6) + '" fill="url(#' + d.id + ')"/>';
    if (o.blind) s += '<rect x="' + n(X) + '" y="' + n(Y) + '" width="' + n(W) + '" height="' + n(H * o.blind) + '" rx="' + n(k * .6) + '" fill="#F6F3EC"/>' + stroke('M' + n(X + .5) + ',' + n(Y + H * o.blind) + ' H' + n(X + W - .5), '#C9C2B4', .7);
    s += '<path d="' + P([[.12, .94], [.5, .06], [.72, .06], [.34, .94]]) + '" fill="#fff" fill-opacity=".26"/>' + stroke('M' + n(X + .4) + ',' + n(Y + .5) + ' H' + n(X + W - .4), '#4E6488', .9, .28);
    if (o.bar !== 0 && w > 8) s += '<rect x="' + n(x + w / 2 - .55) + '" y="' + n(Y) + '" width="1.1" height="' + n(H) + '" fill="#fff"/>';
    return s + (o.sill === 0 ? '' : '<rect x="' + n(x - 1) + '" y="' + n(y + h - .2) + '" width="' + n(w + 2) + '" height="1.7" rx=".8" fill="#fff"' + edge('#8F9CB4', 1.2) + '/>');
  }

  function gable(x, y, U, V, H, rise, c, wall, o) {
    o = o || {}; var e = o.e || 6, th = o.th || 5.6, k = rise / V, zE = H - e * k, a = [Q(x, y, U, -V + 2, H - 2), Q(x, y, U, V - 2.6, H - 2), Q(x, y, U, V - 2.6, H + 1), Q(x, y, U, 0, H + rise), Q(x, y, U, -V + 2, H + 1)];
    return '<path d="' + path(a) + '" fill="' + wall + '"/>' + (o.gable || '') + run(x, y, 'u', [[-V - e, zE, 2.6], [-V - e, zE + th, 2.6], [0, H + rise + th, 7], [V + e, zE + th, 2.6], [V + e, zE, 2.6], [0, H + rise, 3]], -U - e, U + e, c, 3);
  }
  // a door that stands on the floor: only its upper corners are round. y1: the floor line
  function door(x, y0, w, y1, f, o) { o = o || {}; var k = Math.min(o.k === undefined ? 3.6 : o.k, w / 2); return '<path d="M' + n(x) + ',' + n(y1) + ' V' + n(y0 + k) + ' Q' + n(x) + ',' + n(y0) + ' ' + n(x + k) + ',' + n(y0) + ' H' + n(x + w - k) + ' Q' + n(x + w) + ',' + n(y0) + ' ' + n(x + w) + ',' + n(y0 + k) + ' V' + n(y1) + ' Z" fill="' + f + '"' + (o.e === 0 ? '' : edge(f, .9)) + '/>'; }
  // a double glass door in a coloured frame
  function glassDoor(x, y0, w, y1, f, g) { var b = 2, m = (w - 3 * b) / 2, d = lin(0, 0, [[0, mix(g, '#FFFFFF', .5)], [1, g]], y0, y1), p = 'fill="url(#' + d.id + ')"'; return door(x, y0, w, y1, f) + '<defs>' + d.d + '</defs>' + [x + b, x + 2 * b + m].map(function (u) { return '<rect x="' + n(u) + '" y="' + n(y0 + b) + '" width="' + n(m) + '" height="' + n(y1 - y0 - b - 1) + '" rx="1.7" ' + p + '/>'; }).join('') + '<path d="M' + n(x + b + m - 1.4) + ',' + n((y0 + y1) / 2) + ' v4.4 M' + n(x + 2 * b + m + 1.4) + ',' + n((y0 + y1) / 2) + ' v4.4" stroke="' + f + '" stroke-width="1" stroke-linecap="round"/>'; }
  // k windows in a row between a and b with the same space at the ends and between them
  function panes(a, b, k, y0, h, g, pad, bl) { var w = (b - a - (k + 1) * pad) / k, s = '', i; for (i = 0; i < k; i++) s += glass(a + pad + i * (w + pad), y0, w, h, g, { blind: bl && bl[i] }); return s; }
  // a window of a room: a white frame, a calm view, a sill
  function view(x, y0, w, h, k, o) {
    o = o || {}; var b = 2.2, m = (w - (k + 1) * b) / k, d = lin(0, 0, [[0, '#B9D2EE'], [.62, '#E3EEF9'], [1, '#F7FAFD']], y0, y0 + h), id = 'c' + d.id, i, X, s = hang(x, y0, w, h + 3, 3) + '<defs>' + d.d + '<clipPath id="' + id + '">';
    for (i = 0; i < k; i++) s += '<rect x="' + n(x + b + i * (m + b)) + '" y="' + n(y0 + b) + '" width="' + n(m) + '" height="' + n(h - 2 * b) + '" rx="1.2"/>';
    s += '</clipPath></defs><rect x="' + x + '" y="' + y0 + '" width="' + w + '" height="' + h + '" rx="2.6" fill="#fff"' + edge('#8F9CB4', 1.2) + '/><g clip-path="url(#' + id + ')"><rect x="' + x + '" y="' + y0 + '" width="' + w + '" height="' + h + '" fill="url(#' + d.id + ')"/>';
    var Y = y0 + h, q = w / 20;
    if (o.scene) s += o.scene(x, y0, w, h); else if (o.green) s += '<path d="M' + x + ',' + Y + ' V' + n(Y - h * .3) + ' q' + n(w * .14) + ',' + n(-h * .22) + ' ' + n(w * .3) + ',' + n(-h * .02) + ' q' + n(w * .16) + ',' + n(-h * .2) + ' ' + n(w * .36) + ',0 q' + n(w * .16) + ',' + n(-h * .14) + ' ' + n(w * .34) + ',' + n(h * .02) + ' V' + Y + ' Z" fill="#BFD3BC"/>';
    else [[0, 2.2, .30, 1], [2, 1.7, .46, 0], [3.9, 2.4, .26, 1], [6, 1.6, .55, 0], [7.8, 2.6, .36, 1], [10.6, 1.8, .62, 0], [12.6, 2.4, .32, 1], [15.2, 1.7, .48, 0], [17.1, 2.6, .28, 1]].forEach(function (e) { s += '<rect x="' + n(x + e[0] * q) + '" y="' + n(Y - h * e[2]) + '" width="' + n(e[1] * q) + '" height="' + h + '" rx=".8" fill="' + (e[3] ? '#CBD9E9' : '#B4C8DF') + '"/>'; });
    for (i = 0; i < k; i++) { X = x + b + i * (m + b); s += '<path d="M' + n(X + m * .06) + ',' + Y + ' L' + n(X + m * .5) + ',' + y0 + ' H' + n(X + m * .78) + ' L' + n(X + m * .34) + ',' + Y + ' Z" fill="#fff" fill-opacity=".24"/>'; }
    s += stroke('M' + x + ',' + n(y0 + b + .4) + ' h' + w, '#4E6488', 1.2, .22);
    if (o.blind !== 0) s += '<rect x="' + x + '" y="' + n(y0 + b) + '" width="' + w + '" height="' + n(h * .17) + '" fill="#F8F5EF"/>' + stroke('M' + x + ',' + n(y0 + b + h * .17) + ' h' + w, '#CFC8BA', 1);
    return s + '</g><rect x="' + n(x - 2.6) + '" y="' + n(Y - .3) + '" width="' + n(w + 5.2) + '" height="3" rx="1.4" fill="#fff"' + edge('#8F9CB4', 1.3) + '/>';
  }
  // the light that a window on the left wall throws on the floor. a, b: the window along v; z0, z1: its height; k: panes
  function sun(x, y, U, a, b, z0, z1, k) { var i, m = (b - a) / k, s = '', f = function (v, z) { return Q(x, y, -U + z * .86, v - z * .34, 0); }; for (i = 0; i < k; i++) { var p = a + i * m + 1.2, q = a + (i + 1) * m - 1.2; s += '<path d="' + path([f(p, z0), f(q, z0), f(q, z1), f(p, z1)]) + '" fill="#FFFDF6" fill-opacity=".5"/>'; } return '<g filter="url(#sun)">' + s + '</g>'; }
  // the ground of a room: 'wood' long boards, 'tile' large tiles
  function floor(x, y, U, V, kind) { var l = [], v, u, i = 0; if (kind === 'tile') { for (u = -U + 26; u < U; u += 26) l.push([u, -V, 0, u, V, 0]); for (v = V - 26; v > -V; v -= 26) l.push([-U, v, 0, U, v, 0]); return stroke(seg(x, y, l), '#B9AFA0', LW * .6, .55); } for (v = V - 13; v > -V; v -= 13, i++) { l.push([-U, v, 0, U, v, 0]); for (u = -U + 22 + (i * 37) % 60; u < U - 8; u += 62) l.push([u, v, 0, u, v + 13, 0]); } return stroke(seg(x, y, l), '#B9A486', LW * .6, .55); }
  function rug(x, y, u0, u1, v0, v1, c) { return shade(x, y, u0, u1, v0, v1, 0, .10) + plate(x, y, u0, u1, v0, v1, .6, mix(c.t, c.m, .10), { R: 5 }) + plate(x, y, u0 + 3.4, u1 - 3.4, v0 + 3.4, v1 - 3.4, .6, '#FFFFFF', { R: 3.4 }).replace('/>', ' fill-opacity=".5"/>') + plate(x, y, u0 + 4.6, u1 - 4.6, v0 + 4.6, v1 - 4.6, .6, mix(c.t, '#FFFFFF', .12), { R: 2.8 }); }

  // an office building with three floors
  function Building(x, y, o) {
    var c = T[o.tone], U = 28, V = 24, H = 76, R = 5, s = shadow(x, y, -U - 5, U + 5, -V - 5, V + 5), g = '', f, WL = { t: '#FFFFFF', l: mix(c.t, c.m, .05), r: mix(c.t, c.m, .38) }, d, bl = [[0, .35, 0], [.5, 0, 0], [0, 0, 0]], bv = [[0, .4], [0, 0], [.3, 0]];
    s += box(x, y, -U - 5, U + 5, -V - 7, V + 5, 0, 3, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 9, f: 1 }) + box(x, y, -U - 1.2, U + 1.2, -V - 1.2, V + 1.2, 3, 6, { t: '#CFCAC0', l: '#B9B3A7', r: '#A19A8C' }, { R: R + 1.2, f: .6 });
    s += box(x, y, -U, U, -V, V, 5, H, WL, { R: R, f: 0 }) + foot(x, y, -U, U, -V, V, R, 6) + groove(x, y, -U, U, -V, V, R, 53.4) + groove(x, y, -U, U, -V, V, R, 30.6);
    for (f = 0; f < 2; f++) g += panes(-U + 3.4, U - 3.4, 3, 6.4 + f * 22.8, 13.4, c.g, 4, bl[f]);
    g += glass(-U + 7.4, 52, 9, 13.4, c.g) + glass(U - 16.4, 52, 9, 13.4, c.g, { blind: .4 }) + '<rect x="-10.6" y="49.4" width="21.2" height="' + (H - 6 - 49.4) + '" rx="1.6" fill="#1B2B4D" fill-opacity=".12"/>' + glassDoor(-9, 50.4, 18, H - 5.4, c.d, c.g);
    s += '<g transform="' + onU(x, y, -V, H) + '">' + g + '</g>'; g = '';
    for (f = 0; f < 3; f++) g += panes(-V + 3.4, V - 3.4, 2, 6.4 + f * 22.8, 13.4, c.g, 5, bv[f]);
    s += '<g transform="' + onV(x, y, U, H) + '">' + g + '</g>';
    // the step, the roof over the door, a small lamp on each side, two plants
    s += box(x, y, -11, 11, -V - 5, -V - .6, 3, 5, { t: '#F6F3EE', l: '#DEDAD2', r: '#CBC5BA' }, { R: 1.4, f: .5 }) + '<g opacity=".7">' + shade(x, y, -12, 12, -V - 1, -V + .5, 25) + '</g>' + box(x, y, -12.4, 12.4, -V - 7.6, -V, 27, 29.6, { t: mix(c.t, '#FFFFFF', .1), l: c.m, r: c.d }, { R: 1.8, f: .7 });
    s += planter(x, y, -16.4, -V - 3.4, .66, 3) + planter(x, y, 20, -V - 3.4, .66, 3);
    // the edge of the roof, the lower roof in it, two machines
    s += box(x, y, -U - 2, U + 2, -V - 2, V + 2, H, H + 5.4, { t: mix(c.t, '#FFFFFF', .1), l: c.m, r: c.d }, { R: 6.4, f: 1 }) + well(x, y, -U + 1.4, U - 1.4, -V + 1.4, V - 1.4, H + 5.4, 3.2, 4, mix(c.m, c.t, .35), '#EDEAE4');
    s += vent(x, y, -16, -2, H + 2.2, 13, 11, 7) + vent(x, y, 4, 1, H + 2.2, 12, 10, 6);
    return s + cyl(x, y, 16, -12, 1.5, H + 2.2, H + 10, { t: '#AEB6C4', l: '#D6DAE2', r: '#A3ACBC' });
  }

  // an adult figure, 78 high, that looks to the right; o.flip looks to the left. pose: stand | carry | phone | walk | type | hold (a ball near the head) | throw | raise (one arm up). shorts: sports clothes. sit: the upper body only
  // a limb: a soft shape round a line of joints [x, y, half width]; the bend at a joint is round, the ends are round (or flat with o.flat)
  function limbShape(J, o) {
    o = o || {}; var P1 = [], i, j, k, a, b, c, L = [], R = [], B = o.bend || 4.4;
    for (i = 0; i < J.length; i++) {
      if (!i || i === J.length - 1) { P1.push(J[i]); continue; }
      a = J[i - 1]; b = J[i]; c = J[i + 1]; var l1 = Math.hypot(a[0] - b[0], a[1] - b[1]), l2 = Math.hypot(c[0] - b[0], c[1] - b[1]), k1 = Math.min(B, l1 * .45) / l1, k2 = Math.min(B, l2 * .45) / l2, s0 = [b[0] + (a[0] - b[0]) * k1, b[1] + (a[1] - b[1]) * k1, b[2] + (a[2] - b[2]) * k1], s1 = [b[0] + (c[0] - b[0]) * k2, b[1] + (c[1] - b[1]) * k2, b[2] + (c[2] - b[2]) * k2];
      for (j = 0; j <= 18; j++) { k = j / 18; P1.push([0, 1, 2].map(function (q) { return (1 - k) * (1 - k) * s0[q] + 2 * k * (1 - k) * b[q] + k * k * s1[q]; })); }
    }
    P1.forEach(function (q, i) { var f = P1[Math.max(0, i - 1)], t = P1[Math.min(P1.length - 1, i + 1)], l = Math.hypot(t[0] - f[0], t[1] - f[1]) || 1, nx = -(t[1] - f[1]) / l, ny = (t[0] - f[0]) / l; L.push([q[0] + nx * q[2], q[1] + ny * q[2]]); R.push([q[0] - nx * q[2], q[1] - ny * q[2]]); });
    var e = P1[P1.length - 1][2], h = P1[0][2], pt = function (q) { return n(q[0]) + ',' + n(q[1]); }; R.reverse();
    return 'M' + L.map(pt).join(' L') + (o.flat ? ' L' + pt(R[0]) : ' A' + n(e) + ',' + n(e) + ' 0 0 0 ' + pt(R[0])) + ' L' + R.slice(1).map(pt).join(' L') + ' A' + n(h) + ',' + n(h) + ' 0 0 0 ' + pt(L[0]) + ' Z';
  }
  // the elbow for a shoulder and a hand: two bones of the same length as in a real arm, the elbow hangs down
  function elbow(sx, sy, hx, hy, l1, l2) { var dx = hx - sx, dy = hy - sy, d = Math.hypot(dx, dy), k = Math.max(1, d / ((l1 + l2) * .985)); l1 *= k; l2 *= k; var m = (l1 * l1 - l2 * l2 + d * d) / (2 * d), h = Math.sqrt(Math.max(0, l1 * l1 - m * m)), nx = -dy / d, ny = dx / d; if (ny < 0) { nx = -nx; ny = -ny; } return [sx + dx * m / d + nx * h, sy + dy * m / d + ny * h]; }
  // the hands. Along x: from the wrist to the finger tips; the thumb is on the side of -y. Each finger is a limb of its own.
  // fingers: from the one that lies at the back to the one in front; over: the parts that lie in front of the thing in the hand
  var HANDS = {
    rest: { palm: [[-2.2, 0, 1.45], [.6, .1, 1.85], [2.7, .1, 2]], fingers: [[[2, 1.45, .6], [4, 1.5, .58], [5.6, 1, .5]], [[2, .5, .66], [4.6, .6, .63], [6.6, 0, .54]], [[2, -.4, .66], [4.7, -.35, .64], [6.8, -.95, .54]], [[2, -1.25, .64], [4.4, -1.25, .6], [6.1, -1.8, .52]]], thumb: [[-.2, -.9, .95], [1.7, -2.4, .78], [3.7, -2.9, .6]] },
    open: { palm: [[-2.2, 0, 1.45], [.6, .3, 1.75], [2.6, .5, 1.6]], fingers: [[[1.8, 1.2, .6], [4.2, 1.6, .58], [6, 1, .5]], [[1.8, .9, .64], [4.8, 1.15, .62], [6.9, .3, .53]], [[1.8, .45, .64], [4.9, .55, .62], [7.2, -.5, .53]], [[1.8, 0, .64], [4.6, -.05, .6], [6.6, -1.2, .52]]], thumb: [[-.2, -.6, .95], [1.4, -2.1, .78], [2.8, -3.3, .6]] },
    type: { turn: 6, palm: [[-2.2, 0, 1.45], [.6, -.2, 1.7], [2.6, -.2, 1.6]], fingers: [[[1.9, -.7, .62], [4.6, -.9, .6], [6.7, 1.4, .5]], [[1.9, -.3, .62], [4.2, -.4, .6], [6, 1.9, .5]], [[1.9, .1, .62], [3.8, .1, .6], [5.2, 2.2, .5]], [[1.8, .5, .6], [3.3, .6, .58], [4.4, 2.4, .5]]], thumb: [[.2, .5, .85], [1.6, 1.6, .7], [2.9, 2.5, .56]] },
    fist: { palm: [[-2.2, 0, 1.45], [.6, 0, 1.95], [2.2, 0, 2.15]], fingers: [[[1.4, 1.6, .62], [3.7, 1.6, .62]], [[1.4, .58, .68], [4.3, .58, .66]], [[1.4, -.5, .68], [4.4, -.5, .67]], [[1.4, -1.55, .66], [4, -1.55, .64]]], low: 1.7, thumb: [[-.1, -1.5, .95], [1.5, -2, .82], [2.4, -.2, .68]] },
    wave: { palm: [[-2.2, 0, 1.45], [.7, 0, 1.95], [2.6, 0, 2.15]], fingers: [[[2, 1.5, .6], [4.2, 2.1, .56], [6, 2.6, .5]], [[2, .55, .68], [4.8, .8, .64], [7.1, .9, .55]], [[2, -.5, .68], [4.9, -.7, .65], [7.3, -.8, .55]], [[2, -1.5, .66], [4.4, -2, .62], [6.4, -2.4, .53]]], thumb: [[-.2, -1, .95], [1.4, -2.7, .78], [2.9, -3.9, .6]] },
    pinch: { palm: [[-2.2, 0, 1.45], [.6, .2, 1.8], [2.6, .3, 1.8]], fingers: [[[1.8, 1.4, .62], [4.2, 1.7, .6], [6, 1.5, .52]], [[1.8, .7, .64], [4.6, .9, .62], [6.7, .7, .54]], [[1.8, 0, .64], [4.6, .1, .62], [6.8, -.1, .54]]], thumb: [[-.2, -.7, .95], [1.9, -1.9, .84], [4.4, -1.8, .66]], thing: 1 },
    ear: { turn: -100, fixed: 1, palm: [[-2, 0, 1.45], [.8, .1, 1.85], [3.8, 0, 2.1]], fingers: [[[1.2, .8, .66], [1.2, 3.1, .56]], [[2.6, .8, .68], [2.7, 3.7, .58]], [[4, .8, .68], [4.2, 3.7, .58]], [[5.3, .6, .64], [5.6, 3.2, .54]]], thumb: [[.6, -1.3, .9], [3.4, -2.2, .74], [6.2, -2, .58]], thing: 1 },
    phone: { turn: -76, fixed: 1, palm: [[-.5, -.5, 1.4], [1.2, .1, 1.8], [3.4, .2, 2.1]], fingers: [], tips: [[[1.8, 1.4, .6], [1.7, 3, .6], [1.6, 2, .5]], [[3, 1.4, .64], [2.95, 3.25, .62], [2.8, 2, .53]], [[4.2, 1.4, .64], [4.25, 3.25, .62], [4.1, 2, .53]], [[5.3, 1.4, .62], [5.45, 3.05, .6], [5.4, 1.95, .52]]], thumb: [[-.4, -1, .95], [1.8, -2.7, .84], [4.4, -1.9, .64]], thing: 1 }
  };
  function hand(kind, x, y, dx, dy, c, thing) {
    var H = HANDS[kind], g = H.fixed ? H.turn : Math.atan2(dy, dx) * 180 / Math.PI + (H.turn ? H.turn - Math.atan2(dy, dx) * 180 / Math.PI : 0), dk = mix(c, '#6B3E2A', .42), f = function (q, l) { var d = limbShape(q, { bend: 1.6 }); return (l === 0 ? '' : '<path d="' + d + '" fill="none" stroke="' + dk + '" stroke-width=".45" stroke-opacity=".7" stroke-linejoin="round"/>') + '<path d="' + d + '" fill="' + c + '"/>'; };
    var P0 = H.palm, back = f(P0) + H.fingers.map(function (q) { return f(q); }).join('') + (H.tips || []).map(function (q) { return f([q[0], q[1]]); }).join('') + f(H.low ? [P0[0], P0[1], [H.low, P0[2][1], P0[2][2] - .3]] : P0, 0);
    var tr = '<g transform="translate(' + n(x) + ' ' + n(y) + ') rotate(' + n(g) + ')' + (H.thing ? '' : ' scale(.88)') + '">', front = (H.tips || []).map(function (q) { return f([q[1], q[2]]); }).join('') + f(H.thumb) + f([[P0[0][0], P0[0][1] - .1, P0[0][2] - .25], [-.3, -.5, 1.1]], 0);
    if (H.thing && thing) return H.fixed ? tr + back + thing + front + '</g>' : tr + back + '</g>' + thing + tr + front + '</g>';
    return tr + back + front + '</g>';
  }
  function Figure(x, y, o) {
    var top = o.top || '#5B7195', dk = o.topD || '#4A5E80', pants = o.pants || '#36425C', pd = o.pantsD || '#2B3650', skin = o.skin || '#C99B7C', sd = o.skinD || '#B28467', hair = o.hair || '#3A2F2B', p = o.pose || 'stand', s = '', defs = '';
    var G = function (x0, x1, l) { var g = lin(x0, x1, l); defs += g.d; return 'url(#' + g.id + ')'; };
    var limb = function (d, c, w, op) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (op ? ' stroke-opacity="' + op + '"' : '') + '/>'; };
    var cloth = o.coat ? '#F1F5FA' : top, clothD = o.coat ? '#C3CEDE' : dk, gT = G(-9, 9, [[0, mix(clothD, '#1F2A44', o.coat ? 0 : .10)], [.42, mix(clothD, cloth, .78)], [1, mix(cloth, '#FFFFFF', .10)]]), gP = G(-7, 8, [[0, pd], [.55, pants], [1, mix(pants, '#FFFFFF', .10)]]), gS = G(-3, 7, [[0, sd], [.5, skin], [1, mix(skin, '#FFFFFF', .16)]]), sole = '#E4DFD6', shoe = o.shorts ? '#F4F1EC' : '#232B3E';
    var fillp = function (d, c, line) { return (line ? '<path d="' + d + '" fill="none" stroke="' + line + '" stroke-width=".8" stroke-opacity=".6" stroke-linejoin="round"/>' : '') + '<path d="' + d + '" fill="' + c + '"/>'; }, ink = '#1F2A44';
    // a shoe: heel, instep, a round toe, a thin light sole; (fx, fy) is the back of the heel at the top
    var foot1 = function (fx, fy, k) { var c = k ? mix(shoe, '#000000', .2) : shoe; return '<path d="M' + n(fx + .3) + ',' + n(fy - .6) + ' h5.6 q1.1,1.7 3.7,2.3 q2.5,.6 2.5,2.4 q0,.6 -.7,.6 h-11 q-.8,0 -.8,-.8 q0,-2.6 .7,-4.5 Z" fill="' + c + '"/>' + limb('M' + n(fx + .2) + ',' + n(fy + 4.5) + ' h11.3', o.shorts ? '#8E98AB' : sole, .9); };
    if (!o.sit) {
      s += '<ellipse cx="2" cy=".6" rx="14" ry="5.4" fill="#1B2B4D" fill-opacity=".26" filter="url(#soft2)"/>';
      var fold = function (d) { return limb(d, mix(pants, '#000000', .34), .55, .5); };
      if (p === 'walk') s += '<g transform="rotate(27 -9 -4)">' + foot1(-12.6, -5.2, 1) + '</g>' + fillp(limbShape([[-1.6, -37.5, 4.6], [-3.4, -21, 3.5], [-10, -5.4, 2.9]], { bend: 6, flat: 1 }), pd) + foot1(5, -4, 0) + fillp(limbShape([[2.6, -37.5, 4.9], [7.4, -21.4, 3.6], [8.1, -2.9, 3.1]], { bend: 6, flat: 1 }), gP) + fold('M9.4,-20 Q7.6,-19 5.2,-19.6');
      else if (o.shorts) s += foot1(-6.2, -4.8, 1) + fillp(limbShape([[-3.6, -30, 3], [-3.8, -20, 2.4], [-3.7, -13, 2.6], [-3.4, -4.4, 1.6]]), sd) + fillp(limbShape([[-2.8, -37.5, 4.7], [-3.8, -21.6, 3.9]], { flat: 1 }), pd) + foot1(.6, -3.8, 0) + fillp(limbShape([[4.2, -30, 3.1], [4.4, -20, 2.5], [4.3, -13, 2.7], [3.7, -3.6, 1.7]]), gS) + fillp(limbShape([[3.4, -37.5, 5], [4.6, -20.9, 4]], { flat: 1 }), gP);
      else s += foot1(-6.6, -4.8, 1) + fillp(limbShape([[-3, -37.5, 4.7], [-3.5, -21, 3.6], [-3.6, -3.6, 3.1]], { bend: 6, flat: 1 }), pd) + foot1(.6, -3.8, 0) + fillp(limbShape([[3.4, -37.5, 5], [4, -21, 3.8], [3.7, -2.7, 3.2]], { bend: 6, flat: 1 }), gP) + fold('M6.8,-20 Q5,-18.9 2.4,-19.6');
    }
    // both arms start in the shoulders. The far one (on the right) does the action and lies behind the chest; the near one lies in front of the body
    var kind = o.hand ? o.hand : p === 'phone' ? 'phone' : o.slip && (p === 'carry' || p === 'walk') ? 'pinch' : { carry: 'open', walk: 'rest', type: 'type', hold: 'fist', raise: 'wave', throw: 'wave' }[p] || 'rest';
    var FAR = { stand: [[7.1, -57.5], [9.3, -46.8], [9.5, -36.8]], carry: [[7.1, -57.5], [9.1, -46.3], [16.4, -48.4]], phone: [[7.1, -57.5], [9.6, -46.4], [15, -52.8]], type: [[7.1, -57.5], [8.8, -46.8], [13.6, -42.8]], hold: [[7.1, -57.5], [11, -48], [14.2, -57.4]], raise: [[7, -57.9], [12.6, -67], [14.6, -77.2]], throw: [[7, -57.9], [12.6, -67], [14.2, -77.6]], walk: [[7.1, -57.5], [10.4, -47.2], [14, -38.8]] }, NEAR = { stand: [[-5.3, -57.3], [-7.7, -46.6], [-6.7, -36.8]], walk: [[-5.3, -57.3], [-9.2, -47.4], [-10.8, -37.6]], throw: [[-5.2, -57.8], [-7.6, -69], [5.4, -80.4]], call: [[-5.3, -57.3], [1.5, -47.6], [-.9, -62.4]] };
    var fa = kind === 'pinch' ? [[7.1, -57.5], [9, -46.4], [15.6, -49.4]] : FAR[p] || FAR.stand, na = NEAR[p] || NEAR.stand, lineC = o.coat ? '#6F7F9C' : mix(dk, ink, .45);
    // a line that starts below the shoulder, so the arm and the body are one piece of cloth at the shoulder
    var fade = function (y0, y1) { var id = 'g' + (++GID); defs += '<linearGradient id="' + id + '" gradientUnits="userSpaceOnUse" x1="0" y1="' + y0 + '" x2="0" y2="' + y1 + '"><stop offset="0" stop-color="' + lineC + '" stop-opacity="0"/><stop offset="1" stop-color="' + lineC + '" stop-opacity=".62"/></linearGradient>'; return 'url(#' + id + ')'; }, up = p === 'raise' || p === 'throw';
    var thing = '';
    if (p === 'phone') thing = '<rect x="1.1" y="-2.6" width="9.6" height="5.2" rx="1.25" fill="#1F2A44"/><rect x="1.8" y="-1.95" width="8.2" height="3.9" rx=".7" fill="#8FB0DA"/><path d="M5,-1.95 h2 l-1.8,3.9 h-2 Z" fill="#fff" fill-opacity=".28"/>';
    if ((p === 'carry' || p === 'walk') && o.slip) thing = '<g class="inhand"' + (o.slip === 'later' ? ' opacity="0"' : '') + '><rect x="15.8" y="-61.4" width="13" height="16.4" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-opacity=".8" stroke-width="' + n(LW * .8) + '"/><path d="M15.8,-58 V-59.8 Q15.8,-61.4 17.4,-61.4 H27.2 Q28.8,-61.4 28.8,-59.8 V-58 Z" fill="' + (o.paper || '#2C4273') + '"/><path d="M18.2,-54.4 h8 M18.2,-51.6 h8 M18.2,-48.8 h4.6" stroke="#9AA6BC" stroke-width="1" stroke-linecap="round"/></g>';
    // one arm: J = shoulder, elbow, wrist; f = its colour, sk = the skin, w = half widths, ln = the colour of its line
    var armOf = function (J, f, sk, w, ln, kd, th) {
      var dx = J[2][0] - J[1][0], dy = J[2][1] - J[1][1], dl = Math.hypot(dx, dy) || 1, q = function (k) { return [J[1][0] + dx * k, J[1][1] + dy * k]; }, w1 = q(1 - 1.5 / dl), w2 = q(1 - .7 / dl), h = hand(kd, J[2][0], J[2][1], dx, dy, sk, th), B = { flat: 1, bend: 4.8 }, li = function (d) { return '<path d="' + d + '" fill="none" stroke="' + ln + '" stroke-width=".9" stroke-linejoin="round"/>'; }, d;
      if (o.shorts) { var m = [J[0][0] + (J[1][0] - J[0][0]) * .66, J[0][1] + (J[1][1] - J[0][1]) * .66]; d = limbShape([[J[0][0], J[0][1], w[0]], [m[0], m[1], w[1] + .5]], { flat: 1 }); return h + fillp(limbShape([[J[0][0], J[0][1], 2.7], [J[1][0], J[1][1], 2.4], [J[2][0] - dx / dl * .2, J[2][1] - dy / dl * .2, 1.5]], { bend: 4.8 }), sk) + li(d) + '<path d="' + d + '" fill="' + f + '"/>'; }
      d = limbShape([[J[0][0], J[0][1], w[0]], [J[1][0], J[1][1], w[1]], [w1[0], w1[1], w[2]]], B);
      return h + fillp(limbShape([[q(.7)[0], q(.7)[1], w[2] - .3], [w2[0], w2[1], w[2] - .3]], { flat: 1 }), o.coat ? '#7F9CC4' : '#F4F6F9') + li(d) + '<path d="' + d + '" fill="' + f + '"/>';
    };
    var gF = G(5, 17, [[0, mix(clothD, ink, o.coat ? 0 : .06)], [.45, mix(clothD, cloth, .45)], [1, mix(clothD, cloth, .8)]]);
    var farArm = armOf(fa, gF, mix(skin, sd, .25), [3.3, 2.75, 2.3], up ? lineC : fade(-60, -53), kind, thing);
    s += farArm;
    if (o.long) s += '<path d="M-4.6,-76 Q-8.8,-67 -7.4,-55 Q-4.6,-52.4 -1.2,-54.6 Q.8,-62 -.6,-71 Z" fill="' + mix(hair, '#000000', .12) + '"/>';
    s += '<path d="M-1.3,-69 h5 v5.8 q-2.5,2.8 -5.2,.2 Z" fill="' + mix(sd, '#5A3A2A', .16) + '"/>';
    // the body: from the neck over the shoulders to the arms
    var hemY = o.coat ? -31 : -35, side1 = ' Q-4.8,-61.6 -6.9,-60.3 Q-8.2,-58.6 -7.8,-55 L-7.6,-50 L-7.5,' + (hemY - 1.6) + ' Q-7.4,' + hemY + ' -5.9,' + n(hemY + .3) + ' Q.2,' + n(hemY + 1.2) + ' 6.5,' + n(hemY + .3) + ' Q8,' + hemY + ' 8.1,' + (hemY - 1.6) + ' L8,-52.6 Q8.7,-57.4 8.1,-60.5 Q6.4,-61.8 4.8,-63 Z', bodyD = 'M-2.6,-63' + side1;
    s += '<path d="' + bodyD + '" fill="none" stroke="' + (o.coat ? '#7D8CA8' : fade(-59, -50)) + '" stroke-opacity="' + (o.coat ? .8 : 1) + '" stroke-width=".9" stroke-linejoin="round"/><path d="' + bodyD + '" fill="' + gT + '"/>';
    if (!o.coat) s += limb('M-7.2,-37.7 Q.2,-36.2 7.8,-37.7', mix(dk, ink, .2), .7, .5);
    if (o.coat) s += '<path d="M-1.9,-63 L5.2,-63 L2.6,-52.6 Z" fill="#7F9CC4"/><path d="M-2.2,-63 L-4.8,-58.6 L-2.4,-57.4 L-3,-55.8 L2.5,-49.6 L2.7,-52.8 Z" fill="#F3F6FA" stroke="#8F9CB4" stroke-opacity=".7" stroke-width=".5"/><path d="M5.4,-63 L7.4,-58.8 L5.6,-57.6 L6,-56.2 L2.5,-49.6 L2.7,-52.8 Z" fill="#FFFFFF" stroke="#8F9CB4" stroke-opacity=".7" stroke-width=".5"/>' + limb('M2.5,-49.6 L2.8,-31', '#A9B4C8', .7) + '<circle cx="4.4" cy="-45" r=".6" fill="#9AA6BC"/><circle cx="4.5" cy="-40" r=".6" fill="#9AA6BC"/>' + limb('M-5.8,-41 h4.4', '#A9B4C8', .7);
    else s += '<path d="M-1.9,-63 L5.2,-63 L2.7,-55 Z" fill="#E9ECF1"/><path d="M-2,-63.4 L2.6,-57.6 L.2,-55.7 L-3.7,-61.9 Z" fill="#fff" stroke="#A9B4C8" stroke-width=".4"/><path d="M5.3,-63.4 L2.7,-57.6 L4.7,-56 L7,-62 Z" fill="#fff" stroke="#A9B4C8" stroke-width=".4"/>';
    if (o.steth) s += '<path d="M-2.8,-62.6 Q-4,-54.4 .4,-50.4 M6.2,-62.6 Q7.8,-55 .4,-50.4 V-46.6" fill="none" stroke="#2C4273" stroke-width="1.2" stroke-linecap="round"/><circle cx=".4" cy="-45.2" r="2" fill="#B9C3D4" stroke="#2C4273" stroke-width=".9"/>';
    if (o.badge) s += '<path d="M-4.6,-52.6 h3.6 M-2.8,-54.4 v3.6" stroke="#fff" stroke-width="1.3"/>';
    // the near arm: its shoulder is the shoulder of the body, only its lower part has a line and a shade
    var clip = 'b' + (++GID), gN = G(-9.4, -1.5, [[0, mix(clothD, ink, o.coat ? 0 : .12)], [1, mix(clothD, cloth, o.coat ? .85 : .72)]]), shd = limbShape([[na[0][0] + 1, na[0][1] + 5, 2.6], [na[1][0], na[1][1], 2.9], [na[2][0], na[2][1], 2.4]], { flat: 1 }), near = armOf(na, gN, skin, [3.5, 2.9, 2.35], up && p === 'throw' ? fade(-54, -62) : fade(-57, -50), p === 'throw' ? 'wave' : p === 'call' ? 'ear' : 'rest');
    if (o.over) s += o.over;   // an apron and other things that lie on the body but below the near arm
    if (p !== 'throw' && p !== 'call') s += '<defs><clipPath id="' + clip + '"><path d="' + bodyD + '"/></clipPath></defs><g clip-path="url(#' + clip + ')"><path d="' + shd + '" transform="translate(1.2 .6)" fill="' + ink + '" fill-opacity="' + (o.coat ? .16 : .24) + '" filter="url(#hang)"/></g>';
    if (p !== 'call') s += near;
    // the head
    s += '<path d="M-3.2,-74 Q-3.2,-79.2 1.8,-79.2 Q6.7,-79 6.8,-74.2 L7.5,-72 Q7.7,-71.3 6.9,-71.1 L6.7,-69.2 Q6.2,-65.7 3.1,-65.7 Q-.6,-65.8 -2.2,-69.6 Z" fill="' + gS + '"/><ellipse cx="-1.7" cy="-71.4" rx="1.25" ry="1.8" fill="' + mix(skin, sd, .55) + '"/>';
    if (o.beard) s += '<path d="M-1.7,-71 Q-1.8,-65 2.8,-64.8 Q6.6,-65 6.9,-69.3 Q4.6,-69.6 3.6,-68.4 Q1.4,-68.6 .2,-71.4 Z" fill="' + hair + '"/>';
    s += '<path d="M-3.6,-69.4 Q-6.3,-80 1.4,-80.5 Q8.7,-80.4 7.3,-74.5 Q5.4,-76.9 1.8,-76.4 Q-.2,-76 -.6,-73.2 Q-1.4,-73.8 -2.3,-73.2 Q-3,-72.4 -2.5,-70 Q-3,-68.9 -3.6,-69.4 Z" fill="' + hair + '"/>' + limb('M-1.6,-78.4 Q1.6,-79.7 4.8,-78.6', mix(hair, '#FFFFFF', .38), .9, .7);
    if (o.glasses) s += '<circle cx="4.7" cy="-72.2" r="1.9" fill="#fff" fill-opacity=".5" stroke="#36425C" stroke-width=".8"/><path d="M2.8,-72.4 L-1.4,-72.8" stroke="#36425C" stroke-width=".8"/>';
    if (p === 'call') s += '<rect x="-2" y="-75.2" width="4.4" height="13" rx="1.4" fill="#1F2A44" stroke="#6A7A9C" stroke-width=".5" transform="rotate(-14 .2 -68.6)"/><path d="' + limbShape([[na[1][0] * .62 + na[2][0] * .38, na[1][1] * .62 + na[2][1] * .38, 2.45], [na[2][0], na[2][1] + 1.4, 2.35]], { flat: 1 }) + '" fill="none" stroke="' + lineC + '" stroke-opacity=".62" stroke-width=".9"/>' + near;   // the phone is between the hand and the ear
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '"><defs>' + defs + '</defs>' + s + '</g>';
  }

  // a service counter with a flat canopy and a clerk
  function Counter(x, y, o) {
    var c = T[o.tone], U = 40, s = shadow(x, y, -U - 4, U + 4, -16, 24), g = '', a, b;
    var post = function (u, v, z0, z1) { return box(x, y, u - 1.4, u + 1.4, v - 1.4, v + 1.4, z0, z1, { t: '#8792A8', l: '#A9B2C4', r: '#8792A8' }, { w: .7, o: .4 }); };
    s += post(-U + 1, 22, 0, 104) + post(U - 1, 22, 0, 104);
    var p = Q(x, y, -9, 11); s += Figure(p[0], p[1], { top: o.shirt || '#6B7C99', topD: '#566681', skin: o.skin || '#A97C5F', skinD: '#946A50', hair: '#2B2523', flip: 1, sit: 1 });
    s += box(x, y, -U, U, -13, 5, 0, 29, W) + '<g transform="' + onU(x, y, -13, 29) + '">' + r(-U, 0, 80, 5, c.m) + r(-U, 26.4, 80, 2.6, '#CFCAC1') + '<path d="M-13.4,5 V26.4 M13.4,5 V26.4" stroke="' + HL + '" stroke-opacity=".22" stroke-width="' + n(LW * .8) + '"/></g><g transform="' + onV(x, y, U, 29) + '">' + r(-13, 0, 18, 5, c.d) + r(-13, 26.4, 18, 2.6, '#B9B3A8') + '</g>';
    s += box(x, y, -U - 2.5, U + 2.5, -15.5, 7.5, 29, 31.6, { t: '#FFFFFF', l: '#ECE8E1', r: '#D8D3CA' });
    // a small screen for the clerk, and a stack of paper
    a = Q(x, y, 20, -2, 31.6); s += box(a[0], a[1], -8, 8, -1.2, 1.2, 3, 14, { t: '#5A6884', l: '#46536E', r: '#36425C' }, { w: .7 }) + box(a[0], a[1], -2, 2, -1, 1, 0, 3, { t: '#5A6884', l: '#46536E', r: '#36425C' }, { w: .6 });
    b = Q(x, y, -26, -5, 31.6); s += box(b[0], b[1], -7, 7, -5, 5, 0, 1.8, { t: '#FFFFFF', l: '#D9D5CC', r: '#C7C2B8' }, { w: .7 });
    var h = o.sign ? 25 : 10; s += box(x, y, -U - 6, U + 6, -13, 27, 104, 104 + h, { t: c.t, l: c.m, r: c.d });
    if (o.sign) s += '<g transform="' + onU(x, y, -13, 104 + h) + '"><text class="sign" x="0" y="19.4" text-anchor="middle">' + o.sign + '</text></g>';
    return s;
  }

  // the inside of an office: a floor, two walls, a window, a shelf, a plant and a door frame at the right side
  function Room(x, y, o) {
    var c = T[o.tone], U = 100, V = 72, H = 90, s = shadow(x, y + 5, -U, U, -V, V), g = '', k, d = function (v, z) { return Q(x, y, U, v, z); };
    s += box(x, y, -U - 3, U, -V, V + 3, -5, 0, { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' });
    s += face([Q(x, y, -U, -V), Q(x, y, -U, V), Q(x, y, -U, V, H), Q(x, y, -U, -V, H)], '#E4E9F2') + face([Q(x, y, -U, V), Q(x, y, U, V), Q(x, y, U, V, H), Q(x, y, -U, V, H)], '#F5F4F1');
    s += face([Q(x, y, -U, V, H), Q(x, y, U, V, H), Q(x, y, U, V + 3, H), Q(x, y, -U - 3, V + 3, H), Q(x, y, -U - 3, -V, H), Q(x, y, -U, -V, H)], c.m) + face([Q(x, y, U, V, H), Q(x, y, U, V + 3, H), Q(x, y, U, V + 3), Q(x, y, U, V)], c.d) + face([Q(x, y, -U, -V, H), Q(x, y, -U - 3, -V, H), Q(x, y, -U - 3, -V), Q(x, y, -U, -V)], c.m);
    // the wall along u: a shelf with a few books. the wall along v: a wide window
    g = r(-U, H - 4, 2 * U, 4, '#DDD9D1') + r(-52, 26, 58, 2.6, '#C0AD95', { s: 1 });
    [[-48, 13, '#8DA3C4'], [-43, 15, '#C07F6E'], [-38, 12, '#E9DDCD'], [-33, 14.5, '#6E86AB'], [-28, 12.5, '#93AB90'], [-12, 11, '#A394B8'], [-7, 14, '#E9DDCD'], [-2, 13, '#8DA3C4']].forEach(function (b) { g += r(b[0], 26 - b[1], 4.2, b[1], b[2], { s: 1, w: .6 }); });
    s += '<g transform="' + onU(x, y, V, H) + '">' + g + '</g>';
    g = r(-V, H - 4, 2 * V, 4, '#CBD3E1') + r(-50, 15, 84, 44, '#D6E2F0', { s: 1, rx: 1 });
    g += '<path d="M-49,58.5 V44 L-38,44 V37 H-28 V47 H-18 V31 H-8 V42 H4 V36 H14 V46 H24 V40 H33.5 V58.5 Z" fill="#B9CAE0"/><path d="M-22,15 V59 M6,15 V59" stroke="#F7F5F1" stroke-width="2"/>' + r(-52, 59, 88, 2.4, '#fff', { s: 1 });
    s += '<g transform="' + onV(x, y, -U, H) + '">' + g + '</g>';
    s += face([Q(x, y, -76, -30), Q(x, y, -76, 42), Q(x, y, 10, 42), Q(x, y, 10, -30)], c.t, { o: .25 });
    // a tall plant at the left
    k = Q(x, y, -84, -52); s += '<ellipse cx="' + n(k[0] + 2) + '" cy="' + n(k[1] + 1) + '" rx="11" ry="5" fill="#17233F" fill-opacity=".14" filter="url(#soft2)"/>';
    [[-13, -33, -9], [-7, -46, -4], [1, -51, 1], [9, -43, 5], [13, -30, 9]].forEach(function (q, i) { s += '<path d="M' + n(k[0]) + ',' + n(k[1] - 12) + ' Q' + n(k[0] + q[2] * 1.7) + ',' + n(k[1] - 22) + ' ' + n(k[0] + q[0]) + ',' + n(k[1] + q[1]) + ' Q' + n(k[0] + q[2] * .2) + ',' + n(k[1] - 26) + ' ' + n(k[0]) + ',' + n(k[1] - 12) + ' Z" fill="' + (i % 2 ? '#7E9C7C' : '#93AE90') + '"/>'; });
    s += '<path d="M' + n(k[0] - 6.5) + ',' + n(k[1] - 14) + ' h13 l-1.8,14 q-4.7,2.4 -9.4,0 Z" fill="#E6E1D8" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + n(LW * .9) + '"/>';
    // the door frame in the open right side
    s += face([Q(x, y, U, -26, .4), Q(x, y, U, 10, .4), Q(x, y, U + 11, 10, -4.6), Q(x, y, U + 11, -26, -4.6)], '#B9C1D0', { o: .35 });
    s += face([d(-29, 0), d(-26, 0), d(-26, 72), d(-29, 72)], c.d) + face([d(10, 0), d(13, 0), d(13, 72), d(10, 72)], c.d) + face([d(-29, 72), d(13, 72), d(13, 75.5), d(-29, 75.5)], c.d);
    return s;
  }

  // a desk with a laptop and a sheet of paper; the person sits behind it
  function Desk(x, y) {
    var s = shadow(x, y, -27, 27, -11, 12), a = Q(x, y, -9, 1, 27.5), b, WD = { t: '#EBDFCF', l: '#E3D5C1', r: '#C8B69C' }, f = '#EFE4D5', q;
    s += box(x, y, -26, 26, -8, 11, 0, 25, WD, { R: 2.6, f: 0 }) + foot(x, y, -26, 26, -8, 11, 2.6, 0);
    s += '<g transform="' + onU(x, y, -8, 25) + '"><rect x="-24" y="0" width="47.6" height="3.4" fill="#1B2B4D" fill-opacity=".10"/><rect x="-22.6" y="4.6" width="25" height="16.4" rx="1.4" fill="' + mix(f, '#C8B69C', .22) + '"' + edge('#C8B69C', 1.2) + '/>' + drawer(5.4, 4.6, 17.4, 4.8, f) + drawer(5.4, 10.4, 17.4, 4.8, f) + drawer(5.4, 16.2, 17.4, 4.8, f) + '</g>';
    s += box(x, y, -29, 29, -11.6, 13, 24.8, 27.5, OAK, { R: 3.6, f: 1 });
    // a laptop: its keys, and the back of the screen
    s += shade(x, y, -19, 1, -4, 8, 27.5, .22) + box(a[0], a[1], -9.4, 9.4, -5, 6.4, 0, 1.1, { t: '#D9DEE8', l: '#B4BDCD', r: '#98A3B7' }, { R: 1.4, f: .3 }) + plate(a[0], a[1], -7.6, 7.6, -2, 4.6, 1.15, '#8D99AF', { R: .8 });
    q = [Q(a[0], a[1], -9.4, -5, 1), Q(a[0], a[1], 9.4, -5, 1), Q(a[0], a[1], 9.4, -8.4, 13.6), Q(a[0], a[1], -9.4, -8.4, 13.6)]; var g = lin(q[0][0], q[2][0], [[0, '#A9B4C8'], [1, '#8592AA']]), c = Q(a[0], a[1], 0, -6.8, 7.4);
    s += '<defs>' + g.d + '</defs>' + face(q, 'url(#' + g.id + ')', { R: 1.4 }) + stroke('M' + n(q[3][0] + 1) + ',' + n(q[3][1] + .4) + ' L' + n(q[2][0] - .8) + ',' + n(q[2][1] - .2), '#D5DBE6', .7) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="1.3" ry="1.4" fill="#D5DBE6"/>';
    // two sheets of paper, a pen, a mug
    b = Q(x, y, 13, -3.4, 27.5); s += shade(b[0], b[1], -6, 7, -6, 8, 0, .16) + plate(b[0], b[1], -5, 7, -5, 9, .3, '#F1F3F6', { R: .8, e: .8 }) + plate(b[0], b[1], -6, 6, -6.4, 7.4, .7, '#FFFFFF', { R: .8, e: .9 }) + stroke(seg(b[0], b[1], [[-3.6, 4.8, .8, 3.4, 4.8, .8], [-3.6, 2.4, .8, 4, 2.4, .8], [-3.6, 0, .8, 4, 0, .8], [-3.6, -2.4, .8, 1, -2.4, .8]]), '#A9B4C8', .7) + stroke(seg(b[0], b[1], [[8.8, -5, .9, 8.8, 3.4, .9]]), '#2C4273', 1);
    return s + cyl(x, y, 23, 6.4, 1.9, 27.5, 32.4, { t: '#FFFFFF', l: '#F6F3EE', r: '#D3CCC0' }, { in: '#8A6B52' });
  }
  function Chair(x, y) { return '<path d="M' + n(x - 9) + ',' + n(y - 34) + ' q0,-24 9,-24 q10,0 10,24 v10 h-19 Z" fill="#4A5874"/>'; }

  // two rooms with one wall between them, and a hatch with a shelf in the wall. The client is at the left, the clerk at the right
  function Hatch(x, y, o) {
    var U = 104, V = 46, H = 88, s = shadow(x, y + 5, -U, U, -V, V), v0 = -17, v1 = 17, z0 = 38, z1 = 68, wc = { t: '#8DA3C4', l: '#F7F5F1', r: '#EDEFF4' };
    s += box(x, y, -U, U, -V, V, -5, 0, { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' });
    s += face([Q(x, y, -U + 8, -V + 8), Q(x, y, -12, -V + 8), Q(x, y, -12, V - 8), Q(x, y, -U + 8, V - 8)], T.blue.t, { o: .25 }) + face([Q(x, y, 12, -V + 8), Q(x, y, U - 8, -V + 8), Q(x, y, U - 8, V - 8), Q(x, y, 12, V - 8)], '#E6EAF3', { o: .25 });
    s += o.left || '';
    // the wall in four blocks around the opening, from back to front
    s += box(x, y, -3, 3, v1, V, 0, H, wc) + box(x, y, -3, 3, v0, v1, 0, z0, wc);
    s += face([Q(x, y, -3, v1, z0), Q(x, y, 3, v1, z0), Q(x, y, 3, v1, z1), Q(x, y, -3, v1, z1)], '#C9D3E6');
    s += box(x, y, -11, 11, v0 - 2, v1 + 2, z0 - 3, z0, OAK);
    s += '<g id="' + (o.hole || 'hole') + '"></g>' + box(x, y, -3, 3, v0, v1, z1, H, wc) + box(x, y, -3, 3, -V, v0, 0, H, wc);
    return s + (o.right || '');
  }
  function Globe(x, y) { var g = '#6E86AB'; return '<circle cx="' + x + '" cy="' + y + '" r="20" fill="#D5DFEE" stroke="' + g + '" stroke-width="1.6"/><path d="M' + (x - 20) + ',' + y + ' h40 M' + x + ',' + (y - 20) + ' v40 M' + (x - 17) + ',' + (y - 10) + ' q17,7 34,0 M' + (x - 17) + ',' + (y + 10) + ' q17,-7 34,0" fill="none" stroke="' + g + '" stroke-width="1.4"/><ellipse cx="' + x + '" cy="' + y + '" rx="9" ry="20" fill="none" stroke="' + g + '" stroke-width="1.4"/>'; }
  var K = { Hatch: Hatch, Globe: Globe, Building: Building, Figure: Figure, Counter: Counter, Room: Room, Desk: Desk, Chair: Chair };
  window.PRO = { K: K, mix: mix, far: far, apart: apart, plate: plate, run: run, soften: soften, shell: shell, door: door, gable: gable, glass2: glass, hang: hang, cyl: cyl, bush: bush, planter: planter, well: well, vent: vent, shade: shade, foot: foot, groove: groove, drawer: drawer, stroke: stroke, seg: seg, sun: sun, rug: rug, rg: rg, glassDoor: glassDoor, panes: panes, view: view, edge: edge, hexmix: mix, lin: lin, at: at, ringUV: ringUV, W: W, OAK: OAK, HL: HL, n: n, box: box, face: face, onU: onU, onV: onV, shadow: shadow, r: r, glass: glass, lw: function (v) { return n(LW * v); }, T: T, Q: Q, draw: function (name, x, y, k, o) { LW = 1.15 / k; return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + K[name](0, 0, o || {}) + '</g>'; },
    defs: '<linearGradient id="ao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5F7391" stop-opacity="0"/><stop offset="1" stop-color="#5F7391" stop-opacity=".13"/></linearGradient><filter id="hang" x="-20%" y="-20%" width="150%" height="150%"><feGaussianBlur stdDeviation="1.7"/></filter><filter id="sun" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation=".9"/></filter><filter id="blank" x="-5%" y="-5%" width="110%" height="110%"><feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 0 0 0 0 0 0 1"/></feComponentTransfer><feFlood flood-color="#F4F1EB"/><feComposite in2="a" operator="in"/></filter><filter id="soft" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="5"/></filter><filter id="soft2" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter><filter id="lift" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="5" stdDeviation="9" flood-color="#17233F" flood-opacity=".10"/></filter>' };
})();
