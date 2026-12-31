/* The material of all flat things: cards, windows, tables, labels, bars, blocks, icons, ticks. A calm Apple look: round corners, a hairline in place of a grey outline,
   a very soft lift, small coloured tiles as icons, soft gradients in muted colours, the blue of the chat for the thing that the voice names.
   It runs one time over the finished drawing (START in kit.js calls k.skin), so a scene draws plain boxes with flat colours and gets the look for free. No size and no place changes.
   Not touched: 3D objects (.obj), the studio (.lk), real screens (.own), and each fill that is already a gradient. */
(function () {
  var k = KIT, NS = 'http://www.w3.org/2000/svg', DEFS = {}, HAIR = '#DCE5F2', D = CV.tone === 'deep', V = D || CV.tone === 'bright';      // the tones are in cv.py; both sets have a stronger lift
  // ---- colours. rich(hex) gives [top, bottom] of the soft gradient of a flat colour: a little more colour, light from above
  function hsl(h) { var r = parseInt(h.slice(1, 3), 16) / 255, g = parseInt(h.slice(3, 5), 16) / 255, b = parseInt(h.slice(5, 7), 16) / 255, M = Math.max(r, g, b), m = Math.min(r, g, b), l = (M + m) / 2, d = M - m, s = d ? d / (1 - Math.abs(2 * l - 1)) : 0, H = !d ? 0 : M === r ? (g - b) / d % 6 : M === g ? (b - r) / d + 2 : (r - g) / d + 4; return [(H * 60 + 360) % 360, s, l]; }
  function hex(H, s, l) { s = Math.max(0, Math.min(1, s)); l = Math.max(0, Math.min(1, l)); var a = s * Math.min(l, 1 - l), f = function (n) { var q = (n + H / 30) % 12; return ('0' + Math.round(255 * (l - a * Math.max(-1, Math.min(q - 3, 9 - q, 1)))).toString(16)).slice(-2); }; return '#' + f(0) + f(8) + f(4); }
  var BLUE = ['#76A7F0', '#4680DB'], FIX = { '#2C4273': BLUE, '#5C8A67': ['#7CC29A', '#4F9E73'], '#A06353': ['#DB836D', '#C15E4A'], '#C07F6E': ['#E39A86', '#CC705B'], '#7FA487': ['#8FCBA8', '#5FAE84'], '#7FA287': ['#8FCBA8', '#5FAE84'], '#A9B5CD': ['#BFD0EE', '#97B0DC'], '#8793AC': ['#A9B8D2', '#8597B8'], '#8DA3C4': ['#A3BFEE', '#7899D6'], '#C3CBD9': ['#E3EAF5', '#C5D1E4'] };
  function rich(c) {
    c = c.toUpperCase(); if (FIX[c]) return FIX[c]; var q = hsl(c), H = q[0], s = q[1], l = q[2];
    if (l > .97 || l < .2) return [c, c];
    if (H > 85 && H < 146) H = 146;      // green: a cool mint, not lime
    if (D && l > .72 && s >= .06) { s = Math.min(.78, s * 1.05 + .04); return [hex(H, s, Math.min(.955, l + .025)), hex(H, s, l - .03)]; }      // the table made it darker already
    if (V && l > .8 && s >= .06 && !(H > 200 && H < 240 && s < .4)) { s = Math.min(H > 100 && H < 175 ? .58 : .9, s * 1.6 + .32); return [hex(H, s, Math.min(.96, l)), hex(H, s, Math.min(.92, l - .055))]; }      // a legend has the tone of its block
    if (l > .8) { s = s < .06 ? s : Math.min(V ? .95 : .7, s * 1.35 + .15); return [hex(H, s, Math.min(.965, l + .03)), hex(H, s, l - .03)]; }      // pale: a tint
    if (l > .4) return [hex(H, Math.min(V && !D ? .92 : .72, s * (D ? 1.15 : 1.4) + .05), l + (D ? .06 : .08)), hex(H, Math.min(V && !D ? .88 : .7, s * (D ? 1.15 : 1.35) + .05), l - .03)];
    return [hex(H, Math.min(.6, s * 1.2), l + .1), hex(H, Math.min(.6, s * 1.15), l)];
  }
  function grad(c) { var q = typeof c === 'string' ? rich(c) : c, id = 'sk' + q.join('').replace(/#/g, ''); DEFS[id] = '<linearGradient id="' + id + '" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + q[0] + '"/><stop offset="1" stop-color="' + q[1] + '"/></linearGradient>'; return 'url(#' + id + ')'; }
  // the head of a sheet of paper: a pale tint of its colour
  k.headTint = function (c) { var q = hsl(c), g = V && q[0] > 100 && q[0] < 175, s = Math.min(g ? .44 : .8, q[1] * 1.2 + .1); if (D) { if (q[0] > 200 && q[0] < 240) return grad(['#D3E2F8', '#B4CCF1']); return grad([hex(q[0], Math.min(g ? .4 : .74, s), .885), hex(q[0], Math.min(g ? .4 : .7, s), .81)]); } return grad([hex(q[0], s, V ? .95 : .965), hex(q[0], s, V ? (g ? .87 : .895) : .915)]); };
  k.rich = rich; k.grad = grad;
  // the small shadows: `lift` under a card, `tile` under an icon
  DEFS.sklift = '<filter id="sklift" x="-20%" y="-20%" width="140%" height="160%"><feDropShadow dx="0" dy="1.5" stdDeviation="1.600" flood-color="#1C3A78" flood-opacity="' + (V ? '.15' : '.10') + '"/><feDropShadow dx="0" dy="' + (V ? 11 : 9) + '" stdDeviation="13" flood-color="#1C3A78" flood-opacity="' + (V ? '.17' : '.085') + '"/></filter>';
  DEFS.skglow = '<filter id="skglow" x="-30%" y="-40%" width="160%" height="200%"><feDropShadow dx="0" dy="3" stdDeviation="4" flood-color="#3767B8" flood-opacity=".24"/></filter>';
  DEFS.skpill = '<filter id="skpill" x="-20%" y="-30%" width="140%" height="190%"><feDropShadow dx="0" dy="3" stdDeviation="3.500" flood-color="#1C3A78" flood-opacity=".14"/></filter>';
  function defs() { var e = document.getElementById('skdefs') || document.body.appendChild(document.createElementNS(NS, 'svg')); e.id = 'skdefs'; e.setAttribute('style', 'position:absolute;width:0;height:0'); e.innerHTML = '<defs>' + Object.keys(DEFS).map(function (i) { return DEFS[i]; }).join('') + '</defs>'; }
  // ---- small signs that the drawing functions use
  // an icon: a coloured tile with a white sign, or a white tile with the logo of a product. The colour of the tile is the darkest colour of the sign
  // signs that a scene can name without drawing them. The darkest colour gives the colour of the tile
  var line = function (c, d) { return '<path d="' + d + '" fill="none" stroke="' + c + '" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>'; }, MORE = {
    win: line('#5C8A67', 'M-9,-5.500 a2.500,2.500 0 0 1 2.500,-2.500 H6.500 a2.500,2.500 0 0 1 2.500,2.500 V5.500 a2.500,2.500 0 0 1 -2.500,2.500 H-6.500 a2.500,2.500 0 0 1 -2.500,-2.500 Z M-9,-3 H9 M-5,2.600 H3'),
    doc: line('#5E86B0', 'M-6,-9 H2.500 L6.500,-5 V9 H-6 Z M2.500,-9 V-5 H6.500 M-3,0 H3.500 M-3,4 H3.500'), bill: line('#C07F6E', 'M-6,-9 H6 V9 l-3,-2.200 -3,2.200 -3,-2.200 -3,2.200 Z M-2.800,-4 H2.800 M-2.800,0 H2.800'),
    mail: line('#84749B', 'M-9,-6.500 H9 V6.500 H-9 Z M-9,-5.500 L0,1.500 L9,-5.500'), term: line('#465069', 'M-7,-5 L-2,0 L-7,5 M1,5.500 H7')
  };
  k.tile = function (name, x, y, z) {
    if (name === 'web') name = 'win'; var s = MORE[name] && (name === 'win' || !k.SIGN[name]) ? MORE[name] : k.SIGN[name]; if (!s) throw new Error('no sign with the name "' + name + '": ' + Object.keys(k.SIGN).concat(Object.keys(MORE)).join(' ')); var logo = (k.LOGOS || {})[name], c = null, low = 2; if (!logo) { (s.match(/#[0-9A-Fa-f]{6}/g) || []).forEach(function (h) { var l = hsl(h)[2]; if (l < low) { low = l; c = h; } });
      s = s.replace(/#[0-9A-Fa-f]{6}/g, function (h) { var l = hsl(h)[2]; return l > .97 ? '#FFFFFF' : l > .72 ? 'rgba(255,255,255,.34)' : '#FFFFFF'; }).replace(/#fff(?![0-9A-Fa-f])/g, '#FFFFFF'); }
    return '<g class="own" transform="translate(' + x + ' ' + y + ')' + (z ? ' scale(' + z + ')' : '') + '"><rect x="-15" y="-15" width="30" height="30" rx="8.500" fill="' + (logo ? '#fff' : grad(c || '#2C4273')) + '" stroke="' + (logo ? HAIR : 'none') + '" stroke-width="1.200"/>' + (logo ? '' : '<path d="M-14.200,-6 a7.800,7.800 0 0 1 7.800,-7.800 H6.400 a7.800,7.800 0 0 1 7.800,7.800" fill="none" stroke="#fff" stroke-opacity=".34" stroke-width="1.200"/>') + '<g transform="scale(.92)">' + s + '</g></g>';
  };
  k.disc = function (x, y, c, d, r) { r = r || 12; return '<g class="own"><circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + grad(c) + '"/><path d="' + d + '" fill="none" stroke="#fff" stroke-width="' + r * .24 + '" stroke-linecap="round" stroke-linejoin="round"/></g>'; };

  // ---- the pass over the drawing
  var num = function (e, a) { return +e.getAttribute(a) || 0; }, R = function (h) { return h < 58 ? 14 : h < 80 ? 16 : 20; };
  var BAND = /^M([\d.-]+),([\d.-]+) V([\d.-]+) a([\d.]+),\4 0 0 1 \4,-\4 H([\d.-]+) a\4,\4 0 0 1 \4,\4 V([\d.-]+) Z$/, STRIPE = /^M([\d.-]+),([\d.-]+) v([\d.-]+)$/;
  function lit(e, c, glow) { var q = e.cloneNode(false); q.setAttribute('class', 'lit'); q.removeAttribute('id'); q.setAttribute('fill', grad(c)); q.setAttribute('stroke', 'none'); if (glow) q.setAttribute('filter', 'url(#skglow)'); e.after(q); return q; }
  k.skin = function (host) {
    var free = function (e) { return !e.closest('.own,.obj,.lk,defs,mask,clipPath'); }, all = function (s) { return [].filter.call(host.querySelectorAll(s), free); };
    all('[filter="url(#lift)"]').forEach(function (e) { e.setAttribute('filter', 'url(#sklift)'); });
    // sheets: windows, cards, tables. Their halo, their coloured head and the coloured mark at the left follow the new corner
    all('rect.sheet').forEach(function (e) {
      var x = num(e, 'x'), y = num(e, 'y'), w = num(e, 'width'), h = num(e, 'height'), r = R(h), g = e.parentNode; e.setAttribute('rx', r);
      [].forEach.call(g.children, function (c) {
        if (c.matches('rect.hl') && Math.abs(num(c, 'x') - x) < 14 && num(c, 'width') > w) c.setAttribute('rx', r + (x - num(c, 'x')));
        var d = c.tagName === 'path' && c.getAttribute('d'), m = d && BAND.exec(d);
        if (m && Math.abs(m[1] - x) < 1 && Math.abs(+m[5] + +m[4] - x - w) < 1 && +m[2] - y < r) { c.remove(); return; }      // a coloured strip with no title in it is lower than the round corner: it goes
        if (m && Math.abs(m[1] - x) < 1 && Math.abs(+m[5] + +m[4] - x - w) < 1) { c.setAttribute('d', 'M' + x + ',' + m[3 - 1] + ' V' + (y + r) + ' a' + r + ',' + r + ' 0 0 1 ' + r + ',-' + r + ' H' + (x + w - r) + ' a' + r + ',' + r + ' 0 0 1 ' + r + ',' + r + ' V' + m[6] + ' Z'); if (/^#/.test(c.getAttribute('fill') || '')) c.setAttribute('fill', grad(c.getAttribute('fill'))); }
        m = d && +c.getAttribute('stroke-width') === 4 && STRIPE.exec(d);
        if (m && Math.abs(m[1] - x) < 1) { var q = document.createElementNS(NS, 'rect'), i = Math.min(18, h * .2); Object.entries({ x: x + 10, y: y + i, width: 5, height: h - 2 * i, rx: 2.5, fill: grad(c.getAttribute('stroke')) }).forEach(function (a) { q.setAttribute(a[0], a[1]); }); c.replaceWith(q); }
      });
    });
    // labels and small word cards: a pill or a round card; the lit one is blue
    all('.card').forEach(function (e) { if (V && !e.hasAttribute('filter')) e.setAttribute('filter', 'url(#skpill)'); if (e.tagName === 'rect') { var h = num(e, 'height'); e.setAttribute('rx', h === 40 ? 20 : Math.min(14, h * .32, num(e, 'width') / 2)); } e.classList.add('sk'); lit(e, BLUE, 1); });
    all('rect.btn').forEach(function (e) { e.setAttribute('rx', Math.min(20, num(e, 'height') / 2)); });
    // bars of a chart
    all('rect.bar:not(.hl)').forEach(function (e) { e.setAttribute('rx', Math.min(10, num(e, 'height') / 2, num(e, 'width') / 2)); e.classList.add('sk'); e.setAttribute('style', 'fill:' + grad(e.getAttribute('fill') || '#A9B5CD')); lit(e, BLUE); });
    // rows that light up
    all('rect.hl:not(.bar)').forEach(function (e) { var h = num(e, 'height'); if (num(e, 'rx') < 14 && !/hterm|hide|hdel|hadd|hcc/.test(e.getAttribute('class'))) e.setAttribute('rx', Math.min(14, h * .32)); });
    // blocks with a flat colour
    all('rect[fill^="#"]').forEach(function (e) {
      if (/\b(sheet|card|hl|bar|btn|lit)\b/.test(e.getAttribute('class') || '')) return;
      var c = e.getAttribute('fill').toUpperCase(), w = num(e, 'width'), h = num(e, 'height'), st = e.getAttribute('stroke'), sw = +e.getAttribute('stroke-width') || 1; if (c.length !== 7 && c !== '#FFF') return;
      if (c === '#000' || c === '#000000') return;
      if (w >= 24 && h >= 24 && !e.closest('[clip-path]')) e.setAttribute('rx', Math.max(num(e, 'rx'), w < 60 && st ? 6 : Math.min(12, h * .24, w * .3)));
      if (c === '#FFF' || c === '#FFFFFF') { if (st === k.NAVY && sw >= 2) { e.setAttribute('stroke', grad(BLUE)); e.setAttribute('stroke-width', 3); e.setAttribute('rx', Math.min(18, h * .2)); e.setAttribute('filter', 'url(#sklift)'); } else if (st && w > 44 && hsl(st.length === 7 ? st : '#FFFFFF')[2] > .55) { e.setAttribute('stroke', HAIR); } return; }
      e.setAttribute('fill', grad(c)); if (st && /^#/.test(st) && !e.getAttribute('stroke-dasharray')) { e.setAttribute('stroke', rich(c)[1]); e.setAttribute('stroke-width', 1); }
    });
    // a ring round a thing
    all('rect[fill="none"],path[fill="none"].ring').forEach(function (e) { if ((e.getAttribute('stroke') || '').toUpperCase() === '#2C4273' && !e.getAttribute('stroke-dasharray')) e.setAttribute('stroke', '#4680DB'); });
    // numbers in a circle
    all('circle').forEach(function (e) {
      var t = e.nextElementSibling, r = num(e, 'r'), f = (e.getAttribute('fill') || '').toUpperCase(); if (r < 14 || r > 20 || !t || t.tagName !== 'text' || !/^\d+$/.test(t.textContent)) return;
      e.removeAttribute('stroke'); if (f === '#2C4273') { e.setAttribute('fill', grad(BLUE)); return; }
      e.setAttribute('fill', grad(['#EDF3FD', '#D3E1F8'])); t.classList.add('skn'); lit(e, BLUE);
    });
    defs();
  };
})();
