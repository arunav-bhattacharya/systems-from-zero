/* ---- Systems from Zero · things for the lesson stage (writer batch01: the lessons batch-01 to batch-05) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, CARD = { top: '#e9d3a8', side: '#c9a874' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // a text that stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }
  function rect(x, y, w, h, fill, rx, sw) {
    return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (rx || 0) + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (sw || 1.1) + '"' + NS + '/>';
  }
  var has = function (list, i) { return Array.isArray(list) ? list.indexOf(i) >= 0 : list === i; };
  var slip = function (cx, top, rot, red) {   // a paper receipt that stands up out of a box front (local coordinates of a face)
    return '<g transform="translate(' + n(cx) + ' ' + n(top) + ') rotate(' + rot + ')"><rect x="-4" y="-9" width="8" height="11" fill="' + (red ? '#fde0dc' : '#fdfaf5') + '" stroke="' + (red ? '#c4302b' : INK) + '" stroke-width="' + (red ? 1.2 : .9) + '"' + NS + '/>' +
      '<path d="M-2.4,-6 h4.8 M-2.4,-3.4 h3.4" stroke="' + (red ? '#c4302b' : '#8a8590') + '" stroke-width=".8"/></g>';
  };

  // begin DayCupboard
  // DayCupboard: a wooden archive cupboard with two shelves of shoeboxes, four on each shelf, and the day of each box on
  // its lid edge. Its left door stands open, and a paper list is pinned inside the door. In this course (batch-04, Hive):
  // a box is the directory of one day (a partition), the day on the lid is the partition value, and the list inside the
  // door is the metastore. A box with receipts that stand up is a box that a query opens.
  // o: days (a list of up to 8 short texts, 2 characters at most: the labels of the boxes, left to right, top shelf
  //      first; null leaves a place empty; default 1 to 8), open (a list of indexes: boxes that a query opens),
  //    bad (an index: a box with a red receipt in it, a bad file), half (an index: a box that is still being filled, half
  //      empty with a dashed edge), tiny (a list of indexes: boxes full of many small envelopes, small files),
  //    listed (a list of up to 8 short texts on the paper in the door, 2 characters at most; default: the days),
  //    fresh (a text of listed: that line is green, just written), door (false: the door is shut and the list hidden),
  //    highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 76. Outline G.dayCupboard(x, y).
  var DC = { hu: 48, hv: 14, h: 76, dw: 34 };
  function DayCupboard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = DC.hu, hv = DC.hv, h = DC.h, dw = DC.dw, s = '', g = '', i;
    var days = o.days || ['1', '2', '3', '4', '5', '6', '7', '8'];
    var listed = o.listed || days.filter(function (d) { return d != null; });
    if (o.highlight) s += ring(x, y + h, hu + 10, hv + 10);
    s += prism(x, y, hu, hv, h, WOOD, { sdy: 4, sw: 1.5 });                                    // the body
    // the front: two shelves of four boxes (local: a along U from -hu, z down from the top edge)
    var bw = (2 * hu - 10) / 4;
    g += rect(-hu + 3, 4, 2 * hu - 6, h - 8, '#7a5a33', 1.5, 1.1);                              // the dark inside
    g += '<path d="M' + n(-hu + 3) + ',' + n(h / 2) + ' H' + n(hu - 3) + '" stroke="' + INK + '" stroke-width="2.2"/>';   // the shelf board
    for (i = 0; i < 8; i++) {
      var d = days[i];
      if (d == null) continue;
      var row = i < 4 ? 0 : 1, col = i % 4, a = -hu + 5 + col * bw, top = row === 0 ? 14 : 14 + h / 2 - 2, bh = 20;
      var op = has(o.open, i), half = o.half === i, tiny = has(o.tiny, i);
      if (op) { g += slip(a + bw * .3, top + 2, -10, false) + slip(a + bw * .62, top + 1, 8, o.bad === i); }
      else if (o.bad === i) g += slip(a + bw * .5, top + 2, 6, true);
      g += '<rect x="' + n(a + 1) + '" y="' + n(top) + '" width="' + n(bw - 2) + '" height="' + bh + '" rx="1" fill="' + (op ? '#f7d774' : CARD.top) + '" stroke="' + INK + '" stroke-width="1.1"' + (half ? ' stroke-dasharray="3 2"' : '') + NS + (half ? ' fill-opacity=".45"' : '') + '/>';
      g += '<path d="M' + n(a + 1) + ',' + n(top + 5) + ' h' + n(bw - 2) + '" stroke="' + INK + '" stroke-width=".9" stroke-opacity=".6"/>';   // the lid edge
      if (tiny) for (var t = 0; t < 4; t++) g += '<rect x="' + n(a + 3 + t * (bw - 6) / 4) + '" y="' + n(top - 5) + '" width="' + n((bw - 6) / 4 - 1) + '" height="6" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".7"' + NS + '/>';
      g += txt(a + bw / 2, top + 17.2, d, 12.6, { weight: 800, max: bw - 4 });
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.door !== false) {                                                                       // the open door, with the list inside
      var ox = x - hu - hv - dw, oy = y - hu / 2 + hv / 2 + dw / 2, k = '';
      k += rect(0, 0, dw, h - 2, WOOD.side, 1.5, 1.3);
      k += rect(4, 6, dw - 8, h - 14, '#fdfaf5', 1, 1);
      listed.slice(0, 8).forEach(function (t, j) {
        var cx = 4 + (dw - 8) * (j < 4 ? .3 : .72), cy = 20 + (j % 4) * 13.6, fr = o.fresh != null && String(o.fresh) === String(t);
        k += txt(cx, cy, t, 12.6, { weight: 800, fill: fr ? '#2f8a3e' : INK, max: (dw - 8) / 2 - 1 });
      });
      s += '<g transform="matrix(1 -.5 0 1 ' + n(ox) + ' ' + n(oy) + ')">' + k + '</g>';
    } else {
      s += '<g transform="' + onLeft(x, y, hv) + '"><rect x="' + n(-hu + 3) + '" y="4" width="' + n(dw) + '" height="' + n(h - 8) + '" fill="' + WOOD.side + '" stroke="' + INK + '" stroke-width="1.3"' + NS + '/></g>';
    }
    return wrapG('ido-daycupboard', s, o);
  }
  G.dayCupboard = function (x, y) { return { x: x, y: y, a: 52, t: 76, parts: [{ hu: 48, hv: 14, t: 76 }, { hu: 48, hv: 40, t: 74 }] }; };
  // end DayCupboard

  // begin MovingBoxes
  // MovingBoxes: four cardboard moving boxes in a row on the floor, each with a paper label on its front. In this course
  // (batch-05, Parquet): a box is one row group, and its label is the smallest and the largest value of one column in it
  // (min and max in the footer), such as "A-C"; a label "books" has no range, a column with no statistics.
  // o: labels (a list of 4 short texts, 5 characters at most), open (a list of indexes: boxes that a reader opens, flaps
  //      up and books inside), skip (a list of indexes: boxes that a reader does not open, faint), highlight, enter, dim.
  // The row goes along U. (x, y) is the top-face centre of the row; floor at y + 34. Outline G.movingBoxes(x, y).
  var MB = { hu: 20, hv: 17, h: 34, step: 44 };
  function MovingBoxes(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, L = (o.labels || ['A-C', 'D-H', 'I-N', 'O-Z']).slice(0, 4);
    if (o.highlight) s += ring(x, y + MB.h, 2 * MB.step + 8, MB.hv + 8);
    for (i = 0; i < 4; i++) {
      var c = Q(x, y, (i - 1.5) * MB.step, 0, 0), b = '', op = has(o.open, i), sk = has(o.skip, i);
      b += prism(c[0], c[1], MB.hu, MB.hv, MB.h, CARD, { sdy: 4, sw: 1.3 });
      if (op) {                                                                                  // the open flaps and the books
        b += '<g transform="' + onTop(c[0], c[1]) + '"><rect x="' + (-MB.hu + 2) + '" y="' + (-MB.hv + 2) + '" width="' + (2 * MB.hu - 4) + '" height="' + (2 * MB.hv - 4) + '" fill="#7a5a33"/></g>';
        ['#5b7bd5', '#d9822b', '#3f9a57', '#c9a227'].forEach(function (col, j) {
          var p = Q(c[0], c[1], -10 + j * 7, 0, 0);
          b += prism(p[0], p[1] - 7, 2.2, 9, 7, { top: '#fdfaf5', side: col }, { shadow: false, sw: .9 });
        });
        b += '<path d="' + poly([Q(c[0], c[1], -MB.hu, -MB.hv), Q(c[0], c[1], -MB.hu, MB.hv), Q(c[0], c[1], -MB.hu - 9, MB.hv, 6), Q(c[0], c[1], -MB.hu - 9, -MB.hv, 6)]) + '" fill="' + CARD.top + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      } else {
        b += '<path d="' + poly([Q(c[0], c[1], -MB.hu, -2.5), Q(c[0], c[1], MB.hu, -2.5), Q(c[0], c[1], MB.hu, 2.5), Q(c[0], c[1], -MB.hu, 2.5)]) + '" fill="#b98a4e" stroke="none"/>';   // the tape
      }
      var lab = rect(-MB.hu + 2, 8, 2 * MB.hu - 4, 17, '#fdfaf5', 1.5, 1) + txt(0, 21, L[i] == null ? '' : L[i], 13, { weight: 800, max: 2 * MB.hu - 6 });
      b += '<g transform="' + onLeft(c[0], c[1], MB.hv) + '">' + lab + '</g>';
      s += sk ? '<g opacity=".3">' + b + '</g>' : b;
    }
    return wrapG('ido-movingboxes', s, o);
  }
  G.movingBoxes = function (x, y) { return { x: x, y: y, a: 86, t: 34, parts: [{ hu: 86, hv: 17, t: 34 }] }; };
  // end MovingBoxes

  // begin LabelSheet
  // LabelSheet: one paper sheet on a stand, with a title band and up to four short lines. In this course (batch-05,
  // Parquet): the footer, the list of the labels of all the boxes on one sheet (min and max of each row group).
  // o: title (a text of 8 characters at most), rows (a list of 4 texts, 8 characters at most; '' an empty line),
  //    hot (an index: the line that a reader uses, a yellow band), bad (true: the lines are red, no range), highlight,
  //    enter, dim. (x, y) is the top edge; its face is along U; floor at y + 92. Outline G.labelSheet(x, y).
  function LabelSheet(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', R = o.rows || ['A-C', 'D-H', 'I-N', 'O-Z'], g, i;
    if (o.highlight) s += ring(x, y + 92, 41, 17);
    s += prism(x, y + 88, 22, 9, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y + 72, 3, 2.5, 17, WOOD, { shadow: false, sw: 1.2 });
    g = rect(-37, 0, 74, 78, '#fffaf0', 3, 1.6) + '<path d="M-37,17 V3 q0,-3 3,-3 H34 q3,0 3,3 V17 Z" fill="#f5c95c" stroke="' + INK + '" stroke-width="1.5"/>' + txt(0, 13, o.title || '', 13, { weight: 800, max: 68 });
    for (i = 0; i < 4; i++) {
      if (o.hot === i) g += '<rect x="-33" y="' + n(20.5 + i * 14) + '" width="66" height="13" rx="2" fill="#ffe27a"/>';
      if (R[i]) g += txt(0, 31.5 + i * 14, R[i], 12.8, { weight: 700, max: 64, fill: o.bad ? '#c4302b' : INK });
      else g += '<path d="M-20,' + n(27 + i * 14) + ' h40" stroke="' + INK + '" stroke-opacity=".3" stroke-width="2.2" stroke-linecap="round"/>';
    }
    return wrapG('ido-labelsheet', s + '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>', o);
  }
  G.labelSheet = function (x, y) { return { x: x, y: y, a: 42, t: 92, parts: [{ hu: 37, hv: 2, t: 76 }, { z: 88, hu: 22, hv: 9, t: 4 }] }; };
  // end LabelSheet

  var SFZ_BATCH01_CATALOG = [
    { name: 'DayCupboard', geo: 'dayCupboard', what: 'an archive cupboard with two shelves of four shoeboxes, the day on each lid, and a paper list inside its open door: the partitions of a Hive table, one directory a day, and the metastore (days, open, bad, half, tiny, listed, fresh, door)' },
    { name: 'MovingBoxes', geo: 'movingBoxes', what: 'four cardboard moving boxes in a row, each with a label of the range inside, such as A-C: the row groups of a Parquet file and the min and max of one column (labels, open, skip)' },
    { name: 'LabelSheet', geo: 'labelSheet', what: 'a paper sheet on a stand with a title and four short lines: the footer of a Parquet file, the labels of all the boxes on one sheet (title, rows, hot, bad)' }
  ];
  Object.assign(D, { DayCupboard: DayCupboard, MovingBoxes: MovingBoxes, LabelSheet: LabelSheet });
  SFZ_BATCH01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
