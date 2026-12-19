"""Lesson txn-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn07.py

The running example: a payment of 30.00 from wallet w-17 (database `wallets`) to the cafe m-cafe (database
`payouts`), the data of the lab (labs/sql/src/test/kotlin/sfz/txn/l07/TwoPcDb.kt). Each number and each output
in the text comes from a run on the test Mac or from a source that the text names. The runs, and the items
that still wait for a run, are listed in brief/retrofit/txn-07.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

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
S0 = """Commit the debit on `wallets`, then the credit on `payouts`, and a crash between the two commits loses the money. The box below shows it in 3 minutes.

The example of this lesson is one payment. It moves 30.00 from wallet `w-17` to the café `m-cafe`. The wallets are in the database `wallets`. The café balances are in the database `payouts`. Amounts are in cents, in the column `balance_minor`, so 10000 is 100.00.

In the labs, one PostgreSQL server holds the two databases. PostgreSQL cannot run one transaction across two databases. So, for a transaction, they are as separate as two machines.

On one machine, a commit is one record in the write-ahead log. A crash before that record undoes the transaction, and a crash after it keeps the transaction. Two machines have two logs, and no single record covers both.

The box runs the plain plan. It debits `w-17` and commits on `wallets`. Then it credits `m-cafe` on `payouts`, and it closes that connection before the commit, as a crash does. On the test Mac, `w-17` then read 7000 and `m-cafe` read 0. Neither database reported an error.

Why not undo the debit? After the commit, other code can act on the balance of 70.00, for example a second purchase. The undo is a new transaction, a refund, and the refund can fail too. Two commits at the same moment do not help either: one database can still vote no or crash.

The fix has two rules:

1. No database commits until each database promises that it can commit.
2. One durable record decides the outcome before any database hears it.

That protocol is two-phase commit.

Next action: run the box, and write the two balances that you expect before you read them."""

FIG0 = figure(
    "The debit commits, the credit is lost, and 30.00 is in no account",
    "The messages of the plain plan, from the top to the bottom.",
    sequence("Sequence: the payment code sends the debit and COMMIT to wallets, which commits and shows 7000. Then it sends "
             "the credit to payouts, and the connection is lost before the commit, so payouts rolls the credit back and m-cafe stays 0.",
             [(("Payment code", "Payment"), "sky"), ("wallets", "lilac"), ("payouts", "lilac")],
             [("call", 0, 1, "debit w-17, COMMIT"), ("reply", 1, 0, "committed: 7000"),
              ("call", 0, 2, "credit m-cafe"), ("note", 2, "connection lost", "acc", "credit rolled back")]),
    sequence("Sequence: wallets commits the debit and shows 7000. The connection to payouts is lost before its commit, "
             "so m-cafe stays 0.",
             [(("Payment code", "Payment"), "sky"), ("wallets", "lilac"), ("payouts", "lilac")],
             [("call", 0, 1, "debit w-17, COMMIT"), ("reply", 1, 0, "committed: 7000"),
              ("call", 0, 2, "credit m-cafe"), ("note", 2, "connection lost", "acc", "credit rolled back")], wide=False),
    "Run of the box on the test Mac: `w-17` read 7000 and `m-cafe` read 0. Each database kept its own promise.")

TRY0 = psql("one psql session", r"""
-- setup: two databases that stand for two machines
CREATE DATABASE wallets;
CREATE DATABASE payouts;
\c wallets
CREATE TABLE wallets (id text PRIMARY KEY, balance_minor bigint NOT NULL CHECK (balance_minor >= 0));
INSERT INTO wallets VALUES ('w-17', 10000), ('w-18', 5000);
\c payouts
CREATE TABLE merchant_balances (id text PRIMARY KEY, balance_minor bigint NOT NULL);
CREATE TABLE payout_entries (transfer_id text PRIMARY KEY, merchant_id text NOT NULL, amount_minor bigint NOT NULL);
INSERT INTO merchant_balances VALUES ('m-cafe', 0);

-- the plain plan: commit one side, then the other
\c wallets
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';
COMMIT;
\c payouts
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-cafe';
\c wallets
SELECT balance_minor FROM wallets WHERE id = 'w-17';
\c payouts
SELECT balance_minor FROM merchant_balances WHERE id = 'm-cafe';

-- put the money back for the next box
\c wallets
UPDATE wallets SET balance_minor = 10000 WHERE id = 'w-17';
""")

# ------------------------------------------------------------------ part 2 (the video "two-phase-commit" sits here)
S1 = """Ask each database to prepare, write one decision line to a log on disk, and then tell each database to commit. That protocol is two-phase commit (2PC).

