// WIDTH=1280 node tools/phonecut.cjs looks at the wide page in place of the phone.
// node tools/phonecut.cjs [lesson ...]: builds all pages into a folder of its own, opens each one at the width of a phone, and lists the code and terminal blocks whose lines go out of sight at the right (more than 2 letters).
const { chromium } = require('playwright-core'), fs = require('fs'), path = require('path'), os = require('os'), cp = require('child_process'), http = require('http'), { need, IDS } = require('./lessons.cjs');
(async () => {
  const named = need(process.argv.slice(2)), T = fs.mkdtempSync(path.join(os.tmpdir(), 'sfz-cut-')), W = path.join(T, 'web');
  const b0 = cp.spawnSync('python3', [path.join(__dirname, 'minisite.py'), T, ...named], { encoding: 'utf8' }); const ids = named.length ? named : IDS;
  const gone = ids.filter((i) => !fs.existsSync(path.join(W, 'lessons', i + '.json'))); if (gone.length) { console.log((b0.stdout + b0.stderr).trim().split('\n').slice(-12).join('\n')); console.log('NO PAGE for ' + gone.join(' ') + ', so nothing was measured'); fs.rmSync(T, { recursive: true, force: true }); process.exit(1); }
  const TY = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.svg': 'image/svg+xml' };
  const srv = http.createServer((q, r) => { let f = path.join(W, decodeURIComponent(q.url.split('?')[0])); if (f.endsWith('/')) f += 'index.html'; if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TY[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f)); });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok)); const b = await chromium.launch({ channel: 'chrome' }); let n = 0;
  const one = async (p, id) => {
    await p.goto(`http://127.0.0.1:${srv.address().port}/#${id}`); await p.reload(); await p.waitForSelector('main h1'); await p.waitForTimeout(700);
    const L = await p.evaluate(() => [...document.querySelectorAll('main pre')].filter((e) => e.scrollWidth > e.clientWidth + 18 && e.offsetWidth).map((e) => {
      const box = e.closest('.codebox') || e, term = !!e.closest('.term, .tty') || /term/i.test(box.className) || /^(Terminal|bash|console|text)$/i.test((box.querySelector('.nm') || {}).textContent || ''), ch = 7.6;
      const lines = (e.querySelector('code') || e).innerText.split('\n'), max = lines.reduce((a, l) => l.length > a.length ? l : a, ''); return { cls: box.className.slice(0, 40), name: (box.querySelector('.nm') || {}).textContent || '', over: e.scrollWidth - e.clientWidth, max, term, where: (e.closest('section, article, details') || {}).id || '' }; }));
    for (const x of L) { n++; console.log(`${id}\t${x.over}px\t${x.cls}\t${x.name}\t${x.where}\t${x.max.trim().slice(0, 100)}`); }
  };
  const Q = [...ids]; await Promise.all([0, 1, 2].map(async () => { const p = await b.newPage({ viewport: { width: +(process.env.WIDTH || 390), height: 2000 } }); while (Q.length) { const id = Q.shift(); try { await one(p, id); } catch (e) { console.log(id + '\tERROR ' + String(e).slice(0, 80)); } } }));
  await b.close(); srv.close(); fs.rmSync(T, { recursive: true, force: true }); console.log(`${ids.length} pages, ${n} blocks`);
})();
