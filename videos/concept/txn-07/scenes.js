/* The pictures of the steps. The places are in parts.js (V). */
(function () {
  var k = KIT, S = k.S, part = k.part, draw = k.draw, label = k.label, arrow = k.arrow, halo = k.halo, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, BAD = k.BAD, tok = k.tok, D = 22;

  S[1] = function () {
    // sentence 1: Nina and her phone, large, in the middle. Then she goes to her place at the left
    var z = 2.5, far = [470 - 122 * z, 548 - 454 * z], W = 330, x = 600, y = 176, app = k.win(x, y, W, 322, 'Wallet app', 'wallet', '#EDF1F8') + text(x + 28, y + 100, 'Lunch at a café', { c: 'k' }) + '<text x="' + (x + 28) + '" y="' + (y + 156) + '" style="font-size:44px;font-weight:650">30 euros</text><path class="rule" d="M' + (x + 28) + ',' + (y + 196) + ' H' + (x + W - 28) + '"/>';
    var s = part('<g id="n1">' + V.person() + '</g>', { on: 1, wait: '@nina', cls: 'keep plain' }) + part(label(122, 488, 'Nina'), { on: 2, wait: '@program', cls: 'keep' });
    s += part(app + '<rect x="' + (x + 28) + '" y="' + (y + 236) + '" width="' + (W - 56) + '" height="54" rx="16" fill="' + NAVY + '"/>' + text(x + W / 2, y + 271, 'Pay', { a: 'middle', s: 'fill:#fff;font-weight:650' }), { on: 1, off: '2@payment', wait: '@pays', cls: 'keep' });
    s += V.service({ on: 2, now: ['2@program'], wait: '@program' }) + part(arrow('M150,386 H174', [187, 386], NAVY), { on: 2, wait: '@program+300', cls: 'draw keep' });
    s += V.db(1, 'wallets', { on: 3, now: ['3@database'], wait: '@database' }, 122) + V.row(1, 0, 'Nina', '100 euros', { on: 3, now: [], wait: '@database+400', cls: 'keep' });
    s += V.db(2, 'payouts', { on: 4, now: ['4@another'], wait: '@another' }, 122) + V.row(2, 0, 'Café', '0 euros', { on: 4, now: [], wait: '@another+400', cls: 'keep' });
    s += V.to1('Take 30', { on: 5, now: [5], wait: '@one' }) + V.to2('Add 30', { on: 5, now: [5], wait: '@one+500' });
    var home = function () { k.morph('n1', false, [[0, [0, 0], 1, 1]]); }, start = function () { k.morph('n1', false, [[0, far, z, 1]]); };
    return { s: s, dy: D, go: { 0: start, 1: start, 2: function (mv) { var t = k.when(2, '@payment'); k.morph('n1', mv, [[0, far, z, 1], [t, far, z, 1, 'cubic-bezier(.45,0,.2,1)'], [t + 900, [0, 0], 1, 1]]); }, 3: home, 4: home, 5: home } };
  };

  S[2] = function () {
    var on = { on: 1 }, s = V.user(on) + V.service(on) + V.db(1, 'wallets', on, 122) + V.db(2, 'payouts', on, 122);
    s += V.row(1, 0, 'Nina', '100 euros', { on: 1, off: '1@thirty', cls: 'keep' }) + V.row(1, 0, 'Nina', '70 euros', { on: 1, now: [1, '5@nina'], wait: '@thirty' });
    s += V.row(2, 0, 'Café', '0 euros', { on: 1, now: ['5@got'] });
    s += V.to1('Take 30', { on: 1, off: 3, now: [1], wait: '@takes' }) + V.s1('Final', 'ok', { on: 1, now: [1, 2], wait: '@commits' });
    s += V.to2('Add 30', { on: 3, off: '4@breaks', now: [3], wait: '@adds' }) + part(arrow('M494,432 H506 q14,0 14,14 V461 q0,14 14,14 H590', null, BAD) + '<path class="wire" d="M664,475 H714" stroke="' + BAD + '" stroke-width="2.4"/>' + k.cross(627, 475), { on: 4, now: [4], wait: '@breaks', cls: 'keep' });
    s += V.s2('Lost', 'bad', { on: 4, now: ['4@commit', '5@got'], wait: '@commit' });
    s += part(label(624, 340, 'No error'), { on: 6, now: [6], wait: '@no' });
    return { s: s, dy: D };
  };

  S[3] = function () {
    var s = V.agency({ on: 4, now: ['4@agent', 5], wait: '@agent' }) + V.agent({ on: 4, wait: '@agent' }) + V.desk({ on: 4, wait: '@agent' });
    // sentence 1: Nina, her suitcase and a picture of the sea, large. Then she goes to the place where the agency opens around her
    var z = 2.1, far = [452 - 226 * z, 540 - 408 * z], sea = '<defs><clipPath id="sea3"><rect x="648" y="168" width="371" height="278" rx="10"/></clipPath></defs><rect x="632" y="152" width="403" height="310" rx="20" fill="#fff" stroke="#C9D1DF" stroke-width="1.2"/><g clip-path="url(#sea3)">' + TRAVEL.sea(648, 168, 371, 278) + '<path d="M700,446 L812,168 h76 L776,446 Z" fill="#fff" fill-opacity=".14"/></g>';
    s += part('<g id="n3">' + draw('Suitcase', 188, 400, 1.18) + draw('Figure', 226, 408, 1.18, k.CAST.Nina) + '</g>', { on: 1, wait: '@nina', cls: 'keep plain' }) + part(label(226, 452, 'Nina'), { on: 2, off: '4@agent', now: [3], wait: '@needs' });
    s += part('<g filter="url(#lift1)">' + sea + '</g>', { on: 1, off: '2@seat', wait: '@sea', cls: 'keep' });
    s += V.air({ on: 2, now: ['2@seat', 3, '6@airline'], wait: '@seat' }) + V.hotel({ on: 2, now: ['2@room', 3, '6@hotel'], wait: '@room' });
    s += part(label(0, 150, 'Airline', null, { left: V.X }), { on: 2, now: ['2@seat', '6@airline'], wait: '@seat' }) + part(label(0, 404, 'Hotel', null, { left: V.X }), { on: 2, now: ['2@room', '6@hotel'], wait: '@room' });
    s += part(label(0, 166, 'Travel agent', null, { left: 96 }), { on: 4, now: ['4@agent', 5], wait: '@agent' }) + part(label(0, 166, 'Payment service', null, { left: 272, icon: 'serve' }), { on: 5, now: ['5@payment'], wait: '@payment' });
    s += part(label(0, 198, 'wallets', null, { left: V.X, icon: 'data' }), { on: 6, now: ['6@databases'], wait: '@airline+300' }) + part(label(0, 452, 'payouts', null, { left: V.X, icon: 'data' }), { on: 6, now: ['6@databases'], wait: '@hotel+300' });
    var home = function () { k.morph('n3', false, [[0, [0, 0], 1, 1]]); }, start = function () { k.morph('n3', false, [[0, far, z, 1]]); };
    return { s: s, dy: D, go: { 0: start, 1: start, 2: function (mv) { k.morph('n3', mv, [[0, far, z, 1], [250, far, z, 1, 'cubic-bezier(.45,0,.2,1)'], [1100, [0, 0], 1, 1]]); }, 3: home, 4: home, 5: home, 6: home } };
  };

  S[4] = function () {
    var on = { on: 1 }, s = V.agency(on) + V.agent({ on: 1, off: '1@call' }) + V.agent({ on: 1, wait: '@call' }, { pose: 'call', flip: 0 }) + V.desk(on) + V.nina({ on: 1, now: ['3@nina'] }) + V.air(on) + V.hotel(on) + V.names();
    s += V.to1('Buy the seat', { on: 1, off: 3, now: [1], wait: '@buy' }) + V.seat({ on: 1, wait: '@seat+300' }, GREEN) + V.s1('Seat: paid', 'ok', { on: 1, now: [1, '3@seat'], wait: '@seat+300' });
    s += V.to2('One room?', { on: 1, off: 3, now: ['1@call'], wait: '@call' }) + V.from2('No', { on: 2, off: 3, now: [2], wait: '@full' }, BAD) + V.s2('Hotel is full', 'bad', { on: 2, now: [2, '3@room'], wait: '@full' });
    s += V.stat(V.X, 248, 'No refund', 'bad', { on: 4, now: [4], wait: '@refund' });
    return { s: s, dy: D };
  };

  S[5] = function () {
    var on = { on: 1 }, s = V.agency({ on: 1, now: [1] }) + V.agent({ on: 1, off: '2@calls' }) + V.agent({ on: 2, wait: '@calls' }, { pose: 'call', flip: 0 }) + V.desk(on) + V.nina(on) + V.air(on) + V.hotel(on) + V.names();
    s += V.to1('Hold a seat?', { on: 2, off: 4, now: [2], wait: '@hold' }) + V.from1('Yes', { on: 3, off: 4, now: [3], wait: '@yes' }) + V.seat({ on: 3, wait: '@marks' }) + V.held(1, 'Held', '', { on: 3, now: ['3@held', '6@seat'], wait: '@held' }, 1);
    s += V.to2('Hold a room?', { on: 4, off: 6, now: [4], wait: '@hold' }) + V.from2('Yes', { on: 5, off: 6, now: [5], wait: '@yes' }) + V.key({ on: 5, wait: '@marks' }) + V.held(2, 'Held', '', { on: 5, now: ['5@held', '6@room'], wait: '@held' }, 1);
    return { s: s, dy: D };
  };

  S[6] = function () {
    var on = { on: 1 }, s = V.agency(on) + V.agent({ on: 1, off: '4@calls' }) + V.agent({ on: 4, wait: '@calls' }, { pose: 'call', flip: 0 }) + V.desk({ on: 1, off: '2@writes' }) + V.desk({ on: 2, wait: '@writes' }, 1) + V.nina(on) + V.air(on) + V.hotel(on) + V.names();
    s += V.seat({ on: 1, off: '5@final' }) + V.key({ on: 1, off: '5@final' }) + V.seat({ on: 5, wait: '@final' }, GREEN) + V.key({ on: 5, wait: '@final' }, GREEN);
    s += V.held(1, 'Held', '', { on: 1, off: '5@final' }, 1) + V.held(2, 'Held', '', { on: 1, off: '5@final' }, 1) + V.s1('Final', 'ok', { on: 5, now: [5], wait: '@final' }) + V.s2('Final', 'ok', { on: 5, now: [5], wait: '@final' });
    s += V.from1('Yes', { on: 1, off: '2@writes', now: [1], wait: '@two' }) + V.from2('Yes', { on: 1, off: '2@writes', now: [1], wait: '@two+200' });
    s += V.book('Office book', { on: 2, wait: '@writes' }) + V.line('Nina: confirmed', { on: 2, now: ['2@nina', 3], wait: '@nina' }) + part(label(0, 592, 'The decision', null, { left: 472 }), { on: 3, now: [3], wait: '@decision' });
    s += V.to1('Please confirm', { on: 4, now: ['4@airline'], wait: '@airline' }) + V.to2('Please confirm', { on: 4, now: ['4@airline'], wait: '@hotel' });
    return { s: s, dy: D };
  };

  S[7] = function () {
    var on = { on: 1 }, s = V.agency(on) + V.agent({ on: 1, off: '3@calls' }) + V.agent({ on: 3, wait: '@calls' }, { pose: 'call', flip: 0 }) + V.desk(on) + V.nina({ on: 1, now: [4] }) + V.air(on) + V.hotel(on) + V.names();
    s += V.seat({ on: 1, off: '3@free' }) + V.held(1, 'Held', '', { on: 1, off: '3@free' }, 1) + V.s1('Free again', 'ok', { on: 3, now: ['3@free'], wait: '@free' });
    s += V.s2('Hotel is full', 'bad', { on: 1, now: ['1@full'], wait: '@full' }) + V.from2('No', { on: 1, off: 3, now: ['1@no'], wait: '@no' }, BAD);
    s += V.book('Office book', { on: 2, wait: '@writes' }) + V.line('No line', { on: 2, now: ['2@no'], wait: '@no' });
    s += V.to1('Free the seat', { on: 3, off: 5, now: [3], wait: '@please' }) + V.stat(472, 592, 'No money lost', 'ok', { on: 4, now: ['4@lost'], wait: '@lost' });
    s += part(label(624, 360, 'All, or nothing'), { on: 5, now: [5], wait: '@all' });
    return { s: s, dy: D };
  };

  S[8] = function () {
    var s = V.user({ on: 1 }) + V.service({ on: 1, now: ['2@payment'], wait: '@same' }) + V.db(1, 'wallets', { on: 1, wait: '@payment' }) + V.db(2, 'payouts', { on: 1, wait: '@payment+200' });
    s += V.row(1, 0, 'Nina', '100 euros', { on: 1, off: '8@commit', wait: '@payment+200', cls: 'keep' }) + V.row(2, 0, 'Café', '0 euros', { on: 1, off: '8@commit', wait: '@payment+400', cls: 'keep' });
    s += V.row(1, 1, 'Lock', 'none', { on: 1, off: '4@saves', wait: '@payment+200', cls: 'keep' }) + V.row(2, 1, 'Lock', 'none', { on: 1, off: '5@same', wait: '@payment+400', cls: 'keep' });
    s += part(label(338, 262, 'Coordinator'), { on: 2, now: ['2@coordinator', 6], wait: '@coordinator' });
    s += V.to1('Prepare', { on: 3, off: 5, now: [3], wait: '@asks' }) + V.row(1, 1, 'On disk', '−30', { on: 4, off: '8@commit', now: ['4@saves'], wait: '@saves' }) + V.lock(1, 0, { on: 4, off: '8@commit', wait: '@locked' }) + V.s1('Locked', '', { on: 4, off: '8@commit', now: ['4@locked'], wait: '@locked' }, 1) + V.from1('Yes', { on: 4, off: 5, now: ['4@yes'], wait: '@yes' });
    s += V.to2('Prepare', { on: 5, off: 6, now: [5], wait: 100 }) + V.row(2, 1, 'On disk', '+30', { on: 5, off: '8@commit', now: [5], wait: '@same' }) + V.lock(2, 0, { on: 5, off: '8@commit', wait: '@same+300' }) + V.s2('Locked', '', { on: 5, off: '8@commit', now: [5], wait: '@same+300' }, 1) + V.from2('Yes', { on: 5, off: 6, now: [5], wait: '@yes', soft: 1 });
    s += V.book('Log on disk', { on: 6, now: [6], wait: '@log' }) + V.line('txf-1 COMMIT', { on: 7, now: [7], wait: '@commit' }, 1);
    s += V.to1('Commit', { on: 8, now: [8], wait: '@tells' }) + V.to2('Commit', { on: 8, now: [8], wait: '@tells+200' });
    s += V.row(1, 0, 'Nina', '70 euros', { on: 8, now: [8], wait: '@commit' }) + V.row(2, 0, 'Café', '30 euros', { on: 8, now: [8], wait: '@commit' }) + V.row(1, 1, 'Lock', 'none', { on: 8, wait: '@commit+300' }) + V.row(2, 1, 'Lock', 'none', { on: 8, wait: '@commit+300' }) + V.s1('Final', 'ok', { on: 8, now: [8], wait: '@commit+300' }) + V.s2('Final', 'ok', { on: 8, now: [8], wait: '@commit+300' });
    return { s: s, dy: D };
  };

  S[9] = function () {
    var s = '', y = 196, h = 300, w = 340, X = [96, 470, 844], cy = y + h / 2;
    s += part('<text x="640" y="150" text-anchor="middle" style="font-size:40px;font-weight:650">Two-phase commit</text>', { on: 1, wait: '@two', cls: 'keep' });
    s += part('<rect class="hl" x="' + (X[0] - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="26"/>' + k.win(X[0], y, w, h) + text(X[0] + 28, y + 46, 'Phase one', { c: 'k' }) + text(X[0] + 28, y + 82, 'Prepare', { s: 'font-size:30px;font-weight:650' }), { on: 2, now: [2], wait: '@phase', cls: 'keep' });
    s += part(text(X[0] + 28, y + 122, 'Each side promises'), { on: 2, wait: '@promise', cls: 'keep' }) + V.stat(X[0] + 28, y + 176, 'wallets: yes', 'ok', { on: 2, now: [2], wait: '@promise' }) + V.stat(X[0] + 28, y + 232, 'payouts: yes', 'ok', { on: 2, now: [2], wait: '@promise+250' });
    s += part('<rect class="hl" x="' + (X[2] - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="26"/>' + k.win(X[2], y, w, h) + text(X[2] + 28, y + 46, 'Phase two', { c: 'k' }) + text(X[2] + 28, y + 82, 'Commit', { s: 'font-size:30px;font-weight:650' }), { on: 3, now: [3], wait: '@phase', cls: 'keep' });
    s += part(text(X[2] + 28, y + 122, 'Each side keeps it'), { on: 3, wait: '@keeps', cls: 'keep' }) + V.stat(X[2] + 28, y + 176, 'wallets: final', 'ok', { on: 3, now: [3, 5], wait: '@promise' }) + V.stat(X[2] + 28, y + 232, 'payouts: final', 'ok', { on: 3, now: [3, 5], wait: '@promise+250' });
    s += part('<g transform="translate(640 ' + (cy + 20) + ')"><path class="halo glow" d="M' + k.P.at(0, 0, k.P.ringUV(-46, 46, -62, 62, 22), 0).map(function (q) { return q[0].toFixed(1) + ',' + q[1].toFixed(1); }).join(' L') + ' Z"/></g>' + draw('OfficeBook', 640, cy + 14, 1.12, { wrote: 1 }), { on: 1, now: [4, 5], wait: '@method', cls: 'keep' }) + part(label(640, y + 26, 'One line in the log'), { on: 4, now: ['4@one'], wait: '@one' });
    s += part(label(640, y + h - 14, 'Commit point'), { on: 5, now: [5], wait: '@commit' });
    s += part(arrow('M110,552 H1156', [1170, 552], '#8793AC', { w: 2 }) + text(640, 588, 'Time', { a: 'middle', c: 'k' }), { on: 2, wait: '@phase+400', cls: 'draw keep' }) + part('<circle cx="640" cy="552" r="8" fill="' + NAVY + '" stroke="#fff" stroke-width="3"/>', { on: 5, wait: '@commit', cls: 'keep' });
    return { s: s, dy: 6 };
  };

  S[10] = function () {
    var K = tok.k, G = tok.s, N = tok.n, X = 96, W = 764, s = k.code(X, 128, W, 'psql, database wallets', [
      [K('BEGIN') + ';'],
      [K('UPDATE') + ' wallets ' + K('SET') + ' balance_minor =', ['3@update']],
      ['  balance_minor - ' + N('3000') + ' ' + K('WHERE') + ' id = ' + G("'w-17'") + ';', ['3@update']],
      [K('PREPARE TRANSACTION') + ' ' + G("'txf-1@wallets'") + ';', ['1@each', '3@prepare']],
      [K('SELECT') + ' balance_minor ' + K('FROM') + ' wallets ' + K('WHERE') + ' id = ' + G("'w-17'") + ';', ['4@read']],
      [K('COMMIT PREPARED') + ' ' + G("'txf-1@wallets'") + ';', ['1@each', 5]],
      [K('SELECT') + ' balance_minor ' + K('FROM') + ' wallets ' + K('WHERE') + ' id = ' + G("'w-17'") + ';', [6]]], { on: 1, step: 150 });
    var x = 896, w = 288, big = function (a, b, o) { return part('<rect class="hl" x="' + (x + 12) + '" y="194" width="' + (w - 24) + '" height="112" rx="14"/><text class="mono" x="' + (x + 28) + '" y="242" style="font-size:36px">' + a + '</text>' + text(x + 28, 282, b), o); };
    s += part(k.paper(x, 128, w, 196, 'Nina', '#5E9698'), { on: 2, wait: '@nina', cls: 'keep' }) + big('10000', 'cents = 100 euros', { on: 2, off: '5@final', now: [2, '4@still'], wait: '@hundred' }) + big('7000', 'cents = 70 euros', { on: 5, now: [6], wait: '@final' });
    s += V.stat(x, 366, 'Yes vote', 'ok', { on: 3, now: ['3@yes'], wait: '@yes' }) + V.stat(x, 418, 'Waits on disk', '', { on: 4, off: '5@final', now: ['4@waits'], wait: '@waits' }, 1) + V.stat(x, 418, 'Final', 'ok', { on: 5, now: [5], wait: '@final' });
    return { s: s, dy: 10 };
  };

  S[11] = function () {
    var on = { on: 1 }, s = V.agency(on) + V.agent({ on: 1, off: '1@ill' }) + V.agent({ on: 4, wait: '@colleague' }, Object.assign({}, V.MATE, { long: 0 })) + V.desk(on) + V.nina(on) + V.air({ on: 1, now: [2, 3] }) + V.hotel({ on: 1, now: [2] }) + V.names();
    s += V.seat(on) + V.key(on) + V.held(1, 'Held', '', { on: 1, now: ['2@seat'] }, 1) + V.held(2, 'Held', '', { on: 1, now: ['2@room'] }, 1);
    s += V.from1('Yes', { on: 1, off: 2, now: [], cls: 'keep' }) + V.from2('Yes', { on: 1, off: 2, now: [], cls: 'keep' });
    s += V.stat(96, 166, 'The agent is ill', 'bad', { on: 1, off: '4@colleague', now: [1], wait: '@ill' }) + part(label(0, 166, 'A colleague', null, { left: 96 }), { on: 4, now: ['4@colleague'], wait: '@colleague' });
    s += part(label(0, 248, 'Sell, or free?', null, { left: V.X - 12 }), { on: 3, off: 5, now: ['3@decide'], wait: '@decide' }) + part('<path class="wire dash" d="M724,262 H664 M590,262 H566 q-14,0 -14,14 V378 q0,14 -14,14 H508" stroke="' + BAD + '" stroke-width="2.4"/>' + k.cross(627, 262), { on: 3, off: 4, now: ['3@cannot#2'], wait: '@cannot#2', cls: 'keep' });
    s += V.book('Office book', { on: 4, wait: '@opens' }) + V.line('?', { on: 4, off: '5@line', now: [4], wait: '@opens+300' }) + V.line('Nina: confirmed', { on: 5, off: '6@line', now: [5], wait: '@line' }) + V.line('No line', { on: 6, now: [6], wait: '@line' });
    s += V.stat(472, 556, 'Line: confirm', 'ok', { on: 5, now: ['5@confirms'], wait: '@confirms' }) + V.stat(472, 604, 'No line: free', 'bad', { on: 6, now: ['6@frees'], wait: '@frees' });
    return { s: s, dy: D };
  };

  S[12] = function () {
    var on = { on: 1 }, s = V.user(on) + V.service({ on: 1, now: [6] }) + V.db(1, 'wallets', { on: 1, now: ['3@database'] }) + V.db(2, 'payouts', { on: 1, now: ['3@database'] });
    s += V.stat(196, 262, 'Stopped', 'bad', { on: 1, off: '6@starts', now: [] }) + V.stat(196, 262, 'Started again', 'ok', { on: 6, now: ['6@starts'], wait: '@starts' });
    s += V.row(1, 0, 'Nina', '100 euros', { on: 1, cls: 'keep' }) + V.row(2, 0, 'Café', '0 euros', { on: 1, cls: 'keep' }) + V.row(1, 1, 'On disk', '−30', { on: 1, cls: 'keep' }) + V.row(2, 1, 'On disk', '+30', { on: 1, cls: 'keep' }) + V.lock(1, 0, { on: 1 }) + V.lock(2, 0, { on: 1 });
    s += V.s1('In doubt', '', { on: 1, now: ['1@doubt'], wait: '@doubt' }) + V.s2('In doubt', '', { on: 1, now: ['1@doubt'], wait: '@doubt' }) + V.stat(V.X, 248, 'Locked', '', { on: 3, now: ['3@lock'], wait: '@lock' }, 1) + V.stat(V.X, 502, 'Locked', '', { on: 3, now: ['3@lock'], wait: '@lock' }, 1);
    s += V.stat(472, 556, 'Hotel: one day', '', { on: 2, off: 4, now: [2], wait: '@hotel' }) + V.stat(472, 604, 'Database: no end', 'bad', { on: 3, off: 4, now: [3], wait: '@keeps' });
    s += part('<rect class="sheet" x="96" y="542" width="612" height="78" rx="18"/>' + text(122, 575, 'The next payment', { c: 'k' }) + '<text class="mono" x="122" y="605" style="fill:#8E4636">55P03: lock not available</text>', { on: 4, off: 6, now: [], wait: '@next', cls: 'keep' }) + V.stat(542, 581, '0.3 seconds', '', { on: 5, off: 6, now: ['5@time'], wait: '@time' });
    s += V.book('Log on disk', { on: 6, wait: '@log' }) + V.line('txf-1 ?', { on: 6, now: ['6@reads'], wait: '@log+200' }, 1) + V.stat(472, 556, 'Line: commit', 'ok', { on: 6, now: ['6@commits'], wait: '@commits' }) + V.stat(472, 604, 'No line: cancel', 'bad', { on: 6, now: ['6@cancels'], wait: '@cancels' });
    return { s: s, dy: D };
  };

  S[13] = function () {
    var x = 96, y = 142, w = 1088, H = 82, c = [x + 32, x + 330, x + 726], s = part('<rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + (74 + 4 * H) + '" rx="20"/>' + text(c[1], y + 46, 'Two-phase commit', { s: 'font-weight:650;font-size:26px' }) + '<path class="rule" d="M' + (x + 24) + ',' + (y + 72) + ' H' + (x + w - 24) + '"/>', { on: 1, cls: 'keep' });
    s += part(text(c[2], y + 46, 'Saga', { s: 'font-weight:650;font-size:26px' }), { on: 4, wait: '@saga', cls: 'keep' });
    var row = function (i, name, o) { var ry = y + 74 + H * (i + .5); return part((i ? '<path class="rule" d="M' + (x + 24) + ',' + (ry - H / 2) + ' H' + (x + w - 24) + '"/>' : '') + text(c[0], ry + 8.2, name, { c: 'k' }), Object.assign({ cls: 'keep' }, o)); };
    var cell = function (i, j, t, o) { var ry = y + 74 + H * (i + .5); return part(k.hi(c[j] - 16, ry, j === 1 ? 372 : 346) + text(c[j], ry + 8.2, t), o); };
    s += row(0, 'Locked rows', { on: 1, wait: '@rows' }) + cell(0, 1, 'Until phase two ends', { on: 1, now: [1], wait: '@until' }) + cell(0, 2, 'Only for a short time', { on: 5, now: ['5@locks'], wait: '@locks' });
    s += row(1, 'It needs', { on: 2, wait: '@needs' }) + cell(1, 1, 'Databases that can prepare', { on: 2, now: [2], wait: '@database' }) + cell(1, 2, 'A refund for a failure', { on: 4, now: ['4@refund'], wait: '@refund' });
    s += row(2, 'Separate services', { on: 3, wait: '@separate' }) + cell(2, 1, 'Often not possible', { on: 3, now: [3], wait: '@cannot' }) + cell(2, 2, 'Yes', { on: 4, now: ['4@each'], wait: '@each' });
    s += row(3, 'People see', { on: 5, wait: '@people' }) + cell(3, 1, 'All, or nothing', { on: 5, wait: '@people' }) + cell(3, 2, 'Maybe a half payment', { on: 5, now: ['5@half'], wait: '@half' });
    return { s: s, dy: 8 };
  };

  S[14] = function () {
    var a = { on: 1, off: 5 }, s = V.agency({ on: 1, off: 5, now: [3] }) + V.agent(a) + V.desk({ on: 1, off: '3@written' }) + V.desk({ on: 3, off: 5, wait: '@written' }, 1) + V.nina(a) + V.air({ on: 1, off: 5, now: [2, 4] }) + V.hotel({ on: 1, off: 5, now: [2, 4] }) + V.names({ off: 5 });
    s += V.seat({ on: 2, off: '4@commit', wait: '@promise' }) + V.key({ on: 2, off: '4@commit', wait: '@promise' }) + V.held(1, 'Promise', '', { on: 2, off: '4@commit', now: [2], wait: '@promise' }, 1) + V.held(2, 'Promise', '', { on: 2, off: '4@commit', now: [2], wait: '@promise' }, 1);
    s += V.book('Office book', { on: 3, off: 5, wait: '@written' }) + V.line('Nina: confirmed', { on: 3, off: 5, now: [3], wait: '@line' }) + part(label(0, 592, 'The decision', null, { left: 472 }), { on: 3, off: 5, now: [3], wait: '@decides' });
    s += V.seat({ on: 4, off: 5, wait: '@commit' }, GREEN) + V.key({ on: 4, off: 5, wait: '@commit' }, GREEN) + V.s1('Commit', 'ok', { on: 4, off: 5, now: [4], wait: '@commit' }) + V.s2('Commit', 'ok', { on: 4, off: 5, now: [4], wait: '@commit' });
    s += k.code(260, 190, 760, 'Ask your database', [[tok.k('SELECT') + ' gid, database', [5]], [tok.k('FROM') + ' pg_prepared_xacts ' + tok.k('ORDER BY') + ' gid;', [5]]], { on: 5, wait: 100 });
    s += part(label(640, 430, 'Then read the log of the coordinator', null, {}), { on: 6, now: [6], wait: '@read' });
    return { s: s, dy: D };
  };
})();
