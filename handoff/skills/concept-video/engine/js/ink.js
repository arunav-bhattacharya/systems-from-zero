/* The drawn style (owner, 25 December 2026): people as editorial drawings, simple things with a thin ink line, titles in the colour of the hero title.
   It works with "style": 2 in cv.json or story.json. Without it, this file changes nothing: old films stay as they are.
   The pictures lie in assets/people of the plugin, and in the folder "people" of cv.json for a site's own people. cv.py writes the list into window.PEOPLE.
   How to use it: references/people.md and references/opening.md.
     KIT.ink.room(id, place, side, o, lids)   the person in a place, calm and worried (id + 'q')
     KIT.ink.box(pose, w, h, o), .word(...)   a drawn box and a word that stands exactly on it
     KIT.ink.piece, .fade, .blink, .lids      movement; KIT.ink.src(name) the address of a picture, for example 'glass-panel' */
(function () {
  var I = KIT.ink = {}, NEW = (CV.style || 1) > 1, INK = '#24304A', RAD = Math.PI / 180, f = function (v) { return Math.round(v * 100) / 100; }, PE = window.PEOPLE || { figures: {}, files: {} };
  I.src = function (name) { var u = PE.files[name]; if (!u) throw new Error('no picture with the name ' + name + ' in assets/people. There are: ' + Object.keys(PE.files).join(', ')); return u; };
  // front, its light line, side
  var COL = I.COL = { glass: ['#F1F6FD', '#FFFFFF', '#C7D7EC'], blue: ['#4573C1', '#86A9E2', '#2D5296'], clay: ['#C0614A', '#DF9A86', '#8E3F2E'], slate: ['#6B7890', '#A3AEC1', '#48546B'], white: ['#FFFFFF', '#FFFFFF', '#D5DEEC'], blush: ['#F1D3CA', '#FFFFFF', '#CFA092'], sky: ['#D3E2F7', '#FFFFFF', '#A4BEE2'], mist: ['#E6EDF7', '#FFFFFF', '#BCCADF'], steel: ['#A9BFE0', '#DCE7F7', '#7793BF'], navy: ['#24406F', '#6B86B5', '#152A4E'] };
  // a point of the box -> a point of the page
  // Nothing is tilted (owner, 25 December: "The tilted stack of messages doesn't look good"). A pose with a small turn is drawn straight: the front stands upright, each line is level, and the depth goes up behind it
  // as a narrow top side, a little narrower at the back. A strong turn (a coin that lies on the floor, a page that falls) stays. "tilt": 1 in story.json gives the old view
  var flat = I.flat = function (p) { return NEW && !CV.tilt && Math.abs(p.rx || 0) <= 16 && Math.abs(p.ry || 0) <= 26; }, UP = .3;
  var at = I.at = function (p, x, y, z) { if (flat(p)) { var m = 1500 / (1500 - z); return [p.x + x * m, p.y + y + z * UP]; } var a = (p.ry || 0) * RAD, b = (p.rx || 0) * RAD, X = x * Math.cos(a) + z * Math.sin(a), Z = z * Math.cos(a) - x * Math.sin(a), Y = y * Math.cos(b) - Z * Math.sin(b); Z = y * Math.sin(b) + Z * Math.cos(b); var k = 1500 / (1500 - Z); return [640 + (p.x + X - 640) * k, 302.4 + (p.y + Y - 302.4) * k]; };
  var round = function (w, h, r) { var o = [], q = [[w / 2 - r, h / 2 - r, 0], [r - w / 2, h / 2 - r, 90], [r - w / 2, r - h / 2, 180], [w / 2 - r, r - h / 2, 270]]; q.forEach(function (c) { for (var i = 0; i <= 10; i++) { var a = (c[2] + i * 9) * RAD; o.push([c[0] + r * Math.cos(a), c[1] + r * Math.sin(a)]); } }); return o; };
  var path = function (P) { return 'M' + P.map(function (q) { return f(q[0]) + ' ' + f(q[1]); }).join('L') + 'Z'; };
  var hull = function (P) { P = P.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }); var c = function (o, a, b) { return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); }, half = function (Q) { var h = []; Q.forEach(function (p) { while (h.length > 1 && c(h[h.length - 2], h[h.length - 1], p) <= 0) h.pop(); h.push(p); }); h.pop(); return h; }; return half(P).concat(half(P.reverse())); };
  // paper grain: the same dots at each render (its own number generator, no Math.random). It comes into the page with the first box
  var made = 0, grain = function () {
    if (made++) return; var c = document.createElement('canvas'), x = c.getContext('2d'), s = 20261225, r = function () { s = (s * 1664525 + 1013904223) >>> 0; return s / 4294967296; }, i; c.width = c.height = 256;
    var D = x.createImageData(256, 256); for (i = 0; i < D.data.length; i += 4) { var v = r(); D.data[i] = D.data[i + 1] = D.data[i + 2] = v > .5 ? 255 : 12; D.data[i + 3] = Math.pow(Math.abs(v - .5) * 2, 3) * 26; } x.putImageData(D, 0, 0);
    document.body.insertAdjacentHTML('afterbegin', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><pattern id="inkG" width="128" height="128" patternUnits="userSpaceOnUse"><image width="128" height="128" href="' + c.toDataURL() + '"/></pattern></defs></svg>');
  };
  I.box = function (p, w, h, o) {
    o = o || {}; grain(); var C = COL[o.c || 'glass'], R = o.r || 16, d = o.d === undefined ? 12 : o.d, F = round(w, h, R), z = o.z || 0, M = o.at || [0, 0, 0], on = function (P, Z) { return P.map(function (q) { return at(p, q[0] + M[0], q[1] + M[1], Z + M[2]); }); }, a = on(F, z), b = on(F, z - d), k = o.in || 4, L = '';
    var line = function (P, col, W, op) { return '<path d="' + P + '" fill="none" stroke="' + col + '" stroke-width="' + W + '" stroke-linejoin="round" stroke-linecap="round"' + (op ? ' stroke-opacity="' + op + '"' : '') + '/>'; };
    var H = path(hull(a.concat(b))), A = path(a), inner = round(w - 2 * k, h - 2 * k, R - k), top = inner.slice(24, 42);      // the light line runs along the upper edge only
    if (o.glint) { var g = function (u, t) { var X0 = -w / 2 + 20 + u, Y0 = -h / 2 + 9; return path([[X0 + 34, Y0], [X0 + 34 + t, Y0], [X0 + t - 20, Y0 + 54 + 34], [X0 - 20, Y0 + 54 + 34]].map(function (q) { return at(p, Math.max(q[0], -w / 2 + 9), q[1], z); })); }; L = '<path d="' + g(0, 15) + g(24, 6) + '" fill="#fff" fill-opacity=".95"/>'; }
    return '<path d="' + H + '" fill="' + C[2] + '"/><path d="' + A + '" fill="' + C[0] + '"/><path d="' + H + '" fill="url(#inkG)"/>' + L + line('M' + on(top, z).map(function (q) { return f(q[0]) + ' ' + f(q[1]); }).join('L'), C[1], 1.6, .9) + line(A, INK, 1.1, .75) + line(H, INK, 1.5);
  };
  // ---- parts of an opening, inside KIT.studio.part
  // the person in a place: two pictures of the whole page, <place>-1 calm and <place>-2 worried (id + 'q'). side: where the person is; the other side runs out into the white page. lids: closed eyes for a blink, [calm, worried]. o.dx: the picture moves so many units to its edge (80 for a laptop that a thing would cover; minus on the left side)
  I.room = function (id, place, side, o, lids) {
    lids = lids || []; var DX = (o && o.dx) || 0, im = function (n, i, lid) { return '<div class="a"' + (i ? ' id="' + i + '"' : '') + ' style="inset:0"><img src="' + I.src(place + '-' + n) + '" style="position:absolute;left:' + DX + 'px;top:0;width:1280px;height:720px">' + (lid ? '<div class="a" id="' + (i || id) + 'l" style="inset:0;opacity:0">' + I.svg(lid) + '</div>' : '') + '</div>'; };
    return KIT.studio.part('<div class="a" style="inset:0;-webkit-mask-image:linear-gradient(' + (side === 'left' ? '90deg,#000 0%,#000 46%,transparent 57%' : '270deg,#000 0%,#000 51%,transparent 64%') + ')"><div class="a" id="' + id + '" style="inset:0;transform-origin:' + (side === 'left' ? 18 : 82) + '% 100%">' + im(1, '', lids[0]) + im(2, id + 'q', lids[1]) + '</div></div>', o);
  };
  // closed eyes, drawn over open ones. eyes = [[points of the open eye], [three points of the closed line]], ...; skin = the colour of the lid
  I.lids = function (eyes, skin) { return eyes.map(function (e) { var q = e[1]; return '<path d="' + path(e[0]) + '" fill="' + skin + '" stroke="' + skin + '" stroke-width="2.4" stroke-linejoin="round"/><path d="M' + q[0] + 'Q' + q[1] + ' ' + q[2] + '" fill="none" stroke="#2A1C17" stroke-width="2" stroke-linecap="round"/>'; }).join(''); };
  // blinks at these seconds of the step. The time check does not count them
  I.blink = function (id, at, D) { var F = [{ opacity: 0, offset: 0 }]; at.forEach(function (s) { var q = s * 1000 / D; F.push({ opacity: 0, offset: q }, { opacity: 1, offset: q + 45 / D }, { opacity: 1, offset: q + 125 / D }, { opacity: 0, offset: q + 185 / D }); }); F.push({ opacity: 0, offset: 1 }); KIT.el(id).animate(F, { duration: D }).id = 'drift'; };
  // a piece that moves as one. x, y: its middle on the page, for turns and growth
  I.piece = function (id, q, s) { return '<div class="a" id="' + id + '" style="inset:0;transform-origin:' + f(q[0]) + 'px ' + f(q[1]) + 'px">' + s + '</div>'; };
  I.fade = function (id, mv, a, ms, from, to) { var e = KIT.el(id); e.style.opacity = to; if (mv) e.animate([{ opacity: from }, { opacity: to }], { duration: ms * KIT.RATE, delay: Math.max(0, a) * KIT.RATE, fill: 'backwards', easing: 'ease-in-out' }); };
  I.svg = function (s) { return '<svg style="position:absolute;left:0;top:0;overflow:visible" width="1280" height="720">' + s + '</svg>'; };
  I.word = function (p, t, dy, z, fs, col, dx) { if (flat(p)) { p = { x: p.x, y: p.y + z * UP }; z = 0; } return '<div class="a" style="inset:0;perspective:1500px;perspective-origin:50% 42%"><div class="a d3" style="left:0;top:0;transform:translate3d(' + p.x + 'px,' + p.y + 'px,0) rotateX(' + (p.rx || 0) + 'deg) rotateY(' + (p.ry || 0) + 'deg) translate3d(' + (dx || 0) + 'px,' + dy + 'px,' + z + 'px)"><div class="a" style="left:-150px;top:-40px;width:300px;height:80px;display:flex;align-items:center;justify-content:center;white-space:nowrap;font-size:' + fs + 'px;font-weight:600;letter-spacing:-.01em;color:' + (col || '#fff') + '"><span class="t">' + t + '</span></div></div></div>'; };
  if (!NEW) return;

  // ---- the titles: black that runs into navy and blue, as in the hero title. The gradient is as wide as the title itself
  document.body.insertAdjacentHTML('afterbegin', '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><linearGradient id="heroT" x1="0" y1="0" x2="1" y2=".12"><stop offset="0" stop-color="#000000"/><stop offset=".3" stop-color="#050A18"/><stop offset=".68" stop-color="#0F2A60"/><stop offset="1" stop-color="#2352AE"/></linearGradient></defs></svg><style>text.title{fill:url(#heroT)!important}</style>');

  // ---- the people. One function draws nearly every person of the films (PRO.K.Figure). Here it gives back a drawing at the same place and height.
  // A named person is known by the look of KIT.CAST, so no scene changes. A person without a name is played by somebody of the fixed set (owner: about 50 people are enough for all lessons, reuse them): auto() takes the one
  // who fits best and has no other part in this film, always the same one. The look can also name the drawing itself: who: 'bank', nr: 2, or who: 'Leo'.
  // Who sits with legs has a drawing from the groups sit and sit2 (see SEATED). A child has none: the old figure stands there. cv.py DIR people prints who plays whom, and what is missing
  var P = PRO, K = P.K, OLD = K.Figure, L = PE.figures, H = 88, POSE = { phone: 2, think: 3, type: 4, carry: 4, hold: 4, work: 4 }, same = function (a, b) { return a && b && a.top === b.top && a.hair === b.hair; }; window.NODRAW = []; window.PLAYS = {};
  var AB = PE.about || {}, USED = PE.used || [], got = {}, rgb = function (h) { return [1, 3, 5].map(function (i) { return parseInt((h || '#C99B7C').slice(i, i + 2), 16); }); };
  var auto = function (o) {
    var key = [o.top, o.hair, o.skin].join('|'); if (got[key]) return got[key];
    var sex = o.long || o.bun || /bob|long|bun|tail|pony/.test(o.cut || '') || /dress|blouse/.test(o.wears || '') ? 'f' : /curly|afro/.test(o.cut || '') && !o.beard ? '' : 'm', h = rgb(o.hair || '#3A2F2B'), old = Math.min.apply(0, h) > 105 && Math.max.apply(0, h) - Math.min.apply(0, h) < 40, sk = rgb(o.skin), taken = Object.keys(got).map(function (k) { return got[k]; }), best = null, low = 99;
    // customers (cu1 and on) come only by name, with who: 'cu4'. So a new face in the list never changes the people of a film that was checked
    Object.keys(AB).forEach(function (n) { var a = AB[n]; if (!L[n] || USED.indexOf(n) > -1 || /^cu\d/.test(n)) return; var c = rgb(a.skin), v = (sex && a.sex !== sex ? 5 : 0) + ((a.age === 'o') !== old ? 2.5 : 0) + (Math.abs(c[0] - sk[0]) + Math.abs(c[1] - sk[1]) + Math.abs(c[2] - sk[2])) / 60 + (taken.indexOf(n) > -1 ? 4 : 0) + (a.only && o.hat !== a.only ? 9 : 0); if (v < low) { low = v; best = n; } });
    return got[key] = best;
  };
  var who = function (o) { var c = KIT.CAST || {}, k; if (o.who) return [o.who, o.nr || 1]; for (k in c) if (same(c[k], o)) return [k]; k = auto(o); if (k) { var r = ['coat', 'apron', 'hat', 'headset', 'steth'].filter(function (q) { return o[q]; }).join(' '); window.PLAYS[KIT.step + '|' + o.top + '|' + k + '|' + r] = 1; return [k]; } return null; };
  var pose = function (o) { return o.mood === 'sad' ? 3 : POSE[o.pose] || 1; };
  var pic = I.figure = function (x, y, name, i, o) {
    var q = L[name][i - 1], w = q.w / q.h * H, m = (q.left ? -1 : 1) * (o.flip ? -1 : 1);
    if (o.sit) { var id = P.newId(); return '<defs><clipPath id="' + id + '"><rect x="-40" y="' + (-7 - H) + '" width="80" height="' + (H - 16) + '"/></clipPath></defs><g transform="translate(' + f(x) + ' ' + f(y) + ') scale(1.06)"><g clip-path="url(#' + id + ')"><g transform="scale(' + m + ' 1)"><image href="' + q.src + '" x="' + f(-q.fx * w) + '" y="' + f(-4.4 - H) + '" width="' + f(w) + '" height="' + H + '"/></g></g></g>'; }
    return '<g transform="translate(' + f(x) + ' ' + f(y) + ') scale(1.06)"><ellipse class="iso-shadow" cx="1" cy="0" rx="13.6" ry="4.6" fill="#1B2B4D" fill-opacity=".2" filter="url(#soft2)"/><g transform="scale(' + m + ' 1)"><image href="' + q.src + '" x="' + f(-q.fx * w) + '" y="' + f(2.6 - H) + '" width="' + f(w) + '" height="' + H + '"/></g></g>';
  };
  // who sits with legs: eight named people have their own seated drawing (NAMED); for a person without a name one of eight others, by sex, age and skin, each one time in a film; or who: 'sit', nr: 3. The scene draws the chair: the seat lies at y -33, the back of the hip at x -9
  var SEATED = [['sit', 1, 'f', 0, '#E9BF9E'], ['sit', 2, 'm', 0, '#C08A5E'], ['sit', 3, 'f', 1, '#EBC0A0'], ['sit', 4, 'm', 0, '#E8BE98'], ['sit2', 1, 'f', 0, '#8A583C'], ['sit2', 2, 'm', 1, '#DDAE8C'], ['sit2', 3, 'f', 0, '#EBC3A4'], ['sit2', 4, 'm', 0, '#6B4430']], sat = {};
  var NAMED = { Mia: ['sit3', 1], Nina: ['sit3', 2], Alice: ['sit3', 3], Rosa: ['sit3', 4], Kate: ['sit4', 1], Sam: ['sit4', 2], Olivia: ['sit4', 3], Zoe: ['sit4', 4] }, SEAT = { sit: .655, sit2: .647, sit3: .68, sit4: .69 };      // SEAT: where the underside of the leg lies, in parts of the height
  var seated = function (x, y, o) {
    var key = [o.top, o.hair, o.skin].join('|'), g = /^sit/.test(o.who || '') ? [o.who, o.nr || 1] : sat[key];
    if (!g) { var c = KIT.CAST || {}, n = null, k; for (k in c) if (same(c[k], o)) n = k; if (n) g = NAMED[n]; if (n && !g) return null;      // eight named people have a seated drawing; the others stand, or sit behind a table (sit: 1)
      var sex = o.long || o.bun || /bob|long|bun|tail|pony/.test(o.cut || '') || /dress|blouse/.test(o.wears || '') ? 'f' : 'm', h = rgb(o.hair || '#3A2F2B'), old = Math.min.apply(0, h) > 105 && Math.max.apply(0, h) - Math.min.apply(0, h) < 40 ? 1 : 0, sk = rgb(o.skin), low = 99;
      if (!g) SEATED.forEach(function (q) { var d = rgb(q[4]), v = (q[2] !== sex ? 5 : 0) + (q[3] !== old ? 2.5 : 0) + (Math.abs(d[0] - sk[0]) + Math.abs(d[1] - sk[1]) + Math.abs(d[2] - sk[2])) / 60 + (Object.keys(sat).some(function (t) { return sat[t] === q; }) ? 4 : 0); if (L[q[0]] && v < low) { low = v; g = q; } });
      if (!g) return null; sat[key] = g; }
    var q = L[g[0]] && L[g[0]][g[1] - 1], E = SEAT[g[0]] || .66, T = 47.6 / E; if (!q) return null; var w = q.w / q.h * T; if (/^sit2?$/.test(g[0])) window.PLAYS[KIT.step + '|' + (o.top || '') + '|' + g[0] + ' ' + g[1] + '|'] = 1;
    return '<g transform="translate(' + f(x) + ' ' + f(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '"><image href="' + q.src + '" x="' + f(-9 - .05 * w) + '" y="' + f(-33 - E * T) + '" width="' + f(w) + '" height="' + T + '"/></g>';
  };
  K.Figure = function (x, y, o) { o = o || {}; if (!o.child && o.sit && o.sit !== 1) { var se = seated(x, y, o); if (se) return se; } var p = o.child || o.sit && o.sit !== 1 ? null : who(o); if (!p || !L[p[0]] || !L[p[0]][(p[1] || pose(o)) - 1]) { window.NODRAW.push([KIT.step, (p || ['no name'])[0], o.child ? 'child' : o.sit ? 'sits with legs' : o.pose || 'stand', o.top || '']); return OLD(x, y, o); } return pic(x, y, p[0], p[1] || pose(o), o); };
  // people of the store that are an object of their own
  [['Builder', 'site', 1], ['Inspector', 'site', 2]].forEach(function (q) { if (L[q[1]]) K[q[0]] = function (x, y, o) { return pic(x, y, q[1], q[2], o || {}); }; });
  // next to cards and code: a round portrait, as in the contacts of a phone. The face is three times as large as in a standing person
  var bust = I.portrait = function (x, y, z, name, i, o) {
    var q = L[name][i - 1], R = 42 * z, cy = y - 43 * z, h = R * 2 / .37, w = q.w / q.h * h, id = P.newId(), m = (q.left ? -1 : 1) * (o.flip ? -1 : 1);
    return '<defs><clipPath id="' + id + '"><circle cx="0" cy="0" r="' + f(R) + '"/></clipPath><linearGradient id="' + id + 'g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#F7FAFE"/><stop offset="1" stop-color="#D3E1F6"/></linearGradient></defs><g transform="translate(' + f(x) + ' ' + f(cy) + ')"><circle r="' + f(R + 4) + '" cy="3" fill="#1C3A78" fill-opacity=".13" filter="url(#soft2)"/><circle r="' + f(R + 3.5) + '" fill="#fff" stroke="#D5DEEC" stroke-width="1.2"/><circle r="' + f(R) + '" fill="url(#' + id + 'g)"/><g clip-path="url(#' + id + ')"><g transform="scale(' + m + ' 1)"><image href="' + q.src + '" x="' + f(-q.hx * w) + '" y="' + f(-R * .8) + '" width="' + f(w) + '" height="' + f(h) + '"/></g></g></g>';
  };
  var W0 = KIT.work.who; KIT.work.who = function (name, x, y, z, o, q, tag) { q = q || {}; if (!L[name]) return W0(name, x, y, z, o, q, tag); return KIT.part(KIT.halo(x, y - 43 * z, 48 * z + 3, 48 * z + 3) + '<g class="obj">' + bust(x, y, z, name, pose(q), q) + '</g>' + (tag === 0 ? '' : KIT.label(x, y + 40, tag || name)), o); };
})();
