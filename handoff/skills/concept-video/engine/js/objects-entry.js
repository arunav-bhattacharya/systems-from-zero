/* iso-objects 689e53dec7bc: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Banks, doors and things that keep something safe, in the style of pro.js. PRO.K:
   BankHall {}              the hall of a bank: a window, a board with rules, a rug
   SecureHall {}            the hall of an office building with three doors: a glass door with a keypad, an inner door, a round vault door
   HostStand {}             a small high stand for the person who greets the visitors
   GlassWall {}             a low wall of glass that divides a room; it lies along v
   KeyCabinet {gone, red}   an open cabinet with 16 keys; gone: 1 = three keys are not there; red: 0 = no red key
   CashBox {open}           a metal box for cash; open: 1 = with bills and coins
   BankCheck {}             a paper check that lies flat
   ScanScreen {}            a screen on a post that shows what is in a bag; it belongs to BagScanner
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, onU = P.onU, r = P.r, n = P.n, ln = P.stroke;
  var WHITE = { t: '#FFFFFF', l: '#E6EBF3', r: '#CBD5E4' }, TOP = { t: '#EADCC8', l: '#D9C6AC', r: '#C3AD90' };
  var wall = function (x, y, v, z, s) { return '<g transform="' + onU(x, y, v, z) + '">' + s + '</g>'; };
  // the hall of a bank: a window, a board with rules, a rug, a plant
  K.BankHall = function (x, y) {
    var p = Q(x, y, -118, 56), s = r(-112, 20, 58, 44, '#D6E2F0', { s: 1, rx: 1 }) + ln('M-83,20.6 V63.4', '#F7F5F1', 2) + r(-114, 64, 62, 2.4, '#fff', { s: 1 });
    s += P.hang(-36, 16, 46, 38, 2) + r(-36, 16, 46, 38, '#FFFFFF', { s: 1, w: .8, rx: 2 }) + r(-36, 16, 46, 6, '#5E9698', { rx: 1.6 }) + ln('M-30,29 H4 M-30,35 H-2 M-30,41 H4 M-30,47 H-8', '#5B7195', 1.6);
    return P.room(x, y, 134, 76, 98, T.blue, s, '', [-96, 40, -58, 0]) + P.plant(p[0], p[1]);
  };
  // the hall of an office building with three doors: a glass street door with a keypad, an inner door, a round vault door
  K.SecureHall = function (x, y) {
    var H = 104, i, a, c, q, g, w = r(-46, 24, 38, H - 24, '#6F87AD', { s: 1 }) + r(-43, 27, 32, H - 27, '#BFD3EA') + ln('M-27,27 V' + H, '#6F87AD', 1.6) + r(4, 50, 13, 20, '#F6F3EE', { rx: 2, s: 1 });
    for (i = 0; i < 9; i++) w += '<circle cx="' + n(7.4 + i % 3 * 3.2) + '" cy="' + n(55.5 + Math.floor(i / 3) * 4.4) + '" r="1.2" fill="#5E7093"/>';
    g = r(-14, 26, 36, H - 26, '#A98F6C', { s: 1 }) + r(-11, 29, 30, H - 29, '#D9C3A6') + r(-5, 38, 18, 20, '#DCE9F4', { rx: 1.5, s: 1 }) + '<circle cx="14" cy="70" r="1.8" fill="#6B7690"/>';
    g += '<circle cx="76" cy="64" r="27" fill="#8793AC" stroke="#4E5B78" stroke-width="1.4"/><circle cx="76" cy="64" r="21.5" fill="#C3CBDA" stroke="#6B7690" stroke-width="1"/><circle cx="76" cy="64" r="6" fill="#E9EDF4" stroke="#4E5B78" stroke-width="1.4"/>';
    for (i = 0; i < 6; i++) { a = i * Math.PI / 3; c = Math.cos(a); q = Math.sin(a); g += ln('M' + n(76 + 6 * c) + ',' + n(64 + 6 * q) + ' L' + n(76 + 14 * c) + ',' + n(64 + 14 * q), '#4E5B78', 2); }
    return P.room(x, y, 112, 62, H, T.sage, g, w, 0, { ground: 'tile' });
  };
  // a small high stand for the person who greets the visitors
  K.HostStand = function (x, y) { return P.shadow(x, y, -10, 10, -8, 8) + box(x, y, -7, 7, -5, 5, 0, 36, WHITE) + box(x, y, -10, 10, -8, 8, 36, 39, TOP) + wall(x, y, -5, 36, r(-4.6, 5, 9.2, 2.6, '#8DA3C4', { rx: .8 })); };
  // a low wall of glass that divides a room; it lies along v
  K.GlassWall = function (x, y) { return P.shadow(x, y, -2, 2, -36, 36) + box(x, y, -1.6, 1.6, -36, 36, 0, 12, WHITE) + '<g opacity=".55">' + box(x, y, -1, 1, -36, 36, 12, 52, { t: '#DDE8F4', l: '#C9D8EA', r: '#C3D5EA' }) + '</g>' + box(x, y, -1.6, 1.6, -36, 36, 52, 54.5, { t: '#A9B6CA', l: '#8493AE', r: '#6C7C99' }); };
  // an open cabinet with 16 keys on hooks, for a wall; gone: 1 = three keys are not there; red: 0 = no red key
  K.KeyCabinet = function (x, y, o) {
    o = o || {}; var g = r(-58, 4, 116, 50, '#F6F1E8', { s: 1, w: .6, rx: 1.5 }), i, u, v, c, GONE = { 2: 1, 9: 1, 12: 1 };
    for (i = 0; i < 16; i++) {
      u = n(-50.4 + i % 8 * 14.4); v = i < 8 ? 10 : 34; c = i === 7 && o.red !== 0 ? '#B4604F' : '#6E7F9E'; g += '<circle cx="' + u + '" cy="' + v + '" r="1.5" fill="#8D7455"/>';
      if (!(o.gone && GONE[i])) g += '<circle cx="' + u + '" cy="' + (v + 4) + '" r="3.4" fill="none" stroke="' + c + '" stroke-width="2.2"/>' + ln('M' + u + ',' + n(v + 7.4) + ' v10 m0,-4 h3.4 m-3.4,3.8 h3', c, 2.2);
    }
    return box(x, y, -62, 62, -2, 3, 0, 58, { t: '#DCC7A6', l: '#C9B08F', r: '#AE9471' }, { R: 1.4 }) + wall(x, y, -2, 58, g);
  };
  // a metal box for cash; open: 1 = with bills and coins
  K.CashBox = function (x, y, o) {
    var C = { t: '#7F97BE', l: '#5B7195', r: '#46597F' }, s = P.shadow(x, y, -17, 17, -12, 12), i, q;
    if (o && o.open) {
      s += box(x, y, -16, 16, 9, 11, 12, 34, C, { w: .8 }) + box(x, y, -16, 16, -11, 11, 0, 14, C, { w: .8 }) + P.plate(x, y, -14, 14, -9, 9, 14.2, '#36425C', { R: 1.6 }) + box(x, y, -12, 0, -7, 7, 14.2, 17, { t: '#C9DAC7', l: '#93AB90', r: '#748D72' }, { w: .5 });
      for (i = 2; i >= 0; i--) { q = Q(x, y, 7, -4 + i * 4, 15); s += '<ellipse cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" rx="4" ry="2.2" fill="#E6D5BC" stroke="#B59A73" stroke-width=".7"/>'; }
    } else s += box(x, y, -16, 16, -11, 11, 0, 14, C, { w: .8 }) + box(x, y, -4, 4, -3, 3, 14, 17, { t: '#C3D3E8', l: '#A9BEDC', r: '#8DA3C4' }, { w: .7 });
    q = Q(x, y, 0, -11, 7); return s + '<circle cx="' + n(q[0]) + '" cy="' + n(q[1]) + '" r="2.3" fill="#E6D5BC" stroke="#36425C" stroke-width=".6"/>';
  };
  // a paper check that lies flat
  K.BankCheck = function (x, y) {
    var q = function (u, v) { return Q(x, y, u, v, .8); }, p = function (u, v) { return q(u, v).map(n).join(','); };
    return P.shade(x, y, -13, 13, -7, 7, 0, .2) + box(x, y, -13, 13, -7, 7, 0, .7, { t: '#F3F8F1', l: '#C9D3E0', r: '#AEBBCD' }, { R: 1, f: 0 }) + P.face([q(-12, 3.2), q(12, 3.2), q(12, 6), q(-12, 6)], '#A9BAD4', { R: .6 }) + ln('M' + p(-10, .4) + ' L' + p(3, .4) + ' M' + p(-10, -2.6) + ' L' + p(-2, -2.6), '#8793AC', 1) + ln('M' + p(3, -4.4) + ' L' + p(5, -3) + ' L' + p(6.4, -4.6) + ' L' + p(9.6, -3.4), '#2C4273', 1);
  };
  // a screen on a post that shows what is in a bag; it belongs to BagScanner
  K.ScanScreen = function (x, y) {
    var S = { t: '#DDE4EE', l: '#BAC5D6', r: '#98A4B9' }, D = { t: '#7485A8', l: '#50628A', r: '#3A4A6E' };
    return P.shadow(x, y, -7, 7, -7, 7) + box(x, y, -7, 7, -6, 6, 0, 2.6, S, { R: 2 }) + box(x, y, -2, 2, -2, 2, 2.6, 50, S) + box(x, y, -15, 15, -2, 2, 46, 68, D, { R: 1.6 }) + wall(x, y, -2, 68, r(-12.6, 2.6, 25.2, 16.6, '#DCE9F4', { rx: 1.4 }) + '<rect x="-7" y="6" width="14" height="9" rx="2" fill="#E3B48F"/><rect x="-3" y="8.6" width="8" height="2.6" rx="1" fill="#2F5F9B"/>');
  };
})();
