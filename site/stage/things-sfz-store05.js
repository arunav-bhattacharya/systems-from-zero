/* ---- Systems from Zero · things for the lesson stage (writer store05: the lessons store-05 to store-08) ----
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
  var PAPER = { top: '#fffdf7', side: '#e9e1cf' };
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
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }
  var COVERS = ['#7aa6d8', '#e58f6f', '#8fc07a', '#f2c75c', '#b39ddb', '#7cc4c0'];
  var colOf = function (t) { t = String(t); var h = 0; for (var i = 0; i < t.length; i++) h = (h * 31 + t.charCodeAt(i)) % 997; return COVERS[h % COVERS.length]; };

  // begin BookletShelf
  // BookletShelf: a low wooden shelf with up to five bound booklets that stand in a row, the spines to the front (along U),
  // the newest at the front end. In this course: the SSTables of an LSM tree, each a sorted file that never changes.
  // o: books (a list, the newest first; each item is a label of 2 characters at most, or [label, width] with width 1 or 2
  //      for a thick booklet that a merge made; the label only picks the colour), hot (the index of the booklet that a read opens: it lifts and turns
  //      orange), skip (a list of indexes that a read skips: faint), slips (true: each booklet has a small card on top, a
  //      Bloom filter; with skip, the card of a skipped booklet is red and the others are green), tomb (a list of indexes
  //      with a black band on the spine: the booklet holds a tombstone), highlight, enter, dim.
  // (x, y) is the top of the booklets at the middle of the shelf; floor at y + 36. Outline G.bookletShelf(x, y).
  function BookletShelf(o) {
    o = o || {}; var x = o.x, y = o.y, HU = 30, HV = 10, H = 28, s = '', i;
    var books = (o.books || ['1']).slice(0, 5), skip = o.skip || [], tomb = o.tomb || [], pos = [], u = HU - 2;
    if (o.highlight) s += ring(x, y + H + 8, HU + 8, HV + 8);
    s += prism(x, y + H, HU, HV, 8, WOOD, { sdy: 4, sw: 1.5 });
    books.forEach(function (b) { var w = Array.isArray(b) ? (b[1] || 1) : 1, hu = 3.6 * w; u -= hu; pos.push([u, hu]); u -= hu + 1.6; });
    for (i = books.length - 1; i >= 0; i--) {
      var b = books[i], lab = Array.isArray(b) ? b[0] : b, hu = pos[i][1], hv = 7, c = Q(x, y, pos[i][0], 0);
      var hot = o.hot === i, cy = c[1] - (hot ? 5 : 0), sk = skip.indexOf(i) >= 0, g = '';
      g += prism(c[0], cy, hu, hv, H, { top: '#fbf6ea', side: hot ? '#f39a4a' : colOf(lab) }, { shadow: false, sw: hot ? 1.8 : 1.2 });
      var f = '';
      if (tomb.indexOf(i) >= 0) f += '<rect x="' + n(-hu) + '" y="18" width="' + n(2 * hu) + '" height="4" fill="' + INK + '"/>';
      f += '<rect x="' + n(-hu + 1.4) + '" y="5" width="' + n(2 * hu - 2.8) + '" height="6" rx="1" fill="#fffdf7" fill-opacity=".85"/>';
      g += '<g transform="' + onLeft(c[0], cy, hv) + '">' + f + '</g>';
      if (o.slips) {
        var sc = skip.length ? (sk ? '#e5534b' : '#8fd08a') : '#fffdf7';
        g += prism(c[0], cy - 8, Math.max(1.6, hu * .6), 4, 8, { top: '#fffdf7', side: sc }, { shadow: false, sw: 1 });
      }
      s += '<g' + (sk ? ' opacity=".4"' : '') + '>' + g + '</g>';
    }
    return wrapG('ido-bookletshelf', s, o);
  }
  G.bookletShelf = function (x, y) { return { x: x, y: y, a: 40, t: 36, hu: 30, hv: 10 }; };
  // end BookletShelf

  // begin FormPile
  // FormPile: a neat pile of paper forms on a small wooden table, square to the table. In this course: the memtable, new
  // writes that wait in memory in key order.
  // o: forms (0 to 8, default 4), hot (true: the top form is new: orange), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.formPile(x, y).
  function FormPile(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, m = o.forms == null ? 4 : Math.max(0, Math.min(8, o.forms));
    if (o.highlight) s += ring(x, y + 26, 30, 26);
    [[-18, 13], [-18, -13], [18, 13], [18, -13]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 22, 17, 4, WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) {
      var top = i === m - 1, t = y - 1.8 * (i + 1);
      s += prism(x, t, 13, 10, 1.8, { top: top && o.hot ? '#ffd2a8' : '#fffdf7', side: '#e2dac8' }, { shadow: false, sw: .9 });
      if (top) s += '<g transform="translate(' + P([x, t]) + ') matrix(1 .5 -1 .5 0 0)"><path d="M-8,-5 h12 M-8,-1.5 h9 M-8,2 h12 M-8,5.5 h7" stroke="#8a8590" stroke-width="1"' + NS + '/></g>';
    }
    return wrapG('ido-formpile', s, o);
  }
  G.formPile = function (x, y) { return { x: x, y: y, a: 30, t: 26, hu: 22, hv: 17 }; };
  // end FormPile

  // begin IndexBook
  // IndexBook: an open book on an upright wooden board, with its face along U. The narrow left page has lines and tabs,
  // the wide right page lists up to three entries in order. In this course: an index, the index at the back of a book:
  // each entry with the places where it occurs (a B+tree index, an inverted index).
  // o: rows (a list of up to three texts, 6 characters or fewer; a text that starts with '>' is a sub-entry, set in and
  //      lighter), hot (the index of the row that a read finds: a yellow band), bad (the index of a row that does not
  //      match: red text), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 54. Outline G.indexBook(x, y).
  function IndexBook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, hv = 3, h = 50, s = '', g = '', i, M = -14;
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 6, 9, 4, 'slab', { sdy: 3 });
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });
    g += '<path d="M' + n(-hu + 3) + ',4 Q' + n((M - hu) / 2) + ',2 ' + n(M - 1) + ',5 V' + n(h - 4) + ' Q' + n((M - hu) / 2) + ',' + n(h - 7) + ' ' + n(-hu + 3) + ',' + n(h - 4) + ' Z" fill="#fffdf7" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += '<path d="M' + n(hu - 3) + ',4 Q' + n((M + hu) / 2) + ',2 ' + n(M + 1) + ',5 V' + n(h - 4) + ' Q' + n((M + hu) / 2) + ',' + n(h - 7) + ' ' + n(hu - 3) + ',' + n(h - 4) + ' Z" fill="#fffdf7" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    for (i = 0; i < 5; i++) g += '<path d="M' + n(-hu + 8) + ',' + n(11 + i * 7) + ' H' + n(M - 5) + '" stroke="#c9c3cf" stroke-width="1.6" stroke-linecap="round"/>';
    ['#e58f6f', '#7aa6d8', '#8fc07a'].forEach(function (c, k) { g += '<rect x="' + n(-hu - 1) + '" y="' + n(8 + k * 12) + '" width="4" height="8" rx="1" fill="' + c + '" stroke="' + INK + '" stroke-width=".7"/>'; });
    var cx0 = (M + hu) / 2, wmax = hu - M - 8;
    (o.rows || []).slice(0, 3).forEach(function (t, k) {
      t = String(t); var sub = t.charAt(0) === '>', yy = 18 + k * 13.5;
      if (o.hot === k) g += '<rect x="' + n(M + 3) + '" y="' + n(yy - 10.5) + '" width="' + n(hu - M - 8) + '" height="13.5" rx="2" fill="#ffe27a"/>';
      g += txt(cx0 + (sub ? 3 : 0), yy, sub ? t.slice(1) : t, 12, { weight: sub ? 600 : 800, max: wmax - (sub ? 6 : 0), fill: o.bad === k ? '#c4302b' : (sub ? '#4b4652' : INK) });
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-indexbook', s, o);
  }
  G.indexBook = function (x, y) { return { x: x, y: y, a: 42, t: 54, parts: [{ hu: 40, hv: 3, t: 50 }, { z: 50, hu: 34, hv: 9, t: 4 }] }; };
  // end IndexBook

  // begin Cookbook
  // Cookbook: a thick book that lies on a low wooden stand, with a title on its cover, and paper slips that stick out
  // of its front edge at the pages that somebody opened. In this course: a table in its heap file; each slip is one
  // page that a read visits.
  // o: slips (0 to 8: the pages that a read opens), all (true: a red band along the full
  //    edge, a read of each page), mat (the cover colour), highlight, enter, dim.
  // (x, y) is the top-face centre of the cover; floor at y + 26. Outline G.cookbook(x, y).
  function Cookbook(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, cv = o.mat || '#c4564c', k = Math.max(0, Math.min(8, o.slips || 0));
    if (o.highlight) s += ring(x, y + 26, 32, 24);
    s += prism(x, y + 16, 26, 19, 10, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y + 13.5, 22, 16, 2.5, { top: cv, side: '#8f3a33' }, { shadow: false, sw: 1.2 });
    s += prism(x, y + 2.5, 21, 15, 11, PAPER, { shadow: false, sw: 1 });
    var e = '';
    for (i = 1; i < 5; i++) e += '<path d="M' + n(-21) + ',' + n(i * 2.2) + ' H21" stroke="#cfc6b2" stroke-width=".7"/>';
    if (o.all) e += '<rect x="-21" y="0.6" width="42" height="9.8" fill="#e5534b" fill-opacity=".55"/>';
    s += '<g transform="' + onLeft(x, y + 2.5, 15) + '">' + e + '</g>';
    for (i = 0; i < k; i++) {
      var u = -17 + i * (34 / Math.max(1, 7)), c = Q(x, y + 4, u, -15.5);
      s += '<path d="' + poly([[c[0] - 1.4, c[1] - .7], [c[0] + 1.4, c[1] + .7], [c[0] + 1.4, c[1] + 9.7], [c[0] - 1.4, c[1] + 8.3]]) + '" transform="translate(-2.4 4.2)" fill="#f39a4a" stroke="' + INK + '" stroke-width=".8"/>';
    }
    s += prism(x, y, 22, 16, 2.5, { top: cv, side: '#8f3a33' }, { shadow: false, sw: 1.3 });
    s += '<g transform="translate(' + P([x, y]) + ') matrix(1 .5 -1 .5 0 0)"><rect x="-12" y="-5" width="24" height="10" rx="1.5" fill="#fffdf7" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-8,-1.5 h16 M-8,1.8 h11" stroke="#8a8590" stroke-width="1.1"' + NS + '/></g>';
    return wrapG('ido-cookbook', s, o);
  }
  G.cookbook = function (x, y) { return { x: x, y: y, a: 40, t: 26, hu: 26, hv: 19 }; };
  // end Cookbook

  // begin Atlas
  // Atlas: an open road atlas on an upright wooden board, with its face along U: land, a lake, a motorway, main roads
  // and streets. In this course: a map index (an R-tree, GiST) and the layers of an HNSW graph.
  // o: grid (true: the squares of the pages), boxes (true: a region page, and a city page inside it: an R-tree node and its
  //      child), box (true: a small red search box), band (true: a red band across the full page: one run of a B+tree on
  //      (lat, lon)), pin (true: a dot at the place that a search wants), route (0 to 3: a green route on the motorway,
  //      then on the main road, then in the streets), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 54. Outline G.atlas(x, y).
  function Atlas(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 38, hv = 3, h = 50, s = '', g = '', i, r = o.route || 0;
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 6, 9, 4, 'slab', { sdy: 3 });
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });
    var X0 = -hu + 3, X1 = hu - 3, Y0 = 4, Y1 = h - 4;
    g += '<rect x="' + X0 + '" y="' + Y0 + '" width="' + (X1 - X0) + '" height="' + (Y1 - Y0) + '" fill="#eef4dc" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    g += '<path d="M' + n(X0) + ',' + n(Y1 - 12) + ' Q-24,' + n(Y1 - 16) + ' -16,' + n(Y1) + ' H' + n(X0) + ' Z" fill="#bfdcef"/>';
    if (o.grid) for (i = 1; i < 6; i++) g += '<path d="M' + n(X0 + i * (X1 - X0) / 6) + ',' + Y0 + ' V' + Y1 + '" stroke="#b9c4a6" stroke-width=".7"/>' + (i < 4 ? '<path d="M' + X0 + ',' + n(Y0 + i * (Y1 - Y0) / 4) + ' H' + X1 + '" stroke="#b9c4a6" stroke-width=".7"/>' : '');
    var streets = 'M10,30 H26 M14,24 V38 M20,26 V36 M10,34 H24', main = 'M-30,40 L-8,22 L12,30', moto = 'M-34,12 L-12,14 L10,10 L34,14';
    g += '<path d="' + streets + '" stroke="#9a9aa2" stroke-width="1" fill="none"/>';
    g += '<path d="' + main + '" stroke="#f2c75c" stroke-width="2.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
    g += '<path d="' + moto + '" stroke="#e58f6f" stroke-width="3.6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
    g += '<path d="M-14,14 L-8,22" stroke="#f2c75c" stroke-width="2.6" stroke-linecap="round"/>';
    if (o.band) g += '<rect x="' + X0 + '" y="25" width="' + (X1 - X0) + '" height="9" fill="#e5534b" fill-opacity=".28" stroke="#c4302b" stroke-width=".8" stroke-dasharray="2 1.6"/>';
    if (o.boxes) g += '<rect x="-4" y="16" width="34" height="26" fill="none" stroke="#3d6fb4" stroke-width="1.3" stroke-dasharray="3 2"/><rect x="8" y="22" width="16" height="16" fill="#3d6fb4" fill-opacity=".1" stroke="#3d6fb4" stroke-width="1.3"/>';
    if (r >= 1) g += '<path d="M-34,12 L-12,14" stroke="#3f9a57" stroke-width="2.2" fill="none" stroke-linecap="round"/>';
    if (r >= 2) g += '<path d="M-12,14 L-8,22 L12,30" stroke="#3f9a57" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
    if (r >= 3) g += '<path d="M12,30 H20 V34" stroke="#3f9a57" stroke-width="2.2" fill="none" stroke-linecap="round" stroke-linejoin="round"/>';
    if (o.box) g += '<rect x="14" y="26" width="10" height="10" fill="#e5534b" fill-opacity=".14" stroke="#c4302b" stroke-width="1.4"/>';
    if (o.pin || r >= 3) g += '<circle cx="20" cy="31" r="2.4" fill="#c4302b" stroke="' + INK + '" stroke-width=".8"/>';
    g += '<path d="M0,4 V' + Y1 + '" stroke="#8a8590" stroke-width=".8" stroke-dasharray="1.5 1.5"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-atlas', s, o);
  }
  G.atlas = function (x, y) { return { x: x, y: y, a: 40, t: 54, parts: [{ hu: 38, hv: 3, t: 50 }, { z: 50, hu: 32, hv: 9, t: 4 }] }; };
  // end Atlas

  // begin TearPad
  // TearPad: a tear-off pad of sheets on a small upright stand, with its face along U: one sheet for each hour, and the
  // hour on the top sheet. Torn sheets lie on the floor in front of it. In this course: the chunks of a time series, which
  // a program drops whole.
  // o: label (the top sheet, 5 characters or fewer, such as 09:00), sheets (1 to 24: the thickness of the pad), torn (0 to
  //    3: torn sheets on the floor), hot (true: the label is orange, the sheet that a query opens), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 44. Outline G.tearPad(x, y).
  function TearPad(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 21, k = Math.max(1, Math.min(24, o.sheets || 24)), hv = 1.5 + k * .28, h = 36, s = '', g = '', i;
    if (o.highlight) s += ring(x, y + h + 8, hu + 10, 16);
    s += prism(x, y + h, hu + 4, 9, 6, WOOD, { sdy: 3 });
    s += prism(x, y + 2, hu, hv, h - 2, PAPER, { shadow: false, sw: 1.1 });
    g += '<rect x="' + (-hu) + '" y="0" width="' + (2 * hu) + '" height="7" fill="#c4564c"/>';
    g += txt(0, 23, o.label == null ? '00:00' : o.label, 13, { weight: 800, max: 2 * hu - 5, fill: o.hot ? '#d4691f' : INK });
    g += '<path d="M' + (-hu + 5) + ',28 H' + (hu - 5) + '" stroke="#c9c3cf" stroke-width="1.4" stroke-linecap="round"/>';
    s += '<g transform="' + onLeft(x, y + 2, hv) + '">' + g + '</g>';
    for (i = 0; i < Math.min(3, o.torn || 0); i++) {
      var c = Q(x, y + h + 6, hu + 2 + i * 1.5, -hv - 12 + i * 8);
      s += '<path d="M' + P([c[0] - 4.5, c[1] - 1]) + ' l3,-3.5 l4,1 l2.5,3 l-2,3.2 l-4.5,.6 Z" fill="#fffdf7" stroke="' + INK + '" stroke-width=".9"/>';
    }
    return wrapG('ido-tearpad', s, o);
  }
  G.tearPad = function (x, y) { return { x: x, y: y, a: 27, t: 44, parts: [{ z: 2, hu: 21, hv: 8, t: 34 }, { z: 36, hu: 25, hv: 9, t: 6 }] }; };
  // end TearPad

  var SFZ_STORE05_CATALOG = [
    { name: 'BookletShelf', geo: 'bookletShelf', what: 'a low shelf with up to five bound booklets in a row, the newest at the front: the SSTables of an LSM tree (books, hot, skip, slips: a Bloom filter card on each, tomb)' },
    { name: 'FormPile', geo: 'formPile', what: 'a neat pile of paper forms on a small table: the memtable, new writes in key order in memory (forms: 0 to 8, hot)' },
    { name: 'IndexBook', geo: 'indexBook', what: 'an open book on an upright board with up to three entries on its right page: the index at the back of a book, an index (rows, hot, bad)' },
    { name: 'Cookbook', geo: 'cookbook', what: 'a thick book on a low stand, with slips at the pages that a read opens: a table in its heap file (slips: 0 to 8, all: each page, mat)' },
    { name: 'Atlas', geo: 'atlas', what: 'an open road atlas on an upright board: a map index, an R-tree, and the road layers of an HNSW graph (grid, boxes, box, band, pin, route: 0 to 3)' },
    { name: 'TearPad', geo: 'tearPad', what: 'a tear-off pad with one sheet for each hour: the chunks of a time series, dropped whole (label, sheets, torn: 0 to 3, hot)' }
  ];
  Object.assign(D, { BookletShelf: BookletShelf, FormPile: FormPile, IndexBook: IndexBook, Cookbook: Cookbook, Atlas: Atlas, TearPad: TearPad });
  SFZ_STORE05_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
