"""Lesson txn-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn02.py

The running example: Ivy's account 109 of the course database, at 5000 cents, with a card payment and a monthly fee that
arrive at the same moment; then the table `jobs` of the course data, and two transfers between 109 and 209. The lab:
labs/sql/src/test/kotlin/sfz/txn/l02/RowLocksTest.kt. Each number and each output comes from a run on the test Mac (Apple
M2 Max, PostgreSQL 18.6 and MySQL 8.4.13 in Docker) or from a source that the text names. The runs and the removed claims
are listed in brief/retrofit/txn-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def sql(path):
    """An SQL file of the lab, read from disk, with its comment lines left out."""
    lines = read(path).splitlines()
    body = "\n".join(l for l in lines if not l.lstrip().startswith("--")).strip() + "\n"
    return {"lang": "sql", "title": path.rsplit("/", 1)[1], "src": body, "file": path}


def psql(title, src, lang="postgresql"):
    """The commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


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
TWO = f"Open two terminals, A and B, in the `labs` folder. In each, run `{CONNECT}`."
CLAIM_SOLUTION = f"{lab}/solution/resources/sfz/txn/l02/claim_job.sql"
TRANSFER_SOLUTION = f"{lab}/solution/resources/sfz/txn/l02/transfer.sql"

# ------------------------------------------------------------------ part 1 (the video "lost-update" sits here)
S0 = """Two transactions that read a balance, subtract in Kotlin, and write the result lose one of the two changes. The row lock makes the second write wait, and the second write still erases the first.

Ivy's account 109 holds 5000 cents. A card payment and a monthly fee of 1000 each arrive at the same moment. Each program runs one transaction with the same three steps:

```kotlin
val balance = selectBalance(109)        // 5000
updateBalance(109, balance - 1000)      // SET balance_minor = 4000
```

One after the other, the balance ends at 3000.

Now the two overlap. Both read 5000. The payment writes 4000 and commits. The fee writes 4000 and commits. On the test Mac, 109 then read 4000: two charges, and the balance fell by 1000. No statement reported an error.

This is a lost update. Two transactions read the same value, each writes a result computed from it, and the second write erases the first. The pattern behind it is the read-modify-write cycle: read a value, compute a new one in the program, write it back.

Why did the lock not help? An UPDATE puts a row lock on each row that it changes. Any other writer of that row waits until the holder commits or rolls back. So the fee's UPDATE waited for the payment's commit. Then it wrote the value that it got from the program: 4000.

The program computed that value from a read that was no longer true. The lock put the two writes in order, and it did not compute the number again.

The same cycle hides in other places:

1. A like counter that reads 41, adds 1 in code, and writes 42.
2. A service that loads a full order, changes one field, and saves the full order.
3. A worker that reads which job is next, then marks it as taken. The part on job queues comes back to it.

Next action: run the box, and write the balance that you expect before the last SELECT."""

def fig0(wide):
    return sequence(
        "Sequence with three parties: the payment and the fee each read 5000 from row 109. The payment writes 4000 and "
        "holds the row lock. The fee writes 4000 and waits. The payment commits, then the fee's write goes through, and "
        "the row shows 4000: one charge is lost.",
        [(("Payment", "Payment"), "sky"), (("row 109", "row 109"), "lilac"), (("Fee", "Fee"), "sky")],
        [("call", 0, 1, "read"), ("reply", 1, 0, "5000"), ("call", 2, 1, "read"), ("reply", 1, 2, "5000"),
         ("call", 0, 1, ("SET 4000", "4000")), ("call", 2, 1, ("SET 4000: waits", "4000: waits")),
         ("call", 0, 1, "COMMIT"),
         ("note", 1, ("balance: 4000", "4000"), "acc", ("one charge lost", "one lost"))], wide=wide)

FIG0 = figure(
    "The fee waited for the lock, then wrote the 4000 that it computed before the wait",
    "The statements of the payment and the fee on row 109, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run of the box on the test Mac, at Read Committed, the default. Each statement printed its normal result.")

TRY0 = psql("psql, two sessions on database course", r"""
-- A
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- A: the payment writes 5000 - 1000
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109;
-- B: the fee writes 5000 - 1000 too (this one waits)
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109;
-- A
COMMIT;
-- B
COMMIT;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;
""")

