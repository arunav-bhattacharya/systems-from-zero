/* iso-objects 6a878bada1b5: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The desk of a library, books with a picture on the cover and the computer with the catalogue, in the style of pro.js. PRO.K:
   LoanDesk {who, books}       the desk of a library with a computer that looks at the librarian, and a pile of books: the person who turns a short question into a good search; who: the look of the librarian, books: 0 = no pile
   TitleBook {kind, c}         a standing book, its cover has a picture of the subject: one result of a search; kind: tomato, pot, rose, leaf (a leaf with spots), floor, chair
   CataloguePc {q, n}          a computer from near with the catalogue on its screen: a search field and lines of results; q: 1 = words are in the field, n: 0 to 3 results
   PotBalcony {who, pots}      a balcony of a flat with a door, a rail and tomato plants in pots: the wish behind the question; who: a person who stands on it, pots: 0 = no plants
   Loaded after pro.js. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, OAK = P.OAK, box = P.box, onU = P.onU, n = P.n, shadow = P.shadow, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pr = function (x, y, w, h, f, R) { return P.r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var DARK = { t: '#6C7A97', l: '#46536E', r: '#36425C' }, STEEL = { t: '#DDE4EE', l: '#BAC5D6', r: '#98A4B9' }, SAGE = { t: '#D3E0CF', l: '#A9BFA4', r: '#87A083' };
  var dot = function (x, y, a, f, e) { return '<circle cx="' + x + '" cy="' + y + '" r="' + a + '" fill="' + f + '"' + (e ? ' stroke="' + e + '" stroke-width=".7"' : '') + '/>'; };
  var leaf = function (x, y, a, s, f) { return '<path d="M0,0 Q' + 4 * s + ',' + -4.6 * s + ' ' + 10 * s + ',0 Q' + 4 * s + ',' + 4.6 * s + ' 0,0 Z" transform="translate(' + x + ' ' + y + ') rotate(' + a + ')" fill="' + (f || '#7C9A78') + '" stroke="#55714F" stroke-width=".6" stroke-linejoin="round"/>'; };

  K.LoanDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 2, 24), m = Q(x, y, 25, 0, 37), s = shadow(x, y, -46, 46, -15, 15), i, f = '';
    if (o.who) s += g('translate(' + n(p[0]) + ' ' + n(p[1]) + ')', K.Figure(0, 0, Object.assign({ flip: 1 }, o.who)));
    for (i = 0; i < 3; i++) f += pr(-39 + i * 27, 6, 24, 23, '#E4EBE1', 2);
    // the sign on the front: an open book
    f += '<path d="M0,12.4 Q-5,9.4 -9,11.4 V22 Q-5,20 0,23 Q5,20 9,22 V11.4 Q5,9.4 0,12.4 Z" fill="#fff" stroke="#55714F" stroke-width="1" stroke-linejoin="round"/>' + line('M0,12.8 V22.6', '#55714F', .9);
    s += box(x, y, -43, 43, -11, 11, 0, 34, SAGE) + g(onU(x, y, -11, 34), f) + box(x, y, -46, 46, -14, 14, 34, 37, OAK);
    // the computer: its back looks to the visitor
    s += P.shade(m[0], m[1], -8, 8, -4, 4, 0, .2) + box(m[0], m[1], -6, 6, -3.4, 3.4, 0, 1.4, STEEL, { f: .6 }) + box(m[0], m[1], -1.8, 1.8, -.9, .9, 1.4, 7, STEEL, { f: .5 }) + box(m[0], m[1], -13, 13, -1.4, 1.4, 6, 23, DARK, { R: 1.2, f: .8 }) + g(onU(m[0], m[1], -1.4, 23), dot(0, 8, 1.9, '#7F8DAA'));
    if (o.books !== 0) [['#A06353', 0, 0], ['#5E9698', 1.2, -.8], ['#84749B', -.9, .8]].forEach(function (c, j) { var a = Q(x, y, -31 + c[1], 1 + c[2], 37 + j * 4.6); s += box(a[0], a[1], -9, 9, -7, 7, 0, 4.4, { t: c[0], l: '#F1EEE8', r: '#CDD5E2' }, { R: 1.3, f: .8 }) + g(onU(a[0], a[1], -7, 4.4), line('M-8,.4 H8 M-8,3.9 H8', c[0], 1)); });
    return s;
  };

  var tomato = function (x, y, a) { return dot(x, y, a, '#C4695A', '#8E4636') + '<path d="M' + (x - a * .62) + ',' + (y - a * .2) + ' q' + a * .1 + ',' + -a * .42 + ' ' + a * .46 + ',' + -a * .5 + '" fill="none" stroke="#E9B5AB" stroke-width="1.1" stroke-linecap="round"/><path d="M' + x + ',' + (y - a * .72) + ' l-3.6,-1.4 l2.6,-.9 l1,-2.4 l1,2.4 l2.6,.9 Z" fill="#7C9A78" stroke="#55714F" stroke-width=".6" stroke-linejoin="round"/>'; };
  var pot = '<path d="M-7,6 H7 L5.4,16 a1.6,1.6 0 0 1 -1.6,1.2 H-3.8 a1.6,1.6 0 0 1 -1.6,-1.2 Z" fill="#C89A80" stroke="#8C6650" stroke-width=".8" stroke-linejoin="round"/><rect x="-8.4" y="3" width="16.8" height="4.4" rx="1.4" fill="#D6AD96" stroke="#8C6650" stroke-width=".8"/>';
  var PIC = {
    tomato: ['#93AB90', leaf(-3, -7, 200, .9) + leaf(3, -7, -20, .9) + tomato(0, 3, 9.4)],
    pot: ['#5E9698', line('M0,3 V-13', '#55714F', 1.4) + leaf(0, -4, -30, .95) + leaf(0, -7, 208, .95) + leaf(0, -12, -52, .8) + tomato(-6.6, -.6, 3.9) + tomato(5.8, -7.8, 3.9) + pot],
    rose: ['#B4838F', line('M0,17 V0', '#55714F', 1.5) + leaf(0, 10, -30, .9) + leaf(0, 13, 208, .9) + dot(0, -4, 8.6, '#C98391', '#8A4D5C') + '<path d="M-5,-5 q5,-6 9,-1 q1,6 -5,5 q-3,-3 1,-4 M-6.8,-1 q3,6 9,4.6" fill="none" stroke="#8A4D5C" stroke-width="1" stroke-linecap="round"/>'],
    leaf: ['#8DA3C4', '<path d="M0,17 Q-15,4 0,-16 Q15,4 0,17 Z" fill="#8DAA88" stroke="#55714F" stroke-width=".9" stroke-linejoin="round"/>' + line('M0,16 V-10 M0,8 L-6,2 M0,8 L6,2 M0,0 L-4.6,-5 M0,0 L4.6,-5', '#55714F', .8) + dot(-3.4, 5.6, 2, '#8A5F47') + dot(4.6, -1, 1.8, '#8A5F47') + dot(-2.6, -5, 1.5, '#8A5F47') + dot(3, 9.4, 1.5, '#8A5F47')],
    floor: ['#A59484', '<g stroke="#7B6B5C" stroke-width=".8" fill="#E4D9CA">' + [0, 1, 2].map(function (j) { return [0, 1, 2].map(function (i) { return '<rect x="' + (-11.4 + i * 7.8) + '" y="' + (-10 + j * 7.8) + '" width="7.2" height="7.2" rx="1"' + ((i + j) % 2 ? ' fill="#C9B8A4"' : '') + '/>'; }).join(''); }).join('') + '</g>'],
    chair: ['#7F8DAA', '<g fill="none" stroke="#6B5344" stroke-width="2" stroke-linecap="round"><path d="M-6,-14 L-5,3 M6,-14 L5,3 M-5,3 L-7,16 M5,3 L7,16"/></g><rect x="-7" y="-13" width="14" height="3.4" rx="1.4" fill="#D9BE9A" stroke="#6B5344" stroke-width=".8"/><rect x="-6.6" y="-7" width="13.2" height="3.4" rx="1.4" fill="#D9BE9A" stroke="#6B5344" stroke-width=".8"/><rect x="-9" y="1.4" width="18" height="4.4" rx="1.8" fill="#D9BE9A" stroke="#6B5344" stroke-width=".8"/>']
  };
  K.TitleBook = function (x, y, o) {
    o = o || {}; var q = PIC[o.kind] || PIC.tomato, c = o.c || q[0], d = P.mix(c, '#2B3A5C', .24), s = shadow(x, y, -17, 17, -5, 5);
    // the back cover, the pages, the front cover with its picture
    s += box(x, y, -17, 17, 3.4, 5, 0, 48, { t: d, l: d, r: d }, { R: .7, f: .4 }) + box(x, y, -16, 15.6, -3.4, 3.4, 1.2, 46.6, { t: '#FFFFFF', l: '#EEF1F6', r: '#DDE3EC' }, { R: .5, f: 0 }) + g('translate(0 0)', line(P.seg(x, y, [[15.6, -1.2, 3, 15.6, -1.2, 45], [15.6, 1.2, 3, 15.6, 1.2, 45]]), '#B7C1D2', .6)) + box(x, y, -17, 17, -5, -3.4, 0, 48, { t: P.mix(c, '#FFFFFF', .3), l: c, r: d }, { R: .7, f: .8 });
    return s + g(onU(x, y, -5, 48), '<rect x="-17" y="1" width="4" height="46" fill="' + d + '" fill-opacity=".5"/>' + pr(-10, 5, 24, 38, '#FBFAF6', 1.6) + '<g transform="translate(2 24) scale(.86)">' + q[1] + '</g>');
  };

  K.CataloguePc = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -44, 44, -22, 14), i, f, m = o.n === undefined ? 3 : o.n, C = ['#93AB90', '#B4838F', '#8DA3C4'];
    s += box(x, y, -17, 17, -5, 11, 0, 3, STEEL) + box(x, y, -4, 4, 2, 5, 3, 16, STEEL, { f: .6 }) + box(x, y, -44, 44, 0, 5, 13, 72, DARK, { R: 1.8 });
    f = pr(-40, 4, 80, 48, '#FFFFFF', 2) + '<path d="M-40,12.6 V6 a2,2 0 0 1 2,-2 H38 a2,2 0 0 1 2,2 V12.6 Z" fill="#D3E0CF"/>' + pr(-35, 16, 70, 9, '#F6F8FC', 3) + dot(29.6, 20.2, 2.1, 'none', '#2C4273') + line('M31.2,21.8 L33,23.4', '#2C4273', 1) + (o.q ? line('M-31,20.6 H-14 M-11,20.6 H4 M7,20.6 H15', '#2C4273', 2.2) : '');
    for (i = 0; i < m; i++) f += pr(-35, 28.6 + i * 7.6, 5, 6, C[i], .8) + line('M-26,' + (31.6 + i * 7.6) + ' H' + (14 - i * 8), '#A7B2C6', 2);
    s += g(onU(x, y, 0, 72), f);
    return s + P.shade(x, y, -26, 26, -21, -11, 0, .16) + box(x, y, -26, 26, -21, -11, 0, 2.4, { t: '#EEF1F6', l: '#C3CCDB', r: '#A3AFC3' }, { R: 2 }) + g('matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y - 2.4) + ')', [0, 1, 2].map(function (j) { return line('M-21,' + (-18.6 + j * 2.8) + ' H21', '#9AA8C0', 1.3); }).join(''));
  };

  // a tomato plant in a pot, k: its size
  function plant(x, y, k) { return g('translate(' + n(x) + ' ' + n(y) + ') scale(' + k + ')', P.shade(0, 0, -5, 5, -5, 5, 0, .22) + line('M0,-12 V-34', '#8C6F52', 1.4) + leaf(0, -16, -28, 1.05) + leaf(0, -19, 206, 1.05) + leaf(0, -25, -38, .95) + leaf(0, -28, 216, .95) + leaf(0, -33, -80, .8) + tomato(-6.4, -15.6, 3.5) + tomato(6.6, -21, 3.5) + tomato(-4.6, -26, 3) + P.cyl(0, 0, 0, 0, 5.6, 0, 11, { t: '#DDB8A4', l: '#C89A80', r: '#A87A62' }, { r0: 4.4, in: '#7D6B58' }) + tomato(2.4, -13.4, 3.3)); }
  K.PotBalcony = function (x, y, o) {
    o = o || {}; var U = 62, V = 28, H = 100, STONE = { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' }, WALL = { t: '#E3C9BF', l: '#EFE1D9', r: '#CFB3A7' }, s = shadow(x, y + 12, -U, U, -V, V + 6), i, d = '', p = Q(x, y, 6, 4), a;
    s += box(x, y, -U, U, V, V + 7, -12, H, WALL, { R: 2.4 }) + box(x, y, -U, U, -V, V, -12, 0, STONE, { R: 3 });
    // the door of glass and a window
    s += g(onU(x, y, V, H), P.door(-32, 18, 38, H, '#F7F5F1', { k: 3 }) + P.door(-29, 21, 32, H - 3, '#C9D8EA', { k: 2.4 }) + line('M-13,22 V' + (H - 4), '#F7F5F1', 2.4) + line('M-9,62 v7', '#7F8DAA', 1.8) + pr(18, 30, 32, 32, '#F7F5F1', 2) + pr(21, 33, 26, 26, '#C9D8EA', 1.4) + line('M34,33 V59', '#F7F5F1', 2));
    if (o.pots !== 0) { a = Q(x, y, 44, 14); s += plant(a[0], a[1], 1.12); }
    if (o.who) s += g('translate(' + n(p[0]) + ' ' + n(p[1]) + ')', K.Figure(0, 0, o.who));
    if (o.pots !== 0) { a = Q(x, y, -44, -10); s += plant(a[0], a[1], 1.12); a = Q(x, y, 40, -12); s += plant(a[0], a[1], 1); }
    // the rail: thin bars and a round hand rail on three sides
    for (i = 0; i <= 15; i++) d += P.seg(x, y, [[-U + 3 + i * (2 * U - 6) / 15, -V + 2.4, 0, -U + 3 + i * (2 * U - 6) / 15, -V + 2.4, 32]]) + ' ';
    for (i = 1; i <= 6; i++) d += P.seg(x, y, [[U - 3, -V + 2.4 + i * 8.4, 0, U - 3, -V + 2.4 + i * 8.4, 32]]) + ' ';
    return s + line(d, '#7F8DAA', 1.2) + line(P.seg(x, y, [[-U + 3, -V + 2.4, 32, U - 3, -V + 2.4, 32], [U - 3, -V + 2.4, 32, U - 3, V, 32]]), '#5A6884', 3);
  };
})();
