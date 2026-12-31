/* iso-objects 607ed10616c5: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Printing at home and in a copy shop, in the style of pro.js. PRO.K:
   HomeDesk {}                    a small room at home: a window, a shelf with files, a rug, a table along the back wall
   OldPrinter {sheet, tone}       an old printer; sheet: 0 = no card, 'test' = a sheet with colour bars, 'clean', 'stripe', 'skew' = the card that comes out at the front
   CopyShop {}                    a copy shop: a wall with paper in many colours, a price board, a door, a counter
   ShopCopier {sheet}             a large copier that stands on the floor; sheet: 1 = clean cards in its tray
   CardPile {n, state}            a pile of n thick cards that lie flat; state: clean, stripe
   PRO.invite(x, y, w, state)     one invitation from the front (flat, w units wide): clean, stripe, skew, test
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var GREY = { t: '#E6E8EE', l: '#CDD2DD', r: '#B2B9C9' }, DARK = { t: '#7C88A2', l: '#66738F', r: '#525F7C' }, WHITE = { t: '#FFFFFF', l: '#F1EFEA', r: '#DDDAD2' };

  // what is on the card: a balloon, lines of text. In a box of 100 x 70
  function art(st) {
    if (st === 'test') return ['#8DA3C4', '#C07F6E', '#93AB90', '#46536E'].map(function (c, i) { return r(14 + i * 19, 14, 15, 28, c); }).join('') + line('M14,52 H86 M14,59 H60', '#A9B5CD', 2.4);
    var s = '<ellipse cx="24" cy="26" rx="10" ry="12" fill="#C07F6E"/><ellipse cx="38" cy="33" rx="8.5" ry="10" fill="#8DA3C4"/>' + line('M24,38 q-3,10 3,20 M38,43 q2,8 -6,15', '#8792A8', 1.4) + line('M56,20 H88', '#2C4273', 4) + line('M56,33 H84 M56,42 H88 M56,51 H74', '#A9B5CD', 2.4);
    return s;
  }
  // one invitation from the front, w units wide, its centre at x, y
  P.invite = function (x, y, w, st) {
    var f = w / 100, s = '<rect x="0" y="0" width="100" height="70" rx="3" fill="#fff" stroke="#B4BFD0" stroke-width="' + n(1.4 / f) + '"/>', a = art(st);
    if (st === 'skew') { a = 'inv' + (P.inviteId = (P.inviteId || 0) + 1); a = '<clipPath id="' + a + '"><rect x="1" y="1" width="98" height="68"/></clipPath><g clip-path="url(#' + a + ')">' + g('rotate(14 50 35) translate(14 10)', art(st)) + '</g>'; }
    if (st === 'stripe') a += r(0, 28, 100, 7, '#46536E', { o: .82 }) + r(0, 38, 100, 2.6, '#46536E', { o: .5 });
    return g('translate(' + n(x - w / 2) + ' ' + n(y - w * .35) + ') scale(' + n(f) + ')', s + a);
  };

  K.HomeDesk = function (x, y) {
    var U = 96, V = 58, H = 92, b, w, L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, leg = function (u, v) { return box(x, y, u, u + 3, v, v + 3, 0, 26, L); };
    b = P.glass(-70, 14, 46, 36, '#D5E4F0') + line('M-47,14 V50', '#fff', 1.8) + r(-72, 50, 50, 3, '#fff', { s: 1 }) + r(34, 38, 48, 2.6, '#C0AD95', { s: 1 }) + [[38, 15, '#8DA3C4'], [44, 13, '#C07F6E'], [50, 16, '#93AB90'], [66, 10, '#A394B8']].map(function (q) { return r(q[0], 38 - q[1], 5, q[1], q[2], { s: 1, w: .6 }); }).join('');
    w = r(-22, 20, 30, 24, '#fff', { s: 1 }) + '<path d="M-19,41 l8,-10 l6,6 l5,-5 l5,9 Z" fill="#93AB90"/>';
    return P.room(x, y, U, V, H, T.sage, b, w, [-30, 66, -46, 4]) + shadow(x, y, -20, 62, 22, 52) + leg(-20, 48) + leg(58, 48) + leg(-20, 24) + leg(58, 24) + box(x, y, -23, 64, 22, 53, 26, 29.5, OAK);
  };

  K.OldPrinter = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -25, 25, -17, 17), a, z;
    // the paper that waits at the back
    s += box(x, y, -14, 14, 11, 14, 14, 38, { t: '#C9D1DF', l: '#BFC8D8', r: '#A9B2C4' }) + face([Q(x, y, -11, 11, 20), Q(x, y, 11, 11, 20), Q(x, y, 11, 11, 44), Q(x, y, -11, 11, 44)], '#fff', { w: .8 });
    s += box(x, y, -24, 24, -16, 11, 0, 20, GREY) + box(x, y, -24, 24, -16, 4, 20, 23, { t: '#D5D9E3', l: '#C2C8D6', r: '#A9B2C4' });
    s += g(onU(x, y, -16, 20), r(-18, 9, 36, 7, '#46536E', { rx: 1 }) + '<circle cx="19" cy="4" r="1.7" fill="#C07F6E"/>' + r(-20, 2.4, 12, 3, '#A9B2C4', { rx: 1 }));
    s += box(x, y, -15, 15, -29, -16, 2.4, 4, { t: '#D5D9E3', l: '#B8C0CF', r: '#A0AABD' });
    if (o.sheet) {
      z = 5; a = function (u, v) { return Q(x, y, u, v, z); };
      s += face([a(-13, -34), a(13, -34), a(13, -16.5), a(-13, -16.5)], '#fff', { w: .9 });
      var m = function (u, v, c, w) { var p = a(u, v), q = a(u + w, v); return line('M' + n(p[0]) + ',' + n(p[1]) + ' L' + n(q[0]) + ',' + n(q[1]), c, 1.5); };
      if (o.sheet === 'test') s += [['#8DA3C4', -10], ['#C07F6E', -5], ['#93AB90', 0], ['#46536E', 5]].map(function (q) { return face([a(q[1], -30), a(q[1] + 3.6, -30), a(q[1] + 3.6, -21), a(q[1], -21)], q[0], { s: 0 }); }).join('');
      else s += m(-2, -30, '#2C4273', 11) + m(-2, -26.4, '#A9B5CD', 9) + m(-2, -23, '#A9B5CD', 11) + (function () { var p = a(-7.4, -26); return '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="3.6" ry="2.4" fill="#C07F6E"/>'; })();
      if (o.sheet === 'stripe') s += face([a(-13, -28), a(13, -28), a(13, -25.6), a(-13, -25.6)], '#46536E', { s: 0 });
    }
    return s;
  };

  K.CopyShop = function (x, y) {
    var U = 104, V = 62, H = 100, b = '', w, i, j, C = ['#8DA3C4', '#C07F6E', '#93AB90', '#E3D3BB', '#A394B8', '#C9D3E6'];
    for (i = 0; i < 3; i++) { b += r(-92, 34 + i * 20, 78, 2.6, '#C0AD95', { s: 1 }); for (j = 0; j < 6; j++) b += r(-90 + j * 13, 25 + i * 20, 10, 8.4, '#fff', { s: 1, w: .6 }) + r(-90 + j * 13, 30 + i * 20, 10, 3.4, C[(i * 2 + j) % 6]); }
    b += r(8, 18, 46, 34, '#2C4273', { s: 1, rx: 1.5 }) + line('M13,26 H34 M13,34 H30 M13,42 H36', '#C9D3E6', 2) + line('M43,26 H49 M43,34 H49 M43,42 H49', '#fff', 2);
    b += r(68, 30, 28, H - 30, '#C9B08F', { s: 1 }) + r(70.5, 32.5, 23, H - 32.5, '#D6E2F0', { s: 1, w: .8 }) + '<circle cx="74" cy="70" r="1.8" fill="#46536E"/>';
    w = P.glass(-40, 20, 70, 44, '#D5E4F0') + r(-42, 64, 74, 3, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.navy, b, w, null);
  };
  // the counter of the shop, a part of its own: a person can stand behind it
  K.ShopCounter = function (x, y) { return shadow(x, y, -34, 34, -9, 9) + box(x, y, -33, 33, -8, 9, 0, 30, { t: '#fff', l: '#C9D3E6', r: '#A9BAD4' }) + box(x, y, -35, 35, -10, 11, 30, 33, OAK); };

  K.ShopCopier = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -26, 34, -17, 17), p;
    s += box(x, y, -24, 24, -15, 15, 0, 44, WHITE) + box(x, y, -24, 24, -15, 15, 44, 47, DARK) + box(x, y, -20, 20, -13, 13, 47, 56, GREY) + box(x, y, -12, 14, -8, 10, 56, 60, WHITE);
    s += g(onU(x, y, -15, 44), r(-21, 21, 42, 9, '#E6E8EE', { s: 1, w: .7 }) + r(-21, 32, 42, 9, '#E6E8EE', { s: 1, w: .7 }) + r(-5, 24, 10, 2, '#8792A8', { rx: 1 }) + r(-5, 35, 10, 2, '#8792A8', { rx: 1 }) + r(-21, 5, 42, 11, '#46536E', { rx: 1 }));
    s += box(x, y, 24, 38, -11, 11, 26, 28, { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' });
    if (o.sheet) { s += box(x, y, 25, 37, -9, 9, 28, 32, WHITE); p = Q(x, y, 31, 0, 32.2); s += '<ellipse cx="' + n(p[0] - 2.4) + '" cy="' + n(p[1] + .8) + '" rx="3" ry="1.9" fill="#C07F6E"/>'; }
    // the screen
    p = Q(x, y, -14, -14, 58); return s + g('translate(' + n(p[0]) + ' ' + n(p[1]) + ')', '<g transform="matrix(1 .5 0 1 0 0)"><rect x="-9" y="-11.4" width="18" height="14" rx="2.4" fill="#2C4273" stroke="#1F2F55" stroke-width="' + lw(1) + '"/><rect x="-6.6" y="-9" width="13.2" height="9.2" rx="1.2" fill="#8DB6D8"/></g>');
  };

  K.CardPile = function (x, y, o) {
    o = o || {}; var h = (o.n || 6) * 1.5, a = function (u, v) { return Q(x, y, u, v, h + .2); }, p = a(-6, 0), i, s;
    s = shadow(x, y, -13, 13, -9, 9) + box(x, y, -13, 13, -9, 9, 0, h, WHITE);
    for (i = 1; i < (o.n || 6); i++) s += line('M' + P.seam(x, y - i * 1.5, 13, 9), '#AEB8CA', .6);
    s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="3.8" ry="2.5" fill="#C07F6E"/>';
    [[5, '#2C4273', 10], [1, '#A9B5CD', 8], [-3, '#A9B5CD', 10]].forEach(function (q) { var c = a(0, q[0]), d = a(q[2], q[0]); s += line('M' + n(c[0]) + ',' + n(c[1]) + ' L' + n(d[0]) + ',' + n(d[1]), q[1], 1.5); });
    return s;
  };
})();
