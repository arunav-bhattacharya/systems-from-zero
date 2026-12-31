/* iso-objects 65cdea1f4b4b: a copy from the store (iso.py pull). Change it in the store, not here. */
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
  // the body has round corners: RD in the plan, and soft corners in the profile
  var RD = 8, pt = function (x, y, a, f) { return a.map(function (q) { return Q(x, y, q[0], q[1], q[2] === undefined ? f : q[2]); }); }, dd = function (a) { return 'M' + a.map(function (p) { return n(p[0]) + ',' + n(p[1]); }).join(' L'); };
  var BODY = { t: '#FFFFFF', l: '#EEF1F6', r: '#CDD5E2' }, RIM = '#7F8DA8', PANE = '#D6E2F0';
  var rim = function (w) { return ' stroke="' + RIM + '" stroke-width="' + lw(w || 1) + '" stroke-linejoin="round"'; };
  K.VanBack = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, A, B, -V, V), g = '', p, f;
    s += '<path d="' + P.ringD(x, y, A, B, -V, V, RD, Z0) + '" fill="#D3CEC5"' + rim(1) + '/>';
    // the far wall and the rear wall, seen from the inside, with a round corner between them
    f = P.soften([[A + RD, Z0, 0], [B - RD, Z0, 0], [B - RD, SILL, 2], [C - RD * .4, TOP, 7], [A + RD, TOP, 0]], 3).map(function (q) { return [q[0], V, q[1]]; });
    s += '<path d="' + dd(pt(x, y, f)) + ' Z" fill="#EEF0F3"' + rim(.9) + '/>' + P.side(x, y, P.arc(A + RD, V - RD, RD, 180, 90), Z0, TOP, [[x + A + V - RD, '#D9DEE7'], [x + A + RD + V, '#EEF0F3']]) + '/>';
    s += '<path d="' + dd(pt(x, y, P.soften([[-V + 4, Z0, 0], [V - RD, Z0, 0], [V - RD, TOP, 0], [-V + 4, TOP, 7]], 3).map(function (q) { return [A, q[0], q[1]]; }))) + ' Z" fill="#D9DEE7"' + rim(.9) + '/>';
    [[-56, 23], [-29, 23], [-2, 23], [25, 20]].forEach(function (q) { g += P.glass(q[0], 7, q[1], 28, PANE); });
    s += G(onU(x, y, V, TOP), g) + G(onV(x, y, A, TOP), P.glass(-16, 8, 30, 26, PANE));
    P.VAN.seat.forEach(function (q) { s += chair(x, y, q[0], q[1]); });
    if (!o.off) { s += chair(x, y, 44, 11); p = Q(x, y, 44, 11); s += K.VanGuest(p[0], p[1], { top: '#36425C', topD: '#2A3550', hair: '#8C9099', pose: 'type' }); p = Q(x, y, 55, 11, 33); s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="4" ry="6.4" fill="none" stroke="#36425C" stroke-width="2"/>'; }
    return s;
  };
  K.VanFront = function (x, y, o) {
    o = o || {}; var s = '', g, h = function (z) { return TOP - z; }, W = [[-58, -36], [-32, -10], [-6, 16]], D = [22, 41], y0 = 6, y1 = h(SILL) + 1, wh = function (u) { var p = Q(x, y, u, -V, Z0 - 1); return P.wheel(p[0], p[1], 9.6, { arch: 1 }); };
    // a window: a hole with round corners in the wall
    var hole = function (l, R) { return ' M' + P.soften(l, R).map(function (q) { return n(q[0]) + ',' + n(q[1]); }).join(' L') + ' Z'; }, rect = function (a, b, c, d) { return [[a, c], [a, d], [b, d], [b, c]]; };
    var cab = [[45, y0], [45, y1], [B - RD - 1.6, y1], [B - RD - 2.4, h(SILL) - 1], [C - RD - 1, y0]], holes = W.map(function (w) { return rect(w[0], w[1], y0, y1); }).concat([cab, o.door ? rect(D[0], D[1], 4, h(Z0) - 5) : rect(D[0] + 1.6, D[1] - 1.6, y0, y1)]);
    // the lower part: one band that goes round the two corners, with the stripe on it
    var low = function (z0, z1, l, r2, more) { return P.side(x, y, P.arc(A + RD, -V + RD, RD, 225, 270).concat(P.arc(B - RD, -V + RD, RD, 270, 360), P.arc(B - RD, V - RD, RD, 0, 45)), z0, z1, [[x + A - V + 4, P.mix(l, r2, .3)], [x + A + RD - V, l], [x + B - RD - V, l], [x + B - V + RD, r2], [x + B + V - RD, r2], [x + B + V - 4, P.mix(r2, '#2B3A5C', .06)]]) + (more || '') + '/>'; };
    var bot = '<path d="' + P.strip(x, y, A, B, -V, V, RD, Z0, SILL - 8) + '" fill="none"' + rim(1.6) + '/>' + low(Z0, SILL - 8, BODY.l, BODY.r) + low(20, 26, '#40568A', '#2C4273');
    if (o.door) { var id = P.newId(); bot = '<defs><clipPath id="' + id + '"><path clip-rule="evenodd" d="M-9999,-9999 H9999 V9999 H-9999 Z ' + dd(pt(x, y, [[D[0], -V, Z0 + 5], [D[1], -V, Z0 + 5], [D[1], -V, SILL], [D[0], -V, SILL]])) + ' Z"/></clipPath></defs><g clip-path="url(#' + id + ')">' + bot + '</g>'; }
    s += bot;
    // the side near us above it, with its windows cut out, and the round corner at the rear
    s += P.side(x, y, P.arc(A + RD, -V + RD, RD, 225, 270), SILL - 6, TOP, [[x + A - V + 4, P.mix(BODY.l, BODY.r, .3)], [x + A + RD - V, BODY.l]]) + '/>' + ln(dd([Q(x, y, A + RD * .2929, -V + RD * .2929, Z0 + 3), Q(x, y, A + RD * .2929, -V + RD * .2929, TOP)]), RIM, lw(1.5));
    g = '<path fill-rule="evenodd" d="' + hole([[A + RD - .2, h(TOP), 0], [A + RD - .2, h(SILL - 6), 0], [B - RD, h(SILL - 6), 0], [B - RD, h(SILL), 0], [C - RD, h(TOP), 3]], 3) + holes.map(function (l, i) { return o.door && i === 4 ? hole([[D[0], 4], [D[0], h(SILL - 6), 0], [D[1], h(SILL - 6), 0], [D[1], 4]], 3.4) : hole(l, 3.4); }).join('') + '" fill="' + BODY.l + '"/>' + '<path d="' + holes.map(function (l) { return hole(l, 3.4); }).join('') + '" fill="#D6E2F0" fill-opacity=".20"' + rim(.9) + '/>';
    if (o.door) g += r(D[0] + 1, h(Z0) - 5, D[1] - D[0] - 2, 4, '#A9B2C4', { s: 1, rx: 1.4 }); else g += '<rect x="' + D[0] + '" y="3.4" width="' + (D[1] - D[0]) + '" height="' + (h(Z0) - 6) + '" rx="3" fill="none"' + rim(.8) + '/>' + ln('M' + (D[0] + 3) + ',' + (h(SILL) + 5.4) + ' h5', '#6E7C98', 1.8);
    s += G(onU(x, y, -V, TOP), g) + wh(-44) + wh(49);
    // the front: a wide window that goes round the corner and leans back
    var bow = function (u, z) { return pt(x, y, P.arc(u - RD, -V + RD, RD, 270, 360).concat(P.arc(u - RD, V - RD, RD, 0, 45)), z); };
    s += '<path d="' + dd(bow(B, SILL - 6).concat(bow(B, SILL).reverse())) + ' Z" fill="' + BODY.r + '"/><path d="' + dd(bow(B, SILL).concat(bow(C, TOP).reverse())) + ' Z" fill="#BFD0E4" fill-opacity=".5"' + rim(1) + '/>' + ln(dd([Q(x, y, B - RD, -V, SILL), Q(x, y, C - RD, -V, TOP)]), '#F6F8FB', 2.6);
    s += G(onV(x, y, B, SILL), '<rect x="-16" y="4" width="5.4" height="5" rx="2" fill="#FFF7DF"' + rim(.8) + '/><rect x="10.6" y="4" width="5.4" height="5" rx="2" fill="#FFF7DF"' + rim(.8) + '/><rect x="-6.6" y="4.4" width="13.2" height="4" rx="1.6" fill="#8390AA"/><rect x="' + (-V + 5) + '" y="16.4" width="' + (2 * V - 10) + '" height="5" rx="2.4" fill="#5A6884"/>');
    // the rim of the roof; the roof is open, so that we see the seats
    s += '<path fill-rule="evenodd" d="' + P.ringD(x, y, A, C, -V, V, RD, TOP) + ' ' + P.ringD(x, y, A + 3.6, C - 4.4, -V + 3.2, V - 3.2, RD - 3, TOP) + '" fill="#FFFFFF"' + rim(1.7) + ' paint-order="stroke"/>';
    return s;
  };
  K.VanMini = function (x, y, o) { o = o || {}; var s = K.VanBack(x, y, o), k = o.n === undefined ? 8 : o.n; P.VAN.seat.forEach(function (q, i) { if (o.at ? o.at.indexOf(i) >= 0 : i < k) { var p = Q(x, y, q[0], q[1]); s += K.VanGuest(p[0], p[1], LOOK[i]); } }); return s + K.VanFront(x, y, o); };
  K.StopSign = function (x, y) {
    var s = shadow(x, y, -3, 3, -3, 3) + box(x, y, -1.6, 1.6, -1.6, 1.6, 0, 74, { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' }, { w: .7 }) + box(x, y, -13, 13, -1.6, 1.6, 62, 88, { t: '#5A6884', l: '#2C4273', r: '#24365E' });
    return s + G(onU(x, y, -1.6, 88), '<path d="M-8,8 h12 l4,5 v5 h-16 Z" fill="#fff"/><path d="M-5.6,10 h4 v3.4 h-4 Z M.6,10 h2.8 l2.4,3.4 h-5.2 Z" fill="#2C4273"/><circle cx="-4" cy="18.4" r="2.1" fill="#fff" stroke="#2C4273"/><circle cx="4.4" cy="18.4" r="2.1" fill="#fff" stroke="#2C4273"/>');
  };
  K.StopGround = function (x, y, o) {
    o = o || {}; var U0 = o.U0 || -168, U1 = o.U1 || 108, V0 = -104, KB = -33, V1 = o.wall ? 66 : 44, bh = P.base((U1 - U0) / 2, (V1 - V0) / 2), s = shadow(x, y + bh, U0, U1, V0, V1), i, g = '', H = 118;
    s += box(x, y, U0, U1, V0, V1, -bh, 0, { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' }) + qd(x, y, [[U0, KB], [U1, KB], [U1, 40], [U0, 40]], '#DDE0E6', { s: 0 }) + qd(x, y, [[U0, KB - 3], [U1, KB - 3], [U1, KB], [U0, KB]], '#FFFFFF', { o: .35 });
    for (i = U0 + 34; i < U1; i += 34) s += ln('M' + Q(x, y, i, V0).map(n) + ' L' + Q(x, y, i, KB - 3).map(n), '#DED8CD', .9);
    if (!o.wall) return s;
    // the front of the airport: a long glass wall and a sign with a plane
    s += box(x, y, U0, U1, 54, 66, 0, H, { t: '#C9D8EA', l: '#EEF1F6', r: '#D5DAE4' });
    for (i = U0 + 8; i < U1 - 20; i += 27) g += P.glass(i, 34, 24, H - 38, '#CFDDEC');
    g += r(U0, 26, U1 - U0, 4, '#8DA3C4') + r(-128, 3, 118, 21, '#2C4273', { rx: 2 }) + '<text x="-58" y="18.6" text-anchor="middle" class="sign" style="font:700 14px Nunito,sans-serif;fill:#fff">Airport</text><path transform="translate(-104 13.6) scale(.8)" d="M-10,1 L-2,-1 L2,-10 H5 L3,-1.4 L9,-2.4 L11.4,-6 H13.4 L12.4,0 L13.4,6 H11.4 L9,2.4 L3,1.4 L5,10 H2 L-2,1 Z" fill="#fff"/>';
    return s + G(onU(x, y, 54, H), g) + box(x, y, U0 - 2, U1 + 2, 52, 68, H, H + 4, { t: '#A9BAD4', l: '#8DA3C4', r: '#6E86AB' });
  };
})();
