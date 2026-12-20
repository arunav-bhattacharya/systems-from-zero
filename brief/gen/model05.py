"""Lesson model-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model05.py

The running example: the payments of account A-1001 in the table `payments.payments_by_account` (loaded from
labs/env/cassandra/nosql-02-payments.cql), and the payout queue of shop M-0042 in `TombstoneDemo.kt`. Each number and
each output comes from a run on the test Mac (Apple M2 Max, Cassandra 5.0.9 from labs/env/cassandra.yml) or from a
source that the text names. The runs are listed in brief/retrofit/model-05.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/cassandra.yml"


def kt(path, main=None, args=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = f"./gradlew :nosql:demo -Pmain={main}"
    return c


def cql(title, src):
    return {"lang": "sql", "title": title, "src": src.strip() + "\n"}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


DEMO = f"{lab}/demo/kotlin/sfz/model/l05/demo/TombstoneDemo.kt"
DOC = "https://cassandra.apache.org/doc/latest/cassandra/"

# ------------------------------------------------------------------ part 1 (the video "wide-column" sits here)
S0 = """Name the account in the query, and Cassandra reads one sorted group of rows on one set of machines. The other 50 million payments stay where they are.

The table of this lesson answers one question: the newest payments of one account. The lesson "Model the access patterns first" built it:

```sql
CREATE TABLE payments_by_account (
    account_id text, created_at timestamp, payment_id text,
    merchant_id text, status text, amount_minor bigint, currency text,
    PRIMARY KEY ((account_id), created_at, payment_id)
) WITH CLUSTERING ORDER BY (created_at DESC, payment_id ASC);
```

Read the `PRIMARY KEY` line from the inside out:

1. The inner parentheses hold the partition key, `account_id`. All rows with the same partition key are one partition.
2. Cassandra hashes the partition key to a number, the token. The token of `A-1001` is -4994511478997274402 on any machine, because the hash (Murmur3) has no state.
3. The token picks the replicas, the nodes that keep a copy of the partition. The lesson "Inside a Cassandra cluster" opens that ring.
4. The columns after the partition key, `created_at` and `payment_id`, are the clustering columns. They give the order of the rows inside the partition, in memory and on disk.

So "the newest payments of A-1001" is "the first rows of one partition". A time window is one slice: the node jumps to the first row of the window and reads until the window ends.

The query rules come from this shape. The partition key needs `=` on each of its columns, or there is no token. The clustering columns can be limited only from the left, with one range at the end. On the test Mac, a query on `payment_id` without `created_at` failed with `PRIMARY KEY column "payment_id" cannot be restricted as preceding column "created_at" is not restricted`.

A partition never splits across nodes, so its size is your decision. The Cassandra docs give a guideline: fewer than 100,000 values and less than 100 MB in one partition. The rows of a partition are the write rate times the time that the key stays the same. A busy shop keyed by shop alone grows forever. Add the day or the hour to the partition key.

Next action: run the box, and say the order of the time window before you read it."""


def anatomy(wide):
    lab_ = ("Anatomy of the primary key PRIMARY KEY ((account_id), created_at, payment_id). The partition key account_id "
            "is hashed to one token that picks the replicas. The clustering columns created_at and payment_id sort the rows "
            "inside the partition, newest first.")
    if wide:
        s = Svg(700, 232, lab_)
        s.card(10, 10, 150, 40, "PRIMARY KEY", "stone", "lbl code")
        s.card(176, 10, 170, 40, "(account_id)", "acc", "lbl code")
        s.card(362, 10, 328, 40, "created_at, payment_id", "lilac", "lbl code")
        s.line(261, 54, 261, 92, "ln-b", True)
        s.line(526, 54, 526, 92, "ln-b", True)
        s.card(150, 96, 222, 52, "partition key", "stone", sub="hashed to one token")
        s.card(415, 96, 222, 52, "clustering columns", "stone", sub="sort rows in the partition")
        s.line(261, 152, 261, 184, "ln", True)
        s.line(526, 152, 526, 184, "ln", True)
        s.text(261, 202, "-4994511478997274402", "cap")
        s.text(261, 220, "picks the replicas", "cap mute")
        s.text(526, 202, "10:30, 09:40, 09:00, 08:15", "cap")
        s.text(526, 220, "newest first, one slice", "cap mute")
        return s.svg()
    s = Svg(340, 236, lab_)
    s.card(10, 8, 320, 34, "PRIMARY KEY", "stone", "lbl code")
    s.card(10, 54, 320, 52, "(account_id)", "acc", "lbl code", sub="partition key: hashed to one token")
    s.card(10, 118, 320, 52, "created_at, payment_id", "lilac", "lbl code", sub="clustering columns: sort the rows")
    s.text(170, 196, "token of A-1001: -4994511478997274402", "cap sm")
    s.text(170, 216, "rows: 10:30, 09:40, 09:00, 08:15", "cap sm mute")
    return s.svg()


FIG0 = figure(
    "The partition key finds the rows, and the clustering columns sort them",
    "The primary key of `payments_by_account`, from its text to what each part does.",
    anatomy(True), anatomy(False),
    "Token and row order from the box below on the test Mac, Cassandra 5.0.9.")

TRY0 = cql("in cqlsh", """
-- 1. A-1001's partition: one token, rows stored newest first
SELECT token(account_id), account_id, created_at, payment_id
FROM payments.payments_by_account WHERE account_id = 'A-1001';

-- 2. a new payment from 09:00, written last
INSERT INTO payments.payments_by_account
    (account_id, created_at, payment_id, merchant_id, status, amount_minor, currency)
VALUES ('A-1001', '2026-11-07 09:00:00+0000', 'pay-81723', 'M-0042', 'AUTHORIZED', 2500, 'EUR');

-- 3. a time window: one slice of one partition
SELECT created_at, payment_id, status FROM payments.payments_by_account
WHERE account_id = 'A-1001'
  AND created_at >= '2026-11-07 08:00:00+0000' AND created_at < '2026-11-07 10:00:00+0000';

