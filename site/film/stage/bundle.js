/* iso-objects 295c1b916e9a: a copy from the store (iso.py pull). Change it in the store, not here. */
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

/* @ds-bundle: {"format":4,"namespace":"IsoDiagram","components":[{"name":"Stage"},{"name":"Slab"},{"name":"Device"},{"name":"Block"},{"name":"Cylinder"},{"name":"Server"},{"name":"Link"},{"name":"Connect"},{"name":"Packet"},{"name":"Pill"}]} */
/* bundle.js: the stage, the links and the basic blocks of a lesson diagram. Load after shapes.js. The look of a block comes from PRO (shapes.js);
   the page sets the colours of lines and labels with iso.css or with its own CSS. */
(function () {
  'use strict';
  var UX = 0.894, UY = 0.447; // unit vector along a 2:1 isometric edge
  var PRO = window.PRO, INK = '#3F4E72', TXT = '#24314F', SHADOW = '#1B2B4D';
  // a material: the top (from light to less light), the front, the side
  var MATS = {
    slab: ['#EFEBE4', '#E8E3DA', '#CFC8BC', '#B3AA9B'],
    blue: ['#D3E1F3', '#C6D8EE', '#9DB9DD', '#7E9DC7'],
    green: ['#DCEBD4', '#CFE2C5', '#A9C79D', '#88AB7C'],
    orange: ['#F7DFC9', '#F2D2B5', '#E6B48E', '#CC9268'],
    yellow: ['#FAEBC6', '#F5E0AE', '#E8CA88', '#CCA85F'],
    purple: ['#E7DDF2', '#DCCFEB', '#BDA9DA', '#9C86BF'],
    store: ['#ECE6F4', '#E2DAEE', '#CBBEDD', '#AA9AC2']
  };
  var PKT = {
    req: { fill: '#EDB689', stroke: INK, w: 1.5 },
    back: { fill: '#A6D097', stroke: INK, w: 1.5 },
    heavy: { fill: '#DD895D', stroke: INK, w: 1.7, shape: 'rect' },
    slow: { fill: '#E8B25D', stroke: INK, w: 1.5 },
    mine: { fill: '#B59EDC', stroke: INK, w: 1.7 },
    msg: { fill: '#E8B25D', stroke: INK, w: 1.5, shape: 'rect' },
    poison: { fill: '#D56157', stroke: '#59201A', w: 1.6, shape: 'rect' },
    write: { fill: '#5d5466', stroke: INK, w: 1.5, shape: 'rect' },
    ping: { fill: '#f4fbef', stroke: '#43874E', w: 2.1 },
    kill: { fill: '#fde3df', stroke: '#B24838', w: 2.1 },
    empty: { fill: '#FFFFFF', stroke: INK, w: 1.5 }
  };
  var TONES = {
    plain: { fill: '#FFFFFF', text: TXT },
    violet: { fill: '#e7ddf5', text: TXT },
    danger: { fill: '#f8d5cf', text: '#85342A' },
    sand: { fill: '#f6e6c9', text: TXT },
    mint: { fill: '#dff0de', text: TXT },
    ink: { fill: '#24314F', text: '#FFFFFF' }
  };
  var ICONS = {
    file: 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8l6 6v12a2 2 0 0 1-2 2z M14 2v6h6',
    user: 'M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2 M16 7a4 4 0 1 1-8 0a4 4 0 1 1 8 0',
    database: 'M3 5a9 3 0 1 0 18 0a9 3 0 1 0-18 0 M3 5v14a9 3 0 0 0 18 0V5 M3 12a9 3 0 0 0 18 0',
    globe: 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M2 12h20 M12 2a15 15 0 0 1 0 20 M12 2a15 15 0 0 0 0 20',
    lock: 'M5 11h14v10H5z M8 11V7a4 4 0 0 1 8 0v4',
    server: 'M3 3h18v7H3z M3 14h18v7H3z M7 6.5h.01 M7 17.5h.01',
    mail: 'M3 5h18v14H3z M3 6l9 7 9-7',
    check: 'M20 6 9 17l-5-5',
    x: 'M18 6 6 18 M6 6l12 12',
    eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z M15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
    shield: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
    zap: 'M13 2 3 14h9l-1 8 10-12h-9l1-8z',
    clock: 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M12 6v6l4 2'
  };
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (x, y) { return n(x) + ',' + n(y); };
  var uid = 0;

  function icon(name, x, y, size, color, width) {
    var d = ICONS[name] || ICONS.file; var s = (size || 24) / 24;
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + n(s) + ')" fill="none" stroke="' + (color || INK) + '" stroke-width="' + n((width || 1.9) / s) + '" stroke-linecap="round" stroke-linejoin="round"><path d="' + d + '"/></g>';
  }

  // the mark on the floor of an active object: a site finds it by its two colours
  function mark(x, y, a) { var h = a / 2; return PRO.lit('<path d="' + PRO.ringD(x, y, -h, h, -h, h, 7, 0) + '"'); }
  // Rounded isometric box. (x, y) = centre of the top face; a = half width; t = height.
  function box(o, kind) {
    var a = o.a || (kind === 'slab' ? 84 : 56), t = o.t == null ? (kind === 'slab' ? 16 : 46) : o.t, h = a / 2, m = o.mat || (kind === 'slab' ? 'slab' : 'blue'), c = MATS[m] ? { t: MATS[m][0], l: MATS[m][2], r: MATS[m][3] } : { t: m.top || m, l: m.side || m, r: m.side && /^#/.test(m.side) ? PRO.mix(m.side, '#2B3A5C', .17) : m.side || m };
    return (o.highlight ? mark(o.x, o.y + t, a + 14) : '') + (o.shadow === false ? '' : PRO.shadow(o.x, o.y + t, -h, h, -h, h)) + PRO.box(o.x, o.y + t, -h, h, -h, h, 0, t, c);
  }

  // the group of a core part; dim: it rests
  function ent(kind, s, o) { return '<g class="ido-ent ido-' + kind + '"' + (o.id ? ' id="' + o.id + '"' : '') + (o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // Slab: a flat stand for other things. o: a (half of its width on the screen, 84), t (thickness, 16), mat (a material).
  function Slab(o) { return ent('slab', box(o || {}, 'slab'), o || {}); }

  // Block: a box with an icon and a label on its top. o: a (half of its width on the screen, 56), t (height, 46), mat (a material), icon (a name of IsoDiagram.icons, false: none), label.
  function Block(o) {
    o = o || {}; var a = o.a || 56, t = o.t == null ? 46 : o.t;
    var s = box(o, 'block');
    var lines = o.label ? String(o.label).split('\n') : [];
    var iy = o.y - 13 - (lines.length ? 0 : -6);
    if (o.icon !== false) s += icon(o.icon || 'file', o.x - 12, iy, 24, '#24314F', 1.9);
    // the label stays inside the block: a long one first gets smaller (to 80%), then squeezes to fit
    var M = window.IsoDiagram && window.IsoDiagram.measure, maxW = 2 * a - 16, fs = 13, wide = 0;
    lines.forEach(function (ln) { wide = Math.max(wide, (M ? M(ln) : ln.length * 6.3) * 13.6 / 10.5 / 13); });
    if (wide * fs > maxW) fs = Math.max(13 * .8, maxW / wide);
    lines.forEach(function (ln, i) {
      var w = (M ? M(ln) : ln.length * 6.3) * 13.6 / 10.5 / 13 * fs, fit = w > maxW + .05 ? '" textLength="' + n(maxW) + '" lengthAdjust="spacingAndGlyphs' : '';
      s += '<text x="' + n(o.x) + '" y="' + n(o.y + 26.1 + i * 15.5 - .35 * (13 - fs)) + '" class="ido-t-obj" text-anchor="middle" font-size="' + n(fs) + '" font-weight="800" fill="' + TXT + fit + '">' + esc(ln) + '</text>';
    });
    return ent('block', s, o);
  }

  // Cylinder: a round drum with an icon. o: rx (half of its width, 39.6), h (height, 42), mat (a material), icon (false: none).
  function Cylinder(o) {
    o = o || {}; var x = o.x, y = o.y, rx = o.rx || 39.6, ry = o.ry || rx / 2, h = o.h || 42, mat = o.mat || 'purple';
    var c = MATS[mat] ? { t: MATS[mat][0], l: MATS[mat][2], r: MATS[mat][3] } : { t: mat.top || mat, l: mat.side || mat, r: mat.side || mat };
    var s = (o.highlight ? mark(x, y + h, rx * 1.42 + 14) : '') + PRO.shadow(x, y + h, -rx * .66, rx * .66, -rx * .66, rx * .66) + PRO.cyl(x, y + h, 0, 0, rx / 1.4142, 0, h, c);
    if (o.icon !== false) s += icon(o.icon || 'file', x - 9.5, y + h / 2 + 2, 19, '#24314F', 1.8);
    return ent('cylinder', s, o);
  }

  // Device: a laptop on a platform. (x, y) = centre of the platform's top face. o: screen (the colour of the page on it: 'violet' | 'green' | 'danger').
  function Device(o) {
    o = o || {}; var x = o.x, y = o.y, cx = x - 8.4, cy = y - 7.2, W = 29.4, D0 = 18.9, B = { t: '#E6EBF2', l: '#C3CDDC', r: '#A9B6CA' };
    var s = box({ x: x, y: y, a: 84, t: 16, mat: 'slab', highlight: o.highlight }, 'slab');
    // the body: a light plate with keys and a touch pad
    s += PRO.shade(cx, cy + 2.4, -D0, D0, -W, W, 0, .3) + PRO.box(cx, cy + 2.4, -D0, D0, -W, W, 0, 2.4, B, { R: 3.4, f: 0 });
    var keys = '', r, c;
    for (r = 0; r < 4; r++) for (c = 0; c < 10; c++) keys += '<rect x="' + n(5.4 + c * 4.9) + '" y="' + n(5 + r * 4.3) + '" width="3.9" height="3.3" rx=".9"/>';
    s += '<g transform="matrix(1 -0.5 1 0.5 ' + n(cx - W - D0) + ' ' + n(cy + W / 2 - D0 / 2) + ')"><g fill="#FFFFFF" stroke="#A9B4C8" stroke-width=".5">' + keys + '</g><rect x="20" y="23.6" width="19" height="10.6" rx="2" fill="#F4F7FA" stroke="#A9B4C8" stroke-width=".6"/></g>';
    // the lid stands at the back edge: its thin side, then the screen
    var tone = o.screen || 'violet', hero = tone === 'danger' ? '#f6cfc7' : tone === 'green' ? '#D2E9C4' : '#DCE7F5', big = tone === 'danger' ? '#D0685E' : tone === 'green' ? '#6FA862' : '#7FA6CC';
    s += PRO.box(cx, cy, -D0 - .4, -D0 + 1.8, -W, W, 0, 47, { t: '#E6EBF2', l: '#A9B6CA', r: '#C3CDDC' }, { R: 1, f: 0 });
    s += '<g transform="matrix(1 -0.5 0 1 ' + n(cx - W - D0 + 1.8) + ' ' + n(cy + W / 2 - D0 / 2 + .9 - 47) + ')">' +
      '<rect x=".4" y=".4" width="58" height="46" rx="3.4" fill="#D3DBE6" stroke="#7D8CA8" stroke-width=".9"/>' +
      '<rect x="3.2" y="3.2" width="52.4" height="39.6" rx="2.2" fill="#FFFFFF" stroke="#9AA8BE" stroke-width=".7"/>' +
      '<path d="M3.6,10.6 V5.4 Q3.6,3.6 5.4,3.6 H53.4 Q55.2,3.6 55.2,5.4 V10.6 Z" fill="#E6ECF4"/>' +
      '<circle cx="7" cy="7.1" r="1.1" fill="#E58F86"/><circle cx="10.2" cy="7.1" r="1.1" fill="#EBC063"/><circle cx="13.4" cy="7.1" r="1.1" fill="#89C082"/>' +
      '<rect x="17" y="5.3" width="34.4" height="3.6" rx="1.8" fill="#FFFFFF"/>' +
      '<rect x="7" y="14.4" width="44.8" height="12.4" rx="2" fill="' + hero + '"/><rect x="10" y="18" width="16" height="2.2" rx="1.1" fill="' + big + '"/><rect x="10" y="21.8" width="10" height="2" rx="1" fill="' + big + '" fill-opacity=".55"/>' +
      '<rect x="7" y="30.4" width="27.8" height="2.6" rx="1.3" fill="#B9C3D4"/><rect x="7" y="35.2" width="35.8" height="2.6" rx="1.3" fill="#B9C3D4"/></g>';
    return ent('device', s, o);
  }

  // Server: a rack of thin blocks. (x, y) = centre of the top of its LOWEST unit; the others stand on it.
  // o: units (how many, 3), a (half of its width on the screen, 40), mat (a material, 'green'), leds (a list of colours, the lowest unit first).
  function Server(o) {
    o = o || {}; var units = o.units || 3, a = o.a || 40, t = 13, gap = 4, s = '';
    if (o.highlight) s += mark(o.x, o.y + t, a + 14);
    for (var i = 0; i < units; i++) {
      var yy = o.y - i * (t + gap);
      s += box({ x: o.x, y: yy, a: a, t: t, mat: o.mat || 'green', shadow: i === 0 }, 'block');
      var Bx = o.x, By = yy + a / 2;
      s += '<circle cx="' + n(Bx + 0.72 * a) + '" cy="' + n(By - 0.72 * a / 2 + t / 2) + '" r="2.3" fill="' + (o.leds && o.leds[i] ? o.leds[i] : '#89C082') + '" stroke="' + PRO.tone((o.leds && o.leds[i] ? o.leds[i] : '#89C082')) + '" stroke-width="0.62"/>' +
        '<path d="M' + P(o.x - 0.8 * a, yy + 0.1 * a + t / 2) + ' L' + P(o.x - 0.3 * a, yy + 0.35 * a + t / 2) + '" stroke="' + INK + '" stroke-opacity=".55" stroke-width="0.99" stroke-linecap="round"/>';
    }
    return ent('server', s, o);
  }

  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // A label pill centred at (x, y).
  function Pill(o) {
    o = o || {}; var tone = TONES[o.tone || 'plain'] || TONES.plain;
    // the owner's reference (2026-12-13): a flat card, text 11.5 px semi-bold, height about 1.85 x the text, side padding
    // about 0.7 x the text, small corners, a thin ink outline and no drop edge. measure() works at 10.5 px, so scale it.
    // the text size of a pill comes from IsoDiagram.pillSize (the stage player sets 12.6 units times
    // the label size of the Style menu), so a label is 12 px or more on the page. The model has 11.5 and a height of 21.
    var FS = (window.IsoDiagram && window.IsoDiagram.pillSize) || 11.5, txt = String(o.text || ''); var tw = (window.IsoDiagram && window.IsoDiagram.measure ? window.IsoDiagram.measure(txt) : txt.length * 6.3) * FS / 10.5; var iw = o.icon ? 15 : 0;
    var w = n(tw + iw + 16), h = Math.round(FS * 1.85), x0 = n(o.x - w / 2), y0 = n(o.y - h / 2), base = n(y0 + h / 2 + FS * 0.36);
    // a link caption (bare: true) is plain muted text with no box, like a note written beside the line
    if (o.bare) return '<g class="ido-pill ido-cap"><text x="' + n(o.x) + '" y="' + base + '" class="ido-t-pill" text-anchor="middle" font-size="' + FS + '" font-weight="600" fill="' + (o.tone && o.tone !== 'plain' ? tone.text : '#5B6B88') + '">' + esc(txt) + '</text></g>';
    var s = '<rect x="' + x0 + '" y="' + y0 + '" width="' + w + '" height="' + h + '" rx="4.5" fill="' + tone.fill + '" stroke="' + PRO.tone(tone.fill) + '" stroke-width="0.81"/>';
    if (o.icon) s += icon(o.icon, x0 + 8, y0 + 4.5, 12, tone.text, 2.2);
    s += '<text x="' + n(x0 + 8 + iw + tw / 2) + '" y="' + base + '" class="ido-t-pill" text-anchor="middle" font-size="' + FS + '" font-weight="600" fill="' + tone.text + '">' + esc(txt) + '</text>';
    return '<g class="ido-pill">' + s + '</g>';
  }

  var LINK = {
    solid: 'stroke="' + INK + '" stroke-width="1.5"',
    dashed: 'stroke="' + INK + '" stroke-width="1.5" stroke-dasharray="5 4.5"',
    off: 'stroke="#b0a698" stroke-width="1.6" stroke-dasharray="4 5"',
    beat: 'stroke="#55A162" stroke-width="2" stroke-dasharray="1.5 5.5"',
    cut: 'stroke="#B24838" stroke-width="2" stroke-dasharray="7 6"'
  };
  // A straight link from `from` to `to`; heads: 'both' (default), 'end', 'none'.
  function Link(o) {
    o = o || {}; var v = o.variant || 'solid', heads = o.heads || 'both';
    var m = v === 'off' ? 'url(#ido-arrow-muted)' : 'url(#ido-arrow)';
    var mk = (heads === 'none' || v === 'beat' || v === 'cut') ? '' : (' marker-end="' + m + '"' + (heads === 'both' ? ' marker-start="' + m + '"' : ''));
    return '<path class="ido-link"' + (o.id ? ' id="' + o.id + '"' : '') + ' d="M' + P(o.from[0], o.from[1]) + ' L' + P(o.to[0], o.to[1]) + '" fill="none" ' + LINK[v] + ' stroke-linecap="round" stroke-linejoin="round"' + mk + '/>';
  }

  function Packet(o) {
    o = o || {}; var k = PKT[o.kind || 'req'] || PKT.req; var shape = o.shape || k.shape || 'circle';
    var body = shape === 'rect'
      ? '<rect x="-4.8" y="-4.8" width="9.6" height="9.6" rx="2.4" fill="' + k.fill + '" stroke="' + k.stroke + '" stroke-width="' + k.w + '"/>'
      : '<circle r="4.3" fill="' + k.fill + '" stroke="' + k.stroke + '" stroke-width="' + k.w + '"/>';
    return '<g class="ido-pkt"' + (o.id ? ' id="' + o.id + '"' : '') + ' transform="translate(' + n(o.x || 0) + ' ' + n(o.y || 0) + ')"' + (o.id && o.x == null ? ' style="opacity:0"' : '') + '>' + body + '</g>';
  }

  function defs() {
    var s = '<defs>';
    Object.keys(MATS).forEach(function (k) {
      var c = MATS[k];
      s += '<linearGradient id="ido-' + k + '-top" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="' + c[0] + '"/><stop offset="1" stop-color="' + c[1] + '"/></linearGradient>' +
        '<linearGradient id="ido-' + k + '-side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + c[2] + '"/><stop offset="1" stop-color="' + c[3] + '"/></linearGradient>' +
        '<linearGradient id="ido-' + k + '-round" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="' + c[0] + '"/><stop offset=".5" stop-color="' + c[2] + '"/><stop offset="1" stop-color="' + c[3] + '"/></linearGradient>';
    });
    s += '<linearGradient id="ido-screen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3d6f3"/><stop offset="1" stop-color="#C8B6E2"/></linearGradient>' +
      '<linearGradient id="ido-screen-glare" x1="0" y1="0" x2="1" y2="0.6"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>' +
      '<linearGradient id="ido-cyl-sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity=".35"/><stop offset=".55" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#493264" stop-opacity=".08"/></linearGradient>' +
      '<radialGradient id="ido-skin-light" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#fbe6d4"/><stop offset="1" stop-color="#DEAE8C"/></radialGradient>' +
      '<radialGradient id="ido-skin-mid" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#ECC4A2"/><stop offset="1" stop-color="#BD8861"/></radialGradient>' +
      '<radialGradient id="ido-skin-deep" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#C49270"/><stop offset="1" stop-color="#83553A"/></radialGradient>' +
      '<radialGradient id="ido-globe" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#e4f3fb"/><stop offset=".6" stop-color="#A9D3EC"/><stop offset="1" stop-color="#7FAED0"/></radialGradient>' +
      '<filter id="ido-blur-sm" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2"/></filter>' +
      '<filter id="ido-blur-md" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>' +
      '<filter id="ido-blur-lg" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6.5"/></filter>' +
      '<marker id="ido-arrow" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M1,1.2 L9,5 L1,8.8 Z" fill="' + TXT + '" stroke="' + PRO.tone(INK) + '" stroke-width="0.62" stroke-linejoin="round"/></marker>' +
      '<marker id="ido-arrow-muted" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="6.4" markerHeight="6.4" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M1,1.2 L9,5 L1,8.8 Z" fill="#a59c90" stroke="#a59c90" stroke-width="0.8" stroke-linejoin="round"/></marker>' +
      '<pattern id="ido-iso-grid" patternUnits="userSpaceOnUse" x="0" y="-7" width="28" height="14"><path d="M0 7 L14 0 L28 7 L14 14 Z" fill="none" stroke="#A9B4C8" stroke-opacity=".3" stroke-width="0.64"/></pattern>';
    return s + PRO.defs + '</defs>';
  }

  // The floor reaches far past the viewBox (the SVG overflows), so it takes no clicks: a mask does not stop hit-testing.
  function grid(cx, cy, r) {
    var id = 'ido-fade-' + (++uid);
    return '<defs><radialGradient id="' + id + '-g" gradientUnits="userSpaceOnUse" cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r) + '" gradientTransform="translate(' + n(cx) + ' ' + n(cy) + ') scale(1 0.6) translate(' + n(-cx) + ' ' + n(-cy) + ')">' +
      '<stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff" stop-opacity=".92"/><stop offset=".78" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' +
      '<mask id="' + id + '" maskUnits="userSpaceOnUse" x="-5000" y="-5000" width="10000" height="10000"><rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#' + id + '-g)"/></mask></defs>' +
      '<rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#ido-iso-grid)" mask="url(#' + id + ')" pointer-events="none"/>';
  }

  // Render a scene into an element. scene = { viewBox:[x,y,w,h], floor, links, packets, ents, over } (SVG strings).
  function Stage(el, scene) {
    var vb = scene.viewBox || [0, 0, 720, 400];
    var cx = vb[0] + vb[2] / 2, cy = vb[1] + vb[3] / 2;
    var svg = '<svg class="ido-stage-svg" xmlns="http://www.w3.org/2000/svg" viewBox="' + vb.join(' ') + '" preserveAspectRatio="xMidYMid meet" role="img"' + (scene.label ? ' aria-label="' + esc(scene.label) + '"' : '') + '>' +
      defs() + (scene.grid === false ? '' : grid(cx, cy, Math.max(vb[2], vb[3]) * 0.56)) +
      '<g class="layer-floor">' + (scene.floor || '') + '</g><g class="layer-links">' + (scene.links || '') + '</g>' +
      '<g class="layer-ents">' + (scene.ents || '') + '</g><g class="layer-packets">' + (scene.packets || '') + '</g><g class="layer-over">' + (scene.over || '') + '</g></svg>';
    if (el) { el.innerHTML = svg; var root = el.querySelector('svg'); if (root) { ringsDown(root); armsOffLinks(root); if (scene.snap !== false) snapEnds(root); if (scene.place !== false) placeLabels(root, (scene.links || '') + (scene.ents || '') + (scene.over || '')); } }
    return svg;
  }

  // Move a packet along a link path. Returns stop(). opts: { duration, back, loop, pause, onArrive }
  function animate(root, linkId, pktId, opts) {
    opts = opts || {};
    var esc = function (id) { return '#' + (window.CSS && CSS.escape ? CSS.escape(id) : id); };   // ids such as 1v start with a digit
    var path = root.querySelector(esc(linkId)), pkt = root.querySelector(esc(pktId));
    if (!path || !pkt || !path.getTotalLength) return function () {};
    var len = path.getTotalLength(), dur = opts.duration || 1300, pause = opts.pause == null ? 450 : opts.pause;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var raf = 0, t0 = 0, stopped = false;
    var ease = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
    var place = function (f) { var p = path.getPointAtLength(len * (opts.back ? 1 - f : f)); pkt.setAttribute('transform', 'translate(' + n(p.x) + ' ' + n(p.y) + ')'); };
    if (reduce) { place(1); return function () {}; }
    var tick = function (ts) {
      if (stopped) return; if (!t0) t0 = ts;
      var e = ts - t0, f = Math.min(1, e / dur);
      place(ease(f)); pkt.style.opacity = f >= 1 ? '0' : '1';
      if (f >= 1) { if (opts.onArrive) opts.onArrive(); if (opts.loop === false) return; if (e > dur + pause) t0 = ts; }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return function () { stopped = true; cancelAnimationFrame(raf); };
  }


  // ---- Grid geometry: snap objects to the floor grid, route links only along the two isometric axes ----
  // Grid nodes: x = 14i, y = 7j with i + j even (the 28 x 14 rhombus pattern of the floor).
  // Axes: U = down-right (1, .5), V = up-right (1, -.5). Objects are outlines: {x, y, a, t} (top-face centre,
  // half width, height) or {x, y, r} (a round node). Links aim at the centre of each object on one plane
  // (LH px below the top face) and stop where they first touch the drawn outline, so the arrowhead is never hidden.
  var LH = 14;
  var g = {
    LH: LH, step: [14, 7],
    box: function (x, y, a, t) { return { x: x, y: y, a: a, t: t }; },
    slab: function (x, y, a, t) { return { x: x, y: y, a: a || 84, t: t == null ? 16 : t }; }, block: function (x, y, a, t) { return { x: x, y: y, a: a || 56, t: t == null ? 46 : t }; }, drum: function (x, y, rx, h) { return { x: x, y: y, a: rx || 39.6, t: h || 42 }; },
    device: function (x, y) { return { x: x, y: y, a: 84, t: 16 }; },            // matches Device()
    // Server(): the bottom unit is the footprint; parts add the units above it (units, default 3, 17 px apart)
    server: function (x, y, a, units) { a = a || 40; var p = []; for (var i = 0; i < (units || 3); i++) p.push({ z: -17 * i, hu: a / 2, hv: a / 2, t: 13 }); return { x: x, y: y, a: a, t: 13, parts: p }; },
    dot: function (x, y, r) { return { x: x, y: y, r: r || 10 }; },
    onGrid: function (x, y) { var i = x / 14, j = y / 7; return Math.abs(i - Math.round(i)) < 1e-6 && Math.abs(j - Math.round(j)) < 1e-6 && (Math.round(i) + Math.round(j)) % 2 === 0; },
    snap: function (x, y) { var i = Math.round(x / 14), j = Math.round(y / 7); if ((i + j) % 2) j += (y / 7 > j ? 1 : -1); return [i * 14, j * 7]; },
    // step k cells along an axis from (x, y): axis 'U' | 'V' | '-U' | '-V'
    move: function (x, y, axis, k) { var d = { U: [14, 7], V: [14, -7], '-U': [-14, -7], '-V': [-14, 7] }[axis]; return [x + d[0] * k, y + d[1] * k]; }
  };
  // An outline is {x, y, a, t}: a square prism with half-width a. A long thing also gives hu and hv (half-lengths along
  // U and V, with a = hu + hv), so links stop at its real sides. A thing that is not one prism (a post on a base, coin
  // stacks, a balance) also lists parts: [{u, v, z, hu, hv, t}], each a prism whose top-face centre is u along U and v
  // along V from (x, y) and z px lower; links then stop at the first part they meet. a and t stay the whole thing's
  // footprint and height (geo.under places the name with them).
  function hulls(o) {
    if (!o.parts) return [hull(o)];
    return o.parts.map(function (q) { var u = q.u || 0, v = q.v || 0; return hull({ x: o.x + u + v, y: o.y + (q.z || 0) + (u - v) / 2, t: q.t, hu: q.hu, hv: q.hv }); });
  }
  function hull(o) {
    if (o.hu != null && o.hv != null) {
      var u = o.hu, v = o.hv, x = o.x, y = o.y, t = o.t, T = [x - u + v, y - (u + v) / 2], R = [x + u + v, y + (u - v) / 2], B = [x + u - v, y + (u + v) / 2], L = [x - u - v, y + (v - u) / 2];
      return [T, R, [R[0], R[1] + t], [B[0], B[1] + t], [L[0], L[1] + t], L];
    }
    var b = o.a / 2; return [[o.x, o.y - b], [o.x + o.a, o.y], [o.x + o.a, o.y + o.t], [o.x, o.y + b + o.t], [o.x - o.a, o.y + o.t], [o.x - o.a, o.y]];
  }
  function hitPoly(a, b, P) {
    var best = null, dx = b[0] - a[0], dy = b[1] - a[1];
    for (var i = 0; i < P.length; i++) {
      var p = P[i], q = P[(i + 1) % P.length], ex = q[0] - p[0], ey = q[1] - p[1], den = dx * ey - dy * ex;
      if (Math.abs(den) < 1e-9) continue;
      var s = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den, u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den;
      if (s >= 0 && s <= 1 && u >= 0 && u <= 1 && (best === null || s < best)) best = s;
    }
    return best === null ? null : [a[0] + dx * best, a[1] + dy * best];
  }
  var unit = function (d) { var l = Math.hypot(d[0], d[1]) || 1; return [d[0] / l, d[1] / l]; };
  // Polyline between two objects along the axes: straight when they share an axis line, else one bend.
  function route(o1, o2, prefer) {
    var c1 = [o1.x, o1.y + LH], c2 = [o2.x, o2.y + LH];
    var dx = o2.x - o1.x, dy = o2.y - o1.y, u = dx / 2 + dy, v = dx / 2 - dy, p;
    if (Math.abs(u) < 1 || Math.abs(v) < 1) p = [c1, c2];
    else if (prefer === 'V') p = [c1, [o1.x + v, o1.y - v / 2 + LH], c2];
    else p = [c1, [o1.x + u, o1.y + u / 2 + LH], c2];
    var clip = function (o, from, to) { if (o.r != null) { var w = unit([to[0] - from[0], to[1] - from[1]]); return [to[0] - w[0] * o.r, to[1] - w[1] * o.r]; } var best = null; hulls(o).forEach(function (H) { var q = hitPoly(from, to, H); if (q && (!best || Math.hypot(q[0] - from[0], q[1] - from[1]) < Math.hypot(best[0] - from[0], best[1] - from[1]))) best = q; }); return best || to; };
    var n = p.length; p[n - 1] = clip(o2, p[n - 2], p[n - 1]); p[0] = clip(o1, p[1], p[0]);
    return p;
  }
  function trim(p, g1, g2) {
    p = p.map(function (q) { return q.slice(); });
    var a = unit([p[1][0] - p[0][0], p[1][1] - p[0][1]]); p[0][0] += a[0] * g1; p[0][1] += a[1] * g1;
    var n = p.length, z = unit([p[n - 1][0] - p[n - 2][0], p[n - 1][1] - p[n - 2][1]]); p[n - 1][0] -= z[0] * g2; p[n - 1][1] -= z[1] * g2;
    return p;
  }
  function pathAt(p, f) {
    f = Math.max(0, Math.min(1, f)); var L = 0, i;
    for (i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    var tgt = L * f;
    for (i = 1; i < p.length; i++) { var l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (tgt <= l || i === p.length - 1) { var k = l ? Math.min(1, tgt / l) : 0; return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k]; } tgt -= l; }
    return p[p.length - 1];
  }
  // place(name, u, v, o, z): the object with the middle of its foot on the point (u, v) of the floor, z over it. The point (0, 0) is at (0, 0) of the svg.
  // o: the options of the object; o.scale makes any object larger or smaller.
  // the outline at (0, 0). Some objects get larger with an option, so their outline takes it too
  var GROWS = {
    Slab: function (o) { return g.slab(0, 0, o.a, o.t); }, Block: function (o) { return g.block(0, 0, o.a, o.t); }, Cylinder: function (o) { return g.drum(0, 0, o.rx, o.h); }, Server: function (o) { return g.server(0, 0, o.a, o.units); },
    Budget: function (o) { return Object.assign(g.budget(0, 0, o.cap), { hu: 16, hv: (o.cap || 16) * 7 + 3 }); }, Key: function (o) { return g.key(0, 0, o.stand); }, Card: function (o) { return g.card(0, 0, o.stand); }, Chunks: function (o) { return g.chunks(0, 0, (o.cards || [0, 0, 0]).length, o.over); }
  };
  function outline(name, o) { if (GROWS[name]) return GROWS[name](o || {}); var c = (window.IsoDiagram.library || []).filter(function (e) { return e.name === name; })[0], f = window.IsoDiagram.geo[c && c.geo || name.charAt(0).toLowerCase() + name.slice(1)]; if (!f) throw new Error('There is no object ' + name); return f(0, 0); }
  function place(name, u, v, o, z) {
    var D = window.IsoDiagram, k = o && o.scale || 1, q = Object.assign({}, o), m = outline(name, q), X = u + v, f = m.t == null ? m.r : m.t, Y = u / 2 - v / 2 - (z || 0); delete q.scale;
    if (k === 1) return D[name](Object.assign(q, { x: X, y: Y - f }));
    return '<g transform="translate(' + P(X, Y) + ') scale(' + k + ') translate(0 ' + n(-f) + ')">' + D[name](Object.assign(q, { x: 0, y: 0 })) + '</g>';
  }
  // scene(list): a whole picture from a list, back to front. Each entry is one of
  //   { is: 'Vault', at: [u, v, z], name: 'the safe', id: 'safe', ...options }   an object; name is a label in front of its foot; id is the name for links (default: is)
  //   { link: ['user', 'safe'], heads: 'end' | 'both' | 'none', variant: 'solid' | 'dashed' | 'off', text: 'asks' }   an arrow on the floor between two objects of the list
  //   { text: 'step 1', at: [u, v, z] }   a label alone
  //   { room: [U, V, H], at: [u, v], ground: 'wood' | 'tile', walls: ['#top', '#front', '#dark'], rug: [u0, u1, v0, v1] }   an empty room: the floor is 2U by 2V, the walls are H high
  function scene(list) {
    var at = {}, s = '', top = '', floor = '', links = [];
    var test = function (i, was, say) { if (/NaN|undefined/.test(s.slice(was)) && !/NaN|undefined/.test(JSON.stringify(list[i]))) throw new Error(part(i) + say); };
    var part = function (i) { return 'Line ' + (i + 1) + ' of the scene (' + (list[i].is || Object.keys(list[i])[0]) + '): '; };
    list.forEach(function (c, i) {
      var p = c.at || [0, 0], was = s.length, X = p[0] + p[1], Y = p[0] / 2 - p[1] / 2 - (p[2] || 0), o, k, l, m, h;
      if (c.link) { links.push(c); return; }
      if (c.room) { h = c.walls || ['#DCE6F2', '#A9BDDA', '#8DA3C4']; s += PRO.shell(X, Y, c.room[0], c.room[1], c.room[2] || 70, { t: h[0], m: h[1], d: h[2] }, { ground: c.ground || 'wood', rug: c.rug }); test(i, was, 'rug is [u0, u1, v0, v1], for example [-30, 30, -20, 20]'); return; }
      if (!c.is && c.text == null) throw new Error(part(i) + 'it needs is (the name of an object), text, link or room');
      if (!c.is) { top += Pill({ x: X, y: Y, text: c.text, tone: c.tone }); return; }
      o = Object.assign({}, c); ['is', 'at', 'name'].forEach(function (i) { delete o[i]; }); k = o.scale || 1; m = outline(c.is, o);
      s += place(c.is, p[0], p[1], o, p[2]); test(i, was, 'an option has a wrong value: ' + JSON.stringify(o));
      h = c.is === 'Person' ? [9, 9] : [m.hu || (m.a || m.r) / 2, m.hv || (m.a || m.r) / 2]; l = c.highlight ? 14 * k : 0;
      at[c.id || c.is] = { u: p[0], v: p[1], hu: h[0] * k, hv: h[1] * k, t: (m.t || m.r) * k, mark: l };
      // the name stands under the front edge: at the middle of a long thing this edge is higher than its lowest corner
      if (c.name) top += Pill({ x: X, y: Y + Math.min((h[0] + h[1]) / 2 * k, Math.min(h[0], h[1]) * k + measure(c.name) / 4) + l + 17, text: c.name });
    });
    // the arrows lie on the floor, so they are under all objects: straight, or along v and then along u
    links.forEach(function (c) {
      var e = c.link.map(function (i) { if (!at[i]) throw new Error('The link needs "' + i + '", but the list has only ' + Object.keys(at).join(', ')); return at[i]; }), a = e[0], b = e[1], du = b.u - a.u, dv = b.v - a.v, su = du < 0 ? -1 : 1, sv = dv < 0 ? -1 : 1, p, m, i, w,
        // how far an arrow stays away along u and along v. At its two back sides a thing also hides the floor behind it, as far as it is high
        gu = function (e, d) { return e.hu + Math.max(e.mark, d < 0 ? Math.min(e.hv, e.t) : 0); }, gv = function (e, d) { return e.hv + Math.max(e.mark, d > 0 ? Math.min(e.hu, e.t) : 0); };
      // the ways, the best first: straight, round one corner, straight where both feet lie side by side, a little across. The first one that has room for each part wins
      var ga = c.heads === 'both' ? 9 : 5, high = true, uA, uB, vA, vB, side = function (x, y, hx, hy) { var l = Math.max(x - hx, y - hy), r = Math.min(x + hx, y + hy); return r > l ? (l + r) / 2 : null; },
        ends = function () {
          uA = a.u + su * ((high ? gu(a, su) : a.hu + a.mark) + ga); uB = b.u - su * ((high ? gu(b, -su) : b.hu + b.mark) + 9);
          vA = a.v + sv * ((high ? gv(a, sv) : a.hv + a.mark) + ga); vB = b.v - sv * ((high ? gv(b, -sv) : b.hv + b.mark) + 9);
        },
        alongV = function (u) { return u != null && (vB - vA) * sv > 8 ? [[u, vA], [u, vB]] : null; }, alongU = function (v) { return v != null && (uB - uA) * su > 8 ? [[uA, v], [uB, v]] : null; },
        way = function () {
          ends();
          return (Math.abs(du) < Math.min(a.hu, b.hu) && alongV(a.u + du / 2)) || (Math.abs(dv) < Math.min(a.hv, b.hv) && alongU(a.v + dv / 2)) ||
            ((b.v - vA) * sv > 8 && (uB - a.u) * su > 8 && [[a.u, vA], [a.u, b.v], [uB, b.v]]) || ((b.u - uA) * su > 8 && (vB - a.v) * sv > 8 && [[uA, a.v], [b.u, a.v], [b.u, vB]]) ||
            alongV(side(a.u, b.u, a.hu, b.hu)) || alongU(side(a.v, b.v, a.hv, b.hv)) ||
            ((vB - vA) * sv > 9 && [[a.u + su * a.hu * .7, vA], [b.u - su * b.hu * .7, vB]]) || ((uB - uA) * su > 9 && [[uA, a.v + sv * a.hv * .7], [uB, b.v - sv * b.hv * .7]]);
        };
      p = way(); if (!p) { high = false; p = way(); }
      if (!p) throw new Error('There is no room for an arrow from "' + c.link[0] + '" to "' + c.link[1] + '": put them farther apart');
      p = p.map(function (q) { return [q[0] + q[1], q[0] / 2 - q[1] / 2]; });
      for (i = 1; i < p.length; i++) floor += Link({ from: p[i - 1], to: p[i], variant: c.variant, heads: c.heads === 'none' || i < p.length - 1 ? 'none' : c.heads === 'both' && p.length === 2 ? 'both' : 'end' });
      if (c.heads === 'both' && p.length > 2) floor += Link({ from: p[1], to: p[0], variant: c.variant, heads: 'end' });
      if (c.text) {   // the caption: over the arrow, a little to its free side; at a corner, outside of it
        w = measure(c.text) * 11.5 / 10.5;
        if (p.length === 2) { m = pathAt(p, .5); i = (p[1][0] - p[0][0]) * (p[1][1] - p[0][1]) < 0 ? -1 : 1; m = [m[0] + i * w / 4, m[1] - w / 8 - 10]; }
        else {   // the outside of the corner: on along the first part, and back along the second
          m = [p[1][0] - p[0][0], p[2][0] - p[1][0], p[1][1] - p[0][1], p[2][1] - p[1][1]].map(function (d) { return d < 0 ? -1 : 1; });
          m = m[0] === m[1] ? [p[1][0], p[1][1] + m[2] * 13] : [p[1][0] + m[0] * (w / 2 + 8), p[1][1]];
        }
        top += Pill({ x: m[0], y: m[1], text: c.text, bare: true });
      }
    });
    return floor + s + top;
  }
  // Connect(from, to, opts): a grid-routed link between two outlines. Returns { svg, pts }.
  // opts: heads 'end' (default) | 'both' | 'none'; variant; busy (green moving dots on top); prefer 'U' | 'V'; g1 = 4, g2 = 9 (gaps in px);
  // id: gives the whole route one path id for IsoDiagram.animate.
  var cn = 0;
  function Connect(o1, o2, o) {
    o = o || {}; var h = o.heads || 'end';
    // a head at the start (heads 'both') keeps the same gap as the end, so neither head touches its object
    var g1 = o.g1 == null ? (h === 'both' ? 9 : 4) : o.g1, g2 = o.g2 == null ? 9 : o.g2;
    var p = trim(route(o1, o2, o.prefer), g1, g2), s = '';
    for (var i = 1; i < p.length; i++) {
      var first = i === 1, last = i === p.length - 1;
      var hh = h === 'none' ? 'none' : h === 'both' ? (first && last ? 'both' : last ? 'end' : 'none') : (last ? 'end' : 'none');
      s += Link({ from: p[i - 1], to: p[i], heads: hh, variant: o.variant || 'solid' });
      if (h === 'both' && first && !last) s += Link({ from: p[1], to: p[0], heads: 'end', variant: o.variant || 'solid' });
      if (o.busy) s += Link({ from: p[i - 1], to: p[i], heads: 'none', variant: 'beat' });
    }
    // an invisible full-length path carrying the id, so IsoDiagram.animate(root, id, packetId) follows the whole route
    if (o.id) s += '<path id="' + o.id + '" d="M' + p.map(function (q) { return P(q[0], q[1]); }).join(' L') + '" fill="none" stroke="none"/>';
    // tag every path of this link for snapEnds(): the centres it aims at and the gaps, so Stage can move each headed end
    // to the object as it is really drawn
    var tag = ' data-cn="' + (++cn) + '" data-h="' + h + '" data-g="' + g1 + ',' + g2 + '" data-t="' + P(o2.x, o2.y + LH) + '" data-s="' + P(o1.x, o1.y + LH) + '"';
    s = s.replace(/<path (class="ido-link"|id=")/g, function (m, a) { return '<path' + tag + ' ' + a; });
    return { svg: s, pts: p };
  }
  // snapEnds(svg): an outline is only an estimate of the drawing. After Stage has drawn a scene, move each headed end of
  // a Connect link along its own line (so it stays on its axis) until it is its gap away from the first painted shape
  // of the objects: forward when it stops in the air, back when the head is under the object. Shadows, highlight
  // rings and faint shapes do not count. Without layout (no screen matrix) the links stay as Connect made them.
  // ringsDown(svg): a highlight ring is a mark on the floor, so it goes under the links (the floor layer): an arrow then
  // lands on its object over the ring, not under it. A ring inside a moved or scaled group stays where it is.
  function ringsDown(svg) {
    var ents = svg.querySelector('.layer-ents'), floor = svg.querySelector('.layer-floor'); if (!ents || !floor) return;
    ents.querySelectorAll('.iso-mark').forEach(function (e) {
      for (var a = e.parentNode; a && a !== ents; a = a.parentNode) if (a.getAttribute('transform')) return;
      floor.appendChild(e);
    });
  }
  function snapEnds(svg) {
    var paths = svg.querySelectorAll('[data-cn]'), ents = svg.querySelector('.layer-ents');
    if (!paths.length || !ents || !svg.getScreenCTM || !svg.getScreenCTM()) return;
    // measure the objects at rest: the pop-in animation scales them, so hold it off while measuring (the same frame)
    var pop = svg.querySelectorAll('.ido-enter'); pop.forEach(function (e) { e.style.animation = 'none'; });
    var toSvg = svg.getScreenCTM().inverse(), shapes = [];
    ents.querySelectorAll('path,polygon,rect,ellipse,circle').forEach(function (e) {
      var cs = getComputedStyle(e), f = cs.fill, sk = cs.stroke, nofill = f === 'none' || +cs.fillOpacity === 0;   // computed: outlines set in CSS count too
      if (nofill && (!sk || sk === 'none')) return;   // an outline with no fill still counts: a head must not cross it
      if (e.hasAttribute('data-cn') || e.getAttribute('marker-end') || e.getAttribute('marker-start') || e.closest('.ido-link')) return;   // a link drawn in this layer is not an object
      if (e.closest('.iso-mark')) return;   // a highlight ring
      for (var a = e; a && a !== ents; a = a.parentNode) { if (a.getAttribute('filter')) return; var op = a.getAttribute('opacity'); if (op != null && +op < 0.5 && a === e) return; }
      var m = e.getScreenCTM(); if (!m) return; m = toSvg.multiply(m);
      var bb; try { bb = e.getBBox(); } catch (x) { return; } if (!bb.width && !bb.height) return;
      var c = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]].map(function (q) { return new DOMPoint(q[0], q[1]).matrixTransform(m); });
      shapes.push({ e: e, fill: !nofill, stroke: !!sk && sk !== 'none', inv: m.inverse(), x0: Math.min.apply(0, c.map(function (q) { return q.x; })), x1: Math.max.apply(0, c.map(function (q) { return q.x; })), y0: Math.min.apply(0, c.map(function (q) { return q.y; })), y1: Math.max.apply(0, c.map(function (q) { return q.y; })) });
    });
    pop.forEach(function (e) { e.style.animation = ''; });
    var inside = function (x, y) {
      for (var i = 0; i < shapes.length; i++) {
        var S = shapes[i]; if (x < S.x0 || x > S.x1 || y < S.y0 || y > S.y1) continue;
        try { var q = new DOMPoint(x, y).matrixTransform(S.inv); if ((S.fill && S.e.isPointInFill(q)) || (S.stroke && S.e.isPointInStroke(q))) return true; } catch (er) {}
      }
      return false;
    };
    var pts = function (d) { var v = (d.match(/-?[\d.]+/g) || []).map(Number), r = []; for (var i = 0; i + 1 < v.length; i += 2) r.push([v[i], v[i + 1]]); return r; };
    var same = function (a, b) { return Math.abs(a[0] - b[0]) < 0.05 && Math.abs(a[1] - b[1]) < 0.05; };
    // the new position of the head at end T, coming from B, aiming at the centre C, gap G
    var place = function (T, B, C, G) {
      var len = Math.hypot(T[0] - B[0], T[1] - B[1]); if (len < 1) return T;
      var ux = (T[0] - B[0]) / len, uy = (T[1] - B[1]) / len, k;
      var at = function (k) { return [T[0] + ux * k, T[1] + uy * k]; };
      // the arrowhead is about 9 px long and 8 px wide: test its tip, its two back corners and its middle, against the
      // fill and the outline of every object, so a head that only grazes an edge or a corner also counts as under it
      // (a grid over the triangle: a link that runs along an object's edge has its tip on that edge, half the head under it)
      var head = function (k) { var x = T[0] + ux * k, y = T[1] + uy * k;
        for (var d = 0.6; d <= 9; d += 2.1) for (var j = -1; j <= 1; j++) { var w = j * 4 * d / 9;
          if (inside(x - ux * d - uy * w, y - uy * d + ux * w)) return true; }
        return false; };
      if (head(0)) {                                                 // the head is under the object: step back out of it
        for (k = 1; k < Math.min(len / 2, 80) && head(-k); k++);
        return at(-(k + G));
      }
      var far = Math.min(Math.max(0, (C[0] - T[0]) * ux + (C[1] - T[1]) * uy), 120), to = 0;
      for (k = 1; k <= far; k++) if (inside(T[0] + ux * k, T[1] + uy * k)) { to = k > G ? k - G : 0; break; }
      while (to > 0 && head(to)) to--;                               // a head that would graze an edge stops short of it
      return to ? at(to) : T;
    };
    var groups = {};
    paths.forEach(function (e) { (groups[e.getAttribute('data-cn')] = groups[e.getAttribute('data-cn')] || []).push(e); });
    Object.keys(groups).forEach(function (k) {
      var es = groups[k], e0 = es[0], h = e0.getAttribute('data-h'); if (h === 'none') return;
      var G = e0.getAttribute('data-g').split(',').map(Number), tc = e0.getAttribute('data-t').split(',').map(Number), sc = e0.getAttribute('data-s').split(',').map(Number);
      var full = es.filter(function (e) { return e.id; })[0], route = full ? pts(full.getAttribute('d')) : null;
      if (!route) { route = []; es.forEach(function (e) { if (e.getAttribute('marker-end') || e.getAttribute('marker-start')) { var q = pts(e.getAttribute('d')); if (!route.length) route = q; else if (same(route[route.length - 1], q[0])) route = route.concat(q.slice(1)); } }); }
      if (route.length < 2) return;
      var n = route.length, moves = [[route[n - 1], place(route[n - 1], route[n - 2], tc, G[1])]];
      if (h === 'both') moves.push([route[0], place(route[0], route[1], sc, G[0])]);
      es.forEach(function (e) {
        var q = pts(e.getAttribute('d')), changed = false;
        q = q.map(function (p) { for (var i = 0; i < moves.length; i++) if (same(p, moves[i][0])) { changed = true; return moves[i][1]; } return p; });
        if (changed) e.setAttribute('d', 'M' + q.map(function (p) { return P(p[0], p[1]); }).join(' L'));
      });
    });
  }
  // A closed gate's arm must lie across the road, never along a link (it would hide the link's arrowhead). A gate that
  // does not name its axis gets the first of U, -V, V, -U whose arm stays 8 units clear of every link.
  function armsOffLinks(svg) {
    var arms = svg.querySelectorAll('path.ido-arm[data-gx]'); if (!arms.length) return;
    var segs = [];
    svg.querySelectorAll('.layer-links path, path[data-cn], path.ido-link').forEach(function (p) {
      if (p.closest('.ido-seq') || !p.getTotalLength) return; var L = p.getTotalLength();
      for (var l = 0; l <= L; l += 3) { var a = p.getPointAtLength(l); segs.push([a.x, a.y]); }
    });
    var byGate = {};
    arms.forEach(function (e) { var k = e.getAttribute('data-gx') + ',' + e.getAttribute('data-gy'); (byGate[k] = byGate[k] || []).push(e); });
    Object.keys(byGate).forEach(function (k) {
      var x = +k.split(',')[0], y = +k.split(',')[1];
      var dirs = [[1, .5], [-1, .5], [1, -.5], [-1, -.5]], pick = null;
      for (var i = 0; i < dirs.length && !pick; i++) {
        var dx = dirs[i][0], dy = dirs[i][1], clear = true;
        for (var t = 8; t <= 46 && clear; t += 4) { var px = x + dx * t, py = y + dy * t;
          for (var j = 0; j < segs.length; j++) if (Math.abs(segs[j][0] - px) < 8 && Math.abs(segs[j][1] - py) < 8) { clear = false; break; } }
        if (clear) pick = dirs[i];
      }
      if (!pick || pick === dirs[0]) return;
      var d = 'M' + n(x + pick[0] * 6) + ' ' + n(y + pick[1] * 6) + ' L' + n(x + pick[0] * 46) + ' ' + n(y + pick[1] * 46);
      byGate[k].forEach(function (e) { e.setAttribute('d', d); });
    });
  }
  // Label cards keep clear of 3D objects, of lines and of each other (owner rule): a card that touches one moves up or
  // down by the least step that clears it (at most 40 units), checked against the drawing at rest. The result is kept
  // per drawing, so a video that draws the same scene 30 times a second measures it once.
  var placed = {};
  function placeLabels(svg, key) {
    var over = svg.querySelector('.layer-over'), ents = svg.querySelector('.layer-ents'); if (!over || !svg.getScreenCTM || !svg.getScreenCTM()) return;
    var pills = [].slice.call(over.querySelectorAll('.ido-pill:not(.ido-cap)')); if (!pills.length) return;
    var h = 0; for (var i = 0; i < key.length; i++) h = (h * 31 + key.charCodeAt(i)) | 0; h = key.length + ':' + h;
    var apply = function (m) { pills.forEach(function (p, i) { if (m[0][i] || m[1][i]) p.setAttribute('transform', 'translate(' + n(m[0][i]) + ' ' + n(m[1][i]) + ')'); }); };
    if (placed[h]) return apply(placed[h]);
    var pop = svg.querySelectorAll('.ido-enter'); pop.forEach(function (e) { e.style.animation = 'none'; });
    var toSvg = svg.getScreenCTM().inverse(), vb = svg.viewBox.baseVal;
    var faded = function (e, top) { for (var a = e; a && a !== top; a = a.parentNode) { var o = a.getAttribute && a.getAttribute('opacity'); if (o != null && +o < 0.5) return true; } return false; };
    var shapes = [];
    if (ents) ents.querySelectorAll('path,polygon,rect,ellipse,circle').forEach(function (e) {
      var f = e.getAttribute('fill'), arm = e.classList.contains('ido-arm'); if (!arm && (!f || f === 'none' || e.getAttribute('fill-opacity') === '0')) return;
      if (e.hasAttribute('data-cn') || e.getAttribute('marker-end') || e.closest('.ido-link') || e.closest('.ido-seq')) return;
      if (e.closest('.iso-mark')) return;
      for (var a = e; a && a !== ents; a = a.parentNode) if (a.getAttribute('filter')) return;
      if (faded(e, ents)) return;
      var m = e.getScreenCTM(); if (!m) return; m = toSvg.multiply(m); var bb; try { bb = e.getBBox(); } catch (x) { return; }
      var c = [[bb.x, bb.y], [bb.x + bb.width, bb.y + bb.height], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y]].map(function (q) { return new DOMPoint(q[0], q[1]).matrixTransform(m); });
      shapes.push({ e: e, arm: arm, inv: m.inverse(), x0: Math.min.apply(0, c.map(function (q) { return q.x; })), x1: Math.max.apply(0, c.map(function (q) { return q.x; })), y0: Math.min.apply(0, c.map(function (q) { return q.y; })), y1: Math.max.apply(0, c.map(function (q) { return q.y; })) });
    });
    var pts = [];
    svg.querySelectorAll('path.ido-link, path[data-cn], path[marker-end], path[marker-start]').forEach(function (p) {
      if (p.getAttribute('stroke') === 'none' || faded(p, svg) || !p.getTotalLength) return;
      if (p.closest('.ido-seq') && !p.getAttribute('marker-end') && !p.getAttribute('marker-start')) return;   // a lifeline: labels may cross it
      var m = p.getScreenCTM(); if (!m) return; m = toSvg.multiply(m); var L = p.getTotalLength();
      for (var l = 0; l <= L; l += 3) { var a = p.getPointAtLength(l); pts.push(new DOMPoint(a.x, a.y).matrixTransform(m)); }
    });
    var boxes = pills.map(function (p) {
      var r = p.querySelector('rect'); if (!r || faded(p, svg)) return null; var m = toSvg.multiply(r.getScreenCTM()), bb = r.getBBox();
      var a = new DOMPoint(bb.x, bb.y).matrixTransform(m), b = new DOMPoint(bb.x + bb.width, bb.y + bb.height).matrixTransform(m);
      return { x0: Math.min(a.x, b.x), y0: Math.min(a.y, b.y), x1: Math.max(a.x, b.x), y1: Math.max(a.y, b.y) };
    });
    var GAP = 6, dxs = pills.map(function () { return 0; }), dys = pills.map(function () { return 0; });
    // a list of cards (aligned on one edge or the centre, a step apart) opens up to the gap, about its middle
    var spread = function (ax) {
      var lo = ax ? 'x0' : 'y0', hi = ax ? 'x1' : 'y1', clo = ax ? 'y0' : 'x0', chi = ax ? 'y1' : 'x1', D = ax ? dxs : dys, used = {};
      var same = function (a, b) { return ax ? Math.abs((a.y0 + a.y1) - (b.y0 + b.y1)) < 3 : (Math.abs(a.x0 - b.x0) < 2 || Math.abs(a.x1 - b.x1) < 2 || Math.abs((a.x0 + a.x1) - (b.x0 + b.x1)) < 3); };
      boxes.forEach(function (B, i) {
        if (!B || used[i]) return; var run = [i]; used[i] = 1;
        for (var grew = true; grew;) { grew = false;
          boxes.forEach(function (C, k) { if (!C || used[k]) return;
            for (var r = 0; r < run.length; r++) { var A = boxes[run[r]], g = C[lo] > A[lo] ? C[lo] - A[hi] : A[lo] - C[hi];
              if (same(A, C) && g > -3 && g < GAP && A[clo] < C[chi] && C[clo] < A[chi]) { run.push(k); used[k] = 1; grew = true; return; } } });
        }
        if (run.length < 2) return; run.sort(function (a, b) { return boxes[a][lo] - boxes[b][lo]; });
        var sh = [0]; for (var r = 1; r < run.length; r++) { var g = boxes[run[r]][lo] - boxes[run[r - 1]][hi]; sh.push(sh[r - 1] + Math.max(0, GAP + .5 - g)); }
        var mid = sh[sh.length - 1] / 2; run.forEach(function (k, r) { D[k] += sh[r] - mid; });
      });
    };
    spread(0); spread(1);
    var clash = function (i, dx, dy) {
      var B = boxes[i], x0 = B.x0 + dx + 2, x1 = B.x1 + dx - 2, y0 = B.y0 + dy + 2, y1 = B.y1 + dy - 2, k, x, y, G2 = GAP - .25;
      if (vb && vb.height && (B.y0 + dy < vb.y + 4 || B.y1 + dy > vb.y + vb.height - 4 || B.x0 + dx < vb.x + 4 || B.x1 + dx > vb.x + vb.width - 4)) return true;   // 4 units inside the stage edge
      for (k = 0; k < boxes.length; k++) { var o = boxes[k]; if (k === i || !o) continue; var ox = dxs[k], oy = dys[k];
        if (B.x0 + dx < o.x1 + ox + G2 && o.x0 + ox < B.x1 + dx + G2 && B.y0 + dy < o.y1 + oy + G2 && o.y0 + oy < B.y1 + dy + G2) return true; }
      for (k = 0; k < pts.length; k++) { var q = pts[k]; if (q.x > x0 && q.x < x1 && q.y > y0 && q.y < y1) return true; }
      for (k = 0; k < shapes.length; k++) { var S = shapes[k]; if (S.x1 < x0 || S.x0 > x1 || S.y1 < y0 || S.y0 > y1) continue;
        for (x = x0; x <= x1; x += 4) for (y = y0; y <= y1; y += 4) { try { var q2 = new DOMPoint(x, y).matrixTransform(S.inv); if (S.arm ? S.e.isPointInStroke(q2) : S.e.isPointInFill(q2)) return true; } catch (er) {} } }
      return false;
    };
    boxes.forEach(function (B, i) {
      if (!B) return; var bx = dxs[i], by = dys[i]; if (!clash(i, bx, by)) return;
      for (var d = 2; d <= 40; d += 2) {
        if (!clash(i, bx, by + d)) { dys[i] = by + d; return; } if (!clash(i, bx, by - d)) { dys[i] = by - d; return; }
        if (!clash(i, bx + d, by)) { dxs[i] = bx + d; return; } if (!clash(i, bx - d, by)) { dxs[i] = bx - d; return; }
      }
    });
    pop.forEach(function (e) { e.style.animation = ''; });
    placed[h] = [dxs, dys]; apply(placed[h]);
  }
  g.route = route; g.hull = hull; g.hulls = hulls; g.pathAt = pathAt; g.snapEnds = snapEnds; g.placeLabels = placeLabels;
  g.pathMid = function (p) { return pathAt(p, .5); };
  g.under = function (o, extra) { return (o.r != null ? o.y + LH + o.r + 18 : o.y + o.a / 2 + o.t + 20) + (extra || 0); };  // y of a label pill under an object

  // the width of a text at 10.5 px, semi-bold. A page can put its own function here that measures with a canvas
  function measure(t) { var w = 0; String(t).split('').forEach(function (c) { w += /[MW@%mw]/.test(c) ? .88 : /[A-Z]/.test(c) ? .7 : /[iljtfrI.,:;'!|() ]/.test(c) ? .34 : /[0-9]/.test(c) ? .62 : .57; }); return w * 10.5; }
  window.IsoDiagram = {
    measure: measure,
    Stage: Stage, Slab: Slab, Device: Device, Block: Block, Cylinder: Cylinder, Server: Server,
    Link: Link, Connect: Connect, place: place, scene: scene, geo: g, Packet: Packet, Pill: Pill, icon: icon, defs: defs, grid: grid, animate: animate,
    materials: Object.keys(MATS), materialStops: MATS, packetKinds: Object.keys(PKT), tones: Object.keys(TONES), icons: Object.keys(ICONS)
  };
})();

