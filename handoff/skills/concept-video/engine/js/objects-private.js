/* iso-objects 660870fc8fb2: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Things for private papers, in the style of pro.js. PRO.K:
   LockDrawers {}     a low cabinet with three drawers; the top one has a lock with a key in it
   MarkerPen {c, s}   a thick marker from near, flat, 88 long; (x, y) is its point; c: the colour of the ink, s: its size
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  // a low cabinet with three drawers; the top one has a lock with a key in it
  K.LockDrawers = function (x, y) {
    var s = P.shadow(x, y, -22, 22, -13, 13) + box(x, y, -21, 21, -12, 12, 0, 41, { t: '#F3F6FA', l: '#DDE4EE', r: '#A9B9D3' }) + box(x, y, -23, 23, -14, 14, 41, 44.5, OAK), g = '', i;
    for (i = 0; i < 3; i++) g += r(-18.5, 3 + i * 12.6, 37, 11, i ? '#F3F6FA' : '#C9D3E6', { s: 1, rx: 1.4 }) + r(-5, 7.4 + i * 12.6, 10, 2.2, '#5A6884', { rx: 1 });
    g += '<circle cx="12.6" cy="8.6" r="2.7" fill="#fff" stroke="#46536E" stroke-width="1"/>' + ln('M12.6,8.6 v6.4', '#8A6D3F', 1.7) + '<circle cx="12.6" cy="16.6" r="2" fill="none" stroke="#8A6D3F" stroke-width="1.4"/>';
    return s + '<g transform="' + P.onU(x, y, -12, 41) + '">' + g + '</g>';
  };
  // a thick marker from near, flat, 88 long; (x, y) is its point; c: the colour of the ink, s: its size
  K.MarkerPen = function (x, y, o) { var z = (o && o.s) || 1, INK = (o && o.c) || '#2B2F3A'; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ') rotate(38)"><path d="M-3,-10 L0,0 L3,-10 Z" fill="' + INK + '"/><rect x="-6" y="-26" width="12" height="17" rx="3" fill="#8793AC" stroke="#46536E" stroke-width="1.2"/><rect x="-7.5" y="-88" width="15" height="64" rx="4" fill="#3B4560" stroke="#28314A" stroke-width="1.2"/><rect x="-7.5" y="-72" width="15" height="9" fill="#DCE5F4"/><path d="M-3.6,-58 V-32" stroke="#6C7896" stroke-width="2" stroke-linecap="round"/></g>'; };
})();
