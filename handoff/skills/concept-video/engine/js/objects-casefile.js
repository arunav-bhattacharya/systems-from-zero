/* iso-objects 30da1d7e69eb: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Thin-line objects: a law office with a desk, a side table, a pile of papers and an expanding folder with tabs.
   PRO.K: LawOffice, LawDesk, SideTable, PaperPile, CaseFolder. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var WOOD = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, SHEET = { t: '#FFFFFF', l: '#EFECE6', r: '#D8D3CA' };
  // a sheet that lies flat at height z, with some lines of text; c = the colour of its tab
  function flat(x, y, u, v, z, c) {
    var q = function (a, b) { return Q(x, y, u + a, v + b, z); }, s = face([q(-7, -9), q(7, -9), q(7, 9), q(-7, 9)], '#fff', { w: .8 }), i, a, b;
    if (c) s += face([q(-6, 9), q(0, 9), q(0, 12), q(-6, 12)], c, { w: .7 });
    for (i = 0; i < 4; i++) { a = q(-5, 5.5 - i * 3.6); b = q(i === 3 ? 0 : 5, 5.5 - i * 3.6); s += '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + '" stroke="#A7B0C2" stroke-width="1"/>'; }
    return s;
  }
  // the room: a high case with law books, a framed certificate, a window, a rug
  K.LawOffice = function (x, y) {
    var U = 108, V = 66, H = 92, g, w, C = ['#6E86AB', '#A06353', '#8E9F66', '#84749B', '#47787B', '#C0AD95'], j, i, k = Q(x, y, -92, -48);
    g = r(-6, 10, 84, 76, '#C0AD95', { s: 1 }) + r(-3, 13, 78, 21, '#EFE7DB') + r(-3, 37, 78, 21, '#EFE7DB') + r(-3, 61, 78, 22, '#EFE7DB');
    for (j = 0; j < 3; j++) for (i = 0; i < 13; i++) if ((i + j * 5) % 11 !== 9) g += r(-1 + i * 5.8, 34 + j * 24 - 15 - (i * 7 + j) % 4, 5, 15 + (i * 7 + j) % 4, C[(Math.floor(i / 3) + j * 2) % 6], { s: 1, w: .5 }) + r(-1 + i * 5.8, 34 + j * 24 - 11, 5, 2, '#EFE7DB');
    g += r(-66, 20, 26, 20, '#fff', { s: 1 }) + r(-62.5, 23.5, 19, 13, '#F4F1EB', { s: 1, w: .6 }) + '<path d="M-59,28 h12 M-57,32 h8" stroke="#A7B0C2" stroke-width="1.3"/>';
    w = r(-46, 16, 76, 42, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-45,57.5 V44 L-35,44 V37 H-26 V47 H-16 V33 H-6 V42 H6 V38 H16 V46 H29.5 V57.5 Z" fill="#BCD0DD"/><path d="M-20,16 V58 M6,16 V58" stroke="#F7F5F1" stroke-width="2"/>' + r(-48, 58, 80, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.olive, g, w, [-78, 24, -40, 40]) + P.plant(k[0], k[1]);
  };
  // the desk of the lawyer, who sits behind it. o.who: a Figure (0: nobody); o.pages: two pages lie on the desk
  K.LawDesk = function (x, y, o) {
    var s = shadow(x, y, -36, 36, -14, 18), p = Q(x, y, 2, 20), b;
    if (o.who !== 0) s += K.Figure(p[0], p[1] + 16, Object.assign({ sit: 1, flip: 1, pose: 'type' }, o.who));
    s += box(x, y, -31, 31, -9, 11, 0, 25, WOOD) + '<g transform="' + onU(x, y, -9, 25) + '"><path d="M-10,3 V24 M10,3 V24" stroke="' + HL + '" stroke-opacity=".3" stroke-width="' + P.lw(.8) + '"/></g>' + box(x, y, -35, 35, -13, 14, 25, 27.6, OAK);
    s += box(x, y, 24, 32, 3, 11, 27.6, 31, { t: '#6E86AB', l: '#F7F5F1', r: '#DAD6CE' }) + box(x, y, 25, 31.6, 3.6, 10.6, 31, 34, { t: '#A06353', l: '#F7F5F1', r: '#DAD6CE' });
    if (o.pages) s += flat(x, y, -18, 0, 27.8, T.teal.m) + flat(x, y, 2, -1, 27.8, T.olive.m);
    return s;
  };
  K.SideTable = function (x, y) { return shadow(x, y, -20, 20, -13, 13) + box(x, y, -18, 18, -11, 11, 0, 22, WOOD) + box(x, y, -20, 20, -13, 13, 22, 24.4, OAK); };
  // a pile of loose papers: thin blocks that do not lie exactly on each other
  K.PaperPile = function (x, y, o) {
    var s = shadow(x, y, -14, 14, -11, 11), i, N = o.n || 9, d;
    for (i = 0; i < N; i++) { d = [0, 1.6, -1.4, .8, -2, 1.2, -.6, 2, -1][i % 9]; s += box(x, y, -12 + d, 12 + d, -9 - d * .7, 9 - d * .7, i * 3.1, i * 3.1 + 3.1, i % 4 === 2 ? { t: '#E9DDCD', l: '#E0D3C0', r: '#C9B9A2' } : SHEET, { w: .7 }); }
    var q = function (a, b) { return Q(x, y, a, b, N * 3.1 + .1); }; for (i = 0; i < 4; i++) { var a = q(-8, 5 - i * 3.4), b = q(i === 3 ? 0 : 7, 5 - i * 3.4); s += '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + '" stroke="#A7B0C2" stroke-width="1"/>'; }
    return s;
  };
  // an expanding folder that stands open: five parts, a page in each part, and a tab on each page.
  // o.names; o.hot: the tabs that are marked; o.up: { index: how far its page is out }; o.gone: pages that somebody took
  // The bits, from back to front, so that each page can be a part of its own: [['panel', svg] | ['page', svg, index]]
  P.folderBits = function (x, y, o) {
    var U = 40, D = 12, c = { t: '#E6D8C2', l: '#D9C6A9', r: '#BFA988' }, N = o.names || [], TC = [T.blue, T.plum, T.teal, T.olive, T.brick], bits = [['panel', shadow(x, y, -U, U, -30, 30)]], i, v, a, z = 43, s, g;
    for (i = 4; i >= 0; i--) {
      v = -24 + i * D; a = -37 + i * 11.5;
      bits.push(['panel', face([Q(x, y, -U, v + 3, 0), Q(x, y, U, v + 3, 0), Q(x, y, U, v + 3, 36), Q(x, y, -U, v + 3, 36)], c.t, { o: .4 })]);
      s = face([Q(x, y, a, v, z - 1), Q(x, y, a + 28, v, z - 1), Q(x, y, a + 27, v, z + 9.5), Q(x, y, a + 1, v, z + 9.5)], TC[i].t, { w: .9 }).replace('<path', '<path class="ftab"') + face([Q(x, y, -U + 3, v, 4), Q(x, y, U - 3, v, 4), Q(x, y, U - 3, v, z), Q(x, y, -U + 3, v, z)], '#fff', { w: .9 });
      if (N[i]) s += '<g class="ftxt" transform="' + onU(x, y, v, z + 9.5) + '"><text x="' + (a + 14) + '" y="7.6" text-anchor="middle" style="font-size:6.7px;font-weight:650">' + N[i] + '</text></g>';
      g = ''; for (var j = 0; j < 3; j++) g += 'M-30,' + (6 + j * 5) + ' h' + (j === 2 ? 34 : 58) + ' '; s += '<g transform="' + onU(x, y, v, z) + '"><path d="' + g + '" stroke="#B9C1D0" stroke-width="1.2"/></g>';
      bits.push(['page', s, i]);
    }
    s = face([Q(x, y, U, -29, 0), Q(x, y, U, 29, 0), Q(x, y, U, 29, 36), Q(x, y, U, -29, 36)], c.r);
    for (i = 1; i < 10; i++) { a = Q(x, y, U, -29 + i * 5.8, 36); z = Q(x, y, U, -29 + i * 5.8, 0); s += '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(z[0]) + ',' + n(z[1]) + '" stroke="' + HL + '" stroke-opacity=".28" stroke-width="' + P.lw(.8) + '"/>'; }
    s += face([Q(x, y, -U, -29, 0), Q(x, y, U, -29, 0), Q(x, y, U, -29, 36), Q(x, y, -U, -29, 36)], c.l);
    bits.push(['panel', s + '<g transform="' + onU(x, y, -29, 36) + '">' + r(-17, 11, 34, 14, '#fff', { s: 1, rx: 1 }) + (N.length ? '<text x="0" y="20.6" text-anchor="middle" style="font-size:7.4px;font-weight:650">Kate</text>' : '') + '</g>']);
    return bits;
  };
  K.CaseFolder = function (x, y, o) { return P.folderBits(x, y, o).map(function (b) { return b[1]; }).join(''); };
  if (window.document) document.head.appendChild(Object.assign(document.createElement('style'), { textContent: '.part .ftab{transition:fill .5s ease}.part.now .ftab{fill:#2C4273}.part.now .ftab~text,.part.now .ftab~.ftxt text{fill:#fff!important}' }));
})();
