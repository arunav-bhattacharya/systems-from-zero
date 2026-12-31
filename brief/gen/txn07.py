"""Lesson txn-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn07.py

The running example: a payment of 30.00 from wallet w-17 (database `wallets`) to the cafe m-cafe (database
`payouts`), the data of the lab (labs/sql/src/test/kotlin/sfz/txn/l07/TwoPcDb.kt). Each number and each output
in the text comes from a run on the test Mac or from a source that the text names. The runs are in
brief/runs/txn-07, and the notes in brief/stories/notes/txn-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure
from txn07_map import MAP
from txn07_zoom import ZOOM
from txn07_parts import ANALOGY, sections

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sql:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def sql(path):
    """An SQL file of the lab, read from disk, with its comment header left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


XA_DEMO = f"{lab}/demo/kotlin/sfz/txn/l07/demo/XaDemo.kt"
IN_DOUBT_SOLUTION = f"{lab}/solution/resources/sfz/txn/l07/in_doubt.sql"
PG = "https://www.postgresql.org/docs/18/"

# ------------------------------------------------------------------ part 1

TRY0 = psql("one psql session", r"""
-- setup: two databases that stand for two machines
CREATE DATABASE wallets;
CREATE DATABASE payouts;
\c wallets
CREATE TABLE wallets (id text PRIMARY KEY,
  balance_minor bigint NOT NULL CHECK (balance_minor >= 0));
INSERT INTO wallets VALUES ('w-17', 10000), ('w-18', 5000);
\c payouts
CREATE TABLE merchant_balances (id text PRIMARY KEY,
  balance_minor bigint NOT NULL);
INSERT INTO merchant_balances VALUES ('m-cafe', 0);

-- the plain plan: commit one side, then the other
\c wallets
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000
  WHERE id = 'w-17';
COMMIT;
\c payouts
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000
  WHERE id = 'm-cafe';
\c wallets
SELECT balance_minor FROM wallets WHERE id = 'w-17';
\c payouts
SELECT balance_minor FROM merchant_balances WHERE id = 'm-cafe';

-- put the money back for the next box
\c wallets
UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17';
""")

TRY1 = psql("two psql sessions", r"""
-- terminal 1 (wallets): open the package, two changes, look
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 1000
  WHERE id = 'w-17';
UPDATE wallets SET balance_minor = balance_minor + 1000
  WHERE id = 'w-18';
SELECT * FROM wallets ORDER BY id;

-- terminal 2 (wallets): the other side looks
SELECT * FROM wallets ORDER BY id;

-- terminal 1 (wallets): make it final
COMMIT;

-- terminal 2 (wallets): look again
SELECT * FROM wallets ORDER BY id;

-- terminal 1 (wallets): put the money back for the next box
UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17';
UPDATE wallets SET balance_minor = 5000 WHERE id = 'w-18';
""")

DC = "docker compose -f env/postgres.yml"
KILL = {"lang": "bash", "title": "kill the server", "src": f"""{DC} kill db
{DC} up -d --wait
{DC} logs db | grep -E 'interrupted|recovery in progress|redo done'
{DC} exec db psql -U sfz -d wallets -c 'SELECT * FROM wallets ORDER BY id'
"""}

# ------------------------------------------------------------------ part 2 (the video "two-phase-commit" sits here)

def fig1(wide):
    return sequence(
        "Sequence with four parties: the coordinator sends PREPARE to wallets and to payouts, and each votes yes. Then the "
        "coordinator appends txf-1 COMMIT to its decision log and forces it to disk: the commit point. Then it sends "
        "COMMIT PREPARED to wallets and to payouts.",
        [(("Coordinator", "Coord."), "sky"), ("wallets", "lilac"), ("payouts", "lilac"), (("Its own log", "Log"), "butter")],
        [("call", 0, 1, "PREPARE"), ("reply", 1, 0, "yes"), ("call", 0, 2, "PREPARE"), ("reply", 2, 0, "yes"),
         ("call", 0, 3, "append, fsync"), ("note", 3, ("txf-1 COMMIT", "COMMIT"), "acc", ("the commit point", "commit point")),
         ("call", 0, 1, "COMMIT PREPARED"), ("call", 0, 2, "COMMIT PREPARED")], wide=wide)

