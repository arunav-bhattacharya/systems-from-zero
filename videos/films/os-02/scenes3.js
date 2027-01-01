/* Steps 17 to 24: one word, a plan for the end, less than a second, other programs, second by second, when it is important, dos and don'ts, the next release. */
(function () {
  var k = KIT, S = k.S, t = k.to, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[17] = function () {
    var s = '', Y = 272;
    s += t.ter(80, 104, 1120, 3, 'start.sh', [['echo "start.sh is number $$"', { on: 1, now: [], wait: 0 }], [t.green('exec') + ' java os/src/demo/java/sfz/os/l02/demo/Snapbook.java', { on: 1, now: ['1@exec'], wait: '@exec' }], ['# no line after exec: the shell does not come back', { on: 2, now: [], wait: '@itself' }]], { on: 1, wait: 0 }).replace('>zsh</text>', '>sh</text>');
    s += t.pr(80, Y, 380, 1, 'the shell', 'makes no copy', { on: 2, off: '3@program', now: ['2@shell'], wait: '@shell' }, 'ok') + t.pr(80, Y, 380, 1, 'the shell is gone', '', { on: 3, now: ['4@gone'], wait: '@program' }, 'off') + t.arrow('M472,' + (Y + 42) + ' H628', 628, Y + 42, 'r', { on: 2, wait: '@loads' }) + t.tx(550, Y + 22, 'loads Java', { on: 2, now: [], wait: '@loads' }, Object.assign({ a: 'middle' }, B)) + t.pr(640, Y, 380, 1, 'Java, the shop', 'the same number', { on: 2, now: ['3@number', '3@java', '5@shop'], wait: '@java' }, 'blue');
    s += t.ter(80, 384, 1120, 2, 'Inside the container', [['    PID    PPID CMD', { on: 4, now: [], wait: '@list' }], ['      ' + t.green('1') + '       0 java .../Snapbook.java', { on: 4, now: ['4@java'], wait: '@number' }]], { on: 4, wait: 0 });
    s += t.sign('docker', 140, 556, 60, 'Docker', { on: 5, now: [], wait: 0 }) + t.arrow('M190,556 H428', 428, 556, 'r', { on: 5, wait: '@message' }, '#5C8A67') + t.sg(312, 556, 15, { on: 5, now: ['5@message'], wait: '@message' }) + t.cell(440, 526, 420, 60, 'The shop hears it', { on: 5, now: ['5@shop'], wait: '@shop' }, 'ok');
    return { s: s, dy: 0 };
  };

  S[18] = function () {
    var s = '', Y = 228;
    s += t.pr(80, 110, 340, 1, 'No plan', '', { on: 1, now: ['1@plan'], wait: '@no' }, '') + t.cell(436, 124, 250, 56, '0.14 s, status 143', { on: 2, now: ['2@tenth'], wait: '@tenth' }, '') + t.ord(700, 130, function (i) { return { on: 2, now: ['2@orders'], wait: L(2, '@orders', 0) + i * 100 }; }, 'off', 158) + t.tx(1196, 206, 'gone', { on: 2, now: [], wait: '@gone' }, Object.assign({ a: 'end' }, R));
    s += W.term(80, Y, 1120, 62 + 5 * 29, 'A shutdown hook', { on: 3, wait: '@piece' }).replace('>zsh</text>', '>Java</text>') + ['Runtime.getRuntime().addShutdownHook(new Thread(() -> {', '    System.out.println("please stop: no new orders");', '    for (int order : open) {', '        ' + t.green('save(order);') + '        // 200 ms', '    }}));'].map(function (r, i) { return W.cmd(92, Y + 66 + i * 29, 1096, r, { on: 3, now: i === 0 ? ['3@hook'] : i === 1 ? ['4@no'] : i === 3 ? ['4@saves'] : [], wait: L(3, '@code', 0) + i * 120 }); }).join('');
    s += t.tx(80, 490, 'With the plan', { on: 5, now: [], wait: 0 }, B) + [0, 1, 2].map(function (i) { return t.cell(290 + i * 152, 458, 146, 54, '200 ms', { on: 5, now: ['5@hundred'], wait: L(5, '@three', 0) + i * 160 }, 'ok'); }).join('') + t.line('M290,526 H1050 M1050,518 v16', { on: 5, wait: '@three' }) + t.tx(1050, 560, '1 second', { on: 5, now: [], wait: '@second' }, { a: 'middle', c: 'k' }) + t.tx(760, 492, '0.6 seconds are enough', { on: 5, now: ['5@enough'], wait: '@less' }, G);
    return { s: s, dy: 10 };
  };

  // step 19: 10.15 s = 760 points
  S[19] = function () {
    var s = '', z = 760 / 10.15;
    s += t.ter(80, 104, 1120, 6, 'Grace’s terminal', [['$ time docker stop -t 10 snapbook', { on: 1, now: ['1@stops'], wait: '@stops' }], [t.green('0.73 seconds'), { on: 2, now: ['2@seven'], wait: '@zero' }], ['$ docker logs snapbook', { on: 3, now: [], wait: 0 }], ['order 1041 ' + t.green('saved') + '   order 1042 ' + t.green('saved') + '   order 1043 ' + t.green('saved'), { on: 3, now: ['3@three'], wait: '@three' }], ['$ docker inspect -f \'{{.State.ExitCode}}\' snapbook', { on: 4, now: [], wait: 0 }], [t.green('143'), { on: 4, now: ['4@status'], wait: '@hundred' }]], { on: 1, wait: 0 });
    s += t.tx(80, 398, 'Before', { on: 2, now: [], wait: '@ten' }, B) + t.cell(240, 366, 760, 52, '', { on: 2, now: [], wait: '@ten' }, 'bad') + t.tx(1016, 400, '10.15 s', { on: 2, now: [], wait: '@ten' }, R) + t.tx(80, 462, 'After', { on: 2, now: [], wait: '@zero' }, B) + t.cell(240, 430, .73 * z, 52, '', { on: 2, now: ['2@seven'], wait: '@zero' }, 'ok') + t.tx(240 + .73 * z + 16, 464, '0.73 s', { on: 2, now: [], wait: '@zero' }, G);
    s += t.duo(80, 512, 540, 'exec', 'The shop hears the message', { on: 1, now: ['1@parts'], wait: '@both' }, GREEN, { on: 1, wait: '@both' }) + t.duo(660, 512, 540, 'The hook', 'The shop saves its open orders', { on: 1, now: ['1@parts'], wait: L(1, '@parts', 0) }, GREEN, { on: 1, wait: L(1, '@parts', 200) });
    return { s: s, dy: 2 };
  };

  S[20] = function () {
    var s = '', side = function (x, w, on, a, o) { return part(t.hl(x, 104, w, 330) + '<rect class="sheet" x="' + x + '" y="104" width="' + w + '" height="330" rx="14"/>' + text(x + 24, 142, a, B), KP(o)); };
    s += side(80, 550, 1, 'Java is number one', { on: 1, now: [], wait: 0 }) + t.pr(104, 164, 502, 1, 'Java', 'starts scripts, never asks for others', { on: 1, now: ['1@java', '2@java'], wait: '@java' }, 'blue');
    s += [0, 1, 2, 3, 4].map(function (i) { return t.cell(104 + i * 101, 276, 94, 40, 'script', { on: 1, off: '1@behind', now: [], wait: L(1, '@starts', 0) + i * 100 }, '') + t.cell(104 + i * 101, 330, 94, 54, 'child', { on: 1, off: 3, now: ['1@child'], wait: L(1, '@child', -200) + i * 100 }, '') + t.cell(104 + i * 101, 330, 94, 54, 'zombie', { on: 3, now: ['3@zombies'], wait: L(3, '@five', 0) + i * 100 }, 'bad'); }).join('') + t.line('M353,258 V290 M151,322 V290 H555 V322 M252,290 V322 M353,290 V322 M454,290 V322', { on: 2, wait: '@goes' }) + t.tx(104, 418, 'no parent, so they go to number one', { on: 2, off: 3, now: [], wait: '@parent' }, { c: 'k' }) + t.tx(104, 418, '5 zombies', { on: 3, now: [], wait: '@zombies' }, R);
    s += side(650, 550, 4, 'docker run --init', { on: 4, now: ['4@init'], wait: 0 }) + t.pr(674, 164, 502, 1, 'a small helper', 'asks for each child', { on: 4, now: ['4@helper', '4@asks'], wait: '@helper' }, 'ok') + t.line('M925,258 V296', { on: 4, wait: '@number' }) + t.pr(674, 306, 502, 7, 'Java', 'no zombie', { on: 4, now: [], wait: '@number' }, 'blue');
    s += t.duo(80, 476, 540, 'The helper sends 15 only to its child', 'If the child is a script, Java hears nothing', { on: 5, now: ['5@passes'], wait: '@fifteen' }, RED, { on: 5, wait: '@child' }) + t.duo(660, 476, 540, 'Measured: helper and script, no exec', '0.13 s, and no order saved', { on: 5, now: ['5@exec'], wait: '@still' }, RED, { on: 5, wait: '@need' }, R);
    return { s: s, dy: 6 };
  };

  // step 21: 10 s = 960 points
  S[21] = function () {
    var s = '', X = 200, z = 96, lane = function (y, on, name) { return t.tx(80, y + 36, name, { on: 1, now: [], wait: on ? 200 : 0 }, B) + t.line('M' + X + ',' + (y + 62) + ' H' + (X + 10 * z) + [0, 2, 4, 6, 8, 10].map(function (n) { return ' M' + (X + n * z) + ',' + (y + 56) + ' v12'; }).join(''), { on: 1, wait: on ? 200 : 0 }) + [0, 2, 4, 6, 8, 10].map(function (n) { return t.tx(X + n * z, y + 94, '' + n + (n === 10 ? ' s' : ''), { on: 1, now: [], wait: on ? 200 : 0 }, { a: 'middle', c: 'k' }); }).join(''); };
    s += lane(154, 0, 'Before') + lane(356, 1, 'After');
    s += t.sg(X, 130, 15, { on: 2, now: ['2@fifteen'], wait: '@fifteen' }) + t.cell(X, 166, 10 * z - 6, 44, 'the script does nothing, and Java works on', { on: 2, now: ['2@script'], wait: '@script' }, 'q') + t.sg(X + 10 * z - 20, 130, 9, { on: 2, now: ['2@nine'], wait: '@nine' }) + t.tx(X + 10 * z - 140, 138, '3 orders lost', { on: 2, now: [], wait: '@ends' }, Object.assign({ a: 'end' }, R));
    s += t.sg(X, 330, 15, { on: 3, now: ['3@fifteen'], wait: '@fifteen' }) + [0, 1, 2].map(function (i) { return t.cell(X + i * 20 + 4, 368, 18, 44, '', { on: 4, now: [], wait: L(4, '@saves', 0) + i * 200 }, 'ok'); }).join('') + t.tx(X + 86, 398, '0.73 s: three orders saved', { on: 4, now: ['4@three'], wait: '@three' }, G);
    s += t.cell(X + 7 * z, 308, 3 * z, 44, 'no 9: nobody is left', { on: 5, now: ['5@nine'], wait: '@not' }, 'off');
    s += t.duo(80, 496, 540, 'Before', '10.15 seconds, 137, nothing saved', { on: 2, now: [], wait: '@ten' }, RED, { on: 2, wait: '@ends' }, R) + t.duo(660, 496, 540, 'After', '0.73 seconds, 143, three orders saved', { on: 4, now: ['4@second'], wait: '@ends' }, GREEN, { on: 4, wait: '@second' }, G);
    return { s: s, dy: 6 };
  };

  S[22] = function () {
    var s = '', y = function (i) { return 110 + i * 116; }, RR = [['Work only in the memory of the program', 'exec and a hook', 1, '@memory', '@need', 'ok'], ['Each order is in the database, then “thank you”', 'a hard end loses nothing', 2, '@database', '@better', 'ok'], ['A power cut', 'only the database helps', 3, '@power', '@only', 'bad'], ['A program that only calculates', 'no plan: start it again', 4, '@calculates', '@needs', 'q']];
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 96) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="96" rx="12"/>' + text(154, y(i) + 57, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 48, i + 1, { on: r[2], wait: 0 }) + t.cell(840, y(i) + 22, 336, 52, r[1], { on: r[2], wait: r[4] }, r[5]); });
    return { s: s, dy: 14 };
  };

  S[23] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Write exec before the main program', 'Then it gets the message', 1, '@exec', '@message'], ['Save open work at the end', 'In less than ten seconds', 2, '@save', '@quicker'], ['Look at the time and the log of a stop', 'They show if the work is saved', 3, '@look', '@show']]);
    col(652, 'Do not', 0, 4, [['Begin with a 9', 'The program cannot save its work', 4, '@begin', '@cannot'], ['Keep a paid order only in memory', 'A power cut sends no message', 5, '@keep', '@power'], ['Trust a green release alone', 'It looks only at the new version', 6, '@trust', '@looks']]);
    return { s: s, dy: 2 };
  };

  S[24] = function () {
    var s = '', X = 300;
    s += W.who('Grace', 170, 236, 1.5, { on: 0, now: ['1@repaired'] });
    s += t.cell(X, 112, 440, 60, 'The repaired version is live', { on: 1, now: ['1@version'], wait: '@repaired' }, 'ok') + t.cell(X + 460, 112, 440, 60, 'Its own stop: 0.7 seconds', { on: 1, now: ['1@stop'], wait: '@stop' }, 'ok');
    s += t.ord(X, 200, function (i) { return { on: 2, now: ['2@order'], wait: L(2, '@order', 0) + i * 120 }; }, 'ok', 140) + t.tx(X + 470, 230, '3 customers, 3 photo books', { on: 2, now: [], wait: '@book' }, G);
    s += part(label(0, 318, 'Your turn', null, { left: 300 }), { on: 3, now: ['3@turn'], wait: '@turn' }) + t.ter(80, 354, 1120, 1, 'Your terminal', [['$ time docker stop my-container', { on: 3, now: ['3@clock'], wait: '@stop' }]], { on: 3, wait: '@take' });
    s += t.duo(80, 478, 540, 'Less than ten seconds', 'Look at the last lines of the log too', { on: 4, now: [], wait: 0 }, GREEN, { on: 4, wait: 300 }) + t.duo(660, 478, 540, 'Ten seconds', 'It did not hear it, or it was too slow', { on: 4, now: ['4@ten'], wait: '@ten' }, RED, { on: 4, wait: '@not' }, R);
    return { s: s, dy: 8 };
  };
})();
