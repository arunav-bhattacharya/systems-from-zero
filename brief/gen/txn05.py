"""Lesson txn-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn05.py

The running example: the coffee-shop payments app. Table `accounts` holds the cafe (account 1, 100000 cents) and Ivy
(account 2, 20000 cents); table `cards` holds the two cards of `acct-17` (7500 cents each). Each number and each output
in the text comes from a run on the test Mac (Apple M2 Max, PostgreSQL 18.6 in Docker) or from a source that the text
names. The runs are listed in brief/retrofit/txn-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
PG = "https://www.postgresql.org/docs/18/"
PORTS = "https://arxiv.org/abs/1208.4179"
JEPSEN = "https://jepsen.io/analyses/postgresql-12.3"
SOLUTION = f"{lab}/solution/kotlin/sfz/txn/l05/LockManager.kt"


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


def solution_part(path, start, stop):
    """Lines of a lab file from the line that contains `start` to the line before `stop`, with KDoc blocks left out."""
    out, on, doc = [], False, False
    for line in read(path).splitlines():
        if start in line:
            on = True
        if on and stop in line:
            break
        if not on:
            continue
        s = line.strip()
        if s.startswith("/**"):
            doc = True
        if not doc:
            out.append(line[4:] if line.startswith("    ") else line)
        if doc and s.endswith("*/"):
            doc = False
    return "\n".join(out).strip() + "\n"


# ------------------------------------------------------------------ part 1
S0 = """Two transactions that change the same row take turns: the second waits for a lock until the first ends. The box shows the wait in `pg_locks` in 5 minutes.

The example of this lesson is the coffee-shop payments app. The table `accounts` has the café, account 1, with 1,000.00, and Ivy, account 2, with 200.00. Amounts are in cents. A refund and a payment that both change account 1 must take turns, or one change is lost.

A lock has a mode:

- A shared lock (S) lets other S locks in. `SELECT ... FOR SHARE` takes one.
- An exclusive lock (X) lets no other lock in. `UPDATE`, `DELETE` and `SELECT ... FOR UPDATE` take one.

A lock manager keeps one queue for each locked thing: the holders first, then the waiters in the order of arrival. A new request gets the lock only if it fits with each holder and nobody waits ahead of it. The second rule keeps the queue fair. Without it, a stream of S requests can keep an X request out with no end.

Where does PostgreSQL keep a row lock? It writes the transaction id of the locker into the row, in the field `xmax`. The docs say that PostgreSQL keeps no memory of locked rows, so the number of locked rows has no limit. A second writer reads that id and waits for that transaction to end. Each transaction holds a lock on its own id until it ends, so the waiter asks for that lock.

On the test Mac, terminal 1 updated account 1 in transaction 884. Terminal 2 read `xmax` 884 on that row. Its UPDATE then waited, and `pg_locks` showed a `ShareLock` on transaction 884 with `granted` false. Terminal 2 also held a `tuple` lock on `(0,1)`, the address of the row: its place in the line. When terminal 1 committed, terminal 2 got `UPDATE 1` at once.

The two terminals also held `RowExclusiveLock` on the table. That mode fits with itself, so two UPDATEs of different rows do not wait for each other.

Next action: run the box, and find the row with `granted` false."""


def row_wide():
    s = Svg(700, 214, "The row of account 1 as terminal 2 reads it: xmax 884, id 1, holder cafe, balance_cents 100000. "
                      "The field xmax holds the id of the transaction that locks the row. Terminal 2 waits for a ShareLock "
                      "on transaction 884.")
    s.text(350, 18, "the row of account 1, read by terminal 2", "cap mute")
    x = 40
    for t, hue, w in [("xmax 884", "acc", 140), ("id 1", "lilac", 100), ("holder cafe", "lilac", 150),
                      ("balance 100000", "lilac", 170)]:
        s.card(x, 32, w, 44, t, hue)
        x += w + 10
    s.text(120, 100, "the locker: transaction 884", "cap sm mute", "start")
    s.text(510, 100, "the data of the row", "cap sm mute")
    s.line(110, 160, 110, 84, "ln", True)
    s.card(40, 160, 620, 44, "terminal 2: UPDATE waits for a ShareLock on transaction 884", "sky")
    return s.svg()


def row_phone():
    s = Svg(340, 300, "The row of account 1 as terminal 2 reads it: xmax 884, then the data. Terminal 2 waits for a "
                      "ShareLock on transaction 884.")
    s.text(170, 16, "the row of account 1", "cap mute")
    s.card(20, 28, 140, 40, "xmax 884", "acc")
    s.text(170, 62, "the locker", "cap sm mute", "start")
    for i, t in enumerate(["id 1", "holder cafe", "balance 100000"]):
        s.card(20, 80 + i * 48, 180, 40, t, "lilac")
    s.text(212, 152, "the data", "cap sm mute", "start")
    s.line(300, 236, 300, 40, "ln", False)
    s.line(300, 40, 168, 40, "ln", True)
    s.card(20, 236, 300, 56, "terminal 2 waits", "sky", sub="ShareLock on transaction 884")
    return s.svg()


FIG0 = figure(
    "The row lock is the id of the locker, written in the row",
    "The row of account 1 while terminal 1 holds it, and the wait of terminal 2.",
    row_wide(), row_phone(),
    "Run of the box on the test Mac: `xmax` read 884, the transaction id of terminal 1. Your ids can be different.")

TRY0 = psql("two psql sessions", r"""
-- terminal 1
CREATE TABLE accounts (id int PRIMARY KEY, holder text, balance_cents bigint);
INSERT INTO accounts VALUES (1, 'cafe', 100000), (2, 'ivy', 20000);
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 5000 WHERE id = 1;
SELECT pg_backend_pid(), pg_current_xact_id();

