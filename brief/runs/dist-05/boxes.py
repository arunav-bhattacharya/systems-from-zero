#!/usr/bin/env python3
"""Run each terminal box of the page of dist-05 in one shell, as a reader does, with containers of its own. Run: python3 brief/runs/dist-05/boxes.py [zsh|bash] [1,6,7,2,3,5,4,8]
The numbers are another order of the boxes. Box 1 comes first, and box 8 last, because it takes all away."""
import json, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/dist-05.json").read_text()); sh = (sys.argv[1:] or ["zsh"])[0]; order = [int(x) for x in sys.argv[2].split(",")] if len(sys.argv) > 2 else range(1, 9)
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + L["sections"][i - 1]["try"]["code"]["src"] for i in order) + "echo '== end of the boxes'\n"
assert src.count("docker compose --progress quiet") == 1
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src.replace("docker compose --progress quiet", "docker compose --progress quiet -p sfz-dist05-page"))
p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not re.search(r"^ *(\S+ )?(Container|Network|Volume|Image) ", l)) + "\n"
assert log.rstrip().endswith("== end of the boxes"), log[-2000:]
(R / f"brief/runs/dist-05/boxes{'-order' if len(sys.argv) > 2 else '' if sh == 'zsh' else '-' + sh}.log").write_text(log); print(log)
