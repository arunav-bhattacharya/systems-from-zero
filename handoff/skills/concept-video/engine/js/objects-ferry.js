/* iso-objects 10bad03ba647: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A day trip of a youth group: the club room, the train stop, the harbour with a ferry, in the style of pro.js. PRO.K:
   ClubRoom {bags}                the room of a youth club: a board with photos, a row of hooks with backpacks, a door, a window; bags: 0 = the hooks are empty
   ClubHouse {}                   the club house from outside: one floor, a wide door, a sign with the word Club
   WallClock {h, m, s}            a round clock with two hands, seen from the front; h, m: the time that it shows, for a time that somebody says or finds
   Backpack {c}                   a backpack that stands on the floor; c: brick, teal, plum, blue or olive
   TrainStop {train}              a small railway stop: a track, a platform with a sign and a bench; train: 0 = the track is empty (the train is away)
   Harbour {ferry}                a stone quay with a sign, bollards and water; ferry: 0 = no ferry (the group misses it)
   Ferry {}                       a small passenger ferry, its bow to the right; in a harbour it lies at PRO.FERRY.at
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, shadow = P.shadow, line = P.stroke;
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var STONE = { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' }, WHITE = { t: '#FFFFFF', l: '#EEF1F6', r: '#CDD5E2' }, NAVYC = { t: '#5A6884', l: '#3F5380', r: '#2C4273' }, STEEL = { t: '#DDE4EE', l: '#BAC5D6', r: '#98A4B9' };
  var BAG = { brick: '#C07F6E', teal: '#5E9698', plum: '#A394B8', blue: '#8DA3C4', olive: '#8E9F66' };
  var word = function (x, y, t, z, c) { return '<text class="sign" x="' + x + '" y="' + y + '" text-anchor="middle" style="letter-spacing:0;font:700 ' + z + 'px Nunito,sans-serif;fill:' + (c || '#fff') + '">' + t + '</text>'; };

  // a backpack that hangs on a wall, (x, y): its hook
  function hung(x, y, c) { var d = P.mix(c, '#2B3A5C', .28); return line('M' + (x - 4) + ',' + (y + 8) + ' Q' + x + ',' + (y - 7) + ' ' + (x + 4) + ',' + (y + 8), d, 2) + P.hang(x - 10, y + 6, 20, 26, 6) + '<path d="M' + (x - 10) + ',' + (y + 28) + ' V' + (y + 15) + ' a10,9 0 0 1 20,0 V' + (y + 28) + ' a4,4 0 0 1 -4,4 H' + (x - 6) + ' a4,4 0 0 1 -4,-4 Z" fill="' + c + '" stroke="' + d + '" stroke-width=".9"/>' + pr(x - 6.6, y + 19, 13.2, 9.6, P.mix(c, '#FFFFFF', .2), 2.4) + line('M' + (x - 5) + ',' + (y + 13) + ' h10', d, 1); }

  K.ClubRoom = function (x, y, o) {
    o = o || {}; var U = 104, V = 62, H = 100, b, w, i, c = ['brick', 'teal', 'plum', 'olive'];
    b = P.door(-92, 24, 40, H, '#F7F5F1', { k: 3 }) + P.door(-89, 27, 34, H, '#8DA3C4', { k: 2.4 }) + pr(-83, 34, 22, 20, '#D6E2F0', 2) + '<circle cx="-60" cy="66" r="1.8" fill="#F4F1EA" stroke="#46536E" stroke-width=".5"/>';
    b += pr(-34, 33, 126, 7, '#D9C3A2', 2); for (i = 0; i < 4; i++) b += '<circle cx="' + (-18 + i * 31) + '" cy="38" r="2" fill="#6B7690"/>' + (o.bags === 0 ? '' : hung(-18 + i * 31, 38, BAG[c[i]]));
    w = P.view(-48, 20, 40, 38, 2, { green: 1 }) + P.hang(4, 20, 46, 36, 2) + pr(4, 20, 46, 36, '#D9C3A2', 2) + [[9, 25, '#A9CFE2'], [28, 24, '#C6DAD8'], [10, 40, '#E3C9C0'], [30, 40, '#CFD3E8']].map(function (q) { return pr(q[0], q[1], 14, 11, '#fff', 1) + r(q[0] + 1.6, q[1] + 1.6, 10.8, 7.8, q[2]); }).join('');
    return P.room(x, y, U, V, H, T.sage, b, w, [-56, 66, -42, 22]);
  };

  K.ClubHouse = function (x, y) {
    var U = 46, V = 28, H = 42, WALL = { t: '#F3E9DA', l: '#F1E5D3', r: '#D6C5AA' }, f, e, s = shadow(x, y, -U - 6, U + 6, -V - 8, V + 6);
    s += box(x, y, -U - 6, U + 6, -V - 10, V + 6, 0, 3, STONE, { R: 9, f: 1 }) + box(x, y, -U, U, -V, V, 3, H, WALL, { R: 3, f: 0 }) + P.foot(x, y, -U, U, -V, V, 3, 3);
    f = P.glass(-U + 6, 13, 18, 15, '#A9C1DE') + P.glass(U - 24, 13, 18, 15, '#A9C1DE') + P.door(-14, 13, 28, H - 3, '#F7F5F1', { k: 2.4 }) + P.door(-12, 15, 11.6, H - 3, '#748D72', { k: 1.6 }) + P.door(.4, 15, 11.6, H - 3, '#748D72', { k: 1.6 }) + pr(-9.6, 18, 7, 9, '#D6E2F0', 1) + pr(2.8, 18, 7, 9, '#D6E2F0', 1);
    e = P.glass(-18, 13, 14, 15, '#A9C1DE') + P.glass(4, 13, 14, 15, '#A9C1DE');
    s += g(onU(x, y, -V, H), f) + g(onV(x, y, U, H), e) + P.roof(x, y, U, V, H, 20, T.sage, WALL.r, { e: 5, th: 4, rows: 6 });
    // the sign: a board on two posts in front of the house, so the roof does not hide it
    return s + box(x, y, 20, 22, -V - 7, -V - 5, 3, 16, OAK, { f: 0 }) + box(x, y, 42, 44, -V - 7, -V - 5, 3, 16, OAK, { f: 0 }) + box(x, y, 16, 48, -V - 8, -V - 5, 12, 27, NAVYC, { R: 1.4, f: .6 }) + g(onU(x, y, -V - 8, 27), word(32, 11.4, 'Club', 11.5));
  };

  K.WallClock = function (x, y, o) {
    o = o || {}; var k = o.s || 1, h = o.h === undefined ? 8 : o.h, m = o.m || 0, i, s = '', G = P.lin(-60, 60, [[0, '#7E96BF'], [.5, '#4D659A'], [1, '#2C4273']]), hand = function (a, len, w, c) { a = a * Math.PI / 180; return line('M' + n(-Math.sin(a) * 8) + ',' + n(Math.cos(a) * 8) + ' L' + n(Math.sin(a) * len) + ',' + n(-Math.cos(a) * len), c, w); };
    for (i = 0; i < 12; i++) s += '<path d="M0,-44 V' + (i % 3 ? -39 : -35) + '" stroke="' + (i % 3 ? '#A7B0C2' : '#2C4273') + '" stroke-width="' + (i % 3 ? 2.4 : 3.6) + '" stroke-linecap="round" transform="rotate(' + i * 30 + ')"/>';
    s = '<defs>' + G.d + '</defs><ellipse cx="3" cy="8" rx="57" ry="56" fill="#1B2B4D" fill-opacity=".2" filter="url(#soft2)"/><circle r="58" fill="url(#' + G.id + ')" stroke="#24365E" stroke-width="1.2"/><path d="M-46,-26 A53,53 0 0 1 -8,-52" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width="2.4" stroke-linecap="round"/><circle r="49" fill="#fff" stroke="#24365E" stroke-width="1"/>' + s;
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + k + ')">' + s + hand(h * 30 + m / 2, 24, 5.4, '#1F2A44') + hand(m * 6, 36, 3.6, '#A06353') + '<circle r="4.6" fill="#1F2A44"/><circle r="1.6" fill="#fff"/></g>';
  };

  K.Backpack = function (x, y, o) {
    o = o || {}; var c = BAG[o.c || 'brick'], C = { t: P.mix(c, '#FFFFFF', .3), m: c, d: P.mix(c, '#2B3A5C', .26) }, p = Q(x, y, 0, 3, 32);
    return shadow(x, y, -11, 11, -7, 7) + line('M' + n(p[0] - 5) + ',' + n(p[1] - .5) + ' q1,-7.6 6,-5 q4,2 3.6,6.4', C.d, 2.2) + P.run(x, y, 'v', [[-11, 0, 3], [-11, 27, 9], [0, 33, 9], [11, 27, 9], [11, 0, 3]], -6, 6, C, 5) + box(x, y, -7.6, 7.6, -9.4, -6, 2.5, 14, { t: C.t, l: P.mix(c, '#FFFFFF', .16), r: C.d }, { R: 1.6, f: 1 }) + g(onU(x, y, -6, 32), line('M-6,11 H6', C.d, 1.3)) + g(onU(x, y, -9.4, 14), line('M-4.6,3.6 H4.6', C.d, 1));
  };

  // the train along u: two coaches, a round front to the right
  function train(x, y) {
    var s = '', f = '', i, V = 13, H = 47, body = { t: '#F6F8FB', m: '#E3E9F1', d: '#B9C5D6' };
    s += box(x, y, -92, 88, -V + 3, V - 3, 2, 9, { t: '#6E7C98', l: '#5A6884', r: '#46536E' }, { R: 2, f: 0 }) + P.run(x, y, 'v', [[-94, 7, 3], [-94, H, 3], [76, H, 11], [92, 27, 7], [94, 7, 3]], -V, V, body, 4);
    for (i = 0; i < 6; i++) if (i !== 1 && i !== 4) f += P.glass(-88 + i * 26, 8, 20, 14, '#A9C1DE', { bar: 0, sill: 0 });
    f = r(-93, 26, 184, 6, '#5E9698') + [-62, 16].map(function (u) { return pr(u, 7, 20, 32, '#93BDBB', 2) + line('M' + (u + 10) + ',8 V38', '#47787B', 1) + r(u + 2.4, 10, 6, 13, '#D6E6E8') + r(u + 11.6, 10, 6, 13, '#D6E6E8'); }).join('') + f + line('M-7,3 V40', '#8F9CB4', 1.4);
    return s + g(onU(x, y, -V, H), f) + '<path d="' + P.poly([Q(x, y, 80, -V + 3, 42), Q(x, y, 80, V - 3, 42), Q(x, y, 90.4, V - 3, 29), Q(x, y, 90.4, -V + 3, 29)], 2) + '" fill="#5E7BA6" stroke="#46536E" stroke-width=".8"/>' + g(onV(x, y, 94, 24), pr(-V + 3, 5, 5, 4, '#fff', 1.4) + pr(V - 8, 5, 5, 4, '#fff', 1.4));
  }
  K.TrainStop = function (x, y, o) {
    o = o || {}; var U = 116, V = 52, s = shadow(x, y + P.base(U, V), -U, U, -V, V), i, d = '';
    s += box(x, y, -U, U, -V, V, -P.base(U, V), 0, { t: '#DCE6DA', l: '#B9C9B4', r: '#93AB90' }, { R: 12, f: 2.6 }) + P.plate(x, y, -U + 3, U - 3, 8, 44, .2, '#E1DBD0', { R: 6, e: .6 });
    for (i = -104; i <= 104; i += 13) d += P.seg(x, y, [[i, 13, 1, i, 39, 1]]) + ' ';
    s += line(d, '#A98F72', 4) + line(P.seg(x, y, [[-110, 18, 3, 110, 18, 3]]), '#7E8CA6', 2.4) + line(P.seg(x, y, [[-110, 34, 3, 110, 34, 3]]), '#7E8CA6', 2.4);
    if (o.train !== 0) { i = Q(x, y, 4, 26); s += P.shade(x, y, -90, 98, 12, 40, 1, .22) + train(i[0], i[1]); }
    // the platform is nearer to us than the train
    s += box(x, y, -U + 8, U - 8, -44, 6, 0, 9, STONE, { R: 5, f: 1.4 }) + line(P.seg(x, y, [[-U + 12, 1, 9, U - 12, 1, 9]]), '#fff', 2.6);
    s += P.shade(x, y, 20, 62, -26, -14, 9, .2) + box(x, y, 24, 27, -24, -16, 9, 18, STEEL, { f: 0 }) + box(x, y, 55, 58, -24, -16, 9, 18, STEEL, { f: 0 }) + box(x, y, 19, 63, -26, -14, 18, 21, OAK, { R: 2 });
    return s + box(x, y, -83, -80, -20, -17, 9, 70, STEEL, { f: 0 }) + box(x, y, -45, -42, -20, -17, 9, 70, STEEL, { f: 0 }) + box(x, y, -90, -35, -21.6, -18, 52, 72, NAVYC, { R: 1.6, f: .7 }) + g(onU(x, y, -21.6, 72), word(-62.5, 14.6, 'Station', 14));
  };

  // the ferry: a hull with a pointed bow, a cabin with windows, the bridge, a funnel. 120 long, 40 wide
  K.Ferry = function (x, y) {
    var W = 20, i, a, s, low = [], top = [], N = 14, f = '', HULL = { t: '#E4EAF3', l: '#D3DCE9', r: '#AEBCD2' }, plan = function (k, L) { var o = [[-56 + (1 - k) * 4, -W * k]], j, q; for (j = 0; j <= N; j++) { q = j / N * Math.PI / 2; o.push([14 + (L - 14) * Math.sin(q), -W * k * Math.pow(Math.cos(q), .8)]); } return o; };
    top = plan(1, 66); low = plan(.86, 58);
    var full = top.concat(top.slice(1, -1).reverse().map(function (q) { return [q[0], -q[1]]; }), [[-56, W]]), at = function (l, z) { return P.at(x, y, l, z); }, path = function (l) { return 'M' + l.map(pt).join(' L') + ' Z'; };
    var G = P.across([[0, '#3F5380'], [.62, '#4D659A'], [1, '#2C4273']]);
    // the wash at the hull
    s = '<path d="' + path(at(low.map(function (q) { return [q[0] + 2, q[1] - 5]; }), 0).concat(at(low, 0).reverse())) + '" fill="#BCD6E4" stroke="#BCD6E4" stroke-width="3" stroke-linejoin="round"/>';
    s += '<defs>' + G.d + '</defs><path d="' + path(at(low, 0).concat(at(top, 20).reverse())) + '" fill="url(#' + G.id + ')" stroke="#24365E" stroke-width="1.6" stroke-linejoin="round"/>';
    var band = function (z, t) { return top.map(function (q, j) { var e = low[j]; return [e[0] + (q[0] - e[0]) * z / 20, e[1] + (q[1] - e[1]) * z / 20, z]; }).map(function (q) { return pt(Q(x, y, q[0], q[1], q[2])); }).join(' L'); };
    s += '<path d="M' + band(14.4) + '" fill="none" stroke="#fff" stroke-width="2.4" stroke-linejoin="round"/><path d="' + path(at(full, 20)) + '" fill="#DCC9AF" stroke="#C3CEDF" stroke-width="2.4" stroke-linejoin="round"/><path d="' + path(at(full, 20)) + '" fill="none" stroke="#6E7C98" stroke-width=".6"/>';
    // cabin, bridge, funnel
    s += P.shade(x, y, -46, 28, -15, 14, 20, .2) + box(x, y, -46, 26, -14, 14, 20, 41, HULL, { R: 4 });
    for (i = 0; i < 5; i++) f += P.glass(-41 + i * 13, 5.6, 10, 9, '#A9C1DE', { bar: 0, sill: 0 });
    s += g(onU(x, y, -14, 41), f) + g(onV(x, y, 26, 41), P.glass(-10, 5.6, 8.6, 9, '#A9C1DE', { bar: 0, sill: 0 }) + P.glass(1.4, 5.6, 8.6, 9, '#A9C1DE', { bar: 0, sill: 0 }));
    s += box(x, y, -49, 29, -16.4, 16.4, 41, 43.6, { t: '#DDE5F0', l: '#C5D0E1', r: '#A3B2CB' }, { R: 5, f: .8 });
    s += P.cyl(x, y, -24, 2, 6, 43, 62, { t: '#D89A8C', l: '#C07F6E', r: '#A06353' }, { in: '#46536E' }) + P.shade(x, y, -4, 24, -11, 11, 43.6, .18) + box(x, y, -4, 22, -10.6, 10.6, 43.6, 59, HULL, { R: 3 }) + g(onU(x, y, -10.6, 59), P.glass(-1, 3.4, 9.6, 7, '#5E7BA6', { bar: 0, sill: 0 }) + P.glass(9.6, 3.4, 9.6, 7, '#5E7BA6', { bar: 0, sill: 0 })) + g(onV(x, y, 22, 59), P.glass(-8.4, 3.4, 16.8, 7, '#5E7BA6', { bar: 0, sill: 0 })) + box(x, y, -6, 24, -12.6, 12.6, 59, 61.4, { t: '#8DA3C4', l: '#6E86AB', r: '#566D90' }, { R: 3.4, f: .6 });
    // a rail at the bow
    a = top.slice(3); s += line(a.map(function (q, j) { return j % 2 ? '' : 'M' + pt(Q(x, y, q[0] - 1.5, q[1] + 1, 20)) + ' V' + n(Q(x, y, q[0] - 1.5, q[1] + 1, 29)[1]); }).join(' '), '#8792A8', .9) + line('M' + a.map(function (q) { return pt(Q(x, y, q[0] - 1.5, q[1] + 1, 29)); }).join(' L'), '#8792A8', 1.3);
    return s;
  };

  K.Harbour = function (x, y, o) {
    o = o || {}; var U = 156, V = 72, B = P.base(U, V), A = -58, s = shadow(x, y + B, -U, U, -V, V), d, i;
    s += box(x, y, -U, U, -V, V, -B, 0, { t: '#BFD8E6', l: '#93B7CC', r: '#7BA1B9' }, { R: 12, f: 2.6 });
    d = [[-40, -48, 20], [4, -56, 26], [62, -44, 24], [104, -56, 20], [-34, 46, 22], [16, 54, 26], [74, 44, 22], [112, 26, 20], [118, -14, 18]].map(function (q) { var a = Q(x, y, q[0], q[1], 0), w = q[2]; return 'M' + pt(a) + ' q' + n(w / 4) + ',' + n(w / 8 - 3) + ' ' + n(w / 2) + ',' + n(w / 4) + ' t' + n(w / 2) + ',' + n(w / 4); }).join(' ');
    s += line(d, '#fff', 1.8, .9) + P.shade(x, y, A - 8, A + 6, -V + 3, V - 2, 0, .2) + box(x, y, -U + 2, A, -V + 2, V - 2, -B * .4, 11, STONE, { R: 9, f: 2 });
    for (i = -40; i <= 40; i += 26) s += line(P.seg(x, y, [[-U + 8, i, 11, A - 4, i, 11]]), '#D9D3C8', .9);
    s += [44, -46].map(function (v) { return P.shade(x, y, A - 13, A - 4, v - 4, v + 4, 11, .22) + P.cyl(x, y, A - 9, v, 3, 11, 19, NAVYC) + P.cyl(x, y, A - 9, v, 4.2, 18, 21, NAVYC); }).join('');
    // the sign stands at the back of the quay
    s += box(x, y, -138, -135, 58, 61, 11, 74, STEEL, { f: 0 }) + box(x, y, -102, -99, 58, 61, 11, 74, STEEL, { f: 0 }) + box(x, y, -145, -92, 55, 58.4, 56, 77, NAVYC, { R: 1.6, f: .7 }) + g(onU(x, y, 55, 77), word(-118.5, 15, 'Ferry', 15));
    if (o.ferry !== 0) { i = Q(x, y, P.FERRY.at[0], P.FERRY.at[1]); s += K.Ferry(i[0], i[1]); }
    return s;
  };
  P.FERRY = { at: [14, 2], U: 156, V: 72, stop: [116, 52], club: [104, 62] };
})();