The coordinator is the program that runs the protocol. It is frequently a library inside your service, called a transaction manager. Each database that holds part of the data is a participant. The payment has one id for all participants: `txf-1`.

1. Phase 1, prepare. The coordinator sends each participant its statements and asks it to prepare. A participant that can commit writes its changes and a prepare record to disk. Then it votes yes.
2. The decision. If each vote is yes, the coordinator appends `txf-1 COMMIT` to its own log and forces the line to disk. That line is the commit point.
3. Phase 2, commit. The coordinator tells each participant to commit. It sends the message again to a participant that does not answer, because it cannot take the decision back.

A yes vote is a promise. The participant will commit when the coordinator tells it to, also after a crash and a restart. So it gives up the right to abort alone, and it keeps its row locks.

A no vote, or a vote that does not arrive, aborts the transaction. The coordinator writes nothing to its log and rolls back each participant that prepared. A transaction with no COMMIT line counts as aborted. This rule is presumed abort. It is safe, because no participant commits before the line exists.

So the protocol has two points of no return. A yes vote takes away the right of that participant to abort. The COMMIT line takes it away from all participants.

The price is time with locks. Each participant gets two round trips in place of one, and the prepare records, the decision and the commits each wait for a disk. The row locks stay through all of it.

Next action: do the box below on paper, and then read its answer."""

def fig1(wide):
    return sequence(
        "Sequence with four parties: the coordinator sends PREPARE to wallets and to payouts, and each votes yes. Then the "
        "coordinator appends txf-1 COMMIT to its decision log and forces it to disk: the commit point. Then it sends "
        "COMMIT PREPARED to wallets and to payouts.",
        [(("Coordinator", "Coord."), "sky"), ("wallets", "lilac"), ("payouts", "lilac"), (("Decision log", "Log"), "butter")],
        [("call", 0, 1, "PREPARE"), ("reply", 1, 0, "yes"), ("call", 0, 2, "PREPARE"), ("reply", 2, 0, "yes"),
         ("call", 0, 3, "append, fsync"), ("note", 3, ("txf-1 COMMIT", "COMMIT"), "acc", ("the commit point", "commit point")),
         ("call", 0, 1, "COMMIT PREPARED"), ("call", 0, 2, "COMMIT PREPARED")], wide=wide)

FIG1 = figure(
    "Each database votes yes, then one log line commits the payment",
    "The messages of one payment through two-phase commit, from the top to the bottom.",
    fig1(True), fig1(False),
    "The order of `Coordinator.run` in the lab. A no vote stops the run before the log line, and nothing is written.")

# ------------------------------------------------------------------ part 3
S2 = """In PostgreSQL, `PREPARE TRANSACTION 'txf-1@wallets'` is the yes vote, and `COMMIT PREPARED 'txf-1@wallets'` is phase 2.

After `PREPARE TRANSACTION`, the transaction belongs to no session. It stays on disk with its locks until a session sends `COMMIT PREPARED` or `ROLLBACK PREPARED` with the same id. That session can be a new one, after a restart of the server. The PostgreSQL docs give these rules:

- The id is a string of less than 200 bytes. It must be unique among the prepared transactions of the server.
- To finish the transaction, you must be the user that prepared it, or a superuser.
- If `PREPARE TRANSACTION` fails, it becomes a `ROLLBACK`.
- The view `pg_prepared_xacts` lists each prepared transaction of the server, with its database.

The feature is off by default. The setting `max_prepared_transactions` is 0, and a change takes effect only at server start. The docs say that `PREPARE TRANSACTION` is for transaction managers, not for applications.

The lab gives each participant its own id, such as `txf-1@wallets`. The two databases share one server, and the id must be unique on the server. XA does the same with one global id and one branch name for each participant.

The box makes you the coordinator, with two terminals. On the test Mac, the first `PREPARE TRANSACTION` failed with `ERROR:  prepared transactions are disabled`. After the change of the setting and a restart, it worked.

One result surprises many engineers. Right after its own `PREPARE TRANSACTION`, terminal 1 read `w-17` as 10000. The prepared debit is invisible to each session, also to the session that made it, until `COMMIT PREPARED`.

