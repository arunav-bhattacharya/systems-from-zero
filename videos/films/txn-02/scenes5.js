/* Steps 25 to 28: when you need no cure, dos and don'ts, the other wrong numbers, and the greenhouse again. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, Q = t.Q, SZ = t.S, SM = t.SM, GR = { s: 'font-size:20.5px;fill:#4A5670' };

  S[25] = function () {
    var s = '', box = function (x, y, n, title, o, now) { return t.sheet(x, y, 550, y > 300 ? 286 : 228, Object.assign({}, o, { now: now })) + t.num(x + 36, y + 36, n, t.now0(o)) + t.tx(x + 68, y + 45, title, o, SZ(24)); };
    s += box(80, 104, 1, 'only one program writes', O(1, 0), []) + p(t.pg(150, 212, 2.3), O(1, '@program')) + t.arrow('M200,212 H300', 310, 212, 'r', O(1, '@writes')) + t.cell(326, 184, 150, 56, 'one row', O(1, '@writes'), 'rose', SZ(23, 'rose')) + t.cell(104, 268, 502, 46, 'nobody comes between', O(1, '@nobody', 0, ['1@between']), 'ok', SZ(23, 'ok'));
    s += box(650, 104, 2, 'not made from the old value', O(2, 0), []) + p('<g class="own" transform="translate(712 220)"><path d="M-26,-14 H22 L18,30 H-22 Z" fill="#8FA3C4" stroke="#4C628C" stroke-width="2" stroke-linejoin="round"/><path d="M20,22 L70,-26 M60,-32 L78,-16" fill="none" stroke="#4C628C" stroke-width="6" stroke-linecap="round"/><path d="M-22,-16 C-20,-46 16,-46 18,-16" fill="none" stroke="#4C628C" stroke-width="5"/></g>', O(2, '@watered')) + t.cell(830, 176, 346, 64, 'last watered: 9:00', O(2, '@nine', 0, ['2@nine']), 'blue', SZ(25)) + t.cell(674, 268, 502, 46, 'a new time does not need the old one', O(2, '@old'), 'ok', SZ(23, 'ok'));
    k.dir = ''; s += box(80, 350, 3, 'a counter of views', O(3, 0), []) + t.cell(104, 412, 502, 42, 'one lost view harms nobody', O(3, '@harms', 0, ['3@harms']), '', SZ(23));
    s += [['the program calculates', 'lost 950', '1.0 s', '@but', ''], ['views = views + 1', 'lost 0', '1.0 s', '@plus', 'ok']].map(function (q, i) { var y = 466 + i * 52, o = O(3, q[3]); return t.cell(104, y, 270, 44, q[0], o, i ? 'blue' : '', SZ(21)) + t.cell(384, y, 118, 44, q[1], O(3, q[3]), q[4], SZ(21, q[4])) + t.cell(512, y, 94, 44, q[2], O(3, i ? '@costs' : q[3], 0, i ? ['3@nothing'] : []), '', SZ(21)); }).join('');
    s += t.cell(104, 578, 502, 44, 'plus one costs nothing more', O(3, '@costs'), '', SZ(23));
    s += box(650, 350, 4, '', O(4, 0), []) + t.tx(718, 395, 'no number at all', O(4, 0, 7), SZ(24)) + t.tx(718, 395, 'so Greenleaf keeps both', O(7, '@so'), SZ(24)) + t.cell(674, 412, 243, 46, 'came in: + 10', O(4, '@came', '7@so', ['4@came']), 'rose', SZ(22, 'rose')) + t.cell(933, 412, 243, 46, 'sold: - 3, - 2', O(4, '@takes', '7@so', ['4@sale']), 'rose', SZ(22, 'rose'));
    s += [['10 sales', '0.05 ms', '@ten', 5, 'ok', 20], ['100,000 sales', '6 ms', '@six', 6, 'warn', 250]].map(function (q, i) { var y = 474 + i * 54; return t.cell(674, y, 243, 46, q[0], O(q[3], i ? '@one' : '@sales', 7), '', SZ(22)) + t.cell(933, y, 243, 46, q[1], O(q[3], q[2], 7, [q[3] + q[2]]), q[4], SZ(22, q[4])); }).join('') + t.cell(674, 584, 502, 42, 'about 200 times longer than 0.03 ms', O(6, '@longer', 7), 'warn', SZ(22, 'warn'));
    s += t.cell(674, 424, 243, 180, 'the sales', O(7, '@sales', 0, ['7@sales']), 'rose', SZ(25, 'rose')) + t.two(933, 424, 243, 180, 'the number', 'a quick look', O(7, '@number', 0, ['7@quick']), 'rose', [25, 21]);
    return { s: s, dy: 0 };
  };

  S[26] = function () {
    var s = '', col = function (x, name, good, b, rows) {
      var c = good ? ['#E3EFE3', '#4C7A57'] : ['#F6E9E3', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), { on: b, now: [] });
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: '@because' })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Let the database calculate', 'It takes the newest number', 1, '@let'], ['Look at how many rows were changed', 'Zero is no error', 2, '@look'], ['Repair each program that writes it', 'One old program is enough to break it', 3, '@repair']]);
    col(652, 'Do not', 0, 4, [['Hold a lock while a person thinks', 'All others wait', 4, '@hold'], ['Trust a test with one seller', 'This fault needs two', 5, '@trust'], ['Lock two rows in different orders', 'Each one can wait for the other', 6, '@lock']]);
    return { s: s, dy: 2 };
  };

  S[27] = function () {
    var s = '', i, left = function (o) { return t.tx(604, 180, 'left', o, SZ(24)); };
    s += t.face(124, 190, .84, 'Olivia', O(0, 0)) + t.tx(172, 162, 'Olivia', O(0, 0), { s: 'font-size:24px;font-weight:650' }) + t.card(O(0, 0, 0, ['3@row'])) + t.nr(8, O(0, 0, '4@sells', ['3@eight'])) + t.nr(7, O(4, '@sells', '5@three')) + t.nr(4, O(5, '@three', '6@row')) + t.nr(3, O(6, '@row')) + left(O(0, 0));
    s += t.cell(850, 126, 350, 60, 'the new server is live', O(1, '@live', 0, ['1@live']), 'ok', SZ(24, 'ok'));
    // the list of the rose
    s += t.sheet(80, 236, 550, 400, O(2, 0)) + p(k.known('table', 114, 266, 34) + text(140, 275, 'the list of the rose', B), O(2, 0));
    var ro = function (i, a, v, o, now, kind) { var y = 294 + i * 50, c = t.C[kind || 'rose']; return part(t.hl(96, y, 518, 42) + t.box(96, y, 518, 42, kind || 'rose', 6) + text(114, y + 29, a, { s: 'font-size:22.5px;font-weight:650;fill:' + c[2] }) + text(596, y + 29, v, { a: 'end', s: 'font-size:23px;font-weight:700;fill:' + c[2] }), KP(Object.assign(o, { now: now || [] }))); };
    s += ro(0, 'came in', '+ 10', O(2, '@came'), ['2@came', '3@ten']) + ro(1, 'sold by Oskar', '- 3', O(2, '@sold'), ['2@sold', '3@sold']) + ro(2, 'sold by Mila', '- 2', O(2, L(2, '@sold', 150)), ['2@sold', '3@sold']) + ro(3, 'a sale at this moment', '- 1', O(4, '@sells'), ['5@sale']) + ro(4, 'a broken pot', '- 1', O(6, '@row'), ['6@row']);
    s += t.cell(96, 556, 518, 62, 'the sum', O(2, '@must', '3@five'), 'blue', SZ(28));
    var sm = function (v, o, now) { return t.cell(96, 556, 518, 62, 'the sum: ' + v, Object.assign(o, { now: now || [] }), 'blue', SZ(28)); };
    s += sm('10 - 5 = 5', O(3, '@five', '4@sells'), ['3@right']) + sm('5 - 1 = 4', O(4, '@sells', '6@row'), ['5@counts']) + sm('4 - 1 = 3', O(6, '@row'), ['6@sum']);
    // old numbers
    s += t.sheet(650, 236, 550, 130, O(1, '@old', 4)) + t.cell(674, 248, 502, 46, 'the old wrong numbers are still there', O(1, '@old', 4), '', SZ(23)) + t.cell(674, 306, 502, 48, 'the sum must be the number', O(2, '@must', 4, ['2@number']), 'blue', SZ(24)) + t.cell(650, 384, 265, 70, 'right: 5', O(3, '@right', 4, ['3@right']), 'ok', SZ(26, 'ok')) + t.cell(935, 384, 265, 70, 'the row: 8', O(3, '@eight', 4, ['3@eight']), '', SZ(26));
    // the repair
    s += t.cell(650, 236, 550, 54, 'write 5? no: a sale can come now', O(4, 0, 0, ['4@no']), 'warn', SZ(23, 'warn')) + p(t.roseG(696, 372, .72) + text(740, 352, 'a sale at this moment: 8 - 1 = 7', SZ(23)), O(4, '@sells', 6)) + t.strip(650, 392, 550, 'UPDATE plants SET n = n - 3 WHERE id = 7;', O(5, '@writes'), ['5@minus']) + t.cell(650, 458, 550, 54, '7 - 3 = 4, and the sum says 4', O(5, '@then', 6, ['5@counts']), 'ok', SZ(24, 'ok'));
    s += t.sheet(650, 530, 550, 106, O(6, 0)) + t.face(700, 628, .94, t.OSKAR, O(6, '@oskar', 0, ['6@counts'])) + p([0, 1, 2].map(function (i) { return t.roseG(790 + i * 62, 622, .8); }).join(''), O(6, '@real')) + p(t.roseG(1010, 622, .8, 'broken'), O(6, '@broken')) + t.tx(1052, 592, 'a broken', O(6, '@broken'), SZ(22)) + t.tx(1052, 620, 'pot', O(6, '@broken'), SZ(22)) + t.cell(650, 458, 550, 54, 'number 3, and sum 3', O(6, '@sum', 0, ['6@sum']), 'ok', SZ(24, 'ok')) + t.cell(650, 306, 550, 68, 'the count by hand is a row too', O(6, '@too'), 'blue', SZ(24));
    s += t.wrong(O(3, '@eight', '4@sells'));
    return { s: s, dy: 0 };
  };

  // the greenhouse of the opening again, calm
  S[28] = function () {
    var s = '', x = 80, y = 104, w = 400, h = 262, z = .78, i;
    s += part('<defs><clipPath id="ev28"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16"/></clipPath></defs><g clip-path="url(#ev28)"><image href="' + k.ink.src('cu11-greenhouse-1') + '" x="' + (x - 4) + '" y="' + (y - 22) + '" width="' + 1280 * z + '" height="' + 720 * z + '"/></g><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16" fill="none" stroke="#B9C6DC" stroke-width="1.600"/>', KP(O(0, 0)));
    // his phone
    s += t.sheet(500, 104, 320, 262, O(0, 0, 0, ['3@app'])) + t.tx(524, 144, 'Greenleaf', O(0, 0), SZ(24)) + t.tx(524, 176, 'rose', O(0, 0), GR);
    [['0', O(0, 0, '1@ten')], ['10', O(1, '@ten', '1@three')], ['7', O(1, '@three', '2@two')], ['5', O(2, '@two')]].forEach(function (q, i) { s += t.cell(520, 192, 280, 76, q[0] + ' left', Object.assign(q[1], { now: i === 3 ? ['3@five'] : i === 1 ? ['1@ten'] : [] }), '', { nf: 1, s: 'font-size:38px;font-weight:700;fill:#1F2A44' }); });
    s += t.cell(520, 284, 134, 60, 'Oskar: 3', O(1, '@three', 0, []), 'c1', SZ(21.5, 'c1')) + t.cell(666, 284, 134, 60, 'Mila: 2', O(2, '@two', 0, []), 'c2', SZ(21.5, 'c2'));
    // the board
    var bt = function (v, yy, z2, c, o) { return p('<text class="own" x="1020" y="' + yy + '" text-anchor="middle" style="font-size:' + z2 + 'px;font-weight:700;fill:' + c + '">' + v + '</text>', o); };
    s += p('<g class="own"><rect x="840" y="104" width="360" height="262" rx="9" fill="#E4D5BF" stroke="#24345A" stroke-width="1.800"/><rect x="852" y="116" width="336" height="238" rx="4" fill="#2F4A42" stroke="#24345A" stroke-width="1.400"/></g>', O(0, 0)) + bt('10', 166, 44, '#fff', O(1, '@ten')) + bt('- 3', 216, 40, '#DCE7FA', O(1, '@three')) + bt('- 2', 262, 40, '#F0DFC2', O(2, '@two')) + p('<path class="own" d="M970,278 H1070" stroke="#8FB0A6" stroke-width="2.600" stroke-linecap="round"/>', O(3, 0)) + part(t.hl(980, 288, 80, 58) + '<rect class="own" x="980" y="288" width="80" height="58" rx="9" fill="#CFE8DF" stroke="#2F7D55" stroke-width="2.200"/><text class="own" x="1020" y="333" text-anchor="middle" style="font-size:44px;font-weight:700;fill:#1F5F40">5</text>', KP(O(3, '@five', 0, ['3@five'])));
    // the plants on the table
    s += t.sheet(80, 384, 1120, 250, O(0, 0, 4)) + p(t.tableG(130, 560, 1020, 52), O(0, 0, 4)) + t.tx(640, 428, 'the greenhouse: no rose is left', O(0, 0, '1@ten'), SM(25)) + t.tx(640, 428, 'the greenhouse: 10 plants', O(1, '@ten', '1@three'), SM(25)) + t.tx(640, 428, 'the greenhouse: 7 plants', O(1, '@three', '2@two'), SM(25)) + t.tx(640, 428, 'the greenhouse: 5 plants', O(2, '@two', 4), SM(25));
    for (i = 0; i < 10; i++) s += p(t.roseG(190 + i * 100, 560, 1.05), O(1, '@ten', i < 5 ? 4 : i < 7 ? '2@two' : '1@three'));
    // your turn
    s += t.cell(80, 384, 400, 64, 'Your turn', O(4, 0, 0, ['4@turn']), 'blue', { nf: 1, s: 'font-size:30px;font-weight:650' }) + t.sheet(80, 464, 400, 172, O(4, '@look', 0, ['4@code'])) + [['get the number', '@loads'], ['change it', '@changes'], ['save it', '@saves']].map(function (q, i) { return t.cell(104, 480 + i * 50, 270, 42, q[0], O(4, q[1], 0, ['4' + q[1]]), 'warn', SZ(23, 'warn')); }).join('') + p(t.lensG(424, 544, 1.5), O(4, '@look'));
    s += t.cell(500, 384, 700, 64, 'two people at once? plus or minus into the UPDATE', O(5, 0, 0, ['5@minus']), 'blue', SZ(24));
    k.dir = ''; s += t.conAt(500, 464, 700, 0, 2, 'a command that loses nothing', [[['UPDATE plants SET n = n - 3', '  WHERE id = 7 AND n &gt;= 3;'], O(5, '@put', 0, ['5@update']) ]], O(5, '@can'), 24) + t.cell(500, 586, 340, 50, '1 row: done', O(6, '@one', 0, ['6@one']), 'ok', SZ(23, 'ok')) + t.cell(860, 586, 340, 50, '0 rows: not enough', O(6, '@zero', 0, ['6@zero']), 'warn', SZ(23, 'warn'));
    return { s: s, dy: 0 };
  };
})();
