/* iso-objects 0915d0d85f8a: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Apples that a person sorts by hand on a farm, in the style of pro.js. PRO.K:
   SortTable {n}               a long table with a raised edge and a green cloth, with n apples on it (0 to 12): the place where each apple is looked at. Stand a person behind it. The answers that wait for a judge
   AppleNear {k, r, c, bare}      one apple from near, r is its radius (25), (x, y) its foot; k: 'good' | 'soft' (a brown soft spot) | 'under' (the spot is below, only its edge shows) | 'hole' (a hole of a worm); c: red, green, pale; bare: 1 = no shadow. An answer that is good or has a fault
   CrateNear {sign, c}            an open crate from near with paper inside and room for eight large apples; sign: a word on its front ('Market'); c: 'oak' | 'dark'. The pile of a verdict. PRO.crateSpot(i) gives the foot of apple i (0 to 7, 0 to 3 is the back row) from the middle of the crate
   CheckBook {c}                  a closed notebook with a band and an empty label, that lies flat: the right answers of the owner (the labels)
   SortPlate {r}                  a white plate from near for one large apple, (x, y) its middle: one place in a taste test
   Loaded after objects-farm.js (P.apple). The projection is the same: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, shadow = P.shadow, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var WOOD = { t: '#DDC3A0', l: '#C7A67F', r: '#A98862' }, DARK = { t: '#CDAE8A', l: '#AD8C68', r: '#8C6D4E' };

  K.SortTable = function (x, y, o) {
    o = o || {}; var U = 54, V = 17, H = 27, k = o.n === undefined ? 9 : o.n, s = shadow(x, y, -U, U, -V, V), i, q, L = [];
    [[-U + 3, V - 8], [U - 8, V - 8], [-U + 3, -V + 3], [U - 8, -V + 3]].forEach(function (p) { s += box(x, y, p[0], p[0] + 5, p[1], p[1] + 5, 0, H - 3, WOOD, { R: 1.4, f: .6 }); });
    s += box(x, y, -U, U, -V, V, H - 5, H + 2, WOOD, { R: 3, f: 1 }) + P.well(x, y, -U + 2.6, U - 2.6, -V + 2.6, V - 2.6, H + 2, 3, 1.6, '#A98862', '#A9BFA4');
    for (i = 0; i < k; i++) { q = Q(x, y, -43 + (i % 6) * 17 + (i > 5 ? 5 : 0), i > 5 ? -6.5 : 7, H); L.push(q); }
    L.sort(function (a, b) { return a[1] - b[1]; }).forEach(function (a, j) { s += '<ellipse cx="' + n(a[0]) + '" cy="' + n(a[1] + 1.4) + '" rx="5.6" ry="2.6" fill="#1B2B4D" fill-opacity=".2"/>' + P.apple(a[0], a[1] - 3, 5, j % 4 === 2 ? 'green' : 'red'); });
    return s;
  };

  // a large apple with a thin line: PRO.apple is for the small ones
  var TONE = { red: ['#E3A092', '#C4685D', '#9A4A41'], green: ['#CDD9AA', '#A1B370', '#7B8D4E'], pale: ['#E8D8C5', '#D0B396', '#A98B6F'] };
  function body(x, y, R, c) {
    var a = TONE[c], G = P.rg(x - R * .35, y - R * .4, R * 1.55, [[0, a[0]], [.55, a[1]], [1, a[2]]]), q = function (u, v) { return n(x + u * R) + ',' + n(y + v * R); };
    return '<defs>' + G.d + '</defs><path d="M' + q(0, -.72) + ' C' + q(.5, -1.12) + ' ' + q(1.12, -.7) + ' ' + q(1, .1) + ' C' + q(.9, .9) + ' ' + q(.35, 1.06) + ' ' + q(0, .92) + ' C' + q(-.35, 1.06) + ' ' + q(-.9, .9) + ' ' + q(-1, .1) + ' C' + q(-1.12, -.7) + ' ' + q(-.5, -1.12) + ' ' + q(0, -.72) + ' Z" fill="url(#' + G.id + ')" stroke="' + P.mix(a[2], '#2B3A5C', .25) + '" stroke-width="' + n(.7 + R * .018) + '"/><path d="M' + q(-.26, -.7) + ' Q' + q(0, -.5) + ' ' + q(.26, -.7) + '" fill="none" stroke="' + a[2] + '" stroke-width="' + n(R * .06) + '" stroke-linecap="round"/>' + line('M' + q(0, -.62) + ' Q' + q(.02, -.95) + ' ' + q(.24, -1.2), '#6F5640', R * .11);
  }

  K.AppleNear = function (x, y, o) {
    o = o || {}; var R = o.r || 25, cy = y - R * .84, k = o.k, s = o.bare ? '' : '<ellipse cx="' + n(x + R * .14) + '" cy="' + n(y - R * .02) + '" rx="' + n(R * .92) + '" ry="' + n(R * .34) + '" fill="#1B2B4D" fill-opacity=".24" filter="url(#soft2)"/>', p, id;
    // a leaf behind the stem, then the apple with a soft light
    s += '<path d="M' + n(x + R * .2) + ',' + n(cy - R * 1.04) + ' q' + n(R * .24) + ',' + n(-R * .44) + ' ' + n(R * .74) + ',' + n(-R * .34) + ' q' + n(-R * .16) + ',' + n(R * .44) + ' ' + n(-R * .74) + ',' + n(R * .34) + ' Z" fill="#8BA987" stroke="#567556" stroke-width="' + n(Math.max(.6, R * .04)) + '" stroke-linejoin="round"/>';
    s += body(x, cy, R, o.c || 'red') + '<path d="M' + n(x - R * .68) + ',' + n(cy - R * .06) + ' Q' + n(x - R * .7) + ',' + n(cy - R * .48) + ' ' + n(x - R * .36) + ',' + n(cy - R * .6) + '" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width="' + n(R * .11) + '" stroke-linecap="round"/>';
    if (k === 'soft' || k === 'under') {
      p = k === 'soft' ? [x + R * .38, cy + R * .04, .44, .4] : [x + R * .22, cy + R * .84, .42, .22];
      id = 'sp' + n(R) + '_' + (K.AppleNear.i = (K.AppleNear.i || 0) + 1);
      s += '<clipPath id="' + id + '"><ellipse cx="' + n(x) + '" cy="' + n(cy + R * .02) + '" rx="' + n(R * .95) + '" ry="' + n(R * .93) + '"/></clipPath><g clip-path="url(#' + id + ')"><g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ') scale(' + n(R * p[2]) + ' ' + n(R * p[3]) + ')"><path d="M-.9,-.2 C-.85,-.95 -.1,-1.1 .45,-.85 C1.05,-.6 1.1,.15 .8,.6 C.4,1.1 -.3,1 -.65,.7 C-1,.4 -.95,.1 -.9,-.2 Z" fill="#9C6B47" fill-opacity=".8"/><path d="M-.55,-.1 C-.5,-.6 0,-.7 .35,-.5 C.7,-.3 .7,.2 .45,.45 C.1,.75 -.55,.5 -.55,-.1 Z" fill="#7A5238" fill-opacity=".85"/></g></g>';
    }
    if (k === 'hole') s += '<circle cx="' + n(x + R * .4) + '" cy="' + n(cy - R * .02) + '" r="' + n(R * .25) + '" fill="#D9B48E" stroke="#8C5A40" stroke-width="' + n(R * .05) + '"/><circle cx="' + n(x + R * .42) + '" cy="' + n(cy) + '" r="' + n(R * .16) + '" fill="#46332A"/>';
    return s;
  };

  var S = 44; P.crateSpot = function (i) { return [(((i % 4) - 1.5) + (i < 4 ? .5 : -.5)) * S, (((i % 4) - 1.5) - (i < 4 ? .5 : -.5)) * S / 2 + 4]; };
  K.CrateNear = function (x, y, o) {
    // (x, y) is the middle of the paper inside, so that apples stand on it
    o = o || {}; var c = o.c === 'dark' ? DARK : WOOD, U = 97, V = 53, H = 46, Y = y + H - 9, s = shadow(x, Y, -U, U, -V, V), f, e = P.mix(c.r, '#2B3A5C', .12);
    s += box(x, Y, -U, U, -V, V, 0, H, c, { R: 6, f: 2 }) + P.well(x, Y, -U + 5.5, U - 5.5, -V + 5.5, V - 5.5, H, 9, 3.4, P.mix(c.r, '#6B5A48', .4), '#EFE7DA');
    f = function (w) { return line('M' + (-w + 6) + ',15.5 H' + (w - 6) + ' M' + (-w + 6) + ',30.5 H' + (w - 6), e, 1.8); };
    s += g(onU(x, Y, -V, H), f(U) + '<g fill="' + e + '"><circle cx="' + (-U + 11) + '" cy="8" r="1.8"/><circle cx="' + (-U + 11) + '" cy="38" r="1.8"/><circle cx="' + (U - 11) + '" cy="8" r="1.8"/><circle cx="' + (U - 11) + '" cy="38" r="1.8"/></g>' + (o.sign ? r(-50, 7, 100, 32, '#fff', { s: 1, w: .9, rx: 5 }) + '<text class="sign" x="0" y="31" text-anchor="middle" style="letter-spacing:0;font:700 24px Nunito,sans-serif;fill:#2C4273">' + o.sign + '</text>' : ''));
    return s + g(onV(x, Y, U, H), f(V) + r(-15, 19, 30, 8, '#6B5A48', { rx: 4 }));
  };

  K.CheckBook = function (x, y, o) {
    var C = { green: { t: '#93AB90', l: '#7C9679', r: '#62805F' }, navy: { t: '#5A6884', l: '#2C4273', r: '#24365E' } }[(o && o.c) || 'green'], s = shadow(x, y, -20, 20, -15, 15) + box(x, y, -20, 20, -15, 15, 0, 1.6, C, { R: 2.6, f: .3 }) + box(x, y, -18.6, 19, -13.8, 14, 1.6, 6.2, { t: '#F6F8FB', l: '#EDEFF3', r: '#D6DCE6' }, { R: 1.4, f: 0 });
    s += g(onU(x, y, -13.8, 6.2), line('M-17,1.6 H17.4 M-17,3.2 H17.4', '#B4BDCC', .5)) + box(x, y, -20, 20, -15, 15, 6.2, 8, C, { R: 2.6, f: .6 });
    return s + P.plate(x, y, -9, 7, -8, 9, 8.2, '#FBFAF7', { R: 1.6, e: .7 }) + P.seg(x, y, [[-5.5, -4.5, 8.3, -5.5, 5.5, 8.3], [-1, -4.5, 8.3, -1, 3, 8.3]]).replace(/^/, '<path fill="none" stroke="#8793AC" stroke-width="1" stroke-linecap="round" d="') + '"/>' + P.plate(x, y, 13, 15.6, -15, 15, 8.3, '#46536E', { R: .6 });
  };

  K.SortPlate = function (x, y, o) {
    var R = o && o.r || 46; return '<ellipse cx="' + n(x + 3) + '" cy="' + n(y + 8) + '" rx="' + R + '" ry="' + n(R * .46) + '" fill="#1B2B4D" fill-opacity=".22" filter="url(#soft2)"/><ellipse cx="' + n(x) + '" cy="' + n(y + 4) + '" rx="' + R + '" ry="' + n(R * .46) + '" fill="#C3CEDF" stroke="#8F9CB4" stroke-width="1.2"/><ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + R + '" ry="' + n(R * .46) + '" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="1.2"/><ellipse cx="' + n(x) + '" cy="' + n(y + 1) + '" rx="' + n(R * .68) + '" ry="' + n(R * .29) + '" fill="#EDF1F7" stroke="#CDD5E2" stroke-width="1"/>';
  };
})();