# ------------------------------------------------------------------ part 2
S1 = """Take the computation out of the program, or make the database check it. Each of the three fixes below gave 3000 or the correct retry on the test Mac.

The first fix lets the database subtract: `SET balance_minor = balance_minor - 1000`. The second UPDATE still waits for the row lock. When the lock goes, PostgreSQL reads row 109 again as the payment committed it, checks the WHERE again, and subtracts from 4000. On the test Mac, the balance ended at 3000. Use this fix each time that SQL can compute the new value. It needs no extra lock and no retry.

The second fix locks the row when you read it. Some values need logic that SQL cannot do, for example a fraud score from another service. Then read with `SELECT balance_minor FROM accounts WHERE account_id = 109 FOR UPDATE`. That read takes the lock that an UPDATE takes. In the box of this part, the fee's read waited for the payment's commit, then returned 4000.

The PostgreSQL docs say that PostgreSQL keeps no list of locked rows in memory. It marks the row itself, so there is no limit on the number of locked rows. A mark is a write to the page.

Lock no more than you need. `FOR NO KEY UPDATE` is enough when you do not delete the row or change its key. On the test Mac, `FOR UPDATE` on card 5 made an INSERT of a payment for card 5 wait. With `FOR NO KEY UPDATE`, the same INSERT went through at once. The foreign key check of the INSERT takes a weaker lock that only `FOR UPDATE` blocks.

The third fix is compare-and-set. Read with no lock, then write only if the value is still the one that you read: `... WHERE account_id = 109 AND balance_minor = 5000`. In the box, the fee's compare-and-set waited for the payment, then printed `UPDATE 0`. The fee read 4000 again and wrote 3700. A version column does the same job for a row with many fields.

Choose the lock for a row that many transactions want at the same time. Choose compare-and-set for a row that is rarely shared.

Next action: run the box, and decide how many rows B's first UPDATE changes."""

def fig1(wide):
    return compare("Two versions of the fee's UPDATE after the same wait. With a value from the program, it writes 4000 "
                   "and one charge is lost. With balance minus 1000, PostgreSQL reads the committed 4000 again and "
                   "writes 3000, so both charges stay.", 240,
                   ("SET balance = 4000", stack([("payment: 4000, holds lock", "sky"), ("fee waits for the lock", "stone"),
                                                 ("payment commits", "sky"), ("fee writes its 4000", "sky"),
                                                 ("4000: one charge lost", "peach")])),
                   ("SET balance = balance - 1000", stack([("payment: 4000, holds lock", "sky"), ("fee waits for the lock", "stone"),
                                                           ("payment commits", "sky"), ("fee reads 4000, subtracts", "sky"),
                                                           ("3000: both charges", "mint")], 4)),
                   wide=wide)

FIG1 = figure(
    "After the same wait, the subtraction in SQL keeps both charges",
    "The fee's UPDATE in two versions, with the payment first. Top to bottom is the order in time.",
    fig1(True), fig1(False),
    "Runs on the test Mac at Read Committed. A lock on read and compare-and-set also ended with both charges.")

TRY1 = psql("psql, two sessions on database course", r"""
-- compare-and-set
-- A
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- A: the payment, if the balance is still what A read
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109 AND balance_minor = 5000;
-- B: the fee of 300, if the balance is still what B read (waits)
UPDATE accounts SET balance_minor = 4700 WHERE account_id = 109 AND balance_minor = 5000;
-- A
COMMIT;
-- B: read again, and try again
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = 3700 WHERE account_id = 109 AND balance_minor = 4000;
COMMIT;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;

-- lock on read: the same two charges of 1000
-- A
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109 FOR UPDATE;
-- B (waits)
BEGIN;
SELECT balance_minor FROM accounts WHERE account_id = 109 FOR UPDATE;
-- A
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109;
COMMIT;
-- B: it read 4000, so it writes 3000
UPDATE accounts SET balance_minor = 3000 WHERE account_id = 109;
COMMIT;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;
""")

# ------------------------------------------------------------------ part 3
S2 = """Run the broken read-modify-write at Repeatable Read, and PostgreSQL refuses the second write with SQLSTATE 40001. Run the same statements in MySQL at its REPEATABLE READ, and the second write erases the first with no error.

At Repeatable Read, a transaction reads from one snapshot, taken at its first statement. The fee's UPDATE waits for the payment's lock. Then it finds a version of row 109 that committed after its snapshot. Read Committed moves on to the new version. Repeatable Read cannot, so PostgreSQL aborts the fee with `could not serialize access due to concurrent update`. The program runs the full transaction again, with the retry loop of the lesson on ACID and isolation levels, and the second run reads 4000.

This rule is first-updater-wins. Of two transactions that change the same row at the same time, the first keeps the row and the second fails. It catches the bug also when the program writes a plain number, because the check is on the row, not on the SQL.

MySQL with InnoDB, its default storage engine, uses the same level name as its default. On the test Mac, MySQL 8.4.13 ran the same script. The fee's UPDATE waited for the payment's lock, and then it worked. Both COMMITs worked, and 109 read 4700. Two charges of 1300 in all, and the balance fell by 300.

Hermitage, a set of race tests by Martin Kleppmann, gives the same result. Its table lists MySQL "repeatable read" as a level that lets the lost update through. On MySQL, use one of the three fixes of the part before this one, or SERIALIZABLE.

First-updater-wins needs one copy of the row that each writer must touch. A store that accepts writes on several copies at once cannot lock one row or compare with the newest version. The track on replication shows the tools that it uses instead.

Next action: run the PostgreSQL block, then the MySQL block, and compare the two final balances."""

def fig2(wide):
    return compare("The same script of two read-modify-writes at REPEATABLE READ. In PostgreSQL 18.6, the fee's UPDATE "
                   "fails with 40001 after the payment commits, and 4000 stays. In MySQL 8.4.13, the fee's UPDATE works "
                   "after the wait, and the balance ends at 4700, so the payment of 1000 is lost.", 190,
                   ("PostgreSQL 18.6", stack([("both read 5000", "sky"), ("payment commits 4000", "sky"),
                                              ("fee tries to write 4700", "sky"), ("ERROR 40001, retry", "mint")])),
                   ("MySQL 8.4.13", stack([("both read 5000", "sky"), ("payment commits 4000", "sky"),
                                           ("fee tries to write 4700", "sky"), ("4700: payment lost", "peach")], 3)),
                   wide=wide)

