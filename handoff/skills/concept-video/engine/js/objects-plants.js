/* iso-objects 322c2592786e: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Plants at home, and the post, in the style of pro.js. PRO.K:
   PlantRoom {}       a living room for plants: a window, a front door with a slot for letters and a mat, a low bench for the pots
   PotCactus {bad}    a cactus in a clay pot; bad: 1 = brown and soft, it leans (it got too much water)
   PotThick {}        a small plant with thick leaves full of water, in a clay pot
   PotLarge {}        a large plant with long leaves in a white pot
   FloorLetter {t}    one closed letter that lies flat; t: 1 = it lies a little turned
   LetterBasket {n}   a basket with n letters, 0 to 3
   WateringCan {}     a watering can. In a hand: the option thing of Figure
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke, line = P.stroke;
  var CLAY = { t: '#DDB8A4', l: '#C89A80', r: '#A87A62' }, g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, mv = function (x, y, s) { return g('translate(' + n(x) + ' ' + n(y) + ')', s); };
  var ink = function (c) { return mix(c, '#2B3A5C', .42); };
  var pot = function (R, h) { return P.cyl(0, 0, 0, 0, R, 0, h, CLAY, { r0: R * .78, in: '#7D6B58' }); };
  // the front of the rim of a pot, over the foot of the plant
  var RIM = function (R, h) { return '<path d="M' + -R + ',' + -h + ' a' + R + ',' + R / 2 + ' 0 0 0 ' + 2 * R + ',0 l-.3,3 a' + (R - .3) + ',' + (R / 2 - .1) + ' 0 0 1 ' + -(2 * R - .6) + ',0 Z" fill="#D6A88F" stroke="#8E6450" stroke-width=".6" stroke-linejoin="round"/>'; };
  // a living room for plants: a window, a front door with a slot for letters and a mat, a low bench for the pots
  K.PlantRoom = function (x, y) {
    var U = 118, V = 74, H = 100, b, w, s;
    b = r(26, 24, 46, H - 24, '#C9B08F', { s: 1 }) + r(30, 28, 38, H - 28, '#7FA0A3', { s: 1, w: .8 }) + r(35, 34, 28, 20, '#93B1B3', { rx: 1 }) + r(35, 70, 28, 22, '#93B1B3', { rx: 1 }) + r(38, 59, 22, 5.6, '#F4F1EB', { s: 1, rx: 1 }) + line('M41,61.8 h16', '#5A6884', 1.4) + '<circle cx="64" cy="67" r="1.9" fill="#F1E8DC"/>';
    b += P.hang(-66, 26, 30, 24, 2) + r(-66, 26, 30, 24, '#fff', { s: 1 }) + '<path d="M-63,46 l8,-10 l5,5 l4,-4 l7,9 Z" fill="#A9BAD4"/>' + P.hang(-26, 26, 20, 26, 2) + r(-26, 26, 20, 26, '#fff', { s: 1 }) + '<circle cx="-16" cy="38" r="5.6" fill="#C07F6E" fill-opacity=".7"/>';
    w = P.view(-38, 18, 76, 42, 2, { green: 1 });
    s = P.room(x, y, U, V, H, T.sage || T.olive, b, w, [-34, 66, -52, 22]);
    s += face([Q(x, y, 30, 50, .4), Q(x, y, 68, 50, .4), Q(x, y, 68, 70, .4), Q(x, y, 30, 70, .4)], '#C9CFDB', { w: .9 });
    return s + P.shade(x, y, -112, -88, -34, 50, 0, .2) + box(x, y, -110, -90, -32, 48, 0, 15, OAK, { R: 3 });
  };
  // a cactus in a clay pot; bad: 1 = brown and soft, it leans (it got too much water)
  K.PotCactus = function (x, y, o) {
    o = o || {}; var D = o.bad ? ['#B49C76', '#A58B64', '#C0AA85', '#93794F'] : ['#8FB08C', '#7BA07A', '#A2BF9C', '#6D946E'], s = '';
    var pad = function (px, py, a, w, l, c) {
      var sp = '', d = P.lin(-w, w, [[0, mix(c, '#FFFFFF', .26)], [.5, c], [1, mix(c, '#2B3A5C', .16)]]);
      [[0, .2], [-.45, .38], [.45, .38], [0, .52], [-.5, .66], [.5, .66], [0, .84]].forEach(function (q) { var X = q[0] * w, Y = -q[1] * l; sp += 'M' + n(X - .9) + ',' + n(Y - 1.3) + ' L' + n(X) + ',' + n(Y) + ' L' + n(X + .9) + ',' + n(Y - 1.3) + ' '; });
      return g('translate(' + px + ' ' + py + ') rotate(' + a + ')', '<defs>' + d.d + '</defs><path d="M-2,.6 C' + n(-w * .9) + ',' + n(-l * .18) + ' ' + n(-w * 1.16) + ',' + n(-l * .52) + ' ' + n(-w * .9) + ',' + n(-l * .78) + ' C' + n(-w * .6) + ',' + n(-l * 1.07) + ' ' + n(w * .6) + ',' + n(-l * 1.07) + ' ' + n(w * .9) + ',' + n(-l * .78) + ' C' + n(w * 1.16) + ',' + n(-l * .52) + ' ' + n(w * .9) + ',' + n(-l * .18) + ' 2,.6 Z" fill="url(#' + d.id + ')" stroke="' + ink(c) + '" stroke-width=".6" stroke-linejoin="round"/>' + line(sp, '#FFFFFF', .7, .9) + (o.bad ? line('M' + n(-w * .7) + ',' + n(-l * .3) + ' q' + n(w * .5) + ',2 ' + n(w * .9) + ',.4 M' + n(w * .8) + ',' + n(-l * .6) + ' q' + n(-w * .5) + ',1.8 ' + n(-w * .8) + ',.4', ink(c), .6, .55) : ''));
    };
    if (o.bad) s = pad(-5, -24, -128, 5.2, 14, D[3]) + pad(6.4, -27, 118, 5.6, 16, D[1]) + pad(0, -9.6, 9, 7.6, 25, D[0]) + pad(3.4, -31.6, 74, 5, 13, D[2]);
    else s = pad(6, -27, 48, 5.6, 16, D[1]) + pad(-5.6, -26, -46, 5.4, 15, D[3]) + pad(0, -9.6, 0, 8.2, 26, D[0]) + pad(.4, -34, 4, 6, 16, D[2]) + '<circle cx="1.6" cy="-50.4" r="2.6" fill="#D9A598" stroke="#9A5F52" stroke-width=".5"/><circle cx="1.6" cy="-50.6" r="1" fill="#F6E9E4"/>';
    return P.shade(x, y, -7, 7, -7, 7, 0, .2) + mv(x, y, pot(6.6, 12)) + mv(x, y, s + RIM(9.33, 12));
  };
  // a small plant with thick leaves full of water, in a clay pot
  K.PotThick = function (x, y) {
    var s = '', leaf = function (a, l, w, c) { return g('translate(0 -13) rotate(' + a + ')', '<path d="M0,2 C' + -w + ',-2 ' + -w * 1.15 + ',' + -l * .62 + ' 0,' + -l + ' C' + w * 1.15 + ',' + -l * .62 + ' ' + w + ',-2 0,2 Z" fill="' + c + '" stroke="' + ink(c) + '" stroke-width=".55" stroke-linejoin="round"/>' + '<path d="M' + -w * .34 + ',' + -l * .24 + ' q-.8,' + -l * .2 + ' .6,' + -l * .4 + '" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1.1" stroke-linecap="round"/>'); };
    [[-74, 17, '#86AAA0'], [74, 17, '#6F958B'], [-44, 21, '#93B6AC'], [46, 21, '#7BA197'], [-17, 24, '#A2C2B8'], [20, 24, '#8BB0A6']].forEach(function (q) { s += leaf(q[0], q[1], 4.8, q[2]); });
    s += leaf(-56, 12, 4.4, '#A9C8BF') + leaf(56, 12, 4.4, '#93B6AC') + leaf(0, 15, 4.8, '#B4D0C7');
    return P.shade(x, y, -6, 6, -6, 6, 0, .2) + mv(x, y, pot(6, 11)) + mv(x, y, s + RIM(8.48, 11));
  };
  // a large plant with long leaves in a white pot
  K.PotLarge = function (x, y) { return P.shade(x, y, -11, 11, -11, 11, 0, .2) + g('translate(' + n(x) + ' ' + n(y) + ') scale(1.55)', P.plant(0, 0)); };
  var env = function (z) { return r(-9, -6, 18, 12, '#fff', { s: 1, w: .8 }) + line('M-8.4,-5.4 L0,1.2 L8.4,-5.4', '#8793AC', .9) + (z ? r(2.6, 1.8, 4.4, 2.4, '#C07F6E') : ''); };
  // one closed letter that lies flat; t: 1 = it lies a little turned
  K.FloorLetter = function (x, y, o) { return g('matrix(1 .5 ' + (o && o.t ? '.9 -.6' : '1 -.5') + ' ' + n(x) + ' ' + n(y - .6) + ')', r(-8, -5, 18, 12, '#1B2B4D', { rx: 2 }).replace('/>', ' fill-opacity=".16"/>') + env(1)); };
  // a basket with n letters, 0 to 3
  K.LetterBasket = function (x, y, o) {
    o = o || {}; var C = { t: '#D9BE94', l: '#CBAA7C', r: '#AD8C60' }, a = 13, b = 10, h = 15, i, s = P.shadow(x, y, -a, a, -b, b), d = '';
    s += box(x, y, -a, a, -b, b, 0, h, C, { R: 3, f: 0 }) + P.well(x, y, -a + 1.6, a - 1.6, -b + 1.6, b - 1.6, h, 11, 2.4, '#A98659', '#8D6E45');
    for (i = 0; i < (o.n || 0); i++) { var p = Q(x, y, -5 + i * 5, 3 - i * 2.6, h - 4); s += mv(p[0], p[1], '<g transform="rotate(' + (-8 + i * 7) + ')">' + r(-8, -13, 16, 14, '#fff', { s: 1, w: .8 }) + line('M-7.4,-12.4 L0,-6 L7.4,-12.4', '#8793AC', .9) + '</g>'); }
    var fr = P.side(x, y, P.arc(-a + 3, -b + 3, 3, 225, 270).concat(P.arc(a - 3, -b + 3, 3, 270, 360), P.arc(a - 3, b - 3, 3, 0, 45)), 0, h - .4, [[x - a - b, C.l], [x + a - b - 2, C.l], [x + a - b + 2, C.r], [x + a + b, C.r]]) + '/>';
    s += fr; [4, 7.6, 11.2].forEach(function (z) { d += P.seg(x, y, [[-a + 3, -b, z, a - 3, -b, z], [a, -b + 3, z, a, b - 3, z]]) + ' '; });
    s += line(d, '#8E6F45', .9, .7) + line(P.seg(x, y, [[-9, -b, 1, -9, -b, h - 1], [-3, -b, 1, -3, -b, h - 1], [3, -b, 1, 3, -b, h - 1], [9, -b, 1, 9, -b, h - 1], [a, -4, 1, a, -4, h - 1], [a, 3, 1, a, 3, h - 1]]), '#8E6F45', .9, .5);
    return s;
  };
  // a watering can. In a hand: the option thing of Figure
  K.WateringCan = function (x, y) { return P.shade(x, y, -5, 5, -5, 5, 0, .2) + mv(x, y - 16, '<path d="M-5,.4 C-5,-7.6 5,-7.6 5,.4" fill="none" stroke="#46667E" stroke-width="1.7"/><path d="M6.4,9.6 L15.4,-.4 L17.4,1 L7.4,14 Z" fill="#7C9DB6" stroke="#46667E" stroke-width=".8" stroke-linejoin="round"/><path d="M13.6,-2.4 L19.4,1.8 L18.2,3.2 L12.8,-1 Z" fill="#A9C3D6" stroke="#46667E" stroke-width=".8" stroke-linejoin="round"/><path d="M-7.2,.6 H7.2 L8.2,15 Q0,18 -8.2,15 Z" fill="#8FB0C8" stroke="#46667E" stroke-width=".9" stroke-linejoin="round"/><ellipse cx="0" cy=".8" rx="7.2" ry="2" fill="#C3D6E4" stroke="#46667E" stroke-width=".8"/><path d="M-4.6,4 L-5,13" stroke="#fff" stroke-opacity=".6" stroke-width="1.3" stroke-linecap="round"/>'); };
})();
