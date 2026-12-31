#!/usr/bin/env python3
"""brief/stories/plancheck.py: checks plan.tsv: each lesson one time and in order, pictures far apart, no neighbour with the same person, no shape and no comparison two times."""
import collections, json, pathlib, re, sys
D = pathlib.Path(__file__).resolve().parent; R = D.parent.parent
P = json.loads((R / "build/engine/assets/people/places.json").read_text())
ids = [l["id"] for t in json.loads((R / "content/course.json").read_text())["tracks"] for l in t["lessons"]]
rows = [l.split("\t") for l in (D / "plan.tsv").read_text().rstrip("\n").split("\n")]; head, rows = rows[0], rows[1:]; bad = []
for r in rows:
    if len(r) != len(head): bad.append(f"{r[0]}: {len(r)} fields")
if [r[0] for r in rows] != ids: bad.append(f"order or ids differ: {set(ids) ^ {r[0] for r in rows}}")
at = collections.defaultdict(list)
for n, r in enumerate(rows):
    if r[1] not in P: bad.append(f"{r[0]}: no picture {r[1]}"); continue
    at[r[1]].append(n)
    if n and P.get(rows[n - 1][1], {}).get("person") == P[r[1]]["person"]: bad.append(f"{r[0]}: the same person as the lesson before")
    for s in re.split(r"(?<=[.!?:])\s+", r[3]):
        if len(s.split()) > 25: bad.append(f"{r[0]}: long: {s[:60]}")
for p, L in at.items():
    d = min([b - a for a, b in zip(L, L[1:])] or [999])
    if len(L) > 3 or d < 20: bad.append(f"{p}: {len(L)} times, nearest {d}: {[rows[i][0] for i in L]}")
STOP = set("a an the of to in on and or with one two three for each its it is that at by from are not no who you your all as up out but only into same which then they their there between beside before after behind under over small large long full other another still people person first last new old like has have he she".split())
W = lambda t: {re.sub(r"(ies|es|s)$", "", w) for w in re.findall(r"[a-z]{4,}", t.lower())} - STOP
for col, name in ((4, "panel"), (5, "comparison")):
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            k = W(a[col]) & W(b[col])
            if len(k) >= 3: bad.append(f"{name} {a[0]} ~ {b[0]}: {sorted(k)}")
print(f"{len(rows)} lessons, {len(at)} pictures, not used: {sorted(set(P) - set(at))}, {len(bad)} hints"); print("\n".join(bad)); sys.exit(bool(bad))
