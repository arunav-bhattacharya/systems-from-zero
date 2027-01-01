/* Step 1, the opening in three parts: David on the steps of his university, the page of a concert with a wheel for ten seconds, and behind the scene a hall from above.
   First a full pot stands in it, in front of a small machine. Then the pot is gone, and one line of people fills the hall in many bends, down to the small machine, red. At the title one large full pot stands in the middle, green, with a closed ring of cups around it. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, i, s = T.t(x, y, 'Concert 7', 27, { b: 2 }) + T.t(x, y + 34, 'City Hall', 22, { c: T.MUT });
    s += T.g('hi', T.svg(T.box(x, y + 92, w, 92, 14, '#F3F6FB', 1.2, '#B9C6DC')) + T.row(x, y + 104, 34, 'The sale starts', 21, { c: T.MUT, w: w, al: 'center' }) + T.row(x, y + 138, 34, 'at 8:00', 25, { b: 2, w: w, al: 'center' })) + T.btn('bt', x, y + 204, w, 'Tickets') + T.tap('tp', x + w - 44, y + 230);
    s += T.g('wh', T.ring('rg', x + w / 2, y + 140, 34) + T.row(x, y + 192, 32, 'Loading ...', 21, { c: T.MUT, w: w, al: 'center' }));
    for (i = 0; i < 11; i++) s += T.g('c' + i, T.row(x, y + 232, 44, i + ' s', 33, { b: 2, c: i > 2 ? T.CLAY : T.INK, w: w, al: 'center' }));
    return s + T.g('so', T.svg(T.box(x, y + 92, w, 92, 14, '#F8E4DC', 1.3, '#CF8F7C')) + T.row(x, y + 92, 92, 'Sold out', 32, { b: 2, c: T.CLAY, w: w, al: 'center' })) + T.g('fr', T.row(x, y + 200, 32, '0 tickets are free', 21, { c: T.MUT, w: w, al: 'center' }));
  };
  // the hall: nine rows, each one a part of the one line. The hall is seen from above, its people are small figures with an empty cup
  var N = 15, RW = 9, P = 27.2, H = 44;
  var panel = function (B, T) {
    var d = T.d, x = B.x + (B.w - (N * P + 12)) / 2, w = N * P + 12, y = B.y + 88, h = RW * H + 74, r, s = '', X = function (c) { return x + 6 + P / 2 + c * P; }, Y = function (q) { return y + 8 + H / 2 + q * H; };
    s += T.top('h1', '', 'The quick copy') + T.top('h2', '', '5,000 questions', T.CLAY) + T.top('h3', '', 'One question for all');
    s += T.svg(T.box(x, y, w, h, 10, '#FFFFFF', 1.8));
    // the small machine at the lower right corner, and its name
    var mx = x + w - 62, my = y + h - 58;
    s += T.svg(T.box(mx, my, 48, 50, 6, d.c.blue, 1.6) + T.box(mx + 8, my + 24, 32, 20, 3, d.c.ink, 0) + d.disc(mx + 13, my + 12, 4, '#fff', 1.2) + T.box(mx + 22, my + 9, 18, 6, 3, '#fff', 1));
    s += T.g('dn', T.row(mx - 250, my + 6, 36, 'the database: slow', 21.5, { b: 1, w: 238, al: 'right' }));
    // the pot in front of it
    var px = x + w / 2, py = y + RW * H / 2 + 20, z = 3, pot = function (f, c, st, dash) { return '<g transform="translate(' + px + ' ' + (py + 90) + ') scale(' + z + ')"><path d="M24,-46 h10 a7,7 0 0 1 7,7 v18 a7,7 0 0 1 -7,7 h-9" fill="none" stroke="' + st + '" stroke-width="' + (dash ? 1 : 4.5) + '"' + (dash || '') + '/><path d="M-17,-54 H17 L26,-5 a5,5 0 0 1 -5,5 H-21 a5,5 0 0 1 -5,-5 Z" fill="' + f + '" stroke="' + st + '" stroke-width="' + (dash ? .8 : .7) + '"' + (dash || '') + '/>' + (c ? '<path d="M-17.500,-46 H17.500 L23.500,-6 a4,4 0 0 1 -4,3.500 H-19.500 a4,4 0 0 1 -4,-3.500 Z" fill="' + c + '"/><rect x="-20" y="-61" width="40" height="8" rx="3" fill="#24345A"/>' : '') + '</g>'; };
    s += T.g('p0', T.svg(pot('#F4F7FC', '#4F74B8', '#24345A'))) + T.g('pn', T.row(x, py - 142, 34, 'the copy: quick', 23, { b: 2, w: w, al: 'center' }));
    s += T.g('pe', T.svg(pot('#FAFBFD', 0, '#8EA3C6', ' stroke-dasharray="3 2.500"')) + T.row(x, py - 142, 34, 'the copy ended', 23, { b: 2, w: w, al: 'center', c: T.CLAY }));
    // the line of people with empty cups: one drawing for each row, and a rope under it with a way through at one end
    var man = function (px, py, dir) { return '<path d="M' + (px - 7) + ',' + (py + 15) + ' v-11 a7,8 0 0 1 14,0 v11 Z" fill="#E3A08E" stroke="#A03E28" stroke-width="1.200" stroke-linejoin="round"/><circle cx="' + px + '" cy="' + (py - 9.5) + '" r="5.400" fill="#A0523C" stroke="#7E2F1C" stroke-width="1"/><path d="M' + (px + dir * 10 - 3.4) + ',' + (py + 1) + ' h6.800 l-1,6 h-4.800 Z" fill="#fff" stroke="#A03E28" stroke-width="1.200" stroke-linejoin="round"/>'; };
    for (r = 0; r < RW; r++) (function (r) { var dir = r % 2 ? -1 : 1, g = ''; for (var c = 0; c < N; c++) g += man(X(c), Y(r), dir); if (r < RW - 1) g += d.line(dir > 0 ? 'M' + x + ' ' + (Y(r) + H / 2) + 'H' + (x + w - 30) : 'M' + (x + 30) + ' ' + (Y(r) + H / 2) + 'H' + (x + w), '#C99283', 2); s += T.g('r' + r, T.svg(g)); })(r);
    s += T.g('ar', T.svg(d.arrow(mx + 24, Y(RW - 1) + 13, mx + 24, my - 3, d.c.red, 3)));
    return s + T.g('ok', T.svg(tl.ringG(px, y + RW * H / 2 + 8, 176, 176, 22, 3.1, 1.28)));
  };
  sc = k.scr({ id: 'd1', open: 1, pair: 'cu8-campus', clean: 1, tag: 'David, student', app: 'Ticketbox', field: false, sad: [3, '@gone'], three: [4, '@cache'], off: [7, '@topic'], ray: [1, '@david'],
    cue: { want: ['The page at once', [1, '@taps']], got: ['10 seconds, sold out', [3, '@gone']] }, body: body, panel: panel });
  sc.play('tp', { s: 1.6, o: 0 }, [[1, '@taps', { s: 1, o: 1 }, 220, 200], [1, '@taps', { s: 1.5, o: 0 }, 260, -240]]);
  ['hi', 'bt'].forEach(function (q) { sc.play(q, {}, [[2, '@page', { o: 0 }, 160]]); });
  sc.turn('rg', [[2, '@turns', 3]]); sc.play('wh', { o: 0 }, [[2, '@page', { o: 1 }, 200, -120], [3, '@gone', { o: 0 }, 140, 80]]);
  for (var i = 0; i < 11; i++) sc.play('c' + i, { o: 0 }, i < 10 ? [[2, '@turns', { o: 1 }, 20, -i * 170], [2, '@turns', { o: 0 }, 20, -(i + 1) * 170 - 4]] : [[2, '@turns', { o: 1 }, 20, -1700], [3, '@gone', { o: 0 }, 140, 80]]);
  sc.play('so', { o: 0 }, [[3, '@gone', { o: 1 }, 220]]); sc.play('fr', { o: 0 }, [[3, '@gone', { o: 1 }, 220, -160]]);
  sc.play('h1', {}, [[6, '@phones', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[6, '@phones', { o: 1 }, 220, -40], [7, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[7, '@topic', { o: 1 }, 10, 60]]);
  sc.play('p0', {}, [[5, '@deleted', { o: 0 }, 260]]); sc.play('pn', {}, [[5, '@deleted', { o: 0 }, 160, 60]]); sc.play('pe', { o: 0 }, [[5, '@deleted', { o: 1 }, 240, -160], [6, '@phones', { o: 0 }, 160, 120]]);
  // the line fills the hall, row by row, from the machine to the back
  for (var r = 0; r < RW; r++) sc.play('r' + r, { o: 0 }, [[6, '@phones', { o: 1 }, 160, -(RW - 1 - r) * 190], [7, '@topic', { o: 0 }, 200]]);
  sc.play('ar', { o: 0 }, [[6, '@phones', { o: 1 }, 160], [7, '@topic', { o: 0 }, 200]]);
  sc.play('dn', { o: 0 }, [[4, '@slow', { o: 1 }, 200]]); sc.play('ok', { o: 0 }, [[7, '@topic', { o: 1 }, 280, -160]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(8), s: t.light() + sc.html.replace(/9:41/g, '8:00') + t.name(84, 86, ['A cache', 'stampede'], ['Many requests load the same', 'thing at the same moment'], { on: 7, wait: '@topic+800' }, '@stampede', 96) + t.promise(92, 446, [['Build a cache', '@build'], ['Break it', '@break'], ['One request loads for all', '@one']], 8) };
  };
})();
