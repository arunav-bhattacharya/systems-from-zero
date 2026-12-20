/* ---- Systems from Zero · things for the lesson stage (writer batch11: batch-11 to batch-15) ----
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

  // begin ReleaseRack
  // ReleaseRack: a low wooden rack with up to four box folders that stand side by side, spines to the front, face along
  // U, and a small hanging tag with the word "current" and an arrow over one folder. In this course: the deploy folder
  // of the lesson on Iceberg: a folder is one release (a snapshot), and the tag is the link `current` (the pointer).
  // o: folders (a list of 4 at most; each item is a label of 3 characters at most, or [label, state]; state 'full'
  //    (default), 'new' (a green band: written now, no tag on it yet), 'half' (a red dashed outline with few pages: a
  //    write that is not complete), 'old' (faint: an expired release)), cur (the index of the folder under the tag, or
  //    none), tag (the word on the tag, 7 characters at most, default 'current'), bad (true: the tag is red), highlight,
  //    enter, dim.
  // (x, y) is the top-face centre of the back board; floor at y + 66. Outline G.releaseRack(x, y).
  function ReleaseRack(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, h = 58, s = '';
    var F = (o.folders || [['r1'], ['r2'], ['r3']]).slice(0, 4).map(function (f) { return Array.isArray(f) ? f : [f, 'full']; });
    var COL = ['#5b7bd5', '#d9822b', '#9a5bc4', '#c9a227'];
    if (o.highlight) s += ring(x, y + h + 8, hu + 8, 18);
    s += prism(x, y + h + 4, hu + 2, 10, 4, 'slab', { sdy: 3, sw: 1.3 });              // the rack floor
    s += prism(x, y + 6, hu, 2, h - 6, WOOD, { shadow: false, sw: 1.3 });                // the back board
    var k = F.length, w = k === 1 ? 26 : (2 * hu - 6) / 4, x0 = -w * k / 2, g = '';
    F.forEach(function (f, i) {
      var bx = x0 + i * w, st = f[1] || 'full', top = st === 'half' ? 30 : 16, op = st === 'old' ? ' opacity=".3"' : '';
      var edge = st === 'half' ? ' stroke="#d8443b" stroke-dasharray="3 2"' : ' stroke="' + INK + '"';
      g += '<g' + op + '>';
      g += '<rect x="' + n(bx + .8) + '" y="' + top + '" width="' + n(w - 1.6) + '" height="' + n(h - 4 - top) + '" rx="1.4" fill="#fbf8f4"' + edge + ' stroke-width="1.1"' + NS + '/>';
      for (var p = 0; p < (st === 'half' ? 2 : 4); p++)
        g += '<path d="M' + n(bx + 3) + ',' + n(top - 2 + p * 1.6) + ' H' + n(bx + w - 3) + '" stroke="#b9ada0" stroke-width=".9"' + NS + '/>';
      g += '<rect x="' + n(bx + .8) + '" y="' + n(top + 4) + '" width="' + n(w - 1.6) + '" height="6" fill="' + (st === 'new' ? '#3f9a57' : COL[i % 4]) + '"/>';
      g += txt(bx + w / 2, h - 11, f[0], 12.6, { weight: 800, max: w - 2 });
      g += '</g>';
    });
    if (typeof o.cur === 'number' && o.cur >= 0 && o.cur < k) {
      var cx = x0 + o.cur * w + w / 2, col = o.bad ? '#d8443b' : '#3f9a57', tw = 56;
      g += '<path d="M' + n(cx) + ',4 V12" stroke="' + col + '" stroke-width="1.6"' + NS + '/>';
      g += '<path d="M' + n(cx - 3.5) + ',9 L' + n(cx) + ',13.5 L' + n(cx + 3.5) + ',9" fill="none" stroke="' + col + '" stroke-width="1.6" stroke-linejoin="round"' + NS + '/>';
      g += '<rect x="' + n(cx - tw / 2) + '" y="-12" width="' + tw + '" height="16" rx="3" fill="' + col + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
      g += txt(cx, .6, o.tag || 'current', 12.4, { weight: 800, fill: '#ffffff' });
    }
    s += '<g transform="' + onLeft(x, y + 6, 2) + '">' + g + '</g>';
    return wrapG('ido-releaserack', s, o);
  }
  G.releaseRack = function (x, y) { return { x: x, y: y, a: 44, t: 66, parts: [{ hu: 40, hv: 2, t: 58 }, { z: 62, hu: 42, hv: 10, t: 4 }] }; };
  // end ReleaseRack

  // begin PriceList
  // PriceList: the printed price list of a shop on a board that stands on a low foot, face along U: a title bar and five
  // printed lines. Small yellow correction sheets can be stapled over its lower half. In this course: one Parquet data
  // file that is never edited (lesson batch-12): a reprint is copy-on-write, a stapled sheet is a delete file of
  // merge-on-read, a clean reprint after many sheets is compaction.
  // o: title (8 characters at most, default 'prices'), sheets (0 to 12: stapled correction sheets; up to 3 are drawn,
  //    and a red badge gives the count when there are more than 1), strike (a list of line indexes 0 to 4 with a red
  //    line through them: rows that no longer count), vector (true: a narrow strip of five boxes at the right edge, one
  //    box for each line, filled where the line is struck: a deletion vector), fresh (true: a green corner: a clean
  //    reprint), highlight, enter, dim.
  // (x, y) is the top edge; floor at y + 74. Outline G.priceList(x, y).
  function PriceList(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g = '', i;
    var R = function (x0, y0, w, h, f, r, sw, extra) { return '<rect x="' + n(x0) + '" y="' + n(y0) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 1.4) + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (sw || 1.2) + '"' + (extra || '') + NS + '/>'; };
    if (o.highlight) s += ring(x, y + 74, 41, 17);
    s += prism(x, y + 70, 22, 9, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y + 54, 3, 2.5, 17, WOOD, { shadow: false, sw: 1.2 });
    var st = o.strike || [], right = o.vector ? 22 : 31;
    g += R(-37, 0, 74, 63, '#fffdf8', 3, 1.6);
    g += '<path d="M-37,17 V3 q0,-3 3,-3 H34 q3,0 3,3 V17 Z" fill="#7fb3e6" stroke="' + INK + '" stroke-width="1.5"/>';
    g += txt(0, 13, o.title || 'prices', 12.8, { weight: 800, max: 66 });
    for (i = 0; i < 5; i++) {
      var ly = 24.5 + i * 8.2;
      g += '<path d="M-30,' + n(ly) + ' H' + n(right - 14) + '" stroke="#8d8478" stroke-width="2" stroke-linecap="round"' + NS + '/>';
      g += '<path d="M' + n(right - 9) + ',' + n(ly) + ' H' + n(right) + '" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"' + NS + '/>';
      if (st.indexOf(i) >= 0) g += '<path d="M-32,' + n(ly) + ' H' + n(right + 2) + '" stroke="#d8443b" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    }
    if (o.vector) {
      g += R(25.5, 19.5, 8.5, 41, '#eef4fb', 1.2, 1);
      for (i = 0; i < 5; i++) g += R(27, 21 + i * 8.2, 5.5, 5.5, st.indexOf(i) >= 0 ? '#d8443b' : '#ffffff', .8, .8);
    }
    var k = Math.min(o.sheets || 0, 3);
    for (i = 0; i < k; i++) {
      var sx = -33 + i * 6, sy = 31 + i * 4.5;
      g += R(sx, sy, 34, 28, '#fbe68a', 1.2, 1.1);
      g += '<path d="M' + n(sx + 5) + ',' + n(sy + 9) + ' H' + n(sx + 27) + ' M' + n(sx + 5) + ',' + n(sy + 15) + ' H' + n(sx + 22) + '" stroke="#a08a3a" stroke-width="1.6" stroke-linecap="round"' + NS + '/>';
      g += '<path d="M' + n(sx + 3) + ',' + n(sy + 3.5) + ' l5,-2.5" stroke="#5d5466" stroke-width="2" stroke-linecap="round"' + NS + '/>';
    }
    if ((o.sheets || 0) > 1) {
      g += '<circle cx="30" cy="54" r="9.5" fill="#d8443b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
      g += txt(30, 58.4, String(o.sheets), 12.4, { weight: 800, fill: '#ffffff', max: 15 });
    }
    if (o.fresh) g += '<path d="M37,46 V60 q0,3 -3,3 H20 Z" fill="#3f9a57" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    return wrapG('ido-pricelist', s + '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>', o);
  }
  G.priceList = function (x, y) { return { x: x, y: y, a: 42, t: 74, parts: [{ hu: 37, hv: 2, t: 58 }, { z: 70, hu: 22, hv: 9, t: 4 }] }; };
  // end PriceList

  var SFZ_BATCH11_CATALOG = [
    { name: 'ReleaseRack', geo: 'releaseRack', what: 'a low rack with up to four box folders and a hanging tag "current" over one: the deploy folder with its releases and the link current, a snapshot and the pointer of a table (folders, cur, tag, bad)' },
    { name: 'PriceList', geo: 'priceList', what: 'the printed price list of a shop on a board, with stapled yellow correction sheets: a data file that is never edited, a delete file, a deletion vector (title, sheets, strike, vector, fresh)' }
  ];
  Object.assign(D, { ReleaseRack: ReleaseRack, PriceList: PriceList });
  SFZ_BATCH11_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
