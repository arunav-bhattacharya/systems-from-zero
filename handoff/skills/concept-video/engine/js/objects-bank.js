/* iso-objects 135e877369c7: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a desk with an in-tray, a payment form, a bank.
   PRO.K: InTray, TrayFront, TraySheet, PayForm, TrayDesk, BankHouse. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, OAK = P.OAK, W = P.W, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow, STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' };
  // a sheet that lies flat: half width a, half depth b, height z, a coloured edge at its far end
  var flat = function (x, y, a, b, z, c) { var q = function (u, v) { return Q(x, y, u, v, z); }; return face([q(-a, -b), q(a, -b), q(a, b), q(-a, b)], '#fff', { w: .7 }) + face([q(-a, b * .45), q(a, b * .45), q(a, b), q(-a, b)], c || '#C3CAD8', { w: .5 }); };
  var FRONT = function (x, y) { return box(x, y, -10.2, 11, -8.5, -7.7, 1.2, 4.4, STEEL, { w: .7 }) + box(x, y, 10.2, 11, -7.7, 7.7, 1.2, 4.4, STEEL, { w: .7 }); };
  // a tray for papers. o.pile: the colours of the sheets in it, the first one lies at the bottom
  K.InTray = function (x, y, o) {
    o = o || {}; var s = box(x, y, -11, 11, -8.5, 8.5, 0, 1.2, STEEL, { w: .7 }) + box(x, y, -11, 11, 7.7, 8.5, 1.2, 7, STEEL, { w: .7 }) + box(x, y, -11, -10.2, -8.5, 7.7, 1.2, 7, STEEL, { w: .7 });
    (o.pile || []).forEach(function (c, i) { s += flat(x, y, 8.6, 6.4, 1.8 + i * 1.5, c); });
    return s + (o.front === 0 ? '' : FRONT(x, y));
  };
  K.TrayFront = function (x, y) { return FRONT(x, y); };
  K.TraySheet = function (x, y, o) { return flat(x, y, 8.6, 6.4, 1.8 + ((o || {}).i || 0) * 1.5, (o || {}).c); };
  K.PayForm = function (x, y) { return flat(x, y, 7, 8, 0, '#5E9698'); };
  // the desk of the bookkeeper: the tray at the left, a payment form at the right. o.who: the person behind it; o.pile; o.form: 1
  K.TrayDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 4, 16), a = Q(x, y, -18, 0, 28.2), b = Q(x, y, 10, -2, 28.4), s = shadow(x, y, -36, 36, -15, 15), L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' };
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    s += box(x, y, -33, 33, -11, 12, 0, 25, L) + '<g transform="' + onU(x, y, -11, 25) + '"><path d="M12,3 V24" stroke="' + HL + '" stroke-opacity=".3" stroke-width="' + lw(.8) + '"/></g>' + box(x, y, -36, 36, -14, 14, 25, 28, OAK);
    if (o.form) s += flat(b[0], b[1], 7, 8, 0, '#5E9698');
    return s + K.InTray(a[0], a[1], { pile: o.pile, front: o.front });
  };
  // a small bank with four columns
  K.BankHouse = function (x, y) {
    var S1 = { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }, C = P.T.navy, s = shadow(x, y, -50, 50, -42, 36), q = function (u, v, z) { return Q(x, y, u, v, z); }, i, g;
    s += box(x, y, -50, 50, -42, 34, 0, 3, S1) + box(x, y, -46, 46, -38, 33, 3, 6, S1) + box(x, y, -38, 38, -16, 30, 6, 54, { t: W.t, l: '#F1EEE8', r: '#DFDAD1' });
    g = r(-9, 14, 18, 34, '#3A4F7E', { s: 1 }) + '<path d="M0,14 V48" stroke="#C9D3E6" stroke-width="1"/>' + r(-31, 17, 13, 17, '#C9D3E6', { s: 1, w: .8 }) + r(18, 17, 13, 17, '#C9D3E6', { s: 1, w: .8 });
    s += '<g transform="' + onU(x, y, -16, 54) + '">' + g + '</g>';
    s += '<g transform="' + P.onV(x, y, 38, 54) + '">' + r(6, 17, 13, 17, '#B9C7DF', { s: 1, w: .8 }) + '</g>';
    for (i = 0; i < 4; i++) { var u = -34 + i * 22.6; s += box(x, y, u - 4, u + 4, -36, -28, 6, 8.6, W, { w: .7 }) + box(x, y, u - 2.9, u + 2.9, -34.9, -29.1, 8.6, 47, { t: '#fff', l: '#FBFAF7', r: '#DDD8CF' }, { w: .8 }) + box(x, y, u - 4, u + 4, -36, -28, 47, 50, W, { w: .7 }); }
    s += box(x, y, -42, 42, -38, 32, 50, 57, { t: C.t, l: '#F7F5F1', r: '#E0DBD2' });
    s += P.run(x, y, 'v', [[-44, 57], [-44, 60], [0, 83], [44, 60], [44, 57]], -40, 34, { t: '#D5DFEE', m: '#A9BAD5', d: '#8DA3C4' }, 2.4) + '<path d="' + P.poly([q(-35, -40, 59.6), q(35, -40, 59.6), q(0, -40, 77.6)], 2) + '" fill="#F1EEE8"' + P.line('#DAD6CE', .9) + '/>';
    var c = q(0, -40, 66); return s + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="4" ry="4.8" fill="' + C.t + '" stroke="' + C.m + '" stroke-width="1.2"/>';
  };
})();
