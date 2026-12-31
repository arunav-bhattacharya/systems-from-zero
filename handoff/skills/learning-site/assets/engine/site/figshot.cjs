#!/usr/bin/env node
/* Draw and measure the figures of one format 2 lesson: wide and phone, light and dark.

   node site/figshot.cjs conc-03 [out folder]

   Writes <out>/<id>-light.png and <out>/<id>-dark.png (look at them), and prints one line for each
   problem that it can measure in the browser:
     CUT      a text or a shape is out of the drawing
     OVERLAP  two texts are closer than 3 px
     SMALL    a text under 12 px
     OFFCENTRE the drawing is not on its centre line (more than 12 units)
   The last line is "0 problems" when the figures are clean.

   Needs Google Chrome and playwright-core. Set NODE_PATH to a node_modules folder that has it,
   for example: NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs conc-03 */
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const id = process.argv[2], out = process.argv[3] || path.join(ROOT, "build/figs");
if (!id) { console.log("usage: node site/figshot.cjs <lesson id> [out folder]"); process.exit(2); }
const { chromium } = require("playwright-core");
const L = JSON.parse(fs.readFileSync(path.join(ROOT, "content/lessons", id + ".json"), "utf8"));
const css = fs.readFileSync(path.join(ROOT, "site/style.css"), "utf8");
const { figTint } = require("./figtint.js");
const fonts = [["Inter", 400, "inter-400.woff2"], ["Inter", 500, "inter-500.woff2"], ["Inter", 600, "inter-600.woff2"], ["Inter", 700, "inter-700.woff2"],
  ["JetBrains Mono", 400, "jetbrains-mono-400.woff2"], ["JetBrains Mono", 600, "jetbrains-mono-600.woff2"]]
  .map(([f, w, file]) => `@font-face{font-family:'${f}';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(ROOT, "site/fonts", file)).toString("base64")}) format('woff2')}`).join("");
// The legend of a scene has its look in a phone-only media rule of the site. This page is wide, so it uses those rules with no media rule.
const legendCss = css.split("\n").filter((l) => /^\s+\.fig2 \.o-legend/.test(l)).join("\n");
const esc = (s) => String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/`([^`]+)`/g, "<code>$1</code>");
const figs = L.sections.map((s, i) => [i, s.figure]).filter(([, f]) => f && f.title);
const body = figs.map(([i, f]) => `<div class="one" data-i="${i}">
  <figure class="fig2" style="width:700px"><div class="ft"><b>FIG ${String(i + 1).padStart(2, "0")}</b><span>${esc(f.title)}</span></div><p class="fl">${esc(f.lead)}</p>
    <div class="svg wide" data-kind="wide">${figTint(f.svg)}</div><figcaption>${esc(f.caption)}</figcaption></figure>
  <figure class="fig2" style="width:350px"><div class="svg phone" data-kind="phone">${figTint(f.phone)}</div>${f.legend ? `<ol class="o-legend">${f.legend.map((x) => `<li${x.on ? ' class="is-on"' : ""}><i>${x.n}</i>${esc(x.text)}</li>`).join("")}</ol>` : ""}</figure></div>`).join("");
const page = (theme) => `<!doctype html><html data-theme="${theme}" style="--font-text:'Inter',sans-serif;--font-display:'Inter',sans-serif;--font-diagram:'Inter',sans-serif;--dw:700;--dt:1;--dlh:0;--ds:1"><meta charset="utf-8"><style>${fonts}${css}
  ${legendCss}
  body{padding:24px;font-size:16px} .one{display:flex;gap:40px;align-items:flex-start;margin:0 0 36px} .fig2 .svg.phone{display:block;padding:14px 5px}</style><body>${body}</body></html>`;

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  const problems = [];
  fs.mkdirSync(out, { recursive: true });
  for (const theme of ["light", "dark"]) {
    const p = await browser.newPage({ viewport: { width: 1160, height: 800 }, deviceScaleFactor: 2 });
    await p.setContent(page(theme)); await p.evaluate(() => document.fonts.ready);
    if (theme === "light") {
      problems.push(...await p.evaluate(() => {
        const bad = [];
        document.querySelectorAll(".one").forEach((one) => one.querySelectorAll(".svg").forEach((holder) => {
          const svg = holder.querySelector("svg"), where = `sections[${one.dataset.i}].figure ${holder.dataset.kind}`;
          const frame = svg.getBoundingClientRect(), k = svg.viewBox.baseVal.width / frame.width;
          const texts = [...svg.querySelectorAll("text")].map((t) => ({ t: t.textContent, r: t.getBoundingClientRect(), fs: parseFloat(getComputedStyle(t).fontSize) }));
          let lo = Infinity, hi = -Infinity;
          for (const el of svg.querySelectorAll("text, rect, line, path")) {
            const r = el.getBoundingClientRect();
            if (!r.width && !r.height) continue;
            lo = Math.min(lo, r.left); hi = Math.max(hi, r.right);
            if (r.left < frame.left - 0.5 || r.right > frame.right + 0.5 || r.top < frame.top - 0.5 || r.bottom > frame.bottom + 0.5)
              bad.push(`${where} CUT ${el.tagName} ${(el.textContent || "").slice(0, 30)}`);
            // the box of a shape has no outline in it: the outline needs half of its width more
            const half = el.matches("rect.card, rect.bar") ? parseFloat(getComputedStyle(el).strokeWidth) / 2 / k : 0;
            if (half && (r.top - half < frame.top - 0.1 || r.bottom + half > frame.bottom + 0.1 || r.left - half < frame.left - 0.1 || r.right + half > frame.right + 0.1))
              bad.push(`${where} CUT the outline of a card is at the edge of the frame: leave 1 unit`);
          }
          const off = ((lo - frame.left) - (frame.right - hi)) * k / 2;
          if (Math.abs(off) > 12) bad.push(`${where} OFFCENTRE the drawing is ${Math.round(Math.abs(off))} units to the ${off > 0 ? "right" : "left"}`);
          texts.forEach((a, i) => {
            if (a.fs / k < 11.9) bad.push(`${where} SMALL ${a.fs}px: ${a.t}`);
            texts.slice(i + 1).forEach((b) => {
              if (a.r.left < b.r.right + 3 && b.r.left < a.r.right + 3 && a.r.top < b.r.bottom - 2 && b.r.top < a.r.bottom - 2) bad.push(`${where} OVERLAP '${a.t}' and '${b.t}'`);
            });
          });
          // a text in a card must have room: 6 px or more to each side of its card
          for (const t of texts) for (const c of svg.querySelectorAll("rect.card")) {
            const r = c.getBoundingClientRect(), m = (t.r.top + t.r.bottom) / 2, x = (t.r.left + t.r.right) / 2;
            if (m > r.top && m < r.bottom && x > r.left && x < r.right && (t.r.left < r.left + 5 || t.r.right > r.right - 5)) bad.push(`${where} CUT '${t.t}' has no room in its card`);
          }
        }));
        return bad;
      }));
    }
    await p.screenshot({ path: path.join(out, `${id}-${theme}.png`), fullPage: true });
    await p.close();
  }
  await browser.close();
  problems.forEach((x) => console.log(x));
  console.log(`${figs.length} figures drawn to ${out}`);
  console.log(`${problems.length} problem${problems.length === 1 ? "" : "s"}`);
  process.exit(problems.length ? 1 : 0);
})();
