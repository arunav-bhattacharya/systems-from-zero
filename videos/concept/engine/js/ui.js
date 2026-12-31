/* Flat software: small pictures of apps and systems, a code panel, a table, bars. Software is flat; only the analogy is 3D. */
(function () {
  var k = KIT, part = k.part, text = k.text, NAVY = k.NAVY;
  // ---- small flat pictures of apps and systems, 108 wide and 84 high
  var DEV = {
    chat: ['#DCE5F4', '<rect x="-4" y="-12" width="48" height="15" rx="7" fill="#B9C9E4"/><rect x="-44" y="12" width="56" height="15" rx="7" fill="#E6E1D8"/>'],
    mail: ['#E2DAEA', '<rect x="-27" y="-11" width="54" height="38" rx="4" fill="#fff" stroke="#84749B" stroke-width="2"/><path d="M-26,-8 L0,11 L26,-8" fill="none" stroke="#84749B" stroke-width="2" stroke-linejoin="round"/>'],
    bill: ['#EBD3CB', '<g transform="translate(-26 8) scale(1.7)">' + '<path d="M-8,-6 V6.5 a8,3 0 0 0 16,0 V-6" fill="#EBD3CB" stroke="#A06353" stroke-width="1.3"/><ellipse cx="0" cy="-6" rx="8" ry="3" fill="#fff" stroke="#A06353" stroke-width="1.3"/><path d="M-8,.3 a8,3 0 0 0 16,0" fill="none" stroke="#A06353" stroke-width="1.3"/></g><path d="M2,-3 H42 M2,9 H42 M2,21 H26" stroke="#D3D8E3" stroke-width="4" stroke-linecap="round"/>'],
    bank: ['#CCE0E0', '<path d="M-28,1 L0,-14 L28,1 Z" fill="#CCE0E0" stroke="#47787B" stroke-width="2" stroke-linejoin="round"/><path d="M-19,5 V21 M-6.4,5 V21 M6.4,5 V21 M19,5 V21" stroke="#47787B" stroke-width="4"/><path d="M-28,26 H28" stroke="#47787B" stroke-width="4" stroke-linecap="round"/>'],
    cal: ['#DDE4CB', '<g fill="#D3D8E3">' + [0, 1, 2].map(function (b) { return [0, 1, 2, 3, 4].map(function (a) { return '<rect x="' + (-38 + a * 16) + '" y="' + (-13 + b * 15) + '" width="11" height="10" rx="2"' + (a === 3 && b === 1 ? ' fill="#72824E"' : '') + '/>'; }).join(''); }).join('') + '</g>'],
    serve: ['#DCE5F4', '<g transform="translate(0 7) scale(1.7)"><g fill="#DCE5F4" stroke="#2C4273" stroke-width="1.2"><rect x="-13" y="-9" width="26" height="8" rx="2"/><rect x="-13" y="1" width="26" height="8" rx="2"/></g><path d="M-9.5,-5 h.1 M-9.5,5 h.1" stroke="#2C4273" stroke-width="2.4" stroke-linecap="round"/><path d="M-4,-5 H9 M-4,5 H9" stroke="#2C4273" stroke-width="1.3" stroke-linecap="round"/></g>']
  };
  function dev(kind, x, y, s) {
    var g; if (kind === 'phone') g = '<rect x="-25" y="-46" width="50" height="92" rx="10" fill="#36425C"/><rect x="-21" y="-40" width="42" height="80" rx="6" fill="#fff"/><circle cx="0" cy="-8" r="13" fill="#C6DAD8"/><path d="M-6,-11 v6 M-2,-15 v14 M2,-13 v10 M6,-10 v4" stroke="#477A74" stroke-width="2.2" stroke-linecap="round"/><path d="M-13,16 H13 M-13,25 H5" stroke="#D3D8E3" stroke-width="4" stroke-linecap="round"/>';
    else g = '<rect x="-54" y="-42" width="108" height="84" rx="9" fill="#fff" stroke="#AEB8CB" stroke-width="1.4"/><path d="M-54,-24 V-33 a9,9 0 0 1 9,-9 H45 a9,9 0 0 1 9,9 V-24 Z" fill="' + DEV[kind][0] + '" stroke="#AEB8CB" stroke-width="1.4"/><g fill="#fff"><circle cx="-44" cy="-33" r="2.6"/><circle cx="-36" cy="-33" r="2.6"/><circle cx="-28" cy="-33" r="2.6"/></g>' + DEV[kind][1];
    return '<g transform="translate(' + x + ' ' + y + ') scale(' + (s || 1) + ')" filter="url(#lift1)">' + g + '</g>';
  }

  // ---- code and output. Colours of the text: k.tok.s(string), .k(keyword), .d(decorator), .n(number)
  var span = function (c) { return function (t) { return '<tspan fill="' + c + '">' + t + '</tspan>'; }; }, tok = { s: span('#067D17'), k: span('#0033B3'), d: span('#9E880D'), n: span('#1750EB') };
  function mono(x, y, t) { return '<text class="mono" xml:space="preserve" x="' + x + '" y="' + y + '">' + t + '</text>'; }
  // lines: [html, now-list]. o: { on, off, wait, step (ms between the lines), rows (px, 42), colour }. One character is 13.8 px wide.
  function code(x, y, w, title, lines, o) {
    o = o || {}; var H = o.rows || 42, s = part(k.paper(x, y, w, 84 + lines.length * H + 4, title, o.colour || '#8793AC'), { on: o.on || 1, off: o.off, cls: 'keep', wait: o.wait });
    lines.forEach(function (l, i) { l = [].concat(l); var ly = y + 94 + i * H; s += part(k.hi(x + 12, ly, w - 24) + mono(x + 23, ly + 8, l[0]), { on: o.on || 1, off: o.off, now: l[1] || [], wait: (typeof o.wait === 'string' ? k.when(o.on || 1, o.wait) : o.wait || 0) + (o.step || 200) * (i + 1), cls: 'code' }); });
    return s;
  }
  // a table: heads, rows of cells, x of each column. o.rows[i] = the options of a row (on, now, wait)
  function table(x, y, w, xs, heads, rows, o) {
    o = o || {}; var H = o.h || 54, s = part('<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + (58 + rows.length * H) + '" rx="18"/>' + heads.map(function (t, i) { return text(xs[i], y + 37, t, { s: 'font-weight:650' }); }).join('') + '<path class="rule" d="M' + x + ',' + (y + 56) + ' H' + (x + w) + '"/>', { on: o.on || 1, off: o.off, cls: 'keep', wait: o.wait });
    rows.forEach(function (r, i) { var ry = y + 58 + H * (i + .5); s += part(k.hi(x + 10, ry, w - 20) + r.map(function (t, j) { return text(xs[j], ry + 8.2, t, j ? {} : { c: 'k' }); }).join(''), Object.assign({ on: o.on || 1, off: o.off }, (o.rows || [])[i])); });
    return s;
  }
  // bars on one scale. rows: [name, value, text of the value, options]; max gives the full width; o.track 0: no pale track (for numbers that are not a share)
  function bars(x, y, w, rows, max, o) {
    o = o || {}; var H = o.h || 62, nx = o.name || 190;
    return rows.map(function (r, i) { var by = y + i * H, bw = Math.max(6, (w - nx - 130) * r[1] / max); return part(text(x + nx - 16, by + 8.2, r[0], { a: 'end' }) + (o.track === 0 ? '' : '<rect x="' + (x + nx) + '" y="' + (by - 17) + '" width="' + (w - nx - 130) + '" height="34" rx="6" fill="#EEF0F4"/>') + '<rect class="bar" x="' + (x + nx) + '" y="' + (by - 17) + '" width="' + bw + '" height="34" rx="6"/>' + text(x + nx + bw + 14, by + 8.2, r[2]), Object.assign({ on: 1 }, r[3])); }).join('');
  }
  // ---- a window of an app, a chat message with some lines, a row of word cards, a thought cloud, a page of text, a share bar
  function win(x, y, w, h, title, icon, fill) { return '<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="18"/>' + (title ? k.head(x, y, w, icon || 'chat', title, fill || '#EDF1F8') : ''); }
  function input(x, y, w, t) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="46" rx="23" fill="#fff" stroke="#C3CAD8" stroke-width="1.4"/><circle cx="' + (x + w - 23) + '" cy="' + (y + 23) + '" r="14" fill="' + NAVY + '"/><path d="M' + (x + w - 23) + ',' + (y + 29.5) + ' v-12 m-5,5 l5,-5 l5,5" fill="none" stroke="#fff" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/>' + (t ? text(x + 22, y + 31, t) : ''); }
  // a message: its lines, at the left (an answer) or with o.right = the right edge (a question). It gives { s, h, w }
  function msg(x, y, lines, o) { o = o || {}; lines = [].concat(lines); var w = Math.max.apply(null, lines.map(function (t) { return k.tw(t.replace(/<[^>]+>/g, '')); })) + 36, h = lines.length * 30 + 16; if (o.right) x = o.right - w; return { w: w, h: h, x: x, s: '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14" fill="' + (o.fill || (o.right ? '#DCE5F4' : '#F0EDE6')) + '"/>' + lines.map(function (t, i) { return text(x + 18, y + 31 + i * 30, t); }).join('') }; }
  // cards in one row, from x on: [{ x, w, cx, s }]. The words of a story and the tokens of a text look the same
  function words(x, y, list, o) { o = o || {}; var g = o.gap === undefined ? 8 : o.gap; return list.map(function (t) { var w = k.tw(t) + (o.pad || 28), r = { x: x, w: w, cx: x + w / 2, y: y, s: '<rect class="card" x="' + x + '" y="' + (y - 21) + '" width="' + w + '" height="42" rx="8"/>' + text(x + w / 2, y + 8.2, t, { a: 'middle' }) }; x += w + g; return r; }); }
  function slot(x, y, w, t) { return '<rect x="' + x + '" y="' + (y - 21) + '" width="' + w + '" height="42" rx="8" fill="none" stroke="' + NAVY + '" stroke-width="1.8" stroke-dasharray="7 6"/>' + (t ? text(x + w / 2, y + 8.2, t, { a: 'middle' }) : ''); }
  // a cloud of thought: its bumps, and two small bubbles that lead to the head at (hx, hy)
  function cloud(cx, cy, w, h, hx, hy) { var a = w / 2, b = h / 2, dx = hx - cx, dy = hy - cy, d = '', n = 14, i, p = [], q; for (i = 0; i < n; i++) { q = i / n * 6.2832; p.push([cx + a * Math.sign(Math.cos(q)) * Math.pow(Math.abs(Math.cos(q)), .72), cy + b * Math.sign(Math.sin(q)) * Math.pow(Math.abs(Math.sin(q)), .72)]); } p.forEach(function (m, j) { var e = p[(j + 1) % n], r = Math.hypot(e[0] - m[0], e[1] - m[1]) * .62; d += (j ? '' : 'M' + m[0].toFixed(1) + ',' + m[1].toFixed(1)) + ' A' + r.toFixed(1) + ',' + r.toFixed(1) + ' 0 0 1 ' + e[0].toFixed(1) + ',' + e[1].toFixed(1); });
    var t = Math.min(a / Math.abs(dx || 1), b / Math.abs(dy || 1)), u = function (f, r) { var z = t + (1 - t) * f; return '<circle cx="' + (cx + dx * z) + '" cy="' + (cy + dy * z) + '" r="' + r + '" fill="#fff" stroke="#C3CAD8" stroke-width="1.4"/>'; }; return '<path class="sheet" d="' + d + ' Z"/>' + u(.38, 11) + u(.7, 6.5); }
  function page(x, y, z, c) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + (z || 1) + ')"><rect x="-20" y="-27" width="40" height="54" rx="4" fill="#fff" stroke="#8793AC" stroke-width="1.4"/><path d="M-12,-16 H12 M-12,-8 H12 M-12,0 H12 M-12,8 H12 M-12,16 H4" stroke="' + (c || '#B9C1D0') + '" stroke-width="2.4" stroke-linecap="round"/></g>'; }
  // one bar that is divided: [[name, share, colour, colour of the text]]. A name shows only where it fits
  function share(x, y, w, h, list) { var id = 'sh' + Math.round(x) + '_' + Math.round(y) + '_' + (share.n = (share.n || 0) + 1), at = x; return '<clipPath id="' + id + '"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9"/></clipPath><g clip-path="url(#' + id + ')">' + list.map(function (l) { var q = w * l[1], t = l[0] && k.tw(l[0]) + 16 < q ? text(at + q / 2, y + h / 2 + 8.2, l[0], { a: 'middle', s: 'fill:' + (l[3] || '#1F2A44') }) : '', z = '<rect x="' + at + '" y="' + y + '" width="' + (q + .5) + '" height="' + h + '" fill="' + l[2] + '"/>' + t; at += q; return z; }).join('') + '</g>'; }
  function note(x, y, t, a) { return '<text x="' + x + '" y="' + y + '" class="k" style="font-size:20px"' + (a ? ' text-anchor="' + a + '"' : '') + '>' + t + '</text>'; }
  Object.assign(k, { win: win, input: input, msg: msg, words: words, slot: slot, cloud: cloud, page: page, share: share, note: note });
  Object.assign(k, { dev: dev, tok: tok, mono: mono, code: code, table: table, bars: bars });
})();
