#!/usr/bin/env python3
"""insertstep.py LESSON N [--write]: makes room for a new step N in a film that has its scenes. The old step N and all after it get one number more:
S[n] in scenes*.js and parts*.js, the first column of signs.txt, the steps in story.json (with view.analogy), or in the generator that writes it, if the lesson has one (this only gets named). With no --write it only shows what it would do.
After it: write the words of step N (story.json or its generator), draw S[N], and correct the places that it lists: the parts of the page (steps, still), the map of the diagram, the notes."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, need, key
if len(sys.argv) < 3 or not sys.argv[2].isdigit(): sys.exit(__doc__)
need(sys.argv[1:2])
i, n, go = sys.argv[1], int(sys.argv[2]), "--write" in sys.argv; F = T / "videos/films" / i; up = lambda k: k + 1 if k >= n else k
def put(p, s, c): print(f"{'changed' if go else 'would change'}: {p.relative_to(T)} ({c})"); go and p.write_text(s)
for p in sorted([*F.glob("scenes*.js"), *F.glob("parts*.js")]):
    if p.name in ("parts-cues.js", "parts-lines.js"): continue
    s = p.read_text(); q, c = re.subn(r"\bS\[(\d+)\]", lambda m: f"S[{up(int(m[1]))}]", s)
    if q != s: put(p, q, f"{c} times S[n]")
p = F / "signs.txt"
if p.exists(): s = p.read_text(); q = re.sub(r"^(\d+)(\.\d+)", lambda m: f"{up(int(m[1]))}{m[2]}", s, flags=re.M); q != s and put(p, q, "step numbers")
g = next((q for q in sorted(T.glob(f"brief/gen/{key(i)}*.py")) if re.search(r"videos/films/[^\"']*story\.json|videos/films.{0,80}write_text", q.read_text())), None); p = F / "story.json"; J = json.loads(p.read_text())
if g: print(f"BY HAND: put the new step at place {n} into {g.relative_to(T)}, and add 1 to view.analogy if it is {n} or more")
else:
    J["steps"].insert(n - 1, {**{k: ("" if isinstance(v, str) else v) for k, v in J["steps"][n - 1].items() if k in ("title", "beat")}, "title": "NEW STEP", "lines": ["NEW."], "picture": "NEW"})
    deep = lambda x: {k: deep(y) for k, y in x.items()} if isinstance(x, dict) else [up(y) for y in x] if isinstance(x, list) and all(isinstance(y, int) for y in x) else x
    v = J["view"] = deep(J.get("view") or {})
    put(p, json.dumps(J, indent=1, ensure_ascii=False) + "\n", f"a new step {n} of {len(J['steps'])}, view {json.dumps(v)}")
print("\nLOOK, numbers of steps in other files:")
for a, l in enumerate((F / "story.json").read_text().split("\n"), 1):      # limits and pictures can name a step
    if m := re.search(r"\b[Ss]teps? \d+", l): print(f"  videos/films/{i}/story.json:{a}: {m[0]}")
for p in [*T.glob(f"brief/gen/{key(i)}*.py"), T / f"brief/stories/notes/{i}.md", *F.glob("scenes*.js"), *F.glob("parts*.js")]:
    if p.name in ("parts-cues.js", "parts-lines.js") or not p.exists(): continue
    for a, l in enumerate(p.read_text().split("\n"), 1):
        if m := re.search(r"(\bsteps?['\"]?\s*[=:]\s*\[?\s*\d+(?:\s*,\s*\d+)?|\bstill['\"]?\s*[=:]\s*['\"]?\d+|\b[Ss]teps? \d+)", l): print(f"  {p.relative_to(T)}:{a}: {m[1]}")
