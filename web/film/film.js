/* iso-objects 295c1b916e9a: a copy from the store (iso.py pull). Change it in the store, not here. */
/* shapes.js: the one place for the look of all isometric objects. It makes window.PROFilm.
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
  function base(U, V) { return window.PROFilm.sunk = (U + V) * 14 / 118; }   // PRO.sunk: how far the last base goes below the floor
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
  window.PROFilm = { K: K, arc: arc, side: side, frontD: frontD, base: base, mark: mark, lit: lit, MARK: MARK, sunk: 0, hand: grip, wears: WEARS, cuts: Object.keys(CUTS), roof: roof, hip: hip, awning: awning, wheel: wheel, wear: wear, apron: apron, hats: Object.keys(HATS), still: still, newId: newId, def: def, line: line, tone: tone, poly: poly, seam: seam, rad: rad, held: held, across: across, ringD: ringD, frontD: frontD, strip: strip, trace: function (l) { TRACE = l; }, mix: mix, far: far, apart: apart, plate: plate, run: run, soften: soften, shell: shell, door: door, gable: gable, glass2: glass, hang: hang, cyl: cyl, bush: bush, planter: planter, well: well, vent: vent, shade: shade, foot: foot, groove: groove, drawer: drawer, stroke: stroke, seg: seg, sun: sun, rug: rug, rg: rg, glassDoor: glassDoor, panes: panes, view: view, edge: edge, hexmix: mix, lin: lin, at: at, ringUV: ringUV, W: W, OAK: OAK, HL: HL, n: n, box: box, face: face, onU: onU, onV: onV, shadow: shadow, r: r, glass: glass, lw: function (v) { return n(LW * v); }, T: T, Q: Q, draw: function (name, x, y, k, o) { LW = 1.15 / k; return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + K[name](0, 0, o || {}) + '</g>'; },
    defs: '<linearGradient id="ao" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#5F7391" stop-opacity="0"/><stop offset="1" stop-color="#5F7391" stop-opacity=".13"/></linearGradient><filter id="hang" x="-20%" y="-20%" width="150%" height="150%"><feGaussianBlur stdDeviation="1.7"/></filter><filter id="sun" x="-10%" y="-10%" width="120%" height="120%"><feGaussianBlur stdDeviation=".9"/></filter><filter id="blank" x="-5%" y="-5%" width="110%" height="110%"><feComponentTransfer in="SourceAlpha" result="a"><feFuncA type="discrete" tableValues="0 0 0 0 0 0 0 1"/></feComponentTransfer><feFlood flood-color="#F4F1EB"/><feComposite in2="a" operator="in"/></filter><filter id="soft" x="-30%" y="-30%" width="160%" height="170%"><feGaussianBlur stdDeviation="5"/></filter><filter id="softs" x="-200%" y="-200%" width="500%" height="500%"><feGaussianBlur stdDeviation="5"/></filter><filter id="soft2" x="-40%" y="-60%" width="180%" height="220%"><feGaussianBlur stdDeviation="1.6"/></filter><filter id="lift" x="-10%" y="-10%" width="120%" height="125%"><feDropShadow dx="0" dy="5" stdDeviation="9" flood-color="#17233F" flood-opacity=".10"/></filter>' };
})();

/* @ds-bundle: {"format":4,"namespace":"IsoDiagram","components":[{"name":"Stage"},{"name":"Slab"},{"name":"Device"},{"name":"Block"},{"name":"Cylinder"},{"name":"Server"},{"name":"Link"},{"name":"Connect"},{"name":"Packet"},{"name":"Pill"}]} */
/* bundle.js: the stage, the links and the basic blocks of a lesson diagram. Load after shapes.js. The look of a block comes from PRO (shapes.js);
   the page sets the colours of lines and labels with iso.css or with its own CSS. */
