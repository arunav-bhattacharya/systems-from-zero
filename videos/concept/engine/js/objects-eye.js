/* Thin-line objects: an optician: the street, the shop, the test room, a bus stop.
   PRO.K: EyeRoom, EyeSeat, Optician, EyeShop, StopStreet, StopPole. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow, lw = P.lw;
  var line = function (d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' opacity="' + o + '"' : '') + '/>'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var STEEL = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' }, WHITE = { t: '#FFFFFF', l: '#F1F2F6', r: '#DDE1E9' };
  var tiny = function (x, y, c, z) { z = z || 1; return g('translate(' + x + ' ' + y + ') scale(' + z + ')', '<circle cx="-5" cy="0" r="4" fill="#EEF3FA" stroke="' + c + '" stroke-width="1.5"/><circle cx="5" cy="0" r="4" fill="#EEF3FA" stroke="' + c + '" stroke-width="1.5"/>' + line('M-1.4,-1 Q0,-2.4 1.4,-1', c, 1.3)); };

  // the room of the optician: letters on the back wall, a shelf with frames, a low cabinet with a box of lenses, a window
  K.EyeRoom = function (x, y) {
    var U = 104, V = 66, H = 92, b, w, s, i, j, p, ct = ['#47787B', '#3A4F7E', '#A06353', '#72824E'];
    b = r(38, 10, 42, 54, '#FFFFFF', { s: 1, rx: 1.5 }) + r(38, 10, 42, 3, '#8DA3C4') + line('M54,18 V31 M54,18 H64 M54,24.5 H62.4 M54,31 H64', '#1F2A44', 2.8) + line('M48,36 V44.4 M54.4,36 V44.4 M48,40.2 H54.4 M62,36 H70 M66,36 V44.4', '#1F2A44', 1.9) + line('M45,49.6 V56 H49 M56.4,49.6 V56 M56.4,49.6 H61 M56.4,52.8 H60 M68,56 V49.6 L73,56 V49.6', '#1F2A44', 1.4);
    for (j = 0; j < 2; j++) { b += r(-92, 31 + j * 19, 74, 2.4, '#C0AD95', { s: 1, w: .7 }); for (i = 0; i < 4; i++) b += tiny(-82 + i * 18, 25 + j * 19, ct[(i + j) % 4], .82); }
    w = r(-44, 16, 70, 40, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-43,55.5 V44 L-34,44 V37 H-25 V46 H-16 V34 H-6 V42 H5 V38 H15 V46 H25.5 V55.5 Z" fill="#BCD0DD"/><path d="M-20,16 V56 M3,16 V56" stroke="#F7F5F1" stroke-width="2"/>' + r(-46, 56, 74, 2.4, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, T.blue, b, w, [-70, 60, -40, 26]);
    // the cabinet with the box of lenses
    s += box(x, y, -90, -34, 44, 61, 0, 26, { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }) + g(onU(x, y, 44, 26), r(-86, 4, 23, 18, '#EFE7DB', { s: 1, w: .7 }) + r(-60, 4, 23, 18, '#EFE7DB', { s: 1, w: .7 }) + line('M-77,13 h5 M-51,13 h5', '#8A7458', 1.6)) + box(x, y, -92, -32, 42, 62, 26, 28.5, OAK);
    s += box(x, y, -84, -46, 45, 58, 28.5, 32, { t: '#3F4B66', l: '#36425C', r: '#2B3650' });
    for (j = 0; j < 2; j++) for (i = 0; i < 5; i++) { p = Q(x, y, -80 + i * 7.4, 48 + j * 6, 32.4); s += '<ellipse cx="' + n(p[0]) + '" cy="' + n(p[1]) + '" rx="3.4" ry="2" fill="#D6E2F0" stroke="#fff" stroke-width=".6"/>'; }
    return s;
  };

  // the chair of the eye test with a person who looks to the right. frame: 1 the empty test frame, 2 with a lens; glasses: 1 her own glasses
  K.EyeSeat = function (x, y, o) {
    o = o || {}; var w = Object.assign({ sit: 1, pose: 'stand' }, o.who), pants = w.pants || '#36425C', pd = w.pantsD || '#2B3650', c = T.navy, f, s;
    s = shadow(x, y, -17, 17, -15, 15) + box(x, y, -10, 10, -9, 9, 0, 3, STEEL) + box(x, y, -3, 3, -3, 3, 3, 13, STEEL) + box(x, y, -16, 15, -12, 12, 13, 18, { t: '#C9D3E6', l: '#8DA3C4', r: '#6E86AB' });
    s += box(x, y, -19, -15, -11, 11, 18, 58, { t: '#C9D3E6', l: '#8DA3C4', r: '#A9BAD4' }) + box(x, y, -21, -15, -7, 7, 58, 68, { t: '#C9D3E6', l: '#8DA3C4', r: '#A9BAD4' });
    f = line('M-3,-24 L13,-20 L13.8,-1', pd, 6.6) + '<path d="M10.8,-1.4 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/>' + g('translate(-1 13)', K.Figure(0, 0, w) + (o.frame ? '<circle cx="5.4" cy="-72" r="3.7" fill="' + (o.frame > 1 ? '#C9DAF0' : '#fff') + '" fill-opacity="' + (o.frame > 1 ? .85 : .25) + '" stroke="#1F2A44" stroke-width="1.5"/>' + line('M1.8,-72.4 L-3,-73.4 M5.4,-75.8 v-2.2', '#1F2A44', 1.4) : '') + (o.glasses ? '<circle cx="5" cy="-72" r="2.7" fill="#fff" fill-opacity=".45" stroke="#2F5F62" stroke-width="1.3"/>' + line('M2.4,-72.4 L-2.6,-73.2', '#2F5F62', 1.3) : ''));
    f += line('M1,-22 L17,-17 L17.8,2', pants, 6.8) + '<path d="M14.8,1.6 h5.6 q4.4,.8 4.4,3.2 h-10 Z" fill="#20283A"/>';
    return s + g('translate(' + n(x - 3) + ' ' + n(y - 3) + ')', f);
  };
  // the optician: a worker with a white coat; lens: 1 a lens with a handle in the hand
  K.Optician = function (x, y, o) {
    o = o || {}; var m = o.flip ? -1 : 1;
    return K.Figure(x, y, { pose: o.lens ? 'phone0' : 'stand', coat: 1, top: '#93AB90', topD: '#DDE1E9', hair: '#A9ADB8', skin: '#8A5F47', skinD: '#744D38', pants: '#5B5348', pantsD: '#4A443B', flip: o.flip }) + (o.lens ? g('translate(' + n(x) + ' ' + n(y) + ') scale(' + m + ' 1)', line('M6.4,-56.5 L12,-52 L18,-61', '#8792A8', 6) + line('M6.4,-56.5 L12,-52 L18,-61', '#FFFFFF', 5) + '<circle cx="18.4" cy="-62" r="2.5" fill="#8A5F47"/>' + line('M19.4,-63.6 L21,-66.4', '#1F2A44', 1.4) + '<circle cx="23" cy="-70" r="4.2" fill="#D6E2F0" fill-opacity=".9" stroke="#3A4F7E" stroke-width="1.2"/>') : '');
  };
  // the shop of the optician: a wide window with frames and a sign with glasses
  K.EyeShop = function (x, y) {
    var U = 40, V = 26, H = 46, s = shadow(x, y, -U - 3, U + 3, -V - 3, V + 3), a = '', b = '', c = T.blue, i;
    s += box(x, y, -U - 3, U + 3, -V - 3, V + 3, 0, 2.5, { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }) + box(x, y, -U, U, -V, V, 2.5, H, P.W);
    a = P.glass(-U + 5, 10, 46, 22, c.g) + r(U - 24, 10, 17, 33.5, '#3A4F7E', { s: 1 }) + P.glass(U - 21.5, 13, 12, 18, c.g); for (i = 0; i < 3; i++) a += tiny(-U + 13 + i * 15, 26, ['#47787B', '#3A4F7E', '#A06353'][i], .72);
    b = P.glass(-V + 7, 11, 15, 18, c.g) + P.glass(6, 11, 15, 18, c.g);
    s += g(onU(x, y, -V, H), a) + g(onV(x, y, U, H), b) + box(x, y, -U - 2, U + 2, -V - 2, V + 2, H, H + 5, { t: c.t, l: c.m, r: c.d });
    return s + box(x, y, -26, 26, -V + 2, -V + 5, H + 5, H + 27, { t: '#C9D3E6', l: '#2C4273', r: '#22345C' }) + g(onU(x, y, -V + 2, H + 27), g('translate(0 11.4) scale(1.7)', '<circle cx="-6" cy="0" r="4.4" fill="none" stroke="#fff" stroke-width="1.5"/><circle cx="6" cy="0" r="4.4" fill="none" stroke="#fff" stroke-width="1.5"/>' + line('M-1.8,-1 Q0,-2.6 1.8,-1', '#fff', 1.4)));
  };
  // a piece of street along u: a road at the back, a pavement at the front
  K.StopStreet = function (x, y) {
    var U = 176, s = shadow(x, y + 4, -U, U, -52, 52), i, a, b, d = '';
    s += box(x, y, -U, U, -52, 52, -5, 0, { t: '#DDE1E9', l: '#B9C1D0', r: '#A9B2C4' }) + box(x, y, -U, U, -52, -8, 0, 4, { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' });
    for (i = -160; i < 170; i += 44) { a = Q(x, y, i, 24); b = Q(x, y, i + 22, 24); d += 'M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]) + ' '; }
    return s + line(d, '#fff', 2.4);
  };
  K.StopPole = function (x, y) { return '<ellipse cx="' + (x + 2) + '" cy="' + (y + 1) + '" rx="8" ry="3.4" fill="#17233F" fill-opacity=".16"/>' + box(x, y, -1.3, 1.3, -1.3, 1.3, 0, 84, STEEL) + box(x, y, -11, 11, -1.6, 1.6, 84, 106, { t: '#C9D3E6', l: '#2C4273', r: '#22345C' }) + g(onU(x, y, -1.6, 106), r(-6.5, 3.6, 13, 11.4, '#fff', { rx: 2 }) + r(-4.7, 5.6, 9.4, 4.4, '#2C4273', { rx: .8 }) + '<circle cx="-3.6" cy="12.4" r="1.1" fill="#2C4273"/><circle cx="3.6" cy="12.4" r="1.1" fill="#2C4273"/>' + r(-5.4, 15, 2.6, 2.6, '#fff') + r(2.8, 15, 2.6, 2.6, '#fff')); };
})();
