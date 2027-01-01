/* The hall of the comparison (steps 6 and 7): a school hall with four desks, a teacher behind each one, and sixteen parents who go from queue to queue.
   Drawn with the shapes of the shared store (PRO); the people are the people of the engine.
   K.SchoolHall(x, y, o)   the room: floor, two walls, a clock (o.h, o.m), windows, a board; K.HallDesk one desk
   t.hall(id, plan)        the people: plan = { sentence: [place, ms, gap, ms of the way] }, place = 'hall' (they stand around), 'letter', 'digits', 'out' (gone). Gives { s, badges, go }
   t.hp(u, v, z)           a place of the hall on the page */
(function () {
  var k = KIT, t = k.tl, P = PRO, K = P.K, Q = P.Q, T = P.T, OAK = P.OAK, box = P.box, r = P.r, U = 150, V = 100, H = 104, X = 470, Y = 424, Z = 1.43;
  var DU = [-112, -40, 32, 104], DV = 70, HE = 'cubic-bezier(.45,0,.2,1)'; t.DU = DU;
  t.hp = function (u, v, z) { var q = Q(0, 0, u, v, z || 0); return [X + Z * q[0], Y + Z * q[1]]; };
  // a desk of a school: a wooden top, a panel at the front, a small pile of papers
  K.HallDesk = function (x, y) { var a = Q(x, y, -8, 2, 31); return P.shade(x, y, -24, 24, -12, 12, 0, .2) + box(x, y, -22, 22, -9, 10, 0, 28, { t: '#D8C2A0', l: '#CDB28A', r: '#A98D66' }, { R: 2 }) + box(x, y, -25, 25, -12, 12, 28, 31, { t: '#EBDCC4', l: '#D3BC97', r: '#B2976F' }, { R: 4 }) + box(a[0], a[1], -7, 7, -5, 5, 0, 3, { t: '#fff', l: '#EDF0F5', r: '#D9DFEA' }, { R: 1 }); };
  // the school hall: two walls, high windows, a board, a clock
  K.SchoolHall = function (x, y, o) {
    o = o || {}; var c = T.sage, g = '', w = '', i, hA = ((o.h || 8) % 12 + (o.m || 0) / 60) * Math.PI / 6, mA = (o.m || 0) * Math.PI / 30, ln = function (d, s, q) { return '<path d="' + d + '" fill="none" stroke="' + s + '" stroke-width="' + q + '" stroke-linecap="round" stroke-linejoin="round"/>'; };
    for (i = 0; i < 4; i++) w += r(-86 + i * 46, 16, 34, 48, '#D6E2F0', { s: 1, rx: 1 }) + ln('M' + (-69 + i * 46) + ',16 V64 M' + (-86 + i * 46) + ',38 h34', '#F7F8FB', 2);
    g += r(-U + 2, 78, 2 * U - 4, 3, '#C9B08F', { s: 1 });
    return P.room(x, y, U, V, H, c, g, w, 0, { ground: 'wood' });
  };
  t.hallRoom = function (o) { return k.part('<g class="obj">' + k.draw('SchoolHall', X, Y, Z, {}) + '</g>', Object.assign({ cls: 'keep', now: [] }, o)); };
  t.hallClock = function (h, m, o) { return t.clk(800, 156, 27, h, m, o); };
  // the teachers and their desks, from the back to the front
  var TE = [['cu16', 1], ['cu2', 1], ['cu9', 1], ['cu19', 1]];
  t.hallDesks = function (o) { return k.part('<g class="obj">' + DU.map(function (u, i) { var a = t.hp(u, DV + 20), b = t.hp(u, DV); return k.draw('Figure', a[0], a[1], Z * .98, { who: TE[i][0], nr: 1, flip: 1 }) + k.draw('HallDesk', b[0], b[1], Z, {}); }).join('') + '</g>', Object.assign({ cls: 'keep', now: [] }, o)); };
  // the name on the wall above a desk
  t.hallSign = function (i, s, o, kind) { var a = t.hp(DU[i], DV + 22, 101); return t.cell(a[0] - 54, a[1] - 22, 108, 35, s, t.now0(o), kind || 'blue', { nf: 1, s: 'font-size:22px;font-weight:650;fill:' + t.C[kind || 'blue'][2] }); };
  // sixteen parents: who, letter, the last two digits. The digits give the desk: 00 to 24 one, 25 to 49 two ...
  var PA = [['Jack', 'A', '31'], ['cu3', 'B', '88'], ['cu4', 'C', '07'], ['cu11', 'E', '62'], ['Sam', 'M', '15'], ['cu14', 'N', '54'], ['cu6', 'P', '79'], ['Olivia', 'S', '40'], ['cu10', 'S', '93'], ['cu20', 'S', '22'], ['Victor', 'S', '71'], ['cu22', 'S', '36'], ['cu8', 'S', '03'], ['Grace', 'S', '58'], ['Tom', 'S', '27'], ['cu7', 'T', '90']];
  var dl = function (p) { var c = p[1]; return c < 'G' ? 0 : c < 'M' ? 1 : c < 'S' ? 2 : 3; }, dd = function (p) { return Math.floor(+p[2] / 25); };
  var line = function (f, gap) { var n = [0, 0, 0, 0]; return PA.map(function (p) { var d = f(p); return [DU[d], DV - 24 - (n[d]++) * gap]; }); };
  var HALL = [[-120, 34], [-60, 40], [-4, 30], [52, 38], [-88, 6], [-30, 4], [26, 0], [84, 8], [-118, -28], [-58, -34], [0, -30], [60, -32], [-86, -66], [-26, -70], [32, -66], [94, -40]];
  HALL = HALL.map(function (q, i) { return (i >> 2) % 2 ? [q[0] + 15, q[1] + 15] : q; });      // the rows stand in the gaps of each other, so no plate lies on a face
  t.PLACE = { hall: HALL, letter: line(dl, 17), digits: line(dd, 24) }; t.PA = PA;
  if (line(dd, 24).filter(function (q) { return q[1] < DV - 24 - 72; }).length) throw new Error('the four queues are not equal');
  // ABC (the first three parents) step out of their queue
  t.PLACE.letterABC = t.PLACE.letter.map(function (q, i) { return i < 3 ? [q[0] + 36, q[1] - 14] : q; });
  t.hall = function (id, plan) {
    var keys = Object.keys(plan).map(Number).sort(function (a, b) { return a - b; }), sets = [], used = {}, s = '', bd = '';
    keys.forEach(function (j) { var p = plan[j][0]; if (p !== 'out' && !used[p]) { used[p] = 1; sets.push(p); } });
    sets.forEach(function (p) { PA.map(function (_, i) { return i; }).sort(function (a, b) { var A = t.PLACE[p][a], B = t.PLACE[p][b]; return A[0] - A[1] - B[0] + B[1]; }).forEach(function (i) { var q = t.hp(t.PLACE[p][i][0], t.PLACE[p][i][1]); s += '<g id="' + id + p + i + '"><g transform="translate(' + q[0].toFixed(1) + ' ' + q[1].toFixed(1) + ') scale(1)">' + k.draw('Figure', 0, 0, Z * .98, { who: PA[i][0], nr: 1 }) + '</g></g>'; }); });
    var at = function (p, i) { return t.hp(t.PLACE[p][i][0], t.PLACE[p][i][1]); };
    return { s: k.part('<g class="obj">' + s + '</g>', { on: 0, cls: 'keep' }), 
      // a mark on the chest of each parent, over all people. f(i) = [text, kind] or null; it moves as its parent
      badge: function (n, f, o) { used['b' + n] = 1; return PA.map(function (_, i) { var q = f(i); if (!q) return ''; var w = q[0].length > 1 ? 32 : 26, c = t.C[q[1] || '']; return k.part('<g id="' + id + 'b' + n + i + '"><g class="own"><rect x="' + -w / 2 + '" y="-13" width="' + w + '" height="26" rx="8" fill="' + c[0] + '" stroke="' + c[2] + '" stroke-width="1.700"/></g>' + k.text(0, 7, q[0], { a: 'middle', s: 'font-size:20px;font-weight:700;fill:' + c[2] }) + '</g>', Object.assign({ cls: 'keep', now: [] }, o)); }).join(''); },
      go: function (j, mv) {
        var a = null, b = null; keys.forEach(function (q) { if (q < j) a = plan[q]; if (q === j) b = plan[q]; }); var cur = (b || a || ['out'])[0], old = a && a[0], bs = Object.keys(used).filter(function (q) { return q[0] === 'b' && q.length < 3; });
        PA.forEach(function (_, i) {
          var mvs = b && mv && old && old !== 'out', w = b ? (b[1] || 0) + (b[2] || 0) * i : 0, ms = b ? b[3] || 900 : 0;
          sets.forEach(function (p) { var g = id + p + i;
            if (!mvs) { k.fly(g, false, [[0, [0, 0], p === cur ? 1 : 0]]); return; }
            if (cur === 'out') { if (p === old) k.fly(g, true, [[0, [0, 0], 1], [w, [0, 0], 1, HE], [w + ms, [-120, 60], 1], [w + ms + 200, [-150, 75], 0]]); else k.fly(g, false, [[0, [0, 0], 0]]); return; }
            var A = at(old, i), B = at(cur, i); if (p === cur) k.fly(g, true, [[0, [A[0] - B[0], A[1] - B[1]], 1], [w, [A[0] - B[0], A[1] - B[1]], 1, HE], [w + ms, [0, 0], 1]]); else k.fly(g, false, [[0, [0, 0], 0]]); });
          bs.forEach(function (n) { var g = id + n + i; if (!document.getElementById(g)) return; var C0 = function (p) { var q = at(p === 'out' ? old || 'hall' : p, i); return [q[0] + 2, q[1] - 62]; }; if (cur === 'out') { k.fly(g, mv, mv ? [[0, C0(old), 1], [w, C0(old), 1], [w + 160, C0(old), 0]] : [[0, [0, 0], 0]]); return; } if (!mvs) k.fly(g, false, [[0, C0(cur), 1]]); else k.fly(g, true, [[0, C0(old), 1], [w, C0(old), 1, HE], [w + ms, C0(cur), 1]]); }); });
      } };
  };
  // one person who walks alone: the head teacher. pts = places [u, v]
  t.head = function (id, o) { return k.part('<g id="' + id + '"><g class="obj">' + k.draw('Figure', 0, 0, Z * 1.02, { who: 'cu5', nr: 1 }) + '</g></g>', Object.assign({ cls: 'keep', now: [] }, o)); };
})();
