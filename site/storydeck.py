#!/usr/bin/env python3
"""Make the video deck of a story video: content/story/<slug>.json -> videos/story/<slug>.html.

A story video continues the lesson diagram (the stage) of its lesson, and it also plays alone. It is drawn with the
same engine (site/stage/), the same things and the same people, in a 16:9 frame. The story file has the shape of a
lesson stage (brief/LESSON2.md, "The stage"), plus:
  "slug", "lesson", "section", "title"   the video: its file name, the lesson and the part it sits in, the claim
  "chapter"                              the word before the number of a step on the frame (default "Step")
Each step is one scene of the video. Each beat is one or two sentences; the voice says "voice" when a beat has it,
else "say". The renderer (videos/story/render.sh) cues each sentence, and the deck draws the beat of that sentence.

Usage: python3 site/storydeck.py <slug> [...]     or     python3 site/storydeck.py --all
"""
import html, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
STAGE_JS = ["bundle.js", "library.js", *sorted(f.name for f in (SITE / "stage").glob("things-*.js")), "player.js"]
SPLIT = re.compile(r"(?<=[.!?])\s+")   # the same split as the renderer (driver.js): one cue for each sentence


def spoken(beat):
    return re.sub(r"`([^`]*)`", r"\1", beat.get("voice") or beat["say"]).strip()


def check(d, slug):
    errs = []
    for k in ("slug", "lesson", "section", "title", "labels", "view", "things", "steps"):
        if k not in d:
            errs.append(f"no key {k}")
    if d.get("slug") != slug:
        errs.append(f"slug is {d.get('slug')!r}, the file name says {slug!r}")
    for s, st in enumerate(d.get("steps", [])):
        for b, bt in enumerate(st.get("beats", [])):
            t = spoken(bt)
            if re.search(r"\d", t):
                errs.append(f"step {s + 1} beat {b + 1}: a digit in the spoken text (write the number as words): {t[:60]}")
            if len(SPLIT.split(t)) > 2:
                errs.append(f"step {s + 1} beat {b + 1}: more than two sentences: {t[:60]}")
            for w in re.findall(r"[^.!?]+[.!?]?", t):
                if len(w.split()) > 25:
                    errs.append(f"step {s + 1} beat {b + 1}: a sentence of {len(w.split())} words (25 at most): {w.strip()[:60]}")
        code = st.get("code")
        if code:
            if len(code.get("lines", [])) > 8:
                errs.append(f"step {s + 1}: the code panel has more than 8 lines")
            for l in code.get("lines", []):
                if len(l) > 44:
                    errs.append(f"step {s + 1}: a code line over 44 characters: {l[:50]}")
        flat = st.get("flat")
        if flat:
            if not (flat.get("svg") or flat.get("code")):
                errs.append(f"step {s + 1}: a flat step needs svg (brief/gen/flat.py) or code")
            fc = flat.get("code")
            if fc and (len(fc.get("lines", [])) > 14 or any(len(l) > 60 for l in fc["lines"])):
                errs.append(f"step {s + 1}: a flat code block has at most 14 lines of 60 characters")
            if fc and code:
                errs.append(f"step {s + 1}: a flat code block and a code panel on one step")
            code = fc or code
            ids = set(re.findall(r'data-hi="([^"]+)"', flat.get("svg", "")))
            for b, bt in enumerate(st.get("beats", [])):
                for k in bt.get("hi", []):
                    if k not in ids:
                        errs.append(f"step {s + 1} beat {b + 1}: hi {k!r} is not in the flat picture")
        for b, bt in enumerate(st.get("beats", [])):
            for i in bt.get("line", []):
                if not code or i >= len(code.get("lines", [])):
                    errs.append(f"step {s + 1} beat {b + 1}: line {i} is not in the code panel of the step")
    return errs


