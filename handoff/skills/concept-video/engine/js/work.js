/* The flat parts of a step that shows the work of a developer: windows, rows, blocks, a laptop, a terminal, an editor, and the small pictures of the tools (their logos: logos.js).
   Each one is a finished part with its own highlight: k.work.card(x, y, w, ['line'], { on: 1, wait: '@word', now: [1] }). A video that needs another form writes it in its own parts.js. */
(function () {
  var k = KIT, P = PRO, K = P.K, Q = P.Q, n = P.n, draw = k.draw, part = k.part, halo = k.halo, label = k.label, arrow = k.arrow, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, bold = 'font-weight:650', B = { s: bold }, KP = function (o) { return Object.assign({ cls: 'keep' }, o); };
  var RED = '#C07F6E', at = function (g, u, v, z) { var q = Q(0, 0, u, v, z || 0); return [g.x + g.f * q[0], g.y + g.f * q[1]]; };
  var t = {
    B: B, bold: bold, KP: KP, at: at, RED: RED,
    L: function (b, w, d) { return k.when(b, w, 0) + (d || 0); },
    pic: function (name, x, y, z, o, f, r) { r = r || [24, 11]; return part(halo(x, y, r[0] * z, r[1] * z) + draw(name, x, y, z, f || {}), KP(o)); },
    who: function (name, x, y, z, o, f, tag) { return part(halo(x, y, 31 * z, 15 * z) + draw('Figure', x, y, z, Object.assign({}, k.CAST[name] || name, f)) + (tag === 0 ? '' : label(x, y + 40, tag || name)), o); },
    net: function (x, y, z, id, o, tag) { return k.brain(x, y, z, id, o, tag); },
    tag: function (s, x, y, o) { return part(label(x, y, s), o); },
    ltag: function (s, x, y, o) { return part(label(0, y, s, null, { left: x }), o); },
    txt: function (x, y, s, o, f) { return part(text(x, y, s, f), KP(o)); },
    note: function (x, y, s, o, a) { return part(k.small(x, y, s, a), KP(o)); },
    win: function (x, y, w, h, title, icon, o, fill) { return part('<rect class="hl" x="' + (x - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="18"/>' + k.win(x, y, w, h, title, icon, fill), KP(o)); },
    paper: function (x, y, w, h, title, c, o) { return part('<rect class="hl" x="' + (x - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="14"/>' + k.paper(x, y, w, h, title, c), KP(o)); },
    row: function (x, y, w, a, b, o, f) { return part('<rect class="hl" x="' + (x + 12) + '" y="' + (y - 31) + '" width="' + (w - 24) + '" height="44" rx="8"/>' + text(x + 24, y, a) + (b ? text(x + w - 24, y, b, Object.assign({ a: 'end', s: bold }, f)) : ''), KP(o)); },
    // a line of code or output with its own highlight. w: the width of the bar; bad: a red bar
    line: function (x, y, w, s, o, bad) { return part(k.hi(x, y, w, bad) + k.mono(x + 12, y + 8, s), Object.assign({ cls: 'code' }, o)); },
    // the dark screens: a terminal and its lines, an editor and its lines (the drawings are in the engine: ui.js)
    term: function (x, y, w, h, title, o) { return part('<rect class="hl" x="' + (x - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="18"/>' + k.term(x, y, w, h, title), KP(o)); },
    ide: function (x, y, w, h, title, o, note) { return part('<rect class="hl" x="' + (x - 7) + '" y="' + (y - 7) + '" width="' + (w + 14) + '" height="' + (h + 14) + '" rx="18"/>' + k.ide(x, y, w, h, title, note), KP(o)); },
    cmd: function (x, y, w, s, o, bad) { return part(k.cmd(x, y, w, s, bad), Object.assign({ cls: 'code dark' }, o)); },
    // a command that is typed: engine/js/term.js draws the typing with "terminal": "zsh". With the old green look the line comes at once
    typ: function (id, x, y, w, s, o) { return t.cmd(x, y, w, s, o); },
    src: function (x, y, w, n, s, o, kind) { return part(k.src(x, y, w, n, s, kind), Object.assign({ cls: 'code dark' }, o)); },
    // one command on a light page: a black strip
    chip: function (x, y, w, s, o) { return part('<rect x="' + x + '" y="' + (y - 17) + '" width="' + w + '" height="34" rx="8" fill="#000"/>' + k.cmd(x + 2, y, w - 4, s), Object.assign({ cls: 'code dark' }, o)); },
    // a sheet with lines of code: lines = [[html, options of the line]]; o: options of the sheet; c: its colour; H: the height of a line
    code: function (x, y, w, title, lines, o, c, H) { H = H || 42; return t.paper(x, y, w, 80 + lines.length * H, title, c || '#8793AC', o) + lines.map(function (l, i) { return t.line(x + 12, y + 90 + i * H, w - 24, l[0], l[1] || { on: o.on, wait: o.wait, off: o.off }, l[2]); }).join(''); },
    card: function (x, y, w, rows, o, c) { rows.forEach(function (q, i) { if (k.tw(q) + (i ? 34 : 38) > w) throw new Error('card too narrow: ' + q); }); var h = 26 + rows.length * 34; return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="13"/><rect class="sheet" x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10"/><path d="M' + x + ',' + (y + 10) + ' v' + (h - 20) + '" stroke="' + (c || NAVY) + '" stroke-width="4" stroke-linecap="round"/>' + rows.map(function (q, i) { return text(x + 22, y + 38 + i * 34, q, i ? {} : B); }).join(''), KP(o)); },
    // a coloured block with a name in it: one block of a reply
    block: function (x, y, w, h, s, fill, stroke, o, sign) { var d = sign ? 19 : 0; if (k.tw(s) + 2 * d > w) throw new Error('block too narrow: ' + s); return part('<rect class="hl" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="14"/><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="10" fill="' + fill + '" stroke="' + stroke + '" stroke-width="1.6"/>' + (sign ? k.icon(sign, x + w / 2 + d - k.tw2(s, 24, 650) / 2 - 24, y + h / 2) : '') + text(x + w / 2 + d, y + h / 2 + 8.2, s, { a: 'middle', s: bold }), KP(o)); },
    ok: function (x, y, o) { return part(k.tick(x, y), KP(o)); }, no: function (x, y, o) { return part(k.xmark(x, y), KP(o)); },
    ar: function (d, tip, o, c, f) { return part(arrow(d, tip, c || NAVY, f), Object.assign({ cls: 'draw keep' }, o)); }
  };
  t.G = { s: 'font-weight:650;fill:#4C7A57' }; t.BAD = { s: 'font-weight:650;fill:#8E4636' };
  // a laptop from the front, w wide
  t.laptop = function (x, y, w, o, inner) { var h = w * .6; return part('<rect class="hl" x="' + (x - 8) + '" y="' + (y - 8) + '" width="' + (w + 16) + '" height="' + (h + 36) + '" rx="18"/><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="11" fill="#fff" stroke="#46536E" stroke-width="7"/><path d="M' + (x - 22) + ',' + (y + h + 6) + ' h' + (w + 44) + ' l-9,14 h-' + (w + 26) + ' Z" fill="#A9B2C4" stroke="#8792A8" stroke-width="1.4" stroke-linejoin="round"/>' + (inner || ''), KP(o)); };
  // the tools of a developer, 108 wide and 84 high, like k.dev: a terminal, an editor, a review bot, GitHub, a browser
  var LINE = function (y, a) { var x = -40; return a.map(function (q) { var s = '<path d="M' + x + ',' + y + ' h' + q[0] + '" stroke="' + q[1] + '" stroke-width="4.4" stroke-linecap="round"/>'; x += q[0] + 9; return s; }).join(''); };
  var TOOL = {
    term: ['#F3E3DA', k.logo('claude', 0, 9, 40)],
    edit: ['#DCE5F4', k.logo('vscode', 0, 9, 40)],
    bot: ['#F0E2DB', LINE(-8, [[26, '#7FA487']]) + LINE(6, [[34, '#C79C8C']]) + LINE(20, [[20, '#7FA487']]) + '<circle cx="22" cy="4" r="13" fill="#fff" stroke="#A06353" stroke-width="3"/><path d="M31,14 L41,26" stroke="#A06353" stroke-width="4.6" stroke-linecap="round"/><path d="M16,4 l4.4,4.6 l8,-9.4" fill="none" stroke="#5C8A67" stroke-width="2.8" stroke-linecap="round" stroke-linejoin="round"/>'],
    git: ['#E2D8EC', k.logo('github', 0, 9, 42)],
    web: ['#DDE4CB', '<rect x="-42" y="-16" width="84" height="12" rx="6" fill="#EEF0F4"/>' + LINE(8, [[36, '#D3D8E3']]) + LINE(20, [[24, '#D3D8E3']]) + '<rect x="12" y="8" width="30" height="16" rx="5" fill="#72824E"/>']
  };
  t.tool = function (kind, x, y, s) { if (!TOOL[kind]) return k.dev(kind, x, y, s); return '<g transform="translate(' + x + ' ' + y + ') scale(' + (s || 1) + ')" filter="url(#lift)"><rect x="-54" y="-42" width="108" height="84" rx="9" fill="#fff" stroke="#AEB8CB" stroke-width="1.4"/><path d="M-54,-24 V-33 a9,9 0 0 1 9,-9 H45 a9,9 0 0 1 9,9 V-24 Z" fill="' + TOOL[kind][0] + '" stroke="#AEB8CB" stroke-width="1.4"/><g fill="#fff"><circle cx="-44" cy="-33" r="2.6"/><circle cx="-36" cy="-33" r="2.6"/><circle cx="-28" cy="-33" r="2.6"/></g>' + TOOL[kind][1] + '</g>'; };
  k.SIGN.web = '<rect x="-9" y="-8" width="18" height="16" rx="2.6" fill="#fff" stroke="#72824E" stroke-width="1.6"/><path d="M-9,-3 H9" stroke="#72824E" stroke-width="1.6"/><path d="M-5,2.6 H3" stroke="#72824E" stroke-width="1.6" stroke-linecap="round"/>';
  k.work = t;
  k.typed = function (d) { return d; };      // see typ
})();
