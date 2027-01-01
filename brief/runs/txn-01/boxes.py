#!/usr/bin/env python3
"""Run each terminal box of the page of txn-01 in one shell, as a reader does, with a database of its own on port 55452. Run: python3 brief/runs/txn-01/boxes.py [zsh|bash]"""
import json, os, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/txn-01.json").read_text()); T = pathlib.Path(tempfile.mkdtemp()); sh = (sys.argv[1:] or ["zsh"])[0]
(T / "postgres.yml").write_text((R / "labs/env/postgres.yml").read_text().replace('"5432:5432"', '"127.0.0.1:55452:5432"').replace("mem_limit: 1g", "mem_limit: 1g\n    cpus: 2"))
P = f"docker compose -p sfz-txn01-page --project-directory env -f {T}/postgres.yml"
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1))
assert src.count("docker compose -f env/postgres.yml") == 1
(T / "boxes.sh").write_text(src.replace("docker compose -f env/postgres.yml", P))
p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(T / "boxes.sh")], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "SFZ_FERNPAY_URL": "jdbc:postgresql://localhost:55452/fernpay"})
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not re.search(r"^ *(\S+ )?(Container|Network|Volume|Image) ", l)) + "\n"
(R / f"brief/runs/txn-01/boxes{'' if sh == 'zsh' else '-' + sh}.log").write_text(log); print(log)
