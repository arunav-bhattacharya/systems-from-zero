// An interview as a video call: tiles with faces, a clock, spoken words in quotes, and the note of the interviewer in the panel.
/* Step 1, the opening in three parts: Zoe in a library, the video call of a job interview on her laptop, and behind the scene a shooting target with her minute. History, tools and an old project take the three outer rings, and the middle, the risk, gets no time and turns to clay.
   Under it stands the note of the interviewer, which Zoe cannot see. At the title four short moves take all rings, the last one hits the risk, and the note gets good. */
(function () {
  var k = KIT, S = k.S, t = k.studio, sc, B3 = [['History', '20 s', '@history'], ['Three tools', '20 s', '@tools'], ['Old project', '20 s', '@project']], M4 = ['What it is', 'Why it matters', 'One number', 'The risk'], CL = ['1:00', '0:40', '0:20', '0:00'];
  var body = function (b, T) {
    var y = b.y + 118;
    return CL.map(function (q, i) { return T.time('c' + i, b, q, { bad: i === 3 }); }).join('') + T.video(b, ['cu2', 'Zoe'], ['Interviewer', 'Zoe'], { talk: 1 })
      + T.says('q0', b.x, y, b.w, 'Interviewer', ['Hello, Zoe.', 'My first question:']) + T.says('q1', b.x, y, b.w, 'Interviewer', ['What is a semantic', 'cache?']) + T.says('a1', b.x, y + 106, b.w, 'Zoe', ['It has a long history ...'], { me: 1 }) + T.says('a2', b.x, y + 185, b.w, 'Zoe', ['There are three tools ...'], { me: 1 }) + T.says('a3', b.x, y + 264, b.w, 'Zoe', ['In an old project, we ...'], { me: 1 })
      + T.g('ov', T.svg(T.box(b.x, y + 343, b.w, 60, 12, '#F6D5CB', 1.2)) + T.row(b.x, y + 343, 60, 'The minute is over', 23, { c: T.CLAY, b: 1, w: b.w, al: 'center' }));
  };
  // the panel is a shooting target on its stand: three rings and the middle, and the middle is the risk. R = the rings from the outside, PY = the plate of each ring, from the middle of the target
  var R = [166, 128, 90, 48], PY = [-147, -109, -71, 0];
  var panel = function (B, T) {
    var d = T.d, x = B.x, w = B.w, cx = x + w / 2, cy = B.y + 268, sy = B.y + 456, ny = B.y + 526, one = function (id, s, c) { return T.top(id, '', s, c); };
    var circ = function (r, way) { return 'M' + (cx - r) + ' ' + cy + 'a' + r + ' ' + r + ' 0 1 ' + way + ' ' + 2 * r + ' 0a' + r + ' ' + r + ' 0 1 ' + way + ' ' + -2 * r + ' 0Z'; };      // two of them with different ways = a ring with a hole
    var hit = function (id, i, s, sec, c, sc1) { var pw = 232, px = cx - pw / 2, v = cy + PY[i] - 15; return T.g(id, T.svg(d.shape(circ(R[i], 1) + circ(R[i + 1], 0), c, 1.4)) + T.svg(d.box(px, v, pw, 30, 4, '#fff', 1.2)) + T.row(px + 14, v, 30, s, 21, { b: 1 }) + T.row(px + pw - 74, v, 30, sec, 21, { c: sc1, b: 1, w: 60, al: 'right' }), cx, cy); };
    var mid = function (c) { return T.svg(d.disc(cx, cy, R[3], c, 1.6)); }, word = function (s, c, z) { return T.t(cx - 48, cy - z * 1.12, s, z, { b: 2, c: c, w: 96, al: 'center', lh: 1.12 }); }, strip = function (id, s, f, c) { return T.bar(id, x + 50, sy, w - 100, 50, s, { fill: f, z: 24, b: 1, mid: 1, r: 4, c: c }); };
    return one('h1', 'Your one minute') + one('h2', 'The minute is full', T.CLAY) + one('h3', 'Four short moves')
      + T.svg([cx - 96, cx + 84].map(function (u) { return d.box(u, cy + 120, 12, ny - cy - 126, 0, d.c.mid, 1.4) + d.box(u - 16, ny - 8, 44, 8, 2, d.c.mid, 1.4); }).join('')
        + R.map(function (r, i) { return d.disc(cx, cy, r, i % 2 ? '#fff' : d.c.blue, 1.4); }).join(''))
      + B3.map(function (q, i) { return hit('b' + i, i, q[0], q[1], '#C6D9F6', T.BLUE); }).join('') + M4.slice(0, 3).map(function (q, i) { return hit('m' + i, i, q, '15 s', d.c.green, '#2F6E50'); }).join('')
      + T.g('cl', mid('#fff') + T.row(cx - 48, cy - 36, 68, '60', 58, { b: 2, c: T.BLUE, w: 96, al: 'center' }) + strip('cs', 'seconds to answer', '#fff', T.MUT))
      + T.g('ed', T.svg('<circle cx="' + cx + '" cy="' + cy + '" r="' + R[3] + '" fill="none" stroke="' + T.BLUE + '" stroke-width="5"/>'), cx, cy)
      + T.g('ri', T.g('r0', mid('#fff')) + T.g('r1', mid(d.c.clay)) + word('The<br>risk', 0, 25), cx, cy) + T.g('m3', mid(d.c.green) + T.t(cx - 48, cy - 39, 'The<br>risk', 23, { b: 2, w: 96, al: 'center', lh: 1.12 }) + T.t(cx - 48, cy + 12, '15 s', 20.5, { b: 1, c: '#2F6E50', w: 96, al: 'center' }), cx, cy)
      + strip('rn', 'No time left', d.c.clay, T.CLAY) + strip('rv', 'Never said', d.c.clay, T.CLAY) + strip('st', 'Then stop', d.c.green)
      + T.bar('n0', x, ny, w, 106, '', { fill: '#fff', r: 3 }) + T.bar('n1', x, ny, w, 106, '', { fill: d.c.green, r: 3 }) + T.t(x + 20, ny + 12, 'Note of the interviewer', 20.5, { c: T.MUT }) + T.g('nt', T.t(x + 20, ny + 41, 'Knows the word,', 23, { b: 1 }) + T.g('nb', T.t(x + 20, ny + 69, 'but not the risk', 23, { b: 1, c: T.CLAY })) + T.g('ng', T.t(x + 20, ny + 69, 'and also the risk', 23, { b: 1, c: '#1F5B3E' })));
  };
  sc = k.scr({ id: 'm1', open: 1, pair: 'zoe-library', clean: 1, title: 'Video call', tag: 'Zoe, developer', sad: [3, '@fit'], three: [0], off: [6, '@concept'], cue: { want: ['What can go wrong', [3, '@wrong']], got: ['Only history and tools', [3, '@over']] }, x: 420, wide: 322, panelWidth: 340, shift: { x: 96 }, big: { x: 0 }, fade: 600, ray: [0, ''], body: body, panel: panel });
  // the call: the clock, who speaks, and the spoken words
  [['c0', null, [2, '@history']], ['c1', [2, '@history'], [2, '@tools']], ['c2', [2, '@tools'], [3, '@over']], ['c3', [3, '@over'], null]].forEach(function (q) { sc.play(q[0], q[1] ? { o: 0 } : {}, (q[1] ? [[q[1][0], q[1][1], { o: 1 }, 10, -900]] : []).concat(q[2] ? [[q[2][0], q[2][1], { o: 0 }, 10, -900]] : [])); });
  sc.play('q0', {}, [[1, '@what', { o: 0 }, 160, 160]]); sc.play('talk0', {}, [[2, '@history', { o: 0 }, 200]]); sc.play('talk1', { o: 0 }, [[2, '@history', { o: 1 }, 200], [3, '@over', { o: 0 }, 200]]);
  [['q1', 1, '@what'], ['a1', 2, '@history'], ['a2', 2, '@tools'], ['a3', 2, '@project'], ['ov', 3, '@over']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  // behind the scene: the minute gets full
  B3.forEach(function (q, i) { sc.play('b' + i, { s: 1.08, o: 0 }, [[2, q[2], { s: 1, o: 1 }, 440], [6, '@practice', { o: 0 }, 200, -i * 60]]); });
  sc.play('cl', {}, [[2, '@history', { o: 0 }, 200, 200]]);
  sc.play('ed', { o: 0 }, [[3, '@over', { o: 1, s: 1.12 }, 200], [3, '@over', { s: 1 }, 260, -200], [6, '@practice', { o: 0 }, 200]]);
  sc.play('ri', { s: .8, o: 0 }, [[3, '@important', { s: 1, o: 1 }, 420], [5, '@risk', { s: 1.1 }, 180], [5, '@risk', { s: 1 }, 240, -180], [6, '@answer', { o: 0 }, 160, -400]]);
  sc.fade('r1', 0, [[3, '@fit', 1, 260], [6, '@one', 0, 260]]); sc.play('rn', { o: 0 }, [[3, '@fit', { o: 1 }, 240], [5, '@never', { o: 0 }, 140]]); sc.play('rv', { o: 0 }, [[5, '@never', { o: 1 }, 240, -160], [6, '@practice', { o: 0 }, 160]]);
  sc.play('nt', { o: 0 }, [[4, '@knows', { o: 1 }, 240]]); sc.fade('n1', 0, [[7, '@four', 1, 300]]); sc.play('nb', { o: 0 }, [[4, '@but', { o: 1 }, 240], [7, '@four', { o: 0 }, 160]]); sc.play('ng', { o: 0 }, [[7, '@four', { o: 1 }, 240, -170]]);
  M4.forEach(function (q, i) { sc.play('m' + i, i === 3 ? { o: 0 } : { s: 1.08, o: 0 }, [i === 3 ? [6, '@answer', { o: 1 }, 160, -360] : [6, '@one', { s: 1, o: 1 }, 380, -i * 420]]); });
  sc.play('st', { o: 0 }, [[7, '@you', { o: 1 }, 300]]);
  sc.play('h1', {}, [[3, '@over', { o: 0 }, 160], [6, '@concept', { o: 1 }, 240, -180], [6, '@practice', { o: 0 }, 160]]); sc.play('h2', { o: 0 }, [[3, '@over', { o: 1 }, 240, -180], [6, '@concept', { o: 0 }, 160]]); sc.play('h3', { o: 0 }, [[6, '@practice', { o: 1 }, 260, -180]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Concept', 'drill'], ['One card, one minute,', 'one clear answer'], { on: 6, wait: '@concept+800' }, '@one', 104) + t.promise(92, 462, [['Answer in four moves', '@four'], ['Practice it', '@practice'], ['Find old facts', '@old']], 7) };
  };
})();