-- terminal 2
SELECT id, xmax, balance_cents FROM accounts ORDER BY id;
UPDATE accounts SET balance_cents = balance_cents + 5000 WHERE id = 1;   -- waits

-- terminal 1
SELECT pid, locktype, relation::regclass AS rel, page, tuple, transactionid AS xid, mode, granted
FROM pg_locks
WHERE locktype IN ('transactionid', 'tuple') OR relation = 'accounts'::regclass
ORDER BY pid, locktype;
SELECT pid, pg_blocking_pids(pid) AS blocked_by, wait_event_type, wait_event
FROM pg_stat_activity WHERE wait_event_type = 'Lock';
COMMIT;
""")

# ------------------------------------------------------------------ part 2
S1 = """Keep each lock until the transaction ends, and keep transactions short. Each held lock is a lock that another transaction can wait for.

Why not free the lock of a row when the work on it is done? Refund A takes 12.00 from account 1 and frees that lock. Payment B changes account 1 on top of the debit and commits. Then A fails on account 2 and rolls back. The undo of the debit now also removes a value that B used.

The rule against this is two-phase locking (2PL). A transaction takes locks while it runs, and it takes no new lock after it frees one. The strict form holds each lock until COMMIT or ROLLBACK, and then frees all of them together. PostgreSQL holds row locks this way. The lab calls that moment `release(tx)`. 2PL is not two-phase commit, the protocol of the lesson "Atomic commit across machines: two-phase commit and XA".

Tables have locks too, and they also stay until the end of the transaction. The docs give two modes:

- Each SELECT takes ACCESS SHARE on its table. It conflicts only with ACCESS EXCLUSIVE.
- DROP TABLE, TRUNCATE and many forms of ALTER TABLE take ACCESS EXCLUSIVE.

A migration runs `ALTER TABLE accounts ADD COLUMN note text`. One transaction read `accounts` and is still open, so the ALTER waits for it. The surprise is the queue. Each query that comes after the ALTER waits behind it, also a plain SELECT that fits with the open transaction.

On the test Mac, the one-row SELECT of terminal 3 waited with `blocked_by` {520}. Pid 520 was the ALTER, and pid 513 was the open transaction. One forgotten transaction and one migration stopped each read of the table. When terminal 1 committed, the ALTER ran, and the SELECT returned `ivy`.

The fix is a migration that gives up. Run `SET lock_timeout = '2s'` before the ALTER. In three runs, the ALTER failed after 2.00 seconds with `canceling statement due to lock timeout`, and the queue behind it moved again. Then try the migration again later.

Next action: open three terminals, and run the box."""


def queue(wide):
    rows = [("open read", "AccessShareLock", "pid 513", "granted", "lilac"),
            ("ALTER TABLE", "AccessExclusiveLock", "pid 520", "blocked by 513", "stone"),
            ("one-row SELECT", "AccessShareLock", "pid 535", "blocked by 520", "acc")]
    label = ("The lock queue of the table accounts: pid 513, the open read, holds AccessShareLock. Pid 520, the ALTER TABLE, "
             "waits for AccessExclusiveLock, blocked by 513. Pid 535, a one-row SELECT, waits for AccessShareLock, "
             "blocked by 520 and not by 513.")
    if wide:
        s = Svg(700, 124, label)
        s.text(350, 18, "the lock queue of the table accounts, in order", "cap mute")
        for i, (who, mode, p, st, hue) in enumerate(rows):
            x = 20 + i * 240
            s.card(x, 34, 180, 52, who, hue, sub=mode)
            s.text(x + 90, 108, p + ", " + st, "cap sm mute")
            if i:
                s.line(x - 4, 60, x - 56, 60, "ln", True)
        return s.svg()
    s = Svg(340, 244, label)
    s.text(170, 16, "the lock queue of accounts", "cap mute")
    for i, (who, mode, p, st, hue) in enumerate(rows):
        y = 28 + i * 76
        s.card(30, y, 180, 52, who, hue, sub=mode)
        s.text(218, y + 24, p, "cap sm mute", "start")
        s.text(218, y + 40, st, "cap sm mute", "start")
        if i:
            s.line(120, y - 4, 120, y - 20, "ln", True)
    return s.svg()


FIG1 = figure(
    "The SELECT waits for the ALTER, and the ALTER waits for the open read",
    "The rows of `pg_locks` for the table `accounts`, with the arrows of `pg_blocking_pids`.",
    queue(True), queue(False),
    "Run of the box on the test Mac. The SELECT fits with the granted lock, and it still waits behind the ALTER. Your pids can be different.")

TRY1 = psql("three psql sessions", r"""
-- terminal 1: a transaction that read accounts and stays open
BEGIN;
SELECT count(*) FROM accounts;

-- terminal 2: a migration
SELECT pg_backend_pid();
ALTER TABLE accounts ADD COLUMN note text;   -- waits

-- terminal 3: an ordinary query
SELECT pg_backend_pid();
SELECT holder FROM accounts WHERE id = 2;    -- waits too

-- terminal 1
SELECT pid, mode, granted, pg_blocking_pids(pid) AS blocked_by
FROM pg_locks WHERE relation = 'accounts'::regclass ORDER BY granted DESC, pid;
COMMIT;

-- with a lock timeout: terminal 1 runs BEGIN and the count again, then terminal 2
\timing on
SET lock_timeout = '2s';
ALTER TABLE accounts ADD COLUMN memo text;
-- terminal 1
COMMIT;
""")

# ------------------------------------------------------------------ part 3
S2 = """A deadlock is a cycle of waits. PostgreSQL finds it after 1 second and aborts one transaction, so your code must run that transaction again.

