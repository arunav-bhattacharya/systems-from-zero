/* Steps 10 to 16: a file as memory, overcommit, a limit, why no error, who must leave, two limits of Java, the calm graph. */
(function () {
  var k = KIT, S = k.S, t = k.tm, W = k.work, part = k.part, label = k.label, text = k.text, L = k.when, KP = W.KP, B = t.B, G = t.G, R = t.R, NAVY = k.NAVY, GREEN = k.GREEN, RED = t.RED;

  S[10] = function () {
    var s = '', X = 470, i, x;
    s += t.pr(80, 112, 320, '', 'A program', '“Show me this file”', { on: 1, now: ['1@program', '3@program'], wait: '@program' }, 'blue') + part(t.hl(80, 290, 320, 84) + '<rect class="sheet" x="80" y="290" width="320" height="84" rx="12"/>' + k.known('file', 122, 332, 50) + text(160, 325, 'The file', B) + text(160, 355, '256 MB on the disk'), KP({ on: 1, now: ['1@file', '2@megabytes', '5@file'], wait: '@file' }));
    for (i = 0; i < 5; i++) { x = X + i * 146; s += t.pg(x, 126, 'page ' + (i + 1), { on: 2, off: '3@come', now: [], wait: L(2, '@answer', 0) + i * 70 }, 'off', 134) + t.pg(x, 126, 'page ' + (i + 1), { on: 3, off: i === 3 ? '5@take' : undefined, now: ['3@pages'], wait: L(3, '@come', 0) + i * 110 }, 'ok', 134) + (i === 3 ? t.pg(x, 126, 'free again', { on: 5, now: ['5@back'], wait: '@take' }, 'off', 134) : '') + t.arrow('M' + (x + 67) + ',332 V198', x + 67, 198, 'u', { on: 3, off: i === 3 ? '5@take' : undefined, wait: L(3, '@come', 0) + i * 110 }, '#5C8A67'); }
    s += t.line('M412,332 H' + (X + 4 * 146 + 67), { on: 3, wait: '@come' }, '#5C8A67', 3.4);
    s += t.cell(80, 410, 540, 56, 'After the call: 0 MB of the file in memory', { on: 2, now: ['2@empty'], wait: '@empty' }, '') + t.cell(660, 410, 540, 56, 'After the touch: 256 MB', { on: 3, now: [], wait: L(3, '@come', 600) }, 'ok');
    s += t.duo(80, 508, 540, 'mmap', 'A file in memory', { on: 4, now: ['4@mmap'], wait: '@called' }, NAVY, { on: 4, wait: '@mmap' }) + t.duo(660, 508, 540, 'An unchanged page is easy to take back', 'The file still has it', { on: 5, now: ['5@kernel'], wait: '@kernel' }, GREEN, { on: 5, wait: '@still' });
    return { s: s, dy: 0 };
  };

  // step 11: 24 GB = 900 points
  S[11] = function () {
    var s = '', X = 300, z = 37.5;
    s += t.tx(80, 146, 'The computer', { on: 1, now: [], wait: 0 }, B) + t.cell(X, 112, 16 * z, 56, '16 GB of memory', { on: 1, now: ['1@sixteen', '4@memory'], wait: '@computer' }, '') + t.tx(80, 222, 'Promises', { on: 2, now: [], wait: 0 }, B) + t.cell(X, 188, 12 * z, 56, 'Program 1: 12 GB', { on: 2, now: ['2@twelve'], wait: '@twelve' }, 'blue') + t.cell(X + 12 * z, 188, 12 * z, 56, '', { on: 3, now: ['3@twelve'], wait: '@twelve' }, 'blue') + t.tx(1050, 224, 'Program 2: 12 GB', { on: 3, now: [], wait: '@twelve' }, Object.assign({ a: 'middle' }, B)) + t.line('M' + (X + 16 * z) + ',104 V256', { on: 1, wait: '@sixteen' }, '#B4553F', 4);
    s += t.cell(X, 272, 200, 52, 'yes', { on: 2, now: ['2@yes'], wait: '@yes' }, 'ok') + t.cell(X + 12 * z, 272, 200, 52, 'yes', { on: 3, now: ['3@yes'], wait: '@yes' }, 'ok') + t.tx(1196, 306, '24 GB promised', { on: 3, now: ['3@promised'], wait: '@twenty' }, Object.assign({ a: 'end' }, R));
    s += t.duo(80, 360, 540, 'Overcommit', 'More promises than memory', { on: 4, now: ['4@overcommit'], wait: '@called' }, NAVY, { on: 4, wait: '@more' }) + t.duo(660, 360, 540, 'It mostly goes well', 'Most programs touch only a part', { on: 5, now: ['5@well'], wait: '@mostly' }, GREEN, { on: 5, wait: '@touch' });
    s += t.ter(80, 486, 1120, 2, 'Zoe’s terminal', [['$ /tmp/promise 100 0', { on: 6, now: [], wait: '@hundred' }], [t.red('mmap: Cannot allocate memory'), { on: 6, now: ['6@no'], wait: '@no' }]], { on: 6, wait: 0 });
    return { s: s, dy: 0 };
  };

  // step 12: 256 MB = 720 points
  S[12] = function () {
    var s = '', X = 300, z = 720 / 256;
    s += t.ter(80, 104, 1120, 7, 'In a container with 256 MB', [['$ /tmp/promise 4 1024', { on: 3, now: [], wait: '@asks' }, 0, 0, 's12a', L(3, '@asks', 0), 60], [t.green('mmap of 4 GB returned 0x7fd6f0c00000'), { on: 3, now: ['3@yes'], wait: '@yes' }], ['touched   64 MB', { on: 4, now: [], wait: '@sixty' }], ['touched  128 MB', { on: 4, now: [], wait: '@eight' }], ['touched  192 MB', { on: 4, now: [], wait: '@ninety' }], [t.red('Killed'), { on: 5, now: ['5@killed'], wait: '@killed' }], ['status ' + t.red('137'), { on: 5, now: ['5@status'], wait: '@status' }]], { on: 2, wait: '@zoe' });
    s += t.cell(80, 180, 1120, 70, 'No limit: one container can use up the whole computer', { on: 1, off: 2, now: ['1@computer'], wait: '@no' }, 'bad');
    s += t.tx(80, 442, 'Touched memory', { on: 2, now: [], wait: '@limit' }, B) + part('<rect x="' + X + '" y="408" width="720" height="56" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 2, cls: 'keep', wait: '@limit' });
    s += [['+ 64', '@sixty'], ['+ 64', '@eight'], ['+ 64', '@ninety']].map(function (q, i) { return t.cell(X + i * 64 * z, 408, 64 * z, 56, q[0], { on: 4, now: [q[1].replace('@', '4@')], wait: q[1] }, 'blue'); }).join('') + t.cell(X + 192 * z, 408, 64 * z, 56, 'full', { on: 5, now: ['5@killed'], wait: '@killed' }, 'bad') + t.lim(X + 720, 392, 88, '256 MB', { on: 2, now: ['2@limit'], wait: '@fifty' });
    s += t.duo(80, 508, 540, 'The promise: 4 GB', 'A yes is cheap', { on: 3, now: ['3@promise'], wait: '@four' }, NAVY, { on: 3, wait: '@cheap' }) + t.duo(660, 508, 540, 'Killed, status 137', 'After 192 MB, before 256', { on: 5, now: ['5@killed'], wait: '@killed' }, RED, { on: 5, wait: '@status' }, R);
    return k.typed({ s: s, dy: 0, go: {} }, 5);
  };

  S[13] = function () {
    var s = '', Y = 142, Z = 330;
    s += t.tx(80, Y - 14, 'First: the request', { on: 1, now: [], wait: 0 }, B) + t.cell(80, Y, 330, 64, '“4 GB, please”', { on: 2, now: ['2@asked'], wait: '@asked' }, 'blue') + t.arrow('M422,' + (Y + 32) + ' H526', 526, Y + 32, 'r', { on: 2, wait: '@well' }) + t.cell(540, Y, 250, 64, '“Yes”', { on: 2, now: ['2@yes'], wait: '@yes' }, 'ok') + t.tx(820, Y + 40, 'an answer comes back', { on: 2, now: [], wait: '@answer' }, { c: 'k' });
    s += t.line('M80,250 H1200', { on: 3, wait: 0 }) + t.tx(80, Z - 34, 'Later: the touch', { on: 3, now: [], wait: 0 }, B) + t.cell(80, Z - 16, 330, 64, 'a number into page 5', { on: 3, now: ['3@writes', '3@line'], wait: '@writes' }, 'blue') + t.tx(440, Z + 24, 'a line of code with no answer', { on: 3, now: [], wait: '@line' }, R);
    s += t.cell(80, Z + 78, 330, 64, 'The limit is full', { on: 4, now: ['4@full'], wait: '@full' }, 'bad') + t.arrow('M422,' + (Z + 110) + ' H466', 466, Z + 110, 'r', { on: 4, wait: '@kernel' }) + t.cell(480, Z + 78, 360, 64, 'Take back file pages', { on: 4, now: ['4@takes'], wait: '@takes' }, '') + t.arrow('M852,' + (Z + 110) + ' H896', 896, Z + 110, 'r', { on: 5, wait: '@not' }, '#B4553F') + t.cell(910, Z + 78, 290, 64, 'End a program: 9', { on: 5, now: ['5@end'], wait: '@end' }, 'bad');
    s += t.duo(80, 506, 1120, 'The OOM killer', 'The part of the kernel that ends a program when the memory is full', { on: 5, now: ['5@oom'], wait: '@called' }, NAVY, { on: 5, wait: '@called' });
    return { s: s, dy: 0 };
  };

  // step 14: 256 MB = 720 points
  S[14] = function () {
    var s = '', X = 340, z = 720 / 256;
    s += t.pr(80, 110, 540, '', 'The large one: 160 MB', 'sleeps, asks for nothing', { on: 2, off: '4@nine', now: ['2@large', '2@sleeps'], wait: '@large' }, 'blue') + t.pr(80, 110, 540, '', 'The large one: 160 MB', 'status 137', { on: 4, now: ['4@nine'], wait: '@nine' }, 'bad') + t.pr(660, 110, 540, '', 'The small one', 'touches page after page', { on: 3, off: '4@zero', now: ['3@small'], wait: '@small' }, '') + t.pr(660, 110, 540, '', 'The small one: 128 MB', 'status 0', { on: 4, now: ['4@zero'], wait: '@zero' }, 'ok') + t.sg(350, 222, 9, { on: 4, now: ['4@nine'], wait: '@nine' });
    s += t.tx(80, 306, 'One container', { on: 1, now: [], wait: '@container' }, B) + part('<rect x="' + X + '" y="272" width="720" height="56" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 1, cls: 'keep', wait: '@container' }) + t.cell(X, 272, 160 * z, 56, 'large: 160 MB', { on: 2, off: '4@nine', now: [], wait: '@hundred' }, 'blue') + t.cell(X + 160 * z, 272, 40 * z, 56, 'small', { on: 3, off: '3@hundred', now: [], wait: '@touches' }, 'q') + t.cell(X + 160 * z, 272, 94 * z, 56, 'small, and growing', { on: 3, off: '4@much', now: [], wait: '@hundred' }, 'q') + t.cell(X + 160 * z, 272, 128 * z, 56, 'small: 128 MB', { on: 4, off: '4@nine', now: ['4@much'], wait: '@much' }, 'bad') + t.cell(X, 272, 128 * z, 56, 'small: 128 MB', { on: 4, now: [], wait: '@nine' }, 'ok') + t.lim(X + 720, 256, 88, '256 MB', { on: 1, now: [], wait: '@container' });
    s += t.cell(X + 160 * z, 356, 128 * z, 50, 'too much', { on: 4, off: '4@nine', now: ['4@much'], wait: '@much' }, 'bad');
    s += t.duo(80, 430, 540, 'The kernel looks at the size', 'And not at who asked last', { on: 5, now: ['5@size'], wait: '@looks' }, NAVY, { on: 5, wait: '@not' }) + t.duo(660, 430, 540, 'Often, the largest one', 'is your service', { on: 5, now: ['5@service'], wait: '@often' }, RED, { on: 5, wait: '@service' }, R);
    return { s: s, dy: 10 };
  };

  // step 15: two containers. The same scale: 256 MB = 400 points
  S[15] = function () {
    var s = '', H = 180, side = function (x, a, o) { return part(t.hl(x, 184, 540, 300) + '<rect class="sheet" x="' + x + '" y="184" width="540" height="300" rx="14"/>' + text(x + 24, 222, a, B), KP(o)); };
    s += t.cell(80, 104, 540, 56, 'Heap: the place for the objects of Java', { on: 1, now: ['1@heap'], wait: '@heap' }, 'blue') + t.cell(660, 104, 540, 56, 'Container: all memory of the process', { on: 2, now: ['2@container'], wait: '@container' }, '');
    s += side(80, 'The heap is full first', { on: 3, now: [], wait: '@takes' }) + part('<rect x="104" y="246" width="400" height="64" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 3, cls: 'keep', wait: '@container' }) + t.cell(104, 250, 189, 56, 'heap: 121 MB', { on: 4, now: ['4@heap'], wait: '@heap' }, 'blue') + t.tx(504, 342, 'container: 256 MB', { on: 3, now: [], wait: '@limit' }, { a: 'end', c: 'k' });
    s += t.line('M293,236 V318', { on: 4, wait: '@heap' }, '#B4553F', 4) + t.tx(104, 342, 'limit of the heap', { on: 4, now: [], wait: '@heap' }, { c: 'k' });
    s += t.cell(104, 364, 492, 48, 'OutOfMemoryError at Hog.java:15', { on: 4, now: ['4@error'], wait: '@error' }, '') + t.cell(104, 424, 492, 48, 'status 1', { on: 4, now: ['4@status'], wait: '@status' }, '');
    s += side(660, 'The container is full first', { on: 5, now: [], wait: 0 }) + part('<rect x="684" y="246" width="400" height="64" rx="9" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="1.7"/>', { on: 5, cls: 'keep', wait: 0 }) + t.cell(684, 250, 492, 56, 'heap: may take 989 MB', { on: 5, now: ['5@heap'], wait: '@heap' }, 'blue') + part('<path d="M1128,314 L1142,242 M1138,314 L1152,242" stroke="#fff" stroke-width="5" fill="none"/><path d="M1124,310 L1138,246 M1142,310 L1156,246" stroke="#8FA9D6" stroke-width="2" fill="none"/>', { on: 5, cls: 'keep', wait: '@heap' }) + t.line('M1084,236 V318', { on: 5, wait: '@container' }, '#B4553F', 4) + t.line('M504,236 V318', { on: 3, wait: '@limit' }, '#B4553F', 4) + t.tx(1084, 342, 'container: 256 MB', { on: 5, now: ['5@container'], wait: '@container' }, { a: 'end', c: 'k' });
    s += t.cell(684, 364, 492, 48, 'no error', { on: 6, now: ['6@no'], wait: '@no' }, 'bad') + t.cell(684, 424, 492, 48, 'status 137', { on: 6, now: ['6@thirty'], wait: '@hundred' }, 'bad');
    s += t.duo(80, 524, 540, 'Java ends it', 'With the line of code', { on: 4, now: [], wait: '@java' }, NAVY, { on: 4, wait: '@error' }) + t.duo(660, 524, 540, 'The kernel ends it', 'This is the night of the poster', { on: 6, now: ['6@night'], wait: '@no' }, RED, { on: 6, wait: '@night' });
    return { s: s, dy: -6 };
  };

  // step 16: the graph. x: photo 0..2400 = 900 points, y: 1,100 MB = 330 points
  S[16] = function () {
    var s = '', X = 190, Y = 490, px = function (n) { return X + n * 900 / 2400; }, py = function (m) { return Y - m * .3; }, H = [8, 111, 181, 312, 325, 449], P = [93, 244, 433, 551, 759, 879], path = function (A) { return 'M' + A.map(function (m, i) { return px(i * 400) + ',' + py(m); }).join(' L'); };
    s += t.line('M' + X + ',130 V' + Y + ' H' + (X + 930), { on: 1, wait: 0 }) + [0, 400, 800, 1200, 1600, 2000, 2400].map(function (n) { return t.tx(px(n), Y + 32, '' + n, { on: 1, now: [], wait: 0 }, { a: 'middle', c: 'k' }); }).join('') + t.tx(X + 930, Y + 62, 'photos', { on: 1, now: [], wait: 0 }, { a: 'end', c: 'k' }) + [0, 500, 1000].map(function (m) { return t.tx(X - 14, py(m) + 8, m + (m ? '' : ' MB'), { on: 1, now: [], wait: 0 }, { a: 'end', c: 'k' }); }).join('');
    s += t.line('M' + X + ',' + py(1024) + ' H' + (X + 930), { on: 1, wait: '@thousand' }, '#B4553F', 4) + t.tx(X + 20, py(1024) - 14, 'limit of the container: 1,024 MB', { on: 1, now: ['1@container', '5@container'], wait: '@thousand' }, R) + t.line('M' + X + ',' + py(773) + ' H' + (X + 930), { on: 1, wait: '@heap' }, '#8FA9D6', 2.6, '8 7') + t.tx(X + 20, py(773) - 12, 'limit of the heap: 773 MB', { on: 1, now: ['1@heap'], wait: '@heap' }, { c: 'k' });
    s += t.line(path(H), { on: 2, wait: '@graph' }, '#3E63A8', 5) + t.cell(px(2000) + 14, py(449) - 14, 240, 50, 'heap: 449 MB', { on: 2, now: ['2@nine'], wait: '@four' }, 'blue');
    s += t.line(path(P), { on: 4, wait: '@full' }, '#B4553F', 5) + t.cell(px(2000) + 14, py(879) - 4, 240, 50, 'process: 879 MB', { on: 4, now: ['4@megabytes'], wait: '@eight' }, 'bad');
    s += t.line('M' + px(2000) + ',' + py(879) + ' L' + px(2300) + ',' + py(1024), { on: 5, wait: '@before' }, '#B4553F', 4, '9 8') + t.sg(px(2300), py(1024) - 30, 9, { on: 5, now: ['5@ends'], wait: '@ends' });
    s += t.cell(80, 562, 540, 56, 'The poster is outside the heap', { on: 3, now: ['3@outside'], wait: '@outside' }, '') + t.cell(660, 562, 540, 56, 'The container is full: 9', { on: 5, now: ['5@ends'], wait: '@full' }, 'bad');
    return { s: s, dy: 0 };
  };
})();
