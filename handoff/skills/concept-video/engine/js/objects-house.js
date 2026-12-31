/* iso-objects f06ef6d27294: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Small things of a home, in the style of pro.js. PRO.K:
   Mattress {bed}           a mattress with a pillow and a blanket; bed: 1 = on a bed
   WaterLeak {}             a small pool of water on a floor, with drops that fall
   StonePile {}             four stones
   PhoneCharger {}          a charger with two round pins and a cable, drawn from near
   PlugAdapter {c}          a travel adapter: two slots at the front, two pins at the back; c: its colour
   WallSocket {kind}        a piece of a wall with a socket; kind: round = two round holes, slant = two slots
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, T = P.T, box = P.box, onU = P.onU, r = P.r, n = P.n, ln = P.stroke;
  var WH = { t: '#FFFFFF', l: '#EDF0F5', r: '#D3DAE6' }, ST = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' };
  // a mattress with a pillow and a blanket; bed: 1 = on a bed
  K.Mattress = function (x, y, o) {
    var b = o && o.bed, z = b ? 15 : 0, W = { t: '#FFFFFF', l: '#E9E4DA', r: '#D3CDC1' }, C = { t: '#C3D2E8', l: '#8DA3C4', r: '#7C93B8' }, O = P.OAK, s = P.shadow(x, y, -38, 38, -17, 17);
    if (b) s += box(x, y, -40, -36, -18, 18, 0, 40, O) + box(x, y, -36, 38, -18, 18, 5, z, O);
    return s + box(x, y, -35, 35, -16, 16, z, z + 9, W) + box(x, y, -33, -20, -11, 11, z + 9, z + 14, W) + box(x, y, -10, 36, -17, 17, z + 2, z + 11.5, C) + (b ? box(x, y, 36, 39, -18, 18, 0, 22, O) : '');
  };
  // a small pool of water on a floor, with drops that fall
  K.WaterLeak = function (x, y) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><path d="M-17,0 q-2,-5 6,-6.4 q8,-2.4 14,.4 q12,.2 13,5.4 q1,5 -9,6 q-8,2.6 -14,.2 q-9,-.4 -10,-5.6 Z" fill="#BFD3EA" stroke="#5F7FAE" stroke-width=".8"/>' + ln('M-9,-1.6 q5,-2.4 10,-1.6 M4,2.4 q4,.2 7,-1.6', '#fff', 1) + '<path d="M-3,-22 q3.4,4.8 0,6.4 q-3.4,-1.6 0,-6.4 Z M4,-15 q2.8,4 0,5.4 q-2.8,-1.4 0,-5.4 Z" fill="#9DBBE0" stroke="#5F7FAE" stroke-width=".6"/></g>'; };
  // four stones
  K.StonePile = function (x, y) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="0" cy="3" rx="19" ry="6" fill="#17233F" fill-opacity=".13"/>' + [[2, -7, 6.4, 4.6], [-9, -3, 8, 5.6], [8, -4, 7.4, 5.2], [-1, 1.4, 8.6, 6]].map(function (q, i) { return '<ellipse cx="' + q[0] + '" cy="' + q[1] + '" rx="' + q[2] + '" ry="' + q[3] + '" fill="' + ['#A5ADBB', '#9AA3B2', '#AEB6C3', '#8891A3'][i] + '" stroke="#5B6785" stroke-width=".8"/><path d="M' + n(q[0] - q[2] * .5) + ',' + n(q[1] - q[3] * .4) + ' q' + n(q[2] * .4) + ',' + n(-q[3] * .4) + ' ' + n(q[2] * .9) + ',-.4" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="1"/>'; }).join('') + '</g>'; };
  // a charger with two round pins and a cable, drawn from near
  K.PhoneCharger = function (x, y) { return P.shadow(x, y, -13, 13, -16, 12) + box(x, y, -7, -4, 10, 21, 9, 16, ST, { w: .6 }) + ln('M' + n(x - 13) + ',' + n(y - 1) + ' c-14,8 -22,10 -30,4 c-7,-6 -16,-2 -24,4', '#8793AC', 3) + box(x, y, -12, 12, -13, 11, 1, 24, WH) + box(x, y, 4, 7, 11, 21, 9, 16, ST, { w: .6 }); };
  // a travel adapter: two slots at the front, two pins at the back; c: its colour
  K.PlugAdapter = function (x, y, o) {
    var c = T[(o || {}).c] || T.teal, C = { t: c.t, l: c.m, r: c.d };
    return P.shadow(x, y, -12, 12, -12, 10) + box(x, y, -6, -3, 8, 17, 11, 14, ST, { w: .6 }) + box(x, y, -11, 11, -10, 9, 1, 23, C) + '<g transform="' + onU(x, y, -10, 23) + '">' + r(-7, 7, 3, 8, '#2B3650', { rx: .6 }) + r(4, 7, 3, 8, '#2B3650', { rx: .6 }) + '</g>' + box(x, y, 3, 6, 9, 17, 11, 14, ST, { w: .6 });
  };
  // a piece of a wall with a socket; kind: round = two round holes, slant = two slots
  K.WallSocket = function (x, y, o) {
    var a = (o || {}).kind === 'slant', c = a ? T.plum : T.olive, h = function (u) { return '<circle cx="' + u + '" cy="32" r="2.2" fill="#2B3650"/>'; };
    return P.shadow(x, y, -34, 34, 0, 8) + box(x, y, -32, 32, 0, 6, 0, 62, { t: c.t, l: '#E9EAE2', r: c.d }) + '<g transform="' + onU(x, y, 0, 62) + '">' + r(-32, 56, 64, 6, '#fff', { s: 1 }) + r(-15, 17, 30, 30, '#fff', { s: 1, rx: 3 }) + (a ? ln('M-7,27 l4,9 M7,27 l-4,9', '#2B3650', 2.8) : '<circle cx="0" cy="32" r="10.6" fill="#EDF0F5" stroke="#C3CAD8" stroke-width="1"/>' + h(-4.6) + h(4.6)) + '</g>';
  };
})();
