/* An old town for a city tour, in the style of pro.js: a square with a tower, a small museum and a house of glass, a guide with an umbrella, a hat for tips, a reading desk, an exam desk.
   Loaded after objects-shop.js. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, OAK = P.OAK, shadow = P.shadow, glass = P.glass;
  var STONE = { t: '#F1EBE0', l: '#E6DCCB', r: '#D3C6B1' }, WARM = { t: '#F4EDE4', l: '#EFE3D4', r: '#DCCBB8' }, lw = function (v) { return P.lw(v); };
  var arch = function (x, y, w, h, f) { return '<path d="M' + n(x) + ',' + n(y + h) + ' V' + n(y + w / 2) + ' a' + n(w / 2) + ',' + n(w / 2) + ' 0 0 1 ' + n(w) + ',0 V' + n(y + h) + ' Z" fill="' + f + '" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.8) + '"/>'; };
  // a roof with four sides over a block
  function roof(x, y, u0, u1, v0, v1, z, h, c, k) { var a = (u0 + u1) / 2, b = (v0 + v1) / 2, e = k || 0; return face([Q(x, y, u0, v0, z), Q(x, y, u1, v0, z), Q(x, y, a + e, b, z + h), Q(x, y, a - e, b, z + h)], c.m) + face([Q(x, y, u1, v0, z), Q(x, y, u1, v1, z), Q(x, y, a + e, b, z + h)], c.d); }
  // the old tower with a clock
  K.Tower = function (x, y) {
    var s = shadow(x, y, -17, 17, -15, 15) + box(x, y, -17, 17, -15, 15, 0, 4, STONE) + box(x, y, -14, 14, -12, 12, 4, 112, STONE), g = arch(-6, 84, 12, 24, '#8A6F55'), f = '';
    g += arch(-4, 46, 8, 16, '#8792A8') + '<circle cx="0" cy="20" r="8.4" fill="#fff" stroke="' + HL + '" stroke-opacity=".7" stroke-width="' + lw(1) + '"/><path d="M0,20 V14.6 M0,20 H4" stroke="#2C4273" stroke-width="1.3" stroke-linecap="round"/>' + r(-14, 36, 28, 2, '#D3C6B1');
    f = arch(-4, 46, 8, 16, '#7C89A3') + r(-12, 36, 24, 2, '#C0B199') + arch(-4, 72, 8, 16, '#7C89A3');
    s += '<g transform="' + onU(x, y, -12, 112) + '">' + g + '</g><g transform="' + onV(x, y, 14, 112) + '">' + f + '</g>';
    return s + box(x, y, -16.5, 16.5, -14.5, 14.5, 112, 117, STONE) + roof(x, y, -16.5, 16.5, -14.5, 14.5, 117, 34, T.brick);
  };
  // a small museum with columns and a wide roof
  K.Museum = function (x, y) {
    var s = shadow(x, y, -36, 36, -20, 20) + box(x, y, -38, 38, -24, 20, 0, 3, STONE) + box(x, y, -36, 36, -21, 20, 3, 6, STONE) + box(x, y, -33, 33, -14, 18, 6, 50, WARM), g = '', i;
    g = arch(-7, 16, 14, 28, '#8A6F55') + [-26, 14].map(function (a) { return arch(a, 14, 11, 20, '#C3D3E8'); }).join('');
    s += '<g transform="' + onU(x, y, -14, 50) + '">' + g + '</g><g transform="' + onV(x, y, 33, 50) + '">' + [-9, 5].map(function (a) { return arch(a, 14, 10, 20, '#B9C7DF'); }).join('') + '</g>';
    for (i = 0; i < 4; i++) s += box(x, y, -32 + i * 20, -28 + i * 20, -20, -16, 6, 48, { t: '#fff', l: '#F7F5F1', r: '#DAD6CE' }, { w: .7 });
    return s + box(x, y, -35, 35, -21, 19, 48, 54, STONE) + roof(x, y, -35, 35, -21, 19, 54, 20, T.sage, 18);
  };
  // the new house of glass
  K.GlassHouse = function (x, y) {
    var s = shadow(x, y, -20, 20, -18, 18) + box(x, y, -20, 20, -18, 18, 0, 3, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -18, 18, -16, 16, 3, 86, { t: '#E4E9F2', l: '#C9DCEB', r: '#A9C3D8' }), g = '', f = '', i, j;
    for (i = 0; i < 5; i++) { for (j = 0; j < 3; j++) { if (i < 4 || j !== 1) g += glass(-16.6 + j * 11.4, 3 + i * 16.4, 10, 14.6, '#D6E8F4'); f += glass(-14.8 + j * 10.2, 3 + i * 16.4, 8.8, 14.6, '#BBD3E6'); } }
    return s + '<g transform="' + onU(x, y, -16, 86) + '">' + g + r(-5.2, 68.6, 10, 14.4, '#47607F', { s: 1 }) + '</g><g transform="' + onV(x, y, 18, 86) + '">' + f + '</g>' + box(x, y, -18.8, 18.8, -16.8, 16.8, 86, 88.4, { t: '#F4F6FA', l: '#8DA3C4', r: '#6E86AB' });
  };
  // the square: stones on the ground, a museum and a tower at the back, a tree and a bench. o.glass = 1: with the new house at the right
  K.Town = function (x, y, o) {
    o = o || {}; var U = 132, V = 82, s = shadow(x, y + 5, -U, U, -V, V), i, p;
    s += box(x, y, -U, U, -V, V, -5, 0, { t: '#F3EEE5', l: '#DDD5C8', r: '#C9BFAF' });
    for (i = 1; i < 11; i++) { p = -U + i * 24; s += '<path d="M' + n(Q(x, y, p, -V)[0]) + ',' + n(Q(x, y, p, -V)[1]) + ' L' + n(Q(x, y, p, V)[0]) + ',' + n(Q(x, y, p, V)[1]) + '" stroke="#E3DACB" stroke-width="' + lw(.9) + '"/>'; }
    for (i = 1; i < 7; i++) { p = -V + i * 24; s += '<path d="M' + n(Q(x, y, -U, p)[0]) + ',' + n(Q(x, y, -U, p)[1]) + ' L' + n(Q(x, y, U, p)[0]) + ',' + n(Q(x, y, U, p)[1]) + '" stroke="#E3DACB" stroke-width="' + lw(.9) + '"/>'; }
    p = Q(x, y, -104, 56); s += K.Tower(p[0], p[1]); p = Q(x, y, -26, 56); s += K.Museum(p[0], p[1]);
    if (o.glass) { p = Q(x, y, 58, 58); s += K.GlassHouse(p[0], p[1]); }
    p = Q(x, y, 108, 58); s += tree(p[0], p[1]); p = Q(x, y, -118, 10); return s + tree(p[0], p[1]);
  };
  function tree(x, y) { return '<ellipse cx="' + n(x + 3) + '" cy="' + n(y + 1) + '" rx="14" ry="6" fill="#17233F" fill-opacity=".14" filter="url(#soft2)"/><path d="M' + n(x) + ',' + n(y) + ' v-20" stroke="#8A6F55" stroke-width="3.6" stroke-linecap="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 34) + '" rx="14.5" ry="19" fill="#93AB90" stroke="' + HL + '" stroke-opacity=".4" stroke-width="' + lw(.8) + '"/><path d="M' + n(x - 7) + ',' + n(y - 41) + ' q3,-8 10,-8" fill="none" stroke="#C9D8C5" stroke-width="2.4" stroke-linecap="round"/>'; }
  // a guide who holds an umbrella up. The options are those of Figure; o.shade = the colour of the umbrella; o.book = a book in the other hand
  K.Guide = function (x, y, o) {
    o = o || {}; var c = T[o.shade || 'teal'], skin = o.skin || '#C99B7C', top = o.top || '#5B7195', s;
    s = '<path d="M14.6,-79 V-116" stroke="#5A6884" stroke-width="1.6" stroke-linecap="round"/><path d="M-9,-112 Q-7,-132 14.6,-133 Q36,-132 38,-112 q-3.8,-4 -7.8,0 q-3.8,-4 -7.8,0 q-3.8,-4 -7.8,0 q-3.8,-4 -7.8,0 q-3.8,-4 -7.8,0 q-4,-4 -8,0 Z" fill="' + c.m + '" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(.9) + '" stroke-linejoin="round"/><path d="M14.6,-133 Q4,-124 -1,-112 M14.6,-133 Q26,-124 30.2,-112 M14.6,-133 V-112" fill="none" stroke="' + c.d + '" stroke-width="1"/>';
    s += K.Figure(0, 0, Object.assign({}, o, { hand: 'fist', pose: 'raise', flip: 0 })) + (o.book ? '<path d="M-15,-38 l11,-3 l1.6,13 l-11,3 Z" fill="' + (o.book === 1 ? '#C07F6E' : o.book) + '" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(.8) + '"/>' : '');
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + s + '</g>';
  };
  // a hat on the ground for the tips. o.coins: 0 to 5
  K.Hat = function (x, y, o) {
    var s = '<ellipse cx="' + n(x) + '" cy="' + n(y + 2) + '" rx="20" ry="8" fill="#17233F" fill-opacity=".14" filter="url(#soft2)"/><ellipse cx="' + n(x) + '" cy="' + n(y - 5) + '" rx="17" ry="7" fill="#7C6A58" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.8) + '"/><path d="M' + n(x - 10) + ',' + n(y - 6) + ' q1,9 10,9 q9,0 10,-9 Z" fill="#6A5948"/><ellipse cx="' + n(x) + '" cy="' + n(y - 6) + '" rx="10.4" ry="4.4" fill="#4C3F33"/>', i;
    for (i = 0; i < (o && o.coins || 0); i++) s += '<ellipse cx="' + n(x + [-4, 3, -1, 5, -6][i]) + '" cy="' + n(y - 6 + [0, .8, -1.4, -1, -1.2][i]) + '" rx="3" ry="1.7" fill="#E0C9A8" stroke="#A08A6A" stroke-width=".8"/>';
    return s;
  };
  // a desk with a person behind it who looks at an open book (o.kind 'read') or writes an exam (o.kind 'exam'). o.who: a Figure
  K.StudyDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -4, 15), a = Q(x, y, 0, -1, 28), s = shadow(x, y, -34, 34, -15, 15), ex = o.kind === 'exam', i;
    s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1] + 11) + ')">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type' }, o.who, { flip: 1 })) + '</g>';
    s += box(x, y, -31, 31, -11, 12, 0, 25, { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }) + box(x, y, -34, 34, -14, 14, 25, 28, OAK);
    if (ex) s += face([Q(a[0], a[1], -10, -9, .3), Q(a[0], a[1], 6, -9, .3), Q(a[0], a[1], 6, 10, .3), Q(a[0], a[1], -10, 10, .3)], '#fff', { w: .8 }) + face([Q(a[0], a[1], 12, -9, .3), Q(a[0], a[1], 26, -9, .3), Q(a[0], a[1], 26, 8, .3), Q(a[0], a[1], 12, 8, .3)], '#DCE6DA', { w: .8 });
    else { s += face([Q(a[0], a[1], -14, -8, .6), Q(a[0], a[1], -1, -8, 1.6), Q(a[0], a[1], -1, 9, 1.6), Q(a[0], a[1], -14, 9, .6)], '#fff', { w: .8 }) + face([Q(a[0], a[1], -1, -8, 1.6), Q(a[0], a[1], 12, -8, .6), Q(a[0], a[1], 12, 9, .6), Q(a[0], a[1], -1, 9, 1.6)], '#F7F5F1', { w: .8 }); for (i = 0; i < 4; i++) s += box(x, y, 17, 31, -9 + (i % 2), 7 + (i % 2), 28 + i * 4, 32 + i * 4, [{ t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' }, { t: '#EBD3CB', l: '#C07F6E', r: '#A06353' }, { t: '#DCE6DA', l: '#93AB90', r: '#748D72' }, { t: '#E2DAEA', l: '#A394B8', r: '#84749B' }][i], { w: .7 }); }
    return s;
  };
  // the room of the guide: two full shelves with books along the back wall, a window. o.exam = 1: a bare hall with a clock
  K.ReadingRoom = function (x, y, o) {
    o = o || {}; var U = 92, V = 60, H = 92, g = '', w, C = ['#C0A98A', '#C07F6E', '#D9C3A6', '#A08A6A', '#B98F7E', '#8A6F55'], N = ['#8DA3C4', '#5E9698'], i, j, h, k = 0;
    w = r(-34, 18, 58, 38, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-5,18 V56 M-34,37 H24" stroke="#F7F5F1" stroke-width="2"/>' + r(-36, 56, 62, 2.4, '#fff', { s: 1 });
    if (o.exam) g = '<circle cx="0" cy="30" r="12" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/><path d="M0,30 V22 M0,30 H6" stroke="#2C4273" stroke-width="1.6" stroke-linecap="round"/>';
    else for (j = 0; j < 3; j++) { g += r(-74, 14 + j * 24 + 16, 136, 2.8, '#C0AD95', { s: 1 }); for (i = 0; i < 24; i++) { h = 11 + (i * 7 + j * 5) % 5; g += r(-72 + i * 5.5, 14 + j * 24 + 16 - h, 4.6, h, j === 2 && i > 20 ? N[k++ % 2] : C[(i * 3 + j) % 6], { s: 1, w: .6 }); } }
    return P.room(x, y, U, V, H, T[o.exam ? 'blue' : 'sage'], g, w, [-50, 58, -40, 24]);
  };
  P.TOWN = { U: 132, V: 82, tree: tree };
})();
