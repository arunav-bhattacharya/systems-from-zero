#!/usr/bin/env python3
"""Run each terminal box of the page of dist-01 in one shell, as a reader does, with containers of its own. Run: python3 brief/runs/dist-01/boxes.py"""
import json, pathlib, re, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/dist-01.json").read_text()); P = "docker compose -p sfz-dist01-page"
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1)) + "echo '== end of the boxes'\n"
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src.replace("docker compose", P))
p = subprocess.run(["zsh", "-f", str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not re.search(r"^ *(\S+ )?(Container|Network|Volume|Image) ", l)) + "\n"
(R / "brief/runs/dist-01/boxes.log").write_text(log); print(log)