FIG2 = figure(
    "Same level name, same script: PostgreSQL refuses the second write, MySQL keeps it",
    "Two sessions at REPEATABLE READ, the payment of 1000 first and the fee of 300 second. Top to bottom is the order in time.",
    fig2(True), fig2(False),
    "Runs of the box on the test Mac. In both databases, the fee's UPDATE waited for the payment's lock.")

TRY2 = psql("two sessions in psql, then two in mysql", r"""
-- PostgreSQL. A
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- A: the payment of 1000
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109;
-- B: the fee of 300 (waits)
UPDATE accounts SET balance_minor = 4700 WHERE account_id = 109;
-- A
COMMIT;
-- B
\echo :SQLSTATE
ROLLBACK;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;

-- MySQL (REPEATABLE READ is its default). A
START TRANSACTION;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- B
START TRANSACTION;
SELECT balance_minor FROM accounts WHERE account_id = 109;
-- A
UPDATE accounts SET balance_minor = 4000 WHERE account_id = 109;
-- B (waits)
UPDATE accounts SET balance_minor = 4700 WHERE account_id = 109;
-- A
COMMIT;
-- B
COMMIT;
-- A
SELECT balance_minor FROM accounts WHERE account_id = 109;
UPDATE accounts SET balance_minor = 5000 WHERE account_id = 109;
""", "sql")

# ------------------------------------------------------------------ part 4
S3 = """Claim a job with `FOR UPDATE SKIP LOCKED`. Each worker then takes the oldest job that no other worker holds, and nobody waits.

The company writes slow work as rows of the table `jobs`: receipts to send, shops to pay, payments for the fraud team. Workers loop: find the oldest due job, mark it `running`, do it, mark it `done`. In the course data, five jobs are `queued` and due. The oldest is job 2.

Claiming a job is a read-modify-write. A worker reads which job is next, then marks it as taken. Two workers that read the same job both mark it. That is the claim of `claim_job.sql` in the lab. On the test Mac, three workers ran the five jobs with this claim, and each job took 1 second. Job 2 ran three times, and the five jobs took 10 claims.

`FOR UPDATE` on the inner SELECT stops the double claim. A second worker waits for the lock on job 2. When the first worker commits, PostgreSQL checks job 2 again, sees `running`, and returns job 3. But the workers keep their transaction open while they work, so they queue on one row. On the test Mac, the five jobs took 5.04 to 5.05 seconds: one job at a time. In 4 of 6 runs, one worker also got no row while jobs still waited.

`SKIP LOCKED` says that any due job is good: skip a row that another transaction locked. The claim is one statement that picks, locks, marks and returns a job:

```sql
UPDATE jobs
SET status = 'running', locked_by = current_setting('application_name'),
    locked_at = now(), attempts = attempts + 1
WHERE job_id = (SELECT job_id FROM jobs
                WHERE status = 'queued' AND run_after <= now()
                ORDER BY run_after, job_id LIMIT 1
                FOR UPDATE SKIP LOCKED)
RETURNING job_id, kind, payload;
```

On the test Mac, the three workers got jobs 2, 3 and 5 at once, and the five jobs took 2.01 to 2.02 seconds. `NOWAIT` is the third choice: it fails at once with SQLSTATE 55P03. The PostgreSQL docs say that SKIP LOCKED gives an inconsistent view of the data. Use it for a queue, never for a report or a balance check.

A worker that holds its transaction during the work gets a lease for free. If the worker dies, PostgreSQL rolls back, and the job is `queued` again. For a slow call to another company, commit the claim first, and let a reaper put back old `running` jobs.

Next action: run the box in three terminals, and write the job that each worker gets."""

def fig3(wide):
    return bars([("No lock", 6.06, "6.1 s", "stone"), ("FOR UPDATE", 5.04, "5.0 s", "stone"),
                 ("FOR UPDATE SKIP LOCKED", 2.02, "2.0 s", "mint")], 7,
                "Bars of the time that three workers took for five jobs of 1 second each: no lock 6.1 seconds, with job "
                "2 run three times; FOR UPDATE 5.0 seconds, one job at a time; FOR UPDATE SKIP LOCKED 2.0 seconds.",
                2, wide=wide)

FIG3 = figure(
    "With SKIP LOCKED, three workers finish five jobs in 2.0 seconds, not 5.0",
    "Seconds for three workers to finish the five due jobs, each job 1 second, by the claim that they use.",
    fig3(True), fig3(False),
    "Six runs of each claim on the test Mac, with the same result each time to 0.04 s. With no lock, the 5 jobs took 10 claims.")

