/* Thin-line objects: a renovation: a bedroom with painters, a bathroom with a pipe, tiles and a cabinet, the crews.
   PRO.K: WorkRoom, Paint, WorkBed, PaintCan, Crew, BathRoom, Tub, WallPipe, WallTiles, Cabinet, WallTape. (x, y) is the floor centre, u goes right and down, v right and up, z up. */
(function () {
  'use strict';
  var P = PRO, K = P.K, Q = P.Q, OAK = P.OAK, box = P.box, face = P.face, onU = P.onU, onV = P.onV, r = P.r, n = P.n, HL = P.HL, lw = P.lw, shadow = P.shadow;
  var line = function (d, c, w, a) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="' + n(w) + '" stroke-linecap="round" stroke-linejoin="round"' + (a || '') + '/>'; };
  var EDGE = { t: '#CDB79C', l: '#BBA386', r: '#A88F72' }, COPPER = '#C58E72', COPPERD = '#9C6A52';
  // a room under renovation: thick walls with a cut edge of the colour of clay, the floor in planks or tiles
  function shell(x, y, U, V, H, o) {
    var W = 6, s = shadow(x, y + 5, -U, U, -V, V), g = '', i;
    s += box(x, y, -U - W, U, -V, V + W, -6, 0, { t: o.floor || '#EADFCF', l: '#CFC2AE', r: '#B9AB95' });
    if (o.planks) for (i = -V + 14; i < V; i += 14) g += 'M' + Q(x, y, -U, i).map(n) + ' L' + Q(x, y, U, i).map(n) + ' '; else for (i = -V + 16; i < V; i += 16) g += 'M' + Q(x, y, -U, i).map(n) + ' L' + Q(x, y, U, i).map(n) + ' ';
    if (!o.planks) for (i = -U + 16; i < U; i += 16) g += 'M' + Q(x, y, i, -V).map(n) + ' L' + Q(x, y, i, V).map(n) + ' ';
    s += '<path d="' + g + '" stroke="' + HL + '" stroke-opacity=".16" stroke-width="' + lw(.8) + '" fill="none"/>';
    s += face([Q(x, y, -U, -V), Q(x, y, -U, V), Q(x, y, -U, V, H), Q(x, y, -U, -V, H)], o.left || '#E9E5DC') + face([Q(x, y, -U, V), Q(x, y, U, V), Q(x, y, U, V, H), Q(x, y, -U, V, H)], o.back || '#F4F1EA');
    s += face([Q(x, y, -U, V, H), Q(x, y, U, V, H), Q(x, y, U, V + W, H), Q(x, y, -U - W, V + W, H), Q(x, y, -U - W, -V, H), Q(x, y, -U, -V, H)], EDGE.t) + face([Q(x, y, U, V, H), Q(x, y, U, V + W, H), Q(x, y, U, V + W, -6), Q(x, y, U, V, -6)], EDGE.r) + face([Q(x, y, -U, -V, H), Q(x, y, -U - W, -V, H), Q(x, y, -U - W, -V, -6), Q(x, y, -U, -V, -6)], EDGE.l);
    return s + '<g transform="' + onV(x, y, -U, H) + '">' + (o.leftArt || '') + '</g><g transform="' + onU(x, y, V, H) + '">' + (o.backArt || '') + '</g>';
  }
  // a bedroom. o.c: the colour of the new paint, o.ready: the left wall has it too
  var BU = 62, BV = 56, BH = 98;
  K.WorkRoom = function (x, y, o) {
    var w = r(-24, 20, 48, 40, '#D3E1EC', { s: 1 }) + '<path d="M0,20 V60 M-24,40 H24" stroke="#FBFAF7" stroke-width="2.6"/>' + r(-27, 60, 54, 3, '#fff', { s: 1 });
    return shell(x, y, BU, BV, BH, { planks: 1, left: '#EDE9E1', leftArt: w });
  };
  // the new paint on its back wall: p = the share that is ready (0 to 1), c = the colour
  K.Paint = function (x, y, o) {
    var X = -BU + 2 * BU * o.p, e = '', i, z = [0, 5, -3, 4, -2, 3, 0]; if (o.p < 1) for (i = 6; i >= 0; i--) e += ' L' + n(X + z[i]) + ',' + (5 + i * 14.5); else e = ' L' + X + ',92 L' + X + ',5';
    return '<g transform="' + onU(x, y, BV, BH) + '"><path d="M' + -BU + ',5 L' + -BU + ',92' + e + ' Z" fill="' + o.c + '"/>' + (o.p < 1 ? '' : '<path d="M' + -BU + ',92.6 H' + BU + '" stroke="#fff" stroke-width="2.4"/>') + '</g>';
  };
  // the bed in the middle of the room: under a sheet, or ready (o.c, o.d: colours of the blanket)
  K.WorkBed = function (x, y, o) {
    var s = shadow(x, y, -27, 27, -14, 14);
    if (!o.c) { s += box(x, y, -27, 27, -14, 14, 0, 19, { t: '#FBFAF7', l: '#EFECE5', r: '#DDD8CE' }); return s + line('M' + Q(x, y, -14, -14, 17).map(n) + ' v11 M' + Q(x, y, 6, -14, 17).map(n) + ' v13 M' + Q(x, y, 27, 0, 16).map(n) + ' v10', '#BFB8AB', lw(1)); }
    s += box(x, y, -27, 27, -14, 14, 3, 9, OAK) + box(x, y, -26, 26, -13, 13, 9, 15, { t: '#fff', l: '#F1EEE8', r: '#DDD8CF' }) + box(x, y, -25, -16, -10, 10, 15, 19, { t: '#fff', l: '#F1EEE8', r: '#E4E0D8' }) + box(x, y, -11, 27, -14, 14, 7, 17, { t: o.c, l: o.d, r: o.d });
    return s;
  };
  K.PaintCan = function (x, y, o) { return '<ellipse cx="' + n(x + 1) + '" cy="' + n(y + 1) + '" rx="9" ry="4" fill="#17233F" fill-opacity=".14" filter="url(#soft2)"/><path d="M' + n(x - 7) + ',' + n(y - 13) + ' V' + n(y) + ' a7,3 0 0 0 14,0 V' + n(y - 13) + ' Z" fill="#DDE1E9" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/><ellipse cx="' + n(x) + '" cy="' + n(y - 13) + '" rx="7" ry="3" fill="' + o.c + '" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>'; };

  // ---- the people of the house: work clothes, a thing in the hand. o.job: paint | pipe | tile | fit | lead
  var JOB = {
    paint: { top: '#EFECE4', topD: '#D3CEC2', pants: '#E6E2D8', pantsD: '#CBC5B8', hair: '#7A5236' },
    pipe: { top: '#647382', topD: '#505E6C', pants: '#647382', pantsD: '#505E6C', hair: '#2F2A2A', skin: '#B98A6B', skinD: '#A1745A' },
    tile: { top: '#B29A7C', topD: '#968064', pants: '#6E675C', pantsD: '#5A544A', hair: '#A8794F' },
    fit: { top: '#C9BBA4', topD: '#AE9F87', pants: '#4B5A70', pantsD: '#3C495C', hair: '#8C9099' },
    lead: { top: '#E9E4DA', topD: '#CEC7B9', pants: '#4B4F5C', pantsD: '#3C404B', hair: '#6B3F2C', skin: '#D3A688', skinD: '#BD9073', long: 1 }
  };
  var ARM = { carry: [6.6, -56.5, 10, -48, 17.4, -48.6], walk: [6.6, -56.5, 10, -48, 17.4, -48.6], hold: [6.4, -56.5, 11, -52, 14.6, -60], raise: [6, -57, 14.6, -65, 14.6, -79], phone: [6.4, -56.5, 9.4, -47.6, 14.6, -52.6], stand: [6.6, -56.5, 9, -47, 9.4, -38], type: [6.2, -56, 9, -46, 13.6, -42] };
  K.Crew = function (x, y, o) {
    o = o || {}; var j = o.job || 'paint', w = Object.assign({}, JOB[j], o.who), p = o.pose || 'stand', a = ARM[p], O = ' stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '" stroke-linejoin="round"', h = [a[4], a[5]], s = '', t = '';
    if (j === 'lead') s += '<path d="M-8.4,-56.5 Q-8.2,-61.6 -3,-62.6 L-1.4,-62.6 L2,-49 L5.2,-62.4 Q8.8,-61.2 8.8,-56 L8,-37 Q0,-34.8 -7.4,-37 Z" fill="#C68F72"/><path d="M-7.9,-46 Q0,-43.4 8.4,-46" fill="none" stroke="#F6EFE4" stroke-width="2.6"/>' + '<path d="M-5.2,-74.4 Q-5,-84 2,-84 Q8.8,-83.8 9,-75.6 L12,-74.4 L11.6,-73 L-5.2,-73.4 Z" fill="#FBFAF7"' + O + '/><path d="M.6,-84 q-1.6,4 -1.4,9.8" fill="none" stroke="#B9B2A4" stroke-width="' + lw(1.2) + '"/>';
    if (j === 'paint') s += line('M-3.4,-62 L-3,-50 M5.4,-62 L5.4,-50', '#C9C3B5', 1.4);
    if (o.tool === 'roller') t += line('M' + h[0] + ',' + (h[1] + 9) + ' V' + (h[1] - 8) + ' h4', '#8792A8', 1.7) + '<rect x="' + (h[0] + .5) + '" y="' + (h[1] - 13.4) + '" width="13" height="6.4" rx="2.4" fill="' + (o.c || '#fff') + '"' + O + '/>';
    if (o.tool === 'wrench') t += '<g transform="translate(' + h[0] + ' ' + h[1] + ') rotate(18)"><rect x="-1.5" y="-15" width="3" height="19" rx="1.4" fill="#C9D1DF"' + O + '/><path d="M-4,-20 v5 h2.4 v3 h3.2 v-3 h2.4 v-5 h-2.4 v3 h-3.2 v-3 Z" fill="#C9D1DF"' + O + '/></g>';
    if (o.tool === 'tile') t += '<path d="M' + (h[0] - 5) + ',' + (h[1] - 15) + ' l13,-5 v15 l-13,5 Z" fill="#A9CBC9"' + O + '/>';
    if (o.tool === 'plan') t += '<path d="M' + (h[0] - 5) + ',' + (h[1] - 13) + ' l17,-4 v15 l-17,4 Z" fill="#fff"' + O + '/>' + line('M' + (h[0] - 1.6) + ',' + (h[1] - 8) + ' l10,-2.4 v6 l-10,2.4 Z', '#6E86AB', lw(1.4));
    if (o.tool === 'tape') t += '<rect x="' + (h[0] - 3.4) + '" y="' + (h[1] - 5) + '" width="8.4" height="8" rx="2" fill="#A06353"' + O + '/><circle cx="' + (h[0] + .8) + '" cy="' + (h[1] - 1) + '" r="2" fill="#F6EFE4"/>';
    s += t + line('M' + a[0] + ',' + a[1] + ' L' + a[2] + ',' + a[3] + ' L' + a[4] + ',' + a[5], w.top, 5) + '<circle cx="' + h[0] + '" cy="' + h[1] + '" r="2.4" fill="' + (w.skin || '#C99B7C') + '"/>';
    return '<g transform="translate(' + n(x) + ' ' + n(y) + ')' + (o.flip ? ' scale(-1 1)' : '') + '">' + K.Figure(0, 0, Object.assign({ pose: p }, w)) + s + '</g>';
  };

  // ---- the bathroom. The back wall is 168 units long; a pipe at 80 centimeters is 40 units from the left corner
  var U = 84, V = 38, H = 94, PZ = 32; P.BATH = { U: U, V: V, H: H, z: PZ, u: function (cm) { return -U + cm / 2; } };
  K.BathRoom = function (x, y) {
    var w = r(-18, 14, 32, 26, '#D3E1EC', { s: 1 }) + '<path d="M-2,14 V40" stroke="#FBFAF7" stroke-width="2.4"/>' + r(-20, 40, 36, 2.6, '#fff', { s: 1 }), b = '<g fill="#E8E2D6"><path d="M-60,16 q18,-7 34,1 q6,7 -8,9 q-22,4 -26,-10 Z M34,20 q14,-6 30,0 q8,8 -8,10 q-20,2 -22,-10 Z M-30,58 q10,-4 20,0 q4,6 -6,7 q-13,1 -14,-7 Z"/></g>';
    return shell(x, y, U, V, H, { floor: '#DDE4E6', left: '#E6EAE8', back: '#F1ECE3', leftArt: w, backArt: b });
  };
  // the tub at the right, in front of the wall
  K.Tub = function (x, y) {
    var s = shadow(x, y, 20, 78, V - 32, V - 4) + box(x, y, 18, 80, V - 30, V - 1, 0, 24, { t: '#FFFFFF', l: '#F4F3EF', r: '#DCDDDD' });
    return s + face([Q(x, y, 23, V - 26, 24.2), Q(x, y, 75, V - 26, 24.2), Q(x, y, 75, V - 5, 24.2), Q(x, y, 23, V - 5, 24.2)], '#CFE0E4') + face([Q(x, y, 23, V - 8, 24.2), Q(x, y, 75, V - 8, 24.2), Q(x, y, 75, V - 5, 24.2), Q(x, y, 23, V - 5, 24.2)], '#A9C2C8', { w: 0 });
  };
  // the pipe that comes up from the floor. o.cm: centimeters from the corner. o.end: only its end, which looks out of the wall
  K.WallPipe = function (x, y, o) {
    var u = P.BATH.u(o.cm), a = Q(x, y, u, V, 3.4), b = Q(x, y, u, V, PZ), e = Q(x, y, u, V - 8, PZ), s = '';
    if (!o.end) s += line('M' + a.map(n) + ' L' + b.map(n), HL, 5.2, ' stroke-opacity=".6"') + line('M' + a.map(n) + ' L' + b.map(n), COPPER, 4) + line('M' + n(a[0] - 1) + ',' + n(a[1]) + ' L' + n(b[0] - 1) + ',' + n(b[1]), '#E3BBA6', .9);
    return s + line('M' + b.map(n) + ' L' + e.map(n), HL, 6.4, ' stroke-opacity=".6"') + line('M' + b.map(n) + ' L' + e.map(n), COPPER, 5) + '<ellipse cx="' + n(e[0]) + '" cy="' + n(e[1]) + '" rx="2.7" ry="3.2" fill="' + COPPERD + '" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>';
  };
  // the tiles on the back wall. o.cm: where the hole is (the pipe comes through it)
  K.WallTiles = function (x, y, o) {
    var s = r(-U, H - 78, 2 * U, 78, '#BCD8D6', { s: 1 }), g = '', i, u = P.BATH.u(o.cm), T = 13;
    for (i = -U + 14; i < U; i += 14) g += 'M' + i + ',' + (H - 78) + ' V' + H + ' '; for (i = H - 78 + T; i < H; i += T) g += 'M' + -U + ',' + i + ' H' + U + ' ';
    return '<g transform="' + onU(x, y, V, H) + '">' + s + '<path d="' + g + '" stroke="#F4F8F7" stroke-width="1.5" fill="none"/>' + (o.cm ? '<circle cx="' + u + '" cy="' + (H - PZ) + '" r="5.4" fill="#5B6B74" stroke="' + HL + '" stroke-opacity=".6" stroke-width="' + lw(1) + '"/>' : '') + '</g>';
  };
  // the cabinet: a frame that is open at the front, so that its back with the hole shows; a basin on it. o.cm: its hole; o.away: units in front of the wall; o.pipe: the pipe is in the hole
  K.Cabinet = function (x, y, o) {
    var c = P.BATH.u(o.cm || 80), a = c - 30, b = c + 30, v1 = V - (o.away || 0), v0 = v1 - 12, z0 = 14, z1 = 54, WD = { t: '#E7D3B8', l: '#D2B995', r: '#B99E78' }, s = '', h, t = 3;
    s += face([Q(x, y, a + t, v1 - 1, z1), Q(x, y, b - t, v1 - 1, z1), Q(x, y, b - t, v1 - 1, z0), Q(x, y, a + t, v1 - 1, z0)], '#EFE3D0') + face([Q(x, y, a + t, v0, z0 + t), Q(x, y, b - t, v0, z0 + t), Q(x, y, b - t, v1 - 1, z0 + t), Q(x, y, a + t, v1 - 1, z0 + t)], '#D9C5A6') + face([Q(x, y, a + t, v0, z1), Q(x, y, a + t, v1 - 1, z1), Q(x, y, a + t, v1 - 1, z0), Q(x, y, a + t, v0, z0)], '#D9C5A6');
    s += '<g transform="' + onU(x, y, v1 - 1, 0) + '"><circle cx="' + c + '" cy="' + -PZ + '" r="5.4" fill="' + (o.pipe ? '#5B6B74' : o.away ? '#8C7A62' : '#5B6B74') + '" stroke="' + HL + '" stroke-opacity=".7" stroke-width="' + lw(1.1) + '"/></g>' + (o.pipe ? K.WallPipe(x, y, { cm: o.cm, end: 1 }) : '');
    // the frame in front: left side, floor, top, right side
    s += box(x, y, a, a + t, v0, v0 + 1, z0, z1, WD) + box(x, y, a, b, v0, v0 + 1, z0, z0 + t, WD) + box(x, y, b - t, b, v0, v1, z0, z1, WD) + box(x, y, a - 1, b + 1, v0 - 1.5, v1, z1, z1 + 5, { t: '#FFFFFF', l: '#F1F0EC', r: '#D9DADA' });
    h = Q(x, y, c, v0 + 5.4, z1 + 5); s += '<ellipse cx="' + n(h[0]) + '" cy="' + n(h[1]) + '" rx="13" ry="4.6" fill="#D5E3E6" stroke="' + HL + '" stroke-opacity=".5" stroke-width="' + lw(1) + '"/>';
    return s;
  };
  // the tape measure on the wall, from the corner to o.cm, at the height of the pipe
  K.WallTape = function (x, y, o) {
    var a = -U, b = P.BATH.u(o.cm), g = '', i, z = PZ + 14; for (i = a + 5; i < b; i += 5) g += 'M' + i + ',' + -z + ' v' + ((i - a) % 10 ? 2.4 : 4.4) + ' ';
    return '<g transform="' + onU(x, y, V - .5, 0) + '"><rect x="' + a + '" y="' + -z + '" width="' + (b - a) + '" height="6.4" fill="#FBF6EC" stroke="' + HL + '" stroke-opacity=".7" stroke-width="' + lw(1) + '"/><path d="' + g + '" stroke="#A06353" stroke-width="' + lw(1.4) + '"/><path d="M' + b + ',' + -(z + 3) + ' V' + -(PZ - 7) + '" stroke="#A06353" stroke-width="' + lw(1.8) + '" stroke-dasharray="' + lw(5) + ' ' + lw(4) + '"/></g>';
  };
})();
