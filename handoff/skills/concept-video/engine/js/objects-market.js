/* iso-objects 28bd9316f830: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A supermarket, in the style of pro.js: a room with a shelf for baking and a shelf for soap, each with its aisle number, and a person with a shopping basket.
   Loaded after objects-kitchen.js. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL;
  var U = 118, V = 76, H = 100, STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' }, LV = [6, 30, 54];
  var shade = function (c, f) { return '#' + [1, 3, 5].map(function (i) { return ('0' + Math.round(parseInt(c.slice(i, i + 2), 16) * f).toString(16)).slice(-2); }).join(''); }, tone = function (c) { return { t: c, l: shade(c, .95), r: shade(c, .84) }; };
  // the goods: [width, depth, height, colour of the pack, colour of its band]
  var G = { flour: [9, 8, 17, '#EFE6D6', '#C0AD95'], yeast: [8, 7, 11, '#E3D3C0', '#A08A6A'], powder: [8, 7, 14, '#E3C6BD', '#A85F50'], sugar: [9, 8, 15, '#E6ECF6', '#8DA3C4'], salt: [8, 7, 14, '#F4F1EB', '#8792A8'], soap: [7, 6, 17, '#BFD3E0', '#5B86A0'], wash: [10, 7, 15, '#D9CDE4', '#8E78A8'], shampoo: [6, 6, 16, '#C6DAD8', '#5E8F8B'], dog: [10, 8, 18, '#E0C9A8', '#8A5F47'], cat: [9, 7, 13, '#CDD8C6', '#667F64'] };
  P.GOODS = G;
  function pack(x, y, u, v, z, g, along) {
    var a = G[g], w = a[0], d = a[1], h = a[2], b = r(-w / 2, h * .34, w, h * .3, a[4], {});
    return along === 'v' ? box(x, y, u - d / 2, u + d / 2, v - w / 2, v + w / 2, z, z + h, tone(a[3])) + '<g transform="' + onV(x, y, u + d / 2, z + h) + ' translate(' + n(v) + ' 0)">' + b + '</g>' : box(x, y, u - w / 2, u + w / 2, v - d / 2, v + d / 2, z, z + h, tone(a[3])) + '<g transform="' + onU(x, y, v - d / 2, z + h) + ' translate(' + n(u) + ' 0)">' + b + '</g>';
  }
  function sign(w, y, t) { return r(w - 17, y, 34, 20, '#FFFFFF', { s: 1, rx: 2 }) + '<text x="' + w + '" y="' + (y + 16) + '" text-anchor="middle" style="font:700 17px Nunito" fill="#2C4273">' + t + '</text>'; }
  // a shelf along the back wall (u) or along the left wall (v). rows: for each board, from the bottom, the goods from the left to the right
  function shelfU(x, y, u0, u1, rows) { var s = box(x, y, u0, u1, 71, 74, 0, 78, STEEL); LV.forEach(function (z, j) { s += box(x, y, u0, u1, 56, 74, z - 2.4, z, STEEL); var L = rows[j], st = (u1 - u0) / L.length; L.forEach(function (g, i) { s += pack(x, y, u0 + st * (i + .5), 63, z, g); }); }); return s + box(x, y, u0 - 2, u0, 56, 74, 0, 78, STEEL) + box(x, y, u1, u1 + 2, 56, 74, 0, 78, STEEL); }
  function shelfV(x, y, v0, v1, rows) { var s = box(x, y, -115, -112, v0, v1, 0, 78, STEEL) + box(x, y, -115, -97, v1, v1 + 2, 0, 78, STEEL); LV.forEach(function (z, j) { s += box(x, y, -115, -97, v0, v1, z - 2.4, z, STEEL); var L = rows[j], st = (v1 - v0) / L.length; for (var i = L.length - 1; i >= 0; i--) s += pack(x, y, -104, v0 + st * (i + .5), z, L[i], 'v'); }); return s + box(x, y, -115, -97, v0 - 2, v0, 0, 78, STEEL); }
  var rep = function (g, k) { var a = [], i; for (i = 0; i < k; i++) a.push(g); return a; };
  // o.other: another supermarket, with food for animals in aisle 4
  K.Market = function (x, y, o) {
    o = o || {}; var B = o.other, g = sign(28, 2, '4'), w = sign(8, 2, '7'), s = P.room(x, y, U, V, H, T[o.tone || (B ? 'brick' : 'blue')], g, w, null);
    s += shelfU(x, y, -46, 102, B ? [rep('dog', 11), rep('cat', 6).concat(rep('dog', 6)), rep('dog', 5).concat(rep('cat', 7))] : [rep('flour', 5).concat(rep('yeast', 4), rep('powder', 4)), rep('flour', 4).concat(rep('yeast', 5), rep('powder', 5)), rep('sugar', 5).concat(rep('salt', 8))]);
    return s + shelfV(x, y, -62, 46, B ? [rep('flour', 9), rep('yeast', 11), rep('sugar', 9)] : [rep('wash', 9), rep('soap', 11), rep('shampoo', 13)]);
  };
  // the light behind the front of one shelf: o.side 'u' (aisle 4) or 'v' (aisle 7)
  K.ShelfShade = function (x, y, o) { return o && o.side === 'v' ? '<g transform="' + onV(x, y, -97, 82) + '">' + r(-66, 0, 116, 82, '#2C4273', { rx: 3 }) + '</g>' : '<g transform="' + onU(x, y, 56, 82) + '">' + r(-50, 0, 156, 82, '#2C4273', { rx: 3 }) + '</g>'; };
  // a person with a shopping basket on the arm. The options are those of Figure
  K.Buyer = function (x, y, o) {
    o = o || {}; var b = '<path d="M9.4,-42 q7,-13 14,0" fill="none" stroke="#5A6884" stroke-width="1.6"/>' + (o.full ? r(11, -50, 5, 9, '#EFE6D6', { s: 1, w: .7 }) + r(16.5, -48, 5, 7, '#E3C6BD', { s: 1, w: .7 }) : '') + '<path d="M6.4,-42 h20 l-2.6,13 h-14.8 Z" fill="#C3CBD9" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + P.lw(.9) + '" stroke-linejoin="round"/><path d="M7.6,-37.6 h17.6 M8.6,-33.2 h15.6 M12,-42 l1,13 M16.4,-42 v13 M20.8,-42 l-1,13" stroke="#8792A8" stroke-width=".9"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + K.Figure(0, 0, Object.assign({ hand: 'fist', pose: 'carry' }, o, { flip: 0, behind: b })) + '</g>';
  };
  // the side of a river, with grass, two trees and water. A person can sit at (0, -4)
  K.RiverBank = function (x, y) {
    var id = P.newId(), F = P.face, s = P.shadow(x, y + 5, -62, 62, -44, 44), g = { t: '#DCE6DA', l: '#B9C9B4', r: '#93AB90' }, w = [[-62, -44], [-62, -14], [-36, -20], [-8, -12], [22, -20], [62, -12], [62, -44]];
    s += box(x, y, -62, 62, -44, 44, -5, 9, g) + '<clipPath id="' + id + '"><path d="' + P.ringD(x, y, -61, 61, -43, 43, P.rad(-61, 61, -43, 43), 9) + '"/></clipPath><g clip-path="url(#' + id + ')">' + F(w.map(function (q) { return Q(x, y, q[0], q[1], 9); }), '#BFD6E8', { o: .4 }) + '</g>';
    [[-44, -30, 22], [-6, -34, 26], [30, -28, 20]].forEach(function (q) { var a = Q(x, y, q[0], q[1], 9), b = Q(x, y, q[0] + q[2], q[1], 9); s += '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + '" stroke="#fff" stroke-width="1.6" stroke-linecap="round"/>'; });
    return s + [[-34, 26], [36, 30]].map(function (q) { var a = Q(x, y, q[0], q[1], 9); return '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' v-17" stroke="#8A6F55" stroke-width="3.4" stroke-linecap="round"/><g fill="#93AB90" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + P.lw(.8) + '"><ellipse cx="' + n(a[0]) + '" cy="' + n(a[1] - 30) + '" rx="13" ry="17"/></g><path d="M' + n(a[0] - 6) + ',' + n(a[1] - 36) + ' q3,-7 9,-7" fill="none" stroke="#C9D8C5" stroke-width="2.4" stroke-linecap="round"/>'; }).join('');
  };
  if (window.CLINIC) window.CLINIC.SYM.coin = function (c) { return '<circle r="8.5" fill="none" stroke="' + c + '" stroke-width="2.2"/><path d="M3,-3.4 q-3,-2 -5.4,-.6 q-2,1.6 0,3 l3.6,1.6 q2.2,1.5 0,3.2 q-2.6,1.2 -5.2,-.8 M0,-6 v12" fill="none" stroke="' + c + '" stroke-width="1.7" stroke-linecap="round"/>'; };
  P.MARKET = { U: U, V: V, H: H, LV: LV };
})();
