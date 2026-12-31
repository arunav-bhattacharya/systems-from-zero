/* Step 1, the opening: a customer on her way in the city, and a board with a number. After the repair all 36 runs end. Then the board turns around, and its back shows the wrong answers: 15 before, 27 now. */
(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when, I = k.ink, P = { x: 930, y: 286, rx: -5, ry: -17 }, INK = '#16233F';
  var face = function (id, c, big, small, col) { return '<div class="a" id="' + id + '" style="inset:0">' + I.svg(I.box(P, 344, 214, { c: c, d: 40, r: 28, in: 6 })) + I.word(P, '<div style="text-align:center;line-height:1.12"><div style="font-size:66px;font-weight:700;letter-spacing:-.03em">' + big + '</div><div style="font-size:28px;font-weight:600">' + small + '</div></div>', 0, 0, 28, col) + '</div>'; };
  S[1] = function () {
    var s = t.light(), q = I.at(P, 0, 0, 0);
    s += I.room('c1p', 'customer-street', 'left', { on: 0, off: 6 }) + t.tag(436, 594, 'Customer', '', { on: 3, off: 6, wait: '@customer' });
    s += t.part('<div class="a" id="c1w" style="inset:0;perspective:1500px;perspective-origin:930px 300px">' + I.svg('<ellipse cx="940" cy="478" rx="150" ry="9" fill="#5B7299" fill-opacity=".13"/>' + I.box(P, 30, 84, { c: 'steel', d: 24, r: 6, z: -10, at: [0, 136, 0] }) + I.box(P, 204, 18, { c: 'mist', d: 96, r: 9, z: 34, at: [0, 180, 0] })) + I.piece('c1a', q, face('c1a0', 'mist', '22 of 36', 'runs end', INK) + face('c1a1', 'blue', '36 of 36', 'runs end', '#fff')) + I.piece('c1z', q, face('c1z0', 'blush', '15 of 36', 'wrong answers', INK) + face('c1z1', 'clay', '27 of 36', 'wrong answers', '#fff')) + '</div>', { on: 0 });
    s += t.says(436, 44, ['I paid', 'my bill!'], { on: 3, off: 6, wait: '@paid' }, { size: 30, tail: 34 }) + t.sheet(470, 176, 256, 174, 'AI helper', { on: 3, off: 6, wait: '@say' }, 1) + t.words(500, 238, 35, ['No payment', 'found'], { on: 3, off: 6, wait: '@have' }) + t.stamp(588, 338, 'Wrong', { on: 4, off: 6, wait: '@wrong' });
    s += t.note(936, 512, 'Your test', { on: 1, off: 2, wait: '@test' }) + t.note(936, 512, 'After your repair', { on: 2, off: 4, wait: '@repair' }) + t.note(936, 512, 'Before the repair', { on: 4, off: 5, wait: '@before' }) + t.note(936, 512, 'After the repair', { on: 5, off: 6, wait: 0 });
    s += t.name(84, 86, ['Put the helper', 'in a harness'], ['All the code around the model'], { on: 6, wait: '@harness' }, '@code', 84) + t.promise(92, 460, [['Build a harness', '@build'], ['Test it with a crash', '@crash'], ['See what it cannot do', '@cannot']], 7);
    var no = { ry: 90, o: 0 }, here = {};
    // a: the front after the repair; z: the back shows; b: the last number
    function rest(a, z, b, sad) { t.move('c1w', false, [[0, here]]); t.move('c1a', false, [[0, z ? no : here]]); t.move('c1z', false, [[0, z ? here : no]]); I.fade('c1a1', 0, 0, 0, 0, a); I.fade('c1z1', 0, 0, 0, 0, b); I.fade('c1pq', 0, 0, 0, 0, sad ? 1 : 0); }
    function nod(id, a) { a = Math.max(0, a); t.move(id, true, [[0, here], [a, here, t.IO], [a + 260, { s: 1.05 }, t.IO], [a + 680, here]]); }
    return { s: s, bare: 1, go: {
      0: function () { rest(0, 0, 0); },
      1: function (mv) { rest(0, 0, 0); if (!mv) return; t.move('c1w', true, [[0, { x: 80, o: 0 }], [150, { x: 80, o: 0 }, t.OUT], [1250, here]]); t.sway('c1p', 38000, [[0, {}, 'ease-in-out'], [.5, { s: 1.035 }, 'ease-in-out'], [1, { s: 1.012 }]]); },
      2: function (mv) { rest(1, 0, 0); if (!mv) return; var a = L(2, '@thirty', 0); nod('c1a', a); I.fade('c1a1', 1, a + 160, 320, 0, 1); },
      3: function (mv) { rest(1, 0, 0, 1); if (mv) I.fade('c1pq', 1, L(3, '@have', 0), 380, 0, 1); },
      4: function (mv) { rest(1, 1, 0, 1); if (!mv) return; var a = Math.max(0, L(4, '@count', 0)); t.move('c1a', true, [[0, here], [a, here, 'ease-in'], [a + 480, { ry: 90 }], [a + 481, no]]); t.move('c1z', true, [[0, { ry: -90, o: 0 }], [a + 480, { ry: -90, o: 0 }], [a + 481, { ry: -90 }, 'ease-out'], [a + 1040, here]]); },
      5: function (mv) { rest(1, 1, 1, 1); if (!mv) return; var a = L(5, '@twenty', 0); nod('c1z', a); I.fade('c1z1', 1, a + 160, 320, 0, 1); },
      6: function () { rest(1, 1, 1, 1); }, 7: function () { rest(1, 1, 1, 1); }
    } };
  };
})();
