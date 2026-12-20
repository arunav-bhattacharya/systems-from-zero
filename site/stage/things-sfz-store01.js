/* ---- Systems from Zero · things for the lesson stage (writer store01: store-01 to store-04) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, PAPER = { top: '#fdfaf5', side: '#e7ddd0' };
  var CONCRETE = { top: '#e3e0da', side: '#bdb8ae' }, BOARD = { top: '#3d4a63', side: '#2b3548' };
  // the left face (front, along U) of a prism at (x, y): local (a along U, z down from the top edge)
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  // the top face of a prism at (x, y): local (a along U, b along V)
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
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
  var CAR = { blue: { top: '#a9c9ea', side: '#5d8fc7' }, red: { top: '#f0a39b', side: '#c4554d' }, green: { top: '#a8d3a0', side: '#4f8a5b' },
    orange: { top: '#f6c48f', side: '#d98a3d' }, plum: { top: '#c9a8d6', side: '#7a4f86' }, grey: { top: '#d6d6d6', side: '#9a9a9a' } };

  // a small car that stands nose-in across a bay: its body is long along V. (c) is the middle of its floor.
  function car(c, mat, gone) {
    var m = gone ? CAR.grey : (CAR[mat] || CAR.blue), s = '';
    var b = [c[0], c[1] - 7];
    s += prism(b[0], b[1], 5.5, 10, 6, m, { shadow: true, sdy: 2, sw: 1.2 });          // the body
    var r = Q(b[0], b[1], 0, -1, 4);
    s += prism(r[0], r[1], 4.6, 5.6, 4, m, { shadow: false, sw: 1.1 });                // the cabin
    var w = Q(r[0], r[1], 0, 0);
    s += '<path d="' + poly([Q(w[0], w[1], -4.6, -5.6), Q(w[0], w[1], 4.6, -5.6), Q(w[0], w[1], 4.6, -5.6, -3), Q(w[0], w[1], -4.6, -5.6, -3)]) + '" fill="#d9ecf7" stroke="' + INK + '" stroke-width=".8"/>';
    if (gone) {                                                                       // a red cross on the roof: marked deleted
      var t = Q(r[0], r[1], 0, 0);
      s += '<path d="M' + P([t[0] - 4, t[1] - 2]) + ' L' + P([t[0] + 4, t[1] + 2]) + ' M' + P([t[0] - 4, t[1] + 2]) + ' L' + P([t[0] + 4, t[1] - 2]) + '" stroke="#c4302b" stroke-width="2" stroke-linecap="round"/>';
    }
    return s;
  }

  // begin ParkLevel
  // ParkLevel: one level of a car park: a long concrete floor along U with four bays at its far end and a dark board
  // with four lines at its near end. Each line has a number and the colour of the car that it points at. The board
  // grows from the near end and the cars park from the far end, so the free floor is one gap in the middle. In this
  // course: a slotted page (the board is the slot array, a car is a row, the free floor is the free space), or with no
  // board a yard for the values that do not fit on a level (TOAST).
  // o: board (a list of up to 4 lines; a line is 'n colour', such as '4 orange': the number n and a patch of the colour
  //      of the car; '!n' is a red line with no car, a free slot; '' leaves a line blank; false: no board),
  //    cars (a list of up to 4, the far bay first: a colour name of blue | red | green | orange | plum | grey, '' for an
  //      empty bay, or 'x' + colour for a car that is marked deleted, grey with a red cross), highlight, enter, dim.
  // It is drawn 1.8 times the size of the numbers here (half lengths 90 and 29 px, the board 108 px high).
  // Its long side is along U. (x, y) is the middle of the floor top; floor at y + 7. Outline G.parkLevel(x, y).
  function parkDraw(o) {
    var x = o.x, y = o.y, hu = 50, hv = 16, s = '', i;
    var F = y + 4, cars = (o.cars || ['blue', 'red', 'green']).slice(0, 4), lines = o.board === false ? null : (o.board || []).slice(0, 4);
    if (o.highlight) s += ring(x, F, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, 4, CONCRETE, { sdy: 3, sw: 1.3 });                        // the floor
    var bays = '';                                                                    // the white lines of the four bays, at the far end
    for (i = 0; i <= 4; i++) { var a = hu - 2 - i * 14; bays += '<path d="M' + n(a) + ',' + n(-hv + 2) + ' V' + n(hv - 4) + '" stroke="#fff" stroke-width="1.6"/>'; }
    bays += '<path d="M' + n(hu - 58) + ',' + n(hv - 4) + ' H' + n(hu - 2) + '" stroke="#fff" stroke-width="1.6"/>';
    s += '<g transform="' + onTop(x, y) + '">' + bays + '</g>';
    if (lines) {                                                                      // the board at the near end, its face along U
      var bc = Q(x, y, -hu + 17, -hv + 4, 60), g = '';
      s += prism(bc[0], bc[1], 16, 2, 60, BOARD, { shadow: false, sw: 1.3 });
      for (i = 0; i < 4; i++) {
        var t = lines[i] == null ? '' : String(lines[i]), red = t.charAt(0) === '!', parts = (red ? t.slice(1) : t).split(' ');
        var yy = 4 + i * 13.6;
        g += '<rect x="-14" y="' + n(yy) + '" width="28" height="12" rx="1.4" fill="' + (red ? '#f4c7c3' : '#fdfaf5') + '" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';
        if (parts[0]) g += txt(-6.5, yy + 10, parts[0], 12, { weight: 800, fill: red ? '#c4302b' : INK });
        if (parts[1]) g += '<rect x="1" y="' + n(yy + 2.5) + '" width="10.5" height="7" rx="1.5" fill="' + (CAR[parts[1]] || CAR.blue).side + '" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';
      }
      s += '<g transform="' + onLeft(bc[0], bc[1], 2) + '">' + g + '</g>';
    }
    for (i = 0; i < cars.length; i++) {                                               // the cars, from the far bay
      var c = cars[i]; if (!c) continue;
      var gone = c.charAt(0) === 'x';
      s += car(Q(x, F - 4, hu - 9 - i * 14, -1), gone ? c.slice(1) : c, gone);
    }
    return s;
  }
  var PK = 1.8;   // the level is drawn 1.8 times the size of the yard, so its board can be read
  function ParkLevel(o) {
    o = o || {};
    return wrapG('ido-parklevel', '<g transform="translate(' + n(o.x) + ' ' + n(o.y) + ') scale(' + PK + ') translate(' + n(-o.x) + ' ' + n(-o.y) + ')">' + parkDraw(o) + '</g>', o);
  }
  // ParkYard: the same floor at the size of the first drawing, with no board: a yard for the values that do not fit on
  // a level (TOAST). o: cars (as ParkLevel), highlight, enter, dim. (x, y) is the middle of the floor top; floor at y + 4.
  function ParkYard(o) {
    o = Object.assign({}, o || {}, { board: false });
    return wrapG('ido-parkyard', parkDraw(o), o);
  }
  G.parkYard = function (x, y) { return { x: x, y: y, a: 66, t: 4, hu: 50, hv: 16 }; };
  G.parkLevel = function (x, y) { return { x: x, y: y, a: 119, t: 7, hu: 90, hv: 29, parts: [{ hu: 90, hv: 29, t: 7 }, { u: -59, v: -22, z: -108, hu: 29, hv: 4, t: 108 }] }; };
  // end ParkLevel


  // begin BookDesk
  // BookDesk: a long wooden desk with four places for open books, and a small corner tray at its near end. Each book has
  // an upright white label card with its number, up to five yellow paper tabs on its near side, maybe a hand on it, and maybe a red
  // pencil on it. A red arrow at the front edge shows the place where the round of the tabs is now. In this course: the
  // buffer pool of a database (a place is a frame, a book is a page, a hand is a pin, a tab is one credit of the usage
  // count, the pencil marks a dirty page, the arrow is the clock hand, the corner is the ring buffer of a big scan).
  // o: books (a list of 4, the near place first; each item is null for an empty place, or {n: a label of 3 characters
  //      at most, tabs: 0 to 5, pin: true for a hand on it, dirty: true for a red pencil, bad: true for a red label}),
  //    hand (0 to 3: the place at the red arrow; none: no arrow), corner (0 to 3: books in the corner tray),
  //    highlight, enter, dim.
  // It is drawn 1.5 times the size of the numbers below. Its long side is along U. (x, y) is the middle of the desk top;
  // floor at y + 34. Outline G.bookDesk(x, y).
  var BK = 1.5, SKIN = '#e0ac80';
  var BOOKC = [{ top: '#cbbae6', side: '#8f74c2' }, { top: '#a9c9ea', side: '#5d8fc7' }, { top: '#b3d79f', side: '#6f9f5c' }, { top: '#f6c48f', side: '#d98a3d' }];
  function deskDraw(o) {
    var x = o.x, y = o.y, hu = 70, hv = 18, s = '', i, k;
    var places = [-30, -2, 26, 54], books = (o.books || []).slice(0, 4);
    if (o.highlight) s += ring(x, y + 23, hu + 7, hv + 7);
    [[-hu + 4, -hv + 4], [-hu + 4, hv - 4], [hu - 4, -hv + 4], [hu - 4, hv - 4]].forEach(function (q) {   // the legs
      var c = Q(x, y, q[0], q[1], -3); s += prism(c[0], c[1], 2, 2, 20, WOOD, { shadow: true, sdy: 2, sw: 1.1 });
    });
    s += prism(x, y, hu, hv, 3, WOOD, { shadow: false, sw: 1.4 });                     // the desk top
    var top = '';
    for (k = 0; k < 4; k++) top += '<rect x="' + n(places[k] - 12) + '" y="' + n(-14) + '" width="24" height="28" rx="2" fill="none" stroke="#b98d55" stroke-width="1" stroke-dasharray="2.5 2"/>';
    if (o.hand != null && o.hand >= 0 && o.hand < 4) {                                // the red arrow of the round, at the front edge
      var a = places[o.hand];
      top += '<path d="M' + n(a - 4.5) + ',' + n(-hv + 1) + ' L' + n(a + 4.5) + ',' + n(-hv + 1) + ' L' + n(a) + ',' + n(-hv + 7) + ' Z" fill="#e5534b" stroke="' + INK + '" stroke-width=".8"/>';
    }
    s += '<g transform="' + onTop(x, y) + '">' + top + '</g>';
    var cn = Math.max(0, Math.min(3, o.corner || 0));                                  // the corner tray, at the near end
    var tc = Q(x, y, -58, 0, 3);
    s += prism(tc[0], tc[1], 8, 12, 3, { top: '#d9d4cc', side: '#aaa398' }, { shadow: false, sw: 1.1 });
    for (k = 0; k < cn; k++) { var bc = Q(tc[0], tc[1], 0, 0, 2.2 + k * 2.6); s += prism(bc[0], bc[1], 6, 9, 2.4, { top: '#efe7da', side: '#cbbfae' }, { shadow: false, sw: .9 }); }
    for (i = 0; i < 4; i++) {
      var b = books[i]; if (!b) continue;
      var c = Q(x, y, places[i], 0, 5), m = BOOKC[i % 4];
      s += prism(c[0], c[1], 10, 12, 5, m, { shadow: true, sdy: 2, sw: 1.2 });          // the book
      for (k = 0; k < Math.max(0, Math.min(5, b.tabs || 0)); k++) {                     // the paper tabs, on its near side
        var t = Q(c[0], c[1], -10.6, -9 + k * 4, 6); s += prism(t[0], t[1], .7, 1.2, 6, { top: '#ffe27a', side: '#e9c24f' }, { shadow: false, sw: .7 });
      }
      var g = '<path d="M-10,0 H10" stroke="' + INK + '" stroke-opacity=".35" stroke-width=".9"/>';   // the spine fold
      if (b.dirty) g += '<path d="M2,-9 L9,-3" stroke="#c4302b" stroke-width="2.4" stroke-linecap="round"/><path d="M8.2,-3.7 L9.6,-2.5" stroke="' + INK + '" stroke-width="2.4" stroke-linecap="round"/>';
      if (b.pin) g += '<ellipse cx="0" cy="-6" rx="5.5" ry="3.6" fill="' + SKIN + '" stroke="' + INK + '" stroke-width=".9"/><path d="M-1,-9.6 L-1,-12.5 L3,-12.5 L3,-9.4" fill="#5d8fc7" stroke="' + INK + '" stroke-width=".9"/>';
      s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
      var lc = Q(c[0], c[1], 1, 9, 15);                                                // the label card, upright at the back edge
      s += prism(lc[0], lc[1], 8.5, .8, 15, PAPER, { shadow: false, sw: .9 });
      if (b.n != null) s += '<g transform="' + onLeft(lc[0], lc[1], .8) + '">' + (b.bad ? '<rect x="-8.5" y="0" width="17" height="15" fill="#f4c7c3"/>' : '') + txt(0, 12, b.n, 12, { weight: 800, max: 16, fill: b.bad ? '#c4302b' : INK }) + '</g>';
      s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    }
    return s;
  }
  function BookDesk(o) {
    o = o || {};
    return wrapG('ido-bookdesk', '<g transform="translate(' + n(o.x) + ' ' + n(o.y) + ') scale(' + BK + ') translate(' + n(-o.x) + ' ' + n(-o.y) + ')">' + deskDraw(o) + '</g>', o);
  }
  G.bookDesk = function (x, y) { return { x: x, y: y, a: 132, t: 34, hu: 105, hv: 27 }; };
  // end BookDesk

  // begin BookTable
  // BookTable: a small square table by a door, with a pile of books on it. In this course: the page cache of the kernel,
  // the books that were fetched from the shelf a short time ago. o: books (0 to 3, default 2), highlight, enter, dim.
  // (x, y) is the middle of the table top; floor at y + 18. Outline G.bookTable(x, y).
  function BookTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', k, nb = o.books == null ? 2 : Math.max(0, Math.min(3, o.books));
    if (o.highlight) s += ring(x, y + 18, 22, 22);
    [[-11, -11], [-11, 11], [11, -11], [11, 11]].forEach(function (q) { var c = Q(x, y, q[0], q[1], -3); s += prism(c[0], c[1], 1.8, 1.8, 15, WOOD, { shadow: true, sdy: 2, sw: 1.1 }); });
    s += prism(x, y, 14, 14, 3, WOOD, { shadow: false, sw: 1.3 });
    for (k = 0; k < nb; k++) { var c = Q(x, y, k % 2 ? 1 : -1, 0, 3 + k * 4.4 + 4.4); s += prism(c[0], c[1], 8, 10, 4.4, BOOKC[(k + 1) % 4], { shadow: false, sw: 1 }); }
    return wrapG('ido-booktable', s, o);
  }
  G.bookTable = function (x, y) { return { x: x, y: y, a: 28, t: 18, hu: 14, hv: 14 }; };
  // end BookTable

  var SFZ_STORE01_CATALOG = [
    { name: 'BookDesk', geo: 'bookDesk', what: 'a long desk with four places for books with labels, paper tabs, a hand or a red pencil, a red arrow and a corner tray: the buffer pool (a place is a frame, a hand a pin, a tab a usage credit, the pencil a dirty page, the arrow the clock hand, the corner the ring buffer) (books, hand, corner)' },
    { name: 'BookTable', geo: 'bookTable', what: 'a small table with a pile of books: the page cache of the kernel, books fetched from the shelf a short time ago (books)' },
    { name: 'ParkYard', geo: 'parkYard', what: 'a small car park floor with four bays and no board: a yard for what does not fit on a level, such as the TOAST table (cars)' },
    { name: 'ParkLevel', geo: 'parkLevel', what: 'one level of a car park: four bays at the far end and a board with four lines (a number and the colour of a car) at the near end: a slotted page, the board is the slot array and a car is a row (board, cars)' }
  ];
  Object.assign(D, { ParkLevel: ParkLevel, ParkYard: ParkYard, BookDesk: BookDesk, BookTable: BookTable });
  SFZ_STORE01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
