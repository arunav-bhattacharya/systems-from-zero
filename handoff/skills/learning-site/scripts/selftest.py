#!/usr/bin/env python3
"""Check this skill after a change: no piece is lost, each pointer is good, the ledger refuses a weak proof.

  python3 selftest.py [--source PLAYBOOK.md]    with --source: each line of the playbook is in a reference file or in SKILL.md"""
import json, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parent.parent; bad = []
P = json.loads((R / "assets/pieces.json").read_text())["pieces"]; ref = R / "references"
own = (ref / "owner-decisions.md").read_text()
asks = [re.sub(r"\s+", " ", m) for m in re.findall(r"(?ms)^- \[O\] (.+?)(?=^- |^#|^\||\Z)", own)]
keys = [k for p in P for k in p["o"]]
for x in asks:
    if not any(x.startswith(k) for k in keys): bad.append("no piece for the request: " + x[:90])
for k in keys:
    if not any(x.startswith(k) for x in asks): bad.append("a piece names a request that is not there: " + k)
for p in P:
    f = re.match(r"[\w/.-]+\.md", p["see"])
    if not f or not (ref / f.group(0)).exists(): bad.append(f"{p['id']}: no file {p['see']}")
    h = re.search(r'"(.+?)"', p["see"])
    if f and h and h.group(1) not in (ref / f.group(0)).read_text(): bad.append(f"{p['id']}: no heading {h.group(1)}")
S = (R / "SKILL.md").read_text()
for m in set(re.findall(r"`([\w/.-]+\.(?:md|py|json|css|js))`", S)):
    if not any((b / m).exists() for b in (R, ref, R / "scripts", R / "assets/engine", R / "assets/engine/site", R / "assets/engine/site/stage", ref / "companions/origin-design-system/references", ref / "companions/origin-design-system/assets")):
        bad.append("SKILL.md names a file that is not there: " + m)
if len(re.search(r"description: (.+)", S).group(1)) > 1024: bad.append("the description is over 1024 characters")
if len(list(R.rglob("SKILL.md"))) != 1: bad.append("more than one SKILL.md")
with tempfile.TemporaryDirectory() as d:
    run = lambda *a: subprocess.run([sys.executable, str(R / "scripts/pieces.py"), "--file", d + "/l.json", *a], capture_output=True, text=True).returncode
    for want, a in [(0, ["init", "--mode", "site", "--lessons", "x1"]), (1, ["gate", "all"]), (1, ["done", "S4", "ok"]), (1, ["na", "S4", "not needed on this site"]), (0, ["done", "S4", "16 px under 18 px on 3 pages"]),
                    (1, ["done", "D2", "seven lines are in the file"]), (0, ["waive", "S11", "owner: no playlist page"]), (1, ["init"]), (1, ["gate", "stage", "--lesson", "x1"])]:
        if (run(*a) != 0) != bool(want): bad.append(f"pieces.py {a}: wrong exit code")
    led = json.loads(pathlib.Path(d + "/l.json").read_text())
    for k in led["state"]: run("done", k, "a proof that a person can check")
    if run("gate", "all"): bad.append("the gate stays closed when each piece is done")
# the builder makes the example lesson (needs: pip install markdown pygments)
try:
    import markdown, pygments, shutil  # noqa: F401
    with tempfile.TemporaryDirectory() as d:
        E = pathlib.Path(d) / "e"; shutil.copytree(R / "assets/engine", E)
        v = subprocess.run([sys.executable, "site/validate.py", "--all"], cwd=E, capture_output=True, text=True)
        b = subprocess.run([sys.executable, "site/build.py"], cwd=E, capture_output=True, text=True)
        if v.returncode or "1/1 lessons ready" not in b.stdout: bad.append("the builder does not make the example: " + (v.stdout + b.stderr)[-600:])
        s1 = subprocess.run([sys.executable, str(R / "scripts/stage_page.py"), str(E / "content/lessons/conc-03.json"), d + "/s.html"], capture_output=True, text=True)
        if s1.returncode: bad.append("stage_page.py: " + s1.stderr[-300:])
except ImportError:
    print("note: no markdown or pygments, so the builder is not tested")
if "--source" in sys.argv:
    src = pathlib.Path(sys.argv[sys.argv.index("--source") + 1]).read_text()
    # SKILL.md says the head and section 1 (how to use the file) in its own words, and the section titles are the file names
    src = re.sub(r"(?m)^## \d\. .*$", "", src[src.index("\n## 2. ") + 1:]);
    norm = lambda t: re.sub(r"\W+", " ", t).lower().strip()
    hay = norm(" ".join(f.read_text() for f in [R / "SKILL.md", *ref.glob("*.md")])); n = 0
    for ln in src.splitlines():
        t = norm(ln)
        if len(t) < 12: continue
        n += 1
        # a pointer to a section of the playbook is a pointer to a file here: compare the words around it
        if any(x.strip() not in hay for x in re.split(r"\bsection \d\b", t)): bad.append("not in the skill: " + ln.strip()[:130])
    print(n, "lines of the source compared")
print("\n".join(bad) if bad else f"0 problems ({len(P)} pieces, {len(asks)} requests of the owner)"); sys.exit(bool(bad))
