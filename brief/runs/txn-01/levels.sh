#!/usr/bin/env bash
# levels.sh: the cells of the table of the levels (film txn-01, step 20), each one with two consoles at each level of PostgreSQL 18. Writes levels.log. bash brief/runs/txn-01/levels.sh
cd "$(dirname "$0")"; export C=sfz-txn01-levels; docker rm -fv $C > /dev/null 2>&1; trap 'docker rm -fv $C > /dev/null 2>&1' EXIT
docker run -d --name $C --cpus 1 -e POSTGRES_HOST_AUTH_METHOD=trust postgres:18 > /dev/null
until docker exec $C psql -U postgres -h 127.0.0.1 -qAtc 'select 1' > /dev/null 2>&1; do sleep .3; done
python3 - > levels.log 2>&1 <<'P'
import os, subprocess, threading, time
class Con:
    def __init__(s): s.p = subprocess.Popen(["docker", "exec", "-i", os.environ["C"], "psql", "-U", "postgres", "-h", "127.0.0.1", "-qAt", "-v", "VERBOSITY=verbose"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    def ask(s, q):
        s.p.stdin.write(q + ";\n\\echo ~~\n"); s.p.stdin.flush(); r = []
        while (l := s.p.stdout.readline().rstrip("\n")) != "~~": r.append(l)
        return " ".join(x for x in r if not x.startswith(("LOCATION", "DETAIL", "HINT")))
a, b = Con(), Con(); print("== PostgreSQL", a.ask("SHOW server_version"))
def start(l):
    a.ask("ROLLBACK"); b.ask("ROLLBACK"); a.ask("DROP TABLE IF EXISTS ivy"); a.ask("CREATE TABLE ivy (name text PRIMARY KEY, balance int)"); a.ask("INSERT INTO ivy VALUES ('main', 50), ('savings', 50)")
    a.ask(f"BEGIN ISOLATION LEVEL {l}"); b.ask(f"BEGIN ISOLATION LEVEL {l}")
M = "SELECT balance FROM ivy WHERE name = 'main'"; S = "SELECT sum(balance) FROM ivy"
for l in ("READ COMMITTED", "REPEATABLE READ", "SERIALIZABLE"):
    print(f"\n== {l}")
    start(l); b.ask("UPDATE ivy SET balance = 70 WHERE name = 'main'"); print("1 a change before its COMMIT: the other console reads main =", a.ask(M))
    start(l); x = a.ask(M); y = a.ask(S); b.ask("UPDATE ivy SET balance = 70 WHERE name = 'main'"); b.ask("INSERT INTO ivy VALUES ('new', 5)"); c = b.ask("COMMIT"); print(f"2 a later query: main {x} then {a.ask(M)}, sum of all rows {y} then {a.ask(S)}", c)
    start(l); a.ask(M); b.ask(M); a.ask("UPDATE ivy SET balance = 70 WHERE name = 'main'"); R = []; t = threading.Thread(target=lambda: R.append(b.ask("UPDATE ivy SET balance = 40 WHERE name = 'main'"))); t.start(); time.sleep(.4); a.ask("COMMIT"); t.join(); R.append(b.ask("COMMIT")); print("3 a lost change: main =", a.ask(M), "|", " ".join(R).strip() or "no error")
    start(l); a.ask(S); b.ask(S); a.ask("UPDATE ivy SET balance = balance - 40 WHERE name = 'main'"); b.ask("UPDATE ivy SET balance = balance - 40 WHERE name = 'savings'"); p = a.ask("COMMIT"); q = b.ask("COMMIT"); print("4 two payments and the rule (50 or more together): sum =", a.ask(S), "|", (p + " " + q).strip() or "no error")
print("\n== end of levels.sh")
P
