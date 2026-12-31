/* iso-objects cd2deadf0416: a copy from the store (iso.py pull). Change it in the store, not here. */
/* Food and things of a kitchen, in the style of pro.js. PRO.K:
   Vegetables {}            a cabbage, a tomato and carrots that nobody cut yet
   MealBox {open, no}       a cardboard box with the food for one dinner; open: 1 = its lid is up; no: 1 to 4 people as signs on its label
   IngredientBag {kind}     a paper bag with one ingredient; kind: veg, rice, sauce
   CurryPlate {empty}       a plate with rice and curry; empty: 1 = the clean plate
   BreadRolls {}            three bread rolls
   DoughBowl {}             a bowl with dough
   AppleCake {flat}         a round apple cake on a plate; flat: 1 = it did not rise
   JamJar {label, fill, open, s}   a jar of jam; label: 1 = with a label; fill: the colour of the jam; open: 1 = no lid
   KnifeRail {}             four knives on a rail for a wall
   LeftoverPlate {left}     a plate that comes back from a table; left: how much food is on it, 0 to 1
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, box = P.box, onU = P.onU, r = P.r, n = P.n, ln = P.stroke;
  var CARD = { t: '#EADBC6', l: '#DCC7A9', r: '#C3AA86' }, CRUST = ' stroke="#9A7342" stroke-width=".9" stroke-linejoin="round"';
  var at = function (x, y, s, k) { return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (k && k !== 1 ? ' scale(' + k + ')' : '') + '">' + s + '</g>'; };
  // a cabbage, a tomato and carrots that nobody cut yet
  K.Vegetables = function (x, y) {
    return at(x, y, '<ellipse cx="0" cy="2" rx="24" ry="6.6" fill="#1B2B4D" fill-opacity=".12"/><path d="M-20,-2 C-24,-11 -14,-15 -9,-12 C-4,-16 3,-9 -1,-2 C-6,3 -16,3 -20,-2 Z" fill="#93AB90" stroke="#5E7A5C" stroke-width=".9"/>' + ln('M-10,-1 v-8 M-15,-3 q1,-5 4,-7', '#5E7A5C', .9) + '<circle cx="6" cy="-4" r="6.4" fill="#C07F6E" stroke="#8E4F41" stroke-width=".9"/>' + ln('M6,-10 q1,-3 3,-3', '#5E7A5C', 1.4)) + K.Veg(x + 14, y + 3);
  };
  // a cardboard box with the food for one dinner; open: 1 = its lid is up; no: 1 to 4 people as signs on its label
  K.MealBox = function (x, y, o) {
    o = o || {}; var a = 22, b = 15, z = 24, s = P.shadow(x, y, -a, a, -b, b), i, c, m = Math.min(4, o.no || 0), l = '';
    if (o.open) s += '<path d="' + P.poly([Q(x, y, -a + 1, b, z), Q(x, y, a - 1, b, z), Q(x, y, a - 1, b + 8, z + 17), Q(x, y, -a + 1, b + 8, z + 17)], 2) + '" fill="#E2D0B6" stroke="#96825F" stroke-width=".9" stroke-linejoin="round"/>';
    s += box(x, y, -a, a, -b, b, 0, z, CARD, { R: 2 }) + (o.open ? P.well(x, y, -a + 1.6, a - 1.6, -b + 1.6, b - 1.6, z, 12, 1.6, '#8D7455', '#A98F6D') : '');
    for (i = 0; i < m; i++) { c = n((i - (m - 1) / 2) * 7.6); l += '<circle cx="' + c + '" cy="9.2" r="1.9" fill="#2C4273"/><path d="M' + n(c - 2.9) + ',17 q0,-5 2.9,-5 q2.9,0 2.9,5 Z" fill="#2C4273"/>'; }
    return s + '<g transform="' + onU(x, y, -b, z) + '">' + r(-17, 5, 34, 14.6, '#fff', { s: 1, rx: 1.8 }) + (l || ln('M-12,10 h24 M-12,14.6 h16', '#B9C1D0', 1.8)) + '</g>';
  };
  // a paper bag with one ingredient; kind: veg, rice, sauce
  K.IngredientBag = function (x, y, o) {
    var k = (o || {}).kind || 'veg', c = { veg: ['#DDE6D6', '#93AB90'], rice: ['#F4EFE4', '#D9C7AC'], sauce: ['#EBD3CB', '#C07F6E'] }[k], s;
    s = '<ellipse cx="0" cy="0" rx="13" ry="4" fill="#1B2B4D" fill-opacity=".15"/><path d="M-10.6,-1 L-9.8,-24 h19.6 L10.6,-1 Q10.6,.6 9,1 Q0,3 -9,1 Q-10.6,.6 -10.6,-1 Z" fill="' + c[0] + '" stroke="#5F7396" stroke-width=".9" stroke-linejoin="round"/><path d="M-10,-24 v-2.8 q0,-1.4 1.4,-1.4 h17.2 q1.4,0 1.4,1.4 v2.8 Z" fill="' + c[1] + '" stroke="#5F7396" stroke-width=".9" stroke-linejoin="round"/>';
    if (k === 'veg') s += [[-5, -6, '#C98A5E'], [2, -9, '#93AB90'], [6, -4, '#C07F6E'], [-3, -13, '#93AB90'], [4, -15, '#C98A5E'], [-6, -17, '#C07F6E']].map(function (q) { return '<rect x="' + n(q[0] - 2.4) + '" y="' + n(q[1] - 2.4) + '" width="4.8" height="4.8" rx="1.2" fill="' + q[2] + '"/>'; }).join('');
    else if (k === 'rice') s += ln('M-6,-6 l2,-1.4 M0,-5 l2.4,.6 M5,-8 l2,-1.4 M-4,-11 l2.4,.4 M2,-12 l2,-1.4 M-6,-16 l2,-1.2 M4,-17 l2.4,.4', '#B79A68', 1.6);
    else s += '<path d="M0,-19 C5,-12 5.6,-10 5.6,-7.6 A5.6,5.6 0 0 1 -5.6,-7.6 C-5.6,-10 -5,-12 0,-19 Z" fill="#C07F6E"/>';
    return at(x, y, s);
  };
  // a plate with rice and curry; empty: 1 = the clean plate
  K.CurryPlate = function (x, y, o) {
    var e = function (a, b, p, q, f, s) { return '<ellipse cx="' + a + '" cy="' + b + '" rx="' + p + '" ry="' + q + '" fill="' + f + '"' + (s ? ' stroke="#8792A8" stroke-width=".9"' : '') + '/>'; };
    return at(x, y, e(0, 1.4, 15, 6.8, '#CBD2DF', 1) + e(0, 0, 15, 6.8, '#fff', 1) + e(0, 0, 10.6, 4.6, '#EEF1F6') + (o && o.empty ? '' : e(-3.6, -1.4, 5.4, 3, '#F6F0E2', 0) + '<path d="M-1,-2.6 q6,-3.6 10,1 q.6,4 -5,4.4 q-6,-.4 -5,-5.4 Z" fill="#C98A4E" stroke="#9A6A38" stroke-width=".7"/>' + e(3, -.8, 1.4, .9, '#93AB90') + e(6, .6, 1.4, .9, '#C07F6E')));
  };
  // three bread rolls
  K.BreadRolls = function (x, y) { return [[-10, -2], [9, -3], [0, 3]].map(function (q) { return at(x + q[0], y + q[1], '<ellipse cx="0" cy="1" rx="10" ry="3.4" fill="#1B2B4D" fill-opacity=".14"/><path d="M-9,-2 C-9,-9.6 9,-9.6 9,-2 C9,2.4 -9,2.4 -9,-2 Z" fill="#DDB077"' + CRUST + '/>' + ln('M-4,-5.6 q4,-2 8,0', '#F3DDB4', 1.8)); }).join(''); };
  // a bowl with dough
  K.DoughBowl = function (x, y) { return at(x, y, '<ellipse cx="0" cy="1" rx="13" ry="4.4" fill="#1B2B4D" fill-opacity=".16"/><path d="M-15,-11 C-14,-1 -8,2 0,2 C8,2 14,-1 15,-11 Z" fill="#A9BEDC" stroke="#5F7396" stroke-width=".9" stroke-linejoin="round"/><ellipse cx="0" cy="-11" rx="15" ry="5" fill="#DCE5F4" stroke="#5F7396" stroke-width=".9"/><path d="M-11.6,-11 C-11,-18 11,-18 11.6,-11 C8,-7.6 -8,-7.6 -11.6,-11 Z" fill="#EFDDB8" stroke="#B79A68" stroke-width=".8"/>'); };
  // a round apple cake on a plate; flat: 1 = it did not rise
  K.AppleCake = function (x, y, o) {
    var f = o && o.flat, h = f ? 4 : 14, c = f ? ['#B98F62', '#C9A57E'] : ['#E3C9A9', '#F1E0C6'], e = ' stroke="#8A6A48" stroke-opacity=".6" stroke-width=".9"', i, a, X, Y, s;
    s = '<ellipse cx="0" cy="1.4" rx="22" ry="10" fill="#CBD2DF" stroke="#8792A8" stroke-width=".9"/><ellipse cx="0" cy="0" rx="22" ry="10" fill="#fff" stroke="#8792A8" stroke-width=".9"/><path d="M-16,' + -h + ' v' + h + ' q16,9.6 32,0 v' + -h + ' Z" fill="' + c[0] + '"' + e + '/><ellipse cx="0" cy="' + -h + '" rx="16" ry="7" fill="' + c[1] + '"' + e + '/>';
    for (i = 0; i < 6; i++) { a = i / 6 * 6.283; X = n(Math.cos(a) * 9.4); Y = n(-h + Math.sin(a) * 4); s += '<ellipse cx="' + X + '" cy="' + Y + '" rx="3.6" ry="1.7" fill="' + (f ? '#A9835A' : '#D9A27E') + '" transform="rotate(' + n(a * 57.3) + ' ' + X + ' ' + Y + ')"/>'; }
    return at(x, y, s);
  };
  // a jar of jam; label: 1 = with a label; fill: the colour of the jam; open: 1 = no lid; s: its size
  K.JamJar = function (x, y, o) {
    o = o || {}; return at(x, y, '<ellipse cx="2" cy="1" rx="13" ry="5.4" fill="#17233F" fill-opacity=".18" filter="url(#soft2)"/><path d="M-11,-22 q0,-4 4,-5 h14 q4,1 4,5 V-3 q0,2 -2,2.8 q-9,3.4 -18,0 q-2,-.8 -2,-2.8 Z" fill="#E8EEF2" stroke="#53617F" stroke-opacity=".6" stroke-width=".9"/><path d="M-9.4,-20 q9.4,3 18.8,0 V-3.4 q0,1.2 -1.4,1.8 q-8,2.6 -16,0 q-1.4,-.6 -1.4,-1.8 Z" fill="' + (o.fill || '#A65A5E') + '"/><path d="M-7.4,-18 V-5" stroke="#fff" stroke-opacity=".5" stroke-width="1.8" stroke-linecap="round"/>' + (o.label ? '<path d="M-6,-15.4 q6,1.8 14,.4 V-6 q-8,1.6 -14,-.2 Z" fill="#fff" stroke="#8793AC" stroke-width=".6" stroke-linejoin="round"/><path d="M-3.4,-11.8 q4,.9 8.6,.2 M-3.4,-9 q3,.6 6,.2" stroke="#6E7A93" stroke-width="1" fill="none"/>' : '') + (o.open ? '' : '<path d="M-9,-31 V-26.6 q9,3 18,0 V-31 Z" fill="#6E86AB" stroke="#41506B" stroke-width=".8" stroke-linejoin="round"/><ellipse cy="-31" rx="9" ry="3" fill="#8DA3C4" stroke="#41506B" stroke-width=".8"/>'), o.s || 1);
  };
  // four knives on a rail for a wall; (x, y) is the point of the wall below its middle
  K.KnifeRail = function (x, y) {
    var s = P.hang(-25, 0, 50, 4, 1) + r(-25, 0, 50, 4, '#8A7A62', { s: 1, rx: 1.4 }), i, H = [16, 13, 18, 11], a;
    for (i = 0; i < 4; i++) { a = -20 + i * 12; s += r(a, 1, 4, 9, '#36425C', { rx: 1.4 }) + '<path d="M' + a + ',10 h4.4 v' + (H[i] - 4) + ' q-.4,4 -4.4,4.6 Z" fill="#D5DAE4" stroke="#6C7C96" stroke-width=".8" stroke-linejoin="round"/>'; }
    return '<g transform="' + onU(x, y, 0, 29) + '">' + s + '</g>';
  };
  // a plate that comes back from a table; left: how much food is on it, 0 to 1
  K.LeftoverPlate = function (x, y, o) {
    var l = o && o.left !== undefined ? o.left : .5, id = P.newId(), s = K.Dish(0, 0, {}), crumbs = '<circle cx="-3" cy="-.6" r="1" fill="#C9A67C"/><circle cx="3.4" cy="1" r=".8" fill="#C9A67C"/><circle cx="4.6" cy="-1.6" r=".7" fill="#BE6F5B"/>', food = K.Dish(0, 0, { dish: 'pasta' });
    if (l > 0 && l < 1) s += crumbs + '<clipPath id="' + id + '"><path d="M-9,-9 H' + n(-9 + 18 * l) + ' q-2.4,4 .4,8 l-1,7 H-9 Z"/></clipPath><g clip-path="url(#' + id + ')">' + food.replace(/<ellipse[^>]*>/g, '') + '</g>';
    else s = l ? food : s + crumbs;
    return at(x, y, s);
  };
})();
