/* parts0-numbers.js: numbers that a beginner can follow. Copy this file into the folder of the film (it loads before the other parts) and use k.nums.
   One rule: a calculation is shown as it is spoken. Each number has its own time, the row that is calculated has a light, and the result comes at its word.

   var n = k.nums, C = n.C;                 colours for one kind of thing in the whole film: C.teal C.ochre C.violet C.blue C.green C.clay C.navy
   n.f(-1.5)                                "−1.5" (a true minus sign)
   n.chip(x, y, w, v, c, H)                 a number in a field; y = its middle. 0 is pale, any other number has the colour c. v can be a text
   n.soft(x, y, w, v, c, z)                 the field is as strong as the number; z = the largest number
   n.eq(x, y, items, base)                  one line of a calculation. An item is a sign ('×') or { v, w, c, o, z, big }: o = its times, for example { on: 3, wait: '@three' }. Signs come with the item after them
   n.table({ x, y, w, cols, rows, rh, head })   cols: [{ t: 'Word', x: 24, a: 'start' }, { t: 'Score', x: 220, w: 74, c: C.teal }]. x = from the left edge of the table. rows = the names (first column)
      T.sheet(o)  T.names(o, hl)            the card; the names, with a light behind row r in the sentences hl[r], for example [['2@late'], ['4@fee']]
      T.head(c, o, t)  T.chip(r, c, v, o)  T.soft(r, c, v, o, z)  T.put(r, c, v, o, bold)  T.ask(r, c, o)       title, field, strong field, plain number, an open field "?"
      T.sum(c, v, o, name)  T.colhl(c, now)  T.ring(r, c, o)  T.X(c)  T.Y(r)  T.bottom
      T.frame(id, o) and T.way(r)           a frame that goes from row to row with k.fly(id, mv, [[ms, T.way(0), 1], [ms, T.way(1), 1, easing]])
   n.strip(x, y, w, H, parts, o)            a bar from 0 to 100. parts: [{ t: 'Start', v: 37, c: C.teal, o: {...} }]; n.at(x, w, 25) = the place of 25 on it
   n.bar(x, y, w, share, c, H)              a small bar, share from 0 to 1
   n.plane(x, y, u, N, o, names)            two axes with N steps of u units; x, y = the point zero. P.arrow(a, b, c, o, label)  P.at(a, b)  P.arc(from, to, r, o)   (degrees) */