Refund A moves 12.00 from account 1 to account 2. At the same moment, payment B moves 8.00 from account 2 to account 1. A locks account 1, and B locks account 2. Then A asks for account 2 and waits for B. B asks for account 1 and waits for A. Strict 2PL lets neither of them free a lock early, so neither can move.

You can prevent it in your own code. Take the locks in one order, the lowest account id first, as in the lesson on lost updates. Then payment B waits at account 1 and holds nothing that A needs. A database cannot force that order, because it does not know which rows your next statement will change. So it finds the deadlocks that you did not prevent.

The tool is a waits-for graph: one node for each transaction, and an arrow from each waiter to each transaction that it waits for. A waiter ahead in the same queue counts too, if its mode conflicts. A chain ends by itself: C waits for B, B waits for A, and A finishes. A cycle never ends.

A depth-first search finds it: follow the arrows until you come back to a node on your path. Then the database aborts one transaction of the cycle, the victim, and frees its locks. The lab aborts the youngest, the highest id.

PostgreSQL does not search at each wait, because the docs call the search relatively expensive. A waiter starts a timer, `deadlock_timeout`, which is `1s` on the test Mac. When the timer fires, that waiter searches. If it finds a cycle, a transaction fails with `ERROR:  deadlock detected`, SQLSTATE 40P01. The docs say that the choice of the victim is difficult to predict.

On the test Mac, terminal 2 closed the cycle about 2.5 seconds after terminal 1 started to wait. In three timed runs, terminal 2 got the error 1.00 seconds after its UPDATE, and terminal 1 went on. The balances showed only refund A: 98800 and 21200.

Next action: run the box, and write which terminal you expect to fail."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: refund A locks row 1 and payment B locks row 2. A asks for row 2 and waits for B. "
        "B asks for row 1 and waits for A. After 1 second, PostgreSQL fails B with 40P01, and the UPDATE of A goes on.",
        [(("Refund A", "Refund A"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), (("Payment B", "Payment B"), "sky")],
        [("call", 0, 1, ("UPDATE row 1: locked", "row 1")), ("call", 2, 1, ("UPDATE row 2: locked", "row 2")),
         ("call", 0, 1, ("UPDATE row 2", "row 2?")), ("note", 0, ("waits for B", "waits"), "butter"),
         ("call", 2, 1, ("UPDATE row 1", "row 1?")), ("note", 2, ("waits for A", "waits"), "butter"),
         ("reply*", 1, 2, ("40P01 after 1 s", "40P01")), ("reply", 1, 0, ("UPDATE 1", "goes on"))], wide=wide)


FIG2 = figure(
    "A waits for B, B waits for A, and after 1 second B gets 40P01",
    "The statements of the two transfers, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac: B closed the cycle, and B lost in each run. The docs say that the victim is difficult to predict.")

TRY2 = psql("two psql sessions", r"""
-- terminal 1: refund A, 12.00 from account 1 to account 2
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 1200 WHERE id = 1;

-- terminal 2: payment B, 8.00 from account 2 to account 1
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 800 WHERE id = 2;

-- terminal 1
UPDATE accounts SET balance_cents = balance_cents + 1200 WHERE id = 2;   -- waits

-- terminal 2, after 2 seconds
UPDATE accounts SET balance_cents = balance_cents + 800 WHERE id = 1;

-- terminal 2, then terminal 1
COMMIT;
-- either terminal
SELECT id, balance_cents FROM accounts ORDER BY id;
""")

# ------------------------------------------------------------------ part 4 (the video "ssi" sits here)
S3 = """PostgreSQL SERIALIZABLE catches write skew with no read locks. Each read leaves a mark that blocks nobody, and a transaction that closes a dangerous pattern fails with SQLSTATE 40001.

Row locks order the writers of one row. They cannot see write skew, the bug of the lesson "Write skew and phantoms: when there is no row to lock". Account `acct-17` has two cards with 75.00 each, and its total must not go below zero. Withdrawal A reads the total, 150.00, and takes 100.00 from card 1. Withdrawal B reads 150.00 and takes 100.00 from card 2. They write different rows, so no row lock conflicts.

Under REPEATABLE READ on the test Mac, both committed, and each card ended at -2500.

Serializable means that the result is equal to a run of the transactions one at a time, in some order. Two methods give it:

1. Reads lock too. Each row that a transaction reads gets an S lock until the end. The MySQL docs say that InnoDB SERIALIZABLE changes each plain SELECT into `SELECT ... FOR SHARE` when autocommit is off. Readers then block writers again.
2. Serializable snapshot isolation (SSI), the SERIALIZABLE of PostgreSQL since version 9.1. Each transaction reads its snapshot and never waits to read.

In SSI, each read leaves an SIREAD lock: a mark of the transaction on the row, the page or the table that it read. The docs say that these locks do not block and cannot cause a deadlock. When a transaction writes a row that a concurrent transaction read, PostgreSQL records a read-write dependency.

The reader did not see the write, so the reader comes first in any serial order. B read card 1 before A changed it, so B comes before A. A read card 2 before B changed it, so A comes before B. Both cannot be true.

The paper of Ports and Grittner gives the shortcut. Each such cycle has two read-write arrows in a row, T1 to T2 to T3, and T3 commits first. So PostgreSQL watches for a pivot: a transaction with one arrow in and one arrow out. On the test Mac, no UPDATE waited. A committed, and the COMMIT of B failed with `Canceled on identification as a pivot, during commit attempt`.

The pattern can occur with no real cycle. The docs say that a sequential scan takes an SIREAD lock on the full table, and that this raises the rate of failures. So under SERIALIZABLE, each transaction needs a retry loop.

Next action: run the box, and write which COMMIT you expect to fail."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: withdrawals A and B each read the total of 15000 from PostgreSQL, which keeps an SIREAD "
        "note and blocks nobody. A updates card 1 and B updates card 2, and nobody waits. A commits. The COMMIT of B fails "
        "with 40001 because B is a pivot.",
        [(("Withdrawal A", "A"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), (("Withdrawal B", "B"), "sky")],
        [("call", 0, 1, ("SELECT sum", "sum")), ("reply", 1, 0, ("15000, note kept", "15000")),
         ("call", 2, 1, ("SELECT sum", "sum")), ("reply", 1, 2, ("15000, note kept", "15000")),
         ("call", 0, 1, ("UPDATE card 1", "card 1")), ("call", 2, 1, ("UPDATE card 2", "card 2")),
         ("note", 1, ("nobody waits", "no wait"), "mint"),
         ("call", 0, 1, "COMMIT"), ("reply", 1, 0, "ok"),
         ("call", 2, 1, "COMMIT"), ("reply*", 1, 2, ("40001: pivot", "40001"))], wide=wide)


FIG3 = figure(
    "Nobody waits, and the second COMMIT fails with 40001",
    "The statements of the two withdrawals under SERIALIZABLE, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run of the box on the test Mac. Under REPEATABLE READ, the same order commits both, and each card ends at -2500.")

TRY3 = psql("two psql sessions", r"""
-- terminal 1
CREATE TABLE cards (id int PRIMARY KEY, account text, balance_cents bigint);
INSERT INTO cards VALUES (1, 'acct-17', 7500), (2, 'acct-17', 7500);
\set VERBOSITY verbose
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT sum(balance_cents) FROM cards WHERE account = 'acct-17';

