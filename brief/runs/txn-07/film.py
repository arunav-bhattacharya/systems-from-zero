"""film.py: runs each SQL command of the film "Two-phase commit" in real psql consoles and writes what a person sees.

  uv run -q --with pexpect python brief/runs/txn-07/film.py          needs Docker and the image postgres:18

It has two parts that do not need each other, so they run at the same time, each with a server of its own (docker compose, the
projects sfz-txn-07-one and sfz-txn-07-two): "one" is one database (transaction, commit, crash, log, lock), "two" is the payment
over two databases. The logs are film-one.log and film-two.log. The script removes its containers and volumes at the end."""
import os, pathlib, re, subprocess, sys, tempfile, time
import pexpect

LOOK = "SELECT * FROM wallets\n  ORDER BY id;"
HERE = pathlib.Path(__file__).parent
PART = (sys.argv[1:] or [""])[0]
NAME = f"sfz-txn-07-{PART}-db-1"
LAB = pathlib.Path(tempfile.mkdtemp()) / "pay-lab"      # the folder of the film, with its compose.yaml and the log of the coordinator
os.environ["COMPOSE_PROJECT_NAME"] = f"sfz-txn-07-{PART}"; os.environ["COMPOSE_PROGRESS"] = "plain"
LOG = []


def sh(*a, check=True):
    p = subprocess.run(a, capture_output=True, text=True)
    if check and p.returncode: sys.exit(f"{a}: {p.stderr}")
    return (p.stdout + p.stderr).strip()


def term(cmd):
    """A command in the terminal of the film, in the folder pay-lab."""
    p = subprocess.run(["bash", "-c", cmd], cwd=LAB, capture_output=True, text=True); note(f"$ {cmd}\n{(p.stdout + p.stderr).strip()}".strip())


def note(t):
    LOG.append(t); print(t, flush=True)


def ready():
    for _ in range(60):
        if subprocess.run(["docker", "exec", NAME, "pg_isready", "-h", "127.0.0.1", "-U", "sfz"], capture_output=True).returncode == 0: return
        time.sleep(0.5)
    sys.exit("the server does not start")


class Console:
    """One psql window. type() sends a command and gives the text that stands on the screen after it."""
    def __init__(self, title, db):
        self.title, self.db = title, db
        self.p = pexpect.spawn("docker", ["exec", "-it", "-e", "PAGER=", "-e", "TERM=dumb", NAME, "sh", "-c", f"echo PID=$$; exec psql -U sfz {db}"], encoding="utf-8", dimensions=(60, 200))
        self.p.expect(r"PID=(\d+)", timeout=8); self.pid = self.p.match[1]
        self.p.expect(rf"{db}=# ", timeout=8)

    def type(self, sql, wait=True, t=6):
        lines = sql.strip("\n").split("\n"); start = time.time()
        for l in lines: self.p.sendline(l)
        if not wait:
            time.sleep(1.0)
            note(f"[{self.title}] {self.db}> {sql}\n    (no answer: the console waits)"); return ""
        return self.answer(sql, t, start)

    def answer(self, sql="", t=6, start=None):
        self.p.expect(rf"\r\n{self.db}=[*!]?# $", timeout=t)
        out = re.sub(r"\x1b\[[0-9;?]*[a-zA-Z]", "", self.p.before).replace("\r", "")
        took = f"   [{time.time() - start:.2f} s]" if start else ""
        note(f"[{self.title}]{took}\n{out.strip(chr(10))}\n{self.p.after.strip()}"); return out

    def close(self):
        """The program stops hard: psql is killed inside the container. (To close only the window here leaves it alive, with its locks.)"""
        subprocess.run(["docker", "exec", NAME, "sh", "-c", f"kill -9 {self.pid}"], capture_output=True); self.p.close(force=True); time.sleep(0.3)


SETUP = """CREATE DATABASE wallets;
CREATE DATABASE payouts;
\\c wallets
CREATE TABLE wallets (id text PRIMARY KEY, balance_minor bigint NOT NULL CHECK (balance_minor >= 0));
INSERT INTO wallets VALUES ('w-17', 10000), ('w-18', 5000);
\\c payouts
CREATE TABLE merchant_balances (id text PRIMARY KEY, balance_minor bigint NOT NULL);
CREATE TABLE payout_entries (transfer_id text PRIMARY KEY, merchant_id text NOT NULL, amount_minor bigint NOT NULL);
INSERT INTO merchant_balances VALUES ('m-cafe', 0);
"""


