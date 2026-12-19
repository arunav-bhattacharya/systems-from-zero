#!/usr/bin/env node
/* Draw the isometric scenes of one lesson with the diagram kit of Origin, and keep each one as SVG text.

   usage:  NODE_PATH=~/.cache/explainer-video/node_modules node site/isofig.cjs <lesson id> [picture folder]
   reads   brief/gen/iso/<id>.js     one function for each scene:
             figures.<name> = function (phone) { ...; return { svg: O.svg(W, H, story, kids), legend: [...] }; };
           O is the kit (site/kit/origin.js; its guide is references/diagram-kit.md of the Origin skill).
           phone is false for the wide drawing (700 units) and true for the phone drawing (340 units).
           legend is for the phone drawing only: [{ n: 1, text: "...", on: true }, ...].
   writes  brief/gen/iso/<id>.json   { <name>: { svg, phone, legend } }   The generator reads it: fig2.iso(id, name).

   The kit measures each name tag in the font of the page, so it needs a browser. This script runs it in
   headless Chrome with the styles and the fonts of the site. A scene is not drawn again on the page, so
   this script gives each name tag 16% spare room. Leave the same room next to each note. Each id in a drawing gets the name of its scene, because
   the wide and the phone drawing are on one page and one of them is hidden.
   Needs Google Chrome and playwright-core (see site/figshot.cjs). */
const fs = require("fs"), path = require("path");
const ROOT = path.resolve(__dirname, "..");
const id = process.argv[2], shots = process.argv[3];
if (!id) { console.log("usage: node site/isofig.cjs <lesson id> [picture folder]"); process.exit(2); }
const { chromium } = require("playwright-core");
const src = fs.readFileSync(path.join(ROOT, "brief/gen/iso", id + ".js"), "utf8");
const css = fs.readFileSync(path.join(ROOT, "site/style.css"), "utf8");
const fonts = [400, 500, 600, 700].map((w) => `@font-face{font-family:'Inter';font-weight:${w};src:url(data:font/woff2;base64,${fs.readFileSync(path.join(ROOT, "site/fonts", `inter-${w}.woff2`)).toString("base64")}) format('woff2')}`).join("");
const page = (theme) => `<!doctype html><html data-theme="${theme}" style="--font-text:'Inter',sans-serif;--font-display:'Inter',sans-serif;--font-diagram:'Inter',sans-serif;--dw:700;--dt:1;--dlh:0;--ds:1"><meta charset="utf-8"><style>${fonts}${css}
  body{padding:24px} .one{display:flex;gap:40px;align-items:flex-start;margin:0 0 36px}</style><body></body></html>`;

(async () => {
  const browser = await chromium.launch({ channel: "chrome" });
  let out = null;
  for (const theme of ["light", "dark"]) {
    const p = await browser.newPage({ viewport: { width: 1160, height: 800 }, deviceScaleFactor: 2 });
    p.on("console", (m) => console.log("  page:", m.text()));
    await p.setContent(page(theme));
    await p.addScriptTag({ path: path.join(ROOT, "site/kit/characters.js") });
    await p.addScriptTag({ path: path.join(ROOT, "site/kit/origin.js") });
    await p.addScriptTag({ path: path.join(ROOT, "site/kit/things.js") });   // O.things: the objects from real life
    await p.evaluate(async () => { await Promise.all([400, 500, 600, 700].map((w) => document.fonts.load(`${w} 13px Inter`))); await document.fonts.ready; });
    const got = await p.evaluate(({ src, id }) => {
      const figures = {}, O = window.Origin;
      new Function("figures", "O", src)(figures, O);
      const res = {};
      for (const name of Object.keys(figures)) {
        const one = document.createElement("div"); one.className = "one"; document.body.appendChild(one);
        res[name] = {};
        for (const phone of [false, true]) {
          let r = figures[name](phone); if (r instanceof Element) r = { svg: r };
          const svg = r.svg, want = phone ? 340 : 700;
          if (svg.viewBox.baseVal.width !== want) throw new Error(`${name}: the ${phone ? "phone" : "wide"} drawing must be ${want} units wide, not ${svg.viewBox.baseVal.width}`);
          // Spare room in each name tag: the kit makes a card as wide as its text, and the reader can set the labels
          // to 115% and bold. A tag at the left or the right edge keeps that edge; each other tag grows about its centre.
          svg.querySelectorAll(".o-tag").forEach((tag) => {
            const rect = tag.querySelector("rect"), text = tag.querySelector("text");
            const x = +rect.getAttribute("x"), w = +rect.getAttribute("width"), more = Math.ceil((w - 16) * 0.16);
            const left = x <= 10, right = x + w >= want - 10;
            rect.setAttribute("width", w + more);
            if (right) rect.setAttribute("x", x - more); else if (!left) rect.setAttribute("x", x - more / 2);
            if (left || right) text.setAttribute("x", +text.getAttribute("x") + (left ? more / 2 : -more / 2));
          });
          const title = svg.querySelector(":scope > title"); if (title) title.remove();   // the aria-label tells the story; a title would show as a tooltip
          const token = `${id}-${name}-${phone ? "p" : "w"}`, map = {}; let k = 0;
          svg.querySelectorAll("[id]").forEach((e) => { const nu = e.id.startsWith("o-head") ? `${e.id}-${token}` : `og-${token}-${k++}`; map[e.id] = nu; e.id = nu; });
          svg.querySelectorAll("*").forEach((e) => [...e.attributes].forEach((a) => {
            let v = a.value.replace(/url\(#([^)]+)\)/g, (m, x) => (map[x] ? `url(#${map[x]})` : m));
            if (v[0] === "#" && map[v.slice(1)]) v = "#" + map[v.slice(1)];
            if (v !== a.value) e.setAttribute(a.name, v);
          }));
          const fig = document.createElement("figure"); fig.className = "fig2"; fig.style.width = (phone ? 350 : 700) + "px"; fig.style.margin = "0";
          const holder = document.createElement("div"); holder.className = "svg " + (phone ? "phone" : "wide"); holder.style.display = "block";
          holder.appendChild(svg); fig.appendChild(holder); one.appendChild(fig);
          res[name][phone ? "phone" : "svg"] = svg.outerHTML.replace(/&nbsp;/g, " ");
          if (phone) res[name].legend = r.legend || null;
        }
      }
      return res;
    }, { src, id });
    if (theme === "light") out = got;
    if (shots) { fs.mkdirSync(shots, { recursive: true }); await p.screenshot({ path: path.join(shots, `${id}-iso-${theme}.png`), fullPage: true }); }
    await p.close();
  }
  await browser.close();
  const file = path.join(ROOT, "brief/gen/iso", id + ".json");
  fs.writeFileSync(file, JSON.stringify(out, null, 1) + "\n");
  console.log(`${Object.keys(out).length} scene(s) written to ${path.relative(ROOT, file)}: ${Object.keys(out).join(", ")}`);
})().catch((e) => { console.error(String(e.message || e)); process.exit(1); });
