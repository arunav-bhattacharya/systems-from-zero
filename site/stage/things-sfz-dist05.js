/* ---- Systems from Zero · things for the lesson stage (dist-05 to dist-08) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }

  // begin CrashWall
  // CrashWall: the concrete block of a crash lab, with yellow and black bands on its front and a short sign on its
  // top edge. In this course (dist-08): the place where a test makes a fault happen on purpose, such as a crash, a
  // pause or a cut link. o: label (a text of 6 characters at most on the white sign), dent (true: a red crack on the
  // front, a test found a failure), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 26. Outline G.crashWall(x, y).
  var CW = { hu: 38, hv: 9, h: 26 };
  function CrashWall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = CW.hu, hv = CW.hv, h = CW.h, s = '', g = '', i, k = 8, w = 2 * hu / k;
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, { top: '#e6e3de', side: '#b9b3aa' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < k; i++) {                                                         // the bands on the front face
      g += '<rect x="' + n(-hu + i * w) + '" y="5" width="' + n(w) + '" height="' + n(h - 10) + '" fill="' + (i % 2 ? INK : '#f5c542') + '"/>';
    }
    g += '<rect x="' + n(-hu) + '" y="5" width="' + n(2 * hu) + '" height="' + n(h - 10) + '" fill="none" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    if (o.dent) g += '<path d="M-6,4 l5,7 l-4,4 l6,6 M-1,11 l7,-3" fill="none" stroke="#d64541" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.label) {                                                                    // the sign on the top
      var c = Q(x, y, 0, 0, 0);
      s += '<rect x="' + n(c[0] - 17) + '" y="' + n(c[1] - 17) + '" width="34" height="13" rx="2" fill="#fff" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      s += '<path d="M' + n(c[0]) + ',' + n(c[1] - 4) + ' v4" stroke="' + INK + '" stroke-width="1.2"/>';
      s += '<text x="' + n(c[0]) + '" y="' + n(c[1] - 7.2) + '" class="ido-t-obj" text-anchor="middle" font-size="9" font-weight="800" fill="' + INK + '">' + esc(String(o.label).slice(0, 6)) + '</text>';
    }
    return wrapG('ido-crashwall', s, o);
  }
  G.crashWall = function (x, y) { return { x: x, y: y, a: CW.hu + 10, t: CW.h, hu: CW.hu, hv: CW.hv }; };
  // end CrashWall

  var SFZ_DIST05_CATALOG = [
    { name: 'CrashWall', geo: 'crashWall', what: 'the concrete block of a crash lab with yellow and black bands: the place where a test makes a fault happen on purpose (label, dent)' }
  ];
  Object.assign(D, { CrashWall: CrashWall });
  SFZ_DIST05_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
