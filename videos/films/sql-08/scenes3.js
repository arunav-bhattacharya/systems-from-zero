/* Steps 17 to 22: three rows for each shop, the right index, count or remember, when counting is fine, dos and don'ts, the proof. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[17] = function () {
    var s = '', side = function (x, a, o) { return part(t.hl(x, 184, 540, 300) + '<rect class="sheet" x="' + x + '" y="184" width="540" height="300" rx="14"/>' + text(x + 24, 224, a, B), KP(o)); };
    s += t.cell(80, 104, 540, 56, 'Wish: the 3 largest of each shop', { on: 1, now: ['1@three'], wait: '@three' }, 'blue') + t.cell(660, 104, 540, 56, '2,500 shops', { on: 2, now: ['2@shops'], wait: '@shops' }, '');
    s += side(80, 'One way', { on: 2, now: [], wait: '@way' }) + [['read 1,000,000 rows', '@read', 244], ['sort them', '@sort', 320], ['keep 3 for each shop', '@keep', 396]].map(function (q) { return t.cell(104, q[2], 492, 60, q[0], { on: 2, now: ['2' + q[1]], wait: q[1] }, q[1] === '@read' ? 'bad' : ''); }).join('');
    s += side(660, 'The second way', { on: 3, now: [], wait: '@way' }) + [0, 1, 2].map(function (i) { var w = i === 0 ? '@shop' : i === 1 ? '@next' : L(3, '@next', 500), y = 244 + i * 76; return t.cell(684, y, 170, 60, 'shop ' + (i + 1), { on: 3, now: i < 2 ? ['3' + w] : [], wait: w }, 'blue') + t.arrow('M866,' + (y + 30) + ' h34', 900, y + 30, 'r', { on: 3, wait: i ? w : '@index' }) + [0, 1, 2].map(function (j) { return t.cell(912 + j * 90, y, 82, 60, '' + (j + 1), { on: 3, now: [], wait: i ? w : L(3, '@three', 0) + j * 100 }, 'ok'); }).join(''); }).join('');
    s += t.duo(80, 522, 540, 'LATERAL', 'Ask the small question again for each shop', { on: 4, now: ['4@lateral'], wait: '@word' }, NAVY, { on: 4, wait: '@ask' }) + t.duo(660, 522, 540, 'The index', 'shop_id, amount', { on: 5, now: ['5@index'], wait: '@index' }, GREEN, { on: 5, wait: '@shop' });
    return { s: s, dy: -6 };
  };

  // step 18: 610 ms = 760 points
  S[18] = function () {
    var s = '', z = 760 / 610, X = 330;
    s += t.tx(80, 128, 'The three largest of 2,500 shops', { on: 1, now: [], wait: 0 }, B);
    s += t.tx(80, 190, 'Read and sort all', { on: 1, now: [], wait: '@sort' }, {}) + t.cell(X, 154, 610 * z, 56, '610 ms', { on: 1, now: ['1@six'], wait: '@six' }, '') + t.tx(80, 266, 'LATERAL, index', { on: 2, now: [], wait: '@small' }, {}) + t.cell(X, 230, 18 * z, 56, '', { on: 2, now: ['2@eighteen'], wait: '@eighteen' }, 'ok') + t.tx(X + 18 * z + 16, 266, '18 ms', { on: 2, now: [], wait: '@eighteen' }, G);
    s += t.tx(80, 342, 'LATERAL, no index', { on: 3, now: [], wait: '@no' }, {}) + t.cell(X, 306, 28 * z, 56, '', { on: 3, off: '4@seconds', now: ['3@eight'], wait: '@table' }, 'bad') + t.tx(X + 28 * z + 16, 342, '28 ms for one shop: the whole table', { on: 3, off: '4@seconds', now: [], wait: '@twenty' }, R) + t.cell(X, 306, 870, 56, '2,500 x 28 ms = 70 seconds', { on: 4, now: ['4@seconds'], wait: '@seconds' }, 'bad') + part('<path d="M1122,372 L1140,296 M1138,372 L1156,296" stroke="#fff" stroke-width="6" fill="none"/><path d="M1117,372 L1135,296 M1143,372 L1161,296" stroke="#CF8F7C" stroke-width="2" fill="none"/>', { on: 4, cls: 'keep', wait: '@seconds' });
    s += t.duo(80, 430, 1120, 'First look if the index is there', 'With no index, to read and sort all is better', { on: 4, now: ['4@look'], wait: '@first' }, NAVY, { on: 4, wait: '@index' });
    return { s: s, dy: 24 };
  };

  S[19] = function () {
    var s = '', col = function (x, name, good, rows) {
      var c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="112" width="548" height="330" rx="14"/><path d="M' + x + ',168 V126 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V168 Z" fill="' + c[0] + '"/>' + text(x + 24, 149, name, { s: 'font-weight:650;fill:' + c[1] }), { on: good ? 4 : 1, cls: 'keep', wait: 0 });
      rows.forEach(function (r, i) { s += t.cell(x + 20, 190 + i * 80, 508, 62, r[0], { on: r[1], now: [r[1] + r[2]], wait: r[2] }, r[3]); });
    };
    col(80, 'Count: OFFSET', 0, [['a row is lost, or comes two times', 2, '@lost', 'bad'], ['each later page is slower', 3, '@slower', 'bad'], ['a jump to page 312 is possible', 5, '@each', '']]);
    col(652, 'Remember: a cursor', 1, [['each row that stays comes one time', 4, '@one', 'ok'], ['each page takes about the same time', 5, '@same', 'ok'], ['only back and more', 5, '@each', '']]);
    return { s: s, dy: 40 };
  };

  S[20] = function () {
    var s = '', y = function (i) { return 110 + i * 150; }, RR = [['A short list that nobody changes', 'OFFSET is right', 1, '@short', '@right', ''], ['The first pages, when a lost row does no harm', 'OFFSET is fine', 2, '@first', '@harm', ''], ['Money, a copy of all data, a list that grows', 'use a cursor', 3, '@money', '@cursor', 'ok']];
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 126) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="126" rx="12"/>' + text(154, y(i) + 72, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 63, i + 1, { on: r[2], wait: 0 }) + t.cell(880, y(i) + 33, 296, 60, r[1], { on: r[2], wait: r[4] }, r[5]); });
    return { s: s, dy: 20 };
  };

  S[21] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Sort by the time and the number', 'Each row has one clear place', 1, '@sort', '@place'], ['Send the last row with the question', 'Its values do not move', 2, '@send', '@values'], ['Make an index in the order of the list', 'Each page is one short way', 3, '@make', '@short']]);
    col(652, 'Do not', 0, 4, [['Count rows in a list that changes', 'You can lose one with no error', 4, '@count', '@lose'], ['Compare only the time', 'Two rows can have the same second', 5, '@compare', '@two'], ['Test with a list that stands still', 'There, both ways look right', 6, '@test', '@both']]);
    return { s: s, dy: 2 };
  };

  S[22] = function () {
    var s = '', Q = 300;
    s += W.who('cu18', 170, 226, 1.5, { on: 0, now: ['1@miriam'] }, { who: 'cu18' }, 'Miriam');
    s += t.cell(Q, 140, 200, 72, 'Hotel, gone', { on: 1, now: ['1@hotel'], wait: '@cancels' }, 'off') + t.arrow('M508,176 H534', 534, 176, 'r', { on: 1, wait: '@opens' }) + t.cell(546, 140, 330, 72, 'Page 2', { on: 1, off: '2@first', now: ['1@page'], wait: '@opens' }, 'blue') + t.cell(546, 140, 330, 72, 'Page 2: Doctor, 40 euros', { on: 2, now: ['2@doctor'], wait: '@first' }, 'ok') + t.arrow('M884,176 H910', 910, 176, 'r', { on: 2, wait: '@reception' }) + t.cell(922, 140, 278, 72, 'The proof is there', { on: 2, now: ['2@proof'], wait: '@reception' }, 'ok');
    s += part(label(0, 336, 'Your turn', null, { left: 80 }), { on: 3, now: ['3@turn'], wait: '@turn' }) + t.cell(80, 368, 1120, 64, 'Search for OFFSET in a program of your own', { on: 3, now: ['3@search'], wait: '@search' }, 'blue');
    s += t.duo(80, 474, 540, 'Can this list move?', 'Then a row can be lost', { on: 4, now: ['4@move'], wait: '@can' }, NAVY, { on: 4, wait: '@move' }) + t.duo(660, 474, 540, 'How slow is its last page?', 'Open it, and look at the time', { on: 4, now: ['4@last'], wait: '@how' }, NAVY, { on: 4, wait: '@last' });
    return { s: s, dy: 14 };
  };
})();
