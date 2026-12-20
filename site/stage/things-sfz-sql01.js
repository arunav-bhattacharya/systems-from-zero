/* ---- Systems from Zero · things for the lesson stage (writer sql01: the lessons sql-01 to sql-04) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, PAPER = { top: '#fdfaf5', side: '#e7ddd0' };
  var CARD = { top: '#e9d3a8', side: '#c9a874' };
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

  // begin CoatRail
  // CoatRail: the coat rail of a cloakroom: a wooden frame with a top bar along U, on a low base, with up to four coats
  // on hangers. Each coat has a small paper ticket on its chest. In this course: the rows of the right table of a join (a
  // coat is a row, its ticket is the key), and with signs the buckets of a hash table (the coats hang by the last digit).
  // o: coats (a list of 4 at most; each item is a colour name of navy | red | green | camel | grey | plum, or
  //      [colour, state] with state 'smudge' (the ticket is a grey blot: a NULL key), 'mark' (a red dot on the ticket:
  //      the coat that the beat names), or 'gap' (an empty hanger)), default 3 coats,
  //    signs (a list of 2 or 3 short texts, 2 characters at most: cards on the top bar that split the rail into parts),
  //    highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge of the bar; floor at y + 62. Outline G.coatRail(x, y).
  function CoatRail(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, F = y + 62, s = '', g = '', i;
    var coats = (o.coats || ['navy', 'red', 'camel']).slice(0, 4), signs = (o.signs || []).slice(0, 3);
    if (o.highlight) s += ring(x, F, hu + 8, 17);
    s += prism(x, F - 4, hu + 2, 9, 4, 'slab', { sdy: 3, sw: 1.2 });                    // the base
    var post = function (u) { var c = Q(x, y, u, 0); return prism(c[0], c[1], 2.2, 2.2, 58, WOOD, { shadow: false, sw: 1.1 }); };
    s += post(-hu + 2);                                                                    // the back post (left)
    // the coats, drawn on the face plane: local a along U (from -hu to hu), z down from the top of the bar
    var step = coats.length > 1 ? Math.min(17, (2 * hu - 18) / (coats.length - 1)) : 0, a0 = -step * (coats.length - 1) / 2;
    for (i = 0; i < coats.length; i++) {
      var it = Array.isArray(coats[i]) ? coats[i] : [coats[i]], a = a0 + i * step, col = COAT[it[0]] || COAT.navy, st = it[1];
      g += '<path d="M' + n(a) + ',3 v3 M' + n(a - 6) + ',9.5 L' + n(a) + ',5.6 L' + n(a + 6) + ',9.5" fill="none" stroke="' + INK + '" stroke-width="1.2" stroke-linecap="round"' + NS + '/>';   // the hanger
      if (st === 'gap') continue;
      g += '<path d="M' + n(a - 6.5) + ',9 q6.5,-3.4 13,0 l2.2,30 h-17.4 z" fill="' + col + '" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/>';   // the coat
      g += '<path d="M' + n(a) + ',9.4 v29.6 M' + n(a - 3.2) + ',8.6 l3.2,6 l3.2,-6" fill="none" stroke="' + INK + '" stroke-width=".9" stroke-opacity=".7"' + NS + '/>';
      var tk = st === 'smudge' ? '#9b9aa3' : '#fdfaf5';
      g += '<rect x="' + n(a + 1.2) + '" y="18" width="5.4" height="7" rx=".8" fill="' + tk + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';   // the ticket
      if (st === 'smudge') g += '<path d="M' + n(a + 2) + ',20.5 q1.4,-1.6 2.6,0 t2,.4 M' + n(a + 2) + ',23 q1.2,1.2 2.8,-.2" stroke="#55545e" stroke-width="1.1" fill="none"/>';
      else g += '<path d="M' + n(a + 2.4) + ',20.6 h3 M' + n(a + 2.4) + ',22.8 h2" stroke="#6f6873" stroke-width="1"/>';
      if (st === 'mark') g += '<circle cx="' + n(a + 3.9) + '" cy="15.6" r="1.9" fill="#e5534b"/>';
    }
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    s += post(hu - 2);                                                                     // the front post (right)
    s += prism(x, y, hu, 2.2, 3.6, WOOD, { shadow: false, sw: 1.2 });                     // the top bar
    if (signs.length) {                                                                    // cards that split the rail
      var k = signs.length, w = 2 * hu / k, h2 = '';
      for (i = 0; i < k; i++) {
        var cx = -hu + w * (i + .5);
        h2 += '<rect x="' + n(cx - 8) + '" y="-15" width="16" height="13" rx="1.5" fill="#fff3c4" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
        h2 += txt(cx, -4.6, signs[i], 12.6, { weight: 800, max: 14 });
        if (i > 0) h2 += '<path d="M' + n(-hu + w * i) + ',0 v40" stroke="#c9952c" stroke-width="1.6" stroke-dasharray="3 2.4"/>';
      }
      s += '<g transform="' + onLeft(x, y, 0) + '">' + h2 + '</g>';
    }
    return wrapG('ido-coatrail', s, o);
  }
  G.coatRail = function (x, y) { return { x: x, y: y, a: 40, t: 62, hu: 36, hv: 9 }; };
  // end CoatRail

  // begin ReceiptEnvelope
  // ReceiptEnvelope: a large paper envelope that stands upright on a small wooden foot, with its face along U, the flap
  // open at the top, receipts that stick out of it, and a total written on its front. In this course: not used by a lesson
  // now (the envelope means NULL in sql-01, so sql-04 uses LabelTray); kept for a later lesson.
  // o: total (a short text, 6 characters at most; none: the front is blank), receipts (0 to 3 that stick out, default
  //    2), copy (true: one more receipt, red, a photocopy that a join made), bad (true: the total is red), empty (true:
  //    a flat empty envelope, a group with no rows), highlight, enter, dim.
  // (x, y) is the top edge of the envelope; floor at y + 46. Outline G.receiptEnvelope(x, y).
  function ReceiptEnvelope(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, h = 36, F = y + 46, s = '', g = '', i;
    var k = o.empty ? 0 : Math.max(0, Math.min(3, o.receipts == null ? 2 : o.receipts));
    if (o.highlight) s += ring(x, F, hu + 7, 15);
    s += prism(x, F - 4, hu - 4, 8, 4, 'slab', { sdy: 3, sw: 1.2 });                      // the foot
    // the receipts behind the front, then the front
    var R = [[-14, -9], [1, -12], [14, -8]];
    for (i = 0; i < k; i++) g += '<rect x="' + n(R[i][0] - 5) + '" y="' + n(6 + R[i][1]) + '" width="10" height="20" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1"' + NS + '/><path d="M' + n(R[i][0] - 3) + ',' + n(9 + R[i][1]) + ' h6 M' + n(R[i][0] - 3) + ',' + n(12 + R[i][1]) + ' h4" stroke="#8a8590" stroke-width="1"/>';
    if (o.copy) g += '<rect x="-2" y="-12" width="10" height="20" fill="#fde0dc" stroke="#c4302b" stroke-width="1.2"' + NS + '/><path d="M0,-9 h6 M0,-6 h4" stroke="#c4302b" stroke-width="1"/>';
    var top = o.empty ? 12 : 6;
    g += '<path d="M' + n(-hu + 2) + ',' + top + ' H' + n(hu - 2) + ' V' + (h + 2) + ' H' + n(-hu + 2) + ' Z" fill="#ecd9b4" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"' + NS + '/>';   // the front
    g += '<path d="M' + n(-hu + 2) + ',' + top + ' L0,' + (top + 12) + ' L' + n(hu - 2) + ',' + top + '" fill="#e2cb9f" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"' + NS + '/>';   // the fold of the flap
    if (o.total != null && o.total !== '') g += '<rect x="' + n(-hu + 6) + '" y="' + (top + 14) + '" width="' + n(2 * hu - 12) + '" height="15" rx="1.5" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".9"' + NS + '/>' + txt(0, top + 25.6, o.total, 12.6, { weight: 800, max: 2 * hu - 14, fill: o.bad ? '#c4302b' : INK });
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    return wrapG('ido-receiptenvelope', s, o);
  }
  G.receiptEnvelope = function (x, y) { return { x: x, y: y, a: 37, t: 46, hu: 34, hv: 8 }; };
  // end ReceiptEnvelope

  // begin Shoebox
  // Shoebox: an open cardboard shoebox full of paper receipts, with its lid on the floor behind it. In this course: the
  // rows of a table before GROUP BY (each receipt is a row).
  // o: fill (0 to 3: how full the box is, default 3), highlight, enter, dim.
  // (x, y) is the top-face centre of the box; floor at y + 20. Outline G.shoebox(x, y).
  function Shoebox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 25, hv = 15, h = 20, s = '', i, k = Math.max(0, Math.min(3, o.fill == null ? 3 : o.fill));
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    var b = Q(x, y, 0, hv + 10, -h + 3);
    s += prism(b[0], b[1], hu + 1, 5, 3, CARD, { sw: 1.1 });                               // the lid, flat on the floor behind
    s += prism(x, y, hu, hv, h, CARD, { sdy: 4 });                                        // the box
    s += '<g transform="' + onTop(x, y) + '"><rect x="' + (-hu + 2.5) + '" y="' + (-hv + 2.5) + '" width="' + (2 * hu - 5) + '" height="' + (2 * hv - 5) + '" fill="#7a5a33"/></g>';   // the inside
    var slips = [[-12, -4, 18], [-1, 5, -12], [10, -3, 24], [-15, 6, -20], [4, -6, 8], [14, 6, -6], [-6, 0, 30], [7, 2, -28]];
    var m = [0, 3, 6, 8][k];
    for (i = 0; i < m; i++) {
      var q = slips[i], c = Q(x, y, q[0], q[1], 3.2 - (i % 3) * .6);
      s += '<g transform="translate(' + P(c) + ') ' + onTop(0, 0).replace('matrix', 'matrix') + '"><g transform="rotate(' + q[2] + ')"><rect x="-6" y="-4" width="12" height="8" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-4,-1.6 h7 M-4,1 h5" stroke="#8a8590" stroke-width=".9"/></g></g>';
    }
    return wrapG('ido-shoebox', s, o);
  }
  G.shoebox = function (x, y) { return { x: x, y: y, a: 30, t: 20, hu: 25, hv: 15 }; };
  // end Shoebox

  // begin LabelTray
  // LabelTray: a shallow wooden desk tray with paper receipts that lie in it, and a label card that stands on its front
  // edge with a total written on it. In this course: one group of GROUP BY (the tray of one shop: the shop is the key),
  // and the total on the label is the aggregate.
  // o: total (a short text, 6 characters at most; none: the label is blank), receipts (0 to 3, default 2), copy (true:
  //    one more receipt, red, a photocopy that a join made), bad (true: the total is red), highlight, enter, dim.
  // (x, y) is the top edge of the label; floor at y + 15. Outline G.labelTray(x, y).
  function LabelTray(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 14, h = 8, s = '', g = '', i;
    var k = Math.max(0, Math.min(3, o.receipts == null ? 2 : o.receipts)), ty = y + 14 - hv / 2;
    if (o.highlight) s += ring(x, ty + h, hu + 7, hv + 7);
    s += prism(x, ty, hu, hv, h, WOOD, { sdy: 4 });                                        // the tray
    s += '<g transform="' + onTop(x, ty) + '"><rect x="' + (-hu + 3) + '" y="' + (-hv + 3) + '" width="' + (2 * hu - 6) + '" height="' + (2 * hv - 6) + '" fill="#c99a5e"/></g>';   // the inside
    var slips = [[-14, 4, 14], [0, 2, -10], [14, 4, 20]];
    var slip = function (q, red) {
      var c = Q(x, ty, q[0], q[1], .8), f = red ? '#fde0dc' : '#fdfaf5', st = red ? '#c4302b' : INK;
      return '<g transform="translate(' + P(c) + ') ' + onTop(0, 0) + '"><g transform="rotate(' + q[2] + ')"><rect x="-7" y="-4.5" width="14" height="9" fill="' + f + '" stroke="' + st + '" stroke-width="' + (red ? 1.2 : .9) + '"' + NS + '/><path d="M-5,-1.6 h8 M-5,1.2 h6" stroke="' + (red ? '#c4302b' : '#8a8590') + '" stroke-width=".9"/></g></g>';
    };
    for (i = 0; i < k; i++) s += slip(slips[i], false);
    if (o.copy) s += slip([6, 7, -24], true);
    // the label card, upright on the front edge (the face along U)
    g += '<path d="M' + n(-hu + 3) + ',-14 H' + n(hu - 3) + ' V3 H' + n(-hu + 3) + ' Z" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"' + NS + '/>';
    if (o.total != null && o.total !== '') g += txt(0, -1.6, o.total, 12.6, { weight: 800, max: 2 * hu - 9, fill: o.bad ? '#c4302b' : INK });
    s += '<g transform="' + onLeft(x, ty, hv) + '">' + g + '</g>';
    return wrapG('ido-labeltray', s, o);
  }
  G.labelTray = function (x, y) { return { x: x, y: y, a: 36, t: 30, hu: 34, hv: 14 }; };
  // end LabelTray

  var SFZ_SQL01_CATALOG = [
    { name: 'CoatRail', geo: 'coatRail', what: 'the coat rail of a cloakroom with up to four coats on hangers, each with a ticket: the rows of the right table of a join, and with signs the buckets of a hash table (coats: colour or [colour, smudge | mark | gap], signs)' },
    { name: 'ReceiptEnvelope', geo: 'receiptEnvelope', what: 'a large paper envelope on a foot with receipts in it and a total on its front: one group of GROUP BY and its aggregate (total, receipts: 0 to 3, copy: a red photocopy, bad, empty)' },
    { name: 'LabelTray', geo: 'labelTray', what: 'a shallow desk tray with receipts in it and a label card on its front edge with a total: one group of GROUP BY (the shop is the key) and its aggregate (total, receipts: 0 to 3, copy: a red photocopy, bad)' },
    { name: 'Shoebox', geo: 'shoebox', what: 'an open shoebox full of paper receipts, the lid behind it: the rows of a table before GROUP BY (fill: 0 to 3)' }
  ];
  Object.assign(D, { CoatRail: CoatRail, ReceiptEnvelope: ReceiptEnvelope, LabelTray: LabelTray, Shoebox: Shoebox });
  SFZ_SQL01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
