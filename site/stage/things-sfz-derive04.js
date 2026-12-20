/* ---- Systems from Zero · things for the lesson stage (writer derive04: derive-04 to derive-06) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, METAL = { top: '#eef1f5', side: '#c9d0da' }, DARK = { top: '#4a4655', side: '#34313d' };
  var RED = '#c4302b', REDF = '#fde0dc', GREEN = '#3f9a57', GREENF = '#dff1d6', VIOLET = '#7b5ea7', GOLD = '#e0a526';
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function rect(x, y, w, h, fill, rx, sw, stroke) {
    return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (rx || 0) + '" fill="' + fill + '" stroke="' + (stroke || INK) + '" stroke-width="' + (sw || 1) + '"' + NS + '/>';
  }
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = ' textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs"'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + '"' + fit + '>' + esc(t) + '</text>';
  }

  // begin TotalTree
  // TotalTree: a cork board on a stand, with seven paper slips in three rows (one, two, four) joined by strings, the top
  // slip at the top. In this course: the page totals of a thick notebook and the totals of those totals, a Merkle tree;
  // the walk compares the top slip, then goes down only where two totals differ.
  // o: path (a leaf index 0 to 3: the slips from the top to that leaf are red, they differ), walk (true: the brothers of
  //    the red slips are green, they were compared and agree; the other slips are faint, nobody looked at them),
  //    highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 82. Outline G.totalTree(x, y).
  function TotalTree(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', i;
    var p = o.path == null ? -1 : o.path;
    if (o.highlight) s += ring(x, y + 82, 50, 17);
    s += prism(x, y + 78, 26, 9, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y + 62, 3, 2.5, 17, WOOD, { shadow: false, sw: 1.2 });
    g += rect(-46, 0, 92, 68, '#e7c79a', 3, 1.6) + rect(-42, 4, 84, 60, '#efd6ad', 2, .8, '#b8925e');
    var N = [[0, 7], [-22, 26], [22, 26], [-33, 45], [-11, 45], [11, 45], [33, 45]];       // the slips: top, two, four
    var up = [-1, 0, 0, 1, 1, 2, 2];
    var onPath = function (k) { if (p < 0) return false; if (k === 0) return true; if (k <= 2) return k === (p < 2 ? 1 : 2); return k === 3 + p; };
    var looked = function (k) { if (k === 0) return true; return onPath(up[k]) ; };
    for (i = 1; i < 7; i++) {                                                             // the strings
      var a = N[i], b = N[up[i]], faint = o.walk && p >= 0 && !looked(i);
      g += '<path d="M' + n(b[0]) + ',' + n(b[1] + 11) + ' L' + n(a[0]) + ',' + n(a[1]) + '" stroke="' + (onPath(i) ? RED : '#6b5236') + '" stroke-width="' + (onPath(i) ? 1.8 : 1.1) + '"' + (faint ? ' stroke-opacity=".3"' : '') + NS + '/>';
    }
    for (i = 0; i < 7; i++) {                                                             // the slips
      var c = N[i], red = onPath(i), green = o.walk && p >= 0 && !red && looked(i), dimmed = o.walk && p >= 0 && !looked(i);
      var w = i === 0 ? 24 : (i < 3 ? 22 : 18), h = 11, fill = red ? REDF : green ? GREENF : '#fdfaf5', st = red ? RED : green ? GREEN : INK;
      var sl = rect(c[0] - w / 2, c[1], w, h, fill, 1.2, red || green ? 1.4 : 1, st);
      sl += '<path d="M' + n(c[0] - w / 2 + 3) + ',' + n(c[1] + 4) + ' h' + n(w - 6) + ' M' + n(c[0] - w / 2 + 3) + ',' + n(c[1] + 7.4) + ' h' + n(w - 10) + '" stroke="' + st + '" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/>';
      sl += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - .5) + '" r="1.6" fill="' + RED + '" stroke="' + INK + '" stroke-width=".6"/>';   // the pin
      g += dimmed ? '<g opacity=".3">' + sl + '</g>' : sl;
    }
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    return wrapG('ido-totaltree', s, o);
  }
  G.totalTree = function (x, y) { return { x: x, y: y, a: 50, t: 82, parts: [{ hu: 46, hv: 2, t: 68 }, { z: 78, hu: 26, hv: 9, t: 4 }] }; };
  // end TotalTree

  // begin PageChain
  // PageChain: four notebook pages that stand in a row on a long board, each with a round stamp at its lower corner, and
  // a thin thread from each stamp to the next page. In this course: a hash chain over a log, where the stamp of each page
  // is made from the page before it; the last stamp is the head that the owner publishes.
  // o: bad (a page index 0 to 3: its stamp is red with a cross, the page was changed in place), redone (a page index: from
  //    this page on, the stamps are in fresh green ink, somebody made each stamp again and the chain agrees with itself),
  //    cut (0 to 3: the last pages are gone, faint outlines), head (true: a gold ring round the last stamp, the head that
  //    was sent out), nums (a list of up to 4 short texts under the pages, 4 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 66. Outline G.pageChain(x, y).
  function PageChain(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 64, hv = 2.5, h = 62, s = '', g = '', i;
    var cut = Math.max(0, Math.min(3, o.cut || 0)), last = 3 - cut, bad = o.bad == null ? -1 : o.bad, re = o.redone == null ? 9 : o.redone;
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 12, 9, 4, 'slab', { sdy: 3 });
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });
    for (i = 0; i < 4; i++) {
      var L = -hu + 5 + i * 31.5, W = 26, T = 5, H = 40, sx = L + W - 6, sy = T + H - 7;
      if (i > last) {                                                                      // a page that is gone
        g += '<rect x="' + n(L) + '" y="' + T + '" width="' + W + '" height="' + H + '" rx="1.4" fill="none" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1" stroke-dasharray="2.4 2"' + NS + '/>';
      } else {
        g += rect(L, T, W, H, '#fdfaf5', 1.4, 1);
        for (var j = 0; j < 4; j++) g += '<path d="M' + n(L + 4) + ',' + n(T + 7 + j * 6) + ' h' + (j === 3 ? 10 : 18) + '" stroke="#9a9086" stroke-width="1.1" stroke-linecap="round"/>';
        var col = i === bad ? RED : (i >= re ? GREEN : VIOLET);
        if (i > 0 && i - 1 <= last) {                                                       // the thread from the stamp before
          var px = L - 31.5 + W - 6;
          g += '<path d="M' + n(px + 4) + ',' + n(sy + 2) + ' C' + n(px + 12) + ',' + n(sy + 9) + ' ' + n(L - 2) + ',' + n(T + 12) + ' ' + n(L + 1) + ',' + n(T + 8) + '" fill="none" stroke="' + (i === bad || i - 1 === bad ? RED : '#b3261e') + '" stroke-opacity=".7" stroke-width="1.1"' + (i === bad ? ' stroke-dasharray="2 1.6"' : '') + NS + '/>';
        }
        if (o.head && i === last) g += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="8.6" fill="none" stroke="' + GOLD + '" stroke-width="2.6"' + NS + '/>';
        g += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="5.6" fill="' + (i === bad ? REDF : '#fff') + '" stroke="' + col + '" stroke-width="1.8"' + NS + '/>';
        g += '<circle cx="' + n(sx) + '" cy="' + n(sy) + '" r="2.6" fill="' + col + '" fill-opacity=".8"/>';
        if (i === bad) g += '<path d="M' + n(L + 4) + ',' + n(T + 4) + ' l' + n(W - 8) + ',' + n(H - 14) + ' m0,-' + n(H - 14) + ' l-' + n(W - 8) + ',' + n(H - 14) + '" stroke="' + RED + '" stroke-width="1.6" stroke-linecap="round" stroke-opacity=".75"/>';
      }
      if (o.nums && o.nums[i]) g += txt(L + W / 2, T + H + 13, String(o.nums[i]).slice(0, 4), 12, { weight: 700, fill: i > last ? '#8a8178' : INK });
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-pagechain', s, o);
  }
  G.pageChain = function (x, y) { return { x: x, y: y, a: 68, t: 66, parts: [{ hu: 64, hv: 2.5, t: 62 }, { z: 62, hu: 52, hv: 9, t: 4 }] }; };
  // end PageChain

  // begin KeyBox
  // KeyBox: a wooden box on a desk with key cards that stand in it, one card for each customer, each with a coloured tab.
  // In this course: the key store of crypto-shredding, one key for each customer; a card that is gone is a key that was
  // forgotten (shredded).
  // o: cards (1 to 6, default 5), gone (a list of card indices: an empty place), pick (a card index: a card that stands
  //    higher, with a gold tab: the card that the beat names), highlight, enter, dim.
  // (x, y) is the top-face centre of the box; floor at y + 22. Outline G.keyBox(x, y).
  var TABS = ['#4c7bd9', '#e08a2c', '#3f9a57', '#8a5bb8', '#c4554d', '#2f9bb0'];
  function KeyBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 26, hv = 12, h = 22, s = '', i;
    var k = Math.max(1, Math.min(6, o.cards || 5)), gone = o.gone || [], pick = o.pick == null ? -1 : o.pick;
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, WOOD, { sdy: 3, sw: 1.4 });
    var inner = '<path d="' + poly([Q(x, y, -hu + 3, -hv + 3), Q(x, y, -hu + 3, hv - 3), Q(x, y, hu - 3, hv - 3), Q(x, y, hu - 3, -hv + 3)]) + '" fill="#8a6a43" stroke="' + INK + '" stroke-width=".9"/>';
    s += inner;
    var step = (2 * hu - 12) / Math.max(1, k - 1);
    for (i = 0; i < k; i++) {                                                             // back to front along U
      var u = -hu + 6 + i * step;
      if (gone.indexOf(i) >= 0) continue;
      var up = i === pick ? 26 : 18, c = Q(x, y, u, 0);
      var card = rect(-hv + 3, -up, 2 * hv - 6, up + 2, '#fdfaf5', 1.2, 1) +
        rect(-hv + 3, -up, 7, 5, i === pick ? GOLD : TABS[i % TABS.length], .8, .8) +
        '<path d="M' + n(-hv + 5) + ',' + n(-up + 9) + ' h' + n(2 * hv - 12) + ' M' + n(-hv + 5) + ',' + n(-up + 13) + ' h' + n(hv - 4) + '" stroke="#9a9086" stroke-width="1" stroke-linecap="round"/>';
      s += '<g transform="' + onRight(c[0] - hv, c[1] + hv / 2 - hv / 2, 0) + '">' + card + '</g>';
    }
    s += '<path d="' + poly([Q(x, y, -hu, -hv), Q(x, y, hu, -hv), Q(x, y, hu, -hv + 3), Q(x, y, -hu, -hv + 3)]) + '" fill="' + WOOD.top + '" stroke="' + INK + '" stroke-width="1"/>';   // the front lip
    return wrapG('ido-keybox', s, o);
  }
  G.keyBox = function (x, y) { return { x: x, y: y, a: 30, t: 22, hu: 26, hv: 12 }; };
  // end KeyBox

  // begin Shredder
  // Shredder: a paper shredder on its bin, with a window in the bin that shows the strips. In this course: the way to
  // forget a key for good (crypto-shredding).
  // o: strips (0 to 3: how full the bin is), card (true: a key card goes into the slot at the top), highlight, enter, dim.
  // (x, y) is the top-face centre of the cutter head; floor at y + 46. Outline G.shredder(x, y).
  function Shredder(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    var fill = Math.max(0, Math.min(3, o.strips || 0));
    if (o.highlight) s += ring(x, y + 46, 24, 20);
    s += prism(x, y + 9, 15, 12, 37, METAL, { sdy: 3, sw: 1.4 });                        // the bin
    var win = '<rect x="-10" y="6" width="20" height="24" rx="2" fill="#f4f1ec" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    for (i = 0; i < fill * 3; i++) {
      var sx = -8 + (i % 6) * 3.2, top = 30 - 6 * Math.ceil(fill) + (i % 3) * 1.4;
      win += '<path d="M' + n(sx) + ',29 L' + n(sx + ((i % 2) ? 1.6 : -1.2)) + ',' + n(top) + '" stroke="' + TABS[i % TABS.length] + '" stroke-width="1.6" stroke-linecap="round"/>';
    }
    s += '<g transform="' + onLeft(x, y + 9, 12) + '">' + win + '</g>';
    s += prism(x, y, 17, 13, 9, DARK, { shadow: false, sw: 1.4 });                        // the cutter head
    s += '<path d="M' + P(Q(x, y, -11, 0)) + ' L' + P(Q(x, y, 11, 0)) + '" stroke="#111" stroke-width="2.4" stroke-linecap="round"/>';   // the slot
    var led = Q(x, y, 12, -13, -4);
    s += '<circle cx="' + n(led[0]) + '" cy="' + n(led[1]) + '" r="1.8" fill="' + (o.card ? '#5fd16a' : '#8a8f99') + '" stroke="' + INK + '" stroke-width=".6"/>';
    if (o.card) {                                                                         // a key card half in the slot
      var c = Q(x, y, 0, 0);
      s += '<g transform="' + onLeft(c[0], c[1] - 1, 0) + '">' + rect(-9, -16, 18, 16, '#fdfaf5', 1.2, 1) + rect(-9, -16, 6, 4.4, GOLD, .8, .8) + '</g>';
    }
    return wrapG('ido-shredder', s, o);
  }
  G.shredder = function (x, y) { return { x: x, y: y, a: 22, t: 46, hu: 17, hv: 13 }; };
  // end Shredder

  // begin CopyStack
  // CopyStack: photocopies of the notebook in a loose pile on a small low table, the top copy face up with its lines.
  // In this course: the other copies of the data (a topic, a table snapshot, a backup), which a delete in the system of
  // record does not reach.
  // o: n (1 to 4 copies, default 3), red (true: one line of the top copy is red: the personal data is still readable),
  //    grey (true: the lines are grey bars: the data is in a code that nobody can read), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 18. Outline G.copyStack(x, y).
  function CopyStack(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, k = Math.max(1, Math.min(4, o.n || 3));
    if (o.highlight) s += ring(x, y + 18, 30, 24);
    s += prism(x, y, 24, 18, 18, WOOD, { sdy: 3, sw: 1.4 });
    for (i = 0; i < k; i++) {
      var z = 2 + i * 2.2, du = (i % 2 ? 2 : -2), dv = (i % 2 ? -1.5 : 1.5);
      var c = Q(x, y, du, dv, z);
      s += '<path d="' + poly([Q(c[0], c[1], -16, -12), Q(c[0], c[1], -16, 12), Q(c[0], c[1], 16, 12), Q(c[0], c[1], 16, -12)]) + '" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1"/>';
      if (i === k - 1) {
        for (var j = 0; j < 4; j++) {
          var a = Q(c[0], c[1], -12 + j * 7, -8), b = Q(c[0], c[1], -12 + j * 7, j === 3 ? 0 : 8);
          var red = o.red && j === 1;
          s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="' + (red ? RED : o.grey ? '#b9b2a8' : '#6d655c') + '" stroke-width="' + (red ? 2.2 : o.grey ? 2.6 : 1.4) + '" stroke-linecap="round"/>';
        }
      }
    }
    return wrapG('ido-copystack', s, o);
  }
  G.copyStack = function (x, y) { return { x: x, y: y, a: 34, t: 18, hu: 24, hv: 18 }; };
  // end CopyStack

  var SFZ_DERIVE04_CATALOG = [
    { name: 'TotalTree', geo: 'totalTree', what: 'a cork board with seven slips in rows of one, two and four, joined by strings: page totals and totals of totals, a Merkle tree; the walk goes down only where two totals differ (path, walk)' },
    { name: 'PageChain', geo: 'pageChain', what: 'four notebook pages in a row, each with a round stamp made from the page before: a hash chain over a log, the last stamp is the published head (bad, redone, cut, head, nums)' },
    { name: 'KeyBox', geo: 'keyBox', what: 'a wooden box with one key card for each customer: the key store of crypto-shredding, a card that is gone is a forgotten key (cards, gone, pick)' },
    { name: 'Shredder', geo: 'shredder', what: 'a paper shredder on its bin: the way to forget a key for good (strips, card)' },
    { name: 'CopyStack', geo: 'copyStack', what: 'photocopies of the notebook on a low table: the other copies of the data that a delete in the system of record does not reach (n, red, grey)' }
  ];
  Object.assign(D, { TotalTree: TotalTree, PageChain: PageChain, KeyBox: KeyBox, Shredder: Shredder, CopyStack: CopyStack });
  SFZ_DERIVE04_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
