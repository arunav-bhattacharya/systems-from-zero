/* Steps 24 to 28: the table of six faults, the map, the morning after, dos and don'ts, and the hall of the opening again. */
(function () {
  var k = KIT, S = k.S, t = k.tl, W = k.work, part = k.part, text = k.text, L = t.L, KP = W.KP, B = t.B, O = k.O3, p = t.p, C = t.C, KEY = '2026-11-1500';
  S[24] = function () {
    var s = '', X = [80, 508, 884], Wd = [412, 360, 238], H = 48, y = function (i) { return 138 + i * 60; };
    s += ['what goes wrong', 'what stops it', 'where'].map(function (q, i) { return t.tx(X[i] + (i ? 12 : 56), 124, q, t.now0(O(0, 0)), { s: 'font-size:22px;font-weight:650;fill:#4A5670' }); }).join('');
    s += [0, 1, 2, 3, 4, 5].map(function (i) { return p('<path class="own" d="M80,' + (y(i) + H + 5) + ' H1122" stroke="#DCE4F0" stroke-width="1.600"/>', O(0, 0)); }).join('');
    [['it dies, and the lock stays', 'a limit, in the same command', 'Redis', 1, '@dies', '@limit'], ['it deletes the lock of another', 'a mark, and one script', 'Redis', 2, '@deletes', '@mark'], ['the job is longer than the limit', 'a helper', 'the server', 3, '@longer', '@helper'], ['the server stops, and wakes up', 'a number', 'the database', 4, '@stops', '@number'], ['the lock itself gets lost', 'a unique rule', 'the database', 5, '@lost', '@unique'], ['a crash before or after the letter', 'the word open, and a key', 'database, printer', 6, '@crash', '@word']].forEach(function (q, i) {
      s += t.num(X[0] + 17, y(i) + 25, i + 1, t.now0(O(q[3], q[4]))) + t.cell(X[0] + 44, y(i), Wd[0] - 44, H, q[0], O(q[3], q[4], 0, [q[3] + q[4]]), 'bad', t.S(21.5, 'bad')) + t.cell(X[1], y(i), Wd[1], H, q[1], O(q[3], q[5], 0, [q[3] + q[5]]), 'ok', t.S(22, 'ok')) + (i < 5 ? t.cell(X[2], y(i), Wd[2], H, q[2], O(q[3], q[5]), '', t.S(22)) : t.two(X[2], y(i), Wd[2], H + 4, 'the database, and', 'the print company', O(q[3], q[5]), '', [20, 20])); });
    var br = function (a, b, o) { return p('<path class="own" d="M1132,' + a + ' h12 V' + b + ' h-12" fill="none" stroke="#3F7BD8" stroke-width="3.400" stroke-linecap="round" stroke-linejoin="round"/>', o); }, v = function (cy, a, o) { return p('<g transform="translate(1176 ' + cy + ') rotate(-90)">' + text(0, 7, a, { a: 'middle', s: 'font-size:22px;font-weight:650;fill:#1D3566' }) + '</g>', o); };
    s += br(y(0) + 4, y(2) + H - 4, O(7, 0)) + br(y(3) + 4, y(5) + H - 4, O(7, 0));
    s += [['saves', 1, 18], ['work', 1, 42], ['stays', 4, 18], ['right', 4, 42]].map(function (q) { return t.tx(1148, y(q[1]) + q[2], q[0], O(7, 0), { s: 'font-size:20px;font-weight:650;fill:#1D3566' }); }).join('');
    s += t.sheet(80, 512, 548, 124, O(7, 0, 0, ['7@lock'])) + t.tx(104, 552, 'double work is cheap, and harms nobody?', O(7, '@double'), { s: 'font-size:22.5px;font-weight:650' }) + t.cell(104, 570, 500, 50, 'no lock', O(7, '@cheap', 0, ['7@harms']), 'ok', t.S(24, 'ok'));
    s += t.sheet(652, 512, 548, 124, O(8, 0, 0, ['8@table'])) + t.tx(676, 552, 'can a table check the rule?', O(8, '@table'), { s: 'font-size:22.5px;font-weight:650' }) + t.cell(676, 570, 500, 50, 'begin with the rule', O(8, '@begin', 0, ['8@begin']), 'ok', t.S(24, 'ok'));
    return t.end(s, 8, []);
  };

  S[25] = function () {
    var s = '', g = t.GY, D = t.spin('dl25', [[3, '@job', 0, 1, 1000]]), M = t.movers('a25'); k.dir = '';
    // the same places as before: Redis above, the database at its right, the servers in a row
    var W2 = 'width="880"';
    s += part(t.hl(80, 98, 720, 94) + t.redisG().replace('x="320"', 'x="80"').replace('width="480"', 'width="720"').replace(/354/g, '114'), KP(O(0, 0, 0, ['4@lock']))) + p('<g transform="translate(-236 0)">' + t.box(396, 107, 394, 76, 'off', 10) + t.nobodyG() + '</g>', O(0, 0, '1@gets'));
    s += part('<g transform="translate(-236 0)">' + t.hl(396, 107, 394, 76) + t.entG(2, '9c22', { sub: '30 s again and again' }) + '</g>', KP(O(1, '@gets', 0, ['1@lock', '1@keeps'])));
    s += p(t.box(566, 107, 224, 76, 'blue', 10) + text(582, 138, 'number:invoices', { s: 'font-size:20.5px;font-weight:650' }), O(0, 0)) + t.seq([[0, 0, '33'], [1, '@gets', '34', '', ['1@number']]], function (v, o) { return t.tx(678, 174, v, o, { a: 'middle', s: 'font-size:27px;font-weight:700' }); });
    s += part(t.hl(820, 98, 380, 206) + '<rect class="sheet" x="820" y="98" width="380" height="206" rx="14"/>' + k.known('postgres', 848, 124, 34) + text(874, 131, 'database', { s: 'font-size:21.5px;font-weight:650' }), KP(O(0, 0, 0, ['2@database', '4@database'])));
    s += t.cell(834, 148, 352, 38, 'the job: up to 2,300', O(0, 0), '', t.S(20.5)) + t.cell(834, 194, 352, 38, 'number 33', O(0, 0, '1@number'), 's1', t.S(20.5, 's1')) + t.cell(834, 194, 352, 38, 'number 34', O(1, '@number', 0, ['2@old']), 's2', t.S(20.5, 's2')) + t.cell(834, 250, 352, 42, 'invoices: one for each month', O(0, 0, 0, ['2@invoice']), 'blue', t.S(20.5, 'blue'));
    var Y = 336; [1, 2, 3].forEach(function (i) { s += i === 2 ? t.srvP(2, 'ask', 'timer: 2 o’clock', O(0, 0, '1@gets'), Y) + t.srvP(2, 'work', 'at work, with its helper', O(1, '@gets', 0, ['1@server', '1@helper']), Y) : t.srvP(i, 'ask', i === 1 ? 'the old holder' : 'timer: 2 o’clock', O(0, 0, i === 1 ? '2@refuses' : 0), Y); });
    s += t.srvP(1, 'late', 'comes back with 33', O(2, '@refuses'), Y) + p('<g transform="translate(0 ' + (Y - t.SY) + ')">' + t.nrG(1, '33') + '</g>', O(0, 0)) + p('<g transform="translate(0 ' + (Y - t.SY) + ')">' + t.nrG(2, '34') + t.holdG(2, '9c22') + t.helpG(2) + '</g>', O(1, '@gets'));
    // the ways
    s += t.arrow('M560,330 V206', 560, 198, 'u', O(1, '@gets', '2@refuses'), '#8A6A38') + t.arrow('M720,330 C720,290 750,270 806,262', 812, 261, 'r', O(1, '@number'), '#8A6A38');
    s += p('<path class="own" d="M260,330 C260,250 560,230 760,222" fill="none" stroke="#B4553F" stroke-width="3.400" stroke-linecap="round" stroke-dasharray="3 9"/>' + t.crossG(786, 220, 15), O(2, '@refuses', 0, ['2@old'])) + t.tx(330, 292, 'UPDATE 0', O(2, '@old'), { s: 'font-size:21px;font-weight:650;fill:#8E4636' });
    // the print company and the small job
    s += part(t.hl(460, 470, 740, 98) + '<rect class="sheet" x="460" y="470" width="740" height="98" rx="14"/>' + t.printerG(496, 510, .9) + text(530, 510, 'print company', { s: 'font-size:22.5px;font-weight:650' }) + text(530, 542, 'its list of keys', { s: 'font-size:21px;font-weight:600;fill:#4A5670' }), KP(O(3, '@letter', 0, ['3@letter', '4@keys']))) + t.key(1060, 519, KEY, O(3, '@key', 0, ['3@key', '4@keys']), 'blue', 214) + t.arrow('M640,416 V456', 640, 464, 'd', O(3, '@goes'), '#8A6A38');
    s += t.sheet(80, 470, 360, 98, O(3, '@small', 0, ['3@job'])) + t.dial('dl25', 126, 524, 28, O(3, '@job')) + t.tx(172, 512, 'a small job', O(3, '@small'), { s: 'font-size:22.5px;font-weight:650' }) + t.tx(172, 542, 'what is still open?', O(3, '@looks'), { s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    s += t.cell(80, 588, 548, 50, 'the lock saves work', O(4, '@saves', 0, ['4@work']), 'blue', t.S(25, 'blue')) + t.cell(652, 588, 548, 50, 'database and keys: it stays right', O(4, '@database', 0, ['4@right']), 'ok', t.S(25, 'ok'));
    return t.end(s, 4, [M.go, D]);
  };

  // two invoices of one customer
  S[26] = function () {
    var s = '', IX = [20, 124, 250, 356, 456], X = 620, WW = 580, Q = function (q) { return t.sqlG(q.replace('<>', '&lt;&gt;')); }, R = ['CREATE UNIQUE INDEX one_invoice', 'ON invoices (customer, month)', "WHERE state <> 'cancelled';"].map(Q); k.dir = '';
    var row = function (i, v, o, kind) { var y = 176 + i * 44, c = C[kind || '']; return p(t.hl(X + 10, y, WW - 20, 38) + t.box(X + 10, y, WW - 20, 38, kind || '', 7) + v.map(function (q, j) { return text(X + IX[j], y + 26.5, q, { s: 'font-size:21px;font-weight:650;fill:' + c[2] }); }).join(''), o); };
    s += part(t.hl(X, 98, WW, 264) + '<rect class="sheet" x="' + X + '" y="98" width="' + WW + '" height="264" rx="14"/>' + k.known('table', X + 30, 126, 32) + text(X + 54, 134, 'invoices of November', { s: 'font-size:22.5px;font-weight:650' }) + ['invoice', 'customer', 'amount', 'paid', 'state'].map(function (q, i) { return text(X + IX[i], 166, q, { s: 'font-size:20px;font-weight:600;fill:#4A5670' }); }).join(''), KP(O(0, 0, 0, ['2@table'])));
    var A = ['1500', '1500', '310', 'yes', 'sent'], Bb = ['5500', '1500', '310', 'no', 'sent'], D = ['2600', '2600', '180', 'yes', 'sent'], E = ['6600', '2600', '180', 'yes', 'sent'];
    s += row(0, A, O(0, 0, '4@keeps', ['2@two'])) + row(0, A, O(4, '@keeps', 0, ['4@keeps', '6@counts']), 'ok') + row(1, Bb, O(0, 0, '3@cancelled', ['2@two'])) + row(1, Bb.slice(0, 4).concat(['cancelled']), O(3, '@cancelled', 0, ['3@cancelled']), 'q') + row(2, D, O(0, 0, 0)) + row(3, E, O(0, 0, '3@cancelled')) + row(3, E.slice(0, 4).concat(['cancelled']), O(3, '@cancelled', 0, []), 'q');
    // the rule: first no, later yes
    s += t.ter(80, 98, 520, 4, 'a copy of the real database', [[R[0], O(1, '@rule')], [R[1], O(1, '@rule+120')], [R[2], O(1, '@rule+240', 0, ['3@rule'])], ['<tspan fill="#FFA79C">ERROR:  could not create unique index</tspan>', O(1, '@no', 0, ['1@no'])]], O(1, '@double', '6@now'), 29);
    s += t.cell(80, 294, 520, 68, 'two for each customer: the rule cannot go in', O(2, '@two', '3@deletes', ['2@two']), 'bad', t.S(22, 'bad')) + t.cell(80, 294, 520, 68, 'he deletes nothing', O(3, '@deletes', '6@now', ['3@nothing']), '', t.S(25));
    // three groups
    [['none paid', '1,360', '@one', 4], ['one paid', '2,500', '@paid', 4], ['both paid', '140', '@hundred', 5]].forEach(function (q, i) { var x = 80 + i * 380; s += p(t.hl(x, 380, 360, 64) + t.box(x, 380, 360, 64, i === 2 ? 'blue' : '', 10) + text(x + 20, 420, q[0], { s: 'font-size:23px;font-weight:650' }) + text(x + 340, 422, q[1], { a: 'end', s: 'font-size:29px;font-weight:700' }), O(q[3], q[2], 0, [q[3] + q[2]])); });
    s += W.who('cu9', 118, 528, .72, O(4, '@keeps', 6), { who: 'cu9' }, 0) + t.tx(166, 500, 'Paula: 1500 is paid, so it stays', O(4, '@keeps', 6), { s: 'font-size:22.5px;font-weight:650' }) + t.tx(166, 530, '5500 is cancelled', O(4, '@keeps', 6), { s: 'font-size:21px;font-weight:600;fill:#4A5670' });
    s += t.sheet(650, 462, 550, 82, O(5, '@get', 0, ['5@back'])) + t.key(754, 503, 'back-6600', O(5, '@key', 0, ['5@key']), 'blue', 160) + t.tx(852, 511, '180 dollars back', O(5, '@payment'), { s: 'font-size:23px;font-weight:650' }) + t.tx(1182, 511, '140 times', O(5, '@payment'), { a: 'end', s: 'font-size:21.5px;font-weight:600;fill:#4A5670' });
    s += t.ter(80, 560, 550, 1, 'the repair, the first run, shortened', [['UPDATE 4000', O(3, '@cancelled', '5@payment', ['3@cancelled'])], ['UPDATE 4000      INSERT 0 140', O(5, '@payment', 0, ['5@payment']), 0, 0]], O(3, '@one'), 22) + t.ter(650, 560, 550, 1, 'the second run: nothing two times', [['UPDATE 0      INSERT 0 0', O(5, '@too', 0, ['5@too'])]], O(5, '@has'), 22);
    // the message, and the rule goes in
    s += p(t.hl(80, 462, 550, 82) + '<g class="own"><rect x="80" y="462" width="550" height="82" rx="8" fill="#fff" stroke="#4C628C" stroke-width="1.800"/></g>' + t.letG(118, 503, 1.9) + text(158, 496, 'Invoice 1500 counts.', { s: 'font-size:23px;font-weight:650' }) + text(158, 528, 'Invoice 5500 is cancelled.', { s: 'font-size:22px;font-weight:600;fill:#4A5670' }), O(6, '@message', 0, ['6@message', '6@number']));
    s += t.ter(80, 98, 520, 4, 'a copy of the real database', [[R[0], O(6, '@now')], [R[1], O(6, '@now')], [R[2], O(6, '@now')], [t.green('CREATE INDEX'), O(6, '@goes', 0, ['6@goes'])]], O(6, '@now'), 29) + t.cell(80, 294, 520, 68, 'the rule is in', O(6, '@goes', 0, ['6@in']), 'ok', t.S(26, 'ok'));
    return t.end(s, 6, []);
  };

  S[27] = function () {
    var s = '', col = function (x, name, good, b, rows) {
      var c = good ? ['#E3EFE3', '#4C7A57'] : ['#F6E9E3', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), { on: b, now: [] });
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 64, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 108, r[1], { c: 'k' }), KP({ on: r[2], wait: '@because' })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Lock and limit in one command', 'A crash can come between', 1, '@put'], ['Write a random mark into the lock', 'Only this says whose lock it is', 2, '@write'], ['Let the database check what is true', 'A server can stop at any moment', 3, '@let']]);
    col(652, 'Do not', 0, 4, [['Trust an old limit', 'Jobs get longer', 4, '@trust'], ['Delete a lock with another mark', 'It belongs to another server', 5, '@delete'], ['Protect money only with a lock', 'Each lock can fail', 6, '@protect']]);
    return { s: s, dy: 2 };
  };

  S[28] = function () {
    var s = '', x = 80, y = 98, w = 440, h = 300, z = .62; k.dir = '';
    s += part('<defs><clipPath id="ev28"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16"/></clipPath></defs><g clip-path="url(#ev28)"><image href="' + k.ink.src('cu9-hall-1') + '" x="' + (x - 340) + '" y="' + (y - 8) + '" width="' + 1280 * z + '" height="' + 720 * z + '"/></g><rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="16" fill="none" stroke="#B9C6DC" stroke-width="1.600"/>', KP(O(0, 0)));
    s += t.cell(96, 350, 90, 36, 'Paula', O(0, 0), '', t.S(21.5));
    // the one letter
    s += p(t.hl(540, 98, 290, 300) + '<g class="own"><path d="M540,98 h264 l26,26 v274 h-290 Z" fill="#fff" stroke="#4C628C" stroke-width="1.800" stroke-linejoin="round"/><path d="M804,98 v26 h26 Z" fill="#DCE7FA" stroke="#4C628C" stroke-width="1.500" stroke-linejoin="round"/><path d="M564,214 h242 M564,352 h150" stroke="#C3CCDA" stroke-width="4" stroke-linecap="round"/></g>' + text(564, 142, 'Fernpay', { s: 'font-size:22px;font-weight:600;fill:#4A5670' }) + text(564, 186, 'Invoice, December', { s: 'font-size:25px;font-weight:650' }) + text(564, 284, '325 dollars', { s: 'font-size:38px;font-weight:700' }) + text(564, 326, 'number 9620', { s: 'font-size:21px;font-weight:600;fill:#4A5670' }), O(1, '@letter', 0, ['1@invoice'])).replace(/<text[^>]*>number 9620<\/text>/, '');
    s += t.cell(560, 340, 250, 42, 'one letter', O(1, '@letter', 0, []), 'ok', t.S(23, 'ok'));
    // behind the scene: the room again, with its door
    var q = t.talk(1016, 262, .78), T = [q.at(-66, 62), q.at(-50, 20), q.at(-64, -42)];
    s += q.room(O(3, 0)) + q.wall(t.drawn(2), O(3, '@went')) + ['Leo', 'Emma', 'Daniel'].map(function (n, i) { return q.fig(T[i], { who: n, nr: i === 1 ? 3 : 1 }, O(3, '@went')); }).join('') + q.front('shut', O(3, 0, '3@database'), 1) + q.front('red', O(3, '@database'), 1) + q.fig(q.at(70, 20), { who: 'Nina', nr: 1 }, O(3, '@back')) + t.cell(1064, 368, 136, 36, 'highest: 42', O(3, '@database'), 'blue', t.S(20.5, 'blue'));
    // the log of this night
    s += t.ter(80, 418, 640, 4, 'the real servers, log of this night, shortened', [['server one: has the lock, number 41', O(2, '@server')], ['server one: no line for 60 seconds', O(2, '@stopped', 0, ['2@minute'])], ['server two: has the lock, number 42', O(3, '@server', 0, ['3@two'])], ['server one: UPDATE 0, stops', O(3, '@update', 0, ['3@update'])]], O(2, 0, 5), 29);
    s += t.two(740, 418, 460, 82, '4,100 customers', 'this night', O(4, '@customers', 5, ['4@customers']), '', [27, 21]) + t.two(740, 516, 460, 80, '4,100 letters', 'one for each', O(4, '@four#2', 5, []), 'ok', [27, 21]);
    s += t.cell(80, 418, 260, 84, 'Your turn', O(5, 0, 0, ['5@turn']), 'blue', { nf: 1, s: 'font-size:29px;font-weight:650' }) + t.cell(360, 418, 400, 84, 'a lock in your code', O(5, '@lock', 0, ['5@code']), '', t.S(25)) + t.cell(780, 418, 420, 84, 'what if two have it?', O(5, '@what', 0, ['5@two']), 'blue', t.S(25, 'blue'));
    s += t.cell(80, 520, 420, 116, 'double money?', O(6, '@double', 0, ['6@money']), '', t.S(29)) + W.ide(520, 520, 680, 120, 'your database', O(6, '@write', 0, []), '') + W.src(532, 590, 656, 1, '<tspan fill="#7A7E85">-- what must be true?</tspan>', O(6, '@write', 0, ['6@true']), '') + W.src(532, 619, 656, 2, '<tspan fill="#CF8E6D">CREATE UNIQUE INDEX</tspan> ...', O(6, '@put', 0, ['6@rule']), '');
    return t.end(s, 6, []);
  };
})();
