/* Steps 10 to 16: the zombie, ask or force, Grace asks, Grace uses force, the package, who is number one, the script does nothing. */
(function () {
  var k = KIT, S = k.S, t = k.to, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[10] = function () {
    var s = '';
    s += t.pr(80, 116, 400, 78, 'the parent', 'works on, and does not ask', { on: 1, off: '4@parent', now: ['1@parent'], wait: 0 }, '') + t.pr(80, 116, 400, 78, 'the parent', 'now it asks', { on: 4, now: ['4@parent', '4@asks'], wait: '@parent' }, '') + t.line('M492,158 H708', { on: 1, wait: 0 }) + t.pr(720, 116, 400, 80, 'the child', 'it has ended', { on: 1, off: '4@gone', now: ['1@child', '3@zombie'], wait: '@child' }, 'bad') + t.cell(720, 116, 400, 84, 'number 80 is free', { on: 4, now: [], wait: '@gone' }, 'off');
    s += t.cell(720, 216, 190, 50, 'no memory', { on: 2, off: '4@gone', now: ['2@memory'], wait: '@memory' }, 'off') + t.cell(930, 216, 190, 50, 'status 7', { on: 2, off: '4@asks', now: ['2@status'], wait: '@status' }, 'blue') + t.cell(290, 216, 190, 50, 'status 7', { on: 4, now: ['4@gets'], wait: '@gets' }, 'ok');
    s += t.ter(80, 300, 1120, 3, 'The list', [['    PID    PPID STAT CMD', { on: 1, now: [], wait: '@list' }], ['     78       1 S    /tmp/zombie 3', { on: 1, now: [], wait: '@list' }], ['     80      78 ' + t.red('Z    [zombie] <defunct>').replace(/<defunct>/, '&lt;defunct&gt;'), { on: 1, off: '4@gone', now: ['1@number', '3@letter'], wait: L(1, '@list', 200) }]], { on: 1, wait: '@number' });
    s += t.duo(80, 484, 540, 'Zombie', 'It ended, and nobody asked', { on: 3, now: ['3@zombie'], wait: '@zombie' }, NAVY, { on: 3, wait: '@called' }) + t.duo(660, 484, 540, 'One zombie is no problem', 'Thousands can use all numbers', { on: 5, now: ['5@thousands'], wait: '@one' }, RED, { on: 5, wait: '@thousands' });
    return { s: s, dy: 4 };
  };

  S[11] = function () {
    var s = '', Y = 244;
    s += t.pr(430, 110, 420, 6, 'A program that runs', 'nobody can type into it', { on: 1, now: ['1@program'], wait: '@program' }, 'blue') + t.tx(80, 160, 'Signal: a message', { on: 2, now: ['2@signal'], wait: '@message' }, B);
    s += t.sg(142, Y + 30, 15, { on: 3, now: ['3@fifteen'], wait: '@fifteen' }) + t.arrow('M214,' + (Y + 30) + ' H318', 318, Y + 30, 'r', { on: 3, wait: '@asks' }, '#5C8A67') + t.cell(330, Y, 270, 60, '“Please stop”', { on: 3, now: [], wait: '@please' }, 'ok') + t.arrow('M612,' + (Y + 30) + ' H708', 708, Y + 30, 'r', { on: 3, wait: '@program' }, '#5C8A67') + t.cell(720, Y, 480, 60, 'The program saves its work, then it ends', { on: 3, now: ['3@save'], wait: '@save' }, 'ok');
    s += t.sg(142, Y + 130, 9, { on: 4, now: ['4@nine'], wait: '@nine' }) + t.arrow('M214,' + (Y + 130) + ' H318', 318, Y + 130, 'r', { on: 4, wait: '@not' }, '#B4553F') + t.cell(330, Y + 100, 270, 60, 'The system', { on: 4, now: ['4@system'], wait: '@system' }, '') + t.arrow('M612,' + (Y + 130) + ' H708', 708, Y + 130, 'r', { on: 4, wait: '@takes' }, '#B4553F') + t.cell(720, Y + 100, 480, 60, 'The program is gone', { on: 4, now: ['4@away'], wait: '@away' }, 'bad');
    s += t.duo(80, 440, 1120, 'No program can stop a 9', 'It does not even see it', { on: 5, now: ['5@nine'], wait: '@cannot' }, RED, { on: 5, wait: '@see' }) + t.cell(80, 566, 540, 54, '15 is the voice of the cinema', { on: 6, now: ['6@voice'], wait: '@voice' }, 'ok') + t.cell(660, 566, 540, 54, '9 is the light', { on: 6, now: ['6@light'], wait: '@light' }, 'bad');
    return { s: s, dy: -2 };
  };

  // steps 12 and 13: the sum of an exit status
  var sum = function (y, a, b, c, on, kind) { return t.cell(80, y, 200, 60, '128', { on: on, now: [], wait: '@twenty' }, '') + t.tx(306, y + 39, '+', { on: on, now: [], wait: '@twenty' }, Object.assign({ a: 'middle' }, B)) + t.cell(332, y, 200, 60, a, { on: on, now: [], wait: b }, kind) + t.tx(558, y + 39, '=', { on: on, now: [], wait: b }, Object.assign({ a: 'middle' }, B)) + t.cell(584, y, 200, 60, c, { on: on, now: [], wait: b }, kind); };
  S[12] = function () {
    var s = '';
    s += t.ter(80, 104, 1120, 6, 'Grace’s terminal', [['$ kill -TERM 6', { on: 1, now: ['1@command'], wait: '@sends' }, 0, 0, 's12a', L(1, '@sends', 0), 80], ['please stop: no new orders', { on: 2, now: ['2@hears'], wait: '@hears' }], ['order 1041 ' + t.green('saved'), { on: 2, now: ['2@saves'], wait: '@saves' }], ['order 1042 ' + t.green('saved'), { on: 2, now: ['2@saves'], wait: L(2, '@saves', 200) }], ['order 1043 ' + t.green('saved'), { on: 2, now: ['2@saves'], wait: L(2, '@saves', 400) }], ['status ' + t.green('143'), { on: 3, now: ['3@status'], wait: '@status' }]], { on: 1, wait: 0 });
    s += t.pr(80, 364, 380, 6, 'Snapbook', 'it hears the 15', { on: 1, off: '3@ends', now: ['1@process', '2@program'], wait: '@process' }, 'blue') + t.pr(80, 364, 380, 6, 'Snapbook', 'ended, status 143', { on: 3, now: ['3@status'], wait: '@ends' }, 'off') + t.sg(570, 406, 15, { on: 1, now: ['1@fifteen'], wait: '@fifteen' }) + t.ord(720, 384, function (i) { return { on: 2, now: [], wait: L(2, '@saves', i * 200) }; }, 'ok', 150);
    s += sum(492, '15', '@fifteen', '143', 4, 'ok') + t.tx(820, 530, 'ended by message 15', { on: 4, now: ['4@message'], wait: '@message' }, G);
    return k.typed({ s: s, dy: 8, go: {} }, 4);
  };
  S[13] = function () {
    var s = '';
    s += t.ter(80, 104, 1120, 3, 'Grace’s terminal', [['$ kill -KILL 7', { on: 1, now: ['1@sends'], wait: '@sends' }], [t.red('Killed'), { on: 2, now: ['2@no'], wait: '@last' }], ['status ' + t.red('137'), { on: 3, now: ['3@status'], wait: '@status' }]], { on: 1, wait: 0 });
    s += t.pr(80, 286, 380, 7, 'Snapbook', 'gone in one moment', { on: 1, now: ['1@process'], wait: '@process' }, 'bad') + t.sg(570, 328, 9, { on: 1, now: ['1@nine'], wait: '@nine' }) + t.ord(720, 306, function (i) { return { on: 2, now: ['2@order'], wait: L(2, '@order', 0) + i * 100 }; }, 'off', 150) + t.tx(962, 384, 'not saved', { on: 2, now: [], wait: '@saved' }, Object.assign({ a: 'middle' }, R));
    s += sum(412, '9', '@nine', '137', 3, 'bad') + t.tx(820, 450, 'ended by force', { on: 3, now: [], wait: '@nine' }, R);
    s += t.duo(80, 504, 540, 'The last release: 137 too', 'Force, and not a question', { on: 4, now: ['4@release'], wait: '@release' }, RED, { on: 4, wait: '@too' }) + t.duo(660, 504, 540, 'The shop did not hear the question', 'Or it was too slow', { on: 5, now: ['5@hear'], wait: '@not' }, NAVY, { on: 5, wait: '@slow' });
    return { s: s, dy: 4 };
  };

  // step 14: the package, and the count to ten. 10 s = 900 points
  S[14] = function () {
    var s = '', X = 200, Y = 300;
    s += part(t.hl(80, 108, 640, 130) + '<rect x="80" y="108" width="640" height="130" rx="14" fill="#EAF1FC" stroke="#8FA9D6" stroke-width="2"/>' + k.known('container', 116, 142, 44) + text(150, 151, 'Container', B), KP({ on: 1, now: ['1@container'], wait: '@container' })) + [['Java', 130, '@java'], ['the files', 180, '@files'], ['a start command', 270, '@command']].reduce(function (a, q) { a.s += t.cell(a.x, 176, q[1], 46, q[0], { on: 1, now: [], wait: q[2] }, ''); a.x += q[1] + 12; return a; }, { x: 100, s: '' }).s;
    s += t.sign('docker', 960, 152, 76, 'Docker', { on: 2, now: ['2@docker', '4@docker', '5@docker'], wait: '@docker' });
    s += t.line('M' + X + ',' + (Y + 60) + ' H' + (X + 900) + ' M' + X + ',' + (Y + 52) + ' v16 M' + (X + 900) + ',' + (Y + 52) + ' v16', { on: 3, wait: '@fifteen' }) + t.tx(X, Y + 98, 'second 0', { on: 3, now: [], wait: '@fifteen' }, { a: 'middle', c: 'k' }) + t.tx(X + 900, Y + 98, 'second 10', { on: 3, now: [], wait: '@ten' }, { a: 'middle', c: 'k' });
    s += t.sg(X, Y + 16, 15, { on: 3, now: ['3@fifteen', '5@asks'], wait: '@fifteen' }) + t.sg(X + 900, Y + 16, 9, { on: 3, now: ['3@nine'], wait: '@nine' }) + t.tx(X + 450, Y + 42, 'Docker waits', { on: 3, now: ['3@waits', '4@counts'], wait: '@waits' }, Object.assign({ a: 'middle' }, B));
    s += t.ter(80, 428, 1120, 4, 'Grace’s terminal', [['$ time docker stop -t 10 snapbook', { on: 4, now: ['4@tries'], wait: '@grace' }, 0, 0, 's14a', L(4, '@grace', 0), 40], [t.red('10.15 seconds'), { on: 4, now: ['4@seconds'], wait: '@seconds' }], ['$ docker inspect -f \'{{.State.ExitCode}}\' snapbook', { on: 4, now: [], wait: '@hundred' }], [t.red('137'), { on: 4, now: [], wait: '@thirty' }]], { on: 4, wait: 0 });
    return k.typed({ s: s, dy: -2, go: {} }, 5);
  };

  // step 15: the list inside the container
  S[15] = function () {
    var s = '';
    s += t.ter(80, 104, 1120, 4, 'Grace’s terminal', [['$ docker exec snapbook ps -A -o pid,ppid,cmd', { on: 1, now: ['1@list'], wait: '@looks' }, 0, 0, 's15a', L(1, '@looks', 0), 40], ['    PID    PPID CMD', { on: 2, now: [], wait: 0 }], ['      ' + t.red('1') + '       0 /bin/sh env/os/start.sh', { on: 2, now: ['2@script'], wait: '@number' }], ['      7       1 java .../Snapbook.java', { on: 3, now: ['3@seven'], wait: '@java' }]], { on: 1, wait: 0 });
    s += part('<rect x="420" y="298" width="780" height="146" rx="14" fill="#EAF1FC" stroke="#8FA9D6" stroke-width="2"/>' + text(1176, 328, 'container', { a: 'end', c: 'k' }), KP({ on: 2, now: [], wait: '@number' })) + t.pr(440, 340, 340, 1, 'start script', '', { on: 2, now: ['2@script#2', '4@first', '5@script'], wait: '@script' }, 'bad') + t.line('M792,382 H828', { on: 3, wait: '@parent' }) + t.pr(840, 340, 340, 7, 'Java, the shop', '', { on: 3, now: ['3@java', '5@shop'], wait: '@java' }, 'blue');
    s += t.sign('docker', 140, 360, 72, 'Docker', { on: 4, now: ['4@docker'], wait: '@docker' }) + t.arrow('M196,382 H428', 428, 382, 'r', { on: 4, wait: '@message' }, '#5C8A67') + t.sg(312, 346, 15, { on: 4, now: ['5@fifteen'], wait: '@message' });
    s += t.duo(80, 490, 540, 'One first process: number one', 'Docker sends only to this one', { on: 4, now: ['4@one'], wait: '@first' }, NAVY, { on: 4, wait: '@only' }) + t.duo(660, 490, 540, 'The script gets the 15', 'The shop gets nothing', { on: 5, now: ['5@script'], wait: '@script' }, RED, { on: 5, wait: '@not' }, R);
    return k.typed({ s: s, dy: 4, go: {} }, 5);
  };

  // step 16: the script stands at line 2 and waits
  S[16] = function () {
    var s = '', Y = 306;
    s += t.ter(80, 104, 1120, 3, 'start.sh', [['echo "start.sh is number $$"', { on: 1, now: ['1@three'], wait: '@three' }], ['java os/src/demo/java/sfz/os/l02/demo/Snapbook.java', { on: 1, now: ['1@middle', '2@waits'], wait: '@three' }], ['echo "start.sh: the program ended"', { on: 1, now: ['1@three'], wait: '@three' }]], { on: 1, wait: 0 }).replace('>zsh</text>', '>sh</text>');
    s += t.sg(142, Y + 42, 15, { on: 3, now: ['3@fifteen', '4@message'], wait: '@fifteen' }) + t.arrow('M214,' + (Y + 42) + ' H288', 288, Y + 42, 'r', { on: 3, wait: '@comes' }, '#5C8A67') + t.pr(300, Y, 380, 1, 'the shell', 'waits for its child', { on: 2, now: ['2@shell', '3@shell'], wait: '@shell' }, '') + part(k.xmark(700, Y + 42), { on: 3, cls: 'keep', wait: '@nobody' }) + t.line('M716,' + (Y + 42) + ' H768', { on: 2, wait: '@java' }, '#9AA7BF', 3, '7 6') + t.pr(780, Y, 420, 7, 'Java, the shop', 'works on', { on: 2, now: ['2@java', '5@java'], wait: '@java' }, 'blue');
    s += t.duo(80, 424, 540, 'A normal process, no plan for 15', 'It ends', { on: 4, now: ['4@normal'], wait: '@normal' }, NAVY, { on: 4, wait: '@ends' }) + t.duo(660, 424, 540, 'Number one, no plan for 15', 'The system drops the message', { on: 4, now: ['4@drops'], wait: '@number' }, RED, { on: 4, wait: '@drops' }, R);
    s += t.tx(80, 582, 'Second 10', { on: 5, now: [], wait: '@ten' }, B) + t.sg(290, 574, 9, { on: 5, now: ['5@nine'], wait: '@nine' }) + t.arrow('M362,574 H428', 428, 574, 'r', { on: 5, wait: '@ends' }, '#B4553F') + t.cell(440, 546, 760, 56, 'All processes of the container end, and three orders are lost', { on: 5, now: ['5@all'], wait: '@ends' }, 'bad');
    return { s: s, dy: 0 };
  };
})();
