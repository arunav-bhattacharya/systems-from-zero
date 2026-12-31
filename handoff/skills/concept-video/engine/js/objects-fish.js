/* iso-objects 2f4c854bcadc: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A fish on a table, and ice cream, in the style of pro.js. PRO.K:
   FishBoard {fish}   a kitchen table with a white board and a fish on it; fish: 'whole', 'cut' (four pieces) or 0 (the board is empty)
   IceTub {s}         a round tub of ice cream; s: its size
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var ln = function (d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' stroke-opacity="' + o + '"' : '') + '/>'; };
  // ---- a fish from above, 60 long, its middle at (0, 0). cut: four pieces with a gap between them
  var BODY = 'M-29,0 Q-20,-11 -2,-10.4 Q12,-9.6 19.4,-2.6 L29,-9.6 Q26.6,0 29,9.6 L19.4,2.6 Q12,9.6 -2,10.4 Q-20,11 -29,0 Z';
  var whole = function () {
    return '<path d="M-6,-10 Q2,-17 9,-8.6 Z M-2,10 Q3,14.6 8,9 Z" fill="#7F97AE" stroke="#566D85" stroke-width=".8" stroke-linejoin="round"/><path d="' + BODY + '" fill="#A9BFD1" stroke="#566D85" stroke-width="1" stroke-linejoin="round"/><path d="M-27,1.6 Q-18,8.6 -2,8.8 Q11,8 18,2.4 Q4,4.6 -10,3.8 Q-20,3.4 -27,1.6 Z" fill="#E4EBF1"/>' + ln('M-17.4,-8 Q-13.4,0 -17.4,8', '#566D85', 1) + ln('M-9,-5 q2,2 0,4 M-3,-6 q2,2 0,4 M3,-5.6 q2,2 0,4 M9,-4.6 q2,2 0,4 M-6,-1 q2,2 0,4 M0,-1.4 q2,2 0,4 M6,-1.2 q2,2 0,4', '#7F97AE', .9) + ln('M22,-2 L27,-5.6 M22,2 L27,5.6 M22.6,0 H26.6', '#7F97AE', .9) + '<circle cx="-22.4" cy="-1.6" r="1.9" fill="#fff" stroke="#566D85" stroke-width=".7"/><circle cx="-22.4" cy="-1.6" r=".9" fill="#1F2A44"/>';
  };
  var fish = function (cut) {
    if (!cut) return whole();
    var X = [[-34, -14, -7], [-14, -2, -2.2], [-2, 10, 2.6], [10, 34, 7.4]], H = { '-14': 10, '-2': 10.4, '10': 9 }, s = '';
    X.forEach(function (c) { var id = P.newId(); s += '<clipPath id="' + id + '"><rect x="' + c[0] + '" y="-20" width="' + (c[1] - c[0]) + '" height="40"/></clipPath><g transform="translate(' + c[2] + ' 0)"><g clip-path="url(#' + id + ')">' + whole() + '</g>' + [c[0], c[1]].map(function (e) { return H[e] ? '<ellipse cx="' + e + '" cy="0" rx="1.5" ry="' + (H[e] - .6) + '" fill="#E9BDB0" stroke="#A06353" stroke-width=".7"/>' : ''; }).join('') + '</g>'; });
    return s;
  };
  var plane = function (x, y, z) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y - z) + ')'; };
  // a kitchen table with a white board and a fish on it; fish: 'whole', 'cut' (four pieces) or 0 (the board is empty)
  K.FishBoard = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -46, 46, -22, 22), w = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
    [[-42, 17], [39, 17], [-42, -20], [39, -20]].forEach(function (p) { s += box(x, y, p[0], p[0] + 3, p[1], p[1] + 3, 0, 28, w); });
    s += box(x, y, -46, 46, -23, 23, 28, 31.4, OAK) + box(x, y, -38, 34, -16, 16, 31.4, 34, { t: '#F7F5F1', l: '#DAD6CE', r: '#C6C1B6' });
    if (o.fish !== 0) s += '<g transform="' + plane(x - 2, y + 1.4, 34.4) + '"><g fill="#17233F" fill-opacity=".16"><path d="' + BODY + '"/></g></g><g transform="' + plane(x - 2, y - .8, 34.4) + '">' + fish(o.fish === 'cut') + '</g>';
    return s;
  };
  // a round tub of ice cream; s: its size
  K.IceTub = function (x, y, o) { var z = (o && o.s) || 1; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ')">' + P.shade(0, -3, -8, 8, -8, 8, 0, .24) + '<path d="M-13,-19 L-11,-1 Q0,5 11,-1 L13,-19 Z" fill="#E3C6BD" stroke="#A06353" stroke-width=".9" stroke-linejoin="round"/><path d="M-12.4,-13.4 Q0,-7.6 12.4,-13.4 L11.6,-6.4 Q0,-.6 -11.6,-6.4 Z" fill="#fff"/><ellipse cx="0" cy="-20" rx="14" ry="5" fill="#F3E2DB" stroke="#A06353" stroke-width="1.4"/><path d="M-10,-18.6 q-1,-10.4 5,-7.6 q4,-5.6 9,-1.4 q7,-.6 6.4,9 Z" fill="#F6EBD3" stroke="#C4A877" stroke-width=".9" stroke-linejoin="round"/>' + ln('M-14,-20 A14,5 0 0 0 14,-20', '#A06353', 1.8) + '</g>'; };
})();
