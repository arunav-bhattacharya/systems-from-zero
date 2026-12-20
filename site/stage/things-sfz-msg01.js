/* ---- Systems from Zero · things for the lesson stage (writer msg01) ----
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

  // begin NotebookShelf
  // NotebookShelf: a low wooden shelf, long along U, with up to four notebooks that stand on it, the oldest at the back
  // (left) and the newest at the front (right), and a hand-written number on the shelf edge under each notebook. In
  // this course: one partition as a chain of segment files, in the picture of the café notebook: a full notebook is
  // closed and goes on the shelf (a closed segment), the open one at the front still takes lines (the active segment),
  // and the number under it is its first line (the base offset).
  // o: books (a list, 4 at most; each item is a text, 4 characters or fewer, or {t, k}): t the number under the
  //      notebook; k the kind: 'closed' (default, a blue cover), 'active' (green, with a pencil: the one that takes new
  //      lines), 'gone' (a dashed outline with a red cross: deleted), 'thin' (a thin tan notebook: a compacted copy
  //      that keeps only the newest line of each key), 'sent' (a closed notebook with a blue tag: copied to a store in
  //      another town, the remote tier), 'away' (a dashed outline with a blue tag: only the remote copy is left),
  //    highlight, enter, dim.
  // (x, y) is the top-face centre line of the notebooks; the shelf top is at y + 30, the floor at y + 52.
  // Outline G.notebookShelf(x, y).
  var COVER = {
    closed: { top: '#c9d3ea', side: '#8798c4' },
    active: { top: '#d6edc6', side: '#8fc06f' },
    thin: { top: '#f1dfbf', side: '#cfa868' },
    sent: { top: '#c9d3ea', side: '#8798c4' }
  };
  function NotebookShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 62, hv = 10, sh = 22, top = 30, s = '', g = '';
    var list = (o.books || []).slice(0, 4), slots = [-45, -15, 15, 45];
    if (o.highlight) s += ring(x, y + top + sh, hu + 7, hv + 7);
    s += prism(x, y + top, hu, hv, sh, WOOD, { sdy: 3, sw: 1.4 });                     // the shelf
    for (var i = 0; i < 4; i++) {
      var it = list[i], cu = slots[i];
      if (it == null || it === '') continue;
      var t = typeof it === 'object' ? (it.t != null ? it.t : '') : it, k = typeof it === 'object' ? (it.k || 'closed') : 'closed';
      var c = Q(x, y, cu, 0), bu = k === 'thin' ? 5 : 8, bv = 8;
      if (k === 'gone' || k === 'away') {                                               // only an outline is left
        var L = Q(c[0], c[1], -bu, -bv), B = Q(c[0], c[1], -bu, bv), R = Q(c[0], c[1], bu, bv), F = Q(c[0], c[1], bu, -bv);
        var d = function (p) { return [p[0], p[1] + top]; };
        s += '<path d="' + poly([L, B, R, d(R), d(F), d(L)]) + '" fill="none" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1.1" stroke-dasharray="2.5 2"/>';
        if (k === 'gone') s += '<path d="M' + P([c[0] - 6, c[1] + 9]) + ' l12,12 M' + P([c[0] + 6, c[1] + 9]) + ' l-12,12" stroke="#d8443b" stroke-width="2.4" stroke-linecap="round"/>';
      } else {
        s += prism(c[0], c[1], bu, bv, top, COVER[k] || COVER.closed, { shadow: false, sw: 1.2 });
        var f = '<rect x="' + n(-bu + 2) + '" y="5" width="' + n(2 * bu - 4) + '" height="5" rx="1" fill="#fff" fill-opacity=".8"/>';   // the label on the cover
        s += '<g transform="' + onLeft(c[0], c[1], bv) + '">' + f + '</g>';
        if (k === 'active') s += '<path d="M' + P([c[0] + 3, c[1] - 2]) + ' l7,-14" stroke="#e8b33c" stroke-width="3.2" stroke-linecap="round"/><path d="M' + P([c[0] + 3, c[1] - 2]) + ' l1.2,-2.4" stroke="' + INK + '" stroke-width="3.2" stroke-linecap="round"/>';
      }
      if (k === 'sent' || k === 'away') {                                                // the blue tag of the remote copy
        var tg = Q(c[0], c[1], bu, -bv);
        s += '<path d="M' + P([tg[0] - 1, tg[1] + 3]) + ' h7 l3,3 l-3,3 h-7 Z" fill="#4a86c8" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>';
      }
      if (t !== '') g += txt(cu, 16.5, t, 12.5, { weight: 800, max: 27, fill: k === 'gone' ? '#c4302b' : INK });
    }
    s += '<g transform="' + onLeft(x, y + top, hv) + '">' + g + '</g>';
    return wrapG('ido-notebookshelf', s, o);
  }
  G.notebookShelf = function (x, y) { return { x: x, y: y, a: 72, t: 52, parts: [{ hu: 53, hv: 8, t: 30 }, { z: 30, hu: 62, hv: 10, t: 22 }] }; };
  // end NotebookShelf

  var SFZ_MSG01_CATALOG = [
    { name: 'NotebookShelf', geo: 'notebookShelf', what: 'a low shelf with up to four standing notebooks, the oldest at the back, and a number under each: one partition as a chain of segments, a notebook is a segment file and its number the base offset; closed, active (green with a pencil), gone (deleted), thin (compacted), sent and away (copied to the remote tier) (books)' }
  ];
  Object.assign(D, { NotebookShelf: NotebookShelf });
  SFZ_MSG01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
