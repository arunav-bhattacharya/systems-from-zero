#!/usr/bin/env python3
"""Run each psql box of the page of sql-03 in one console, as a reader does. From labs/: python3 ../brief/runs/sql-03/boxes.py"""
import json, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/sql-03.json").read_text())
src = "".join(f"\\echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1) if s["try"]["code"]["lang"] == "postgresql")
src += "\\echo == clean\n\\c course\nDROP DATABASE shop;\n"
src = "DROP DATABASE IF EXISTS shop;\n" + src
p = subprocess.run("docker compose -f env/postgres.yml exec -T db psql -U sfz -d course -P pager=off".split(), input=src, capture_output=True, text=True, cwd=R / "labs")
(R / "brief/runs/sql-03/boxes.log").write_text(p.stdout + p.stderr); print(p.stdout[-6500:] + p.stderr)