(function () {
  var k = KIT, h = k.work, KP = h.KP, part = k.part, text = k.text, bold = 'font-weight:650', C = { teal: '#5E9698', ochre: '#A9803F', violet: '#A394B8', blue: '#4B7BD0', green: '#3F8F5F', clay: '#C0583F', navy: '#1E3566', pale: '#EEF0F4', grey: '#5E6B85' };
  function f(v) { return typeof v === 'number' ? (v < 0 ? '−' + -v : '' + v) : v; }
  function zero(v) { return v === 0 || v === '0' || v === '0%'; }
  function mix(a, b) { return Object.assign({}, a, b); }
  function chip(x, y, w, v, c, H) { var no = zero(v) || !c; H = H || 40; return '<rect x="' + x + '" y="' + (y - H / 2) + '" width="' + w + '" height="' + H + '" rx="9" fill="' + (no ? C.pale : c) + '"/>' + text(x + w / 2, y + 8.2, f(v), { a: 'middle', s: no ? (c ? 'fill:' + C.grey : bold) : bold + ';fill:#fff' }); }
  function soft(x, y, w, v, c, z) { var q = Math.min(1, Math.abs(v) / (z || 1)); return '<rect x="' + x + '" y="' + (y - 20) + '" width="' + w + '" height="40" rx="9" fill="' + C.pale + '"/>' + (v ? '<rect x="' + x + '" y="' + (y - 20) + '" width="' + w + '" height="40" rx="9" fill="' + c + '" fill-opacity="' + (.12 + .88 * q).toFixed(2) + '"/>' : '') + text(x + w / 2, y + 8.2, f(v), { a: 'middle', s: q > .7 ? bold + ';fill:#fff' : v ? bold : 'fill:' + C.grey }); }
  function eq(x, y, items, base) {
    var s = '', wait = [];
    items.forEach(function (q) {
      if (typeof q === 'string') { wait.push([x, q]); x += 44; return; }
      var w = q.w || Math.max(64, 26 + ('' + f(q.v)).length * 14), o = mix(base || {}, q.o || {}), g = wait.map(function (p) { return text(p[0] + 22, y + 9, p[1], { a: 'middle', s: bold + ';font-size:26px;fill:#4A5876' }); }).join('');
      wait = []; s += part(g + '<rect class="hl" x="' + (x - 6) + '" y="' + (y - 28) + '" width="' + (w + 12) + '" height="56" rx="13"/>' + (q.big ? '<rect class="sheet" x="' + x + '" y="' + (y - 22) + '" width="' + w + '" height="44" rx="10"/>' + text(x + w / 2, y + 9.2, f(q.v), { a: 'middle', s: bold + ';font-size:26px' }) : q.z ? soft(x, y, w, q.v, q.c, q.z) : chip(x, y, w, q.v, q.c, 44)), KP(o)); x += w + 2;
    });
    return s;
  }
  function table(q) {
    var X = q.x, Y0 = q.y, W = q.w, H0 = q.head || 56, rh = q.rh || 54, R = q.rows, cols = q.cols, H = H0 + R.length * rh + 14, Y = function (r) { return Y0 + H0 + 7 + rh * (r + .5); }, mid = function (c) { return X + cols[c].x + (cols[c].w || 0) / 2; };
    return {
      X: function (c) { return X + cols[c].x; }, Y: Y, bottom: Y0 + H, mid: mid,
      sheet: function (o, plus) { return part('<rect class="sheet" x="' + X + '" y="' + Y0 + '" width="' + W + '" height="' + (H + (plus || 0)) + '" rx="12"/><path class="rule" d="M' + (X + 20) + ',' + (Y0 + H0) + ' H' + (X + W - 20) + '"/>', KP(o)); },
      names: function (o, hl) { return R.map(function (t, r) { return part('<rect class="hl" x="' + (X + 12) + '" y="' + (Y(r) - rh / 2 + 3) + '" width="' + (W - 24) + '" height="' + (rh - 6) + '" rx="8"/>' + text(X + (cols[0].x || 24), Y(r) + 8.2, t), KP(mix(typeof o === 'function' ? o(r) : o, { now: (hl || [])[r] || [] }))); }).join(''); },
      head: function (c, o, t) { return part(c === 0 && cols[0].a !== 'middle' ? text(X + (cols[0].x || 24), Y0 + H0 / 2 + 9, t || cols[0].t, { s: bold }) : text(mid(c), Y0 + H0 / 2 + 9, t || cols[c].t, { a: 'middle', s: bold }), KP(o)); },
      heads: function (o) { var T = this; return cols.map(function (_, c) { return T.head(c, o); }).join(''); },
      chip: function (r, c, v, o) { return part(chip(X + cols[c].x, Y(r), cols[c].w || 74, v, cols[c].c), KP(o)); },
      soft: function (r, c, v, o, z) { return part(soft(X + cols[c].x, Y(r), cols[c].w || 74, v, cols[c].c, z), KP(o)); },
      put: function (r, c, v, o, b) { return part(text(mid(c), Y(r) + 8.2, f(v), { a: 'middle', s: b ? bold : '' }), KP(o)); },
      ask: function (r, c, o) { var w = cols[c].w || 74; return part('<rect class="own" x="' + (X + cols[c].x) + '" y="' + (Y(r) - 19) + '" width="' + w + '" height="38" rx="9" fill="#EAF1FD" stroke="#4680DB" stroke-width="2" stroke-dasharray="6 5"/>' + text(mid(c), Y(r) + 8.2, '?', { a: 'middle', s: bold }), KP(o)); },
      sum: function (c, v, o, name) { var w = cols[c].w || 74, y = Y0 + H + 24; return part('<path class="rule" d="M' + (X + cols[c].x - 10) + ',' + (Y0 + H - 4) + ' h' + (w + 20) + '"/><rect class="hl" x="' + (X + cols[c].x - 4) + '" y="' + (y - 24) + '" width="' + (w + 8) + '" height="48" rx="10"/>' + (name === 0 ? '' : text(X + cols[c].x - 22, y + 8.2, name || 'Sum', { a: 'end', s: bold })) + text(mid(c), y + 8.2, f(v), { a: 'middle', s: bold + ';font-size:26px' }), KP(o)); },   // give T.sheet(o, 54) when a sum stands on the card
      colhl: function (c, now, o) { return part('<rect class="hl" x="' + (X + cols[c].x - 14) + '" y="' + (Y0 + 8) + '" width="' + ((cols[c].w || 74) + 28) + '" height="' + (H - 16) + '" rx="10"/>', KP(mix({ on: 0, now: now }, o))); },
      ring: function (r, c, o) { return part('<rect class="own" x="' + (X + cols[c].x - 7) + '" y="' + (Y(r) - 26) + '" width="' + ((cols[c].w || 74) + 14) + '" height="52" rx="13" fill="none" stroke="#4680DB" stroke-width="4"/>', KP(o)); },
      frame: function (id, o) { return part('<g id="' + id + '"><rect class="own" x="' + (X + 6) + '" y="' + (Y(0) - rh / 2) + '" width="' + (W - 12) + '" height="' + rh + '" rx="12" fill="none" stroke="#4680DB" stroke-width="4"/></g>', KP(o)); },
      way: function (r) { return [0, r * rh]; }
    };
  }
  function strip(x, y, w, H, parts, o) {
    var p = 0, s = part('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '" rx="10" fill="' + C.pale + '"/>' + text(x, y + H + 30, '0', { a: 'middle', c: 'k' }) + text(x + w, y + H + 30, '100', { a: 'middle', c: 'k' }), KP(o));
    parts.forEach(function (q) { var a = x + w * p / 100, b = w * q.v / 100; p += q.v; s += part('<rect class="hl" x="' + (a - 3) + '" y="' + (y - 7) + '" width="' + (b + 6) + '" height="' + (H + 14) + '" rx="12"/><rect x="' + (a + 1.5) + '" y="' + y + '" width="' + (b - 3) + '" height="' + H + '" rx="8" fill="' + q.c + '"/>' + (b > ('' + q.t).length * 13 + 22 ? text(a + b / 2, y + H / 2 + 8.2, q.t, { a: 'middle', s: bold + ';fill:' + (q.ink || '#fff') }) : text(a + b / 2, y - 16, q.t, { a: 'middle', s: bold })) + (q.end === 0 ? '' : text(a + b, y + H + 30, f(q.end || Math.round(p * 10) / 10), { a: 'middle', c: 'k' })), KP(q.o || o)); });
    return s;
  }
  function plane(x, y, u, N, o, names) {
    var g = '', i, at = function (a, b) { return [x + a * u, y - b * u]; }, r = function (d) { return d * Math.PI / 180; };
    for (i = 1; i <= N; i++) g += '<path d="M' + (x + i * u) + ',' + y + ' V' + (y - N * u) + ' M' + x + ',' + (y - i * u) + ' H' + (x + N * u) + '" stroke="#E3E8F1" stroke-width="1.5" fill="none"/>' + text(x + i * u, y + 28, i, { a: 'middle', c: 'k' }) + text(x - 16, y - i * u + 8, i, { a: 'end', c: 'k' });
    g += '<path d="M' + x + ',' + (y - N * u - 14) + ' V' + y + ' H' + (x + N * u + 14) + '" stroke="#4A5876" stroke-width="2.5" fill="none"/>' + text(x - 16, y + 28, '0', { a: 'end', c: 'k' });
    if (names) g += text(x + N * u + 24, y + 8, names[0], { s: bold }) + text(x, y - N * u - 26, names[1], { a: 'middle', s: bold });
    return {
      s: part(g, KP(o)), at: at,
      arrow: function (a, b, c, q, t, side) { var p = at(a, b), L = Math.hypot(p[0] - x, p[1] - y), dx = (p[0] - x) / L, dy = (p[1] - y) / L, e = [p[0] - dx * 15, p[1] - dy * 15], n = [-dy * 8, dx * 8]; return part('<path d="M' + x + ',' + y + ' L' + e + '" stroke="' + c + '" stroke-width="5" stroke-linecap="round" fill="none"/><path d="M' + p + ' L' + (e[0] - dx * 3 + n[0]) + ',' + (e[1] - dy * 3 + n[1]) + ' L' + (e[0] - dx * 3 - n[0]) + ',' + (e[1] - dy * 3 - n[1]) + ' Z" fill="' + c + '"/>' + (t ? text(p[0] + (side ? side[0] : 14), p[1] + (side ? side[1] : -10), t, { s: bold }) : ''), KP(q)); },
      arc: function (a, b, R, q, t) { var p = [x + R * Math.cos(r(a)), y - R * Math.sin(r(a))], e = [x + R * Math.cos(r(b)), y - R * Math.sin(r(b))], m = r((a + b) / 2); return part('<path d="M' + p + ' A' + R + ',' + R + ' 0 0 ' + (b > a ? 0 : 1) + ' ' + e + '" stroke="#4680DB" stroke-width="4" fill="none"/>' + (t ? text(x + (R + 26) * Math.cos(m), y - (R + 26) * Math.sin(m) + 8, t, { a: 'middle', s: bold }) : ''), KP(q)); }
    };
  }
  k.nums = { C: C, f: f, chip: chip, soft: soft, eq: eq, table: table, strip: strip, plane: plane, at: function (x, w, v) { return x + w * v / 100; }, bar: function (x, y, w, v, c, H) { H = H || 24; return '<rect x="' + x + '" y="' + (y - H / 2) + '" width="' + w + '" height="' + H + '" rx="6" fill="' + C.pale + '"/>' + (v ? '<rect x="' + x + '" y="' + (y - H / 2) + '" width="' + Math.max(4, w * Math.min(1, v)) + '" height="' + H + '" rx="6" fill="' + c + '"/>' : ''); } };
})();
