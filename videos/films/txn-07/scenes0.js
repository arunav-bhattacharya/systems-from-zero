/* Step 1, the opening in three parts: a customer in a café, the phone with the wallet app, and behind the scene a switch box with one switch for each database. The payment goes on two wires. The first switch goes on, the second wire breaks.
   At the title one bar joins the two switches, and they go on together. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc, UP = -104;
  // the page of the app: the balance, the lunch, the button. Then the message of her bank for the second payment
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w;
    return T.sum('ba', x, y, w, 'Balance', '$100.00') + T.sum('bb', x, y, w, 'Balance', '$70.00', { bad: 1 }) + T.line('it', x, y + 110, w, 'Café, lunch', '$30.00') + T.btn('bp', x, y + 170, w, 'Pay $30.00') + T.btn('bw', x, y + 170, w, 'One moment ...', { off: 1 }) + T.btn('bf', x, y + 170, w, 'Payment failed', { bad: 1 }) + T.tap('tp', x + w - 40, y + 196)
      + T.g('nl', T.row(x + 2, y + 246, 32, 'New message', 21, { c: T.MUT })) + T.note('nc', x, y + 282, w, ['Your bank:', 'card, $30.00, café']);
  };
  // the box: a plate with four screws, two wires from the payment, two switches, two displays
  var panel = function (B, T) {
    var d = T.d, x = B.x + 8, w = B.w - 16, y = B.y + 172, h = 452, C = [x + 116, x + w - 116], mid = x + w / 2, sy = y + 72, sh = 230, hh = 108, s = '';
    var wire = function (i, c, brk) { var X = C[i], py = B.y + 106; return brk ? d.line('M' + (mid + (i ? 74 : -74)) + ' ' + py + 'H' + X + 'V' + (py + 18), c, 4) + d.line('M' + X + ' ' + (py + 48) + 'V' + (y + 4), c, 4) : d.line('M' + (mid + (i ? 74 : -74)) + ' ' + py + 'H' + X + 'V' + (y + 4), c, 4); };
    var disp = function (i, id, a, fill, c) { return T.g(id, T.svg(T.box(C[i] - 86, sy + sh + 38, 172, 66, 7, fill, 1.4)) + T.row(C[i] - 86, sy + sh + 38, 66, a, 27, { b: 2, c: c, w: 172, al: 'center' })); };
    var lamp = function (i, id, c) { return T.g(id, T.svg(d.disc(C[i] + 68, y + 44, 9, c, 1.4))); };
    s += T.top('h1', '', 'One payment') + T.top('h2', '', 'Only one side', T.CLAY) + T.top('h3', '', 'Both, or none');
    s += T.svg(wire(0, d.c.deep)) + T.g('w1', T.svg(wire(1, d.c.deep))) + T.g('w2', T.svg(wire(1, d.c.red, 1) + T.cross(C[1], B.y + 139, 12)));
    s += T.svg(T.box(mid - 74, B.y + 84, 148, 46, 8, d.c.deep, 1.5)) + T.row(mid - 74, B.y + 84, 46, '$30.00', 24, { b: 2, c: '#fff', w: 148, al: 'center' });
    s += T.svg(T.box(x, y, w, h, 14, d.c.blue, 1.8) + T.box(x + 14, y + 14, w - 28, h - 28, 8, '#fff', 1.2) + [[x + 27, y + 27], [x + w - 27, y + 27], [x + 27, y + h - 27], [x + w - 27, y + h - 27]].map(function (q) { return d.disc(q[0], q[1], 6, d.c.mid, 1.2) + d.line('M' + (q[0] - 3.4) + ' ' + q[1] + 'h6.8', 0, 1.4); }).join(''));
    ['wallets', 'payouts'].forEach(function (q, i) {
      s += T.row(C[i] - 74, y + 27, 34, q, 24, { b: 2, w: 126, al: 'center' }) + T.svg(d.disc(C[i] + 68, y + 44, 9, '#fff', 1.4)) + lamp(i, 'lg' + i, d.c.ok);
      s += T.svg(T.box(C[i] - 48, sy, 96, sh, 10, d.c.mid, 1.6) + T.box(C[i] - 38, sy + 9, 76, sh - 18, 6, d.c.ink, 0)) + T.row(C[i] + (i ? 56 : -96), sy + 8, 28, 'On', 21, { c: T.MUT, w: 40, al: i ? 'left' : 'right' }) + T.row(C[i] + (i ? 56 : -96), sy + sh - 36, 28, 'Off', 21, { c: T.MUT, w: 40, al: i ? 'left' : 'right' });
      s += T.g('s' + i, T.svg(T.box(C[i] - 38, sy + sh - 9 - hh, 76, hh, 6, d.c.deep, 1.4) + d.many(4, function (n) { return d.line('M' + (C[i] - 22) + ' ' + (sy + sh - 9 - hh + 39 + n * 10) + 'h44', '#9DB8E6', 2); })));
    });
    s += disp(0, 'd0', '−$30', '#F3F6FB') + disp(1, 'd1', '+$30', '#F3F6FB') + disp(0, 'o0', 'Saved', d.c.blue) + disp(1, 'x1', 'Lost', d.c.clay, T.CLAY) + disp(0, 'g0', '−$30', d.c.green, '#1F5F40') + disp(1, 'g1', '+$30', d.c.green, '#1F5F40');
    // the bar that joins the two switches
    return s + T.g('bar', T.svg(T.box(C[0] - 52, sy + sh - 9 - hh + 31, C[1] - C[0] + 104, 46, 8, d.c.ok, 1.5)) + T.row(C[0] - 52, sy + sh - 9 - hh + 31, 46, 'Commit', 25, { b: 2, c: '#fff', w: C[1] - C[0] + 104, al: 'center' }), mid, sy + sh - 63);
  };
  sc = k.scr({ id: 'x1', open: 1, pair: 'cu1-cafe', clean: 1, tag: 'Customer', app: 'Wallet', field: false, sad: [3, '@gone'], three: [4, '@app'], off: [6, '@two'], ray: [1, '@customer'], cue: { want: ['Balance: $100.00', [2, '@failed']], got: ['Balance: $70.00', [3, '@gone']] }, body: body, panel: panel });
  sc.play('tp', { s: 1.6, o: 0 }, [[1, '@pays', { s: 1, o: 1 }, 220, 200], [1, '@pays', { s: 1.5, o: 0 }, 260, -240]]);
  sc.play('bp', {}, [[1, '@pays', { s: .95 }, 120, 20], [1, '@pays', { s: 1 }, 120, -160], [1, '@pays', { o: 0 }, 160, -340]]); sc.play('bw', { o: 0 }, [[1, '@pays', { o: 1 }, 200, -480], [2, '@failed', { o: 0 }, 160, 200]]); sc.play('bf', { o: 0 }, [[2, '@failed', { o: 1 }, 200, 60]]);
  sc.play('nl', { in: 1 }, [[2, '@pays', {}, 300]]); sc.play('nc', { in: 1 }, [[2, '@pays', {}, 300]]);
  sc.play('ba', {}, [[3, '@gone', { o: 0 }, 160, 120]]); sc.play('bb', { o: 0 }, [[3, '@gone', { o: 1 }, 240, -40]]);
  // the head line
  sc.play('h1', { x: 14 }, [[5, '@broke', { o: 0 }, 160, 160]]); sc.play('h2', { x: 14, o: 0 }, [[5, '@broke', { o: 1 }, 260, -40], [6, '@two', { o: 0 }, 10, 60]]); sc.play('h3', { x: 14, o: 0 }, [[6, '@two', { o: 1 }, 10, 60]]);
  // the switches: 0 goes on alone. In the cure it goes off, the bar comes, and both go on together
  sc.play('s0', {}, [[5, '@saved', { y: UP }, 320], [6, '@two', { y: 0 }, 300, -300], [6, '@change', { y: UP }, 420]]); sc.play('s1', {}, [[5, '@second', { y: -22 }, 260], [5, '@broke', { y: 0 }, 200, -60], [6, '@change', { y: UP }, 420]]);
  sc.play('bar', { y: -30, o: 0 }, [[6, '@both', { y: 0, o: 1 }, 340], [6, '@change', { y: UP }, 420]]);
  sc.play('w1', {}, [[5, '@broke', { o: 0 }, 100], [6, '@two', { o: 1 }, 200, -300]]); sc.play('w2', { o: 0 }, [[5, '@broke', { o: 1 }, 100], [6, '@two', { o: 0 }, 200, -300]]);
  // the displays and the lamps
  sc.play('d0', {}, [[5, '@saved', { o: 0 }, 120, -160], [6, '@two', { o: 1 }, 200, -400], [6, '@change', { o: 0 }, 160, -330]]); sc.play('o0', { o: 0 }, [[5, '@saved', { o: 1 }, 200, -200], [6, '@two', { o: 0 }, 160, -300]]); sc.play('g0', { o: 0 }, [[6, '@change', { o: 1 }, 260, -330]]);
  sc.play('d1', {}, [[5, '@broke', { o: 0 }, 120, -120], [6, '@two', { o: 1 }, 200, -400], [6, '@change', { o: 0 }, 160, -330]]); sc.play('x1', { o: 0 }, [[5, '@broke', { o: 1 }, 200, -160], [6, '@two', { o: 0 }, 160, -300]]); sc.play('g1', { o: 0 }, [[6, '@change', { o: 1 }, 260, -330]]);
  sc.play('lg0', { o: 0 }, [[5, '@saved', { o: 1 }, 200, -300], [6, '@two', { o: 0 }, 160, -300], [6, '@change', { o: 1 }, 200, -400]]); sc.play('lg1', { o: 0 }, [[6, '@change', { o: 1 }, 200, -400]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html.replace(/9:41/g, '12:41') + t.name(84, 86, ['Two-phase', 'commit'], ['Both databases make their', 'change, or none of them does'], { on: 6, wait: '@two+800' }, '@both', 92) + t.promise(92, 446, [['How two databases agree', '@agree'], ['What a crash does', '@crash'], ['When you need it', '@need']], 7) };
  };
})();
