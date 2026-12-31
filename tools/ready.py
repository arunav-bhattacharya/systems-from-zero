#!/usr/bin/env python3
"""ready.py LESSON [words|scenes|all|private]: the gate of a lesson before its voice and its film are made. It runs each check that a program can do and prints one line for each fault. The last line is "READY words", "READY scenes" or "NOT READY".
words    the script of the film, the page, its figures, the lesson diagram, the notes
scenes   the pictures of the film: every step, overlaps, late things, empty cards, signs, tilted things
private  only the search for private words (some milliseconds; it is a part of all the others)
A film has 12 to 40 steps, and its words have no limit (the owner: "Don't worry about the length of the video").
A program does not see a false story or a wrong picture: brief/stories/MAKE.md says who looks at it."""
import json, os, pathlib, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, NAME, IDS, need, private as words_of_this_mac
R = TOP = ROOT; CV = TOP / "build/engine/engine/cv.py"      # a fixed version of the engine
if len(sys.argv) < 2 or (sys.argv[2:] or ["all"])[0] not in ("words", "scenes", "all", "private"): sys.exit(__doc__)
need(sys.argv[1:2])
ID, WHAT = sys.argv[1], (sys.argv[2:] or ["all"])[0]; F = TOP / "videos/films" / ID; LP = R / "content/lessons" / f"{ID}.json"; NOTES = TOP / "brief/stories/notes" / f"{ID}.md"
ENV = {**os.environ, "NODE_PATH": os.path.expanduser("~/.cache/explainer-video/node_modules")}; bad = []
def run(*a, t=420):      # many helpers share this computer, so a check can wait for its place
    try: p = subprocess.run([str(x) for x in a], capture_output=True, text=True, env=ENV, cwd=TOP, timeout=t); return p.returncode, (p.stdout + p.stderr).strip()
    except subprocess.TimeoutExpired: return 99, f"no answer after {t} s"
def say(w, x): bad.append(f"{w}: {x}")
def tail(o, n=6): return " | ".join(o.split("\n")[-n:])[:900]


