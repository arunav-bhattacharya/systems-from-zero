// empty.cjs WORKFOLDER : the stage "empty" of cv.py. Cards that stand empty. For each card of 150 x 90 or more: the time from its entry to the first thing in its body. Over LIMIT s is a fault.
const { chromium } = require('playwright-core'), fs = require('fs'), LIMIT = +(process.env.LIMIT || 6);
(async () => {
  const b = await chromium.launch({ channel: 'chrome' }), W = process.argv[2]; let bad = 0;
  { const d = W + '/draft.json', T = JSON.parse(fs.readFileSync(fs.existsSync(d) ? d : W + '/clip/timeline.json')).scenes, p = await b.newPage({ viewport: { width: 1280, height: 720 } }); const errs = []; p.on('pageerror', e => errs.push(String(e.message).split('\n')[0].replace(/[";]/g, ' ').slice(0, 90)));
    await p.goto('file://' + W + '/deck.html'); await p.waitForFunction(() => window.READY, { timeout: 15000 }).catch(() => {});
    const out = await p.evaluate(([T, LIMIT]) => { const out = [];
      T.forEach((s, i) => { DECK.set(i, s.lines.length, false); document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} });
        const same = [...document.querySelectorAll('[id="s' + i + '"]')], svg = same.find(e => e.tagName === 'svg') || same[0]; if (same.length > 1) out.push([i + 1, 9, 'TWO THINGS WITH THE ID s' + i]); const k0 = svg.getBoundingClientRect(), u = k0.width / 1280 || 1, end = s.end;
        const at = g => { const k = +g.dataset.on; return (k < 1 ? s.start : (s.lines[k - 1] || { start: end }).start) + (+g.dataset.wait || 0) / 1000 }, off = g => { const k = +g.dataset.off; return k && s.lines[k - 1] ? s.lines[k - 1].start : end };
        const parts = [...svg.querySelectorAll('.part')], box = e => { const r = e.getBoundingClientRect(); return [(r.left - k0.left) / u, (r.top - k0.top) / u, (r.right - k0.left) / u, (r.bottom - k0.top) / u] };
        // a wrong trigger word stops the drawing of a step: nothing or only the title is there. A part with no time never comes
        if (/undefined/.test(svg.innerHTML)) out.push([i + 1, 9, 'A WRONG NAME (icon or word): undefined in the picture']);
        const seen = parts.filter(g => at(g) < end - .5), firstT = seen.length ? Math.min(...seen.map(at)) : end;
        if (firstT - s.start > 5) out.push([i + 1, +Math.max(9, firstT - s.start).toFixed(1), 'BLANK STEP']);
        const lost = parts.filter(g => !Number.isFinite(at(g))).length; if (lost) out.push([i + 1, 9, 'PARTS THAT NEVER COME: ' + lost]);
        const leaf = parts.map(g => [...g.querySelectorAll('text,path,circle,rect,ellipse,line,image,use')].filter(e => e.closest('.part') === g && !e.closest('defs')).map(e => [e, box(e)]));
        parts.forEach((g, n) => { for (const [e, r] of leaf[n]) { if (e.tagName !== 'rect') continue; const w = r[2] - r[0], h = r[3] - r[1]; if (w < 150 || h < 90 || w > 1150) continue;
          const f = getComputedStyle(e).fill.match(/[\d.]+/g); if (!f || f.length > 3 && +f[3] < .3 || Math.min(+f[0], +f[1], +f[2]) < 225) continue;          // white and pale cards
          const own = leaf[n].filter(([q, x]) => q.tagName === 'text' && q.textContent.trim() && x[0] >= r[0] - 2 && x[2] <= r[2] + 2 && x[1] >= r[1] - 2 && x[3] <= r[3] + 2), head = own.length ? Math.min(...own.map(x => x[1][3])) : r[1] + 8;
          const top = head - r[1] < 60 ? head + 2 : r[1] + 8, inside = x => { const cx = (x[0] + x[2]) / 2, cy = (x[1] + x[3]) / 2; return cx > r[0] && cx < r[2] && cy > top && cy < r[3] && x[2] - x[0] > 3 && (x[2] - x[0]) * (x[3] - x[1]) < .9 * w * h };
          if (own.some(([q, x]) => inside(x))) break;                                                                                                            // its own text is already there
          const a = at(g), z = off(g); let t = z; parts.forEach((q, m) => { if (m === n) return; const c = at(q); if (off(q) <= a) return; if (c < t && leaf[m].some(([y, x]) => inside(x) && !(y.tagName === 'rect' && getComputedStyle(y).fill === 'none' && getComputedStyle(y).stroke === 'none'))) t = Math.max(a, c) });
          if (t - a > LIMIT && t < z) out.push([i + 1, +(t - a).toFixed(1), (own[0] ? own[0][0].textContent.trim() : '(no title)').slice(0, 34), t >= z ? 'never filled' : '']); break } }) });
      return out }, [T, LIMIT]);
    [...new Set(errs)].forEach(e => out.push([0, 9, 'ERROR ' + e]));
    out.sort((x, y) => x[0] - y[0]).forEach(x => console.log(`  step ${x[0]}: "${x[2]}" stands empty for ${x[1]} s`));
    bad = out.length > 1 || out.some(x => x[1] > 8); if (!out.length) console.log('  no card stands empty');      // one card up to 8 s is accepted
  }
  await b.close(); process.exit(bad ? 1 : 0)
})();
