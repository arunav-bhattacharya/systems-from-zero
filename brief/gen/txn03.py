"""Lesson txn-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/txn03.py

The running example: the rota table `on_call` (shift 1201, Okafor and Lind) and the bookings of meeting room 4, the
data of the lab (labs/sql/src/test/kotlin/sfz/txn/l03/PhantomsTest.kt). Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max, Docker 29.5.3, PostgreSQL 18.6, MySQL 8.4.13) or from a source that the
text names. The runs are listed in brief/retrofit/txn-03.md.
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


def box(lang, title, src):
    """The commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
MY = "https://dev.mysql.com/doc/refman/8.4/en/"
PSQL = "`docker compose -f env/postgres.yml exec db psql -U sfz -d course`"

# ------------------------------------------------------------------ part 1
S0 = """Count the doctors on call, then update your own row, and two doctors who do this at the same moment can both leave. That race is write skew.

A hospital keeps its rota in the table `on_call`, with one row for each doctor on each shift. Shift 1201 has Okafor and Lind on call. The rule says that at least one doctor of a shift stays on call. Each "go off call" request runs one transaction:

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM on_call WHERE shift_id = 1201 AND on_call;   -- 2: another doctor stays
UPDATE on_call SET on_call = false WHERE shift_id = 1201 AND doctor = 'Okafor';
COMMIT;
```

On the test Mac, the two sessions of the box both counted 2. Both updates printed `UPDATE 1` at once, and both commits worked. The shift had nobody on call, and no statement reported an error.

Why does Repeatable Read not stop it? Each transaction reads from its snapshot, which it took before the other wrote. Each UPDATE locks one row, and the two rows are different. Repeatable Read refuses a write only to a row that changed after the snapshot. At Read Committed, the same race gave the same result on the test Mac.

Each write skew has three steps:

1. A query checks a rule over several rows.
2. The program decides from the result.
3. Each transaction writes a different row, and together the writes make the check false.

The fix from the lesson on lost updates still works here, because the rows exist. Lock the rows that the decision reads, at Read Committed:

```sql
SELECT doctor FROM on_call WHERE shift_id = 1201 AND on_call FOR UPDATE;
```

The second request waits until the first one commits. Then PostgreSQL checks each locked row against the `WHERE` part again. Okafor is off call now, so the query returns Lind alone. Lind sees that she is the last doctor, and her transaction changes nothing.

Next action: run block 1 of the box, and guess the two counts before you read them."""

FIG0 = figure(
    "Each doctor counts 2 and writes a different row, so both leave",
    "The statements of the two transactions at Repeatable Read, from the top to the bottom.",
    sequence("Sequence: Okafor's transaction counts 2 doctors on call, and Lind's transaction also counts 2. Okafor's "
             "transaction updates the Okafor row, and Lind's updates the Lind row. Both commit, and nobody is on call.",
             [(("Okafor's tx", "Okafor"), "sky"), ("on_call", "lilac"), (("Lind's tx", "Lind"), "sky")],
             [("call", 0, 1, "count on call"), ("reply", 1, 0, "2"), ("call", 2, 1, "count on call"), ("reply", 1, 2, "2"),
              ("call", 0, 1, ("UPDATE the Okafor row", "UPDATE Okafor")), ("call", 2, 1, ("UPDATE the Lind row", "UPDATE Lind")),
              ("note", 1, "both COMMIT", "acc", "nobody on call")]),
    sequence("Sequence: both transactions count 2, each updates its own row, both commit, and nobody is on call.",
             [(("Okafor's tx", "Okafor"), "sky"), ("on_call", "lilac"), (("Lind's tx", "Lind"), "sky")],
             [("call", 0, 1, "count on call"), ("reply", 1, 0, "2"), ("call", 2, 1, "count on call"), ("reply", 1, 2, "2"),
              ("call", 0, 1, ("UPDATE the Okafor row", "UPDATE Okafor")), ("call", 2, 1, ("UPDATE the Lind row", "UPDATE Lind")),
              ("note", 1, "both COMMIT", "acc", "nobody on call")], wide=False),
    "Block 1 of the box on the test Mac. No row had two writers, so no lock made a session wait.")

TRY0 = box("postgresql", "psql, two sessions on database course", r"""
-- A: the rota
CREATE TABLE on_call (shift_id bigint NOT NULL, doctor text NOT NULL,
                      on_call boolean NOT NULL DEFAULT true, PRIMARY KEY (shift_id, doctor));
INSERT INTO on_call VALUES (1201, 'Okafor', true), (1201, 'Lind', true), (1202, 'Ruiz', true);

-- 1. both doctors go off call at REPEATABLE READ
-- A
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM on_call WHERE shift_id = 1201 AND on_call;
-- B
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM on_call WHERE shift_id = 1201 AND on_call;
-- A: 2 on call, so Okafor may go
UPDATE on_call SET on_call = false WHERE shift_id = 1201 AND doctor = 'Okafor';
-- B: 2 on call, so Lind may go
UPDATE on_call SET on_call = false WHERE shift_id = 1201 AND doctor = 'Lind';
-- A
COMMIT;
-- B
COMMIT;
-- A
SELECT doctor, on_call FROM on_call WHERE shift_id = 1201 ORDER BY doctor;
UPDATE on_call SET on_call = true;

-- 2. lock the on-call rows first, at READ COMMITTED
-- A
BEGIN;
SELECT doctor FROM on_call WHERE shift_id = 1201 AND on_call ORDER BY doctor FOR UPDATE;
-- B (waits)
\timing on
BEGIN;
SELECT doctor FROM on_call WHERE shift_id = 1201 AND on_call ORDER BY doctor FOR UPDATE;
-- A: two rows came back, so Okafor may go
UPDATE on_call SET on_call = false WHERE shift_id = 1201 AND doctor = 'Okafor';
COMMIT;
-- B: one row came back, so Lind must stay
ROLLBACK;
-- A
SELECT doctor, on_call FROM on_call WHERE shift_id = 1201 ORDER BY doctor;
""")

