/* ---- Systems from Zero · things for the story videos repl-05 to repl-08 (writer vrepl05) ----
   The same rules, helpers and look as things-sfz-repl01.js. A name is in one things file only. Load after library.js.
   Each lesson has its own block between its markers; a block defines its functions, its outline in G, and pushes its
   catalog entries itself. */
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
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function add(fns, cat) { Object.assign(D, fns); cat.forEach(function (c) { c.jvm = true; D.library.push(c); }); }
  void [G, prism, INK, n, P, poly, Q, esc, NS, WOOD, wrapG];

  // ==== begin repl-05 ====
  // ==== end repl-05 ====

  // ==== begin repl-06 ====
  // ==== end repl-06 ====

  // ==== begin repl-07 ====
  // ==== end repl-07 ====

  // ==== begin repl-08 ====
  // ==== end repl-08 ====

  void add;
})();