Next action: run step 1 of the box, and read the error."""

def fig2(wide):
    return flow("Flow in three stages: BEGIN and UPDATE give an open transaction inside the session. PREPARE TRANSACTION "
                "gives a prepared transaction that belongs to no session and keeps its locks. COMMIT PREPARED makes the "
                "change visible and frees the locks.",
                [("BEGIN, UPDATE", "open, in the session", "lilac"),
                 ("PREPARE TRANSACTION", ("no session, locks kept", "belongs to no session, keeps its locks"), "acc"),
                 ("COMMIT PREPARED", "visible, locks freed", "mint")], wide=wide)

FIG2 = figure(
    "After PREPARE TRANSACTION, the change belongs to no session and keeps its locks",
    "The states of the transaction `txf-1@wallets`, from left to right.",
    fig2(True), fig2(False),
    "From the PostgreSQL 18 docs of PREPARE TRANSACTION. `pg_prepared_xacts` lists the transaction in the middle state.")

TRY2 = psql("two psql sessions", r"""
-- in wallets: the feature is off
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-1@wallets';
ALTER SYSTEM SET max_prepared_transactions = 10;
-- now restart: docker compose -f env/postgres.yml restart db

-- terminal 1 (wallets): phase 1
SHOW max_prepared_transactions;
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-1@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';

-- terminal 2 (payouts): phase 1
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-cafe';
INSERT INTO payout_entries VALUES ('txf-1', 'm-cafe', 3000);
PREPARE TRANSACTION 'txf-1@payouts';
SELECT gid, database FROM pg_prepared_xacts ORDER BY gid;

-- the coordinator writes "txf-1 COMMIT" to its log here. Phase 2:
-- terminal 2
COMMIT PREPARED 'txf-1@payouts';
-- terminal 1
COMMIT PREPARED 'txf-1@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';
""")

# ------------------------------------------------------------------ part 4
S3 = """If the coordinator dies after the yes votes, each participant waits with its locks until the restarted coordinator reads its log. A participant in this state is in doubt.

Why can `wallets` not decide alone? A commit is not safe, because the vote of `payouts` can be no. A rollback is not safe, because the COMMIT line can be on disk already. Only the decision log knows. So 2PC is a blocking protocol: one dead coordinator stops its participants.

The lab test crashes the coordinator after the two PREPAREs. On the test Mac, the databases then showed this:

- `pg_prepared_xacts` listed `txf-1@payouts` and `txf-1@wallets`.
- Reads did not wait, and they showed the old values: `w-17` 10000, `m-cafe` 0.
- A second payment on `w-17`, with `lock_timeout = '300ms'`, failed with SQLSTATE 55P03: lock not available.

A restart of the server does not free the row. The prepared transaction comes back after the restart, with its locks. `pg_blocking_pids` shows the blocker as process 0, because no session owns it. The docs also warn that an old prepared transaction stops VACUUM from reclaiming storage.

Recovery is the first job of the restarted coordinator. For each prepared id of each participant:

1. If the id does not end with `@` and the participant name, leave it. Another coordinator owns it.
2. If the log has the line `<txId> COMMIT`, send `COMMIT PREPARED`.
3. If not, send `ROLLBACK PREPARED`. That is presumed abort again.

This works only if the line is on disk before the first `COMMIT PREPARED`. The lab's `DecisionLog.recordCommit` calls `force(true)` for that reason.

A person who decides by hand can break the payment. An administrator rolls back `txf-5@payouts` to free the café row. If the log says `txf-5 COMMIT` and `wallets` committed, the café never gets its 30.00. Read the log before you finish an id by hand.

