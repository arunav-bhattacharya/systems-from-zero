// narrow.cjs WORK ... : all texts that are too wide for their card, at one time. WORK is the work folder of a video with its deck.html (cv.py DIR build).
// The deck itself stops at the first one. Use it after a change of the font or of the words: NODE_PATH=... node engine/narrow.cjs .work/story/LID
const { chromium } = require('playwright-core'), fs = require('fs'), path = require('path');
(async () => { const b = await chromium.launch({ channel: 'chrome' });
  for (const w of process.argv.slice(2)) { const d = path.resolve(w); let h = fs.readFileSync(d + '/deck.html', 'utf8');
    h = h.replace(/if \(([^{};]*?) > ([\w.]+)\) throw new Error\(('[^']*too (?:narrow|wide)[^']*' \+ [^)]*(?:\([^)]*\))?[^)]*)\)/g, (m, a, x, s) => `if (${a} > ${x}) console.warn('NAR ' + ${s} + ' | need ' + Math.ceil(${a}) + ' has ' + ${x})`).replace(/throw new Error\(/g, "console.warn('ERR ' + ");
    const f = d + '/deck-narrow.html'; fs.writeFileSync(f, h); const p = await b.newPage({ viewport: { width: 1280, height: 720 } }), S = new Set();
    p.on('console', m => { const t = m.text(); if (/^(NAR|ERR)/.test(t)) S.add(t); }); p.on('pageerror', e => S.add('PAGE ' + e.message.slice(0, 200)));
    await p.goto('file://' + f); await p.waitForFunction(() => window.READY, { timeout: 20000 }).catch(() => S.add('not ready')); await p.waitForTimeout(500);
    console.log(path.basename(d) + ': ' + S.size + ' too wide'); S.forEach(x => console.log('  ' + x)); await p.close(); fs.unlinkSync(f); }
  await b.close(); })();
