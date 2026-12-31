/* A new flat before its owner gets the keys, in the style of pro.js. PRO.K:
   NewFlat                        a wide empty flat: bedroom wall with a window, a partition with a door opening, a kitchen with tiles, a socket and a gas boiler with its pipe
   FlatPart {p, s}                one thing of the flat at the same origin: p 'door' (s 'open'|'shut'), 'spot' (s 'wet'|'paint'|'back'|'open'|'dry'), 'tile' (broken), 'socket' (loose), 'gas' (for a highlight)
   Inspector {flip}, Builder {flip, tool}   tool: 'box' | 'roller' | nothing
   BigWall {s}                    the bedroom wall from the front, 460 x 300: s 'wet' | 'paint' | 'back' | 'open' | 'dry'
   GasForm {ok}                   the form of the gas company, ok: 1 signed; Keys   a ring with two keys
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, W = P.W, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var U = 134, V = 78, H = 98, SLATE = { t: '#D5DFEE', l: '#8DA3C4', r: '#6E86AB' }, WALL = { t: '#DDE4E6', l: '#E9EEEF', r: '#F1F2EF' };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  var g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  // a damp spot around (x, y), about 40 wide
  function blob(x, y, k, o) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')" opacity="' + (o || 1) + '"><path d="M-20,2 Q-23,-11 -11,-13 Q-6,-20 4,-16 Q15,-18 18,-8 Q24,1 16,9 Q14,18 3,15 Q-8,20 -13,12 Q-20,11 -20,2 Z" fill="#B4C0C9"/><path d="M-14,1 Q-15,-8 -6,-9 Q0,-13 6,-9 Q13,-8 13,0 Q12,9 3,9 Q-6,12 -10,7 Q-14,6 -14,1 Z" fill="#98A8B4"/><path d="M-6,1 Q-6,-5 1,-5 Q8,-4 7,2 Q3,6 -2,5 Q-6,5 -6,1 Z" fill="#8193A1"/></g>'; }
  // the hole in the wall with the bricks and the pipe behind it, about 46 wide
  function hole(x, y, k, dry) {
    var s = '<path id="hp" d="M-23,-14 L-16,-19 L-7,-16 L2,-20 L12,-17 L21,-18 L24,-8 L21,1 L24,11 L17,18 L7,16 L-2,20 L-12,17 L-22,18 L-24,8 L-21,-2 Z" fill="#C7A093" stroke="#7E6157" stroke-width="1"/>', i, j;
    s += '<path d="M-21,-8 H22 M-22,2 H22 M-22,11 H22 M-10,-16 V-8 M8,-17 V-8 M-1,-8 V2 M15,-8 V2 M-12,2 V11 M6,2 V11" stroke="#E9DAD3" stroke-width="1.3" fill="none"/>';
    s += '<path d="M-21,-3 H22" stroke="#6E86AB" stroke-width="7"/><path d="M-21,-4.6 H22" stroke="#C3D3E8" stroke-width="1.6"/><rect x="-4" y="-8" width="8" height="10" rx="1.4" fill="#8DA3C4" stroke="#4A5E80" stroke-width=".9"/>';
    if (!dry) for (i = 0; i < 3; i++) s += '<path d="M' + (1 + i * 3.4 - 3.4) + ',' + (4 + i % 2 * 5) + ' q-2.2,3.6 0,4.6 q2.2,-1 0,-4.6 Z" fill="#3E76B8"/>';
    return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + s + '</g>';
  }
  function spot(x, y, k, s) {
    var pt = '<path d="M' + n(x - 30 * k) + ',' + n(y - 24 * k) + ' H' + n(x + 28 * k) + ' l' + n(3 * k) + ',' + n(6 * k) + ' l' + n(-2 * k) + ',' + n(9 * k) + ' l' + n(3 * k) + ',' + n(12 * k) + ' l' + n(-2 * k) + ',' + n(20 * k) + ' H' + n(x - 29 * k) + ' l' + n(-3 * k) + ',' + n(-9 * k) + ' l' + n(2 * k) + ',' + n(-12 * k) + ' l' + n(-2 * k) + ',' + n(-14 * k) + ' Z" fill="#FBFCFB" stroke="#C3CDD2" stroke-width="' + P.lw(.7) + '"/>';
    if (s === 'wet') return blob(x, y, k);
    if (s === 'paint') return pt;
    if (s === 'back') return pt + blob(x, y, k * .92, .72);
    if (s === 'open' || s === 'dry') return hole(x, y, k, s === 'dry');
    return '';
  }

  K.NewFlat = function (x, y) {
    var i, w = '', b = '', s;
    // the kitchen on the back wall: tiles, a boiler with its gas pipe, a socket
    for (i = 0; i < 16; i++) b += r(34 + (i % 8) * 9, 40 + (i > 7 ? 12 : 0), 9, 12, i % 3 === 1 ? '#D5E3E3' : '#E3ECEC', { s: 1, w: .6, o: .4 });
    b += line('M120,54 V97', '#A06353', 4) + line('M118.8,54 V97', '#D9A698', 1) + r(110, 22, 20, 33, '#F7F8F7', { s: 1, rx: 2 }) + r(114, 45, 12, 5, '#C9D3E6', { rx: 1 }) + '<circle cx="120" cy="74" r="4" fill="#C07F6E"' + edge(.8) + '/>' + line('M116,74 h8', '#fff', 1.6);
    b += r(8, 56, 10, 10, '#FFFFFF', { s: 1, rx: 1.6 }) + '<circle cx="11.4" cy="61" r="1" fill="#46536E"/><circle cx="14.6" cy="61" r="1" fill="#46536E"/>';
    // the bedroom wall: a window
    w += P.glass(26, 18, 34, 42, '#D5E4F0') + line('M43,18 V60 M26,39 H60', '#fff', 1.8) + r(24, 60, 38, 3, '#fff', { s: 1 });
    s = P.room(x, y, U, V, H, T.navy, b, w, null);
    // the partition with its door opening, from back to front
    s += box(x, y, -22, -18, 34, V, 0, H, WALL) + box(x, y, -22, -18, 6, 34, 74, H, WALL) + box(x, y, -22, -18, -6, 6, 0, H, WALL);
    // the kitchen unit
    s += box(x, y, 34, 106, 52, 78, 0, 32, W) + box(x, y, 33, 107, 50, 78, 32, 35, OAK) + g(onU(x, y, 52, 32), [0, 1, 2, 3].map(function (q) { return r(34 + q * 18, 0, 18, 32, '#F4F5F3', { s: 1, w: .6 }) + line('M' + (48 + q * 18) + ',5 v6', '#8793AC', 1.4); }).join(''));
    s += face([Q(x, y, 74, 56, 35.4), Q(x, y, 98, 56, 35.4), Q(x, y, 98, 72, 35.4), Q(x, y, 74, 72, 35.4)], '#46536E');
    return s;
  };
  K.FlatPart = function (x, y, o) {
    var p = o.p, a, b, i;
    if (p === 'spot') return g(onV(x, y, -U, H), spot(-34, 52, o.k || .92, o.s));
    if (p === 'door') {
      if (o.s === 'shut') return face([Q(x, y, -18, 6, 74), Q(x, y, -18, 34, 74), Q(x, y, -18, 34), Q(x, y, -18, 6)], '#D6C5AF') + g(onV(x, y, -18, 74), r(10, 7, 20, 26, '#E0D2BF', { s: 1, w: .6 }) + r(10, 40, 20, 26, '#E0D2BF', { s: 1, w: .6 }) + '<circle cx="9" cy="38" r="1.7" fill="#46536E"/>');
      a = [-18, 34]; b = [6, 24]; return face([Q(x, y, a[0], a[1], 74), Q(x, y, b[0], b[1], 74), Q(x, y, b[0], b[1]), Q(x, y, a[0], a[1])], '#D6C5AF') + '<circle cx="' + n(Q(x, y, 3, 25, 36)[0]) + '" cy="' + n(Q(x, y, 3, 25, 36)[1]) + '" r="1.7" fill="#46536E"/>';
    }
    if (p === 'tile') return g(onU(x, y, V, H), r(61, 40, 9, 12, '#F4F1EB', { s: 1, w: .8 }) + line('M61.6,41 L65.4,46 L63,48 L68,51.6 M65.4,46 L69.6,42.6', '#A06353', 1.2));
    if (p === 'socket') return g(onU(x, y, V, H), r(8, 56, 10, 10, '#5A6884') + line('M11,60 q-3,5 1,9 M15,60 q3,5 -1,10', '#A06353', 1.1) + '<g transform="rotate(24 14 68)">' + r(9, 66, 10, 10, '#FFFFFF', { s: 1, rx: 1.6 }) + '<circle cx="12.4" cy="71" r="1" fill="#46536E"/><circle cx="15.6" cy="71" r="1" fill="#46536E"/></g>');
    return '';
  };
  var INS = { top: '#4F8587', topD: '#3F6E70', pants: '#46536E', pantsD: '#36425C', hair: '#6B4A35', long: 1 }, BLD = { top: '#C9B7A0', topD: '#B09C84', pants: '#5A6884', pantsD: '#46536E', hair: '#2F2A2A', skin: '#8F6750', skinD: '#7C5743' };
  K.Inspector = function (x, y, o) {
    var m = o.flip ? -1 : 1;
    return K.Figure(x, y, Object.assign({}, INS, { pose: 'hold', flip: o.flip })) + '<g transform="translate(' + x + ' ' + y + ') scale(' + m + ' 1)"><g transform="rotate(-10 18 -60)"><rect x="12" y="-71" width="14" height="18" rx="1.6" fill="#B49A7C"' + edge(.8) + '/><rect x="13.6" y="-68.6" width="10.8" height="14.4" fill="#fff"/><path d="M15.4,-65 h7 M15.4,-62 h7 M15.4,-59 h5" stroke="#8793AC" stroke-width="1"/><rect x="16.4" y="-72.4" width="5.2" height="3" rx="1" fill="#46536E"/></g><circle cx="14" cy="-58.6" r="2.4" fill="#C99B7C"/></g>';
  };
  K.Builder = function (x, y, o) {
    var m = o.flip ? -1 : 1, s = K.Figure(x, y, Object.assign({}, BLD, { pose: o.tool === 'roller' ? 'raise' : o.tool === 'box' ? 'stand' : 'hold', flip: o.flip }));
    s += '<g transform="translate(' + x + ' ' + y + ') scale(' + m + ' 1)"><path d="M-6.4,-74.6 Q-6,-83.4 1.8,-83 Q8.6,-82.6 8.8,-75.6 L13.6,-74.6 L13.4,-73 L-6.2,-73.6 Z" fill="#3A4F7E"/><path d="M-3.6,-56 V-37 M5.6,-56 V-37" stroke="#5A6884" stroke-width="2.6"/><path d="M-4.8,-49 H6.8 V-36.6 H-4.8 Z" fill="#5A6884"/>';
    if (o.tool === 'roller') s += line('M14.6,-80 V-92 H21 V-97', '#46536E', 1.8) + '<rect x="12" y="-103" width="19" height="7" rx="3" fill="#FBFCFB"' + edge(.9) + '/>';
    if (o.tool === 'box') s += '<rect x="2.4" y="-34" width="21" height="13" rx="1.6" fill="#C07F6E"' + edge(.8) + '/><path d="M8,-34 v-4 h10 v4 M2.4,-28.6 h21" fill="none" stroke="#7E4C40" stroke-width="1.4"/>';
    return s + '</g>';
  };
  K.BigWall = function (x, y, o) {
    var s = r(0, 0, 460, 300, '#E4ECEF', { s: 1, o: .35, rx: 6 }) + '<path d="M0,268 H460 V294 a6,6 0 0 1 -6,6 H6 a6,6 0 0 1 -6,-6 Z" fill="#E4D9CA"/>' + r(0, 256, 460, 12, '#FFFFFF', { s: 1, o: .35, w: .8 });
    s += P.glass(24, 40, 92, 110, '#D5E4F0') + line('M70,40 V150 M24,95 H116', '#fff', 4) + r(18, 150, 104, 8, '#fff', { s: 1, o: .4 });
    return '<g transform="translate(' + x + ' ' + y + ')">' + s + spot(212, 136, 2.5, o.s) + '</g>';
  };
  K.GasForm = function (x, y, o) {
    return '<g transform="translate(' + x + ' ' + y + ')">' + r(0, 0, 118, 150, '#FFFFFF', { s: 1, o: .45, rx: 4 }) + '<path d="M59,14 q-13,14 -7,24 q7,8 14,0 q5,-7 -1,-13 q-1,5 -4,5 q-3,-6 -2,-16 Z" fill="#8DA3C4" stroke="#4A5E80" stroke-width="1.4"/>' + line('M18,60 H100 M18,72 H100 M18,84 H76', '#A7B0C2', 2.4) + line('M18,126 H100', '#5A6884', 1.6) + (o.ok ? '<path d="M24,122 q6,-22 12,-6 q3,10 8,-4 q4,-10 7,2 q3,8 9,-2 q5,-8 8,1 q3,6 10,-3" fill="none" stroke="#2C4273" stroke-width="2.6" stroke-linecap="round"/>' : '') + '</g>';
  };
  K.Keys = function (x, y) {
    var key = function (a, c) { return '<g transform="rotate(' + a + ')"><circle cx="0" cy="16" r="7" fill="none" stroke="' + c + '" stroke-width="4"/><path d="M0,23 V46 M0,38 h6 M0,45 h7" stroke="' + c + '" stroke-width="4" fill="none" stroke-linecap="round"/></g>'; };
    return '<g transform="translate(' + x + ' ' + y + ')"><circle r="10" fill="none" stroke="#46536E" stroke-width="2.6"/>' + key(24, '#8793AC') + key(-18, '#5A6884') + '</g>';
  };
})();
