#!/usr/bin/env python3
"""Run each terminal box of the page of cache-06 in one shell, as a reader does. It needs the port 6379. Run: python3 brief/runs/cache-06/boxes.py"""
import json, pathlib, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/cache-06.json").read_text())
src = "set -u\ncd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1))
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src)
p = subprocess.run(["zsh", "-f", str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = "\n".join(l for l in p.stdout.splitlines() if not any(w in l for w in ("Container", "Network", "Volume"))) + "\n"
(R / "brief/runs/cache-06/boxes.log").write_text(log); print(log)