def psql(db, sql): return sh("docker", "exec", NAME, "psql", "-U", "sfz", "-d", db, "-c", sql)
def again(): psql("wallets", "UPDATE wallets SET balance_minor = CASE id WHEN 'w-17' THEN 10000 ELSE 5000 END"); psql("payouts", "UPDATE merchant_balances SET balance_minor = 0"); psql("payouts", "TRUNCATE payout_entries")


def start():
    LAB.mkdir(parents=True, exist_ok=True)
    (LAB / "compose.yaml").write_text("services:\n  db:\n    image: postgres:18\n    environment: {POSTGRES_USER: sfz, POSTGRES_PASSWORD: sfz}\n")
    subprocess.run(["docker", "compose", "up", "-d"], cwd=LAB, check=True, capture_output=True)
    ready(); time.sleep(1); ready()
    subprocess.run(["docker", "exec", "-i", NAME, "psql", "-q", "-U", "sfz"], input=SETUP, text=True, check=True, capture_output=True)
    note("server: PostgreSQL " + psql("wallets", "SHOW server_version").split("\n")[2].strip())


def one():
    note("\n== two changes, no transaction: the program stops between them")
    a = Console("console 1", "wallets")
    a.type(LOOK)
    a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 1000\n  WHERE id = 'w-17';")
    a.close(); a = Console("console 1, new", "wallets"); a.type(LOOK); again()

    note("\n== the same with BEGIN: the program stops between them")
    a.type("BEGIN;"); a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 1000\n  WHERE id = 'w-17';")
    a.close(); time.sleep(0.5); a = Console("console 1, new", "wallets"); a.type(LOOK)

    note("\n== commit: two consoles look at the same wallets")
    b = Console("console 2", "wallets")
    a.type("BEGIN;"); a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 1000\n  WHERE id = 'w-17';")
    a.type("UPDATE wallets\n  SET balance_minor = balance_minor + 1000\n  WHERE id = 'w-18';")
    a.type(LOOK); b.type(LOOK)
    lsn = psql("wallets", "SELECT pg_current_wal_insert_lsn()").split("\n")[2].strip()
    a.type("COMMIT;"); b.type(LOOK)
    end = psql("wallets", "SELECT pg_current_wal_insert_lsn()").split("\n")[2].strip()

    note("\n== crash: the server stops hard, right after the commit, and starts again")
    a.close(); b.close(); term("docker compose kill db"); term("docker compose start db"); ready()
    note("log of the server:\n" + "\n".join(l for l in sh("docker", "logs", "--tail", "12", NAME).split("\n") if re.search("interrupted|recovery|redo|ready", l)))
    a = Console("console 1", "wallets"); a.type(LOOK)

    note("\n== the log on the disk: one transaction (pg_waldump)")
    a.type("BEGIN;"); s0 = psql("wallets", "SELECT pg_current_wal_insert_lsn()").split("\n")[2].strip()
    a.type("UPDATE wallets\n  SET balance_minor = balance_minor + 1000\n  WHERE id = 'w-17';"); a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 1000\n  WHERE id = 'w-18';"); a.type("COMMIT;")
    e0 = psql("wallets", "SELECT pg_current_wal_insert_lsn()").split("\n")[2].strip()
    note(f"from {s0} to {e0}\n" + sh("docker", "exec", "-u", "postgres", NAME, "sh", "-c", f"pg_waldump -p $PGDATA/pg_wal -s {s0} -e {e0} 2>&1 | grep -v FPI_FOR_HINT"))

    note("\n== lock: two payments, one wallet"); again()
    b = Console("coffee", "wallets"); a.title = "lunch"
    a.type("BEGIN;"); a.type("UPDATE wallets\n SET balance_minor =\n     balance_minor - 3000\n WHERE id = 'w-17';")
    t = time.time(); b.type("UPDATE wallets\n SET balance_minor =\n     balance_minor - 500\n WHERE id = 'w-17';", wait=False)
    a.type("COMMIT;"); b.answer(); note(f"coffee waited {time.time() - t:.1f} s, until the COMMIT of lunch"); b.type(LOOK); again()


