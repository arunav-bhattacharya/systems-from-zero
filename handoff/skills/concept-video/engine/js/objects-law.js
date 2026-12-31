/* iso-objects 5fa80bee1099: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The office of a lawyer with a secretary, and a horse with a cart, in the style of pro.js. PRO.K:
   LawFirm                        a wide room: law books, a wall clock, a certificate, a window, a rug
   LawyerDesk {who, pages, note}  a desk with a lamp and law books, the person sits behind it and looks to the left; note: a red note lies on it
   PhoneDesk {who, off, file, book, hold}   the desk of the secretary with a telephone (off: 1 the handset is up), a file and a call book
   DeskPhone {t, on}              a large telephone from the front; t: the text on its display, on: 1 the handset is up
   Letter {ok}                    an open letter with a bank sign; the place of the amount is empty
   HorseCart {who}                a horse with its harness, a cart, and a driver who holds the reins
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, shadow = P.shadow;
  var WOOD = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, DARK = { t: '#5A6884', l: '#46536E', r: '#36425C' };
  var line = function (d, c, w) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
  var edge = function (w) { return ' stroke="' + HL + '" stroke-opacity=".55" stroke-width="' + P.lw(w || 1) + '" stroke-linejoin="round"'; };
  var pt = function (a) { return n(a[0]) + ',' + n(a[1]); };
  // a sheet that lies flat at height z
  function flat(x, y, u, v, z, f, lines) {
    var q = function (a, b) { return Q(x, y, u + a, v + b, z); }, s = face([q(-7, -8), q(7, -8), q(7, 8), q(-7, 8)], f || '#fff', { w: .8 }), d = '', i;
    for (i = 0; i < (lines === undefined ? 3 : lines); i++) d += 'M' + pt(q(-4.6, 4.6 - i * 4)) + ' L' + pt(q(i === 2 ? 1 : 4.6, 4.6 - i * 4)) + ' ';
    return s + (d ? line(d, f ? '#fff' : '#A7B0C2', 1) : '');
  }
  K.LawFirm = function (x, y) {
    var U = 134, V = 78, H = 98, C = ['#6E86AB', '#A06353', '#8E9F66', '#84749B', '#47787B', '#C0AD95'], g, w, i, j, h, p = Q(x, y, -118, 58);
    g = r(-92, 14, 88, 84, '#C0AD95', { s: 1 });
    for (j = 0; j < 3; j++) { g += r(-89, 17 + j * 27, 82, 23, '#EFE7DB'); for (i = 0; i < 13; i++) if ((i + j * 5) % 11 !== 9) { h = 16 + (i * 7 + j) % 4; g += r(-87 + i * 6.1, 40 + j * 27 - h, 5.2, h, C[(Math.floor(i / 3) + j * 2) % 6], { s: 1, w: .5 }) + r(-87 + i * 6.1, 40 + j * 27 - h + 4, 5.2, 2, '#EFE7DB'); } }
    g += r(18, 24, 27, 21, '#fff', { s: 1 }) + r(21.6, 27.6, 19.8, 13.8, '#F4F1EB', { s: 1, w: .6 }) + line('M25,32 h13 M27,36 h9', '#A7B0C2', 1.3);
    g += '<circle cx="82" cy="34" r="13.4" fill="#fff"' + edge(1.2) + '/>' + line('M82,34 V25.4 M82,34 L88.4,37.6', '#2C4273', 1.8) + line('M82,22.6 v2 M82,43.4 v2 M70.6,34 h2 M91.4,34 h2', '#8793AC', 1.2);
    w = r(-50, 18, 84, 44, '#D6E2F0', { s: 1, rx: 1 }) + '<path d="M-49,61.5 V47 L-38,47 V39 H-28 V50 H-18 V35 H-7 V45 H6 V41 H17 V49 H33.5 V61.5 Z" fill="#BCD0DD"/><path d="M-22,18 V62 M6,18 V62" stroke="#F7F5F1" stroke-width="2"/>' + r(-52, 62, 88, 2.4, '#fff', { s: 1 });
    return P.room(x, y, U, V, H, T.olive, g, w, [-108, 8, -30, 50]) + P.plant(p[0], p[1]);
  };
  K.LawyerDesk = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -36, 36, -14, 18), p = Q(x, y, 2, 20), b = Q(x, y, 26, 6, 27.6);
    if (o.who) s += '<path d="M' + n(p[0] - 11) + ',' + n(p[1] - 24) + ' v-24 q0,-14 11,-14 q12,0 12,14 v24 Z" fill="#4A5874"/>' + K.Figure(p[0], p[1] + 9, Object.assign({ sit: 1, flip: 1, pose: 'type' }, o.who));
    s += box(x, y, -31, 31, -9, 11, 0, 25, WOOD) + '<g transform="' + onU(x, y, -9, 25) + '"><path d="M-10,3 V24 M10,3 V24" stroke="' + HL + '" stroke-opacity=".3" stroke-width="' + P.lw(.8) + '"/></g>' + box(x, y, -35, 35, -13, 14, 25, 27.6, OAK);
    s += box(b[0], b[1], -4.4, 4.4, -4, 4, 0, 3.4, { t: '#6E86AB', l: '#F7F5F1', r: '#DAD6CE' }) + box(b[0], b[1], -3.8, 4, -3.6, 3.8, 3.4, 6.6, { t: '#A06353', l: '#F7F5F1', r: '#DAD6CE' });
    if (o.pages) s += flat(x, y, -16, 0, 27.8);
    if (o.note) s += flat(x, y, 4, -1, 27.9, '#C07F6E', 2);
    return s;
  };
  // the telephone on a desk: a base with a small display, and the handset (up: gone)
  function tele(x, y, up) {
    var s = box(x, y, -6, 6, -5, 5, 0, 3.4, DARK, { w: .8 }), a = function (u, v) { return Q(x, y, u, v, 3.5); };
    s += face([a(1, -3.4), a(4.6, -3.4), a(4.6, 3.6), a(1, 3.6)], '#C9D9EA', { w: .5 });
    return s + (up ? '' : line('M' + pt(Q(x, y, -3, -4.6, 6)) + ' L' + pt(Q(x, y, -3, 4.6, 6)), '#1F2A44', 3.6));
  }
  K.PhoneDesk = function (x, y, o) {
    o = o || {}; var p = Q(x, y, 4, 20), t = Q(x, y, 23, 1, 27.6), b = Q(x, y, 7, -2, 27.6), f = Q(x, y, -17, 1, 27.6), s = shadow(x, y, -40, 40, -14, 17), L;
    if (o.who) s += '<path d="M' + n(p[0] - 10) + ',' + n(p[1] - 24) + ' v-18 q0,-10 10,-10 q11,0 11,10 v18 Z" fill="#8792A8"/>' + K.Figure(p[0], p[1] + 9, Object.assign({ sit: 1, flip: 1, pose: o.off ? 'phone' : 'type' }, o.who));
    s += box(x, y, -35, 35, -9, 11, 0, 25, { t: OAK.t, l: '#F4F1EB', r: '#DDD8CF' }) + '<g transform="' + onU(x, y, -9, 25) + '">' + r(-35, 0, 70, 4.6, T.olive.m) + line('M12,6 V24', 'rgba(70,83,110,.3)', .9) + '</g>' + box(x, y, -39, 39, -13, 14, 25, 27.6, OAK);
    if (o.file !== 0) { L = function (u0, u1, c) { return face([Q(f[0], f[1], u0, -9, .4), Q(f[0], f[1], u1, -9, .4), Q(f[0], f[1], u1, 9, .4), Q(f[0], f[1], u0, 9, .4)], c, { w: .8 }); }; s += L(-12, 12, '#8DA3C4') + L(-10.6, -.6, '#fff') + L(.6, 10.6, '#fff') + line([0, 1, 2].map(function (i) { return 'M' + pt(Q(f[0], f[1], -8.6 + i * 3, 6, .6)) + ' L' + pt(Q(f[0], f[1], -8.6 + i * 3, -4 + i * 3, .6)) + ' M' + pt(Q(f[0], f[1], 2.6 + i * 3, 6, .6)) + ' L' + pt(Q(f[0], f[1], 2.6 + i * 3, i * 2 - 5, .6)); }).join(' '), '#A7B0C2', 1); }
    if (o.book) s += box(b[0], b[1], -5, 5, -7, 7, 0, 2, { t: '#93AB90', l: '#F7F5F1', r: '#DAD6CE' }, { w: .8 }) + face([Q(b[0], b[1], -2.6, -3, 2.1), Q(b[0], b[1], 2.6, -3, 2.1), Q(b[0], b[1], 2.6, 3, 2.1), Q(b[0], b[1], -2.6, 3, 2.1)], '#fff', { w: .6 });
    if (o.off && o.who) s += line('M' + n(p[0] - 14) + ',' + n(p[1] - 42) + ' q-6,16 4,20 T' + pt([t[0] - 6, t[1] - 3]), '#46536E', 1.1);
    return s + tele(t[0], t[1], o.off);
  };
  // from the front: (x, y) is the middle of its lower edge; 150 wide, 128 high
  K.DeskPhone = function (x, y, o) {
    o = o || {}; var s = '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="0" cy="1" rx="84" ry="7" fill="#1F2A44" opacity=".08"/>', i, H = '<path d="M-11,-54 h22 q5,0 5,5 v11 q0,4 -4,4 h-4 q-3,0 -3,3 v0 0 q-1,30 0,60 v0 q0,3 3,3 h4 q4,0 4,4 v11 q0,5 -5,5 h-22 q-5,0 -5,-5 v-92 q0,-9 5,-9 Z" fill="#46536E"' + edge(1.3) + '/>';
    s += '<path d="M-72,-112 q0,-8 8,-8 h128 q8,0 8,8 l6,104 q0,8 -8,8 h-140 q-8,0 -8,-8 Z" fill="#6E7C97"' + edge(1.3) + '/><path d="M-72,-112 q0,-8 8,-8 h128 q8,0 8,8 v4 h-144 Z" fill="#8792A8"/>';
    s += o.on ? r(-62, -100, 28, 86, '#5A6884', { s: 1, rx: 6 }) + line('M-56,-14 q-22,26 -46,10 q-22,-16 -10,-44', '#46536E', 3) + '<g transform="translate(-112 -92) rotate(-14)">' + H + '</g>' : '<g transform="translate(-48 -57)">' + H + '</g>';
    s += r(-16, -106, 80, 40, '#EAF1F7', { s: 1, rx: 4 }) + '<text x="24" y="-78" text-anchor="middle" style="font-size:22px;font-weight:650;fill:#1F2A44">' + (o.t || '') + '</text>';
    for (i = 0; i < 12; i++) s += r(-14 + (i % 3) * 27, -58 + Math.floor(i / 3) * 13.4, 22, 9.4, '#F4F6FA', { s: 1, w: .7, rx: 2.4 });
    return s + '</g>';
  };
  // an open letter from the front: (x, y) is the middle of its lower edge; 128 wide, 166 high
  K.Letter = function (x, y, o) {
    o = o || {}; return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><rect x="-64" y="-166" width="128" height="166" rx="7" fill="#fff"' + edge(1.3) + '/><path d="M-63,-111 H63 M-63,-55 H63" fill="none" stroke="#DDE3EC" stroke-width="1.4"/><path d="M-48,-142 h24 l-12,-10 Z M-47,-139 v9 M-41,-139 v9 M-31,-139 v9 M-25,-139 v9 M-49,-128 h26" fill="#8DA3C4" stroke="#46536E" stroke-width="1.6" stroke-linejoin="round"/>' + line('M-10,-144 h52 M-10,-134 h34', '#C3CAD8', 3) + line('M-48,-84 h88 M-48,-72 h70', '#C3CAD8', 3) + '</g>';
  };
  // a horse from the side with its straps, and a cart with a driver; (x, y) is the ground under the belly of the horse
  K.HorseCart = function (x, y, o) {
    o = o || {}; var BR = '#B98A67', BD = '#97704F', MN = '#4A3325', ST = '#2C4273', s = '<g transform="translate(' + n(x) + ' ' + n(y) + ')">', leg = function (d, c, w) { return line(d, c, w); }, hoof = function (hx) { return '<path d="M' + (hx - 4) + ',-6 h8 l2,6 h-11 Z" fill="#3A2E28"/>'; }, i;
    var wheel = function (cx, c) { var q = '<circle cx="' + cx + '" cy="-25" r="24" fill="none" stroke="' + c + '" stroke-width="4"/>'; for (i = 0; i < 8; i++) q += '<path d="M' + cx + ',-25 l' + n(22 * Math.cos(i * Math.PI / 4)) + ',' + n(22 * Math.sin(i * Math.PI / 4)) + '" stroke="' + c + '" stroke-width="2"/>'; return q + '<circle cx="' + cx + '" cy="-25" r="4" fill="' + c + '"/>'; };
    s += '<ellipse cx="0" cy="1" rx="62" ry="6" fill="#1F2A44" opacity=".08"/><ellipse cx="-146" cy="1" rx="58" ry="6" fill="#1F2A44" opacity=".08"/>';
    // far legs, tail
    s += leg('M29,-52 L31,-30 L30,-5', BD, 7) + hoof(31) + leg('M-31,-56 L-28,-42 L-33,-28 L-30,-5', BD, 7) + hoof(-29) + '<path d="M-49,-82 C-62,-80 -62,-58 -58,-38 C-54,-44 -50,-58 -46,-72 Z" fill="' + MN + '"/>';
    // body, neck and head
    s += '<path d="M46,-79 C50,-66 48,-56 40,-52 C26,-45 -10,-45 -26,-49 C-41,-49 -51,-58 -51,-72 C-51,-87 -38,-91 -24,-89 C-8,-85 10,-85 22,-90 C32,-96 40,-108 46,-121 L48,-129 L53,-121 C60,-118 67,-109 75,-101 C79,-96 77,-90 71,-90 C65,-90 60,-94 56,-97 C52,-92 49,-86 46,-79 Z" fill="' + BR + '"' + edge(1.2) + '/>';
    s += '<path d="M46,-122 C38,-108 30,-97 20,-91 C28,-92 38,-98 44,-107 C48,-113 50,-118 50,-121 Z" fill="' + MN + '"/><circle cx="59" cy="-108" r="1.7" fill="#20283A"/><path d="M71,-95 q3,0 4,-2" stroke="#6B4A35" stroke-width="1.2" fill="none"/>';
    // near legs
    s += leg('M38,-54 L39,-30 L37,-5', BR, 8) + hoof(38) + '<path d="M-49,-68 C-48,-54 -42,-46 -36,-42 L-27,-46 L-22,-60 Z" fill="' + BR + '"/>' + leg('M-38,-50 L-43,-28 L-39,-5', BR, 8) + hoof(-38);
    // the harness: collar, saddle strap, long strap to the cart, reins
    s += '<g class="straps">' + line('M22,-91 C34,-86 44,-74 44,-58', ST, 6) + line('M0,-86.5 C3,-74 3,-58 0,-46', ST, 3.6) + line('M42,-68 L-52,-64 L-106,-52', ST, 3.4) + line('M-38,-90 C-44,-80 -46,-72 -50,-64', ST, 2.4) + line('M50,-122 L57,-97 M57,-97 L69,-93 M54,-104 L66,-101', ST, 2) + line('M66,-94 C44,-92 20,-94 0,-88 C-30,-86 -70,-78 -112,-67', ST, 1.8) + '</g>';
    // the cart and its driver
    s += wheel(-138, '#C0AD95') + '<path d="M-187,-75 h80 q3.4,0 4.6,3 l7.6,19 q1,2.6 -1,4.6 l-4.6,4.8 q-1.8,1.8 -4.4,1.8 h-87 q-4,0 -4,-4 v-16 q0,-2 1.4,-3.6 l4.4,-6.8 q1.2,-2.8 3,-2.8 Z" fill="' + OAK.r + '"' + edge(1.6) + '/><path d="M-188,-74 h80 q3,0 1.4,2.4 l-3.8,5.4 h-84 l3,-6 q1,-1.8 3.4,-1.8 Z" fill="' + OAK.t + '"/>';
    s += '<g transform="translate(-126 -26)">' + K.Figure(0, 0, Object.assign({ sit: 1, pose: 'type', top: '#8A7A5E', topD: '#716349', hair: '#5A4636' }, o.who)) + '</g>' + '<path d="M-192,-66 h77 q3,0 4,2.6 l6,17 q1.4,4.4 -3,4.4 h-84 q-4,0 -4,-4 v-16 q0,-4 4,-4 Z" fill="' + OAK.l + '"/>' + line('M-193,-54 h80', '#C0AD95', 1.4) + wheel(-150, '#8A6F55');
    return s + '</g>';
  };
})();
