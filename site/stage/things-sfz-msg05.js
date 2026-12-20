/* ---- Systems from Zero · things for the lesson stage (writer msg05: msg-05 to msg-08) ----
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
      if (w * size > o.max) { var s2 = Math.max(size * .7, o.max / w); y -= .35 * (size - s2); size = +n(s2); if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs'; }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + '"' + (o.italic ? ' font-style="italic"' : '') + (o.opacity ? ' fill-opacity="' + o.opacity + '"' : '') + (fit ? fit.slice(1) + '"' : '') + '>' + esc(t) + '</text>';
  }

  // begin LogPage
  // LogPage: an open notebook on a wooden board that stands upright, with its face along U: two pages of five numbered

  // begin NoteRail
  // NoteRail: the coat rail of a cloakroom, long, with its face along U: a top bar on two posts, 1 to 8 numbered hooks,
  // and a small notebook on each hook. In this course: a topic and its partitions (the coat rail of the lesson on Redis
  // Cluster, where a ticket always picks the same hook, with the café notebook, a log, on each hook), and in a consumer
  // group the clerk who owns each hook.
  // o: hooks (1 to 8, default 6), lines (a number for each notebook, or a list with one number for each hook: 0 to 3 ink
  //    lines on the cover, default 2), pick (a hook index or a list: a green notebook, the hook that a key picks), hot (a
  //    hook index: a fat red notebook, a hot key), bad (a list of hook indices: a red frame and a cross, the order breaks
  //    there), fresh (a list of hook indices: a new hook with a green number), off (a list of hook indices: a faint
  //    notebook, a hook that nobody reads now), owners (a list with one text for each hook, 1 character: a round tag
  //    under the notebook with the initial of the clerk who owns it; '' is no owner), ribbon (a list of hook indices: a
  //    red bookmark ribbon on top of the notebook, a bookmark moved in time), highlight, enter, dim.
  // (x, y) is the top edge of the bar; floor at y + 70. Outline G.noteRail(x, y).
  var OWNER = { A: '#4c7bd9', B: '#e08a2c', N: '#3f9a57', O: '#8a5bb8', C: '#4c7bd9', M: '#c4554d' };
  function NoteRail(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 70, F = y + 72, s = '', g = '', i;
    var k = Math.max(1, Math.min(8, o.hooks || 6));
    var has = function (v, j) { return v != null && (Array.isArray(v) ? v.indexOf(j) >= 0 : v === j); };
    var step = k > 1 ? Math.min(22, (2 * hu - 20) / (k - 1)) : 0, a0 = -step * (k - 1) / 2;
    if (o.highlight) s += ring(x, F, hu + 8, 17);
    s += prism(x, F - 4, hu + 2, 9, 4, 'slab', { sdy: 3, sw: 1.2 });                    // the base
    var post = function (u) { var c = Q(x, y, u, 0); return prism(c[0], c[1], 2.2, 2.2, 68, WOOD, { shadow: false, sw: 1.1 }); };
    s += post(-hu + 2);                                                                    // the back post
    for (i = 0; i < k; i++) {
      var a = a0 + i * step, hot = has(o.hot, i), pick = has(o.pick, i), bad = has(o.bad, i), off = has(o.off, i);
      var w = hot ? 19 : 16, top = 10, h = hot ? 33 : 29, L = a - w / 2;
      var cover = hot ? '#d8443b' : pick ? '#3f9a57' : '#7b5ea7';
      var lines = Array.isArray(o.lines) ? (o.lines[i] == null ? 0 : o.lines[i]) : (o.lines == null ? 2 : o.lines);
      var nb = '';
      nb += '<path d="M' + n(a) + ',2 v4.6 q0,2.6 -2.4,2.6" fill="none" stroke="#5b6472" stroke-width="1.5" stroke-linecap="round"' + NS + '/>';   // the hook
      if (hot) nb += '<rect x="' + n(L + 2) + '" y="' + n(top + 2) + '" width="' + n(w) + '" height="' + n(h) + '" rx="1.4" fill="#f7c9c4" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';   // the fat block of pages
      nb += '<rect x="' + n(L) + '" y="' + top + '" width="' + n(w) + '" height="' + n(h) + '" rx="1.4" fill="' + cover + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      nb += '<rect x="' + n(a - 6.6) + '" y="' + (top + 2.2) + '" width="13.2" height="13.4" rx="1.4" fill="' + (has(o.fresh, i) ? '#dff1d6' : '#fdfaf5') + '" stroke="' + INK + '" stroke-width=".7"' + NS + '/>';
      nb += txt(a, top + 13.4, String(i), 12.4, { weight: 800, fill: has(o.fresh, i) ? '#2f7a45' : INK });
      for (var j = 0; j < Math.min(3, lines); j++) nb += '<path d="M' + n(a - 5) + ',' + n(top + 19.6 + j * 3) + ' h' + (j === 2 ? 6 : 10) + '" stroke="#fff" stroke-opacity=".85" stroke-width="1.2" stroke-linecap="round"/>';
      if (bad) {
        nb += '<rect x="' + n(L - 1.6) + '" y="' + (top - 1.6) + '" width="' + n(w + 3.2) + '" height="' + n(h + 3.2) + '" rx="2" fill="none" stroke="#c4302b" stroke-width="1.8"' + NS + '/>';
        nb += '<path d="M' + n(a - 4.4) + ',' + n(top + 17.6) + ' l8.8,8.8 m0,-8.8 l-8.8,8.8" stroke="#c4302b" stroke-width="1.8" stroke-linecap="round"/>';
      }
      if (has(o.ribbon, i)) nb += '<path d="M' + n(a + 3) + ',' + (top - 5) + ' h3.6 v11 l-1.5,-1.6 l-1.5,1.6 z" fill="#d9483b" stroke="' + INK + '" stroke-width=".8" stroke-linejoin="round"' + NS + '/>';
      var ow = o.owners && o.owners[i];
      if (ow) {
        var oc = OWNER[String(ow).charAt(0)] || '#7d7f8c', ty = top + h + 8.6;
        nb += '<path d="M' + n(a) + ',' + n(top + h) + ' v1" stroke="' + INK + '" stroke-width=".8"/>';
        nb += '<circle cx="' + n(a) + '" cy="' + n(ty) + '" r="7.6" fill="' + oc + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
        nb += txt(a, ty + 4.2, String(ow).slice(0, 1), 12, { weight: 800, fill: '#fff' });
      }
      g += off ? '<g opacity=".32">' + nb + '</g>' : nb;
    }
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    s += post(hu - 2);                                                                     // the front post
    s += prism(x, y, hu, 2.2, 3.6, WOOD, { shadow: false, sw: 1.2 });                     // the top bar
    return wrapG('ido-noterail', s, o);
  }
  G.noteRail = function (x, y) { return { x: x, y: y, a: 74, t: 72, hu: 70, hv: 9 }; };
  // end NoteRail

  // begin ReadBook
  // ReadBook: the open café notebook on an upright board, as LogPage, with two pages of five numbered lines, and with the
  // two marks of a reader: a finger on the line that the reader reads now, and a red bookmark ribbon above the next line
  // that a new reader starts at. In this course: a partition that a consumer reads; the finger is the position, the
  // ribbon is the committed offset.
  // o: lines (a list, 10 at most; each item is a text, 6 characters or fewer, or {t, k}: k 'ink' (default), 'new' (green:
  //      the line of this beat), 'red' (a line booked two times, or a wrong line), 'gone' (faint: lost)),
  //    from (the number of the first line, default 0; up to 4 digits), nums (false: no line numbers, a run with no known offsets), finger (a line index 0 to 9: a hand points at it),
  //    mark (a line index 0 to 10: the red ribbon above that line; 10 is after the last line), title (a short text on the
  //    cover tab, 10 characters or fewer), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; floor at y + 100. Outline G.readBook(x, y).
  function ReadBook(o) {
    o = o || {}; var one = o.pages === 1, x = o.x, y = o.y, hu = one ? 40 : 72, hv = 2.5, h = one ? 104 : 96, s = '', g = '', i;
    var RPC = one ? 6 : 5, ALL = one ? 6 : 10, colOf = function (j) { return one ? 0 : (j < 5 ? 0 : 1); };
    var lines = (o.lines || []).slice(0, ALL), from = o.from || 0;
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 12, 9, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                      // the board
    var T = o.title ? 17 : 5, PH = h - T - 4, RH = PH / RPC;
    if (o.title) {
      g += '<rect x="-40" y="2" width="80" height="14" rx="2" fill="#7b5ea7" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
      g += txt(0, 13.4, o.title, 12, { weight: 800, fill: '#fff' });
    }
    (one ? [0] : [-1, 1]).forEach(function (side) {
      var L = side < 0 ? -hu + 3 : side > 0 ? 1 : -hu + 3, W = side ? hu - 4 : 2 * hu - 6;
      g += '<rect x="' + n(L) + '" y="' + T + '" width="' + n(W) + '" height="' + PH + '" rx="1.4" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    });
    if (!one) g += '<path d="M0,' + T + ' V' + (T + PH) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.4"' + NS + '/>';
    var digits = String(from + ALL - 1).length, nw = o.nums === false ? 0 : digits * 7 + 1;
    var rowL = function (col) { return col ? 2.5 : -hu + 4.5; }, rowR = function (col) { return col || one ? hu - 2.5 : -1.5; };
    for (i = 0; i < ALL; i++) {
      var it = lines[i], col = colOf(i), row = i % RPC, L = rowL(col), R = rowR(col);
      var y0 = T + row * RH, base = y0 + RH - 4.4;
      g += '<path d="M' + n(L) + ',' + n(y0 + RH - .6) + ' H' + n(R) + '" stroke="#cfc5b8" stroke-width=".7" stroke-dasharray="1.6 1.4"' + NS + '/>';
      if (o.nums !== false) g += txt(L + .6, base, String(from + i), 12, { anchor: 'start', weight: 600, fill: '#8a8178' });
      if (it == null || it === '') continue;
      if (typeof it !== 'object') it = { t: it };
      var kd = it.k || 'ink', tx = L + nw + 1.6, tw = R - tx - (o.finger === i ? 14 : 1.5), cx = tx + tw / 2;
      if (kd === 'new' || kd === 'red') g += '<rect x="' + n(tx - 1) + '" y="' + n(y0 + 1) + '" width="' + n(R - tx + .5) + '" height="' + n(RH - 2.4) + '" rx="1" fill="' + (kd === 'new' ? '#dff1d6' : '#fde0dc') + '"' + (kd === 'red' ? ' stroke="#e5534b" stroke-width="1"' + NS : '') + '/>';
      var fill = { ink: INK, red: '#b3261e', new: '#2f7a45', gone: INK }[kd] || INK;
      g += txt(cx, base, it.t, 12.4, { weight: 800, fill: fill, opacity: kd === 'gone' ? .28 : 0 });
    }
    if (o.mark != null && o.mark >= 0 && o.mark <= ALL) {                                // the bookmark ribbon
      var mc = o.mark < ALL ? colOf(o.mark) : colOf(ALL - 1), mr = o.mark < ALL ? o.mark % RPC : RPC;
      var mL = mc ? 1.5 : -hu + 3.5, mR = mc || one ? hu - 2 : -1, my = T + mr * RH;
      g += '<rect x="' + n(mL) + '" y="' + n(my - 1.4) + '" width="' + n(mR - mL) + '" height="2.8" fill="#d9483b" stroke="' + INK + '" stroke-width=".6"' + NS + '/>';
      g += '<path d="M' + n(mL + 3) + ',' + n(my - 1.4) + ' h6 v14 l-3,-3 l-3,3 z" fill="#d9483b" stroke="' + INK + '" stroke-width=".8" stroke-linejoin="round"' + NS + '/>';
    }
    if (o.finger != null && o.finger >= 0 && o.finger < ALL) {                           // the finger of the reader
      var fc = colOf(o.finger), fy = T + (o.finger % RPC) * RH + RH / 2, fR = rowR(fc);
      g += '<rect x="' + n(fR - 15) + '" y="' + n(fy - 2.2) + '" width="12" height="4.4" rx="2.2" fill="#f1c27d" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';
      g += '<rect x="' + n(fR - 6.5) + '" y="' + n(fy - 5.2) + '" width="10" height="10.4" rx="3.6" fill="#f1c27d" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-readbook', s, o);
  }
  G.readBook = function (x, y) { return { x: x, y: y, a: 74, t: 100, parts: [{ hu: 72, hv: 2.5, t: 96 }, { z: 96, hu: 60, hv: 9, t: 4 }] }; };
  // ReadPage: the same notebook with one page of six lines, narrower (hu 40, 104 high): a log from near where only a
  // few lines matter. o: as ReadBook (lines: 6 at most; mark 0 to 6). Floor at y + 108. Outline G.readPage(x, y).
  function ReadPage(o) { return ReadBook(Object.assign({}, o, { pages: 1 })); }
  G.readPage = function (x, y) { return { x: x, y: y, a: 42, t: 108, parts: [{ hu: 40, hv: 2.5, t: 104 }, { z: 104, hu: 28, hv: 9, t: 4 }] }; };
  // end ReadBook

  var SFZ_MSG05_CATALOG = [
    { name: 'NoteRail', geo: 'noteRail', what: 'a long coat rail with 1 to 8 numbered hooks and a small notebook on each: a topic and its partitions, a key picks one hook; in a group, the clerk who owns each hook (hooks, lines, pick, hot, bad, fresh, off, owners, ribbon)' },
    { name: 'ReadPage', geo: 'readPage', what: 'the café notebook of ReadBook with one page of six numbered lines: a few lines of a log from near, a line in ink, green (new), red (twice or wrong) or faint (lines, from, nums, finger, mark, title)' },
    { name: 'ReadBook', geo: 'readBook', what: 'the open café notebook upright on a board, ten numbered lines, with the finger of the reader on one line and a red bookmark ribbon above the next line to start at: a partition, its position and its committed offset (lines, from, nums, finger, mark, title)' }
  ];
  Object.assign(D, { NoteRail: NoteRail, ReadBook: ReadBook, ReadPage: ReadPage });
  SFZ_MSG05_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
