/* The two places of this video, each at one place of the frame: the agency and the payment service at the left, the airline and the database
   wallets at the top right, the hotel and the database payouts at the bottom right. V.* draws them, so that each step looks the same. */
(function () {
  var k = KIT, part = k.part, draw = k.draw, label = k.label, arrow = k.arrow, halo = k.halo, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, BAD = k.BAD, TR = TRAVEL;
  var A = { x: 285, y: 392, k: 1.18 }, C = { x: 885, y: 236, k: .88 }, H = { x: 885, y: 490, k: .88 }, AGENT = { top: '#5877A8', topD: '#446091', hair: '#7A5238', long: 1 }, MATE = { top: '#5E7F6B', topD: '#4B6957', hair: '#2B2523', skin: '#8A5F47', skinD: '#744D38' };
  var ex = function (a, b) { return Object.assign({}, a, b); }, keep = function (o) { return ex({ cls: 'keep' }, o); };
  var V = window.V = { A: A, C: C, H: H, X: 1050, AGENT: AGENT, MATE: MATE };
  // the light around a room that the voice names: the shape of its tray, larger and soft
  V.glow = function (q) { return '<g transform="translate(' + q.x + ' ' + q.y + ') scale(' + q.k + ')"><path class="halo glow" d="' + TR.glow() + '"/></g>'; };
  // ---- the story
  V.nina = function (o, pose) { var x = 226, y = 408; return part(halo(x, y, 34, 16) + draw('Figure', x, y, 1.18, ex(k.CAST.Nina, { pose: pose || 'stand' })), keep(o)); };
  V.agency = function (o) { return part(V.glow(A) + draw('TravelAgency', A.x, A.y, A.k, { only: 'room' }), keep(o)); };
  V.agent = function (o, who) { return part(draw('Figure', 318, 378, A.k, ex(AGENT, ex({ flip: 1 }, who))), keep(ex({ cls: 'keep plain' }, o))); };
  V.desk = function (o, wrote) { return part(draw('TravelAgency', A.x, A.y, A.k, { only: 'desk', wrote: wrote }), keep(o)); };
  V.place = function (o, agentOff) { return V.agency(o) + V.agent(ex(o, agentOff ? { off: agentOff } : {})) + V.desk(o) + V.nina(o); };
  V.air = function (o) { return part(V.glow(C) + draw('AirDesk', C.x, C.y, C.k), keep(o)); };
  V.hotel = function (o) { return part(V.glow(H) + draw('HotelDesk', H.x, H.y, H.k), keep(o)); };
  V.names = function (o) { return part(label(0, 150, 'Airline', null, { left: V.X }), ex({ on: 1 }, o)) + part(label(0, 404, 'Hotel', null, { left: V.X }), ex({ on: 1 }, o)); };
  var seat = TR.seat(C.x, C.y, C.k), key = TR.key(H.x, H.y, H.k);
  V.seat = function (o, c) { return part(TR.mark(seat[0], seat[1], C.k, 11, 7, c || NAVY), keep(o)); };
  V.key = function (o, c) { return part(TR.mark(key[0], key[1], H.k, 11, 9.6, c || NAVY), keep(o)); };
  // ---- the state of one side, as a card at its right: kind = '' (white), 'ok' (green), 'bad' (brick). lock = 1: with a small lock
  V.lockSign = function (x, y, c) { return '<path d="M' + (x - 4.6) + ',' + (y - 1) + ' v-4 a4.6,4.6 0 0 1 9.2,0 v4" fill="none" stroke="' + c + '" stroke-width="2.2"/><rect x="' + (x - 8) + '" y="' + (y - 1.6) + '" width="16" height="12" rx="3.4" fill="' + c + '"/>'; };
  V.stat = function (x, y, t, kind, o, lock) {
    var w = k.tw(t) + 30 + (lock ? 26 : 0), s = '<rect class="' + (kind === 'ok' ? 'okb' : kind === 'bad' ? 'badb' : 'card') + '" x="' + x + '" y="' + (y - 20) + '" width="' + w + '" height="40" rx="13"/>';
    if (lock) s += '<g class="lk">' + V.lockSign(x + 24, y - 1, '#6C7F9F') + '</g>';
    return part(s + text(x + 15 + (lock ? 26 : 0), y + 8.2, t, { c: kind === 'ok' ? 'okt' : kind === 'bad' ? 'badt' : '' }), o);
  };
  V.s1 = function (t, kind, o, lock) { return V.stat(V.X, 200, t, kind, o, lock); };
  // the same card, with a thin line to the seat or to the key
  V.held = function (i, t, kind, o, lock) { var q = i === 1 ? seat : key, y = i === 1 ? 200 : 454; return part('<path class="lead" d="M' + V.X + ',' + y + ' H' + (V.X - 14) + ' L' + (q[0] + 14) + ',' + (q[1] + 7) + '"/>', ex(o, { now: o.now })) + V.stat(V.X, y, t, kind, o, lock); };
  V.s2 = function (t, kind, o, lock) { return V.stat(V.X, 454, t, kind, o, lock); };
  // ---- the four messages. to1 and to2 go to a side, from1 and from2 are the replies. Each has its text on its line
  var say = function (x, y, t, c) { return text(x, y, t, { a: 'middle', s: 'fill:' + c }); };
  V.to1 = function (t, o, c) { c = c || NAVY; return part(arrow('M494,352 H506 q14,0 14,-14 V229 q0,-14 14,-14 H714', [728, 215], c) + say(624, 201, t, c), ex({ cls: 'draw' }, o)); };
  V.from1 = function (t, o, c) { c = c || GREEN; return part(arrow('M724,262 H566 q-14,0 -14,14 V378 q0,14 -14,14 H508', [494, 392], c, { a: 180 }) + say(640, 293, t, c), ex({ cls: 'draw' }, o)); };
  V.to2 = function (t, o, c) { c = c || NAVY; return part(arrow('M494,432 H506 q14,0 14,14 V461 q0,14 14,14 H714', [728, 475], c) + say(630, 461, t, c), ex({ cls: 'draw' }, o)); };
  V.from2 = function (t, o, c) { c = c || GREEN; return part(arrow(o.soft ? 'M724,524 H456 q-14,0 -14,-14 V492' : 'M724,524 H480 q-14,0 -14,-14 V464', o.soft ? [442, 478] : [466, 450], c, { a: -90 }) + say(630, 553, t, c), ex({ cls: 'draw' }, o)); };
  // ---- the office book and the log: one card at one place, below the left side. V.line: the one line in it
  V.B = { x: 96, y: 526, w: 356, h: 96 };
  V.book = function (name, o) { var b = V.B; return part('<rect class="sheet" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="18"/>' + '<circle cx="' + (b.x + 28) + '" cy="' + (b.y + 27) + '" r="5" fill="#8DA3C4"/>' + text(b.x + 44, b.y + 35, name, { c: 'k' }), keep(o)); };
  V.line = function (t, o, mono) { var b = V.B; return part(k.hi(b.x + 12, b.y + 66, b.w - 24) + (mono ? k.mono(b.x + 28, b.y + 74, t) : text(b.x + 28, b.y + 74, t, { s: 'font-weight:650' })), keep(o)); };
  // ---- the software
  V.person = function () { return draw('Figure', 122, 454, 1.25, ex(k.CAST.Nina, { pose: 'phone' })); };
  V.user = function (o) { return part(halo(122, 454, 34, 16) + V.person() + label(122, 488, 'Nina'), keep(o)); };
  V.SV = { x: 196, y: 300, w: 284, h: 166 };
  V.service = function (o) { var q = V.SV; return part('<rect class="hl" x="' + (q.x - 7) + '" y="' + (q.y - 7) + '" width="' + (q.w + 14) + '" height="' + (q.h + 14) + '" rx="24"/>' + k.win(q.x, q.y, q.w, q.h, 'Payment service', 'serve', '#EDF1F8') + '<g transform="translate(' + (q.x + q.w / 2) + ' ' + (q.y + 108) + ')"><rect x="-96" y="-26" width="192" height="12" rx="6" fill="#DCE5F4"/><rect x="-96" y="-4" width="140" height="12" rx="6" fill="#E9EDF4"/><rect x="-96" y="18" width="166" height="12" rx="6" fill="#E9EDF4"/></g>', keep(o)); };
  V.db = function (i, name, o, h) { h = h || 170; var y = i === 1 ? 146 : 400; return part('<rect class="hl" x="735" y="' + (y - 7) + '" width="304" height="' + (h + 14) + '" rx="24"/>' + k.win(742, y, 290, h, name, 'data', i === 1 ? '#E9F1F1' : '#F0ECF5'), keep(o)); };
  V.row = function (i, j, a, b, o) { var y = (i === 1 ? 146 : 400) + 82 + j * 50; return part(k.hi(754, y, 266) + text(772, y + 8.2, a, { c: 'k' }) + text(1004, y + 8.2, b, { a: 'end' }), o); };
  V.lock = function (i, j, o) { var y = (i === 1 ? 146 : 400) + 82 + j * 50; return part(V.lockSign(866, y - 2, NAVY), keep(o)); };
})();
