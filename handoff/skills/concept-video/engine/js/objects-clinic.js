/* iso-objects d81737e9bb8c: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The clinic and the lab, in the style of pro.js: a clinic room, a lab room, small houses for many clinics and labs, a lab desk, a van.
   Loaded after pro.js. The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, W = P.W, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, glass = P.glass, n = P.n, HL = P.HL, shadow = P.shadow;
  var FLOOR = { t: '#F1EDE6', l: '#D9D3C8', r: '#C6BFB2' }, STEEL = { t: '#D5DAE4', l: '#A9B2C4', r: '#8792A8' }, DARK = { t: '#5A6884', l: '#46536E', r: '#36425C' };
  T.mint = { t: '#D3E5E2', m: '#5F9A93', d: '#477A74', g: '#C3DAD9' };
  // small signs, about 20 wide, around 0,0
  var SYM = {
    cross: function (c) { return '<path d="M-3,-9 h6 v6 h6 v6 h-6 v6 h-6 v-6 h-6 v-6 h6 Z" fill="' + c + '"/>'; },
    drop: function (c) { return '<path d="M0,-10 C5,-3.6 7,-.4 7,3 A7,7 0 0 1 -7,3 C-7,-.4 -5,-3.6 0,-10 Z" fill="' + c + '"/>'; },
    moon: function (c) { return '<path d="M3,-9.4 A9.4,9.4 0 1 0 9.2,4.4 A8,8 0 0 1 3,-9.4 Z" fill="' + c + '"/>'; },
    flower: function (c) { var s = ''; for (var i = 0; i < 5; i++) s += '<ellipse cx="0" cy="-6" rx="3.4" ry="4.6" transform="rotate(' + i * 72 + ')" fill="' + c + '"/>'; return s + '<circle r="2.7" fill="#fff"/>'; },
    flask: function (c) { return '<path d="M-3.4,-10 H3.4 M-2.2,-9.6 V-3 L-8,7.4 Q-8.8,9.6 -6.4,9.6 H6.4 Q8.8,9.6 8,7.4 L2.2,-3 V-9.6" fill="#fff" stroke="' + c + '" stroke-width="1.9" stroke-linejoin="round" stroke-linecap="round"/><path d="M-4.6,3 H4.6 L7,8 H-7 Z" fill="' + c + '"/>'; }
  };
  function sign(x, y, w, h, c, sym, k) { return P.hang(x - w / 2, y - h / 2, w, h, 3) + '<rect x="' + (x - w / 2) + '" y="' + (y - h / 2) + '" width="' + w + '" height="' + h + '" rx="' + n(Math.min(w, h) * .13) + '" fill="' + c + '"/><g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + SYM[sym]('#fff') + '</g>'; }
  // a floor and two walls; what hangs on them comes as SVG in the plane of the wall
  function shell(x, y, U, V, H, c, backWall, leftWall, rug, o) {
    o = o || {}; if (rug) o.rug = rug;
    return shadow(x, y + P.base(U, V) - 3, -U - 12, U + 5, -V - 5, V + 12) + P.shell(x, y, U, V, H, c, o) + '<g transform="' + onU(x, y, V, H) + '">' + backWall + '</g><g transform="' + onV(x, y, -U, H) + '">' + leftWall + '</g>';
  }
  function plant(x, y) {
    var g = P.lin(x - 8, x + 8, [[0, '#FFFFFF'], [.55, '#EFEBE4'], [1, '#D9D3C8']]), s = '<ellipse cx="' + n(x + 2) + '" cy="' + n(y) + '" rx="12" ry="5.4" fill="#1B2B4D" fill-opacity=".16" filter="url(#soft2)"/>';
    [[-15, -31, -10], [15, -29, 10], [-9, -45, -6], [10, -43, 6], [0, -52, 1]].forEach(function (q, i) { s += '<path d="M' + n(x) + ',' + n(y - 13) + ' C' + n(x + q[2] * 1.9) + ',' + n(y - 20) + ' ' + n(x + q[0] * 1.25) + ',' + n(y + q[1] * .72) + ' ' + n(x + q[0]) + ',' + n(y + q[1]) + ' C' + n(x + q[0] * .35 + (i % 2 ? -3 : 3)) + ',' + n(y + q[1] * .8) + ' ' + n(x + q[2] * .1) + ',' + n(y - 24) + ' ' + n(x) + ',' + n(y - 13) + ' Z" fill="' + ['#A5BEA2', '#8FAC8C', '#93B090', '#7E9C7C', '#9DB89A'][i] + '"/>'; });
    return s + '<defs>' + g.d + '</defs><path d="M' + n(x - 8) + ',' + n(y - 14.6) + ' q8,-3.4 16,0 l-1.7,12.4 q-.5,2.6 -6.3,2.6 q-5.8,0 -6.3,-2.6 Z" fill="url(#' + g.id + ')"' + P.edge('#B9B0A2', 1.2) + '/><ellipse cx="' + n(x) + '" cy="' + n(y - 14.8) + '" rx="8" ry="2.2" fill="#fff"/><ellipse cx="' + n(x) + '" cy="' + n(y - 14.7) + '" rx="6.2" ry="1.4" fill="#8A7A66"/>';
  }
  function bottles(u, y, l) { return l.map(function (b, i) { var x = u + i * 8.4, h = b[0], c = b[1], g = P.lin(x, x + 6, [[0, P.mix(c, '#FFFFFF', .35)], [.5, c], [1, P.mix(c, '#3A4866', .28)]]); return '<defs>' + g.d + '</defs><path d="M' + n(x) + ',' + y + ' V' + n(y - h + 2.4) + ' q0,-2 1.7,-2.4 h2.6 q1.7,.4 1.7,2.4 V' + y + ' Z" fill="url(#' + g.id + ')"' + P.edge(c, .9) + '/><rect x="' + n(x + .7) + '" y="' + n(y - h * .56) + '" width="4.6" height="' + n(h * .3) + '" rx=".5" fill="#fff" fill-opacity=".85"/><rect x="' + n(x + 1.5) + '" y="' + n(y - h - 2.2) + '" width="3" height="2.6" rx=".7" fill="#5A6884"/>'; }).join(''); }

  // the clinic: a window, a green cross, a body chart, a wall cabinet, and an examination bed at the back
  function clock(x, y, r1, h, m) { var A = h * Math.PI / 180, B = m * Math.PI / 180, i, t = ''; for (i = 0; i < 12; i++) { var q = i * Math.PI / 6; t += 'M' + n(x + Math.sin(q) * r1 * .8) + ',' + n(y - Math.cos(q) * r1 * .8) + ' L' + n(x + Math.sin(q) * r1 * .68) + ',' + n(y - Math.cos(q) * r1 * .68) + ' '; } return '<circle cx="' + (x + 1.4) + '" cy="' + (y + 2.4) + '" r="' + r1 + '" fill="#1B2B4D" fill-opacity=".18" filter="url(#hang)"/><circle cx="' + x + '" cy="' + y + '" r="' + r1 + '" fill="#4A5A7A"/><circle cx="' + x + '" cy="' + y + '" r="' + n(r1 * .87) + '" fill="#fff"/>' + P.stroke(t, '#8F9CB4', .7) + P.stroke('M' + x + ',' + y + ' L' + n(x + Math.sin(A) * r1 * .44) + ',' + n(y - Math.cos(A) * r1 * .44), '#2C4273', 1.5) + P.stroke('M' + x + ',' + y + ' L' + n(x + Math.sin(B) * r1 * .66) + ',' + n(y - Math.cos(B) * r1 * .66), '#2C4273', 1) + '<circle cx="' + x + '" cy="' + y + '" r="1" fill="#A06353"/>'; }
  // a radiator under a window
  function radiator(x, y0, w, h) { var i, k = Math.round(w / 4.4), m = w / k, s = P.hang(x, y0, w, h, 1.6) + '<rect x="' + x + '" y="' + (y0 + 1.6) + '" width="' + w + '" height="' + (h - 3.2) + '" fill="#B4C0D2"/>'; for (i = 0; i < k; i++) s += '<rect x="' + n(x + i * m + .35) + '" y="' + y0 + '" width="' + n(m - .7) + '" height="' + h + '" rx="1.3" fill="#F6F8FB" stroke="#94A3BC" stroke-width=".5"/>'; return s; }
  K.Clinic = function (x, y) {
    var c = T.mint, U = 104, V = 66, H = 92, g, w, k = Q(x, y, -86, -48), s, d, i;
    // the wall at the back: the cross, a chart of the body, a clock, a cabinet with glass doors
    g = sign(-70, 25, 23, 23, c.m, 'cross', .94) + P.hang(-47, 11, 27, 37, 2) + '<rect x="-47" y="11" width="27" height="37" rx="1.8" fill="#4F7F7A"/><rect x="-45.4" y="12.6" width="23.8" height="33.8" rx=".9" fill="#FFFFFF"/><circle cx="-33.5" cy="18.6" r="2.5" fill="#8DA3C4"/><path d="M-33.5,21.6 V30.4 M-39.2,24.4 H-27.8 M-33.5,30.4 L-36.8,38.6 M-33.5,30.4 L-30.2,38.6" stroke="#8DA3C4" stroke-width="2.1" stroke-linecap="round" stroke-linejoin="round" fill="none"/>' + P.stroke('M-43,24 h2 M-26,18.4 h2.4 M-26,28.6 h2.4 M-43,33.6 h3', '#C07F6E', .8) + P.stroke('M-42.6,42.6 h12 M-28.6,42.6 h4', '#B9C3D4', 1);
    g += clock(-4, 23, 8.4, 300, 60);
    g += P.hang(20, 11, 70, 29, 2) + '<rect x="20" y="11" width="70" height="29" rx="1.8" fill="#F6F8FB"' + P.edge('#8F9CB4', 1.3) + '/>';
    for (i = 0; i < 3; i++) { var X = 22 + i * 22.7; g += '<rect x="' + n(X) + '" y="13" width="20.6" height="25" rx="1" fill="' + (i === 2 ? '#FFFFFF' : '#CFE0E4') + '"' + P.edge('#8F9CB4', 1.2) + '/>'; if (i < 2) { g += '<rect x="' + n(X) + '" y="24.6" width="20.6" height="1.1" fill="#fff"/>'; [[2, 7, '#8DA3C4'], [6, 5.4, '#E6E3DD'], [9.6, 8, '#93AB90'], [14, 6, '#C07F6E']].forEach(function (q, j) { g += '<rect x="' + n(X + q[0]) + '" y="' + n(24.6 - q[1]) + '" width="3" height="' + q[1] + '" rx=".6" fill="' + q[2] + '"/>'; var z = [6, 8, 5.4, 7][j]; g += '<rect x="' + n(X + q[0]) + '" y="' + n(37.4 - z) + '" width="3.2" height="' + z + '" rx=".6" fill="' + ['#C9B08F', '#5E9698', '#A394B8', '#8DA3C4'][(j + i) % 4] + '"/>'; }); g += '<path d="M' + n(X + 3) + ',37.6 L' + n(X + 13) + ',13.4 h4.6 L' + n(X + 7.6) + ',37.6 Z" fill="#fff" fill-opacity=".3"/>'; } g += P.stroke('M' + n(i === 1 ? X + 2 : X + 18.6) + ',24 v5', '#6B7690', 1.1); }
    w = P.view(-46, 14, 78, 42, 3) + radiator(-30, 65, 46, 18);
    s = shell(x, y, U, V, H, c, g, w, [-80, 26, -36, 36], { ground: 'wood' });
    // the bed: two drawers, a soft top with a raised head, paper, a step
    s += P.shade(x, y, 25, 96, 38, 62, 0, .30) + box(x, y, 30, 92, 42.6, 60, 1.6, 15.4, { t: '#fff', l: '#DDE5EE', r: '#B9C5D6' }, { R: 2.6, f: 0 }) + '<g transform="' + onU(x, y, 42.6, 15.4) + '"><rect x="32" y="0" width="58" height="2.6" fill="#1B2B4D" fill-opacity=".14"/>' + P.drawer(33, 3.8, 17, 8.2, '#F3F6FA') + P.drawer(52.4, 3.8, 17, 8.2, '#F3F6FA') + P.drawer(71.8, 3.8, 17, 8.2, '#F3F6FA') + '</g>';
    s += P.run(x, y, 'v', [[96, 15.4, 1.8], [96, 21.6, 2.4], [51, 21.6, 6], [31, 31.4, 2.6], [27.4, 26.4, 2.6], [45, 15.4, 5]], 39.4, 62, { t: '#BCDDD8', m: '#8DBDB6', d: '#5F9A93' }, 2);
    s += P.plate(x, y, 53, 94.4, 43.4, 58, 21.8, '#FFFFFF', { R: 1.4, e: .8 }).replace('fill="#FFFFFF"', 'fill="#FFFFFF" fill-opacity=".88"');
    s += P.shade(x, y, 60, 78, 26, 36, 0, .26) + box(x, y, 61, 77, 26, 34.6, 0, 6, { t: '#8DA3C4', l: '#C9D3E6', r: '#8DA3C4' }, { R: 2, f: .8 });
    return s + plant(k[0], k[1]);
  };
  function microscope(x, y) {
    var g = P.lin(-6, 6, [[0, '#FFFFFF'], [.6, '#E3E9F1'], [1, '#A9B7CB']]), ln = P.stroke;
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><defs>' + g.d + '</defs><ellipse cx="2" cy="2.4" rx="11" ry="4.6" fill="#1B2B4D" fill-opacity=".22" filter="url(#sun)"/><path d="M-8.4,.4 Q-8.6,-1.4 -6.4,-2.2 L-1.4,-3.8 Q0,-4.2 1.4,-3.6 L9,-.2 Q10.8,.8 9.2,2 L5,4.4 Q3.6,5.2 2,4.6 L-7,1.8 Z" fill="#46536E"/><path d="M-8.4,.4 Q-8.6,-1.4 -6.4,-2.2 L-1.4,-3.8 Q0,-4.2 1.4,-3.6 L9,-.2 Q10,.4 9.6,1 L3.4,3.4 Z" fill="#6A7894"/>' + ln('M5.4,.4 Q10.8,-9 3.6,-17.6', '#3C4963', 3.4) + ln('M6.2,-1 Q10.4,-9 4.4,-16', '#7D8BA6', .9) + '<path d="M-6.4,-6.4 L3.6,-2.8 L6.6,-4.6 L-3.2,-8.2 Z" fill="#8792A8"/><path d="M-3.6,-6.6 L1.4,-4.9 L2.6,-5.6 L-2.4,-7.3 Z" fill="#BFD3EE"/>' + ln('M-1.6,-8.6 L-.8,-10.6', '#5A6884', 2.2) + '<path d="M-2.2,-10.4 L2.8,-24.4 L8,-22.4 L2.6,-8.6 Z" fill="url(#' + g.id + ')" stroke="#7D8CA8" stroke-width=".7" stroke-linejoin="round"/><path d="M2.4,-24 L4.4,-29 L8.8,-27.2 L7,-22.4 Z" fill="#2C4273"/><path d="M3.8,-28 l1.2,-2.6 l4.6,1.8 l-1,2.8 Z" fill="#46536E"/><circle cx="7.4" cy="-6.6" r="1.9" fill="#5A6884"/><circle cx="7.1" cy="-6.9" r=".8" fill="#A9B4C8"/></g>';
  }
  function rack(x, y, u, v, z) {
    var s = P.shade(x, y, u - 1, u + 28, v - 1, v + 9, z, .2) + box(x, y, u, u + 27, v, v + 8, z, z + 5.6, { t: '#DCE4EE', l: '#F1F4F8', r: '#B9C5D6' }, { R: 1.6, f: .6 }), i, p, c;
    for (i = 0; i < 4; i++) { p = Q(x, y, u + 4.4 + i * 6, v + 4, z + 5.6); c = i === 2 ? '#7E9BC4' : '#A8503F'; s += '<path d="M' + n(p[0]) + ',' + n(p[1] + .6) + ' v-10" stroke="#8F9CB4" stroke-width="5" stroke-linecap="round"/><path d="M' + n(p[0]) + ',' + n(p[1] + .6) + ' v-10" stroke="#F6F9FC" stroke-width="4" stroke-linecap="round"/><path d="M' + n(p[0]) + ',' + n(p[1] + .6) + ' v-5.6" stroke="' + c + '" stroke-width="3.2" stroke-linecap="round"/><path d="M' + n(p[0] - 1) + ',' + n(p[1]) + ' v-7" stroke="#fff" stroke-opacity=".55" stroke-width=".8" stroke-linecap="round"/><rect x="' + n(p[0] - 2.8) + '" y="' + n(p[1] - 13) + '" width="5.6" height="3.4" rx="1" fill="' + (i === 2 ? '#5E9698' : '#2C4273') + '"/>'; }
    return s;
  }
  function machine(x, y, u, v, z) {
    var s = P.shade(x, y, u - 1, u + 37, v - 2, v + 18, z, .24) + box(x, y, u, u + 34, v, v + 17, z, z + 29, { t: '#F6F8FB', l: '#E9EEF5', r: '#B9C5D8' }, { R: 3.2, f: 1.6 }), g = '';
    g += r(u + 3.4, 4, 17, 12.4, '#22355F', { rx: .9 }) + P.stroke('M' + (u + 5.4) + ',11.4 h2.6 l1.6,-4 l2.4,6.4 l1.8,-3.6 h4.4', '#9EC3E8', 1) + P.stroke('M' + (u + 5.4) + ',6.4 h5', '#5F7BA8', .8) + '<circle cx="' + (u + 24.6) + '" cy="6.4" r="1.3" fill="#5C8A67"/><circle cx="' + (u + 28.6) + '" cy="6.4" r="1.3" fill="#C9D1DF"/>' + r(u + 23, 9.6, 7.6, 2.6, '#A9B7CB', { rx: .6 }) + r(u + 23, 13.6, 7.6, 2.6, '#A9B7CB', { rx: .6 }) + r(u + 3.4, 19.6, 27.4, 5.4, '#6B7B98', { rx: .9 }) + r(u + 5, 20.8, 24.2, 1.5, '#46536E', { rx: .5 });
    s += '<g transform="' + onU(x, y, v, z + 29) + '">' + g + '</g>'; g = ''; for (var i = 0; i < 5; i++) g += 'M' + (v + 4.6) + ',' + (9 + i * 3) + ' h8 ';
    return s + '<g transform="' + onV(x, y, u + 34, z + 29) + '">' + P.stroke(g, '#8595B0', .9) + '</g>';
  }
  function flask(x, y, c) { var g = P.lin(-6, 6, [[0, P.mix(c, '#FFFFFF', .4)], [1, c]]); return '<g transform="translate(' + n(x) + ' ' + n(y) + ')"><defs>' + g.d + '</defs><ellipse cx="1" cy=".6" rx="7" ry="2.8" fill="#1B2B4D" fill-opacity=".2" filter="url(#sun)"/><path d="M-1.9,-14 V-9.4 L-6,-1.6 Q-6.6,.9 -4,1.2 Q0,1.9 4,1.2 Q6.6,.9 6,-1.6 L1.9,-9.4 V-14 Z" fill="#EFF5FA" stroke="#7D8CA8" stroke-width=".8"/><path d="M-4,-5.2 Q0,-4.2 4,-5.2 L6,-1.6 Q6.6,.9 4,1.2 Q0,1.9 -4,1.2 Q-6.6,.9 -6,-1.6 Z" fill="url(#' + g.id + ')"/><path d="M-2.8,-14.2 h5.6" stroke="#7D8CA8" stroke-width="1.3" stroke-linecap="round"/></g>'; }
  // the lab: a bench with the machine, tubes and a microscope; the shelf holds bottles
  K.Lab = function (x, y, o) {
    var c = T[o.tone || 'navy'], U = 72, V = 48, H = 84, g, w, s, p, i, dr = '', TOP = { t: '#F3F6FA', l: '#CBD5E3', r: '#9DACC3' };
    g = sign(-53, 17, 18, 18, c.m, o.sym || 'flask', .7) + '<rect x="-25" y="33.6" width="88" height="3" fill="#1B2B4D" fill-opacity=".16" filter="url(#hang)"/>' + bottles(-20, 32, [[14, '#7FB3AC'], [11, '#A9BEDC'], [15, '#D9C7AC'], [12, '#C48C7D'], [14, '#A9BEDC'], [11, '#A394B8']]) + bottles(36, 32, [[12, '#D9C7AC'], [15, '#7FB3AC'], [11, '#A9BEDC']]) + '<rect x="-25" y="32" width="88" height="2.8" rx=".8" fill="#C0A47F"' + P.edge('#A68F70', 1) + '/>' + P.stroke('M-16,34.8 v3.6 M54,34.8 v3.6', '#8A7A62', 1.6);
    w = P.view(-32, 14, 54, 36, 2);
    s = shell(x, y, U, V, H, c, g, w, null, { ground: 'tile' });
    s += P.shade(x, y, -64, 66, 14, 44, 0, .30) + box(x, y, -61, 61, 21.4, 42, 0, 4, { t: '#8792A8', l: '#7683A0', r: '#5A6884' }, { R: 2, f: 0 }) + box(x, y, -62, 62, 20, 42, 3.4, 27, { t: '#fff', l: '#D3DDEA', r: '#A9B8CF' }, { R: 2.6, f: 0 });
    for (i = 0; i < 4; i++) { var X = -59 + i * 29.6; dr += i % 2 ? P.drawer(X, 3.4, 27.6, 6, '#F1F5FA') + P.drawer(X, 11, 27.6, 10.4, '#F1F5FA') : P.drawer(X, 3.4, 13.2, 18, '#F1F5FA', { v: X + 11 }) + P.drawer(X + 14.4, 3.4, 13.2, 18, '#F1F5FA', { v: X + 16.6 }); }
    s += '<g transform="' + onU(x, y, 20, 27) + '"><rect x="-60" y="0" width="119.6" height="2.6" fill="#1B2B4D" fill-opacity=".14"/>' + dr + '</g>' + box(x, y, -64, 64, 17.6, 43, 26.8, 30, TOP, { R: 3, f: .9 });
    p = Q(x, y, 47, 27, 30); var q = Q(x, y, -8, 30, 30); return s + machine(x, y, -56, 23, 30) + flask(q[0], q[1], '#5E9698') + rack(x, y, 7, 24, 30) + microscope(p[0], p[1]);
  };
  // a small house for a clinic or a lab: the sign on the roof says what it is
  K.House = function (x, y, o) {
    var c = T[o.tone], U = 37, V = 26, H = 43, R = 5, s = shadow(x, y, -U - 5, U + 5, -V - 6, V + 5), g, WL = { t: '#fff', l: P.mix(c.t, c.m, .05), r: P.mix(c.t, c.m, .38) };
    s += box(x, y, -U - 5, U + 5, -V - 8, V + 5, 0, 3, { t: '#DEDAD2', l: '#C4BEB2', r: '#A9A294' }, { R: 9, f: 1 }) + box(x, y, -U - 1.2, U + 1.2, -V - 1.2, V + 1.2, 3, 6, { t: '#CFCAC0', l: '#B9B3A7', r: '#A19A8C' }, { R: R + 1.2, f: .6 }) + box(x, y, -U, U, -V, V, 5, H, WL, { R: R, f: 0 }) + P.foot(x, y, -U, U, -V, V, R, 6);
    g = P.glassDoor(-9.5, 13, 19, H - 5.4, c.d, c.g) + glass(-U + 6, 11.4, 17, 15, c.g) + glass(U - 23, 11.4, 17, 15, c.g, { blind: .36 });
    s += '<g transform="' + onU(x, y, -V, H) + '">' + g + '</g><g transform="' + onV(x, y, U, H) + '">' + P.panes(-V + 3.4, V - 3.4, 2, 11.4, 15, c.g, 5, [.36, 0]) + '</g>';
    s += box(x, y, -11.4, 11.4, -V - 5.4, -V - .6, 3, 5, { t: '#ECE8E1', l: '#CFC9BE', r: '#B3AC9E' }, { R: 1.4, f: .5 }) + box(x, y, -12.6, 12.6, -V - 7, -V, 31.4, 34, { t: P.mix(c.t, c.m, .12), l: c.m, r: c.d }, { R: 1.8, f: .7 });
    s += P.planter(x, y, -18, -V - 4, .72, 3) + P.planter(x, y, 22, -V - 4, .72, 3);
    s += box(x, y, -U - 2.6, U + 2.6, -V - 2.6, V + 2.6, H, H + 6, { t: P.mix(c.t, c.m, .08), l: c.m, r: c.d }, { R: 6.8, f: 1.1 }) + P.well(x, y, -U + 1.2, U - 1.2, -V + 1.2, V - 1.2, H + 6, 3.4, 4.2, P.mix(c.m, c.t, .3), '#E4E1DA') + P.vent(x, y, 13, 3, H + 2.6, 14, 12, 7.4);
    s += box(x, y, -14.6, -12.4, -V + 5.4, -V + 7.4, H + 3, H + 9, { t: '#8792A8', l: '#A9B4C8', r: '#76829A' }, { f: 0 }) + box(x, y, 6.4, 8.6, -V + 5.4, -V + 7.4, H + 3, H + 9, { t: '#8792A8', l: '#A9B4C8', r: '#76829A' }, { f: 0 }) + box(x, y, -18, 12, -V + 2, -V + 7.6, H + 7.6, H + 36, { t: P.mix(c.m, '#FFFFFF', .3), l: c.m, r: c.d }, { R: 2, f: 1.2 });
    return s + '<g transform="' + onU(x, y, -V + 2, H + 36) + '"><rect x="-15.8" y="2.6" width="25.6" height="23.4" rx="1.6" fill="none" stroke="#fff" stroke-opacity=".55" stroke-width=".9"/><g transform="translate(-3 14.3) scale(.94)">' + SYM[o.sym]('#fff') + '</g></g>';
  };
  // one desk of a lab with a person behind it
  K.LabDesk = function (x, y, o) {
    var s = shadow(x, y, -33, 33, -11, 12), p = Q(x, y, -4, 14);
    s += K.Figure(p[0], p[1] + 6, Object.assign({ sit: 1, flip: 1, pose: 'type', coat: 1, skin: '#A97C5F', skinD: '#946A50', hair: '#2B2523' }, o.who));
    s += box(x, y, -32, 32, -10, 8, 0, 24, { t: '#fff', l: '#D3DDEA', r: '#A9B8CF' }, { R: 2.8, f: 0 }) + P.foot(x, y, -32, 32, -10, 8, 2.8, 0) + '<g transform="' + onU(x, y, -10, 24) + '"><rect x="-30" y="0" width="59.6" height="2.6" fill="#1B2B4D" fill-opacity=".14"/>' + P.drawer(-29, 4, 18, 5, '#F1F5FA') + P.drawer(-29, 10, 18, 9.6, '#F1F5FA') + P.drawer(-9, 4, 18, 15.6, '#F1F5FA', { v: 6 }) + P.drawer(11, 4, 18, 15.6, '#F1F5FA', { v: 13.6 }) + '</g>' + box(x, y, -34, 34, -12, 10, 24, 26.8, { t: '#F3F6FA', l: '#CBD5E3', r: '#9DACC3' }, { R: 3, f: .9 });
    p = Q(x, y, 22, -2, 27); return s + rack(x, y, -29, -8, 26.8) + microscope(p[0], p[1]);
  };
  // a delivery van that drives right and down
  K.Van = function (x, y, o) {
    var c = T[(o && o.tone) || 'navy'], s = shadow(x, y, -31, 32, -11, 13), WH = { t: '#F3F6FA', m: '#E1E8F1', d: '#B4C1D4' }, V = -12.5, V1 = 12.5, GL = '#5E7BA6', g;
    var wh = function (u) { return '<g transform="' + onU(x, y, V, 9) + '"><path d="M' + (u - 8.6) + ',4.4 V2.6 A8.6,8.6 0 0 1 ' + (u + 8.6) + ',2.6 V4.4 Z" fill="#7F8DA8"/><circle cx="' + u + '" cy="3" r="7" fill="#263149"/><circle cx="' + u + '" cy="3" r="4.3" fill="#8F9CB4"/><circle cx="' + u + '" cy="3" r="3.4" fill="#DDE4EE"/>' + [0, 72, 144, 216, 288].map(function (a) { var q = a * Math.PI / 180; return '<circle cx="' + n(u + Math.cos(q) * 2) + '" cy="' + n(3 + Math.sin(q) * 2) + '" r=".55" fill="#6B7B98"/>'; }).join('') + '</g>'; };
    s += P.run(x, y, 'v', [[-31, 6, 2], [-31, 40, 5], [10, 40, 4], [21, 33.4, 8], [29, 21, 5], [31.4, 17, 3], [31.4, 6, 3]], V, V1, WH, 4);
    var quad = function (l, f, w) { return '<path d="' + 'M' + l.map(function (q) { var e = Q(x, y, q[0], q[1], q[2]); return n(e[0]) + ',' + n(e[1]); }).join(' L') + ' Z" fill="' + f + '" stroke="' + f + '" stroke-width="' + w + '" stroke-linejoin="round"/>'; };
    // the front: window, two light bands on it, lamps, a grille, a bumper
    s += quad([[20.4, V + 2.6, 32.2], [20.4, V1 - 2.6, 32.2], [27.8, V1 - 2.6, 22], [27.8, V + 2.6, 22]], GL, 2.2) + quad([[20.4, V + 7, 32.2], [20.4, V + 12, 32.2], [27.8, V + 9, 22], [27.8, V + 4, 22]], '#93AFD3', .2);
    s += '<g transform="' + onV(x, y, 31.6, 18) + '"><rect x="' + (V + 7) + '" y="1.6" width="11" height="4.4" rx="1.2" fill="#6B7B98"/>' + P.stroke('M' + (V + 8.4) + ',3 h8.2 M' + (V + 8.4) + ',4.7 h8.2', '#A9B7CB', .6) + '<rect x="' + (V + 1.8) + '" y="1.4" width="4" height="4.4" rx="1.6" fill="#FFF4D2" stroke="#7D8CA8" stroke-width=".7"/><rect x="' + (V1 - 5.8) + '" y="1.4" width="4" height="4.4" rx="1.6" fill="#FFF4D2" stroke="#7D8CA8" stroke-width=".7"/><rect x="' + (V + .4) + '" y="8.2" width="' + (V1 - V - .8) + '" height="3.6" rx="1.6" fill="#5A6884"/><rect x="' + (V + 9) + '" y="8.6" width="7" height="2.4" rx=".5" fill="#F6F8FB"/></g>';
    // the side: a band in the colour of the van, the sliding door, the window, handles, the sign
    g = '<rect x="-30.4" y="25" width="39.4" height="4.6" fill="' + c.m + '"/><rect x="-30.4" y="30.4" width="39.4" height="1" fill="' + c.m + '" fill-opacity=".5"/>' + P.stroke('M9.6,5.4 V31.6 M-29,4 H8 M-6,24.4 V6', '#8FA0BC', .8) + '<path d="M12.4,9.8 H18.4 Q19.4,9.8 20,10.6 L25.2,18.2 H12.4 Z" fill="' + GL + '" stroke="' + GL + '" stroke-width="2" stroke-linejoin="round"/><path d="M13.6,18.4 L16.4,9.4 h2.4 L16.4,18.4 Z" fill="#93AFD3"/>' + P.stroke('M12,23 h4', '#5A6884', 1.4) + P.stroke('M-4,20.6 h4', '#5A6884', 1.4) + '<circle cx="-18" cy="14" r="8" fill="#fff" stroke="' + c.m + '" stroke-width="1"/><g transform="translate(-18 14.2) scale(.56)">' + SYM.drop('#B4604F') + '</g><rect x="-30.6" y="19.4" width="2" height="4.6" rx=".8" fill="#C0584A"/>';
    s += '<g transform="' + onU(x, y, V, 40) + '">' + g + '</g>';
    var m = Q(x, y, 23, V - 3, 25); s += P.stroke('M' + n(m[0] + 1.6) + ',' + n(m[1] + .4) + ' l2,-1.4', '#46536E', 1.2) + '<rect x="' + n(m[0] - 1.6) + '" y="' + n(m[1] - 3) + '" width="3.6" height="5.4" rx="1.3" fill="#46536E"/>';
    return s + wh(-18) + wh(18);
  };
  window.CLINIC = { SYM: SYM }; P.room = shell; P.plant = plant; P.bottles = bottles;
})();
