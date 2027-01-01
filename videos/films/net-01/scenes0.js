/* Step 1, the opening in three parts: Ivo on the platform, the app that waits two seconds, and behind the scene the way to the server as a lane with three barriers: name, connection, key. Behind them the window with a green lamp: 20 ms.
   The ticket goes up and stops at each barrier. At the title the barriers stand open in green, and the ticket goes straight to the window. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w;
    return T.line('it', x, y + 4, w, 'One ticket', '$4.80') + T.btn('bp', x, y + 64, w, 'Buy $4.80') + T.btn('bw', x, y + 64, w, 'One moment ...', { off: 1 }) + T.tap('tp', x + w - 40, y + 90)
      + T.sum('wt', x, y + 138, w, 'You wait', '2 seconds', { bad: 1 }) + T.g('tr', T.svg(T.box(x, y + 262, w, 92, 14, '#F8E4DC', 1.2)) + T.t(x + 16, y + 274, 'The doors', 20.5, { c: T.MUT }) + T.t(x + 16, y + 304, 'are closed', 27, { b: 2, c: T.CLAY }));
  };
  var YB = [454, 362, 270], Y0 = 560, panel = function (B, T) {
    var d = T.d, x = B.x + 8, cx = x + 92, s = '', N = ['Name', 'Connection', 'Key'];
    s += T.top('h1', '', 'The way to the server') + T.top('h2', '', 'Three trips first', T.CLAY) + T.top('h3', '', 'Only one trip');
    // the lane and the window
    s += T.svg(T.box(cx - 62, B.y + 190, 124, 412, 10, '#F3F6FB', 1.4) + d.line('M' + cx + ' ' + (B.y + 206) + 'V' + (B.y + 590), '#B9C6DC', 2.4));
    s += T.svg(T.box(cx - 84, B.y + 88, 168, 102, 10, d.c.blue, 1.8) + T.box(cx - 52, B.y + 132, 104, 58, 5, '#fff', 1.4)) + T.row(cx - 84, B.y + 92, 34, 'Server', 23, { b: 2, w: 168, al: 'center' });
    s += T.g('lamp', T.svg(d.disc(cx + 112, B.y + 126, 11, d.c.ok, 1.4)) + T.t(cx + 132, B.y + 108, '20 ms', 27, { b: 2, c: '#1F5F40' }) + T.t(cx + 132, B.y + 142, 'of work', 20.5, { c: T.MUT }));
    YB.forEach(function (v, i) {
      var y = B.y + v, post = d.line('M' + (cx - 74) + ' ' + (y - 26) + 'v52M' + (cx + 74) + ' ' + (y - 26) + 'v52', 0, 5);
      s += T.svg(post) + T.g('c' + i, T.svg(T.box(cx - 74, y - 9, 148, 18, 5, d.c.clay, 1.5) + [0, 1, 2, 3].map(function (n) { return d.line('M' + (cx - 54 + n * 34) + ' ' + (y + 6) + 'l10 -12', d.c.red, 5); }).join(''))) + T.g('o' + i, T.svg(d.line('M' + (cx - 74) + ' ' + (y - 8) + 'l-34 -56', d.c.ok, 9)));
      s += T.g('n' + i, T.t(cx + 104, y - 28, N[i], 24, { b: 2 }) + T.t(cx + 104, y + 4, 'half a second', 20.5, { c: T.CLAY }));
      s += T.g('m' + i, T.t(cx + 104, y - 28, N[i], 24, { b: 2 }) + T.t(cx + 104, y + 4, 'is there', 20.5, { c: '#1F5F40' }));
    });
    return s + T.g('pk', T.svg(T.box(cx - 44, B.y + Y0 - 20, 88, 40, 7, d.c.deep, 1.5)) + T.row(cx - 44, B.y + Y0 - 20, 40, 'ticket', 21, { b: 2, c: '#fff', w: 88, al: 'center' }));
  };
  sc = k.scr({ id: 'n1', open: 1, pair: 'cu8-platform', clean: 1, tag: 'Ivo, customer', app: 'Cityline', field: false, sad: [2, '@doors'], three: [3, '@office'], off: [6, '@topic'], ray: [1, '@ivo'], cue: { want: ['Ticket at once', [2, '@seconds']], got: ['Two seconds', [2, '@seconds']] }, body: body, panel: panel });
  sc.play('tp', { s: 1.6, o: 0 }, [[1, '@buys', { s: 1, o: 1 }, 220, 200], [1, '@buys', { s: 1.5, o: 0 }, 260, -240]]);
  sc.play('bp', {}, [[1, '@buys', { s: .95 }, 120, 20], [1, '@buys', { s: 1 }, 120, -160], [1, '@buys', { o: 0 }, 160, -340]]); sc.play('bw', { o: 0 }, [[1, '@buys', { o: 1 }, 200, -480]]);
  [['wt', 2, '@seconds'], ['tr', 2, '@close'], ['lamp', 3, '@green']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  sc.play('h1', {}, [[5, '@three', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@three', { o: 1 }, 260, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  [0, 1, 2].forEach(function (i) { sc.play('n' + i, { o: 0 }, [[5, '@three', { o: 1 }, 220, -i * 260], [6, '@topic', { o: 0 }, 160, 100]]); sc.play('m' + i, { o: 0 }, [[6, '@topic', { o: 1 }, 220]]); sc.play('c' + i, {}, [[6, '@topic', { o: 0 }, 160, -i * 120]]); sc.play('o' + i, { o: 0 }, [[6, '@topic', { o: 1 }, 200, -i * 120]]); });
  sc.play('pk', {}, [[5, '@three', { y: YB[0] - Y0 + 46 }, 380], [6, '@click', { y: 196 - Y0 + 40 }, 900]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['The network'], ['What happens between', 'your click and the answer'], { on: 6, wait: '@network' }, '@network', 88) + t.promise(92, 446, [['Follow one request', '@follow'], ['Read its addresses', '@addresses'], ['See where the time goes', '@time']], 7) };
  };
})();
