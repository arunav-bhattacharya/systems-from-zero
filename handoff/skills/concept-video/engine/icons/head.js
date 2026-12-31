/* Known things: one tile for each kind of thing that the industry knows by its sign (Pod, node, etcd, API server, container, image, database, queue, model ...). Made by make.py from icons.json; do not edit the list by hand.
   A tile looks like an icon of Apple: a round square, a soft gradient, a fine light edge, one white sign. One kind of thing = one sign and one colour, in all films.
   Signs: the Kubernetes Icons Set (The Kubernetes Authors, Apache 2.0 or CC BY 4.0; changed: the blue frame is gone, the sign is white on a tile), the etcd logo (CNCF artwork), Lucide (ISC), Simple Icons (CC0).
   api, controller, scheduler and kubelet have signs of their own: the official set has the same gears for all of them. The logos belong to their owners; they stand here only to name the thing.

   k.known.names                          all names. k.known.add(name, label, colour, sign) adds a kind for one film or one site
   k.known(name, x, y, size, o)          the tile alone, (x, y) is its middle. o.state: 'dead' (clay) or 'new' (green); o.c: another colour
   k.icon(name, x, y, z), t.win(..., name), t.block(..., name), k.label(..., { icon: name })      a tile is also a sign of each window, block and label
   k.duoI(name, x, y, w, head, second line, o, c, f, o2)      the card with two lines, with its tile at the left
   k.crate(x, y, w, h, text, { state, sign, sub })            a container: the side of a shipping container with its ribs, and a plate with a name
   k.rack(w, h, state)                                         the front of a server: metal, drive bays, lights. As a drawing with its corner at 0, 0 */
