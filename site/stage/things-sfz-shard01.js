/* ---- Systems from Zero · things for the lesson stage (writer shard01: the lessons shard-01 to shard-04) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function txt(x, y, t, size, o) {
    o = o || {};
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + '">' + esc(t) + '</text>';
  }

  // begin RingClock
  // RingClock: a large clock face that lies flat on a low round base, with hour ticks and no hands. Small flags on pins
  // stand on its rim, each with a letter and the colour of its owner. In this course: the ring of consistent hashing
  // (shard-02): a flag is a token of a node, a red dot is a key, and the key walks clockwise to the next flag.
  // o: marks (a list of [hour, letter]: hour 0 to 12, a float; the letter, 1 or 2 characters, picks the colour:
  //      A blue, B green, C orange, D purple, E red, F teal, and 2, 3, 4 the same as A, B, C),
  //    gap ([from hour, to hour, letter]: a slice of the face in the colour of that letter, clockwise: the arc that one
  //      token owns), key (an hour: a red dot on the face), hot (true: the key dot is large, with a red halo: a busy key),
  //    walk ([from hour, to hour]: a thick dark arrow along the rim, clockwise), highlight, enter, dim.
  // (x, y) is the centre of the face; the floor is at y + 8; the face is a circle of radius 70 in the floor plane. More than 12 marks are drawn as
  // coloured bars on the rim, with no flags and no letters.
  // Outline G.ringClock(x, y).
  var RC = { r: 70, h: 9 };
  var RC_COL = { A: '#5b8def', B: '#4caf72', C: '#e8964a', D: '#9b6fd0', E: '#d9534f', F: '#3fb3b0' };
  RC_COL['2'] = RC_COL.A; RC_COL['3'] = RC_COL.B; RC_COL['4'] = RC_COL.C;
  function rcCol(l) { return RC_COL[String(l || 'A').charAt(String(l || 'A').length - 1)] || RC_COL[String(l).charAt(0)] || RC_COL.A; }
  // a point of the face: hour h (12 at the back, 3 on the right), radius k (a share of r), height z
  function rcPt(x, y, h, k, z) {
    var t = h / 12 * 2 * Math.PI, r = RC.r * k, sx = Math.sin(t), sy = -Math.cos(t);
    var u = r * (sx + sy) / Math.SQRT2, v = r * (sx - sy) / Math.SQRT2;
    return [x + u + v, y + u / 2 - v / 2 - (z || 0)];
  }
  function rcArc(x, y, h0, h1, k, z) {        // the points of a clockwise arc from h0 to h1
    var d = ((h1 - h0) % 12 + 12) % 12; if (d === 0 && h1 !== h0) d = 12;
    var m = Math.max(2, Math.ceil(d * 6)), a = [];
    for (var i = 0; i <= m; i++) a.push(rcPt(x, y, h0 + d * i / m, k, z));
    return a;
  }
  function RingClock(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', i, rx = RC.r * Math.SQRT2, ry = rx / 2, h = RC.h;
    if (o.highlight) s += '<ellipse cx="' + n(x) + '" cy="' + n(y + h) + '" rx="' + n(rx + 12) + '" ry="' + n(ry + 6) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6"/>';
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y + h + 4) + '" rx="' + n(rx + 2) + '" ry="' + n(ry + 1) + '" fill="#000" fill-opacity=".10"/>';   // the shadow
    s += '<path d="M' + n(x - rx) + ',' + n(y) + ' v' + h + ' A' + n(rx) + ',' + n(ry) + ' 0 0 0 ' + n(x + rx) + ',' + n(y + h) + ' v' + (-h) + ' Z" fill="#b9874f" stroke="' + INK + '" stroke-width="1.4"' + NS + '/>';   // the base
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx) + '" ry="' + n(ry) + '" fill="#fdfaf5" stroke="' + INK + '" stroke-width="1.5"' + NS + '/>';   // the face
    if (o.gap && o.gap.length >= 2) {                                                     // the slice of one token
      var g = rcArc(x, y, o.gap[0], o.gap[1], .9);
      s += '<path d="M' + P([x, y]) + ' L' + g.map(P).join(' L') + ' Z" fill="' + rcCol(o.gap[2]) + '" fill-opacity=".32" stroke="' + rcCol(o.gap[2]) + '" stroke-width="1.2"' + NS + '/>';
    }
    s += '<ellipse cx="' + n(x) + '" cy="' + n(y) + '" rx="' + n(rx * .9) + '" ry="' + n(ry * .9) + '" fill="none" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/>';
    for (i = 0; i < 12; i++) {                                                            // the hour ticks
      var big = i % 3 === 0, p0 = rcPt(x, y, i, big ? .74 : .8), p1 = rcPt(x, y, i, .88);
      s += '<path d="M' + P(p0) + ' L' + P(p1) + '" stroke="' + INK + '" stroke-width="' + (big ? 2.4 : 1.2) + '" stroke-linecap="round"/>';
    }
    s += '<circle cx="' + n(x) + '" cy="' + n(y) + '" r="2.4" fill="' + INK + '"/>';
    if (o.walk && o.walk.length === 2) {                                                  // the walk of a key
      var w = rcArc(x, y, o.walk[0], o.walk[1], .64), e = w[w.length - 1], b = w[w.length - 2];
      s += '<path d="M' + w.map(P).join(' L') + '" fill="none" stroke="' + INK + '" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>';
      var ang = Math.atan2(e[1] - b[1], e[0] - b[0]), al = 8, aw = 5;
      var tip = [e[0] + Math.cos(ang) * 3, e[1] + Math.sin(ang) * 3];
      s += '<path d="M' + P(tip) + ' L' + P([tip[0] - Math.cos(ang) * al - Math.sin(ang) * aw, tip[1] - Math.sin(ang) * al + Math.cos(ang) * aw]) + ' L' + P([tip[0] - Math.cos(ang) * al + Math.sin(ang) * aw, tip[1] - Math.sin(ang) * al - Math.cos(ang) * aw]) + ' Z" fill="' + INK + '"/>';
    }
    if (o.key != null) {                                                                  // the key
      var kp = rcPt(x, y, o.key, .64);
      if (o.hot) s += '<ellipse cx="' + n(kp[0]) + '" cy="' + n(kp[1]) + '" rx="13" ry="7.5" fill="#e5534b" fill-opacity=".28" stroke="#c4302b" stroke-width="1.2"/>';
      s += '<ellipse cx="' + n(kp[0]) + '" cy="' + n(kp[1]) + '" rx="' + (o.hot ? 6.5 : 4.6) + '" ry="' + (o.hot ? 4 : 3) + '" fill="#e5534b" stroke="' + INK + '" stroke-width="1.2"' + NS + '/>';
    }
    // the flags, the far ones first
    var marks = (o.marks || []).slice(0, 48).map(function (m) { return { h: +m[0], l: m[1] == null ? '' : String(m[1]), p: rcPt(x, y, +m[0], 1) }; });
    if (marks.length > 12) {                                                              // many tokens: coloured bars on the rim, no flags
      marks.forEach(function (m) {
        var q = [rcPt(x, y, m.h - .09, .9), rcPt(x, y, m.h - .09, 1.01), rcPt(x, y, m.h + .09, 1.01), rcPt(x, y, m.h + .09, .9)];
        s += '<path d="M' + q.map(P).join(' L') + ' Z" fill="' + rcCol(m.l) + '" stroke="' + INK + '" stroke-width=".8"' + NS + '/>';
      });
      return wrapG('ido-ringclock', s, o);
    }
    marks.sort(function (a, b) { return a.p[1] - b.p[1]; });
    marks.forEach(function (m) {
      var c = rcCol(m.l), bx = m.p[0], by = m.p[1], top = by - 22, fw = m.l.length > 1 ? 20 : 15;
      s += '<ellipse cx="' + n(bx) + '" cy="' + n(by) + '" rx="2.6" ry="1.4" fill="' + INK + '"/>';
      s += '<path d="M' + n(bx) + ',' + n(by) + ' V' + n(top) + '" stroke="' + INK + '" stroke-width="1.6" stroke-linecap="round"/>';
      s += '<rect x="' + n(bx) + '" y="' + n(top) + '" width="' + fw + '" height="14" rx="1.5" fill="' + c + '" stroke="' + INK + '" stroke-width="1.1"' + NS + '/>';
      if (m.l) s += txt(bx + fw / 2, top + 11.4, m.l, 12, { weight: 800, fill: '#fff' });
    });
    return wrapG('ido-ringclock', s, o);
  }
  G.ringClock = function (x, y) { return { x: x, y: y, a: 24, t: 59, hu: 50, hv: 50 }; };
  // end RingClock

  var SFZ_SHARD01_CATALOG = [
    { name: 'RingClock', geo: 'ringClock', what: 'a large clock face that lies flat, with flags on its rim: the ring of consistent hashing, a flag is a token of a node, a red dot is a key (marks: [hour, letter], gap: [from, to, letter], key, hot, walk: [from, to])' }
  ];
  Object.assign(D, { RingClock: RingClock });
  SFZ_SHARD01_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
