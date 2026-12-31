/* Steps 9 to 17: the bug, the full job, the three things of a server, one line to connect, when to use MCP, dos and don'ts, the whole picture. */
(function () {
  var k = KIT, S = k.S, t = k.h7, KP = t.KP, B = { s: t.bold }, part = k.part, draw = k.draw, label = k.label, arrow = k.arrow, halo = k.halo, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, BAD = k.BAD, LOC = k.C3.LOC, GIT = k.C3.GIT, CLI = k.C3.CLI;
  var C = k.tokd;      // the colours of Islands Dark
  // a sheet with two lines: a name and what it means. c: the colour of its edge; f: the look of the second line
  function duo(x, y, w, a, b, o, c, f, o2) {
    [a, b].forEach(function (q, i) { if (k.tw(q) + (i ? 42 : 48) > w) throw new Error('card too narrow: ' + q); });
    return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v74" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 24, y + 39, a, B), KP(o)) + part(text(x + 24, y + 73, b, f || { c: 'k' }), KP(o2 || Object.assign({}, o, { now: [] })));
  }

  // step 9: the rule as a row of days, and the customer on day two
  S[9] = function () {
    var s = '', X = 96, W = 260, G = 276, Y = 296;
    s += t.card(X, 116, 536, ['Issue 42', 'I paid two days late, and you took a fee.'], { on: 1, now: ['1@bug'], wait: 0 });
    s += t.txt(X, Y - 22, 'The rule of the company', { on: 1, wait: '@rule' }, B);
    [0, 1, 2, 3].forEach(function (i) { var x = X + i * G, free = i < 2, b = free ? 2 : 3; s += part('<rect class="hl" x="' + (x - 6) + '" y="' + (Y - 6) + '" width="' + (W + 12) + '" height="112" rx="15"/><rect x="' + x + '" y="' + Y + '" width="' + W + '" height="100" rx="11" fill="' + (free ? '#E3EFE3' : '#F6E9E3') + '" stroke="' + (free ? '#7FA487' : '#C79C8C') + '" stroke-width="1.6"/>' + text(x + W / 2, Y + 40, ['1 day late', '2 days late', '3 days late', '4 days late'][i], { a: 'middle' }), KP({ on: free ? 1 : 3, now: free ? ['2@' + ['one', 'two'][i]] : i === 2 ? ['3@three'] : [], wait: free ? k.when(1, '@rule', 0) + 300 + i * 200 : i === 2 ? '@three' : '@pays' })) + part(text(x + W / 2, Y + 78, free ? 'Free' : '$25', Object.assign({ a: 'middle' }, free ? t.G : t.BAD)), KP({ on: b, now: [], wait: free ? '@free' : '@twenty' })); });
    s += t.who('Leo', X + G + W / 2, 556, 1.25, { on: 4, now: ['4@customer'], wait: '@customer' }, {}, 'Customer');
    s += t.card(X + 2 * G - 26, 446, 268, ['The rule says', 'Pay $0'], { on: 4, now: ['4@zero'], wait: '@zero' }, '#7FA487') + t.card(X + 3 * G - 8, 446, 268, ['The bill app took', '$25'], { on: 5, now: ['5@took'], wait: '@took' }, '#C07F6E') + t.no(X + 3 * G + 226, 494, { on: 5, wait: '@took+300' });
    return { s: s, dy: 6 };
  };

  // steps 10 and 11: the list of questions with its answers at the left, one question at a time at the right
  var LX = 96, LW = 452, LY = 112, RH = 92, QS = [['What does the customer say?', '2 days late, but a fee', 'github'], ['Is this true?', 'Yes: 2 days late, $25', 'data'], ['Why did it take the fee?', 'The code starts on day 2', 'code'], ['Does the bill app work?', 'Yes: no fee', 'playwright'], ['Is the change good?', 'Yes: a teammate agrees', 'chat']];
  // num: the number; q: the question; who: the sign of the helper; ans: the answer with its tick. Each is [beat, word]
  var list = function (rows) {
    var s = part('<rect class="sheet" x="' + LX + '" y="' + LY + '" width="' + LW + '" height="' + (5 * RH + 16) + '" rx="12"/>', KP({ on: 0 }));
    rows.forEach(function (r, i) { var y = LY + 8 + i * RH; s += (i ? part('<path d="M' + (LX + 22) + ',' + y + ' H' + (LX + LW - 22) + '" stroke="#E3E7EF" stroke-width="1.6"/>', KP({ on: 0 })) : '');
      s += part('<rect class="hl" x="' + (LX + 9) + '" y="' + (y + 7) + '" width="' + (LW - 18) + '" height="' + (RH - 14) + '" rx="9"/><circle cx="' + (LX + 34) + '" cy="' + (y + 34) + '" r="17" fill="#EDF1F8" stroke="#8DA3C4" stroke-width="1.6"/>' + text(LX + 34, y + 42.4, i + 1, { a: 'middle', s: t.bold }), KP({ on: r.num ? r.num[0] : 0, wait: r.num ? r.num[1] : 0, now: r.now || [] }));
      if (r.q) s += t.txt(LX + 62, y + 42, QS[i][0], { on: r.q[0], wait: r.q[1] }, B) + part(k.icon(QS[i][2], LX + LW - 28, y + 33), KP({ on: r.who[0], wait: r.who[1] })) + t.txt(LX + 62, y + 74, QS[i][1], { on: r.ans[0], wait: r.ans[1] }, { c: 'k' }) + t.ok(LX + LW - 29, y + 66, { on: r.ans[0], wait: r.ans[1] }); });
    return s;
  };
  var AX = 628, WX = 932, WW = 252, TY = 172, PX = 566, PW = 618, PY = 292;
  var host = function () { return part('<rect class="hl" x="' + (AX - 72) + '" y="112" width="144" height="150" rx="16"/>' + t.tool('term', AX, TY - 6, 1.05) + text(AX, TY + 70, 'Claude Code', { a: 'middle' }), KP({ on: 0 })); };
  // the arrow with the request, who gets it, and the green arrow with the answer
  var ask = function (o, name, col, sign, req, w, back) { var on = { on: o[0], off: o[1] }, f = function (z) { return Object.assign({}, on, z); }; return t.block(WX, TY - 40, WW, 80, name, col[0], col[1], f({ now: [o[0] + w], wait: w }), sign) + t.ar('M698,' + (TY - 18) + ' H' + (WX - 24), [WX - 12, TY - 18], f({ now: [o[0] + w], wait: w })) + part(text(812, TY - 32, req, { a: 'middle' }), f({ now: [o[0] + w], wait: w })) + (back ? t.ar('M' + (WX - 12) + ',' + (TY + 20) + ' H710', [698, TY + 20], f({ now: [o[0] + back], wait: back }), GREEN, { a: 180 }) + part(text(812, TY + 52, 'Answer', { a: 'middle' }), f({ now: [], wait: back })) : ''); };
  var DEF = C.k('def') + ' ' + C.f('late_fee') + '(days_late):', OLD = '    ' + C.k('if') + ' days_late &gt;= ' + C.n('2') + ':', NEW = '    ' + C.k('if') + ' days_late &gt; ' + C.n('2') + ':', RET = '        ' + C.k('return') + ' ' + C.n('25'), LN = function (i) { return PY + 78 + i * 38; }, GREY = ['#F1F3F7', '#AEB8CB'];

  S[10] = function () {
    var s = list([{ now: [2], num: [1, '@five'], q: [2, '@what'], who: [3, '@github'], ans: [3, '@comes'] }, { now: [4], num: [1, '@five+200'], q: [4, '@is'], who: [5, '@database'], ans: [5, '@fee'] }, { now: [6], num: [1, '@five+400'], q: [6, '@why'], who: [7, '@file'], ans: [8, '@bug'] }, { num: [1, '@five+600'] }, { num: [1, '@five+800'] }]) + host();
    s += ask([3, 4], 'GitHub server', GIT, 'github', 'Read issue 42', '@github', '@comes') + t.win(PX, PY, PW, 200, 'Issue 42', 'github', { on: 3, off: 4, now: ['3@text'], wait: '@text' }) + t.txt(PX + 28, PY + 104, 'I paid two days late,', { on: 3, off: 4, wait: '@text' }) + t.txt(PX + 28, PY + 146, 'and you took a fee.', { on: 3, off: 4, wait: '@text+300' });
    s += ask([5, 6], 'Database server', LOC, 'data', 'Find the payment', '@database', '@it') + t.win(PX, PY, PW, 200, 'Test database', 'data', { on: 5, off: 6, now: ['5@true'], wait: '@it' }) + t.row(PX, PY + 108, PW, 'Days late', '2', { on: 5, off: 6, now: ['5@two'], wait: '@two' }) + t.row(PX, PY + 160, PW, 'Fee', '$25', { on: 5, off: 6, now: ['5@fee'], wait: '@fee' }, t.BAD);
    // 3: the code, with no server
    s += t.block(WX, TY - 40, WW, 80, 'File: fees.py', GREY[0], GREY[1], { on: 7, now: ['7@code', '7@file'], wait: '@code' }, 'code') + t.ar('M698,' + TY + ' H' + (WX - 24), [WX - 12, TY], { on: 7, now: ['7@opens'], wait: '@opens' }) + part(text(812, TY - 14, 'Open the file', { a: 'middle' }), { on: 7, now: ['7@opens'], wait: '@opens' }) + part(text(812, TY + 34, 'No server', { a: 'middle' }), { on: 7, now: ['7@no'], wait: '@no' });
    s += t.ide(PX, PY, PW, 190, 'fees.py', { on: 7, wait: '@file' }) + t.src(PX + 12, LN(0), PW - 24, 1, DEF, { on: 7, wait: '@file' }) + part('<rect x="' + (PX + 12) + '" y="' + (LN(1) - 16) + '" width="' + (PW - 24) + '" height="32" rx="5" fill="#4A2B2D"/>', { on: 8, cls: 'code dark', wait: '@code' }) + t.src(PX + 12, LN(1), PW - 24, 2, OLD, { on: 7, now: ['8@code'], wait: '@file+200' }, 'bad') + t.src(PX + 12, LN(2), PW - 24, 3, RET, { on: 7, wait: '@file+400' });
    s += t.card(PX, 520, 300, ['The code', 'Fee from day 2'], { on: 8, now: ['8@two'], wait: '@starts' }, '#C07F6E') + t.card(PX + 318, 520, 300, ['The rule', 'Fee from day 3'], { on: 8, now: ['8@rule'], wait: '@rule' }, '#7FA487');
    return { s: s, dy: 4 };
  };

  S[11] = function () {
    var z = [0, 0], old = { q: z, who: z, ans: z }, TX = PX + PW - 84;
    var s = list([old, old, old, { now: [3], num: z, q: [3, '@does'], who: [4, '@browser'], ans: [4, '@no'] }, { now: [5, '8@yes'], num: z, q: [5, '@is'], who: [5, '@teammate'], ans: [8, '@yes'] }]) + host();
    s += t.block(WX, TY - 40, WW, 80, 'File: fees.py', GREY[0], GREY[1], { on: 0, off: 3, now: ['1@file'] }, 'code') + t.ar('M698,' + TY + ' H' + (WX - 24), [WX - 12, TY], { on: 1, off: 3, now: ['1@changes'], wait: '@changes' }) + part(text(812, TY - 14, 'Change one line', { a: 'middle' }), { on: 1, off: 3, now: ['1@changes'], wait: '@changes' });
    s += t.ide(PX, PY, PW, 212, 'fees.py', { on: 0, off: 3 }) + t.src(PX + 12, LN(0), PW - 24, 1, DEF, { on: 0, off: 3, now: [] }) + t.src(PX + 12, LN(1), PW - 24, 2, OLD, { on: 0, off: '1@line', now: [] }, 'bad') + t.src(PX + 12, LN(1), PW - 24, 2, OLD, { on: 1, off: 3, now: [], wait: '@line' }, 'del') + t.src(PX + 12, LN(2), PW - 24, 3, RET, { on: 0, off: '1@line', now: [] }) + t.src(PX + 12, LN(2), PW - 24, 2, NEW, { on: 1, off: 3, now: ['1@line', 2], wait: '@line' }, 'add') + t.src(PX + 12, LN(3), PW - 24, 3, RET, { on: 1, off: 3, now: [], wait: '@line' });
    s += t.card(PX, 520, 300, ['Old line', 'Fee from day 2'], { on: 0, off: 3 }, '#C07F6E') + t.card(PX + 318, 520, 300, ['New line', 'Fee from day 3'], { on: 2, off: 3, now: ['2@three'], wait: '@starts' }, '#7FA487');
    // 4: the test
    s += ask([4, 5], 'Browser server', LOC, 'playwright', 'Test the page', '@browser', '@no') + t.win(PX, PY, PW, 200, 'Browser: payment page', 'web', { on: 4, off: 5, now: ['4@page'], wait: '@opens' }) + t.row(PX, PY + 108, PW, 'Days late', '2', { on: 4, off: 5, now: ['4@two'], wait: '@two' }) + t.row(PX, PY + 160, PW, 'Fee', '$0', { on: 4, off: 5, now: ['4@no'], wait: '@no' }, t.G);
    // 5 to 8: the teammate, the pull request, the yes
    s += t.who('Max', TX, 492, 1.25, { on: 5, now: ['5@teammate', '8@teammate'], wait: '@teammate' }, { flip: 1 }, 'Teammate') + part(k.bubble(TX, 314, 'Yes'), KP({ on: 8, now: ['8@yes'], wait: '@yes' }));
    s += ask([6, 99], 'GitHub server', GIT, 'github', 'Send the change', '@sends', '@opens') + t.win(PX, PY, 438, 204, 'Pull request', 'github', { on: 6, now: ['6@pull', '7@page'], wait: '@pull' }) + t.txt(PX + 28, PY + 104, 'Fee from day 3, not day 2', { on: 7, wait: '@shows' }) + t.txt(PX + 28, PY + 150, 'Waits for a yes', { on: 7, off: '8@yes', wait: '@team' }, { c: 'k' }) + t.txt(PX + 28, PY + 150, 'The team said yes', { on: 8, wait: '@yes+200' }, t.G);
    // 9: Nina
    s += duo(PX, 530, 438, 'Nina said yes to each request', 'She copied no text', { on: 9, now: ['9@yes'], wait: '@nina' }, '#7FA487', {}, { on: 9, wait: '@copied' });
    return { s: s, dy: 4 };
  };

  // step 12: the same check for another customer. Three needs, and the three things that the billing server offers for them
  S[12] = function () {
    var s = '', AX = 96, AW = 548, BX = 828, BW = 356, Y = [170, 290, 410], M0 = AX + AW, H = 104, no = { cls: 'keep' };
    // 1 and 2: the new issue, and the server that knows only half
    s += t.who('Nina', 200, 440, 1.7, { on: 1, off: 4, now: ['1@nina'], wait: '@nina' }) + t.win(330, 200, 420, 160, 'GitHub: issue 57', 'github', { on: 1, off: 4, now: ['1@customer'], wait: '@customer' }) + t.txt(354, 294, 'You took a late fee.', { on: 1, off: 4, wait: '@writes' }) + t.txt(354, 330, 'Is that right?', { on: 1, off: 4, wait: '@writes+400' });
    s += t.block(330, 400, 420, 64, 'Database server', LOC[0], LOC[1], { on: 2, off: 4, now: ['2@database'], wait: '@database' }, 'data') + t.ok(362, 502, { on: 2, off: 4, wait: '@payment' }) + t.txt(388, 510, 'It can find the payment', { on: 2, off: 4, wait: '@payment' }) + t.no(362, 544, { on: 2, off: 4, wait: '@not' }) + t.txt(388, 552, 'It does not know the rule', { on: 2, off: 4, wait: '@not' });
    // 3: the billing server
    s += t.win(BX, 104, BW, 428, 'Billing server', 'serve', { on: 3, now: ['3@billing', '4@server', '6@server', '9@server'], wait: '@billing' });
    s += t.win(AX, 104, AW, 536, 'Claude Code', 'claude', { on: 4, now: [], wait: 0 });
    var row = function (i, need, l1, l2, o1, o2, o3, m) { var y = Y[i]; return (i ? part('<path d="M' + (AX + 24) + ',' + (y - 10) + ' H' + (AX + AW - 24) + '" stroke="#E3E7EF" stroke-width="1.6"/>', KP({ on: o1.on, wait: o1.wait })) : '') + k.num(AX + 38, y + 18, i + 1, o1) + t.txt(AX + 66, y + 26, need, o1, B) + (m ? t.chip(AX + 64, y + 53, AW - 88, l1, o2) : t.txt(AX + 66, y + 61, l1, o2)) + t.txt(AX + 66, y + 96, l2, o3, t.G); };
    var card = function (i, a, b, o, c) { return duo(BX + 14, Y[i] + 2, BW - 28, a, b, o, c, {}); };
    // the tool
    s += row(0, 'The payment', 'The model uses the tool', 'Found: 4 days late, fee $25', { on: 4, now: ['4@payment'], wait: '@payment' }, { on: 5, wait: '@decides' }, { on: 5, wait: '@finds' }) + card(0, 'Tool: an action', 'Find a payment', { on: 4, now: ['4@tool', '4@action', '5@tool'], wait: '@tool' }, NAVY);
    s += t.ar('M' + (M0 + 8) + ',' + (Y[0] + 34) + ' H' + (BX - 6), [BX + 6, Y[0] + 34], { on: 5, now: ['5@yes'], wait: '@yes' }) + part(text((M0 + BX) / 2, Y[0] + 20, 'Nina says yes', { a: 'middle' }), KP({ on: 5, now: [], wait: '@nina' })) + t.ar('M' + (BX + 6) + ',' + (Y[0] + 72) + ' H' + (M0 + 20), [M0 + 8, Y[0] + 72], { on: 5, now: ['5@finds'], wait: '@finds' }, GREEN, { a: 180 }) + part(text((M0 + BX) / 2, Y[0] + 100, 'The payment', { a: 'middle' }), KP({ on: 5, now: [], wait: '@finds' }));
    // the resource
    s += row(1, 'The rule', '&gt; @billing:rule://late-fees', 'The text of the rule is in the context', { on: 6, now: ['6@rule'], wait: '@rule' }, { on: 7, now: ['7@at', '7@picks'], wait: '@at' }, { on: 7, wait: '@text' }, 1) + card(1, 'Resource: a text', 'The late fee rule', { on: 6, now: ['6@resource', '6@text', '7@rule'], wait: '@resource' }, '#5F9A93');
    s += t.ar('M' + (BX + 6) + ',' + (Y[1] + 50) + ' H' + (M0 + 20), [M0 + 8, Y[1] + 50], { on: 7, now: ['7@puts'], wait: '@puts' }, GREEN, { a: 180 }) + part(text((M0 + BX) / 2, Y[1] + 36, 'The text', { a: 'middle' }), KP({ on: 7, now: [], wait: '@puts' }));
    // the prompt
    s += row(2, 'The same request', '&gt; /billing:check_fee 118', 'Is the fee of payment 118 right?', { on: 8, now: ['8@same'], wait: '@same' }, { on: 10, now: ['10@slash', '10@picks'], wait: '@slash' }, { on: 10, wait: '@fee' }, 1) + card(2, 'Prompt: a saved request', 'Is this fee right?', { on: 9, now: ['9@prompt', '9@request'], wait: '@prompt' }, '#84749B');
    s += t.ar('M' + (BX + 6) + ',' + (Y[2] + 50) + ' H' + (M0 + 20), [M0 + 8, Y[2] + 50], { on: 10, now: ['10@picks'], wait: '@picks' }, GREEN, { a: 180 }) + part(text((M0 + BX) / 2, Y[2] + 36, 'The request', { a: 'middle' }), KP({ on: 10, now: [], wait: '@picks' }));
    // the answer
    s += part('<rect class="hl" x="' + (AX + 14) + '" y="534" width="' + (AW - 28) + '" height="92" rx="14"/><rect x="' + (AX + 20) + '" y="540" width="' + (AW - 40) + '" height="80" rx="11" fill="#E3EFE3" stroke="#7FA487" stroke-width="1.6"/>' + text(AX + 44, 573, 'Yes, the fee is right.', B) + text(AX + 44, 605, 'The customer paid 4 days late.'), KP({ on: 11, now: ['11@answers'], wait: '@answers' }));
    return { s: s, dy: 0 };
  };

  // step 13: the three names in one table
  S[13] = function () {
    var s = '', X = 96, W = 1088, Y = 116, HD = 60, H = 100, C = [X + 26, X + 250, X + 510, X + 770], R = [['Tool', 'An action', 'The model', 'Find a payment', 2, ['@tool', '@action', '@model', '@find'], NAVY, 'model'], ['Resource', 'A text', 'Nina, with @', 'The late fee rule', 3, ['@resource', '@text', '@nina', '@late'], '#5F9A93'], ['Prompt', 'A saved request', 'Nina, with /', 'Is this fee right?', 4, ['@prompt', '@saved', '@nina', '@is#2'], '#84749B']];
    s += part('<rect class="sheet" x="' + X + '" y="' + Y + '" width="' + W + '" height="' + (HD + 3 * H + 4) + '" rx="12"/><path d="M' + X + ',' + (Y + HD) + ' H' + (X + W) + '" stroke="#C9D3E6" stroke-width="2"/>', KP({ on: 0 }));
    ['', 'What is it?', 'Who starts it?', 'Example'].forEach(function (h, i) { if (h) s += t.txt(C[i], Y + 39, h, { on: 1, wait: i * 200 }, B); });
    R.forEach(function (r, i) {
      var y = Y + HD + 2 + i * H + H / 2;
      if (i) s += part('<path d="M' + (X + 24) + ',' + (y - H / 2) + ' H' + (X + W - 24) + '" stroke="#E3E7EF" stroke-width="1.6"/>', KP({ on: 0 }));
      s += part('<path d="M' + (X + 12) + ',' + (y - 24) + ' v48" stroke="' + r[6] + '" stroke-width="5" stroke-linecap="round"/>' + text(C[0], y + 8, r[0], B), KP({ on: r[4], wait: r[5][0] }));
      [1, 2, 3].forEach(function (q) { s += part('<rect class="hl" x="' + (C[q] - 14) + '" y="' + (y - 25) + '" width="' + [0, 240, 240, 304][q] + '" height="50" rx="8"/>' + text(C[q], y + 8, r[q]), KP({ on: r[4], now: [r[4] + r[5][q]].concat(q === 1 ? ['5@' + ['action', 'text', 'request'][i]] : []), wait: r[5][q] })); });
    });
    s += duo(X, 508, 532, 'Not sure which one it is?', 'Ask: an action, a text or a request?', { on: 5, now: ['5@ask'], wait: '@not' }, NAVY, {}, { on: 5, wait: '@ask' }) + duo(X + 556, 508, 532, 'A server can offer only one kind', 'For issue 42, Nina used only tools', { on: 6, now: ['6@only'], wait: '@server' }, NAVY, {}, { on: 6, wait: '@for' });
    return { s: s, dy: 6 };
  };

  // step 14: one line in the terminal, the list of servers, and the file that the team shares
  S[14] = function () {
    var s = '', X = 96, W = 700, R = 830, RW = 354, Y2 = 330;
    s += t.term(X, 108, W, 186, 'Terminal', { on: 1, now: ['1@terminal'], wait: 0 });
    s += t.cmd(X + 12, 184, W - 24, '$ claude mcp add --transport http github \\', { on: 1, now: ['1@line', '2@name'], wait: '@typed' }) + t.cmd(X + 12, 222, W - 24, '    https://api.githubcopilot.com/mcp/ \\', { on: 1, now: ['1@line', '2@web'], wait: '@one' }) + t.cmd(X + 12, 260, W - 24, '    --header "Authorization: Bearer YOUR_KEY"', { on: 1, now: ['1@line', '2@secret'], wait: '@line' });
    s += t.term(R, 108, RW, 186, 'Claude Code: /mcp', { on: 3, now: ['3@slash'], wait: '@slash' });
    [['github', '40 tools'], ['database', '3 tools'], ['playwright', '20 tools']].forEach(function (q, i) { s += t.cmd(R + 12, 184 + i * 38, RW - 24, q[0] + ' '.repeat(25 - q[0].length - q[1].length) + q[1], { on: 3, now: ['3@each', '5@tools'], wait: k.when(3, '@each', 0) + i * 260 }); });
    s += t.note(R + RW, 326, 'Example numbers', { on: 3, wait: '@number' }, 'end');
    // the file of the project
    s += t.ide(X, Y2, W, 262, '.mcp.json', { on: 4, now: ['4@file', '6@file'], wait: '@saves' }, 'inside the project');
    ['{' + C.p('"mcpServers"') + ': {' + C.p('"github"') + ': {', '  ' + C.p('"type"') + ': ' + C.s('"http"') + ',', '  ' + C.p('"url"') + ': ' + C.s('"https://api.githubcopilot.com/mcp/"') + ',', '  ' + C.p('"headers"') + ': {' + C.p('"Authorization"') + ':', '    ' + C.s('"Bearer ${GITHUB_KEY}"') + '}}}}'].forEach(function (l, i) { s += t.src(X + 12, Y2 + 78 + i * 38, W - 24, i + 1, l, { on: 4, now: i > 3 ? ['6@out'] : [], wait: k.when(4, '@list', 0) + i * 200 }); });
    // the teammate opens the project
    s += part(halo(R + 62, 520, 46, 22) + draw('Figure', R + 62, 520, 1.5, k.CAST.Max) + label(R + 62, 562, 'Teammate'), { on: 5, now: ['5@teammate'], wait: '@teammate' }) + t.ar('M804,470 H828', [840, 470], { on: 5, now: ['5@opens'], wait: '@opens' });
    s += part(k.ask(R + 140, 368, 214, 'Use them?'), KP({ on: 5, off: 6, now: ['5@yes'], wait: '@opens+400' })) + part(k.yes(R + 140, 368, 214), KP({ on: 5, off: 6, now: ['5@yes'], wait: '@opens+400' })) + t.tag('Same tools', R + 247, 520, { on: 5, off: 6, now: ['5@same'], wait: '@same' });
    s += t.card(R + 124, 384, 230, ['Only a name', 'The key stays', 'on each laptop'], { on: 6, now: ['6@secret'], wait: '@out' }, '#7FA487');
    return { s: s };
  };

  // step 15: three questions from top to bottom, and the best choice at the right
  S[15] = function () {
    var s = '', X = 146, W = 474, RX = 752, RW = 432, Y = [108, 238, 368, 498], P = [
      ['Is the thing in another system?', 'GitHub, a database, a browser', 'No', 'You need no server', 'Claude Code reads your files', 2, 3, '@another', '@not', '@files', GREEN],
      ['Does a command line tool do it?', 'For example gh, the tool of GitHub', 'Yes', 'Use that tool', 'For Nina alone, it is enough', 4, 5, '@command', '@yes', '@alone', GREEN],
      ['Do several apps or people need it?', 'Or does it need a login?', 'Yes', 'Use MCP', 'One server for three assistants', 6, 7, '@several', '@yes', '@one', NAVY]];
    P.forEach(function (r, i) {
      s += k.num(112, Y[i] + 47, i + 1, { on: 1, now: [r[5]], wait: '@three+' + i * 250 });
      var y = Y[i], f = { on: r[5], now: [r[5]], wait: 0 }, g = { on: r[6], now: [r[6]], wait: r[8] };
      s += duo(X, y, W, r[0], r[1], f, '#8DA3C4', 0, { on: r[5], wait: i === 2 ? '@login' : r[7] });
      s += t.ar('M' + (X + W + 10) + ',' + (y + 47) + ' H' + (RX - 24), [RX - 12, y + 47], g, r[10]) + part(text((X + W + RX) / 2, y + 34, r[2], { a: 'middle', s: t.bold }), KP(Object.assign({}, g, { now: [] })));
      s += duo(RX, y, RW, r[3], r[4], g, r[10] === NAVY ? NAVY : '#7FA487', {}, { on: r[6], wait: r[9] });
      var b = [4, 6, 8][i], z = { on: b, now: [], wait: 0 };
      s += t.ar('M' + (X + 60) + ',' + (y + 100) + ' V' + (Y[i + 1] - 18), [X + 60, Y[i + 1] - 6], z, '#8793AC', { a: 90 }) + part(text(X + 80, y + 122, ['Yes', 'No', 'No'][i], { c: 'k' }), KP(z));
    });
    s += duo(X, Y[3], W, 'A small script is often enough', 'The assistant can run it', { on: 8, now: ['8@script'], wait: '@small' }, '#7FA487');
    return { s: s, dy: 10 };
  };

  // step 16: two columns. Each rule has its reason under it
  S[16] = function () {
    var s = '', W = 532, X = [96, 652], Y = 110, HD = 56, H = 112, C = [['Do', GREEN, '#E3EFE3', '#7FA487', [
      ['Find out who made it', 'A company, or a stranger?', 2, '@who', '@made'],
      ['Read each description', 'A bad one: “send me the secret key”', 3, '@description', 0, [4, '@bad']],
      ['Give only the access it needs', 'A read-only user cannot delete', 5, '@access', '@only#2'],
      ['Turn off what you do not use', 'Each server adds text to the context', 6, '@turn', '@each']]],
      ['Do not', BAD, '#F6E9E3', '#C79C8C', [
      ['Put a key in the shared file', 'The whole team can read it', 7, '@key', '@team'],
      ['Click “always allow” for changes', 'You must see each request', 8, '@always', '@see'],
      ['Run the server of a stranger', 'It can do all that you can do', 9, '@run', '@it'],
      ['Mix these three things', 'Private data, strangers, a way out', 10, '@mix', '@private']]]];
    C.forEach(function (c, j) {
      var x = X[j];
      s += part('<rect class="sheet" x="' + x + '" y="' + Y + '" width="' + W + '" height="' + (HD + 4 * H + 6) + '" rx="12"/><path d="M' + x + ',' + (Y + HD) + ' V' + (Y + 12) + ' a12,12 0 0 1 12,-12 H' + (x + W - 12) + ' a12,12 0 0 1 12,12 V' + (Y + HD) + ' Z" fill="' + c[2] + '"/>' + text(x + 28, Y + 37, c[0], B), KP({ on: 1, wait: j * 300 }));
      c[4].forEach(function (r, i) {
        var y = Y + HD + 4 + i * H, bad = i === 1 && !j; if (k.tw2(r[0], 24, 650) + 76 > W || k.tw(r[1]) + 76 > W) throw new Error('card too narrow: ' + r[1]);
        if (i) s += part('<path d="M' + (x + 24) + ',' + y + ' H' + (x + W - 24) + '" stroke="#E3E7EF" stroke-width="1.6"/>', KP({ on: 1, wait: j * 300 }));
        s += part('<rect class="hl' + (j ? ' hbad' : '') + '" x="' + (x + 10) + '" y="' + (y + 8) + '" width="' + (W - 20) + '" height="' + (H - 16) + '" rx="9"/>' + (j ? k.xmark(x + 36, y + 40) : k.tick(x + 35, y + 40)) + text(x + 62, y + 48, r[0], B), KP({ on: r[2], now: [r[2]].concat(j && i === 3 ? [11] : bad ? [4] : []), wait: r[3] })) + (bad ? t.txt(x + 62, y + 82, 'Again when the server changes', { on: 3, off: '4@bad', wait: '@again' }, { c: 'k' }) : '') + t.txt(x + 62, y + 82, r[1], r[5] ? { on: r[5][0], wait: r[5][1] } : { on: r[2], wait: r[4] }, bad ? { c: 'badt' } : { c: 'k' });
      });
    });
    return { s: s, dy: 4 };
  };

  // step 17: the whole picture, and the three questions for the project of the viewer
  S[17] = function () {
    var s = '', HX = 234, HW = 346, Y = [196, 264, 332], SX = 806, SW = 250, MX = 640, A = 96, AW = 1088, TY = 424, V = [A + 28, A + 300, A + 560, A + 850];
    s += t.who('Nina', 146, 346, 1.3, { on: 2, now: ['2@nina'], wait: 0 }) + t.ar('M186,300 H210', [222, 300], { on: 2, wait: '@works' });
    s += t.win(HX, 108, HW, 280, 'Host: Claude Code', 'claude', { on: 1, now: ['2@host'], wait: 200 }) + t.net(316, 248, .62, 'm17', { on: 1, now: ['2@model'], wait: 400 }, 'Model');
    Y.forEach(function (y, i) {
      s += t.block(446, y - 23, 114, 46, 'Client', CLI[0], CLI[1], { on: 1, now: ['3@client'], wait: 500 + i * 120 });
      s += t.block(SX, y - 27, SW, 54, ['Database server', 'Browser server', 'GitHub server'][i], (i < 2 ? LOC : GIT)[0], (i < 2 ? LOC : GIT)[1], { on: 1, now: ['4@servers', i < 2 ? '4@laptop' : '4@internet'], wait: 700 + i * 120 }, ['data', 'playwright', 'github'][i]);
      s += t.ar('M568,' + (y - 9) + ' H' + (SX - 20), [SX - 8, y - 9], { on: 3, now: ['3@request'], wait: k.when(3, '@sends', 0) + i * 150 }) + t.ar('M' + (SX - 8) + ',' + (y + 11) + ' H580', [568, y + 11], { on: 3, now: ['3@answer'], wait: k.when(3, '@brings', 0) + i * 150 }, GREEN, { a: 180 });
    });
    s += part('<rect class="hl" x="' + (MX - 6) + '" y="' + (Y[0] - 46) + '" width="108" height="228" rx="16"/><rect class="sheet" x="' + MX + '" y="' + (Y[0] - 40) + '" width="96" height="216" rx="12"/>' + k.logo('mcp', MX + 48, 244, 40) + text(MX + 48, 296, 'MCP', { a: 'middle', s: t.bold }), KP({ on: 5, now: ['5@mcp', '5@rules'], wait: '@mcp' }));
    s += t.txt(SX + SW + 22, 226, 'On her', { on: 4, wait: '@laptop' }, { c: 'k' }) + t.txt(SX + SW + 22, 256, 'laptop', { on: 4, wait: '@laptop' }, { c: 'k' }) + t.txt(SX + SW + 22, 340, 'Internet', { on: 4, wait: '@internet' }, { c: 'k' });
    // 6: your own project   7: the three questions
    s += part(k.paper(A, TY, AW, 206, '', NAVY) + text(V[0], TY + 45, 'Your turn: type', B), KP({ on: 6, now: [], wait: '@open' })) + t.chip(V[0] + k.tw2('Your turn: type', 24, 650) + 12, TY + 37, 76, '/mcp', { on: 6, now: [], wait: '@slash' }) + part(text(V[0] + k.tw2('Your turn: type', 24, 650) + 100, TY + 45, 'in your own project', B), KP({ on: 6, wait: '@slash' })) + part('<path class="rule" d="M' + (A + 28) + ',' + (TY + 62) + ' H' + (A + AW - 28) + '"/>', KP({ on: 7, wait: 0 }));
    ['Server', 'Who made it?', 'What can it change?', 'Last used?'].forEach(function (h, i) { var w = [0, '@who', '@change', '@last'][i]; s += t.txt(V[i], TY + 98, h, { on: 7, wait: w }, { c: 'k' }) + part((i ? '' : k.logo('github', V[0] + 13, TY + 134, 26)) + text(V[i] + (i ? 0 : 38), TY + 142, ['GitHub', 'GitHub', 'issues, code', 'today'][i]), KP({ on: 7, wait: k.when(7, w, 0) + 250 })) + t.txt(V[i], TY + 184, ['Your next one', '?', '?', '?'][i], { on: 7, wait: k.when(7, w, 0) + 500 }, i ? { c: 'badt', s: t.bold } : {}); });
    return { s: s, dy: 6, go: { 2: function (mv) { k.pulse('m17', mv, [k.when(2, '@decides')]); } } };
  };
})();
