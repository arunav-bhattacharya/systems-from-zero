/* The two pictures that most steps share, in the same places: the clinic and the lab in 3D, the coding assistant and the GitHub server drawn flat.
   Left: the clinic or the app. Right: the lab or the server. Between them: the sheet that the voice reads, and one arrow. */
(function () {
  var k = KIT, P = PRO, Q = P.Q, T = P.T, draw = P.draw, part = k.part, halo = k.halo, label = k.label, arrow = k.arrow, text = k.text, NAVY = k.NAVY, GREEN = k.GREEN, F = 1.25;
  var iso = function (X, Y, K) { return function (u, v, z) { var q = Q(0, 0, u, v, z || 0); return [X + K * q[0], Y + K * q[1]]; }; };
  var CX = 400, CY = 400, LX = 1026, LY = 408, at = iso(CX, CY, F), lat = iso(LX, LY, F), AY = 400, A0 = 626, A1 = 856, SX = 640;
  var DOC = { coat: 1, steth: 1, top: '#fff', topD: '#C9D1DF', hair: '#5A4A42' }, NURSE = { top: '#5F9A93', topD: '#477A74', pants: '#4F8780', pantsD: '#3F716B', hair: '#2B2523', badge: 1 }, TECH = { coat: 1, top: '#fff', topD: '#C9D1DF', skin: '#A97C5F', skinD: '#946A50', hair: '#2B2523', flip: 1 };
  var dk = at(-44, 0), ni = at(46, -20), nu = at(82, 22), te = lat(24, -16), mc = lat(-37, 31, 58);
  function tube(x, y, s) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + (s || 1) + ')"><path d="M-6,-15 V9 a6,6 0 0 0 12,0 V-15 Z" fill="#fff" stroke="#8793AC" stroke-width="1.5"/><path d="M-4.4,-3 V9 a4.4,4.4 0 0 0 8.8,0 V-3 Z" fill="#A8503F"/><rect x="-7.6" y="-20" width="15.2" height="7" rx="1.6" fill="' + NAVY + '"/></g>'; }
  function seat(x, y, s, who) { return draw('Chair', x + 10 * s, y - 8 * s, s) + draw('Figure', x + 10 * s, y + 6.8 * s, s, Object.assign({ sit: 1, pose: 'type' }, who || DOC)) + draw('Desk', x, y, s); }
  var place = {
    at: at, lat: lat, dk: dk, ni: ni, nu: nu, te: te, mc: mc, AY: AY, A0: A0, A1: A1, SX: SX, DOC: DOC, NURSE: NURSE, TECH: TECH, tube: tube, seat: seat,
    // ---- the clinic
    room: function (o) { return part(draw('Clinic', CX, CY, F), Object.assign({ cls: 'keep' }, o)); },
    doctor: function (o) { return part(halo(dk[0] + 2, dk[1], 78, 38) + seat(dk[0], dk[1], F), o); },
    nina: function (o) { return part(halo(ni[0], ni[1], 38, 18) + draw('Figure', ni[0], ni[1], F, Object.assign({ flip: 1 }, k.NINA)) + label(ni[0], ni[1] + 36, 'Nina'), o); },
    nurse: function (o, f) { return part(halo(nu[0], nu[1], 38, 18) + draw('Figure', nu[0], nu[1], F, Object.assign({ pose: 'carry' }, NURSE, f)), o); },
    lab: function (o, f) { return part(k.under(LX, LY, 72, 48, F) + draw('Lab', LX, LY, F, { tone: 'navy' }) + draw('Figure', te[0], te[1], F, Object.assign({}, TECH, f)), o); },
    measure: function (o) { return part('<rect class="ring" x="' + (mc[0] - 38) + '" y="' + (mc[1] - 30) + '" width="76" height="84" rx="12"/>', Object.assign({ cls: 'plain keep' }, o)); },
    cClinic: function (t, o, ic) { return part(label(0, 150, t, at(-104, 6, 92), { right: 336, from: [at(-104, 6, 92)[0], 170], icon: ic }), o); },
    cDoctor: function (t, o, ic) { return part(label(0, 150, t, [dk[0] + 20, dk[1] - 97], { left: 372, from: [412, 170], icon: ic }), o); },
    cNurse: function (t, o, ic) { return part(label(nu[0] + 8, nu[1] - 130, t, [nu[0] + 2, nu[1] - 102], { icon: ic }), o); },
    cLab: function (t, o, ic) { return part(label(1080, 178, t, lat(12, 48, 84), { from: [lat(12, 48, 84)[0], 198], icon: ic }), o); },
    cBill: function (t, o) { return part(label(0, 178, t, [mc[0] - 14, mc[1] - 26], { right: 958, from: [938, 198], icon: 'github' }), o); },
    // ---- the sheet between the two sides, and the arrows
    sheet: function (h, t, c, o, y) { return part(k.paper(SX, y || 128, 206, h, t, c), Object.assign({ cls: 'keep' }, o)); },
    line: function (i, t, o, bad, y0) { var y = (y0 || 128) + 84 + i * 42; return part(k.hi(SX + 10, y, 186, bad) + text(SX + 26, y + 8.2, t, bad ? { c: 'badt' } : {}), o); },
    out: function (o, t) { return part(arrow('M' + A0 + ',' + AY + ' H' + (A1 - 12), [A1, AY], NAVY) + (t ? text((A0 + A1) / 2, AY + 36, t, { a: 'middle' }) : ''), Object.assign({ cls: 'draw' }, o)); },
    back: function (o, t, c) { return part(arrow('M' + A1 + ',' + AY + ' H' + (A0 + 12), [A0, AY], c || GREEN, { a: 180 }) + (t ? text((A0 + A1) / 2, AY + 36, t, { a: 'middle' }) : ''), Object.assign({ cls: 'draw' }, o)); },
    // ---- the software in the same places
    N: [138, 474],
    user: function (o) { var n = place.N; return part(halo(n[0], n[1], 38, 18) + draw('Figure', n[0], n[1], 1.22, k.NINA) + label(n[0], n[1] + 40, 'Nina'), o); },
    app: function (o) { return part('<rect class="sheet pick" x="190" y="128" width="422" height="404" rx="14"/>' + k.head(190, 128, 422, 'claude', 'Claude Code', '#EDF1F8') + '<path class="rule" d="M398,178 V532"/>', Object.assign({ cls: 'keep' }, o)); },
    host: function (o) { return part(label(0, 153, 'Host', null, { right: 602 }), o); },
    asked: function (o) { return part(k.bub(222, 196, 164, 'Fix issue 42'), Object.assign({ cls: 'keep' }, o)); },
    wait: function (o) { return part(k.bub(204, 252, 74, '', '#F0EDE6') + k.dots(241, 274), Object.assign({ cls: 'keep' }, o)); },
    reply: function (o) { return part(k.bub(204, 252, 164, 'I can read it.', '#DDE9DF'), Object.assign({ cls: 'keep' }, o)); },
    model: function (o, id) { return part('<ellipse class="halo" cx="505" cy="250" rx="72" ry="58"/><g transform="translate(505 250) scale(.74)">' + k.net(id || '') + '</g>' + label(505, 330, 'Model'), o); },
    client: function (o) { return part(label(0, AY + 6, 'Client', null, { right: 602, icon: 'code' }), o); },
    server: function (o) { return part('<rect class="sheet pick" x="872" y="196" width="308" height="304" rx="14"/>' + k.head(872, 196, 308, 'serve', 'GitHub server', '#EEE8F5'), Object.assign({ cls: 'keep' }, o)); },
    tool: function (o) { return part(k.hi(886, 282, 280) + text(904, 290.2, 'Tool', { c: 'k' }) + text(972, 290.2, 'read an issue'), o); },
    bill: function (o) { return part('<rect class="sheet pick" x="892" y="336" width="268" height="140" rx="12"/>' + k.head(892, 336, 268, 'github', 'GitHub', '#EEE8F5') + k.hi(904, 430, 244) + k.slip(926, 430, .72, '#84749B') + text(948, 438.2, 'Issue 42'), o); }
  };
  k.place = place;
})();
