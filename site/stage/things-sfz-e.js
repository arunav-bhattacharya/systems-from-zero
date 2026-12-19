/* ---- Systems from Zero · things for the lesson stage (writer e: found-04 to found-06) ----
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

  /* ---- short ways to draw: each thing below is drawn from the middle of its floor (x, F) ----
     made(cls, geo, H, hu, hv, a, up, draw): the function of a thing, and its outline in G. H: the height of (x, y) over the floor.
     up: how far the drawing goes over (x, y), so that a name above the thing does not touch it. */
  function made(cls, geo, H, hu, hv, a, up, draw) {
    var b = Math.max(a, 2 * up - 2);
    G[geo] = function (x, y) { return { x: x, y: y, a: b, t: H - (b - a) / 2, parts: [{ hu: hu, hv: hv, t: H }] }; };
    return function (o) { o = o || {}; var F = o.y + H; return wrapG('ido-' + cls, (o.highlight ? ring(o.x, F, hu + 8, hv + 8) : '') + draw(o, o.x, F), o); };
  }
  // a box on the floor (or z px over it), its middle at (u, v); `g` is drawn on its front face (a along U, z down from the top edge)
  function bx(x, F, u, v, z, hu, hv, h, mat, g, sw) { var c = Q(x, F, u, v, z + h); return prism(c[0], c[1], hu, hv, h, mat, { shadow: z === 0, sdy: 3, sw: sw || 1.4 }) + (g ? '<g transform="' + onLeft(c[0], c[1], hv) + '">' + g + '</g>' : ''); }
  function rect(a, b, w, h, fill, r, sw) { return '<rect x="' + n(a) + '" y="' + n(b) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 0) + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (sw || 1.2) + '"' + NS + '/>'; }
  function line(d, w, c, op) { return '<path d="' + d + '" fill="none" stroke="' + (c || INK) + '" stroke-width="' + (w || 1.4) + '"' + (op ? ' stroke-opacity="' + op + '"' : '') + ' stroke-linecap="round" stroke-linejoin="round"/>'; }
  function shape(d, fill, w) { return '<path d="' + d + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (w || 1.3) + '" stroke-linejoin="round"/>'; }
  function dot(c, r, fill, w) { return '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="' + r + '" fill="' + fill + '" stroke="' + INK + '" stroke-width="' + (w || 1.2) + '"/>'; }
  function sized(c, k, s) { return '<g transform="translate(' + P(c) + ') scale(' + k + ') translate(' + P([-c[0], -c[1]]) + ')">' + s + '</g>'; }
  // a person whose feet are at (u, v); w: the options of Person
  function who(x, F, u, v, w, k) { var c = Q(x, F, u, v); return sized(c, k || .9, D.Person(Object.assign({ x: c[0], y: c[1] - 40, hold: 'none' }, w))); }
  function look(o, d) { var r = Object.assign({}, d); ['shirt', 'skin', 'hair', 'bun', 'glasses', 'face', 'sad'].forEach(function (k) { if (o[k] != null) r[k] = o[k]; }); return r; }
  var WALL = { top: '#f6ead6', side: '#dcc7a4' }, STONE = { top: '#dcd9d3', side: '#b3aea5' }, GREY = { top: '#e6e9ef', side: '#b9c0ca' }, GREENM = { top: '#8fc07a', side: '#5d9150' }, REDM = { top: '#f0796d', side: '#b84a40' }, BROWN = { top: '#b07a45', side: '#8a5a34' }, GOLD = { top: '#ffd45e', side: '#d39a2b' }, STEEL = { top: '#b9c8da', side: '#7f93ab' }, BLUEM = { top: '#a9c9ea', side: '#5d8fc7' };
  var CHROME = { top: '#e6e9ef', side: '#a9b2bf' }, WHITE = { top: '#fbfbfa', side: '#dcdcd8' };
  function puff(c, k, fill, op) { return '<path d="M' + P([c[0] - 7 * k, c[1]]) + ' a' + 5 * k + ',' + 4.6 * k + ' 0 0 1 ' + 4 * k + ',-' + 6 * k + ' a' + 5.6 * k + ',' + 5.4 * k + ' 0 0 1 ' + 9 * k + ',-' + 1 * k + ' a' + 4.6 * k + ',' + 4.4 * k + ' 0 0 1 ' + 2 * k + ',' + 8.6 * k + ' Z" fill="' + fill + '" fill-opacity="' + (op || .9) + '" stroke="' + INK + '" stroke-width="1" stroke-opacity=".55"/>'; }
  function flame(c, k) { return shape('M' + P([c[0], c[1]]) + ' q' + (-7 * k) + ',' + (-6 * k) + ' ' + (-2 * k) + ',' + (-15 * k) + ' q' + (1 * k) + ',' + (6 * k) + ' ' + (5 * k) + ',' + (5 * k) + ' q' + (1 * k) + ',' + (-6 * k) + ' ' + (4 * k) + ',' + (-9 * k) + ' q' + (5 * k) + ',' + (11 * k) + ' ' + (-7 * k) + ',' + (19 * k) + ' Z', '#f39a3c', 1.1) + shape('M' + P([c[0], c[1] - 1]) + ' q' + (-3 * k) + ',' + (-4 * k) + ' 0,' + (-8 * k) + ' q' + (3 * k) + ',' + (4 * k) + ' 0,' + (8 * k) + ' Z', '#ffd45e', .8); }

  // begin HallTable
  // HallTable: a small table with a pile of letters, in front of a door in a short wall. In this course: the table by
  // the door of the mail room, where the letters of a big sender wait one time and each follower takes a copy on the
  // way out (the merge at read time of a hybrid fan-out).
  // o: letters (0 to 3, default 2), open (true: the door is open), highlight, enter, dim. Its front is along U; floor at
  // y + 24. Outline G.hallTable(x, y).
  var HallTable = made('halltable', 'hallTable', 24, 28, 22, 40, 44, function (o, x, F) {
    var k = o.letters == null ? 2 : Math.max(0, Math.min(3, o.letters)), s = '', i;
    var door = rect(-20, 5, 40, 47, '#f6ead6', 1) + rect(-9, 12, 18, 40, o.open ? '#3d3947' : '#5d8fc7', 1.2) +
      (o.open ? rect(5, 12, 4, 40, '#a9c9ea', 1) : line('M5,33 v3', 2.2));
    s += bx(x, F, 0, 20, 0, 22, 2.5, 52, WALL, door);                                   // the short wall with its door, behind
    [[-21, 11], [-21, -11], [21, 11], [21, -11]].forEach(function (q) { s += bx(x, F, q[0], q[1] - 4, 0, 2.2, 2.2, 20, WOOD, '', 1.1); });
    s += bx(x, F, 0, -4, 20, 26, 15, 4, WOOD);                                         // the table top
    for (i = 0; i < k; i++) {                                                          // the letters, one on the other
      var c = Q(x, F, -1 + i * 1.5, -4 + (i % 2 ? 1.5 : -1), 24 + i * 2.6);
      s += prism(c[0], c[1], 13, 9, 2.4, { top: '#fffdf7', side: '#e7ddd0' }, { shadow: false, sw: 1 });
      s += '<path d="M' + P(Q(c[0], c[1], -13, -9)) + ' L' + P(Q(c[0], c[1], 0, -1)) + ' L' + P(Q(c[0], c[1], 13, -9)) + '" fill="none" stroke="' + INK + '" stroke-width=".9" stroke-opacity=".6"/>';
    }
    return s;
  });
  // end HallTable

  // begin SmokeAlarm
  // SmokeAlarm: a round smoke alarm on a white wall panel that stands on a foot, with a word under it. In this course: an
  // alert that pages a person (the first picture of an alert: a naive alarm rings for toast, a better one rings when
  // the smoke spends the budget fast).
  // o: ringing (true: red sound arcs and a red lamp), battery (false: the battery is out and lies on the foot, the lamp is
  //    dark), smoke (true: grey smoke at the top of the panel), word (8 characters at most, under the alarm, such as
  //    "10 min" or "burn"), highlight, enter, dim. Its face is along U; floor at y + 60. Outline G.smokeAlarm(x, y).
  var SmokeAlarm = made('smokealarm', 'smokeAlarm', 60, 28, 6, 40, 30, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 18, 7, 4, 'slab'), off = o.battery === false;
    var g = rect(-23, 3, 46, 48, '#fdfaf5', 1.2) +
      '<circle cx="0" cy="19" r="12.5" fill="#fbfbfa" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>' +
      '<circle cx="0" cy="19" r="8" fill="none" stroke="' + INK + '" stroke-width=".8" stroke-opacity=".45"' + NS + '/>' +
      line('M-4.5,16.5 h9 M-4.5,19 h9 M-4.5,21.5 h9', .9, INK, .45) +
      '<circle cx="7.5" cy="11.5" r="2.1" fill="' + (off ? '#6f6873' : o.ringing ? '#e5534b' : '#7fc278') + '" stroke="' + INK + '" stroke-width=".8"/>' +
      (o.word ? txt(0, 45, o.word, 12.6, { max: 42, weight: 800 }) : '');
    s += bx(x, F, 0, 0, 4, 24, 3, 54, WHITE, g);
    if (o.ringing) {                                                                   // sound arcs on both sides of the alarm
      var c = Q(x, F, 0, 3, 39);
      [9, 15].forEach(function (r) {
        s += line('M' + P([c[0] - 22 - r * .3, c[1] - r * .8]) + ' q-' + r * .5 + ',' + r * .8 + ' 0,' + r * 1.6, 2, '#e5534b');
        s += line('M' + P([c[0] + 22 + r * .3, c[1] - r * .8 + 10]) + ' q' + r * .5 + ',' + r * .8 + ' 0,' + r * 1.6, 2, '#e5534b');
      });
    }
    if (off) {                                                                         // the battery lies on the foot
      var b = Q(x, F, 9, -9, 4);
      s += prism(b[0], b[1], 6, 3, 4, { top: '#ffd45e', side: '#d39a2b' }, { shadow: false, sw: 1 }) + line('M' + P([b[0] + 7, b[1] - 1]) + ' h3', 1.6);
    }
    if (o.smoke) { var t = Q(x, F, 0, 3, 64); s += puff([t[0] - 9, t[1]], .9, '#cfcac3') + puff([t[0] + 6, t[1] - 5], 1.1, '#b9b3aa'); }
    return s;
  });
  // end SmokeAlarm

  // begin Toaster
  // Toaster: a toaster on a small kitchen counter. In this course: the small, harmless cause of a false alarm (a blip), or,
  // with fire, the real trouble that an alarm must not miss (an outage).
  // o: toast (default true: two slices stand up in the slots), smoke (true: a small grey puff), fire (true: flames from
  //    the slots, the slices are dark), highlight, enter, dim. Its front is along U; floor at y + 44. Outline G.toaster(x, y).
  var Toaster = made('toaster', 'toaster', 44, 22, 14, 34, 34, function (o, x, F) {
    var s = bx(x, F, 0, 0, 0, 22, 14, 26, WOOD, rect(-19, 4, 17, 18, '#fff3d6', 1.5) + rect(2, 4, 17, 18, '#fff3d6', 1.5) + line('M-6,13 h1.6 M15,13 h1.6', 1.8));
    s += bx(x, F, 0, 0, 26, 24, 16, 3, { top: '#f6ead6', side: '#dcc7a4' });           // the counter top
    var tw = bx(x, F, 0, 0, 29, 13, 8, 15, CHROME, rect(-10, 4, 4, 2.6, '#3d3947', 1, .8) + line('M8,6 v6', 2.4, '#3d3947'));
    var burnt = !!o.fire, br = burnt ? { top: '#4a3a2c', side: '#2f251c' } : { top: '#e8b36a', side: '#c9853f' };
    var sl = '';
    if (o.toast !== false) [-4, 4].forEach(function (v) { var c = Q(x, F, 0, v, 50); sl += prism(c[0], c[1], 9, 1.4, 8, br, { shadow: false, sw: 1 }); });
    s += sl + tw;
    if (o.fire) { var f = Q(x, F, 0, 0, 52); s += flame([f[0] - 6, f[1]], 1.1) + flame([f[0] + 6, f[1] - 3], .9); }
    if (o.smoke) { var p = Q(x, F, 0, 2, 62); s += puff([p[0] - 2, p[1]], .9, '#cfcac3'); }
    return s;
  });
  // end Toaster

  var SFZ_E_CATALOG = [
    { name: 'HallTable', geo: 'hallTable', what: 'a small table with a pile of letters, in front of a door in a short wall: the table by the door of a mail room, where the letters of a big sender wait one time (letters: 0 to 3, open: the door)' },
    { name: 'SmokeAlarm', geo: 'smokeAlarm', what: 'a round smoke alarm on a white wall panel: an alert that pages a person (ringing, battery: false, smoke, word: 8 characters at most)' },
    { name: 'Toaster', geo: 'toaster', what: 'a toaster on a small kitchen counter: the harmless cause of a false alarm, or with fire the real trouble (toast, smoke, fire)' }
  ];
  Object.assign(D, { HallTable: HallTable, SmokeAlarm: SmokeAlarm, Toaster: Toaster });
  SFZ_E_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
