#!/usr/bin/env python3
"""Run each terminal box of the page of dist-05 in one shell, as a reader does, with containers of its own. Run: python3 brief/runs/dist-05/boxes.py [zsh|bash]"""
import json, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/dist-05.json").read_text()); sh = (sys.argv[1:] or ["zsh"])[0]
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1)) + "echo '== end of the boxes'\n"
assert src.count("docker compose --progress quiet") == 1
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src.replace("docker compose --progress quiet", "docker compose --progress quiet -p sfz-dist05-page"))
p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not re.search(r"^ *(\S+ )?(Container|Network|Volume|Image) ", l)) + "\n"
assert log.rstrip().endswith("== end of the boxes"), log[-2000:]
(R / f"brief/runs/dist-05/boxes{'' if sh == 'zsh' else '-' + sh}.log").write_text(log); print(log)
