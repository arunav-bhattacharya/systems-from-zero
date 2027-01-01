/* Step 1, the opening in three parts: Grace at her desk with many folders, her screen with the report of the night and the same report in the morning, and behind the scene two rooms from the front.
   Ten boxes stand in them. Two boxes go from the back room to the front room, and at this moment they are in no room, red. At the title, one photo closes round both rooms: all ten boxes stand in a room, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, s = '', card = function (id, Y, head, clock, val, kind) { var c = { bad: ['#F8E4DC', '#CF8F7C', T.CLAY], ok: ['#DDF0E5', '#79AF8E', OK], '': ['#F4F7FC', '#B9C6DC', '#24345A'] }[kind]; return T.g(id, T.svg(T.box(x, Y, w, 176, 14, c[0], 1.4, c[1])) + T.t(x + 18, Y + 18, head, 23, { b: 2 }) + T.t(x + 18, Y + 18, clock, 23, { b: 2, w: w - 36, al: 'right' }) + T.t(x + 18, Y + 62, 'all accounts', 21, { c: T.MUT }) + (val ? T.t(x + 18, Y + 92, val, 42, { b: 2, c: c[2] }) + T.t(x + 18, Y + 142, 'dollars', 21, { c: c[2] }) : '')); };
    s += T.t(x, y, 'Fernpay', 21, { c: T.MUT }) + card('n0', y + 34, 'Night report', '02:00', '', '') + T.g('ad', T.t(x + 18, y + 128, 'adds up ...', 30, { c: T.MUT }));
    s += card('n1', y + 34, 'Night report', '02:00', '99,980', 'bad') + card('mo', y + 226, 'Morning', '09:00', '100,000', 'ok');
    s += T.g('st', T.svg(T.box(x, y + 226, w, 92, 14, '#F4F7FC', 1.3, '#B9C6DC')) + T.row(x, y + 234, 38, 'the money only moves', 21, { w: w, al: 'center' }) + T.row(x, y + 272, 38, 'the sum stays the same', 21, { b: 2, w: w, al: 'center' }));
    return s + T.g('ne', T.svg(T.box(x, y + 420, w, 46, 9, '#F4F7FC', 1.3, '#B9C6DC')) + T.row(x, y + 420, 46, 'no error', 23, { b: 2, w: w, al: 'center' }));
  };
  var panel = function (B, T) {
    var d = T.d, C = d.c, x = B.x + 14, w = B.w - 42, rw = (w - 24) / 2, y = B.y + 108, rh = 236, q = 40, g = (rw - 3 * q) / 4, s = '', fl = y + rh, X = [x, x + rw + 24], i, j;
    var bx = function (cx, by, f, st) { return T.box(cx, by - q, q, q, 2, f, 1.5, st) + d.line('M' + (cx + q / 2) + ' ' + (by - q) + 'v14', st, 4); }, at = function (r, n) { return [X[r] + g + (n % 3) * (q + g), fl - 8 - Math.floor(n / 3) * (q + 24)]; };
    s += T.top('h1', '', 'Two rooms, ten boxes') + T.top('h2', '', 'Two are in no room', T.CLAY) + T.top('h3', '', 'One photo of both');
    for (i = 0; i < 2; i++) { var r = T.box(X[i], y, rw, rh, 3, '#F4F7FC', 2.4) + T.box(X[i] + rw / 2 - 26, y + 16, 52, 34, 2, '#fff', 1.4) + d.line('M' + (X[i] + rw / 2) + ' ' + (y + 16) + 'v34', '#24345A', 1.2); for (j = 0; j < 3; j++) r += d.line('M' + (X[i] + 4) + ' ' + (fl - 8 - j * (q + 24) + 3) + 'H' + (X[i] + rw - 4), '#8794AE', 4); s += T.svg(r) + T.row(X[i], fl + 10, 30, i ? 'back room' : 'front room', 21, { b: 2, w: rw, al: 'center' }); }
    var deep = '#BFD0EE', ink = '#24345A';
    for (i = 0; i < 5; i++) { var a = at(0, i); s += T.g('f' + i, T.svg(bx(a[0], a[1], deep, ink))) + T.g('fo' + i, T.svg(bx(a[0], a[1], '#A9D6BC', OK))); }
    for (i = 0; i < 3; i++) { var b = at(1, i); s += T.g('b' + i, T.svg(bx(b[0], b[1], deep, ink))) + T.g('bo' + i, T.svg(bx(b[0], b[1], '#A9D6BC', OK))); }
    // the corridor below both rooms
    var cy = fl + 136; s += T.g('co', T.svg(d.line('M' + x + ' ' + cy + 'H' + (x + w), '#8794AE', 2.4)) + T.row(x, cy + 8, 30, 'between the rooms', 21, { b: 1, c: T.MUT, w: w, al: 'center' }));
    for (i = 0; i < 2; i++) { var p = at(1, 3 + i), c2 = [x + w / 2 - q - 6 + i * (q + 12), cy - 4], e = at(0, 5 + i); s += T.g('m' + i, T.svg(bx(p[0], p[1], deep, ink))) + T.g('w' + i, T.svg(bx(c2[0], c2[1], deep, ink))) + T.g('r' + i, T.svg(bx(c2[0], c2[1], '#E3A08E', '#A03E28'))) + T.g('o' + i, T.svg(bx(e[0], e[1], '#A9D6BC', OK))); }
    // the photo: one frame round both rooms
    var fx = x - 10, fy = y - 12, fw = w + 20, fh = rh + 66, c3 = 30; s += T.g('ph', T.svg('<rect x="' + fx + '" y="' + fy + '" width="' + fw + '" height="' + fh + '" rx="10" fill="none" stroke="#2F7D55" stroke-width="5"/>'), fx + fw / 2, fy + fh / 2);
    s += T.g('ca', T.svg('<g transform="translate(' + (x + w / 2) + ' ' + (fl + 120) + ') scale(1.5)"><rect x="-9" y="-21" width="18" height="9" rx="2" fill="#24345A"/><rect x="-26" y="-14" width="52" height="32" rx="6" fill="#CFE8DF" stroke="#24345A" stroke-width="1.500"/><circle cy="2" r="11" fill="#fff" stroke="#24345A" stroke-width="1.500"/><circle cy="2" r="5.500" fill="#2F7D55"/></g>') + T.row(x, fl + 158, 32, 'one moment', 23, { b: 2, c: OK, w: w, al: 'center' }));
    return s;
  };
  sc = k.scr({ id: 'g1', open: 1, pair: 'grace-office', clean: 1, title: 'Night report', tag: 'Grace, developer', sad: [3, '@missing'], three: [2, '@money'], off: [6, '@video'], ray: [1, '@night'], x: 540, wide: 326, panelWidth: 352,
    cue: { want: ['100,000 dollars', [2, '@same']], got: ['99,980 dollars', [3, '@twenty']] }, body: body, panel: panel });
  sc.play('n0', { o: 0 }, [[1, '@night', { o: 1 }, 160], [3, '@twenty', { o: 0 }, 10, -200]]); sc.play('ad', { o: 0 }, [[1, '@adds', { o: 1 }, 200], [3, '@twenty', { o: 0 }, 120, 60]]); sc.play('n1', { o: 0 }, [[3, '@twenty', { o: 1 }, 200]]);
  sc.play('st', { o: 0 }, [[2, '@sum', { o: 1 }, 200], [4, '@morning', { o: 0 }, 120, 140]]); sc.play('mo', { o: 0 }, [[4, '@morning', { o: 1 }, 220]]); sc.play('ne', { o: 0 }, [[5, '@no', { o: 1 }, 220]]);
  [0, 1].forEach(function (i) { 
sc.play('m' + i, {}, [[3, '@many', { o: 0 }, 200, -i * 120]]); sc.play('w' + i, { o: 0, y: -30 }, [[3, '@many', { o: 1, y: 0 }, 420, -160 - i * 120], [3, '@missing', { o: 0 }, 100, -200]]);
    sc.play('r' + i, { o: 0 }, [[3, '@missing', { o: 1 }, 120, -160], [6, '@video', { o: 0 }, 160]]); sc.play('o' + i, { o: 0 }, [[6, '@rows', { o: 1 }, 220]]); });
  for (var i = 0; i < 5; i++) { sc.play('fo' + i, { o: 0 }, [[6, '@rows', { o: 1 }, 220]]); if (i < 3) sc.play('bo' + i, { o: 0 }, [[6, '@rows', { o: 1 }, 220]]); }
  sc.play('co', { o: 1 }, [[6, '@video', { o: 0 }, 160]]); sc.play('ph', { o: 0, s: 1.14 }, [[6, '@rows', { o: 1, s: 1 }, 420]]); sc.play('ca', { o: 0 }, [[6, '@rows', { o: 1 }, 260, -60]]);
  sc.play('h1', {}, [[3, '@missing', { o: 0 }, 160, 60]]); sc.play('h2', { o: 0 }, [[3, '@missing', { o: 1 }, 220, -140], [6, '@video', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@video', { o: 1 }, 10, 60]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html + t.name(84, 92, ['Transactions', 'and their levels'], ['Many steps count as one.'], { on: 6, wait: '@video+800' }, '@video+1000', 78) + t.promise(92, 446, [['Read many rows at one moment', '@rows'], ['Choose the right level', '@tool']], 6) };
  };
})();