# ------------------------------------------------------------------ part 2 (the video "phantoms" sits here)
S1 = """Copy the fix of the doctors to room bookings, and it does nothing. The check finds no row, so `FOR UPDATE` locks no row, and a second booking gets in.

Room 4 has a row in the table `rooms`. Each booking is a row of `room_bookings`. Its column `during` is a `tstzrange`, a range of timestamps. The ranges are half-open: `[12:00,13:00)` includes 12:00 and stops before 13:00. The operator `&&` is true when two ranges overlap.

The app checks before it books:

```sql
BEGIN;
SELECT booking_id FROM room_bookings
WHERE room_id = 4 AND during && tstzrange('2026-12-01 12:00+00', '2026-12-01 13:00+00')
FOR UPDATE;                                    -- 0 rows: the room is free
INSERT INTO room_bookings (room_id, during, booked_by) VALUES (4, ..., 'settlement review');
COMMIT;
```

In the box, session A books 12:00 to 13:00 and session B books 12:30 to 13:30. On the test Mac, both checks printed `(0 rows)`, and B did not wait. Both inserts and both commits worked. Room 4 then had two bookings from 12:30 to 13:00.

A row lock is a mark on a row that exists. The check found no row, so it marked none. Neither session can see the insert of the other before that insert commits.

The second booking is a phantom: a row that matches the search of a query, but another transaction writes it after the query ran. Repeatable Read does not help. Its snapshot hides the other booking from your reads. It does not stop the other transaction from inserting it.

The same shape comes back each time that a rule says "no row like this exists yet":

- a user name or an email address that must be unique;
- one payout for each shop on each day;
- the refunds of a payment, which must not add up to more than the payment.

Each of them checks that a row is missing, and then inserts it. A row lock cannot hold a row that is missing. The next two parts give the clash a thing to hold.

Next action: run the box, and say if B waits before you run its check."""


def locks(empty):
    def draw(s, x, y):
        if empty:
            s.card(x + 10, y + 4, 300, 44, "No row at 12:00", "acc", sub="nothing to lock")
            s.card(x + 80, y + 96, 160, 44, "Session B", "sky", sub="inserts at once")
        else:
            s.card(x + 10, y + 4, 140, 44, "Okafor", "lilac", sub="locked by A")
            s.card(x + 170, y + 4, 140, 44, "Lind", "lilac", sub="locked by A")
            s.card(x + 80, y + 96, 160, 44, "Session B", "sky", sub="waits for A")
            s.line(x + 130, y + 92, x + 92, y + 56, "ln", True)
            s.line(x + 190, y + 92, x + 228, y + 56, "ln", True)
    return draw


L1 = ("Two versions of the same check with FOR UPDATE. For the doctors, the check finds the Okafor and Lind rows, A locks "
      "them, and session B waits for A. For room 4, the check finds no row at 12:00, so A locks nothing and B inserts at once.")
V1 = [("Doctors: the check finds 2 rows", locks(False)), ("Room 4: the check finds 0 rows", locks(True))]
FIG1 = figure(
    "FOR UPDATE locks what the check finds, and a free slot finds nothing",
    "What session A holds after its check, and what session B does next. A card is one row, or one session.",
    compare(L1, 150, *V1), compare(L1, 150, *V1, wide=False),
    "The two boxes of parts 1 and 2 on the test Mac: B waited for the doctors, and B never waited for room 4.")

TRY1 = box("postgresql", "psql, two sessions on database course", r"""
-- A: rooms and their bookings
CREATE TABLE rooms (room_id bigint PRIMARY KEY, name text NOT NULL);
INSERT INTO rooms VALUES (4, 'Ledger'), (7, 'Clearing');
CREATE TABLE room_bookings (booking_id bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    room_id bigint NOT NULL REFERENCES rooms, during tstzrange NOT NULL, booked_by text NOT NULL);
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, '[2026-12-01 09:00+00, 2026-12-01 10:00+00)', 'risk team');

-- A: is 12:00-13:00 free? Lock each booking in the way
BEGIN;
SELECT booking_id FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 12:00+00', '2026-12-01 13:00+00') FOR UPDATE;
-- B: is 12:30-13:30 free?
BEGIN;
SELECT booking_id FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 12:30+00', '2026-12-01 13:30+00') FOR UPDATE;
-- A: nothing in the way, so book
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 12:00+00', '2026-12-01 13:00+00'), 'settlement review');
-- B: nothing in the way, so book
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 12:30+00', '2026-12-01 13:30+00'), 'card ops');
-- A
COMMIT;
-- B
COMMIT;
SELECT booking_id, during, booked_by FROM room_bookings WHERE room_id = 4 ORDER BY lower(during);
""")

# ------------------------------------------------------------------ part 3
S2 = """Lock a row that always exists before you check, or write the rule as a constraint. Each gives the second booker a thing to wait for.

Room 4 has its own row in `rooms`. Each booking of room 4 locks that row first:

```sql
BEGIN;
SELECT name FROM rooms WHERE room_id = 4 FOR UPDATE;   -- the second booker waits here
SELECT count(*) FROM room_bookings WHERE room_id = 4 AND during && ...;
INSERT ...;
COMMIT;
```

On the test Mac, B waited at the lock until A committed. Then its count, a new statement with a new snapshot at Read Committed, returned 1, so B did not book. This method is called materializing the conflict: a clash over rows that do not exist becomes a lock on a row that does. A parent row is the usual choice. Lock the payment before you insert a refund, and the shop before a payout. The risk is one path in the code that forgets the lock.

A constraint has no such risk, because the database refuses each change that breaks it. For an exact match, use `UNIQUE`, for example `UNIQUE (merchant_id, payout_day)`. For ranges that must not overlap, PostgreSQL has the exclusion constraint:

```sql
ALTER TABLE room_bookings ADD CONSTRAINT no_double_booking
    EXCLUDE USING gist (room_id WITH =, during WITH &&);
```

It says that no two rows have the same `room_id` and an overlapping `during`. PostgreSQL checks it with a GiST index. The extension `btree_gist` puts the `=` on a number in that index, and the course database has it.

The check also sees rows that are not committed yet. In the box, B's insert of 15:30 to 16:30 waited for A's open insert of 15:00 to 16:00. When A committed, B failed with SQLSTATE 23P01, an exclusion violation. A back-to-back booking from 16:00, and the same hour in room 7, both worked.

PostgreSQL 18 also has a temporal key: `UNIQUE (room_id, during WITHOUT OVERLAPS)`. On the test Mac, it refused the same overlap with 23P01.

If the rule fits a constraint, make it one. The rules that do not fit add numbers across rows: a total, a count of doctors, a sum of refunds.

Next action: run block 1 of the box, and watch B wait for the row of room 4."""

