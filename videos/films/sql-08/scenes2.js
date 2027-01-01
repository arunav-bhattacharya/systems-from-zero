/* Steps 11 to 16: the cost to skip, three measured pages, all pages together, the index, page 5,000 with a cursor, the price. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[11] = function () {
    var s = '', X = 260;
    s += t.cell(80, 112, 540, 60, 'All payments: 1,000,000 rows', { on: 1, now: ['1@list'], wait: '@list' }, '') + t.cell(660, 112, 540, 60, 'Page 5,000, 20 rows for each page', { on: 2, now: ['2@page'], wait: '@opens' }, 'blue');
    s += t.tx(80, 262, 'Rows read', { on: 2, now: [], wait: '@skip' }, B) + t.cell(X, 226, 800, 64, '99,980 rows to skip', { on: 2, now: ['2@hundred'], wait: '@skip' }, 'bad') + t.cell(X + 802, 226, 5, 64, '', { on: 2, now: [], wait: '@rows' }, 'ok') + t.tx(X + 820, 266, '20 rows', { on: 2, now: ['4@twenty'], wait: '@rows' }, G);
    s += t.line('M' + X + ',326 H' + (X + 796), { on: 3, wait: '@reads' }, '#B4553F', 4) + t.arrow('M' + (X + 700) + ',326 H' + (X + 796), X + 796, 326, 'r', { on: 3, wait: '@reads' }, '#B4553F') + [['read', '@reads', 300], ['count', '@counts', 560], ['throw away', '@throws', 800]].map(function (q) { return t.cell(q[2], 350, 200, 50, q[0], { on: 3, now: ['3' + q[1]], wait: q[1] }, q[0] === 'throw away' ? 'bad' : ''); }).join('');
    s += t.duo(80, 452, 540, 'Read: 100,000 rows', 'No jump over the first ones', { on: 4, now: ['4@reads'], wait: '@reads' }, RED, { on: 4, wait: '@hundred' }, R) + t.duo(660, 452, 540, 'Shown: 20 rows', 'The same as on page 1', { on: 4, now: ['4@show'], wait: '@show' }, GREEN, { on: 4, wait: '@twenty' });
    return { s: s, dy: 16 };
  };

  // steps 12 and 15 have one scale: 11 ms = 800 points
  var bar = function (y, name, ms, w, o, kind) { return t.tx(80, y + 36, name, { on: 1, now: [], wait: o.on === 1 ? o.wait : 0 }, B) + t.cell(300, y, Math.max(w, 4), 56, '', o, kind) + t.tx(300 + Math.max(w, 4) + 16, y + 36, ms, { on: o.on, now: [], wait: o.wait }, kind === 'bad' ? R : G); };
  S[12] = function () {
    var s = '';
    s += t.tx(1196, 128, 'each page: 20 rows', { on: 1, now: ['1@twenty'], wait: '@twenty' }, Object.assign({ a: 'end' }, B)) + t.tx(80, 128, 'Time of one page', { on: 1, now: ['1@three'], wait: 0 }, B);
    s += bar(154, 'Page 1', '0.04 ms', 3, { on: 2, now: ['2@milliseconds'], wait: '@takes' }, 'ok') + bar(230, 'Page 50', '0.2 ms', 15, { on: 3, now: ['3@two'], wait: '@takes' }, 'ok') + bar(306, 'Page 5,000', '11 ms', 780, { on: 4, now: ['4@eleven'], wait: '@eleven' }, 'bad');
    s += t.cell(300, 384, 780, 52, 'more than 200 times as long as page 1', { on: 4, now: [], wait: '@more' }, '');
    s += t.duo(80, 482, 540, 'One person', 'Still quick', { on: 5, now: ['5@person'], wait: '@person' }, GREEN, { on: 5, wait: '@quick' }) + t.duo(660, 482, 540, 'A program that reads all pages', 'It pays this price each time', { on: 5, now: ['5@program'], wait: '@program' }, RED, { on: 5, wait: '@pays' });
    return { s: s, dy: 8 };
  };

  // step 13: 10,000 rows = 800 points high bars as rows
  S[13] = function () {
    var s = '', X = 220, P = [[1, '20', '@one'], [2, '40', '@forty'], [3, '60', '@sixty']];
    s += t.tx(80, 128, 'Rows that the database reads', { on: 1, now: [], wait: 0 }, B) + t.cell(660, 108, 540, 60, 'A nightly program copies 500 pages', { on: 1, now: ['1@hundred'], wait: '@program' }, 'blue');
    P.forEach(function (p, i) { s += t.tx(80, 180 + i * 50, 'Page ' + p[0], { on: 2, now: [], wait: p[2] }, {}) + t.cell(X, 154 + i * 50, 2 + i * 1.7, 36, '', { on: 2, now: [], wait: p[2] }, 'ok') + t.tx(X + 40, 180 + i * 50, p[1], { on: 2, now: ['2' + p[2]], wait: p[2] }, B); });
    s += t.tx(80, 330, '...', { on: 3, now: [], wait: 0 }, { c: 'k' }) + t.tx(80, 380, 'Page 500', { on: 3, now: [], wait: '@page' }, {}) + t.cell(X, 354, 860, 36, '', { on: 3, now: ['3@ten'], wait: '@reads' }, 'bad') + t.tx(X + 874, 381, '10,000', { on: 3, now: [], wait: '@ten' }, B);
    s += t.duo(80, 440, 540, 'With OFFSET: 2,505,000 rows read', 'To show 10,000', { on: 4, now: ['4@million'], wait: '@together' }, RED, { on: 4, wait: '@show' }, R) + t.duo(660, 440, 540, 'With a cursor: 10,000 rows read', 'To show 10,000', { on: 5, now: ['5@cursor'], wait: '@cursor' }, GREEN, { on: 5, wait: '@same' }, G);
    return { s: s, dy: 20 };
  };

  S[14] = function () {
    var s = '', X = 660, n = function (x, y, w, a, o, kind) { return t.cell(x, y, w, 48, a, o, kind); };
    s += t.tx(80, 134, 'The index', { on: 1, now: ['1@index'], wait: '@index' }, B);
    s += n(480, 110, 320, '2025 | 2026', { on: 1, now: [], wait: '@index' }, '') + t.line('M560,158 L330,206 M720,158 L950,206', { on: 1, wait: '@sorted' }) + n(170, 206, 320, 'Jan ... Dec 2025', { on: 1, now: [], wait: '@sorted' }, '') + n(790, 206, 320, 'Jan | Feb | Mar 2026', { on: 1, now: [], wait: '@sorted' }, '');
    s += t.line('M870,254 L640,302', { on: 1, wait: '@quick' }) + ['20 Jan', '21 Jan', '22 Jan', '23 Jan'].map(function (q, i) { return n(560 + i * 162, 302, 150, q, { on: 1, now: [], wait: L(1, '@quick', 0) + i * 80 }, ''); }).join('');
    s += t.line('M720,162 L940,202 M880,258 L800,298', { on: 2, wait: '@goes' }, '#3F8F5F', 6) + n(722, 302, 150, '21 Jan', { on: 2, now: ['2@january', '4@value'], wait: '@january' }, 'ok');
    s += t.cell(830, 108, 370, 52, '“Row 100,000?” No entry', { on: 3, now: ['3@entry'], wait: '@entry' }, 'bad');
    s += t.duo(80, 408, 540, 'A position', 'No way down: start at the newest, count', { on: 3, now: ['3@positions'], wait: '@order' }, RED, { on: 3, wait: '@positions' }, R) + t.duo(660, 408, 540, 'A cursor is a value', 'One way down, then 20 rows', { on: 4, now: ['4@cursor'], wait: '@cursor' }, GREEN, { on: 4, wait: '@down' }, G);
    return { s: s, dy: 24 };
  };

  S[15] = function () {
    var s = '';
    s += t.tx(80, 128, 'Time of page 5,000', { on: 1, now: ['1@page'], wait: 0 }, B) + bar(152, 'OFFSET', '11 ms', 780, { on: 1, now: [], wait: '@thousand' }, 'bad') + bar(228, 'Cursor', '0.1 ms, 20 rows read', 7, { on: 2, now: ['2@milliseconds'], wait: '@takes' }, 'ok');
    s += t.cell(300, 318, 780, 52, 'Page 1, 2, 3 ... each page takes about the same time', { on: 3, now: ['3@each'], wait: '@page' }, 'ok');
    s += t.duo(80, 422, 540, 'The order of the list', 'paid_at, id', { on: 4, now: ['4@order'], wait: '@order' }, NAVY, { on: 4, wait: '@time' }) + t.duo(660, 422, 540, 'The index', 'paid_at, id', { on: 4, now: ['4@index'], wait: '@index' }, GREEN, { on: 4, wait: '@time' });
    return { s: s, dy: 24 };
  };

  S[16] = function () {
    var s = '';
    s += t.tx(80, 148, 'With a position', { on: 1, now: [], wait: 0 }, B) + ['1', '2', '3', '...', '312'].map(function (q, i) { return t.cell(300 + i * 124, 112, 110, 58, q, { on: 1, now: q === '312' ? ['1@twelve', '3@twelve'] : [], wait: i * 100 }, q === '312' ? 'blue' : ''); }).join('');
    s += t.tx(80, 238, 'With a cursor', { on: 1, now: [], wait: '@cursor' }, B) + t.cell(300, 202, 234, 58, 'back', { on: 2, now: ['2@back'], wait: '@back' }, 'ok') + t.cell(548, 202, 234, 58, 'more', { on: 2, now: ['2@on'], wait: '@on' }, 'ok') + t.cell(796, 202, 404, 58, 'no jump to page 312', { on: 1, now: ['1@jump'], wait: '@cannot' }, 'bad');
    s += t.duo(80, 320, 540, 'People scroll on', 'From the row that they see', { on: 3, now: ['3@scroll'], wait: '@scroll' }, NAVY, { on: 3, wait: '@scroll' }) + t.duo(660, 320, 540, 'Or they search', 'For a name or a month', { on: 3, now: ['3@search'], wait: '@search' }, NAVY, { on: 3, wait: '@search' });
    s += t.cell(80, 462, 540, 64, 'Search: doctor', { on: 4, now: ['4@search'], wait: '@search' }, '') + t.cell(660, 462, 540, 64, 'more', { on: 4, now: ['4@more'], wait: '@more' }, 'ok');
    return { s: s, dy: 24 };
  };
})();
