/* ---- Systems from Zero · things for the lesson stage (writer cache07) ----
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

  // begin TillNote
  // TillNote: the place for one sticky note on a small wooden board by the till, with its face along U. The note holds a
  // name and a small version tag. In this course: one cache entry (the board is the key, the note its value), in the
  // picture of the café notebook (the record) and the sticky note (the copy).
  // o: text (the name on the note, about 8 characters), ver (a small tag in the corner, such as 'v1'),
  //    empty (true: no note, only a dashed outline of the place), initials (with empty: letters in chalk on the place,
  //    a lease), tomb (true: a blank note with only the tag, large: a tombstone), bad (true: the name is red, the copy
  //    disagrees with the record), fresh (true: a green tick), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 54. Outline G.tillNote(x, y).
  function TillNote(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 2.5, h = 50, s = '', g = '';
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 6, 8, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                     // the board
    var L = -hu + 4, R = hu - 4, T = 5, B = h - 5;
    if (o.empty) {
      g += '<rect x="' + n(L) + '" y="' + T + '" width="' + n(R - L) + '" height="' + n(B - T) + '" rx="1.5" fill="#f4e6cc" stroke="#9c7a4a" stroke-width="1.1" stroke-dasharray="3 2.4"' + NS + '/>';
      if (o.initials) g += txt(0, 33, o.initials, 18, { weight: 800, max: R - L - 6, fill: '#4a5a80' });
    } else {
      g += '<path d="M' + n(L) + ',' + T + ' H' + n(R) + ' V' + n(B - 7) + ' L' + n(R - 7) + ',' + n(B) + ' H' + n(L) + ' Z" fill="#ffe27a" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      g += '<path d="M' + n(R) + ',' + n(B - 7) + ' L' + n(R - 7) + ',' + n(B - 7) + ' L' + n(R - 7) + ',' + n(B) + ' Z" fill="#e9c24f" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
      g += '<rect x="' + n(L) + '" y="' + T + '" width="' + n(R - L) + '" height="4.5" fill="#f2cf55"/>';   // the glue band
      if (o.tomb) {
        g += txt(0, 34, o.ver || '', 18, { weight: 800, max: R - L - 8, fill: '#6f6873' });
      } else {
        if (o.ver) g += txt(0, 22, o.ver, 12.4, { weight: 800, fill: '#6f6873' });
        if (o.text) g += txt(0, o.ver ? 37 : 32, o.text, 13.4, { weight: 800, max: R - L - 4, fill: o.bad ? '#c4302b' : INK });
      }
      if (o.fresh) g += '<path d="M' + n(R - 14) + ',' + n(B - 8) + ' l2.6,2.8 l5,-5.6" fill="none" stroke="#3f9a57" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-tillnote', s, o);
  }
  G.tillNote = function (x, y) { return { x: x, y: y, a: 33, t: 54, parts: [{ hu: 30, hv: 2.5, t: 50 }, { z: 50, hu: 24, hv: 8, t: 4 }] }; };
  // end TillNote

  var SFZ_CACHE07_CATALOG = [
    { name: 'TillNote', geo: 'tillNote', what: 'the place for one sticky note on a small board by the till, with a name and a version tag: one cache entry (text, ver, empty: no note, initials: a lease on the empty place, tomb: a blank note with only the version, bad, fresh)' }
  ];
  Object.assign(D, { TillNote: TillNote });
  SFZ_CACHE07_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