FIG1 = figure(
    "Each database votes yes, then one log line commits the payment",
    "The messages of one payment through two-phase commit, from the top to the bottom.",
    fig1(True), fig1(False),
    "The order of `Coordinator.run` in the lab. A no vote stops the run before the log line, and the coordinator writes nothing.")

# ------------------------------------------------------------------ the boxes of parts 2, 3 and 5
TRY2 = psql("two psql sessions", r"""
-- terminal 1 (wallets): the feature is off
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000
  WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-1@wallets';
ALTER SYSTEM SET max_prepared_transactions = 10;
-- now restart the server, and open the terminals again

-- terminal 1 (wallets): phase 1
SHOW max_prepared_transactions;
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000
  WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-1@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';

-- terminal 2 (payouts): phase 1
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000
  WHERE id = 'm-cafe';
PREPARE TRANSACTION 'txf-1@payouts';
SELECT gid, database FROM pg_prepared_xacts ORDER BY gid;

-- you are the coordinator: write "txf-1 COMMIT" on a piece of paper now. Then phase 2:
-- terminal 2 (payouts): phase 2
COMMIT PREPARED 'txf-1@payouts';
-- terminal 1 (wallets): phase 2
COMMIT PREPARED 'txf-1@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';
""")

# ------------------------------------------------------------------ part 4

def fig3(wide):
    return sequence(
        "Sequence with four parties: the coordinator gets a yes from wallets, appends txf-1 COMMIT to its log and crashes. "
        "The next payment sends an UPDATE of w-17, and wallets keeps the row locked for txf-1. The coordinator restarts, "
        "reads its log, finds COMMIT, and sends COMMIT PREPARED to wallets.",
        [(("Coordinator", "Coord."), "sky"), (("Its own log", "Log"), "butter"), ("wallets", "lilac"), (("Next payment", "Next pay"), "peach")],
        [("call", 0, 2, "PREPARE"), ("reply", 2, 0, "yes"), ("call", 0, 1, ("txf-1 COMMIT", "append")),
         ("note", 0, "crash", "stone"), ("call", 3, 2, "UPDATE w-17"),
         ("note", 2, "row locked", "butter", ("waits for txf-1@wallets", "for txf-1@wallets")),
         ("note", 0, "restart", "stone"), ("call", 0, 1, ("read the log", "read")), ("reply*", 1, 0, "COMMIT"),
         ("call", 0, 2, "COMMIT PREPARED")], wide=wide)

FIG3 = figure(
    "The next payment waits until the restarted coordinator reads COMMIT in its log",
    "The messages around one crash of the coordinator, from the top to the bottom. `payouts` gets the same messages as `wallets`.",
    fig3(True), fig3(False),
    "The order of the lab test that stops the coordinator after its log line. With no COMMIT line, recovery sends ROLLBACK PREPARED.")

TRY3 = psql("three psql sessions", r"""
-- terminal 1 (wallets): phase 1 only
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000
  WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-2@wallets';
-- terminal 2 (payouts): phase 1 only
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000
  WHERE id = 'm-cafe';
PREPARE TRANSACTION 'txf-2@payouts';

-- terminal 3 (wallets): the next payment from the same wallet waits
SET lock_timeout = '10s';
UPDATE wallets SET balance_minor = balance_minor - 500
  WHERE id = 'w-17';

-- terminal 1 (wallets): who blocks terminal 3?
SELECT pid, pg_blocking_pids(pid) AS blocked_by, wait_event
FROM pg_stat_activity WHERE wait_event_type = 'Lock';

-- now restart the server, and open the terminals again
-- terminal 1 (wallets): the promise is still there
SELECT gid, database FROM pg_prepared_xacts ORDER BY gid;
COMMIT PREPARED 'txf-2@payouts';
COMMIT PREPARED 'txf-2@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';
-- terminal 2 (payouts): the other side
COMMIT PREPARED 'txf-2@payouts';
""")