def words():
    if not (F / "story.json").exists(): return say("story", "videos/films/%s/story.json is not there" % ID)
    S = json.loads((F / "story.json").read_text()); N = len(S["steps"])
    for k, v in (("slug", ID), ("lesson", ID)):
        if S.get(k) != v: say("story", f"{k} must be {v!r}, it is {S.get(k)!r}")
    if not S.get("title"): say("story", "no title (it can be shorter than the title of the lesson)")
    if not 12 <= N <= 40: say("story", f"{N} steps (12 to 40)")
    if set(S["steps"][0].get("open") or {}) < {"problem", "topic", "promise"}: say("story", "step 1 needs open: problem, topic, promise")
    for k in ("claim", "idea", "map", "limits", "view"):
        if k not in S: say("story", f"no key {k}")
    for i, s in enumerate(S["steps"], 1):
        if not s.get("picture"): say("story", f"step {i} has no picture")
        for l in s["lines"]:
            if re.search(rf"\b(week|lesson) \w+\b.*\b(one|two|\d)\b|\b{NAME}\b", l, re.I): say("story", f"step {i}: a course number? {l}")
    c, o = run(sys.executable, CV, F, "text"); m = re.search(r"(\d+) to check", o)
    if c or not m or m[1] != "0": say("text", tail(o, 12))
    if not LP.exists(): return say("page", f"content/lessons/{ID}.json is not there")
    L = json.loads(LP.read_text()); at = 0
    if L.get("film") != ID: say("page", f"film must be {ID!r}, it is {L.get('film')!r}")
    if len(L.get("lead", "").split()) > 40 or not L.get("lead"): say("page", "lead: 1 to 40 words")
    for i, s in enumerate(L["sections"], 1):
        a, b = s.get("steps") or [0, 0]
        if a != at + 1 or b < a: say("page", f"part {i}: steps {a} to {b}, it must begin with {at + 1}")
        at = b; k = int(str(s.get("still") or a).split(".")[0])      # no still: part 1 shows the opening, each other part its first step at 80 %
        if not a <= k <= b: say("page", f"part {i}: still {s.get('still')} is not in its steps")
        for q in ("q", "next"):
            if not s.get(q): say("page", f"part {i} has no {q}")
    if at != N: say("page", f"the parts use {at} steps, the film has {N}")
    def codes(o):
        if isinstance(o, dict):
            if isinstance(o.get("src"), str) and o.get("lang") != "md" and (o.get("lang") not in ("bash", "sh", "text", None) or o["src"].startswith("#!")): yield o["src"]
            for v in o.values(): yield from codes(v)
        elif isinstance(o, list):
            for v in o: yield from codes(v)
        elif isinstance(o, str): yield from re.findall(r"```(?!md|bash|sh\b|text|\n)[^\n]*\n(.*?)```", o, re.S)      # a terminal wraps its lines, an editor cuts them
    for c in codes({k: v for k, v in L.items() if k != "stage"}):
        for l in c.split("\n"):
            if len(l) > 100: print(f"LOOK page: a code line with {len(l)} characters (tools/phonecut.cjs shows what is out of sight): {l[:90]}")
    def terms(o):
        if isinstance(o, dict):
            if isinstance(o.get("src"), str) and o.get("lang") == "text": yield o["src"]
            for v in o.values(): yield from terms(v)
        elif isinstance(o, list):
            for v in o: yield from terms(v)
        elif isinstance(o, str): yield from re.findall(r"```text[^\n]*\n(.*?)```", o, re.S)
    for c in terms({k: v for k, v in L.items() if k != "stage"}):
        if not re.search(r"^\$ ", c, re.M): continue
        go = False
        for l in c.split("\n"):
            cmd = l.startswith("$ ") or go; go = cmd and l.rstrip().endswith("\\")
            if not cmd and len(l) > 84: print(f"LOOK page: a line of output with {len(l)} characters is cut on the page (80 fit): {l[:100]}")
    if len((L.get("compare") or {}).get("head", [])) > 4: say("page", "the table of compare has more than four columns: a phone cuts it")
    an = ((S.get("view") or {}).get("analogy") or [0])[0]; want = next((k for k, x in enumerate(L["sections"], 1) if (x.get("steps") or [0, 0])[0] <= an <= (x.get("steps") or [0, 0])[1]), None)
    box = {}
    for k, x in enumerate(L["sections"], 1): box.setdefault(x.get("box") or "", []).append(k)
    for k in ("analogy", "world", "mistake"):
        if len(box.get(k, [])) != 1: say("page", f"one part must have \"box\": \"{k}\", now {len(box.get(k, []))} have it")
    if want and box.get("analogy") != [want]: say("page", f"the box \"analogy\" must stand in part {want} (counted from 1): it has the comparison of the film, step {an}")
    st = L.get("stage")
    if not st: say("diagram", "no stage")
    elif len(st["steps"]) != len(L["sections"]): say("diagram", f"{len(st['steps'])} steps for {len(L['sections'])} parts")
    tmp = pathlib.Path(tempfile.mkdtemp(prefix=f"sfz-{ID}-")); J = [("onepage", ["node", R / "tools/onepage.cjs", ID, tmp])]
    if st: J.append(("diagram", ["node", R / "site/stageshot.cjs", ID, tmp]))
    if any(s.get("figure") for s in L["sections"]): J.append(("figures", ["node", R / "site/figshot.cjs", ID, tmp]))
    with ThreadPoolExecutor(4) as ex:
        for (n, _), (c, o) in zip(J, ex.map(lambda j: run(*j[1]), J)):
            if n == "diagram" and (q := [l for l in o.split("\n") if "wide SMALL" in l]): print(f"LOOK diagram: {len(q)} small words on objects, for example {q[0]}")
            if n == "diagram": o = "\n".join(l for l in o.split("\n") if re.search(r"\b(CUT|OVERLAP|ONLINK|OFFCENTRE)\b", l)) if f"the stage of {ID} (" in o else "the test of the diagram stopped: " + tail(o, 8); ok = not o
            elif n == "figures": ok = o.split("\n")[-1].strip().startswith("0 problems")
            else: ok = c == 0
            if not ok: say(n, tail("\n".join(l for l in o.split("\n") if "warn:" not in l), 14))
    print("pictures of the page, the figures and the diagram:", tmp)
    if not NOTES.exists(): say("notes", f"brief/stories/notes/{ID}.md is not there")
    else:
        for h in ("## Measured", "## To run", "## For the drawer"):
            if h not in NOTES.read_text(): say("notes", f"no part {h}")
        t = re.search(r"## Concepts\n(.*?)(?=\n## |\Z)", NOTES.read_text(), re.S)      # the first rule of MAKE.md: each concept is known from a lesson before, or built up here
        rows = [r for r in (t[1] if t else "").split("\n") if r.startswith("|") and not re.match(r"\|[\s:|-]+\|$", r)][1:]
        if len(rows) < 8: say("notes", f"the table of ## Concepts has {len(rows)} rows: one for each technical word of the film and the page (first rule of MAKE.md)")
        for r in rows:
            if len([c for c in r.strip("|").split("|") if c.strip()]) < 3: say("notes", f"## Concepts, a row with an empty cell: {r[:80]}")