def fig2(wide):
    return sequence(
        "Sequence: booker A inserts 15:00 to 16:00, and the entry is in the index but not committed. Booker B inserts "
        "15:30 to 16:30 and waits for A. A commits, and B's insert fails with 23P01.",
        [(("Booker A", "A"), "sky"), (("room_bookings", "bookings"), "lilac"), (("Booker B", "B"), "sky")],
        [("call", 0, 1, ("INSERT 15:00 to 16:00", "INSERT 15:00")), ("note", 1, ("entry not committed", "not committed"), "butter"),
         ("call", 2, 1, ("INSERT 15:30 to 16:30", "INSERT 15:30")), ("note", 1, ("B waits for A", "B waits"), "stone"),
         ("call", 0, 1, "COMMIT"), ("reply*", 1, 2, ("23P01: overlap", "23P01"))], wide=wide)

FIG2 = figure(
    "The second insert waits for the open booking, then fails with 23P01",
    "The statements of block 2 of the box, with the exclusion constraint in place, from the top to the bottom.",
    fig2(True), fig2(False),
    "Run of the box on the test Mac. If A rolls back in place of the commit, the constraint has no clash, and B's insert goes in.")

TRY2 = box("postgresql", "psql, two sessions on database course", r"""
-- 1. lock the row of the room first (READ COMMITTED)
-- A
DELETE FROM room_bookings WHERE booking_id = 3;
BEGIN;
SELECT name FROM rooms WHERE room_id = 4 FOR UPDATE;
-- B (waits)
\timing on
BEGIN;
SELECT name FROM rooms WHERE room_id = 4 FOR UPDATE;
-- A: free, so book
SELECT count(*) FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 14:00+00', '2026-12-01 15:00+00');
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 14:00+00', '2026-12-01 15:00+00'), 'audit');
COMMIT;
-- B: check again after the wait
SELECT count(*) FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 14:30+00', '2026-12-01 15:30+00');
ROLLBACK;

-- 2. let a constraint refuse the overlap, with no check at all
-- A
ALTER TABLE room_bookings ADD CONSTRAINT no_double_booking
    EXCLUDE USING gist (room_id WITH =, during WITH &&);
BEGIN;
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 15:00+00', '2026-12-01 16:00+00'), 'payroll');
-- B (waits)
BEGIN;
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 15:30+00', '2026-12-01 16:30+00'), 'fraud ops');
-- A
COMMIT;
-- B
\echo :SQLSTATE
ROLLBACK;
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 16:00+00', '2026-12-01 17:00+00'), 'fraud ops');
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (7, tstzrange('2026-12-01 15:30+00', '2026-12-01 16:30+00'), 'fraud ops');
""")

# ------------------------------------------------------------------ part 4
S3 = """A predicate lock locks a search condition, so it also covers rows that do not exist yet. MySQL comes near to it with next-key locks on an index.

A predicate is the `WHERE` part of a query, such as `room_id = 4 AND during && [12:00,13:00)`. While a transaction holds a predicate lock, each other transaction that inserts a matching row waits. A check of each write against each held condition is slow. So real databases lock a thing that is quick to check: a part of an index.

MySQL stores its tables with InnoDB. At its default level, Repeatable Read, a locking read puts a next-key lock on each index entry that it scans. The MySQL docs define it: a lock on the entry, plus a gap lock on the gap before the entry. A gap lock only stops inserts into its gap. An INSERT first asks for an insert intention lock on its gap.

In the box, A runs the room check with `FOR UPDATE` through the index `room_time (room_id, starts_at)`. Room 4 has bookings at 09:00 and 14:00. On the test Mac, the check returned `Empty set`. Still, `performance_schema.data_locks` showed next-key locks on the 09:00 and the 14:00 entries.

B's booking from 13:30 to 14:00 waited. After 5 seconds, it failed with error 1205, a lock wait timeout. That booking overlaps nothing that A asked about. It lands in the gap before 14:00, and A holds that gap.

So a next-key lock covers more than the condition. Bookings at 15:30 in room 4 and at 12:30 in room 7 land in other gaps, and both went in at once.

At Read Committed, the docs say that InnoDB takes no gap locks for searches and index scans. On the test Mac, the same check at Read Committed let B's 13:30 booking in at once. Then the phantom of part 2 comes back.

PostgreSQL has no gap locks. Its `FOR UPDATE` locks only the rows that it returns, at each level. PostgreSQL keeps predicate locks only at Serializable, and they never make a session wait. The next part shows them.

Next action: start MySQL with step 1 of the box, and open the three terminals."""

IDX = [("gap", "locked", "stone"), ("4, 09:00", "locked", "lilac"), ("gap", "13:30 waits", "acc"),
       ("4, 14:00", "locked", "lilac"), ("gap", "free, 15:30", "mint"), ("7, 10:00", "free", "lilac")]


def idx_wide():
    s = Svg(700, 116, "The index room_time in key order: a gap, the entry room 4 at 09:00, a gap, the entry room 4 at 14:00, "
                      "a gap, and the entry room 7 at 10:00. A's empty check locks the first four parts. B's booking at 13:30 "
                      "lands in the gap before 14:00 and waits. A booking at 15:30 lands in the next gap and goes in.")
    s.text(350, 18, "index room_time, in key order", "cap mute")
    x = 14
    for t, sub, hue in IDX:
        s.card(x, 34, 106, 48, t, hue, sub=sub)
        x += 106 + 6.4
    s.line(14, 90, 457, 90, "ln-b")
    s.text(235.5, 108, "next-key locks of A", "cap sm mute")
    return s.svg()


