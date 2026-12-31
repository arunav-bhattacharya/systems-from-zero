#!/usr/bin/env python3
"""brief/stories/storycheck.py [g01 ...]: checks the story files: keys, length of the sentences, pictures, signs, concepts. With no name: all files, and what is missing."""
import collections, json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent; R = D.parent.parent
P = json.loads((R / "build/engine/assets/people/places.json").read_text())
ids = [l["id"] for t in json.loads((R / "content/course.json").read_text())["tracks"] for l in t["lessons"]]
KEYS = "id title claim picture person picture_note app problem why_silent tomorrow panel cure expected wrong promise comparison developer concepts numbers map steps thread typed chapters measure simpler today interactive double missing core changed risk".split()
files = [D / f"{g}.json" for g in sys.argv[1:]] or sorted(D.glob("g[0-9][0-9].json")); S = {}; bad = []
for f in files:
    for s in json.loads(f.read_text()): S[s["id"]] = s
for i, s in S.items():
    say = lambda t: bad.append(f"{i}: {t}")
    if i not in ids: say("no such lesson"); continue
    for k in KEYS:
        if k not in s: say(f"no key {k}")
    if s.get("picture") not in P: say(f"no picture {s.get('picture')}")
    for k in ("claim", "problem", "why_silent", "promise", "cure", "panel", "today", "simpler", "thread"):
        for q in re.split(r"(?<=[.!?:])\s+", str(s.get(k) or "")):
            if len(q.split()) > {"problem": 20}.get(k, 25): say(f"{k}: {len(q.split())} words: {q[:70]}")
        if m := re.search(r"\b(\w+n't|it's|that's|we'll|you'll|he's|she's|they're)\b", str(s.get(k) or ""), re.I): say(f"{k}: contraction {m[0]}")
    for k in ("problem", "promise"):
        if m := re.search(r"\b(week|day|lesson) \d+\b|Here is|Here are", str(s.get(k) or ""), re.I): say(f"{k}: {m[0]}")
    for k in ("expected", "wrong"):
        if not 0 < len(str(s.get(k) or "").split()) <= 4: say(f"{k}: one to four words: {s.get(k)}")
    if not 14 <= len(s.get("steps") or []) <= 30: say(f"{len(s.get('steps') or [])} steps")
    if len(s.get("typed") or []) > 4: say("more than 4 typed commands")
    if not 2 <= len(s.get("numbers") or []) <= 5: say("2 to 5 calculations")
    if not 3 <= len((s.get("comparison") or {}).get("pairs") or []) <= 5: say("3 to 5 pairs")
    for c in s.get("concepts") or []:
        if c.get("kind") == "new" and not (c.get("need") and c.get("example")): say(f"concept {c.get('name')}: no need or no example")
        if c.get("kind") == "known" and (c.get("from") not in ids or ids.index(c["from"]) >= ids.index(i)): say(f"concept {c.get('name')}: known from {c.get('from')}, which is not an earlier lesson")
for k, n in collections.Counter(" ".join(str(s.get("problem")).split()[:3]).lower() for s in S.values()).items():
    if n > 1: bad.append(f"{n} openings begin with: {k}")
if not sys.argv[1:]:      # the full course
    miss = [i for i in ids if i not in S and i != "txn-07"]; print(f"{len(S)} stories, missing {len(miss)}: {' '.join(miss)}")
    own = collections.defaultdict(list)
    for i in ids:
        for c in S.get(i, {}).get("concepts") or []:
            if c.get("kind") == "new": own[c["name"].lower()].append(i)
    bad += [f"new in {len(v)} lessons: {k}: {' '.join(v)}" for k, v in own.items() if len(v) > 1]
print(f"{len(bad)} hints"); print("\n".join(bad[:80])); sys.exit(bool(bad))
