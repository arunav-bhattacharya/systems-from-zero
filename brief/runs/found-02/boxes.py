#!/usr/bin/env python3
"""Run each terminal box of the page of found-02 in one shell, as a reader does. The Kotlin boxes are in film.log. Run: python3 brief/runs/found-02/boxes.py"""
import json, pathlib, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/found-02.json").read_text())
src = "export HOME=" + tempfile.mkdtemp() + "\n" + "".join(f"echo == box {i}\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1) if s["try"]["code"]["lang"] == "bash")
src += "echo == with one slow payment\nsed -i.bak '42s/8000/50/' times.txt; sort -n times.txt | sed -n '50p;99p'\n"
p = subprocess.run(["bash"], input=src, capture_output=True, text=True)
(R / "brief/runs/found-02/boxes.log").write_text(p.stdout + p.stderr); print(p.stdout + p.stderr)
