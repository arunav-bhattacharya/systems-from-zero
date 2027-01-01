#!/usr/bin/env python3
"""Run each terminal box of the page of txn-02 in one shell, as a reader does, with databases of its own on the ports 55462 and 55463. Run: python3 brief/runs/txn-02/boxes.py [zsh|bash]"""
import json, os, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/txn-02.json").read_text()); T = pathlib.Path(tempfile.mkdtemp()); sh = (sys.argv[1:] or ["zsh"])[0]
src = "cd labs\n" + "".join(f"echo '== box {i}'\n" + s["try"]["code"]["src"] for i, s in enumerate(L["sections"], 1))
for kind, old, port, mem in (("postgres", '"5432:5432"', "127.0.0.1:55462:5432", "mem_limit: 1g"), ("mysql", '"3306:3306"', "127.0.0.1:55463:3306", "mem_limit: 768m")):
    y = (R / f"labs/env/{kind}.yml").read_text(); assert old in y and mem in y
    (T / f"{kind}.yml").write_text(y.replace(old, f'"{port}"').replace(mem, mem + "\n    cpus: " + ("2" if kind == "postgres" else "1")))
    call = f"docker compose -f env/{kind}.yml"; assert src.count(call) == 1
    src = src.replace(call, f"docker compose -p sfz-txn02-page-{kind} --project-directory env -f {T}/{kind}.yml")
(T / "boxes.sh").write_text(src + "echo '== end of the boxes'\n")
p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(T / "boxes.sh")], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env={**os.environ, "SFZ_GREENLEAF_URL": "jdbc:postgresql://localhost:55462/greenleaf"})
log = "\n".join(l.rstrip() for l in p.stdout.splitlines() if not re.search(r"^ *(\S+ )?(Container|Network|Volume|Image) ", l))
assert log.rstrip().endswith("== end of the boxes"), log[-2000:]
(R / f"brief/runs/txn-02/boxes{'' if sh == 'zsh' else '-' + sh}.log").write_text(log.rstrip().removesuffix("== end of the boxes").rstrip() + "\n"); print(log)
