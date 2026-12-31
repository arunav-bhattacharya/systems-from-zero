#!/usr/bin/env node
/* framecheck.cjs: play each sentence of each scene of a video deck and measure the frame.
   Usage:  node framecheck.cjs deck.html [--stills DIR] [--chrome PATH]
   Needs Google Chrome and puppeteer-core or playwright-core (set NODE_PATH to a node_modules folder that has one).
   Prints one line for each problem:  s<scene> b<sentence> CODE message   (the scene and the sentence count from 1, as in
   data-now; b0 is the start of the scene, before the voice; "deck" in place of the scene means the full deck). Ends with "N problems". Exit code 1 when N is not 0.
   With --stills it writes DIR/sNN-bN.png for each sentence and DIR/sheet.png with all stills small. */
'use strict';
const fs = require('fs'), path = require('path'), { pathToFileURL } = require('url');

const W = 1280, H = 720;
const args = process.argv.slice(2);
const opt = (name) => { const i = args.indexOf(name); return i >= 0 ? args[i + 1] : null; };
const deck = args.find((a, i) => !a.startsWith('--') && !['--stills', '--chrome'].includes(args[i - 1]));
if (!deck || !fs.existsSync(deck)) { console.error('Usage: node framecheck.cjs deck.html [--stills DIR] [--chrome PATH]'); process.exit(2); }
const stills = opt('--stills');

function findLib() {
  for (const name of ['playwright-core', 'puppeteer-core', process.env.PPTR].filter(Boolean)) {
    try { return { name: path.basename(name), mod: require(name) }; } catch (e) { /* try the next one */ }
  }
  console.error('No browser library. Install one, for example:  npm install --prefix ~/.cache/explainer-video puppeteer-core\n' +
    'then run with  NODE_PATH=~/.cache/explainer-video/node_modules');
  process.exit(2);
}
function findChrome() {
  const list = [opt('--chrome'), process.env.CHROME, '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome', '/usr/bin/chromium', '/usr/bin/chromium-browser'].filter(Boolean);
  return list.find((p) => fs.existsSync(p)) || null;
}

