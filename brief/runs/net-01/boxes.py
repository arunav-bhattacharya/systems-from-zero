#!/usr/bin/env python3
"""Run each terminal box of the page of net-01 in one shell, as a reader does. Run: python3 brief/runs/net-01/boxes.py"""
import json, pathlib, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/net-01.json").read_text())
src = "set -u\ncd labs\n" + "".join(f"echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1))
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src)
p = subprocess.run(["bash", str(f)], cwd=R, stdin=subprocess.DEVNULL, capture_output=True, text=True)
log = "\n".join(l for l in (p.stdout + p.stderr).splitlines() if "Container" not in l and "Network" not in l) + "\n"
(R / "brief/runs/net-01/boxes.log").write_text(log); print(log)