-- 4. two questions that the key cannot answer
SELECT payment_id, status FROM payments.payments_by_account
WHERE account_id = 'A-1001' AND payment_id = 'pay-81723';
SELECT payment_id, account_id FROM payments.payments_by_account WHERE status = 'FAILED';
""")

EXP0 = """```text
 system.token(account_id) | account_id | created_at                      | payment_id
--------------------------+------------+---------------------------------+------------
     -4994511478997274402 |     A-1001 | 2026-11-07 10:30:12.000000+0000 |  pay-81730
     -4994511478997274402 |     A-1001 | 2026-11-07 09:40:27.000000+0000 |  pay-81720
     -4994511478997274402 |     A-1001 | 2026-11-07 08:15:03.000000+0000 |  pay-81701
     -4994511478997274402 |     A-1001 | 2026-11-06 23:59:58.000000+0000 |  pay-81655

 created_at                      | payment_id | status
---------------------------------+------------+------------
 2026-11-07 09:40:27.000000+0000 |  pay-81720 |     FAILED
 2026-11-07 09:00:00.000000+0000 |  pay-81723 | AUTHORIZED
 2026-11-07 08:15:03.000000+0000 |  pay-81701 |    SETTLED

InvalidRequest: ... message="PRIMARY KEY column "payment_id" cannot be restricted as preceding column "created_at" is not restricted"
InvalidRequest: ... message="Cannot execute this query as it might involve data filtering and thus may have unpredictable performance. If you want to execute this query despite the performance unpredictability, use ALLOW FILTERING"
```

Each row has the same token, because only `account_id` is hashed. The 09:00 payment was written last, and it comes back in its sorted place, between 09:40 and 08:15."""

# ------------------------------------------------------------------ part 2
S1 = """An `UPDATE` in Cassandra reads nothing first. It adds a new cell with a timestamp, and the old cell stays on disk until compaction merges the files.

Each write on a node takes the same path:

1. The node appends the write to its commit log on disk, so the write survives a crash. The commit log is the notebook of the node, as the write-ahead log is in PostgreSQL.
2. The node puts the write into the memtable, a sorted table in memory. Then it answers.
3. When the memtable is full, the node flushes it to disk as an SSTable, a sorted file that never changes.
4. In the background, compaction merges SSTables into one new file and keeps the newest version of each cell.

Three facts follow, and each one surprises an engineer from SQL.

`INSERT` and `UPDATE` are the same operation, an upsert. An `UPDATE` of a missing row creates it. An `INSERT` of an existing key overwrites the columns that it names, with no duplicate-key error.

Each cell has its own write timestamp, in microseconds. On the test Mac, after an `UPDATE` of `status`, `WRITETIME(status)` was 1797750046304590 and `WRITETIME(amount_minor)` was 1797750044632252: one row, two times. When a read finds two versions of a cell, the higher timestamp wins. That rule is last write wins, and the lesson "Concurrent writes" shows the writes that it drops with no error. The Java driver 4.19 stamps each statement with the clock of the client: its `reference.conf` sets `AtomicTimestampGenerator`.

A row can be in pieces. After two flushes, the box found pay-81723 in two SSTables. `nb-1` still said `AUTHORIZED`, and `nb-2` held only the cell `status=CAPTURED`. A read merges the pieces. After `nodetool compact`, one file `nb-3` held one row with `status=CAPTURED`.

Compaction keeps the number of files small. A table on the default settings of Cassandra 5.0.9 uses `SizeTieredCompactionStrategy`, as `DESCRIBE TABLE` showed on the test Mac. The docs of 5.0 recommend the Unified Compaction Strategy (UCS) "for most workloads".

Next action: before the box dumps the files, say how many SSTables hold a part of pay-81723."""


def fig1(wide):
    return flow("Flow in four stages: an UPDATE of status goes to the commit log and the memtable, a flush writes the "
                "SSTable nb-2 with only the status cell, and compaction merges nb-1 and nb-2 into nb-3 with one row.",
                [(("UPDATE status", "UPDATE status"), ("one cell, no read", "one cell, no read first"), "peach"),
                 (("log + memtable", "commit log and memtable"), ("then it answers", "the node answers here"), "butter"),
                 (("flush: nb-2", "flush: SSTable nb-2"), ("status cell only", "only the status cell; nb-1 unchanged"), "acc"),
                 (("compact: nb-3", "compact: SSTable nb-3"), ("one merged row", "one merged row, CAPTURED"), "lilac")],
                wide=wide)


FIG1 = figure(
    "An update adds a piece in a new file, and compaction merges the pieces",
    "The path of the `UPDATE` of pay-81723, from left to right.",
    fig1(True), fig1(False),
    "SSTable names and contents from `sstabledump` in the box below, on the test Mac.")

TRY1 = sh("from the labs folder", f"""
# flush the memtable: A-1001's partition goes into an SSTable
{DC} exec cassandra nodetool flush payments payments_by_account
{DC} exec cassandra nodetool tablestats payments.payments_by_account | grep 'SSTable count'

# capture pay-81723: an UPDATE of one cell, then the write time of two cells
{DC} exec cassandra cqlsh -e "
  UPDATE payments.payments_by_account SET status = 'CAPTURED'
  WHERE account_id = 'A-1001' AND created_at = '2026-11-07 09:00:00+0000' AND payment_id = 'pay-81723';
  SELECT payment_id, status, WRITETIME(status), WRITETIME(amount_minor) FROM payments.payments_by_account
  WHERE account_id = 'A-1001' AND created_at = '2026-11-07 09:00:00+0000';"

# flush again, and print A-1001 from each SSTable
{DC} exec cassandra nodetool flush payments payments_by_account
{DC} exec cassandra bash -c 'cd /var/lib/cassandra/data/payments/payments_by_account-*/ &&
  for f in *-Data.db; do echo "== $f"; /opt/cassandra/tools/bin/sstabledump $f -k A-1001 -d 2>/dev/null; done'

# merge the files: compact, then print the merged row
{DC} exec cassandra nodetool compact payments payments_by_account
{DC} exec cassandra bash -c 'cd /var/lib/cassandra/data/payments/payments_by_account-*/ &&
  ls *-Data.db && /opt/cassandra/tools/bin/sstabledump *-Data.db -k A-1001 -d 2>/dev/null | grep 81723'
""")

EXP1 = """Output trimmed to the lines that matter. Your timestamps are different.

