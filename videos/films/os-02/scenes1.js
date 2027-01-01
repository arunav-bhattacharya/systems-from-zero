/* Steps 2 to 9: the round number, the cinema, the second room, a program with a number, its parent, copy and load, why two steps, the exit status. */
(function () {
  var k = KIT, S = k.S, t = k.to, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var night = function (x, y, w, h, o) { return part('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="14" fill="#22304F" opacity=".82"/>' + text(x + w / 2, y + h / 2 + 9, 'the light is out', { a: 'middle', s: 'font-weight:650;fill:#fff' }), KP(o)); };

  // step 2
  S[2] = function () {
    var s = '', X = 300;
    s += W.who('Grace', 176, 290, 1.6, { on: 0, now: ['1@grace', '3@she'] });
    s += t.ter(X, 104, 900, 3, 'The log of the old version', [['…', { on: 1, now: [], wait: '@log' }], ['… open orders: [1041, 1042, 1043]', { on: 2, now: ['2@orders'], wait: '@three' }], [t.red('(the log ends here)'), { on: 2, now: ['2@ends'], wait: '@ends' }]], { on: 1, wait: '@reads' });
    s += t.tx(X, 300, 'Each stop of the last four releases', { on: 3, now: [], wait: '@four' }, B) + [0, 1, 2, 3].map(function (i) { return t.cell(X + i * 229, 318, 213, 60, '10 seconds', { on: 3, now: ['3@ten', '4@ten'], wait: L(3, '@ten', -400) + i * 150 }, 'bad'); }).join('');
    s += t.tx(X, 424, 'A program that works', { on: 4, now: [], wait: '@program' }, { c: 'k' }) + ['3 seconds', '8 seconds', '5 seconds', '7 seconds'].map(function (q, i) { return t.cell(X + i * 229, 440, 213, 48, q, { on: 4, now: [], wait: L(4, '@good', 0) + i * 130 }, 'q'); }).join('');
    s += t.duo(X, 516, 900, 'Somebody counts to ten', 'And then ends the program', { on: 5, now: ['5@counts'], wait: '@counts' }, RED, { on: 5, wait: '@ends' });
    return { s: s, dy: 2 };
  };

  // step 3: the cinema. 10 minutes = 900 points
  S[3] = function () {
    var s = '', P4 = ['cu12', 'cu9', 'cu7', 'cu16'], X = function (i) { return 470 + i * 205; };
    s += W.who('cu17', 176, 226, 1.4, { on: 1, now: ['1@voice'], wait: 0 }, { who: 'cu17' }, 'The voice') + t.cell(300, 116, 560, 52, '“Please leave, we close”', { on: 1, now: ['1@please'], wait: '@please' }, 'ok');
    P4.forEach(function (c, i) { s += W.who(c, X(i), 268, .95, { on: 1, off: '2@go', now: [], wait: i * 120 }, { who: c }, 0) + t.cell(X(i) - 60, 344, 120, 42, 'coat', { on: 2, off: '2@go', now: ['2@coats'], wait: L(2, '@coats', -100) + i * 110 }, 'ok'); });
    s += night(390, 190, 800, 210, { on: 3, now: [], wait: '@light' });
    s += t.line('M80,456 H1200', { on: 1, wait: '@voice' }) + t.cell(80, 428, 200, 46, 'the voice', { on: 1, now: [], wait: '@voice' }, 'ok') + t.tx(620, 440, 'ten minutes', { on: 3, now: [], wait: '@ten' }, { a: 'middle', c: 'k' }) + t.cell(1000, 428, 200, 46, 'the light', { on: 3, now: ['3@light'], wait: '@light' }, 'bad');
    s += t.duo(80, 512, 540, 'First the voice', 'It asks, and people can take their coats', { on: 4, now: ['4@voice'], wait: '@voice' }, GREEN, { on: 4, wait: '@voice' }) + t.duo(660, 512, 540, 'Then the light', 'It does not ask', { on: 4, now: ['4@light'], wait: '@light' }, RED, { on: 4, wait: '@light' });
    return { s: s, dy: 2 };
  };

  // step 4: two rooms
  S[4] = function () {
    var s = '', P3 = ['cu9', 'cu7', 'cu16'];
    s += part(t.hl(80, 110, 450, 320) + '<rect x="80" y="110" width="450" height="320" rx="14" fill="#F3F6FB" stroke="#B9C6DC" stroke-width="2"/>' + text(104, 148, 'First room', B), KP({ on: 1, now: ['2@first'], wait: 0 })) + part(t.hl(610, 110, 590, 320) + '<rect x="610" y="110" width="590" height="320" rx="14" fill="#F3F6FB" stroke="#B9C6DC" stroke-width="2"/>' + text(634, 148, 'Second room', B), KP({ on: 1, now: ['1@second', '3@second'], wait: '@second' }));
    s += t.cell(534, 210, 72, 130, 'door', { on: 1, now: ['1@door'], wait: '@door' }, 'bad');
    s += t.cell(110, 176, 300, 46, '“Please leave”', { on: 2, now: ['2@voice'], wait: '@voice' }, 'ok') + W.who('cu12', 260, 316, 1.05, { on: 2, now: ['2@man'], wait: '@first' }, { who: 'cu12' }, 'He tells nobody') + part(k.xmark(570, 186), { on: 2, cls: 'keep', wait: '@nobody' });
    P3.forEach(function (c, i) { s += W.who(c, 710 + i * 180, 256, .95, { on: 1, now: [], wait: L(1, '@second', 0) + i * 120 }, { who: c }, 0) + t.cell(650 + i * 180, 340, 120, 42, 'coat', { on: 1, now: [], wait: L(1, '@second', 0) + i * 120 }, 'blue'); });
    s += t.tx(1176, 148, 'they watch the film', { on: 3, off: 4, now: [], wait: '@watch' }, { a: 'end', c: 'k' }) + night(620, 164, 570, 166, { on: 4, now: [], wait: '@light' }) + t.tx(1176, 416, 'the coats are still there', { on: 4, now: ['4@coats'], wait: '@coats' }, Object.assign({ a: 'end' }, R));
    s += t.duo(80, 476, 1120, 'A release of Snapbook', 'The coats are the three orders', { on: 5, now: ['5@release'], wait: '@release' }, RED, { on: 5, wait: '@coats' });
    return { s: s, dy: 6 };
  };

  // step 5: the same program two times
  S[5] = function () {
    var s = '', y = 216, pr = function (x, n, q) { return t.pr(x, y, 540, '?', 'Snapbook', 'it runs', { on: 1, off: 3, now: ['2@' + q], wait: L(1, '@two', 0) + (x > 400 ? 300 : 0) }) + t.pr(x, y, 540, n, 'Snapbook', 'it runs', { on: 3, now: ['3@number', '5@each'], wait: '@number' }, 'blue') + t.ord(x + 20, y + 110, function (i) { return { on: 5, now: ['5@orders'], wait: L(5, '@orders', -200) + i * 110 }; }, 'blue', 160); };
    s += part(t.hl(440, 104, 400, 60) + '<rect class="sheet" x="440" y="104" width="400" height="60" rx="12"/>' + k.known('source', 474, 134, 42) + text(508, 143, 'Snapbook.java', B), KP({ on: 1, now: ['1@program'], wait: 0 })) + t.arrow('M540,172 L380,206', 380, 206, 'd', { on: 1, wait: '@two' }) + t.arrow('M740,172 L900,206', 900, 206, 'd', { on: 1, wait: '@two' });
    s += pr(80, 6, 'which') + pr(660, 7, 'which');
    s += t.tx(80, 434, 'A process is', { on: 4, now: ['4@process'], wait: '@program' }, B) + [['a program that runs', '@runs', 300, 80], ['its number', '@number', 220, 396], ['its memory', '@memory', 220, 632], ['its open files', '@files', 332, 868]].map(function (q) { return t.cell(q[3], 450, q[2], 52, q[0], { on: 4, now: [], wait: q[1] }, ''); }).join('');
    s += t.duo(80, 530, 1120, 'PID', 'The short name of the number', { on: 5, now: ['5@pid'], wait: '@pid' }, NAVY, { on: 5, wait: '@short' });
    return { s: s, dy: 0 };
  };

  // step 6: the list and the tree
  S[6] = function () {
    var s = '', y = 430;
    s += t.ter(80, 104, 1120, 6, 'Grace’s terminal', [['$ ps -o pid,ppid,stat,cmd', { on: 1, now: [], wait: 0 }], ['    PID    ' + t.green('PPID') + ' STAT CMD', { on: 1, now: ['1@second'], wait: '@list' }], ['      1       0 Ss   bash', { on: 1, now: ['4@first'], wait: L(1, '@list', 100) }], ['      6       ' + t.green('1') + ' Sl   java Snapbook.java', { on: 1, now: ['1@parent', '2@parent'], wait: L(1, '@list', 200) }], ['      7       ' + t.green('1') + ' Sl   java Snapbook.java', { on: 1, now: ['1@parent', '2@parent'], wait: L(1, '@list', 350) }], ['     51       ' + t.green('1') + ' R    ps -o pid,ppid,stat,cmd', { on: 3, now: ['3@list'], wait: '@list' }]], { on: 1, wait: 0 });
    s += t.pr(440, 354, 400, 1, 'the shell', 'reads her commands', { on: 2, now: ['2@shell', '5@first'], wait: '@number' }, 'ok');
    s += t.line('M640,444 V484 M250,514 V484 H640 V514', { on: 2, wait: '@both' }) + t.line('M640,484 H1030 V514', { on: 3, wait: '@list' }) + t.pr(80, 520, 340, 6, 'Snapbook', '', { on: 2, now: [], wait: '@both' }, 'blue') + t.pr(470, 520, 340, 7, 'Snapbook', '', { on: 2, now: [], wait: L(2, '@both', 150) }, 'blue') + t.pr(860, 520, 340, 51, 'ps, the list', '', { on: 3, now: ['3@fifty'], wait: '@process' }, '');
    s += t.tx(860, 388, 'has no parent here', { on: 4, now: [], wait: '@first' }, { c: 'k' }) + t.tx(860, 422, 'keep it in mind', { on: 5, now: ['5@mind'], wait: '@mind' }, B) + t.tx(80, 422, 'a tree', { on: 4, now: ['4@tree'], wait: '@tree' }, B);
    return { s: s, dy: 0 };
  };

  // step 7: fork and exec
  S[7] = function () {
    var s = '', Y = 150;
    s += t.tx(80, Y - 16, 'The command: ls', { on: 1, now: [], wait: '@ls' }, B) + t.pr(80, Y, 340, 67, 'shell', '', { on: 1, now: ['1@shell', '2@shell', '5@shell'], wait: '@shell' }, 'ok');
    s += t.arrow('M250,242 V330', 250, 330, 'd', { on: 2, wait: '@copy' }) + t.tx(276, 294, 'copy', { on: 2, now: [], wait: '@copy' }, B) + t.pr(80, 342, 340, 68, 'shell, a copy', '', { on: 2, off: '3@loads', now: ['2@copy'], wait: '@copy' }, 'ok') + t.pr(80, 342, 340, 68, 'the copy is gone', '', { on: 3, now: [], wait: '@loads' }, 'off');
    s += t.arrow('M432,384 H658', 658, 384, 'r', { on: 3, wait: '@loads' }) + t.tx(545, 364, 'loads ls', { on: 3, now: [], wait: '@loads' }, Object.assign({ a: 'middle' }, B)) + t.pr(670, 342, 340, 68, 'ls', 'the same number', { on: 3, now: ['3@ls', '3@number'], wait: '@ls' }, 'blue');
    s += t.cell(460, 262, 200, 46, '1. fork', { on: 4, now: ['4@fork'], wait: '@fork' }, '') + t.cell(740, 262, 200, 46, '2. exec', { on: 4, now: ['4@exec'], wait: '@exec' }, '');
    s += t.duo(80, 480, 540, 'The copy is gone as a shell', 'Its number 68 stays', { on: 3, now: [], wait: '@stays' }, NAVY, { on: 3, wait: '@gone' }) + t.duo(660, 480, 540, 'The old shell, number 67', 'It waits for the end of its child', { on: 5, now: ['5@old'], wait: '@old' }, NAVY, { on: 5, wait: '@waits' });
    return { s: s, dy: 6 };
  };

  // step 8: why two steps
  S[8] = function () {
    var s = '', Y = 236, X = [80, 460, 840];
    s += t.ter(80, 104, 1120, 1, 'The shell', [['$ ls os &gt; list.txt', { on: 2, now: ['2@line'], wait: '@line' }]], { on: 1, wait: 0 });
    s += t.pr(X[0], Y, 360, 68, 'shell, a copy', 'after fork', { on: 3, now: ['3@copy'], wait: '@copy' }, 'ok') + t.pr(X[1], Y, 360, 68, 'still a shell', 'opens list.txt', { on: 3, now: ['3@open'], wait: '@open' }, 'ok') + t.pr(X[2], Y, 360, 68, 'ls', 'after exec', { on: 4, now: ['4@ls'], wait: '@loads' }, 'blue');
    s += [440, 820].map(function (x, i) { return t.arrow('M' + (x + 3) + ',' + (Y + 42) + ' h14', x + 17, Y + 42, 'r', { on: i ? 4 : 3, wait: i ? '@loads' : '@open' }); }).join('');
    s += t.cell(80, 366, 360, 56, 'the screen', { on: 2, now: ['2@screen'], wait: '@screen' }, 'off') + part(t.hl(840, 356, 360, 138) + '<rect class="sheet" x="840" y="356" width="360" height="138" rx="12"/>' + k.known('file', 874, 390, 42) + text(906, 399, 'list.txt', B), KP({ on: 2, now: ['2@file', '3@output'], wait: '@file' })) + t.tx(866, 436, 'build.gradle.kts', { on: 4, now: [], wait: '@writes' }, { c: 'k' }) + t.tx(866, 472, 'c, src', { on: 4, now: [], wait: '@writes' }, { c: 'k' });
    s += t.tx(866, 436, 'empty at first', { on: 2, off: '4@writes', now: [], wait: '@file' }, { c: 'k' });
    s += t.arrow('M640,330 V394 H826', 826, 394, 'r', { on: 3, off: '4@writes', wait: '@output' }, '#5C8A67') + t.arrow('M1020,324 V346', 1020, 346, 'd', { on: 4, wait: '@writes' }, '#5C8A67') + t.tx(624, 400, 'the output', { on: 3, off: '4@writes', now: [], wait: '@output' }, Object.assign({ a: 'end' }, G));
    s += t.duo(80, 522, 540, 'exec changes the program', 'ls knows nothing about the file', { on: 5, now: ['5@program'], wait: '@changes' }, NAVY, { on: 4, wait: '@knows' }) + t.duo(660, 522, 540, 'The number and the open files stay', 'You need this later', { on: 5, now: ['5@stay'], wait: '@number' }, GREEN, { on: 5, wait: '@later' });
    return { s: s, dy: 0 };
  };

  // step 9: the exit status
  S[9] = function () {
    var s = '', X = [80, 460, 840];
    s += t.pr(80, 112, 340, 60, 'ls /nope', 'the child', { on: 1, now: ['1@program'], wait: 0 }, 'blue') + t.arrow('M432,154 H820', 820, 154, 'r', { on: 1, wait: '@leaves' }) + t.cell(560, 128, 130, 52, 'number', { on: 1, now: ['1@number'], wait: '@number' }, '') + t.pr(840, 112, 360, '', 'its parent', 'gets the exit status', { on: 1, now: ['1@parent'], wait: '@parent' }, '');
    s += t.ter(80, 226, 1120, 5, 'A small shell', [['tinysh$ ls os', { on: 2, now: [], wait: 0 }], [t.green('[pid 59 exited with status 0]'), { on: 2, now: ['2@zero'], wait: '@zero' }], ['tinysh$ ls /nope', { on: 2, now: [], wait: '@this' }], ['ls: cannot access \'/nope\': No such file or directory', { on: 2, now: ['2@finds'], wait: '@finds' }], [t.red('[pid 60 exited with status 2]'), { on: 2, now: ['2@two', '3@number'], wait: '@two' }]], { on: 2, wait: 0 });
    s += t.tx(80, 482, 'A build', { on: 4, now: ['4@build'], wait: '@build' }, B) + [['Step 1: status 0', 'ok', '@same'], ['Step 2: status 1', 'bad', '@first'], ['Step 3: does not start', 'off', '@stops']].map(function (q, i) { return t.cell(X[i], 500, 360, 60, q[0], { on: 4, now: i === 1 ? ['4@first'] : [], wait: q[2] }, q[1]); }).join('');
    return { s: s, dy: 10 };
  };
})();
