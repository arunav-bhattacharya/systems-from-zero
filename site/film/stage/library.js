/* iso-objects 830e7c3ac513: a copy from the store (iso.py pull). Change it in the store, not here. */
/* ---- Isometric Lesson Diagrams · object library ----
   Real things drawn on the same floor grid, so a picture reads at a glance and stays in memory:
   a person looks like a person, a stack of pages like documents, a model like a chip.
   Load after the core bundle. Every object takes {x, y} = the top-face centre of its outline (a grid node),
   exactly like Block, so geo.<name>(x, y) gives the outline for Connect and geo.under.
   Look here before you draw a new thing; add what is missing, with an outline and a catalog entry. */
(function () {
  'use strict';
  var PRO = window.PRO, D = window.IsoDiagram, G = D.geo, MATS = D.materialStops;
  var INK = '#52618A', TXT = '#24314F', SHADOW = '#1B2B4D';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = PRO.poly;
  // (x, y) moved u px along U (down-right), v px along V (up-right), z px up. u and v are horizontal projections.
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var PAPER = { top: '#FFFFFF', side: '#D9DFEA' };
  var WOOD = { top: '#EAD9C0', side: '#D3B68F' };
  var DARK = { top: '#4C5A78', side: '#36425C' };

  function fills(mat) {
    if (typeof mat === 'string' && NAMED[mat]) mat = NAMED[mat];
    if (mat && typeof mat === 'object') return { top: mat.top, side: mat.side || mat.top, round: mat.round || mat.side || mat.top };
    if (MATS[mat]) return { top: 'url(#ido-' + mat + '-top)', side: 'url(#ido-' + mat + '-side)', round: 'url(#ido-' + mat + '-round)' };
    return { top: mat, side: mat, round: mat };
  }
  // Face transforms: draw flat things in local coordinates, the system maps them onto the face.
  //   top face of a prism at (x, y):  local (a, b) = a along U, b along V
  //   left face (front, along U):     local (a, z) = a along U, z down from the top edge
  //   right face (along V):           local (b, z)
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onRight = function (x, y, hu) { return 'matrix(1 -.5 0 1 ' + n(x + hu) + ' ' + n(y + hu / 2) + ')'; };
  var NS = ' vector-effect="non-scaling-stroke"';

  // The colours of a material for shapes.js: { t top, l front, r side }. mat: a name of D.materialStops, { top, side }, or one colour.
  // names that a page can give for a colour, next to the materials: calm tones, not the loud ones of CSS
  var NAMED = { teal: '#7FB0AC', navy: '#5A6B8C', red: '#CF8376', pink: '#D9A3B0', brown: '#A98A6C', grey: '#B4BECE', gray: '#B4BECE', white: '#F1F4F9', black: '#4A5670', sand: '#E3CDA8', olive: '#A3AD7C' };
  function toned(mat) {
    if (typeof mat === 'string' && NAMED[mat]) mat = NAMED[mat];
    var m = MATS[mat]; if (m) return { t: m[0], l: m[2], r: m[3] };
    var top = mat && typeof mat === 'object' ? mat.top : mat, sd = mat && typeof mat === 'object' && mat.side || top, hexed = /^#([0-9a-f]{3}|[0-9a-f]{6})$/i, u = /^url\(#ido-(\w+)-/.exec(top || '');
    if (u && MATS[u[1]]) return toned(u[1]);
    // a word that is no material and no colour of CSS: a pale block and a warning, not a black one
    if (typeof top === 'string' && /^[a-z]+$/i.test(top) && !(window.CSS && CSS.supports && CSS.supports('color', top))) { if (!toned[top]) { toned[top] = 1; console.warn('iso-objects: there is no material "' + top + '". Use a colour, { top, side } or one of: ' + Object.keys(MATS).join(', ')); } return toned('slab'); }
    if (!hexed.test(top)) return { t: top || '#E6EBF2', l: sd || top || '#C7D0DE', r: sd || top || '#A9B4C8' };
    if (!hexed.test(sd)) sd = top;
    return { t: top, l: sd === top ? PRO.mix(sd, '#2B3A5C', .12) : sd, r: PRO.mix(sd, '#2B3A5C', sd === top ? .26 : .17) };
  }
  // A block with round corners: top-face centre (x, y), half extents hu along U and hv along V, height h.
  // o: shadow (false: none), R (the radius of its corners). Older calls also pass sw, sdy and sop: they have no effect now.
  function prism(x, y, hu, hv, h, mat, o) { o = o || {}; return (o.shadow === false ? '' : PRO.shade(x, y + h, -hu, hu, -hv, hv, 0, .3)) + PRO.box(x, y + h, -hu, hu, -hv, hv, 0, h, toned(mat), o.R === undefined ? {} : { R: o.R }); }
  // An upright cylinder: top ellipse centre (x, y), radius rx, height h. o.in: the colour of what is in it.
  function cyl(x, y, rx, h, mat, o) { o = o || {}; return (o.shadow ? PRO.shade(x, y + h, -rx * .64, rx * .64, -rx * .64, rx * .64, 0, .3) : '') + PRO.cyl(x, y + h, 0, 0, rx / 1.4142, 0, h, toned(mat), o.in ? { in: o.in } : {}); }
  // The green floor ring that marks an active object (same look as Block's highlight).
  function ring(x, fy, hu, hv) { return PRO.mark(x, fy, hu, hv); }
  // An outline part for an upright drum (a cyl() or a Cylinder) of radius r whose top ellipse centre is z px under the
  // outline top, h high, u and v off the centre: the prism whose silhouette touches the drum's ellipses along the slope
  // of the links, so a link along U or V meets the part exactly where it meets the drawn drum, or a little before.
  function drum(u, v, z, r, h) { var e = r * (Math.SQRT1_2 - .5); return { u: u, v: v, z: z - e, hu: r / 2, hv: r / 2, t: h + 2 * e }; }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }

  /* ---------- Shared parts of the drawings (also for the things files) ---------- */
  // a soft round shadow on the floor under a round or a narrow thing
  PRO.pool = function (x, y, rx, k) { var g = PRO.def('radialGradient', '><stop offset="0" stop-color="#1B2B4D" stop-opacity="' + (k || .34) + '"/><stop offset=".55" stop-color="#1B2B4D" stop-opacity="' + n((k || .34) * .62) + '"/><stop offset="1" stop-color="#1B2B4D" stop-opacity="0"/>'); return '<defs>' + g.d + '</defs><ellipse class="iso-shadow" cx="' + n(x + 1.6) + '" cy="' + n(y + 1.2) + '" rx="' + n(rx * 1.2) + '" ry="' + n(rx * .6) + '" fill="url(#' + g.id + ')" filter="url(#soft2)"/>'; };
  // a flat plate with round corners and a line in the darker tone of its fill
  PRO.rr = function (a, z, w, h, f, R, sw) { return '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(R === undefined ? Math.min(1.8, Math.min(w, h) * .3) : R) + '" fill="' + f + '"' + (sw === 0 ? '' : PRO.line(f, sw || .7)) + '/>'; };
  // a round bar along a path: a darker line, the colour, a light on it
  PRO.rod = function (d, w, c) { return PRO.stroke(d, PRO.tone(c), w + 1.3) + PRO.stroke(d, c, w) + '<g transform="translate(' + n(-w * .16) + ' ' + n(-w * .16) + ')">' + PRO.stroke(d, PRO.mix(c, '#FFFFFF', .6), Math.max(.5, w * .26), .75) + '</g>'; };
  // an open place in a front face, d deep: the back, the wall at one side, the floor. In the space of the face; m -1: on the right face
  PRO.WOODHOLE = { b: '#927B63', s: '#7F6A54', f: '#C2A98A' }; PRO.DARKHOLE = { b: '#55637F', s: '#46536E', f: '#8592AA' };
  PRO.hole = function (a, z, w, h, d, c, o) {
    o = o || {}; c = c || PRO.WOODHOLE; var R = o.R || 1.5, b = z + h, s = '';
    if (o.m === -1) return '<g transform="scale(-1 1)">' + PRO.hole(-a - w, z, w, h, d, c, { R: R, line: o.line, lw: o.lw }) + '</g>';
    s = '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + R + '" fill="' + c.b + '"/><path d="M' + n(a) + ',' + n(z + R) + ' Q' + n(a) + ',' + n(z) + ' ' + n(a + R) + ',' + n(z) + ' H' + n(a + d) + ' V' + n(b - d) + ' L' + n(a + R * .3) + ',' + n(b - R * .3) + ' Q' + n(a) + ',' + n(b - R * .6) + ' ' + n(a) + ',' + n(b - R) + ' Z" fill="' + c.s + '"/>';
    s += '<path d="M' + n(a + R * .3) + ',' + n(b - R * .3) + ' L' + n(a + d) + ',' + n(b - d) + ' H' + n(a + w) + ' V' + n(b - R) + ' Q' + n(a + w) + ',' + n(b) + ' ' + n(a + w - R) + ',' + n(b) + ' H' + n(a + R) + ' Z" fill="' + c.f + '"/><path d="M' + n(a + d) + ',' + n(z + .4) + ' H' + n(a + w - .4) + ' V' + n(z + 2.4) + ' H' + n(a + d) + ' Z" fill="#1B2B4D" fill-opacity=".12"/>';
    return s + '<rect x="' + n(a) + '" y="' + n(z) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + R + '" fill="none" stroke="' + (o.line || PRO.mix(c.s, '#2B3A5C', .3)) + '" stroke-width="' + (o.lw || .8) + '"/>';
  };
  // an upright disc, t thick, its middle at (0, 0) in the space of a front face; m -1: in the space of a right face. c: { f front, s side }
  PRO.disc = function (r, t, c, m) {
    var k = r * .7071, g = PRO.across([[0, c.s], [.6, PRO.mix(c.s, '#FFFFFF', .3)], [1, PRO.mix(c.s, '#2B3A5C', .16)]]), A = ' A' + n(r) + ',' + n(r) + ' 0 0 1 ', s = '<defs>' + g.d + '</defs><path d="M' + n(-k) + ',' + n(-k) + ' l' + t + ',' + (-t) + A + n(k + t) + ',' + n(k - t) + ' l' + (-t) + ',' + t + A + n(-k) + ',' + n(-k) + ' Z" fill="url(#' + g.id + ')"' + PRO.line(c.s, 1) + '/><circle r="' + n(r) + '" fill="' + c.f + '"' + PRO.line(c.s, .6) + '/>';
    return m === -1 ? '<g transform="scale(-1 1)">' + s + '</g>' : s;
  };
  // a star with round points, r: its radius
  PRO.star = function (x, y, r, f) { var p = [], i, t, q; for (i = 0; i < 10; i++) { q = i % 2 ? r * .48 : r; t = -Math.PI / 2 + i * Math.PI / 5; p.push([x + q * Math.cos(t), y + q * Math.sin(t)]); } return '<path d="' + PRO.poly(p) + '" fill="' + (f || '#EBC063') + '"' + PRO.line(f || '#EBC063', .8) + ' stroke-linejoin="round"/>'; };
  // something that lies on a D.Person, in the space of the figure (feet at 0,0; head at -80; it looks to the right)
  PRO.onPerson = function (o, s) { return '<g transform="translate(' + n(o.x) + ' ' + n(o.y + 40) + ') scale(' + (o.face === 'left' ? -.74 : .74) + ' .74)">' + s + '</g>'; };
  var STEEL = { top: '#DDE4EE', side: '#A9B4C8' };

  /* ---------- People ---------- */
  var ROLES = {
    person: { shirt: 'blue', legs: '#585e72', hair: '#3A2F2B', skin: 'mid' },
    customer: { shirt: 'orange', legs: '#585e72', hair: '#3A2F2B', skin: 'mid', hold: 'phone', cut: 'curly', wears: 'shirt' },
    student: { shirt: 'blue', legs: '#474d66', hair: '#2B2523', skin: 'light', hat: 'grad', hold: 'book', wears: 'hoodie' },
    librarian: { shirt: 'green', legs: '#6b5a4a', hair: '#9aa0aa', skin: 'deep', glasses: true, bun: true, hold: 'books', wears: 'cardigan' },
    engineer: { shirt: 'purple', legs: '#3f4456', hair: '#1f1a17', skin: 'dark', hold: 'laptop', cut: 'crop', wears: 'hoodie' },
    agent: { shirt: 'yellow', legs: '#4f5568', hair: '#593A26', skin: 'light', headset: true, wears: 'shirt' },
    teacher: { shirt: 'purple', legs: '#4a4f62', hair: '#694A34', skin: 'deep', glasses: true, hold: 'book', wears: 'blazer' },
    bot: { shirt: { top: '#eef1f5', side: '#c9d0da', round: '#d9dfe7' }, legs: '#7d8597', robot: true }
  };
  var SKIN = { light: ['#E6BD9E', '#CDA083'], mid: ['#C99B7C', '#B08262'], deep: ['#A3775A', '#8C6248'], dark: ['#7A5238', '#5F3E2A'] };
  // Person: a standing adult. Outline {x, y, a: 20, t: 40}; feet at y + 40.
  // o: role (customer | student | librarian | engineer | agent | teacher | bot | person), face 'left' | 'right',
  //    shirt (a material or a colour), skin (light | mid | deep | dark), hair (its colour), cut (short | crop | curly | afro | bob | long | pony | bun | bald), legs,
  //    wears (jumper | shirt | hoodie | blazer | cardigan | tee | dress), tie (with a blazer), shoes (dark | white), glasses (true | 'sun'), patch (over one eye), bun, headset, hat (chef | cap | helmet | nurse | top | crown | knit | pirate | straw | party | grad) and hatC (its colour), beard,
  //    mood (gentle | happy | sad | wow; sad: true is the same as 'sad'), child (true: a child of about ten years),
  //    apron and scarf (true or a colour), coat (a white coat), sit (true: the person sits, on a seat 17 px over the floor that you draw first), long (long hair),
  //    hold (phone | book | books | laptop | none), pose (stand | carry | phone | type | hold | walk | raise | throw: what the far arm does), thing (an SVG string in the hand), on and behind (an SVG string in front of the person, or behind), highlight, enter, dim.
  function Person(o) {
    o = o || {}; var r = Object.assign({}, ROLES[o.role] || ROLES.person); Object.keys(o).forEach(function (k) { if (o[k] != null) r[k] = o[k]; });
    var c = toned(r.shirt), sk = SKIN[r.skin] || (/^#/.test(r.skin) ? [r.skin, PRO.mix(r.skin, '#5A3A2A', .22)] : SKIN.mid), hold = r.hold && r.hold !== 'none' ? r.hold : null, s = r.highlight ? ring(o.x, o.y + 40, 22, 22) : '';
    var deep = function (q) { return PRO.far(q) < 26 ? PRO.mix(q, '#2B3A5C', .16) : PRO.mix(q, '#2B3A5C', .06); }, thing = r.thing || (hold && hold !== 'phone' ? PRO.held(hold) : '');
    // a white shirt stays white; a shirt of a pale material takes the colour of its side, so that it is clear against the page
    var white = PRO.far(c.t) < 12 && PRO.far(c.l) < 22, top = white ? '#E4EAF3' : deep(c.l), low = white ? '#B9C5D8' : PRO.mix(deep(c.r), '#1F2A44', .08), legs = r.legs || '#36425C';
    var fig = r.robot ? PRO.K.Robot(0, 0, { top: white ? '#C9D3E6' : c.l, eyes: r.eyes, light: r.light, thing: thing }) :
      PRO.K.Figure(0, 0, { top: top, topD: low, pants: legs, pantsD: PRO.mix(legs, '#1B2438', .3), skin: sk[0], skinD: sk[1], hair: r.hair, bun: r.bun, long: r.long, cut: r.cut, wears: r.wears, tie: r.tie, shoes: r.shoes, beard: r.beard, glasses: r.glasses, headset: r.headset, hat: r.hat, hatC: r.hatC, apron: r.apron, mood: r.mood || (r.sad ? 'sad' : ''), child: r.child, patch: r.patch, hatS: r.hatS, on: r.on, behind: r.behind, scarf: r.scarf, coat: r.coat, badge: r.badge, steth: r.steth, shorts: r.shorts, sit: r.sit ? 'legs' : 0, over: r.over, thing: thing, pose: r.pose || (hold === 'phone' ? 'phone' : thing ? 'carry' : 'stand') });
    s += '<g transform="translate(' + n(o.x) + ' ' + n(o.y + 40) + ') scale(' + (r.face === 'left' ? -.74 : .74) + ' .74)' + (r.sit ? ' translate(0 14)' : '') + '">' + fig + '</g>';
    return wrapG('ido-person', s, o);
  }

  /* ---------- Things ---------- */
  // Docs: a stack of pages on a folder. Outline {a: 30, t: 16}. o.count adds a small "× n" tab.
  function Docs(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += ring(x, y + 16, 22, 22);
    s += prism(x, y + 9, 15, 12, 6, 'purple');
    for (var i = 0; i < 3; i++) s += prism(x - 2 + i * 1.6, y + 6.6 - i * 2.4, 12.6, 9.6, 2.2, PAPER, { shadow: false });
    var tx = x + 1.2, ty = y + 1.8;
    s += '<g transform="' + onTop(tx, ty) + '">' +
      '<rect x="-9" y="5" width="9" height="1.8" rx=".9" fill="#B59EDC"/>' +
      [1.6, -1.8, -5.2].map(function (b, k) { return '<rect x="-9" y="' + n(b) + '" width="' + [17, 14, 16][k] + '" height="1.5" rx=".75" fill="#A9B4C8"/>'; }).join('') + '</g>';
    if (o.count) { var c = Q(x, y + 9, 15, 0, -3); s += '<g transform="translate(' + n(c[0] + 3) + ' ' + n(c[1]) + ')"><rect x="-1" y="-7" width="' + n(15 + String(o.count).length * 7) + '" height="13" rx="6.5" fill="' + TXT + '"/><text x="' + n(6.5 + String(o.count).length * 3.5) + '" y="3" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="#FFFFFF">×' + esc(o.count) + '</text></g>'; }
    return wrapG('ido-docs', s, o);
  }
  // Shelf: a bookcase full of books (a handbook, a library, a knowledge base). Outline {a: 34, t: 50}.
  function Shelf(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 17, hv = 8, h = 50, s = '';
    if (o.highlight) s += ring(x, y + h, 26, 18);
    s += prism(x, y, hu, hv, h, WOOD);
    var COL = ['#AAC5E7', '#EDB689', '#CABBE3', '#B6D6A5', '#F2CE8F', '#E3A59D', '#9fc4c9'], g = '', k = 0;
    [5, 27].forEach(function (z) {
      g += PRO.hole(-13.4, z, 26.8, 18, 4);
      for (var a = -10.4; a < 9.6; k++) { var w = 2.7 + (k * 7 % 5) * .3, ht = 14 - (k * 3 % 4) * 1.1, c = COL[k % 7]; g += PRO.rr(a, z + 16.6 - ht, w, ht, c, .8, .6) + '<path d="M' + n(a + .7) + ',' + n(z + 19.4 - ht) + ' h' + n(w - 1.4) + '" stroke="#fff" stroke-opacity=".7" stroke-width=".9"/>'; a += w + .35; }
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-shelf', s, o);
  }
  // Model: an AI model as a chip with a small neural network printed on top. Outline {a: 38, t: 14}.
  // o.mat colours the printed plate (blue = normal, orange = guessing); o.label prints a word on the plate.
  function Model(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 19, h = 9, s = '';
    if (o.highlight) s += ring(x, y + h + 5, 28, 28);
    var pins = ''; for (var i = -12; i <= 12; i += 6) pins += PRO.rr(i - 1.4, h - 1, 2.8, 5, '#D9DFEA', .9, .6);
    s += PRO.shade(x, y + h + 3, -hu, hu, -hu, hu, 0, .34) + '<g transform="' + onLeft(x, y, hu) + '">' + pins + '</g><g transform="' + onRight(x, y, hu) + '">' + pins + '</g>';
    s += prism(x, y, hu, hu, h, { top: '#5A6884', side: '#46536E' }, { shadow: false });
    var plate = toned(o.mat || 'blue').t;
    s += '<path d="' + PRO.ringD(x, y, -14, 14, -14, 14, 3.4, 0) + '" fill="' + plate + '"' + PRO.line(plate, .7) + '/>';
    var Lr = [[-8.5, [-6, 0, 6]], [0, [-8, -2.7, 2.7, 8]], [8.5, [-6, 0, 6]]], net = '', ln = PRO.tone(plate);
    for (i = 0; i < 2; i++) Lr[i][1].forEach(function (b1) { Lr[i + 1][1].forEach(function (b2) { net += 'M' + Lr[i][0] + ',' + b1 + ' L' + Lr[i + 1][0] + ',' + b2 + ' '; }); });
    net = '<path d="' + net + '" stroke="' + ln + '" stroke-opacity=".55" stroke-width=".5"/>';
    Lr.forEach(function (L) { L[1].forEach(function (b) { net += '<circle cx="' + L[0] + '" cy="' + b + '" r="1.9" fill="#FFFFFF" stroke="' + ln + '" stroke-width=".6"/>'; }); });
    s += '<g transform="' + onTop(x, y) + '">' + net + '</g>';
    if (o.glow) s += '<path d="' + PRO.ringD(x, y, -14, 14, -14, 14, 3.4, 0) + '" fill="#fff" opacity=".25" filter="url(#ido-blur-sm)"/>';
    return wrapG('ido-model', s, o);
  }
  // App: your code, a service block with </> on top. Outline {a: 40, t: 30}.
  function App(o) {
    o = o || {}; var a = o.a || 40, t = o.t || 30, hu = a / 2, f = hu - PRO.rad(-hu, hu, -hu, hu) - .6, m = Math.min(5, t * .17), z = t / 2, c = toned(o.mat || 'blue');
    var s = D.Block({ x: o.x, y: o.y, a: a, t: t, mat: o.mat || 'blue', icon: false, label: '', highlight: o.highlight });
    s += '<path d="' + PRO.ringD(o.x, o.y, -hu + 5, hu - 5, -hu + 5, hu - 5, 4, 0) + '" fill="#fff" fill-opacity=".34" stroke="' + PRO.tone(c.l) + '" stroke-opacity=".3" stroke-width=".7"/>';
    // the code on a small screen on the front, three air slots on the side
    s += '<g transform="' + onLeft(o.x, o.y, hu) + '">' + PRO.rr(-f, m, 2 * f, t - 2 * m, '#F8FAFD', 2.2, .8) + PRO.stroke('M-4.6,' + n(z - 4.4) + ' L-9,' + n(z) + ' L-4.6,' + n(z + 4.4) + ' M4.6,' + n(z - 4.4) + ' L9,' + n(z) + ' L4.6,' + n(z + 4.4) + ' M2,' + n(z - 5.6) + ' L-2,' + n(z + 5.6), PRO.mix(PRO.tone(c.r), c.r, .3), 1.9) + '</g>';
    s += '<g transform="' + onRight(o.x, o.y, hu) + '">' + PRO.stroke('M-6,' + n(t - m - 7) + ' H6 M-6,' + n(t - m - 4) + ' H6 M-6,' + n(t - m - 1) + ' H6', PRO.tone(c.r), 1, .55) + '</g>';
    return wrapG('ido-app', s, o);
  }
  // Chunker: a cutting machine; the page on top is already split into pieces. Outline {a: 36, t: 26}.
  function Chunker(o) {
    o = o || {}; var x = o.x, y = o.y;
    var s = D.Block({ x: x, y: y, a: 36, t: 26, mat: o.mat || 'green', icon: false, label: '', highlight: o.highlight });
    // three cut pieces of one page, lying apart on top
    [-9.6, 0, 9.6].forEach(function (u) { var c = Q(x, y - 2, u, 0); s += PRO.shade(x, y, u - 3.6, u + 3.6, -11, 11, 0, .16) + prism(c[0], c[1], 3.6, 11, 1.8, PAPER, { shadow: false }) + '<g transform="' + onTop(c[0], c[1]) + '"><rect x="-2" y="-7.4" width="1.2" height="14" rx=".6" fill="#A9B4C8"/><rect x=".8" y="-7.4" width="1.2" height="10" rx=".6" fill="#A9B4C8"/></g>'; });
    // scissors on a white plate on the front face
    var bl = '<path d="M-3.6,-3.4 L9.6,3.2 Q10.4,4 9,4 Q2.6,3.6 -4.4,-1.6 Z" fill="#C3CCDB" stroke="#7D8CA8" stroke-width=".6" stroke-linejoin="round"/>', ey = PRO.stroke('M-3.6,-4.4 a2.7,2.7 0 1 0 -5.4,0 a2.7,2.7 0 1 0 5.4,0', '#4F7FA8', 2.4) + PRO.stroke('M-3.6,-4.4 a2.7,2.7 0 1 0 -5.4,0 a2.7,2.7 0 1 0 5.4,0', '#7FA6CC', 1.5);
    s += '<g transform="' + onLeft(x, y, 18) + '">' + PRO.rr(-11.4, 4.2, 22.8, 17.6, '#F8FAFD', 2.2, .8) + '<g transform="translate(-.4 13) scale(.92)"><g transform="scale(1 -1)">' + bl + ey + '</g>' + bl + ey + '<circle cx=".6" cy="0" r=".9" fill="#5A6884"/></g></g>';
    return wrapG('ido-chunker', s, o);
  }
  // Embedder: text goes in, numbers come out; a block with a small bar chart of the vector on top. Outline {a: 38, t: 28}.
  // o: values (the six bars, 0 to 16), mat, highlight, enter, dim.
  function Embedder(o) {
    o = o || {}; var x = o.x, y = o.y;
    var s = D.Block({ x: x, y: y, a: 38, t: 28, mat: o.mat || 'green', icon: false, label: '', highlight: o.highlight });
    var H = o.values || [7, 14, 5, 11, 16, 9], COL = ['#CABBE3', '#B59EDC', '#CABBE3', '#B59EDC', '#9B82C9', '#CABBE3'];
    s += '<path d="' + PRO.ringD(x, y, -14.6, 14.6, -7, 7, 3, 0) + '" fill="#fff" fill-opacity=".5"/>';
    H.forEach(function (h, i) { var c = Q(x, y, -12 + i * 4.8, 0); s += prism(c[0], c[1] - h, 1.8, 3.6, h, { top: PRO.mix(COL[i % 6], '#FFFFFF', .35), side: COL[i % 6] }, { shadow: false }); });
    // a list of numbers on a white plate on the front face
    s += '<g transform="' + onLeft(x, y, 19) + '">' + PRO.rr(-12, 6, 24, 16, '#F8FAFD', 2.2, .8) + PRO.stroke('M-6.6,9.6 H-9 V18.4 H-6.6 M6.6,9.6 H9 V18.4 H6.6', '#6B5A92', 1.3) + [-4.4, 0, 4.4].map(function (a, i) { return '<rect x="' + (a - 1.3) + '" y="' + [12.4, 11, 13.6][i] + '" width="2.6" height="' + [3.6, 6.2, 2.2][i] + '" rx="1" fill="' + COL[[0, 4, 1][i]] + '"/>'; }).join('') + '</g>';
    return wrapG('ido-embedder', s, o);
  }
  // VectorDB: a store whose top shows chunks as points; close points are close in meaning. Outline geo.vdb(x, y): the drum.
  // o: hit (true: one point is found), highlight, enter, dim.
  function VectorDB(o) {
    o = o || {}; var x = o.x, y = o.y, s = '';
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 46) + '" rx="56" ry="26"');
    s += PRO.pool(x + 1, y + 43, 42, .4) + PRO.cyl(x, y + 42, 0, 0, 28, 0, 42, toned('store'));
    [14, 28].forEach(function (z) { var d = 'M' + P([x - 39, y + z + 1]) + ' A39.6,19.8 0 0 0 ' + P([x + 39, y + z + 1]); s += PRO.stroke(d, '#7C6C9C', .8, .5) + '<g transform="translate(0 1)">' + PRO.stroke(d, '#FFFFFF', .7, .5) + '</g>'; });
    var dots = [[-12, -4, '#EDB689'], [-9, -8, '#EDB689'], [-14, -9, '#EDB689'], [6, 9, '#A6D097'], [10, 6, '#A6D097'], [9, 11, '#A6D097'], [12, -7, '#AAC5E7'], [8, -11, '#AAC5E7'], [-2, 13, '#CABBE3'], [2, -2, '#CABBE3']];
    s += '<g transform="' + onTop(x, y) + '">' + dots.map(function (d) { var on = o.hit && o.hit.indexOf(d[2]) >= 0; return '<circle cx="' + d[0] + '" cy="' + d[1] + '" r="' + (on ? 2.9 : 2.2) + '" fill="' + d[2] + '" stroke="' + PRO.tone(d[2]) + '" stroke-width="' + (on ? 1 : .6) + '"/>'; }).join('') + '</g>';
    return wrapG('ido-vdb', s, o);
  }
  // Globe: the public web, everything a model read in training. Outline geo.dot(x, y, 24).
  function Globe(o) {
    o = o || {}; var x = o.x, y = o.y + 6, r = 22, s = '', g = PRO.rg(x - 7, y - 8, 34, [[0, '#F0F8FD'], [.5, '#BFDDF0'], [1, '#86B0D1']]);
    if (o.highlight) s += PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y + 34) + '" rx="34" ry="16"');
    s += cyl(x, y + 26, 12, 4, WOOD, { shadow: true }) + PRO.rod('M' + P([x, y + 25.4]) + ' V' + n(y + r + 1), 2.4, '#D3B68F');
    // the ring that holds the ball
    s += PRO.rod('M' + P([x + 8, y - 22.6]) + ' A24,24 0 0 1 ' + P([x - 1, y + 24]), 1.7, '#D9B57A');
    s += '<defs>' + g.d + '</defs><circle cx="' + n(x) + '" cy="' + n(y) + '" r="' + r + '" fill="url(#' + g.id + ')" stroke="#6A8FB0" stroke-width=".9"/>';
    s += '<g transform="translate(' + P([x, y]) + ')" fill="none" stroke="#fff" stroke-opacity=".75" stroke-width=".7"><path d="M-20.5,-6.7 A21.6,6.6 18 0 0 20.5,6.7 M-13.3,-17.4 Q1.7,-5.1 20.9,-6.2 M-20.9,6.2 Q-6,18.4 13.3,17.4 M6.7,-20.5 A9.4,21.6 18 0 0 -6.7,20.5 A9.4,21.6 18 0 0 6.7,-20.5 M6.7,-20.5 L-6.7,20.5"/></g>';
    s += '<g transform="translate(' + P([x, y]) + ')" fill="#B2D2A2" stroke="#7FA38A" stroke-width=".7" stroke-linejoin="round"><path d="M-17.4,-8.6 Q-15.6,-14 -10.6,-16.4 Q-6.6,-17.4 -3.6,-15.8 Q-1.6,-14 -3.8,-12 Q-6.4,-11.4 -6.2,-8.6 Q-6.6,-5.4 -9.8,-5.4 Q-11.4,-2.2 -13.8,-3.6 Q-15.4,-6.6 -17.4,-8.6 Z"/><path d="M-9.8,1.4 Q-6.4,-.4 -3.6,2 Q-1,3.4 -2,6.8 Q-3.8,9.4 -4.2,12.8 Q-6,16 -7.4,13.4 Q-7.4,9.6 -9.6,7.4 Q-11.8,4 -9.8,1.4 Z"/><path d="M4.8,-11.8 Q9,-15 13,-12.4 Q17.6,-9.4 18.8,-4.4 Q18.6,-1.4 15.6,-2.4 Q14,.6 15,4 Q14,9.4 10.8,9.6 Q8.6,7.4 9,3.6 Q5.4,2.2 5,-1.6 Q6.8,-4.6 5.4,-7.4 Q3.6,-9.6 4.8,-11.8 Z"/></g><path d="M' + P([x - 16.4, y - 7]) + ' A18,18 0 0 1 ' + P([x - 6, y - 17]) + '" fill="none" stroke="#fff" stroke-opacity=".7" stroke-width="1.6" stroke-linecap="round"/>';
    return wrapG('ido-globe', s, o);
  }
  // Hourglass: something that takes a long time (training, a batch job). Outline {a: 16, t: 40}.
  // o: fill (0 to 1: the sand that is still at the top, 0.6), highlight, enter, dim.
  function Hourglass(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', top = y - 4, bot = y + 34, mid = y + 16, f = o.fill == null ? 0.6 : o.fill, id = PRO.newId(), W = '#D3B68F';
    if (o.highlight) s += ring(x, bot + 4, 20, 20);
    s += cyl(x, bot, 14, 4, WOOD, { shadow: true });
    var g = 'M' + P([x - 10, y + .6]) + ' C' + P([x - 10.4, y + 10]) + ' ' + P([x - 1.7, mid - 4.6]) + ' ' + P([x - 1.7, mid]) + ' C' + P([x - 1.7, mid + 4.6]) + ' ' + P([x - 10.4, bot - 10]) + ' ' + P([x - 10, bot]) + ' A10,4.6 0 0 0 ' + P([x + 10, bot]) + ' C' + P([x + 10.4, bot - 10]) + ' ' + P([x + 1.7, mid + 4.6]) + ' ' + P([x + 1.7, mid]) + ' C' + P([x + 1.7, mid - 4.6]) + ' ' + P([x + 10.4, y + 10]) + ' ' + P([x + 10, y + .6]) + ' Z', L = y + 2 + 13 * f;
    s += '<defs><clipPath id="' + id + '"><path d="' + g + '"/></clipPath></defs><path d="' + g + '" fill="#E6F0F8"/><g clip-path="url(#' + id + ')">';
    if (f < 1) s += '<path d="M' + P([x - 12, L]) + ' Q' + P([x, L + 4.4]) + ' ' + P([x + 12, L]) + ' V' + n(mid) + ' H' + n(x - 12) + ' Z" fill="#EBC47F"/><ellipse cx="' + n(x) + '" cy="' + n(L) + '" rx="' + n(10.4 * (1 - f * .72)) + '" ry="' + n(3.6 * (1 - f * .72)) + '" fill="#F6DDA8"/><path d="M' + P([x, mid - 1]) + ' V' + n(bot) + '" stroke="#EBC47F" stroke-width="1.1"/>';
    if (f > 0) s += '<path d="M' + P([x - 11, bot + 5]) + ' V' + n(bot - 1.6 * f) + ' Q' + P([x - 3, bot - 2 * f]) + ' ' + P([x, bot - 13 * f]) + ' Q' + P([x + 3, bot - 2 * f]) + ' ' + P([x + 11, bot - 1.6 * f]) + ' V' + n(bot + 5) + ' Z" fill="#EBC47F"/>';
    s += '<path d="M' + P([x + 7.6, y]) + ' C' + P([x + 8, y + 9]) + ' ' + P([x + 1, mid - 5]) + ' ' + P([x + 1.7, mid]) + ' H' + n(x + 12) + ' V' + n(y) + ' Z M' + P([x + 1.7, mid]) + ' C' + P([x + 1, mid + 5]) + ' ' + P([x + 8, bot - 9]) + ' ' + P([x + 7.6, bot + 4]) + ' H' + n(x + 12) + ' V' + n(mid) + ' Z" fill="#6E86AB" fill-opacity=".16"/></g>';
    s += '<path d="' + g + '" fill="none" stroke="#8FA6C4" stroke-width="1" stroke-linejoin="round"/>' + PRO.stroke('M' + P([x - 7.6, y + 4]) + ' Q' + P([x - 7.2, y + 7]) + ' ' + P([x - 5.2, y + 9.4]) + ' M' + P([x - 7.8, bot - 2]) + ' Q' + P([x - 7.6, bot - 6]) + ' ' + P([x - 5.6, bot - 9]), '#FFFFFF', 1.3, .9);
    s += PRO.rod('M' + P([x - 12.4, y + 1]) + ' V' + n(bot + .8), 1.9, W) + PRO.rod('M' + P([x + 12.4, y + 1]) + ' V' + n(bot + .8), 1.9, W);
    s += cyl(x, top, 14, 4, WOOD);
    return wrapG('ido-hourglass', s, o);
  }

  /* ---------- Tools and checks ---------- */
  // Tool: a function your code runs when the model asks for it; a small toolbox with a handle, a wrench on the
  // front face and a name tag on the side. Outline {a: 30, t: 18}. o: mat (default green: a worker), highlight, dim, enter.
  function Tool(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, h = 18, F = y + h, s = '', c = toned(o.mat || 'green'), dk = PRO.tone(c.r);
    if (o.highlight) s += ring(x, y + h + 5, hu + 9, hu + 9);
    // the box and its lid
    s += PRO.shade(x, F, -hu, hu, -hu, hu, 0, .3) + PRO.box(x, F, -hu + .7, hu - .7, -hu + .7, hu - .7, 0, 11.6, c, { f: 0 }) + PRO.box(x, F, -hu, hu, -hu, hu, 11.2, h, { t: c.t, l: PRO.mix(c.l, c.t, .3), r: PRO.mix(c.r, c.t, .18) });
    // the handle on the lid
    var a1 = Q(x, y, 0, -7.6), a2 = Q(x, y, 0, 7.6), up = 7;
    s += PRO.shade(x, y, -1.4, 1.4, -8, 8, 0, .16) + PRO.rod('M' + P(a1) + ' V' + n(a1[1] - up + 2) + ' Q' + P([a1[0], a1[1] - up]) + ' ' + P([a1[0] + 2.2, a1[1] - up - 1.1]) + ' L' + P([a2[0] - 2.2, a2[1] - up + 1.1]) + ' Q' + P([a2[0], a2[1] - up]) + ' ' + P([a2[0], a2[1] - up + 2]) + ' V' + n(a2[1]), 2.4, '#E3B878');
    // a clasp over the gap, a wrench under it
    var w = 'M-3.4,0 H4 M8.3,-1.9 A2.6,2.6 0 1 0 8.3,1.9 M-3.8,0 a2,2 0 1 0 -4,0 a2,2 0 1 0 4,0';
    s += '<g transform="' + onLeft(x, y, hu) + '">' + PRO.rr(-3, 4.4, 6, 4.4, '#E9EDF3', 1.1, .7) + '<g transform="translate(-.6 13) rotate(-8)">' + PRO.stroke(w, dk, 2.9) + PRO.stroke(w, '#F6F8FB', 1.8) + '</g></g>';
    // a paper name tag on the side face
    s += '<g transform="' + onRight(x, y, hu) + '">' + PRO.rr(-7, 9.4, 14, 5.6, PAPER.top, 1.3, .7) + PRO.stroke('M-4.6,12.2 H4.6', '#A9B4C8', 1.2) + '</g>';
    return wrapG('ido-tool', s, o);
  }
  // Gate: a check in your code that runs before a tool does (a permission check, an input check, a human sign-off).
  // A post with a light on a small base, and a striped barrier arm along U. Outline {a: 24, t: 30}.
  // o: state 'closed' (default: the arm is down, the light red) | 'open' (the arm is up, the light green), highlight, dim, enter.
  function Gate(o) {
    o = o || {}; var x = o.x, y = o.y, open = o.state === 'open', s = '';
    if (o.highlight) s += ring(x, y + 34, 22, 22);
    s += prism(x, y + 26, 12, 12, 4, 'slab', { sdy: 3 });                     // the base, on the floor
    s += prism(x, y, 5, 5, 26, o.mat || 'blue', { shadow: false, sw: 1.4 });  // the post
    // arm: the axis the closed arm lies on ('U' down-right, '-V' down-left, toward the reader). Lay it across the road,
    // never along a link to or from the gate, or the arm hides that link's arrowhead.
    var ax = o.arm || 'U', sg = ax.charAt(0) === '-' ? -1 : 1, onV = ax.slice(-1) === 'V';
    var off = function (d) { return onV ? Q(x, y + 7, 0, sg * d) : Q(x, y + 7, sg * d, 0); };
    var p0 = off(6), p1 = open ? [p0[0] + 9, p0[1] - 36] : off(46);
    var arm = 'M' + P(p0) + ' L' + P(p1), ac = open ? '' : ' class="ido-arm"' + (o.arm ? '' : ' data-gx="' + n(x) + '" data-gy="' + n(y + 7) + '"');   // Stage turns an unset arm off a link
    s += '<path' + ac + ' d="' + arm + '" stroke="#8F9CB4" stroke-width="5.4" stroke-linecap="round"/><path' + ac + ' d="' + arm + '" stroke="#FFFFFF" stroke-width="4" stroke-linecap="round"/>' +
      '<path' + ac + ' d="' + arm + '" stroke="#D0685E" stroke-width="4" stroke-dasharray="5 5" stroke-dashoffset="2"/>';
    s += '<circle cx="' + n(x) + '" cy="' + n(y - 4) + '" r="3.6" fill="' + (open ? '#89C082' : '#D56157') + '" stroke="' + PRO.tone((open ? '#89C082' : '#D56157')) + '" stroke-width="0.74"/>' +
      '<circle cx="' + n(x - 1) + '" cy="' + n(y - 5.2) + '" r="1" fill="#fff" opacity=".8"/>';
    return wrapG('ido-gate' + (open ? ' ido-gate--open' : ''), s, o);
  }

  /* ---------- Chat bubble ---------- */
  // Say: a chat message, for anything a person or a bot says or types. Centre (x, y).
  // Conversation must read apart from notes and name pills, so a bubble is a bright, speaker-coloured
  // sticker: tangerine for a person, sky blue for the bot, an orange and blue pair as in a chat app, neither used on the floor,
  // with an avatar badge on its top-left corner and, for a bot answer that is right or wrong, a tick or a cross.
  // o: text, from 'person' | 'bot' | 'none', verdict 'right' | 'wrong', tail 'bl' | 'br' | 'tl' | 'tr' | 'none'
  //    (the corner nearest the speaker), max (wrap width, px), who (a small name above), enter.
  //    Older calls pass tone: ask = a person; bot = the bot; good = the bot, right; bad = the bot, wrong; note = a pastel aside.
  var SAY = { person: { fill: '#F5B174', text: TXT }, bot: { fill: '#8FCAF1', text: TXT }, none: { fill: '#f6e6c9', text: TXT } };
  var TONE_SAY = { ask: ['person'], bot: ['bot'], good: ['bot', 'right'], bad: ['bot', 'wrong'], note: ['none'] };
  var SAY_FS = 11.5;
  function width(t) { return (D.measure ? D.measure(t) : t.length * 6.3) * 1.04 * SAY_FS / 10.5; }
  function wrap(text, max) {
    var words = String(text).split(' '), lines = [], cur = '';
    words.forEach(function (w) { var t = cur ? cur + ' ' + w : w; if (cur && width(t) > max) { lines.push(cur); cur = w; } else cur = t; });
    if (cur) lines.push(cur);
    return lines;
  }
  function avatar(kind, cx, cy) {
    var s = '<circle cx="' + n(cx) + '" cy="' + n(cy + 1.5) + '" r="8.6" fill="' + TXT + '"/><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="8.6" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.81"/>';
    if (kind === 'person') s += '<circle cx="' + n(cx) + '" cy="' + n(cy - 2.4) + '" r="2.6" fill="' + TXT + '"/><path d="M' + P([cx - 4.6, cy + 5.2]) + ' C' + P([cx - 4.6, cy + 0.4]) + ' ' + P([cx + 4.6, cy + 0.4]) + ' ' + P([cx + 4.6, cy + 5.2]) + ' Z" fill="' + TXT + '"/>';
    else s += '<path d="M' + P([cx, cy - 2.8]) + ' V' + n(cy - 5) + '" stroke="' + INK + '" stroke-width="0.74" stroke-linecap="round"/><circle cx="' + n(cx) + '" cy="' + n(cy - 5.6) + '" r="1.25" fill="' + TXT + '"/>' +
      '<rect x="' + n(cx - 5) + '" y="' + n(cy - 2.8) + '" width="10" height="7.4" rx="2.2" fill="' + TXT + '"/><circle cx="' + n(cx - 2.1) + '" cy="' + n(cy + 0.9) + '" r="1.15" fill="#A5E2FC"/><circle cx="' + n(cx + 2.1) + '" cy="' + n(cy + 0.9) + '" r="1.15" fill="#A5E2FC"/>';
    return '<g class="ido-say__avatar">' + s + '</g>';
  }
  function verdict(kind, cx, cy) {
    var right = kind === 'right', s = '<circle cx="' + n(cx) + '" cy="' + n(cy + 1.5) + '" r="7.4" fill="' + TXT + '"/><circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="7.4" fill="' + (right ? '#55A162' : '#D56157') + '" stroke="' + PRO.tone((right ? '#55A162' : '#D56157')) + '" stroke-width="0.81"/>';
    s += right ? '<path d="M' + P([cx - 3.2, cy + 0.2]) + ' L' + P([cx - 0.9, cy + 2.6]) + ' L' + P([cx + 3.4, cy - 2.4]) + '" fill="none" stroke="#fff" stroke-width="1.52" stroke-linecap="round" stroke-linejoin="round"/>'
      : '<path d="M' + P([cx - 2.6, cy - 2.6]) + ' L' + P([cx + 2.6, cy + 2.6]) + ' M' + P([cx + 2.6, cy - 2.6]) + ' L' + P([cx - 2.6, cy + 2.6]) + '" stroke="#fff" stroke-width="1.52" stroke-linecap="round"/>';
    return '<g class="ido-say__verdict">' + s + '</g>';
  }
  function Say(o) {
    o = o || {}; var map = TONE_SAY[o.tone] || [], from = o.from || map[0] || 'person', vd = o.verdict || map[1];
    var tone = SAY[from] || SAY.person, lines = wrap(o.text || '', o.max || 170), lh = 14;
    var w = n(Math.max.apply(null, lines.map(width)) + 26), h = n(lines.length * lh + 13), x0 = n(o.x - w / 2), y0 = n(o.y - h / 2), r = 10;
    var tail = o.tail || 'bl', tl = '';
    if (tail !== 'none') {
      var left = tail[1] === 'l', bottom = tail[0] === 'b', bx = left ? x0 + 16 : x0 + w - 16, by = bottom ? y0 + h : y0, dy = bottom ? 9 : -9, sx = left ? -7 : 7;
      tl = 'M' + P([bx - 6, by - (bottom ? 1 : -1)]) + ' L' + P([bx + sx, by + dy]) + ' L' + P([bx + 6, by - (bottom ? 1 : -1)]);
    }
    var box = 'M' + P([x0 + r, y0]) + ' H' + n(x0 + w - r) + ' Q' + P([x0 + w, y0]) + ' ' + P([x0 + w, y0 + r]) + ' V' + n(y0 + h - r) + ' Q' + P([x0 + w, y0 + h]) + ' ' + P([x0 + w - r, y0 + h]) + ' H' + n(x0 + r) + ' Q' + P([x0, y0 + h]) + ' ' + P([x0, y0 + h - r]) + ' V' + n(y0 + r) + ' Q' + P([x0, y0]) + ' ' + P([x0 + r, y0]) + ' Z';
    // a hard sticker shadow down and to the right, the bubble, its tail, then a soft highlight along the top edge
    var s = '<g transform="translate(1.5 2.5)"><path d="' + box + '" fill="' + TXT + '"/>' + (tl ? '<path d="' + tl + ' Z" fill="' + TXT + '"/>' : '') + '</g>' +
      '<path d="' + box + '" fill="' + tone.fill + '" stroke="' + PRO.tone(tone.fill) + '" stroke-width="0.87"/>';
    if (tl) s += '<path d="' + tl + '" fill="' + tone.fill + '" stroke="' + PRO.tone(tone.fill) + '" stroke-width="0.87" stroke-linejoin="round"/><path d="M' + P([(tail[1] === 'l' ? x0 + 16 : x0 + w - 16) - 5, tail[0] === 'b' ? y0 + h - 0.7 : y0 + 0.7]) + ' h10" stroke="' + tone.fill + '" stroke-width="2.5"/>';
    if (from !== 'none') s += '<path d="M' + P([x0 + r + 2, y0 + 2.4]) + ' H' + n(x0 + w - r - 2) + '" stroke="#fff" stroke-opacity=".55" stroke-width="1.2" stroke-linecap="round"/>';
    lines.forEach(function (ln, i) { s += '<text x="' + n(o.x) + '" y="' + n(y0 + 10.5 + lh * i + 7.4) + '" class="ido-t-say" text-anchor="middle" font-size="' + SAY_FS + '" font-weight="600" fill="' + tone.text + '">' + esc(ln) + '</text>'; });
    if (from !== 'none' && o.avatar !== false) s += avatar(from, x0 + 1, y0 + 1);
    if (vd === 'right' || vd === 'wrong') s += verdict(vd, x0 + w - 1, y0 + 1);
    if (o.who) s += '<text x="' + n(x0 + 12) + '" y="' + n(y0 - 5) + '" class="ido-t-who" font-size="9" font-weight="700" fill="#5B6B88">' + esc(o.who) + '</text>';
    return '<g class="ido-say ido-say--' + from + (o.enter ? ' ido-enter' : '') + '">' + s + '</g>';
  }

  /* ---------- Brick (added for w02d1, tokens) ---------- */
  // Brick: a toy brick with studs on top, its long side along V. One stud is one byte; a longer brick is a merged token.
  // Each stud takes 2 grid cells along V, so a row of bricks along V keeps every centre on a grid node.
  // Outline G.brick(x, y, n). o: n (studs, 1 to 6), mat (default purple: data), label (printed on the long side face),
  //    highlight, enter, dim.
  function Brick(o) {
    o = o || {}; var x = o.x, y = o.y, k = Math.max(1, Math.min(6, o.n || 1)), hu = 11, hv = 14 * k - 2, h = 15, s = '';
    var mat = o.mat || 'purple', c = toned(mat);
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, mat);
    // studs: a short round post on the top face, one per byte; the far one first
    for (var i = k - 1; i >= 0; i--) { var v = -14 * k + 14 + 28 * i; s += PRO.shade(x, y, -3.4, 3.4, v - 3.4, v + 3.4, 0, .14) + PRO.cyl(x, y, 0, v, 4, 0, 3.6, { t: PRO.mix(c.t, '#FFFFFF', .25), l: c.l, r: c.r }); }
    if (o.label != null && o.label !== '') {
      s += '<g transform="' + onRight(x, y, hu) + '">' + txt(0, h / 2 + 3.4, o.label, 8.5, { weight: 800, max: 2 * hv - 4 }) + '</g>';
    }
    return wrapG('ido-brick', s, o);
  }
  G.brick = function (x, y, k) { k = Math.max(1, Math.min(6, k || 1)); return { x: x, y: y, a: 14 * k + 9, t: 15, hu: 11, hv: 14 * k - 2 }; };
  D.Brick = Brick;

  /* ---------- Odds (added for w02d2, next-token odds) ---------- */
  // Odds: a bar chart of next-token probabilities. Bars stand in a row along V (or U), `gap` grid cells apart, on a low base.
  // (x, y) is the top-face centre of the base. Token names are printed on the long front face of the base, under each bar.
  // Outline G.odds(x, y, bars, gap, axis): links reach it along the row, at either end of the base. Put any name pill by hand.
  // o: bars [{label, p, t}] (p from 0 to 1, likeliest first; t overrides the printed percent), gap (cells between
  //    bars, default 3; 4 for long token names), max (bar height in px for p = 1, default 78), kept (how many bars a
  //    filter keeps; the rest fade), pick (index of the sampled bar, drawn green), pct (true: print each percent above
  //    its bar; a bar with t '' gets no tag), mat (bar material, default blue), axis ('V' default: the row runs up-right;
  //    'U': the row runs down-right, so a series that falls from the first bar to the last also falls on screen. Use U
  //    for a falling series), highlight, enter, dim.
  function Odds(o) {
    o = o || {}; var x = o.x, y = o.y, bars = o.bars || [], k = bars.length, sp = 14 * (o.gap || 3), U = o.axis === 'U', L = sp * k / 2 + 3, hu = U ? L : 14, hv = U ? 14 : L, h = 12, H = o.max || 78, s = '';
    var kept = o.kept == null ? k : o.kept;
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 8);
    s += prism(x, y, hu, hv, h, 'slab', { sdy: 3 });
    var face = '';
    bars.forEach(function (b, i) {
      var v = -sp * (k - 1) / 2 + sp * i;
      var lt = txt(v, h / 2 + 3, b.label, 8, { weight: 800, max: sp - 3 });
      face += i >= kept ? '<g opacity=".4">' + lt + '</g>' : lt;
    });
    s += '<g transform="' + (U ? onLeft(x, y, hv) : onRight(x, y, hu)) + '">' + face + '</g>';
    // bars from the back to the front: along V the last bar is furthest back, along U the first one is
    for (var j = 0; j < k; j++) {
      var i = U ? j : k - 1 - j, b = bars[i], v = -sp * (k - 1) / 2 + sp * i, c = U ? Q(x, y, v, 0) : Q(x, y, 0, v), bh = Math.max(2, (b.p || 0) * H);
      var mat = i === o.pick ? 'green' : (o.mat || 'blue'), g = prism(c[0], c[1] - bh, 8, 8, bh, mat, { shadow: false, sw: 1.3 });
      var t = b.t != null ? b.t : (Math.round((b.p || 0) * 1000) / 10) + '%';
      if (o.pct && t !== '') {
        // a small paper tag, so the percent reads on the light and the dark floor
        var tw = (D.measure ? D.measure(t) * 0.86 : t.length * 5.4) + 9, ty = c[1] - bh - 16;
        g += '<rect x="' + n(c[0] - tw / 2) + '" y="' + n(ty - 7.5) + '" width="' + n(tw) + '" height="15" rx="7.5" fill="#FFFFFF" stroke="#8F9CB4" stroke-width="0.68"/>' +
          '<text x="' + n(c[0]) + '" y="' + n(ty + 3.2) + '" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="' + TXT + '">' + esc(t) + '</text>';
      }
      s += i >= kept ? '<g opacity=".3">' + g + '</g>' : g;
    }
    return wrapG('ido-odds', s, o);
  }
  G.odds = function (x, y, k, gap, axis) {
    var g = { x: x, y: y, a: 14 * (gap || 3) * (k || 5) + 14, t: 12 };
    if (axis === 'U') { g.hu = 7 * (gap || 3) * (k || 5) + 3; g.hv = 14; }
    return g;
  };
  D.Odds = Odds;

  /* ---------- Budget (added for w02d3, the context window) ---------- */
  // Budget: a context window as a tray along V, `cap` grid cells long, with a red end wall: the hard limit.
  // One cell stands for a fixed number of tokens (the lesson picks it). Parts sit in the tray from the front
  // (lower-left) end, each n cells long: system prompt, history, question, reply. A part that runs past the cap
  // spills over the side: its extra cells lie on the floor beside the far end, in red. empty: true keeps n cells
  // free (a margin); dim: true draws a faded ghost (text that was cut). A label that does not fit is left off.
  // (x, y) is the top-face centre of the tray. Outline G.budget(x, y, cap): links reach its two ends along V,
  // and the spill never sits on that line.
  // o: cap (cells, default 16), parts [{n, label, mat, empty, dim}], highlight, enter, dim.
  var SPILL = { top: '#f8d5cf', side: '#E4A79E' };
  function Budget(o) {
    o = o || {}; var x = o.x, y = o.y, cap = o.cap || 16, hu = 16, hv = cap * 7, h = 8, ph = 14, s = '', i;
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hv + 11);
    s += prism(x, y, hu, hv + 3, h, 'slab');
    // the lane for the parts, with one line for each cell
    s += '<path d="' + PRO.ringD(x, y, -hu + 2.6, hu - 2.6, -hv - .4, hv - 1, 3, 0) + '" fill="#DDD6CA"/>'; var cell = [];
    for (i = 1; i < cap; i++) cell.push([-hu + 4, -hv + 14 * i, 0, hu - 4, -hv + 14 * i, 0]);
    s += PRO.stroke(PRO.seg(x, y, cell), '#B8AE9F', .7, .8);
    // lay the parts out in cells from the front end; split a part that crosses the cap
    var pieces = [], c = 0, oc = 0;
    (o.parts || [{ n: 3, mat: 'purple' }, { n: 5, mat: 'blue' }, { n: 2, mat: 'orange' }]).forEach(function (p) {
      var n = p.n || 1;
      if (!p.empty) {
        var inN = Math.max(0, Math.min(n, cap - c)), outN = n - inN;
        if (inN > 0) pieces.push({ from: c, n: inN, p: p, over: false });
        if (outN > 0) { pieces.push({ from: oc, n: outN, p: p, over: true }); oc += outN; }
      }
      c += n;
    });
    var fit = function (t, len) {  // font size that fits t along a face len units long, or 0
      var w = (D.measure ? D.measure(t) : t.length * 6.3) * 1.05 / 10.5, fs = Math.min(8, (len - 4) / w);
      return fs >= 6.5 ? fs : 0;
    };
    var block = function (q) {
      // inside: from the front end of the tray; over: on the floor beside the far end, back from the wall
      var v = q.over ? hv - 7 * (2 * q.from + q.n) : -hv + 7 * (2 * q.from + q.n), cc = Q(x, y, q.over ? hu + 18 : 0, v);
      var top = q.over ? cc[1] + h - ph : cc[1] - ph, hv2 = 7 * q.n - 1.5;
      var g = prism(cc[0], top, hu - 4, hv2, ph, q.over ? SPILL : (q.p.mat || 'purple'), { shadow: q.over });
      var fs = q.p.label && !q.over ? fit(q.p.label, 2 * hv2) : 0;
      if (fs) g += '<g transform="' + onRight(cc[0], top, hu - 4) + '"><text x="0" y="' + n(ph / 2 + 3) + '" class="ido-t-obj" text-anchor="middle" font-size="' + n(fs) + '" font-weight="800" fill="' + TXT + '">' + esc(q.p.label) + '</text></g>';
      return q.p.dim ? '<g opacity=".3">' + g + '</g>' : g;
    };
    // back to front: the end wall, the tray parts from the back, then the spill (it lies in front, on +U)
    var over = pieces.filter(function (q) { return q.over; }), inside = pieces.filter(function (q) { return !q.over; });
    s += PRO.box(x, y, -hu + .4, hu - .4, hv - 1, hv + 2.6, 0, 16, { t: '#EBA79E', l: '#D98078', r: '#C2655B' }, { R: 1.8, f: 1 });
    inside.slice().reverse().forEach(function (q) { s += block(q); });
    over.forEach(function (q) { s += block(q); });
    return wrapG('ido-budget', s, o);
  }
  G.budget = function (x, y, cap) { return { x: x, y: y, a: 14 * (cap || 16) + 14, t: 8 }; };
  D.Budget = Budget;

  /* ---------- MeaningMap (added for w02d4, embeddings) ---------- */
  // MeaningMap: a square floor tile that stands for an embedding space, squashed to two dimensions.
  // Points are pins at local (u, v) on the tile (u along U, v along V, the tile spans -s..s); texts used in
  // similar ways sit close. Arrows run from the tile centre (the origin) to a point: a vector. An angle arc
  // between two arrows shows what cosine similarity measures. Labels are small paper tags above the pins.
  // (x, y) is the top-face centre. Outline G.meaningMap(x, y, s).
  // Screen offsets of a point: right = u + v, down = (u - v) / 2. So +u +v is the right corner, -u +v the back corner.
  // o: s (half size, default 56), points [{u, v, color, label, hi, dim, tx, ty}], arrows [index], angle [i, j], highlight, enter, dim.
  function MeaningMap(o) {
    o = o || {}; var x = o.x, y = o.y, sz = o.s || 56, h = 6, s = '', pts = o.points || [{ u: -30, v: 14, color: '#EDB689' }, { u: -20, v: 26, color: '#EDB689' }, { u: -34, v: 32, color: '#EDB689' }, { u: 22, v: 20, color: '#A6D097' }, { u: 34, v: 32, color: '#A6D097' }, { u: 16, v: 34, color: '#A6D097' }, { u: 12, v: -30, color: '#AAC5E7' }, { u: 26, v: -22, color: '#AAC5E7' }, { u: 0, v: -18, color: '#CABBE3' }];
    if (o.highlight) s += ring(x, y + h + 3, sz + 8, sz + 8);
    s += prism(x, y, sz, sz, h, 'slab', { sdy: 3 });
    // a paper sheet with a quiet grid; the two axes are a little darker
    var gr = [], ax = [], e = sz - 6, q; for (q = 1; q * 14 < e - 3; q++) [-1, 1].forEach(function (m) { gr.push([m * q * 14, -e + 2, 0, m * q * 14, e - 2, 0], [-e + 2, m * q * 14, 0, e - 2, m * q * 14, 0]); }); ax.push([0, -e + 2, 0, 0, e - 2, 0], [-e + 2, 0, 0, e - 2, 0, 0]);
    s += '<path d="' + PRO.ringD(x, y, -e, e, -e, e, 5, 0) + '" fill="#FCFDFE"' + PRO.line('#FCFDFE', .7) + '/>' + PRO.stroke(PRO.seg(x, y, gr), '#A9B4C8', .6, .5) + PRO.stroke(PRO.seg(x, y, ax), '#8F9CB4', .9, .9);
    var at = function (p) { return Q(x, y, p.u, p.v); }, c0 = Q(x, y, 0, 0);
    (o.arrows || []).forEach(function (i) {
      var p = pts[i]; if (!p) return;
      var e = at(p), dx = e[0] - c0[0], dy = e[1] - c0[1], L = Math.sqrt(dx * dx + dy * dy) || 1, ux = dx / L, uy = dy / L;
      var tip = [e[0] - ux * 4.5, e[1] - uy * 4.5], b = [tip[0] - ux * 7, tip[1] - uy * 7], col = p.color || INK;
      s += '<path d="M' + P(c0) + ' L' + P(b) + '" stroke="' + PRO.tone(col) + '" stroke-width="3" stroke-linecap="round"/>' +
        '<path d="M' + P(c0) + ' L' + P(b) + '" stroke="' + col + '" stroke-width="1.8" stroke-linecap="round"/>' +
        '<path d="M' + P(tip) + ' L' + P([b[0] - uy * 4, b[1] + ux * 4]) + ' L' + P([b[0] + uy * 4, b[1] - ux * 4]) + ' Z" fill="' + col + '" stroke="' + PRO.tone(col) + '" stroke-width="0.62" stroke-linejoin="round"/>';
    });
    if (o.angle && pts[o.angle[0]] && pts[o.angle[1]]) {
      var a1 = Math.atan2(pts[o.angle[0]].v, pts[o.angle[0]].u), a2 = Math.atan2(pts[o.angle[1]].v, pts[o.angle[1]].u), r = sz * 0.36;
      if (a2 < a1) { var tmp = a1; a1 = a2; a2 = tmp; }
      s += '<g transform="' + onTop(x, y) + '"><path d="M0 0 L' + n(r * Math.cos(a1)) + ' ' + n(r * Math.sin(a1)) + ' A' + n(r) + ' ' + n(r) + ' 0 ' + (a2 - a1 > Math.PI ? 1 : 0) + ' 1 ' + n(r * Math.cos(a2)) + ' ' + n(r * Math.sin(a2)) + ' Z" fill="#F2CE8F" fill-opacity=".55" stroke="#C28C3B" stroke-width="1.12"' + NS + '/></g>';
    }
    s += '<circle cx="' + n(c0[0]) + '" cy="' + n(c0[1]) + '" r="2.6" fill="' + TXT + '"/>';
    // pins from the back (top of the screen) to the front, then the tags above them
    var order = pts.map(function (p, i) { return i; }).sort(function (i, j) { return at(pts[i])[1] - at(pts[j])[1]; });
    var tags = '';
    order.forEach(function (i) {
      // a map pin: a short stick with a coloured head, and a soft shadow dot on the floor
      var p = pts[i], e = at(p), r = p.hi ? 5.2 : 4.2, top = e[1] - 11;
      var g = '<ellipse class="iso-shadow" cx="' + n(e[0]) + '" cy="' + n(e[1]) + '" rx="3.6" ry="1.8" fill="' + SHADOW + '" opacity=".3" filter="url(#soft2)"/>' + PRO.stroke('M' + P(e) + ' V' + n(top), '#7D8CA8', 1.7) +
        '<circle cx="' + n(e[0]) + '" cy="' + n(top - r + 1) + '" r="' + n(r) + '" fill="' + (p.color || '#CABBE3') + '" stroke="' + PRO.tone((p.color || '#CABBE3')) + '" stroke-width="' + n(.62 * (p.hi ? 1.6 : 1.2)) + '"/>' +
        '<circle cx="' + n(e[0] - r * .35) + '" cy="' + n(top - r * 1.35 + 1) + '" r="' + n(r * .3) + '" fill="#fff" opacity=".7"/>';
      s += p.dim ? '<g opacity=".3">' + g + '</g>' : g;
      if (p.label) {
        // the tag sits above the pin; tx, ty move it (screen units) when two tags would touch
        var tw = (D.measure ? D.measure(p.label) * 0.86 : p.label.length * 5.4) + 10, ty = top - 2 * r - 10 + (p.ty || 0);
        e = [e[0] + (p.tx || 0), e[1]];
        var tg = '<rect x="' + n(e[0] - tw / 2) + '" y="' + n(ty - 7.5) + '" width="' + n(tw) + '" height="15" rx="7.5" fill="#FFFFFF" stroke="' + (p.hi ? '#5E974B' : '#8F9CB4') + '" stroke-width="' + (p.hi ? 1.6 : .9) + '"/>' +
          '<text x="' + n(e[0]) + '" y="' + n(ty + 3.2) + '" class="ido-t-count" text-anchor="middle" font-size="9" font-weight="700" fill="' + TXT + '">' + esc(p.label) + '</text>';
        tags += p.dim ? '<g opacity=".3">' + tg + '</g>' : tg;
      }
    });
    return wrapG('ido-map', s + tags, o);
  }
  G.meaningMap = function (x, y, sz) { return { x: x, y: y, a: 2 * (sz || 56) + 14, t: 6 }; };
  D.MeaningMap = MeaningMap;

  /* ---------- PairGrid (added for w02d5, attention) ---------- */
  // PairGrid: the attention pattern as a square floor tile of N x N cells, one cell for each pair of tokens.
  // Row i (along U) is the token that looks, with its query; column j (along V) is the token it looks at, with its key.
  // With mask (the causal mask), a token sees only itself and earlier tokens, so only the cells with j <= i fill;
  // the cells above the diagonal stay empty and dashed. (x, y) is the top-face centre. Outline G.pairGrid(x, y, N, c).
  // o: n (cells per side, default 4), c (cell size, default 12), mask, row (index of one row to light in orange),
  //    w (optional N x N weights from 0 to 1 that shade the cells), highlight, enter, dim.
  //    pat (added for w11d11): an N x N array that replaces mask: 0 = the pair is skipped (dashed), 1 = read (violet),
  //    2 = read for another reason, such as a sink or a global token (green).
  function PairGrid(o) {
    o = o || {}; var x = o.x, y = o.y, N = o.n || 4, c = o.c || 12, hs = N * c / 2 + 5, h = 5, s = '';
    if (o.highlight) s += ring(x, y + h + 3, hs + 8, hs + 8);
    s += prism(x, y, hs, hs, h, 'slab', { sdy: 3 });
    var g = '';
    for (var i = 0; i < N; i++) {
      for (var j = 0; j < N; j++) {
        var p = o.pat ? o.pat[i][j] : (!o.mask || j <= i ? 1 : 0);
        var on = p > 0, u0 = -N * c / 2 + i * c + 1, v0 = -N * c / 2 + j * c + 1, hot = on && o.row === i;
        var w = o.w ? o.w[i][j] : 1;
        g += on ? '<rect x="' + n(u0) + '" y="' + n(v0) + '" width="' + n(c - 2) + '" height="' + n(c - 2) + '" rx="1.6" fill="' + (hot ? '#EDB689' : p === 2 ? '#A6D097' : '#B59EDC') +
            '" fill-opacity="' + n(0.3 + 0.7 * w) + '" stroke="' + INK + '" stroke-width="' + n(.62 * (hot ? 1.1 : .7)) + '"' + NS + '/>'
          : '<rect x="' + n(u0 + 1) + '" y="' + n(v0 + 1) + '" width="' + n(c - 4) + '" height="' + n(c - 4) + '" rx="1.4" fill="none" stroke="' + INK +
            '" stroke-opacity=".28" stroke-width="0.64" stroke-dasharray="2 2"' + NS + '/>';
      }
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    return wrapG('ido-pairgrid', s, o);
  }
  G.pairGrid = function (x, y, N, c) { return { x: x, y: y, a: (N || 4) * (c || 12) + 10 + 14, t: 5 }; };
  D.PairGrid = PairGrid;

  /* ---------- More things (added from the course plan: weeks 3 to 14 and their videos) ---------- */
  // Upright planes for things that stand in the plane of a face: planeU(x, y) maps local (a along U, z down) and
  // planeV(x, y) local (b along V, z down), both with the origin at (x, y). onTopV is the top face with local x
  // along V and local y along U, for text and shapes that run along V.
  var planeU = function (x, y) { return 'matrix(1 .5 0 1 ' + n(x) + ' ' + n(y) + ')'; };
  var planeV = function (x, y) { return 'matrix(1 -.5 0 1 ' + n(x) + ' ' + n(y) + ')'; };
  var onTopV = function (x, y) { return 'matrix(1 -.5 1 .5 ' + n(x) + ' ' + n(y) + ')'; };
  var txt = function (x, y, t, size, o) {
    o = o || {}; t = String(t); var fit = '';
    if (o.max) {   // text stays on its shape: wider than max, it first gets smaller (to 80%), then squeezes to fit
      var w = (D.measure ? D.measure(t) : t.length * 6.3) / 10.5;   // width per px of font (D.measure is for 10.5 px)
      if (w * size > o.max) {
        var s2 = Math.max(size * .8, o.max / w);
        y -= .35 * (size - s2); size = +n(s2);   // keep the same visual centre
        if (w * size > o.max + .05) fit = '" textLength="' + n(o.max) + '" lengthAdjust="spacingAndGlyphs';
      }
    }
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="' + (o.anchor || 'middle') + '" font-size="' + size +
      '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || TXT) + fit + '">' + esc(t) + '</text>';
  };
  var OK = '#6DAB67', BAD = '#D56157';
  var tick = function (cx, cy, k) {
    return '<path d="M' + n(cx - 2.2 * k) + ',' + n(cy) + ' L' + n(cx - .6 * k) + ',' + n(cy + 1.8 * k) + ' L' + n(cx + 2.6 * k) + ',' + n(cy - 2.2 * k) +
      '" fill="none" stroke="' + OK + '" stroke-width="1.36" stroke-linecap="round" stroke-linejoin="round"' + NS + '/>';
  };
  var cross = function (cx, cy, k) {
    return '<path d="M' + n(cx - 2 * k) + ',' + n(cy - 2 * k) + ' L' + n(cx + 2 * k) + ',' + n(cy + 2 * k) + ' M' + n(cx + 2 * k) + ',' + n(cy - 2 * k) + ' L' + n(cx - 2 * k) + ',' + n(cy + 2 * k) +
      '" stroke="' + BAD + '" stroke-width="1.36" stroke-linecap="round"' + NS + '/>';
  };
  var floorShadow = function (x, y, rx) { return PRO.pool(x, y, rx); };
  var floorRing = function (x, y, rx) { return PRO.lit('<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx) + '" ry="' + n(rx / 2) + '"'); };
  var METAL = { top: '#eef1f5', side: '#c9d0da', round: '#d9dfe7' };
  var GOLD = { top: '#F5D99B', side: '#DCAB60', round: '#EAC17B' };
  var CLIPS = 0;
  var cable = function (d, w) {   // a wire: a light core inside a dark edge, so it shows on both themes
    return '<path d="' + d + '" fill="none" stroke="#7D8CA8" stroke-width="' + w + '" stroke-linecap="round"/>' +
      '<path d="' + d + '" fill="none" stroke="#C3CCDB" stroke-width="' + n(w - 1.6) + '" stroke-linecap="round"/>';
  };

  // Form: a paper form on a clipboard, standing upright with its face along U (the front face): a JSON schema,
  // a test case, a ticket, a checklist or a scorecard. o: rows [{label, mark 'ok' | 'bad'}] (a row with no label is a
  // grey line; up to 5, or 4 with a title), title (bold first line), mat (the board), highlight, enter, dim.
  // Labels are tiny: keep them to one short word, and put real names in pills. (x, y) is the top-face centre of the
  // board; it stands on a small foot, floor at y + 46. Outline G.form(x, y).
  function Form(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 18, hv = 2.5, h = 42, s = '';
    var rows = (o.rows || [{ mark: 'ok' }, { mark: 'ok' }, {}, { short: true }]).slice(0, o.title ? 4 : 5);
    if (o.highlight) s += ring(x, y + h + 4, hu + 6, 15);
    s += prism(x, y + h, hu - 4, 8, 4, 'slab');
    s += prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false });
    var g = PRO.rr(-hu + 3, 5, 2 * hu - 6.4, h - 8.4, PAPER.top, 1.6, .7);
    var ry = 11.5;
    // a full form (4 rows under a title, or 5 rows) steps closer, so its last row stays on the paper
    // (the paper ends at y 37: the last label's baseline must stay above 36.4, also in a wide font such as Inter)
    var full = rows.length > (o.title ? 3 : 4), step = full ? (o.title ? 5.5 : 5.8) : 6.6;
    if (o.title) { g += txt(0, ry + 1.8, o.title, 6.2, { weight: 800, max: 2 * hu - 9 }); ry += full ? 6.6 : 7.4; }
    rows.forEach(function (r) {
      var bx = -hu + 5.5;
      g += PRO.rr(bx, ry - 2.6, 4.4, 4.4, '#FFFFFF', 1.1, .7);
      if (r.mark === 'ok') g += tick(bx + 2.2, ry - .3, .95); else if (r.mark === 'bad') g += cross(bx + 2.2, ry - .4, .85);
      g += r.label ? txt(bx + 7, ry + 1.6, r.label, 5.4, { anchor: 'start', max: hu - 3.9 - (bx + 7) })
        : '<rect x="' + n(bx + 7) + '" y="' + n(ry - 1.1) + '" width="' + n(2 * hu - 18 - (r.short ? 9 : 0)) + '" height="1.7" rx=".85" fill="#A9B4C8"/>';
      ry += step;
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    // the clip on the top edge
    s += prism(x, y - 2, 6.4, hv + 1.2, 4.4, STEEL, { shadow: false }) + prism(x, y - 4.4, 3.2, hv - .6, 2.4, STEEL, { shadow: false });
    return wrapG('ido-form', s, o);
  }
  G.form = function (x, y) { return { x: x, y: y, a: 24, t: 46 }; };
  D.Form = Form;

  // Receipt: a paper slip that comes out of a small till: an itemized cost, a trace read as an itemized statement,
  // an answer with its sources. o: lines (grey item lines, 1 to 6, default 4), total (short text printed bold under
  // the dashed rule), mat (the till), highlight, enter, dim. (x, y) is the top of the slip; the till stands on the
  // floor at y + 50. Outline G.receipt(x, y).
  function Receipt(o) {
    o = o || {}; var x = o.x, y = o.y, ty = y + 38, s = '';
    if (o.highlight) s += ring(x, y + 50, 20, 20);
    s += prism(x, ty, 13, 13, 12, o.mat || { top: '#7E8CA8', side: '#5A6884' }) + '<path d="' + PRO.ringD(x, ty, -11.4, 11.4, -2, 2, 1.7, 0) + '" fill="#36425C"/>';
    // a small display and the keys on the front, a line on the side
    s += '<g transform="' + onLeft(x, ty, 13) + '">' + PRO.rr(-7.4, 2.8, 8.6, 4, '#CFE0F0', 1, .6) + [2.8, 5.4].map(function (a) { return '<circle cx="' + n(a + .8) + '" cy="4.8" r=".9" fill="#DDE4EE"/>'; }).join('') + PRO.stroke('M-6.6,9 H6.6', '#36425C', .8, .5) + '</g>';
    var L = Math.max(1, Math.min(6, o.lines == null ? 4 : o.lines)), top = -36, w = 10.5, zig = '';
    for (var i = 0; i <= 8; i++) zig += ' L' + n(-w + i * 2 * w / 8) + ',' + n(top + (i % 2 ? -1.8 : 0));
    var g = '<path d="M' + n(-w) + ',1 V' + n(top) + zig + ' V1 Z" fill="' + PAPER.top + '"' + PRO.line(PAPER.top, .9) + ' stroke-linejoin="round"/>';
    for (var k = 0; k < L; k++) {
      var ly = top + 5 + k * 3.8;
      g += '<rect x="' + n(-w + 2.2) + '" y="' + n(ly) + '" width="' + n(2 * w - 8.4 - (k % 2) * 3) + '" height="1.4" rx=".7" fill="#A9B4C8"/>' +
        '<rect x="' + n(w - 4.6) + '" y="' + n(ly) + '" width="2.6" height="1.4" rx=".7" fill="#A9B4C8"/>';
    }
    var ey = top + 5 + L * 3.8 + .6;
    g += '<path d="M' + n(-w + 2) + ',' + n(ey) + ' H' + n(w - 2) + '" stroke="#8F9CB4" stroke-width=".7" stroke-dasharray="1.6 1.2"/>';
    g += o.total ? txt(0, ey + 6, o.total, 5.4, { weight: 800, max: 2 * w - 3 }) : '<rect x="' + n(w - 9) + '" y="' + n(ey + 2.4) + '" width="7" height="2" rx="1" fill="#46536E"/>';
    s += '<g transform="' + planeU(x, ty) + '">' + g + '<rect x="' + n(-w) + '" y="-5" width="' + 2 * w + '" height="5.6" fill="#1B2B4D" fill-opacity=".07"/></g>';
    return wrapG('ido-receipt', s, o);
  }
  // the slip (a sheet along U, 2 px under y, down to the till) and the till (top face at y + 38, 12 high)
  G.receipt = function (x, y) { return { x: x, y: y, a: 26, t: 50, parts: [{ z: 2, hu: 10.5, hv: 0, t: 36 }, { z: 38, hu: 13, hv: 13, t: 12 }] }; };
  D.Receipt = Receipt;

  // Ledger: an open log book; each line is one entry, written in order and never changed: a trace log, an event
  // history, an audit record, a durable agent's history, a write-ahead log, saved chat threads.
  // o: rows (filled lines, 0 to 12, default 7; the newest is orange unless fresh is false), mat (the cover),
  // highlight, enter, dim. The spine runs along U; entries go from the back of the left page to the front of the
  // right page. (x, y) is the top-face centre; floor at y + 8. Outline G.ledger(x, y).
  function Ledger(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 14, hv = 22, s = '';
    var filled = Math.max(0, Math.min(12, o.rows == null ? 7 : o.rows));
    if (o.highlight) s += ring(x, y + 8, hu + 7, hv + 7);
    s += prism(x, y + 5, hu, hv, 3, o.mat || 'purple', { sdy: 3 });
    [-1, 1].forEach(function (side, p) {
      var c = Q(x, y + 2.4, 0, side * 10.8), g = '';
      s += prism(c[0], c[1], hu - 1.6, 9.8, 2.6, PAPER, { shadow: false, sw: 1 });
      for (var i = 0; i < 6; i++) {
        var k = p * 6 + i, a = -hu + 5.4 + i * 3.8, on = k < filled, last = on && k === filled - 1 && o.fresh !== false;
        g += '<rect x="' + n(a) + '" y="' + n(-7.2 + (i % 3) * .8) + '" width="1.5" height="' + n(14 - (i % 3) * 1.6) + '" rx=".75" fill="' + (last ? '#EDB689' : on ? '#A9B4C8' : '#DCE3EC') + '"/>';
      }
      s += '<g transform="' + onTop(c[0], c[1]) + '">' + g + '</g>';
    });
    s += '<path d="M' + P(Q(x, y + 2.4, -hu + 1.6, 0)) + ' L' + P(Q(x, y + 2.4, hu - 1.6, 0)) + '" stroke="' + INK + '" stroke-opacity=".45" stroke-width="0.68"/>';
    var r0 = Q(x, y + 2.4, hu - 2.4, -.8);   // a ribbon marker over the front edge
    s += '<path d="M' + P(r0) + ' l1.8,.9 v6.4 q0,.9 -.8,.4 l-.8,-1 q-.4,-.4 -.8,-.2 q-.8,.2 -.8,-.6 v-6 z" fill="' + BAD + '" stroke="' + PRO.tone(BAD) + '" stroke-width="0.6" stroke-linejoin="round"/>';
    return wrapG('ido-ledger', s, o);
  }
  G.ledger = function (x, y) { return { x: x, y: y, a: 36, t: 8, hu: 14, hv: 22 }; };
  D.Ledger = Ledger;

  // Bucket: a token bucket, for a rate limit or a quota: tokens drip in at a fixed rate, each call takes some out,
  // and an empty bucket means wait. o: fill (0 to 1, default .6), drip (true: a token falls in from above), mat,
  // highlight, enter, dim. (x, y) is the centre of the rim; floor at y + 30. Outline G.bucket(x, y): a round node.
  function Bucket(o) {
    o = o || {}; var x = o.x, y = o.y, rx = 18, ry = 9, h = 30, rb = 14, s = '', c = toned(o.mat || 'blue'), ln = PRO.tone(c.r);
    var f = o.fill == null ? .6 : Math.max(0, Math.min(1, o.fill)), id = PRO.newId(), sd = PRO.across([[0, PRO.mix(c.l, c.r, .3)], [.3, PRO.mix(c.l, '#FFFFFF', .3)], [.6, c.l], [1, c.r]]), inn = PRO.across([[0, PRO.mix(c.r, '#2B3A5C', .3)], [1, PRO.mix(c.l, '#2B3A5C', .06)]]);
    if (o.highlight) s += floorRing(x, y + h + 1, 28);
    s += floorShadow(x, y + h + 2, rb + 7);
    s += PRO.rod('M' + P([x - rx + 1.4, y]) + ' Q' + P([x, y - 28]) + ' ' + P([x + rx - 1.4, y]), 1.5, '#A9B4C8');   // the handle
    s += '<defs>' + sd.d + inn.d + '<clipPath id="' + id + '"><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (rx - 1.7) + '" ry="' + (ry - 1.1) + '"/></clipPath></defs>';
    s += '<path d="M' + P([x - rx, y]) + ' L' + P([x - rb, y + h - 1]) + ' A' + rb + ',' + rb / 2 + ' 0 0 0 ' + P([x + rb, y + h - 1]) + ' L' + P([x + rx, y]) + ' Z" fill="url(#' + sd.id + ')" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/>';
    // two hoops round the body, the rim, the inside
    [[8, 16.9], [23, 14.9]].forEach(function (b) { s += PRO.stroke('M' + P([x - b[1], y + b[0] + .6]) + ' A' + b[1] + ',' + b[1] / 2 + ' 0 0 0 ' + P([x + b[1], y + b[0] + .6]), ln, .9, .45); });
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + rx + '" ry="' + ry + '" fill="' + c.t + '" stroke="' + ln + '" stroke-width="1"/><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (rx - 1.7) + '" ry="' + (ry - 1.1) + '" fill="url(#' + inn.id + ')"/>';
    if (f > 0) {
      var d = (1 - f) * (h - 4), r = rx - 1.7 - (rx - rb) * d / h, cy = y + d * .55, coins = '';
      [[1, -3.2], [-4, -3.4], [5, -1.4], [-7, -1], [-11, 1.6], [9, 2], [-1, 2.6]].forEach(function (c, i) { var a = x + c[0] * r / rx, b = cy + c[1] * .5; coins += '<ellipse cx="' + n(a) + '" cy="' + n(b + .9) + '" rx="3.4" ry="1.7" fill="#C99A4E"/><ellipse cx="' + n(a) + '" cy="' + n(b) + '" rx="3.4" ry="1.7" fill="' + (i % 2 ? '#F5D99B' : '#F0CB85') + '" stroke="#B98F4C" stroke-width=".5"/>'; });
      s += '<g clip-path="url(#' + id + ')"><ellipse cx="' + n(x) + '" cy="' + n(cy) + '" rx="' + n(r) + '" ry="' + n(r / 2) + '" fill="' + GOLD.side + '"/>' + coins + '</g>';
    }
    [-1, 1].forEach(function (q) { s += '<circle cx="' + n(x + q * (rx - 1.4)) + '" cy="' + n(y + 1.6) + '" r="1.7" fill="#DDE4EE" stroke="#7D8CA8" stroke-width=".7"/>'; });
    if (o.drip) s += '<path d="M' + P([x + 3, y - 30]) + ' V' + n(y - 21) + '" stroke="#8F9CB4" stroke-width=".8" stroke-dasharray="2 2"/><ellipse cx="' + n(x + 3) + '" cy="' + n(y - 15.2) + '" rx="3.6" ry="1.8" fill="#C99A4E"/><ellipse cx="' + n(x + 3) + '" cy="' + n(y - 16.2) + '" rx="3.6" ry="1.8" fill="' + GOLD.top + '" stroke="#B98F4C" stroke-width=".6"/>';
    return wrapG('ido-bucket', s, o);
  }
  G.bucket = function (x, y) { return { x: x, y: y, r: 22 }; };
  D.Bucket = Bucket;

  // Conveyor: a belt that carries items one at a time: a pipeline, a queue, a batch, an ingest job, a CI run.
  // o: cells (length in grid cells, default 6), axis 'V' (default) | 'U', items [mat | {mat}] (boxes 2 cells apart,
  // items[0] nearest the out end at +axis), arrows (default true: chevrons on the belt toward +axis), highlight,
  // enter, dim. (x, y) is the top-face centre of the belt; the belt top is 12 px above the floor.
  // Outline G.conveyor(x, y, cells, axis): links stop at its real sides and ends.
  function Conveyor(o) {
    o = o || {}; var x = o.x, y = o.y, k = o.cells || 6, U = o.axis === 'U', L = 7 * k, W = 9, F = y + 12, s = '', g = '', t, c;
    var hu = U ? L : W, hv = U ? W : L, FR = { t: '#E6EBF2', l: '#C3CDDC', r: '#9FADC3' }, LEG = { t: '#B4BFD0', l: '#A3B0C5', r: '#8595B0' };
    var at = function (t, z) { return U ? Q(x, y, t, 0, z) : Q(x, y, 0, t, z); };
    if (o.highlight) s += ring(x, F, hu + 7, hv + 7);
    s += PRO.shade(x, F, -hu + 1, hu - 1, -hv + 1, hv - 1, 0, .2);
    // the legs, the frame, the belt in it
    (U ? [-L + 6, L - 6] : [L - 6, -L + 6]).forEach(function (t) { [W - 2.6, -W + 2.6].forEach(function (b) { s += U ? PRO.box(x, F, t - 1.6, t + 1.6, b - 1.4, b + 1.4, 0, 6, LEG, { R: .9, f: 0 }) : PRO.box(x, F, -b - 1.4, -b + 1.4, t - 1.6, t + 1.6, 0, 6, LEG, { R: .9, f: 0 }); }); });
    s += PRO.box(x, F, -hu, hu, -hv, hv, 4.4, 12, FR, { R: 4, f: 1 });
    s += '<path d="' + PRO.ringD(x, y, -hu + 2.2, hu - 2.2, -hv + 2.2, hv - 2.2, 2.6, 0) + '" fill="#7F8DA8" stroke="#66758F" stroke-width=".8"/>';
    for (t = -L + 7; t <= L - 6.5; t += 7) g += U ? 'M' + n(t) + ',-5.4 V5.4 ' : 'M-5.4,' + n(t) + ' H5.4 ';
    g = PRO.stroke(g, '#66758F', .9, .75);
    var items = o.items || [];
    if (o.arrows !== false) for (c = -L + 14; c <= L - 10; c += 28) {
      var busy = items.some(function (it, i) { return Math.abs((L - 14 - 28 * i) - c) < 10; });
      if (!busy) g += PRO.stroke(U ? 'M' + n(c - 2) + ',-3.4 L' + n(c + 2) + ',0 L' + n(c - 2) + ',3.4' : 'M-3.4,' + n(c - 2) + ' L0,' + n(c + 2) + ' L3.4,' + n(c - 2), '#F3D9A0', 1.7);
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>'; g = '';
    // the ends of the rollers on the long side
    for (t = -L + 7; t <= L - 6.5; t += 14) g += '<circle cx="' + n(t) + '" cy="4.1" r="1.5" fill="#EEF2F7" stroke="#7D8CA8" stroke-width=".6"/>';
    s += '<g transform="' + (U ? onLeft(x, y, W) : onRight(x, y, W)) + '">' + g + '</g>';
    var boxes = items.map(function (it, i) { return { t: L - 14 - 28 * i, mat: (it && it.mat) || it || 'orange' }; }).filter(function (b) { return b.t > -L; });
    boxes.sort(function (a, b) { return U ? a.t - b.t : b.t - a.t; });   // far boxes first
    boxes.forEach(function (b) { var c = at(b.t); s += prism(c[0], c[1] - 9, 5.5, 5.5, 9, b.mat); });
    return wrapG('ido-conveyor', s, o);
  }
  G.conveyor = function (x, y, k, axis) { var L = 7 * (k || 6), U = axis === 'U'; return { x: x, y: y, a: L + 9, t: 12, hu: U ? L : 9, hv: U ? 9 : L }; };
  D.Conveyor = Conveyor;

  // Trays: a sorting rack with cubbies: the classes or intents a classifier sorts into, the clusters of an IVF index,
  // the routes of a router. o: bins [{n (slips, 0 to 4), hit (true: the cubby that took the newest item, green)}]
  // (up to 6, in 2 rows of 3 on the front face), mat, highlight, enter, dim. (x, y) is the top-face centre; floor at
  // y + 38. Outline G.trays(x, y).
  function Trays(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 21, hv = 9, h = 38, s = '';
    var bins = (o.bins || [{ n: 2 }, { n: 1 }, { n: 3 }, { n: 0 }, { n: 2, hit: true }, { n: 1 }]).slice(0, 6);
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || WOOD);
    var cw = 11.7, ch = 13.4, g = '';
    bins.forEach(function (b, i) {
      var a0 = -17.4 + (i % 3) * cw, z0 = 5 + Math.floor(i / 3) * (ch + 2.4), m = Math.min(4, b.n || 0);
      g += PRO.hole(a0, z0, cw - 1.6, ch, 2.8, b.hit ? { b: '#A9C49C', s: '#86A97B', f: '#D3E6C9' } : null, b.hit ? { line: '#5E974B', lw: 1.7 } : {});
      for (var k = 0; k < m; k++) { var f = b.hit && k === m - 1 ? '#EDB689' : PAPER.top; g += PRO.rr(a0 + 1.7, z0 + ch - 3.4 - k * 2.3, cw - 4.4, 2, f, .7, .6); }
    });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-trays', s, o);
  }
  G.trays = function (x, y) { return { x: x, y: y, a: 30, t: 38 }; };
  D.Trays = Trays;

  // Signpost: a router: a post with arrow boards along the grid axes, one board per route; the route taken is green.
  // o: arms [{dir 'U' | '-U' | 'V' | '-V', label, on}] (up to 3, from the top; boards that point up the grid, V and -U,
  // go above those that point down, U and -V, so two boards never cross), highlight, enter, dim.
  // Board labels are one short word; links reach the post. (x, y) is the top of the post; floor at y + 52.
  // Outline G.signpost(x, y).
  function Signpost(o) {
    o = o || {}; var x = o.x, y = o.y, H = 52, s = '';
    var arms = (o.arms || [{ dir: 'V', on: true }, { dir: '-U' }, { dir: 'U' }]).slice(0, 3);
    var low = function (a) { return a.dir === 'U' || a.dir === '-V' ? 1 : 0; };   // boards that point down the grid go lower
    arms = arms.map(function (a, i) { return { a: a, i: i }; }).sort(function (p, q) { return low(p.a) - low(q.a) || p.i - q.i; }).map(function (p) { return p.a; });
    if (o.highlight) s += ring(x, y + H, 16, 16);
    var board = function (a, i) {
      var along = a.dir === 'U' || a.dir === '-U' ? 'U' : 'V', sg = a.dir.charAt(0) === '-' ? -1 : 1, L = 35, hh = 9.5, t = along === 'U' ? 1.7 : -1.7;
      var x0 = sg * 1.6, x1 = sg * (L - 5.4), x2 = sg * L, d = PRO.poly([[x0, 0], [x1, 0], [x2, hh / 2], [x1, hh], [x0, hh]], 1.8), fl = a.on ? '#BFDBB1' : '#FFFFFF', bk = a.on ? '#94B985' : '#C7D0DE', ln = a.on ? '#5F8455' : '#8F9CB4';
      // the board has a thickness: its back lies a little farther away
      var g = '<path d="' + d + '" transform="translate(' + t + ' -1.7)" fill="' + bk + '" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/><path d="' + d + '" transform="translate(' + t / 2 + ' -.85)" fill="' + bk + '"/><path d="' + d + '" fill="' + fl + '" stroke="' + ln + '" stroke-width=".8" stroke-linejoin="round"/>';
      g += a.label ? txt(sg * (L / 2 + .75), hh / 2 + 2.3, a.label, 6.2, { weight: 800, max: L - 14 }) : PRO.stroke('M' + sg * 8 + ',' + hh / 2 + ' H' + sg * 25, a.on ? '#7FA271' : '#B9C3D4', 1.7);   // clear of the post and the tip
      return '<g transform="' + (along === 'U' ? planeU(x, y + 5 + i * 12.5) : planeV(x, y + 5 + i * 12.5)) + '">' + g + '</g>';
    };
    var back = '', front = '';
    arms.forEach(function (a, i) { if (a.dir === 'V' || a.dir === '-U') back += board(a, i); else front += board(a, i); });
    s += cyl(x, y + H - 3, 9, 3, 'slab', { shadow: true }) + back;
    s += PRO.cyl(x, y + H - 3, 0, 0, 2.5, 0, H - 3, toned(WOOD)) + front;
    return wrapG('ido-signpost', s, o);
  }
  G.signpost = function (x, y) { return { x: x, y: y, a: 14, t: 52 }; };
  D.Signpost = Signpost;

  // Funnel: many in, few out: retrieve wide then rerank, a top-k cut, a filter, a score threshold.
  // o: in (balls in the mouth, default 7), out (balls in the cup below, default 2), mat (the funnel, default green),
  // highlight, enter, dim. (x, y) is the centre of the mouth; the funnel stands on two legs and the cup on the floor,
  // at y + 46. Outline G.funnel(x, y).
  function Funnel(o) {
    o = o || {}; var x = o.x, y = o.y, R = 20, r = 4, d = 22, F = y + 46, s = '', c = toned(o.mat || 'green'), ln = PRO.tone(c.r);
    var nin = o.in == null ? 7 : o.in, nout = o.out == null ? 2 : o.out, sd = PRO.across([[0, PRO.mix(c.l, c.r, .3)], [.32, PRO.mix(c.l, '#FFFFFF', .35)], [.6, c.l], [1, c.r]]), inn = PRO.across([[0, PRO.mix(c.r, '#2B3A5C', .34)], [1, PRO.mix(c.l, '#2B3A5C', .08)]]);
    var COL = ['#EDB689', '#AAC5E7', '#CABBE3', '#B6D6A5', '#F2CE8F', '#E3A59D', '#9fc4c9', '#EDB689', '#AAC5E7'];
    var ball = function (a, b, q, f) { return '<circle cx="' + n(a) + '" cy="' + n(b) + '" r="' + q + '" fill="' + f + '" stroke="' + PRO.tone(f) + '" stroke-width=".6"/><circle cx="' + n(a - q * .32) + '" cy="' + n(b - q * .36) + '" r="' + n(q * .3) + '" fill="#fff" fill-opacity=".7"/>'; };
    if (o.highlight) s += floorRing(x, F, 30);
    // the stand: two legs with a foot, and a cup between them
    [-1, 1].forEach(function (q) { s += PRO.pool(x + q * (R + 4), F, 4) + PRO.rod('M' + P([x + q * (R - 2), y + 2]) + ' L' + P([x + q * (R + 3.6), F - 1]) + ' h' + q * 2, 1.7, '#A9B4C8'); });
    s += PRO.pool(x, F, 13) + PRO.cyl(x, F, 0, 0, 7.1, 0, 8, { t: '#F6F8FB', l: '#E6EBF2', r: '#B9C5D8' }, { in: '#CBD5E3' });
    [[-.4, -2.4], [-3.4, 0], [3.4, .4], [0, 2.4]].slice(0, 4).filter(function (q, i) { return [3, 0, 1, 2][i] < nout; }).forEach(function (c) { s += ball(x + c[0], F - 8 + c[1] - 1, 2.6, '#A6D097'); });
    s += '<defs>' + sd.d + inn.d + '</defs><path d="M' + P([x - R, y]) + ' Q' + P([x - R + 1, y + 4]) + ' ' + P([x - r - 2, y + d - 3]) + ' Q' + P([x - r, y + d - 1]) + ' ' + P([x - r, y + d + 2]) + ' V' + n(y + d + 7) + ' A' + r + ',' + r / 2 + ' 0 0 0 ' + P([x + r, y + d + 7]) + ' V' + n(y + d + 2) + ' Q' + P([x + r, y + d - 1]) + ' ' + P([x + r + 2, y + d - 3]) + ' Q' + P([x + R - 1, y + 4]) + ' ' + P([x + R, y]) + ' Z" fill="url(#' + sd.id + ')" stroke="' + ln + '" stroke-width="1" stroke-linejoin="round"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + R + '" ry="' + R / 2 + '" fill="' + c.t + '" stroke="' + ln + '" stroke-width="1"/><ellipse cx="' + n(x) + '" cy="' + n(y + .3) + '" rx="' + (R - 1.8) + '" ry="' + (R / 2 - 1.1) + '" fill="url(#' + inn.id + ')"/>';
    [[-8, -1], [-2, 2.6], [4, -2], [9, 1.6], [0, -4.6], [-6, -5], [6, 4.6], [-12, 2], [12, -2]].slice(0, Math.min(9, nin)).map(function (c, i) { return [c[0], c[1], COL[i]]; }).sort(function (a, b) { return a[1] - b[1]; }).forEach(function (c) { s += ball(x + c[0], y + c[1] - .6, 2.9, c[2]); });
    return wrapG('ido-funnel', s, o);
  }
  G.funnel = function (x, y) { return { x: x, y: y, a: 22, t: 46 }; };
  D.Funnel = Funnel;

  // Lens: a magnifying glass: a search, a close look at traces, error analysis, a reviewer who reads one case.
  // It stands in the plane of the front face, with the lens up and the handle down to the floor. o: mat (the
  // handle, default wood), highlight, enter, dim. (x, y) is the outline top; the lens centre is at y + 14, the floor
  // at y + 48. Outline G.lens(x, y): a round node.
  function Lens(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 14, R = 13, s = '', g = PRO.lin(-9, 9, [[0, '#F2F9FE'], [.55, '#D3E6F4'], [1, '#B4D0E6']], -10, 10), m = toned(o.mat || '#D3B68F').t;
    if (o.highlight) s += floorRing(x + 8, y + 48, 24);
    s += PRO.pool(x + 13, y + 48, 10, .4);
    s += '<g transform="' + planeU(x, cy) + '">' + PRO.rod('M9,14.6 L14,25.4', 4.6, m) + PRO.rod('M6.6,11.4 L8.6,14.6', 3.4, '#A9B4C8') + PRO.disc(R + 2, 2.4, { f: '#93A6C4', s: '#6E83A6' }) +
      '<defs>' + g.d + '</defs><circle r="' + (R - 1) + '" fill="url(#' + g.id + ')" stroke="#6E83A6" stroke-width=".8"/>' + PRO.stroke('M-8.6,-2.4 A9,9 0 0 1 -2.4,-8.6', '#FFFFFF', 2) + PRO.stroke('M8.8,2.4 A9,9 0 0 1 5.4,7.2', '#FFFFFF', 1.1, .8) + '</g>';
    return wrapG('ido-lens', s, o);
  }
  G.lens = function (x, y) { return { x: x, y: y, r: 17 }; };
  D.Lens = Lens;

  // Scales: a balance with two pans: a judge, a comparison, a pairwise eval, a trade-off. The beam runs along V.
  // o: tilt -1 (the front-left pan lower) | 0 | 1 (the back-right pan lower), left and right (a material for a small
  // block on that pan, or none), highlight, enter, dim. (x, y) is the top of the post; floor at y + 48.
  // Outline G.scales(x, y).
  function Scales(o) {
    o = o || {}; var x = o.x, y = o.y, H = 48, B = 26, tl = o.tilt || 0, s = '';
    if (o.highlight) s += ring(x, y + H, 30, 30);
    var ends = [Q(x, y + 6 - tl * 6, 0, B), Q(x, y + 6 + tl * 6, 0, -B)];   // back-right end first
    var pan = function (e, mat) {
      var p = [e[0], e[1] + 16], t = '<path d="M' + P(e) + ' L' + P([p[0] - 9, p[1]]) + ' M' + P(e) + ' L' + P([p[0] + 9, p[1]]) + '" stroke="#A98A55" stroke-width=".9" stroke-linecap="round"/>';
      t += cyl(p[0], p[1], 11, 2.4, GOLD, { sw: 1.2 });
      if (mat) t += prism(p[0], p[1] - 8, 4.5, 4.5, 7.4, mat, { shadow: false, sw: 1.1 });
      return t;
    };
    s += prism(x, y + H - 4, 13, 8, 4, WOOD, { sdy: 3 });
    s += pan(ends[0], o.right);
    s += prism(x, y + 4, 2.2, 2.2, H - 8, GOLD, { shadow: false, sw: 1.2 });
    s += PRO.rod('M' + P(ends[0]) + ' L' + P(ends[1]), 2.6, '#E3B65F');
    s += '<circle cx="' + n(x) + '" cy="' + n(y + 6) + '" r="3.2" fill="' + GOLD.top + '" stroke="' + PRO.tone(GOLD.top) + '" stroke-width="0.74"/>';
    s += pan(ends[1], o.left);
    return wrapG('ido-scales', s, o);
  }
  // the base, the post, the beam along V and the two pans with their hangers (tilt and the pan items as drawn)
  G.scales = function (x, y, tilt, left, right) {
    var tl = tilt || 0, p = [{ z: 44, hu: 13, hv: 8, t: 4 }, { z: 4, hu: 2.2, hv: 2.2, t: 40 }];
    var bz = function (v) { return 6 - tl * 6 * v / 26; };   // the beam's centre line, 4.6 px thick, in four pieces
    for (var k = 0; k < 4; k++) { var v0 = -28.3 + 14.15 * k, v1 = v0 + 14.15; p.push({ v: v0 + 7.075, z: Math.min(bz(v0), bz(v1)) - 2.3, hu: 1.2, hv: 7.075, t: Math.abs(bz(v1) - bz(v0)) + 4.6 }); }
    [[26, bz(26), right], [-26, bz(-26), left]].forEach(function (e) {   // hangers (narrow at the top), pan, item
      p.push({ v: e[0], z: e[1], hu: 2.25, hv: 2.25, t: 8 }, { v: e[0], z: e[1] + 8, hu: 4.5, hv: 4.5, t: 8 }, drum(0, e[0], e[1] + 16, 11, 2.4));
      if (e[2]) p.push({ v: e[0], z: e[1] + 8, hu: 4.5, hv: 4.5, t: 7.4 });
    });
    return { x: x, y: y, a: 40, t: 48, parts: p };
  };
  D.Scales = Scales;

  // Gauge: a dial with a needle over green, yellow and red zones: a metric against a limit, a budget cap, an error
  // rate, a latency target. o: value (0 to 1, default .45), mat (the housing), highlight, enter, dim.
  // (x, y) is the top-face centre of the housing; the dial is on the front face; floor at y + 32. Outline G.gauge(x, y).
  function Gauge(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 6, h = 32, s = '';
    var v = Math.max(0, Math.min(1, o.value == null ? .45 : o.value)), cy = 17, R = 9.8, g = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'slab', { sw: 1.5 });
    var pt = function (t, r) { return n(Math.cos(t) * r) + ',' + n(cy + Math.sin(t) * r); };
    var arc = function (a0, a1, col) { return '<path d="M' + pt(a0, R * .74) + ' A' + n(R * .74) + ',' + n(R * .74) + ' 0 0 1 ' + pt(a1, R * .74) + '" fill="none" stroke="' + col + '" stroke-width="3.2"/>'; };
    var PI = Math.PI, th = PI + v * PI;
    g += '<circle cx="0" cy="' + cy + '" r="' + (R + 2) + '" fill="' + PAPER.top + '" stroke="' + PRO.tone(PAPER.top) + '" stroke-width="0.74"/>';
    g += arc(PI, PI * 1.6, '#A6D097') + arc(PI * 1.6, PI * 1.8, '#F2CE8F') + arc(PI * 1.8, PI * 2, '#E58F86');
    g += '<path d="M0,' + cy + ' L' + pt(th, R * .9) + '" stroke="' + TXT + '" stroke-width="1.5" stroke-linecap="round"/><circle cx="0" cy="' + cy + '" r="1.9" fill="' + TXT + '"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g><g transform="' + onRight(x, y, hu) + '">' + PRO.stroke('M-2.4,22 H2.4 M-2.4,24.6 H2.4 M-2.4,27.2 H2.4', '#8F9CB4', 1, .7) + '</g>';
    return wrapG('ido-gauge', s, o);
  }
  G.gauge = function (x, y) { return { x: x, y: y, a: 21, t: 32 }; };
  D.Gauge = Gauge;

  // Stopwatch: time you measure: latency, time to first token, a timeout, a deadline. It stands on its rim with its
  // face along U. o: value (0 to 1: the hand, and a red wedge for the time used, default .3), mat (the case),
  // highlight, enter, dim. (x, y) is the outline top; the centre is at y + 15, the floor at y + 30.
  // Outline G.stopwatch(x, y): a round node.
  function Stopwatch(o) {
    o = o || {}; var x = o.x, y = o.y, cy = y + 15, R = 13, s = '', m = toned(o.mat || 'yellow'), G1 = '#E3B65F', G2 = '#F0CB85';
    var v = Math.max(0, Math.min(.999, o.value == null ? .3 : o.value)), t = v * 2 * Math.PI;
    if (o.highlight) s += floorRing(x + 1, cy + R + 2, 22);
    s += PRO.pool(x + 2, cy + R, 11.5);
    var g = PRO.rr(-2, -R - 5, 4, 5, G1, .8) + PRO.rr(-3.8, -R - 7.8, 7.6, 3.6, G2, 1.6) + '<g transform="rotate(42)">' + PRO.rr(-1.9, -R - 3.2, 3.8, 4, G1, 1.1) + '</g>';
    g += PRO.disc(R, 2.6, { f: m.t, s: m.r }) + '<circle r="' + (R - 2.2) + '" fill="#FFFFFF" stroke="#8F9CB4" stroke-width=".7"/>';
    var rr = R - 3, ex = n(Math.sin(t) * rr), ey = n(-Math.cos(t) * rr);
    if (v > .01) g += '<path d="M0,0 L0,' + (-rr) + ' A' + rr + ',' + rr + ' 0 ' + (v > .5 ? 1 : 0) + ' 1 ' + ex + ',' + ey + ' Z" fill="#F8D5CF"/>';
    for (var i = 0; i < 12; i++) { var a = i * Math.PI / 6, q = i % 3 ? 4.4 : 5.2; g += '<path d="M' + n(Math.sin(a) * (R - 3.4)) + ',' + n(-Math.cos(a) * (R - 3.4)) + ' L' + n(Math.sin(a) * (R - q)) + ',' + n(-Math.cos(a) * (R - q)) + '" stroke="#5A6884" stroke-width="' + (i % 3 ? .7 : 1) + '" stroke-linecap="round"/>'; }
    g += PRO.stroke('M0,0 L' + n(Math.sin(t) * (R - 5)) + ',' + n(-Math.cos(t) * (R - 5)), '#D0685E', 1.7) + '<circle r="1.7" fill="' + TXT + '"/>';
    s += '<g transform="' + planeU(x, cy) + '">' + g + '</g>';
    return wrapG('ido-stopwatch', s, o);
  }
  G.stopwatch = function (x, y) { return { x: x, y: y, r: 16 }; };
  D.Stopwatch = Stopwatch;

  // Coins: stacks of coins: a cost, a price per call, a budget; a taller stack costs more. o: stacks [count] (1 to 10
  // coins each, default [3, 6]) in a row along V, 2 cells apart and centred on x, highlight, enter, dim.
  // (x, y) is the outline top; the stacks stand on the floor at y + 30. Outline G.coins(x, y, k) for k stacks.
  function Coins(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 30, st = o.stacks || [3, 6], k = st.length, s = '';
    if (o.highlight) s += ring(x, F, 14, 14 * k);
    for (var i = k - 1; i >= 0; i--) {
      var v = (i - (k - 1) / 2) * 28, c = Q(x, F, 0, v), m = Math.max(1, Math.min(10, st[i]));
      s += PRO.pool(c[0], c[1] - 1, 10.5);
      for (var j = 0; j < m; j++) s += cyl(c[0] + ((j * 7) % 3 - 1) * .5, c[1] - 2.6 * (j + 1), 9, 2.6, GOLD, { sw: 1 });
      var tc = [c[0] + (((m - 1) * 7) % 3 - 1) * .5, c[1] - 2.6 * m];
      s += '<ellipse cx="' + n(tc[0]) + '" cy="' + n(tc[1]) + '" rx="5.6" ry="2.8" fill="none" stroke="#C28F46" stroke-width="0.8"/>';
    }
    return wrapG('ido-coins', s, o);
  }
  // one drum per stack (radius 9, 2.6 px a coin, floor at y + 30). Give the stacks as drawn, G.coins(x, y, [3, 6]) (the
  // taller of each stack when a step changes them): a link then stops at a tall stack and ends over a short one, which
  // lies under the plane links run on. With only a count k each stack is taken as 10 coins high, so a link never runs
  // past a stack (Stage moves its head on to the stack as drawn); with nothing, the stacks Coins() draws by default.
  G.coins = function (x, y, k) {
    var st = Array.isArray(k) ? k : null, n = st ? st.length : (k || 2), p = [];
    for (var i = 0; i < n; i++) { var m = Math.max(1, Math.min(10, st ? st[i] : (k ? 10 : [3, 6][i]))); p.push(drum(0, (i - (n - 1) / 2) * 28, 30 - 2.6 * m, 9, 2.6 * m)); }
    return { x: x, y: y, a: 10 + 14 * (n - 1), t: 30, parts: p };
  };
  D.Coins = Coins;

  // Dice: chance: sampling above temperature 0, a run that can come out different, trials for pass@k.
  // o: value (1 to 6, the top face, default 5), mat (default white), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 18. Outline G.dice(x, y).
  function Dice(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 11, h = 18, v = Math.max(1, Math.min(6, o.value || 5)), s = '';
    var LAY = { 1: [[0, 0]], 2: [[-1, -1], [1, 1]], 3: [[-1, -1], [0, 0], [1, 1]], 4: [[-1, -1], [-1, 1], [1, -1], [1, 1]], 5: [[-1, -1], [-1, 1], [0, 0], [1, -1], [1, 1]], 6: [[-1, -1], [-1, 0], [-1, 1], [1, -1], [1, 0], [1, 1]] };
    var free = [1, 2, 3, 4, 5, 6].filter(function (q) { return q !== v && q !== 7 - v; }), lv = free[0], rv = free.filter(function (q) { return q !== lv && q !== 7 - lv; })[0];
    var pips = function (val, cx, cy, sx, sy) { return LAY[val].map(function (p) { return '<circle cx="' + n(cx + p[0] * sx) + '" cy="' + n(cy + p[1] * sy) + '" r="1.9" fill="' + (val === 1 ? BAD : TXT) + '"/>'; }).join(''); };
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, hu + 8);
    s += prism(x, y, hu, hu, h, o.mat || PAPER, { sw: 1.5 });
    s += '<g transform="' + onTop(x, y) + '">' + pips(v, 0, 0, 5.6, 5.6) + '</g>';
    s += '<g transform="' + onLeft(x, y, hu) + '">' + pips(lv, 0, h / 2, 4.9, 4.6) + '</g>';
    s += '<g transform="' + onRight(x, y, hu) + '">' + pips(rv, 0, h / 2, 4.9, 4.6) + '</g>';
    return wrapG('ido-dice', s, o);
  }
  G.dice = function (x, y) { return { x: x, y: y, a: 22, t: 18 }; };
  D.Dice = Dice;

  // Vault: a safe for what must not leak: secrets, API keys, private data, PII. The door, its dial and its handle are
  // on the front face. o: mat (default steel), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 32.
  // Outline G.vault(x, y).
  function Vault(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 16, hv = 13, h = 32, s = '', cx = -2.6, cz = h / 2 - .4;
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || STEEL);
    // the door in its frame, two hinges, the dial and the handle
    var g = PRO.rr(-12.4, 3.8, 24.8, h - 7.8, '#C3CDDC', 2.2, .8) + PRO.rr(-11, 5.2, 22, h - 10.6, '#EEF2F7', 1.6, .7);
    [8, h - 13].forEach(function (z) { g += PRO.rr(-12.6, z, 2.8, 4.8, '#8F9CB4', 1, .6); });
    g += '<g transform="translate(' + cx + ' ' + cz + ')">' + PRO.disc(6.2, 1.3, { f: '#DDE4EE', s: '#A9B4C8' });
    for (var i = 0; i < 8; i++) { var a = i * Math.PI / 4; g += '<path d="M' + n(Math.cos(a) * 4) + ',' + n(Math.sin(a) * 4) + ' L' + n(Math.cos(a) * 5.2) + ',' + n(Math.sin(a) * 5.2) + '" stroke="#5A6884" stroke-width=".7" stroke-linecap="round"/>'; }
    g += '<circle r="2.5" fill="#7FA6CC" stroke="#4F6E94" stroke-width=".6"/></g>' + PRO.stroke('M7.4,' + n(cz - 4.6) + ' V' + n(cz + 4.6), '#66758F', 3) + PRO.stroke('M7.4,' + n(cz - 4.6) + ' V' + n(cz + 4.6), '#C3CDDC', 1.8);
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g><g transform="' + onRight(x, y, hu) + '">' + PRO.stroke('M-4,' + (h - 9) + ' H4 M-4,' + (h - 6) + ' H4', '#7D8CA8', 1, .6) + '</g>';
    return wrapG('ido-vault', s, o);
  }
  G.vault = function (x, y) { return { x: x, y: y, a: 29, t: 32 }; };
  D.Vault = Vault;

  // Key: an API key, a token, a permission. It lies flat along V on a low stand, so links touch it. o: mat (default
  // gold), stand (default true; false lays it on the floor), highlight, enter, dim. (x, y) is its centre; the floor is
  // at y + 13 (y + 3 with no stand). Outline G.key(x, y, stand).
  function Key(o) {
    o = o || {}; var x = o.x, y = o.y, m = o.mat ? fills(o.mat) : GOLD, s = '';
    var st = o.stand !== false;
    if (o.highlight) s += ring(x, y + (st ? 13 : 2), 14, 30);
    var shape = '<path d="M-24,0 a7.5,7.5 0 1,0 15,0 a7.5,7.5 0 1,0 -15,0 Z M-19.6,0 a3.1,3.1 0 1,0 6.2,0 a3.1,3.1 0 1,0 -6.2,0 Z" fill-rule="evenodd"/>' +
      '<path d="M-10,-1.9 H20 V1.9 H18 V6.2 H14.6 V1.9 H12.4 V5 H9 V1.9 H-10 Z"/>';
    s += st ? prism(x, y + 2.2, 10, 26, 11, 'slab', { sdy: 3 }) : floorShadow(x, y + 3, 22);
    s += '<g transform="translate(0 2.2)"><g transform="' + onTopV(x, y) + '" fill="' + m.side + '" stroke="' + PRO.tone(m.side) + '" stroke-width="0.68"' + '>' + shape + '</g></g>';
    s += '<g transform="' + onTopV(x, y) + '" fill="' + m.top + '" stroke="' + PRO.tone(m.top) + '" stroke-width="0.68">' + shape + '</g>';
    return wrapG('ido-key', s, o);
  }
  G.key = function (x, y, stand) { return stand === false ? { x: x, y: y, a: 30, t: 3 } : { x: x, y: y, a: 36, t: 13, hu: 10, hv: 26 }; };
  D.Key = Key;

  // Card: a payment card lying flat, its number masked to the last four digits: PII, card data, a payment.
  // o: last4 (default '1234'), mask (default true; false prints the published test number 4111 1111 1111 1111),
  // mat (default blue), stand (default true: a low stand, so links touch it; false lays it on the floor), highlight,
  // enter, dim. (x, y) is its centre; the floor is at y + 13 (y + 3 with no stand). Outline G.card(x, y, stand).
  function Card(o) {
    o = o || {}; var x = o.x, y = o.y, m = fills(o.mat || 'blue'), s = '';
    var num = o.mask === false ? '4111 1111 1111 1111' : '•••• •••• •••• ' + (o.last4 || '1234');
    var st = o.stand !== false;
    if (o.highlight) s += ring(x, y + (st ? 13 : 2), 18, 30);
    s += st ? prism(x, y + 2, 17, 26, 11, 'slab', { sdy: 3 }) : floorShadow(x, y + 3, 26);
    var rect = '<rect x="-24" y="-15" width="48" height="30" rx="3.4"';
    s += '<g transform="translate(0 2)"><g transform="' + onTopV(x, y) + '">' + rect + ' fill="' + m.side + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/></g></g>';
    var g = rect + ' fill="' + m.top + '" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    g += '<rect x="-18" y="-8" width="8" height="6" rx="1.2" fill="' + GOLD.top + '" stroke="' + PRO.tone(GOLD.top) + '" stroke-width="0.6"' + NS + '/><path d="M-18,-5 H-10 M-14,-8 V-2" stroke="' + INK + '" stroke-opacity=".5" stroke-width="0.6"' + NS + '/>';
    g += txt(-18, 6.5, num, 4.4, { anchor: 'start', weight: 800, max: 40 });
    g += '<rect x="-18" y="9.5" width="14" height="1.6" rx=".8" fill="' + TXT + '" fill-opacity=".35"/>';
    s += '<g transform="' + onTopV(x, y) + '">' + g + '</g>';
    return wrapG('ido-card', s, o);
  }
  G.card = function (x, y, stand) { return stand === false ? { x: x, y: y, a: 40, t: 3 } : { x: x, y: y, a: 43, t: 13, hu: 17, hv: 26 }; };
  D.Card = Card;

  // Gpu: a graphics card, whose memory decides what a model can run: the weights and the KV cache must both fit.
  // o: memory [{f (share of the memory, 0 to 1), mat}] filled from the back on the long side face (the rest is free),
  // mat (the shroud), highlight, enter, dim. It lies flat with its long side along V. (x, y) is the top-face centre
  // of the shroud; floor at y + 13. Outline G.gpu(x, y).
  function Gpu(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 11, hv = 30, h = 10, F = y + h + 3, s = '', fg = [], i;
    if (o.highlight) s += ring(x, y + 13, hu + 8, hv + 8);
    s += PRO.shade(x, F, -hu - 1, hu + 1, -hv - 2, hv + 2, 0, .3) + PRO.box(x, F, -hu - 1, hu + 1, -hv - 1.4, hv + 2, 0, 3, { t: '#8DB892', l: '#6FA07C', r: '#578466' }, { R: 2.4, f: 0 });
    for (i = -hv + 8; i < hv - 12; i += 3.6) fg.push([hu + 1.1, i, .7, hu + 1.1, i, 2.3]);
    s += PRO.stroke(PRO.seg(x, F, fg), '#EBC063', 1.9) + prism(x, y, hu, hv, h, o.mat || STEEL, { shadow: false });
    var fans = '';
    [-14, 14].forEach(function (b) {
      fans += '<g transform="translate(0 ' + b + ')"><circle r="9" fill="#66758F" stroke="#55637F" stroke-width=".8"/><circle r="7.9" fill="#7F8DA8"/>';
      for (var k = 0; k < 7; k++) fans += '<path d="M0,-2 Q4.4,-3.4 5,-7 Q1,-7.6 -1,-2 Z" transform="rotate(' + n(k * 360 / 7) + ')" fill="#C3CDDC"/>';
      fans += '<circle r="2.7" fill="#EEF2F7" stroke="#8F9CB4" stroke-width=".7"/></g>';
    });
    s += '<g transform="' + onTop(x, y) + '">' + fans + '</g>';
    var mem = o.memory || [{ f: .55, mat: 'purple' }, { f: .25, mat: 'yellow' }], id = PRO.newId(), W = 2 * hv - 10, b0 = -W / 2, bar = '', acc = 0;
    mem.forEach(function (p) {
      var w = Math.max(0, Math.min(1 - acc, p.f)) * W, col = MATS[p.mat] ? MATS[p.mat][3] : (p.mat || '#CABBE3');
      if (w > 0) bar += '<rect x="' + n(b0 + acc * W) + '" y="2.6" width="' + n(w) + '" height="4.8" fill="' + col + '"/>' + (acc > 0 ? '<path d="M' + n(b0 + acc * W) + ',2.6 v4.8" stroke="#fff" stroke-width=".8"/>' : '');
      acc += w / W;
    });
    s += '<g transform="' + onRight(x, y, hu) + '"><defs><clipPath id="' + id + '"><rect x="' + n(b0) + '" y="2.6" width="' + n(W) + '" height="4.8" rx="1.6"/></clipPath></defs>' + PRO.rr(b0, 2.6, W, 4.8, '#FFFFFF', 1.6, 0) + '<g clip-path="url(#' + id + ')">' + bar + '</g><rect x="' + n(b0) + '" y="2.6" width="' + n(W) + '" height="4.8" rx="1.6" fill="none" stroke="#6E7D98" stroke-width=".8"/></g>';
    // the metal plate with the plugs on the front-left end
    s += PRO.box(x, F, -hu - 1.4, hu + 1.4, -hv - 3.4, -hv - 1.2, -.6, 15, { t: '#EEF2F7', l: '#D3DBE6', r: '#A9B6CA' }, { R: 1.1, f: 0 }) + '<g transform="' + PRO.onU(x, F, -hv - 3.4, 15) + '">' + PRO.rr(-9, 3.4, 8, 3.4, '#5A6884', .9, .6) + PRO.rr(-9, 9, 8, 3.4, '#5A6884', .9, .6) + PRO.stroke('M2.6,4 V12 M5.4,4 V12 M8.2,4 V12', '#8F9CB4', 1.1) + '</g>';
    return wrapG('ido-gpu', s, o);
  }
  G.gpu = function (x, y) { return { x: x, y: y, a: 44, t: 13, hu: 12, hv: 32 }; };
  D.Gpu = Gpu;

  // Container: a shipping container: a container image, a deploy, one sealed and versioned package.
  // o: mat (default orange), label (one short word on the long side), highlight, enter, dim. Long side along V,
  // doors on the front-left end. (x, y) is the top-face centre; floor at y + 26. Outline G.container(x, y).
  function Container(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 12, hv = 30, h = 26, F = y + h, s = '', c = toned(o.mat || 'orange'), dk = PRO.tone(c.r), a = '', b;
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    s += prism(x, y, hu, hv, h, o.mat || 'orange');
    // ribs on the long side between a sill and a top rail; each rib has a dark and a light edge
    for (b = -hv + 7; b <= hv - 5; b += 4) a += 'M' + n(b) + ',5.4 V' + (h - 5.4) + ' ';
    a = PRO.stroke(a, dk, 1.5, .42) + '<g transform="translate(1.1 0)">' + PRO.stroke(a, '#FFFFFF', .7, .4) + '</g>';
    if (o.label) a += PRO.rr(-15, h / 2 - 6, 30, 11.4, '#FFFFFF', 2.2, .7) + txt(0, h / 2 + 2.6, o.label, 7.2, { weight: 800, max: 26 });
    s += '<g transform="' + onRight(x, y, hu) + '">' + a + '</g>';
    // two doors, each with one lock bar
    a = '';
    [-8.6, .5].forEach(function (q, i) { a += PRO.rr(q, 4, 8.1, h - 8, PRO.mix(c.l, c.t, .45), 1.4, .7) + PRO.stroke('M' + n(q + 4) + ',6.4 V' + (h - 6.4), dk, 1.7) + PRO.stroke('M' + n(q + 4) + ',6.4 V' + (h - 6.4), '#E6EBF2', .9) + PRO.stroke('M' + n(q + 4) + ',14 h' + (i ? 2.4 : -2.4), dk, 1.8); });
    s += '<g transform="' + onLeft(x, y, hv) + '">' + a + '</g>';
    a = []; for (b = -hv + 9; b <= hv - 7; b += 8) a.push([-hu + 4.5, b, 0, hu - 4.5, b, 0]);
    s += PRO.stroke(PRO.seg(x, y, a), c.r, .8, .4);
    return wrapG('ido-container', s, o);
  }
  G.container = function (x, y) { return { x: x, y: y, a: 42, t: 26, hu: 12, hv: 30 }; };
  D.Container = Container;

  // Socket: a power strip with sockets in a row along V: one standard plug for many tools (MCP), a slot for an
  // adapter. o: ports (default 4), plugged [index | {i, mat}] (a plug with a short cable in that socket), on (default
  // true: the switch light is green), highlight, enter, dim. (x, y) is the top-face centre; floor at y + 7.
  // Outline G.socket(x, y, ports).
  function Socket(o) {
    o = o || {}; var x = o.x, y = o.y, k = o.ports || 4, hu = 9, hv = 7 * k + 5, h = 7, s = '';
    if (o.highlight) s += ring(x, y + h, hu + 7, hv + 7);
    var tail = Q(x, y + 4, 0, hv);
    s += cable('M' + P(tail) + ' q8,-4 14,2 t12,4', 3);
    s += prism(x, y, hu, hv, h, { top: '#fbf8f3', side: '#e2dbd0' }, { sw: 1.4 });
    var g = '', bs = [];
    for (var i = 0; i < k; i++) bs.push(-hv + 12 + 14 * i);
    g += '<rect x="-3" y="' + n(-hv + 2) + '" width="6" height="4" rx="1.2" fill="' + (o.on === false ? BAD : '#89C082') + '" stroke="' + PRO.tone((o.on === false ? BAD : '#89C082')) + '" stroke-width="0.6"' + NS + '/>';
    bs.forEach(function (b) {
      g += '<rect x="-4.8" y="' + n(b - 4.8) + '" width="9.6" height="9.6" rx="2.4" fill="#efe9e0" stroke="#8F9CB4" stroke-width="0.6"' + NS + '/>' +
        '<rect x="-2.6" y="' + n(b - 2.2) + '" width="5.2" height="1.3" rx=".6" fill="' + TXT + '"/><rect x="-2.6" y="' + n(b + .9) + '" width="5.2" height="1.3" rx=".6" fill="' + TXT + '"/>';
    });
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    var plugs = (o.plugged || []).map(function (p) { return typeof p === 'number' ? { i: p } : p; }).filter(function (p) { return p.i >= 0 && p.i < k; });
    plugs.sort(function (a, b) { return b.i - a.i; });
    plugs.forEach(function (p) {
      var c = Q(x, y, 0, bs[p.i]);
      s += prism(c[0], c[1] - 8, 4, 4, 8, p.mat || 'blue', { shadow: false, sw: 1.1 });
      s += cable('M' + P([c[0], c[1] - 9]) + ' q-2,-9 -11,-11 t-10,4', 2.6);
    });
    return wrapG('ido-socket', s, o);
  }
  G.socket = function (x, y, k) { var hv = 7 * (k || 4) + 5; return { x: x, y: y, a: 9 + hv, t: 7, hu: 9, hv: hv }; };
  D.Socket = Socket;

  // Table: rows and columns on a floor tile: a database table, a dataset, a test set, a spreadsheet, a results grid.
  // Rows run along U (the header at the back), columns along V. o: rows (default 4, not counting the header), cols
  // (default 3), header (default true: a blue first row), hl (a row index, or a list, to light in orange), status
  // [ 'ok' | 'bad' | '' per row] (colours the last cell green or red), highlight, enter, dim.
  // (x, y) is the top-face centre; floor at y + 5. Outline G.table(x, y, rows, cols).
  function Table(o) {
    o = o || {}; var x = o.x, y = o.y, R = o.rows || 4, C = o.cols || 3, head = o.header !== false, ch = 10, cw = 16, s = '';
    var NR = R + (head ? 1 : 0), su = NR * ch / 2 + 4, sv = C * cw / 2 + 4, hl = o.hl == null ? [] : [].concat(o.hl), g = '';
    if (o.highlight) s += ring(x, y + 8, su + 8, sv + 8);
    s += prism(x, y, su, sv, 5, 'slab', { sdy: 3 });
    for (var r = 0; r < NR; r++) {
      var row = r - (head ? 1 : 0), isH = head && r === 0, lit = !isH && hl.indexOf(row) >= 0, st = !isH && o.status ? o.status[row] : '';
      for (var c = 0; c < C; c++) {
        var fill = isH ? '#AAC5E7' : lit ? '#EDB689' : (c === C - 1 && st === 'ok') ? '#A6D097' : (c === C - 1 && st === 'bad') ? '#E58F86' : '#FFFFFF';
        g += '<rect x="' + n(-NR * ch / 2 + r * ch + .7) + '" y="' + n(-C * cw / 2 + c * cw + .7) + '" width="' + n(ch - 1.4) + '" height="' + n(cw - 1.4) + '" rx="1.2" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (lit ? 1 : .7)) + '"' + NS + '/>';
      }
    }
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    return wrapG('ido-table', s, o);
  }
  G.table = function (x, y, R, C) { var hu = ((R || 4) + 1) * 5 + 4, hv = (C || 3) * 8 + 4; return { x: x, y: y, a: hu + hv, t: 5, hu: hu, hv: hv }; };
  D.Table = Table;

  // Podium: a ranking: a leaderboard, a benchmark, reranked results, the best of several runs. Three steps in a row
  // along V: first in the middle (tallest), second at the front-left, third at the back-right, each numbered on its
  // front-right face. o: highlight, enter, dim. (x, y) is the top-face centre of the first step; floor at y + 24.
  // Outline G.podium(x, y).
  function Podium(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 24, s = '';
    if (o.highlight) s += ring(x, F, 19, 41);
    [{ v: 22, h: 10, k: 3, mat: 'orange' }, { v: 0, h: 24, k: 1, mat: 'yellow' }, { v: -22, h: 16, k: 2, mat: 'slab' }].forEach(function (st) {
      var c = Q(x, F - st.h, 0, st.v);
      s += prism(c[0], c[1], 11, 11, st.h, st.mat, { sdy: 3 });
      s += '<g transform="' + onRight(c[0], c[1], 11) + '">' + txt(0, Math.min(st.h / 2 + 3.6, st.h - 1.5), String(st.k), st.h < 12 ? 7 : 9, { weight: 800 }) + '</g>';
    });
    return wrapG('ido-podium', s, o);
  }
  G.podium = function (x, y) { return { x: x, y: y, a: 44, t: 24, hu: 11, hv: 33 }; };
  D.Podium = Podium;

  // Photo: a picture in a frame on a small foot: an image as input, a screenshot, a scanned page, a chart in a
  // document. o: mat (the frame), highlight, enter, dim. (x, y) is the top-face centre of the frame; floor at y + 34.
  // Outline G.photo(x, y).
  function Photo(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 15, hv = 2, h = 30, s = '', id = PRO.newId(), sky = PRO.lin(0, 0, [[0, '#CFE4F4'], [1, '#F0F7FC']], 4, 24);
    if (o.highlight) s += ring(x, y + h + 4, hu + 6, 14);
    s += prism(x, y + h, hu - 4, 7, 4, 'slab') + prism(x, y, hu, hv, h, o.mat || WOOD, { shadow: false });
    var g = '<defs>' + sky.d + '<clipPath id="' + id + '"><rect x="' + (-hu + 3.4) + '" y="3.4" width="' + (2 * hu - 6.8) + '" height="' + (h - 6.8) + '" rx="1.8"/></clipPath></defs><g clip-path="url(#' + id + ')"><rect x="-14" y="2" width="28" height="26" fill="url(#' + sky.id + ')"/><circle cx="6" cy="9" r="3" fill="#F2CE8F"/><path d="M-14,22 L-5.8,11.4 Q-5,10.4 -4.2,11.4 L6,24 V30 H-14 Z" fill="#94B985"/><path d="M-7.6,13.7 L-5.8,11.4 Q-5,10.4 -4.2,11.4 L-2.4,13.7 L-4,13.4 L-5.2,14.6 L-6.2,13.4 Z" fill="#fff"/><path d="M-3,28 L4.2,17 Q5,16 5.8,17 L14,28 Z" fill="#B6D6A5"/><path d="M-14,23.4 Q-4,21 14,25 V30 H-14 Z" fill="#CFE5C2"/></g><rect x="' + (-hu + 3.4) + '" y="3.4" width="' + (2 * hu - 6.8) + '" height="' + (h - 6.8) + '" rx="1.8" fill="none" stroke="#8A7A64" stroke-width=".8"/>';
    s += '<g transform="' + onLeft(x, y, hv) + '">' + g + '</g>';
    return wrapG('ido-photo', s, o);
  }
  G.photo = function (x, y) { return { x: x, y: y, a: 22, t: 34 }; };
  D.Photo = Photo;

  // Mic: a desk microphone: speech as input, a voice agent, a recorded call. o: waves (true: sound arcs beside it),
  // mat (the base), highlight, enter, dim. (x, y) is the top of the head; floor at y + 44. Outline G.mic(x, y).
  function Mic(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 44, s = '';
    if (o.highlight) s += floorRing(x, F, 22);
    s += cyl(x, F - 4, 12, 4, o.mat || DARK, { shadow: true, sw: 1.3 });
    s += PRO.rod('M' + P([x, F - 4.6]) + ' V' + n(y + 26), 2.6, '#A9B4C8') + PRO.rod('M' + P([x - 9, y + 12]) + ' Q' + P([x - 9, y + 25]) + ' ' + P([x, y + 25]) + ' Q' + P([x + 9, y + 25]) + ' ' + P([x + 9, y + 12]), 1.7, '#A9B4C8');
    // the head: a wire top, a collar, a smooth lower part
    var hd = PRO.across([[0, '#E3E9F1'], [.35, '#F4F7FA'], [1, '#A9B7CC']]), wire = '';
    for (var i = 0; i < 4; i++) wire += 'M' + P([x - 4.2, y + 4 + i * 2.7]) + ' Q' + P([x, y + 5.4 + i * 2.7]) + ' ' + P([x + 4.2, y + 4 + i * 2.7]) + ' ';
    s += '<defs>' + hd.d + '</defs><rect x="' + n(x - 6.5) + '" y="' + n(y) + '" width="13" height="21" rx="6.5" fill="url(#' + hd.id + ')" stroke="#7D8CA8" stroke-width="1"/>' + PRO.stroke(wire, '#8F9CB4', .9, .8) + PRO.stroke('M' + P([x - 6, y + 14.6]) + ' Q' + P([x, y + 17]) + ' ' + P([x + 6, y + 14.6]), '#7FA6CC', 1.7);
    if (o.waves) s += '<path d="M' + P([x + 12, y + 4]) + ' Q' + P([x + 16, y + 10]) + ' ' + P([x + 12, y + 16]) + ' M' + P([x + 17, y + 1]) + ' Q' + P([x + 23, y + 10]) + ' ' + P([x + 17, y + 19]) + '" fill="none" stroke="' + OK + '" stroke-width="1.9" stroke-linecap="round"/>';
    return wrapG('ido-mic', s, o);
  }
  G.mic = function (x, y) { return { x: x, y: y, a: 9, t: 44 }; };
  D.Mic = Mic;

  /* ---------- Chunks (added for w05d2, chunking) ---------- */
  // Chunks: index cards cut from one document, lying flat in a row along V: the chunks a splitter makes.
  // Each card shows four text lines in the colour of their section; two colours mean the cut mixed two sections.
  // o: cards [{c: a colour, or a list of 2 or 4 colours (top lines first), head (a header band at the card's top edge), mark 'ok' | 'bad',
  //   lit (a green floor ring), dim, n (a number tag at the front corner)}], over (overlap: the share of a card that
  //   repeats the card before, 0 to 0.4; the cards then shingle, and the repeated part is amber), highlight, enter, dim.
  // (x, y) is the top-face centre of the row; the cards are 3 high. Outline G.chunks(x, y, count, over):
  // links reach its ends along V.
  var CHUNK = { hu: 14, hv: 17, h: 3 };
  var chunkPitch = function (over) { return over ? 2 * CHUNK.hv * (1 - over) : 2 * CHUNK.hv + 6; };
  function Chunks(o) {
    o = o || {}; var x = o.x, y = o.y, cards = o.cards || [{}, {}, {}], N = cards.length, ov = o.over || 0;
    var hu = CHUNK.hu, hv = CHUNK.hv, h = CHUNK.h, pitch = chunkPitch(ov), half = (N - 1) * pitch / 2, s = '';
    var at = function (k) { var c = Q(x, y, 0, -half + k * pitch); return [c[0], c[1] - (ov ? k * 1.6 : 0)]; };
    if (o.highlight) s += ring(x, y + h + 3, hu + 8, half + hv + 8);
    cards.forEach(function (cd, k) { if (cd.lit) { var c = at(k); s += ring(c[0], c[1] + h + 2, hu + 5, hv + 5); } });
    var order = cards.map(function (cd, k) { return k; });
    if (!ov) order.reverse();   // apart: back to front; shingled: each card lies on the one before it
    order.forEach(function (k) {
      var cd = cards[k], c = at(k), cols = [].concat(cd.c || '#A9B4C8'), g = prism(c[0], c[1], hu, hv, h, PAPER, { sw: 1.2, sdy: 2, sop: .16 });
      var t = '<g transform="' + onTop(c[0], c[1]) + '">';
      if (ov && k > 0) t += '<rect rx="1.2" x="' + n(-hu + .8) + '" y="' + n(-hv + .8) + '" width="' + n(2 * hu - 1.6) + '" height="' + n(2 * hv * ov - .8) + '" fill="#F2CE8F" fill-opacity=".75"/>';
      if (cd.head) t += '<rect x="' + n(-hu + 2.5) + '" y="' + n(-hv + 3.5) + '" width="3.4" height="' + n(2 * hv - 9) + '" rx="1.5" fill="#9B82C9"/>';
      var X = cd.head ? [-4.6, -.6, 3.4, 7.4] : [-8.4, -3.8, .8, 5.4], LEN = [2 * hv - 7, 2 * hv - 11, 2 * hv - 8, 2 * hv - 16];
      X.forEach(function (xx, i) {
        var col = cols[Math.floor(i * cols.length / 4)];   // two colours: two lines each; four: one per line
        t += '<rect x="' + n(xx - 1.1) + '" y="' + n(-hv + 3.5) + '" width="2.2" height="' + n(LEN[i]) + '" rx="1.1" fill="' + col + '"/>';
      });
      g += t + '</g>';
      if (cd.mark) {
        var b = Q(c[0], c[1], -hu + 4, hv - 5); b[1] -= 8;
        g += '<circle cx="' + n(b[0]) + '" cy="' + n(b[1]) + '" r="5.6" fill="#FFFFFF" stroke="' + (cd.mark === 'ok' ? OK : BAD) + '" stroke-width="1.12"/>' +
          (cd.mark === 'ok' ? tick(b[0], b[1], 1) : cross(b[0], b[1], .9));
      }
      if (cd.n != null) {
        var f = Q(c[0], c[1], hu, -hv); var w = 9 + String(cd.n).length * 5;
        g += '<g transform="translate(' + n(f[0] - w / 2 + 2) + ' ' + n(f[1] + h + 2) + ')"><rect x="0" y="0" width="' + n(w) + '" height="12" rx="6" fill="' + TXT + '"/>' +
          '<text x="' + n(w / 2) + '" y="9" class="ido-t-count" text-anchor="middle" font-size="8.5" font-weight="700" fill="#FFFFFF">' + esc(cd.n) + '</text></g>';
      }
      s += cd.dim ? '<g opacity=".3">' + g + '</g>' : g;
    });
    return wrapG('ido-chunks', s, o);
  }
  G.chunks = function (x, y, count, over) { var half = ((count || 3) - 1) * chunkPitch(over) / 2; return { x: x, y: y, a: 2 * (half + CHUNK.hv) + 12, t: 3 }; };
  D.Chunks = Chunks;

  /* ---------- Flat and 2.5D kinds (added for mixed diagrams: Sequence, Flowchart, Tiles, Stack, Spot) ----------
     Depth does not help every idea. Pick, for each step or scene, the kind that shows the idea best
     (the skill's "Choose the kind" table):
       Sequence   who says what, and when: time runs down, solid arrow = a request, dashed = a reply
       Flowchart  decisions and if-then logic: rounded ends, boxes for steps, diamonds for questions
       Tiles      a short ordered process: numbered cards with a thick edge (2.5D)
       Stack      levels, each one relies on the one below; explode: true = "what is this made of?"
       Spot       a numbered marker on an analogy scene; the key goes in pills
     Sequence, Flowchart, Tiles and Spot use screen coordinates, not grid nodes: a scene of only those returns
     grid: false, so the stage draws no floor. Stack is iso (a column of slabs) and sits on or off the floor.
     Same theme as the iso objects: ink outlines, the material colours, the diagram font, and the hard offset shadow
     of the pills. Text sits inside a box, a card or a pill (light fills), so it reads in the dark theme too.
     Arrows are ido-link paths, so the dark theme recolours them like every other link. */
  var FLAT = { blue: ['#dfebf9', '#AAC5E7'], green: ['#e2f2d7', '#B6D6A5'], orange: ['#fee6cc', '#EDB689'], yellow: ['#fff3d6', '#F2CE8F'],
    purple: ['#f2eaf9', '#CABBE3'], paper: ['#FFFFFF', '#d9cdbd'], red: ['#fbebe7', '#E1A59A'] };
  var flatMat = function (m) { return FLAT[m] || FLAT[m === 'violet' ? 'purple' : 'paper']; };
  var textW = function (t, px) { var w = D.measure ? D.measure(String(t)) : String(t).length * 6.3; return w * (px || 10.5) / 10.5; };
  // Break text into lines that fit maxW at font size px. "\n" forces a break.
  function wrapText(t, maxW, px) {
    var out = [];
    String(t).split('\n').forEach(function (para) {
      var line = '';
      para.split(' ').forEach(function (w) {
        var next = line ? line + ' ' + w : w;
        if (line && textW(next, px) > maxW) { out.push(line); line = w; } else line = next;
      });
      out.push(line);
    });
    return out;
  }
  function textLines(lines, cx, cy, px, o) {
    o = o || {}; var lh = o.lh || px * 1.36, y0 = cy - (lines.length - 1) * lh / 2 + px * 0.36;
    return lines.map(function (l, i) {
      return '<text x="' + n(cx) + '" y="' + n(y0 + i * lh) + '" class="ido-t-pill" text-anchor="middle" font-size="' + px + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || TXT) + '">' + esc(l) + '</text>';
    }).join('');
  }
  // A flat card: the hard offset shadow of a pill, a light fill, an ink outline. hi = the green glow of an active object.
  function flatBox(x, y, w, h, fill, o) {
    o = o || {}; var r = o.rx != null ? o.rx : 8, s = '';
    if (o.hi) s += PRO.lit('<rect x="' + n(x - 6) + '" y="' + n(y - 6) + '" width="' + n(w + 12) + '" height="' + n(h + 12) + '" rx="' + n(r + 6) + '"');
    s += '<rect x="' + n(x) + '" y="' + n(y + 2.5) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(r) + '" fill="#24314F"/>' +
      '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + n(r) + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (o.hi ? 2 : 1.4)) + '"/>';
    return s;
  }
  function flatDiamond(cx, cy, w, h, fill, o) {
    o = o || {}; var pts = function (dx, dy, g) { return poly([[cx + dx, cy - h / 2 - g + dy], [cx + w / 2 + g + dx, cy + dy], [cx + dx, cy + h / 2 + g + dy], [cx - w / 2 - g + dx, cy + dy]]); }, s = '';
    if (o.hi) s += PRO.lit('<path d="' + pts(0, 0, 8) + '"');
    return s + '<path d="' + pts(0, 2.5, 0) + '" fill="#24314F" stroke="#24314F" stroke-width="1.12" stroke-linejoin="round"/>' +
      '<path d="' + pts(0, 0, 0) + '" fill="' + fill + '" stroke="' + PRO.tone(fill) + '" stroke-width="' + n(.62 * (o.hi ? 2 : 1.4)) + '" stroke-linejoin="round"/>';
  }
  // An arrow along points (screen coordinates). dash = a reply or a step not reached yet; head: false = a plain line.
  function flatArrow(pts, o) {
    o = o || {};
    return '<path class="ido-link"' + (o.id ? ' id="' + o.id + '"' : '') + ' d="M' + pts.map(P).join(' L') + '" fill="none" stroke="' + INK + '" stroke-width="' + n(.62 * (o.w || 1.9)) + '"' +
      (o.dash ? ' stroke-dasharray="5 4.5"' : '') + ' stroke-linecap="round" stroke-linejoin="round"' + (o.head === false ? '' : ' marker-end="url(#ido-arrow)"') + '/>';
  }
  // Pull the ends of a polyline in: 4 px at the start, 9 px at the end, so the arrowhead shows (as Connect does).
  function trimEnds(p, a, b) {
    var mv = function (from, to, d) { var dx = to[0] - from[0], dy = to[1] - from[1], L = Math.sqrt(dx * dx + dy * dy) || 1; return [from[0] + dx * d / L, from[1] + dy * d / L]; };
    p = p.slice(); p[0] = mv(p[0], p[1], a == null ? 4 : a); p[p.length - 1] = mv(p[p.length - 1], p[p.length - 2], b == null ? 9 : b); return p;
  }
  function badge(cx, cy, k, o) {
    o = o || {}; var r = o.r || 8.5;
    return '<circle cx="' + n(cx) + '" cy="' + n(cy) + '" r="' + r + '" fill="' + (o.fill || '#FFFFFF') + '" stroke="' + PRO.tone((o.fill || '#FFFFFF')) + '" stroke-width="0.81"/>' +
      '<text x="' + n(cx) + '" y="' + n(cy + r * 0.4) + '" class="ido-t-count" text-anchor="middle" font-size="' + n(r * 1.12) + '" font-weight="700" fill="' + (o.ink || TXT) + '">' + esc(k) + '</text>';
  }
  var pillW = function (t) { return textW(t) * 11.5 / 10.5 + 16; };   // as Pill: 11.5 px text, 8 px each side

  // ---- Sequence: who says what, and when ----
  // o = { x (centre), y (top), w, row, actors: [{ id, name, mat }], msgs: [{ from, to, text, reply }],
  //       phases: [{ at: msgIndex, label }], upto: last message shown (index), hot: message index, hiActors: [id] }
  // A message to itself (from === to) draws a small loop on the right of its lifeline.
  function seqLayout(o) {
    var A = o.actors, w = o.w || 560, row = o.row || 40, head = 30, ids = {}, ph = {};
    A.forEach(function (a, i) { ids[a.id || a.name] = i; });
    (o.phases || []).forEach(function (p) { ph[p.at] = p.label; });
    var cx = function (i) { return o.x - w / 2 + w * (i + 0.5) / A.length; };
    var y = o.y + head + 34, rows = [], phases = [];
    o.msgs.forEach(function (m, k) {
      if (ph[k] != null) { phases.push({ y: y - 14, label: ph[k] }); y += 22; }
      rows.push({ y: y, a: ids[m.from], b: ids[m.to] });
      y += m.from === m.to ? row + 12 : row;
    });
    return { cx: cx, rows: rows, phases: phases, head: head, bottom: y - row + 18, w: w };
  }
  function seqPts(lay, r) {
    var x1 = lay.cx(r.a), x2 = lay.cx(r.b);
    if (r.a === r.b) return [[x1 + 4, r.y - 6], [x1 + 34, r.y - 6], [x1 + 34, r.y + 10], [x1 + 13, r.y + 10]];
    var d = x2 > x1 ? 1 : -1; return [[x1 + d * 5, r.y], [x2 - d * 9, r.y]];
  }
  function Sequence(o) {
    var lay = seqLayout(o), A = o.actors, upto = o.upto == null ? o.msgs.length - 1 : o.upto, hiA = {}, s = '', top = '';
    (o.hiActors || []).forEach(function (k) { hiA[k] = true; });
    // phase bands: a faint rule across and a pill on the left
    lay.phases.forEach(function (p) {
      s += '<path d="M' + P([o.x - lay.w / 2, p.y]) + ' H' + n(o.x + lay.w / 2) + '" stroke="#A9B4C8" stroke-opacity=".55" stroke-width="0.88" stroke-dasharray="2 4"/>';
      top += D.Pill({ x: o.x - lay.w / 2 + pillW(p.label) / 2, y: p.y, text: p.label, tone: 'sand' });
    });
    // lifelines, then the actors on top
    A.forEach(function (a, i) {
      s += '<path class="ido-link" d="M' + P([lay.cx(i), o.y + lay.head + 3]) + ' V' + n(lay.bottom) + '" fill="none" stroke="' + INK + '" stroke-width="0.74" stroke-dasharray="2 5" stroke-opacity=".6"/>';
      var bw = Math.max(textW(a.name, 11) + 26, 86);
      s += flatBox(lay.cx(i) - bw / 2, o.y, bw, lay.head, flatMat(a.mat || 'blue')[0], { rx: 7, hi: hiA[a.id || a.name] }) +
        textLines([a.name], lay.cx(i), o.y + lay.head / 2, 11);
    });
    // messages: arrow, then a number badge and a pill above it
    o.msgs.forEach(function (m, k) {
      if (k > upto) return;
      var r = lay.rows[k], pts = seqPts(lay, r), hot = o.hot === k, self = r.a === r.b;
      s += flatArrow(pts, { dash: m.reply, w: hot ? 2.6 : 1.9, id: o.idp ? o.idp + k : null });
      var pw = pillW(m.text), gw = 21 + pw;
      var mx = self ? pts[1][0] + 8 + gw / 2 : (pts[0][0] + pts[1][0]) / 2, my = self ? r.y + 2 : r.y - 13;
      top += badge(mx - gw / 2 + 8.5, my, m.n || k + 1, hot ? { fill: '#89C082', ink: INK } : {}) +
        D.Pill({ x: mx - gw / 2 + 21 + pw / 2, y: my, text: m.text, tone: m.tone || (m.reply ? 'mint' : 'plain') });
    });
    return wrapG('ido-seq', s + top, o);
  }
  // the points of message k, for a packet: geo.pathAt(G.seqMsg(o, k), f)
  G.seqMsg = function (o, k) { var lay = seqLayout(o); return seqPts(lay, lay.rows[k]); };

  // ---- Flowchart: decisions and if-then logic ----
  // o = { nodes: [{ id, kind: 'end' | 'step' | 'ask', x, y, text, mat, maxW }], edges: [{ from, to, label, via: 'h' | 'v' }],
  //       hot: [node ids], dim: [node ids], upto: last edge drawn (index) }
  // (x, y) is the node's centre. Put the main path on one column; a branch leaves a diamond sideways (via 'h':
  // across, then down) or downwards (via 'v': down, then across). Edge labels: 'yes' is mint, 'no' is red.
  function flowNodes(o) {
    var N = {};
    o.nodes.forEach(function (d) {
      var kind = d.kind || 'step', px = 11, lines = wrapText(d.text, d.maxW || (kind === 'ask' ? 120 : 150), px);
      var t0 = Math.max.apply(null, lines.map(function (l) { return textW(l, px); })), w, h;
      if (kind === 'ask') { w = Math.max(t0 * 1.45 + 40, 116); h = Math.max(lines.length * 15 + 36, 60); }
      else { w = Math.max(t0 + 30, kind === 'end' ? 92 : 104); h = lines.length * 15 + 19; }
      N[d.id] = { d: d, kind: kind, lines: lines, x: d.x, y: d.y, w: w, h: h };
    });
    return N;
  }
  var nodeSide = function (b, s) { return s === 't' ? [b.x, b.y - b.h / 2] : s === 'b' ? [b.x, b.y + b.h / 2] : s === 'l' ? [b.x - b.w / 2, b.y] : [b.x + b.w / 2, b.y]; };
  function flowPts(N, e) {
    var A = N[e.from], B = N[e.to], dx = B.x - A.x, dy = B.y - A.y, p;
    if (Math.abs(dx) < 2) p = dy > 0 ? [nodeSide(A, 'b'), nodeSide(B, 't')] : [nodeSide(A, 't'), nodeSide(B, 'b')];
    else if (Math.abs(dy) < 2) p = dx > 0 ? [nodeSide(A, 'r'), nodeSide(B, 'l')] : [nodeSide(A, 'l'), nodeSide(B, 'r')];
    else if ((e.via || 'h') === 'h') { var a = nodeSide(A, dx > 0 ? 'r' : 'l'), b = nodeSide(B, dy > 0 ? 't' : 'b'); p = [a, [b[0], a[1]], b]; }
    else { var a2 = nodeSide(A, dy > 0 ? 'b' : 't'), b2 = nodeSide(B, dx > 0 ? 'l' : 'r'); p = [a2, [a2[0], b2[1]], b2]; }
    return trimEnds(p);
  }
  function Flowchart(o) {
    var N = flowNodes(o), hot = {}, dim = {}, s = '', nodes = '', top = '', upto = o.upto == null ? o.edges.length - 1 : o.upto;
    (o.hot || []).forEach(function (k) { hot[k] = true; }); (o.dim || []).forEach(function (k) { dim[k] = true; });
    o.edges.forEach(function (e, k) {
      if (k > upto) return;
      var p = flowPts(N, e);
      s += flatArrow(p, { dash: e.dash, id: o.idp ? o.idp + k : null });
      if (e.label) {
        var hz = Math.abs(p[1][1] - p[0][1]) < 1, pw = pillW(e.label);
        var at = hz ? [p[0][0] + (p[1][0] > p[0][0] ? 1 : -1) * (pw / 2 + 8), p[0][1] - 14] : [p[0][0] + pw / 2 + 9, p[0][1] + (p[1][1] > p[0][1] ? 16 : -16)];
        top += D.Pill({ x: at[0], y: at[1], text: e.label, tone: e.label === 'yes' ? 'mint' : e.label === 'no' ? 'danger' : 'plain' });
      }
    });
    Object.keys(N).forEach(function (id) {
      var b = N[id], d = b.d, g, f;
      if (b.kind === 'ask') { f = flatMat(d.mat || 'yellow')[0]; g = flatDiamond(b.x, b.y, b.w, b.h, f, { hi: hot[id] }); }
      else { f = flatMat(d.mat || (b.kind === 'end' ? 'green' : 'blue'))[0]; g = flatBox(b.x - b.w / 2, b.y - b.h / 2, b.w, b.h, f, { rx: b.kind === 'end' ? b.h / 2 : 7, hi: hot[id] }); }
      g += textLines(b.lines, b.x, b.y, 11, { lh: 15 });
      nodes += dim[id] ? '<g opacity=".35">' + g + '</g>' : g;
    });
    return wrapG('ido-flow', s + nodes + top, { enter: o.enter, id: o.id });  // o.dim is a list of node ids, not 'dim the whole chart'
  }
  // the points of edge k, for a packet: geo.pathAt(G.flowEdge(o, k), f)
  G.flowEdge = function (o, k) { return flowPts(flowNodes(o), o.edges[k]); };

  // ---- Tiles: a short ordered process, as numbered cards with a thick edge (2.5D) ----
  // o = { x (centre), y (top), w, h, gap, gapY, cols, steps: [{ title, text, mat }], active: index, fade: true }
  // Before the active card: done (a tick). After it: dashed arrows, and with fade the cards are pale.
  // Rows run left to right; the arrow from a row's last card turns down to the next row's first card.
  function tilesAt(o) {
    var cols = o.cols || o.steps.length, w = o.w || 150, h = o.h || 96, gx = o.gap || 46, gy = o.gapY || 54, edge = 7;
    var total = cols * w + (cols - 1) * gx;
    return { w: w, h: h, edge: edge, gy: gy, cols: cols,
      at: function (i) { return [o.x - total / 2 + (i % cols) * (w + gx), o.y + Math.floor(i / cols) * (h + edge + gy)]; } };
  }
  function tilePts(T, i) {
    var a = T.at(i), b = T.at(i + 1);
    if (Math.floor(i / T.cols) === Math.floor((i + 1) / T.cols)) return trimEnds([[a[0] + T.w, a[1] + T.h / 2], [b[0], b[1] + T.h / 2]]);
    var my = a[1] + T.h + T.edge + T.gy / 2;
    return trimEnds([[a[0] + T.w / 2, a[1] + T.h + T.edge], [a[0] + T.w / 2, my], [b[0] + T.w / 2, my], [b[0] + T.w / 2, b[1]]]);
  }
  function Tiles(o) {
    var S = o.steps, T = tilesAt(o), s = '', act = o.active;
    for (var i = 0; i + 1 < S.length; i++) s += flatArrow(tilePts(T, i), { dash: act != null && i >= act, id: o.idp ? o.idp + i : null });
    S.forEach(function (st, i) {
      var p = T.at(i), m = flatMat(st.mat || 'paper'), on = act === i, done = act != null && i < act, lift = on ? -3 : 0, g = '';
      g += '<rect x="' + n(p[0] + 6) + '" y="' + n(p[1] + T.h + T.edge - 6) + '" width="' + n(T.w - 12) + '" height="10" rx="5" fill="' + SHADOW + '" opacity=".28" filter="url(#ido-blur-md)"/>';
      if (on) g += PRO.lit('<rect x="' + n(p[0] - 6) + '" y="' + n(p[1] + lift - 6) + '" width="' + n(T.w + 12) + '" height="' + n(T.h + T.edge + 12) + '" rx="16"');
      g += '<rect x="' + n(p[0]) + '" y="' + n(p[1] + T.edge) + '" width="' + n(T.w) + '" height="' + n(T.h) + '" rx="11" fill="' + m[1] + '" stroke="' + PRO.tone(m[1]) + '" stroke-width="0.87"/>' +
        '<rect x="' + n(p[0]) + '" y="' + n(p[1] + lift) + '" width="' + n(T.w) + '" height="' + n(T.h) + '" rx="11" fill="' + m[0] + '" stroke="' + PRO.tone(m[0]) + '" stroke-width="' + n(.62 * (on ? 2 : 1.4)) + '"/>';
      g += badge(p[0] + 17, p[1] + lift + 17, i + 1, on ? { fill: '#89C082', ink: INK } : { fill: TXT, ink: '#FFFFFF' });
      if (done) g += '<path d="M' + P([p[0] + T.w - 22, p[1] + lift + 17]) + ' l4 4 l8 -8" fill="none" stroke="#43874E" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/>';
      var tl = wrapText(st.title, T.w - 20, 11.5), bl = st.text ? wrapText(st.text, T.w - 20, 10) : [];
      g += textLines(tl, p[0] + T.w / 2, p[1] + lift + 42 + (tl.length - 1) * 7.5, 11.5, { lh: 15 });
      if (bl.length) g += textLines(bl, p[0] + T.w / 2, p[1] + lift + 52 + tl.length * 15 + (bl.length - 1) * 6.5 - 8, 10, { weight: 500, fill: '#4a443d', lh: 13 });
      s += o.fade && act != null && i > act ? '<g opacity=".45">' + g + '</g>' : g;
    });
    return wrapG('ido-tiles', s, o);
  }
  G.tileStep = function (o, i) { return tilePts(tilesAt(o), i); };

  // ---- Stack: levels, as slabs one above the other (iso) ----
  // o = { x, y (top slab's top-face centre), hu, hv, t, gap, layers: [{ name, mat, tone }] (top first), hot: index,
  //       explode: true (the slabs part fully: the parts of one thing; use hu = hv = 30 to 36 for 3 or 4 parts), side: 'right' | 'left' (where the name pills go) }
  // Each slab gets a pill on one side with a dashed leader. A packet can drop through the stack: G.stackY(o, i) is slab i's y.
  function Stack(o) {
    var L = o.layers, hu = o.hu || 56, hv = o.hv || 56, h = o.t || 10, gap = o.gap || (o.explode ? hu + hv + 12 : 24), s = '', lab = '';
    var right = o.side !== 'left', edgeX = right ? o.x + hu + hv : o.x - hu - hv, X0 = edgeX + (right ? 30 : -30);
    for (var i = L.length - 1; i >= 0; i--) {
      var y = o.y + i * (h + gap), ly = L[i], hot = o.hot === i, ty = y + (hu - hv) / 2 * (right ? 1 : -1) + h / 2;
      if (hot || (o.highlight && o.hot == null && i === L.length - 1)) s += ring(o.x, y + h + 3, hu + 7, hv + 7);
      s += prism(o.x, y, hu, hv, h, ly.mat || 'slab', { sdy: 7, sop: .16, sw: hot ? 2.1 : 1.4 });
      var pw = pillW(ly.name);
      lab += '<path class="ido-link" d="M' + P([edgeX + (right ? 5 : -5), ty]) + ' H' + n(X0 + (right ? -3 : 3)) + '" fill="none" stroke="' + INK + '" stroke-width="0.74" stroke-dasharray="2 3"/>' +
        D.Pill({ x: X0 + (right ? pw / 2 : -pw / 2), y: ty, text: ly.name, tone: hot ? 'violet' : (ly.tone || 'plain') });
    }
    return wrapG('ido-stack', s + lab, o);
  }
  G.stack = function (x, y, n0, hu, hv, t, gap) { hu = hu || 56; hv = hv || 56; var H = (n0 || 3) * ((t || 10) + (gap || 24)); return { x: x, y: y, a: hu + hv, t: H }; };
  G.stackY = function (o, i) { return o.y + i * ((o.t || 10) + (o.gap || (o.explode ? (o.hu || 56) + (o.hv || 56) + 12 : 24))); };

  // ---- Spot: a numbered marker on an analogy scene (the key below or beside it, in pills) ----
  // o: n (the number), hot (true: green), r (10).
  function Spot(o) { return wrapG('ido-spot', badge(o.x, o.y, o.n, { r: o.r || 10, fill: o.hot ? '#89C082' : null }), o); }

  Object.assign(D, { Sequence: Sequence, Flowchart: Flowchart, Tiles: Tiles, Stack: Stack, Spot: Spot,
    flat: { box: flatBox, diamond: flatDiamond, arrow: flatArrow, badge: badge, wrap: wrapText, text: textLines, trim: trimEnds, mats: FLAT } });

  /* ---------- Cake (added for w11d1, open weights) ---------- */
  // Cake: a two-tier cake on a plate, cream on top and a cherry: an analogy for a finished product that you can use
  // and share, but cannot bake again without its recipe (open weights without their data and code). o: frosting
  // (true: a mint swirl on the top tier, a change you add on top, such as a fine-tune), highlight, enter, dim.
  // (x, y) is the centre of the top tier's top; the plate stands on the floor at y + 31. Outline G.cake(x, y).
  function Cake(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 31, s = '', SP = { t: '#FFFDF8', l: '#EFCF9F', r: '#D9AE78' }, CR = '#FFFDF8', LN = '#A99B8C';
    if (o.highlight) s += floorRing(x, F, 36);
    s += PRO.pool(x, F, 30) + PRO.cyl(x, F, 0, 0, 22, 0, 3, { t: '#F4F7FA', l: '#E0E6EF', r: '#B9C5D8' });
    // the cream on a tier: its top, and one soft edge that runs down in drops
    var tier = function (cy, r, z, k) {
      var g = PRO.cyl(x, cy + z, 0, 0, r / 1.41421, 0, z, SP), d = '', i, N = k * 8, t, dr;
      g += PRO.stroke('M' + P([x - r + .6, cy + z * .62]) + ' A' + n(r - .6) + ',' + n(r / 2 - .3) + ' 0 0 0 ' + P([x + r - .6, cy + z * .62]), '#D98A80', 1.5, .75);
      for (i = 0; i <= N; i++) { t = Math.PI * (i / N - .5); dr = 2.6 + (1 - Math.cos(i / 8 * 2 * Math.PI)) * (1.1 + (Math.floor(i / 8) * 5 % 3) * .55); if (i < 4 || i > N - 4) dr = Math.min(dr, 3); d += ' L' + P([x + r * Math.sin(t), cy + r / 2 * Math.cos(t) + dr]); }
      g += '<path d="M' + P([x - r, cy]) + d + ' L' + P([x + r, cy]) + ' A' + r + ',' + r / 2 + ' 0 0 0 ' + P([x - r, cy]) + ' Z" fill="' + CR + '" stroke="' + LN + '" stroke-width=".9" stroke-linejoin="round"/>';
      return g + '<ellipse cx="' + n(x) + '" cy="' + n(cy + 1) + '" rx="' + n(r - 2.4) + '" ry="' + n(r / 2 - 1.4) + '" fill="#F6EFE4"/><ellipse cx="' + n(x) + '" cy="' + n(cy + .6) + '" rx="' + n(r - 2.8) + '" ry="' + n(r / 2 - 1.8) + '" fill="' + CR + '"/>';
    };
    s += tier(y + 12, 24, 16, 6);
    // small berries round the lower tier
    [-76, -48, -18, 18, 48, 76].forEach(function (d) { var t = d * Math.PI / 180, a = x + 19 * Math.sin(t), b = y + 12 + 9.5 * Math.cos(t); s += '<circle cx="' + n(a) + '" cy="' + n(b - 1) + '" r="1.9" fill="#E58F86" stroke="#B5574E" stroke-width=".6"/>'; });
    s += PRO.shade(x, y + 12, -8, 8, -8, 8, 0, .12) + tier(y, 14, 12, 4);
    if (o.frosting) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + .8) + '" rx="10.6" ry="5.2" fill="#C2E2B8" stroke="#7FA271" stroke-width=".8"/>' + PRO.stroke('M' + P([x - 7, y + 1.4]) + ' q3,-3 7,-1.6 q4,1.6 7,-.8', '#89C082', 1.3);
    s += PRO.stroke('M' + P([x + 1, y - 6]) + ' q2,-6 7,-7', '#6FA862', 1.3) + '<circle cx="' + n(x + 1) + '" cy="' + n(y - 3) + '" r="4.2" fill="#D56157" stroke="#A3453C" stroke-width=".8"/><circle cx="' + n(x - .4) + '" cy="' + n(y - 4.6) + '" r="1.2" fill="#fff" opacity=".8"/>';
    return wrapG('ido-cake', s, o);
  }
  G.cake = function (x, y) { return { x: x, y: y, a: 31, t: 31 }; };
  D.Cake = Cake;

  /* ---------- Camera (added for w11d11, long context) ---------- */
  // Camera: a security camera on a short post: an analogy for a layer that records the tokens it sees. The label on
  // the side says how much it keeps: the last hour (a window layer) or the whole day (a global layer). The lens looks
  // along U, toward the front right. o: label (short, such as '1 h'), mat (the body, default light grey), rec (true:
  // a red light on top), highlight, enter, dim. (x, y) is the top-face centre of the body; the base stands on the
  // floor at y + 40. Outline G.camera(x, y).
  function Camera(o) {
    o = o || {}; var x = o.x, y = o.y, F = y + 40, hu = 15, hv = 8, h = 12, s = '', body = o.mat || { top: '#F1F4F8', side: '#CDD6E2' }, c = toned(body);
    if (o.highlight) s += floorRing(x, F, 26);
    s += PRO.pool(x, F - 1, 15) + PRO.cyl(x, F, 0, 0, 8.4, 0, 4, toned('slab')) + PRO.rod('M' + P([x - 2, F - 5]) + ' V' + n(y + 14), 4, '#A9B4C8') + PRO.cyl(x - 2, y + 19, 0, 0, 3.6, 0, 5, { t: '#C3CDDC', l: '#B4BFD0', r: '#8F9CB4' });
    // the body, the lens in front of it, the hood over both
    s += prism(x, y, hu, hv, h, body, { shadow: false });
    s += '<g transform="' + onRight(x, y, hu + 2.6) + '"><g transform="translate(0 ' + n(h / 2 + .4) + ')">' + PRO.disc(5, 2.6, { f: '#66758F', s: '#55637F' }, -1) + '<circle r="3.7" fill="#3F4D6B"/><circle r="2.2" fill="#7FA6CC"/><circle cx="-1.2" cy="-1.3" r="1" fill="#fff"/></g></g>';
    s += PRO.box(x, y, -hu - .6, hu + 4.6, -hv - 1.4, hv + 1.4, -.6, 2.6, { t: c.t, l: PRO.mix(c.l, c.t, .3), r: PRO.mix(c.r, c.t, .2) }, { R: 3.2, f: 0 });
    if (o.rec !== false) { var q = Q(x, y - 2.6, -hu + 5, 0); s += '<circle cx="' + n(q[0]) + '" cy="' + n(q[1] - .6) + '" r="2.3" fill="#D56157" stroke="#A3453C" stroke-width=".7"/><circle cx="' + n(q[0] - .7) + '" cy="' + n(q[1] - 1.4) + '" r=".7" fill="#fff" fill-opacity=".8"/>'; }
    if (o.label != null && o.label !== '') s += '<g transform="' + onLeft(x, y, hv) + '">' + txt(0, h / 2 + 3, o.label, 7.5, { weight: 800, max: 2 * hu - 4 }) + '</g>';
    return wrapG('ido-camera', s, o);
  }
  G.camera = function (x, y) { return { x: x, y: y, a: 20, t: 40 }; };
  D.Camera = Camera;

  /* ---------- Outlines and catalog ---------- */
  G.person = function (x, y) { return { x: x, y: y, a: 20, t: 40 }; };
  G.docs = function (x, y) { return { x: x, y: y, a: 30, t: 16 }; };
  G.shelf = function (x, y) { return { x: x, y: y, a: 34, t: 50 }; };
  G.model = function (x, y) { return { x: x, y: y, a: 38, t: 14 }; };
  G.app = function (x, y) { return { x: x, y: y, a: 40, t: 30 }; };
  G.chunker = function (x, y) { return { x: x, y: y, a: 36, t: 26 }; };
  G.embedder = function (x, y) { return { x: x, y: y, a: 38, t: 28 }; };
  // the drum as drawn (Cylinder: radius 39.6, 42 high), so links stop at its side and geo.under clears its lower rim
  G.vdb = function (x, y) { return { x: x, y: y, a: 39.6, t: 42, parts: [drum(0, 0, 0, 39.6, 42)] }; };
  G.globe = function (x, y) { return { x: x, y: y, r: 24 }; };
  // the frame is a drum of radius 14 from the top disc (4 px over y) to the bottom disc (floor at y + 38)
  G.hourglass = function (x, y) { return { x: x, y: y, a: 16, t: 40, parts: [drum(0, 0, -4, 14, 42)] }; };
  G.tool = function (x, y) { return { x: x, y: y, a: 30, t: 18 }; };
  // the post and its base plate; the arm is left out (Stage turns a closed arm off the links, an open arm points up)
  G.gate = function (x, y) { return { x: x, y: y, a: 24, t: 30, parts: [{ hu: 5, hv: 5, t: 26 }, { z: 26, hu: 12, hv: 12, t: 4 }] }; };

  var CATALOG = [
    { name: 'Person', geo: 'person', what: 'a person: a user, customer, student, librarian, engineer, support agent, teacher, doctor, worker, or an AI agent (role bot); can hold a phone, a book or a laptop', roles: Object.keys(ROLES) },
    { name: 'Docs', geo: 'docs', what: 'documents, pages, a corpus, a knowledge base input' },
    { name: 'Shelf', geo: 'shelf', what: 'a handbook, a library, stored knowledge' },
    { name: 'Model', geo: 'model', what: 'an LLM or any trained model' },
    { name: 'App', geo: 'app', what: 'your code, a backend, an API you write' },
    { name: 'Chunker', geo: 'chunker', what: 'a step that splits text into pieces' },
    { name: 'Embedder', geo: 'embedder', what: 'an embedding model: text in, numbers out' },
    { name: 'VectorDB', geo: 'vdb', what: 'a vector store; points close together mean close topics' },
    { name: 'Globe', geo: 'globe', what: 'the public web, training data' },
    { name: 'Hourglass', geo: 'hourglass', what: 'something slow: training, a batch job, a wait' },
    { name: 'Tool', geo: 'tool', what: 'a function your code runs when the model asks: a tool, a lookup, an action' },
    { name: 'Gate', geo: 'gate', what: 'a check in your code before an action: permission, input check, human sign-off, a login (state closed | open)' },
    { name: 'Brick', geo: 'brick', what: 'a toy brick: a byte or a token piece; n studs, a longer brick is a merged token (label on its side)' },
    { name: 'Odds', geo: 'odds', what: 'a bar chart of next-token odds: one bar per token, kept and picked bars (links reach its ends along V, or along U for a falling series)' },
    { name: 'Budget', geo: 'budget', what: 'a context window as a tray with a hard end wall: parts fill it, overflow lies beside its far end in red (links reach its ends along V)' },
    { name: 'MeaningMap', geo: 'meaningMap', what: 'an embedding space squashed to two dimensions: pins for texts, arrows for vectors from the centre, an angle arc for cosine similarity (links reach its sides along U or V)' },
    { name: 'PairGrid', geo: 'pairGrid', what: 'the attention pattern: an n x n tile with one cell per pair of tokens (rows look, columns are looked at); with mask, only the lower triangle fills; pat draws any mask, such as a window or sinks (links reach its sides along U or V)' },
    { name: 'Form', geo: 'form', what: 'a paper form on a clipboard: a JSON schema, a test case, a ticket, a checklist, a scorecard (rows with tick or cross marks)' },
    { name: 'Receipt', geo: 'receipt', what: 'a slip from a till: an itemized cost, a trace as an itemized statement, an answer with its sources' },
    { name: 'Ledger', geo: 'ledger', what: 'an open log book, append only: a trace log, event history, audit record, durable agent history, write-ahead log, saved threads' },
    { name: 'Bucket', geo: 'bucket', what: 'a token bucket: a rate limit or a quota (fill level, a token dripping in)' },
    { name: 'Conveyor', geo: 'conveyor', what: 'a belt with boxes: a pipeline, a queue, a batch, an ingest job, a CI run (links reach its ends along its axis)' },
    { name: 'Trays', geo: 'trays', what: 'a sorting rack with cubbies: classes or intents, IVF clusters, the routes a router picks (the cubby hit is green)' },
    { name: 'Signpost', geo: 'signpost', what: 'a router: arrow boards along the axes, the route taken in green' },
    { name: 'Funnel', geo: 'funnel', what: 'many in, few out: retrieve wide then rerank, a top-k cut, a filter, a threshold' },
    { name: 'Lens', geo: 'lens', what: 'a magnifying glass: search, a close look at traces, error analysis, a reviewer reading one case' },
    { name: 'Scales', geo: 'scales', what: 'a balance: a judge, a comparison, a pairwise eval, a trade-off (tilt and an item on each pan)' },
    { name: 'Gauge', geo: 'gauge', what: 'a dial with green, yellow and red zones: a metric against a limit, a budget cap, an error rate, a latency target' },
    { name: 'Stopwatch', geo: 'stopwatch', what: 'measured time: latency, time to first token, a timeout, a deadline (value shows the time used)' },
    { name: 'Coins', geo: 'coins', what: 'stacks of coins: a cost, a price per call, a budget; a taller stack costs more' },
    { name: 'Dice', geo: 'dice', what: 'chance: sampling above temperature 0, a run that can differ, trials for pass@k' },
    { name: 'Vault', geo: 'vault', what: 'a safe: secrets, API keys, private data, PII' },
    { name: 'Key', geo: 'key', what: 'an API key, a token, a permission, a login (on a low stand; stand false lays it flat)' },
    { name: 'Card', geo: 'card', what: 'a payment card with a masked number: PII, card data, a payment (on a low stand; stand false lays it flat)' },
    { name: 'Gpu', geo: 'gpu', what: 'a graphics card and its memory: weights and KV cache must both fit (memory bar on the long side)' },
    { name: 'Container', geo: 'container', what: 'a shipping container: a container image, a deploy, a sealed and versioned package' },
    { name: 'Socket', geo: 'socket', what: 'a power strip: one standard plug for many tools (MCP), a slot for an adapter (plugs in some sockets)' },
    { name: 'Table', geo: 'table', what: 'rows and columns: a database table, a dataset, a test set, a results grid (header, a lit row, pass or fail per row)' },
    { name: 'Podium', geo: 'podium', what: 'a ranking: a leaderboard, a benchmark, reranked results, the best of several runs' },
    { name: 'Photo', geo: 'photo', what: 'a framed picture: an image as input, a screenshot, a scanned page' },
    { name: 'Mic', geo: 'mic', what: 'a desk microphone: speech as input, a voice agent, a recorded call' },
    { name: 'Chunks', geo: 'chunks', what: 'index cards cut from one document, in a row: chunks; section colours, a mixed card is a bad cut, amber overlap, a header band (links reach its ends along V)' },
    { name: 'Cake', geo: 'cake', what: 'a two-tier cake on a plate: an analogy for a finished product that you can use but not bake again without its recipe (open weights); frosting adds a change on top, such as a fine-tune' },
    { name: 'Camera', geo: 'camera', what: 'a security camera on a post: an analogy for a layer that records; its label says what it keeps (the last hour: a window layer; the whole day: a global layer)' },
    { name: 'Sequence', geo: null, kind: 'flat', what: 'flat 2D, who says what and when: actors on top, lifelines down, numbered messages (solid request, dashed reply, a loop for a call to itself), phase bands; reveal with upto (scene grid: false)' },
    { name: 'Flowchart', geo: null, kind: 'flat', what: 'flat 2D, decisions and if-then logic: rounded start and end, boxes for steps, diamonds for questions, yes and no branches (scene grid: false)' },
    { name: 'Tiles', geo: null, kind: 'flat', what: '2.5D step journey: numbered cards with a thick edge for a short ordered process; active card lifts, done cards get a tick (scene grid: false)' },
    { name: 'Stack', geo: 'stack', kind: 'iso', what: 'layers as floating slabs, each relies on the one below (a protocol stack, a context build-up, a platform); explode: true shows the parts of one thing' },
    { name: 'Spot', geo: null, kind: 'flat', what: 'a numbered marker for an analogy scene: number the parts of the picture, then name them in pills (the key)' },
    { name: 'Say', geo: null, what: 'a chat message: anything a person or a bot says (bright, with an avatar; from person | bot, verdict right | wrong)' },
    { name: 'Device', geo: 'device', what: 'a laptop on a desk (core)' },
    { name: 'Server', geo: 'server', what: 'a rack of machines: a server, a data center, a cloud (units)' },
    { name: 'Block', geo: 'block', what: 'a box with an icon and a name on it: a service, an app, a step, any part with no picture of its own (label, icon, mat, a, t)' },
    { name: 'Slab', geo: 'slab', what: 'a flat stand under other things: a group, a layer, a platform (a, t, mat)' },
    { name: 'Cylinder', geo: 'drum', what: 'a plain database or cache (core)' }
  ];
  Object.assign(D, { Person: Person, Docs: Docs, Shelf: Shelf, Model: Model, App: App, Chunker: Chunker, Embedder: Embedder, VectorDB: VectorDB, Globe: Globe, Hourglass: Hourglass, Tool: Tool, Gate: Gate, Say: Say,
    library: CATALOG, roles: Object.keys(ROLES), prism: prism, cyl: cyl });
})();
