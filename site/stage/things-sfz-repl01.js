/* ---- Systems from Zero · things for the lesson stage (writer repl01) ----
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

  // begin Bookmark
  // Bookmark: a red paper bookmark with a notched end, pinned on a small wooden board that stands upright, with its face
  // along U, and a short hand-written text on it (a line number). In this course: a saved position in a log that a
  // reader carries, such as the log position of the last write of a user (a session token), in the picture of the café
  // notebook and its copies at the branches.
  // o: text (a short text, 2 characters or fewer: the line number, such as '2'), fresh (true: a green tick, a read at or
  //    past the mark), bad (true: a red frame, a copy below the mark), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 52. Outline G.bookmark(x, y).
  function Bookmark(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 2.5, h = 48, s = '', g = '';
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 4, 7, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                     // the board
    var L = -11, R = 11, T = 4, B = h - 3;
    g += '<path d="M' + L + ',' + T + ' H' + R + ' V' + B + ' L0,' + n(B - 8) + ' L' + L + ',' + B + ' Z" fill="#d9483b" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/>';
    g += '<rect x="' + n(L + 2.5) + '" y="' + n(T + 2.5) + '" width="' + n(R - L - 5) + '" height="' + 24 + '" rx="1.5" fill="#fff8ec"/>';
    g += '<circle cx="0" cy="' + n(T + 0.5) + '" r="2" fill="#5b6472" stroke="' + INK + '" stroke-width=".8"/>';   // the pin
    if (o.text) g += txt(0, T + 22, o.text, 22, { weight: 800, max: R - L - 7 });
    if (o.bad) g += '<path d="M' + n(L - 3) + ',' + n(T - 2) + ' H' + n(R + 3) + ' V' + n(B + 1) + ' H' + n(L - 3) + ' Z" fill="none" stroke="#c4302b" stroke-width="2"/>';
    if (o.fresh) g += '<path d="M' + n(hu - 7) + ',' + n(h - 12) + ' l2.6,2.8 l5,-5.6" fill="none" stroke="#3f9a57" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-bookmark', s, o);
  }
  G.bookmark = function (x, y) { return { x: x, y: y, a: 18, t: 52, parts: [{ hu: 15, hv: 2.5, t: 48 }, { z: 48, hu: 11, hv: 8, t: 4 }] }; };
  // end Bookmark

  var SFZ_REPL01_CATALOG = [
    { name: 'Bookmark', geo: 'bookmark', what: 'a narrow red paper bookmark with a line number, pinned on a small upright board: a saved log position that a reader carries, such as a session token for read-your-writes (text: the line number, 2 characters, fresh, bad)' }
  ];
  Object.assign(D, { Bookmark: Bookmark });
  SFZ_REPL01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
