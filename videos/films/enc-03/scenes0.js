/* Step 1, the opening in three parts: Edith at her window, the page of her payment app with the number of her daughter and a calendar that goes from Monday to Thursday, and behind the scene two people at two typewriters.
   The left one has the letter with all lines. The right one, the older one, types the same letter, and the line with the number is missing, red. At the title only one word of the letter is new, and the line is there, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, day = function (id, s) { return T.g(id, T.row(x + w - 128, y + 20, 40, s, 23, { b: 2, w: 128, al: 'center' })); };
    var s = T.t(x, y, 'My page', 27, { b: 2 }) + T.t(x, y + 36, 'Edith', 22, { c: T.MUT });
    s += T.svg(T.box(x + w - 128, y - 4, 128, 68, 10, '#fff', 1.3, '#8EA3C6') + T.box(x + w - 128, y - 4, 128, 18, 6, '#BFD0EE', 0) + T.d.disc(x + w - 104, y - 3, 4, '#24345A', 0) + T.d.disc(x + w - 24, y - 3, 4, '#24345A', 0)) + day('d1', 'Monday') + day('d2', 'Tuesday') + day('d3', 'Thursday');
    s += [['k1', '10:02'], ['k2', '18:15'], ['k3', '20:10']].map(function (q) { return T.g(q[0], T.t(x + 4, y - 108, q[1], 20, { b: 1, c: T.MUT })); }).join('');
    s += T.g('fe', T.t(x, y + 98, 'For an emergency', 21, { c: T.MUT })) + T.btn('sb', x, y + 372, w, 'Save');
    s += T.svg(T.box(x, y + 130, w, 104, 14, '#F3F6FB', 1.3, '#B9C6DC')) + T.t(x + 16, y + 142, 'My daughter', 21, { c: T.MUT });
    s += T.g('em', T.svg(T.dash(x + 12, y + 176, w - 24, 46, 9, '#C99283'))) + T.g('nu', T.row(x + 16, y + 176, 46, '01632 960142', 27, { b: 2 }));
    s += T.g('sv', T.svg(T.box(x, y + 250, w, 54, 12, '#DDF0E5', 1.3, '#79AF8E') + T.tick(x + 30, y + 277, 12)) + T.row(x + 54, y + 250, 54, 'Saved', 24, { b: 2, c: '#1F5F40' }));
    return s + T.g('go', T.svg(T.box(x, y + 250, w, 54, 12, '#F8E4DC', 1.3, '#CF8F7C')) + T.row(x, y + 250, 54, 'No number', 24, { b: 2, c: T.CLAY, w: w, al: 'center' })) + T.g('ne', T.row(x, y + 318, 32, 'No error', 21, { c: T.MUT, w: w, al: 'center' }));
  };
  var panel = function (B, T) {
    var d = T.d, W = 212, g = B.w - 2 * W, top = B.y + 92, s = '', X = [B.x, B.x + W + g], PY = top + 92, PH = 250, LY = function (i) { return PY + 18 + i * 44; };
    s += T.top('h1', '', 'The same letter') + T.top('h2', '', 'One line is missing', T.CLAY) + T.top('h3', '', 'One word is new');
    // one place: a person behind a typewriter, and the letter that comes out of it
    var place = function (x, top1, hair, skin) {
      var m = x + W / 2, ty = PY + PH, q = '', r, c;
      q += d.shape('M' + (m - 62) + ' ' + PY + 'v-10a34 30 0 0 1 34 -30h56a34 30 0 0 1 34 30v10Z', top1, 1.5) + T.box(m - 11, PY - 52, 22, 20, 6, skin, 1.2) + d.disc(m, PY - 66, 25, skin, 1.5) + d.shape('M' + (m - 26) + ' ' + (PY - 62) + 'a26 27 0 0 1 52 0c-7 -12 -15 -15 -26 -15s-19 3 -26 15Z', hair, 1.5) + d.disc(m - 9, PY - 62, 2, '#24345A', 0) + d.disc(m + 9, PY - 62, 2, '#24345A', 0) + d.line('M' + (m - 6) + ' ' + (PY - 52) + 'q6 4 12 0', '#24345A', 1.5);
      q += T.box(x + 8, PY, W - 16, PH + 6, 3, '#FFFFFF', 1.6);
      // the typewriter: its roller, its body, three rows of keys
      q += T.box(x - 2, ty - 4, W + 4, 20, 10, '#8794AE', 1.5) + T.box(x + 10, ty + 14, W - 20, 30, 6, d.c.mid, 1.5) + d.shape('M' + (x + 10) + ' ' + (ty + 40) + 'H' + (x + W - 10) + 'L' + (x + W) + ' ' + (ty + 104) + 'H' + x + 'Z', d.c.blue, 1.5);
      for (r = 0; r < 3; r++) for (c = 0; c < 9; c++) q += d.disc(x + 24 + c * 20.5, ty + 54 + r * 17, 5.6, '#fff', 1.2);
      return T.svg(q);
    };
    s += place(X[0], '#7FA0D2', '#6B4A35', '#E8CBB2') + place(X[1], '#A3AEC2', '#B9BEC9', '#E2BFA4');
    s += T.row(X[0], PY + PH + 112, 34, 'new program', 22, { b: 2, w: W, al: 'center' }) + T.row(X[1], PY + PH + 112, 34, 'older program', 22, { b: 2, w: W, al: 'center' });
    var ln = function (x, i, q, o) { return T.t(x + 20, LY(i), q, 20.5, o || { b: 1 }); }, all = ['Edith', 'Language: English', 'Letters: normal', 'Daughter:', '01632 960142'];
    s += all.map(function (q, i) { return ln(X[0], i, q); }).join('');
    s += [0, 1].map(function (i) { return T.g('l' + i, ln(X[1], i, all[i])); }).join('') + T.g('l2', ln(X[1], 2, 'Letters: large'));
    s += T.g('mi', T.svg(T.box(X[1] + 16, LY(3) - 8, W - 32, 88, 7, '#F8DDD3', 1.8, '#A03E28')) + T.row(X[1] + 16, LY(3) - 8, 88, 'no number', 23, { b: 2, c: T.CLAY, w: W - 32, al: 'center' }));
    s += T.g('ok', T.svg(T.box(X[1] + 16, LY(3) - 8, W - 32, 88, 7, '#DDF0E5', 1.8, '#2F7D55')) + T.t(X[1] + 24, LY(3), all[3], 20.5, { b: 1, c: '#1F5F40' }) + T.t(X[1] + 24, LY(4), all[4], 21.5, { b: 2, c: '#1F5F40' }));
    return s + T.g('wd', T.svg(d.line('M' + (X[1] + 20) + ' ' + (LY(2) + 30) + 'H' + (X[1] + 152), T.BLUE, 3)));
  };
  sc = k.scr({ id: 'e1', open: 1, pair: 'cu5-window', clean: 1, tag: 'Edith', app: 'Fernpay', field: false, sad: [3, '@gone'], three: [4, '@older'], off: [5, '@topic'], ray: [1, '@payment'],
    cue: { want: ['Number stays', [2, '@saved']], got: ['Number is gone', [3, '@gone#2']] }, body: body, panel: panel });
  sc.play('nu', { o: 0 }, [[1, '@telephone', { o: 1 }, 220], [3, '@gone', { o: 0 }, 160], [3, '@types', { o: 1 }, 220], [3, '@gone#2', { o: 0 }, 160]]);
  sc.play('em', {}, [[1, '@telephone', { o: 0 }, 120], [3, '@gone', { o: 1 }, 200], [3, '@types', { o: 0 }, 120], [3, '@gone#2', { o: 1 }, 200]]);
  sc.play('fe', { o: 0 }, [[2, '@emergency', { o: 1 }, 200]]);
  sc.play('sv', { o: 0 }, [[2, '@saved', { o: 1 }, 220], [3, '@next', { o: 0 }, 140], [3, '@types', { o: 1 }, 220, -420], [3, '@later', { o: 0 }, 140, 200]]);
  sc.play('go', { o: 0 }, [[3, '@gone', { o: 1 }, 200], [3, '@types', { o: 0 }, 140], [3, '@gone#2', { o: 1 }, 200]]);
  sc.play('ne', { o: 0 }, [[4, '@error', { o: 1 }, 200]]);
  [['k1', '', '@next'], ['k2', '@next', '@two'], ['k3', '@two', '']].forEach(function (q) { var m = []; if (q[1]) m.push([3, q[1], { o: 1 }, 180, -140]); if (q[2]) m.push([3, q[2], { o: 0 }, 140]); sc.play(q[0], q[1] ? { o: 0 } : {}, m); });
  sc.play('d1', {}, [[3, '@next', { o: 0 }, 140]]); sc.play('d2', { o: 0 }, [[3, '@next', { o: 1 }, 180, -140], [3, '@two', { o: 0 }, 140]]); sc.play('d3', { o: 0 }, [[3, '@two', { o: 1 }, 180, -140]]);
  sc.play('h1', {}, [[4, '@know', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[4, '@know', { o: 1 }, 220, -40], [5, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[5, '@topic', { o: 1 }, 10, 60]]);
  [0, 1, 2].forEach(function (i) { sc.play('l' + i, { o: 0 }, [[4, '@writes', { o: 1 }, 200, -i * 330]]); });
  sc.play('mi', { o: 0 }, [[4, '@know', { o: 1 }, 240], [5, '@topic', { o: 0 }, 160]]); sc.play('ok', { o: 0 }, [[5, '@topic', { o: 1 }, 240, -180]]); sc.play('wd', { o: 0 }, [[5, '@topic', { o: 1 }, 240, -180]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html.replace(/9:41/g, '') + t.name(84, 86, ['The telephone number', 'that goes away'], ['Old and new programs', 'on the same data'], { on: 5, wait: '@topic+800' }, '@topic', 56) + t.promise(92, 446, [['Find the lost number', '@find'], ['Move data in a live app', '@move']], 6) };
  };
})();
