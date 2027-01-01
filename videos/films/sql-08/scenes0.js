/* Step 1, the opening in three parts: Miriam in the waiting room, her phone with three complete pages and no payment to the doctor, and behind the scene an escalator of rows with fixed places.
   One row leaves, all others move up by one place, and the doctor slips over the cut in red. At the title the app remembers the last row, and the doctor comes after it in green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 4, w = b.w, row = function (id, Y, a, res, bad) { return T.g(id, T.svg(T.box(x, Y, w, 82, 14, bad ? '#F8E4DC' : '#EEF3FB', 1.2)) + T.t(x + 16, Y + 10, a, 20.5, { c: T.MUT }) + T.t(x + 16, Y + 39, res, 25, { b: 2, c: bad ? T.CLAY : '#22304F' })); };
    return row('r1', y, 'Page 1', '20 payments', 0) + row('r2', y + 92, 'Page 2', '20 payments', 0) + row('r3', y + 184, 'Page 3', '19 payments', 0) + row('r4', y + 276, 'Page 4', 'End of the list', 0);
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 62, y = B.y + 92, s = '', N = [[43, 'Shop 8'], [42, 'Shop 7'], [41, 'Pharmacy'], [40, 'Doctor'], [39, 'Shop 4'], [38, 'Shop 3'], [37, 'Shop 2']], at = function (i) { return [x + i * 12, y + i * 66 + (i > 2 ? 26 : 0)]; };
    var card = function (i, c, col) { var p = at(i); return T.svg(T.box(p[0], p[1], 220, 54, 9, c, 1.4)) + T.row(p[0] + 14, p[1], 54, N[i][0] + '  ' + N[i][1], 21.5, { b: 2, c: col || '#22304F' }); };
    s += T.top('h1', '', 'The app counts') + T.top('h2', '', 'One row is jumped over', T.CLAY) + T.top('h3', '', 'It remembers the last row');
    N.slice(0, 6).forEach(function (n, i) { var p = at(i); s += T.row(x - 62 + i * 12, p[1], 54, '' + (18 + i), 21, { c: T.MUT, w: 46, al: 'right' }); });
    s += T.svg(d.line('M' + (x - 50) + ' ' + (at(3)[1] - 20) + 'h340', '#8FA9D6', 3)) + T.t(x + 190, at(3)[1] - 48, '', 10);
    s += T.g('c0', card(0, '#fff')) + T.g('c1', card(1, '#fff')) + T.g('c2', card(2, '#DCE7FA')) + T.g('c4', card(4, '#fff')) + T.g('c5', card(5, '#fff')) + T.g('c6', card(6, '#fff'));
    s += T.g('c3', card(3, '#DCE7FA')) + T.g('c3r', card(3, '#F8E4DC', T.CLAY)) + T.g('c3g', card(3, '#DDF0E5', '#1F5F40')) + T.g('c2g', T.svg(T.box(at(2)[0] - 5, at(2)[1] - 5, 230, 64, 12, 'none', 4, '#3F8F5F')) + card(2, '#DDF0E5', '#1F5F40'));
    s += T.t(x + 14, y + 6 * 66 + 44, '', 10);
    return s;
  };
  sc = k.scr({ id: 'm1', open: 1, pair: 'cu5-waiting', clean: 1, tag: 'Miriam, customer', app: 'Fernpay', field: false, sad: [2, '@payment'], three: [4, '@app'], off: [6, '@topic'], ray: [1, '@miriam'],
    cue: { want: ['Each payment one time', [2, '@payment']], got: ['One is never there', [2, '@payment']] }, body: body, panel: panel });
  [['r1', 2, '@opens'], ['r2', 2, '@by'], ['r3', 2, '@end'], ['r4', 2, '@payment']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@jumps', { o: 0 }, 160, -60]]); sc.play('h2', { o: 0 }, [[5, '@jumps', { o: 1 }, 260, 40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('c0', {}, [[5, '@move', { x: -12, y: -66, o: 0 }, 380], [6, '@topic', { x: 0, y: 0, o: 1 }, 260]]); sc.play('c6', { o: 0 }, [[5, '@move', { x: -12, y: -66, o: 1 }, 380], [6, '@topic', { o: 0 }, 220]]);
  ['c1', 'c4', 'c5'].forEach(function (c) { sc.play(c, {}, [[5, '@move', { x: -12, y: -66 }, 380], [6, '@topic', { x: 0, y: 0 }, 260]]); });
  sc.play('c2', {}, [[5, '@move', { x: -12, y: -66 }, 380], [6, '@topic', { o: 0 }, 200]]);
  sc.play('c3', {}, [[5, '@move', { x: -12, y: -92 }, 380], [5, '@jumps', { o: 0 }, 200]]);
  sc.play('c3r', { x: -12, y: -92, o: 0 }, [[5, '@jumps', { o: 1 }, 200], [6, '@topic', { o: 0 }, 200]]);
  sc.play('c3g', { o: 0 }, [[6, '@topic', { o: 1 }, 260, 200]]); sc.play('c2g', { o: 0 }, [[6, '@topic', { o: 1 }, 260, 200]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Pages of', 'a long list'], ['How to cut a list,', 'and lose no row'], { on: 6, wait: '@pages' }, '@pages', 78) + t.promise(92, 446, [['Remember a row', '@remember'], ['See why a high page is slow', '@high']], 7) };
  };
})();
