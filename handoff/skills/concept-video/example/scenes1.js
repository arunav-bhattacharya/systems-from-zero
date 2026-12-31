/* Steps 1 to 8: the problem, the clinic (one time), MCP, its parts, and one request.
   Each step is drawn so that its last frame tells the full step: a part leaves only when another part takes its place. */
(function () {
  var k = KIT, S = k.S, t = k.h7, KP = t.KP, B = { s: t.bold }, part = k.part, draw = k.draw, label = k.label, arrow = k.arrow, halo = k.halo, text = k.text, p = k.place, dev = t.tool, NAVY = k.NAVY, GREEN = k.GREEN, BAD = k.BAD, T = k.P.T, E = 'cubic-bezier(.45,0,.2,1)', IO = 'ease-in-out';
  var LOC = ['#E3EFE3', '#7FA487'], GIT = ['#E9E2F1', '#A08FB5'], CLI = ['#DCE5F4', '#8DA3C4'];
  var lead = function (x, y0, y1, o) { return part('<path class="lead" d="M' + x + ',' + y0 + ' V' + y1 + '"/>', KP(o)); };
  // the number of a part of a trip
  k.num = function (x, y, n, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="15" fill="' + NAVY + '"/><text x="' + x + '" y="' + (y + 7.4) + '" text-anchor="middle" style="font-size:21px;font-weight:700;fill:#fff">' + n + '</text>', KP(o)); };
  k.C3 = { LOC: LOC, GIT: GIT, CLI: CLI };

  // step 1: the terminal in the middle, and the three windows that the assistant cannot see
  S[1] = function () {
    var s = '', X = 772, W = 412, mark = function (x, y, d, c, w) { return part('<path d="' + d + '" transform="translate(' + x + ' ' + y + ')" fill="none" stroke="' + c + '" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/>', { on: 5, cls: 'code dark', wait: w }); };
    s += t.who('Nina', 172, 470, 1.7, { on: 1, now: ['1@nina', '4@nina', '7@nina'] });
    s += t.win(X, 112, W, 160, 'GitHub: issue 42', 'github', { on: 2, now: ['2@writes', 3, '5@issue', '7@copies'], wait: '@customer' }) + t.txt(X + 24, 206, 'I paid two days late,', { on: 2, wait: '@paid' }) + t.txt(X + 24, 242, 'and you took a fee.', { on: 2, wait: '@took' });
    s += t.term(272, 200, 372, 262, 'Terminal', { on: 4, now: ['4@opens', '5@assistant'], wait: '@opens' }) + t.cmd(284, 274, 348, '$ claude', { on: 4, now: [], wait: '@opens' }) + t.cmd(284, 314, 348, '&gt; fix issue 42', { on: 4, now: ['4@types'], wait: '@types' });
    s += t.cmd(284, 370, 348, '  The code on the laptop', { on: 5, now: ['5@code'], wait: '@code' }) + t.cmd(284, 410, 348, '<tspan fill="#FF6B5E">  The three windows</tspan>', { on: 5, now: ['5@cannot'], wait: '@cannot' }, 1) + mark(302, 370, 'M-6,0 l4,5 l8,-10', '#28FE14', '@code') + mark(302, 410, 'M-5,-5 L5,5 M5,-5 L-5,5', '#FF6B5E', '@cannot');
    s += t.win(X, 292, W, 160, 'Test database', 'data', { on: 6, now: ['6@payment', '7@copies'], wait: '@payment' }) + t.row(X, 388, W, 'Days late', '2', { on: 6, wait: '@database' }) + t.row(X, 430, W, 'Fee', '$25', { on: 6, wait: '@database' });
    s += t.win(X, 472, W, 122, 'Browser: payment page', 'web', { on: 6, now: ['6@page', '7@window'], wait: '@page' }) + t.row(X, 566, W, 'Late fee', '$25', { on: 6, wait: '@browser' });
    [[192, 270], [372, 331], [533, 392]].forEach(function (a, i) { s += t.ar('M760,' + a[0] + ' C706,' + a[0] + ' 724,' + a[1] + ' 668,' + a[1], [656, a[1]], { on: 7, now: ['7@copies'], wait: '@copies+' + i * 200 }, NAVY, { a: 180 }); });
    s += t.tag('Copy, paste, all day', 458, 520, { on: 7, now: ['7@all'], wait: '@copies+600' });
    return { s: s };
  };

  // steps 2 and 4: the assistants at the left, the systems at the right
  var XL = 300, XR = 890, X0 = 584, X1 = 806, APP = [['term', 'Claude Code'], ['edit', 'VS Code'], ['bot', 'Review bot']], SYS = [['git', 'GitHub', 'plum'], ['bill', 'Test database', 'brick'], ['web', 'Browser', 'olive']];
  function app(i, y, o) { return part('<rect class="halo" x="' + (XL - 66) + '" y="' + (y - 54) + '" width="132" height="108" rx="16"/>' + dev(APP[i][0], XL, y) + label(0, y, APP[i][1], null, { left: 366 }), o); }
  function sys(j, y, o) { return part('<rect class="halo" x="' + (XR - 66) + '" y="' + (y - 54) + '" width="132" height="108" rx="16"/>' + dev(SYS[j][0], XR, y) + label(0, y, SYS[j][1], null, { left: 960 }), o); }

  // step 2: three assistants of one team; each of them needs the same three systems
  S[2] = function () {
    var s = '', ROW = [222, 362, 502], i, j, l, SW = ['@issues', '@payments', '@browser'];
    function line(i, j) { var a = ROW[i] + (j - 1) * 13, b = ROW[j] + (i - 1) * 17; return ['M' + X0 + ',' + a + ' C' + (X0 + 100) + ',' + a + ' ' + (X1 - 112) + ',' + b + ' ' + (X1 - 12) + ',' + b, [X1, b]]; }
    function man(name, y, look, o) { return part(halo(164, y, 38, 18) + draw('Figure', 164, y, 1.16, look) + label(164, y + 38, name), o); }
    for (j = 0; j < 3; j++) for (i = 0; i < 3; i++) { l = line(i, j); s += part(arrow(l[0], l[1], T[SYS[j][2]].m), { on: 3, off: j ? 99 : 5, now: ['3' + SW[j], 4], cls: 'draw', wait: k.when(3, SW[j], 0) + 250 + i * 260 }); }
    for (i = 0; i < 3; i++) { l = line(i, 0); s += part(arrow(l[0], l[1], BAD, { dash: 1 }), { on: 5, now: [5], wait: '@github' }) + part(k.cross(X0 + 34, ROW[i] - 11), KP({ on: 5, now: [5], wait: k.when(5, '@three', 0) + i * 220 })); }
    s += man('Nina', 222, k.NINA, { on: 0, now: [1] }) + man('Teammate', 390, k.CAST.Max, { on: 2, now: ['2@teammate'], wait: '@teammate' });
    s += app(0, ROW[0], { on: 0, now: [1, '3@three'] }) + app(1, ROW[1], { on: 2, now: ['2@editor', '3@three'], wait: '@editor' }) + app(2, ROW[2], { on: 2, now: ['2@bot', '3@three'], wait: '@bot' });
    for (j = 0; j < 3; j++) s += sys(j, ROW[j], { on: 3, now: ['3' + SW[j]].concat(j ? [] : ['5@github']), wait: SW[j] });
    s += t.tag('9 pieces of code', 695, 140, { on: 4, now: ['4@nine'], wait: '@nine' }) + t.tag('One change, three repairs', 695, 600, { on: 5, now: ['5@three'], wait: '@three' });
    return { s: s };
  };

  // each lab has its own form: another colour and another order of boxes
  var LAB = [['plum', 'moon', 'Sleep lab'], ['brick', 'drop', 'Blood lab'], ['olive', 'flower', 'Allergy lab']];
  function form(x, y, j, z) {
    var c = T[LAB[j][0]].m, g = '#A7B0C2', s = '<rect x="-13" y="-17" width="26" height="34" rx="2.5" fill="#fff" stroke="' + c + '" stroke-width="1.5"/><path d="M-13,-9 V-14.5 a2.5,2.5 0 0 1 2.5,-2.5 H10.5 a2.5,2.5 0 0 1 2.5,2.5 V-9 Z" fill="' + c + '"/>';
    s += ['<path d="M-8,-4 h6 v6 h-6 Z M2,-4 h6 v6 h-6 Z" fill="none" stroke="' + g + '" stroke-width="1.5"/><path d="M-8,9 H8" stroke="' + g + '" stroke-width="2"/>', '<path d="M-8,-3 H8 M-8,3 H8 M-8,9 H2" stroke="' + g + '" stroke-width="2"/>', '<circle cx="-6.5" cy="-2.5" r="1.8" fill="' + g + '"/><circle cx="-6.5" cy="3.5" r="1.8" fill="' + g + '"/><circle cx="-6.5" cy="9.5" r="1.8" fill="' + g + '"/><path d="M-1.5,-2.5 H8 M-1.5,3.5 H8 M-1.5,9.5 H4" stroke="' + g + '" stroke-width="2"/>'][j];
    return '<g transform="translate(' + x + ' ' + y + ') scale(' + (z || 1) + ')">' + s + '</g>';
  }

  // step 3: the only step with the clinic. One test, then three labs with three forms, then one form
  S[3] = function () {
    var s = '', LX = 926, LY = [206, 384, 562], M = [720, 384], C0 = 634, C1 = 850, FX = 1158, nu = p.nu, FY = M[1] - 30;
    var lab = function (j, o) { return part(halo(LX + 4, LY[j] + 34, 78, 38) + draw('House', LX, LY[j] + 30, .98, { tone: LAB[j][0], sym: LAB[j][1] }) + label(0, LY[j], LAB[j][2], null, { left: LX + 74 }), o); };
    var bend = function (x, j) { return j === 1 ? 'M' + x + ',' + M[1] + ' H' + (C1 - 12) : 'M' + x + ',' + (M[1] + (j - 1) * 12) + ' C' + (x + 62) + ',' + (M[1] + (j - 1) * 12) + ' ' + (C1 - 52) + ',' + LY[j] + ' ' + (C1 - 12) + ',' + LY[j]; };
    s += p.room({ on: 1, wait: '@clinics' }) + p.cClinic('Clinic', { on: 1, now: [1], wait: '@clinics+500' });
    s += p.doctor({ on: 2, now: ['2@doctor', '3@doctor', '4@doctor'], wait: '@doctor' }) + p.cDoctor('Doctor', { on: 2, now: ['2@doctor', '3@doctor'], wait: '@doctor+300' }) + p.nina({ on: 2, now: ['2@nina'], wait: 0 }) + part(k.bubble(506, 236, 'Why am I tired?', 450), KP({ on: 2, now: ['2@asks'], wait: '@asks' }));
    s += lab(1, { on: 3, now: ['3@lab', '5@lab'], wait: '@lab' });
    s += p.nurse({ on: 4, now: ['4@nurse'], wait: '@nurse' }) + part(label(nu[0] + 14, nu[1] + 40, 'Nurse'), { on: 4, now: ['4@nurse'], wait: '@nurse' });
    // 4: the form goes out   5: the report comes back
    s += part(arrow(bend(C0, 1), [C1, M[1]], NAVY), { on: 4, off: 8, now: ['4@sends'], cls: 'draw', wait: '@sends' }) + part(text(M[0], M[1] + 36, 'Form and blood', { a: 'middle' }), { on: 4, off: 5, now: ['4@sends'], wait: '@sends' }) + part('<g id="o3">' + k.slip(-16, 0, .95) + p.tube(16, 2, .9) + '</g>', { on: 4, off: 5, cls: 'plain keep' });
    s += part(arrow('M' + C1 + ',' + (M[1] + 44) + ' H' + (C0 + 12), [C0, M[1] + 44], GREEN, { a: 180 }) + text(M[0], M[1] + 80, 'Report', { a: 'middle' }), { on: 5, off: 6, now: ['5@sends'], cls: 'draw', wait: '@sends' }) + part('<g id="r3">' + k.slip(0, 0, .95, GREEN) + '</g>', { on: 5, off: 6, cls: 'plain keep' });
    s += part(k.bubble(258, 214, 'Your iron is low.', 346), KP({ on: 5, now: ['5@low'], wait: '@low' }));
    // 6: two more labs   7: each lab has its own form
    s += lab(0, { on: 6, now: ['6@sleep'], wait: '@sleep' }) + lab(2, { on: 6, now: ['6@allergy'], wait: '@allergy' });
    [0, 2].forEach(function (j) { s += part(arrow(bend(C0, j), [C1, LY[j]], NAVY), { on: 6, off: 8, now: [], cls: 'draw', wait: j ? '@allergy+300' : '@sleep+300' }); });
    [0, 1, 2].forEach(function (j) { s += part('<g id="f3' + j + '">' + form(0, 0, j, 1.6) + '</g>', { on: 7, off: 9, cls: 'plain keep', wait: k.when(7, '@own', 0) + [250, 0, 500][j] }); });
    s += t.tag('3 labs, 3 forms', M[0], 610, { on: 7, off: 8, now: [7], wait: '@learn' });
    // 8: one form for all
    s += part(arrow('M' + C0 + ',' + M[1] + ' H' + (M[0] - 58), [M[0] - 46, M[1]], NAVY), { on: 8, now: [8], cls: 'draw', wait: 0 });
    [0, 1, 2].forEach(function (j) { s += part(arrow(bend(M[0] + 46, j), [C1, LY[j]], NAVY), { on: 8, now: [8], cls: 'draw', wait: 200 + j * 150 }); });
    s += part('<rect class="halo" x="' + (M[0] - 48) + '" y="' + (M[1] - 58) + '" width="96" height="116" rx="14"/>' + k.slip(M[0], M[1], 2.1), KP({ on: 8, now: ['8@one'], wait: '@one+500' })) + t.tag('One form', M[0], M[1] + 96, { on: 8, now: ['8@one'], wait: '@one+500' });
    return { s: s, dy: 10, go: {
      4: function (mv) { var a = k.when(4, '@sends'); k.fly('o3', mv, [[0, [660, FY], 0], [a, [660, FY], 0], [a + 200, [660, FY], 1, IO], [a + 1500, [818, FY], 1]]); },
      5: function (mv) { var a = k.when(5, '@sends'); k.fly('r3', mv, [[0, [818, FY + 34], 0], [a, [818, FY + 34], 0], [a + 200, [818, FY + 34], 1, IO], [a + 1500, [660, FY + 34], 1]]); },
      7: function () { [0, 1, 2].forEach(function (j) { k.fly('f3' + j, false, [[0, [FX, LY[j]], 1]]); }); },
      8: function (mv) { var a = k.when(8, '@agree', 200); [0, 1, 2].forEach(function (j) { var f = [FX, LY[j]]; k.fly('f3' + j, mv, [[0, f, 1], [a, f, 1, E], [a + 1000, M, 1], [a + 1200, M, 0]]); }); } } };
  };

  // step 4: one form in the middle, six lines, and then the three words of the name
  S[4] = function () {
    var s = '', ROW = [190, 306, 422], M = [695, 306], i, j, CX = [96, 464, 832], CW = 352, CY = 510;
    var inn = function (i) { var y = ROW[i], b = M[1] + (i - 1) * 22; return arrow('M' + (X0 - 10) + ',' + y + ' C' + (X0 + 40) + ',' + y + ' ' + (M[0] - 90) + ',' + b + ' ' + (M[0] - 58) + ',' + b, [M[0] - 46, b], NAVY); };
    var out = function (j) { var y = ROW[j], b = M[1] + (j - 1) * 22; return arrow('M' + (M[0] + 46) + ',' + b + ' C' + (M[0] + 80) + ',' + b + ' ' + (X1 - 50) + ',' + y + ' ' + (X1 - 12) + ',' + y, [X1, y], NAVY); };
    s += part('<rect class="halo" x="' + (M[0] - 54) + '" y="' + (M[1] - 64) + '" width="108" height="128" rx="16"/>' + k.slip(M[0], M[1], 2.2), KP({ on: 1, now: [1, '2@mcp'], wait: 0 })) + part(label(M[0], 214, 'MCP', [M[0], 260], { icon: 'mcp' }), { on: 1, now: [1, '5@mcp', '8@mcp'], wait: '@mcp' });
    for (i = 0; i < 3; i++) s += app(i, ROW[i], { on: 1, now: ['2@each'], wait: 300 + i * 200 }) + sys(i, ROW[i], { on: 1, now: i ? ['3@' + ['', 'database', 'browser'][i]] : ['2@github', '4@github'], wait: 500 + i * 200 });
    for (i = 0; i < 3; i++) s += part(inn(i), { on: 2, now: ['2@each', '3@six'], cls: 'draw', wait: k.when(2, '@each', 100) + i * 300 }) + part(out(i), { on: i ? 3 : 2, now: i ? ['3@' + ['', 'database', 'browser'][i], '3@six'] : ['2@github', '3@six'], cls: 'draw', wait: i ? ['', '@database', '@browser'][i] : '@program' });
    for (j = 0; j < 3; j++) s += part(k.icon('serve', XR - 58, ROW[j] + 38, 1.25), KP({ on: j ? 3 : 2, now: j ? [] : ['2@program', '4@program'], wait: ['@program', '@database', '@browser'][j] }));
    s += t.tag('3 + 3 = 6 pieces, not 9', M[0], 128, { on: 3, now: ['3@six'], wait: '@six' }) + t.tag('Only this changes', 1066, 128, { on: 4, now: ['4@only'], wait: '@only' });
    [['Model', 'Reads text, writes answers', 6, '@model', '@reads'], ['Context', 'The text that it can read', 7, '@context', '@text'], ['Protocol', 'Rules for both sides', 8, '@protocol', '@rules']].forEach(function (c, i) {
      var x = CX[i]; if (k.tw(c[1]) + 42 > CW) throw new Error('card too narrow: ' + c[1]);
      s += part('<rect class="hl" x="' + (x - 6) + '" y="' + (CY - 6) + '" width="' + (CW + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + CY + '" width="' + CW + '" height="94" rx="10"/><path d="M' + x + ',' + (CY + 10) + ' v74" stroke="' + NAVY + '" stroke-width="4" stroke-linecap="round"/>', KP({ on: c[2], now: [c[2]], wait: 0 })) + t.txt(x + 24, CY + 39, c[0], { on: 5, wait: c[3] }, B) + t.txt(x + 24, CY + 73, c[1], { on: c[2], wait: c[4] });
    });
    return { s: s, dy: 6 };
  };

  // step 5: the three parts, each with one plain line under it
  S[5] = function () {
    var s = '', HX = 236, HW = 464, SX = 884, SW = 300, CX = 608, WY = 126, Y1 = 288, Y2 = 328, CY = 474;
    var def = function (x, w, name, line, o1, o2) { if (k.tw(line) + 44 > w) throw new Error('card too narrow: ' + line); return part('<rect class="hl" x="' + (x - 6) + '" y="' + (CY - 6) + '" width="' + (w + 12) + '" height="106" rx="13"/><rect class="sheet" x="' + x + '" y="' + CY + '" width="' + w + '" height="94" rx="10"/><path d="M' + x + ',' + (CY + 10) + ' v74" stroke="' + NAVY + '" stroke-width="4" stroke-linecap="round"/>' + text(x + 22, CY + 38, name, B), KP(o1)) + t.txt(x + 22, CY + 72, line, o2); };
    s += t.who('Nina', 150, 400, 1.45, { on: 2, now: ['2@nina'], wait: '@nina' });
    s += t.win(HX, WY, HW, 310, 'Claude Code', 'claude', { on: 2, now: ['2@app', '2@claude'], wait: '@app' }) + t.ar('M190,356 H212', [224, 356], { on: 2, wait: '@uses' });
    s += t.net(344, 298, .8, 'm7', { on: 3, now: [3, '7@model', '8@model'], wait: '@model' }, 'Model');
    s += t.win(SX, WY, SW, 310, 'GitHub server', 'github', { on: 4, now: ['4@server', '5@github', '7@server', '8@server'], wait: '@server' }) + t.row(SX, 240, SW, 'Read an issue', '', { on: 5, now: ['5@reads'], wait: '@reads' }) + t.row(SX, 296, SW, 'Change an issue', '', { on: 5, now: ['5@change'], wait: '@change' });
    s += t.block(CX - 68, 270, 136, 76, 'Client', CLI[0], CLI[1], { on: 6, now: ['6@client', '7@client'], wait: '@client' });
    // the three names come first, and each one gets its card when the voice explains it
    s += t.tag('Host', HX + 140, CY + 47, { on: 1, off: '2@app', now: ['1@host'], wait: '@host' }) + t.tag('Client', CX + 62, CY + 47, { on: 1, off: '6@client', now: ['1@client'], wait: '@client' }) + t.tag('Server', SX + SW / 2, CY + 47, { on: 1, off: '4@server', now: ['1@server'], wait: '@server' });
    s += def(HX, 280, 'Host', 'The app that you use', { on: 2, now: ['2@app'], wait: '@app' }, { on: 2, wait: '@app' }) + def(CX - 68, 260, 'Client', 'Talks to the server', { on: 6, now: ['6@client'], wait: '@client' }, { on: 6, wait: '@talk' }) + def(SX, SW, 'Server', 'Does the work', { on: 4, now: ['4@server'], wait: '@server' }, { on: 4, wait: '@work' });
    s += lead(HX + 60, WY + 312, CY - 2, { on: 2, wait: '@app' }) + lead(CX, 350, CY - 2, { on: 6, wait: '@client' }) + lead(SX + SW / 2, WY + 312, CY - 2, { on: 4, wait: '@server' });
    // 7: the request goes out   8: the answer comes back, and never the direct way
    s += t.ar('M418,' + Y1 + ' H516', [528, Y1], { on: 7, now: ['7@goes'], wait: '@model' }) + t.ar('M684,' + Y1 + ' H860', [872, Y1], { on: 7, now: ['7@server'], wait: '@client#2' }) + part(text(790, Y1 - 14, 'Request', { a: 'middle' }), { on: 7, now: [7], wait: '@client#2' });
    s += t.ar('M872,' + Y2 + ' H696', [684, Y2], { on: 8, now: ['8@comes'], wait: '@comes' }, GREEN, { a: 180 }) + t.ar('M528,' + Y2 + ' H430', [418, Y2], { on: 8, now: ['8@comes'], wait: '@same' }, GREEN, { a: 180 }) + part(text(790, Y2 + 32, 'Answer', { a: 'middle' }), { on: 8, now: ['8@comes'], wait: '@comes' });
    s += part('<path class="wire" pathLength="1" d="M344,228 C344,206 364,202 398,202 H858" fill="none" stroke="' + BAD + '" stroke-width="2.4"/><path class="tip" d="M0,0 L-13,-6.5 L-10,0 L-13,6.5 Z" transform="translate(872 202)" fill="' + BAD + '"/>' + k.cross(792, 202) + text(792, 172, 'Never directly', { a: 'middle' }), { on: 8, now: ['8@never'], cls: 'draw', wait: '@never' });
    // 9: the only look back at the clinic
    s += t.tag('Like the nurse', CX + 62, CY + 132, { on: 9, now: ['9@nurse'], wait: '@nurse' }) + t.tag('Like the lab', SX + SW / 2, CY + 132, { on: 9, now: ['9@lab'], wait: '@lab' });
    return { s: s, dy: 14, go: { 3: function (mv) { k.pulse('m7', mv, [k.when(3, '@decides')]); } } };
  };

  // step 6: the servers stand still, and then the frames show on which computer each one runs
  S[6] = function () {
    var s = '', LX = 104, LW = 676, IX = 872, IW = 312, SX = 486, SW = 250, GX = 903, Y = [276, 362, 448], H = 64, CX = 268, CW = 112;
    var q = function (x, y, o) { return part('<circle cx="' + x + '" cy="' + y + '" r="18" fill="#fff" stroke="' + BAD + '" stroke-width="2"/>' + text(x, y + 8.4, '?', { a: 'middle', c: 'badt', s: t.bold }), KP(o)); };
    s += t.laptop(LX, 126, LW, { on: 4, now: ['4@laptop', '5@computer'], wait: '@programs' }) + part('<rect class="hl" x="' + (IX - 7) + '" y="119" width="' + (IW + 14) + '" height="440" rx="20"/><rect x="' + IX + '" y="126" width="' + IW + '" height="426" rx="16" fill="#F5F2FA" stroke="#A08FB5" stroke-width="2" stroke-dasharray="8 7"/>', KP({ on: 6, now: ['6@computer', '7@another'], wait: '@computer' }));
    s += t.txt(LX + 24, 170, 'Nina’s laptop', { on: 4, wait: '@laptop' }, B) + t.txt(IX + 24, 172, 'On the internet', { on: 6, wait: '@computer' }, B);
    s += t.win(LX + 24, 188, 264, 316, 'Claude Code', 'claude', { on: 1, now: ['2@claude'], wait: '@servers' });
    s += t.block(SX, Y[1] - H / 2, SW, H, 'Database server', LOC[0], LOC[1], { on: 1, now: ['1@database', '4@database', '5@local'], wait: '@database' }, 'data') + t.block(SX, Y[2] - H / 2, SW, H, 'Browser server', LOC[0], LOC[1], { on: 1, now: ['1@browser', '4@browser', '5@local'], wait: '@browser' }, 'playwright') + t.block(GX, Y[0] - H / 2, SW, H, 'GitHub server', GIT[0], GIT[1], { on: 1, now: ['1@github', '6@github', '7@remote'], wait: '@github' }, 'github');
    Y.forEach(function (y, i) { s += t.block(CX - 12, y - 23, CW, 46, 'Client', CLI[0], CLI[1], { on: 2, now: ['2@client'], wait: '@client+' + i * 250 }) + t.ar('M' + (CX + CW - 4) + ',' + y + ' H' + ((i ? SX : GX) - 24), [(i ? SX : GX) - 12, y], { on: 2, now: i ? [] : ['6@reaches', '6@internet'], wait: '@each+' + i * 250 }); });
    s += q(SX + SW, Y[1] - H / 2, { on: 3, off: '4@database', now: [3], wait: '@which' }) + q(SX + SW, Y[2] - H / 2, { on: 3, off: '4@browser', now: [3], wait: '@which' }) + q(GX + SW, Y[0] - H / 2, { on: 3, off: '6@github', now: [3], wait: '@which' });
    s += part(k.dev('serve', IX + IW / 2, 408, 1) + text(IX + IW / 2, 496, 'A computer of GitHub', { a: 'middle' }), KP({ on: 6, now: ['6@computer', '7@another'], wait: '@computer+300' }));
    s += t.tag('Local: your own computer', LX + LW / 2, 610, { on: 5, now: ['5@local'], wait: '@local' }) + t.tag('Remote: another computer', IX + IW / 2, 610, { on: 7, now: ['7@remote'], wait: '@remote' });
    return { s: s };
  };

  // step 7: one question for each row, then its two answers
  S[7] = function () {
    var s = '', X = 96, W = 1088, Y = 120, HD = 64, H = 82, C = [X + 26, 366, 800], R = [
      ['Where does it run?', 'On your computer', 'On another computer', 2, '@where', '@local', '@remote'],
      ['Who starts it?', 'Your app', 'It is always on', 3, '@who', '@app', '@always'],
      ['Who uses it?', 'Only you', 'Many people', 4, '@who', '@only', '@many'],
      ['How do they talk?', 'Inside your computer', 'Over the internet', 5, '@how', '@stay', '@internet', 7],
      ['Name in MCP', '', 'Streamable HTTP', 6, '@mcp', '@standard', '@streamable', 7]];
    s += part('<rect class="sheet" x="' + X + '" y="' + Y + '" width="' + W + '" height="' + (HD + 5 * H + 4) + '" rx="12"/><path d="M' + X + ',' + (Y + HD) + ' H' + (X + W) + '" stroke="#C9D3E6" stroke-width="2"/>', KP({ on: 0 }));
    s += part(k.icon('code', C[1] + 14, Y + 33) + text(C[1] + 42, Y + 41, 'Local server', B), KP({ on: 1, now: [], wait: 0 })) + part(k.icon('web', C[2] + 14, Y + 33) + text(C[2] + 42, Y + 41, 'Remote server', B), KP({ on: 1, wait: 400 }));
    R.forEach(function (r, i) {
      var y = Y + HD + 2 + i * H + H / 2, b2 = r[7] || r[3], hl = function (x, w) { return '<rect class="hl" x="' + (x - 14) + '" y="' + (y - 25) + '" width="' + w + '" height="50" rx="8"/>'; };
      if (i) s += part('<path d="M' + (X + 24) + ',' + (y - H / 2) + ' H' + (X + W - 24) + '" stroke="#E3E7EF" stroke-width="1.6"/>', KP({ on: 0 }));
      s += part(text(C[0], y + 8, r[0], { c: 'k' }), KP({ on: r[3], wait: r[4] }));
      s += part(hl(C[1], 408) + (r[1] ? text(C[1], y + 8, r[1]) : text(C[1], y + 8, 'Standard input and output <tspan style="font-weight:700">(stdio)</tspan>')), KP({ on: r[3], now: [r[3] + r[5]], wait: r[5] })) + part(hl(C[2], 382) + text(C[2], y + 8, r[2]), KP({ on: b2, now: [b2 + r[6]], wait: r[6] }));
    });
    return { s: s };
  };

  // step 8: one request. Each part of the trip gets a number and stays
  S[8] = function () {
    var s = '', HX = 292, HW = 420, SX = 940, SW = 244, CX = 584, CW = 112, G0 = 712, G1 = 940, IX = 308, IW = 252, YA = [226, 322, 418], fly = function (id, mv, b, w, a, z) { var u = k.when(b, w); k.fly(id, mv, [[0, a, 0], [u, a, 0], [u + 200, a, 1, IO], [u + 1500, z, 1]]); };
    s += t.who('Nina', 170, 420, 1.5, { on: 1, now: ['5@nina', '6@nina', '9@nina'], wait: 0 }) + part(k.bubble(176, 214, 'Fix issue 42', 172), KP({ on: 1, now: ['1@issue'], wait: '@issue' })) + t.ar('M220,380 H268', [280, 380], { on: 1, wait: '@issue+400' });
    s += t.win(HX, 112, HW, 520, 'Claude Code', 'claude', { on: 1, now: ['5@host', '8@host'], wait: 200 }) + t.win(SX, 112, SW, 376, 'GitHub server', 'github', { on: 1, now: ['3@server', '6@server', '7@server'], wait: 500 });
    s += t.net(434, 224, .66, 'n8', { on: 1, now: ['4@model', '8@model'], wait: 300 }, 'Model') + t.block(CX, 194, CW, 256, 'Client', CLI[0], CLI[1], { on: 1, now: ['3@client', '6@client'], wait: 400 });
    s += part('<rect class="sheet pick" x="' + (SX + 14) + '" y="336" width="' + (SW - 28) + '" height="134" rx="12"/>' + k.head(SX + 14, 336, SW - 28, 'github', 'GitHub', '#EEE8F5') + k.slip(SX + 46, 428, .72, '#84749B') + text(SX + 70, 436.2, 'Issue 42'), KP({ on: 1, now: ['7@github'], wait: 700 }));
    var go = function (i, n, lb, o, back, c) { var y = YA[i]; return t.ar(back ? 'M' + (G1 - 8) + ',' + y + ' H' + (G0 + 20) : 'M' + (G0 + 8) + ',' + y + ' H' + (G1 - 20), [back ? G0 + 8 : G1 - 8, y], o, c || NAVY, back ? { a: 180 } : {}) + k.num(G0 + 24, y - 24, n, o) + part(text(G0 + 48, y - 16, lb), KP(Object.assign({}, o, { now: [] }))); };
    // 2: the tool   3: the list   4: the request
    s += t.row(SX, 238, SW, 'Tool: read issue', '', { on: 2, now: ['2@tool', '4@tool'], wait: '@job' }) + go(0, 1, 'List of tools', { on: 3, now: ['3@list'], wait: '@asks' }, 1, '#8793AC');
    s += go(1, 2, 'Read issue 42', { on: 6, now: ['6@sends'], wait: '@sends' });
    s += part(k.paper(IX, 336, IW, 134, 'Context', '#8DA3C4'), KP({ on: 1, now: ['8@context'], wait: '@issue+700' })) + t.txt(IX + 26, 428, 'Fix issue 42', { on: 1, wait: '@issue+900' });
    // 5: the host asks   6: yes
    s += part(k.ask(IX, 500, IW, 'Read issue 42?'), KP({ on: 5, now: ['5@asks'], wait: '@asks' })) + part('<rect x="' + (IX + IW / 2 + 8) + '" y="558" width="' + (IW / 2 - 24) + '" height="40" rx="8" fill="#fff" stroke="#C3CAD8" stroke-width="1.4"/>' + text(IX + IW * .75 - 4, 586.2, 'Yes', { a: 'middle' }), KP({ on: 5, off: '6@yes', wait: '@asks' }));
    s += part('<rect x="' + (IX + IW / 2 + 8) + '" y="558" width="' + (IW / 2 - 24) + '" height="40" rx="8" fill="' + GREEN + '"/><text x="' + (IX + IW * .75 - 4) + '" y="586.2" text-anchor="middle" style="fill:#fff;font-weight:650">Yes</text>', KP({ on: 6, wait: '@yes' }));
    // 7: the text comes back   8: into the context
    s += go(2, 3, 'Issue text', { on: 7, now: ['7@sends'], wait: '@sends' }, 1, GREEN);
    s += k.num(IX + IW - 24, 362, 4, { on: 8, wait: '@puts' }) + t.txt(IX + 26, 458, 'Text of issue 42', { on: 8, wait: '@text' }, t.G);
    s += t.tag('No copying', 172, 540, { on: 9, now: ['9@copied'], wait: '@copied' });
    s += part('<g id="o8">' + k.slip(0, 0, .8) + '</g>', { on: 6, off: 7, cls: 'plain keep' }) + part('<g id="r8">' + k.slip(0, 0, .8, GREEN) + '</g>', { on: 7, off: 8, cls: 'plain keep' });
    return { s: s, dy: 2, go: {
      4: function (mv) { k.pulse('n8', mv, [k.when(4, '@picks'), k.when(4, '@writes')]); },
      6: function (mv) { fly('o8', mv, 6, '@sends', [738, YA[1] + 24], [896, YA[1] + 24]); }, 7: function (mv) { fly('r8', mv, 7, '@sends', [896, YA[2] + 24], [738, YA[2] + 24]); }, 8: function (mv) { k.pulse('n8', mv, [k.when(8, '@model')]); } } };
  };
})();