def idx_phone():
    s = Svg(340, 6 * 52 + 30, "The index room_time in key order, top to bottom. A's empty check locks a gap, the 09:00 entry, "
                              "the gap before 14:00 and the 14:00 entry. B's 13:30 booking waits in that gap. A 15:30 "
                              "booking goes in the next gap.")
    s.text(170, 16, "index room_time, in key order", "cap mute")
    for i, (t, sub, hue) in enumerate(IDX):
        y = 28 + i * 52
        s.card(44, y, 150, 44, t, hue)
        s.text(210, y + 27, sub, "cap", "start")
    return s.svg()

FIG3 = figure(
    "The empty check locks the 14:00 entry and the gap before it, where 13:30 lands",
    "The parts of the index `room_time` in key order, and what A's `FOR UPDATE` holds after it found no row.",
    idx_wide(), idx_phone(),
    "From `performance_schema.data_locks` on the test Mac, MySQL 8.4.13. By the definition of a next-key lock, A also holds the first gap. The box tests no insert there.")

TRY3 = box("sql", "mysql, three sessions on database course", r"""
-- A: is room 4 free from 12:00 to 13:00? (REPEATABLE READ, the default)
START TRANSACTION;
SELECT booking_id, starts_at, ends_at FROM room_bookings
WHERE room_id = 4 AND starts_at < '2026-12-01 13:00' AND ends_at > '2026-12-01 12:00'
FOR UPDATE;

-- B: a booking that overlaps nothing A asked about (waits)
SET innodb_lock_wait_timeout = 5;
START TRANSACTION;
INSERT INTO room_bookings (room_id, starts_at, ends_at, booked_by)
VALUES (4, '2026-12-01 13:30', '2026-12-01 14:00', 'payroll');

-- C: who holds what
SELECT index_name, lock_mode, lock_status, lock_data FROM performance_schema.data_locks
WHERE lock_type = 'RECORD' ORDER BY engine_transaction_id, index_name, lock_data;

-- B, after the timeout
INSERT INTO room_bookings (room_id, starts_at, ends_at, booked_by)
VALUES (4, '2026-12-01 15:30', '2026-12-01 16:00', 'payroll');
INSERT INTO room_bookings (room_id, starts_at, ends_at, booked_by)
VALUES (7, '2026-12-01 12:30', '2026-12-01 13:30', 'card ops');
ROLLBACK;
-- A
ROLLBACK;
""")

# ------------------------------------------------------------------ part 5
S4 = """Run the check and the insert at Serializable, and the database finds the clash. You pay with retries in PostgreSQL, and with waits and deadlocks in MySQL.

PostgreSQL Serializable is Serializable Snapshot Isolation (SSI). Each read leaves a SIREAD lock, a note of what the transaction read. The PostgreSQL docs say that these locks never block, and that a sequential scan takes one on the whole table. When a transaction writes under the note of another transaction, PostgreSQL records a dependency between them. At a dangerous pattern of dependencies, it aborts one transaction with SQLSTATE 40001.

In the box, both bookers count 0 and both insert. On the test Mac, A committed, and B's COMMIT failed with `could not serialize access due to read/write dependencies among transactions`. B's retry counted 1, so B did not book. The two doctors of part 1 also got 40001 at Serializable.

A second run gave a false alarm. A booked room 4, B booked room 7, and B still got 40001. `room_bookings` has no index on `room_id`, so each count read the whole table. The docs advise index scans, and `READ ONLY` for each transaction that only reads.

MySQL Serializable uses locks. The MySQL docs say that InnoDB turns each plain SELECT into `SELECT ... FOR SHARE` when autocommit is off. On the test Mac, the same race ran in MySQL. Both checks took shared locks on the same gap, and each INSERT waited for the other. InnoDB ended the deadlock. B failed with error 1213, SQLSTATE 40001, and A's insert went in after 2.20 seconds.

The full ladder of fixes:

| Fix | Works when | Price |
|---|---|---|
| `FOR UPDATE` on the rows read | the rows exist | waits |
| Lock a parent row | one row stands for the clash | each path must take it |
| `UNIQUE` or exclusion constraint | the rule is a key or "no overlap" | an index; handle 23505 or 23P01 |
| Serializable, PostgreSQL | any rule | retries and false alarms |
| Serializable, MySQL | any rule | waits and deadlocks |

Use a constraint when the rule fits one. Then lock a row that you can name. Keep Serializable for sums across rows that you cannot name, and give it a retry loop.

Next action: run the first line of the box to drop the constraint, and start the race."""


def ssi(mysql):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 130, 44, "A: INSERT", "sky", sub="after count 0")
        s.card(x + 180, y + 4, 130, 44, "B: INSERT", "sky", sub="after count 0")
        s.line(x + 75, y + 52, x + 75, y + 92, "ln", True)
        s.line(x + 245, y + 52, x + 245, y + 92, "ln", True)
        if mysql:
            s.line(x + 144, y + 18, x + 176, y + 18, "ln", True)
            s.line(x + 176, y + 36, x + 144, y + 36, "ln", True)
            s.card(x + 10, y + 96, 130, 44, "A: inserts", "mint", sub="after 2.20 s")
            s.card(x + 180, y + 96, 130, 44, "B: error 1213", "stone", sub="deadlock")
        else:
            s.card(x + 10, y + 96, 130, 44, "A: COMMIT", "mint", sub="works")
            s.card(x + 180, y + 96, 130, 44, "B: COMMIT", "acc", sub="fails, 40001")
    return draw


L4 = ("Two versions of the same race at Serializable. In PostgreSQL, A and B both insert without a wait; A's commit works and "
      "B's commit fails with 40001. In MySQL, each insert waits for the other; B fails with deadlock error 1213 and A's "
      "insert goes in after 2.20 seconds.")
V4 = [("PostgreSQL: SSI", ssi(False)), ("MySQL: shared locks", ssi(True))]
FIG4 = figure(
    "At Serializable, PostgreSQL lets both run and aborts one at commit, and MySQL makes them wait",
    "Two bookings of overlapping slots after each counted 0. An arrow between the two sessions is a wait.",
    compare(L4, 150, *V4), compare(L4, 150, *V4, wide=False),
    "Runs on the test Mac, PostgreSQL 18.6 and MySQL 8.4.13. In both databases one booking goes in and the program retries the other.")

