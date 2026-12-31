"""The stages of cv.py that check a film before it is made: slides, signs, read, scan, panel, record. cv.py loads this file and gives its own names as `c` (c["F"] the story folder, c["W"] the work folder, c["STEPS"] ...).
How to use them: references/check.md and references/signs.md."""
import hashlib, json, os, pathlib, re, shutil, subprocess, sys, time

K = pathlib.Path(__file__).resolve().parent
# words that tell a problem: only a hint for read(), the picture decides
BAD = re.compile(r"\b(wrong|fail(s|ed|ure)?|fault|error|mistake|breaks?|broke|broken|lost|loses|lie[sd]?|invent(s|ed)?|leaks?|stolen|crash(es|ed)?|too (late|much|many|slow|large|long|expensive)|cannot|does not (know|work|fit|help|see|stop|exist)|do not (know|work|fit)|danger(ous)?|never (came|comes|arrives|sees|saw)|missing|refuses?|problem|bad|worse|false|nobody)\b", re.I)
SCANS = {"tilt": "straight, no large yellow area", "clash": "signs on letters or around nothing", "stray": "signs at a wrong place", "letters": "white words on red and green labels", "panel": "texts of the opening", "cross": "the title on the moving panel, a red line beside the title", "fonts": "three fonts, commands in the code font", "tight": "texts at a line or an edge", "fall": "blocks over a title", "words": "course numbers in the picture"}
RECORD = ("story", "analogy", "cues", "faults", "signs", "list", "open")


