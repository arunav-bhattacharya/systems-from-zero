/* iso-objects 942e4b485066: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: an open box of notes, and one note.
   PRO.K: NoteBox, Note. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, face = P.face, r = P.r, n = P.n, lw = P.lw, HL = P.HL;
  var PAGE = '#5B7195', NOTE = '#6F9A6B';
  // an open box with notes that stand in it. o.s: size, o.m: number of notes (0 to 5), o.up: this note stands higher
  K.NoteBox = function (x, y, o) {
    o = o || {}; var s = o.s || 1, m = o.m === undefined ? 4 : o.m, q = function (u, v, z) { return Q(x, y, u * s, v * s, z * s); }, U = 9, V = 8, H = 8, C = { l: '#8FA98B', r: '#748D72', i: '#5F755D' }, g = o.sh === 0 ? '' : P.shadow(x, y, -U * s, U * s, -V * s, V * s), i, v, z, a, b;
    g += face([q(-U, V, H), q(U, V, H), q(U, V, 0), q(-U, V, 0)], C.i) + face([q(-U, -V, H), q(-U, V, H), q(-U, V, 0), q(-U, -V, 0)], C.i);
    for (i = 0; i < m; i++) { v = 5.4 - i * 3.2; z = 13.4 + (i % 2) * 1 + (o.up === i ? 5 : 0); g += face([q(-7.4, v, z), q(7.4, v, z), q(7.4, v, 0), q(-7.4, v, 0)], '#fff', { w: .9 }) + face([q(-7.4, v, z), q(7.4, v, z), q(7.4, v, z - 2), q(-7.4, v, z - 2)], NOTE, { s: 0 }); a = q(-5, v, z - 4.2); b = q(4, v, z - 4.2); g += '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + '" stroke="#9FB0CC" stroke-width="' + lw(1) + '"/>'; }
    return g + face([q(-U, -V, H), q(U, -V, H), q(U, -V, 0), q(-U, -V, 0)], C.l) + face([q(U, -V, H), q(U, V, H), q(U, V, 0), q(U, -V, 0)], C.r);
  };
  // one note that lies flat: a small card with a green edge. o.s: size
  K.Note = function (x, y, o) {
    var s = o && o.s || 1, q = function (u, v) { return Q(x, y, u * s, v * s, 0); }, d = [[4, 9], [0, 5], [-4, 7]].map(function (e) { var a = q(-9, e[0]), b = q(e[1], e[0]); return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]); }).join(' ');
    return face([q(-12, -8), q(12, -8), q(12, 10), q(-12, 10)], '#fff', { w: .9 }) + face([q(-12, 7), q(12, 7), q(12, 10), q(-12, 10)], NOTE, { s: 0 }) + '<path d="' + d + '" fill="none" stroke="#9FB0CC" stroke-width="' + lw(1.1) + '" stroke-linecap="round"/>';
  };
})();
