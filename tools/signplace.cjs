// node tools/signplace.cjs [lesson ...] : ticks and crosses of the engine (cues) that stand at the left of their line or card. Without a name: all films with a deck (build/films/<id>/deck.html).
const { chromium } = require('playwright-core'), fs = require('fs'), path = require('path'), { TOP, B, films, clock } = require('./lessons.cjs');
(async () => { const ids = films(), b = await chromium.launch({ channel: 'chrome' }), all = ids.length; let n = 0, out = [];
  await Promise.all([0, 1, 2].map(async () => { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); for (let i; (i = ids.shift());) { try {
    await p.goto('file://' + `${B}/${i}/deck.html`); await p.waitForFunction('window.READY === true', null, { timeout: 60000 });
    const L = await p.evaluate(() => { const R = [], bx = (e) => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
      document.querySelectorAll('svg[id^="s"]').forEach((svg) => { const st = svg.style.cssText, was = svg.getAttribute('class'); svg.style.setProperty('display', 'block', 'important'); svg.style.setProperty('opacity', '1', 'important');
        svg.querySelectorAll('.cue').forEach((g) => { const c = [...g.querySelectorAll('circle')].pop(), f = g.querySelector('rect'); if (!c || !f) return; const k = bx(c), q = bx(f), mx = (k[0] + k[2]) / 2, small = q[3] - q[1] < 44; if (mx < q[0] + 4) R.push([+svg.id.slice(1) + 1, g.dataset.on, mx < q[0] - 4 ? 'left of its line' : 'at the left corner', small ? 'line' : 'card', Math.round(mx)]); });
        svg.style.cssText = st; if (was) svg.setAttribute('class', was); }); return R; });
    for (const [s, k, w, c, x] of L) { n++; out.push(`${i} ${s}.${k} ${w}, ${c}, x ${x}`); } } catch (e) { out.push(`${i} ERROR ${String(e).slice(0, 120)}`); } } })); await b.close(); console.log(out.sort().join('\n')); console.log(`${all} films, ${n} signs`); })();
