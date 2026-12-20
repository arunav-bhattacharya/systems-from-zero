/* ---- Systems from Zero · things for the lesson stage (the sql lessons sql-05 to sql-08) ----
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
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, CARD = { top: '#e9d3b0', side: '#c9a77a' }, PAPER = { top: '#fdfaf5', side: '#e7ddd0' };
  var PHOTO = { top: '#fbfbfa', side: '#dcdcd8' }, YELLOW = { top: '#ffe27a', side: '#e9c24f' }, BOOK = { top: '#e0523f', side: '#b83a2b' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  // the green floor mark of an active thing, the same as in library.js (the page gives it the accent)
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
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }
  function rect(a, b, w, h, fill, sw, op) { return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" fill="' + fill + '"' + (op ? ' fill-opacity="' + op + '"' : '') + (sw === 0 ? '' : ' stroke="' + INK + '" stroke-width="' + (sw || 1.1) + '"' + NS) + '/>'; }
  // a box on the floor (or z px over it), its middle at (u, v); `g` is drawn on its front face (a along U, z down from the top edge)
  function bx(x, F, u, v, z, hu, hv, h, mat, g, sw) { var c = Q(x, F, u, v, z + h); return prism(c[0], c[1], hu, hv, h, mat, { shadow: z === 0, sdy: 3, sw: sw || 1.4 }) + (g ? '<g transform="' + onLeft(c[0], c[1], hv) + '">' + g + '</g>' : ''); }
  var has = function (list, i) { return Array.isArray(list) ? list.indexOf(i) >= 0 : list === i; };

  // begin BankStatement
  // BankStatement: a printed bank statement on a wooden stand, with a blue band, a title and up to five lines; each line
  // has a text on the left (the date, the shop, the place) and a value on the right (an amount, a balance, a rank).
  // In this course: the rows of a query result, and the window of each row (sql-06, sql-07): a column that the bank
  // adds keeps each line. A grey sheet of paper covers the lines outside the frame, and a ruler marks the current line.
  // o: title (9 characters at most), rows (a list of 0 to 5 pairs [left, right]: left 8 characters, right 7 at most),
  //    hot (an index or a list: these lines are yellow), red (an index or a list: the text is red, a declined or a
  //    wrong line), cover (a list of indices: a grey sheet covers these lines), ruler (an index: a ruler lies under
  //    this line), highlight, enter, dim.
  // Its face is along U. (x, y) is the top edge; floor at y + 134. Outline G.bankStatement(x, y).
  var BS = { hu: 68, hv: 3, h: 128, foot: 6, line: 19, top: 28 };
  function BankStatement(o) {
    o = o || {}; var x = o.x, y = o.y, hu = BS.hu, hv = BS.hv, h = BS.h, F = y + h + BS.foot, s = '';
    if (o.highlight) s += ring(x, F, hu + 8, 18);
    s += bx(x, F, 0, 0, 0, hu - 8, 12, BS.foot, WOOD);                                 // the foot
    var rows = (o.rows || []).slice(0, 5), g = '', i;
    g += rect(-hu + 3, 3, 2 * hu - 6, h - 6, '#fffdf8', 1);                             // the paper
    g += rect(-hu + 3, 3, 2 * hu - 6, 20, '#a9c9ea', 1);                                // the blue band
    g += txt(0, 18, o.title == null ? 'Statement' : o.title, 14, { weight: 800, max: 2 * hu - 14 });
    for (i = 0; i < rows.length; i++) {
      var y0 = BS.top + i * BS.line, r = rows[i] || ['', ''], col = has(o.red, i) ? '#c4302b' : INK;
      if (has(o.hot, i)) g += rect(-hu + 4, y0, 2 * hu - 8, BS.line - 1, '#ffe08a', 0);
      if (i) g += '<path d="M' + n(-hu + 6) + ',' + n(y0 - .5) + ' H' + n(hu - 6) + '" stroke="' + INK + '" stroke-opacity=".18" stroke-width="1"/>';
      var wr = Math.min(hu - 4, String(r[1]).length ? (D.measure ? D.measure(String(r[1])) : String(r[1]).length * 6.3) * 14 / 10.5 : 0);
      g += txt(-hu + 7, y0 + 14.5, r[0], 14, { anchor: 'start', weight: 600, fill: col, max: 2 * hu - 20 - wr });
      g += txt(hu - 7, y0 + 14.5, r[1], 14, { anchor: 'end', weight: 800, fill: col, max: hu - 4 });
    }
    (o.cover || []).forEach(function (k) {                                               // the sheet over the lines outside the frame
      if (k < 0 || k > 4) return;
      g += rect(-hu + 1, BS.top + k * BS.line - 1, 2 * hu - 2, BS.line + 1, '#cdc6bb', 0, .97);
    });
    if ((o.cover || []).length) {
      var ks = o.cover.filter(function (k) { return k >= 0 && k <= 4; });
      if (ks.length) {
        var lo = Math.min.apply(null, ks), hi = Math.max.apply(null, ks);
        g += rect(-hu + 1, BS.top + lo * BS.line - 1, 2 * hu - 2, (hi - lo + 1) * BS.line + 1, 'none', 1.1);
      }
    }
    if (o.ruler != null && o.ruler >= 0 && o.ruler <= 4) {                               // the ruler under the current line
      var ry = BS.top + (o.ruler + 1) * BS.line - 2, t = '';
      for (i = 0; i < 12; i++) t += '<path d="M' + n(-hu + 2 + i * 12.2) + ',' + n(ry) + ' v' + (i % 2 ? 2.5 : 4) + '" stroke="' + INK + '" stroke-width="1"/>';
      g += rect(-hu - 3, ry, 2 * hu + 6, 6, '#ffd45e', 1.1) + t;
    }
    s += bx(x, F, 0, 0, BS.foot, hu, hv, h, PAPER, g, 1.3);
    return wrapG('ido-bankstatement', s, o);
  }
  G.bankStatement = function (x, y) { return { x: x, y: y, a: 72, t: BS.h + BS.foot, parts: [{ hu: BS.hu, hv: BS.hv, t: BS.h }, { z: BS.h, hu: BS.hu - 8, hv: 12, t: BS.foot }] }; };
  // end BankStatement

  // begin PhotoShoebox
  // PhotoShoebox: an open shoe box of printed photos that stand on their edge, sorted by date, the newest at the front
  // (the end along -V, down to the left). No photo has a number. In this course: the rows of a table in one sort
  // order, as an index keeps them, or the payments of one shop. A bookmark after one photo is a keyset cursor.
  // With receipts (a number: 0 to 9, or 0 to 14 when long), the box holds paper till receipts on their edge in place of
  // photos (sql-08: each receipt is a payment row, as in sql-04); read, bookmark and fresh work the same way.
  // o: photos (0 to 9, default 6), receipts, read (the first n photos from the front are blue: the photos that a count reads),
  //    bookmark (an index from the front: a red bookmark stands just behind that photo, taller than the photos), fresh (true: the front photo is new,
  //    with a green edge), label (a text on the front of the box, 6 characters at most), highlight, enter, dim.
  // The box is long along V. (x, y) is the top of the photos; floor at y + 44. Outline G.photoShoebox(x, y).
  var SB = { hu: 26, hv: 30, long: 56, h: 20, ph: 22 };
  function PhotoShoebox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = SB.hu, hv = o.long ? SB.long : SB.hv, F = y + SB.h + SB.ph + 2, s = '', k;
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    var rc = o.receipts != null, num = rc ? o.receipts : o.photos;
    var cnt = num == null ? 6 : Math.max(0, Math.min(o.long ? 14 : 9, num)), read = o.read || 0;
    // the box: the bottom and the back walls first, then the photos, then the front wall
    s += bx(x, F, 0, 0, 0, hu, hv, 3, CARD);
    s += bx(x, F, 0, hv - 2, 3, hu, 2, SB.h - 3, CARD);                                 // the back wall (along +V)
    s += bx(x, F, -hu + 2, 0, 3, 2, hv - 4, SB.h - 3, CARD);                            // the left wall (along -U)
    var step = cnt > 1 ? (2 * hv - 14) / (cnt - 1) : 0;
    for (k = cnt - 1; k >= 0; k--) {
      var v = -hv + 7 + k * step, blue = k < read, g = '';
      if (o.bookmark === k) s += bx(x, F, -hu + 12, v + Math.max(2, step / 2), 3, 6, 1, SB.h + SB.ph + 10, BOOK, '', 1.1);   // the bookmark, after photo k
      if (rc) {                                                                          // a till receipt: printed lines and a total
        g += rect(-hu + 4, 2, 2 * hu - 8, SB.h + SB.ph - 6, blue ? '#c9d9ef' : '#fdfaf5', 0);
        for (var li = 0; li < 4; li++) g += '<path d="M' + n(-hu + 9) + ',' + n(7 + li * 5) + ' h' + n(li % 2 ? 2 * hu - 26 : 2 * hu - 20) + '" stroke="' + (blue ? '#5f86b8' : '#8a8590') + '" stroke-width="1.2"/>';
        g += '<path d="M' + n(-hu + 9) + ',' + n(SB.h + SB.ph - 10) + ' h' + n(2 * hu - 18) + '" stroke="' + INK + '" stroke-width="1.8"/>';
      } else {
      g += rect(-hu + 6, 3, 2 * hu - 12, SB.h + SB.ph - 8, blue ? '#c9d9ef' : '#f2f6fb', 0);   // the picture
      g += '<path d="M' + n(-hu + 6) + ',' + n(SB.h + SB.ph - 8) + ' l' + n(hu * .6) + ',-9 l' + n(hu * .5) + ',6 l' + n(hu * .6) + ',-7 V' + n(SB.h + SB.ph - 5) + ' H' + n(-hu + 6) + ' Z" fill="' + (blue ? '#7fa6d6' : '#9fca7f') + '" stroke="none"/>';   // a hill
      g += '<circle cx="' + n(hu * .35) + '" cy="10" r="3" fill="' + (blue ? '#f3f7fc' : '#ffd45e') + '"/>';          // the sun
      }
      if (k === 0 && o.fresh) g += rect(-hu + 3, 1.5, 2 * hu - 6, SB.h + SB.ph - 4, 'none', 2.2).replace('stroke="' + INK + '"', 'stroke="#3f9a57"');
      s += bx(x, F, 0, v, 3, hu - 3, 1.1, SB.h + SB.ph - 4, rc ? PAPER : PHOTO, g, 1.1);
    }
    var lab = o.label ? txt(0, SB.h - 5, o.label, 13, { weight: 800, max: 2 * hu - 6 }) : '';
    s += bx(x, F, 0, -hv + 2, 3, hu, 2, SB.h - 3, CARD, lab ? '<g transform="translate(0,-3)">' + lab + '</g>' : '');   // the front wall (along -V)
    s += bx(x, F, hu - 2, 0, 3, 2, hv - 4, SB.h - 3, CARD);                             // the right wall (along +U)
    return wrapG('ido-photoshoebox', s, o);
  }
  // LongShoebox: the same box, longer along V, for many photos (photos: 0 to 14): all the rows of a big table in one order.
  // Outline G.longShoebox(x, y).
  function LongShoebox(o) { return PhotoShoebox(Object.assign({}, o, { long: true })); }
  G.longShoebox = function (x, y) { return { x: x, y: y, a: 40, t: SB.h + SB.ph + 2, parts: [{ hu: SB.hu, hv: SB.long, t: SB.h + SB.ph + 2 }] }; };
  G.photoShoebox = function (x, y) { return { x: x, y: y, a: 40, t: SB.h + SB.ph + 2, parts: [{ hu: SB.hu, hv: SB.hv, t: SB.h + SB.ph + 2 }] }; };
  // end PhotoShoebox

  // begin ReceiptPile
  // ReceiptPile: paper till receipts in a loose pile on a small wooden table. In this course: all the rows poured out
  // of their boxes for one big sort (sql-08, the window). o: receipts (0 to 5, default 5), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.receiptPile(x, y).
  function ReceiptPile(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, m = o.receipts == null ? 5 : Math.max(0, Math.min(5, o.receipts));
    var V = [[-3, 2, 14], [3, -3, -18], [-4, -4, 28], [4, 3, -8], [0, 0, 4]];
    if (o.highlight) s += ring(x, y + 26, 30, 26);
    [[-18, 13], [-18, -13], [18, 13], [18, -13]].forEach(function (q) { var k = Q(x, y + 4, q[0], q[1]); s += prism(k[0], k[1], 2.2, 2.2, 22, WOOD, { shadow: false, sw: 1.2 }); });
    s += prism(x, y, 22, 17, 4, WOOD, { sdy: 4, sw: 1.5 });
    for (i = 0; i < m; i++) {
      var c = Q(x, y - 1 - i * 1.6, V[i][0], V[i][1]);
      s += '<g transform="translate(' + P(c) + ') matrix(1 .5 -1 .5 0 0)"><g transform="rotate(' + V[i][2] + ')"><rect x="-6" y="-9" width="12" height="18" fill="#fdfaf5" stroke="' + INK + '" stroke-width=".9"' + NS + '/><path d="M-3.5,-5 h7 M-3.5,-2 h5 M-3.5,1 h7 M-3.5,5 h7" stroke="#8a8590" stroke-width=".9"' + NS + '/></g></g>';
    }
    return wrapG('ido-receiptpile', s, o);
  }
  G.receiptPile = function (x, y) { return { x: x, y: y, a: 34, t: 26, hu: 22, hv: 17 }; };
  // end ReceiptPile

  var SFZ_SQL05_CATALOG = [
    { name: 'BankStatement', geo: 'bankStatement', what: 'a printed bank statement on a stand, with a title and up to five lines of a text and a value: the rows of a result and the window of each row; a grey sheet covers the lines outside the frame, and a ruler marks the current line (title, rows, hot, red, cover, ruler)' },
    { name: 'PhotoShoebox', geo: 'photoShoebox', what: 'an open shoe box of printed photos on their edge, sorted by date, the newest at the front and no numbers on them: rows in one sort order (an index), and a bookmark after one photo is a keyset cursor (photos, receipts: paper receipts in place of photos, read, bookmark, fresh, label)' },
    { name: 'LongShoebox', geo: 'longShoebox', what: 'the same shoe box of photos, longer, with up to 14 photos: all the rows of a big table in one sort order (photos, receipts, read, bookmark, fresh, label)' },
    { name: 'ReceiptPile', geo: 'receiptPile', what: 'paper till receipts in a loose pile on a small table: all the rows poured out for one big sort (receipts: 0 to 5)' }
  ];
  Object.assign(D, { BankStatement: BankStatement, PhotoShoebox: PhotoShoebox, LongShoebox: LongShoebox, ReceiptPile: ReceiptPile });
  SFZ_SQL05_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
