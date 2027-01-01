/* Step 1, the opening in three parts: Daniel at the counter of a café, his phone with two payments for one coffee, and behind the scene a shelf with one place for the number 77.
   Two workers look at the same moment, and each one puts a cup on it. At the title the place has a frame for one cup, and the second worker gets "there already". */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 4, w = b.w;
    return T.sum('sa', x, y, w, 'Paid today', '€4.50') + T.sum('sb', x, y, w, 'Paid today', '€9.00', { bad: 1 }) + T.g('p1', T.line('l1', x, y + 112, w, 'Café, coffee', '€4.50')) + T.g('p2', T.svg(T.box(x - 6, y + 166, w + 12, 54, 10, '#F8E4DC', 1.2)) + T.line('l2', x, y + 168, w, 'Café, coffee', '€4.50'));
  };
  var cup = function (d, x, y, fill, st) { return d.line('M' + (x + 24) + ' ' + (y - 36) + 'c20 -4 20 24 -2 22', st, 5) + d.shape('M' + (x - 27) + ' ' + (y - 46) + 'h54l-5 40q-1 6 -8 6h-28q-7 0 -8 -6Z', fill, 1.8, st) + d.line('M' + (x - 19) + ' ' + (y - 34) + 'h37', '#fff', 3) + d.box(x - 32, y, 64, 7, 3, '#fff', 1.5, st); };
  var head = function (d, x, y, c) { return d.disc(x, y, 19, '#E2BFA4', 1.4) + d.shape('M' + (x - 19) + ' ' + (y - 3) + 'a19 19 0 0 1 38 0q-19 -13 -38 0Z', '#4A3A32', 1.2) + d.shape('M' + (x - 36) + ' ' + (y + 74) + 'v-18a36 32 0 0 1 72 0v18Z', c, 1.5); };
  var panel = function (B, T) {
    var d = T.d, mid = B.x + B.w / 2, x = B.x + 20, w = B.w - 40, sy = B.y + 352, s = '', A = mid - 118, Z = mid + 118;
    // sentence 3: the message goes two times, because the first answer got lost
    var l = B.x + 6, r = B.x + B.w - 6, ly = B.y + 100, bw = 118, go = function (id, y, a, c, back) { var x1 = l + bw + 8, x2 = r - bw - 8; return T.g(id, T.svg(back ? d.arrow(x2, y, x1 + 46, y, c, 3) + T.cross(x1 + 20, y, 12) : d.arrow(x1, y, x2, y, c, 3)) + T.t((x1 + x2) / 2 - 40, y - 31, a, 20.5, { b: 2, c: back ? T.CLAY : '#22304F', w: 80, al: 'center' })); };
    s += T.g('co', T.svg(T.box(l, ly, bw, 176, 9, '#DCE6F6', 1.5) + T.box(r - bw, ly, bw, 176, 9, '#DCE6F6', 1.5)) + T.row(l, ly + 54, 34, 'Card', 22, { b: 2, w: bw, al: 'center' }) + T.row(l, ly + 86, 34, 'company', 22, { b: 2, w: bw, al: 'center' }) + T.row(r - bw, ly + 70, 34, 'Fernpay', 22, { b: 2, w: bw, al: 'center' }));
    s += go('m1', ly + 40, '77', '#2E5FB4') + go('m2', ly + 94, 'answer', '#B24A31', 1) + go('m3', ly + 148, '77', '#2E5FB4');
    s += T.top('h0', '', 'One message, two times') + T.top('h1', '', 'Is 77 there?') + T.top('h2', '', 'Both put a cup', T.CLAY) + T.top('h3', '', 'One place, one cup');
    // the shelf: a board, its back, the label
    s += T.g('sh', T.svg(T.box(x + 20, sy - 170, w - 40, 176, 10, '#F4F7FC', 1.5) + T.box(x, sy, w, 22, 5, d.c.mid, 1.5) + T.box(mid - 44, sy + 34, 88, 42, 7, d.c.deep, 1.4)) + T.row(mid - 44, sy + 34, 42, '77', 25, { b: 2, c: '#fff', w: 88, al: 'center' }));
    s += T.g('em', T.svg(T.dash(mid - 52, sy - 92, 104, 88, 10)));
    s += T.g('fr', T.svg(T.box(mid - 56, sy - 96, 112, 95, 10, 'none', 5, '#3F8F5F')));
    s += T.g('cg', T.svg(cup(d, mid, sy - 12, '#CFE8DF', '#2F6B49'))) + T.g('ca', T.svg(cup(d, mid - 40, sy - 12, '#DCE6F6', '#24345A'))) + T.g('cb', T.svg(cup(d, mid + 46, sy - 12, '#F6D5CB', '#8E4636'))) + T.g('xb', T.svg(T.cross(mid + 46, sy - 88, 13)));
    // the two workers under the shelf
    s += T.g('wo', T.svg(head(d, A, sy + 142, '#6484B4') + head(d, Z, sy + 142, '#8E78A8')) + T.row(A - 80, sy + 222, 30, 'Worker 1', 21, { c: T.MUT, w: 160, al: 'center' }) + T.row(Z - 80, sy + 222, 30, 'Worker 2', 21, { c: T.MUT, w: 160, al: 'center' }));
    var say = function (id, X, a, c, f) { return T.g(id, T.svg(T.box(X - 66, sy + 84, 132, 34, 8, f, 1.3)) + T.row(X - 66, sy + 84, 34, a, 20.5, { b: 1, c: c, w: 132, al: 'center' })); };
    s += say('q1', A, 'Nothing', '#22304F', '#fff') + say('q2', Z, 'Nothing', '#22304F', '#fff') + say('g1', A, 'Mine is in', '#1F5F40', '#CFE8DF') + say('g2', Z, 'Already in', '#1F5F40', '#CFE8DF');
    return s;
  };
  sc = k.scr({ id: 'c1', open: 1, pair: 'daniel-phone', clean: 1, tag: 'Daniel, customer', app: 'Fernpay', field: false, sad: [2, '@two'], three: [3, '@message'], off: [6, '@topic'], ray: [1, '@daniel'],
    cue: { want: ['One coffee: €4.50', [1, '@four']], got: ['Two payments: €9.00', [2, '@nine']] }, body: body, panel: panel });
  sc.play('sa', {}, [[2, '@two', { o: 0 }, 160, 120]]); sc.play('sb', { o: 0 }, [[2, '@two', { o: 1 }, 240, -40]]);
  sc.play('p1', { in: 1 }, [[1, '@pays']]); sc.play('p2', { in: 1 }, [[2, '@two']]);
  sc.play('h0', {}, [[4, '@program', { o: 0 }, 160, 160]]); sc.play('co', {}, [[4, '@program', { o: 0 }, 200, 160]]);
  sc.play('m1', { o: 0 }, [[3, '@message', { o: 1 }, 220, -200], [4, '@program', { o: 0 }, 200, 160]]); sc.play('m3', { o: 0 }, [[3, '@two', { o: 1 }, 220], [4, '@program', { o: 0 }, 200, 160]]); sc.play('m2', { o: 0 }, [[3, '@lost', { o: 1 }, 220], [4, '@program', { o: 0 }, 200, 160]]);
  sc.play('sh', { o: 0 }, [[4, '@program', { o: 1 }, 260, -60]]); sc.play('wo', { o: 0 }, [[4, '@two', { o: 1 }, 260]]);
  sc.play('h1', { o: 0 }, [[4, '@program', { o: 1 }, 260, -60], [5, '@wrote', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@wrote', { o: 1 }, 260, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('em', { o: 0 }, [[4, '@program', { o: 1 }, 260, -60], [5, '@wrote', { o: 0 }, 200], [6, '@topic', { o: 0 }, 10]]);
  sc.play('q1', { o: 0 }, [[5, '@nothing', { o: 1 }, 220], [6, '@topic', { o: 0 }, 160]]); sc.play('q2', { o: 0 }, [[5, '@nothing', { o: 1 }, 220, -160], [6, '@topic', { o: 0 }, 160]]);
  sc.play('ca', { y: 70, o: 0 }, [[5, '@wrote', { y: 0, o: 1 }, 320], [6, '@topic', { o: 0 }, 160]]); sc.play('cb', { y: 70, o: 0 }, [[5, '@wrote', { y: 0, o: 1 }, 320, -260], [6, '@topic', { o: 0 }, 160]]); sc.play('xb', { o: 0 }, [[5, '@payment', { o: 1 }, 200], [6, '@topic', { o: 0 }, 160]]);
  sc.play('fr', { o: 0 }, [[6, '@topic', { o: 1 }, 260, 60]]); sc.play('cg', { y: 70, o: 0 }, [[6, '@insert', { y: 0, o: 1 }, 320]]); sc.play('g1', { o: 0 }, [[6, '@insert', { o: 1 }, 220, -200]]); sc.play('g2', { o: 0 }, [[6, '@nothing', { o: 1 }, 220]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['One safe step', 'in the database'], ['Insert, or do nothing'], { on: 6, wait: '@topic' }, '@topic', 72) + t.promise(92, 446, [['Store a message as it is', '@store'], ['Stop the second one', '@stop']], 7) };
  };
})();
