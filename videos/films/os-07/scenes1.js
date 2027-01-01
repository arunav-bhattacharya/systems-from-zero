/* Steps 2 to 9: the end of the log, the airline, the gate, the number, a promise of memory, fork, copy-on-write, the count. */
(function () {
  var k = KIT, S = k.S, t = k.tm, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var INSPECT = '$ docker inspect -f \'{{.State.ExitCode}} {{.State.OOMKilled}}\' photos';

  S[2] = function () {
    var s = '', X = 300;
    s += W.who('Zoe', 176, 290, 1.6, { on: 0, now: ['1@zoe'] });
    s += t.ter(X, 104, 900, 3, 'The end of the log', [['resizing photo 1692', { on: 1, now: ['2@number'], wait: '@last' }], ['resizing photo 1693', { on: 1, now: ['2@number'], wait: L(1, '@last', 150) }], ['resizing photo ' + t.red('(no number)'), { on: 1, now: ['1@line', '2@missing'], wait: L(1, '@last', 300) }]], { on: 1, wait: '@looks' });
    s += t.cell(X, 290, 440, 60, 'Memory for objects is full: an error', { on: 3, now: ['3@error'], wait: '@full' }, '') + t.cell(X + 460, 290, 440, 60, 'This log: no error', { on: 4, now: ['4@no'], wait: '@log' }, 'bad');
    s += t.duo(X, 400, 440, 'The test', '10 photos: ready', { on: 5, now: ['5@test'], wait: '@test' }, GREEN, { on: 5, wait: '@ten' }, G) + t.duo(X + 460, 400, 440, 'The night', '2,400 photos: gone', { on: 5, now: ['5@night'], wait: '@night' }, RED, { on: 5, wait: '@two' }, R);
    return { s: s, dy: 12 };
  };

  // the plane: 100 seats as 10 x 10 small squares
  var seats = function (x, y, full, o) { var q = '', i; for (i = 0; i < 100; i++) q += '<rect x="' + (x + 22 + (i % 20) * 27) + '" y="' + (y + 54 + Math.floor(i / 20) * 27 + (i >= 40 ? 20 : 0)) + '" width="21" height="21" rx="5" fill="' + (i < full ? '#8FA9D6' : '#fff') + '" stroke="#8FA9D6" stroke-width="1.6"/>'; return part(t.hl(x, y, 578, 226) + '<rect class="sheet" x="' + x + '" y="' + y + '" width="578" height="226" rx="14"/>' + text(x + 22, y + 36, 'The plane: 100 seats', B) + q, KP(o)); };
  S[3] = function () {
    var s = '';
    s += W.who('cu9', 166, 210, 1.3, { on: 1, now: ['1@airline'], wait: '@airline' }, { who: 'cu9' }, 'The airline') + t.cell(290, 150, 270, 64, '110 tickets', { on: 1, now: ['1@tickets', '3@ticket'], wait: '@tickets' }, 'blue');
    s += seats(622, 104, 0, { on: 1, off: 2, now: ['1@plane'], wait: '@plane' }) + seats(622, 104, 100, { on: 2, now: ['2@seat'], wait: 0 });
    s += t.cell(80, 370, 540, 60, '10 people do not come', { on: 2, now: ['2@ten'], wait: '@ten' }, '') + t.cell(660, 370, 540, 60, '100 people get a seat', { on: 2, now: ['2@seat'], wait: '@others' }, 'ok');
    s += t.duo(80, 474, 1120, 'A ticket is only a promise', 'At the sale, nobody sees a problem', { on: 3, now: ['3@promise'], wait: '@promise' }, NAVY, { on: 3, wait: '@sale' });
    return { s: s, dy: 8 };
  };
  S[4] = function () {
    var s = '', P = [['cu12', 0], ['cu7', 0], ['cu16', 1]];
    s += seats(622, 104, 100, { on: 1, now: ['2@plane'], wait: 0 }) + t.cell(80, 104, 500, 64, '110 people come', { on: 1, now: ['1@come'], wait: '@all' }, 'blue') + t.cell(80, 188, 500, 64, '10 too many', { on: 1, now: ['1@ten'], wait: '@ten' }, 'bad');
    s += t.tx(80, 300, 'The gate', { on: 1, now: [], wait: '@gate' }, B) + t.line('M80,552 H1200', { on: 1, wait: '@gate' });
    P.forEach(function (p, i) { var X = 180 + i * 230, big = p[1]; s += W.who(p[0], X, 436, 1.05, { on: 1, off: big ? '4@did' : undefined, now: big ? ['3@people'] : [], wait: L(1, '@stand', 0) + i * 130 }, { who: p[0] }, 0) + t.cell(X - 55, 490, 110, 44, big ? '40 kg' : ['8 kg', '12 kg'][i], { on: 3, now: big ? ['3@luggage'] : [], wait: L(3, '@luggage', -300) + i * 100 }, big ? 'bad' : ''); });
    s += W.who('cu16', 640, 436, 1.05, { on: 4, now: ['4@people'], wait: '@did' }, { who: 'cu16' }, 0);
    s += W.who('cu3', 1090, 436, 1.15, { on: 2, now: ['2@staff'], wait: '@staff' }, { who: 'cu3' }, 'The staff') + t.cell(770, 410, 210, 56, 'must stay', { on: 3, now: ['3@choose'], wait: '@most' }, 'bad');
    s += t.cell(80, 572, 1120, 52, 'The promise was too large', { on: 4, now: ['4@promise'], wait: '@promise' }, 'bad');
    return { s: s, dy: 0 };
  };

  S[5] = function () {
    var s = '', y = 116, op = function (x, c, o) { return t.tx(x, y + 44, c, Object.assign({ now: [] }, o), Object.assign({ a: 'middle' }, B)); };
    s += t.cell(80, y, 220, 68, '137', { on: 1, now: ['2@thirty'], wait: 0 }, 'bad') + op(335, '=', { on: 1, wait: '@status' }) + t.cell(370, y, 220, 68, '128', { on: 1, now: ['2@twenty'], wait: '@hundred' }, '') + op(625, '+', { on: 1, wait: '@plus' }) + t.cell(660, y, 220, 68, 'number of a signal', { on: 1, off: '2@nine', now: ['1@number'], wait: '@number' }, 'off') + t.cell(660, y, 220, 68, '9', { on: 2, now: ['2@nine', '3@nine'], wait: '@nine' }, 'bad') + t.sg(980, y + 34, 9, { on: 3, now: ['3@kill'], wait: '@kill' }) + t.tx(1056, y + 42, 'no defence', { on: 3, now: [], wait: '@stop' }, R);
    s += t.ter(80, 236, 1120, 2, 'Zoe’s terminal', [[INSPECT, { on: 4, now: ['4@docker'], wait: '@asks' }, 0, 0, 's5a', L(4, '@asks', 0), 34], [t.red('137 true'), { on: 5, now: ['5@true'], wait: '@says' }]], { on: 4, wait: 0 });
    s += t.cell(80, 384, 300, 60, '137: the status', { on: 5, now: [], wait: '@hundred' }, '') + t.cell(400, 384, 800, 60, 'true: OOM, out of memory', { on: 5, now: ['5@oom'], wait: '@oom' }, 'bad');
    s += t.duo(80, 490, 1120, 'The memory was full, and somebody sent a 9', 'Who was it?', { on: 6, now: ['6@memory'], wait: '@full' }, RED, { on: 6, wait: '@who' });
    return k.typed({ s: s, dy: 4, go: {} }, 6);
  };

  S[6] = function () {
    var s = '', X = 420, i;
    s += t.pr(80, 120, 290, '', 'A program', 'asks for memory', { on: 1, now: ['1@program', '3@program'], wait: 0 }, 'blue') + t.arrow('M382,162 H406', 406, 162, 'r', { on: 1, wait: '@addresses' });
    for (i = 0; i < 6; i++) s += t.pg(X + i * 132, 134, 'page ' + (i + 1), { on: 1, off: i === 1 ? '3@gets' : undefined, now: i === 0 ? ['2@piece'] : [], wait: L(1, '@addresses', 0) + i * 90 }, 'off', 120);
    s += t.pg(X + 132, 134, 'page 2', { on: 3, now: ['3@real'], wait: '@gets' }, 'ok', 120);
    s += t.tx(X + 220, 226, 'addresses, with no real memory', { on: 1, now: [], wait: '@behind' }, { c: 'k' }) + t.tx(1200 - 4, 226, 'each page: 4 KB', { on: 2, now: ['2@four'], wait: '@four' }, Object.assign({ a: 'end' }, B));
    s += t.pr(80, 280, 290, '', 'The kernel', 'owns all memory', { on: 4, now: ['4@kernel'], wait: '@kernel' }, 'ok') + t.arrow('M382,322 H610 V204', 610, 204, 'u', { on: 4, wait: '@gives' }, '#5C8A67') + t.tx(632, 330, 'gives a real page at the first touch', { on: 4, now: [], wait: '@gives' }, G);
    s += t.duo(80, 412, 540, 'Promised memory: 6 pages', 'The ticket', { on: 5, now: ['5@promised', '6@ticket'], wait: '@promised' }, NAVY, { on: 6, wait: '@ticket' }) + t.duo(660, 412, 540, 'Touched memory: 1 page', 'The person at the gate', { on: 5, now: ['5@touched', '6@person'], wait: '@touched' }, GREEN, { on: 6, wait: '@person' });
    return { s: s, dy: 20 };
  };

  // step 7: 200 ms = 800 points
  S[7] = function () {
    var s = '', X = 300, z = 4;
    s += t.pr(80, 116, 420, '', 'A program', '512 MB of memory', { on: 1, now: ['1@program', '2@program'], wait: '@program' }, 'blue') + t.arrow('M512,158 H686', 686, 158, 'r', { on: 1, wait: '@copy' }) + t.tx(600, 140, 'fork', { on: 1, now: ['1@fork', '4@fork'], wait: '@fork' }, Object.assign({ a: 'middle' }, B)) + t.pr(700, 116, 420, '', 'Its copy', '', { on: 1, off: 4, now: ['1@copy'], wait: '@copy' }, 'off') + t.pr(700, 116, 420, '', 'Its copy', 'can read all 512 MB', { on: 4, now: ['4@copy', '5@copy'], wait: 0 }, 'blue');
    s += t.tx(80, 302, 'Copy the memory', { on: 3, now: [], wait: 0 }, B) + t.cell(X, 268, 194 * z, 56, '194 ms', { on: 3, now: ['3@hundred'], wait: '@copy' }, 'bad') + t.tx(80, 378, 'fork', { on: 4, now: [], wait: '@fork' }, B) + t.cell(X, 344, 4 * z, 56, '', { on: 4, now: ['4@four'], wait: '@four' }, 'ok') + t.tx(X + 34, 380, '4 ms', { on: 4, now: ['4@four'], wait: '@four' }, G);
    s += t.duo(80, 462, 1120, 'The copy is ready after 4 ms', 'How is this possible?', { on: 5, now: ['5@possible'], wait: '@read' }, NAVY, { on: 5, wait: '@how' });
    return { s: s, dy: 14 };
  };

  S[8] = function () {
    var s = '', X = 290, i, x;
    s += t.pr(80, 104, 440, '', 'The program', 'reads', { on: 1, now: ['1@programs', '3@both'], wait: 0 }, 'blue') + t.pr(760, 104, 440, '', 'Its copy', 'reads', { on: 1, off: '4@writes', now: ['1@programs', '3@both'], wait: 150 }, 'blue') + t.pr(760, 104, 440, '', 'Its copy', 'writes into page 3', { on: 4, now: ['4@copy', '4@writes'], wait: '@writes' }, 'blue');
    for (i = 0; i < 5; i++) { x = X + i * 142; s += t.pg(x, 290, 'page ' + (i + 1), { on: 1, now: ['1@pages', '3@set'], wait: L(1, '@same', 0) + i * 80 }, 'ok', 130) + t.cell(x, 354, 130, 44, 'ask first', { on: 2, off: i === 2 ? '4@copies' : undefined, now: ['2@note'], wait: L(2, '@note', 0) + i * 80 }, ''); }
    s += t.line('M300,200 V244 H980 V200 M' + [0, 1, 2, 3, 4].map(function (i) { return (X + 65 + i * 142) + ',244 V280'; }).join(' M'), { on: 1, wait: '@look' });
    s += t.pg(1050, 290, 'page 3', { on: 4, now: ['4@one', '5@changed'], wait: '@copies' }, 'blue', 150) + t.arrow('M1125,200 V276', 1125, 276, 'd', { on: 4, wait: '@copies' }) + t.tx(1125, 384, 'its own', { on: 4, now: [], wait: '@copies' }, Object.assign({ a: 'middle' }, B));
    s += t.duo(80, 466, 1120, 'Copy-on-write', 'Only a changed page is there two times', { on: 5, now: ['5@called'], wait: '@changed' }, NAVY, { on: 5, wait: '@only' });
    return { s: s, dy: 12 };
  };

  // step 9: 1,024 MB = 880 points, so 512 = 440, 128 = 110
  S[9] = function () {
    var s = '', X = 300, z = 880 / 1024, row = function (y, n, on, w) { return t.tx(80, y + 36, n, { on: on, now: [], wait: w }, B); };
    s += row(112, 'After fork', 1, 0) + t.cell(X, 112, 512 * z, 56, '512 MB shared', { on: 1, now: ['1@shared'], wait: '@all' }, 'ok');
    s += row(192, 'After the writes', 2, 0) + t.cell(X, 192, 384 * z, 56, '384 shared', { on: 2, now: [], wait: '@writes' }, 'ok') + t.cell(X + 384 * z, 192, 128 * z, 56, '128', { on: 2, now: [], wait: '@writes' }, 'blue') + t.cell(X + 512 * z, 192, 128 * z, 56, '128', { on: 2, now: ['2@own'], wait: '@hundred' }, 'q');
    s += t.tx(X + 512 * z - 8, 282, 'only the program’s', { on: 2, now: [], wait: '@writes' }, { a: 'end', c: 'k' }) + t.tx(X + 512 * z + 8, 282, 'only the copy’s', { on: 2, now: [], wait: '@hundred' }, { c: 'k' });
    s += t.line('M' + X + ',300 V318 H' + (X + 640 * z) + ' V300', { on: 3, wait: '@six' }) + t.tx(X + 320 * z, 350, '640 MB for both together', { on: 3, now: ['3@forty'], wait: '@forty' }, Object.assign({ a: 'middle' }, G));
    s += row(376, 'Two full copies', 3, '@not') + t.cell(X, 376, 1024 * z, 56, '1,024 MB', { on: 3, now: ['4@all'], wait: '@not' }, 'off');
    s += t.duo(80, 484, 1120, 'The promise is 1,024 MB', 'If one of them writes into each page, both together need it all', { on: 4, now: ['4@promise'], wait: '@promise' }, RED, { on: 4, wait: '@writes' });
    return { s: s, dy: 6 };
  };
})();
