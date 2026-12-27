#!/usr/bin/env node
/* Draw and measure the stage of one lesson (the key "stage"): each step and each beat, wide and phone, light and dark.

   node site/stageshot.cjs conc-03 [out folder]

   Writes <out>/<id>-stage-light.png and <out>/<id>-stage-dark.png (look at them). Each sheet has the full stage of
   each step at rest, wide and phone, and then the drawing of each beat. It prints one line for each problem that it
   can measure in the browser:
     CUT       a label is out of the drawing, or its text is out of its card
     OVERLAP   two labels touch
     ONLINK    a label is on a link
     SMALL     a text under 12 px
     OFFCENTRE the drawing is not on its centre line (more than 12 units)
   The last line is "0 problems" when the stage is clean. It does not build the site and it does not write in web/.

   Needs Google Chrome and playwright-core. Set NODE_PATH to a node_modules folder that has it,
   for example: NODE_PATH=~/.cache/explainer-video/node_modules node site/stageshot.cjs conc-03 */
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const id = process.argv[2], out = process.argv[3] || path.join(ROOT, "build/figs");
if (!id) { console.log("usage: node site/stageshot.cjs <lesson id> [out folder]"); process.exit(2); }
const { chromium } = require("playwright-core");
// at most two checks at the same time on one computer: each one opens a browser with many pages
const os = require("os"), SLOTS = [1, 2].map((n) => path.join(os.tmpdir(), `stageshot-slot-${n}`));
const mine = () => SLOTS.some((s) => {
  try { fs.writeFileSync(s, String(process.pid), { flag: "wx" }); process.on("exit", () => { try { fs.unlinkSync(s); } catch {} }); return true; }
  catch { try { process.kill(+fs.readFileSync(s, "utf8") || 0, 0); } catch { try { fs.unlinkSync(s); } catch {} } return false; }
});
while (!mine()) Atomics.wait(new Int32Array(new SharedArrayBuffer(4)), 0, 0, 1000);
const L = JSON.parse(fs.readFileSync(path.join(ROOT, "content/lessons", id + ".json"), "utf8"));
if (!L.stage) { console.log(`${id} has no stage`); process.exit(2); }
const read = (f) => fs.readFileSync(path.join(ROOT, "site", f), "utf8");
const css = read("style.css") + read("stage/stage.css");
// a lesson with a film has the new soft 3D objects (site/film/stage/), as on its page
const FD = fs.readdirSync(path.join(ROOT, "site/film/stage")).filter((f) => /^things-.*\.js$/.test(f)).sort();
const js = (L.film ? ["film/stage/bundle.js", "film/stage/library.js", ...FD.map((f) => "film/stage/" + f), "stage/player.js"].map(read).join("\n;") : ["bundle.js", "library.js", ...fs.readdirSync(path.join(ROOT, "site/stage")).filter((f) => /^things-.*\.js$/.test(f)).sort(), "player.js"].map((f) => read("stage/" + f)).join("\n")).replace(/<\/script/g, "<\\/script");
const fonts = [["Inter", 400, "inter-400.woff2"], ["Inter", 500, "inter-500.woff2"], ["Inter", 600, "inter-600.woff2"], ["Inter", 700, "inter-700.woff2"],
  ["JetBrains Mono", 400, "jetbrains-mono-400.woff2"], ["JetBrains Mono", 600, "jetbrains-mono-600.woff2"]]
  .map(([f, w, file]) => `@font-face{font-family:'${f}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(ROOT, "site/fonts", file)).toString("base64")}) format('woff2')}`).join("");
