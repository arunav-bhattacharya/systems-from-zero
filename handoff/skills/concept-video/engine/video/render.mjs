#!/usr/bin/env node
import { existsSync, mkdtempSync, renameSync, rmSync, writeFileSync } from "node:fs";
import { createRequire } from "node:module";
import { homedir } from "node:os";
import { basename, dirname, join, resolve } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";
import { parseArgs } from "node:util";
import { duration, encoder, lineId, lineLength, loadVoice, requireFfmpeg, writeTrack } from "./media.mjs";

const DRIVER = fileURLToPath(new URL("./driver.js", import.meta.url));
const SCALE = +process.env.VE_SCALE || 2; // 2 = 2560×1440, so text stays sharp in full screen on a Retina display; 1.5 = 1920×1080
const TRIES = +process.env.VE_TRIES || 4, MAX = +process.env.VE_MAX || Infinity;      // pictures of one frame until two are the same; MAX: only so many frames, for a test
// The page itself is drawn in this size (CSS zoom), and the picture is taken as it is. Before, Chrome drew the page small and again large for each picture:
// that took two times as long (283 ms a frame, now 137 ms), and thin lines fell between two pixels.
const LEAD = 0.8, GAP = 0.7, TAIL = 1.4, BARE = 3; // pacing in seconds around and between lines
const USAGE = `Usage: visual-explainer-video <deck.html> [out.mp4] [options]

Renders a video deck (<section data-say> scenes) to a 1920×1080 MP4 on a virtual clock, so
every frame lands on time. See references/video.md.

Options:
  --lines          Print "<id><TAB><text>" for each narration line, then stop.
  --voice <dir>    Narrate with <dir>/<id>.mp3 (or .wav, .m4a, .ogg, .flac, .aiff). Without it
                   the video is silent with captions.
  --captions       Burn in captions with a voice too.
  --vtt <file>     Also write the captions as a WebVTT file.
  --stills         Write one PNG per scene, fully played and captioned, to <name>.stills/, then stop.
  --fps <n>        Frames per second (default 30).`;

async function main() {
  const { values, positionals } = parseArgs({
    allowPositionals: true,
    options: { lines: { type: "boolean" }, voice: { type: "string" }, captions: { type: "boolean" }, vtt: { type: "string" }, stills: { type: "boolean" }, fps: { type: "string" }, help: { type: "boolean", short: "h" } },
  });
  if (values.help || !positionals.length) return console.log(USAGE);
  if (positionals.length > 2) throw new Error(`Too many arguments: ${positionals.slice(2).join(" ")}\n\n${USAGE}`);
  const home = (p) => resolve(p.replace(/^~(?=\/)/, homedir()));
  const input = home(positionals[0]);
  if (!existsSync(input)) throw new Error(`No such file: ${input}`);
  const stem = input.replace(/\.[^./]+$/, "");
  const out = home(positionals[1] ?? `${stem}.mp4`);
  const fps = Number(values.fps ?? 30);
  if (!Number.isInteger(fps) || fps < 1 || fps > 120) throw new Error("--fps must be a whole number from 1 to 120");

  if (values.lines) {
    const scenes = await withDeck(input, ({ scenes }) => scenes);
    for (const text of new Set(scenes.flatMap((s) => s.lines))) console.log(`${lineId(text)}\t${text}`);
    return;
  }
  if (values.stills) return await withDeck(input, (deck) => stills(deck, `${stem}.stills`));
  if (!existsSync(dirname(out))) throw new Error(`Output folder does not exist: ${dirname(out)}`);
  requireFfmpeg();
  const voice = values.voice ? home(values.voice) : null;
  await withDeck(input, (deck) => render(deck, { out, fps, voice, captions: values.captions || !voice, vtt: values.vtt ? home(values.vtt) : null }));
  console.log(`wrote ${out} (${duration(out).toFixed(1)} s)`);
}

