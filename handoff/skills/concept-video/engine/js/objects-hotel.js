/* iso-objects 1aed0f71ec3f: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A hotel in the style of pro.js: a lobby with a key rack, the counter of the reception, a binder with a register, a suitcase, a small guest house and a large hotel.
   Loaded after objects-clinic.js (P.room). u: right and down, v: right and up, z: up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow, onU = P.onU, onV = P.onV;
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var BLUE = { t: '#8DA3C4', l: '#6E86AB', r: '#5B7195' }, PAGE = { t: '#fff', l: '#EDF0F5', r: '#D9DFEA' }, WALL = { t: '#F4F1EA', l: '#EFE9DE', r: '#DDD4C5' }, TAB = ['#C48C7D', '#93AB90', '#C9B08F', '#A394B8', '#8DA3C4'];
  // the lobby. o.rows: rows of keys on the wall (1 to 3), o.hour: the small hand of the clock, o.min: the long hand (degrees from the top)
  K.HotelLobby = function (x, y, o) {
    o = o || {}; var U = 104, V = 68, H = 96, g, w, i, j, a = (o.hour === undefined ? 270 : o.hour) * Math.PI / 180, b = (o.min || 0) * Math.PI / 180, p = Q(x, y, -88, 50);
    var R = o.rows || 3; g = r(-46, 20, 88, 3.8 + R * 13.4, '#C9B08F', { s: 1, rx: 1 });
    for (j = 0; j < R; j++) for (i = 0; i < 6; i++) { g += r(-43 + i * 14, 23 + j * 13.4, 12, 11.4, '#A68F70', { s: 1 }); if ((i * 5 + j * 3) % 4) g += '<circle cx="' + (-37 + i * 14) + '" cy="' + (27 + j * 13.4) + '" r="1.8" fill="#F1D9A8"/>' + r(-38.2 + i * 14, 28.4 + j * 13.4, 2.4, 4.6, '#F1D9A8'); }
    g += '<circle cx="66" cy="30" r="12" fill="#fff" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' + line('M66,30 l' + n(5.6 * Math.sin(a)) + ',' + n(-5.6 * Math.cos(a)), '#2C4273', 1.8) + line('M66,30 l' + n(8.6 * Math.sin(b)) + ',' + n(-8.6 * Math.cos(b)), '#2C4273', 1.3);
    w = r(-34, 20, 56, H - 20, '#D9C7AC', { s: 1 }) + r(-31, 23, 24, H - 23, '#CFDCED', { s: 1 }) + r(-5, 23, 24, H - 23, '#CFDCED', { s: 1 }) + line('M-10,58 V68 M-2,58 V68', '#8A6F55', 2);
    return P.room(x, y, U, V, H, T.blue, g, w, 0) + P.plant(p[0], p[1]);
  };
  // a ring binder that lies flat. o.h: height of the pages, o.s: size, o.open: open with two halves, o.tabs: the register at the side, o.on: number of the tab in use
  K.Binder = function (x, y, o) {
    o = o || {}; var s = o.s || 1, h = o.h === undefined ? 9 : o.h, i, d = '', g, q = function (u, v, z) { return Q(x, y, u * s, v * s, z * s); }, B = function (u0, u1, v0, v1, z0, z1, c) { return box(x, y, u0 * s, u1 * s, v0 * s, v1 * s, z0 * s, z1 * s, c); };
    var L = function (a, b) { return 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }, edges = function (u0, u1, v0, v1, z, m) { var e = '', k; for (k = 1; k * 1.6 < m; k++) e += L(q(u0, v0, z + k * 1.6), q(u1, v0, z + k * 1.6)) + L(q(u1, v0, z + k * 1.6), q(u1, v1, z + k * 1.6)); return '<path d="' + e + '" fill="none" stroke="#A9B4C8" stroke-width="' + lw(.7) + '"/>'; };
    var tabs = function (v, z) { return TAB.map(function (c, k) { var on = o.on === k, w = on ? 6 : 3.4; return face([q(-13 + k * 6, v, z), q(-8.4 + k * 6, v, z), q(-8.4 + k * 6, v - w, z), q(-13 + k * 6, v - w, z)], on ? '#2C4273' : c, { w: .7 }); }).join(''); };
    if (o.open) {
      g = B(-18, 18, -27, 27, 0, 1.4, BLUE) + B(-16, 16, 2, 25, 1.4, 1.4 + h * .55, PAGE) + edges(-16, 16, 2, 25, 1.4, h * .55) + B(-16, 16, -25, -1, 1.4, 1.4 + h * .5, PAGE) + edges(-16, 16, -25, -1, 1.4, h * .5);
      for (i = 0; i < 6; i++) d += L(q(-12 + i * 4.6, 4.6, 1.5 + h * .55), q(-12 + i * 4.6, 22 - (i * 5) % 8, 1.5 + h * .55)) + L(q(-12 + i * 4.6, -22, 1.5 + h * .5), q(-12 + i * 4.6, -4 - (i * 7) % 8, 1.5 + h * .5));
      g += '<path d="' + d + '" fill="none" stroke="#9FB0CC" stroke-width="' + lw(1.1) + '" stroke-linecap="round"/>';
      if (o.mark) g += face([q(-3.6, 3.6, 1.6 + h * .55), q(5.6, 3.6, 1.6 + h * .55), q(5.6, 23, 1.6 + h * .55), q(-3.6, 23, 1.6 + h * .55)], '#C9D3E6', { w: .5 }) + '<path d="' + L(q(-1, 6, 1.7 + h * .55), q(-1, 20, 1.7 + h * .55)) + L(q(3, 6, 1.7 + h * .55), q(3, 16, 1.7 + h * .55)) + '" fill="none" stroke="#2C4273" stroke-width="' + lw(1.5) + '" stroke-linecap="round"/>';
      return g + (o.tabs === 0 ? '' : tabs(-25, 1.6 + h * .5)) + '<path d="' + [-10, 0, 10].map(function (u) { var a = q(u, -2.4, 1.5 + h * .5), b = q(u, 3, 1.5 + h * .5); return 'M' + n(a[0]) + ',' + n(a[1]) + ' Q' + n((a[0] + b[0]) / 2) + ',' + n(a[1] - 7 * s) + ' ' + n(b[0]) + ',' + n(b[1]); }).join(' ') + '" fill="none" stroke="#6B7690" stroke-width="' + lw(1.6) + '"/>';
    }
    g = B(-18, 18, -13, 13, 0, 1.4, BLUE) + B(-16, 16, -11, 12, 1.4, 1.4 + h, PAGE) + edges(-16, 16, -11, 12, 1.4, h) + (o.tabs === 0 ? '' : tabs(-11, 1.4 + h * .6)) + B(-18, 18, 12, 13, 1.4, 1.4 + h, BLUE) + B(-18, 18, -13, 13, 1.4 + h, 2.8 + h, BLUE);
    return g + face([q(-9, -5, 2.9 + h), q(9, -5, 2.9 + h), q(9, 5, 2.9 + h), q(-9, 5, 2.9 + h)], '#fff', { w: .8 }) + '<path d="' + L(q(-5, -2, 3 + h), q(5, -2, 3 + h)) + L(q(-5, 2, 3 + h), q(2, 2, 3 + h)) + '" fill="none" stroke="#9FB0CC" stroke-width="' + lw(1.1) + '" stroke-linecap="round"/>';
  };
  // the counter of the reception. o.who: a Figure behind it, o.book: 'page' (one sheet), 'binder' (closed), 'open' (open at a page), o.h: thickness, o.on: tab in use
  K.HotelCounter = function (x, y, o) {
    o = o || {}; var p = Q(x, y, -6, 21), a = Q(x, y, -8, 0, 37), b = Q(x, y, 28, -2, 37), s = shadow(x, y, -42, 42, -14, 14);
    if (o.who) s += '<g transform="translate(' + n(p[0]) + ' ' + n(p[1]) + ')">' + K.Figure(0, 0, Object.assign({}, o.who, { flip: 1 })) + '</g>';
    s += box(x, y, -40, 40, -10, 11, 0, 34, { t: OAK.t, l: '#D5DDEA', r: '#BAC6D9' }) + '<g transform="' + onU(x, y, -10, 34) + '">' + [-34, -10, 14].map(function (u) { return r(u, 6, 20, 22, '#E6EBF3', { s: 1 }); }).join('') + '</g>' + box(x, y, -43, 43, -14, 14, 34, 37, OAK);
    if (o.bell !== 0) s += '<ellipse cx="' + n(b[0]) + '" cy="' + n(b[1]) + '" rx="6" ry="3" fill="#8A6F55"/><path d="M' + n(b[0] - 5) + ',' + n(b[1] - 1) + ' a5,5.4 0 0 1 10,0 Z" fill="#E3C88F" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(.9) + '"/><circle cx="' + n(b[0]) + '" cy="' + n(b[1] - 7.4) + '" r="1.3" fill="#8A6F55"/>';
    if (o.book === 'page') s += K.Sheet(a[0], a[1], { s: .5 });
    if (o.book === 'binder') s += K.Binder(a[0], a[1], { s: .78, h: o.h || 12 });
    if (o.book === 'open') s += K.Binder(a[0], a[1], { s: .62, h: o.h || 10, open: 1, on: o.on, mark: 1 });
    return s;
  };
  // a suitcase on two wheels
  K.Trolley = function (x, y, o) {
    var c = o && o.f ? o.f : { t: '#C9977F', l: '#B5806A', r: '#9C6A56' }, a = Q(x, y, -5, 4, 24), b = Q(x, y, 5, 4, 24), h = 13;
    return shadow(x, y, -9, 9, -5, 6) + '<path d="M' + n(a[0]) + ',' + n(a[1]) + ' v-' + (h - 2.6) + ' q0,-3.6 2.8,-2.2 L' + n(b[0] - 2.6) + ',' + n(b[1] - h - .9) + ' q2.6,1.3 2.6,3.8 V' + n(b[1]) + '" fill="none" stroke="#6B7690" stroke-width="' + lw(1.9) + '" stroke-linecap="round" stroke-linejoin="round"/>' + box(x, y, -9, 9, -4, 5, 2, 25, c) + '<g transform="' + onU(x, y, -4, 25) + '">' + line('M-5,4 V19 M0,4 V19 M5,4 V19', 'rgba(255,255,255,.55)', 1.2) + '</g>';
  };
  var lit = function (u, z, w, h, c) { return r(u, z, w, h, c || '#C3D3E8', { s: 1 }) + '<path d="M' + n(u + w / 2) + ',' + z + ' v' + h + '" stroke="#F7F5F1" stroke-width="1"/>'; };
  // a small guest house: two floors, a door and a roof
  K.GuestHouse = function (x, y) {
    var U = 33, V = 24, H = 50, R = 4, s = shadow(x, y, -U - 5, U + 6, -V - 6, V + 5), WL = { t: '#F3E9DA', l: '#F1E5D3', r: '#D6C5AA' }, g = '#A9C1DE', rise = 25, e = 6, th = 5, k = rise / V, zE = H - e * k, i, q, l = [], a, b1;
    s += box(x, y, -U - 5, U + 5, -V - 8, V + 5, 0, 3, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 9, f: 1 }) + box(x, y, -U - 1.2, U + 1.2, -V - 1.2, V + 1.2, 3, 7, { t: '#C9BFB0', l: '#B7AB9A', r: '#9A8E7C' }, { R: R + 1.2, f: .6 }) + box(x, y, -U, U, -V, V, 6, H, WL, { R: R, f: 0 }) + P.foot(x, y, -U, U, -V, V, R, 7);
    s += '<g transform="' + onU(x, y, -V, H) + '">' + P.panes(-U + 3, U - 3, 3, 6.6, 13, g, 5, [0, .4, 0]) + P.glass(-U + 7, 26.4, 15, 13, g) + P.door(-8.6, 24.4, 17.2, H - 6.4, '#F6F1E8', { k: 2.4 }) + P.door(-7, 26, 14, H - 6.4, '#8A6A4F', { k: 1.8 }) + '<rect x="-4.8" y="28.2" width="9.6" height="5" rx="1" fill="#BFD0E4"/><rect x="-4.8" y="34.8" width="9.6" height="6" rx=".8" fill="#7A5B42"/><circle cx="5" cy="34.4" r=".9" fill="#F1D9A8"/>' + P.glass(U - 22, 26.4, 15, 13, g, { blind: .4 });
    // flower boxes under the lower windows, a lamp beside the door
    s += [-U + 6.4, U - 22.6].map(function (u) { return '<rect x="' + u + '" y="40.4" width="16.2" height="3.4" rx="1" fill="#A8745E"/>' + [1.8, 4.6, 7.6, 10.4, 13.6].map(function (d, j) { return '<circle cx="' + (u + d) + '" cy="' + (39.8 - j % 2 * .8) + '" r="1.9" fill="' + (j % 2 ? '#7E9C7C' : '#93B090') + '"/><circle cx="' + (u + d + .5) + '" cy="' + (38.6 - j % 2 * .8) + '" r=".9" fill="' + (j % 2 ? '#F6F1E8' : '#C77F78') + '"/>'; }).join(''); }).join('') + '<rect x="10" y="28" width="2.4" height="4" rx=".8" fill="#46536E"/><rect x="10.4" y="28.8" width="1.6" height="2.4" rx=".5" fill="#FFF0C4"/></g>';
    s += '<g transform="' + onV(x, y, U, H) + '">' + P.panes(-V + 3, V - 3, 2, 6.6, 13, g, 5, [.4, 0]) + P.panes(-V + 3, V - 3, 2, 26.4, 13, g, 5) + '</g>';
    s += box(x, y, -10.4, 10.4, -V - 5.6, -V - .6, 3, 5.6, { t: '#ECE8E1', l: '#CFC9BE', r: '#B3AC9E' }, { R: 1.4, f: .5 });
    s += box(x, y, 14, 22, 5, 11, H + 12, H + rise + 16, { t: '#C9B7A0', l: '#D3BFA6', r: '#A98F72' }, { R: 1, f: .4 }) + box(x, y, 12.8, 23.2, 3.8, 12.2, H + rise + 15, H + rise + 18, { t: '#B9A78F', l: '#C6B399', r: '#9C8468' }, { R: .8, f: 0 });
    s += P.gable(x, y, U, V, H, rise, { t: '#D08E7E', m: '#BF7867', d: '#8F5141' }, WL.r, { e: e, th: th, gable: '<g transform="' + onV(x, y, U, H + 15) + '"><circle cx="0" cy="5" r="4.6" fill="#fff" stroke="#A98F72" stroke-width=".7"/><circle cx="0" cy="5" r="3.4" fill="#A9C1DE"/><path d="M0,1.6 V8.4 M-3.4,5 H3.4" stroke="#fff" stroke-width=".9"/></g>' });
    // rows of tiles, each second one moved by half a tile
    for (i = 1; i < 8; i++) { q = i / 8; a = -V - e + (V + e) * q; b1 = zE + th + (rise + e * k) * q; l.push([-U - e + 1, a, b1, U + e - 1, a, b1]); }
    s += P.stroke(P.seg(x, y, l), '#8F5141', .8, .42); l = [];
    for (i = 0; i < 8; i++) for (var u = -U - e + 5 + (i % 2) * 4.4; u < U + e - 1; u += 8.8) { var f = function (t) { return [u, -V - e + (V + e) * t, zE + th + (rise + e * k) * t]; }, p1 = f((i + .08) / 8), p2 = f((i + .95) / 8); if (i < 7) l.push(p1.concat(p2)); }
    s += P.stroke(P.seg(x, y, l), '#8F5141', .6, .26) + P.stroke(P.seg(x, y, [[-U - e, -V - e - .6, zE + .6, U + e, -V - e - .6, zE + .6]]), '#7D8CA8', 2.8) + P.stroke(P.seg(x, y, [[-U - e, -V - e - .6, zE + 1.4, U + e, -V - e - .6, zE + 1.4]]), '#DDE4EE', 1.1);
    return s;
  };
  // a large hotel: seven floors, an awning over the door and a sign on its roof
  K.GrandHotel = function (x, y) {
    var U = 44, V = 26, H = 142, s = shadow(x, y, -U - 4, U + 4, -V - 4, V + 4) + box(x, y, -U - 4, U + 4, -V - 4, V + 4, 0, 3, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -U, U, -V, V, 3, H, WALL), g = '', w = '', i, j;
    for (j = 0; j < 6; j++) { for (i = 0; i < 6; i++) g += lit(-39 + i * 13.6, 8 + j * 18.4, 9, 11.4); for (i = 0; i < 3; i++) w += lit(-20 + i * 15, 8 + j * 18.4, 9.6, 11.4, '#B4C4DC'); }
    g += r(-38, 118, 22, 21, '#C3D3E8', { s: 1 }) + r(-11, 118, 22, 21, '#8A6F55', { s: 1 }) + line('M0,118 V139', '#EFE9DE', 1.4) + r(16, 118, 22, 21, '#C3D3E8', { s: 1 }); w += r(-20, 118, 40, 21, '#B4C4DC', { s: 1 });
    s += '<g transform="' + onU(x, y, -V, H) + '">' + g + '</g><g transform="' + onV(x, y, U, H) + '">' + w + '</g>' + box(x, y, -17, 17, -V - 13, -V, 27, 29.5, BLUE) + box(x, y, -U - 2, U + 2, -V - 2, V + 2, H, H + 4, { t: '#E3DDD2', l: '#D3C6B1', r: '#C0B199' });
    s += box(x, y, -24, 24, -3, 0, H + 6, H + 24, BLUE) + '<g transform="' + onU(x, y, -3, H + 24) + '"><text x="0" y="13.6" text-anchor="middle" style="font-family:Nunito,sans-serif;font-size:12.5px;font-weight:800;fill:#fff;letter-spacing:.6px">HOTEL</text></g>';
    return s;
  };
})();
