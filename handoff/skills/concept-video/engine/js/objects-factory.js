/* iso-objects 640df07c0c26: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A factory, a car and tools, in the style of pro.js. PRO.K:
   AssemblyLine {n, bad}    a belt with three stations and parts; n: how many stations are done, 0 to 3; bad: 1 = the last part is wrong
   CarEngine {stand}        an engine of a car; stand: 1 = on a red stand with wheels
   TestTrack {U, line}      a road to test a car, with a stop line and two cones; U: half its length (170); line: the place of the line along u (90)
   PowerDrill {}            a power drill
   GasValve {on}            a valve in a pipe, for a wall; on: 1 = open
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, cyl = P.cyl, onU = P.onU, onV = P.onV, r = P.r, n = P.n, ln = P.stroke;
  // a belt with three stations and parts; n: how many stations work, 0 to 3; bad: 1 = the last part is wrong
  K.AssemblyLine = function (x, y, o) {
    o = o || {}; var S = { t: '#C9D1DF', l: '#A9B2C4', r: '#8792A8' }, L = 190, s = P.shadow(x, y, -L, L, -26, 26), u, m = o.n === undefined ? 3 : o.n, C = ['teal', 'blue', 'olive'].slice(0, m).map(function (c) { c = T[c]; return { t: c.t, l: c.m, r: c.d }; }), at = function (i, f) { var p = Q(x, y, -112 + i * 112, 0); return f(p[0], p[1]); };
    s += C.map(function (c, i) { return at(i, function (X, Y) { return box(X, Y, -17, 17, 18, 26, 0, 62, c, { R: 3, f: 0 }); }); }).join('');
    for (u = -176; u <= 176; u += 88) s += box(x, y, u - 2.4, u + 2.4, -14, -10, 0, 22, S, { f: 0 });
    s += box(x, y, -L, L, -17, 17, 22, 28, S, { R: 4 }) + P.plate(x, y, -L + 4, L - 4, -12, 12, 28.2, '#7683A0', { R: 3 });
    s += [-160, -56, 56, 160].map(function (a, i) {                                                            // each station adds something to the part
      var p = Q(x, y, a, 0, 28.4), X = p[0], Y = p[1], b = o.bad && i === 3, c = b ? { t: '#E3C6BD', l: '#C48C7D', r: '#A06353' } : { t: '#DCE5F4', l: '#A9BEDC', r: '#8DA3C4' }, h = i > m ? '' : box(X, Y, -9, 9, -7, 7, 0, 7, c, { R: 2, f: 0 });
      if (!h || !i) return h; if (b) return h + '<g transform="rotate(24 ' + n(X) + ' ' + n(Y - 10) + ')">' + box(X + 4, Y - 7, -5, 5, -4, 4, 0, 9, c, { R: 2 }) + '</g>';
      return h + box(X, Y, -5, 5, -4, 4, 7, 16, c, { R: 2, f: 0 }) + (i > 1 ? box(X, Y, -2.4, 2.4, -2, 2, 16, 21, { t: '#E6D5BC', l: '#CDB48F', r: '#B59A73' }, { R: 1, f: 0 }) : '');
    }).join('');
    return s + C.map(function (c, i) { return at(i, function (X, Y) { return box(X, Y, -17, 17, -26, -18, 0, 62, c, { R: 3 }) + box(X, Y, -4, 4, -4, 4, 50, 62, S, { R: 2, f: 0 }) + box(X, Y, -17, 17, -26, 26, 62, 76, c, { R: 4 }); }); }).join('');
  };
  // an engine of a car; stand: 1 = on a red stand with wheels
  K.CarEngine = function (x, y, o) {
    var ST = { t: '#DDE3EC', l: '#B4C0D2', r: '#8B9AB3' }, DK = { t: '#8792A8', l: '#6E7C97', r: '#56627D' }, BL = { t: '#A9BDDA', l: '#8DA3C4', r: '#6E86AB' }, s = P.shadow(x, y, -32, 34, -17, 17), z = o && o.stand ? 15 : 0, i, c = '';
    if (z) { [[-26, 12], [26, 12], [-26, -12], [26, -12]].forEach(function (q) { s += cyl(x, y, q[0], q[1], 2.4, 0, 4, DK) + box(x, y, q[0] - 1.8, q[0] + 1.8, q[1] - 1.8, q[1] + 1.8, 4, 12, DK, { R: .8 }); }); s += box(x, y, -31, 31, -16, 16, 11, 15, { t: '#D9A598', l: '#C07F6E', r: '#A06353' }, { R: 3 }); }
    s += box(x, y, -20, 20, -9, 9, z, z + 8, DK, { R: 3 }) + box(x, y, -25, 25, -12, 12, z + 7, z + 26, ST, { R: 4 }) + box(x, y, -24, 24, -10.6, 10.6, z + 26, z + 32, DK, { R: 3 }) + box(x, y, -22, 22, -8.4, 8.4, z + 32, z + 39, BL, { R: 3.4 });
    for (i = 0; i < 4; i++) s += cyl(x, y, -15 + i * 10, 0, 2, z + 39, z + 43, { t: '#46536E', l: '#46536E', r: '#33405C' });
    [-17, -6, 5, 16].forEach(function (u) { c += '<path d="M' + u + ',-21 C' + u + ',-13 ' + (u - 1) + ',-9 ' + n(u * .4 - 2) + ',-5" fill="none" stroke="#8A6A5C" stroke-width="4.6" stroke-linecap="round"/><path d="M' + n(u - .9) + ',-20.6 C' + n(u - .9) + ',-13 ' + n(u - 1.9) + ',-9 ' + n(u * .4 - 3) + ',-5.6" fill="none" stroke="#C9A596" stroke-width="1.4" stroke-linecap="round"/>'; });   // the pipes at the front
    s += '<g transform="' + onU(x, y, -12.2, z) + '">' + c + r(-13, -7, 22, 5, '#8A6A5C', { rx: 2.4 }) + '</g>';
    return s + '<g transform="' + onV(x, y, 25.4, z) + '"><path d="M-7.6,-9 L-3.4,-27.4 L4.4,-27.4 L8.4,-11 Z" fill="none" stroke="#2B3650" stroke-width="2" stroke-linejoin="round"/>' + [[0, -10, 7.4], [.4, -25.4, 4.6]].map(function (q) { return [[q[2], '#46536E'], [q[2] * .62, '#C9D1DF'], [1.5, '#46536E']].map(function (e) { return '<circle cx="' + q[0] + '" cy="' + q[1] + '" r="' + n(e[0]) + '" fill="' + e[1] + '"/>'; }).join(''); }).join('') + '</g>';
  };
  // a road to test a car, with a stop line and two cones; U: half its length; line: the place of the line along u
  K.TestTrack = function (x, y, o) {
    o = o || {}; var U = o.U || 170, V = 34, L = o.line === undefined ? 90 : o.line, s = P.shadow(x, y + 9, -U, U, -V, V) + box(x, y, -U, U, -V, V, -9, 0, { t: '#C9D5C6', l: '#A8B8A5', r: '#8A9C88' }, { R: 9 }) + P.plate(x, y, -U + 1, U - 1, -23, 23, .2, '#8E98AB', { R: 6 }), i;
    for (i = -U + 14; i < L - 24; i += 32) s += P.plate(x, y, i, i + 16, -1, 1, .4, '#E6EBF2', { R: .8 });
    s += P.plate(x, y, L, L + 7, -22, 22, .5, '#FFFFFF', { R: 1 });
    [29, -29].forEach(function (v) { var c = Q(x, y, L + 3, v), X = c[0], Y = c[1]; s += '<path d="M' + n(X - 5) + ',' + n(Y) + ' L' + n(X - 1.2) + ',' + n(Y - 14) + ' h2.4 L' + n(X + 5) + ',' + n(Y) + ' a5,2.4 0 0 1 -10,0 Z" fill="#C07F6E" stroke="#8E4F41" stroke-width=".7" stroke-linejoin="round"/><path d="M' + n(X - 3.3) + ',' + n(Y - 5.4) + ' q3.3,1.6 6.6,0 l-1,-3.6 q-2.3,1 -4.6,0 Z" fill="#fff"/>'; });
    return s;
  };
  // a power drill
  K.PowerDrill = function (x, y) {
    var e = ' stroke="#4E5E7E" stroke-width="1" stroke-linejoin="round"';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><ellipse cx="0" cy="4" rx="15" ry="4" fill="#17233F" fill-opacity=".14"/><path d="M-6,-4 L-3,-24 H7 L5,-4 Z" fill="#46536E"' + e + '/><rect x="-9" y="-5" width="17" height="9" rx="3" fill="#6E86AB"' + e + '/><rect x="-13" y="-38" width="32" height="16" rx="6" fill="#8DA3C4"' + e + '/>' + ln('M-8,-34 H14', '#C5D3E8', 2.4) + '<path d="M19,-35 L27,-33 V-27 L19,-25 Z" fill="#46536E"' + e + '/>' + ln('M27,-30 H47', '#8793AC', 3) + ln('M6,-22 q4,2 2,6', '#A06353', 3.4) + '</g>';
  };
  // a valve in a pipe, for a wall; on: 1 = open; (x, y) is the point of the wall below it
  K.GasValve = function (x, y, o) { var a = o && o.on, c = a ? '#5C8A67' : '#A06353'; return '<g transform="' + onU(x, y, 0, 34) + '">' + ln('M0,2 V32', '#5F6C86', 5) + ln('M0,2 V32', '#A9B2C4', 3) + '<circle cx="0" cy="17" r="8" fill="#fff" stroke="' + c + '" stroke-width="2.2"/>' + ln(a ? 'M0,11 V23' : 'M-6,17 H6', c, 3.6) + '</g>'; };
})();