// Opens the deck at 1280×720 CSS pixels with driver.js injected, and passes it to fn.
async function withDeck(input, fn) {
  let chromium;
  try {
    // createRequire reads NODE_PATH, which cv.py sets; import() does not
    ({ chromium } = createRequire(import.meta.url)("playwright-core"));
  } catch (e) {
    if (!/MODULE_NOT_FOUND/.test(e.code)) throw e;
    // playwright-core is an optional peer, so only people who make videos download it.
    throw new Error("playwright-core is not installed. Run: python3 cv.py DIR doctor");
  }
  // An object that changes its colour (a CSS filter) or fades gets a layer of its own in Chrome. On a fast Mac the picture
  // was taken before that layer was painted, and the object was missing for 1 to 18 frames. Three cures: each frame waits
  // for its layers, each object keeps its layer all the time, and render() takes each moving frame two times.
  // In 1440p the many layers of a thick 3D object did not fit into the graphics memory that Chrome allows itself: on a busy Mac single frames had
  // a solid colour in place of the object (25 December 2026). So it gets more memory, it paints on the processor (the voice jobs use the graphics chip),
  // the layers are painted one time and then only moved (will-change in deck.css), and render() waits until two pictures in a row are the same. A film
  // still goes through a check for faulty single frames after it.
  const ARGS = ["--run-all-compositor-stages-before-draw", "--force-gpu-mem-available-mb=8192", "--disable-checker-imaging", "--disable-low-res-tiling", "--disable-gpu-rasterization", ...(process.env.VE_ARGS || "").split(" ").filter(Boolean)];
  let browser;
  try {
    browser = await chromium.launch({ args: ARGS });
  } catch (e) {
    if (!/Executable doesn't exist/.test(e.message)) throw e;
    // On a busy computer Chrome can start too slowly. That is not a missing browser: wait, and try again.
    for (let tries = 1; !browser; tries++) {
      try {
        browser = await chromium.launch({ channel: "chrome", args: ARGS, timeout: 60000 });
      } catch (e2) {
        if (/is not found at|Executable doesn't exist/.test(e2.message)) {
          const { version } = createRequire(import.meta.url)("playwright-core/package.json");
          throw new Error(`No browser found. Install Google Chrome, or run: npx playwright-core@${version} install chromium-headless-shell`);
        }
        if (tries === 4) throw new Error(`Chrome did not start in ${tries} tries: ${e2.message.split("\n")[0]}`);
        await new Promise(r => setTimeout(r, 4000 * tries));
      }
    }
  }
  try {
    const ctx = await browser.newContext({ viewport: { width: 1280 * SCALE, height: 720 * SCALE }, deviceScaleFactor: 1, reducedMotion: "no-preference" });
    await ctx.addInitScript({ path: DRIVER });
    const page = await ctx.newPage();
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
    await page.goto(pathToFileURL(input).href, { waitUntil: "networkidle" });
    await page.addStyleTag({ content: ".part{will-change:opacity,filter}" });
    await page.evaluate(() => document.fonts.ready);
    await page.waitForFunction(() => window.READY !== false && (!window.START || window.READY), null, { timeout: 60000 });      // the scenes measure their words at the normal size, so the zoom comes after them
    await page.addStyleTag({ content: `html{zoom:${SCALE}}` });
    const failed = () => { if (errors.length) throw new Error(`The deck threw: ${errors[0]}`); };
    failed();
    const scenes = await page.evaluate(() => __ve.scenes());
    if (!scenes.length) throw new Error(`${basename(input)} has no <section data-say> scenes.`);
    const cdp = await ctx.newCDPSession(page);
    const shot = async (format = "jpeg", quality = 95) =>
      Buffer.from((await cdp.send("Page.captureScreenshot", { format, ...(format === "jpeg" && { quality, optimizeForSpeed: true }) })).data, "base64");
    return await fn({ page, scenes, shot, failed });
  } finally {
    await browser.close();
  }
}

// Stills show each scene's last sentence as a caption, so captions can be checked against the layout.
async function stills({ page, scenes, shot, failed }, dir) {
  // A fresh, uniquely named folder per run: no stale files, no clash with another run.
  const part = mkdtempSync(`${dir}.partial-`);
  try {
    let t = 0;
    for (const [i, s] of scenes.entries()) {
      for (let b = 0; b <= s.lines.length; b++) {
        await page.evaluate(([i, b, t, text]) => { __ve.cue(t, i, b, text, true); __ve.tick(t + 1500); }, [i, b, t, s.lines[b - 1] ?? ""]);
        t += 1500;
      }
      await page.evaluate((t) => __ve.tick(t), t += 3000);
      failed();
      writeFileSync(join(part, `scene-${String(i + 1).padStart(2, "0")}.png`), await shot("png"));
    }
    // Replace the previous stills only once every new one exists.
    rmSync(dir, { recursive: true, force: true });
    renameSync(part, dir);
  } finally {
    rmSync(part, { recursive: true, force: true });
  }
  console.log(`wrote ${scenes.length} stills to ${dir}`);
}

async function render({ page, scenes, shot, failed }, { out, fps, voice, captions, vtt }) {
  const clips = voice ? loadVoice(voice, scenes.flatMap((s) => s.lines)) : null;
  // Scene start, then each line in turn; a line's beat starts when its clip starts.
  const cues = [], track = [];
  let t = 0;
  for (const [i, s] of scenes.entries()) {
    cues.push({ t, scene: i, beat: 0, text: "" });
    let at = t + LEAD;
    for (const [j, text] of s.lines.entries()) {
      const len = lineLength(text, clips?.get(text));
      cues.push({ t: at, scene: i, beat: j + 1, text, len });
      if (clips) track.push({ at, pcm: clips.get(text) });
      at += len + GAP;
    }
    t = (s.lines.length ? at - GAP + TAIL : t + BARE) + s.hold;
  }
  // --vtt: the captions as a WebVTT track beside the video, so a player can switch them on and off
  if (vtt) {
    const ts = (x) => { const ms = Math.round(x * 1000), h = Math.floor(ms / 3600000), m = Math.floor(ms / 60000) % 60, sec = Math.floor(ms / 1000) % 60;
      return `${String(h).padStart(2, "0")}:${String(m).padStart(2, "0")}:${String(sec).padStart(2, "0")}.${String(ms % 1000).padStart(3, "0")}`; };
    const body = cues.filter((c) => c.text).map((c) => `${ts(c.t)} --> ${ts(c.t + c.len)}\n${c.text}`).join("\n\n");
    writeFileSync(vtt, `WEBVTT\n\n${body}\n`);
  }

  // One fresh folder beside the output holds the voice track and the partial MP4. The MP4 is renamed
  // into place on success, so a failed render keeps the last good one and two renders never share files.
  const partDir = mkdtempSync(join(dirname(out), ".ve-partial-"));
  const part = join(partDir, basename(out));
  let enc = null;
  try {
    const frames = Math.min(MAX, Math.ceil(t * fps));
    const audio = clips ? join(partDir, "voice.wav") : null;
    if (audio) writeTrack(audio, track, frames / fps); // as long as the video, so neither stream ends early
    enc = encoder(part, { fps, audio });
    let next = 0, shown = 0, still = 0, last = null, again = 0, unstable = 0;
    for (let f = 0; f < frames; f++) {
      // Each cue runs at its own time between frames, so what it starts is timed from the cue.
      const due = [];
      while (next < cues.length && cues[next].t <= f / fps) due.push(cues[next++]);
      const moves = await page.evaluate(([due, ms, captions]) => {
        for (const c of due) __ve.cue(c.t * 1000, c.scene, c.beat, c.text, captions);
        return __ve.tick(ms);
      }, [due, (f / fps) * 1000, captions]);
      failed();
      // While nothing moves, the last picture stays.
      still = due.length || moves ? 0 : still + 1;
      if (!last || still < 3) {
        // One picture is right (780 frames compared, 25 December 2026). A second one, until two are the same, only where something can go wrong:
        // at a new sentence, and when the size of the picture jumps, because a missing or one-coloured object changes it a lot.
        let a = await shot();
        if (!last || due.length || Math.abs(a.length / last.length - 1) > .02) {
          let b = await shot(), n = 0;
          while (!b.equals(a) && n++ < TRIES) { a = b; b = await shot(); }
          if (n > 1) again++; if (n > TRIES) unstable++; a = b;
        }
        last = a;
      }
      await enc.write(last);
      const pct = Math.floor(((f + 1) / frames) * 10) * 10;
      if (pct > shown) { shown = pct; console.log(`rendered ${pct}%`); }
    }
    await enc.done();
    if (again) console.log(`${again} frames needed more than two pictures, ${unstable} never came to rest`);
    renameSync(part, out);
  } catch (e) {
    enc?.kill();
    throw e;
  } finally {
    rmSync(partDir, { recursive: true, force: true });
  }
}

main().catch((e) => {
  console.error(e.message);
  process.exit(1);
});
