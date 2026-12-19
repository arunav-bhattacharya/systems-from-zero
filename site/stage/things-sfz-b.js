/* ---- Systems from Zero · things for the lesson stage (writer b) ----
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

  // begin LineSheet
  // LineSheet: a large paper sheet on a wooden board that stands upright, with its face along U: a title at the top and up
  // to six hand-written lines. In this course: a table and its rows (a booking sheet, a shared tally where nobody rubs out
  // a line). A hand on a line is a row lock; a hand on an empty band is a gap lock.
  // o: title (a short text, 8 characters or fewer), lines (a list, 6 at most; each item is a state or [state, mark]):
  //      'free' an empty line, 'line' a written line, 'new' a fresh line (green), 'held' a written line under a hand,
  //      'gap' an empty band under a hand, 'clash' a line that breaks the rule (red), 'crossed' a line crossed out with
  //      a sale tag, 'skip' a line that a reader skips (faint), 'torn' a line that is torn up (red cross);
  //      mark true on an item draws a small accent dot at its left end (the line that the beat names),
  //    stamp (true: a red round stamp on the sheet, a rule that refuses an overlap), pages (0 to 2: more sheets behind the board, a
  //    file that grew), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 80. Outline G.lineSheet(x, y).
  function LineSheet(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 31, hv = 2.5, h = 76, s = '', i, k;
    var lines = (o.lines || ['line', 'line', 'free']).slice(0, 6), pages = Math.max(0, Math.min(2, o.pages || 0));
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 8, 9, 4, 'slab', { sdy: 3 });                            // the foot
    for (k = pages; k >= 1; k--) {                                                    // more sheets behind the board
      var b = Q(x, y, 0, 4.5 * k, 2.5 * k);
      s += '<path d="' + poly([Q(b[0], b[1], -hu + 2, 0), Q(b[0], b[1], hu - 2, 0), Q(b[0], b[1], hu - 2, 0, -h + 4), Q(b[0], b[1], -hu + 2, 0, -h + 4)]) + '" fill="#f4eee4" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    }
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                     // the board
    var g = '<rect x="' + n(-hu + 3) + '" y="4" width="' + n(2 * hu - 6) + '" height="' + n(h - 8) + '" rx="1.2" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += o.title ? txt(0, 16.4, o.title, 12.6, { weight: 800, max: 2 * hu - 12 }) : '';
    g += '<path d="M' + n(-hu + 6) + ',20.5 H' + n(hu - 6) + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
    var W = [26, 20, 30, 18, 24, 22];
    for (i = 0; i < lines.length; i++) {
      var it = Array.isArray(lines[i]) ? lines[i] : [lines[i]], st = it[0], y0 = 23 + i * 8, mid = y0 + 3.8, L = -hu + 6, R = hu - 6;
      var bg = { held: '#ffe08a', gap: '#ffe08a', new: '#dff1d6', clash: '#fde0dc', torn: '#fde0dc' }[st];
      if (bg) g += '<rect x="' + n(L - 1) + '" y="' + n(y0) + '" width="' + n(R - L + 2) + '" height="7.6" rx="1" fill="' + bg + '"' + (st === 'clash' || st === 'torn' ? ' stroke="#e5534b" stroke-width="1.2"' + NS : '') + '/>';
      if (st === 'gap') for (k = 0; k < 9; k++) g += '<path d="M' + n(L + 2 + k * 5) + ',' + n(y0 + 7.2) + ' l4,-6.8" stroke="#c9952c" stroke-width="1"' + NS + '/>';
      g += '<path d="M' + n(L) + ',' + n(y0 + 7.9) + ' H' + n(R) + '" stroke="#cfc5b8" stroke-width=".8" stroke-dasharray="1.6 1.4"' + NS + '/>';
      if (st !== 'free' && st !== 'gap') {
        var ink = st === 'new' ? '#3f9a57' : st === 'clash' ? '#c4302b' : '#6f6873';
        g += '<rect x="' + n(L + 1) + '" y="' + n(y0 + 1.8) + '" width="7" height="4" rx=".8" fill="' + ink + '" opacity=".75"/>';   // the time or the name
        g += '<path d="M' + n(L + 11) + ',' + n(mid) + ' h' + W[i] + '" stroke="' + ink + '" stroke-width="2" stroke-linecap="round"' + (st === 'skip' ? ' stroke-opacity=".3"' : '') + '/>';
      }
      if (st === 'crossed') {
        g += '<path d="M' + n(L - 1) + ',' + n(mid + .4) + ' H' + n(R - 9) + '" stroke="' + INK + '" stroke-width="1.5" stroke-linecap="round"/>';
        g += '<rect x="' + n(R - 7.5) + '" y="' + n(y0 + .8) + '" width="8" height="6" rx="1" fill="#5d8fc7" stroke="' + INK + '" stroke-width=".8"/>';   // the sale tag
      }
      if (st === 'torn') g += '<path d="M' + n(R - 9) + ',' + n(y0 + 1) + ' l6,5.6 M' + n(R - 3) + ',' + n(y0 + 1) + ' l-6,5.6" stroke="#e5534b" stroke-width="1.8" stroke-linecap="round"/>';
      if (st === 'held' || st === 'gap') {                                            // a hand that holds the line
        var hx = R - 8, hy = y0 + .6;
        g += '<path d="M' + n(hx) + ',' + n(hy + 6.6) + ' v-3.2 q0,-1.4 1.2,-1.4 v-1.6 q0,-1 1,-1 q1,0 1,1 v-.2 q0,-1 1,-1 q1,0 1,1 v.2 q0,-1 1,-1 q1,0 1,1 v3 q1.4,-1.2 2,0 l-2,3.2 z" fill="#e8b48a" stroke="' + INK + '" stroke-width=".9" stroke-linejoin="round"/>';
      }
      if (it[1]) g += '<circle cx="' + n(L - 3.4) + '" cy="' + n(mid) + '" r="1.9" fill="#e5534b"/>';
    }
    if (o.stamp) {                                                                    // a red round stamp: two bars that must not overlap, crossed out
      g += '<g transform="translate(13 ' + n(h - 20) + ') rotate(-10)"><circle r="10.5" fill="#fdfaf5" fill-opacity=".94" stroke="#c4302b" stroke-width="1.6"' + NS + '/>' +
        '<rect x="-6.5" y="-4.6" width="8" height="3.4" rx=".8" fill="#c4302b"/><rect x="-1.5" y="1.2" width="8" height="3.4" rx=".8" fill="#c4302b"/>' +
        '<path d="M-7.4,7.4 L7.4,-7.4" stroke="#c4302b" stroke-width="1.8" stroke-linecap="round"/></g>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    s += prism(x, y - 2, 8, hv + 1.2, 4, { top: '#3d3947', side: '#2b2833' }, { shadow: false, sw: 1.1 });   // the clip
    return wrapG('ido-linesheet', s, o);
  }
  G.lineSheet = function (x, y) { return { x: x, y: y, a: 34, t: 80, parts: [{ hu: 31, hv: 2.5, t: 76 }, { z: 76, hu: 23, hv: 9, t: 4 }] }; };
  // end LineSheet

  var SFZ_B_CATALOG = [
    { name: 'LineSheet', geo: 'lineSheet', what: 'a large paper sheet on a board with up to six hand-written lines: a table and its rows (title, lines: free | line | new | held | gap | clash | crossed | skip | torn, stamp, pages)' }
  ];
  Object.assign(D, { LineSheet: LineSheet });
  SFZ_B_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
