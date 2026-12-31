/* The pictures of the steps. S[n] returns { s: the drawing, dy: move it down, go: { sentence: function (moving) {...} } }.
   part(drawing, { on, off, now, wait, cls }): it appears at sentence `on` and leaves at `off`; at the sentences of `now` it has the
   highlight. A time is a word of the sentence: wait: '@model', now: ['2@model']. See references/build.md. */
(function () {
  var k = KIT, S = k.S, part = k.part, draw = k.draw, label = k.label, arrow = k.arrow, halo = k.halo, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, BAD = k.BAD, R = k.REAL;

  S[1] = function () {
    var s = part(halo(196, 474, 40, 19) + draw('Figure', 196, 474, 1.22, Object.assign({ pose: 'phone' }, k.NINA)) + label(196, 516, 'Nina'), { on: 1, now: [1], wait: '@nina' });
    s += part(R.win(), { on: 1, cls: 'keep', wait: '@chat' }) + part(R.asked('What is my late fee?'), { on: 1, cls: 'keep', wait: '@late' });
    s += part('<g transform="translate(' + R.net[0] + ' ' + R.net[1] + ')"><ellipse class="halo" cx="0" cy="0" rx="92" ry="78"/>' + k.net('nn') + '</g>' + label(R.net[0], 354, 'Model'), { on: 2, now: ['2@model', 3], wait: '@model' });
    s += part(k.xmark(642, 406) + text(664, 414, 'Late fee rules'), { on: 3, now: [3], cls: 'keep', wait: '@late' });
    return { s: s, dy: 20, go: { 2: function (moving) { k.pulse('nn', moving, [k.when(2, '@model')]); } } };
  };

  S[2] = function () {
    var s = part(draw('Clinic', 400, 400, 1.25), { on: 1, cls: 'keep' }) + part(label(300, 150, 'Clinic'), { on: 1, now: ['1@clinic', '2@clinic'], wait: '@clinic' });
    s += part(label(620, 150, 'Model = doctor', null, { icon: 'model' }), { on: 2, now: ['2@doctor'], wait: '@doctor' });
    return { s: s, dy: 20 };
  };
})();
