#!/usr/bin/env python3
"""Make one HTML file that shows the stage of one lesson and works alone (no server, no other file).

  python3 stage_page.py <record.json> <out.html> [--voice FOLDER] [--accent NAME] [--dark]

The record has the key "stage" (references/stage-format.md), "title", and "sections" with "h" for each part.
--voice: the folder that site/stagevoice.py made (voice.json and one MP3 for each step). The audio goes into the file."""
import argparse, base64, html, json, pathlib
E = pathlib.Path(__file__).resolve().parent.parent / "assets/engine/site"
a = argparse.ArgumentParser(); a.add_argument("record"); a.add_argument("out"); a.add_argument("--voice"); a.add_argument("--accent"); a.add_argument("--dark", action="store_true")
o = a.parse_args()
L = json.loads(pathlib.Path(o.record).read_text()); S = L["stage"]
b64 = lambda p: base64.b64encode(pathlib.Path(p).read_bytes()).decode()
if o.voice:
    V = pathlib.Path(o.voice); A = json.loads((V / "voice.json").read_text())["steps"]
    if len(A) != len(S["steps"]) or any(len(x["beats"]) != len(s["beats"]) for x, s in zip(A, S["steps"])):
        raise SystemExit("the audio does not fit the steps: make it again with site/stagevoice.py")
    S = dict(S, voice={"v": "1", "steps": [{"src": "data:audio/mpeg;base64," + b64(V / x["file"]) + "#", "dur": x["dur"], "beats": [{k: b[k] for k in "tds"} for b in x["beats"]]} for x in A]})
S = dict(S, steps=[dict(s, beats=[{k: v for k, v in b.items() if k != "voice"} for b in s["beats"]]) for s in S["steps"]])
fonts = "".join(f"@font-face{{font-family:'{f}';font-weight:{w};src:url(data:font/woff2;base64,{b64(E / 'fonts' / n)}) format('woff2')}}"
                for f, w, n in [("Inter", w, f"inter-{w}.woff2") for w in (400, 500, 600, 700)] + [("JetBrains Mono", w, f"jetbrains-mono-{w}.woff2") for w in (400, 600)])
css = (E / "style.css").read_text() + (E / "stage/iso.css").read_text() + (E / "stage/stage.css").read_text()
js = "\n".join((E / "stage" / f).read_text() for f in ("bundle.js", "library.js", *sorted(p.name for p in (E / "stage").glob("things-*.js")), "player.js")).replace("</script", "<\\/script")
data = json.dumps({"stage": S, "parts": [x.get("h", "") for x in L.get("sections", [])], "id": L.get("id", "lesson")}, ensure_ascii=False).replace("</", "<\\/")
attr = (' data-theme="dark"' if o.dark else "") + (f' data-accent="{html.escape(o.accent)}"' if o.accent else "")
t = html.escape(L.get("title", "Lesson diagram"))
pathlib.Path(o.out).write_text(f"""<!DOCTYPE html>
<html lang="en"{attr} style="--font-text:'Inter',sans-serif;--font-display:'Inter',sans-serif;--font-diagram:'Inter',sans-serif">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{t}</title>
<style>{fonts}{css}
body{{margin:0;display:block;background:var(--paper);color:var(--ink)}} main{{max-width:740px;margin:0 auto;padding:24px 16px;display:block}} h1{{font:700 26px/1.3 var(--font-display);margin:0 0 16px}}</style></head>
<body><main><h1>{t}</h1><div id="stage"></div></main><script>{js}</script>
<script>var D={data};JWStage.mount(document.getElementById('stage'),D.stage,{{id:D.id,parts:D.parts}});</script></body></html>
""")
print(o.out, pathlib.Path(o.out).stat().st_size // 1024, "KB", "with voice" if o.voice else "no voice")
