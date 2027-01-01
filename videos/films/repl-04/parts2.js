/* The living room of the comparison (steps 3 and 4): a blue vase on a table before a large mirror, a shelf with a photo album, a camera with a red light.
   Drawn with the shapes of the shared store (PRO). The picture in the mirror is calculated: a point at v stands again at 2V - v, so it goes up and to the right on the page.
   t.room(x, y, z)   the room; K.WallCam = the camera on its wall; t.shelfAlbum is a part of its own
   t.inMirror(x, y, z, s)   s = a drawing in the units of the room, cut by the edge of the mirror
   t.at3(u, v, h)   a place of the room in its own units; t.MV   the way from a thing to its picture in the mirror */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, n = P.n, box = P.box, r = P.r, U = 125, V = 58, H = 98, tv = 34, d = V - tv, M = { u0: -14, u1: 96, z0: 3, z1: 92 };
  t.MV = [2 * d, -d];
  t.at3 = function (u, v, z) { return Q(0, 0, u, v, z); };
  t.TB = { u0: -46, u1: 17, z: 26, v: tv };      // the table
  // the table on its own: also its picture in the mirror
  var table = function (x, y, v) { var a = t.TB, s = ''; [[a.u0 + 4, v + 8], [a.u1 - 4, v + 8], [a.u0 + 4, v - 8], [a.u1 - 4, v - 8]].forEach(function (q) { s += box(x, y, q[0] - 2, q[0] + 2, q[1] - 2, q[1] + 2, 0, a.z - 3, { t: '#D8C2A0', l: '#CDB28A', r: '#A98D66' }, { R: 1 }); }); return s + box(x, y, a.u0, a.u1, v - 11, v + 11, a.z - 4, a.z, { t: '#EBDCC4', l: '#D3BC97', r: '#B2976F' }, { R: 5 }); };
  // the room without the things that move: floor, walls, window, the mirror with the picture of the table, the table, the shelf
  K.MirrorRoom = function (x, y, o) {
    o = o || {}; var c = T.blue, g, w, s, p = function (u, z) { var q = Q(x, y, u, V, z); return n(q[0]) + ',' + n(q[1]); }, id = P.newId();
    // the mirror on the back wall: its frame, its glass
    g = P.hang(M.u0 - 5, H - M.z1 - 5, M.u1 - M.u0 + 10, M.z1 - M.z0 + 8, 4) + r(M.u0 - 5, H - M.z1 - 5, M.u1 - M.u0 + 10, M.z1 - M.z0 + 8, '#B2976F', { s: 1, rx: 3 }) + r(M.u0, H - M.z1, M.u1 - M.u0, M.z1 - M.z0, '#DDE8F4', { s: 1, rx: 1 }) + '<rect x="' + M.u0 + '" y="' + (H - 52) + '" width="' + (M.u1 - M.u0) + '" height="' + (52 - M.z0) + '" fill="#D5DAE2"/>';
    // the shelf with the album
    g += P.hang(-98, 46, 52, 5, 1) + r(-100, 44, 56, 5, '#CDB28A', { s: 1, rx: 1 });
    w = r(-30, 16, 46, 46, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-29,61 V48 q12,-9 22,-2 q12,-7 22,1 V61 Z" fill="#B5CDB8"/><path d="M-7,16 V62 M-30,38 H16" stroke="#F7F8FB" stroke-width="2"/>';
    s = P.room(x, y, U, V, H, c, g, w, [-60, 76, -46, 14], { ground: 'wood' });
    s += '<defs><clipPath id="' + id + '"><path d="M' + p(M.u0, M.z0) + ' L' + p(M.u1, M.z0) + ' L' + p(M.u1, M.z1) + ' L' + p(M.u0, M.z1) + ' Z"/></clipPath></defs><g clip-path="url(#' + id + ')"><g opacity=".92">' + table(x, y, 2 * V - tv) + '</g></g>';
    s += '<path d="M' + p(M.u0 + 62, M.z1 - 4) + ' L' + p(M.u0 + 74, M.z1 - 4) + ' L' + p(M.u0 + 92, M.z0 + 50) + ' L' + p(M.u0 + 92, M.z0 + 68) + ' Z" fill="#fff" fill-opacity=".38"/>';
    return s + P.shade(x, y, t.TB.u0, t.TB.u1, tv - 10, tv + 10, 0, .22) + table(x, y, tv) + P.plant(Q(x, y, 113, 12)[0], Q(x, y, 113, 12)[1]);
  };
  // the camera on the left wall: an arm, a body, a red light. It looks at the table
  K.WallCam = function (x, y) { var a = Q(x, y, -U, 30, 86), q = Q(x, y, -U + 14, 30, 80); return '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(q[0]) + ',' + n(q[1]) + '" stroke="#6E7F9E" stroke-width="3.400" stroke-linecap="round"/>' + box(q[0] + 2, q[1] + 4, -9, 12, -6, 6, 0, 11, { t: '#F1F4F9', l: '#C9D3E3', r: '#95A4BE' }, { R: 3 }) + '<ellipse cx="' + n(q[0] + 14) + '" cy="' + n(q[1] + 6.5) + '" rx="4" ry="5" fill="#33456B" stroke="#22304F" stroke-width="1"/><circle cx="' + n(q[0] + 15) + '" cy="' + n(q[1] + 5.5) + '" r="1.600" fill="#8FB4E8"/><circle cx="' + n(q[0] + 1) + '" cy="' + n(q[1] - 7) + '" r="2.300" fill="#C4473A" stroke="#8E2F25" stroke-width=".7"/>'; };
  t.camAt = function () { var q = Q(0, 0, -U + 14, 30, 80); return q; };
  t.room = function (x, y, z, o) { return k.draw('MirrorRoom', x, y, z, o); };
  // the edge of the mirror, in the units of the room
  t.mirD = 'M' + [[M.u0 - 5, M.z0 - 3], [M.u1 + 5, M.z0 - 3], [M.u1 + 5, M.z1 + 5], [M.u0 - 5, M.z1 + 5]].map(function (q) { var a = Q(0, 0, q[0], V, q[1]); return n(a[0]) + ',' + n(a[1]); }).join(' L') + ' Z';
  // the album on the shelf, in the units of the room
  t.shelfAlbum = function () { return '<g transform="' + P.onU(0, 0, V, H) + '">' + r(-86, 17, 26, 27, '#4C628C', { s: 1, rx: 1.5 }) + r(-82, 21, 18, 12, '#F6F8FC', { rx: 1 }) + '<path d="M-80,37 h14" stroke="#DCE7FA" stroke-width="1.800" stroke-linecap="round"/></g>'; };
  var CN = 0;
  t.inMirror = function (x, y, z, s) { var id = 'mir' + CN++, p = function (u, h) { var q = Q(0, 0, u, V, h); return n(q[0]) + ',' + n(q[1]); }; return '<clipPath id="' + id + '"><path d="M' + p(M.u0, M.z0) + ' L' + p(M.u1, M.z0) + ' L' + p(M.u1, M.z1) + ' L' + p(M.u0, M.z1) + ' Z"/></clipPath><g transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><g clip-path="url(#' + id + ')">' + s + '</g></g>'; };
  t.inRoom = function (x, y, z, s) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + z + ')">' + s + '</g>'; };
  // an open album, upright, seen from the front: a cover of cloth, two pages with a thickness, photos with corners. p = the picture at the right page
  t.albumG = function (x, y, w, h, o) {
    o = o || {}; var m = x + w / 2, s = '<ellipse cx="' + m + '" cy="' + (y + h + 8) + '" rx="' + w * .5 + '" ry="9" fill="#24345A" fill-opacity=".13"/>', R = function (a, b, c, e, f, st, q) { return '<rect x="' + a + '" y="' + b + '" width="' + c + '" height="' + e + '" rx="' + (q || 3) + '" fill="' + f + '"' + (st ? ' stroke="' + st + '" stroke-width="1.300"' : '') + '/>'; }, i;
    s += R(x, y, w, h + 6, '#4C628C', '#33456B', 12) + R(x, y, w, h, '#5F78A6', '#33456B', 12);
    for (i = 3; i >= 0; i--) s += R(x + 9 - i, y + 9 + i * 1.5, w / 2 - 9 + i, h - 18, i ? '#E4EAF3' : '#FBFCFE', '#B9C6DC', 5) + R(m, y + 9 + i * 1.5, w / 2 - 9 + i, h - 18, i ? '#E4EAF3' : '#FBFCFE', '#B9C6DC', 5);
    s += '<path d="M' + m + ',' + (y + 9) + ' v' + (h - 18) + '" stroke="#8FA3C4" stroke-width="2"/><path d="M' + (m - 9) + ',' + (y + 11) + ' v' + (h - 22) + ' M' + (m + 9) + ',' + (y + 11) + ' v' + (h - 22) + '" stroke="#DCE4F0" stroke-width="5"/>';
    return '<g class="own">' + s + '</g>';
  };
})();
