#!/usr/bin/env python3
"""Run each terminal box of the page of enc-03 in one shell, as a reader does, with a database of its own. It needs the port 5432. Run: python3 brief/runs/enc-03/boxes.py"""
import json, pathlib, subprocess, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/enc-03.json").read_text()); P = "docker compose -p sfz-enc03-page"
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1))
src = src.replace("docker compose", P).replace("postgres.yml down", "postgres.yml down -v")
f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(src)
p = subprocess.run(["zsh", "-f", str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not any(w in l for w in ("Container", "Network", "Volume", "Image postgres"))) + "\n"
(R / "brief/runs/enc-03/boxes.log").write_text(log); print(log)