TRY3 = psql("psql, three sessions on database course", r"""
-- A, then B, then C: the same two statements
BEGIN;
UPDATE jobs
SET status = 'running', locked_by = current_setting('application_name'),
    locked_at = now(), attempts = attempts + 1
WHERE job_id = (SELECT job_id FROM jobs
                WHERE status = 'queued' AND run_after <= now()
                ORDER BY run_after, job_id LIMIT 1
                FOR UPDATE SKIP LOCKED)
RETURNING job_id, kind, locked_by;

-- A: does anybody wait for a lock?
SELECT application_name, state, wait_event_type FROM pg_stat_activity
WHERE application_name LIKE 'worker-%' ORDER BY 1;
-- B: the oldest queued job, but fail and do not wait
SELECT job_id, kind FROM jobs WHERE status = 'queued' ORDER BY run_after, job_id LIMIT 1 FOR UPDATE NOWAIT;
\echo :SQLSTATE
ROLLBACK;
-- C: the worker crashes
ROLLBACK;
-- A: finish job 2, then claim again
COMMIT;
BEGIN;
UPDATE jobs
SET status = 'running', locked_by = current_setting('application_name'),
    locked_at = now(), attempts = attempts + 1
WHERE job_id = (SELECT job_id FROM jobs
                WHERE status = 'queued' AND run_after <= now()
                ORDER BY run_after, job_id LIMIT 1
                FOR UPDATE SKIP LOCKED)
RETURNING job_id, kind, locked_by;
ROLLBACK;
UPDATE jobs SET status = 'queued', locked_by = NULL, locked_at = NULL, attempts = 0 WHERE job_id IN (2, 3, 5);
""")

# ------------------------------------------------------------------ part 5
S4 = """Two transfers that lock the same two rows in opposite orders wait for each other. PostgreSQL ends the wait after 1 second and aborts one of them with SQLSTATE 40P01.

Ivy moves 1000 from 109 to 209. At the same moment, a planned transfer moves 3000 from 209 to 109. Each transfer is two UPDATEs, and each UPDATE locks its row:

1. Transfer A locks 109. Transfer B locks 209.
2. A wants 209, so A waits for B.
3. B wants 109, so B waits for A.

Neither can finish. That is a deadlock: a ring of transactions, each waiting for a lock that the next one holds.

PostgreSQL does not wait forever. A transaction that waits for a lock for `deadlock_timeout`, 1s by default, checks who waits for whom. When it finds a ring, it aborts one transaction.

On the test Mac, A started to wait first, and A got `ERROR:  deadlock detected` after 1.001 to 1.006 seconds in three runs. B's UPDATE then went through, and B committed. The docs say that you cannot predict which transaction PostgreSQL aborts. The retry loop of the lesson on ACID and isolation levels treats 40P01 as it treats 40001.

Better: make the ring impossible. Each transaction takes its locks in the same order. Sort the two account ids, and lock both rows before the first change:

```sql
SELECT account_id FROM accounts
WHERE account_id IN (109, 209)
ORDER BY account_id
FOR UPDATE;
```

Now B's first lock request is for 109, which A holds. B waits and holds nothing, so no ring can form. On the test Mac, B waited until A committed, and both transfers went through: 109 ended at 7000 and 209 at 3000. A consumer that applies a batch of balance changes keeps the same rule: sort the batch by account id first.

Two more tools:

1. `SET lock_timeout = '2s'` ends each wait for a lock after 2 seconds with SQLSTATE 55P03. On the test Mac, the wait took 2.003 seconds.
2. An advisory lock is a lock on a number that your program chooses. `pg_try_advisory_xact_lock(1, 20260612)` returned true in A and false in B, and it was free again after A's COMMIT.

Next action: run block 1 of the box, and note which terminal gets the error."""

def fig4(wide):
    return sequence(
        "Sequence with three parties: transfer A updates 109, transfer B updates 209. A wants 209 and waits for B. B wants "
        "109 and waits for A: a ring. After one second, PostgreSQL aborts A with 40P01, and B's update goes through.",
        [(("Transfer A", "A"), "sky"), (("accounts", "accounts"), "lilac"), (("Transfer B", "B"), "sky")],
        [("call", 0, 1, ("UPDATE 109", "109")), ("call", 2, 1, ("UPDATE 209", "209")),
         ("call", 0, 1, ("UPDATE 209: waits", "209: waits")), ("call", 2, 1, ("UPDATE 109: waits", "109: waits")),
         ("note", 1, ("a ring, 1 s", "ring, 1 s"), "stone"),
         ("reply*", 1, 0, ("40P01, rolled back", "40P01")), ("reply", 1, 2, ("UPDATE 1", "UPDATE 1"))], wide=wide)

FIG4 = figure(
    "Each transfer holds one row and wants the other, until PostgreSQL aborts one after 1 second",
    "The UPDATEs of two transfers in opposite directions, from the top to the bottom.",
    fig4(True), fig4(False),
    "Three runs on the test Mac: A, which waited first, got 40P01 each time. The docs say that the choice is not predictable.")

