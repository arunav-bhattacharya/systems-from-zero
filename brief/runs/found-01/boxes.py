#!/usr/bin/env python3
"""Run each terminal box of the page of found-01 in one shell, as a reader does, with an own folder of its own. Run: python3 brief/runs/found-01/boxes.py [zsh|bash]
Part 7 deletes the folder fernpay, so the home folder of this run is a temporary one. Gradle still uses the normal one."""
import json, os, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/found-01.json").read_text()); sh = (sys.argv[1:] or ["zsh"])[0]
home = tempfile.mkdtemp()
src = f"export GRADLE_USER_HOME={os.path.expanduser('~/.gradle')}\nexport HOME={home}\ncd {R}/labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1)) + "echo '== end of the boxes'\n"
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src)
p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = re.sub(r"[ \t]+$", "", p.stdout, flags=re.M)
assert log.rstrip().endswith("== end of the boxes") and not (pathlib.Path(home) / "fernpay").exists() and home not in log and str(R) not in log, log[-3000:]
(R / f"brief/runs/found-01/boxes{'' if sh == 'zsh' else '-' + sh}.log").write_text(log); print(log)