Next action: leave `txf-2` in doubt with the box, and watch terminal 3 wait."""

def fig3(wide):
    return sequence(
        "Sequence with four parties: the coordinator gets a yes from wallets, appends txf-1 COMMIT to its log and crashes. "
        "The next payment sends an UPDATE of w-17, and wallets keeps the row locked for txf-1. The coordinator restarts, "
        "reads its log, finds COMMIT, and sends COMMIT PREPARED to wallets.",
        [(("Coordinator", "Coord."), "sky"), (("Decision log", "Log"), "butter"), ("wallets", "lilac"), (("Next payment", "Next pay"), "peach")],
        [("call", 0, 2, "PREPARE"), ("reply", 2, 0, "yes"), ("call", 0, 1, ("txf-1 COMMIT", "append")),
         ("note", 0, "crash", "stone"), ("call", 3, 2, "UPDATE w-17"),
         ("note", 2, "row locked", "butter", ("waits for txf-1@wallets", "for txf-1@wallets")),
         ("note", 0, "restart", "stone"), ("call", 0, 1, ("read the log", "read")), ("reply*", 1, 0, "COMMIT"),
         ("call", 0, 2, "COMMIT PREPARED")], wide=wide)

FIG3 = figure(
    "The next payment waits until the restarted coordinator reads COMMIT in its log",
    "The messages around one crash of the coordinator, from the top to the bottom. `payouts` gets the same messages as `wallets`.",
    fig3(True), fig3(False),
    "The order of the lab test with the crash point AFTER_DECISION. With no COMMIT line, recovery sends ROLLBACK PREPARED.")

TRY3 = psql("three psql sessions", r"""
-- terminal 1 (wallets): phase 1 only
BEGIN;
UPDATE wallets SET balance_minor = balance_minor - 3000 WHERE id = 'w-17';
PREPARE TRANSACTION 'txf-2@wallets';
-- terminal 2 (payouts): phase 1 only
BEGIN;
UPDATE merchant_balances SET balance_minor = balance_minor + 3000 WHERE id = 'm-cafe';
INSERT INTO payout_entries VALUES ('txf-2', 'm-cafe', 3000);
PREPARE TRANSACTION 'txf-2@payouts';

-- terminal 3 (wallets): the next payment from the same wallet
SET lock_timeout = '10s';
UPDATE wallets SET balance_minor = balance_minor - 500 WHERE id = 'w-17';

-- terminal 1: who blocks terminal 3?
SELECT pid, pg_blocking_pids(pid) AS blocked_by, wait_event
FROM pg_stat_activity WHERE wait_event_type = 'Lock';

-- after the restart, terminal 1 again
SELECT gid, database FROM pg_prepared_xacts ORDER BY gid;
COMMIT PREPARED 'txf-2@payouts';
\c payouts
COMMIT PREPARED 'txf-2@payouts';
\c wallets
COMMIT PREPARED 'txf-2@wallets';
SELECT balance_minor FROM wallets WHERE id = 'w-17';
""")

# ------------------------------------------------------------------ part 5
S4 = """Use XA when the participants are different products, for example PostgreSQL and a message broker. XA is the X/Open standard interface between a transaction manager and each resource. JTA, the Java Transaction API, is its Java form.

In JTA, each resource gives the transaction manager an `XAResource`. It has the calls `start`, `end`, `prepare`, `commit`, `rollback` and `recover`. An `Xid` names each branch, which is the share of one participant. An `Xid` has three parts: a format id, a global transaction id and a branch qualifier. That is the same idea as `txf-1@wallets`.

pgJDBC, the PostgreSQL driver for the JVM, sends `PREPARE TRANSACTION` for `prepare` and `COMMIT PREPARED` for `commit`. Its source writes the `Xid` into the gid: the format id, then the two other parts in Base64, joined with `_`. `recover` reads `pg_prepared_xacts` and decodes each gid.

`XaDemo` plays a transaction manager by hand. It prepares two branches of `txf-7`, closes its connections, and then recovers and commits the branches. `recover` returns only a list of ids. The decision to commit must come from the log of the transaction manager. The demo has no log and commits each branch.

Where is that log? Narayana is the transaction manager of Quarkus. The Quarkus guide says that its default log is the folder `ObjectStore` on the local disk. A container that starts again with a new, empty disk loses the log. Then an administrator must decide each in-doubt branch by hand. The guide gives a fix: keep the log in a database, through JDBC.

XA has two more costs:

- Each database sees only its own locks. A deadlock across two products is a cycle that no single detector sees, so only a timeout ends it.
- Many systems that a payment touches have no XA, for example Redis, DynamoDB and the HTTP API of a card company.

