#!/usr/bin/env python3
"""Run each box of the page of store-07 in one console, as a reader does, in a container of its own. Four minutes: python3 brief/runs/store-07/boxes.py"""
import json, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/store-07.json").read_text()); C = "sfz-store07-page"
src = "".join(f"\\echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1) if s.get("try"))
# one more look before the tables go: the disk that a reader needs, and the second run of the plan with the two steps under one
join = L["sections"][1]["try"]["code"]["src"].split("EXPLAIN")[2]
src = src.replace("\\echo == box 3\n", "\\echo == box 2, the last plan again\nEXPLAIN" + join + "\\echo == box 3\n")
src = src.replace("DROP TABLE payments,", "\\echo == the disk: tables and indexes, and the log\nSELECT pg_size_pretty(pg_database_size('sfz')) AS database, (SELECT pg_size_pretty(sum(size)) FROM pg_ls_waldir()) AS log;\nDROP TABLE payments,")
subprocess.run(["docker", "rm", "-fv", C], capture_output=True); subprocess.run(["bash", str(R / "brief/runs/store-07/up.sh"), C], check=True)
try: p = subprocess.run(["docker", "exec", "-i", C, "psql", "-X", "-U", "sfz", "-P", "pager=off"], input=src, capture_output=True, text=True)
finally: subprocess.run(["docker", "rm", "-fv", C], capture_output=True)
(R / "brief/runs/store-07/boxes.log").write_text(p.stdout + p.stderr); print(p.stderr)
