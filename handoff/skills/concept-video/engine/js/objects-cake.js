/* iso-objects 8ffd34a2857f: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a cake shop with its kitchen: oven, work tables, cakes, boxes, a timer.
   PRO.K: TierCake, CakeShop, CakeOven, NutChest, KitchenTimer, ShopTable, CakeBox, BoxFront. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var RED = '#C07F6E';
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + P.lw(w || .9) + '" stroke-linejoin="round"'; };
  var STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' }, CUP = { t: '#EDE6DA', l: '#F4F1EB', r: '#DDD5C8' }, WHITE = { t: '#FFFFFF', l: '#F7F4EE', r: '#E3DDD2' };
  T.rose = { t: '#EAD8D6', m: '#B98F8C', d: '#9A716F', g: '#E3C9C0' };
  var U = 150, V = 72, H = 100;

  // ---- one round cake with 1 to 3 layers. (x, y) is the middle of its plate; the lowest layer is 2 * rx wide
  K.TierCake = function (x, y, o) {
    o = o || {}; var rx = o.rx || 17, q = .42, z = rx / 17, N = o.tiers || 3, h = (o.h || [.62, .54, .5]).map(function (a) { return a * rx; }), rr = [1, .73, .47], c = o.c || '#FBF6EE', d = o.d || '#E9DFD0', f = o.f || '#C99A94', s = '', b = y, i, j, R, a, id;
    s += '<ellipse cx="' + n(x + 2 * z) + '" cy="' + n(y + 3 * z) + '" rx="' + n(rx * 1.32) + '" ry="' + n(rx * 1.3 * q) + '" fill="#17233F" fill-opacity=".12" filter="url(#soft2)"/><ellipse cx="' + n(x) + '" cy="' + n(y + 1.4 * z) + '" rx="' + n(rx * 1.24) + '" ry="' + n(rx * 1.24 * q) + '" fill="#E1DCD2"' + edge() + '/><ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx * 1.24) + '" ry="' + n(rx * 1.24 * q) + '" fill="#fff"' + edge() + '/>';
    for (i = 0; i < N; i++) {
      R = rx * rr[i]; a = '';
      a += '<path d="M' + n(x - R) + ',' + n(b - h[i]) + ' V' + n(b) + ' A' + n(R) + ',' + n(R * q) + ' 0 0 0 ' + n(x + R) + ',' + n(b) + ' V' + n(b - h[i]) + ' Z" fill="' + c + '"' + edge(1) + '/><path d="M' + n(x + R * .5) + ',' + n(b - h[i] + R * q * .84) + ' V' + n(b + R * q * .84) + ' A' + n(R) + ',' + n(R * q) + ' 0 0 0 ' + n(x + R) + ',' + n(b) + ' V' + n(b - h[i]) + ' Z" fill="' + d + '" fill-opacity=".55"/>';
      a += '<ellipse cx="' + n(x) + '" cy="' + n(b - h[i]) + '" rx="' + n(R) + '" ry="' + n(R * q) + '" fill="#FFFFFF"' + edge(1) + '/>';
      var M = Math.max(7, Math.round(R / z * .8)); for (j = 0; j <= M; j++) { var t = Math.PI * (j / M); a += '<circle cx="' + n(x - R * Math.cos(t)) + '" cy="' + n(b + R * q * Math.sin(t)) + '" r="' + n(1.25 * z) + '" fill="' + (o.pipe || f) + '"/>'; }
      if (o.tilt && i === N - 1) a = '<g transform="rotate(' + o.tilt + ' ' + n(x + R) + ' ' + n(b) + ')">' + a + '</g>';
      s += a; b -= h[i];
    }
    R = rx * rr[N - 1];
    if (o.nuts) s += [[-.55, 0], [-.2, -.24], [.24, -.24], [.58, 0], [.26, .2], [-.24, .22], [0, 0]].map(function (p) { return '<ellipse cx="' + n(x + p[0] * R) + '" cy="' + n(b + p[1] * R - 1 * z) + '" rx="' + n(2 * z) + '" ry="' + n(1.4 * z) + '" fill="#9A6B45" stroke="#6E4A2E" stroke-width="' + n(.45 * z) + '"/>'; }).join('');
    else if (!o.bare && !o.tilt) s += [[-2.4, 0], [2.4, 0], [0, -2.2], [0, 1.4]].map(function (p) { return '<circle cx="' + n(x + p[0] * z) + '" cy="' + n(b + (p[1] - 1.4) * z) + '" r="' + n(1.9 * z) + '" fill="' + f + '"' + edge(.5) + '/>'; }).join('') + '<circle cx="' + n(x) + '" cy="' + n(b - 1.8 * z) + '" r="' + n(1.3 * z) + '" fill="#F3E3C8"/>' + line('M' + n(x - 5.4 * z) + ',' + n(b + .6 * z) + ' q' + n(-2.4 * z) + ',' + n(.2 * z) + ' ' + n(-3.4 * z) + ',' + n(-1.6 * z) + ' M' + n(x + 5.4 * z) + ',' + n(b + .6 * z) + ' q' + n(2.4 * z) + ',' + n(.2 * z) + ' ' + n(3.4 * z) + ',' + n(-1.6 * z), '#93AB90', n(1.4 * z));
    if (o.words) o.words.forEach(function (w, i) { K.TierCake.id = (K.TierCake.id || 0) + 1; id = 'tc' + K.TierCake.id; var ty = y - h[0] + (o.fs || 24) * 1.12 + i * (o.fs || 24) * 1.16; s += '<path id="' + id + '" d="M' + n(x - rx * .98) + ',' + n(ty) + ' A' + n(rx) + ',' + n(rx * q) + ' 0 0 0 ' + n(x + rx * .98) + ',' + n(ty) + '" fill="none"/><text style="font-size:' + (o.fs || 24) + 'px;font-weight:650;fill:' + (o.wc || '#8E4636') + '" text-anchor="middle"><textPath href="#' + id + '" startOffset="50%">' + w + '</textPath></text>'; });
    return s;
  };
  // ---- the room: oven and counter along the back wall, a timer, a shelf with tins, photos of cakes on the left wall, a door at the right
  K.CakeShop = function (x, y, o) {
    o = o || {}; var g, w, s, i, q, tin = function (u, h, a, c) { return r(u, h - a, 13, a, c, { s: 1, w: .7, rx: 1 }) + r(u - .8, h - a - 2, 14.6, 2.6, '#8792A8', { s: 1, w: .6, rx: .8 }); };
    g = r(-66, 30, 92, 2.6, '#C0AD95', { s: 1 }) + tin(-62, 30, 12, '#C9D3E6') + tin(-45, 30, 9, '#E3C6BD') + [[-26, 14], [-10, 11], [4, 8]].map(function (a) { return '<path d="M' + a[0] + ',30 v-7 h' + a[1] + ' v7 Z" fill="#D9DEE8"' + edge(.7) + '/><ellipse cx="' + (a[0] + a[1] / 2) + '" cy="23" rx="' + a[1] / 2 + '" ry="1.8" fill="#EEF1F6"' + edge(.7) + '/>'; }).join('');
    g += '<g transform="translate(62 30)">' + K.KitchenTimer(0, 0, { s: .72, a: 40 }) + '</g>';                                         // the timer on the wall
    g += r(92, 22, 40, H - 22, '#B98F8C', { s: 1 }) + P.glass(97, 28, 30, 42, '#D6E2F0') + '<circle cx="98" cy="80" r="2" fill="#F7F5F1"/>';  // the door
    w = [[-58, 14], [-36, 14], [-14, 14], [-58, 38], [-36, 38], [-14, 38]].map(function (p, i) { return r(p[0], p[1], 17, 19, '#fff', { s: 1, w: .8 }) + r(p[0] + 2, p[1] + 2, 13, 12, ['#E4ECEF', '#EFE4E2', '#E6ECDD'][i % 3]) + r(p[0] + 5, p[1] + 9, 7, 4, '#fff', { s: 1, w: .5 }) + r(p[0] + 6.4, p[1] + 5.6, 4.2, 3.4, '#fff', { s: 1, w: .5 }); }).join('') + r(18, 16, 40, 38, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M38,16 V54" stroke="#F7F5F1" stroke-width="2"/>';
    s = P.room(x, y, U, V, H, T.rose, g, w, null);
    // the oven: two doors, one above the other
    q = Q(x, y, -115, 58); s += K.CakeOven(q[0], q[1]);
    // the counter with a mixer, a bowl and the closed box
    s += box(x, y, -88, 74, 50, 70, 0, 31, CUP) + box(x, y, -89, 75, 48, 70, 31, 33.4, STEEL) + '<g transform="' + onU(x, y, 50, 31) + '">' + [-61, -34, -7, 20, 47].map(function (u) { return line('M' + u + ',1 V29', '#C9C0B2', P.lw(.8)); }).join('') + [-74, -48, -20, 6, 34, 60].map(function (u) { return line('M' + (u - 3) + ',6 h7', '#8792A8', P.lw(1.3)); }).join('') + '</g>';
    q = Q(x, y, -62, 59, 33.4); s += box(q[0], q[1], -8, 8, -5, 5, 0, 3, STEEL) + box(q[0], q[1], -8, -3, -4, 4, 3, 22, STEEL) + box(q[0], q[1], -9, 8, -4, 4, 22, 29, STEEL) + '<path d="M' + n(q[0] - 2) + ',' + n(q[1] - 12) + ' q8,3 16,0 q-1,12 -8,12 q-7,0 -8,-12 Z" fill="#EEF1F6"' + edge(.8) + '/>';
    if (o.nuts !== 0) { q = Q(x, y, 48, 58, 33.4); s += K.NutChest(q[0], q[1], { s: .62 }); }
    return s;
  };
  // an oven with two doors, one above the other: 46 wide, 24 deep, 66 high
  K.CakeOven = function (x, y) { return box(x, y, -23, 23, -12, 12, 0, 66, STEEL) + '<g transform="' + onU(x, y, -12, 66) + '">' + [6, 35].map(function (h) { return r(-18, h, 36, 20, '#5A6884', { s: 1, rx: 1.4 }) + r(-14, h + 4, 28, 12, '#D9A27E', { rx: 1, s: 1, w: .5 }) + line('M-16,' + (h - 2.2) + ' h32', '#5A6884', P.lw(1.4)); }).join('') + '</g>'; };
  // the closed box with nuts: a lid, a lock, one nut on its front
  K.NutChest = function (x, y, o) { var z = (o && o.s) || 1, c = { t: '#E3D3C0', l: '#D3BFA6', r: '#BCA688' }; return box(x, y, -17 * z, 17 * z, -11 * z, 11 * z, 0, 20 * z, c) + box(x, y, -18 * z, 18 * z, -12 * z, 12 * z, 20 * z, 25 * z, { t: '#EBDFCF', l: '#C9B497', r: '#B09B7C' }) + '<g transform="' + onU(x, y, -12 * z, 25 * z) + ' scale(' + z + ')">' + r(-3.6, 3, 7.2, 8, '#5A6884', { s: 1, rx: 1, w: .7 }) + '<circle cx="0" cy="6.6" r="1.2" fill="#fff"/><ellipse cx="-10" cy="16" rx="3.4" ry="2.3" fill="#9A6B45"/><ellipse cx="10" cy="16" rx="3.4" ry="2.3" fill="#9A6B45"/></g>'; };
  // a round kitchen timer; o.a: the hand in degrees
  K.KitchenTimer = function (x, y, o) { var z = (o && o.s) || 1, s = '', i; for (i = 0; i < 12; i++) s += '<path d="M0,-11.4 V-9.4" stroke="#8793AC" stroke-width="1" transform="rotate(' + i * 30 + ')"/>'; return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ')"><circle r="15" fill="#C48C7D"' + edge() + '/><circle r="12.4" fill="#fff"' + edge(.6) + '/><path d="M0,0 L0,-12.4 A12.4,12.4 0 0 1 10.7,6.2 Z" fill="#EBD3CB"/>' + s + '<path d="M0,0 V-9" stroke="#2C4273" stroke-width="2" stroke-linecap="round" transform="rotate(' + ((o && o.a) || 0) + ')"/><circle r="1.8" fill="#2C4273"/></g>'; };
  // a work table, 28 high
  K.ShopTable = function (x, y) { var a = 21, b = 14, s = shadow(x, y, -a, a, -b, b), L = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }; [[-a + 2, b - 4], [a - 4.6, b - 4], [-a + 2, -b + 1.6], [a - 4.6, -b + 1.6]].forEach(function (p) { s += box(x, y, p[0], p[0] + 2.6, p[1], p[1] + 2.6, 0, 25, L); }); return s + box(x, y, -a, a, -b, b, 25, 28, OAK); };
  // a white cake box with a ribbon; o.open: the lid is up
  K.CakeBox = function (x, y, o) {
    o = o || {}; var z = o.s || 1, a = 15 * z, h = (o.h || 26) * z, rb = '#B98F8C';
    if (o.open) return face([Q(x, y, -a, a, h), Q(x, y, a, a, h), Q(x, y, a, a + 8 * z, h + 24 * z), Q(x, y, -a, a + 8 * z, h + 24 * z)], '#fff') + face([Q(x, y, -a, a), Q(x, y, a, a), Q(x, y, a, a, h), Q(x, y, -a, a, h)], '#E3DDD2') + face([Q(x, y, -a, -a), Q(x, y, -a, a), Q(x, y, -a, a, h), Q(x, y, -a, -a, h)], '#EDE8DF');
    return box(x, y, -a, a, -a, a, 0, h, WHITE) + '<g transform="' + onU(x, y, -a, h) + '">' + r(-2 * z, 0, 4 * z, h, rb) + '</g><g transform="' + onV(x, y, a, h) + '">' + r(-2 * z, 0, 4 * z, h, rb, {}) + '</g>' + face([Q(x, y, -2 * z, -a, h), Q(x, y, 2 * z, -a, h), Q(x, y, 2 * z, a, h), Q(x, y, -2 * z, a, h)], rb, { s: 0 }) + face([Q(x, y, -a, -2 * z, h), Q(x, y, a, -2 * z, h), Q(x, y, a, 2 * z, h), Q(x, y, -a, 2 * z, h)], rb, { s: 0 });
  };
  K.BoxFront = function (x, y, o) { var a = 15 * (o.s || 1), h = (o.h || 26) * (o.s || 1); return face([Q(x, y, -a, -a), Q(x, y, a, -a), Q(x, y, a, -a, h), Q(x, y, -a, -a, h)], WHITE.l) + face([Q(x, y, a, -a), Q(x, y, a, a), Q(x, y, a, a, h), Q(x, y, a, -a, h)], WHITE.r); };
})();
