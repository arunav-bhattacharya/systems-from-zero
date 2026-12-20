/* ---- Systems from Zero · things for the lesson stage (store-13, store-14, cache-01, cache-02) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' }, PAPER = { top: '#fdfaf5', side: '#e7ddd0' };
  var STEEL = { top: '#dfe7f2', side: '#9db0c9' }, BOOK = { top: '#f7f1e6', side: '#5f86b8' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  // a text that stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
  function txt(x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;
      if (w * size > o.max) { var s2 = Math.max(size * .8, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + fit + '">' + esc(t) + '</text>';
  }
  var has = function (list, i) { return Array.isArray(list) ? list.indexOf(i) >= 0 : list === i; };

  // begin NumLockers
  // NumLockers: a wall of station lockers of one width, each with its number on the door. One door can stand open,
  // with a yellow note inside that names the next locker. In this course: a store file of fixed-size records (store-13,
  // Neo4j): a locker is a record, its number is the id, and the note is a pointer. wide: the lockers are wider (a
  // bigger record, the relationship file); narrow ones are the node file.
  // o: nums (a list of 4 short texts, 3 characters at most: the numbers on the doors), wide (true: wider lockers),
  //    open (an index: that door is open and shows the note), note (the text of the note, 4 characters at most),
  //    hot (an index or a list: blue doors, the lockers that a walk read), highlight, enter, dim.
  // Its front is along U. (x, y) is the top-face centre; floor at y + 50. Outline G.numLockers(x, y).
  var NL = { h: 50, hv: 10 };
  function nlHu(o) { return 4 * (o.wide ? 14 : 11) + 3; }
  function NumLockers(o) {
    o = o || {}; var x = o.x, y = o.y, hv = NL.hv, h = NL.h, s = '', g = '', i;
    var nums = (o.nums && o.nums.length ? o.nums : ['0', '1', '2', '3']).slice(0, 4), k = 4, w = o.wide ? 28 : 22, hu = nlHu(o);
    if (o.highlight) s += ring(x, y + h, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, STEEL, { sdy: 4, sw: 1.5 });
    for (i = 0; i < k; i++) {
      var a = -hu + 3 + i * w, open = o.open === i, blue = has(o.hot, i);
      g += '<rect x="' + n(a + 1) + '" y="4" width="' + n(w - 2) + '" height="' + n(h - 8) + '" rx="1" fill="' + (open ? '#5b6472' : blue ? '#9fc0ea' : '#eef2f7') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
      if (open) {                                                                     // the note inside, then the open door
        g += '<rect x="' + n(a + 2) + '" y="15" width="' + n(w - 4) + '" height="18" rx="1" fill="#ffe27a" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
        g += txt(a + w / 2, 28.5, o.note == null ? '' : o.note, 12.5, { weight: 800, max: w - 6 });
        g += '<path d="M' + n(a + 1) + ',4 l-7,3 v' + n(h - 14) + ' l7,3 Z" fill="' + (blue ? '#9fc0ea' : '#eef2f7') + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
      } else {
        g += '<rect x="' + n(a + 4) + '" y="7" width="' + n(w - 6) + '" height="15" rx="1.5" fill="#fff" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
        g += txt(a + w / 2, 19, nums[i] == null ? '' : nums[i], 12.5, { weight: 800, max: w - 7 });
        g += '<rect x="' + n(a + w - 6) + '" y="27" width="2" height="7" rx="1" fill="' + INK + '"/>';   // the handle
        for (var j = 0; j < 3; j++) g += '<path d="M' + n(a + 4) + ',' + n(h - 12 + j * 2.2) + ' h' + n(w - 8) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width=".9"/>';   // the vents
      }
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-numlockers', s, o);
  }
  G.numLockers = function (x, y) { var hu = nlHu({}); return { x: x, y: y, a: hu + 12, t: NL.h, hu: hu, hv: NL.hv }; };
  // WideLockers: the same wall with wider lockers (a bigger record: the relationship file). Outline G.wideLockers(x, y).
  function WideLockers(o) { return NumLockers(Object.assign({}, o, { wide: true })); }
  G.wideLockers = function (x, y) { var hu = nlHu({ wide: true }); return { x: x, y: y, a: hu + 12, t: NL.h, hu: hu, hv: NL.hv }; };
  // end NumLockers

  // begin PlaceDesk
  // PlaceDesk: a small wooden desk with a fixed number of places on its top, and an open book in some of them. In this
  // course: the buffer pool, a fixed area of memory in slots (the desk of the lesson "The buffer pool"; the page cache
  // of Neo4j in store-13). A book on the desk is a page in memory, a read from it is a hit.
  // o: places (2 to 6, default 4), books (0 to places: the places with an open book), hot (an index: that book is
  //    yellow, the page that a read uses now), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 30. Outline G.placeDesk(x, y).
  var PD = { hu: 34, hv: 18, h: 30, top: 4 };
  function PlaceDesk(o) {
    o = o || {}; var x = o.x, y = o.y, hu = PD.hu, hv = PD.hv, s = '', i;
    var m = Math.max(2, Math.min(6, o.places || 4)), b = Math.max(0, Math.min(m, o.books == null ? 2 : o.books));
    if (o.highlight) s += ring(x, y + PD.h, hu + 8, hv + 8);
    [[-hu + 4, -hv + 4], [-hu + 4, hv - 4], [hu - 4, -hv + 4], [hu - 4, hv - 4]].forEach(function (q) {
      var c = Q(x, y + PD.top, q[0], q[1]); s += prism(c[0], c[1], 2.4, 2.4, PD.h - PD.top, WOOD, { shadow: false, sw: 1.2 });
    });
    s += prism(x, y, hu, hv, PD.top, WOOD, { sdy: 4, sw: 1.5 });
    var cols = Math.ceil(m / 2), cw = (2 * hu - 8) / cols;
    for (i = 0; i < m; i++) {
      var r = i % 2, cIdx = Math.floor(i / 2), u = -hu + 4 + cw * (cIdx + .5), v = r ? hv / 2 : -hv / 2;
      var a = [Q(x, y, u - cw / 2 + 2, v - hv / 2 + 2), Q(x, y, u - cw / 2 + 2, v + hv / 2 - 2), Q(x, y, u + cw / 2 - 2, v + hv / 2 - 2), Q(x, y, u + cw / 2 - 2, v - hv / 2 + 2)];
      s += '<path d="' + poly(a) + '" fill="none" stroke="' + INK + '" stroke-opacity=".45" stroke-width="1" stroke-dasharray="2.5 2"/>';
    }
    for (i = 0; i < b; i++) {                                                         // the books, back to front
      var r2 = i % 2, c2 = Math.floor(i / 2), u2 = -hu + 4 + cw * (c2 + .5), v2 = r2 ? hv / 2 : -hv / 2, c = Q(x, y - 2, u2, v2);
      s += prism(c[0], c[1], cw / 2 - 4, hv / 2 - 3.5, 2, i === o.hot ? { top: '#ffd45e', side: '#d9a441' } : BOOK, { shadow: false, sw: 1 });
      s += '<path d="M' + P(Q(x, y - 2, u2, v2 - hv / 2 + 3.5)) + ' L' + P(Q(x, y - 2, u2, v2 + hv / 2 - 3.5)) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/>';
    }
    return wrapG('ido-placedesk', s, o);
  }
  G.placeDesk = function (x, y) { return { x: x, y: y, a: 40, t: PD.h, hu: PD.hu, hv: PD.hv }; };
  // end PlaceDesk

  var SFZ_STORE13_CATALOG = [
    { name: 'NumLockers', geo: 'numLockers', what: 'a wall of station lockers of one width, each with its number on the door; an open door shows a note that names the next locker: a store file of fixed-size records, the number is the id and the note a pointer (nums, wide, open, note, hot)' },
    { name: 'WideLockers', geo: 'wideLockers', what: 'the same wall of four numbered lockers, each locker wider: a store file of bigger fixed-size records, such as relationships (nums, open, note, hot)' },
    { name: 'PlaceDesk', geo: 'placeDesk', what: 'a small desk with a fixed number of places and an open book in some of them: the buffer pool or a page cache, a book is a page in memory (places, books, hot)' }
  ];
  Object.assign(D, { NumLockers: NumLockers, WideLockers: WideLockers, PlaceDesk: PlaceDesk });
  SFZ_STORE13_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
