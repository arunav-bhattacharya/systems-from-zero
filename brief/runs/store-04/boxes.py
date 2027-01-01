#!/usr/bin/env python3
"""Run each box of the page of store-04 in one console, as a reader does, in a container of its own. Two minutes: python3 brief/runs/store-04/boxes.py"""
import json, pathlib, subprocess
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/store-04.json").read_text()); C = "sfz-store04-page"
src = "".join(f"\\echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1) if s.get("try"))
# one more look for the figure of the page: the head of one leaf
src = src.replace("DROP TABLE payments,", "\\echo == the head of leaf 11634\nSELECT lower, upper, special, pagesize FROM page_header(get_raw_page('payments_no_idx', 11634));\nSELECT DISTINCT itemlen FROM bt_page_items('payments_no_idx', 11634);\nDROP TABLE payments,")
subprocess.run(["docker", "rm", "-fv", C], capture_output=True); subprocess.run(["bash", str(R / "brief/runs/store-04/up.sh"), C], check=True)
try: p = subprocess.run(["docker", "exec", "-i", C, "psql", "-X", "-U", "sfz", "-P", "pager=off"], input=src, capture_output=True, text=True)
finally: subprocess.run(["docker", "rm", "-fv", C], capture_output=True)
(R / "brief/runs/store-04/boxes.log").write_text(p.stdout + p.stderr); print(p.stdout + p.stderr)
