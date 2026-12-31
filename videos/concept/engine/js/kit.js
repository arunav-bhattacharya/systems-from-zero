/* The parts that every step uses: parts with a beat, name cards, arrows with a head, sheets of paper, the chat app, and the player.
   window.CV (written by cv.py) has the titles of the steps and the pace of the voice in words a minute. */
(function () {
  // the shadows of the flat cards
  var FX = '<filter id="lift1" color-interpolation-filters="sRGB" x="-15%" y="-15%" width="130%" height="145%"><feDropShadow dx="0" dy="10" stdDeviation="14" flood-color="#1B2A4A" flood-opacity=".09"/><feDropShadow dx="0" dy="1.5" stdDeviation="2" flood-color="#1B2A4A" flood-opacity=".06"/></filter><filter id="lift2" color-interpolation-filters="sRGB" x="-15%" y="-30%" width="130%" height="190%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#1B2A4A" flood-opacity=".08"/></filter>';
  var P = PRO, Q = P.Q, TOTAL = CV.titles.length, RATE = 176 / CV.pace /* a time that you write by hand is for 176 words a minute, so walks keep up with a faster voice */, INK = '#1F2A44', NAVY = '#2C4273', GREEN = '#5C8A67', BAD = '#A06353', FS = 24, draw = P.draw;
  var ms = document.body.appendChild(document.createElementNS('http://www.w3.org/2000/svg', 'svg')); ms.setAttribute('style', 'position:absolute;left:-9999px;top:0;width:10px;height:10px');
  function tw(t, size) { var e = document.createElementNS('http://www.w3.org/2000/svg', 'text'); e.setAttribute('style', 'font-size:' + (size || FS) + 'px'); e.textContent = t; ms.appendChild(e); var w = e.getComputedTextLength(); e.remove(); return w; }
  function tw2(t, size, weight) { ms.style.fontWeight = weight; var e = document.createElementNS('http://www.w3.org/2000/svg', 'text'); e.setAttribute('style', 'font-size:' + size + 'px;font-weight:' + weight); e.textContent = t; ms.appendChild(e); var w = e.getComputedTextLength(); e.remove(); ms.style.fontWeight = ''; return w; }
  // a part appears at sentence `on` and leaves at `off`; at the sentences of `now` it has the highlight, and the other parts rest
  // a time can be a word of the sentence: '@menu' (just before the word), '@slip+400', '@never#2' (the second one)
  var cur = 1;
  function when(b, w, lead) { if (typeof w !== 'string') return (w || 0) * RATE; var m = /^@([a-z0-9]+)(?:#(\d))?([+-]\d+)?$/.exec(w), L = TIMES[cur - 1][b - 1], h = L.filter(function (x) { return x[0] === m[1]; })[(m[2] || 1) - 1]; if (!h) throw new Error('step ' + cur + '.' + b + ' has no word ' + w); return Math.max(0, h[1] + (+m[3] || 0) - (lead === undefined ? 250 : lead)); }
  function marks(l) { return (l || []).map(function (x) { if (typeof x === 'number') return x; var q = x.split('@'); return q[0] + ':' + when(+q[0], '@' + q[1], 150); }).join(' '); }
  // off: 4 = gone from the start of sentence 4; off: '3@word' = leaves in sentence 3, at that word (on: 3 too: it comes and goes in that sentence)
  function part(s, o) { o = o || {}; var f = String(o.off || 99).split('@'); return '<g class="part ' + (o.cls || '') + '" data-on="' + (o.on || 0) + '" data-off="' + f[0] + (f[1] ? '" data-offwait="' + when(+f[0], '@' + f[1]) : '') + '" data-now="' + marks(o.now) + '" data-wait="' + when(o.on || 1, o.wait) + '"><g class="in">' + s + '</g></g>'; }
  // a 3D object that stands in front of another one: a pale copy below it, so that nothing shows through when it rests. s = the drawing, h = its halo
  function solid(s, o, h) { o = o || {}; return part('<g filter="url(#blank)">' + s + '</g>', Object.assign({}, o, { now: [], cls: 'keep ' + (o.cls || '') })) + part((h || '') + s, o); }
  function halo(x, y, rx, ry) { return '<ellipse class="halo" cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '"/>'; }
  function text(x, y, t, o) { o = o || {}; return '<text x="' + x + '" y="' + y + '"' + (o.a ? ' text-anchor="' + o.a + '"' : '') + (o.c ? ' class="' + o.c + '"' : '') + (o.s ? ' style="' + o.s + '"' : '') + '>' + t + '</text>'; }
  // a name card; its thin leader line ends with a dot on the thing that it names
  function label(cx, cy, t, to, o) {
    o = o || {}; var ic = o.icon ? 38 : 0, w = tw(t) + 30 + ic, h = 40, x = cx - w / 2, s = '';
    if (o.left != null) { x = o.left; cx = x + w / 2; } if (o.right != null) { x = o.right - w; cx = x + w / 2; }
    if (to) s += '<path class="lead" d="M' + (o.from ? o.from[0] : to[0] > x + 14 && to[0] < x + w - 14 ? to[0] : cx) + ',' + (o.from ? o.from[1] : to[1] > cy ? cy + h / 2 : cy - h / 2) + ' L' + to[0] + ',' + to[1] + '"/><circle class="dot" cx="' + to[0] + '" cy="' + to[1] + '" r="3.4"/>';
    return s + '<rect class="card" x="' + x + '" y="' + (cy - h / 2) + '" width="' + w + '" height="' + h + '" rx="13"/>' + (ic ? icon(o.icon, x + 25, cy) : '') + text(cx + ic / 2, cy + 8.2, t, { a: 'middle' });
  }
  // the real things as small signs: a chat app, a model, a billing system, code, a program that serves
  var SIGN = {
    wallet: '<rect x="-10" y="-7.5" width="20" height="15.5" rx="4" fill="#DCE5F4" stroke="#2C4273" stroke-width="1.6"/><path d="M-10,-2.6 H10" stroke="#2C4273" stroke-width="1.6"/><path d="M3.6,3.4 H6" stroke="#2C4273" stroke-width="2.2" stroke-linecap="round"/>',
    chat: '<path d="M-8,-7.5 H8 a2.5,2.5 0 0 1 2.5,2.5 V3 a2.5,2.5 0 0 1 -2.5,2.5 H-1.5 L-6,9.5 V5.5 H-8 a2.5,2.5 0 0 1 -2.5,-2.5 V-5 a2.5,2.5 0 0 1 2.5,-2.5 Z" fill="#DCE5F4" stroke="#2C4273" stroke-width="1.6" stroke-linejoin="round"/><path d="M-5.5,-3 H5.5 M-5.5,1 H2" stroke="#2C4273" stroke-width="1.6" stroke-linecap="round"/>',
    model: '<path d="M-8,-6 L0,-8 L8,-4 M-8,-6 L0,0 L8,-4 M-8,-6 L0,8 M-8,6 L0,-8 M-8,6 L0,0 L8,4 M-8,6 L0,8 L8,4 M0,-8 L8,4 M0,8 L8,-4" stroke="#8DA3C4" stroke-width="1"/><g fill="#2C4273"><circle cx="-8" cy="-6" r="2.3"/><circle cx="-8" cy="6" r="2.3"/><circle cx="0" cy="-8" r="2.3"/><circle cx="0" cy="0" r="2.3"/><circle cx="0" cy="8" r="2.3"/><circle cx="8" cy="-4" r="2.3"/><circle cx="8" cy="4" r="2.3"/></g>',
    data: '<path d="M-8,-6 V6.5 a8,3 0 0 0 16,0 V-6" fill="#EBD3CB" stroke="#A06353" stroke-width="1.6"/><ellipse cx="0" cy="-6" rx="8" ry="3" fill="#fff" stroke="#A06353" stroke-width="1.6"/><path d="M-8,.3 a8,3 0 0 0 16,0" fill="none" stroke="#A06353" stroke-width="1.6"/>',
    code: '<path d="M-4.5,-6 L-10,0 L-4.5,6 M4.5,-6 L10,0 L4.5,6 M2,-8 L-2,8" fill="none" stroke="#3F6E70" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>',
    serve: '<g fill="#DCE5F4" stroke="#2C4273" stroke-width="1.6"><rect x="-9" y="-9" width="18" height="8" rx="2"/><rect x="-9" y="1" width="18" height="8" rx="2"/></g><path d="M-5.5,-5 h.1 M-5.5,5 h.1" stroke="#2C4273" stroke-width="2.6" stroke-linecap="round"/><path d="M0,-5 H5.5 M0,5 H5.5" stroke="#2C4273" stroke-width="1.6" stroke-linecap="round"/>'
  };
  function icon(name, x, y, k) { return '<g transform="translate(' + x + ' ' + y + ')' + (k ? ' scale(' + k + ')' : '') + '"><rect x="-15" y="-15" width="30" height="30" rx="9" fill="#fff" stroke="#D3D9E4" stroke-width="1.2"/>' + SIGN[name] + '</g>'; }
  // words that a person says: a card with a tail that points down to the person
  function bubble(cx, y, t, tx) { var w = (tw(t) + 30) / 2; tx = tx || cx; return '<path class="card" d="M' + (cx - w + 13) + ',' + y + ' H' + (cx + w - 13) + ' a13,13 0 0 1 13,13 V' + (y + 27) + ' a13,13 0 0 1 -13,13 H' + (tx + 10) + ' q-4,0 -6.4,5 q-1.6,4.6 -3.6,4.6 q-2,0 -3.6,-4.6 q-2.4,-5 -6.4,-5 H' + (cx - w + 13) + ' a13,13 0 0 1 -13,-13 V' + (y + 13) + ' a13,13 0 0 1 13,-13 Z"/>' + text(cx, y + 28.2, t, { a: 'middle' }); }
  // an arrow: the line draws itself from its start, and then the head shows at the end that receives. o: a (angle), w (width), k (size of the head), dash
  function arrow(d, tip, c, o) { o = o || {}; var a = o.a || 0;
    return '<path class="wire' + (o.dash ? ' dash' : '') + '"' + (o.dash ? '' : ' pathLength="1"') + ' d="' + d + '" stroke="' + c + '" stroke-width="' + (o.w || 2.4) + '"/>' + (tip ? '<path class="tip" d="M-1.2,-1.1 L-11,-6.2 Q-13.4,-7 -12.6,-4.6 L-11.2,0 L-12.6,4.6 Q-13.4,7 -11,6.2 L-1.2,1.1 Q0,0 -1.2,-1.1 Z" transform="translate(' + tip[0] + ' ' + tip[1] + ') rotate(' + a + ')' + (o.k ? ' scale(' + o.k + ')' : '') + '" fill="' + c + '"/>' : ''); }
  function top(k, title) {
    var s = '<text x="96" y="68" class="title">' + title + '</text><text x="1184" y="62" text-anchor="end" class="step">Step ' + k + ' of ' + TOTAL + '</text>', i;
    for (i = 0; i < TOTAL; i++) s += '<rect x="' + (1186 - (TOTAL - i) * 17.5) + '" y="76" width="13.5" height="4" rx="2" fill="' + (i < k - 1 ? '#A9B5CD' : i === k - 1 ? NAVY : '#E3E0D9') + '"/>';
    return s;
  }
  // a sheet of paper with a coloured top edge, a heading and a rule
  function paper(x, y, w, h, head, c) { return '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="18"/>' + (head ? '<circle cx="' + (x + 30) + '" cy="' + (y + 32) + '" r="5" fill="' + c + '"/>' + text(x + 46, y + 40, head, { s: 'font-weight:650' }) + '<path class="rule" d="M' + (x + 26) + ',' + (y + 61) + ' H' + (x + w - 26) + '"/>' : ''); }
  function hi(x, y, w, bad) { return '<rect class="hl' + (bad ? ' hbad' : '') + '" x="' + x + '" y="' + (y - 20) + '" width="' + w + '" height="40" rx="11"/>'; }
  // one row of a sheet: its name at the left and its value at the right
  function row(x, y, w, k, v, o, tab, bad) { return part(hi(x + 14, y, w - 28, bad) + text(x + 30, y + 8, k, { c: 'k' }) + text(x + (tab || 136), y + 8, v), o); }
  function slip(x, y, k, c) { var z = 'M-16,-20 H16 V18', q; c = c || NAVY; for (q = 0; q < 4; q++) z += ' l-4,3 l-4,-3'; return '<g transform="translate(' + x + ' ' + y + ') scale(' + (k || 1) + ')"><path d="' + z + ' Z" fill="#fff" stroke="' + c + '" stroke-width="' + 1.5 / (k || 1) + '" stroke-linejoin="round"/><path d="M-16,-20 H16 V-12.6 H-16 Z" fill="' + c + '"/><path d="M-10.5,-5 H10.5 M-10.5,1.6 H10.5 M-10.5,8.2 H2" stroke="#A7B0C2" stroke-width="2"/></g>'; }
  function ticket(x, y, t) { var w = tw(t) / 2 + 24, h = 21; return '<path d="M' + (x - w) + ',' + (y - h) + ' H' + (x + w) + ' V' + (y - 6) + ' a6,6 0 0 0 0,12 V' + (y + h) + ' H' + (x - w) + ' V' + (y + 6) + ' a6,6 0 0 0 0,-12 Z" fill="#fff" stroke="' + GREEN + '" stroke-width="1.6" stroke-linejoin="round"/>' + text(x, y + 8.2, t, { a: 'middle' }); }
  function cross(x, y, c) { return '<circle cx="' + x + '" cy="' + y + '" r="15" fill="#fff" stroke="' + (c || BAD) + '" stroke-width="2"/><path d="M' + (x - 5.5) + ',' + (y - 5.5) + ' l11,11 m0,-11 l-11,11" stroke="' + (c || BAD) + '" stroke-width="2.6" stroke-linecap="round"/>'; }
  function xmark(x, y) { return '<path d="M' + (x - 6.5) + ',' + (y - 6.5) + ' l13,13 m0,-13 l-13,13" fill="none" stroke="' + BAD + '" stroke-width="3.2" stroke-linecap="round"/>'; }
  function tick(x, y) { return '<path d="M' + (x - 8) + ',' + y + ' l6,6.5 l11,-13" fill="none" stroke="' + GREEN + '" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'; }
  // the question of the host, with two buttons
  function ask(x, y, w, q) { return '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="112" rx="10"/>' + text(x + w / 2, y + 40, q, { a: 'middle' }) + '<rect class="btn" x="' + (x + 16) + '" y="' + (y + 58) + '" width="' + (w / 2 - 24) + '" height="40" rx="8"/>' + text(x + w / 4 + 4, y + 86.2, 'No', { a: 'middle' }); }
  function yes(x, y, w) { return '<rect class="btn yes" x="' + (x + w / 2 + 8) + '" y="' + (y + 58) + '" width="' + (w / 2 - 24) + '" height="40" rx="8"/>' + text(x + w * .75 - 4, y + 86.2, 'Yes', { a: 'middle', c: 'yt' }); }

  // ---- the real things of every step, drawn flat, because they are software: a chat window, a model, a billing system
  function bub(x, y, w, t, f) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="44" rx="14" fill="' + (f || '#DCE5F4') + '"/>' + (t ? text(x + w / 2, y + 30.2, t, { a: 'middle' }) : ''); }
  function dots(x, y) { return '<g fill="#8793AC"><circle cx="' + (x - 12) + '" cy="' + y + '" r="3.6"/><circle cx="' + x + '" cy="' + y + '" r="3.6"/><circle cx="' + (x + 12) + '" cy="' + y + '" r="3.6"/></g>'; }
  function head(x, y, w, ic, t, f) { return '<path d="M' + x + ',' + (y + 50) + ' V' + (y + 18) + ' a18,18 0 0 1 18,-18 H' + (x + w - 18) + ' a18,18 0 0 1 18,18 V' + (y + 50) + ' Z" fill="' + f + '"/><path class="rule" d="M' + x + ',' + (y + 50) + ' H' + (x + w) + '"/>' + icon(ic, x + 29, y + 25) + text(x + 54, y + 33.4, t, { s: 'font-weight:650' }); }
  // a network of dots and lines: how people draw a model. The three columns light up from left to right
  function net(id) {
    var L = [[-62, [-38, 0, 38]], [0, [-54, -18, 18, 54]], [62, [-38, 0, 38]]], e = '', d = '';
    [0, 1].forEach(function (i) { L[i][1].forEach(function (a) { L[i + 1][1].forEach(function (b) { e += 'M' + L[i][0] + ',' + a + ' L' + L[i + 1][0] + ',' + b + ' '; }); }); });
    L.forEach(function (c, i) { d += '<g' + (id ? ' id="' + id + i + '"' : '') + ' fill="#8DA3C4">' + c[1].map(function (y) { return '<circle cx="' + c[0] + '" cy="' + y + '" r="8.5" stroke="#fff" stroke-width="2"/>'; }).join('') + '</g>'; });
    return '<path d="' + e + '" fill="none" stroke="#B9C5DA" stroke-width="1.3"/>' + d;
  }
  function pulse(id, moving, starts) { starts = starts.reduce(function (a, t) { return a.concat(a.length ? Math.max(t, a[a.length - 1] + 1000) : t); }, []); [0, 1, 2].forEach(function (i) { var g = el(id + i), end = starts[starts.length - 1] * RATE + 1500, f = [{ fill: '#8DA3C4', offset: 0 }]; starts.forEach(function (t) { var a = t * RATE + i * 260; f.push({ fill: '#8DA3C4', offset: a / end }, { fill: NAVY, offset: (a + 220) / end }, { fill: NAVY, offset: (a + 420) / end }, { fill: '#8DA3C4', offset: (a + 760) / end }); }); f.push({ fill: '#8DA3C4', offset: 1 }); g.animate(f, { duration: moving ? end : 1, fill: 'forwards' }); }); }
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
    keys = keys.map(function (k) { return [k[0] * RATE].concat(k.slice(1)); }); var D = keys[keys.length - 1][0] || 1;
    el(id).animate(keys.map(function (k) { return { transform: 'translate(' + k[1][0] + 'px,' + k[1][1] + 'px)', opacity: k[2], offset: k[0] / D, easing: k[3] || 'linear' }; }), { duration: moving ? D : 1, fill: 'forwards' });
  }
  // keys: [time in ms, [x, y], scale, opacity, easing]; one key alone means: stay there
  function morph(id, moving, keys) {
    if (keys.length === 1) { moving = false; keys = [keys[0], [10].concat(keys[0].slice(1))]; }
    keys = keys.map(function (k) { return [k[0] * RATE].concat(k.slice(1)); }); var D = keys[keys.length - 1][0] || 1;
    el(id).animate(keys.map(function (k) { return { transform: 'translate(' + k[1][0] + 'px,' + k[1][1] + 'px) scale(' + k[2] + ')', opacity: k[3], offset: k[0] / D, easing: k[4] || 'linear' }; }), { duration: moving ? D : 1, fill: 'forwards' });
  }
  window.KIT = { icon: icon, xmark: xmark, bub: bub, dots: dots, head: head, net: net, pulse: pulse, REAL: REAL, morph: morph, el: el, RATE: RATE, P: P, draw: draw, tw: tw, tw2: tw2, part: part, solid: solid, halo: halo, text: text, label: label, bubble: bubble, arrow: arrow, top: top, when: function (b, w, d) { return when(b, w, d === undefined ? 0 : d) / RATE; /* part() puts RATE on it again */ }, paper: paper, hi: hi, row: row, slip: slip, ticket: ticket, cross: cross, tick: tick, ask: ask, yes: yes, fly: fly, NINA: NINA, INK: INK, NAVY: NAVY, GREEN: GREEN, BAD: BAD, S: {} };
  // ---- the player
  window.START = function () {
    var S = KIT.S, TT = [], host = document.getElementById('stage'), n = TOTAL;
    Promise.all(['560 24px "Nunito"', '650 30px "Nunito"', '650 46px "Nunito"', '500 23px "JetBrains Mono"'].map(function (f) { return document.fonts.load(f, 'A9'); })).then(function (fs) {
      if (fs.some(function (f) { return !f.length; })) throw new Error('a font did not load (Nunito, JetBrains Mono): the page needs the network one time');
      host.innerHTML = Array.from({ length: n }, function (_, i) { cur = i + 1; var q; try { q = S[i + 1](); } catch (e) { setTimeout(function () { throw e; }); q = { s: '' }; } KIT.S[i + 1] = q; return '<svg viewBox="0 0 1280 720" id="s' + i + '">' + (i ? '' : '<defs>' + P.defs + FX + '</defs>') + top(i + 1, CV.titles[i]) + '<g transform="translate(0 ' + (q.dy || 0) + ')">' + q.s + '</g></svg>'; }).join('');
      set(0, 0, false); window.READY = true;
    });
    function set(i, b, moving) {
      [].forEach.call(host.children, function (g, k) { g.classList.toggle('on', k === i); });
      var ps = [].slice.call(host.children[i].querySelectorAll('.part')), tok = function (p) { return p.dataset.now.split(' ').filter(function (x) { return x && +x.split(':')[0] === b; })[0]; }, has = function (p) { return !!tok(p); }, first = moving ? ps.some(function (p) { return has(p) && !(+tok(p).split(':')[1] > 400); }) : ps.some(has);
      TT.forEach(clearTimeout); TT = [];
      ps.forEach(function (p) {
        var same = moving && b === +p.dataset.on && b === +p.dataset.off && +p.dataset.offwait > +p.dataset.wait && +p.dataset.offwait, sh = same || b >= +p.dataset.on && b < +p.dataset.off, go = !same && moving && b === +p.dataset.off && +p.dataset.offwait, nw = (sh || go) && has(p), late = go ? go : sh && b === +p.dataset.on ? +p.dataset.wait + (moving ? 100 : 0) : 0, still = function (ms) { [].forEach.call(p.querySelectorAll('.in'), function (g) { g.style.transitionDelay = ms; }); };
        still(sh ? '' : late + 300 + 'ms');      // what leaves does not move: the place goes back only after the fade
        p.late = late; p.style.transitionDelay = late + 'ms'; [].forEach.call(p.querySelectorAll('.wire,.tip'), function (w) { w.style.transitionDelay = late + (w.classList.contains('tip') && sh ? 750 : 0) + 'ms'; });
        var d = nw && moving ? +tok(p).split(':')[1] || 0 : 0, on = function (v) { p.classList.toggle('now', v); p.classList.toggle('rest', sh && !v && has.any); };
        if (same) TT.push(setTimeout(function () { p.late = 0; still('300ms'); p.style.transitionDelay = '0ms'; [].forEach.call(p.querySelectorAll('.wire,.tip'), function (w) { w.style.transitionDelay = '0ms'; }); p.classList.remove('show', 'now', 'rest'); }, same));      // it comes and goes in the same sentence
        p.classList.toggle('show', sh); has.any = first; on(nw && d <= 400); if (nw && d > 400) TT.push(setTimeout(function () { var left = function (o) { o.style.transitionDelay = Math.max(0, o.late - d) + 'ms'; }; has.any = true; left(p); on(true); if (!first) { first = true; ps.forEach(function (o) { if (o.classList.contains('show') && !o.classList.contains('now')) { left(o); o.classList.add('rest'); } }); } }, d));
      });
      cur = i + 1; var q = S[i + 1]; if (q.go && q.go[b]) q.go[b](moving);
    }
    window.DECK = { set: set, n: n };
    document.addEventListener('ve:beat', function (e) { set(e.detail.scene, e.detail.beat, true); });
  };
})();
