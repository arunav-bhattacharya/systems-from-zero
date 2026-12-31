/* Origin things: objects from real life for an isometric scene. This file adds Origin.things to the diagram kit.
   Load it after origin.js. A scene shows the picture of the "Picture it" box of its lesson with these objects.

   Each object:  O.things.<name>(cx, cy, opts)   (cx, cy) is the centre of the foot on the floor, the same as O.box.
   Each object takes:
     opts.s     the size, 1 is normal. The outline does not grow. Use 0.8 to 0.9 in a phone drawing.
     opts.flip  true gives the mirror image about the vertical line through (cx, cy): the long side then runs along v
                (up-right), and the object looks to the right. Node (u, v) mirrors node (-v, -u), so a mirror pair
                of a scene is one object and its flip.
     opts.m     the material: sky, mint, peach, lilac, butter, stone. One hue is one role.
   Light is from the upper left: tone 1 is a top, tone 2 looks down-left, tone 3 looks down-right.

   Sizes at s = 1, without flip. hu and hv are the half-sizes of the foot along u (down-right) and along v (up-right),
   in grid steps. h is the height in px. With flip, hu and hv change places. O.things.size(name, opts) gives
   { u, v, h } for your opts. O.things.trim(name, side, opts) gives the px to cut from an arrow that ends at that
   side of the object: '+u' and '-v' are the two front sides, '-u' and '+v' are the two back sides (an object hides
   the floor behind it).

   name      hu    hv    h   material  what it is                         opts
   counter   2.1   0.9   26  stone     a counter or a desk                len, dep, h, top
   table     1.5   1.0   24  stone     a table with four legs             len, dep, h, round
   stove     1.5   1.5   37  mint      a stove with a pot                 pot (material or false)
   oven      1.5   1.5   42  mint      an oven with a window              lit
   rail      *     0.45  48  lilac     a rail of order tickets            slots, n      hu = slots * 0.7 + 0.25
   ticket    0.8   0.7   40  peach     one order slip on a stand
   board     1.8   0.5   56  butter    a board on two legs                kind: lines | slips | blank, n
   register  1.1   1.1   42  sky       a cash register
   book      1.5   1.1    7  lilac     an open book: a ledger, a tally    mark (a bookmark)
   door      1.6   0.25  60  stone     a door in a piece of wall          open, sign: bad | good
   sign      0.75  0.75  54  stone     a sign on a pole                   tone: bad | good | plain
   hook      *     0.8   52  butter    keys or tokens on a rack           n, slots, kind: key | token   hu = 1 or more
   padlock   1.1   0.6   42  butter    a padlock                          open
   cabinet   1.25  1.25  50  lilac     a cabinet with drawers             drawers, open (index from the top)
   lockers   *     0.45  *   lilac     a wall of boxes                    cols, rows, lit (list of indexes)   hu = cols * 0.425 + 0.15, h = rows * 13 + 5
   bench     1.8   0.6   32  stone     a bench                            len
   bell      1.35  1.35  26  butter    a counter bell                     ring
   clock     0.8   0.8   51  stone     a clock on a stand                 hands: [hour, minute]
   phone     1.1   0.85  19  stone     a desk telephone
   belt      3.0   0.8   16  stone     a conveyor belt                    len, n (loaves on it), item: loaf | parcel
   loaf      1.1   0.6   13  peach     a loaf of bread
   parcel    1.0   1.0   20  peach     a parcel with tape                 a, h, label
   bin       1.0   1.0   30  stone     a waste bin
   tray      1.3   1.0   27  stone     a letter tray with two levels
   car       2.0   0.9   26  sky       a car, or a van with van: true     van (h = 32)
   dish      1.5   1.5   14  peach     a plate with food                  cover (a dome: h = 23)
   gate      2.0   0.35  28  stone     a barrier with an arm              open

   O.things.person(cx, cy, role, k, opts) is O.character with the colours of the sprite as tokens, so the drawing
   passes site/validate.py. opts.face: 'left'. opts.hat: 'cook' puts a cook's hat on the head. opts.m gives the
   clothes a material (use it with the roles person and customer): a cook in mint is a worker thread.
   A person hides 15 * k px of an arrow on each side, and 64 * k px is the height. */
