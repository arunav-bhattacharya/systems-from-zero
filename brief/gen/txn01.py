"""Lesson txn-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn01.py

The running example: Ivy, customer 9 of the course database, with accounts 109 and 209 at 5000 cents each, the data of
the lab (labs/sql/src/test/kotlin/sfz/txn/l01/IsolationTest.kt). Each number and each output in the text comes from a
run on the test Mac (Apple M2 Max, PostgreSQL 18.6 in Docker, pgJDBC 42.7.14) or from a source that the text names.
The runs and the removed claims are listed in brief/retrofit/txn-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


def stack(cards, accent=None):
    """A compare panel: cards from the top to the bottom, with an arrow between two cards. cards: (text, hue)."""
    def draw(s, x, y):
        for i, (t, hue) in enumerate(cards):
            cy = y + i * 50
            s.card(x + 30, cy, 260, 34, t, "acc" if i == accent else hue)
            if i:
                s.line(x + 160, cy - 15, x + 160, cy - 5, "ln", True)
    return draw


PG = "https://www.postgresql.org/docs/18/"
HERMITAGE = "https://github.com/ept/hermitage"
CONNECT = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"
START = "From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`."
TWO = f"Open two terminals, A and B, in the `labs` folder. In each, run `{CONNECT}`."

# ------------------------------------------------------------------ part 1
S0 = """Put the debit and the credit of a transfer between `BEGIN` and `COMMIT`. Then a crash between the two statements undoes the debit, and no money goes missing.

The example of this lesson is Ivy, customer 9 of the course database. She has two accounts, 109 and 209, with 5000 cents each in the column `balance_minor`. She moves 20.00 from 109 to 209. That is two statements:

```sql
UPDATE accounts SET balance_minor = balance_minor - 2000 WHERE account_id = 109;
UPDATE accounts SET balance_minor = balance_minor + 2000 WHERE account_id = 209;
```

Outside a transaction, each statement commits alone. This is autocommit, the default of psql and of a new JDBC connection. If the program dies after the first statement, 109 keeps its debit and 209 never gets the credit. In the box, that run left 109 at 3000 and 209 at 5000.

A transaction is a group of statements that the database applies together, or not at all. `BEGIN` starts it. Its changes are a draft that no other session sees. `COMMIT` makes the full draft permanent in one step. `ROLLBACK`, a lost connection or a crash before `COMMIT` throws the full draft away.

Why is the commit one step? On `COMMIT`, PostgreSQL writes one commit record to the write-ahead log, the notebook of the database on disk. With `synchronous_commit = on`, the default, it answers only after that record is on disk. Before the record, the transaction did not occur. After it, all of it did.

An error also spoils the full transaction. In the box, the credit breaks a CHECK rule of the table. After that error, PostgreSQL refuses each statement with `current transaction is aborted`, and the `COMMIT` at the end prints `ROLLBACK`.

In Kotlin, a JDBC program sets `conn.autoCommit = false`, runs the two updates, and calls `conn.commit()`. On an exception it calls `conn.rollback()`.

Next action: run the box, and write the balance of 109 that you expect after each crash."""

def fig0(wide):
    return compare("Two versions of one transfer with the same crash after the debit. In autocommit, the debit is "
                   "committed, the credit never runs, and 109 shows 3000 while 209 shows 5000. In one transaction, the "
                   "debit is only a draft, PostgreSQL rolls it back, and both accounts show 5000.", 190,
                   ("Autocommit", stack([("debit 109: committed", "lilac"), ("crash", "stone"),
                                         ("credit 209: never runs", "stone"), ("109: 3000, 209: 5000", "peach")])),
                   ("One transaction", stack([("debit 109: in the draft", "lilac"), ("crash", "stone"),
                                              ("PostgreSQL rolls back", "stone"), ("109: 5000, 209: 5000", "mint")], 3)),
                   wide=wide)

FIG0 = figure(
    "The same crash loses 20.00 in autocommit and nothing in a transaction",
    "Two versions of Ivy's transfer, with a crash after the debit. Top to bottom is the order in time.",
    fig0(True), fig0(False),
    "Runs of the box on the test Mac. `\\q` in the middle of the box closes the session, as a crash does.")

TRY0 = psql("psql, database course", r"""
-- 1. autocommit: the debit commits alone, then the program "crashes"
UPDATE accounts SET balance_minor = balance_minor - 2000 WHERE account_id = 109;
\q
-- open psql again
SELECT account_id, balance_minor FROM accounts WHERE customer_id = 9 ORDER BY account_id;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;

-- 2. one transaction, and the same crash
BEGIN;
UPDATE accounts SET balance_minor = balance_minor - 2000 WHERE account_id = 109;
\q
-- open psql again
SELECT account_id, balance_minor FROM accounts WHERE customer_id = 9 ORDER BY account_id;

-- 3. an error in the middle of a transaction
BEGIN;
UPDATE accounts SET balance_minor = balance_minor - 2000 WHERE account_id = 109;
UPDATE accounts SET balance_minor = balance_minor + 2000, status = 'open' WHERE account_id = 209;
SELECT account_id, balance_minor FROM accounts WHERE customer_id = 9 ORDER BY account_id;
COMMIT;
""")

# ------------------------------------------------------------------ part 2
S1 = """ACID names four promises of a transaction, and only two of them are clear. Read each letter as follows:

