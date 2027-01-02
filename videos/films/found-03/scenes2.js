/* Steps 5 to 10: the stage gets its parts; a fault and a failure; two servers; the drive that both need; the timeout; one retry. */
(function () {
  var k = KIT, S = k.S, t = k.tl, part = k.part, text = k.text, L = t.L, KP = k.work.KP, C = t.C, O = k.O3, p = t.p, SZ = t.S, SM = t.SM, GR = t.GREY, V = t.SV, Q = t.QU, LY = t.LY;

  S[5] = function () {
    var s = '', F = t.flights('s5');
    s += t.phones(O(0, 0, 0, ['1@press', '2@phone', '5@eight'])) + t.look8([[0, 0, 'idle'], [1, '@press', 'wait'], [1, '@paid', 'paid'], [2, 0, 'wait'], [3, '@takes+1500', 'paid'], [5, 0, 'wait'], [5, '@nobody', 'paid']]);
    s += t.cell(88, 246, 174, 36, 'pay', O(1, '@press', 3), 'blue', SZ(21, 'blue')) + t.cell(88, LY - 21, 174, 42, 'paid', O(1, '@paid', 2), 'ok', SZ(22, 'ok'));
    s += t.w1(O(2, '@request')) + t.gate(O(2, '@program', 0, ['2@program', '3@program'])) + t.w2(O(3, '@puts')) + t.queue(O(3, '@queue', 0, ['3@queue'])) + t.servers(O(3, '@server', 0, ['4@together'])) + t.w3(O(3, '@server')) + t.wb(O(3, '@takes'));
    s += t.srv(1, [[3, '@server', 'free', ''], [3, '@takes+500', 'works', ''], [4, 0, 'free', ''], [4, '@five', '500 in a second', '', ['4@five']], [5, 0, 'works', '']]) + t.srv(2, [[3, '@server', 'free', ''], [4, '@together', '500 in a second', ''], [5, 0, 'works', '']]) + t.cap([[4, '@thousand', 'together: 1,000', 'ok', ['4@thousand']]]);
    // one request goes the full way, and its answer comes back
    F.add(2, L(2, '@request'), t.qd('blue'), 'M262,204 H376', 700); F.add(3, L(3, '@puts'), t.qd('blue'), 'M376,204 H864', 700); t.take(F, 3, L(3, '@takes'), 1, 'blue', 500); t.back(F, 3, L(3, '@takes', 700), 'ok', 700);
    s += t.waits([[3, '@row', '1 waits'], [3, '@takes', '0 wait']]) + t.fill([[3, '@row', [100, 100]], [3, '@takes', [0, 0]]]);
    t.many(8, 300, function (i, d) { t.ask(F, 5, L(5, '@eight', d), 'blue', 500); t.take(F, 5, L(5, '@eight', d + 480), 1 + i % 2, 'blue', 420); }); t.many(5, 420, function (i, d) { t.back(F, 5, L(5, '@eight', d + 900), 'ok', 700); });
    s += t.clock([[5, '@friday', 'Friday evening']]) + t.sec(O(5, 0)) + t.reqs([[5, '@eight', '800 requests', 'blue', ['5@eight']]]) + t.goods([[5, '@nobody', '800 paid', 'ok']]);
    // the promise, and how quick the answer is
    s += part(t.hl(620, 384, 580, 236) + '<rect class="sheet" x="620" y="384" width="580" height="236" rx="16"/>' + text(648, 430, 'The promise', SZ(29)), KP(t.now0(O(1, '@promise', 0, ['1@promise'])))) + t.cell(648, 458, 200, 60, 'you press “pay”', O(1, '@press'), 'blue', SZ(23, 'blue')) + t.arrow('M858,488 H960', 966, 488, 'r', O(1, '@see'), '#8FA3C4') + t.cell(976, 458, 196, 60, 'you see “paid”', O(1, '@paid'), 'ok', SZ(23, 'ok')) + t.cell(648, 542, 524, 54, 'within 2 seconds', O(1, '@two', 0, ['1@two', '5@nobody']), '', SZ(25));
    // the words of the parts, one after the other, and then the graph
    var w = function (i, a, b, o) { return part(t.hl(80, 384 + i * 82, 500, 70) + '<rect class="sheet" x="80" y="' + (384 + i * 82) + '" width="500" height="70" rx="12"/>' + text(104, 384 + i * 82 + 43, a, SZ(23, 'blue')) + text(260, 384 + i * 82 + 43, b, SZ(22)), KP(t.now0(o))); };
    s += w(0, 'request', 'what a phone sends', O(2, '@request', 5)) + w(1, 'queue', 'a row of requests', O(3, '@row', 5)) + w(2, 'server', 'takes the next one', O(3, '@server', 5));
    var G = t.graph({ id: 's5g', gn: 'phones that see “paid”', lx: -108, X: [0, 10], max: 1000, ys: [0, 800] });
    s += G.base(O(5, 0)) + G.name('good', O(5, '@eight')) + G.line([[0, 800], [10, 800]], 'good', O(5, '@eight')) + p(text(G.X(10), 628, 'time', { a: 'end', s: 'font-size:20px;fill:#4A5670' }), O(5, 0));
    return F.out({ s: s, dy: 0 }, 5);
  };

  S[6] = function () {
    var s = '', F = t.flights('s6'), m = '2@monday', f = '4@friday', i;
    s += t.stage(O(0, 0), { nob: 1 }) + t.wb(O(0, 0, '5@long')) + t.wb(O(5, '@long'), '#9AA5B9') + t.w3(O(0, 0), 1) + t.w4(O(0, 0, '1@stops')) + t.legend(O(4, '@can')) + t.clock([[0, 0, 'which hour?'], [2, '@monday', 'Monday, 10:00'], [4, '@friday', 'Friday, 21:00']]);
    s += t.srv(1, [[0, 0, 'works', ''], [2, '@alone', 'works alone', '', ['2@alone']], [4, '@server', '500 in a second', '', ['4@server']]]) + t.srv(2, [[0, 0, 'works', ''], [1, '@stops', 'stopped', 'off', ['1@stops', '3@part', '3@fault']]]) + t.cap([[0, 0, 'together: 1,000'], [1, '@stops', 'only 500 now']]);
    s += t.look8([[0, 0, 'idle'], [2, '@four', [4, 'wait', null]], [2, '@alone', [4, 'paid', null]], [4, '@friday', 'wait'], [5, '@long', 'gone']]);
    s += t.reqs([[2, '@four', '400 requests', 'blue', ['2@four']], [4, '@friday', null], [4, '@eight', '800 requests', 'blue', ['4@eight']]]) + t.goods([[2, '@alone', '400 paid', 'ok', ['3@guest']], [4, '@friday', null], [5, '@long', 'too late', 'bad']]);
    s += t.waits([[0, 0, '0 wait'], [4, '@can', '300 wait'], [5, 0, '600 wait'], [5, '@guests', '900 wait'], [5, '@wait', '1,200 wait', 'bad']]) + t.fill([[4, '@can', [300]], [5, 0, [600]], [5, '@guests', [900]], [5, '@wait', [1200]]]);
    t.many(4, 380, function (i, d) { t.ask(F, 2, L(2, '@four', d), 'blue', 520); t.take(F, 2, L(2, '@four', d + 520), 1, 'blue', 420); t.back(F, 2, L(2, '@alone', d * .8), 'ok', 700); });
    t.many(8, 200, function (i, d) { t.ask(F, 4, L(4, '@eight', d), 'blue', 520); if (i < 5) t.take(F, 4, L(4, '@eight', 520 + i * 320), 1, 'blue', 420); });
    // the promise, and the two words
    s += part(t.hl(620, 364, 580, 64) + '<rect class="sheet" x="620" y="364" width="580" height="64" rx="14"/>' + text(646, 404, 'The promise: “paid” within 2 seconds', SZ(24)), KP(t.now0(O(0, 0, '6@work', ['5@promise'])))) + p(t.GOOD(1168, 396, 16), O(3, '@sees', f)) + p(t.BAD(1168, 396, 16), O(5, '@breaks', '6@work')) + t.cell(620, 364, 580, 64, 'our work: a fault stays only a fault', O(6, '@work'), 'ok', SZ(25, 'ok'));
    s += t.two(620, 448, 280, 88, 'a part is broken', 'server 2', O(3, '@part'), '', [24, 21]) + t.arrow('M908,492 H930', 936, 492, 'r', O(3, '@fault'), '#4F7FCB') + t.cell(944, 448, 256, 88, 'fault', O(3, '@fault', 0, ['3@fault', '6@fault']), 'blue', SZ(33, 'blue'));
    s += t.two(620, 552, 280, 88, 'the promise is broken', 'guests wait too long', O(5, '@breaks'), 'bad', [24, 21]) + t.arrow('M908,596 H930', 936, 596, 'r', O(5, '@failure'), '#C4674F') + t.cell(944, 552, 256, 88, 'failure', O(5, '@failure', 0, ['5@failure', '6@failure']), 'bad', SZ(33, 'bad'));
    // one graph for each hour. Seconds from the moment when server 2 stops
    var gm = t.graph({ id: 's6m', gn: '“paid”', X: [-5, 15], max: 1000, ys: [0, 400, 800], ticks: [[0, 'server 2 stops']] });
    s += gm.base(O(1, 0)) + gm.name('req', O(2, '@four')) + gm.name('good', O(2, '@alone')) + gm.line([[-5, 400], [15, 400]], 'req', O(2, '@four', f)) + gm.line([[-5, 392], [15, 392]], 'good', O(2, '@alone', f)) + gm.mark(0, O(1, '@stops')) + gm.say(7, 400, 'Monday: all is good', O(3, '@sees', f), 'ok');
    s += gm.line([[-5, 800], [15, 800]], 'req', O(4, '@eight')) + gm.line([[-5, 790], [0, 790], [0, 500], [4.5, 500]], 'good', O(4, '@five')) + gm.line([[4.5, 500], [6, 0], [15, 0]], 'bad', O(5, '@long')) + gm.say(2.6, 500, '500', O(4, '@five'), 'ok', 'middle', 28) + gm.say(10.6, 0, 'too late', O(5, '@long'), 'bad');
    return F.out({ s: s, dy: 0 }, 6);
  };

  // 10,000 days as 100 x 100 small squares. One day in each row is red
  var DAY = function (x, y, c) { var d = '', i, w = 100 * c, g = ''; for (i = 0; i <= 100; i++) g += 'M' + x + ',' + (y + i * c).toFixed(2) + ' h' + w + ' M' + (x + i * c).toFixed(2) + ',' + y + ' v' + w + ' '; return '<rect class="own" x="' + x + '" y="' + y + '" width="' + w + '" height="' + w + '" fill="#C4D3EA"/><path class="own" d="' + g + '" stroke="#D9E4F3" stroke-width=".6"/>'; };
  var RED = function (x, y, c, n, col) { var d = ''; for (var i = 0; i < n; i++) { var r = n === 100 ? i : i * 10 + 4; d += '<rect class="own" x="' + (x + ((r * 37 + 11) % 100) * c - .6).toFixed(1) + '" y="' + (y + r * c - .6).toFixed(1) + '" width="' + (c + 1.2) + '" height="' + (c + 1.2) + '" fill="' + col + '"/>'; } return d; };
  S[7] = function () {
    var s = '', i, j, c = 2.7, X = 80, Y = 268, X2 = 452;
    var sv = function (i, x, o, line, st) { return part(t.srvG(x, 104, 246, 84, i, st || '', line), KP(t.now0(o))); };
    s += sv(1, 80, O(0, 0, 0, ['1@servers']), 'works') + sv(2, 344, O(0, 0, 0, ['1@servers', '1@spare', '3@other']), 'the same work');
    s += part(t.hl(640, 104, 560, 84) + t.box(640, 104, 560, 84, 'blue', 14) + text(664, 156, 'redundancy', SZ(32, 'blue')) + text(880, 154, 'a spare for the same work', SZ(23, 'blue')), KP(t.now0(O(1, '@redundancy', 0, ['1@redundancy']))));
    s += p('<g opacity=".45">' + DAY(X, Y, c) + '</g>', O(0, 0, '2@one')) + t.tx(X, 224, 'server 1: 10,000 days', O(2, '@one'), SZ(23)) + t.tx(X, 252, 'one square is one day', O(2, '@one'), GR) + p(DAY(X, Y, c), O(2, '@one')) + p(RED(X, Y, c, 100, '#B4553F'), O(2, '@down')) + t.tx(X, 568, '1 in 100: 100 days down', O(2, '@hundred#2'), SZ(23, 'bad'));
    // the hundred bad days from near, 10 x 10; on one of them the other server is down too
    s += t.arrow('M364,402 H430', 436, 402, 'r', O(3, 0), '#8FA3C4') + t.tx(X2, 224, 'the 100 bad days of server 1', O(3, 0), SZ(23)) + t.tx(X2, 252, 'is server 2 down too?', O(3, '@other'), GR);
    for (i = 0; i < 10; i++) for (j = 0; j < 10; j++) s += p('<rect class="own" x="' + (X2 + j * 27) + '" y="' + (Y + i * 27) + '" width="24" height="24" rx="4" fill="#F0C4B7" stroke="#C4674F" stroke-width="1.400"/>', O(3, (i * 10 + j) * 5));
    s += p('<rect class="own" x="' + (X2 + 6 * 27 - 2) + '" y="' + (Y + 3 * 27 - 2) + '" width="28" height="28" rx="4" fill="#7E2A18" stroke="#3E140B" stroke-width="2.600"/>', O(3, '@too')) + t.tx(X2, 568, 'both are down: 1 day', O(3, '@too'), SZ(23, 'bad'));
    s += t.cell(790, 268, 410, 58, '10,000 / 100 = 100 days', O(2, '@hundred#2', 0, []), '', SZ(25)) + t.cell(790, 338, 410, 58, '100 / 100 = 1 day', O(3, '@down'), '', SZ(25)) + t.cell(790, 420, 410, 54, 'one server: 100 bad days', O(4, '@hundred'), 'bad', SZ(24, 'bad')) + t.cell(790, 484, 410, 54, 'two servers: 1 bad day', O(4, '@two'), 'ok', SZ(24, 'ok'));
    // the condition
    s += t.tx(790, 582, 'one alone: 500', O(5, '@alone'), SZ(22)) + p('<rect class="own" x="960" y="564" width="150" height="24" rx="5" fill="#5F7FB8"/>', O(5, '@alone')) + t.tx(790, 622, 'Friday: 800', O(5, '@friday'), SZ(22, 'bad')) + p('<rect class="own" x="960" y="604" width="240" height="24" rx="5" fill="#C4674F"/>', O(5, '@friday'));
    s += p('<path class="own" d="M1110,556 V634" stroke="#33456B" stroke-width="3" stroke-dasharray="6 5"/>', O(5, '@friday')) + t.cell(80, 588, 642, 52, 'one alone must do all the work', O(5, '@true'), 'blue', SZ(24, 'blue'));
    return { s: s, dy: 0 };
  };

  S[8] = function () {
    var s = '', M = t.movers('s8m'), c = 2.5, X = 950, Y = 232, D = 4;
    var sv = function (i, x, list) { return t.seq(list, function (v, o, st) { return part(t.srvG(x, 104, 250, 88, i, st, v), KP(o)); }); }, dark = '4@stop', bug = '6@bug';
    s += sv(1, 80, [[0, 0, 'works', '', ['1@two', '2@both']], [4, '@stop', 'stopped', 'off'], [5, 0, 'works', '']]) + sv(2, 410, [[0, 0, 'works', '', ['1@two', '2@both']], [4, '@stop', 'stopped', 'off'], [5, 0, 'works', '']]);
    s += t.cell(690, 104, 510, 56, 'do they stop for different reasons?', O(1, '@different', '3@drive'), 'blue', SZ(24, 'blue'));
    var drive = function (o, off) { return part(t.hl(240, 262, 260, 96) + '<rect class="own" x="240" y="262" width="260" height="96" rx="14" fill="' + (off ? '#3A4357' : '#fff') + '" stroke="' + (off ? '#22304F' : '#84749B') + '" stroke-width="2.200"/><g' + (off ? ' opacity=".45"' : '') + '>' + k.known('disk', 282, 310, 52) + '</g><text class="own" x="322" y="302" style="font-size:23px;font-weight:650;fill:' + (off ? '#fff' : '#22304F') + '">one drive</text><text class="own" x="322" y="334" style="font-size:20px;fill:' + (off ? '#DDE3EE' : '#4A5670') + '">' + (off ? 'stopped' : 'bank password') + '</text>', KP(t.now0(o))); };
    s += p('<path class="own" d="M205,196 C205,236 300,226 320,256 M535,196 C535,236 440,226 420,256" fill="none" stroke="#84749B" stroke-width="3.600" stroke-linecap="round"/>', O(2, '@password')) + p('<rect class="own" x="240" y="262" width="260" height="96" rx="14" fill="#F9FBFD" stroke="#B4C0D6" stroke-width="2" stroke-dasharray="9 8"/>' + text(370, 318, 'what do both need?', SM(22, 'off')), O(0, 0, '2@password')) + drive(O(2, '@password', dark, ['2@drive', '3@drive'])) + drive(O(4, '@stop', 5), 1) + drive(O(5, 0, 0, ['5@part']));
    s += p(t.lockG(474, 290, .55, 0), O(2, '@password'));
    s += part(t.hl(560, 262, 346, 96) + t.box(560, 262, 346, 96, 'blue', 14) + text(733, 302, 'single point of failure', SM(28, 'blue')) + text(733, 336, 'it alone can stop everything', SM(21, 'blue')), KP(t.now0(O(5, '@single', 0, ['5@single'])))) + t.line('M508,310 H554', O(5, '@single'), '#4F7FCB', 3.6);
    s += t.cell(80, 400, 830, 92, 'no password of the bank: no payment', O(2, '@cannot', 3), 'bad', SZ(28, 'bad'));
    // ten thousand days of the drive
    s += t.tx(X, Y - 36, 'the drive: 10,000 days', O(3, '@drive'), SZ(21)) + p(DAY(X, Y - 20, c), O(3, '@drive')) + p(RED(X, Y - 20, c, 10, '#B4553F'), O(4, '@ten')) + t.tx(X, Y + 258, '1 in 1,000', O(3, '@thousand'), SZ(23)) + t.tx(X, Y + 288, '10 days', O(4, '@ten'), SZ(23, 'bad')) + t.tx(X - 10, Y + 340, '1,075 in a million:', O(4, '@both'), GR) + t.tx(X - 10, Y + 368, 'about 11 in 10,000', O(4, '@both'), GR);
    k.dir = t.LA; var y = 396, H = 29;
    s += t.ter(80, y, 830, 6, 'Max: a small simulation on his laptop', [['$ ./gradlew :sim:demo --console=plain -q \\', O(3, 0)], ['  -P main=sfz.found.l03.demo.TwoServersDemoKt', O(3, 0), 0, 1], ['1,000,000 days', O(3, '@day'), 0, 2], ['server 1 is down:            10,107 days', O(3, '@day'), 0, 3], ['both are down:                   94 days', O(3, '@day'), 0, 4], ['both are down, or the drive:  1,075 days', O(4, '@both', 0, ['4@both']), 0, 5]], O(3, 0, 6), 29);
    // the same bug in both servers, and one server first
    var bugG = function (x, y) { return '<g class="own" transform="translate(' + x + ' ' + y + ')" stroke="#8E3A26" stroke-width="2.600" stroke-linecap="round"><path d="M-15,-9 l7,5 M15,-9 l-7,5 M-17,2 h8 M17,2 h-8 M-14,13 l6,-5 M14,13 l-6,-5 M-5,-13 l-3,-6 M5,-13 l3,-6" fill="none"/><ellipse cy="1" rx="9" ry="13" fill="#E29A86"/><path d="M0,-11 V13"/></g>'; };
    s += p(bugG(296, 166) + bugG(626, 166), O(6, '@bug', '6@update'));
    s += t.sheet(80, 396, 830, 244, O(6, 0)) + t.tx(108, 438, 'the same version: the same bug in both', O(6, 0, '6@update'), SZ(25)) + t.tx(108, 438, 'two versions: one bug cannot stop both', O(6, '@one'), SZ(25)) + t.tx(108, 612, 'update one server first, and look', O(6, '@update'), SZ(25, 'ok'));
    ['server 1', 'server 2'].forEach(function (n, i) { s += t.cell(108 + i * 394, 462, 366, 54, n + ': old version', O(6, '@same', '6@update'), 'bad', SZ(23, 'bad')) + t.cell(108 + i * 394, 462, 366, 54, n + ': old version', O(6, '@update', i ? '6@one' : 0), '', SZ(23)); }); s += t.cell(502, 462, 366, 54, 'server 2: new version', O(6, '@one'), 'blue', SZ(23, 'blue')) + M.add(t.parcelG('new version', 140), [[6, '@update', 400, 562, 10], [6, '@one', 685, 556, 600]]);
    return t.end(s, 6, [M.go]);
  };

  // the clock of a phone: seconds as a large number in a ring, from 0 to 2, a red mark at 2
  var sec = function (x, y, v, o, kind) { return part('<circle class="hl" cx="' + x + '" cy="' + y + '" r="55"/><circle class="own" cx="' + x + '" cy="' + y + '" r="47" fill="#fff" stroke="' + (kind === 'bad' ? '#B4553F' : '#24345A') + '" stroke-width="4"/>' + text(x, y + 11, v, { a: 'middle', s: 'font-size:31px;font-weight:700;fill:' + (kind === 'bad' ? '#8E4636' : '#22304F') }), KP(t.now0(o))); };
  // the way between the phone and Fernpay: a mobile network
  var tower = function (x, y, o) { return p('<g class="own" transform="translate(' + x + ' ' + y + ')" fill="none" stroke="#5F7FB8" stroke-width="3.600" stroke-linecap="round" stroke-linejoin="round"><path d="M0,-34 L-18,40 M0,-34 L18,40 M-9,4 H9 M-14,24 H14"/><circle cy="-38" r="5" fill="#5F7FB8"/><path d="M-15,-52 a20,20 0 0 0 0,28 M15,-52 a20,20 0 0 1 0,28 M-26,-62 a34,34 0 0 0 0,48 M26,-62 a34,34 0 0 1 0,48"/></g>' + text(x, y + 70, 'mobile network', SM(21)), o); };
  S[9] = function () {
    var s = '', F = t.flights('s9'), M = t.movers('s9m'), E = '5@but', i;
    s += t.bigPh(96, 112, 176, 282, [[0, 0, 'pay', 'idle', ['1@phone']], [1, '@request', 'one moment', 'wait', ['1@see']], [3, '@waits#2', 'one moment', 'wait', ['3@waits#2']], [4, '@called', 'stops waiting', 'gone', ['4@limit']], [5, 0, 'one moment', 'wait'], [5, '@gave', 'gave up', 'gone', ['5@gave']]]);
    s += tower(590, 208, O(0, 0, E)) + part(t.head({ x: 930, y: 150, w: 200, h: 112 }, 'front program', 'fp') + '<g class="own"><path d="M980,246 V208" stroke="#6E5D8C" stroke-width="9" stroke-linecap="round"/><path d="M980,212 l70,-16" stroke="#8E78A8" stroke-width="7" stroke-linecap="round"/></g>', KP(O(0, 0, E))) + t.line('M282,206 H540 M640,206 H920', O(0, 0, E), '#8FA3C4', 3, '3 10');
    s += M.add(t.reqG(0, 0, 130, 'request'), [[1, '@request', 350, 206, 10], [1, '@lost', 760, 206, 800], [1, '@lost', 760, 330, 420]]) .replace('data-off="99"', 'data-off="5" data-offwait="0"') + p(t.BAD(826, 312, 15) + text(850, 338, 'lost', SZ(24, 'bad')), O(1, '@mobile+500', E));
    s += t.tx(310, 346, 'what does it see?', O(1, '@what', 2), SZ(25, 'blue')) + t.tx(310, 290, 'nothing', O(2, '@nothing', 3), SZ(27));
    s += t.cell(310, 320, 280, 58, 'lost, or only slow?', O(2, '@same', 4), 'late', SZ(24)).replace(/#undefined/g, '');
    // the line of time of this phone
    var x0 = 150, u = 150, X = function (v) { return x0 + v * u; };
    s += t.sheet(80, 430, 1120, 208, O(1, '@phone')) + t.tx(108, 468, 'how long does the phone wait?', O(1, '@phone'), SZ(23)) + p('<path class="own" d="M' + x0 + ',556 H1150" stroke="#8FA3C4" stroke-width="3" stroke-linecap="round"/>' + [0, 1, 2, 3, 4, 5, 6].map(function (v) { return '<path class="own" d="M' + X(v) + ',548 v16" stroke="#8FA3C4" stroke-width="3"/>' + text(X(v), 592, v + ' s', { a: 'middle', s: 'font-size:21px;fill:#4A5670' }); }).join(''), O(1, '@phone'));
    var bar = function (v, c) { return '<rect class="own" x="' + x0 + '" y="510" width="' + v * u + '" height="32" rx="6" fill="' + c + '"/>'; };
    [1, 2, 3, 4, 5, 6].forEach(function (v, i) { var w = [[1, '@lost'], [1, '@see'], [2, '@same'], [2, '@slow'], [3, 0], [3, '@waits']][i], n = [[1, '@see'], [2, '@same'], [2, '@slow'], [3, 0], [3, '@waits'], [3, '@fernpay']][i]; s += p(bar(v, '#A9BEE6'), O(w[0], w[1], n[0] + (n[1] || ''))); });
    s += p(text(1074, 536, 'for ever ...', { s: 'font-size:22px;font-weight:650;fill:#8E4636' }), O(3, '@ever', '3@fernpay')) + p(bar(2, '#A9BEE6'), O(3, '@two')) + p('<path class="own" d="M' + X(2) + ',490 V572" stroke="#B4553F" stroke-width="6" stroke-linecap="round"/>', O(3, '@two')) + part(t.hl(X(2) + 24, 496, 300, 48) + t.box(X(2) + 24, 496, 300, 48, 'blue', 10) + text(X(2) + 174, 529, 'timeout: 2 seconds', SM(25, 'blue')), KP(t.now0(O(4, '@timeout', 0, ['4@timeout'])))) + t.tx(X(2) + 24, 529, '2 seconds', O(3, '@two', '4@timeout'), SZ(25));
    // another request: it lies in the queue, and nobody tells the server
    s += part(t.hl(400, 150, 480, 84) + '<rect class="own" x="400" y="150" width="480" height="84" rx="12" fill="#FBFCFE" stroke="#8FA3C4" stroke-width="2.200"/>' + text(404, 134, 'queue', SZ(23)), KP(t.now0(O(5, 0, 0, ['5@stays'])))) + t.seq([[5, 0, 'works', ''], [5, '@tells', 'does not know it', '', ['5@tells']]], function (v, o) { return part(t.srvG(950, 148, 250, 88, 1, '', v), KP(o)); }) + t.tx(300, 384, 'another phone: its request arrived', O(5, 0), SZ(23, 'blue'));
    for (i = 0; i < 9; i++) s += p('<rect class="own" x="' + (826 - i * 51) + '" y="172" width="42" height="40" rx="7" fill="' + (i === 7 ? '#DCE7FA' : '#E6EAF1') + '" stroke="' + (i === 7 ? '#2F62C4' : '#8A94A6') + '" stroke-width="' + (i === 7 ? 3.4 : 2) + '"/>', O(5, 0));
    s += t.arrow('M284,192 H388', 394, 192, 'r', O(5, 0, '5@gave'), '#5F7FB8') + t.tx(490, 268, 'its request', O(5, '@request'), SM(22, 'blue')) + part(t.box(596, 292, 284, 52, 'bad', 10) + text(738, 326, 'it stays in the queue', SM(23, 'bad')), KP(t.now0(O(5, '@stays'))));
    s = s.split('XX').join(''); return F.out(t.end(s, 5, [M.go]), 5);
  };

  S[10] = function () {
    var s = '', F = t.flights('s10'), M = t.movers('s10m'), A = '3@maybe', i;
    s += t.bigPh(96, 112, 176, 282, [[0, 0, 'no answer yet', 'gone', ['1@phone']], [1, '@sends', 'one moment', 'wait'], [2, '@paid', 'paid', 'paid', ['2@paid']], [3, 0, 'one moment', 'wait'], [5, '@repeat+800', 'paid', 'paid']]);
    s += t.line('M282,180 H600', O(0, 0), '#8FA3C4', 3, '3 10');
    var sv = function (i, y, list) { return t.seq(list, function (v, o, st) { return part(t.srvG(930, y, 270, 88, i, st, v), KP(o)); }); };
    s += sv(1, 112, [[0, 0, 'works', '', ['3@first']]]) + sv(2, 306, [[0, 0, 'works', '', []]]) + part(t.head({ x: 620, y: 130, w: 190, h: 100 }, 'front program', 'fp') + '<g class="own"><path d="M668,216 V184" stroke="#6E5D8C" stroke-width="8" stroke-linecap="round"/><path d="M668,188 l64,-14" stroke="#8E78A8" stroke-width="6" stroke-linecap="round"/></g>', KP(O(0, 0)));
    s += t.line('M820,172 H924', O(0, 0), '#8FA3C4', 3, '3 10') + t.line('M820,196 C880,196 880,350 924,350', O(5, '@again'), '#8FA3C4', 3, '3 10');
    s += p(t.reqG(470, 180, 130, 'request', 'off') + t.BAD(536, 162, 14) + text(470, 236, 'lost', SM(22, 'bad')), O(0, 0, '1@same'));
    s += M.add(t.reqG(0, 0, 200, 'request', 'blue', 'retry'), [[1, '@sends', 390, 180, 10], [1, '@again', 480, 180, 500], [1, '@retry', 480, 180, 10], [2, 0, 480, 180, 10], [2, '@time', 715, 180, 420], [2, '@time', 930, 172, 420, 0]]).replace('data-on="0"', 'data-on="1"');
    F.add(2, L(2, '@answer'), t.mailG('paid', 90, 'ok'), 'M930,172 H290', 700);
    s += t.cell(330, 262, 220, 50, 'retry', O(1, '@retry', 3, ['1@retry']), 'blue', SZ(27, 'blue')) + t.cell(330, 262, 220, 50, 'one lost: cured', O(2, '@good', 3), 'ok', SZ(23, 'ok')).replace('data-on="2"', 'data-on="2"');
    // the other case: the request arrives, and the answer gets lost
    F.add(3, L(3, '@first'), t.reqG(0, 0, 130, 'request'), 'M350,180 H920', 800);
    s += M.add(t.mailG('paid', 90, 'ok'), [[3, '@answer', 870, 172, 10], [3, '@lost', 430, 180, 560], [3, '@lost', 430, 276, 300], [4, 0, 430, 276, 200, 0]]) + p(t.BAD(484, 262, 14) + text(430, 326, 'the answer is lost', SM(22, 'bad')), O(3, '@lost+800', 4));
    s += t.two(570, 268, 240, 92, 'pay two times?', 'the money is taken', O(3, '@two', 4), 'late', [25, 21]);
    // the number of the payment: the same on both
    s += t.req1(440, 222, 260, 'request', O(4, '@payment', 5), 'blue', '6120') + t.req1(440, 274, 260, 'retry', O(4, '@retry', 5), 'blue', '6120').replace('', '') + t.cell(600, 262, 240, 70, 'the same number', O(4, '@same', 5), 'ok', SZ(24, 'ok'));
    // the list of both servers
    s += part(t.hl(930, 214, 270, 78) + '<rect class="own" x="930" y="214" width="270" height="78" rx="9" fill="#fff" stroke="#84749B" stroke-width="2.200"/>' + text(950, 242, 'the list of paid numbers', { s: 'font-size:20px;font-weight:600;fill:#4A3A66' }), KP(t.now0(O(5, '@both', 0, ['5@list'])))) + part('<rect class="hl" x="944" y="250" width="242" height="34" rx="7"/>' + t.mo(954, 275, '6120 paid', 22, '#1F2A44', 600), KP(t.now0(O(5, '@number', 0, ['5@again']))));
    F.add(5, L(5, '@comes'), t.reqG(0, 0, 190, 'retry', 'blue', '6120'), 'M390,196 H820 C880,196 880,350 930,350', 800); F.add(5, L(5, '@repeat'), t.mailG('paid', 90, 'ok'), 'M930,350 C880,350 880,196 820,196 H290', 900);
    s += p(t.fingerG(1160, 268, .9), O(5, '@comes+800'));
    // what the guest sees
    s += t.sheet(80, 424, 1120, 216, O(1, 0)) + t.tx(108, 464, 'what the guest sees', O(1, 0, 3), SZ(23)) + t.tx(108, 464, 'one payment, step by step', O(3, 0, 6), SZ(23));
    var X = function (v) { return 150 + v * 250; }; s += p('<path class="own" d="M150,560 H1150" stroke="#8FA3C4" stroke-width="3" stroke-linecap="round"/>' + [0, 1, 2, 3, 4].map(function (v) { return '<path class="own" d="M' + X(v) + ',552 v16" stroke="#8FA3C4" stroke-width="3"/>' + text(X(v), 598, v + ' s', { a: 'middle', s: 'font-size:21px;fill:#4A5670' }); }).join(''), O(1, 0, 3)) + t.cell(X(0), 496, 496, 44, 'the wheel turns', O(1, 0, 3), 'q', SZ(22, 'q')) + p('<path class="own" d="M' + X(2) + ',486 V572" stroke="#B4553F" stroke-width="5" stroke-linecap="round"/>', O(1, 0, 3)) + t.cell(X(2) + 4, 496, 96, 44, 'retry', O(1, '@retry', 3), 'blue', SZ(21, 'blue')) + t.cell(X(2) + 104, 496, 150, 44, 'paid', O(2, '@paid', 3), 'ok', SZ(23, 'ok'));
    var step = function (i, a, b, o, kind) { return t.two(108 + i * 364, 492, 336, 108, a, b, o, kind, [24, 21]); };
    s += step(0, 'the request arrived', 'server 1 takes the money', O(3, '@arrived', 6)) + step(1, 'the number goes on the list', '6120 paid', O(5, '@write', 6), 'blue') + step(2, 'it comes again', 'only say “paid”, no money', O(5, '@repeat', 6), 'ok');
    s += part(t.hl(380, 452, 520, 160) + '<rect class="own" x="380" y="452" width="520" height="160" rx="16" fill="#22304F"/><circle class="own" cx="450" cy="532" r="34" fill="#fff"/><path class="own" d="M440,514 l30,18 l-30,18 Z" fill="#22304F"/><text class="own" x="508" y="588" style="font-size:21px;font-weight:560;fill:#C9D6EE">a later video</text>', KP(t.now0(O(6, '@later')))) + p('<text class="own" x="508" y="524" style="font-size:28px;font-weight:650;fill:#fff">Did he pay or not?</text>', O(6, '@did'));
    return F.out(t.end(s, 6, [M.go]), 6);
  };
})();
