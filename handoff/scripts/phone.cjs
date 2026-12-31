const { chromium, devices } = require('playwright-core'); const U = 'https://sample-systems-from-zero.ai-arunav.workers.dev/#txn-07', D = process.env.TMPDIR + '/ph/'; require('fs').mkdirSync(D, { recursive: true });
(async () => {
  const b = await chromium.launch({ channel: 'chrome' }), c = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 2, isMobile: true, hasTouch: true, userAgent: devices['iPhone 14'].userAgent }), p = await c.newPage(), E = [];
  p.on('pageerror', (e) => E.push(e.message)); p.on('console', (m) => m.type() === 'error' && E.push(m.text())); p.on('response', (r) => r.status() >= 400 && E.push(r.status() + ' ' + r.url()));
  await p.goto(U); await p.waitForSelector('main h1'); await p.waitForTimeout(1500);
  const o = {}; o.side = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth); o.h1 = await p.textContent('main h1'); o.font = await p.evaluate(() => { const e = document.querySelector('.codebox pre, .codebox code'); return e && getComputedStyle(e).fontFamily.slice(0, 60); });
  await p.screenshot({ path: D + '1-top.png' });
  const v = await p.$('.cvid__frame video, .cvid video'); o.video = !!v; await v.scrollIntoViewIfNeeded(); await p.waitForTimeout(500); await p.screenshot({ path: D + '2-film.png' });
  // play, and jump over a cut of two pieces
  o.play = await v.evaluate(async (e) => { e.muted = true; await e.play(); await new Promise((r) => setTimeout(r, 3500)); return [e.currentTime.toFixed(1), e.duration.toFixed(1), e.videoWidth, e.playbackRate, e.textTracks.length]; });
  o.jump = await v.evaluate(async (e) => { const out = []; for (const t of [219, 480, 787, 960]) { e.currentTime = t; await new Promise((r) => { const f = () => { e.removeEventListener('seeked', f); r(); }; e.addEventListener('seeked', f); setTimeout(r, 9000); }); await new Promise((r) => setTimeout(r, 900)); out.push(t + '>' + e.currentTime.toFixed(1)); } return out; });
  await p.waitForTimeout(300); await p.screenshot({ path: D + '3-play.png' }); await v.evaluate((e) => e.pause());
  o.parts = await p.evaluate(() => [...document.querySelectorAll('main button, main a')].filter((e) => /Watch this part/.test(e.textContent)).map((e) => e.textContent.trim()));
  // the picture to go into
  const z = await p.$('.zoom'); await z.scrollIntoViewIfNeeded(); await p.waitForTimeout(300); await (await z.$('.zstops button[data-z="wal"]')).tap(); await p.waitForTimeout(1500); await z.screenshot({ path: D + '4-zoom.png' });
  const s = p.locator('.stage, .jwstage, [class*=stage]').first(); await s.scrollIntoViewIfNeeded().catch(() => 0); await p.waitForTimeout(600); await p.screenshot({ path: D + '5-stage.png' });
  o.listen = await p.evaluate(() => { const a = document.querySelector('.listen'); return a ? a.textContent.trim().replace(/\s+/g, ' ').slice(0, 80) : 'none'; });
  o.old = await p.evaluate(() => /Older videos of this lesson/.test(document.body.textContent)); o.errors = E; console.log(JSON.stringify(o, null, 1)); await b.close();
})().catch((e) => { console.log('STOP', e.message); process.exit(1); });