```text
		SSTable count: 1

 payment_id | status   | writetime(status) | writetime(amount_minor)
------------+----------+-------------------+-------------------------
  pay-81723 | CAPTURED |  1797750046304590 |        1797750044632252

== nb-1-big-Data.db
[A-1001]@129 Row[info=[ts=1797750044632252] ]: '2026-11-07T09:00:00.000Z', 'pay-81723' | [amount_minor=2500 ts=1797750044632252], [currency=EUR ts=1797750044632252], [merchant_id=M-0042 ts=1797750044632252], [status=AUTHORIZED ts=1797750044632252]
(four more rows of A-1001)
== nb-2-big-Data.db
[A-1001]@20 Row[info=[ts=-9223372036854775808] ]: '2026-11-07T09:00:00.000Z', 'pay-81723' | [status=CAPTURED ts=1797750046304590]

nb-3-big-Data.db
[A-1001]@129 Row[info=[ts=1797750044632252] ]: '2026-11-07T09:00:00.000Z', 'pay-81723' | [amount_minor=2500 ts=1797750044632252], [currency=EUR ts=1797750044632252], [merchant_id=M-0042 ts=1797750044632252], [status=CAPTURED ts=1797750046304590]
```

Two SSTables held a part of pay-81723. The status cell is 1.67 seconds newer than the amount cell. The merged row keeps the newest cell of each column."""

# ------------------------------------------------------------------ part 3
S2 = """A `DELETE` in Cassandra writes a marker, a tombstone. The marker must reach each replica before anything may drop it, or the row comes back.

Take the test payment pay-81655 of A-1001. Its three replicas are on nodes A, B and C, and C is down for an hour.

Suppose that a delete erased the row on A and B. Then C comes back, and repair runs. Repair compares the replicas and copies to each one the data that it lacks. Repair finds the row on C and not on A and B. Nothing tells it that A and B deleted the row, so it copies the row back.

So a delete is a write. It writes a tombstone with a timestamp, on the same path as any write. The tombstone is newer than the row, so it wins each merge. Repair now has something to copy, and C gets the tombstone too.

On the test Mac, the box deleted pay-81655 and read the partition. The trace said `Read 4 live rows and 1 tombstone cells`. After a flush, `sstabledump` showed a new row for pay-81655 with `del=deletedAt=...` and no cells.

How long does a tombstone stay? `DESCRIBE TABLE` gave `gc_grace_seconds = 864000`, 10 days. After that, compaction may drop it. The Cassandra docs say that a node that stays down longer than `gc_grace_seconds` repairs its deleted data back to the other nodes. Such a row is a zombie. So repair each node more often than every 10 days.

A TTL (time to live) works the same way. `USING TTL 10` gave the cell 10 seconds. After 10 seconds, the same read returned 0 rows, and the trace said `Read 0 live rows and 1 tombstone cells`. An expired cell is a tombstone too.

Next action: run the box, and wait the 10 seconds before the last read."""


def replicas(tomb):
    def draw(s, x, y):
        a_txt = "tombstone" if tomb else "no row"
        s.card(x + 10, y, 140, 46, "Node A", "acc" if tomb else "lilac", sub=a_txt)
        s.card(x + 170, y, 140, 46, "Node B", "lilac", sub=a_txt)
        s.card(x + 90, y + 112, 140, 46, "Node C", "lilac", sub="tombstone" if tomb else "pay-81655")
        if tomb:
            s.line(x + 80, y + 50, x + 130, y + 108, "ln", True)
            s.text(x + 160, y + 182, "repair copies the delete", "cap mute")
        else:
            s.line(x + 150, y + 108, x + 90, y + 50, "ln", True)
            s.line(x + 170, y + 108, x + 230, y + 50, "ln", True)
            s.text(x + 160, y + 182, "repair copies the row back", "cap mute")
    return draw


L2 = ("Two versions of one delete while node C is down. Erase: A and B have no row, C still has pay-81655, and repair "
      "copies the row from C back to A and B. Tombstone: A and B hold a tombstone, and repair copies the tombstone to C.")
V2 = [("Erase the row", replicas(False)), ("Write a tombstone", replicas(True))]
FIG2 = figure(
    "With a tombstone, repair copies the delete; with an erase, it copies the row back",
    "One delete of pay-81655 while node C is down, then repair. An arrow is a copy.",
    compare(L2, 192, *V2), compare(L2, 192, *V2, wide=False),
    "The lab runs one node, so this picture is not measured. Source: the Cassandra 5.0 docs on tombstones.")

TRY2 = cql("in cqlsh", """
-- 1. delete a test payment: a tombstone, not an erase
DELETE FROM payments.payments_by_account
WHERE account_id = 'A-1001' AND created_at = '2026-11-06 23:59:58+0000' AND payment_id = 'pay-81655';

-- 2. read the partition, and count what the node stepped over
TRACING ON;
SELECT payment_id FROM payments.payments_by_account WHERE account_id = 'A-1001';
TRACING OFF;

-- 3. a key that expires: TTL 10 seconds
CREATE TABLE IF NOT EXISTS payments.idempotency_keys (idem_key text PRIMARY KEY, payment_id text);
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-9b21', 'pay-81724') USING TTL 10;
SELECT idem_key, payment_id, TTL(payment_id) FROM payments.idempotency_keys WHERE idem_key = 'idem-9b21';

-- 4. after 10 seconds
TRACING ON;
SELECT idem_key, payment_id FROM payments.idempotency_keys WHERE idem_key = 'idem-9b21';
TRACING OFF;
""")

EXP2 = """The trace lines trimmed to their activity column:

```text
 payment_id
------------
  pay-81730
  pay-81720
  pay-81723
  pay-81701
(4 rows)
 Read 4 live rows and 1 tombstone cells

 idem_key  | payment_id | ttl(payment_id)
-----------+------------+-----------------
 idem-9b21 |  pay-81724 |              10

 idem_key | payment_id
----------+------------
(0 rows)
 Read 0 live rows and 1 tombstone cells
```

The deleted payment is gone from the result, and the read still met its tombstone. The expired key is a tombstone too."""

# ------------------------------------------------------------------ part 4
S3 = """Do not use one partition as a queue. Each deleted job leaves a tombstone at the front, and the next read steps over all of them.

The payout worker of shop M-0042 keeps its waiting payouts in the table `payout_queue`. The shop is one partition, with one row for each payout, sorted by `payout_id`. When a payout is paid, the worker deletes its row. Then it asks for the next 10.

`TombstoneDemo.kt` does that with 2,000 payouts, and the worker deletes the first 1,990. On the test Mac, three runs gave the same trace: `Read 10 live rows and 1990 tombstone cells`. The server added a warning, because 1,990 is above `tombstone_warn_threshold`. The read took 4.0 to 6.3 ms on the server in the three runs. Times change with the load of the computer.

