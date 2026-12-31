/* iso-objects 274b64ecc445: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The apple farm of Peter, and the people who repair old farm machines, in the style of pro.js. PRO.K:
   ApplePress {wheel, juice, jug, kind}   an old press: a round basket with apples, a screw, a large iron wheel. kind: 'wine' = a press for grapes with a long bar and no wheel; juice: 0 to 1 = juice runs, the jug is so full; jug: 1 = an empty jug; wheel: the id of the wheel, so that it can turn (rotate it round 0,0). The question of a search
   BarnRoom {bare}                a barn from inside: walls of boards, tools, a green window, a hay bale (bare: 1 = no bale). The place of the press, and of a table with crates
   FarmBarn {open}                a red barn from outside, with white doors; open: 1 = the doors are open
   FarmTree {bare}                an apple tree, 100 high, with red apples (bare: 1 = no apples)
   FarmYard {}                    the whole farm, small: a meadow with the barn, four trees and a crate. Draw it at .5 to .8
   FarmCrate {n, c, label}        an open wooden crate with n apples (0 to 12); c: 'red' | 'green' | 'mix'; label: a word on its front
   FarmTractor {c}                an old tractor, its front to the right; c: 'sage' | 'brick' | 'blue' | 'grey'
   FarmStall {crates, c}          a market stall: a table with a striped awning and up to three crates of apples; c: the colour of the stripes. A person stands beside it or in front of it: the awning hides a person behind the table
   DealerYard {}                  the yard of a dealer: gravel, a fence, an old tractor, a plough, a wheel, milk cans. The place of a person who knows many people
   PhoneBook {}                   a thick book with telephone numbers that lies flat
   PRO.apple(x, y, r, c)          one apple, its middle at (x, y); c: 'red' | 'green' | 'pale'
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, cyl = P.cyl, onU = P.onU, onV = P.onV, r = P.r, n = P.n, shadow = P.shadow, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R || 2 }); };
  var WOOD = { t: '#DDC3A0', l: '#C7A67F', r: '#A98862' }, DARK = { t: '#B99A78', l: '#9C7C5C', r: '#7F6247' }, IRON = { t: '#7484A3', l: '#566685', r: '#414F6D' }, STEEL = { t: '#DDE4EE', l: '#BAC5D6', r: '#98A4B9' }, GRASS = { t: '#DCE6DA', l: '#B9C9B4', r: '#93AB90' }, GRAVEL = { t: '#EAE6DE', l: '#CFC8BC', r: '#B3AA9B' };
  var AP = { red: ['#E09A8C', '#C2655A', '#97463E'], green: ['#C9D6A4', '#9DB06A', '#788A4B'], pale: ['#E5D3BE', '#CDAF90', '#A5876A'], grape: ['#A992BE', '#7C6496', '#5B4672'] };

  function apple(x, y, R, c, bare) {
    var a = AP[c || 'red'], G = P.rg(x - R * .35, y - R * .4, R * 1.5, [[0, a[0]], [.55, a[1]], [1, a[2]]]);
    return '<defs>' + G.d + '</defs><path d="M' + n(x) + ',' + n(y - R * .72) + ' C' + n(x + R * .5) + ',' + n(y - R * 1.12) + ' ' + n(x + R * 1.12) + ',' + n(y - R * .7) + ' ' + n(x + R) + ',' + n(y + R * .1) + ' C' + n(x + R * .9) + ',' + n(y + R * .9) + ' ' + n(x + R * .35) + ',' + n(y + R * 1.06) + ' ' + n(x) + ',' + n(y + R * .9) + ' C' + n(x - R * .35) + ',' + n(y + R * 1.06) + ' ' + n(x - R * .9) + ',' + n(y + R * .9) + ' ' + n(x - R) + ',' + n(y + R * .1) + ' C' + n(x - R * 1.12) + ',' + n(y - R * .7) + ' ' + n(x - R * .5) + ',' + n(y - R * 1.12) + ' ' + n(x) + ',' + n(y - R * .72) + ' Z" fill="url(#' + G.id + ')" stroke="' + P.mix(a[2], '#2B3A5C', .3) + '" stroke-width="' + n(Math.max(.4, R * .09)) + '"/>'
      + (bare ? '' : line('M' + n(x) + ',' + n(y - R * .66) + ' q' + n(R * .06) + ',' + n(-R * .4) + ' ' + n(R * .3) + ',' + n(-R * .6), '#6F5640', Math.max(.6, R * .17)));
  }
  P.apple = apple;
  // boards on a wall or a face: lines from y0 to y1, every w units
  function boards(a, b, y0, y1, w, c, k) { var d = '', i; for (i = a + w; i < b - w * .4; i += w) d += 'M' + n(i) + ',' + y0 + ' V' + y1 + ' '; return line(d, c, k || .8, .55); }
  // a wheel with a thick tyre on the side of a vehicle. (u, z) its middle, from v1 (far) to v0 (near)
  function tyre(x, y, u, v0, v1, z, R, hub) { var s = '', v, p; for (v = v1; v > v0; v -= 1.5) { p = Q(x, y, u, v, z); s += '<g transform="matrix(1 .5 0 1 ' + n(p[0]) + ' ' + n(p[1]) + ')"><circle r="' + R + '" fill="' + (v > v1 - 1 ? '#1F2A44' : '#35415C') + '"/></g>'; } p = Q(x, y, u, v0, z); return s + P.wheel(p[0], p[1], R, { hub: hub }); }

  K.ApplePress = function (x, y, o) {
    o = o || {}; var wine = o.kind === 'wine', C = wine ? DARK : WOOD, s = shadow(x, y, -32, 34, -22, 22), i, a, p, X, c0, t = '', zt = 50, Rb = 15.5, fr = wine ? 'grape' : 'red';
    // the bed on four legs
    [[-25, 15], [21, 15], [-25, -19], [21, -19]].forEach(function (q) { s += box(x, y, q[0], q[0] + 5, q[1], q[1] + 5, 0, 17, C, { R: 1.4, f: .6 }); });
    s += box(x, y, -29, 29, -21, 21, 16, 22, C, { R: 4 });
    s += P.shade(x, y, -27, -17, -5, 5, 22) + box(x, y, -26, -19, -4, 4, 22, 76, C, { R: 1.6, f: .8 });
    // the tray with its spout, then the basket of slats with two iron rings
    s += cyl(x, y, 0, 0, 18.5, 22, 26, STEEL) + box(x, y, -3, 3, -26, -16, 21.6, 25, STEEL, { R: 1.4, f: .8 });
    s += cyl(x, y, 0, 0, Rb, 26, zt, C, { in: '#6B5A48' }); c0 = Q(x, y, 0, 0, 0); X = Rb * 1.414;
    for (i = 1; i < 12; i++) { a = Math.PI * i / 12; p = [c0[0] - Math.cos(a) * X, c0[1] + Math.sin(a) * X / 2]; t += 'M' + n(p[0]) + ',' + n(p[1] - 27) + ' V' + n(p[1] - zt + 1.4) + ' '; }
    s += line(t, P.mix(C.r, '#2B3A5C', .35), 1, .8);
    [31, 44].forEach(function (z) { var d = 'M' + n(c0[0] - X) + ',' + n(c0[1] - z) + ' A' + n(X) + ',' + n(X / 2) + ' 0 0 0 ' + n(c0[0] + X) + ',' + n(c0[1] - z); s += line(d, IRON.r, 3) + line(d, IRON.t, 1); });
    [[-10, -2], [-2, 4.4], [6, 5], [12, 0], [-13, 2], [-5, -5], [4, -4.6], [0, 0], [9, -2.6]].sort(function (b, d) { return b[1] - d[1]; }).forEach(function (q, j) { s += wine ? apple(c0[0] + q[0], c0[1] - zt - 1 + q[1], 3.2, fr, 1) + apple(c0[0] + q[0] + 4, c0[1] - zt + q[1], 3, fr, 1) : apple(c0[0] + q[0], c0[1] - zt - 1.6 + q[1], 4.6, j % 3 === 1 ? 'green' : 'red'); });
    // the plate, the screw, the frame
    s += cyl(x, y, 0, 0, 7.6, zt + 4, zt + 8, C) + cyl(x, y, 0, 0, 2.3, zt + 8, 76, STEEL); t = ''; for (i = 0; i < 5; i++) t += 'M' + n(c0[0] - 3) + ',' + n(c0[1] - zt - 10 - i * 3.6) + ' l6,1.6 '; s += line(t, '#6E7C98', .9);
    s += box(x, y, 19, 26, -4, 4, 22, 76, C, { R: 1.6, f: .8 }) + box(x, y, -31, 31, -6, 6, 75, 83, C, { R: 2.6 });
    s += cyl(x, y, 0, 0, 4.4, 83, 86, IRON) + cyl(x, y, 0, 0, 2.3, 86, 94, STEEL);
    if (wine) { var b0 = Q(x, y, -27, -10, 92), b1 = Q(x, y, 27, 10, 92), B = 'M' + pt(b0) + ' L' + pt(b1); s += line(B, P.mix(IRON.r, '#1F2A44', .3), 5.2) + line(B, IRON.t, 3) + cyl(x, y, 0, 0, 3.4, 90, 96, IRON); }
    else {
      // the wheel: an iron ring with six spokes and a handle, on an axle in the right post
      var W = Q(x, y, 34, 0, 58), sp = '', R = 23, ring = function (dx, c, w) { return '<circle cx="' + dx + '" cy="' + n(-dx / 2) + '" r="' + R + '" fill="none" stroke="' + c + '" stroke-width="' + w + '"/>'; }; for (i = 0; i < 6; i++) { a = i * Math.PI / 3 + .3; sp += 'M0,0 L' + n(Math.cos(a) * R) + ',' + n(Math.sin(a) * R) + ' '; }
      s += line('M' + pt(Q(x, y, 24, 0, 58)) + ' L' + pt(W), IRON.r, 6) + '<g transform="matrix(1 -.5 0 1 ' + pt(W).replace(',', ' ') + ')"><g transform="translate(-2.6 -2.4)">' + '<circle r="' + R + '" fill="none" stroke="#33405C" stroke-width="6"/></g><g' + (o.wheel ? ' id="' + o.wheel + '"' : '') + '>' + '<circle r="' + R + '" fill="none" stroke="#33405C" stroke-width="6.2"/><circle r="' + R + '" fill="none" stroke="' + IRON.l + '" stroke-width="4.6"/><circle r="' + (R + 1) + '" fill="none" stroke="' + IRON.t + '" stroke-width="1.4"/>' + line(sp, '#33405C', 3.8) + line(sp, IRON.l, 2.4) + '<circle r="4.6" fill="' + IRON.l + '" stroke="#33405C" stroke-width="1"/><circle r="1.8" fill="' + IRON.t + '"/><circle cx="' + n(Math.cos(.3) * R) + '" cy="' + n(Math.sin(.3) * R) + '" r="4.2" fill="' + WOOD.l + '" stroke="' + DARK.r + '" stroke-width="1"/></g></g>';
    }
    if (o.jug || o.juice) {
      var j = Q(x, y, 0, -31, 0), h = 5 + 10 * (o.juice || 0); s += P.shade(x, y, -7, 8, -38, -24, 0, .2) + line('M' + n(j[0] + 9) + ',' + n(j[1] - 15) + ' q9,1 7,8 q-2,5 -8,4', '#8F9CB4', 2.2) + cyl(x, y, 0, -31, 6.6, 0, 17, { t: '#F4F8FC', l: '#E1EAF4', r: '#C3D0E1' }, { r0: 7.4, in: '#D3DEEB' });
      if (o.juice) s += '<path d="M' + n(j[0] - 9.7) + ',' + n(j[1] - h) + ' L' + n(j[0] - 9.9) + ',' + n(j[1] - 1) + ' A9.9,4.9 0 0 0 ' + n(j[0] + 9.9) + ',' + n(j[1] - 1) + ' L' + n(j[0] + 9.7) + ',' + n(j[1] - h) + ' A9.7,4.8 0 0 1 ' + n(j[0] - 9.7) + ',' + n(j[1] - h) + ' Z" fill="#C98A55" fill-opacity=".85"/>' + line('M' + pt(Q(x, y, 0, -26, 23)) + ' q-3,1 -3.6,6 V' + n(j[1] - 15), '#C98A55', 2.6);
    }
    return s;
  };

  K.FarmCrate = function (x, y, o) {
    o = o || {}; var c = o.c || 'red', k = o.n === undefined ? 12 : o.n, U = 23, V = 15, H = 19, s = shadow(x, y, -U, U, -V, V) + box(x, y, -U, U, -V, V, 0, H, WOOD, { R: 2.6, f: 1 }) + P.well(x, y, -U + 2.6, U - 2.6, -V + 2.6, V - 2.6, H, 8, 1.6, '#97795A', '#A98B68'), i, q, f = '', L = [];
    for (i = 0; i < k; i++) { q = Q(x, y, -15.4 + (i % 4) * 10.2, 7.6 - Math.floor(i / 4) * 7.6, H - 1.6); L.push([q[0], q[1], c === 'mix' ? (i * 5 % 3 ? 'red' : 'green') : c]); }
    L.sort(function (a, b) { return a[1] - b[1]; }).forEach(function (a) { s += apple(a[0], a[1], 6, a[2]); });
    f = line('M' + (-U + 2) + ',6.6 H' + (U - 2) + ' M' + (-U + 2) + ',12.8 H' + (U - 2), WOOD.r, 1.3) + (o.label ? pr(-17, 3, 34, 13, '#fff', 2) + '<text x="0" y="13" text-anchor="middle" style="font:700 10px Nunito,sans-serif;fill:#2C4273">' + o.label + '</text>' : pr(-6, 8, 12, 3.4, '#7F6247', 1.6));
    // the front edge again, before the apples
    return s + g(onU(x, y, -V, H), r(-U + 1.6, -.2, 2 * U - 3.2, 5.4, WOOD.l, { rx: 1 }) + f) + g(onV(x, y, U, H), r(-V + 1.6, -.2, 2 * V - 3.2, 5.4, WOOD.r, { rx: 1 }) + line('M' + (-V + 2) + ',6.6 H' + (V - 2) + ' M' + (-V + 2) + ',12.8 H' + (V - 2), DARK.r, 1.2));
  };

  K.FarmTree = function (x, y, o) {
    o = o || {}; var C = ['#B4CCAE', '#8BA987', '#6E8E6B'], s = shadow(x, y, -13, 13, -13, 13), G = P.lin(x - 6, x + 7, [[0, '#C09A78'], [.5, '#A37E5E'], [1, '#7F6247']]);
    s += '<defs>' + G.d + '</defs><path d="M' + n(x - 6) + ',' + y + ' Q' + n(x - 3) + ',' + n(y - 16) + ' ' + n(x - 5) + ',' + n(y - 32) + ' L' + n(x - 16) + ',' + n(y - 48) + ' H' + n(x + 17) + ' L' + n(x + 5) + ',' + n(y - 32) + ' Q' + n(x + 3) + ',' + n(y - 16) + ' ' + n(x + 8) + ',' + n(y) + ' Q' + n(x + 1) + ',' + n(y + 5) + ' ' + n(x - 6) + ',' + y + ' Z" fill="url(#' + G.id + ')" stroke="#6B5140" stroke-width="' + P.lw(.8) + '" stroke-linejoin="round"/>';
    var puffs = [[-21, -50, 15], [20, -50, 15], [0, -46, 14], [-17, -69, 16], [18, -70, 16], [0, -80, 16], [0, -62, 17]];
    s += puffs.map(function (b) { return '<circle cx="' + n(x + b[0]) + '" cy="' + n(y + b[1]) + '" r="' + n(b[2] + .9) + '" fill="#567556"/>'; }).join('') + puffs.map(function (b) { var q = P.rg(x + b[0] - b[2] * .35, y + b[1] - b[2] * .5, b[2] * 1.7, [[0, C[0]], [.5, C[1]], [1, C[2]]]); return '<defs>' + q.d + '</defs><circle cx="' + n(x + b[0]) + '" cy="' + n(y + b[1]) + '" r="' + b[2] + '" fill="url(#' + q.id + ')"/>'; }).join('');
    if (!o.bare) [[-24, -54], [-7, -76], [13, -50], [25, -66], [-13, -44], [5, -60], [-19, -72], [12, -82]].forEach(function (q) { s += apple(x + q[0], y + q[1], 4.2, 'red'); });
    return s;
  };

  K.FarmBarn = function (x, y, o) {
    o = o || {}; var U = 78, V = 50, H = 88, C = { t: '#D9A295', l: '#BF7B6C', r: '#9E5F52' }, F = '#FBFAF7', s = shadow(x, y, -U - 2, U + 4, -V - 2, V + 2) + box(x, y, -U, U, -V, V, 0, H, C, { R: 3, f: 0 }), f, w, leaf = function (a, c) { return pr(a, 20, 26, 68, c || '#C98C7E', 1.4) + line('M' + (a + 2) + ',22 L' + (a + 24) + ',52 M' + (a + 24) + ',22 L' + (a + 2) + ',52 M' + (a + 2) + ',54 H' + (a + 24) + ' M' + (a + 2) + ',56 L' + (a + 24) + ',86 M' + (a + 24) + ',56 L' + (a + 2) + ',86', F, 1.8) + '<rect x="' + (a + 1) + '" y="21" width="24" height="66" rx="1.6" fill="none" stroke="' + F + '" stroke-width="2.2"/>'; };
    f = boards(-U + 3, U - 3, 4, H - 1, 9, C.r) + P.door(-30, 16, 60, H, F, { k: 3 }) + (o.open ? P.door(-26, 20, 52, H, '#6B5A48', { k: 2 }) + leaf(-56) + leaf(30) : leaf(-26.4) + leaf(.4));
    if (!o.open) f += P.glass(-62, 32, 20, 22, '#C9DAEC') + P.glass(42, 32, 20, 22, '#C9DAEC');
    s += g(onU(x, y, -V, H), f); w = boards(-V + 3, V - 3, 4, H - 1, 9, '#7E473C');
    s += g(onV(x, y, U, H), w + P.glass(-12, 36, 24, 22, '#C9DAEC'));
    return s + P.roof(x, y, U, V, H, 42, { t: '#B9C4D6', m: '#8C9AB4', d: '#74829E' }, C.r, { e: 8, th: 4.6, rows: 7, gable: g(onV(x, y, U, H), P.door(-9, -20, 18, 0, F, { k: 2 }) + P.door(-6.6, -17.6, 13.2, -2, '#6B5A48', { k: 1.4 })) });
  };

  K.FarmYard = function (x, y) {
    var U = 170, V = 112, s = shadow(x, y + P.base(U, V), -U, U, -V, V) + box(x, y, -U, U, -V, V, -P.base(U, V), 0, GRASS, { R: 16, f: 3 }), d = function (nm, u, v, o) { var q = Q(x, y, u, v); s += K[nm](q[0], q[1], o); };
    // the way from the edge to the door
    s += '<path d="' + P.ringD(x, y, -76, -28, -V + 1, 4, 5, .2) + '" fill="#E6DDCD"/>';
    d('FarmTree', 88, 82); d('FarmTree', 142, 62); d('FarmBarn', -52, 48); d('FarmTree', 78, 18); d('FarmTree', 134, -8); d('FarmCrate', 12, -52, { c: 'mix' }); d('FarmTree', 100, -66);
    return s;
  };

  K.BarnRoom = function (x, y, o) {
    o = o || {}; var U = 112, V = 72, H = 112, c = { t: '#E8D8C2', m: '#C3A27C', d: '#9C7C5C', g: '#E3C9C0' }, b, w, s, i;
    b = boards(-U + 4, U - 2, 2, H - 6, 14, '#A98862', .9) + r(-U + 2, 24, 2 * U - 4, 5, '#C9AE8B', { s: 1 });
    // tools on the beam: a rake, a fork, a spade, a rope
    b += P.hang(-94, 30, 4, 62) + line('M-92,30 V88', '#8A6F55', 3) + line('M-101,89 H-83', '#5A6884', 3) + line('M-100,90 v6 M-95.4,90 v6 M-90.6,90 v6 M-86,90 v6', '#5A6884', 1.6) + line('M-68,30 V76', '#8A6F55', 3) + line('M-75,94 V82 q0,-5 7,-5 q7,0 7,5 V94 M-68,77 V94', '#5A6884', 2) + line('M-46,30 V72', '#8A6F55', 3) + '<path d="M-53,71 h14 v14 q0,6 -7,10 q-7,-4 -7,-10 Z" fill="#8F9CB4" stroke="#5A6884" stroke-width="1"/>';
    b += '<circle cx="86" cy="42" r="11" fill="none" stroke="#A38566" stroke-width="5"/><circle cx="86" cy="42" r="11" fill="none" stroke="#D8C2A2" stroke-width="2"/>';
    w = boards(-V + 2, V - 4, 2, H - 6, 14, '#A98862', .9) + P.view(-34, 28, 44, 38, 2, { green: 1, blind: 0 });
    s = P.room(x, y, U, V, H, c, b, w, null, { ground: 'wood' });
    if (!o.bare) for (i = 0; i < 2; i++) { var z = i * 24, a = i ? 6 : 0; s += (i ? '' : P.shade(x, y, 66, 108, 40, 70, 0)) + box(x, y, 66 + a, 108 - a, 40 + a / 2, 68, z, z + 24, { t: '#E4D6B8', l: '#CFBC96', r: '#B09C76' }, { R: 5, f: 3 }) + g(onU(x, y, 40 + a / 2, z + 24), line('M' + (78 + a / 2) + ',3 V22 M' + (96 - a / 2) + ',3 V22', '#8E7B58', 1.3) + line('M' + (71 + a) + ',9 h5 M84,14 h7 M' + (99 - a) + ',8 h4', '#A8946C', 1)); }
    return s;
  };

  K.FarmTractor = function (x, y, o) {
    o = o || {}; var C = { sage: { t: '#B9CDB4', l: '#86A282', r: '#67846A' }, brick: { t: '#DDA698', l: '#BB7565', r: '#96574B' }, blue: { t: '#BFCFE6', l: '#849CC2', r: '#647EA8' }, grey: { t: '#C6C9CF', l: '#A19F9C', r: '#827E7A' } }[o.c || 'sage'], HUB = '#EFE7DA', s = shadow(x, y, -44, 48, -24, 22), i, f, p;
    s += tyre(x, y, -24, 13, 22, 25, 25, HUB) + tyre(x, y, 34, 10, 16, 14, 14, HUB);
    s += box(x, y, -40, -4, 12, 23, 51, 54, C, { R: 4 });
    s += box(x, y, -36, 40, -7, 7, 14, 24, IRON, { R: 2 }) + box(x, y, -36, 0, -11, 11, 22, 28, IRON, { R: 2.4 });
    // the seat, then the bonnet with its grille and lamps
    s += cyl(x, y, -22, 0, 2, 28, 36, IRON) + box(x, y, -31, -14, -8, 8, 35, 39, { t: '#6E7C98', l: '#566685', r: '#414F6D' }, { R: 4 }) + box(x, y, -33, -29, -8, 8, 38, 52, { t: '#6E7C98', l: '#566685', r: '#414F6D' }, { R: 1.8 });
    s += box(x, y, 0, 46, -9.5, 9.5, 22, 48, C, { R: 4.4, f: 4 });
    f = r(8, 9, 24, 2, C.r) + r(8, 13.4, 24, 2, C.r) + r(8, 17.8, 24, 2, C.r); s += g(onU(x, y, -9.5, 48), f);
    s += g(onV(x, y, 46, 48), pr(-5.4, 6, 10.8, 17, '#46536E', 1.6) + line('M-2.4,8.4 V20.6 M0,8.4 V20.6 M2.4,8.4 V20.6', '#98A4B9', .9));
    [-10.6, 10.6].forEach(function (v) { p = Q(x, y, 47, v, 40); s += '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="3.4" fill="#F4F6FA" stroke="#566685" stroke-width="1"/>'; });
    // the pipe, the steering wheel
    s += cyl(x, y, 30, 0, 1.7, 48, 72, IRON); p = Q(x, y, -6, 0, 60); s += line('M' + pt(Q(x, y, 1, 0, 46)) + ' L' + pt(p), '#46536E', 2.2) + '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="9" ry="5.6" transform="rotate(-14 ' + pt(p).replace(',', ' ') + ')" fill="none" stroke="#33405C" stroke-width="2.2"/>';
    s += tyre(x, y, -24, -23, -13, 25, 25, HUB) + tyre(x, y, 36, -17, -11, 14, 14, HUB);
    return s + box(x, y, -44, -4, -24, -12, 51, 54.4, C, { R: 4 });
  };

  K.PhoneBook = function (x, y) {
    var s = shadow(x, y, -22, 22, -16, 16) + box(x, y, -22, 22, -16, 16, 0, 2, T.teal && { t: '#5E9698', l: '#5E9698', r: '#47787B' }, { R: 2, f: .4 }) + box(x, y, -20.6, 20.6, -14.8, 15, 2, 13, { t: '#F6F8FB', l: '#EDEFF3', r: '#D6DCE6' }, { R: 1.4, f: 0 });
    s += g(onU(x, y, -14.8, 13), line('M-19,2.6 H19 M-19,5 H19 M-19,7.4 H19 M-19,9.4 H19', '#B4BDCC', .6)) + g(onV(x, y, 20.6, 13), line('M-13,2.6 H13.6 M-13,5 H13.6 M-13,7.4 H13.6 M-13,9.4 H13.6', '#A9B3C4', .6));
    s += box(x, y, -22, 22, -16, 16, 13, 15.6, { t: '#7FB0AC', l: '#5E9698', r: '#47787B' }, { R: 2, f: .8 }) + P.plate(x, y, -14, 14, -9, 9, 15.8, '#F6F8FB', { R: 2, e: .8 });
    // a telephone receiver on the cover
    var h = Q(x, y, 0, 0, 16); return s + g('matrix(.8 .4 -.8 .4 ' + n(h[0]) + ' ' + n(h[1]) + ')', '<path d="M-9,3 q0,-7 9,-7 q9,0 9,7 h-5 q0,-2.6 -4,-2.6 q-4,0 -4,2.6 Z" fill="#2C4273"/>');
  };

  // an old plough: a beam, two handles, a share
  function plough(x, y) { return shadow(x, y, -22, 22, -6, 6) + line('M' + pt(Q(x, y, -24, 0, 26)) + ' L' + pt(Q(x, y, -6, 0, 10)) + ' M' + pt(Q(x, y, -24, 9, 26)) + ' L' + pt(Q(x, y, -6, 2, 10)), '#7F6247', 5) + line('M' + pt(Q(x, y, -24, 0, 26)) + ' L' + pt(Q(x, y, -6, 0, 10)) + ' M' + pt(Q(x, y, -24, 9, 26)) + ' L' + pt(Q(x, y, -6, 2, 10)), '#B08C69', 3.2) + box(x, y, -10, 26, -2, 2, 10, 14, DARK, { R: 1.2, f: .6 }) + P.wheel(Q(x, y, 24, -3, 7)[0], Q(x, y, 24, -3, 7)[1], 7, { hub: '#A19F9C' }) + '<path d="M' + pt(Q(x, y, -10, -2, 11)) + ' L' + pt(Q(x, y, 6, -2, 11)) + ' L' + pt(Q(x, y, 12, -5, 0)) + ' Q' + pt(Q(x, y, 0, -6, 0)) + ' ' + pt(Q(x, y, -10, -2, 11)) + ' Z" fill="#98A4B9" stroke="#566685" stroke-width="1" stroke-linejoin="round"/>'; }
  function can(x, y, u, v) { return P.shade(x, y, u - 6, u + 7, v - 6, v + 6, 0) + cyl(x, y, u, v, 5.6, 0, 18, STEEL) + cyl(x, y, u, v, 3.6, 18, 23, STEEL) + cyl(x, y, u, v, 4.4, 23, 25.4, STEEL); }

  K.DealerYard = function (x, y) {
    var U = 112, V = 70, s = shadow(x, y + P.base(U, V), -U, U, -V, V) + box(x, y, -U, U, -V, V, -P.base(U, V), 0, GRAVEL, { R: 12, f: 2.6 }), i, a, d = function (nm, u, v, o) { var q = Q(x, y, u, v); s += K[nm](q[0], q[1], o); }, F = { t: '#E3D3BC', l: '#CDB596', r: '#AE9474' };
    // the fence at the back and at the left
    s += box(x, y, -U + 8, U - 6, V - 8, V - 6, 11, 15, F, { R: .8, f: .4 }) + box(x, y, -U + 8, U - 6, V - 8, V - 6, 23, 27, F, { R: .8, f: .4 }); for (i = 0; i < 7; i++) { a = -U + 8 + i * 33; s += box(x, y, a, a + 4, V - 11, V - 7, 0, 33, F, { R: 1.2, f: .8 }); }
    for (i = 2; i >= 0; i--) { a = -V + 10 + i * 40; s += box(x, y, -U + 6, -U + 8, a, a + 42, 11, 15, F, { R: .8, f: .4 }) + box(x, y, -U + 6, -U + 8, a, a + 42, 23, 27, F, { R: .8, f: .4 }) + box(x, y, -U + 5, -U + 9, a, a + 4, 0, 33, F, { R: 1.2, f: .8 }); }
    // things that he bought: a wheel at the fence, cans, a tractor, a plough
    a = Q(x, y, -66, V - 14, 21); s += P.wheel(a[0], a[1], 20, { hub: '#EFE7DA' }) + can(x, y, -30, 48) + can(x, y, -14, 50) + can(x, y, -22, 36);
    d('FarmTractor', 52, 22, { c: 'grey' }); a = Q(x, y, -58, -8); return s + plough(a[0], a[1]);
  };

  K.FarmStall = function (x, y, o) {
    o = o || {}; var U = 50, V = 15, H = 30, k = o.crates === undefined ? 3 : o.crates, s = shadow(x, y, -U, U, -V, V + 12), i, q, post = function (u, v) { return box(x, y, u - 1.6, u + 1.6, v - 1.6, v + 1.6, 0, 92, F, { R: 1, f: .5 }); }, F = { t: '#E3D3BC', l: '#CDB596', r: '#AE9474' };
    s += post(-U + 1, V + 10) + post(U - 1, V + 10) + box(x, y, -U, U, -V, V, 3, H, OAK, { R: 3 });
    s += g(onU(x, y, -V, H), line('M-16.6,5 V25 M16.6,5 V25', OAK.r, 1) + r(-U + 1.4, 3, 2 * U - 2.8, 2, OAK.r)) + box(x, y, -U - 3, U + 3, -V - 3, V + 3, H, H + 3.4, { t: '#F2EADD', l: '#D6C5AF', r: '#C0AD95' }, { R: 3 });
    for (i = 0; i < k; i++) { q = Q(x, y, -32 + i * 32, 0, H + 3.4); s += '<g transform="translate(' + pt(q).replace(',', ' ') + ') scale(.62)">' + K.FarmCrate(0, 0, { c: ['red', 'green', 'mix'][i] }) + '</g>'; }
    s += post(-U + 1, -V - 1) + post(U - 1, -V - 1);
    return s + P.awning(x, y, -U - 5, U + 5, -V - 9, V + 14, 86, 104, [o.c || '#93AB90', '#FBFAF7'], 9);
  };
})();
