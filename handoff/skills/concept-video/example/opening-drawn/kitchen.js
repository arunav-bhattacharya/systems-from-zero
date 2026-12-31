/* Step 1, the opening: a payment request as a list on a panel of clear glass. After each repair some bars turn blue (right), and then the pay date turns clay again (wrong). The numbers count 5, 3, 2, 3. */
(function () {
  var k = KIT, S = k.S, t = k.studio, L = k.when;
  // ---- the opening: Sam at his kitchen table in the evening, and the payment request as a list on a panel of clear glass (glass/slab.webp); the bars and the words are drawn by KIT.ink at the angle of that panel
  var I = k.ink, PO = { x: 930, y: 330, rx: 4, ry: -22 }, BY = function (i) { return -168 + i * 84; }, NO = function (i) { return { x: 1164, y: 176 + i * 102, rx: 4, ry: -22 }; };
  // a piece that moves as one: its drawing(s) and its word. It grows around its own middle
  var piece = function (id, p, dy, s) { var q = I.at(p, 0, dy, 0); return '<div class="a" id="' + id + '" style="inset:0;transform-origin:' + q[0] + 'px ' + q[1] + 'px">' + s + '</div>'; };
  var bar = function (i, c) { return I.svg(I.box({ x: PO.x, y: PO.y + BY(i) * Math.cos(4 * Math.PI / 180), rx: PO.rx, ry: PO.ry }, 270, 66, { c: c, d: 14, r: 18, z: 12 })); };
  S[1] = function () {
    var F = ['Amount', 'Account', 'Memo', 'Pay date', 'Approval'], N = ['5', '3', '2', '3'], s = t.light(), i;
    s += I.room('h1p', 'sam-kitchen', 'left', { on: 0, off: 6 });
    s += t.part('<div class="a" id="h1k" style="inset:0"><div class="a" id="h1s" style="inset:0">' + '<img src="' + I.src('glass-panel') + '" style="position:absolute;left:660px;top:40px;width:620px;height:650px">' + '</div>'
      + F.map(function (n, i) { return piece('h1b' + i, PO, BY(i), bar(i, 'blue') + '<div class="a" id="h1c' + i + '" style="inset:0">' + bar(i, 'clay') + '</div>' + I.word({ x: PO.x, y: PO.y + BY(i) * Math.cos(4 * Math.PI / 180), rx: PO.rx, ry: PO.ry }, n, 0, 12, 28)); }).join('') + N.map(function (n, i) { return piece('h1n' + i, NO(i), 0, I.svg(I.box(NO(i), 86, 80, { c: i === 3 ? 'clay' : 'slate', d: 22, r: 20 })) + I.word(NO(i), n, 0, 0, 42)); }).join('') + '</div>', { on: 0 });
    s += t.tag(588, 594, 'Sam', 'customer', { on: 1, off: 6, wait: '@sam' });
    s += t.says(430, 40, ['Pay my', 'water bill'], { on: 1, off: 6, wait: '@pay' }, { size: 30, tail: 34 }) + t.sheet(518, 158, 218, 128, 'Bill app', { on: 3, off: 6, wait: '@app' }, 1) + t.words(550, 214, 44, ['Fix it.'], { on: 3, off: 6, wait: '@fix' });
    s += t.stamp(1046, 568, 'Again', { on: 4, off: 6, wait: '@again' });
    s += t.name(84, 86, ['Stuck repair', 'loop'], ['It goes on, but it', 'does not get better'], { on: 6, wait: '@stuck' }, '@goes', 88) + t.promise(92, 452, [['Find a stuck loop', '@find'], ['When to stop it', '@stop'], ['What to write then', '@write']], 7);
    var hid = { o: 0 }, here = {}, fade = function (id, mv, a, ms, from, to) { var e = k.el(id); e.style.opacity = to; if (mv) e.animate([{ opacity: from }, { opacity: to }], { duration: ms * k.RATE, delay: Math.max(0, a) * k.RATE, fill: 'backwards', easing: 'ease-in-out' }); };
    // good: the fields that are right (blue). n: how many numbers stand. bars: 0 = the slab is still empty
    function rest(good, n, bars, sad) { t.move('h1s', false, [[0, bars === 0 ? hid : here]]); F.forEach(function (_, i) { t.move('h1b' + i, false, [[0, bars === 0 ? hid : here]]); fade('h1c' + i, 0, 0, 0, 0, good.indexOf(i) >= 0 ? 0 : 1); }); N.forEach(function (_, i) { t.move('h1n' + i, false, [[0, i < n ? here : hid]]); }); fade('h1pq', 0, 0, 0, 0, sad ? 1 : 0); }
    function flip(i, a, bad) { t.move('h1b' + i, true, [[0, here], [a, here, t.IO], [a + 260, { s: 1.045 }, t.IO], [a + 640, here]]); fade('h1c' + i, 1, a + 160, 300, bad ? 0 : 1, bad ? 1 : 0); }
    function drop(id, a, up) { t.move(id, true, t.drop({ x: 0, y: 0 }, a, 600, up || 70)); }
    return { s: s, bare: 1, go: {
      0: function () { rest([], 0, 0); },
      1: function (mv) { rest([], 0, 0); if (!mv) return; t.sway('h1p', 38000, [[0, {}, 'ease-in-out'], [.5, { s: 1.035 }, 'ease-in-out'], [1, { s: 1.012 }]]); t.sway('h1k', 38000, [[0, { x: 5 }, 'ease-in-out'], [.5, { x: -4, y: -2 }, 'ease-in-out'], [1, {}]]); },
      2: function (mv) { rest([], 1); if (!mv) return; var a = L(2, '@writes', -200); t.move('h1s', true, t.slide({ x: 0, y: 0 }, a, 900, 220)); F.forEach(function (_, i) { drop('h1b' + i, a + 760 + i * 170); }); drop('h1n0', L(2, '@five', -100)); },
      3: function (mv) { rest([0, 1, 3], 3); if (!mv) return; var a = L(3, '@three', -500), b = L(3, '@two', -500); flip(0, a); flip(1, a + 160); drop('h1n1', a + 500); flip(3, b); drop('h1n2', b + 500); },
      4: function (mv) { rest([0, 1], 4); if (!mv) return; flip(3, L(4, '@date', 0), 1); drop('h1n3', L(4, '@number', 0)); },
      5: function (mv) { rest([0, 1], 4, 1, 1); if (mv) fade('h1pq', 1, 0, 380, 0, 1); },
      6: function () { rest([0, 1], 4, 1, 1); },
      7: function () { rest([0, 1], 4, 1, 1); }
    } };
  };
})();
