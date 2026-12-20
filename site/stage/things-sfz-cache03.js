/* ---- Systems from Zero · things for the lesson stage (writer cache03: the lessons cache-03 to cache-06) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, DARK = { top: '#b98a57', side: '#9c7046' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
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
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }
  var COAT = { navy: '#3f4f78', red: '#c4554d', green: '#4f8a5b', camel: '#c39257', grey: '#7d7f8c', plum: '#7a4f86' };
  var COLS = ['navy', 'red', 'camel', 'green', 'plum', 'grey'];
  var col = function (c) { return COAT[c] || c || COAT.navy; };
  var at = function (x, y, u, v, z) { return Q(x, y, u, v, z); };

  // begin CoatChair
  // CoatChair: a wooden chair of a cloakroom with a small pile of folded coats on its seat. In this course: a listpack,
  // a few small entries packed one after another in one block (the clerk looks through the pile from the top).
  // o: coats (0 to 5, or a list of colour names of navy | red | green | camel | grey | plum; default 3), mark (true: a red
  //    dot on the top coat), highlight, enter, dim.
  // (x, y) is the top-face centre of the seat; the back rises 24 over the seat at the back edge; floor at y + 20.
  // Outline G.coatChair(x, y).
  function CoatChair(o) {
    o = o || {}; var x = o.x, y = o.y, hs = 13, F = y + 20, s = '', i, c;
    var coats = o.coats == null ? 3 : o.coats;
    if (typeof coats === 'number') { var k = Math.max(0, Math.min(5, coats)); coats = COLS.slice(0, k); }
    coats = coats.slice(0, 5);
    if (o.highlight) s += ring(x, F, hs + 9, hs + 9);
    var leg = function (u, v, h) { c = at(x, y, u, v, 0); return prism(c[0], c[1] + 3, 1.6, 1.6, h - 3, DARK, { shadow: false, sw: 1 }); };
    s += leg(-hs + 2, hs - 2, 20) + leg(hs - 2, hs - 2, 20) + leg(-hs + 2, -hs + 2, 20);   // the legs at the back and the left
    c = at(x, y, 0, hs - 1.6, 26); s += prism(c[0], c[1], hs, 1.6, 26, WOOD, { shadow: false, sw: 1.2 });   // the back, at the back edge
    c = at(x, y, 0, hs - 1.6, 20);
    s += '<path d="' + poly([at(x, y, -hs + 4, hs - 3.2, 19), at(x, y, hs - 4, hs - 3.2, 19), at(x, y, hs - 4, hs - 3.2, 14), at(x, y, -hs + 4, hs - 3.2, 14)]) + '" fill="#c99a63" stroke="' + INK + '" stroke-width=".9" stroke-opacity=".6"/>';
    s += prism(x, y, hs, hs, 3, WOOD, { shadow: true, sdy: 17, sw: 1.3 });                 // the seat
    s += leg(hs - 2, -hs + 2, 20);                                                          // the front leg
    for (i = 0; i < coats.length; i++) {                                                    // the pile, from the bottom
      var du = (i % 2 ? 1.2 : -1.2), dv = (i % 3 === 1 ? -1 : .8), z = 3.4 * i;
      c = at(x, y, du, dv, z + 3.4);
      s += prism(c[0], c[1], 10.5, 9.5, 3.4, { top: col(coats[i]), side: col(coats[i]) }, { shadow: false, sw: 1.1 });
      var a = at(x, y, du - 10.5, dv - 4, z + 3.4), b = at(x, y, du - 3, dv - 4, z + 3.4);
      s += '<path d="M' + P(a) + ' L' + P(b) + '" stroke="#fff" stroke-opacity=".35" stroke-width="1.1"/>';
    }
    if (coats.length) {                                                                     // a ticket on the top coat
      var tz = 3.4 * coats.length + .1, tu = coats.length % 2 ? -1.2 : 1.2;
      s += '<path d="' + poly([at(x, y, tu + 2, -4, tz), at(x, y, tu + 7, -4, tz), at(x, y, tu + 7, 1, tz), at(x, y, tu + 2, 1, tz)]) + '" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".9"/>';
      if (o.mark) { c = at(x, y, tu + 4.5, -1.5, tz); s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="1.9" fill="#e5534b"/>'; }
    }
    return wrapG('ido-coatchair', s, o);
  }
  G.coatChair = function (x, y) { return { x: x, y: y, a: 27, t: 20, parts: [{ hu: 13, hv: 13, t: 20 }, { v: 11.4, z: -26, hu: 13, hv: 1.6, t: 26 }] }; };
  // end CoatChair

  // begin SlipDesk
  // SlipDesk: a small reading desk along U with places for books, each place a book or empty. In this course: the
  // memory of Redis, where a book is a key; a slip in a book is its TTL (the return-by slip), a tab is the visited bit.
  // o: places (2 to 5, default 4), books (a list, one item for each place: null for an empty place, a colour name of
  //    navy | red | green | camel | grey | plum, or [colour, state] with state 'slip' (a white return-by slip),
  //    'late' (a red slip: the time is up), 'tab' (an orange paper tab), 'mark' (a red dot on the cover)),
  //    sign (a short text on a card at the front edge, 6 characters at most), bad (true: the sign is red),
  //    highlight, enter, dim.
  // It is drawn 1.2 times the size of the numbers below. (x, y) is the top-face centre of the desk top (hu 40, hv 15);
  // floor at y + 31. Outline G.slipDesk(x, y).
  function SlipDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, hv = 15, F = y + 26, s = '', i, c;
    var k = Math.max(2, Math.min(5, o.places || 4)), books = o.books || ['navy', 'red', null, 'green'];
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    var leg = function (u, v) { c = at(x, y, u, v, 0); return prism(c[0], c[1] + 3, 2, 2, 23, DARK, { shadow: false, sw: 1 }); };
    s += leg(-hu + 3, hv - 3) + leg(hu - 3, hv - 3) + leg(-hu + 3, -hv + 3);
    s += prism(x, y, hu, hv, 3.5, WOOD, { shadow: true, sdy: 22.5, sw: 1.3 });            // the top
    s += leg(hu - 3, -hv + 3);
    var w = 2 * hu / k, late = '';
    for (i = 0; i < k; i++) {
      var cu = -hu + w * (i + .5), it = books[i];
      // the place: a thin outline on the top
      s += '<path d="' + poly([at(x, y, cu - w / 2 + 2, -hv + 3), at(x, y, cu + w / 2 - 2, -hv + 3), at(x, y, cu + w / 2 - 2, hv - 3), at(x, y, cu - w / 2 + 2, hv - 3)]) + '" fill="none" stroke="#b58d5c" stroke-width="1" stroke-dasharray="2.4 2"/>';
      if (it == null) continue;
      it = Array.isArray(it) ? it : [it];
      var bu = Math.min(7.5, w / 2 - 3.5), bc = col(it[0]), st = it[1];
      c = at(x, y, cu, 0, 4.2);
      s += prism(c[0], c[1], bu, 9.5, 4.2, { top: bc, side: bc }, { shadow: false, sw: 1.1 });   // a closed book
      s += '<path d="M' + P(at(x, y, cu - bu, -9.5, 4.3)) + ' L' + P(at(x, y, cu + bu, -9.5, 4.3)) + '" stroke="#fdfaf5" stroke-width="1.3" stroke-opacity=".8"/>';
      if (st === 'slip' || st === 'late') {                                                 // a slip that stands up from the book
        var sc = st === 'late' ? '#e5534b' : '#fdfaf5';
        s += '<path d="' + poly([at(x, y, cu - 3, 4, 4.2), at(x, y, cu + 3, 4, 4.2), at(x, y, cu + 3, 4, 15), at(x, y, cu - 3, 4, 15)]) + '" fill="' + sc + '" stroke="' + INK + '" stroke-width="1"/>';
        s += '<path d="M' + P(at(x, y, cu - 1.6, 4, 12)) + ' L' + P(at(x, y, cu + 1.8, 4, 12)) + ' M' + P(at(x, y, cu - 1.6, 4, 9.6)) + ' L' + P(at(x, y, cu + 1, 4, 9.6)) + '" stroke="' + (st === 'late' ? '#fff' : '#6f6873') + '" stroke-width="1"/>';
      }
      if (st === 'tab') s += '<path d="' + poly([at(x, y, cu + bu - 1, 1, 4.2), at(x, y, cu + bu - 1, 6, 4.2), at(x, y, cu + bu - 1, 6, 12), at(x, y, cu + bu - 1, 1, 12)]) + '" fill="#f29a3a" stroke="' + INK + '" stroke-width="1"/>';
      if (st === 'mark') { c = at(x, y, cu, -2, 4.4); late += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="2.2" fill="#e5534b" stroke="' + INK + '" stroke-width=".8"/>'; }
    }
    s += late;
    if (o.sign != null && o.sign !== '') {                                                  // a card on the front edge
      var g = '<rect x="-24" y="-1.5" width="48" height="16" rx="1.5" fill="' + (o.bad ? '#fde0dc' : '#fff3c4') + '" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      g += txt(0, 11, o.sign, 12.6, { weight: 800, max: 44, fill: o.bad ? '#c4302b' : INK });
      s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    }
    return wrapG('ido-slipdesk', '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + SD + ') translate(' + n(-x) + ' ' + n(-y) + ')">' + s + '</g>', o);
  }
  var SD = 1.2;
  G.slipDesk = function (x, y) { return { x: x, y: y - 5, a: 66, t: 36, hu: 48, hv: 18 }; };
  // end SlipDesk

  // begin PegBoard
  // PegBoard: a wooden board that stands upright on a foot, with its face along U, and two rows of eight holes. A peg
  // stands in some holes. In this course: a bitmap, one place for each small number, and a peg is a bit that is 1.
  // o: on (a list of hole numbers, 0 to 15, the back row first; default [2, 7, 9]), mark (a hole number with a red
  //    ring), title (a text on the top strip, 8 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 46. Outline G.pegBoard(x, y).
  function PegBoard(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 32, hv = 2.5, h = 42, s = '', i;
    var on = o.on || [2, 7, 9], g = '';
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 6, 8, 4, 'slab', { sdy: 3 });                                // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                         // the board
    if (o.title) g += '<rect x="' + n(-hu + 4) + '" y="2.5" width="' + n(2 * hu - 8) + '" height="14" rx="1.5" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".9"' + NS + '/>' + txt(0, 13.6, o.title, 12.6, { weight: 800, max: 2 * hu - 12 });
    for (i = 0; i < 16; i++) {
      var r = Math.floor(i / 8), a = -hu + 7 + (i % 8) * ((2 * hu - 14) / 7), z = (o.title ? 27 : 16) + r * 11;
      g += '<circle cx="' + n(a) + '" cy="' + n(z) + '" r="2.2" fill="#7a5a36"/>';
      if (on.indexOf(i) >= 0) g += '<rect x="' + n(a - 2.4) + '" y="' + n(z - 7) + '" width="4.8" height="7.6" rx="1.6" fill="#f29a3a" stroke="' + INK + '" stroke-width="1"' + NS + '/><circle cx="' + n(a) + '" cy="' + n(z - 6.6) + '" r="2.6" fill="#f6b55e" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      if (o.mark === i) g += '<circle cx="' + n(a) + '" cy="' + n(z - 2) + '" r="5.4" fill="none" stroke="#e5534b" stroke-width="1.8"/>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-pegboard', s, o);
  }
  G.pegBoard = function (x, y) { return { x: x, y: y, a: 35, t: 46, parts: [{ hu: 32, hv: 2.5, t: 42 }, { z: 42, hu: 26, hv: 8, t: 4 }] }; };
  // end PegBoard

  // begin CoinSlate
  // CoinSlate: a small chalk slate that stands upright on a foot, with its face along U and one large chalk number, and
  // a big coin that lies on the foot in front of it. In this course: the longest run of tails that a visitor of the fair
  // tells you, one register of a HyperLogLog. With cells, the slate is cut into small squares: many registers.
  // o: run (the chalk text, 4 characters at most; default '10'), coin ('heads' | 'tails' | 'none'; default 'tails'),
  //    cells (true: a grid of small squares, each with a short chalk line), highlight, enter, dim.
  // (x, y) is the top-face centre of the slate; floor at y + 44. Outline G.coinSlate(x, y).
  function CoinSlate(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 22, hv = 2.5, h = 40, s = '', g = '', i, c;
    if (o.highlight) s += ring(x, y + h + 4, hu + 10, 17);
    s += prism(x, y + h, hu, 11, 4, 'slab', { sdy: 3 });                                    // the foot
    s += prism(x, y, hu, hv, h, DARK, { shadow: false, sw: 1.4 });                          // the frame
    g += '<rect x="' + n(-hu + 3.5) + '" y="3.5" width="' + n(2 * hu - 7) + '" height="' + n(h - 7) + '" rx="1" fill="#33463c" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    if (o.cells) {
      for (i = 0; i < 12; i++) {
        var cx = -hu + 6 + (i % 4) * 9.2, cy = 6.5 + Math.floor(i / 4) * 10.6;
        g += '<rect x="' + n(cx) + '" y="' + n(cy) + '" width="8" height="9.2" fill="none" stroke="#d8e2dc" stroke-opacity=".55" stroke-width=".8"/>';
        g += '<path d="M' + n(cx + 2) + ',' + n(cy + 4.6 + (i * 7 % 3) - 1) + ' h' + n(2 + (i * 5 % 4)) + '" stroke="#f4f1e8" stroke-width="1.3" stroke-linecap="round"/>';
      }
    } else g += txt(0, 27, o.run == null ? '10' : o.run, 17, { weight: 700, max: 2 * hu - 10, fill: '#f4f1e8' });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.coin !== 'none') {                                                                 // the coin, flat on the foot, in front
      c = at(x, y, 0, -6.5, -h);
      s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] + 1.4) + '" rx="9.6" ry="5.2" fill="#b8892c" stroke="' + INK + '" stroke-width="1.1"/>';
      s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="9.6" ry="5.2" fill="#f2c94c" stroke="' + INK + '" stroke-width="1.1"/>';
      s += (o.coin || 'tails') === 'heads'
        ? '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="4.6" ry="2.5" fill="none" stroke="#7a5a12" stroke-width="1.2"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - .4) + '" r="1.3" fill="#7a5a12"/>'
        : '<path d="M' + n(c[0] - 4) + ',' + n(c[1] - 1.4) + ' h8 M' + n(c[0]) + ',' + n(c[1] - 1.4) + ' v3.4" stroke="#7a5a12" stroke-width="1.4" stroke-linecap="round"/>';
    }
    return wrapG('ido-coinslate', s, o);
  }
  G.coinSlate = function (x, y) { return { x: x, y: y, a: 25, t: 44, parts: [{ hu: 22, hv: 2.5, t: 40 }, { z: 40, hu: 22, hv: 11, t: 4 }] }; };
  // end CoinSlate

  // begin FairMap
  // FairMap: a paper map of a fair that lies on a low table, cut into four by three cells, with paths and pins. In this
  // course: a geo index; points in one small cell share the first bits of their score.
  // o: pins (a list of [col, row] cells, col 0 to 3 from the left, row 0 to 2 from the back; default four pins),
  //    near ([col, row]: that cell and its neighbours are tinted, the cells that a search reads), mark ([col, row]: the
  //    pin there is red), highlight, enter, dim.
  // (x, y) is the top-face centre of the table (hu 34, hv 26); floor at y + 16. Outline G.fairMap(x, y).
  function FairMap(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 26, s = '', g = '', i, c;
    var pins = o.pins || [[0, 0], [1, 1], [2, 1], [3, 2]];
    if (o.highlight) s += ring(x, y + 16, hu + 8, hv + 8);
    var leg = function (u, v) { c = at(x, y, u, v, 0); return prism(c[0], c[1] + 3, 2, 2, 13, DARK, { shadow: false, sw: 1 }); };
    s += leg(-hu + 3, hv - 3) + leg(hu - 3, hv - 3) + leg(-hu + 3, -hv + 3);
    s += prism(x, y, hu, hv, 3, WOOD, { shadow: true, sdy: 13, sw: 1.3 });
    s += leg(hu - 3, -hv + 3);
    // the map, on the top: local a along U (-hu+3 to hu-3, the columns), b along V (the rows, the back row at +b)
    var A = hu - 4, B = hv - 4, cw = 2 * A / 4, ch = 2 * B / 3;
    g += '<rect x="' + n(-A) + '" y="' + n(-B) + '" width="' + n(2 * A) + '" height="' + n(2 * B) + '" fill="#e6f1d8" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    if (o.near) for (var cc = o.near[0] - 1; cc <= o.near[0] + 1; cc++) for (var rr = o.near[1] - 1; rr <= o.near[1] + 1; rr++) {
      if (cc < 0 || cc > 3 || rr < 0 || rr > 2) continue;
      g += '<rect x="' + n(-A + cc * cw) + '" y="' + n(B - (rr + 1) * ch) + '" width="' + n(cw) + '" height="' + n(ch) + '" fill="' + (cc === o.near[0] && rr === o.near[1] ? '#f6c66b' : '#fbe3ad') + '"/>';
    }
    g += '<path d="M' + n(-A) + ',' + n(-B / 3) + ' C' + n(-A / 2) + ',' + n(-B) + ' ' + n(A / 3) + ',' + n(B / 2) + ' ' + n(A) + ',' + n(B / 4) + '" fill="none" stroke="#c9b48a" stroke-width="2.4"/>';
    for (i = 1; i < 4; i++) g += '<path d="M' + n(-A + i * cw) + ',' + n(-B) + ' V' + n(B) + '" stroke="#7d9a6b" stroke-width=".9" stroke-dasharray="2.4 2"/>';
    for (i = 1; i < 3; i++) g += '<path d="M' + n(-A) + ',' + n(-B + i * ch) + ' H' + n(A) + '" stroke="#7d9a6b" stroke-width=".9" stroke-dasharray="2.4 2"/>';
    c = at(x, y, 0, 0, 0.1); s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    pins.forEach(function (p, k) {                                                          // the pins stand up from the map
      var pu = -A + (p[0] + .5) * cw + (k % 2 ? 2 : -2), pv = B - (p[1] + .5) * ch, red = o.mark && o.mark[0] === p[0] && o.mark[1] === p[1];
      var b = at(x, y, pu, pv, 0.2), t = at(x, y, pu, pv, 9);
      s += '<path d="M' + P(b) + ' L' + P(t) + '" stroke="' + INK + '" stroke-width="1.2"/>';
      s += '<circle cx="' + n(t[0]) + '" cy="' + n(t[1]) + '" r="3" fill="' + (red ? '#e5534b' : '#3f6fb5') + '" stroke="' + INK + '" stroke-width="1"/>';
    });
    return wrapG('ido-fairmap', s, o);
  }
  G.fairMap = function (x, y) { return { x: x, y: y - 6, a: 60, t: 22, hu: 34, hv: 26 }; };
  // end FairMap

  var SFZ_CACHE03_CATALOG = [
    { name: 'CoatChair', geo: 'coatChair', what: 'a cloakroom chair with a small pile of folded coats on its seat: a listpack, a few small entries packed in one block (coats: 0 to 5 or colours, mark)' },
    { name: 'SlipDesk', geo: 'slipDesk', what: 'a small reading desk with places for closed books: the memory of Redis, a book is a key, a slip is its TTL, a tab is the visited bit (places, books: colour or [colour, slip | late | tab | mark], sign, bad)' },
    { name: 'PegBoard', geo: 'pegBoard', what: 'an upright board with two rows of eight holes and pegs in some of them: a bitmap, a peg is a bit that is 1 (on, mark, title)' },
    { name: 'CoinSlate', geo: 'coinSlate', what: 'a chalk slate with one number and a big coin in front: the longest run of tails, a register of a HyperLogLog (run, coin: heads | tails | none, cells)' },
    { name: 'FairMap', geo: 'fairMap', what: 'a paper map of a fair on a low table, cut into cells, with pins: a geo index, nearby points share a cell (pins, near, mark)' }
  ];
  Object.assign(D, { CoatChair: CoatChair, SlipDesk: SlipDesk, PegBoard: PegBoard, CoinSlate: CoinSlate, FairMap: FairMap });
  SFZ_CACHE03_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
