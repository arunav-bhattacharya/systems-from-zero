#!/usr/bin/env python3
"""board.py [ID=words|scenes|check ...]: writes brief/stories/status/BOARD.md, the state of each lesson, from the files in git. ID=words marks what is in work now, ID= takes the mark away; the marks stay in brief/stories/status/now.json.
Words: the script, the page and the notes are committed. Scenes: scenes0.js is committed. A lesson that is marked as in work is not ready, also if its files are there. Check: the notes have the part "## Check"."""
import json, os, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, need
G = set(subprocess.run(["git", "ls-files"], cwd=T, capture_output=True, text=True).stdout.split("\n")); W = {}
S = T / "brief/stories/status"; K = S / ("duet.json" if os.environ.get("SFZ_SIDE") == "duet" else "now.json"); K.parent.mkdir(parents=True, exist_ok=True); J = json.loads(K.read_text()) if K.exists() else {"waits": [], "facts": [], "log": []}; W = J.setdefault("work", {})
for a in sys.argv[1:]:      # the list of the work now stays in now.json: sql-03=words adds one, sql-03= takes it out
    if "=" not in a or a.split("=")[1] not in ("", "words", "scenes", "check"): sys.exit(__doc__)
    i, w = a.split("="); need([i])
    if w: W[i] = w
    else: W.pop(i, None)
K.write_text(json.dumps(J, indent=1, ensure_ascii=False) + "\n")
W = {i: w for f in ("now.json", "duet.json") if (S / f).exists() for i, w in json.loads((S / f).read_text()).get("work", {}).items()}      # the work of both sides (tools/tracker.py)
C = json.loads((T / "content/course.json").read_text()); rows, n = [], [0, 0, 0]
for t in C["tracks"]:
    rows.append(f"| **{t['title']}** | | | | |")
    for l in t["lessons"]:
        i = l["id"]; N = T / f"brief/stories/notes/{i}.md"; s = N.read_text() if N.exists() else ""
        a = f"videos/films/{i}/story.json" in G and f"brief/stories/notes/{i}.md" in G and W.get(i) != "words"; b = f"videos/films/{i}/scenes0.js" in G and W.get(i) not in ("words", "scenes", "check"); c = "\n## Check" in s and W.get(i) != "check"; n = [n[0] + a, n[1] + b, n[2] + c]
        r = re.search(r"\n## To run\n(.*?)(?=\n## |\Z)", s, re.S); r = r[1].strip() if r else ""; k = len(re.findall(r"^(?:[-*]|\d+\.|\|) ", r, re.M)); run = "" if not a or re.match(r"[-*]?\s*nothing\b", r, re.I) else f"{max(k, 1)} to run later (notes)"
        st = lambda ok, key: "ready" if ok else "in work" if W.get(i) == key else ""
        rows.append(f"| {i} {l['title']} | {st(a, 'words')} | {st(b, 'check' if W.get(i) == 'check' else 'scenes')} | {st(c, 'check')} | {run} |")
(T / "brief/stories/status/BOARD.md").write_text(f"""# The board: state of each lesson

Words = script of the film, page, diagram, notes. Scenes = the pictures of the film. Check = a fresh checker looked at all of it. This file is made by `tools/board.py`.

**Ready of {sum(len(t["lessons"]) for t in C["tracks"])}: words {n[0]}, scenes {n[1]}, check {n[2]}.** The voices and the films: `python3 tools/filmq.py status`.

| Lesson | Words | Scenes | Check | Open |
|---|---|---|---|---|
""" + "\n".join(rows) + "\n"); print("words", n[0], "scenes", n[1], "check", n[2])