# ------------------------------------------------------------------ the record
TRIES = {
 "lose": {"title": "Lose 30.00 between two commits", "minutes": 3,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Read the box. `\\c` connects to another database and closes the open transaction, as a crash does. Write the two balances that you expect.",
              "Run the box, and compare."],
    "code": TRY0,
    "expect": "`w-17` reads 7000 and `m-cafe` reads 0:\n\n```text\n balance_minor\n---------------\n          7000\n(1 row)\n\nYou are now connected to database \"payouts\" as user \"sfz\".\n balance_minor\n---------------\n             0\n(1 row)\n```\n\nThe debit committed. The credit was in an open transaction when `\\c` closed its connection, so PostgreSQL rolled it back. The setup output is not shown."},
 "package": {"title": "Look at one package from two sides", "minutes": 4,
    "steps": ["Open terminal 1 in the `labs` folder: `docker compose -f env/postgres.yml exec db psql -U sfz -d wallets`. Open terminal 2 with the same command.",
              "Run the first part of the box in terminal 1. Look at the star in the prompt.",
              "Before each look in terminal 2, write the two numbers that you expect."],
    "code": TRY1,
    "expect": "Before the commit, terminal 1 reads 9000 and 6000, and terminal 2 still reads the old numbers:\n\n```text\n  id  | balance_minor \n------+---------------\n w-17 |         10000\n w-18 |          5000\n(2 rows)\n```\n\nAfter `COMMIT`, terminal 2 reads 9000 and 6000 too. In each SELECT of this box, the sum is 15000."},
 "kill": {"title": "Kill the server, and read again", "minutes": 4,
    "steps": ["In terminal 1, change the first wallet with no `BEGIN`: `UPDATE wallets SET balance_minor = 9000 WHERE id = 'w-17';`",
              "Then type `BEGIN;` and `UPDATE wallets SET balance_minor = 6000 WHERE id = 'w-18';`. Do not commit.",
              "Write the two numbers that you expect after a crash.",
              "In terminal 2, type `\\q` to leave psql. Then run the box there. `kill` stops the server with no warning.",
              "Open terminal 1 again on `wallets`, and put the money back: `UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17';`"],
    "code": KILL,
    "expect": "The first change was final, and the second one was in an open package:\n\n```text\n  id  | balance_minor \n------+---------------\n w-17 |          9000\n w-18 |          5000\n(2 rows)\n```\n\nThe log of the server says `database system was interrupted`, then `automatic recovery in progress`, then `redo done`."},
 "trace": {"title": "Trace a no vote on paper", "minutes": 3,
    "steps": ["Read the figure again. In the lab, `payouts` keeps one entry for each payment, and it holds an entry for `txf-dup` already.",
              "Write each message of the payment `txf-dup`, from the first PREPARE to the end.",
              "Write what the decision log holds at the end, and the balance of `w-17`."],
    "expect": "`wallets` prepares and votes yes. The INSERT on `payouts` fails with SQLSTATE 23505, a unique violation, so `payouts` votes no. The coordinator sends `ROLLBACK` to `payouts` and `ROLLBACK PREPARED 'txf-dup@wallets'` to `wallets`. The log has no line for `txf-dup`, and `w-17` stays at 10000. The lab test `a participant that votes no aborts the transfer` checks these facts. It passed on the test Mac."},
 "byhand": {"title": "Run two-phase commit by hand", "minutes": 5,
    "steps": ["In terminal 1 on `wallets`, run the first block. Read the error. Then restart in a shell: `docker compose -f env/postgres.yml restart db`, and wait with `docker compose -f env/postgres.yml up -d --wait`.",
              "The restart closes the terminals. Open terminal 1 again on `wallets`, and run phase 1.",
              "Open terminal 2 with `-d payouts` at the end, run phase 1, and read `pg_prepared_xacts`.",
              "Run phase 2 in the two terminals."],
    "code": TRY2,
    "expect": "The first PREPARE fails:\n\n```text\nERROR:  prepared transactions are disabled\nHINT:  Set \"max_prepared_transactions\" to a nonzero value.\n```\n\nAfter the restart, `SHOW` prints 10. In terminal 1, the SELECT after the PREPARE prints 10000. Terminal 2 lists the two prepared transactions:\n\n```text\n      gid      | database\n---------------+----------\n txf-1@payouts | payouts\n txf-1@wallets | wallets\n(2 rows)\n```\n\nEach `COMMIT PREPARED` prints `COMMIT PREPARED`. Then terminal 1 reads 7000."},
 "doubt": {"title": "Leave a payment in doubt, then recover it", "minutes": 6,
    "steps": ["In terminal 1 on `wallets` and terminal 2 on `payouts`, run phase 1 of `txf-2`.",
              "Write `txf-2 COMMIT` on paper: this is the log. Now the coordinator stops.",
              "Open terminal 3 on `wallets`, and run its UPDATE. It waits.",
              "In terminal 1, find the blocker of terminal 3. Then wait 10 seconds.",
              "Restart the server and wait for it, as before. Open terminals 1 and 2 again. The line is on your paper, so commit both sides."],
    "code": TRY3,
    "expect": "Terminal 3 waits, and process 0 blocks it:\n\n```text\n pid | blocked_by |  wait_event\n-----+------------+---------------\n  86 | {0}        | transactionid\n```\n\nAfter 10 seconds, terminal 3 fails with `ERROR:  canceling statement due to lock timeout`. After the restart, the two ids are still in `pg_prepared_xacts`. The first `COMMIT PREPARED` fails with `ERROR:  prepared transaction belongs to another database`: you finish a prepared transaction from its own database. Then the two commits work, and `w-17` reads 4000. Your pid can be different."},
 "xa": {"title": "Run XA by hand, then recover", "minutes": 4,
    "steps": ["Keep the server of the boxes above, with prepared transactions on. Read `XaDemo.kt`.",
              "The gid is the id of a prepared transaction. Write the gid that you expect for the `wallets` branch of `txf-7`.",
              "Run `./gradlew :sql:demo -Pmain=sfz.txn.l07.demo.XaDemoKt` in the `labs` folder.",
              "Decode one part of a gid: `echo dHhmLTc= | base64 -d`."],
    "code": kt(XA_DEMO, "sfz.txn.l07.demo.XaDemoKt"),
    "expect": "```text\n== phase 1: start, work, end and prepare each branch of txf-7\nwallets  prepare -> XA_OK, a yes vote\npayouts  prepare -> XA_OK, a yes vote\n== what PostgreSQL holds now\npayouts  1001_dHhmLTc=_cGF5b3V0cw==\nwallets  1001_dHhmLTc=_d2FsbGV0cw==\n== recovery: a restarted transaction manager asks each resource what is in doubt\nwallets  in doubt: formatId 1001, global id txf-7, branch wallets\nwallets  commit -> done\npayouts  in doubt: formatId 1001, global id txf-7, branch payouts\npayouts  commit -> done\nw-17 is now 2500\n```\n\n`base64 -d` prints `txf-7`. The last line is 2500 if you did all boxes before. Each run moves 15.00."},
 "choose": {"title": "Choose a method for three jobs", "minutes": 3,
    "steps": ["Read the three jobs. Job 1 moves money between two partitions of one CockroachDB cluster.",
              "Job 2 debits a wallet in PostgreSQL and charges a card through the HTTP API of a card company.",
              "Job 3 writes an order in Oracle and a message in IBM MQ, and the two support XA. For each job, write a method."],
    "expect": "Job 1: one normal transaction. The database runs its commit protocol inside. Job 2: a saga, because the card API has no prepare step. Send the payment id with each call as an idempotency key: then a second call changes nothing. Job 3: XA can work here, if the log of the transaction manager is on a durable disk. Many teams still choose a saga, because a dead coordinator locks the order rows."}
}
REFS = {
 "begin": [{"title": "PostgreSQL 18: Transactions, in the tutorial", "url": PG + "tutorial-transactions.html", "kind": "docs"}],
 "wal": [{"title": "PostgreSQL 18: Write-ahead logging", "url": PG + "wal-intro.html", "kind": "docs"},
         {"title": "PostgreSQL 18: Reliability, with the check value of each record", "url": PG + "wal-reliability.html", "kind": "docs"},
         {"title": "PostgreSQL 18: Asynchronous commit", "url": PG + "wal-async-commit.html", "kind": "docs"}],
 "prepare": [{"title": "PostgreSQL 18: PREPARE TRANSACTION", "url": PG + "sql-prepare-transaction.html", "kind": "docs"},
            {"title": "PostgreSQL 18: max_prepared_transactions", "url": PG + "runtime-config-resource.html", "kind": "docs"}],
 "doubt": [{"title": "PostgreSQL 18: pg_blocking_pids and other session functions", "url": PG + "functions-info.html", "kind": "docs"},
            {"title": "PostgreSQL 18: COMMIT PREPARED", "url": PG + "sql-commit-prepared.html", "kind": "docs"}],
 "xa": [{"title": "Quarkus: Using transactions in Quarkus", "url": "https://quarkus.io/guides/transaction", "kind": "docs"},
            {"title": "pgJDBC source: RecoveredXid.java", "url": "https://github.com/pgjdbc/pgjdbc/blob/master/pgjdbc/src/main/java/org/postgresql/xa/RecoveredXid.java", "kind": "read"}],
 "ways": [{"title": "Garcia-Molina and Salem: Sagas (1987)", "url": "https://www.cs.princeton.edu/research/techreps/598", "kind": "read"}]
}
FIGS = {"sequence": FIG1, "crash": FIG3, "map": MAP}

