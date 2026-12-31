/* The opening scene of a film (step 1). No title and no step counter: `bare: 1` in the result of the step. The problem happens in front of the viewer, large and moving;
   then the topic gets its name, and a promise says what the viewer can do at the end. The example: w02d3 "Context window".
   k.hook.move(id, moving, [[ms, {x, y, s, r, o}, easing], ...]) moves, turns (r, degrees), sizes (s) and fades (o) the group with this id. Draw the group around 0,0. */
(function () {
  var k = KIT, part = k.part, text = k.text, NAVY = k.NAVY, KP = k.work.KP, n = 0;
  var css = function (p) { return 'translate(' + p.x + 'px,' + p.y + 'px) rotate(' + (p.r || 0) + 'deg) scale(' + (p.s === undefined ? 1 : p.s) + ')'; };
  function move(id, moving, keys) {
    if (keys.length === 1) { moving = false; keys = [keys[0], [10].concat(keys[0].slice(1))]; }
    var t = 0, T = keys.map(function (q) { return t = Math.max(t, q[0] * k.RATE); }), D = t || 1;   // the times stay in order, also when a word comes early
    k.el(id).animate(keys.map(function (q, i) { return { transform: css(q[1]), opacity: q[1].o === undefined ? 1 : q[1].o, offset: T[i] / D, easing: q[2] || 'linear' }; }), { duration: moving ? D : 1, fill: 'forwards' });
  }
  var fs = function (z, w, c) { return 'font-size:' + z + 'px;font-weight:' + (w || 650) + (c ? ';fill:' + c : ''); };
  k.hook = {
    move: move, FALL: 'cubic-bezier(.5,0,.9,.55)', IO: 'cubic-bezier(.45,0,.25,1)', OUT: 'cubic-bezier(.2,.8,.3,1)',
    // a soft light on the floor, so that large objects stand on something. (x, y): its middle
    floor: function (x, y, rx, ry, o) { var id = 'hf' + (++n); return part('<defs><radialGradient id="' + id + '"><stop offset="0" stop-color="#B9C9E4" stop-opacity=".62"/><stop offset=".55" stop-color="#D5DFF0" stop-opacity=".42"/><stop offset="1" stop-color="#E6EDF8" stop-opacity="0"/></radialGradient></defs><ellipse cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + (ry || rx / 6) + '" fill="url(#' + id + ')"/>', KP(o || { on: 0 })); },
    // a person in the size of the scene (z 3 to 4). look: hair, clothes, pose
    person: function (x, y, z, look, o) { return part('<ellipse cx="' + x + '" cy="' + (y + 1) + '" rx="' + 17 * z + '" ry="' + 5.4 * z + '" fill="#8FA1C0" opacity=".28"/>' + k.draw('Figure', x, y, z, look), KP(o)); },
    // what a person says, in large letters: x = left edge, y = top edge, [tx, ty] = the point of the tail, at the mouth
    says: function (x, y, lines, tail, o, f) { f = f || {}; var z = f.size || 28, H = z * 1.32, w = Math.max.apply(null, lines.map(function (l) { return k.tw2(l, z, 650); })) + 48, h = lines.length * H + 30, bx = Math.min(Math.max(tail[0], x + 34), x + w - 34);
      return part('<g filter="url(#lift)"><path d="M' + (bx - 13) + ',' + (y + h - 2) + ' L' + tail[0] + ',' + tail[1] + ' L' + (bx + 13) + ',' + (y + h - 2) + ' Z" fill="' + (f.fill || '#DCE5F4') + '"/><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="20" fill="' + (f.fill || '#DCE5F4') + '"/></g>' + lines.map(function (l, i) { return text(x + 24, y + 15 + H * (i + .74), l, { s: fs(z, 650, f.ink) }); }).join(''), KP(o)); },
    // a word that falls on the picture like a stamp
    stamp: function (x, y, t, o, c) { var z = 34, w = k.tw2(t, z, 750) + 40; c = c || '#A24B3A'; return part('<g transform="translate(' + x + ' ' + y + ') rotate(-7)"><rect x="' + -w / 2 + '" y="-28" width="' + w + '" height="56" rx="10" fill="#fff" stroke="' + c + '" stroke-width="4"/>' + text(0, 12, t, { a: 'middle', s: fs(z, 750, c) }) + '</g>', KP(o)); },
    // the name of the topic: one or two large words, then one sentence that says what it is (its lines)
    name: function (x, y, words, lines, o, size) { var z = size || 60; return part(words.map(function (t, i) { return text(x, y + i * z * 1.04, t, { s: fs(z, 750, NAVY) + ';letter-spacing:-1px' }); }).join('') + lines.map(function (t, i) { return text(x, y + (words.length - 1) * z * 1.04 + 50 + i * 33, t); }).join(''), KP(o)); },
    // what the viewer can do at the end: rows = [[text, '@word'], ...], each row comes at its word in sentence b
    promise: function (x, y, rows, b) { return rows.map(function (q, i) { return part('<circle cx="' + (x + 15) + '" cy="' + (y + i * 47 - 8) + '" r="16" fill="#E2EEDF"/><g transform="translate(' + (x + 14) + ' ' + (y + i * 47 - 7) + ') scale(.82)">' + k.tick(0, 0) + '</g>' + text(x + 44, y + i * 47, q[0], { s: 'font-weight:650' }), KP({ on: b, wait: q[1] })); }).join(''); }
  };
})();
