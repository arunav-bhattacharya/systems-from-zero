/* ---- Systems from Zero · things for the lesson stage (writer d) ----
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

  // begin StickyNote
  // StickyNote: a square yellow sticky note on a small wooden board that stands upright, with its face along U, and a
  // number in large hand-written digits. In this course: a cache, a copy that a person can throw away and write again
  // from the record (the notebook by the till).
  // o: total (a short text, 5 characters or fewer), bad (true: the number is red, the copy disagrees with the record),
  //    fresh (true: a green tick in the corner, the copy was written again), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 44. Outline G.stickyNote(x, y).
  function StickyNote(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 2.5, h = 40, s = '';
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 5, 8, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                     // the board
    var g = '<path d="M' + n(-hu + 3) + ',4 H' + n(hu - 3) + ' V' + n(h - 11) + ' L' + n(hu - 10) + ',' + n(h - 4) + ' H' + n(-hu + 3) + ' Z" fill="#ffe27a" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += '<path d="M' + n(hu - 3) + ',' + n(h - 11) + ' L' + n(hu - 10) + ',' + n(h - 11) + ' L' + n(hu - 10) + ',' + n(h - 4) + ' Z" fill="#e9c24f" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';   // the curled corner
    g += '<rect x="' + n(-hu + 3) + '" y="4" width="' + n(2 * hu - 6) + '" height="4.5" fill="#f2cf55"/>';   // the glue band
    g += o.total != null && o.total !== '' ? txt(0, 26.5, o.total, 17, { weight: 800, max: 2 * hu - 8, fill: o.bad ? '#c4302b' : INK })
      : '<rect x="-8" y="19" width="16" height="2.4" rx="1.2" fill="#c9a640"/>';
    if (o.fresh) g += '<path d="M' + n(-hu + 6) + ',' + n(h - 9) + ' l2.6,2.8 l5,-5.6" fill="none" stroke="#3f9a57" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-stickynote', s, o);
  }
  G.stickyNote = function (x, y) { return { x: x, y: y, a: 25, t: 44, parts: [{ hu: 22, hv: 2.5, t: 40 }, { z: 40, hu: 17, hv: 8, t: 4 }] }; };
  // end StickyNote

  var SFZ_D_CATALOG = [
    { name: 'StickyNote', geo: 'stickyNote', what: 'a yellow sticky note with a number, on a small upright board: a cache, a copy that a person can throw away and write again from the record (total, bad, fresh)' }
  ];
  Object.assign(D, { StickyNote: StickyNote });
  SFZ_D_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
