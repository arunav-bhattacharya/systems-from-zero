"""page.py: types each box of the page "Two-phase commit" into real terminals, as a reader does, and writes what the reader sees into page.log.

  uv run -q --with pexpect python brief/runs/txn-07/page.py         needs Docker, the image postgres:18 and the free port 5432

The text of the boxes comes from content/lessons/txn-07.json. "-- terminal 1 (wallets): ..." says which terminal gets the next lines, "-- now restart" restarts the server.
The project has the name sfz-txn-07-page, so the volume of the reader's own course database is not touched. It is removed at the end."""
import json, os, pathlib, re, subprocess, sys, time
import pexpect

R = pathlib.Path(__file__).resolve().parents[3]; L = json.loads((R / "content/lessons/txn-07.json").read_text()); LABS = R / "labs"
ENV = {**os.environ, "COMPOSE_PROJECT_NAME": "sfz-txn-07-page", "COMPOSE_PROGRESS": "quiet"}; DC = "docker compose -f env/postgres.yml"; OUT = []; T = {}
PROMPT = r"\r\n(\w+)=[*!]?# $"


def note(s): OUT.append(s); print(s, flush=True)
def sh(c):
    p = subprocess.run(["bash", "-c", c], cwd=LABS, env=ENV, capture_output=True, text=True); note(f"$ {c}\n{(p.stdout + p.stderr).strip()}"); return p
def clean(s): return re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", s).replace("\r", "").strip("\n")


class Term:
    def __init__(self, name, db):
        self.name = name; self.p = pexpect.spawn("bash", ["-c", f"{DC} exec -e PAGER= -e TERM=dumb db psql -U sfz -d {db}"], cwd=str(LABS), env=ENV, encoding="utf-8", dimensions=(80, 200)); self.p.expect(r"(\w+)=# ", timeout=15); self.wait = False
    def line(self, l, t=5):
        self.p.sendline(l)
        try: self.p.expect(PROMPT if l.rstrip().endswith((";",)) or l.startswith("\\") else r"\r\n\w+[-=][*!]?# $", timeout=t); note(f"[{self.name}] {clean(self.p.before)}")
        except pexpect.TIMEOUT: self.wait = time.time(); note(f"[{self.name}] {l}\n    ... it waits")
    def rest(self, t=12):
        self.p.expect(PROMPT, timeout=t); note(f"[{self.name}] after {time.time() - self.wait:.1f} s more: {clean(self.p.before)}"); self.wait = False


def box(src, first="wallets", quick=1.5):
    cur = None
    for l in src.strip().split("\n"):
        m = re.match(r"-- terminal (\d) \((\w+)\)", l)
        if m: cur = m[1]; T.get(cur) or T.update({cur: Term("terminal " + cur, m[2])}); continue
        if l.startswith("-- now restart"):
            for x in T.values():
                if x.wait: x.rest()
            T.clear(); sh(f"{DC} restart db"); sh(f"{DC} up -d --wait"); continue
        if not l.strip() or l.startswith("--"): continue
        cur = cur or "1"; T.get(cur) or T.update({cur: Term("terminal " + cur, first)}); T[cur].line(l, quick if "- 500" in l else 6)


try:
    subprocess.run(["bash", "-c", f"{DC} down -v"], cwd=LABS, env=ENV, capture_output=True); sh(f"{DC} up -d --wait")
    S = {s["try"]["title"]: s["try"] for s in L["sections"] if s.get("try")}
    note("\n== Lose 30.00 between two commits"); T["1"] = Term("terminal 1", "sfz"); box(S["Lose 30.00 between two commits"]["code"]["src"]); T.clear()
    note("\n== Look at one package from two sides"); box(S["Look at one package from two sides"]["code"]["src"])
    note("\n== Kill the server, and read again"); T["1"].line("UPDATE wallets SET balance_minor = 9000 WHERE id = 'w-17';"); T["1"].line("BEGIN;"); T["1"].line("UPDATE wallets SET balance_minor = 6000 WHERE id = 'w-18';")
    for c in S["Kill the server, and read again"]["code"]["src"].strip().split("\n"): sh(c)
    T.clear(); T["1"] = Term("terminal 1", "wallets"); T["1"].line("UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17';")
    note("\n== Run two-phase commit by hand"); box(S["Run two-phase commit by hand"]["code"]["src"])
    note("\n== Leave a payment in doubt, then recover it"); T.clear(); box(S["Leave a payment in doubt, then recover it"]["code"]["src"])
    note("\n== The commands of the picture"); box("""-- terminal 1 (wallets)
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-3@wallets';""")
    for c in ("SELECT * FROM wallets ORDER BY id", "SELECT locktype, mode, granted, pid FROM pg_locks WHERE pid IS NULL", "SELECT gid, database FROM pg_prepared_xacts"): sh(f"{DC} exec db psql -U sfz -d wallets -c '{c}'")
finally:
    subprocess.run(["bash", "-c", f"{DC} down -v -t 1"], cwd=LABS, env=ENV, capture_output=True)
    (pathlib.Path(__file__).parent / "page.log").write_text("\n".join(OUT) + "\n")