Next action: run `XaDemo`, and decode one gid of its output with `base64 -d`."""

def gid_wide():
    s = Svg(700, 150, "The gid 1001_dHhmLTc=_d2FsbGV0cw== in three parts: the format id 1001, the global id dHhmLTc=, "
                      "which is txf-7 in Base64, and the branch d2FsbGV0cw==, which is wallets in Base64.")
    s.text(350, 18, "gid in pg_prepared_xacts", "cap mute")
    x = 90
    for i, (t, hue, w, a, b) in enumerate([("1001", "stone", 120, "format id", "1001, a number"),
                                           ("dHhmLTc=", "acc", 160, "global id", "txf-7, in Base64"),
                                           ("d2FsbGV0cw==", "lilac", 180, "branch", "wallets, in Base64")]):
        s.card(x, 34, w, 44, t, hue, "code")
        s.text(x + w / 2, 104, a, "lbl")
        s.text(x + w / 2, 124, b, "cap sm mute")
        if i < 2:
            s.text(x + w + 15, 61, "_", "code")
        x += w + 30
    return s.svg()


def gid_phone():
    s = Svg(340, 196, "The gid 1001_dHhmLTc=_d2FsbGV0cw== in three parts: the format id 1001, the global id txf-7 in "
                      "Base64, and the branch wallets in Base64.")
    s.text(170, 16, "gid in pg_prepared_xacts", "cap mute")
    for i, (t, hue, a, b) in enumerate([("1001", "stone", "format id", "1001, a number"),
                                        ("dHhmLTc=", "acc", "global id", "txf-7, in Base64"),
                                        ("d2FsbGV0cw==", "lilac", "branch", "wallets, in Base64")]):
        y = 28 + i * 56
        s.card(32, y, 150, 44, t, hue, "code")
        s.text(198, y + 19, a, "lbl", "start")
        s.text(198, y + 36, b, "cap sm mute", "start")
    return s.svg()

FIG4 = figure(
    "pgJDBC writes the three parts of an Xid into the PostgreSQL gid",
    "The gid of the `wallets` branch of `txf-7`, as `XaDemo` printed it. The `_` joins the parts.",
    gid_wide(), gid_phone(),
    "The format comes from `RecoveredXid.xidToString` in the pgJDBC source. The `payouts` branch has the same global id.")

# ------------------------------------------------------------------ part 6
S5 = """Put the decision in the data, as Percolator does, or give up one atomic commit and run a saga. Each way removes the wait for a dead coordinator.

Percolator is the Google system that updated the web search index on Bigtable. Bigtable changes one row atomically. A Percolator transaction locks each cell that it writes, and one lock is the primary. Each other lock holds the place of the primary. The commit point is one row write: the client replaces the primary lock with a write record.

If the client dies, the next transaction that finds a lock reads the primary. A write record there means that the transaction committed, so the reader rolls the lock forward. No write record means that a rollback is safe. No separate coordinator holds the decision, so nobody waits for one.

The paper gives two costs. The lazy cleanup can delay a commit by tens of seconds. Its snapshot isolation allows write skew, the bug of the lesson "Write skew and phantoms: when there is no row to lock".

A saga is a chain of local transactions, each with a compensating step that undoes its effect. The payment becomes three steps, and each step commits alone:

1. On `wallets`: debit `w-17`, and mark `txf-1` pending.
2. On `payouts`: credit `m-cafe`, and insert the payout entry of `txf-1`.
3. On `wallets`: mark `txf-1` done.

If step 2 can never succeed, the compensation refunds `w-17`. Nothing is in doubt, and no lock lives longer than its step. Each step must be idempotent: a second run has the same effect as the first run, so the workflow can repeat it. The price is isolation. Between the steps, any reader sees the debit without the credit. A refund is a new line on the statement, not a rollback.

Choose by the place of the participants. In one distributed database, use its own commit protocol. Across separate services, use a saga with an idempotency key. Keep XA for participants that all support it, with a durable coordinator log.

