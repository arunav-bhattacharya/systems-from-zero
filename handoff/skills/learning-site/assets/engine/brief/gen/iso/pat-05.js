// The isometric scene of pat-05. site/isofig.cjs runs this file and writes pat-05.json.

// Part 5: the calls that a proxy does not see. From the tracing proxy of RetryingProxyDemo.
// A caller phones the office. The receptionist takes the call and gives it to the manager. Then the manager walks to the
// next office, and the reception desk does not see that.
// Layout: a rhombus. The tall door of the next office is at the back on the center line, the low reception desk is at the
// front on the center line, and the caller and the manager are a mirror pair at the left and the right.
figures.reception = function (phone) {
  var kids = [], T = O.things, STEP = 15.65, W, H, ox, oy, d, k, s;
  if (phone) { W = 340; H = 270; ox = 170; oy = 148; d = 8.6; k = 0.8; s = 0.72; } else { W = 700; H = 328; ox = 350; oy = 186; d = 11.4; k = 1; s = 1; }
  var h = d / 2;
  var door = O.node(ox, oy, -h, h), desk = O.node(ox, oy, h, -h), caller = O.node(ox, oy, -h, -h), boss = O.node(ox, oy, h, h);
  var wall = { s: s, open: true, flip: true }, co = { s: s, len: 2.6, dep: 1.5 };
  kids.push(O.floor(W, H, ox, oy));
  var body = 15 * k + 10, zc = T.size('counter', co);
  // The desk hides the floor behind it, and the clerk stands there. So its two back sides have a longer cut.
  var s1 = O.trim(caller, desk, body, (zc.u + zc.h / 14) * STEP + 10);
  var s2 = O.trim(desk, boss, (zc.v + zc.h / 14) * STEP + 14, body);
  var s3 = O.trim(boss, door, body, 1.97 * s * STEP + 12);
  [s1, s2, s3].forEach(function (q) { kids.push(O.link(q, 'call', true)); });
  // Objects, back to front. The clerk is one step behind the desk.
  kids.push(T.door(door[0], door[1], wall));
  kids.push(T.person(caller[0], caller[1], 'customer', k, { m: 'peach' }), T.person(boss[0], boss[1], 'person', k, { face: 'left', m: 'sky' }));
  kids.push(T.person(desk[0], desk[1] - 19 * s, 'person', k, { m: 'mint' }), T.counter(desk[0], desk[1], co));
  function pair(y, left, right) {
    var w = Math.max(+O.tag(0, 0, left).firstChild.getAttribute('width'), +O.tag(0, 0, right).firstChild.getAttribute('width'));
    var x0 = Math.max(8, caller[0] - w / 2);
    kids.push(O.tag(x0, y, left, { anchor: 'start' }), O.tag(W - x0, y, right, { anchor: 'end' }));
  }
  var zd = T.size('door', wall), up = 80 * k + 22, above = zd.h + 7 * (zd.u + zd.v) + 17, low = 7 * (zc.u + zc.v) + 20;
  if (phone) {
    pair(caller[1] - up, 'Caller', 'Manager');
    kids.push(O.tag(door[0], door[1] - above, 'Next office: pick()', { tone: 'accent' }), O.tag(desk[0], desk[1] + low, 'Reception: the proxy'));
  } else {
    pair(caller[1] - up, 'Caller: the shop code', 'Manager: real stockroom');
    kids.push(O.tag(door[0], door[1] - above, 'Next office: pick(), two times', { tone: 'accent' }), O.tag(desk[0], desk[1] + low, 'Reception desk: the proxy'));
  }
  var words = ['pickBoth()', 'passed on', 'past the desk'];
  [[s1, 1, -13, 24, 'end'], [s2, 2, 13, 24, 'start'], [s3, 3, -13, 24, 'end']].forEach(function (m) {
    var p = O.mid(m[0], 0.44);
    kids.push(O.step(p[0], p[1], m[1], true));
    if (!phone) kids.push(O.note(p[0] + m[2], p[1] + m[3], words[m[1] - 1], { anchor: m[4] }));
  });
  var story = 'An office with a reception desk. 1: a caller phones and asks for pickBoth. The receptionist takes the call and writes it down. ' +
    '2: the receptionist passes the call on to the manager. 3: the manager walks to the next office and does pick two times. ' +
    'That walk does not go past the reception desk, so the receptionist writes nothing. The desk is the proxy, and the manager is the real stockroom.';
  var legend = ['pickBoth() comes to the desk, and the desk writes it down', 'The desk passes the call on to the manager', 'The manager does pick() two times, and the desk sees nothing'];
  return { svg: O.svg(W, H, story, kids), legend: phone ? legend.map(function (t, i) { return { n: i + 1, text: t, on: false }; }) : null };
};
