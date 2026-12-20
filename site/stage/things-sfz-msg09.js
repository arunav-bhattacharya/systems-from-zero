/* ---- Systems from Zero · things for the lesson stage (writer msg09) ----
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
  // lines each, the left page first. In this course: a log seen from near, the café notebook of the course (a topic
  // partition, a stream), where each line keeps its offset, written in ink or still in pencil, with the initials of the
  // reader who took the line.
  // o: lines (a list, 10 at most; each item is a text, 5 characters or fewer, or {t, k, i, done}):
  //      t the text; k the kind: 'ink' (default, a written line), 'pencil' (grey, not decided yet), 'void' (pencil with a
  //      line through it: an aborted line that stays), 'mark' (a grey stamp with a short text: a control marker that no
  //      reader gets), 'red' (a line written two times, or a bad line), 'new' (green: the line of this beat), 'gone'
  //      (faint: trimmed); i initials next to the line (3 characters or fewer, such as 'w1'); done true crosses the
  //      initials out (the reader confirmed the line),
  //    from (the number of the first line, default 0), nonum (true: no line numbers), stop (the index of a line: a red rule above it, where a careful
  //    reader stops), highlight, enter, dim.
  // (x, y) is the top-face centre of the board; it stands on a foot, floor at y + 104. Outline G.logPage(x, y).
  function LogPage(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 64, hv = 2.5, h = 100, s = '', g = '', i;
    var lines = (o.lines || []).slice(0, 10), from = o.from || 0;
    if (o.highlight) s += ring(x, y + h + 4, hu + 7, 16);
    s += prism(x, y + h, hu - 14, 9, 4, 'slab', { sdy: 3 });                            // the foot
    s += prism(x, y, hu, hv, h, WOOD, { shadow: false, sw: 1.4 });                      // the board
    var T = 4, PH = h - T - 4, RH = PH / 5;
    [-1, 1].forEach(function (side) {                                                  // the two pages
      var L = side < 0 ? -hu + 3 : 1, W = hu - 4;
      g += '<rect x="' + n(L) + '" y="' + T + '" width="' + n(W) + '" height="' + PH + '" rx="1.4" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1"' + NS + '/>';
    });
    g += '<path d="M0,' + T + ' V' + (T + PH) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.4"' + NS + '/>';
    for (i = 0; i < 10; i++) {
      var it = lines[i], col = i < 5 ? 0 : 1, row = i % 5, L = col ? 2.5 : -hu + 4.5, R = col ? hu - 2.5 : -1.5;
      var y0 = T + row * RH, base = y0 + RH - 4.6;
      if (row < 4) g += '<path d="M' + n(L) + ',' + n(y0 + RH) + ' H' + n(R) + '" stroke="#cfc5b8" stroke-width=".7" stroke-dasharray="1.6 1.4"' + NS + '/>';
      if (!o.nonum) g += txt(L + 1, base, String(from + i), 12, { anchor: 'start', weight: 600, fill: '#8a8178' });   // the line number
      if (it == null || it === '') continue;
      if (typeof it !== 'object') it = { t: it };
      var k = it.k || 'ink', tx = L + (o.nonum ? 2 : 13), tagW = it.i ? 19 : 0, tw = R - tx - tagW - 1, cx = tx + tw / 2;
      if (k === 'new' || k === 'red') g += '<rect x="' + n(tx - 1.5) + '" y="' + n(y0 + 1.2) + '" width="' + n(R - tx + 1) + '" height="' + n(RH - 2.4) + '" rx="1.2" fill="' + (k === 'new' ? '#dff1d6' : '#fde0dc') + '"' + (k === 'red' ? ' stroke="#e5534b" stroke-width="1"' + NS : '') + '/>';
      if (k === 'mark') {
        g += '<rect x="' + n(cx - 12) + '" y="' + n(y0 + 2) + '" width="24" height="' + n(RH - 4) + '" rx="2.6" fill="#8f96a3" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';
        g += txt(cx, base, it.t, 12.6, { weight: 800, fill: '#fff', max: 21 });
      } else {
        var fill = { ink: INK, pencil: '#7d7680', void: '#7d7680', red: '#b3261e', new: '#2f7a45', gone: INK }[k] || INK;
        var soft = k === 'pencil' || k === 'void';
        g += txt(cx, base, it.t, 12.6, { weight: soft ? 600 : 800, fill: fill, italic: soft, max: tw, opacity: k === 'gone' ? .3 : 0 });
        if (soft) g += '<path d="M' + n(cx - tw / 2 + 2) + ',' + n(base + 2.2) + ' H' + n(cx + tw / 2 - 2) + '" stroke="#8d8790" stroke-width=".9" stroke-dasharray="1.6 1.3"' + NS + '/>';
        if (k === 'void') g += '<path d="M' + n(cx - tw / 2 + 1) + ',' + n(base - 4) + ' H' + n(cx + tw / 2 - 1) + '" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';
      }
      if (it.i) {                                                                       // the initials of the reader who took the line
        var ix = R - 9.5, iy = y0 + RH / 2;
        g += '<circle cx="' + n(ix) + '" cy="' + n(iy) + '" r="8.4" fill="#fff3c4" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
        g += txt(ix, iy + 4.2, it.i, 12, { weight: 800 });
        if (it.done) g += '<path d="M' + n(ix - 9.5) + ',' + n(iy + 5) + ' L' + n(ix + 9.5) + ',' + n(iy - 5) + '" stroke="#3f9a57" stroke-width="2.2" stroke-linecap="round"/>';
      }
    }
    if (o.stop != null && o.stop >= 0 && o.stop <= 10) {                                 // where a careful reader stops
      var sc = o.stop < 5 ? 0 : 1, sr = o.stop < 10 ? o.stop % 5 : 5;
      var sL = sc ? 1.5 : -hu + 3.5, sR = sc ? hu - 3 : -1, sy = T + sr * RH;
      g += '<path d="M' + n(sL) + ',' + n(sy) + ' H' + n(sR) + '" stroke="#d8443b" stroke-width="2.6" stroke-linecap="round"/>';
      g += '<path d="M' + n(sR - 1) + ',' + n(sy) + ' l6,-4 v8 z" fill="#d8443b" stroke="' + INK + '" stroke-width=".8" stroke-linejoin="round"/>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-logpage', s, o);
  }
  G.logPage = function (x, y) { return { x: x, y: y, a: 66, t: 104, parts: [{ hu: 64, hv: 2.5, t: 100 }, { z: 100, hu: 50, hv: 9, t: 4 }] }; };
  // end LogPage

  var SFZ_MSG09_CATALOG = [
    { name: 'LogPage', geo: 'logPage', what: 'an open notebook upright on a board, two pages of five numbered lines: a log from near, such as a partition or a stream; a line in ink or pencil, a struck pencil line (aborted), a grey stamp (a marker), red (twice), the initials of the reader who took it, crossed out when done, and a red rule where a careful reader stops (lines, from, nonum, stop)' }
  ];
  Object.assign(D, { LogPage: LogPage });
  SFZ_MSG09_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