def deck(d):
    # for each step: the spoken text of the scene, and for each sentence the beat that it belongs to
    scenes, beat_of = [], []
    for st in d["steps"]:
        lines, owner = [], []
        for b, bt in enumerate(st["beats"]):
            ss = [x for x in SPLIT.split(spoken(bt)) if x]
            lines += ss
            owner += [b] * len(ss)
        scenes.append(" ".join(lines))
        beat_of.append(owner)
    fonts = "".join(f"@font-face{{font-family:'Inter';font-weight:{w};src:url(../../site/fonts/inter-{w}.woff2) format('woff2')}}" for w in (400, 500, 600, 700)) + "".join(f"@font-face{{font-family:'JetBrains Mono';font-weight:{w};src:url(../../site/fonts/jetbrains-mono-{w}.woff2) format('woff2')}}" for w in (400, 600))
    scripts = "".join(f'<script src="../../site/stage/{f}"></script>\n' for f in STAGE_JS)
    sections = "\n".join(f'<section data-say="{html.escape(t)}"></section>' for t in scenes)
    data = json.dumps(d, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<!-- made by site/storydeck.py from content/story/{d['slug']}.json: edit the story file, not this deck -->
<html lang="en"><head><meta charset="utf-8"><title>{html.escape(d['title'])}</title>
<link rel="stylesheet" href="../../site/style.css"><link rel="stylesheet" href="../../site/stage/stage.css">
<style>{fonts}
:root {{ --font-mono: 'JetBrains Mono', ui-monospace, monospace; --font-text: 'Inter', system-ui, sans-serif; --font-display: 'Inter', system-ui, sans-serif; --font-diagram: 'Inter', system-ui, sans-serif; }}
html, body {{ margin: 0; width: 1280px; height: 720px; overflow: hidden; background: var(--paper); }}
section[data-say] {{ display: none; }}
#v.jw-video {{ position: absolute; inset: 0; display: grid; grid-template-columns: minmax(0, 1fr) 400px; grid-template-rows: auto minmax(0, 1fr);
  gap: 14px 26px; padding: 30px 44px 118px; box-sizing: border-box; background: var(--paper); border: 0; border-radius: 0; box-shadow: none; }}
