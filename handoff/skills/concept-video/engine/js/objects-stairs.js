/* iso-objects e1314da1d47f: a copy from the store (iso.py pull). Change it in the store, not here. */
/* The stairwell of a house with eight flats, and a water meter, in the style of pro.js. PRO.K:
   StairHall {meters, on}         a stairwell with a gallery: four flat doors below and four above, a stair at the left; meters: 1 = a small water meter beside each door; on: the number of the door with a blue frame
   MeterHall {cup, no}            the hall of a flat: a door with its number, a water meter on a pipe at the back wall; cup: 1 = a heavy cupboard hides the meter, 'away' = it stands beside the meter
   WaterMeter {num, s, off}       a water meter from near on its pipe, with a window for four digits; num: '0214', off: 1 = the window is empty
   Loaded after objects-clinic.js (P.room). The projection is the same: u right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, onU = P.onU, onV = P.onV, r = P.r, n = P.n, shadow = P.shadow;
  var line = P.stroke, g = function (m, s) { return '<g transform="' + m + '">' + s + '</g>'; }, pt = function (q) { return n(q[0]) + ',' + n(q[1]); };
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var DOOR = ['#6E86AB', '#93AB90', '#C08A77', '#84749B'], SLAB = { t: '#F0ECE5', l: '#D8D2C7', r: '#C6BFB2' };
  // a flat door on a wall: its frame, two panels, a handle, a plate with its number. (x, z0): the middle of its foot
  function flatDoor(x, y0, w, h, c, no, on) {
    var X = x - w / 2, Y = y0 - h, m = P.mix(c, '#FFFFFF', .22);
    return (on ? '<rect x="' + (X - 5) + '" y="' + (Y - 5) + '" width="' + (w + 10) + '" height="' + (h + 5) + '" rx="5" fill="#CFE0FF" stroke="#2C4273" stroke-width="2.2"/>' : '') + P.door(X - 2, Y - 2, w + 4, y0, '#F7F5F1', { k: 3 }) + P.door(X, Y, w, y0, c, { k: 2.4 }) + pr(X + 4, Y + h * .36, w - 8, h * .22, m, 1.4) + pr(X + 4, Y + h * .64, w - 8, h * .24, m, 1.4)
      + '<circle cx="' + (X + w - 3.6) + '" cy="' + (Y + h * .6) + '" r="1.5" fill="#F4F1EA" stroke="#46536E" stroke-width=".5"/>' + (no ? pr(x - 5, Y + 4, 10, 8, '#fff', 1.6) + '<text class="sign" x="' + x + '" y="' + (Y + 10.6) + '" text-anchor="middle" style="letter-spacing:0;font:700 7.4px Nunito,sans-serif;fill:#2C4273">' + no + '</text>' : '');
  }
  // a small water meter on a wall: a pipe and a round dial
  function dial(x, y, k) { return g('translate(' + x + ' ' + y + ') scale(' + (k || 1) + ')', line('M-11,2 H11', '#7E8CA6', 4.4) + line('M-10.4,.8 H10.4', '#D5DBE6', 1.1) + '<circle cx="0" cy="0" r="7" fill="#5E9698" stroke="#3B6668" stroke-width=".8"/><circle cx="0" cy="0" r="5.2" fill="#fff" stroke="#3B6668" stroke-width=".4"/><rect x="-3.8" y="-2.4" width="7.6" height="3" rx=".7" fill="#2F3A52"/><circle cx="0" cy="2.7" r="1" fill="#C07F6E"/>'); }

  K.StairHall = function (x, y, o) {
    o = o || {}; var U = 96, V = 48, F1 = 62, H = 122, D = 17, s, b = '', a = '', i, up = '', w;
    for (i = 0; i < 4; i++) { b += flatDoor(-50 + i * 38, H, 22, 40, DOOR[i], i + 1, o.on === i + 1) + (o.meters ? dial(-50 + i * 38 + 19, H - 26, .72) : ''); }
    w = P.view(-34, 16, 40, 40, 2);
    s = P.room(x, y, U, V, H, T.blue, b, w, null);
    // the gallery: a slab with its doors behind it, then the rail
    s += box(x, y, -U + 1, U, V - D, V - .5, F1 - 4, F1, SLAB, { R: 1.4, f: .8 });
    for (i = 0; i < 4; i++) up += flatDoor(-50 + i * 38, H - F1, 22, 40, DOOR[(i + 2) % 4], i + 5, o.on === i + 5) + (o.meters ? dial(-50 + i * 38 + 19, H - F1 - 26, .72) : '');
    s += g(onU(x, y, V, H), up);
    // the stair along the left wall: nine steps up to the gallery
    for (i = 8; i >= 0; i--) { a = -V + 2 + i * 8.6; s += box(x, y, -U + 1, -U + 23, a, a + 9, 0, (i + 1) * (F1 / 9), SLAB, { R: 1, f: .7 }); }
    var rail = '', k = V - D + .8, q;
    for (i = 0; i <= 14; i++) { q = -U + 26 + i * 11.7; if (q < U - 1) rail += 'M' + pt(Q(x, y, q, k, F1)) + ' L' + pt(Q(x, y, q, k, F1 + 17)) + ' '; }
    s += line(rail, '#8792A8', 1.1) + line('M' + pt(Q(x, y, -U + 24, k, F1 + 17)) + ' L' + pt(Q(x, y, U - 2, k, F1 + 17)), '#5A6884', 2.4);
    rail = ''; for (i = 0; i <= 8; i += 2) { a = -V + 6 + i * 8.6; q = (i + 1) * F1 / 9; rail += 'M' + pt(Q(x, y, -U + 22, a, q)) + ' L' + pt(Q(x, y, -U + 22, a, q + 17)) + ' '; }
    s += line(rail, '#8792A8', 1.1) + line('M' + pt(Q(x, y, -U + 22, -V + 6, F1 / 9 + 17)) + ' L' + pt(Q(x, y, -U + 22, -V + 6 + 8 * 8.6, F1 + 17)), '#5A6884', 2.4);
    return s;
  };

  K.MeterHall = function (x, y, o) {
    o = o || {}; var U = 88, V = 54, H = 96, b, w, s, c = o.cup;
    b = flatDoor(-56, H, 34, 72, '#93AB90', o.no || 3) + line('M4,' + H + ' V46 q0,-6 6,-6 H66 q6,0 6,-6 V0', '#7E8CA6', 6) + line('M3,' + H + ' V46 q0,-7 7,-7 H66 q5,0 5,-5 V0', '#D5DBE6', 1.4) + dial(38, 40, 2.3);
    w = r(-36, 20, 30, 30, '#fff', { s: 1, rx: 1 }) + '<path d="M-33,46 l8,-10 l5,5 l4,-4 l7,9 Z" fill="#8DA3C4"/>' + [0, 1, 2].map(function (i) { return '<circle cx="' + (10 + i * 12) + '" cy="34" r="2" fill="#6B7690"/>'; }).join('') + r(4, 28, 36, 3, '#C9B08F', { s: 1 });
    s = P.room(x, y, U, V, H, T.sage, b, w, [-46, 50, -40, 10]);
    if (c) { var u0 = c === 'away' ? -87 : 8, u1 = c === 'away' ? -61 : 66, v0 = c === 'away' ? -50 : 26, v1 = c === 'away' ? -4 : 52; s += P.shade(x, y, u0 - 1, u1 + 1, v0 - 2, v1, 0, .26) + box(x, y, u0, u1, v0, v1, 3, 78, { t: '#D9BE9A', l: '#C3A27C', r: '#A48460' }, { R: 3 }) + (c === 'away' ? '' : g(onU(x, y, v0, 78), pr(u0 + 4, 6, (u1 - u0) / 2 - 6, 64, '#D3B48E', 2) + pr((u0 + u1) / 2 + 2, 6, (u1 - u0) / 2 - 6, 64, '#D3B48E', 2) + line('M' + ((u0 + u1) / 2 - 5) + ',36 v7 M' + ((u0 + u1) / 2 + 5) + ',36 v7', '#5A4B3A', 1.8))); }
    return s;
  };

  K.WaterMeter = function (x, y, o) {
    o = o || {}; var k = o.s || 1, d = String(o.num || '0214').split(''), i, s = '', G = P.lin(-62, 62, [[0, '#8DBDB6'], [.55, '#5E9698'], [1, '#47787B']]), S = P.lin(0, 0, [[0, '#F4F6FA'], [.35, '#C9D1DF'], [1, '#8F9CB4']], 6, 42);
    s = '<defs>' + G.d + S.d + '</defs><rect x="-128" y="6" width="256" height="36" rx="7" fill="url(#' + S.id + ')" stroke="#7E8CA6" stroke-width="1.4"/><rect x="-96" y="-1" width="20" height="50" rx="5" fill="#AEB9CC" stroke="#7E8CA6" stroke-width="1.4"/><rect x="76" y="-1" width="20" height="50" rx="5" fill="#AEB9CC" stroke="#7E8CA6" stroke-width="1.4"/>';
    s += '<ellipse cx="3" cy="6" rx="68" ry="68" fill="#1B2B4D" fill-opacity=".18" filter="url(#soft2)"/><circle r="66" fill="url(#' + G.id + ')" stroke="#3B6668" stroke-width="1.6"/><circle r="53" fill="#fff" stroke="#3B6668" stroke-width="1.2"/><path d="M-44,-20 A48,48 0 0 1 -8,-47" fill="none" stroke="#fff" stroke-opacity=".9" stroke-width="3" stroke-linecap="round"/>';
    for (i = 0; i < 4; i++) s += '<rect x="' + (-42 + i * 21.4) + '" y="-23" width="19.8" height="28" rx="3" fill="#2F3A52"/>' + (o.off ? '' : '<text class="sign" x="' + (-32.1 + i * 21.4) + '" y="-1.6" text-anchor="middle" style="letter-spacing:0;font:700 22px Nunito,sans-serif;fill:#fff">' + (d[i] || '') + '</text>');
    s += '<circle cx="0" cy="28" r="10.5" fill="#F4F6FA" stroke="#8F9CB4" stroke-width="1"/>' + line('M0,28 L5,21', '#A06353', 2.4) + '<circle cx="0" cy="28" r="2" fill="#A06353"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + k + ')">' + s + '</g>';
  };
})();