(function () {
  'use strict';
  var UX = 0.894, UY = 0.447; // unit vector along a 2:1 isometric edge
  var PRO = window.PROFilm, INK = '#3F4E72', TXT = '#24314F', SHADOW = '#1B2B4D';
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
    var M = window.IsoDiagramFilm && window.IsoDiagramFilm.measure, maxW = 2 * a - 16, fs = 13, wide = 0;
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
    var FS = (window.IsoDiagramFilm && window.IsoDiagramFilm.pillSize) || 11.5, txt = String(o.text || ''); var tw = (window.IsoDiagramFilm && window.IsoDiagramFilm.measure ? window.IsoDiagramFilm.measure(txt) : txt.length * 6.3) * FS / 10.5; var iw = o.icon ? 15 : 0;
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
  function outline(name, o) { if (GROWS[name]) return GROWS[name](o || {}); var c = (window.IsoDiagramFilm.library || []).filter(function (e) { return e.name === name; })[0], f = window.IsoDiagramFilm.geo[c && c.geo || name.charAt(0).toLowerCase() + name.slice(1)]; if (!f) throw new Error('There is no object ' + name); return f(0, 0); }
  function place(name, u, v, o, z) {
    var D = window.IsoDiagramFilm, k = o && o.scale || 1, q = Object.assign({}, o), m = outline(name, q), X = u + v, f = m.t == null ? m.r : m.t, Y = u / 2 - v / 2 - (z || 0); delete q.scale;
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
  window.IsoDiagramFilm = {
    measure: measure,
    Stage: Stage, Slab: Slab, Device: Device, Block: Block, Cylinder: Cylinder, Server: Server,
    Link: Link, Connect: Connect, place: place, scene: scene, geo: g, Packet: Packet, Pill: Pill, icon: icon, defs: defs, grid: grid, animate: animate,
    materials: Object.keys(MATS), materialStops: MATS, packetKinds: Object.keys(PKT), tones: Object.keys(TONES), icons: Object.keys(ICONS)
  };
})();


;/* iso-objects 830e7c3ac513: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- Isometric Lesson Diagrams · object library ----
   Real things drawn on the same floor grid, so a picture reads at a glance and stays in memory:
   a person looks like a person, a stack of pages like documents, a model like a chip.
   Load after the core bundle. Every object takes {x, y} = the top-face centre of its outline (a grid node),
   exactly like Block, so geo.<name>(x, y) gives the outline for Connect and geo.under.
   Look here before you draw a new thing; add what is missing, with an outline and a catalog entry. */
(function () {
  'use strict';
  var PRO = window.PROFilm, D = window.IsoDiagramFilm, G = D.geo, MATS = D.materialStops;
  var INK = '#52618A', TXT = '#24314F', SHADOW = '#1B2B4D';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = PRO.poly;
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up. u and v are horizontal projections.
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var PAPER = { top: '#FFFFFF', side: '#D9DFEA' };
  var WOOD = { top: '#EAD9C0', side: '#D3B68F' };
  var DARK = { top: '#4C5A78', side: '#36425C' };

  function fills(mat) {
    if (typeof mat === 'string' && NAMED[mat]) mat = NAMED[mat];
    if (mat && typeof mat === 'object') return { top: mat.top, side: mat.side || mat.top, round: mat.round || mat.side || mat.top };
    if (MATS[mat]) return { top: 'url(#ido-' + mat + '-top)', side: 'url(#ido-' + mat + '-side)', round: 'url(#ido-' + mat + '-round)' };
    return { top: mat, side: mat, round: mat };
  }
  // Face transforms: draw flat things in local coordinates, the system maps them onto the face.
  //   top face of a prism at (x, y):  local (a, b) = a along U, b along V
  //   left face (front, along U):     local (a, z) = a along U, z down from the top edge
  //   right face (along V):           local (b, z)
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  var NS = ' vector-effect="non-scaling-stroke"';

  // The colours of a material for shapes.js: { t top, l front, r side }. mat: a name of D.materialStops, { top, side }, or one colour.
  // names that a page can give for a colour, next to the materials: calm tones, not the loud ones of CSS
  var NAMED = { teal: '#7FB0AC', navy: '#5A6B8C', red: '#CF8376', pink: '#D9A3B0', brown: '#A98A6C', grey: '#B4BECE', gray: '#B4BECE', white: '#F1F4F9', black: '#4A5670', sand: '#E3CDA8', olive: '#A3AD7C' };
  function toned(mat) {
    if (typeof mat === 'string' && NAMED[mat]) mat = NAMED[mat];
    var m = MATS[mat]; if (m) return { t: m[0], l: m[2], r: m[3] };
    var top = mat && typeof mat === 'object' ? mat.top : mat, sd = mat && typeof mat === 'object' && mat.side || top, hexed = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i, u = /^url\(#ido-(\w+)-/.exec(top || '');
    if (u && MATS[u[1]]) return toned(u[1]);
    // a word that is no material and no colour of CSS: a pale block and a warning, not a black one
    if (typeof top === 'string' && /^[a-z]+$/i.test(top) && !(window.CSS && CSS.supports && CSS.supports('color', top))) { if (!toned[top]) { toned[top] = 1; console.warn('iso-objects: there is no material "' + top + '". Use a colour, { top, side } or one of: ' + Object.keys(MATS).join(', ')); } return toned('slab'); }
    if (!hexed.test(top)) return { t: top || '#E6EBF2', l: sd || top || '#C7D0DE', r: sd || top || '#A9B4C8' };
    if (!hexed.test(sd)) sd = top;
    return { t: top, l: sd === top ? PRO.mix(sd, '#2B3A5C', .12) : sd, r: PRO.mix(sd, '#2B3A5C', sd === top ? .26 : .17) };
  }
  // A block with round corners: top-face centre (x, y), half extents hu along U and hv along V, height h.
  // o: shadow (false: none), R (the radius of its corners). Older calls also pass sw, sdy and sop: they have no effect now.
  function prism(x, y, hu, hv, h, mat, o) { o = o || {}; return (o.shadow === false ? '' : PRO.shade(x, y + h, -hu, hu, -hv, hv, 0, .3)) + PRO.box(x, y + h, -hu, hu, -hv, hv, 0, h, toned(mat), o.R === undefined ? {} : { R: o.R }); }
  // An upright cylinder: top ellipse centre (x, y), radius rx, height h. o.in: the colour of what is in it.
  function cyl(x, y, rx, h, mat, o) { o = o || {}; return (o.shadow ? PRO.shade(x, y + h, -rx * .64, rx * .64, -rx * .64, rx * .64, 0, .3) : '') + PRO.cyl(x, y + h, 0, 0, rx / 1.4142, 0, h, toned(mat), o.in ? { in: o.in } : {}); }
  // The green floor ring that marks an active object (same look as Block's highlight).
  function ring(x, fy, hu, hv) { return PRO.mark(x, fy, hu, hv); }
  // An outline part for an upright drum (a cyl() or a Cylinder) of radius r whose top ellipse centre is z px under the
  // outline top, h high, u and v off the centre: the prism whose silhouette touches the drum's ellipses along the slope
  // of the links, so a link along U or V meets the part exactly where it meets the drawn drum, or a little before.
  function drum(u, v, z, r, h) { var e = r * (Math.SQRT1_2 - .5); return { u: u, v: v, z: z - e, hu: r / 2, hv: r / 2, t: h + 2 * e }; }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }

  /* ---------- Shared parts of the drawings (also for the things files) ---------- */
  // a soft round shadow on the floor under a round or a narrow thing
  PRO.pool = function (x, y, rx, k) { var g = PRO.def('radialGradient', '><stop offset="0" stop-color="#1B2B4D" stop-opacity="' + (k || .34) + '"/><stop offset=".55" stop-color="#1B2B4D" stop-opacity="' + n((k || .34) * .62) + '"/><stop offset="1" stop-color="#1B2B4D" stop-opacity="0"/>'); return '<defs>' + g.d + '</defs><ellipse class="iso-shadow" cx="' + n(x + 1.6) + '" cy="' + n(y + 1.2) + '" rx="' + n(rx * 1.2) + '" ry="' + n(rx * .6) + '" fill="url(#' + g.id + ')" filter="url(#soft2)"/>'; };
  // a flat plate with round corners and a line in the darker tone of its fill
  PRO.rr = function (a, z, w, h, f, R, sw) { return '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(R === undefined ? Math.min(1.8, Math.min(w, h) * .3) : R) + '" fill="' + f + '"' + (sw === 0 ? '' : PRO.line(f, sw || .7)) + '/>'; };
  // a round bar along a path: a darker line, the colour, a light on it
  PRO.rod = function (d, w, c) { return PRO.stroke(d, PRO.tone(c), w + 1.3) + PRO.stroke(d, c, w) + '<g transform="translate(' + n(-w * .16) + ' ' + n(-w * .16) + ')">' + PRO.stroke(d, PRO.mix(c, '#FFFFFF', .6), Math.max(.5, w * .26), .75) + '</g>'; };
  // an open place in a front face, d deep: the back, the wall at one side, the floor. In the space of the face; m -1: on the right face
  PRO.WOODHOLE = { b: '#927B63', s: '#7F6A54', f: '#C2A98A' }; PRO.DARKHOLE = { b: '#55637F', s: '#46536E', f: '#8592AA' };
  PRO.hole = function (a, z, w, h, d, c, o) {
    o = o || {}; c = c || PRO.WOODHOLE; var R = o.R || 1.5, b = z + h, s = '';
    if (o.m === -1) return '<g transform="scale(-1 1)">' + PRO.hole(-a - w, z, w, h, d, c, { R: R, line: o.line, lw: o.lw }) + '</g>';
    s = '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + R + '" fill="' + c.b + '"/><path d="M' + n(a) + ',' + n(z + R) + ' Q' + n(a) + ',' + n(z) + ' ' + n(a + R) + ',' + n(z) + ' H' + n(a + d) + ' V' + n(b - d) + ' L' + n(a + R * .3) + ',' + n(b - R * .3) + ' Q' + n(a) + ',' + n(b - R * .6) + ' ' + n(a) + ',' + n(b - R) + ' Z" fill="' + c.s + '"/>';
    s += '<path d="M' + n(a + R * .3) + ',' + n(b - R * .3) + ' L' + n(a + d) + ',' + n(b - d) + ' H' + n(a + w) + ' V' + n(b - R) + ' Q' + n(a + w) + ',' + n(b) + ' ' + n(a + w - R) + ',' + n(b) + ' H' + n(a + R) + ' Z" fill="' + c.f + '"/><path d="M' + n(a + d) + ',' + n(z + .4) + ' H' + n(a + w - .4) + ' V' + n(z + 2.4) + ' H' + n(a + d) + ' Z" fill="#1B2B4D" fill-opacity=".12"/>';
    return s + '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + R + '" fill="none" stroke="' + (o.line || PRO.mix(c.s, '#2B3A5C', .3)) + '" stroke-width="' + (o.lw || .8) + '"/>';
  };
  // an upright disc, t thick, its middle at (0, 0) in the space of a front face; m -1: in the space of a right face. c: { f front, s side }
  PRO.disc = function (r, t, c, m) {
    var k = r * .7071, g = PRO.across([[0, c.s], [.6, PRO.mix(c.s, '#FFFFFF', .3)], [1, PRO.mix(c.s, '#2B3A5C', .16)]]), A = ' A' + n(r) + ',' + n(r) + ' 0 0 1 ', s = '<defs>' + g.d + '</defs><path d="M' + n(-k) + ',' + n(-k) + ' l' + t + ',' + (-t) + A + n(k + t) + ',' + n(k - t) + ' l' + (-t) + ',' + t + A + n(-k) + ',' + n(-k) + ' Z" fill="url(#' + g.id + ')"' + PRO.line(c.s, 1) + '/><circle r="' + n(r) + '" fill="' + c.f + '"' + PRO.line(c.s, .6) + '/>';
    return m === -1 ? '<g transform="scale(-1 1)">' + s + '</g>' : s;
  };
  // a star with round points, r: its radius
  PRO.star = function (x, y, r, f) { var p = [], i, t, q; for (i = 0; i < 10; i++) { q = i % 2 ? r * .48 : r; t = -Math.PI / 2 + i * Math.PI / 5; p.push([x + q * Math.cos(t), y + q * Math.sin(t)]); } return '<path d="' + PRO.poly(p) + '" fill="' + (f || '#EBC063') + '"' + PRO.line(f || '#EBC063', .8) + ' stroke-linejoin="round"/>'; };
  // something that lies on a D.Person, in the space of the figure (feet at 0,0; head at -80; it looks to the right)
  PRO.onPerson = function (o, s) { return '<g transform="translate(' + n(o.x) + ' ' + n(o.y + 40) + ') scale(' + (o.face === 'left' ? -.74 : .74) + ' .74)">' + s + '</g>'; };
  var STEEL = { top: '#DDE4EE', side: '#A9B4C8' };

  /* ---------- People ---------- */
  var ROLES = {
    person: { shirt: 'blue', legs: '#585e72', hair: '#3A2F2B', skin: 'mid' },
    customer: { shirt: 'orange', legs: '#585e72', hair: '#3A2F2B', skin: 'mid', hold: 'phone', cut: 'curly', wears: 'shirt' },
    student: { shirt: 'blue', legs: '#474d66', hair: '#2B2523', skin: 'light', hat: 'grad', hold: 'book', wears: 'hoodie' },
    librarian: { shirt: 'green', legs: '#6b5a4a', hair: '#9aa0aa', skin: 'deep', glasses: true, bun: true, hold: 'books', wears: 'cardigan' },
    engineer: { shirt: 'purple', legs: '#3f4456', hair: '#1f1a17', skin: 'dark', hold: 'laptop', cut: 'crop', wears: 'hoodie' },
    agent: { shirt: 'yellow', legs: '#4f5568', hair: '#593A26', skin: 'light', headset: true, wears: 'shirt' },
    teacher: { shirt: 'purple', legs: '#4a4f62', hair: '#694A34', skin: 'deep', glasses: true, hold: 'book', wears: 'blazer' },
    bot: { shirt: { top: '#eef1f5', side: '#c9d0da', round: '#d9dfe7' }, legs: '#7d8597', robot: true }
  };
  var SKIN = { light: ['#E6BD9E', '#CDA083'], mid: ['#C99B7C', '#B08262'], deep: ['#A3775A', '#8C6248'], dark: ['#7A5238', '#5F3E2A'] };
  // Person: a standing adult. Outline {x, y, a: 20, t: 40}; feet at y + 40.
  // o: role (customer | student | librarian | engineer | agent | teacher | bot | person), face 'left' | 'right',
  //    shirt (a material or a colour), skin (light | mid | deep | dark), hair (its colour), cut (short | crop | curly | afro | bob | long | pony | bun | bald), legs,
  //    wears (jumper | shirt | hoodie | blazer | cardigan | tee | dress), tie (with a blazer), shoes (dark | white), glasses (true | 'sun'), patch (over one eye), bun, headset, hat (chef | cap | helmet | nurse | top | crown | knit | pirate | straw | party | grad) and hatC (its colour), beard,
  //    mood (gentle | happy | sad | wow; sad: true is the same as 'sad'), child (true: a child of about ten years),
  //    apron and scarf (true or a colour), coat (a white coat), sit (true: the person sits, on a seat 17 px over the floor that you draw first), long (long hair),
  //    hold (phone | book | books | laptop | none), pose (stand | carry | phone | type | hold | walk | raise | throw: what the far arm does), thing (an SVG string in the hand), on and behind (an SVG string in front of the person, or behind), highlight, enter, dim.
  function Person(o) {
    o = o || {}; var r = Object.assign({}, ROLES[o.role] || ROLES.person); Object.keys(o).forEach(function (k) { if (o[k] != null) r[k] = o[k]; });
    var c = toned(r.shirt), sk = SKIN[r.skin] || (/^#/.test(r.skin) ? [r.skin, PRO.mix(r.skin, '#5A3A2A', .22)] : SKIN.mid), hold = r.hold && r.hold !== 'none' ? r.hold : null, s = r.highlight ? ring(o.x, o.y + 40, 22, 22) : '';
    var deep = function (q) { return PRO.far(q) < 26 ? PRO.mix(q, '#2B3A5C', .16) : PRO.mix(q, '#2B3A5C', .06); }, thing = r.thing || (hold && hold !== 'phone' ? PRO.held(hold) : '');
    // a white shirt stays white; a shirt of a pale material takes the colour of its side, so that it is clear against the page
    var white = PRO.far(c.t) < 12 && PRO.far(c.l) < 22, top = white ? '#E4EAF3' : deep(c.l), low = white ? '#B9C5D8' : PRO.mix(deep(c.r), '#1F2A44', .08), legs = r.legs || '#36425C';
    var fig = r.robot ? PRO.K.Robot(0, 0, { top: white ? '#C9D3E6' : c.l, eyes: r.eyes, light: r.light, thing: thing }) :
      PRO.K.Figure(0, 0, { top: top, topD: low, pants: legs, pantsD: PRO.mix(legs, '#1B2438', .3), skin: sk[0], skinD: sk[1], hair: r.hair, bun: r.bun, long: r.long, cut: r.cut, wears: r.wears, tie: r.tie, shoes: r.shoes, beard: r.beard, glasses: r.glasses, headset: r.headset, hat: r.hat, hatC: r.hatC, apron: r.apron, mood: r.mood || (r.sad ? 'sad' : ''), child: r.child, patch: r.patch, hatS: r.hatS, on: r.on, behind: r.behind, scarf: r.scarf, coat: r.coat, badge: r.badge, steth: r.steth, shorts: r.shorts, sit: r.sit ? 'legs' : 0, over: r.over, thing: thing, pose: r.pose || (hold === 'phone' ? 'phone' : thing ? 'carry' : 'stand') });
    s += '<g transform="translate(' + n(o.x) + ' ' + n(o.y + 40) + ') scale(' + (r.face === 'left' ? -.74 : .74) + ' .74)' + (r.sit ? ' translate(0 14)' : '') + '">' + fig + '</g>';
    return wrapG('ido-person', s, o);
  }

  /* ---------- Things ---------- */
  // Docs: a stack of pages on a folder. Outline {a: 30, t: 16}. o.count adds a small "× n" tab.
  function Docs(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 16, 22, 22);
    s += prism(x, y + 9, 15, 12, 6, 'purple');
    for (var i = 0; i < 3; i++) s += prism(x - 2 + i * 1.6, y + 6.6 - i * 2.4, 12.6, 9.6, 2.2, PAPER, { shadow: false });
    var tx = x + 1.2, ty = y + 1.8;
    s += '<g transform="' + onTop(tx, ty) + '">' +
      '<rect x="-9" y="5" width="9" height="1.8" rx=".9" fill="#B59EDC"/>' +
      [1.6, -1.8, -5.2].map(function (b, k) { return '<rect x="-9" y="' + n(b) + '" width="' + [17, 14, 16][k] + '" height="1.5" rx=".75" fill="#A9B4C8"/>'; }).join('') + '</g>';
    if (o.count) { var c = Q(x, y + 9, 15, 0, -3); s += '<g transform="translate(' + n(c[0] + 3) + ' ' + n(c[1]) + ')"><rect x="-1" y="-7" width="' + n(15 + String(o.count).length * 7) + '" height="13" rx="6.5" fill="' + TXT + '"/><text x="' + n(6.5 + String(o.count).length * 3.5) + '" y="3" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="#FFFFFF">×' + esc(o.count) + '</text></g>'; }
    return wrapG('ido-docs', s, o);
  }
  // Shelf: a bookcase full of books (a handbook, a library, a knowledge base). Outline {a: 34, t: 50}.
  function Shelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 17, hv = 8, h = 50, s = '';
    if (o.highlight) s += ring(x, y + h, 26, 18);
    s += prism(x, y, hu, hv, h, WOOD);
    var COL = ['#AAC5E7', '#EDB689', '#CABBE3', '#B6D6A5', '#F2CE8F', '#E3A59D', '#9fc4c9'], g = '', k = 0;
    [5, 27].forEach(function (z) {
      g += PRO.hole(-13.4, z, 26.8, 18, 4);
      for (var a = -10.4; a < 9.6; k++) { var w = 2.7 + (k * 7 % 5) * .3, ht = 14 - (k * 3 % 4) * 1.1, c = COL[k % 7]; g += PRO.rr(a, z + 16.6 - ht, w, ht, c, .8, .6) + '<path d="M' + n(a + .7) + ',' + n(z + 19.4 - ht) + ' h' + n(w - 1.4) + '" stroke="#fff" stroke-opacity=".7" stroke-width=".9"/>'; a += w + .35; }
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-shelf', s, o);
  }
  // Model: an AI model as a chip with a small neural network printed on top. Outline {a: 38, t: 14}.
  // o.mat colours the printed plate (blue = normal, orange = guessing); o.label prints a word on the plate.
  function Model(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 19, h = 9, s = '';
    if (o.highlight) s += ring(x, y + h + 5, 28, 28);
    var pins = ''; for (var i = -12; i <= 12; i += 6) pins += PRO.rr(i - 1.4, h - 1, 2.8, 5, '#D9DFEA', .9, .6);
    s += PRO.shade(x, y + h + 3, -hu, hu, -hu, hu, 0, .34) + '<g transform="' + onLeft(x, y, hu) + '">' + pins + '</g><g transform="' + onRight(x, y, hu) + '">' + pins + '</g>';
    s += prism(x, y, hu, hu, h, { top: '#5A6884', side: '#46536E' }, { shadow: false });
    var plate = toned(o.mat || 'blue').t;
    s += '<path d="' + PRO.ringD(x, y, -14, 14, -14, 14, 3.4, 0) + '" fill="' + plate + '"' + PRO.line(plate, .7) + '/>';
    var Lr = [[-8.5, [-6, 0, 6]], [0, [-8, -2.7, 2.7, 8]], [8.5, [-6, 0, 6]]], net = '', ln = PRO.tone(plate);
    for (i = 0; i < 2; i++) Lr[i][1].forEach(function (b1) { Lr[i + 1][1].forEach(function (b2) { net += 'M' + Lr[i][0] + ',' + b1 + ' L' + Lr[i + 1][0] + ',' + b2 + ' '; }); });
    net = '<path d="' + net + '" stroke="' + ln + '" stroke-opacity=".55" stroke-width=".5"/>';
    Lr.forEach(function (L) { L[1].forEach(function (b) { net += '<circle cx="' + L[0] + '" cy="' + b + '" r="1.9" fill="#FFFFFF" stroke="' + ln + '" stroke-width=".6"/>'; }); });
    s += '<g transform="' + onTop(x, y) + '">' + net + '</g>';
    if (o.glow) s += '<path d="' + PRO.ringD(x, y, -14, 14, -14, 14, 3.4, 0) + '" fill="#fff" opacity=".25" filter="url(#ido-blur-sm)"/>';
    return wrapG('ido-model', s, o);
  }
  // App: your code, a service block with </> on top. Outline {a: 40, t: 30}.
  function App(o) {
    o = o || {}; var a = o.a || 40, t = o.t || 30, hu = a / 2, f = hu - PRO.rad(-hu, hu, -hu, hu) - .6, m = Math.min(5, t * .17), z = t / 2, c = toned(o.mat || 'blue');
    var s = D.Block({ x: o.x, y: o.y, a: a, t: t, mat: o.mat || 'blue', icon: false, label: '', highlight: o.highlight });
    s += '<path d="' + PRO.ringD(o.x, o.y, -hu + 5, hu - 5, -hu + 5, hu - 5, 4, 0) + '" fill="#fff" fill-opacity=".34" stroke="' + PRO.tone(c.l) + '" stroke-opacity=".3" stroke-width=".7"/>';
    // the code on a small screen on the front, three air slots on the side
    s += '<g transform="' + onLeft(o.x, o.y, hu) + '">' + PRO.rr(-f, m, 2 * f, t - 2 * m, '#F8FAFD', 2.2, .8) + PRO.stroke('M-4.6,' + n(z - 4.4) + ' L-9,' + n(z) + ' L-4.6,' + n(z + 4.4) + ' M4.6,' + n(z - 4.4) + ' L9,' + n(z) + ' L4.6,' + n(z + 4.4) + ' M2,' + n(z - 5.6) + ' L-2,' + n(z + 5.6), PRO.mix(PRO.tone(c.r), c.r, .3), 1.9) + '</g>';
    s += '<g transform="' + onRight(o.x, o.y, hu) + '">' + PRO.stroke('M-6,' + n(t - m - 7) + ' H6 M-6,' + n(t - m - 4) + ' H6 M-6,' + n(t - m - 1) + ' H6', PRO.tone(c.r), 1, .55) + '</g>';
    return wrapG('ido-app', s, o);
  }
  // Chunker: a cutting machine; the page on top is already split into pieces. Outline {a: 36, t: 26}.
  function Chunker(o) {
    o = o || {}; var x = o.x, y = o.y;
    var s = D.Block({ x: x, y: y, a: 36, t: 26, mat: o.mat || 'green', icon: false, label: '', highlight: o.highlight });
    // three cut pieces of one page, lying apart on top
    [-9.6, 0, 9.6].forEach(function (u) { var c = Q(x, y - 2, u, 0); s += PRO.shade(x, y, u - 3.6, u + 3.6, -11, 11, 0, .16) + prism(c[0], c[1], 3.6, 11, 1.8, PAPER, { shadow: false }) + '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-2" y="-7.4" width="1.2" height="14" rx=".6" fill="#A9B4C8"/><rect x=".8" y="-7.4" width="1.2" height="10" rx=".6" fill="#A9B4C8"/></g>'; });
    // scissors on a white plate on the front face
    var bl = '<path d="M-3.6,-3.4 L9.6,3.2 Q10.4,4 9,4 Q2.6,3.6 -4.4,-1.6 Z" fill="#C3CCDB" stroke="#7D8CA8" stroke-width=".6" stroke-linejoin="round"/>', ey = PRO.stroke('M-3.6,-4.4 a2.7,2.7 0 1 0 -5.4,0 a2.7,2.7 0 1 0 5.4,0', '#4F7FA8', 2.4) + PRO.stroke('M-3.6,-4.4 a2.7,2.7 0 1 0 -5.4,0 a2.7,2.7 0 1 0 5.4,0', '#7FA6CC', 1.5);
    s += '<g transform="' + onLeft(x, y, 18) + '">' + PRO.rr(-11.4, 4.2, 22.8, 17.6, '#F8FAFD', 2.2, .8) + '<g transform="translate(-.4 13) scale(.92)"><g transform="scale(1 -1)">' + bl + ey + '</g>' + bl + ey + '<circle cx=".6" cy="0" r=".9" fill="#5A6884"/></g></g>';
    return wrapG('ido-chunker', s, o);
  }
  // Embedder: text goes in, numbers come out; a block with a small bar chart of the vector on top. Outline {a: 38, t: 28}.
  // o: values (the six bars, 0 to 16), mat, highlight, enter, dim.
  function Embedder(o) {
    o = o || {}; var x = o.x, y = o.y;
    var s = D.Block({ x: x, y: y, a: 38, t: 28, mat: o.mat || 'green', icon: false, label: '', highlight: o.highlight });
    var H = o.values || [7, 14, 5, 11, 16, 9], COL = ['#CABBE3', '#B59EDC', '#CABBE3', '#B59EDC', '#9B82C9', '#CABBE3'];
    s += '<path d="' + PRO.ringD(x, y, -14.6, 14.6, -7, 7, 3, 0) + '" fill="#fff" fill-opacity=".5"/>';
    H.forEach(function (h, i) { var c = Q(x, y, -12 + i * 4.8, 0); s += prism(c[0], c[1] - h, 1.8, 3.6, h, { top: PRO.mix(COL[i % 6], '#FFFFFF', .35), side: COL[i % 6] }, { shadow: false }); });
    // a list of numbers on a white plate on the front face
    s += '<g transform="' + onLeft(x, y, 19) + '">' + PRO.rr(-12, 6, 24, 16, '#F8FAFD', 2.2, .8) + PRO.stroke('M-6.6,9.6 H-9 V18.4 H-6.6 M6.6,9.6 H9 V18.4 H6.6', '#6B5A92', 1.3) + [-4.4, 0, 4.4].map(function (a, i) { return '<rect x="' + (a - 1.3) + '" y="' + [12.4, 11, 13.6][i] + '" width="2.6" height="' + [3.6, 6.2, 2.2][i] + '" rx="1" fill="' + COL[[0, 4, 1][i]] + '"/>'; }).join('') + '</g>';
    return wrapG('ido-embedder', s, o);
  }
  // VectorDB: a store whose top shows chunks as points; close points are close in meaning. Outline geo.vdb(x, y): the drum.
  // o: hit (true: one point is found), highlight, enter, dim.
  function VectorDB(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="56" ry="26"');
    s += PRO.pool(x + 1, y + 43, 42, .4) + PRO.cyl(x, y + 42, 0, 0, 28, 0, 42, toned('store'));
    [14, 28].forEach(function (z) { var d = 'M' + P([x - 39, y + z + 1]) + ' A39.6,19.8 0 0 0 ' + P([x + 39, y + z + 1]); s += PRO.stroke(d, '#7C6C9C', .8, .5) + '<g transform="translate(0 1)">' + PRO.stroke(d, '#FFFFFF', .7, .5) + '</g>'; });
    var dots = [[-12, -4, '#EDB689'], [-9, -8, '#EDB689'], [-14, -9, '#EDB689'], [6, 9, '#A6D097'], [10, 6, '#A6D097'], [9, 11, '#A6D097'], [12, -7, '#AAC5E7'], [8, -11, '#AAC5E7'], [-2, 13, '#CABBE3'], [2, -2, '#CABBE3']];
    s += '<g transform="' + onTop(x, y) + '">' + dots.map(function (d) { var on = o.hit && o.hit.indexOf(d[2]) >= 0; return '<circle cx="' + d[0] + '" cy="' + d[1] + '" r="' + (on ? 2.9 : 2.2) + '" fill="' + d[2] + '" stroke="' + PRO.tone(d[2]) + '" stroke-width="' + (on ? 1 : .6) + '"/>'; }).join('') + '</g>';
    return wrapG('ido-vdb', s, o);
  }
  // Globe: the public web, everything a model read in training. Outline geo.dot(x, y, 24).
  function Globe(o) {
    o = o || {}; var x = o.x, y = o.y + 6, r = 22, s = '', g = PRO.rg(x - 7, y - 8, 34, [[0, '#F0F8FD'], [.5, '#BFDDF0'], [1, '#86B0D1']]);
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 34) + '" rx="34" ry="16"');
    s += cyl(x, y + 26, 12, 4, WOOD, { shadow: true }) + PRO.rod('M' + P([x, y + 25.4]) + ' V' + n(y + r + 1), 2.4, '#D3B68F');
    // the ring that holds the ball
    s += PRO.rod('M' + P([x + 8, y - 22.6]) + ' A24,24 0 0 1 ' + P([x - 1, y + 24]), 1.7, '#D9B57A');
    s += '<defs>' + g.d + '</defs><circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + r + '" fill="url(#' + g.id + ')" stroke="#6A8FB0" stroke-width=".9"/>';
    s += '<g transform="translate(' + P([x, y]) + ')" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width=".7"><path d="M-20.5,-6.7 A21.6,6.6 18 0 0 20.5,6.7 M-13.3,-17.4 Q1.7,-5.1 20.9,-6.2 M-20.9,6.2 Q-6,18.4 13.3,17.4 M6.7,-20.5 A9.4,21.6 18 0 0 -6.7,20.5 A9.4,21.6 18 0 0 6.7,-20.5 M6.7,-20.5 L-6.7,20.5"/></g>';
    s += '<g transform="translate(' + P([x, y]) + ')" fill="#B2D2A2" stroke="#7FA38A" stroke-width=".7" stroke-linejoin="round"><path d="M-17.4,-8.6 Q-15.6,-14 -10.6,-16.4 Q-6.6,-17.4 -3.6,-15.8 Q-1.6,-14 -3.8,-12 Q-6.4,-11.4 -6.2,-8.6 Q-6.6,-5.4 -9.8,-5.4 Q-11.4,-2.2 -13.8,-3.6 Q-15.4,-6.6 -17.4,-8.6 Z"/><path d="M-9.8,1.4 Q-6.4,-.4 -3.6,2 Q-1,3.4 -2,6.8 Q-3.8,9.4 -4.2,12.8 Q-6,16 -7.4,13.4 Q-7.4,9.6 -9.6,7.4 Q-11.8,4 -9.8,1.4 Z"/><path d="M4.8,-11.8 Q9,-15 13,-12.4 Q17.6,-9.4 18.8,-4.4 Q18.6,-1.4 15.6,-2.4 Q14,.6 15,4 Q14,9.4 10.8,9.6 Q8.6,7.4 9,3.6 Q5.4,2.2 5,-1.6 Q6.8,-4.6 5.4,-7.4 Q3.6,-9.6 4.8,-11.8 Z"/></g><path d="M' + P([x - 16.4, y - 7]) + ' A18,18 0 0 1 ' + P([x - 6, y - 17]) + '" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.6" stroke-linecap="round"/>';
    return wrapG('ido-globe', s, o);
  }
  // Hourglass: something that takes a long time (training, a batch job). Outline {a: 16, t: 40}.
  // o: fill (0 to 1: the sand that is still at the top, 0.6), highlight, enter, dim.
  function Hourglass(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', top = y - 4, bot = y + 34, mid = y + 16, f = o.fill == null ? 0.6 : o.fill, id = PRO.newId(), W = '#D3B68F';
    if (o.highlight) s += ring(x, bot + 4, 20, 20);
    s += cyl(x, bot, 14, 4, WOOD, { shadow: true });
    var g = 'M' + P([x - 10, y + .6]) + ' C' + P([x - 10.4, y + 10]) + ' ' + P([x - 1.7, mid - 4.6]) + ' ' + P([x - 1.7, mid]) + ' C' + P([x - 1.7, mid + 4.6]) + ' ' + P([x - 10.4, bot - 10]) + ' ' + P([x - 10, bot]) + ' A10,4.6 0 0 0 ' + P([x + 10, bot]) + ' C' + P([x + 10.4, bot - 10]) + ' ' + P([x + 1.7, mid + 4.6]) + ' ' + P([x + 1.7, mid]) + ' C' + P([x + 1.7, mid - 4.6]) + ' ' + P([x + 10.4, y + 10]) + ' ' + P([x + 10, y + .6]) + ' Z', L = y + 2 + 13 * f;
    s += '<defs><clipPath id="' + id + '"><path d="' + g + '"/></clipPath></defs><path d="' + g + '" fill="#E6F0F8"/><g clip-path="url(#' + id + ')">';
    if (f < 1) s += '<path d="M' + P([x - 12, L]) + ' Q' + P([x, L + 4.4]) + ' ' + P([x + 12, L]) + ' V' + n(mid) + ' H' + n(x - 12) + ' Z" fill="#EBC47F"/><ellipse cx="' + n(x) + '" cy="' + n(L) + '" rx="' + n(10.4 * (1 - f * .72)) + '" ry="' + n(3.6 * (1 - f * .72)) + '" fill="#F6DDA8"/><path d="M' + P([x, mid - 1]) + ' V' + n(bot) + '" stroke="#EBC47F" stroke-width="1.1"/>';
    if (f > 0) s += '<path d="M' + P([x - 11, bot + 5]) + ' V' + n(bot - 1.6 * f) + ' Q' + P([x - 3, bot - 2 * f]) + ' ' + P([x, bot - 13 * f]) + ' Q' + P([x + 3, bot - 2 * f]) + ' ' + P([x + 11, bot - 1.6 * f]) + ' V' + n(bot + 5) + ' Z" fill="#EBC47F"/>';
    s += '<path d="M' + P([x + 7.6, y]) + ' C' + P([x + 8, y + 9]) + ' ' + P([x + 1, mid - 5]) + ' ' + P([x + 1.7, mid]) + ' H' + n(x + 12) + ' V' + n(y) + ' Z M' + P([x + 1.7, mid]) + ' C' + P([x + 1, mid + 5]) + ' ' + P([x + 8, bot - 9]) + ' ' + P([x + 7.6, bot + 4]) + ' H' + n(x + 12) + ' V' + n(mid) + ' Z" fill="#6E86AB" fill-opacity=".16"/></g>';
    s += '<path d="' + g + '" fill="none" stroke="#8FA6C4" stroke-width="1" stroke-linejoin="round"/>' + PRO.stroke('M' + P([x - 7.6, y + 4]) + ' Q' + P([x - 7.2, y + 7]) + ' ' + P([x - 5.2, y + 9.4]) + ' M' + P([x - 7.8, bot - 2]) + ' Q' + P([x - 7.6, bot - 6]) + ' ' + P([x - 5.6, bot - 9]), '#FFFFFF', 1.3, .9);
    s += PRO.rod('M' + P([x - 12.4, y + 1]) + ' V' + n(bot + .8), 1.9, W) + PRO.rod('M' + P([x + 12.4, y + 1]) + ' V' + n(bot + .8), 1.9, W);
    s += cyl(x, top, 14, 4, WOOD);
    return wrapG('ido-hourglass', s, o);
  }

  /* ---------- Tools and checks ---------- */
  // Tool: a function your code runs when the model asks for it; a small toolbox with a handle, a wrench on the
  // front face and a name tag on the side. Outline {a: 30, t: 18}. o: mat (default green: a worker), highlight, dim, enter.
  function Tool(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, h = 18, F = y + h, s = '', c = toned(o.mat || 'green'), dk = PRO.tone(c.r);
    if (o.highlight) s += ring(x, y + h + 5, hu + 9, hu + 9);
    // the box and its lid
    s += PRO.shade(x, F, -hu, hu, -hu, hu, 0, .3) + PRO.box(x, F, -hu + .7, hu - .7, -hu + .7, hu - .7, 0, 11.6, c, { f: 0 }) + PRO.box(x, F, -hu, hu, -hu, hu, 11.2, h, { t: c.t, l: PRO.mix(c.l, c.t, .3), r: PRO.mix(c.r, c.t, .18) });
    // the handle on the lid
    var a1 = Q(x, y, 0, -7.6), a2 = Q(x, y, 0, 7.6), up = 7;
    s += PRO.shade(x, y, -1.4, 1.4, -8, 8, 0, .16) + PRO.rod('M' + P(a1) + ' V' + n(a1[1] - up + 2) + ' Q' + P([a1[0], a1[1] - up]) + ' ' + P([a1[0] + 2.2, a1[1] - up - 1.1]) + ' L' + P([a2[0] - 2.2, a2[1] - up + 1.1]) + ' Q' + P([a2[0], a2[1] - up]) + ' ' + P([a2[0], a2[1] - up + 2]) + ' V' + n(a2[1]), 2.4, '#E3B878');
    // a clasp over the gap, a wrench under it
    var w = 'M-3.4,0 H4 M8.3,-1.9 A2.6,2.6 0 1 0 8.3,1.9 M-3.8,0 a2,2 0 1 0 -4,0 a2,2 0 1 0 4,0';
    s += '<g transform="' + onLeft(x, y, hu) + '">' + PRO.rr(-3, 4.4, 6, 4.4, '#E9EDF3', 1.1, .7) + '<g transform="translate(-.6 13) rotate(-8)">' + PRO.stroke(w, dk, 2.9) + PRO.stroke(w, '#F6F8FB', 1.8) + '</g></g>';
    // a paper name tag on the side face
    s += '<g transform="' + onRight(x, y, hu) + '">' + PRO.rr(-7, 9.4, 14, 5.6, PAPER.top, 1.3, .7) + PRO.stroke('M-4.6,12.2 H4.6', '#A9B4C8', 1.2) + '</g>';
    return wrapG('ido-tool', s, o);
  }
  // Gate: a check in your code that runs before a tool does (a permission check, an input check, a human sign-off).
  // A post with a light on a small base, and a striped barrier arm along U. Outline {a: 24, t: 30}.
  // o: state 'closed' (default: the arm is down, the light red) | 'open' (the arm is up, the light green), highlight, dim, enter.
  function Gate(o) {
    o = o || {}; var x = o.x, y = o.y, open = o.state === 'open', s = '';
    if (o.highlight) s += ring(x, y + 34, 22, 22);
    s += prism(x, y + 26, 12, 12, 4, 'slab', { sdy: 3 });                     // the base, on the floor
    s += prism(x, y, 5, 5, 26, o.mat || 'blue', { shadow: false, sw: 1.4 });  // the post
    // arm: the axis the closed arm lies on ('U' down-right, '-V' down-left, toward the reader). Lay it across the road,
    // never along a link to or from the gate, or the arm hides that link's arrowhead.
    var ax = o.arm || 'U', sg = ax.charAt(0) === '-' ? -1 : 1, onV = ax.slice(-1) === 'V';
    var off = function (d) { return onV ? Q(x, y + 7, 0, sg * d) : Q(x, y + 7, sg * d, 0); };
    var p0 = off(6), p1 = open ? [p0[0] + 9, p0[1] - 36] : off(46);
    var arm = 'M' + P(p0) + ' L' + P(p1), ac = open ? '' : ' class="ido-arm"' + (o.arm ? '' : ' data-gx="' + n(x) + '" data-gy="' + n(y + 7) + '"');   // Stage turns an unset arm off a link
    s += '<path' + ac + ' d="' + arm + '" stroke="#8F9CB4" stroke-width="5.4" stroke-linecap="round"/><path' + ac + ' d="' + arm + '" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>' +
      '<path' + ac + ' d="' + arm + '" stroke="#D0685E" stroke-width="4" stroke-dasharray="5 5" stroke-dashoffset="2"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(y - 4) + '" r="3.6" fill="' + (open ? '#89C082' : '#D56157') + '" stroke="' + PRO.tone((open ? '#89C082' : '#D56157')) + '" stroke-width="0.74"/>' +
      '<circle cx="' + n(x - 1) + '" cy="' + n(y - 5.2) + '" r="1" fill="#fff" opacity=".8"/>';
    return wrapG('ido-gate' + (open ? ' ido-gate--open' : ''), s, o);
  }

  /* ---------- Chat bubble ---------- */
  // Say: a chat message, for anything a person or a bot says or types. Centre (x, y).
  // Conversation must read apart from notes and name pills, so a bubble is a bright, speaker-coloured
  // sticker: tangerine for a person, sky blue for the bot, an orange and blue pair as in a chat app, neither used on the floor,
  // with an avatar badge on its top-left corner and, for a bot answer that is right or wrong, a tick or a cross.
  // o: text, from 'person' | 'bot' | 'none', verdict 'right' | 'wrong', tail 'bl' | 'br' | 'tl' | 'tr' | 'none'
  //    (the corner nearest the speaker), max (wrap width, px), who (a small name above), enter.
  //    Older calls pass tone: ask = a person; bot = the bot; good = the bot, right; bad = the bot, wrong; note = a pastel aside.
  var SAY = { person: { fill: '#F5B174', text: TXT }, bot: { fill: '#8FCAF1', text: TXT }, none: { fill: '#f6e6c9', text: TXT } };
  var TONE_SAY = { ask: ['person'], bot: ['bot'], good: ['bot', 'right'], bad: ['bot', 'wrong'], note: ['none'] };
  var SAY_FS = 11.5;
  function width(t) { return (D.measure ? D.measure(t) : t.length * 6.3) * 1.04 * SAY_FS / 10.5; }
  function wrap(text, max) {
    var words = String(text).split(' '), lines = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (cur && width(t) > max) { lines.push(cur); cur = w; } else cur = t; });
    if (cur) lines.push(cur);
    return lines;
  }
  function avatar(kind, cx, cy) {
    var s = '<circle cx="' + n(cx) + '" cy="' + n(cy + 1.5) + '" r="8.6" fill="' + TXT + '"/><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="8.6" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.81"/>';
    if (kind === 'person') s += '<circle cx="' + n(cx) + '" cy="' + n(cy - 2.4) + '" r="2.6" fill="' + TXT + '"/><path d="M' + P([cx - 4.6, cy + 5.2]) + ' C' + P([cx - 4.6, cy + 0.4]) + ' ' + P([cx + 4.6, cy + 0.4]) + ' ' + P([cx + 4.6, cy + 5.2]) + ' Z" fill="' + TXT + '"/>';
    else s += '<path d="M' + P([cx, cy - 2.8]) + ' V' + n(cy - 5) + '" stroke="' + INK + '" stroke-width="0.74" stroke-linecap="round"/><circle cx="' + n(cx) + '" cy="' + n(cy - 5.6) + '" r="1.25" fill="' + TXT + '"/>' +
      '<rect x="' + n(cx - 5) + '" y="' + n(cy - 2.8) + '" width="10" height="7.4" rx="2.2" fill="' + TXT + '"/><circle cx="' + n(cx - 2.1) + '" cy="' + n(cy + 0.9) + '" r="1.15" fill="#A5E2FC"/><circle cx="' + n(cx + 2.1) + '" cy="' + n(cy + 0.9) + '" r="1.15" fill="#A5E2FC"/>';
    return '<g class="ido-say__avatar">' + s + '</g>';
  }
  function verdict(kind, cx, cy) {
    var right = kind === 'right', s = '<circle cx="' + n(cx) + '" cy="' + n(cy + 1.5) + '" r="7.4" fill="' + TXT + '"/><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="7.4" fill="' + (right ? '#55A162' : '#D56157') + '" stroke="' + PRO.tone((right ? '#55A162' : '#D56157')) + '" stroke-width="0.81"/>';
    s += right ? '<path d="M' + P([cx - 3.2, cy + 0.2]) + ' L' + P([cx - 0.9, cy + 2.6]) + ' L' + P([cx + 3.4, cy - 2.4]) + '" fill="none" stroke="#fff" stroke-width="1.52" stroke-linecap="round" stroke-linejoin="round"/>'
      : '<path d="M' + P([cx - 2.6, cy - 2.6]) + ' L' + P([cx + 2.6, cy + 2.6]) + ' M' + P([cx + 2.6, cy - 2.6]) + ' L' + P([cx - 2.6, cy + 2.6]) + '" stroke="#fff" stroke-width="1.52" stroke-linecap="round"/>';
    return '<g class="ido-say__verdict">' + s + '</g>';
  }
  function Say(o) {
    o = o || {}; var map = TONE_SAY[o.tone] || [], from = o.from || map[0] || 'person', vd = o.verdict || map[1];
    var tone = SAY[from] || SAY.person, lines = wrap(o.text || '', o.max || 170), lh = 14;
    var w = n(Math.max.apply(null, lines.map(width)) + 26), h = n(lines.length * lh + 13), x0 = n(o.x - w / 2), y0 = n(o.y - h / 2), r = 10;
    var tail = o.tail || 'bl', tl = '';
    if (tail !== 'none') {
      var left = tail[1] === 'l', bottom = tail[0] === 'b', bx = left ? x0 + 16 : x0 + w - 16, by = bottom ? y0 + h : y0, dy = bottom ? 9 : -9, sx = left ? -7 : 7;
      tl = 'M' + P([bx - 6, by - (bottom ? 1 : -1)]) + ' L' + P([bx + sx, by + dy]) + ' L' + P([bx + 6, by - (bottom ? 1 : -1)]);
    }
    var box = 'M' + P([x0 + r, y0]) + ' H' + n(x0 + w - r) + ' Q' + P([x0 + w, y0]) + ' ' + P([x0 + w, y0 + r]) + ' V' + n(y0 + h - r) + ' Q' + P([x0 + w, y0 + h]) + ' ' + P([x0 + w - r, y0 + h]) + ' H' + n(x0 + r) + ' Q' + P([x0, y0 + h]) + ' ' + P([x0, y0 + h - r]) + ' V' + n(y0 + r) + ' Q' + P([x0, y0]) + ' ' + P([x0 + r, y0]) + ' Z';
    // a hard sticker shadow down and to the right, the bubble, its tail, then a soft highlight along the top edge
    var s = '<g transform="translate(1.5 2.5)"><path d="' + box + '" fill="' + TXT + '"/>' + (tl ? '<path d="' + tl + ' Z" fill="' + TXT + '"/>' : '') + '</g>' +
      '<path d="' + box + '" fill="' + tone.fill + '" stroke="' + PRO.tone(tone.fill) + '" stroke-width="0.87"/>';
    if (tl) s += '<path d="' + tl + '" fill="' + tone.fill + '" stroke="' + PRO.tone(tone.fill) + '" stroke-width="0.87" stroke-linejoin="round"/><path d="M' + P([(tail[1] === 'l' ? x0 + 16 : x0 + w - 16) - 5, tail[0] === 'b' ? y0 + h - 0.7 : y0 + 0.7]) + ' h10" stroke="' + tone.fill + '" stroke-width="2.5"/>';
    if (from !== 'none') s += '<path d="M' + P([x0 + r + 2, y0 + 2.4]) + ' H' + n(x0 + w - r - 2) + '" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/>';
    lines.forEach(function (ln, i) { s += '<text x="' + n(o.x) + '" y="' + n(y0 + 10.5 + lh * i + 7.4) + '" class="ido-t-say" text-anchor="middle" font-size="' + SAY_FS + '" font-weight="600" fill="' + tone.text + '">' + esc(ln) + '</text>'; });
    if (from !== 'none' && o.avatar !== false) s += avatar(from, x0 + 1, y0 + 1);
    if (vd === 'right' || vd === 'wrong') s += verdict(vd, x0 + w - 1, y0 + 1);
    if (o.who) s += '<text x="' + n(x0 + 12) + '" y="' + n(y0 - 5) + '" class="ido-t-who" font-size="9" font-weight="700" fill="#5B6B88">' + esc(o.who) + '</text>';
    return '<g class="ido-say ido-say--' + from + (o.enter ? ' ido-enter' : '') + '">' + s + '</g>';
  }

  /* ---------- Brick (added for w02d1, tokens) ---------- */
  // Brick: a toy brick with studs on top, its long side along V. One stud is one byte; a longer brick is a merged token.
  // Each stud takes 2 grid cells along V, so a row of bricks along V keeps every centre on a grid node.
  // Outline G.brick(x, y, n). o: n (studs, 1 to 6), mat (default purple: data), label (printed on the long side face),
  //    highlight, enter, dim.
  function Brick(o) {
    o = o || {}; var x = o.x, y = o.y, k = Math.max(1, Math.min(6, o.n || 1)), hu = 11, hv = 14 * k - 2, h = 15, s = '';
    var mat = o.mat || 'purple', c = toned(mat);
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, mat);
    // studs: a short round post on the top face, one per byte; the far one first
    for (var i = k - 1; i >= 0; i--) { var v = -14 * k + 14 + 28 * i; s += PRO.shade(x, y, -3.4, 3.4, v - 3.4, v + 3.4, 0, .14) + PRO.cyl(x, y, 0, v, 4, 0, 3.6, { t: PRO.mix(c.t, '#FFFFFF', .25), l: c.l, r: c.r }); }
    if (o.label != null && o.label !== '') {
      s += '<g transform="' + onRight(x, y, hu) + '">' + txt(0, h / 2 + 3.4, o.label, 8.5, { weight: 800, max: 2 * hv - 4 }) + '</g>';
    }
    return wrapG('ido-brick', s, o);
  }
  G.brick = function (x, y, k) { k = Math.max(1, Math.min(6, k || 1)); return { x: x, y: y, a: 14 * k + 9, t: 15, hu: 11, hv: 14 * k - 2 }; };
  D.Brick = Brick;

  /* ---------- Odds (added for w02d2, next-token odds) ---------- */
  // Odds: a bar chart of next-token probabilities. Bars stand in a row along V (or U), `gap` grid cells apart, on a low base.
  // (x, y) is the top-face centre of the base. Token names are printed on the long front face of the base, under each bar.
  // Outline G.odds(x, y, bars, gap, axis): links reach it along the row, at either end of the base. Put any name pill by hand.
  // o: bars [{label, p, t}] (p from 0 to 1, likeliest first; t overrides the printed percent), gap (cells between
  //    bars, default 3; 4 for long token names), max (bar height in px for p = 1, default 78), kept (how many bars a
  //    filter keeps; the rest fade), pick (index of the sampled bar, drawn green), pct (true: print each percent above
  //    its bar; a bar with t '' gets no tag), mat (bar material, default blue), axis ('V' default: the row runs up-right;
  //    'U': the row runs down-right, so a series that falls from the first bar to the last also falls on screen. Use U
  //    for a falling series), highlight, enter, dim.
  function Odds(o) {
    o = o || {}; var x = o.x, y = o.y, bars = o.bars || [], k = bars.length, sp = 14 * (o.gap || 3), U = o.axis === 'U', L = sp * k / 2 + 3, hu = U ? L : 14, hv = U ? 14 : L, h = 12, H = o.max || 78, s = '';
    var kept = o.kept == null ? k : o.kept;
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, 'slab', { sdy: 3 });
    var face = '';
    bars.forEach(function (b, i) {
      var v = -sp * (k - 1) / 2 + sp * i;
      var lt = txt(v, h / 2 + 3, b.label, 8, { weight: 800, max: sp - 3 });
      face += i >= kept ? '<g opacity=".4">' + lt + '</g>' : lt;
    });
    s += '<g transform="' + (U ? onLeft(x, y, hv) : onRight(x, y, hu)) + '">' + face + '</g>';
    // bars from the back to the front: along V the last bar is furthest back, along U the first one is
    for (var j = 0; j < k; j++) {
      var i = U ? j : k - 1 - j, b = bars[i], v = -sp * (k - 1) / 2 + sp * i, c = U ? Q(x, y, v, 0) : Q(x, y, 0, v), bh = Math.max(2, (b.p || 0) * H);
      var mat = i === o.pick ? 'green' : (o.mat || 'blue'), g = prism(c[0], c[1] - bh, 8, 8, bh, mat, { shadow: false, sw: 1.3 });
      var t = b.t != null ? b.t : (Math.round((b.p || 0) * 1000) / 10) + '%';
      if (o.pct && t !== '') {
        // a small paper tag, so the percent reads on the light and the dark floor
        var tw = (D.measure ? D.measure(t) * 0.86 : t.length * 5.4) + 9, ty = c[1] - bh - 16;
        g += '<rect x="' + n(c[0] - tw / 2) + '" y="' + n(ty - 7.5) + '" width="' + n(tw) + '" height="15" rx="7.5" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.68"/>' +
          '<text x="' + n(c[0]) + '" y="' + n(ty + 3.2) + '" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="' + TXT + '">' + esc(t) + '</text>';
      }
      s += i >= kept ? '<g opacity=".3">' + g + '</g>' : g;
    }
    return wrapG('ido-odds', s, o);
  }
  G.odds = function (x, y, k, gap, axis) {
    var g = { x: x, y: y, a: 14 * (gap || 3) * (k || 5) + 14, t: 12 };
    if (axis === 'U') { g.hu = 7 * (gap || 3) * (k || 5) + 3; g.hv = 14; }
    return g;
  };
  D.Odds = Odds;

  /* ---------- Budget (added for w02d3, the context window) ---------- */
  // Budget: a context window as a tray along V, `cap` grid cells long, with a red end wall: the hard limit.
  // One cell stands for a fixed number of tokens (the lesson picks it). Parts sit in the tray from the front
  // (lower-left) end, each n cells long: system prompt, history, question, reply. A part that runs past the cap
  // spills over the side: its extra cells lie on the floor beside the far end, in red. empty: true keeps n cells
  // free (a margin); dim: true draws a faded ghost (text that was cut). A label that does not fit is left off.
  // (x, y) is the top-face centre of the tray. Outline G.budget(x, y, cap): links reach its two ends along V,
  // and the spill never sits on that line.
  // o: cap (cells, default 16), parts [{n, label, mat, empty, dim}], highlight, enter, dim.
  var SPILL = { top: '#f8d5cf', side: '#E4A79E' };
  function Budget(o) {
    o = o || {}; var x = o.x, y = o.y, cap = o.cap || 16, hu = 16, hv = cap * 7, h = 8, ph = 14, s = '', i;
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 11);
    s += prism(x, y, hu, hv + 3, h, 'slab');
    // the lane for the parts, with one line for each cell
    s += '<path d="' + PRO.ringD(x, y, -hu + 2.6, hu - 2.6, -hv - .4, hv - 1, 3, 0) + '" fill="#DDD6CA"/>'; var cell = [];
    for (i = 1; i < cap; i++) cell.push([-hu + 4, -hv + 14 * i, 0, hu - 4, -hv + 14 * i, 0]);
    s += PRO.stroke(PRO.seg(x, y, cell), '#B8AE9F', .7, .8);
    // lay the parts out in cells from the front end; split a part that crosses the cap
    var pieces = [], c = 0, oc = 0;
    (o.parts || [{ n: 3, mat: 'purple' }, { n: 5, mat: 'blue' }, { n: 2, mat: 'orange' }]).forEach(function (p) {
      var n = p.n || 1;
      if (!p.empty) {
        var inN = Math.max(0, Math.min(n, cap - c)), outN = n - inN;
        if (inN > 0) pieces.push({ from: c, n: inN, p: p, over: false });
        if (outN > 0) { pieces.push({ from: oc, n: outN, p: p, over: true }); oc += outN; }
      }
      c += n;
    });
    var fit = function (t, len) {  // font size that fits t along a face len units long, or 0
      var w = (D.measure ? D.measure(t) : t.length * 6.3) * 1.05 / 10.5, fs = Math.min(8, (len - 4) / w);
      return fs >= 6.5 ? fs : 0;
    };
    var block = function (q) {
      // inside: from the front end of the tray; over: on the floor beside the far end, back from the wall
      var v = q.over ? hv - 7 * (2 * q.from + q.n) : -hv + 7 * (2 * q.from + q.n), cc = Q(x, y, q.over ? hu + 18 : 0, v);
      var top = q.over ? cc[1] + h - ph : cc[1] - ph, hv2 = 7 * q.n - 1.5;
      var g = prism(cc[0], top, hu - 4, hv2, ph, q.over ? SPILL : (q.p.mat || 'purple'), { shadow: q.over });
      var fs = q.p.label && !q.over ? fit(q.p.label, 2 * hv2) : 0;
      if (fs) g += '<g transform="' + onRight(cc[0], top, hu - 4) + '"><text x="0" y="' + n(ph / 2 + 3) + '" class="ido-t-obj" text-anchor="middle" font-size="' + n(fs) + '" font-weight="800" fill="' + TXT + '">' + esc(q.p.label) + '</text></g>';
      return q.p.dim ? '<g opacity=".3">' + g + '</g>' : g;
    };
    // back to front: the end wall, the tray parts from the back, then the spill (it lies in front, on +U)
    var over = pieces.filter(function (q) { return q.over; }), inside = pieces.filter(function (q) { return !q.over; });
    s += PRO.box(x, y, -hu + .4, hu - .4, hv - 1, hv + 2.6, 0, 16, { t: '#EBA79E', l: '#D98078', r: '#C2655B' }, { R: 1.8, f: 1 });
    inside.slice().reverse().forEach(function (q) { s += block(q); });
    over.forEach(function (q) { s += block(q); });
    return wrapG('ido-budget', s, o);
  }
  G.budget = function (x, y, cap) { return { x: x, y: y, a: 14 * (cap || 16) + 14, t: 8 }; };
  D.Budget = Budget;

  /* ---------- MeaningMap (added for w02d4, embeddings) ---------- */
  // MeaningMap: a square floor tile that stands for an embedding space, squashed to two dimensions.
  // Points are pins at local (u, v) on the tile (u along U, v along V, the tile spans -s..s); texts used in
  // similar ways sit close. Arrows run from the tile centre (the origin) to a point: a vector. An angle arc
  // between two arrows shows what cosine similarity measures. Labels are small paper tags above the pins.
  // (x, y) is the top-face centre. Outline G.meaningMap(x, y, s).
  // Screen offsets of a point: right = u + v, down = (u - v) / 2. So +u +v is the right corner, -u +v the back corner.
  // o: s (half size, default 56), points [{u, v, color, label, hi, dim, tx, ty}], arrows [index], angle [i, j], highlight, enter, dim.
  function MeaningMap(o) {
    o = o || {}; var x = o.x, y = o.y, sz = o.s || 56, h = 6, s = '', pts = o.points || [{ u: -30, v: 14, color: '#EDB689' }, { u: -20, v: 26, color: '#EDB689' }, { u: -34, v: 32, color: '#EDB689' }, { u: 22, v: 20, color: '#A6D097' }, { u: 34, v: 32, color: '#A6D097' }, { u: 16, v: 34, color: '#A6D097' }, { u: 12, v: -30, color: '#AAC5E7' }, { u: 26, v: -22, color: '#AAC5E7' }, { u: 0, v: -18, color: '#CABBE3' }];
    if (o.highlight) s += ring(x, y + h + 3, sz + 8, sz + 8);
    s += prism(x, y, sz, sz, h, 'slab', { sdy: 3 });
    // a paper sheet with a quiet grid; the two axes are a little darker
    var gr = [], ax = [], e = sz - 6, q; for (q = 1; q * 14 < e - 3; q++) [-1, 1].forEach(function (m) { gr.push([m * q * 14, -e + 2, 0, m * q * 14, e - 2, 0], [-e + 2, m * q * 14, 0, e - 2, m * q * 14, 0]); }); ax.push([0, -e + 2, 0, 0, e - 2, 0], [-e + 2, 0, 0, e - 2, 0, 0]);
    s += '<path d="' + PRO.ringD(x, y, -e, e, -e, e, 5, 0) + '" fill="#FCFDFE"' + PRO.line('#FCFDFE', .7) + '/>' + PRO.stroke(PRO.seg(x, y, gr), '#A9B4C8', .6, .5) + PRO.stroke(PRO.seg(x, y, ax), '#8F9CB4', .9, .9);
    var at = function (p) { return Q(x, y, p.u, p.v); }, c0 = Q(x, y, 0, 0);
    (o.arrows || []).forEach(function (i) {
      var p = pts[i]; if (!p) return;
      var e = at(p), dx = e[0] - c0[0], dy = e[1] - c0[1], L = Math.sqrt(dx * dx + dy * dy) || 1, ux = dx / L, uy = dy / L;
      var tip = [e[0] - ux * 4.5, e[1] - uy * 4.5], b = [tip[0] - ux * 7, tip[1] - uy * 7], col = p.color || INK;
      s += '<path d="M' + P(c0) + ' L' + P(b) + '" stroke="' + PRO.tone(col) + '" stroke-width="3" stroke-linecap="round"/>' +
        '<path d="M' + P(c0) + ' L' + P(b) + '" stroke="' + col + '" stroke-width="1.8" stroke-linecap="round"/>' +
        '<path d="M' + P(tip) + ' L' + P([b[0] - uy * 4, b[1] + ux * 4]) + ' L' + P([b[0] + uy * 4, b[1] - ux * 4]) + ' Z" fill="' + col + '" stroke="' + PRO.tone(col) + '" stroke-width="0.62" stroke-linejoin="round"/>';
    });
    if (o.angle && pts[o.angle[0]] && pts[o.angle[1]]) {
      var a1 = Math.atan2(pts[o.angle[0]].v, pts[o.angle[0]].u), a2 = Math.atan2(pts[o.angle[1]].v, pts[o.angle[1]].u), r = sz * 0.36;
      if (a2 < a1) { var tmp = a1; a1 = a2; a2 = tmp; }
      s += '<g transform="' + onTop(x, y) + '"><path d="M0 0 L' + n(r * Math.cos(a1)) + ' ' + n(r * Math.sin(a1)) + ' A' + n(r) + ' ' + n(r) + ' 0 ' + (a2 - a1 > Math.PI ? 1 : 0) + ' 1 ' + n(r * Math.cos(a2)) + ' ' + n(r * Math.sin(a2)) + ' Z" fill="#F2CE8F" fill-opacity=".55" stroke="#C28C3B" stroke-width="1.12"' + NS + '/></g>';
    }
    s += '<circle cx="' + n(c0[0]) + '" cy="' + n(c0[1]) + '" r="2.6" fill="' + TXT + '"/>';
    // pins from the back (top of the screen) to the front, then the tags above them
    var order = pts.map(function (p, i) { return i; }).sort(function (i, j) { return at(pts[i])[1] - at(pts[j])[1]; });
    var tags = '';
    order.forEach(function (i) {
      // a map pin: a short stick with a coloured head, and a soft shadow dot on the floor
      var p = pts[i], e = at(p), r = p.hi ? 5.2 : 4.2, top = e[1] - 11;
      var g = '<ellipse class="iso-shadow" cx="' + n(e[0]) + '" cy="' + n(e[1]) + '" rx="3.6" ry="1.8" fill="' + SHADOW + '" opacity=".3" filter="url(#soft2)"/>' + PRO.stroke('M' + P(e) + ' V' + n(top), '#7D8CA8', 1.7) +
        '<circle cx="' + n(e[0]) + '" cy="' + n(top - r + 1) + '" r="' + n(r) + '" fill="' + (p.color || '#CABBE3') + '" stroke="' + PRO.tone((p.color || '#CABBE3')) + '" stroke-width="' + n(.62 * (p.hi ? 1.6 : 1.2)) + '"/>' +
        '<circle cx="' + n(e[0] - r * .35) + '" cy="' + n(top - r * 1.35 + 1) + '" r="' + n(r * .3) + '" fill="#fff" opacity=".7"/>';
      s += p.dim ? '<g opacity=".3">' + g + '</g>' : g;
      if (p.label) {
        // the tag sits above the pin; tx, ty move it (screen units) when two tags would touch
        var tw = (D.measure ? D.measure(p.label) * 0.86 : p.label.length * 5.4) + 10, ty = top - 2 * r - 10 + (p.ty || 0);
        e = [e[0] + (p.tx || 0), e[1]];
        var tg = '<rect x="' + n(e[0] - tw / 2) + '" y="' + n(ty - 7.5) + '" width="' + n(tw) + '" height="15" rx="7.5" fill="#FFFFFF" stroke="' + (p.hi ? '#5E974B' : '#8F9CB4') + '" stroke-width="' + (p.hi ? 1.6 : .9) + '"/>' +
          '<text x="' + n(e[0]) + '" y="' + n(ty + 3.2) + '" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="' + TXT + '">' + esc(p.label) + '</text>';
        tags += p.dim ? '<g opacity=".3">' + tg + '</g>' : tg;
      }
    });
    return wrapG('ido-map', s + tags, o);
  }
  G.meaningMap = function (x, y, sz) { return { x: x, y: y, a: 2 * (sz || 56) + 14, t: 6 }; };
  D.MeaningMap = MeaningMap;

  /* ---------- PairGrid (added for w02d5, attention) ---------- */
  // PairGrid: the attention pattern as a square floor tile of N x N cells, one cell for each pair of tokens.
  // Row i (along U) is the token that looks, with its query; column j (along V) is the token it looks at, with its key.
  // With mask (the causal mask), a token sees only itself and earlier tokens, so only the cells with j <= i fill;
  // the cells above the diagonal stay empty and dashed. (x, y) is the top-face centre. Outline G.pairGrid(x, y, N, c).
  // o: n (cells per side, default 4), c (cell size, default 12), mask, row (index of one row to light in orange),
  //    w (optional N x N weights from 0 to 1 that shade the cells), highlight, enter, dim.
  //    pat (added for w11d11): an N x N array that replaces mask: 0 = the pair is skipped (dashed), 1 = read (violet),
  //    2 = read for another reason, such as a sink or a global token (green).
  function PairGrid(o) {
    o = o || {}; var x = o.x, y = o.y, N = o.n || 4, c = o.c || 12, hs = N * c / 2 + 5, h = 5, s = '';
    if (o.highlight) s += ring(x, y + h + 3, hs + 8, hs + 8);
    s += prism(x, y, hs, hs, h, 'slab', { sdy: 3 });
    var g = '';
    for (var i = 0; i < N; i++) {
      for (var j = 0; j < N; j++) {
        var p = o.pat ? o.pat[i][j] : (!o.mask || j <= i ? 1 : 0);
        var on = p > 0, u0 = -N * c / 2 + i * c + 1, v0 = -N * c / 2 + j * c + 1, hot = on && o.row === i;
        var w = o.w ? o.w[i][j] : 1;
        g += on ? '<rect x="' + n(u0) + '" y="' + n(v0) + '" width="' + n(c - 2) + '" height="' + n(c - 2) + '" rx="1.6" fill="' + (hot ? '#EDB689' : p === 2 ? '#A6D097' : '#B59EDC') +
            '" fill-opacity="' + n(0.3 + 0.7 * w) + '" stroke="' + INK + '" stroke-width="' + n(.62 * (hot ? 1.1 : .7)) + '"' + NS + '/>'
          : '<rect x="' + n(u0 + 1) + '" y="' + n(v0 + 1) + '" width="' + n(c - 4) + '" height="' + n(c - 4) + '" rx="1.4" fill="none" stroke="' + INK +
            '" stroke-opacity=".28" stroke-width="0.64" stroke-dasharray="2 2"' + NS + '/>';
      }
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    return wrapG('ido-pairgrid', s, o);
  }
  G.pairGrid = function (x, y, N, c) { return { x: x, y: y, a: (N || 4) * (c || 12) + 10 + 14, t: 5 }; };
  D.PairGrid = PairGrid;

  /* ---------- More things (added from the course plan: weeks 3 to 14 and their videos) ---------- */
  // Upright planes for things that stand in the plane of a face: planeU(x, y) maps local (a along U, z down) and
  // planeV(x, y) local (b along V, z down), both with the origin at (x, y). onTopV is the top face with local x
  // along V and local y along U, for text and shapes that run along V.
  var planeU = function (x, y) { return 'matrix(1 .5 0 1 ' + n(x) + ' ' + n(y) + ')'; };
  var planeV = function (x, y) { return 'matrix(1 -.5 0 1 ' + n(x) + ' ' + n(y) + ')'; };
  var onTopV = function (x, y) { return 'matrix(1 -.5 1 .5 ' + n(x) + ' ' + n(y) + ')'; };
  var txt = function (x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {   // text stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;   // width per px of font (D.measure is for 10.5 px)
      if (w * size > o.max) {
        var s2 = Math.max(size * .8, o.max / w);
        y -= .35 * (size - s2); size = +n(s2);   // keep the same visual centre
        if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs';
      }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + size +
      '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || TXT) + fit + '">' + esc(t) + '</text>';
  };
  var OK = '#6DAB67', BAD = '#D56157';
  var tick = function (cx, cy, k) {
    return '<path d="M' + n(cx - 2.2 * k) + ',' + n(cy) + ' L' + n(cx - .6 * k) + ',' + n(cy + 1.8 * k) + ' L' + n(cx + 2.6 * k) + ',' + n(cy - 2.2 * k) +
      '" fill="none" stroke="' + OK + '" stroke-width="1.36" stroke-linecap="round" stroke-linejoin="round"' + NS + '/>';
  };
  var cross = function (cx, cy, k) {
    return '<path d="M' + n(cx - 2 * k) + ',' + n(cy - 2 * k) + ' L' + n(cx + 2 * k) + ',' + n(cy + 2 * k) + ' M' + n(cx + 2 * k) + ',' + n(cy - 2 * k) + ' L' + n(cx - 2 * k) + ',' + n(cy + 2 * k) +
      '" stroke="' + BAD + '" stroke-width="1.36" stroke-linecap="round"' + NS + '/>';
  };
  var floorShadow = function (x, y, rx) { return PRO.pool(x, y, rx); };
  var floorRing = function (x, y, rx) { return PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx) + '" ry="' + n(rx / 2) + '"'); };
  var METAL = { top: '#eef1f5', side: '#c9d0da', round: '#d9dfe7' };
  var GOLD = { top: '#F5D99B', side: '#DCAB60', round: '#EAC17B' };
  var CLIPS = 0;
  var cable = function (d, w) {   // a wire: a light core inside a dark edge, so it shows on both themes
    return '<path d="' + d + '" fill="none" stroke="#7D8CA8" stroke-width="' + w + '" stroke-linecap="round"/>' +
      '<path d="' + d + '" fill="none" stroke="#C3CCDB" stroke-width="' + n(w - 1.6) + '" stroke-linecap="round"/>';
  };

  // Form: a paper form on a clipboard, standing upright with its face along U (the front face): a JSON schema,
  // a test case, a ticket, a checklist or a scorecard. o: rows [{label, mark 'ok' | 'bad'}] (a row with no label is a
  // grey line; up to 5, or 4 with a title), title (bold first line), mat (the board), highlight, enter, dim.
  // Labels are tiny: keep them to one short word, and put real names in pills. (x, y) is the top-face centre of the
  // board; it stands on a small foot, floor at y + 46. Outline G.form(x, y).
  function Form(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 18, hv = 2.5, h = 42, s = '';
    var rows = (o.rows || [{ mark: 'ok' }, { mark: 'ok' }, {}, { short: true }]).slice(0, o.title ? 4 : 5);
    if (o.highlight) s += ring(x, y + h + 4, hu + 6, 15);
    s += prism(x, y + h, hu - 4, 8, 4, 'slab');
    s += prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false });
    var g = PRO.rr(-hu + 3, 5, 2 * hu - 6.4, h - 8.4, PAPER.top, 1.6, .7);
    var ry = 11.5;
    // a full form (4 rows under a title, or 5 rows) steps closer, so its last row stays on the paper
    // (the paper ends at y 37: the last label's baseline must stay above 36.4, also in a wide font such as Inter)
    var full = rows.length > (o.title ? 3 : 4), step = full ? (o.title ? 5.5 : 5.8) : 6.6;
    if (o.title) { g += txt(0, ry + 1.8, o.title, 6.2, { weight: 800, max: 2 * hu - 9 }); ry += full ? 6.6 : 7.4; }
    rows.forEach(function (r) {
      var bx = -hu + 5.5;
      g += PRO.rr(bx, ry - 2.6, 4.4, 4.4, '#FFFFFF', 1.1, .7);
      if (r.mark === 'ok') g += tick(bx + 2.2, ry - .3, .95); else if (r.mark === 'bad') g += cross(bx + 2.2, ry - .4, .85);
      g += r.label ? txt(bx + 7, ry + 1.6, r.label, 5.4, { anchor: 'start', max: hu - 3.9 - (bx + 7) })
        : '<rect x="' + n(bx + 7) + '" y="' + n(ry - 1.1) + '" width="' + n(2 * hu - 18 - (r.short ? 9 : 0)) + '" height="1.7" rx=".85" fill="#A9B4C8"/>';
      ry += step;
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    // the clip on the top edge
    s += prism(x, y - 2, 6.4, hv + 1.2, 4.4, STEEL, { shadow: false }) + prism(x, y - 4.4, 3.2, hv - .6, 2.4, STEEL, { shadow: false });
    return wrapG('ido-form', s, o);
  }
  G.form = function (x, y) { return { x: x, y: y, a: 24, t: 46 }; };
  D.Form = Form;

  // Receipt: a paper slip that comes out of a small till: an itemized cost, a trace read as an itemized statement,
  // an answer with its sources. o: lines (grey item lines, 1 to 6, default 4), total (short text printed bold under
  // the dashed rule), mat (the till), highlight, enter, dim. (x, y) is the top of the slip; the till stands on the
  // floor at y + 50. Outline G.receipt(x, y).
  function Receipt(o) {
    o = o || {}; var x = o.x, y = o.y, ty = y + 38, s = '';
    if (o.highlight) s += ring(x, y + 50, 20, 20);
    s += prism(x, ty, 13, 13, 12, o.mat || { top: '#7E8CA8', side: '#5A6884' }) + '<path d="' + PRO.ringD(x, ty, -11.4, 11.4, -2, 2, 1.7, 0) + '" fill="#36425C"/>';
    // a small display and the keys on the front, a line on the side
    s += '<g transform="' + onLeft(x, ty, 13) + '">' + PRO.rr(-7.4, 2.8, 8.6, 4, '#CFE0F0', 1, .6) + [2.8, 5.4].map(function (a) { return '<circle cx="' + n(a + .8) + '" cy="4.8" r=".9" fill="#DDE4EE"/>'; }).join('') + PRO.stroke('M-6.6,9 H6.6', '#36425C', .8, .5) + '</g>';
    var L = Math.max(1, Math.min(6, o.lines == null ? 4 : o.lines)), top = -36, w = 10.5, zig = '';
    for (var i = 0; i <= 8; i++) zig += ' L' + n(-w + i * 2 * w / 8) + ',' + n(top + (i % 2 ? -1.8 : 0));
    var g = '<path d="M' + n(-w) + ',1 V' + n(top) + zig + ' V1 Z" fill="' + PAPER.top + '"' + PRO.line(PAPER.top, .9) + ' stroke-linejoin="round"/>';
    for (var k = 0; k < L; k++) {
      var ly = top + 5 + k * 3.8;
      g += '<rect x="' + n(-w + 2.2) + '" y="' + n(ly) + '" width="' + n(2 * w - 8.4 - (k % 2) * 3) + '" height="1.4" rx=".7" fill="#A9B4C8"/>' +
        '<rect x="' + n(w - 4.6) + '" y="' + n(ly) + '" width="2.6" height="1.4" rx=".7" fill="#A9B4C8"/>';
    }
    var ey = top + 5 + L * 3.8 + .6;
    g += '<path d="M' + n(-w + 2) + ',' + n(ey) + ' H' + n(w - 2) + '" stroke="#8F9CB4" stroke-width=".7" stroke-dasharray="1.6 1.2"/>';
    g += o.total ? txt(0, ey + 6, o.total, 5.4, { weight: 800, max: 2 * w - 3 }) : '<rect x="' + n(w - 9) + '" y="' + n(ey + 2.4) + '" width="7" height="2" rx="1" fill="#46536E"/>';
    s += '<g transform="' + planeU(x, ty) + '">' + g + '<rect x="' + n(-w) + '" y="-5" width="' + 2 * w + '" height="5.6" fill="#1B2B4D" fill-opacity=".07"/></g>';
    return wrapG('ido-receipt', s, o);
  }
  // the slip (a sheet along U, 2 px under y, down to the till) and the till (top face at y + 38, 12 high)
  G.receipt = function (x, y) { return { x: x, y: y, a: 26, t: 50, parts: [{ z: 2, hu: 10.5, hv: 0, t: 36 }, { z: 38, hu: 13, hv: 13, t: 12 }] }; };
  D.Receipt = Receipt;

  // Ledger: an open log book; each line is one entry, written in order and never changed: a trace log, an event
  // history, an audit record, a durable agent's history, a write-ahead log, saved chat threads.
  // o: rows (filled lines, 0 to 12, default 7; the newest is orange unless fresh is false), mat (the cover),
  // highlight, enter, dim. The spine runs along U; entries go from the back of the left page to the front of the
  // right page. (x, y) is the top-face centre; floor at y + 8. Outline G.ledger(x, y).
  function Ledger(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 14, hv = 22, s = '';
    var filled = Math.max(0, Math.min(12, o.rows == null ? 7 : o.rows));
    if (o.highlight) s += ring(x, y + 8, hu + 7, hv + 7);
    s += prism(x, y + 5, hu, hv, 3, o.mat || 'purple', { sdy: 3 });
    [-1, 1].forEach(function (side, p) {
      var c = Q(x, y + 2.4, 0, side * 10.8), g = '';
      s += prism(c[0], c[1], hu - 1.6, 9.8, 2.6, PAPER, { shadow: false, sw: 1 });
      for (var i = 0; i < 6; i++) {
        var k = p * 6 + i, a = -hu + 5.4 + i * 3.8, on = k < filled, last = on && k === filled - 1 && o.fresh !== false;
        g += '<rect x="' + n(a) + '" y="' + n(-7.2 + (i % 3) * .8) + '" width="1.5" height="' + n(14 - (i % 3) * 1.6) + '" rx=".75" fill="' + (last ? '#EDB689' : on ? '#A9B4C8' : '#DCE3EC') + '"/>';
      }
      s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    });
    s += '<path d="M' + P(Q(x, y + 2.4, -hu + 1.6, 0)) + ' L' + P(Q(x, y + 2.4, hu - 1.6, 0)) + '" stroke="' + INK + '" stroke-opacity=".45" stroke-width="0.68"/>';
    var r0 = Q(x, y + 2.4, hu - 2.4, -.8);   // a ribbon marker over the front edge
    s += '<path d="M' + P(r0) + ' l1.8,.9 v6.4 q0,.9 -.8,.4 l-.8,-1 q-.4,-.4 -.8,-.2 q-.8,.2 -.8,-.6 v-6 z" fill="' + BAD + '" stroke="' + PRO.tone(BAD) + '" stroke-width="0.6" stroke-linejoin="round"/>';
    return wrapG('ido-ledger', s, o);
  }
  G.ledger = function (x, y) { return { x: x, y: y, a: 36, t: 8, hu: 14, hv: 22 }; };
  D.Ledger = Ledger;

  // Bucket: a token bucket, for a rate limit or a quota: tokens drip in at a fixed rate, each call takes some out,
  // and an empty bucket means wait. o: fill (0 to 1, default .6), drip (true: a token falls in from above), mat,
  // highlight, enter, dim. (x, y) is the centre of the rim; floor at y + 30. Outline G.bucket(x, y): a round node.
  function Bucket(o) {
    o = o || {}; var x = o.x, y = o.y, rx = 18, ry = 9, h = 30, rb = 14, s = '', c = toned(o.mat || 'blue'), ln = PRO.tone(c.r);
    var f = o.fill == null ? .6 : Math.max(0, Math.min(1, o.fill)), id = PRO.newId(), sd = PRO.across([[0, PRO.mix(c.l, c.r, .3)], [.3, PRO.mix(c.l, '#FFFFFF', .3)], [.6, c.l], [1, c.r]]), inn = PRO.across([[0, PRO.mix(c.r, '#2B3A5C', .3)], [1, PRO.mix(c.l, '#2B3A5C', .06)]]);
    if (o.highlight) s += floorRing(x, y + h + 1, 28);
    s += floorShadow(x, y + h + 2, rb + 7);
    s += PRO.rod('M' + P([x - rx + 1.4, y]) + ' Q' + P([x, y - 28]) + ' ' + P([x + rx - 1.4, y]), 1.5, '#A9B4C8');   // the handle
    s += '<defs>' + sd.d + inn.d + '<clipPath id="' + id + '"><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (rx - 1.7) + '" ry="' + (ry - 1.1) + '"/></clipPath></defs>';
    s += '<path d="M' + P([x - rx, y]) + ' L' + P([x - rb, y + h - 1]) + ' A' + rb + ',' + rb / 2 + ' 0 0 0 ' + P([x + rb, y + h - 1]) + ' L' + P([x + rx, y]) + ' Z" fill="url(#' + sd.id + ')" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/>';
    // two hoops round the body, the rim, the inside
    [[8, 16.9], [23, 14.9]].forEach(function (b) { s += PRO.stroke('M' + P([x - b[1], y + b[0] + .6]) + ' A' + b[1] + ',' + b[1] / 2 + ' 0 0 0 ' + P([x + b[1], y + b[0] + .6]), ln, .9, .45); });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + rx + '" ry="' + ry + '" fill="' + c.t + '" stroke="' + ln + '" stroke-width="1"/><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (rx - 1.7) + '" ry="' + (ry - 1.1) + '" fill="url(#' + inn.id + ')"/>';
    if (f > 0) {
      var d = (1 - f) * (h - 4), r = rx - 1.7 - (rx - rb) * d / h, cy = y + d * .55, coins = '';
      [[1, -3.2], [-4, -3.4], [5, -1.4], [-7, -1], [-11, 1.6], [9, 2], [-1, 2.6]].forEach(function (c, i) { var a = x + c[0] * r / rx, b = cy + c[1] * .5; coins += '<ellipse cx="' + n(a) + '" cy="' + n(b + .9) + '" rx="3.4" ry="1.7" fill="#C99A4E"/><ellipse cx="' + n(a) + '" cy="' + n(b) + '" rx="3.4" ry="1.7" fill="' + (i % 2 ? '#F5D99B' : '#F0CB85') + '" stroke="#B98F4C" stroke-width=".5"/>'; });
      s += '<g clip-path="url(#' + id + ')"><ellipse cx="' + n(x) + '" cy="' + n(cy) + '" rx="' + n(r) + '" ry="' + n(r / 2) + '" fill="' + GOLD.side + '"/>' + coins + '</g>';
    }
    [-1, 1].forEach(function (q) { s += '<circle cx="' + n(x + q * (rx - 1.4)) + '" cy="' + n(y + 1.6) + '" r="1.7" fill="#DDE4EE" stroke="#7D8CA8" stroke-width=".7"/>'; });
    if (o.drip) s += '<path d="M' + P([x + 3, y - 30]) + ' V' + n(y - 21) + '" stroke="#8F9CB4" stroke-width=".8" stroke-dasharray="2 2"/><ellipse cx="' + n(x + 3) + '" cy="' + n(y - 15.2) + '" rx="3.6" ry="1.8" fill="#C99A4E"/><ellipse cx="' + n(x + 3) + '" cy="' + n(y - 16.2) + '" rx="3.6" ry="1.8" fill="' + GOLD.top + '" stroke="#B98F4C" stroke-width=".6"/>';
    return wrapG('ido-bucket', s, o);
  }
  G.bucket = function (x, y) { return { x: x, y: y, r: 22 }; };
  D.Bucket = Bucket;

  // Conveyor: a belt that carries items one at a time: a pipeline, a queue, a batch, an ingest job, a CI run.
  // o: cells (length in grid cells, default 6), axis 'V' (default) | 'U', items [mat | {mat}] (boxes 2 cells apart,
  // items[0] nearest the out end at +axis), arrows (default true: chevrons on the belt toward +axis), highlight,
  // enter, dim. (x, y) is the top-face centre of the belt; the belt top is 12 px above the floor.
  // Outline G.conveyor(x, y, cells, axis): links stop at its real sides and ends.
  function Conveyor(o) {
    o = o || {}; var x = o.x, y = o.y, k = o.cells || 6, U = o.axis === 'U', L = 7 * k, W = 9, F = y + 12, s = '', g = '', t, c;
    var hu = U ? L : W, hv = U ? W : L, FR = { t: '#E6EBF2', l: '#C3CDDC', r: '#9FADC3' }, LEG = { t: '#B4BFD0', l: '#A3B0C5', r: '#8595B0' };
    var at = function (t, z) { return U ? Q(x, y, t, 0, z) : Q(x, y, 0, t, z); };
    if (o.highlight) s += ring(x, F, hu + 7, hv + 7);
    s += PRO.shade(x, F, -hu + 1, hu - 1, -hv + 1, hv - 1, 0, .2);
    // the legs, the frame, the belt in it
    (U ? [-L + 6, L - 6] : [L - 6, -L + 6]).forEach(function (t) { [W - 2.6, -W + 2.6].forEach(function (b) { s += U ? PRO.box(x, F, t - 1.6, t + 1.6, b - 1.4, b + 1.4, 0, 6, LEG, { R: .9, f: 0 }) : PRO.box(x, F, -b - 1.4, -b + 1.4, t - 1.6, t + 1.6, 0, 6, LEG, { R: .9, f: 0 }); }); });
    s += PRO.box(x, F, -hu, hu, -hv, hv, 4.4, 12, FR, { R: 4, f: 1 });
    s += '<path d="' + PRO.ringD(x, y, -hu + 2.2, hu - 2.2, -hv + 2.2, hv - 2.2, 2.6, 0) + '" fill="#7F8DA8" stroke="#66758F" stroke-width=".8"/>';
    for (t = -L + 7; t <= L - 6.5; t += 7) g += U ? 'M' + n(t) + ',-5.4 V5.4 ' : 'M-5.4,' + n(t) + ' H5.4 ';
    g = PRO.stroke(g, '#66758F', .9, .75);
    var items = o.items || [];
    if (o.arrows !== false) for (c = -L + 14; c <= L - 10; c += 28) {
      var busy = items.some(function (it, i) { return Math.abs((L - 14 - 28 * i) - c) < 10; });
      if (!busy) g += PRO.stroke(U ? 'M' + n(c - 2) + ',-3.4 L' + n(c + 2) + ',0 L' + n(c - 2) + ',3.4' : 'M-3.4,' + n(c - 2) + ' L0,' + n(c + 2) + ' L3.4,' + n(c - 2), '#F3D9A0', 1.7);
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>'; g = '';
    // the ends of the rollers on the long side
    for (t = -L + 7; t <= L - 6.5; t += 14) g += '<circle cx="' + n(t) + '" cy="4.1" r="1.5" fill="#EEF2F7" stroke="#7D8CA8" stroke-width=".6"/>';
    s += '<g transform="' + (U ? onLeft(x, y, W) : onRight(x, y, W)) + '">' + g + '</g>';
    var boxes = items.map(function (it, i) { return { t: L - 14 - 28 * i, mat: (it && it.mat) || it || 'orange' }; }).filter(function (b) { return b.t > -L; });
    boxes.sort(function (a, b) { return U ? a.t - b.t : b.t - a.t; });   // far boxes first
    boxes.forEach(function (b) { var c = at(b.t); s += prism(c[0], c[1] - 9, 5.5, 5.5, 9, b.mat); });
    return wrapG('ido-conveyor', s, o);
  }
  G.conveyor = function (x, y, k, axis) { var L = 7 * (k || 6), U = axis === 'U'; return { x: x, y: y, a: L + 9, t: 12, hu: U ? L : 9, hv: U ? 9 : L }; };
  D.Conveyor = Conveyor;

  // Trays: a sorting rack with cubbies: the classes or intents a classifier sorts into, the clusters of an IVF index,
  // the routes of a router. o: bins [{n (slips, 0 to 4), hit (true: the cubby that took the newest item, green)}]
  // (up to 6, in 2 rows of 3 on the front face), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at
  // y + 38. Outline G.trays(x, y).
  function Trays(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 21, hv = 9, h = 38, s = '';
    var bins = (o.bins || [{ n: 2 }, { n: 1 }, { n: 3 }, { n: 0 }, { n: 2, hit: true }, { n: 1 }]).slice(0, 6);
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || WOOD);
    var cw = 11.7, ch = 13.4, g = '';
    bins.forEach(function (b, i) {
      var a0 = -17.4 + (i % 3) * cw, z0 = 5 + Math.floor(i / 3) * (ch + 2.4), m = Math.min(4, b.n || 0);
      g += PRO.hole(a0, z0, cw - 1.6, ch, 2.8, b.hit ? { b: '#A9C49C', s: '#86A97B', f: '#D3E6C9' } : null, b.hit ? { line: '#5E974B', lw: 1.7 } : {});
      for (var k = 0; k < m; k++) { var f = b.hit && k === m - 1 ? '#EDB689' : PAPER.top; g += PRO.rr(a0 + 1.7, z0 + ch - 3.4 - k * 2.3, cw - 4.4, 2, f, .7, .6); }
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-trays', s, o);
  }
  G.trays = function (x, y) { return { x: x, y: y, a: 30, t: 38 }; };
  D.Trays = Trays;

  // Signpost: a router: a post with arrow boards along the grid axes, one board per route; the route taken is green.
  // o: arms [{dir 'U' | '-U' | 'V' | '-V', label, on}] (up to 3, from the top; boards that point up the grid, V and -U,
  // go above those that point down, U and -V, so two boards never cross), highlight, enter, dim.
  // Board labels are one short word; links reach the post. (x, y) is the top of the post; floor at y + 52.
  // Outline G.signpost(x, y).
  function Signpost(o) {
    o = o || {}; var x = o.x, y = o.y, H = 52, s = '';
    var arms = (o.arms || [{ dir: 'V', on: true }, { dir: '-U' }, { dir: 'U' }]).slice(0, 3);
    var low = function (a) { return a.dir === 'U' || a.dir === '-V' ? 1 : 0; };   // boards that point down the grid go lower
    arms = arms.map(function (a, i) { return { a: a, i: i }; }).sort(function (p, q) { return low(p.a) - low(q.a) || p.i - q.i; }).map(function (p) { return p.a; });
    if (o.highlight) s += ring(x, y + H, 16, 16);
    var board = function (a, i) {
      var along = a.dir === 'U' || a.dir === '-U' ? 'U' : 'V', sg = a.dir.charAt(0) === '-' ? -1 : 1, L = 35, hh = 9.5, t = along === 'U' ? 1.7 : -1.7;
      var x0 = sg * 1.6, x1 = sg * (L - 5.4), x2 = sg * L, d = PRO.poly([[x0, 0], [x1, 0], [x2, hh / 2], [x1, hh], [x0, hh]], 1.8), fl = a.on ? '#BFDBB1' : '#FFFFFF', bk = a.on ? '#94B985' : '#C7D0DE', ln = a.on ? '#5F8455' : '#8F9CB4';
      // the board has a thickness: its back lies a little farther away
      var g = '<path d="' + d + '" transform="translate(' + t + ' -1.7)" fill="' + bk + '" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/><path d="' + d + '" transform="translate(' + t / 2 + ' -.85)" fill="' + bk + '"/><path d="' + d + '" fill="' + fl + '" stroke="' + ln + '" stroke-width=".8" stroke-linejoin="round"/>';
      g += a.label ? txt(sg * (L / 2 + .75), hh / 2 + 2.3, a.label, 6.2, { weight: 800, max: L - 14 }) : PRO.stroke('M' + sg * 8 + ',' + hh / 2 + ' H' + sg * 25, a.on ? '#7FA271' : '#B9C3D4', 1.7);   // clear of the post and the tip
      return '<g transform="' + (along === 'U' ? planeU(x, y + 5 + i * 12.5) : planeV(x, y + 5 + i * 12.5)) + '">' + g + '</g>';
    };
    var back = '', front = '';
    arms.forEach(function (a, i) { if (a.dir === 'V' || a.dir === '-U') back += board(a, i); else front += board(a, i); });
    s += cyl(x, y + H - 3, 9, 3, 'slab', { shadow: true }) + back;
    s += PRO.cyl(x, y + H - 3, 0, 0, 2.5, 0, H - 3, toned(WOOD)) + front;
    return wrapG('ido-signpost', s, o);
  }
  G.signpost = function (x, y) { return { x: x, y: y, a: 14, t: 52 }; };
  D.Signpost = Signpost;

  // Funnel: many in, few out: retrieve wide then rerank, a top-k cut, a filter, a score threshold.
  // o: in (balls in the mouth, default 7), out (balls in the cup below, default 2), mat (the funnel, default green),
  // highlight, enter, dim. (x, y) is the centre of the mouth; the funnel stands on two legs and the cup on the floor,
  // at y + 46. Outline G.funnel(x, y).
  function Funnel(o) {
    o = o || {}; var x = o.x, y = o.y, R = 20, r = 4, d = 22, F = y + 46, s = '', c = toned(o.mat || 'green'), ln = PRO.tone(c.r);
    var nin = o.in == null ? 7 : o.in, nout = o.out == null ? 2 : o.out, sd = PRO.across([[0, PRO.mix(c.l, c.r, .3)], [.32, PRO.mix(c.l, '#FFFFFF', .35)], [.6, c.l], [1, c.r]]), inn = PRO.across([[0, PRO.mix(c.r, '#2B3A5C', .34)], [1, PRO.mix(c.l, '#2B3A5C', .08)]]);
    var COL = ['#EDB689', '#AAC5E7', '#CABBE3', '#B6D6A5', '#F2CE8F', '#E3A59D', '#9fc4c9', '#EDB689', '#AAC5E7'];
    var ball = function (a, b, q, f) { return '<circle cx="' + n(a) + '" cy="' + n(b) + '" r="' + q + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width=".6"/><circle cx="' + n(a - q * .32) + '" cy="' + n(b - q * .36) + '" r="' + n(q * .3) + '" fill="#fff" fill-opacity=".7"/>'; };
    if (o.highlight) s += floorRing(x, F, 30);
    // the stand: two legs with a foot, and a cup between them
    [-1, 1].forEach(function (q) { s += PRO.pool(x + q * (R + 4), F, 4) + PRO.rod('M' + P([x + q * (R - 2), y + 2]) + ' L' + P([x + q * (R + 3.6), F - 1]) + ' h' + q * 2, 1.7, '#A9B4C8'); });
    s += PRO.pool(x, F, 13) + PRO.cyl(x, F, 0, 0, 7.1, 0, 8, { t: '#F6F8FB', l: '#E6EBF2', r: '#B9C5D8' }, { in: '#CBD5E3' });
    [[-.4, -2.4], [-3.4, 0], [3.4, .4], [0, 2.4]].slice(0, 4).filter(function (q, i) { return [3, 0, 1, 2][i] < nout; }).forEach(function (c) { s += ball(x + c[0], F - 8 + c[1] - 1, 2.6, '#A6D097'); });
    s += '<defs>' + sd.d + inn.d + '</defs><path d="M' + P([x - R, y]) + ' Q' + P([x - R + 1, y + 4]) + ' ' + P([x - r - 2, y + d - 3]) + ' Q' + P([x - r, y + d - 1]) + ' ' + P([x - r, y + d + 2]) + ' V' + n(y + d + 7) + ' A' + r + ',' + r / 2 + ' 0 0 0 ' + P([x + r, y + d + 7]) + ' V' + n(y + d + 2) + ' Q' + P([x + r, y + d - 1]) + ' ' + P([x + r + 2, y + d - 3]) + ' Q' + P([x + R - 1, y + 4]) + ' ' + P([x + R, y]) + ' Z" fill="url(#' + sd.id + ')" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + R + '" ry="' + R / 2 + '" fill="' + c.t + '" stroke="' + ln + '" stroke-width="1"/><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (R - 1.8) + '" ry="' + (R / 2 - 1.1) + '" fill="url(#' + inn.id + ')"/>';
    [[-8, -1], [-2, 2.6], [4, -2], [9, 1.6], [0, -4.6], [-6, -5], [6, 4.6], [-12, 2], [12, -2]].slice(0, Math.min(9, nin)).map(function (c, i) { return [c[0], c[1], COL[i]]; }).sort(function (a, b) { return a[1] - b[1]; }).forEach(function (c) { s += ball(x + c[0], y + c[1] - .6, 2.9, c[2]); });
    return wrapG('ido-funnel', s, o);
  }
  G.funnel = function (x, y) { return { x: x, y: y, a: 22, t: 46 }; };
  D.Funnel = Funnel;

  // Lens: a magnifying glass: a search, a close look at traces, error analysis, a reviewer who reads one case.
  // It stands in the plane of the front face, with the lens up and the handle down to the floor. o: mat (the
  // handle, default wood), highlight, enter, dim. (x, y) is the outline top; the lens centre is at y + 14, the floor
  // at y + 48. Outline G.lens(x, y): a round node.
  function Lens(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 14, R = 13, s = '', g = PRO.lin(-9, 9, [[0, '#F2F9FE'], [.55, '#D3E6F4'], [1, '#B4D0E6']], -10, 10), m = toned(o.mat || '#D3B68F').t;
    if (o.highlight) s += floorRing(x + 8, y + 48, 24);
    s += PRO.pool(x + 13, y + 48, 10, .4);
    s += '<g transform="' + planeU(x, cy) + '">' + PRO.rod('M9,14.6 L14,25.4', 4.6, m) + PRO.rod('M6.6,11.4 L8.6,14.6', 3.4, '#A9B4C8') + PRO.disc(R + 2, 2.4, { f: '#93A6C4', s: '#6E83A6' }) +
      '<defs>' + g.d + '</defs><circle r="' + (R - 1) + '" fill="url(#' + g.id + ')" stroke="#6E83A6" stroke-width=".8"/>' + PRO.stroke('M-8.6,-2.4 A9,9 0 0 1 -2.4,-8.6', '#FFFFFF', 2) + PRO.stroke('M8.8,2.4 A9,9 0 0 1 5.4,7.2', '#FFFFFF', 1.1, .8) + '</g>';
    return wrapG('ido-lens', s, o);
  }
  G.lens = function (x, y) { return { x: x, y: y, r: 17 }; };
  D.Lens = Lens;

  // Scales: a balance with two pans: a judge, a comparison, a pairwise eval, a trade-off. The beam runs along V.
  // o: tilt -1 (the front-left pan lower) | 0 | 1 (the back-right pan lower), left and right (a material for a small
  // block on that pan, or none), highlight, enter, dim. (x, y) is the top of the post; floor at y + 48.
  // Outline G.scales(x, y).
  function Scales(o) {
    o = o || {}; var x = o.x, y = o.y, H = 48, B = 26, tl = o.tilt || 0, s = '';
    if (o.highlight) s += ring(x, y + H, 30, 30);
    var ends = [Q(x, y + 6 - tl * 6, 0, B), Q(x, y + 6 + tl * 6, 0, -B)];   // back-right end first
    var pan = function (e, mat) {
      var p = [e[0], e[1] + 16], t = '<path d="M' + P(e) + ' L' + P([p[0] - 9, p[1]]) + ' M' + P(e) + ' L' + P([p[0] + 9, p[1]]) + '" stroke="#A98A55" stroke-width=".9" stroke-linecap="round"/>';
      t += cyl(p[0], p[1], 11, 2.4, GOLD, { sw: 1.2 });
      if (mat) t += prism(p[0], p[1] - 8, 4.5, 4.5, 7.4, mat, { shadow: false, sw: 1.1 });
      return t;
    };
    s += prism(x, y + H - 4, 13, 8, 4, WOOD, { sdy: 3 });
    s += pan(ends[0], o.right);
    s += prism(x, y + 4, 2.2, 2.2, H - 8, GOLD, { shadow: false, sw: 1.2 });
    s += PRO.rod('M' + P(ends[0]) + ' L' + P(ends[1]), 2.6, '#E3B65F');
    s += '<circle cx="' + n(x) + '" cy="' + n(y + 6) + '" r="3.2" fill="' + GOLD.top + '" stroke="' + PRO.tone(GOLD.top) + '" stroke-width="0.74"/>';
    s += pan(ends[1], o.left);
    return wrapG('ido-scales', s, o);
  }
  // the base, the post, the beam along V and the two pans with their hangers (tilt and the pan items as drawn)
  G.scales = function (x, y, tilt, left, right) {
    var tl = tilt || 0, p = [{ z: 44, hu: 13, hv: 8, t: 4 }, { z: 4, hu: 2.2, hv: 2.2, t: 40 }];
    var bz = function (v) { return 6 - tl * 6 * v / 26; };   // the beam's centre line, 4.6 px thick, in four pieces
    for (var k = 0; k < 4; k++) { var v0 = -28.3 + 14.15 * k, v1 = v0 + 14.15; p.push({ v: v0 + 7.075, z: Math.min(bz(v0), bz(v1)) - 2.3, hu: 1.2, hv: 7.075, t: Math.abs(bz(v1) - bz(v0)) + 4.6 }); }
    [[26, bz(26), right], [-26, bz(-26), left]].forEach(function (e) {   // hangers (narrow at the top), pan, item
      p.push({ v: e[0], z: e[1], hu: 2.25, hv: 2.25, t: 8 }, { v: e[0], z: e[1] + 8, hu: 4.5, hv: 4.5, t: 8 }, drum(0, e[0], e[1] + 16, 11, 2.4));
      if (e[2]) p.push({ v: e[0], z: e[1] + 8, hu: 4.5, hv: 4.5, t: 7.4 });
    });
    return { x: x, y: y, a: 40, t: 48, parts: p };
  };
  D.Scales = Scales;

  // Gauge: a dial with a needle over green, yellow and red zones: a metric against a limit, a budget cap, an error
  // rate, a latency target. o: value (0 to 1, default .45), mat (the housing), highlight, enter, dim.
  // (x, y) is the top-face centre of the housing; the dial is on the front face; floor at y + 32. Outline G.gauge(x, y).
  function Gauge(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 6, h = 32, s = '';
    var v = Math.max(0, Math.min(1, o.value == null ? .45 : o.value)), cy = 17, R = 9.8, g = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'slab', { sw: 1.5 });
    var pt = function (t, r) { return n(Math.cos(t) * r) + ',' + n(cy + Math.sin(t) * r); };
    var arc = function (a0, a1, col) { return '<path d="M' + pt(a0, R * .74) + ' A' + n(R * .74) + ',' + n(R * .74) + ' 0 0 1 ' + pt(a1, R * .74) + '" fill="none" stroke="' + col + '" stroke-width="3.2"/>'; };
    var PI = Math.PI, th = PI + v * PI;
    g += '<circle cx="0" cy="' + cy + '" r="' + (R + 2) + '" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.74"/>';
    g += arc(PI, PI * 1.6, '#A6D097') + arc(PI * 1.6, PI * 1.8, '#F2CE8F') + arc(PI * 1.8, PI * 2, '#E58F86');
    g += '<path d="M0,' + cy + ' L' + pt(th, R * .9) + '" stroke="' + TXT + '" stroke-width="1.5" stroke-linecap="round"/><circle cx="0" cy="' + cy + '" r="1.9" fill="' + TXT + '"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g><g transform="' + onRight(x, y, hu) + '">' + PRO.stroke('M-2.4,22 H2.4 M-2.4,24.6 H2.4 M-2.4,27.2 H2.4', '#8F9CB4', 1, .7) + '</g>';
    return wrapG('ido-gauge', s, o);
  }
  G.gauge = function (x, y) { return { x: x, y: y, a: 21, t: 32 }; };
  D.Gauge = Gauge;

  // Stopwatch: time you measure: latency, time to first token, a timeout, a deadline. It stands on its rim with its
  // face along U. o: value (0 to 1: the hand, and a red wedge for the time used, default .3), mat (the case),
  // highlight, enter, dim. (x, y) is the outline top; the centre is at y + 15, the floor at y + 30.
  // Outline G.stopwatch(x, y): a round node.
  function Stopwatch(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 15, R = 13, s = '', m = toned(o.mat || 'yellow'), G1 = '#E3B65F', G2 = '#F0CB85';
    var v = Math.max(0, Math.min(.999, o.value == null ? .3 : o.value)), t = v * 2 * Math.PI;
    if (o.highlight) s += floorRing(x + 1, cy + R + 2, 22);
    s += PRO.pool(x + 2, cy + R, 11.5);
    var g = PRO.rr(-2, -R - 5, 4, 5, G1, .8) + PRO.rr(-3.8, -R - 7.8, 7.6, 3.6, G2, 1.6) + '<g transform="rotate(42)">' + PRO.rr(-1.9, -R - 3.2, 3.8, 4, G1, 1.1) + '</g>';
    g += PRO.disc(R, 2.6, { f: m.t, s: m.r }) + '<circle r="' + (R - 2.2) + '" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".7"/>';
    var rr = R - 3, ex = n(Math.sin(t) * rr), ey = n(-Math.cos(t) * rr);
    if (v > .01) g += '<path d="M0,0 L0,' + (-rr) + ' A' + rr + ',' + rr + ' 0 ' + (v > .5 ? 1 : 0) + ' 1 ' + ex + ',' + ey + ' Z" fill="#F8D5CF"/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6, q = i % 3 ? 4.4 : 5.2; g += '<path d="M' + n(Math.sin(a) * (R - 3.4)) + ',' + n(-Math.cos(a) * (R - 3.4)) + ' L' + n(Math.sin(a) * (R - q)) + ',' + n(-Math.cos(a) * (R - q)) + '" stroke="#5A6884" stroke-width="' + (i % 3 ? .7 : 1) + '" stroke-linecap="round"/>'; }
    g += PRO.stroke('M0,0 L' + n(Math.sin(t) * (R - 5)) + ',' + n(-Math.cos(t) * (R - 5)), '#D0685E', 1.7) + '<circle r="1.7" fill="' + TXT + '"/>';
    s += '<g transform="' + planeU(x, cy) + '">' + g + '</g>';
    return wrapG('ido-stopwatch', s, o);
  }
  G.stopwatch = function (x, y) { return { x: x, y: y, r: 16 }; };
  D.Stopwatch = Stopwatch;

  // Coins: stacks of coins: a cost, a price per call, a budget; a taller stack costs more. o: stacks [count] (1 to 10
  // coins each, default [3, 6]) in a row along V, 2 cells apart and centred on x, highlight, enter, dim.
  // (x, y) is the outline top; the stacks stand on the floor at y + 30. Outline G.coins(x, y, k) for k stacks.
  function Coins(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, st = o.stacks || [3, 6], k = st.length, s = '';
    if (o.highlight) s += ring(x, F, 14, 14 * k);
    for (var i = k - 1; i >= 0; i--) {
      var v = (i - (k - 1) / 2) * 28, c = Q(x, F, 0, v), m = Math.max(1, Math.min(10, st[i]));
      s += PRO.pool(c[0], c[1] - 1, 10.5);
      for (var j = 0; j < m; j++) s += cyl(c[0] + ((j * 7) % 3 - 1) * .5, c[1] - 2.6 * (j + 1), 9, 2.6, GOLD, { sw: 1 });
      var tc = [c[0] + (((m - 1) * 7) % 3 - 1) * .5, c[1] - 2.6 * m];
      s += '<ellipse cx="' + n(tc[0]) + '" cy="' + n(tc[1]) + '" rx="5.6" ry="2.8" fill="none" stroke="#C28F46" stroke-width="0.8"/>';
    }
    return wrapG('ido-coins', s, o);
  }
  // one drum per stack (radius 9, 2.6 px a coin, floor at y + 30). Give the stacks as drawn, G.coins(x, y, [3, 6]) (the
  // taller of each stack when a step changes them): a link then stops at a tall stack and ends over a short one, which
  // lies under the plane links run on. With only a count k each stack is taken as 10 coins high, so a link never runs
  // past a stack (Stage moves its head on to the stack as drawn); with nothing, the stacks Coins() draws by default.
  G.coins = function (x, y, k) {
    var st = Array.isArray(k) ? k : null, n = st ? st.length : (k || 2), p = [];
    for (var i = 0; i < n; i++) { var m = Math.max(1, Math.min(10, st ? st[i] : (k ? 10 : [3, 6][i]))); p.push(drum(0, (i - (n - 1) / 2) * 28, 30 - 2.6 * m, 9, 2.6 * m)); }
    return { x: x, y: y, a: 10 + 14 * (n - 1), t: 30, parts: p };
  };
  D.Coins = Coins;

  // Dice: chance: sampling above temperature 0, a run that can come out different, trials for pass@k.
  // o: value (1 to 6, the top face, default 5), mat (default white), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 18. Outline G.dice(x, y).
  function Dice(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 11, h = 18, v = Math.max(1, Math.min(6, o.value || 5)), s = '';
    var LAY = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [-1, 1], [1, -1], [1, 1]], 5: [[-1, -1], [-1, 1], [0, 0], [1, -1], [1, 1]], 6: [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]] };
    var free = [1, 2, 3, 4, 5, 6].filter(function (q) { return q !== v && q !== 7 - v; }), lv = free[0], rv = free.filter(function (q) { return q !== lv && q !== 7 - lv; })[0];
    var pips = function (val, cx, cy, sx, sy) { return LAY[val].map(function (p) { return '<circle cx="' + n(cx + p[0] * sx) + '" cy="' + n(cy + p[1] * sy) + '" r="1.9" fill="' + (val === 1 ? BAD : TXT) + '"/>'; }).join(''); };
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hu + 8);
    s += prism(x, y, hu, hu, h, o.mat || PAPER, { sw: 1.5 });
    s += '<g transform="' + onTop(x, y) + '">' + pips(v, 0, 0, 5.6, 5.6) + '</g>';
    s += '<g transform="' + onLeft(x, y, hu) + '">' + pips(lv, 0, h / 2, 4.9, 4.6) + '</g>';
    s += '<g transform="' + onRight(x, y, hu) + '">' + pips(rv, 0, h / 2, 4.9, 4.6) + '</g>';
    return wrapG('ido-dice', s, o);
  }
  G.dice = function (x, y) { return { x: x, y: y, a: 22, t: 18 }; };
  D.Dice = Dice;

  // Vault: a safe for what must not leak: secrets, API keys, private data, PII. The door, its dial and its handle are
  // on the front face. o: mat (default steel), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 32.
  // Outline G.vault(x, y).
  function Vault(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 13, h = 32, s = '', cx = -2.6, cz = h / 2 - .4;
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || STEEL);
    // the door in its frame, two hinges, the dial and the handle
    var g = PRO.rr(-12.4, 3.8, 24.8, h - 7.8, '#C3CDDC', 2.2, .8) + PRO.rr(-11, 5.2, 22, h - 10.6, '#EEF2F7', 1.6, .7);
    [8, h - 13].forEach(function (z) { g += PRO.rr(-12.6, z, 2.8, 4.8, '#8F9CB4', 1, .6); });
    g += '<g transform="translate(' + cx + ' ' + cz + ')">' + PRO.disc(6.2, 1.3, { f: '#DDE4EE', s: '#A9B4C8' });
    for (var i = 0; i < 8; i++) { var a = i * Math.PI / 4; g += '<path d="M' + n(Math.cos(a) * 4) + ',' + n(Math.sin(a) * 4) + ' L' + n(Math.cos(a) * 5.2) + ',' + n(Math.sin(a) * 5.2) + '" stroke="#5A6884" stroke-width=".7" stroke-linecap="round"/>'; }
    g += '<circle r="2.5" fill="#7FA6CC" stroke="#4F6E94" stroke-width=".6"/></g>' + PRO.stroke('M7.4,' + n(cz - 4.6) + ' V' + n(cz + 4.6), '#66758F', 3) + PRO.stroke('M7.4,' + n(cz - 4.6) + ' V' + n(cz + 4.6), '#C3CDDC', 1.8);
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g><g transform="' + onRight(x, y, hu) + '">' + PRO.stroke('M-4,' + (h - 9) + ' H4 M-4,' + (h - 6) + ' H4', '#7D8CA8', 1, .6) + '</g>';
    return wrapG('ido-vault', s, o);
  }
  G.vault = function (x, y) { return { x: x, y: y, a: 29, t: 32 }; };
  D.Vault = Vault;

  // Key: an API key, a token, a permission. It lies flat along V on a low stand, so links touch it. o: mat (default
  // gold), stand (default true; false lays it on the floor), highlight, enter, dim. (x, y) is its centre; the floor is
  // at y + 13 (y + 3 with no stand). Outline G.key(x, y, stand).
  function Key(o) {
    o = o || {}; var x = o.x, y = o.y, m = o.mat ? fills(o.mat) : GOLD, s = '';
    var st = o.stand !== false;
    if (o.highlight) s += ring(x, y + (st ? 13 : 2), 14, 30);
    var shape = '<path d="M-24,0 a7.5,7.5 0 1,0 15,0 a7.5,7.5 0 1,0 -15,0 Z M-19.6,0 a3.1,3.1 0 1,0 6.2,0 a3.1,3.1 0 1,0 -6.2,0 Z" fill-rule="evenodd"/>' +
      '<path d="M-10,-1.9 H20 V1.9 H18 V6.2 H14.6 V1.9 H12.4 V5 H9 V1.9 H-10 Z"/>';
    s += st ? prism(x, y + 2.2, 10, 26, 11, 'slab', { sdy: 3 }) : floorShadow(x, y + 3, 22);
    s += '<g transform="translate(0 2.2)"><g transform="' + onTopV(x, y) + '" fill="' + m.side + '" stroke="' + PRO.tone(m.side) + '" stroke-width="0.68"' + '>' + shape + '</g></g>';
    s += '<g transform="' + onTopV(x, y) + '" fill="' + m.top + '" stroke="' + PRO.tone(m.top) + '" stroke-width="0.68">' + shape + '</g>';
    return wrapG('ido-key', s, o);
  }
  G.key = function (x, y, stand) { return stand === false ? { x: x, y: y, a: 30, t: 3 } : { x: x, y: y, a: 36, t: 13, hu: 10, hv: 26 }; };
  D.Key = Key;

  // Card: a payment card lying flat, its number masked to the last four digits: PII, card data, a payment.
  // o: last4 (default '1234'), mask (default true; false prints the published test number 4111 1111 1111 1111),
  // mat (default blue), stand (default true: a low stand, so links touch it; false lays it on the floor), highlight,
  // enter, dim. (x, y) is its centre; the floor is at y + 13 (y + 3 with no stand). Outline G.card(x, y, stand).
  function Card(o) {
    o = o || {}; var x = o.x, y = o.y, m = fills(o.mat || 'blue'), s = '';
    var num = o.mask === false ? '4111 1111 1111 1111' : '•••• •••• •••• ' + (o.last4 || '1234');
    var st = o.stand !== false;
    if (o.highlight) s += ring(x, y + (st ? 13 : 2), 18, 30);
    s += st ? prism(x, y + 2, 17, 26, 11, 'slab', { sdy: 3 }) : floorShadow(x, y + 3, 26);
    var rect = '<rect x="-24" y="-15" width="48" height="30" rx="3.4"';
    s += '<g transform="translate(0 2)"><g transform="' + onTopV(x, y) + '">' + rect + ' fill="' + m.side + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/></g></g>';
    var g = rect + ' fill="' + m.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    g += '<rect x="-18" y="-8" width="8" height="6" rx="1.2" fill="' + GOLD.top + '" stroke="' + PRO.tone(GOLD.top) + '" stroke-width="0.6"' + NS + '/><path d="M-18,-5 H-10 M-14,-8 V-2" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.6"' + NS + '/>';
    g += txt(-18, 6.5, num, 4.4, { anchor: 'start', weight: 800, max: 40 });
    g += '<rect x="-18" y="9.5" width="14" height="1.6" rx=".8" fill="' + TXT + '" fill-opacity=".35"/>';
    s += '<g transform="' + onTopV(x, y) + '">' + g + '</g>';
    return wrapG('ido-card', s, o);
  }
  G.card = function (x, y, stand) { return stand === false ? { x: x, y: y, a: 40, t: 3 } : { x: x, y: y, a: 43, t: 13, hu: 17, hv: 26 }; };
  D.Card = Card;

  // Gpu: a graphics card, whose memory decides what a model can run: the weights and the KV cache must both fit.
  // o: memory [{f (share of the memory, 0 to 1), mat}] filled from the back on the long side face (the rest is free),
  // mat (the shroud), highlight, enter, dim. It lies flat with its long side along V. (x, y) is the top-face centre
  // of the shroud; floor at y + 13. Outline G.gpu(x, y).
  function Gpu(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 11, hv = 30, h = 10, F = y + h + 3, s = '', fg = [], i;
    if (o.highlight) s += ring(x, y + 13, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu - 1, hu + 1, -hv - 2, hv + 2, 0, .3) + PRO.box(x, F, -hu - 1, hu + 1, -hv - 1.4, hv + 2, 0, 3, { t: '#8DB892', l: '#6FA07C', r: '#578466' }, { R: 2.4, f: 0 });
    for (i = -hv + 8; i < hv - 12; i += 3.6) fg.push([hu + 1.1, i, .7, hu + 1.1, i, 2.3]);
    s += PRO.stroke(PRO.seg(x, F, fg), '#EBC063', 1.9) + prism(x, y, hu, hv, h, o.mat || STEEL, { shadow: false });
    var fans = '';
    [-14, 14].forEach(function (b) {
      fans += '<g transform="translate(0 ' + b + ')"><circle r="9" fill="#66758F" stroke="#55637F" stroke-width=".8"/><circle r="7.9" fill="#7F8DA8"/>';
      for (var k = 0; k < 7; k++) fans += '<path d="M0,-2 Q4.4,-3.4 5,-7 Q1,-7.6 -1,-2 Z" transform="rotate(' + n(k * 360 / 7) + ')" fill="#C3CDDC"/>';
      fans += '<circle r="2.7" fill="#EEF2F7" stroke="#8F9CB4" stroke-width=".7"/></g>';
    });
    s += '<g transform="' + onTop(x, y) + '">' + fans + '</g>';
    var mem = o.memory || [{ f: .55, mat: 'purple' }, { f: .25, mat: 'yellow' }], id = PRO.newId(), W = 2 * hv - 10, b0 = -W / 2, bar = '', acc = 0;
    mem.forEach(function (p) {
      var w = Math.max(0, Math.min(1 - acc, p.f)) * W, col = MATS[p.mat] ? MATS[p.mat][3] : (p.mat || '#CABBE3');
      if (w > 0) bar += '<rect x="' + n(b0 + acc * W) + '" y="2.6" width="' + n(w) + '" height="4.8" fill="' + col + '"/>' + (acc > 0 ? '<path d="M' + n(b0 + acc * W) + ',2.6 v4.8" stroke="#fff" stroke-width=".8"/>' : '');
      acc += w / W;
    });
    s += '<g transform="' + onRight(x, y, hu) + '"><defs><clipPath id="' + id + '"><rect x="' + n(b0) + '" y="2.6" width="' + n(W) + '" height="4.8" rx="1.6"/></clipPath></defs>' + PRO.rr(b0, 2.6, W, 4.8, '#FFFFFF', 1.6, 0) + '<g clip-path="url(#' + id + ')">' + bar + '</g><rect x="' + n(b0) + '" y="2.6" width="' + n(W) + '" height="4.8" rx="1.6" fill="none" stroke="#6E7D98" stroke-width=".8"/></g>';
    // the metal plate with the plugs on the front-left end
    s += PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 3.4, -hv - 1.2, -.6, 15, { t: '#EEF2F7', l: '#D3DBE6', r: '#A9B6CA' }, { R: 1.1, f: 0 }) + '<g transform="' + PRO.onU(x, F, -hv - 3.4, 15) + '">' + PRO.rr(-9, 3.4, 8, 3.4, '#5A6884', .9, .6) + PRO.rr(-9, 9, 8, 3.4, '#5A6884', .9, .6) + PRO.stroke('M2.6,4 V12 M5.4,4 V12 M8.2,4 V12', '#8F9CB4', 1.1) + '</g>';
    return wrapG('ido-gpu', s, o);
  }
  G.gpu = function (x, y) { return { x: x, y: y, a: 44, t: 13, hu: 12, hv: 32 }; };
  D.Gpu = Gpu;

  // Container: a shipping container: a container image, a deploy, one sealed and versioned package.
  // o: mat (default orange), label (one short word on the long side), highlight, enter, dim. Long side along V,
  // doors on the front-left end. (x, y) is the top-face centre; floor at y + 26. Outline G.container(x, y).
  function Container(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 12, hv = 30, h = 26, F = y + h, s = '', c = toned(o.mat || 'orange'), dk = PRO.tone(c.r), a = '', b;
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'orange');
    // ribs on the long side between a sill and a top rail; each rib has a dark and a light edge
    for (b = -hv + 7; b <= hv - 5; b += 4) a += 'M' + n(b) + ',5.4 V' + (h - 5.4) + ' ';
    a = PRO.stroke(a, dk, 1.5, .42) + '<g transform="translate(1.1 0)">' + PRO.stroke(a, '#FFFFFF', .7, .4) + '</g>';
    if (o.label) a += PRO.rr(-15, h / 2 - 6, 30, 11.4, '#FFFFFF', 2.2, .7) + txt(0, h / 2 + 2.6, o.label, 7.2, { weight: 800, max: 26 });
    s += '<g transform="' + onRight(x, y, hu) + '">' + a + '</g>';
    // two doors, each with one lock bar
    a = '';
    [-8.6, .5].forEach(function (q, i) { a += PRO.rr(q, 4, 8.1, h - 8, PRO.mix(c.l, c.t, .45), 1.4, .7) + PRO.stroke('M' + n(q + 4) + ',6.4 V' + (h - 6.4), dk, 1.7) + PRO.stroke('M' + n(q + 4) + ',6.4 V' + (h - 6.4), '#E6EBF2', .9) + PRO.stroke('M' + n(q + 4) + ',14 h' + (i ? 2.4 : -2.4), dk, 1.8); });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + a + '</g>';
    a = []; for (b = -hv + 9; b <= hv - 7; b += 8) a.push([-hu + 4.5, b, 0, hu - 4.5, b, 0]);
    s += PRO.stroke(PRO.seg(x, y, a), c.r, .8, .4);
    return wrapG('ido-container', s, o);
  }
  G.container = function (x, y) { return { x: x, y: y, a: 42, t: 26, hu: 12, hv: 30 }; };
  D.Container = Container;

  // Socket: a power strip with sockets in a row along V: one standard plug for many tools (MCP), a slot for an
  // adapter. o: ports (default 4), plugged [index | {i, mat}] (a plug with a short cable in that socket), on (default
  // true: the switch light is green), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 7.
  // Outline G.socket(x, y, ports).
  function Socket(o) {
    o = o || {}; var x = o.x, y = o.y, k = o.ports || 4, hu = 9, hv = 7 * k + 5, h = 7, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    var tail = Q(x, y + 4, 0, hv);
    s += cable('M' + P(tail) + ' q8,-4 14,2 t12,4', 3);
    s += prism(x, y, hu, hv, h, { top: '#fbf8f3', side: '#e2dbd0' }, { sw: 1.4 });
    var g = '', bs = [];
    for (var i = 0; i < k; i++) bs.push(-hv + 12 + 14 * i);
    g += '<rect x="-3" y="' + n(-hv + 2) + '" width="6" height="4" rx="1.2" fill="' + (o.on === false ? BAD : '#89C082') + '" stroke="' + PRO.tone((o.on === false ? BAD : '#89C082')) + '" stroke-width="0.6"' + NS + '/>';
    bs.forEach(function (b) {
      g += '<rect x="-4.8" y="' + n(b - 4.8) + '" width="9.6" height="9.6" rx="2.4" fill="#efe9e0" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/>' +
        '<rect x="-2.6" y="' + n(b - 2.2) + '" width="5.2" height="1.3" rx=".6" fill="' + TXT + '"/><rect x="-2.6" y="' + n(b + .9) + '" width="5.2" height="1.3" rx=".6" fill="' + TXT + '"/>';
    });
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    var plugs = (o.plugged || []).map(function (p) { return typeof p === 'number' ? { i: p } : p; }).filter(function (p) { return p.i >= 0 && p.i < k; });
    plugs.sort(function (a, b) { return b.i - a.i; });
    plugs.forEach(function (p) {
      var c = Q(x, y, 0, bs[p.i]);
      s += prism(c[0], c[1] - 8, 4, 4, 8, p.mat || 'blue', { shadow: false, sw: 1.1 });
      s += cable('M' + P([c[0], c[1] - 9]) + ' q-2,-9 -11,-11 t-10,4', 2.6);
    });
    return wrapG('ido-socket', s, o);
  }
  G.socket = function (x, y, k) { var hv = 7 * (k || 4) + 5; return { x: x, y: y, a: 9 + hv, t: 7, hu: 9, hv: hv }; };
  D.Socket = Socket;

  // Table: rows and columns on a floor tile: a database table, a dataset, a test set, a spreadsheet, a results grid.
  // Rows run along U (the header at the back), columns along V. o: rows (default 4, not counting the header), cols
  // (default 3), header (default true: a blue first row), hl (a row index, or a list, to light in orange), status
  // [ 'ok' | 'bad' | '' per row] (colours the last cell green or red), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 5. Outline G.table(x, y, rows, cols).
  function Table(o) {
    o = o || {}; var x = o.x, y = o.y, R = o.rows || 4, C = o.cols || 3, head = o.header !== false, ch = 10, cw = 16, s = '';
    var NR = R + (head ? 1 : 0), su = NR * ch / 2 + 4, sv = C * cw / 2 + 4, hl = o.hl == null ? [] : [].concat(o.hl), g = '';
    if (o.highlight) s += ring(x, y + 8, su + 8, sv + 8);
    s += prism(x, y, su, sv, 5, 'slab', { sdy: 3 });
    for (var r = 0; r < NR; r++) {
      var row = r - (head ? 1 : 0), isH = head && r === 0, lit = !isH && hl.indexOf(row) >= 0, st = !isH && o.status ? o.status[row] : '';
      for (var c = 0; c < C; c++) {
        var fill = isH ? '#AAC5E7' : lit ? '#EDB689' : (c === C - 1 && st === 'ok') ? '#A6D097' : (c === C - 1 && st === 'bad') ? '#E58F86' : '#FFFFFF';
        g += '<rect x="' + n(-NR * ch / 2 + r * ch + .7) + '" y="' + n(-C * cw / 2 + c * cw + .7) + '" width="' + n(ch - 1.4) + '" height="' + n(cw - 1.4) + '" rx="1.2" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (lit ? 1 : .7)) + '"' + NS + '/>';
      }
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    return wrapG('ido-table', s, o);
  }
  G.table = function (x, y, R, C) { var hu = ((R || 4) + 1) * 5 + 4, hv = (C || 3) * 8 + 4; return { x: x, y: y, a: hu + hv, t: 5, hu: hu, hv: hv }; };
  D.Table = Table;

  // Podium: a ranking: a leaderboard, a benchmark, reranked results, the best of several runs. Three steps in a row
  // along V: first in the middle (tallest), second at the front-left, third at the back-right, each numbered on its
  // front-right face. o: highlight, enter, dim. (x, y) is the top-face centre of the first step; floor at y + 24.
  // Outline G.podium(x, y).
  function Podium(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '';
    if (o.highlight) s += ring(x, F, 19, 41);
    [{ v: 22, h: 10, k: 3, mat: 'orange' }, { v: 0, h: 24, k: 1, mat: 'yellow' }, { v: -22, h: 16, k: 2, mat: 'slab' }].forEach(function (st) {
      var c = Q(x, F - st.h, 0, st.v);
      s += prism(c[0], c[1], 11, 11, st.h, st.mat, { sdy: 3 });
      s += '<g transform="' + onRight(c[0], c[1], 11) + '">' + txt(0, Math.min(st.h / 2 + 3.6, st.h - 1.5), String(st.k), st.h < 12 ? 7 : 9, { weight: 800 }) + '</g>';
    });
    return wrapG('ido-podium', s, o);
  }
  G.podium = function (x, y) { return { x: x, y: y, a: 44, t: 24, hu: 11, hv: 33 }; };
  D.Podium = Podium;

  // Photo: a picture in a frame on a small foot: an image as input, a screenshot, a scanned page, a chart in a
  // document. o: mat (the frame), highlight, enter, dim. (x, y) is the top-face centre of the frame; floor at y + 34.
  // Outline G.photo(x, y).
  function Photo(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 2, h = 30, s = '', id = PRO.newId(), sky = PRO.lin(0, 0, [[0, '#CFE4F4'], [1, '#F0F7FC']], 4, 24);
    if (o.highlight) s += ring(x, y + h + 4, hu + 6, 14);
    s += prism(x, y + h, hu - 4, 7, 4, 'slab') + prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false });
    var g = '<defs>' + sky.d + '<clipPath id="' + id + '"><rect x="' + (-hu + 3.4) + '" y="3.4" width="' + (2 * hu - 6.8) + '" height="' + (h - 6.8) + '" rx="1.8"/></clipPath></defs><g clip-path="url(#' + id + ')"><rect x="-14" y="2" width="28" height="26" fill="url(#' + sky.id + ')"/><circle cx="6" cy="9" r="3" fill="#F2CE8F"/><path d="M-14,22 L-5.8,11.4 Q-5,10.4 -4.2,11.4 L6,24 V30 H-14 Z" fill="#94B985"/><path d="M-7.6,13.7 L-5.8,11.4 Q-5,10.4 -4.2,11.4 L-2.4,13.7 L-4,13.4 L-5.2,14.6 L-6.2,13.4 Z" fill="#fff"/><path d="M-3,28 L4.2,17 Q5,16 5.8,17 L14,28 Z" fill="#B6D6A5"/><path d="M-14,23.4 Q-4,21 14,25 V30 H-14 Z" fill="#CFE5C2"/></g><rect x="' + (-hu + 3.4) + '" y="3.4" width="' + (2 * hu - 6.8) + '" height="' + (h - 6.8) + '" rx="1.8" fill="none" stroke="#8A7A64" stroke-width=".8"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-photo', s, o);
  }
  G.photo = function (x, y) { return { x: x, y: y, a: 22, t: 34 }; };
  D.Photo = Photo;

  // Mic: a desk microphone: speech as input, a voice agent, a recorded call. o: waves (true: sound arcs beside it),
  // mat (the base), highlight, enter, dim. (x, y) is the top of the head; floor at y + 44. Outline G.mic(x, y).
  function Mic(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '';
    if (o.highlight) s += floorRing(x, F, 22);
    s += cyl(x, F - 4, 12, 4, o.mat || DARK, { shadow: true, sw: 1.3 });
    s += PRO.rod('M' + P([x, F - 4.6]) + ' V' + n(y + 26), 2.6, '#A9B4C8') + PRO.rod('M' + P([x - 9, y + 12]) + ' Q' + P([x - 9, y + 25]) + ' ' + P([x, y + 25]) + ' Q' + P([x + 9, y + 25]) + ' ' + P([x + 9, y + 12]), 1.7, '#A9B4C8');
    // the head: a wire top, a collar, a smooth lower part
    var hd = PRO.across([[0, '#E3E9F1'], [.35, '#F4F7FA'], [1, '#A9B7CC']]), wire = '';
    for (var i = 0; i < 4; i++) wire += 'M' + P([x - 4.2, y + 4 + i * 2.7]) + ' Q' + P([x, y + 5.4 + i * 2.7]) + ' ' + P([x + 4.2, y + 4 + i * 2.7]) + ' ';
    s += '<defs>' + hd.d + '</defs><rect x="' + n(x - 6.5) + '" y="' + n(y) + '" width="13" height="21" rx="6.5" fill="url(#' + hd.id + ')" stroke="#7D8CA8" stroke-width="1"/>' + PRO.stroke(wire, '#8F9CB4', .9, .8) + PRO.stroke('M' + P([x - 6, y + 14.6]) + ' Q' + P([x, y + 17]) + ' ' + P([x + 6, y + 14.6]), '#7FA6CC', 1.7);
    if (o.waves) s += '<path d="M' + P([x + 12, y + 4]) + ' Q' + P([x + 16, y + 10]) + ' ' + P([x + 12, y + 16]) + ' M' + P([x + 17, y + 1]) + ' Q' + P([x + 23, y + 10]) + ' ' + P([x + 17, y + 19]) + '" fill="none" stroke="' + OK + '" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-mic', s, o);
  }
  G.mic = function (x, y) { return { x: x, y: y, a: 9, t: 44 }; };
  D.Mic = Mic;

  /* ---------- Chunks (added for w05d2, chunking) ---------- */
  // Chunks: index cards cut from one document, lying flat in a row along V: the chunks a splitter makes.
  // Each card shows four text lines in the colour of their section; two colours mean the cut mixed two sections.
  // o: cards [{c: a colour, or a list of 2 or 4 colours (top lines first), head (a header band at the card's top edge), mark 'ok' | 'bad',
  //   lit (a green floor ring), dim, n (a number tag at the front corner)}], over (overlap: the share of a card that
  //   repeats the card before, 0 to 0.4; the cards then shingle, and the repeated part is amber), highlight, enter, dim.
  // (x, y) is the top-face centre of the row; the cards are 3 high. Outline G.chunks(x, y, count, over):
  // links reach its ends along V.
  var CHUNK = { hu: 14, hv: 17, h: 3 };
  var chunkPitch = function (over) { return over ? 2 * CHUNK.hv * (1 - over) : 2 * CHUNK.hv + 6; };
  function Chunks(o) {
    o = o || {}; var x = o.x, y = o.y, cards = o.cards || [{}, {}, {}], N = cards.length, ov = o.over || 0;
    var hu = CHUNK.hu, hv = CHUNK.hv, h = CHUNK.h, pitch = chunkPitch(ov), half = (N - 1) * pitch / 2, s = '';
    var at = function (k) { var c = Q(x, y, 0, -half + k * pitch); return [c[0], c[1] - (ov ? k * 1.6 : 0)]; };
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, half + hv + 8);
    cards.forEach(function (cd, k) { if (cd.lit) { var c = at(k); s += ring(c[0], c[1] + h + 2, hu + 5, hv + 5); } });
    var order = cards.map(function (cd, k) { return k; });
    if (!ov) order.reverse();   // apart: back to front; shingled: each card lies on the one before it
    order.forEach(function (k) {
      var cd = cards[k], c = at(k), cols = [].concat(cd.c || '#A9B4C8'), g = prism(c[0], c[1], hu, hv, h, PAPER, { sw: 1.2, sdy: 2, sop: .16 });
      var t = '<g transform="' + onTop(c[0], c[1]) + '">';
      if (ov && k > 0) t += '<rect rx="1.2" x="' + n(-hu + .8) + '" y="' + n(-hv + .8) + '" width="' + n(2 * hu - 1.6) + '" height="' + n(2 * hv * ov - .8) + '" fill="#F2CE8F" fill-opacity=".75"/>';
      if (cd.head) t += '<rect x="' + n(-hu + 2.5) + '" y="' + n(-hv + 3.5) + '" width="3.4" height="' + n(2 * hv - 9) + '" rx="1.5" fill="#9B82C9"/>';
      var X = cd.head ? [-4.6, -.6, 3.4, 7.4] : [-8.4, -3.8, .8, 5.4], LEN = [2 * hv - 7, 2 * hv - 11, 2 * hv - 8, 2 * hv - 16];
      X.forEach(function (xx, i) {
        var col = cols[Math.floor(i * cols.length / 4)];   // two colours: two lines each; four: one per line
        t += '<rect x="' + n(xx - 1.1) + '" y="' + n(-hv + 3.5) + '" width="2.2" height="' + n(LEN[i]) + '" rx="1.1" fill="' + col + '"/>';
      });
      g += t + '</g>';
      if (cd.mark) {
        var b = Q(c[0], c[1], -hu + 4, hv - 5); b[1] -= 8;
        g += '<circle cx="' + n(b[0]) + '" cy="' + n(b[1]) + '" r="5.6" fill="#FFFFFF" stroke="' + (cd.mark === 'ok' ? OK : BAD) + '" stroke-width="1.12"/>' +
          (cd.mark === 'ok' ? tick(b[0], b[1], 1) : cross(b[0], b[1], .9));
      }
      if (cd.n != null) {
        var f = Q(c[0], c[1], hu, -hv); var w = 9 + String(cd.n).length * 5;
        g += '<g transform="translate(' + n(f[0] - w / 2 + 2) + ' ' + n(f[1] + h + 2) + ')"><rect x="0" y="0" width="' + n(w) + '" height="12" rx="6" fill="' + TXT + '"/>' +
          '<text x="' + n(w / 2) + '" y="9" class="ido-t-count" text-anchor="middle" font-size="8.5" font-weight="700" fill="#FFFFFF">' + esc(cd.n) + '</text></g>';
      }
      s += cd.dim ? '<g opacity=".3">' + g + '</g>' : g;
    });
    return wrapG('ido-chunks', s, o);
  }
  G.chunks = function (x, y, count, over) { var half = ((count || 3) - 1) * chunkPitch(over) / 2; return { x: x, y: y, a: 2 * (half + CHUNK.hv) + 12, t: 3 }; };
  D.Chunks = Chunks;

  /* ---------- Flat and 2.5D kinds (added for mixed diagrams: Sequence, Flowchart, Tiles, Stack, Spot) ----------
     Depth does not help every idea. Pick, for each step or scene, the kind that shows the idea best
     (the skill's "Choose the kind" table):
       Sequence   who says what, and when: time runs down, solid arrow = a request, dashed = a reply
       Flowchart  decisions and if-then logic: rounded ends, boxes for steps, diamonds for questions
       Tiles      a short ordered process: numbered cards with a thick edge (2.5D)
       Stack      levels, each one relies on the one below; explode: true = "what is this made of?"
       Spot       a numbered marker on an analogy scene; the key goes in pills
     Sequence, Flowchart, Tiles and Spot use screen coordinates, not grid nodes: a scene of only those returns
     grid: false, so the stage draws no floor. Stack is iso (a column of slabs) and sits on or off the floor.
     Same theme as the iso objects: ink outlines, the material colours, the diagram font, and the hard offset shadow
     of the pills. Text sits inside a box, a card or a pill (light fills), so it reads in the dark theme too.
     Arrows are ido-link paths, so the dark theme recolours them like every other link. */
  var FLAT = { blue: ['#dfebf9', '#AAC5E7'], green: ['#e2f2d7', '#B6D6A5'], orange: ['#fee6cc', '#EDB689'], yellow: ['#fff3d6', '#F2CE8F'],
    purple: ['#f2eaf9', '#CABBE3'], paper: ['#FFFFFF', '#d9cdbd'], red: ['#fbebe7', '#E1A59A'] };
  var flatMat = function (m) { return FLAT[m] || FLAT[m === 'violet' ? 'purple' : 'paper']; };
  var textW = function (t, px) { var w = D.measure ? D.measure(String(t)) : String(t).length * 6.3; return w * (px || 10.5) / 10.5; };
  // Break text into lines that fit maxW at font size px. "\n" forces a break.
  function wrapText(t, maxW, px) {
    var out = [];
    String(t).split('\n').forEach(function (para) {
      var line = '';
      para.split(' ').forEach(function (w) {
        var next = line ? line + ' ' + w : w;
        if (line && textW(next, px) > maxW) { out.push(line); line = w; } else line = next;
      });
      out.push(line);
    });
    return out;
  }
  function textLines(lines, cx, cy, px, o) {
    o = o || {}; var lh = o.lh || px * 1.36, y0 = cy - (lines.length - 1) * lh / 2 + px * 0.36;
    return lines.map(function (l, i) {
      return '<text x="' + n(cx) + '" y="' + n(y0 + i * lh) + '" class="ido-t-pill" text-anchor="middle" font-size="' + px + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || TXT) + '">' + esc(l) + '</text>';
    }).join('');
  }
  // A flat card: the hard offset shadow of a pill, a light fill, an ink outline. hi = the green glow of an active object.
  function flatBox(x, y, w, h, fill, o) {
    o = o || {}; var r = o.rx != null ? o.rx : 8, s = '';
    if (o.hi) s += PRO.lit('<rect x="' + n(x - 6) + '" y="' + n(y - 6) + '" width="' + n(w + 12) + '" height="' + n(h + 12) + '" rx="' + n(r + 6) + '"');
    s += '<rect x="' + n(x) + '" y="' + n(y + 2.5) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(r) + '" fill="#24314F"/>' +
      '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(r) + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (o.hi ? 2 : 1.4)) + '"/>';
    return s;
  }
  function flatDiamond(cx, cy, w, h, fill, o) {
    o = o || {}; var pts = function (dx, dy, g) { return poly([[cx + dx, cy - h / 2 - g + dy], [cx + w / 2 + g + dx, cy + dy], [cx + dx, cy + h / 2 + g + dy], [cx - w / 2 - g + dx, cy + dy]]); }, s = '';
    if (o.hi) s += PRO.lit('<path d="' + pts(0, 0, 8) + '"');
    return s + '<path d="' + pts(0, 2.5, 0) + '" fill="#24314F" stroke="#24314F" stroke-width="1.12" stroke-linejoin="round"/>' +
      '<path d="' + pts(0, 0, 0) + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (o.hi ? 2 : 1.4)) + '" stroke-linejoin="round"/>';
  }
  // An arrow along points (screen coordinates). dash = a reply or a step not reached yet; head: false = a plain line.
  function flatArrow(pts, o) {
    o = o || {};
    return '<path class="ido-link"' + (o.id ? ' id="' + o.id + '"' : '') + ' d="M' + pts.map(P).join(' L') + '" fill="none" stroke="' + INK + '" stroke-width="' + n(.62 * (o.w || 1.9)) + '"' +
      (o.dash ? ' stroke-dasharray="5 4.5"' : '') + ' stroke-linecap="round" stroke-linejoin="round"' + (o.head === false ? '' : ' marker-end="url(#ido-arrow)"') + '/>';
  }
  // Pull the ends of a polyline in: 4 px at the start, 9 px at the end, so the arrowhead shows (as Connect does).
  function trimEnds(p, a, b) {
    var mv = function (from, to, d) { var dx = to[0] - from[0], dy = to[1] - from[1], L = Math.sqrt(dx * dx + dy * dy) || 1; return [from[0] + dx * d / L, from[1] + dy * d / L]; };
    p = p.slice(); p[0] = mv(p[0], p[1], a == null ? 4 : a); p[p.length - 1] = mv(p[p.length - 1], p[p.length - 2], b == null ? 9 : b); return p;
  }
  function badge(cx, cy, k, o) {
    o = o || {}; var r = o.r || 8.5;
    return '<circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + r + '" fill="' + (o.fill || '#FFFFFF') + '" stroke="' + PRO.tone((o.fill || '#FFFFFF')) + '" stroke-width="0.81"/>' +
      '<text x="' + n(cx) + '" y="' + n(cy + r * 0.4) + '" class="ido-t-count" text-anchor="middle" font-size="' + n(r * 1.12) + '" font-weight="700" fill="' + (o.ink || TXT) + '">' + esc(k) + '</text>';
  }
  var pillW = function (t) { return textW(t) * 11.5 / 10.5 + 16; };   // as Pill: 11.5 px text, 8 px each side

  // ---- Sequence: who says what, and when ----
  // o = { x (centre), y (top), w, row, actors: [{ id, name, mat }], msgs: [{ from, to, text, reply }],
  //       phases: [{ at: msgIndex, label }], upto: last message shown (index), hot: message index, hiActors: [id] }
  // A message to itself (from === to) draws a small loop on the right of its lifeline.
  function seqLayout(o) {
    var A = o.actors, w = o.w || 560, row = o.row || 40, head = 30, ids = {}, ph = {};
    A.forEach(function (a, i) { ids[a.id || a.name] = i; });
    (o.phases || []).forEach(function (p) { ph[p.at] = p.label; });
    var cx = function (i) { return o.x - w / 2 + w * (i + 0.5) / A.length; };
    var y = o.y + head + 34, rows = [], phases = [];
    o.msgs.forEach(function (m, k) {
      if (ph[k] != null) { phases.push({ y: y - 14, label: ph[k] }); y += 22; }
      rows.push({ y: y, a: ids[m.from], b: ids[m.to] });
      y += m.from === m.to ? row + 12 : row;
    });
    return { cx: cx, rows: rows, phases: phases, head: head, bottom: y - row + 18, w: w };
  }
  function seqPts(lay, r) {
    var x1 = lay.cx(r.a), x2 = lay.cx(r.b);
    if (r.a === r.b) return [[x1 + 4, r.y - 6], [x1 + 34, r.y - 6], [x1 + 34, r.y + 10], [x1 + 13, r.y + 10]];
    var d = x2 > x1 ? 1 : -1; return [[x1 + d * 5, r.y], [x2 - d * 9, r.y]];
  }
  function Sequence(o) {
    var lay = seqLayout(o), A = o.actors, upto = o.upto == null ? o.msgs.length - 1 : o.upto, hiA = {}, s = '', top = '';
    (o.hiActors || []).forEach(function (k) { hiA[k] = true; });
    // phase bands: a faint rule across and a pill on the left
    lay.phases.forEach(function (p) {
      s += '<path d="M' + P([o.x - lay.w / 2, p.y]) + ' H' + n(o.x + lay.w / 2) + '" stroke="#A9B4C8" stroke-opacity=".55" stroke-width="0.88" stroke-dasharray="2 4"/>';
      top += D.Pill({ x: o.x - lay.w / 2 + pillW(p.label) / 2, y: p.y, text: p.label, tone: 'sand' });
    });
    // lifelines, then the actors on top
    A.forEach(function (a, i) {
      s += '<path class="ido-link" d="M' + P([lay.cx(i), o.y + lay.head + 3]) + ' V' + n(lay.bottom) + '" fill="none" stroke="' + INK + '" stroke-width="0.74" stroke-dasharray="2 5" stroke-opacity=".6"/>';
      var bw = Math.max(textW(a.name, 11) + 26, 86);
      s += flatBox(lay.cx(i) - bw / 2, o.y, bw, lay.head, flatMat(a.mat || 'blue')[0], { rx: 7, hi: hiA[a.id || a.name] }) +
        textLines([a.name], lay.cx(i), o.y + lay.head / 2, 11);
    });
    // messages: arrow, then a number badge and a pill above it
    o.msgs.forEach(function (m, k) {
      if (k > upto) return;
      var r = lay.rows[k], pts = seqPts(lay, r), hot = o.hot === k, self = r.a === r.b;
      s += flatArrow(pts, { dash: m.reply, w: hot ? 2.6 : 1.9, id: o.idp ? o.idp + k : null });
      var pw = pillW(m.text), gw = 21 + pw;
      var mx = self ? pts[1][0] + 8 + gw / 2 : (pts[0][0] + pts[1][0]) / 2, my = self ? r.y + 2 : r.y - 13;
      top += badge(mx - gw / 2 + 8.5, my, m.n || k + 1, hot ? { fill: '#89C082', ink: INK } : {}) +
        D.Pill({ x: mx - gw / 2 + 21 + pw / 2, y: my, text: m.text, tone: m.tone || (m.reply ? 'mint' : 'plain') });
    });
    return wrapG('ido-seq', s + top, o);
  }
  // the points of message k, for a packet: geo.pathAt(G.seqMsg(o, k), f)
  G.seqMsg = function (o, k) { var lay = seqLayout(o); return seqPts(lay, lay.rows[k]); };

  // ---- Flowchart: decisions and if-then logic ----
  // o = { nodes: [{ id, kind: 'end' | 'step' | 'ask', x, y, text, mat, maxW }], edges: [{ from, to, label, via: 'h' | 'v' }],
  //       hot: [node ids], dim: [node ids], upto: last edge drawn (index) }
  // (x, y) is the node's centre. Put the main path on one column; a branch leaves a diamond sideways (via 'h':
  // across, then down) or downwards (via 'v': down, then across). Edge labels: 'yes' is mint, 'no' is red.
  function flowNodes(o) {
    var N = {};
    o.nodes.forEach(function (d) {
      var kind = d.kind || 'step', px = 11, lines = wrapText(d.text, d.maxW || (kind === 'ask' ? 120 : 150), px);
      var t0 = Math.max.apply(null, lines.map(function (l) { return textW(l, px); })), w, h;
      if (kind === 'ask') { w = Math.max(t0 * 1.45 + 40, 116); h = Math.max(lines.length * 15 + 36, 60); }
      else { w = Math.max(t0 + 30, kind === 'end' ? 92 : 104); h = lines.length * 15 + 19; }
      N[d.id] = { d: d, kind: kind, lines: lines, x: d.x, y: d.y, w: w, h: h };
    });
    return N;
  }
  var nodeSide = function (b, s) { return s === 't' ? [b.x, b.y - b.h / 2] : s === 'b' ? [b.x, b.y + b.h / 2] : s === 'l' ? [b.x - b.w / 2, b.y] : [b.x + b.w / 2, b.y]; };
  function flowPts(N, e) {
    var A = N[e.from], B = N[e.to], dx = B.x - A.x, dy = B.y - A.y, p;
    if (Math.abs(dx) < 2) p = dy > 0 ? [nodeSide(A, 'b'), nodeSide(B, 't')] : [nodeSide(A, 't'), nodeSide(B, 'b')];
    else if (Math.abs(dy) < 2) p = dx > 0 ? [nodeSide(A, 'r'), nodeSide(B, 'l')] : [nodeSide(A, 'l'), nodeSide(B, 'r')];
    else if ((e.via || 'h') === 'h') { var a = nodeSide(A, dx > 0 ? 'r' : 'l'), b = nodeSide(B, dy > 0 ? 't' : 'b'); p = [a, [b[0], a[1]], b]; }
    else { var a2 = nodeSide(A, dy > 0 ? 'b' : 't'), b2 = nodeSide(B, dx > 0 ? 'l' : 'r'); p = [a2, [a2[0], b2[1]], b2]; }
    return trimEnds(p);
  }
  function Flowchart(o) {
    var N = flowNodes(o), hot = {}, dim = {}, s = '', nodes = '', top = '', upto = o.upto == null ? o.edges.length - 1 : o.upto;
    (o.hot || []).forEach(function (k) { hot[k] = true; }); (o.dim || []).forEach(function (k) { dim[k] = true; });
    o.edges.forEach(function (e, k) {
      if (k > upto) return;
      var p = flowPts(N, e);
      s += flatArrow(p, { dash: e.dash, id: o.idp ? o.idp + k : null });
      if (e.label) {
        var hz = Math.abs(p[1][1] - p[0][1]) < 1, pw = pillW(e.label);
        var at = hz ? [p[0][0] + (p[1][0] > p[0][0] ? 1 : -1) * (pw / 2 + 8), p[0][1] - 14] : [p[0][0] + pw / 2 + 9, p[0][1] + (p[1][1] > p[0][1] ? 16 : -16)];
        top += D.Pill({ x: at[0], y: at[1], text: e.label, tone: e.label === 'yes' ? 'mint' : e.label === 'no' ? 'danger' : 'plain' });
      }
    });
    Object.keys(N).forEach(function (id) {
      var b = N[id], d = b.d, g, f;
      if (b.kind === 'ask') { f = flatMat(d.mat || 'yellow')[0]; g = flatDiamond(b.x, b.y, b.w, b.h, f, { hi: hot[id] }); }
      else { f = flatMat(d.mat || (b.kind === 'end' ? 'green' : 'blue'))[0]; g = flatBox(b.x - b.w / 2, b.y - b.h / 2, b.w, b.h, f, { rx: b.kind === 'end' ? b.h / 2 : 7, hi: hot[id] }); }
      g += textLines(b.lines, b.x, b.y, 11, { lh: 15 });
      nodes += dim[id] ? '<g opacity=".35">' + g + '</g>' : g;
    });
    return wrapG('ido-flow', s + nodes + top, { enter: o.enter, id: o.id });  // o.dim is a list of node ids, not 'dim the whole chart'
  }
  // the points of edge k, for a packet: geo.pathAt(G.flowEdge(o, k), f)
  G.flowEdge = function (o, k) { return flowPts(flowNodes(o), o.edges[k]); };

  // ---- Tiles: a short ordered process, as numbered cards with a thick edge (2.5D) ----
  // o = { x (centre), y (top), w, h, gap, gapY, cols, steps: [{ title, text, mat }], active: index, fade: true }
  // Before the active card: done (a tick). After it: dashed arrows, and with fade the cards are pale.
  // Rows run left to right; the arrow from a row's last card turns down to the next row's first card.
  function tilesAt(o) {
    var cols = o.cols || o.steps.length, w = o.w || 150, h = o.h || 96, gx = o.gap || 46, gy = o.gapY || 54, edge = 7;
    var total = cols * w + (cols - 1) * gx;
    return { w: w, h: h, edge: edge, gy: gy, cols: cols,
      at: function (i) { return [o.x - total / 2 + (i % cols) * (w + gx), o.y + Math.floor(i / cols) * (h + edge + gy)]; } };
  }
  function tilePts(T, i) {
    var a = T.at(i), b = T.at(i + 1);
    if (Math.floor(i / T.cols) === Math.floor((i + 1) / T.cols)) return trimEnds([[a[0] + T.w, a[1] + T.h / 2], [b[0], b[1] + T.h / 2]]);
    var my = a[1] + T.h + T.edge + T.gy / 2;
    return trimEnds([[a[0] + T.w / 2, a[1] + T.h + T.edge], [a[0] + T.w / 2, my], [b[0] + T.w / 2, my], [b[0] + T.w / 2, b[1]]]);
  }
  function Tiles(o) {
    var S = o.steps, T = tilesAt(o), s = '', act = o.active;
    for (var i = 0; i + 1 < S.length; i++) s += flatArrow(tilePts(T, i), { dash: act != null && i >= act, id: o.idp ? o.idp + i : null });
    S.forEach(function (st, i) {
      var p = T.at(i), m = flatMat(st.mat || 'paper'), on = act === i, done = act != null && i < act, lift = on ? -3 : 0, g = '';
      g += '<rect x="' + n(p[0] + 6) + '" y="' + n(p[1] + T.h + T.edge - 6) + '" width="' + n(T.w - 12) + '" height="10" rx="5" fill="' + SHADOW + '" opacity=".28" filter="url(#ido-blur-md)"/>';
      if (on) g += PRO.lit('<rect x="' + n(p[0] - 6) + '" y="' + n(p[1] + lift - 6) + '" width="' + n(T.w + 12) + '" height="' + n(T.h + T.edge + 12) + '" rx="16"');
      g += '<rect x="' + n(p[0]) + '" y="' + n(p[1] + T.edge) + '" width="' + n(T.w) + '" height="' + n(T.h) + '" rx="11" fill="' + m[1] + '" stroke="' + PRO.tone(m[1]) + '" stroke-width="0.87"/>' +
        '<rect x="' + n(p[0]) + '" y="' + n(p[1] + lift) + '" width="' + n(T.w) + '" height="' + n(T.h) + '" rx="11" fill="' + m[0] + '" stroke="' + PRO.tone(m[0]) + '" stroke-width="' + n(.62 * (on ? 2 : 1.4)) + '"/>';
      g += badge(p[0] + 17, p[1] + lift + 17, i + 1, on ? { fill: '#89C082', ink: INK } : { fill: TXT, ink: '#FFFFFF' });
      if (done) g += '<path d="M' + P([p[0] + T.w - 22, p[1] + lift + 17]) + ' l4 4 l8 -8" fill="none" stroke="#43874E" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
      var tl = wrapText(st.title, T.w - 20, 11.5), bl = st.text ? wrapText(st.text, T.w - 20, 10) : [];
      g += textLines(tl, p[0] + T.w / 2, p[1] + lift + 42 + (tl.length - 1) * 7.5, 11.5, { lh: 15 });
      if (bl.length) g += textLines(bl, p[0] + T.w / 2, p[1] + lift + 52 + tl.length * 15 + (bl.length - 1) * 6.5 - 8, 10, { weight: 500, fill: '#4a443d', lh: 13 });
      s += o.fade && act != null && i > act ? '<g opacity=".45">' + g + '</g>' : g;
    });
    return wrapG('ido-tiles', s, o);
  }
  G.tileStep = function (o, i) { return tilePts(tilesAt(o), i); };

  // ---- Stack: levels, as slabs one above the other (iso) ----
  // o = { x, y (top slab's top-face centre), hu, hv, t, gap, layers: [{ name, mat, tone }] (top first), hot: index,
  //       explode: true (the slabs part fully: the parts of one thing; use hu = hv = 30 to 36 for 3 or 4 parts), side: 'right' | 'left' (where the name pills go) }
  // Each slab gets a pill on one side with a dashed leader. A packet can drop through the stack: G.stackY(o, i) is slab i's y.
  function Stack(o) {
    var L = o.layers, hu = o.hu || 56, hv = o.hv || 56, h = o.t || 10, gap = o.gap || (o.explode ? hu + hv + 12 : 24), s = '', lab = '';
    var right = o.side !== 'left', edgeX = right ? o.x + hu + hv : o.x - hu - hv, X0 = edgeX + (right ? 30 : -30);
    for (var i = L.length - 1; i >= 0; i--) {
      var y = o.y + i * (h + gap), ly = L[i], hot = o.hot === i, ty = y + (hu - hv) / 2 * (right ? 1 : -1) + h / 2;
      if (hot || (o.highlight && o.hot == null && i === L.length - 1)) s += ring(o.x, y + h + 3, hu + 7, hv + 7);
      s += prism(o.x, y, hu, hv, h, ly.mat || 'slab', { sdy: 7, sop: .16, sw: hot ? 2.1 : 1.4 });
      var pw = pillW(ly.name);
      lab += '<path class="ido-link" d="M' + P([edgeX + (right ? 5 : -5), ty]) + ' H' + n(X0 + (right ? -3 : 3)) + '" fill="none" stroke="' + INK + '" stroke-width="0.74" stroke-dasharray="2 3"/>' +
        D.Pill({ x: X0 + (right ? pw / 2 : -pw / 2), y: ty, text: ly.name, tone: hot ? 'violet' : (ly.tone || 'plain') });
    }
    return wrapG('ido-stack', s + lab, o);
  }
  G.stack = function (x, y, n0, hu, hv, t, gap) { hu = hu || 56; hv = hv || 56; var H = (n0 || 3) * ((t || 10) + (gap || 24)); return { x: x, y: y, a: hu + hv, t: H }; };
  G.stackY = function (o, i) { return o.y + i * ((o.t || 10) + (o.gap || (o.explode ? (o.hu || 56) + (o.hv || 56) + 12 : 24))); };

  // ---- Spot: a numbered marker on an analogy scene (the key below or beside it, in pills) ----
  // o: n (the number), hot (true: green), r (10).
  function Spot(o) { return wrapG('ido-spot', badge(o.x, o.y, o.n, { r: o.r || 10, fill: o.hot ? '#89C082' : null }), o); }

  Object.assign(D, { Sequence: Sequence, Flowchart: Flowchart, Tiles: Tiles, Stack: Stack, Spot: Spot,
    flat: { box: flatBox, diamond: flatDiamond, arrow: flatArrow, badge: badge, wrap: wrapText, text: textLines, trim: trimEnds, mats: FLAT } });

  /* ---------- Cake (added for w11d1, open weights) ---------- */
  // Cake: a two-tier cake on a plate, cream on top and a cherry: an analogy for a finished product that you can use
  // and share, but cannot bake again without its recipe (open weights without their data and code). o: frosting
  // (true: a mint swirl on the top tier, a change you add on top, such as a fine-tune), highlight, enter, dim.
  // (x, y) is the centre of the top tier's top; the plate stands on the floor at y + 31. Outline G.cake(x, y).
  function Cake(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 31, s = '', SP = { t: '#FFFDF8', l: '#EFCF9F', r: '#D9AE78' }, CR = '#FFFDF8', LN = '#A99B8C';
    if (o.highlight) s += floorRing(x, F, 36);
    s += PRO.pool(x, F, 30) + PRO.cyl(x, F, 0, 0, 22, 0, 3, { t: '#F4F7FA', l: '#E0E6EF', r: '#B9C5D8' });
    // the cream on a tier: its top, and one soft edge that runs down in drops
    var tier = function (cy, r, z, k) {
      var g = PRO.cyl(x, cy + z, 0, 0, r / 1.41421, 0, z, SP), d = '', i, N = k * 8, t, dr;
      g += PRO.stroke('M' + P([x - r + .6, cy + z * .62]) + ' A' + n(r - .6) + ',' + n(r / 2 - .3) + ' 0 0 0 ' + P([x + r - .6, cy + z * .62]), '#D98A80', 1.5, .75);
      for (i = 0; i <= N; i++) { t = Math.PI * (i / N - .5); dr = 2.6 + (1 - Math.cos(i / 8 * 2 * Math.PI)) * (1.1 + (Math.floor(i / 8) * 5 % 3) * .55); if (i < 4 || i > N - 4) dr = Math.min(dr, 3); d += ' L' + P([x + r * Math.sin(t), cy + r / 2 * Math.cos(t) + dr]); }
      g += '<path d="M' + P([x - r, cy]) + d + ' L' + P([x + r, cy]) + ' A' + r + ',' + r / 2 + ' 0 0 0 ' + P([x - r, cy]) + ' Z" fill="' + CR + '" stroke="' + LN + '" stroke-width=".9" stroke-linejoin="round"/>';
      return g + '<ellipse cx="' + n(x) + '" cy="' + n(cy + 1) + '" rx="' + n(r - 2.4) + '" ry="' + n(r / 2 - 1.4) + '" fill="#F6EFE4"/><ellipse cx="' + n(x) + '" cy="' + n(cy + .6) + '" rx="' + n(r - 2.8) + '" ry="' + n(r / 2 - 1.8) + '" fill="' + CR + '"/>';
    };
    s += tier(y + 12, 24, 16, 6);
    // small berries round the lower tier
    [-76, -48, -18, 18, 48, 76].forEach(function (d) { var t = d * Math.PI / 180, a = x + 19 * Math.sin(t), b = y + 12 + 9.5 * Math.cos(t); s += '<circle cx="' + n(a) + '" cy="' + n(b - 1) + '" r="1.9" fill="#E58F86" stroke="#B5574E" stroke-width=".6"/>'; });
    s += PRO.shade(x, y + 12, -8, 8, -8, 8, 0, .12) + tier(y, 14, 12, 4);
    if (o.frosting) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + .8) + '" rx="10.6" ry="5.2" fill="#C2E2B8" stroke="#7FA271" stroke-width=".8"/>' + PRO.stroke('M' + P([x - 7, y + 1.4]) + ' q3,-3 7,-1.6 q4,1.6 7,-.8', '#89C082', 1.3);
    s += PRO.stroke('M' + P([x + 1, y - 6]) + ' q2,-6 7,-7', '#6FA862', 1.3) + '<circle cx="' + n(x + 1) + '" cy="' + n(y - 3) + '" r="4.2" fill="#D56157" stroke="#A3453C" stroke-width=".8"/><circle cx="' + n(x - .4) + '" cy="' + n(y - 4.6) + '" r="1.2" fill="#fff" opacity=".8"/>';
    return wrapG('ido-cake', s, o);
  }
  G.cake = function (x, y) { return { x: x, y: y, a: 31, t: 31 }; };
  D.Cake = Cake;

  /* ---------- Camera (added for w11d11, long context) ---------- */
  // Camera: a security camera on a short post: an analogy for a layer that records the tokens it sees. The label on
  // the side says how much it keeps: the last hour (a window layer) or the whole day (a global layer). The lens looks
  // along U, toward the front right. o: label (short, such as '1 h'), mat (the body, default light grey), rec (true:
  // a red light on top), highlight, enter, dim. (x, y) is the top-face centre of the body; the base stands on the
  // floor at y + 40. Outline G.camera(x, y).
  function Camera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 15, hv = 8, h = 12, s = '', body = o.mat || { top: '#F1F4F8', side: '#CDD6E2' }, c = toned(body);
    if (o.highlight) s += floorRing(x, F, 26);
    s += PRO.pool(x, F - 1, 15) + PRO.cyl(x, F, 0, 0, 8.4, 0, 4, toned('slab')) + PRO.rod('M' + P([x - 2, F - 5]) + ' V' + n(y + 14), 4, '#A9B4C8') + PRO.cyl(x - 2, y + 19, 0, 0, 3.6, 0, 5, { t: '#C3CDDC', l: '#B4BFD0', r: '#8F9CB4' });
    // the body, the lens in front of it, the hood over both
    s += prism(x, y, hu, hv, h, body, { shadow: false });
    s += '<g transform="' + onRight(x, y, hu + 2.6) + '"><g transform="translate(0 ' + n(h / 2 + .4) + ')">' + PRO.disc(5, 2.6, { f: '#66758F', s: '#55637F' }, -1) + '<circle r="3.7" fill="#3F4D6B"/><circle r="2.2" fill="#7FA6CC"/><circle cx="-1.2" cy="-1.3" r="1" fill="#fff"/></g></g>';
    s += PRO.box(x, y, -hu - .6, hu + 4.6, -hv - 1.4, hv + 1.4, -.6, 2.6, { t: c.t, l: PRO.mix(c.l, c.t, .3), r: PRO.mix(c.r, c.t, .2) }, { R: 3.2, f: 0 });
    if (o.rec !== false) { var q = Q(x, y - 2.6, -hu + 5, 0); s += '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - .6) + '" r="2.3" fill="#D56157" stroke="#A3453C" stroke-width=".7"/><circle cx="' + n(q[0] - .7) + '" cy="' + n(q[1] - 1.4) + '" r=".7" fill="#fff" fill-opacity=".8"/>'; }
    if (o.label != null && o.label !== '') s += '<g transform="' + onLeft(x, y, hv) + '">' + txt(0, h / 2 + 3, o.label, 7.5, { weight: 800, max: 2 * hu - 4 }) + '</g>';
    return wrapG('ido-camera', s, o);
  }
  G.camera = function (x, y) { return { x: x, y: y, a: 20, t: 40 }; };
  D.Camera = Camera;

  /* ---------- Outlines and catalog ---------- */
  G.person = function (x, y) { return { x: x, y: y, a: 20, t: 40 }; };
  G.docs = function (x, y) { return { x: x, y: y, a: 30, t: 16 }; };
  G.shelf = function (x, y) { return { x: x, y: y, a: 34, t: 50 }; };
  G.model = function (x, y) { return { x: x, y: y, a: 38, t: 14 }; };
  G.app = function (x, y) { return { x: x, y: y, a: 40, t: 30 }; };
  G.chunker = function (x, y) { return { x: x, y: y, a: 36, t: 26 }; };
  G.embedder = function (x, y) { return { x: x, y: y, a: 38, t: 28 }; };
  // the drum as drawn (Cylinder: radius 39.6, 42 high), so links stop at its side and geo.under clears its lower rim
  G.vdb = function (x, y) { return { x: x, y: y, a: 39.6, t: 42, parts: [drum(0, 0, 0, 39.6, 42)] }; };
  G.globe = function (x, y) { return { x: x, y: y, r: 24 }; };
  // the frame is a drum of radius 14 from the top disc (4 px over y) to the bottom disc (floor at y + 38)
  G.hourglass = function (x, y) { return { x: x, y: y, a: 16, t: 40, parts: [drum(0, 0, -4, 14, 42)] }; };
  G.tool = function (x, y) { return { x: x, y: y, a: 30, t: 18 }; };
  // the post and its base plate; the arm is left out (Stage turns a closed arm off the links, an open arm points up)
  G.gate = function (x, y) { return { x: x, y: y, a: 24, t: 30, parts: [{ hu: 5, hv: 5, t: 26 }, { z: 26, hu: 12, hv: 12, t: 4 }] }; };

  var CATALOG = [
    { name: 'Person', geo: 'person', what: 'a person: a user, customer, student, librarian, engineer, support agent, teacher, doctor, worker, or an AI agent (role bot); can hold a phone, a book or a laptop', roles: Object.keys(ROLES) },
    { name: 'Docs', geo: 'docs', what: 'documents, pages, a corpus, a knowledge base input' },
    { name: 'Shelf', geo: 'shelf', what: 'a handbook, a library, stored knowledge' },
    { name: 'Model', geo: 'model', what: 'an LLM or any trained model' },
    { name: 'App', geo: 'app', what: 'your code, a backend, an API you write' },
    { name: 'Chunker', geo: 'chunker', what: 'a step that splits text into pieces' },
    { name: 'Embedder', geo: 'embedder', what: 'an embedding model: text in, numbers out' },
    { name: 'VectorDB', geo: 'vdb', what: 'a vector store; points close together mean close topics' },
    { name: 'Globe', geo: 'globe', what: 'the public web, training data' },
    { name: 'Hourglass', geo: 'hourglass', what: 'something slow: training, a batch job, a wait' },
    { name: 'Tool', geo: 'tool', what: 'a function your code runs when the model asks: a tool, a lookup, an action' },
    { name: 'Gate', geo: 'gate', what: 'a check in your code before an action: permission, input check, human sign-off, a login (state closed | open)' },
    { name: 'Brick', geo: 'brick', what: 'a toy brick: a byte or a token piece; n studs, a longer brick is a merged token (label on its side)' },
    { name: 'Odds', geo: 'odds', what: 'a bar chart of next-token odds: one bar per token, kept and picked bars (links reach its ends along V, or along U for a falling series)' },
    { name: 'Budget', geo: 'budget', what: 'a context window as a tray with a hard end wall: parts fill it, overflow lies beside its far end in red (links reach its ends along V)' },
    { name: 'MeaningMap', geo: 'meaningMap', what: 'an embedding space squashed to two dimensions: pins for texts, arrows for vectors from the centre, an angle arc for cosine similarity (links reach its sides along U or V)' },
    { name: 'PairGrid', geo: 'pairGrid', what: 'the attention pattern: an n x n tile with one cell per pair of tokens (rows look, columns are looked at); with mask, only the lower triangle fills; pat draws any mask, such as a window or sinks (links reach its sides along U or V)' },
    { name: 'Form', geo: 'form', what: 'a paper form on a clipboard: a JSON schema, a test case, a ticket, a checklist, a scorecard (rows with tick or cross marks)' },
    { name: 'Receipt', geo: 'receipt', what: 'a slip from a till: an itemized cost, a trace as an itemized statement, an answer with its sources' },
    { name: 'Ledger', geo: 'ledger', what: 'an open log book, append only: a trace log, event history, audit record, durable agent history, write-ahead log, saved threads' },
    { name: 'Bucket', geo: 'bucket', what: 'a token bucket: a rate limit or a quota (fill level, a token dripping in)' },
    { name: 'Conveyor', geo: 'conveyor', what: 'a belt with boxes: a pipeline, a queue, a batch, an ingest job, a CI run (links reach its ends along its axis)' },
    { name: 'Trays', geo: 'trays', what: 'a sorting rack with cubbies: classes or intents, IVF clusters, the routes a router picks (the cubby hit is green)' },
    { name: 'Signpost', geo: 'signpost', what: 'a router: arrow boards along the axes, the route taken in green' },
    { name: 'Funnel', geo: 'funnel', what: 'many in, few out: retrieve wide then rerank, a top-k cut, a filter, a threshold' },
    { name: 'Lens', geo: 'lens', what: 'a magnifying glass: search, a close look at traces, error analysis, a reviewer reading one case' },
    { name: 'Scales', geo: 'scales', what: 'a balance: a judge, a comparison, a pairwise eval, a trade-off (tilt and an item on each pan)' },
    { name: 'Gauge', geo: 'gauge', what: 'a dial with green, yellow and red zones: a metric against a limit, a budget cap, an error rate, a latency target' },
    { name: 'Stopwatch', geo: 'stopwatch', what: 'measured time: latency, time to first token, a timeout, a deadline (value shows the time used)' },
    { name: 'Coins', geo: 'coins', what: 'stacks of coins: a cost, a price per call, a budget; a taller stack costs more' },
    { name: 'Dice', geo: 'dice', what: 'chance: sampling above temperature 0, a run that can differ, trials for pass@k' },
    { name: 'Vault', geo: 'vault', what: 'a safe: secrets, API keys, private data, PII' },
    { name: 'Key', geo: 'key', what: 'an API key, a token, a permission, a login (on a low stand; stand false lays it flat)' },
    { name: 'Card', geo: 'card', what: 'a payment card with a masked number: PII, card data, a payment (on a low stand; stand false lays it flat)' },
    { name: 'Gpu', geo: 'gpu', what: 'a graphics card and its memory: weights and KV cache must both fit (memory bar on the long side)' },
    { name: 'Container', geo: 'container', what: 'a shipping container: a container image, a deploy, a sealed and versioned package' },
    { name: 'Socket', geo: 'socket', what: 'a power strip: one standard plug for many tools (MCP), a slot for an adapter (plugs in some sockets)' },
    { name: 'Table', geo: 'table', what: 'rows and columns: a database table, a dataset, a test set, a results grid (header, a lit row, pass or fail per row)' },
    { name: 'Podium', geo: 'podium', what: 'a ranking: a leaderboard, a benchmark, reranked results, the best of several runs' },
    { name: 'Photo', geo: 'photo', what: 'a framed picture: an image as input, a screenshot, a scanned page' },
    { name: 'Mic', geo: 'mic', what: 'a desk microphone: speech as input, a voice agent, a recorded call' },
    { name: 'Chunks', geo: 'chunks', what: 'index cards cut from one document, in a row: chunks; section colours, a mixed card is a bad cut, amber overlap, a header band (links reach its ends along V)' },
    { name: 'Cake', geo: 'cake', what: 'a two-tier cake on a plate: an analogy for a finished product that you can use but not bake again without its recipe (open weights); frosting adds a change on top, such as a fine-tune' },
    { name: 'Camera', geo: 'camera', what: 'a security camera on a post: an analogy for a layer that records; its label says what it keeps (the last hour: a window layer; the whole day: a global layer)' },
    { name: 'Sequence', geo: null, kind: 'flat', what: 'flat 2D, who says what and when: actors on top, lifelines down, numbered messages (solid request, dashed reply, a loop for a call to itself), phase bands; reveal with upto (scene grid: false)' },
    { name: 'Flowchart', geo: null, kind: 'flat', what: 'flat 2D, decisions and if-then logic: rounded start and end, boxes for steps, diamonds for questions, yes and no branches (scene grid: false)' },
    { name: 'Tiles', geo: null, kind: 'flat', what: '2.5D step journey: numbered cards with a thick edge for a short ordered process; active card lifts, done cards get a tick (scene grid: false)' },
    { name: 'Stack', geo: 'stack', kind: 'iso', what: 'layers as floating slabs, each relies on the one below (a protocol stack, a context build-up, a platform); explode: true shows the parts of one thing' },
    { name: 'Spot', geo: null, kind: 'flat', what: 'a numbered marker for an analogy scene: number the parts of the picture, then name them in pills (the key)' },
    { name: 'Say', geo: null, what: 'a chat message: anything a person or a bot says (bright, with an avatar; from person | bot, verdict right | wrong)' },
    { name: 'Device', geo: 'device', what: 'a laptop on a desk (core)' },
    { name: 'Server', geo: 'server', what: 'a rack of machines: a server, a data center, a cloud (units)' },
    { name: 'Block', geo: 'block', what: 'a box with an icon and a name on it: a service, an app, a step, any part with no picture of its own (label, icon, mat, a, t)' },
    { name: 'Slab', geo: 'slab', what: 'a flat stand under other things: a group, a layer, a platform (a, t, mat)' },
    { name: 'Cylinder', geo: 'drum', what: 'a plain database or cache (core)' }
  ];
  Object.assign(D, { Person: Person, Docs: Docs, Shelf: Shelf, Model: Model, App: App, Chunker: Chunker, Embedder: Embedder, VectorDB: VectorDB, Globe: Globe, Hourglass: Hourglass, Tool: Tool, Gate: Gate, Say: Say,
    library: CATALOG, roles: Object.keys(ROLES), prism: prism, cyl: cyl });
})();