#v .jwv-top {{ grid-column: 1 / -1; display: grid; gap: 4px; }}
#v .jwv-no {{ font: 600 14px/1.2 var(--font-text); letter-spacing: .1em; text-transform: uppercase; color: var(--muted); }}
#v .jwv-name {{ font: 700 31px/1.18 var(--font-display); letter-spacing: -0.02em; color: var(--ink); }}
#v .jwv-name code {{ font: 600 .9em var(--font-mono); }}
#v .ido-stage__canvas {{ grid-column: 1; grid-row: 2; width: 100%; height: 100%; aspect-ratio: auto !important; display: grid; place-items: center; }}
#v .ido-stage__canvas svg {{ width: 100%; height: 100%; }}
#v .jwv-side {{ grid-column: 2; grid-row: 2; display: grid; align-content: center; gap: 22px; min-width: 0; }}
#v .ido-stage__hud {{ display: grid; gap: 12px; grid-template-columns: 1fr; }}
#v .jwv-code {{ background: var(--surface-1, #f3f1ec); border-radius: 10px; padding: 12px 0 14px; }}
#v .jwv-code[hidden] {{ display: none; }}
#v .jwv-code__t {{ font: 600 13px/1.2 var(--font-text); letter-spacing: .08em; text-transform: uppercase; color: var(--muted); padding: 0 12px 8px; }}
#v .jwv-code pre {{ margin: 0; font: 400 14px/1.55 var(--font-mono); color: var(--ink); white-space: pre; overflow: hidden; }}
#v .jwv-code pre span {{ display: block; padding: 0 12px; transition: background .25s, opacity .25s; }}
#v .jwv-code pre span.is-on {{ background: color-mix(in srgb, var(--accent) 50%, var(--paper)); }}
#v .jwv-code pre span.is-off {{ opacity: .55; }}
#v .ido-chip {{ font-size: 17px; }}
/* a flat step (brief/STORY.md, "Flat steps"): UML, sequence or a large code block in place of the scene */
#v .jwv-flat {{ padding: 8px 12px; }}
#v .jwv-flat svg {{ max-width: 100%; max-height: 100%; }}
#v .jwv-big {{ width: 100%; background: var(--surface-1, #f3f1ec); border-radius: 12px; padding: 16px 0 18px; }}
#v .jwv-big pre {{ margin: 0; font: 400 19px/1.55 var(--font-mono); color: var(--ink); white-space: pre; overflow: hidden; }}
#v .jwv-big pre span {{ display: block; padding: 0 18px; transition: background .25s, opacity .25s; }}
#v .jwv-big pre span.is-on {{ background: color-mix(in srgb, var(--accent) 50%, var(--paper)); }}
#v .jwv-big pre span.is-off {{ opacity: .55; }}
#v .jwv-big .jwv-code__t {{ padding: 0 18px 10px; }}
</style></head>
<body><div id="v"></div>
<!-- each face once at the start, so the renderer waits for them (document.fonts.ready) before the first frame -->
<div aria-hidden="true" style="position:absolute;left:-9999px;top:0"><span style="font:400 14px var(--font-mono)">a</span><span style="font:600 14px var(--font-mono)">a</span><span style="font:400 14px var(--font-text)">a</span><span style="font:500 14px var(--font-text)">a</span><span style="font:600 14px var(--font-text)">a</span><span style="font:700 14px var(--font-text)">a</span></div>
{sections}
{scripts}<script>
(function () {{
  var D = {data}, BEAT = {json.dumps(beat_of)};
  var V = JWStage.video(document.getElementById('v'), D), cur = [-1, -1];
  // the renderer cues a scene (beat 0, before its first sentence) and then each sentence (beat 1, 2 ...)
  document.addEventListener('ve:beat', function (e) {{
    var s = e.detail.scene, k = e.detail.beat, b = k === 0 ? 0 : BEAT[s][k - 1], moving = k > 0;
    if (cur[0] === s && cur[1] === b && moving) return;      // the second sentence of a beat: the picture goes on
    cur = [s, b]; V.beat(s, b, moving);
  }});
  V.beat(0, 0, false);
}})();
</script></body></html>
"""


def main(args):
    slugs = sorted(p.stem for p in (ROOT / "content/story").glob("*.json")) if args == ["--all"] else args
    bad = 0
    for slug in slugs:
        d = json.loads((ROOT / "content/story" / f"{slug}.json").read_text())
        errs = check(d, slug)
        if errs:
            bad += 1
            print(f"ERR {slug}"); [print("   ", e) for e in errs]
            continue
        out = ROOT / "videos/story" / f"{slug}.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(deck(d))
        # the caption track shows the caption text ("say"), and the voice says "voice": one caption line for each spoken
        # sentence, when the two have the same number of sentences; else the spoken sentence
        caps = []
        for st in d["steps"]:
            for bt in st["beats"]:
                sp = [x for x in SPLIT.split(spoken(bt)) if x]
                cap = re.sub(r"`([^`]*)`", r"\1", bt["say"]).strip()
                # a name spelled for the voice ("J V M") reads as the name in a caption ("JVM")
                cap = re.sub(r"\b[A-Z](?: [A-Z]){1,4}\b", lambda m: m.group(0).replace(" ", ""), cap)
                cs = [x for x in SPLIT.split(cap) if x]
                caps += cs if len(cs) == len(sp) else sp
        (out.parent / f"{slug}.captions.json").write_text(json.dumps(caps, ensure_ascii=False))
        n = sum(len(st["beats"]) for st in d["steps"])
        print(f"OK {slug}: {len(d['steps'])} steps, {n} beats -> {out.relative_to(ROOT)}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
