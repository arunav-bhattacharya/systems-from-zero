/* iso-objects c06065c6cab7: a copy from the store (iso.py pull). Change it in the store, not here. */
/* A railway station and its tickets, in the style of pro.js. PRO.K:
   TicketMachine {kind}               a ticket machine; its front looks to the left and down; kind: 'old' = a small display, keys and slots; else a new one with a large screen and a card reader
   StationHall {}                     the empty hall of a railway station: glass doors, a board with the departures, a sign with a train, a window
   TrainTicket {title, to, icon, s}   a ticket from the front, 252 wide, (x, y) is its middle; title: its first line ('Ticket'), to: its second line, 12 signs at most; icon: 'city' = houses, else an airplane; s: its size
   The projection: u right and down, v right and up, z up. A Figure is 78 high. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, mix = P.mix, ln = P.stroke;
  var pr = function (x, y, w, h, f, R) { return r(x, y, w, h, f, { s: 1, w: .7, rx: R }); };
  var PLANE = 'M9.6,0 Q9.6,-1.5 7.4,-1.5 H3 L-1,-7.6 H-3.2 L-1.4,-1.5 H-5.6 L-7.4,-4 H-9 L-8,0 L-9,4 H-7.4 L-5.6,1.5 H-1.4 L-3.2,7.6 H-1 L3,1.5 H7.4 Q9.6,1.5 9.6,0 Z';
  // a ticket machine; its front looks to the left and down; kind: 'old' = a small display, keys and slots; else a new one with a large screen and a card reader
  K.TicketMachine = function (x, y, o) {
    o = o || {}; var old = o.kind === 'old', H = old ? 78 : 86, V = 11, U = 18, C = old ? { t: '#E4DFCF', l: '#CFC8B2', r: '#A69E85' } : { t: '#5F79AD', l: '#3F5788', r: '#2C4273' }, i, j, f = '';
    var s = P.shadow(x, y, -U, U, -V, V) + box(x, y, -U - 1, U + 1, -V - 1, V + 1, 0, 5, { t: '#8793AC', l: '#6B7690', r: '#525D77' }, { f: 0 }) + box(x, y, -U, U, -V, V, 5, H, C, { R: 4 });
    if (old) {
      f = pr(-13, 7, 26, 12, '#C9D8BC', 1.4) + ln('M-10,11.4 h13 M-10,15 h8', '#5E7352', 1.3);
      for (i = 0; i < 4; i++) for (j = 0; j < 3; j++) f += pr(-13 + j * 5.6, 24 + i * 5.4, 4.4, 4, '#F4F1E8', .9);
      f += pr(6.4, 24, 6.6, 9, '#8A8470', 1) + ln('M9.7,26 v5', '#3E3A2E', 1.1) + r(6.4, 37, 6.6, 3, '#8A8470', { rx: .8 }) + pr(-11, 52, 22, 9, '#6F6957', 1.6) + r(-9, 57, 18, 3, '#EDE8DA', { rx: .8 });
    } else {
      f = pr(-14, 7, 28, 34, '#EAF1FA', 2) + r(-11, 10, 22, 7.4, '#8DA3C4', { rx: 1.4 }) + r(-11, 20, 22, 7.4, '#C6D4E8', { rx: 1.4 }) + r(-11, 30, 22, 7.4, '#C6D4E8', { rx: 1.4 }) + '<g transform="translate(-6.6 13.7) scale(.27)"><path d="' + PLANE + '" fill="#fff"/></g>';
      f += pr(3, 46, 10, 7, '#1F2A44', 1.2) + ln('M5.4,49.6 h5', '#8FB0DA', 1.1) + r(-12, 46, 10, 3, '#22335C', { rx: .8 }) + pr(-11, 60, 22, 9, '#22335C', 1.6) + r(-9, 65, 18, 3, '#DCE5F4', { rx: .8 });
    }
    return s + '<g transform="' + onU(x, y, -V, H) + '">' + f + '</g>';
  };
  // the empty hall of a railway station: glass doors, a board with the departures, a sign with a train, a window
  K.StationHall = function (x, y) {
    var U = 118, V = 66, H = 118, g, w, i;
    g = pr(-40, 12, 80, 30, '#2C4273', 2) + [0, 1, 2].map(function (i) { return ln('M-34,' + (19.5 + i * 8) + ' h8 M-20,' + (19.5 + i * 8) + ' h' + [28, 22, 32][i] + ' M26,' + (19.5 + i * 8) + ' h7', '#C6D4E8', 1.9); }).join('');
    g += P.view(62, 16, 44, 40, 2);
    w = P.glassDoor(-42, 34, 56, H, '#F7F5F1', '#A9C1DE') + pr(-28, 12, 28, 15, '#5E9698', 2) + '<g transform="translate(-14 19.6)"><rect x="-6" y="-5" width="12" height="8.4" rx="2" fill="#fff"/><rect x="-4.2" y="-3.4" width="3.6" height="3" fill="#5E9698"/><rect x=".6" y="-3.4" width="3.6" height="3" fill="#5E9698"/>' + ln('M-5,5.4 h10', '#fff', 1.2) + '</g>';
    return P.room(x, y, U, V, H, T.teal, g, w, null);
  };
  // a ticket from the front, 252 wide, (x, y) is its middle; title: its first line ('Ticket'), to: its second line, 12 signs at most; icon: 'city' = houses, else an airplane; s: its size
  K.TrainTicket = function (x, y, o) {
    o = o || {}; var z = o.s || 1, to = o.to === undefined ? 'City' : o.to, city = o.icon === 'city', B = 'font:650 22px Nunito,Inter,sans-serif;fill:#24314F', GREEN = '#5C8A67';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + z + ')"><path d="M-118,-42 H118 a8,8 0 0 1 8,8 V-10 a10,10 0 0 0 0,20 V34 a8,8 0 0 1 -8,8 H-118 a8,8 0 0 1 -8,-8 V10 a10,10 0 0 0 0,-20 V-34 a8,8 0 0 1 8,-8 Z" fill="#fff" stroke="' + GREEN + '" stroke-width="1.6"/><path d="M62,-34 V34" stroke="#B9C1D0" stroke-width="1.6" stroke-dasharray="4 5"/>' + '<text x="-104" y="-8" style="' + B + '">' + (o.title || 'Ticket') + '</text><text x="-104" y="24" style="' + B.replace('650', '500') + '">' + to + '</text>' + '<g transform="translate(' + (city ? 88 : 91) + ' 0) scale(' + (city ? 1.7 : 1.8) + ')">' + (city ? '<path d="M-9,8 V-1 h6 V8 Z M-1.4,8 V-9 h5 V8 Z M5.2,8 V-4 h4.4 V8 Z" fill="' + GREEN + '" stroke="' + GREEN + '" stroke-width=".6" stroke-linejoin="round"/>' : '<path d="' + PLANE + '" fill="' + GREEN + '"/>') + '</g></g>';
  };
})();
