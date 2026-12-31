/* Origin diagram kit (sample). One sheet, two views.
   Every object has a flat "plan" form and an isometric "axon" form.
   Both forms share: the ink outline, the material tint, the label tag and the arrow grammar.
   Colours come from CSS variables, so light and dark themes need no second drawing. */
(function (root) {
  'use strict';
  var NS = 'http://www.w3.org/2000/svg';
  var INK = 'var(--d-ink)';
  var SW = 1.5; // one outline weight for every object in both views

  function el(tag, attrs, kids) {
    var e = document.createElementNS(NS, tag);
    for (var k in attrs) if (attrs[k] != null) e.setAttribute(k, attrs[k]);
    (kids || []).forEach(function (c) { if (c) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function g(attrs, kids) { return el('g', attrs || {}, kids); }
  function mat(m, n) { return 'var(--m-' + m + '-' + n + ')'; }
  function poly(pts, fill, extra) {
    var a = { points: pts.map(function (p) { return p[0] + ',' + p[1]; }).join(' '), fill: fill, stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' };
    for (var k in (extra || {})) a[k] = extra[k];
    return el('polygon', a);
  }

  /* ---------- floor grid: a node every (14, 7); U runs down-right, V runs up-right ---------- */
  var U = [14, 7], V = [14, -7];
  function node(ox, oy, u, v) { return [ox + U[0] * u + V[0] * v, oy + U[1] * u + V[1] * v]; }
  // Transform that lays flat artwork (drawn in u,v units) onto a top face.
  function onTop(cx, cy) { return 'matrix(14 7 14 -7 ' + cx + ' ' + cy + ')'; }

  function floor(w, h, ox, oy) {
    var id = 'og' + Math.random().toString(36).slice(2, 8);
    var pat = el('pattern', { id: id, width: 28, height: 14, patternUnits: 'userSpaceOnUse', x: ox, y: oy }, [
      el('path', { d: 'M0 0 L28 14 M0 14 L28 0', stroke: 'var(--d-grid)', 'stroke-width': 0.75, fill: 'none' })
    ]);
    var fade = el('radialGradient', { id: id + 'f', cx: '50%', cy: '52%', r: '62%' }, [
      el('stop', { offset: '0.45', 'stop-color': '#fff', 'stop-opacity': 1 }),
      el('stop', { offset: '1', 'stop-color': '#fff', 'stop-opacity': 0 })
    ]);
    var mask = el('mask', { id: id + 'm' }, [el('rect', { width: w, height: h, fill: 'url(#' + id + 'f)' })]);
    return g({ 'data-ground': '' }, [el('defs', {}, [pat, fade, mask]), el('rect', { width: w, height: h, fill: 'url(#' + id + ')', mask: 'url(#' + id + 'm)' })]);
  }

  /* ---------- axon (isometric) objects. (cx, cy) is the centre of the footprint on the floor ---------- */
  function contact(cx, cy, rx) { return el('ellipse', { cx: cx, cy: cy + 1.5, rx: rx, ry: rx / 2, fill: 'var(--d-contact)' }); }

  function box(cx, cy, a, h, m, glyph) {
    var w = 14 * a, d = 7 * a;
    var L = [cx - w, cy], R = [cx + w, cy], F = [cx, cy + d], B = [cx, cy - d];
    function up(p) { return [p[0], p[1] - h]; }
    var kids = [
      contact(cx, cy + 2, w * 0.98),
      poly([up(L), up(F), F, L], mat(m, 2)),
      poly([up(F), up(R), R, F], mat(m, 3)),
      poly([up(L), up(B), up(R), up(F)], mat(m, 1))
    ];
    if (glyph) {
      var k = Math.min(w, h) * 0.34;
      kids.push(g({ transform: 'matrix(1 0.5 0 1 ' + (cx - w / 2) + ' ' + (cy + d / 2 - h / 2) + ') scale(' + k + ')', fill: 'none', stroke: INK, 'stroke-width': 1.7 / k, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, glyph(a)));
    }
    return g({ class: 'o-obj' }, kids);
  }
  function cyl(cx, cy, r, h, m) {
    var ry = r / 2;
    return g({ class: 'o-obj' }, [
      contact(cx, cy + 2, r * 1.08),
      el('path', { d: 'M' + (cx - r) + ' ' + (cy - h) + ' V' + cy + ' A' + r + ' ' + ry + ' 0 0 0 ' + (cx + r) + ' ' + cy + ' V' + (cy - h) + ' Z', fill: mat(m, 2), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
      el('path', { d: 'M' + cx + ' ' + (cy + ry) + ' A' + r + ' ' + ry + ' 0 0 0 ' + (cx + r) + ' ' + cy + ' V' + (cy - h) + ' A' + r + ' ' + ry + ' 0 0 1 ' + cx + ' ' + (cy - h + ry) + ' Z', fill: mat(m, 3), opacity: 0.55 }),
      el('path', { d: 'M' + (cx - r) + ' ' + (cy - h * 0.5) + ' A' + r + ' ' + ry + ' 0 0 0 ' + (cx + r) + ' ' + (cy - h * 0.5), fill: 'none', stroke: INK, 'stroke-width': 1, opacity: 0.55 }),
      el('ellipse', { cx: cx, cy: cy - h, rx: r, ry: ry, fill: mat(m, 1), stroke: INK, 'stroke-width': SW })
    ]);
  }
  // A person: one bell-shaped body, one round head, on a small disc.
  function bodyPath(cx, by, s) {
    return 'M' + (cx - 9 * s) + ' ' + by + ' C' + (cx - 9 * s) + ' ' + (by - 15 * s) + ' ' + (cx - 7.5 * s) + ' ' + (by - 24 * s) + ' ' + cx + ' ' + (by - 24 * s) +
      ' C' + (cx + 7.5 * s) + ' ' + (by - 24 * s) + ' ' + (cx + 9 * s) + ' ' + (by - 15 * s) + ' ' + (cx + 9 * s) + ' ' + by +
      ' A' + 9 * s + ' ' + 4.5 * s + ' 0 0 1 ' + (cx - 9 * s) + ' ' + by + ' Z';
  }
  function person(cx, cy, m, s) {
    s = s || 1;
    var r = 16 * s, t = 4 * s, by = cy - t - 1;
    return g({ class: 'o-obj' }, [
      contact(cx, cy + 3, r * 1.18),
      el('path', { d: 'M' + (cx - r) + ' ' + (cy - t) + ' V' + cy + ' A' + r + ' ' + r / 2 + ' 0 0 0 ' + (cx + r) + ' ' + cy + ' V' + (cy - t) + ' Z', fill: mat('stone', 3), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
      el('ellipse', { cx: cx, cy: cy - t, rx: r, ry: r / 2, fill: mat('stone', 1), stroke: INK, 'stroke-width': SW }),
      el('path', { d: bodyPath(cx, by, s), fill: mat(m, 2), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
      el('path', { d: 'M' + (cx + 2 * s) + ' ' + (by - 23.6 * s) + ' C' + (cx + 7.6 * s) + ' ' + (by - 22 * s) + ' ' + (cx + 9 * s) + ' ' + (by - 14 * s) + ' ' + (cx + 9 * s) + ' ' + by + ' A' + 9 * s + ' ' + 4.5 * s + ' 0 0 1 ' + (cx + 2 * s) + ' ' + (by + 4.3 * s) + ' Z', fill: mat(m, 3), opacity: 0.6 }),
      el('circle', { cx: cx, cy: by - 31.5 * s, r: 7.5 * s, fill: 'var(--d-face)', stroke: INK, 'stroke-width': SW })
    ]);
  }
  // A document lying on the floor: a thin sheet stack with ruled lines.
  function doc(cx, cy, m, sheets, a) {
    a = a || 1.9;
    var kids = [contact(cx, cy + 2, 14.2 * a)], n = sheets || 3;
    for (var i = 0; i < n; i++) {
      var y = cy - i * 3.2, w = 14 * a, d = 7 * a, top = (i === n - 1);
      kids.push(poly([[cx - w, y - 2], [cx, y - d - 2], [cx + w, y - 2], [cx + w, y], [cx, y + d], [cx - w, y]], mat(m, 3)));
      kids.push(poly([[cx - w, y - 2], [cx, y - d - 2], [cx + w, y - 2], [cx, y + d - 2]], top ? 'var(--d-face)' : mat(m, 1)));
      if (top) kids.push(g({ transform: onTop(cx, y - 2) + ' scale(' + a / 1.9 + ')', stroke: INK, 'stroke-width': 0.085, 'stroke-linecap': 'round', opacity: 0.75 }, [
        el('path', { d: 'M-0.55 0.55 L-0.55 -0.75', stroke: 'var(--accent)', 'stroke-width': 0.2, opacity: 1 }),
        el('path', { d: 'M-0.15 0.55 L-0.15 -0.75 M0.25 0.55 L0.25 -0.75 M0.65 0.55 L0.65 -0.1' })
      ]));
    }
    return g({ class: 'o-obj' }, kids);
  }
  // The model: a low dark tile with a lit top and a grid of contacts.
  function chip(cx, cy, a) {
    a = a || 2.5;
    var h = 3.6 * a, w = 14 * a, d = 7 * a, dots = [];
    for (var i = -1; i <= 1; i++) for (var j = -1; j <= 1; j++) dots.push(el('circle', { cx: i * 0.52, cy: j * 0.52, r: 0.13, fill: (i === 0 && j === 0) ? 'var(--accent-lit, var(--accent))' : 'var(--d-chip-dot)' }));
    function up(p) { return [p[0], p[1] - h]; }
    var L = [cx - w, cy], R = [cx + w, cy], F = [cx, cy + d], B = [cx, cy - d];
    return g({ class: 'o-obj' }, [
      contact(cx, cy + 2, w),
      poly([up(L), up(F), F, L], 'var(--d-chip-2)'),
      poly([up(F), up(R), R, F], 'var(--d-chip-3)'),
      poly([up(L), up(B), up(R), up(F)], 'var(--d-chip-1)'),
      g({ transform: onTop(cx, cy - h) + ' scale(' + a / 2.5 + ')' }, [el('rect', { x: -0.92, y: -0.92, width: 1.84, height: 1.84, rx: 0.16, fill: 'none', stroke: 'var(--d-chip-dot)', 'stroke-width': 0.07, opacity: 0.7 })].concat(dots))
    ]);
  }

  /* ---------- plan (flat) objects. (cx, cy) is the centre ---------- */
  function fBox(cx, cy, w, h, m, glyph) {
    var kids = [el('rect', { x: cx - w / 2, y: cy - h / 2, width: w, height: h, rx: 7, fill: mat(m, 1), stroke: INK, 'stroke-width': SW })];
    if (glyph) kids.push(g({ transform: 'translate(' + cx + ' ' + cy + ') scale(11)', fill: 'none', stroke: INK, 'stroke-width': SW / 11, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' }, glyph(1)));
    return g({ class: 'o-obj' }, kids);
  }
  function fCyl(cx, cy, w, h, m) {
    var r = w / 2, ry = 6;
    return g({ class: 'o-obj' }, [
      el('path', { d: 'M' + (cx - r) + ' ' + (cy - h / 2 + ry) + ' V' + (cy + h / 2 - ry) + ' A' + r + ' ' + ry + ' 0 0 0 ' + (cx + r) + ' ' + (cy + h / 2 - ry) + ' V' + (cy - h / 2 + ry), fill: mat(m, 1), stroke: INK, 'stroke-width': SW }),
      el('ellipse', { cx: cx, cy: cy - h / 2 + ry, rx: r, ry: ry, fill: mat(m, 1), stroke: INK, 'stroke-width': SW }),
      el('path', { d: 'M' + (cx - r) + ' ' + (cy) + ' A' + r + ' ' + ry + ' 0 0 0 ' + (cx + r) + ' ' + cy, fill: 'none', stroke: INK, 'stroke-width': 1, opacity: 0.55 })
    ]);
  }
  function fPerson(cx, cy, m) {
    return g({ class: 'o-obj' }, [
      el('path', { d: bodyPath(cx, cy + 16, 1).replace(/ A[^Z]*Z/, ' Z'), fill: mat(m, 1), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
      el('circle', { cx: cx, cy: cy - 15.5, r: 7.5, fill: 'var(--d-face)', stroke: INK, 'stroke-width': SW })
    ]);
  }
  function fDoc(cx, cy, m) {
    var w = 30, h = 38, x = cx - w / 2, y = cy - h / 2;
    return g({ class: 'o-obj' }, [
      el('rect', { x: x + 4, y: y - 3, width: w, height: h, rx: 3, fill: mat(m, 2), stroke: INK, 'stroke-width': SW }),
      el('rect', { x: x, y: y + 1, width: w, height: h, rx: 3, fill: 'var(--d-face)', stroke: INK, 'stroke-width': SW }),
      el('path', { d: 'M' + (x + 6) + ' ' + (y + 10) + ' H' + (x + 24), stroke: 'var(--accent)', 'stroke-width': 2.6, 'stroke-linecap': 'round' }),
      el('path', { d: 'M' + (x + 6) + ' ' + (y + 17) + ' H' + (x + 24) + ' M' + (x + 6) + ' ' + (y + 23.5) + ' H' + (x + 24) + ' M' + (x + 6) + ' ' + (y + 30) + ' H' + (x + 17), stroke: INK, 'stroke-width': 1.2, 'stroke-linecap': 'round', opacity: 0.7 })
    ]);
  }
  function fChip(cx, cy) {
    var s = 40, x = cx - s / 2, y = cy - s / 2, kids = [], i, j;
    for (i = 0; i < 3; i++) {
      var o = 10 + i * 10;
      kids.push(el('path', { d: 'M' + (x + o) + ' ' + (y - 5) + ' v5 M' + (x + o) + ' ' + (y + s) + ' v5 M' + (x - 5) + ' ' + (y + o) + ' h5 M' + (x + s) + ' ' + (y + o) + ' h5', stroke: INK, 'stroke-width': SW, 'stroke-linecap': 'round' }));
    }
    kids.push(el('rect', { x: x, y: y, width: s, height: s, rx: 6, fill: 'var(--d-chip-1)', stroke: INK, 'stroke-width': SW }));
    for (i = -1; i <= 1; i++) for (j = -1; j <= 1; j++) kids.push(el('circle', { cx: cx + i * 8.5, cy: cy + j * 8.5, r: 2.1, fill: (i === 0 && j === 0) ? 'var(--accent-lit, var(--accent))' : 'var(--d-chip-dot)' }));
    return g({ class: 'o-obj' }, kids);
  }

  /* ---------- characters: the detailed people of the lesson library, re-inked for Origin ----------
     The sprites live in characters.js (window.OriginSprites), so the kit needs no other library.
     role: customer | engineer | agent | student | librarian | teacher | bot | person. (cx, cy) is the floor point under the feet.
     k is the size: 1 = 64 px tall. Line weight does not grow with k.
     opts.flat = plan view: the same character without the floor disc. opts.face = 'left' turns the character. */
  function sprite(role, face, k) {
    var S = root.OriginSprites, r = S && (S.roles[role] || S.roles.person);
    if (!r) return null;
    var inner = g({});
    inner.innerHTML = r[face === 'left' ? 'left' : 'right'];
    inner.querySelectorAll('[stroke-width]').forEach(function (n) { n.setAttribute('stroke-width', parseFloat(n.getAttribute('stroke-width')) / k); });
    return inner;
  }
  function character(cx, cy, role, k, opts) {
    opts = opts || {}; k = k || 1;
    var inner = sprite(role, opts.face, k);
    if (!inner) return opts.flat ? fPerson(cx, cy - 16, 'peach') : person(cx, cy, 'peach', k);
    var kids = [];
    if (!opts.flat) {
      var disc = g({}); disc.innerHTML = root.OriginSprites.disc;
      disc.querySelectorAll('[stroke-width]').forEach(function (n) { n.setAttribute('stroke-width', parseFloat(n.getAttribute('stroke-width')) / k); });
      kids.push(disc);
    }
    kids.push(inner);
    var body = g({ transform: 'translate(' + cx + ' ' + cy + ') scale(' + k + ')' }, kids);
    return g({ class: 'o-obj' }, [opts.flat ? null : contact(cx, cy + 3, 19 * k), body]);
  }
  // A badge: the head and shoulders of a character in a circle of radius r. Use it where a full character
  // would be under 40 px tall: in a list, a legend, a table cell or the head of a lifeline. (cx, cy) is the centre.
  function badge(cx, cy, role, r, opts) {
    opts = opts || {}; r = r || 18;
    var k = r / 15.5, inner = sprite(role, opts.face, k);
    var id = 'ob' + Math.random().toString(36).slice(2, 8);
    var kids = [el('circle', { cx: cx, cy: cy, r: r, fill: opts.fill || 'var(--d-face)' })];
    if (inner) {
      inner.setAttribute('transform', 'translate(' + cx + ' ' + (cy + 50.5 * k) + ') scale(' + k + ')');
      kids.unshift(el('defs', {}, [el('clipPath', { id: id }, [el('circle', { cx: cx, cy: cy, r: r })])]));
      kids.push(g({ 'clip-path': 'url(#' + id + ')' }, [inner]));
    }
    kids.push(el('circle', { cx: cx, cy: cy, r: r, fill: 'none', stroke: INK, 'stroke-width': SW }));
    return g({ class: 'o-obj' }, kids);
  }

  /* ---------- glyphs: drawn once, used on a top face (axon) or a front face (plan) ---------- */
  var glyphs = {
    code: function () { return [el('path', { d: 'M-0.32 -0.34 L-0.7 0 L-0.32 0.34 M0.32 -0.34 L0.7 0 L0.32 0.34 M0.12 -0.5 L-0.12 0.5' })]; },
    gear: function () { return [el('circle', { r: 0.3 }), el('path', { d: 'M0 -0.62 V-0.42 M0 0.42 V0.62 M-0.62 0 H-0.42 M0.42 0 H0.62 M-0.44 -0.44 L-0.3 -0.3 M0.3 0.3 L0.44 0.44 M-0.44 0.44 L-0.3 0.3 M0.3 -0.3 L0.44 -0.44' })]; },
    queue: function () { return [el('path', { d: 'M-0.6 -0.38 H0.6 M-0.6 0 H0.6 M-0.6 0.38 H0.6' })]; }
  };

  /* ---------- labels, links, step marks ---------- */
  var ctx = null;
  function textW(s, font) { if (!ctx) ctx = document.createElement('canvas').getContext('2d'); ctx.font = font; return ctx.measureText(s).width; }
  function cssVar(n, d) { var v = getComputedStyle(document.documentElement).getPropertyValue(n); return (v && v.trim()) || d; }
  // Labels are measured in the fonts that the page sets, so after a font change a figure only needs a new drawing.
  // Their size and weight are two numbers of the page too: --dfs (1 is 100%) and --dtw (the weight of a note; a name tag is 200 more).
  function cssNum(n, d) { var v = parseFloat(cssVar(n, '')); return v === v ? v : d; }
  function labelScale() { return cssNum('--dfs', 1); }
  function labelFont() { return Math.min(900, cssNum('--dtw', 400) + 200) + ' ' + (12.5 * labelScale()) + 'px ' + cssVar('--font-diagram', '"Atkinson Hyperlegible Next", system-ui, sans-serif'); }

  // Every text in a figure uses one font: --font-diagram. Also quoted code and prompts.
  // A name tag: paper fill, ink hairline, square-ish corners. tone: plain | accent | quiet | bad | good
  function tag(x, y, s, opts) {
    opts = opts || {};
    var tone = opts.tone || 'plain', f = labelFont(), k = labelScale();
    var w = Math.ceil(textW(s, f)) + 16, h = Math.round(22 * k), ax = opts.anchor === 'start' ? x : opts.anchor === 'end' ? x - w : x - w / 2;
    return g({ class: 'o-tag o-tag--' + tone }, [
      el('rect', { x: ax, y: y - h / 2, width: w, height: h, rx: 5 }),
      el('text', { x: ax + w / 2, y: y + 4.3 * k, 'text-anchor': 'middle' }, [s])
    ]);
  }
  // Plain text on the sheet: for notes that do not name an object. opts: anchor, strong (the current step),
  // code (a quoted line of code or of a prompt: ink colour), caps (a small heading).
  function note(x, y, s, opts) {
    opts = opts || {};
    return el('text', { x: x, y: y, 'text-anchor': opts.anchor || 'start', class: 'o-note' + (opts.strong ? ' o-note--strong' : '') + (opts.code ? ' o-note--code' : '') + (opts.caps ? ' o-note--caps' : '') }, [s]);
  }
  // A step mark: the one saturated colour on the sheet.
  function step(x, y, n, quiet) {
    var k = labelScale();
    return g({ class: 'o-step' + (quiet ? ' o-step--quiet' : '') }, [el('circle', { cx: x, cy: y, r: Math.round(100 * k) / 10 }), el('text', { x: x, y: y + 4.3 * k, 'text-anchor': 'middle' }, [String(n)])]);
  }
  function arrowDefs() {
    return el('defs', {}, [
      el('marker', { id: 'o-head', viewBox: '0 0 10 10', refX: 8.4, refY: 5, markerWidth: 7.5, markerHeight: 7.5, orient: 'auto-start-reverse' }, [el('path', { d: 'M1 1.2 L9 5 L1 8.8 Z', fill: INK, stroke: INK, 'stroke-width': 1, 'stroke-linejoin': 'round' })]),
      el('marker', { id: 'o-head-q', viewBox: '0 0 10 10', refX: 8.4, refY: 5, markerWidth: 7.5, markerHeight: 7.5, orient: 'auto-start-reverse' }, [el('path', { d: 'M1 1.2 L9 5 L1 8.8 Z', fill: 'var(--d-quiet)', stroke: 'var(--d-quiet)', 'stroke-width': 1, 'stroke-linejoin': 'round' })])
    ]);
  }
  // kind: call (solid) | reply (dashed) | ref (dotted, no head). quiet = not part of the current step.
  // A line that turns is one smooth curve, never a corner (owner, 2026-12-24). The inner points pull the curve, so it leaves and
  // arrives in the direction of its first and last segment, and the head points the right way.
  function route(pts) {
    var s = function (p) { return p[0] + ' ' + p[1]; }, n = pts.length, d = 'M' + s(pts[0]), i;
    if (n < 3) return d + ' L' + s(pts[n - 1]);
    if (n === 3) return d + ' Q' + s(pts[1]) + ' ' + s(pts[2]);
    if (n === 4) return d + ' C' + s(pts[1]) + ' ' + s(pts[2]) + ' ' + s(pts[3]);
    for (i = 1; i < n - 2; i++) d += ' Q' + s(pts[i]) + ' ' + s([(pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2]);
    return d + ' Q' + s(pts[n - 2]) + ' ' + s(pts[n - 1]);
  }
  function link(pts, kind, quiet) {
    var c = quiet ? 'var(--d-quiet)' : INK;
    var a = { d: route(pts), fill: 'none', stroke: c, 'stroke-width': SW, 'stroke-linecap': 'round', 'stroke-linejoin': 'round', 'marker-end': 'url(#o-head' + (quiet ? '-q' : '') + ')' };
    if (kind === 'reply') a['stroke-dasharray'] = '5 4.5';
    if (kind === 'ref') { a['stroke-dasharray'] = '1 4.5'; delete a['marker-end']; }
    return el('path', a);
  }
  // Shorten a segment at both ends, so arrows stop short of the objects.
  function trim(p, q, a, b) {
    var dx = q[0] - p[0], dy = q[1] - p[1], L = Math.sqrt(dx * dx + dy * dy);
    return [[p[0] + dx / L * a, p[1] + dy / L * a], [q[0] - dx / L * b, q[1] - dy / L * b]];
  }
  function shift(seg, d) { // move a segment sideways by d px
    var dx = seg[1][0] - seg[0][0], dy = seg[1][1] - seg[0][1], L = Math.sqrt(dx * dx + dy * dy), nx = -dy / L * d, ny = dx / L * d;
    return [[seg[0][0] + nx, seg[0][1] + ny], [seg[1][0] + nx, seg[1][1] + ny]];
  }
  function mid(seg, f) { f = f == null ? 0.5 : f; return [seg[0][0] + (seg[1][0] - seg[0][0]) * f, seg[0][1] + (seg[1][1] - seg[0][1]) * f]; }

  function svg(w, h, title, kids) {
    return el('svg', { viewBox: '0 0 ' + w + ' ' + h, role: 'img', 'aria-label': title, class: 'o-svg' }, [el('title', {}, [title]), arrowDefs()].concat(kids));
  }

  /* ---------- put a figure on the page ----------
     mount(host, draw): host is the .o-sheet element. draw(phone) returns { svg, legend }.
     phone is true when the sheet is narrower than PHONE px. legend is null, or a list of { n, text, on }:
     it becomes a numbered list under the drawing. The figure is drawn again when the sheet crosses PHONE. */
  var PHONE = 560, mounted = [];
  function drawItem(item) {
    var host = item.host, phone = host.clientWidth > 0 && host.clientWidth < PHONE, r = item.draw(phone);
    item.phone = phone;
    host.textContent = ''; host.appendChild(r.svg || r);
    var b = balance(r.svg || r);
    // The check is for the author. It runs at the normal label size: a reader who makes the labels larger moves the margins a little.
    if (b && labelScale() === 1 && Math.abs(b.left - b.right) > 16 && root.console) console.warn('Origin: the figure "' + String((r.svg || r).getAttribute('aria-label')).slice(0, 40) + '…" is off centre. Left margin ' + b.left + ', right margin ' + b.right + '. Move it ' + Math.round(Math.abs(b.left - b.right) / 2) + ' px to the ' + (b.left > b.right ? 'left' : 'right') + '.');
    var next = host.nextElementSibling, old = next && next.classList.contains('o-legend') ? next : null;
    if (old) old.parentNode.removeChild(old);
    if (r.legend) {
      var ol = document.createElement('ol'); ol.className = 'o-legend';
      r.legend.forEach(function (it) {
        var li = document.createElement('li'), i = document.createElement('i');
        if (it.on) li.className = 'is-on';
        i.textContent = it.n; li.appendChild(i); li.appendChild(document.createTextNode(it.text)); ol.appendChild(li);
      });
      host.parentNode.insertBefore(ol, host.nextSibling);
    }
  }
  /* balance(svg): the free space on each side of the drawing, in drawing units: { left, right, top, bottom }.
     The floor grid does not count. A drawing is centred when left and right are equal. The svg must be on the page.
     mount() writes a warning to the console when left and right differ by more than 16. */
  function balance(svg) {
    if (!svg || !svg.viewBox || !svg.getBoundingClientRect) return null;
    var vb = svg.viewBox.baseVal, r = svg.getBoundingClientRect();
    if (!vb || !vb.width || !r.width) return null;
    var k = vb.width / r.width, x1 = Infinity, x2 = -Infinity, y1 = Infinity, y2 = -Infinity;
    Array.prototype.forEach.call(svg.children, function (c) {
      var t = c.tagName.toLowerCase();
      if (t === 'title' || t === 'defs' || c.hasAttribute('data-ground')) return;
      var q = c.getBoundingClientRect();
      if (!q.width && !q.height) return;
      x1 = Math.min(x1, (q.left - r.left) * k); x2 = Math.max(x2, (q.right - r.left) * k);
      y1 = Math.min(y1, (q.top - r.top) * k); y2 = Math.max(y2, (q.bottom - r.top) * k);
    });
    if (x1 > x2) return null;
    return { left: Math.round(x1), right: Math.round(vb.width - x2), top: Math.round(y1), bottom: Math.round(vb.height - y2) };
  }
  function mount(host, draw) {
    var item = { host: host, draw: draw, phone: null };
    mounted.push(item); drawItem(item);
    if (root.ResizeObserver) new ResizeObserver(function () { var p = host.clientWidth < PHONE; if (p !== item.phone) drawItem(item); }).observe(host);
  }
  function redraw() { mounted.forEach(drawItem); }   // call it after a font change

  root.Origin = { mount: mount, redraw: redraw, balance: balance, PHONE: PHONE, el: el, g: g, svg: svg, node: node, floor: floor, box: box, cyl: cyl, person: person, doc: doc, chip: chip,
    character: character, badge: badge, fBox: fBox, fCyl: fCyl, fPerson: fPerson, fDoc: fDoc, fChip: fChip, glyphs: glyphs, tag: tag, note: note, step: step, link: link, trim: trim, shift: shift, mid: mid, textW: textW, mat: mat, cssVar: cssVar, INK: INK, SW: SW };
})(window);
