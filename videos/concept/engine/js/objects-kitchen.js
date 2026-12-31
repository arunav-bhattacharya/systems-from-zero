/* The kitchen of a community centre, in the style of pro.js: the room with a stove, a fridge and a whiteboard, the lines on that board, a work table, a cook, a helper with a cloth, a cake, a bag of nuts.
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var U = 118, V = 76, H = 100, STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' }, CUP = { t: '#EDE6DA', l: '#F4F1EB', r: '#DDD5C8' };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  // the board hangs on the left wall: 88 wide, 46 high. In the plane of the wall its corner is (-52, 20)
  var BX = -52, BY = 20, BW = 88, BH = 46;
  K.Kitchen = function (x, y) {
    var g, w, s;
    g = r(-104, 14, 46, 30, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-81,14 v30" stroke="#F7F5F1" stroke-width="2"/>' + r(-46, 26, 40, 2.6, '#C0AD95', { s: 1 }) + [[-42, '#C9D3E6', 10], [-32, '#E3C6BD', 8], [-22, '#C6DAD8', 11], [-13, '#D9CDE4', 8]].map(function (b) { return r(b[0], 26 - b[2], 7, b[2], b[1], { s: 1, w: .6, rx: 1.4 }); }).join('');
    g += '<path d="M14,8 h20 v16 l12,14 h-44 l12,-14 Z" fill="#C3CBD9" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '" stroke-linejoin="round"/>';
    w = r(BX - 1.6, BY - 1.6, BW + 3.2, BH + 3.2, '#A9B2C4', { s: 1, rx: 1.4 }) + r(BX, BY, BW, BH, '#FFFFFF', { rx: .8 }) + r(BX + 8, BY + BH + 1.6, 30, 2.4, '#8792A8', { s: 1, w: .6 });
    s = P.room(x, y, U, V, H, T.sage || T.teal, g, w, null);
    // the counter with the sink, the stove, the fridge: all along the back wall
    s += box(x, y, -108, -2, 52, 74, 0, 31, CUP) + box(x, y, -109, -1, 50, 74, 31, 33.4, STEEL) + face([Q(x, y, -84, 56, 33.5), Q(x, y, -84, 69, 33.5), Q(x, y, -58, 69, 33.5), Q(x, y, -58, 56, 33.5)], '#A3AEC2') + '<g transform="' + onU(x, y, 52, 31) + '">' + [-81, -54, -28].map(function (u) { return line('M' + u + ',1 V29', '#C9C0B2', P.lw(.8)); }).join('') + [-90, -70, -42, -14].map(function (u) { return line('M' + u + ',6 h7', '#8792A8', P.lw(1.3)); }).join('') + '</g>';
    s += box(x, y, 0, 44, 50, 74, 0, 33.4, STEEL) + '<g transform="' + onU(x, y, 50, 33.4) + '">' + r(5, 9, 34, 17, '#5A6884', { s: 1, rx: 1.4 }) + line('M8,6 h28', '#5A6884', P.lw(1.3)) + '</g>';
    [[12, 57], [32, 57], [12, 68], [32, 68]].forEach(function (p) { var q = Q(x, y, p[0], p[1], 33.6); s += '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" rx="6" ry="3" fill="#46536E"/>'; });
    var q = Q(x, y, 32, 60, 33.6); s += '<path d="M' + n(q[0] - 9) + ',' + n(q[1] - 11) + ' v9 q9,6 18,0 v-9 Z" fill="#C48C7D" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.8) + '"/><ellipse cx="' + n(q[0]) + '" cy="' + n(q[1] - 11) + '" rx="9" ry="3.6" fill="#E3C6BD" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.8) + '"/>';
    return s + box(x, y, 54, 86, 48, 74, 0, 74, { t: '#FFFFFF', l: '#F2F2EF', r: '#D5D8DF' }) + '<g transform="' + onU(x, y, 48, 74) + '">' + line('M54,26 H86', '#B9C1D0', P.lw(1.1)) + line('M58,12 v9 M58,32 v14', '#8792A8', P.lw(1.6)) + '</g>';
  };
  // the lines on the board of the kitchen. o.lines: a list of lengths 0 to 1; o.from: the first row; o.lit: in navy
  K.BoardLines = function (x, y, o) { o = o || {}; return '<g transform="' + onV(x, y, -U, H) + '">' + (o.lines || []).map(function (a, i) { return a ? line('M' + (BX + 7) + ',' + n(BY + 7 + (i + (o.from || 0)) * 7) + ' h' + n((BW - 14) * a), o.c || '#5A6884', P.lw(o.w || 2)) : ''; }).join('') + '</g>'; };
  K.BoardShade = function (x, y, o) { return '<g transform="' + onV(x, y, -U, H) + '">' + r(BX - 5, BY - 5, BW + 10, BH + 10, '#2C4273', { rx: 3, o: 1 }) + '</g>'; };
  K.KitchenTable = function (x, y) { var s = shadow(x, y, -36, 36, -17, 17); [[-33, 13], [31, 13], [-33, -15.4], [31, -15.4]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2.6, p[1], p[1] + 2.6, 0, 27, { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }); }); return s + box(x, y, -36, 36, -18, 18, 27, 30, OAK); };
  // a person with an apron. o.cap: a white cap (the cook). The other options are those of Figure
  K.Cook = function (x, y, o) {
    o = o || {}; var c = o.apron || '#FFFFFF', g = P.lin(-7, 9, [[0, P.mix(c, '#6C7C96', .24)], [.45, P.mix(c, '#6C7C96', .05)], [1, c]]), e = P.mix(c, '#2B3A5C', .38), cap = '', H1 = { carry: [18.6, -49.2], hold: [14.6, -60.4], type: [16, -42] }[o.pose] || [9.6, -33];
    var ap = '<defs>' + g.d + '</defs><path d="M-2.4,-56 L-1.6,-62.6 M5.4,-56 L4.8,-62.6" stroke="' + e + '" stroke-width="1.5" stroke-linecap="round"/><path d="M-2.2,-56.4 H5.4 Q6.2,-56.4 6.3,-55.6 L6.8,-48.4 Q7.2,-45.8 8.2,-45 L8.5,-27.6 Q8.5,-26.4 7.2,-26 Q.6,-24.6 -6.4,-26 Q-7.6,-26.4 -7.6,-27.6 L-7.4,-45 Q-4,-46 -3.4,-48.4 L-3,-55.6 Q-3,-56.4 -2.2,-56.4 Z" fill="url(#' + g.id + ')" stroke="' + e + '" stroke-opacity=".6" stroke-width=".6"/><path d="M-7.4,-44.6 Q.6,-43.2 8.2,-44.6" fill="none" stroke="' + e + '" stroke-opacity=".55" stroke-width=".7"/><path d="M-1.4,-39.6 H5.8 V-35 Q5.8,-33.4 4.2,-33.4 H.2 Q-1.4,-33.4 -1.4,-35 Z" fill="none" stroke="' + e + '" stroke-opacity=".5" stroke-width=".6"/>';
    if (o.cap) cap = '<path d="M-3.9,-75.4 L-4.3,-80 Q-8.6,-81.6 -7.2,-85.2 Q-5.6,-88.2 -2.2,-87.2 Q.6,-90.6 4.4,-88.4 Q8.6,-88.8 9.6,-85.4 Q10.2,-82 7.4,-80.2 L7.2,-75.8 Q1.6,-78 -3.9,-75.4 Z" fill="#FFFFFF" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/><path d="M-4.3,-80 Q1.4,-82.2 7.4,-80.2 M-1.2,-82.4 L-1.6,-85 M3.6,-82.6 L4,-85.4" fill="none" stroke="#A9B4C8" stroke-width=".7" stroke-linecap="round"/>';
    if (o.cloth) cap += '<path d="M' + n(H1[0] - 4) + ',' + n(H1[1] - 3) + ' q5,-3 9,0 l1,8 q-5,3 -10,0 Z" fill="#C6DAD8" stroke="#5F8E8A" stroke-opacity=".7" stroke-width=".7"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + K.Figure(0, 0, Object.assign({}, o, { flip: 0, over: ap })) + cap + '</g>';
  };
  // a round cake with nuts on it (o.plain: no nuts)
  K.NutCake = function (x, y, o) {
    o = o || {}; var s = '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="19" ry="8.6" fill="#fff" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '"/><path d="M' + n(x - 14) + ',' + n(y - 13) + ' v11 q14,8.6 28,0 v-11 Z" fill="#E3C9A9" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '"/>' + line('M' + n(x - 14) + ',' + n(y - 7) + ' q14,8.6 28,0', '#C9A57E', P.lw(1.4)) + '<ellipse cx="' + n(x) + '" cy="' + n(y - 13) + '" rx="14" ry="6.2" fill="#F6EEE2" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.9) + '"/>';
    return s + (o.plain ? '' : [[-8, 0], [-3.4, -3.2], [3, -3.4], [8, -.4], [4, 2.8], [-3.6, 3], [0, 0]].map(function (p) { return '<ellipse cx="' + n(x + p[0]) + '" cy="' + n(y - 14 + p[1]) + '" rx="2.3" ry="1.6" fill="#9A6B45" stroke="#6E4A2E" stroke-width=".5"/>'; }).join(''));
  };
  K.NutBag = function (x, y) { return '<path d="M' + n(x - 8) + ',' + n(y) + ' q-3,-10 0,-19 l3,-3 h10 l3,3 q3,9 0,19 q-8,4 -16,0 Z" fill="#E6D3BC" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(.9) + '" stroke-linejoin="round"/>' + line('M' + n(x - 5.4) + ',' + n(y - 18.6) + ' h10.8', '#B09376', P.lw(1.2)) + '<ellipse cx="' + n(x - 2) + '" cy="' + n(y - 8) + '" rx="2.8" ry="2" fill="#9A6B45"/><ellipse cx="' + n(x + 2.6) + '" cy="' + n(y - 6) + '" rx="2.8" ry="2" fill="#9A6B45"/><ellipse cx="' + n(x + 1) + '" cy="' + n(y - 10.6) + '" rx="2.8" ry="2" fill="#9A6B45"/>'; };
  P.KITCHEN = { U: U, V: V, H: H, BX: BX, BY: BY, BW: BW, BH: BH };
})();