-- terminal 2
\set VERBOSITY verbose
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT sum(balance_cents) FROM cards WHERE account = 'acct-17';

-- terminal 1
UPDATE cards SET balance_cents = balance_cents - 10000 WHERE id = 1;

-- terminal 2
UPDATE cards SET balance_cents = balance_cents - 10000 WHERE id = 2;
SELECT locktype, relation::regclass AS rel, page, mode, pid
FROM pg_locks WHERE mode = 'SIReadLock' ORDER BY pid, locktype;

-- terminal 1
COMMIT;

-- terminal 2
COMMIT;
SELECT id, balance_cents FROM cards ORDER BY id;
""")

# ------------------------------------------------------------------ part 5
S4 = """Measure SERIALIZABLE with your own transactions before you choose it. Its cost depends on how frequently transactions touch the same rows.

Ports and Grittner measured SSI when they added it to PostgreSQL 9.1. The figure gives their result on RUBiS, a copy of an auction site with 6 GB of data and 85% read-only transactions. SSI ran at 97% of the throughput of snapshot isolation, the REPEATABLE READ of PostgreSQL. Strict two-phase locking ran at 48%. The paper gives a cost of less than 7% against snapshot isolation over its tests. Those numbers come from 2012 hardware.

The box measures the same question on the test Mac with pgbench, the benchmark tool of PostgreSQL. Each run used 8 clients for 10 seconds. The flag `--max-tries=10` ran a transaction again after a 40001 or a 40P01.

- Spread load (`-N`, updates over 1,000,000 accounts): REPEATABLE READ gave 11,260 to 12,866 transactions a second, and SERIALIZABLE gave 12,587 to 13,064. SERIALIZABLE ran 0 to 3 transactions again in each run.
- Hot load (each transaction also updates one of 10 branch rows): REPEATABLE READ gave 5,176 to 6,196 a second. It ran about 40% of them again. SERIALIZABLE gave 1,278 to 5,553 in ten runs, and the plan of the branch table changed between runs. In the three slowest runs, 31% to 36% of the transactions still failed after 10 tries.

The times change with the load of the computer. A small difference between two runs is not a result.

A guarantee is also code, and code has bugs. Jepsen tested PostgreSQL 12.3 on one node with no faults. In a two-minute run under SERIALIZABLE, it found six cases of write skew. Each case had a read-write conflict on a row that a transaction had just inserted, with three concurrent transactions. Jepsen says that the code was the same since SSI came in 2011, and the fix came in the minor release of August 2020. So install each minor release, and test your business rule under real concurrency, as the labs of this track do.

Next action: load pgbench with the box, and run the two levels with `-N`."""

PORTS_ROWS = [("Snapshot isolation", 435, "435 req/s", "lilac"), ("SSI (SERIALIZABLE)", 422, "422 req/s", "mint"),
              ("Strict 2PL", 208, "208 req/s", "stone")]
L4 = ("Bars of throughput on RUBiS from Ports and Grittner: snapshot isolation 435 requests a second, SSI 422, "
      "strict two-phase locking 208.")
FIG4 = figure(
    "SSI kept 97% of the throughput, and two-phase locking kept 48%",
    "Requests a second on the RUBiS benchmark, PostgreSQL 9.1, one server.",
    bars(PORTS_ROWS, 450, L4, 1), bars(PORTS_ROWS, 450, L4, 1, wide=False),
    "Not measured here. Source: Ports and Grittner, VLDB 2012, figure 6. Retried transactions: 0.004%, 0.03% and 0.76%.")

TRY4 = {"lang": "bash", "title": "from the labs folder", "src": """docker compose -f env/postgres.yml exec db pgbench -U sfz -i -s 10 sfz
docker compose -f env/postgres.yml exec -e PGOPTIONS='-c default_transaction_isolation=repeatable\\ read' \\
  db pgbench -U sfz -c 8 -j 4 -T 10 --max-tries=10 -N sfz
