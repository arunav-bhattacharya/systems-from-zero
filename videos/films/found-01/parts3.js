/* The comparison of steps 3 and 4, in soft 3D. New objects:
   PRO.K.BirthBook {s}      a thick open book on a board: the book of births at the town office
   PRO.K.TownSchool {}      a small school with a wide roof, two rows of windows and its name over the door
   t.paper(x, y, list)      a paper from the front, 250 x 160: the page of the book or a photocopy; list as in t.seq, value = ok | bad | pen | gone. t.flame(x, y, z) = a small fire */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, n = P.n, box = P.box, r = P.r, onU = P.onU, part = k.part, text = k.text, KP = k.work.KP, C = t.C, SM = t.SM;
  // o.empty: the pages are gone, only the wooden stand is left
  K.BirthBook = function (x, y, o) {
    o = o || {}; var W = { t: '#E3D2B8', l: '#CDB592', r: '#BC9F78' }, pg = { t: '#FFFFFF', l: '#E6E1D6', r: '#D8D1C3' }, c = Q(0, 0, 0, 0, 33), i, b, l = '', w = '', s = P.shadow(0, 0, -88, 88, -60, 60) + box(0, 0, -88, 88, -60, 60, 0, 9, W); if (o.empty) return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '</g>';
    s += box(0, 0, -71, 71, -47, 47, 9, 13, { t: '#7C5468', l: '#63414F', r: '#533543' }) + box(0, 0, -67, -1, -43, 43, 13, 33, pg) + box(0, 0, 1, 67, -43, 43, 13, 33, pg);
    for (i = 0; i < 7; i++) { b = n(-31 + i * 10); l += 'M-60,' + n(b + 2.6) + ' H-8 M8,' + n(b + 2.6) + ' H60 '; w += 'M-58,' + b + ' h' + (20 + (i * 7) % 13) + ' M-30,' + b + ' h' + (10 + (i * 5) % 9) + ' M10,' + b + ' h' + (18 + (i * 5) % 14) + ' M40,' + b + ' h' + (9 + (i * 7) % 8) + ' '; }
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ') scale(' + (o.s || 1) + ')">' + s + '<g transform="matrix(1 .5 -1 .5 ' + n(c[0]) + ' ' + n(c[1]) + ')"><path d="' + l + '" stroke="#C9D3E6" stroke-width=".8"/><path d="' + w + '" stroke="#6E86AB" stroke-width="2.200" stroke-linecap="round"/><path d="M0,-43 V43" stroke="#C9C0B0" stroke-width="1.200"/></g></g>';
  };
  K.TownSchool = function (x, y) {
    var S1 = { t: '#EFECE6', l: '#DAD6CE', r: '#C9C4BB' }, WL = { t: '#8E9F66', l: '#EFE4D3', r: '#DCCDB6' }, s = P.shadow(x, y, -60, 60, -34, 30), f = '', i;
    s += box(x, y, -60, 60, -34, 30, 0, 4, S1) + box(x, y, -54, 54, -24, 26, 4, 62, WL);
    [-46, -24, 12, 34].forEach(function (u) { [8, 34].forEach(function (v) { f += r(u, v, 14, 16, '#CFDDEE', { s: 1, w: .8 }) + '<path d="M' + (u + 7) + ',' + v + ' v16" stroke="#fff" stroke-width="1.200"/>'; }); });
    f += r(-8, 32, 17, 26, '#3A4F7E', { s: 1 }) + '<path d="M.5,32 V58" stroke="#C9D3E6" stroke-width="1"/>' + r(-9, 9, 19, 14, '#fff', { s: 1, w: .8 }) + '<path d="M.5,12.500 V16.500 H4" stroke="#33456B" stroke-width="1.400" fill="none"/>';
    s += '<g transform="' + onU(x, y, -24, 62) + '">' + f + '</g>' + P.hip(x, y, 59, 30, 62, 26, P.T.olive);
    return s;
  };
  var PW = t.PW = 270, PHh = t.PHh = 168;
  t.paper = function (x, y, list, orig) { return t.seq(list, function (v, o) {
    if (v === 'gone') return part('<rect class="own" x="' + x + '" y="' + y + '" width="' + PW + '" height="' + PHh + '" rx="8" fill="#F6F8FC" stroke="#B4C0D6" stroke-width="2.200" stroke-dasharray="9 8"/>' + text(x + PW / 2, y + 92, orig ? 'the original is gone' : 'lost', SM(23, orig ? 'bad' : 'off')), KP(o));
    var nm = 'font-size:32px;font-weight:650;fill:', w1 = k.tw2('Mari', 32, 650), w2 = k.tw2('o', 32, 650), w3 = k.tw2('a', 32, 650), bad = v === 'bad', w = w1 + (bad ? w2 : w3) + (9 + k.tw2('Lind', 32, 650)), X = x + PW / 2 - w / 2, Y = y + 84;
    return part(t.hl(x, y, PW, PHh) + (orig ? '<g class="own"><rect x="' + (x - 7) + '" y="' + (y - 6) + '" width="' + (PW + 14) + '" height="' + (PHh + 12) + '" rx="9" fill="#7C5468"/><rect x="' + x + '" y="' + y + '" width="' + PW + '" height="' + PHh + '" rx="4" fill="#fff" stroke="#63414F" stroke-width="1.400"/></g>' : '<g class="own"><rect x="' + x + '" y="' + y + '" width="' + PW + '" height="' + PHh + '" rx="4" fill="#F3F4F6" stroke="#8A94A6" stroke-width="1.800"/></g>')
      + text(x + PW / 2, y + 34, orig ? 'the book' : 'photocopy', SM(21, orig ? '' : 'q'))
      + (bad || v === 'pen' ? '<rect class="own" x="' + (X + w1 - 2) + '" y="' + (Y - 28) + '" width="' + ((bad ? w2 : w3) + 4) + '" height="36" rx="5" fill="' + (bad ? '#F4C9BC' : '#DCE7FA') + '"/>' : '')
      + text(X, Y, 'Mari', { s: nm + '#1F2A44' }) + text(X + w1, Y, bad ? 'o' : 'a', { s: nm + (bad ? '#B24A31' : v === 'pen' ? '#2F62C4' : '#1F2A44') }) + text(X + w1 + (bad ? w2 : w3) + 9, Y, 'Lind', { s: nm + '#1F2A44' })
      + text(x + PW / 2, y + 116, 'born 3 May', SM(21.5)) + text(x + PW / 2, y + 150, orig ? 'the original' : v === 'pen' ? 'written with a pen' : 'from the book', { a: 'middle', s: 'font-size:20.5px;fill:#4A5670' }), KP(o)); }); };
  t.miniG = function (ok) { return '<g class="own"><rect x="-26" y="-34" width="52" height="68" rx="4" fill="#fff" stroke="' + (ok ? '#3F8F5F' : '#8A94A6') + '" stroke-width="2.200"/><path d="M-16,-18 h32 M-16,-5 h26 M-16,8 h32 M-16,21 h18" stroke="#9FB0CC" stroke-width="3.400" stroke-linecap="round"/></g>'; };
  t.flame = function (x, y, z) { return '<g class="own" transform="translate(' + x + ' ' + y + ') scale(' + z + ')"><path d="M0,0 C-20,0 -26,-16 -18,-30 C-14,-24 -11,-24 -9,-27 C-14,-42 -4,-54 4,-62 C4,-50 20,-42 22,-24 C24,-8 14,0 0,0 Z" fill="#DF8A6C" stroke="#A14B3A" stroke-width="2" stroke-linejoin="round"/><path d="M1,-2 C-9,-2 -11,-12 -6,-19 C-3,-16 -1,-17 0,-20 C1,-27 4,-30 6,-34 C8,-26 13,-20 12,-12 C11,-5 7,-2 1,-2 Z" fill="#F4DDAE"/></g>'; };
})();
