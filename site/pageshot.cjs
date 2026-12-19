// Take pictures of a lesson page of the local preview (http://localhost:8765), for a before and after.
// Usage: NODE_PATH=~/.cache/explainer-video/node_modules node site/pageshot.cjs <lesson id> <out folder> [tag]
// Makes <tag>-<id>-wide-light.png, -wide-dark.png (1280 px) and -phone-light.png, -phone-dark.png (390 px).
// Each picture is the page from the top of part 1, three screens tall.
const { chromium } = require('playwright-core');
(async () => {
  const [id, out, tag = 'shot'] = process.argv.slice(2);
  const browser = await chromium.launch({ channel: 'chrome' });
  for (const [name, w, h] of [['wide', 1280, 900], ['phone', 390, 844]]) {
    for (const scheme of ['light', 'dark']) {
      const page = await browser.newPage({ viewport: { width: w, height: h }, colorScheme: scheme, deviceScaleFactor: name === 'phone' ? 2 : 1 });
      await page.goto(`http://localhost:8765/?t=${Date.now()}#${id}`);
      await page.waitForSelector('main h1');
      await page.waitForTimeout(900);
      const clip = await page.evaluate((hh) => {
        const m = document.querySelector('main'); const full = document.documentElement.scrollHeight;
        return { x: 0, y: 0, width: innerWidth, height: Math.min(full, hh * 4) };
      }, h);
      await page.screenshot({ path: `${out}/${tag}-${id}-${name}-${scheme}.png`, fullPage: true, clip });
      await page.close();
    }
  }
  await browser.close();
})();
