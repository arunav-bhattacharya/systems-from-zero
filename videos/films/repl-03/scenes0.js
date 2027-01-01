/* Step 1, the opening in three parts: Ivo on the platform, the page of the travel card in the phone, and behind the scene two round station clocks on one beam.
   The left one jumps to a new time, the right one still shows the time from before, red. At the title, a ticket with 41 lies before the right clock. The clock turns to the same time, and both get green. */
(function () {
  var k = KIT, S = k.S, t = k.studio, tl = k.tl, sc;
  var body = function (b, T) {
    var x = b.x, y = b.y, w = b.w, s = T.t(x, y, 'Travel card 7', 26, { b: 2 });
    var big = function (id, a, v, o) { return T.sum(id, x, y + 54, w, a, v, Object.assign({ z: 34 }, o)); };
    s += big('s0', 'Load money', '50 dollars', {}) + big('s1', 'Paid', '50 dollars', { ok: 1 }) + big('s2', 'Balance', '0 dollars', { bad: 1 }) + big('s3', 'Paid again', '50 dollars', { ok: 1 }) + big('s4', 'Balance', '100 dollars', {});
    s += T.btn('b0', x, y + 176, w, 'Pay') + T.btn('b1', x, y + 176, w, 'My card') + T.btn('b2', x, y + 176, w, 'Load 50 again') + T.tap('tp', x + w - 40, y + 202) + T.tap('tq', x + w - 40, y + 202) + T.tap('tr', x + w - 40, y + 202);
    s += T.g('n2', T.row(x, y + 244, 34, 'it leaves in 2 minutes', 20.5, { c: T.MUT, w: w, al: 'center' })) + T.g('n4', T.row(x, y + 170, 34, 'in the train', 20.5, { c: T.MUT, w: w, al: 'center' }));
    return s;
  };
  var panel = function (B, T) {
    var x = B.x, w = B.w, r = Math.min(86, w * .225), x1 = x + w * .25, x2 = x + w * .75, yc = B.y + 262, s = '', d = T.d, NAME = function (id, cx, a, c) { return T.g(id, T.row(cx - 100, yc + r + 20, 32, a, 21.5, { b: 2, c: c, w: 200, al: 'center' })); };
    s += T.top('h1', '', 'Two clocks') + T.top('h2', '', 'One is behind', T.CLAY) + T.top('h3', '', 'Wait for 41');
    s += T.svg(tl.beamG(x + 6, x + w - 6, B.y + 112, [x1, x2], yc, r));
    s += T.g('l0', T.svg(tl.stcG(x1, yc, r, 5, 4.5, '', 30))) + T.g('l1', T.svg(tl.stcG(x1, yc, r, 5, 5, '', 0))) + T.g('r0', T.svg(tl.stcG(x2, yc, r, 5, 4.5, '', 30))) + T.g('r1', T.svg(tl.stcG(x2, yc, r, 5, 4.5, 'bad', 30))) + T.g('r2', T.svg(tl.stcG(x2, yc, r, 5, 5, 'ok', 0)));
    s += NAME('n1', x1, 'after he paid') + NAME('nr', x2, 'before he paid', T.CLAY) + NAME('m1', x1, 'the database') + NAME('m2', x2, 'its copy');
    var num = function (id, cx, n, c) { return T.g(id, T.row(cx - 60, yc + r + 56, 44, n, 34, { b: 2, c: c, w: 120, al: 'center' })); };
    s += num('v1', x1, '41') + num('v2', x2, '38', T.CLAY) + num('v3', x2, '41', '#1F5F40');
    return s + T.g('k1', T.svg('<g transform="translate(' + x2 + ' ' + (yc + r + 138) + ')">' + tl.tkG('41', 1.7, 'blue') + '</g>')) + T.g('k2', T.svg('<g transform="translate(' + x2 + ' ' + (yc + r + 138) + ')">' + tl.tkG('41', 1.7, 'ok') + '</g>'));
  };
  sc = k.scr({ id: 'n1', open: 1, pair: 'cu8-platform', clean: 1, tag: 'Ivo, customer', app: 'Cityline', field: false, sad: [3, '@zero'], three: [5, '@both'], off: [6, '@topic'], ray: [1, '@ivo'], cue: { want: ['50 dollars', [2, '@paid']], got: ['0 dollars', [3, '@zero']] }, body: body, panel: panel });
  var tap = function (id, b, w, d) { d = d || 0; sc.play(id, { s: 1.6, o: 0 }, [[b, w, { s: 1, o: 1 }, 200, 200 - d], [b, w, { s: 1.5, o: 0 }, 240, -220 - d]]); };
  tap('tp', 2, '@loads'); tap('tq', 3, '@page'); tap('tr', 4, '@loads');
  sc.play('s0', {}, [[2, '@paid', { o: 0 }, 140, 60]]); sc.play('b0', {}, [[2, '@paid', { o: 0 }, 140, 60]]); sc.play('n2', {}, [[3, '@page', { o: 0 }, 140]]);
  sc.play('s1', { o: 0 }, [[2, '@paid', { o: 1 }, 200, -80], [3, '@balance', { o: 0 }, 120, 60]]); sc.play('b1', { o: 0 }, [[2, '@paid', { o: 1 }, 200, -80], [3, '@balance', { o: 0 }, 120, 60]]);
  sc.play('s2', { o: 0 }, [[3, '@zero', { o: 1 }, 200], [4, '@dollars', { o: 0 }, 120, 60]]); sc.play('b2', { o: 0 }, [[3, '@zero', { o: 1 }, 200], [4, '@again', { o: 0 }, 140]]);
  sc.play('s3', { o: 0 }, [[4, '@dollars', { o: 1 }, 200, -80], [4, '@says', { o: 0 }, 120, 60]]); sc.play('s4', { o: 0 }, [[4, '@says', { o: 1 }, 200, -80]]); sc.play('n4', { o: 0 }, [[4, '@train', { o: 1 }, 200]]);
  sc.play('h1', {}, [[5, '@but', { o: 0 }, 160, 160]]); sc.play('h2', { o: 0 }, [[5, '@but', { o: 1 }, 220, -40], [6, '@topic', { o: 0 }, 10, 60]]); sc.play('h3', { o: 0 }, [[6, '@topic', { o: 1 }, 10, 60]]);
  sc.play('l0', {}, [[5, '@but', { o: 0 }, 160]]); sc.play('l1', { o: 0 }, [[5, '@but', { o: 1 }, 200]]); sc.play('n1', { o: 0 }, [[5, '@but', { o: 1 }, 200], [6, '@topic', { o: 0 }, 10, 60]]);
  sc.play('r0', {}, [[5, '@before', { o: 0 }, 200]]); sc.play('r1', { o: 0 }, [[5, '@before', { o: 1 }, 200], [6, '@behind', { o: 0 }, 240]]); sc.play('nr', { o: 0 }, [[5, '@before', { o: 1 }, 200], [6, '@topic', { o: 0 }, 10, 60]]);
  ['m1', 'm2', 'v1', 'v2', 'k1'].forEach(function (q) { var K = [[6, '@topic', { o: 1 }, 10, 60]]; if (q === 'v2' || q === 'k1') K.push([6, '@behind', { o: 0 }, 200, -20]); sc.play(q, { o: 0 }, K); });
  ['r2', 'v3', 'k2'].forEach(function (q) { sc.play(q, { o: 0 }, [[6, '@behind', { o: 1 }, 260, -200]]); });
  // Ivo in the train, seen through its window. It lies over the picture of the platform, and under the phone and the two signs
  var train = function () {
    var seat = function (x) { return '<rect x="' + x + '" y="330" width="96" height="120" rx="14" fill="#7F97C2" stroke="#5F78A6" stroke-width="1.500"/><rect x="' + (x + 12) + '" y="306" width="72" height="34" rx="10" fill="#DCE6F4" stroke="#5F78A6" stroke-width="1.500"/>'; };
    return '<svg class="a" style="left:0;top:0;overflow:visible" width="1280" height="720"><defs><linearGradient id="opPg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#fff"/><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#EAF0FA"/></linearGradient><clipPath id="opWin"><rect x="560" y="150" width="470" height="270" rx="22"/></clipPath></defs><rect width="1280" height="720" fill="url(#opPg)"/><g id="opTr"><g class="own">'
      + '<rect x="470" y="70" width="1200" height="520" rx="34" fill="#E3EBF6" stroke="#5F78A6" stroke-width="2"/><rect x="471" y="452" width="1198" height="34" fill="#3F6CB8"/><path d="M500,590 H1660" stroke="#4A5E85" stroke-width="12"/><path d="M440,640 H1700" stroke="#8A97B0" stroke-width="6"/><circle cx="590" cy="612" r="25" fill="#3A4456"/><circle cx="690" cy="612" r="25" fill="#3A4456"/><rect x="552" y="142" width="486" height="286" rx="28" fill="#5F78A6"/><g clip-path="url(#opWin)"><rect x="560" y="150" width="470" height="270" fill="#F3F7FC"/><path d="M560,186 H1030" stroke="#8FA3C4" stroke-width="6"/>' + [600, 700, 890, 985].map(function (x) { return '<path d="M' + x + ',186 v28" stroke="#8FA3C4" stroke-width="5"/><circle cx="' + x + '" cy="226" r="12" fill="none" stroke="#8FA3C4" stroke-width="5"/>'; }).join('') + seat(580) + seat(914) + '</g></g><g clip-path="url(#opWin)">' + k.draw('Figure', 800, 728, 6.2, { who: 'cu21', nr: 2 }) + '</g><g class="own"><rect x="1080" y="142" width="130" height="390" rx="12" fill="#F4F8FD" stroke="#5F78A6" stroke-width="2"/><rect x="1096" y="160" width="98" height="230" rx="10" fill="#C9D8EA"/><rect x="1250" y="142" width="300" height="286" rx="28" fill="#5F78A6"/><rect x="1258" y="150" width="284" height="270" rx="22" fill="#F3F7FC"/></g></g></svg>';
  };
  S[1] = function () {
    var h = sc.html.replace(/9:41/g, '17:05'), at = h.lastIndexOf('<g ', h.indexOf('<div class="a hand norm" id="n1dv"')), all = sc.all(7), go = {}, j;
    h = h.slice(0, at) + t.part(train(), { on: 4, off: '6@topic', wait: '@train' }) + h.slice(at);
    for (j = 0; j <= 7; j++) (function (j) { go[j] = function (mv) { all[j](mv); var w = Math.max(60, k.when(5, '@both', 0)); k.fly('opTr', mv && j === 5, mv && j === 5 ? [[0, [0, 0], 1], [w, [0, 0], 1], [w + 900, [330, 0], 1]] : [[0, [j > 4 ? 330 : 0, 0], 1]]); }; })(j);
    return { bare: 1, go: go, s: t.light() + h + t.name(84, 86, ['A copy that', 'is behind'], ['You paid, and the page', 'still shows the old balance'], { on: 6, wait: '@topic+800' }, '@copy', 88) + t.promise(92, 446, [['Put a copy behind on purpose', '@copy'], ['Repair the page', '@repair'], ['With one small value', '@value']], 7) };
  };
})();