TRY4 = psql("psql, two sessions on database course", r"""
-- 1. A moves 1000 from 109 to 209; B moves 3000 from 209 to 109
-- A
BEGIN;
UPDATE accounts SET balance_minor = balance_minor - 1000 WHERE account_id = 109;
-- B
BEGIN;
UPDATE accounts SET balance_minor = balance_minor - 3000 WHERE account_id = 209;
-- A (waits for B)
UPDATE accounts SET balance_minor = balance_minor + 1000 WHERE account_id = 209;
-- B (waits for A: a ring)
UPDATE accounts SET balance_minor = balance_minor + 3000 WHERE account_id = 109;
-- the terminal with the error: \echo :SQLSTATE, then ROLLBACK; the other: COMMIT
SELECT account_id, balance_minor FROM accounts WHERE account_id IN (109, 209) ORDER BY account_id;
UPDATE accounts SET balance_minor = 5000 WHERE account_id IN (109, 209);

-- 2. the same transfers, with both locks first, in account_id order
-- A
BEGIN;
SELECT account_id FROM accounts WHERE account_id IN (109, 209) ORDER BY account_id FOR UPDATE;
-- B (waits for A, and holds nothing)
BEGIN;
SELECT account_id FROM accounts WHERE account_id IN (209, 109) ORDER BY account_id FOR UPDATE;
-- A
UPDATE accounts SET balance_minor = balance_minor - 1000 WHERE account_id = 109;
UPDATE accounts SET balance_minor = balance_minor + 1000 WHERE account_id = 209;
COMMIT;
-- B
UPDATE accounts SET balance_minor = balance_minor - 3000 WHERE account_id = 209;
UPDATE accounts SET balance_minor = balance_minor + 3000 WHERE account_id = 109;
COMMIT;
SELECT account_id, balance_minor FROM accounts WHERE account_id IN (109, 209) ORDER BY account_id;
UPDATE accounts SET balance_minor = 5000 WHERE account_id IN (109, 209);
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-02",
 "format": 2,
 "title": "Lost updates: row locks, SKIP LOCKED and job queues",
 "minutes": 70,
 "goal": "By the end, you can find the read-modify-write that loses updates and stop it four ways. You can also build a job queue that many workers share, and order locks so that two transfers never deadlock.",
 "before": [
  {"id": "txn-01", "idea": "Repeatable Read keeps one snapshot for the full transaction, and refuses a write over a row that changed after it with SQLSTATE 40001."},
  {"id": "txn-01", "idea": "After 40001 or 40P01, the program rolls back and runs the full transaction again, reads included."}
 ],
 "warmup": {
  "q": "Two programs each take 1000 from account 109, which holds 5000, at the same moment, at the default level. Each reads the balance, subtracts in Kotlin, and writes the result with `SET balance_minor = 4000`. The second write waits for the first. What is the balance at the end?",
  "options": ["3000, because the wait put the two charges in order", "4000, because one charge is lost",
              "5000, because the second transaction undoes the first", "The second write fails with an error"],
  "answer": 1,
  "why": "On the test Mac, 109 read 4000. Both programs read 5000 before either one wrote, and each computed 4000. The wait put the two writes in order, but the second value was fixed before the wait. An error comes only at Repeatable Read: the part on Repeatable Read shows it."
 },
 "sections": [
  {"h": "Read, compute, write: two charges and one lost update", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation, Read Committed", "url": PG + "transaction-iso.html", "kind": "docs"}],
   "try": {"title": "Lose an update", "minutes": 4,
    "steps": [TWO,
              "Run the box. Switch terminals at each comment. B's UPDATE hangs until A commits.",
              "Before the last SELECT, write the balance that you expect."],
    "code": TRY0,
    "expect": "Both SELECTs print 5000. B's UPDATE prints nothing until A commits. Then:\n\n```text\n-- B, after A's COMMIT\nUPDATE 1\nCOMMIT\n-- A\n balance_minor\n---------------\n          4000\n(1 row)\n```\n\nTwo charges, and the balance fell by 1000. The last statement puts 5000 back."}},
  {"h": "Three fixes in the database: subtract in the UPDATE, lock on read, or compare and set", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Explicit locking, row-level locks", "url": PG + "explicit-locking.html", "kind": "docs"}],
   "try": {"title": "Compare and set, then lock on read", "minutes": 5,
    "steps": [TWO,
              "Run the compare-and-set block. Before A's COMMIT, decide how many rows B's first UPDATE changes.",
              "Run the lock-on-read block. Note which statement of B waits."],
    "code": TRY1,
    "expect": "In the first block, B's first UPDATE waits for A, then prints `UPDATE 0`: the balance is no longer 5000. B reads 4000, its second UPDATE prints `UPDATE 1`, and A reads 3700. In the second block, B's `SELECT ... FOR UPDATE` waits until A commits, then prints 4000. The final SELECT prints 3000. The last statement puts 5000 back."}},
  {"h": "Repeatable Read catches the lost update in PostgreSQL, and MySQL lets it through", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation, Repeatable Read", "url": PG + "transaction-iso.html", "kind": "docs"},
            {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE, "kind": "read"}],
   "try": {"title": "Run the same race in PostgreSQL and in MySQL", "minutes": 7,
    "steps": [TWO + " Run the PostgreSQL block.",
              "Start MySQL 8.4 from the `labs` folder: `docker compose -f env/mysql.yml up -d --wait`.",
              "Open two terminals with `docker compose -f env/mysql.yml exec db mysql course`, and run the MySQL block.",
              "Stop MySQL with `docker compose -f env/mysql.yml down -v`."],
    "code": TRY2,
    "expect": "In PostgreSQL, B's UPDATE fails when A commits:\n\n```text\nERROR:  could not serialize access due to concurrent update\n40001\n```\n\nA reads 4000. In MySQL, B's UPDATE waits for A, then works:\n\n```text\nQuery OK, 1 row affected\nRows matched: 1  Changed: 1  Warnings: 0\n```\n\nBoth COMMITs work, and A reads 4700. The payment of 1000 is gone. Each block ends by putting 5000 back."}},
  {"h": "A to-do list of jobs: claiming one is a read-modify-write too", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: SELECT, the locking clause", "url": PG + "sql-select.html", "kind": "docs"}],
   "try": {"title": "Three workers, and nobody waits", "minutes": 5,
    "steps": [f"Open three terminals, A, B and C, in the `labs` folder. In each, run `{CONNECT}`.",
              "Name the workers: `SET application_name = 'worker-1';` in A, `'worker-2'` in B, `'worker-3'` in C.",
              "Run `BEGIN;` and the claim in A, then B, then C. Do not commit. Write the job of each.",
              "Run the rest of the box, from the wait check to the new claim in A."],
    "code": TRY3,
    "expect": "Each claim returns at once with a different job:\n\n```text\n-- A\n job_id |     kind     | locked_by\n--------+--------------+-----------\n      2 | fraud_review | worker-1\n-- B\n      3 | send_receipt | worker-2\n-- C\n      5 | settle_merchant | worker-3\n```\n\n`pg_stat_activity` shows worker-1 `active` and the other two `idle in transaction`, with no `Lock` wait. The NOWAIT test fails at once with `ERROR:  could not obtain lock on row in relation \"jobs\"` and `55P03`. After the two rollbacks and A's COMMIT, A's new claim returns job 3. The last statement resets the three jobs."}},
  {"h": "Two transfers that lock in opposite orders wait forever: deadlock", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Explicit locking, deadlocks and advisory locks", "url": PG + "explicit-locking.html", "kind": "docs"}],
   "try": {"title": "Make a deadlock, then prevent it", "minutes": 5,
    "steps": [TWO + " Run `\\timing on` in both.",
              "Run block 1. Switch terminals at each comment. Wait 1 second after B's second UPDATE.",
              "In the terminal with the error, run `\\echo :SQLSTATE` and `ROLLBACK`. Commit the other, and read the balances.",
              "Run block 2. Note what waits and what fails."],
    "code": TRY4,
    "expect": "In block 1, about 1 second after B's second UPDATE, one terminal prints the error (A on the test Mac; your numbers differ):\n\n```text\nERROR:  deadlock detected\nDETAIL:  Process 1902 waits for ShareLock on transaction 1078; blocked by process 1903.\nProcess 1903 waits for ShareLock on transaction 1077; blocked by process 1902.\nHINT:  See server log for query details.\nCONTEXT:  while updating tuple (0,34) in relation \"accounts\"\nTime: 1006.137 ms (00:01.006)\n```\n\n`\\echo :SQLSTATE` prints `40P01`. Only B's transfer applies: 109 reads 8000 and 209 reads 2000. In block 2, B's locking SELECT waits until A commits, and nothing fails. The final SELECT shows 7000 and 3000: both transfers, one time each."}}
 ],
 "analogy": "Picture the two cashiers Anna and Ben and their one paper tally, with one pen in a holder. The tally says 50. Each cashier reads 50, sells for 10, and computes 40 in their head. Ben waits politely while Anna writes 40 with the pen, then writes his own 40. The pen is the row lock: it puts the two writes in order, and it does not compute the number again.\n\nThe fix is to write \"minus 10\" with the pen in hand, which is the subtraction in SQL. The picture breaks at Repeatable Read: no pen refuses a cashier, but PostgreSQL refuses the second writer with 40001.",
 "in_your_world": "You meet the lost update in each service that loads an entity, changes a field, and saves it: a stock count, a balance, a counter. A version column with `AND version = ?` is the compare-and-set of an ORM. Search your code for a SELECT of a number followed by an UPDATE that writes a computed value. A job table with ten workers needs `SKIP LOCKED` in its claim.",
 "mistake": "The usual mistake is to trust the row lock: \"the second write waits, so it is safe\". The wait puts the writes in order, and the second write still carries the value that the program computed before the wait. Move the computation into the UPDATE (`SET x = x - n`), or lock the row on read, or compare and set. Then test with two sessions, as in the boxes of this lesson.",
 "compare": {
  "title": "Four fixes, one race",
  "head": ["Fix", "What B does after A commits", "Result on the test Mac"],
  "rows": [["`SET balance_minor = balance_minor - 1000`", "reads the committed row again and subtracts", "3000"],
           ["`SELECT ... FOR UPDATE` before the computation", "its read waits, then returns 4000", "3000"],
           ["compare-and-set: `AND balance_minor = 5000`", "`UPDATE 0`, then a new read and a new try", "3700 (fee of 300)"],
           ["`REPEATABLE READ` in PostgreSQL", "its UPDATE fails with 40001", "4000, then the retry"]],
  "note": "Each row is a run with two sessions on the test Mac, at the default level unless the row says otherwise. The same broken script at MySQL's REPEATABLE READ ended at 4700, with no error."
 },
 "worked": {
  "title": "Choose the fix for four writes",
  "steps": [
   {"say": "List the writes of one service. Mark each one that reads a value, computes in the program, and writes the result.", "lang": "text",
    "code": "1. like counter:      read likes, write likes + 1\n2. wallet charge:     read balance, write balance - amount\n3. fraud hold:        read balance, call the fraud service, write a new limit\n4. order edit:        load the order, change the address, save the order"},
   {"say": "Choose the cheapest fix that works. SQL can compute 1 and 2. Number 3 needs a value from another service, so lock the row on read. Number 4 is a row with many fields that two people rarely edit at once, so use a version column.", "lang": "text",
    "code": "1. UPDATE posts SET likes = likes + 1 WHERE post_id = ?\n2. UPDATE accounts SET balance_minor = balance_minor - ? WHERE account_id = ?\n3. SELECT ... FOR UPDATE, call the service, UPDATE, COMMIT\n4. UPDATE orders SET ..., version = version + 1 WHERE order_id = ? AND version = ?"},
   {"say": "Check the case of zero rows. In fix 4, `UPDATE 0` means that another session changed the order. Read it again, and show the person the new version. In fix 3, keep the transaction short: the lock stays during the call.", "lang": "text",
    "code": "fix 4:  UPDATE 0  -> reload, compare, try again\nfix 3:  the call takes 2 s -> each other writer of the row waits 2 s"}
  ]
 },
 "lab": {
  "title": "A job queue that never claims a job twice, and transfers that never deadlock",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/txn/l02/claim_job.sql", f"{lab}/main/resources/sfz/txn/l02/transfer.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 6 of the 10 tests failed: 4 claim tests and 2 transfer tests.",
   "Read the failures of `claim_job.sql`: a worker that waited, and a job that two workers claimed.",
   "Fix the claim, so that a worker skips each job that another worker holds. Run the tests.",
   "Fix `transfer.sql`: lock the two accounts in account id order before the first UPDATE. Run the tests.",
   "Run the tests until all 10 pass. The last test checks that two transfers of other accounts do not wait."
  ],
  "hints": [
   "Put `FOR UPDATE SKIP LOCKED` at the end of the inner SELECT, after `LIMIT 1`.",
   "For the transfer, add one statement after `BEGIN`: `SELECT a.account_id FROM accounts a, transfer t WHERE a.account_id IN (t.from_account, t.to_account) ORDER BY a.account_id FOR UPDATE OF a;`.",
   "`OF a` locks only the account rows, not the row of the temporary table `transfer`."
  ],
  "done_when": "All 10 tests in `RowLocksTest` pass."
 },
 "drill": {
  "title": "The claim and the lock order, from memory",
  "minutes": 5,
  "prompt": "Close the lesson. Write the claim of the oldest due job of `jobs`, so that many workers never wait and never get the same job. Then write a transfer that cannot deadlock with a transfer in the other direction. Compare with the answer.",
  "answer": {"lang": "sql", "title": "claim_job.sql and transfer.sql", "src": sql(CLAIM_SOLUTION)["src"] + "\n" + sql(TRANSFER_SOLUTION)["src"]}
 },
 "recap": [
  "A read-modify-write loses an update: the row lock makes the second write wait, and the second write still carries a value computed before the wait.",
  "Subtract in the UPDATE, lock the row on read with FOR UPDATE, or compare and set and retry on `UPDATE 0`.",
  "PostgreSQL's Repeatable Read refuses the second write with 40001, and MySQL's REPEATABLE READ lets it through with no error.",
  "A job claim with `FOR UPDATE SKIP LOCKED` lets each worker take the next free job: 2.0 seconds for five jobs, not 5.0.",
  "Two transactions that lock rows in opposite orders deadlock until PostgreSQL aborts one with 40P01, so lock in a fixed order."
 ],
 "quiz": [
  {"q": "Three workers claim jobs with `... ORDER BY run_after LIMIT 1 FOR UPDATE` and keep the transaction open during each job of 1 second. Five jobs wait. How long do they take, and what makes it faster?",
   "options": ["About 2 seconds already, because each worker locks a different row", "About 5 seconds, because the workers queue on one row; SKIP LOCKED makes it about 2",
               "About 5 seconds, because PostgreSQL runs one FOR UPDATE for each table", "They never finish, because the three workers deadlock"],
   "answer": 1,
   "why": "All three pick the oldest row, so two wait while one works. On the test Mac, the five jobs took 5.04 seconds with FOR UPDATE and 2.02 seconds with FOR UPDATE SKIP LOCKED. PostgreSQL has no limit of one row lock for each table, and the waits form a line, not a ring."},
  {"q": "A program relies on REPEATABLE READ in PostgreSQL to turn a lost update into a 40001 that it retries. The team moves it to MySQL 8.4 with its default level, also named REPEATABLE READ. What changes?",
   "options": ["Nothing, because both follow the same SQL standard", "MySQL reports a deadlock in place of a serialization failure",
               "MySQL makes the second SELECT wait for the first transaction", "The second write commits with no error, and one update is lost"],
   "answer": 3,
   "why": "On the test Mac, MySQL 8.4.13 let the second UPDATE through after the wait, and the balance ended at 4700 in place of 3700. Hermitage lists MySQL repeatable read as a level that lets the lost update through. On MySQL, subtract in the UPDATE, lock the row, or compare and set."},
  {"q": "Two consumers apply batches of balance changes, one UPDATE for each row, in the order of the messages. A few times a day, one batch fails with SQLSTATE 40P01. What is the best fix?",
   "options": ["Sort each batch by account_id before the UPDATEs", "Raise deadlock_timeout to 10 seconds",
               "Run the batches at SERIALIZABLE", "Add an index on accounts (account_id)"],
   "answer": 0,
   "why": "40P01 is a deadlock: two batches lock the same accounts in different orders. In one order, the second batch waits and holds nothing, so no ring forms. A longer timeout only makes each deadlock wait longer. SERIALIZABLE adds aborts and does not change the lock order."},
  {"q": "A compare-and-set `UPDATE accounts SET balance_minor = 4700 WHERE account_id = 109 AND balance_minor = 5000` prints `UPDATE 0`. What does it mean, and what does the program do?",
   "options": ["The row is locked; the program waits and runs the same UPDATE", "Another session changed the balance; read again and compute again",
               "The UPDATE failed with an error; roll back and report it", "Account 109 does not exist; insert it"],
   "answer": 1,
   "why": "The WHERE no longer matched, because the row is not 5000 now. On the test Mac, the fee's UPDATE waited for the payment's lock, then printed `UPDATE 0`. The fee read 4000 again and wrote 3700. The same UPDATE again changes 0 rows each time."},
  {"q": "A balance check at Repeatable Read fails with 40001 after another session committed a change to the same account. What does the program do?",
   "options": ["Run only the failed UPDATE again", "Switch the statement to Read Committed and run it",
               "Roll back and run the full transaction again, reads included", "Wait 1 second and send COMMIT again"],
   "answer": 2,
   "why": "40001 means that the snapshot is old. Only a full retry reads the new balance. The second run read 4000 on the test Mac and computed the correct value. The lesson on ACID and isolation levels builds this retry loop.",
   "from": "txn-01"}
 ],
 "terms": [
  {"term": "Lost update", "plain": "Two read-modify-write cycles on one value at the same time, where the second write erases the first."},
  {"term": "Read-modify-write cycle", "plain": "Read a value, compute a new value in the program, and write it back."},
  {"term": "Row lock", "plain": "A mark on a row that makes other writers and lockers wait until the holder ends. A plain read ignores it."},
  {"term": "Compare-and-set", "plain": "A write that changes the row only if the value, or a version number, is still the one that you read."},
  {"term": "First-updater-wins", "plain": "The rule of snapshot isolation: of two transactions that change one row at the same time, the second fails."},
  {"term": "SKIP LOCKED", "plain": "An option of a locking read that skips rows that other transactions locked, for job queues."},
  {"term": "Deadlock", "plain": "A ring of transactions, each waiting for a lock that the next one holds. PostgreSQL aborts one with 40P01."},
  {"term": "Advisory lock", "plain": "A lock on a number that the program chooses, for work that is not a row."}
 ],
 "explain_back": {
  "prompt": "A teammate runs ten workers. Each runs `SELECT * FROM payouts_queue WHERE status = 'new' ORDER BY id LIMIT 1 FOR UPDATE`, calls the bank, and marks the row done, in one transaction. Explain what occurs when many payouts wait.",
  "answer": "Each worker reads the same oldest row, so one gets its lock and nine wait. The first worker holds the lock during the bank call, so the nine stay idle and then meet again on the next row. No payout goes out twice, but ten workers run at the speed of one: on the test Mac, three workers needed 5.0 seconds for five jobs, against 2.0 with SKIP LOCKED. Add SKIP LOCKED, and put the claim in one UPDATE with RETURNING. For a slow bank call, commit the claim first, and send the same idempotency key on each attempt."
 },
 "deeper": {
  "minutes": 10,
  "body": "PostgreSQL has four row lock modes: `FOR UPDATE`, `FOR NO KEY UPDATE`, `FOR SHARE` and `FOR KEY SHARE`. A foreign key check takes `FOR KEY SHARE` on the row that it points to. That is why the INSERT of a payment for card 5 waited for `FOR UPDATE` and not for `FOR NO KEY UPDATE`. The page \"Explicit locking\" of the PostgreSQL docs has the table of conflicts.\n\nAn advisory lock comes in two kinds. The docs say that a lock at transaction level ends with the transaction. A lock at session level stays until the session unlocks it or ends, also after a ROLLBACK. With a pool of connections, a session lock stays on a connection that your code gave back. Use the `_xact_` functions.\n\nThe lesson \"Concurrency control: locks, deadlocks and SSI\" builds the deadlock detector and shows where a row lock lives in the row."
 },
 "sources": [
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "PostgreSQL 18: SELECT, the locking clause", "url": PG + "sql-select.html"},
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "Hermitage: testing transaction isolation levels", "url": HERMITAGE}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/txn02_stage.py)
from txn02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
