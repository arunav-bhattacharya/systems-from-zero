#!/usr/bin/env python3
"""objects.py [word ...]: finds the 3D objects that are in this repository: for k.draw('Name', ...) in a film (the engine and the parts of finished films), and for the lesson diagram (site/film/stage).
For a computer with no access to the private store iso-objects. Without a word: all names. An object of another film: copy its function from the named file into your own parts file, and say so in a comment."""
import pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]; W = [w.lower() for w in sys.argv[1:]]; F = []
js = R / "build/engine/engine/js"; js = js if js.exists() else R / "handoff/skills/concept-video/engine/js"
for f in sorted(js.glob("*.js")) + sorted((R / "videos/films").glob("*/parts*.js")):
    t = f.read_text(errors="replace"); d = {}
    for l in t[:6000].split("\n"):
        m = re.match(r"\s*(?:PRO\.K[:.]?\s*)?([A-Z][A-Za-z0-9]+)\s*(\{[^}]*\})?\s{2,}(\S.*)", l)
        if m: d[m[1]] = f"{m[2] or ''} {m[3]}".strip()
    for n in dict.fromkeys(re.findall(r"\b(?:PRO\.)?K\.([A-Z][A-Za-z0-9]+)\s*=(?!=)", t)): F.append((n, str(f.relative_to(R)), d.get(n, "")))
for f in sorted((R / "site/film/stage").glob("*.js")):
    for n in dict.fromkeys(re.findall(r"\bD\.([A-Z][A-Za-z0-9]+)\s*=(?!=)", f.read_text(errors="replace"))): F.append((n, str(f.relative_to(R)) + " (lesson diagram)", ""))
H = [x for x in F if not W or any(w in " ".join(x).lower() for w in W)]
for n, f, d in H: print(f"{n:22} {f:58} {d[:110]}")
print(f"{len(H)} of {len(F)} objects")
