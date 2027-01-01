/* The place of the comparison (steps 8 and 9, and small in step 28): an office with a meeting room behind a wall of glass, and a corridor before it. From the shapes of the shared store (PRO).
   K.TalkRoom(x, y)        the floor, two walls, a white board on the long wall, a window
   K.GlassFront(x, y, o)   the wall of glass between the room and the corridor; door: 'open', 'shut', 'red', 'green'; box: 1 = a box with digits beside the door
   t.talk(X, Y, Z)         { room(o), front(door, o), fig(at, who, o), at(u, v, z), tag(at, text, o) }
   t.planG(who, x, y, w, h) the plan on the board: yours (blue) or the one of the next team (plum). t.drawn(...) = the same on the wall of the room */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, r = P.r, part = k.part, text = k.text, KP = k.work.KP, O = k.O3, U = 95, V = 115, H = 100, WU = 24;
  var STEEL = { t: '#DDE2EB', l: '#C3CBD9', r: '#A3AEC2' };
  K.TalkRoom = function (x, y) {
    var w = P.hang(-84, 18, 116, 54, 2) + r(-84, 18, 116, 54, '#B9C4D6', { s: 1, rx: 2 }) + r(-81, 21, 110, 48, '#fff', { rx: 1 }) + r(-60, 72, 60, 3, '#A3AEC2', { rx: 1 });
    return P.room(x, y, U, V, H, T.blue, P.view(-70, 24, 60, 40, 3, {}), w, 0, { ground: 'wood' });
  };
  K.GlassFront = function (x, y, o) {
    o = o || {}; var d = o.door || 'shut', seg = function (a, b, c) { c = c || ['#DDE8F4', '#C9D8EA', '#C3D5EA']; return '<g opacity=".42">' + box(x, y, WU - 1, WU + 1, a, b, 3, 76, { t: c[0], l: c[1], r: c[2] }) + '</g>'; }, post = function (v, c) { return box(x, y, WU - 2, WU + 2, v - 2, v + 2, 0, 78, c || STEEL); }, rail = function (a, b, z) { return box(x, y, WU - 2, WU + 2, a, b, z, z + 3, STEEL); };
    var DC = { shut: ['#BFD0EA', '#8FA9D6', '#6F8CC0'], red: ['#F0C4B6', '#D58F7C', '#B4553F'], green: ['#CFE8DF', '#8FC3A5', '#3F8F5F'] }[d];
    var s = rail(-V + 3, -24, 0) + rail(24, V - 3, 0) + seg(24, V - 3) + post(V - 5) + post(24);
    if (d === 'open') s += '<g opacity=".6">' + box(x, y, WU, WU + 40, 20, 23, 1, 74, { t: '#DDE8F4', l: '#BFD0EA', r: '#A9BEDD' }) + '</g>';
    else s += '<g opacity=".82">' + box(x, y, WU - 1.5, WU + 1.5, -22, 22, 1, 75, { t: DC[0], l: DC[1], r: DC[0] }) + '</g>' + box(x, y, WU + 1.5, WU + 4, -17, -14, 28, 46, { t: '#5A6884', l: '#4C5A78', r: '#33405E' });
    s += seg(-V + 3, -24) + post(-24) + post(-V + 5) + rail(-V + 3, V - 3, 76);
    // the plate, and the box with digits
    s += box(x, y, WU + 2, WU + 3.5, 30, 62, 42, 64, { t: '#fff', l: '#fff', r: '#F6F8FC' });
    if (o.box) s += box(x, y, WU + 2, WU + 6, -44, -30, 34, 58, { t: '#4C628C', l: '#33456B', r: '#24345A' });
    return s;
  };
  t.talk = function (X, Y, Z) {
    var h = { X: X, Y: Y, Z: Z }; h.at = function (u, v, z) { var q = Q(0, 0, u, v, z || 0); return [X + Z * q[0], Y + Z * q[1]]; };
    var one = function (n, o) { return '<g class="obj">' + k.draw(n, X, Y, Z, o || {}) + '</g>'; };
    h.room = function (o) { return part(one('TalkRoom'), Object.assign({ cls: 'keep' }, t.now0(o))); };
    h.front = function (d, o, b) { return part(one('GlassFront', { door: d, box: b }), Object.assign({ cls: 'keep' }, t.now0(o))); };
    h.fig = function (a, f, o) { return part('<g transform="translate(' + a[0].toFixed(1) + ' ' + a[1].toFixed(1) + ')"><g class="obj">' + k.draw('Figure', 0, 0, Z * .92, f) + '</g></g>', Object.assign({ cls: 'keep' }, t.now0(o))); };
    h.tag = function (a, s, o, dy, kind) { var w = k.tw2(s, 21, 650) + 24; return t.cell(a[0] - w / 2, a[1] - 82 * Z - 42 - (dy || 0), w, 32, s, t.now0(o), kind || '', { nf: 1, s: 'font-size:21px;font-weight:650' + (kind ? ';fill:' + t.C[kind][2] : '') }); };
    h.wall = function (html, o) { return part('<g transform="translate(' + X + ' ' + Y + ') scale(' + Z + ')"><g transform="' + P.onV(0, 0, -U, H) + '">' + html + '</g></g>', Object.assign({ cls: 'keep' }, t.now0(o))); };
    return h;
  };
  // the plan: three boxes with lines. who 1 = yours, 2 = the next team. wiped: a clean band goes through it
  t.planG = function (who, x, y, w, h, wiped) {
    var c = who === 1 ? ['#DCE7FA', '#3F6FBF'] : ['#E8E0F2', '#6B5688'], s = '<g class="own">', B = function (a, b, p, q) { return '<rect x="' + (x + w * a) + '" y="' + (y + h * b) + '" width="' + w * p + '" height="' + h * q + '" rx="' + h * .05 + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="' + Math.max(1, h * .018) + '"/>'; }, M = function (d) { return '<path d="' + d + '" fill="none" stroke="' + c[1] + '" stroke-width="' + Math.max(1.2, h * .024) + '" stroke-linecap="round" stroke-linejoin="round"/>'; }, X = function (a) { return x + w * a; }, Y = function (b) { return y + h * b; };
    if (who === 1) s += B(.04, .1, .26, .26) + B(.37, .1, .26, .26) + B(.7, .1, .26, .26) + M('M' + X(.3) + ',' + Y(.23) + ' H' + X(.37) + ' M' + X(.63) + ',' + Y(.23) + ' H' + X(.7)) + M('M' + X(.06) + ',' + Y(.58) + ' H' + X(.6) + ' M' + X(.06) + ',' + Y(.74) + ' H' + X(.78) + ' M' + X(.06) + ',' + Y(.9) + ' H' + X(.46));
    else s += '<circle cx="' + X(.24) + '" cy="' + Y(.5) + '" r="' + h * .3 + '" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="' + Math.max(1, h * .018) + '"/>' + M('M' + X(.24) + ',' + Y(.2) + ' V' + Y(.5) + ' L' + (X(.24) + h * .26) + ',' + Y(.65)) + M('M' + X(.5) + ',' + Y(.9) + ' V' + Y(.62) + ' H' + X(.6) + ' V' + Y(.9) + ' M' + X(.66) + ',' + Y(.9) + ' V' + Y(.42) + ' H' + X(.76) + ' V' + Y(.9) + ' M' + X(.82) + ',' + Y(.9) + ' V' + Y(.16) + ' H' + X(.92) + ' V' + Y(.9) + ' M' + X(.46) + ',' + Y(.9) + ' H' + X(.96));
    return s + (wiped ? '<path d="M' + X(.43) + ',' + Y(-.02) + ' V' + Y(1.02) + ' H' + X(0) + ' V' + Y(-.02) + ' Z" fill="#fff"/><path d="M' + X(.08) + ',' + Y(.25) + ' H' + X(.34) + ' M' + X(.1) + ',' + Y(.5) + ' H' + X(.38) + ' M' + X(.08) + ',' + Y(.75) + ' H' + X(.32) + '" stroke="#E3DDEC" stroke-width="' + h * .09 + '" stroke-linecap="round"/>' : '') + '</g>'; };
  t.drawn = function (who, wiped) { return t.planG(who, -78, 24, 104, 42, wiped); };
  t.spongeG = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><rect x="-14" y="-8" width="28" height="16" rx="4" fill="#F0DDA0" stroke="#B89A4A" stroke-width="1.600"/><rect x="-14" y="3" width="28" height="6" rx="3" fill="#8FB59C" stroke="#5F8A6E" stroke-width="1.300"/></g>'; };
  // the plate at the door, large
  t.plate = function (a, b, o, kind) { return t.cell(820, 268, 380, 84, '', o, kind || '') + part(text(1010, 304, a, { a: 'middle', s: 'font-size:27px;font-weight:700' }) + text(1010, 337, b, { a: 'middle', s: 'font-size:22.5px;font-weight:600;fill:#4A5670' }), KP(t.now0(o))); };
  // the box with digits at the door, large. v = what is typed, hi = the highest
  t.padG = function (x, y, z) { var s = '<rect x="' + x + '" y="' + y + '" width="' + 150 * z + '" height="' + 190 * z + '" rx="' + 16 * z + '" fill="#33456B" stroke="#24345A" stroke-width="2"/><rect x="' + (x + 14 * z) + '" y="' + (y + 14 * z) + '" width="' + 122 * z + '" height="' + 50 * z + '" rx="' + 7 * z + '" fill="#fff"/>', i; for (i = 0; i < 9; i++) s += '<rect x="' + (x + (20 + (i % 3) * 40) * z) + '" y="' + (y + (78 + Math.floor(i / 3) * 35) * z) + '" width="' + 30 * z + '" height="' + 26 * z + '" rx="' + 5 * z + '" fill="#DCE7FA"/>'; return '<g class="own">' + s + '</g>'; };
})();
