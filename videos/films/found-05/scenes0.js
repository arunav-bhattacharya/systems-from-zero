/* Step 1, the opening in three parts: Alice at her desk, the screen "Payouts of the night", and behind the scene a motorway from above: eight lanes and one toll gate; beside the title a gate for each lane. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, d = T.d, c = d.c, s = '';
    var row = function (id, v, a, z, kind) { var q = { '': ['#FFFFFF', '#8EA3C6', '#17233F'], bad: ['#FBE9E3', '#C07F6E', T.CLAY], hope: ['#EEF3FB', '#8EA3C6', T.BLUE] }[kind || '']; return T.g(id, T.svg(d.box(x, v, w, 54, 12, q[0], 1.6, q[1])) + T.row(x + 18, v, 54, a, 23, { b: 1, c: q[2] }) + T.row(x + w - 128, v, 54, z, 31, { b: 2, c: q[2], w: 110, al: 'right' })); };
    s += row('st', y, 'start', '1:00') + row('e1', y + 64, 'end', '5:00') + row('e2', y + 64, 'her hope', '2:00', 'hope') + row('e3', y + 64, 'real end', '4:00', 'bad');
    s += row('b1', y + 128, 'the bank: until', '3:00') + T.g('b2', T.svg(d.box(x, y + 128, w, 82, 12, '#FBE9E3', 1.8, '#C07F6E')) + T.row(x + 18, y + 136, 32, 'the bank:', 22, { b: 1, c: T.CLAY }) + T.row(x + 18, y + 168, 34, 'closed since 3:00', 25, { b: 2, c: T.CLAY }));
    // what each shop gets
    s += T.g('sh', T.row(x, y + 232, 34, 'for each shop', 23, { b: 2 }) + [['Rosa', '$540'], ['Adam', '$20'], ['Eli', '$7'], ['...', '...']].map(function (q, i) { return T.svg(d.box(x, y + 274 + i * 54, w, 46, 9, '#F4F7FC', 1.1, '#B9C6DC')) + T.row(x + 18, y + 274 + i * 54, 46, q[0], 23, { b: 1 }) + T.row(x + w - 128, y + 274 + i * 54, 46, q[1], 24, { b: 2, w: 110, al: 'right' }); }).join(''));
    // the machine, and one that is four times as large
    var M = function (cx, top, z, fill) { return d.box(cx - 44 * z, top, 88 * z, 62 * z, 7 * z, fill, 1.8) + [0, 1].map(function (i) { return d.box(cx - 36 * z, top + (9 + i * 24) * z, 56 * z, 17 * z, 3 * z, '#FFFFFF', 1.3) + d.disc(cx + 31 * z, top + (17.5 + i * 24) * z, 4 * z, i ? '#FFFFFF' : '#7FB59B', 1.2); }).join(''); }, my = y + 232;
    s += T.g('m1', T.svg(M(x + w / 2, my + 50, 1, '#C9D1DF')) + T.row(x, my + 122, 32, 'her machine', 22, { b: 1, w: w, al: 'center' }));
    s += T.g('m4', T.svg(M(x + w / 2, my + 4, 2, c.mid)) + T.row(x, my + 134, 32, '4 times as big', 23, { b: 2, w: w, al: 'center' })) + T.g('pr', T.svg(d.box(x + 24, my + 176, w - 48, 52, 26, '#FFFFFF', 1.8, '#2E5FB4')) + T.row(x + 24, my + 176, 52, 'price: 4 x per hour', 23, { b: 2, c: T.BLUE, w: w - 48, al: 'center' }));
    [['t1', 'no part is broken', 242], ['t2', 'the result is right', 288]].forEach(function (q) { s += T.g(q[0], T.svg(T.tick(x + 26, my + q[2] + 20, 13)) + T.row(x + 52, my + q[2], 40, q[1], 24, { b: 1, c: OK })); });
    return s;
  };
  // eight lanes from above; the cars drive to the right
  var panel = function (B, T) {
    var d = T.d, c = d.c, x = B.x, w = B.w, s = '', y0 = B.y + 104, H = 58, gx = x + 214, i, j;
    var car = function (cx, cy, f, st) { return d.box(cx - 21, cy - 13, 42, 26, 8, f, 1.5, st) + d.box(cx + 3, cy - 9, 8, 18, 3, '#FFFFFF', .9, st) + d.box(cx - 15, cy - 9, 6, 18, 2.5, '#FFFFFF', .9, st); }, BL = ['#9DBBEA', '#2E5FB4'], RD = ['#EBB3A3', '#A5452C'], GN = ['#A9D6BB', '#2F7D55'];
    s += T.top('h1', '', 'One gate, eight lanes') + T.top('h2', '', 'A gate for each lane', OK);
    s += T.svg(d.box(x, y0, w, 8 * H, 10, '#E9EDF4', 1.6, '#8794AE'));
    s += T.g('rd', T.svg('<rect x="' + (gx - 106) + '" y="' + (y0 + 2) + '" width="106" height="' + (8 * H - 4) + '" fill="#F3CFC4"/>'));
    for (i = 1, j = ''; i < 8; i++) j += 'M' + (x + 6) + ' ' + (y0 + i * H) + 'H' + (x + w - 6); s += T.svg('<path d="' + j + '" stroke="#FFFFFF" stroke-width="3.4" stroke-dasharray="16 12" fill="none"/>');
    var Y = function (i) { return y0 + (i + .5) * H; }, far = '', near = '', gr = '';
    for (i = 0; i < 8; i++) { far += car(x + 32 + (i % 3) * 5, Y(i), BL[0], BL[1]); near += car(x + 92, Y(i), i % 2 ? BL[0] : RD[0], i % 2 ? BL[1] : RD[1]) + car(x + 156 + (i % 2) * 8, Y(i), RD[0], RD[1]); }
    s += T.g('fa', T.svg(far)) + T.g('ne', T.svg(near));
    // the wall with one open gate in lane four; the bar stands open along the lane
    var bo = function (cy, st) { return d.box(gx - 2, cy - 11, 34, 22, 5, '#FFFFFF', 1.8, st) + d.box(gx + 7, cy - 5, 16, 10, 2, '#CFE0F7', 1, st); }, bar = function (cy, st) { return d.line('M' + (gx + 30) + ' ' + cy + 'H' + (gx + 62), st, 5); };
    s += T.g('g1', T.svg(d.box(gx, y0 - 8, 15, 3 * H + 8, 3, '#8794AE', 1.6) + d.box(gx, y0 + 4 * H, 15, 4 * H + 8, 3, '#8794AE', 1.6) + bo(y0 + 3 * H, '#33456B') + bar(y0 + 3 * H, '#2F7D55'))) + T.g('go', T.svg(car(x + 162, Y(3), BL[0], BL[1])));
    s += T.g('em', T.row(gx + 30, y0 + 5 * H + 6, 34, 'empty', 23, { b: 1, c: T.MUT, w: 90, al: 'center' }));
    for (i = 0; i < 8; i++) gr += car(x + 42 + (i * 5 % 4) * 9, Y(i), GN[0], GN[1]) + car(x + 142 + (i * 3 % 4) * 9, Y(i), GN[0], GN[1]) + car(gx + 84 + (i * 7 % 4) * 6, Y(i), GN[0], GN[1]);
    for (i = 0, j = ''; i < 8; i++) j += bo(y0 + i * H + 1, '#2F7D55') + bar(y0 + i * H + 1, '#2F7D55'); s += T.g('gg', T.svg(gr)) + T.g('g8', T.svg(j));
    return s;
  };
  sc = k.scr({ id: 'f5', open: 1, pair: 'alice-office', clean: 1, title: 'Payouts of the night', tag: 'Alice, developer', sad: [4, '@still'], three: [4, '@job'], off: [6, '@video'], ray: [1, '@one'], x: 420, wide: 330, panelWidth: 345, shift: { x: 96 }, fade: 570,
    cue: { want: ['One hour', [4, '@hour']], got: ['Three hours', [4, '@three']] }, body: body, panel: panel });
  var on = function (id, b, w, lead) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 260, lead || 0]]); }, tw = function (id, b, w, b2, w2) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 260], [b2, w2, { o: 0 }, 160]]); };
  on('st', 1, '@one'); tw('sh', 1, '@shop', 3, '@alice'); tw('e1', 2, '@four', 4, '@hopes'); tw('b1', 2, '@bank', 2, '@three'); on('b2', 2, '@three'); tw('m1', 3, '@alice', 3, '@machine'); sc.play('m4', { x: 40, o: 0 }, [[3, '@machine', { x: 0, o: 1 }, 420, 180]]); on('pr', 3, '@costs');
  tw('e2', 4, '@hour', 4, '@three'); on('e3', 4, '@three'); on('t1', 5, '@part'); on('t2', 5, '@result');
  sc.play('h1', { o: 1 }, [[6, '@video', { o: 0 }, 160]]); on('h2', 6, '@bigger'); ['rd', 'fa', 'ne', 'g1', 'em'].forEach(function (q) { sc.play(q, { o: 1 }, [[6, '@video', { o: 0 }, 160]]); }); sc.play('go', {}, [[5, '@machine', { x: 150 }, 1600], [6, '@video', { o: 0 }, 160]]);
  on('g8', 6, '@bigger'); sc.play('gg', { x: -60, o: 0 }, [[6, '@bigger', { x: 0, o: 1 }, 1400, 160]]);
  S[1] = function () { return { bare: 1, go: sc.all(6), s: t.light() + sc.html + t.name(84, 92, ['Four times the', 'machine, the', 'same night'], ['Growing past one machine'], { on: 6, wait: '@video+800' }, '@video+1000', 76) + t.promise(92, 452, [['See why it can help so little', '@help'], ['Know it before you pay', '@know']], 6) }; };
})();
/* Step 2: what a core is, and the four cores of the night. Steps 3 and 4: the house with one stair, in soft 3D, one time. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, W = k.work;
  var hl = t.hl;

  S[2] = function () {
    var s = '', i, j, LOG = [[3, 3, 3, 0, 0, 0, 8, 0, 5], [100, 100, 100, 100, 100, 100, 100, 100, 100], [8, 2, 3, 1, 6, 0, 6, 2, 3], [4, 0, 5, 0, 6, 1, 2, 0, 2]];
    s += t.who(80, 104, 'Alice', 'Alice', 'developer at Fernpay', O(0, 0, 0, ['1@alice']));
    s += part(hl(600, 104, 600, 130) + t.box(600, 104, 600, 130, '', 14) + t.houseG(660, 174, 1.1) + text(726, 142, 'from: the bank', t.GREY) + text(726, 177, '4:00. One hour too late.', SZ(26, 'bad')) + text(726, 211, 'We closed at 3:00.', SZ(23)), KP(t.now0(O(1, '@bank', 3))));
    // the old machine, then the new one, both seen from above and open
    s += part(hl(80, 250, 190, 222) + t.boardG(80, 250, 190, 222) + t.coreG(175, 340, 52) , KP(t.now0(O(2, '@place')))) + t.tx(175, 448, 'core', O(2, '@core'), SM(24, 'blue')) + t.tx(175, 510, 'the old machine', O(3, '@old', 0, ['3@old']), SM(22));
    var Q = [[372, 328], [500, 328], [372, 474], [500, 474]]; s += part(hl(300, 250, 272, 316) + t.boardG(300, 250, 272, 316), KP(t.now0(O(3, '@new', 0, ['3@new'])))) + t.tx(436, 606, 'the new machine', O(3, '@new'), SM(22));
    Q.forEach(function (q, i) { s += p(t.coreG(q[0], q[1], 41), O(3, L(3, '@four', i * 130))) + (i === 1 ? p(t.coreG(q[0], q[1], 41, 'on'), O(4, '@one')) : '') + t.tx(q[0], q[1] + 69, 'core ' + (i + 1), O(3, L(3, '@four', i * 130)), SM(20.5)); });
    // her screen: one line for each core
    var X = 610, Y = 104, GX = X + 108, GW = 392, yy = function (i, v) { return Y + 118 + i * 76 - v * .5; };
    s += W.term(X, Y, 590, 372, 'the cores: a small night, 1,000 times shorter', t.now0(O(3, '@screen'))).replace(/<text class="onb k"[^>]*>zsh<\/text>/, '');
    for (i = 0; i < 4; i++) {
      s += p(text(X + 22, Y + 110 + i * 76, 'core ' + (i + 1), { s: 'font-size:22px;font-weight:650;fill:#E9E9E7' }) + t.path('M' + GX + ',' + yy(i, 0) + ' H' + (GX + GW), '#56607A', 1.8), O(3, L(3, '@line', i * 120)));
      for (j = 0; j < 8; j++) s += p(t.path('M' + (GX + j * GW / 8) + ',' + yy(i, LOG[i][j]) + ' L' + (GX + (j + 1) * GW / 8) + ',' + yy(i, LOG[i][j + 1]), i === 1 ? '#7FB0FF' : '#C3CCDA', 4.5), O(4, L(4, '@nearly', j * 230)));
      s += p('<text class="own" x="' + (GX + GW + 14) + '" y="' + (Y + 110 + i * 76) + '" style="font-size:22px;font-weight:650;fill:' + (i === 1 ? '#9CC2FF' : '#C3CCDA') + '">' + (i === 1 ? '100%' : 'idle') + '</text>', O(4, i === 1 ? '@full' : '@nothing'));
    }
    s += t.tx(GX + GW / 2, Y + 404, 'seconds 2 to 10 of the small night', O(4, '@night'), { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' });
    // all four together
    s += part(hl(610, 536, 590, 104) + t.box(610, 536, 590, 104, '', 14) + text(634, 572, 'all four together', SZ(23)) + '<rect class="own" x="634" y="592" width="360" height="24" rx="6" fill="#E6EAF1"/>', KP(t.now0(O(5, '@together', 6)))) + p('<rect class="own" x="634" y="592" width="94" height="24" rx="6" fill="#4F7FCB"/>' + text(742, 612, '26%', SZ(22, 'blue')), O(5, '@busy', 6)) + p(t.GOOD(1034, 604, 13) + text(1056, 612, 'no alarm', SZ(22, 'ok')), O(5, '@quarter', 6));
    Q.forEach(function (q, i) { s += part('<rect class="hl" x="' + (q[0] - 34) + '" y="' + (q[1] + 6) + '" width="68" height="30" rx="8"/><rect class="own" x="' + (q[0] - 32) + '" y="' + (q[1] + 8) + '" width="64" height="28" rx="7" fill="#fff" stroke="#8FA3C4" stroke-width="1.700"/>' + text(q[0], q[1] + 29, 'paid', SM(20.5)), KP(t.now0(O(6, L(6, '@pays', i * 120))))) + (i === 1 ? '' : p(t.seatG(q[0], q[1] - 15, .84), O(6, '@only'))); });
    s += p(t.wkG(500, 312, .9), O(6, '@only')) + part(hl(610, 536, 590, 104) + t.box(610, 536, 590, 104, 'blue', 14) + t.askG(676, 588, 34) + text(736, 580, 'Alice pays for four cores.', SZ(25, 'blue')) + text(736, 614, 'Why does the job use only one?', SZ(25, 'blue')), KP(t.now0(O(6, 0, 0, ['6@why']))));
    return { s: s, dy: 0 };
  };

  // ---- the house. H(u, v, h) gives a place in it
  var HX = 318, HY = 402, Z = 1.2, FR = ['cu4', 'cu14', 'cu15', 'cu3', 'cu20', 'cu10', 'cu8', 'cu22', 'cu11', 'cu23'], RU = [-120, -60, 0, 60, 120];
  S[3] = function () {
    var H = t.HP(HX, HY, Z), F = t.FLOOR, s = '', M = t.movers('s3m'), i, me = 'cu25', fz = .74, TX = 706, TY = 590;
    var at = function (u, v, h) { return H(u, v, h === undefined ? F : h); }, go = function (b, w, q, ms, o) { return [b, w, q[0], q[1], ms, o]; }, st = function (i) { var q = t.ST(i); return H(q[0], q[1], q[2]); }, D = H(276, -20, 0);
    s += part(k.draw('StairHouse', HX, HY, Z), KP(O(1, '@day'))) + part(k.draw('PostVan', TX, TY, 1.25, { tone: 'blue' }), KP(O(2, '@down')));
    s += p(t.path('M' + at(-150, -35).join(',') + ' L' + at(150, -35).join(','), '#2F62C4', 6), O(1, '@upper', 2)) + p(t.path('M150,470 V' + (at(-124, -35)[1] + 6), '#2F62C4', 2.6, '2 7'), O(1, '@live', 2)) + t.tx(80, 498, 'you live up here', O(1, '@live', 2), SZ(24, 'blue')) ;
    // alone: two boxes in each room come one after the other, and go one after the other
    RU.forEach(function (u, r) { [0, 1].forEach(function (j) { var q = at(u + 12 - j * 26, 2 + j * 4), n = r * 2 + j; s += part(t.boxG(q[0], q[1], .62), KP(O(2, L(2, '@pack', n * 190), L(2, '@carry', 200 + (9 - n) * 330) > 0 ? t.offAt(2, L(2, '@carry', 200 + (9 - n) * 330), '@carry') : 3))); }); });
    var me1 = [go(1, '@you', at(-120, 14), 10)]; RU.slice(1).forEach(function (u, i) { me1.push(go(2, L(2, '@pack', 380 * (i + 1) - 200), at(u - 4, 14), 260)); });
    me1.push(go(2, '@then', at(140, -20), 300, 1), go(2, '@carry', at(140, -20), 10, 0)); s += M.add(t.manG(me, fz), me1);
    s += M.add(t.carryG(me, fz), [go(2, '@carry', at(140, -20), 10), go(2, L(2, '@carry', 260), st(8), 900), go(2, L(2, '@carry', 1200), D, 300), go(2, '@hours#2', D, 10, 0)]);
    // the boxes at the truck
    [0, 1, 2, 3, 4, 5].forEach(function (n) { var q = [TX - 84 + (n % 3) * 36 - (n > 2 ? 18 : 0), TY + 24 + (n % 3) * 18 + (n > 2 ? 9 : 0)]; s += part(t.boxG(q[0], q[1] - (n > 2 ? 24 : 0), .7), KP(O(2, L(2, '@down', 250 + n * 330), 3))); });
    // ten friends, two in each room, and the boxes of all rooms at the same time
    RU.forEach(function (u, r) { [0, 1].forEach(function (j) { var q = at(u + 10 - j * 26, 4 + j * 2); s += part(t.boxG(q[0] + 4, q[1] + 5, .6), KP(O(3, L(3, j ? '@same' : '@pack', 120 + r * 90), '5@nine'))); }); });
    var queue = [], n9 = 0;
    FR.forEach(function (w, i) { var r = i >> 1, h0 = at(RU[r] + (i % 2 ? 12 : -16), i % 2 ? 24 : 16), first = i === 9, pl = [go(3, L(3, '@friends', i * 60), h0, 10)];
      if (first) { pl.push(go(4, '@person', h0, 10, 0)); s += M.add(t.manG(w, fz), pl); queue.push([10, t.carryG(w, fz), [go(4, '@person', at(140, -20), 10), go(4, L(4, '@person', 300), st(4), 700), go(5, '@carry', D, 1100), go(5, L(5, '@five', 200), st(2), 10, 0)]]); return; }
      var qx = at(136 - n9 * 27, -22), m = n9++; pl.push(go(5, '@nine', h0, 10, 0)); s += M.add(t.manG(w, fz), pl); queue.push([9 - m, t.carryG(w, fz), [go(5, L(5, '@nine', m * 70), qx, 10)]]); });
    queue.sort(function (a, b) { return a[0] - b[0]; }).forEach(function (q) { s += M.add(q[1], q[2]); });
    s += part(t.carryG('cu23', fz).replace(/^/, '<g transform="translate(' + st(4).join(' ') + ')">') + '</g>', KP(O(5, L(5, '@five', 1500))));
    // the stair
    var A = H(150, -32, F), B = H(249, -32, 7); s += p(t.path('M' + A.join(',') + ' L' + B.join(','), '#2F62C4', 6), O(4, '@staircase', 5)) + part(hl(440, 592, 210, 40) + t.box(440, 592, 210, 40, 'blue', 8) + text(545, 619, 'one narrow stair', SM(22, 'blue')), KP(t.now0(O(4, '@staircase', 5)))) + part(hl(80, 560, 330, 64) + t.box(80, 560, 330, 64, 'bad', 12) + text(245, 601, '9 friends stand and wait', SM(25, 'bad')), KP(t.now0(O(5, '@nine', 7))));
    // ten more friends stand in the rooms
    ['cu6', 'cu7', 'cu9', 'cu12', 'cu16', 'cu18', 'cu21', 'cu24', 'cu5', 'cu2'].forEach(function (w, i) { var q = at(RU[i >> 1] + (i % 2 ? 16 : -14), i % 2 ? 22 : 12); s += part('<g transform="translate(' + q.join(' ') + ')">' + t.manG(w, fz) + '</g>', KP(O(7, L(7, '@ten', i * 60)))); });
    // the bars: one true scale, 31 units for an hour
    var X = 690, U = 31, bar = function (x, y, h, kind, o) { return part('<rect class="hl" x="' + (x - 3) + '" y="' + (y - 4) + '" width="' + (h * U + 6) + '" height="40" rx="8"/><rect class="own" x="' + (x + 1) + '" y="' + y + '" width="' + (h * U - 2) + '" height="32" rx="5" fill="' + { pack: '#8E78B0', carry: '#4F7FCB' }[kind] + '"/>' + (h > 3 ? '<text class="own" x="' + (x + h * U / 2) + '" y="' + (y + 23) + '" text-anchor="middle" style="font-size:21px;font-weight:650;fill:#fff">' + kind + ' ' + h + ' h</text>' : ''), KP(t.now0(o))); };
    var sum = function (y, s2, o, kind) { return t.tx(1200, y, s2, o, { a: 'end', s: 'font-size:23px;font-weight:700;fill:' + C[kind || ''][2] }); };
    s += t.tx(X, 126, 'you, alone', O(2, '@alone'), SZ(23)) + bar(X, 138, 10, 'pack', O(2, '@ten')) + bar(X + 10 * U, 138, 5, 'carry', O(2, '@five')) + sum(126, '15 hours', O(6, '@fifteen', 0, ['6@fifteen']));
    s += t.tx(X, 226, 'ten friends', O(3, '@friends'), SZ(23)) + bar(X, 238, 1, 'pack', O(3, '@one')) + t.tx(X, 294, 'pack 1 h', O(3, '@one'), { s: 'font-size:21px;font-weight:650;fill:#4F3D70' }) + bar(X + U, 238, 5, 'carry', O(5, '@five')) + sum(226, '6 hours', O(6, '@six', 0, ['6@six']));
    s += p('<rect class="own" x="' + X + '" y="310" width="' + 1.5 * U + '" height="30" rx="5" fill="#fff" stroke="#8A94A6" stroke-width="2.200" stroke-dasharray="6 5"/>' + t.path('M' + (X - 4) + ',344 L' + (X + 1.5 * U + 4) + ',306', '#8A94A6', 3), O(6, '@not')) + t.tx(X + 62, 333, 'not 1.5 hours', O(6, '@not'), SZ(22));
    s += t.tx(X, 392, 'twenty friends', O(7, '@ten'), SZ(23)) + bar(X, 404, .5, 'pack', O(7, '@half')) + t.tx(X, 460, 'pack half an hour', O(7, '@half'), { s: 'font-size:21px;font-weight:650;fill:#4F3D70' }) + bar(X + .5 * U, 404, 5, 'carry', O(7, '@stairs')) + sum(392, '5.5 hours', O(7, '@hour', 0, ['7@hour']));
    return t.end(s, 7, [M.go]);
  };

  // the house in a small place at the left, and beside it the job of Alice
  S[4] = function () {
    var s = '', E = '5@part', z = .74, X = 296, Y = 322, H = t.HP(X, Y, z), F = t.FLOOR, i, fz = .46, st = function (i) { var q = t.ST(i); return H(q[0], q[1], q[2]); };
    s += t.sheet(80, 104, 540, 332, O(0, 0, E)) + t.tx(598, 138, 'the house', O(0, 0, E), { a: 'end', s: 'font-size:23px;font-weight:650' }) + p(k.draw('StairHouse', X, Y, z), O(0, 0, E));
    FR.forEach(function (w, i) { var q = H(RU[i >> 1] + (i % 2 ? 12 : -16), i % 2 ? 24 : 14, F); s += p('<g transform="translate(' + q.join(' ') + ')">' + t.manG(w, fz * 1.1) + '</g>', O(1, L(1, '@many', i * 50), '2@one')); });
    for (i = 8; i >= 0; i--) { var q = H(136 - i * 27, -22, F); s += p('<g transform="translate(' + q.join(' ') + ')">' + t.carryG(FR[i], fz * 1.1) + '</g>', O(2, L(2, '@others', (8 - i) * 40), E)); }
    s += p('<g transform="translate(' + st(4).join(' ') + ')">' + t.carryG(FR[9], fz * 1.1) + '</g>', O(2, '@one', E));
    var P1 = [H(150, -35, F), H(-150, -35, F)], A = H(150, -33, F), B = H(249, -33, 7); s += p(t.path('M' + P1[1].join(',') + ' L' + P1[0].join(','), '#2F62C4', 5), O(1, '@rooms', E)) + p(t.path('M' + A.join(',') + ' L' + B.join(','), '#2F62C4', 5), O(2, '@staircase', E));
    // the job: one part with four workers, one part with one
    s += t.panel(660, 104, 540, 332, 'the job of Alice', O(1, '@job', E), 23);
    [[1, '@one', '@many', 'one part: many at the same time', 240, [1, 2, 3, 4]], [2, '@another', '@one', 'another part: one works', 384, [1]]].forEach(function (r) { s += t.tx(700, r[4] - 52, r[3], O(r[0], r[1], E), SZ(22)); for (i = 0; i < 4; i++) { var x = 752 + i * 118, w = r[5].indexOf(i + 1) > -1; s += p(t.coreG(x, r[4], 31), O(r[0], r[1], E)) + (w ? p(t.coreG(x, r[4], 31, 'on') + t.wkG(x, r[4], .9), O(r[0], L(r[0], r[2], i * 110), E)) : ''); } });
    // from the rooms and from the stair to their part
    var j1 = H(151, 34, 110), j2 = H(262, -6, 40), con = function (a, y, o) { var d = 'M' + (a[0] + 6) + ',' + a[1] + ' H640 V' + y + ' H688'; return p(t.path(d, '#4F7FCB', 3.6) + '<circle class="own" cx="' + (a[0] + 6) + '" cy="' + a[1] + '" r="6" fill="#4F7FCB"/><circle class="own" cx="690" cy="' + y + '" r="6" fill="#4F7FCB"/>', o); };
    s += con(j1, 240, O(1, '@rooms', E)) + con(j2, 384, O(2, '@staircase', E));
    // what is different
    s += t.sheet(80, 456, 540, 184, O(3, '@second', E)) + t.moon(150, 528, 1.5, O(3, '@night', E)) + t.tx(150, 598, 'one night', O(3, '@night', E), SM(22)) + t.tx(236, 520, 'a second staircase?', O(3, '@second', E), SZ(25)) + t.tx(236, 560, 'not in one night', O(3, '@night', E), SZ(25, 'bad')) + p(t.path('M536,596 v-22 h18 v-22 h18 v-22 h18 v-22', '#8A94A6', 3, '5 7'), O(3, '@second', E));
    s += t.ed(660, 456, 540, 'the code of the job', [['val workers = 1', O(4, '@program', 0, ['4@often'])]], O(4, '@program', E), 32, 1) + p(t.lensG(694, 606, .9) + text(732, 612, 'first find the place', SZ(23, 'blue')), O(4, '@find', E));
    // the empty stage
    [t.FI, t.MA, t.LI, t.BA, t.TB].forEach(function (b) { s += p('<rect class="own" x="' + b.x + '" y="' + b.y + '" width="' + b.w + '" height="' + b.h + '" rx="14" fill="#F9FBFD" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>', O(5, '@part+300')); });
    s += t.tx(t.MA.x + t.MA.w / 2, 272, 'the job, part by part', O(5, '@part+300'), SM(25, 'blue'));
    return { s: s, dy: 0 };
  };
})();