def two():
    a = Console("wallets", "wallets")
    note("\n== prepared transactions are off")
    a.type("SHOW max_prepared_transactions;"); a.type("BEGIN;"); a.type("PREPARE TRANSACTION 'txf-1@wallets';")
    a.type("ALTER SYSTEM SET max_prepared_transactions = 10;"); a.close(); term("docker compose restart db"); ready()

    note("\n== phase one by hand")
    a, p = Console("wallets", "wallets"), Console("payouts", "payouts")
    a.type("SHOW max_prepared_transactions;")
    a.type("BEGIN;"); a.type("UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';"); a.type("PREPARE TRANSACTION 'txf-1@wallets';"); a.type("SELECT * FROM wallets WHERE id = 'w-17';")
    p.type("BEGIN;"); p.type("UPDATE merchant_balances SET balance_minor = balance_minor + 3000\n  WHERE id = 'm-cafe';"); p.type("PREPARE TRANSACTION 'txf-1@payouts';")
    p.type("SELECT gid, database FROM pg_prepared_xacts;"); p.type("SELECT gid, prepared, database FROM pg_prepared_xacts;")

    note("\n== in doubt: the next payment waits, and a restart does not help")
    b = Console("console 3", "wallets"); b.type("SET lock_timeout = '10s';")
    b.type("UPDATE wallets SET balance_minor = balance_minor - 500 WHERE id = 'w-17';", t=15)
    b.close(); a.close(); p.close(); term("docker compose restart db"); ready()
    a, p = Console("wallets", "wallets"), Console("payouts", "payouts")
    a.type("SELECT gid, database FROM pg_prepared_xacts;"); a.type(LOOK)

    note("\n== the line of the coordinator, by hand"); term('echo "txf-1 COMMIT" >> coordinator.log'); term("cat coordinator.log")

    note("\n== phase two by hand")
    a.type("COMMIT PREPARED 'txf-1@payouts';"); a.type("COMMIT PREPARED 'txf-1@wallets';"); p.type("COMMIT PREPARED 'txf-1@payouts';")
    a.type("SELECT * FROM wallets\n  WHERE id = 'w-17';"); p.type("SELECT * FROM merchant_balances;"); a.type("SELECT gid, database FROM pg_prepared_xacts;")
    Console("your own database", "postgres").type("SELECT gid, database FROM pg_prepared_xacts;")
    a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 500\n  WHERE id = 'w-17';")

    note("\n== a no: the entry of this payment is there already"); again(); psql("payouts", "INSERT INTO payout_entries VALUES ('txf-dup', 'm-cafe', 3000)")
    a.type("BEGIN;"); a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 3000\n  WHERE id = 'w-17';"); a.type("PREPARE TRANSACTION 'txf-dup@wallets';")
    p.type("BEGIN;"); p.type("INSERT INTO payout_entries\n  VALUES ('txf-dup', 'm-cafe', 3000);"); p.type("ROLLBACK;"); a.type("ROLLBACK PREPARED 'txf-dup@wallets';"); a.type(LOOK)
    p.type("BEGIN;"); p.type("UPDATE merchant_balances\n  SET balance_minor = balance_minor + 3000\n  WHERE id = 'm-gone';"); p.type("PREPARE TRANSACTION 'txf-9@payouts';"); p.type("ROLLBACK PREPARED 'txf-9@payouts';")

    note("\n== how long do a prepare and a commit take? (three small payments, one after the other)")
    a.type("\\timing on")
    for i in range(3):
        psql("wallets", "UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17'")
        a.type("BEGIN;"); a.type("UPDATE wallets\n  SET balance_minor = balance_minor - 1\n  WHERE id = 'w-17';"); a.type(f"PREPARE TRANSACTION 't{i}@wallets';"); a.type(f"COMMIT PREPARED 't{i}@wallets';")


if not PART:
    P = [subprocess.Popen([sys.executable, __file__, x]) for x in ("one", "two")]; sys.exit(max(p.wait() for p in P))
try:
    start(); {"one": one, "two": two}[PART]()
    (HERE / f"film-{PART}.log").write_text("\n".join(LOG) + "\n")
finally: subprocess.run(["docker", "compose", "down", "-v", "-t", "1"], cwd=LAB, capture_output=True)
