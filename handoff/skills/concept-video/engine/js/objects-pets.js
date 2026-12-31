/* iso-objects a9fcf4d6d6d6: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A dog and the practice of an animal doctor, in the style of pro.js. PRO.K:
   Dog {flip, lift, red}              a dog that stands, from the side, 34 high, it looks to the right; flip: 1 = to the left; lift: 1 = it holds one front leg up; red: 1 = a red spot on that paw
   PetTable {dog}                     the table of the room below; dog: the options of a Dog that stands on it. The object of the store is VetTable
   PetRoom {kind, tone, dog, table}   a room of an animal doctor with its table; kind: 'care' = brushes and towels, 'doc' = an X-ray and bottles; tone: the colour of the walls; dog: the options of a Dog on the table; table: 0 = no table
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke, shadow = P.shadow;
  // a dog that stands, from the side, 34 high, it looks to the right; flip: 1 = to the left; lift: 1 = it holds one front leg up; red: 1 = a red spot on that paw
  K.Dog = function (x, y, o) {
    o = o || {}; var C = '#C99A6B', D = '#A97B50', E = '#7E5A39', LT = '#F3E4CF', a = P.lin(-22, 20, [[0, '#B98A5C'], [.5, '#CFA274'], [1, '#D8AE83']]), s = '', st = ' stroke="' + E + '" stroke-width=".8" stroke-linejoin="round" stroke-linecap="round"';
    var leg = function (d, f) { return '<path d="' + d + '" fill="' + f + '"' + st + '/>'; }, sole = function (cx, cy) { return '<path d="M' + (cx - 3) + ',' + (cy - 3.4) + ' q3.4,-1.4 5.4,0 q2.6,.8 2.4,2.6 q-.2,.9 -1.4,.9 h-5.6 q-1.4,0 -1.2,-1.6 Z" fill="' + LT + '"' + st + '/>'; };
    s += '<ellipse cx="1" cy="0" rx="25" ry="5" fill="#1B2B4D" fill-opacity=".2" filter="url(#soft2)"/><defs>' + a.d + '</defs>';
    // the far legs
    s += leg('M-12,-15 L-9.6,-8 L-11,-2 h4.6 L-5,-8.4 L-5.4,-15 Z', D) + sole(-8.6, -.6) + leg('M7,-14 L7.4,-2 h4.4 L13,-14 Z', D) + sole(9.8, -.6);
    // the tail, the body
    s += '<path d="M-18.6,-23.6 C-25,-25 -28.6,-30 -28.4,-36.6 C-28.2,-38.6 -25.8,-38.6 -25.4,-36.8 C-24.6,-32 -21.6,-29 -16.6,-28 Z" fill="' + C + '"' + st + '/>';
    s += '<path d="M-19.6,-24.6 C-15,-29.4 -6,-27.6 2,-28 C6,-28.4 9,-31 11,-35.4 L22,-30 C20.6,-25 19.8,-20 17,-15.4 C13.6,-10.6 6,-12.4 -1,-13.4 C-8,-14.4 -11,-11.4 -16.6,-12 C-22,-13 -23,-20.4 -19.6,-24.6 Z" fill="url(#' + a.id + ')"' + st + '/>';
    s += '<path d="M19.6,-23 C18.6,-18.6 16.6,-14.6 13.4,-13.4 C11.4,-17 13.4,-22.6 16.6,-25.4 Z" fill="' + LT + '"/>';
    // the near legs
    s += leg('M-20.4,-20 C-14,-23.4 -9,-18.4 -10.4,-13 L-13.4,-8.6 L-12.6,-2 h-4.8 L-19,-9 C-21.4,-12.6 -22.4,-17 -20.4,-20 Z', C) + sole(-15, 0);
    if (o.lift) s += leg('M10.4,-19 C14,-20.4 17.4,-18 17,-14.4 L21.4,-11.6 L18.4,-7 L11.6,-11.4 C9.4,-13.4 9,-17 10.4,-19 Z', C) + '<path d="M18,-7.2 q1,-3.6 3.6,-4.6 q3,.6 2.8,3.4 q-.4,3 -3,3.4 q-2.6,0 -3.4,-2.2 Z" fill="' + (o.red ? '#D98A78' : LT) + '"' + st + '/>';
    else s += leg('M10.6,-20 C14.6,-21 17.4,-18.4 16.8,-14 L15.6,-2 h-4.8 L10.4,-12 C9.4,-14.6 9.2,-18 10.6,-20 Z', C) + sole(13.6, 0) + (o.red ? '<ellipse cx="15.2" cy="-2.2" rx="2.6" ry="1.7" fill="#C0584A"/>' : '');
    // the head: skull, muzzle, ear, eye, collar
    s += ln('M10.4,-31 Q15.6,-24.6 21.4,-25.4', '#2C4273', 2.6) + '<circle cx="19.6" cy="-23.6" r="1.7" fill="#E3C27A" stroke="#A3803F" stroke-width=".5"/>';
    s += '<path d="M11.6,-37 C11.6,-43.6 17,-46.4 22,-44.8 C25,-43.8 26.6,-41.4 27.6,-39.4 L34.6,-37.6 C36.8,-36.8 36.8,-33.4 34.8,-32 C31.4,-29.8 26.4,-29.4 22.4,-29.2 C15.6,-29 11.6,-31.8 11.6,-37 Z" fill="url(#' + a.id + ')"' + st + '/>';
    s += '<path d="M27.6,-35.4 C30,-37.4 33,-37.6 35.4,-36.6 C36.6,-35 36.2,-33 34.8,-32 C32,-30.2 28.6,-29.7 25.4,-29.4 C25.2,-31.6 26,-34 27.6,-35.4 Z" fill="' + LT + '"/>' + ln('M34.4,-33.4 Q31.4,-31.6 28.6,-32.4', E, .9);
    s += '<path d="M33.2,-38.2 q3.4,-.4 3.8,1.4 q0,2 -2.2,2.2 q-1.8,-.8 -1.6,-3.6 Z" fill="#3A2C26"/><circle cx="25.4" cy="-38.4" r="1.35" fill="#2F2624"/><circle cx="25.9" cy="-38.9" r=".42" fill="#fff"/>' + ln('M23.6,-41.2 q1.6,-1 3,-.2', E, .8);
    s += '<path d="M14.2,-43.2 C9.4,-42.4 7.4,-35 9,-30.4 C10.2,-27.6 14.4,-28.4 16,-31.4 C17.6,-34.6 18.6,-39.4 17.6,-42.2 C16.8,-43.8 15.6,-43.6 14.2,-43.2 Z" fill="' + D + '"' + st + '/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + s + '</g>';
  };
  var STEEL = { t: '#E3E9F1', l: '#B4C0D2', r: '#8B9AB3' };
  // the table of the room below; dog: the options of a Dog that stands on it. The object of the store is VetTable
  K.PetTable = function (x, y, o) {
    o = o || {}; var s = shadow(x, y, -34, 34, -14, 14), p = Q(x, y, 0, 0, 33.5);
    s += box(x, y, -20, 20, -8, 8, 0, 3.4, { t: '#8792A8', l: '#7683A0', r: '#5A6884' }, { R: 3 }) + box(x, y, -5, 5, -4, 4, 3, 29, STEEL, { R: 2 }) + box(x, y, -34, 34, -14, 14, 28, 32, STEEL, { R: 4 }) + P.plate(x, y, -31, 31, -11.4, 11.4, 32.2, '#C5DAD8', { R: 3 });
    return s + (o.dog ? K.Dog(p[0], p[1] + 2, o.dog) : '');
  };
  // a room of an animal doctor with its table; kind: 'care' = brushes and towels, 'doc' = an X-ray and bottles; tone: the colour of the walls; dog: the options of a Dog on the table; table: 0 = no table
  K.PetRoom = function (x, y, o) {
    o = o || {}; var U = 80, V = 50, H = 84, c = P.T[o.tone || 'teal'], paw = function (cx, cy, k, f) { return '<g transform="translate(' + cx + ' ' + cy + ') scale(' + k + ')" fill="' + f + '"><path d="M0,-1 C5,-1 8,4 7,7 C6,10 2.4,8.6 0,8.6 C-2.4,8.6 -6,10 -7,7 C-8,4 -5,-1 0,-1 Z"/><ellipse cx="-8" cy="-2.6" rx="2.4" ry="3.4" transform="rotate(-24 -8 -2.6)"/><ellipse cx="-3.2" cy="-7" rx="2.4" ry="3.6"/><ellipse cx="3.2" cy="-7" rx="2.4" ry="3.6"/><ellipse cx="8" cy="-2.6" rx="2.4" ry="3.4" transform="rotate(24 8 -2.6)"/></g>'; };
    var b = P.hang(-70, 12, 28, 28, 2) + r(-70, 12, 28, 28, c.m, { rx: 4 }) + paw(-56, 26, 1.05, '#fff'), w = P.view(-34, 14, 52, 34, 2);
    if (o.kind === 'doc') b += P.hang(-26, 12, 36, 34, 2) + r(-26, 12, 36, 34, '#33456B', { rx: 2 }) + ln('M-14,18 L-8,28 L-13,40', '#DCE7F5', 3.6) + ln('M0,18 L4,28 L-1,40', '#DCE7F5', 3.6) + '<circle cx="-8" cy="28" r="2.8" fill="#DCE7F5"/><circle cx="4" cy="28" r="2.8" fill="#DCE7F5"/>' + P.hang(26, 14, 44, 28, 2) + r(26, 14, 44, 28, '#F6F8FB', { s: 1, rx: 1.8 }) + r(28.6, 16.6, 18, 22.8, '#CFE0E4', { rx: 1 }) + r(49.4, 16.6, 18, 22.8, '#CFE0E4', { rx: 1 }) + P.bottles(29.6, 38, [[12, '#8DA3C4'], [15, '#C48C7D']]) + P.bottles(50.6, 38, [[14, '#7FB3AC'], [11, '#D9C7AC']]);
    else b += r(-28, 36, 92, 2.8, '#C0A47F', { rx: .8 }) + P.bottles(-24, 36, [[14, '#7FB3AC'], [11, '#A9BEDC'], [15, '#D9C7AC']]) + r(8, 25, 22, 11, '#EFEBE4', { s: 1, rx: 1.6 }) + r(10, 21, 18, 5, '#A9BEDC', { s: 1, rx: 1.6 }) + ln('M42,38.8 v9 M52,38.8 v9 M62,38.8 v9', '#8A7A62', 1) + r(39, 47, 6, 15, '#C48C7D', { rx: 2 }) + r(49.4, 47, 5.4, 12, '#6E86AB', { rx: 2 }) + r(59, 47, 6, 15, '#93AB90', { rx: 2 });
    var s = P.room(x, y, U, V, H, c, b, w, 0, { ground: 'tile' }), t = Q(x, y, 18, 4);
    return s + (o.table === 0 ? '' : K.PetTable(t[0], t[1], { dog: o.dog }));
  };
})();