docker compose -f env/postgres.yml exec -e PGOPTIONS='-c default_transaction_isolation=serializable' \\
  db pgbench -U sfz -c 8 -j 4 -T 10 --max-tries=10 -N sfz
docker compose -f env/postgres.yml exec -e PGOPTIONS='-c default_transaction_isolation=serializable' \\
  db pgbench -U sfz -c 8 -j 4 -T 10 --max-tries=10 sfz
"""}

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-05",
 "format": 2,
 "title": "Concurrency control: locks, deadlocks and SSI",
 "minutes": 70,
 "goal": "By the end, you can read lock waits in `pg_locks`, and build a lock manager that finds and breaks a deadlock. You can also say how SERIALIZABLE catches write skew with no read locks, and what it costs.",
 "before": [
  {"id": "txn-02", "idea": "A second writer of a locked row waits until the first writer commits or rolls back."},
  {"id": "txn-03", "idea": "Write skew: two transactions read the same rows, write different rows, and break a rule that no row lock sees."},
  {"id": "txn-04", "idea": "Under MVCC each transaction reads its snapshot, and readers do not wait for writers."}
 ],
 "warmup": {
  "q": "Two withdrawals run under PostgreSQL SERIALIZABLE. Each reads both cards of `acct-17` (75.00 each), then takes 100.00 from a different card. Withdrawal A runs its UPDATE first. What occurs to B?",
  "options": ["Its UPDATE waits until A commits, because A read both cards",
              "Its UPDATE runs at once, and its COMMIT fails with 40001",
              "Its UPDATE runs at once, and the two commits succeed",
              "Its UPDATE fails at once with a deadlock error"],
  "answer": 1,
  "why": "On the test Mac, no UPDATE waited. A committed, and the COMMIT of B failed with SQLSTATE 40001, `could not serialize access due to read/write dependencies among transactions`. A read in SSI leaves an SIREAD lock, which blocks nobody. Two commits that succeed is the result of REPEATABLE READ: there, each card ended at -2500."
 },
 "sections": [
  {"h": "Locks make writers take turns, and PostgreSQL keeps a row lock in the row", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_locks", "url": PG + "view-pg-locks.html", "kind": "docs"}],
   "try": {"title": "Find the waiting transaction in pg_locks", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "In two terminals, open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box in the order of its comments. The UPDATE of terminal 2 waits.",
              "Find the row with `granted` false, and the transaction id that it names. Then commit terminal 1."],
    "code": TRY0,
    "expect": "Terminal 1 was pid 450 with transaction 884. Terminal 2 read `xmax` 884 on account 1:\n\n```text\n id | xmax | balance_cents\n----+------+---------------\n  1 |  884 |        100000\n  2 |    0 |         20000\n```\n\nThe locks, while terminal 2 waits:\n\n```text\n pid |   locktype    |   rel    | page | tuple | xid |       mode       | granted\n-----+---------------+----------+------+-------+-----+------------------+---------\n 450 | relation      | accounts |      |       |     | RowExclusiveLock | t\n 450 | transactionid |          |      |       | 884 | ExclusiveLock    | t\n 466 | relation      | accounts |      |       |     | RowExclusiveLock | t\n 466 | transactionid |          |      |       | 885 | ExclusiveLock    | t\n 466 | transactionid |          |      |       | 884 | ShareLock        | f\n 466 | tuple         | accounts |    0 |     1 |     | ExclusiveLock    | t\n\n pid | blocked_by | wait_event_type |  wait_event\n-----+------------+-----------------+---------------\n 466 | {450}      | Lock            | transactionid\n```\n\nAfter the COMMIT of terminal 1, terminal 2 prints `UPDATE 1`. Your pids and ids can be different."}},
  {"h": "Hold locks until commit: strict two-phase locking and the migration queue", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Lock management settings", "url": PG + "runtime-config-locks.html", "kind": "docs"}],
   "try": {"title": "Watch a migration block each reader", "minutes": 5,
    "steps": ["Open a third terminal in `labs` with the same psql command.",
              "Run the first part of the box. Write which of the three terminals you expect to come back.",
              "In terminal 1, list the locks of the table and commit. Watch terminals 2 and 3.",
              "Run the part with the lock timeout. Read the time of the error."],
    "code": TRY1,
    "expect": "While terminal 1 is open:\n\n```text\n pid |        mode         | granted | blocked_by\n-----+---------------------+---------+------------\n 513 | AccessShareLock     | t       | {}\n 520 | AccessExclusiveLock | f       | {513}\n 535 | AccessShareLock     | f       | {520}\n```\n\nPid 520 is the ALTER and pid 535 is the SELECT. After the COMMIT, terminal 2 prints `ALTER TABLE` and terminal 3 prints `ivy`. With the lock timeout:\n\n```text\nERROR:  canceling statement due to lock timeout\nTime: 2002.247 ms (00:02.002)\n```\n\nThree runs on the test Mac took 2002, 2001 and 2002 ms. Your pids can be different."}},
  {"h": "A deadlock is a cycle of waits, and one transaction must lose", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Deadlocks", "url": PG + "explicit-locking.html#LOCKING-DEADLOCKS", "kind": "docs"}],
   "try": {"title": "Make PostgreSQL break a deadlock", "minutes": 4,
    "steps": ["In terminal 1, begin refund A and debit account 1. In terminal 2, begin payment B and debit account 2.",
              "In terminal 1, credit account 2. It waits.",
              "After 2 seconds, credit account 1 in terminal 2. Write which terminal you expect to fail, and when.",
              "Commit in the two terminals, and read the balances."],
    "code": TRY2,
    "expect": "About 1 second after its second UPDATE, terminal 2 gets:\n\n```text\nERROR:  deadlock detected\nDETAIL:  Process 943 waits for ShareLock on transaction 902; blocked by process 928.\nProcess 928 waits for ShareLock on transaction 903; blocked by process 943.\nHINT:  See server log for query details.\nCONTEXT:  while updating tuple (0,23) in relation \"accounts\"\n```\n\nAt the same moment, the UPDATE of terminal 1 returns. The COMMIT of terminal 2 prints `ROLLBACK`. The balances show refund A only:\n\n```text\n id | balance_cents\n----+---------------\n  1 |         98800\n  2 |         21200\n```\n\nThe two DETAIL lines are the cycle of the waits-for graph. Your pids and ids can be different."}},
  {"h": "Serializable snapshot isolation: catch write skew with no read locks", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html", "kind": "docs"},
            {"title": "Ports and Grittner: Serializable Snapshot Isolation in PostgreSQL (VLDB 2012)", "url": PORTS, "kind": "read"},
            {"title": "MySQL 8.4: Transaction isolation levels", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html", "kind": "docs"}],
   "try": {"title": "Get a serialization failure", "minutes": 5,
    "steps": ["Run the box in the order of its comments. Write which COMMIT you expect to fail.",
              "Reset the cards: `UPDATE cards SET balance_cents = 7500;`.",
              "Run the box again from `BEGIN`, with `REPEATABLE READ` in place of `SERIALIZABLE`.",
              "Read the two balances, and compare them with the first run."],
    "code": TRY3,
    "expect": "With SERIALIZABLE, the two sums print 15000, and no UPDATE waits. Terminal 2 sees the notes:\n\n```text\n locktype |    rel     | page |    mode    | pid\n----------+------------+------+------------+------\n page     | cards_pkey |    1 | SIReadLock | 1108\n relation | cards      |      | SIReadLock | 1108\n page     | cards_pkey |    1 | SIReadLock | 1123\n relation | cards      |      | SIReadLock | 1123\n```\n\nThe COMMIT of terminal 1 works. The COMMIT of terminal 2 fails:\n\n```text\nERROR:  40001: could not serialize access due to read/write dependencies among transactions\nDETAIL:  Reason code: Canceled on identification as a pivot, during commit attempt.\nHINT:  The transaction might succeed if retried.\n```\n\nThen card 1 is -2500 and card 2 is 7500. A LOCATION line is not shown. The sum read the table with a sequential scan, so each transaction holds an SIREAD lock on the table `cards`. With REPEATABLE READ, the two commits work, and each card ends at -2500. Your pids can be different."}},
  {"h": "What serializable costs, and why you still test it", "body": S4, "figure": FIG4,
   "refs": [{"title": "Ports and Grittner: Serializable Snapshot Isolation in PostgreSQL (arXiv)", "url": PORTS, "kind": "read"},
            {"title": "Jepsen: PostgreSQL 12.3", "url": JEPSEN, "kind": "read"},
            {"title": "PostgreSQL 18: pgbench", "url": PG + "pgbench.html", "kind": "docs"}],
   "try": {"title": "Measure SERIALIZABLE on your computer", "minutes": 5,
    "steps": ["Load the pgbench tables with the first line of the box. It makes 1,000,000 accounts.",
              "Run the spread load (`-N`) under REPEATABLE READ, and then under SERIALIZABLE.",
              "Run the hot load under SERIALIZABLE. It has no `-N`.",
              "In each output, read `tps` and the line `number of transactions retried`."],
    "code": TRY4,
    "expect": "On the test Mac, one run of each gave:\n\n```text\n-N, repeatable read:  tps = 12865.9   retried 0 (0.000%)       failed 0\n-N, serializable:     tps = 13064.5   retried 0 (0.000%)       failed 0\nhot, serializable:    tps = 1407.9    retried 18774 (85.220%)  failed 7952 (36.096%)\n```\n\nThe lines are short forms of the pgbench output. The hot load under SERIALIZABLE gave from 1,278 to 5,553 transactions a second in ten runs. Your numbers can be different. When you are done with this lesson, stop and delete the database: `docker compose -f env/postgres.yml down -v`."}}
 ],
 "analogy": "Picture the two cashiers who share paper tallies, one tally for each account, with one pen on each tally. A cashier who changes a tally keeps its pen until the full sale is done, and a cashier who wants that pen waits in line. Anna holds the pen of tally 1 and waits for tally 2, and Ben does the opposite, so the manager sends one of them back. Under SSI, a reader takes no pen: it writes initials on a slip at the tally, and the manager reads the slips at the end. The picture breaks at the deadlock. Two people see each other and talk, but a database sees the cycle only when a waiter searches after 1 second.",
 "in_your_world": "You meet these locks each time a migration runs on a busy table. Put `SET lock_timeout` in front of each ALTER, and retry it from your migration tool. When requests hang, run `SELECT pid, pg_blocking_pids(pid), wait_event_type, state FROM pg_stat_activity WHERE wait_event_type = 'Lock';`. Each row is a waiting session, and the second column names its blocker. A `deadlock detected` in the log of a payment service usually means two code paths that lock the same rows in different orders.",
 "mistake": "The usual mistake is to read `could not serialize access` or `deadlock detected` as a database bug. The team then goes back to READ COMMITTED, which lets write skew through with no error. Or it catches the error and goes on, and the payment is lost. Both errors are the database at work: it stopped one transaction to keep a serial order. The fix is a retry loop on SQLSTATE 40001 and 40P01 that runs the full transaction again. Give each payment a unique key, so that a second run cannot pay twice.",
 "compare": {
  "title": "Two ways to make transactions serializable",
  "a": {"label": "Strict 2PL", "lang": "text", "title": "InnoDB SERIALIZABLE, autocommit off",
        "src": "A: SELECT sum(...) FROM cards   S locks on card 1, card 2\nB: SELECT sum(...) FROM cards   S locks on card 1, card 2\nA: UPDATE card 1                needs X: waits for B\nB: UPDATE card 2                needs X: waits for A\n   deadlock: one aborts, one commits\n\nreaders block writers:  yes\nfailure:  a deadlock or a lock wait timeout"},
  "b": {"label": "SSI", "lang": "text", "title": "PostgreSQL SERIALIZABLE",
        "src": "A: SELECT sum(...) FROM cards   SIREAD notes, no wait\nB: SELECT sum(...) FROM cards   SIREAD notes, no wait\nA: UPDATE card 1                arrow B -> A, no wait\nB: UPDATE card 2                arrow A -> B, no wait\nA: COMMIT                       ok\nB: COMMIT                       40001: pivot\n\nreaders block writers:  no\nfailure:  a serialization failure, sometimes false"},
  "note": "Each method stops one of the two withdrawals, and each needs a retry loop. Strict 2PL makes the transactions wait for each other until they deadlock. SSI lets each statement run, records who read what, and aborts at the pattern. The left column follows the MySQL docs and was not run here. The right column is the run of the box on the test Mac."
 },
 "worked": {
  "title": "Find the deadlock in a lock table",
  "steps": [
   {"say": "Read each queue: the granted requests first, then the waiters in order of arrival. Each transaction waits for one lock at most.", "lang": "text",
    "code": "acct-1:  T1 X (granted)        | T2 X, T4 S waiting\nacct-2:  T2 S, T3 S (granted)  | T1 X waiting"},
   {"say": "Draw an arrow from each waiter to each request ahead of it in its queue with a conflicting mode. T4 asks for S, which conflicts with the X of T1 and with the waiting X of T2.", "lang": "text",
    "code": "T2 -> T1            (acct-1: the holder)\nT4 -> T1, T2        (acct-1: the holder and the waiter ahead)\nT1 -> T2, T3        (acct-2: the two S holders)"},
   {"say": "Search depth-first from the lowest id, and follow the arrows in increasing order. From T1, go to T2. The only arrow of T2 goes back to T1, which is on the path: a cycle.", "lang": "text",
    "code": "visit(T1): path [T1]\n  -> T2: path [T1, T2]\n     -> T1 is on the path at index 0: cycle [T1, T2]"},
   {"say": "Abort the youngest transaction on the cycle, T2. T4 waits on the cycle but is not part of it, so it is not the victim. After the abort, the waits form a chain: T3 ends, then T1, then T4.", "lang": "text",
    "code": "victim = max(T1, T2) = T2\nafter abort(T2):\n  acct-1:  T1 X  | T4 S waiting      T4 -> T1\n  acct-2:  T3 S  | T1 X waiting      T1 -> T3\nno cycle"}
  ]
 },
 "lab": {
  "title": "Build a lock manager with deadlock detection",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/txn/l05/LockManager.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.txn.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 14 tests failed.",
   "Read the class comment of `LockManager.kt` and the given `grantWaiters`.",
   "Write `acquire` and `release`. The tests of modes, queue order, fairness and upgrades pass.",
   "Write `waitsFor` and `findCycle`. The graph test and the chain test pass.",
   "Write `detectDeadlocks`, and run the tests until all 14 pass."
  ],
  "hints": [
   "A new request is granted when `q.all { it.granted && compatible(it.mode, mode) }`. That one test covers each holder and the rule that nobody waits ahead.",
   "For an upgrade from S to X with other holders, put the waiting X at index `q.count { it.granted }`, ahead of the other waiters.",
   "In `findCycle`, keep the current path as a list. An arrow to a transaction on the path closes a cycle: return the path from that transaction to the end."
  ],
  "done_when": "All 14 tests in `LockManagerTest` pass."
 },
 "drill": {
  "title": "Write deadlock detection from memory",
  "minutes": 5,
  "prompt": "Close the lab. You have `waitsFor(): Map<Long, Set<Long>>` and `abort(tx)`. Write `findCycle()`, a depth-first search that returns the transactions on a cycle. Then write `detectDeadlocks()`, which aborts the youngest on each cycle until none is left. Then compare your code with the answer.",
  "answer": {"lang": "kotlin", "src": solution_part(SOLUTION, "fun findCycle", "// ----"), "file": SOLUTION}
 },
 "recap": [
  "S locks share with S locks, X locks share with nothing, and a PostgreSQL row lock is the id of the locker in `xmax`.",
  "Strict two-phase locking holds each lock until the transaction ends, so one open read and one queued ALTER can stop each read of a table.",
  "A deadlock is a cycle in the waits-for graph: PostgreSQL searches after `deadlock_timeout` (1 second) and fails one transaction with 40P01.",
  "SSI leaves SIREAD notes that block nobody, and it fails a pivot with 40001 at the dangerous pattern.",
  "SSI cost little on a spread load and varied on a hot load, and Jepsen found a bug in it, so test your own rule."
 ],
 "quiz": [
  {"q": "A team moves its payments database from REPEATABLE READ to SERIALIZABLE. Its transactions touch rows that rarely overlap. What must the code do first?",
   "options": ["Nothing, because SSI adds checks and never failures",
               "Retry each transaction from the start on 40001",
               "Double the servers, because throughput falls by half",
               "Add `FOR SHARE` to each SELECT"],
   "answer": 1,
   "why": "SSI can fail a transaction with 40001 at any pattern, also a false one. On the test Mac, a spread load under SERIALIZABLE ran 0 to 3 transactions again in each run of 10 seconds. It was as fast as REPEATABLE READ. Half the throughput is the result of strict 2PL in the paper of Ports and Grittner, not of SSI."},
  {"q": "A transaction frees its lock on account 1 right after its debit, then locks account 2, then fails and rolls back. Another transaction changed account 1 in between and committed. What went wrong?",
   "options": ["Nothing, because the rollback keeps the change of the other transaction",
               "A deadlock, which the database breaks after 1 second",
               "Write skew, which only SERIALIZABLE catches",
               "The other transaction used a value that the rollback removed"],
   "answer": 3,
   "why": "A lock that is freed early lets another transaction build on a change that can still be undone. Strict two-phase locking frees each lock only at COMMIT or ROLLBACK. Nothing waits in a cycle here, so it is not a deadlock."},
  {"q": "The waits-for graph has the arrows T1 -> T2, T2 -> T3, T3 -> T1 and T4 -> T1. Which transaction does the detector of the lab abort?",
   "options": ["T3, the youngest on the cycle", "T4, the youngest of all four",
               "All four transactions", "None, because it finds cycles of two only"],
   "answer": 0,
   "why": "Only T1, T2 and T3 form the cycle. T4 waits on it, so an abort of T4 breaks nothing. After the abort of T3, T2 goes on, then T1, then T4. The lab test `a cycle of three is found, and only a transaction on it is aborted` checks this."},
  {"q": "Under SERIALIZABLE, a report runs `SELECT sum(amount_cents) FROM payments` for 20 seconds. Meanwhile, 1,000 new payments are inserted. What occurs to the inserts?",
   "options": ["They wait until the report commits", "They fail at once with 40001",
               "They run with no wait, and a 40001 can come later", "They run, and the report sees each one"],
   "answer": 2,
   "why": "The docs say that SIREAD locks do not block and cannot cause a deadlock. The writers go on, and the dependency check decides later if one transaction must fail. The report reads its snapshot, so it does not see the inserts."},
  {"q": "Two transactions under REPEATABLE READ update the same row, and the first commits. What occurs to the second?",
   "options": ["The two commit, and the second overwrites the first",
               "It waits, then applies its change on top of the first",
               "It waits, then fails with a serialization error",
               "It fails at once with a deadlock error"],
   "answer": 2,
   "why": "The second writer waits on the transaction id in `xmax`. On the test Mac, it waited 1.9 seconds until the first committed, and then failed with `could not serialize access due to concurrent update`. A change on top of the new version is the behaviour of READ COMMITTED.",
   "from": "txn-04"}
 ],
 "terms": [
  {"term": "Shared and exclusive lock", "plain": "A shared lock (S) lets other S locks in. An exclusive lock (X) lets no other lock in."},
  {"term": "Lock manager", "plain": "The part of a database that keeps, for each locked thing, the holders and a queue of waiters."},
  {"term": "Two-phase locking (2PL)", "plain": "Take no lock after you free one. The strict form frees each lock at COMMIT or ROLLBACK."},
  {"term": "Deadlock", "plain": "Transactions that wait for each other in a cycle, so none of them can go on."},
  {"term": "Waits-for graph", "plain": "An arrow from each waiting transaction to each transaction that it waits for. A cycle in it is a deadlock."},
  {"term": "SIREAD lock", "plain": "A mark of a SERIALIZABLE transaction on a row, a page or a table that it read. It blocks nobody."},
  {"term": "Serializable snapshot isolation (SSI)", "plain": "Snapshots plus a record of read-write dependencies, with an abort at the dangerous pattern. The SERIALIZABLE of PostgreSQL."},
  {"term": "Pivot", "plain": "A transaction with one read-write dependency in and one out. SSI fails a transaction of that pattern with 40001."}
 ],
 "explain_back": {
  "prompt": "A teammate runs refunds under SERIALIZABLE and sees `could not serialize access` a few times an hour. The teammate asks: \"Is PostgreSQL broken? Can we go back to READ COMMITTED?\" Explain what the error means and what to do.",
  "answer": "PostgreSQL SERIALIZABLE gives each transaction a snapshot and records what it read, with SIREAD locks that block nobody. When a transaction writes a row that a concurrent transaction read, PostgreSQL records a read-write dependency. A transaction with one dependency in and one out can break each serial order, so PostgreSQL fails one transaction with 40001. READ COMMITTED removes the error and lets write skew through with no warning. The fix is a retry loop that runs the full refund again on 40001, with a unique key for each refund so that a second run cannot refund twice."
 },
 "deeper": {
  "minutes": 10,
  "body": "The theory of the pivot comes from the work of Fekete and colleagues on snapshot isolation. Ports and Grittner explain it in section 3 of their paper, with the rule that T3 of the pattern commits first.\n\nA long report under SERIALIZABLE can avoid each 40001. The PostgreSQL docs say that a `SERIALIZABLE READ ONLY DEFERRABLE` transaction waits at its start until it can get a safe snapshot. The docs call this the only case where SERIALIZABLE blocks and REPEATABLE READ does not.\n\nThe Jepsen report on PostgreSQL 12.3 shows how its checker, Elle, finds cycles of dependencies in a long history of transactions. It is a good model for a test of your own business rule."
 },
 "sources": [
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "Ports and Grittner: Serializable Snapshot Isolation in PostgreSQL (PVLDB 5(12), 2012)", "url": PORTS},
  {"title": "Jepsen: PostgreSQL 12.3", "url": JEPSEN},
  {"title": "MySQL 8.4: Transaction isolation levels", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/txn05_stage.py), added by another agent
from txn05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
