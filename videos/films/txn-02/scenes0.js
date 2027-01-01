/* Step 1, the opening in three parts: Oskar in his greenhouse, his phone with the app, and behind the scene one blackboard. Two pieces of chalk write at the same place, and the 8 stands over a pale 7, red.
   At the title, the board is clean again: first "- 3", then "- 2", and below them stands 5, green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc, OK = '#1F5F40';
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, s = '';
    s += T.sum('s0', x, y, w, 'Rose', '10 left') + T.sum('s1', x, y, w, 'Rose', 'saves ...') + T.sum('s2', x, y, w, 'Rose', '8 left', { bad: 1 });
    s += T.line('o1', x, y + 110, w, 'Oskar', '3 sold') + T.line('m1', x, y + 164, w, 'Mila', '2 sold') + T.line('o2', x, y + 110, w, 'Oskar', '3 saved', { ok: 1 }) + T.line('m2', x, y + 164, w, 'Mila', '2 saved', { ok: 1 });
    s += T.says('cu', x, y + 226, w, 'a customer', ['Six roses, please']);
    s += T.note('ye', x, y + 308, w, ['Yes, 8 are left'], 'bad');
    return s + T.g('ne', T.svg(T.box(x, y + 374, w, 46, 10, '#F4F7FC', 1.3, '#A9B9D6')) + T.row(x, y + 374, 46, 'no error', 22, { b: 2, w: w, al: 'center' }));
  };
  // a piece of chalk from the front, its tip at 0, 0
  var chalk = function (d, x, y, side, c) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + side + ' 1)"><path d="M0,0 L9,-9 H70 a4,4 0 0 1 4,4 V5 a4,4 0 0 1 -4,4 H9 Z" fill="' + c + '" stroke="#24345A" stroke-width="1.700" stroke-linejoin="round"/><path d="M54,-9 V9" stroke="#24345A" stroke-width="1.200"/></g>'; };
  var panel = function (B, T) {
    var d = T.d, C = d.c, x = B.x + 8, w = B.w - 20, y = B.y + 96, h = 420, s = '', m = x + w / 2, seven = function (c) { return d.line('M' + (m - 46) + ' ' + (y + 176) + 'H' + (m + 48) + 'L' + (m - 12) + ' ' + (y + 306), c, 21); }, big = function (id, v, yy, z, c) { return T.g(id, T.row(x + 40, yy, z * 1.1, v, z, { b: 2, c: c, w: w - 80, al: 'center' }), m, yy + z * .55); };
    s += T.top('h1', '', 'One board, two chalks') + T.top('h2', '', 'The 8 covers the 7', T.CLAY) + T.top('h3', '', 'One after the other', OK);
    // the board with its frame, its tray and its two feet
    s += T.svg(T.box(x + 62, y + h, 12, 92, 0, C.mid, 1.6) + T.box(x + w - 74, y + h, 12, 92, 0, C.mid, 1.6) + T.box(x + 40, y + h + 90, 56, 9, 3, C.mid, 1.6) + T.box(x + w - 96, y + h + 90, 56, 9, 3, C.mid, 1.6) + T.box(x, y, w, h, 10, '#E4D5BF', 2) + T.box(x + 14, y + 14, w - 28, h - 28, 4, '#2F4A42', 1.6) + T.box(x + 20, y + h - 8, w - 40, 18, 4, '#D3BFA3', 1.8));
    s += big('b0', '10', y + 30, 66, '#FFFFFF') + T.svg(d.line('M' + (m - 70) + ' ' + (y + 112) + 'H' + (m + 70), '#8FB0A6', 2.4));
    // the fault: the 7, and the 8 over it
    s += T.g('n7', T.svg(seven('#FFFFFF')), m, y + 240) + T.g('p7', T.svg(seven('#6F8F86')), m, y + 240) + T.g('n8', T.row(x + 46, y + 142, 209, '8', 190, { b: 2, c: '#F2A893', w: w - 80, al: 'center' }), m, y + 240);
    s += T.g('k1', T.svg(chalk(d, m - 62, y + 236, -1, '#DCE7FA')) + T.row(x + 30, y + 258, 30, 'Oskar', 23, { b: 1, c: '#DCE7FA' }) + T.row(x + 30, y + 288, 30, '10 - 3', 23, { b: 1, c: '#DCE7FA' })) + T.g('k2', T.svg(chalk(d, m + 66, y + 236, 1, '#F0DFC2')) + T.row(x + w - 130, y + 258, 30, 'Mila', 23, { b: 1, c: '#F0DFC2', w: 100, al: 'right' }) + T.row(x + w - 130, y + 288, 30, '10 - 2', 23, { b: 1, c: '#F0DFC2', w: 100, al: 'right' }));
    // the cure
    s += T.g('c3', T.svg(chalk(d, m - 62, y + 168, -1, '#DCE7FA')) + T.row(x + 40, y + 132, 66, '- 3', 62, { b: 2, c: '#DCE7FA', w: w - 80, al: 'center' })) + T.g('c2', T.svg(chalk(d, m + 62, y + 244, 1, '#F0DFC2')) + T.row(x + 40, y + 208, 66, '- 2', 62, { b: 2, c: '#F0DFC2', w: w - 80, al: 'center' }));
    return s + T.g('c5', T.svg(d.line('M' + (m - 70) + ' ' + (y + 288) + 'H' + (m + 70), '#8FB0A6', 2.4) + T.box(m - 62, y + 302, 124, 92, 12, '#CFE8DF', 2.4, '#2F7D55')) + T.row(m - 62, y + 302, 92, '5', 78, { b: 2, c: OK, w: 124, al: 'center' }), m, y + 348);
  };
  sc = k.scr({ id: 'l1', open: 1, pair: 'cu11-greenhouse', clean: 1, tag: 'Oskar, gardener', app: 'Greenleaf', field: false, sad: [3, '@eight'], three: [2, '@same'], off: [6, '@video'], ray: [1, '@ten'],
    cue: { want: ['5 plants', [3, '@five']], got: ['8 plants', [3, '@eight']] }, body: body, panel: panel });
  sc.play('s0', {}, [[2, '@types', { o: 0 }, 120]]); sc.play('s1', { o: 0 }, [[2, '@types', { o: 1 }, 200, -120], [3, '@eight', { o: 0 }, 100]]); sc.play('s2', { o: 0 }, [[3, '@eight', { o: 1 }, 200, -100]]);
  sc.play('o1', { o: 0 }, [[2, '@three', { o: 1 }, 200], [5, '@both', { o: 0 }, 120]]); sc.play('m1', { o: 0 }, [[2, '@two', { o: 1 }, 200], [5, '@both', { o: 0 }, 120]]);
  sc.play('o2', { o: 0 }, [[5, '@both', { o: 1 }, 200, -60]]); sc.play('m2', { o: 0 }, [[5, '@both', { o: 1 }, 200, -60]]);
  sc.play('cu', { o: 0 }, [[4, '@customer', { o: 1 }, 220]]); sc.play('ye', { o: 0 }, [[4, '@yes', { o: 1 }, 220]]); sc.play('ne', { o: 0 }, [[5, '@error', { o: 1 }, 220]]);
  // the board
  sc.play('k1', { o: 0 }, [[2, '@time', { o: 1 }, 220], [6, '@video', { o: 0 }, 160]]); sc.play('n7', { o: 0 }, [[2, '@time', { o: 1 }, 260], [3, '@app', { o: 0 }, 200]]); sc.play('p7', { o: 0 }, [[3, '@app', { o: 1 }, 200], [6, '@video', { o: 0 }, 160]]);
  sc.play('k2', { o: 0 }, [[2, '@mila', { o: 1 }, 220], [6, '@video', { o: 0 }, 160]]); sc.play('n8', { o: 0, s: 1.1 }, [[3, '@eight', { o: 1, s: 1 }, 260], [6, '@video', { o: 0 }, 160]]);
  sc.play('h1', {}, [[3, '@eight', { o: 0 }, 160, 60]]); sc.play('h2', { o: 0 }, [[3, '@eight', { o: 1 }, 220, -140], [6, '@video', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@video', { o: 1 }, 10, 60]]);
  sc.play('c3', { o: 0 }, [[6, '@stop', { o: 1 }, 240]]); sc.play('c2', { o: 0 }, [[6, '@change', { o: 1 }, 240]]); sc.play('c5', { o: 0, s: .8 }, [[6, '@four', { o: 1, s: 1 }, 260]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(6), s: t.light() + sc.html.replace(/9:41/g, '10:16') + t.name(84, 92, ['Lost changes'], ['And four ways to stop them.'], { on: 6, wait: '@video+800' }, '@video+1000', 88) + t.promise(92, 380, [['Lose a change on purpose', '@lost'], ['Stop it in four ways', '@four'], ['Many workers, one list of jobs', '@ways']], 6) };
  };
})();
