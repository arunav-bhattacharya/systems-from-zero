/* Step 1, the opening in three parts: Adam behind the counter of his shop, his phone with two sums for one day, and behind the scene a tree: one trunk (payments) and three branches (index, sales page, report).
   Yesterday a person wrote "right" on the wrong fruit. Today a red one hangs there again. Beside the title it falls off, and a new one grows out of the trunk: 480, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w, d = T.d;
    return T.g('hi', T.svg(tl.ladderG(x + w / 2 - 62, y + 96, 1.15) + tl.drillG(x + w / 2 + 34, y + 104, 1.05)) + T.row(x, y + 164, 36, 'Hardware shop', 25, { b: 1, w: w, al: 'center' }) + T.row(x, y + 200, 32, 'paid with Fernpay', 21, { c: T.MUT, w: w, al: 'center' }))
      + T.g('sl', T.svg(T.box(x, y + 6, w, 132, 16, '#F3F6FB', 1.3)) + T.row(x, y + 16, 36, 'Sales today', 24, { b: 1, w: w, al: 'center' })) + T.g('s5', T.row(x, y + 58, 66, '$520', 50, { b: 2, w: w, al: 'center' }))
      + T.g('ne', T.svg('<circle cx="' + (x + w / 2) + '" cy="' + (y + 168) + '" r="23" fill="#B24A31"/>' + d.line('M' + (x + w / 2 - 11) + ' ' + (y + 162) + 'h22m-22 12h22M' + (x + w / 2 + 7) + ' ' + (y + 154) + 'l-14 28', '#fff', 3.2)))
      + T.g('rp', T.svg(d.sheet(x, y + 198, w, 148, '#FFFFFF', 26)) + T.row(x, y + 210, 36, 'Report of the day', 23, { b: 1, w: w, al: 'center' }) + T.svg(d.line('M' + (x + 24) + ' ' + (y + 250) + 'h' + (w - 48), '#C3D1E8', 1.5))) + T.g('s4', T.row(x, y + 262, 66, '$480', 50, { b: 2, w: w, al: 'center' }))
      + T.g('dd', T.row(x, y + 58, 66, '...', 50, { b: 2, w: w, al: 'center', c: T.MUT }) + T.row(x, y + 262, 66, '...', 50, { b: 2, w: w, al: 'center', c: T.MUT }))
      + T.g('fr5', T.svg('<rect x="' + (x + 2) + '" y="' + (y + 8) + '" width="' + (w - 4) + '" height="128" rx="15" fill="none" stroke="#B24A31" stroke-width="4"/>'));
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 6, w = B.w - 12, cx = x + w / 2, by = B.y + 608, s = '', TR = '#D9C6AC', TE = '#8A6E4B';
    var X1 = x + 74, X3 = x + w - 74, Y1 = B.y + 300, Y2 = B.y + 216;
    s += T.top('h1', '', 'Yesterday: typed by hand') + T.top('h2', '', 'Today: wrong again', T.CLAY) + T.top('h3', '', 'It all grows from the trunk', OK);
    // the crown, the trunk with its three branches, the ground
    var leaf = function (X, Y, r, a) { return '<ellipse cx="' + X + '" cy="' + Y + '" rx="' + r + '" ry="' + r * .48 + '" transform="rotate(' + a + ' ' + X + ' ' + Y + ')" fill="#BFDDC9" stroke="#6F9F7F" stroke-width="1.100"/>'; };
    var br = function (p, W2) { return d.line(p, TE, W2 + 3.2) + d.line(p, TR, W2); };
    s += T.svg('<path d="M' + (x + 30) + ' ' + (B.y + 408) + ' C' + (x - 30) + ' ' + (B.y + 340) + ' ' + (x - 30) + ' ' + (B.y + 190) + ' ' + (x + 82) + ' ' + (B.y + 176) + ' C' + (x + 96) + ' ' + (B.y + 58) + ' ' + (x + w - 96) + ' ' + (B.y + 58) + ' ' + (x + w - 82) + ' ' + (B.y + 176) + ' C' + (x + w + 30) + ' ' + (B.y + 190) + ' ' + (x + w + 30) + ' ' + (B.y + 340) + ' ' + (x + w - 30) + ' ' + (B.y + 408) + ' C' + (x + w - 90) + ' ' + (B.y + 436) + ' ' + (x + 90) + ' ' + (B.y + 436) + ' ' + (x + 30) + ' ' + (B.y + 408) + 'Z" fill="#EFF7F1" stroke="#A9CBB5" stroke-width="1.500"/>');
    s += T.svg(d.line('M' + x + ' ' + by + 'H' + (x + w), '#8FA98F', 3) + br('M' + (cx - 20) + ' ' + (B.y + 470) + 'C' + (cx - 30) + ' ' + (B.y + 400) + ' ' + X1 + ' ' + (B.y + 420) + ' ' + X1 + ' ' + (Y1 + 44), 17) + br('M' + (cx + 20) + ' ' + (B.y + 470) + 'C' + (cx + 30) + ' ' + (B.y + 400) + ' ' + X3 + ' ' + (B.y + 420) + ' ' + X3 + ' ' + (Y1 + 44), 17) + br('M' + cx + ' ' + (B.y + 470) + 'V' + (Y2 + 56), 21)
      + '<path d="M' + (cx - 96) + ' ' + by + ' C' + (cx - 76) + ' ' + (by - 24) + ' ' + (cx - 76) + ' ' + (by - 80) + ' ' + (cx - 46) + ' ' + (B.y + 440) + ' H' + (cx + 46) + ' C' + (cx + 76) + ' ' + (by - 80) + ' ' + (cx + 76) + ' ' + (by - 24) + ' ' + (cx + 96) + ' ' + by + ' Z" fill="' + TR + '" stroke="' + TE + '" stroke-width="1.700"/>'
      + [[X1 + 34, 400, -24], [X1 - 24, 392, 22], [X3 - 34, 400, 24], [X3 + 24, 392, -22], [cx - 30, 370, 24], [cx + 32, 340, -24], [cx - 30, 318, 24], [cx - 92, 412, 14], [cx + 94, 412, -14]].map(function (q) { return leaf(q[0], B.y + q[1], 16, q[2]); }).join(''));
    s += T.row(cx - 80, by - 66, 40, 'payments', 25, { b: 2, c: '#4B3A22', w: 160, al: 'center' });
    var apple = function (X, Y, r, c, st) { return d.line('M' + X + ' ' + (Y - r + 4) + 'v-13', TE, 3.4) + d.disc(X, Y, r, c, 2, st); };
    s += T.svg(apple(X1, Y1, 42, '#FFFFFF', '#5F7FB8') + [0, 1, 2].map(function (i) { return d.line('M' + (X1 - 20) + ' ' + (Y1 - 12 + i * 13) + 'h12m10 0h18', '#5F7FB8', 3.4); }).join('') + apple(X3, Y1, 42, '#FFFFFF', '#5F7FB8'));
    s += T.g('r4', T.row(X3 - 42, Y1 - 20, 40, '480', 27, { b: 2, c: '#1D3566', w: 84, al: 'center' })) + T.row(X3 - 60, Y1 - 92, 30, 'report', 22, { b: 1, w: 120, al: 'center' }) + T.row(cx - 80, Y2 - 104, 30, 'sales page', 22, { b: 1, w: 160, al: 'center' });
    var big = function (id, s1, z, c, st, fg) { return T.g(id, T.svg(apple(cx, Y2, 52, c, st)) + T.row(cx - 52, Y2 - 24, 48, s1, z, { b: 2, c: fg, w: 104, al: 'center' }), cx, Y2); };
    s += big('fy', '', 25, '#F6D5CB', '#B24A31', '#8E3A26') + T.g('fw', T.row(cx - 52, Y2 - 24, 48, 'wrong', 25, { b: 2, c: '#8E3A26', w: 104, al: 'center' }), cx, Y2) + T.g('pt', T.svg(d.box(cx - 36, Y2 - 28, 72, 56, 5, '#FFFFFF', 1.6)) + T.row(cx - 36, Y2 - 27, 28, 'right', 22, { b: 2, c: '#1D3566', w: 72, al: 'center' }) + T.row(cx - 36, Y2 - 2, 28, 'sum', 22, { b: 2, c: '#1D3566', w: 72, al: 'center' }), cx, Y2) + T.g('pn', T.svg(tl.penG(cx + 34, Y2 + 4, 1.05)));
    s += big('fr', '520', 33, '#F6D5CB', '#B24A31', '#8E3A26') + big('fn', '520', 33, '#FFFFFF', '#5F7FB8', '#1D3566') + big('fg', '480', 33, '#CFE8DF', '#2F7D55', OK) + T.g('tk', T.svg(T.tick(cx + 44, Y2 - 38, 15)));
    return s;
  };
  sc = k.scr({ id: 'f1', open: 1, pair: 'cu6-shop', clean: 1, tag: 'Adam, owner of a shop', app: 'Fernpay', field: false, sad: [3, '@eighty'], three: [4, '@yesterday'], off: [6, '@video'], ray: [1, '@app'], cue: { want: ['Sales: $480', [5, '@today']], got: ['Sales: $520', [5, '@wrong']] }, body: body, panel: panel });
  var on = function (id, b, w, lead) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 220, lead || 0]]); };
  sc.play('hi', { o: 0 }, [[1, '@hardware', { o: 1 }, 220], [2, '@opens', { o: 0 }, 160]]);
  on('sl', 2, '@page'); sc.play('s5', { o: 0 }, [[2, '@five', { o: 1 }, 220], [4, '@yesterday', { o: 0 }, 160], [5, '@today', { o: 1 }, 220]]); sc.play('rp', { y: 30, o: 0 }, [[3, '@report', { y: 0, o: 1 }, 320]]); sc.play('s4', { o: 0 }, [[3, '@four', { o: 1 }, 220], [4, '@yesterday', { o: 0 }, 160], [5, '@today', { o: 1 }, 220]]); sc.play('dd', { o: 0 }, [[4, '@yesterday', { o: 1 }, 220], [5, '@today', { o: 0 }, 160]]); on('r4', 5, '@today'); on('ne', 4, '@not'); on('fr5', 5, '@wrong');
  sc.play('h1', { o: 0 }, [[4, '@yesterday', { o: 1 }, 200], [5, '@today', { o: 0 }, 140]]); sc.play('h2', { o: 0 }, [[5, '@wrong', { o: 1 }, 220], [6, '@video', { o: 0 }, 120]]); sc.play('h3', { o: 0 }, [[6, '@truth', { o: 1 }, 260]]);
  sc.play('fy', { o: 0 }, [[4, '@yesterday', { o: 1 }, 200], [5, '@today', { o: 0 }, 160]]); ['pt', 'pn'].forEach(function (i) { sc.play(i, { o: 0 }, [[4, '@typed', { o: 1 }, 240], [5, '@today', { o: 0 }, 160]]); });
  sc.play('fw', { o: 0 }, [[4, '@yesterday', { o: 1 }, 200], [4, '@typed', { o: 0 }, 120, 100]]);
  sc.play('fr', { o: 0 }, [[5, '@wrong', { o: 1 }, 240], [6, '@video', { o: 0 }, 160]]);
  sc.play('fn', { o: 0, y: 0 }, [[6, '@video', { o: 1, y: 0 }, 160], [6, '@truth', { o: 1, y: 0 }, 10], [6, '@truth', { o: 1, y: 340, x: 150 }, 620, -60], [6, '@repair', { o: 0, y: 340, x: 150 }, 200]]);
  sc.play('fg', { s: .05, o: 0 }, [[6, '@repair', { s: .2, o: 1 }, 80], [6, '@repair', { s: 1, o: 1 }, 620, -100]]); sc.play('tk', { o: 0 }, [[6, '@copies', { o: 1 }, 220, -200]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html.replace(/9:41/g, '') + t.name(84, 92, ['The record', 'and its copies'], ['Which place holds the truth,', 'and how to repair the others'], { on: 6, wait: '@video+300' }, '@truth', 88) + t.promise(92, 452, [['Find the record', '@truth'], ['Repair its copies', '@repair']], 6) };
  };
})();
