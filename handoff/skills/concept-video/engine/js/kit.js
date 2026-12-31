/* The parts that every step uses: parts with a beat, name cards, arrows with a head, sheets of paper, the chat app, and the player.
   window.CV (written by cv.py) has the titles of the steps and the pace of the voice in words a minute. */
(function () {
  var P = PRO, Q = P.Q, TOTAL = CV.titles.length, RATE = 176 / CV.pace /* a time that you write by hand is for 176 words a minute, so walks keep up with a faster voice */, INK = '#1F2A44', NAVY = '#2C4273', GREEN = '#5C8A67', BAD = '#A06353', FS = 24, draw = function () { return '<g class="obj">' + P.draw.apply(P, arguments) + '</g>'; };
  var ms = document.body.appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'svg')); ms.setAttribute('style', 'position:absolute;left:-9999px;top:0;width:10px;height:10px');
  function tw(t, size) { var e = document.createElementNS('http://www.w3.org/2000/svg', 'text'); e.setAttribute('style', 'font-size:' + (size || FS) + 'px'); e.textContent = t; ms.appendChild(e); var w = e.getComputedTextLength(); e.remove(); return w; }
  function tw2(t, size, weight) { ms.style.fontWeight = weight; var e = document.createElementNS('http://www.w3.org/2000/svg', 'text'); e.setAttribute('style', 'font-size:' + size + 'px;font-weight:' + weight); e.textContent = t; ms.appendChild(e); var w = e.getComputedTextLength(); e.remove(); ms.style.fontWeight = ''; return w; }
  // a part appears at sentence `on` and leaves at `off`; at the sentences of `now` it has the highlight, and the other parts rest
  // a time can be a word of the sentence: '@menu' (just before the word), '@slip+400', '@never#2' (the second one)
  // lead = how many ms BEFORE the word (250 if you give none). For a time after the word write '@menu+400' or a lead under 0
  var cur = 1;
  function when(b, w, lead) { if (typeof w !== 'string' || !w) return (w || 0) * RATE; var m = /^@([a-z0-9]+)(?:#(\d))?([+-]\d+)?$/.exec(w); if (!m) throw new Error('step ' + cur + '.' + b + ': the trigger ' + w + ' is not a word with only small letters and digits (of a word with a hyphen take the first half)'); var L = (TIMES[cur - 1] || [])[b - 1]; if (!L) throw new Error('step ' + cur + ' has no sentence ' + b + ' (trigger ' + w + ')'); var h = L.filter(function (x) { return x[0] === m[1]; })[(m[2] || 1) - 1]; if (!h) throw new Error('step ' + cur + '.' + b + ' has no word ' + w); return Math.max(0, h[1] + (+m[3] || 0) - (lead === undefined ? 250 : lead)); }
  function marks(l) { return (l || []).map(function (x) { if (typeof x === 'number') return x; var q = x.split('@'); return q[0] + ':' + when(+q[0], '@' + q[1], 150); }).join(' '); }
  // off: 4 = gone from the start of sentence 4; off: '3@word' = leaves in sentence 3, at that word (on: 3 too: it comes and goes in that sentence)
  function part(s, o) { o = o || {}; var f = String(o.off || 99).split('@'); return '<g class="part ' + (o.cls || '') + '" data-on="' + (o.on || 0) + '" data-off="' + f[0] + (f[1] ? '" data-offwait="' + when(+f[0], '@' + f[1]) : '') + '" data-now="' + marks(o.now) + '" data-wait="' + when(o.on || 1, o.wait) + '"><g class="in">' + s + '</g></g>'; }
  // a 3D object that stands in front of another one: a pale copy below it, so that nothing shows through when it rests. s = the drawing, h = its halo
  function solid(s, o, h) { o = o || {}; return part('<g filter="url(#blank)">' + s + '</g>', Object.assign({}, o, { now: [], cls: 'keep ' + (o.cls || '') })) + part((h || '') + s, o); }
  function halo(x, y, rx, ry) { return '<ellipse class="halo" cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '"/>'; }
  // the halo of a whole room: its floor plan, a little larger, on the ground under its base. (x, y), s: as in draw(). U, V: half of the floor
  function under(x, y, U, V, s) { var P = window.PRO, b = P.base(U, V), m = 13; return '<path class="halo" transform="translate(' + x + ' ' + y + ') scale(' + s + ')" d="' + P.ringD(0, b + 2, -U - 13 - m, U + 6 + m, -V - 6 - m, V + 13 + m, 24, 0) + '"/>'; }
  function text(x, y, t, o) { o = o || {}; return '<text x="' + x + '" y="' + y + '"' + (o.a ? ' text-anchor="' + o.a + '"' : '') + (o.c ? ' class="' + o.c + '"' : '') + (o.s ? ' style="' + o.s + '"' : '') + '>' + t + '</text>'; }
  // a name card; its thin leader line ends with a dot on the thing that it names
  function label(cx, cy, t, to, o) {
    o = o || {}; var ic = o.icon ? 38 : 0, w = tw(t) + 30 + ic, h = 40, x = cx - w / 2, s = '';
    if (o.left != null) { x = o.left; cx = x + w / 2; } if (o.right != null) { x = o.right - w; cx = x + w / 2; }
    if (to) s += '<path class="lead" d="M' + (o.from ? o.from[0] : to[0] > x + 14 && to[0] < x + w - 14 ? to[0] : cx) + ',' + (o.from ? o.from[1] : to[1] > cy ? cy + h / 2 : cy - h / 2) + ' L' + to[0] + ',' + to[1] + '"/><circle class="dot" cx="' + to[0] + '" cy="' + to[1] + '" r="3.4"/>';
    return s + '<rect class="card" x="' + x + '" y="' + (cy - h / 2) + '" width="' + w + '" height="' + h + '" rx="8"/>' + (ic ? icon(o.icon, x + 25, cy) : '') + text(cx + ic / 2, cy + 8.2, t, { a: 'middle' });
  }
  // the real things as small signs: a chat app, a model, a billing system, code, a program that serves
  var SIGN = {
    chat: '<path d="M-8,-7.5 H8 a2.5,2.5 0 0 1 2.5,2.5 V3 a2.5,2.5 0 0 1 -2.5,2.5 H-1.5 L-6,9.5 V5.5 H-8 a2.5,2.5 0 0 1 -2.5,-2.5 V-5 a2.5,2.5 0 0 1 2.5,-2.5 Z" fill="#DCE5F4" stroke="#2C4273" stroke-width="1.6" stroke-linejoin="round"/><path d="M-5.5,-3 H5.5 M-5.5,1 H2" stroke="#2C4273" stroke-width="1.6" stroke-linecap="round"/>',
    model: '<path d="M-8,-6 L0,-8 L8,-4 M-8,-6 L0,0 L8,-4 M-8,-6 L0,8 M-8,6 L0,-8 M-8,6 L0,0 L8,4 M-8,6 L0,8 L8,4 M0,-8 L8,4 M0,8 L8,-4" fill="none" stroke="#8DA3C4" stroke-width="1"/><g fill="#2C4273"><circle cx="-8" cy="-6" r="2.3"/><circle cx="-8" cy="6" r="2.3"/><circle cx="0" cy="-8" r="2.3"/><circle cx="0" cy="0" r="2.3"/><circle cx="0" cy="8" r="2.3"/><circle cx="8" cy="-4" r="2.3"/><circle cx="8" cy="4" r="2.3"/></g>',
    data: '<path d="M-8,-6 V6.5 a8,3 0 0 0 16,0 V-6" fill="#EBD3CB" stroke="#A06353" stroke-width="1.6"/><ellipse cx="0" cy="-6" rx="8" ry="3" fill="#fff" stroke="#A06353" stroke-width="1.6"/><path d="M-8,.3 a8,3 0 0 0 16,0" fill="none" stroke="#A06353" stroke-width="1.6"/>',
    code: '<path d="M-4.5,-6 L-10,0 L-4.5,6 M4.5,-6 L10,0 L4.5,6 M2,-8 L-2,8" fill="none" stroke="#3F6E70" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    serve: '<g fill="#DCE5F4" stroke="#2C4273" stroke-width="1.6"><rect x="-9" y="-9" width="18" height="8" rx="2"/><rect x="-9" y="1" width="18" height="8" rx="2"/></g><path d="M-5.5,-5 h.1 M-5.5,5 h.1" stroke="#2C4273" stroke-width="2.6" stroke-linecap="round"/><path d="M0,-5 H5.5 M0,5 H5.5" stroke="#2C4273" stroke-width="1.6" stroke-linecap="round"/>'
  };
  function icon(name, x, y, z) { return KIT.tile(name, x, y, z); }      // skin.js
  // words that a person says: a card with a tail that points down to the person
  function bubble(cx, y, t, tx) { var w = (tw(t) + 30) / 2; tx = tx || cx; return '<path class="card" d="M' + (cx - w + 8) + ',' + y + ' H' + (cx + w - 8) + ' a8,8 0 0 1 8,8 V' + (y + 32) + ' a8,8 0 0 1 -8,8 H' + (tx + 10) + ' L' + tx + ',' + (y + 51) + ' L' + (tx - 10) + ',' + (y + 40) + ' H' + (cx - w + 8) + ' a8,8 0 0 1 -8,-8 V' + (y + 8) + ' a8,8 0 0 1 8,-8 Z"/>' + text(cx, y + 28.2, t, { a: 'middle' }); }
  // an arrow: the line draws itself from its start, and then the head shows at the end that receives. o: a (angle), w (width), k (size of the head), dash
  function arrow(d, tip, c, o) { o = o || {}; var a = o.a || 0;
    return '<path class="wire' + (o.dash ? ' dash' : '') + '"' + (o.dash ? '' : ' pathLength="1"') + ' d="' + d + '" stroke="' + c + '" stroke-width="' + (o.w || 2.4) + '"/>' + (tip ? '<path class="tip" d="M0,0 L-13,-6.5 L-10,0 L-13,6.5 Z" transform="translate(' + tip[0] + ' ' + tip[1] + ') rotate(' + a + ')' + (o.k ? ' scale(' + o.k + ')' : '') + '" fill="' + c + '"/>' : ''); }
  function top(k, title) {
    var s = '<text x="96" y="68" class="title">' + title + '</text><text x="1184" y="62" text-anchor="end" class="step">' + (CV.style > 1 ? '' : 'Step ') + k + ' of ' + TOTAL + '</text>', i;
    i = 220; return s + '<g class="own"><rect x="' + (1184 - i) + '" y="75" width="' + i + '" height="6" rx="3" fill="#E4EBF6"/><rect x="' + (1184 - i) + '" y="75" width="' + Math.max(6, i * k / TOTAL).toFixed(1) + '" height="6" rx="3" fill="' + KIT.grad(NAVY) + '"/></g>';
  }
  // a sheet of paper with a coloured top edge, a heading and a rule
  function paper(x, y, w, h, head, c) { return '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10"/><path d="M' + x + ',' + (y + (head ? 61 : 10)) + ' V' + (y + 10) + ' a10,10 0 0 1 10,-10 H' + (x + w - 10) + ' a10,10 0 0 1 10,10 V' + (y + (head ? 61 : 10)) + ' Z" fill="' + (head ? KIT.headTint(c || NAVY) : c) + '"/>' + (head ? text(x + 26, y + 43, head, { s: 'font-weight:650' }) + '<path class="rule" d="M' + (x + 26) + ',' + (y + 61) + ' H' + (x + w - 26) + '"/>' : ''); }
  function hi(x, y, w, bad) { return '<rect class="hl' + (bad ? ' hbad' : '') + '" x="' + x + '" y="' + (y - 20) + '" width="' + w + '" height="40" rx="6"/><rect class="hl bar' + (bad ? ' hbad' : '') + '" x="' + x + '" y="' + (y - 20) + '" width="4" height="40" rx="2"/>'; }
  // one row of a sheet: its name at the left and its value at the right
  function row(x, y, w, k, v, o, tab, bad) { return part(hi(x + 14, y, w - 28, bad) + text(x + 30, y + 8, k, { c: 'k' }) + text(x + (tab || 136), y + 8, v), o); }
  function slip(x, y, k, c) { var z = 'M-16,-20 H16 V18', q; c = c || NAVY; for (q = 0; q < 4; q++) z += ' l-4,3 l-4,-3'; return '<g transform="translate(' + x + ' ' + y + ') scale(' + (k || 1) + ')"><path d="' + z + ' Z" fill="#fff" stroke="' + c + '" stroke-width="' + 1.5 / (k || 1) + '" stroke-linejoin="round"/><path d="M-16,-20 H16 V-12.6 H-16 Z" fill="' + c + '"/><path d="M-10.5,-5 H10.5 M-10.5,1.6 H10.5 M-10.5,8.2 H2" stroke="#A7B0C2" stroke-width="2"/></g>'; }
  function ticket(x, y, t) { var w = tw(t) / 2 + 24, h = 21; return '<path d="M' + (x - w) + ',' + (y - h) + ' H' + (x + w) + ' V' + (y - 6) + ' a6,6 0 0 0 0,12 V' + (y + h) + ' H' + (x - w) + ' V' + (y + 6) + ' a6,6 0 0 0 0,-12 Z" fill="#fff" stroke="' + GREEN + '" stroke-width="1.6" stroke-linejoin="round"/>' + text(x, y + 8.2, t, { a: 'middle' }); }
  function cross(x, y, c) { return KIT.disc(x, y, c || BAD, 'M' + (x - 5.2) + ',' + (y - 5.2) + ' l10.4,10.4 m0,-10.4 l-10.4,10.4', 15); }
  function xmark(x, y) { return KIT.disc(x, y, BAD, 'M' + (x - 4.2) + ',' + (y - 4.2) + ' l8.4,8.4 m0,-8.4 l-8.4,8.4'); }
  function tick(x, y) { return KIT.disc(x, y, GREEN, 'M' + (x - 5.2) + ',' + (y + .4) + ' l3.8,3.9 l6.800,-7.900'); }
  // the question of the host, with two buttons
  function ask(x, y, w, q) { return '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="112" rx="10"/>' + text(x + w / 2, y + 40, q, { a: 'middle' }) + '<rect class="btn" x="' + (x + 16) + '" y="' + (y + 58) + '" width="' + (w / 2 - 24) + '" height="40" rx="8"/>' + text(x + w / 4 + 4, y + 86.2, 'No', { a: 'middle' }); }
  function yes(x, y, w) { return '<rect class="btn yes" x="' + (x + w / 2 + 8) + '" y="' + (y + 58) + '" width="' + (w / 2 - 24) + '" height="40" rx="8"/>' + text(x + w * .75 - 4, y + 86.2, 'Yes', { a: 'middle', c: 'yt' }); }

  // ---- the real things of every step, drawn flat, because they are software: a chat window, a model, a billing system
  function bub(x, y, w, t, f) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="44" rx="14" fill="' + (f || '#DCE5F4') + '"/>' + (t ? text(x + w / 2, y + 30.2, t, { a: 'middle' }) : ''); }
  function dots(x, y) { return '<g fill="#8793AC"><circle cx="' + (x - 12) + '" cy="' + y + '" r="3.6"/><circle cx="' + x + '" cy="' + y + '" r="3.6"/><circle cx="' + (x + 12) + '" cy="' + y + '" r="3.6"/></g>'; }
  function head(x, y, w, ic, t, f) { return '<path d="M' + x + ',' + (y + 50) + ' V' + (y + 14) + ' a14,14 0 0 1 14,-14 H' + (x + w - 14) + ' a14,14 0 0 1 14,14 V' + (y + 50) + ' Z" fill="' + f + '"/><path class="rule" d="M' + x + ',' + (y + 50) + ' H' + (x + w) + '"/>' + icon(ic, x + 29, y + 25) + text(x + 54, y + 33.4, t, { s: 'font-weight:650' }); }
  // a network of dots and lines: how people draw a model. The three columns light up from left to right
  function net(id) {
    var L = [[-62, [-38, 0, 38]], [0, [-54, -18, 18, 54]], [62, [-38, 0, 38]]], e = '', d = '';
    [0, 1].forEach(function (i) { L[i][1].forEach(function (a) { L[i + 1][1].forEach(function (b) { e += 'M' + L[i][0] + ',' + a + ' L' + L[i + 1][0] + ',' + b + ' '; }); }); });
    L.forEach(function (c, i) { d += '<g' + (id ? ' id="' + id + i + '"' : '') + ' fill="#8FB0EA">' + c[1].map(function (y) { return '<circle cx="' + c[0] + '" cy="' + y + '" r="8.5" stroke="#fff" stroke-width="2"/>'; }).join('') + '</g>' + c[1].map(function (y) { return '<ellipse cx="' + (c[0] - 1.6) + '" cy="' + (y - 3) + '" rx="3.6" ry="2.2" fill="#fff" fill-opacity=".45"/>'; }).join(''); });
    return '<path d="' + e + '" fill="none" stroke="#C2D2EE" stroke-width="1.3"/>' + d;
  }
  function pulse(id, moving, starts) { starts = starts.reduce(function (a, t) { return a.concat(a.length ? Math.max(t, a[a.length - 1] + 1000) : t); }, []); [0, 1, 2].forEach(function (i) { var g = el(id + i), end = starts[starts.length - 1] * RATE + 1500, f = [{ fill: '#8FB0EA', offset: 0 }]; starts.forEach(function (t) { var a = t * RATE + i * 260; f.push({ fill: '#8FB0EA', offset: a / end }, { fill: '#3767B8', offset: (a + 220) / end }, { fill: '#3767B8', offset: (a + 420) / end }, { fill: '#8FB0EA', offset: (a + 760) / end }); }); f.push({ fill: '#8FB0EA', offset: 1 }); g.animate(f, { duration: moving ? end : 1, fill: 'forwards' }); }); }
  var REAL = {
    x: 306, y: 118, w: 304, h: 422, mx: 610, mw: 210, net: [715, 262], bx: 944, by: 236, bw: 244, bh: 172, row: 322,
    win: function () { var q = REAL; return '<rect class="sheet" x="' + q.x + '" y="' + q.y + '" width="' + q.w + '" height="' + q.h + '" rx="14"/>' + head(q.x, q.y, q.w, 'chat', 'Chat app', '#EDF1F8') + '<rect x="' + (q.x + 14) + '" y="' + (q.y + 358) + '" width="' + (q.w - 28) + '" height="46" rx="23" fill="#fff" stroke="#C3CAD8" stroke-width="1.4"/><circle cx="' + (q.x + q.w - 33) + '" cy="' + (q.y + 381) + '" r="14" fill="' + NAVY + '"/><path d="M' + (q.x + q.w - 33) + ',' + (q.y + 387.5) + ' v-12 m-5,5 l5,-5 l5,5" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>'; },
    asked: function (t) { t = t || 'What is my late fee?'; var w = Math.min(276, tw(t) + 34); return bub(REAL.x + 304 - 14 - w, REAL.y + 68, w, t); },
    reply: function (t) { var w = tw('I do not know.') + 30, x = REAL.x + 14, y = REAL.y + 148; return bub(x, y, w, t, '#F0EDE6') + (t ? '' : dots(x + 34, y + 22)); },
    panel: function () { var q = REAL; return '<path class="sheet" d="M' + (q.mx - 20) + ',' + q.y + ' H' + (q.mx + q.mw - 14) + ' a14,14 0 0 1 14,14 V' + (q.y + q.h - 14) + ' a14,14 0 0 1 -14,14 H' + (q.mx - 20) + ' Z" style="fill:#F6F8FC"/>'; },
    bill: function (name, fact) { var q = REAL; return '<rect class="sheet" x="' + q.bx + '" y="' + q.by + '" width="' + q.bw + '" height="' + q.bh + '" rx="14"/>' + head(q.bx, q.by, q.bw, 'data', name || 'Billing system', '#F6EBE7') + hi(q.bx + 12, q.row, q.bw - 24) + slip(q.bx + 36, q.row, .72, '#A06353') + text(q.bx + 60, q.row + 8.2, fact || 'Late fee rules') + '<path d="M' + (q.bx + 24) + ',362 h150 M' + (q.bx + 24) + ',384 h112" stroke="#D3D8E3" stroke-width="4" stroke-linecap="round"/>'; }
  };

  var NINA = { top: '#A8604F', topD: '#8E4F41', hair: '#2F2624', long: 1 };
  var el = function (i) { return document.getElementById(i); };
  // keys: [time in ms, [x, y], opacity, easing]; one key alone means: stay there. The last key is always the end of the
  // animation (D): a key before the end lets the browser take the object back to where it was drawn.
  function fly(id, moving, keys) {
    if (keys.length === 1) { moving = false; keys = [keys[0], [10].concat(keys[0].slice(1))]; }
    var T = 0; keys = keys.map(function (k) { T = Math.max(T, k[0] * RATE); return [T].concat(k.slice(1)); }); var D = T || 1;   // a word that comes early puts no point before the one in front of it
    el(id).animate(keys.map(function (k) { return { transform: 'translate(' + k[1][0] + 'px,' + k[1][1] + 'px)', opacity: k[2], offset: k[0] / D, easing: k[3] || 'linear' }; }), { duration: moving ? D : 1, fill: 'forwards' });
  }
  // keys: [time in ms, [x, y], scale, opacity, easing]; one key alone means: stay there
  function morph(id, moving, keys) {
    if (keys.length === 1) { moving = false; keys = [keys[0], [10].concat(keys[0].slice(1))]; }
    var T = 0; keys = keys.map(function (k) { T = Math.max(T, k[0] * RATE); return [T].concat(k.slice(1)); }); var D = T || 1;   // a word that comes early puts no point before the one in front of it
    el(id).animate(keys.map(function (k) { return { transform: 'translate(' + k[1][0] + 'px,' + k[1][1] + 'px) scale(' + k[2] + ')', opacity: k[3], offset: k[0] / D, easing: k[4] || 'linear' }; }), { duration: moving ? D : 1, fill: 'forwards' });
  }
  window.KIT = { SIGN: SIGN, icon: icon, xmark: xmark, bub: bub, dots: dots, head: head, net: net, pulse: pulse, REAL: REAL, morph: morph, el: el, RATE: RATE, P: P, draw: draw, tw: tw, tw2: tw2, part: part, solid: solid, halo: halo, under: under, text: text, label: label, bubble: bubble, arrow: arrow, top: top, when: function (b, w, d) { return when(b, w, d === undefined ? 0 : d) / RATE; /* part() puts RATE on it again */ }, paper: paper, hi: hi, row: row, slip: slip, ticket: ticket, cross: cross, tick: tick, ask: ask, yes: yes, fly: fly, NINA: NINA, INK: INK, NAVY: NAVY, GREEN: GREEN, BAD: BAD, S: {} };
  // ---- the player
  Object.defineProperty(KIT, 'step', { get: function () { return cur; } });      // the step that is built or that starts now, from 1
  window.START = function () {
    var S = KIT.S, TT = [], host = document.getElementById('stage'), n = TOTAL;
    Promise.all(['560 24px "Nunito"', '650 30px "Nunito"', '650 46px "Nunito"', '500 23px "JetBrains Mono"'].map(function (f) { return document.fonts.load(f, 'A9'); })).then(function (fs) {
      if (fs.some(function (f) { return !f.length; })) throw new Error('a font did not load (Nunito, JetBrains Mono): the page needs the network one time');
      host.innerHTML = Array.from({ length: n }, function (_, i) { cur = i + 1; var q; try { q = S[i + 1](); } catch (e) { setTimeout(function () { throw e; }); q = { s: '' }; } KIT.S[i + 1] = q; return '<svg viewBox="0 0 1280 720" id="s' + i + '">' + (i ? '' : '<defs>' + P.defs + '</defs>') + '<g transform="translate(0 ' + (q.dy || 0) + ')">' + q.s + '</g>' + (q.bare ? '' : top(i + 1, CV.titles[i])) /* last: a block that falls in passes behind the title */ + '</svg>'; }).join('');
      if (KIT.skin) KIT.skin(host);
      commands(host); snug(host); if (KIT.cues) cues(host);
      set(0, 0, false); window.READY = true;
    });
    // Cues: a sign on a thing that already stands in the picture, at the word that explains it. From the file parts-cues.js of a film: KIT.cues = { step: [[sentence, 'word', kind, 'words of the thing' or '#id', stay], ...] }
    // kind: look = a blue frame; bad = a clay frame with a cross (the problem); good = a green frame with a tick (what is right, the cure). stay = 1: it stays as long as the thing; else to the end of the sentence, and 1.6 s at least
    // a command in the bar of a window or on a label has the font of the terminal too, a little smaller, so that it needs the same width
    function commands(host) {
      [].forEach.call(host.querySelectorAll('text,.t,.tt'), function (e) {
        if (e.closest('defs,.mono') || e.classList.contains('title') || e.parentElement.closest('.t,.tt') || !e.closest('.term') && !/^(\$ \S|uv run \S|python3? (-m |\S+\.py)|curl -|mlx_lm\.|pytest -|git (rm|add|commit|push|mv) )/.test(e.textContent.trim())) return; var f = getComputedStyle(e); if (/JetBrains/.test(f.fontFamily)) return;
        var runs = [], walk = document.createTreeWalker(e, 4); while (walk.nextNode()) if (walk.currentNode.data.trim()) runs.push(walk.currentNode.parentElement); if (runs.length && runs.every(function (q) { return q !== e && /JetBrains/.test(getComputedStyle(q).fontFamily); })) return;      // all its words stand in children that have the code font already: a second time would make them smaller
        var z = parseFloat(f.fontSize), wide = function () { return e.getBoundingClientRect().width; }, w0 = wide(), low = Math.min(z, e.tagName === 'text' ? 20 : 19.2), u = Math.max(low, z * .87); e.style.setProperty('font-family', "'JetBrains Mono',monospace", 'important'); e.style.fontWeight = 500; e.style.fontSizeAdjust = 'none'; e.style.fontVariantLigatures = 'none';
        var put = function (size, gap) { e.style.fontSize = size.toFixed(2) + 'px'; e.style.letterSpacing = gap + 'em'; }; put(u, 0);      // not wider than before: first the letters stand nearer, then they get smaller
        for (var g = 1; g <= 5 && w0 && wide() > w0 * 1.02; g++) put(u, -g / 100); for (g = 1; g <= 12 && w0 && wide() > w0 * 1.07 && u * (1 - g / 50) > low; g++) put(u * (1 - g / 50), -.05);
      });
    }
    function cues(host) {
      var C = { look: '#3F7BD8', bad: '#C4573F', good: '#2F8A5B' }, norm = function (t) { return (t || '').replace(/\s+/g, ' ').trim().toLowerCase(); }, st = document.head.appendChild(document.createElement('style'));
      st.textContent = '#stage *{transition:none!important}#stage .part .in{transform:none!important}';
      var sign = function (kind, x, y) { return '<circle cx="' + x + '" cy="' + y + '" r="15.5" fill="#fff"/><circle cx="' + x + '" cy="' + y + '" r="13" fill="' + (kind === 'bad' ? '#B24A31' : '#2F7D55') + '"/><path d="' + (kind === 'bad' ? 'm' + (x - 4.7) + ' ' + (y - 4.7) + ' 9.4 9.4m0 -9.4 -9.4 9.4' : 'm' + (x - 6) + ' ' + (y + .5) + ' 4.2 4.2 7.600 -8.600') + '" fill="none" stroke="#fff" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'; };
      Object.keys(KIT.cues).forEach(function (key) {
        cur = +key; var i = cur - 1, svg = host.children[i], g = svg && svg.querySelector('g[transform]'); if (!g) throw new Error('cues: there is no step ' + key);
        var m = g.getScreenCTM().inverse(), box = function (e) { var r = e.getBoundingClientRect(), a = new DOMPoint(r.left, r.top).matrixTransform(m), z = new DOMPoint(r.right, r.bottom).matrixTransform(m); return [a.x, a.y, z.x, z.y]; };
        var chain = function (e) { var q = []; for (var p = e.closest('.part'); p; p = p.parentElement && p.parentElement.closest('.part')) q.push(p); return q; }, last = (TIMES[i] || []).length;
        var seen = function (e, b) { return chain(e).every(function (p) { return b >= +p.dataset.on && (b < +p.dataset.off || b === +p.dataset.off && +p.dataset.offwait > 0); }); };
        var leaf = [].filter.call(svg.querySelectorAll('text,.t'), function (e) { return e.textContent.trim() && !e.closest('defs') && chain(e).length; }), words = leaf.map(function (e) { return norm(e.textContent); }), html = [];
        KIT.cues[key].forEach(function (c) {
          var b = c[0], kind = c[2], want = norm(c[3]), only = want[0] === '=', e = null, _ = only && (want = want.slice(1)), who = 'cue ' + key + '.' + b + ' "' + c[3] + '"'; if (!C[kind]) throw new Error(who + ': the kind is look, bad or good');
          if (want[0] === '#') { e = svg.querySelector('[id="' + c[3].slice(1) + '"]'); if (!e || !seen(e, b)) throw new Error(who + ': no such thing in this sentence'); }
          else { var best = 1e9, nth = /^(.*)##(\d)$/.exec(want), hit = []; if (nth) want = nth[1]; leaf.forEach(function (t, n) { if (words[n].indexOf(want) > -1 && (nth || words[n].length <= best) && seen(t, b)) { if (words[n].length < best && !nth) hit = []; best = words[n].length; hit.push(t); } }); e = hit[nth ? nth[2] - 1 : 0];      // 'by hand?##2' = the second thing with the same words
            if (!e) throw new Error(who + ': these words are not in the picture in this sentence'); }
          var w = when(b, '@' + c[1], 120), own = chain(e)[0]; chain(e).forEach(function (p) { if (+p.dataset.on === b && +p.dataset.wait + 160 > w) w = Math.round(+p.dataset.wait + 160); });      // never before the thing that it marks
          var L = (TIMES[i] || [])[b - 1], over = c[4] ? +own.dataset.off : b + 1, end = L && L.length ? L[L.length - 1][1] : 0; if (!c[4] && end - w < 1200 && b < last) over = b + 2;
          over = Math.min(over, +own.dataset.off); var offw = over === +own.dataset.off && own.dataset.offwait ? '" data-offwait="' + own.dataset.offwait : '', head = 'data-on="' + b + '" data-off="' + over + offw + '" data-now="' + b + ':' + w + '" data-wait="' + w + '"', block = e.closest('.sl .a[id]');
          // the thing itself lights up too, if it does not already in this sentence
          if (!own.dataset.now.split(' ').some(function (x) { return x && +x.split(':')[0] === b; })) {
            if (!own.dataset.now) { var Lt = [].map.call(own.querySelectorAll('.lit,.card,.ftab,.btn'), box); [].forEach.call(own.querySelectorAll('text.skn'), function (t) { var z = box(t), tx = (z[0] + z[2]) / 2, ty = (z[1] + z[3]) / 2; if (!Lt.some(function (q) { return tx > q[0] && tx < q[2] && ty > q[1] && ty < q[3]; })) t.classList.remove('skn'); }); }      // words beside a label keep their colour
            own.dataset.now = (own.dataset.now + ' ' + b + ':' + w).trim();
          }
          else own.dataset.now = own.dataset.now.split(' ').map(function (x) { var z = x.split(':'); return +z[0] === b && +z[1] > w ? b + ':' + w : x; }).join(' ');      // it lights up with its sign, and not after it
          var native = !!own.querySelector('.lit,.halo,.ring,.hl,.card,.pick'), h, B;
          if (block && !/^s\d+$/.test(block.id) && block.offsetWidth < 900) {      // a block of the studio moves: the sign is a child of it
            var o = document.createElement('div'); o.className = 'part lk cue'; [['on', b], ['off', over], ['now', ''], ['wait', w]].forEach(function (q) { o.dataset[q[0]] = q[1]; }); if (offw) o.dataset.offwait = own.dataset.offwait; h = block.offsetHeight;
            o.setAttribute('style', 'position:absolute;inset:-5px;border-radius:17px;box-shadow:0 0 0 3.5px ' + C[kind] + ';transform:translateZ(3px)'); o.innerHTML = kind === 'look' ? '' : '<svg style="position:absolute;right:-13px;top:-15px;overflow:visible" width="32" height="32">' + sign(kind, 16, 16) + '</svg>'; block.appendChild(o); return;
          }
          if (kind === 'look' && native && !only) return;      // it has its own highlight
          // a label that lights up in blue turns to clay or green at that word, until the end of the sentence
          if (kind !== 'look') { var tb = box(e), pill = [].filter.call(own.querySelectorAll('.lit'), function (r) { var q = box(r); return q[3] - q[1] < 62 && q[0] <= tb[0] + 2 && q[2] >= tb[2] - 2 && q[1] <= tb[1] + 6 && q[3] >= tb[3] - 6; })[0]; if (pill) { var pc = pill.cloneNode(false), pg = document.createElementNS('http://www.w3.org/2000/svg', 'g'), pi = document.createElementNS('http://www.w3.org/2000/svg', 'g');
            pc.removeAttribute('class'); pc.setAttribute('fill', kind === 'bad' ? '#BE5B46' : '#3E9168'); pg.setAttribute('class', 'part keep cue'); [['on', b], ['off', Math.min(b + 1, over)], ['now', b + ':' + w], ['wait', w]].forEach(function (q) { pg.setAttribute('data-' + q[0], q[1]); }); pi.setAttribute('class', 'in'); pi.appendChild(pc); pg.appendChild(pi); pill.after(pg); } }
          // the frame: the smallest box around the words that holds at most three lines, else the line itself
          var T = box(e), cx = (T[0] + T[2]) / 2, cy = (T[1] + T[3]) / 2, bw = 1e9; [].forEach.call(own.querySelectorAll('rect'), function (r) { if (r.closest('defs,mask,clipPath,.obj') || /\b(hl|lit|bar)\b/.test(r.getAttribute('class') || '')) return; var q = box(r), W = q[2] - q[0], H = q[3] - q[1];
            if (W < 40 || H < 24 || W * H >= bw || q[0] > T[0] + 2 || q[2] < T[2] - 2 || cy < q[1] || cy > q[3]) return; if (leaf.filter(function (t) { var z = box(t); return seen(t, b) && z[0] >= q[0] - 2 && z[2] <= q[2] + 2 && (z[1] + z[3]) / 2 > q[1] && (z[1] + z[3]) / 2 < q[3]; }).length > 3) return; bw = W * H; B = q; });
          B = B ? [B[0] - 3, B[1] - 3, B[2] + 3, B[3] + 3] : [T[0] - 10, T[1] - 4, T[2] + 10, T[3] + 4];
          if (only && e.getStartPositionOfChar) { var raw = e.textContent.toLowerCase(), n0 = raw.indexOf(want); if (n0 > -1) { var mt = m.multiply(e.getScreenCTM()), pa = e.getStartPositionOfChar(n0).matrixTransform(mt), pz = e.getEndPositionOfChar(n0 + want.length - 1).matrixTransform(mt); B = [pa.x - 6, T[1] - 3, pz.x + 6, T[3] + 3]; } }
          // a cross or a tick of the film stands there already (beside the words, in the same row of the card, in the corner of the card; now or one sentence later): only the frame, no second sign
          var row = null, ra = 1e9; [].forEach.call(own.querySelectorAll('rect'), function (r) { if (r.closest('defs,mask,clipPath,.obj') || /\b(hl|lit|bar)\b/.test(r.getAttribute('class') || '')) return; var q = box(r), A = (q[2] - q[0]) * (q[3] - q[1]); if (A < ra && A > (B[2] - B[0]) * (B[3] - B[1]) + 60 && q[0] <= T[0] + 2 && q[2] >= T[2] - 2 && q[1] <= T[1] + 6 && q[3] >= T[3] - 6) { ra = A; row = q; } });
          var tone = kind === 'bad' ? /#sk(CB6B52|DB836D|E39A86|C0|B2)/i : /#sk(55A97B|7CC29A|8FCBA8|3E|2F)/i, x0 = Math.min(B[0] - 36, row ? row[0] : 1e4), x1 = Math.max(B[2] + 36, row ? row[2] : -1);
          var has = kind !== 'look' && [].some.call(svg.querySelectorAll('circle'), function (r) { if (r.closest('defs,.cue,.obj,.lit') || !chain(r).length || !seen(r, b) && !seen(r, b + 1) || !tone.test(r.getAttribute('fill') || '')) return false; var q = box(r), W = q[2] - q[0], mx = (q[0] + q[2]) / 2, y = (q[1] + q[3]) / 2; return W > 14 && W < 36 && y > B[1] - 12 && y < B[3] + 12 && mx > x0 && mx < x1; });
          var others = leaf.filter(function (t) { for (var n = b; n < over && n <= last; n++) if (seen(t, n)) return true; return false; }).map(box), free = function (x, y) { return x > 22 && x < 1258 && others.every(function (z) { return x + 17 < z[0] || x - 17 > z[2] || y + 17 < z[1] || y - 17 > z[3]; }); }, my = (B[1] + B[3]) / 2;
          var at = [[B[2] - 2, B[1] + 2], [B[2] + 2, my], [B[0] + 2, B[1] + 2], [B[2] - 2, B[3] - 2], [B[0] - 2, my], [B[2] + 20, my], [B[0] - 20, my]].filter(function (q) { return free(q[0], q[1]); })[0] || [B[2] + 20, my], R = Math.min(18, (B[3] - B[1]) / 2);
          var fr = function (sw, o) { return '<rect x="' + B[0].toFixed(1) + '" y="' + B[1].toFixed(1) + '" width="' + (B[2] - B[0]).toFixed(1) + '" height="' + (B[3] - B[1]).toFixed(1) + '" rx="' + R.toFixed(1) + '" fill="none" stroke="' + C[kind] + '" stroke-width="' + sw + '" opacity="' + o + '"/>'; };
          html.push('<g class="part keep cue" ' + head + '><g class="in">' + fr(9, .16) + fr(3, .95) + (kind === 'look' || has ? '' : sign(kind, +at[0].toFixed(1), +at[1].toFixed(1))) + '</g></g>');
        });
        g.insertAdjacentHTML('beforeend', html.join(''));
      });
      st.remove();
    }
    // A line that ends under 13 units from the right edge of its card gets a hair tighter (at most .5 for each letter), so the margins of a card look even. A text in the middle of its card stays as it is
    function snug(host) {
      var life = function (e) { var a = 0, z = 99; for (var g = e.closest('.part'); g; g = g.parentElement && g.parentElement.closest('.part')) { a = Math.max(a, +g.dataset.on || 0); if (+g.dataset.off) z = Math.min(z, +g.dataset.off); } return [a, z]; };
      [].forEach.call(host.children, function (svg) {
        var R = [].map.call(svg.querySelectorAll('rect'), function (e) { return [e, e.getBoundingClientRect()]; }).filter(function (q) { return q[1].width > 90 && q[1].width < 1160 && q[1].height > 28 && !q[0].closest('defs,mask,clipPath,.obj') && !/\b(hl|lit|bar|btn)\b/.test(q[0].getAttribute('class') || ''); }).map(function (q) { return [q[1], life(q[0])]; });
        [].forEach.call(svg.querySelectorAll('text'), function (t) {
          if (!t.textContent.trim() || t.closest('defs,.obj')) return; var q = t.getBoundingClientRect(), y = (q.top + q.bottom) / 2, L = life(t), best = null; if (!q.width) return;
          R.forEach(function (r) { var c = r[0]; if (r[1][0] <= L[0] && r[1][1] > L[0] && q.left > c.left + 9 && q.left < c.right && y > c.top && y < c.bottom && (!best || c.width < best.width)) best = c; });
          if (!best) return; var a = q.left - best.left, z = best.right - q.right, n = t.textContent.length, need = 13 - z; if (z < 13 && z > -9 && a < 120 && Math.abs(a - z) > 5 && n > 7) t.style.letterSpacing = -Math.min(.5, need / n).toFixed(3) + 'px';
        });
      });
    }
    // The start of a step, before its first sentence: each 3D thing stands where its first move begins. Without this it shows in its last place, goes away and comes again
    function begin(q) {
      var v = KIT.studio, off = ['glow', 'sway'], old = {}, mv = v && v.move, pu = KIT.pulse, fl = KIT.fly, no = function () {}; if (!v || !q.go || !q.go[1]) return;
      v.move = function (id, m, w) { if (m && w && w[0]) mv(id, false, [[0, w[0][1]]]); }; off.forEach(function (f) { old[f] = v[f]; if (old[f]) v[f] = no; }); if (pu) KIT.pulse = no; if (fl) KIT.fly = function (id, m, w) { if (m && w && w[0]) fl(id, false, [[0].concat(w[0].slice(1))]); };
      var ti = v.tint; v.tint = function (a, b) { mv(b, false, [[0, { x: 0, y: 0, o: 0 }]]); };      // a thing that changes its colour later has its first colour now
      try { q.go[1](true); } finally { v.move = mv; v.tint = ti; off.forEach(function (f) { if (old[f]) v[f] = old[f]; }); if (pu) KIT.pulse = pu; if (fl) KIT.fly = fl; }
    }
    function set(i, b, moving) {
      [].forEach.call(host.children, function (g, k) { g.classList.toggle('on', k === i); });
      var ps = [].slice.call(host.children[i].querySelectorAll('.part')), tok = function (p) { return p.dataset.now.split(' ').filter(function (x) { return x && +x.split(':')[0] === b; })[0]; }, has = function (p) { return !!tok(p); }, first = moving ? ps.some(function (p) { return has(p) && !(+tok(p).split(':')[1] > 400); }) : ps.some(has);
      TT.forEach(clearTimeout); TT = [];
      ps.forEach(function (p) {
        var same = moving && b === +p.dataset.on && b === +p.dataset.off && +p.dataset.offwait > +p.dataset.wait && +p.dataset.offwait, sh = same || b >= +p.dataset.on && b < +p.dataset.off, go = !same && moving && b === +p.dataset.off && +p.dataset.offwait, nw = (sh || go) && has(p), late = go ? go : sh && b === +p.dataset.on ? +p.dataset.wait : 0;
        p.late = late; p.style.transitionDelay = late + 'ms'; [].forEach.call(p.querySelectorAll('.wire,.tip,.sp'), function (w) { w.style.transitionDelay = late + (+w.dataset.d || 0) + (w.classList.contains('tip') && sh ? 750 : 0) + 'ms'; });
        [].forEach.call(p.querySelectorAll('.in'), function (w) { w.style.transitionDelay = go ? late + 'ms' : '0ms'; });      // a part that leaves at a word keeps its place until that word
        var d = nw && moving ? +tok(p).split(':')[1] || 0 : 0, on = function (v) { p.classList.toggle('now', v); p.classList.toggle('rest', sh && !v && has.any); };
        if (same) TT.push(setTimeout(function () { p.late = 0; p.style.transitionDelay = '0ms'; [].forEach.call(p.querySelectorAll('.wire,.tip'), function (w) { w.style.transitionDelay = '0ms'; }); p.classList.remove('show', 'now', 'rest'); }, same));      // it comes and goes in the same sentence
        p.classList.toggle('show', sh); p.classList.toggle('gone', !sh && b >= +p.dataset.off); has.any = first; on(nw && d <= 400); if (nw && d > 400) TT.push(setTimeout(function () { var left = function (o) { o.style.transitionDelay = Math.max(0, o.late - d) + 'ms'; }; has.any = true; left(p); on(true); if (!first) { first = true; ps.forEach(function (o) { if (o.classList.contains('show') && !o.classList.contains('now')) { left(o); o.classList.add('rest'); } }); } }, d));
      });
      cur = i + 1; var q = S[i + 1]; if (q.go && q.go[b]) q.go[b](moving); if (i && !b) begin(q);
    }
    window.DECK = { set: set, n: n };
    document.addEventListener('ve:beat', function (e) { set(e.detail.scene, e.detail.beat, true); });
  };
})();
