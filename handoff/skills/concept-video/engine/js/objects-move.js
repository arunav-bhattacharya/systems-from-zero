/* iso-objects 7a0fe0885efa: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A move to a smaller flat, in the style of pro.js. PRO.K:
   OldHouse                       an old house that is open at the front: a kitchen, a bathroom and a living room side by side, with a roof edge and a chimney: the help pages, one room for each topic.
   MoveBox {open, label, sub, p, things, w, d, h, flat}   a moving box with a white label: a chunk of text. open: 1 = its flaps are up; label, sub: two lines on the label; things: a list of names that look out ('Kettle', 'Towels', 'TableLamp', 'Books', 'Pan', 'Plates'); p: 'back' or 'front' = only this half, so that things can fall in between; 'tag' = the label alone. Draw the things from the back to the front: TableLamp, Towels, Kettle, Books
   Kettle {}                      a kettle with a spout and a handle: the one thing that nobody finds again
   Towels {}                      three folded towels
   TableLamp {broken}             a table lamp; broken: 1 = its foot is bent and its shade is torn: bad data in a good chunk
   Books {}                       three books in a pile
   Pan {}, Plates {}              a pan with a long handle, a pile of plates
   ScrewBag {label, sub, flat, p}    a small clear bag with six screws and a label: a chunk with no subject; sub: the second line, its header; p: 'tag' = the label alone
   BedParts {}                    a bed in parts on the floor: the head board, two long sides, a pile of slats
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, W = P.W, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, shadow = P.shadow, line = P.stroke;
  var CARD = { t: '#E3D3C0', l: '#D3BFA6', r: '#BCA688' }, STEEL = { t: '#E6EAF1', l: '#C9D1DF', r: '#98A4B9' };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, mv = function (x, y, s) { return g('translate(' + n(x) + ' ' + n(y) + ')', s); }, pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var sign = function (x, y, t, z, c) { return '<text class="sign" x="' + n(x) + '" y="' + n(y) + '" text-anchor="middle" style="letter-spacing:0;font:700 ' + z + 'px Nunito,sans-serif;fill:' + (c || '#2C4273') + '">' + t + '</text>'; };
  var shape = function (d, f, w) { return '<path d="' + d + '" fill="' + f + '" stroke="' + P.mix(f, '#2B3A5C', .45) + '" stroke-width="' + (w || .9) + '" stroke-linejoin="round"/>'; };
  // a white label with one or two lines, its text as large as the label lets it
  function tag(x, y, w, h, a, b) { var q = function (t, k) { return Math.min(k, (w - 4) / (t.length * .54)); }; return pr(x, y, w, h, '#fff', 1.6) + (a ? sign(x + w / 2, y + h * (b ? .42 : .5) + q(a, h * (b ? .42 : .6)) * .34, a, n(q(a, h * (b ? .42 : .6)))) : '') + (b ? sign(x + w / 2, y + h * .78 + q(b, h * .4) * .3, b, n(q(b, h * .4))) : ''); }

  // ---- things for a box, each one about 20 high. (x, y): the middle of its foot
  K.Kettle = function (x, y) {
    var G = P.lin(-13, 13, [[0, '#A9CFCB'], [.45, '#7FB0AC'], [1, '#47787B']]), s = shadow(x, y, -8, 8, -8, 8);
    return s + mv(x, y, '<defs>' + G.d + '</defs>' + line('M-8.6,-15 C-10,-31 10,-31 8.6,-15', '#36425C', 4) + line('M-8.2,-17 C-9,-29 6,-30 7.6,-20', '#7F8BA5', 1) + '<path d="M9,-9 L18.4,-19.4 L21.6,-17.6 L11.6,-2.6 Z" fill="#5E9698" stroke="#3B6668" stroke-width=".9" stroke-linejoin="round"/><path d="M-13,-1.6 C-13.4,-11 -8.6,-17.4 0,-17.4 C8.6,-17.4 13.4,-11 13,-1.6 C12,4.4 -12,4.4 -13,-1.6 Z" fill="url(#' + G.id + ')" stroke="#3B6668" stroke-width="1"/><ellipse cx="0" cy="-15.6" rx="7" ry="2.6" fill="#C6DEDB" stroke="#3B6668" stroke-width=".7"/><circle cx="0" cy="-18.4" r="2" fill="#36425C"/>' + line('M-9.6,-4 C-9.6,-9 -7.6,-12 -4.6,-13.4', '#fff', 1.6, .7));
  };
  K.Towels = function (x, y) { var s = shadow(x, y, -13, 13, -9, 9), c = [T.plum, T.blue, T.brick]; [0, 1, 2].forEach(function (i) { var z = i * 6.4, k = i * .5; s += box(x, y, -13 + k, 13 - k, -9 + k, 9 - k, z, z + 6, { t: c[i].t, l: c[i].m, r: c[i].d }, { R: 3, f: 2.4 }) + g(onU(x, y, -9 + k, z + 6), line('M-9,3.4 H10', '#fff', .7, .55)); }); return s; };
  K.TableLamp = function (x, y, o) {
    o = o || {}; var C = '#EBDDC8', b = o.broken, sh = shape('M-6,-13 H6 Q8,-13 8.6,-11 L13,2 Q13.4,4 11.4,4.6 Q0,8 -11.4,4.6 Q-13.4,4 -13,2 L-8.6,-11 Q-8,-13 -6,-13 Z', C) + line('M-7.4,-9 L-10.6,1.6', '#fff', 1.4, .8) + (b ? '<path d="M3,-13 L6.4,-6 L2.6,-3 L7,5.6 L11.6,4.4 L8.4,-11.4 Q8,-13 6,-13 Z" fill="#6B5A48" stroke="#5A4B3A" stroke-width=".7" stroke-linejoin="round"/>' : '');
    return shadow(x, y, -7, 7, -7, 7) + P.cyl(x, y, 0, 0, 6.4, 0, 3, STEEL) + mv(x, y, (b ? line('M0,-3 L-1,-12 L6,-18', '#5A6884', 2.6) : line('M0,-3 V-22', '#5A6884', 2.6)) + g(b ? 'translate(12 -21) rotate(38)' : 'translate(0 -24)', sh));
  };
  K.Books = function (x, y) { var s = shadow(x, y, -11, 11, -8, 8), c = ['#A06353', '#5E9698', '#2C4273']; c.forEach(function (q, i) { var z = i * 5, d = [0, 1.4, -.8][i], e = [0, -.8, 1][i]; s += box(x, y, -11 + d, 11 + d, -8 + e, 8 + e, z, z + 4.8, { t: q, l: '#F1EEE8', r: '#CDD5E2' }, { R: 1.4, f: .8 }) + g(onU(x, y, -8 + e, z + 4.8), line('M' + (-10 + d) + ',.5 H' + (10 + d), q, 1.2) + line('M' + (-10 + d) + ',4.2 H' + (10 + d), q, 1.2)); }); return s; };
  K.Pan = function (x, y) { return shadow(x, y, -8, 8, -8, 8) + line('M' + n(x + 9) + ',' + n(y - 6) + ' L' + n(x + 28) + ',' + n(y - 13), '#36425C', 3.6) + P.cyl(x, y, 0, 0, 9.4, 0, 7, STEEL, { in: '#7F8BA5', r0: 8.4 }); };
  K.Plates = function (x, y) { var s = shadow(x, y, -8, 8, -8, 8), i; for (i = 0; i < 5; i++) s += '<path d="M' + n(x - 13) + ',' + n(y - 2 - i * 2.6) + ' q2,5 8,6 h10 q6,-1 8,-6 Z" fill="#DDE4EE" stroke="#8F9CB4" stroke-width=".7" stroke-linejoin="round"/><ellipse cx="' + n(x) + '" cy="' + n(y - 2 - i * 2.6) + '" rx="13" ry="5.6" fill="#fff" stroke="#8F9CB4" stroke-width=".8"/>'; return s + '<ellipse cx="' + n(x) + '" cy="' + n(y - 12.2) + '" rx="8" ry="3.2" fill="#EEF2F8" stroke="#A9BDDA" stroke-width=".8"/>'; };

  // ---- the box. Its inside is seen from above; the front half hides the foot of the things in it
  var AT = { TableLamp: [-10, 8], Towels: [8, 7], Kettle: [-9, -6], Books: [10, -7], Pan: [4, 4], Plates: [-7, -4] };
  K.MoveBox = function (x, y, o) {
    o = o || {}; var a = o.w || 24, b = o.d || 18, h = o.h || 32, R = 2.4, s = '', back = o.p !== 'front', front = o.p !== 'back', lw = Math.min(2 * a - 8, 36), lh = Math.min(17, h * .5);
    var flap = function (l, f) { return '<path d="' + P.poly(l.map(function (e) { return Q(x, y, e[0], e[1], e[2]); }), 3) + '" fill="' + f + '" stroke="#8F7857" stroke-opacity=".75" stroke-width="1" stroke-linejoin="round"/>'; };
    var tg = o.label === 0 ? '' : g(onU(x, y, -b, h), tag(-lw / 2, (h - lh) / 2 + (o.open ? 3 : 1.4), lw, lh, o.label, o.sub));
    if (o.p === 'tag') return tg;
    if (!o.open) return (o.flat ? '' : shadow(x, y, -a, a, -b, b)) + box(x, y, -a, a, -b, b, 0, h, CARD, { R: R }) + P.plate(x, y, -a + 1, a - 1, -2.6, 2.6, h, '#F1E8DA', { R: .6 }) + g(onV(x, y, a, h), r(-2.6, .6, 5.2, 7, '#E6D8C3')) + tg;
    if (back) s += (o.flat ? '' : shadow(x, y, -a, a, -b, b)) + flap([[-a + 1, b, h], [a - 1, b, h], [a - 2, b + 10, h + 8], [-a + 2, b + 10, h + 8]], '#E9DAC6') + flap([[-a, -b + 1, h], [-a, b - 1, h], [-a - 10, b - 2, h + 7], [-a - 10, -b + 2, h + 7]], '#DFCDB4') + box(x, y, -a, a, -b, b, 0, h, CARD, { R: R, f: 0 }) + P.well(x, y, -a + .9, a - .9, -b + .9, b - .9, h, 16, R - .6, '#8D7455', '#A98F6D');
    (o.things || []).forEach(function (t) { var q = Q(x, y, AT[t][0] * a / 24, AT[t][1] * b / 18, h - 9); s += K[t](q[0], q[1], {}); });
    if (front) s += P.side(x, y, P.arc(-a + R, -b + R, R, 225, 270).concat(P.arc(a - R, -b + R, R, 270, 360), P.arc(a - R, b - R, R, 0, 45)), 0, h, [[x - a - b, CARD.l], [x + a - b - 2, CARD.l], [x + a - b + 2, CARD.r], [x + a + b, CARD.r]]) + '/>' + flap([[a, -b + 1, h], [a, b - 1, h], [a + 9, b - 2, h - 4], [a + 9, -b + 2, h - 4]], '#D6C3A8') + tg + flap([[-a + 1, -b, h], [a - 1, -b, h], [a - 2, -b - 5, h - 1], [-a + 2, -b - 5, h - 1]], '#EBDDCA');
    return s;
  };
  // where a thing stands in an open box of the normal size: [x, y] from the middle of the box
  P.inBox = function (t) { return Q(0, 0, AT[t][0], AT[t][1], 23); };

  // ---- a clear bag with six screws, seen from the front, 52 wide and 70 high
  function screw(x, y, a) { return g('translate(' + x + ' ' + y + ') rotate(' + a + ')', line('M0,-6 V7', '#7E8CA6', 3) + line('M-2,-2 L2,-.6 M-2,1 L2,2.4 M-1.8,4 L1.8,5.4', '#46536E', .8) + '<path d="M-4.4,-7.4 q4.4,-3.4 8.8,0 l-2.4,2.6 h-4 Z" fill="#C9D1DF" stroke="#5A6884" stroke-width=".8" stroke-linejoin="round"/>'); }
  K.ScrewBag = function (x, y, o) {
    o = o || {}; if (o.p === 'tag') return mv(x, y, tag(-19, -54, 38, 26, o.label, o.sub)); var s = o.flat ? '' : '<ellipse cx="' + n(x + 2) + '" cy="' + n(y + 1) + '" rx="25" ry="6.5" fill="#1B2B4D" fill-opacity=".3" filter="url(#soft2)"/>';
    s += mv(x, y, shape('M-22,-66 H22 Q24,-66 24,-64 L25,-52 Q28,-26 26,-5 Q25,2 18,2.4 Q0,5 -18,2.4 Q-25,2 -26,-5 Q-28,-26 -25,-52 L-24,-64 Q-24,-66 -22,-66 Z', '#E4ECF5', 1.1) + '<rect x="-24" y="-66" width="48" height="7" rx="2.4" fill="#8DA3C4" stroke="#6E86AB" stroke-width=".8"/>' + [-17.6, -10.6, -3.6, 3.4, 10.4, 17.4].map(function (u, i) { return g('translate(' + u + ' ' + (-11 - i % 2 * 3) + ') scale(.74)', screw(0, 0, [10, -8, 6, -6, 8, -10][i])); }).join('') + line('M-20,-50 Q-22,-28 -20,-12', '#fff', 2, .9) + tag(-19, -54, 38, 26, o.label, o.sub));
    return s;
  };
  // ---- a bed that nobody has put together
  K.BedParts = function (x, y) {
    var O = { t: '#E3CFB2', l: '#CDB48F', r: '#AF9470' }, s = shadow(x, y, -34, 34, -16, 18), i;
    s += box(x, y, -32, 26, 13, 17, 0, 38, O, { R: 1.8 }) + g(onU(x, y, 13, 38), pr(-27, 6, 22, 22, '#DBC5A4', 2) + pr(-1, 6, 22, 22, '#DBC5A4', 2));
    for (i = 0; i < 4; i++) s += box(x, y, -30 + i * 1.2, 4 + i * 1.2, -4, 5, i * 2.6, i * 2.6 + 2.2, O, { R: .9, f: .6 });
    return s + box(x, y, -26, 36, -11, -8, 0, 7, O, { R: 1 }) + box(x, y, -32, 30, -18, -15, 0, 7, O, { R: 1 });
  };

  // ---- the old house: three rooms in one row, open at the front
  K.OldHouse = function (x, y, o) {
    o = o || {}; var U = 150, V = 48, H = 90, b = '', w, s, i, WALL = { t: '#E7ECEC', l: '#E9EEEF', r: '#F3F4F1' }, ROOF = { t: '#DDB1A3', l: '#C07F6E', r: '#A06353' }, wing = function (u) { return box(x, y, u - 2, u + 2, 20, V, 0, H, WALL, { R: 1 }); };
    // the back wall: tiles and a cupboard, a mirror and a rail, a picture
    b += r(-150, 0, 100, H, '#EEF3EA') + r(50, 0, 99, H, '#F4EDE8'); for (i = 0; i < 20; i++) b += r(-144 + (i % 10) * 8, 38 + (i > 9 ? 10 : 0), 8, 10, i % 3 === 1 ? '#D9E6D6' : '#E6EFE4', { s: 1, w: .5 });
    b += pr(-142, 10, 46, 22, '#EDE6DA', 1.6) + line('M-119,10 V32', '#B9AFA0', .8) + line('M-123,25 v4 M-115,25 v4', '#8792A8', 1.5);
    b += '<ellipse cx="-24" cy="30" rx="11" ry="14" fill="#DCE8F4" stroke="#8F9CB4" stroke-width="1.6"/>' + line('M-30,34 L-20,22', '#fff', 2.4) + line('M-2,38 H26', '#8792A8', 2);
    b += pr(68, 14, 28, 22, '#fff', 1) + '<path d="M71,33 l8,-10 l5,5 l4,-4 l5,9 Z" fill="#93AB90"/>';
    w = P.view(-26, 20, 46, 36, 2, { green: 1 });
    s = P.room(x, y, U, V, H, T.sage, b, w, null);
    s += P.plate(x, y, -47, 47, -V + 1, V - 2, .3, '#DFE8EF', { R: 2 }) + P.plate(x, y, 53, U - 1, -V + 1, V - 2, .3, '#E6D5BB', { R: 2 }) + line(P.seg(x, y, [[-47, 15, .4, 47, 15, .4], [-47, -16, .4, 47, -16, .4], [-16, -47, .4, -16, 46, .4], [16, -47, .4, 16, 46, .4]]), '#B8C6D6', .6) + line(P.seg(x, y, [[53, 30, .4, 149, 30, .4], [53, 14, .4, 149, 14, .4], [53, -2, .4, 149, -2, .4], [53, -18, .4, 149, -18, .4], [53, -34, .4, 149, -34, .4]]), '#C4AC88', .6);
    // the kitchen: a counter with a hob
    s += box(x, y, -146, -66, 28, V - 1, 0, 28, { t: '#F4F1EB', l: '#EDE6DA', r: '#D3CABB' }, { R: 1.6 }) + box(x, y, -147, -65, 26, V - 1, 28, 31, OAK, { R: 1.6 }) + g(onU(x, y, 28, 28), line('M-126,2 V27 M-106,2 V27 M-86,2 V27', '#C9C0B2', .9) + line('M-140,6 h7 M-120,6 h7 M-100,6 h7 M-80,6 h7', '#8792A8', 1.4)) + P.plate(x, y, -100, -78, 30, 44, 31.3, '#46536E', { R: 2 });
    s += wing(-50);
    // the bathroom: a basin under the mirror, a low shelf for the towels
    s += box(x, y, -34, -12, 32, V - 1, 0, 26, W, { R: 3 }) + P.well(x, y, -31, -15, 35, 45, 26, 4, 4, '#A9BDDA', '#DCE8F4') + box(x, y, 0, 30, 34, V - 1, 0, 16, OAK, { R: 2 });
    s += wing(50);
    // the living room: a sofa, a shelf for books, a side table for the lamp
    s += P.rug(x, y, 66, 132, -34, 8, T.brick) + box(x, y, 62, 84, 30, V - 1, 0, 26, OAK, { R: 2 }) + box(x, y, 92, 144, 40, V - 1, 4, 34, { t: T.teal.t, l: T.teal.m, r: T.teal.d }, { R: 4 }) + box(x, y, 92, 144, 24, 42, 4, 17, { t: T.teal.t, l: T.teal.m, r: T.teal.d }, { R: 4 }) + box(x, y, 88, 94, 22, 44, 3, 23, { t: T.teal.t, l: T.teal.m, r: T.teal.d }, { R: 2.4 }) + box(x, y, 142, 148, 22, 44, 3, 23, { t: T.teal.t, l: T.teal.m, r: T.teal.d }, { R: 2.4 });
    // the edge of the roof on the two walls, and a chimney: this is a house, not a flat
    s += box(x, y, -U - 13, -U + 3, -V - 6, V + 13, H, H + 7, ROOF, { R: 3 }) + box(x, y, 84, 100, V + 1, V + 12, H + 4, H + 30, { t: '#E9C9BE', l: '#C98F80', r: '#A9705F' }, { R: 2 }) + box(x, y, 82, 102, V - 1, V + 14, H + 28, H + 32, { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' }, { R: 2 }) + box(x, y, -U - 13, U + 6, V - 3, V + 13, H, H + 7, ROOF, { R: 3 });
    return s;
  };
  // the places of the small things in the old house: [u, v, z]
  P.OLDHOUSE = { Kettle: [-90, 38, 31], Towels: [15, 41, 16], TableLamp: [73, 39, 26], Books: [130, -10, 1], Pan: [-132, 38, 31], Plates: [-114, 38, 31] };
})();