TRY4 = box("postgresql", "psql, two sessions on database course", r"""
-- A
ALTER TABLE room_bookings DROP CONSTRAINT no_double_booking;
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 18:00+00', '2026-12-01 19:00+00');
-- B
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 18:30+00', '2026-12-01 19:30+00');
-- A: 0, so book
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 18:00+00', '2026-12-01 19:00+00'), 'audit');
-- B: 0, so book
INSERT INTO room_bookings (room_id, during, booked_by)
VALUES (4, tstzrange('2026-12-01 18:30+00', '2026-12-01 19:30+00'), 'card ops');
-- A
COMMIT;
-- B
COMMIT;
\echo :SQLSTATE
-- B retries from the start
BEGIN ISOLATION LEVEL SERIALIZABLE;
SELECT count(*) FROM room_bookings WHERE room_id = 4
  AND during && tstzrange('2026-12-01 18:30+00', '2026-12-01 19:30+00');
ROLLBACK;
-- A: drop the tables of this lesson
DROP TABLE room_bookings, rooms, on_call;
""")

# ------------------------------------------------------------------ quiz (the right choice is never the longest)
QUIZ = [
 {"q": "A rule says that at least one nurse stays on each ward. Two nurses of one ward sign out at the same moment. Each Repeatable Read transaction counts the nurses on the ward (2), then updates its own row. Why does PostgreSQL not stop it?",
  "options": ["It does: the second COMMIT fails with 40001",
              "The two transactions wrote different rows",
              "The count ran with no index, so PostgreSQL lost track of it",
              "Repeatable Read takes a new snapshot for each statement"],
  "answer": 1,
  "why": "Repeatable Read refuses a write only to a row that changed after the snapshot. Each transaction read both rows and wrote a different one, so no write clashes: write skew. On the test Mac, the doctors of part 1 got this result. A 40001 comes at Serializable, which also tracks the reads. A new snapshot for each statement is Read Committed."},
 {"q": "A sign-up page runs `SELECT 1 FROM users WHERE email = ? FOR UPDATE`, gets no row, and inserts the user, at Read Committed on PostgreSQL. `users.email` has no constraint. Two sign-ups with one email come at the same moment. What occurs, and what is the fix?",
  "options": ["The second SELECT waits for the first lock, so no fix is necessary",
              "Both insert; switch the check to Repeatable Read",
              "Both insert; add UNIQUE (email) and handle 23505",
              "The second insert fails with a deadlock, so retry it"],
  "answer": 2,
  "why": "`FOR UPDATE` locks the rows that the check returns, and it returned none, so nothing waits and both rows go in: a phantom. Repeatable Read hides the other insert from your reads and does not stop it. A unique constraint checks the index, also against a row that is not committed: the second insert waits, then fails with 23505."},
 {"q": "On MySQL 8.4 at Repeatable Read, session A runs the room check with `FOR UPDATE` through the index (room_id, starts_at) and finds nothing. The next booking of room 4 starts at 14:00. Session B inserts a booking of room 4 from 13:30 to 14:00. What occurs?",
  "options": ["It goes in, because it overlaps nothing that A asked about",
              "It waits: A holds the gap before the 14:00 entry",
              "It fails at once with a duplicate key error",
              "It waits only if B also runs at Repeatable Read"],
  "answer": 1,
  "why": "A's locking read put a next-key lock on each entry that it scanned, and that lock covers the gap before the entry. B's insert lands in the gap before 14:00, so it waits. On the test Mac it failed after 5 seconds with error 1205. The level of A decides: at Read Committed, A takes no gap locks and B goes in."},
 {"q": "On PostgreSQL, `room_bookings` has no index other than its primary key. Two Serializable transactions each count the bookings of their own room (4 and 7) in one slot, then insert one booking. One commit fails with 40001. Why?",
  "options": ["Each count read the whole table, so each insert clashes with a read",
              "Serializable in PostgreSQL takes shared locks, so the counts block each other",
              "Room 4 and room 7 share a page, and page locks block",
              "Two inserts into one table always clash at Serializable"],
  "answer": 0,
  "why": "With no index on `room_id`, each count is a sequential scan, and the docs say that it takes a SIREAD lock on the whole table. Each insert is a write under the note of the other transaction, so SSI aborts one. It is a false alarm, and the retry works. On the test Mac this run gave 40001. SIREAD locks never block. Shared locks that block are MySQL at Serializable."},
 {"q": "The lesson on lost updates gave fixes for a lost update. Which one also stops two doctors of one shift from going off call at the same moment?",
  "options": ["An atomic UPDATE: `SET on_call = false` in the database",
              "A version column on each row of a doctor, checked in the UPDATE",
              "The check of Repeatable Read in PostgreSQL",
              "`FOR UPDATE` on each on-call row of the shift"],
  "answer": 3,
  "from": "txn-02",
  "why": "The other three protect one row against two writers. Here each transaction writes its own row, so the version check on the Okafor row passes. A lock on each row that the decision reads makes the second transaction wait, and its next statement sees one doctor left. On the test Mac, block 2 of the first box returned Lind alone."},
]
for q in QUIZ:
    lens = [len(o) for o in q["options"]]
    assert lens[q["answer"]] < max(lens) or lens.count(max(lens)) > 1, q["q"][:40]