;/* ---- JVM Workbench · the lesson stage: the lesson in steps, at the top of the page ----
   The player of the stage. It is the stage player of ai-engineer-from-zero/redo/site/app.js ("Stage and guided tour"),
   with the same parts and the same names: draw, setStep, enter, show, frame, loop, play, pause, go, replay, the pace.
   It draws with the same engine: IsoDiagram (bundle.js), the object library (library.js) and things-jvm.js.

   Changed for JVM Workbench:
   - The page is a single-page app, so the player does not read fixed ids. JWStage.mount(el, data, opts) builds the stage
     inside one element, and JWStage.drop() stops it. The step and the play state are kept here, outside the page that
     the app draws again.
   - The scene is data, not code. The model has one scene function for each lesson (redo/site/scenes/<id>.js). Here the
     key "stage" of the lesson record names the things, the links and what each beat shows, marks and moves, and
     sceneOf() below makes the same { links, ents, packets, over, anims } from it. brief/LESSON2.md gives the shape.
   - A beat is one or two sentences of the step text. A stage with audio (stage.voice: one MP3 for each step and the
     time of each sentence, made by site/stagevoice.py) has the voice button of the model. A stage with no audio has
     no voice button, and a beat lasts as long as its text takes to read.
   - The voice: the caption marks the sentence that the voice says now, not the full beat. The choice of the reader is
     kept. With the voice on, the stage does not start on its own, so sound comes only after a click or a key.
   - Two drawings: wide (700 units) and phone (340 units), as each figure of this site. A label is 12.6 units.
   - The colours and the fonts come from the Origin tokens (site/stage/stage.css) and from the Style menu (OriginStyle). */
