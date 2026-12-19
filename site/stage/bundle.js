/* @ds-bundle: {"format":4,"namespace":"IsoDiagram","components":[{"name":"Stage"},{"name":"Slab"},{"name":"Device"},{"name":"Block"},{"name":"Cylinder"},{"name":"Server"},{"name":"Link"},{"name":"Connect"},{"name":"Packet"},{"name":"Pill"}]} */
/* Copied for JVM Workbench from ai-engineer-from-zero/redo/site/bundle.js (the core of the lesson stage). Each change
   has a comment that starts "Changed for JVM Workbench:". The colours of this file are fixed; site/stage/stage.css
   maps them to the tokens of Origin. */
(function () {
  'use strict';
  var UX = 0.894, UY = 0.447; // unit vector along a 2:1 isometric edge
  var INK = '#211e1b', SLAB_EDGE = '#3b3631', SHADOW = '#6b5236';
  var MATS = {
    slab: ['#f7f0e7', '#f0e7dc', '#ece2d5', '#e3d7c8'],
    blue: ['#dfebf9', '#cde0f5', '#bcd3ef', '#a9c5e8'],
    green: ['#e2f2d7', '#d1e9c2', '#c3e1b2', '#b3d79f'],
    orange: ['#fee6cc', '#fcd4ad', '#f9c697', '#f3b47f'],
    yellow: ['#fff3d6', '#fee7b8', '#fcdb9c', '#f6cd82'],
    purple: ['#f2eaf9', '#e6dbf4', '#d9cbef', '#cbbae6'],
    store: ['#f6f1fa', '#ece4f4', '#e2d8ee', '#d6c9e6']
  };
  var PKT = {
    req: { fill: '#f3b47f', stroke: INK, w: 1.5 },
    back: { fill: '#9fd28f', stroke: INK, w: 1.5 },
    heavy: { fill: '#e8834d', stroke: INK, w: 1.7, shape: 'rect' },
    slow: { fill: '#efb041', stroke: INK, w: 1.5 },
    mine: { fill: '#b79ce6', stroke: INK, w: 1.7 },
    msg: { fill: '#efb041', stroke: INK, w: 1.5, shape: 'rect' },
    poison: { fill: '#e5534b', stroke: '#5e1b16', w: 1.6, shape: 'rect' },
    write: { fill: '#5d5466', stroke: INK, w: 1.5, shape: 'rect' },
    ping: { fill: '#f4fbef', stroke: '#2f8a43', w: 2.1 },
    kill: { fill: '#fde3df', stroke: '#c0392b', w: 2.1 },
    empty: { fill: '#fbf6ef', stroke: INK, w: 1.5 }
  };
  var TONES = {
    plain: { fill: '#fffdf9', text: INK },
    violet: { fill: '#e7ddf5', text: INK },
    danger: { fill: '#f8d5cf', text: '#8f2a22' },
    sand: { fill: '#f6e6c9', text: INK },
    mint: { fill: '#dff0de', text: INK },
    ink: { fill: '#211e1b', text: '#fbf6ef' }
  };
  var ICONS = {
    file: 'M6 22a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h8l6 6v12a2 2 0 0 1-2 2z M14 2v6h6',
    user: 'M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2 M16 7a4 4 0 1 1-8 0a4 4 0 1 1 8 0',
    database: 'M3 5a9 3 0 1 0 18 0a9 3 0 1 0-18 0 M3 5v14a9 3 0 0 0 18 0V5 M3 12a9 3 0 0 0 18 0',
    globe: 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M2 12h20 M12 2a15 15 0 0 1 0 20 M12 2a15 15 0 0 0 0 20',
    lock: 'M5 11h14v10H5z M8 11V7a4 4 0 0 1 8 0v4',
    server: 'M3 3h18v7H3z M3 14h18v7H3z M7 6.5h.01 M7 17.5h.01',
    mail: 'M3 5h18v14H3z M3 6l9 7 9-7',
    check: 'M20 6 9 17l-5-5',
    x: 'M18 6 6 18 M6 6l12 12',
    eye: 'M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z M15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0',
    shield: 'M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z',
    zap: 'M13 2 3 14h9l-1 8 10-12h-9l1-8z',
    clock: 'M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M12 6v6l4 2'
  };
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (x, y) { return n(x) + ',' + n(y); };
  var uid = 0;

  function icon(name, x, y, size, color, width) {
    var d = ICONS[name] || ICONS.file; var s = (size || 24) / 24;
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + n(s) + ')" fill="none" stroke="' + (color || INK) + '" stroke-width="' + n((width || 1.9) / s) + '" stroke-linecap="round" stroke-linejoin="round"><path d="' + d + '"/></g>';
  }

  // Rounded isometric box. (x, y) = centre of the top face; a = half width; t = height.
  function geo(x, y, a, t, r2) {
    var b = a / 2, r1 = 10, r3 = 12, r4 = 6, v = Math.min(r2, t / 2);
    var T = [x, y - b], R = [x + a, y], B = [x, y + b], L = [x - a, y];
    var sil = 'M' + P(T[0] - UX * r1, T[1] + UY * r1) + ' Q' + P(T[0], T[1]) + ' ' + P(T[0] + UX * r1, T[1] + UY * r1) +
      ' L' + P(R[0] - UX * r2, R[1] - UY * r2) + ' Q' + P(R[0], R[1]) + ' ' + P(R[0], R[1] + v) +
      ' L' + P(R[0], R[1] + t - v) + ' Q' + P(R[0], R[1] + t) + ' ' + P(R[0] - UX * r2, R[1] + t + UY * r2) +
      ' L' + P(B[0] + UX * r3, B[1] + t - UY * r3) + ' Q' + P(B[0], B[1] + t) + ' ' + P(B[0] - UX * r3, B[1] + t - UY * r3) +
      ' L' + P(L[0] + UX * r2, L[1] + t + UY * r2) + ' Q' + P(L[0], L[1] + t) + ' ' + P(L[0], L[1] + t - v) +
      ' L' + P(L[0], L[1] + v) + ' Q' + P(L[0], L[1]) + ' ' + P(L[0] + UX * r2, L[1] - UY * r2) + ' Z';
    var top = function (yy, bb) {
      var T2 = [x, yy - bb], B2 = [x, yy + bb];
      return 'M' + P(T2[0] - UX * r1, T2[1] + UY * r1) + ' Q' + P(T2[0], T2[1]) + ' ' + P(T2[0] + UX * r1, T2[1] + UY * r1) +
        ' L' + P(x + a - UX * r2, yy - UY * r2) + ' Q' + P(x + a, yy) + ' ' + P(x + a - UX * r2, yy + UY * r2) +
        ' L' + P(B2[0] + UX * r4, B2[1] - UY * r4) + ' Q' + P(B2[0], B2[1]) + ' ' + P(B2[0] - UX * r4, B2[1] - UY * r4) +
        ' L' + P(x - a + UX * r2, yy + UY * r2) + ' Q' + P(x - a, yy) + ' ' + P(x - a + UX * r2, yy - UY * r2) + ' Z';
    };
    var shade = 'M' + P(B[0], B[1] + 6) + ' Q' + P(B[0], B[1]) + ' ' + P(B[0] + UX * 6, B[1] - UY * 6) +
      ' L' + P(R[0] - UX * r2, R[1] + UY * r2) + ' Q' + P(R[0], R[1]) + ' ' + P(R[0], R[1] + v) +
      ' L' + P(R[0], R[1] + t - v) + ' Q' + P(R[0], R[1] + t) + ' ' + P(R[0] - UX * r2, R[1] + t + UY * r2) +
      ' L' + P(B[0] + UX * r3, B[1] + t - UY * r3) + ' Q' + P(B[0], B[1] + t) + ' ' + P(B[0], B[1] + t - 8) + ' Z';
    var edge = 'M' + P(L[0], L[1]) + ' L' + P(B[0] - UX * 8, B[1] - UY * 8) + ' Q' + P(B[0], B[1]) + ' ' + P(B[0] + UX * 8, B[1] - UY * 8) + ' L' + P(R[0], R[1]);
    return { sil: sil, top: top(y, b), glow: top(y - 3, b * 0.75), shade: shade, edge: edge };
  }

  function box(o, kind) {
    var a = o.a || (kind === 'slab' ? 84 : 56), t = o.t == null ? (kind === 'slab' ? 16 : 46) : o.t;
    var mat = o.mat || (kind === 'slab' ? 'slab' : 'blue');
    var g = geo(o.x, o.y, a, t, kind === 'slab' ? 7.5 : 9);
    var sh = kind === 'slab' ? { dy: 5.4, op: 0.2 } : { dy: 9, op: 0.26 };
    var s = '';
    if (o.highlight) {
      var h = geo(o.x, o.y + t, a + 14, 0, 7.5);
      s += '<path d="' + h.top + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    }
    if (o.shadow !== false) s += '<path d="' + g.sil + '" transform="translate(0 ' + sh.dy + ')" fill="' + SHADOW + '" opacity="' + sh.op + '" filter="url(#ido-blur-lg)"/>';
    s += '<path d="' + g.sil + '" fill="url(#ido-' + mat + '-side)"/>' +
      '<path d="' + g.shade + '" fill="#3a2a14" opacity=".05"/>' +
      '<path d="' + g.top + '" fill="url(#ido-' + mat + '-top)"/>' +
      '<path d="' + g.glow + '" fill="#fff" opacity=".22" filter="url(#ido-blur-sm)"/>' +
      '<path d="' + g.edge + '" transform="translate(0 1.4)" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width="1.6" stroke-linecap="round"/>' +
      '<path d="' + g.edge + '" transform="translate(0 3.4)" fill="none" stroke="#5a4123" stroke-opacity=".07" stroke-width="2.4" stroke-linecap="round"/>' +
      '<path d="' + g.sil + '" fill="none" stroke="' + (kind === 'slab' ? SLAB_EDGE : INK) + '" stroke-width="' + (kind === 'slab' ? 1.5 : 1.9) + '" stroke-linejoin="round"/>';
    return s;
  }

  function Slab(o) { return '<g class="ido-ent ido-slab">' + box(o || {}, 'slab') + '</g>'; }

  function Block(o) {
    o = o || {}; var a = o.a || 56, t = o.t == null ? 46 : o.t;
    var s = box(o, 'block');
    var lines = o.label ? String(o.label).split('\n') : [];
    var iy = o.y - 13 - (lines.length ? 0 : -6);
    if (o.icon !== false) s += icon(o.icon || 'file', o.x - 12, iy, 24, '#1d1b19', 1.9);
    // the label stays inside the block: a long one first gets smaller (to 80%), then squeezes to fit
    var M = window.IsoDiagram && window.IsoDiagram.measure, maxW = 2 * a - 16, fs = 13, wide = 0;
    lines.forEach(function (ln) { wide = Math.max(wide, (M ? M(ln) : ln.length * 6.3) * 13.6 / 10.5 / 13); });
    if (wide * fs > maxW) fs = Math.max(13 * .8, maxW / wide);
    lines.forEach(function (ln, i) {
      var w = (M ? M(ln) : ln.length * 6.3) * 13.6 / 10.5 / 13 * fs, fit = w > maxW + .05 ? '" textLength="' + n(maxW) + '" lengthAdjust="spacingAndGlyphs' : '';
      s += '<text x="' + n(o.x) + '" y="' + n(o.y + 26.1 + i * 15.5 - .35 * (13 - fs)) + '" class="ido-t-obj" text-anchor="middle" font-size="' + n(fs) + '" font-weight="800" fill="' + INK + fit + '">' + esc(ln) + '</text>';
    });
    return '<g class="ido-ent ido-block">' + s + '</g>';
  }

  function Cylinder(o) {
    o = o || {}; var x = o.x, y = o.y, rx = o.rx || 39.6, ry = o.ry || rx / 2, h = o.h || 42, mat = o.mat || 'purple';
    var body = 'M' + P(x - rx, y) + ' V' + n(y + h) + ' A' + n(rx) + ',' + n(ry) + ' 0 0 0 ' + P(x + rx, y + h) + ' V' + n(y);
    var s = '<ellipse cx="' + n(x) + '" cy="' + n(y + h + 5) + '" rx="' + n(rx + 3) + '" ry="' + n(ry + 1) + '" fill="' + SHADOW + '" opacity=".22" filter="url(#ido-blur-md)"/>' +
      '<path d="' + body + ' Z" fill="url(#ido-' + mat + '-side)"/><path d="' + body + ' Z" fill="url(#ido-cyl-sheen)"/>' +
      '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx) + '" ry="' + n(ry) + '" fill="url(#ido-' + mat + '-top)"/>' +
      '<path d="M' + P(x - rx + 3, y + 2.5) + ' A' + n(rx - 3) + ',' + n(ry - 2) + ' 0 0 0 ' + P(x + rx - 3, y + 2.5) + '" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.4"/>' +
      '<path d="' + body + '" fill="none" stroke="' + INK + '" stroke-width="1.9" stroke-linejoin="round"/>' +
      '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx) + '" ry="' + n(ry) + '" fill="none" stroke="' + INK + '" stroke-width="1.9"/>';
    if (o.icon !== false) s += icon(o.icon || 'file', x - 9.5, y + h / 2 + 2, 19, '#1d1b19', 1.8);
    return '<g class="ido-ent ido-cylinder">' + s + '</g>';
  }

  // A laptop on a platform. (x, y) = centre of the platform's top face.
  function Device(o) {
    o = o || {}; var x = o.x, y = o.y;
    var s = box({ x: x, y: y, a: 84, t: 16, mat: 'slab', highlight: o.highlight }, 'slab');
    var Lx = x - 56.7, Ly = y - 1.95, w = 58.8, d = 37.8, th = 1.5;
    var Bk = [Lx + w, Ly - w / 2], Rt = [Bk[0] + d, Bk[1] + d / 2], Fr = [Lx + d, Ly + d / 2];
    s += '<path d="M' + P(Lx - 6, Ly + 2) + ' L' + P(Bk[0], Bk[1] - 2) + ' L' + P(Rt[0] + 8, Rt[1] + 2) + ' L' + P(Fr[0], Fr[1] + 6) + ' Z" fill="' + SHADOW + '" opacity=".14" filter="url(#ido-blur-sm)"/>';
    s += '<path d="M' + P(Lx, Ly) + ' L' + P(Fr[0], Fr[1]) + ' L' + P(Fr[0], Fr[1] + th) + ' L' + P(Lx, Ly + th) + ' Z" fill="#ddd6ce"/>' +
      '<path d="M' + P(Fr[0], Fr[1]) + ' L' + P(Rt[0], Rt[1]) + ' L' + P(Rt[0], Rt[1] + th) + ' L' + P(Fr[0], Fr[1] + th) + ' Z" fill="#cfc8c0"/>' +
      '<path d="M' + P(Lx, Ly) + ' L' + P(Bk[0], Bk[1]) + ' L' + P(Rt[0], Rt[1]) + ' L' + P(Fr[0], Fr[1]) + ' Z" fill="#efeae4"/>' +
      '<path d="M' + P(Lx, Ly) + ' L' + P(Bk[0], Bk[1]) + ' L' + P(Rt[0], Rt[1]) + ' L' + P(Rt[0], Rt[1] + th) + ' L' + P(Fr[0], Fr[1] + th) + ' L' + P(Lx, Ly + th) + ' Z" fill="none" stroke="' + INK + '" stroke-width="1.4" stroke-linejoin="round"/>';
    var keys = '';
    for (var r = 0; r < 4; r++) for (var c = 0; c < 11; c++) keys += '<rect x="' + n(3 + c * 4.7) + '" y="' + n(2.5 + r * 4.3) + '" width="3.8" height="3.3" rx=".7"/>';
    keys += '<rect x="18" y="21" width="20" height="11" rx="1.4"/>';
    s += '<g transform="matrix(1 -0.5 1 0.5 ' + n(Lx + 2.1) + ' ' + n(Ly + 1.05) + ')" fill="#fbf8f4" stroke="#b9b1a7" stroke-width=".55">' + keys + '</g>';
    var tone = o.screen || 'violet';
    var hero = tone === 'danger' ? '#f6cfc7' : tone === 'green' ? '#d1e9c2' : 'url(#ido-screen)';
    s += '<g transform="matrix(1 -0.5 0 1 ' + n(Lx) + ' ' + n(Ly - 47) + ')">' +
      '<rect x="0" y="0" width="58.8" height="47" rx="2.4" fill="#3b3631" stroke="' + INK + '" stroke-width="1.5"/>' +
      '<rect x="3.4" y="3.4" width="52" height="39" rx="1.5" fill="#fbf8f4"/>' +
      '<rect x="3.4" y="3.4" width="52" height="7" rx="1.5" fill="#e4d9cb"/>' +
      '<circle cx="6.6" cy="6.9" r="1" fill="#e5534b"/><circle cx="9.6" cy="6.9" r="1" fill="#efb041"/><circle cx="12.6" cy="6.9" r="1" fill="#7fc278"/>' +
      '<rect x="16" y="5" width="36" height="3.8" rx="1.9" fill="#fbf8f4"/>' +
      '<rect x="7" y="14.5" width="44.8" height="12" rx="1.5" fill="' + hero + '"/>' +
      '<rect x="7" y="29.5" width="27.8" height="2.6" rx="1.3" fill="#d6ccbf"/><rect x="7" y="34" width="35.8" height="2.6" rx="1.3" fill="#d6ccbf"/>' +
      '<rect x="3.4" y="3.4" width="52" height="39" rx="1.5" fill="url(#ido-screen-glare)"/></g>';
    return '<g class="ido-ent ido-device">' + s + '</g>';
  }

  // A rack of thin blocks. (x, y) = centre of the bottom unit's top face.
  function Server(o) {
    o = o || {}; var units = o.units || 3, a = o.a || 40, t = 13, gap = 4, s = '';
    if (o.highlight) s += '<path d="' + geo(o.x, o.y + t, a + 14, 0, 7.5).top + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    for (var i = 0; i < units; i++) {
      var yy = o.y - i * (t + gap);
      s += box({ x: o.x, y: yy, a: a, t: t, mat: o.mat || 'green', shadow: i === 0 }, 'block');
      var Bx = o.x, By = yy + a / 2;
      s += '<circle cx="' + n(Bx + 0.72 * a) + '" cy="' + n(By - 0.72 * a / 2 + t / 2) + '" r="2.3" fill="' + (o.leds && o.leds[i] ? o.leds[i] : '#7fc278') + '" stroke="' + INK + '" stroke-width="1"/>' +
        '<path d="M' + P(o.x - 0.8 * a, yy + 0.1 * a + t / 2) + ' L' + P(o.x - 0.3 * a, yy + 0.35 * a + t / 2) + '" stroke="' + INK + '" stroke-opacity=".55" stroke-width="1.6" stroke-linecap="round"/>';
    }
    return '<g class="ido-ent ido-server">' + s + '</g>';
  }

  function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }

  // A label pill centred at (x, y).
  function Pill(o) {
    o = o || {}; var tone = TONES[o.tone || 'plain'] || TONES.plain;
    // the owner's reference (2026-12-13): a flat card, text 11.5 px semi-bold, height about 1.85 x the text, side padding
    // about 0.7 x the text, small corners, a thin ink outline and no drop edge. measure() works at 10.5 px, so scale it.
    // Changed for JVM Workbench: the text size of a pill comes from IsoDiagram.pillSize (the stage player sets 12.6 units times
    // the label size of the Style menu), so a label is 12 px or more on the page. The model has 11.5 and a height of 21.
    var FS = (window.IsoDiagram && window.IsoDiagram.pillSize) || 11.5, txt = String(o.text || ''); var tw = (window.IsoDiagram && window.IsoDiagram.measure ? window.IsoDiagram.measure(txt) : txt.length * 6.3) * FS / 10.5; var iw = o.icon ? 15 : 0;
    var w = n(tw + iw + 16), h = Math.round(FS * 1.85), x0 = n(o.x - w / 2), y0 = n(o.y - h / 2), base = n(y0 + h / 2 + FS * 0.36);
    // a link caption (bare: true) is plain muted text with no box, like a note written beside the line
    if (o.bare) return '<g class="ido-pill ido-cap"><text x="' + n(o.x) + '" y="' + base + '" class="ido-t-pill" text-anchor="middle" font-size="' + FS + '" font-weight="600" fill="' + (o.tone && o.tone !== 'plain' ? tone.text : '#6f665c') + '">' + esc(txt) + '</text></g>';
    var s = '<rect x="' + x0 + '" y="' + y0 + '" width="' + w + '" height="' + h + '" rx="4.5" fill="' + tone.fill + '" stroke="' + INK + '" stroke-width="1.3"/>';
    if (o.icon) s += icon(o.icon, x0 + 8, y0 + 4.5, 12, tone.text, 2.2);
    s += '<text x="' + n(x0 + 8 + iw + tw / 2) + '" y="' + base + '" class="ido-t-pill" text-anchor="middle" font-size="' + FS + '" font-weight="600" fill="' + tone.text + '">' + esc(txt) + '</text>';
    return '<g class="ido-pill">' + s + '</g>';
  }

  var LINK = {
    solid: 'stroke="' + INK + '" stroke-width="1.9"',
    dashed: 'stroke="' + INK + '" stroke-width="1.9" stroke-dasharray="5 4.5"',
    off: 'stroke="#b0a698" stroke-width="1.6" stroke-dasharray="4 5"',
    beat: 'stroke="#3fa456" stroke-width="2" stroke-dasharray="1.5 5.5"',
    cut: 'stroke="#c0392b" stroke-width="2" stroke-dasharray="7 6"'
  };
  // A straight link from `from` to `to`; heads: 'both' (default), 'end', 'none'.
  function Link(o) {
    o = o || {}; var v = o.variant || 'solid', heads = o.heads || 'both';
    var m = v === 'off' ? 'url(#ido-arrow-muted)' : 'url(#ido-arrow)';
    var mk = (heads === 'none' || v === 'beat' || v === 'cut') ? '' : (' marker-end="' + m + '"' + (heads === 'both' ? ' marker-start="' + m + '"' : ''));
    return '<path class="ido-link"' + (o.id ? ' id="' + o.id + '"' : '') + ' d="M' + P(o.from[0], o.from[1]) + ' L' + P(o.to[0], o.to[1]) + '" fill="none" ' + LINK[v] + ' stroke-linecap="round" stroke-linejoin="round"' + mk + '/>';
  }

  function Packet(o) {
    o = o || {}; var k = PKT[o.kind || 'req'] || PKT.req; var shape = o.shape || k.shape || 'circle';
    var body = shape === 'rect'
      ? '<rect x="-4.8" y="-4.8" width="9.6" height="9.6" rx="2.4" fill="' + k.fill + '" stroke="' + k.stroke + '" stroke-width="' + k.w + '"/>'
      : '<circle r="4.3" fill="' + k.fill + '" stroke="' + k.stroke + '" stroke-width="' + k.w + '"/>';
    return '<g class="ido-pkt"' + (o.id ? ' id="' + o.id + '"' : '') + ' transform="translate(' + n(o.x || 0) + ' ' + n(o.y || 0) + ')"' + (o.id && o.x == null ? ' style="opacity:0"' : '') + '>' + body + '</g>';
  }

  function defs() {
    var s = '<defs>';
    Object.keys(MATS).forEach(function (k) {
      var c = MATS[k];
      s += '<linearGradient id="ido-' + k + '-top" x1="0" y1="0" x2="0.35" y2="1"><stop offset="0" stop-color="' + c[0] + '"/><stop offset="1" stop-color="' + c[1] + '"/></linearGradient>' +
        '<linearGradient id="ido-' + k + '-side" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + c[2] + '"/><stop offset="1" stop-color="' + c[3] + '"/></linearGradient>' +
        '<linearGradient id="ido-' + k + '-round" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="' + c[0] + '"/><stop offset=".5" stop-color="' + c[2] + '"/><stop offset="1" stop-color="' + c[3] + '"/></linearGradient>';
    });
    s += '<linearGradient id="ido-screen" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#e3d6f3"/><stop offset="1" stop-color="#c9b5e6"/></linearGradient>' +
      '<linearGradient id="ido-screen-glare" x1="0" y1="0" x2="1" y2="0.6"><stop offset="0" stop-color="#fff" stop-opacity=".35"/><stop offset=".45" stop-color="#fff" stop-opacity="0"/></linearGradient>' +
      '<linearGradient id="ido-cyl-sheen" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".3" stop-color="#fff" stop-opacity=".35"/><stop offset=".55" stop-color="#fff" stop-opacity=".05"/><stop offset="1" stop-color="#4b2f6b" stop-opacity=".08"/></linearGradient>' +
      '<radialGradient id="ido-skin-light" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#fbe6d4"/><stop offset="1" stop-color="#e2ad86"/></radialGradient>' +
      '<radialGradient id="ido-skin-mid" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#efc39e"/><stop offset="1" stop-color="#c38658"/></radialGradient>' +
      '<radialGradient id="ido-skin-deep" cx=".38" cy=".34" r=".78"><stop offset="0" stop-color="#c99069"/><stop offset="1" stop-color="#875334"/></radialGradient>' +
      '<radialGradient id="ido-globe" cx=".36" cy=".32" r=".8"><stop offset="0" stop-color="#e4f3fb"/><stop offset=".6" stop-color="#a9d3ec"/><stop offset="1" stop-color="#7aaed3"/></radialGradient>' +
      '<filter id="ido-blur-sm" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="2.2"/></filter>' +
      '<filter id="ido-blur-md" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>' +
      '<filter id="ido-blur-lg" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="6.5"/></filter>' +
      '<marker id="ido-arrow" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M1,1.2 L9,5 L1,8.8 Z" fill="' + INK + '" stroke="' + INK + '" stroke-width="1" stroke-linejoin="round"/></marker>' +
      '<marker id="ido-arrow-muted" viewBox="0 0 10 10" refX="8.6" refY="5" markerWidth="5.2" markerHeight="5.2" orient="auto-start-reverse" markerUnits="strokeWidth"><path d="M1,1.2 L9,5 L1,8.8 Z" fill="#a59c90" stroke="#a59c90" stroke-width="1" stroke-linejoin="round"/></marker>' +
      '<pattern id="ido-iso-grid" patternUnits="userSpaceOnUse" x="0" y="-7" width="28" height="14"><path d="M0 7 L14 0 L28 7 L14 14 Z" fill="none" stroke="#a8916f" stroke-opacity=".3" stroke-width=".8"/></pattern>';
    return s + '</defs>';
  }

  // The floor reaches far past the viewBox (the SVG overflows), so it takes no clicks: a mask does not stop hit-testing.
  function grid(cx, cy, r) {
    var id = 'ido-fade-' + (++uid);
    return '<defs><radialGradient id="' + id + '-g" gradientUnits="userSpaceOnUse" cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + n(r) + '" gradientTransform="translate(' + n(cx) + ' ' + n(cy) + ') scale(1 0.6) translate(' + n(-cx) + ' ' + n(-cy) + ')">' +
      '<stop offset="0" stop-color="#fff"/><stop offset=".42" stop-color="#fff" stop-opacity=".92"/><stop offset=".78" stop-color="#fff" stop-opacity=".35"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></radialGradient>' +
      '<mask id="' + id + '" maskUnits="userSpaceOnUse" x="-5000" y="-5000" width="10000" height="10000"><rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#' + id + '-g)"/></mask></defs>' +
      '<rect x="-5000" y="-5000" width="10000" height="10000" fill="url(#ido-iso-grid)" mask="url(#' + id + ')" pointer-events="none"/>';
  }

  // Render a scene into an element. scene = { viewBox:[x,y,w,h], floor, links, packets, ents, over } (SVG strings).
  function Stage(el, scene) {
    var vb = scene.viewBox || [0, 0, 720, 400];
    var cx = vb[0] + vb[2] / 2, cy = vb[1] + vb[3] / 2;
    var svg = '<svg class="ido-stage-svg" xmlns="http://www.w3.org/2000/svg" viewBox="' + vb.join(' ') + '" preserveAspectRatio="xMidYMid meet" role="img"' + (scene.label ? ' aria-label="' + esc(scene.label) + '"' : '') + '>' +
      defs() + (scene.grid === false ? '' : grid(cx, cy, Math.max(vb[2], vb[3]) * 0.56)) +
      '<g class="layer-floor">' + (scene.floor || '') + '</g><g class="layer-links">' + (scene.links || '') + '</g>' +
      '<g class="layer-ents">' + (scene.ents || '') + '</g><g class="layer-packets">' + (scene.packets || '') + '</g><g class="layer-over">' + (scene.over || '') + '</g></svg>';
    if (el) { el.innerHTML = svg; var root = el.querySelector('svg'); if (root) { ringsDown(root); armsOffLinks(root); if (scene.snap !== false) snapEnds(root); if (scene.place !== false) placeLabels(root, (scene.links || '') + (scene.ents || '') + (scene.over || '')); } }
    return svg;
  }

  // Move a packet along a link path. Returns stop(). opts: { duration, back, loop, pause, onArrive }
  function animate(root, linkId, pktId, opts) {
    opts = opts || {};
    var esc = function (id) { return '#' + (window.CSS && CSS.escape ? CSS.escape(id) : id); };   // ids such as 1v start with a digit
    var path = root.querySelector(esc(linkId)), pkt = root.querySelector(esc(pktId));
    if (!path || !pkt || !path.getTotalLength) return function () {};
    var len = path.getTotalLength(), dur = opts.duration || 1300, pause = opts.pause == null ? 450 : opts.pause;
    var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var raf = 0, t0 = 0, stopped = false;
    var ease = function (t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; };
    var place = function (f) { var p = path.getPointAtLength(len * (opts.back ? 1 - f : f)); pkt.setAttribute('transform', 'translate(' + n(p.x) + ' ' + n(p.y) + ')'); };
    if (reduce) { place(1); return function () {}; }
    var tick = function (ts) {
      if (stopped) return; if (!t0) t0 = ts;
      var e = ts - t0, f = Math.min(1, e / dur);
      place(ease(f)); pkt.style.opacity = f >= 1 ? '0' : '1';
      if (f >= 1) { if (opts.onArrive) opts.onArrive(); if (opts.loop === false) return; if (e > dur + pause) t0 = ts; }
      raf = requestAnimationFrame(tick);
    };
    raf = requestAnimationFrame(tick);
    return function () { stopped = true; cancelAnimationFrame(raf); };
  }


  // ---- Grid geometry: snap objects to the floor grid, route links only along the two isometric axes ----
  // Grid nodes: x = 14i, y = 7j with i + j even (the 28 x 14 rhombus pattern of the floor).
  // Axes: U = down-right (1, .5), V = up-right (1, -.5). Objects are outlines: {x, y, a, t} (top-face centre,
  // half width, height) or {x, y, r} (a round node). Links aim at the centre of each object on one plane
  // (LH px below the top face) and stop where they first touch the drawn outline, so the arrowhead is never hidden.
  var LH = 14;
  var g = {
    LH: LH, step: [14, 7],
    box: function (x, y, a, t) { return { x: x, y: y, a: a, t: t }; },
    device: function (x, y) { return { x: x, y: y, a: 84, t: 16 }; },            // matches Device()
    // Server(): the bottom unit is the footprint; parts add the units above it (units, default 3, 17 px apart)
    server: function (x, y, a, units) { a = a || 40; var p = []; for (var i = 0; i < (units || 3); i++) p.push({ z: -17 * i, hu: a / 2, hv: a / 2, t: 13 }); return { x: x, y: y, a: a, t: 13, parts: p }; },
    dot: function (x, y, r) { return { x: x, y: y, r: r || 10 }; },
    onGrid: function (x, y) { var i = x / 14, j = y / 7; return Math.abs(i - Math.round(i)) < 1e-6 && Math.abs(j - Math.round(j)) < 1e-6 && (Math.round(i) + Math.round(j)) % 2 === 0; },
    snap: function (x, y) { var i = Math.round(x / 14), j = Math.round(y / 7); if ((i + j) % 2) j += (y / 7 > j ? 1 : -1); return [i * 14, j * 7]; },
    // step k cells along an axis from (x, y): axis 'U' | 'V' | '-U' | '-V'
    move: function (x, y, axis, k) { var d = { U: [14, 7], V: [14, -7], '-U': [-14, -7], '-V': [-14, 7] }[axis]; return [x + d[0] * k, y + d[1] * k]; }
  };
  // An outline is {x, y, a, t}: a square prism with half-width a. A long thing also gives hu and hv (half-lengths along
  // U and V, with a = hu + hv), so links stop at its real sides. A thing that is not one prism (a post on a base, coin
  // stacks, a balance) also lists parts: [{u, v, z, hu, hv, t}], each a prism whose top-face centre is u along U and v
  // along V from (x, y) and z px lower; links then stop at the first part they meet. a and t stay the whole thing's
  // footprint and height (geo.under places the name with them).
  function hulls(o) {
    if (!o.parts) return [hull(o)];
    return o.parts.map(function (q) { var u = q.u || 0, v = q.v || 0; return hull({ x: o.x + u + v, y: o.y + (q.z || 0) + (u - v) / 2, t: q.t, hu: q.hu, hv: q.hv }); });
  }
  function hull(o) {
    if (o.hu != null && o.hv != null) {
      var u = o.hu, v = o.hv, x = o.x, y = o.y, t = o.t, T = [x - u + v, y - (u + v) / 2], R = [x + u + v, y + (u - v) / 2], B = [x + u - v, y + (u + v) / 2], L = [x - u - v, y + (v - u) / 2];
      return [T, R, [R[0], R[1] + t], [B[0], B[1] + t], [L[0], L[1] + t], L];
    }
    var b = o.a / 2; return [[o.x, o.y - b], [o.x + o.a, o.y], [o.x + o.a, o.y + o.t], [o.x, o.y + b + o.t], [o.x - o.a, o.y + o.t], [o.x - o.a, o.y]];
  }
  function hitPoly(a, b, P) {
    var best = null, dx = b[0] - a[0], dy = b[1] - a[1];
    for (var i = 0; i < P.length; i++) {
      var p = P[i], q = P[(i + 1) % P.length], ex = q[0] - p[0], ey = q[1] - p[1], den = dx * ey - dy * ex;
      if (Math.abs(den) < 1e-9) continue;
      var s = ((p[0] - a[0]) * ey - (p[1] - a[1]) * ex) / den, u = ((p[0] - a[0]) * dy - (p[1] - a[1]) * dx) / den;
      if (s >= 0 && s <= 1 && u >= 0 && u <= 1 && (best === null || s < best)) best = s;
    }
    return best === null ? null : [a[0] + dx * best, a[1] + dy * best];
  }
  var unit = function (d) { var l = Math.hypot(d[0], d[1]) || 1; return [d[0] / l, d[1] / l]; };
  // Polyline between two objects along the axes: straight when they share an axis line, else one bend.
  function route(o1, o2, prefer) {
    var c1 = [o1.x, o1.y + LH], c2 = [o2.x, o2.y + LH];
    var dx = o2.x - o1.x, dy = o2.y - o1.y, u = dx / 2 + dy, v = dx / 2 - dy, p;
    if (Math.abs(u) < 1 || Math.abs(v) < 1) p = [c1, c2];
    else if (prefer === 'V') p = [c1, [o1.x + v, o1.y - v / 2 + LH], c2];
    else p = [c1, [o1.x + u, o1.y + u / 2 + LH], c2];
    var clip = function (o, from, to) { if (o.r != null) { var w = unit([to[0] - from[0], to[1] - from[1]]); return [to[0] - w[0] * o.r, to[1] - w[1] * o.r]; } var best = null; hulls(o).forEach(function (H) { var q = hitPoly(from, to, H); if (q && (!best || Math.hypot(q[0] - from[0], q[1] - from[1]) < Math.hypot(best[0] - from[0], best[1] - from[1]))) best = q; }); return best || to; };
    var n = p.length; p[n - 1] = clip(o2, p[n - 2], p[n - 1]); p[0] = clip(o1, p[1], p[0]);
    return p;
  }
  function trim(p, g1, g2) {
    p = p.map(function (q) { return q.slice(); });
    var a = unit([p[1][0] - p[0][0], p[1][1] - p[0][1]]); p[0][0] += a[0] * g1; p[0][1] += a[1] * g1;
    var n = p.length, z = unit([p[n - 1][0] - p[n - 2][0], p[n - 1][1] - p[n - 2][1]]); p[n - 1][0] -= z[0] * g2; p[n - 1][1] -= z[1] * g2;
    return p;
  }
  function pathAt(p, f) {
    f = Math.max(0, Math.min(1, f)); var L = 0, i;
    for (i = 1; i < p.length; i++) L += Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]);
    var tgt = L * f;
    for (i = 1; i < p.length; i++) { var l = Math.hypot(p[i][0] - p[i - 1][0], p[i][1] - p[i - 1][1]); if (tgt <= l || i === p.length - 1) { var k = l ? Math.min(1, tgt / l) : 0; return [p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][1] + (p[i][1] - p[i - 1][1]) * k]; } tgt -= l; }
    return p[p.length - 1];
  }
  // Connect(from, to, opts): a grid-routed link between two outlines. Returns { svg, pts }.
  // opts: heads 'end' (default) | 'both' | 'none'; variant; busy (green moving dots on top); prefer 'U' | 'V'; g1 = 4, g2 = 9 (gaps in px);
  // id: gives the whole route one path id for IsoDiagram.animate.
  var cn = 0;
  function Connect(o1, o2, o) {
    o = o || {}; var h = o.heads || 'end';
    // a head at the start (heads 'both') keeps the same gap as the end, so neither head touches its object
    var g1 = o.g1 == null ? (h === 'both' ? 9 : 4) : o.g1, g2 = o.g2 == null ? 9 : o.g2;
    var p = trim(route(o1, o2, o.prefer), g1, g2), s = '';
    for (var i = 1; i < p.length; i++) {
      var first = i === 1, last = i === p.length - 1;
      var hh = h === 'none' ? 'none' : h === 'both' ? (first && last ? 'both' : last ? 'end' : 'none') : (last ? 'end' : 'none');
      s += Link({ from: p[i - 1], to: p[i], heads: hh, variant: o.variant || 'solid' });
      if (h === 'both' && first && !last) s += Link({ from: p[1], to: p[0], heads: 'end', variant: o.variant || 'solid' });
      if (o.busy) s += Link({ from: p[i - 1], to: p[i], heads: 'none', variant: 'beat' });
    }
    // an invisible full-length path carrying the id, so IsoDiagram.animate(root, id, packetId) follows the whole route
    if (o.id) s += '<path id="' + o.id + '" d="M' + p.map(function (q) { return P(q[0], q[1]); }).join(' L') + '" fill="none" stroke="none"/>';
    // tag every path of this link for snapEnds(): the centres it aims at and the gaps, so Stage can move each headed end
    // to the object as it is really drawn
    var tag = ' data-cn="' + (++cn) + '" data-h="' + h + '" data-g="' + g1 + ',' + g2 + '" data-t="' + P(o2.x, o2.y + LH) + '" data-s="' + P(o1.x, o1.y + LH) + '"';
    s = s.replace(/<path (class="ido-link"|id=")/g, function (m, a) { return '<path' + tag + ' ' + a; });
    return { svg: s, pts: p };
  }
  // snapEnds(svg): an outline is only an estimate of the drawing. After Stage has drawn a scene, move each headed end of
  // a Connect link along its own line (so it stays on its axis) until it is its gap away from the first painted shape
  // of the objects: forward when it stops in the air, back when the head is under the object. Shadows, highlight
  // rings and faint shapes do not count. Without layout (no screen matrix) the links stay as Connect made them.
  // ringsDown(svg): a highlight ring is a mark on the floor, so it goes under the links (the floor layer): an arrow then
  // lands on its object over the ring, not under it. A ring inside a moved or scaled group stays where it is.
  function ringsDown(svg) {
    var ents = svg.querySelector('.layer-ents'), floor = svg.querySelector('.layer-floor'); if (!ents || !floor) return;
    ents.querySelectorAll('[stroke="#9fca7f"][fill-opacity=".85"]').forEach(function (e) {
      for (var a = e.parentNode; a && a !== ents; a = a.parentNode) if (a.getAttribute('transform')) return;
      floor.appendChild(e);
    });
  }
  function snapEnds(svg) {
    var paths = svg.querySelectorAll('[data-cn]'), ents = svg.querySelector('.layer-ents');
    if (!paths.length || !ents || !svg.getScreenCTM || !svg.getScreenCTM()) return;
    // measure the objects at rest: the pop-in animation scales them, so hold it off while measuring (the same frame)
    var pop = svg.querySelectorAll('.ido-enter'); pop.forEach(function (e) { e.style.animation = 'none'; });
    var toSvg = svg.getScreenCTM().inverse(), shapes = [];
    ents.querySelectorAll('path,polygon,rect,ellipse,circle').forEach(function (e) {
      var cs = getComputedStyle(e), f = cs.fill, sk = cs.stroke, nofill = f === 'none' || +cs.fillOpacity === 0;   // computed: outlines set in CSS count too
      if (nofill && (!sk || sk === 'none')) return;   // an outline with no fill still counts: a head must not cross it
      if (e.hasAttribute('data-cn') || e.getAttribute('marker-end') || e.getAttribute('marker-start') || e.closest('.ido-link')) return;   // a link drawn in this layer is not an object
      if (e.getAttribute('stroke') === '#9fca7f' && e.getAttribute('fill-opacity') === '.85') return;   // a highlight ring
      for (var a = e; a && a !== ents; a = a.parentNode) { if (a.getAttribute('filter')) return; var op = a.getAttribute('opacity'); if (op != null && +op < 0.5 && a === e) return; }
      var m = e.getScreenCTM(); if (!m) return; m = toSvg.multiply(m);
      var bb; try { bb = e.getBBox(); } catch (x) { return; } if (!bb.width && !bb.height) return;
      var c = [[bb.x, bb.y], [bb.x + bb.width, bb.y], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y + bb.height]].map(function (q) { return new DOMPoint(q[0], q[1]).matrixTransform(m); });
      shapes.push({ e: e, fill: !nofill, stroke: !!sk && sk !== 'none', inv: m.inverse(), x0: Math.min.apply(0, c.map(function (q) { return q.x; })), x1: Math.max.apply(0, c.map(function (q) { return q.x; })), y0: Math.min.apply(0, c.map(function (q) { return q.y; })), y1: Math.max.apply(0, c.map(function (q) { return q.y; })) });
    });
    pop.forEach(function (e) { e.style.animation = ''; });
    var inside = function (x, y) {
      for (var i = 0; i < shapes.length; i++) {
        var S = shapes[i]; if (x < S.x0 || x > S.x1 || y < S.y0 || y > S.y1) continue;
        try { var q = new DOMPoint(x, y).matrixTransform(S.inv); if ((S.fill && S.e.isPointInFill(q)) || (S.stroke && S.e.isPointInStroke(q))) return true; } catch (er) {}
      }
      return false;
    };
    var pts = function (d) { var v = (d.match(/-?[\d.]+/g) || []).map(Number), r = []; for (var i = 0; i + 1 < v.length; i += 2) r.push([v[i], v[i + 1]]); return r; };
    var same = function (a, b) { return Math.abs(a[0] - b[0]) < 0.05 && Math.abs(a[1] - b[1]) < 0.05; };
    // the new position of the head at end T, coming from B, aiming at the centre C, gap G
    var place = function (T, B, C, G) {
      var len = Math.hypot(T[0] - B[0], T[1] - B[1]); if (len < 1) return T;
      var ux = (T[0] - B[0]) / len, uy = (T[1] - B[1]) / len, k;
      var at = function (k) { return [T[0] + ux * k, T[1] + uy * k]; };
      // the arrowhead is about 9 px long and 8 px wide: test its tip, its two back corners and its middle, against the
      // fill and the outline of every object, so a head that only grazes an edge or a corner also counts as under it
      // (a grid over the triangle: a link that runs along an object's edge has its tip on that edge, half the head under it)
      var head = function (k) { var x = T[0] + ux * k, y = T[1] + uy * k;
        for (var d = 0.6; d <= 9; d += 2.1) for (var j = -1; j <= 1; j++) { var w = j * 4 * d / 9;
          if (inside(x - ux * d - uy * w, y - uy * d + ux * w)) return true; }
        return false; };
      if (head(0)) {                                                 // the head is under the object: step back out of it
        for (k = 1; k < Math.min(len / 2, 80) && head(-k); k++);
        return at(-(k + G));
      }
      var far = Math.min(Math.max(0, (C[0] - T[0]) * ux + (C[1] - T[1]) * uy), 120), to = 0;
      for (k = 1; k <= far; k++) if (inside(T[0] + ux * k, T[1] + uy * k)) { to = k > G ? k - G : 0; break; }
      while (to > 0 && head(to)) to--;                               // a head that would graze an edge stops short of it
      return to ? at(to) : T;
    };
    var groups = {};
    paths.forEach(function (e) { (groups[e.getAttribute('data-cn')] = groups[e.getAttribute('data-cn')] || []).push(e); });
    Object.keys(groups).forEach(function (k) {
      var es = groups[k], e0 = es[0], h = e0.getAttribute('data-h'); if (h === 'none') return;
      var G = e0.getAttribute('data-g').split(',').map(Number), tc = e0.getAttribute('data-t').split(',').map(Number), sc = e0.getAttribute('data-s').split(',').map(Number);
      var full = es.filter(function (e) { return e.id; })[0], route = full ? pts(full.getAttribute('d')) : null;
      if (!route) { route = []; es.forEach(function (e) { if (e.getAttribute('marker-end') || e.getAttribute('marker-start')) { var q = pts(e.getAttribute('d')); if (!route.length) route = q; else if (same(route[route.length - 1], q[0])) route = route.concat(q.slice(1)); } }); }
      if (route.length < 2) return;
      var n = route.length, moves = [[route[n - 1], place(route[n - 1], route[n - 2], tc, G[1])]];
      if (h === 'both') moves.push([route[0], place(route[0], route[1], sc, G[0])]);
      es.forEach(function (e) {
        var q = pts(e.getAttribute('d')), changed = false;
        q = q.map(function (p) { for (var i = 0; i < moves.length; i++) if (same(p, moves[i][0])) { changed = true; return moves[i][1]; } return p; });
        if (changed) e.setAttribute('d', 'M' + q.map(function (p) { return P(p[0], p[1]); }).join(' L'));
      });
    });
  }
  // A closed gate's arm must lie across the road, never along a link (it would hide the link's arrowhead). A gate that
  // does not name its axis gets the first of U, -V, V, -U whose arm stays 8 units clear of every link.
  function armsOffLinks(svg) {
    var arms = svg.querySelectorAll('path.ido-arm[data-gx]'); if (!arms.length) return;
    var segs = [];
    svg.querySelectorAll('.layer-links path, path[data-cn], path.ido-link').forEach(function (p) {
      if (p.closest('.ido-seq') || !p.getTotalLength) return; var L = p.getTotalLength();
      for (var l = 0; l <= L; l += 3) { var a = p.getPointAtLength(l); segs.push([a.x, a.y]); }
    });
    var byGate = {};
    arms.forEach(function (e) { var k = e.getAttribute('data-gx') + ',' + e.getAttribute('data-gy'); (byGate[k] = byGate[k] || []).push(e); });
    Object.keys(byGate).forEach(function (k) {
      var x = +k.split(',')[0], y = +k.split(',')[1];
      var dirs = [[1, .5], [-1, .5], [1, -.5], [-1, -.5]], pick = null;
      for (var i = 0; i < dirs.length && !pick; i++) {
        var dx = dirs[i][0], dy = dirs[i][1], clear = true;
        for (var t = 8; t <= 46 && clear; t += 4) { var px = x + dx * t, py = y + dy * t;
          for (var j = 0; j < segs.length; j++) if (Math.abs(segs[j][0] - px) < 8 && Math.abs(segs[j][1] - py) < 8) { clear = false; break; } }
        if (clear) pick = dirs[i];
      }
      if (!pick || pick === dirs[0]) return;
      var d = 'M' + n(x + pick[0] * 6) + ' ' + n(y + pick[1] * 6) + ' L' + n(x + pick[0] * 46) + ' ' + n(y + pick[1] * 46);
      byGate[k].forEach(function (e) { e.setAttribute('d', d); });
    });
  }
  // Label cards keep clear of 3D objects, of lines and of each other (owner rule): a card that touches one moves up or
  // down by the least step that clears it (at most 40 units), checked against the drawing at rest. The result is kept
  // per drawing, so a video that draws the same scene 30 times a second measures it once.
  var placed = {};
  function placeLabels(svg, key) {
    var over = svg.querySelector('.layer-over'), ents = svg.querySelector('.layer-ents'); if (!over || !svg.getScreenCTM || !svg.getScreenCTM()) return;
    var pills = [].slice.call(over.querySelectorAll('.ido-pill:not(.ido-cap)')); if (!pills.length) return;
    var h = 0; for (var i = 0; i < key.length; i++) h = (h * 31 + key.charCodeAt(i)) | 0; h = key.length + ':' + h;
    var apply = function (m) { pills.forEach(function (p, i) { if (m[0][i] || m[1][i]) p.setAttribute('transform', 'translate(' + n(m[0][i]) + ' ' + n(m[1][i]) + ')'); }); };
    if (placed[h]) return apply(placed[h]);
    var pop = svg.querySelectorAll('.ido-enter'); pop.forEach(function (e) { e.style.animation = 'none'; });
    var toSvg = svg.getScreenCTM().inverse(), vb = svg.viewBox.baseVal;
    var faded = function (e, top) { for (var a = e; a && a !== top; a = a.parentNode) { var o = a.getAttribute && a.getAttribute('opacity'); if (o != null && +o < 0.5) return true; } return false; };
    var shapes = [];
    if (ents) ents.querySelectorAll('path,polygon,rect,ellipse,circle').forEach(function (e) {
      var f = e.getAttribute('fill'), arm = e.classList.contains('ido-arm'); if (!arm && (!f || f === 'none' || e.getAttribute('fill-opacity') === '0')) return;
      if (e.hasAttribute('data-cn') || e.getAttribute('marker-end') || e.closest('.ido-link') || e.closest('.ido-seq')) return;
      if (e.getAttribute('stroke') === '#9fca7f' && e.getAttribute('fill-opacity') === '.85') return;
      for (var a = e; a && a !== ents; a = a.parentNode) if (a.getAttribute('filter')) return;
      if (faded(e, ents)) return;
      var m = e.getScreenCTM(); if (!m) return; m = toSvg.multiply(m); var bb; try { bb = e.getBBox(); } catch (x) { return; }
      var c = [[bb.x, bb.y], [bb.x + bb.width, bb.y + bb.height], [bb.x, bb.y + bb.height], [bb.x + bb.width, bb.y]].map(function (q) { return new DOMPoint(q[0], q[1]).matrixTransform(m); });
      shapes.push({ e: e, arm: arm, inv: m.inverse(), x0: Math.min.apply(0, c.map(function (q) { return q.x; })), x1: Math.max.apply(0, c.map(function (q) { return q.x; })), y0: Math.min.apply(0, c.map(function (q) { return q.y; })), y1: Math.max.apply(0, c.map(function (q) { return q.y; })) });
    });
    var pts = [];
    svg.querySelectorAll('path.ido-link, path[data-cn], path[marker-end], path[marker-start]').forEach(function (p) {
      if (p.getAttribute('stroke') === 'none' || faded(p, svg) || !p.getTotalLength) return;
      if (p.closest('.ido-seq') && !p.getAttribute('marker-end') && !p.getAttribute('marker-start')) return;   // a lifeline: labels may cross it
      var m = p.getScreenCTM(); if (!m) return; m = toSvg.multiply(m); var L = p.getTotalLength();
      for (var l = 0; l <= L; l += 3) { var a = p.getPointAtLength(l); pts.push(new DOMPoint(a.x, a.y).matrixTransform(m)); }
    });
    var boxes = pills.map(function (p) {
      var r = p.querySelector('rect'); if (!r || faded(p, svg)) return null; var m = toSvg.multiply(r.getScreenCTM()), bb = r.getBBox();
      var a = new DOMPoint(bb.x, bb.y).matrixTransform(m), b = new DOMPoint(bb.x + bb.width, bb.y + bb.height).matrixTransform(m);
      return { x0: Math.min(a.x, b.x), y0: Math.min(a.y, b.y), x1: Math.max(a.x, b.x), y1: Math.max(a.y, b.y) };
    });
    var GAP = 6, dxs = pills.map(function () { return 0; }), dys = pills.map(function () { return 0; });
    // a list of cards (aligned on one edge or the centre, a step apart) opens up to the gap, about its middle
    var spread = function (ax) {
      var lo = ax ? 'x0' : 'y0', hi = ax ? 'x1' : 'y1', clo = ax ? 'y0' : 'x0', chi = ax ? 'y1' : 'x1', D = ax ? dxs : dys, used = {};
      var same = function (a, b) { return ax ? Math.abs((a.y0 + a.y1) - (b.y0 + b.y1)) < 3 : (Math.abs(a.x0 - b.x0) < 2 || Math.abs(a.x1 - b.x1) < 2 || Math.abs((a.x0 + a.x1) - (b.x0 + b.x1)) < 3); };
      boxes.forEach(function (B, i) {
        if (!B || used[i]) return; var run = [i]; used[i] = 1;
        for (var grew = true; grew;) { grew = false;
          boxes.forEach(function (C, k) { if (!C || used[k]) return;
            for (var r = 0; r < run.length; r++) { var A = boxes[run[r]], g = C[lo] > A[lo] ? C[lo] - A[hi] : A[lo] - C[hi];
              if (same(A, C) && g > -3 && g < GAP && A[clo] < C[chi] && C[clo] < A[chi]) { run.push(k); used[k] = 1; grew = true; return; } } });
        }
        if (run.length < 2) return; run.sort(function (a, b) { return boxes[a][lo] - boxes[b][lo]; });
        var sh = [0]; for (var r = 1; r < run.length; r++) { var g = boxes[run[r]][lo] - boxes[run[r - 1]][hi]; sh.push(sh[r - 1] + Math.max(0, GAP + .5 - g)); }
        var mid = sh[sh.length - 1] / 2; run.forEach(function (k, r) { D[k] += sh[r] - mid; });
      });
    };
    spread(0); spread(1);
    var clash = function (i, dx, dy) {
      var B = boxes[i], x0 = B.x0 + dx + 2, x1 = B.x1 + dx - 2, y0 = B.y0 + dy + 2, y1 = B.y1 + dy - 2, k, x, y, G2 = GAP - .25;
      if (vb && vb.height && (B.y0 + dy < vb.y + 4 || B.y1 + dy > vb.y + vb.height - 4 || B.x0 + dx < vb.x + 4 || B.x1 + dx > vb.x + vb.width - 4)) return true;   // 4 units inside the stage edge
      for (k = 0; k < boxes.length; k++) { var o = boxes[k]; if (k === i || !o) continue; var ox = dxs[k], oy = dys[k];
        if (B.x0 + dx < o.x1 + ox + G2 && o.x0 + ox < B.x1 + dx + G2 && B.y0 + dy < o.y1 + oy + G2 && o.y0 + oy < B.y1 + dy + G2) return true; }
      for (k = 0; k < pts.length; k++) { var q = pts[k]; if (q.x > x0 && q.x < x1 && q.y > y0 && q.y < y1) return true; }
      for (k = 0; k < shapes.length; k++) { var S = shapes[k]; if (S.x1 < x0 || S.x0 > x1 || S.y1 < y0 || S.y0 > y1) continue;
        for (x = x0; x <= x1; x += 4) for (y = y0; y <= y1; y += 4) { try { var q2 = new DOMPoint(x, y).matrixTransform(S.inv); if (S.arm ? S.e.isPointInStroke(q2) : S.e.isPointInFill(q2)) return true; } catch (er) {} } }
      return false;
    };
    boxes.forEach(function (B, i) {
      if (!B) return; var bx = dxs[i], by = dys[i]; if (!clash(i, bx, by)) return;
      for (var d = 2; d <= 40; d += 2) {
        if (!clash(i, bx, by + d)) { dys[i] = by + d; return; } if (!clash(i, bx, by - d)) { dys[i] = by - d; return; }
        if (!clash(i, bx + d, by)) { dxs[i] = bx + d; return; } if (!clash(i, bx - d, by)) { dxs[i] = bx - d; return; }
      }
    });
    pop.forEach(function (e) { e.style.animation = ''; });
    placed[h] = [dxs, dys]; apply(placed[h]);
  }
  g.route = route; g.hull = hull; g.hulls = hulls; g.pathAt = pathAt; g.snapEnds = snapEnds; g.placeLabels = placeLabels;
  g.pathMid = function (p) { return pathAt(p, .5); };
  g.under = function (o, extra) { return (o.r != null ? o.y + LH + o.r + 18 : o.y + o.a / 2 + o.t + 20) + (extra || 0); };  // y of a label pill under an object

  window.IsoDiagram = {
    Stage: Stage, Slab: Slab, Device: Device, Block: Block, Cylinder: Cylinder, Server: Server,
    Link: Link, Connect: Connect, geo: g, Packet: Packet, Pill: Pill, icon: icon, defs: defs, grid: grid, animate: animate,
    materials: Object.keys(MATS), materialStops: MATS, packetKinds: Object.keys(PKT), tones: Object.keys(TONES), icons: Object.keys(ICONS)
  };
})();

