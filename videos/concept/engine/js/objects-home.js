/* A home, in the style of pro.js: a bedroom in the evening, a child in a bed, an armchair with a person, a book.
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };

  // a small table with a lamp
  function lampTable(x, y) {
    var p = Q(x, y, 0, 0, 24);
    return shadow(x, y, -9, 9, -8, 8) + box(x, y, -8, 8, -7, 7, 0, 22, { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }) + box(x, y, -9.5, 9.5, -8.5, 8.5, 22, 24, OAK) +
      '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1] - 14) + '" rx="26" ry="20" fill="#F2E7D3" fill-opacity=".55" filter="url(#soft)"/>' + line('M' + n(p[0]) + ',' + n(p[1]) + ' v-10', '#8792A8', 2) + '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="5" ry="2.4" fill="#8792A8"/>' +
      '<path d="M' + n(p[0] - 5) + ',' + n(p[1] - 24) + ' h10 l4.4,14 q-9.4,3.6 -18.8,0 Z" fill="#F3EADB" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '"/>';
  }
  // the bed along the back wall, and the child who sits in it. o.child: 0 = the bed alone; o.book: the closed book lies on the blanket
  K.KidBed = function (x, y, o) {
    var s = shadow(x, y, -44, 44, -15, 17), c = T.plum, h = Q(x, y, -25, 2, 21);
    s += box(x, y, -46, -42, -15, 17, 0, 44, OAK);
    s += box(x, y, -42, 42, -14, 16, 5, 14, { t: OAK.t, l: OAK.l, r: OAK.r }) + box(x, y, -42, 42, -14, 16, 14, 21, { t: '#FFFFFF', l: '#F1EEE8', r: '#DDD8CF' });
    s += box(x, y, -41, -33, -9, 12, 21, 36, { t: '#FFFFFF', l: '#F1EEE8', r: '#E4E9F2' });
    if (o.child !== 0) s += '<g transform="translate(' + n(h[0]) + ' ' + n(h[1]) + ') scale(.8)"><g transform="translate(0 37)">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'carry', top: '#D7A79B', topD: '#BE8A7D', hair: '#6B4A35', long: 1 }, o.who)) + '</g></g>';
    s += box(x, y, -17, 43, -15.5, 17.5, 11, 25, { t: c.t, l: c.m, r: c.d }) + face([Q(x, y, -17, -15.5, 25.2), Q(x, y, -8, -15.5, 25.2), Q(x, y, -8, 17.5, 25.2), Q(x, y, -17, 17.5, 25.2)], '#FFFFFF', { o: .4 });
    s += box(x, y, 43, 46, -15, 17, 0, 30, OAK);
    if (o.book) { h = Q(x, y, 10, 0, 25.4); s += '<g transform="translate(' + n(h[0]) + ' ' + n(h[1]) + ')">' + K.Book(0, 0, {}) + '</g>'; }
    return s;
  };
  // a closed book that lies flat
  K.Book = function (x, y) { return box(x, y, -9, 9, -7, 7, 0, 3.6, { t: '#2C4273', l: '#F7F5F1', r: '#DAD6CE' }) + face([Q(x, y, -5, -4, 3.8), Q(x, y, 5, -4, 3.8), Q(x, y, 5, 4, 3.8), Q(x, y, -5, 4, 3.8)], '#C9D3E6', { o: .3 }); };
  // an armchair and a person on it, who looks to the left. o.who: a Figure; o.book: 'open' on the knees; o.empty: the chair alone
  K.Armchair = function (x, y, o) {
    var c = T[o.tone || 'teal'], w = Object.assign({ sit: 1, pose: 'stand' }, o.who), pants = w.pants || '#36425C', pd = w.pantsD || '#2B3650';
    var s = shadow(x, y, -17, 17, -16, 16) + box(x, y, -16, 16, -13, 14, 3, 17, { t: c.t, l: c.m, r: c.d }) + box(x, y, -16, 16, 8, 15, 17, 54, { t: c.t, l: c.g, r: c.d }) + box(x, y, -18, -13, -13, 9, 3, 27, { t: c.t, l: c.m, r: c.d });
    if (!o.empty) {
      var f = line('M-3,-22 L13,-15 L13.6,4', pd, 6.6) + '<path d="M10.6,3.6 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/>';
      f += '<g transform="translate(-1 15)">' + K.Figure(0, 0, Object.assign({}, w, o.book ? { pose: 'type' } : {})) + '</g>';
      f += line('M1,-20 L17,-13 L17.6,7', pants, 6.8) + '<path d="M14.6,6.6 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/>';
      if (o.book) f += '<path d="M6,-24 L15,-30 L25,-26 L16,-19.4 Z" fill="#2C4273"/><path d="M7,-25 L15,-30.4 L15.8,-26 L16,-20.4 Z" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + P.lw(.8) + '"/><path d="M15,-30.4 L24,-26.8 L16,-20.4 Z" fill="#F7F5F1" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + P.lw(.8) + '"/>';
      s += '<g transform="translate(' + n(x) + ' ' + n(y - 2) + ') scale(-1 1)">' + f + '</g>';
    }
    return s + box(x, y, 13, 18, -13, 9, 3, 27, { t: c.t, l: c.m, r: c.d });
  };
  // the bedroom: a window with the moon, a picture, a rug, a table with a lamp. The bed stands along the back wall
  K.Bedroom = function (x, y, o) {
    var c = T.plum, U = 104, V = 66, H = 92, g, w, p = Q(x, y, -78, -32);
    g = r(-6, 14, 48, 40, '#3A4F7E', { s: 1, rx: 1 }) + '<path d="M22,22 A9,9 0 1 0 30,36 A8,8 0 0 1 22,22 Z" fill="#F3EADB"/><g fill="#C9D3E6"><circle cx="4" cy="22" r="1.1"/><circle cx="35" cy="22" r="1.1"/><circle cx="9" cy="42" r="1.1"/><circle cx="36" cy="46" r="1.1"/></g><path d="M18,14 V54" stroke="#F7F5F1" stroke-width="2"/>' + r(-8, 54, 52, 2.4, '#fff', { s: 1 }) + r(60, 18, 28, 22, '#fff', { s: 1 }) + '<path d="M63,37 l7,-9 l5,5 l4,-4 l6,8 Z" fill="#93AB90"/>';
    w = r(-44, 40, 62, 2.6, '#C0AD95', { s: 1 }) + [[-40, 13, '#8DA3C4'], [-35, 11, '#C07F6E'], [-30, 14, '#93AB90'], [-4, 9, '#A394B8']].map(function (b) { return r(b[0], 40 - b[1], 4.4, b[1], b[2], { s: 1, w: .6 }); }).join('') + '<circle cx="9" cy="34" r="6" fill="#E9DDCD" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.8) + '"/>';
    return P.room(x, y, U, V, H, c, g, w, [-40, 60, -52, 0]) + lampTable(p[0], p[1]);
  };
  P.lampTable = lampTable;
})();