(function () {
  'use strict';
  var D = window.IsoDiagramFilm, G = D.geo;
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  // text of the record: `code` in backticks becomes a code span
  var fmt = function (t) { return esc(t).replace(/`([^`]+)`/g, '<code>$1</code>'); };
  // Added for JVM Workbench: long code in a fact can break before a point, after a bracket and between two words of a name
  var breaks = function (h) { return h.replace(/<code>([^<]*)<\/code>/g, function (_, c) { return '<code>' + c.replace(/(\w)\.(?=\w)/g, '$1<wbr>.').replace(/\((?=\w)/g, '(<wbr>').replace(/([a-z])(?=[A-Z][a-z])/g, '$1<wbr>') + '</code>'; }); };
  var bare = function (t) { return String(t).replace(/`/g, ''); };
  var store = {
    get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } },
    set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} }
  };
  var reduced = function () { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); };

  /* ---------------- labels: the font, the size and the weight of the Style menu ---------------- */
  var mctx = null, LABEL = 12.6;
  function styleVars() {
    var cs = getComputedStyle(document.documentElement);
    return { font: cs.getPropertyValue('--font-diagram').trim() || 'Inter, system-ui, sans-serif', dfs: parseFloat(cs.getPropertyValue('--dfs')) || 1, dtw: parseFloat(cs.getPropertyValue('--dtw')) || 400 };
  }
  function setMeasure() {
    var v = styleVars();
    if (!mctx) mctx = document.createElement('canvas').getContext('2d');
    // IsoDiagram.measure gives the width of a label at 10.5 px; a name label is 200 heavier than a note (stage.css)
    D.measure = function (t) { mctx.font = Math.max(100, Math.min(900, v.dtw + 200)) + ' 10.5px ' + v.font; return mctx.measureText(t).width; };
    D.pillSize = Math.round(LABEL * v.dfs * 10) / 10;
  }

  /* ---------------- the scene of one beat, from the data ---------------- */
  var KINDS = null;
  function kinds() {
    if (KINDS) return KINDS;
    KINDS = { Block: { geo: 'box' } };
    (D.library || []).forEach(function (c) { if (c.geo && c.kind !== 'flat') KINDS[c.name] = c; });
    KINDS.Cylinder = { geo: 'vdb' };   // the catalog names a dot; the drum as drawn has the outline of VectorDB
    return KINDS;
  }
  // a place is [u, v]: cells along U (down-right) and along V (up-right) from the middle of the floor. Each [u, v] is a grid node.
  var XY = function (c) { return [14 * (c[0] + c[1]), 7 * (c[0] - c[1])]; };
  function outlines(data, phone) {
    var O = {}, K = kinds();
    Object.keys(data.things).forEach(function (id) {
      var t = data.things[id], c = phone && t.phone !== undefined ? t.phone : t.at;
      if (!c || !K[t.kind] || !D[t.kind]) return;                       // a thing can be left out of the phone drawing (phone: null)
      var p = XY(c), g = K[t.kind].geo;
      O[id] = g === 'box' ? G.box(p[0], p[1], (t.opts && t.opts.a) || 56, (t.opts && t.opts.t) == null ? 46 : t.opts.t) : G[g](p[0], p[1]);
    });
    return O;
  }
  function sceneOf(data, s, b, phone, moving, uid) {
    var step = data.steps[s], beats = step.beats, k, O = outlines(data, phone);
    if (b == null || b >= beats.length) b = beats.length - 1;
    var show = {}, born = {}, state = {}, lk = {}, hi = {}, dim = {};
    (step.show || []).forEach(function (id) { show[id] = true; });
    var merge = function (set) { Object.keys(set || {}).forEach(function (id) { state[id] = Object.assign(state[id] || {}, set[id]); }); };
    merge(step.set); Object.assign(lk, step.links || {});
    for (k = 0; k <= b; k++) {
      (beats[k].add || []).forEach(function (id) { show[id] = true; born[id] = k; });
      (beats[k].remove || []).forEach(function (id) { show[id] = false; });
      merge(beats[k].set); Object.assign(lk, beats[k].links || {});
    }
    (beats[b].mark || []).forEach(function (id) { hi[id] = true; });
    (beats[b].dim || []).forEach(function (id) { dim[id] = true; });
    var on = function (id) { return show[id] && O[id]; };
    // links: a link is drawn only when its two ends are on the floor
    var links = '', L = {};
    Object.keys(data.links || {}).forEach(function (id) {
      var l = data.links[id], o = l[2] || {};
      if (!on(l[0]) || !on(l[1]) || lk[id] === 'hide') return;
      L[id] = D.Connect(O[l[0]], O[l[1]], { id: uid + '-' + id, heads: o.heads || 'end', variant: lk[id] || o.variant || 'solid', prefer: o.prefer });
      links += L[id].svg;
    });
    // things: the far ones first, so a near thing covers a far thing
    var ids = Object.keys(data.things).filter(on).sort(function (p, q) { return O[p].y - O[q].y || O[p].x - O[q].x; });
    var ents = ids.map(function (id) {
      var t = data.things[id];
      return D[t.kind](Object.assign({ x: O[id].x, y: O[id].y }, t.opts || {}, state[id] || {}, { highlight: !!hi[id], dim: !!dim[id], enter: moving && born[id] === b }));
    }).join('');
    // names under the things; the name of a marked thing takes the accent
    var over = ids.map(function (id) {
      var t = data.things[id], nm = (state[id] && state[id].name) || t.name;
      return nm ? '<g class="jw-name' + (hi[id] ? ' is-on' : '') + (dim[id] ? ' is-dim' : '') + '">' + D.Pill({ x: O[id].x, y: t.tag === 'over' ? O[id].y - (O[id].a || O[id].r) / 2 - 20 : G.under(O[id]), text: bare(nm) }) + '</g>' : '';
    }).join('');
    // notes: a slot shows the notes of the last beat that wrote to it, as a column. A note that is new in this beat pops in.
    var slots = data.slots || {}, vb = data.view[phone ? 'phone' : 'wide'], held = {};
    for (k = 0; k <= b; k++) { var by = {}; (beats[k].notes || []).forEach(function (nt) { (by[nt[0]] = by[nt[0]] || []).push(nt); }); Object.keys(by).forEach(function (sl) { held[sl] = { k: k, list: by[sl] }; }); }
    Object.keys(held).forEach(function (name) {
      var sl = slots[name] || {}, p = (phone ? sl.phone : sl.wide) || [vb[0] + vb[2] / 2, vb[1] + 20];
      held[name].list.forEach(function (nt, i) {
        over += '<g class="jw-note jw-note--' + (nt[2] || 'plain') + (moving && held[name].k === b ? ' ido-enter' : '') + '">' + D.Pill({ x: p[0], y: p[1] + i * (D.pillSize * 1.85 + 7), text: bare(nt[1]), tone: nt[2] || 'plain' }) + '</g>';
      });
    });
    // packets: they move in the beat that names the motion
    var pk = '', anims = [];
    (beats[b].move || []).forEach(function (m, i) {
      if (!L[m[0]]) return;
      var pid = uid + '-p' + i; pk += D.Packet({ id: pid, kind: m[1] || 'req' });
      anims.push([uid + '-' + m[0], pid, { duration: 1100, delay: m[2] || 0, back: m[3] === 'back' }]);
    });
    return { links: links, ents: ents, packets: pk, over: over, anims: anims, label: data.alt || '', viewBox: vb };
  }

  /* ---------------- the player ---------------- */
  var IC = {
    play: '<path d="M8.2 4.8 19.6 12 8.2 19.2z" fill="currentColor"/>',
    pause: '<path d="M9 5.5v13M15 5.5v13" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/>',
    on: '<path d="M11 5 6 9H3v6h3l5 4z"/><path d="M15.5 8.8a4.6 4.6 0 0 1 0 6.4"/><path d="M18.4 6a8.6 8.6 0 0 1 0 12"/>',
    off: '<path d="M11 5 6 9H3v6h3l5 4z"/><path d="M21.5 9.5l-5 5M16.5 9.5l5 5"/>'
  };
  var SVG = function (inner, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2.6) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + inner + '</svg>'; };
  var PACES = [0.75, 1, 1.25, 1.5, 1.75];
  // Changed for JVM Workbench: what the app must not lose when it draws the page again: the lesson, the step, play or pause
  var keep = null, live = null, n = 0;
  var words = function (t) { return bare(t).trim().split(/\s+/).length; };
  // the sentences of a caption: the same rule as site/validate.py and site/stagevoice.py
  function sentences(t) {
    var out = [], re = /([.!?])\s+(?=[A-Z0-9"'`])/g, i = 0, m; t = String(t).replace(/\s+/g, ' ').trim();
    while ((m = re.exec(t))) { out.push(t.slice(i, m.index + 1)); i = re.lastIndex; }
    out.push(t.slice(i)); return out;
  }
  /* The voice of the guided tour: one audio element for the page. It plays the MP3 of one step. `armed` is true after
     the first click or key on a stage: no sound starts before that. One sound at a time: a video or an audio of the
     page that starts to play stops the tour. */
  var aud = null, armed = false;
  function audio() {
    if (aud) return aud;
    aud = new Audio(); aud.preload = 'auto';
    aud.preservesPitch = aud.mozPreservesPitch = aud.webkitPreservesPitch = true;
    aud.addEventListener('error', function () { if (live && live.noSound) live.noSound(); });
    document.addEventListener('play', function (e) { if (e.target !== aud && live && live.hush) live.hush(); }, true);
    return aud;
  }

  function mount(el, data, opts) {
    opts = opts || {};
    if (live) live.stop(!!keep && keep.id === opts.id);   // the same lesson drawn again: the speech goes on
    if (!keep || keep.id !== opts.id) keep = { id: opts.id, s: 0, playing: false, started: false, done: false };
    if (opts.autoplay) { keep.playing = true; keep.started = true; }   // the diagram playlist goes on to the next lesson
    var L = data, N = L.steps.length, uid = 'jw' + (++n), parts = opts.parts || [];
    // the audio of the stage: { v, steps: [{ src, dur, beats: [{ t, d, s: [[start, length] for each sentence] }] }] }
    var VO = L.voice && L.voice.steps && L.voice.steps.length === N ? L.voice : null;
    var pace = store.get('sfz-stage-pace', 1); if (PACES.indexOf(pace) < 0) pace = 1;
    el.classList.add('jw-stage', 'ido-stage');
    el.setAttribute('tabindex', '0'); el.setAttribute('role', 'region'); el.setAttribute('aria-label', 'The lesson in ' + N + ' steps');
    el.innerHTML =
      '<div class="ido-stage__top"><div class="ido-stage__title"><span class="ido-stage__no"></span><span class="ido-stage__name"></span></div>' +
      '<div class="ido-stage__ctl" role="group" aria-label="Diagram controls">' +
      '<button type="button" class="ido-ctl" data-k="back" aria-label="Previous step" title="Previous step (left arrow)">' + SVG('<path d="M15 6l-6 6 6 6"/>') + '</button>' +
      '<button type="button" class="ido-ctl ido-ctl--main" data-k="play" aria-label="Play" title="Play or pause (space)"><svg viewBox="0 0 24 24" aria-hidden="true"></svg></button>' +
      '<button type="button" class="ido-ctl" data-k="next" aria-label="Next step" title="Next step (right arrow)">' + SVG('<path d="M9 6l6 6-6 6"/>') + '</button>' +
      '<button type="button" class="ido-ctl" data-k="replay" aria-label="Replay from the start" title="Replay (R)">' + SVG('<path d="M3 12a9 9 0 1 0 3-6.7L3 8"/><path d="M3 3v5h5"/>', 2.4) + '</button>' +
      (VO ? '<button type="button" class="ido-ctl ido-ctl--voice" data-k="voice" aria-label="Guided tour voice" aria-pressed="false" title="Guided tour voice: off (V)">' + SVG('', 2.2) + '</button>' : '') +
      '<div class="ido-pace" role="group" aria-label="Pace"><button type="button" class="ido-ctl" data-k="slower" aria-label="Slower" title="Slower (-)">' + SVG('<path d="M6 12h12"/>') + '</button>' +
      '<output aria-live="polite">1×</output><button type="button" class="ido-ctl" data-k="faster" aria-label="Faster" title="Faster (+)">' + SVG('<path d="M12 6v12M6 12h12"/>') + '</button></div>' +
      '</div></div>' +
      '<div class="ido-stage__hud"></div><div class="ido-stage__canvas"></div><div class="ido-stage__cap"></div>' +
      '<div class="ido-stage__foot"><div class="ido-dots" role="group" aria-label="Steps"></div><div class="ido-stage__legend"></div></div>';
    var $ = function (q) { return el.querySelector(q); }, B = function (k) { return $('[data-k="' + k + '"]'); };
    var canvas = $('.ido-stage__canvas'), cap = $('.ido-stage__cap');
    var st = { s: Math.min(keep.s, N - 1), b: -1, k: -2, t: 0, playing: false, done: keep.done, vis: false, phone: false,
      voice: VO ? !!store.get('sfz-stage-voice', false) : false };
    var stops = [], lastChips = {}, raf = 0, last = 0, dead = false, TL = {};
    var sound = function () { return !!(VO && st.voice && armed); };

    // A step's timeline: from the voice clips when the stage has audio (the same timeline with the voice off, as in the
    // model). Changed for JVM Workbench: with no audio it comes from the text. A beat then lasts as long as its text
    // takes to read (about 150 words a minute, 3 seconds or more), and as long as its packets move.
    // `at` has the start of each sentence of a beat, when the audio gives it.
    function tl(s) {
      if (TL[s]) return TL[s];
      var V = VO && VO.steps[s], t = 0, beats = L.steps[s].beats.map(function (x, i) {
        var ss = sentences(x.say), vb = V && V.beats && V.beats[i];
        if (vb) return { t: vb.t, d: vb.d, sents: ss, at: vb.s && vb.s.length === ss.length ? vb.s.map(function (q) { return q[0]; }) : null };
        var end = 0; (x.move || []).forEach(function (m) { end = Math.max(end, (m[2] || 0) + 1100); });
        var d = Math.max(3, 1 + words(x.say) * 0.4, end / 1000 + 0.8), r = { t: t, d: d, sents: ss, at: null }; t += d; return r;
      });
      return (TL[s] = { dur: V ? V.dur : t, beats: beats });
    }
    // the sentence of beat b at the time t: its index, or -1 for the full beat (no times of the sentences)
    function sentAt(T, b, t) { var at = T.beats[b].at, k = 0; if (!at) return -1; at.forEach(function (x, i) { if (t >= x - 0.08) k = i; }); return k; }
    var NB = function (s) { return L.steps[s].beats.length; };
    function paceUI() {
      var i = PACES.indexOf(pace);
      el.style.setProperty('--pace', String(pace));
      $('.ido-pace output').textContent = pace + '×';
      B('slower').disabled = i === 0; B('faster').disabled = i === PACES.length - 1;
    }
    // One pace for the picture and the voice: the voice plays at the pace (the pitch is kept) and the clock of the tour
    // reads the voice, so the steps and the beats follow it.
    function setPace(d) {
      var i = Math.max(0, Math.min(PACES.length - 1, PACES.indexOf(pace) + d));
      if (PACES[i] === pace) return;
      pace = PACES[i]; store.set('sfz-stage-pace', pace); paceUI();
      if (aud) aud.defaultPlaybackRate = aud.playbackRate = pace;
    }
    function playAudio(s, at) {
      var a = audio(), src = VO.steps[s].src + (VO.v ? '?v=' + VO.v : '');
      if (a.getAttribute('src') !== src) a.setAttribute('src', src);
      // one sound at a time: a video or an audio of the page that plays now stops
      document.querySelectorAll('video, audio').forEach(function (m) { if (!m.paused) m.pause(); });
      a.defaultPlaybackRate = a.playbackRate = pace;
      try { a.currentTime = at || 0; } catch (e) {}
      // a new step or a pause can stop a start that is not complete (AbortError): that is not an error of the sound
      var p = a.play(); if (p && p.catch) p.catch(function (e) { if (!e || e.name !== 'AbortError') noSound(); });
    }
    // the browser did not let the sound start, or the file did not load: the tour goes on with no voice
    function noSound() { if (dead || !st.voice) return; st.voice = false; if (aud) aud.pause(); icons(); }
    function stopAnims() { stops.forEach(function (f) { f(); }); stops = []; }
    function chips(s) {
      var lv = ['good', 'good', 'warn'];
      return (L.steps[s].chips || []).map(function (c, i) { return Array.isArray(c) ? [L.labels[i], c[0], c[1] || lv[i]] : [L.labels[i], c, lv[i]]; });
    }
    // the words of a beat: the step number, the title, the three facts, the caption
    function text(s, b, moving, k) {
      $('.ido-stage__no').textContent = 'Step ' + (s + 1) + ' of ' + N;
      $('.ido-stage__name').innerHTML = fmt(L.steps[s].title);
      $('.ido-stage__hud').innerHTML = chips(s).map(function (c) {
        var changed = lastChips[c[0]] != null && lastChips[c[0]] !== c[1]; lastChips[c[0]] = c[1];
        return '<div class="ido-chip' + (changed && moving ? ' is-changed' : '') + '" data-level="' + c[2] + '"><span class="ido-chip__label">' + esc(c[0]) + '</span><span class="ido-chip__value">' + breaks(fmt(c[1])) + '</span></div>';
      }).join('');
      caption(s, b, k == null ? -2 : k);
    }
    function draw(s, b, moving) {
      st.b = b; st.k = moving ? sentAt(tl(s), b, st.t) : -2; text(s, b, moving, st.k);
      // a flat step (a UML class diagram or a sequence diagram) in place of the scene: the same as in a story video
      if (L.steps[s].flat) { stopAnims(); flatBeat(canvas, L.steps[s], b, moving && !reduced(), s, {}, st.phone); return; }
      // an "In the code" beat with "uml": the UML class diagram of the step in place of the scene, its parts marked
      var ub = L.steps[s].beats[b];
      if (ub && ub.uml && L.steps[s].uml) {
        stopAnims();
        flatBeat(canvas, { flat: L.steps[s].uml, beats: L.steps[s].beats.map(function (x) { return { hi: x.uml || [] }; }) }, b, moving && !reduced(), s + 'u' + b, {}, st.phone);
        return;
      }
      canvas.classList.remove('jwv-flat'); canvas.removeAttribute('data-flat');
      var sc = sceneOf(L, s, b, st.phone, moving && !reduced(), uid);
      stopAnims(); D.Stage(canvas, sc);
      (sc.anims || []).forEach(function (a) {
        var o = Object.assign({}, a[2] || {}), delay = (o.delay || 0) / pace; delete o.delay;
        o.duration = (o.duration || 1300) / pace; o.pause = 450 / pace; o.loop = false;
        // Changed for JVM Workbench: at rest (paused, or reduced motion) a packet is not shown; the model puts it at its end
        if (!moving || reduced()) return;
        var tm = setTimeout(function () { stops.push(D.animate(canvas, a[0], a[1], o)); }, delay);
        stops.push(function () { clearTimeout(tm); });
      });
    }
    // the caption: the sentences of the step; the rule comes with the last beat. k is the sentence of beat b that is
    // said now and gets the mark; -1 marks the full beat (no times of the sentences); -2 is the step at rest: no mark.
    function caption(s, b, k) {
      var T = tl(s), rule = L.steps[s].callout, part = L.steps[s].part;
      var said = T.beats.map(function (x, i) {
        return x.sents.map(function (t, j) {
          var c = k === -2 || i < b || (i === b && k >= 0 && j < k) ? 'is-said' : i === b && (k < 0 || j === k) ? 'is-now' : '';
          return '<span class="' + c + '">' + fmt(t) + '</span>';
        }).join(' ');
      }).join(' ');
      cap.innerHTML = '<p>' + said + '</p>' +
        (rule && b === NB(s) - 1 ? '<div class="ido-rule ido-rule--' + esc(rule[0]) + '"><b>' + esc(rule[1]) + '</b><span>' + fmt(rule[2]) + '</span></div>' : '') +
        // Changed for JVM Workbench: each step links to its part of the lesson (the app scrolls on data-act="scroll")
        (part != null ? '<button type="button" class="jw-part" data-act="scroll" data-id="s' + part + '"><b>Part ' + (part + 1) + '</b><span>' + (parts[part] || '') + '</span>' + SVG('<path d="M12 5v14M6 13l6 6 6-6"/>', 2.2) + '</button>' : '');
    }
    function setStep(s) {
      st.s = keep.s = s; st.b = -1;
      $('.ido-dots').innerHTML = L.steps.map(function (x, i) {
        return '<button type="button" class="' + (i < s ? 'is-done' : i === s ? 'is-now' : '') + '" data-s="' + i + '" aria-label="Step ' + (i + 1) + ': ' + esc(bare(x.title)) + '"' + (i === s ? ' aria-current="step"' : '') + '><i></i></button>';
      }).join('');
      B('back').disabled = s === 0; B('next').disabled = s === N - 1;
    }
    function prog(f) { var p = $('.ido-dots .is-now i'); if (p) p.style.width = Math.max(0, Math.min(100, 100 * f)) + '%'; }
    function icons() {
      B('play').firstChild.innerHTML = st.playing ? IC.pause : IC.play;
      B('play').setAttribute('aria-label', st.playing ? 'Pause' : 'Play');
      // a screen reader hears a new step when the reader asks for it, not each beat of a run
      if (st.playing) cap.removeAttribute('aria-live'); else cap.setAttribute('aria-live', 'polite');
      keep.playing = st.playing; keep.done = st.done;
      var v = B('voice');
      if (v) {
        v.firstChild.innerHTML = st.voice ? IC.on : IC.off;
        v.setAttribute('aria-pressed', String(st.voice));
        v.title = st.voice ? 'Guided tour voice: on (V)' : 'Guided tour voice: off (V)';
      }
    }
    // Start step s at its first beat, moving
    function enter(s) { setStep(s); st.t = 0; if (sound()) playAudio(s, 0); draw(s, 0, true); prog(0); }
    // Show step s still: its full picture (the last beat)
    function show(s) { if (aud) aud.pause(); setStep(s); st.t = tl(s).dur; draw(s, NB(s) - 1, false); prog(1); }
    function frame(ts) {
      raf = 0; if (!st.playing || dead) return;
      var dt = last ? Math.min(1, (ts - last) / 1000) : 0, T = tl(st.s); last = ts;   // capped, so a long stall does not skip beats
      if (sound() && aud) {
        // the clock reads the voice. While the file loads, the picture waits; after its last sound the clock runs on.
        if (!aud.paused && !aud.ended && aud.readyState > 1) st.t = aud.currentTime;
        else if (aud.ended) st.t += dt * pace;
      } else if (st.vis) st.t += dt * pace;                                            // the run holds while the stage is off screen
      var b = 0; T.beats.forEach(function (x, i) { if (st.t >= x.t - 0.08) b = i; });
      if (b !== st.b) draw(st.s, b, true);
      else { var k = sentAt(T, b, st.t); if (k !== st.k) { st.k = k; caption(st.s, b, k); } }
      prog(st.t / T.dur);
      if (st.t >= T.dur) {
        if (st.s < N - 1) enter(st.s + 1);
        else { st.playing = false; st.done = true; if (aud) aud.pause(); stopAnims(); icons(); if (opts.onEnd) opts.onEnd(); return; }
      }
      raf = requestAnimationFrame(frame);
    }
    function loop() { if (!raf) { last = 0; raf = requestAnimationFrame(frame); } }
    function play() {
      if (st.playing) return;
      st.playing = true; keep.started = true; icons();
      if (st.done || st.t >= tl(st.s).dur - 0.05) { var s0 = st.done ? 0 : st.s; st.done = false; if (s0 === 0) lastChips = {}; enter(s0); }
      else { if (sound()) playAudio(st.s, st.t); draw(st.s, Math.max(0, st.b), true); }
      loop();
    }
    function pause() { st.playing = false; if (aud) aud.pause(); if (raf) cancelAnimationFrame(raf); raf = 0; stopAnims(); icons(); }
    // The voice button. On: the step starts again at its first beat, with the voice. Off: the run goes on with no voice.
    // The choice is kept in this browser.
    function setVoice(on) {
      if (!VO) return;
      st.voice = on; store.set('sfz-stage-voice', on); icons();
      if (on) { st.done = false; keep.started = true; st.playing = true; icons(); enter(st.s); loop(); }
      else if (aud) aud.pause();
    }
    function go(s) { s = Math.max(0, Math.min(N - 1, s)); st.done = false; keep.started = true; if (st.playing) enter(s); else show(s); icons(); }
    function replay() { lastChips = {}; st.done = false; keep.started = true; if (!st.playing) { st.playing = true; icons(); } enter(0); loop(); }
    // Changed for JVM Workbench: the stage keeps the height of its tallest step, so the page under it does not move
    // when the step changes. The canvas has one height; only the title, the facts and the caption change.
    function aspect() { var vb = L.view[st.phone ? 'phone' : 'wide']; canvas.style.aspectRatio = vb[2] + ' / ' + vb[3]; }
    function fit() {
      if (dead) return;
      var chipsNow = Object.assign({}, lastChips), al = cap.getAttribute('aria-live'), h = 0;
      cap.removeAttribute('aria-live'); el.style.minHeight = '';
      for (var i = 0; i < N; i++) { text(i, NB(i) - 1, false); h = Math.max(h, el.offsetHeight); }
      lastChips = chipsNow; text(st.s, st.b < 0 ? NB(st.s) - 1 : st.b, false, st.k);
      el.style.minHeight = h + 'px';
      if (al) cap.setAttribute('aria-live', al);
    }
    function redraw() { if (!dead && st.b >= 0) { setMeasure(); aspect(); draw(st.s, st.b, false); fit(); } }

    el.addEventListener('click', function (e) {
      armed = true;
      var d = e.target.closest('[data-s]'); if (d) { go(+d.dataset.s); return; }
      var c = e.target.closest('[data-k]'); if (!c) return;
      var k = c.dataset.k;
      if (k === 'play') { if (st.playing) pause(); else play(); }
      else if (k === 'back') go(st.s - 1);
      else if (k === 'next') go(st.s + 1);
      else if (k === 'replay') replay();
      else if (k === 'voice') setVoice(!st.voice);
      else if (k === 'slower') setPace(-1);
      else if (k === 'faster') setPace(1);
    });
    // Changed for JVM Workbench: the keys work only when the stage has the focus, so the page keeps its own keys
    el.addEventListener('keydown', function (e) {
      if (e.metaKey || e.ctrlKey || e.altKey) return;
      var k = e.key;
      if (k !== 'Tab' && k !== 'Shift') armed = true;
      if (k === 'ArrowRight') { e.preventDefault(); go(st.s + 1); }
      else if (k === 'ArrowLeft') { e.preventDefault(); go(st.s - 1); }
      else if (k === 'r' || k === 'R') replay();
      else if (k === 'v' || k === 'V') setVoice(!st.voice);
      else if (k === '-' || k === '_') setPace(-1);
      else if (k === '+' || k === '=') setPace(1);
      // Space on a button presses that button; anywhere else on the stage it plays or pauses
      else if (k === ' ' && !e.target.closest('button,a,summary')) { e.preventDefault(); if (st.playing) pause(); else play(); }
    });
    $('.ido-stage__legend').innerHTML = (L.legend || []).map(function (g) {
      return '<span><svg class="ido-stage-svg jw-key" viewBox="-7 -7 14 14" aria-hidden="true">' + D.Packet({ kind: g[1], x: 0, y: 0 }) + '</svg>' + esc(g[0]) + '</span>';
    }).join('');

    // the drawing: wide, or the phone drawing when the stage is narrow. The page can zoom the column (the text size of
    // the Style menu), so the width is the width on the screen.
    function narrow() { var w = canvas.getBoundingClientRect().width; return window.innerWidth <= 560 || (w > 0 && w < 600); }
    var ro = null, io = null;
    var wide0 = 0;
    if ('ResizeObserver' in window) {
      ro = new ResizeObserver(function () {
        var p = narrow(), w = el.offsetWidth;
        if (p !== st.phone) { st.phone = p; el.classList.toggle('is-phone', p); wide0 = w; redraw(); }
        else if (w !== wide0) { wide0 = w; fit(); }
      });
      ro.observe(el);
    }
    st.phone = narrow(); el.classList.toggle('is-phone', st.phone); wide0 = el.offsetWidth;

    setMeasure(); paceUI(); aspect();
    if (keep.playing && sound() && aud && !aud.paused && aud.getAttribute('src') === VO.steps[st.s].src + (VO.v ? '?v=' + VO.v : '')) {
      // the app drew the page again while the voice speaks: go on at the place of the voice
      st.playing = true; setStep(st.s); st.t = aud.currentTime;
      var b0 = 0; tl(st.s).beats.forEach(function (x, i) { if (st.t >= x.t - 0.08) b0 = i; });
      draw(st.s, b0, true); icons(); loop();
    } else if (keep.playing) { st.playing = true; icons(); enter(st.s); loop(); } else { show(st.s); icons(); }
    fit();
    // The run starts the first time the stage comes into view, and holds while the stage is off screen.
    // With the voice on, the stage waits for the reader: sound starts only after a click or a key.
    if ('IntersectionObserver' in window) {
      io = new IntersectionObserver(function (es) {
        es.forEach(function (en) { st.vis = en.isIntersecting; if (st.vis && !keep.started && !reduced() && !dead && !st.voice) play(); });
      }, { threshold: 0.35 });
      io.observe(el);
    } else st.vis = true;

    live = {
      redraw: redraw, noSound: noSound,
      // a video or an audio of the page starts: the tour with its voice stops
      hush: function () { if (st.playing && sound()) pause(); },
      stop: function (keepSound) { dead = true; if (aud && !keepSound) aud.pause(); if (raf) cancelAnimationFrame(raf); raf = 0; stopAnims(); if (ro) ro.disconnect(); if (io) io.disconnect(); if (live === this) live = null; }
    };
    return live;
  }

  // After a style change (a font, a size, a theme) the labels are measured and drawn again.
  function hook() {
    var S = window.OriginStyle; if (!S || hook.done) return; hook.done = true;
    if (S.on) S.on(function () { if (live) live.redraw(); });
    if (S.ready && S.ready.then) S.ready.then(function () { if (live) live.redraw(); });
  }

  // A label is measured with the label font. If the browser has not loaded that font yet, load it and draw again.
  function fonts() {
    var f = document.fonts, v = styleVars(); if (!f || !f.load) return;
    var w = Math.max(100, Math.min(900, v.dtw + 200)) + ' 12px ' + v.font;
    try { if (f.check(w)) return; } catch (e) { return; }
    f.load(w).then(function () { if (live) live.redraw(); }, function () {});
  }

  /* ---------------- a flat step: a UML class diagram, a sequence diagram or a large piece of code ----------------
     It takes the place of the scene when a flat picture explains the idea better (brief/STORY.md, "Flat steps").
     data-hi="x" is marked when the beat names x in "hi" (a class, a member "class.name", a link, a message); a part
     that holds a marked part, or sits in one, is not dimmed. data-n="k" shows from the beat whose "n" is k or more.
     The picture stays in place for the beats of one step, so a change can move: the parts that become marked, or that
     come in, get "is-enter" (a class pops, a member bar sweeps in, an accent dot runs along a link, a message grows);
     a new step brings its classes in one by one ("is-intro"). */
  function flatBeat(canvas, step, b, moving, s, on, phone) {
    var f = step.flat, hi = {}, nn = null, key = s + ':' + (phone ? 'p' : 'w');
    ((step.beats[b] || {}).hi || []).forEach(function (k) { hi[k] = true; });
    for (var j = 0; j <= b; j++) if (step.beats[j] && step.beats[j].n != null) nn = step.beats[j].n;
    canvas.classList.add('jwv-flat');
    var fresh = canvas.getAttribute('data-flat') !== key;
    if (fresh) {
      canvas.setAttribute('data-flat', key);
      canvas.innerHTML = (phone && f.phone) || f.svg || (f.code ? '<div class="jwv-big"><div class="jwv-code__t">' + esc(f.code.title || 'Code') + '</div><pre>' + f.code.lines.map(function () { return '<span></span>'; }).join('') + '</pre></div>' : '');
      var sv = canvas.querySelector('svg.jwf');
      if (sv && moving) sv.classList.add('is-intro');
    }
    if (f.code && !f.svg) {
      var spans = canvas.querySelectorAll('.jwv-big pre span'), any0 = Object.keys(on || {}).length;
      f.code.lines.forEach(function (l, i) { if (!spans[i]) return; spans[i].textContent = l || ' '; spans[i].className = on[i] ? 'is-on' : any0 ? 'is-off' : ''; });
      return;
    }
    var parts = canvas.querySelectorAll('[data-hi]'), any = Object.keys(hi).length;
    Array.prototype.forEach.call(parts, function (e) { e.classList.remove('is-enter'); });
    void canvas.offsetWidth;   // so an animation that ran before can run again
    Array.prototype.forEach.call(parts, function (e) {
      var k = e.getAttribute('data-hi'), was = e.classList.contains('is-hi'), is = !!hi[k];
      e.classList.toggle('is-hi', is);
      if (is && moving && !was) e.classList.add('is-enter');
    });
    // a second pass: a part near a marked part (it holds one, or sits in one) is not dimmed
    Array.prototype.forEach.call(parts, function (e) {
      var is = e.classList.contains('is-hi');
      var near = e.querySelector('.is-hi') || (e.parentNode && e.parentNode.closest && e.parentNode.closest('.is-hi'));
      var inDim = e.parentNode && e.parentNode.closest && e.parentNode.closest('.is-dim');   // dimmed once, not twice
      e.classList.toggle('is-dim', !!any && !is && !near && !inDim);
    });
    Array.prototype.forEach.call(canvas.querySelectorAll('[data-n]'), function (e) {
      var later = nn != null && +e.getAttribute('data-n') > nn, was = e.classList.contains('is-later');
      e.classList.toggle('is-later', later);
      if (!later && was && moving) e.classList.add('is-enter');
    });
  }
  /* ---------------- the story video: the same engine, one beat for each spoken sentence ----------------
     A video deck (videos/story/<slug>.html, made by site/storydeck.py) calls JWStage.video(el, data) and then
     beat(s, b, moving) on each cue of the renderer. The renderer runs a virtual clock, so the moves of the packets are
     the same in each render. The caption is a track of the video, so the frame has no caption box. */
  function video(el, data) {
    var uid = 'jwv' + (++n), stops = [], last = {};
    el.classList.add('jw-stage', 'ido-stage', 'jw-video');
    el.innerHTML = '<div class="jwv-top"><span class="jwv-no"></span><span class="jwv-name"></span></div>' +
      '<div class="jwv-side"><div class="ido-stage__hud"></div><div class="jwv-code" hidden></div></div><div class="ido-stage__canvas"></div>';
    var $ = function (q) { return el.querySelector(q); }, canvas = $('.ido-stage__canvas');
    var vb = data.view.wide; canvas.style.aspectRatio = vb[2] + ' / ' + vb[3];
    setMeasure();
    function beat(s, b, moving) {
      var step = data.steps[s], lv = ['good', 'good', 'warn'];
      $('.jwv-no').textContent = (data.chapter || 'Step') + ' ' + (s + 1) + ' of ' + data.steps.length;
      $('.jwv-name').innerHTML = fmt(step.title);
      $('.ido-stage__hud').innerHTML = (step.chips || []).map(function (c, i) {
        var v = Array.isArray(c) ? c[0] : c, level = Array.isArray(c) ? c[1] || lv[i] : lv[i];
        var changed = last[i] != null && last[i] !== v; last[i] = v;
        return '<div class="ido-chip' + (changed && moving ? ' is-changed' : '') + '" data-level="' + level + '"><span class="ido-chip__label">' + esc(data.labels[i]) + '</span><span class="ido-chip__value">' + breaks(fmt(v)) + '</span></div>';
      }).join('');
      // the real thing: a short piece of the lesson's code or output, with the lines that this beat talks about marked
      var code = step.code, box = $('.jwv-code'), on = {};
      ((step.beats[b] || {}).line || []).forEach(function (i) { on[i] = true; });
      box.hidden = !code;
      box.innerHTML = code ? '<div class="jwv-code__t">' + esc(code.title || 'Code') + '</div><pre>' + code.lines.map(function (l, i) {
        return '<span class="' + (on[i] ? 'is-on' : Object.keys(on).length ? 'is-off' : '') + '">' + esc(l || ' ') + '</span>';
      }).join('') + '</pre>' : '';
      stops.forEach(function (f) { f(); }); stops = [];
      // a flat step: a UML class diagram, a sequence diagram or a large piece of code in place of the scene, when a flat
      // picture explains the idea better. data-hi="x" is marked when the beat names x in "hi"; data-n="k" shows from the
      // beat whose "n" is k or more (the last "n" of the step so far; none: all)
      if (step.flat) { flatBeat(canvas, step, b, moving, s, on, false); return; }
      canvas.classList.remove('jwv-flat'); canvas.removeAttribute('data-flat');
      var sc = sceneOf(data, s, b, false, !!moving, uid);
      D.Stage(canvas, sc);
      if (moving) (sc.anims || []).forEach(function (a) {
        var o = Object.assign({}, a[2] || {}), delay = o.delay || 0; delete o.delay;
        o.duration = o.duration || 1300; o.pause = 450; o.loop = false;
        var tm = setTimeout(function () { stops.push(D.animate(canvas, a[0], a[1], o)); }, delay);
        stops.push(function () { clearTimeout(tm); });
      });
    }
    return { beat: beat };
  }

  window.JWStageFilm = {
    video: function (el, data) { fonts(); return video(el, data); },
    mount: function (el, data, opts) { hook(); var m = mount(el, data, opts); fonts(); return m; },
    // the page shows no stage now: stop the run and forget the step, so the next visit starts at step 1
    drop: function () { if (live) live.stop(); if (aud) aud.pause(); keep = null; },
    scene: sceneOf, kinds: kinds
  };
})();