def make(c):
    F, W, S, STEPS, C, node = c["F"], c["W"], c["S"], c["STEPS"], c["C"], c["node"]; name = S.get("lesson") or F.name; line = lambda i, j: STEPS[i]["lines"][j]

    def sheets(items, out, cols, w, per):
        """items: [picture, head, sentence, red] -> out-1.jpg, out-2.jpg ..."""
        L = []
        for p in range(0, len(items), per):
            f = W / f"{out}-{p // per + 1}.jpg"; j = W / f"{out}.json"; j.write_text(json.dumps({"out": str(f), "cols": cols, "w": w, "items": [{"img": str(a), "head": b, "text": t, "red": r} for a, b, t, r in items[p:p + per]]}, ensure_ascii=False))
            code, o = node(K / "sheet.cjs", j); j.unlink(); L.append(str(f))
            if code: print(o); return L
        return L

    def story_steps():
        """the steps of the everyday story: view.analogy of story.json, and steps 3 to 7 with rooms or people. A told action can be over at the end of its sentence, so these get three pictures"""
        a = (S.get("view") or {}).get("analogy") or []; R = set(range(a[0], a[-1] + 1)) if a else {3}; s = "".join(f.read_text() for f in sorted(F.glob("scenes*.js")) if f.name != "scenes0.js")
        for n in range(3, min(7, len(STEPS))):
            m = re.search(rf"S\[{n}\] = function.*?(?=\n\s*S\[\d+\] = |\Z)", s, re.S)
            if m and re.search(r"draw\('|\.who\(|\.pic\(|k\.iso|Room|room\(|\.lobby|\.kit\(|People|halo", m[0]): R.add(n)
        return sorted(R)

    def slides(which=""):
        """all slides of the film with their sentences, five in a row -> slides-1.jpg ... With step numbers (slides 3,7) only these steps -> slides-some-1.jpg"""
        c["build"](); only = "" if which in ("", "all") else which; d = W / "slides.tmp"; shutil.rmtree(d, ignore_errors=True); R = story_steps()
        with c["eyes"](): code, o = node(K / "slides.cjs", W, ",".join(map(str, R)), d, *([only] if only else []))
        if o: print(o[:600])
        P = []
        for i, s in enumerate(STEPS):
            for j, t in enumerate(s["lines"]):
                for q, h in (("-35", " (1/3)"), ("-70", " (2/3)"), ("", "")):
                    f = d / f"{i + 1}.{j + 1}{q}.png"
                    if f.exists(): P.append((f, f"{i + 1}.{j + 1}{h}", t, bool(h)))
        out = "slides-some" if only else "slides"
        for f in W.glob("slides-some-*.jpg" if only else "slides-*.jpg"): f.unlink()
        with c["eyes"](): L = sheets(P, out, 5, 384, 30)
        shutil.rmtree(d, ignore_errors=True); print(f"  the everyday story: steps {', '.join(map(str, R))} (three pictures for each sentence). Look at each sheet:"); print("\n".join(L)); return code

    def signs():
        """signs.txt of the story folder -> parts-cues.js, and one picture for each sign -> signs-1.jpg"""
        f = F / "signs.txt"
        if not f.exists(): sys.exit(f"no list {f}. One line for each sign: step.sentence | the spoken word | bad, good or look | words that stand in the picture | stay or once")
        c["build"](); T = json.loads((W / "words.json").read_text()) if (W / "words.json").exists() and not (W / "draft.json").exists() else json.loads(c["times"]()); out, G, L, draw = [], {}, [], []
        for r in f.read_text().splitlines():
            r = r.strip()
            if not r or r[0] == "#": continue
            q = [x.strip() for x in r.split("|")]; m = re.match(r"(\d+)\.(\d+)$", q[0])
            if len(q) > 2 and q[2] == "draw": draw.append(r); continue
            if len(q) != 5 or not m or q[2] not in ("look", "bad", "good") or q[4] not in ("stay", "once"): out.append(f"this line is not right: {r}"); continue
            s, b, w = int(m[1]), int(m[2]), q[1].lower().lstrip("@")
            if s == 1: out.append(f"step 1 has its own signs (cue in KIT.scr): {r}"); continue
            try: ws = [z[0] for z in T[s - 1][b - 1]]
            except IndexError: out.append(f"there is no sentence {q[0]}"); continue
            if w.split("#")[0].split("+")[0] not in ws: out.append(f'{q[0]} has no word "{w}". Its words: {" ".join(x for x in ws if x != "$end")}'); continue
            G.setdefault(s, []).append([b, w, q[2], q[3], 1 if q[4] == "stay" else 0]); L.append((s, b, q))
        if out: print("\n".join("CHECK " + x for x in out)); return len(out)
        new = "// signs on the things that the voice explains, made from signs.txt by cv.py DIR signs\nKIT.cues = {" + ",\n ".join(json.dumps(str(z)) + ": " + json.dumps(G[z], ensure_ascii=False) for z in G) + "};\n"; p = F / "parts-cues.js"
        if not p.exists() or p.read_text() != new: p.write_text(new)
        c["build"](); d = W / "signs.tmp"; shutil.rmtree(d, ignore_errors=True); d.mkdir()
        with c["eyes"](): code, o = node(K / "stills.cjs", W, d, json.dumps([[a, b] for a, b, _ in L]))
        if code: print("\n".join("CHECK " + x for x in o.split("\n"))); return 1
        for x in W.glob("signs-*.jpg"): x.unlink()
        with c["eyes"](): R = sheets([(d / f"{n}.png", f"{q[0]} {q[2]} “{q[3][:40]}” {q[4]}", line(s - 1, b - 1), True) for n, (s, b, q) in enumerate(L)], "signs", 4, 480, 20)
        shutil.rmtree(d, ignore_errors=True); print(f"  {len(L)} signs. Look at each sheet:"); print("\n".join(R)); [print("  still to draw: " + x) for x in draw]; return 0

    def read(which=""):
        """the film as text: + comes, * lights up, > moves, @ the second. `read open`: only the sentences to look at first"""
        c["build"]()
        with c["eyes"](): code, o = node(K / "events.cjs", f"{name}={W}")
        if code or not (W / "events.json").exists(): print(o); return 1
        E = {x["at"]: x for x in json.loads((W / "events.json").read_text())}; n = 0
        for i, s in enumerate(STEPS):
            if i == 0: continue      # the opening has its own rules (references/opening.md)
            old = None
            if which != "open": print(f"\n== step {i + 1}: {s['title']}")
            for j, t in enumerate(s["lines"]):
                a = f"{i + 1}.{j + 1}"; e = E[a]; f = lambda k: [q for q in e["ev"] if q[1] == k and (q[2] or k == "move")]; ts = sorted(q[0] / 1000 for q in e["ev"] if q[1] != "off"); gap = max((b - x for x, b in zip([0] + ts, ts + [e["t"]])), default=e["t"]); fl = ""
                if not ts: fl = " [NOTHING HAPPENS]"
                elif gap > 4: fl = f" [still {gap:.1f} s]"
                if BAD.search(t) and not e["red"] and not any(q[3] for q in e["ev"]): fl += " [a problem, and nothing red]"
                n += bool(fl)
                if which == "open":
                    if fl: print(f"  {a}{fl} {t}")
                    continue
                g = lambda q: f"{q[2][:34]}@{q[0] / 1000:.1f}"; print(f"{a} ({e['t']:.1f} s){fl} {t}\n      " + " ".join(["+" + g(q) for q in f("on")][:5] + ["*" + g(q) for q in f("now")][:5] + ([">moves"] if f("move") else [])))
                if e["vis"] != old and (fl or j == len(s["lines"]) - 1): print("      here: " + " | ".join(v[:46] for v in e["vis"])[:900]); old = e["vis"]
        print(f"  {n} sentences to look at first. This is only a hint: judge every sentence by its picture"); return 0

    def scan():
        """what a program can find: SCANS above. 0 = clean"""
        c["build"](); bad = 0; os.environ["COURSE"] = C["course"]; os.environ["FONTS"] = f'{S.get("font") or C["font"]}|{S.get("hand") or C["hand"]}'
        with c["eyes"]():
            for k, what in SCANS.items():
                code, o = node(K / f"{k}.cjs", f"{name}={W}"); bad += code != 0; print(f"[{k}: {what}] {o}", flush=True)
        return bad

    def panel():
        """the opening from one second before the panel comes to its end, 16 pictures -> panel.png"""
        s = "".join(f.read_text() for f in sorted(F.glob("scenes*.js"))); T = json.loads((W / ("draft.json" if (W / "draft.json").exists() else "clip/timeline.json")).read_text())["scenes"][0]; w = json.loads((W / "words.json").read_text())[0] if (W / "words.json").exists() else []; m = re.search(r"three: \[(\d+)(?:, '@([a-z0-9]+)(?:#(\d))?)?", s); a = 0
        if m and int(m[1]) > 0:
            b = int(m[1]); a = T["lines"][b - 1]["start"] - T["start"]; z = [q[1] for q in w[b - 1] if q[0] == m[2]] if m[2] and w else []; a += (z[int(m[3] or 1) - 1] / 1000 if z else 0) - .5
        a, z = max(0, a), T["end"] - T["start"] - .4; c["build"]()
        with c["eyes"](): code, o = node(K.parent / "motion.cjs", W, 1, f"{15 / (z - a):.3f}", f"{a:.1f}", f"{z:.1f}", W / "panel.png", 4)
        print(o); code2, o = node(K / "panel.cjs", f"{name}={W}"); print("  texts: " + o); return int(code != 0 or code2 != 0)

    def source(): return hashlib.sha256(b"".join(p.name.encode() + p.read_bytes() for p in [F / "story.json", *sorted(F.glob("scenes*.js")), *sorted(F.glob("parts*.js")), *F.glob("commands.txt")]) + (b"zsh" if c["terminal"](S, C) == "zsh" else b"")).hexdigest()[:16]
    def path(): return pathlib.Path(os.path.normpath(pathlib.Path(C["_at"]) / C["records"])) / f"{name}.txt" if C["records"] else F / "record.txt"

    def record():
        """closes the check: seven lines that the checker wrote, and the fingerprint of the film that was checked"""
        p = path(); newest = max(f.stat().st_mtime for f in [F / "story.json", *F.glob("*.js"), *F.glob("commands.txt")]); L = [x for x in p.read_text().splitlines() if x.strip() and not x.startswith("film:")] if p.exists() else []; miss = [k for k, x in zip(RECORD, L + [""] * 7) if not x.startswith(k + ":") or not x.split(":", 1)[1].strip()]
        if miss or len(L) != 7: sys.exit(f"{p} needs seven lines, in this order: {', '.join(k + ':' for k in RECORD)} (missing or wrong: {', '.join(miss) or 'too many lines'}). See references/check.md")
        if "NEW WORDS" in L[0]: sys.exit("the story needs new words first")
        if not [f for f in W.glob("slides-*.jpg") if f.stat().st_mtime > newest]: sys.exit("the film changed after its last slides: run slides (all, or the changed steps), look at them, then record")
        p.write_text("\n".join(L) + f"\nfilm: {source()} {time.strftime('%Y-%m-%d %H:%M')}\n"); print(f"  {p}: this film can be made"); return 0

    def gate():
        """no film without its record, if cv.json has the key "records" """
        if not C["records"]: return
        p = path(); m = re.search(r"^film: (\w+)", p.read_text(), re.M) if p.exists() else None
        if not m: sys.exit(f"no film yet: nobody closed the check of {name}. Look at every slide (slides), write {p}, then run record. See references/check.md")
        if m[1] != source(): sys.exit(f"no film yet: {name} changed after its check. Look at the changed steps (slides 3,7), then run record again")

    return {"slides": slides, "signs": signs, "read": read, "scan": scan, "panel": panel, "record": record}, gate
