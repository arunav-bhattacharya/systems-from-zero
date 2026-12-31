// A customer with a chat, and a panel with an object of its own (film "Reranking").
/* Step 1, the opening in three parts: a customer on the sofa, the phone with the chat, and behind the scene six help pages on an upright rail with numbered stops. The page at stop 1 sounds right and is wrong; the right one is at stop 6. Reranking slides it to the top. */
(function () {
  var k = KIT, S = k.S, t = k.studio, NAMES = ['Permission taken back', 'Funds not ready', 'Wrong payment type', 'Payment refused', 'Insufficient funds', 'Payment does not match'], H = 91, sc;
  // the panel is a rail that stands upright with six numbered stops. Each page hangs on it with a clamp and slides to another stop
  var panel = function (B, T) {
    var d = T.d, x = B.x, y = B.y + 98, rx = x + 74, px = x + 108, w = B.w - 126, h = 75;
    var clamp = function (v) { return T.box(rx - 13, v + h / 2 - 17, 48, 34, 4, d.c.mid, 1.4) + d.disc(rx, v + h / 2 - 8, 5, '#fff', 1.2) + d.disc(rx, v + h / 2 + 8, 5, '#fff', 1.2); };
    var page = function (v, i, c, st) { return d.sheet(px, v, w, h, c, 20) + d.text(px + 18, v + 52, w - 60, 1, 10, 3 + i, st || '#C3D1E8'); };
    return T.top('h1', '', 'The first 6 of 20 pages') + T.top('h2', '', 'A better order')
      + T.svg(T.box(rx - 24, B.y + 84, 48, 8, 2, d.c.mid, 1.4) + T.box(rx - 5, B.y + 92, 10, 536, 0, '#fff', 1.5) + T.box(rx - 24, B.y + 628, 48, 8, 2, d.c.mid, 1.4) + d.many(6, function (i) { return d.line('M' + (x + 40) + ' ' + (y + i * H + h / 2) + 'H' + (rx - 5), 0, 1.6); }))
      + NAMES.map(function (q, i) { return T.g('n' + i, T.row(x, y + i * H, h, i + 1, 32, { w: 32, al: 'center', b: 1 })); }).join('')
      + NAMES.map(function (q, i) { var v = y + i * H; return T.g('p' + i, T.svg(clamp(v) + page(v, i, '#fff')) + (i === 0 || i === 5 ? T.g('c' + i, T.svg(page(v, i, i ? d.c.green : d.c.clay, i ? '#9CCBB9' : '#DFA899'))) : '') + T.row(px + 18, v + 8, 40, q, 23, { b: 1 })); }).join('');
  };
  sc = k.scr({ id: 'd1', open: 1, pair: 'cu1-sofa', clean: 1, big: { x: 0 }, tag: 'Customer', app: 'Support bot', sad: [3, '@wrong'], three: [2, '@searches'], off: [6, '@reranking'], cue: { want: ['The true reason', [4, '@real']], got: ['Permission taken back', [3, '@wrong']] }, panel: panel,
    chat: [{ me: ['I agreed to $40.', 'Why did you', 'take $60?'], on: [1, '@agreed'] }, { from: 'Support bot', it: ['You took back', 'your permission.'], think: [2, '@bot'], on: [3, '@you'] }, { bad: 'Wrong', on: [3, '@wrong'] }] });
  sc.play('h1', {}, [[6, '@reranking', { o: 0 }, 200]]); sc.play('h2', { o: 0 }, [[6, '@reranking', { o: 1 }, 300, -200]]);
  NAMES.forEach(function (q, i) {
    sc.play('n' + i, { in: 1 }, [[2, '@searches', {}, 300, -900 - i * 110]]);
    sc.play('p' + i, { in: 1 }, [[2, '@searches', {}, 300, -900 - i * 110]].concat(i ? [] : [[2, '@sounds', { x: 14 }, 260], [2, '@right', { x: 0 }, 260, -300]]).concat(i === 5 ? [[6, '@better', { x: 14 }, 220, 300], [6, '@better', { y: -5 * H }, 700, 60], [6, '@order', { x: 0 }, 220]] : [[6, '@better', { y: H }, 700, 60]]));
  });
  sc.fade('c0', 0, [[3, '@wrong', 1]]); sc.fade('c5', 0, [[4, '@reason', 1]]);
  S[1] = function () {
    return { bare: 1, go: sc.all(7), s: t.light() + sc.html + t.name(84, 86, ['Reranking'], ['A second step reads the pages', 'and finds a better order'], { on: 6, wait: '@reranking+300' }, '@reads', 104) + t.promise(92, 400, [['Add the second step', '@add'], ['Test it', '@test'], ['When it cannot help', '@cannot']], 7) };
  };
})();
