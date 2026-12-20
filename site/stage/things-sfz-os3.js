/* ---- Systems from Zero · things for the lesson stage (writer os3: os-09 to os-12) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }

  // begin LibraryBook
  // LibraryBook: a thick library book that stands on a small wooden table, with its cover along U: a white label with the
  // book number, and a round stamp. In this course: a file as the inode, the thing that a catalogue card (a name) points at.
  // o: num (the book number on the label, 3 characters at most), stamp (2 characters at most: the number of cards that
  //    point at the book, the link count; none: no stamp), thin (true: only a few pages, a file that was emptied),
  //    red (true: the stamp is red), highlight, enter, dim.
  // (x, y) is the top edge of the book; floor at y + 54. Outline G.libraryBook(x, y).
  function LibraryBook(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 54, s = '', hv = o.thin ? 2 : 7, g;
    if (o.highlight) s += ring(x, F, 30, 22);
    s += prism(x, y + 38, 24, 14, 16, WOOD, { sdy: 4, sw: 1.5 });
    s += prism(x, y, 18, hv, 40, { top: '#fff6dd', side: '#a8473f' }, { shadow: false, sw: 1.5 });
    g = '<rect x="-14" y="4" width="28" height="32" rx="1.5" fill="#c4564c" stroke="' + INK + '" stroke-width="1"' + NS + '/>' +
      '<rect x="-12" y="6.5" width="24" height="16" rx="1.2" fill="#fffdf7" stroke="' + INK + '" stroke-width="1"' + NS + '/>' +
      (o.num != null && o.num !== '' ? txt(0, 19.4, o.num, 13.5, { weight: 800, max: 21 }) : '');
    if (o.stamp != null && o.stamp !== '') g += '<circle cx="5" cy="29" r="7.6" fill="' + (o.red ? '#e5534b' : '#8fd08a') + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>' +
      txt(5, 33.3, o.stamp, 12.5, { weight: 800, fill: o.red ? '#fff' : INK });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-librarybook', s, o);
  }
  G.libraryBook = function (x, y) { return { x: x, y: y, a: 28, t: 54, hu: 24, hv: 14 }; };
  // end LibraryBook

  // begin Flat
  // Flat: one flat of a block of flats, cut open: a floor, two back walls, a front door with a number and a letterbox in
  // the right wall, a sofa that comes with the flat, and the tenant inside. In this course: one container. The walls and
  // the letterbox are its namespaces, the sofa is the read-only image, the boxes of the tenant are the upper layer.
  // o: num (the door number, 5 characters at most, default '1'), tenant (the options of Person, or false: nobody is in),
  //    sofa (default true), boxes (0 to 3: the own boxes of the tenant), wall ('blue' default | 'green' | 'sand'),
  //    highlight, enter, dim.
  // Drawn 1.4 times its plan size. (x, y) is the middle of the floor; the floor is at y + 34 and the walls are 67 high.
  // Outline G.flat(x, y).
  function Flat(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, hu = 34, hv = 24, H = 48, K = 1.4, s = '', c, g, i;
    var W = { blue: { top: '#eef3fa', side: '#c7d6ea' }, green: { top: '#eef6ea', side: '#c8dfbf' }, sand: { top: '#f8f1e4', side: '#e3d3b4' } }[o.wall || 'blue'];
    if (o.highlight) s += ring(x, F, hu + 8, hv + 8);
    s += prism(x, F, hu, hv, 5, { top: '#e9d3b0', side: '#c9a679' }, { sdy: 4, sw: 1.4 });
    c = Q(x, F, -hu + 2, 0, H); s += prism(c[0], c[1], 2, hv, H, W, { shadow: false, sw: 1.3 });           // the left wall
    c = Q(x, F, 0, hv - 2, H); s += prism(c[0], c[1], hu, 2, H, W, { shadow: false, sw: 1.3 });            // the right wall, with the door
    g = '<rect x="38" y="' + (H - 34) + '" width="18" height="34" rx="1" fill="#b98b55" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>' +
      '<rect x="41.5" y="' + (H - 16) + '" width="11" height="3.4" rx="1" fill="#efb041" stroke="' + INK + '" stroke-width=".9"' + NS + '/>' +
      '<circle cx="52.5" cy="' + (H - 21) + '" r="1.4" fill="#efb041" stroke="' + INK + '" stroke-width=".7"/>' +
      '<rect x="34" y="' + (H - 48) + '" width="26" height="13.5" rx="1.5" fill="#fffdf7" stroke="' + INK + '" stroke-width="1"' + NS + '/>' +
      txt(47, H - 37.4, o.num == null ? '1' : o.num, 12, { weight: 800, max: 23 }) +
      '<rect x="8" y="10" width="20" height="16" rx="1" fill="#dcecf8" stroke="' + INK + '" stroke-width="1.1"' + NS + '/><path d="M18,10 V26 M8,18 H28" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    s += '<g transform="' + onLeft(c[0], c[1], 2) + '">' + g + '</g>';
    if (o.sofa !== false) {                                                                                // the sofa, along the left wall
      var M = { top: '#a9b8d6', side: '#7f91b8' };
      c = Q(x, F, -hu + 8, 2, 16); s += prism(c[0], c[1], 3, 13, 16, M, { shadow: false, sw: 1.2 });
      c = Q(x, F, -hu + 15, 2, 8); s += prism(c[0], c[1], 6, 13, 8, M, { sdy: 2, sw: 1.2 });
      [-13, 13].forEach(function (v) { var a = Q(x, F, -hu + 13, 2 + v, 12); s += prism(a[0], a[1], 8, 1.6, 12, M, { shadow: false, sw: 1.1 }); });
    }
    if (o.tenant !== false) { c = Q(x, F, 4, -4); s += '<g transform="translate(' + P(c) + ') scale(.9) translate(' + P([-c[0], -c[1]]) + ')">' + D.Person(Object.assign({ x: c[0], y: c[1] - 40, role: 'person', hold: 'none' }, o.tenant || {})) + '</g>'; }
    for (i = 0; i < Math.min(3, o.boxes || 0); i++) {                                                    // the own boxes, at the front right
      c = Q(x, F, [22, 22, 14][i], [-6, -16, -14][i], 10);
      s += prism(c[0], c[1], 4.5, 4.5, 10, { top: '#f1c27d', side: '#d9a05a' }, { sdy: 2, sw: 1.1 }) + '<path d="M' + P([c[0] - 4.5, c[1]]) + ' L' + P([c[0] + 4.5, c[1]]) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/>';
    }
    return wrapG('ido-flat', '<g transform="translate(' + P([x, y]) + ') scale(' + K + ') translate(' + P([-x, -y]) + ')">' + s + '</g>', o);
  }
  G.flat = function (x, y) { return { x: x, y: y, a: 60 * 1.4, t: 29 * 1.4, hu: 34 * 1.4, hv: 24 * 1.4 }; };
  // end Flat

  var SFZ_OS3_CATALOG = [
    { name: 'LibraryBook', geo: 'libraryBook', what: 'a thick library book with a number on its cover, on a small table: a file as its inode, which catalogue cards point at (num, stamp: the link count, thin, red)' },
    { name: 'Flat', geo: 'flat', what: 'one flat of a block of flats, cut open, with a numbered door, a letterbox, a sofa and the tenant: a container, its walls are namespaces, the sofa the image and the boxes the upper layer (num, tenant, sofa, boxes, wall)' }
  ];
  Object.assign(D, { LibraryBook: LibraryBook, Flat: Flat });
  SFZ_OS3_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
