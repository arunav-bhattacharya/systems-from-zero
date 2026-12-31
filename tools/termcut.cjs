// node tools/termcut.cjs [lesson ...]: a line in a terminal or an editor of a film that goes over the right edge of its window: light letters on the white page, so nobody can read the end. It reads the built page of each film (build/films/<id>/deck.html).
// Other forms: NAME=WORKFOLDER. ROOM=units that stay free at the right (4): a line with less room is named, but only a line over the edge is a fault. The last line is "0 lines go over the edge" when all is good.
const path = require('path'), fs = require('fs'), { B, films, need, clock } = require('./lessons.cjs'), ROOM = +(process.env.ROOM || 4);
const ids = process.argv.slice(2).length ? process.argv.slice(2) : films(); need(ids.filter((a) => !a.includes('=')));
const jobs = ids.map((a) => a.includes('=') ? [a.slice(0, a.indexOf('=')), path.resolve(a.slice(a.indexOf('=') + 1))] : [a, path.join(B, a)]).filter(([n, w]) => fs.existsSync(path.join(w, 'deck.html')) || (console.log(n + ': no deck.html'), 0));
const { chromium } = require('playwright-core');
(async () => {
  const b = await chromium.launch({ channel: 'chrome' }), all = jobs.length; let bad = 0, seen = 0;
  const one = async (p, W, name) => { await p.goto('file://' + W + '/deck.html'); await p.waitForFunction(() => window.READY, { timeout: 90000 }); await p.addStyleTag({ content: '#stage *{transition:none!important}' });
    const T = clock(name, W);
    return p.evaluate(([T, ROOM]) => { const out = []; let n = 0;
      const dark = (e) => { let f = getComputedStyle(e).fill; const g = f.match(/url\("?#([^")]+)/), st = g && document.getElementById(g[1]) && document.getElementById(g[1]).querySelector('stop'); if (g && !st) return false; if (st) f = getComputedStyle(st).stopColor; const m = f.match(/[\d.]+/g);      // the skin paints a window with a gradient
        return m && m.length >= 3 && +(m[3] === undefined ? 1 : m[3]) > .5 && (.3 * m[0] + .59 * m[1] + .11 * m[2]) < 70; };
      T.forEach((s, i) => { DECK.set(i, s.lines.length, false); document.getAnimations().forEach((a) => { try { a.finish(); } catch (e) {} });
        const svg = [...document.querySelectorAll('[id="s' + i + '"]')].find((e) => e.tagName === 'svg') || document.getElementById('s' + i); if (!svg) return; const k = svg.getBoundingClientRect(), u = k.width / 1280 || 1;
        const box = (e) => { const r = e.getBoundingClientRect(); return [(r.left - k.left) / u, (r.top - k.top) / u, (r.right - k.left) / u, (r.bottom - k.top) / u]; };
        const time = (e) => { let a = 0, z = 99; for (let g = e.closest('.part'); g; g = g.parentElement && g.parentElement.closest('.part')) { a = Math.max(a, +g.dataset.on || 0); if (+g.dataset.off) z = Math.min(z, +g.dataset.off); } return [a, z]; };
        const W = [...svg.querySelectorAll('rect')].filter((e) => !e.closest('defs,clipPath,mask') && dark(e) && getComputedStyle(e).opacity * getComputedStyle(e).fillOpacity > .9).map((e) => [e, box(e), time(e)]).filter(([e, r]) => r[2] - r[0] >= 200 && r[3] - r[1] >= 90);
        for (const e of svg.querySelectorAll('text.mono,.mono text')) { if (e.closest('defs') || !e.textContent.trim()) continue; const q = box(e), t = time(e), y = (q[1] + q[3]) / 2; if (q[2] - q[0] < 4 || dark(e)) continue; n++;      // dark letters stand on a white card
         
          const own = W.filter(([w, r, z]) => q[0] >= r[0] - 2 && q[0] <= r[2] && y > r[1] && y < r[3] && Math.min(t[1], z[1]) > Math.max(t[0], z[0])).sort((a, b) => (a[1][2] - a[1][0]) * (a[1][3] - a[1][1]) - (b[1][2] - b[1][0]) * (b[1][3] - b[1][1]));
          if (own.length && q[2] > own[0][1][2] - ROOM) out.push([i + 1, Math.round(q[2] - own[0][1][2]), e.textContent.trim().slice(0, 110)]); } });
      return [out, n]; }, [T, ROOM]); };
  await Promise.all([0, 1, 2].slice(0, Math.max(1, all)).map(async () => { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.setDefaultTimeout(120000);
    for (let j; (j = jobs.shift());) { try { const [L, n] = await one(p, j[1], j[0]); seen += n; const had = new Set(); for (const [s, o, t] of L) { const key = s + t; if (had.has(key)) continue; had.add(key); if (o > 0) bad++; console.log(`${j[0]} step ${s}: ${o > 0 ? o + ' units over the edge' : 'touches the edge'}: ${t}`); } } catch (e) { bad++; console.log(j[0] + ': ERROR ' + String(e).slice(0, 160)); } } }));
  await b.close(); console.log(`${all} films, ${seen} lines of code and terminal: ${bad} lines go over the edge`); process.exit(bad ? 1 : 0);
})();