| Letter | It sounds like | What PostgreSQL gives you |
|---|---|---|
| Atomicity | all or nothing | a transaction that fails before `COMMIT` leaves no change, so you can run it again |
| Consistency | the data stays valid | the rules that you wrote as constraints, and no others |
| Isolation | no interference | what your isolation level allows; the default is Read Committed |
| Durability | committed data survives | the commit record is on disk before `COMMIT` answers, with the default settings |

Atomicity is about faults, not about other sessions. The part "Moving money takes two changes" showed it: the crash threw the full draft away. What other sessions see at the same time is the job of isolation.

Consistency is your job. The database checks only the rules that you wrote down. In the box, PostgreSQL refuses a refund of 0, because the table has the rule `CHECK (amount_minor > 0)`. Then it accepts refunds of 58000 in all on payment 5, a payment of 48000. Nobody wrote the rule "refunds stay at or below the payment".

Durability has a setting. With `synchronous_commit = off`, `COMMIT` answers before its record is on disk. The PostgreSQL docs say that a crash then loses the last few transactions. The window is at most three times `wal_writer_delay`, which was 200ms on the test Mac. The docs also say that the data stays consistent: the loss is a loss of the newest commits, not a corruption.

So "ACID compliant" tells you little about isolation. Ask a better question of each database: which races does its default level let through? The next parts answer it for PostgreSQL.

Next action: run the box, and decide before each INSERT if PostgreSQL accepts it."""

TRY1 = psql("psql, database course", r"""
SHOW transaction_isolation;
SHOW synchronous_commit;
SELECT p.amount_minor,
       (SELECT sum(r.amount_minor) FROM refunds r WHERE r.payment_id = p.payment_id) AS refunded
FROM payments p WHERE p.payment_id = 5;

BEGIN;
INSERT INTO refunds (payment_id, amount_minor, reason, created_at) VALUES (5, 40000, 'customer_request', now());
SELECT sum(amount_minor) AS refunded FROM refunds WHERE payment_id = 5;
INSERT INTO refunds (payment_id, amount_minor, reason, created_at) VALUES (5, 0, 'customer_request', now());
ROLLBACK;
""")

# ------------------------------------------------------------------ part 3
S2 = """An isolation level decides one thing: from which moment a statement reads. That moment is a snapshot. A statement sees each change that committed before its snapshot, and nothing else.

PostgreSQL keeps old versions of a row, so a reader never waits for a writer. It also never shows a change that is not committed. That error, a dirty read, does not occur at any level in PostgreSQL.

1. Read Committed, the default, takes a new snapshot at the start of each statement. In the box, A read 109 as 5000. B took 1000 and committed. A read again in the same transaction and got 4000. That is a non-repeatable read.
2. Repeatable Read takes one snapshot at the first statement and keeps it to the end. This is snapshot isolation. In the box, A read 4000 two times, also after B committed 3000.

Repeatable Read also changes writes. A then tried to update 109, the row that B changed after A's snapshot. PostgreSQL refused with `could not serialize access due to concurrent update`, SQLSTATE 40001. A writes over no version that it did not see.

The PostgreSQL docs give the table of the standard levels. PostgreSQL allows fewer anomalies than the SQL standard does: its Repeatable Read has no phantom reads. The docs also say that each program at Repeatable Read or Serializable must be ready to retry after 40001.

Do not trust the name of a level. Hermitage, a set of tests by Martin Kleppmann, runs the same races against many databases. In its table, Oracle "serializable" is snapshot isolation. MySQL "repeatable read" stops neither the lost update nor write skew. The table "Same name, different promise" below gives more.

Next action: open two terminals, and run the box one statement at a time."""

def fig2(wide):
    return compare("Two versions of the same reads. At Read Committed, A reads 5000, B takes 1000 and commits, and A "
                   "reads 4000. At Repeatable Read, A reads 4000, B takes 1000 and commits, and A reads 4000 again from "
                   "its first snapshot.", 140,
                   ("Read Committed", stack([("A reads 5000", "sky"), ("B takes 1000, commits", "peach"),
                                             ("A reads 4000", "sky")], 2)),
                   ("Repeatable Read", stack([("A reads 4000", "sky"), ("B takes 1000, commits", "peach"),
                                              ("A reads 4000 again", "sky")])),
                   wide=wide)

FIG2 = figure(
    "Read Committed reads at each statement, and Repeatable Read keeps its first snapshot",
    "The two SELECTs of session A, with one commit of session B between them. Top to bottom is the order in time.",
    fig2(True), fig2(False),
    "Runs of the box on the test Mac. The second block starts at 4000, because B committed in the first block.")

TRY2 = psql("psql, two sessions on database course", r"""
-- A, at Read Committed (the default)
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
UPDATE accounts SET balance_minor = balance_minor - 1000 WHERE account_id = 109;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
COMMIT;

