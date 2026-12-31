/* iso-objects bcc792ea5afc: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The security check and the gate of an airport, in the style of pro.js. PRO.K:
   CheckHall {}                  an empty hall of an airport: a large window with an airplane, glass doors, a sign
   PassReader {ok, open, half}   a gate that reads a boarding pass: two low posts with a glass between them; ok: 1 = a green light, 2 = a red light; open: 1 = the glass is away; half: 'back' or 'front' draws one half, so that a person can go through
   SmallBag {}                   a small travel bag that lies on its side
   BagScanner {half}             a scanner for bags: a belt with a tunnel in the middle; half: 'back' or 'front' draws one half, so that a bag can go through
   SearchTable {open}            a table where an officer looks into a bag; open: 1 = an open bag with its things lies on it, 0 = the table alone
   GateHall {no}                 a gate of an airport: a large window with an airplane, a door, a board with the flights; no: the number of the gate
   GateDesk {}                   the desk at a gate, with an airplane on its front and a small screen
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var ln = function (d, c, w, o) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round"' + (o ? ' stroke-opacity="' + o + '"' : '') + '/>'; };
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); }, G = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; };
  var STEEL = { t: '#DDE4EE', l: '#BAC5D6', r: '#98A4B9' }, DARK = { t: '#7485A8', l: '#50628A', r: '#3A4A6E' }, RUB = '#46536E', BAG = { t: '#C9977F', l: '#B5806A', r: '#9C6A56' };
  var PLANE = 'M9.6,0 Q9.6,-1.5 7.4,-1.5 H3 L-1,-7.6 H-3.2 L-1.4,-1.5 H-5.6 L-7.4,-4 H-9 L-8,0 L-9,4 H-7.4 L-5.6,1.5 H-1.4 L-3.2,7.6 H-1 L3,1.5 H7.4 Q9.6,1.5 9.6,0 Z';
  // an airplane from the side, 100 long, behind a window; (x, y) its middle
  var liner = function (x, y, z) { return G('translate(' + x + ' ' + y + ') scale(' + z + ')', '<path d="M-46,-3 L-52,-24 H-43 L-31,-6 Z" fill="#8DA3C4" stroke="#6E86AB" stroke-width="1"/><path d="M-50,-4 Q-44,-9 -30,-9 H36 Q50,-8 52,1 Q50,8 36,8 H-22 Q-42,6 -50,-4 Z" fill="#fff" stroke="#8793AC" stroke-width="1.2"/><path d="M38,-7.4 Q46,-6 48.6,-2 H39 Z" fill="#5E7BA6"/>' + ln('M-26,-2 H30', '#8DA3C4', 3).replace('/>', ' stroke-dasharray=".1 6"/>') + '<path d="M-6,3 H12 L-8,17 H-17 Z" fill="#B9C6DA" stroke="#8793AC" stroke-width="1"/><rect x="-4" y="8" width="14" height="7" rx="3" fill="#8DA3C4" stroke="#6E86AB" stroke-width=".8"/>'); };
  var view = function (x, y, w, h, z) { var id = P.newId(); return '<clipPath id="' + id + '"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="2"/></clipPath><g clip-path="url(#' + id + ')"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" fill="#D9E6F3"/><rect x="' + x + '" y="' + (y + h * .74) + '" width="' + w + '" height="' + h * .26 + '" fill="#CBD0D6"/>' + liner(x + w * .52, y + h * .6, z) + '</g>' + ln('M' + (x + w / 3) + ',' + y + ' v' + h + ' M' + (x + 2 * w / 3) + ',' + y + ' v' + h, '#F7F5F1', 1.8) + '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="2" fill="none" stroke="#fff" stroke-width="2.6"/><rect x="' + (x - 1.4) + '" y="' + (y - 1.4) + '" width="' + (w + 2.8) + '" height="' + (h + 2.8) + '" rx="3" fill="none" stroke="#8F9CB4" stroke-width=".8"/>'; };
  // an empty hall of an airport: a large window with an airplane, glass doors, a sign
  K.CheckHall = function (x, y) {
    var g = view(-34, 14, 128, 40, .8), w = P.glassDoor(-26, 36, 46, 106, '#F7F5F1', '#A9C1DE') + pr(-20, 15, 34, 14, '#2C4273', 2) + G('translate(-3 22) scale(1)', '<path d="' + PLANE + '" fill="#fff"/>');
    return P.room(x, y, 118, 74, 106, T.blue, g, w, null);
  };
  // a gate that reads a boarding pass: two low posts with a glass between them; ok: 1 = a green light, 2 = a red light; open: 1 = the glass is away; half: 'back' or 'front' draws one half, so that a person can go through
  K.PassReader = function (x, y, o) {
    o = o || {}; var c = o.ok === 1 ? '#7FB489' : o.ok === 2 ? '#C07F6E' : '#8DA3C4', s = '';
    if (o.half !== 'front') s += P.shadow(x, y, -9, 9, -19, 19) + box(x, y, -8, 8, 13, 19, 0, 38, DARK) + (o.open ? '' : face([Q(x, y, 0, -12, 6), Q(x, y, 0, 12, 6), Q(x, y, 0, 12, 34), Q(x, y, 0, -12, 34)], '#CFE0EF', { s: 1 }).replace('/>', ' fill-opacity=".8"/>'));
    if (o.half !== 'back') s += box(x, y, -8, 8, -19, -13, 0, 38, DARK) + G(onU(x, y, -19, 38), pr(-5.4, 5, 10.8, 9, '#1F2A44', 1.6) + '<circle cx="0" cy="9.4" r="2.6" fill="' + c + '"/>' + r(-5.4, 18, 10.8, 3, '#C9D3E6', { rx: 1 })) + face([Q(x, y, -5.4, -17.6, 38.4), Q(x, y, 5.4, -17.6, 38.4), Q(x, y, 5.4, -14.4, 38.4), Q(x, y, -5.4, -14.4, 38.4)], c);
    return s;
  };
  var bag = function (x, y, z) { return box(x, y, -13, 13, -8, 8, z, z + 11, BAG, { R: 3 }) + G(onU(x, y, -8, z + 11), ln('M-8,3 V8.6 M0,3 V8.6 M8,3 V8.6', '#fff', 1.1, .6)) + ln('M' + Q(x, y, 13.4, -3, z + 6).map(n) + ' L' + Q(x, y, 16.4, -3, z + 6).map(n) + ' L' + Q(x, y, 16.4, 3, z + 6).map(n) + ' L' + Q(x, y, 13.4, 3, z + 6).map(n), '#6B4334', 1.8); };
  // a small travel bag that lies on its side
  K.SmallBag = function (x, y) { return P.shadow(x, y, -13, 13, -8, 8) + bag(x, y, 0); };
  // a scanner for bags: a belt with a tunnel in the middle; half: 'back' or 'front' draws one half, so that a bag can go through
  K.BagScanner = function (x, y, o) {
    o = o || {}; var s = '', L = 62, W = 14;
    if (o.half !== 'front') {
      s += P.shadow(x, y, -L, L, -W - 2, W + 2);
      [-54, 50].forEach(function (u) { s += box(x, y, u, u + 4, -10, 10, 0, 18, STEEL); });
      s += box(x, y, -L, L, -W, W, 18, 24, STEEL) + face([Q(x, y, -L + 3, -10, 24.3), Q(x, y, L - 3, -10, 24.3), Q(x, y, L - 3, 10, 24.3), Q(x, y, -L + 3, 10, 24.3)], RUB);
      s += face([Q(x, y, -21, -11, 24.4), Q(x, y, -21, 11, 24.4), Q(x, y, -21, 11, 43), Q(x, y, -21, -11, 43)], '#2A3550');
    }
    if (o.half !== 'back') {
      s += box(x, y, -20, 22, -W - 3, W + 3, 0, 56, { t: '#EEF1F6', l: '#D3DBE7', r: '#A9B5C9' }, { R: 5 });
      s += G(onU(x, y, -W - 3, 56), pr(-14, 8, 30, 12, '#5A6E9A', 2) + ln('M-9,14 h20', '#DCE5F4', 1.8) + '<circle cx="-11" cy="29" r="2" fill="#7FB489"/>') + G(onV(x, y, 22, 56), r(-11, 13, 22, 19.4, '#2A3550', { rx: 1 }) + [-7, -2.4, 2.4, 7].map(function (a) { return ln('M' + a + ',13.6 v17', '#5A6884', 2.6); }).join(''));
    }
    return s;
  };
  // a table where an officer looks into a bag; open: 1 = an open bag with its things lies on it, 0 = the table alone
  K.SearchTable = function (x, y, o) {
    o = o || {}; var s = P.shadow(x, y, -26, 26, -15, 15), w = { t: OAK.t, l: '#E4D9CA', r: '#CDBFAC' }, z = 29.4;
    [[-23, 10], [20, 10], [-23, -13], [20, -13]].forEach(function (p) { s += box(x, y, p[0], p[0] + 3, p[1], p[1] + 3, 0, 26, STEEL); });
    s += box(x, y, -26, 26, -16, 16, 26, z, w);
    if (o.open) { s += box(x, y, -16, 6, 8, 11, z, z + 17, BAG, { R: 1.4 }) + box(x, y, -16, 6, -9, 8, z, z + 8, BAG, { R: 2 }) + P.well(x, y, -13.6, 3.6, -6.6, 6, z + 8, 5, 1.6, '#8E5F4C', '#7A5140') + box(x, y, -12, -3, -5, 4, z + 5, z + 9.4, { t: '#C9D8EA', l: '#A9BDDA', r: '#8DA3C4' }, { R: 1 }) + box(x, y, -2, 3, -5, 4, z + 5, z + 8.4, { t: '#F6F1E8', l: '#E3DCCF', r: '#CDC4B4' }, { R: 1 }); s += box(x, y, 12, 17, -10, 8, z, z + 4, DARK, { R: 1.6 }); }
    return s;
  };
  // a gate of an airport: a large window with an airplane, a door, a board with the flights; no: the number of the gate
  K.GateHall = function (x, y, o) {
    var g = view(-108, 16, 112, 56, 1.05) + P.door(38, 26, 46, 106, '#F7F5F1') + P.glassDoor(41, 29, 40, 106, '#EEF1F6', '#A9C1DE') + pr(46, 3, 30, 19, '#2C4273', 3) + '<text x="61" y="17.8" text-anchor="middle" style="font-size:15px;font-weight:700;fill:#fff">' + String((o && o.no) || 7).slice(0, 2) + '</text>';
    var w = pr(-44, 24, 58, 38, '#2C4273', 2) + [0, 1, 2].map(function (i) { return ln('M-38,' + (33.5 + i * 10) + ' h9 M-22,' + (33.5 + i * 10) + ' h' + [18, 14, 20][i] + ' M4,' + (33.5 + i * 10) + ' h5', '#C6D4E8', 2.2); }).join('');
    return P.room(x, y, 118, 74, 106, T.sage, g, w, null);
  };
  // the desk at a gate, with an airplane on its front and a small screen
  K.GateDesk = function (x, y) {
    var s = P.shadow(x, y, -24, 24, -10, 10) + box(x, y, -24, 24, -9, 9, 0, 36, { t: '#EAD9C0', l: '#5E9698', r: '#47787B' }, { R: 4 }) + box(x, y, -26, 26, -11, 11, 36, 39.4, OAK);
    s += G(onU(x, y, -9, 36), ln('M-19,6 H19 M-19,30 H19', '#A9CFCB', 1.3) + G('translate(0 18) scale(1.5)', '<path d="' + PLANE + '" fill="#fff"/>'));
    return s + box(x, y, 6, 22, 3, 6, 40, 54, DARK, { R: 1.4 });
  };
})();