;/* player.js: the video player of a learning site, with controls in the picture, on a Mac and on a phone.
   Taken from the site "AI Engineer from zero" (redo/site/app.js, Skin). Style: player.css beside it.

   Page:   <div class="frame"><video controls preload="metadata" playsinline></video></div>   (the controls stay for a page with no script)
   Script: var pl = VideoPlayer.playlist(frame, items, { site: 'My course', start: 0, onChange: function (i, item) {}, onEnd: function (item) {} });
           items: [{ src, poster, vtt, name }]; pl.open(i, play); one item makes a player with no next and previous buttons.
   The background score (owner, 2026-12-25): give an item the address of the film with the voice alone, { voice: 'x.voice.mp4' } (audio/quiet.py makes
   it), and give the option scores: a list [{ id: 'film', name: 'Cinematic', src: '/scores/cinematic.mp3' }, ...] or the address of a .json with it.
   { group: 'Warm piano', label: 'Composed' } puts a score into the row of its group, so a list of 20 scores stays short.
   Give each item mix: the id of the score that is mixed into the film ("score" in SLUG.json, for example 'marimba-ai2'; without it 'film'). A TV plays only the film, so mix the default score into it.
   Then a note button switches the score off, makes it louder or quieter, and plays another one beside the film. Give one item default: true, and it plays until the viewer chooses another
   one (the choice of the owner: Soft marimba, AI 2). The first of the list is the score that
   is mixed into the film: with it, at the middle of the slider, the film itself plays, so a TV and each phone get it with no extra work.
   One <video> plays every item, so full screen stays when the next video starts.
   A button plays the video on a TV: AirPlay in Safari, Cast (Remote Playback) in Chrome and Edge. It shows only when the browser finds a TV
   or cannot look for one by itself, and the controls of the page then steer the TV.

   This is the player 3.5.0 of the plugin concept-video. Each change for this site has the mark "This site:"
   - pl.part(c): c = { from, to } in seconds. The player then shows and plays only this chapter, as if it were the full video, and stops at its
     end; null gives the full video back. The site "AI Engineer from zero" has the same (K.part in its app.js).
   - pl.skin is the set of controls (K). VideoPlayer.score reads and sets the background score for the Style menu.
   - The page is one document that changes, so the controls of a page that is gone are forgotten (SK), and its sound stops (pl.stop). */