// The labels are measured in the default face of the site (build.py, OriginDefaults): Playpen Sans at 350. STAGE_FONT=Inter STAGE_DTW=400 checks the old face.
const SF = process.env.STAGE_FONT || "Playpen Sans", SW = Number(process.env.STAGE_DTW || 350);
const sfLink = SF === "Inter" ? "" : `<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=${SF.replace(/ /g, "+")}:wght@100..800&display=block">`;
const page = (theme, width) => `<!doctype html><html data-theme="${theme}" style="--font-text:'${SF}',sans-serif;--font-display:'${SF}',sans-serif;--font-diagram:'${SF}',sans-serif;--dtw:${SW};--tw:${SW};--dw:700;--dt:1;--dlh:0;--ds:1"><meta charset="utf-8">${sfLink}<style>${fonts}${css}
  body{margin:0;padding:20px;font-size:16px;width:${width}px;box-sizing:content-box} .beat{margin:0 0 12px} .beat .ido-stage__canvas{padding:0}</style><body><div id="stage"></div><div id="beats"></div><script>${js}</script></body></html>`;
const sheet = (theme, shots) => `<!doctype html><html data-theme="${theme}"><meta charset="utf-8"><style>${css} body{margin:0;padding:16px;background:var(--paper)} h2{font:600 14px/1.4 system-ui;color:var(--ink);margin:18px 0 8px}
  .g{display:grid;gap:12px;align-items:start} img{width:100%;display:block}</style><body>${shots.map(([title, cols, imgs]) => `<h2>${title}</h2><div class="g" style="grid-template-columns:repeat(${cols},1fr)">${imgs.map((b) => `<img src="data:image/png;base64,${b.toString("base64")}">`).join("")}</div>`).join("")}</body></html>`;

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const problems = [];
  fs.mkdirSync(out, { recursive: true });
  for (const theme of ["light", "dark"]) {
    const shots = [];
    for (const [mode, width] of [["wide", 700], ["phone", 350]]) {
      const ctx = await browser.newContext({ viewport: { width: width + 40, height: 1400 }, deviceScaleFactor: 2, reducedMotion: "reduce" });
      const p = await ctx.newPage();
      p.on("pageerror", (e) => problems.push(`${mode} ERROR ${e}`));
      await p.setContent(page(theme, width));
      // a label is measured with the label font, so load each weight before the first drawing
      await p.evaluate((SF) => Promise.all([300, 400, 500, 600, 700].map((w) => document.fonts.load(w + " 12px \"" + SF + "\""))), SF);
      const beats = await p.evaluate(({ L, mode }) => {
        const S = L.stage;
        JWStage.mount(document.getElementById("stage"), S, { id: L.id, parts: L.sections.map((x) => x.h.replace(/`([^`]+)`/g, "<code>$1</code>")) });
        // the drawing of each beat, at rest
        const list = [];
        S.steps.forEach((st, s) => st.beats.forEach((_, b) => {
          const d = document.createElement("div"); d.className = "jw-stage ido-stage beat" + (mode === "phone" ? " is-phone" : ""); d.dataset.w = `step ${s + 1} beat ${b + 1} ${mode}`;
          d.innerHTML = '<div class="ido-stage__canvas"></div>'; document.getElementById("beats").appendChild(d);
          const sc = JWStage.scene(S, s, b, mode === "phone", false, `b${s}${b}`);
          d.firstChild.style.aspectRatio = sc.viewBox[2] + " / " + sc.viewBox[3]; IsoDiagram.Stage(d.firstChild, sc); list.push(d.dataset.w);
        }));
        return list;
      }, { L, mode });
      await p.waitForTimeout(300);
      if (theme === "light") {
        problems.push(...await p.evaluate(() => {
          const bad = [], hit = (a, b, g) => a.left < b.right + g && b.left < a.right + g && a.top < b.bottom + g && b.top < a.bottom + g;
          document.querySelectorAll("#beats .beat").forEach((one) => {
            const svg = one.querySelector("svg"), where = "stage " + one.dataset.w, frame = svg.getBoundingClientRect(), k = svg.viewBox.baseVal.width / frame.width;
            const pills = [...svg.querySelectorAll(".layer-over .ido-pill")].map((g) => ({ t: g.textContent.trim(), r: g.querySelector("rect").getBoundingClientRect(), x: g.querySelector("text").getBoundingClientRect() }));
            let lo = Infinity, hi = -Infinity;
            svg.querySelectorAll(".layer-ents > g, .layer-over .jw-name rect").forEach((e) => { const r = e.getBoundingClientRect(); if (r.width) { lo = Math.min(lo, r.left); hi = Math.max(hi, r.right); } });
            const off = ((lo - frame.left) - (frame.right - hi)) * k / 2;
            if (Math.abs(off) > 12) bad.push(`${where} OFFCENTRE the drawing is ${Math.round(Math.abs(off))} units to the ${off > 0 ? "right" : "left"}`);
            svg.querySelectorAll("text").forEach((t) => { const px = parseFloat(getComputedStyle(t).fontSize) / k; if (px < 11.9) bad.push(`${where} SMALL ${px.toFixed(1)}px: ${t.textContent}`); });
            pills.forEach((a, i) => {
              if (a.r.left < frame.left + 3 || a.r.right > frame.right - 3 || a.r.top < frame.top + 3 || a.r.bottom > frame.bottom - 3) bad.push(`${where} CUT '${a.t}' is out of the drawing`);
              if (a.x.left < a.r.left + 4 || a.x.right > a.r.right - 4) bad.push(`${where} CUT '${a.t}' has no room in its card`);
              pills.slice(i + 1).forEach((b) => { if (hit(a.r, b.r, 2)) bad.push(`${where} OVERLAP '${a.t}' and '${b.t}'`); });
              // a label on a link: sample the path of each link that is drawn
              svg.querySelectorAll(".layer-links path.ido-link").forEach((ln) => {
                const n = ln.getTotalLength(), m = svg.getScreenCTM();
                for (let d = 0; d <= n; d += 4) { const q = ln.getPointAtLength(d), x = q.x * m.a + m.e, y = q.y * m.d + m.f; if (x > a.r.left && x < a.r.right && y > a.r.top && y < a.r.bottom) { bad.push(`${where} ONLINK '${a.t}' is on a link`); break; } }
              });
            });
          });
          return bad;
        }));
      }
      const n = L.stage.steps.length, full = [], draw = [];
      for (let s = 0; s < n; s++) { await p.click(`#stage .ido-dots button[data-s="${s}"]`); await p.waitForTimeout(120);
        // a fact that does not show all its words
        if (theme === "light") problems.push(...await p.evaluate(({ s, mode }) => [...document.querySelectorAll("#stage .ido-chip")].filter((c) => { const f = c.getBoundingClientRect(), r = document.createRange(); r.selectNodeContents(c.querySelector(".ido-chip__value")); const q = r.getBoundingClientRect(); return q.right > f.right - 4 || q.bottom > f.bottom; }).map((c) => `stage step ${s + 1} ${mode} FACT cut: ${c.textContent}`), { s, mode }));
        full.push(await p.locator("#stage").screenshot()); }
      for (let i = 0; i < beats.length; i++) draw.push(await p.locator(`#beats .beat >> nth=${i}`).screenshot());
      shots.push([`${id}: the stage of each step at rest, ${mode}`, mode === "wide" ? 3 : 6, full], [`${id}: the drawing of each beat, ${mode} (${beats.length} beats)`, mode === "wide" ? 4 : 6, draw]);
      await ctx.close();
    }
    const p = await browser.newPage({ viewport: { width: 2000, height: 900 }, deviceScaleFactor: 1 });
    await p.setContent(sheet(theme, shots)); await p.screenshot({ path: path.join(out, `${id}-stage-${theme}.png`), fullPage: true }); await p.close();
  }
  await browser.close();
  problems.forEach((x) => console.log(x));
  console.log(`the stage of ${id} (${L.stage.steps.length} steps) drawn to ${out}`);
  console.log(`${problems.length} problems`);
  process.exit(problems.length ? 1 : 0);
})();
