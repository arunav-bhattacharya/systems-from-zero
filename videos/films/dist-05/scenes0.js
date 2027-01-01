/* Step 1, the opening: Paula at the letter boxes of her house, and beside her the two open letters, large. Then the cause, behind the scene: a meeting room seen from above, booked for one, and two are in it.
   Beside the title, the same room has a lock with digits on its door: the old code 33 stands outside, the new one, 34, is at work. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40', X = 52, W = 590;
  // a person, as on a plan
  var who = function (d, x, y, c) { return d.shape('M' + (x - 23) + ' ' + (y + 26) + 'v-7a16 16 0 0 1 16 -16h14a16 16 0 0 1 16 16v7Z', c, 1.6) + d.disc(x, y - 11, 11.5, '#F3DDC9', 1.6); };
  // the room from above: x, y, w, h = its inside. o.gap = the door is open
  var room = function (T, x, y, w, h, o) {
    var d = T.d, q = 14, dx = x + w / 2 - 46, s = d.box(x - q, y - q, w + 2 * q, h + 2 * q, 6, '#8FA3C4', 1.6) + d.box(x, y, w, h, 2, '#F4F7FC', 1.2);
    s += d.box(x + w / 2 - 130, y + 3, 260, 15, 2, '#fff', 1.5);                                       // the board on the wall
    s += d.box(x + w / 2 - 78, y + h / 2 - 34, 156, 76, 10, '#E4D6BE', 1.5);                           // the table
    s += [-48, 0, 48].map(function (v) { return d.box(x + w / 2 + v - 13, y + h / 2 - 12, 26, 34, 2, '#fff', 1.1); }).join('');
    s += d.box(dx, y + h - 1, 92, q + 2, 0, '#FFFFFF', 0) + d.box(dx, y + h + 2, 92, 8, 2, o.door || '#DCE6F6', 1.5);
    return s; };
  var letter = function (T, id, y, nr) {
    var d = T.d, x = X + 20, w = W - 40, h = 232; return T.g(id, T.svg(d.sheet(x, y, w, h, '#FFFFFF', 30)) + T.row(x + 26, y + 20, 34, 'Fernpay', 24, { b: 2, c: '#2E5FB4' }) + T.row(x + w - 250, y + 20, 34, 'invoice ' + nr, 22, { c: T.MUT, w: 200, al: 'right' }) + T.svg(d.line('M' + (x + 26) + ' ' + (y + 64) + 'h' + (w - 52), '#C3D1E8', 1.6)) + T.g(id + 'n', T.row(x + 26, y + 76, 44, 'Invoice for November', 30, { b: 1 })) + T.g(id + 'd', T.row(x + 26, y + 126, 62, '310 dollars', 46, { b: 2 })), x + w / 2, y + h / 2); };
  var free = function (b, T) {
    var d = T.d, s = '', x = X + 20, w = W - 40, y = b.y + 92;
    // before: one letter in each month
    s += T.g('fp', T.svg(T.box(x, y, w, 110, 16, '#DCE6F6', 1.4)) + T.row(x + 30, y + 14, 46, 'Fernpay', 34, { b: 2, c: '#2E5FB4' }) + T.row(x + 30, y + 60, 34, 'an app to pay', 24, {}));
    ['September', 'October'].forEach(function (m, i) { var yy = y + 146 + i * 106; s += T.g('m' + i, T.svg(T.box(x, yy, w, 88, 14, '#FFFFFF', 1.3) + tl.letG(x + 58, yy + 44, 2.4, '#3F6FBF')) + T.row(x + 112, yy, 88, m, 27, { b: 1 }) + T.row(x + w - 230, yy, 88, 'one invoice', 24, { c: T.MUT, w: 200, al: 'right' })); });
    s += T.g('cn', [0, 1, 2].map(function (i) { return T.svg(tl.shopG(x + 90 + i * 185, y + 222, 1.5)); }).join('') + T.row(x, y + 290, 40, 'her canteens', 26, { b: 1, w: w, al: 'center' }));
    // today: two letters
    s += T.g('td', T.row(x, b.y + 30, 44, 'Today', 32, { b: 2 })) + letter(T, 'a', b.y + 92, '1500') + letter(T, 'b', b.y + 348, '5500');
    var r = function (id, yy, g, a, c) { return T.g(id, T.svg(g) + T.row(x + w - 226, yy, 44, a, 24, { b: 2, c: c, w: 170, al: 'left' })); };
    s += r('ok', b.y + 92 + 166, T.tick(x + w - 250, b.y + 92 + 188, 15), 'I pay this one', OK);
    s += r('ph', b.y + 348 + 166, '<g transform="translate(' + (x + w - 250) + ' ' + (b.y + 348 + 188) + ')"><circle r="17" fill="#2E5FB4"/><path d="M-7,-8 q0,13 13,15 l3.500,-5 -5,-3.500 -2.500,2.500 q-4,-1.500 -5,-5.500 l2.500,-2.500 -2.500,-5 z" fill="#fff"/></g>', 'she calls', '#1D3566');
    // behind the scene: one room, booked for one
    var rx = x + 24, ry = b.y + 190, rw = w - 48, rh = 300, cx = rx + rw / 2;
    s += T.g('hd', T.row(x + w - 170, b.y + 40, 30, 'Behind the scene', 20.5, { c: T.MUT, w: 170, al: 'right' })) + T.g('h1', T.row(x, b.y + 84, 52, 'One room, for one team', 33, { b: 2 })) + T.g('h2', T.row(x, b.y + 84, 52, 'Two are in the room', 33, { b: 2, c: T.CLAY }));
    s += T.g('rm', T.svg(room(T, rx, ry, rw, rh, {}))) + T.g('bk', T.svg(T.box(cx - 155, ry + rh + 32, 310, 50, 8, '#DCE6F6', 1.5) + d.lock(cx - 126, ry + rh + 57, .85)) + T.row(cx - 100, ry + rh + 32, 50, 'booked: computer one', 24, { b: 2, w: 245, al: 'center' }));
    s += T.g('t1', T.svg(who(d, rx + 92, ry + 88, '#8FB0EA') + who(d, rx + 92, ry + 218, '#8FB0EA')) + T.row(rx + 20, ry + 130, 30, 'computer one', 21, { b: 1, c: '#1D3566', w: 140, al: 'center' }));
    s += T.g('t2', T.svg(who(d, rx + rw - 92, ry + 88, '#E9A797') + who(d, rx + rw - 92, ry + 218, '#E9A797') + T.cross(rx + rw - 30, ry + 32, 16)) + T.row(rx + rw - 166, ry + 130, 30, 'computer two', 21, { b: 1, c: T.CLAY, w: 148, al: 'center' }));
    return s;
  };
  // beside the title: the door has a lock with digits
  var fin = function (B, T) {
    var d = T.d, x = B.x + 24, w = B.w - 48, y = B.y + 92, h = 300, cx = x + w / 2, s = T.row(x, B.y + 24, 46, 'The old code stays outside', 29, { b: 2, c: OK });
    s += T.svg(room(T, x + 14, y + 14, w - 28, h, { door: '#8FC3A5' }) + who(d, x + 82, y + 110, '#A9D6BC') + who(d, x + 82, y + 226, '#A9D6BC') + who(d, x + w - 82, y + 110, '#A9D6BC') + who(d, x + w - 82, y + 226, '#A9D6BC') + T.tick(x + w - 40, y + 44, 15));
    s += T.svg(T.box(cx - 56, y + 240, 112, 50, 8, '#CFE8DF', 1.6, '#2F7D55')) + T.row(cx - 56, y + 240, 50, '34', 32, { b: 2, c: OK, w: 112, al: 'center' });
    // the small lock beside the door, and the old team before it
    var ly = y + h + 44, lx = cx + 76; s += T.svg(d.box(lx, ly, 100, 74, 9, '#33456B', 1.6) + d.box(lx + 10, ly + 9, 80, 26, 4, '#fff', 0) + [0, 1, 2, 3].map(function (i) { return d.box(lx + 11 + i * 20.5, ly + 45, 15, 16, 3, '#DCE6F6', 0); }).join('')) + T.row(lx, ly + 9, 26, '34', 22.5, { b: 2, w: 100, al: 'center' });
    s += T.g('of', T.svg(who(d, cx - 86, ly + 44, '#BFD0EE') + who(d, cx - 20, ly + 44, '#BFD0EE') + T.box(cx - 101, ly + 84, 96, 46, 8, '#E6EAF1', 1.5)) + T.row(cx - 101, ly + 84, 46, '33', 28, { b: 2, c: T.MUT, w: 96, al: 'center' }));
    return s;
  };
  sc = k.scr({ id: 'p1', pair: 'cu9-hall', clean: 1, tag: 'Paula, owner of canteens', sad: [3, '@two'], three: [0], off: [7, '@video'], ray: [0], x: X, wide: W, panelWidth: 452, shift: { x: 0 }, big: { x: 0 }, cue: { want: ['One invoice', [2, '@invoice']], got: ['Two invoices', [3, '@same']] }, free: free, fin: fin });
  var on = function (id, b, w, lead) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 220, lead || 0]]); }, bet = function (id, b, w, b2, w2) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 240], [b2, w2, { o: 0 }, 160]]); };
  bet('cn', 1, '@canteens', 2, '@month'); bet('fp', 1, '@app', 3, '@today'); bet('m0', 2, '@month', 3, '@today'); sc.play('m1', { o: 0 }, [[2, '@month', { o: 1 }, 240, -420], [3, '@today', { o: 0 }, 160]]);
  bet('td', 3, '@today', 5, '@program'); bet('a', 3, '@two', 5, '@program'); sc.play('b', { o: 0 }, [[3, '@two', { o: 1 }, 240, -260], [5, '@program', { o: 0 }, 160]]);
  ['an', 'bn'].forEach(function (i) { on(i, 3, '@november'); }); ['ad', 'bd'].forEach(function (i) { on(i, 3, '@dollars'); });
  bet('ok', 4, '@pays', 5, '@program'); bet('ph', 4, '@calls', 5, '@program');
  ['hd', 'rm'].forEach(function (i) { sc.play(i, { o: 0 }, [[5, '@program', { o: 1 }, 260, -260]]); }); sc.play('h1', { o: 0 }, [[5, '@program', { o: 1 }, 260, -260], [6, '@two', { o: 0 }, 140]]);
  on('t1', 5, '@one'); on('bk', 5, '@lock'); sc.play('t2', { o: 0 }, [[6, '@two', { o: 1 }, 260]]); sc.play('h2', { o: 0 }, [[6, '@two', { o: 1 }, 220, -160]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 92, ['A lock for', 'many computers'], ['One of them works,', 'and the others wait.'], { on: 7, wait: '@video+300' }, '@computers', 74) + t.promise(92, 452, [['Build a lock', '@build'], ['Break it', '@break'], ['Repair it', '@repair']], 7) };
  };
})();
