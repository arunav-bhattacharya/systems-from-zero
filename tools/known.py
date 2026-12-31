#!/usr/bin/env python3
"""known.py: writes the list in brief/stories/KNOWN.md again: what the viewer knows, from which lesson and step, in the order of the course.
The rows come from the table `## Concepts` in the notes of each lesson (rows with "new"). A row that only KNOWN.md has stays: its step moves with the title of the step (BASE is
the last commit of KNOWN.md). The part of the file before "## The list" is written by hand and stays."""
import json, pathlib, re, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, NAME
F = T / "brief/stories/KNOWN.md"
if not F.exists(): F.parent.mkdir(parents=True, exist_ok=True); F.write_text("# What the viewer knows: the concepts in the order of the films\n\nThis list has what the **films** build up. 0 rows.\n\n**How to use it:** all rows of the lessons before yours are known. Give such a concept one sentence of reminder at its first use. A concept that is not here before your lesson needs a step of its own.\n\nLessons with no script yet: all.\n\n## The list\n")
BASE = subprocess.run(["git", "log", "-1", "--format=%h", "--", str(F)], cwd=T, capture_output=True, text=True).stdout.strip()
course = json.loads((T / "content/course.json").read_text())["tracks"]; text = F.read_text(); head, lst = text.split("## The list\n", 1)
key = lambda c: re.sub(r"[^a-z0-9 ]", "", c.lower()).strip(); words = lambda c: {w.rstrip("s") for w in key(c).split() if len(w) > 2 and w not in ("the", "and", "for", "with", "its")}
def titles(i, at=None):
    p = f"videos/films/{i}/story.json"
    if at: r = subprocess.run(["git", "show", f"{at}:{p}"], cwd=T, capture_output=True, text=True); s = r.stdout if r.returncode == 0 else ""
    else: s = (T / p).read_text() if (T / p).exists() else ""
    return [x.get("title", "") for x in json.loads(s)["steps"]] if s else []
old = {}
for r in lst.split("\n"):
    if m := re.match(rf"\| (.*) \| ({NAME}), (\d+)([^|]*) \| (.*) \|$", r): old.setdefault(m[2], []).append((m[1], int(m[3]), m[5], "moved" in m[4]))
L = ["", "The rows are made by known.py: from the tables in the notes, and from the first reading for what no table has.", ""]; n = lost = 0; seen = set(); none = []
for t in course:
    rows = []
    for l in t["lessons"]:
        i = l["id"]; now = titles(i); mine = []; q = T / f"content/lessons/{i}.json"; terms = (json.loads(q.read_text()).get("terms") or []) if q.exists() else []
        if not now: none.append(i); continue
        f = T / f"brief/stories/notes/{i}.md"; m = re.search(r"## Concepts\n(.*?)(?=\n## |\Z)", f.read_text(), re.S) if f.exists() else None
        for r in (m[1].split("\n") if m else []):
            c = [x.strip() for x in re.split(r"(?<!\\)\|", r.strip().strip("|"))]
            if not r.startswith("|") or len(c) < 3 or not re.search(r"\bnew\b", c[1], re.I): continue
            s = [int(x) for x in re.findall(r"\b(\d+)\b", re.sub(r"\([^)]*\)", "", c[2])) if 0 < int(x) <= len(now)]
            what = re.sub(r"^\W*new\b( from the ground)?[\s:,;(]*", "", c[1], flags=re.I).strip(" )") if re.match(r"\W*new\b", c[1], re.I) else c[1]
            if not what or key(what) in ("page only", "on the page only"): what = next((re.sub(r"\s+", " ", d["plain"])[:140].replace("|", "/") for d in terms if words(d["term"]) and words(d["term"]) <= words(c[0])), what or "built up from the ground")
            mine.append((c[0], s[0] if s else None, what))
        before = titles(i, BASE)
        for name, s, what, _ in old.get(i, []):
            if words(name) and any(words(name) <= words(x[0]) or (words(x[0]) and words(x[0]) <= words(name)) for x in mine): continue
            k = now.index(before[s - 1]) + 1 if s <= len(before) and before[s - 1] in now else None
            if k is None: lost += 1; print(f"  {i}: the step of \"{name}\" ({s}) has a new title, so the row went out"); continue
            mine.append((name, k, what))
        for name, s, what in sorted(mine, key=lambda x: x[1] or 99):
            if (key(name), i) in seen: continue
            seen.add((key(name), i)); rows.append(f"| {name} | {i}, {s} | {what} |" if s else f"| {name} | {i}, page only | {what} |"); n += 1
    if rows: L += [f"### {t.get('title', '')}", "", "| Concept | Lesson, step | The viewer knows then |", "|---|---|---|", *rows, ""]
head = re.sub(r"Lessons with no script yet: [^.]*\.", f"Lessons with no script yet: {', '.join(none) or 'none'}.", head); head = re.sub(r"\b\d+ rows\.", f"{n} rows.", head)
F.write_text(head + "## The list\n" + "\n".join(L)); print(f"{n} rows, {lost} out, no script: {', '.join(none)}")
