/* The camera: one big picture that stays the same, and a way into it. And small things that go along a line.
   k.pose([part of the picture, part of the screen])     where the camera must stand; null = the full picture. Each part is [x, y, w, h]
   k.cam(id, moving, [[ms, view], ...])                   moves the group id + 'cam'. A view is a name of k.VIEW, null, or two rects. The size changes by the same factor in each step, so the way looks straight
   k.see(id, on), k.fade(id, moving, at, on, ms)          a group is there or not, and comes or goes
   k.ring(x, y, w, h, r, o)                               a frame around a thing in the picture, with nothing in it
   k.dot(id, colour, tile), k.along(id, path, moving, at, ms)   a request (a dot) or a plan (a tile of known.js) that goes along the path of an arrow
   Put the picture in <g clip-path><g id="...cam">...</g></g>, so that it never goes over the title. Example: example/big-picture.js */
(function () {
  if (KIT.cam) return;
  var k = KIT, E = 'cubic-bezier(.45,0,.2,1)', FLY = k.fly; k.VIEW = {};
  k.pose = function (v) { v = typeof v === 'string' ? k.VIEW[v] : v; if (!v) return [[0, 0], 1]; var r = v[0], q = v[1], s = Math.min(q[2] / r[2], q[3] / r[3]); return [[q[0] + q[2] / 2 - (r[0] + r[2] / 2) * s, q[1] + q[3] / 2 - (r[1] + r[3] / 2) * s], s]; };
  k.ring = function (x, y, w, h, r, o) { return k.part('<rect class="own" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="' + (r + 6) + '" fill="none" stroke="#4F8AEA" stroke-opacity=".75" stroke-width="6"/>', k.work.KP(Object.assign({ now: [] }, o))); };
  // the camera moves in many small steps, so that the thing it looks at stays in a straight line: the size changes by the same factor in each step
  k.cam = function (id, mv, keys) {
    if (mv && k.fly !== FLY) { keys = [keys[0]]; mv = false; }      // before the first word of a step the engine asks for its first picture only
    var K = keys.map(function (q) { return [q[0], k.pose(q[1])]; }); if (!mv) { var z = K[K.length - 1][1]; k.morph(id + 'cam', false, [[0, z[0], z[1], 1]]); return; }
    var out = [], i, j, M = 24; for (i = 0; i < K.length; i++) { if (i && K[i][1][1] !== K[i - 1][1][1]) { var a = K[i - 1], b = K[i], sa = a[1][1], sb = b[1][1], fx = (b[1][0][0] - a[1][0][0]) / (sa - sb), fy = (b[1][0][1] - a[1][0][1]) / (sa - sb), X = a[1][0][0] + fx * sa, Y = a[1][0][1] + fy * sa;
        for (j = 1; j < M; j++) { var f = j / M, e = f * f * f * (f * (6 * f - 15) + 10), sc = sa * Math.pow(sb / sa, e); out.push([a[0] + (b[0] - a[0]) * f, [X - fx * sc, Y - fy * sc], sc, 1]); } }
      out.push([K[i][0], K[i][1][0], K[i][1][1], 1]); }
    k.morph(id + 'cam', mv, out);
  };
  k.see = function (id, on) { k.fly(id, false, [[0, [0, 0], on ? 1 : 0]]); };
  k.fade = function (id, mv, at, on, ms) { var a = on ? 0 : 1, b = on ? 1 : 0; k.fly(id, mv, [[0, [0, 0], a], [at, [0, 0], a], [at + (ms || 260), [0, 0], b]]); };
  // a request: a dot, or a small tile, that goes along a line
  k.dot = function (id, c, tile) { return k.part('<g id="' + id + '">' + (tile ? k.known(tile, 0, 0, 38) : '<g class="own"><circle r="10" fill="#fff"/><circle r="7.500" fill="' + (c || '#2F74DA') + '"/></g>') + '</g>', { on: 0, cls: 'keep' }); };
  k.along = function (id, d, mv, at, ms) {
    if (!mv) { k.see(id, 0); return; } var p = document.createElementNS('http://www.w3.org/2000/svg', 'path'); p.setAttribute('d', d); var T = p.getTotalLength(), M = 18, i, P = function (f) { var q = p.getPointAtLength(T * f); return [q.x, q.y]; }, K = [[0, P(0), 0], [at, P(0), 0]];
    for (i = 0; i <= M; i++) { var f = i / M; K.push([at + 80 + ms * f, P(f < .5 ? 2 * f * f : 1 - 2 * (1 - f) * (1 - f)), 1]); } K.push([at + ms + 200, P(1), 0]); k.fly(id, mv, K);
  };
})();