(function () {
  if (KIT.known) return;      // the engine has it already
  var k = KIT, KNOWN = {
/*KNOWN*/
  };
  // the round square of Apple: the corner has no point where it starts (a superellipse)
  var SQ = (function () { var s = '', i, n = 72, e = 2 / 5; for (i = 0; i < n; i++) { var a = 2 * Math.PI * i / n, c = Math.cos(a), q = Math.sin(a); s += (i ? 'L' : 'M') + (12 * Math.sign(c) * Math.pow(Math.abs(c), e)).toFixed(2) + ' ' + (12 * Math.sign(q) * Math.pow(Math.abs(q), e)).toFixed(2); } return s + 'Z'; })();
  var mix = function (h, to, a) { return '#' + [1, 3, 5].map(function (i) { return Math.round(parseInt(h.substr(i, 2), 16) * (1 - a) + parseInt(to.substr(i, 2), 16) * a).toString(16).padStart(2, '0'); }).join(''); };
  var STATE = { dead: '#B4553F', 'new': '#3F8F5F', off: '#9AA5B8' };
  // two tones, light on top; url() of the gradient
  k.twoTone = function (c) { return k.grad([mix(c, '#FFFFFF', .22), mix(c, '#0B1B3A', .10)]); };
  k.squircle = function (z, fill, more) { return '<path transform="scale(' + z / 24 + ')" d="' + SQ + '" fill="' + fill + '"' + (more || '') + '/>'; };
  k.known = function (name, x, y, size, o) {
    var q = KNOWN[name]; if (!q) throw new Error('no known thing with the name "' + name + '": ' + Object.keys(KNOWN).join(' ')); o = o || {}; var z = (size || 32) / 24, c = o.c || STATE[o.state] || q[1];
    return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="' + SQ + '" fill="' + k.twoTone(c) + '"/><path d="' + SQ + '" transform="scale(.965)" fill="none" stroke="' + k.grad([mix(c, '#FFFFFF', .62), mix(c, '#FFFFFF', .12)]) + '" stroke-width=".7"/>' + q[2].replace(/@/g, c) + '</g>';
  };
  k.known.sign = function (name, x, y, size, c) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + size / 15 + ')">' + KNOWN[name][2].replace(/#fff\b/g, c || '#1F2A44').replace(/@/g, 'none') + '</g>'; };      // the sign without its tile
  k.known.names = Object.keys(KNOWN); k.known.say = function (n) { return KNOWN[n][0]; }; k.known.colour = function (n) { return KNOWN[n][1]; };
  // the same names as signs of windows, blocks and labels
  var OWN = {}, tile = k.tile, sign = function (n) { if (!k.SIGN[n]) { OWN[n] = 1; k.SIGN[n] = k.known(n, 0, 0, 22); } };      // a name that the engine had before keeps its old sign, so old films stay as they are
  k.tile = function (name, x, y, z) { return OWN[name] ? k.known(name, x, y, 32 * (z || 1)) : tile(name, x, y, z); };
  Object.keys(KNOWN).forEach(sign);
  // one more kind of thing, from parts.js: its label, the colour of its tile, a white sign on a grid of 24 with its middle at 0, 0
  k.known.add = function (name, say, colour, svg) { if (KNOWN[name]) throw new Error('this thing is there already: ' + name); KNOWN[name] = [say, colour, svg]; sign(name); };

  // the whale of Docker, as every engineer knows it (logos.js has another form of it)
  k.whale = function (x, y, z) { z = z / 24; return '<g class="own" transform="translate(' + (x - 12 * z) + ' ' + (y - 12 * z) + ') scale(' + z + ')"><path d="M13.983 11.078h2.119a.186.186 0 00.186-.185V9.006a.186.186 0 00-.186-.186h-2.119a.185.185 0 00-.185.185v1.888c0 .102.083.185.185.185m-2.954-5.43h2.118a.186.186 0 00.186-.186V3.574a.186.186 0 00-.186-.185h-2.118a.185.185 0 00-.185.185v1.888c0 .102.082.185.185.185m0 2.716h2.118a.187.187 0 00.186-.186V6.29a.186.186 0 00-.186-.185h-2.118a.185.185 0 00-.185.185v1.887c0 .102.082.185.185.186m-2.93 0h2.12a.186.186 0 00.184-.186V6.29a.185.185 0 00-.185-.185H8.1a.185.185 0 00-.185.185v1.887c0 .102.083.185.185.186m-2.964 0h2.119a.186.186 0 00.185-.186V6.29a.185.185 0 00-.185-.185H5.136a.186.186 0 00-.186.185v1.887c0 .102.084.185.186.186m5.893 2.715h2.118a.186.186 0 00.186-.185V9.006a.186.186 0 00-.186-.186h-2.118a.185.185 0 00-.185.185v1.888c0 .102.082.185.185.185m-2.93 0h2.12a.185.185 0 00.184-.185V9.006a.185.185 0 00-.184-.186h-2.12a.185.185 0 00-.184.185v1.888c0 .102.083.185.185.185m-2.964 0h2.119a.185.185 0 00.185-.185V9.006a.185.185 0 00-.184-.186h-2.12a.186.186 0 00-.186.186v1.887c0 .102.084.185.186.185m-2.92 0h2.12a.185.185 0 00.184-.185V9.006a.185.185 0 00-.184-.186h-2.12a.185.185 0 00-.184.185v1.888c0 .102.082.185.185.185M23.763 9.89c-.065-.051-.672-.51-1.954-.51-.338.001-.676.03-1.01.087-.248-1.7-1.653-2.53-1.716-2.566l-.344-.199-.226.327c-.284.438-.49.922-.612 1.43-.23.97-.09 1.882.403 2.661-.595.332-1.55.413-1.744.42H.751a.751.751 0 00-.75.748 11.376 11.376 0 00.692 4.062c.545 1.428 1.355 2.48 2.41 3.124 1.18.723 3.1 1.137 5.275 1.137.983.003 1.963-.086 2.93-.266a12.248 12.248 0 003.823-1.389c.98-.567 1.86-1.288 2.61-2.136 1.252-1.418 1.998-2.997 2.553-4.4h.221c1.372 0 2.215-.549 2.68-1.009.309-.293.55-.65.707-1.046l.098-.288Z" fill="#2496ED"/></g>'; };
  // the card with two lines, 94 high, with the tile of its thing at the left. o2: the second line comes at its own word
  k.duoI = function (name, x, y, w, a, b, o, f, o2) {
    var t = k.work, KP = t.KP, z = 58, tx = x + 20 + z + 16; if (Math.max(k.tw2(a, 24, 650), k.tw(b)) + tx - x + 16 > w) throw new Error('card too narrow: ' + a + ' / ' + b + ', it needs ' + Math.ceil(Math.max(k.tw2(a, 24, 650), k.tw(b)) + tx - x + 16));
    return k.part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/>' + (name === 'whale' ? k.whale(x + 18 + z / 2, y + 47, z) : k.known(name, x + 18 + z / 2, y + 47, z)) + k.text(tx, y + 39, a, t.B), KP(o)) + k.part(k.text(tx, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  };
  // a tile with a body, for a scene with depth: st.move(id, ...) moves it, as with st.solid. z: its size, o: state, d (thickness)
  k.studio.tile3 = function (id, name, z, o) {
    o = o || {}; var c = STATE[o.state] || o.c || KNOWN[name][1], side = mix(c, '#0B1B3A', .38), d = o.d === undefined ? 30 : o.d, i, face = function (fill) { return '<svg width="' + z + '" height="' + z + '" viewBox="-12 -12 24 24" style="position:absolute;left:0;top:0;overflow:visible"><path d="' + SQ + '" fill="' + fill + '"/></svg>'; }, s = '<div class="a d3" id="' + id + '" style="left:' + -z / 2 + 'px;top:' + -z / 2 + 'px;width:' + z + 'px;height:' + z + 'px;">';
    for (i = d; i > 0; i -= 3) s += '<div class="lay" style="transform:translateZ(' + -i + 'px)">' + face(side) + '</div>';
    return s + '<div class="lay" style="transform:translateZ(0px)"><svg width="' + z + '" height="' + z + '" viewBox="-12 -12 24 24" style="position:absolute;left:0;top:0;overflow:visible">' + k.known(name, 0, 0, 24, { c: c }) + '</svg></div>' + (o.text ? '<div class="a t" style="left:' + (z / 2 - 100) + 'px;top:' + (z + 5) + 'px;width:200px;text-align:center;white-space:nowrap;font-size:' + (o.fs || 22) + 'px;font-weight:600;color:' + (o.state === 'dead' ? '#8E3A26' : '#1F2A44') + '">' + o.text + '</div>' : '') + '</div>';
  };

  // a thing with a body and a drawn front, for a scene with depth. side: the colour of its thickness, r: its corner
  var slab = function (id, w, h, d, r, side, front, rim) {
    var i, s = '<div class="a d3" id="' + id + '" style="left:' + -w / 2 + 'px;top:' + -h / 2 + 'px;width:' + w + 'px;height:' + h + 'px;border-radius:' + r + 'px">';
    for (i = d; i > 0; i -= 4) s += '<div class="lay" style="border-radius:' + r + 'px;background:' + side + ';transform:translateZ(' + -i + 'px)"></div>';
    return s + '<div class="lay" style="border-radius:' + r + 'px;transform:translateZ(0px)"><svg width="' + w + '" height="' + h + '" style="position:absolute;left:0;top:0;overflow:visible">' + front + '</svg></div>' + (rim ? '<div class="a" id="' + id + 'r" style="inset:-3px;border-radius:' + (r + 3) + 'px;transform:translateZ(3px);border:5px solid #4680DB;opacity:0"></div>' : '') + '</div>';
  };
  k.studio.crate3 = function (id, t, w, h, o) { o = o || {}; return slab(id, w, h, o.d || 40, 9, mix(STATE[o.state] || o.c || '#2C86B8', '#0B1B3A', .34), k.crate(0, 0, w, h, t, o)); };
  // a server with a body. id + 'r' is its blue rim (st.glow). state 'dead': only the front without light, to lay it over the server that stops
  k.studio.rack3 = function (id, w, h, o) { o = o || {}; return slab(id, w, h, o.state === 'dead' ? 0 : o.d || 48, 16, '#8C99AF', k.rack(w, h, o.state, o.name), o.state !== 'dead'); };

  // a thing with a body changes its state at `at` ms: the second one (id2) comes over the first one, and only then the first one goes. So nothing gets pale in between
  k.studio.swap = function (id, id2, mv, p, at) { var v = k.studio, q = Object.assign({}, p, { z: (p.z || 0) + 1 }), off = function (x) { return Object.assign({}, x, { o: 0 }); }; v.move(id2, mv, [[0, off(q)], [at, off(q)], [at + 110, q]]); v.move(id, mv, [[0, p], [at + 150, p], [at + 152, off(p)]]); };

  // the side of a shipping container: a frame, ribs, four corner blocks, a plate for the name
  k.crate = function (x, y, w, h, t, o) {
    o = o || {}; var c = STATE[o.state] || o.c || '#2C86B8', i, n = Math.round((w - 24) / 15), g = (w - 24) / n, s = '<g class="own" transform="translate(' + x + ' ' + y + ')"><rect width="' + w + '" height="' + h + '" rx="9" fill="' + k.twoTone(c) + '"/>', d = mix(c, '#0B1B3A', .30), l = mix(c, '#FFFFFF', .34);
    for (i = 0; i <= n; i++) s += '<path d="M' + (12 + i * g).toFixed(1) + ',13 V' + (h - 13) + '" stroke="' + d + '" stroke-opacity=".55" stroke-width="2.600"/><path d="M' + (14.4 + i * g).toFixed(1) + ',13 V' + (h - 13) + '" stroke="' + l + '" stroke-opacity=".5" stroke-width="1.600"/>';
    s += '<rect x="1.200" y="1.200" width="' + (w - 2.4) + '" height="' + (h - 2.4) + '" rx="8" fill="none" stroke="' + d + '" stroke-opacity=".55" stroke-width="2.400"/><path d="M6,8.500 H' + (w - 6) + ' M6,' + (h - 8.5) + ' H' + (w - 6) + '" stroke="' + l + '" stroke-opacity=".7" stroke-width="3" stroke-linecap="round"/>';
    [[0, 0], [w - 13, 0], [0, h - 11], [w - 13, h - 11]].forEach(function (q) { s += '<rect x="' + q[0] + '" y="' + q[1] + '" width="13" height="11" rx="3.500" fill="' + d + '"/><circle cx="' + (q[0] + 6.5) + '" cy="' + (q[1] + 5.5) + '" r="2" fill="' + l + '"/>'; });
    if (t) { var fs = o.fs || 24, tw = k.tw2 ? k.tw2(t, fs, 650) : t.length * fs * .56, ic = o.sign ? fs * 1.75 : 0, pw = tw + ic + 34, ph = Math.min(h - 26, fs * (o.sub ? 2.5 : 1.95)), px = (w - pw) / 2, py = (h - ph) / 2;
      s += '<rect x="' + px + '" y="' + py + '" width="' + pw + '" height="' + ph + '" rx="8" fill="#FFFFFF"/>' + (o.sign ? (o.sign === 'whale' ? k.whale(px + 17 + fs * .72, h / 2, fs * 1.55) : k.known(o.sign, px + 15 + fs * .68, h / 2, fs * 1.4)) : '') + '<text x="' + (px + 17 + ic) + '" y="' + (h / 2 + fs * (o.sub ? -.08 : .35)) + '" style="font-size:' + fs + 'px;font-weight:650;fill:' + (o.state === 'dead' ? '#8E3A26' : '#1F2A44') + '">' + t + '</text>' + (o.sub ? '<text x="' + (px + 17 + ic) + '" y="' + (h / 2 + fs * .92) + '" style="font-size:20px;fill:#4A5670">' + o.sub + '</text>' : ''); }
    return s + '</g>';
  };

  // the front of a server, as it stands in a rack: a metal frame, a strip with drive bays and a light, and an open bay for the programs. state: 'dead' = no light
  k.rack = function (w, h, state, name, note) {
    var tw = name ? k.tw2(name, 22, 650) + 14 : 0, dead = state === 'dead', M = dead ? ['#EDE7E6', '#D3C8C6', '#A99C9A'] : ['#F2F5FA', '#CBD5E4', '#8896AE'], L = dead ? '#B4553F' : '#38B26A', s = '<g class="own"><rect x=".8" y=".8" width="' + (w - 1.6) + '" height="' + (h - 1.6) + '" rx="16" fill="' + k.grad([M[0], M[1]]) + '" stroke="' + M[2] + '" stroke-width="1.6"/><rect x="3.200" y="3.200" width="' + (w - 6.4) + '" height="' + (h - 6.4) + '" rx="14" fill="none" stroke="#fff" stroke-opacity=".85" stroke-width="1.6"/>', i;
    [[14, 14], [w - 14, 14], [14, h - 14], [w - 14, h - 14]].forEach(function (q) { s += '<circle cx="' + q[0] + '" cy="' + q[1] + '" r="4" fill="' + M[2] + '"/><path d="M' + (q[0] - 2.2) + ',' + q[1] + ' h4.400" stroke="' + M[0] + '" stroke-width="1.300"/>'; });
    var x0 = 32 + tw, n = Math.max(0, Math.min(6, Math.floor((w - 162 - tw) / 46))), bw = 40;
    if (name) s += '<text x="30" y="32" style="font-size:22px;font-weight:650;fill:' + (dead ? '#8E3A26' : '#1F2A44') + '">' + name + '</text>';
    for (i = 0; i < n; i++) { var x = x0 + i * 46; s += '<rect x="' + x + '" y="13" width="' + bw + '" height="22" rx="4" fill="' + (dead ? '#8D8483' : '#46536C') + '"/><path d="M' + (x + 6) + ',20 h20 M' + (x + 6) + ',24 h20 M' + (x + 6) + ',28 h20" stroke="#fff" stroke-opacity=".28" stroke-width="1.800" stroke-linecap="round"/><circle cx="' + (x + 33) + '" cy="24" r="2.400" fill="' + (dead ? '#6E6665' : '#7FD3A2') + '"/>'; }
    for (i = 0; i < 12; i++) s += '<circle cx="' + (w - 118 + (i % 6) * 9) + '" cy="' + (19 + Math.floor(i / 6) * 10) + '" r="2.500" fill="' + M[2] + '"/>';
    s += '<circle cx="' + (w - 42) + '" cy="24" r="10" fill="' + L + '" fill-opacity=".18"/><circle cx="' + (w - 42) + '" cy="24" r="5.500" fill="' + L + '"/>';
    return s + '<rect x="16" y="46" width="' + (w - 32) + '" height="' + (h - 62) + '" rx="11" fill="' + (dead ? '#F7EFED' : '#FAFCFF') + '" stroke="' + M[2] + '" stroke-opacity=".6" stroke-width="1.400"/><path d="M22,48.500 H' + (w - 22) + '" stroke="#0B1B3A" stroke-opacity=".10" stroke-width="3.500"/></g>';
  };
})();
