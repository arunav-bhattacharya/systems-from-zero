/* iso-objects af3fb1fd449c: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A box with food for one home, in the style of pro.js. PRO.K:
   FoodCan {c}                  a can of food; c: the colour of its label: brick, teal, olive or blue
   FoodBread {flat}             a loaf of bread; flat: 1 = pressed flat, a heavy thing lay on it
   FoodPasta {}                 a bag of pasta with a window
   ToyBear {s}                  a small toy bear that sits; s: its size
   FoodBox {things, toy, who}   an open box with food for one home; things: a list of [name, u, v, z, options], default: the good order, cans below and bread on top; toy: 1 = a bear sits in it; who: [adults, children] on the card at its front
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, onU = P.onU, r = P.r, n = P.n, mix = P.mix, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, mv = function (x, y, s, z) { return g('translate(' + n(x) + ' ' + n(y) + ')' + (z ? ' scale(' + z + ')' : ''), s); };
  // the soft shadow of one thing; bare: 1 = none, for a thing in a box
  var low = function (x, y, a, b, o) { return o && o.bare ? '' : P.shade(x, y - 3, -a, a, -b, b, 0, .24); };
  var shape = function (d, f, w) { return '<path d="' + d + '" fill="' + f + '" stroke="' + mix(f, '#2B3A5C', .42) + '" stroke-width="' + (w || .8) + '" stroke-linejoin="round"/>'; };
  var LAB = { brick: ['#D9A598', '#C07F6E', '#A06353'], teal: ['#9CC0C0', '#5E9698', '#47787B'], olive: ['#BBC798', '#8E9F66', '#72824E'], blue: ['#B4C4DC', '#8DA3C4', '#6E86AB'] };
  // a can of food; c: the colour of its label: brick, teal, olive or blue
  K.FoodCan = function (x, y, o) {
    var c = LAB[(o && o.c) || 'brick'], G = P.lin(-7.4, 7.4, [[0, c[1]], [.3, c[0]], [.6, c[1]], [1, c[2]]]), S = P.lin(-7.4, 7.4, [[0, '#B4BECE'], [.3, '#F1F4F8'], [.6, '#CBD3E0'], [1, '#93A0B7']]);
    return low(x, y, 5, 5, o) + mv(x, y, '<defs>' + G.d + S.d + '</defs><path d="M-7.4,-17 V-.6 A7.4,3.6 0 0 0 7.4,-.6 V-17 Z" fill="url(#' + S.id + ')" stroke="#6B7690" stroke-width=".8"/><path d="M-7.4,-14.4 V-3 A7.4,3.6 0 0 0 7.4,-3 V-14.4 A7.4,3.6 0 0 1 -7.4,-14.4 Z" fill="url(#' + G.id + ')"/><ellipse cx="-.6" cy="-5.6" rx="3.6" ry="3" fill="#FBF7EF"/><ellipse cx="0" cy="-17" rx="7.4" ry="3.6" fill="#E6EAF1" stroke="#6B7690" stroke-width=".8"/><ellipse cx="0" cy="-16.8" rx="5.6" ry="2.6" fill="#CDD5E2"/>' + line('M-1.6,-17.4 q1.8,-1.4 3.4,.2', '#6B7690', .9));
  };
  // a loaf of bread; flat: 1 = pressed flat, a heavy thing lay on it
  K.FoodBread = function (x, y, o) {
    var f = o && o.flat, G = P.lin(0, 0, [[0, '#E9C391'], [.55, '#D3A066'], [1, '#B07F4A']], f ? -8 : -14, 2);
    return low(x, y, 9, 7, o) + mv(x, y, '<defs>' + G.d + '</defs>' + (f ? '<path d="M-17,-1 C-20,-6 -14,-9 -7,-7.6 Q0,-4.6 7,-7.8 C15,-9.4 20,-5 17,-.6 Q0,4.6 -17,-1 Z" fill="url(#' + G.id + ')" stroke="#8A6236" stroke-width=".8"/>' : '<path d="M-16,-2 C-19.4,-9 -14,-14.4 -7,-13.8 Q0,-15.4 7,-13.8 C14,-14.4 19.4,-9 16,-2 Q0,4 -16,-2 Z" fill="url(#' + G.id + ')" stroke="#8A6236" stroke-width=".8"/>' + line('M-8.6,-11.4 q2.4,2.4 2,5.4 M-1,-12.4 q2.4,2.4 2,5.4 M6.6,-11.6 q2.4,2.4 2,5.2', '#F6E2C2', 1.7)));
  };
  // a bag of pasta with a window
  K.FoodPasta = function (x, y, o) { return low(x, y, 5, 5, o) + mv(x, y, shape('M-7,-21 H7 L7.8,-1 Q0,2.6 -7.8,-1 Z', '#C9D6E8') + '<path d="M-7,-21 H7 L6.8,-17.4 H-6.8 Z" fill="#6E86AB"/><rect x="-4.4" y="-13.6" width="8.8" height="9.6" rx="2" fill="#F0D9A8" stroke="#A9854C" stroke-width=".6"/>' + line('M-2.6,-11.6 l2,2 M1,-11 l2,2 M-2.4,-7.6 l2,2 M1.4,-7.4 l1.8,1.6', '#B98F50', .9)); };
  // a small toy bear that sits; s: its size
  K.ToyBear = function (x, y, o) {
    var C = '#B98A62', L = '#E6CDAE', e = '#6B4A30', G = P.rg(-3, -18, 15, [[0, '#D3A980'], [.6, C], [1, '#9A6F4B']]), c = function (a, b, R, f, Y) { return '<ellipse cx="' + a + '" cy="' + b + '" rx="' + R + '" ry="' + (Y || R) + '" fill="' + f + '" stroke="' + e + '" stroke-width=".7"/>'; }, B = 'url(#' + G.id + ')', d = function (a, b, R, f, Y) { return '<ellipse cx="' + a + '" cy="' + b + '" rx="' + R + '" ry="' + (Y || R) + '" fill="' + f + '"/>'; };
    return low(x, y, 6, 6, o) + mv(x, y, '<defs>' + G.d + '</defs>' + c(-7.4, -10.6, 2.7, C, 4.4) + c(7.4, -10.6, 2.7, C, 4.4) + c(0, -7, 7.2, B, 7.6) + d(0, -6.4, 4.4, L, 5) + c(-5.6, -1.4, 3.5, C, 3.1) + c(5.6, -1.4, 3.5, C, 3.1) + d(-5.6, -1.2, 1.9, L, 1.7) + d(5.6, -1.2, 1.9, L, 1.7)
      + c(-5.6, -24.6, 2.9, C) + c(5.6, -24.6, 2.9, C) + d(-5.6, -24.4, 1.5, L) + d(5.6, -24.4, 1.5, L) + c(0, -19, 7.4, B, 6.7) + d(0, -16.6, 3.6, '#F1DFC6', 2.7) + d(0, -17.8, 1.3, '#3A2A20', .9) + d(-2.9, -20.6, .9, '#3A2A20') + d(2.9, -20.6, .9, '#3A2A20') + line('M-1.3,-15.8 Q0,-14.8 1.3,-15.8', '#3A2A20', .6)
      + shape('M0,-11.8 L-4.4,-13.8 V-9.8 Z M0,-11.8 L4.4,-13.8 V-9.8 Z', '#5E9698', .6) + d(0, -11.8, 1.2, '#47787B'), (o && o.s) || 1);
  };
  // adults and children as small signs in one row, the middle of its foot at (0, 0), an adult is 17 high
  P.folk = function (who, c) { var L = [], i, w = 0, s = ''; for (i = 0; i < who[0]; i++) L.push(1); for (i = 0; i < who[1]; i++) L.push(.66); L.forEach(function (z) { w += 11 * z; }); w = -w / 2; L.forEach(function (z) { s += g('translate(' + n(w + 5.5 * z) + ' 0) scale(' + z + ')', '<circle cx="0" cy="-13.4" r="3.3" fill="' + c + '"/><path d="M-4.6,0 V-5.4 a3.4,3.4 0 0 1 3.4,-3.4 h2.4 a3.4,3.4 0 0 1 3.4,3.4 V0 Z" fill="' + c + '"/>'); w += 11 * z; }); return s; };
  var GOOD = [['CreamBox', -13, 10, 12, {}], ['FoodPasta', -2, 11, 13], ['FoodCan', 12, 11, 12, { c: 'teal' }], ['FoodCan', -12, -6, 9, { c: 'brick' }], ['FoodCan', 1, -8, 9, { c: 'olive' }], ['FoodBread', -5, 2, 23]];
  // an open box with food for one home; things: a list of [name, u, v, z, options], default: the good order, cans below and bread on top; toy: 1 = a bear sits in it; who: [adults, children] on the card at its front
  K.FoodBox = function (x, y, o) {
    o = o || {}; var a = 24, b = 18, h = 26, L = (o.things || GOOD).concat(o.toy ? [['ToyBear', 15, -4, 18, { s: 1 }]] : []), s;
    s = K.MoveBox(x, y, { open: 1, p: 'back', h: h, flat: o.flat });
    L.forEach(function (t) { var q = Q(x, y, t[1], t[2], t[3]); s += K[t[0]](q[0], q[1], Object.assign({ bare: 1 }, t[4])); });
    s += K.MoveBox(x, y, { open: 1, p: 'front', h: h, label: 0 });
    return s + (o.who ? g(onU(x, y, -b - .6, h), r(-19, 5, 38, 19, '#FFFFFF', { s: 1, w: .8, rx: 1.6 }) + g('translate(0 22) scale(.92)', P.folk(o.who, '#2C4273'))) : '');
  };
})();
