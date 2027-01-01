/* Steps 16 to 21: MERGE with three changes, MERGE with two workers, both ways on one line of time, when looking first is enough, dos and don'ts, the coffee again. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[16] = function () {
    var s = '', w = 390, X2 = 810, c = [['shop', 24], ['total', 270]], r = function (x, i, a, b, o, kind) { return t.tr(x, 104, w, i, [[a, 24], [b, 270]], o, kind); }, act = function (i, a, o, kind) { return t.cell(490, 188 + i * 52, 300, 46, a, o, kind); };
    s += t.tab(80, 104, w, 'Sales of the day', c, 4, { on: 1, wait: '@another' }) + t.tab(X2, 104, w, 'Table of the totals', c, 4, { on: 1, wait: '@table' });
    s += r(80, 0, 'Blue Cafe', '1,350', { on: 1, now: [], wait: '@total' }) + r(80, 1, 'Corner Bikes', '7,000', { on: 1, now: ['2@new'], wait: L(1, '@total', 120) }) + r(80, 2, 'no Old Shop', '–', { on: 2, now: [], wait: '@sales' }, 'off') + r(80, 3, 'Book Corner', '1,200', { on: 1, now: [], wait: L(1, '@total', 240) });
    s += r(X2, 0, 'Blue Cafe', '450', { on: 1, off: '4@statement', now: ['2@old'], wait: '@total' }) + r(X2, 1, 'not there', '–', { on: 2, off: '4@statement', now: ['2@new'], wait: '@new' }, 'off') + r(X2, 2, 'Old Shop', '300', { on: 1, off: '4@statement', now: ['2@sales'], wait: L(1, '@total', 120) }) + r(X2, 3, 'Book Corner', '1,200', { on: 1, now: ['5@right'], wait: L(1, '@total', 240) });
    s += act(0, 'update', { on: 3, now: ['3@update'], wait: '@update' }, 'blue') + act(1, 'insert', { on: 3, now: ['3@insert'], wait: '@insert' }, 'blue') + act(2, 'delete', { on: 3, now: ['3@delete'], wait: '@delete' }, 'blue') + act(3, 'no change', { on: 5, now: ['5@stays'], wait: '@stays' }, '');
    s += r(X2, 0, 'Blue Cafe', '1,350', { on: 4, now: [], wait: '@statement' }, 'ok') + r(X2, 1, 'Corner Bikes', '7,000', { on: 4, now: [], wait: L(4, '@statement', 150) }, 'ok') + r(X2, 2, 'Old Shop, gone', '', { on: 4, now: [], wait: L(4, '@statement', 300) }, 'off');
    s += t.ter(80, 428, 1120, 4, 'The job of the night', [[t.green('MERGE') + ' INTO totals t USING (SELECT shop, sum(amount) ...) s ON t.shop = s.shop', { on: 4, now: ['4@merge'], wait: '@merge' }], ['WHEN MATCHED ... UPDATE   WHEN NOT MATCHED ... INSERT', { on: 4, now: ['4@rule'], wait: L(4, '@merge', 120) }], ['WHEN NOT MATCHED BY SOURCE THEN DELETE', { on: 4, now: ['4@case'], wait: L(4, '@merge', 240) }], [' ' + t.green('MERGE 3'), { on: 4, now: ['4@statement'], wait: '@statement' }]], { on: 4, wait: 0 });
    return { s: s, dy: -6 };
  };

  S[17] = function () {
    var s = '';
    s += t.ter(80, 176, 540, 2, 'Worker 1', [['MERGE INTO messages ... 77', { on: 1, now: ['1@workers'], wait: '@tries' }], [' ' + t.green('MERGE 1'), { on: 2, now: ['2@insert'], wait: '@insert' }]], { on: 1, wait: '@max' }) + t.ter(660, 176, 540, 2, 'Worker 2', [['MERGE INTO messages ... 77', { on: 1, now: ['1@workers'], wait: L(1, '@tries', 250) }], [' ' + t.red('ERROR:  duplicate key value ...'), { on: 2, now: ['2@error'], wait: '@error' }, 1]], { on: 1, wait: L(1, '@max', 200) });
    s += t.cell(80, 106, 540, 54, 'sees: 77 is new', { on: 2, now: ['2@new'], wait: '@new' }, 'blue') + t.cell(660, 106, 540, 54, 'sees: 77 is new', { on: 2, now: ['2@new'], wait: L(2, '@new', 150) }, 'blue');
    s += t.duo(80, 336, 540, 'MERGE', 'For one job that works alone', { on: 3, now: ['3@merge'], wait: '@merge' }, NAVY, { on: 3, wait: '@alone' }) + t.duo(660, 336, 540, 'ON CONFLICT', 'For messages at the same moment', { on: 4, now: ['4@conflict'], wait: '@messages' }, GREEN, { on: 4, wait: '@moment' });
    s += t.cell(80, 462, 540, 62, 'The totals of the night', { on: 3, now: ['3@job'], wait: '@job' }, '') + t.cell(660, 462, 540, 62, 'The coffee of Daniel', { on: 4, now: [], wait: '@conflict' }, 'ok');
    return { s: s, dy: 24 };
  };

  S[18] = function () {
    var s = '', c = function (x, y, w, a, o, kind) { return t.cell(x, y, w, 48, a, o, kind); }, lane = function (y, n, o) { return t.tx(216, y + 32, 'Worker ' + n, Object.assign({ now: [] }, o), { c: 'k' }) + t.line('M330,' + (y + 24) + ' H960', Object.assign({ now: [] }, o), '#D3DBE8', 2.4); };
    s += t.tx(80, 176, 'Before', { on: 1, now: ['2@before'], wait: '@both' }, B) + lane(112, 1, { on: 1, wait: '@both' }) + lane(168, 2, { on: 1, wait: '@both' }) + t.tx(80, 366, 'After', { on: 1, now: ['3@after'], wait: '@ways' }, B) + lane(302, 1, { on: 1, wait: '@ways' }) + lane(358, 2, { on: 1, wait: '@ways' });
    s += c(330, 112, 130, 'look', { on: 2, now: [], wait: '@look' }, 'blue') + c(410, 168, 130, 'look', { on: 2, now: [], wait: '@look#2' }, 'blue') + c(650, 112, 130, 'write', { on: 2, now: [], wait: '@write' }, 'blue') + c(730, 168, 130, 'write', { on: 2, now: [], wait: '@write#2' }, 'bad') + t.cell(980, 128, 220, 72, 'two rows', { on: 2, now: ['2@rows'], wait: '@rows' }, 'bad');
    s += c(330, 302, 440, 'writes', { on: 3, now: ['3@writes'], wait: '@writes' }, 'ok') + c(490, 358, 280, 'waits', { on: 3, now: ['3@waits'], wait: '@waits' }, 'q') + c(782, 358, 130, '0 rows', { on: 3, now: ['3@zero'], wait: '@zero' }, 'ok') + t.cell(980, 318, 220, 72, 'one row', { on: 3, now: [], wait: L(3, '@zero', 300) }, 'ok');
    s += t.duo(80, 470, 540, 'The same work', 'A look, and a row', { on: 4, now: ['4@same'], wait: '@same' }, NAVY, { on: 4, wait: '@same' }) + t.duo(660, 470, 540, 'A new place for the decision', 'The database', { on: 4, now: ['4@decision'], wait: '@place' }, GREEN, { on: 4, wait: '@database' }, G);
    return { s: s, dy: 14 };
  };

  S[19] = function () {
    var s = '', y = function (i) { return 110 + i * 150; }, RR = [['Only one worker writes', 'To look first is enough', 1, '@worker', '@enough', ''], ['A hint in a form: “this name is taken”', 'Good, and the rule stays', 2, '@hint', '@stay', ''], ['Money, orders, tickets', 'One step, in the database', 3, '@money', '@decide', 'ok']];
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 126) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="126" rx="12"/>' + text(154, y(i) + 72, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 63, i + 1, { on: r[2], wait: 0 }) + t.cell(780, y(i) + 33, 396, 60, r[1], { on: r[2], now: [r[2] + r[4]], wait: r[4] }, r[5]); });
    return { s: s, dy: 20 };
  };

  S[20] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Take a number from the sender', 'Then you know a copy', 1, '@number', '@copy'], ['Make the number unique in the table', 'Only the database sees all workers', 2, '@unique', '@database'], ['Look at the number of changed rows', 'Zero: a copy, or too late', 3, '@look', '@zero']]);
    col(652, 'Do not', 0, 4, [['Look first, and then write', 'Another worker can write between', 4, '@look', '@another'], ['Let a late message turn a status back', 'Messages come in the wrong order', 5, '@late', '@wrong'], ['Compare numbers as text', 'As text, 9 is larger than 70', 6, '@compare', '@nine']]);
    return { s: s, dy: 2 };
  };

  S[21] = function () {
    var s = '', Q = 300;
    s += W.who('Daniel', 170, 226, 1.5, { on: 0, now: ['1@daniel'] });
    s += t.msg(Q, 120, '450', { on: 1, now: ['1@message'], wait: '@message' }, '') + t.msg(Q, 196, '450', { on: 1, now: ['1@message'], wait: '@two' }, '') + t.arrow('M502,149 H540', 540, 149, 'r', { on: 1, wait: '@message' }) + t.arrow('M502,225 H540', 540, 225, 'r', { on: 1, wait: '@two' }) + t.cell(552, 120, 260, 58, '1 row', { on: 1, now: [], wait: L(1, '@message', 300) }, 'ok') + t.cell(552, 196, 260, 58, '0 rows', { on: 1, now: [], wait: L(1, '@two', 300) }, 'q') + t.arrow('M824,187 H862', 862, 187, 'r', { on: 1, wait: '@app' }) + t.cell(874, 152, 326, 72, 'One payment: €4.50', { on: 1, now: ['1@one'], wait: '@app' }, 'ok');
    s += part(label(0, 336, 'Your turn', null, { left: 80 }), { on: 2, now: ['2@turn'], wait: '@turn' }) + t.cell(80, 368, 1120, 64, 'Search your code: a find, and then a save', { on: 2, now: ['2@search'], wait: '@search' }, 'blue');
    s += t.duo(80, 474, 1120, 'Which rule stops the second one?', 'Open the table, and look for a unique rule', { on: 3, now: ['3@rule'], wait: '@which' }, NAVY, { on: 3, wait: '@stops' });
    return { s: s, dy: 14 };
  };
})();