Two settings of `cassandra.yaml` in the 5.0.9 image set the limits: `tombstone_warn_threshold: 1000` and `tombstone_failure_threshold: 100000`. With `-Pargs=101000`, the demo printed `read failed`. The server log said `Scanned over 100001 tombstones during query ... query aborted`. That failure is a tombstone storm.

The tombstones stay for 10 days, so a busy shop gets there. A shop with 30,000 payouts a day passes 100,000 tombstones in four days.

There are two fixes:

1. Start the read after the dead rows. The worker keeps the last id that it paid and asks for `payout_id > 1989`. On the same partition, the trace said `Read 10 live rows and 0 tombstone cells`.
2. Do not delete. Put a time bucket in the partition key, and let old buckets expire with a TTL. The worked example builds that table.

A real work queue belongs in a log such as Kafka, where a read deletes nothing.

Next action: guess the number of tombstones in the trace, then run the demo."""


def queue(fix):
    def draw(s, x, y):
        for i in range(6):
            s.rect(x + 10 + i * 34, y + 40, 28, 40, "card stone")
        s.text(x + 112, y + 104, "1,990 tombstones", "cap mute")
        for i in range(3):
            s.rect(x + 214 + i * 34, y + 40, 28, 40, "card mint")
        s.text(x + 265, y + 104, "10 live", "cap mute")
        if fix:
            s.card(x + 150, y, 160, 30, "payout_id > 1989", "acc", "lbl sm")
            s.line(x + 214, y + 86, x + 300, y + 86, "ln", True)
            s.text(x + 160, y + 136, "0 tombstones read", "cap")
        else:
            s.card(x + 10, y, 160, 30, "LIMIT 10 from start", "stone", "lbl sm")
            s.line(x + 24, y + 86, x + 300, y + 86, "ln", True)
            s.text(x + 160, y + 136, "1,990 tombstones read", "cap")
    return draw


L3 = ("Two versions of the read of the next 10 payouts. From the start of the partition, the read steps over 1,990 "
      "tombstones before the 10 live rows. With payout_id > 1989, the read starts at the first live row and meets 0 tombstones.")
V3 = [("From the start", queue(False)), ("After the last paid id", queue(True))]
FIG3 = figure(
    "A read that starts after the last paid id steps over no tombstone",
    "The partition of M-0042: plain cells are tombstones, green cells are live payouts. The arrow is the read.",
    compare(L3, 146, *V3), compare(L3, 146, *V3, wide=False),
    "Counts from the traces of `TombstoneDemo.kt` and the box below, on the test Mac.")

TRY3 = cql("in cqlsh, after the demo", """
-- the worker keeps the last payout id that it paid (1989), and starts after it
TRACING ON;
SELECT payout_id FROM payments.payout_queue WHERE merchant_id = 'M-0042' AND payout_id > 1989 LIMIT 10;
TRACING OFF;
""")

EXP3 = """The demo, on the test Mac (the warning line is cut):

```text
enqueued 2000 payouts, processed and deleted 1990
next batch: 10 payouts, 1990 to 1999
trace:   Skipped 0/0 non-slice-intersecting sstables, included 0 due to tombstones
trace:   Read 10 live rows and 1990 tombstone cells (see tombstone_warn_threshold)
trace:   took 6259 microseconds on the server
warning: Read 10 live rows and 1990 tombstone cells for query SELECT * FROM payments.payout_queue ...
```

The box returns 1990 to 1999, and its trace says `Read 10 live rows and 0 tombstone cells`. With `-Pargs=101000`, the demo prints `read failed: Cassandra failure during read query at consistency LOCAL_ONE (1 responses were required but only 0 replica responded, 1 failed)`."""

# ------------------------------------------------------------------ part 5
S4 = """A query without the partition key asks each node and reads each row, unless an index narrows the read. `ALLOW FILTERING` and a storage-attached index (SAI) are the two tools.

Support wants each FAILED payment, of any account. The table has no key for that, and the box of the first part got the refusal that ends with `use ALLOW FILTERING`. The docs say what the option does: it "explicitly executes a full scan".

On the test Mac, the query with `ALLOW FILTERING` returned 2 rows. Its trace said:

- `Submitting range requests on 17 ranges`: the node asked each slice of the ring.
- `Executing seq scan across 2 sstables`: it read the files from the start to the end.
- `Read 6 live rows and 1 tombstone cells`: it read the full table to return 2 rows.

With 50 million payments on 12 nodes, that is 50 million rows on 12 nodes for each request. `ALLOW FILTERING` is safe in one case: the query also names the partition key, so it reads one partition.

Cassandra 5.0 adds the SAI: `CREATE INDEX ... USING 'sai'`. Each node indexes its own data, next to its memtable and its SSTables. After the index, the same query without `ALLOW FILTERING` returned the same 2 rows. The trace said `Executing read ... using index payments_by_account_status` and `Read 2 live rows and 0 tombstone cells`.

The index did not stop the fan-out. The trace still said `Submitting range requests on 17 ranges`, because any node can hold a FAILED payment. So an SAI fits a query that runs a few times a minute, or a filter inside one partition (`account_id = ? AND status = ?`). Each write also pays to keep the index current.

For a question that the app asks often, the answer is still a new table, such as `failed_payments_by_day`, written next to the others.

Next action: run the box, and compare the "Read" lines of the two traces."""

TRY4 = cql("in cqlsh", """
-- 1. FAILED payments of any account, with ALLOW FILTERING
TRACING ON;
SELECT payment_id, account_id FROM payments.payments_by_account WHERE status = 'FAILED' ALLOW FILTERING;
TRACING OFF;

-- 2. a storage-attached index on status (it builds in the background)
CREATE INDEX IF NOT EXISTS payments_by_account_status ON payments.payments_by_account (status) USING 'sai';

-- 3. after 5 seconds: the same question, through the index
TRACING ON;
SELECT payment_id, account_id FROM payments.payments_by_account WHERE status = 'FAILED';
TRACING OFF;
""")

EXP4 = """The two queries return pay-81720 (A-1001) and pay-81724 (A-2002). The traces, trimmed to the activity column:

