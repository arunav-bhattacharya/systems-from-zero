/* ---- Systems from Zero · things for the lesson stage (writer store09: store-09 to store-12) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }

  // begin MapPhone
  // MapPhone: a large phone that stands upright in a small holder, with its face along U. Its screen shows a map app: a
  // start pin at the bottom, a flag at the top, road A on the left and road B on the right (no letters), and a small stadium between
  // them. In this course: the planner of a database, which picks a route (a plan) without driving it.
  // o: route ('a' | 'b': the road that the app picks, in green), jam ('a' | 'b' | 'both': red traffic on that road, a
  //    wrong guess), crowd (true: people leave the stadium onto both roads), highlight, enter, dim.
  // (x, y) is the top-face centre of the phone; floor at y + 70. Outline G.mapPhone(x, y).
  function MapPhone(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 21, hv = 3, h = 62, s = '';
    if (o.highlight) s += ring(x, y + h + 8, hu + 9, 16);
    s += prism(x, y + h + 4, hu - 3, 10, 4, 'slab', { sdy: 3, sw: 1.3 });                // the holder
    s += prism(x, y, hu, hv, h, { top: '#4a4f5a', side: '#2f333b' }, { shadow: false, sw: 1.4 });   // the body
    var W = 2 * hu, g = '<rect x="' + n(-hu + 2.6) + '" y="5" width="' + n(W - 5.2) + '" height="' + n(h - 10) + '" rx="2" fill="#eef2e6" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    var A = 'M0,' + n(h - 11) + ' C-15,' + n(h - 20) + ' -15,18 0,10', B = 'M0,' + n(h - 11) + ' C15,' + n(h - 20) + ' 15,18 0,10';
    var road = function (d, col, w) { return '<path d="' + d + '" fill="none" stroke="' + col + '" stroke-width="' + w + '" stroke-linecap="round"' + NS + '/>'; };
    g += road(A, '#c9c2b4', 4.2) + road(B, '#c9c2b4', 4.2);
    var jam = o.jam || '', rt = o.route || '';
    if (rt === 'a' || rt === 'b') g += road(rt === 'a' ? A : B, '#3f9a57', 3.2);
    if (jam === 'a' || jam === 'both') g += road(A, '#d8443b', 2.2).replace('stroke-linecap="round"', 'stroke-linecap="round" stroke-dasharray="3 2.4"');
    if (jam === 'b' || jam === 'both') g += road(B, '#d8443b', 2.2).replace('stroke-linecap="round"', 'stroke-linecap="round" stroke-dasharray="3 2.4"');
    g += '<ellipse cx="0" cy="' + n(h / 2 + 1) + '" rx="5.6" ry="7" fill="#d7dccd" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';   // the stadium
    if (o.crowd) [[-5, -3], [5, -3], [-5, 4], [5, 4]].forEach(function (p) { g += '<circle cx="' + p[0] + '" cy="' + n(h / 2 + 1 + p[1]) + '" r="1.5" fill="#d8443b"/>'; });
    g += '<path d="M0,' + n(h - 7) + ' c-3,-3 -3,-7 0,-7 c3,0 3,4 0,7 z" fill="#3b6fd8" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';   // the start pin
    g += '<path d="M-.5,11 V3 M-.5,3 l6,2 l-6,2" fill="#d8443b" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';   // the flag
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-mapphone', s, o);
  }
  G.mapPhone = function (x, y) { return { x: x, y: y, a: 24, t: 70, parts: [{ hu: 21, hv: 3, t: 62 }, { z: 66, hu: 18, hv: 10, t: 4 }] }; };
  // end MapPhone

  // begin BinderShelf
  // BinderShelf: a low wooden shelf with up to six ring binders that stand side by side, spines to the front, face along
  // U. Each spine has a colour band and a short label. In this course: a column store, one binder for each column, with
  // the strips of each receipt in the same order; a label on a spine can be the range of a zone map.
  // o: labels (a list of 6 at most, 4 characters at most each: the words on the spines), open (the index of the binder
  //    that a person reads: it stands out and its band is the accent), skip (a list of indexes: binders that a scan does
  //    not open, faint), highlight, enter, dim.
  // (x, y) is the top-face centre of the shelf board at the back; floor at y + 66. Outline G.binderShelf(x, y).
  function BinderShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, h = 58, s = '', L = (o.labels || ['id', 'shop', 'cur', 'stat', 'amt', 'time']).slice(0, 6);
    var skip = o.skip || [], COL = ['#5b7bd5', '#d9822b', '#3f9a57', '#9a5bc4', '#c9a227', '#d8443b'];
    if (o.highlight) s += ring(x, y + h + 8, hu + 8, 18);
    s += prism(x, y + h + 4, hu + 2, 10, 4, 'slab', { sdy: 3, sw: 1.3 });              // the shelf
    s += prism(x, y + 6, hu, 2, h - 6, WOOD, { shadow: false, sw: 1.3 });                // the back board
    var k = L.length, w = (2 * hu - 8) / 6, x0 = -w * k / 2, g = '';
    L.forEach(function (t, i) {
      var bx = x0 + i * w, up = o.open === i ? 9 : 0, faint = skip.indexOf(i) >= 0;
      var op = faint ? ' opacity=".3"' : '';
      g += '<g' + op + '><rect x="' + n(bx + .6) + '" y="' + n(10 - up) + '" width="' + n(w - 1.2) + '" height="' + n(h - 12) + '" rx="1.2" fill="' + (o.open === i ? '#f7f3ea' : '#fbf8f4') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      g += '<rect x="' + n(bx + .6) + '" y="' + n(13 - up) + '" width="' + n(w - 1.2) + '" height="7" fill="' + COL[i % 6] + '"/>';
      g += '<circle cx="' + n(bx + w / 2) + '" cy="' + n(h - 10 - up) + '" r="1.8" fill="none" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
      g += '<g transform="translate(' + n(bx + w / 2 + 4.2) + ' ' + n(h / 2 + 6 - up) + ') rotate(-90)">' + txt(0, 0, t, 12, { weight: 800, max: 34 }) + '</g></g>';
    });
    s += '<g transform="' + onLeft(x, y + 6, 2) + '">' + g + '</g>';
    return wrapG('ido-bindershelf', s, o);
  }
  G.binderShelf = function (x, y) { return { x: x, y: y, a: 44, t: 66, parts: [{ hu: 40, hv: 2, t: 58 }, { z: 62, hu: 42, hv: 10, t: 4 }] }; };
  // end BinderShelf

  var SFZ_STORE09_CATALOG = [
    { name: 'MapPhone', geo: 'mapPhone', what: 'a large phone in a holder with a map app: two roads, A and B, round a stadium: the planner, which picks a route without driving it (route, jam, crowd)' },
    { name: 'BinderShelf', geo: 'binderShelf', what: 'a low shelf with up to six ring binders, spines to the front: a column store, one binder for each column (labels, open, skip)' }
  ];
  Object.assign(D, { MapPhone: MapPhone, BinderShelf: BinderShelf });
  SFZ_STORE09_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
