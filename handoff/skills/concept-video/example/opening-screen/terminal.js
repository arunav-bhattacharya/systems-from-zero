// A developer and Claude Code in a dark terminal, with a panel: the number that nobody gave (film "How an LLM writes text").
/* Step 1, the opening in three parts: Tom at his desk, the terminal with Claude Code on his laptop, and behind the scene one line of code above the leaf of a wall calendar with the days after the due date. The model writes the line piece by piece, and the last piece is a guess: 3.
   So the fee starts too early, and days 4 to 7 get a cross. At the title the 7 of the rule takes the place of the 3, and the whole first row is free. The first part has the solid pieces that steps 7 to 9 use (k.d3). */
(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when;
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
  // the same pieces for the other steps
  k.d3 = { swap: swap, blk: blk, txt: txt, disc: disc, grp: grp, play: play, P: P, PALE: PALE, WHITE: WHITE };
  // ---- the opening
  var MO = function (s) { return '<span style="font-family:\'JetBrains Mono\',monospace;letter-spacing:0">' + s + '</span>'; }, sc;
  var body = function (b, T) {
    var x = b.x, w = b.w, y = b.y, dot = function (v, c) { return T.svg('<circle cx="' + (x + 7) + '" cy="' + v + '" r="5.5" fill="' + (c || '#5DB974') + '"/>'); }, L1 = '#E9E9E7', DIM = '#A9B0BD';
    var card = function (id, v, a, s, bg, c) { return T.g(id, T.svg(T.box(x, y + v, w, 78, 11, bg, 0)) + T.t(x + 16, y + v + 9, a, 20.5, { c: '#D9E1F0' }) + T.t(x + 16, y + v + 38, s, 24, { b: 2, c: c })); };
    return T.svg('<g>' + k.real.clawd(x, y + 2, 2.9) + '</g>') + T.t(x + 68, y, 'Claude Code', 22, { b: 2, c: '#fff' }) + T.t(x + 68, y + 27, 'bill-app', 20.5, { c: DIM })
      + T.g('w1', T.svg(T.box(x, y + 70, w, 70, 9, '#2C3444', 0)) + T.t(x + 14, y + 79, 'Add a $25 late fee, after', 21.5, { c: '#fff' }) + T.t(x + 14, y + 107, 'a few free days', 21.5, { c: '#fff' }))
      + T.g('w2', dot(y + 172) + T.row(x + 24, y + 156, 32, 'Writes fees.py', 21.5, { c: L1 }))
      + T.g('w3', dot(y + 208) + T.row(x + 24, y + 192, 32, '3 tests passed', 21.5, { c: L1 }))
      + T.g('w4', T.svg(T.tick(x + 7, y + 244, 9)) + T.row(x + 24, y + 228, 32, 'The code is live', 21.5, { c: '#8FD6A6', b: 1 }))
      + card('w5', 284, 'Customer, 5 days late', 'Pays a fee: $25', '#4A2B2B', '#F4B3A3') + card('w6', 376, 'Rule of the company', '7 free days', '#24402F', '#A9E0BC');
  };
  // the leaf of a wall calendar: one week in each row, so the seven free days of the rule are its first row. Above it the line of code that makes the days
  var CW = 48, RH = 90, panel = function (B, T) {
    var d = T.d, w = 7 * CW + 4, x = B.x + 1, cx = x + 2, y = B.y + 96, W = [w - 46 - 66 - 14, 46, 66], X = [x, x + W[0] + 7, x + W[0] + W[1] + 14], ky = B.y + 186, gy = ky + 74, bot = gy + 4 * RH + 4, s = '';
    var strip = function (id, r, a, b, txt, fill, c, ta, tb) { ta = ta === undefined ? a : ta; tb = tb || b; return T.bar(id, cx + a * CW + 4, gy + r * RH + 41, (b - a) * CW - 8, 34, '', { r: 5, fill: fill, sw: 1.1 }) + T.g(id + 't', T.row(cx + ta * CW, gy + r * RH + 41, 34, txt, 21.5, { b: 1, c: c, w: (tb - ta) * CW, al: 'center' })); };
    s += T.top('h1', '', 'The days in the code') + T.top('h2', '', 'Fee on day 5', T.CLAY) + T.top('h3', '', '4 wrong days', T.CLAY) + T.top('h4', '', 'A likely guess') + T.top('h5', '', 'The right number');
    s += T.svg(T.dash(x, y, w, 54, 8)) + ['GRACE_DAYS', '=', '3'].map(function (q, i) { return T.g('p' + i, T.bar('a' + i, X[i], y, W[i], 54, '', { r: 8, fill: '#C6D9F6' }) + (i === 2 ? T.bar('c2', X[2], y, W[2], 54, '', { r: 8, fill: '#F6D5CB' }) + T.bar('g2', X[2], y, W[2], 54, '', { r: 8, fill: '#CFE8DF' }) : '') + T.g('t' + i, T.row(X[i] + (i ? 0 : 14), y, 54, MO(q), i ? 27 : 23, { b: 2, w: W[i] - (i ? 0 : 28), al: 'center' })) + (i === 2 ? T.g('t7', T.row(X[2], y, 54, MO('7'), 27, { b: 2, w: W[2], al: 'center' })) : ''), X[i] + W[i] / 2, y + 27); }).join('');
    // the block of leaves, the head, the spiral, the grid
    s += T.svg(d.box(x + 8, ky + 20, w - 16, bot - ky - 8, 3, '#fff', 1.1) + d.box(x + 4, ky + 20, w - 8, bot - ky - 14, 3, '#fff', 1.1) + d.box(x, ky, w, bot - ky, 4, '#fff', 1.7) + d.shape('M' + x + ' ' + gy + 'V' + (ky + 4) + 'q0-4 4-4H' + (x + w - 4) + 'q4 0 4 4V' + gy + 'Z', d.c.mid, 1.7)
      + d.many(17, function (q) { var v = x + 18 + q * (w - 36) / 16; return d.disc(v, ky + 13, 3.6, '#fff', 1.2) + d.line('M' + v + ' ' + (ky + 13) + 'V' + (ky - 7) + 'q0-5 4-5t4 5V' + (ky - 1), 0, 1.9); })
      + d.many(6, function (q) { return d.line('M' + (cx + (q + 1) * CW) + ' ' + gy + 'V' + bot, '#A9B9D6', 1.1); }) + d.many(3, function (q) { return d.line('M' + x + ' ' + (gy + (q + 1) * RH) + 'H' + (x + w), '#A9B9D6', 1.1); }))
      + T.row(x, ky + 26, 40, 'Days after the due date', 22, { b: 1, w: w, al: 'center' });
    for (var i = 0; i < 28; i++) { var r = Math.floor(i / 7), c = i % 7; s += T.row(cx + c * CW + 7, gy + r * RH + 7, 28, i + 1, 21, { b: r ? 0 : 1, c: r ? T.MUT : 0 }); }
    for (i = 3; i < 7; i++) s += T.g('x' + i, T.svg(T.cross(cx + i * CW + 34, gy + 21, 8.5)), cx + i * CW + 34, gy + 21);
    s += strip('fr', 0, 0, 3, 'Free', '#CFE8DF', '#1F5F40') + strip('do', 0, 3, 7, '$25', '#DCE6F6', 0, 5, 7) + strip('bad', 0, 3, 7, '$25', '#F6D5CB', T.CLAY, 5, 7) + [1, 2, 3].map(function (r) { return strip('fee' + r, r, 0, 7, '$25', '#DCE6F6'); }).join('') + strip('all', 0, 0, 7, 'Free', '#CFE8DF', '#1F5F40', 0, 3);
    var px = cx + 4.5 * CW - 30, py = gy + 43;
    return s + T.g('pay', T.svg(d.box(px, py, 60, 30, 5, T.BLUE, 0)) + '<div class="a" id="' + T.id('payc') + '" style="inset:0">' + T.svg(d.box(px, py, 60, 30, 5, '#B24A31', 0)) + '</div>' + T.row(px, py, 30, 'Paid', 21, { c: '#fff', b: 2, w: 60, al: 'center' }), px + 30, py + 15);
  };
  sc = k.scr({ id: 't1', open: 1, pair: 'tom-office', clean: 1, dark: 1, title: 'Terminal', tag: 'Tom, developer', sad: [4, '@wrong'], three: [0], off: [6, '@llm'], ray: [1, '@late'], x: 414, wide: 326, panelWidth: 340, shift: { x: 150 }, big: { x: 0 }, cue: { want: ['No fee on day 5', [4, '@seven']], got: ['A fee of $25', [3, '@takes']] }, body: body, panel: panel });
  [['w1', 1, '@ask'], ['w2', 2, '@writes'], ['w3', 2, '@tests'], ['w4', 2, '@live'], ['w5', 3, '@takes'], ['w6', 4, '@seven']].forEach(function (q) { sc.play(q[0], { in: 1 }, [[q[1], q[2]]]); });
  // the head line of the panel
  [[null, [3, '@takes']], [[3, '@takes'], [4, '@seven']], [[4, '@seven'], [5, '@likely']], [[5, '@likely'], [6, '@one']], [[6, '@one'], null]].forEach(function (q, i) { sc.play('h' + (i + 1), q[0] ? { o: 0 } : {}, (q[0] ? [[q[0][0], q[0][1], { o: 1 }, 260, -180]] : []).concat(q[1] ? [[q[1][0], q[1][1], { o: 0 }, 180]] : [])); });
  // the three pieces of the line, one after the other; the last one is the guess, and at the title it changes
  [0, 1, 2].forEach(function (i) { sc.play('p' + i, { y: -30, o: 0 }, [[2, '@writes', { y: 0, o: 1 }, 340, -i * 620 - 200]].concat(i === 2 ? [[5, '@number', { s: 1.14 }, 260], [5, '@likely', { s: 1 }, 300, -400]] : [])); if (i < 2) sc.play('t' + i, {}, []); });
  sc.play('t2', {}, [[6, '@one', { o: 0 }, 160]]); sc.play('t7', { o: 0 }, [[6, '@one', { o: 1 }, 240, -170]]); sc.fade('c2', 0, [[5, '@number', 1, 300]]); sc.fade('g2', 0, [[6, '@one', 1, 260]]);
  // the days: with the 3, the fee starts on day 4. The rule says 7, so days 4 to 7 are wrong: a cross on each. At the end the whole first row is free
  var both = function (id, start, keys) { sc.play(id, start, keys); sc.play(id + 't', start, keys); };
  both('fr', { o: 0 }, [[2, '@tests', { o: 1 }, 260, -200], [6, '@one', { o: 0 }, 60, -760]]); both('do', { o: 0 }, [[2, '@tests', { o: 1 }, 260, -420], [4, '@seven', { o: 0 }, 60, -300]]);
  both('bad', { o: 0 }, [[4, '@seven', { o: 1 }, 260], [6, '@one', { o: 0 }, 60, -760]]); both('all', { o: 0 }, [[6, '@one', { o: 1 }, 320, -420]]);
  [1, 2, 3].forEach(function (r) { both('fee' + r, { o: 0 }, [[2, '@tests', { o: 1 }, 260, -480 - r * 110]]); });
  [3, 4, 5, 6].forEach(function (i) { sc.play('x' + i, { s: .4, o: 0 }, [[4, '@seven', { s: 1, o: 1 }, 240, -(i - 3) * 110], [6, '@one', { o: 0 }, 160, -(i - 3) * 90 - 200]]); });
  sc.play('pay', { y: -26, o: 0 }, [[3, '@pays', { y: 0, o: 1 }, 340], [3, '@takes', { s: 1.1 }, 200], [3, '@takes', { s: 1 }, 260]]); sc.fade('payc', 0, [[3, '@takes', 1, 260], [6, '@one', 0, 260, -900]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['LLM'], ['A large language model:', 'it writes text one likely', 'piece at a time'], { on: 6, wait: '@llm+300' }, '@large', 104) + t.promise(92, 452, [['How it picks each piece', '@picks'], ['Why it makes up facts', '@makes'], ['How to stop that', '@stop']], 7) };
  };
})();
