/* Steps 2 to 7: the two rows and the check, two doors with one list, the same moment, a message is a document, the arrows, one million documents. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var Z2 = [['77', 24], ['{"amount": 450, ...}', 110]];

  S[2] = function () {
    var s = '', X = 300, c2 = 720;
    s += W.who('Max', 176, 270, 1.6, { on: 0, now: ['1@max'] });
    s += t.tab(X, 104, 380, 'messages_loose', [['uid', 24], ['body', 110]], 2, { on: 1, wait: '@finds' }) + t.tx(X, 334, 'uid = the number of the message', { on: 1, now: [], wait: '@number' }, { c: 'k' }) + t.tr(X, 104, 380, 0, Z2, { on: 1, now: ['1@rows'], wait: '@rows' }, 'bad') + t.tr(X, 104, 380, 1, Z2, { on: 1, now: ['1@rows'], wait: L(1, '@rows', 200) }, 'bad');
    s += t.tx(c2, 134, 'The code', { on: 2, now: [], wait: '@code' }, B) + t.num(c2 + 18, 184, 1, { on: 2, wait: '@searches' }) + t.cell(c2 + 48, 154, 432, 60, 'look for 77', { on: 2, now: ['2@searches'], wait: '@searches' }, 'blue') + t.num(c2 + 18, 260, 2, { on: 2, wait: '@nothing' }) + t.cell(c2 + 48, 230, 432, 60, 'if nothing is there: write', { on: 2, now: ['2@nothing'], wait: '@nothing' }, 'blue');
    s += t.tx(X, 372, 'The test', { on: 3, now: [], wait: '@test' }, B) + t.msg(X, 392, 'first', { on: 3, now: [], wait: '@message' }, '') + t.arrow('M502,421 H536', 536, 421, 'r', { on: 3, wait: '@comes' }) + t.msg(548, 392, 'later', { on: 3, now: ['3@after'], wait: '@comes' }, '') + t.cell(c2 + 48, 392, 432, 58, 'The test is green', { on: 3, now: ['3@green'], wait: '@green' }, 'ok');
    s += t.cell(X, 496, 900, 64, 'How can two rows pass this check?', { on: 4, now: ['4@check'], wait: '@how' }, 'blue');
    return { s: s, dy: 10 };
  };

  // steps 3 and 4: the house. A door on each side, a doorman beside it, the one list in the middle
  var DL = [250, 372], DR = [1030, 372], HL = [392, 404], HR = [888, 404], GL = [112, 438], GR = [1168, 438], IL = [500, 540], IR = [780, 540], LX = 540, LY = 112, LW = 200;
  var house = function (o) { return part(k.halo(640, 470, 400, 92), Object.assign({ cls: 'keep' }, o)); };
  var host = function (o, n1, n2) { return t.man(t.HOST, HL[0], HL[1], 1.5, Object.assign({}, o, { now: n1 }), { flip: 1 }) + t.man(t.HOST2, HR[0], HR[1], 1.5, Object.assign({}, o, { now: n2 })) + part(label(HL[0], HL[1] + 36, 'Doorman'), Object.assign({}, o, { now: [] })) + part(label(HR[0], HR[1] + 36, 'Doorman'), Object.assign({}, o, { now: [] })); };
  var list = function (o, now) { return W.paper(LX, LY, LW, 250, 'The list', NAVY, Object.assign({}, o, { now: now })) + ['12', '31'].map(function (q, i) { return t.tx(LX + 28, LY + 86 + i * 40, q, Object.assign({}, o, { now: [] }), { c: 'k' }); }).join(''); };
  var tag = function (x, y, o, kind) { return t.cell(x - 34, y - 184, 68, 40, '77', o, kind || 'blue'); };
  S[3] = function () {
    var s = '', N = LY + 138;
    s += house({ on: 1, wait: 0 }) + t.door(DL[0], DL[1], 1.75, 0, { on: 1, off: '3@opens', wait: '@doors' }) + t.door(DL[0], DL[1], 1.75, 1, { on: 3, wait: '@opens' }) + t.door(DR[0], DR[1], 1.75, 0, { on: 1, wait: '@doors' }, 1);
    s += host({ on: 1, wait: '@doorman' }, ['1@doorman', '3@doorman'], ['1@doorman']) + list({ on: 2, wait: '@share' }, ['2@list', '3@looks', '4@list']);
    s += t.man(t.GUEST, GL[0], GL[1], 1.5, { on: 3, off: '3@opens', now: ['3@guest'], wait: '@guest' }) + tag(GL[0], GL[1], { on: 3, off: '3@opens', now: [], wait: '@guest' });
    s += t.cell(LX + 16, N, LW - 32, 44, '77', { on: 3, now: ['3@writes', '4@number'], wait: '@writes' }, 'ok');
    s += t.man(t.GUEST, IL[0], IL[1], 1.5, { on: 3, now: [], wait: L(3, '@opens', 300) }) + part(label(IL[0], IL[1] + 38, 'Inside'), { on: 3, now: ['3@opens'], wait: L(3, '@opens', 300) });
    s += t.man(t.COPY, GR[0], GR[1], 1.5, { on: 4, now: ['4@somebody'], wait: '@somebody' }, { flip: 1 }) + tag(GR[0], GR[1], { on: 4, now: ['4@copy'], wait: '@copy' }, 'bad');
    s += t.cell(900, 560, 300, 54, 'The door stays closed', { on: 4, now: ['4@stays'], wait: '@door' }, 'ok');
    s += t.cell(80, 560, 300, 54, 'One number, one person', { on: 2, now: ['2@one'], wait: '@one' }, '');
    return { s: s, dy: 6 };
  };
  S[4] = function () {
    var s = '', N = LY + 138;
    s += house({ on: 0 }) + t.door(DL[0], DL[1], 1.75, 0, { on: 0, off: '2@open' }) + t.door(DL[0], DL[1], 1.75, 1, { on: 2, off: '4@what', wait: '@open' }) + t.door(DR[0], DR[1], 1.75, 0, { on: 0, off: '2@open' }, 1) + t.door(DR[0], DR[1], 1.75, 1, { on: 2, off: '4@what', wait: '@open' }, 1) + t.door(DL[0], DL[1], 1.75, 1, { on: 4, wait: '@what' }) + t.door(DR[0], DR[1], 1.75, 0, { on: 4, wait: '@what' }, 1);
    s += host({ on: 0 }, ['2@doormen'], ['2@doormen']) + list({ on: 0 }, ['2@list', '3@list', '4@list']);
    s += t.man(t.GUEST, GL[0], GL[1], 1.5, { on: 1, off: '2@open', now: ['1@people'], wait: '@people' }) + tag(GL[0], GL[1], { on: 1, off: '2@open', now: [], wait: '@people' }) + t.man(t.COPY, GR[0], GR[1], 1.5, { on: 1, off: '2@open', now: ['1@people'], wait: '@people' }, { flip: 1 }) + tag(GR[0], GR[1], { on: 1, off: '2@open', now: [], wait: '@people' });
    s += [[HL[0] - 62, 226], [HR[0] - 62, 226]].map(function (q) { return t.cell(q[0], q[1], 124, 44, 'not there', { on: 2, off: '2@write', now: ['2@not'], wait: '@not' }, ''); }).join('');
    s += t.cell(LX + 16, N, LW - 32, 44, '77', { on: 2, off: '4@one', now: ['2@write'], wait: '@write' }, 'bad') + t.cell(LX + 16, N + 52, LW - 32, 44, '77', { on: 2, off: '4@one', now: ['2@write', '3@changed'], wait: L(2, '@write', 200) }, 'bad');
    s += t.man(t.GUEST, IL[0], IL[1], 1.5, { on: 2, now: [], wait: L(2, '@open', 300) }) + t.man(t.COPY, IR[0], IR[1], 1.5, { on: 2, off: '4@what', now: [], wait: L(2, '@open', 300) }, { flip: 1 }) + t.cell(545, 500, 190, 50, 'two inside', { on: 2, off: '4@what', now: ['2@door'], wait: '@door' }, 'bad');
    s += t.cell(270, 574, 740, 54, 'Between the look and the pen, the list changed', { on: 3, off: '4@what', now: ['3@between'], wait: '@between' }, 'bad');
    s += t.cell(LX + 16, N, LW - 32, 44, '77', { on: 4, now: ['4@number'], wait: '@one' }, 'ok') + t.cell(LX + 16, N + 52, LW - 32, 44, 'no place', { on: 4, now: ['4@pen'], wait: '@pen' }, 'off');
    s += t.man(t.COPY, GR[0], GR[1], 1.5, { on: 4, now: [], wait: '@what' }, { flip: 1 }) + tag(GR[0], GR[1], { on: 4, now: [], wait: '@what' }) + t.cell(270, 574, 740, 54, 'One line for each number: the second 77 finds no place', { on: 4, now: ['4@place'], wait: '@place' }, 'ok');
    return { s: s, dy: 0 };
  };

  S[5] = function () {
    var s = '', X = 80, w = 540, line = function (i, a, o) { return W.line(X + 16, 190 + i * 42, w - 32, a, o); }, X2 = 660, w2 = 540;
    s += W.paper(X, 104, w, 300, 'A message', NAVY, { on: 1, now: ['1@document'], wait: 0 }) + line(0, '{', { on: 1, now: [], wait: 0 }) + line(1, '  "uid": 77,', { on: 1, now: ['1@names'], wait: 200 }) + line(2, '  "amount": 450', { on: 1, now: ['1@amount', '2@cents'], wait: '@amount' }) + line(3, '  "risk": {"score": 91}', { on: 2, now: ['2@part', '3@new'], wait: '@adds' }) + line(4, '}', { on: 1, now: [], wait: 400 });
    s += t.cell(X2, 144, w2, 54, 'uid = the number of the message', { on: 1, off: '3@table', now: [], wait: '@names' }, '') + t.cell(X2, 212, w2, 54, '450 cents = €4.50', { on: 2, off: '3@table', now: ['2@cents'], wait: '@cents' }, 'blue');
    s += t.tab(X2, 104, w2, 'Fixed columns', [['uid', 24], ['amount', 160], ['risk', 330]], 1, { on: 3, off: '4@so', wait: '@table' }) + t.tr(X2, 104, w2, 0, [['77', 24], ['450', 160], ['?', 330]], { on: 3, off: '4@so', now: [], wait: '@columns' }, '') + t.cell(X2, 272, w2, 58, 'A change of the table for each new part', { on: 3, off: '4@so', now: ['3@change'], wait: '@change' }, 'bad');
    s += t.tab(X2, 104, w2, 'inbox', [['id', 24], ['body, of the type jsonb', 110]], 1, { on: 4, wait: '@stores' }) + t.tr(X2, 104, w2, 0, [['1', 24], ['the document, as it is', 110]], { on: 4, now: ['4@document'], wait: '@document' }, 'ok');
    s += t.duo(80, 452, 540, 'Document', 'Names with values', { on: 1, now: ['1@document'], wait: '@document' }, NAVY, { on: 1, wait: '@names' }) + t.duo(660, 452, 540, 'jsonb', 'The type of this column in PostgreSQL', { on: 4, now: ['4@jsonb'], wait: '@type' }, NAVY, { on: 4, wait: '@postgresql' });
    return { s: s, dy: 26 };
  };

  S[6] = function () {
    var s = '';
    s += t.plain(t.ter(80, 104, 1120, 4, 'Max’s SQL console', [['body ' + t.green('-&gt;') + ' \'risk\'', { on: 2, now: ['2@short'], wait: '@short' }], [' {"score": 91}', { on: 2, now: [], wait: '@risk' }], ['body -&gt; \'risk\' ' + t.green('-&gt;&gt;') + ' \'score\'', { on: 2, now: ['2@long'], wait: '@long' }], [' 91', { on: 2, now: ['2@text'], wait: '@value' }]], { on: 0 }));
    s += t.cell(80, 316, 200, 92, '“91”', { on: 3, now: ['3@ninety'], wait: '@text#2' }, '') + t.cell(296, 316, 128, 92, 'is larger', { on: 3, now: ['3@larger'], wait: '@larger' }, 'bad') + t.cell(440, 316, 180, 92, '“100”', { on: 3, now: ['3@hundred'], wait: '@hundred' }, '') + t.cell(80, 424, 540, 56, 'Text: 9 comes after 1', { on: 3, now: ['3@after'], wait: '@nine' }, 'bad');
    s += t.cell(660, 316, 200, 92, '91', { on: 4, now: ['4@number'], wait: '@number' }, 'blue') + t.cell(876, 316, 128, 92, 'is smaller', { on: 4, now: ['4@compare'], wait: '@compare' }, 'ok') + t.cell(1020, 316, 180, 92, '100', { on: 4, now: [], wait: L(4, '@number', 200) }, 'blue') + t.cell(660, 424, 540, 56, 'Number first, then compare', { on: 4, now: ['4@first'], wait: '@compare' }, 'ok');
    s += t.cell(80, 526, 1120, 54, 'The arrow takes one value out of the document', { on: 1, now: ['1@arrow'], wait: '@arrow' }, '');
    return { s: s, dy: 12 };
  };

  // step 7: 13,794 blocks = 760 points
  S[7] = function () {
    var s = '', z = 760 / 13794, X = 300;
    s += t.cell(80, 104, 540, 60, 'Which messages have "repeat": true?', { on: 1, now: ['1@marks'], wait: '@marks' }, 'blue') + t.cell(660, 104, 540, 60, 'The inbox: 1,000,000 documents', { on: 2, now: ['2@million'], wait: '@inbox' }, '');
    s += t.tx(80, 232, 'Without an index', { on: 2, now: [], wait: '@without' }, B) + t.cell(X, 196, 13794 * z, 56, '1,000,000 documents: 13,794 blocks read', { on: 2, now: ['2@each'], wait: '@opens' }, 'bad') + t.tx(80, 306, 'With the index', { on: 5, now: [], wait: '@now' }, B) + t.cell(X, 270, 507 * z, 56, '', { on: 5, now: ['5@five'], wait: '@opens' }, 'ok') + t.tx(X + 507 * z + 16, 306, '500 documents: 507 blocks read', { on: 5, now: [], wait: '@hundred' }, G);
    s += W.paper(80, 366, 540, 200, 'The end of a book', '#8793AC', { on: 3, now: ['3@book'], wait: '@index' }) + [['lock', '18, 45, 60', '@word'], ['log', '8, 40', L(3, '@word', 200)]].map(function (q, i) { return W.row(80, 458 + i * 52, 540, q[0], q[1], { on: 3, now: i ? [] : ['3@pages'], wait: q[2] }); }).join('');
    s += W.paper(660, 366, 540, 200, 'GIN index', NAVY, { on: 4, now: ['4@gin'], wait: '@index' }) + [['repeat: true', 'row 2,077, 4,077, ...', '@field'], ['another field', 'its own rows', L(4, '@field', 200)]].map(function (q, i) { return W.row(660, 458 + i * 52, 540, q[0], q[1], { on: 4, now: i ? [] : ['4@rows'], wait: q[2] }); }).join('');
    return { s: s, dy: 14 };
  };
})();
