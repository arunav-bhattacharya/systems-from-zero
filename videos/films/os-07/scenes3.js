/* Steps 17 to 23: the sum of the night, the lost lines, enough room, the whole way, when it is right, dos and don'ts, the next night. */
(function () {
  var k = KIT, S = k.S, t = k.tm, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;
  var X = 200, z = 900 / 1536;   // one scale for steps 17 and 19: 1,536 MB = 900 points

  S[17] = function () {
    var s = '', y = 250, a = 544 * z, b = 300 * z, c = 251 * z;
    s += t.tx(80, y + 36, 'The night', { on: 1, now: [], wait: '@night' }, B) + part('<rect x="' + X + '" y="' + (y - 4) + '" width="900" height="72" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 1, cls: 'keep', wait: '@container' }) + t.tx(X + 900, y - 18, 'container: 1,536 MB', { on: 1, now: ['1@larger'], wait: '@container' }, { a: 'end', c: 'k' }) + t.cell(X, y, a, 64, '544 MB', { on: 2, now: ['2@heap'], wait: '@uses' }, 'blue') + t.cell(X + a, y, b, 64, '300', { on: 3, now: ['3@poster'], wait: '@three' }, 'ok') + t.cell(X + a + b, y, c, 64, '251', { on: 4, now: ['4@java'], wait: '@two' }, 'q');
    s += t.lim(X + 1024 * z, 130, 290, 'limit 1,024 MB', { on: 5, now: ['5@limit'], wait: '@limit' });
    s += t.line('M' + X + ',' + (y - 14) + ' V' + (y - 30) + ' H' + (X + 1095 * z) + ' V' + (y - 14), { on: 5, wait: '@together' }) + t.tx(X + 300, y - 46, 'together: 1,095 MB', { on: 5, now: ['5@ninety'], wait: '@thousand' }, Object.assign({ a: 'middle' }, B));
    s += t.tx(80, 384, 'The test', { on: 6, now: [], wait: '@test' }, B) + t.cell(X, 350, 98 * z, 56, '98', { on: 6, now: ['6@hundred'], wait: '@ten' }, 'ok') + t.tx(X + 74, 386, 'MB: always green', { on: 6, now: [], wait: '@green' }, G);
    s += [['The heap', 'photos and old data', 2, '@photos', NAVY], ['The poster', 'outside the heap', 3, '@outside', GREEN], ['Java itself', 'and free room of its heap', 4, '@itself', '#7C89A3']].map(function (q, i) { return t.duo(80 + i * 380, 460, 360, q[0], q[1], { on: q[2], now: [], wait: q[3] }, q[4], { on: q[2], wait: q[3] }); }).join('');
    return { s: s, dy: 14 };
  };

  S[18] = function () {
    var s = '', x = 480, y = 116, i, row = function (X, Y, s0, o, kind) { return t.cell(X, Y, 300, 40, s0, o, kind, { s: 'font-weight:600;fill:' + (kind === 'bad' ? '#8E4636' : '#22304F') }); };
    s += t.pr(80, y, 320, '', 'The job', 'still at work', { on: 1, off: '5@photo', now: ['2@job'], wait: 0 }, 'blue') + t.pr(80, y, 320, '', 'The job', 'about photo 2,000', { on: 5, now: ['5@job', '5@two'], wait: '@photo' }, 'blue') + t.arrow('M412,' + (y + 42) + ' H466', 466, y + 42, 'r', { on: 2, wait: '@collects' });
    s += part(t.hl(x, y - 8, 330, 250) + '<rect class="sheet" x="' + x + '" y="' + (y - 8) + '" width="330" height="250" rx="14"/>' + text(x + 20, y + 26, 'Collected: 8 KB', B), KP({ on: 2, now: ['2@blocks', '4@block'], wait: '@collects' }));
    s += [0, 1, 2].map(function (i) { return row(x + 15, y + 44 + i * 50, ['photo 1694', 'photo 1695', 'and more lines'][i], { on: 2, off: '4@lost', now: [], wait: L(2, '@collects', 0) + i * 130 }, '') + row(x + 15, y + 44 + i * 50, 'lost', { on: 4, now: ['4@lost'], wait: L(4, '@lost', 0) + i * 80 }, 'bad'); }).join('');
    s += t.sg(x + 165, y + 216, 9, { on: 4, now: ['4@nine'], wait: '@nine' });
    s += t.arrow('M822,' + (y + 42) + ' H866', 866, y + 42, 'r', { on: 2, wait: '@writes' }) + t.ter(880, y - 8, 320, 4, 'The log', [['resizing photo 1691', { on: 1, now: [], wait: 0 }], ['resizing photo 1692', { on: 1, now: [], wait: 0 }], ['resizing photo 1693', { on: 1, now: ['5@ends'], wait: 0 }], ['resizing photo ' + t.red('(end)'), { on: 1, now: ['1@line', '3@end'], wait: '@middle' }]], { on: 1, wait: 0 });
    s += t.duo(80, 400, 1120, 'The log gets full blocks only', 'A block can end in the middle of a line', { on: 2, now: [], wait: '@blocks' }, NAVY, { on: 3, wait: '@middle' }) + t.duo(80, 518, 540, 'The job was at photo 2,000', 'The place of the fault', { on: 5, now: [], wait: '@two' }, RED, { on: 5, wait: '@two' }) + t.duo(660, 518, 540, 'The log ends at photo 1,693', 'Not the place of the fault', { on: 5, now: [], wait: '@sixteen' }, '#7C89A3', { on: 5, wait: '@sixteen' });
    return { s: s, dy: 0 };
  };

  S[19] = function () {
    var s = '', y = 150;
    s += part('<rect x="' + X + '" y="' + (y - 4) + '" width="900" height="64" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 1, cls: 'keep', wait: '@container' }) + t.tx(80, y + 36, 'The night', { on: 1, now: [], wait: 0 }, B) + t.cell(X, y, 1095 * z, 56, '1,095 MB: the full need', { on: 1, now: ['1@need'], wait: '@need' }, 'ok') + t.tx(X + 1095 * z + 129, y + 36, 'room', { on: 1, now: ['1@room'], wait: '@room' }, Object.assign({ a: 'middle' }, G)) + t.tx(X + 900, y - 18, 'new limit: 1,536 MB', { on: 1, now: [], wait: '@half' }, Object.assign({ a: 'end' }, B)) + t.tx(X + 1024 * z, y - 18, 'old: 1,024', { on: 1, now: [], wait: 0 }, { a: 'end', c: 'k' }) + t.line('M' + (X + 1024 * z) + ',' + (y - 8) + ' V' + (y + 72), { on: 1, wait: 0 }, '#B4C0D6', 3, '7 6');
    s += t.ter(80, 252, 1120, 3, 'Zoe’s terminal', [['$ docker run --memory 1536m sfz-labbox:1 java -Xmx800m Poster.java 2400', { on: 2, now: ['2@starts'], wait: '@starts' }, 0, 0, 's19a', L(2, '@starts', 0), 26], ['poster is ready: ' + t.green('2400 photos'), { on: 2, now: ['2@photos'], wait: '@poster' }], ['status ' + t.green('0'), { on: 2, now: ['2@status'], wait: '@status' }]], { on: 2, wait: 0 });
    s += t.duo(80, 462, 540, 'Or: need less memory', 'Make the poster in parts', { on: 3, now: ['3@less'], wait: '@less' }, NAVY, { on: 3, wait: '@parts' }) + t.sheet(660, 462, 540, 124, { on: 4, now: ['4@graph'], wait: '@second' }) + t.tx(684, 502, 'A second graph', { on: 4, now: [], wait: '@second' }, B) + t.line('M900,480 V572 H1180', { on: 4, wait: '@second' }) + t.line('M904,566 L960,556 L1020,545 L1080,540 L1170,522', { on: 4, wait: L(4, '@second', 200) }, '#3E63A8', 4.5) + t.line('M904,558 L960,540 L1020,521 L1080,506 L1170,484', { on: 4, wait: '@full' }, '#5C8A67', 4.5) + t.tx(684, 534, 'the full process', { on: 4, now: ['4@process'], wait: '@full' }, G) + t.tx(684, 566, 'the heap', { on: 4, now: [], wait: '@heap' }, { s: 'font-weight:650;fill:#3E63A8' });
    return k.typed({ s: s, dy: 12, go: {} }, 4);
  };

  S[20] = function () {
    var s = '', y = 190, b = 720 / 256;
    var C = [['Asks for memory', 2, '@asks', 'blue'], ['The kernel: “yes”', 2, '@yes', 'ok'], ['Touches the pages', 3, '@touches', 'blue'], ['The limit is full', 4, '@limit', 'bad']], i;
    C.forEach(function (c, i) { s += t.cell(80 + i * 288, 116, 256, 64, '', { on: 1, off: c[1] + c[2], now: [], wait: i * 150 }, 'off') + t.cell(80 + i * 288, 116, 256, 64, c[0], { on: c[1], now: [c[1] + c[2]], wait: c[2] }, c[3]) + (i ? t.arrow('M' + (80 + i * 288 - 28) + ',148 h14', 80 + i * 288 - 12, 148, 'r', { on: c[1], wait: c[2] }) : ''); });
    s += t.tx(80, 268, 'The container', { on: 3, now: [], wait: '@count' }, B) + part('<rect x="300" y="234" width="720" height="56" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 3, cls: 'keep', wait: '@count' }) + [0, 1, 2, 3].map(function (i) { return t.cell(300 + i * 180, 234, 180, 56, '', { on: i < 3 ? 3 : 4, now: [], wait: i < 3 ? L(3, '@goes', 0) + i * 200 : '@limit' }, i < 3 ? 'blue' : 'bad'); }).join('') + t.lim(1020, 216, 92, 'limit', { on: 3, now: [], wait: '@container' });
    s += t.cell(80, 344, 540, 64, 'First: take back file pages', { on: 4, now: ['4@takes'], wait: '@takes' }, '') + t.arrow('M632,376 H646', 648, 376, 'r', { on: 4, wait: '@then' }, '#B4553F') + t.cell(660, 344, 540, 64, 'Then: a 9 to the largest program', { on: 4, now: ['4@largest'], wait: '@then' }, 'bad');
    s += t.duo(80, 460, 1120, 'Only 137 stays', 'The program itself can say nothing', { on: 5, now: ['5@number'], wait: '@only' }, RED, { on: 5, wait: '@nothing' });
    return { s: s, dy: 14 };
  };

  S[21] = function () {
    var s = '', y = function (i) { return 110 + i * 116; }, RR = [['All other programs on the computer', 'stay alive', 1, '@all', '@alive', 'ok'], ['A program that anybody can start again', 'the hard end is right', 2, '@program', '@right', 'ok'], ['A database', 'enough room, alone', 3, '@database', '@enough', 'ok', 'a bad end', '@bad'], ['A program that takes more and more', 'repair it', 4, '@programs', '@never', 'ok', 'a later end', '@moves']];
    RR.forEach(function (r, i) { s += part(t.hl(80, y(i), 1120, 96) + '<rect class="sheet" x="80" y="' + y(i) + '" width="1120" height="96" rx="12"/>' + text(154, y(i) + 57, r[0]), KP({ on: r[2], now: [r[2] + r[3]], wait: 0 })) + t.num(116, y(i) + 48, i + 1, { on: r[2], wait: 0 }) + t.cell(840, y(i) + 22, 336, 52, r[1], { on: r[2], wait: r[4] }, r[5]) + (r[6] ? t.cell(640, y(i) + 22, 180, 52, r[6], { on: r[2], wait: r[7] }, 'bad') : ''); });
    return { s: s, dy: 14 };
  };

  S[22] = function () {
    var s = '', col = function (x, name, good, on, rows) {
      var o = { on: on, cls: 'keep', wait: 0 }, c = good ? ['#DCEFE4', '#2F6B49'] : ['#F4E2DD', '#8E4636'];
      s += part('<rect class="sheet" x="' + x + '" y="104" width="548" height="520" rx="14"/><path d="M' + x + ',160 V118 a14,14 0 0 1 14,-14 h520 a14,14 0 0 1 14,14 V160 Z" fill="' + c[0] + '"/>' + (good ? k.tick(x + 36, 132) : k.xmark(x + 36, 132)) + text(x + 62, 140, name, { s: 'font-weight:650;fill:' + c[1] }), o);
      rows.forEach(function (r, i) { var y = 160 + i * 154; s += part('<rect class="hl" x="' + (x + 10) + '" y="' + (y + 12) + '" width="528" height="130" rx="12"/>' + text(x + 30, y + 54, r[0], B), KP({ on: r[2], now: [r[2] + r[3]], wait: r[3] })) + part(text(x + 30, y + 104, r[1], { c: 'k' }), KP({ on: r[2], wait: r[4] })) + (i ? part('<path class="rule" d="M' + (x + 24) + ',' + y + ' h500"/>', { on: r[2], cls: 'keep', wait: r[3] }) : ''); });
    };
    col(80, 'Do', 1, 1, [['Look at the exit status', 'The log cannot tell you', 1, '@look', '@log'], ['Measure the full process at night', 'The heap is only a part', 2, '@measure', '@heap'], ['Make the container larger than it', 'The next night can have more photos', 3, '@make', '@next']]);
    col(652, 'Do not', 0, 4, [['Answer a kill with a larger heap', 'The container is full even earlier', 4, '@answer', '@container'], ['Test only with ten photos', 'A small test never comes near the limit', 5, '@test', '@never'], ['Trust a yes to a request', 'It is only a promise', 6, '@trust', '@promise']]);
    return { s: s, dy: 2 };
  };

  S[23] = function () {
    var s = '', Q = 300;
    s += W.who('Zoe', 170, 226, 1.5, { on: 0, now: ['1@again'] });
    s += t.cell(Q, 112, 440, 64, 'The poster is ready', { on: 1, now: ['1@poster'], wait: '@poster' }, 'ok') + t.cell(Q + 460, 112, 440, 64, 'status 0', { on: 1, now: ['1@zero'], wait: '@zero' }, 'ok');
    s += part(label(0, 318, 'Your turn', null, { left: 300 }), { on: 2, now: ['2@turn'], wait: '@turn' }) + t.ter(80, 348, 1120, 1, 'Your terminal', [['$ docker inspect -f \'{{.State.ExitCode}} {{.State.OOMKilled}}\' my-container', { on: 2, now: ['2@look'], wait: '@take' }]], { on: 2, wait: '@turn' });
    s += [['1. The heap', '@heap'], ['2. The full process', '@full'], ['3. The limit of the container', '@limit']].map(function (q, i) { return t.cell(80 + i * 380, 486, 360, 68, q[0], { on: 3, now: ['3' + q[1]], wait: q[1] }, ['blue', 'ok', 'bad'][i]); }).join('');
    return { s: s, dy: 14 };
  };
})();