```text
-- with ALLOW FILTERING
 Submitting range requests on 17 ranges with a concurrency of 2 (64.8 rows per range expected)
 Executing seq scan across 2 sstables for (min(-9223372036854775808), min(-9223372036854775808)]
 Read 6 live rows and 1 tombstone cells
-- with the SAI index
 Index mean cardinalities are payments_by_account_status:9223372036854775807. Scanning with payments_by_account_status.
 Submitting range requests on 17 ranges with a concurrency of 17
 Executing read on payments.payments_by_account using index payments_by_account_status
 Read 2 live rows and 0 tombstone cells
```

The tombstone in the first trace is pay-81655, from the box of the part on deletes."""

# ------------------------------------------------------------------ part 6
S5 = """To claim an idempotency key one time, write it with `IF NOT EXISTS`. A plain `INSERT` of the same key succeeds two times, and the later write wins with no error.

A client retries a payment, and two requests with the key `idem-7f3a` reach two coordinators at the same moment. Each one inserts the key. An insert is an upsert, so each insert succeeds. Each request believes that it made the payment, and the customer pays two times. On the test Mac, two plain inserts of `idem-c400` both returned with no error, and a read gave the second value, `pay-81799`.

`INSERT ... IF NOT EXISTS` is a lightweight transaction (LWT). The replicas first agree, with a round of Paxos, that the row is absent. Only then do they write. The reply has the column `[applied]`:

1. The first claim of `idem-7f3a` returned `True`.
2. The second claim returned `False`, with the row that won: `idem-7f3a | pay-81723`.

So the losing request reads the payment id of the winner and returns that result to its client. The lesson "Faults, failures and the people who run systems" gave the same rule. A retry must find the first result, not make a second one.

The CQL docs warn that `IF NOT EXISTS` costs "a non-negligible performance cost, because Paxos is used". A Paxos round adds round trips between the replicas. The lab node has one replica, so the test Mac cannot show that cost; it is not measured here. Keep an LWT for the few writes that must not race, such as a key claim. The lesson "Transactions in NoSQL" shows how Paxos makes this safe.

Next action: guess the reply of the second claim, then run the box."""


def fig5(wide):
    return sequence(
        "Sequence with three parties: retry 1 sends INSERT IF NOT EXISTS for idem-7f3a with pay-81723, the replicas agree "
        "with Paxos that the key is absent and reply applied True. Retry 2 sends the same claim with pay-81799, and the "
        "replicas reply applied False with the winner pay-81723.",
        [(("Retry 1", "Retry 1"), "sky"), (("Replicas", "Replicas"), "lilac"), (("Retry 2", "Retry 2"), "sky")],
        [("call", 0, 1, ("IF NOT EXISTS, pay-81723", "pay-81723")),
         ("note", 1, ("Paxos: key absent", "Paxos: absent"), "stone"),
         ("reply", 1, 0, ("[applied] True", "True")),
         ("call", 2, 1, ("IF NOT EXISTS, pay-81799", "pay-81799")),
         ("reply*", 1, 2, ("False, winner pay-81723", "False, pay-81723"))], wide=wide)


FIG5 = figure(
    "The second claim of one key gets False and the id of the winner",
    "Two retries of one payment claim the key `idem-7f3a`, from the top to the bottom.",
    fig5(True), fig5(False),
    "Replies from the box below on the test Mac. The lab node has one replica, so the Paxos round has no network cost there.")

TRY5 = cql("in cqlsh", """
-- two retries of one payment claim the same idempotency key
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-7f3a', 'pay-81723') IF NOT EXISTS;
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-7f3a', 'pay-81799') IF NOT EXISTS;

-- the same two writes as plain inserts: both succeed, and the last one wins
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-c400', 'pay-81723');
INSERT INTO payments.idempotency_keys (idem_key, payment_id) VALUES ('idem-c400', 'pay-81799');
SELECT idem_key, payment_id FROM payments.idempotency_keys WHERE idem_key = 'idem-c400';
""")

EXP5 = """```text
 [applied]
-----------
      True

 [applied] | idem_key  | payment_id
-----------+-----------+------------
     False | idem-7f3a |  pay-81723

 idem_key  | payment_id
-----------+------------
 idem-c400 |  pay-81799
```