L = {
 "id": "txn-07",
 "format": 2,
 "title": "Atomic commit across machines: two-phase commit and XA",
 "film": "txn-07",
 "terminal": {"dir": "labs"},
 "minutes": 70,
 "lead": "A payment fails, but 30.00 is gone from the wallet, and the café did not get it. One payment changed two databases, and the connection broke between the two commits.",
 "goal": "By the end, you can run two-phase commit in PostgreSQL, build a coordinator that recovers from a crash, and choose a saga when it fits.",
 "before": [
  {"id": "txn-01", "idea": "A transaction commits at one moment: when its commit record reaches the write-ahead log on disk."},
  {"id": "txn-05", "idea": "A writer that wants a locked row waits until the lock holder ends, or until its own `lock_timeout` fires."}
 ],
 "warmup": {
  "q": "A coordinator prepares the debit on `wallets` and the credit on `payouts`, and then it dies. A second payment from `w-17` runs with `lock_timeout = '300ms'`. What occurs?",
  "options": ["It succeeds, because a prepared change is not committed and holds no lock",
              "It fails with SQLSTATE 55P03 after about 300 ms",
              "It waits until PostgreSQL rolls back the prepared change",
              "It fails at once with a serialization error"],
  "answer": 1,
  "why": "On the test Mac, the lab test got 55P03, lock not available. SQLSTATE is the error code of the SQL standard. The prepared transaction keeps its row lock on `w-17`, and nothing in PostgreSQL ends it alone. Only `COMMIT PREPARED` or `ROLLBACK PREPARED` frees the row."
 },
 "sections": sections(FIGS, TRIES, REFS, ZOOM),
 "analogy": ANALOGY,
 "in_your_world": "Run `SHOW max_prepared_transactions;` on your PostgreSQL servers: a 0 means that nothing there uses 2PC. In a Java service, look for two XA data sources under JTA. A transfer that shows \"pending\" in a banking app is frequently a step of a saga.",
 "mistake": "The usual mistake is to roll back an old prepared transaction by hand, only to free a locked row. No tool reports that the payment is now half done. If the coordinator log is gone, look at the same payment on each participant. If one of them committed, commit. If one of them rolled back, roll back. If all of them are still prepared, nobody committed, so roll back all.",
 "compare": {
  "title": "One payment two ways: two-phase commit and a saga",
  "a": {"label": "Two-phase commit", "lang": "text", "title": "one distributed transaction",
        "src": "wallets: BEGIN, debit w-17           lock w-17\npayouts: BEGIN, credit m-cafe        lock m-cafe\nwallets: PREPARE  -> yes             w-17 still locked\npayouts: PREPARE  -> yes             m-cafe still locked\ncoordinator log: txf-1 COMMIT        <- commit point\nwallets: COMMIT PREPARED             w-17 free\npayouts: COMMIT PREPARED             m-cafe free\n\ncoordinator dies after PREPARE:  the two rows stay locked\nneeds:  PREPARE or XA on each participant"},
  "b": {"label": "Saga", "lang": "text", "title": "three local transactions",
        "src": "wallets: debit w-17, txf-1 = pending    commit\npayouts: credit m-cafe, entry txf-1     commit\nwallets: txf-1 = done                   commit\nif the credit can never succeed:\nwallets: refund w-17, txf-1 = refunded  commit\n\nworkflow dies between steps:  it continues; nothing is locked\nneeds:  idempotent steps and a durable workflow"},
  "note": "Two-phase commit keeps the payment all or nothing, and it holds locks on the two databases until phase 2. A saga commits each step at once, so nothing is in doubt and nothing stays locked. In return, any reader can see `txf-1` pending, and an undo is a refund, not a rollback."
 },
 "worked": {
  "title": "Recover after a crash: decide each in-doubt id",
  "steps": [
   {"say": "Collect what the restarted coordinator can see: its own log, and the prepared ids of each participant.", "lang": "text",
    "code": "coordinator.log      wallets: pg_prepared_xacts   payouts: pg_prepared_xacts\ntxf-4 COMMIT         txf-5@wallets                txf-5@payouts\ntxf-5 COMMIT         txf-6@wallets                txf-6@payouts\n                     batch-9@ledger"},
   {"say": "Apply the rule to each id. Our ids end with `@` and the participant name. A COMMIT line means commit. No line means that no participant committed, so a rollback is safe.", "lang": "text",
    "code": "txf-5@wallets    log: COMMIT     -> COMMIT PREPARED\ntxf-6@wallets    no line         -> ROLLBACK PREPARED   (presumed abort)\nbatch-9@ledger   not ours        -> leave it\ntxf-5@payouts    log: COMMIT     -> COMMIT PREPARED\ntxf-6@payouts    no line         -> ROLLBACK PREPARED\ntxf-4            nothing left    -> it ended before the crash"},
   {"say": "Check the order in `run` that makes the rule safe. The COMMIT line reaches the disk after each yes and before the first COMMIT PREPARED: `fsync` waits until the disk has the data. In the other order, a crash can lose the line after one side committed.", "lang": "text",
    "code": "safe     1. PREPARE on both\n         2. fsync \"txf-5 COMMIT\"\n         3. COMMIT PREPARED on both\n\nunsafe   1. PREPARE on both\n         2. COMMIT PREPARED on wallets\n         3. crash: no line on the disk\n         4. recovery finds no line for txf-5\n         5. ROLLBACK PREPARED on payouts = half a payment"}
  ]
 },
 "lab": {
  "title": "Build a two-phase commit coordinator that survives its own crash",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/txn/l07/TwoPhaseCommit.kt", f"{lab}/main/resources/sfz/txn/l07/in_doubt.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with `max_prepared_transactions = 10`. On the test Mac, all 10 tests failed.",
   "Read `TwoPhaseCommit.kt`. `Participant`, `DecisionLog`, `CrashPoint` and `maybeCrash` are given.",
   "Write `Coordinator.run` from its KDoc: phase 1, the abort path, the log line, phase 2. Run the tests: 4 more pass.",
   "Write `Coordinator.recover`. Run the tests: 4 more pass.",
   "Fix the three faults of `in_doubt.sql`, the query that counts the sessions that wait for each in-doubt id. The last 2 tests pass."
  ],
  "hints": [
   "Catch only `SQLException` in phase 1. `e.sqlState` is 23505 for the duplicate payout entry and 23514 for the CHECK on the wallet balance.",
   "In `recover`, `p.preparedGids()` keeps only the database of the participant. You must also keep only the gids that end with `@${p.name}`.",
   "`in_doubt.sql`: use a LEFT JOIN and count `w.pid`, skip granted locks, and keep only `p.database = current_database()`."
  ],
  "done_when": "All 10 tests in `TwoPhaseCommitTest` pass."
 },
 "drill": {
  "title": "Find the sessions that wait for an in-doubt transaction",
  "minutes": 5,
  "prompt": "Close the lab. Write one query for the current database. It gives one row for each prepared transaction: its gid, and the number of sessions that wait directly for its transaction id. A prepared transaction with no waiter gets 0. Then compare your query with the answer.",
  "answer": sql(IN_DOUBT_SOLUTION)
 },
 "recap": [
  "Two commits on two machines leave a gap, and a crash in the gap can lose 30.00.",
  "Two-phase commit prepares each participant, writes one COMMIT line to the coordinator log, and then commits each participant.",
  "PostgreSQL votes yes with PREPARE TRANSACTION, keeps the prepared change in `pg_prepared_xacts` with its locks, and needs `max_prepared_transactions` above 0.",
  "A dead coordinator leaves its participants in doubt with their locks, until recovery reads the log and commits or rolls back each id.",
  "XA and JTA give 2PC between products, and the log of the transaction manager must survive a lost disk.",
  "A saga commits each step alone, and a refund repairs a payment that cannot finish."
 ],
 "quiz": [
  {"q": "A coordinator crashes after the two participants voted yes, and before it wrote its log line. It restarts with its log. What does recovery do with the two prepared ids?",
   "options": ["It commits the two ids, because each participant voted yes", "It rolls back the two ids, because no COMMIT line exists",
               "It leaves the two ids for a person to decide", "It commits the first id and rolls back the second id"],
   "answer": 1,
   "why": "This is presumed abort. The coordinator writes the COMMIT line after each yes and before each COMMIT PREPARED. So, with no line, no participant committed, and a rollback agrees with all of them. A commit is not safe in general: recovery cannot tell this case from a case where a third vote never arrived."},
  {"q": "`txf-5@payouts` locks the café row for one hour. An administrator runs `ROLLBACK PREPARED 'txf-5@payouts'`. The coordinator log says `txf-5 COMMIT`, and `txf-5@wallets` committed. What is the result?",
   "options": ["The coordinator sees the rollback and commits the id again", "The payment rolls back on the two databases",
               "The wallet is debited, and the café never gets the 30.00", "The rollback fails, because only the coordinator can send it"],
   "answer": 2,
   "why": "After the rollback, the id is gone. Recovery finds nothing to commit on `payouts`, and `wallets` committed long ago. The docs let the user that prepared the transaction, or a superuser, send ROLLBACK PREPARED, so it does not fail. The correct action was to read the log and send COMMIT PREPARED."},
  {"q": "A prepared transaction is in doubt for two days. VACUUM on a busy table of the same database reports many row versions that are \"dead but not yet removable\". Why?",
   "options": ["It counts as running, so VACUUM keeps versions that died later",
               "A prepared transaction switches off autovacuum until it ends",
               "The dead versions belong to the prepared transaction itself",
               "VACUUM must wait for the row locks of the prepared transaction"],
   "answer": 0,
   "why": "VACUUM removes an old version only when no running transaction can see it. A prepared transaction counts as running, so its old transaction id holds back the cleanup. The PostgreSQL docs warn that a long prepared transaction interferes with VACUUM, and in extreme cases forces a shutdown to prevent transaction ID wraparound.",
   "from": "txn-04"},
  {"q": "A Quarkus service uses Narayana with the default log, and it runs in a container with no persistent volume. The container dies after the two PREPAREs, and a new container replaces it. What is true about the two branches?",
   "options": ["Narayana commits them, because each vote was yes", "PostgreSQL rolls them back after its lock timeout",
               "The new Narayana reads the log and finishes them", "They hold their locks, and nobody knows the decision"],
   "answer": 3,
   "why": "The default log is the folder `ObjectStore` on the local disk, and the new container has an empty disk. `recover` can list the two branches, but no log says commit or abort. PostgreSQL never ends a prepared transaction alone. The Quarkus guide gives the fix: keep the log in a database through JDBC."},
  {"q": "A payment runs as a saga. Between step 1 and step 2, a report shows `w-17` debited and `m-cafe` not credited. What is this?",
   "options": ["A bug: a saga must hide the debit until the credit", "The price of a saga: each step commits alone",
               "A sign that the workflow died and the money is lost", "A dirty read that a higher isolation level stops"],
   "answer": 1,
   "why": "A saga gives up isolation. Each step commits as its own local transaction, so any reader sees the state between steps. The money is not lost: the workflow continues with step 2 or runs the refund. Make \"pending\" a real state that reports and support staff understand."}
 ],
 "terms": [
  {"term": "Two-phase commit (2PC)", "plain": "Prepare each participant, write one decision to disk, then commit each participant."},
  {"term": "Coordinator (transaction manager)", "plain": "The program that runs a transaction across machines, collects the votes and writes the decision."},
  {"term": "Participant", "plain": "A database that holds part of the data and votes yes or no in phase 1."},
  {"term": "Commit point", "plain": "The moment the transaction counts as committed: the COMMIT line on the disk of the coordinator."},
  {"term": "In doubt", "plain": "A participant that voted yes and does not know the outcome. It cannot decide alone, and it keeps its locks."},
  {"term": "Presumed abort", "plain": "A transaction with no COMMIT line in the coordinator log counts as aborted."},
  {"term": "XA and JTA", "plain": "The standard calls for 2PC between different products, and their Java form (`XAResource`, `Xid`)."},
  {"term": "Saga", "plain": "A chain of local transactions, each with a compensating step that undoes it."}
 ],
 "explain_back": {
  "prompt": "A teammate wants one XA transaction for an order in Oracle and a message in IBM MQ, \"so that they commit together\". Explain what 2PC gives, what occurs if the service dies at the wrong moment, and what you suggest.",
  "answer": "XA runs two-phase commit: Oracle and MQ prepare and vote yes, the transaction manager writes one COMMIT line, and then it tells the two to commit. That makes the outcome all or nothing. If the service dies after the two votes, the order rows stay locked and the message stays in doubt, until the transaction manager comes back with its log. If that log was on a lost disk, a person must guess. I suggest one local Oracle transaction for the order and a row in an outbox, a table of messages that wait to go out, and a separate program that sends each outbox row to MQ with an id that the warehouse checks for duplicates."
 },
 "deeper": {
  "minutes": 10,
  "body": "A coordinator can survive. In \"Consensus on Transaction Commit\" (2006), Gray and Lamport replace the coordinator log with a group of machines. The machines agree on the outcome with Paxos. The decision then survives while more than half of them run. The track \"Consistency and consensus\" builds that part.\n\nReal transaction managers take shortcuts. With one resource, there is nothing to coordinate. JTA then calls `XAResource.commit(xid, true)`, and the pgJDBC source sends a plain COMMIT for that one-phase case. A branch that changed nothing can vote `XA_RDONLY` in prepare and skip phase 2.\n\nThree-phase commit adds a round so that a participant can decide alone after a timeout. That is safe only if each message and each pause has a known upper limit. Real networks have no such limit, as the track \"Faults, time and truth\" shows.\n\nThe lesson \"Transactions in NoSQL\" opens the transaction protocol of DynamoDB. It is 2PC with the coordinator state in a replicated table, not on one disk."
 },
 "sources": [
  {"title": "PostgreSQL 18: PREPARE TRANSACTION", "url": PG + "sql-prepare-transaction.html"},
  {"title": "Peng and Dabek: Large-scale Incremental Processing Using Distributed Transactions and Notifications (OSDI 2010)", "url": "https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Peng.pdf"},
  {"title": "Garcia-Molina and Salem: Sagas (Princeton TR-070-87)", "url": "https://www.cs.princeton.edu/research/techreps/598"},
  {"title": "Quarkus: Using transactions in Quarkus", "url": "https://quarkus.io/guides/transaction"},
  {"title": "pgJDBC source: the XA package", "url": "https://github.com/pgjdbc/pgjdbc/tree/master/pgjdbc/src/main/java/org/postgresql/xa"}
 ]
}
# the stage: the lesson in six steps, at the top of the page (brief/gen/txn07_stage.py), added by another agent
from txn07_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-07.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
