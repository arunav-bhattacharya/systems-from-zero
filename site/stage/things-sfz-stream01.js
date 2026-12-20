/* ---- Systems from Zero · things for the lesson stage (writer stream01) ----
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
      if (w * size > o.max) { var s2 = Math.max(size * .7, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }

  // begin CarbonPad
  // CarbonPad: a carbon-copy pad pinned on a small wooden board that stands upright, with its face along U. The white
  // top sheet holds the sale; under a blue carbon strip, the pink copy sheet holds the note for the courier, in blue
  // carbon ink. One stroke of the pen writes both. In this course: the transactional outbox, where one database
  // transaction writes the business row and the outbox row, so one never exists without the other.
  // o: sale (the text on the white sheet, 8 characters or fewer), note (the text on the pink copy, 8 characters or
  //    fewer), blank (true: both sheets are empty), torn (true: the copy is missing, only a stub: a dual write that
  //    lost its event), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 62. Outline G.carbonPad(x, y).
  function CarbonPad(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 28, hv = 2.5, h = 58, s = '', g = '';
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 16);
    s += prism(x, y + h, hu - 6, 8, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                     // the board
    var L = -23, R = 23;
    if (!o.torn) {                                                                      // the pink copy sheet, behind
      g += '<rect x="' + n(L + 2) + '" y="20" width="' + n(R - L - 2) + '" height="' + n(h - 23) + '" rx="1.4" fill="#fbe1df" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      if (!o.blank && o.note) g += txt(1, h - 7.5, o.note, 12, { weight: 800, fill: '#2f5fb3', max: R - L - 8 });
    } else {
      g += '<path d="M' + n(L + 2) + ',20 H' + n(R) + ' V30 l-5,3 l-5,-3 l-5,3 l-5,-3 l-5,3 l-5,-3 l-5,3 l-5,-3 l-2,1 Z" fill="#fbe1df" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    }
    g += '<rect x="' + n(L) + '" y="' + (h - 34) + '" width="' + n(R - L - 1) + '" height="3" fill="#2f5fb3" stroke="' + INK + '" stroke-width=".6"' + NS + '/>';   // the carbon
    g += '<rect x="' + n(L) + '" y="4" width="' + n(R - L - 1) + '" height="' + n(h - 38) + '" rx="1.4" fill="#fffdf7" stroke="' + INK + '" stroke-width="1"' + NS + '/>';   // the white sheet
    if (!o.blank && o.sale) g += txt(-0.5, 18.5, o.sale, 12, { weight: 800, max: R - L - 8 });
    g += '<circle cx="0" cy="3" r="2" fill="#5b6472" stroke="' + INK + '" stroke-width=".8"/>';   // the pin
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-carbonpad', s, o);
  }
  G.carbonPad = function (x, y) { return { x: x, y: y, a: 30, t: 62, parts: [{ hu: 28, hv: 2.5, t: 58 }, { z: 58, hu: 22, hv: 8, t: 4 }] }; };
  // end CarbonPad

  var SFZ_STREAM01_CATALOG = [
    { name: 'CarbonPad', geo: 'carbonPad', what: 'a carbon-copy pad on a small upright board: a white sheet with the sale and a pink copy with the note for the courier, written in one stroke: the transactional outbox (sale, note, blank, torn: the copy is missing)' }
  ];
  Object.assign(D, { CarbonPad: CarbonPad });
  SFZ_STREAM01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
