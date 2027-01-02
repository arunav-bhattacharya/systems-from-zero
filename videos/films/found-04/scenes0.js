/* Step 1, the opening in three parts: David on the steps of his university at noon, his phone with the app Postly, and behind the scene a copy machine from the front.
   One sheet of the singer lies on the glass, a mountain of paper comes out at the side and covers the five sheets of David. Beside the title the sheet of the singer hangs on a board, one time, and the five of David lie on top of the tray. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc, OK = '#1F5F40';
  var face = function (x, y, z, who) { return '<g>' + k.ink.portrait(x, y, z, who, 1, {}) + '</g>'; };
  var body = function (b, T) {
    var x = b.x, y = b.y + 2, w = b.w, d = T.d, cx = x + w / 2, s = '';
    // the first page of the app; the post of David; the phone of a friend; the post of the singer
    s += T.g('hm', T.svg(d.box(cx - 46, y + 128, 92, 92, 22, '#2E5FB4', 0) + d.box(cx - 26, y + 150, 52, 40, 6, '#FFFFFF', 0) + d.disc(cx + 12, y + 162, 5, '#EBC873', 0) + d.shape('M' + (cx - 20) + ' ' + (y + 186) + 'l14 -16 10 9 8 -7 8 14Z', '#8FB0EA', 0)) + T.row(x, y + 236, 44, 'Postly', 33, { b: 2, w: w, al: 'center' }) + T.row(x, y + 278, 32, 'share your photos', 21, { c: T.MUT, w: w, al: 'center' }));
    var post = function (id, top, who, name, tm, kind, cap, low, tc) { return T.g(id, T.svg(d.box(x, top, w, 268, 16, '#FFFFFF', 1.6, '#8EA3C6') + face(x + 34, top + 56, .54, who) + tl.pic(cx, top + 136, w - 24, 128, kind)) + T.row(x + 66, top + 10, 28, name, 22, { b: 2 }) + T.row(x + 66, top + 36, 26, tm, 20.5, { b: tc ? 2 : 1, c: tc || T.MUT }) + (cap ? T.row(x + 14, top + 204, 30, cap, 22, { b: 1 }) + T.row(x + 14, top + 232, 28, low, 20.5, { c: T.MUT }) : T.row(x + 14, top + 212, 40, low, 24, { b: 2, c: T.BLUE }))); };
    s += post('pd', y + 4, 'cu8', 'David', '12:00', 'noodles', 'Come, we eat here!', 'to 5 friends');
    s += T.g('fr', T.svg(d.box(x, y - 2, w, 38, 10, '#E8EDF5', 0)) + T.row(x, y - 2, 38, 'phone of a friend', 21, { b: 1, w: w, al: 'center' })) + post('pf', y + 44, 'cu8', 'David', '12:05', 'noodles', 'Come, we eat here!', 'to 5 friends', T.CLAY);
    s += T.g('wk', T.svg(['cu22', 'cu15', 'cu20', 'cu21', 'cu25'].map(function (q, i) { return face(x + 28 + i * (w - 56) / 4, y + 358, .5, q); }).join('')) + T.row(x, y + 362, 30, 'already at another place', 21, { b: 1, c: T.CLAY, w: w, al: 'center' }));
    // beside the phone of the friend: Postly itself
    var ox = x - 262, oy = y + 150; s += T.g('ok', T.svg(d.box(ox, oy, 216, 132, 14, '#E7F5EC', 1.6, '#7FB59B') + T.tick(ox + 26, oy + 67, 10) + T.tick(ox + 26, oy + 105, 10)) + T.row(ox + 16, oy + 10, 34, 'Postly', 24, { b: 2 }) + T.row(ox + 46, oy + 51, 32, 'all parts work', 21, { b: 1, c: OK })) + T.g('ok2', T.row(ox + 46, oy + 89, 32, 'no error', 21, { b: 1, c: OK }));
    var q0 = y + 108; s += T.g('ps', T.svg(d.box(x, q0, w, 288, 16, '#FFFFFF', 1.6, '#8EA3C6') + face(x + 36, q0 + 64, .6, 'cu14') + tl.pic(cx, q0 + 152, w - 24, 128, 'singer')) + T.row(x + 72, q0 + 8, 30, 'a singer', 23, { b: 2 }) + T.row(x + 72, q0 + 39, 38, '12:00:00', 31, { c: T.MUT }) + T.row(x, q0 + 226, 48, 'to 3,000,000 fans', 29, { b: 2, c: T.BLUE, w: w, al: 'center' }))
      + T.g('pd2', T.svg(d.box(x, y + 4, w, 92, 14, '#FFFFFF', 1.6, '#8EA3C6') + tl.pic(x + 50, y + 50, 76, 52, 'noodles')) + T.row(x + 100, y + 13, 32, 'David', 23, { b: 2 }) + T.row(x + 100, y + 46, 40, '12:00:01', 31, { c: T.MUT }));
    return s;
  };
  var panel = function (B, T) {
    var d = T.d, x = B.x + 2, w = B.w - 4, s = '', my = B.y + 420, mx = x, mw = 178, tx = x + mw, floor = B.y + 620, i, j, c = d.c;
    s += T.top('h1', '', 'One sheet, many copies') + T.top('h2', '', 'One sheet on a board', OK);
    // the machine from the front: feet, body with two drawers, the head with the glass and the lid
    s += T.svg(d.box(mx + 12, floor - 10, 26, 12, 2, c.ink, 0) + d.box(mx + mw - 38, floor - 10, 26, 12, 2, c.ink, 0) + d.box(mx, my, mw, floor - my - 8, 8, c.blue, 1.7) + [0, 1].map(function (q) { return d.box(mx + 16, my + 82 + q * 54, mw - 32, 44, 5, '#FFFFFF', 1.4) + d.box(mx + mw / 2 - 24, my + 98 + q * 54, 48, 11, 5, c.mid, 1.2); }).join('') + d.box(mx - 4, my - 32, mw + 8, 34, 7, c.mid, 1.7) + d.box(mx + 12, my + 18, 74, 44, 6, '#24345A', 1.3) + d.disc(mx + 110, my + 40, 11, '#CFE8DF', 1.5) + d.disc(mx + 142, my + 40, 11, '#FFFFFF', 1.5));
    s += T.svg(d.box(mx + 8, my - 40, mw - 16, 9, 2, '#EAF2FD', 1.3) + d.shape('M' + (mx + 4) + ' ' + (my - 42) + 'L' + (mx - 2) + ' ' + (my - 168) + 'L' + (mx + 10) + ' ' + (my - 169) + 'L' + (mx + 16) + ' ' + (my - 42) + 'Z', c.mid, 1.6));
    s += T.g('gl', T.svg(d.box(mx + 42, my - 48, 100, 7, 1, '#FFFFFF', 1.6)) + T.row(mx + 24, my - 130, 30, 'the singer', 21, { b: 2, c: T.BLUE, w: 140, al: 'center' }) + T.svg(d.line('M' + (mx + 92) + ' ' + (my - 98) + 'V' + (my - 56) + 'm-7 -9l7 9 7 -9', '#2E5FB4', 2.6)) + T.row(mx + 24, my - 158, 30, '1 sheet of', 21, { w: 140, al: 'center' }));
    // the tray at the right, the five sheets of David, and the mountain in six layers that come one after the other
    var tw = w - mw - 2, base = floor - 8; s += T.svg(d.box(tx, base - 6, tw, 12, 3, c.mid, 1.5) + d.line('M' + (tx + tw - 18) + ' ' + (base + 6) + 'V' + (floor + 2), c.ink, 4));
    var five = function (top, fill, st, col) { return T.svg([0, 1, 2, 3, 4].map(function (q) { return d.box(tx + 12 + (q % 2) * 5, top + q * 13, tw - 32, 11, 1.5, fill, 1.5, st); }).join('')); };
    s += T.g('dr', five(base - 72, c.clay, c.red) + T.svg(d.box(tx + 22, base - 71, tw - 50, 62, 7, '#FFFFFF', 1.6, c.red)) + T.row(tx + 22, base - 68, 30, 'David: 5,', 21, { b: 2, c: T.CLAY, w: tw - 50, al: 'center' }) + T.row(tx + 22, base - 40, 28, 'still waiting', 21, { b: 2, c: T.CLAY, w: tw - 50, al: 'center' }));
    for (j = 0; j < 6; j++) { var g = ''; for (i = 0; i < 9; i++) { var q = j * 9 + i, yy = base - 82 - q * 8.2, nar = Math.min(44, q * .9), off = (q * 7 % 5) * 2.4; g += d.box(tx + 4 + nar / 2 + off, yy, tw - 16 - nar, 6.4, 1, '#FFFFFF', 1.25, '#5F7FB8'); } s += T.g('m' + j, T.svg(g)); }
    s += T.g('ml', T.svg(d.box(tx + 18, B.y + 330, tw - 38, 66, 9, '#FFFFFF', 1.8, c.red)) + T.row(tx + 18, B.y + 334, 30, '3,000,000', 24, { b: 2, c: T.CLAY, w: tw - 38, al: 'center' }) + T.row(tx + 18, B.y + 362, 28, 'copies', 21, { b: 1, c: T.CLAY, w: tw - 38, al: 'center' }));
    // the board beside the machine with the one sheet; the five of David on top of the tray
    s += T.g('bd', T.svg(d.line('M' + (tx + 24) + ' ' + (B.y + 300) + 'V' + (base - 8) + 'M' + (tx + tw - 24) + ' ' + (B.y + 300) + 'V' + (base - 8), '#A88A5E', 7) + d.box(tx - 6, B.y + 96, tw + 4, 214, 8, '#F0E4D2', 2, '#A88A5E')));
    s += T.g('sh', T.svg(d.box(tx + 10, B.y + 112, tw - 28, 182, 3, '#FFFFFF', 1.8) + tl.pic(tx + tw / 2 - 4, B.y + 182, tw - 48, 90, 'singer') + d.disc(tx + tw / 2 - 4, B.y + 114, 6, c.red, 0)) + T.row(tx + 10, B.y + 236, 28, 'the singer', 21, { b: 2, w: tw - 28, al: 'center' }) + T.row(tx + 10, B.y + 262, 26, 'one time', 20.5, { c: T.MUT, w: tw - 28, al: 'center' }));
    s += T.g('dg', five(base - 72, c.green, c.ok) + T.svg(d.box(tx + 30, base - 54, tw - 68, 32, 7, '#FFFFFF', 1.6, c.ok)) + T.row(tx + 30, base - 54, 32, 'David: 5', 21, { b: 2, c: OK, w: tw - 68, al: 'center' }));
    return s;
  };
  sc = k.scr({ id: 'f4', open: 1, pair: 'cu8-campus', clean: 1, tag: 'David, student', app: 'Postly', field: false, sad: [3, '@late'], three: [5, '@one'], off: [6, '@video'], ray: [1, '@app'],
    cue: { want: ['Five friends in seconds', [2, '@friends']], got: ['Five minutes late', [3, '@late']] }, body: body, panel: panel });
  var on = function (id, b, w, lead) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 260, lead || 0]]); }, tw = function (id, b, w, b2, w2) { sc.play(id, { o: 0 }, [[b, w, { o: 1 }, 260], [b2, w2, { o: 0 }, 160]]); };
  tw('hm', 1, '@app', 2, '@noon'); tw('pd', 2, '@sends', 3, '@arrives'); tw('fr', 3, '@arrives', 5, '@singer'); tw('pf', 3, '@arrives', 5, '@singer'); tw('wk', 3, '@friends', 5, '@singer'); tw('ok', 4, '@part', 5, '@singer'); tw('ok2', 4, '@error', 5, '@singer'); on('ps', 5, '@singer'); on('pd2', 5, '@singer');
  tw('h1', 5, '@singer', 6, '@video'); on('h2', 6, '@largest'); on('gl', 5, '@photo'); sc.play('dr', { o: 0 }, [[5, '@singer', { o: 1 }, 260], [6, '@video', { o: 0 }, 140]]);
  [0, 1, 2, 3, 4, 5].forEach(function (j) { sc.play('m' + j, { y: -16, o: 0 }, [[5, '@three', { y: 0, o: 1 }, 200, j * -190], [6, '@video', { o: 0 }, 140]]); });
  tw('ml', 5, '@fans', 6, '@video'); on('bd', 6, '@describe'); sc.play('sh', { y: 30, o: 0 }, [[6, '@largest', { y: 0, o: 1 }, 420]]); on('dg', 6, '@decides');
  S[1] = function () {
    // the light comes from the phone of David: it ends when the picture shows the phone of a friend
    var go = sc.all(6); [3, 4, 5].forEach(function (j) { var old = go[j]; go[j] = function (mv) { old(mv); k.el('f4r1').getAnimations().forEach(function (a) { a.cancel(); }); var me = mv && j === 3; k.ink.fade('f4r1', me ? 1 : 0, me ? Math.max(0, tl.L(3, '@arrives') - 60) : 0, 260, me ? 1 : 0, 0); }; });
    return { bare: 1, go: go, s: t.light() + sc.html.replace(/9:41/g, '') + t.name(84, 92, ['One post, three', 'million copies'], ['How to describe the load of an app,', 'and why its largest account decides'], { on: 6, wait: '@video+300' }, '@describe', 72) + t.promise(92, 452, [['Count the work of an app', '@load'], ['Look at the largest account', '@largest']], 6) };
  };
})();
