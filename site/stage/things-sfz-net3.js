/* ---- Systems from Zero · things for the lesson stage (writer net3: net-09 to net-12) ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js. */
(function () {
  'use strict';
  var D = window.IsoDiagram, G = D.geo, prism = D.prism;
  var INK = '#211e1b';
  var n = function (v) { return Math.round(v * 100) / 100; };
  var P = function (p) { return n(p[0]) + ',' + n(p[1]); };
  var poly = function (a) { return 'M' + a.map(P).join(' L') + ' Z'; };
  var Q = function (x, y, u, v, z) { return [x + u + v, y + u / 2 - v / 2 - (z || 0)]; };
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); };
  var NS = ' vector-effect="non-scaling-stroke"';
  var WOOD = { top: '#ecd2a6', side: '#d6ab72' };
  var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
  var onTop = function (x, y) { return 'matrix(1 .5 1 -.5 ' + n(x) + ' ' + n(y) + ')'; };
  function ring(x, fy, hu, hv) {
    return '<path d="' + poly([Q(x, fy, -hu, -hv), Q(x, fy, -hu, hv), Q(x, fy, hu, hv), Q(x, fy, hu, -hv)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
  }
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  function rect(x, y, w, h, f, r, sw) { return '<rect x="' + n(x) + '" y="' + n(y) + '" width="' + n(w) + '" height="' + n(h) + '" rx="' + (r || 1.4) + '" fill="' + f + '" stroke="' + INK + '" stroke-width="' + (sw || 1.2) + '"' + NS + '/>'; }
  function txt(x, y, t, size, o) {
    o = o || {};
    return '<text x="' + n(x) + '" y="' + n(y) + '" class="ido-t-obj" text-anchor="middle" font-size="' + size + '" font-weight="' + (o.weight || 700) + '" fill="' + (o.fill || INK) + '">' + esc(t) + '</text>';
  }
  var BAG = {
    blue: { top: '#9cc0ea', side: '#4f7fbf' }, red: { top: '#f4a497', side: '#c9554a' },
    green: { top: '#a8d9a4', side: '#5a9e57' }, amber: { top: '#f7d488', side: '#cf9b2c' }
  };

  // begin WifiBox
  // WifiBox: the white Wi-Fi box of a café, with two antennas and three lamps, on a small wooden shelf. In this course:
  // a router or any box on the network path between a client and a server.
  // o: read (true: a small open eye over the box, the box reads the bytes), bad (true: the lamps are red, the box
  //    changes the bytes), highlight, enter, dim.
  // (x, y) is the top-face centre of the shelf; the box stands on it; floor at y + 20. Outline G.wifiBox(x, y).
  function WifiBox(o) {
    o = o || {}; var x = o.x, y = o.y, s = '', c, i, lamp = o.bad ? '#e0483e' : '#4fbf6a';
    if (o.highlight) s += ring(x, y + 20, 30, 20);
    s += prism(x, y, 20, 13, 20, WOOD, { sdy: 3, sw: 1.4 });                                   // the shelf
    [-12, 12].forEach(function (u) {                                                              // the antennas, at the back
      c = Q(x, y - 12, u, 6);
      s += '<path d="M' + P(c) + ' L' + P([c[0] + (u < 0 ? -3 : 3), c[1] - 22]) + '" stroke="' + INK + '" stroke-width="4" stroke-linecap="round"/>' +
        '<path d="M' + P(c) + ' L' + P([c[0] + (u < 0 ? -3 : 3), c[1] - 22]) + '" stroke="#f4f2ee" stroke-width="2" stroke-linecap="round"/>';
    });
    s += prism(x, y - 12, 16, 9, 12, { top: '#fbfaf7', side: '#dcd8d0' }, { shadow: false, sw: 1.4 });   // the box
    var g = '';
    for (i = 0; i < 3; i++) g += '<circle cx="' + n(-6 + 6 * i) + '" cy="6" r="1.7" fill="' + lamp + '" stroke="' + INK + '" stroke-width=".7"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y - 12, 9) + '">' + g + '</g>';
    if (o.read) {
      c = [x, y - 52];
      s += '<path d="M' + n(c[0] - 11) + ',' + n(c[1]) + ' Q' + n(c[0]) + ',' + n(c[1] - 9) + ' ' + n(c[0] + 11) + ',' + n(c[1]) + ' Q' + n(c[0]) + ',' + n(c[1] + 9) + ' ' + n(c[0] - 11) + ',' + n(c[1]) + ' Z" fill="#fff" stroke="' + INK + '" stroke-width="1.4"/>' +
        '<circle cx="' + n(c[0]) + '" cy="' + n(c[1]) + '" r="3.6" fill="' + (o.bad ? '#c4302b' : '#2f5f9e') + '" stroke="' + INK + '" stroke-width="1"/>';
    }
    return wrapG('ido-wifibox', s, o);
  }
  G.wifiBox = function (x, y) { return { x: x, y: y, a: 40, t: 20, hu: 20, hv: 13 }; };
  // end WifiBox

  // begin Passport
  // Passport: an open passport that stands on a small wooden easel, with a photo, two lines of text and room for a
  // stamp. In this course: a certificate (the photo is the public key, the stamp is the signature of the issuer).
  // o: cover ('navy' (default) | 'red'), stamp (true: a round green stamp, the chain checks out), bad (true: a red
  //    cross over the page, the check failed), highlight, enter, dim.
  // (x, y) is the top-face centre of the easel board; floor at y + 44. Outline G.passport(x, y).
  function Passport(o) {
    o = o || {}; var x = o.x, y = o.y, hu = 21, hv = 2.5, h = 40, s = '';
    var cov = o.cover === 'red' ? { top: '#b5474a', side: '#8e3236' } : { top: '#34507f', side: '#253a5e' };
    if (o.highlight) s += ring(x, y + h + 4, hu + 8, 15);
    s += prism(x, y + h, hu - 6, 8, 4, 'slab', { sdy: 3 });                                  // the foot
    s += prism(x, y + 2, hu, hv, h - 2, cov, { shadow: false, sw: 1.4 });                   // the open cover
    var g = rect(-hu + 2.5, 4, 2 * hu - 5, h - 9, '#fbf6e6', 1.2, 1);                         // the page
    g += '<path d="M0,5 V' + n(h - 6) + '" stroke="' + INK + '" stroke-opacity=".35" stroke-width="1"' + NS + '/>';   // the fold
    g += rect(-hu + 5, 8, 12, 14, '#dfe6ee', 1, .9);                                            // the photo
    g += '<circle cx="' + n(-hu + 11) + '" cy="13" r="2.8" fill="#8a6a52"/><path d="M' + n(-hu + 6.5) + ',21.5 q4.5,-6 9,0 Z" fill="#8a6a52"/>';
    g += '<path d="M' + n(-hu + 5) + ',27 H-3 M' + n(-hu + 5) + ',30.5 H-6" stroke="#9a8f7a" stroke-width="1.4" stroke-linecap="round"' + NS + '/>';
    g += '<path d="M3,10 H' + n(hu - 5) + ' M3,14 H' + n(hu - 8) + '" stroke="#9a8f7a" stroke-width="1.4" stroke-linecap="round"' + NS + '/>';
    if (o.stamp) g += '<circle cx="' + n(hu / 2 - 0.5) + '" cy="24" r="6.4" fill="none" stroke="#3f9a57" stroke-width="1.8"' + NS + '/><path d="M' + n(hu / 2 - 3.5) + ',24 l2.2,2.4 l4,-4.6" fill="none" stroke="#3f9a57" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"' + NS + '/>';
    if (o.bad) g += '<path d="M' + n(-hu + 6) + ',8 L' + n(hu - 6) + ',' + n(h - 9) + ' M' + n(hu - 6) + ',8 L' + n(-hu + 6) + ',' + n(h - 9) + '" stroke="#d8433b" stroke-width="2.6" stroke-linecap="round"' + NS + '/>';
    s += '<g transform="' + onLeft(x, y + 2, hv) + '">' + g + '</g>';
    return wrapG('ido-passport', s, o);
  }
  G.passport = function (x, y) { return { x: x, y: y, a: 25, t: 44, parts: [{ hu: 21, hv: 2.5, t: 40 }, { z: 40, hu: 15, hv: 8, t: 4 }] }; };
  // end Passport

  // begin BaggageBelt
  // BaggageBelt: the baggage belt of an airport, long along U, with suitcases in the colours of their passengers. In this
  // course: one ordered carrier (a TCP connection), and a bag is a segment of a stream. With lanes, the belt is three
  // narrow belts side by side, one for each passenger (the streams of QUIC).
  // o: bags (a list of up to 6 colours: blue | red | green | amber, or '' for an empty place, for the six places from
  //    the far end to the front end), jam (the index of a jammed bag: a red mark over it), stop (true: the lamp
  //    is red and the belt waits), lanes (true: three narrow belts; rows: three lists of up to 6 colours, and jam is
  //    then [row, index]), highlight, enter, dim.
  // (x, y) is the top-face centre of the belt; floor at y + 12. Outline G.baggageBelt(x, y).
  function BaggageBelt(o) {
    o = o || {}; var x = o.x, y = o.y, L = 78, s = '', c;
    var lanes = !!o.lanes, W = lanes ? 30 : 15, h = 10;
    if (o.highlight) s += ring(x, y + 12, L + 8, W + 8);
    [L - 6, -L + 6].forEach(function (t) { c = Q(x, y, t, 0); s += prism(c[0], c[1] + h, 2, W - 3, 12 - h, 'slab', { sdy: 2, sw: 1.2 }); });
    s += prism(x, y, L, W, h, 'slab', { sdy: 3 });
    var rows = lanes ? (o.rows || [[], [], []]) : [o.bags || []];
    var vs = lanes ? [19, 0, -19] : [0], half = lanes ? 7.6 : 12, g = '';
    vs.forEach(function (v) {
      s += '<path d="' + poly([Q(x, y, -L + 2, v - half), Q(x, y, -L + 2, v + half), Q(x, y, L - 2, v + half), Q(x, y, L - 2, v - half)]) + '" fill="#58525f" stroke="' + INK + '" stroke-width="1"/>';
      for (var t = -L + 5; t <= L - 5; t += 6) g += '<path d="M' + n(t) + ',' + n(v - half + 1) + ' V' + n(v + half - 1) + '" stroke="#fff" stroke-opacity=".14" stroke-width="1"' + NS + '/>';
    });
    s += '<g transform="' + onTop(x, y) + '">' + g + '</g>';
    var bags = [];
    rows.forEach(function (row, r) {
      (row || []).slice(0, 6).forEach(function (col, k) {
        if (!col || !BAG[col]) return;
        var jam = lanes ? (Array.isArray(o.jam) && o.jam[0] === r && o.jam[1] === k) : o.jam === k;
        bags.push({ u: -L + 14 + k * (2 * L - 28) / 5, v: vs[r], col: col, jam: jam });
      });
    });
    bags.sort(function (a, b) { return (b.v - a.v) || (a.u - b.u); });                         // far bags first
    bags.forEach(function (b) {
      var bw = lanes ? 5.6 : 7.5, bh = lanes ? 10 : 13;
      c = Q(x, y, b.u, b.v);
      s += prism(c[0], c[1] - bh, bw, bw + 1, bh, BAG[b.col], { sdy: 2, sw: 1.1 });
      s += '<path d="M' + P([c[0] - 2.4, c[1] - bh - .8]) + ' q2.4,-3.4 4.8,0" fill="none" stroke="' + INK + '" stroke-width="1.2"/>';   // the handle
      if (b.jam) s += '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - bh - 13) + '" r="6.4" fill="#e0483e" stroke="' + INK + '" stroke-width="1.1"/><path d="M' + n(c[0]) + ',' + n(c[1] - bh - 16.6) + ' v4.4" stroke="#fff" stroke-width="2" stroke-linecap="round"/><circle cx="' + n(c[0]) + '" cy="' + n(c[1] - bh - 9.6) + '" r="1.1" fill="#fff"/>';
    });
    c = Q(x, y, L - 3, W + 1);                                                                    // the lamp on its post, at the back corner
    s += '<path d="M' + P(c) + ' V' + n(c[1] - 22) + '" stroke="' + INK + '" stroke-width="2.4"/>' +
      '<circle cx="' + n(c[0]) + '" cy="' + n(c[1] - 25) + '" r="4.2" fill="' + (o.stop ? '#e0483e' : '#4fbf6a') + '" stroke="' + INK + '" stroke-width="1.1"/>';
    return wrapG('ido-baggagebelt', s, o);
  }
  G.baggageBelt = function (x, y) { return { x: x, y: y, a: 34, t: 12, hu: 78, hv: 22 }; };
  // end BaggageBelt

  var SFZ_NET3_CATALOG = [
    { name: 'WifiBox', geo: 'wifiBox', what: 'the white Wi-Fi box of a café on a small shelf: a router or a box on the network path (read: an eye, the box reads the bytes; bad: red lamps, it changes them)' },
    { name: 'Passport', geo: 'passport', what: 'an open passport on a small easel: a certificate (cover navy | red, stamp: the chain checks out, bad: the check failed)' },
    { name: 'BaggageBelt', geo: 'baggageBelt', what: 'the baggage belt of an airport with suitcases: one ordered carrier, such as a TCP connection (bags, jam, stop; lanes with rows: one belt for each stream, as in QUIC)' }
  ];
  Object.assign(D, { WifiBox: WifiBox, Passport: Passport, BaggageBelt: BaggageBelt });
  SFZ_NET3_CATALOG.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
