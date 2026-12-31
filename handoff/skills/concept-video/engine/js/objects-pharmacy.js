/* iso-objects b3c9d2b84a42: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A pharmacy and the front of a laboratory, in the style of pro.js. PRO.K:
   Pharmacy {gap}           the room of a pharmacy: shelves with medicine and a green cross; gap: 1 = one place on the top shelf is empty
   MedicineBox {c, s}       a box of medicine with a label; c: the colour of its band
   LabLobby {}              the front room of a laboratory: a glass door to the inner rooms, a shelf with files, a rug
   SampleTube {c}           a closed test tube with a label; c: the colour of what is in it
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, onU = P.onU, r = P.r, n = P.n, ln = P.stroke;
  // the room of a pharmacy: three shelves with boxes and a green sign with a cross; gap: 1 = one place on the top shelf is empty
  K.Pharmacy = function (x, y, o) {
    var C = ['#8DA3C4', '#C48C7D', '#93AB90', '#A394B8', '#5E9698'], s = '', w, h, i, j, X, Y, p = Q(x, y, -90, 50);
    for (j = 0; j < 3; j++) {
      X = -70; Y = 30 + j * 21; s += r(-73, Y, 128, 2.6, '#C0AD95', { s: 1 });
      for (i = 0; i < 9; i++) { w = [11, 9, 12.6][(i + j) % 3]; h = [12, 14, 10][(i * 2 + j) % 3]; if (!(o && o.gap && !j && i === 5)) s += r(n(X), Y - h, w, h, '#FFFFFF', { s: 1, w: .7, rx: .8 }) + r(n(X + .5), n(Y - h * .62), n(w - 1), n(h * .34), C[(i * 3 + j) % 5], { rx: .4 }); X += w + 3; }
    }
    s += P.hang(66, 14, 26, 26, 3) + r(66, 14, 26, 26, '#FFFFFF', { s: 1, w: .8, rx: 3 }) + '<path d="M76.8,18 h4.4 q.8,0 .8,.8 v5.2 h5.2 q.8,0 .8,.8 v4.4 q0,.8 -.8,.8 h-5.2 v5.2 q0,.8 -.8,.8 h-4.4 q-.8,0 -.8,-.8 v-5.2 h-5.2 q-.8,0 -.8,-.8 v-4.4 q0,-.8 .8,-.8 h5.2 v-5.2 q0,-.8 .8,-.8 Z" fill="#5C9A78"/>';
    return P.room(x, y, 104, 66, 94, T.sage, s, P.view(-40, 20, 62, 40, 2), [-60, 60, -56, 4]) + P.plant(p[0], p[1]);
  };
  // a box of medicine with a label; c: the colour of its band; s: its size
  K.MedicineBox = function (x, y, o) {
    o = o || {}; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + P.shadow(0, 0, -10, 10, -5, 5) + box(0, 0, -10, 10, -5, 5, 0, 13, { t: '#FFFFFF', l: '#F4F6FA', r: '#D5DCE8' }) + '<g transform="' + onU(0, 0, -5, 13) + '">' + r(-8.4, 1.8, 16.8, 3.2, o.c || '#8DA3C4', { rx: .6 }) + ln('M-7,7.4 H5 M-7,10 H1', '#5B7195', 1.1) + '</g></g>';
  };
  // the front room of a laboratory: a glass door to the inner rooms, a shelf with files, a window, a rug
  K.LabLobby = function (x, y) {
    var g = P.glassDoor(48, 26, 38, 93, '#5E9698', '#CFE3EA') + r(46, 12, 42, 11, '#5E9698', { rx: 2 }) + ln('M52,17.5 H82', '#fff', 1.6), i, C = ['#8DA3C4', '#93AB90', '#D2B48C', '#A394B8', '#C07F6E', '#7FB3AC'];
    g += r(-60, 34, 78, 3, '#C0AD95', { s: 1, rx: 1 }); for (i = 0; i < 10; i++) g += r(n(-57 + i * 7.2), 16 + i % 3, 6, 18 - i % 3, C[i * 5 % 6], { rx: 1 }) + ln('M' + n(-55.6 + i * 7.2) + ',22 h3.2', '#fff', 1.2);
    return P.room(x, y, 104, 66, 94, T.sage, g, P.view(-36, 14, 62, 40, 2), [-70, 66, -48, 26], { ground: 'tile' });
  };
  // a closed test tube with a label; c: the colour of what is in it
  K.SampleTube = function (x, y, o) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="1" cy="0" rx="5" ry="2" fill="#1B2B4D" fill-opacity=".18"/><path d="M-3.4,-17 V-2.6 Q-3.4,.8 0,.8 Q3.4,.8 3.4,-2.6 V-17 Z" fill="#E4ECF5" stroke="#7D8CA8" stroke-width=".8"/><path d="M-2.8,-8 H2.8 V-2.6 Q2.8,.2 0,.2 Q-2.8,.2 -2.8,-2.6 Z" fill="' + ((o && o.c) || '#C07F6E') + '"/><rect x="-3.2" y="-14" width="6.4" height="6" rx=".5" fill="#fff" stroke="#8792A8" stroke-width=".5"/>' + ln('M-1.8,-12 h3.6 M-1.8,-10.2 h2.4', '#8792A8', .7) + '<rect x="-4.2" y="-20.4" width="8.4" height="4.4" rx="1.4" fill="#2C4273"/></g>'; };
})();