/* Runs in the page: start sentence `beat` of scene `i` in the same way as the renderer, then measure the frame. */
function frame({ i, beat, W, H }) {
  const list = [...document.querySelectorAll('[data-say]')], S = list[i], out = [];
  const fire = (el, type, detail) => el.dispatchEvent(new CustomEvent(type, { bubbles: true, detail }));
  if (window.__cur !== i) {
    const prev = list[window.__cur];
    if (prev) { prev.removeAttribute('data-beat'); fire(prev, 've:leave', { scene: window.__cur }); }
    window.__cur = i;
  }
  S.setAttribute('data-beat', Array.from({ length: beat + 1 }, (_, n) => n).join(' '));
  fire(S, 've:beat', { scene: i, beat });
  void S.getBoundingClientRect();

  const add = (code, msg) => out.push(code + ' ' + msg);
  const px = (n) => Math.round(n);
  const label = (el) => { const t = (el.textContent || '').trim().replace(/\s+/g, ' '); return t ? '"' + t.slice(0, 40) + '"' : '<' + el.tagName.toLowerCase() + (el.getAttribute('class') ? '.' + el.getAttribute('class').split(/\s+/).join('.') : '') + '>'; };
  const eff = (el) => { let o = 1; for (let n = el; n && n.nodeType === 1; n = n.parentElement) o *= parseFloat(getComputedStyle(n).opacity); return o; };
  const alpha = (c) => { if (!c || c === 'none' || c === 'transparent') return 0; const m = c.match(/rgba?\(([^)]+)\)/); if (!m) return 1; const p = m[1].split(/[,\s/]+/).filter(Boolean); return p.length > 3 ? parseFloat(p[3]) : 1; };
  const shown = (el) => { const cs = getComputedStyle(el); if (cs.display === 'none' || cs.visibility === 'hidden') return false; const r = el.getBoundingClientRect(); return (r.width > 0.5 || r.height > 0.5) && eff(el) > 0.05; };
  const isText = (el) => el.tagName.toLowerCase() === 'text' || (!(el instanceof SVGElement) && [...el.childNodes].some((n) => n.nodeType === 3 && n.textContent.trim()));
  const painted = (el) => {
    if (!shown(el)) return false;
    if (isText(el)) return true;
    const cs = getComputedStyle(el);
    if (el instanceof SVGElement) return alpha(cs.fill) > 0 || (alpha(cs.stroke) > 0 && parseFloat(cs.strokeWidth) > 0);
    return alpha(cs.backgroundColor) > 0;
  };
  const SHAPES = 'rect,circle,ellipse,line,polyline,polygon,path,image,use';
  const texts = [...S.querySelectorAll('*')].filter((el) => isText(el) && el.tagName.toLowerCase() !== 'tspan' && shown(el));
  const shapes = [...S.querySelectorAll(SHAPES)].filter((el) => !el.closest('defs,[data-bg]') && painted(el));
  const boxes = [...S.querySelectorAll('*')].filter((el) => !(el instanceof SVGElement) && !isText(el) && !el.closest('[data-bg]') && painted(el) && el !== S);

  // FONT, SMALL, SAFE, LONG
  for (const el of texts) {
    const cs = getComputedStyle(el), r = el.getBoundingClientRect();
    const fam = cs.fontFamily.split(',')[0].trim().replace(/["']/g, '');
    if (!el.closest('pre,code,.code') && !/^Inter( Variable)?$/i.test(fam)) add('FONT', label(el) + ' uses ' + fam + ', not Inter');
    const scale = el instanceof SVGElement && el.getScreenCTM ? Math.abs(el.getScreenCTM().a) : 1, size = parseFloat(cs.fontSize) * scale;
    if (size < 15) add('SMALL', label(el) + ' is ' + size.toFixed(1) + ' px; the smallest size is 15 px');
    if (r.left < 63.5 || r.right > W - 63.5 || r.top < 47.5 || r.bottom > H - 111.5)
      add('SAFE', label(el) + ' is out of the safe area (x ' + px(r.left) + ' to ' + px(r.right) + ', y ' + px(r.top) + ' to ' + px(r.bottom) + '; allowed x 64 to ' + (W - 64) + ', y 48 to ' + (H - 112) + ')');
    const words = (el.textContent || '').trim().split(/\s+/).filter(Boolean).length;
    if (words > 8 && !el.closest('.title,.big,[data-title],pre,code,.code')) add('LONG', label(el) + ' has ' + words + ' words; a text in the frame has 8 or fewer');
  }

  // CUT, OFFCENTRE
  const all = [...texts, ...shapes, ...boxes];
  let minX = Infinity, maxX = -Infinity;
  for (const el of all) {
    const r = el.getBoundingClientRect();
    if (r.left < -1 || r.right > W + 1 || r.top < -1 || r.bottom > H + 1) add('CUT', label(el) + ' goes out of the frame');
    minX = Math.min(minX, r.left); maxX = Math.max(maxX, r.right);
  }
  if (all.length && Math.abs(minX - (W - maxX)) > 16)
    add('OFFCENTRE', 'left margin ' + px(minX) + ' px, right margin ' + px(W - maxX) + ' px: the frame is off centre by ' + px(Math.abs(minX - (W - maxX)) / 2) + ' px');

  // MIRROR
  const parts = [...S.querySelectorAll('.part')].filter(shown);
  const geo = parts.filter((p) => !p.hasAttribute('data-free')).map((p) => { const r = p.getBoundingClientRect(); return { p, cx: r.left + r.width / 2, cy: r.top + r.height / 2, w: r.width }; });
  for (const a of geo) {
    if (Math.abs(a.cx - W / 2) <= 8) continue;
    const mate = geo.find((b) => b !== a && Math.abs(b.cx - (W - a.cx)) <= 12 && Math.abs(b.cy - a.cy) <= 12 && Math.abs(b.w - a.w) <= 12);
    if (!mate) add('MIRROR', label(a.p) + ' (centre x ' + px(a.cx) + ', y ' + px(a.cy) + ', width ' + px(a.w) + ') has no partner at x ' + px(W - a.cx) + ' and is not on the centre line');
  }

  // NOW, FAINT, LOUD
  const nows = parts.filter((p) => p.classList.contains('now'));
  if (!S.hasAttribute('data-nohl')) {
    if (nows.length === 0) add('NOW', 'no part is in speech at this sentence (give one part data-now="' + Math.max(1, beat) + '", or give the scene data-nohl)');
    else if (nows.length > 2 || (nows.length === 2 && !nows.every((p) => p.hasAttribute('data-pair')))) add('NOW', nows.length + ' parts are in speech; one is allowed (two with data-pair)');
  }
  if (nows.length) {
    for (const p of nows) if (eff(p) < 0.95) add('FAINT', label(p) + ' is in speech with opacity ' + eff(p).toFixed(2));
    for (const p of parts) {
      if (p.classList.contains('now')) continue;
      const o = eff(p);
      if (o < 0.3) add('LOUD', 'the rest is almost gone: ' + label(p) + ' has opacity ' + o.toFixed(2) + ' (keep 0.3 to 0.6)');
      if (o > 0.6) add('FAINT', 'the rest is too near the highlight: ' + label(p) + ' has opacity ' + o.toFixed(2) + ' (keep 0.3 to 0.6)');
    }
  }
  for (const p of nows) {
    for (const el of [p, ...p.querySelectorAll('*')]) {
      const cs = getComputedStyle(el);
      if (cs.filter && cs.filter !== 'none') add('LOUD', label(el) + ' has a filter (glow or shadow)');
      if (cs.boxShadow && cs.boxShadow !== 'none') add('LOUD', label(el) + ' has a shadow');
      const m = cs.transform && cs.transform.match(/^matrix\(([^,]+),/);
      if (m && Math.abs(parseFloat(m[1]) - 1) > 0.001) add('LOUD', label(el) + ' changes size');
    }
    const loops = p.getAnimations ? p.getAnimations({ subtree: true }).filter((a) => a.effect && a.effect.getComputedTiming().iterations === Infinity) : [];
    if (loops.length) add('LOUD', label(p) + ' has an animation that does not end (blink or pulse)');
  }

  // ACCENT
  const probe = document.body.appendChild(document.createElement('i'));
  probe.style.color = 'var(--accent)';
  const accent = getComputedStyle(document.documentElement).getPropertyValue('--accent').trim() ? getComputedStyle(probe).color : null;
  probe.remove();
  if (accent) for (const el of [...shapes, ...boxes, ...texts]) {
    const cs = getComputedStyle(el);
    if ([cs.fill, cs.stroke, cs.backgroundColor, cs.color].includes(accent) && !el.closest('.part.now'))
      if (!(isText(el) && cs.fill !== accent && cs.color === accent && el instanceof SVGElement)) add('ACCENT', label(el) + ' has the accent colour, but it is not in speech');
  }

  // OVERLAP, CARDS
  const hit = (a, b) => Math.min(a.right, b.right) - Math.max(a.left, b.left) > 2 && Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top) > 2;
  for (let a = 0; a < texts.length; a++) for (let b = a + 1; b < texts.length; b++) {
    if (texts[a].contains(texts[b]) || texts[b].contains(texts[a])) continue;
    if (hit(texts[a].getBoundingClientRect(), texts[b].getBoundingClientRect())) add('OVERLAP', label(texts[a]) + ' and ' + label(texts[b]) + ' overlap');
  }
  const cards = [...S.querySelectorAll('.card')].filter(shown);
  for (let a = 0; a < cards.length; a++) for (let b = a + 1; b < cards.length; b++) {
    const A = cards[a].getBoundingClientRect(), B = cards[b].getBoundingClientRect();
    const dx = Math.max(0, A.left - B.right, B.left - A.right), dy = Math.max(0, A.top - B.bottom, B.top - A.bottom), gap = Math.hypot(dx, dy);
    if (gap < 6) add('CARDS', 'two label cards are ' + gap.toFixed(1) + ' px apart (keep 6 px or more), near x ' + px(A.left) + ', y ' + px(A.top));
  }
  return out;
}

/* Runs in the page: is Inter available? Compare the width of a text in Inter with its width in two fallback fonts. */
async function interLoaded() {
  await Promise.all(['400', '500', '600', '700'].map((w) => document.fonts.load(w + ' 24px Inter').catch(() => null)));
  await document.fonts.ready;
  const c = document.createElement('canvas').getContext('2d'), t = 'The quick brown fox 0123456789 mmmiiiWWW';
  const width = (f) => { c.font = '600 40px ' + f; return c.measureText(t).width; };
  return width('Inter, monospace') !== width('monospace') && width('Inter, serif') !== width('serif');
}

function saying(line) {
  const out = [], words = line.trim().split(/\s+/).length;
  if (words > 20) out.push('SAY the sentence has ' + words + ' words; 20 is the limit: "' + line.slice(0, 50) + '..."');
  if (/\d/.test(line)) out.push('SAY the sentence has digits; write numbers as words for the voice: "' + line.slice(0, 50) + '"');
  if (/^(Here is|There is|That is|It is|Let us)\b/i.test(line.trim())) out.push('SAY the voice shortens the start of "' + line.slice(0, 30) + '..."; start with the subject');
  if (/\b(week|day|lesson)\s+(\d+|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve|thirteen|fourteen|fifteen)\b/i.test(line) || /\b(last|next|previous)\s+lesson\b/i.test(line))
    out.push('SAY the sentence says where the video sits in a series; name the other lesson by its title: "' + line.slice(0, 50) + '"');
  return out;
}

(async () => {
  const lib = findLib(), chrome = findChrome();
  let browser, page;
  if (lib.name === 'playwright-core') {
    browser = await lib.mod.chromium.launch(chrome ? { executablePath: chrome } : {});
    page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  } else {
    if (!chrome) { console.error('Google Chrome not found. Give its path with --chrome or in CHROME.'); process.exit(2); }
    browser = await lib.mod.launch({ executablePath: chrome, headless: true, args: ['--hide-scrollbars'] });
    page = await browser.newPage();
    await page.setViewport({ width: W, height: H, deviceScaleFactor: 1 });
  }
  const found = new Map();   // "scene|line" -> sentence numbers
  const note = (scene, beat, line) => { const k = scene + '|' + line; if (!found.has(k)) found.set(k, []); found.get(k).push(beat); };
  try {
    await page.goto(pathToFileURL(path.resolve(deck)).href, { waitUntil: 'load' });
    // No wait for a transition: each state shows at once. An animation that loops still counts as a loop.
    await page.addStyleTag({ content: '*,*::before,*::after{transition-duration:0s!important;transition-delay:0s!important;animation-duration:1ms!important;animation-delay:0s!important}' });
    if (!(await page.evaluate(interLoaded))) note(0, 0, 'FONT Inter did not load. Check the <link> in the head, or put InterVariable.woff2 in a fonts folder next to the deck.');
    const scenes = await page.evaluate(() => [...document.querySelectorAll('[data-say]')].map((s) => s.dataset.say.trim().split(/(?<=[.!?])\s+/).filter(Boolean)));
    if (!scenes.length) { console.error(path.basename(deck) + ' has no <section data-say> scene.'); process.exit(2); }
    if (stills) fs.mkdirSync(stills, { recursive: true });
    const shots = [];
    for (let i = 0; i < scenes.length; i++) {
      const lines = scenes[i].length ? scenes[i] : [''];
      // The renderer starts a scene with beat 0 (about 0.5 s with no voice), then sentence N starts at beat N, counted from 1.
      for (let beat = 0; beat <= lines.length; beat++) {
        if (beat) for (const l of saying(lines[beat - 1])) note(i + 1, beat, l);
        for (const l of await page.evaluate(frame, { i, beat, W, H })) note(i + 1, beat, l);
        if (stills && beat) {
          await new Promise((r) => setTimeout(r, 60));
          const name = 's' + String(i + 1).padStart(2, '0') + '-b' + beat + '.png';
          await page.screenshot({ path: path.join(stills, name) });
          shots.push({ name, text: lines[beat - 1] });
        }
      }
    }
    if (stills) {
      const esc = (s) => s.replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
      const html = '<!doctype html><meta charset="utf-8"><style>body{margin:16px;background:#fff;font:12px/1.3 -apple-system,sans-serif;color:#222;display:grid;grid-template-columns:repeat(4,320px);gap:14px}' +
        'figure{margin:0}img{display:block;width:320px;height:180px;border:1px solid #bbb}figcaption{margin-top:3px;height:32px;overflow:hidden}</style>' +
        shots.map((s) => '<figure><img src="' + esc(s.name) + '"><figcaption><b>' + esc(s.name.replace('.png', '')) + '</b> ' + esc(s.text) + '</figcaption></figure>').join('');
      const sheet = path.join(stills, 'sheet.html');
      fs.writeFileSync(sheet, html);
      if (page.setViewportSize) await page.setViewportSize({ width: 4 * 320 + 3 * 14 + 32, height: 400 }); else await page.setViewport({ width: 4 * 320 + 3 * 14 + 32, height: 400, deviceScaleFactor: 1 });
      await page.goto(pathToFileURL(path.resolve(sheet)).href, { waitUntil: 'load' });
      await page.screenshot({ path: path.join(stills, 'sheet.png'), fullPage: true });
      fs.unlinkSync(sheet);
      console.log(shots.length + ' stills and sheet.png in ' + stills);
    }
  } finally {
    // Do not wait for a close call that does not end: a helper process of Chrome can hold it open.
    await Promise.race([browser.close().catch(() => {}), new Promise((r) => setTimeout(r, 5000))]);
  }
  for (const [k, beats] of found) { const [scene, line] = [k.slice(0, k.indexOf('|')), k.slice(k.indexOf('|') + 1)]; console.log((scene === '0' ? 'deck' : 's' + scene + ' b' + beats.join(',')) + ' ' + line); }
  console.log(found.size + ' problems');
  process.exit(found.size ? 1 : 0);
})().catch((e) => { console.error(e && e.stack || e); process.exit(2); });
