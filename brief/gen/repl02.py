"""Lesson repl-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/repl02.py

The running example: the payments and refunds of the course database. Part 1 uses the lab simulator
(labs/sim/src/main/kotlin/sfz/repl/l02, demo LogsDemo, a virtual clock). Parts 2 to 5 use real servers: MySQL 8.4
(env/mysql.yml) and PostgreSQL 18 (env/postgres.yml, database "course"). Each number comes from a run on the test
Mac or from a source that the text names: see brief/retrofit/repl-02.md.
"""
import json, pathlib, sys, textwrap
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()


def demo(args=None):
    a = f" -Pargs='{args}'" if args else ""
    return f"./gradlew :sim:demo -Pmain=sfz.repl.l02.demo.LogsDemoKt{a} -q"


def block(path, start, end):
    return textwrap.dedent("\n".join(read(path).splitlines()[start - 1:end])) + "\n"


def code(lang, title, src):
    return {"lang": lang, "title": title, "src": textwrap.dedent(src).strip() + "\n"}


DEMO = f"{lab}/demo/kotlin/sfz/repl/l02/demo/LogsDemo.kt"
SOLUTION = f"{lab}/solution/kotlin/sfz/repl/l02/ReplicationLog.kt"
PG = "https://www.postgresql.org/docs/18/"
MYSQL = "https://dev.mysql.com/doc/refman/8.4/en/"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"

# ------------------------------------------------------------------ part 1 (the video "replication-logs" sits here)
S0 = """Do not ship the statement. A follower that runs the SQL again runs it later, with its own clock, its own random numbers and its own row order.

The simplest log holds the statement itself. `UPDATE payments SET status = 'paid_out' WHERE batch_id = 42` is 59 bytes, also when it changes 80,000 rows, and a person can read it. Each follower runs the same text.

The demo of the box runs five statements on a leader. Three insert a payment with `md5(random()::text)` and `now()`. Statement 4 is `UPDATE payments SET fee = fee + 30 WHERE merchant = 'm1'`. Statement 5 deletes one payment of merchant `m2` with `LIMIT 1`. Follower S runs each statement 350 ms after the leader. Then the tail of the log arrives a second time, as it can after a reconnect.

On the test Mac, both rows of the statement copy differed from the leader:

- `created_at` was 1000360 in place of 1000010: 350 ms later, from the clock of the follower.
- `ref` was `d850e0b3` in place of `23c52a1a`: the random number of the follower.
- `fee` was 60 in place of 30, because `fee + 30` arrived two times and ran two times.

Other statements drift in quieter ways. `DELETE ... LIMIT 100` deletes the first 100 rows that the follower meets, and a follower loaded from a copy stores its rows in another order. Two inserts that commit in the other order get swapped ids. A trigger that calls `now()` runs again on each follower. The lab tests show each case.

The leader can write its own values into the statement. In the second run of the box, `ref` and `created_at` matched the leader. The fee was still 60: a pinned value does not make `fee + 30` safe to apply two times.

The fix is to log what the statement did. The row log of the demo says `update id=1 -> ... fee=30`. Statement 4 became two row entries, one for each row it changed, and the row copy equalled the leader after the second delivery too.

Next action: run the box, and predict which difference stays in the second run."""

def fig0(wide):
    return sequence(
        "Sequence with two parties: the leader runs an INSERT with now() and stores created_at 1000010, and sends the "
        "statement to follower S, which runs it 350 ms later and stores 1000360. The leader sends fee = fee + 30, and the "
        "tail of the log arrives again, so S runs it two times and stores fee 60.",
        [("Leader", "lilac"), (("Follower S", "S"), "lilac")],
        [("note", 0, ("created_at 1000010", "1000010"), "lilac", ("fee 30", "fee 30")),
         ("call", 0, 1, ("INSERT ... now()", "INSERT, now()")), ("note", 1, ("created_at 1000360", "1000360"), "stone"),
         ("call", 0, 1, "fee = fee + 30"), ("call", 0, 1, ("fee = fee + 30, again", "again")),
         ("note", 1, "fee 60", "acc")], wide=wide)

FIG0 = figure(
    "The follower reruns the SQL, gets new values",
    "The statement log of the demo, from the top to the bottom, for payment 1.",
    fig0(True), fig0(False),
    "`LogsDemo` on the test Mac, a virtual clock: the same output in 3 runs. The row copy keeps 1000010 and fee 30.")

