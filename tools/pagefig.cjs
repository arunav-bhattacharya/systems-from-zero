// node tools/pagefig.cjs <lesson> <out folder> [selector]: one figure on the local page, wide and phone, light and dark
const { chromium } = require('playwright-core'); const fs = require('fs');
(async () => {
  const [id, out, sel = '.fig2:has(svg.o-svg)'] = process.argv.slice(2); fs.mkdirSync(out, { recursive: true });
  const b = await chromium.launch({ channel: 'chrome' });
  for (const [n, w, h] of [['wide', 1280, 900], ['phone', 390, 844]]) for (const c of ['light', 'dark']) {
    const p = await b.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 2 }); const errs = [];
    p.on('console', (m) => m.type() === 'error' && errs.push(m.text())); p.on('pageerror', (e) => errs.push(String(e)));
    await p.goto('http://localhost:' + (process.env.SHIP_PORT || 8765) + '/#' + id); await p.evaluate((t) => document.documentElement.setAttribute('data-theme', t), c);
    await p.waitForSelector(sel, { state: 'attached' }); await p.waitForTimeout(900);
    const f = p.locator(sel).first(); await f.scrollIntoViewIfNeeded(); await f.screenshot({ path: `${out}/${id}-${n}-${c}.png` });
    const m = await f.evaluate((e) => { const r = e.getBoundingClientRect(), q = e.closest('section')?.querySelector('p')?.getBoundingClientRect(); return { fig: [Math.round(r.left), Math.round(r.right)], p: q && Math.round(q.right), sideways: document.documentElement.scrollWidth > innerWidth }; });
    console.log(id, n, c, JSON.stringify(m), 'errors', errs.length, errs[0] || ''); await p.close();
  }
  await b.close();
})();