(function () {
  var O = { site: document.title }, CK_IC = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.3 5.3 4.2 7.2 7.8 3.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var store = { get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  var VRATES = [0.85, 0.9, 1, 1.1, 1.2, 1.5], vopt = { caps: store.get('vp-caps', 'on'), score: store.get('vp-score', ''), level: +store.get('vp-level', 0.5) };
  function setCaps(on) { vopt.caps = on ? 'on' : 'off'; store.set('vp-caps', vopt.caps); SK.forEach(function (K) { K.sync(); }); }
  // The background score: which sound a video needs now, and the track beside it. An iPhone does not let a page set the volume of a sound, so there the level goes through Web Audio.
  var SC = { list: [], a: null, gain: null, v: null, asked: false };
  SC.load = function () {
    if (SC.asked) return; SC.asked = true;
    (typeof O.scores === 'string' ? fetch(O.scores, { cache: 'no-cache' }) : Promise.resolve({ ok: true, json: function () { return O.scores; } })).then(function (r) { return r.ok ? r.json() : null; }).then(function (l) {
      if (!l || !l.length) return; SC.list = l; if (vopt.score !== 'off' && !l.some(function (x) { return x.id === vopt.score; })) vopt.score = (l.filter(function (x) { return x['default']; })[0] || { id: 'film' }).id;   // no choice yet, or a track that is gone: the default of the list
      SK.forEach(function (K) { SC.apply(K); K.scoreUI(); });      // now a kept choice counts
    }).catch(function () { SC.asked = false; });
  };
  SC.track = function () { return SC.list.filter(function (x) { return x.id === vopt.score; })[0] || SC.list[0]; };
  // the score that is in the sound of the film itself, and its entry in the list
  SC.mix = function (it) { var id = it && it.mix || 'film'; return SC.list.filter(function (x) { return x.id === id; })[0] || SC.list[0]; };
  // which sound a video needs now: the film as it is, or the voice alone with a track (or with none). K.cast: it plays on a TV; K.soon: the viewer chooses a TV now
  SC.quiet = function (K, it) { return !!SC.list.length && !!(it && it.voice) && (vopt.score === 'off' || !(K && (K.cast || K.soon)) && (vopt.score !== SC.mix(it).id || Math.abs(vopt.level - 0.5) > 0.02)); };
  SC.make = function () {
    if (SC.a) return SC.a; var a = SC.a = new Audio(); a.setAttribute('x-webkit-airplay', 'deny'); try { a.disableRemotePlayback = true; } catch (e) {} a.loop = true; a.preload = 'auto'; a.volume = 0.3;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (Math.abs(a.volume - 0.3) > 0.05 && AC) { try { SC.ctx = new AC(); SC.gain = SC.ctx.createGain(); SC.ctx.createMediaElementSource(a).connect(SC.gain); SC.gain.connect(SC.ctx.destination); if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) { SC.ctx = SC.gain = null; } }
    a.addEventListener('loadedmetadata', function () { SC.place(); });
    // a track with a loop: it jumps back by exactly its length, and has some more music at both ends, so nobody hears the join. Another track starts again at its end
    a.addEventListener('timeupdate', function () { var x = SC.item(); if (x.loop && a.currentTime >= (x.from || 0) + x.loop) a.currentTime -= x.loop; }); return a;
  };
  SC.item = function () { var s = SC.a && SC.a.getAttribute('src'); return SC.list.filter(function (x) { return x.src === s; })[0] || {}; };
  SC.place = function () { var a = SC.a, v = SC.v, x = SC.item(); if (a && v && a.duration > 1) { var t = x.loop ? (x.from || 0) + v.currentTime % x.loop : v.currentTime % a.duration; if (Math.abs(a.currentTime - t) > 1) a.currentTime = t; } };
  SC.vol = function () {
    var v = SC.v, d = v && v.duration || 0, t = v ? v.currentTime : 0, f = Math.max(0, Math.min(1, t / 1.2 + 0.1, d ? (d - t) / 2.5 : 1));   // it comes in and goes out with the film
    var g = v && !v.muted ? Math.pow(vopt.level, 1.66) * f * (SC.gain ? 1 : v.volume) : 0; if (SC.gain) SC.gain.gain.value = g; else SC.a.volume = Math.max(0, Math.min(1, g));
  };
  SC.stop = function (v) { if (SC.a && (!v || SC.v === v)) SC.a.pause(); };
  // after each change of a video (play, pause, a jump, the end, the loudness): the track does the same
  SC.sync = function (v, jump) {
    var on = v._sc && !v.paused && !v.ended && !v.seeking && (v.readyState > 2 || jump === 'press'); if (!on) return SC.stop(v);
    var a = SC.make(); SC.v = v; if (a.getAttribute('src') !== v._sc) { a.setAttribute('src', v._sc); a.load(); }
    if (jump) SC.place(); SC.vol(); if (SC.ctx && SC.ctx.state !== 'running') SC.ctx.resume();
    if (a.paused) { var p = a.play(); if (p && p.catch) p.catch(function () {}); }
  };
  SC.pick = function (K) { var v = K.v, x = SC.quiet(K, v._cv) && vopt.score !== 'off' ? SC.track() : null; v._sc = x ? x.src : ''; SC.sync(v, true); };
  // the reader changed the score: the same film goes on at the same place with its other sound. keep: do not go back to the mixed film for a small step of the slider
  SC.apply = function (K, keep) {
    var v = K.v, it = v._cv; if (!it) return; var q = SC.quiet(K, it), src = q || keep && v._quiet ? it.voice : it.src;
    if (q || !(keep && v._quiet)) SC.pick(K); else { v._sc = SC.track().src; SC.sync(v, true); }
    if (v.getAttribute('src') === src) return;
    var t = v.currentTime, on = !v.paused && !v.ended, c;
    if (!v.readyState && !t) { v._quiet = q; v.setAttribute('src', src); return; }
    try { c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(v, 0, 0, 1280, 720); if (t > 0.1) v.setAttribute('poster', c.toDataURL('image/jpeg', 0.85)); } catch (e) {}   // the picture stays while the sound changes
    v._quiet = q; v._swap = true; v.setAttribute('src', src);
    v.addEventListener('loadedmetadata', function f() { v.removeEventListener('loadedmetadata', f); v._swap = false; if (t) v.currentTime = t; v.playbackRate = v.defaultPlaybackRate; });
    if (on) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  };
  function setScore(id, level, keep) {
    if (id === 'off' && vopt.score !== 'off') vopt.last = vopt.score;   // on a TV, "on" brings this choice back for the time after the TV
    if (id) vopt.score = id; if (level != null) vopt.level = Math.abs(level - 0.5) < 0.03 ? 0.5 : level;
    store.set('vp-score', vopt.score); store.set('vp-level', vopt.level); SK.forEach(function (K) { SC.apply(K, keep); K.scoreUI(); }); tellScore();
  }
  var FS_OK = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled) && !!(document.body.requestFullscreen || document.body.webkitRequestFullscreen), fsFail = null;
  function fsEl() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
  function fsErr() { var f = fsFail; fsFail = null; if (f) f(); }
  function fsAsk(el, onFail) {
    fsFail = onFail; setTimeout(function () { if (fsFail === onFail && !fsEl()) fsErr(); }, 900);   // a browser that says nothing has refused too
    try { var p = (el.requestFullscreen || el.webkitRequestFullscreen).call(el, { navigationUI: 'hide' }); if (p && p.catch) p.catch(fsErr); } catch (e) { fsErr(); }
  }
  function fsLeave() { var f = document.exitFullscreen || document.webkitExitFullscreen; if (f && fsEl()) { var p = f.call(document); if (p && p.catch) p.catch(function () {}); } }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) { document.addEventListener(ev, function () {
    if (fsEl()) fsFail = null;
    SK.forEach(function (K) { K.sync(); if (K.isFull()) K.show(); });
  }); });
  ['fullscreenerror', 'webkitfullscreenerror'].forEach(function (ev) { document.addEventListener(ev, fsErr); });

  /* ---------------- The controls of every video, on a Mac and on a phone ----------------
     One set of controls for a lesson card, the playlist player and a concept video (owner, 2026-12-23: "as elegant as a youtube
     video including the controls"). They lie in the frame around the <video>, not in the browser's own player. So they look the
     same in every browser, and the frame takes them with it to full screen, also when the next video starts.
     - Mouse: a move shows them, a click on the picture plays or pauses, a double click is full screen.
     - Touch: a tap shows or hides them, a double tap on a side goes 10 s back or forward.
     - They hide 2.5 s (mouse) or 3 s (touch) after the last move while the video plays, and stay while it is paused.
     - In full screen the name of the video shows with them, at the top left.
     Skin(frame, o): o.go(-1|1) and o.can(-1|1) play the video before or after it; o.rate {now(), set(r)}; o.full() asks for full
     screen in another way than on the frame; o.ui(on) follows the controls; o.hold() keeps them.
     - Full screen follows the way the phone is held, and only the video shows.
     - A button plays the video on a TV (owner, 2026-12-24): AirPlay in Safari, Cast in Chrome and Edge (Remote Playback, no script
       from Google). It shows only when the browser finds a TV. The page looks for one from the first use of the player until the
       video leaves the screen, because the search needs battery. On the TV the video goes on, and these controls steer it.
     An iPhone gives full screen to a <video> only, with the controls of Apple. So there the frame grows over the whole window and
     keeps these controls and the name (.fv-on, fvOpen), also where a browser refuses full screen. */
  var SK = [], skLast = null, fv = null, IPHONE = /iPhone|iPod/.test(navigator.userAgent), APP = navigator.standalone === true || !!window.matchMedia && matchMedia('(display-mode: standalone)').matches, upright = window.matchMedia ? matchMedia('(orientation: portrait)') : { matches: false };
  var IC = (function () {
    var s = function (d, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; };
    var f = function (d) { return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' + d + '</svg>'; };
    var next = '<path d="M5.500 6.100v11.800a.8.8 0 0 0 1.260.650l8.300-5.900a.8.8 0 0 0 0-1.300l-8.300-5.900a.8.8 0 0 0-1.260.650z"/><rect x="16.300" y="5.200" width="2.400" height="13.600" rx="1"/>';
    var horn = '<path d="M3.500 9.700v4.600a.9.9 0 0 0 .9.9h3l4.200 3.500a.7.7 0 0 0 1.150-.540V5.840a.7.7 0 0 0-1.150-.540L7.400 8.800h-3a.9.9 0 0 0-.9.9z" fill="currentColor" stroke="none"/>';
    return { note: s('<path d="M9 17.700V6.300l10-2v11.200"/><circle cx="6.500" cy="17.700" r="2.500"/><circle cx="16.500" cy="15.500" r="2.500"/>'), noteoff: s('<path d="M9 17.700V9.500M9 6.300l10-2v11.200M4 4l16 16"/><circle cx="6.500" cy="17.700" r="2.500"/>'),
      play: f('<path d="M7.500 5.300v13.400a.9.9 0 0 0 1.370.770l10.900-6.700a.9.9 0 0 0 0-1.540L8.870 4.530A.9.9 0 0 0 7.500 5.300z"/>'), pause: f('<rect x="6.200" y="5" width="4.200" height="14" rx="1.300"/><rect x="13.600" y="5" width="4.200" height="14" rx="1.300"/>'),
      again: s('<path d="M5 4.500V9.500h5"/><path d="M5.600 9.500a7.500 7.500 0 1 1-1.100 4"/>', 2.2), next: f(next), prev: f('<g transform="matrix(-1 0 0 1 24 0)">' + next + '</g>'),
      loud: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400M18.200 6.700a7.500 7.500 0 0 1 0 10.600"/>'), low: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400"/>'), mute: s(horn + '<path d="m16 9.700 4.600 4.600m0-4.600L16 14.300"/>'),
      airplay: s('<path d="M7.200 16.500H5.500A1.500 1.500 0 0 1 4 15V6.500A1.500 1.500 0 0 1 5.500 5h13A1.500 1.500 0 0 1 20 6.500V15a1.500 1.500 0 0 1-1.500 1.500h-1.700"/><path d="m12 14.300 4.200 5.200H7.800z" fill="currentColor"/>'),
      cast: s('<path d="M4 8.700V7a1.500 1.500 0 0 1 1.500-1.500h13A1.500 1.500 0 0 1 20 7v10a1.500 1.500 0 0 1-1.500 1.500H14"/><path d="M4 12a6.500 6.500 0 0 1 6.500 6.500M4 15.300a3.200 3.200 0 0 1 3.200 3.200"/>'),
      full: s('<path d="M4.500 9V4.500H9M15 4.500h4.500V9M19.500 15v4.500H15M9 19.500H4.500V15"/>', 2.2), small: s('<path d="M9 4.500V9H4.500M19.500 9H15V4.500M15 19.500V15h4.500M4.500 15H9v4.500"/>', 2.2),
      back: s('<path d="M4 5v5h5"/><path d="M4.600 10a8 8 0 1 1-.6 4"/>') + '<i>10</i>', fwd: s('<path d="M20 5v5h-5"/><path d="M19.400 10a8 8 0 1 0 .6 4"/>') + '<i>10</i>' };
  })();
  var clock = function (t) { t = Math.floor(t + 0.05); return Math.floor(t / 60) + ':' + ('0' + t % 60).slice(-2); };
  function Skin(f, o) {
    var v = f.querySelector('video'), K = f._skin = { f: f, v: v }, L = document.createElement('div'), T = 0, drag = null, raf = 0, tapAt = 0, tapSide = 0;
    var touch = !!window.matchMedia && matchMedia('(hover: none)').matches, cap = f.querySelector('.vid__cap'), own = !cap;
    var btn = function (k, name, inner, cls, key) { return '<button type="button" class="yp__b' + (cls ? ' ' + cls : '') + '" data-y="' + k + '" aria-label="' + name + '"' + (key ? ' title="' + name + ' (' + key + ')"' : '') + '>' + inner + '</button>'; };
    var prev = o.go ? btn('prev', 'Previous video', IC.prev) : '', next = o.go ? btn('next', 'Next video', IC.next) : '';
    L.className = 'yp__ui';
    var air = !!v.webkitShowPlaybackTargetPicker, castN = air ? 'AirPlay' : 'Cast';
    L.innerHTML = '<div class="yp__top"><b></b><i></i></div><span class="yp__tv" role="status"></span><span class="yp__wait" aria-hidden="true"></span><span class="yp__flash" aria-hidden="true"></span>' + btn('play', 'Play', IC.play, 'yp__big') +
      '<div class="yp__mid">' + prev + btn('back', 'Back 10 seconds', IC.back) + btn('play', 'Play', IC.play, 'yp__mplay') + btn('fwd', 'Forward 10 seconds', IC.fwd) + next + '</div>' +
      '<div class="yp__bot"><div class="yp__bar" role="slider" tabindex="0" aria-label="Place in the video" aria-valuemin="0"><span class="yp__line"><i class="yp__buf"></i><i class="yp__hov"></i><i class="yp__cur"></i></span><i class="yp__knob"></i><span class="yp__tip" aria-hidden="true"></span></div>' +
      '<div class="yp__row">' + prev + btn('play', 'Play', IC.play, '', 'K') + next + '<span class="yp__vol">' + btn('mute', 'Mute', IC.loud, '', 'M') + '<input type="range" min="0" max="1" step="0.05" aria-label="Volume"></span><span class="yp__time"></span><span class="yp__gap"></span>' +
      '<span class="yp__sp yp__score" hidden>' + btn('score', 'Background score', IC.note, 'yp__note') + '<span class="yp__menu yp__menu--score" role="group" aria-label="Background score" hidden><span class="yp__sct">Background score</span><label class="yp__lev">' + IC.low + '<input type="range" min="0.05" max="1" step="0.05" aria-label="Loudness of the score">' + IC.loud + '</label><span class="yp__scl" role="radiogroup"></span></span></span>' +
      btn('cc', 'Captions', 'CC', 'yp__cc', 'C') + '<span class="yp__sp">' + btn('speed', 'Playback speed', '', 'yp__rate') + '<span class="yp__menu" role="menu" aria-label="Playback speed" hidden>' +
      VRATES.map(function (r) { return '<button type="button" role="menuitemradio" data-r="' + r + '">' + CK_IC + r + '\u00d7</button>'; }).join('') + '</span></span>' + btn('cast', castN + ': play on a TV', air ? IC.airplay : IC.cast, 'yp__cast') + btn('full', 'Full screen', IC.full, '', 'F') + '</div></div>';
    var q = function (c) { return L.querySelector(c); }, each = function (c, fn) { [].forEach.call(L.querySelectorAll(c), fn); };
    var bar = q('.yp__bar'), menu = q('.yp__menu:not(.yp__menu--score)'), smenu = q('.yp__menu--score'), lev = q('.yp__lev input'), vol = q('.yp__vol input'), timeEl = q('.yp__time'), name = function (b, t) { b.setAttribute('aria-label', t); if (b.title) b.title = t + b.title.replace(/^[^(]*/, ' '); };
    if (own) { cap = document.createElement('div'); cap.className = 'vid__cap'; f.appendChild(cap); }
    v.controls = false; f.classList.add('yp', 'is-new'); f.classList.toggle('is-touch', touch); f.appendChild(L);

    // AirPlay or Cast: the button, the search for a TV (K.look) and the state (K.cast)
    var castB = q('.yp__cast'), tv = q('.yp__tv'), looks = false, watchId = null, tvT = 0; castB.hidden = true; castB.title = castN + ': play on a TV';
    var found = function (on) { castB.hidden = !(on || K.cast); }, onAir = function (e) { found(e.availability === 'available'); };
    var say = function (t, ms) { clearTimeout(tvT); tv.innerHTML = t ? (air ? IC.airplay : IC.cast) + esc(t) : ''; if (ms) tvT = setTimeout(function () { say(K.cast ? 'Plays on your TV' : ''); }, ms); };
    // the menu of the score: on or off, which one, how loud
    K.scoreUI = function () {
      if (!SC.list.length) { q('.yp__score').hidden = true; return; }      // the site gave no scores, or the list is on its way
      var it = v._cv, off = vopt.score === 'off', now = off ? 'off' : SC.track().id, b = q('.yp__note'); q('.yp__score').hidden = !(it && it.voice && SC.list.length);
      b.innerHTML = off ? IC.noteoff : IC.note; b.setAttribute('aria-pressed', String(!off)); name(b, off ? 'Background score: off' : 'Background score');
      // a track with a group (Warm piano) and a label (Composed, AI 1) stands in the row of its group; the others stand alone
      var l = [{ id: 'off', name: 'Off' }].concat(K.cast ? [{ id: SC.mix(it).id, name: SC.mix(it).name }] : SC.list), seenG = {}, one = function (x) { return '<button type="button" role="radio" data-sc="' + esc(x.id) + '" aria-checked="' + (x.id === now || K.cast && !off && x.id !== 'off') + '"' + (x.group ? ' aria-label="' + esc(x.group + ', ' + x.label) + '"' : '') + '>' + CK_IC + esc(x.group ? x.label : x.name) + '</button>'; };
      var h = l.map(function (x) {
        if (!x.group) return one(x); if (seenG[x.group]) return ''; seenG[x.group] = 1;
        return '<span class="yp__scg"><b>' + esc(x.group) + '</b><span>' + l.filter(function (y) { return y.group === x.group; }).map(one).join('') + '</span></span>';
      }).join('');
      if (K.cast) h += '<span class="yp__sctv">A TV plays the film with this score. The other scores play on this device.</span>';
      if (K._sch !== h) { K._sch = h; q('.yp__scl').innerHTML = h; }   // not drawn again without a change: the list keeps its place and the focus
      q('.yp__lev').hidden = off || K.cast; lev.value = vopt.level; lev.style.setProperty('--p', vopt.level * 100 + '%'); lev.setAttribute('aria-valuetext', Math.round(vopt.level * 100) + ' percent' + (vopt.level === 0.5 ? ', as in the film' : ''));
    };
    lev.oninput = function () { vopt.level = +lev.value; lev.style.setProperty('--p', vopt.level * 100 + '%'); if (v._sc && SC.v === v) SC.vol(); K.show(); };   // the new loudness is heard at once
    lev.onchange = function () { setScore(null, +lev.value, true); };
    K.cast = false;
    K.look = function (on) {
      if (on === looks || !on && K.cast) return; looks = on;
      if (air) return v[on ? 'addEventListener' : 'removeEventListener']('webkitplaybacktargetavailabilitychanged', onAir);
      var R = v.remote; if (!R || !R.watchAvailability) return;
      if (!on) { if (watchId != null) R.cancelWatchAvailability(watchId).catch(function () {}); watchId = null; return; }
      // a browser that cannot look all the time says NotSupportedError: then the button stays, and a press looks for a TV
      R.watchAvailability(found).then(function (id) { watchId = id; if (!looks) { watchId = null; R.cancelWatchAvailability(id).catch(function () {}); } }, function (e) { found(e.name === 'NotSupportedError'); });
    };
    var casts = function (on) {
      K.soon = false; if (on === K.cast) return; K.cast = on; f.classList.toggle('is-cast', on); castB.setAttribute('aria-pressed', String(on)); if (on) castB.hidden = false;
      var t = castN + (on ? ': change the TV or stop' : ': play on a TV'); castB.setAttribute('aria-label', t); castB.title = t;
      say(on ? 'Plays on your TV' : ''); capMode(); if (own) drawCap(); SC.apply(K); K.scoreUI(); K.show();
    };
    K.toTV = function () {
      // first the film with its score inside, then the TV: a change of the film during the connection can stop it (owner, 27 December 2026)
      if (!K.cast) { K.soon = true; SC.apply(K); setTimeout(function () { if (!K.cast && K.soon) { K.soon = false; SC.apply(K); } }, 30000); }
      if (air) return v.webkitShowPlaybackTargetPicker();
      v.remote.prompt().catch(function (e) { if (e.name !== 'NotAllowedError' && e.name !== 'OperationError') say(e.name === 'NotFoundError' ? 'No TV found in your network' : 'This browser cannot play it on a TV', 4000); });   // NotAllowed: the reader closed the list
    };
    if (air) { v.setAttribute('x-webkit-airplay', 'allow'); v.addEventListener('webkitcurrentplaybacktargetiswirelesschanged', function () { casts(!!v.webkitCurrentPlaybackTargetIsWireless); }); }
    else if (v.remote && v.remote.addEventListener) {
      v.remote.addEventListener('connecting', function () { say('Looks for your TV'); });
      v.remote.addEventListener('connect', function () { casts(true); });
      v.remote.addEventListener('disconnect', function () { casts(false); say(''); });
    }

    // where a pointer is on the picture or on the line, 0 to 1
    var along = function (e, el) { var r = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); };
    // This site: K.part = { from, to } (seconds): the player shows and plays only this chapter
    var len = function () { return K.part ? K.part.to - K.part.from : isFinite(v.duration) && v.duration || 0; }, lo = function () { return K.part ? K.part.from : 0; };
    K.isFull = function () { var e = fsEl(); return !!(fv && fv.K === K) || !!(e && e.contains(f)); };
    K.time = function () {
      var d = len(), t = drag != null ? drag * d : Math.max(0, Math.min(d || 1e9, (v.currentTime || 0) - lo())), b = v.buffered, e = 0, s = clock(t) + ' / ' + clock(d);
      for (var i = 0; i < b.length; i++) if (b.start(i) <= t + lo() + 0.5 && b.end(i) - lo() > e) e = b.end(i) - lo();
      bar.style.setProperty('--at', d ? Math.min(1, t / d) : 0); bar.style.setProperty('--buf', d ? Math.min(1, e / d) : 0);
      if (timeEl.textContent !== s) { timeEl.textContent = s; bar.setAttribute('aria-valuemax', String(Math.floor(d))); bar.setAttribute('aria-valuenow', String(Math.floor(t))); bar.setAttribute('aria-valuetext', clock(t) + ' of ' + clock(d)); }
    };
    var run = function () { raf = 0; K.time(); if (!v.paused && f.classList.contains('is-ui')) raf = requestAnimationFrame(run); };   // the line moves smoothly while it shows
    K.state = function () {
      var w = v.ended ? 'Play again' : v.paused ? 'Play' : 'Pause';
      each('[data-y="play"]', function (b) { if (b.getAttribute('aria-label') !== w) { name(b, w); b.innerHTML = v.ended ? IC.again : v.paused ? IC.play : IC.pause; } });
      f.classList.toggle('is-end', v.ended);
    };
    K.show = function () { clearTimeout(T); K.look(true); f.classList.add('is-ui'); if (o.ui) o.ui(true); if (!raf) run(); T = setTimeout(K.hide, touch ? 3000 : 2500); };
    K.hide = function (now) {
      clearTimeout(T);
      if (now !== true) {
        if (v.paused || K.cast || drag != null) return;   // it stays; play and the end of the drag start the clock again
        if (!menu.hidden || !smenu.hidden || (o.hold && o.hold()) || q(':focus-visible') || (!touch && q('.yp__row:hover, .yp__bar:hover'))) { T = setTimeout(K.hide, 1000); return; }
      }
      menu.hidden = smenu.hidden = true; f.classList.remove('is-ui'); if (o.ui) o.ui(false);
    };
    var flash = function (inner, side) { var x = q('.yp__flash'); x.className = 'yp__flash'; void x.offsetWidth; x.innerHTML = inner; x.className = 'yp__flash is-on' + (side < 0 ? ' is-l' : side > 0 ? ' is-r' : ''); };
    K.toggle = function (quiet) {
      skLast = K;
      if (v.paused || v.ended) { if (v.ended || K.part && v.currentTime >= K.part.to - 0.2) v.currentTime = lo(); var p = v.play(); if (p && p.catch) p.catch(function () {}); SC.sync(v, 'press'); } else v.pause();
      if (!quiet && !f.classList.contains('is-new')) flash(v.paused ? IC.pause : IC.play);
    };
    K.skip = function (s) { v.currentTime = Math.max(lo(), Math.min(lo() + (len() || 1) - 0.25, v.currentTime + s)); flash(s < 0 ? IC.back : IC.fwd, s); K.show(); };
    K.mute = function () { v.muted = !v.muted; if (!v.muted && !v.volume) v.volume = 0.5; K.show(); };
    K.full = function () {
      if (fv && fv.K === K) return fvClose();
      if (K.isFull()) return fsLeave();
      if (v.webkitDisplayingFullscreen) return v.webkitExitFullscreen();
      if (!FS_OK) return fvOpen(K);
      if (o.full) o.full(); else fsAsk(f, function () { fvOpen(K); });
    };
    K.sync = function () {   // the state that other things change: full screen, the name, the videos beside it, the captions, the speed
      var full = K.isFull(), r = v.defaultPlaybackRate || 1;
      f.classList.toggle('is-full', full); each('[data-y="full"]', function (b) { b.innerHTML = full ? IC.small : IC.full; name(b, full ? 'Leave full screen' : 'Full screen'); });
      q('.yp__top b').textContent = v.afzName || '';
      if (o.go) { each('[data-y="prev"]', function (b) { b.disabled = !o.can(-1); }); each('[data-y="next"]', function (b) { b.disabled = !o.can(1); }); }
      q('.yp__cc').setAttribute('aria-pressed', String(vopt.caps === 'on'));
      q('.yp__rate').textContent = r + '\u00d7'; each('[data-r]', function (b) { b.setAttribute('aria-checked', String(+b.dataset.r === r)); });
      capMode(); if (own) drawCap(); K.scoreUI();
    };
    // a concept video has its captions in a track: the page draws them, as it does for a lesson video, so they can move up for the controls
    function drawCap() {
      var tr = v.querySelector('track'), t = tr && tr.track, c = vopt.caps === 'on' && t && t.activeCues && t.activeCues[0], s = c ? (c.getCueAsHTML ? c.getCueAsHTML().textContent : c.text) : '';
      if (K.said !== s) { K.said = s; cap.innerHTML = s ? '<span>' + esc(s) + '</span>' : ''; }
    }
    // hidden: the cues load and run, and the page draws them. In Apple's own full screen of a video (two fingers can open it) the page can draw nothing, so the phone shows them. With AirPlay the track shows too, for the TV; the page hides that copy (player.css) and keeps its own
    var capMode = function () { var tr = own && v.querySelector('track'); if (tr && tr.track) tr.track.mode = (v.webkitDisplayingFullscreen && !fsEl() || air && K.cast) && vopt.caps === 'on' ? 'showing' : 'hidden'; };
    K.track = function (tr) { capMode(); tr.track.addEventListener('cuechange', drawCap); };
    ['webkitbeginfullscreen', 'webkitendfullscreen'].forEach(function (ev) { v.addEventListener(ev, function () { capMode(); K.sync(); K.show(); }); });

    L.addEventListener('click', function (e) {
      var b = e.target.closest('[data-y]'), r = e.target.closest('[data-r]'), k = b && b.dataset.y; skLast = K;
      var sc = e.target.closest('[data-sc]'); if (e.target.closest('.yp__menu--score') && !sc) return K.show();
      if (sc) { setScore(K.cast && sc.dataset.sc !== 'off' ? vopt.last || sc.dataset.sc : sc.dataset.sc); return K.show(); }
      if (e.detail && b) b.blur();   // a press with a pointer leaves no focus, so Space plays and pauses again
      if (r) { menu.hidden = true; o.rate.set(+r.dataset.r); return K.show(); }
      if (k !== 'score' && !smenu.hidden) { smenu.hidden = true; if (!b) return K.show(); }
      if (k !== 'speed' && !menu.hidden) { menu.hidden = true; if (!b) return K.show(); }
      if (!b) {
        if (e.target.closest('.yp__bot')) return;
        if (!touch || f.classList.contains('is-new')) return K.toggle();
        var x = along(e, f), side = x < 0.36 ? -1 : x > 0.64 ? 1 : 0, now = Date.now(), twice = side && side === tapSide && now - tapAt < 350;
        tapAt = now; tapSide = side;
        if (twice) return K.skip(side * 10);
        return f.classList.contains('is-ui') ? K.hide(true) : K.show();
      }
      if (k === 'play') K.toggle(true);
      else if (k === 'back' || k === 'fwd') return K.skip(k === 'back' ? -10 : 10);
      else if (k === 'prev' || k === 'next') o.go(k === 'next' ? 1 : -1);
      else if (k === 'mute') K.mute();
      else if (k === 'cc') setCaps(vopt.caps !== 'on');
      else if (k === 'speed') { f.classList.toggle('is-low', f.clientHeight < 290); menu.hidden = !menu.hidden; }
      else if (k === 'score') { f.classList.toggle('is-low', f.clientHeight < 290); smenu.style.maxHeight = Math.max(100, f.clientHeight - 66) + 'px'; smenu.hidden = !smenu.hidden; }
      else if (k === 'cast') K.toTV();
      else return K.full();
      K.show();
    });
    L.addEventListener('dblclick', function (e) { if (!touch && !e.target.closest('.yp__row, .yp__bar, button')) { e.preventDefault(); K.full(); } });
    f.addEventListener('pointerdown', function (e) { touch = e.pointerType !== 'mouse'; f.classList.toggle('is-touch', touch); }, true);
    f.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') K.show(); });
    f.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && !v.paused) { clearTimeout(T); T = setTimeout(K.hide, 350); } });
    f.addEventListener('focusin', function () { if (q(':focus-visible')) K.show(); });
    // the line: a tip with the time follows the pointer; the video goes there when the pointer lets go
    var tip = function (x) { bar.style.setProperty('--tip', x); q('.yp__tip').textContent = clock(x * len()); };
    bar.addEventListener('pointerdown', function (e) { if (e.button) return; e.preventDefault(); drag = along(e, bar); bar.classList.add('is-drag'); try { bar.setPointerCapture(e.pointerId); } catch (x) {} tip(drag); K.time(); K.show(); });
    bar.addEventListener('pointerenter', function (e) { tip(along(e, bar)); });
    bar.addEventListener('pointermove', function (e) { var x = along(e, bar); tip(x); if (drag != null) { drag = x; K.time(); } });
    var drop = function (go) { if (drag == null) return; var x = drag; bar.classList.remove('is-drag'); if (go && len()) v.currentTime = lo() + Math.min(x * len(), len() - 0.25); drag = null; K.time(); K.show(); };
    bar.addEventListener('pointerup', function (e) { if (drag != null) drag = along(e, bar); drop(true); }); bar.addEventListener('pointercancel', function () { drop(false); });
    vol.oninput = function () { v.muted = false; v.volume = +vol.value; store.set('afz-vol', v.volume); K.show(); };
    vol.addEventListener('pointerup', function () { vol.blur(); });   // Space and the letter keys work again after the mouse
    var volUI = function () { var x = v.muted ? 0 : v.volume, b = q('[data-y="mute"]'); vol.value = x; vol.style.setProperty('--p', x * 100 + '%'); b.innerHTML = !x ? IC.mute : x < 0.5 ? IC.low : IC.loud; name(b, x ? 'Mute' : 'Sound on'); };
    v.volume = Math.max(0, Math.min(1, +store.get('afz-vol', 1))); volUI(); v.addEventListener('volumechange', volUI);
    v.addEventListener('play', function () { skLast = K; f.classList.remove('is-new'); K.state(); K.show(); });
    v.addEventListener('pause', function () { K.state(); if (!v.ended) K.show(); });
    v.addEventListener('ended', function () { setTimeout(function () { if (v.ended) { K.state(); K.show(); } }, 120); });   // not when the next video starts at once
    v.addEventListener('emptied', function () { if (v.paused && !v._swap) f.classList.add('is-new'); if (own) drawCap(); });
    ['playing', 'seeked'].forEach(function (ev) { v.addEventListener(ev, function () { SC.sync(v, true); }); });
    ['pause', 'waiting', 'seeking', 'ended', 'emptied'].forEach(function (ev) { v.addEventListener(ev, function () { if (v._sc) SC.sync(v); }); });
    ['timeupdate', 'volumechange'].forEach(function (ev) { v.addEventListener(ev, function () { if (v._sc && SC.v === v) SC.vol(); }); });
    v.addEventListener('waiting', function () { f.classList.add('is-wait'); });
    ['playing', 'canplay', 'pause', 'emptied'].forEach(function (ev) { v.addEventListener(ev, function () { f.classList.remove('is-wait'); }); });
    ['loadedmetadata', 'durationchange', 'timeupdate', 'seeked', 'progress'].forEach(function (ev) { v.addEventListener(ev, function () { if (!raf) K.time(); if (own) drawCap(); }); });
    v.addEventListener('timeupdate', function () { if (K.part && !v.paused && v.currentTime >= K.part.to) { v.pause(); v.currentTime = K.part.to; } });   // This site: the end of the chapter
    v.addEventListener('ratechange', K.sync);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { if (!fv) K.seen = es[es.length - 1].isIntersecting; if (!fv && !K.seen) K.look(false); }, { threshold: 0.4 }).observe(f);
    SK.push(K); K.sync(); K.time(); return K;
  }
  // Full screen where a page box cannot have it: the frame over the whole window, the way the phone is held, with our controls and the name.
  // An iPhone always gets this one (owner, 2026-12-23): the full screen that Safari and Chrome give there to a <video> has the controls of Apple.
  // From the Home Screen (APP) there are no browser bars. In a tab they stay, so the page behind may scroll: a swipe makes the bar of the
  // browser small, and a black page makes it black. An ancestor with a transform or a containment would hold the frame back: they are free of it.
  function fvOpen(K, turned) {
    if (fv) return; fv = { K: K, turned: !!turned, y: window.scrollY, h: window.innerHeight, w: window.innerWidth };
    var bars = !APP && matchMedia('(pointer: coarse)').matches, n = +store.get('vp-swipe', 0) || 0, hint = bars && IPHONE && n < 3;
    for (var a = K.f.parentElement; a && a !== document.documentElement; a = a.parentElement) a.classList.add('fv-free');
    K.f.classList.add('fv-on'); document.documentElement.classList.add('fv-lock'); document.documentElement.classList.toggle('fv-bars', bars); fvEdge(true); K.sync();
    K.f.querySelector('.yp__top i').textContent = hint ? 'Swipe up for a smaller browser bar' : ''; if (hint) store.set('vp-swipe', n + 1);
    if (turned && !K.v.paused) K.hide(true); else K.show();
  }
  // the picture may use the edges of the screen, also beside the camera; the controls keep clear of them (safe-area in the style)
  function fvEdge(on) {
    var m = document.querySelector('meta[name="viewport"]'), t = document.getElementById('fvDark'); if (m) m.content = m.content.replace(/, viewport-fit=cover/, '') + (on ? ', viewport-fit=cover' : '');
    if (on && !t) { t = document.createElement('meta'); t.id = 'fvDark'; t.name = 'theme-color'; t.content = '#000000'; document.head.appendChild(t); } else if (!on && t) t.remove();
  }
  // the bar got smaller: the hint did its work
  window.addEventListener('resize', function () {
    if (!fv) return; var h = window.innerHeight, w = window.innerWidth;
    if (w === fv.w && h > fv.h + 20) { fv.K.f.querySelector('.yp__top i').textContent = ''; store.set('vp-swipe', 3); }
    if (w !== fv.w || h < fv.h) { fv.w = w; fv.h = h; }
  });
  function fvClose() {
    if (!fv) return; var f = fv.K.f, K = fv.K, y = fv.y; fv = null;
    f.classList.remove('fv-on'); document.documentElement.classList.remove('fv-lock', 'fv-bars'); fvEdge(false);
    [].forEach.call(document.querySelectorAll('.fv-free'), function (x) { x.classList.remove('fv-free'); });
    K.sync(); K.show(); window.scrollTo(0, y); var r = f.getBoundingClientRect(); if (r.top < 0 || r.bottom > window.innerHeight) f.scrollIntoView({ block: 'center' });
  }
  // A phone that turns to its side while a video plays opens the view over the window, and turning back closes it
  var onTurn = function () {
    if (upright.matches) { if (fv && fv.turned) fvClose(); return; }
    if (fv || fsEl() || SK.some(function (K) { return K.v.webkitDisplayingFullscreen; }) || Math.min(screen.width, screen.height) > 500 || !matchMedia('(pointer: coarse)').matches) return;
    SK.some(function (K) { if (!K.v.paused && !K.v.ended && K.seen !== false) { fvOpen(K, true); return true; } });
  };
  if (upright.addEventListener) upright.addEventListener('change', onTurn); else if (upright.addListener) upright.addListener(onTurn);
  // v.afzName is the name of the video that a player plays now: for the controls, the lock screen and the media controls of the phone
  function nameVideo(v, name) {
    var first = v.afzName === undefined; v.afzName = name; SK.forEach(function (K) { if (K.v === v) K.sync(); });
    if (first) v.addEventListener('play', function () { if (window.MediaMetadata && navigator.mediaSession) navigator.mediaSession.metadata = new MediaMetadata({ title: v.afzName, artist: O.site, artwork: v.poster ? [{ src: v.poster, sizes: '1280x720', type: 'image/jpeg' }] : [] }); });
  }

  // Space and K: play or pause. J, L and the arrows: 10 s. F: full screen. C: captions. M: sound. The player with the focus, else the one that plays, else the last one used.
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && fv) { e.preventDefault(); return fvClose(); }   // also with the focus on the sound slider
    if (e.metaKey || e.ctrlKey || e.altKey || (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]'))) return;
    var f = e.target.closest && e.target.closest('.yp'), K = f ? f._skin : SK.filter(function (x) { return !x.v.paused && !x.v.ended; })[0] || skLast, k = e.key.toLowerCase(); if (!K) return;
    var r = K.f.getBoundingClientRect(); if (!f && K.v.paused && (r.bottom < 60 || r.top > innerHeight - 60)) return;
    if (k === ' ' ? !e.target.closest('button, a, summary') : k === 'k') K.toggle();
    else if (k === 'j' || k === 'arrowleft') K.skip(-10); else if (k === 'l' || k === 'arrowright') K.skip(10);
    else if (k === 'f') K.full(); else if (k === 'c') { setCaps(vopt.caps !== 'on'); K.show(); } else if (k === 'm') K.mute(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);

  // This site: the Style menu shows and changes the same score as the note button. onScore: the page follows a change in the player
  var onScore = null, tellScore = function () { if (onScore) onScore(); };
  window.VideoPlayer = { setCaptions: setCaps, score: { on: function () { return vopt.score !== 'off'; }, level: function () { return vopt.level; }, follow: function (f) { onScore = f; },
    set: function (on, level) { if (level != null) setScore(null, level, true); else if (on !== (vopt.score !== 'off')) setScore(on ? vopt.last || (SC.list.filter(function (x) { return x['default']; })[0] || { id: 'default' }).id : 'off'); } },
  playlist: function (frame, items, o) {
    o = o || {}; SK = SK.filter(function (x) { return x.f.isConnected; }); if (skLast && !skLast.f.isConnected) skLast = null; if (o.site) O.site = o.site; if (o.scores) O.scores = o.scores; if (Array.isArray(O.scores)) SC.list = O.scores; else if (O.scores) SC.load();
    var v = frame.querySelector('video'), at = -1, rate = +store.get('vp-rate', 1) || 1, tr = document.createElement('track'), K;
    var setRate = function (r) { v.defaultPlaybackRate = v.playbackRate = r; }; setRate(rate);
    K = Skin(frame, Object.assign({ rate: { set: function (r) { store.set('vp-rate', r); rate = r; setRate(r); K.sync(); } } }, items.length > 1 ? { go: function (d) { open(at + d, true); }, can: function (d) { return !!items[at + d]; } } : {}));
    tr.kind = 'captions'; tr.srclang = o.lang || 'en'; tr.label = 'Captions'; v.appendChild(tr); K.track(tr);
    function open(i, play) {
      var it = items[i]; if (!it) return; at = i;
      if (it.vtt) tr.setAttribute('src', it.vtt); else tr.removeAttribute('src');
      v.setAttribute('poster', it.poster || ''); v._cv = it; v._quiet = SC.quiet(K, it); SC.pick(K); v.setAttribute('src', v._quiet ? it.voice : it.src); setRate(rate); nameVideo(v, it.name); K.scoreUI(); if (o.onChange) o.onChange(i, it);
      if (play) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    }
    v.addEventListener('play', function () { SK.forEach(function (x) { if (x !== K) x.v.pause(); }); });
    v.addEventListener('ended', function () { if (o.onEnd) o.onEnd(items[at]); if (items[at + 1]) open(at + 1, true); });
    open(o.start || 0, false); return { video: v, open: open, at: function () { return at; }, skin: K, stop: function () { v.pause(); SC.stop(v); },
      part: function (c) { K.part = c || null; frame.classList.toggle('is-part', !!c); K.time(); } };
  } };
})();

