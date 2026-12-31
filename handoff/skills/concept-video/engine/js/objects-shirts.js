/* iso-objects 67c8d4a8eb93: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The T-shirts of a youth group: a shirt shop with a size chart, shirts, a tape measure, a diving suit, in the style of pro.js. PRO.K:
   ShirtShop {charts}             a shirt shop: a rail with T-shirts, a shelf with folded ones, a size chart on the wall: the scale of a list of small numbers; charts: 0, 1, 2 (one for children and one for adults)
   TeeShirt {c, s, no}            one T-shirt from the front, 74 wide, (x, y) is its middle; no: a short text on the chest, for example its size: a rounded value
   ShirtChild {tape, loose, ...}  a child in a T-shirt; tape: 1 = a tape measure around the chest (an exact number), loose: 1 = the shirt is a little too wide (the rounding error); the options of Figure
   TailorTape {}                  a rolled tape measure of a tailor with its end on the table: an exact measure
   DivingSuit {s}                 a diving suit with hood, boots and a zip on a hanger, 150 high, (x, y) is its middle: a job that needs the exact detail
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, onU = P.onU, r = P.r, n = P.n, shadow = P.shadow;
  var line = P.stroke, g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var C = { blue: '#8DA3C4', brick: '#C07F6E', teal: '#5E9698', plum: '#A394B8', olive: '#8E9F66', sage: '#93AB90', navy: '#4D659A' };
  var TEE = 'M-10,-33 Q0,-24 10,-33 L20,-30 Q25,-28.4 27.4,-24 L36.4,-9.4 Q37.4,-7.6 35.6,-6.4 L26.4,-1 Q24.8,-.2 23.8,-1.8 L20.4,-7.6 L21.2,30 Q21.2,33 18.2,33.4 Q0,35.6 -18.2,33.4 Q-21.2,33 -21.2,30 L-20.4,-7.6 L-23.8,-1.8 Q-24.8,-.2 -26.4,-1 L-35.6,-6.4 Q-37.4,-7.6 -36.4,-9.4 L-27.4,-24 Q-25,-28.4 -20,-30 Z';
  // the shirt itself; small: without the fine folds
  function tee(c, no, small) {
    var d = P.mix(c, '#2B3A5C', .3), l = P.mix(c, '#FFFFFF', .28), G = P.lin(-36, 36, [[0, P.mix(c, '#FFFFFF', .2)], [.5, c], [1, P.mix(c, '#2B3A5C', .16)]]), s;
    s = '<defs>' + G.d + '</defs><path d="' + TEE + '" transform="translate(2 3.4)" fill="#1B2B4D" fill-opacity=".2" filter="url(#' + (small ? 'hang' : 'soft2') + ')"/><path d="M-10,-33 Q0,-37 10,-33 Q0,-24 -10,-33 Z" fill="' + d + '"/><path d="' + TEE + '" fill="url(#' + G.id + ')" stroke="' + P.mix(c, '#2B3A5C', .5) + '" stroke-width="' + (small ? 1.6 : 1) + '" stroke-linejoin="round"/>';
    s += line('M-11.4,-32.4 Q0,-21.8 11.4,-32.4', l, 2.2) + line('M-20.4,-7.6 Q-20.4,-15 -21.4,-20 M20.4,-7.6 Q20.4,-15 21.4,-20', d, .9, .6);
    if (!small) s += line('M-34.6,-9.6 L-25.4,-4 M34.6,-9.6 L25.4,-4 M-20.6,29.6 Q0,32 20.6,29.6', d, .7, .6) + line('M-14,20 Q-9,24 -8,28 M14,6 Q9,11 8,17', d, 1, .28);
    return s + (no === undefined ? '' : '<text class="sign" x="0" y="13" text-anchor="middle" style="letter-spacing:0;font:700 ' + (String(no).length > 2 ? 15 : 25) + 'px Nunito,sans-serif;fill:#fff">' + no + '</text>');
  }
  K.TeeShirt = function (x, y, o) { o = o || {}; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + tee(C[o.c] || o.c || C.teal, o.no) + '</g>'; };

  // a chart on the wall: a head, a small shirt, rows with a size and its measure
  function chart(x, y, w, h, c, kid) {
    var i, s = P.hang(x, y, w, h, 2) + pr(x, y, w, h, '#fff', 2) + '<path d="M' + x + ',' + (y + 14) + ' V' + (y + 2.4) + ' q0,-2.4 2.4,-2.4 H' + (x + w - 2.4) + ' q2.4,0 2.4,2.4 V' + (y + 14) + ' Z" fill="' + c + '"/>' + g('translate(' + (x + w / 2) + ' ' + (y + 7.2) + ') scale(' + (kid ? .13 : .165) + ')', '<path d="' + TEE + '" fill="#fff"/>');
    for (i = 0; i < 5; i++) { var Y = y + 19.4 + i * (h - 23) / 5; s += '<circle cx="' + (x + 6) + '" cy="' + (Y + 2.4) + '" r="2.5" fill="' + c + '"/>' + r(x + 12, Y + .6, (w - 17) * (.52 + i * .12), 3.8, P.mix(c, '#FFFFFF', .5), { rx: 1 }); }
    return s;
  }
  K.ShirtShop = function (x, y, o) {
    o = o || {}; var U = 92, V = 52, H = 100, N = o.charts === undefined ? 1 : o.charts, i, b, w, s, c = ['teal', 'brick', 'blue', 'olive', 'plum'];
    b = line('M-80,14 V22 M2,14 V22', '#7E8CA6', 1.8) + line('M-84,22 H6', '#5A6884', 2.6);
    for (i = 0; i < 5; i++) b += line('M' + (-73 + i * 17) + ',22 q0,3 0,5 l-7,4 M' + (-73 + i * 17) + ',27 l7,4', '#7E8CA6', 1) + g('translate(' + (-73 + i * 17) + ' 49) scale(' + (.44 + (i % 2) * .04) + ' .56)', tee(C[c[i]], undefined, 1));
    if (N === 1) b += chart(24, 16, 54, 62, '#2C4273'); if (N === 2) b += chart(15, 20, 32, 56, '#47787B', 1) + chart(53, 20, 32, 56, '#2C4273');
    w = P.view(-42, 20, 44, 38, 2) + r(14, 26, 30, 3, '#C9B08F', { s: 1 }) + r(14, 48, 30, 3, '#C9B08F', { s: 1 });
    for (i = 0; i < 4; i++) w += pr(17 + (i % 2) * 13, (i < 2 ? 19 : 41), 11, 3.4, C[c[i]], 1) + pr(17 + (i % 2) * 13, (i < 2 ? 22.6 : 44.6), 11, 3.4, C[c[(i + 2) % 5]], 1);
    s = P.room(x, y, U, V, H, T.blue, b, w, null);
    // a low table with folded shirts
    s += P.shade(x, y, -66, -16, 8, 30, 0, .24) + box(x, y, -66, -16, 8, 30, 0, 21, { t: '#F6F8FB', l: '#DDE4EE', r: '#BAC5D6' }, { R: 3 }) + box(x, y, -68, -14, 6, 32, 21, 24, OAK, { R: 3 });
    for (i = 0; i < 3; i++) [0, 1, 2].forEach(function (j) { var k = C[c[(i + j) % 5]], u = -62 + i * 16; s += box(x, y, u, u + 12, 12, 26, 24 + j * 3.2, 27 + j * 3.2, { t: P.mix(k, '#FFFFFF', .34), l: k, r: P.mix(k, '#2B3A5C', .2) }, { R: 2, f: .8 }); });
    return s;
  };

  K.ShirtChild = function (x, y, o) {
    o = o || {}; var c = o.top || C.teal, d = o.topD || P.mix(c, '#2B3A5C', .25), ov = '';
    if (o.loose) {
      var L = P.lin(-9, 9, [[0, P.mix(d, '#1F2A44', .1)], [.42, P.mix(d, c, .78)], [1, P.mix(c, '#FFFFFF', .1)]]);
      ov += '<defs>' + L.d + '</defs><path d="M-6.6,-57 Q-9.4,-48 -10.4,-34 Q-10.6,-32 -8.8,-31.6 Q.2,-29.6 9.4,-31.6 Q11.2,-32 11,-34 Q10.2,-48 7.6,-57 Z" fill="url(#' + L.id + ')"/>' + line('M-8.4,-50 Q-10,-42 -10.4,-34 Q-10.6,-32 -8.8,-31.6 Q.2,-29.6 9.4,-31.6 Q11.2,-32 11,-34 Q10.4,-43 9,-50', P.mix(d, '#1F2A44', .3), .6) + line('M-9.6,-33.6 Q.2,-31.6 10.2,-33.6', d, .5, .8) + line('M-5,-45 Q-6,-40 -5.6,-35 M5.8,-47 Q7.2,-42 7,-35.4 M.8,-42 Q1.2,-39 .6,-35', d, .8, .5);
    }
    if (o.tape) ov += '<path d="M-7.9,-51.6 Q.2,-48.4 8.3,-51.6 V-48 Q.2,-44.8 -7.8,-48 Z" fill="#F4F6FA" stroke="#5A6884" stroke-width=".6" stroke-linejoin="round"/>' + line('M-5.4,-50.6 v1.8 M-3,-50 v1.2 M-.6,-49.8 v1.8 M1.8,-49.8 v1.2 M4.2,-50.2 v1.8 M6.4,-50.8 v1.2', '#2C4273', .55);
    return K.Figure(x, y, Object.assign({ child: 1, wears: 'tee', top: c, topD: d, pants: '#5A6884', pantsD: '#46536E' }, o, { over: ov + (o.over || '') }));
  };

  K.TailorTape = function (x, y) {
    var W2 = { t: '#FFFFFF', l: '#EEF1F6', r: '#CDD5E2' }, i, s = shadow(x, y, -17, 34, -13, 13), t = '', p = Q(x, y, 0, 0, 11), G;
    s += box(x, y, -2, 44, -13, -2.6, 0, 1.4, W2, { R: 1.6, f: .4 });
    for (i = 0; i < 8; i++) { var a = Q(x, y, 13 + i * 4, -13, 1.4), b = Q(x, y, 13 + i * 4, i % 2 ? -9.6 : -7.4, 1.4); t += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }
    s += line(t, '#2C4273', .9) + box(x, y, 42, 45.4, -13.4, -2.2, 0, 2.2, { t: '#D5DBE6', l: '#AEB9CC', r: '#8F9CB4' }, { R: .8, f: .4 });
    s += P.cyl(x, y, 0, 0, 13, 0, 11, W2); for (i = 0, t = ''; i < 9; i++) { G = (i * 20 + 8) * Math.PI / 180; var X = -Math.cos(G) * 18.2, Y = Math.sin(G) * 9.1; t += 'M' + n(p[0] + X) + ',' + n(p[1] + Y + 2) + ' v' + (i % 2 ? 3.6 : 6) + ' '; }
    s += line(t, '#2C4273', .9); [15, 12, 9].forEach(function (R) { s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="' + R + '" ry="' + R / 2 + '" fill="none" stroke="#9AA6BC" stroke-width=".9"/>'; });
    return s + '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="6" ry="3" fill="#46536E"/>';
  };

  K.DivingSuit = function (x, y, o) {
    o = o || {}; var A = '#3A4F7E', B = '#5E9698', dk = '#24365E', G = P.lin(-34, 34, [[0, '#566EA3'], [.5, A], [1, '#2A3C64']]), S = P.lin(-34, 34, [[0, '#7FB0AC'], [.5, B], [1, '#47787B']]), e = ' stroke="' + dk + '" stroke-width="1.1" stroke-linejoin="round"', s;
    var body = 'M-9,-46 Q-22,-45 -27,-38 Q-31,-24 -34,4 Q-34.4,8 -31,8.6 L-26.4,9 Q-24,9 -23.4,6 L-18.4,-20 Q-16.4,-6 -18.4,10 L-18.6,58 Q-18.6,61 -15.6,61 H-5.6 Q-3,61 -2.8,58 L0,20 L2.8,58 Q3,61 5.6,61 H15.6 Q18.6,61 18.6,58 L18.4,10 Q16.4,-6 18.4,-20 L23.4,6 Q24,9 26.4,9 L31,8.6 Q34.4,8 34,4 Q31,-24 27,-38 Q22,-45 9,-46 Z';
    s = '<defs>' + G.d + S.d + '</defs>' + line('M0,-78 V-84 q0,-5 4.6,-5 q4.4,0 4.4,-4 q0,-4 -4.4,-4', '#7E8CA6', 2) + '<path d="' + body + '" transform="translate(3 5)" fill="#1B2B4D" fill-opacity=".2" filter="url(#soft2)"/>';
    // the boots, then the suit, then the hood with the opening for the face
    s += ['', ' scale(-1 1)'].map(function (m) { return '<path transform="translate(0 0)' + m + '" d="M4,58 H17.4 V64 Q24,66 24.6,70 Q24.6,72.4 22,72.4 H6 Q3.6,72.4 3.6,70 Z" fill="' + dk + '" stroke="#1F2E50" stroke-width="1"/>'; }).join('');
    s += '<path d="' + body + '" fill="url(#' + G.id + ')"' + e + '/><path d="M-9,-46 Q-22,-45 -27,-38 L-20,-24 Q-10,-18 0,-18 Q10,-18 20,-24 L27,-38 Q22,-45 9,-46 Z" fill="url(#' + S.id + ')"' + e + '/>';
    s += '<path d="M-12,-46 Q-17,-58 -14,-68 Q-10,-79 0,-79 Q10,-79 14,-68 Q17,-58 12,-46 Q0,-40 -12,-46 Z" fill="url(#' + G.id + ')"' + e + '/><ellipse cx="0" cy="-62.6" rx="8.6" ry="10.4" fill="#1F2E50" stroke="#7F95BF" stroke-width="1.6"/>';
    s += line('M0,-41 V8', '#C9D3E6', 1.8) + line('M0,-41 V8', '#7E8CA6', .7) + r(-1.8, -40, 3.6, 5.6, '#EEF1F6', { s: 1, rx: 1 }) + line('M-32.6,-2 L-23.4,-.4 M32.6,-2 L23.4,-.4 M-18,52 H-3.4 M18,52 H3.4', '#7FB0AC', 2.4);
    s += pr(-15.6, 26, 10.6, 13, '#2A3C64', 4) + pr(5, 26, 10.6, 13, '#2A3C64', 4) + line('M-24,-34 Q-28,-18 -30,-6 M-15,14 V22 M-13,-66 Q-10,-75 -3,-76', '#FFFFFF', 1.3, .32);
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '</g>';
  };
})();
