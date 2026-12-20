/* ---- Systems from Zero · things for the story videos of shard-08, shard-09, dist-01 and dist-02 ----
   The same rules, helpers and look as things-jvm.js. A name is in one things file only. Load after library.js.
   Each lesson writes its objects only between its own begin and end markers. */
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
  function wrapG(cls, s, o) { return '<g class="ido-ent ' + cls + (o && o.enter ? ' ido-enter' : '') + '"' + (o && o.id ? ' id="' + o.id + '"' : '') + (o && o.dim ? ' opacity=".35"' : '') + '>' + s + '</g>'; }
  var CAT = [], OBJ = {};
  void INK; void P; void poly; void Q; void esc; void NS; void wrapG; void prism; void G;

  // begin shard-08
  // end shard-08

  // begin shard-09
  // TrafficLight: a traffic light on a post, with a red, a yellow and a green lamp. In this course (shard-09): the
  // health of a search cluster, green, yellow or red. o: on ('green', 'yellow', 'red' or none: all lamps dark),
  // highlight, enter, dim. Its lamps face along U. (x, y) is the outline top; floor at y + 66. Outline G.trafficLight(x, y).
  (function () {
    var H = 66, LAMP = { red: '#e0453a', yellow: '#f5c542', green: '#5fae72' }, OFF = '#5a544e';
    var onLeft = function (x, y, hv) { return 'matrix(1 .5 0 1 ' + n(x - hv) + ' ' + n(y + hv / 2) + ')'; };
    function TrafficLight(o) {
      o = o || {}; var x = o.x, F = o.y + H, s = '', c, g = '', i, k = ['red', 'yellow', 'green'];
      if (o.highlight) s += '<path d="' + poly([Q(x, F, -16, -16), Q(x, F, -16, 16), Q(x, F, 16, 16), Q(x, F, 16, -16)]) + '" fill="#e2f2d7" fill-opacity=".85" stroke="#9fca7f" stroke-width="1.6" stroke-linejoin="round"/>';
      c = Q(x, F, 0, 0, 4); s += prism(c[0], c[1], 9, 9, 4, { top: '#dcd9d3', side: '#b3aea5' }, { sdy: 3, sw: 1.3 });
      c = Q(x, F, 0, 0, 32); s += prism(c[0], c[1], 2.2, 2.2, 28, { top: '#8a9099', side: '#5f656d' }, { shadow: false, sw: 1.1 });
      c = Q(x, F, 0, 0, 66); s += prism(c[0], c[1], 7, 5, 34, { top: '#4a4540', side: '#2f2b28' }, { shadow: false, sw: 1.3 });
      for (i = 0; i < 3; i++) {
        var lit = o.on === k[i];
        if (lit) g += '<circle cx="0" cy="' + (7 + i * 10) + '" r="6.2" fill="' + LAMP[k[i]] + '" opacity=".35"/>';
        g += '<circle cx="0" cy="' + (7 + i * 10) + '" r="3.9" fill="' + (lit ? LAMP[k[i]] : OFF) + '" stroke="' + INK + '" stroke-width=".9"' + NS + '/>';
      }
      s += '<g transform="' + onLeft(c[0], c[1], 5) + '">' + g + '</g>';
      return wrapG('ido-trafficlight', s, o);
    }
    G.trafficLight = function (x, y) { return { x: x, y: y, a: 30, t: H, parts: [{ hu: 9, hv: 9, t: H }] }; };
    OBJ.TrafficLight = TrafficLight;
    CAT.push({ name: 'TrafficLight', geo: 'trafficLight', what: 'a traffic light on a post with a red, a yellow and a green lamp: the health of a cluster (on: green | yellow | red)' });
  })();
  // end shard-09

  // begin dist-01
  // end dist-01

  // begin dist-02
  // end dist-02

  Object.assign(D, OBJ);
  CAT.forEach(function (c) { c.jvm = true; D.library.push(c); });
})();
