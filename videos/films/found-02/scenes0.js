/* Step 1, the opening in three parts: Sarah in the supermarket, the app that waits eight seconds, and behind the scene a hill of payments with a long flat foot: 98 figures under the top, two far to the right.
   The flag stands on the crowd and says average. At the title it goes to the far right, says p99, and the two get green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w;
    return T.line('it', x, y + 4, w, 'Supermarket', '$23.00') + T.btn('bp', x, y + 64, w, 'Pay $23.00') + T.btn('bw', x, y + 64, w, 'One moment ...', { off: 1 }) + T.tap('tp', x + w - 40, y + 90)
      + T.sum('wt', x, y + 138, w, 'You wait', '8 seconds', { bad: 1 });
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 8, w = B.w - 16, by = B.y + 470, cx = x + 96, s = '', i, j, R = x + w - 44;
    s += T.top('h1', '', '100 payments') + T.top('h2', '', '98 hide the 2', T.CLAY) + T.top('h3', '', 'Look at the slow end');
    // the hill and its long foot
    s += T.svg(d.shape('M' + x + ' ' + by + ' C' + (x + 38) + ' ' + (by - 10) + ' ' + (x + 46) + ' ' + (by - 236) + ' ' + cx + ' ' + (by - 236) + ' C' + (x + 146) + ' ' + (by - 236) + ' ' + (x + 156) + ' ' + (by - 26) + ' ' + (x + 218) + ' ' + (by - 22) + ' L' + (x + w) + ' ' + (by - 16) + ' V' + by + ' Z', d.c.blue, 1.8));
    // 98 small figures: a dot for each payment
    var fig = function (X, Y, r, c) { return d.disc(X, Y - r * 1.9, r * .8, c, 0) + d.shape('M' + (X - r) + ' ' + Y + 'v' + -r * .5 + 'a' + r + ' ' + r + ' 0 0 1 ' + 2 * r + ' 0v' + r * .5 + 'z', c, 0); };
    var n = 0, rows = [14, 14, 13, 12, 11, 9, 8, 7, 5, 3, 2], g = ''; rows.forEach(function (c, r) { for (j = 0; j < c; j++) { n++; g += fig(cx + (j - (c - 1) / 2) * 11.2, by - 7 - r * 20, 4.3, d.c.deep); } });
    s += T.svg(g) + T.row(cx - 90, by + 12, 30, '98 quick', 22, { b: 1, w: 180, al: 'center' });
    [0, 1].forEach(function (q) { var X = R - 20 + q * 40; s += T.g('r' + q, T.svg(fig(X, by - 20, 11, d.c.red))); });
    s += T.row(R - 60, by + 12, 30, '2 slow', 22, { b: 1, w: 120, al: 'center', c: T.CLAY }) + T.row(R - 10, by - 84, 30, '8 s', 25, { b: 2, w: 60, c: T.CLAY });
    // the screen in the office: a monitor on a foot
    var mx = x + w - 214, my = B.y + 84;
    s += T.g('of', T.svg(d.line('M' + (mx + 107) + ' ' + (my + 112) + 'v16M' + (mx + 72) + ' ' + (my + 130) + 'h70', 0, 3) + T.box(mx, my, 214, 112, 10, '#DDF0E5', 2.2)) + T.t(mx + 14, my + 8, 'Screen of the team', 19.5, { c: T.MUT }) + T.t(mx + 14, my + 34, '0.2 seconds', 28, { b: 2, c: '#1F5F40' })) + T.g('ne', T.svg(T.tick(mx + 24, my + 90, 10)) + T.row(mx + 42, my + 76, 28, 'No alarm', 20));
    // the flag
    var flag = function (id, X, top, low, a, c, fg, left) { var W2 = 112, q = left ? X - W2 : X; return T.g(id, T.svg(d.line('M' + X + ' ' + top + 'V' + low, 0, 3) + T.box(q, top, W2, 42, 6, c, 1.4)) + T.row(q, top, 42, a, 23, { b: 2, c: fg, w: W2, al: 'center' }) + (left ? '' : T.row(X - 40, by + 12, 30, '0.2 s', 22, { b: 1, w: 80, al: 'center' }))); };
    s += flag('fa', x + 232, by - 150, by - 22, 'average', '#DDF0E5', '#1F5F40') + flag('fp', R - 20, by - 150, by - 44, 'p99', d.c.ok, '#fff', 1);
    return s;
  };
  sc = k.scr({ id: 'f1', open: 1, pair: 'cu3-market', clean: 1, tag: 'Sarah, customer', app: 'Fernpay', field: false, sad: [2, '@eight'], three: [3, '@office'], off: [6, '@topic'], ray: [1, '@sarah'], cue: { want: ['Paid at once', [2, '@eight']], got: ['Eight seconds', [2, '@eight']] }, body: body, panel: panel });
  sc.play('tp', { s: 1.6, o: 0 }, [[1, '@pays', { s: 1, o: 1 }, 220, 200], [1, '@pays', { s: 1.5, o: 0 }, 260, -240]]);
  sc.play('bp', {}, [[1, '@pays', { s: .95 }, 120, 20], [1, '@pays', { s: 1 }, 120, -160], [1, '@pays', { o: 0 }, 160, -340]]); sc.play('bw', { o: 0 }, [[1, '@pays', { o: 1 }, 200, -480]]);
  [['wt', 2, '@eight'], ['of', 3, '@green'], ['ne', 4, '@alarm']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@hide', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@hide', { o: 1 }, 260, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('fa', { y: -20, o: 0 }, [[5, '@average', { y: 0, o: 1 }, 300], [6, '@topic', { o: 0 }, 200]]); sc.play('fp', { y: -26, o: 0 }, [[6, '@slowest', { y: 0, o: 1 }, 320]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Latency'], ['How long people wait,', 'and how to see the slowest'], { on: 6, wait: '@latency' }, '@latency', 100) + t.promise(92, 446, [['Split a wait', '@split'], ['Read p99', '@read'], ['Check a speed test', '@check']], 7) };
  };
})();
