/* The big picture: one cluster that stays the same in steps 7 to 11, with a camera. The camera goes into it for each word and comes back out.
   k.world(id, o) draws it. o.cp, o.ku: 1 = the thing is there, 0 = a pale free place (its word comes later). o.box: 'copy' or 'pod', what stands in the places of the nodes, o.fill = [[node, place, id, name, state], ...]
   k.cam(id, mv, keys): keys = [[ms, view, easing], ...]. A view is a name of k.VIEW or [rect of the world, rect of the screen].
   k.dot, k.along: a request that goes along a line. */
(function () {
  var k = KIT, t = k.work, text = k.text, W = [84, 112, 1112, 520], CP = [104, 158, 280, 456], N = [[404, 158, 772, 222], [404, 392, 772, 222]], E = 'cubic-bezier(.45,0,.2,1)', GAP = 201, FLY = k.fly;
  var spot = function (n, i) { return [N[n][0] + 160 + i * GAP, N[n][1] + 58, 186, 140]; };
  var hole = function (x, y, z) { return '<rect class="own" x="' + (x - z / 2) + '" y="' + (y - z / 2) + '" width="' + z + '" height="' + z + '" rx="' + z * .24 + '" fill="#fff" fill-opacity=".7" stroke="#A9B9D6" stroke-width="1.6" stroke-dasharray="6 6"/>'; };
  var nm = function (x, y, s, a) { return text(x, y, s, { a: a || 'middle', s: 'font-size:20px;font-weight:600' }); };
  k.WORLD = { W: W, CP: CP, N: N, spot: spot, ku: function (n) { return [N[n][0] + 82, N[n][1] + 112]; } };
  // one Pod, small: its box, its head, and in it the container with the app
  k.podBox = function (x, y, name, state, id) {
    var c = state === 'dead' ? ['#F7E7E2', '#B4553F'] : state === 'new' ? ['#E6F4EA', '#3F8F5F'] : ['#EEF4FF', '#326CE5'];
    return '<g class="own"><rect x="' + x + '" y="' + y + '" width="186" height="140" rx="14" fill="' + c[0] + '" stroke="' + c[1] + '" stroke-width="2.200" vector-effect="non-scaling-stroke"/></g><g' + (id ? ' id="' + id + '"' : '') + '>' + k.known('pod', x + 25, y + 26, 32, { state: state }) + nm(x + 48, y + 33, name, 'start') + '</g>' + k.crate(x + 20, y + 52, 146, 76, '', { state: state }) + '<g class="own"><rect x="' + (x + 63) + '" y="' + (y + 62) + '" width="60" height="56" rx="8" fill="#fff"/></g>' + k.known('bookshop', x + 93, y + 90, 42);
  };
  k.world = function (id, o) {
    var s = '', n, tiles = [['api', 'API server', 0, 0], ['etcd', 'etcd', 1, 0], ['controller', 'Controllers', 0, 1], ['scheduler', 'Scheduler', 1, 1]];
    s += '<defs><clipPath id="' + id + 'clip"><rect x="80" y="106" width="1120" height="532" rx="28"/></clipPath></defs><g clip-path="url(#' + id + 'clip)"><g id="' + id + 'cam">';
    s += '<g id="' + id + 'fr"><rect class="own" x="' + W[0] + '" y="' + W[1] + '" width="' + W[2] + '" height="' + W[3] + '" rx="26" fill="#EEF4FF" stroke="#326CE5" stroke-width="2.600"/>' + k.known('cluster', W[0] + 36, W[1] + 24, 30) + nm(W[0] + 60, W[1] + 31, 'Cluster', 'start') + '</g>';
    s += '<g id="' + id + 'cp"><rect class="own" x="' + CP[0] + '" y="' + CP[1] + '" width="' + CP[2] + '" height="' + CP[3] + '" rx="18" fill="#F4F3FB" stroke="#8F8CC4" stroke-width="1.6"' + (o.cp ? '' : ' stroke-dasharray="8 7"') + '/>' + (o.cp ? k.known('control-plane', CP[0] + 32, CP[1] + 34, 36) + nm(CP[0] + 58, CP[1] + 41, 'Control plane', 'start') : '')
      + tiles.map(function (q) { var x = CP[0] + 74 + q[2] * 132, y = CP[1] + 134 + q[3] * 172; return o.cp ? k.known(q[0], x, y, 72) + nm(x, y + 62, q[1]) : hole(x, y, 72); }).join('') + '</g>';
    for (n = 0; n < 2; n++) { var K = k.WORLD.ku(n);
      s += '<g id="' + id + 'n' + n + '"><g transform="translate(' + N[n][0] + ' ' + N[n][1] + ')">' + k.rack(N[n][2], N[n][3], '', 'web-' + (n + 1)) + '</g>' + (n ? '' : '<g id="' + id + 'x"><g transform="translate(' + N[0][0] + ' ' + N[0][1] + ')">' + k.rack(N[0][2], N[0][3], 'dead', 'web-1') + '</g></g>') + (o.ku ? k.known('kubelet', K[0], K[1] - 4, 72) + nm(K[0], K[1] + 58, 'kubelet') : hole(K[0], K[1] - 4, 72))
        + (o.fill || []).filter(function (f) { return f[0] === n; }).map(function (f) { var p = spot(n, f[1]); return '<g id="' + id + f[2] + '">' + (o.box === 'pod' ? k.podBox(p[0], p[1], f[3], f[4], id + f[2] + 'h') : k.crate(p[0], p[1] + 18, 186, 106, f[3], { sign: f[4] ? 0 : f[5] || 'bookshop', fs: 20, state: f[4], c: f[6] })) + '</g>'; }).join('') + '</g>'; }
    return s + '</g></g>';
  };
  // a frame around a thing in the picture, with nothing in it
  k.ring = function (x, y, w, h, r, o) { return k.part('<rect class="own" x="' + (x - 6) + '" y="' + (y - 6) + '" width="' + (w + 12) + '" height="' + (h + 12) + '" rx="' + (r + 6) + '" fill="none" stroke="#4F8AEA" stroke-opacity=".75" stroke-width="6"/>', t.KP(Object.assign({ now: [] }, o))); };
  // the places where the camera stands: [the part of the world, the part of the screen that it fills]
  var P0 = spot(0, 0);
  k.VIEW = { all: null, node: [N[0], [96, 118, 1088, 314]], pod: [P0, [110, 134, 558, 440]], app: [[P0[0] + 13, P0[1] + 44, 160, 92], [74, 116, 616, 500]], plane: [CP, [430, 116, 420, 512]], node2: [N[1], [230, 150, 960, 420]] };
  k.pose = function (v) { v = typeof v === 'string' ? k.VIEW[v] : v; if (!v) return [[0, 0], 1]; var r = v[0], q = v[1], s = Math.min(q[2] / r[2], q[3] / r[3]); return [[q[0] + q[2] / 2 - (r[0] + r[2] / 2) * s, q[1] + q[3] / 2 - (r[1] + r[3] / 2) * s], s]; };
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
