/* iso-objects 5bfc19d21514: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A small music club and its things, in the style of pro.js. PRO.K:
   MusicClub {open, half}   a small music club: a door, a low wall with a gate, a stage with drums and a guitar; open: 1 = the gate is open; half: back or front, so that people can stand between
   StageGate {open}         a gate between two posts, at the way to a stage; it lies along v; open: 1 = only the posts
   DrumKit {}               four drums and a cymbal
   GuitarStand {}           a guitar on a stand
   MicStand {}              a microphone on a stand, as high as a person
   TicketDesk {}            a small table with tickets and a rubber stamp
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, cyl = P.cyl, r = P.r, n = P.n, ln = P.stroke;
  // a gate between two posts, at the way to a stage; it lies along v; open: 1 = only the posts
  K.StageGate = function (x, y, o) {
    var S = { t: '#7E8BA6', l: '#6B7894', r: '#55617B' }, s = P.shadow(x, y, -2, 2, -13, 13) + box(x, y, -2, 2, 10, 13, 0, 44, S, { w: .8 });
    if (!(o && o.open)) s += box(x, y, -1, 1, -10, 10, 1, 34, { t: '#D9A598', l: '#C48C7D', r: '#B27766' }, { R: .8 });
    return s + box(x, y, -2, 2, -13, -10, 0, 44, S, { w: .8 });
  };
  // four drums and a cymbal
  K.DrumKit = function (X, Y) {
    var x = 0, y = 0, c = { t: '#F6F3EE', l: '#A9707A', r: '#7E4C57' }, a = Q(x, y, -8, 12, 0), b = Q(x, y, -8, 12, 34);
    return '<g transform="translate(' + n(X) + ' ' + n(Y) + ') scale(1.36)">' + P.shadow(x, y, -14, 14, -12, 12) + ln('M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]), '#7E8BA6', 1.6) + '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1] + .9) + '" rx="11" ry="4.4" fill="#A98F58"/><ellipse cx="' + n(b[0]) + '" cy="' + n(b[1]) + '" rx="11" ry="4.4" fill="#D8C08C" stroke="#A98F58" stroke-width=".8"/>' + cyl(x, y, -4, 2, 9, 0, 17, c) + cyl(x, y, -12, -8, 6, 6, 15, c) + cyl(x, y, 9, 8, 6, 7, 16, c) + cyl(x, y, 9, -9, 6.4, 0, 12, c) + '</g>';
  };
  // a guitar on a stand
  K.GuitarStand = function (x, y) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="0" cy="0" rx="11" ry="3.6" fill="#17233F" fill-opacity=".14"/>' + ln('M-8,0 L0,-12 L8,0', '#6B7890', 1.8) + '<g transform="rotate(8 0 -16)"><rect x="-1.7" y="-48" width="3.4" height="30" rx="1" fill="#8D6A4C"/><rect x="-3" y="-54" width="6" height="8" rx="1.6" fill="#6E513A"/><path d="M0,-24 C6,-24 7.4,-20 5.8,-16.6 C10,-14 10.4,-3 0,-3 C-10.4,-3 -10,-14 -5.8,-16.6 C-7.4,-20 -6,-24 0,-24 Z" fill="#C98F5E" stroke="#8D6A4C" stroke-width="1"/><circle cx="0" cy="-14.6" r="3" fill="#6E513A"/>' + ln('M0,-46 V-7', '#EFE6D6', .8) + '</g></g>'; };
  // a microphone on a stand, as high as a person
  K.MicStand = function (x, y) { return P.shadow(x, y, -9, 9, -9, 9) + cyl(x, y, 0, 0, 8, 0, 3, { t: '#7C8AA6', l: '#5E6B85', r: '#4A5670' }) + ln('M' + n(x) + ',' + n(y - 3) + ' V' + n(y - 58), '#5E6B85', 2.6) + '<rect x="' + n(x - 5) + '" y="' + n(y - 76) + '" width="10" height="20" rx="5" fill="#3A4F7E" stroke="#2C4273" stroke-width="1"/>' + ln('M' + n(x - 3.4) + ',' + n(y - 69) + ' h6.8 M' + n(x - 3.4) + ',' + n(y - 64) + ' h6.8', '#8DA3C4', 1.2); };
  // a small table with tickets and a rubber stamp
  K.TicketDesk = function (x, y) {
    var p = Q(x, y, 7, -.4, 32);
    return P.shadow(x, y, -13, 13, -7, 7) + box(x, y, -13, 13, -7, 7, 0, 27, OAK, { R: 1.6 }) + box(x, y, -8, 0, -4, 3, 27, 28.6, { t: '#F6F3EE', l: '#E3DED3', r: '#CFC8BA' }, { w: .6 }) + P.stroke(P.seg(x, y, [[-6, 1, 28.8, -2, 1, 28.8], [-6, -1.4, 28.8, -3, -1.4, 28.8]]), '#C07F6E', .9) + box(x, y, 4.6, 9.4, -3, 2, 27, 29.4, { t: '#C48C7D', l: '#B87D6D', r: '#9E6758' }, { w: .6 }) + '<circle cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" r="2.1" fill="#8A5F4E" stroke="#6B4438" stroke-width=".6"/>';
  };
  // a small music club: a door, a low wall with a gate, a stage with drums and a guitar; open: 1 = the gate is open; half: back or front, so that people can stand between
  K.MusicClub = function (x, y, o) {
    o = o || {}; var U = 110, V = 54, H = 88, W = { t: '#E4DCCF', l: '#CFC4B2', r: '#B8AC99' }, s = '', p = Q(x, y, 30, 0), a = Q(x, y, 58, 26, 7), b = Q(x, y, 76, -6, 7);
    if (o.half !== 'front') s += P.room(x, y, U, V, H, T.plum, '', r(-40, 22, 38, H - 22, '#8DA3C4', { s: 1 }) + r(-37, 25, 32, H - 25, '#A9BBD6') + r(-30, 31, 18, 20, '#E7EEF7', { rx: 1 }) + '<circle cx="-10" cy="58" r="1.8" fill="#46536E"/>', 0, { ground: 'tile' }) + box(x, y, 28, 32, 13, V, 0, 24, W, { R: 1 });
    if (o.half !== 'back') s += K.StageGate(p[0], p[1], { open: o.open }) + box(x, y, 28, 32, -V, -13, 0, 24, W, { R: 1 }) + box(x, y, 40, 104, -48, 48, 0, 7, OAK, { R: 3 }) + K.GuitarStand(a[0], a[1]) + K.DrumKit(b[0], b[1]);
    return s;
  };
})();
