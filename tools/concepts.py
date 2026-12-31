#!/usr/bin/env python3
"""concepts.py [LESSON]: the concepts that the course builds up, in the order of the course, from the word lists of the pages (terms), the notes (## Concepts) and the story plans.
With a lesson: what a reader knows before this lesson, and what its plan wants to add. With no lesson: it writes brief/stories/CONCEPTS.md."""
import glob, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, IDS as C, need
PLAN = {s["id"]: s for f in glob.glob(str(T / "brief/stories/g*.json")) for s in json.load(open(f))}; flat = lambda v: v if isinstance(v, str) else ", ".join(map(str, v)) if isinstance(v, list) else str(v)
def of(i):
    out = {}; p = T / f"content/lessons/{i}.json"; n = T / f"brief/stories/notes/{i}.md"
    if p.exists():
        for t in json.loads(p.read_text()).get("terms") or []: out[t["term"]] = re.sub(r"\s+", " ", t["plain"])
    if n.exists() and (m := re.search(r"## Concepts\n(.*?)(?=\n## |\Z)", n.read_text(), re.S)):
        for r in m[1].split("\n"):
            c = [x.strip() for x in r.strip("|").split("|")]
            if r.startswith("|") and len(c) > 2 and re.search(r"\bnew\b", c[1], re.I) and c[0] not in out: out[c[0]] = f"built up in step {c[2]}"
    return out, not p.exists()
if len(sys.argv) > 1:
    me = need(sys.argv[1:2])[0]; seen = {}
    for i in C[:C.index(me)]:
        d, open_ = of(i)
        for k, v in d.items(): seen.setdefault(k.lower(), (k, i, v))
    print(f"The reader of {me} knows {len(seen)} concepts:")
    for k, i, v in seen.values(): print(f"  {k} ({i}): {v[:150]}")
    late = [i for i in C[:C.index(me)] if of(i)[1]]
    if late: print("Lessons before it that are not written yet (their plan says what they build up):"); [print(f"  {i}: {', '.join(map(flat, PLAN[i].get('words') or [])) if i in PLAN else 'no plan'}") for i in late]
    if me in PLAN: print(f"The plan of {me} wants to add: " + ", ".join(map(flat, PLAN[me].get("words") or [])))
else:
    L = ["# Concepts: which lesson builds up what", "", "In the order of the course. This file is made by `tools/concepts.py`; `concepts.py <id>` shows what a reader knows before a lesson. A lesson that is not written yet shows the words of its plan.", "", "| Concept | Lesson | In one sentence |", "|---|---|---|"]; seen = set()
    for i in C:
        d, open_ = of(i)
        if open_ and i in PLAN: d = {flat(w): "*planned*" for w in PLAN[i].get("words") or []}
        for k, v in d.items():
            if k.lower() not in seen: seen.add(k.lower()); L.append(f"| {k.replace('|', '/')} | {i} | {v.replace('|', '/')} |")
    (T / "brief/stories/CONCEPTS.md").write_text("\n".join(L) + "\n"); print(len(seen), "concepts -> brief/stories/CONCEPTS.md")