def scenes():
    if not (F / "story.json").exists(): return say("scenes", "no story.json")
    N = len(json.loads((F / "story.json").read_text())["steps"]); js = "".join(p.read_text() for p in F.glob("*.js"))
    for n in range(1, N + 1):
        if not re.search(rf"\bS\[{n}\]", js): say("scenes", f"no drawing for step {n}")
    if any(b.startswith("scenes") for b in bad): return
    if not (F / "signs.txt").exists(): say("signs", "signs.txt is not there")
    for st in ("signs", "check", "empty", "scan", "people"):
        c, o = run(sys.executable, CV, F, st)
        if st in ("check", "scan"):      # hints: the approved film has some too. Look at each one and say in the notes why it can stay
            print(f"LOOK {st}: {tail(o, 18)}\n")
            small = re.search(r"smallest ([\d.]+) units", o)
            if st == "check" and small and float(small[1]) < 19: say(st, f"a text with only {small[1]} units (19 or more): nobody can read it on a phone")
            if st == "check" and ("[err] no error" not in o or not re.search(r", 0 too late", o)): say(st, tail(o, 18))
        elif c: say(st, tail(o, 16))
        if st == "signs" and c: return      # a wrong word in signs.txt stops the film, and each check after it would only wait
    c, o = run(sys.executable, CV, F, "read", "open"); print("[read open]", tail(o, 12))
    c, o = run("node", R / "tools/termcut.cjs", ID)      # a line that goes over the edge of its terminal: light letters on a white page
    if c and "units over the edge" in o: say("termcut", tail("\n".join(l for l in o.split("\n") if "units over" in l), 8))


def private():
    P = [F, LP, NOTES, R / "brief/runs" / ID, *(R / "brief/gen").glob(f"{ID.replace('-', '')}*.py"), R / "content/stage" / ID / "voice.json"]
    W = words_of_this_mac()
    for p in P:
        for f in ([p] if p.is_file() else p.rglob("*") if p.is_dir() else []):
            if f.is_file() and f.suffix not in (".png", ".jpg", ".pyc", ".wav", ".DS_Store") and f.name != ".DS_Store":
                m = W.search(f.read_text(errors="ignore"))
                if m: say("private", f"{f.relative_to(TOP)}: {m[0]}")


def quick():
    """The checks that need some seconds and no browser come first: a fault there stops, before a slow check begins."""
    if LP.exists():
        c, o = run(sys.executable, R / "site/validate.py", LP); L = [l for l in o.split("\n") if "warn:" not in l]
        old = [l for l in L if re.search(r"error: stage( voice step \d+)?: (the audio does not say|audio for \d+ steps)", l)]      # the words come first, the voice of the diagram comes later
        if old: print(f"LOOK diagram: the voice of {len(old)} steps is from older words (later: tools/stageq.py {ID})")
        E = [l for l in L if "error:" in l and l not in old]
        if E or c and not old: say("validate", tail("\n".join(E or L), 14))
    if (F / "story.json").exists():
        c, o = run(sys.executable, CV, F, "text")
        if c or re.search(r"\bCHECK\b", o): say("text", tail("\n".join(l for l in o.split("\n") if "CHECK" in l) or o, 14))


if WHAT == "private": private(); print("\n".join(bad) or f"private: nothing found in {ID}"); sys.exit(bool(bad))
quick()
if bad: print("\n".join(bad)); print(f"NOT READY: {len(bad)} (the quick checks; the slow ones did not start)"); sys.exit(1)
if WHAT in ("words", "all"): words()
if WHAT in ("scenes", "all"): scenes()
private(); print("\n".join(bad)); print(f"NOT READY: {len(bad)}" if bad else f"READY {WHAT}"); sys.exit(bool(bad))