# ------------------------------------------------------------------ part 2
S1 = """Let MySQL log rows. MySQL 8.4 logs rows by default, flags a statement that can drift as unsafe, and deprecates the setting that chooses the format.

The binary log of MySQL is its replication log, kept next to the log of its storage engine. It has three formats:

| Format | An entry holds | An unsafe statement |
|---|---|---|
| `STATEMENT` | the SQL text | logged as text, with a note |
| `ROW` | the changed rows | no such case |
| `MIXED` | the SQL text, or rows when the statement is unsafe | logged as rows |

The box runs four changes on MySQL 8.4.13. On the test Mac:

1. `@@binlog_format` was `ROW`. The INSERT of three rows became one `Write_rows` event in `SHOW BINLOG EVENTS`.
2. `SET SESSION binlog_format = 'STATEMENT'` gave warning 1287: `'@@binlog_format' is deprecated and will be removed in a future release.`
3. `DELETE ... LIMIT 1` was logged as its text, with note 1592: the statement "is unsafe because it uses a LIMIT clause".
4. An INSERT with `SYSDATE(6)` got note 1592 too: "a system function that may return a different value on the replica".
5. In `MIXED`, the same DELETE gave no note, and the log has a `Delete_rows` event for it.

Look at the INSERT in statement format. Before its text, the log has an event `INSERT_ID=4`. MySQL writes the new id of the leader into the log, so the replica does not choose its own id. That is the pin of part 1, done by the server for one value.

The notes are notes, not errors. The statement ran and was logged. A team that sets `STATEMENT` to save log space gets drift with no error, and a note in a session that nobody reads.

Next action: run the box, and find the `INSERT_ID` event."""

TRY1 = code("sql", "mysql as root", """
SELECT @@version, @@binlog_format;
CREATE TABLE payments (id int PRIMARY KEY AUTO_INCREMENT, merchant varchar(8), fee int, created_at datetime(6));
INSERT INTO payments (merchant, fee, created_at) VALUES ('m1', 0, NOW(6)), ('m2', 0, NOW(6)), ('m2', 0, NOW(6));
SET SESSION binlog_format = 'STATEMENT';
SHOW WARNINGS;
DELETE FROM payments WHERE merchant = 'm2' LIMIT 1;
SHOW WARNINGS;
INSERT INTO payments (merchant, fee, created_at) VALUES ('m1', 0, SYSDATE(6));
SHOW WARNINGS;
SET SESSION binlog_format = 'MIXED';
DELETE FROM payments WHERE merchant = 'm2' LIMIT 1;
SHOW WARNINGS;
SHOW BINARY LOG STATUS;
""")

# ------------------------------------------------------------------ part 3
S2 = """Ship the WAL, and the standby copies the bytes of the leader. PostgreSQL does this: a WAL record says which bytes changed on which page, not which SQL ran.

The write-ahead log is the log that PostgreSQL writes before it changes a data file, so that a crash loses no committed change. The lesson on write-ahead logging builds it. A standby is a server whose recovery never ends. It receives the WAL of the primary and replays it on a copy of the data files.

The box inserts one refund and decodes its WAL with `pg_waldump`. On the test Mac, PostgreSQL 18, the INSERT wrote four records:

1. `Heap INSERT off: 8`, on block 0 of the file `17475`: the new row in the table `refunds`.
2. `Btree INSERT_LEAF off: 8`, on the file `17487`: the key in the index `refunds_pkey`.
3. `Heap LOCK ... KEYSHR_LOCK`, on the file `17439`: a share lock on payment 3. The foreign key locks the payment row, so nobody deletes it before the refund commits.
4. `Transaction COMMIT 2026-12-20 14:52:17.400018 UTC`.

The record has no `now()` to compute and no id to choose. The leader did that work, and the standby writes the same bytes into the same pages, also the index pages. Nothing can drift.

The price is the language. A record names files, blocks and offsets of one storage format. The PostgreSQL docs say that log shipping between different major releases "is not possible". So a PostgreSQL 17 standby cannot follow an 18 primary, and you cannot upgrade the standby first. The WAL also holds each database of the server, each index page and each page that VACUUM touched. You cannot ship one table, and no other program can read it.

So physical replication is the right log for an exact copy that is ready to take over, as in the lesson on one leader. For each other use, it is the wrong one.

Next action: run the box, and match each `rel` number to a file number of the last query."""

def wal(wide):
    W = 700 if wide else 340
    s = Svg(W, 330 if wide else 330, "One WAL record of the refund INSERT in six parts: rmgr Heap, the part of PostgreSQL that "
                                     "wrote it; tx 857, the transaction; lsn 0/02225658, the log position; INSERT off 8, what "
                                     "changed; rel 1663/16492/17475, the file of the table refunds; blk 0, the page.")
    rows = [("Heap", "stone", "who wrote it", "the heap manager"),
            ("tx 857", "stone", "transaction", "commits in record 4"),
            ("0/02225658", "stone", "log position", "the LSN of the record"),
            ("INSERT off: 8", "lilac", "what changed", "tuple 8 of the page"),
            ("1663/16492/17475", "acc", "which file", "the table refunds"),
            ("blk 0", "lilac", "which page", "block 0, 8 KB")]
    cw, cx, lx = (230, 156, 416) if wide else (178, 29, 219)
    for i, (t, hue, a, b) in enumerate(rows):
        y = 8 + i * 53
        s.card(cx, y, cw, 42, t, hue, "code")
        if wide:
            s.text(lx, y + 18, a, "lbl", "start")
            s.text(lx, y + 35, b, "cap sm mute", "start")
        else:
            s.text(lx, y + 26, a, "lbl", "start")
    return s.svg()

