// stills.cjs WORKFOLDER OUTDIR [[step, sentence], ...] : the end of these sentences, one picture each: OUTDIR/0.png, 1.png ...
const { chromium } = require('playwright-core'), [, , W, dir, list] = process.argv, want = JSON.parse(list);
(async () => { const b = await chromium.launch({ channel: 'chrome' }), p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: .5 }), errs = [], end = () => p.evaluate(() => document.getAnimations().forEach(a => { try { a.finish() } catch (e) {} })); p.on('pageerror', e => errs.push(String(e).slice(0, 220)));
  await p.goto('file://' + W + '/deck.html'); await p.waitForFunction(() => window.READY, { timeout: 60000 }).catch(() => errs.push('the page does not start'));
  if (!errs.length) for (let n = 0; n < want.length; n++) { await p.evaluate(([s, q]) => DECK.set(s - 1, q, false), want[n]); await end(); await p.waitForTimeout(60); await end(); await p.screenshot({ path: `${dir}/${n}.png` }) }
  errs.forEach(e => console.log('ERROR ' + e)); await b.close(); process.exit(errs.length ? 1 : 0) })();
