/* The look of the opening scene (step 1): a white studio. One light, one person near the viewer, one large object of glass, one warm card (clay) that carries the meaning.
   Almost no shadow: a solid side and one faint shade on the floor show the depth. The example: w02d3 "Context window".
   Everything here is HTML with real depth inside a part of the step, so the words of the voice time it as usual. Give `bare: 1` in the result of the step.
     k.studio.part(html, {on, off, wait}, pop)    a part. pop = the transform that it comes from, for example 'scale(.7)'; [x, y] in pop.at is its fixed point
     k.studio.scene(html, o)                      a part with a camera: things in it have x, y (the page) and z (toward the viewer)
     k.studio.move(id, moving, [[ms, pose, easing], ...])   a pose: {x, y, z, rx, ry, rz, s, o}. x, y is the middle of the thing
     k.studio.on(pose, {x, y, z})                 the pose of a thing that stands in or on another one (its own middle is 0, 0)
     k.studio.sway(id, ms, keys)                  a slow movement during the whole step. The time check does not count it */
(function () {
  var k = KIT, KP = k.work.KP, n = 0, MW = {}, st = k.studio = {};
  var KIND = {      // front (light, middle, dark), side, ink
    hot: ['#DB836D', '#CF6D57', '#C15E4A', '#A14B3A', '#fff'],
    me: ['#76A7F0', '#5B91E6', '#4680DB', '#3767B8', '#fff'],
    you: ['#FFFFFF', '#FFFFFF', '#F7F9FC', '#B4B9C4', '#1B2438']
  };
  st.KIND = KIND;
  var face = function (c, a) { c = KIND[c] || c; return 'linear-gradient(' + (a || 168) + 'deg,' + c[0] + ' 0%,' + c[1] + ' 52%,' + c[2] + ' 100%)'; };
  st.face = face;
  st.tw = function (t, z, w) { var q = t + z + '/' + w; if (!MW[q]) { var h = document.createElement('div'), e = document.createElement('span'); h.className = 'sl'; h.style.cssText = 'position:absolute;left:-9999px;top:0'; e.style.cssText = 'white-space:nowrap;font-size:' + z + 'px;font-weight:' + w; e.textContent = t; h.append(e); document.body.append(h); MW[q] = e.getBoundingClientRect().width; h.remove(); } return MW[q]; };
  st.part = function (s, o, pop) { return k.part('<foreignObject x="0" y="0" width="1280" height="720"><div class="sl">' + (pop ? '<div class="sp a" style="inset:0;--from:' + (pop.from || pop) + ';transform-origin:' + (pop.at ? pop.at[0] + 'px ' + pop.at[1] + 'px' : '50% 50%') + '">' + s + '</div>' : s) + '</div></foreignObject>', KP(Object.assign({}, o, { cls: 'lk keep' }))); };
  st.scene = function (s, o, id, cam) { if (/^s\d+$/.test(id || '')) throw new Error('the scene id ' + id + ' belongs to a step of the film: take another one, such as sc12'); if (id && s.indexOf('id="' + id + '"') > -1) throw new Error('the scene and a block in it have the same id: ' + id); return st.part('<div class="a" style="inset:0;perspective:' + (cam ? cam[0] : 1500) + 'px;perspective-origin:' + (cam ? cam[1] : '50% 42%') + '"><div class="a d3" style="inset:0"' + (id ? ' id="' + id + '"' : '') + '>' + s + '</div></div>', o); };
  // In a step that explains, a thing stands straight: a small turn to the side (ry up to 26) is 0, so its edges are level, and the depth comes from rx (owner, 2026-12-25). A large turn is a motion: it stays, and runs out to 0.
  // The opening keeps its turned object. "straight": false in story.json or cv.json gives the turn back
  var side = st.side = function (ry) { var a = Math.abs(ry || 0); return !CV.straight || KIT.step < 2 || a >= 90 ? ry || 0 : a <= 26 ? 0 : (ry < 0 ? -1 : 1) * (a - 26) * 90 / 64; };
  var css = function (p) { return 'translate3d(' + (p.x || 0) + 'px,' + (p.y || 0) + 'px,' + (p.z || 0) + 'px) rotateX(' + (p.rx || 0) + 'deg) rotateY(' + side(p.ry) + 'deg) rotateZ(' + (p.rz || 0) + 'deg) scale(' + (p.s === undefined ? 1 : p.s) + ')'; };
  // the opacity is an animation of its own, and it goes away when the thing is fully there: an opacity animation that stays, also at 1, makes the depth of a thing flat
  var FADE = {};
  var play = function (id, keys, D, off, name) { var a = k.el(id).animate(keys.map(function (q, i) { return { transform: css(q[1]), offset: off[i], easing: q[2] || 'linear' }; }), { duration: D, fill: 'forwards' }); if (name) a.id = name; };
  // A thing with thickness is flat as long as its opacity is under 1, and also while an opacity animation waits. So its fade is short (QUICK ms): in at the start of its way, out at the end, and the animation is made only at its moment
  var QUICK = 120, solid = function (e) { return e.querySelectorAll(':scope > .lay').length > 1 || !!(e.lastElementChild && e.id && e.lastElementChild.id === e.id + 'r'); };
  var stop = function (id) { var f = FADE[id]; if (f) (f.pop ? f : [f]).forEach(function (a) { if (a.cancel) a.cancel(); else clearTimeout(a); }); FADE[id] = null; };
  var fade = function (id, moving, keys, T) {
    stop(id);
    var e = k.el(id), o = keys.map(function (q) { return q[1].o === undefined ? 1 : q[1].o; }), n = o.length - 1, P = [[0, o[0]]], i, a, b, Q = QUICK * k.RATE;
    if (!moving) { if (o[n] < 1) FADE[id] = e.animate([{ opacity: o[n] }, { opacity: o[n] }], { duration: 1, fill: 'forwards' }); return; }
    var deep = solid(e), all = FADE[id] = [];
    for (i = 0; i < n; i++) {
      if (deep && o[i] === 0 && o[i + 1] >= 1 && T[i + 1] - T[i] > Q) P.push([T[i] + Q, 1]);
      if (deep && o[i] >= 1 && o[i + 1] === 0 && T[i + 1] - T[i] > Q) P.push([T[i + 1] - Q, 1]);
      P.push([T[i + 1], o[i + 1]]);
    }
    for (a = 0; a < P.length; a = b + 1) {      // each time in which it is not fully there is one animation
      b = a; if (P[a][1] >= 1 && (a === P.length - 1 || P[a + 1][1] >= 1)) continue;
      while (b < P.length - 1 && !(b > a && P[b][1] >= 1)) b++;
      (function (R, last) {
        var t0 = R[0][0], D = R[R.length - 1][0] - t0 || 1, run = function () { all.push(e.animate(R.length > 1 ? R.map(function (q) { return { opacity: q[1], offset: Math.min(1, (q[0] - t0) / D) }; }) : [{ opacity: R[0][1] }, { opacity: R[0][1] }], { duration: D, fill: last < 1 ? 'forwards' : 'none' })); };
        if (t0 > 0) all.push(setTimeout(run, t0)); else run();
      })(P.slice(a, b + 1), P[b][1]);
      if (P[b][1] >= 1 && b < P.length - 1 && P[b + 1][1] < 1) b--;      // it goes out again at once
    }
  };
  // the times stay in order: with the real voice a word can come earlier than the estimate, and a time under 0 stops the browser
  // in a step that explains, nothing moves over the title or over the step counter: a fall or a hop starts just below them when its thing stands there. The opening has no title
  st.clear = function (id, keys) {
    var e = k.el(id), g = e && e.closest('#stage > svg'), P = keys[keys.length - 1][1]; if (!g || g.id === 's0' || !e.offsetHeight || P.y === undefined || !g.querySelector('text.title')) return keys;
    var s = P.s === undefined ? 1 : P.s, w = e.offsetWidth / 2 * s, h = e.offsetHeight / 2 * s + 10, right = 108 + k.tw2(CV.titles[+g.id.slice(1)], 32, 700), low = 82;
    // a fall starts with nothing to see (o: 0). It starts lower than a hop: the scene can stand 14 higher, and a thick block shows its top side, about 15 more. A thing that rests high fades in at its place
    return keys.map(function (q) { var p = q[1], x = p.x || 0, fall = p.o === 0, top = fall ? low + 28 : low; return p.y === undefined || p.y >= P.y || p.y - h >= top || !fall && P.y - h < low || x - w > right && x + w < 955 ? q : [q[0], Object.assign({}, p, { y: Math.min(P.y, top + h) })].concat(q.slice(2)); });
  };
  // a rest at the end is cut: the thing stays at its last place anyway, and the film would wait for that rest in silence
  st.move = function (id, moving, keys) { while (keys.length > 1 && JSON.stringify(keys[keys.length - 1][1]) === JSON.stringify(keys[keys.length - 2][1])) keys = keys.slice(0, -1); if (moving && keys.length > 1) keys = st.clear(id, keys); if (keys.length === 1) { moving = false; keys = [keys[0], [10].concat(keys[0].slice(1))]; } var T = keys.map(function (q) { return q[0] * k.RATE; }), i; for (i = 0; i < T.length; i++) { var lo = i ? T[i - 1] : 0; if (!(T[i] >= lo)) { if (moving && lo - T[i] > 600) console.warn('move ' + id + ': moment ' + i + ' comes ' + Math.round(lo - T[i]) + ' ms too early'); T[i] = lo; } } for (i = 1; i < T.length; i++) if (moving && T[i] - T[i - 1] > .05 && T[i] - T[i - 1] < 45) T[i] = T[i - 1] + .05; /* under 45 ms it is a cut: no frame of the film may fall between the two places */ var D = T[T.length - 1] || 1; play(id, keys, moving ? D : 1, T.map(function (t) { return t / D; })); fade(id, moving, keys, T); };
  // a card that changes its colour on its way: two cards with the same words go the same way, the second one (id2) comes over the first one at `at` ms and stays
  st.tint = function (id, id2, way, at, ms) { at = Math.max(0, at || 0);
    var up = way.map(function (q) { return [q[0], Object.assign({}, q[1], { s: (q[1].s === undefined ? 1 : q[1].s) * 1.006, o: undefined }), q[2]]; }); st.move(id2, true, up);
    stop(id2); FADE[id2] = k.el(id2).animate([{ opacity: 0, offset: 0 }, { opacity: 0, offset: at / (at + ms) }, { opacity: 1, offset: 1 }], { duration: (at + ms) * k.RATE });
    stop(id); FADE[id] = k.el(id).animate([{ visibility: 'hidden' }, { visibility: 'hidden' }], { duration: 1, delay: (at + ms) * k.RATE, fill: 'forwards' });      // not an opacity: that takes the side of a solid card away while it waits. Hidden at both ends: from visible to hidden it changes only at exactly 1, and a rounding rest (0.9999999999999) keeps it visible
  };
  // only in step 1. In a step that explains, the picture rests after each motion: that is calmer, and the film is made much faster
  st.sway = function (id, ms, keys) { var g = k.el(id).closest('#stage > svg'); if (g && g.id !== 's0') return; play(id, keys, ms, keys.map(function (q) { return q[0]; }), 'drift'); };
  st.on = function (P, q) { var r = Math.PI / 180, s = P.s === undefined ? 1 : P.s, a = side(P.ry) * r, b = (P.rx || 0) * r, x = q.x * s || 0, y = q.y * s || 0, z = q.z * s || 0, X = x * Math.cos(a) + z * Math.sin(a), Z = z * Math.cos(a) - x * Math.sin(a); return Object.assign({ rx: P.rx, ry: P.ry, s: s }, { x: P.x + X, y: P.y + y * Math.cos(b) - Z * Math.sin(b), z: (P.z || 0) + y * Math.sin(b) + Z * Math.cos(b) }, q.o === undefined ? {} : { o: q.o }); };
  var box = function (id, w, h, more, cls) { return '<div class="a d3 ' + (cls || '') + '"' + (id ? ' id="' + id + '"' : '') + ' style="left:' + -w / 2 + 'px;top:' + -h / 2 + 'px;width:' + w + 'px;height:' + h + 'px;' + more + '">'; };
  // the light of the studio: white, a breath of blue, a floor that you feel and do not see
  st.light = function () { return st.part('<div class="a" style="inset:0;background:linear-gradient(180deg,#FFFFFF 0%,#FFFFFF 30%,#F6F9FD 62%,#EBF1FA 100%)"></div>', { on: 0 }); };      // no round light: in a video its few colour steps show as rings
  // a faint shade on the floor under a thing
  st.shade = function (id, w, h, a) { return box(id, w, h, 'border-radius:50%;background:radial-gradient(closest-side,rgba(66,72,84,' + (a || .16) + '),rgba(66,72,84,0))') + '</div>'; };
  var ICON = { date: '<rect x="3.5" y="5" width="17" height="15.5" rx="4"/><path d="M3.5 10h17M8 2.8v4M16 2.8v4"/>', key: '<circle cx="8" cy="15.5" r="4.5"/><path d="M11.3 12.2L20 3.5M16.6 7l2.6 2.6"/>', bug: '<rect x="7.5" y="8" width="9" height="12" rx="4.5"/><path d="M9.5 8a2.5 2.5 0 0 1 5 0M12 11v8M4 9.5l3.5 2M4 19l3.5-2M3.5 14.2h4M20 9.5l-3.5 2M20 19l-3.5-2M20.500 14.2h-4"/>', doc: '<path d="M6.500 3h7.500l4.500 4.500V19a2 2 0 0 1-2 2h-10a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM13.500 3.200V8h4.800M8 12.500h7M8 16.300h5"/>', money: '<rect x="2.800" y="6" width="18.400" height="12.500" rx="3"/><circle cx="12" cy="12.200" r="2.800"/>', lock: '<rect x="5" y="10.500" width="14" height="10" rx="3"/><path d="M8 10.500V7.800a4 4 0 0 1 8 0v2.700"/>' };
  st.icon = function (name, z, c) { return '<svg width="' + z + '" height="' + z + '" viewBox="0 0 24 24" fill="none" stroke="' + (c || '#fff') + '" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" style="position:relative;margin-left:auto">' + (ICON[name] || name) + '</svg>'; };
  // one solid piece with a text. o: kind hot | me | you, fs, h, w (at least), d (its thickness), icon, r (corner)
  st.size = function (t, o) { var z = o.fs || 26; return Math.max(o.w || 0, st.tw(t, z, o.icon ? 700 : 600) + 2 * (o.pad || 28) + (o.icon ? z * 1.65 : 0)); };
  st.card = function (id, t, o) {
    o = o || {}; var c = KIND[o.kind || 'you'], h = o.h || 72, w = st.size(t, o), d = o.d || 12, i, s = box(id, w, h, 'border-radius:' + (o.r || h / 2) + 'px;' + (o.at ? 'transform:' + css(o.at) + ';' : ''));
    if (o.kind === 'hot') s += '<div class="lay" style="background:rgba(60,45,60,.13);filter:blur(11px);transform:translate3d(0,12px,' + (-d - 5) + 'px)"></div>';
    for (i = d; i > 0; i--) s += '<div class="lay" style="background:' + c[3] + ';transform:translateZ(' + -i + 'px)"></div>';
    return s + '<div class="lay" style="background:' + face(c) + '' + ';box-shadow:' + (c === KIND.you ? 'inset 0 0 0 1.3px rgba(112,118,132,.5)' : 'inset 0 1.5px 0 rgba(255,255,255,.38)') + '"></div><div class="a row" style="inset:0;padding:0 ' + (o.pad || 28) + 'px;font-size:' + (o.fs || 26) + 'px;font-weight:' + (o.icon ? 700 : 600) + ';color:' + c[4] + '"><span class="t">' + t + '</span>' + (o.icon ? st.icon(o.icon, (o.fs || 26) * 1.12, c[4]) : '') + '</div></div>';
  };
  // A solid block with a name on it, for a diagram with depth: the parts of a prompt, the pages of a store, the layers of an app. c: a colour of BLOCK. Its thickness d goes to the back.
  // Thick things have one colour at the side, so a layer each 4 units is enough. o: d, fs, r, sub (a small second line)
  var BLOCK = st.BLOCK = {      // front (light, middle, dark), side, ink
    violet: ['#EFE7FA', '#E4D8F5', '#D8C8EF', '#BBA7DB', '#2A2147'], sand: ['#F8EFDD', '#F0E3C8', '#E8D7B4', '#CDB88E', '#3A2F1A'], sky: ['#DCEAFE', '#C8DCFB', '#B4CDF6', '#8FAFE3', '#1B2C52'],
    mint: ['#DDF3E7', '#C7E9D6', '#B1DDC5', '#87BFA2', '#17382A'], clay: KIND.hot, blue: KIND.me, white: KIND.you, slate: ['#E9EEF6', '#DCE4F0', '#CDD8E8', '#A9B8CF', '#1F2A44']
  };
  st.solid = function (id, t, w, h, c, o) {
    o = o || {}; c = BLOCK[c] || c; var d = o.d === undefined ? 40 : o.d, q = Math.min(o.r || 12, w / 2.2, h / 2), i, s = box(id, w, h, 'border-radius:' + q + 'px;');
    for (i = d; i > 0; i -= 4) s += '<div class="lay" style="background:' + c[3] + ';transform:translateZ(' + -i + 'px)"></div>';
    s += '<div class="lay" style="background:' + c[3] + ';transform:translateZ(-1px)"></div>';
    return s + '<div class="lay" style="background:' + face(c, 172) + ';box-shadow:inset 0 1.5px 0 rgba(255,255,255,.6),inset 0 0 0 1px ' + (c === KIND.you ? 'rgba(112,118,132,.5)' : 'rgba(255,255,255,.25)') + '"></div>' + (t === '' || t === undefined ? '' : '<div class="a" style="inset:0;display:flex;flex-direction:column;align-items:center;justify-content:center;white-space:nowrap;color:' + c[4] + ';font-size:' + (o.fs || 24) + 'px;font-weight:600;line-height:1.2"><span class="t">' + t + '</span>' + (o.sub ? '<span class="t" style="font-size:20px;font-weight:500;opacity:.78">' + o.sub + '</span>' : '') + '</div>') + '</div>';
  };
  // a way into a place: from above, or from the side; at = ms, P = the last pose. A way out over an edge: it tips, falls and lands
  st.drop = function (P, at, ms, up) { ms = ms || 620; return [[0, Object.assign({}, P, { y: P.y - (up || 150), o: 0 })], [at, Object.assign({}, P, { y: P.y - (up || 150), o: 0 }), st.IN], [at + ms * .78, P, st.OUT], [at + ms * .9, Object.assign({}, P, { y: P.y - 5 }), 'ease-in'], [at + ms, P]]; };
  st.slide = function (P, at, ms, dx) { ms = ms || 620; dx = dx || 260; return [[0, Object.assign({}, P, { x: P.x + dx, z: (P.z || 0) + 90, o: 0 })], [at, Object.assign({}, P, { x: P.x + dx, z: (P.z || 0) + 90, o: 0 }), st.OUT], [at + ms, P]]; };
  st.fall = function (P, F, at, ms) { ms = ms || 900; return [[0, P], [at, P, 'ease-in-out'], [at + ms * .28, Object.assign({}, P, { x: P.x + 8, y: P.y - 8, z: (P.z || 0) + 60, rz: (F.rz || 0) * .3 }), st.IN], [at + ms * .8, F, st.OUT], [at + ms * .9, Object.assign({}, F, { y: F.y - 9, rz: (F.rz || 0) * .8 }), st.IN], [at + ms, F]]; };
  // the large object: a thick block of clear glass, open to the viewer. inside = cards, in its own places (its middle is 0, 0). id + 'r' is a blue rim that you can light with st.glow.
  // o.level: 1 = a light in the glass that rises when the space fills: st.level(id, moving, [[ms, 0 to 1, easing], ...])
  var ring = function (w, bg) { return 'padding:' + w + 'px;background:' + bg + ';-webkit-mask:linear-gradient(#000 0 0) content-box,linear-gradient(#000 0 0);-webkit-mask-composite:xor;mask-composite:exclude;'; };
  // the tone of the glass is graphite (owner, 2026-12-25; before, it was blue). Each tone below is written in blue; gr() gives it back as graphite: grey with a breath of blue, a little darker, so that the edges stay clear on a white page
  var gr = function (x) {
    var f = function (R, G, B) { var y = (.3 * R + .59 * G + .11 * B) / 255, v = 255 * Math.pow(y, 1.55), t = 1 - v / 255; return [v - 7 * t, v, v + 15 * t].map(function (q) { return Math.round(Math.min(255, q)); }).join(','); };
    return x.replace(/#([0-9a-f]{2})([0-9a-f]{2})([0-9a-f]{2})\b/gi, function (m, R, G, B) { return 'rgb(' + f(parseInt(R, 16), parseInt(G, 16), parseInt(B, 16)) + ')'; }).replace(/rgba\((\d+),(\d+),(\d+),/g, function (m, R, G, B) { return 'rgba(' + f(+R, +G, +B) + ','; });
  };
  st.glass = function (id, w, h, inside, o) {
    o = o || {}; var D = o.d || 136, R = o.r || 46, E = o.e || 13, G = o.step || Math.max(2, Math.ceil(D / 44)), i, q, s = box(id, w, h, ''), a = function (z, x, g) { g = g || 0; return '<div class="a" style="inset:' + g + 'px;border-radius:' + (R - g) + 'px;transform:translateZ(' + z + 'px);' + gr(x) + '"></div>'; };
    s += a(-D, 'background:radial-gradient(90% 70% at 42% 44%,#FFFFFF 0%,rgba(255,255,255,0) 72%),linear-gradient(176deg,#EAF0FA 0%,#F4F8FD 30%,#F1F5FC 64%,#E6EDF9 100%);border:1.6px solid rgba(130,155,202,.62)');
    if (o.level) s += gr('<div class="a" style="inset:9px;border-radius:' + (R - 9) + 'px;overflow:hidden;transform:translateZ(' + (12 - D) + 'px)"><div class="a" id="' + id + 'v" style="left:0;top:0;width:100%;height:' + (h + 60) + 'px;background:linear-gradient(180deg,rgba(150,182,232,.24) 0%,rgba(168,196,238,.15) 30%,rgba(146,178,230,.22) 100%);border-top:3px solid rgba(255,255,255,.95);box-shadow:0 -1px 0 rgba(130,162,216,.42),inset 0 22px 26px -18px rgba(255,255,255,.85)"></div></div>');
    // the walls: clear in the middle, darker where the light turns at the edges
    for (i = D - 2; i > 4; i -= G) { q = 1 - i / D; s += a(-i, 'border:' + ((8 + q * 2) * E / 13).toFixed(1) + 'px solid;border-color:rgba(150,176,220,' + (.034 + q * .03).toFixed(3) + ') rgba(146,172,216,' + (.032 + q * .03).toFixed(3) + ') rgba(134,162,210,' + (.036 + q * .032).toFixed(3) + ') rgba(160,184,224,' + (.026 + q * .024).toFixed(3) + ')'); }
    s += '<div class="a d3" style="left:' + w / 2 + 'px;top:' + h / 2 + 'px">' + inside + '</div>';
    // the front: a polished edge with two lights on it, and one quiet reflection
    s += a(0, ring(E, 'linear-gradient(138deg,#F3F7FD 0%,#E6EDF8 22%,#D5E0F2 46%,#E8EFF9 62%,#FFFFFF 80%,#DAE4F4 100%)')) + a(1, 'border:1.8px solid rgba(116,143,194,.82)') + a(1, 'border:1.3px solid rgba(136,161,206,.6)', E) + a(2, ring(E * .3, 'linear-gradient(142deg,#fff 0%,#fff 16%,rgba(255,255,255,0) 40%,rgba(255,255,255,0) 62%,#fff 86%,#fff 100%)'), E * .38);
    s += a(3, 'background:linear-gradient(114deg,rgba(255,255,255,.44) 0%,rgba(255,255,255,.14) 17%,rgba(255,255,255,0) 17.6%,rgba(255,255,255,0) 24%,rgba(255,255,255,.17) 24.6%,rgba(255,255,255,.04) 33%,rgba(255,255,255,0) 33.6%)', E);
    return s + '<div class="a" id="' + id + 'r" style="inset:-3px;border-radius:' + (R + 3) + 'px;transform:translateZ(4px);border:5px solid #4680DB;opacity:0"></div></div>';
  };
  st.level = function (id, moving, keys) { var e = k.el(id + 'v'), h = e.parentElement.offsetHeight + 6; st.move(id + 'v', moving, keys.map(function (q) { return [q[0], { y: h * (1 - q[1]) - 6 }, q[2]]; })); };
  // the light that comes through the glass and lies on the floor. It takes the place of a shadow
  st.caustic = function (id, w, h) { return box(id, w, h, gr('border-radius:50%;background:radial-gradient(closest-side,rgba(120,150,205,.20),rgba(120,150,205,.06) 58%,rgba(120,150,205,0))')) + '<div class="a" style="left:22%;top:34%;width:52%;height:26%;border-radius:50%;background:radial-gradient(closest-side,rgba(255,255,255,.9),rgba(255,255,255,0))"></div></div>'; };
  st.glow = function (id, moving, at, ms) { at = Math.max(0, at || 0); var D = (at + (ms || 1500)) * k.RATE; k.el(id).animate([{ opacity: 0, offset: 0 }, { opacity: 0, offset: at * k.RATE / D }, { opacity: .85, offset: (at * k.RATE + 260) / D }, { opacity: .85, offset: 1 - 420 / D }, { opacity: 0, offset: 1 }], { duration: moving ? D : 1, fill: 'forwards' }); };
  // a person near the viewer: the lower edge of the page cuts the picture at the waist. id: for a small movement
  st.person = function (id, look, o, at) { at = at || { x: 196, y: 1000, z: 9.4 }; return st.part('<div class="a" id="' + id + '" style="inset:0;transform-origin:' + at.x + 'px 720px"><svg class="a" style="left:0;top:0;overflow:visible" width="1280" height="720">' + k.draw('Figure', at.x, at.y, at.z, look) + '</svg></div>', o); };
  // what the person says. x, y: its upper left corner; tail: how far its tail is from the left edge
  st.says = function (x, y, lines, o, f) { f = f || {}; var z = f.size || 30, c = KIND[f.kind || 'me'], tail = f.tail || 44; return st.part('<div class="a" style="left:' + x + 'px;top:' + y + 'px;padding:20px 28px 22px;border-radius:30px;background:' + face(c) + ';color:' + c[4] + ';font-weight:650;letter-spacing:-.015em;font-size:' + z + 'px;line-height:1.24;white-space:nowrap;box-shadow:0 2px 4px rgba(28,58,120,.08),0 8px 20px rgba(28,58,120,.16)"><span class="t">' + lines.join('<br>') + '</span><svg style="position:absolute;left:' + tail + 'px;bottom:-21px" width="38" height="24"><path d="M2 0 C6 12 6 18 2 24 C16 22 28 14 34 0 Z" fill="' + c[2] + '"/></svg></div>', o, { from: 'scale(.6)', at: [x + tail, y + 120] }); };
  // a message of somebody who is not in the scene: a round picture, a name, the words. x, y: the upper left corner of the words
  st.from = function (x, y, who, lines, o, f) {
    f = f || {}; var c = KIND[f.kind || 'me'], z = f.size || 29;
    return st.part('<svg class="a" style="left:' + (x - 70) + 'px;top:' + (y + 2) + 'px" width="56" height="56" viewBox="0 0 56 56"><circle cx="28" cy="28" r="28" fill="#DCE7FA"/><circle cx="28" cy="22" r="9.500" fill="#5B91E6"/><path d="M11 46a17 14 0 0 1 34 0a28 28 0 0 1-34 0z" fill="#5B91E6"/></svg><div class="a t" style="left:' + (x + 6) + 'px;top:' + (y - 34) + 'px;font-size:23px;font-weight:600;color:#66728C">' + who + '</div><div class="a" style="left:' + x + 'px;top:' + y + 'px;padding:16px 25px 18px;border-radius:9px 28px 28px 28px;background:' + face(c) + ';color:' + c[4] + ';font-weight:650;letter-spacing:-.015em;font-size:' + z + 'px;line-height:1.24;white-space:nowrap"><span class="t">' + lines.join('<br>') + '</span></div>', o, { from: 'scale(.7)', at: [x - 40, y + 30] });
  };
  // the name of the person in the scene, at the lower edge of the page
  st.tag = function (x, y, name, what, o) { return st.part('<div class="a row" style="left:' + x + 'px;top:' + y + 'px;gap:10px;padding:9px 20px 10px;border-radius:24px;background:#fff;border:1.4px solid #D5DEEC;font-size:24px"><span class="t" style="font-weight:700">' + name + '</span>' + (what ? '<span class="t" style="font-weight:500;color:#66728C">' + what + '</span>' : '') + '</div>', o, { from: 'translateY(12px)' }); };
  // a white sheet with a small title. tail: 1 = it is the reply in a chat, the tail points to the right, to the thing that answers
  st.sheet = function (x, y, w, h, title, o, tail) { return st.part('<div class="a" style="left:' + x + 'px;top:' + y + 'px;width:' + w + 'px;height:' + h + 'px;border-radius:32px;background:#fff;border:1.5px solid #DCE4F2;box-shadow:0 2px 4px rgba(28,58,120,.07),0 10px 26px rgba(28,58,120,.14)"><div class="t" style="position:absolute;left:32px;top:24px;font-size:24px;font-weight:600;color:#66728C">' + title + '</div>' + (tail ? '<svg style="position:absolute;right:-25px;bottom:30px" width="28" height="36"><path d="M0 0 C6 16 14 26 26 32 C16 35 7 34 0 31 Z" fill="#fff"/><path d="M2 2 C7 16 14 26 26 32 C16 35 8 34 2 31" fill="none" stroke="#DCE4F2" stroke-width="1.5"/></svg>' : '') + '</div>', o, { from: 'translateY(24px)' }); };
  st.words = function (x, y, z, lines, o, c) { return st.part('<div class="a t" style="left:' + x + 'px;top:' + y + 'px;font-size:' + z + 'px;font-weight:700;letter-spacing:-.03em;line-height:1.02;white-space:nowrap;color:' + (c || '#111A2E') + '">' + lines.join('<br>') + '</div>', o, { from: 'translateY(16px)' }); };
  // three dots: somebody or something writes. Move them with st.dots(id, moving, at, ms)
  st.typing = function (id, x, y, o) { return st.part([0, 1, 2].map(function (i) { return '<div class="a" id="' + id + i + '" style="left:' + (x + i * 26) + 'px;top:' + y + 'px;width:15px;height:15px;border-radius:50%;background:#9FB4D8"></div>'; }).join(''), o); };
  st.dots = function (id, moving, at, ms) { if (!moving) return; [0, 1, 2].forEach(function (i) { var f = [], m = 6; for (var j = 0; j <= m; j++) f.push({ transform: 'translateY(' + (j % 2 ? -9 : 0) + 'px)', easing: 'ease-in-out' }); k.el(id + i).animate(f, { duration: ms, delay: at + i * 130 }).id = 'drift'; }); };
  st.stamp = function (x, y, t, o, r) { return st.part('<div class="a t" style="left:' + x + 'px;top:' + y + 'px;padding:.15em .55em .2em;border-radius:.4em;font-weight:750;font-size:37px;color:#fff;background:' + KIND.hot[3] + ';transform:rotate(' + ((CV.style || 1) > 1 && !CV.tilt ? 0 : r === undefined ? 6 : r) + 'deg)">' + t + '</div>', o, { from: 'scale(1.7)', at: [x + 75, y + 28] }); };
  // a blue tick next to an answer: the program is sure of it
  st.sure = function (x, y, o) { return st.part('<svg class="a" style="left:' + x + 'px;top:' + y + 'px" width="50" height="50" viewBox="0 0 30 30"><circle cx="15" cy="15" r="15" fill="#4680DB"/><path d="M9 15.600l4.200 4.200L21.400 11" fill="none" stroke="#fff" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round"/></svg>', o, { from: 'scale(.3)', at: [x + 25, y + 25] }); };
  st.log = function (x, y, t, o) { return st.part('<div class="a t" style="left:' + x + 'px;top:' + y + 'px;padding:12px 20px;border-radius:14px;background:#0A0C10;color:#28FE14;font:600 22px/1.2 \'JetBrains Mono\',monospace;white-space:nowrap">' + t + '</div>', o, { from: 'translateY(14px)' }); };
  // the name of the topic in very large words, then one sentence that says what it is, then what the viewer can do at the end: rows = [[text, '@word'], ...]
  st.name = function (x, y, words, lines, o, at, size) { var z = size || 124, h = z * .98; return words.map(function (w, i) { return st.part('<div class="a" style="left:' + x + 'px;top:' + (y + i * h) + 'px;height:' + z * 1.2 + 'px;width:900px;overflow:hidden"><div class="sp big t" data-d="' + i * 130 + '" style="--from:translateY(' + z * 1.15 + 'px);font-size:' + z + 'px;width:max-content;line-height:1.14;padding:0 .08em 0 0;background:linear-gradient(100deg,#1D2026 0%,#3A404C 36%,#4C628F 74%,#5F89D8 100%);-webkit-background-clip:text;color:transparent">' + w + '</div></div>', o); }).join('') + st.part('<div class="a t" style="left:' + (x + 8) + 'px;top:' + (y + words.length * h + 32) + 'px;font-size:31px;font-weight:500;letter-spacing:-.01em;line-height:1.35;color:#3B424F;white-space:nowrap">' + lines.join('<br>') + '</div>', Object.assign({}, o, { wait: at }), { from: 'translateY(14px)' }); };
  st.promise = function (x, y, rows, b) { return rows.map(function (q, i) { return st.part('<div class="a" style="left:' + x + 'px;top:' + (y + i * 47) + 'px;display:flex;gap:14px;align-items:center;font-size:27px;font-weight:600;white-space:nowrap"><svg width="31" height="31" viewBox="0 0 30 30"><circle cx="15" cy="15" r="15" fill="#4680DB"/><path d="M9 15.600l4.200 4.200L21.400 11" fill="none" stroke="#fff" stroke-width="2.800" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="t">' + q[0] + '</span></div>', { on: b, wait: q[1] }, { from: 'translateX(-18px)' }); }).join(''); };
  st.note = function (cx, y, t, o) { return st.part('<div class="a" style="left:' + (cx - 300) + 'px;top:' + y + 'px;width:600px;text-align:center;font-size:27px;font-weight:650;letter-spacing:-.01em;color:#22304F"><span class="t">' + t + '</span></div>', o, { from: 'translateY(10px)' }); };
  st.IO = 'cubic-bezier(.45,0,.2,1)'; st.OUT = 'cubic-bezier(.16,.84,.3,1)'; st.IN = 'cubic-bezier(.55,0,.9,.6)';
})();
