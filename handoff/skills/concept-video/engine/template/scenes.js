/* The pictures of the steps after the opening. S[n] returns { s: the drawing, dy: move it down, go: { sentence: function (moving) {...} } }.
   part(drawing, { on, off, now, wait, cls }): it appears at sentence `on` and leaves at `off`; at the sentences of `now` it has the highlight. A time is a word of the sentence: wait: '@model', now: ['2@model'].
   w = the helpers for real screens and cards. See references/build.md. Red, green and blue signs come from signs.txt (references/signs.md). */
(function () {
  var k = KIT, S = k.S, w = k.work, part = k.part, draw = k.draw, label = k.label;

  // step 2: the developer meets the same case, on real screens
  S[2] = function () {
    k.dir = 'bill-app';      // the folder in the prompt of the terminal. Each command of the film also stands in commands.txt
    var s = w.who('Nina', 170, 430, 1.6, { on: 1, now: [1], wait: 0 });
    s += w.issue(330, 104, 860, 190, 'A customer paid two times', 58, { on: 2, now: ['2@issue'], wait: '@issue' }, { repo: 'acme / bill-app', by: 'Support' });
    s += w.term(330, 330, 860, 220, 'Terminal', { on: 3, now: ['3@log'], wait: '@opens' }) + w.cmd(344, 402, 832, '$ grep payment app.log', { on: 3, wait: '@opens' });
    s += w.cmd(344, 446, 832, '14:02:11  POST /payments  62.40  no reply', { on: 3, wait: '@two' }) + w.cmd(344, 490, 832, '14:02:14  POST /payments  62.40  200 OK', { on: 3, wait: '@two+300' });
    return { s: s, dy: 4 };
  };

  // step 3: the everyday story, one time. Each told action must be seen
  S[3] = function () {
    var X = 840, s = part(draw('Clinic', 480, 330, 1.05), { on: 0, cls: 'keep' }) + part(draw('Figure', 500, 340, 1.1, { who: 'work', nr: 3 }) + label(480, 560, 'Nurse'), { on: 0, now: ['3@nurse'], cls: 'keep' });
    s += part(k.halo(170, 500, 40, 19) + draw('Figure', 170, 500, 1.3, { pose: 'phone', top: '#A8604F', topD: '#8E4F41', long: 1 }) + label(170, 560, 'Patient'), { on: 1, now: ['1@patient', '2@she'], wait: '@patient', cls: 'keep' });
    // the call is a line from the phone of the patient to the nurse: it breaks in the first sentence, and it is whole in the second one
    s += part(k.arrow('M205,400 C240,250 330,190 380,186', [386, 186], k.NAVY, { a: 0, dash: 1 }), { on: 1, off: '1@breaks', wait: '@calls', cls: 'draw' }) + part(k.xmark(290, 246), { on: 1, off: '2@calls', wait: '@breaks' }) + part(k.arrow('M205,400 C240,250 330,190 380,186', [386, 186], k.NAVY, { a: 0 }), { on: 2, wait: '@calls', cls: 'draw' });
    s += w.card(X, 130, 350, ['First call', 'The line breaks'], { on: 1, now: ['1@line'], wait: '@calls' });
    s += w.card(X, 250, 350, ['Second call', 'Two prescriptions'], { on: 2, now: ['2@two'], wait: '@calls' });
    s += w.card(X, 370, 350, ['Request 14 is here already', 'One prescription'], { on: 3, now: ['3@number'], wait: '@number' });
    return { s: s, dy: 4 };
  };
})();