Next action: do the box below, and choose a method for each of its three jobs."""

def cells(percolator):
    def draw(s, x, y):
        if percolator:
            s.card(x + 10, y + 10, 130, 46, "w-17", "acc", sub="primary lock")
            s.card(x + 180, y + 10, 130, 46, "m-cafe", "lilac", sub="points to w-17")
            s.line(x + 176, y + 33, x + 148, y + 33, "ln", True)
            s.card(x + 80, y + 96, 160, 46, "next reader", "sky", sub="reads the primary")
            s.line(x + 130, y + 92, x + 95, y + 64, "ln", True)
        else:
            s.card(x + 10, y + 10, 130, 46, "w-17", "lilac", sub="lock")
            s.card(x + 180, y + 10, 130, 46, "m-cafe", "lilac", sub="lock")
            s.card(x + 80, y + 96, 160, 46, "coordinator log", "stone", sub="decides alone")
            s.line(x + 75, y + 60, x + 112, y + 92, "ln-b")
            s.line(x + 245, y + 60, x + 208, y + 92, "ln-b")
    return draw

L5 = ("Two versions of one payment. In two-phase commit, the locks on w-17 and m-cafe belong to a decision in the "
      "coordinator log, on another machine. In a Percolator-style commit, the lock on w-17 is the primary, the lock on "
      "m-cafe points to it, and the next reader reads the primary to finish the commit.")
V5 = [("Two-phase commit", cells(False)), ("Percolator-style commit", cells(True))]
FIG5 = figure(
    "Percolator keeps the decision in the data, so a reader can finish the commit",
    "Where the decision of one payment lives. A card is one cell of data or one program.",
    compare(L5, 150, *V5), compare(L5, 150, *V5, wide=False),
    "From Peng and Dabek (OSDI 2010), section 2.2. The commit point is the write that replaces the primary lock.")

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-07",
 "format": 2,
 "title": "Atomic commit across machines: two-phase commit and XA",
 "minutes": 70,
 "goal": "By the end, you can run two-phase commit by hand in PostgreSQL, and build a coordinator that recovers from its own crash. You can also say when XA, a Percolator-style commit or a saga fits.",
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
  "why": "On the test Mac, the lab test got SQLSTATE 55P03, lock not available. The prepared transaction keeps its row lock on `w-17`, and nothing in PostgreSQL ends it alone. Only `COMMIT PREPARED` or `ROLLBACK PREPARED` frees the row."
 },
 "sections": [
  {"h": "Two commits on two machines can lose 30.00", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Reliability and the write-ahead log", "url": PG + "wal-intro.html", "kind": "docs"}],
   "try": {"title": "Lose 30.00 between two commits", "minutes": 3,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. `\\c` connects to another database and closes the open transaction, as a crash does.",
              "Write the two balances that you expect. Then read them."],
    "code": TRY0,
    "expect": "`w-17` reads 7000 and `m-cafe` reads 0:\n\n```text\n balance_minor\n---------------\n          7000\n(1 row)\n\nYou are now connected to database \"payouts\" as user \"sfz\".\n balance_minor\n---------------\n             0\n(1 row)\n```\n\nThe debit committed. The credit was in an open transaction when `\\c` closed its connection, so PostgreSQL rolled it back. The setup output is not shown."}},
  {"h": "Two-phase commit: each database prepares, then one log line decides", "body": S1, "figure": FIG1,
   "try": {"title": "Trace a no vote on paper", "minutes": 3,
    "steps": ["Read the figure again. In the lab data, `payouts` already holds a payout entry for `txf-dup`.",
              "Write each message of the payment `txf-dup`, from the first PREPARE to the end.",
              "Write what the decision log holds at the end, and the balance of `w-17`."],
    "expect": "`wallets` prepares and votes yes. The INSERT on `payouts` fails with SQLSTATE 23505, a unique violation, so `payouts` votes no. The coordinator sends `ROLLBACK` to `payouts` and `ROLLBACK PREPARED 'txf-dup@wallets'` to `wallets`. The log has no line for `txf-dup`, and `w-17` stays at 10000. The lab test `a participant that votes no aborts the transfer` checks each of these facts, and it passed with the reference answer on the test Mac."}},
  {"h": "PostgreSQL as a participant: PREPARE TRANSACTION and COMMIT PREPARED", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: PREPARE TRANSACTION", "url": PG + "sql-prepare-transaction.html", "kind": "docs"},
            {"title": "PostgreSQL 18: max_prepared_transactions", "url": PG + "runtime-config-resource.html", "kind": "docs"}],
   "try": {"title": "Run two-phase commit by hand", "minutes": 5,
    "steps": ["In psql on `wallets`, run the first block. Read the error, then restart: `docker compose -f env/postgres.yml restart db`.",
              "Open terminal 1 with `docker compose -f env/postgres.yml exec db psql -U sfz -d wallets`, and run phase 1.",
              "Open terminal 2 with `-d payouts` at the end, run phase 1, and read `pg_prepared_xacts`.",
              "Run phase 2 in the two terminals."],
    "code": TRY2,
    "expect": "The first PREPARE fails:\n\n```text\nERROR:  prepared transactions are disabled\nHINT:  Set \"max_prepared_transactions\" to a nonzero value.\n```\n\nAfter the restart, `SHOW` prints 10. In terminal 1, the SELECT after the PREPARE prints 10000. Terminal 2 lists the two prepared transactions:\n\n```text\n      gid      | database\n---------------+----------\n txf-1@payouts | payouts\n txf-1@wallets | wallets\n(2 rows)\n```\n\nEach `COMMIT PREPARED` prints `COMMIT PREPARED`. Then terminal 1 reads 7000."}},
  {"h": "The coordinator crash: in-doubt participants and recovery from the log", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: pg_blocking_pids and other session functions", "url": PG + "functions-info.html", "kind": "docs"},
            {"title": "PostgreSQL 18: COMMIT PREPARED", "url": PG + "sql-commit-prepared.html", "kind": "docs"}],
   "try": {"title": "Leave a payment in doubt, then recover it", "minutes": 6,
    "steps": ["In terminals 1 and 2, run phase 1 of `txf-2` and stop. The coordinator is dead now.",
              "Open terminal 3 on `wallets`, and run its UPDATE. It waits.",
              "In terminal 1, find the blocker of terminal 3. Then wait 10 seconds.",
              "Restart the server, open terminal 1 again, and finish `txf-2` as the log decides: commit."],
    "code": TRY3,
    "expect": "Terminal 3 waits, and process 0 blocks it:\n\n```text\n pid | blocked_by |  wait_event\n-----+------------+---------------\n  84 | {0}        | transactionid\n```\n\nAfter 10 seconds, terminal 3 fails with `ERROR:  canceling statement due to lock timeout`. On the test Mac, three runs waited 10.13 seconds each. After the restart, the two ids are still in `pg_prepared_xacts`. The first `COMMIT PREPARED` fails with `ERROR:  prepared transaction belongs to another database`: you finish a prepared transaction from its own database. Then the two commits work, and `w-17` reads 4000. Your pid can be different."}},
  {"h": "XA and JTA: two-phase commit between different products", "body": S4, "figure": FIG4,
   "refs": [{"title": "Quarkus: Using transactions in Quarkus", "url": "https://quarkus.io/guides/transaction", "kind": "docs"},
            {"title": "pgJDBC source: RecoveredXid.java", "url": "https://github.com/pgjdbc/pgjdbc/blob/master/pgjdbc/src/main/java/org/postgresql/xa/RecoveredXid.java", "kind": "read"}],
   "try": {"title": "Run XA by hand, then recover", "minutes": 4,
    "steps": ["Keep the server of the boxes above, with prepared transactions on. Read `XaDemo.kt`.",
              "Write the gid that you expect for the `wallets` branch of `txf-7`.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Decode one part of a gid: `echo dHhmLTc= | base64 -d`."],
    "code": kt(XA_DEMO, "sfz.txn.l07.demo.XaDemoKt"),
    "expect": "```text\n== phase 1: start, work, end and prepare each branch of txf-7\nwallets  prepare -> XA_OK, a yes vote\npayouts  prepare -> XA_OK, a yes vote\n== what PostgreSQL holds now\npayouts  1001_dHhmLTc=_cGF5b3V0cw==\nwallets  1001_dHhmLTc=_d2FsbGV0cw==\n== recovery: a restarted transaction manager asks each resource what is in doubt\nwallets  in doubt: formatId 1001, global id txf-7, branch wallets\nwallets  commit -> done\npayouts  in doubt: formatId 1001, global id txf-7, branch payouts\npayouts  commit -> done\nw-17 is now 2500\n```\n\n`base64 -d` prints `txf-7`. Each run moves 15.00, so a second run prints `w-17 is now 1000`."}},
  {"h": "Ways around the coordinator: Percolator-style commit and the saga", "body": S5, "figure": FIG5,
   "refs": [{"title": "Peng and Dabek: Large-scale Incremental Processing Using Distributed Transactions and Notifications (OSDI 2010)", "url": "https://www.usenix.org/legacy/event/osdi10/tech/full_papers/Peng.pdf", "kind": "read"},
            {"title": "Garcia-Molina and Salem: Sagas (1987)", "url": "https://www.cs.princeton.edu/research/techreps/598", "kind": "read"}],
   "try": {"title": "Choose a method for three jobs", "minutes": 3,
    "steps": ["Read the three jobs. Job 1 moves money between two partitions of one CockroachDB cluster.",
              "Job 2 debits a wallet in PostgreSQL and charges a card through the HTTP API of a card company.",
              "Job 3 writes an order in Oracle and a message in IBM MQ, and the two support XA. For each job, write a method."],
    "expect": "Job 1: the commit protocol of the database itself, because the two partitions are in one system. Job 2: a saga with an idempotency key, because the card API has no prepare step. Job 3: XA can work here, if the log of the transaction manager is on a durable disk. Many teams still choose a saga, because a dead coordinator locks the order rows."}}
 ],
 "analogy": "You plan a dinner by text, and you ask each friend: \"Friday at eight? If yes, keep the evening free.\" When each friend says yes, you write \"dinner is on\" in your diary, and then you text each friend. The diary line is the commit point, and a friend who keeps Friday free holds a lock. The picture breaks when your phone dies: a friend calls around after a day. An in-doubt database waits with its locks until the coordinator comes back.",
 "in_your_world": "You meet 2PC in a Java service with two XA data sources under JTA, for example in Quarkus with Narayana. Run `SHOW max_prepared_transactions;` on your PostgreSQL servers: a 0 means that nothing there uses 2PC. If the value is not 0, alert on each row of `pg_prepared_xacts` that is older than one minute, because a healthy coordinator finishes faster. A transfer that shows \"pending\" in a banking app is frequently a step of a saga.",
 "mistake": "The usual mistake is to roll back an old prepared transaction by hand, to free a locked row. If the coordinator log has the COMMIT line, another participant can be committed already, and the payment is now half done. No tool reports it. Before you finish a gid by hand, read the coordinator log. If the log is gone, check the same txId on the other participants, and do what they did.",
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
   {"say": "Check the order in `run` that makes the rule safe. The COMMIT line reaches disk after each yes and before the first COMMIT PREPARED. In the other order, a crash can lose the line after one side committed.", "lang": "text",
    "code": "safe:    PREPARE all -> fsync \"txf-5 COMMIT\" -> COMMIT PREPARED wallets -> COMMIT PREPARED payouts\nunsafe:  PREPARE all -> COMMIT PREPARED wallets -> crash (no line on disk)\n         recovery: no line for txf-5 -> ROLLBACK PREPARED txf-5@payouts -> half a payment"}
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
  "prompt": "Close the lab. Write one query for the current database. It gives one row for each prepared transaction: its gid, and the number of sessions that wait for it now. A prepared transaction with no waiter gets 0. Then compare your query with the answer.",
  "answer": sql(IN_DOUBT_SOLUTION)
 },
 "recap": [
  "Two commits on two machines leave a gap, and a crash in the gap loses 30.00 with no error.",
  "Two-phase commit prepares each participant, writes one COMMIT line to the coordinator log, and then commits each participant.",
  "PostgreSQL votes yes with PREPARE TRANSACTION, keeps the prepared change in `pg_prepared_xacts` with its locks, and needs `max_prepared_transactions` above 0.",
  "A dead coordinator leaves its participants in doubt with their locks, until recovery reads the log and commits or rolls back each id.",
  "XA and JTA give 2PC between products, and the log of the transaction manager must survive a lost disk.",
  "A Percolator-style commit keeps the decision in the data, and a saga gives up isolation for local steps with compensations."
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
   "options": ["It counts as running, so VACUUM keeps the versions it can see",
               "A prepared transaction switches off autovacuum until it ends",
               "The dead versions belong to the prepared transaction itself",
               "VACUUM must wait for the row locks of the prepared transaction"],
   "answer": 0,
   "why": "VACUUM removes an old version only when no running transaction can see it. A prepared transaction counts as running, so its snapshot horizon holds back the cleanup. The PostgreSQL docs warn that a long prepared transaction interferes with VACUUM, and in extreme cases forces a shutdown to prevent transaction ID wraparound.",
   "from": "txn-04"},
  {"q": "A Quarkus service uses Narayana with the default log, and it runs in a container with no persistent volume. The container dies after the two PREPAREs and starts again. What happens to the two branches?",
   "options": ["Narayana commits them, because each vote was yes", "PostgreSQL rolls them back after its lock timeout",
               "The new Narayana reads the log and finishes them", "They stay in doubt until a person decides"],
   "answer": 3,
   "why": "The default log is the folder `ObjectStore` on the local disk, and the new container has an empty disk. `recover` finds the two branches, but no log says commit or abort. PostgreSQL never ends a prepared transaction alone. The Quarkus guide gives the fix: keep the log in a database through JDBC."},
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
  "answer": "XA runs two-phase commit: Oracle and MQ prepare and vote yes, the transaction manager writes one COMMIT line, and then it tells the two to commit. That makes the outcome all or nothing. If the service dies after the two votes, the order rows stay locked and the message stays in doubt, until the transaction manager comes back with its log. If that log was on a lost disk, a person must guess. I suggest one local Oracle transaction for the order and an outbox row, and a separate program that sends each outbox row to MQ with an id that the warehouse checks for duplicates."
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