The plain inserts gave no reply line and no error. Stop Cassandra when you are done: `docker compose -f env/cassandra.yml down -v`."""

L = {
 "id": "model-05",
 "format": 2,
 "title": "Wide-column stores with Cassandra",
 "minutes": 65,
 "goal": "By the end, you can read a Cassandra table as sorted partitions and say what an update and a delete leave on disk. You can find a tombstone storm in a trace, and pick the tool for a question that the key cannot answer.",
 "before": [
  {"id": "model-02", "idea": "In Cassandra you write one table for each question of the app, and CQL refuses a query that the key cannot answer."},
  {"id": "model-01", "idea": "Bigtable keeps writes in memory, writes them to sorted files that never change, and merges the files later."}
 ],
 "warmup": {
  "q": "A worker keeps the waiting payouts of shop M-0042 as rows of one Cassandra partition, and deletes each row when the payout is paid. After 1,990 deletes, 10 payouts wait. What does the read of the next 10 report?",
  "options": ["10 live rows, because a deleted row is gone",
              "10 live rows and 1,990 tombstones",
              "An error, because the partition holds deleted rows",
              "10 live rows after the next flush, 2,000 before it"],
  "answer": 1,
  "why": "On the test Mac, the trace of `TombstoneDemo.kt` said `Read 10 live rows and 1990 tombstone cells`. Each delete wrote a tombstone, the tombstones stay for 10 days, and a read from the start of the partition steps over each one. Past 100,000 the read fails."
 },
 "sections": [
  {"h": "A table is a map of partitions, each a sorted list of rows", "body": S0, "figure": FIG0,
   "refs": [{"title": "Apache Cassandra 5.0: data modeling introduction (partition size guideline)", "url": DOC + "developing/data-modeling/intro.html", "kind": "docs"}],
   "try": {"title": "Watch a write land in its sorted place", "minutes": 4,
    "steps": ["From the `labs` folder, start Cassandra 5.0.9: `docker compose -f env/cassandra.yml up -d --wait`. On the test Mac it took 59 seconds.",
              "Load the tables: `docker compose -f env/cassandra.yml exec cassandra cqlsh -f /sfz/nosql-02-payments.cql`.",
              "Open cqlsh: `docker compose -f env/cassandra.yml exec cassandra cqlsh`. Run the box.",
              "Before query 3, say the order of its rows. Leave Cassandra on for the next boxes."],
    "code": TRY0, "expect": EXP0}},
  {"h": "Every write adds and nothing is edited: commit log, memtable, SSTable", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Cassandra 5.0: Unified Compaction Strategy", "url": DOC + "managing/operating/compaction/ucs.html", "kind": "docs"}],
   "try": {"title": "See the pieces that a write leaves on disk", "minutes": 5,
    "steps": ["Run the commands of the box from the `labs` folder, one block at a time.",
              "Compare the two `WRITETIME` values: they belong to two cells of one row.",
              "Read the dump of each SSTable, and find each part of pay-81723."],
    "code": TRY1, "expect": EXP1}},
  {"h": "Why a delete is a write too: tombstones, TTL and zombies", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Cassandra 5.0: tombstones (gc_grace_seconds, zombies)", "url": DOC + "managing/operating/compaction/tombstones.html", "kind": "docs"}],
   "try": {"title": "Delete a row and let a key expire", "minutes": 3,
    "steps": ["In cqlsh, run blocks 1 to 3 of the box.",
              "Wait 10 seconds. Then run block 4.",
              "Find the word `tombstone` in each trace."],
    "code": TRY2, "expect": EXP2}},
  {"h": "The tombstone storm: a partition used as a queue", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Cassandra 5.0: tombstones", "url": DOC + "managing/operating/compaction/tombstones.html", "kind": "docs"}],
   "try": {"title": "Fill a partition with tombstones", "minutes": 5,
    "steps": ["Read `TombstoneDemo.kt` in `labs/nosql/src/demo`. Say how many tombstones the read of the next 10 meets.",
              "From the `labs` folder, run `./gradlew :nosql:demo -Pmain=sfz.model.l05.demo.TombstoneDemoKt`.",
              "In cqlsh, run the box: the read that starts after the last paid id.",
              "Optional, about 10 seconds: run the demo again with `-Pargs=101000` at the end."],
    "code": TRY3, "expect": EXP3}},
  {"h": "Questions the key cannot answer: ALLOW FILTERING and SAI indexes", "body": S4,
   "no_figure": "The two traces are the figure of this part: they are code, and the box prints them. A drawing would repeat the trace lines.",
   "refs": [{"title": "Apache Cassandra 5.0: CQL data manipulation (ALLOW FILTERING)", "url": DOC + "developing/cql/dml.html", "kind": "docs"},
            {"title": "Apache Cassandra 5.0: SAI concepts", "url": DOC + "developing/cql/indexing/sai/sai-concepts.html", "kind": "docs"}],
   "try": {"title": "Filter, then index", "minutes": 3,
    "steps": ["In cqlsh, run block 1. Say how many rows the node reads to return 2.",
              "Run block 2. Wait 5 seconds, because the index builds in the background.",
              "Run block 3, and compare the two `Read` lines."],
    "code": TRY4, "expect": EXP4}},
  {"h": "Claim a key one time: lightweight transactions", "body": S5, "figure": FIG5,
   "refs": [{"title": "Apache Cassandra 5.0: CQL data manipulation (IF NOT EXISTS)", "url": DOC + "developing/cql/dml.html", "kind": "docs"}],
   "try": {"title": "Claim a key two times", "minutes": 2,
    "steps": ["In cqlsh, run the two claims of `idem-7f3a`. Guess the reply of the second claim first.",
              "Run the two plain inserts of `idem-c400` and the read.",
              "Stop Cassandra: `docker compose -f env/cassandra.yml down -v`."],
    "code": TRY5, "expect": EXP5}}
 ],
 "analogy": "The partition is the statement of one bank account: its lines are sorted by date, and you read this morning from one place. A clerk never rubs out a line. A change is a new line with a time on it, and a cancelled payment gets a \"void\" line that points to it. That void line is a tombstone.\n\nThe picture breaks in two places. A bank keeps void lines forever, and Cassandra drops a tombstone after 10 days. A bank also orders lines by its own clock, and Cassandra trusts the clock of each client, so a fast clock wins.",
 "in_your_world": "You meet these rules in each service that writes events to Cassandra or ScyllaDB: a payment history, a device log, a chat. Read `nodetool tablestats` for the tombstones that each read meets, and search the server log for `tombstone_warn_threshold`. A job table that the code deletes from is the usual cause. Before a new table goes live, multiply the write rate of the busiest key by the time that its partition key stays the same.",
 "mistake": "The usual mistake is to keep a list of jobs in one partition and delete each job when it is done. The reads get slow, then fail past 100,000 tombstones, and nothing fails at write time. Keep the queue in a log such as Kafka. Or put a time bucket in the partition key, start each read after the last handled id, and let old buckets expire with a TTL.",
 "compare": {
  "title": "One status change: PostgreSQL finds the row, Cassandra adds a piece",
  "a": {"label": "PostgreSQL: find the row, then write", "lang": "sql", "title": "psql",
        "src": "BEGIN;\nUPDATE payment SET status = 'CAPTURED' WHERE payment_id = 'pay-81723';\n-- PostgreSQL finds the page that holds the row and reads it into memory,\n-- writes a new version of the row and marks the old one dead.\nCOMMIT;"},
  "b": {"label": "Cassandra: append, merge later", "lang": "text", "title": "sstabledump of two SSTables",
        "src": "UPDATE payments.payments_by_account SET status = 'CAPTURED' WHERE ...;\n\n== nb-1-big-Data.db  (the first insert, unchanged)\n'pay-81723' | [amount_minor=2500 ts=1797750044632252], ..., [status=AUTHORIZED ts=1797750044632252]\n== nb-2-big-Data.db  (the update: one cell)\n'pay-81723' | [status=CAPTURED ts=1797750046304590]\n\n-- a read merges the two pieces; compaction writes one merged row"},
  "note": "PostgreSQL finds the row before it writes, so an update can say \"0 rows\" and an insert can fail on a duplicate key. Cassandra reads nothing before a write. It adds the new cell with its timestamp, and the old cell stays until compaction. That makes writes cheap and steady, and it makes a delete a marker, not an erase."
 },
 "worked": {
  "title": "Redesign the payout queue so that no read meets a tombstone",
  "steps": [
   {"say": "Write the access patterns first. The worker asks for the oldest waiting payouts of one shop. A busy shop has 30,000 payouts a day.", "lang": "text",
    "code": "P1  next waiting payouts of a shop, oldest first    each second\nvolume: 30,000 payouts a day for M-0042"},
   {"say": "Count what the queue design leaves. Each paid payout is a tombstone for 10 days, at the front of the partition.", "lang": "text",
    "code": "PRIMARY KEY ((merchant_id), payout_id)       -- delete when paid\n\nafter 1 day:   30,000 tombstones in front of the live rows\nafter 4 days:  120,000 -> above tombstone_failure_threshold (100000): P1 fails"},
   {"say": "Stop the deletes. Put the hour in the partition key, keep the state as a column, and let each row expire after 7 days (604,800 seconds). Time-window compaction drops a file of expired rows in one piece.", "lang": "sql",
    "code": "CREATE TABLE payments.payouts_by_merchant_hour (\n    merchant_id  text,\n    hour         timestamp,\n    payout_id    timeuuid,\n    status       text,\n    amount_minor bigint,\n    PRIMARY KEY ((merchant_id, hour), payout_id)\n) WITH default_time_to_live = 604800\n  AND compaction = {'class': 'TimeWindowCompactionStrategy',\n                    'compaction_window_unit': 'DAYS', 'compaction_window_size': 1};"},
   {"say": "The worker keeps its place: the hour and the last payout id that it handled. Each read starts after that id. A `timeuuid` sorts in time order. On the test Mac, two payouts came back with `TTL(status)` 604800.", "lang": "sql",
    "code": "SELECT payout_id, status, amount_minor, TTL(status) FROM payments.payouts_by_merchant_hour\nWHERE merchant_id = 'M-0042' AND hour = '2026-11-07 09:00:00+0000'\n  AND payout_id > minTimeuuid('2026-01-01 00:00+0000')   -- the last id handled\nLIMIT 10;\n\n payout_id                            | status  | amount_minor | ttl(status)\n 41b69850-fc43-11f1-9a66-43aaaf4a10d8 | WAITING |          500 |      604800\n 41b6bf60-fc43-11f1-9a66-43aaaf4a10d8 | WAITING |          700 |      604800"},
   {"say": "A paid payout is an update of one cell, not a delete. The partition of one hour holds at most one hour of payouts: 1,250 at 30,000 a day.", "lang": "sql",
    "code": "UPDATE payments.payouts_by_merchant_hour SET status = 'PAID'\nWHERE merchant_id = 'M-0042' AND hour = '2026-11-07 09:00:00+0000' AND payout_id = ?;"}
  ]
 },
 "lab": {
  "title": "Build one Cassandra table: sorted partitions, SSTables, tombstones and compaction",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/model/l05/WideColumnTable.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker: the lab is a small Kotlin model of one table. On the test Mac, all 12 tests failed.",
   "Read `WideColumnTable.kt`. `insert`, `delete`, `flush` and `repairFrom` are given. Each `Version` is a full row with one timestamp; real Cassandra keeps one for each cell.",
   "Write `filteringReason` from rules 1 to 5 of its KDoc. The messages are the messages of Cassandra from the first box.",
   "Write `mergedPartition` (the newest version of each row across the SSTables and the memtable), then `select`. Run the tests.",
   "Write `compact`. The last test is the zombie: a tombstone dropped before repair lets the deleted row come back."
  ],
  "hints": [
   "Rule 1 is one line: `if (!q.where.keys.containsAll(key.partitionKey)) return ALLOW_FILTERING`.",
   "In `mergedPartition`, use `newer(version, old)`, not `>` on timestamps: on a tie, the tombstone wins.",
   "In `compact`, `v.deadSince(now)` is null for a live row. Drop a row when `deadSince + gcGraceSeconds <= now`."
  ],
  "done_when": "All 12 tests in `WideColumnTableTest` pass."
 },
 "drill": {
  "title": "Claim a key one time, and follow a delete to the end",
  "minutes": 5,
  "prompt": "Close the lesson. Write the CQL table for idempotency keys. Write the statement that claims a key one time and expires after 24 hours, and the reply when the key is taken. Then list what occurs to a row from `DELETE` until it is gone from disk.",
  "answer": {"lang": "sql",
   "src": "CREATE TABLE payments.idempotency_keys (\n    idem_key   text PRIMARY KEY,\n    payment_id text\n);\n\nINSERT INTO payments.idempotency_keys (idem_key, payment_id)\nVALUES ('idem-7f3a', 'pay-81723')\nIF NOT EXISTS USING TTL 86400;\n\n--  [applied] | idem_key  | payment_id      when the key is taken,\n--      False | idem-7f3a |  pay-81723      the reply holds the winner\n\n-- a DELETE, from start to end:\n-- 1. a tombstone with the timestamp of the delete goes to the commit log and the memtable of each replica\n-- 2. each read meets it, and it hides each older version of the row\n-- 3. flushes and compactions keep it for gc_grace_seconds (864000, 10 days)\n-- 4. repair copies it to a replica that missed it, inside those 10 days\n-- 5. after that, the next compaction of its file drops the tombstone and the row"}
 },
 "recap": [
  "The partition key gives a token that picks the replicas, and the clustering columns sort the rows, so a time window is one slice.",
  "Each write goes to the commit log, the memtable and then an SSTable that never changes, and a read merges the pieces by timestamp.",
  "A delete or an expired TTL is a tombstone, kept for 10 days so that repair copies the delete and not the old row.",
  "A partition used as a queue fills with tombstones, and a read fails past 100,000, so start each read after the last handled id.",
  "`ALLOW FILTERING` reads each row of the table, and an SAI index reads only the matching rows but still asks each range.",
  "`IF NOT EXISTS` claims a key one time with a Paxos round, and a plain insert of the same key lets the last write win."
 ],
 "quiz": [
  {"q": "Table `payments_by_account` has `PRIMARY KEY ((account_id), created_at, payment_id)`. Which query reads one slice of one partition?",
   "options": ["`WHERE account_id = 'A-1001' AND created_at >= '2026-11-07'`",
               "`WHERE created_at >= '2026-11-07' ALLOW FILTERING`",
               "`WHERE account_id = 'A-1001' AND payment_id = 'pay-81723'`",
               "`WHERE status = 'FAILED'`"],
   "answer": 0,
   "why": "It gives the partition key with `=` and a range on the first clustering column. Without the account there is no token. `payment_id` alone skips `created_at`, and Cassandra refuses it with the message of the first box. `status` is not in the key."},
  {"q": "Two services set the status of pay-81723 one second apart, first to CAPTURED and then to VOIDED, with plain `UPDATE`s through the Java driver. The clock of the second service is 3 seconds slow. What does a read return?",
   "options": ["VOIDED, because Cassandra applies writes in the order that they arrive",
               "CAPTURED, because its cell has the higher timestamp",
               "An error, because two updates changed one cell",
               "Both values, for the app to choose"],
   "answer": 1,
   "why": "The driver stamps each statement with the clock of its client. The VOIDED cell has a timestamp 2 seconds older than the CAPTURED cell, so last write wins keeps CAPTURED, with no error. Cassandra never returns two versions."},
  {"q": "Why does Cassandra write a tombstone for a delete, and not erase the row on each replica?",
   "options": ["Because an erase rewrites the full SSTable at once",
               "So that a delete can be undone inside `gc_grace_seconds`",
               "So that repair cannot copy the row back from a replica that missed the delete",
               "Because a tombstone makes the next read faster"],
   "answer": 2,
   "why": "A replica that was down still has the row. Without a marker, repair sees the row there and copies it back. The tombstone is newer than the row, so it wins the merge, and repair copies the delete. A tombstone cannot be undone, and it makes reads slower."},
  {"q": "Support adds `CREATE INDEX ... ON payments_by_account (status) USING 'sai'` and queries `status = 'FAILED'` with no account. What did the trace of the test Mac show?",
   "options": ["One partition read, because the index stores the token of each row",
               "The same work as `ALLOW FILTERING`: 6 live rows read",
               "An error, because an SAI query needs the partition key",
               "Requests on 17 ranges, and 2 live rows read through the index"],
   "answer": 3,
   "why": "The index lets each node read only the matching rows: `Read 2 live rows and 0 tombstone cells`. Any node can hold a FAILED payment, so the trace still says `Submitting range requests on 17 ranges`."},
  {"q": "A Cassandra table stands for a job table, and the code deletes each job when it is done. Which earlier design avoids the tombstones?",
   "options": ["A read that starts at the first row of the partition",
               "A write path that reads the row before it writes",
               "A log, such as Kafka, where a read deletes nothing",
               "A larger `tombstone_failure_threshold`"],
   "answer": 2,
   "why": "The lesson \"Why other data models exist\" showed the log: readers keep their own position, and nothing is deleted when a job is read. A higher threshold only moves the failure. A read from the start meets each tombstone.",
   "from": "model-01"}
 ],
 "terms": [
  {"term": "Partition", "plain": "All rows with the same partition key, stored together and sorted by the clustering columns, on each replica of the key."},
  {"term": "Clustering columns", "plain": "The columns of the primary key after the partition key. They give the order of the rows in a partition."},
  {"term": "Memtable", "plain": "A sorted table of recent writes in memory. A flush writes it to disk as an SSTable."},
  {"term": "SSTable", "plain": "A sorted file of rows on disk that never changes. Compaction merges several into one."},
  {"term": "Upsert", "plain": "A write that adds a missing row and overwrites the named columns of an existing row. Each Cassandra INSERT and UPDATE is one."},
  {"term": "Tombstone", "plain": "A marker with a timestamp that says that a row or a cell was deleted or expired. It stays for gc_grace_seconds."},
  {"term": "Storage-attached index (SAI)", "plain": "The index of Cassandra 5.0 for a column outside the key. Each node indexes its own data."},
  {"term": "Lightweight transaction (LWT)", "plain": "A write with a condition, such as IF NOT EXISTS, that the replicas agree on with Paxos before they apply it."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"A delete in Cassandra is fast. We keep the waiting payouts in a table and delete each one when it is paid.\" Explain what a delete writes, why, and what this design does to the reads of the worker after some days.",
  "answer": "A delete writes a tombstone, a marker with a timestamp, on the normal write path. That is why it is fast. It must be a write, because the row has replicas: if the replicas that saw the delete erased the row, repair could copy it back from a replica that was down. Cassandra keeps the tombstone for gc_grace_seconds, 10 days by default. In a queue partition, each paid payout leaves a tombstone in front of the live rows, and the read of the next 10 starts at the front. On the test Mac, after 1,990 deletes, that read met 1,990 tombstones. Past 100,000 the read fails, so a shop with 30,000 payouts a day fails in four days. I suggest Kafka for the queue, or a table with the hour in the partition key, a TTL, and a read that starts after the last handled id."
 },
 "deeper": {
  "minutes": 10,
  "body": "The image of Cassandra 5.0.9 has two settings files. The default `cassandra.yaml` sets `storage_compatibility_mode: CASSANDRA_4`, so a cluster that comes from 4.x keeps writing files that 4.x can read. That is why the files of the boxes are named `nb-...-big-...`. The file `cassandra_latest.yaml` in the same image turns on the newer formats of 5.0: trie memtables, the BTI SSTable format and UCS.\n\nTwo tools of 5.0 help with the rules of this lesson. `sstablepartitions` lists the largest partitions of an SSTable, so you find the account that broke the size guideline. `sstablemetadata` prints an estimate of the tombstones in each file that compaction can drop.\n\nMaterialized views keep the extra tables of \"one table per question\" up to date for you. The Cassandra docs still mark them experimental, and most teams write the extra tables from the app, often in a logged batch. A logged batch promises that all its statements are applied in the end, but a reader can see one table changed before the other.\n\nScyllaDB speaks CQL and runs the same data model on an engine in C++. The tables and the queries of this lesson work there too.\n\nThe lessons \"Inside a Cassandra cluster\" and \"Setting up and running a Cassandra cluster\" open the ring, gossip and repair."
 },
 "sources": [
  {"title": "Apache Cassandra 5.0 documentation: data modeling introduction", "url": DOC + "developing/data-modeling/intro.html"},
  {"title": "Apache Cassandra 5.0 documentation: CQL data manipulation (ALLOW FILTERING, IF NOT EXISTS, TTL)", "url": DOC + "developing/cql/dml.html"},
  {"title": "Apache Cassandra 5.0 documentation: tombstones", "url": DOC + "managing/operating/compaction/tombstones.html"},
  {"title": "Apache Cassandra 5.0 documentation: Unified Compaction Strategy", "url": DOC + "managing/operating/compaction/ucs.html"},
  {"title": "Apache Cassandra 5.0 documentation: SAI concepts", "url": DOC + "developing/cql/indexing/sai/sai-concepts.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/model05_stage.py)
from model05_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-05.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print("wrote", out)