FIG2 = figure(
    "A WAL record names a file and a page, not a row",
    "The first record of the refund INSERT, as `pg_waldump` printed it, cut into its parts.",
    wal(True), wal(False),
    "`pg_waldump` on PostgreSQL 18 on the test Mac. `rel` is tablespace, database and file; the box shows the full line.")

TRY2 = code("postgresql", "psql on database course", r"""
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
VALUES (3, 700, 'customer_request', now());
SELECT pg_current_wal_lsn() AS before \gset
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
VALUES (3, 750, 'customer_request', now()) RETURNING refund_id;
SELECT pg_current_wal_lsn() AS after \gset
\echo :before :after
SELECT pg_relation_filenode('refunds') AS refunds,
       pg_relation_filenode('refunds_pkey') AS refunds_pkey,
       pg_relation_filenode('payments') AS payments,
       (SELECT oid FROM pg_database WHERE datname = 'course') AS course;
""")

# ------------------------------------------------------------------ part 4
S3 = """Ship rows. A logical log says which row now holds which values, so a follower computes nothing, and an entry that arrives two times does no harm.

Each entry describes one row. An insert carries each column. An update carries the key and the new values. A delete carries the key. A commit closes each transaction.

PostgreSQL has no second log for this. With `wal_level = logical`, logical decoding reads the WAL and turns it into row changes through an output plugin. `pgoutput` feeds the built-in logical replication, and `test_decoding` prints text. The box creates a slot with `test_decoding` and runs three changes. On the test Mac, the UPDATE `SET amount_minor = amount_minor + 50` came out as this entry:

```text
table public.refunds: UPDATE: refund_id[bigint]:9 payment_id[bigint]:4 amount_minor[bigint]:350 reason[text]:'duplicate' created_at[timestamp with time zone]:'2026-12-20 14:52:33.549869+00'
```

The `+ 50` is gone. The entry says 350, and 350 applied two times is still 350. An operation with the same result after one run and after two runs is idempotent. The MongoDB docs say the same of its log, the oplog: "Each operation in the oplog is idempotent." They add that the oplog splits a multi-update into one operation for each document.

A row entry names no page, so it does not tie the follower to one storage format. The follower can run a newer major version or another database, and it can take some tables only. That gives an upgrade with a short switch, and change data capture: other systems read the same stream of row changes.

Rows cost more in other places. One UPDATE of 80,000 rows is 80,000 entries. The PostgreSQL 18 docs list what logical replication does not carry. "The database schema and DDL commands are not replicated", and "Sequence data is not replicated." The lesson on PostgreSQL replication shows what that means at a switch.

Next action: run the box, and predict the value of `amount_minor` in the UPDATE entry."""

def applied(row):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 44, "amount_minor: 350" if row else "amount_minor + 50",
               "acc" if row else "lilac", "code", sub="row entry" if row else "statement entry")
        s.line(x + 160, y + 52, x + 160, y + 92, "ln", True)
        s.text(x + 172, y + 77, "applied two times", "cap", "start")
        s.card(x + 90, y + 98, 140, 40, "350" if row else "400", "stone" if row else "stone", "lbl",
               sub="as on the leader" if row else "50 too much")
    return draw

L3 = ("Two versions of one UPDATE of a refund of 300. The statement entry amount_minor + 50, applied two times, gives 400. "
      "The row entry amount_minor: 350, applied two times, gives 350, as on the leader.")
V3 = [("Statement log", applied(False)), ("Row log", applied(True))]
FIG3 = figure(
    "A row entry applied two times still says 350",
    "One UPDATE of a refund of 300 that arrives two times at a follower. A card is one log entry or one result.",
    compare(L3, 142, *V3), compare(L3, 142, *V3, wide=False),
    "The row entry is the `test_decoding` output of the box on PostgreSQL 18 on the test Mac.")

TRY3 = code("postgresql", "psql on database course", """
SHOW wal_level;
SELECT slot_name FROM pg_create_logical_replication_slot('peek', 'test_decoding');
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
VALUES (4, 300, 'duplicate', now()) RETURNING refund_id;
UPDATE refunds SET amount_minor = amount_minor + 50 WHERE payment_id = 4;
DELETE FROM refunds WHERE payment_id = 3 AND amount_minor = 750;
SELECT xid, data FROM pg_logical_slot_get_changes('peek', NULL, NULL);
SELECT pg_drop_replication_slot('peek');
""")

