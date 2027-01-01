#!/usr/bin/env bash
# wait19.sh: WAIT FOR LSN of PostgreSQL 19 with one main database and one copy. Writes wait19.log. bash brief/runs/repl-03/wait19.sh
cd "$(dirname "$0")"; export N=sfz-repl03w IMG=postgres:19
end() { docker rm -fv $N-main $N-copy > /dev/null 2>&1; docker network rm $N > /dev/null 2>&1; }; trap end EXIT; end
docker network create $N > /dev/null
docker run -d --name $N-main --hostname main --network $N --cpus 1 -e POSTGRES_USER=sfz -e POSTGRES_PASSWORD=sfz -e POSTGRES_DB=sfz $IMG > /dev/null
for i in $(seq 80); do docker exec $N-main pg_isready -q -h 127.0.0.1 -U sfz && break; sleep .3; done
docker exec -u postgres $N-main bash -c 'echo "host replication all all scram-sha-256" >> "$PGDATA/pg_hba.conf"; psql -qU sfz -c "SELECT pg_reload_conf()" > /dev/null'
docker run -d --name $N-copy --hostname copy --network $N --cpus 1 -e PGPASSWORD=sfz --entrypoint bash $IMG -c 'mkdir -p $PGDATA; chown postgres:postgres $PGDATA; chmod 700 $PGDATA
  gosu postgres pg_basebackup -h main -U sfz -D $PGDATA -X stream -R -c fast && exec gosu postgres postgres' > /dev/null
for i in $(seq 80); do docker exec $N-copy pg_isready -q -U sfz && break; sleep .3; done
python3 - > wait19.log 2>&1 <<'P'
import os, subprocess, time
N = os.environ["N"]
class Db:                                   # one open console (psql) of one database
    def __init__(s, n): s.p = subprocess.Popen(["docker", "exec", "-i", f"{N}-{n}", "psql", "-U", "sfz", "-qAt"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    def ask(s, q):
        t = time.perf_counter(); s.p.stdin.write(q.rstrip(";") + ";\n\\echo ~~\n"); s.p.stdin.flush(); r = []
        while (l := s.p.stdout.readline().rstrip("\n")) != "~~": r.append(l)
        return "\n".join(r), (time.perf_counter() - t) * 1000
main, copy = Db("main"), Db("copy"); END = lambda: main.ask("SELECT pg_current_wal_insert_lsn()")[0]
print("==", main.ask("SELECT split_part(version(), ' ', 2)")[0])
main.ask("CREATE TABLE cards (card int PRIMARY KEY, balance int); INSERT INTO cards VALUES (7, 0)"); time.sleep(1)
def show(t, db, q): a, ms = db.ask(q); print(f"{t}\n  {q}\n  -> {a}   ({ms:.1f} ms)")
pay = lambda: (main.ask("UPDATE cards SET balance = balance + 50 WHERE card = 7"), END())[1]
print("\n== 1 a normal copy"); w = pay(); show("the token of this payment", copy, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms', NO_THROW);"); show("the balance", copy, "SELECT balance FROM cards WHERE card = 7;")
print("\n== 2 the copy makes each change 3 seconds later"); copy.ask("ALTER SYSTEM SET recovery_min_apply_delay = '3s'"); copy.ask("SELECT pg_reload_conf()"); time.sleep(1); w = pay()
show("with the limit and NO_THROW", copy, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms', NO_THROW);"); show("the balance now: old", copy, "SELECT balance FROM cards WHERE card = 7;")
show("with the limit, and no NO_THROW", copy, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms');"); show("with no limit", copy, f"WAIT FOR LSN '{w}';"); show("the balance now", copy, "SELECT balance FROM cards WHERE card = 7;")
print("\n== 3 on the main database"); show("with NO_THROW", main, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms', NO_THROW);"); show("without", main, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms');")
print("\n== 4 inside a transaction that has its snapshot already"); copy.ask("BEGIN ISOLATION LEVEL REPEATABLE READ"); copy.ask("SELECT balance FROM cards"); show("Repeatable Read", copy, f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms', NO_THROW);"); copy.ask("ROLLBACK")
def many(t, n, wait):
    old = 0; A = {}; T = []
    for _ in range(n):
        w = pay(); want = main.ask("SELECT balance FROM cards WHERE card = 7")[0]; where = copy
        if wait:
            a, ms = copy.ask(f"WAIT FOR LSN '{w}' WITH (TIMEOUT '200ms', NO_THROW);"); A[a] = A.get(a, 0) + 1; T.append(ms)
            if a != "success": where = main
        old += where.ask("SELECT balance FROM cards WHERE card = 7")[0] != want
    T.sort(); print(f"{t}: {n} payments, {old} old balances", A or "", f"the wait: middle {T[len(T)//2]:.2f} ms, 99 of 100 below {T[int(len(T)*.99)]:.2f} ms" if T else "")
print("\n== 5 payment after payment, and a look at the copy after each one")
many("3 s behind, no wait", 50, False); many("3 s behind, wait, else main", 50, True)
copy.ask("ALTER SYSTEM RESET recovery_min_apply_delay"); copy.ask("SELECT pg_reload_conf()"); time.sleep(4)
many("normal, no wait", 1000, False); many("normal, wait, else main", 1000, True)
print("\n== end of wait19.sh")
P
