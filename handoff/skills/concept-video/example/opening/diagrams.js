/* Steps 6 to 8 of the film "Context window": 3D diagrams next to flat things. The glass box, the tray with 4,096 places, the long text that is cut. (Part of a file: k, w, u, C3 ... come from its head.) */
  // step 6: the name, and the size
  S[6] = function () {
    // the window is a box of glass, as in the opening. Its parts drop in as solid blocks; at "limit" its rim lights up
    var v = k.studio, s = '', X = 96, Y = 128, RX = 700, RW = 484, TY = 402, BY = 512, BW = 700, W = 548, H = 176;
    var P = { x: X + W / 2 + 6, y: Y + H / 2 + 4, rx: -10, ry: -15 }, B6 = [['i', 'Instructions', 160, 'violet', -178], ['n', 'Notes', 190, 'sand', 3], ['q', 'Question', 148, 'sky', 178]], at = function (b, more) { return v.on(P, Object.assign({ x: b[4], y: 28, z: -18 }, more)); };
    s += v.scene(v.shade('g6s', 620, 50, .13) + v.glass('g6w', W, H, '', { d: 88, r: 24, e: 9 }) + B6.map(function (b) { return v.solid('g6' + b[0], b[1], b[2], 98, b[3], { fs: 24, d: 56 }); }).join(''), { on: 0 }, 'g6c', [2200, '40% 30%']);
    s += v.part('<div class="a" id="g6t" style="left:0;top:0;font-size:24px;font-weight:650;white-space:nowrap;color:#1F2A44"><span class="t">Context window</span></div>', { on: 1, wait: '@context' });
    s += u.duo(RX, Y - 8, RW, 'Context', 'All the text for the answer', { on: 2, now: ['2@context'], wait: 0 }, NAVY, {}, { on: 2, wait: '@text' }) + u.duo(RX, Y + 102, RW, 'Window', 'The most text in one call', { on: 3, now: ['3@window'], wait: 0 }, NAVY, {}, { on: 3, wait: '@most' });
    s += w.txt(X, TY - 34, 'Tokens: small pieces of text', { on: 4, wait: '@tokens' }, B);
    k.words(X, TY, ['When', 'does', 'my', 'refund', 'come', '?'], { gap: 6 }).forEach(function (q, i) { s += part(q.s, { on: 4, now: ['4@pieces'], wait: L(4, '@pieces', 0) + i * 110 }); });
    s += part(label(0, TY, '1 token: about 4 characters', null, { left: RX }), { on: 5, now: ['5@four'], wait: '@token' });
    [['Very large', 1, '1,000,000', '@large', BY + 48], ['Small', 4096 / 1e6, '4,096', '@small', BY]].forEach(function (r) { s += part(text(X, r[4] + 8, r[0]) + '<rect class="bar" x="' + (X + 136) + '" y="' + (r[4] - 16) + '" width="' + Math.max(4, BW * r[1]) + '" height="32" rx="4"/>' + text(X + 136 + BW * r[1] + 16, r[4] + 8, r[2] + ' tokens', B), KP({ on: 6, now: ['6' + r[3]], wait: r[3] })); });
    s += w.txt(X, BY - 38, 'Size of a window', { on: 6, wait: 0 }, B);
    s += part(label(0, BY, 'The server of Grace', null, { left: 480, icon: 'serve' }), { on: 7, now: ['7@server'], wait: '@server' }) + w.ar('M470,' + BY + ' H420', [408, BY], { on: 7, wait: '@four' }, NAVY, { a: 180 });
    function rest(n) { v.move('g6w', false, [[0, P]]); v.move('g6s', false, [[0, { x: P.x, y: P.y + H / 2 + 34, z: -160, s: 1.05 }]]); v.move('g6t', false, [[0, v.on(P, { x: -W / 2 + 30, y: -H / 2 + 20, z: 6 })]]); B6.forEach(function (b) { v.move('g6' + b[0], false, [[0, n ? at(b) : { x: 0, y: 0, o: 0 }]]); }); }
    var go = { 0: function () { rest(0); }, 1: function (mv) { rest(1); v.move('g6w', mv, [[0, Object.assign({}, P, { ry: -48, z: -160 }), v.OUT], [1200, P]]); B6.forEach(function (b, i) { v.move('g6' + b[0], mv, v.drop(at(b), 900 + i * 420, 640, 190)); }); if (mv) v.sway('g6c', 36000, [[0, { ry: 0 }, 'ease-in-out'], [.5, { ry: 3 }, 'ease-in-out'], [1, { ry: -1 }]]); },
      2: function (mv) { rest(2); B6.forEach(function (b, i) { var a = L(2, '@text', 0) + i * 160, q = at(b); v.move('g6' + b[0], mv, [[0, q], [a, q, v.IO], [a + 260, Object.assign({}, q, { y: q.y - 16, z: q.z + 30 }), v.IO], [a + 620, q]]); }); },
      3: function (mv) { rest(3); v.glow('g6wr', mv, L(3, '@limit', 100), 1900); } };
    [4, 5, 6, 7].forEach(function (n) { go[n] = function () { rest(n); }; });
    return { s: s, dy: 14, go: go };
  };

  // step 7: what must fit. The bar and the sum. One scale: 0.155 px for a token
  S[7] = function () {
    // the tray of glass has room for 4,096 tokens. The parts of the call come in as solid blocks; what stands over its edge turns to clay and falls
    var v = k.studio, s = '', Z = .163, X = 96, H = 98, W = 4096 * Z, TX = 96, TW = 620, TY = 352, R = 52, i, w4 = L(4, '@twelve', 0), w6 = L(6, '@not', 0);
    var P = { x: X + W / 2 + 12, y: 226, rx: -15, ry: -8 }, at = function (from, tok, more) { return v.on(P, Object.assign({ x: -W / 2 + (from + tok / 2) * Z, y: 1, z: -16 }, more)); };
    var B7 = [['i', v.icon('doc', 30, '#4B3A78').replace('margin-left:auto', ''), 0, 600, 'violet', 20], ['q', '', 600, 80, 'blue', 0]]; for (i = 0; i < 12; i++) B7.push(['n' + (i + 1), i + 1, 680 + i * 450, 450, 'sand', 24]); B7.push(['a', 'Answer', 6080, 500, 'mint', 20]);
    var out = function (b) { return b[2] + b[3] > 4096; }, size = function (b) { return Math.max(8, b[3] * Z - 4); }, FALL = { n8: [784, 356, -8], n9: [862, 366, 6], n10: [938, 354, -5], n11: [1014, 366, 7], n12: [1090, 354, -7], a: [1160, 366, 5] };
    var land = function (b) { var f = FALL[b[0]]; return { x: f[0], y: f[1], z: 0, rx: -15, ry: -8, rz: f[2], s: .86 }; };
    s += w.txt(X, 134, 'The window: 4,096 tokens', { on: 0 }, B);
    s += v.scene(v.glass('g7w', W + 22, H + 26, '', { d: 74, r: 22, e: 7 }) + B7.map(function (b) { return v.solid('g7' + b[0], b[1], size(b), H, b[4], { fs: b[5], d: 46 }) + (out(b) ? v.solid('g7x' + b[0], b[1], size(b), H, 'clay', { fs: b[5], d: 46 }) : ''); }).join(''), { on: 0 }, 'g7c', [2600, '40% 30%']);
    s += part(text(X + W + 74, 134, 'Outside', { s: 'font-weight:650;fill:' + BAD }), KP({ on: 6, wait: '@not' }));
    s += part('<rect class="sheet" x="' + TX + '" y="' + TY + '" width="' + TW + '" height="' + (5 * R + 20) + '" rx="12"/>', KP({ on: 1, wait: '@counts' }));
    [['Instructions', '600', C3.ins, 2, '@instructions', '@six'], ['Question', '80', '#9DB3DC', 3, '@question', '@eighty'], ['12 notes of 450', '5,400', C3.note, 4, '@note', '@five'], ['Room for the answer', '500', C3.ans, 5, '@answer', '@five']].forEach(function (r, i) { var y = TY + 36 + i * R; s += part('<rect class="hl" x="' + (TX + 10) + '" y="' + (y - 23) + '" width="' + (TW - 20) + '" height="46" rx="8"/><rect x="' + (TX + 24) + '" y="' + (y - 11) + '" width="22" height="22" rx="5" fill="' + r[2] + '" stroke="#8793AC" stroke-width="1.1"/>' + text(TX + 62, y + 8, r[0]), KP({ on: r[3], now: [r[3] + r[4]], wait: r[4] })) + w.txt(TX + TW - 28, y + 8, r[1], { on: r[3], wait: r[5] }, { a: 'end', s: w.bold }); });
    s += part('<path d="M' + (TX + 24) + ',' + (TY + 10 + 4 * R) + ' H' + (TX + TW - 24) + '" stroke="#C9D3E6" stroke-width="2"/>' + text(TX + 24, TY + 46 + 4 * R, 'Together', B), KP({ on: 6, wait: '@together' })) + w.txt(TX + TW - 28, TY + 46 + 4 * R, '6,580', { on: 6, wait: '@six' }, { a: 'end', s: w.bold });
    s += w.card(764, 452, 420, ['It does not fit', 'The call needs 6,580 tokens', 'The window has 4,096'], { on: 6, now: ['6@not'], wait: '@not' }, BAD) + w.note(764, 634, 'Example sizes', { on: 2, wait: '@six' });
    var gone = { x: 0, y: 0, o: 0 }, beat = function (b) { return b[0] === 'i' ? 2 : b[0] === 'q' ? 3 : b[0] === 'a' ? 5 : 4; };
    // where each block is when sentence n has ended
    function rest(n) { v.move('g7w', false, [[0, P]]); B7.forEach(function (b) { v.move('g7' + b[0], false, [[0, n >= beat(b) && !(out(b) && n >= 6) ? at(b[2], b[3]) : gone]]); if (out(b)) v.move('g7x' + b[0], false, [[0, n >= 6 ? land(b) : gone]]); }); }
    return { s: s, dy: 6, go: {
      0: function () { rest(0); },
      1: function (mv) { rest(1); v.move('g7w', mv, [[0, Object.assign({}, P, { ry: -34, z: -120 }), v.OUT], [1300, P]]); v.glow('g7wr', mv, L(1, '@window', 0), 1500); if (mv) v.sway('g7c', 34000, [[0, { ry: 0 }, 'ease-in-out'], [.5, { ry: 2.5 }, 'ease-in-out'], [1, { ry: -1 }]]); },
      2: function (mv) { rest(2); v.move('g7i', mv, v.drop(at(0, 600), L(2, '@instructions', 100))); },
      3: function (mv) { rest(3); v.move('g7q', mv, v.drop(at(600, 80), L(3, '@question', 100))); },
      4: function (mv) { rest(4); B7.slice(2, 14).forEach(function (b, i) { v.move('g7' + b[0], mv, v.slide(at(b[2], b[3]), w4 + i * 130, 560)); }); },
      5: function (mv) { rest(5); v.move('g7a', mv, v.drop(at(6080, 500), L(5, '@answer', 100))); },
      6: function (mv) { rest(6); if (!mv) return; B7.filter(out).forEach(function (b, i) { var q = at(b[2], b[3]), way = v.fall(q, land(b), w6 + 160 + i * 90, 900); v.move('g7' + b[0], true, way); v.tint('g7' + b[0], 'g7x' + b[0], way, w6 - 200, 260); }); v.glow('g7wr', mv, w6 - 150, 1500); }
    } };
  };

  // step 8: an error, or a cut. One scale: 1,088 px for 6,032 tokens
  S[8] = function () {
    // one long block of text is cut: its middle breaks out as clay. Then the notes of the case: what is cut falls away, and only four stay in the glass
    var v = k.studio, s = '', X = 96, W = 1088, Z = W / 6032, Y = 288, H = 60, x2 = X + W - 2046 * Z, i, NY = 494, IW = 150, NX = X + IW + 16, NW = 77, w5 = L(5, '@kept', 0), w6 = L(6, '@only', 0);
    s += w.win(X, 108, 532, 118, 'Some services', 'serve', { on: 1, now: ['2@services'], wait: '@happens' }) + w.txt(X + 24, 200, 'Text in: 6,580 tokens', { on: 1, off: '2@error', wait: '@text' }) + w.txt(X + 24, 200, 'Error 400: prompt is too long', { on: 2, wait: '@error' }, badt);
    s += w.win(652, 108, 532, 118, 'Ollama, on the server of Grace', 'ollama', { on: 1, now: ['3@ollama', '4@ollama'], wait: '@server' }) + w.txt(676, 200, 'Text in: 6,580 tokens', { on: 1, off: '4@cut', wait: '@own' }) + w.txt(676, 200, 'It cuts the text. No error', { on: 4, wait: '@cut' }, badt);
    s += w.txt(X, Y - 20, 'Our test: one text of 6,032 tokens', { on: 5, wait: '@test' }, B) + w.txt(X + W, Y - 20, 'Window: 4,096', { on: 5, wait: '@tokens' }, { a: 'end' }) + w.txt(X, Y + H + 40, 'First 5', { on: 5, wait: '@five' });
    var TILT = { rx: -16, ry: 0 }, pose = function (x, y, more) { return Object.assign({ x: x, y: y, z: 0 }, TILT, more); }, mid = [X + 8, x2 - X - 12], A = pose(X + 3, Y + H / 2), M = pose(mid[0] + mid[1] / 2, Y + H / 2), E = pose((x2 + X + W) / 2, Y + H / 2), MF = pose(M.x + 74, Y + H + 58, { rz: -1.6, z: 0, s: .98 });
    var note = function (i) { return pose(NX + i * NW + NW / 2, NY); }, INS = pose(X + IW / 2, NY), gx = NX + 8 * NW - 5, gw = 4 * NW + 10, GP = pose(gx + gw / 2, NY, { z: 16 });
    s += v.scene(v.solid('g8a', '', 7, H, 'blue', { d: 30, r: 3 }) + v.solid('g8m', 'One long text', mid[1], H, 'sand', { d: 30, fs: 23 }) + v.solid('g8mx', 'Cut: 3,981 tokens', mid[1], H, 'clay', { d: 30, fs: 23 }) + v.solid('g8e', 'Last 2,046', X + W - x2, H, 'sand', { d: 30, fs: 23 }), { on: 5, wait: '@test' }, 'g8c', [2600, '50% 30%']);
    s += w.txt(X, NY - 56, 'The call for issue 31', { on: 6, wait: '@case' }, B);
    var N8 = []; for (i = 0; i < 12; i++) N8.push(i);
    s += v.scene(v.solid('g8i', 'Instructions', IW, 54, 'violet', { d: 26, fs: 24 }) + v.solid('g8ix', 'Instructions', IW, 54, 'slate', { d: 26, fs: 24 }) + N8.map(function (i) { return v.solid('g8n' + i, i + 1, NW - 9, 54, 'sand', { d: 26, fs: 25 }) + (i < 8 ? v.solid('g8x' + i, i + 1, NW - 9, 54, i === 2 ? 'clay' : 'slate', { d: 26, fs: 25 }) : ''); }).join('') + v.glass('g8w', gw, 78, '', { d: 48, r: 18, e: 6 }), { on: 6, wait: '@case' }, 'g8d', [2600, '50% 60%']);
    s += part(label(0, 618, 'Note 3 is gone', null, { left: NX + 2 * NW - 40 }), { on: 7, now: ['7@note'], wait: '@note' }) + part(label(0, 618, 'The model sees these four', null, { right: X + W }), { on: 7, now: ['7@answers'], wait: '@answers' });
    var none = { x: 0, y: 0, o: 0 }, off = function (p, i) { return Object.assign({}, p, { y: NY + 66 + (i % 2) * 6, rz: (i % 2 ? 6 : -6) + (i % 3) * 2, s: .84 }); }, offI = Object.assign({}, INS, { y: NY + 68, rz: -3, s: .84 });
    // where each block is when sentence n has ended
    function rest(n) {
      v.move('g8a', false, [[0, n >= 5 ? A : none]]); v.move('g8m', false, [[0, none]]); v.move('g8mx', false, [[0, n >= 5 ? Object.assign({}, MF, { o: n > 5 ? 0 : 1 }) : none]]); v.move('g8e', false, [[0, n >= 5 ? E : none]]);
      v.move('g8i', false, [[0, none]]); v.move('g8ix', false, [[0, n >= 6 ? offI : none]]); v.move('g8w', false, [[0, n >= 6 ? GP : none]]);
      N8.forEach(function (i) { v.move('g8n' + i, false, [[0, n >= 6 && i > 7 ? note(i) : none]]); if (i < 8) v.move('g8x' + i, false, [[0, n >= 6 ? off(note(i), i) : none]]); });
    }
    return { s: s, dy: 8, go: { 0: function () { rest(0); }, 1: function () { rest(1); }, 2: function () { rest(2); }, 3: function () { rest(3); }, 4: function () { rest(4); },
      5: function (mv) {
        rest(5); if (!mv) return; var t0 = L(5, '@test', 0), in3 = function (p, i) { return v.slide(p, t0 + 60 + i * 90, 620, 340); };
        v.move('g8a', true, in3(A, 0)); v.move('g8e', true, in3(E, 1)); var way = [[0, Object.assign({}, M, { x: M.x + 340, z: 90, o: 0 })], [t0 + 100, Object.assign({}, M, { x: M.x + 340, z: 90, o: 0 }), v.OUT], [t0 + 720, M], [w5, M, 'ease-in-out'], [w5 + 260, Object.assign({}, M, { y: M.y - 8, z: 60 }), v.IN], [w5 + 780, MF, v.OUT], [w5 + 880, Object.assign({}, MF, { y: MF.y - 7 }), v.IN], [w5 + 980, MF]];
        v.move('g8m', true, way); v.tint('g8m', 'g8mx', way, w5 - 120, 300);
      },
      6: function (mv) {
        rest(6); if (!mv) return; var t0 = L(6, '@case', 0), wi = L(6, '@instructions', 0), all = [[ 'g8i', INS]].concat(N8.map(function (i) { return ['g8n' + i, note(i)]; }));
        v.move('g8mx', true, [[0, MF], [t0 - 200, MF], [t0 + 100, Object.assign({}, MF, { o: 0 })]]); v.move('g8w', true, [[0, Object.assign({}, GP, { o: 0 })], [w6, Object.assign({}, GP, { o: 0, y: NY - 40 }), v.OUT], [w6 + 700, GP]]);
        all.forEach(function (q, n) {
          var i = n - 1, p = q[1], a = t0 + 60 + n * 45, start = Object.assign({}, p, { x: p.x + 220, z: 80, o: 0 }), head = [[0, start], [a, start, v.OUT], [a + 520, p]]; if (i > 7) { v.move(q[0], true, head); return; }
          var b = n ? w6 + i * 80 : wi, F = n ? off(p, i) : offI, way = head.concat([[Math.max(b, a + 540), p, v.IN], [Math.max(b, a + 540) + 520, F]]); v.move(q[0], true, way); v.tint(q[0], n ? 'g8x' + i : 'g8ix', way, Math.max(b, a + 540) - 160, 240);
        });
      },
      7: function (mv) { rest(7); v.glow('g8wr', mv, L(7, '@answers', 100), 1700); var p = off(note(2), 2), a = L(7, '@note', 100); v.move('g8x2', mv, [[0, p], [a, p, v.IO], [a + 280, Object.assign({}, p, { y: p.y - 12, z: 50 }), v.IO], [a + 700, p]]); }
    } };
  };

