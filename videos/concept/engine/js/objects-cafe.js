/* The café of Emma. PRO.K:
   Cafe {th: theme}           the room with counter, coffee machine, blackboard, window, plant
   CafeTable {r}, CafeChair {back: 0}, Seated {who, flip}   a round table, a chair, a person on a chair who looks to the right
   Waiter {dish, pose, flip}, Dish {dish: soup | pasta | salad | pie, steam, s}
   CvPile {n, w}              a pile of n sheets that lies on a table or a counter; the top one has a small portrait
   Cv {s, who}                one sheet, seen from the front: portrait and lines */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, W = P.W, box = P.box, onU = P.onU, r = P.r, n = P.n, HL = P.HL;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  function disc(x, y, a, f, w) { return '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(a * 1.414) + '" ry="' + n(a * .707) + '" fill="' + f + '"' + (w === 0 ? '' : edge(w)) + '/>'; }

  // ---- the dishes: (x, y) is the middle of the plate
  K.Dish = function (x, y, o) {
    var s = '', i, d = o.dish;
    if (d === 'soup') {
      s = '<ellipse cx="0" cy="2.4" rx="13" ry="5.6" fill="#E9E4DB"' + edge(.8) + '/><path d="M-9.6,-4.4 Q-9,3.6 -3.4,4.2 H3.4 Q9,3.6 9.6,-4.4 Z" fill="#F7F5F1"' + edge() + '/><ellipse cx="0" cy="-4.4" rx="9.6" ry="4.2" fill="#FFFFFF"' + edge() + '/><ellipse cx="0" cy="-4" rx="7.8" ry="3.1" fill="#BE6F5B"/><path d="M-3,-4.4 q2,-1.4 4,-.2 q1.6,1 3,-.2" fill="none" stroke="#EBD3CB" stroke-width="1" stroke-linecap="round"/>';
      if (o.steam) s += line('M-3.4,-10 q-2,-3 0,-5.6 q2,-2.6 0,-5.4 M2.8,-10 q-2,-3 0,-5.6 q2,-2.6 0,-5.4', '#B9C1D0', 1.2);
    } else {
      s = '<ellipse cx="0" cy="1.6" rx="14" ry="6.4" fill="#DDD8CF"' + edge(.8) + '/><ellipse cx="0" cy="0" rx="14" ry="6.4" fill="#FFFFFF"' + edge() + '/><ellipse cx="0" cy="0" rx="9.6" ry="4.2" fill="#F4F1EB"/>';
      if (d === 'pasta') { s += '<path d="M-8,0 Q-7.4,-7 0,-7.6 Q7.4,-7 8,0 Q0,4.4 -8,0 Z" fill="#E9DCC0"' + edge(.9) + '/>' + line('M-6,-1 q3,-4.6 6,-2.6 q3.4,2.2 6,-1 M-5,1 q4,-3 7,-.6 M-3,-5.4 q3,1.6 6,-.2', '#BCA688', .9) + '<circle cx="1" cy="-6.4" r="1.6" fill="#BE6F5B"/><circle cx="-2.4" cy="-4.4" r="1.2" fill="#BE6F5B"/>'; }
      if (d === 'salad') { [[-5, -1.4, -24], [5, -1.6, 24], [-1.6, -4.6, -8], [2.4, -4, 14], [0, -.4, 0]].forEach(function (q, j) { s += '<ellipse cx="' + q[0] + '" cy="' + q[1] + '" rx="4.8" ry="3" transform="rotate(' + q[2] + ' ' + q[0] + ' ' + q[1] + ')" fill="' + (j % 2 ? '#93AB90' : '#B4C7A8') + '"' + edge(.7) + '/>'; }); s += '<circle cx="-3.4" cy="-3" r="1.7" fill="#BE6F5B"/><circle cx="4" cy="-2.4" r="1.7" fill="#BE6F5B"/>'; }
      if (d === 'pie') {
        s += '<path d="M-10,-4.6 L-8.4,1.2 Q0,5.4 8.4,1.2 L10,-4.6 Z" fill="#C9A67C"' + edge() + '/><ellipse cx="0" cy="-4.8" rx="10.4" ry="4.5" fill="#E3C9A2"' + edge() + '/><ellipse cx="0" cy="-5" rx="7.8" ry="3.1" fill="#A77A8C"/>' + line('M-7,-6 L3,-2.4 M-4,-7.4 L6.6,-3.8 M7,-6 L-3,-2.4 M4,-7.4 L-6.6,-3.8', '#E3C9A2', 1.7);
        if (o.steam) s += line('M-3.4,-11 q-2,-3 0,-5.6 q2,-2.6 0,-5.4 M2.8,-11 q-2,-3 0,-5.6 q2,-2.6 0,-5.4', '#B9C1D0', 1.2);
      }
    }
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.s ? ' scale(' + o.s + ')' : '') + '">' + s + '</g>';
  };
  // ---- a round café table, 27 high
  K.CafeTable = function (x, y, o) {
    var a = (o && o.r) || 17;
    return '<ellipse cx="' + (x + 3) + '" cy="' + (y + 5) + '" rx="' + n(a * 1.3) + '" ry="' + n(a * .66) + '" fill="#17233F" fill-opacity=".15" filter="url(#soft2)"/>' + disc(x, y, 7.4, '#8792A8') + '<rect x="' + (x - 1.9) + '" y="' + (y - 26) + '" width="3.8" height="26" fill="#A9B2C4"' + edge(.8) + '/>' +
      '<path d="M' + n(x - a * 1.414) + ',' + (y - 27) + ' v2.6 a' + n(a * 1.414) + ',' + n(a * .707) + ' 0 0 0 ' + n(a * 2.828) + ',0 v-2.6 Z" fill="' + OAK.r + '"' + edge() + '/>' + disc(x, y - 27, a, OAK.t);
  };
  // a chair whose back is at the left (its person looks to the right); o.flip: the other way
  K.CafeChair = function (x, y, o) {
    var c = { t: OAK.t, l: OAK.l, r: OAK.r }, s = '<ellipse cx="' + (x + 2) + '" cy="' + (y + 3) + '" rx="17" ry="8" fill="#17233F" fill-opacity=".13" filter="url(#soft2)"/>', g = '';
    [[-7, 6], [6, 6], [-7, -7], [6, -7]].forEach(function (p) { s += box(x, y, p[0], p[0] + 1.6, p[1], p[1] + 1.6, 0, 16, c, { w: .7 }); });
    s += box(x, y, -8.4, 8.4, -8.4, 8.4, 16, 18.4, c, { w: .8 });
    g = box(x, y, -8.4, -6.4, -8.4, 8.4, 24, 42, { t: OAK.t, l: OAK.l, r: '#DCCDB8' }, { w: .8 }) + box(x, y, -8.4, -6.8, -8.4, -6.8, 18, 25, c, { w: .7 }) + box(x, y, -8.4, -6.8, 6.8, 8.4, 18, 25, c, { w: .7 });
    return o && o.back === 0 ? s : s + g;
  };
  // a person on a chair, who looks to the right. o.who: the options of Figure
  K.Seated = function (x, y, o) {
    var w = Object.assign({ sit: 1, pose: 'type' }, o.who), pants = w.pants || '#36425C', pd = w.pantsD || '#2B3650', f;
    f = line('M-3,-21 L12,-18 L12.6,-1', pd, 6.4) + '<path d="M9.6,-1.4 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/><g transform="translate(-1 16)">' + K.Figure(0, 0, w) + '</g>' + line('M1,-19 L16,-16 L16.6,2', pants, 6.6) + '<path d="M13.6,1.6 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y - 1) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + K.CafeChair(-2, 0, {}) + f + '</g>';
  };
  // a waiter with a white shirt and an apron; o.dish: the plate in the hand
  K.Waiter = function (x, y, o) {
    var s = K.Figure(0, 0, { pose: o.pose || 'walk', top: '#F1EEE8', topD: '#C9CEDA', hair: '#241D1B', skin: '#A97C5F', skinD: '#946A50', pants: '#36425C', pantsD: '#2B3650' });
    s += '<path d="M-7.2,-45 L7,-45 L8.4,-17 Q0,-14.6 -6.8,-17 Z" fill="#6E7F9E"' + edge(.8) + '/>' + line('M6.6,-56.5 L10,-48 L17.4,-48.6', '#F1EEE8', 5) + line('M4.6,-53.6 L8.6,-45.8 L16,-46.2', '#B9C1D0', P.lw(.9)) + '<circle cx="17.4" cy="-48.6" r="2.4" fill="#A97C5F"/>';
    if (o.dish) s += K.Dish(24, -52.5, { dish: o.dish, steam: 1, s: .86 });
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + s + '</g>';
  };
  // ---- the café: a counter with a coffee machine and cups along the back wall, a blackboard, a wide window, a plant
  K.Cafe = function (x, y, o) {
    var U = 116, V = 76, H = 98, g, w, s, c = T[(o && o.th) || 'olive'], a, b, i, DK = { t: '#5A6884', l: '#46536E', r: '#36425C' }, ST = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' };
    g = r(-92, 20, 62, 34, '#3A4866', { s: 1, rx: 1.5 }) + '<path d="M-85,28 h30 M-85,35 h40 M-85,42 h26" stroke="#C9D3E6" stroke-width="2" stroke-linecap="round"/><path d="M-41,28 h5 M-41,35 h5 M-41,42 h5" stroke="#E3C6BD" stroke-width="2" stroke-linecap="round"/>';
    g += r(-14, 32, 76, 2.6, '#C0AD95', { s: 1 }) + [-10, 0, 10, 20].map(function (u, j) { return '<path d="M' + u + ',25 h7 l-1,7 h-5 Z" fill="' + (j % 2 ? '#C9D3E6' : '#F7F5F1') + '" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.7) + '"/>'; }).join('') + [36, 45, 54].map(function (u, j) { return r(u, 20, 6, 12, ['#DDE4CB', '#EBD3CB', '#C9D3E6'][j], { s: 1, w: .7, rx: 1 }) + r(u + .8, 18, 4.4, 2.4, '#C0AD95', { s: 1, w: .6 }); }).join('') + r(-14, 54, 76, 2.6, '#C0AD95', { s: 1 }) + [-8, 6, 20].map(function (u) { return '<ellipse cx="' + (u + 5) + '" cy="50" rx="5.6" ry="4" fill="#fff" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(.7) + '"/>'; }).join('') + r(38, 44, 8, 10, '#B4C7A8', { s: 1, w: .7, rx: 1 }) + r(50, 42, 6, 12, '#F7F5F1', { s: 1, w: .7, rx: 1 });
    w = r(-58, 18, 88, 46, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-57,63.5 V52 q8,-10 16,-2 q6,-9 14,-1 q9,-8 16,0 q8,-7 14,0 q8,-6 26,2 V63.5 Z" fill="#C6DAD8"/><path d="M-29,18 V64 M1,18 V64" stroke="#F7F5F1" stroke-width="2.2"/>' + r(-60, 64, 92, 2.6, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, c, g, w, null);
    s += P.plant ? P.plant(Q(x, y, -100, -58)[0], Q(x, y, -100, -58)[1]) : '';
    // the counter
    s += P.shadow(x, y, -84, 62, 40, 62) + box(x, y, -84, 62, 42, 62, 0, 30, { t: W.t, l: '#F4F1EB', r: '#DDD8CF' }) + '<g transform="' + onU(x, y, 42, 30) + '">' + r(-84, 0, 146, 4.6, c.m) + '<path d="M-47.5,4.6 V30 M-11,4.6 V30 M25.5,4.6 V30" stroke="' + HL + '" stroke-opacity=".22" stroke-width="' + P.lw(.8) + '"/></g>' + box(x, y, -86, 64, 40, 64, 30, 32.6, OAK);
    // the coffee machine, a pie under glass, a stack of plates
    b = Q(x, y, -60, 53, 32.6); s += box(b[0], b[1], -11, 11, -6, 6, 0, 19, ST) + '<g transform="' + onU(b[0], b[1], -6, 19) + '">' + r(-8, 3, 16, 5, '#5A6884', { rx: 1 }) + r(-6, 10, 4, 4.6, '#36425C') + r(2, 10, 4, 4.6, '#36425C') + '</g>' + box(b[0], b[1], -9, 9, -4, 4, 19, 21, DK, { w: .7 });
    b = Q(x, y, -4, 52, 32.6); s += K.Dish(b[0], b[1], { dish: 'pie' }) + '<path d="M' + n(b[0] - 12.4) + ',' + n(b[1] - 1) + ' v-7 a12.4,11 0 0 1 24.8,0 v7" fill="#D5DFEE" fill-opacity=".35"' + edge(.8) + '/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 20.4) + '" r="1.7" fill="#fff"' + edge(.8) + '/>';
    b = Q(x, y, 32, 52, 32.6); for (i = 0; i < 4; i++) s += disc(b[0], b[1] - i * 1.8, 6.4, '#FFFFFF', .7);
    return s;
  };
  // ---- a pile of sheets: (x, y) is the middle of its foot on the table
  K.CvPile = function (x, y, o) {
    var m = o.n || 6, h = Math.max(1, m * (o.h || .5)), s = box(x, y, -5.6, 5.6, -7.6, 7.6, 0, h, { t: '#FFFFFF', l: '#EFEBE3', r: '#DDD8CF' }, { w: .8 }), i, p;
    for (i = 1; i < Math.min(9, h / 1.6); i++) { p = i * h / Math.min(9, h / 1.6); s += '<path d="M' + n(Q(x, y, -5.6, -7.6, p)[0]) + ',' + n(Q(x, y, -5.6, -7.6, p)[1]) + ' L' + n(Q(x, y, 5.6, -7.6, p)[0]) + ',' + n(Q(x, y, 5.6, -7.6, p)[1]) + ' L' + n(Q(x, y, 5.6, 7.6, p)[0]) + ',' + n(Q(x, y, 5.6, 7.6, p)[1]) + '" fill="none" stroke="' + HL + '" stroke-opacity=".2" stroke-width="' + P.lw(.6) + '"/>'; }
    [-4.6, -2.4, -.2, 2, 4.2].forEach(function (v, j) { var a = Q(x, y, -3.8, v, h), b = Q(x, y, j ? 3.6 : .4, v, h); s += line('M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]), j ? '#C9D0DE' : '#8793AC', j ? .9 : 1.5); });
    return s;
  };
  // ---- one CV from the front, 60 x 78 around (0, 0)
  K.Cv = function (x, y, o) {
    var w = o.who || {}, s = '<rect x="-30" y="-39" width="60" height="78" rx="4" fill="#fff" stroke="#8793AC" stroke-width="' + P.lw(1.1) + '"/><rect x="-23" y="-32" width="20" height="23" rx="2.5" fill="#E4E9F2"/><path d="M-22,-9.2 q0,-8 9,-8 q9,0 9,8 Z" fill="' + (w.top || '#8DA3C4') + '"/><circle cx="-13" cy="-21.6" r="5" fill="' + (w.skin || '#E3B99A') + '"/><path d="M-18.4,-21.6 q-.4,-6.8 5.4,-6.8 q5.8,0 5.4,6.8 q-2,-3.8 -5.4,-3.8 q-3.4,0 -5.4,3.8 Z" fill="' + (w.hair || '#5B4436') + '"/>';
    s += '<rect x="2" y="-30" width="20" height="4.4" rx="2.2" fill="#8793AC"/><rect x="2" y="-21" width="16" height="3.2" rx="1.6" fill="#C9D0DE"/><rect x="2" y="-14" width="18" height="3.2" rx="1.6" fill="#C9D0DE"/>';
    [0, 8, 16, 24, 31].forEach(function (q, i) { s += '<rect x="-23" y="' + (q - 1) + '" width="' + [45, 38, 43, 30, 36][i] + '" height="3.2" rx="1.6" fill="#D5DAE4"/>'; });
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.s ? ' scale(' + o.s + ')' : '') + '">' + s + '</g>';
  };
})();
