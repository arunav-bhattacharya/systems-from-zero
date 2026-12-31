/* iso-objects 13c008eed9fe: a copy from the store (iso.py pull). Change it in the store, not here. */
/* shapes.js: the one place for the look of all isometric objects. It makes window.PRO.
   Calm colours, round corners, a soft top edge, a thin darker line round each thing, a soft drop shadow on the ground.
   Projection: u goes right and down, v goes right and up, z goes up. (x, y) is the centre on the floor. Load this file first.
   The rules are in skills/iso-objects/references/look.md, the shapes with examples in drawing.md, the people in people.md. */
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
  // names of gradients. On a page each one has its own number. In picture mode, still('Bell'), the names are Bell-1, Bell-2, ...
  // and two equal gradients are written one time, so a picture is small and the same each time it is made
  var GID = 0, STILL = null, SEEN = {};
  function still(name) { STILL = name || null; SEEN = {}; if (STILL) SEEN.k = 0; }
  function newId() { return STILL ? STILL + '-' + (++SEEN.k) : 'iso' + (++GID); }
  function def(tag, body) { var key = tag + body, id; if (STILL && SEEN['=' + key]) return { id: SEEN['=' + key], d: '' }; id = newId(); if (STILL) SEEN['=' + key] = id; return { id: id, d: '<' + tag + ' id="' + id + '"' + body + '</' + tag + '>' }; }
  function hex(c) { if (!/^#([0-9a-f]{3}|[0-9a-f]{6})$/i.test(c)) return null; c = c.slice(1); if (c.length === 3) c = c.replace(/./g, '$&$&'); return [0, 2, 4].map(function (i) { return parseInt(c.substr(i, 2), 16); }); }
  function mix(a, b, k) { var p = hex(a), q = hex(b); if (!p || !q) return a; return '#' + p.map(function (v, i) { return ('0' + Math.round(v + (q[i] - v) * k).toString(16)).slice(-2); }).join(''); }
  var PAGE = '#FBFAF7';
  function lab(c) { var q = hex(c); if (!q) return null; q = q.map(function (v) { v /= 255; return v > .04045 ? Math.pow((v + .055) / 1.055, 2.4) : v / 12.92; }); var f = function (t) { return t > .008856 ? Math.cbrt(t) : 7.787 * t + 16 / 116; }, X = f((q[0] * .4124 + q[1] * .3576 + q[2] * .1805) / .9505), Y = f(q[0] * .2126 + q[1] * .7152 + q[2] * .0722), Z = f((q[0] * .0193 + q[1] * .1192 + q[2] * .9505) / 1.089); return [116 * Y - 16, 500 * (X - Y), 200 * (Y - Z)]; }
  // how far a colour is from the page (CIE76): below 5 it melts into the page, from 10 it is clear
  function far(c) { var a = lab(c), b = lab(PAGE); return a ? Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]) : 99; }
  // the same colour, but at least d away from the page: pale colours get a cool grey
  function apart(c, d) { var i = 0; var q = hex(c), hue = q && Math.max.apply(0, q) - Math.min.apply(0, q) > 12, to = hue ? '#' + q.map(function (v) { var m = Math.max.apply(0, q); return ('0' + Math.max(0, Math.round(m * .62 - (m - v) * 2.4)).toString(16)).slice(-2); }).join('') : '#7A8DAE'; while (far(c) < d && i++ < 30) c = mix(c, to, .04); return c; }
  function stopsOf(stops) { return stops.map(function (q) { return '<stop offset="' + n(Math.max(0, Math.min(1, q[0]))) + '" stop-color="' + q[1] + '"/>'; }).join(''); }
  function lin(x0, x1, stops, y0, y1) { var v = y0 !== undefined; return def('linearGradient', ' gradientUnits="userSpaceOnUse" x1="' + n(x0) + '" y1="' + n(v ? y0 : 0) + '" x2="' + n(x1) + '" y2="' + n(v ? y1 : 0) + '">' + stopsOf(stops)); }
  // a gradient from the left end to the right end of the shape that uses it
  function across(stops) { return def('linearGradient', '>' + stopsOf(stops)); }
  // points of an arc in the plan (degrees; 0 is along u, 90 along v)
  function arc(cu, cv, R, a0, a1) { var m = Math.max(2, Math.ceil(Math.abs(a1 - a0) / 11)), o = [], i, a; for (i = 0; i <= m; i++) { a = (a0 + (a1 - a0) * i / m) * Math.PI / 180; o.push([cu + R * Math.cos(a), cv + R * Math.sin(a)]); } return o; }
  function ringUV(u0, u1, v0, v1, R) { return arc(u0 + R, v0 + R, R, 180, 270).concat(arc(u1 - R, v0 + R, R, 270, 360), arc(u1 - R, v1 - R, R, 0, 90), arc(u0 + R, v1 - R, R, 90, 180)); }
  function frontUV(u0, u1, v0, v1, R) { return arc(u0 + R, v0 + R, R, 225, 270).concat(arc(u1 - R, v0 + R, R, 270, 360), arc(u1 - R, v1 - R, R, 0, 45)); }
  function at(x, y, uv, z) { return uv.map(function (p) { return Q(x, y, p[0], p[1], z); }); }
  function open(a) { return 'M' + a.map(function (p) { return n(p[0]) + ',' + n(p[1]); }).join(' L'); }
  function edge(c, k) { return (typeof c === 'number' ? ' stroke="#5A6A8A" stroke-opacity="' + n(Math.min(1, .8 * c)) + '"' : ' stroke="' + mix(c, '#2B3A5C', .42) + '" stroke-opacity="' + n(Math.min(1, (far(c) < 12 ? .95 : .66) * (k || 1))) + '"') + ' stroke-width="' + n(LW * .85) + '" stroke-linejoin="round"'; }
  // the line of a flat part: a darker tone of its fill; a grey blue for a pale fill, or for one that is no hex colour
  function tone(c) { return hex(c) && far(c) >= 12 ? mix(c, '#2B3A5C', .42) : '#8F9CB4'; }
  function line(c, w) { return ' stroke="' + tone(c) + '" stroke-width="' + n(Math.max(.6, w || 1)) + '"'; }
  // a flat shape from a list of points on the screen, its corners a little round
  function poly(a, R) {
    var m = a.length, d = '', i, p, q, w, l1, l2, k; if (m < 3) return 'M' + a.map(function (e) { return n(e[0]) + ',' + n(e[1]); }).join(' L');
    for (i = 0; i < m; i++) { p = a[(i + m - 1) % m]; q = a[i]; w = a[(i + 1) % m]; l1 = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1; l2 = Math.hypot(w[0] - q[0], w[1] - q[1]) || 1; k = Math.min(R === undefined || R.length ? 1.3 : R, l1 * .22, l2 * .22); d += (i ? ' L' : 'M') + n(q[0] + (p[0] - q[0]) * k / l1) + ',' + n(q[1] + (p[1] - q[1]) * k / l1) + ' Q' + n(q[0]) + ',' + n(q[1]) + ' ' + n(q[0] + (w[0] - q[0]) * k / l2) + ',' + n(q[1] + (w[1] - q[1]) * k / l2); }
    return d + ' Z';
  }
  // the line round the two faces that we see of a block with its top-face centre at (x, y - z): use it after 'M'
  function seam(x, y, hu, hv) { return frontD(x, y, -hu, hu, -hv, hv, rad(-hu, hu, -hv, hv), 0); }
  // a round corner of the plan is a part of an ellipse on the screen, so one arc command draws it. ringD: the whole ring; frontD: its front, from the left end to the right end
  function A(R, back) { return ' A' + n(R * 1.4142) + ',' + n(R * .7071) + ' 0 0 ' + (back ? 1 : 0) + ' '; }
  function pt(x, y, u, v, z) { return n(x + u + v) + ',' + n(y + u / 2 - v / 2 - z); }
  function ringD(x, y, u0, u1, v0, v1, R, z) { var a = A(R), q = function (u, v) { return pt(x, y, u, v, z); }; return 'M' + q(u0, v0 + R) + a + q(u0 + R, v0) + ' L' + q(u1 - R, v0) + a + q(u1, v0 + R) + ' L' + q(u1, v1 - R) + a + q(u1 - R, v1) + ' L' + q(u0 + R, v1) + a + q(u0, v1 - R) + ' Z'; }
  function frontD(x, y, u0, u1, v0, v1, R, z, back) {
    var a = A(R, back), e = R * .2929, l = [pt(x, y, u0 + e, v0 + e, z), pt(x, y, u0 + R, v0, z), pt(x, y, u1 - R, v0, z), pt(x, y, u1, v0 + R, z), pt(x, y, u1, v1 - R, z), pt(x, y, u1 - e, v1 - e, z)]; if (back) l.reverse();
    return l[0] + a + l[1] + ' L' + l[2] + a + l[3] + ' L' + l[4] + a + l[5];
  }
  function strip(x, y, u0, u1, v0, v1, R, z0, z1) { return 'M' + frontD(x, y, u0, u1, v0, v1, R, z0) + ' L' + frontD(x, y, u0, u1, v0, v1, R, z1, 1) + ' Z'; }
  // the line round a whole block: the fill of the same path hides its inner half
  function rimOf(c, k) { return ' stroke="' + mix(apart(c, 20), '#2B3A5C', .45) + '" stroke-opacity=".9" stroke-width="' + n(LW * (k || 1.7)) + '" stroke-linejoin="round" paint-order="stroke" class="iso-rim"'; }
  // a side that goes round: its colour depends only on the place on the screen from left to right
  function side(x, y, uv, z0, z1, stops) { var a = stops[0][0], w = (stops[stops.length - 1][0] - a) || 1, g = across(stops.map(function (q) { return [(q[0] - a) / w, q[1]]; })); return '<defs>' + g.d + '</defs><path d="' + path(at(x, y, uv, z0).concat(at(x, y, uv, z1).reverse())) + '" fill="url(#' + g.id + ')"'; }
  function rad(u0, u1, v0, v1) { var m = Math.min(u1 - u0, v1 - v0); return Math.min(m * .5, m < 6 ? m * .42 : m < 16 ? m * .24 : Math.min(9, 2.2 + m * .11)); }
  // a face with softly rounded corners
  function face(a, f, o) {
    o = o || {}; var R = o.R === undefined ? 2.2 : o.R, m = a.length, d = '', i, p, q, w, l1, l2, k;
    for (i = 0; i < m; i++) { p = a[(i + m - 1) % m]; q = a[i]; w = a[(i + 1) % m]; l1 = Math.hypot(p[0] - q[0], p[1] - q[1]) || 1; l2 = Math.hypot(w[0] - q[0], w[1] - q[1]) || 1; k = Math.min(R, l1 * .28, l2 * .28); d += (i ? 'L' : 'M') + n(q[0] + (p[0] - q[0]) * k / l1) + ',' + n(q[1] + (p[1] - q[1]) * k / l1) + ' Q' + n(q[0]) + ',' + n(q[1]) + ' ' + n(q[0] + (w[0] - q[0]) * k / l2) + ',' + n(q[1] + (w[1] - q[1]) * k / l2) + ' '; }
    return '<path d="' + d + 'Z" fill="' + f + '"' + (far(f) < 12 ? edge('#A3B0C6', 1) : ' stroke="' + f + '" stroke-width="' + n(LW * .7) + '" stroke-linejoin="round"') + '/>';
  }
  function plate(x, y, u0, u1, v0, v1, z, f, o) { o = o || {}; var R = o.R === undefined ? rad(u0, u1, v0, v1) : o.R; return '<path d="' + ringD(x, y, u0, u1, v0, v1, R, z) + '" fill="' + f + '"' + (o.e ? edge(far(f) < 12 ? '#A3B0C6' : f, Math.max(.9, o.e)) : '') + '/>'; }
  // a block with round vertical edges and a soft top edge. c: { t top, l front, r side }; o: R the radius of the corners, f the height of the soft edge
  // one path is the whole block with its line; the soft edge is the colour of the top, laid on it two or three times, each time a little smaller and stronger
  function box(x, y, u0, u1, v0, v1, z0, z1, c, o) {
    o = o || {}; var t; if (u1 < u0) { t = u0; u0 = u1; u1 = t; } if (v1 < v0) { t = v0; v0 = v1; v1 = t; } if (z1 < z0) { t = z0; z0 = z1; z1 = t; }
    c = { t: apart(c.t, 5), l: apart(c.l || c.m, 10), r: apart(c.r || c.d, 20) }; var l = c.l, r2 = c.r, R = Math.min(o.R === undefined ? rad(u0, u1, v0, v1) : o.R, (u1 - u0) / 2, (v1 - v0) / 2), h = z1 - z0, f = o.f === undefined ? Math.min(2.4, h * .3, R * .6) : Math.min(o.f, h), N = f > 1.5 ? 3 : f > .5 ? 2 : 1;
    var q = N > 1 ? f * .2929 : 0, w = z1 - q, e = R * .2929, a = u0 + v0 + 2 * e, b = (u1 + v1 - 2 * e - a) || 1, Rq = Math.max(.1, R - q), eq = Rq * .2929, p = function (u, v, z) { return pt(x, y, u, v, z); }, k = 0, i, s, B = u0 + q, C1 = u1 - q, D = v0 + q, E = v1 - q, ar = A(Rq);
    var g = across([[0, mix(l, r2, .28)], [(u0 + R + v0 - a) / b, l], [(u1 - R + v0 - a) / b, l], [(u1 + v0 + R - a) / b, r2], [(u1 + v1 - R - a) / b, r2], [1, mix(r2, '#2B3A5C', .06)]]);
    s = '<defs>' + g.d + '</defs><path d="M' + frontD(x, y, u0, u1, v0, v1, R, z0) + (q ? ' L' + p(u1 - e, v1 - e, z1 - f) : '') + ' L' + p(C1 - eq, E - eq, w) + ar + p(C1 - Rq, E, w) + ' L' + p(B + Rq, E, w) + ar + p(B, E - Rq, w) + ' L' + p(B, D + Rq, w) + ar + p(B + eq, D + eq, w) + (q ? ' L' + p(u0 + e, v0 + e, z1 - f) : '') + ' Z" fill="url(#' + g.id + ')"' + rimOf(r2) + '/>';
    for (i = 1; i <= N; i++) {
      var an = (N === 1 ? 1 : (i - (i === N ? 0 : .35)) / N) * Math.PI / 2, qi = f * (1 - Math.cos(an)), wi = z1 - f + f * Math.sin(an), k2 = i === N ? 1 : Math.pow(i / N, 1.1), op = 1 - (1 - k2) / (1 - k); k = k2;
      s += '<path d="' + ringD(x, y, u0 + qi, u1 - qi, v0 + qi, v1 - qi, Math.max(.1, R - qi), wi) + '" fill="' + c.t + '"' + (i === N ? '' : ' fill-opacity="' + n(op) + '"') + (i === 1 ? ' stroke="' + mix(r2, '#2B3A5C', .42) + '" stroke-opacity="' + (N > 1 ? .3 : .5) + '" stroke-width="' + n(LW * .7) + '"' : '') + '/>';
    }
    if (N > 1) s += '<path d="M' + frontD(x, y, u0 + f * .3, u1 - f * .3, v0 + f * .3, v1 - f * .3, Math.max(.1, R - f * .3), z1 - f * .28) + '" fill="none" stroke="#fff" stroke-opacity=".42" stroke-width="' + n(LW * .8) + '" stroke-linecap="round"/>';
    return s;
  }
  // corners of a profile made round; pts: [a, b, radius]
  function soften(pts, R) { var o = [], m = pts.length; pts.forEach(function (q, i) { var p = pts[(i + m - 1) % m], w = pts[(i + 1) % m], l1 = Math.hypot(p[0] - q[0], p[1] - q[1]), l2 = Math.hypot(w[0] - q[0], w[1] - q[1]), k = Math.min(q[2] === undefined ? R : q[2], l1 * .48, l2 * .48), a = [q[0] + (p[0] - q[0]) * k / l1, q[1] + (p[1] - q[1]) * k / l1], b = [q[0] + (w[0] - q[0]) * k / l2, q[1] + (w[1] - q[1]) * k / l2], j; if (k < .05) { o.push([q[0], q[1]]); return; } for (j = 0; j <= 6; j++) { var e = j / 6; o.push([(1 - e) * (1 - e) * a[0] + 2 * e * (1 - e) * q[0] + e * e * b[0], (1 - e) * (1 - e) * a[1] + 2 * e * (1 - e) * q[1] + e * e * b[1]]); } }); return o; }
  // ---- details: light, depth and small parts ----
  function rg(cx, cy, r, stops) { return def('radialGradient', ' gradientUnits="userSpaceOnUse" cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r) + '">' + stops.map(function (q) { return '<stop offset="' + q[0] + '" stop-color="' + q[1] + '"' + (q[2] === undefined ? '' : ' stop-opacity="' + q[2] + '"') + '/>'; }).join('')); }
  function stroke(d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + n(w) + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' stroke-opacity="' + o + '"' : '') + '/>'; }
  function seg(x, y, list) { return list.map(function (e) { var a = Q(x, y, e[0], e[1], e[2]), b = Q(x, y, e[3], e[4], e[5]); return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]); }).join(' '); }
  // the soft shadow of a thing that hangs on a wall
  function hang(x, y, w, h, k) { return '<rect x="' + n(x + 1.4) + '" y="' + n(y + 2.6) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (k || 2.4) + '" fill="#1B2B4D" fill-opacity=".17" filter="url(#hang)"/>'; }
  // a round body: bin, mug, planter, lamp. (u, v) its centre, r1 its radius in the plan, o.r0 the radius at the foot, o.in the colour of what is in it
  function cyl(x, y, u, v, r1, z0, z1, c, o) {
    o = o || {}; c = { t: apart(c.t, 5), l: apart(c.l || c.m, 10), r: apart(c.r || c.d, 20) }; var r0 = o.r0 || r1, a = Q(x, y, u, v, z0), b = Q(x, y, u, v, z1), X0 = r0 * 1.414, X1 = r1 * 1.414, h = z1 - z0, f = o.in || X1 < 7 || h < 3 ? 0 : Math.min(1.8, h * .3, X1 * .12), g = across([[0, mix(c.l, c.r, .25)], [.28, mix(c.l, '#FFFFFF', .25)], [.55, c.l], [1, c.r]]);
    var el = function (k, z, fill, more) { return '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] + z) + '" rx="' + n(k) + '" ry="' + n(k / 2) + '" fill="' + fill + '"' + (more || '') + '/>'; };
    var s = '<defs>' + g.d + '</defs><path d="M' + n(b[0] - X1) + ',' + n(b[1] + f) + ' L' + n(a[0] - X0) + ',' + n(a[1]) + ' A' + n(X0) + ',' + n(X0 / 2) + ' 0 0 0 ' + n(a[0] + X0) + ',' + n(a[1]) + ' L' + n(b[0] + X1) + ',' + n(b[1] + f) + ' A' + n(X1) + ',' + n(X1 / 2 + f * .4) + ' 0 0 0 ' + n(b[0] - X1) + ',' + n(b[1] + f) + ' Z" fill="url(#' + g.id + ')"' + rimOf(c.r, X1 < 7 ? 1.25 : 1.7) + '/>';
    s += (f ? el(X1 - f * .15, f * .5, c.t, ' fill-opacity=".45"') : '') + el(X1 - f, 0, c.t, f ? '' : edge(c.r, .6));
    return o.in ? s + el(X1 * .8, .3, o.in) : s;
  }
  // a small round bush
  function bush(x, y, k, c) { c = c || ['#B4CCAE', '#86A583', '#6B8C69']; return [[-4.6, -4.4, 5.2], [4.4, -4, 5], [0, -7.6, 6.4]].map(function (b) { var g = rg(x + (b[0] - 1.8) * k, y + (b[1] - 2.6) * k, b[2] * 1.6 * k, [[0, c[0]], [.55, c[1]], [1, c[2]]]); return '<defs>' + g.d + '</defs><circle cx="' + n(x + b[0] * k) + '" cy="' + n(y + b[1] * k) + '" r="' + n(b[2] * k) + '" fill="url(#' + g.id + ')"/>'; }).join(''); }
  function planter(x, y, u, v, k, z) { var p = Q(x, y, u, v, (z || 0) + 7 * k); return cyl(x, y, u, v, 4.2 * k, z || 0, (z || 0) + 7 * k, { t: '#F2EEE6', l: '#E9E2D6', r: '#BFB4A2' }, { r0: 3.4 * k, in: '#7D6B58' }) + bush(p[0], p[1] + 1, .92 * k); }
  // a flat roof that lies lower than its edge
  function well(x, y, u0, u1, v0, v1, z, dz, R, wall, floor) { var id = newId(), a = ringD(x, y, u0, u1, v0, v1, R, z), g = across([[0, mix(floor, '#6C7C96', .16)], [.5, floor], [1, mix(floor, '#FFFFFF', .4)]]); return '<defs><clipPath id="' + id + '"><path d="' + a + '"/></clipPath>' + g.d + '</defs><path d="' + a + '" fill="' + wall + '"/><g clip-path="url(#' + id + ')"><path d="' + ringD(x, y, u0, u1, v0, v1, R, z - dz) + '" fill="url(#' + g.id + ')"/><path d="' + a + '" fill="none" stroke="#1B2B4D" stroke-opacity=".10" stroke-width="3"/></g>'; }
  // a machine on a roof, with a round fan
  function vent(x, y, u, v, z, w, d, h) { var c = Q(x, y, u + w / 2, v + d / 2, z + h), k = Math.min(w, d) * .36; return shade(x, y, u - 1, u + w + 2, v - 2, v + d + 1, z) + box(x, y, u, u + w, v, v + d, z, z + h, { t: '#FBFAF8', l: '#E9E7E2', r: '#CFCBC3' }, { R: 2, f: .9 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + n(k * 1.414) + '" ry="' + n(k * .707) + '" fill="#C6CCD6"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="' + n(k * .92) + '" ry="' + n(k * .46) + '" fill="#8F9AAF"/><g transform="' + onU(x, y, v, z + h) + '">' + stroke('M' + n(u + 2) + ',' + n(h * .42) + ' H' + n(u + w - 2) + ' M' + n(u + 2) + ',' + n(h * .68) + ' H' + n(u + w - 2), '#A9B0BC', .6, .8) + '</g>'; }
  function shade(x, y, u0, u1, v0, v1, z, k) { return '<path d="' + ringD(x, y, u0, u1, v0, v1, Math.min(8, Math.min(u1 - u0, v1 - v0) * .3), z || 0) + '" transform="translate(1.5 2)" fill="#1B2B4D" fill-opacity="' + (k || .17) + '" filter="url(#soft2)"/>'; }
  // small dark bands at the foot of a wall: it stands on the ground
  function foot(x, y, u0, u1, v0, v1, R, z) { return [1.4, 3, 5, 7.4, 10].map(function (h) { return '<path d="' + strip(x, y, u0, u1, v0, v1, R, z, z + h) + '" fill="#2B3A5C" fill-opacity=".028"/>'; }).join(''); }
  // a fine line round a block, for example between two floors of a house
  function groove(x, y, u0, u1, v0, v1, R, z, c, o) { return stroke('M' + frontD(x, y, u0, u1, v0, v1, R, z), c || '#8A93A6', LW * .8, o || .38) + stroke('M' + frontD(x, y, u0, u1, v0, v1, R, z - .9), '#FFFFFF', LW * .7, .8); }
  // a drawer front with a handle
  function drawer(x, y, w, h, f, o) { o = o || {}; return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(Math.min(1.4, h * .2)) + '" fill="' + f + '"' + edge(mix(f, '#5B6B88', .3), 1.2) + '/>' + (o.v ? stroke('M' + n(o.v) + ',' + n(y + h * .36) + ' v' + n(h * .24), o.c || '#8792A8', 1.1) : stroke('M' + n(x + w / 2 - Math.min(3.4, w * .2)) + ',' + n(y + (o.hy || Math.min(h * .34, 3.2))) + ' h' + n(Math.min(6.8, w * .4)), o.c || '#8792A8', 1.1)); }
  // a shape that is drawn on one side and goes back: along 'u' (profile in v and z) or along 'v' (profile in u and z). c: t top, m the slope to the front, d the shaded end
  function run(x, y, ax, pts, a0, a1, c, R) {
    var P2 = (c = { t: apart(c.t, 5), m: apart(c.m, 10), d: apart(c.d, 20) }, soften(pts, R === undefined ? 3 : R)), P3 = function (p, k) { return ax === 'u' ? Q(x, y, k, p[0], p[1]) : Q(x, y, p[0], k, p[1]); }, s = '', i, near = ax === 'u' ? a1 : a0, far = ax === 'u' ? a0 : a1, cap = ax === 'u' ? c.d : c.m, face2 = ax === 'u' ? c.m : c.d, area = 0;
    P2.forEach(function (p, j) { var q = P2[(j + 1) % P2.length]; area += p[0] * q[1] - q[0] * p[1]; });
    P2.map(function (p, j) { return j; }).sort(function (i, j) { var d = function (k) { return (P2[k][0] + P2[(k + 1) % P2.length][0]) * (ax === 'u' ? -1 : 1); }; return d(i) - d(j); }).forEach(function (j) { var p = P2[j], q = P2[(j + 1) % P2.length], du = q[0] - p[0], dz = q[1] - p[1], L = Math.hypot(du, dz); if (L < 1e-6) return; var nh = dz / L, nz = -du / L; if (area < 0) { nh = -nh; nz = -nz; } var f = ax === 'u' ? -nh : nh; if (f + nz * .8 <= .02 && nz < .05) return; if (f < -.02 && nz < .75) return; var up = Math.max(0, nz), col = mix(face2, c.t, Math.min(1, up * up * 1.05)); if (f < 0) col = mix(c.t, face2, -f * .3); s += '<path d="' + path([P3(p, far), P3(q, far), P3(q, near), P3(p, near)]) + '" fill="' + col + '" stroke="' + col + '" stroke-width=".7" stroke-linejoin="round"/>'; });
    var back = (s.match(/ d="[^"]*"/g) || []).map(function (d) { return d.slice(4, -1); }).join(' ') + ' ' + path(P2.map(function (p) { return P3(p, near); }));
    return '<path d="' + back + '" fill="none" stroke="' + mix(c.d, '#2B3A5C', .42) + '" stroke-width="' + n(LW * 1.8) + '" stroke-linejoin="round" class="iso-rim"/>' + s + '<path d="' + path(P2.map(function (p) { return P3(p, near); })) + '" fill="' + cap + '" stroke="' + mix(cap, '#FFFFFF', .55) + '" stroke-opacity=".8" stroke-width="' + n(LW * .8) + '" stroke-linejoin="round"/>';
  }
  // two thick walls on a floor plate: the same margin on each side, all corners round. The inner sides stay at u = -U and v = V
  // The floor plate of a room, a yard or a street. Its thickness is a fixed share of the size of the floor (the one of WorkRoom),
  // so that a small room and a large hall look the same when each one fills its picture. U, V: half of the floor
  function base(U, V) { return window.PRO.sunk = (U + V) * 14 / 118; }   // PRO.sunk: how far the last base goes below the floor
  // The mark of the object that the page talks about (highlight: true): a bright ring on the ground with a light inside and a soft glow.
  // tag: a shape without its end ('<path d="..."'). A page finds it by the class iso-mark; PRO.MARK has its colours
  var MARK = { line: '#1F6FFF', fill: '#CFE0FF', w: 3 };
  function lit(tag) { return '<g class="iso-mark">' + tag + ' fill="none" stroke="' + MARK.line + '" stroke-opacity=".34" stroke-width="' + MARK.w * 3.2 + '" stroke-linejoin="round" filter="url(#soft2)"/>' + tag + ' fill="' + MARK.fill + '" stroke="' + MARK.line + '" stroke-width="' + MARK.w + '" stroke-linejoin="round" class="iso-ring"/></g>'; }
  function mark(x, y, hu, hv) { return lit('<path d="' + ringD(x, y, -hu, hu, -hv, hv, Math.min(11, hu * .4, hv * .4), 0) + '"'); }
  function shell(x, y, U, V, H, c, o) {
    o = o || {}; var t = o.t || 7, p = o.p === undefined ? (U + V) * 5 / 118 : o.p, e = t * .3, ri = 4, Ro = 9, A = o.left || mix(c.t, c.m, .10), B = o.back || mix(c.t, '#FFFFFF', .42), s = '', k = 1.3;
    var st = arc(-U - t + e, -V + e, e, 225, 270).concat(arc(-U - e, -V + e, e, 270, 360), arc(-U + ri, V - ri, ri, 180, 90), arc(U - e, V + e, e, 270, 360), arc(U - e, V + t - e, e, 0, 45));
    var top = arc(-U - t + e, -V + e, e, 180, 270).concat(arc(-U - e, -V + e, e, 270, 360), arc(-U + ri, V - ri, ri, 180, 90), arc(U - e, V + e, e, 270, 360), arc(U - e, V + t - e, e, 0, 90), arc(-U - t + Ro, V + t - Ro, Ro, 90, 180));
    var X = function (u, v) { return x + u + v; }, E1 = mix(c.m, c.t, .55), E2 = mix(c.d, c.m, .6), sk = [[-U + k, -V + .6]].concat(arc(-U + ri + k, V - ri - k, ri, 180, 90), [[U - 2.4, V - k]]);
    s += box(x, y, -U - t - p, U + p, -V - p, V + t + p, -base(U, V), 0, { t: o.floor || (o.ground === 'wood' ? '#E8D9C3' : '#E9E5DE'), l: o.ground === 'wood' ? '#CDB99C' : '#CFC8BC', r: o.ground === 'wood' ? '#B39D7E' : '#B3AA9B' }, { R: Ro + p, f: 2.6 }) + floor(x, y, U, V, o.ground || 'tile');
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
  // the drop shadow of a whole thing: a wide soft one and a small dark one where it stands
  function shadow(x, y, u0, u1, v0, v1) { if (TRACE) TRACE.push([x / 2 + y + u0, x / 2 + y + u1, x / 2 - y + v0, x / 2 - y + v1]); var a = ringD(x, y, u0, u1, v0, v1, Math.min(10, Math.min(u1 - u0, v1 - v0) * .3), 0), k = Math.max(.25, Math.min(1, (u1 - u0 + v1 - v0) / 90)); return '<path class="iso-shadow" d="' + a + '" transform="translate(' + n(6 * k) + ' ' + n(13 * k) + ')" fill="#1B2B4D" fill-opacity=".21" filter="url(#' + (u1 - u0 + v1 - v0 < 100 ? 'softs' : 'soft') + ')"/><path class="iso-shadow" d="' + a + '" transform="translate(1.6 3.4)" fill="#1B2B4D" fill-opacity=".30" filter="url(#soft2)"/>'; }
  var TRACE = null;   // when it is a list, each shadow writes its place on the ground into it: the outline of an object is measured with that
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
    o = o || {}; var b = 2.2, m = (w - (k + 1) * b) / k, d = lin(0, 0, [[0, '#B9D2EE'], [.62, '#E3EEF9'], [1, '#F7FAFD']], y0, y0 + h), id = newId(), i, X, s = hang(x, y0, w, h + 3, 3) + '<defs>' + d.d + '<clipPath id="' + id + '">';
    for (i = 0; i < k; i++) s += '<rect x="' + n(x + b + i * (m + b)) + '" y="' + n(y0 + b) + '" width="' + n(m) + '" height="' + n(h - 2 * b) + '" rx="1.2"/>';
    s += '</clipPath></defs><rect x="' + x + '" y="' + y0 + '" width="' + w + '" height="' + h + '" rx="2.6" fill="#fff"' + edge('#8F9CB4', 1.2) + '/><g clip-path="url(#' + id + ')"><rect x="' + x + '" y="' + y0 + '" width="' + w + '" height="' + h + '" fill="url(#' + d.id + ')"/>';
    var Y = y0 + h, q = w / 20;
    if (o.green) s += '<path d="M' + x + ',' + Y + ' V' + n(Y - h * .3) + ' q' + n(w * .14) + ',' + n(-h * .22) + ' ' + n(w * .3) + ',' + n(-h * .02) + ' q' + n(w * .16) + ',' + n(-h * .2) + ' ' + n(w * .36) + ',0 q' + n(w * .16) + ',' + n(-h * .14) + ' ' + n(w * .34) + ',' + n(h * .02) + ' V' + Y + ' Z" fill="#BFD3BC"/>';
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
      for (j = 0; j <= 7; j++) { k = j / 7; P1.push([0, 1, 2].map(function (q) { return (1 - k) * (1 - k) * s0[q] + 2 * k * (1 - k) * b[q] + k * k * s1[q]; })); }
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
    phone: { turn: -76, fixed: 1, palm: [[-.5, -.5, 1.4], [1.2, .1, 1.8], [3.4, .2, 2.1]], fingers: [], tips: [[[1.8, 1.4, .6], [1.7, 3, .6], [1.6, 2, .5]], [[3, 1.4, .64], [2.95, 3.25, .62], [2.8, 2, .53]], [[4.2, 1.4, .64], [4.25, 3.25, .62], [4.1, 2, .53]], [[5.3, 1.4, .62], [5.45, 3.05, .6], [5.4, 1.95, .52]]], thumb: [[-.4, -1, .95], [1.8, -2.7, .84], [4.4, -1.9, .64]], thing: 1 }
  };
  function hand(kind, x, y, dx, dy, c, thing) {
    var H = HANDS[kind], g = H.fixed ? H.turn : Math.atan2(dy, dx) * 180 / Math.PI + (H.turn ? H.turn - Math.atan2(dy, dx) * 180 / Math.PI : 0), dk = mix(c, '#6B3E2A', .42), f = function (q, l) { var d = limbShape(q, { bend: 1.6 }); return (l === 0 ? '' : '<path d="' + d + '" fill="none" stroke="' + dk + '" stroke-width=".45" stroke-opacity=".7" stroke-linejoin="round"/>') + '<path d="' + d + '" fill="' + c + '"/>'; };
    var P0 = H.palm, back = f(P0) + H.fingers.map(function (q) { return f(q); }).join('') + (H.tips || []).map(function (q) { return f([q[0], q[1]]); }).join('') + f(H.low ? [P0[0], P0[1], [H.low, P0[2][1], P0[2][2] - .3]] : P0, 0);
    var tr = '<g transform="translate(' + n(x) + ' ' + n(y) + ') rotate(' + n(g) + ')' + (H.thing ? '' : ' scale(.88)') + '">', front = (H.tips || []).map(function (q) { return f([q[1], q[2]]); }).join('') + f(H.thumb) + f([[P0[0][0], P0[0][1] - .1, P0[0][2] - .25], [-.3, -.5, 1.1]], 0);
    if (H.thing && thing) return H.fixed ? tr + back + thing + front + '</g>' : tr + back + '</g>' + thing + tr + front + '</g>';
    return tr + back + front + '</g>';
  }
  // clothes that fit the figure. hatC: the colour of the hat
  function wear(d, c, w) { return '<path d="' + d + '" fill="' + c + '" stroke="' + (far(c) < 12 ? '#8F9CB4' : mix(c, '#2B3A5C', .4)) + '" stroke-width="' + (w || .7) + '" stroke-linejoin="round"/>'; }
  var HATS = {
    chef: function (c) { c = c || '#FFFFFF'; return wear('M-3.9,-75.4 L-4.3,-80 Q-8.6,-81.6 -7.2,-85.2 Q-5.6,-88.2 -2.2,-87.2 Q.6,-90.6 4.4,-88.4 Q8.6,-88.8 9.6,-85.4 Q10.2,-82 7.4,-80.2 L7.2,-75.8 Q1.6,-78 -3.9,-75.4 Z', c) + stroke('M-4.3,-80 Q1.4,-82.2 7.4,-80.2 M-1.2,-82.4 L-1.6,-85 M3.6,-82.6 L4,-85.4', '#A9B4C8', .7); },
    cap: function (c) { c = c || '#2C4273'; return wear('M-5,-75.6 Q-5.2,-83 1.6,-83.2 Q7.8,-83 8.2,-76.8 L13.4,-75.6 Q14.2,-74 12.2,-73.9 L2.4,-74.6 Q-1.6,-75 -5,-75.6 Z', c) + stroke('M-3.4,-79.4 Q-1.4,-81.6 2,-81.7', mix(c, '#FFFFFF', .4), .8, .7); },
    helmet: function (c) { c = c || '#D9A441'; return wear('M-5.4,-75.2 Q-5.4,-84 1.8,-84.2 Q8.6,-84 8.8,-76.4 L12.8,-75.4 Q13.4,-74 11.8,-73.9 L-4.6,-73.9 Q-6,-74 -5.4,-75.2 Z', c) + stroke('M.6,-83.8 Q-1.4,-80 -1.2,-75.4 M4,-83.6 Q3.4,-80 3.8,-75.6', mix(c, '#2B3A5C', .35), .7, .7); },
    nurse: function (c) { return wear('M-3,-77.6 L-4.4,-84.2 Q1.8,-87.2 8,-84.2 L6.8,-77.8 Q2,-80 -3,-77.6 Z', c || '#FFFFFF') + stroke('M1.8,-84.4 V-80.6 M-.1,-82.5 H3.7', '#C2564B', 1.3); },
    top: function (c) { c = c || '#3B4866'; return wear('M-2.8,-78.4 L-3.6,-91 Q1.8,-93.4 7.2,-91 L6.6,-78.4 Z', c) + '<ellipse cx="1.8" cy="-91" rx="5.4" ry="1.7" fill="' + mix(c, '#FFFFFF', .16) + '"/>' + stroke('M-2.7,-80.4 Q1.8,-78.6 6.6,-80.4', '#C2564B', 1.8) + wear('M-7,-77.6 Q-6,-79.2 -2.8,-79 Q1.8,-77.4 6.6,-79 Q9.8,-79.2 10.8,-77.6 Q9,-75.2 1.9,-75.2 Q-5.2,-75.2 -7,-77.6 Z', c); },
    crown: function (c) { c = c || '#E2B155'; return wear('M-3.6,-76.6 L-4.8,-84.6 L-1.4,-81.2 L1.8,-86.4 L5,-81.2 L8.4,-84.6 L7.4,-76.8 Q1.8,-79 -3.6,-76.6 Z', c) + '<circle cx="1.8" cy="-80.2" r="1" fill="#C2564B"/><circle cx="-1.6" cy="-79.4" r=".7" fill="#5E86B8"/><circle cx="5.2" cy="-79.5" r=".7" fill="#5E86B8"/>'; },
    knit: function (c) { c = c || '#C2564B'; return '<circle cx="1.6" cy="-85.4" r="2.6" fill="#F4F6F9" stroke="#8F9CB4" stroke-width=".6"/>' + wear('M-4.2,-77 Q-4,-84 1.8,-84.2 Q7.6,-84 7.9,-77 Z', c) + wear('M-5,-77.6 Q1.8,-79.4 8.6,-77.6 Q9.2,-75.4 8.2,-74.8 Q1.8,-76.8 -4.6,-74.8 Q-5.6,-75.6 -5,-77.6 Z', mix(c, '#FFFFFF', .3)); },
    pirate: function (c) { c = c || '#3B4866'; return wear('M-8.6,-76.6 Q-7.6,-81.4 -3.8,-83 Q-1.6,-88.6 1.8,-88.8 Q5.4,-88.6 7.6,-83 Q11.6,-81.4 12.6,-76.6 Q2,-80.6 -8.6,-76.6 Z', c) + '<circle cx="1.9" cy="-84.2" r="1.8" fill="#fff"/><path d="M-.6,-81.2 L4.4,-83 M4.4,-81.2 L-.6,-83" stroke="#fff" stroke-width=".8" stroke-linecap="round"/>'; },
    straw: function (c) { c = c || '#E0C48C'; return wear('M-3.4,-77.6 Q-3.4,-84.4 1.8,-84.6 Q7,-84.4 7.2,-77.6 Z', c) + stroke('M-3.2,-78.6 Q1.8,-76.8 7,-78.6', '#A9764B', 1.5) + wear('M-9.4,-76.4 Q-7.4,-79 -3.4,-78 Q1.8,-76 7.2,-78 Q11.2,-79 13.2,-76.4 Q10,-73.6 1.9,-73.8 Q-6.2,-73.6 -9.4,-76.4 Z', c); },
    party: function (c) { c = c || '#7E9CD0'; return wear('M-3.2,-76.6 L2.4,-90 L7,-76.9 Q2,-79 -3.2,-76.6 Z', c) + '<circle cx="2.4" cy="-90" r="1.7" fill="#E2B155"/>' + stroke('M-1.4,-80.4 L4.6,-83.6 M-2.2,-78 L6.2,-80.6', mix(c, '#FFFFFF', .6), .9); }
  };
  function apron(c) { c = typeof c === 'string' ? c : '#FFFFFF'; var e = far(c) < 12 ? '#8F9CB4' : mix(c, '#2B3A5C', .4); return '<path d="M-2.4,-56 L-1.6,-62.6 M5.4,-56 L4.8,-62.6" stroke="' + e + '" stroke-width="1.4" stroke-linecap="round"/><path d="M-2.2,-56.4 H5.4 Q6.2,-56.4 6.3,-55.6 L6.8,-48.4 Q7.2,-45.8 8.2,-45 L8.5,-27.6 Q8.5,-26.4 7.2,-26 Q.6,-24.6 -6.4,-26 Q-7.6,-26.4 -7.6,-27.6 L-7.4,-45 Q-4,-46 -3.4,-48.4 L-3,-55.6 Q-3,-56.4 -2.2,-56.4 Z" fill="' + c + '" stroke="' + e + '" stroke-opacity=".7" stroke-width=".6"/>' + stroke('M-7.4,-44.6 Q.6,-43.2 8.2,-44.6', e, .7, .55) + stroke('M-1.4,-39.6 H5.8 V-35 Q5.8,-33.4 4.2,-33.4 H.2 Q-1.4,-33.4 -1.4,-35 Z', e, .6, .5); }
  function scarf(c) { c = typeof c === 'string' ? c : '#C2564B'; return wear('M3.2,-61 L6.8,-61.4 L7.4,-49.6 L3.6,-49.4 Z', mix(c, '#2B3A5C', .12)) + wear('M-4,-64.6 Q1.6,-61.4 6.8,-64.6 Q8.2,-62.2 7.2,-60.4 Q1.6,-57.4 -4.2,-60.4 Q-5.2,-62.6 -4,-64.6 Z', c); }
  // the hair. back: what hangs behind the neck; f: the hair on the head; l: a few lines of light in it; ear 0: the hair covers the ear
  var TIGHT = 'M-2.6,-69.3 Q-4.5,-71 -4.8,-74.6 Q-4.9,-81 1.3,-81.2 Q7.3,-81.2 7,-75.6 Q6.2,-78 4,-78.2 Q1,-77.8 -.5,-75.6 Q-.7,-74.2 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Q-3.1,-70.8 -2.6,-69.3 Z', SWEEP = 'M-2.9,-79.2 Q.4,-80.8 4.2,-80.2 M-3.8,-76.8 Q-1.6,-79 1.8,-79.4';
  var CUTS = {
    short: { f: 'M-2.6,-69.3 Q-4.6,-71 -5,-74.8 Q-5.3,-81 .8,-81.8 Q4.6,-83 7,-80.8 Q8.4,-78.8 7,-75.2 Q6.7,-76.8 5.6,-77.5 Q2.6,-76.2 -.5,-77.1 Q-.4,-74.8 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Q-3.1,-70.8 -2.6,-69.3 Z', l: 'M-2.8,-78.6 Q.8,-81 5.8,-80.4 M-1.6,-77.9 Q2,-79 6.2,-78.4' },
    crop: { f: 'M-2.6,-69.8 Q-4.2,-71.4 -4.5,-74.8 Q-4.4,-80.5 1.4,-80.8 Q6.9,-80.7 6.9,-76 Q5.8,-77.6 3.6,-77.8 Q.8,-77.8 -.5,-76.6 Q-.5,-74.6 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Z', l: 'M-1.8,-79 Q1.2,-80.2 4.4,-79.5' },
    curly: { f: 'M-2.4,-69.4 Q-4.2,-69.6 -4.4,-71.4 Q-6.4,-72.4 -5.6,-74.6 Q-7,-76.6 -5.2,-78.2 Q-5.4,-80.6 -2.8,-81 Q-1.8,-83.4 .8,-82.6 Q2.8,-84.4 4.8,-82.6 Q7.2,-83 7.7,-80.6 Q9.4,-79.2 8,-77.4 Q8,-75.8 6.8,-75.2 Q5.8,-77.2 4.4,-76.6 Q3,-78 1.8,-76.8 Q.4,-77.6 -.5,-76 Q-.4,-74.4 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Q-2.9,-70.8 -2.4,-69.4 Z', l: 'M-4,-77.4 q.6,-1.8 2.4,-1.4 M-.8,-80 q1,-1.6 2.8,-.8 M3.6,-80.2 q1.4,-1.2 2.8,.2 M.8,-78 q1.2,-1 2.4,0' },
    afro: { f: 'M-2.2,-69.4 Q-5.6,-69 -6.8,-72.2 Q-9,-74.6 -7.8,-78 Q-7.6,-82.4 -3.6,-84 Q-.4,-86.8 3.6,-85.6 Q8,-85.4 9.4,-81.4 Q10.6,-78 8,-75 Q6.8,-77.6 4,-77.4 Q1,-77.6 -.5,-76 Q-.5,-74.4 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Q-2.9,-70.6 -2.2,-69.4 Z', l: 'M-5.6,-78.4 q.8,-2.8 3.2,-3.4 M-.4,-83.4 q2.4,-1 4.6,0 M5.6,-81.8 q1.6,1 1.8,2.6' },
    bob: { ear: 0, back: 'M-4.6,-77 Q-7,-70 -5.8,-64.6 Q-2.6,-62.6 .4,-64.4 L0,-72 Z M5,-70 Q7.6,-68 6.6,-64.8 Q5.4,-64 4.4,-65 Z', f: 'M-.7,-65 Q-4.4,-63.6 -5.6,-66 Q-6.4,-71 -5.3,-75.6 Q-4.6,-81.6 1.5,-81.8 Q8,-81.6 7.7,-74.4 Q7.6,-71 7,-68.6 Q6.8,-73 6.2,-75.4 Q4.8,-77 3.6,-78.4 Q2.6,-75.6 -.3,-74 Q-1.4,-69.6 -.7,-65 Z', l: 'M-3.4,-77 Q-1.4,-80 2.6,-80.4 M-4.2,-74 Q-4.8,-70 -4.2,-66.4 M-2.6,-73.8 Q-3,-70 -2.5,-66.4' },
    long: { ear: 0, back: 'M-4.6,-77 Q-8.6,-69 -7.4,-61 Q-8.6,-57.4 -6.8,-54.6 Q-3.6,-52.8 -.8,-55.2 Q1.2,-61 0,-72 Z M5.2,-70 Q8,-66.4 7,-61.4 Q6,-60 4.6,-61.6 Z', f: 'M-1.3,-64.6 Q-3.8,-62 -5.8,-63.2 Q-6.4,-70 -5.3,-75.6 Q-4.6,-81.6 1.5,-81.8 Q8,-81.6 7.7,-74.4 Q7.7,-71 7.1,-68.4 Q6.8,-73 6.2,-75.4 Q4.8,-77 3.6,-78.4 Q2.6,-75.6 -.3,-74 Q-1.5,-69.6 -1.3,-64.6 Z', l: 'M-3.4,-77 Q-1.4,-80 2.6,-80.4 M-4.2,-74 Q-5,-69 -4.4,-64.6 M-2.6,-73.8 Q-3.2,-69.4 -2.8,-65', bl: 'M-6.2,-62.4 Q-6.9,-58.6 -5.4,-55.8 M-4,-62 Q-4.8,-58.4 -3.4,-55.4' },
    pony: { f: TIGHT, l: SWEEP, back: 'M-3.6,-78.8 Q-9.4,-80 -9.8,-72.4 Q-10,-66.4 -7.4,-61.8 Q-6.4,-61.4 -6,-62.6 Q-5.8,-66.6 -5.8,-69.8 Q-5.6,-73.6 -3.6,-75 Z', bl: 'M-7.8,-75.6 Q-8.6,-69.4 -7,-64.4' },
    bun: { f: TIGHT, l: SWEEP, back: 'M-7.9,-79.4 a3.5,3.5 0 1 1 7,0 a3.5,3.5 0 1 1 -7,0 Z', bl: 'M-6.6,-80.6 q1,-1.5 2.8,-1.2' },
    bald: { f: 'M-2.6,-69.3 Q-4.7,-70.8 -4.7,-74.4 Q-4.4,-76.4 -2.6,-76.2 Q-.8,-75.6 -1.1,-73.2 Q-2.4,-73.7 -2.9,-72.5 Q-3.1,-70.8 -2.6,-69.3 Z', l: '' }
  };
  var ROUND = ' transform="matrix(1.27 0 0 1.12 -.43 7.74)"';   // rounder: 1.27 wide and 1.12 high, from the chin (1.6, -64.5)
  // the head, turned a little to the viewer. c: skin, sd (its shade), hair; cut: one of CUTS. o.mood: gentle (default) | happy | sad | wow
  function head(o, c, G) {
    var skin = c.skin, sd = c.sd, hair = c.hair, k = CUTS[c.cut], li = function (d, f, w, op) { return '<path d="' + d + '" fill="none" stroke="' + f + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (op ? ' stroke-opacity="' + op + '"' : '') + '/>'; };
    var gS = G(-4, 7, [[0, mix(skin, sd, .8)], [.4, skin], [1, mix(skin, '#FFFFFF', .16)]]), eye = '#2A2422', lineS = mix(sd, '#6B3426', .4), brow = far(hair) < 45 ? mix(hair, '#5B5550', .5) : mix(hair, '#2A2422', .25), m = o.mood || 'gentle', s;
    s = '<g' + ROUND + '><path d="M-4.3,-74.4 Q-4.1,-80.7 1.4,-80.7 Q7,-80.6 7,-75 L7,-71.2 Q6.9,-68.2 5.4,-66.4 Q4,-64.8 2.2,-64.8 Q-.2,-64.9 -1.6,-67.6 L-2.6,-69.6 Q-4.2,-71.2 -4.3,-74.4 Z" fill="' + gS + '"/>' + (o.beard ? '<path d="M-1.9,-72.4 Q-2.4,-63.8 2.4,-63.6 Q6.9,-63.8 7,-70.2 Q6,-69.8 4.4,-69.8 Q2,-70 1,-68.6 Q-.5,-69.6 -.6,-72.6 Z" fill="' + hair + '"/>' : '') + '</g>';
    if (!o.beard) s += '<circle cx=".7" cy="-69.6" r="2.1" fill="#DB6F5C" fill-opacity=".05"/><circle cx=".7" cy="-69.6" r="1.45" fill="#DB6F5C" fill-opacity=".07"/><ellipse cx="7.4" cy="-69.8" rx=".8" ry="1.3" fill="#DB6F5C" fill-opacity=".08"/>';
    // the mouth
    if (m === 'happy') s += '<path d="M2.2,-69 Q4.4,-68.1 6.7,-69.1 Q6.3,-66.5 4.5,-66.4 Q2.7,-66.5 2.2,-69 Z" fill="' + mix(skin, '#8A3A34', .6) + '"/><path d="M2.6,-68.72 Q4.4,-68 6.35,-68.82 Q5.95,-67 4.5,-66.88 Q3.02,-67 2.6,-68.72 Z" fill="#fff"/>' + li('M2.2,-69 Q4.4,-68.1 6.7,-69.1', mix(lineS, '#8A3A34', .4), .42) + li('M1.8,-69.5 q0,.5 .5,.6', lineS, .42, .6);
    else if (m === 'sad') s += li('M2.8,-66.9 Q4.4,-68.4 6.2,-67.2', mix(lineS, '#A8483C', .3), .7); else if (m === 'wow') s += '<ellipse cx="4.6" cy="-67.4" rx="1" ry="1.25" fill="#8E3F38"/>'; else s += li('M3.05,-68.15 Q4.5,-67.1 6.05,-68.25', mix(lineS, '#A8483C', .28), .55) + li('M3.9,-66.6 Q4.5,-66.35 5.1,-66.65', lineS, .4, .3);
    s += li('M4.95,-71.6 Q5.9,-70.5 5.35,-70.15 Q4.9,-69.9 4.4,-70.15', lineS, .5, .65);
    // the eyes and the brows; a happy eye has a small line below it
    [[2.5, .8, .96, .25, 1.35], [6.6, .64, .92, .2, 1.05]].forEach(function (q) { s += '<ellipse cx="' + q[0] + '" cy="-72.6" rx="' + q[1] + '" ry="' + q[2] + '" fill="' + eye + '"/><circle cx="' + n(q[0] + .26) + '" cy="-72.95" r="' + q[3] + '" fill="#fff"/>' + li('M' + n(q[0] - q[4]) + ',-73.05 Q' + n(q[0] - .1) + ',-74.15 ' + n(q[0] + q[4]) + ',-73.2', mix(lineS, eye, .55), .42); });
    s += m === 'sad' ? li('M1.1,-75 Q2.2,-75.9 3.7,-75.9', brow, .7) + li('M5.9,-76 Q7,-75.9 7.8,-75.3', brow, .62) : m === 'wow' ? li('M1.1,-76.2 Q2.4,-77.3 3.9,-76.6', brow, .7) + li('M5.9,-76.7 Q6.9,-77.3 7.8,-76.6', brow, .62) : li('M1.2,-75.2 Q2.4,-76 3.8,-75.6', brow, .7) + li('M5.8,-75.7 Q6.8,-76.1 7.7,-75.5', brow, .62);
    if (k.ear !== 0) s += '<path d="M-1.6,-74.2 Q-4.3,-75.2 -4.4,-72.4 Q-4.2,-69.8 -2.6,-69.7 Q-1.2,-70 -1.6,-74.2 Z" fill="' + mix(skin, sd, .45) + '"/>' + li('M-2.4,-73.2 Q-3.5,-72.8 -2.9,-71.2', lineS, .5, .6);
    s += '<g' + ROUND + '><path d="' + k.f + '" fill="' + G(-5.4, 7.4, [[0, mix(hair, '#14100E', .28)], [.55, hair], [1, mix(hair, '#FFFFFF', .10)]]) + '"' + (c.cut === 'crop' ? ' fill-opacity=".94"' : '') + '/>' + (k.l ? li(k.l, mix(hair, '#FFFFFF', .42), .5, .55) : '') + (c.cut === 'bald' ? li('M.8,-79 Q3.2,-79.4 5,-77.8', '#FFFFFF', .8, .4) : '') + '</g>';
    return s;
  }
  // what lies on the upper body. w: jumper | shirt | hoodie | blazer | cardigan | tee | dress | coat. c: its colour, d: its shade, skin
  var WEARS = ['jumper', 'shirt', 'hoodie', 'blazer', 'cardigan', 'tee', 'dress'];
  function clothes(w, c, d, skin, o) {
    var pale = far(c) < 24, ln = pale ? '#8F9CB4' : mix(d, '#1F2A44', .34), up = mix(c, '#FFFFFF', pale ? .5 : .16), low = mix(c, d, .75), s = '';
    var li = function (a, w2, op, col) { return '<path d="' + a + '" fill="none" stroke="' + (col || ln) + '" stroke-width="' + w2 + '" stroke-linecap="round" stroke-linejoin="round" stroke-opacity="' + (op || .5) + '"/>'; }, sh = function (a, f, e) { return '<path d="' + a + '" fill="' + f + '"' + (e === 0 ? '' : ' stroke="' + (e || ln) + '" stroke-opacity=".6" stroke-width=".45" stroke-linejoin="round"') + '/>'; };
    var rib = function (y0) { var i, a = ''; for (i = -6; i <= 7; i += 1.45) a += 'M' + n(i) + ',' + n(y0 + .9 - Math.abs(i - .4) * .1) + ' v2.3 '; return sh('M-7.5,' + n(y0 - .4) + ' Q.2,' + n(y0 + 1) + ' 8.1,' + n(y0 - .4) + ' V' + n(y0 + 2.2) + ' Q8,' + n(y0 + 3.5) + ' 6.5,' + n(y0 + 3.8) + ' Q.2,' + n(y0 + 4.7) + ' -5.9,' + n(y0 + 3.8) + ' Q-7.4,' + n(y0 + 3.5) + ' -7.5,' + n(y0 + 2.2) + ' Z', low, 0) + li('M-7.5,' + n(y0 - .4) + ' Q.2,' + n(y0 + 1) + ' 8.1,' + n(y0 - .4), .5, .5) + li(a, .35, .28); };
    var folds = li('M-3.6,-41.6 Q-1.4,-40.2 1.6,-40.2', .55, .26) + li('M7.2,-46.4 Q5.6,-44.4 3.6,-43.8', .55, .26), dots = function (l, f) { return l.map(function (q) { return '<circle cx="' + q[0] + '" cy="' + q[1] + '" r=".5" fill="' + (f || up) + '" stroke="' + ln + '" stroke-width=".25"/>'; }).join(''); };
    var neck = sh('M-2.2,-63.2 Q1.5,-58.4 5.2,-63.2 L4.6,-65 H-1.8 Z', mix(skin, '#7A4A34', .12), 0), collar = function (f, e) { return sh('M-2,-63.6 L2.6,-57.6 L.2,-55.5 L-3.9,-61.9 Z', f, e) + sh('M5.3,-63.6 L2.7,-57.6 L4.8,-55.8 L7.2,-62 Z', f, e); }, inner = sh('M-1.9,-63.2 L5.2,-63.2 L2.7,-55.6 Z', '#E3E8F0', 0);
    if (w === 'shirt') return s + folds + sh('M1.7,-57.4 L3.7,-57.4 L4.3,-34.5 L2.3,-34.3 Z', up, 0) + li('M1.7,-57.4 L2.3,-34.3 M3.7,-57.4 L4.3,-34.5', .4, .5) + dots([[2.8, -53.4], [2.9, -48.8], [3.05, -44.2], [3.2, -39.6]], '#FFFFFF') + sh('M-5.4,-53.6 H-.6 V-49.4 L-3,-48.2 L-5.4,-49.4 Z', mix(c, d, .22)) + li('M-5.4,-52.4 H-.6', .4, .45) + inner + collar(mix(c, '#FFFFFF', pale ? .6 : .3));
    if (w === 'hoodie') return s + folds + rib(-38.4) + sh('M-3.4,-46.4 Q1.2,-45.4 5.8,-46.4 L7.4,-40.6 Q7.4,-39.4 6.4,-39.2 Q.6,-38.2 -5,-39.2 Q-6,-39.4 -5.8,-40.6 Z', mix(c, d, .3)) + li('M-3.4,-46.2 L-5.6,-40.8 M5.8,-46.2 L7.2,-40.8', .5, .4) + sh('M-2.6,-63.6 Q1.6,-60.4 5.6,-63.6 L4.4,-58 Q2.6,-56.2 .4,-57.4 Z', '#F1F4F8', 0) + sh('M-2.4,-65 Q-6.8,-64.4 -6.7,-60.6 Q-4.6,-56.4 2.2,-54.8 Q7.4,-56.6 8,-60.8 Q7.6,-64 5.2,-64.8 Q5.8,-61.4 2.4,-58.4 Q-2.4,-60.4 -2.4,-65 Z', mix(c, '#FFFFFF', pale ? .4 : .08)) + li('M-4.6,-62.4 Q-3.4,-58.6 1.8,-56.8', .5, .35) + li('M.6,-56.2 L.2,-50.4 M3.9,-56.2 L4.2,-51', .7, .95, '#F4F6F9') + li('M.2,-50.6 v.5 M4.2,-51.2 v.5', .9, 1, '#C9D0DC');
    if (w === 'blazer') return s + sh('M-1.9,-63.2 L5.4,-63.2 L2.9,-47.4 Z', '#F4F6FA', 0) + (o.tie ? sh('M1.6,-58.6 L3.8,-58.6 L3.4,-56.8 L4.1,-50.6 L2.9,-47.8 L1.7,-50.6 L2.1,-56.8 Z', o.tie === 1 ? '#B4544A' : o.tie) : dots([[2.7, -55], [2.8, -51.4]], '#C9D0DC')) + collar('#FFFFFF', '#A9B4C8') + sh('M-3.4,-62.6 L-6,-57.4 L-3.6,-56.6 L-4.4,-54.8 L2.8,-46.8 L3,-50 Z', mix(c, '#FFFFFF', pale ? .5 : .11)) + sh('M6.4,-62.6 L8,-58 L6.4,-56.8 L6.8,-55 L2.8,-46.8 L3,-50 Z', mix(c, '#FFFFFF', pale ? .6 : .2)) + li('M2.8,-46.8 L3.3,-34.3', .6, .6) + dots([[4.1, -44.6], [4.2, -41]], ln) + li('M-6,-42.6 h4.6 M5,-41.6 L7.6,-42', .7, .5) + (o.tie ? sh('M-5.4,-51.4 L-4.4,-53.4 L-3.4,-51.9 L-2.2,-53 L-1.8,-51.2 Z', '#F4F6FA') : '') + li('M-5.8,-51 h4.4', .6, .5);
    if (w === 'cardigan') return s + sh('M-2.4,-63.2 L5.4,-63.2 Q5,-52 3.4,-47.6 Q-1,-52 -2.4,-63.2 Z', '#F3F5F9', 0) + neck + li('M-2.3,-63 Q1.5,-58.2 5.3,-63', .6, .5, '#A9B4C8') + rib(-38.4) + '<path d="M-3.4,-62.6 Q-1.6,-52.2 3,-47 L3.4,-34.6 M5.9,-62.8 Q5.4,-52 3,-47" fill="none" stroke="' + mix(c, '#FFFFFF', pale ? .5 : .2) + '" stroke-width="1.7" stroke-linejoin="round"/>' + li('M-4.2,-62.2 Q-2.4,-52 2.1,-46.6 L2.5,-34.4 M3.9,-46.8 L4.3,-34.6', .4, .5) + dots([[3.1, -45.6], [3.2, -42], [3.35, -38.4]], '#FFFFFF') + li('M-5.8,-43.6 h4.2', .6, .4);
    if (w === 'tee') return s + folds + neck + li('M-1.9,-62.3 Q1.5,-57.9 4.9,-62.3', .9, .9, mix(c, d, .55)) + li('M-7.4,-36 Q.2,-34.4 7.9,-36', .4, .5);
    if (w === 'dress') return s + neck + li('M-1.9,-62.3 Q1.5,-57.9 4.9,-62.3', .7, .8, up);
    return s + folds + rib(-38.4) + inner + collar('#FFFFFF', '#A9B4C8') + li('M-3.6,-60.6 L.1,-54.8 L2.6,-52.7 L5,-55 L7,-60.4', .9, .55, mix(c, d, .9)) + li('M-3.7,-59.6 L-.3,-54.2 L2.6,-51.8 L5.4,-54.5 L7,-59', .35, .4);
  }
  // What a person holds or wears is drawn on the grid of the body, and moves with it: the far hand is at (15.6, -49.4) when it holds a thing,
  // the near hand at (-6.7, -34). o.thing: in the far hand; o.over: on the body, below the near arm; o.on: in front of all; o.behind: behind the person;
  // o.glasses: 1, or 'sun' for dark ones. o.patch: a dark patch over one eye. o.hatS: the size of the hat, for example .7
  // o.face: on the face, with the eyes at (2.5, -72.6) and (6.6, -72.6). PRO.hand(X, Y): a point of this grid, measured from the feet of a person who stands.
  function grip(X, Y) { return [X * 1.113, (Y * .92 + 4.04) * 1.06]; }
  // the same picture in fewer letters, because a room can have ten people: a line and a fill of the same shape become one element, and the points are written as steps from the point before
  function short(s) {
    s = s.replace(/<path d="([^"]+)" fill="none"( stroke="[^>]*?)\/><path d="\1" fill="([^"]+)"\/>/g, '<path d="$1" fill="$3"$2 paint-order="stroke"/>');
    return s.replace(/ d="([^"]+)"/g, function (all, d) {
      if (/[a-zHVST]/.test(d.replace(/e-?\d/g, ''))) return all;   // it has steps already
      var X = 0, Y = 0, out = '', last = '', bad = 0, f = function (v) { return String(Math.round(v * 100) / 100).replace(/^(-?)0\./, '$1.'); }, put = function (c, a) { var t = ''; a.forEach(function (v, i) { v = f(v); t += (i && v[0] !== '-' ? ' ' : '') + v; }); out += c === last ? (t[0] === '-' ? '' : ' ') + t : c + t; last = c; };
      (d.match(/[A-Z][^A-Z]*/g) || []).forEach(function (q) {
        var c = q[0], a = (q.slice(1).match(/-?(?:\d+\.?\d*|\.\d+)/g) || []).map(Number), k = { M: 2, L: 2, Q: 4, C: 6, A: 7, Z: 0 }[c], i, b;
        if (c === 'Z') { out += 'z'; last = 'z'; X = put.x; Y = put.y; return; }
        if (!k || a.length % k || !a.length) { bad = 1; return; }
        for (i = 0; i < a.length; i += k) {
          b = a.slice(i, i + k);
          if (c === 'M' && !i) { put('M', b); put.x = b[0]; put.y = b[1]; last = 'M'; }
          else if (c === 'A') put('a', [b[0], b[1], b[2], b[3], b[4], b[5] - X, b[6] - Y]);
          else put(c === 'M' ? 'l' : c.toLowerCase(), b.map(function (v, j) { return v - (j % 2 ? Y : X); }));
          X = b[k - 2]; Y = b[k - 1];
        }
      });
      return bad ? all : ' d="' + out + '"';
    });
  }
  function Figure(x, y, o) {
    var top = o.top || '#5B7195', dk = o.topD || '#4A5E80', pants = o.pants || '#36425C', pd = o.pantsD || '#2B3650', skin = o.skin || '#C99B7C', sd = o.skinD || '#B28467', hair = o.hair || '#3A2F2B', p = o.pose || 'stand', s = '', defs = '', W1 = o.wears || (o.shorts ? 'tee' : 'jumper'), bare = W1 === 'dress' && !o.sit, SPORT = o.shoes ? o.shoes === 'white' : o.shorts || W1 === 'hoodie' || W1 === 'tee' || W1 === 'cardigan', turn = !o.shorts && !bare && (W1 === 'hoodie' || W1 === 'tee' || W1 === 'shirt');
    var G = function (x0, x1, l) { var g = lin(x0, x1, l); defs += g.d; return 'url(#' + g.id + ')'; };
    var limb = function (d, c, w, op) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (op ? ' stroke-opacity="' + op + '"' : '') + '/>'; };
    var cloth = o.coat ? '#F1F5FA' : top, clothD = o.coat ? '#C3CEDE' : dk, gT = G(-9, 9, [[0, mix(clothD, '#1F2A44', o.coat ? 0 : .10)], [.42, mix(clothD, cloth, .78)], [1, mix(cloth, '#FFFFFF', .10)]]), gP = G(-7, 8, [[0, pd], [.55, pants], [1, mix(pants, '#FFFFFF', .10)]]), gS = G(-3, 7, [[0, sd], [.5, skin], [1, mix(skin, '#FFFFFF', .16)]]), sole = '#E4DFD6', shoe = SPORT ? '#F1F3F7' : bare ? mix(top, '#1F2A44', .5) : o.shoeC || '#2B3144';
    var fillp = function (d, c, line) { return (line ? '<path d="' + d + '" fill="none" stroke="' + line + '" stroke-width=".8" stroke-opacity=".6" stroke-linejoin="round"/>' : '') + '<path d="' + d + '" fill="' + c + '"/>'; }, ink = '#1F2A44';
    // a shoe: heel, instep, a round toe, a thin light sole; (fx, fy) is the back of the heel at the top
    var foot1 = function (fx, fy, k) {
      var c = k ? mix(shoe, SPORT ? '#5B6B88' : '#000000', .2) : shoe, e = SPORT ? '#8F9CB4' : mix(shoe, '#000000', .3), t = function (d, col, w) { return '<path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
      return '<g transform="translate(' + n(fx) + ' ' + n(fy) + ')"><path d="M.2,-.9 Q3,-.1 5.8,-.9 Q7,1.1 9.6,1.7 Q12.2,2.2 12.3,3.9 Q12.3,4.6 11.6,4.6 H.4 Q-.4,4.6 -.4,3.8 Q-.4,1.4 .2,-.9 Z" fill="' + c + '" stroke="' + e + '" stroke-width=".5"/>'
        + (bare ? '' : SPORT ? '<path d="M2.4,3.7 L4.2,1.2 L5.8,1.2 L4.6,3.7 Z" fill="' + mix(top, '#FFFFFF', .12) + '"/>' + t('M9.4,2 Q9,3 9.2,3.8', e, .4) : t('M9.2,1.8 Q8.6,2.8 8.9,4', mix(shoe, '#FFFFFF', .22), .45)) + (bare ? '' : t('M4.9,1 L6.3,.3 M5.8,1.9 L7.3,1.1', SPORT ? '#8F9CB4' : mix(shoe, '#FFFFFF', .42), .5))
        + '<path d="M-.5,3.9 H12.3 Q12.6,5.3 11.6,5.3 H.3 Q-.6,5.3 -.5,3.9 Z" fill="' + (SPORT ? '#FFFFFF' : bare ? mix(shoe, '#000000', .3) : sole) + '" stroke="' + e + '" stroke-width=".4"/></g>';
    };
    // a foot points the way that the body looks: to the right and a little down
    var shoeAt = function (ax, ay, far2, g) { return '<g transform="translate(' + n(ax) + ' ' + n(ay) + ') rotate(' + (g === undefined ? 11 : g) + ') translate(-2.9 -.6)">' + foot1(0, 0, far2) + '</g>'; };
    var L1 = function (J, f, far2) { return fillp(limbShape(J, { bend: 7, flat: 1 }), f, mix(pd, ink, far2 ? .35 : .2)); };
    if (!o.sit) {
      s += '<ellipse class="iso-shadow" cx="2.4" cy="-.4" rx="13.6" ry="5.4" fill="#1B2B4D" fill-opacity=".26" filter="url(#soft2)"/>';
      var fold = function (d, op) { return limb(d, mix(pants, '#000000', .34), .5, op || .42); }, light = function (d) { return limb(d, mix(pants, '#FFFFFF', .3), .5, .26); }, hem = function (cx, cy, w, far2, g) { return turn ? '<rect x="' + n(cx - w) + '" y="' + n(cy - 2.6) + '" width="' + n(2 * w) + '" height="2.8" rx=".8" transform="rotate(' + (g || 0) + ' ' + n(cx) + ' ' + n(cy) + ')" fill="' + mix(far2 ? pd : pants, '#FFFFFF', far2 ? .16 : .26) + '" stroke="' + mix(pd, ink, .3) + '" stroke-width=".35"/>' : ''; }, shin = function (J, f) { return fillp(limbShape(J), f); };
      if (bare || o.shorts) {
        s += p === 'walk' ? shoeAt(-7.4, -6.6, 1, 34) + shin([[2.8, -25, 2.9], [.6, -16.6, 2.3], [-3.4, -11.6, 2.3], [-7, -6.8, 1.45]], sd) + shoeAt(4.6, -3.2, 0) + shin([[-1, -25, 3], [2.8, -16.8, 2.45], [4, -11, 2.5], [4.6, -3.2, 1.55]], gS)
          : shoeAt(4.4, -5.2, 1) + shin([[3.3, -25, 2.9], [4.3, -16.8, 2.3], [4.5, -11.4, 2.4], [4.4, -5.4, 1.5]], sd) + shoeAt(-2.9, -2.6, 0) + shin([[-2.6, -25, 3], [-2.9, -16.4, 2.4], [-2.8, -10.8, 2.6], [-2.9, -2.8, 1.6]], gS);
        if (o.shorts) s += p === 'walk' ? L1([[3, -31, 4.4], [.8, -17.4, 3.9]], pd, 1) + L1([[-2.2, -31, 4.8], [2.6, -17.2, 4.1]], gP) : L1([[3.2, -31, 4.4], [4.4, -17.8, 3.9]], pd, 1) + L1([[-2.4, -31, 4.8], [-3, -17, 4.1]], gP);
      }
      else if (p === 'walk') s += shoeAt(-8, -6.4, 1, 34) + L1([[3, -31, 4.3], [1.6, -17, 3.5], [-7.4, -6.6, 2.7]], pd, 1) + hem(-7.4, -6.6, 2.9, 1, 52) + shoeAt(5, -3, 0) + L1([[-1.8, -31, 4.8], [3.8, -17.4, 3.7], [4.8, -3, 2.9]], gP) + hem(4.8, -3, 3.1, 0, 4) + fold('M6.4,-18.6 Q4.6,-17.4 1.8,-18') + light('M1.2,-27 Q5,-20 5.6,-15 L6,-6');
      else s += shoeAt(4.6, -5, 1) + L1([[3.1, -31, 4.4], [4.7, -17.6, 3.4], [4.5, -4.8, 2.7]], pd, 1) + hem(4.5, -4.8, 2.9, 1) + shoeAt(-2.9, -2.4, 0) + L1([[-2.4, -31, 4.9], [-2.6, -16.8, 3.7], [-2.9, -2.4, 2.9]], gP) + hem(-2.9, -2.4, 3.1) + fold('M.6,-17.6 Q-1.4,-16.4 -4,-17 M.7,-15.4 Q-.4,-14.7 -2,-14.9') + fold('M-5.2,-5.6 Q-3.6,-4.7 -1.2,-5.2') + light('M-.9,-26.4 L-1.1,-6');
    }
    // a person who sits: the thighs go forward, the feet stand on the floor at y = -14; the near leg comes after the body
    if (o.sit === 'legs') s += shoeAt(16.4, -17.6, 1) + L1([[2.6, -38.6, 4.4], [16.2, -36, 3.7], [16.4, -17.4, 2.7]], pd, 1);
    // the upper body is drawn on a grid with the hip at 37. It gets a little shorter and wider, and it comes down to the hip at 30
    var BODY = '<g transform="matrix(1.05 0 0 .92 0 -2.96)">', HEAD = o.child ? '<g transform="matrix(1.36 0 0 1.36 -.8 24.1)">' : '<g transform="matrix(1.08 0 0 1.08 -.13 7.3)">';
    s += '<g transform="translate(0 ' + (o.sit ? 0 : 7) + ')">' + BODY + (o.behind || '');
    var lap = o.sit === 'legs' && p === 'stand';
    // both arms start in the shoulders. The far one (on the right) does the action and lies behind the chest; the near one lies in front of the body
    var kind = o.hand ? o.hand : o.thing ? 'pinch' : p === 'phone' ? 'phone' : o.slip && (p === 'carry' || p === 'walk') ? 'pinch' : { carry: 'open', walk: 'rest', type: 'type', hold: 'fist', raise: 'wave', throw: 'wave' }[p] || 'rest';
    var FAR = { stand: [[7.1, -57.5], [9.3, -46.8], [9.5, -36.8]], carry: [[7.1, -57.5], [9.1, -46.3], [16.4, -48.4]], phone: [[7.1, -57.5], [9.6, -46.4], [15, -52.8]], type: [[7.1, -57.5], [8.8, -46.8], [13.6, -42.8]], hold: [[7.1, -57.5], [11, -48], [14.2, -57.4]], raise: [[7, -57.9], [12.6, -67], [14.6, -77.2]], throw: [[7, -57.9], [12.6, -67], [14.2, -77.6]], walk: [[7.1, -57.5], [10.4, -47.2], [14, -38.8]] }, NEAR = { stand: [[-5.3, -57.3], [-7.7, -46.6], [-6.7, -36.8]], walk: [[-5.3, -57.3], [-9.2, -47.4], [-10.8, -37.6]], throw: [[-5.2, -57.8], [-7.6, -69], [5.4, -80.4]] };
    if (lap) { FAR.stand = [[7.1, -57.5], [10.8, -47.8], [15.4, -41]]; NEAR.stand = [[-5.3, -57.3], [-6.2, -46.4], [4.4, -41.2]]; }
    var fa = kind === 'pinch' ? [[7.1, -57.5], [9, -46.4], [15.6, -49.4]] : FAR[o.arm || p] || FAR.stand, na = NEAR[p] || NEAR.stand, lineC = o.coat ? '#6F7F9C' : mix(dk, ink, .45);
    // a line that starts below the shoulder, so the arm and the body are one piece of cloth at the shoulder
    var fade = function (y0, y1) { var g = def('linearGradient', ' gradientUnits="userSpaceOnUse" x1="0" y1="' + y0 + '" x2="0" y2="' + y1 + '"><stop offset="0" stop-color="' + lineC + '" stop-opacity="0"/><stop offset="1" stop-color="' + lineC + '" stop-opacity=".62"/>'); defs += g.d; return 'url(#' + g.id + ')'; }, up = p === 'raise' || p === 'throw';
    var thing = '';
    if (p === 'phone') thing = '<rect x="1.1" y="-2.6" width="9.6" height="5.2" rx="1.25" fill="#1F2A44"/><rect x="1.8" y="-1.95" width="8.2" height="3.9" rx=".7" fill="#8FB0DA"/><path d="M5,-1.95 h2 l-1.8,3.9 h-2 Z" fill="#fff" fill-opacity=".28"/>';
    if ((p === 'carry' || p === 'walk') && o.slip) thing = '<g class="inhand"' + (o.slip === 'later' ? ' opacity="0"' : '') + '><rect x="15.8" y="-61.4" width="13" height="16.4" rx="1.6" fill="#fff" stroke="#8F9CB4" stroke-opacity=".8" stroke-width="' + n(LW * .8) + '"/><path d="M15.8,-58 V-59.8 Q15.8,-61.4 17.4,-61.4 H27.2 Q28.8,-61.4 28.8,-59.8 V-58 Z" fill="' + (o.paper || '#2C4273') + '"/><path d="M18.2,-54.4 h8 M18.2,-51.6 h8 M18.2,-48.8 h4.6" stroke="#9AA6BC" stroke-width="1" stroke-linecap="round"/></g>';
    if (o.thing) thing = o.thing;
    // one arm: J = shoulder, elbow, wrist; f = its colour, sk = the skin, w = half widths, ln = the colour of its line
    var armOf = function (J, f, sk, w, ln, kd, th) {
      var dx = J[2][0] - J[1][0], dy = J[2][1] - J[1][1], dl = Math.hypot(dx, dy) || 1, q = function (k) { return [J[1][0] + dx * k, J[1][1] + dy * k]; }, w1 = q(1 - 1.5 / dl), w2 = q(1 - .7 / dl), h = hand(kd, J[2][0], J[2][1], dx, dy, sk, th), B = { flat: 1, bend: 4.8 }, li = function (d) { return '<path d="' + d + '" fill="none" stroke="' + ln + '" stroke-width=".9" stroke-linejoin="round"/>'; }, d;
      if (o.shorts || W1 === 'tee' || W1 === 'dress') { var m = [J[0][0] + (J[1][0] - J[0][0]) * .66, J[0][1] + (J[1][1] - J[0][1]) * .66]; d = limbShape([[J[0][0], J[0][1], w[0]], [m[0], m[1], w[1] + .5]], { flat: 1 }); return h + fillp(limbShape([[J[0][0], J[0][1], 2.7], [J[1][0], J[1][1], 2.4], [J[2][0] - dx / dl * .2, J[2][1] - dy / dl * .2, 1.5]], { bend: 4.8 }), sk) + li(d) + '<path d="' + d + '" fill="' + f + '"/>'; }
      d = limbShape([[J[0][0], J[0][1], w[0]], [J[1][0], J[1][1], w[1]], [w1[0], w1[1], w[2]]], B);
      var knit = !o.coat && W1 !== 'blazer' && W1 !== 'jumper', ang = Math.atan2(dy, dx) * 180 / Math.PI, a = q(1 - 4.2 / dl), band = o.coat || W1 === 'blazer' ? '' : '<g transform="translate(' + n(a[0]) + ' ' + n(a[1]) + ') rotate(' + n(ang) + ')"><path d="M0,' + n(-w[2] - .1) + ' Q.7,0 0,' + n(w[2] + .1) + '" fill="none" stroke="' + mix(clothD, ink, .3) + '" stroke-width=".5" stroke-opacity=".6"/></g>';
      return h + fillp(limbShape([[q(.7)[0], q(.7)[1], w[2] - .3], [w2[0], w2[1], w[2] - .3]], { flat: 1 }), o.coat ? '#7F9CC4' : knit ? mix(clothD, cloth, .3) : '#F4F6F9') + li(d) + '<path d="' + d + '" fill="' + f + '"/>' + band;
    };
    var gF = G(5, 17, [[0, mix(clothD, ink, o.coat ? 0 : .06)], [.45, mix(clothD, cloth, .45)], [1, mix(clothD, cloth, .8)]]);
    var farArm = armOf(fa, gF, mix(skin, sd, .25), [3.3, 2.75, 2.3], up ? lineC : fade(-60, -53), kind, thing);
    s += farArm;
    var cut = CUTS[o.cut] ? o.cut : o.bun ? 'bun' : o.long ? 'long' : 'short', K1 = CUTS[HATS[o.hat] && (cut === 'curly' || cut === 'afro' || cut === 'short') ? (cut = 'crop') : cut], hairD = mix(hair, '#14100E', .3);
    if (K1.back) s += '</g>' + HEAD + '<g' + ROUND + '><path d="' + K1.back + '" fill="' + hairD + '"/>' + (K1.bl ? limb(K1.bl, mix(hair, '#FFFFFF', .38), .5, .5) : '') + '</g></g>' + BODY;
    s += '<path d="M-1.6,-69.4 L4.3,-67.6 L4.5,-63 Q1.8,-60.2 -1.6,-62.8 Z" fill="' + mix(sd, skin, .25) + '"/><path d="M-1.5,-68.6 Q1.4,-63.6 4.4,-64.8 L4.3,-67.6 L-1.6,-69.4 Z" fill="' + mix(sd, '#4A2A1E', .3) + '"/>';
    // the body: from the neck over the shoulders to the arms
    var hemY = o.coat ? -31 : -35, side1 = ' Q-4.8,-61.6 -6.9,-60.3 Q-8.2,-58.6 -7.8,-55 L-7.6,-50 L-7.5,' + (hemY - 1.6) + ' Q-7.4,' + hemY + ' -5.9,' + n(hemY + .3) + ' Q.2,' + n(hemY + 1.2) + ' 6.5,' + n(hemY + .3) + ' Q8,' + hemY + ' 8.1,' + (hemY - 1.6) + ' L8,-52.6 Q8.7,-57.4 8.1,-60.5 Q6.4,-61.8 4.8,-63 Z', bodyD = 'M-2.6,-63' + side1;
    s += '<path d="' + bodyD + '" fill="none" stroke="' + (o.coat ? '#7D8CA8' : fade(-59, -50)) + '" stroke-opacity="' + (o.coat ? .8 : 1) + '" stroke-width=".9" stroke-linejoin="round"/><path d="' + bodyD + '" fill="' + gT + '"/>';
    if (W1 === 'dress') s += '<path d="M-7.4,-45 Q-9.6,-34 -10,-24.4 Q-10,-23.2 -8.8,-23 Q.4,-20.8 9.8,-23 Q11,-23.2 10.9,-24.4 Q10.2,-34 8.2,-45 Z" fill="' + G(-10, 11, [[0, mix(clothD, ink, .1)], [.42, mix(clothD, cloth, .78)], [1, mix(cloth, '#FFFFFF', .10)]]) + '" stroke="' + mix(dk, ink, .4) + '" stroke-opacity=".5" stroke-width=".5"/>' + limb('M-3,-41 Q-4.6,-33 -4.8,-24 M2.4,-41 Q3,-33 3,-23.4 M6.4,-41 Q7.8,-33 8.2,-24.4', mix(dk, ink, .3), .5, .35) + '<path d="M-7.6,-46.6 Q.2,-45 8.2,-46.6 L8.3,-43.8 Q.2,-42.2 -7.5,-43.8 Z" fill="' + mix(dk, ink, .28) + '"/>';
    if (!o.coat) s += clothes(W1, top, dk, skin, o);
    if (o.coat) s += '<path d="M-1.9,-63 L5.2,-63 L2.6,-52.6 Z" fill="#7F9CC4"/><path d="M-2.2,-63 L-4.8,-58.6 L-2.4,-57.4 L-3,-55.8 L2.5,-49.6 L2.7,-52.8 Z" fill="#F3F6FA" stroke="#8F9CB4" stroke-opacity=".7" stroke-width=".5"/><path d="M5.4,-63 L7.4,-58.8 L5.6,-57.6 L6,-56.2 L2.5,-49.6 L2.7,-52.8 Z" fill="#FFFFFF" stroke="#8F9CB4" stroke-opacity=".7" stroke-width=".5"/>' + limb('M2.5,-49.6 L2.8,-31', '#A9B4C8', .7) + '<circle cx="4.4" cy="-45" r=".6" fill="#9AA6BC"/><circle cx="4.5" cy="-40" r=".6" fill="#9AA6BC"/>' + limb('M-5.8,-41 h4.4', '#A9B4C8', .7);
    if (o.steth) s += '<path d="M-2.8,-62.6 Q-4,-54.4 .4,-50.4 M6.2,-62.6 Q7.8,-55 .4,-50.4 V-46.6" fill="none" stroke="#2C4273" stroke-width="1.2" stroke-linecap="round"/><circle cx=".4" cy="-45.2" r="2" fill="#B9C3D4" stroke="#2C4273" stroke-width=".9"/>';
    if (o.badge) s += '<path d="M-4.6,-52.6 h3.6 M-2.8,-54.4 v3.6" stroke="#fff" stroke-width="1.3"/>';
    if (o.apron) s += apron(o.apron); if (o.scarf) s += scarf(o.scarf);
    if (o.sit === 'legs') s += '<g transform="matrix(.952 0 0 1.087 0 3.22)">' + shoeAt(11.4, -14.8, 0) + L1([[-1.6, -37, 4.9], [11.4, -33.4, 4], [11.4, -14.6, 2.9]], gP) + '</g>';
    // the near arm: its shoulder is the shoulder of the body, only its lower part has a line and a shade
    var clip = newId(), gN = G(-9.4, -1.5, [[0, mix(clothD, ink, o.coat ? 0 : .12)], [1, mix(clothD, cloth, o.coat ? .85 : .72)]]), shd = limbShape([[na[0][0] + 1, na[0][1] + 5, 2.6], [na[1][0], na[1][1], 2.9], [na[2][0], na[2][1], 2.4]], { flat: 1 }), near = armOf(na, gN, skin, [3.5, 2.9, 2.35], up && p === 'throw' ? fade(-54, -62) : fade(-57, -50), p === 'throw' ? 'wave' : 'rest');
    if (o.over) s += o.over;   // an apron and other things that lie on the body but below the near arm
    if (p !== 'throw') s += '<defs><clipPath id="' + clip + '"><path d="' + bodyD + '"/></clipPath></defs><g clip-path="url(#' + clip + ')"><path d="' + shd + '" transform="translate(1.2 .6)" fill="' + ink + '" fill-opacity="' + (o.coat ? .16 : .24) + '" filter="url(#hang)"/></g>';
    s += near + (o.on || '');
    s += '</g>' + HEAD + head(o, { skin: skin, sd: sd, hair: hair, cut: cut }, G);
    if (o.patch) s += limb('M-1.6,-75.2 L8,-77.4', '#3B4866', .7) + '<ellipse cx="6.5" cy="-72.6" rx="1.9" ry="2.1" fill="#3B4866"/>';
    if (o.glasses === 'sun') s += limb('M4.6,-73.2 h.8 M.2,-73.4 L-2,-73.8', '#2F3B56', .8) + '<path d="M.2,-74.2 H4.8 Q5,-70.3 2.6,-70.3 Q.2,-70.3 .2,-74.2 Z M5.4,-74.2 H8.6 Q8.7,-70.4 7,-70.4 Q5.3,-70.4 5.4,-74.2 Z" fill="#46536E" stroke="#2F3B56" stroke-width=".7" stroke-linejoin="round"/>' + limb('M1.2,-73 l1.4,0 M6.1,-73 l1,0', '#A9B4C8', .55);
    else if (o.glasses) s += '<circle cx="2.5" cy="-72.6" r="2.2" fill="#fff" fill-opacity=".2" stroke="#2F3B56" stroke-width=".65"/><ellipse cx="6.9" cy="-72.7" rx="1.65" ry="2.15" fill="#fff" fill-opacity=".2" stroke="#2F3B56" stroke-width=".65"/>' + limb('M4.65,-73 Q4.95,-73.4 5.25,-73 M.3,-73 L-2,-73.6', '#2F3B56', .65);
    s += '<g' + ROUND + '>';
    if (o.headset) s += limb('M-1.9,-72 Q-3.4,-81.4 2,-81.6 Q5.4,-81.6 6.4,-78.4', '#36425C', 1.3) + '<rect x="-3.5" y="-74.2" width="3.6" height="5.4" rx="1.6" fill="#36425C"/><rect x="-2.7" y="-73.3" width="2" height="3.6" rx="1" fill="#6E86AB"/>' + limb('M-1.4,-69 Q.4,-66 5,-67', '#36425C', .9) + '<circle cx="5.6" cy="-67.2" r="1" fill="#36425C"/>';
    if (o.face) s += '</g>' + o.face + '<g' + ROUND + '>';
    if (HATS[o.hat]) s += o.hatS ? '<g transform="translate(1.8 -78.6) scale(' + o.hatS + ') translate(-1.8 77)">' + HATS[o.hat](o.hatC) + '</g>' : HATS[o.hat](o.hatC);
    if (o.hat === 'grad') s += '<path d="M-3.8,-76.6 Q-3.6,-81 1.8,-81.2 Q7.2,-81 7.6,-76.8 Q2,-79 -3.8,-76.6 Z" fill="#2A3C64"/>' + box(2, -80.6, -6.4, 6.4, -6.4, 6.4, 0, 1.3, { t: '#4A5F8E', l: '#33466F', r: '#263757' }, { R: 1, f: .3 }) + limb('M2,-81.8 L-7.6,-81 V-75.4', '#D9A94E', .9) + '<path d="M-8.6,-76 h2 l.5,3.6 h-3 Z" fill="#D9A94E"/>';
    s += '</g></g></g>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + ' scale(' + (o.flip ? -1 : 1) * (o.child ? .8 : 1.06) + ' ' + (o.child ? .8 : 1.06) + ')' + '"><defs>' + defs + '</defs>' + short(s) + '</g>';
  }

  // a robot of the height of a person: an AI agent. o: top (the colour of the body), eyes, light (the lamp on its head), thing, flip
  function Robot(x, y, o) {
    var top = o.top || '#C9D3E6', M = '#DDE4EE', D = '#9AA8C0', J = '#5B6B88', s = '<ellipse class="iso-shadow" cx="2" cy=".6" rx="15" ry="5.6" fill="#1B2B4D" fill-opacity=".26" filter="url(#soft2)"/>', defs = '';
    var g = function (a, b, l) { var q = lin(a, b, l); defs += q.d; return 'url(#' + q.id + ')'; }, metal = g(-9, 9, [[0, '#A9B6CC'], [.45, '#E6EBF3'], [1, '#F4F7FB']]), chest = g(-9, 9, [[0, mix(top, '#2B3A5C', .34)], [.5, top], [1, mix(top, '#FFFFFF', .35)]]);
    var rr = function (a, b, w, h, k, f, l) { return '<rect x="' + a + '" y="' + b + '" width="' + w + '" height="' + h + '" rx="' + k + '" fill="' + f + '"' + (l === 0 ? '' : ' stroke="' + J + '" stroke-opacity=".75" stroke-width=".8"') + '/>'; }, li = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
    var arm = function (d, hx, hy) { return li(d, J, 5.2) + li(d, '#D3DBE8', 3.8) + '<circle cx="' + hx + '" cy="' + hy + '" r="2.7" fill="' + M + '" stroke="' + J + '" stroke-width=".8"/>'; };
    s += rr(-7.4, -4.6, 8, 5, 2.4, D) + rr(.8, -3.8, 8.6, 5.2, 2.4, D) + li('M-3.4,-34 V-6', J, 5.4) + li('M-3.4,-34 V-6', '#B4C0D4', 4) + li('M4.6,-34 V-5', J, 5.6) + li('M4.6,-34 V-5', '#CDD6E4', 4.2);
    s += o.thing ? arm('M7.6,-55 Q10.4,-47 14.6,-48.6', 16, -49) + o.thing : arm('M7.6,-55 Q10.6,-47 9.8,-39', 9.8, -37);
    s += rr(-1.4, -64, 6.6, 6, 1.4, D) + rr(-8.8, -60.4, 18.6, 28, 6, chest) + rr(-3.6, -52.4, 10.4, 7.4, 2, mix(top, '#1F2A44', .62), 0) + '<path d="M-1.6,-47.4 v-1.8 M.8,-47.4 v-3.2 M3.2,-47.4 v-2.4" stroke="#BFE3F0" stroke-width="1.2" stroke-linecap="round"/>' + arm('M-7,-55 Q-9.8,-46.6 -8.8,-39', -8.8, -37);
    s += li('M2,-79.6 V-84.4', J, 1.1) + '<circle cx="2" cy="-85.6" r="1.8" fill="' + (o.light || '#8FBF86') + '" stroke="' + J + '" stroke-width=".7"/>' + rr(-8.2, -74.4, 2.8, 5.6, 1.3, D) + rr(-6.6, -79.8, 17.2, 15.4, 5, metal) + rr(-1.6, -76, 11, 7.2, 3.2, '#2F3B56', 0);
    s += '<circle cx="2" cy="-72.4" r="1.4" fill="' + (o.eyes || '#8FD3E6') + '"/><circle cx="6.4" cy="-72.4" r="1.4" fill="' + (o.eyes || '#8FD3E6') + '"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '"><defs>' + defs + '</defs>' + s + '</g>';
  }
  // what a person can hold in the pinch pose of the far hand, at (15.6, -49.4)
  function held(k) {
    var bk = function (yy, w, c) { return '<rect x="' + n(20 - w / 2) + '" y="' + yy + '" width="' + w + '" height="3.3" rx="1" fill="' + c + '" stroke="' + tone(c) + '" stroke-width=".6"/><path d="M' + n(20 - w / 2 + 1.6) + ',' + n(yy + 2.3) + ' h' + n(w - 2.6) + '" stroke="#F4F6FA" stroke-width=".8"/>'; };
    if (k === 'book') return '<path d="M15.6,-61.6 q0,-1.6 1.6,-1.6 h10 q1.6,0 1.6,1.6 v14.2 h-13.2 Z" fill="#8E79AC"' + line('#8E79AC', .7) + '/><path d="M15.6,-47.4 h13.2 v2.4 h-11.6 q-1.6,0 -1.6,-1.4 Z" fill="#F4F6FA"' + line('#8E79AC', .6) + '/><path d="M18.2,-63 V-47.6" stroke="#6E5A8C" stroke-width=".9"/><rect x="20.6" y="-59.8" width="5.8" height="4.2" rx=".9" fill="#E4DBEE"/>';
    if (k === 'books') return bk(-50.2, 15, '#D29B6E') + bk(-53.6, 13.4, '#8DA3C4') + bk(-57, 14.2, '#A394B8') + bk(-60.4, 12.4, '#93AB90');
    if (k === 'laptop') return '<path d="M14.8,-61.6 q0,-1.6 1.6,-1.6 h14 q1.6,0 1.6,1.6 v12 q0,1.6 -1.6,1.6 h-14 q-1.6,0 -1.6,-1.6 Z" fill="#A9B4C8"' + line('#8592AA', .8) + '/><path d="M15.8,-61.4 q0,-.8 .8,-.8 h13.6 q.8,0 .8,.8" fill="none" stroke="#D5DBE6" stroke-width=".8"/><circle cx="23.4" cy="-55.6" r="1.4" fill="#E2E7F0"/>';
    return '';
  }

  // a service counter with a flat canopy and a clerk
  function trio(m) { return m.m ? m : { t: m.t || m.top, m: m.l || m.side || m.top, d: m.r || mix(m.l || m.side || m.top, '#2B3A5C', .17) }; }
  // a roof with two sides over a house. (x, y): the middle of the floor, hu and hv: half of the walls, z: the height of the walls,
  // rise: how high the roof goes over them. c: { top, side } of the roof, wall: the colour of the wall on the right.
  // o: e (how far it goes over the walls, 4), th (how thick, 3.6), rows (rows of tiles, 5; 0: none), gable (a drawing on the wall under the roof)
  function roof(x, y, hu, hv, z, rise, c, wall, o) {
    o = Object.assign({ e: 4, th: 3.6, rows: 5 }, o); c = trio(c); var e = o.e, k = rise / hv, zE = z - e * k + o.th, l = [], i, q, line = mix(c.d, '#2B3A5C', .2);
    for (i = 1; i < o.rows; i++) { q = i / o.rows; l.push([-hu - e + 1, -hv - e + (hv + e) * q, zE + (rise + e * k) * q, hu + e - 1, -hv - e + (hv + e) * q, zE + (rise + e * k) * q]); }
    return gable(x, y, hu, hv, z, rise, c, wall, { e: e, th: o.th, gable: o.gable }) + (l.length ? stroke(seg(x, y, l), line, .8, .4) : '');
  }
  // a roof with four sides that go up to one point (or to a ridge of 2 * ridge along u)
  function hip(x, y, hu, hv, z, rise, c, ridge) {
    c = trio(c); var a = ridge || 0, L = Q(x, y, -hu, -hv, z), F = Q(x, y, hu, -hv, z), R2 = Q(x, y, hu, hv, z), T1 = Q(x, y, -a, 0, z + rise), T2 = Q(x, y, a, 0, z + rise), f = function (l, col) { return '<path d="' + poly(l, 4.5) + '" fill="' + col + '" stroke="' + col + '" stroke-width=".8" stroke-linejoin="round"/>'; };
    return '<path d="' + poly(a ? [L, F, R2, T2, T1] : [L, F, R2, T1], 4.5) + '" fill="' + c.d + '" stroke="' + mix(c.d, '#2B3A5C', .42) + '" stroke-width="' + n(LW * 1.9) + '" stroke-linejoin="round"/>' + f([F, R2, T2], c.d) + f(a ? [L, F, T2, T1] : [L, F, T1], c.m) + stroke('M' + (a ? n(T1[0]) + ',' + n(T1[1]) + ' L' : '') + n(T2[0]) + ',' + n(T2[1]) + ' L' + n(F[0]) + ',' + n(F[1]), mix(c.t, '#FFFFFF', .4), LW, .75);
  }
  // a striped awning: from the wall at (v1, z1) down to the front at (v0, z0), along u from u0 to u1. ab: two colours, k: the number of stripes
  function awning(x, y, u0, u1, v0, v1, z0, z1, ab, k) {
    ab = ab || ['#D2766B', '#FBFAF7']; k = k || Math.max(3, Math.round((u1 - u0) / 9)); var w = (u1 - u0) / k, i, s = '', P1 = function (u, v, z) { var p = Q(x, y, u, v, z); return n(p[0]) + ',' + n(p[1]); }, drop = 5, out = 'M' + P1(u0, v1, z1) + ' L' + P1(u1, v1, z1) + ' L' + P1(u1, v0, z0) + ' L' + P1(u1, v0, z0 - drop + 1.6);
    for (i = k; i > 0; i--) out += ' Q' + P1(u0 + (i - .5) * w, v0, z0 - drop - 2.6) + ' ' + P1(u0 + (i - 1) * w, v0, z0 - drop + 1.6);
    s = '<path d="' + out + ' Z" fill="' + ab[1] + '" stroke="' + mix(ab[0], '#2B3A5C', .42) + '" stroke-width="' + n(LW * 1.9) + '" stroke-linejoin="round"/>';
    for (i = 0; i < k; i++) { var c = ab[i % 2], a = u0 + i * w, b = a + w; s += '<path d="M' + P1(a, v1, z1) + ' L' + P1(b, v1, z1) + ' L' + P1(b, v0, z0) + ' L' + P1(a, v0, z0) + ' Z" fill="' + c + '"/><path d="M' + P1(a, v0, z0) + ' L' + P1(b, v0, z0) + ' L' + P1(b, v0, z0 - drop + 1.6) + ' Q' + P1((a + b) / 2, v0, z0 - drop - 2.6) + ' ' + P1(a, v0, z0 - drop + 1.6) + ' Z" fill="' + mix(c, '#2B3A5C', .13) + '"/>'; }
    return s + '<path d="M' + P1(u1, v1, z1) + ' L' + P1(u1, v0, z0) + ' L' + P1(u1, v0, z0 - drop + 1.6) + ' Z" fill="' + mix(ab[(k - 1) % 2], '#2B3A5C', .24) + '"/>' + stroke('M' + P1(u0, v0, z0) + ' L' + P1(u1, v0, z0), '#FFFFFF', LW, .7);
  }
  // a wheel on the side of a vehicle; (cx, cy): the middle of the wheel on the screen, r: its radius. o.ax 'v': on a face along v; o.arch: the dark arch of the body over it; o.hub: the colour of the rim
  function wheel(cx, cy, r, o) {
    o = o || {}; var i, s = '', a; for (i = 0; i < 5; i++) { a = i * 1.2566; s += 'M' + n(Math.cos(a) * r * .12) + ',' + n(Math.sin(a) * r * .12) + ' L' + n(Math.cos(a) * r * .44) + ',' + n(Math.sin(a) * r * .44) + ' '; }
    return '<g transform="matrix(1 ' + (o.ax === 'v' ? -.5 : .5) + ' 0 1 ' + n(cx) + ' ' + n(cy) + ')">' + (o.arch ? '<path d="M' + n(-r * 1.24) + ',' + n(r * .3) + ' V0 A' + n(r * 1.24) + ',' + n(r * 1.24) + ' 0 0 1 ' + n(r * 1.24) + ',0 V' + n(r * .3) + ' Z" fill="' + (typeof o.arch === 'string' ? o.arch : '#5A6884') + '"/>' : '') +
      '<circle r="' + n(r) + '" fill="#2B3650" stroke="#1F2A44" stroke-width="' + n(LW * .6) + '"/><circle r="' + n(r * .62) + '" fill="#8F9CB4"/><circle r="' + n(r * .5) + '" fill="' + (o.hub || '#DDE4EE') + '"/><path d="' + s + '" stroke="#8F9CB4" stroke-width="' + n(Math.max(.5, r * .1)) + '" stroke-linecap="round" fill="none"/><circle r="' + n(r * .15) + '" fill="#6E7C98"/></g>';
  }
  function Counter(x, y, o) {
    var c = T[o.tone], U = 40, s = shadow(x, y, -U - 4, U + 4, -16, 24), g = '', a, b;
    var post = function (u, v, z0, z1) { return box(x, y, u - 1.4, u + 1.4, v - 1.4, v + 1.4, z0, z1, { t: '#8792A8', l: '#A9B2C4', r: '#8792A8' }, { w: .7, o: .4 }); };
    s += post(-U + 1, 22, 0, 104) + post(U - 1, 22, 0, 104);
    var p = Q(x, y, -9, 11); s += Figure(p[0], p[1] + 9, { top: o.shirt || '#6B7C99', topD: '#566681', skin: o.skin || '#A97C5F', skinD: '#946A50', hair: '#2B2523', flip: 1, sit: 1 });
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
    var c = T[o.tone], U = 100, V = 72, H = 90, s = shadow(x, y + base(U, V), -U - 10, U + 3, -V - 3, V + 10), g = '', k, d = function (v, z) { return Q(x, y, U, v, z); };
    s += shell(x, y, U, V, H, c, { rug: [-76, 10, -30, 42] });
    // the wall along u: a shelf with a few books. the wall along v: a wide window
    g = r(-52, 26, 58, 2.6, '#C0AD95', { s: 1 });
    [[-48, 13, '#8DA3C4'], [-43, 15, '#C07F6E'], [-38, 12, '#E9DDCD'], [-33, 14.5, '#6E86AB'], [-28, 12.5, '#93AB90'], [-12, 11, '#A394B8'], [-7, 14, '#E9DDCD'], [-2, 13, '#8DA3C4']].forEach(function (b) { g += r(b[0], 26 - b[1], 4.2, b[1], b[2], { s: 1, w: .6 }); });
    s += '<g transform="' + onU(x, y, V, H) + '">' + g + '</g>';
    g = r(-50, 15, 84, 44, '#D6E2F0', { s: 1, rx: 1 });
    g += '<path d="M-49,58.5 V44 L-38,44 V37 H-28 V47 H-18 V31 H-8 V42 H4 V36 H14 V46 H24 V40 H33.5 V58.5 Z" fill="#B9CAE0"/><path d="M-22,15 V59 M6,15 V59" stroke="#F7F5F1" stroke-width="2"/>' + r(-52, 59, 88, 2.4, '#fff', { s: 1 });
    s += '<g transform="' + onV(x, y, -U, H) + '">' + g + '</g>';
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
    var U = 104, V = 46, H = 88, s = shadow(x, y + base(U, V), -U, U, -V, V), v0 = -17, v1 = 17, z0 = 38, z1 = 68, wc = { t: '#8DA3C4', l: '#F7F5F1', r: '#EDEFF4' };
    s += box(x, y, -U, U, -V, V, -base(U, V), 0, { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' });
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
  var K = { Robot: Robot, Hatch: Hatch, Globe: Globe, Building: Building, Figure: Figure, Counter: Counter, Room: Room, Desk: Desk, Chair: Chair };
  window.PRO = { K: K, arc: arc, side: side, frontD: frontD, base: base, mark: mark, lit: lit, MARK: MARK, sunk: 0, hand: grip, wears: WEARS, cuts: Object.keys(CUTS), roof: roof, hip: hip, awning: awning, wheel: wheel, wear: wear, apron: apron, hats: Object.keys(HATS), still: still, newId: newId, def: def, line: line, tone: tone, poly: poly, seam: seam, rad: rad, held: held, across: across, ringD: ringD, frontD: frontD, strip: strip, trace: function (l) { TRACE = l; }, mix: mix, far: far, apart: apart, plate: plate, run: run, soften: soften, shell: shell, door: door, gable: gable, glass2: glass, hang: hang, cyl: cyl, bush: bush, planter: planter, well: well, vent: vent, shade: shade, foot: foot, groove: groove, drawer: drawer, stroke: stroke, seg: seg, sun: sun, rug: rug, rg: rg, glassDoor: glassDoor, panes: panes, view: view, edge: edge, hexmix: mix, lin: lin, at: at, ringUV: ringUV, W: W, OAK: OAK, HL: HL, n: n, box: box, face: face, onU: onU, onV: onV, shadow: shadow, r: r, glass: glass, lw: function (v) { return n(LW * v); }, T: T, Q: Q, draw: function (name, x, y, k, o) { LW = 1.15 / k; return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + K[name](0, 0, o || {}) + '</g>'; },
    defs: '<linearGradient id="ao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5F7391" stop-opacity="0"/><stop offset="1" stop-color="#5F7391" stop-opacity=".13"/></linearGradient><filter id="hang" x="-20%" y="-20%" width="150%" height="150%"><feGaussianBlur stdDeviation="1.7"/></filter><filter id="sun" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation=".9"/></filter><filter id="blank" x="-5%" y="-5%" width="110%" height="110%"><feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 0 0 0 0 0 0 1"/></feComponentTransfer><feFlood flood-color="#F4F1EB"/><feComposite in2="a" operator="in"/></filter><filter id="soft" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="5"/></filter><filter id="softs" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5"/></filter><filter id="soft2" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter><filter id="lift" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="5" stdDeviation="9" flood-color="#17233F" flood-opacity=".10"/></filter>' };
})();
