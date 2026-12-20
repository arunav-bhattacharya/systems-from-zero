"""Lesson stream-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/stream01.py

The running example: payment `pay-981` (account `acct-17`, 4000 cents) in the table `payment` of PostgreSQL 18,
and its copy in a search index. A capture and a refund race on it. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max), or from a source that the text names. The runs are listed in
brief/retrofit/stream-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, bars, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()


def kt_part(path, start, end):
    """Lines of a Kotlin file of the lab, from the line that starts with `start` to the line that starts with `end`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(start))
    j = next(k for k, l in enumerate(lines) if k > i and l.strip().startswith(end))
    body = "\n".join(l[4:] if l.startswith("    ") else l for l in lines[i:j + 1])
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": body + "\n", "file": path}


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


PG = "https://www.postgresql.org/docs/18/"
MORLING = "https://www.morling.dev/blog/insatiable-postgres-replication-slot/"
DBZ = "https://debezium.io/documentation/reference/stable/connectors/postgresql.html"
UP = "docker compose -f env/kafka.yml --profile cdc"

# ------------------------------------------------------------------ part 1 (the video "dual-writes" sits here)
S0 = """A dual write sends one change to two systems from your own code, one after the other. Two requests that race can leave the two systems different for good, and each call succeeds.

The example of this lesson is one card payment, `pay-981`. It is a row of the table `payment` in PostgreSQL 18. Support staff search a copy of the table in a search index, such as OpenSearch. The status goes from `AUTHORIZED` to `CAPTURED`, and then maybe to `REFUNDED`.

The payment code of the lab writes the database, and then the index:

```kotlin
fun setStatus(db: Connection, index: SearchIndex, id: String, status: String, between: () -> Unit = {}) {
    // UPDATE payment SET status = ? WHERE id = ?   (autocommit: committed here)
    between()
    index.setStatus(id, status)
}
```

Two requests for `pay-981` arrive at the same time, each on its own thread. The capture client sets `CAPTURED`, and the refund client sets `REFUNDED`. The capture client commits its UPDATE, and then it stops, for example in a garbage collection pause. In that gap, the refund client writes the database and the index. Then the capture client writes the index.

The database says `REFUNDED`, and the index says `CAPTURED`. No call failed, so no retry runs and no log line shows it. The index stays wrong until `pay-981` changes again, and that can be never. The lab test `two clients racing leave the database and the index different, and nothing fails` forces this order with two latches, and it passed on the test Mac.

A crash opens a second gap. If the program dies between the two lines, the database has the change and the index never gets it. After a restart, nothing in the program knows that it owes a write.

Both faults have one root. Each system applies the writes in the order that they reach it, and nothing makes the two orders the same.

Next action: do the box below on paper before you read its answer."""

