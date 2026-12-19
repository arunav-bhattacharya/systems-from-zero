/* ---- JVM Workbench · more things for the lesson stage: the stories of kt, fp and ksp ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism, cyl = D.cyl;
  var INK = '#211e1b', SHADOW = '#6b5236';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var PAPER = { top: '#fdfaf5', side: '#e7ddd0' }, WOOD = { top: '#ecd2a6', side: '#d6ab72' }, DARK = { top: '#3d3947', side: '#2b2833' };
  var PEN = '#b79ce6';   // the colour of the pen, and of the packet "mine": the thing that moves is the pen
  // the left face (front, along U) of a prism at (x, y): local (a along U, z down from the top edge)
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  // the green floor mark of an active thing, the same as in library.js (the page gives it the accent)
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
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + INK + fit + '">' + esc(t) + '</text>';
  }

  // ---- parts that more than one thing uses ----
  // a person behind a table: the person first, then the table. The front edge of the table is along U.
  function atTable(x, y, hu, hv, h, o, d, mat) {
    var c = Q(x, y + h, 0, hv + 8), s = '';
    if (o.highlight) s += ring(x, y + h, hu + 9, hv + 12);
    if (o.person !== false) s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || d.shirt, skin: o.skin || d.skin, hair: o.hair || d.hair, bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    return s + prism(x, y, hu, hv, h, mat || WOOD, { sdy: 4, sw: 1.5 });
  }
  // grey lines of text on a paper: x0, width, and the y of each line
  function lines(x0, w, ys, c) { return ys.map(function (b, k) { return '<path d="M' + n(x0) + ',' + n(b) + ' h' + n(k % 2 ? w * .78 : w) + '" stroke="' + (c || INK) + '" stroke-opacity="' + (c ? 1 : .42) + '" stroke-width="1.7" stroke-linecap="round"' + NS + '/>'; }).join(''); }
  function rect(x, y, w, h, f, r, sw) { return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 1.4) + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (sw || 1.2) + '"' + NS + '/>'; }

  // begin SongStand
  // SongStand: a singer behind a music stand with an open folder. In this course: a caller, with the code that it runs.
  // o: rows (a list of 4 at most: 'old' a plain line, 'own' her own line, 'copy' a line that you copied, 'stop' a red line, 'nod' a green line), slip (true: she holds a slip),
  //    sing (true: notes in the air), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top of the folder; floor at y + 46. Outline G.songStand(x, y).
  function SongStand(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = Q(x, y + 46, 0, 15), R = o.rows || ['old', 'old'], g, C = { old: '#b9b0a4', own: '#f0803c', copy: '#4f8fd0', stop: '#d8433b', nod: '#3f9c5c' };
    if (o.highlight) s += ring(x, y + 46, 25, 24);
    s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'purple', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, glasses: o.glasses, face: o.face || 'left', hold: 'none' });
    s += cyl(x, y + 42, 9, 4, DARK, { sw: 1.2, shadow: true }) + '<path d="M' + P([x, y + 43]) + ' V' + n(y + 26) + '" stroke="' + INK + '" stroke-width="3.4"/>';
    g = rect(-21, 0, 42, 30, '#3d3947', 2, 1.4) + rect(-19, 2, 18.6, 25, '#fffaf0', 1, 1) + rect(.4, 2, 18.6, 25, '#fffaf0', 1, 1);
    for (var i = 0; i < Math.min(8, R.length); i++) { var a = i < 4 ? -16.4 : 3, b = 7 + (i % 4) * 5.4; g += '<path d="M' + a + ',' + n(b) + ' h13.4" stroke="' + C[R[i]] + '" stroke-width="' + (R[i] === 'old' ? 2 : 3.6) + '" stroke-linecap="round"' + NS + '/>'; }
    s += '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>';
    if (o.slip) { var q = Q(x, y + 18, -27, 12); s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 12) + ') rotate(-10)">' + rect(-9, -7, 18, 14, '#ffe39a', 1, 1.2) + '<path d="M-5,-2 h10 M-5,2 h7" stroke="#f0803c" stroke-width="2.4" stroke-linecap="round"/></g>'; }
    if (o.sing) { s += [[c[0] + 20, c[1] - 62], [c[0] + 33, c[1] - 74]].map(function (p) { return '<path d="M' + P(p) + ' v-11 l7,-2 v11" fill="none" stroke="#e0762f" stroke-width="1.8" stroke-linejoin="round"/><ellipse cx="' + n(p[0] - 2.4) + '" cy="' + n(p[1]) + '" rx="3.2" ry="2.4" fill="#e0762f"/><ellipse cx="' + n(p[0] + 4.6) + '" cy="' + n(p[1] - 2) + '" rx="3.2" ry="2.4" fill="#e0762f"/>'; }).join(''); }
    return wrapG('ido-songstand', s, o);
  }
  G.songStand = function (x, y) { return { x: x, y: y, a: 40, t: 46, hu: 20, hv: 18 }; };
  // end SongStand

  // begin MasterBook
  // MasterBook: one large open book on a table. In this course: the one body of a function that all the callers use.
  // o: label (a text of 5 characters at most, on the front of the table), fix (true: a corrected line, in green), bad (true: a wrong line, in red), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 28. Outline G.masterBook(x, y).
  function MasterBook(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 17, s = '', c = [x, y - 5];
    if (o.highlight) s += ring(x, y + 28, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 28, WOOD, { sdy: 4, sw: 1.5 });
    if (o.label) s += '<g transform="' + onLeft(x, y, hv) + '">' + rect(-20, 6, 40, 16, '#fff', 2) + txt(0, 18.6, o.label, 13, { weight: 800, max: 36 }) + '</g>';
    s += prism(c[0], c[1], 22, 14, 5, { top: '#8f4a63', side: '#6e3149' }, { shadow: false, sw: 1.3 }) + prism(c[0], c[1] - 3, 20, 12, 3, PAPER, { shadow: false, sw: 1.2 });
    var g = '<path d="M0,-12 V12" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.1"/>', i;
    for (i = 0; i < 4; i++) g += '<path d="M-17,' + n(-7.4 + i * 4.8) + ' h13 M4,' + n(-7.4 + i * 4.8) + ' h13" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.5"/>';
    if (o.fix || o.bad) g += '<path d="M4,2.2 h13" stroke="' + (o.fix ? '#3f9c5c' : '#d8433b') + '" stroke-width="4"/>';
    return wrapG('ido-masterbook', s + '<g transform="' + onTop(c[0], c[1] - 3) + '">' + g + '</g>', o);
  }
  G.masterBook = function (x, y) { return { x: x, y: y, a: 43, t: 28, hu: 29, hv: 19 }; };
  // end MasterBook

  // begin PipeOrgan
  // PipeOrgan: an organ with its pipes and its player. In this course: the helper that does the real work, behind a small door.
  // o: play (true: notes come out), shirt, skin, hair, glasses, highlight, enter, dim.
  // (x, y) is the top-face centre of the case; floor at y + 40. Outline G.pipeOrgan(x, y).
  function PipeOrgan(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 9, s = '', i, c, T = { top: '#e6e9ef', side: '#9aa3b2', round: '#c9ced6' };
    if (o.highlight) s += ring(x, y + 40, hu + 9, hv + 19);
    s += prism(x, y, hu, hv, 40, { top: '#c98a4b', side: '#a56a35' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 7; i++) { var h = [20, 27, 34, 40, 34, 27, 20][i]; c = Q(x, y, -23 + i * 7.6, 1); s += cyl(c[0], c[1] - h, 3.4, h, T, { sw: 1.2 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 5) + '" rx="1.7" ry="2.4" fill="' + INK + '" opacity=".75"/>'; }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + rect(-19, 12, 38, 8, '#fffaf0', 1, 1.2) + '<path d="M-14,12 v5 M-9,12 v5 M-4,12 v5 M1,12 v5 M6,12 v5 M11,12 v5 M16,12 v5" stroke="' + INK + '" stroke-width="2.4"/></g>';
    c = Q(x, y + 40, -2, -hv - 13); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'green', skin: o.skin || 'light', hair: o.hair || '#8d8d93', glasses: o.glasses, face: 'right', hold: 'none' });
    if (o.play) s += [[x + 33, y - 32], [x + 45, y - 20]].map(function (p) { return '<path d="M' + P(p) + ' v-11 l7,-2 v11" fill="none" stroke="#e0762f" stroke-width="1.8" stroke-linejoin="round"/><ellipse cx="' + n(p[0] - 2.4) + '" cy="' + n(p[1]) + '" rx="3.2" ry="2.4" fill="#e0762f"/><ellipse cx="' + n(p[0] + 4.6) + '" cy="' + n(p[1] - 2) + '" rx="3.2" ry="2.4" fill="#e0762f"/>'; }).join('');
    return wrapG('ido-pipeorgan', s, o);
  }
  G.pipeOrgan = function (x, y) { return { x: x, y: y, a: 74, t: 40, parts: [{ hu: 29, hv: 9, t: 40 }] }; };
  // end PipeOrgan

  // begin CheeseTable
  // CheeseTable: a person behind a table with a cheese and a scale. In this course: the JVM, which sees only a number.
  // o: value (the number on the scale, 5 characters at most), cheese (0 to 3: the size of the piece), knife (false: no knife), person (false: nobody), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.cheeseTable(x, y).
  function CheeseTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = atTable(x, y, 31, 17, 26, o, { shirt: 'blue', skin: 'mid', hair: '#3b2a20' }), k = o.cheese == null ? 2 : o.cheese, a = Q(x, y, 15, -2), b = Q(x, y, -14, 0);
    s += '<g transform="' + onLeft(x, y, 17) + '">' + rect(-25, 5, 50, 16, '#2b2833', 2) + '<text x="0" y="17.8" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#b8f0c0">' + esc(o.value == null ? '0' : o.value) + '</text></g>';
    s += cyl(b[0], b[1] - 4, 15, 4, { top: '#e6e9ef', side: '#8e94a1', round: '#b9c0ca' }, { sw: 1.2 });
    if (k) { var r = [0, 6, 10, 13][k]; s += cyl(b[0], b[1] - 4 - 6 - k * 2, r, 6 + k * 2, { top: '#ffe08a', side: '#e0a526', round: '#f2bf45' }, { sw: 1.3 }) + '<ellipse cx="' + n(b[0] - r * .35) + '" cy="' + n(b[1] - 10 - k * 2) + '" rx="1.8" ry="1" fill="#d79a22"/><ellipse cx="' + n(b[0] + r * .4) + '" cy="' + n(b[1] - 9 - k * 2) + '" rx="1.8" ry="1" fill="#d79a22"/>'; }
    if (o.knife !== false) s += '<path d="M' + P([a[0] - 9, a[1] - 1]) + ' l15,-5 l3,3 l-12,5 Z" fill="#e6e9ef" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/><path d="M' + P([a[0] + 7, a[1] - 5]) + ' l8,-3" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/>';
    return wrapG('ido-cheesetable', s, o);
  }
  G.cheeseTable = function (x, y) { return { x: x, y: y, a: 48, t: 26, hu: 33, hv: 19 }; };
  // end CheeseTable

  // begin CheeseShelf
  // CheeseShelf: two boards with places for cheeses, loose or each in a box. In this course: the place where a value goes, plain or as an object.
  // o: items (a list of 6 at most: 'c' a loose cheese, 'b' a cheese in a box, '' an empty place), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 74. Outline G.cheeseShelf(x, y).
  function CheeseShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 8, s = '', L = o.items || [], i, c, r;
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 9);
    s += prism(x, y + 8, hu, 2, 66, { top: '#ecd2a6', side: '#c79a5f' }, { sdy: 4, sw: 1.4 });
    for (r = 0; r < 2; r++) {
      c = Q(x, y + 42 + r * 26, 0, -hv); s += prism(c[0], c[1], hu, hv, 4, WOOD, { shadow: false, sw: 1.3 });
      for (i = 0; i < 3; i++) { var k = L[r * 3 + i], q = Q(x, y + 42 + r * 26, -21 + i * 21, -hv);
        if (k === 'b') s += prism(q[0], q[1] - 15, 8, 6.4, 15, { top: '#f3d3a4', side: '#dcae72' }, { shadow: false, sw: 1.3 }) + '<g transform="' + onLeft(q[0], q[1] - 15, 6.4) + '"><rect x="-5" y="4" width="10" height="7" fill="#fff" stroke="' + INK + '" stroke-width="1"/></g>';
        else if (k === 'c') s += cyl(q[0], q[1] - 9, 8, 9, { top: '#ffe08a', side: '#e0a526', round: '#f2bf45' }, { sw: 1.3 }); }
    }
    s += '<g transform="' + onLeft(x, y, 2) + '">' + rect(-27, 0, 54, 17, '#fff', 2) + txt(0, 13, o.sign || 'shelf', 13, { weight: 800, max: 50 }) + '</g>';
    return wrapG('ido-cheeseshelf', s, o);
  }
  G.cheeseShelf = function (x, y) { return { x: x, y: y, a: 40, t: 74, parts: [{ hu: 33, hv: 16, t: 74 }] }; };
  // end CheeseShelf

  // begin NameBook
  // NameBook: a small book on a high stand, with one name in it. In this course: a final field that keeps one reference.
  // o: name (a text of 6 characters at most), old (true: the name is crossed out), lock (true: the ink is dry, with a small padlock), highlight, enter, dim.
  // (x, y) is the top of the book; its face is along U; floor at y + 54. Outline G.nameBook(x, y).
  function NameBook(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g;
    if (o.highlight) s += ring(x, y + 54, 26, 19);
    s += prism(x, y + 48, 13, 9, 6, WOOD, { sdy: 3, sw: 1.3 }) + prism(x, y + 24, 3.4, 3.4, 25, WOOD, { shadow: false, sw: 1.3 });
    g = rect(-26, 0, 52, 32, '#7a3f55', 2.4, 1.5) + rect(-23, 2.6, 46, 26, '#fffaf0', 1, 1) + txt(0, 20.4, o.name || '', 14, { weight: 800, max: 42 });
    if (o.old) g += '<path d="M-20,16 H20" stroke="#d8433b" stroke-width="2.6"' + NS + '/>';
    if (o.lock) g += '<path d="M15.4,29 v-3 a3.6,3.6 0 0 1 7.2,0 v3" fill="none" stroke="' + INK + '" stroke-width="1.8"' + NS + '/>' + rect(13, 28, 12, 9, '#efb041', 1.4, 1.2);
    return wrapG('ido-namebook', s + '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>', o);
  }
  G.nameBook = function (x, y) { return { x: x, y: y, a: 30, t: 54, parts: [{ hu: 26, hv: 2, t: 34 }, { z: 48, hu: 13, hv: 9, t: 6 }] }; };
  // end NameBook

  // begin RoomKeeper
  // RoomKeeper: a servant with a lantern at a small desk with a book. In this course: a delegate, the object that keeps the value of one property.
  // o: value (the text in the book, 6 characters at most), lamp (false: the lantern is dark), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the desk; floor at y + 26. Outline G.roomKeeper(x, y).
  function RoomKeeper(o) {
    o = o || {}; var x = o.x, y = o.y, s = atTable(x, y, 26, 14, 26, o, { shirt: 'green', skin: 'light', hair: '#5b4634' }, { top: '#c98a6a', side: '#9b5f45' }), q = Q(x, y, 17, 2), on = o.lamp !== false;
    s += '<g transform="' + onLeft(x, y, 14) + '">' + rect(-23, 4, 46, 18, '#fffaf0', 1.6) + txt(0, 17.6, o.value || '', 13, { weight: 800, max: 42 }) + '</g>';
    if (on) s += '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 12) + '" r="13" fill="#ffd84d" opacity=".35"/>';
    s += prism(q[0], q[1] - 4, 5, 5, 4, DARK, { shadow: false, sw: 1.1 }) + '<rect x="' + n(q[0] - 4.6) + '" y="' + n(q[1] - 19) + '" width="9.2" height="14" rx="2" fill="' + (on ? '#ffe58a' : '#8e94a1') + '" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([q[0] - 5.6, q[1] - 19]) + ' h11.2 l-3,-4 h-5.2 Z" fill="' + DARK.top + '" stroke="' + INK + '" stroke-width="1.1"/>';
    return wrapG('ido-roomkeeper', s, o);
  }
  G.roomKeeper = function (x, y) { return { x: x, y: y, a: 40, t: 26, hu: 28, hv: 16 }; };
  // end RoomKeeper

  // begin ClipForm
  // ClipForm: a large form on a clipboard, with the sheet of one section on top of the main sheet. In this course: a builder, and the builder around it.
  // o: main (3 texts of 8 characters at most on the main sheet), top (the texts of the front sheet, 2 at most; none: no front sheet), head (the title of the front sheet, 7 characters at most),
  //    bad (the index of a wrong row of the main sheet), cover (true: a red cover is on the main sheet), shut (true: a seal on the clip), highlight, enter, dim.
  // (x, y) is the top edge of the board; its face is along U; floor at y + 88. Outline G.clipForm(x, y).
  function ClipForm(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 40, s = '', M = o.main || [], T = o.top, g, i;
    if (o.highlight) s += ring(x, y + 88, hu + 8, 17);
    s += prism(x, y + 84, hu - 6, 9, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y + 4, hu, 2.6, 80, { top: '#c79a57', side: '#a5743a' }, { shadow: false, sw: 1.5 });
    g = rect(-36, 6, 72, 74, '#fffaf0', 1.6) + rect(-12, -3, 24, 10, '#9aa3b2', 2.4, 1.3);
    for (i = 0; i < 3; i++) { var b = 11 + i * 12.4; if (o.cover) continue; g += (o.bad === i ? '<rect x="-34" y="' + n(b) + '" width="68" height="12" rx="1.4" fill="#f8c9c4"/>' : '') + txt(0, b + 10, M[i] || '', 12.6, { weight: 700, max: 67 }); }
    if (o.cover) g += rect(-33, 10, 66, 36, '#e5837b', 2) + '<path d="M-24,17 L24,39 M24,17 L-24,39" stroke="#fff" stroke-width="3" stroke-opacity=".75"' + NS + '/>';
    if (T) { g += rect(-39, 46, 78, 38, '#e6f0fb', 2, 1.5) + rect(-39, 46, 78, 12.6, '#a9c9ea', 2, 1.3) + txt(0, 56.2, o.head || '', 12.6, { weight: 800, max: 72 }); for (i = 0; i < Math.min(2, T.length); i++) g += txt(0, 69 + i * 12, T[i], 12.6, { weight: 700, max: 72 }); }
    if (o.shut) g += '<circle cx="0" cy="2" r="7" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3"' + NS + '/>';
    return wrapG('ido-clipform', s + '<g transform="' + onLeft(x, y, 2.6) + '">' + g + '</g>', o);
  }
  G.clipForm = function (x, y) { return { x: x, y: y, a: 46, t: 88, parts: [{ y: 4, hu: 40, hv: 2.6, t: 84 }, { z: 84, hu: 34, hv: 9, t: 4 }] }; };
  // end ClipForm

  // begin WeddingTable
  // WeddingTable: a long table with a white cloth, plates and a cake. In this course: the result that the user gets.
  // o: plates (0 to 8), cake (false: no cake), flowers (true), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 26. Outline G.weddingTable(x, y).
  function WeddingTable(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 17, s = '', i, c, m = o.plates == null ? 8 : o.plates, W = { top: '#ffffff', side: '#e4dfd6', round: '#f2eee7' };
    if (o.highlight) s += ring(x, y + 26, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 26, W, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-36,6 q4.5,7 9,0 t9,0 t9,0 t9,0 t9,0 t9,0 t9,0 t9,0" fill="none" stroke="#d98ea6" stroke-width="2"' + NS + '/></g>';
    for (i = 0; i < m; i++) { c = Q(x, y, (i % 4 - 1.5) * (o.cake === false ? 17 : 17), i < 4 ? 10.5 : -10.5); if (i < 4) s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="6.6" ry="3.4" fill="#cfe0f2" stroke="' + INK + '" stroke-width="1.2"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="3.4" ry="1.7" fill="#fff"/>'; }
    if (o.cake !== false) { s += cyl(x, y - 10, 11, 10, W, { sw: 1.3 }) + cyl(x, y - 18, 7.6, 8, { top: '#fbd9e2', side: '#e0a0b4', round: '#f3c0cc' }, { sw: 1.3 }) + cyl(x, y - 25, 4.4, 7, W, { sw: 1.2 }) + '<path d="M' + P([x, y - 27]) + ' q-5,-6 -2.4,-7.4 q2,-.6 2.4,1.6 q.4,-2.2 2.4,-1.6 q2.6,1.4 -2.4,7.4 Z" fill="#e5534b" stroke="' + INK + '" stroke-width=".9"/>'; }
    for (i = 4; i < m; i++) { c = Q(x, y, (i % 4 - 1.5) * 17, -10.5); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="6.6" ry="3.4" fill="#cfe0f2" stroke="' + INK + '" stroke-width="1.2"/><ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="3.4" ry="1.7" fill="#fff"/>'; }
    return wrapG('ido-weddingtable', s, o);
  }
  G.weddingTable = function (x, y) { return { x: x, y: y, a: 52, t: 26, hu: 38, hv: 19 }; };
  // end WeddingTable

  // begin Balloon
  // Balloon: a hot-air balloon with its basket. In this course: the code that trusts a check.
  // o: fly (true: it is in the air), flat (true: it has no air and lies on the grass), fire (true: the burner is on), color, highlight, enter, dim.
  // (x, y) is the top edge of the basket on the ground; floor at y + 22. Outline G.balloon(x, y).
  function Balloon(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', up = o.fly ? 20 : 0, b = y - up, C = o.color || '#f0803c', t = b - 62;
    if (o.highlight) s += ring(x, y + 22, 30, 30);
    if (o.fly) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + 22) + '" rx="22" ry="9" fill="' + SHADOW + '" opacity=".25" filter="url(#ido-blur-md)"/>';
    if (o.flat) s += '<path d="M' + P([x - 44, y + 12]) + ' Q' + P([x - 46, y - 4]) + ' ' + P([x - 22, y - 2]) + ' Q' + P([x - 2, y - 10]) + ' ' + P([x + 8, y + 6]) + ' Q' + P([x - 6, y + 20]) + ' ' + P([x - 44, y + 12]) + ' Z" fill="' + C + '" stroke="' + INK + '" stroke-width="1.5"/><path d="M' + P([x - 36, y + 8]) + ' q16,-8 38,-2" fill="none" stroke="#ffe39a" stroke-width="4"/>';
    else {
      s += '<path d="M' + P([x - 10, b + 2]) + ' L' + P([x - 17, t + 24]) + ' M' + P([x + 10, b + 2]) + ' L' + P([x + 17, t + 24]) + '" stroke="' + INK + '" stroke-width="1.4"/>';
      s += '<path d="M' + P([x - 12, b - 22]) + ' C' + P([x - 22, b - 34]) + ' ' + P([x - 36, t + 18]) + ' ' + P([x - 36, t]) + ' A36,36 0 0 1 ' + P([x + 36, t]) + ' C' + P([x + 36, t + 18]) + ' ' + P([x + 22, b - 34]) + ' ' + P([x + 12, b - 22]) + ' Z" fill="' + C + '" stroke="' + INK + '" stroke-width="1.7"/>';
      s += '<path d="M' + P([x - 6, b - 22]) + ' C' + P([x - 12, b - 40]) + ' ' + P([x - 16, t + 14]) + ' ' + P([x - 15, t - 4]) + ' Q' + P([x - 12, t - 30]) + ' ' + P([x, t - 36]) + ' Q' + P([x + 12, t - 30]) + ' ' + P([x + 15, t - 4]) + ' C' + P([x + 16, t + 14]) + ' ' + P([x + 12, b - 40]) + ' ' + P([x + 6, b - 22]) + ' Z" fill="#ffe39a" stroke="' + INK + '" stroke-opacity=".6" stroke-width="1.1"/>';
      if (o.fire) s += '<path d="M' + P([x, b - 4]) + ' q-7,-6 0,-16 q7,10 0,16 Z" fill="#ffb02e" stroke="#d8433b" stroke-width="1.3"/>';
    }
    s += prism(x + (o.flat ? 18 : 0), b, 11, 11, 18, { top: '#8a5a34', side: '#b98552' }, { sdy: 3, sw: 1.5, shadow: !o.fly });
    return wrapG('ido-balloon', s, o);
  }
  G.balloon = function (x, y) { return { x: x, y: y, a: 40, t: 22, hu: 13, hv: 13 }; };
  // end Balloon

  // begin GasBottle
  // GasBottle: a gas bottle with a gauge and a place for a stamp. In this course: a value that can be null, and the contract of its check.
  // o: full (false: the needle is at zero), stamp (true: a green stamp OK), dark (true: nobody can read the gauge), highlight, enter, dim.
  // (x, y) is the top of the bottle; floor at y + 46. Outline G.gasBottle(x, y).
  function GasBottle(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', f = o.full !== false, a;
    if (o.highlight) s += ring(x, y + 46, 24, 24);
    s += cyl(x, y + 6, 15, 40, { top: '#f2a48a', side: '#c95f45', round: '#e5836a' }, { sw: 1.5, shadow: true }) + cyl(x, y, 6, 6, { top: '#c9ced6', side: '#8e94a1', round: '#aab1bd' }, { sw: 1.3 });
    s += '<circle cx="' + n(x + 17) + '" cy="' + n(y - 1) + '" r="10.5" fill="' + (o.dark ? '#b9b0a4' : '#fff') + '" stroke="' + INK + '" stroke-width="1.6"/>';
    if (!o.dark) { a = f ? -.7 : -2.6; s += '<path d="M' + P([x + 10, y + 3]) + ' a7,7 0 0 1 4,-9" fill="none" stroke="#d8433b" stroke-width="2.4"/><path d="M' + P([x + 17, y - 1]) + ' l' + n(7 * Math.cos(a)) + ',' + n(7 * Math.sin(a)) + '" stroke="' + INK + '" stroke-width="2" stroke-linecap="round"/>'; }
    else s += '<path d="M' + P([x + 13.6, y - 3]) + ' q3.4,-4 6,0 q0,2 -2.6,3 v2" fill="none" stroke="' + INK + '" stroke-width="1.8"/><circle cx="' + n(x + 17) + '" cy="' + n(y + 5) + '" r="1.2" fill="' + INK + '"/>';
    if (o.stamp) s += '<g transform="translate(' + n(x) + ' ' + n(y + 28) + ') rotate(-9)"><rect x="-13" y="-9" width="26" height="17" rx="2.4" fill="#e2f5df" stroke="#2f7d46" stroke-width="2"/><text x="0" y="4.6" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#2f7d46">OK</text></g>';
    return wrapG('ido-gasbottle', s, o);
  }
  G.gasBottle = function (x, y) { return { x: x, y: y, a: 34, t: 46, hu: 15, hv: 15 }; };
  // end GasBottle

  // begin LogBook
  // LogBook: a thick book with a cover and a ribbon, on a low table. In this course: a context value, such as a logbook, that goes from function to function.
  // o: label (a text of 6 characters at most), lines (0 to 4: the lines on the open page), color (the cover), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 24. Outline G.logBook(x, y).
  function LogBook(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', C = o.color || '#4f8fd0', i, g = '';
    if (o.highlight) s += ring(x, y + 24, 31, 25);
    s += prism(x, y, 24, 16, 24, WOOD, { sdy: 4, sw: 1.5 }) + '<g transform="' + onLeft(x, y, 16) + '">' + rect(-21, 4, 42, 16, '#fff', 2) + txt(0, 16.4, o.label || 'log', 13, { weight: 800, max: 38 }) + '</g>';
    s += prism(x, y - 4, 19, 12, 4, { top: C, side: C }, { shadow: false, sw: 1.3 }) + prism(x, y - 7, 17, 10.4, 3, PAPER, { shadow: false, sw: 1.1 });
    for (i = 0; i < (o.lines == null ? 2 : o.lines); i++) g += '<path d="M' + (i < 2 ? -14 : 3) + ',' + n(-4 + (i % 2) * 6) + ' h11" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/>';
    g += '<path d="M0,-10 V10" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/>';
    return wrapG('ido-logbook', s + '<g transform="' + onTop(x, y - 7) + '">' + g + '</g><path d="M' + P(Q(x, y - 7, 4, -10.4)) + ' l2,9 l3,-3 l2,4 v-9" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>', o);
  }
  G.logBook = function (x, y) { return { x: x, y: y, a: 40, t: 24, hu: 26, hv: 18 }; };
  // end LogBook

  // begin Suitcase
  // Suitcase: a suitcase with a paper note. In this course: a class file, and the note is its annotation.
  // o: note (a text of 6 characters at most; none: no note), open (true: the lid is up), shirt (true: full), form (true: an empty form lies in it), list (true: a packing list is on the lid), pocket (true: a sewn pocket), locked (true: a padlock),
  //    color, highlight, enter, dim. (x, y) is the top-face centre of the case; floor at y + 24. Outline G.suitcase(x, y).
  function Suitcase(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 29, hv = 17, H = 24, s = '', C = o.color || { top: '#7fb2d8', side: '#4b82ad' }, a, b, c;
    if (o.highlight) s += ring(x, y + H, hu + 8, hv + 8);
    if (o.open) { a = Q(x, y, -hu, hv); b = Q(x, y, hu, hv); s += '<path d="' + poly([a, [a[0] + 8, a[1] - 34], [b[0] + 8, b[1] - 34], b]) + '" fill="#5f97c2" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/><path d="' + poly([[a[0] + 4, a[1] - 4], [a[0] + 10, a[1] - 29], [b[0] + 4, b[1] - 29], [b[0] - 2, b[1] - 4]]) + '" fill="#f7e6cf" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/>';
      if (o.list) { c = [(a[0] + b[0]) / 2 + 4, (a[1] + b[1]) / 2 - 30]; s += '<path d="' + poly([[c[0] - 12, c[1] - 4], [c[0] + 10, c[1] + 7], [c[0] + 10, c[1] + 27], [c[0] - 12, c[1] + 16]]) + '" fill="#fff" stroke="' + INK + '" stroke-width="1.2"/>' + [2, 7, 12].map(function (k) { return '<path d="M' + P([c[0] - 8, c[1] + k]) + ' l14,7" stroke="#3f9c5c" stroke-width="2"/>'; }).join(''); } }
    s += prism(x, y, hu, hv, H, C, { sdy: 4, sw: 1.5 });
    if (o.open) { s += '<path d="' + poly([Q(x, y, -hu + 3, -hv + 3), Q(x, y, -hu + 3, hv - 3), Q(x, y, hu - 3, hv - 3), Q(x, y, hu - 3, -hv + 3)]) + '" fill="#f7e6cf" stroke="' + INK + '" stroke-width="1.1"/>';
      if (o.shirt) { c = Q(x, y, -11, 0); s += prism(c[0], c[1] - 5, 10, 10, 6, { top: '#f6c27a', side: '#d99a45' }, { shadow: false, sw: 1.2 }); c = Q(x, y, 13, 0); s += prism(c[0], c[1] - 4, 9, 9, 5, { top: '#b9dfb0', side: '#7fae5b' }, { shadow: false, sw: 1.2 }); }
      if (o.form) s += '<g transform="' + onTop(x, y - 1) + '">' + rect(-16, -9, 32, 18, '#fff', 1, 1.1) + '<path d="M-12,-4 h9 M-12,1 h9 M-12,6 h9" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1.6"/><path d="M2,-4 h10 M2,1 h10 M2,6 h10" stroke="#d8433b" stroke-width="1.6" stroke-dasharray="2 1.6"/></g>'; }
    else s += '<path d="M' + P(Q(x, y, 0, -hv)) + ' L' + P(Q(x, y, 0, hv)) + '" stroke="' + INK + '" stroke-opacity=".5" stroke-width="3.4"/>';
    var g = '<path d="M-7,0 q0,-7 7,-7 q7,0 7,7" fill="none" stroke="' + INK + '" stroke-width="3"' + NS + ' transform="translate(0 4)"/>' + '<path d="M-29,12 H29" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1.2"/>';
    if (o.pocket) g += rect(5, 9, 21, 13, '#f6c27a', 2) + '<path d="M8,12 h15" stroke="' + INK + '" stroke-width="1.2" stroke-dasharray="2 1.6"/>';
    if (o.locked) g += '<path d="M9,12 v-2.6 a4,4 0 0 1 8,0 v2.6" fill="none" stroke="' + INK + '" stroke-width="2"/>' + rect(6, 11, 14, 10, '#efb041', 1.6);
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.note) { c = Q(x, y, -17, -hv); s += '<g transform="matrix(1 .5 0 1 ' + n(c[0]) + ' ' + n(c[1]) + ')">' + rect(-12, 4, 40, 17, '#ffe39a', 1, 1.2) + txt(8, 17, o.note, 13, { weight: 800, max: 36 }) + '</g>'; }
    return wrapG('ido-suitcase', s, o);
  }
  G.suitcase = function (x, y) { return { x: x, y: y, a: 46, t: 24, hu: 31, hv: 19 }; };
  // end Suitcase

  // begin CaseMachine
  // CaseMachine: a machine like a small gate over a belt, with a lamp and a sign. In this course: a plugin that the compiler loads, or a program of the build.
  // o: sign (a text of 8 characters at most), on (true: the lamp is green), off (true: the lamp is red), item (false: nothing is in it), highlight, enter, dim.
  // (x, y) is the top-face centre of the machine; floor at y + 58. Outline G.caseMachine(x, y).
  function CaseMachine(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 15, s = '', L = o.on ? '#67c26a' : o.off ? '#e5534b' : '#b9c0ca', q = Q(x, y, 22, 4), M = { top: '#f1e6d2', side: '#cbb893' };
    if (o.highlight) s += ring(x, y + 58, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 58, M, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + rect(-29, 5, 58, 17, '#fff', 2) + txt(0, 18, o.sign || '', 13, { weight: 800, max: 54 }) + '<path d="M-22,58 V34 Q-22,28 -16,28 H16 Q22,28 22,34 V58 Z" fill="#4d4758" stroke="' + INK + '" stroke-width="1.4"' + NS + '/><path d="M-22,52 H22" stroke="#9aa3b2" stroke-width="5"' + NS + '/>' + (o.item === false ? '' : '<rect x="-11" y="37" width="22" height="12" rx="1.6" fill="#7fb2d8" stroke="' + INK + '" stroke-width="1.2"/><path d="M-4,37 v-3 h8 v3" fill="none" stroke="' + INK + '" stroke-width="1.6"/>') + '</g>';
    s += cyl(q[0], q[1] - 11, 5, 11, { top: L, side: L, round: L }, { sw: 1.3 }); q = Q(x, y, -16, 2); s += cyl(q[0], q[1] - 14, 4, 14, { top: '#8e94a1', side: '#6c7280', round: '#9aa3b2' }, { sw: 1.2 });
    return wrapG('ido-casemachine', s, o);
  }
  G.caseMachine = function (x, y) { return { x: x, y: y, a: 50, t: 58, hu: 35, hv: 17 }; };
  // end CaseMachine

  // begin OldCastle
  // OldCastle: a small castle with two towers and a gate. In this course: the place of a story, or the object that the code builds.
  // o: lit (0 to 4: the windows with light), flag (a colour), highlight, enter, dim.
  // (x, y) is the top-face centre of the wall; floor at y + 44. Outline G.oldCastle(x, y).
  function OldCastle(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 16, s = '', L = o.lit || 0, M = { top: '#e3ddd3', side: '#b7ad9f', round: '#cfc6b8' }, i, c;
    if (o.highlight) s += ring(x, y + 44, hu + 14, hv + 13);
    function tower(u, v, a, b) {
      var q = Q(x, y, u, v), t = cyl(q[0], q[1] - 18, 12, 62, M, { sw: 1.5, shadow: true }), w = function (dy, on) { return '<rect x="' + n(q[0] - 3.4) + '" y="' + n(q[1] + dy) + '" width="6.8" height="11" rx="3.2" fill="' + (on ? '#ffd84d' : '#4d4758') + '" stroke="' + INK + '" stroke-width="1.2"/>'; };
      return t + w(0, a) + w(22, b) + '<path d="M' + P([q[0] - 15, q[1] - 17]) + ' L' + P([q[0], q[1] - 46]) + ' L' + P([q[0] + 15, q[1] - 17]) + ' Q' + P([q[0], q[1] - 8]) + ' ' + P([q[0] - 15, q[1] - 17]) + ' Z" fill="#8f6bb0" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    }
    s += tower(-hu, 6, L > 0, L > 2);
    s += prism(x, y, hu, hv, 44, M, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 5; i++) { c = Q(x, y, -26 + i * 13, -hv + 2.4); s += prism(c[0], c[1] - 7, 3.6, 2.4, 7, M, { shadow: false, sw: 1.2 }); }
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-10,44 V24 Q0,8 10,24 V44 Z" fill="#7a4e2b" stroke="' + INK + '" stroke-width="1.4"/><path d="M-3.4,44 V16 M3.4,44 V16" stroke="' + INK + '" stroke-opacity=".5" stroke-width="1"/></g>';
    s += tower(hu, -6, L > 1, L > 3);
    c = Q(x, y, hu, -6); s += '<path d="M' + P([c[0], c[1] - 45]) + ' v-14" stroke="' + INK + '" stroke-width="1.8"/><path d="M' + P([c[0], c[1] - 59]) + ' l13,4 l-13,5 Z" fill="' + (o.flag || '#e5534b') + '" stroke="' + INK + '" stroke-width="1.1" stroke-linejoin="round"/>';
    return wrapG('ido-oldcastle', s, o);
  }
  G.oldCastle = function (x, y) { return { x: x, y: y, a: 66, t: 44, hu: 44, hv: 22 }; };
  // end OldCastle

  // begin HeadCook
  // HeadCook: the cook of the object Chef, with room for a name over the tall hat. In this course: the object behind an interface.
  // o: the options of Chef. (x, y) is the centre of the body, floor at y + 40. Outline G.headCook(x, y).
  function HeadCook(o) { return D.Chef(o); }
  G.headCook = function (x, y) { return { x: x, y: y, a: 68, t: 23, parts: [{ hu: 10, hv: 10, t: 40 }] }; };
  // end HeadCook

  // begin Hotel
  // Hotel: the house of the object House, with a sign on its roof. In this course: the user who waits for the result.
  // o: the options of House. (x, y) is the top-face centre of the walls, as for House. Outline G.hotel(x, y).
  function Hotel(o) { o = o || {}; return D.House(Object.assign({}, o, { enter: false })).replace('<g ', '<g data-k="hotel" '); }
  G.hotel = function (x, y) { var g = G.house(x, y); return Object.assign({}, g, { a: (g.a || 60) + 34, t: g.t }); };
  // end Hotel

  // begin WorkTable
  // WorkTable: a person behind a table with one thing on it and a label on the front. In this course: a function at its work, with the value that it has in its hands.
  // o: label (a text of 7 characters at most), item (a text: 'gears' | 'sand' | 'violin' | 'papers' | 'stones' | 'pan' | 'labels' | 'alarm' | 'masks' | 'lamp' | 'none'),
  //    person (false: the table is empty), shirt, skin, hair, bun, glasses, face, highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.workTable(x, y).
  function WorkTable(o) {
    o = o || {}; var x = o.x, y = o.y, s = atTable(x, y, 29, 16, 26, o, { shirt: 'blue', skin: 'mid', hair: '#3b2a20' }), q = Q(x, y, -7, 0), a, i, I = o.item || 'none';
    if (o.label) s += '<g transform="' + onLeft(x, y, 16) + '">' + rect(-26, 5, 52, 17, '#fff', 2) + txt(0, 18, o.label, 13, { weight: 800, max: 48 }) + '</g>';
    function gear(cx, cy, r, f) { var d = ''; for (var k = 0; k < 8; k++) { var t = k * Math.PI / 4; d += '<path d="M' + P([cx + Math.cos(t) * r * .8, cy + Math.sin(t) * r * .46]) + ' L' + P([cx + Math.cos(t) * r * 1.32, cy + Math.sin(t) * r * .76]) + '" stroke="' + INK + '" stroke-width="4"/>'; } return d + '<ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + r + '" ry="' + n(r * .58) + '" fill="' + f + '" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(cx) + '" cy="' + n(cy) + '" rx="' + n(r * .3) + '" ry="' + n(r * .18) + '" fill="' + INK + '"/>'; }
    if (I === 'gears') s += gear(q[0] - 9, q[1] - 2, 9, '#efb041') + gear(q[0] + 9, q[1] + 5, 7, '#c9ced6');
    if (I === 'sand') s += cyl(q[0] - 4, q[1] - 9, 10, 9, { top: '#f5e3b5', side: '#a7adb8', round: '#d5dae1' }, { sw: 1.2 }) + '<path d="M' + P([q[0] - 13, q[1] - 9]) + ' q9,-12 18,0 Z" fill="#f5e3b5" stroke="' + INK + '" stroke-width="1.2"/>' + cyl(q[0] + 15, q[1] - 5, 5, 8, { top: '#8fd0d8', side: '#4b9aa5', round: '#6cb7c1' }, { sw: 1.1 });
    if (I === 'violin') s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 3) + ') rotate(24)"><path d="M-17,0 c0,-8 8,-8 11,-4 c3,-3 11,-3 11,4 c0,7 -8,7 -11,4 c-3,4 -11,4 -11,-4 Z" fill="#b5612c" stroke="' + INK + '" stroke-width="1.4"/><path d="M3,0 H22 M19,-3 v6" stroke="' + INK + '" stroke-width="3"/><path d="M-9,0 H18" stroke="#ffe39a" stroke-width="1"/></g>';
    if (I === 'papers') for (i = 0; i < 4; i++) s += prism(q[0] + (i % 2) * 2, q[1] - 2 - i * 2.4, 12, 9, 2, PAPER, { shadow: false, sw: 1.1 });
    if (I === 'stones') [[-12, 0, 6, '#9aa3b2'], [2, 5, 5, '#ffd84d'], [6, -4, 4.4, '#9aa3b2'], [16, 7, 5, '#ffd84d']].forEach(function (p) { s += '<ellipse cx="' + n(q[0] + p[0]) + '" cy="' + n(q[1] + p[1] - 2) + '" rx="' + p[2] + '" ry="' + n(p[2] * .75) + '" fill="' + p[3] + '" stroke="' + INK + '" stroke-width="1.3"/>'; });
    if (I === 'pan') s += cyl(q[0], q[1] - 6, 13, 7, { top: '#f0803c', side: '#6c7280', round: '#9aa3b2' }, { sw: 1.3 }) + '<path d="M' + P([q[0] + 12, q[1] - 2]) + ' l14,7" stroke="' + INK + '" stroke-width="4.4" stroke-linecap="round"/>';
    if (I === 'labels') [[-12, -3], [0, 3], [12, 9]].forEach(function (p) { s += '<g transform="' + onTop(q[0] + p[0], q[1] + p[1] - 1) + '">' + rect(-8, -5, 16, 10, '#fff', 1, 1.2) + '<path d="M-5,0 h9" stroke="#e0762f" stroke-width="2.4"/></g>'; });
    if (I === 'alarm') s += cyl(q[0], q[1] - 6, 12, 6, { top: '#fff', side: '#c9ced6', round: '#e6e9ef' }, { sw: 1.3 }) + '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - 7) + '" r="2.6" fill="#e5534b" stroke="' + INK + '" stroke-width="1"/>';
    if (I === 'masks') [[-11, -3, '#e5534b'], [8, 5, '#4f8fd0']].forEach(function (p) { s += '<g transform="' + onTop(q[0] + p[0], q[1] + p[1] - 2) + '"><path d="M-9,-4 h18 q1,9 -5,8 q-3,0 -4,-3 q-1,3 -4,3 q-6,1 -5,-8 Z" fill="' + p[2] + '" stroke="' + INK + '" stroke-width="1.2"/><circle cx="-4" cy="-1" r="1.7" fill="#fff"/><circle cx="4" cy="-1" r="1.7" fill="#fff"/></g>'; });
    if (I === 'lamp') s += cyl(q[0], q[1] - 3, 8, 3, DARK, { sw: 1.2 }) + '<path d="M' + P([q[0], q[1] - 3]) + ' v-16 l10,-5" fill="none" stroke="' + INK + '" stroke-width="3"/><path d="M' + P([q[0] + 4, q[1] - 28]) + ' l14,6 l-2,8 l-17,-7 Z" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.3"/>';
    return wrapG('ido-worktable', s, o);
  }
  G.workTable = function (x, y) { return { x: x, y: y, a: 43, t: 26, hu: 31, hv: 18 }; };
  // end WorkTable

  // begin NoteCard
  // NoteCard: a large card on a stand, with a title and some lines. In this course: the arguments, a recipe, a label or a report that somebody reads.
  // o: title (a text of 9 characters at most), rows (3 texts of 10 characters at most), mark (a text: 'ok' a green tick, 'bad' a red cross), color (the bar of the title), blank (true: no lines), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 74. Outline G.noteCard(x, y).
  function NoteCard(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', R = o.rows || [], g, i;
    if (o.highlight) s += ring(x, y + 74, 41, 17);
    s += prism(x, y + 70, 22, 9, 4, 'slab', { sdy: 3, sw: 1.3 }) + prism(x, y + 54, 3, 2.5, 17, WOOD, { shadow: false, sw: 1.2 });
    g = rect(-37, 0, 74, 63, '#fffaf0', 3, 1.6) + '<path d="M-37,17 V3 q0,-3 3,-3 H34 q3,0 3,3 V17 Z" fill="' + (o.color || '#f5c95c') + '" stroke="' + INK + '" stroke-width="1.5"/>' + txt(0, 13, o.title || '', 13, { weight: 800, max: 68 });
    for (i = 0; i < 3; i++) { if (R[i]) g += txt(0, 30.5 + i * 12.4, R[i], 12.8, { weight: 600, max: 68 }); else if (!o.blank && !R.length) g += '<path d="M-28,' + n(27 + i * 11) + ' h' + [54, 40, 48][i] + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="2.4" stroke-linecap="round"/>'; }
    if (o.mark) g += '<circle cx="34" cy="60" r="9" fill="' + (o.mark === 'ok' ? '#67c26a' : '#e5534b') + '" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>' + (o.mark === 'ok' ? '<path d="M29.6,60.4 l3.2,3.4 l5.4,-6.6"' : '<path d="M30.6,56.6 l6.8,6.8 M37.4,56.6 l-6.8,6.8"') + ' fill="none" stroke="#fff" stroke-width="2.6" stroke-linecap="round"' + NS + '/>';
    return wrapG('ido-notecard', s + '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g>', o);
  }
  G.noteCard = function (x, y) { return { x: x, y: y, a: 42, t: 74, parts: [{ hu: 37, hv: 2, t: 58 }, { z: 70, hu: 22, hv: 9, t: 4 }] }; };
  // end NoteCard

  // begin DayLeaf
  // DayLeaf: a calendar on a low stand, with one day on its page. In this course: a hidden input, the date that a function reads with no parameter.
  // o: month (a text of 5 characters at most), day (a text of 2 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 62. Outline G.dayLeaf(x, y).
  function DayLeaf(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', g;
    if (o.highlight) s += ring(x, y + 62, 30, 17);
    s += prism(x, y + 57, 20, 9, 5, WOOD, { sdy: 3, sw: 1.3 });
    g = rect(-25, 0, 50, 57, '#fffaf0', 2.4, 1.6) + '<path d="M-25,18 V2.4 q0,-2.4 2.4,-2.4 H22.6 q2.4,0 2.4,2.4 V18 Z" fill="#e5534b" stroke="' + INK + '" stroke-width="1.5"/>' + '<text x="0" y="13.6" class="ido-t-obj" text-anchor="middle" font-size="13" font-weight="800" fill="#fff">' + esc(o.month || 'March') + '</text>' + txt(0, 46, o.day || '31', 27, { weight: 800, max: 40 });
    return wrapG('ido-dayleaf', s + '<g transform="' + onLeft(x, y, 0) + '">' + g + '</g><path d="M' + P(Q(x, y, -12, 0)) + ' v-5 M' + P(Q(x, y, 12, 0)) + ' v-5" stroke="' + INK + '" stroke-width="3" stroke-linecap="round"/>', o);
  }
  G.dayLeaf = function (x, y) { return { x: x, y: y, a: 34, t: 62, parts: [{ hu: 25, hv: 2, t: 57 }, { z: 57, hu: 20, hv: 9, t: 5 }] }; };
  // end DayLeaf

  // begin IceCounter
  // IceCounter: the counter of an ice cream parlour with tubs of ice cream, an awning and a person. In this course: the shell of a program, which meets the world.
  // o: tubs (0 to 4: the tubs that are full), open (false: the awning is closed), shirt, skin, hair, bun, highlight, enter, dim.
  // (x, y) is the top-face centre of the counter; floor at y + 28. Outline G.iceCounter(x, y).
  function IceCounter(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 33, hv = 17, s = '', i, c, m = o.tubs == null ? 4 : o.tubs, C = ['#f3a6bd', '#8a5a34', '#f7e6b2', '#a9d8a0'];
    if (o.highlight) s += ring(x, y + 28, hu + 8, hv + 12);
    c = Q(x, y + 28, 0, hv + 7); s += D.Person({ x: c[0], y: c[1] - 40, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#3b2a20', bun: o.bun, face: 'left', hold: 'none' });
    s += prism(x, y, hu, hv, 28, { top: '#f5f1ea', side: '#e7a3b6' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 4; i++) { c = Q(x, y, -23 + i * 12.4, 1); s += '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" rx="8" ry="4.6" fill="#4d4758" stroke="' + INK + '" stroke-width="1.2"/>' + (i < m ? '<path d="M' + P([c[0] - 7, c[1]]) + ' q7,-13 14,0 q-7,5 -14,0 Z" fill="' + C[i] + '" stroke="' + INK + '" stroke-width="1.2"/>' : ''); }
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-6,7 h12 l-6,17 Z" fill="#e0a868" stroke="' + INK + '" stroke-width="1.3"/><circle cx="0" cy="6" r="7" fill="#f3a6bd" stroke="' + INK + '" stroke-width="1.3"/><path d="M-27,10 v12 M27,10 v12" stroke="#fff" stroke-width="4"/></g>';
    return wrapG('ido-icecounter', s, o);
  }
  G.iceCounter = function (x, y) { return { x: x, y: y, a: 50, t: 28, hu: 35, hv: 19 }; };
  // end IceCounter

  // begin RollerCoaster
  // RollerCoaster: a small roller coaster with a hill, a loop and a car. In this course: the thing that a program protects with its checks.
  // o: car (0 to 2: at the station, on the hill, in the valley), highlight, enter, dim.
  // (x, y) is the centre of the platform; floor at y + 20. Outline G.rollerCoaster(x, y).
  function RollerCoaster(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', hu = 40, hv = 16, f = y + 12, i;
    if (o.highlight) s += ring(x, y + 20, hu + 7, hv + 7);
    s += prism(x, y + 12, hu, hv, 8, { top: '#bfe0a8', side: '#7fae5b' }, { sdy: 4, sw: 1.4 });
    var T = 'M' + P([x - 46, f - 10]) + ' C' + P([x - 30, f - 10]) + ' ' + P([x - 34, f - 66]) + ' ' + P([x - 18, f - 66]) + ' C' + P([x - 2, f - 66]) + ' ' + P([x - 6, f - 12]) + ' ' + P([x + 12, f - 4]) + ' C' + P([x + 24, f + 1]) + ' ' + P([x + 22, f - 34]) + ' ' + P([x + 34, f - 34]) + ' C' + P([x + 42, f - 34]) + ' ' + P([x + 40, f + 2]) + ' ' + P([x + 48, f + 10]);
    [[-34, -42, -11], [-18, -66, -4], [-5, -44, 0], [12, -4, 6], [33, -34, 8]].forEach(function (p) { s += '<path d="M' + P([x + p[0], f + p[1]]) + ' V' + n(f + p[2] + 6) + '" stroke="#8e94a1" stroke-width="3.4"/>'; });
    s += '<path d="' + T + '" fill="none" stroke="' + INK + '" stroke-width="7.4" stroke-linecap="round"/><path d="' + T + '" fill="none" stroke="#e5534b" stroke-width="4" stroke-linecap="round"/>';
    var p = [[-42, -12, 6], [-18, -68, 0], [12, -6, 22]][o.car || 0];
    s += '<g transform="translate(' + n(x + p[0]) + ' ' + n(f + p[1]) + ') rotate(' + p[2] + ')"><circle cx="-5" cy="-13" r="3.8" fill="#8d5a3a" stroke="' + INK + '" stroke-width="1.1"/><circle cx="5" cy="-13" r="3.8" fill="#f6c9a4" stroke="' + INK + '" stroke-width="1.1"/><path d="M-13,-11 h24 q4,0 4,5 v6 h-28 Z" fill="#4f8fd0" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/></g>';
    return wrapG('ido-rollercoaster', s, o);
  }
  G.rollerCoaster = function (x, y) { return { x: x, y: y, a: 96, t: 20, parts: [{ y: 12, hu: 40, hv: 16, t: 8 }] }; };
  // end RollerCoaster

  // begin CardRing
  // CardRing: a ring with cards on a stand, each card with one rule. In this course: a list of function values.
  // o: cards (1 to 4), word (the text on the front card, 7 characters at most), note (true: a small yellow note sits on the front card), highlight, enter, dim.
  // (x, y) is the top of the cards; floor at y + 62. Outline G.cardRing(x, y).
  function CardRing(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', m = o.cards || 3, i, C = ['#a9c9ea', '#b9dfb0', '#f3c0cc', '#ffe39a'];
    if (o.highlight) s += ring(x, y + 62, 24, 18);
    s += cyl(x, y + 58, 12, 4, DARK, { sw: 1.2, shadow: true }) + '<path d="M' + P([x, y + 58]) + ' V' + n(y - 8) + ' h-6" fill="none" stroke="' + INK + '" stroke-width="3.4" stroke-linejoin="round"/>';
    for (i = m - 1; i >= 0; i--) s += '<g transform="translate(' + n(x + i * 7) + ' ' + n(y - i * 4) + ')"><g transform="matrix(1 .5 0 1 0 0)">' + rect(-25, 0, 50, 38, i ? C[i] : '#fffaf0', 3, 1.5) + (i ? '' : '<path d="M-25,9 V3 q0,-3 3,-3 H22 q3,0 3,3 V9 Z" fill="#a9c9ea" stroke="' + INK + '" stroke-width="1.3"/>' + txt(0, 27, o.word || '', 13, { weight: 800, max: 46 })) + '</g></g>';
    if (o.note) s += '<g transform="translate(' + n(x + 14) + ' ' + n(y + 37) + ') matrix(1 .5 0 1 0 0)">' + rect(-9, 0, 18, 14, '#ffd84d', 1, 1.2) + '<path d="M-5,5 h10 M-5,9 h6" stroke="' + INK + '" stroke-width="1.5"/></g>';
    return wrapG('ido-cardring', s + '<circle cx="' + n(x - 6) + '" cy="' + n(y - 5) + '" r="7" fill="none" stroke="' + INK + '" stroke-width="4.4"/><circle cx="' + n(x - 6) + '" cy="' + n(y - 5) + '" r="7" fill="none" stroke="#c9ced6" stroke-width="1.8"/>', o);
  }
  G.cardRing = function (x, y) { return { x: x, y: y, a: 46, t: 62, parts: [{ hu: 25, hv: 8, t: 38 }, { z: 58, hu: 12, hv: 12, t: 4 }] }; };
  // end CardRing

  // begin Telescope
  // Telescope: a large telescope on a round base. In this course: a slow call that can fail, such as a web site.
  // o: cloud (true: a cloud is in front of it), star (true: it sees the comet), highlight, enter, dim.
  // (x, y) is the top of the base; floor at y + 30. Outline G.telescope(x, y).
  function Telescope(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 30, 30, 30);
    s += cyl(x, y, 23, 30, { top: '#e6e9ef', side: '#8e94a1', round: '#b9c0ca' }, { sw: 1.5, shadow: true }) + cyl(x, y - 16, 7, 18, { top: '#c9ced6', side: '#6c7280', round: '#9aa3b2' }, { sw: 1.3 });
    s += '<g transform="translate(' + n(x) + ' ' + n(y - 24) + ') rotate(-36)"><rect x="-30" y="-6" width="18" height="12" rx="2" fill="#4d4758" stroke="' + INK + '" stroke-width="1.5"/><rect x="-14" y="-9" width="46" height="18" rx="2.6" fill="#f5f1ea" stroke="' + INK + '" stroke-width="1.6"/><rect x="28" y="-12" width="9" height="24" rx="2.4" fill="#4f8fd0" stroke="' + INK + '" stroke-width="1.6"/><path d="M-2,-9 v18" stroke="' + INK + '" stroke-opacity=".4" stroke-width="1.6"/></g>';
    if (o.star) s += '<path d="M' + P([x + 44, y - 62]) + ' q-16,2 -30,-6" fill="none" stroke="#ffd84d" stroke-width="5" stroke-linecap="round" opacity=".8"/><path d="M' + P([x + 47, y - 70]) + ' l2.6,5.4 l6,.6 l-4.4,4 l1.2,5.8 l-5.4,-3 l-5.4,3 l1.2,-5.8 l-4.4,-4 l6,-.6 Z" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.2" stroke-linejoin="round"/>';
    if (o.cloud) s += '<path d="M' + P([x + 20, y - 46]) + ' q-9,0 -8,-8 q1,-7 9,-6 q4,-10 14,-7 q8,-2 10,6 q9,0 8,8 q-1,7 -9,7 Z" fill="#dfe4ea" stroke="' + INK + '" stroke-width="1.5"/>';
    return wrapG('ido-telescope', s, o);
  }
  G.telescope = function (x, y) { return { x: x, y: y, a: 52, t: 30, hu: 18, hv: 18 }; };
  // end Telescope

  // begin StoneRow
  // StoneRow: a long tray with stones from a river, gold or grey. In this course: the elements of a list.
  // o: stones (a list of 6 at most: 'g' gold, 'r' raw and grey, 'b' black, 'G' a large gold one, 'R' a large raw one), label (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the tray; floor at y + 18. Outline G.stoneRow(x, y).
  function StoneRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 36, hv = 12, s = '', L = o.stones || ['g', 'r', 'g', 'G', 'b'], C = { g: '#ffd84d', G: '#ffd84d', r: '#b9c0ca', R: '#b9c0ca', b: '#4d4758' };
    if (o.highlight) s += ring(x, y + 18, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 18, WOOD, { sdy: 4, sw: 1.5 }) + '<path d="' + poly([Q(x, y, -hu + 3, -hv + 3), Q(x, y, -hu + 3, hv - 3), Q(x, y, hu - 3, hv - 3), Q(x, y, hu - 3, -hv + 3)]) + '" fill="#8a5a34" stroke="' + INK + '" stroke-width="1.1"/>';
    L.slice(0, 6).forEach(function (k, i) { var c = Q(x, y, L.length === 1 ? 0 : -hu + 8 + i * (2 * hu - 16) / Math.max(1, Math.min(6, L.length) - 1), 0), r = k === 'G' || k === 'R' ? 7.4 : 4.8; if (!C[k]) return; s += '<path d="M' + P([c[0] - r, c[1]]) + ' l' + n(r * .4) + ',' + n(-r * 1.1) + ' l' + n(r * .9) + ',' + n(-r * .25) + ' l' + n(r * .7) + ',' + n(r * .85) + ' l' + n(-r * .25) + ',' + n(r) + ' l' + n(-r * 1.3) + ',' + n(r * .1) + ' Z" fill="' + C[k] + '" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>'; });
    if (o.label) s += '<g transform="' + onLeft(x, y, hv) + '">' + rect(-25, 1.5, 50, 15, '#fff', 2) + txt(0, 13.2, o.label, 12.8, { weight: 800, max: 46 }) + '</g>';
    return wrapG('ido-stonerow', s, o);
  }
  G.stoneRow = function (x, y) { return { x: x, y: y, a: 48, t: 18, hu: 38, hv: 14 }; };
  // end StoneRow

  // begin TallClock
  // TallClock: a tall wooden clock with a pendulum. In this course: the object that a chain of calls works on.
  // o: go (false: it does not work), paper (a text of 6 characters at most, on a paper that hangs on it), clean (true: it shines), highlight, enter, dim.
  // (x, y) is the top-face centre of the head; floor at y + 92. Outline G.tallClock(x, y).
  function TallClock(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', M = o.clean ? { top: '#e0a060', side: '#b5672c' } : { top: '#a98a6a', side: '#7c6048' }, g, b = o.go !== false;
    if (o.highlight) s += ring(x, y + 92, 24, 21);
    s += prism(x, y + 78, 17, 13, 14, M, { sdy: 4, sw: 1.5 }) + prism(x, y + 30, 13, 10, 48, M, { shadow: false, sw: 1.5 }) + prism(x, y, 17, 13, 31, M, { shadow: false, sw: 1.5 });
    g = '<circle cx="0" cy="15.5" r="12" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.6"/>' + (b ? '<path d="M0,15.5 V7 M0,15.5 L6.4,18.6" stroke="' + INK + '" stroke-width="2.3" stroke-linecap="round"/>' : '<path d="M0,15.5 L-5.4,21.6 M0,15.5 L4,23" stroke="#d8433b" stroke-width="2.3" stroke-linecap="round"/>');
    s += '<g transform="' + onLeft(x, y, 13) + '">' + g + '</g><g transform="' + onLeft(x, y + 30, 10) + '">' + rect(-8, 5, 16, 38, '#4d4758', 2, 1.3) + '<path d="M0,6 L' + (b ? 3 : 0) + ',30" stroke="#ffd84d" stroke-width="2"/><circle cx="' + (b ? 3.4 : 0) + '" cy="33" r="5" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.2"/></g>';
    s += '<path d="M' + P([x - 14, y - 2]) + ' Q' + P([x, y - 20]) + ' ' + P([x + 14, y - 2]) + ' Q' + P([x, y + 6]) + ' ' + P([x - 14, y - 2]) + ' Z" fill="' + M.top + '" stroke="' + INK + '" stroke-width="1.4"/>';
    if (o.paper) s += '<g transform="translate(' + n(x + 16) + ' ' + n(y + 48) + ') rotate(-5)">' + rect(-25, -9, 50, 19, '#ffe39a', 1.6, 1.3) + txt(0, 5, o.paper, 13, { weight: 800, max: 46 }) + '</g>';
    return wrapG('ido-tallclock', s, o);
  }
  G.tallClock = function (x, y) { return { x: x, y: y, a: 44, t: 92, parts: [{ hu: 17, hv: 13, t: 92 }] }; };
  // end TallClock

  // begin GlassOven
  // GlassOven: an oven for glass with a fire in its mouth and a chimney. In this course: one step of a chain that can go wrong.
  // o: fire (0 to 2, default 1), off (true: it is cold), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the oven; floor at y + 42. Outline G.glassOven(x, y).
  function GlassOven(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 18, s = '', c = Q(x, y, 12, -6), g;
    if (o.highlight) s += ring(x, y + 42, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 42, { top: '#d9a08a', side: '#b5654a' }, { sdy: 4, sw: 1.5 }) + cyl(c[0], c[1] - 24, 7, 25, { top: '#8f5040', side: '#8f5040', round: '#b5654a' }, { sw: 1.4 });
    g = '<path d="M-27,10 H27 M-27,32 H27 M-14,0 V10 M12,0 V10 M-20,32 V42 M18,32 V42" stroke="' + INK + '" stroke-opacity=".28" stroke-width="1.2"/><path d="M-13,40 V24 Q-13,13 0,13 Q13,13 13,24 V40 Z" fill="#3a2a2a" stroke="' + INK + '" stroke-width="1.6"/>';
    if (!o.off) g += '<path d="M-10,39 q-1,-9 4,-14 q1,5 4,4 q-1,-8 4,-12 q0,8 5,11 q4,5 2,11 Z" fill="#ff8a2e" stroke="#d8433b" stroke-width="1.2"/><path d="M-4,39 q0,-6 4,-9 q4,4 4,9 Z" fill="#ffd84d"/>';
    if (o.sign) g = g + rect(-25, -12, 50, 16, '#fff', 2) + txt(0, .4, o.sign, 13, { weight: 800, max: 46 });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.fire === 2) s += '<path d="M' + P([c[0] - 2, c[1] - 28]) + ' q-7,-6 0,-12 q7,-6 0,-13" fill="none" stroke="#8e94a1" stroke-width="4" stroke-linecap="round" opacity=".7"/>';
    return wrapG('ido-glassoven', s, o);
  }
  G.glassOven = function (x, y) { return { x: x, y: y, a: 78, t: 42, hu: 29, hv: 20 }; };
  // end GlassOven

  // begin GlassVase
  // GlassVase: a glass vase on a small table. In this course: the good result at the end of a chain, or the error in its place.
  // o: broken (true: pieces), note (a text of 7 characters at most: a red note in place of the vase), n (1 or 3 vases), highlight, enter, dim.
  // (x, y) is the top-face centre of the table; floor at y + 26. Outline G.glassVase(x, y).
  function GlassVase(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i;
    if (o.highlight) s += ring(x, y + 26, 30, 23);
    s += prism(x, y, 23, 15, 26, WOOD, { sdy: 4, sw: 1.5 });
    function vase(a, b, f) { return '<path d="M' + P([a - 7, b - 30]) + ' q3,3 2,8 q-9,6 -6,16 q2,7 11,7 q9,0 11,-7 q3,-10 -6,-16 q-1,-5 2,-8 Z" fill="' + f + '" fill-opacity=".88" stroke="' + INK + '" stroke-width="1.5"/><ellipse cx="' + n(a) + '" cy="' + n(b - 30) + '" rx="7" ry="2.8" fill="#e6f6f8" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([a - 5, b - 12]) + ' q-2,5 1,8" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>'; }
    if (o.note) s += '<g transform="translate(' + n(x) + ' ' + n(y - 12) + ') rotate(-5)">' + rect(-29, -11, 58, 21, '#f8c9c4', 2, 1.4) + txt(0, 4.4, o.note, 13, { weight: 800, max: 54 }) + '</g>';
    else if (o.broken) [[-12, 0, 0], [-2, 4, 40], [8, -3, 80], [13, 6, 20], [-4, -5, 130]].forEach(function (p) { s += '<path transform="translate(' + n(x + p[0]) + ' ' + n(y + p[1]) + ') rotate(' + p[2] + ')" d="M-6,3 L0,-5 L6,2 Z" fill="#8fd0d8" stroke="' + INK + '" stroke-width="1.2"/>'; });
    else if (o.n === 3) s += vase(x + 11, y - 5, '#f3a6bd') + vase(x - 11, y - 4, '#8fd0d8') + vase(x + 1, y + 5, '#b9dfb0');
    else s += vase(x, y + 1, '#8fd0d8');
    return wrapG('ido-glassvase', s, o);
  }
  G.glassVase = function (x, y) { return { x: x, y: y, a: 70, t: 26, hu: 25, hv: 17 }; };
  // end GlassVase

  // begin Fridge
  // Fridge: a tall fridge with two doors. In this course: the world outside, or a real service that a test does not use.
  // o: open (true: the door is open), food (0 to 3, default 3: what lies in it), note (a text of 6 characters at most on the door), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 74. Outline G.fridge(x, y).
  function Fridge(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 20, hv = 16, s = '', g, m = o.food == null ? 3 : o.food, M = { top: '#f1f5f8', side: '#b7c5d1' };
    if (o.highlight) s += ring(x, y + 74, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 74, M, { sdy: 4, sw: 1.6 });
    if (o.open) {
      g = rect(-17, 4, 34, 64, '#e9f6fb', 2, 1.5) + '<path d="M-17,26 H17 M-17,47 H17" stroke="' + INK + '" stroke-width="1.4"/>';
      if (m > 0) g += rect(-11, 13, 9, 13, '#fff', 1, 1.2) + '<circle cx="6" cy="21" r="5" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"/>';
      if (m > 1) g += '<path d="M-12,47 v-7 h14 l6,7 Z" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.2"/>';
      if (m > 2) g += '<ellipse cx="-5" cy="63" rx="8" ry="5" fill="#b9dfb0" stroke="' + INK + '" stroke-width="1.2"/><circle cx="8" cy="62" r="5" fill="#f0803c" stroke="' + INK + '" stroke-width="1.2"/>';
      s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>'; var a = Q(x, y + 3, -hu, -hv), b = Q(x, y + 3, -hu, -hv - 22);
      s += '<path d="' + poly([a, b, [b[0], b[1] + 64], [a[0], a[1] + 65]]) + '" fill="' + M.top + '" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    } else {
      g = '<path d="M-20,27 H20" stroke="' + INK + '" stroke-width="1.6"/><path d="M13,12 v10 M13,33 v16" stroke="' + INK + '" stroke-width="3.4" stroke-linecap="round"/>';
      if (o.note) g += rect(-18, 36, 28, 18, '#ffe39a', 1, 1.2) + txt(-4, 49.5, o.note, 12.8, { weight: 800, max: 25 });
      s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    }
    return wrapG('ido-fridge', s, o);
  }
  G.fridge = function (x, y) { return { x: x, y: y, a: 40, t: 74, hu: 22, hv: 18 }; };
  // end Fridge

  // begin FoundShelf
  // FoundShelf: a tall shelf with lost things, in front of the wall of an office. In this course: a source with many elements.
  // o: full (0 to 3: the boards that are full, default 3), find (true: the violin is in view), sign (a text of 7 characters at most), highlight, enter, dim.
  // (x, y) is the top edge; its face is along U; floor at y + 88. Outline G.foundShelf(x, y).
  function FoundShelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 34, hv = 8, s = '', r, c, i, q, m = o.full == null ? 3 : o.full, C = ['#e5837b', '#7fb2d8', '#f6c27a', '#b9dfb0', '#c5b1e6'];
    if (o.highlight) s += ring(x, y + 88, hu + 8, hv + 9);
    s += prism(x, y + 8, hu, 2, 80, { top: '#ecd2a6', side: '#c79a5f' }, { sdy: 4, sw: 1.4 });
    for (r = 0; r < 3; r++) { c = Q(x, y + 36 + r * 24, 0, -hv); s += prism(c[0], c[1], hu, hv, 3.6, WOOD, { shadow: false, sw: 1.3 });
      if (r < m) for (i = 0; i < 4; i++) { q = Q(x, y + 36 + r * 24, -25 + i * 16.6, -hv);
        if (o.find && r === 1 && i === 2) { s += '<g transform="translate(' + n(q[0]) + ' ' + n(q[1] - 9) + ') rotate(-62)"><path d="M-9,0 c0,-5 5,-5 7,-3 c2,-2 8,-2 8,3 c0,5 -6,5 -8,3 c-2,2 -7,2 -7,-3 Z" fill="#b5612c" stroke="' + INK + '" stroke-width="1.3"/><path d="M6,0 h9" stroke="' + INK + '" stroke-width="2.4"/></g>'; continue; }
        if ((i + r) % 3 === 0) s += cyl(q[0], q[1] - 11, 5, 11, { top: C[(i + r * 2) % 5], side: C[(i + r * 2) % 5], round: C[(i + r * 2) % 5] }, { sw: 1.2 });
        else if ((i + r) % 3 === 1) s += prism(q[0], q[1] - 12, 6, 4.6, 12, { top: C[(i + r * 2) % 5], side: C[(i + r * 2) % 5] }, { shadow: false, sw: 1.2 });
        else s += '<path d="M' + P([q[0] - 6, q[1] + 1]) + ' q6,-19 12,1 Z" fill="' + C[(i + r * 2) % 5] + '" stroke="' + INK + '" stroke-width="1.2"/>'; } }
    s += '<g transform="' + onLeft(x, y, 2) + '">' + rect(-28, 0, 56, 17, '#fff', 2) + txt(0, 13, o.sign || 'lost', 13, { weight: 800, max: 52 }) + '</g>';
    return wrapG('ido-foundshelf', s, o);
  }
  G.foundShelf = function (x, y) { return { x: x, y: y, a: 42, t: 88, parts: [{ hu: 34, hv: 16, t: 88 }] }; };
  // end FoundShelf

  // begin TrickBox
  // TrickBox: a purple box with stars and a lid. In this course: a class that another program must describe.
  // o: label (a text of 7 characters at most), open (true: the lid is up, and a rabbit looks out), highlight, enter, dim.
  // (x, y) is the top-face centre of the box; floor at y + 30. Outline G.trickBox(x, y).
  function TrickBox(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 18, s = '', M = { top: '#a98bd6', side: '#7d5fb0' }, b, g;
    if (o.highlight) s += ring(x, y + 30, hu + 9, hv + 9);
    if (o.open) { b = Q(x, y, 0, hv + 1); s += prism(b[0], b[1] - 24, hu + 2, 2.5, 26, M, { shadow: false, sw: 1.4 }); }
    s += prism(x, y, hu, hv, 30, M, { sdy: 4, sw: 1.5 });
    if (o.open) {
      s += '<path d="' + poly([Q(x, y, -hu + 4, -hv + 4), Q(x, y, -hu + 4, hv - 4), Q(x, y, hu - 4, hv - 4), Q(x, y, hu - 4, -hv + 4)]) + '" fill="#3a2d52" stroke="' + INK + '" stroke-width="1.1"/>';
      s += '<g stroke="' + INK + '" stroke-width="1.3" fill="#fff"><path d="M' + P([x - 6, y - 10]) + ' q-7,-17 -1,-19 q6,2 4,18 Z M' + P([x + 3, y - 10]) + ' q0,-18 6,-18 q5,4 -2,19 Z"/><path d="M' + P([x - 11, y + 3]) + ' q-1,-16 11,-16 q12,0 11,16 q-11,6 -22,0 Z"/></g><circle cx="' + n(x - 4) + '" cy="' + n(y - 4) + '" r="1.5" fill="' + INK + '"/><circle cx="' + n(x + 4) + '" cy="' + n(y - 4) + '" r="1.5" fill="' + INK + '"/><circle cx="' + n(x) + '" cy="' + n(y) + '" r="1.6" fill="#f08aa0"/>';
    } else s += prism(x, y - 5, hu + 3, hv + 3, 7, { top: '#b79ce6', side: '#8f6bb0' }, { shadow: false, sw: 1.4 });
    g = o.label ? rect(-22, 8, 44, 16, '#fffaf0', 2) + txt(0, 20.4, o.label, 13, { weight: 800, max: 40 }) : [[-15, 14], [0, 20], [14, 13]].map(function (p) { return '<path d="M' + p[0] + ',' + (p[1] - 5) + ' l1.6,3.4 3.6,.4 -2.7,2.5 .8,3.7 -3.3,-1.9 -3.3,1.9 .8,-3.7 -2.7,-2.5 3.6,-.4 Z" fill="#ffd84d" stroke="' + INK + '" stroke-width=".8"/>'; }).join('');
    return wrapG('ido-trickbox', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.trickBox = function (x, y) { return { x: x, y: y, a: 34, t: 30, hu: 30, hv: 21 }; };
  // end TrickBox

  // begin SweepMan
  // SweepMan: a chimney sweep with a tall hat and a round brush. In this course: the processor, who goes from house to house.
  // o: shirt, skin, hair, face, highlight, enter, dim. (x, y) is the centre of the body, floor at y + 40. Outline G.sweepMan(x, y).
  function SweepMan(o) {
    o = o || {}; var x = o.x, y = o.y, s = '<path d="M' + P([x + 15, y + 34]) + ' V' + n(y - 34) + '" stroke="#b5803f" stroke-width="3.4" stroke-linecap="round"/>', i, t;
    for (i = 0; i < 12; i++) { t = i * Math.PI / 6; s += '<path d="M' + P([x + 15, y - 38]) + ' L' + P([x + 15 + Math.cos(t) * 12, y - 38 + Math.sin(t) * 12]) + '" stroke="' + INK + '" stroke-width="2.2" stroke-linecap="round"/>'; }
    s += '<circle cx="' + n(x + 15) + '" cy="' + n(y - 38) + '" r="4" fill="#6c7280" stroke="' + INK + '" stroke-width="1"/>';
    s = D.Person({ x: x, y: y, shirt: o.shirt || 'blue', skin: o.skin || 'mid', hair: o.hair || '#2a211b', face: o.face || 'right', hold: 'none', highlight: o.highlight }) + s;
    s += '<path d="M' + P([x - 8, y - 27]) + ' L' + P([x - 7, y - 44]) + ' q7,-4 14,0 L' + P([x + 8, y - 27]) + ' Z" fill="#3d3947" stroke="' + INK + '" stroke-width="1.4"/><ellipse cx="' + n(x) + '" cy="' + n(y - 26) + '" rx="14" ry="4.4" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3"/>';
    return wrapG('ido-sweepman', s, o);
  }
  G.sweepMan = function (x, y) { return { x: x, y: y, a: 52, t: 23, parts: [{ hu: 10, hv: 10, t: 40 }] }; };
  // end SweepMan

  // begin RoofRow
  // RoofRow: a row of three small houses with a chimney each. In this course: the classes of a project, and the work that is done at each one.
  // o: clean (0 to 3: houses with a green tick, from the left), bad (1 to 3: this house has a red cross), soot (true: black chimneys), smoke (true: smoke goes up), highlight, enter, dim.
  // (x, y) is the top-face centre of the walls; floor at y + 30. Outline G.roofRow(x, y).
  function RoofRow(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 42, hv = 15, s = '', i, c, g = '', ov = 3, C = ['#f3e3c8', '#cfe3f2', '#f6d5c4'];
    if (o.highlight) s += ring(x, y + 30, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, 30, { top: '#f3e3c8', side: '#e0c79d' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 3; i++) g += '<path d="M' + (-hu + i * 28) + ',0 h28 V30 h-28 Z" fill="' + C[i] + '" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + (-hu + 4 + i * 28) + ',30 V13 h8 V30 Z" fill="#8a5a3c" stroke="' + INK + '" stroke-width="1"/><rect x="' + (-hu + 15 + i * 28) + '" y="12" width="9" height="9" fill="#ffd27a" stroke="' + INK + '" stroke-width="1"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    var r0 = Q(x, y, -hu - ov, 0, 19), r1 = Q(x, y, hu + ov, 0, 19), f0 = Q(x, y, -hu - ov, -hv - ov, -2), f1 = Q(x, y, hu + ov, -hv - ov, -2), b1 = Q(x, y, hu + ov, hv + ov, -2), b0 = Q(x, y, -hu - ov, hv + ov, -2);
    s += '<path d="' + poly([r0, r1, b1, b0]) + '" fill="#5d6a86" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([Q(x, y, hu, -hv), Q(x, y, hu, hv), Q(x, y, hu, 0, 17)]) + '" fill="#d3b482" stroke="' + INK + '" stroke-width="1.2"/>';
    for (i = 2; i >= 0; i--) {
      c = Q(x, y, -24 + i * 28, 2, 30);
      s += prism(c[0], c[1], 4.6, 4.6, 16, o.soot ? DARK : { top: '#e0a184', side: '#b5654a' }, { shadow: false, sw: 1.2 });
      if (o.smoke) s += '<path d="M' + P([c[0], c[1] - 4]) + ' q-5,-4 0,-9 t2,-9" fill="none" stroke="#a39aa8" stroke-width="3.2" stroke-linecap="round"/>';
    }
    s += '<path d="' + poly([r0, r1, f1, f0]) + '" fill="#7c8bb0" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
    for (i = 0; i < 3; i++) {
      c = Q(x, y, -28 + i * 28, -hv / 2 - 1, 9);
      if (o.bad === i + 1) s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="8" fill="#e5534b" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([c[0] - 3, c[1] - 3]) + ' l6,6 m0,-6 l-6,6" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/>';
      else if (i < (o.clean || 0)) s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="8" fill="#3f9a5c" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + P([c[0] - 3.6, c[1]]) + ' l2.8,3 l4.6,-6" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
    }
    return wrapG('ido-roofrow', s, o);
  }
  G.roofRow = function (x, y) { return { x: x, y: y, a: 70, t: 30, hu: 45, hv: 18 }; };
  // end RoofRow

  // begin BorderBar
  // BorderBar: a small guard house with a red and white bar. In this course: the border between a Kotlin file and a Java file, or a check that lets a thing go on.
  // o: open (true: the bar is up), sign (a text of 6 characters at most), highlight, enter, dim.
  // (x, y) is the top-face centre of the guard house; floor at y + 44. Outline G.borderBar(x, y).
  function BorderBar(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', b = Q(x, y + 44, 20, -16), e, i, a;
    if (o.highlight) s += ring(x, y + 44, 28, 26);
    s += prism(x, y, 19, 14, 44, { top: '#f6e7a8', side: '#e3c65a' }, { sdy: 4, sw: 1.5 }) + prism(x, y - 5, 22, 17, 6, { top: '#5d6a86', side: '#45506b' }, { shadow: false, sw: 1.4 });
    s += '<g transform="' + onLeft(x, y, 14) + '"><rect x="-13" y="17" width="26" height="14" fill="#bfe0ef" stroke="' + INK + '" stroke-width="1.3"/><path d="M0,17 v14" stroke="' + INK + '" stroke-width="1"/></g>';
    if (o.sign) s += '<g transform="' + onLeft(x, y - 5, 17) + '">' + rect(-21, -13, 42, 16, '#fff', 2) + txt(0, -.6, o.sign, 13, { weight: 800, max: 38 }) + '</g>';
    e = o.open ? [b[0] + 13, b[1] - 66] : [b[0] - 50, b[1] - 39];
    a = [b[0], b[1] - 14];
    s += '<path d="M' + P(a) + ' L' + P(e) + '" stroke="' + INK + '" stroke-width="8" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(e) + '" stroke="#fff" stroke-width="5.4" stroke-linecap="round"/><path d="M' + P(a) + ' L' + P(e) + '" stroke="#e5534b" stroke-width="5.4" stroke-dasharray="9 9"/>';
    s += prism(b[0], b[1] - 18, 4, 4, 18, DARK, { shadow: false, sw: 1.2 });
    return wrapG('ido-borderbar', s, o);
  }
  G.borderBar = function (x, y) { return { x: x, y: y, a: 40, t: 44, hu: 24, hv: 24 }; };
  // end BorderBar

  // begin TeaTins
  // TeaTins: two large tins with tea and a label on each one. In this course: generated files, or the values that go into them.
  // o: labels (two texts of 6 characters at most; an empty text is a tin with no label), bad (1 | 2: this label has a red cross), highlight, enter, dim.
  // (x, y) is the top of the board between the tins; floor at y + 34. Outline G.teaTins(x, y).
  function TeaTins(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', L = o.labels || ['', ''], C = [{ top: '#8fc7a0', side: '#3f7f58', round: '#5fa777' }, { top: '#e7a06a', side: '#a8582c', round: '#cf7a42' }];
    if (o.highlight) s += ring(x, y + 34, 42, 21);
    s += prism(x, y + 28, 35, 14, 6, WOOD, { sdy: 3, sw: 1.4 });
    [-19, 19].forEach(function (u, i) {
      var c = Q(x, y, u, 0);
      s += cyl(c[0], c[1] - 10, 18, 38, C[i], { sw: 1.5 }) + cyl(c[0], c[1] - 14, 13, 4, C[i], { sw: 1.2 });
      if (L[i]) s += '<rect x="' + n(c[0] - 17.4) + '" y="' + n(c[1] + 5) + '" width="34.8" height="17" rx="2" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.2"/>' + txt(c[0], c[1] + 17.8, L[i], 12.8, { weight: 800, max: 32 });
      if (o.bad === i + 1) s += '<circle cx="' + n(c[0] + 14) + '" cy="' + n(c[1] + 25) + '" r="7.4" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + P([c[0] + 11, c[1] + 22]) + ' l6,6 m0,-6 l-6,6" stroke="#fff" stroke-width="2.2" stroke-linecap="round"/>';
    });
    return wrapG('ido-teatins', s, o);
  }
  G.teaTins = function (x, y) { return { x: x, y: y, a: 36, t: 34, hu: 36, hv: 15 }; };
  // end TeaTins

  // begin LabelMachine
  // LabelMachine: a small machine with a roll of paper; a printed label comes out at the front. In this course: a library that writes correct code from a description.
  // o: label (the text on the label, 7 characters at most; none: no label comes out), off (true: no light), highlight, enter, dim.
  // (x, y) is the top-face centre of the machine; floor at y + 34. Outline G.labelMachine(x, y).
  function LabelMachine(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = Q(x, y, -4, 4), q = Q(x, y, 21, 4);
    if (o.highlight) s += ring(x, y + 34, 39, 28);
    s += prism(x, y, 30, 18, 34, { top: '#8fd0d8', side: '#4b9aa5' }, { sdy: 4, sw: 1.5 });
    s += prism(c[0], c[1] - 3, 14, 4, 3, DARK, { shadow: false, sw: 1.1 }) + '<ellipse cx="' + n(c[0]) + '" cy="' + n(c[1] - 13) + '" rx="13" ry="13" fill="#fffaf0" stroke="' + INK + '" stroke-width="1.5"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 13) + '" r="4.4" fill="#d6ab72" stroke="' + INK + '" stroke-width="1.2"/>';
    s += cyl(q[0], q[1] - 4, 5, 4, { top: o.off ? '#8e94a1' : '#5fd08a', side: '#2f8a5c', round: '#3f9a5c' }, { sw: 1.1 });
    s += '<g transform="' + onLeft(x, y, 18) + '"><path d="M-24,8 H24 V13 H-24 Z" fill="#2b2833" stroke="' + INK + '" stroke-width="1"/>' + (o.label ? rect(-23, 11, 46, 18, '#fffaf0', 2) + txt(0, 24.4, o.label, 13, { weight: 800, max: 42 }) : '') + '</g>';
    return wrapG('ido-labelmachine', s, o);
  }
  G.labelMachine = function (x, y) { return { x: x, y: y, a: 34, t: 34, hu: 33, hv: 21 }; };
  // end LabelMachine

  // begin FlatBlock
  // FlatBlock: a block of flats with four floors; a mark at each floor says how the check went. In this course: the classes of one build.
  // o: marks (a list from the ground up: 'ok' | 'bad' | 'warn' | 'wait' | ''), smoke (true: smoke at the top floor), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 92. Outline G.flatBlock(x, y).
  function FlatBlock(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 30, hv = 17, s = '', g = '', M = o.marks || [], i, Y, m, C = { ok: '#3f9a5c', bad: '#e5534b', warn: '#f5b400', wait: '#8e94a1' }, S = { ok: 'M-3.6,0 l2.8,3 l4.6,-6', bad: 'M-3,-3 l6,6 m0,-6 l-6,6', warn: 'M0,-4 v4.6 M0,3.6 v.2', wait: 'M-3.4,0 h.2 M0,0 h.2 M3.4,0 h.2' };
    if (o.highlight) s += ring(x, y + 92, hu + 9, hv + 9);
    s += prism(x, y, hu, hv, 92, { top: '#e9dcc9', side: '#d9b79c' }, { sdy: 4, sw: 1.5 });
    for (i = 0; i < 4; i++) {
      Y = 71 - i * 22; m = M[i];
      g += '<path d="M-30,' + (Y + 20) + ' h60" stroke="' + INK + '" stroke-opacity=".3" stroke-width="1.2"/>';
      [-24, -8].forEach(function (a) { g += '<rect x="' + a + '" y="' + Y + '" width="11" height="13" fill="' + (m === 'bad' ? '#f2a48a' : '#ffe39a') + '" stroke="' + INK + '" stroke-width="1.2"/><path d="M' + (a + 5.5) + ',' + Y + ' v13" stroke="' + INK + '" stroke-width=".9"/>'; });
      if (m) g += '<g transform="translate(18 ' + (Y + 7) + ')"><circle r="8.2" fill="' + C[m] + '" stroke="' + INK + '" stroke-width="1.3"/><path d="' + S[m] + '" fill="none" stroke="#fff" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>';
    }
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    if (o.smoke) s += '<path d="M' + P(Q(x, y, -10, -10, 0)) + ' q-9,-8 0,-16 t2,-16" fill="none" stroke="#8e94a1" stroke-width="5" stroke-linecap="round" opacity=".8"/>';
    return wrapG('ido-flatblock', s, o);
  }
  G.flatBlock = function (x, y) { return { x: x, y: y, a: 32, t: 92, hu: 33, hv: 20 }; };
  // end FlatBlock

  // begin HorseStall
  // HorseStall: a stable with two doors, a horse behind each one, and a name plate over each door. In this course: classes that wait for their files.
  // o: names (two texts of 5 characters at most), horses (0 to 2, default 2), foal (true: the second horse is small), marks (two of 'ok' | 'bad' | 'wait' | ''), highlight, enter, dim.
  // (x, y) is the top-face centre of the stable; floor at y + 56. Outline G.horseStall(x, y).
  function HorseStall(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 39, hv = 15, s = '', g = '', N = o.names || ['', ''], H = o.horses == null ? 2 : o.horses, K = o.marks || [], C = { ok: '#3f9a5c', bad: '#e5534b', wait: '#8e94a1' }, S = { ok: 'M-3.6,0 l2.8,3 l4.6,-6', bad: 'M-3,-3 l6,6 m0,-6 l-6,6', wait: 'M-3.4,0 h.2 M0,0 h.2 M3.4,0 h.2' };
    if (o.highlight) s += ring(x, y + 56, hu + 8, hv + 9);
    s += prism(x, y, hu, hv, 56, { top: '#b94a3e', side: '#c98a5a' }, { sdy: 4, sw: 1.5 }) + prism(x, y - 4, hu + 3, hv + 3, 6, { top: '#d9705f', side: '#a8473b' }, { shadow: false, sw: 1.4 });
    [-19.5, 19.5].forEach(function (a, i) {
      var f = i === 1 && o.foal, k = f ? .74 : 1;
      g += '<path d="M' + (a - 14) + ',56 V22 h28 V56 Z" fill="#4a2f22" stroke="' + INK + '" stroke-width="1.4"/>';
      if (i < H) g += '<g transform="translate(' + a + ' ' + (f ? 39 : 34) + ') scale(' + k + ')"><path d="M-8,-9 l1,-6 l5,4 h4 l5,-4 l1,6 q2,12 -3,19 q-5,5 -10,0 q-5,-7 -3,-19 Z" fill="' + (f ? '#d9a066' : '#a5632f') + '" stroke="' + INK + '" stroke-width="1.4"/><path d="M-2,-11 h4 l1,13 l-3,3 l-3,-3 Z" fill="#fff6e6"/><circle cx="-5" cy="-3" r="1.5" fill="' + INK + '"/><circle cx="5" cy="-3" r="1.5" fill="' + INK + '"/><circle cx="-2.4" cy="9" r="1" fill="' + INK + '"/><circle cx="2.4" cy="9" r="1" fill="' + INK + '"/></g>';
      g += '<path d="M' + (a - 14) + ',56 V46 h28 V56 Z" fill="#8a5a34" stroke="' + INK + '" stroke-width="1.3"/><path d="M' + (a - 14) + ',46 l28,10" stroke="' + INK + '" stroke-width="1.1"/>';
      if (N[i]) g += rect(a - 18, 4, 36, 16, '#fffaf0', 2) + txt(a, 16.2, N[i], 12.8, { weight: 800, max: 33 });
      if (K[i]) g += '<g transform="translate(' + (a + 13) + ' 26)"><circle r="7" fill="' + C[K[i]] + '" stroke="' + INK + '" stroke-width="1.2"/><path d="' + S[K[i]] + '" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></g>';
    });
    return wrapG('ido-horsestall', s + '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>', o);
  }
  G.horseStall = function (x, y) { return { x: x, y: y, a: 34, t: 56, hu: 42, hv: 18 }; };
  // end HorseStall

  // begin CanalBoats
  // CanalBoats: a piece of a canal with house boats. In this course: the source files of a project; a boat with light is one that the program reads again.
  // o: boats (0 to 4), lit (a list of the boats with light, from 1), fresh (true: the last boat is new and yellow), highlight, enter, dim.
  // (x, y) is the centre of the water; the floor is y + 6. Outline G.canalBoats(x, y).
  function CanalBoats(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', N = o.boats == null ? 3 : o.boats, L = o.lit || [], C = [['#e07060', '#b94a3e'], ['#79b0e0', '#4f8fd0'], ['#8fc7a0', '#5fa777'], ['#b79ce6', '#8f6bb0']], A = [[-20, 9], [17, 9], [-17, -10], [20, -10]];
    if (o.highlight) s += ring(x, y + 6, 48, 28);
    s += prism(x, y, 42, 22, 6, { top: '#a9d8e8', side: '#6fa9bf' }, { sdy: 3, sw: 1.5 });
    [[-30, -2], [4, 0], [30, 16], [2, -18]].forEach(function (p) { var q = Q(x, y, p[0], p[1]); s += '<path d="M' + P(q) + ' q4,-3 8,0 t8,0" fill="none" stroke="#fff" stroke-width="1.8" stroke-linecap="round"/>'; });
    for (var i = 0; i < N; i++) {
      var q = Q(x, y, A[i][0], A[i][1]), f = o.fresh && i === N - 1, c = f ? ['#ffe07a', '#e3b93a'] : C[i], on = L.indexOf(i + 1) >= 0;
      s += prism(q[0], q[1] - 6, 14.5, 6.6, 7, { top: '#e7ddd0', side: '#8a5a34' }, { shadow: false, sw: 1.3 }) + prism(q[0] - 2, q[1] - 19, 10.5, 5.4, 12, { top: c[0], side: c[1] }, { shadow: false, sw: 1.3 });
      s += '<g transform="' + onLeft(q[0] - 2, q[1] - 19, 5.4) + '"><rect x="-8" y="3" width="6" height="6" fill="' + (on ? '#fff27a' : '#4d4758') + '" stroke="' + INK + '" stroke-width="1"/><rect x="2" y="3" width="6" height="6" fill="' + (on ? '#fff27a' : '#4d4758') + '" stroke="' + INK + '" stroke-width="1"/></g>';
      if (on) s += '<path d="M' + P([q[0] - 2, q[1] - 24]) + ' v-9" stroke="' + INK + '" stroke-width="1.6"/><circle cx="' + n(q[0] - 2) + '" cy="' + n(q[1] - 35) + '" r="4" fill="#ffd84d" stroke="' + INK + '" stroke-width="1.2"/>';
    }
    return wrapG('ido-canalboats', s, o);
  }
  G.canalBoats = function (x, y) { return { x: x, y: y, a: 34, t: 6, hu: 44, hv: 24 }; };
  // end CanalBoats

  // begin TestUmbrella
  // TestUmbrella: an open umbrella on a test stand. In this course: the generated code under test, or the golden copy.
  // o: gold (true: the golden copy), hole (true: a hole in the cloth), rain (true: water falls on it), color, label (on the stand, 6 characters at most), highlight, enter, dim.
  // (x, y) is the centre of the open cloth; floor at y + 62. Outline G.testUmbrella(x, y).
  function TestUmbrella(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c = o.gold ? '#ffd84d' : (o.color || '#4f8fd0'), d = o.gold ? '#e3a92a' : '#3b6ea5', i;
    if (o.highlight) s += ring(x, y + 62, 28, 22);
    s += prism(x, y + 46, 21, 14, 16, WOOD, { sdy: 4, sw: 1.4 });
    if (o.label) s += '<g transform="' + onLeft(x, y + 46, 14) + '">' + rect(-19, 0, 38, 15, '#fff', 1.6) + txt(0, 12, o.label, 12.8, { weight: 800, max: 35 }) + '</g>';
    s += '<path d="M' + P([x, y - 22]) + ' V' + n(y + 46) + '" stroke="' + INK + '" stroke-width="4"/><path d="M' + P([x, y - 20]) + ' V' + n(y + 44) + '" stroke="#b5803f" stroke-width="1.8"/>';
    s += '<path d="M' + P([x - 38, y + 8]) + ' Q' + P([x - 32, y - 20]) + ' ' + P([x, y - 24]) + ' Q' + P([x + 32, y - 20]) + ' ' + P([x + 38, y + 8]) + ' q-9,-7 -19,0 q-9,-7 -19,1 q-10,-8 -19,-1 q-10,-7 -19,0 Z" fill="' + c + '" stroke="' + INK + '" stroke-width="1.6" stroke-linejoin="round"/>';
    s += '<path d="M' + P([x, y - 24]) + ' Q' + P([x - 18, y - 14]) + ' ' + P([x - 19, y + 8]) + ' M' + P([x, y - 24]) + ' Q' + P([x + 18, y - 14]) + ' ' + P([x + 19, y + 8]) + ' M' + P([x, y - 24]) + ' V' + n(y + 8) + '" fill="none" stroke="' + d + '" stroke-width="1.4"/><path d="M' + P([x, y - 24]) + ' v-6" stroke="' + INK + '" stroke-width="2.6" stroke-linecap="round"/>';
    if (o.hole) s += '<path d="M' + P([x + 5, y - 10]) + ' l5,-4 l4,3 l5,-1 l-1,6 l3,5 l-7,1 l-5,2 l-2,-6 Z" fill="#2b2833" stroke="' + INK + '" stroke-width="1.3" stroke-linejoin="round"/>';
    if (o.rain) for (i = 0; i < 7; i++) s += '<path d="M' + P([x - 34 + i * 11.4, y - 46 + (i % 3) * 7]) + ' l-3,9" stroke="#4f9fd6" stroke-width="2.4" stroke-linecap="round"/>';
    if (o.rain && o.hole) s += '<path d="M' + P([x + 11, y + 16]) + ' l-1,7 M' + P([x + 14, y + 28]) + ' l-1,7" stroke="#4f9fd6" stroke-width="2.4" stroke-linecap="round"/>';
    return wrapG('ido-testumbrella', s, o);
  }
  G.testUmbrella = function (x, y) { return { x: x, y: y, a: 48, t: 62, hu: 22, hv: 15 }; };
  // end TestUmbrella

  // begin NewHouse
  // NewHouse: a house that people build: walls, then a roof; a new window, or a small room next to it. In this course: your class, and what a tool can change in it.
  // o: roof (true), window (true: a large new window in the wall), shed (true: a small wooden room at its side), smoke (true: the chimney works), highlight, enter, dim.
  // (x, y) is the top-face centre of the walls; floor at y + 34. Outline G.newHouse(x, y).
  function NewHouse(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 27, hv = 20, h = 34, s = '', W = { top: '#e9b79a', side: '#c9785a' }, c, r0, r1, f0, f1, b0, b1, ov = 5, q;
    if (o.highlight) s += ring(x, y + h, hu + 12, hv + 12);
    s += prism(x, y, hu, hv, h, W, { sdy: 4, sw: 1.5 });
    s += '<g transform="' + onLeft(x, y, hv) + '"><path d="M-27,9 h54 M-27,18 h54 M-27,27 h54 M-18,0 v9 M0,0 v9 M18,0 v9 M-9,9 v9 M9,9 v9 M-18,18 v9 M0,18 v9 M18,18 v9" stroke="' + INK + '" stroke-opacity=".22" stroke-width="1.1"/><path d="M1,34 V12 H13 V34 Z" fill="#8a5a3c" stroke="' + INK + '" stroke-width="1.3"/>' + (o.window ? '<rect x="-24" y="7" width="20" height="17" fill="#bfe6f5" stroke="' + INK + '" stroke-width="1.6"/><path d="M-14,7 v17 M-24,15.5 h20" stroke="' + INK + '" stroke-width="1.2"/>' : '') + '</g>';
    if (!o.roof) {
      s += '<path d="' + poly([Q(x, y, -hu + 5, -hv + 5), Q(x, y, -hu + 5, hv - 5), Q(x, y, hu - 5, hv - 5), Q(x, y, hu - 5, -hv + 5)]) + '" fill="#8a4c38" stroke="' + INK + '" stroke-width="1.2"/>';
      [-18, 0, 18].forEach(function (u) { var a = Q(x, y, u, -hv), b = Q(x, y, u, hv), t = Q(x, y, u, 0, 22); s += '<path d="M' + P(a) + ' L' + P(t) + ' L' + P(b) + '" fill="none" stroke="' + INK + '" stroke-width="5" stroke-linejoin="round"/><path d="M' + P(a) + ' L' + P(t) + ' L' + P(b) + '" fill="none" stroke="#e3bb82" stroke-width="2.6" stroke-linejoin="round"/>'; });
    } else {
      r0 = Q(x, y, -hu - ov, 0, 24); r1 = Q(x, y, hu + ov, 0, 24); f0 = Q(x, y, -hu - ov, -hv - ov, -3); f1 = Q(x, y, hu + ov, -hv - ov, -3); b1 = Q(x, y, hu + ov, hv + ov, -3); b0 = Q(x, y, -hu - ov, hv + ov, -3);
      s += '<path d="' + poly([r0, r1, b1, b0]) + '" fill="#4d7a5c" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/><path d="' + poly([Q(x, y, hu, -hv), Q(x, y, hu, hv), Q(x, y, hu, 0, 21)]) + '" fill="#b5654a" stroke="' + INK + '" stroke-width="1.3"/><path d="' + poly([r0, r1, f1, f0]) + '" fill="#6fa57f" stroke="' + INK + '" stroke-width="1.5" stroke-linejoin="round"/>';
      c = Q(x, y, -12, -6, 34); s += prism(c[0], c[1], 5, 5, 16, W, { shadow: false, sw: 1.3 });
      if (o.smoke) s += '<path d="M' + P([c[0], c[1] - 4]) + ' q-6,-5 0,-10 t0,-10 t4,-8" fill="none" stroke="#a39aa8" stroke-width="3.4" stroke-linecap="round"/>';
    }
    if (o.shed) { q = Q(x, y + 14, hu + 11, -hv - 2); s += prism(q[0], q[1], 13, 10, 20, WOOD, { sdy: 3, sw: 1.4 }) + prism(q[0], q[1] - 4, 15, 12, 5, { top: '#79b0e0', side: '#4f8fd0' }, { shadow: false, sw: 1.3 }) + '<g transform="' + onLeft(q[0], q[1], 10) + '"><path d="M-5,20 V6 H5 V20 Z" fill="#8a5a3c" stroke="' + INK + '" stroke-width="1.2"/></g>'; }
    return wrapG('ido-newhouse', s, o);
  }
  G.newHouse = function (x, y) { return { x: x, y: y, a: 60, t: 34, hu: 32, hv: 25 }; };
  // end NewHouse

  var JVM_CATALOG = [
    { name: 'SongStand', geo: 'songStand', what: 'a singer behind a music stand with an open folder: a caller, with the code that it runs' },
    { name: 'MasterBook', geo: 'masterBook', what: 'one large open book on a table: the one body of a function that all the callers use' },
    { name: 'PipeOrgan', geo: 'pipeOrgan', what: 'an organ with its pipes and its player: the helper that does the real work, behind a small door' },
    { name: 'CheeseTable', geo: 'cheeseTable', what: 'a person behind a table with a cheese and a scale: the JVM, which sees only a number' },
    { name: 'CheeseShelf', geo: 'cheeseShelf', what: 'two boards with places for cheeses, loose or each in a box: the place where a value goes, plain or as an object' },
    { name: 'NameBook', geo: 'nameBook', what: 'a small book on a high stand, with one name in it: a final field that keeps one reference' },
    { name: 'RoomKeeper', geo: 'roomKeeper', what: 'a servant with a lantern at a small desk with a book: a delegate, the object that keeps the value of one property' },
    { name: 'ClipForm', geo: 'clipForm', what: 'a large form on a clipboard, with the sheet of one section on top of the main sheet: a builder, and the builder around it' },
    { name: 'WeddingTable', geo: 'weddingTable', what: 'a long table with a white cloth, plates and a cake: the result that the user gets' },
    { name: 'Balloon', geo: 'balloon', what: 'a hot-air balloon with its basket: the code that trusts a check' },
    { name: 'GasBottle', geo: 'gasBottle', what: 'a gas bottle with a gauge and a place for a stamp: a value that can be null, and the contract of its check' },
    { name: 'LogBook', geo: 'logBook', what: 'a thick book with a cover and a ribbon, on a low table: a context value, such as a logbook, that goes from function to function' },
    { name: 'Suitcase', geo: 'suitcase', what: 'a suitcase with a paper note: a class file, and the note is its annotation' },
    { name: 'CaseMachine', geo: 'caseMachine', what: 'a machine like a small gate over a belt, with a lamp and a sign: a plugin that the compiler loads, or a program of the build' },,
    { name: 'OldCastle', geo: 'oldCastle', what: 'a small castle with two towers and a gate: the place of a story, or the object that the code builds' },
    { name: 'HeadCook', geo: 'headCook', what: 'the cook of the object Chef, with room for a name over the tall hat: the object behind an interface' },
    { name: 'Hotel', geo: 'hotel', what: 'the house of the object House, with a sign on its roof: the user who waits for the result' },
    { name: 'WorkTable', geo: 'workTable', what: 'a person behind a table with one thing on it and a label on the front: a function at its work, with the value that it has in its hands' },
    { name: 'NoteCard', geo: 'noteCard', what: 'a large card on a stand, with a title and some lines: the arguments, a recipe, a label or a report that somebody reads' },
    { name: 'DayLeaf', geo: 'dayLeaf', what: 'a calendar on a low stand, with one day on its page: a hidden input, the date that a function reads with no parameter' },
    { name: 'IceCounter', geo: 'iceCounter', what: 'the counter of an ice cream parlour with tubs of ice cream, an awning and a person: the shell of a program, which meets the world' },
    { name: 'RollerCoaster', geo: 'rollerCoaster', what: 'a small roller coaster with a hill, a loop and a car: the thing that a program protects with its checks' },
    { name: 'CardRing', geo: 'cardRing', what: 'a ring with cards on a stand, each card with one rule: a list of function values' },
    { name: 'Telescope', geo: 'telescope', what: 'a large telescope on a round base: a slow call that can fail, such as a web site' },
    { name: 'StoneRow', geo: 'stoneRow', what: 'a long tray with stones from a river, gold or grey: the elements of a list' },
    { name: 'TallClock', geo: 'tallClock', what: 'a tall wooden clock with a pendulum: the object that a chain of calls works on' },
    { name: 'GlassOven', geo: 'glassOven', what: 'an oven for glass with a fire in its mouth and a chimney: one step of a chain that can go wrong' },
    { name: 'GlassVase', geo: 'glassVase', what: 'a glass vase on a small table: the good result at the end of a chain, or the error in its place' },
    { name: 'Fridge', geo: 'fridge', what: 'a tall fridge with two doors: the world outside, or a real service that a test does not use' },
    { name: 'FoundShelf', geo: 'foundShelf', what: 'a tall shelf with lost things, in front of the wall of an office: a source with many elements' },
    { name: 'TrickBox', geo: 'trickBox', what: 'a purple box with stars and a lid: a class that another program must describe' },
    { name: 'SweepMan', geo: 'sweepMan', what: 'a chimney sweep with a tall hat and a round brush: the processor, who goes from house to house' },
    { name: 'RoofRow', geo: 'roofRow', what: 'a row of three small houses with a chimney each: the classes of a project, and the work that is done at each one' },
    { name: 'BorderBar', geo: 'borderBar', what: 'a small guard house with a red and white bar: the border between a Kotlin file and a Java file, or a check that lets a thing go on' },
    { name: 'TeaTins', geo: 'teaTins', what: 'two large tins with tea and a label on each one: generated files, or the values that go into them' },
    { name: 'LabelMachine', geo: 'labelMachine', what: 'a small machine with a roll of paper; a printed label comes out at the front: a library that writes correct code from a description' },
    { name: 'FlatBlock', geo: 'flatBlock', what: 'a block of flats with four floors; a mark at each floor says how the check went: the classes of one build' },
    { name: 'HorseStall', geo: 'horseStall', what: 'a stable with two doors, a horse behind each one, and a name plate over each door: classes that wait for their files' },
    { name: 'CanalBoats', geo: 'canalBoats', what: 'a piece of a canal with house boats: the source files of a project; a boat with light is one that the program reads again' },
    { name: 'TestUmbrella', geo: 'testUmbrella', what: 'an open umbrella on a test stand: the generated code under test, or the golden copy' },
    { name: 'NewHouse', geo: 'newHouse', what: 'a house that people build: walls, then a roof; a new window, or a small room next to it: your class, and what a tool can change in it' }
  ];
  Object.assign(D, {SongStand: SongStand, MasterBook: MasterBook, PipeOrgan: PipeOrgan, CheeseTable: CheeseTable, CheeseShelf: CheeseShelf, NameBook: NameBook, RoomKeeper: RoomKeeper, ClipForm: ClipForm, WeddingTable: WeddingTable, Balloon: Balloon, GasBottle: GasBottle, LogBook: LogBook, Suitcase: Suitcase, CaseMachine: CaseMachine, OldCastle: OldCastle, HeadCook: HeadCook, Hotel: Hotel, WorkTable: WorkTable, NoteCard: NoteCard, DayLeaf: DayLeaf, IceCounter: IceCounter, RollerCoaster: RollerCoaster, CardRing: CardRing, Telescope: Telescope, StoneRow: StoneRow, TallClock: TallClock, GlassOven: GlassOven, GlassVase: GlassVase, Fridge: Fridge, FoundShelf: FoundShelf, TrickBox: TrickBox, SweepMan: SweepMan, RoofRow: RoofRow, BorderBar: BorderBar, TeaTins: TeaTins, LabelMachine: LabelMachine, FlatBlock: FlatBlock, HorseStall: HorseStall, CanalBoats: CanalBoats, TestUmbrella: TestUmbrella, NewHouse: NewHouse });
  JVM_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