-- A, now at Repeatable Read
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
UPDATE accounts SET balance_minor = balance_minor - 1000 WHERE account_id = 109;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = balance_minor - 500 WHERE account_id = 109;
\echo :SQLSTATE
ROLLBACK;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;
""")

# ------------------------------------------------------------------ part 4 (the video "write-skew" sits here)
S3 = """Two withdrawals that each check Ivy's total and then change a different account both pass, at Read Committed and at Repeatable Read. Ivy ends at minus 60.00, and nothing reports an error.

The rule of the bank: one account can go below zero, if Ivy's total stays at zero or above. Two withdrawals of 8000 come at the same moment, one from 109 and one from 209. Each runs one transaction:

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;                    -- 10000: allowed
UPDATE accounts SET balance_minor = balance_minor - 8000 WHERE account_id = 109;  -- B: 209
COMMIT;
```

Both read 10000 from snapshots taken before either one wrote. A changes 109 and B changes 209. Different rows means different row locks, so neither waits. No row has two writers, so Repeatable Read finds nothing to refuse.

Both commit. On the test Mac, 109 and 209 then read minus 3000 each. The same run at Read Committed gave the same result.

This is write skew. Each transaction read rows that the other one then changed. Each write was correct for the data that its transaction saw. One after the other, the second withdrawal sees 2000 and refuses. Together, they make a state that no order of the two can make.

Each rule that reads rows that it does not write has this gap. Examples are a daily limit of one shop, checked at several card readers, or two refunds that each check what is left of one payment.

There are two fixes:

1. Lock the rows of the rule before the check: `SELECT ... FROM accounts WHERE customer_id = 9 FOR UPDATE`. On the test Mac, B's lock waited for A's commit. Then B read a total of 2000.
2. Run at Serializable, the subject of the next part.

Hermitage lists Oracle "serializable" as snapshot isolation. So on Oracle, a check across rows needs the lock of fix 1, whatever the level is called.

Next action: run the box, and decide before the two COMMITs if one of them fails."""

def fig3(wide):
    return sequence(
        "Sequence with three parties: withdrawal A and withdrawal B each read Ivy's total from the accounts as 10000. "
        "A takes 8000 from 109 and commits. B takes 8000 from 209 and commits. Both commits work, and the total is "
        "minus 6000 with no error.",
        [(("Withdrawal A", "A"), "sky"), (("accounts", "accounts"), "lilac"), (("Withdrawal B", "B"), "sky")],
        [("call", 0, 1, ("SELECT sum", "sum")), ("reply", 1, 0, "10000"),
         ("call", 2, 1, ("SELECT sum", "sum")), ("reply", 1, 2, "10000"),
         ("call", 0, 1, ("109 minus 8000, COMMIT", "109, COMMIT")),
         ("call", 2, 1, ("209 minus 8000, COMMIT", "209, COMMIT")),
         ("note", 1, ("total: -6000", "-6000"), "acc", ("no error", "no error"))], wide=wide)

FIG3 = figure(
    "Each withdrawal saw 10000 and changed its own row, so Ivy's total fell to minus 6000",
    "The statements of two withdrawals at Repeatable Read, from the top to the bottom.",
    fig3(True), fig3(False),
    "Run of the box on the test Mac. Read Committed gave the same result. No row had two writers, so nothing waited.")

TRY3 = psql("psql, two sessions on database course", r"""
-- A
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;
-- B
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;
-- A: 10000 >= 8000, so withdraw from 109
UPDATE accounts SET balance_minor = balance_minor - 8000 WHERE account_id = 109;
-- B: 10000 >= 8000, so withdraw from 209
UPDATE accounts SET balance_minor = balance_minor - 8000 WHERE account_id = 209;
-- A
COMMIT;
-- B
COMMIT;
-- A
SELECT account_id, balance_minor FROM accounts WHERE customer_id = 9 ORDER BY account_id;
UPDATE accounts SET balance_minor = 5000 WHERE customer_id = 9;
""")

# ------------------------------------------------------------------ part 5
S4 = """Run the two withdrawals at Serializable. PostgreSQL then aborts one of them with SQLSTATE 40001, and your code runs that transaction again from `BEGIN`.

Serializable promises a result that some order of the transactions, one after the other, can also give. PostgreSQL keeps that promise with Serializable Snapshot Isolation (SSI). Each transaction reads from one snapshot, as at Repeatable Read. On top of that, PostgreSQL notes what each transaction read and checks each write against the notes.

A read 209, and B wrote it. B read 109, and A wrote it. No order of A and B explains both, so PostgreSQL aborts one.

On the test Mac, A's `COMMIT` worked. B's `COMMIT` failed:

```text
ERROR:  could not serialize access due to read/write dependencies among transactions
DETAIL:  Reason code: Canceled on identification as a pivot, during commit attempt.
```

The abort is half of the fix. The other half is the retry: run all of B again, reads included. In the box, B's new snapshot showed a total of 2000, so B refuses. A retry of only the failed statement reuses the old read, and the old read is the bug.

Retry only the codes that mean "nothing occurred, try again":

1. 40001, a serialization failure.
2. 40P01, a deadlock: two transactions that each wait for a lock of the other.

A CHECK violation (23514) fails the same way each time, so throw it. The PostgreSQL docs say that a duplicate key (23505) needs more care: it can be a hidden conflict or a lasting fault. Give the loop a limit of attempts. The lab builds this loop as `serializable` in `Retry.kt`.

Keep side effects out of the loop. An email or a call to another service runs again on each attempt, and an abort does not undo it. Send it after the commit.

Next action: run part 1 of the box, and read the SQLSTATE of B's COMMIT."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: A and B each read the total and update their own account at Serializable. A "
        "commits. B's commit fails with 40001. B runs again from BEGIN, reads a total of 2000, and refuses.",
        [(("Withdrawal A", "A"), "sky"), ("PostgreSQL", "lilac"), (("Withdrawal B", "B"), "sky")],
        [("call", 0, 1, ("sum, debit 109", "sum, 109")), ("call", 2, 1, ("sum, debit 209", "sum, 209")),
         ("call", 0, 1, "COMMIT"), ("reply", 1, 0, ("committed", "ok")),
         ("call", 2, 1, "COMMIT"), ("reply*", 1, 2, "40001"),
         ("call", 2, 1, ("BEGIN again, sum", "again, sum")), ("reply", 1, 2, ("2000: refuse", "2000"))], wide=wide)

FIG4 = figure(
    "At Serializable, B's COMMIT fails with 40001, and B's retry reads 2000 and refuses",
    "The statements of the two withdrawals, from the top to the bottom.",
    fig4(True), fig4(False),
    "Run of the box on the test Mac. The lab test `two withdrawals through serializable` checks the same result with two threads.")

TRY4 = psql("psql, two sessions on database course", r"""
-- 1. the two withdrawals at SERIALIZABLE
-- A
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;
-- B
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;
-- A
UPDATE accounts SET balance_minor = balance_minor - 8000 WHERE account_id = 109;
-- B
UPDATE accounts SET balance_minor = balance_minor - 8000 WHERE account_id = 209;
-- A
COMMIT;
-- B
COMMIT;
\echo :SQLSTATE
-- 2. B runs again from the start
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT sum(balance_minor) FROM accounts WHERE customer_id = 9;
ROLLBACK;
-- A: put the money back
UPDATE accounts SET balance_minor = 5000 WHERE customer_id = 9;
""")

# ------------------------------------------------------------------ part 6
S5 = """A retry is safe only when the program knows that the first attempt failed. After a lost answer to `COMMIT`, it does not know. So send one idempotency key with each attempt.

The case: the program sends `COMMIT` for a charge of 42.00. The commit record can reach the disk, and then the network between the program and the database goes away. On the test Mac, a small Java program cut the connection before `commit()`. pgJDBC threw SQLSTATE 08006, `An I/O error occurred while sending to the backend`. The driver sees only a broken connection, so the error cannot say if the commit reached the disk. A blind retry can charge Ivy two times.

An idempotency key is a value that the program chooses one time for each charge, before the first attempt. Each attempt sends the same key. A UNIQUE constraint on the key column allows one row for each key. Idempotent means that two runs have the same effect as one run.

The table `payments` has such a column: `payment_uid`, with a UNIQUE constraint and a default of `uuidv7()`. The default is the trap. Each attempt that leaves the column out gets a new uid, so the constraint never matches. In the box, two attempts with no key gave two rows, ids 38 and 39.

With the key, insert with `ON CONFLICT (payment_uid) DO NOTHING`. The first attempt inserted row 40. The second attempt printed `INSERT 0 0` and returned no row. When the insert returns no row, read the row of the key and return it. Then the caller gets the same answer as from the first attempt.

So sort the failures into three groups:

1. 40001 and 40P01: nothing occurred. Run the full transaction again.
2. 08006 and other codes that start with 08: the result is unknown. Retry only with the same key.
3. 23514 and other rule errors: the same result each time. Do not retry.

Next action: run the box, and count the rows that each pair of inserts leaves."""

def fig5(wide):
    return compare("Two versions of a retry after a lost answer. With a new key on each attempt, the second INSERT adds "
                   "a second row and Ivy pays two times. With the same key, the second INSERT finds the key and adds "
                   "nothing, so one row stays.", 190,
                   ("New key each attempt", stack([("attempt 1: row 38", "lilac"), ("answer lost", "stone"),
                                                   ("attempt 2: row 39", "lilac"), ("2 rows: paid twice", "peach")])),
                   ("Same key each attempt", stack([("attempt 1: row 40", "lilac"), ("answer lost", "stone"),
                                                    ("attempt 2: INSERT 0 0", "lilac"), ("1 row: paid once", "mint")], 3)),
                   wide=wide)

FIG5 = figure(
    "With one key on each attempt, a lost answer gives one charge, not two",
    "Two versions of the same retry of a 42.00 charge. Top to bottom is the order in time.",
    fig5(True), fig5(False),
    "Runs of the box on the test Mac. The row ids depend on the rows that your database already has.")

TRY5 = psql("psql, database course", r"""
-- a charge sent two times with no key: each attempt gets a new payment_uid
INSERT INTO payments (card_id, merchant_id, amount_minor, status, created_at)
VALUES (5, 2, 4200, 'succeeded', now()) RETURNING payment_id;
INSERT INTO payments (card_id, merchant_id, amount_minor, status, created_at)
VALUES (5, 2, 4200, 'succeeded', now()) RETURNING payment_id;

-- the same charge with the key that the client chose before its first attempt
INSERT INTO payments (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019a6f00-0000-7000-8000-00000000c0de', 5, 2, 4200, 'succeeded', now())
ON CONFLICT (payment_uid) DO NOTHING RETURNING payment_id;
INSERT INTO payments (payment_uid, card_id, merchant_id, amount_minor, status, created_at)
VALUES ('019a6f00-0000-7000-8000-00000000c0de', 5, 2, 4200, 'succeeded', now())
ON CONFLICT (payment_uid) DO NOTHING RETURNING payment_id;

SELECT count(*) FROM payments WHERE card_id = 5 AND amount_minor = 4200;
DELETE FROM payments WHERE card_id = 5 AND amount_minor = 4200;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-01",
 "format": 2,
 "title": "What a transaction promises: ACID and isolation levels",
 "minutes": 65,
 "goal": "By the end, you can group statements into a transaction and say which races each isolation level of PostgreSQL lets through. You can also write a retry that charges one time only.",
 "before": [
  {"id": "store-06", "idea": "PostgreSQL writes each change to the write-ahead log on disk before it changes the data, and replays the log after a crash."},
  {"id": "sql-09", "idea": "`INSERT ... ON CONFLICT DO NOTHING` inserts a row only when no row with the same unique key exists."}
 ],
 "warmup": {
  "q": "Ivy has 5000 cents in account 109 and 5000 in account 209. Two withdrawals of 8000 run at the same moment at Repeatable Read. Each checks that her total covers 8000, then takes 8000 from a different account. What occurs?",
  "options": ["The second withdrawal waits for the first, then sees 2000 and refuses",
              "Both commit, and her total ends at minus 6000",
              "The second COMMIT fails with SQLSTATE 40001",
              "The second UPDATE fails, because the first one changed her total"],
  "answer": 1,
  "why": "On the test Mac, both COMMITs worked, and 109 and 209 read minus 3000 each. The two transactions changed different rows, so neither waited for a lock. Repeatable Read refuses only a write to a row that changed after its snapshot. The 40001 comes at Serializable: the part \"Serializable stops Ivy\" shows it."
 },
 "sections": [
  {"h": "Moving money takes two changes, and a crash can land between them", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18 tutorial: Transactions", "url": PG + "tutorial-transactions.html", "kind": "docs"}],
   "try": {"title": "Crash a transfer two ways", "minutes": 4,
    "steps": [START, f"Open psql: `{CONNECT}`.",
              "Run the box one block at a time. After each `\\q`, open psql again with the same command.",
              "Before each SELECT, write the balance of 109 that you expect."],
    "code": TRY0,
    "expect": "Block 1 leaves the debit and loses the credit: 109 reads 3000 and 209 reads 5000. Block 2 loses nothing: 109 and 209 read 5000, because PostgreSQL rolled back the open transaction. In block 3, the SELECT inside the transaction showed 109 at 3000 before the error. Then:\n\n```text\nERROR:  new row for relation \"accounts\" violates check constraint \"accounts_status_check\"\nDETAIL:  Failing row contains (209, customer, 9, null, USD, open, 7000, 2026-01-20 11:06:00+00).\nERROR:  current transaction is aborted, commands ignored until end of transaction block\nROLLBACK\n```\n\nThe `COMMIT` printed `ROLLBACK`, and 109 is at 5000 again."}},
  {"h": "ACID: four promises, and the fine print on each", "body": S1,
   "no_figure": "The four letters have the same three properties, so the part gives them as a table. The box shows the one relation that matters: a rule that is written is kept, and a rule that is not written is not.",
   "refs": [{"title": "PostgreSQL 18: Asynchronous commit", "url": PG + "wal-async-commit.html", "kind": "docs"}],
   "try": {"title": "Find what the database keeps, and what it does not", "minutes": 3,
    "steps": [f"Open psql: `{CONNECT}`.",
              "Run the two SHOW lines and the SELECT of payment 5.",
              "Run the transaction one statement at a time. Before each INSERT, decide if PostgreSQL accepts it."],
    "code": TRY1,
    "expect": "The settings are `read committed` and `on`. Payment 5 is 48000, and 18000 of it is refunded. The first INSERT works, and the sum is 58000. The second INSERT fails:\n\n```text\nERROR:  new row for relation \"refunds\" violates check constraint \"refunds_amount_minor_check\"\nDETAIL:  Failing row contains (8, 5, 0, customer_request, 2026-12-19 03:19:47.311864+00).\n```\n\nThe ROLLBACK removes the refund of 40000. The refund id (8 on a new database) goes up on each run, because PostgreSQL never gives a number of a sequence back."}},
  {"h": "Isolation levels: which moment a transaction reads, and names that mislead", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html", "kind": "docs"},
            {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE, "kind": "read"}],
   "try": {"title": "Run the same SELECT two times at two levels", "minutes": 5,
    "steps": [START, TWO,
              "Run the Read Committed block. Switch terminals at each comment. Compare A's two reads.",
              "Run the Repeatable Read block. Decide what A's second SELECT and A's UPDATE print."],
    "code": TRY2,
    "expect": "At Read Committed, A reads 5000, then 4000. At Repeatable Read, A reads 4000 two times, and its UPDATE fails:\n\n```text\nERROR:  could not serialize access due to concurrent update\n40001\n```\n\nAfter the ROLLBACK, 109 reads 3000: both changes of B. The last statement puts 5000 back."}},
  {"h": "Ivy goes below zero: write skew, a rule over two rows", "body": S3, "figure": FIG3,
   "refs": [{"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE, "kind": "read"}],
   "try": {"title": "Overdraw Ivy at Repeatable Read", "minutes": 4,
    "steps": [TWO,
              "Run the box. Switch terminals at each comment.",
              "Before the two COMMITs, decide if one of them fails. Then read the two balances."],
    "code": TRY3,
    "expect": "Both sums print 10000. Both UPDATEs print `UPDATE 1` at once, and both COMMITs print `COMMIT`:\n\n```text\n account_id | balance_minor\n------------+---------------\n        109 |         -3000\n        209 |         -3000\n(2 rows)\n```\n\nIvy's total is minus 6000, with no error. The last statement puts 5000 back in each account."}},
  {"h": "Serializable stops Ivy, and the retry has to be safe to repeat", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Serialization failure handling", "url": PG + "mvcc-serialization-failure-handling.html", "kind": "docs"}],
   "try": {"title": "Abort one withdrawal, then retry it", "minutes": 4,
    "steps": [TWO,
              "Run part 1. Switch terminals at each comment. Read the SQLSTATE of B's COMMIT.",
              "Run part 2 in B. Read the total that B's retry sees."],
    "code": TRY4,
    "expect": "Everything up to A's `COMMIT` is the same as at Repeatable Read. Then B's `COMMIT` fails:\n\n```text\nERROR:  could not serialize access due to read/write dependencies among transactions\nDETAIL:  Reason code: Canceled on identification as a pivot, during commit attempt.\nHINT:  The transaction might succeed if retried.\n40001\n```\n\nB's retry reads a total of 2000, so the withdrawal refuses. 109 reads minus 3000 and 209 reads 5000 until the last statement."}},
  {"h": "A lost answer to COMMIT: the idempotency key", "body": S5, "figure": FIG5,
   "refs": [{"title": "PostgreSQL 18: INSERT, the ON CONFLICT clause", "url": PG + "sql-insert.html", "kind": "docs"}],
   "try": {"title": "Send one charge two times", "minutes": 3,
    "steps": [f"Open psql: `{CONNECT}`.",
              "Run the two inserts with no key. Write the two ids.",
              "Run the two inserts with the key. Then count the rows."],
    "code": TRY5,
    "expect": "The inserts with no key return two new ids (38 and 39 on a new database): two charges. With the key, the first insert returns a new id (40), and the second returns no row:\n\n```text\n payment_id\n------------\n(0 rows)\n\nINSERT 0 0\n count\n-------\n     3\n(1 row)\n```\n\nThree rows: two from the pair with no key, one from the pair with the key. The last statement deletes the three rows."}}
 ],
 "analogy": "Picture the two cashiers Anna and Ben, each with a till, and one shop rule: the two tills together keep at least 100 in change. Each cashier looks at both tills, sees 160, and takes 80 from their own till. Each pen guards one till, so neither cashier waits for the other. The shop ends with 0 in change. One pen for both tills is the lock of all of Ivy's rows, and a manager who stops one cashier at the end is Serializable. The picture breaks at the retry: a cashier forgets nothing, but a transaction must read again from the start.",
 "in_your_world": "You meet this in each service that checks a rule before a write: a credit limit, the stock of one product, a budget across cards. Run `SHOW default_transaction_isolation;` on your database: on PostgreSQL it says `read committed`. Search your code for a SELECT that checks a total, followed by an UPDATE of one row. That pair needs a lock, a constraint or Serializable. Also search for each retry: it needs a key if it can repeat a charge.",
 "mistake": "The usual mistake is to retry only the statement that failed with 40001. The old read stays, so the retry writes a value from the old snapshot, and the race comes back. Roll back and run the full transaction again from `BEGIN`, reads included. Put the `COMMIT` inside the retry: in the box of the part on Serializable, the conflict came at `COMMIT`.",
 "compare": {
  "title": "Same name, different promise",
  "head": ["Level name", "Database", "What Hermitage measured"],
  "rows": [["READ COMMITTED", "PostgreSQL, Oracle, SQL Server (default)", "Stops dirty reads. Lets the lost update and write skew through."],
           ["REPEATABLE READ", "PostgreSQL", "Snapshot isolation. Stops the lost update. Lets write skew through."],
           ["REPEATABLE READ", "MySQL InnoDB (default)", "Stops neither the lost update nor write skew."],
           ["SERIALIZABLE", "Oracle", "Snapshot isolation. Lets write skew through."],
           ["SERIALIZABLE", "PostgreSQL, MySQL, SQL Server", "Serializable. Stops each race of the tests."]],
  "note": "From the summary table of Hermitage, read for this lesson. The PostgreSQL rows agree with the runs of the boxes on the test Mac. The MySQL, Oracle and SQL Server rows are not measured here; the lesson on lost updates runs the MySQL case."
 },
 "worked": {
  "title": "Sort the failures of one charge",
  "steps": [
   {"say": "A charge runs in a retry loop. List the errors that the loop can see, with the code that the test Mac printed for each one.", "lang": "text",
    "code": "could not serialize access ...                 40001\ndeadlock detected                              40P01\nAn I/O error occurred while sending ...        08006\nduplicate key value violates unique ...        23505\nviolates check constraint ...                  23514"},
   {"say": "For each error, ask if the transaction occurred. The codes 40001 and 40P01 abort it, so nothing occurred. The code 08006 can come after the commit record reached the disk, so nobody knows. The code 23514 is a rule, and a second attempt breaks the same rule. A plain 23505 on `payment_uid` means that the key is there already.", "lang": "text",
    "code": "40001, 40P01    nothing occurred    -> run the full transaction again\n08006           unknown             -> retry with the same payment_uid\n23505           key is there        -> read the row of the key\n23514           same result         -> throw"},
   {"say": "Check the key. The retry after 08006 is safe only because each attempt sends the same `payment_uid`, chosen before the first attempt. With `ON CONFLICT (payment_uid) DO NOTHING`, an attempt that finds the key inserts nothing. The code then reads the row of the key.", "lang": "text",
    "code": "attempt 1:  INSERT key k   -> row 40, COMMIT, answer lost (08006)\nattempt 2:  INSERT key k   -> INSERT 0 0\n            SELECT payment_id WHERE payment_uid = k   -> 40\nresult:     one charge, and the caller gets 40 both times"}
  ]
 },
 "lab": {
  "title": "Stop the double withdrawal, then write the retry loop",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/txn/l01/withdraw.sql", f"{lab}/main/kotlin/sfz/txn/l01/Retry.kt"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 7 of the 10 tests failed: 2 `withdraw` tests and the 5 `serializable` tests.",
   "Read `withdraw.sql`. The tests run it in two sessions at once, one statement at a time, and print each statement in the failure.",
   "Fix `withdraw.sql`: change its isolation level, or lock the rows of the rule before the UPDATE. Run the tests.",
   "Write `serializable` in `Retry.kt` from its KDoc: autocommit off, SERIALIZABLE, work, commit, retry on 40001 and 40P01.",
   "Run the tests until all 10 pass. The last test runs two real withdrawals on two threads."
  ],
  "hints": [
   "`BEGIN ISOLATION LEVEL SERIALIZABLE;` is a fix of one line. The tests retry a session that fails with 40001, and the retry sees the first withdrawal.",
   "The lock fix stays at Read Committed: `SELECT 1 FROM accounts WHERE customer_id = (SELECT customer_id FROM accounts JOIN withdrawal USING (account_id)) FOR UPDATE;` before the UPDATE. At Repeatable Read the same lock gave 40001 on the test Mac.",
   "In `serializable`, call `conn.commit()` inside the try. Catch `SQLException`, roll back, and rethrow unless `e.sqlState` is 40001 or 40P01 and attempts remain."
  ],
  "done_when": "All 10 tests in `IsolationTest` pass."
 },
 "drill": {
  "title": "The anomaly table, from memory",
  "minutes": 4,
  "prompt": "Close the lesson. For PostgreSQL, write what occurs at Read Committed, Repeatable Read and Serializable for a dirty read, a non-repeatable read, a lost update and write skew. Then write one sentence on when a retry after a failed COMMIT is safe. Compare with the answer.",
  "answer": {"lang": "text", "src": "                     Read Committed   Repeatable Read   Serializable\ndirty read           never            never             never\nnon-repeatable read  occurs           never             never\nlost update          occurs           error 40001       error 40001\nwrite skew           occurs           occurs            error 40001\n\nA retry after a failed COMMIT is safe only if each attempt sends the same\nidempotency key under a UNIQUE constraint, because the first COMMIT can have\nreached the disk before the connection broke."}
 },
 "recap": [
  "A transaction makes several changes count as one: a crash or an error before the commit record reaches the write-ahead log undoes all of them.",
  "ACID is four promises: a failed transaction leaves nothing, only written rules are kept, isolation is your level, and durability has a setting.",
  "Read Committed takes a snapshot for each statement; Repeatable Read keeps one and refuses a write over a newer row with 40001.",
  "Write skew lets two transactions that each check a rule over two rows break the rule together, at Read Committed and at Repeatable Read.",
  "Serializable aborts one of them with 40001, and the program runs the full transaction again, reads included.",
  "After a lost answer to `COMMIT`, a retry is safe only with an idempotency key under a UNIQUE constraint."
 ],
 "quiz": [
  {"q": "At Read Committed, transaction A counts the ledger entries of account 109 two times. Between the two counts, B adds an entry for 109 and commits. What does A's second count return?",
   "options": ["The same as the first: a transaction sees one picture", "One more than the first: each statement takes a new snapshot",
               "An error, because rows changed while A ran", "The same as the first, unless A used FOR UPDATE"],
   "answer": 1,
   "why": "Read Committed takes a new snapshot at the start of each statement, so the second count sees B's committed row. In the box of the part on isolation levels, A read 5000 and then 4000 in one transaction. At Repeatable Read, the two counts agree."},
  {"q": "A new database says \"Full ACID\" on its home page. Two requests read one customer's total, and each takes money from a different account. What does the label tell you about them?",
   "options": ["They behave as if they ran one after the other", "That they cannot lose an update, because of the I in ACID",
               "Nothing yet: find which races its default level lets through", "Nothing can fail if both run in a transaction"],
   "answer": 2,
   "why": "ACID promises some isolation level, not which one. PostgreSQL defaults to Read Committed, and the write skew of Ivy passed at that level on the test Mac. Read the default level, and look it up in a test such as Hermitage."},
  {"q": "A transaction at Repeatable Read fails on its third statement with SQLSTATE 40001. What must the program do?",
   "options": ["Roll back, and run the full transaction again from BEGIN", "Run the third statement again in the same transaction",
               "Switch that statement to Read Committed and run it again", "Nothing, because PostgreSQL retried it already"],
   "answer": 0,
   "why": "After an error, the transaction accepts only ROLLBACK. The retry must also read again, because 40001 means that the reads are old. One statement again writes a value from the old snapshot: the lost update that the error stopped."},
  {"q": "A shop can take at most 1000.00 a day. On Oracle at SERIALIZABLE, each payment sums today's takings and inserts the payment if it fits. Two card readers take a payment at the same moment. What can occur?",
   "options": ["Nothing bad, because SERIALIZABLE stops each race", "One INSERT always fails with a serialization error",
               "The second SELECT waits until the first transaction commits", "Both inserts commit, and the shop goes over the limit"],
   "answer": 3,
   "why": "Hermitage lists Oracle SERIALIZABLE as snapshot isolation. The two payments read the same total and insert different rows, so no row has two writers: write skew. Lock one row that each payment must touch, such as the shop row, with SELECT ... FOR UPDATE."},
  {"q": "A Kotlin service sends COMMIT for a charge, and pgJDBC throws SQLSTATE 08006. What must it do?",
   "options": ["Retry with a new payment_uid, because the old attempt failed", "Retry with the same payment_uid and ON CONFLICT DO NOTHING",
               "Report a failure, because no answer means no charge", "Send COMMIT again on a new connection"],
   "answer": 1,
   "why": "The commit record can be on disk before the connection broke, so the result is unknown. A retry with the same key inserts if the first attempt failed and finds the row if it worked. A new uid makes a lost answer into a double charge, as the two rows 38 and 39 of the box show. A COMMIT on a new connection commits nothing.",
   "from": "sql-09"}
 ],
 "terms": [
  {"term": "Transaction", "plain": "A group of statements whose changes become permanent together at COMMIT, or not at all."},
  {"term": "Autocommit", "plain": "The mode in which each statement is a transaction of its own. psql and a new JDBC connection use it."},
  {"term": "Snapshot", "plain": "The moment from which a statement reads: it sees each change that committed before it, and nothing else."},
  {"term": "Isolation level", "plain": "The setting that decides when a transaction takes its snapshot, and which conflicts become errors."},
  {"term": "Write skew", "plain": "Two transactions read the same rows, change different rows, and together break a rule that each one checked."},
  {"term": "Serialization failure (40001)", "plain": "PostgreSQL aborts a transaction because its commit breaks the isolation level. Run the full transaction again."},
  {"term": "Idempotency key", "plain": "A value that the program chooses one time for an operation and sends with each attempt; a UNIQUE constraint makes a repeat do nothing."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"PostgreSQL is ACID, so two payments at once cannot break our data. And a retry is always safe.\" Explain where each half is wrong.",
  "answer": "ACID gives atomic, durable commits at some isolation level, and PostgreSQL's default is Read Committed. At that level, two payments that each check a total and change a different row both pass: on the test Mac, Ivy ended at minus 6000. A lock on the rows of the rule, or Serializable, stops it. A retry after 40001 or 40P01 is safe if it runs the full transaction again. A retry after a lost answer to COMMIT is safe only with the same idempotency key, because the first attempt can have committed."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read Committed has a special rule for writes. An UPDATE can find that another transaction changed its row and committed. Then it applies the change to the new version, and it checks its WHERE again. That rule is why `SET balance_minor = balance_minor - 1000` loses no update at Read Committed. The PostgreSQL docs on transaction isolation describe it. The lesson \"Lost updates: row locks, SKIP LOCKED and job queues\" runs it.\n\nThe notes of SSI have a cost of their own. The lesson \"Concurrency control: locks, deadlocks and SSI\" shows how PostgreSQL keeps them, and when it aborts a transaction that did nothing wrong.\n\nA rule over rows that do not exist yet needs more than a lock on the rows that you read. Two bookings of one free room are an example. The lesson \"Write skew and phantoms: when there is no row to lock\" builds it."
 },
 "sources": [
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "PostgreSQL 18: Serialization failure handling", "url": PG + "mvcc-serialization-failure-handling.html"},
  {"title": "PostgreSQL 18: Asynchronous commit", "url": PG + "wal-async-commit.html"},
  {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/txn01_stage.py)
from txn01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