def fig0(wide):
    return sequence(
        "Sequence with four parties: the capture client writes CAPTURED to PostgreSQL and pauses. The refund client writes "
        "REFUNDED to PostgreSQL and to the index. Then the capture client writes CAPTURED to the index. PostgreSQL ends "
        "REFUNDED and the index ends CAPTURED.",
        [(("Capture client", "Capture"), "sky"), (("Refund client", "Refund"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), ("Index", "lilac")],
        [("call", 0, 2, ("UPDATE: CAPTURED", "db: CAPTURED")), ("note", 0, "pause", "stone"),
         ("call", 1, 2, ("UPDATE: REFUNDED", "db: REFUNDED")), ("call", 1, 3, ("index: REFUNDED", "index: REFUNDED")),
         ("call*", 0, 3, ("index: CAPTURED", "index: CAPTURED")),
         ("note", 2, "REFUNDED", "lilac"), ("note", 3, "CAPTURED", "lilac")], wide=wide)

FIG0 = figure(
    "Each write succeeds, and the two stores disagree",
    "The four writes of the race on `pay-981`, from the top to the bottom.",
    fig0(True), fig0(False),
    "The order that the lab test `DualWriteTest` forces with two latches. It passed on the test Mac with no exception.")

# ------------------------------------------------------------------ part 2
S1 = """Give the data one writer, and make each other store a follower of its log. Then only one system picks the order.

Why not one transaction across the database and the index? Two-phase commit, from the lesson on atomic commit across machines, needs a prepare step on each participant. The OpenSearch document APIs are index, get, update, delete, bulk and a few more, and none of them prepares. Even with one, each payment keeps its row lock while it waits for the index, and an index outage stops each payment.

A database already solves this for its own copies. The leader takes each write, decides the order, and writes it to a log. Each follower applies the log in that order, so two followers of one log end in the same state. Do the same across products:

1. Choose one system of record: the store whose data counts as the truth. Here it is PostgreSQL.
2. The payment code writes only to PostgreSQL.
3. The index, a cache and a report warehouse read the committed changes in commit order. Each one keeps a bookmark: the position of the last change that it applied.

Now the race goes to the database, and the database settles it. The capture holds the row lock of `pay-981` until it commits, so the refund waits. The box shows the wait. On the test Mac, the refund UPDATE in terminal 2 returned only after `COMMIT` in terminal 1, and the table ended `REFUNDED`.

The price is lag. The index hears of each change after the commit. A shop that refunds a payment and searches at once can see the old status until the follower applies the refund. The lesson "When followers lag: read-your-writes, monotonic reads and consistent prefix" has the fixes. Lag ends when the follower catches up. The split of the dual write never ends.

Next action: start the database of the box, and run the race in two terminals."""

def writers(follower):
    def draw(s, x, y):
        s.card(x + 95, y + 4, 130, 36, "Payment code", "sky")
        s.card(x + 4, y + 82, 124, 36, "PostgreSQL", "lilac")
        s.card(x + 192, y + 82, 124, 36, "Index", "lilac")
        s.line(x + 130, y + 42, x + 82, y + 78, "ln", True)
        if follower:
            s.card(x + 98, y + 150, 124, 36, "Follower", "acc")
            s.line(x + 70, y + 120, x + 108, y + 146, "ln-r", True)
            s.line(x + 212, y + 146, x + 246, y + 122, "ln", True)
            s.text(x + 160, y + 212, "one order: the log of PostgreSQL", "cap sm mute")
        else:
            s.line(x + 190, y + 42, x + 238, y + 78, "ln", True)
            s.text(x + 160, y + 212, "two orders: one for each store", "cap sm mute")
    return draw

L1 = ("Two versions of one payment system. With a dual write, the payment code sends each change to PostgreSQL and to "
      "the index, so each store picks its own order. With a follower, the payment code writes only to PostgreSQL, and a "
      "follower reads the log of PostgreSQL and writes the index in that one order.")
FIG1 = figure(
    "One writer gives one order to all copies",
    "Who writes each store. A solid arrow is a write, and the dashed arrow is a read of the log.",
    compare(L1, 220, ("Dual write", writers(False)), ("One writer and a follower", writers(True))),
    compare(L1, 220, ("Dual write", writers(False)), ("One writer and a follower", writers(True)), wide=False),
    "The follower is the class `ChangeFollower` of the lab. It is the only program that writes the index.")

TRY1 = psql("psql, two terminals", f"""
-- setup, terminal 1
INSERT INTO payment (id, account, amount, status) VALUES
  ('pay-981', 'acct-17', 4000, 'AUTHORIZED'),
  ('pay-982', 'acct-42', 1250, 'AUTHORIZED');
SELECT * FROM pg_create_logical_replication_slot('search_index', 'test_decoding');

-- terminal 1: the capture client
BEGIN;
UPDATE payment SET status = 'CAPTURED' WHERE id = 'pay-981';

-- terminal 2: the refund client (it waits for the row lock)
\\timing on
UPDATE payment SET status = 'REFUNDED' WHERE id = 'pay-981';

-- terminal 1
COMMIT;
SELECT id, status FROM payment ORDER BY id;
""")

# ------------------------------------------------------------------ part 3
S2 = """Read the log that the database already keeps, and turn it into row changes for other systems. That is change data capture (CDC).

PostgreSQL writes each change to its write-ahead log (WAL) before it changes the data files. Each place in the WAL has a log sequence number (LSN), such as `0/1C2FE08`, and a larger LSN is later. The lesson "Replication logs: statements, WAL and logical rows" turned the WAL into rows with logical decoding. It has three parts:

- The setting `wal_level = logical` writes enough detail to rebuild each changed row.
- A logical replication slot records how far one reader got. PostgreSQL keeps each WAL record that the slot still needs.
- An output plugin turns WAL records into changes. `test_decoding` prints text, and `pgoutput` is the binary format of logical replication and of Debezium.

The box reads the slot after the race. On the test Mac, the slot listed transaction 768 (`CAPTURED`) and then transaction 769 (`REFUNDED`). Each transaction came out as BEGIN, its row and COMMIT, in commit order. Each row carried each column, not only the status. The lab test `inserts and deletes arrive, rolled-back transactions and other tables don't` checks that a rolled-back transaction never comes out. It passed on the test Mac.

A follower peeks at the slot, applies each committed transaction to the index, and then confirms the LSN of the last COMMIT. The confirm tells PostgreSQL that it can recycle that WAL.

Most teams do not write the follower. Debezium is a set of open-source connectors that read the logs of PostgreSQL, MySQL, MongoDB and other databases. Each connector gives one shape of change event: the row before, the row after, the kind of change, and the position in the source log. The lab environment pins the image `quay.io/debezium/connect:3.7.1.Final`. The lesson "Schemas, Connect and change data capture" runs it.

Next action: peek at the slot, and find the LSN of each COMMIT."""

def fig2(wide):
    return sequence(
        "Sequence with four parties: the payment code sends the refund UPDATE and COMMIT to PostgreSQL. The follower peeks at "
        "the slot, and PostgreSQL returns BEGIN 769, the row and COMMIT 769. The follower puts pay-981 REFUNDED into the "
        "index. Then it confirms the LSN of the COMMIT to PostgreSQL.",
        [(("Payment code", "Payment"), "sky"), (("PostgreSQL", "Postgres"), "lilac"), ("Follower", "mint"), ("Index", "lilac")],
        [("call", 0, 1, ("UPDATE, COMMIT 769", "COMMIT")), ("note", 1, ("WAL and slot", "WAL, slot"), "lilac"),
         ("call", 2, 1, ("peek the slot", "peek")), ("reply", 1, 2, ("BEGIN, row, COMMIT", "769")),
         ("call", 2, 3, ("put pay-981", "put")), ("call*", 2, 1, ("confirm 0/1C2FEE8", "confirm"))], wide=wide)

FIG2 = figure(
    "The follower confirms after the index has it",
    "One committed change, from the payment code to the index, from the top to the bottom.",
    fig2(True), fig2(False),
    "The order of `ChangeFollower.poll` in the lab. A crash before the confirm gives the change again, never a loss.")

TRY2 = psql("psql", """
SELECT lsn, xid, data FROM pg_logical_slot_peek_changes('search_index', NULL, NULL);
""")

# ------------------------------------------------------------------ part 4
S3 = """Create the slot first, then copy the table. In the other order, a write that commits between the two steps is lost.

A new follower needs each row, not only the changes from today. The WAL does not go back to the start, because PostgreSQL recycles old WAL that no slot needs. So the follower copies the table, and then it applies the changes after the copy.

Take the wrong order. The copy runs at 10:00:00, and the slot is created at 10:00:05. A refund commits at 10:00:02. The copy does not have it, and the slot does not exist yet when it commits. The index shows the old status until `pay-981` changes again.

With the slot first, PostgreSQL keeps each change from the moment the slot exists. A write during the copy is in the slot for sure, and maybe also in the copy. Two copies of one change do no harm, because each change carries the full row: `pay-981` is `REFUNDED`, 4000, `acct-17`. A second apply writes the same values. The lab method `bootstrap` does this, and its test `writes committed while the index is being built are not lost` passed on the test Mac.

Debezium does the same at its first start. In the default `snapshot.mode = initial`, it sends each row as a read event (`op` is `r`), and then it follows the slot. The Debezium docs also give incremental snapshots: the table goes in chunks by primary key, while the stream continues.

Changes can also come twice for another reason. The PostgreSQL docs say that a slot saves its position only at a checkpoint. After a crash, the slot can go back and send recent changes again. A follower can also crash after it applied a change and before it confirmed it. So CDC is at-least-once: each change arrives, and some arrive two times.

The fix is the bookmark. Store the commit LSN of the last applied transaction with the data, and skip each transaction at or before it. The box shows that a peek uses up nothing until the follower confirms.

Next action: peek at the slot two times, and compare the two results."""

def order(slot_first):
    def draw(s, x, y):
        steps = (["create the slot", "refund commits", "copy the table"] if slot_first
                 else ["copy the table", "refund commits", "create the slot"])
        for k, t in enumerate(steps):
            hue = ("acc" if (k == 1 and not slot_first) else "mint" if k == 1 else "stone")
            s.card(x + 70, y + 4 + k * 52, 180, 36, f"{k + 1}  {t}", hue)
            if k:
                s.line(x + 160, y + k * 52 - 10, x + 160, y + k * 52, "ln", True)
        s.text(x + 160, y + 172, "refund in the slot, maybe in the copy" if slot_first else "refund in neither: lost",
               "cap sm mute")
    return draw

L3 = ("Two orders of one start. Copy first, then refund, then slot: the refund is in neither. Slot first, then refund, "
      "then copy: the refund is in the slot, and maybe also in the copy.")
FIG3 = figure(
    "Slot first, then copy, or a write is lost",
    "Three events in time, from the top to the bottom, in two orders.",
    compare(L3, 180, ("Copy first", order(False)), ("Slot first", order(True))),
    compare(L3, 180, ("Copy first", order(False)), ("Slot first", order(True)), wide=False),
    "The rule of `ChangeFollower.bootstrap` in the lab. Debezium's initial snapshot follows the same rule.")

TRY3 = psql("psql", """
SELECT lsn, xid, left(data, 60) AS data FROM pg_logical_slot_peek_changes('search_index', NULL, NULL);
SELECT slot_name, confirmed_flush_lsn FROM pg_replication_slots;

SELECT * FROM pg_replication_slot_advance('search_index',
  (SELECT max(lsn) FROM pg_logical_slot_peek_changes('search_index', NULL, NULL)));
SELECT count(*) FROM pg_logical_slot_peek_changes('search_index', NULL, NULL);

UPDATE payment SET amount = 1300 WHERE id = 'pay-982';
SELECT lsn, xid, left(data, 60) AS data FROM pg_logical_slot_peek_changes('search_index', NULL, NULL);
""")

# ------------------------------------------------------------------ part 5
S4 = """Watch each slot, because a slot that nobody reads keeps WAL until the disk is full. PostgreSQL cannot delete WAL that a slot has not confirmed, also when the reader is gone.

On the test Mac, a slot with no reader kept 9.4 MB of WAL after 50,000 small inserts. It kept 18.7 MB after 100,000 and 37.6 MB after 200,000. Three runs gave the same sizes to 0.1 MB. After the slot moved past a checkpoint, it kept 176 bytes.

An idle database is not safe. Gunnar Morling, a developer of Debezium, describes a slot on Amazon RDS with no writes to its tables. It filled a 200 GiB disk in less than two weeks. Not measured here. Source: his post "The insatiable Postgres replication slot". The cause:

- RDS writes a heartbeat to its internal database `rdsadmin` each 5 minutes.
- After `archive_timeout`, PostgreSQL starts a new WAL segment, and an RDS segment is 64 MB.
- The slot keeps each segment: about 18 GB a day in his estimate.

When `pg_wal` is full, the server stops, and each payment stops with it. The PostgreSQL docs add that a slot also holds back VACUUM, and in extreme cases forces a shutdown to prevent transaction ID wraparound. So run a slot as part of the database:

1. Measure it: `pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)` in `pg_replication_slots`. Morling suggests an alert above 100 MB.
2. Keep a quiet slot moving with a heartbeat: `SELECT pg_logical_emit_message(false, 'heartbeat', now()::text);`. Morling notes that `pgoutput` carries such messages from PostgreSQL 14.
3. Cap it. On the test Mac, `max_slot_wal_keep_size` showed `-1` (no limit) and `idle_replication_slot_timeout` showed `0` (off). Each cap trades a full disk for a broken slot, and the follower then needs a new copy.
4. Drop each slot that you do not need.

Next action: run the box, and read the column `retained` before and after the checkpoint."""

ROWS4 = [("50,000 inserts", 9.37, "9.4 MB", "lilac"), ("100,000 inserts", 18.73, "18.7 MB", "lilac"),
         ("200,000 inserts", 37.62, "37.6 MB", "lilac"), ("after confirm", 0.0002, "176 bytes", "mint")]
L4 = ("Bar chart of the WAL that one unread slot keeps: 9.4 MB after 50,000 inserts, 18.7 MB after 100,000, 37.6 MB "
      "after 200,000, and 176 bytes after the slot moved past a checkpoint.")
FIG4 = figure(
    "An unread slot keeps WAL for each write",
    "WAL that one slot with no reader keeps, in MB, after inserts into `payment`.",
    bars(ROWS4, 40, L4, 2), bars(ROWS4, 40, L4, 2, wide=False),
    "Three runs on the test Mac, PostgreSQL 18.7, the same sizes to 0.1 MB. The rows of the box are longer, so it shows 40 MB.")

TRY4 = psql("psql", """
INSERT INTO payment (id, account, amount, status)
SELECT 'bulk-' || g, 'acct-' || (g % 500), g, 'AUTHORIZED' FROM generate_series(1, 200000) g;

SELECT slot_name, active, wal_status,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) AS unconfirmed,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained
FROM pg_replication_slots;

SELECT * FROM pg_replication_slot_advance('search_index', pg_current_wal_lsn());
CHECKPOINT;
SELECT * FROM pg_replication_slot_advance('search_index', pg_current_wal_lsn());

SELECT slot_name, active, wal_status,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), confirmed_flush_lsn)) AS unconfirmed,
       pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) AS retained
FROM pg_replication_slots;
""")

FOLLOWER = f"{lab}/solution/kotlin/sfz/stream/l01/ChangeFollower.kt"

# ------------------------------------------------------------------ the record
L = {
 "id": "stream-01",
 "format": 2,
 "title": "Two systems, one truth: dual writes and change data capture",
 "minutes": 55,
 "goal": "By the end, you can show how a dual write leaves a database and its search index different with no error. You can also make the index follow the database log, with no lost or repeated change.",
 "before": [
  {"id": "repl-02", "idea": "Logical decoding turns the PostgreSQL WAL into row changes, and each change carries the values of the full row."},
  {"id": "txn-07", "idea": "Two-phase commit needs a prepare step on each participant, and each participant keeps its locks until phase 2."}
 ],
 "warmup": {
  "q": "A logical replication slot has no reader. You insert 200,000 small payment rows. How much WAL does PostgreSQL keep for the slot?",
  "options": ["None, because the slot has no reader", "About 40 KB, one record for each transaction",
              "About 40 MB", "About 4 GB, because a slot keeps whole tables"],
  "answer": 2,
  "why": "On the test Mac, the box of the last part showed `retained` 40 MB. The slot keeps each WAL record since its position, because a reader can come back. It frees the WAL only when a reader confirms."
 },
 "sections": [
  {"h": "A dual write splits the order", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kleppmann: Using logs to build a solid data infrastructure (or: why dual writes are a bad idea)", "url": "https://www.confluent.io/blog/using-logs-to-build-a-solid-data-infrastructure-or-why-dual-writes-are-a-bad-idea/", "kind": "read"}],
   "try": {"title": "Count the orders that break it", "minutes": 3,
    "steps": ["Each client makes two writes: the database first, then the index. Two clients give four writes.",
              "Write each order of the four writes in which each client keeps its own order.",
              "For each order, write the last status in the database and in the index. Count the orders where they differ."],
    "expect": "Six orders, and two of them differ. Capture database, refund database, refund index, capture index ends with `REFUNDED` in the database and `CAPTURED` in the index. Refund database, capture database, capture index, refund index ends with `CAPTURED` in the database and `REFUNDED` in the index. In the other four orders, the client that wrote the database last also wrote the index last. Nothing in the code makes that true. The timing makes it true most of the time, so the tests pass."}},
  {"h": "One writer, and the copies follow", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: explicit locking, row-level locks", "url": PG + "explicit-locking.html", "kind": "docs"},
            {"title": "OpenSearch: document APIs", "url": "https://docs.opensearch.org/latest/api-reference/document-apis/index/", "kind": "docs"}],
   "try": {"title": "Let the database settle the race", "minutes": 5,
    "steps": [f"From the `labs` folder, start PostgreSQL 18 with logical WAL: `{UP} up -d --wait postgres`.",
              f"Open psql: `{UP} exec postgres psql -U sfz -d payments`. Run the setup block.",
              "Open a second terminal with the same psql command. Run the capture block in terminal 1 and the refund block in terminal 2.",
              "Terminal 2 waits. Run `COMMIT;` and the SELECT in terminal 1, and watch terminal 2 finish."],
    "code": TRY1,
    "expect": "The slot starts at an LSN such as `0/1C2FD28`. Terminal 2 waits until the commit in terminal 1:\n\n```text\nUPDATE 1\nTime: 1897.261 ms (00:01.897)\n```\n\nThe time is the time that you took to commit. The table ends with the refund:\n\n```text\n   id    |   status\n---------+------------\n pay-981 | REFUNDED\n pay-982 | AUTHORIZED\n(2 rows)\n```"}},
  {"h": "Change data capture reads the WAL", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: logical decoding concepts", "url": PG + "logicaldecoding-explanation.html", "kind": "docs"},
            {"title": "Debezium: PostgreSQL connector", "url": DBZ, "kind": "docs"}],
   "try": {"title": "Read the race in the slot", "minutes": 3,
    "steps": ["Keep the database and terminal 1 of the box above.",
              "Write the order in which you expect the two transactions in the slot.",
              "Run the query, and find the BEGIN, the row and the COMMIT of each transaction."],
    "code": TRY2,
    "expect": "Six rows, the capture first (rows trimmed on the right):\n\n```text\n    lsn    | xid | data\n-----------+-----+---------------------------------------------------------------------\n 0/1C2FD60 | 768 | BEGIN 768\n 0/1C2FD60 | 768 | table public.payment: UPDATE: id[text]:'pay-981' account[text]:'acct-17' amount[bigint]:4000 status[text]:'CAPTURED' ...\n 0/1C2FE08 | 768 | COMMIT 768\n 0/1C2FE08 | 769 | BEGIN 769\n 0/1C2FE40 | 769 | table public.payment: UPDATE: id[text]:'pay-981' account[text]:'acct-17' amount[bigint]:4000 status[text]:'REFUNDED' ...\n 0/1C2FEE8 | 769 | COMMIT 769\n(6 rows)\n```\n\nThe two INSERTs of the setup are not there: they committed before the slot existed. Your LSNs and transaction ids can be different."}},
  {"h": "Start a copy: slot first, then copy", "body": S3, "figure": FIG3,
   "refs": [{"title": "Debezium: PostgreSQL connector, snapshots", "url": DBZ, "kind": "docs"}],
   "try": {"title": "Nothing leaves the slot until confirmed", "minutes": 3,
    "steps": ["Peek at the slot again. Write if you expect the two transactions to be there.",
              "Move the slot to the last LSN with `pg_replication_slot_advance`, as a follower does after it applied the changes.",
              "Count the changes, then commit one more UPDATE and peek again."],
    "code": TRY3,
    "expect": "The first peek gives the same six rows again, and `confirmed_flush_lsn` is still the start, `0/1C2FD28`. After the advance:\n\n```text\n  slot_name   |  end_lsn\n--------------+-----------\n search_index | 0/1C2FEE8\n\n count\n-------\n     0\n```\n\nThe new UPDATE comes out as one transaction:\n\n```text\n 0/1C2FEE8 | 770 | BEGIN 770\n 0/1C2FEE8 | 770 | table public.payment: UPDATE: id[text]:'pay-982' account[tex\n 0/1C2FF90 | 770 | COMMIT 770\n(3 rows)\n```"}},
  {"h": "An unread slot fills the disk", "body": S4, "figure": FIG4,
   "refs": [{"title": "Morling: The insatiable Postgres replication slot", "url": MORLING, "kind": "read"},
            {"title": "PostgreSQL 18: replication settings", "url": PG + "runtime-config-replication.html", "kind": "docs"}],
   "try": {"title": "Watch an unread slot keep WAL", "minutes": 4,
    "steps": ["Insert 200,000 rows while nobody reads the slot. Read `unconfirmed` and `retained`.",
              "Move the slot, run `CHECKPOINT`, and move it again. Read the two columns again.",
              f"Clean up: `SELECT pg_drop_replication_slot('search_index');`, then `{UP} down -v` from `labs`."],
    "code": TRY4,
    "expect": "```text\nINSERT 0 200000\n  slot_name   | active | wal_status | unconfirmed | retained\n--------------+--------+------------+-------------+----------\n search_index | f      | reserved   | 40 MB       | 40 MB\n```\n\nAfter the second advance:\n\n```text\n  slot_name   | active | wal_status | unconfirmed | retained\n--------------+--------+------------+-------------+-----------\n search_index | f      | reserved   | 0 bytes     | 176 bytes\n```\n\nPostgreSQL moves `restart_lsn` only to a point where a checkpoint wrote down the running transactions, so the first advance alone frees less. `wal_status = reserved` means that no cap applies."}}
 ],
 "analogy": "Picture the café notebook by the till, and a separate index binder at the support desk. With a dual write, each cashier writes the notebook and then walks to the binder. A cashier who stops for a phone call writes the binder last, with an old status. With CDC, one clerk copies each new line into the binder in line order, with a bookmark in the notebook. The picture breaks here: old pages only fill a shelf, but WAL that waits for a slot fills a disk and stops the database.",
 "in_your_world": "You meet a dual write in each handler that saves a row and then calls a search index, a cache or Kafka with `producer.send`. Search your code for a repository save that is followed by a second client call. On your PostgreSQL servers, run `SELECT slot_name, active, pg_size_pretty(pg_wal_lsn_diff(pg_current_wal_lsn(), restart_lsn)) FROM pg_replication_slots;`. A slot with `active = f` and a large size is a forgotten reader that fills the disk.",
 "mistake": "The usual mistake is to add retries to a dual write. Retries fix a call that failed, and the race of this lesson has no failed call, so nothing retries. The index stays wrong with no error. Remove the second write, and let a follower of the log write the index.",
 "compare": {
  "title": "A dual write, and the same change through a follower",
  "a": {"label": "Dual write", "lang": "kotlin", "title": "the program writes both stores",
        "src": "fun setStatus(id: String, status: String) {\n    db.update(\"UPDATE payment SET status = ? WHERE id = ?\", status, id)\n    // a pause here lets another client write both stores first\n    index.update(id, mapOf(\"status\" to status))\n}\n"},
  "b": {"label": "Follower of the log", "lang": "kotlin", "title": "the program writes PostgreSQL; a follower writes the index",
        "src": "fun setStatus(id: String, status: String) {\n    db.update(\"UPDATE payment SET status = ? WHERE id = ?\", status, id)   // the only write\n}\n\n// elsewhere, one follower for each index: ChangeFollower.poll() of the lab\n"},
  "note": "On the left, two writers each pick an order, and nothing ties the orders together. On the right, PostgreSQL is the only writer, and the follower applies its order. The follower adds a position in the log and a rule for repeats. It gives up freshness: the index is behind the table by the time that the follower takes."
 },
 "worked": {
  "title": "Turn a refund handler's dual write into a follower",
  "steps": [
   {"say": "Find the dual write. The refund handler saves the refund to PostgreSQL and then sends it to the search index. That is two writers, and a crash between the lines loses the index write.", "lang": "kotlin",
    "code": "refundRepository.save(refund)                               // PostgreSQL, committed\nsearchClient.index(\"refunds\", refund.id, refund.toDoc())    // a second system"},
   {"say": "Delete the second line. The handler now writes only to the system of record.", "lang": "kotlin",
    "code": "refundRepository.save(refund)"},
   {"say": "Start the follower: create the slot first, then copy the table. A change between the two steps is in the slot, and maybe also in the copy.", "lang": "sql",
    "code": "SELECT * FROM pg_create_logical_replication_slot('refund_index', 'pgoutput');\nSELECT id, payment_id, amount_minor, reason FROM refunds;"},
   {"say": "Follow the slot. Apply each committed transaction once, in commit order, keep the bookmark with the index, and confirm after the apply.", "lang": "text",
    "code": "for each transaction in the slot:\n    if commit LSN <= bookmark: skip      (sent again after a crash)\n    apply its rows, bookmark = commit LSN\nconfirm the bookmark"}
  ]
 },
 "lab": {
  "title": "Race a dual write, then make the index follow the log",
  "minutes": 12,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/stream/l01/DualWrite.kt", f"{lab}/main/kotlin/sfz/stream/l01/ChangeFollower.kt"],
  "run": "./gradlew :sql:test --tests 'sfz.stream.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. Testcontainers starts PostgreSQL 18 with `wal_level = logical`. On the test Mac, all 11 tests failed.",
   "In `DualWrite.kt`, write `race`: two threads and two `CountDownLatch` objects force the order of the KDoc. The 2 tests of `DualWriteTest` pass.",
   "In `ChangeFollower.kt`, write `poll` from its KDoc. It skips each COMMIT at or before `appliedLsn`. 6 more tests pass.",
   "Write `bootstrap`: create the slot, call the hook, then copy the table with one SELECT. The last 3 tests pass."
  ],
  "hints": [
   "In `race`, the capture client passes a `between` function that counts down the first latch and waits on the second. The refund client waits on the first latch, calls `setStatus`, and counts down the second.",
   "`TestDecoding.parse(change.data)` returns `Decoded.Begin`, `Decoded.Row` or `Decoded.Commit`. The `change.lsn` of the COMMIT row is the position of the transaction.",
   "A DELETE row carries only the column `id`. Keep only the rows of the table `public.payment`."
  ],
  "done_when": "All 11 tests in `DualWriteTest` and `ChangeFollowerTest` pass."
 },
 "drill": {
  "title": "The follower loop from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `poll()` for a slot that returns BEGIN, row and COMMIT entries in commit order. It applies each committed transaction one time, also when the slot sends it again, and it loses no change in a crash. Then compare your code with the answer of the lab.",
  "answer": kt_part(FOLLOWER, "fun poll(", "return applied")
 },
 "recap": [
  "A dual write lets each store pick its own order, so two racing requests leave the stores different with no failed call.",
  "One system of record takes each write, and each other store follows its log of committed changes, so lag replaces the split.",
  "Change data capture reads the WAL through a logical replication slot, one committed transaction at a time, in commit order.",
  "A new follower creates the slot before it copies the table, and it skips each change at or before its bookmark, because CDC is at-least-once.",
  "A slot with no reader keeps WAL until the disk is full, so measure it, keep it moving and drop it when nobody needs it."
 ],
 "quiz": [
  {"q": "Which of these is a dual write?",
   "options": ["Two rows inserted in one PostgreSQL transaction", "An UPDATE of a payment, then `producer.send` of its status",
               "Debezium that reads the payment table from the WAL", "A PostgreSQL replica that replays the WAL of its leader"],
   "answer": 1,
   "why": "Two writes to two systems, one after the other, with nothing that ties them together. The database and Kafka can see racing updates in different orders, and a crash between the two loses the send. Two rows in one transaction are one write to one system. Debezium and the replica follow one log, which is the fix."},
  {"q": "A colleague suggests two-phase commit across PostgreSQL and OpenSearch to fix the race. What is the strongest objection?",
   "options": ["Two-phase commit cannot make two writes atomic", "OpenSearch has no prepare step, and each write waits for it",
               "Two-phase commit orders the writes by the clocks of the machines", "Two-phase commit works only inside one database"],
   "answer": 1,
   "why": "Each participant of two-phase commit must prepare and vote. The document APIs of OpenSearch have no prepare call. With one, each payment keeps its row lock while it waits for the index, and an index outage stops payments."},
  {"q": "A follower crashes after it applied a decoded UPDATE, and gets the UPDATE again after the restart. Why is a second apply of `status[text]:'REFUNDED' amount[bigint]:4000` harmless, and a second `SET amount = amount + 50` not?",
   "options": ["PostgreSQL removes the second delivery", "The decoded change carries the values of the row",
               "A slot sends each change only one time", "The index refuses a document that it already has"],
   "answer": 1,
   "why": "A row-level log records results, not the statement. A second apply writes the same values. A statement such as `amount + 50` changes the value at each run. PostgreSQL can send changes again after a crash, because a slot saves its position only at a checkpoint.",
   "from": "repl-02"},
  {"q": "You build a new index. You copy the `payment` table at 10:00:00 and create the slot at 10:00:05. A refund commits at 10:00:02. Where is the refund?",
   "options": ["In the copy, because the copy took time", "In the slot, because a slot starts at the oldest WAL",
               "In both, which is harmless", "In neither, so the index keeps the old status"],
   "answer": 3,
   "why": "The copy saw the database before the refund committed, and the slot keeps only the changes after its creation. Create the slot first and copy second. Then a change between them is in the slot for sure."},
  {"q": "A Debezium connector on Amazon RDS for PostgreSQL stops for 10 days. Its tables get no writes. What occurs on the database?",
   "options": ["The slot is dropped after 24 hours", "PostgreSQL pauses the slot and frees its WAL",
               "WAL from the RDS heartbeats piles up in the slot", "Nothing, because no writes give no WAL"],
   "answer": 2,
   "why": "Morling describes it: RDS writes a heartbeat each 5 minutes, and a new 64 MB segment starts after `archive_timeout`. The slot keeps each segment, about 18 GB a day in his estimate. By default `max_slot_wal_keep_size` is -1 and `idle_replication_slot_timeout` is 0, so nothing caps the slot."}
 ],
 "terms": [
  {"term": "Dual write", "plain": "Your code writes one change to two systems, one after the other, with nothing that ties the two writes together."},
  {"term": "System of record", "plain": "The one store whose data counts as the truth. Each other store is derived from it."},
  {"term": "Change data capture (CDC)", "plain": "Read the log of committed changes of a database, and turn it into a stream that other systems apply."},
  {"term": "Logical replication slot", "plain": "The record in PostgreSQL of how far one reader got in the decoded WAL. It keeps the WAL until the reader confirms."},
  {"term": "LSN", "plain": "Log sequence number: a position in the PostgreSQL WAL, such as 0/1C2FEE8. A larger LSN is later."},
  {"term": "Initial snapshot", "plain": "The first full copy of a table for a new follower, taken after the slot exists."},
  {"term": "At-least-once", "plain": "Each change arrives, and some changes arrive more than one time."}
 ],
 "explain_back": {
  "prompt": "A colleague's handler updates PostgreSQL and then the search index, and it retries each failed call. Explain how the index can stay wrong with no error, what you do in its place, and what you watch.",
  "answer": "Each store applies writes in the order that they arrive. If one request pauses between its two writes, a second request can write both stores in the gap, so the database ends with one status and the index with the other. No call failed, so the retries never run. I make PostgreSQL the only writer, and a follower reads the committed changes from a logical slot, applies them in commit order and keeps the last commit LSN with the index. I watch the WAL that each slot keeps, because a slot with no reader fills the disk."
 },
 "deeper": {
  "minutes": 10,
  "body": "**A copy with no overlap.** Create a slot over the streaming replication protocol, and it exports a snapshot. The snapshot is the state of the database right before the first change of the slot. A second session reads the tables with `SET TRANSACTION SNAPSHOT`, and copy and stream then meet with no overlap. Source: the PostgreSQL 18 docs, logical decoding concepts.\n\n**Failover.** A logical slot lives on the leader. Create it with `failover = true`, and set `sync_replication_slots` on the standby, and the standby keeps a synchronized copy of the slot. Without it, a failover loses the slot, and the follower needs a new copy. Source: the same page."
 },
 "sources": [
  {"title": "Kleppmann: Using logs to build a solid data infrastructure (or: why dual writes are a bad idea)", "url": "https://www.confluent.io/blog/using-logs-to-build-a-solid-data-infrastructure-or-why-dual-writes-are-a-bad-idea/"},
  {"title": "PostgreSQL 18: logical decoding concepts", "url": PG + "logicaldecoding-explanation.html"},
  {"title": "Morling: The insatiable Postgres replication slot", "url": MORLING},
  {"title": "Debezium: PostgreSQL connector", "url": DBZ}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/stream01_stage.py), added by another agent
from stream01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/stream-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
