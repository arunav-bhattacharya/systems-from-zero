#!/usr/bin/env python3
"""Run each box of the page of store-07 in one console, as a reader does, in a container of its own. Four minutes: python3 brief/runs/store-07/boxes.py"""
import json, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/store-07.json").read_text()); C = "sfz-store07-page"
src = "".join(f"\\echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1) if s.get("try"))
subprocess.run(["docker", "rm", "-fv", C], capture_output=True); subprocess.run(["bash", str(R / "brief/runs/store-07/up.sh"), C], check=True)
try: p = subprocess.run(["docker", "exec", "-i", C, "psql", "-X", "-U", "sfz", "-P", "pager=off"], input=src, capture_output=True, text=True)
finally: subprocess.run(["docker", "rm", "-fv", C], capture_output=True)
(R / "brief/runs/store-07/boxes.log").write_text(p.stdout + p.stderr); print(p.stderr)