# ------------------------------------------------------------------ part 5
S4 = """Build the log yourself with a trigger when the log of the database does not give the shape you need. Each change then writes a second row, inside the same transaction.

A trigger runs on each insert, update and delete of a table. Here it writes a change row into a log table, with the row as JSON from `to_jsonb(NEW)`. A separate program reads the log table in order, sends the changes on and deletes what it sent. That is a logical log, written by hand: you choose the tables, the shape and the target.

The cost lands in the transaction of each change. The box inserts 20,000 refunds with the trigger on, then 20,000 with it off. On the test Mac, PostgreSQL 18, three runs:

| 20,000 inserts | Time |
|---|---|
| with the trigger | 176 to 182 ms |
| with no trigger | 67 to 69 ms |

That is about 2.6 times as long. The times change with the load of the computer, but each extra millisecond is inside the transaction that inserts.

A trigger also misses what nobody wrote it for. A new table has no trigger. A change of the columns of a table is not a row change. `TRUNCATE` does not fire a row trigger.

The idea lives on in two places. An audit table keeps the log table as the product. The transactional outbox writes an event row in the same transaction as the data, and a separate program sends it to a broker. The lesson on dual writes and change data capture builds on it.

Each log of this lesson has one limit in common: a follower applies it later than the leader wrote it. The lesson on lag shows what that delay does to a reader.

Next action: run the box, and write your guess for the time with the trigger first."""

def trig(on):
    def draw(s, x, y):
        s.card(x + 10, y + 4, 124, 42, "INSERT", "sky", sub="180 ms" if on else "68 ms")
        s.line(x + 72, y + 50, x + 72, y + 78, "ln", True)
        s.card(x + 10, y + 84, 124, 42, "refunds", "lilac")
        s.card(x + 162, y + 84, 156, 42, "refunds_changes", "acc" if on else "stone",
               sub="row as JSON" if on else "not written")
        if on:
            s.line(x + 138, y + 105, x + 154, y + 105, "ln", True)
    return draw

L4 = ("Two versions of 20,000 inserts. With no trigger, the INSERT writes only refunds, in 68 ms. With the trigger, each "
      "row in refunds also writes a row in refunds_changes, in the same transaction, in 180 ms.")
V4 = [("No trigger", trig(False)), ("With the trigger", trig(True))]

def trig_cmp(wide):
    s = compare(L4, 132, *V4, wide=wide)
    return s

FIG4 = figure(
    "With the trigger, each insert writes two rows",
    "20,000 refund inserts in two versions. The time is the middle run of three.",
    trig_cmp(True), trig_cmp(False),
    "`\\timing` in psql on PostgreSQL 18 on the test Mac: 176 to 182 ms with the trigger, 67 to 69 ms with none.")

