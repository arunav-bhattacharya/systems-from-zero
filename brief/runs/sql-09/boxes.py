#!/usr/bin/env python3
"""Run each psql box of the page of sql-09 in one console, as a reader does. From labs/: python3 ../brief/runs/sql-09/boxes.py"""
import json, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/sql-09.json").read_text())
n = [s["try"]["code"]["src"] for s in L["sections"]]
n = [c for i, c in enumerate(n, 1) if i != 3]  # box 3 and the last part of box 4 need two consoles: see film.sh
n[2] = n[2][:n[2].index("TRUNCATE")]
src = "".join(f"\\echo == box\n" + c for c in n)
src = "DROP DATABASE IF EXISTS messages;\n" + src
p = subprocess.run("docker compose -f env/postgres.yml exec -T db psql -U sfz -d course -P pager=off".split(), input=src, capture_output=True, text=True, cwd=R / "labs")
(R / "brief/runs/sql-09/boxes.log").write_text(p.stdout + p.stderr); print(p.stdout[-6500:] + p.stderr)