(function (root) {
  'use strict';
  var O = root.Origin;
  if (!O) return;
  var el = O.el, g = O.g, mat = O.mat, INK = O.INK, SW = O.SW, STEP = 15.65;
  var FACE = 'var(--d-face)', DARK = 'var(--d-chip-1)', DARK2 = 'var(--d-chip-2)', DARK3 = 'var(--d-chip-3)', ACCENT = 'var(--accent)';
  function r1(n) { return Math.round(n * 10) / 10; }
  function obj(kids) { return g({ class: 'o-obj' }, kids); }
  function flat(list, out) { out = out || []; list.forEach(function (x) { if (Array.isArray(x)) flat(x, out); else if (x) out.push(x); }); return out; }
  function hull(pts) {   // the convex outline of a list of points
    var p = pts.slice().sort(function (a, b) { return a[0] - b[0] || a[1] - b[1]; }), lo = [], hi = [], i;
    function cross(o, a, b) { return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]); }
    for (i = 0; i < p.length; i++) { while (lo.length > 1 && cross(lo[lo.length - 2], lo[lo.length - 1], p[i]) <= 0) lo.pop(); lo.push(p[i]); }
    for (i = p.length - 1; i >= 0; i--) { while (hi.length > 1 && cross(hi[hi.length - 2], hi[hi.length - 1], p[i]) <= 0) hi.pop(); hi.push(p[i]); }
    lo.pop(); hi.pop();
    return lo.concat(hi);
  }

  /* The pen of one object. u runs down-right, v runs up-right, z is the height in px. */
  function K(cx, cy, o) {
    var s = (o && o.s) || 1, flip = !!(o && o.flip), k = { s: s, flip: flip };
    k.p = function (u, v, z) { var a = flip ? -v : u, b = flip ? -u : v; return [r1(cx + 14 * s * (a + b)), r1(cy + 7 * s * (a - b) - (z || 0) * s)]; };
    k.t = function (m, n) { return mat(m, flip && n > 1 ? 5 - n : n); };
    k.poly = function (pts, fill, extra) {
      var a = { points: pts.map(function (q) { return q[0] + ',' + q[1]; }).join(' '), fill: fill, stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' };
      for (var n in (extra || {})) a[n] = extra[n];
      return el('polygon', a);
    };
    k.line = function (pts, extra) {
      var a = { d: 'M' + pts.map(function (q) { return q[0] + ' ' + q[1]; }).join(' L'), fill: 'none', stroke: INK, 'stroke-width': 1.2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' };
      for (var n in (extra || {})) a[n] = extra[n];
      return el('path', a);
    };
    // A face that looks down-left (v is fixed), a face that looks down-right (u is fixed), a top (z is fixed).
    k.L = function (u0, u1, v, z0, z1, fill, extra) { return k.poly([k.p(u0, v, z1), k.p(u1, v, z1), k.p(u1, v, z0), k.p(u0, v, z0)], fill, extra); };
    k.R = function (u, v0, v1, z0, z1, fill, extra) { return k.poly([k.p(u, v0, z1), k.p(u, v1, z1), k.p(u, v1, z0), k.p(u, v0, z0)], fill, extra); };
    k.T = function (u0, v0, u1, v1, z, fill, extra) { return k.poly([k.p(u0, v0, z), k.p(u0, v1, z), k.p(u1, v1, z), k.p(u1, v0, z)], fill, extra); };
    k.prism = function (u0, v0, u1, v1, z0, z1, m) { return [k.L(u0, u1, v0, z0, z1, k.t(m, 2)), k.R(u1, v0, v1, z0, z1, k.t(m, 3)), k.T(u0, v0, u1, v1, z1, k.t(m, 1))]; };
    // The contact shadow of the kit: for a square foot it is the ellipse of O.box. A long foot gets a long shadow.
    k.shadow = function (hu, hv, u, v) {
      var c = k.p(u || 0, v || 0, 0), a = (flip ? hv : hu) * s, b = (flip ? hu : hv) * s, q = Math.min(a, b), e = Math.max(q * 0.386, 0.28 * s), R = q + e, pts = [], i, t, x, y;
      if (Math.abs(a - b) < 0.02) return el('ellipse', { cx: c[0], cy: r1(c[1] + 3.5), rx: r1(R * 19.8), ry: r1(R * 9.9), fill: 'var(--d-contact)' });
      for (i = 0; i < 24; i++) {   // a round end at each end of the long side, drawn on the floor
        t = (i + 0.5) / 24 * 2 * Math.PI; x = R * Math.cos(t); y = R * Math.sin(t);
        if (a > b) x += (x > 0 ? 1 : -1) * (a - q); else y += (y > 0 ? 1 : -1) * (b - q);
        pts.push(r1(c[0] + 14 * (x + y)) + ',' + r1(c[1] + 3.5 + 7 * (x - y)));
      }
      return el('polygon', { points: pts.join(' '), fill: 'var(--d-contact)' });
    };
    // An upright cylinder, as O.cyl. r is in px.
    k.tube = function (u, v, z0, z1, r, m) {
      var c = k.p(u, v, z0), t = k.p(u, v, z1), R = r1(r * s), ry = r1(R / 2), x = c[0];
      return [
        el('path', { d: 'M' + r1(x - R) + ' ' + t[1] + ' V' + c[1] + ' A' + R + ' ' + ry + ' 0 0 0 ' + r1(x + R) + ' ' + c[1] + ' V' + t[1] + ' Z', fill: mat(m, 2), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
        el('path', { d: 'M' + x + ' ' + r1(c[1] + ry) + ' A' + R + ' ' + ry + ' 0 0 0 ' + r1(x + R) + ' ' + c[1] + ' V' + t[1] + ' A' + R + ' ' + ry + ' 0 0 1 ' + x + ' ' + r1(t[1] + ry) + ' Z', fill: mat(m, 3), opacity: 0.55 }),
        el('ellipse', { cx: x, cy: t[1], rx: R, ry: ry, fill: mat(m, 1), stroke: INK, 'stroke-width': SW })
      ];
    };
    k.disc = function (u, v, z, r, fill, extra) {   // a circle that lies flat
      var c = k.p(u, v, z), a = { cx: c[0], cy: c[1], rx: r1(r * s), ry: r1(r * s / 2), fill: fill, stroke: INK, 'stroke-width': 1.2 };
      for (var n in (extra || {})) a[n] = extra[n];
      return el('ellipse', a);
    };
    k.dot = function (q, r, fill, extra) {   // a circle that looks at the reader
      var a = { cx: q[0], cy: q[1], r: r1(r * s), fill: fill, stroke: INK, 'stroke-width': 1.2 };
      for (var n in (extra || {})) a[n] = extra[n];
      return el('circle', a);
    };
    k.wheel = function (u, v, z, r, fill, extra) {   // a circle on a face that looks down-left
      var pts = [], i, t;
      for (i = 0; i < 18; i++) { t = i / 18 * 2 * Math.PI; pts.push(k.p(u + r / STEP * Math.cos(t), v, z + r * Math.sin(t))); }
      return k.poly(pts, fill, extra);
    };
    // A dome on the floor point (u, v, z): half a ball of radius r px.
    k.dome = function (u, v, z, r, m) {
      var c = k.p(u, v, z), R = r1(r * s), ry = r1(R / 2), x = c[0], y = c[1];
      return [
        el('path', { d: 'M' + r1(x - R) + ' ' + y + ' A' + R + ' ' + R + ' 0 0 1 ' + r1(x + R) + ' ' + y + ' A' + R + ' ' + ry + ' 0 0 1 ' + r1(x - R) + ' ' + y + ' Z', fill: mat(m, 1), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
        el('path', { d: 'M' + r1(x + R * 0.25) + ' ' + r1(y - R * 0.97) + ' A' + R + ' ' + R + ' 0 0 1 ' + r1(x + R) + ' ' + y + ' A' + R + ' ' + ry + ' 0 0 1 ' + r1(x + R * 0.25) + ' ' + r1(y + ry * 0.97) + ' Q' + r1(x + R * 0.62) + ' ' + r1(y - R * 0.3) + ' ' + r1(x + R * 0.25) + ' ' + r1(y - R * 0.97) + ' Z', fill: mat(m, 3), opacity: 0.6 })
      ];
    };
    return k;
  }
  function ruled(k, rows, extra) {   // rows: [[p, q], ...] thin lines of text
    var a = { opacity: 0.7, 'stroke-width': 1.1 };
    for (var n in (extra || {})) a[n] = extra[n];
    return rows.map(function (r) { return k.line(r, a); });
  }

  function thick(k, pts, m, w) {   // a pole or a bar: an ink line with a line of the material on it, so it also shows on a dark sheet
    return [k.line(pts, { 'stroke-width': w }), k.line(pts, { stroke: mat(m, 1), 'stroke-width': r1(w - 2.6) })];
  }

  var T = {}, SIZE = {};
  function def(name, size, draw) {
    SIZE[name] = size;
    // A draw function gives the parts of the object. Its list can have .free: marks in the air next to the object.
    // They stay out of the group o-obj, so the site turns them light on a dark sheet, as it does for a link.
    T[name] = function (cx, cy, o) {
      o = o || {};
      var kids = draw(K(cx, cy, o), o, cx, cy), e = obj(flat(kids));
      return kids.free ? g({ class: 'o-thing' }, [e].concat(kids.free)) : e;
    };
  }

  /* ---------- furniture ---------- */
  def('counter', function (o) { return [(o.len || 4) / 2 + 0.12, (o.dep || 1.6) / 2 + 0.12, o.h || 26]; }, function (k, o) {
    var a = (o.len || 4) / 2, b = (o.dep || 1.6) / 2, h = o.h || 26, m = o.m || 'stone', e = 0.12;
    return [k.shadow(a, b), k.prism(-a, -b, a, b, 0, h - 4, m), k.prism(-a - e, -b - e, a + e, b + e, h - 4, h, o.top || m),
      k.line([k.p(-a, -b, 4), k.p(a, -b, 4)], { opacity: 0.55, 'stroke-width': 1 })];
  });
  def('table', function (o) { return o.round ? [1.1, 1.1, o.h || 24] : [(o.len || 3) / 2, (o.dep || 2) / 2, o.h || 24]; }, function (k, o) {
    var a = (o.len || 3) / 2, b = (o.dep || 2) / 2, h = o.h || 24, m = o.m || 'stone', w = 0.12;
    if (o.round) return [k.shadow(0.85, 0.85), k.tube(0, 0, 0, 3, 11, m), k.tube(0, 0, 3, h - 4, 3.2, m), k.tube(0, 0, h - 4, h, 24, m)];
    function leg(u, v) { return k.prism(u - w, v - w, u + w, v + w, 0, h - 4, m); }
    return [k.shadow(a, b), leg(-a + 0.22, b - 0.22), leg(-a + 0.22, -b + 0.22), leg(a - 0.22, b - 0.22), leg(a - 0.22, -b + 0.22), k.prism(-a, -b, a, b, h - 4, h, m)];
  });
  def('bench', function (o) { return [(o.len || 3.6) / 2, 0.6, 32]; }, function (k, o) {
    var a = (o.len || 3.6) / 2, m = o.m || 'stone';
    return [k.shadow(a, 0.6),
      k.prism(-a + 0.2, 0.42, -a + 0.42, 0.6, 0, 16, m), k.prism(a - 0.42, 0.42, a - 0.2, 0.6, 0, 16, m), k.prism(-a, 0.42, a, 0.6, 16, 32, m),
      k.prism(-a + 0.2, -0.5, -a + 0.42, 0.42, 0, 11, m), k.prism(a - 0.42, -0.5, a - 0.2, 0.42, 0, 11, m), k.prism(-a, -0.6, a, 0.46, 11, 15, m)];
  });
  def('cabinet', function () { return [1.25, 1.25, 50]; }, function (k, o) {
    var m = o.m || 'lilac', n = o.drawers || 3, h = 50, dh = (h - 5) / n, kids = [k.shadow(1.25, 1.25), k.prism(-1.25, -1.25, 1.25, 1.25, 0, h, m)], i, z0, z1, zm, late = [];
    for (i = 0; i < n; i++) {
      z1 = h - 3 - i * dh; z0 = z1 - dh + 3; zm = (z0 + z1) / 2;
      if (o.open === i) {
        late.push(k.prism(-1, -2.2, 1, -1.25, z0, z1, m), k.T(-0.85, -2.05, 0.85, -1.25, z1, FACE),
          ruled(k, [[k.p(-0.85, -1.52, z1), k.p(0.85, -1.52, z1)], [k.p(-0.85, -1.78, z1), k.p(0.85, -1.78, z1)]], { opacity: 0.8 }),
          k.line([k.p(-0.3, -2.2, zm), k.p(0.3, -2.2, zm)], { 'stroke-width': 2.4 }));
        kids.push(k.L(-1, 1, -1.25, z0, z1, DARK2));
      } else kids.push(k.L(-1, 1, -1.25, z0, z1, k.t(m, 1)), k.line([k.p(-0.3, -1.25, zm), k.p(0.3, -1.25, zm)], { 'stroke-width': 2.4 }));
    }
    return kids.concat(late);
  });
  def('lockers', function (o) { return [(o.cols || 4) * 0.425 + 0.15, 0.45, (o.rows || 3) * 13 + 5]; }, function (k, o) {
    var m = o.m || 'lilac', cols = o.cols || 4, rows = o.rows || 3, lit = o.lit || [], a = cols * 0.425 + 0.15, h = rows * 13 + 5;
    var kids = [k.shadow(a, 0.45), k.prism(-a, -0.45, a, 0.45, 0, h, m)], r, c, u0, z0, on;
    for (r = 0; r < rows; r++) for (c = 0; c < cols; c++) {
      u0 = -a + 0.21 + c * 0.85; z0 = h - 3 - (r + 1) * 13 + 2; on = lit.indexOf(r * cols + c) >= 0;
      kids.push(k.L(u0, u0 + 0.73, -0.45, z0, z0 + 11, on ? mat('butter', 1) : k.t(m, 1), { 'stroke-width': 1.2 }));
      if (on) kids.push(k.dot(k.p(u0 + 0.365, -0.45, z0 + 5.5), 2.3, ACCENT, { 'stroke-width': 1 }));
    }
    return kids;
  });
  def('door', function () { return [1.6, 0.25, 60]; }, function (k, o) {
    var m = o.m || 'stone', v = -0.25, kids = [k.shadow(1.6, 0.25), k.prism(-1.6, v, 1.6, 0.25, 0, 60, m)], ue, ve, at, wash, tone;
    // at(f, z): a point on the door leaf, f from 0 at the hinge to 1
    if (o.open) {
      ue = -0.95 + 1.9 * Math.cos(1.13); ve = v - 1.9 * Math.sin(1.13);
      at = function (f, z) { return k.p(-0.95 + (ue + 0.95) * f, v + (ve - v) * f, z); };
      kids.push(k.L(-0.95, 0.95, v, 0, 50, DARK2));
    } else at = function (f, z) { return k.p(-0.95 + 1.9 * f, v, z); };
    kids.push(k.poly([at(0, 50), at(1, 50), at(1, 0), at(0, 0)], k.t(m, 1)));
    kids.push(k.dot(at(0.84, 23), 2.3, INK, { 'stroke-width': 0 }));
    if (o.sign) {
      tone = o.sign === 'good' ? 'good' : 'bad'; wash = 'var(--' + tone + '-wash)'; tone = 'var(--' + tone + ')';
      kids.push(k.poly([at(0.2, 45), at(0.8, 45), at(0.8, 31), at(0.2, 31)], wash, { stroke: tone }));
      kids.push(o.sign === 'good' ? k.line([at(0.36, 38.5), at(0.46, 35), at(0.66, 41.5)], { stroke: tone, 'stroke-width': 2.4 })
        : k.line([at(0.34, 38), at(0.66, 38)], { stroke: tone, 'stroke-width': 3 }));
    }
    return kids;
  });
  def('gate', function () { return [2, 0.35, 28]; }, function (k, o) {
    var m = o.m || 'stone', a = 2, kids = [o.open ? k.shadow(0.35, 0.35, -a + 0.35, 0) : k.shadow(a, 0.35)], i, n = 4, len = 3.1, at;
    // at(f, dz): a point on the arm, f from 0 at the post to 1 at the free end
    if (o.open) at = function (f, dz) { return k.p(-a + 0.35 + (len + 0.35) * f * 0.5 - 0.866 * dz / STEP, -0.1, 22.5 + (len + 0.35) * f * 0.866 * STEP + dz * 0.5); };
    else at = function (f, dz) { return k.p(-a + 0.7 + len * f, -0.1, 22.5 + dz); };
    if (!o.open) kids.push(k.prism(a - 0.35, -0.1, a - 0.15, 0.1, 0, 20, m));
    kids.push(k.prism(-a, -0.35, -a + 0.7, 0.35, 0, 28, m));
    for (i = 0; i < n; i++) kids.push(k.poly([at(i / n, 2.5), at((i + 1) / n, 2.5), at((i + 1) / n, -2.5), at(i / n, -2.5)], i % 2 ? FACE : 'var(--bad)'));
    return kids;
  });

  /* ---------- a kitchen ---------- */
  def('stove', function (o) { return [1.5, 1.5, o.pot === false ? 26 : 37]; }, function (k, o) {
    var m = o.m || 'mint', h = 26, kids = [k.shadow(1.5, 1.5), k.prism(-1.5, -1.5, 1.5, 1.5, 0, h, m)], c;
    kids.push(k.L(-1.1, 1.1, -1.5, 4, h - 9, DARK), k.line([k.p(-0.85, -1.5, h - 5), k.p(0.85, -1.5, h - 5)], { 'stroke-width': 2.4 }));
    kids.push(k.disc(-0.7, -0.7, h, 7.5, DARK), k.disc(0.7, 0.7, h, 7.5, DARK), k.disc(0.7, -0.7, h, 7.5, DARK));
    if (o.pot === false) kids.push(k.disc(-0.7, 0.7, h, 7.5, DARK));
    else {
      c = k.p(-0.7, 0.7, h + 6);
      kids.push(k.line([[r1(c[0] - 12.5 * k.s), c[1]], [r1(c[0] + 12.5 * k.s), c[1]]], { 'stroke-width': 2.6 }));
      kids.push(k.tube(-0.7, 0.7, h, h + 10, 9.5, o.pot || 'stone'), k.dot(k.p(-0.7, 0.7, h + 11), 1.9, INK, { 'stroke-width': 0 }));
    }
    return kids;
  });
  def('oven', function () { return [1.5, 1.5, 42]; }, function (k, o) {
    var m = o.m || 'mint', h = 42;
    return [k.shadow(1.5, 1.5), k.prism(-1.5, -1.5, 1.5, 1.5, 0, h, m),
      k.L(-1.05, 1.05, -1.5, 7, h - 13, o.lit ? mat('butter', 1) : DARK),
      k.line([k.p(-1.05, -1.5, 16), k.p(1.05, -1.5, 16)], { stroke: o.lit ? INK : 'var(--d-chip-dot)', opacity: 0.7 }),
      k.line([k.p(-0.85, -1.5, h - 7), k.p(0.85, -1.5, h - 7)], { 'stroke-width': 2.4 }),
      k.line([k.p(1.5, -0.6, h - 6), k.p(1.5, 0.6, h - 6)], { 'stroke-width': 1.2, opacity: 0.6 }), k.line([k.p(1.5, -0.6, h - 10), k.p(1.5, 0.6, h - 10)], { 'stroke-width': 1.2, opacity: 0.6 })];
  });
  function slip(k, u0, u1, v, z0, z1, m) {   // one paper slip on a face that looks down-left, with two lines of text
    var d = (u1 - u0) * 0.2, zs = (z1 - z0);
    return [k.L(u0, u1, v, z0, z1, k.t(m, 1)), ruled(k, [[k.p(u0 + d, v, z1 - zs * 0.38), k.p(u1 - d, v, z1 - zs * 0.38)], [k.p(u0 + d, v, z1 - zs * 0.62), k.p(u1 - d * 2, v, z1 - zs * 0.62)]])];
  }
  def('rail', function (o) { return [(o.slots || 4) * 0.7 + 0.25, 0.45, 48]; }, function (k, o) {
    var m = o.m || 'lilac', slots = o.slots || 4, n = o.n == null ? slots : o.n, a = slots * 0.7 + 0.25, h = 48, i, uc;
    var kids = [k.shadow(a, 0.45), k.prism(-a, -0.45, a, 0.45, 0, 4, 'stone'),
      k.prism(-a + 0.08, -0.12, -a + 0.3, 0.12, 4, h, 'stone'), k.prism(a - 0.3, -0.12, a - 0.08, 0.12, 4, h, 'stone'), k.prism(-a + 0.08, -0.12, a - 0.08, 0.12, h - 5, h, 'stone')];
    for (i = 0; i < slots; i++) {
      uc = (i - (slots - 1) / 2) * 1.4;
      if (i < n) kids.push(slip(k, uc - 0.5, uc + 0.5, -0.14, h - 31, h - 4, m));
      kids.push(k.L(uc - 0.13, uc + 0.13, -0.14, h - 8, h - 1, INK));
    }
    return kids;
  });
  def('ticket', function () { return [0.8, 0.7, 40]; }, function (k, o) {
    return [k.shadow(0.7, 0.7), k.tube(0, 0, 0, 4, 10, 'stone'), thick(k, [k.p(0, 0, 4), k.p(0, 0, 14)], 'stone', 4.6), slip(k, -0.8, 0.8, 0, 12, 40, o.m || 'peach')];
  });
  def('dish', function (o) { return [1.5, 1.5, o.cover ? 23 : 14]; }, function (k, o) {
    var kids = [k.shadow(1.2, 1.2), k.tube(0, 0, 0, 3, 21, 'stone'), k.disc(0, 0, 3, 15, FACE)];
    if (o.cover) kids.push(k.dome(0, 0, 3, 15.5, 'stone'), k.dot(k.p(0, 0, 20.5), 2.6, mat('stone', 1)));
    else kids.push(k.dome(0, 0, 3.5, 10.5, o.m || 'peach'));
    return kids;
  });
  def('loaf', function () { return [1.1, 0.6, 13]; }, function (k, o) {
    var m = o.m || 'peach', a = 1.1, b = 0.6, z = 4, r = 9, i, t, front = [], back = [], n = 10;
    function arch(u, f) { var q = Math.PI * f; return k.p(u, -b * Math.cos(q), z + r * Math.sin(q)); }
    for (i = 0; i <= n; i++) { t = i / n; front.push(arch(a, t)); back.push(arch(-a, t)); }
    var all = front.concat(back, [k.p(-a, -b, 0), k.p(a, -b, 0), k.p(a, b, 0), k.p(-a, b, 0)]);
    var kids = [k.shadow(a, b), k.poly(hull(all), k.t(m, 1)), k.L(-a, a, -b, 0, z, k.t(m, 2)), k.poly([k.p(a, -b, 0)].concat(front, [k.p(a, b, 0)]), k.t(m, 3))];
    [-0.5, 0, 0.5].forEach(function (u) { kids.push(k.line([arch(u, 0.22), arch(u, 0.36), arch(u, 0.5), arch(u, 0.64)], { opacity: 0.75 })); });
    return kids;
  });

  /* ---------- paper, boards and boxes ---------- */
  def('board', function () { return [1.8, 0.5, 56]; }, function (k, o) {
    var m = o.m || 'butter', a = 1.8, h = 56, v = -0.14, kind = o.kind || 'lines', n = o.n == null ? 3 : o.n, i, uc, w;
    var kids = [k.shadow(a, 0.5), k.prism(-a + 0.3, -0.5, -a + 0.55, 0.5, 0, 3, 'stone'), k.prism(a - 0.55, -0.5, a - 0.3, 0.5, 0, 3, 'stone'),
      k.prism(-a + 0.33, -0.1, -a + 0.52, 0.1, 3, 18, 'stone'), k.prism(a - 0.52, -0.1, a - 0.33, 0.1, 3, 18, 'stone'),
      k.prism(-a, v, a, 0.14, 16, h, 'stone'), k.L(-a + 0.2, a - 0.2, v, 20, h - 4, FACE, { 'stroke-width': 1.2 })];
    if (kind === 'lines') [[0.5, 3.1, h - 12], [0.5, 2.2, h - 20], [0.5, 2.7, h - 28]].forEach(function (r) {
      kids.push(k.line([k.p(-a + r[0], v, r[2]), k.p(-a + r[1], v, r[2])], { stroke: k.t(m, 3), 'stroke-width': 3.4 }));
    });
    if (kind === 'slips') {
      w = Math.min(0.8, 3 / Math.max(n, 1));
      for (i = 0; i < n; i++) { uc = (i - (n - 1) / 2) * w; kids.push(k.L(uc - w * 0.38, uc + w * 0.38, v, h - 29, h - 10, k.t(m, 1), { 'stroke-width': 1.2 }), k.dot(k.p(uc, v, h - 12.5), 1.5, INK, { 'stroke-width': 0 })); }
    }
    return kids;
  });
  def('book', function () { return [1.5, 1.1, 7]; }, function (k, o) {
    var m = o.m || 'lilac', z = 7;
    var kids = [k.shadow(1.5, 1.1), k.prism(-1.5, -1.1, 1.5, 1.1, 0, 3, m),
      k.L(-1.38, 1.38, -1, 3, z, FACE), k.R(1.38, -1, 1, 3, z, mat('stone', 1)), k.T(-1.38, -1, 1.38, 1, z, FACE),
      k.line([k.p(0, 1, z), k.p(0, -1, z), k.p(0, -1, 3)])];
    [0.55, 0.1, -0.35].forEach(function (v, i) {
      kids.push(i === 0 ? k.line([k.p(-1.15, v, z), k.p(-0.25, v, z)], { stroke: k.t(m, 3), 'stroke-width': 2.2 }) : ruled(k, [[k.p(-1.15, v, z), k.p(-0.25, v, z)]]));
      kids.push(ruled(k, [[k.p(0.25, v, z), k.p(i === 2 ? 0.75 : 1.15, v, z)]]));
    });
    if (o.mark) kids.push(k.poly([k.p(0.5, -0.1, z), k.p(0.8, -0.1, z), k.p(0.8, -1, z), k.p(0.8, -1.1, -4), k.p(0.65, -1.1, -1), k.p(0.5, -1.1, -4), k.p(0.5, -1, z)], ACCENT, { 'stroke-width': 1.2 }));
    return kids;
  });
  def('tray', function () { return [1.3, 1, 27]; }, function (k) {
    var m = 'stone', kids = [k.shadow(1.3, 1)];
    function level(z, lines) {
      var out = [k.prism(-1.3, -1, 1.3, 1, z, z + 7, m), k.T(-1.1, -0.8, 1.1, 0.8, z + 7, FACE, { 'stroke-width': 1.2 })];
      if (lines) out.push(ruled(k, [[k.p(-0.8, 0.35, z + 7), k.p(0.8, 0.35, z + 7)], [k.p(-0.8, -0.05, z + 7), k.p(0.8, -0.05, z + 7)], [k.p(-0.8, -0.45, z + 7), k.p(0.2, -0.45, z + 7)]]));
      return out;
    }
    function post(u, v) { return thick(k, [k.p(u, v, 7), k.p(u, v, 20)], 'stone', 4.4); }
    kids.push(level(0), post(-1.2, 0.9), post(-1.2, -0.9), post(1.2, 0.9), post(1.2, -0.9), level(20, true));
    return kids;
  });
  def('parcel', function (o) { return [(o.a || 2) / 2, (o.a || 2) / 2, o.h || 20]; }, function (k, o) {
    var m = o.m || 'peach', a = (o.a || 2) / 2, h = o.h || 20;
    var kids = [k.shadow(a, a), k.prism(-a, -a, a, a, 0, h, m), k.L(-0.2 * a, 0.2 * a, -a, 0, h, k.t('stone', 1), { 'stroke-width': 1.2 }), k.T(-0.2 * a, -a, 0.2 * a, a, h, mat('stone', 1), { 'stroke-width': 1.2 })];
    if (o.label) kids.push(k.R(a, -0.6 * a, 0.3 * a, h * 0.3, h * 0.75, FACE, { 'stroke-width': 1.2 }));
    return kids;
  });
  def('bin', function () { return [1, 1, 30]; }, function (k, o) {
    var m = o.m || 'stone', c = k.p(0, 0, 0), t = k.p(0, 0, 30), x = c[0], Rb = r1(10 * k.s), Rt = r1(15 * k.s);
    return [k.shadow(0.8, 0.8),
      el('path', { d: 'M' + r1(x - Rt) + ' ' + t[1] + ' L' + r1(x - Rb) + ' ' + c[1] + ' A' + Rb + ' ' + r1(Rb / 2) + ' 0 0 0 ' + r1(x + Rb) + ' ' + c[1] + ' L' + r1(x + Rt) + ' ' + t[1] + ' Z', fill: mat(m, 2), stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }),
      el('path', { d: 'M' + x + ' ' + r1(c[1] + Rb / 2) + ' A' + Rb + ' ' + r1(Rb / 2) + ' 0 0 0 ' + r1(x + Rb) + ' ' + c[1] + ' L' + r1(x + Rt) + ' ' + t[1] + ' A' + Rt + ' ' + r1(Rt / 2) + ' 0 0 1 ' + x + ' ' + r1(t[1] + Rt / 2) + ' Z', fill: mat(m, 3), opacity: 0.55 }),
      k.line([[r1(x - Rt * 0.45), r1(t[1] + Rt * 0.45)], [r1(x - Rb * 0.45), r1(c[1] + Rb * 0.45)]], { opacity: 0.55 }),
      k.disc(0, 0, 30, 15, mat(m, 1), { 'stroke-width': SW }), k.disc(0, 0, 30, 11, DARK2)];
  });

  /* ---------- locks, signs and signals ---------- */
  def('padlock', function () { return [1.1, 0.6, 42]; }, function (k, o) {
    var m = o.m || 'butter', up = o.open ? 7 : 0, pts = [k.p(-0.6, 0, 24)], i, t;
    for (i = 0; i <= 8; i++) { t = Math.PI * (1 - i / 8); pts.push(k.p(0.6 * Math.cos(t), 0, 30 + up + 9.5 * Math.sin(t))); }
    pts.push(k.p(0.6, 0, o.open ? 31 : 24));
    return [k.shadow(1.1, 0.6), k.prism(-1.1, -0.6, 1.1, 0.6, 0, 24, m), thick(k, pts, 'stone', 6),
      k.dot(k.p(0, -0.6, 14.5), 2.6, INK, { 'stroke-width': 0 }), k.line([k.p(0, -0.6, 14), k.p(0, -0.6, 7.5)], { 'stroke-width': 2.4 })];
  });
  def('hook', function (o) { return [Math.max(1, (Math.max(o.n == null ? 1 : o.n, o.slots || 0)) * 0.33 + 0.3), 0.8, 52]; }, function (k, o) {
    var m = o.m || 'butter', n = o.n == null ? 1 : o.n, slots = Math.max(n, o.slots || 0, 1), a = Math.max(1, slots * 0.33 + 0.3), token = o.kind === 'token', i, q, big = slots === 1 ? 1.35 : slots < 4 ? 1.1 : 0.9, f = big * k.s;
    var kids = [k.shadow(0.8, 0.8), k.tube(0, 0, 0, 4, 11, 'stone'), k.prism(-0.1, -0.1, 0.1, 0.1, 4, 30, 'stone'), k.prism(-a, -0.1, a, 0.1, 26, 52, 'stone')];
    for (i = 0; i < slots; i++) {
      q = k.p((i - (slots - 1) / 2) * (2 * a - 0.5) / slots, -0.1, 46);
      kids.push(k.line([q, [q[0], r1(q[1] + 2.5 * k.s)]], { 'stroke-width': 2.4 }));
      if (i >= n) continue;
      if (token) kids.push(k.dot([q[0], r1(q[1] + 8 * k.s)], 4.4, mat(m, 1)));
      else kids.push(thick(k, [[q[0], r1(q[1] + 9 * f)], [q[0], r1(q[1] + 19 * f)], [r1(q[0] + 3.4 * f), r1(q[1] + 19 * f)]], m, 4.6),
        thick(k, [[q[0], r1(q[1] + 15 * f)], [r1(q[0] + 3 * f), r1(q[1] + 15 * f)]], m, 4.6),
        el('circle', { cx: q[0], cy: r1(q[1] + 5.5 * f), r: r1(3.6 * f), fill: 'none', stroke: INK, 'stroke-width': 4.6 }), el('circle', { cx: q[0], cy: r1(q[1] + 5.5 * f), r: r1(3.6 * f), fill: 'none', stroke: mat(m, 1), 'stroke-width': 2 }));
    }
    return kids;
  });
  def('sign', function () { return [0.75, 0.75, 54]; }, function (k, o) {
    var tone = o.tone || 'bad', c = k.p(0, 0, 40), x = c[0], y = c[1], s = k.s, kids = [k.shadow(0.7, 0.7), k.tube(0, 0, 0, 4, 10, 'stone'), thick(k, [k.p(0, 0, 4), k.p(0, 0, 30)], 'stone', 4.8)];
    if (tone === 'plain') {
      kids.push(k.L(-1, 1, 0, 26, 50, FACE));
      kids.push(k.line([k.p(-0.6, 0, 42), k.p(0.6, 0, 42)], { stroke: k.t(o.m || 'butter', 3), 'stroke-width': 3.4 }), k.line([k.p(-0.6, 0, 34), k.p(0.2, 0, 34)], { stroke: k.t(o.m || 'butter', 3), 'stroke-width': 3.4 }));
    } else {
      kids.push(k.dot(c, 14, 'var(--' + tone + '-wash)', { 'stroke-width': SW }));
      kids.push(tone === 'good' ? k.line([[r1(x - 6 * s), r1(y + 0.5 * s)], [r1(x - 1.5 * s), r1(y + 5 * s)], [r1(x + 6.5 * s), r1(y - 5 * s)]], { stroke: 'var(--good)', 'stroke-width': 3.2 })
        : k.line([[r1(x - 7 * s), y], [r1(x + 7 * s), y]], { stroke: 'var(--bad)', 'stroke-width': 4.2 }));
    }
    return kids;
  });
  def('bell', function () { return [1.35, 1.35, 26]; }, function (k, o) {
    var m = o.m || 'butter', c = k.p(0, 0, 3), s = k.s, kids = [k.shadow(1.15, 1.15), k.tube(0, 0, 0, 3, 19, 'stone'), k.dome(0, 0, 3, 15.5, m), k.tube(0, 0, 18, 22, 3, 'stone')];
    if (o.ring) kids.free = [-1, 1].map(function (d) {
      return (el('path', { d: 'M' + r1(c[0] + d * 22 * s) + ' ' + r1(c[1] - 19 * s) + ' q' + r1(d * 5 * s) + ' ' + r1(5 * s) + ' 0 ' + r1(10 * s), fill: 'none', stroke: INK, 'stroke-width': SW, 'stroke-linecap': 'round' }));
    });
    return kids;
  });
  def('clock', function () { return [0.8, 0.8, 51]; }, function (k, o) {
    var m = o.m || 'stone', c = k.p(0, 0, 34), s = k.s, hands = o.hands || [10, 10], ah = (hands[0] % 12 + hands[1] / 60) / 12 * 2 * Math.PI, am = hands[1] / 60 * 2 * Math.PI;
    return [k.shadow(0.75, 0.75), k.tube(0, 0, 0, 4, 11, 'stone'), thick(k, [k.p(0, 0, 4), k.p(0, 0, 18)], 'stone', 4.8),
      k.dot(c, 17, mat(m, 2), { 'stroke-width': SW }), k.dot(c, 13, FACE),
      k.line([c, [r1(c[0] + 7 * s * Math.sin(ah)), r1(c[1] - 7 * s * Math.cos(ah))]], { 'stroke-width': 2.2 }),
      k.line([c, [r1(c[0] + 10 * s * Math.sin(am)), r1(c[1] - 10 * s * Math.cos(am))]], { 'stroke-width': 2.2 }),
      k.dot(c, 1.6, ACCENT, { 'stroke-width': 1 })];
  });

  def('register', function () { return [1.1, 1.1, 42]; }, function (k, o) {
    var m = o.m || 'sky', b = 1.1;
    return [k.shadow(b, b), k.prism(-b, -b, b, b, 0, 10, m),
      k.L(-0.85, 0.85, -b, 2.5, 7.5, k.t(m, 1), { 'stroke-width': 1.2 }), k.line([k.p(-0.2, -b, 5), k.p(0.2, -b, 5)], { 'stroke-width': 2.2 }),
      k.poly([k.p(b, -b, 10), k.p(b, -0.1, 26), k.p(b, b, 26), k.p(b, b, 10)], k.t(m, 3)),
      k.poly([k.p(-b, -b, 10), k.p(b, -b, 10), k.p(b, -0.1, 26), k.p(-b, -0.1, 26)], k.t(m, 2)),
      k.T(-b, -0.1, b, b, 26, k.t(m, 1)),
      k.line([k.p(-0.7, -0.82, 14.5), k.p(0.7, -0.82, 14.5)], { 'stroke-width': 2.8, 'stroke-dasharray': '2.6 3.2', 'stroke-linecap': 'butt' }),
      k.line([k.p(-0.7, -0.45, 20.4), k.p(0.7, -0.45, 20.4)], { 'stroke-width': 2.8, 'stroke-dasharray': '2.6 3.2', 'stroke-linecap': 'butt' }),
      k.line([k.p(0, 0.5, 26), k.p(0, 0.5, 31)], { 'stroke-width': 2.4 }), k.prism(-0.75, 0.42, 0.75, 0.58, 30, 42, m), k.L(-0.6, 0.6, 0.42, 32.5, 39.5, DARK, { 'stroke-width': 1.2 })];
  });

  def('phone', function () { return [1.1, 0.85, 19]; }, function (k, o) {
    var m = o.m || 'stone', set = [k.p(-1.02, 0.4, 9), k.p(-0.95, 0.4, 16), k.p(0.95, 0.4, 16), k.p(1.02, 0.4, 9)];
    return [k.shadow(1.1, 0.85), k.prism(-1.1, -0.85, 1.1, 0.85, 0, 8, m),
      k.line([k.p(-0.6, -0.45, 8), k.p(0.6, -0.45, 8)], { 'stroke-width': 2.8, 'stroke-dasharray': '2.6 3.2', 'stroke-linecap': 'butt' }),
      k.line([k.p(-0.6, -0.1, 8), k.p(0.6, -0.1, 8)], { 'stroke-width': 2.8, 'stroke-dasharray': '2.6 3.2', 'stroke-linecap': 'butt' }),
      k.line(set, { 'stroke-width': 8.4 }), k.line(set, { stroke: DARK, 'stroke-width': 5.6 })];
  });

  /* ---------- things that move ---------- */
  def('belt', function (o) { return [(o.len || 6) / 2, 0.8, 16]; }, function (k, o, cx, cy) {
    var m = o.m || 'stone', a = (o.len || 6) / 2, n = o.n || 0, i, u, q, rolls = Math.max(2, Math.round(a * 2 / 1.2)), kids = [k.shadow(a, 0.8)];
    kids.push(k.prism(-a + 0.45, -0.7, -a + 0.75, 0.7, 0, 7, m), k.prism(a - 0.75, -0.7, a - 0.45, 0.7, 0, 7, m), k.prism(-a, -0.8, a, 0.8, 7, 16, m), k.T(-a, -0.58, a, 0.58, 16, DARK, { 'stroke-width': 1.2 }));
    for (i = 0; i < rolls; i++) kids.push(k.wheel(-a + 0.45 + i * (2 * a - 0.9) / (rolls - 1), -0.8, 11.5, 3, FACE, { 'stroke-width': 1.2 }));
    for (i = 0; i < n; i++) {
      u = (i - (n - 1) / 2) * (2 * a / n); q = k.p(u, 0, 16);
      kids.push(T[o.item === 'parcel' ? 'parcel' : 'loaf'](q[0], q[1], o.item === 'parcel' ? { s: k.s, flip: k.flip, a: 1, h: 11 } : { s: k.s * 0.8, flip: k.flip }));
    }
    return kids;
  });
  def('car', function (o) { return [2, 0.9, o.van ? 32 : 26]; }, function (k, o) {
    var m = o.m || 'sky', kids = [k.shadow(2, 0.9)];
    function wheels() { return [-1.15, 1.2].map(function (u) { return [k.wheel(u, -0.9, 5.5, 5.5, DARK3), k.wheel(u, -0.9, 5.5, 2, mat('stone', 1), { 'stroke-width': 0 })]; }); }
    function lights() { return [k.R(2, -0.75, -0.4, 8.5, 12.5, mat('butter', 1), { 'stroke-width': 1.2 }), k.R(2, 0.4, 0.75, 8.5, 12.5, mat('butter', 1), { 'stroke-width': 1.2 })]; }
    if (o.van) kids.push(k.prism(-2, -0.9, 0.6, 0.9, 5, 32, m), k.prism(0.6, -0.9, 2, 0.9, 5, 23, m), k.L(0.85, 1.75, -0.9, 14, 21, DARK, { 'stroke-width': 1.2 }), k.R(2, -0.7, 0.7, 14, 21, DARK, { 'stroke-width': 1.2 }));
    else kids.push(k.prism(-2, -0.9, 2, 0.9, 5, 15, m), k.prism(-1.35, -0.8, 0.7, 0.8, 15, 26, m), k.L(-1.15, 0.5, -0.8, 16.5, 23.5, DARK, { 'stroke-width': 1.2 }), k.R(0.7, -0.6, 0.6, 16.5, 23.5, DARK, { 'stroke-width': 1.2 }));
    return kids.concat(flat([wheels(), lights()]));
  });

  /* ---------- people ----------
     The sprites of characters.js have fixed colours for hair, trousers and props. A scene of the site may hold tokens
     only, so each fixed colour gets the nearest token. The class of the sprite goes away: it has no rule on the site. */
  var INKED = { '#585e72': '--d-quiet', '#474d66': '--d-quiet', '#4f5568': '--d-quiet', '#4a4f62': '--d-quiet', '#3f4456': '--d-quiet', '#6b5a4a': '--d-quiet',
    '#7d8597': '--d-quiet', '#9aa3b2': '--d-quiet', '#9aa0aa': '--d-quiet',
    '#3b2a20': '--d-chip-2', '#2a211b': '--d-chip-2', '#1f1a17': '--d-chip-2', '#3a2a14': '--d-chip-2', '#2b2833': '--d-chip-2', '#3d3947': '--d-chip-1', '#3b3631': '--d-chip-2',
    '#5a3a24': '--d-chip-1', '#6a4a33': '--d-chip-1', '#efb041': '--accent', '#cfe8f7': '--m-sky-1', '#7fd3e8': '--m-sky-2', '#7fc278': '--m-mint-3',
    '#cfc8c0': '--m-stone-2', '#c9d0da': '--m-stone-2', '#efeae4': '--m-stone-1', '#d9dfe7': '--m-stone-1', '#e3e7ed': '--m-stone-1' };
  T.person = function (cx, cy, role, k, o) {
    o = o || {}; k = k || 1;
    var e = O.character(cx, cy, role, k, o), s = k, dir = o.face === 'left' ? -1 : 1, x, y;
    e.querySelectorAll('*').forEach(function (n) {
      if (o.m) ['fill', 'stroke'].forEach(function (a) {
        var v = n.getAttribute(a);
        if (v && /^var\(--m-[a-z]+-\d\)$/.test(v) && v.indexOf('--m-stone-') < 0) n.setAttribute(a, v.replace(/--m-[a-z]+-/, '--m-' + o.m + '-'));   // the floor disc stays stone
      });
      var c = (n.getAttribute('class') || '').split(/\s+/).filter(function (w) { return w.indexOf('o-') === 0; }).join(' ');
      if (c) n.setAttribute('class', c); else n.removeAttribute('class');
      ['fill', 'stroke', 'stop-color'].forEach(function (a) {
        var v = n.getAttribute(a);
        if (v && v.charAt(0) === '#' && v.length > 4) n.setAttribute(a, 'var(' + (INKED[v.toLowerCase()] || '--d-quiet') + ')');
      });
    });
    if (o.hat === 'cook') {   // the head of a sprite: centre 0.6 to the side that the person looks at, 54.5 up, radius 8.8
      x = cx + 0.6 * dir * s; y = cy - 58 * s; s = s * 0.92;
      e.appendChild(el('path', { d: 'M' + r1(x - 7 * s) + ' ' + r1(y) + ' L' + r1(x - 7.6 * s) + ' ' + r1(y - 6 * s) + ' C' + r1(x - 14 * s) + ' ' + r1(y - 8 * s) + ' ' + r1(x - 12 * s) + ' ' + r1(y - 19 * s) + ' ' + r1(x - 4.5 * s) + ' ' + r1(y - 16.5 * s) +
        ' C' + r1(x - 3 * s) + ' ' + r1(y - 22 * s) + ' ' + r1(x + 3 * s) + ' ' + r1(y - 22 * s) + ' ' + r1(x + 4.5 * s) + ' ' + r1(y - 16.5 * s) + ' C' + r1(x + 12 * s) + ' ' + r1(y - 19 * s) + ' ' + r1(x + 14 * s) + ' ' + r1(y - 8 * s) + ' ' + r1(x + 7.6 * s) + ' ' + r1(y - 6 * s) +
        ' L' + r1(x + 7 * s) + ' ' + r1(y) + ' Q' + r1(x) + ' ' + r1(y + 2.6 * s) + ' ' + r1(x - 7 * s) + ' ' + r1(y) + ' Z', fill: FACE, stroke: INK, 'stroke-width': SW, 'stroke-linejoin': 'round' }));
      e.appendChild(el('path', { d: 'M' + r1(x - 7.5 * s) + ' ' + r1(y - 5.4 * s) + ' Q' + r1(x) + ' ' + r1(y - 2.8 * s) + ' ' + r1(x + 7.5 * s) + ' ' + r1(y - 5.4 * s), fill: 'none', stroke: INK, 'stroke-width': 1.1, opacity: 0.6 }));
    }
    return e;
  };

  /* ---------- sizes ---------- */
  T.size = function (name, o) {
    o = o || {};
    var z = SIZE[name] ? SIZE[name](o) : [1.5, 1.5, 30], s = o.s || 1;
    return { u: (o.flip ? z[1] : z[0]) * s, v: (o.flip ? z[0] : z[1]) * s, h: z[2] * s };
  };
  // The px to cut from an arrow that ends at one side of an object, with a gap of 8 px (or opts.gap).
  T.trim = function (name, side, o) {
    var z = T.size(name, o), half = side.charAt(1) === 'u' ? z.u : z.v, back = side === '-u' || side === '+v';
    return Math.round((half + (back ? z.h / 14 : 0)) * STEP + ((o && o.gap) == null ? 8 : o.gap));
  };
  T.names = Object.keys(SIZE);
  O.things = T;
})(window);
