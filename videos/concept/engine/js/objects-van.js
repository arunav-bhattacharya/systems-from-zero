/* Thin-line objects: a shuttle van with eight seats, a stop with a sign.
   PRO.K: VanGuest, VanBack, VanFront, VanMini, StopSign, StopGround. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var ln = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var A = -68, B = 66, C = 55, V = 25, Z0 = 8, SILL = 32, TOP = 72, SEAT = { t: '#A9BDDA', l: '#8DA3C4', r: '#6E86AB' }, WALL = { t: '#FFFFFF', l: '#F7F5F1', r: '#E6E3DD' };
  var G = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, qd = function (x, y, a, f, o) { return face(a.map(function (p) { return Q(x, y, p[0], p[1], p[2] || 0); }), f, o); };
  var LOOK = [{ top: '#B79A72', topD: '#977C58', hair: '#7A4A2E' }, { top: '#5E9698', topD: '#47787B', hair: '#2F2A2A', long: 1 }, { top: '#8A8F9C', topD: '#6F7482', hair: '#B9B4AB' }, { top: '#93AB90', topD: '#748D72', hair: '#241D1B', skin: '#8A5F47', skinD: '#744D38' }, { top: '#C48C7D', topD: '#A06353', hair: '#2B2523', long: 1 }, { top: '#A394B8', topD: '#84749B', hair: '#B08A5A', long: 1 }, { top: '#46536E', topD: '#36425C', hair: '#8A6A4A' }, { top: '#D3BFA6', topD: '#BCA688', hair: '#3A2F2B', skin: '#8A5F47', skinD: '#744D38', long: 1 }, { top: '#7F9158', topD: '#677843', hair: '#4A3325' }];
  P.VAN = { seat: [[-52, 11], [-52, -11], [-28, 11], [-28, -11], [-4, 11], [-4, -11], [20, 11], [20, -11]], door: [36, -42], look: LOOK, A: A, B: B, V: V };
  function chair(x, y, u, v) { var c = SEAT; return box(x, y, u - 9, u + 8, v - 8, v + 8, 11, 16, c, { w: .8 }) + box(x, y, u - 12, u - 8.5, v - 8, v + 8, 13, 43, c, { w: .8 }); }
  K.VanGuest = function (x, y, o) { return '<g transform="translate(' + n(x) + ' ' + n(y - 16 + 28.8) + ') scale(.8)">' + K.Figure(0, 0, Object.assign({}, o, { sit: 1 })) + '</g>'; };
  K.VanBack = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, A, B, -V, V), g = '', w = '', i, p;
    s += qd(x, y, [[A, -V, Z0], [B, -V, Z0], [B, V, Z0], [A, V, Z0]], '#D9D3C8');
    // the far wall and the rear wall, seen from the inside
    s += qd(x, y, [[A, V, Z0], [B, V, Z0], [B, V, SILL], [C, V, TOP], [A, V, TOP]], '#ECEAE5');
    [[-61, 25], [-33, 25], [-5, 25], [23, 25]].forEach(function (q) { g += r(q[0], 6, q[1], 32, '#D6E2F0', { s: 1, rx: 1.5, w: .7 }); });
    s += G(onU(x, y, V, TOP), g) + qd(x, y, [[A, -V, Z0], [A, V, Z0], [A, V, TOP], [A, -V, TOP]], '#E2E5EB') + G(onV(x, y, A, TOP), r(-19, 7, 38, 28, '#D6E2F0', { s: 1, rx: 1.5, w: .7 }));
    P.VAN.seat.forEach(function (q) { s += chair(x, y, q[0], q[1]); });
    if (!o.off) { s += chair(x, y, 46, 11); p = Q(x, y, 46, 11); s += K.VanGuest(p[0], p[1], { top: '#36425C', topD: '#2A3550', hair: '#8C9099', pose: 'type' }); p = Q(x, y, 57, 11, 33); s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="4" ry="6.4" fill="none" stroke="#36425C" stroke-width="1.8"/>'; }
    return s;
  };
  K.VanFront = function (x, y, o) {
    o = o || {}; var s = '', g, h = function (z) { return TOP - z; }, hole = function (a, b, c, d) { return ' M' + a + ',' + c + ' V' + d + ' H' + b + ' V' + c + ' Z'; }, W = [[-62, -37], [-33, -8], [-4, 21]], D = [25, 47], y0 = 6, y1 = h(SILL) - 1;
    var cab = ' M51,' + y0 + ' V' + y1 + ' H63.6 L54.4,' + y0 + ' Z', d = 'M' + A + ',' + h(TOP) + ' H' + C + ' L' + B + ',' + h(SILL) + ' V' + h(Z0) + ' H' + A + ' Z' + W.map(function (w) { return hole(w[0], w[1], y0, y1); }).join('') + cab + (o.door ? hole(D[0], D[1], 4, h(Z0) - 1) : hole(D[0] + 2.4, D[1] - 2.4, y0, y1));
    // the side near us, with its windows cut out
    g = '<path fill-rule="evenodd" d="' + d + '" fill="' + WALL.l + '" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + lw(1) + '" stroke-linejoin="round"/>';
    g += W.map(function (w) { return r(w[0], y0, w[1] - w[0], y1 - y0, 'rgba(214,226,240,.20)'); }).join('');
    g += r(A + .4, h(27), o.door ? D[0] - A - .4 : D[0] - A, 6, '#3A4F7E') + (o.door ? '' : r(D[0], h(27), D[1] - D[0], 6, '#3A4F7E')) + r(D[1], h(27), B - D[1] - .4, 6, '#3A4F7E');
    if (o.door) g += r(D[0], h(Z0) - 4.4, D[1] - D[0], 4.4, '#A9B2C4', { s: 1, w: .7 }); else g += r(D[0], 3, D[1] - D[0], h(Z0) - 5, 'none', { s: 1, rx: 1.5, w: .8, o: .6 }) + ln('M' + (D[0] + 4) + ',' + (h(SILL) + 4.4) + ' h5', '#8792A8', 1.8);
    [-44, 40 + 16].forEach(function (u, i) { u = i ? 57 - 3 : u; g += '<circle cx="' + u + '" cy="' + (h(Z0) + 1) + '" r="10.4" fill="#2B3650" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/><circle cx="' + u + '" cy="' + (h(Z0) + 1) + '" r="4.6" fill="#C9D1DF"/>'; });
    s += G(onU(x, y, -V, TOP), g);
    // the front: the lower part, two lamps, the wide window that leans back
    s += qd(x, y, [[B, -V, Z0], [B, V, Z0], [B, V, SILL], [B, -V, SILL]], WALL.r) + G(onV(x, y, B, SILL), r(-V, 5, 2 * V, 6, '#2A3C64') + '<circle cx="' + (-V + 7) + '" cy="17" r="3.2" fill="#fff" stroke="#8792A8"/><circle cx="' + (V - 7) + '" cy="17" r="3.2" fill="#fff" stroke="#8792A8"/>' + r(-11, 15, 22, 5, '#fff', { s: 1, w: .6 }));
    s += '<g opacity=".5">' + qd(x, y, [[B, -V, SILL], [B, V, SILL], [C, V, TOP], [C, -V, TOP]], '#BFD0E4', { s: 0 }) + '</g>' + qd(x, y, [[B, -V, SILL], [B, V, SILL], [C, V, TOP], [C, -V, TOP]], 'none');
    // the rim of the roof; the roof is open, so that we see the seats
    var m = function (a) { return 'M' + a.map(function (q) { var p = Q(x, y, q[0], q[1], TOP); return n(p[0]) + ',' + n(p[1]); }).join(' L') + ' Z'; };
    s += '<path fill-rule="evenodd" d="' + m([[A, -V], [C, -V], [C, V], [A, V]]) + ' ' + m([[A + 4, -V + 3], [C - 6, -V + 3], [C - 6, V - 3], [A + 4, V - 3]]) + '" fill="#fff" stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + lw(1) + '" stroke-linejoin="round"/>';
    return s;
  };
  K.VanMini = function (x, y, o) { o = o || {}; var s = K.VanBack(x, y, o), k = o.n === undefined ? 8 : o.n; P.VAN.seat.forEach(function (q, i) { if (o.at ? o.at.indexOf(i) >= 0 : i < k) { var p = Q(x, y, q[0], q[1]); s += K.VanGuest(p[0], p[1], LOOK[i]); } }); return s + K.VanFront(x, y, o); };
  K.StopSign = function (x, y) {
    var s = shadow(x, y, -3, 3, -3, 3) + box(x, y, -1.6, 1.6, -1.6, 1.6, 0, 74, { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' }, { w: .7 }) + box(x, y, -13, 13, -1.6, 1.6, 62, 88, { t: '#5A6884', l: '#2C4273', r: '#24365E' });
    return s + G(onU(x, y, -1.6, 88), '<path d="M-8,8 h12 l4,5 v5 h-16 Z" fill="#fff"/><path d="M-5.6,10 h4 v3.4 h-4 Z M.6,10 h2.8 l2.4,3.4 h-5.2 Z" fill="#2C4273"/><circle cx="-4" cy="18.4" r="2.1" fill="#fff" stroke="#2C4273"/><circle cx="4.4" cy="18.4" r="2.1" fill="#fff" stroke="#2C4273"/>');
  };
  K.StopGround = function (x, y, o) {
    o = o || {}; var U0 = o.U0 || -168, U1 = o.U1 || 108, V0 = -104, KB = -33, V1 = o.wall ? 66 : 44, s = shadow(x, y + 5, U0, U1, V0, V1), i, g = '', H = 118;
    s += box(x, y, U0, U1, V0, V1, -5, 0, { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' }) + qd(x, y, [[U0, KB], [U1, KB], [U1, 40], [U0, 40]], '#DDE0E6', { s: 0 }) + qd(x, y, [[U0, KB - 3], [U1, KB - 3], [U1, KB], [U0, KB]], '#FFFFFF', { o: .35 });
    for (i = U0 + 34; i < U1; i += 34) s += ln('M' + Q(x, y, i, V0).map(n) + ' L' + Q(x, y, i, KB - 3).map(n), '#DED8CD', .9);
    if (!o.wall) return s;
    // the front of the airport: a long glass wall and a sign with a plane
    s += box(x, y, U0, U1, 54, 66, 0, H, { t: '#C9D8EA', l: '#EEF1F6', r: '#D5DAE4' });
    for (i = U0 + 8; i < U1 - 20; i += 27) g += P.glass(i, 34, 24, H - 38, '#CFDDEC');
    g += r(U0, 26, U1 - U0, 4, '#8DA3C4') + r(-128, 3, 118, 21, '#2C4273', { rx: 2 }) + '<text x="-58" y="18.6" text-anchor="middle" class="sign" style="font:700 14px Nunito,sans-serif;fill:#fff">Airport</text><path transform="translate(-104 13.6) scale(.8)" d="M-10,1 L-2,-1 L2,-10 H5 L3,-1.4 L9,-2.4 L11.4,-6 H13.4 L12.4,0 L13.4,6 H11.4 L9,2.4 L3,1.4 L5,10 H2 L-2,1 Z" fill="#fff"/>';
    return s + G(onU(x, y, 54, H), g) + box(x, y, U0 - 2, U1 + 2, 52, 68, H, H + 4, { t: '#A9BAD4', l: '#8DA3C4', r: '#6E86AB' });
  };
})();
