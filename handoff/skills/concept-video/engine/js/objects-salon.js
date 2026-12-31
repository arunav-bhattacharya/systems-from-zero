/* iso-objects a8848b50cb2a: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a hair salon: chairs, stylists, the front desk, the box of client cards.
   PRO.K: Salon, SalonSeat, Stylist, CardBox, SalonDesk. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow, onU = P.onU;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; }, edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + lw(w || 1) + '" stroke-linejoin="round"'; };
  var CH = { t: '#6D7A95', l: '#56637F', r: '#46536E' };
  K.Salon = function (x, y) {
    var U = 122, V = 72, H = 98, g = '', w, p = Q(x, y, -106, 54);
    [2, 82].forEach(function (u) {
      g += r(u - 19, 13, 38, 50, '#D8C6AE', { s: 1, rx: 3 }) + r(u - 16.4, 15.6, 32.8, 44.8, '#DCE9F0', { s: 1, rx: 2, o: .4 }) + '<path d="M' + (u - 12) + ',56 L' + (u + 5) + ',17 H' + (u + 12) + ' L' + (u - 5) + ',56 Z" fill="#fff" fill-opacity=".6"/>';
      g += [[-15, 7, '#A394B8'], [-9.6, 5.4, '#E9DDCD'], [8, 6.4, '#8DA3C4'], [13, 5, '#93AB90']].map(function (b) { return r(u + b[0] - 2, 68 - b[1], 4, b[1], b[2], { s: 1, w: .6, rx: 1 }); }).join('') + r(u - 21, 68, 42, 3, '#C0AD95', { s: 1 });
    });
    g += r(-92, 18, 50, 30, '#fff', { s: 1, rx: 1 }) + line('M-86,26 h22 M-86,32.6 h26 M-86,39.2 h18', '#A9B5CD', 2) + line('M-52,26 h4 M-52,32.6 h4 M-52,39.2 h4', '#A06353', 2);
    w = r(-44, 20, 60, H - 20, '#D9C7AC', { s: 1 }) + r(-41, 23, 26, H - 23, '#CFDCED', { s: 1 }) + r(-13, 23, 26, H - 23, '#CFDCED', { s: 1 }) + line('M-18,58 V68 M-10,58 V68', '#8A6F55', 2);
    return P.room(x, y, U, V, H, T.plum, g, w, 0) + P.plant(p[0], p[1]);
  };
  K.SalonSeat = function (x, y, o) {
    o = o || {}; var s = '<ellipse cx="' + n(x + 2) + '" cy="' + n(y + 2) + '" rx="18" ry="8" fill="#17233F" fill-opacity=".16" filter="url(#soft2)"/>', w = o.who, c = o.cape || '#E7E1EE';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="13" ry="6" fill="#C9D0DC"' + edge(.8) + '/><path d="M' + n(x - 2.4) + ',' + n(y) + ' v-14 h4.8 v14 Z" fill="#A9B2C4"' + edge(.7) + '/>';
    s += box(x, y, -10, 9, -9, 9, 13, 19, CH, { w: .8 });
    // the back of the chair at the left, behind the person who looks to the right
    s += box(x, y, -13, -8.4, -9, 9, 17, 46, CH, { w: .8 });
    if (!w) return s;
    var f = '<g transform="translate(1 14)">' + K.Figure(0, 0, Object.assign({}, w, { sit: 'legs', pose: 'stand' }, o.long ? { cut: 'long' } : o.mid ? { cut: 'bob' } : {})) + '</g>';
    // the cape: from the neck over the arms and the knees
    f += '<path d="M-1.6,-51.6 Q-9.4,-50 -10.4,-42 L-11.6,-22 Q-11.6,-19.6 -9,-18.6 Q0,-14.4 10,-12.6 L20,-14 Q22.4,-15 21.8,-18 Q17,-28 13,-40 Q11.8,-49.4 6.6,-51.6 Q2.6,-49.4 -1.6,-51.6 Z" fill="' + c + '"' + edge(.9) + '/>' + line('M4.6,-43 Q5.6,-29 12,-19 M-4,-43 Q-5.4,-30 -4.4,-20', '#B9AECB', lw(1));
    if (o.long) f += '<path d="M-3.4,-62 Q-9.8,-52 -8.4,-34 Q-4,-30.4 .2,-33.6 Q1.6,-48 -.4,-60 Z" fill="' + P.mix(w.hair || '#3A2F2B', '#14100E', .14) + '"/>' + line('M-5,-54 Q-6.6,-44 -5.6,-36 M-2.4,-54 Q-3,-44 -2.4,-36', P.mix(w.hair || '#3A2F2B', '#FFFFFF', .35), .6);
    return s + '<g transform="translate(' + n(x) + ' ' + n(y - 1) + ')">' + f + '</g>';
  };
  K.Stylist = function (x, y, o) {
    o = o || {}; var w = o.who || {}, p = o.pose || 'stand', f = { pose: p, slip: o.slip, paper: o.paper, apron: w.apron || '#46536E' }, s;
    // the scissors, in the hand that works
    if (p === 'hold') f.thing = line('M16.4,-50 L21.6,-61 M18.2,-49.6 L18.6,-62', '#8792A8', 1.5) + '<circle cx="15.8" cy="-47.8" r="1.7" fill="none" stroke="#46536E" stroke-width="1.1"/><circle cx="19.2" cy="-47.4" r="1.7" fill="none" stroke="#46536E" stroke-width="1.1"/>';
    s = K.Figure(0, 0, Object.assign({}, w, f));
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + s + '</g>';
  };
  K.CardBox = function (x, y, o) {
    o = o || {}; var m = o.n || 6, s = shadow(x, y, -11, 11, -8, 8), i, v, C = ['#8DA3C4', '#93AB90', '#C48C7D', '#A394B8', '#C9B08F', '#7FA7A8'];
    var card = function (v, z, c) { return face([Q(x, y, -9, v, z), Q(x, y, 9, v, z), Q(x, y, 9, v, z + 13), Q(x, y, -9, v, z + 13)], '#fff', { w: .8 }) + face([Q(x, y, -9, v, z + 10.4), Q(x, y, 9, v, z + 10.4), Q(x, y, 9, v, z + 13), Q(x, y, -9, v, z + 13)], c, { w: .6 }); };
    s += box(x, y, -11, 11, -8, 8, 0, 9, { t: '#8A7256', l: OAK.l, r: OAK.r }, { w: .8 });
    for (i = 0; i < m; i++) { v = 6 - i * (12 / (m - 1 || 1)); s += card(v, o.up && i === m - 3 ? 11 : 3, o.up && i === m - 3 ? '#2C4273' : C[i % 6]); }
    return s + face([Q(x, y, -11, -8, 9), Q(x, y, 11, -8, 9), Q(x, y, 11, -8, 0), Q(x, y, -11, -8, 0)], OAK.l, { w: .8 }) + face([Q(x, y, 11, -8, 9), Q(x, y, 11, 8, 9), Q(x, y, 11, 8, 0), Q(x, y, 11, -8, 0)], OAK.r, { w: .8 }) + face([Q(x, y, -4, -8, 6.6), Q(x, y, 4, -8, 6.6), Q(x, y, 4, -8, 3), Q(x, y, -4, -8, 3)], '#fff', { w: .6 });
  };
  K.SalonDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 2, 22), a = Q(x, y, -14, 1, 37), b = Q(x, y, 17, -3, 37), s = shadow(x, y, -36, 36, -13, 13);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ')">' + K.Figure(0, 0, Object.assign({ flip: 1 }, o.who)) + '</g>';
    s += box(x, y, -33, 33, -10, 10, 0, 34, { t: OAK.t, l: '#F4F1EB', r: '#DDD8CF' }) + '<g transform="' + onU(x, y, -10, 34) + '">' + r(-33, 0, 66, 5, T.plum.m) + '<path d="M-11,5 V34 M11,5 V34" stroke="' + HL + '" stroke-opacity=".2" stroke-width="' + lw(.8) + '"/></g>' + box(x, y, -36, 36, -13, 13, 34, 37, OAK);
    s += '<g transform="translate(' + n(a[0]) + ' ' + n(a[1]) + ') scale(.86)">' + K.CardBox(0, 0, { n: 6, up: o.up }) + '</g>';
    s += face([Q(b[0], b[1], -8, -5), Q(b[0], b[1], 6, -5), Q(b[0], b[1], 6, 6), Q(b[0], b[1], -8, 6)], '#fff', { w: .8 }) + line('M' + n(Q(b[0], b[1], 9, -5)[0]) + ',' + n(Q(b[0], b[1], 9, -5)[1]) + ' l8,-3', '#2C4273', 1.6);
    return s;
  };
})();
