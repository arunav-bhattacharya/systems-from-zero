// tight.cjs NAME=WORKFOLDER .. : a text that touches the line under a card title, or the lower edge of its card, or that a highlight cuts. Measured from the capital letters, in units of 1280. MIN: fewer units are a fault (2). NEAR=6 also names labels that nearly touch a card
const MIN = +(process.env.MIN || 2);
require('./page.cjs').films(3, async (p, name, W, T) => { const out = await p.evaluate(([T, MIN, N]) => { const out = [];
      T.forEach((s, i) => { DECK.set(i, s.lines.length, false); document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} });
        const svg = [...document.querySelectorAll('[id="s' + i + '"]')].find(e => e.tagName === 'svg') || document.getElementById('s' + i); if (!svg) return; const k0 = svg.getBoundingClientRect(), u = k0.width / 1280 || 1, end = s.end;
        const box = e => { const r = e.getBoundingClientRect(); return [(r.left - k0.left) / u, (r.top - k0.top) / u, (r.right - k0.left) / u, (r.bottom - k0.top) / u] };
        const time = e => { let a = s.start, z = end; for (let g = e.closest('.part'); g; g = g.parentElement && g.parentElement.closest('.part')) { const k = +g.dataset.on, o = +g.dataset.off; a = Math.max(a, (k < 1 ? s.start : (s.lines[k - 1] || { start: end }).start) + (+g.dataset.wait || 0) / 1000); if (o && s.lines[o - 1]) z = Math.min(z, s.lines[o - 1].start) } return [a, z] };
        const all = [...svg.querySelectorAll('rect,path,line')].filter(e => !e.closest('defs')).map(e => [e, box(e)]).filter(([e, r]) => r[2] - r[0] >= 120);
        const sheets = all.filter(([e, r]) => e.tagName === 'rect' && r[3] - r[1] >= 80 && r[2] - r[0] < 1150 && /sheet/.test(e.getAttribute('class') || ''));
        const texts = [...svg.querySelectorAll('text')].filter(e => e.textContent.trim() && !e.closest('defs')).map(e => { const r = box(e), h = r[3] - r[1]; return [e, r, r[1] + .224 * h, r[1] + .741 * h] });
        // a label that touches or nearly touches a card, a window or another label (above, below or beside it)
        if (N) { const flat = [...svg.querySelectorAll('rect')].filter(e => !e.closest('defs') && !/hl/.test(e.getAttribute('class') || '')).map(e => [e, box(e)]).filter(([e, r]) => r[2] - r[0] >= 40 && r[3] - r[1] >= 24 && r[2] - r[0] < 1200);
          const isLab = ([e, r]) => r[3] - r[1] <= 52 && r[3] - r[1] >= 30 && texts.some(([t, q, cap, base]) => t.closest('.part') === e.closest('.part') && cap > r[1] && base < r[3] && q[0] >= r[0] && q[2] <= r[2]);
          const labs = flat.filter(isLab), cards = flat.filter(([e, r]) => r[3] - r[1] >= 60);
          for (const [e, r] of labs) for (const [c, q] of cards) { if (c === e) continue; const te = time(e), tc = time(c); if (Math.min(te[1], tc[1]) - Math.max(te[0], tc[0]) < .5) continue;
            const ox = Math.min(r[2], q[2]) - Math.max(r[0], q[0]), oy = Math.min(r[3], q[3]) - Math.max(r[1], q[1]); if (r[0] >= q[0] - 1 && r[2] <= q[2] + 1 && r[1] >= q[1] - 1 && r[3] <= q[3] + 1) continue;
            const g = ox > 8 ? Math.max(r[1] - q[3], q[1] - r[3]) : oy > 8 ? Math.max(r[0] - q[2], q[0] - r[2]) : 99; if (g < N) out.push([i + 1, (texts.find(([t, z]) => t.closest('.part') === e.closest('.part') && z[0] >= r[0] && z[2] <= r[2]) || [{ textContent: '?' }])[0].textContent.trim().slice(0, 34), g < 0 ? 'OVER a card' : 'close to a card', +g.toFixed(1)]) } }
        // a highlight band that cuts through the letters of a text (a text of two lines in a band for one line)
        const bands = [...svg.querySelectorAll('rect.hl')].map(e => [e, box(e)]).filter(([e, r]) => r[2] - r[0] >= 60 && r[3] - r[1] >= 14);
        for (const [c, r] of bands) { const tc = time(c); for (const [e, q, cap, base] of texts) { const te = time(e); if (Math.min(te[1], tc[1]) - Math.max(te[0], tc[0]) < .5) continue; const cx = (q[0] + q[2]) / 2; if (cx < r[0] || cx > r[2] || base - cap < 6) continue;
            if (cap < r[1] - 1 && base > r[1] + 2 || cap < r[3] - 2 && base > r[3] + 1) out.push([i + 1, e.textContent.trim().slice(0, 40), 'cut by a highlight band', +(cap < r[1] ? r[1] - cap : base - r[3]).toFixed(1)]) } }
        for (const [c, r] of sheets) { const tc = time(c);
          // the band or the line under the title: starts at the top of the sheet, or is a flat line in its first 70 units
          const lines = all.filter(([e, q]) => e !== c && Math.abs(q[0] - r[0]) < 30 && Math.abs(q[2] - r[2]) < 30 && q[3] - r[1] > 30 && q[3] - r[1] < 72 && (q[3] - q[1] < 3 || Math.abs(q[1] - r[1]) < 3));
          const y = lines.length ? Math.max(...lines.map(x => x[1][3])) : null;
          for (const [e, q, cap, base] of texts) { const te = time(e); if (Math.min(te[1], tc[1]) - Math.max(te[0], tc[0]) < .5) continue; if (q[0] < r[0] - 2 || q[2] > r[2] + 2 || q[2] - q[0] < 8) continue;
            if (y !== null && (cap + base) / 2 > y - 1 && base < r[3] && cap - y < MIN) out.push([i + 1, e.textContent.trim().slice(0, 40), 'under the title line', +(cap - y).toFixed(1)]);
            if ((cap + base) / 2 < r[3] && base > r[1] && r[3] - base < MIN) out.push([i + 1, e.textContent.trim().slice(0, 40), 'at the lower edge', +(r[3] - base).toFixed(1)]) } } });
      return out }, [T, MIN, +(process.env.NEAR || 0)]);
  const seen = {}; return out.filter(x => { const k = x.slice(0, 3).join(); return seen[k] ? 0 : (seen[k] = 1) }).map(x => `step ${x[0]} "${x[1]}" ${x[2]} ${x[3]}`).join('; ') });
