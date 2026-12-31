#!/usr/bin/env python3
"""share.py LESSON PARTS-FILE NAME "words": moves a file of one film (videos/films/LESSON/parts-x.js) to the shared files (videos/films/NAME.js), loads it in each film (cv.json) and names it in brief/stories/MAKE.md.
  python3 tools/share.py repl-01 parts-replica.js replica "repl-01 to repl-08: a leader with its followers and their logs"
After it, look if the finished films still build: tools/m2.sh <id> cv check"""
import json, os, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, need
F = T / "videos/films"; MAKE = T / "brief/stories/MAKE.md"
if len(sys.argv) != 5: sys.exit(__doc__)
need(sys.argv[1:2])
i, part, name, words = sys.argv[1:]; a, b = F / i / part, F / f"{name}.js"
if not a.exists() or b.exists(): sys.exit(f"{a.name} is not there, or {b.name} is there already")
def put(p, s): q = p.with_name(p.name + ".new"); q.write_text(s); os.replace(q, p)      # in one step, because helpers read these files
s = (F / "cv.json").read_text(); L = json.loads(s)["shared"]; new = ", ".join(json.dumps(x) for x in [*L, f"{name}.js"])
s2 = re.sub(r'("shared": \[)[^\]]*\]', lambda m: m[1] + new + "]", s); json.loads(s2)
m = MAKE.read_text() if MAKE.exists() else ""; k = ", `cast.js`. Their head comments"
os.replace(a, b); put(F / "cv.json", s2)
if m.count(k) == 1: put(MAKE, m.replace(k, f", `{name}.js` ({words})" + k))
else: print(f"BY HAND: name it in brief/stories/MAKE.md (its list of the shared files must end with \"{k[2:]}\"): `{name}.js` ({words})")
print("shared:", b.name)