CAPTURE = code("postgresql", "capture.sql", r"""
CREATE TABLE refunds_changes (
    change_id  bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    op         text NOT NULL,
    refund_id  bigint NOT NULL,
    row_data   jsonb,
    changed_at timestamptz NOT NULL DEFAULT clock_timestamp()
);

CREATE FUNCTION log_refund_change() RETURNS trigger LANGUAGE plpgsql AS $$
BEGIN
    IF TG_OP = 'DELETE' THEN
        INSERT INTO refunds_changes (op, refund_id) VALUES (TG_OP, OLD.refund_id);
        RETURN OLD;
    END IF;
    INSERT INTO refunds_changes (op, refund_id, row_data) VALUES (TG_OP, NEW.refund_id, to_jsonb(NEW));
    RETURN NEW;
END $$;

CREATE TRIGGER refunds_capture AFTER INSERT OR UPDATE OR DELETE ON refunds
    FOR EACH ROW EXECUTE FUNCTION log_refund_change();

INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
VALUES (5, 420, 'fraud', now()) RETURNING refund_id \gset
UPDATE refunds SET amount_minor = 400 WHERE refund_id = :refund_id;
DELETE FROM refunds WHERE refund_id = :refund_id;
SELECT change_id, op, refund_id, row_data FROM refunds_changes ORDER BY change_id;

\timing on
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
SELECT 6, 100, 'customer_request', now() FROM generate_series(1, 20000);
ALTER TABLE refunds DISABLE TRIGGER refunds_capture;
INSERT INTO refunds (payment_id, amount_minor, reason, created_at)
SELECT 6, 100, 'customer_request', now() FROM generate_series(1, 20000);
\timing off

DROP TRIGGER refunds_capture ON refunds;
DROP FUNCTION log_refund_change();
DROP TABLE refunds_changes;
DELETE FROM refunds WHERE payment_id = 6;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "repl-02",
 "format": 2,
 "title": "Replication logs: statements, WAL and logical rows",
 "minutes": 65,
 "goal": "By the end, you can say what a statement, a WAL record and a row entry each hold, and choose a safe log.",
 "before": [
  {"id": "repl-01", "idea": "One leader appends each change to a numbered log, and each follower applies the entries in position order."},
  {"id": "store-06", "idea": "PostgreSQL writes each change to the write-ahead log before it changes a data page, and replays the log after a crash."}
 ],
 "warmup": {
  "q": "A follower runs each SQL statement of the leader again, 350 ms later. The tail of the log arrives two times. Which statement leaves the follower equal to the leader?",
  "options": ["`INSERT ... VALUES (..., now())`", "`UPDATE payments SET fee = fee + 30 WHERE merchant = 'm1'`",
              "`UPDATE payments SET fee = 30 WHERE id = 1`", "`DELETE FROM payments WHERE merchant = 'm2' LIMIT 1`"],
  "answer": 2,
  "why": "A fixed value on one row found by its key gives the same result on each machine, also two times. In the demo on the test Mac, `now()` gave 1000360 in place of 1000010, and `fee + 30` gave 60 in place of 30. `LIMIT 1` deletes the first row that the follower meets."
 },
 "sections": [
  {"h": "A statement log runs the SQL again", "body": S0, "figure": FIG0,
   "try": {"title": "One statement log, one row log", "minutes": 4,
    "steps": ["From the `labs` folder, run the first command. It needs no Docker.",
              "Read the statement log and the row log. Find the two row entries of statement 4.",
              "Predict, then run the second command, where the leader pins its own `now()` and random values."],
    "code": {"lang": "bash", "title": "in the labs folder", "src": demo() + "\n" + demo("pin") + "\n", "file": DEMO, "run": demo()},
    "expect": "The first command ends with:\n\n```text\n                   id merchant  amount  fee ref       created_at\n  leader            1 m1          1250   30 23c52a1a  1000010\n  leader            3 m1           990   30 e0934861  1000030\n  statement copy    1 m1          1250   60 d850e0b3  1000360   <- differs\n  statement copy    3 m1           990   60 e936623d  1000380   <- differs\n  row copy          1 m1          1250   30 23c52a1a  1000010\n  row copy          3 m1           990   30 e0934861  1000030\n  statement copy equals the leader: false; row copy equals the leader: true\n```\n\nWith `pin`, the statement copy has `23c52a1a` and `1000010` like the leader, but its fee is still 60."}},
  {"h": "MySQL logs rows by default", "body": S1,
   "no_figure": "The three formats have the same properties, so they are a table. The run is a list of server messages in order of the box.",
   "refs": [{"title": "MySQL 8.4: Replication formats", "url": MYSQL + "replication-formats.html", "kind": "docs"}],
   "try": {"title": "Find the unsafe statements", "minutes": 4,
    "steps": ["From the `labs` folder, start MySQL: `docker compose -f env/mysql.yml up -d --wait`.",
              "Open a root prompt: `docker compose -f env/mysql.yml exec db mysql -uroot -psfz course`, and run the box.",
              "Run `SHOW BINLOG EVENTS IN '<File>';` with the file name of the last line. Then stop: `docker compose -f env/mysql.yml down -v`."],
    "code": TRY1,
    "expect": "`@@binlog_format` is `ROW`. The first `SHOW WARNINGS` gives 1287, `'@@binlog_format' is deprecated`. The DELETE and the `SYSDATE(6)` INSERT each give note 1592, `Unsafe statement written to the binary log using statement format`. The DELETE in `MIXED` gives no note. On the test Mac, the file was `binlog.000002`, and its events were:\n\n```text\nWrite_rows   table_id: 85 flags: STMT_END_F\nQuery        use `course`; DELETE FROM payments WHERE merchant = 'm2' LIMIT 1\nIntvar       INSERT_ID=4\nQuery        use `course`; INSERT INTO payments (merchant, fee, created_at) VALUES ('m1', 0, SYSDATE(6))\nDelete_rows  table_id: 85 flags: STMT_END_F\n```\n\nThe `BEGIN`, `Table_map` and `COMMIT` events are not shown."}},
  {"h": "The WAL ships bytes of pages", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Log-shipping standby servers", "url": PG + "warm-standby.html", "kind": "docs"},
            {"title": "PostgreSQL 18: pg_waldump", "url": PG + "pgwaldump.html", "kind": "docs"}],
   "try": {"title": "Read the WAL of one INSERT", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              f"Open psql: `{PSQL}`. Run the box, and copy the two positions that `\\echo` prints.",
              "In a shell, decode the WAL with your positions: `docker compose -f env/postgres.yml exec -u postgres db bash -c 'pg_waldump -p $PGDATA/pg_wal -s 0/2225658 -e 0/2225768'`."],
    "code": TRY2,
    "expect": "On the test Mac, the second refund was id 8, between `0/2225658` and `0/2225768`, and `pg_waldump` printed four records:\n\n```text\nrmgr: Heap        len (rec/tot):    111/   111, tx:        857, lsn: 0/02225658, prev 0/02225630, desc: INSERT off: 8, flags: 0x00, blkref #0: rel 1663/16492/17475 blk 0\nrmgr: Btree       len (rec/tot):     64/    64, tx:        857, lsn: 0/022256C8, prev 0/02225658, desc: INSERT_LEAF off: 8, blkref #0: rel 1663/16492/17487 blk 1\nrmgr: Heap        len (rec/tot):     54/    54, tx:        857, lsn: 0/02225708, prev 0/022256C8, desc: LOCK xmax: 857, off: 3, infobits: [LOCK_ONLY, KEYSHR_LOCK], flags: 0x00, blkref #0: rel 1663/16492/17439 blk 0\nrmgr: Transaction len (rec/tot):     34/    34, tx:        857, lsn: 0/02225740, prev 0/02225708, desc: COMMIT 2026-12-20 14:52:17.400018 UTC\n```\n\nThe last query printed `refunds` 17475, `refunds_pkey` 17487, `payments` 17439 and `course` 16492. Your positions, ids and file numbers can be different."}},
  {"h": "A row log ships results", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: Logical decoding", "url": PG + "logicaldecoding.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Logical replication restrictions", "url": PG + "logical-replication-restrictions.html", "kind": "docs"},
            {"title": "MongoDB: Replica set oplog", "url": "https://www.mongodb.com/docs/manual/core/replica-set-oplog/", "kind": "docs"}],
   "try": {"title": "Decode three changes into rows", "minutes": 5,
    "steps": [f"With the server of the last box, run `{PSQL} -c 'ALTER SYSTEM SET wal_level = logical'`.",
              "Restart: `docker compose -f env/postgres.yml restart db`. Then open psql and run the box.",
              f"Put the level back: `{PSQL} -c 'ALTER SYSTEM RESET wal_level'`, and restart again."],
    "code": TRY3,
    "expect": "`wal_level` is `logical`. Each transaction comes out between `BEGIN` and `COMMIT`:\n\n```text\n 858 | BEGIN 858\n 858 | table public.refunds: INSERT: refund_id[bigint]:9 payment_id[bigint]:4 amount_minor[bigint]:300 reason[text]:'duplicate' created_at[timestamp with time zone]:'2026-12-20 14:52:33.549869+00'\n 858 | COMMIT 858\n 859 | BEGIN 859\n 859 | table public.refunds: UPDATE: refund_id[bigint]:9 payment_id[bigint]:4 amount_minor[bigint]:350 reason[text]:'duplicate' created_at[timestamp with time zone]:'2026-12-20 14:52:33.549869+00'\n 859 | COMMIT 859\n 860 | BEGIN 860\n 860 | table public.refunds: DELETE: refund_id[bigint]:8\n 860 | COMMIT 860\n```\n\nThe session drops the slot at the end. A slot that nobody reads keeps WAL on the server."}},
  {"h": "Build the log with a trigger", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Overview of trigger behavior", "url": PG + "trigger-definition.html", "kind": "docs"}],
   "try": {"title": "Capture changes with a trigger", "minutes": 4,
    "steps": ["Save the box as `capture.sql` in the `labs` folder.",
              "Run it: `docker compose -f env/postgres.yml exec -T db psql -U sfz -d course < capture.sql`.",
              "Compare the two times. Then stop: `docker compose -f env/postgres.yml down -v`."],
    "code": CAPTURE,
    "expect": "The log table holds three changes:\n\n```text\n change_id |   op   | refund_id |                                                         row_data\n-----------+--------+-----------+--------------------------------------------------------------------------------------------------------------------------\n         1 | INSERT |        10 | {\"reason\": \"fraud\", \"refund_id\": 10, \"created_at\": \"2026-12-20T14:52:44.65161+00:00\", \"payment_id\": 5, \"amount_minor\": 420}\n         2 | UPDATE |        10 | {\"reason\": \"fraud\", \"refund_id\": 10, \"created_at\": \"2026-12-20T14:52:44.65161+00:00\", \"payment_id\": 5, \"amount_minor\": 400}\n         3 | DELETE |        10 |\n```\n\nThen two times: on the test Mac, 176 to 182 ms with the trigger and 67 to 69 ms with none, in three runs. Your times and ids can be different."}}
 ],
 "analogy": "Picture the café notebook of the lesson on one leader, copied at two branches. The head clerk can send a branch the instruction: \"raise each price by 10 cents, and write today's date at the top\". The branch reads it the next morning, so its date is different. If the text arrives two times, the prices go up two times. She can also send the result: \"coffee is now 2.60\". That line is safe two times.\n\nA photocopy of her page is the WAL: exact, but only for a branch with the same notebook. The picture breaks at the photocopy: a database log also holds pages of indexes and cleanup that no person reads.",
 "in_your_world": "You meet these logs each time you add a replica, run a blue-green upgrade or feed a search index from a database. On MySQL, check `@@binlog_format` on each server: anything but `ROW` needs a reason. On PostgreSQL, physical standbys must run the same major version. An upgrade with a short switch, or change data capture, needs `wal_level = logical`. It also needs a plan for sequences and schema changes, because logical replication does not carry them.",
 "mistake": "The usual mistake is to leave a logical replication slot behind after a test or a failed consumer. The slot keeps each WAL file that its reader did not confirm, and the disk of the primary fills up. Drop each slot that you create, as the box does. On a real server, alert on the WAL that each row of `pg_replication_slots` holds back.",
 "compare": {
  "title": "Four logs side by side",
  "head": ["", "Statement", "WAL (physical)", "Rows (logical)", "Trigger"],
  "rows": [["An entry holds", "the SQL text", "bytes on a page", "a key and values", "values, in your shape"],
           ["The follower ends equal", "only if each statement is safe", "yes, byte for byte", "yes", "if the trigger is right"],
           ["Same major version needed", "no", "yes", "no", "no"],
           ["Other systems can read it", "no", "no", "yes", "yes"],
           ["An UPDATE of 80,000 rows", "1 entry", "80,000 or more records", "80,000 entries", "80,000 log rows"]],
  "note": "The second row comes from the demo of part 1, the third from the PostgreSQL 18 docs on log shipping."
 },
 "worked": {
  "title": "Choose a log for three jobs",
  "steps": [
   {"say": "Job 1: a hot standby that takes over when the primary dies. It must be an exact copy, and it runs the same version. Choose the WAL.", "lang": "text",
    "code": "standby for failover      ->  physical (WAL)"},
   {"say": "Job 2: move from PostgreSQL 17 to 18 with a short switch. The WAL of 18 cannot feed 17 or the reverse, so choose rows, and copy the sequences by hand before the switch.", "lang": "text",
    "code": "major upgrade             ->  logical (rows) + sequences by hand"},
   {"say": "Job 3: send each refund to a search index, with a shape of your own, from a table with no logical decoding. Choose a trigger or an outbox, and accept the cost inside each write.", "lang": "text",
    "code": "custom feed, old server   ->  trigger or outbox, about 2.6 times the insert time"}
  ]
 },
 "lab": {
  "title": "Replaying statements against replaying rows",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/repl/l02/ReplicationLog.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.repl.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 21 tests failed.",
   "Read `ReplicationLog.kt`: `Server.execute` runs statements with its own clock, random numbers, id counter and row order. `Leader.run` writes both logs.",
   "Write `rowEvents(before, after)`: one event for each changed row, in id order. Run `RowEventsTest`, then `StatementReplayTest`.",
   "Write `Server.applyRow` so that an event applied two times changes nothing, and move `nextId` past each copied id. Run `RowReplayTest`.",
   "Write `pin`: replace `now()` and `random()` with the values of the leader. Run `PinTest` and `ReplayPropertyTest`."
  ],
  "hints": [
   "`rowEvents`: walk `(before.keys + after.keys).sorted()`. Only in after is an insert, only in before is a delete, in both but different is an update.",
   "`applyRow`: put `event.row` for inserts and updates, remove the id for deletes, then `if (event !is RowEvent.Deleted) nextId = maxOf(nextId, event.id + 1)`.",
   "`pin`: only `Statement.Insert` has values to pin. Use `statement.copy(...)`, and call `on.randomRef()` and `on.now()` only for `Ref.Random` and `Ts.Now`."
  ],
  "done_when": "All 21 tests in `RowEventsTest`, `StatementReplayTest`, `RowReplayTest`, `PinTest` and `ReplayPropertyTest` pass."
 },
 "drill": {
  "title": "Turn a change into row events",
  "minutes": 4,
  "prompt": "Close the lab. Write `rowEvents(before, after)`. It gets the table before and after one statement, as maps from id to row. It returns an Inserted, Updated or Deleted event for each changed row, in id order.",
  "answer": {"lang": "kotlin", "title": "ReplicationLog.kt", "src": block(SOLUTION, 92, 102), "file": SOLUTION}
 },
 "recap": [
  "A statement log runs the SQL again on each follower, so `now()`, `random()`, `LIMIT` and `fee + 30` drift.",
  "MySQL 8.4 logs rows by default, notes unsafe statements, and writes `INSERT_ID` before an insert in statement format.",
  "The PostgreSQL WAL ships bytes of pages, so a standby is exact but needs the same major version.",
  "A row log ships results, so an entry that arrives two times does no harm, and other systems can read it.",
  "A trigger builds a row log of your own shape, at about 2.6 times the cost of each insert on the test Mac."
 ],
 "quiz": [
  {"q": "A team runs MySQL with `binlog_format = STATEMENT` to save log space. A job runs `DELETE FROM sessions WHERE expired = 1 LIMIT 1000`. What does MySQL do?",
   "options": ["It refuses the statement with an error", "It logs the statement as text with note 1592, and replicas can delete other rows",
               "It switches to rows for this statement", "It logs the 1,000 deleted keys next to the text"],
   "answer": 1,
   "why": "On the test Mac, MySQL 8.4.13 ran the DELETE, logged its text, and gave note 1592 \"because it uses a LIMIT clause\". Only `MIXED` switches to rows for an unsafe statement."},
  {"q": "A PostgreSQL 18 primary has a physical standby. The team wants to upgrade the standby to 19 first, then fail over to it. What occurs?",
   "options": ["It works, because the WAL format is the same in each version", "The standby cannot replay the WAL of the primary",
               "It works if the two servers use the same locale", "The standby replays the WAL but skips the indexes"],
   "answer": 1,
   "why": "The PostgreSQL docs say that log shipping between different major releases is not possible. A WAL record names files, pages and offsets of one storage format. Logical replication is the way across a major version."},
  {"q": "A logical subscriber gets the same UPDATE entry two times after a reconnect. The UPDATE was `SET amount_minor = amount_minor + 50`. What value does the subscriber have?",
   "options": ["The old value plus 100", "The old value plus 50, because the entry holds the new value",
               "The old value, because the second entry cancels the first", "It stops with a duplicate-key error"],
   "answer": 1,
   "why": "On the test Mac, `test_decoding` printed `amount_minor[bigint]:350` for this UPDATE of a refund of 300. The entry holds the result, so it is idempotent."},
  {"q": "A trigger copies each change of `refunds` into a log table. A teammate runs `TRUNCATE refunds`. What does the log table get?",
   "options": ["One DELETE row for each refund", "One TRUNCATE row", "Nothing from the row trigger", "An error, and the TRUNCATE fails"],
   "answer": 2,
   "why": "A row trigger fires for each row that an INSERT, UPDATE or DELETE changes. TRUNCATE does not fire it, so the copy keeps rows that the table no longer has. A statement trigger `ON TRUNCATE` can catch it."},
  {"q": "In PostgreSQL, a crash happens after the commit record of a transaction reached the WAL on disk, and before the data page was written. After the restart, what is true?",
   "options": ["The transaction is lost, because its page was not written", "Recovery replays the WAL, so the change is in the page",
               "The transaction is rolled back, because its page is old", "A person must copy the change by hand"],
   "answer": 1,
   "why": "The WAL comes first: replay after a crash writes each logged change into its page. A standby does the same work all the time, which is why physical replication is the same log as crash recovery.",
   "from": "store-06"}
 ],
 "terms": [
  {"term": "Statement-based replication", "plain": "The log holds the SQL text, and each follower runs it again."},
  {"term": "Physical replication (WAL shipping)", "plain": "The follower replays the WAL of the primary: bytes on pages of one storage format."},
  {"term": "Logical (row-based) replication", "plain": "The log holds the key and the new values of each changed row."},
  {"term": "Logical decoding", "plain": "PostgreSQL reads its WAL and turns it into row changes through an output plugin, such as `pgoutput` or `test_decoding`."},
  {"term": "Replication slot", "plain": "The note of the primary that says how far one reader got. The primary keeps each WAL file after it."},
  {"term": "Idempotent", "plain": "One run and two runs give the same result."},
  {"term": "Unsafe statement", "plain": "A statement whose result can be different on a replica, such as one with `LIMIT` or `SYSDATE()`."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why PostgreSQL standbys use the WAL, but the data team wants logical replication for the warehouse. Explain what each log holds, and why each team is right.",
  "answer": "The WAL holds bytes on pages: on the test Mac, one refund INSERT gave a heap record, an index record, a lock on the payment and a commit. A standby that replays those bytes is an exact copy, ready for failover, but only on the same major version, and nothing else can read the log. Logical decoding turns the same WAL into row entries with each value, such as `amount_minor:350`. Those entries are idempotent and any system can read them, so the warehouse can take some tables. But they do not carry schema changes or sequences, so the standby and the warehouse each need their own log."
 },
 "deeper": {
  "minutes": 10,
  "body": "Durable execution has the same rule as a statement log. A workflow engine rebuilds the state of a workflow by replaying its code. So the code reads the time and random numbers through the engine, which writes them into its history. That is the pin of part 1, as a rule of the framework.\n\nRead the PostgreSQL chapter on logical decoding. It explains slots, output plugins and the two-phase commit support of decoding. Then read the list of restrictions of logical replication: each item is a step of a real upgrade plan.\n\nThe lesson on dual writes and change data capture takes the row stream out of the database and into a broker."
 },
 "sources": [
  {"title": "PostgreSQL 18: Logical decoding", "url": PG + "logicaldecoding.html"},
  {"title": "PostgreSQL 18: Log-shipping standby servers", "url": PG + "warm-standby.html"},
  {"title": "PostgreSQL 18: Logical replication restrictions", "url": PG + "logical-replication-restrictions.html"},
  {"title": "MySQL 8.4: Replication formats", "url": MYSQL + "replication-formats.html"},
  {"title": "MongoDB: Replica set oplog", "url": "https://www.mongodb.com/docs/manual/core/replica-set-oplog/"}
 ]
}
from repl02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/repl-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