;/* The page of a lesson with a film: one film with chapters, one chapter for each part of the page. The page loads this file only for such a lesson
   (site/build.py, film_assets). One player for the page: it moves into the part whose chapter plays. The app draws a page again after some clicks,
   so the frame of the player is kept here and goes back to its place. The form comes from AI Engineer from zero (redo/site/parts.js). */
(function () {
  'use strict';
  var SP = null, calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var mss = function (t) { t = Math.round(t); return Math.floor(t / 60) + ':' + ('0' + t % 60).slice(-2); };
  function view(e) { e.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' }); }

  function make(id, F, name, site) {
    var fr = document.createElement('div'); fr.className = 'cvid__frame'; fr.innerHTML = '<video controls preload="metadata" playsinline></video>';
    var P = { id: id, F: F, fr: fr, place: 'top' };
    P.pl = window.VideoPlayer.playlist(fr, [{ src: F.src, poster: F.poster, vtt: F.vtt, name: name, voice: F.voice, mix: F.mix }], { site: site, scores: F.scores });
    P.v = P.pl.video;
    P.v.addEventListener('timeupdate', function () { mark(P); }); P.v.addEventListener('play', function () { mark(P); var a = $('#listen audio'); if (a) a.pause(); });
    P.v.addEventListener('loadedmetadata', function () {      // the borders of the chapters on the line of the player
      var l = $('.yp__line', fr); if (!l || $('.yp__tick', l)) return;
      F.chapters.slice(1).forEach(function (c) { var t = document.createElement('i'); t.className = 'yp__tick'; t.style.left = 100 * c.from / P.v.duration + '%'; l.appendChild(t); });
    });
    return P;
  }
  function mark(P) {
    var t = P.v.currentTime, C = P.F.chapters, now = 0; C.forEach(function (c, i) { if (t >= c.from - .3) now = i; });
    var top = P.place === 'top' && !P.fr.classList.contains('is-new');
    $$('.chap').forEach(function (b, i) { if (top && i === now) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  }
  // the frame goes to the place that it has now: under the list, or into a part
  function put(P) {
    var box = P.place === 'top' ? $('#park') : $('.slot[data-ch="' + P.place + '"]'); if (!box) return;
    $$('.slot.is-on').forEach(function (x) { if (x !== box) x.classList.remove('is-on'); });
    if (P.fr.parentNode !== box) { var on = !P.v.paused && !P.v.ended; box.insertBefore(P.fr, box.firstChild); if (on) { var p = P.v.play(); if (p && p.catch) p.catch(function () {}); } }
    if (P.place !== 'top') box.classList.add('is-on');
    var c = P.place === 'top' ? null : P.F.chapters[P.place]; P.pl.part(c); mark(P);
  }
  function start(P, i) {
    var go = function () { P.v.currentTime = P.F.chapters[i].from; mark(P); };
    if (P.v.readyState) go(); else P.v.addEventListener('loadedmetadata', go, { once: true });
    var p = P.v.play(); if (p && p.catch) p.catch(function () {});
    var r = P.fr.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) view(P.fr);
  }
  document.addEventListener('click', function (e) {
    var b = SP && e.target.closest && e.target.closest('[data-film]'); if (!b) return; var i = +b.dataset.i;
    if (b.dataset.film === 'top') { SP.v.pause(); SP.place = 'top'; put(SP); start(SP, i); return; }
    SP.v.pause(); SP.place = i; put(SP); start(SP, i); if (b.dataset.film === 'next') view($('#s' + SP.F.chapters[i].part));
  });

  // Listen to this lesson: the voice of the film as one sound
  function listen(F) {
    var box = $('#listen'); if (!box || !F.audio) return; var a = $('audio', box), b = $('.listen__play', box), r = $('input', box), t = $('.listen__time', box), drag = false;
    var K = 'film-listen-' + F.slug, get = function () { try { return +localStorage.getItem(K) || 0; } catch (x) { return 0; } }, set = function (v) { try { localStorage.setItem(K, v); } catch (x) {} };
    var show = function () { var d = F.secs, c = drag ? r.value / 1000 * d : a.currentTime || get(); if (!drag) r.value = Math.round(1000 * c / d); r.style.setProperty('--p', r.value / 10 + '%'); t.textContent = mss(c) + ' / ' + mss(d); };
    var ready = function () { if (!a.getAttribute('src')) { var at = get(); a.src = F.audio; if (at && at < F.secs - 5) a.addEventListener('loadedmetadata', function () { a.currentTime = at; }, { once: true }); } };
    b.onclick = function () { ready(); if (a.paused) { if (SP) SP.v.pause(); a.play(); } else a.pause(); };
    r.oninput = function () { drag = true; show(); }; r.onchange = function () { drag = false; ready(); var go = function () { a.currentTime = r.value / 1000 * F.secs; }; if (a.readyState) go(); else a.addEventListener('loadedmetadata', go, { once: true }); };
    ['timeupdate', 'play', 'pause', 'ended'].forEach(function (n) { a.addEventListener(n, function () { if (n === 'timeupdate') set(a.ended ? 0 : a.currentTime); box.classList.toggle('is-playing', !a.paused); b.setAttribute('aria-label', a.paused ? 'Listen to this lesson' : 'Pause'); show(); }); });
    $$('[data-rate]', box).forEach(function (q) { q.onclick = function () { a.defaultPlaybackRate = a.playbackRate = +q.dataset.rate; $$('[data-rate]', box).forEach(function (x) { x.setAttribute('aria-pressed', x === q); }); }; }); show();
  }

  window.FilmPage = {
    mount: function (id, F, name, site) {
      if (F.src && (!SP || SP.id !== id)) { if (SP) SP.v.pause(); SP = make(id, F, name, site); }
      if (F.src) put(SP); listen(F);
    },
    drop: function () { if (SP) SP.pl.stop(); }
  };
})();
