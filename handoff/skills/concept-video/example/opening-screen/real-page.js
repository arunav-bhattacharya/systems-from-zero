// A mail, then a real GitHub page, large; a terminal comes over its lower part: no panel (film "Portfolio polish"). k.hub is at the top.
/* Step 1, the opening: a visitor from a company at her desk, and beside her the real thing, large (no panel "Behind the scene"): the mail with the link, then the page on GitHub with its README and its list of versions. The page says 95 percent, the terminal says 80, and the first version
   still holds a secret key. She closes the page and does not answer. At the title one version gets a name, its test result and a tick, and the key is cancelled. k.hub = the parts of a page on GitHub, for each lesson. k.d3 is for other steps. */
(function () {
  var k = KIT, S = k.S, t = k.studio;
  // a solid piece: its front, its thickness d, and what is on the front (around its middle). c = front light, middle, dark, side, ink
  var blk = function (id, W, H, d, c, inner, r, at) {
    var i, s = '<div class="a d3"' + (id ? ' id="' + id + '"' : '') + ' style="left:' + -W / 2 + 'px;top:' + -H / 2 + 'px;width:' + W + 'px;height:' + H + 'px;' + (at ? 'transform:' + at + ';' : '') + '">', R = 'border-radius:' + (r || 20) + 'px;';
    for (i = d; i > 0; i -= d > 40 ? 4 : 2) s += '<div class="lay" style="' + R + 'background:' + c[3] + ';transform:translateZ(' + -i + 'px)"></div>';
    return s + '<div class="lay" style="' + R + 'background:' + t.face(c) + ';box-shadow:inset 0 0 0 1.5px ' + (c === PALE || c === WHITE ? 'rgba(140,164,206,.6)' : 'rgba(255,255,255,.4)') + '"></div><div class="a d3" style="left:50%;top:50%">' + (inner || '') + '</div></div>';
  };
  var txt = function (x, y, z, s, c, wt, more) { return '<div class="a" style="left:' + (x - 250) + 'px;top:' + (y - z * .62) + 'px;width:500px;text-align:center;white-space:nowrap;line-height:1.24;font-size:' + z + 'px;font-weight:' + (wt || 700) + ';color:' + (c || '#1B2438') + ';' + (more || '') + '"><span class="t">' + s + '</span></div>'; };
  var disc = function (x, y, r, bg, inner) { return '<div class="a" style="left:' + (x - r) + 'px;top:' + (y - r) + 'px;width:' + 2 * r + 'px;height:' + 2 * r + 'px;border-radius:50%;background:' + bg + '"></div>' + (inner || ''); };
  var grp = function (id, s) { return '<div class="a d3" id="' + id + '" style="left:0;top:0;width:0;height:0">' + s + '</div>'; };
  var PALE = ['#EDF3FD', '#DEE9FA', '#CBDAF2', '#A5BCE2', '#1B2438'], WHITE = ['#FFFFFF', '#FBFCFF', '#F1F5FB', '#BCCAE1', '#1B2438'], HOT = t.KIND.hot, ME = t.KIND.me, NAVY = '#1B2438', SOFT = '#66728C';
  // tracks {id: {sentence: function () { return keys; }}}: a thing with no keys in a sentence stands where it stopped before. more[b](moving) comes after them
  var play = function (T, n, more) { var go = {}; for (var b = 0; b <= n; b++) (function (b) { go[b] = function (mv) {
    Object.keys(T).forEach(function (id) { if (T[id][b]) return t.move(id, mv, T[id][b]()); for (var c = b - 1; c >= 0 && !T[id][c]; c--); var q = c >= 0 ? T[id][c]() : [[0, { o: 0 }]]; t.move(id, false, [[0, q[q.length - 1][1]]]); });
    if (more && more[b]) more[b](mv); }; })(b); return go; };
  var P = function (p, o) { return Object.assign({}, p, o || {}); };
  // a block turns to another colour at `a` ms and only then goes its way (rest: keys from a + 250 on). Both keep their solid side, also while they wait
  var swap = function (id, id2, p, a, rest) { var q = Object.assign({}, p, { s: (p.s || 1) * 1.006 }), z = Object.assign({}, q, { o: 0 }); t.move(id, true, [[0, p], [a + 270, p], [a + 271, Object.assign({}, p, { s: .001 })]]); t.move(id2, true, [[0, z], [a, z], [a + 250, q, t.IO]].concat(rest)); };
  // a piece goes (gone) and another piece comes at the same place (come), at the moment a
  var gone = function (p, a) { return [[0, p], [a, p], [a + 1, P(p, { s: .001 })], [a + 20, { o: 0 }]]; }, come = function (p, a) { return [[0, P(p, { o: 0 })], [a - 1, P(p, { o: 0 })], [a, P(p, { s: .9 }), t.OUT], [a + 260, p]]; };
  k.d3 = { swap: swap, blk: blk, txt: txt, disc: disc, grp: grp, play: play, P: P, PALE: PALE, WHITE: WHITE, gone: gone, come: come };
  // ---- a page on GitHub, for each lesson, in its calm greys. k.hub.page(T, x, y, w, h, 'zoe / bill-helper', { pill: 'Public' }) = the frame with a bar, 50 high. k.hub.files(T, id, x, y, w, [['helper', 'note'], ['README.md', '', 1]]) = the list of files, each row 42 high with the id id + 0, 1, 2 (third value 1 = a file, not a
  // folder). k.hub.box(T, x, y, w, h, 'README') = a box with a head, 42 high; the last value: its icon, 'tag' (releases, versions), 'file', or nothing (a README)
  k.hub = {
    ink: '#1F2328', soft: '#59636E', edge: '#C6D1E4', bar: '#F1F4F9',
    page: function (T, x, y, w, h, repo, o) {
      var a = repo.split(' / '); o = o || {};
      return T.svg(T.box(x, y, w, h, 14, '#FFFFFF', 1.5) + '<path d="M' + (x + 1) + ' ' + (y + 50) + 'V' + (y + 14) + 'a13 13 0 0 1 13-13H' + (x + w - 14) + 'a13 13 0 0 1 13 13V' + (y + 50) + 'Z" fill="' + this.bar + '"/><path d="M' + (x + 1) + ' ' + (y + 50) + 'H' + (x + w - 1) + '" stroke="' + this.edge + '" stroke-width="1.4"/>' + k.logo('github', x + 34, y + 25, 28))
        + T.row(x + 60, y, 50, '<span style="color:' + this.soft + '">' + a[0] + ' /</span> <span style="font-weight:var(--h2)">' + a[1] + '</span>', o.z || 23, { c: this.ink }) + (o.pill ? T.svg(T.box(x + w - 110, y + 9, 92, 32, 16, '#FFFFFF', 1.4, this.edge)) + T.row(x + w - 110, y + 9, 32, o.pill, 20.5, { w: 92, al: 'center', c: this.soft }) : '');
    },
    files: function (T, id, x, y, w, F) {
      var me = this; return T.svg(T.box(x, y, w, F.length * 42, 10, '#FFFFFF', 1.4, this.edge)) + F.map(function (q, i) { var v = y + i * 42; return T.g(id + i, T.svg((i ? '<path d="M' + x + ' ' + v + 'h' + w + '" stroke="' + me.edge + '" stroke-width="1.3"/>' : '') + (q[2] ? '<path d="M' + (x + 20) + ' ' + (v + 11) + 'h10l6 6v14h-16z" fill="#fff" stroke="' + me.soft + '" stroke-width="1.8" stroke-linejoin="round"/>' : '<path d="M' + (x + 17) + ' ' + (v + 13) + 'h8l3 3h11v15h-22z" fill="#7FA3DC" stroke="#7FA3DC" stroke-width="1.6" stroke-linejoin="round"/>')) + T.row(x + 52, v, 42, q[0], 22, { c: me.ink }) + (q[1] ? T.row(x + w - 258, v, 42, q[1], 21, { w: 240, al: 'right', c: me.soft }) : '')); }).join('');
    },
    box: function (T, x, y, w, h, name, kind) {
      var ic = kind === 'tag' ? 'M' + (x + 18) + ' ' + (y + 13) + 'h10l10 10-9 9-11-11zM' + (x + 23) + ' ' + (y + 18) + 'v.1' : kind === 'file' ? 'M' + (x + 20) + ' ' + (y + 11) + 'h10l6 6v14h-16z' : 'M' + (x + 18) + ' ' + (y + 13) + 'h7q3 0 3 3v14q0-3-3-3h-7zM' + (x + 38) + ' ' + (y + 13) + 'h-7q-3 0-3 3v14q0-3 3-3h7z';
      return T.svg(T.box(x, y, w, h, 10, '#FFFFFF', 1.4, this.edge) + '<path d="M' + x + ' ' + (y + 42) + 'h' + w + '" stroke="' + this.edge + '" stroke-width="1.3"/><path d="' + ic + '" fill="none" stroke-linecap="round" stroke="' + this.soft + '" stroke-width="1.8" stroke-linejoin="round"/>') + T.row(x + 50, y, 42, name, 21.5, { b: 1, c: this.ink });
    }
  };
  // ---- the opening. X, W = the page; LX, LW = its left column (files, README, and below it what the visitor opens), VX, VW = the list of versions
  var sc, X = 52, W = 712, LX = 72, LW = 404, VX = 492, VW = 252, LY = 424, LH = 232, V = ['Today', 'Last week', 'Last month', 'In spring', 'The first'];
  var ring = function (T, x, y, w, h, r) { return T.svg('<path d="' + T.box(x, y, w, h, r, '').match(/d="([^"]+)"/)[1] + '" fill="none" stroke="' + T.BLUE + '" stroke-width="4"/>'); };
  var free = function (b, T) {
    var h = k.hub, s = '', x = X + 24, w = W - 48, vy = function (i) { return 164 + i * 98; };
    // the mail with the link
    var mail = function (i, a, c, fill, bold) { return T.svg(T.box(x, 104 + i * 72, w, 62, 12, fill, 1.3)) + T.row(x + 20, 104 + i * 72, 62, a, 25, { b: bold ? 2 : 0 }) + (c ? T.row(x + w - 180, 104 + i * 72, 62, c, 21.5, { c: T.MUT, w: 160, al: 'right' }) : ''); };
    s += T.g('ml', T.win('mw', X, b.y, W, b.h, 'Mail', {}, T.svg(T.dash(x, 104, w, 62, 12)) + mail(1, 'Team meeting', '9:00', '#F3F6FB') + mail(2, 'Lunch on Friday', 'Yesterday', '#F3F6FB')
      + T.g('m0', mail(0, 'My AI helper', '', '#C6D9F6', 1)) + T.g('mn', T.row(x + w - 180, 104, 62, 'New', 21.5, { c: T.BLUE, b: 2, w: 160, al: 'right' })) + T.g('mc', T.svg(T.cross(x + w - 160, 135, 13)) + T.row(x + w - 140, 104, 62, 'Page closed', 21.5, { c: T.CLAY, b: 2, w: 124, al: 'right' }))
      + T.svg(T.box(x, 332, w, 320, 14, '#FFFFFF', 1.4)) + T.g('e0', T.t(x + 24, 350, 'Team meeting', 36, { b: 2 }) + T.t(x + 24, 406, 'We meet at 10:00 in the large room.', 24.5))
      + T.g('e1', T.t(x + 24, 350, 'My AI helper', 36, { b: 2 }) + T.t(x + 24, 406, 'You find my project and its tests on GitHub.', 24.5)) + T.g('e2', T.svg(T.box(x + 24, 458, w - 48, 88, 14, '#F1F4F9', 1.4) + k.logo('github', x + 66, 502, 42)) + T.row(x + 104, 458, 88, '<span style="color:' + h.soft + '">you /</span> <span style="font-weight:var(--h2)">ai-helper</span>', 27, { c: h.ink }))
      + T.bar('b0', x + w - 24 - 20 - 136, 476, 136, 52, 'Open', { r: 26, fill: '#FFFFFF', z: 24, b: 1, mid: 1, sw: 1.4 }) + T.bar('b1', x + w - 24 - 20 - 136, 476, 136, 52, 'Open', { r: 26, fill: T.BLUE, c: '#fff', z: 24, b: 2, mid: 1, sw: 0 })
      + T.g('nr', T.svg(T.box(x + 24, 566, w - 48, 66, 12, '#F6D5CB', 1.4) + T.cross(x + 58, 599, 14)) + T.row(x + 86, 566, 66, 'No answer, and no reason', 26, { b: 2, c: T.CLAY }))), X + W / 2, 360);
    // the page on GitHub
    s += T.g('pg', h.page(T, X, b.y, W, b.h, 'you / ai-helper', { pill: 'Public' }) + h.files(T, 'fi', LX, 112, LW, [['helper', ''], ['tests', ''], ['README.md', '', 1]]) + h.box(T, LX, 254, LW, 402, 'README')
      + T.row(LX + 20, 302, 52, 'My AI helper', 35, { b: 2, c: h.ink }) + T.g('h0', T.svg(T.box(LX + 10, 356, LW - 20, 62, 10, '#C6D9F6', 0))) + T.g('h1', T.svg(T.box(LX + 10, 356, LW - 20, 62, 10, '#F6D5CB', 0))) + T.row(LX + 20, 356, 62, '95%', 48, { b: 2, c: h.ink }) + T.row(LX + 140, 360, 62, 'of the tests pass', 25, { c: h.ink })
      + T.g('rd', T.row(LX + 20, 436, 40, 'Run the tests', 25, { b: 1, c: h.ink }) + T.svg(T.box(LX + 20, 484, LW - 40, 52, 8, '#EEF2F8', 0)) + T.row(LX + 34, 484, 52, T.mono('python -m evals.run_helper'), 20.5, { c: h.ink }) + T.row(LX + 20, 556, 40, 'What it does', 25, { b: 1, c: h.ink }) + T.row(LX + 20, 598, 36, 'It answers questions about bills', 22.5, { c: h.ink }))
      + h.box(T, VX, 112, VW, 544, 'Versions', 'tag') + V.map(function (q, i) { return T.svg(T.box(VX + 8, vy(i), VW - 16, 86, 10, i ? '#F3F6FB' : '#DCE5F2', 1.3)) + T.g('t' + i, T.row(VX + 24, vy(i), 86, q, 23, { b: i ? 0 : 1 })); }).join('')
      + T.bar('n1', VX + VW - 96, vy(2) + 19, 74, 48, '95%', { fill: '#FFFFFF', mid: 1, z: 23, b: 2 }) + T.bar('n2', VX + VW - 96, vy(0) + 19, 74, 48, '80%', { fill: '#F6D5CB', mid: 1, z: 23, b: 2, c: T.CLAY })
      + T.g('ke', T.svg(T.box(VX + 8, vy(4), VW - 16, 86, 10, '#F6D5CB', 1.5)) + T.t(VX + 24, vy(4) + 12, 'The first', 23) + T.t(VX + 24, vy(4) + 45, 'Secret key', 24, { b: 2, c: T.CLAY })) + T.g('kr', ring(T, VX + 6, vy(4) - 2, VW - 12, 90, 12))
      // the terminal, and later the file in the first version
      + T.win('tm', LX, LY, LW, LH, 'Terminal', { dark: 1 }, T.cmd('x0', LX + 16, LY + 50, '$ python -m evals.run_helper') + T.cmd('x1', LX + 16, LY + 86, 'runs all tests ...', { c: T.dark.dim }) + T.card2('x2', LX + 16, LY + 134, LW - 32, 'The tests of today', '80% pass', 'bad'))
      + T.g('ev', h.box(T, LX, LY, LW, LH, '.env in the first version', 'file') + ring(T, LX, LY, LW, LH, 10) + T.row(LX + 20, LY + 54, 36, T.mono('<span style="color:#59636E">1</span>&nbsp; APP=ai-helper'), 21, { c: h.ink }) + T.g('el', T.svg(T.box(LX + 10, LY + 94, LW - 20, 44, 8, '#F6D5CB', 0))) + T.row(LX + 20, LY + 98, 36, T.mono('<span style="color:#59636E">2</span>&nbsp; API_KEY=************'), 21, { c: h.ink })
        + T.g('es', T.svg(T.cross(LX + 34, LY + 183, 14)) + T.row(LX + 60, LY + 162, 42, 'Everybody can read your key', 23, { b: 2, c: T.CLAY }))), X + W / 2, 360);
    return s;
  };
  // beside the title: the same list, and one version has a name, its test result and a tick
  var fin = function (B, T) {
    var x = B.x + 24, w = B.w - 48, y = B.y, h = k.hub, v = function (i) { return y + 290 + (i - 1) * 84; }, tag = function (id, i, s, fill, c, tw) { return T.bar(id, x + w - tw - 14, v(i) + 13, tw, 48, s, { fill: fill, mid: 1, z: 23.5, b: 2, c: c }); };
    return T.svg('<path d="M' + (B.x + 1.5) + ' ' + (y + 62) + 'V' + (y + 26) + 'a25 25 0 0 1 25-24.500H' + (B.x + B.w - 26.5) + 'a25 25 0 0 1 25 24.500V' + (y + 62) + 'Z" fill="' + h.bar + '"/><path d="M' + (B.x + 1) + ' ' + (y + 62) + 'H' + (B.x + B.w - 1) + '" stroke="' + h.edge + '" stroke-width="1.4"/>' + k.logo('github', x + 16, y + 32, 30)) + T.row(x + 44, y + 1, 62, '<span style="color:' + h.soft + '">you /</span> <span style="font-weight:var(--h2)">ai-helper</span>', 25, { c: h.ink })
      + T.row(x, y + 74, 52, 'Versions', 34, { b: 2, c: h.ink })
      + T.svg(T.box(x, y + 134, w, 142, 14, '#DCE5F2', 1.4)) + T.g('u0', T.row(x + 22, y + 134, 142, 'Today', 30, { b: 1 })) + T.g('u1', T.svg(T.box(x, y + 134, w, 142, 14, '#CFE8DF', 1.8)) + T.t(x + 22, y + 152, 'Version 1.0', 36, { b: 2 })) + T.g('u2', T.svg(T.tick(x + w - 40, y + 174, 19)) + T.t(x + 22, y + 214, 'Checked: 80% pass', 27, { b: 1, c: '#23614A' }))
      + V.map(function (q, i) { return i ? T.svg(T.box(x, v(i), w, 74, 12, '#F3F6FB', 1.3)) + T.row(x + 22, v(i), 74, q, 25) : ''; }).join('') + tag('o1', 2, '95%', '#FFFFFF', '', 86) + tag('o2', 4, 'Secret key', '#F6D5CB', T.CLAY, 146) + tag('o3', 4, 'Cancelled', '#CFE8DF', '#23614A', 146);
  };
  sc = k.scr({ id: 'k1', pair: 'cu3-desk', clean: 1, tag: 'Visitor', sad: [3, '@only'], three: [0], off: [6, '@release'], cue: { want: ['An answer', [2, '@pass']], got: ['No answer', [5, '@never']] }, ray: [0], x: X, wide: W, panelWidth: 452, shift: { x: 74 }, big: { x: 74 }, fade: 500, free: free, fin: fin });
  var OPEN = [2, '@opens'], CLOSE = [5, '@close'], at = function (q, o, ms, lead) { return [q[0], q[1], o, ms, lead]; };
  // the mail comes, and she opens the link; at the end she closes the page and does not answer
  sc.play('m0', { x: 0, y: -26, o: 0 }, [[1, '@send', { y: 0, o: 1 }, 420]]); sc.play('mn', { o: 0 }, [[1, '@send', { o: 1 }, 300, -200], at(OPEN, { o: 0 }, 160, 0)]); sc.play('e0', {}, [[1, '@link', { o: 0 }, 160, 100]]); sc.play('e1', { o: 0 }, [[1, '@link', { o: 1 }, 300, -100]]); sc.play('e2', { in: 1 }, [[1, '@company', {}, 320, 100]]);
  sc.play('b0', { o: 0 }, [[1, '@company', { o: 1 }, 320, 100], [2, '@person', { o: 0 }, 160, -160]]); sc.play('b1', { o: 0 }, [[2, '@person', { o: 1 }, 240]]); sc.play('ml', {}, [at(OPEN, { o: 0 }, 240, -120), at(CLOSE, { o: 1 }, 300, -200)]);
  sc.play('pg', { s: .96, o: 0 }, [at(OPEN, { s: 1, o: 1 }, 420, -260), at(CLOSE, { s: .96, o: 0 }, 260, 0)]); sc.play('mc', { o: 0 }, [at(CLOSE, { o: 1 }, 300, -200)]); sc.play('nr', { in: 1 }, [[5, '@never', {}, 340]]);
  // the page: 95 percent. The terminal: 80 percent
  sc.fade('h0', 0, [[2, '@ninety', 1, 260], [3, '@only', 0, 260]]); sc.fade('h1', 0, [[3, '@only', 1, 260]]);
  sc.play('rd', {}, [[3, '@run', { o: 0 }, 160, 60], [5, '@they', { o: 1 }, 10]]); sc.play('tm', { y: 40, o: 0 }, [[3, '@run', { y: 0, o: 1 }, 380, 60], [4, '@old', { y: 40, o: 0 }, 260, 200]]); sc.play('x1', { o: 0 }, [[3, '@tests', { o: 1 }, 200]]); sc.play('x2', { in: 1 }, [[3, '@eighty', {}, 320]]);
  sc.play('n1', { s: .8, o: 0 }, [[3, '@pass', { s: 1, o: 1 }, 300, -260]]); sc.play('n2', { s: .8, o: 0 }, [[3, '@percent', { s: 1, o: 1 }, 300]]);
  // the first version, and the key in it
  sc.fade('kr', 0, [[4, '@look', 1, 260]]); sc.play('ev', { o: 0 }, [[4, '@version', { o: 1 }, 300, -60]]); sc.fade('el', 0, [[4, '@secret', 1, 260]]); sc.play('es', { in: 1 }, [[4, '@key', {}, 320]]); sc.play('t4', {}, [[4, '@secret', { o: 0 }, 140]]); sc.play('ke', { o: 0 }, [[4, '@secret', { o: 1 }, 280, -60]]);
  // the board beside the title
  sc.play('u0', {}, [[6, '@one', { o: 0 }, 140]]); sc.play('u1', { o: 0 }, [[6, '@one', { o: 1 }, 280, -60]]); sc.play('u2', { in: 1 }, [[6, '@checked', {}, 340]]); sc.play('o2', {}, [[6, '@test', { o: 0 }, 140]]); sc.play('o3', { o: 0 }, [[6, '@test', { o: 1 }, 280, -100]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Release'], ['One fixed version, checked,', 'with its test results'], { on: 6, wait: '@release+800' }, '@fixed', 104) + t.promise(92, 400, [['What to check', '@check'], ['How to fix the version', '@version'], ['How to show your results', '@show']], 7) };
  };
})();
