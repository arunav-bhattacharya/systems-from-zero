/* iso-objects 25ce3ab40585: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A museum, a theater and a newsroom, in the style of pro.js. PRO.K:
   MuseumHall {}            a hall of a museum with four pictures and two short walls between them
   PhotoSign {no}           a sign on a post: photos are OK; no: 1 = no photos
   CoatCheck {gone}         the coat check of a theater: eight coats with number tags on a rail; gone: the number of a coat that is not there, 0 to 7
   NewsRoom {}              the room of a newspaper: three front pages on the wall, a clock, a window
   Newspaper {}             a newspaper that lies flat
   MapTable {}              a table with a street map and three ways on it
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, box = P.box, r = P.r, n = P.n, ln = P.stroke;
  // a hall of a museum with four pictures and two short walls between them
  K.MuseumHall = function (x, y) {
    var fr = function (u, h, w, H, a, b, c) { return P.hang(u, h, w, H, 2) + r(u, h, w, H, '#D8C6A4', { s: 1, w: .9, rx: 1 }) + r(u + 3, h + 3, w - 6, H - 6, a) + '<path d="M' + (u + 3) + ',' + (h + H - 3) + ' v-' + n(H * .3) + ' q' + n(w * .22) + ',-' + n(H * .3) + ' ' + n(w * .45) + ',-3 q' + n(w * .2) + ',-' + n(H * .16) + ' ' + n(w * .55 - 6) + ',2 v' + n(H * .3 + 1) + ' Z" fill="' + b + '"/><circle cx="' + n(u + w * .7) + '" cy="' + n(h + H * .3) + '" r="' + n(H * .1) + '" fill="' + c + '"/>'; };
    var w = fr(-124, 16, 44, 33, '#DCE6F0', '#8FAE94', '#E8D9B4') + fr(-26, 14, 30, 42, '#EFE0DA', '#B98F8C', '#FFFFFF') + fr(6, 14, 20, 26, '#E6E0EE', '#84749B', '#FFFFFF') + fr(62, 18, 52, 36, '#E3ECEA', '#5E9698', '#F0DCC0'), C = { t: '#FFFFFF', l: '#EDF0F6', r: '#D5DCE9' };
    return P.room(x, y, 134, 76, 98, T.blue, w, '', null) + [-46, 44].map(function (u) { return box(x, y, u - 2, u + 2, 22, 75, 0, 74, C); }).join('');
  };
  // a sign on a post: photos are OK; no: 1 = no photos
  K.PhotoSign = function (x, y, o) {
    var no = o && o.no, c = no ? '#C07F6E' : '#5F8F6B', Y = y - 46;
    return '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="10" ry="4.6" fill="#AEB8CB" stroke="#8792A8" stroke-width=".9"/>' + ln('M' + n(x) + ',' + n(y - 1) + ' V' + n(Y + 12), '#8792A8', 2.6) + '<circle cx="' + n(x) + '" cy="' + n(Y) + '" r="16" fill="#fff" stroke="' + c + '" stroke-width="2.6"/><path d="M' + n(x - 9) + ',' + n(Y - 4) + ' h4 l2,-3 h6 l2,3 h4 v11 h-18 Z" fill="#5B7195" stroke="#5B7195" stroke-width="1" stroke-linejoin="round"/><circle cx="' + n(x) + '" cy="' + n(Y + 1.4) + '" r="3.3" fill="#fff"/>' + (no ? ln('M' + n(x - 11) + ',' + n(Y - 11) + ' L' + n(x + 11) + ',' + n(Y + 11), c, 2.8) : '<circle cx="' + n(x + 12) + '" cy="' + n(Y + 11) + '" r="6.4" fill="' + c + '"/>' + ln('M' + n(x + 9) + ',' + n(Y + 11) + ' l2.2,2.4 l4,-4.6', '#fff', 1.7));
  };
  // the coat check of a theater: eight coats with number tags on a rail; gone: the number of a coat that is not there, 0 to 7
  K.CoatCheck = function (x, y, o) {
    var C = ['#8DA3C4', '#C07F6E', '#93AB90', '#8A8F5C', '#A394B8', '#5E9698', '#D2B48C', '#7A8AA6'], b = r(-66, 12, 146, 4, '#C0AD95', { s: 1, rx: 1.6 }) + ln('M-66,24 H80', '#8792A8', 2);
    C.forEach(function (c, i) { if (o && o.gone === i) return; b += '<g transform="translate(' + (-56 + i * 18) + ' 31)">' + ln('M0,-4 q2.4,-.2 2.2,-2.2 q-.4,-1.6 -2.2,-1.4', '#5B6785', 1) + '<path d="M-1.8,-3 L1.8,-3 L6.4,-.4 Q7.6,.6 7.8,3 L8.4,19 L5.6,19.4 L5.2,8 L6,31 Q0,33.6 -6,31 L-5.2,8 L-5.6,19.4 L-8.4,19 L-7.8,3 Q-7.6,.6 -6.4,-.4 Z" fill="' + c + '" stroke="#2C4273" stroke-opacity=".45" stroke-width=".7" stroke-linejoin="round"/><path d="M0,-2 V31 M-1.8,-3 L0,3 L1.8,-3" fill="none" stroke="#fff" stroke-opacity=".6" stroke-width=".8"/>' + r(2, 4, 4.6, 6, '#fff', { s: 1, w: .5, rx: 1 }) + '</g>'; });
    return P.room(x, y, 104, 66, 94, T.sage, b, P.view(-36, 14, 62, 40, 2), [-70, 66, -48, 26], { ground: 'wood' });
  };
  // the room of a newspaper: three front pages on the wall, a clock, a window
  K.NewsRoom = function (x, y) {
    var page = function (a, c) { return P.hang(a, 14, 38, 50, 2) + r(a, 14, 38, 50, '#fff', { s: 1, rx: 1 }) + r(a + 4, 18, 30, 6, '#46536E', { rx: .8 }) + r(a + 4, 28, 14, 14, c, { rx: .8 }) + ln('M' + (a + 21) + ',30 h13 M' + (a + 21) + ',35 h13 M' + (a + 21) + ',40 h13 M' + (a + 4) + ',47 h30 M' + (a + 4) + ',52 h30 M' + (a + 4) + ',57 h20', '#B9C1D0', 1.6); };
    return P.room(x, y, 118, 70, 92, T.navy, page(-84, '#A9BEDC') + page(-32, '#D9B8AC') + page(20, '#B9CDB6') + '<circle cx="86" cy="30" r="13" fill="#fff" stroke="#5B7195" stroke-width="2.4"/>' + ln('M86,30 V21 M86,30 l6,4', '#2C4273', 2), P.glass(-40, 18, 56, 40, '#D5E4F0') + ln('M-12,18 V58', '#fff', 1.8) + r(-42, 58, 60, 3, '#fff', { s: 1 }), null);
  };
  // a newspaper that lies flat
  K.Newspaper = function (x, y) {
    var F = function (a, c) { return P.face(a.map(function (p) { return Q(x, y, p[0], p[1], 2.6); }), c); };
    return P.shade(x, y, -17, 17, -12, 12, 0, .2) + box(x, y, -17, 17, -12, 12, 0, 2.4, { t: '#FBFAF7', l: '#E4DFD5', r: '#D3CDC1' }) + F([[-13, -9], [13, -9], [13, -5], [-13, -5]], '#3A4F7E') + F([[-13, -2], [-1, -2], [-1, 8], [-13, 8]], '#C9D3E6') + [-1.4, 1.6, 4.6, 7.6].map(function (v) { var a = Q(x, y, 2, v, 2.7), b = Q(x, y, 13, v, 2.7); return ln('M' + n(a[0]) + ',' + n(a[1]) + ' L' + n(b[0]) + ',' + n(b[1]), '#B9C1D0', 1.2); }).join('');
  };
  // a table with a street map and three ways on it
  K.MapTable = function (x, y) {
    var s = P.shadow(x, y, -38, 38, -20, 20), D = { t: '#E9DDCD', l: '#D6C5AF', r: '#C0AD95' }, L = function (a, c, w) { return ln('M' + a.map(function (q) { var p = Q(x, y, q[0], q[1], 32.2); return n(p[0]) + ',' + n(p[1]); }).join(' L'), c, w); };
    [[-33, 15], [33, 15], [-33, -15], [33, -15]].forEach(function (q) { s += box(x, y, q[0] - 2, q[0] + 2, q[1] - 2, q[1] + 2, 0, 28, D, { R: 1 }); });
    s += box(x, y, -38, 38, -20, 20, 28, 31.6, D, { R: 4 }) + P.plate(x, y, -30, 24, -15, 15, 32, '#F6F8FB', { R: 2, e: 1 });
    [[[-26, 8], [20, 8]], [[-26, -4], [20, -4]], [[-14, -12], [-14, 12]], [[8, -12], [8, 12]]].forEach(function (a) { s += L(a, '#D3D8E3', 1.6); });
    return s + L([[-26, 8], [-14, 8], [-14, -4], [8, -4], [8, -12]], '#C07F6E', 2.4) + L([[-24, -4], [8, -4], [8, 8], [20, 8]], '#2C4273', 2.4) + L([[-14, -12], [-14, 8], [-2, 8]], '#5C8A67', 2.4);
  };
})();