# ------------------------------------------------------------------ the record
L = {
 "id": "txn-03",
 "format": 2,
 "title": "Write skew and phantoms: when there is no row to lock",
 "minutes": 65,
 "goal": "By the end, you can show how two transactions break a rule that each one checked. You can also choose the fix: lock the rows that you read, lock a parent row, add a constraint, or run at Serializable and retry.",
 "before": [
  {"id": "txn-01", "idea": "At Repeatable Read, a transaction reads from one snapshot, and two transactions that write different rows both commit."},
  {"id": "txn-02", "idea": "`SELECT ... FOR UPDATE` locks the rows that it returns, and a second writer of those rows waits until the first one ends."}
 ],
 "warmup": {
  "q": "Room 4 is free from 12:00 to 13:00. Two people book it at the same moment on PostgreSQL. Each transaction first runs a `SELECT ... FOR UPDATE` for bookings of room 4 that overlap the hour. It finds none, and inserts. What occurs?",
  "options": ["The second SELECT waits for the first lock, then sees the booking",
              "Both inserts commit, and room 4 has two bookings",
              "The second INSERT fails with a serialization error",
              "The second INSERT waits, then fails with a duplicate key"],
  "answer": 1,
  "why": "On the test Mac, both checks printed `(0 rows)`, neither session waited, and both commits worked. `FOR UPDATE` locks the rows that a query returns, and this query returned none. Neither session sees the insert of the other before it commits. A constraint makes the second insert fail, and the table has none yet."
 },
 "sections": [
  {"h": "Two doctors check the rota, and both leave: write skew", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Explicit locking (row-level locks)", "url": PG + "explicit-locking.html", "kind": "docs"}],
   "try": {"title": "Empty the shift, then lock it", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              f"Open two terminals there, A and B, and run {PSQL} in each.",
              "In A, create the table. Run block 1 one statement at a time, in the terminal of each comment.",
              "Run block 2. Before A commits, guess which doctors B's locking SELECT returns."],
    "code": TRY0,
    "expect": "In block 1, both counts print 2, both UPDATEs print `UPDATE 1` at once, and both COMMITs work:\n\n```text\n doctor | on_call\n--------+---------\n Lind   | f\n Okafor | f\n(2 rows)\n```\n\nIn block 2, B's locking SELECT prints nothing until A commits. Then it returns one row:\n\n```text\n doctor\n--------\n Lind\n(1 row)\n\nTime: 3207.837 ms (00:03.208)\n```\n\nThe time is the time that you took before A's commit. The last SELECT shows Lind `t` and Okafor `f`. Keep the table for the last box."}},
  {"h": "The booking that does not exist yet: phantoms", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Range types", "url": PG + "rangetypes.html", "kind": "docs"}],
   "try": {"title": "Book room 4 two times", "minutes": 4,
    "steps": [f"Keep terminals A and B of the first box, with {PSQL} in each.",
              "In A, create the two tables and the first booking: the first four statements.",
              "Run the race one statement at a time. Guess the bookings of room 4 at the end."],
    "code": TRY1,
    "expect": "Both checks print `(0 rows)` at once, and B never waits. Both INSERTs print `INSERT 0 1`, and both COMMITs work:\n\n```text\n booking_id |                       during                        |     booked_by\n------------+-----------------------------------------------------+-------------------\n          1 | [\"2026-12-01 09:00:00+00\",\"2026-12-01 10:00:00+00\") | risk team\n          2 | [\"2026-12-01 12:00:00+00\",\"2026-12-01 13:00:00+00\") | settlement review\n          3 | [\"2026-12-01 12:30:00+00\",\"2026-12-01 13:30:00+00\") | card ops\n(3 rows)\n```\n\nBookings 2 and 3 overlap from 12:30 to 13:00. Keep the tables for the next box."}},
  {"h": "Give the clash a row to lock, or let a constraint decide", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Constraints (exclusion constraints)", "url": PG + "ddl-constraints.html", "kind": "docs"},
            {"title": "PostgreSQL 18: btree_gist", "url": PG + "btree-gist.html", "kind": "docs"}],
   "try": {"title": "Wait for the room, then let the database refuse", "minutes": 5,
    "steps": ["Keep the two terminals and the tables of the last box.",
              "Run block 1. B waits at the row of room 4. Guess B's count after A commits.",
              "Run block 2: the constraint, then two plain inserts. Guess when B's insert returns."],
    "code": TRY2,
    "expect": "In block 1, B's locking SELECT returns only after A commits, and B's count is then 1:\n\n```text\n count\n-------\n     1\n(1 row)\n```\n\nIn block 2, B's INSERT prints nothing while A's transaction is open. When A commits:\n\n```text\nTime: 2209.240 ms (00:02.209)\nERROR:  conflicting key value violates exclusion constraint \"no_double_booking\"\nDETAIL:  Key (room_id, during)=(4, [\"2026-12-01 15:30:00+00\",\"2026-12-01 16:30:00+00\")) conflicts with existing key (room_id, during)=(4, [\"2026-12-01 15:00:00+00\",\"2026-12-01 16:00:00+00\")).\n23P01\n```\n\nThe last two INSERTs print `INSERT 0 1`: 16:00 starts when the payroll booking ends, and room 7 is a different room. Your times can be different. Keep the tables for the last box."}},
  {"h": "Lock the search itself: predicate locks and MySQL next-key locks", "body": S3, "figure": FIG3,
   "refs": [{"title": "MySQL 8.4: InnoDB locking", "url": MY + "innodb-locking.html", "kind": "docs"}],
   "try": {"title": "Watch InnoDB lock a gap", "minutes": 6,
    "steps": ["From the `labs` folder, start MySQL 8.4: `docker compose -f env/mysql.yml up -d --wait`.",
              "Open three terminals, A, B and C, and run `docker compose -f env/mysql.yml exec db mysql course` in each.",
              "Run A's check, then B's insert. While B waits, list the locks in C.",
              "After B's timeout, run B's two inserts. Then stop MySQL: `docker compose -f env/mysql.yml down -v`."],
    "code": TRY3,
    "expect": "A's check prints `Empty set`, and C shows that A holds locks all the same:\n\n```text\n+------------+------------------------+-------------+--------------------+\n| index_name | lock_mode              | lock_status | lock_data          |\n+------------+------------------------+-------------+--------------------+\n| PRIMARY    | X,REC_NOT_GAP          | GRANTED     | 1                  |\n| room_time  | X                      | GRANTED     | 4, 0x99BB829000, 1 |\n| room_time  | X                      | GRANTED     | 4, 0x99BB82E000, 2 |\n| room_time  | X,GAP,INSERT_INTENTION | WAITING     | 4, 0x99BB82E000, 2 |\n+------------+------------------------+-------------+--------------------+\n```\n\n`X` on an index entry is a next-key lock, and `X,REC_NOT_GAP` locks the row only. `lock_data` is the index key: room 4, the start time in the binary DATETIME form of MySQL, and the booking id. After 5 seconds, B gets error 1205, `Lock wait timeout exceeded; try restarting transaction`. The bookings at 15:30 in room 4 and at 12:30 in room 7 each print `Query OK, 1 row affected` at once."}},
  {"h": "Serializable finds the clash for you, and you pay in retries", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Transaction isolation (Serializable)", "url": PG + "transaction-iso.html", "kind": "docs"},
            {"title": "MySQL 8.4: Transaction isolation levels", "url": MY + "innodb-transaction-isolation-levels.html", "kind": "docs"}],
   "try": {"title": "Book two times at Serializable", "minutes": 5,
    "steps": ["Keep the two psql terminals and the tables of the earlier boxes.",
              "In A, drop the constraint. Run the race at Serializable, with a plain count as the check.",
              "Guess which COMMIT fails. Then run B's retry and read its count."],
    "code": TRY4,
    "expect": "Up to A's COMMIT, all looks like the double booking: both counts are 0, and both INSERTs work. Then B's COMMIT fails:\n\n```text\nERROR:  could not serialize access due to read/write dependencies among transactions\nDETAIL:  Reason code: Canceled on identification as a pivot, during commit attempt.\nHINT:  The transaction might succeed if retried.\n40001\n```\n\nThe failed COMMIT rolls back B's insert. B's retry counts 1, the audit booking, so B does not book. No session waited at any point. The last statement drops the tables of this lesson."}}
 ],
 "analogy": "Picture the paper booking sheet of a meeting room at the front desk. To be safe, each colleague puts a hand on each line in the way while she decides. The 12:00 line is empty, so there is nothing to hold, and two colleagues write two lines. The fix is the one pen of the sheet. Only the person with the pen writes, so the second person waits and then sees the first line.\n\nThat pen is the lock on the row of room 4. The picture breaks at Serializable in PostgreSQL: nobody waits for the pen, and the database tears up one of the two lines at the end.",
 "in_your_world": "You meet phantoms in each \"check, then insert\" path. Examples are a sign-up with a unique email, one payout for each shop on each day, and a calendar booking. Search your code for a SELECT that checks that a row is missing before an INSERT. If the rule is a key, add the constraint and turn 23505 into \"already done\". Write skew hides in rules over a total: a credit limit over several cards, or stock over several warehouses.",
 "mistake": "The usual mistake is to add `FOR UPDATE` to a check that looks for a missing row, and to call the race fixed. On PostgreSQL, the check returns no row, so it locks nothing, and a test with one user passes. On MySQL at Repeatable Read, the same code can block, so the bug shows only after a move to PostgreSQL or to Read Committed. Use a constraint, or lock a parent row before the check.",
 "worked": {
  "title": "Refunds that never add up to more than the payment",
  "steps": [
   {"say": "The rule: the refunds of a payment must not add up to more than the payment. No CHECK can express a sum over rows. In the course database, payment 5 is 48000 and has refunds of 12000 and 6000, so 30000 is left. Two support staff refund 25000 each at the same moment, at Read Committed.", "lang": "sql",
    "code": "-- 1. the racy version, run by two sessions at the same moment\nBEGIN;\nSELECT p.amount_minor - coalesce(sum(r.amount_minor), 0) AS refundable\nFROM payments p LEFT JOIN refunds r ON r.payment_id = p.payment_id\nWHERE p.payment_id = 5 GROUP BY p.amount_minor;   -- 30000 in both sessions: 25000 fits\nINSERT INTO refunds (payment_id, amount_minor, reason, created_at)\nVALUES (5, 25000, 'customer_request', now());\nCOMMIT;                                            -- both commit: 68000 refunded on 48000"},
   {"say": "Each refund is a new row, so the check is about a row that does not exist yet: a phantom. Lock the parent row, which always exists. On the test Mac, the second session waited at the lock. Its sum, a new statement, then saw 43000, so only 5000 was left.", "lang": "sql",
    "code": "-- 2. one refund of a payment at a time: lock the payment first\nBEGIN;\nSELECT amount_minor FROM payments WHERE payment_id = 5 FOR UPDATE;   -- the second session waits here\nSELECT coalesce(sum(amount_minor), 0) FROM refunds WHERE payment_id = 5;\n-- first session: 18000, so it inserts 25000; second session: 43000, so it refuses\nCOMMIT;"},
   {"say": "The other correct version takes no lock. Run the same reads and the insert at Serializable, and retry the full transaction on 40001. The lock suits a busy payment and needs no retry. Serializable needs no row to lock, and it pays with a retry now and then.", "lang": "text",
    "code": "lock the parent row        Serializable and retry\nsecond refund waits        second refund runs, fails at COMMIT (40001)\nno retry loop              retry loop around the full transaction\neach path must lock        each path must run at Serializable"}
  ]
 },
 "lab": {
  "title": "Keep a doctor on call and a room booked one time",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/txn/l03/off_call.sql", f"{lab}/main/resources/sfz/txn/l03/book_room.sql",
            f"{lab}/main/resources/sfz/txn/l03/no_overlap.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.txn.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18. On the test Mac, 4 of the 12 tests failed.",
   "Fix `off_call.sql`: lock the rows that the rule reads before the UPDATE decides. Doctors of shift 1202 must not wait.",
   "Fix `book_room.sql`: make two bookings of one room meet on a row that exists. Room 7 must not wait.",
   "Replace the placeholder of `no_overlap.sql` with a constraint that refuses overlapping bookings of one room.",
   "Run the tests until all 12 pass. Read the log of a failed test: it lists each statement of each session."
  ],
  "hints": [
   "For `off_call.sql`, start with a plain `BEGIN;` and add `SELECT c.doctor FROM on_call c, off_call_request r WHERE c.shift_id = r.shift_id AND c.on_call FOR UPDATE OF c;`.",
   "For `book_room.sql`, lock the room: `SELECT m.room_id FROM rooms m, booking_request r WHERE m.room_id = r.room_id FOR UPDATE OF m;`. On the test Mac, `SERIALIZABLE` as the only change in the first two files also passed their tests: the tests retry a 40001.",
   "For `no_overlap.sql`: `ALTER TABLE room_bookings ADD CONSTRAINT room_bookings_no_overlap EXCLUDE USING gist (room_id WITH =, during WITH &&);`."
  ],
  "done_when": "All 12 tests in `PhantomsTest` pass."
 },
 "drill": {
  "title": "The ladder of fixes, from memory",
  "minutes": 5,
  "prompt": "Close the lesson, and write the SQL of a fix for each rule. Rule 1: one payout for each shop on each day, in `payouts (merchant_id, payout_date)`. Rule 2: no two bookings of a room overlap. Rule 3: each shift keeps one doctor on call.\n\nRule 4: the refunds of a shop today stay under 10000 in total. Then say why `FOR UPDATE` on the check of rule 2 is not enough on PostgreSQL.",
  "answer": {"lang": "sql", "src": "-- 1. a key: a constraint refuses the second payout (23505)\nALTER TABLE payouts ADD CONSTRAINT one_payout_per_day UNIQUE (merchant_id, payout_date);\n\n-- 2. no overlap: an exclusion constraint (23P01); btree_gist puts \"=\" on bigint in the index\nALTER TABLE room_bookings ADD CONSTRAINT no_double_booking\n    EXCLUDE USING gist (room_id WITH =, during WITH &&);\n--    PostgreSQL 18: UNIQUE (room_id, during WITHOUT OVERLAPS)\n\n-- 3. the rows exist: lock them before the count (Read Committed)\nSELECT doctor FROM on_call WHERE shift_id = :shift AND on_call FOR UPDATE;\n\n-- 4. a sum over rows that do not exist yet: lock the parent row first,\n--    or run at SERIALIZABLE and retry the full transaction on 40001\nSELECT 1 FROM merchants WHERE merchant_id = :merchant FOR UPDATE;\n\n-- Why not FOR UPDATE in (2): it locks the rows that the check returns. A free\n-- slot returns none, so it locks none, and a second insert does not wait.\n"}
 },
 "recap": [
  "Write skew: two transactions check a rule over the same rows, each writes a different row, and together they break the rule with no error.",
  "A phantom is a row that matches a search, but another transaction inserts it after the search ran, so `FOR UPDATE` on that search locks nothing.",
  "Lock a parent row that always exists, or write the rule as a constraint, which refuses the second row with 23505 or 23P01.",
  "MySQL at Repeatable Read locks index gaps with next-key locks, which also block harmless inserts, and at Read Committed it takes no gap locks.",
  "Serializable catches each of these races: PostgreSQL aborts one transaction with 40001, sometimes as a false alarm, and MySQL waits and breaks deadlocks with 1213."
 ],
 "quiz": QUIZ,
 "terms": [
  {"term": "Write skew", "plain": "Two transactions check a rule over the same rows, each writes a different row, and together they break the rule."},
  {"term": "Phantom", "plain": "A row that matches a search because another transaction inserted it after the search ran."},
  {"term": "Materializing the conflict", "plain": "Giving a clash over missing rows a real row to lock, such as the parent row."},
  {"term": "Exclusion constraint", "plain": "A wider UNIQUE in PostgreSQL: no two rows make each listed comparison true, for example one room and overlapping times."},
  {"term": "Predicate lock", "plain": "A lock on a search condition. It covers each row that matches, also rows that do not exist yet."},
  {"term": "Next-key lock", "plain": "An InnoDB lock on an index entry plus the gap before it. It stops inserts into that gap."},
  {"term": "SIREAD lock", "plain": "A note in PostgreSQL that a Serializable transaction read a row, a page or a table. It never blocks."}
 ],
 "explain_back": {
  "prompt": "A friend added `FOR UPDATE` to the query \"was this shop paid today?\". The friend says that two copies of the program can no longer pay one shop two times. Explain when that is wrong on PostgreSQL, why it can look right on MySQL, and what you do in place of it.",
  "answer": "On PostgreSQL, `FOR UPDATE` locks the rows that the query returns. If the shop has no payout today, the query returns nothing and locks nothing. The second copy also finds nothing and does not wait, so both insert a payout: a phantom. On MySQL at Repeatable Read, the same query takes next-key locks on the part of the index that it scans, so the second insert can wait, and the code looks fixed. It stops at Read Committed, and it also blocks harmless inserts in the same gap. The rule is an exact match, so I add `UNIQUE (merchant_id, payout_date)`. The second insert then waits for the first transaction and fails with 23505, which the code treats as \"already paid\"."
 },
 "deeper": {
  "minutes": 8,
  "body": "SIREAD locks change their size. The PostgreSQL docs say that many locks on rows can become fewer locks on pages, to save memory. A lock on a page can also become a lock on the table. Then more transactions fail with 40001. The settings `max_pred_locks_per_transaction`, `max_pred_locks_per_relation` and `max_pred_locks_per_page` set the limits.\n\nInnoDB locks less on a unique search. Take a locking read with a unique index and a unique search condition. The MySQL docs say that it locks only the entry that it finds, not the gap. A range search locks the range that it scanned, with its gaps.\n\nA table of slots is the last choice to materialize a conflict with no parent row: one row for each room and each 15 minutes. Create the rows ahead of time, and lock them in the order of their start time, so that two bookings over several slots cannot deadlock."
 },
 "sources": [
  {"title": "PostgreSQL 18: Transaction isolation", "url": PG + "transaction-iso.html"},
  {"title": "PostgreSQL 18: Constraints (exclusion constraints)", "url": PG + "ddl-constraints.html"},
  {"title": "PostgreSQL 18: Explicit locking", "url": PG + "explicit-locking.html"},
  {"title": "MySQL 8.4: InnoDB locking", "url": MY + "innodb-locking.html"},
  {"title": "MySQL 8.4: Transaction isolation levels", "url": MY + "innodb-transaction-isolation-levels.html"}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/txn03_stage.py)
from txn03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/txn-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
