// page.cjs : for the checks of this folder. It opens the page (deck.html) of each film in Chrome, some at a time, and gives it to the check. The films come as NAME=WORKFOLDER.
const { chromium } = require('playwright-core'), fs = require('fs');
// films(tabs, async (page, name, work, times) => 'what is wrong' or '', { still: 1 = no movement, driver: 1 = the clock of the film })
exports.films = async (tabs, fn, o = {}) => {
  const b = await chromium.launch({ channel: 'chrome' }), jobs = process.argv.slice(2).map(a => [a.slice(0, a.indexOf('=')), a.slice(a.indexOf('=') + 1)]), all = jobs.length; let bad = 0;
  await Promise.all(Array.from({ length: Math.min(tabs, all) }, async () => { for (let j; (j = jobs.shift());) { const [name, W] = j, p = await b.newPage({ viewport: { width: 1280, height: 720 } }); p.setDefaultTimeout(120000);
    try { if (o.driver) await p.addInitScript({ path: __dirname + '/../video/driver.js' }); await p.goto('file://' + W + '/deck.html'); if (!o.driver) await p.waitForFunction(() => window.READY, { timeout: 60000 }); else await p.waitForTimeout(400);
      if (o.still) await p.addStyleTag({ content: '#stage *{transition:none!important}' }); const r = await fn(p, name, W, exports.times(W)); if (r) { bad++; console.log(name + ': ' + r) } } catch (e) { bad++; console.log(name + ': ERROR ' + String(e).slice(0, 200)) } await p.close() } }));
  await b.close(); if (!bad && !o.quiet) console.log('nothing found'); process.exit(bad ? 1 : 0) };
exports.times = W => { const d = W + '/draft.json', t = W + '/clip/timeline.json'; return JSON.parse(fs.readFileSync(fs.existsSync(d) ? d : t)).scenes };
