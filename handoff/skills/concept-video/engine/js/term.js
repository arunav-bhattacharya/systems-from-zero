/* The terminal of a film with "terminal": "zsh" in cv.json or story.json: the default theme of oh-my-zsh, robbyrussell, and the colours of the plugin fast-syntax-highlighting for the commands.
   The owner chose both on 27 December 2026. ui.js and work.js draw the older look, with the Homebrew colours; this file changes it. Without the key an old film stays as it was.

   In a film:
     commands.txt      each command of the film, with an empty line between two of them, without "$ ". A command can have more lines, with \ at the end, as in the scene. cv.py finds the colours
                       and puts them into KIT.LINES. A command that is not in the file stops the build.
     k.dir = 'bookshop'      the folder in the prompt, at the beginning of a step
     T.cmd(id, x, y, '$ docker ps', o)      the same in the opening (screen.js). Its window is narrow: k.dir = '' before k.scr gives the arrow alone.
     t.cmd(x, y, w, '$ docker ps', o)      a line that begins with "$ " gets the prompt. Output has no "$ ".
     t.typ('id', x, y, w, '$ docker build .', o, at, ms)      a command that is typed. Only at a few good places, where the voice introduces an important command; 42 to 48 ms for a letter; it ends before the voice
                       speaks about the result, and nothing waits for it. The step gives its drawing through k.typed({ s: s, dy: 0, go: go }, number of its sentences). */
(function () {
  var k = KIT, t = k.work, LINES = k.LINES = {}, cmd = k.cmd, term = k.term; k.dir = '~';
  var PROMPT = function () { return '<tspan fill="#3FD36B" font-weight="700">➜</tspan>  ' + (k.dir ? '<tspan fill="#3CCFE0">' + k.dir + '</tspan> ' : ''); };
  // an error of its own for each command that is not in commands.txt, so that cv.py can name all of them at one time
  var miss = function (s) { setTimeout(function () { throw new Error('no colours for the command: ' + s); }); };
  k.cmd = function (x, y, w, t, bad) {
    if (/^\$ /.test(t) && !LINES[t]) miss(t);
    return cmd(x, y, w, (/^\$ /.test(t) ? PROMPT() : '') + (LINES[t] || t), bad);
  };
  // the small strip with one command: the arrow alone, because the strip has no room for a folder
  var chip = t.chip; t.chip = function (x, y, w, s, o) { var d = k.dir; k.dir = ''; var r = chip(x, y, w, s, o).replace('fill="#000"', 'fill="#15171A"'); k.dir = d; return r; };
  // the terminal of the opening (screen.js): T.cmd and the dark window with the title Terminal or Log. It is a page and no SVG, so a tspan becomes a span. The lines of Claude Code there are another program: they stay as they are
  k.shell = { bg: '#15171A', bar: '#2F3238', ink: '#E9EBEE', line: function (s) {
    if (/^\$ /.test(s) && !LINES[s]) miss(s);
    return '<span style="white-space:pre">' + ((/^\$ /.test(s) ? PROMPT() : '') + (LINES[s] || s)).replace(/<tspan fill="([^"]*)"( font-weight="700")?( text-decoration="underline")?>/g, function (_, c, b, u) { return '<span style="color:' + c + (b ? ';font-weight:700' : '') + (u ? ';text-decoration:underline' : '') + '">'; }).replace(/<\/tspan>/g, '</span>') + '</span>';
  } };
  // typ: a command that is typed, letter by letter, with a block for the cursor. id: a name for this line; at: when the typing starts (ms in its sentence); ms: the time for one letter. The prompt is there before it.
  // A step with typed lines gives its drawing through k.typed(drawing, number of its sentences)
  var Q = [];
  t.typ = function (id, x, y, w, s, o, at, ms) {
    if (!LINES[s]) { miss(s); return ''; } var head = /^\$ /.test(s), raw = s.replace(/^\$ /, ''), pre = head ? (k.dir ? 4 + k.dir.length : 3) : raw.search(/\S/), n = raw.trim().replace(/&(lt|gt|amp|quot);/g, ' ').length, cx = x + 12 + 12 * pre;
    Q.push({ id: id, on: o.on, at: at, n: n, ms: ms || 45, hold: /\\$/.test(raw) ? 20 : 260 });      // hold: the cursor stays for a moment, but not when the command goes on in the next line
    return k.part(cmd(x, y, w, head ? PROMPT() : '') + '<clipPath id="' + id + 'c"><rect class="own" id="' + id + '" x="' + cx + '" y="' + (y - 18) + '" width="' + (12 * n + 4) + '" height="36"/></clipPath><g clip-path="url(#' + id + 'c)"><text class="mono term" xml:space="preserve" x="' + cx + '" y="' + (y + 7) + '">' + LINES[s].replace(/^ +/, '') + '</text></g><rect class="own" id="' + id + 'k" x="' + (cx + 1) + '" y="' + (y - 12) + '" width="10" height="24" fill="#E9EBEE" opacity="0"/>', Object.assign({ cls: 'code dark' }, o));
  };
  k.typed = function (d, beats) {
    var L = Q, go = d.go || {}, i; Q = []; for (i = 0; i <= beats; i++) (function (n, old) { go[n] = function (mv) { if (old) old(mv); L.forEach(function (l) {
      if (!mv || n !== l.on) { k.fly(l.id, false, [[0, [0, 0], 1]]); k.fly(l.id + 'k', false, [[0, [12 * l.n, 0], 0]]); return; }
      var end = l.at + l.n * l.ms, st = 'steps(' + l.n + ',end)', W = 12 * l.n; k.fly(l.id, mv, [[0, [-W - 4, 0], 1], [l.at, [-W, 0], 1, st], [end, [0, 0], 1]]); k.fly(l.id + 'k', mv, [[0, [0, 0], 1], [l.at, [0, 0], 1, st], [end, [W, 0], 1], [end + l.hold, [W, 0], 1], [end + l.hold + 30, [W, 0], 0]]); }); }; })(i, go[i]);
    d.go = go; return d;
  };
  k.term = function (x, y, w, h, title) { return term(x, y, w, h, title).replace('fill="#000"', 'fill="#15171A"') + (/^(Claude Code|Coding agent)$/.test(title) ? '' : '<text class="onb k" x="' + (x + w - 22) + '" y="' + (y + 28.4) + '" text-anchor="end">zsh</text>'); };      // the window of a coding agent is no shell
  var st = document.createElement('style'); st.textContent = 'text.mono.term{fill:#E9EBEE}.hl.hterm{fill:#2D3744}.part .hl.bar.hterm{fill:#3CCFE0}'; document.head.appendChild(st);
})();
