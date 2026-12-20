"""Lesson store-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store06.py

The running example: a refund of 25.00 from account 42 to account 17042 in the PostgreSQL table `accounts`
(20,000 rows), and the 29-byte log of the lab (labs/internals/src/main/kotlin/sfz/store/l06/Wal.kt). Each number
and each output in the text comes from a run on the test Mac (Apple M2 Max, PostgreSQL 18.7 in Docker) or from a
source that the text names. The runs are listed in brief/retrofit/store-06.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()


def kt(path, lines=None):
    src = read(path)
    if lines:
        src = "\n".join(src.splitlines()[lines[0] - 1:lines[1]]) + "\n"
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": src, "file": path}


def code(lang, title, src):
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


DB_SOLUTION = f"{lab}/solution/kotlin/sfz/store/l06/Database.kt"
PG = "https://www.postgresql.org/docs/18/"

# ------------------------------------------------------------------ part 1
S0 = """A COMMIT in PostgreSQL forces small log records to disk, and it leaves the changed table pages in memory. The box shows it with one refund.

The refund moves 25.00 from account 42 to account 17042. On the test Mac, the two rows were on page 0 and page 132 of the table `accounts`, each page 8 KB. The refund is one transaction: the two changes must survive a crash together.

Plan 1 writes the two pages to the table file at COMMIT and forces them. That is two random writes and an fsync. It is also not safe: a power cut between the two writes debits one account and credits nothing.

Plan 2 is the write-ahead log (WAL):

1. For each change, append a small record to one log file: "on page 132, change row 14".
2. Change the pages only in memory, in the buffer pool. They are now dirty.
3. At COMMIT, append a commit record and force the log with one fsync.

That is one write at the end of one file for the full transaction. In the second box, the refund wrote 200 bytes of log. The two pages are 16 KB.

The dirty pages go to the table file later, from a background process or a checkpoint. If the power fails first, the log holds each change, and recovery redoes it.

The box proves it with the page LSN, a log position in the first 8 bytes of each page. After the COMMIT, page 0 in memory had the LSN 0/24F7400, and page 0 in the file still had 0/224E3D0. After a `CHECKPOINT`, the file had 0/24F7400 too.

Next action: run the box, and write which pages you expect to be dirty after COMMIT."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: the session sends two updates to the buffer pool, which changes pages 0 and 132 in "
        "memory. At COMMIT, the session appends a commit record to the WAL and forces it, and COMMIT returns. The table "
        "file still holds the old page 0. Later a checkpoint writes the pages to the table file.",
        [("Session", "sky"), (("Buffer pool", "Pool"), "butter"), ("WAL", "lilac"), (("Table file", "File"), "lilac")],
        [("call", 0, 1, ("UPDATE 42, 17042", "UPDATE x2")), ("note", 1, ("pages 0, 132 dirty", "0, 132 dirty"), "butter"),
         ("call*", 0, 2, ("COMMIT record, fsync", "COMMIT, fsync")), ("reply", 2, 0, "COMMIT"),
         ("note", 3, ("old page 0", "old page"), "stone", ("LSN 0/224E3D0", "0/224E3D0")),
         ("call", 1, 3, ("CHECKPOINT: write", "write"))], wide=wide)


FIG0 = figure(
    "COMMIT forces the log; the pages wait in memory",
    "The messages of one refund, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run of the box on the test Mac: pages 0 and 132 dirty after COMMIT, and the file kept its old page LSN until CHECKPOINT.")

TRY0 = code("postgresql", "psql", r"""
CREATE TABLE accounts (id int PRIMARY KEY, balance_cents bigint)
  WITH (fillfactor = 70, autovacuum_enabled = off);
INSERT INTO accounts SELECT g, 100000 FROM generate_series(1, 20000) g;
SELECT ctid FROM accounts WHERE id IN (42, 17042);
CHECKPOINT;
SELECT count(*) FILTER (WHERE isdirty) AS dirty_pages
FROM pg_buffercache WHERE relfilenode = pg_relation_filenode('accounts');

BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 2500 WHERE id = 42;
UPDATE accounts SET balance_cents = balance_cents + 2500 WHERE id = 17042;
COMMIT;

SELECT relblocknumber, isdirty FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('accounts') AND isdirty ORDER BY 1;
SELECT lsn AS in_memory FROM page_header(get_raw_page('accounts', 0));
SELECT pg_relation_filepath('accounts') AS f \gset
\setenv F :f
\! od -A n -t x4 -N 8 /var/lib/postgresql/18/docker/$F
CHECKPOINT;
\! od -A n -t x4 -N 8 /var/lib/postgresql/18/docker/$F
""")

# ------------------------------------------------------------------ part 2
S1 = """Keep two rules. COMMIT returns only after the log is on disk past the commit record. A dirty page goes to disk only after the log is on disk up to the LSN of that page.

The LSN, the log sequence number, is the position of a record in the log, in bytes. PostgreSQL prints it as two hexadecimal numbers, such as `0/25F3648`. Each page has a page LSN: the end of the last record that changed it.

1. The commit rule makes a commit durable. The flush LSN, from `pg_current_wal_flush_lsn()`, must pass the commit record before COMMIT returns.
2. The WAL rule gives the log its name: the log goes ahead of the data. If a page reaches disk with a change that the log on disk lacks, recovery cannot see that change.

In the box, a second refund wrote three records and 200 bytes: two `HOT_UPDATE` records of 80 bytes and one COMMIT of 34 bytes. Page 0 had the LSN 0/25F3648, the end of its own record (0/025F35F8 plus 80 bytes). The flush LSN was past the COMMIT record.

The setting `synchronous_commit = off` drops the commit rule and keeps the WAL rule. COMMIT returns before the flush. The PostgreSQL 18 docs say that the risk window is at most three times `wal_writer_delay`, which was 200 ms on the test Mac. A crash can lose the last transactions, but not half of one. The docs call it data loss, not data corruption.

`fsync = off` is a different thing. It stops each force, so the WAL rule no longer holds on disk. The docs warn of unrecoverable data corruption after a power failure.

Next action: run the box, and write how many records you expect for a refund of two rows."""


def log_wide():
    s = Svg(700, 186, "Three log records in a row: a HOT_UPDATE of page 0 at 0/025F35F8, a HOT_UPDATE of page 132 at "
                      "0/025F3648 and a COMMIT at 0/025F3698. Page 0 has the page LSN 0/25F3648, the end of its record. "
                      "Page 132 has 0/25F3698, the end of its record.")
    s.text(350, 18, "the log, from left to right", "cap mute")
    for i, (t, sub, hue, w) in enumerate([("HOT_UPDATE blk 0", "80 bytes", "acc", 200),
                                          ("HOT_UPDATE blk 132", "80 bytes", "lilac", 200),
                                          ("COMMIT", "34 bytes", "lilac", 160)]):
        x = [40, 260, 480][i]
        s.card(x, 30, w, 46, t, hue, sub=sub)
        s.text(x + 4, 96, ["0/025F35F8", "0/025F3648", "0/025F3698"][i], "cap sm mute", "start")
    s.card(110, 134, 150, 44, "page 0", "butter", sub="LSN 0/25F3648")
    s.card(330, 134, 150, 44, "page 132", "butter", sub="LSN 0/25F3698")
    s.line(185, 130, 258, 80, "ln-b")
    s.line(405, 130, 478, 80, "ln-b")
    return s.svg()


def log_phone():
    s = Svg(340, 300, "Three log records: a HOT_UPDATE of page 0, a HOT_UPDATE of page 132 and a COMMIT. Page 0 has the "
                      "LSN where its record ends, and page 132 has the LSN where its record ends.")
    s.text(170, 16, "the log, from the top down", "cap mute")
    rows = [("HOT_UPDATE blk 0", "at 0/025F35F8, 80 bytes", "acc"), ("HOT_UPDATE blk 132", "at 0/025F3648, 80 bytes", "lilac"),
            ("COMMIT", "at 0/025F3698, 34 bytes", "lilac")]
    for i, (t, sub, hue) in enumerate(rows):
        s.card(10, 28 + i * 56, 200, 46, t, hue, sub=sub)
    s.card(10, 208, 150, 44, "page 0", "butter", sub="LSN 0/25F3648")
    s.card(180, 208, 150, 44, "page 132", "butter", sub="LSN 0/25F3698")
    s.text(170, 282, "each page LSN is the end of its record", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "A page LSN is the end of its last record",
    "The three records of one refund, as `pg_waldump` printed them, and the LSN of the two pages after it.",
    log_wide(), log_phone(),
    "Run of the box on the test Mac. Your LSNs are different; the relation between them is the same.")

TRY1 = code("postgresql", "psql", r"""
VACUUM accounts;
SELECT pg_current_wal_insert_lsn() AS before \gset
BEGIN;
UPDATE accounts SET balance_cents = balance_cents - 1000 WHERE id = 42;
UPDATE accounts SET balance_cents = balance_cents + 1000 WHERE id = 17042;
COMMIT;
SELECT pg_current_wal_insert_lsn() AS after \gset
SELECT pg_wal_lsn_diff(:'after', :'before') AS wal_bytes;
\setenv B :before
\setenv E :after
\! pg_waldump -p /var/lib/postgresql/18/docker/pg_wal -s $B -e $E

SELECT 0 AS blk, lsn FROM page_header(get_raw_page('accounts', 0))
UNION ALL SELECT 132, lsn FROM page_header(get_raw_page('accounts', 132));
SELECT pg_current_wal_flush_lsn() AS flushed;
""")

# ------------------------------------------------------------------ part 3 (the video "wal-recovery" sits here)
S2 = """After a crash, start at the redo point of the last checkpoint, and replay each log record that a page lacks.

A checkpoint writes each dirty page to the table files and forces them. Then it logs a checkpoint record with the redo point, where recovery can start. PostgreSQL keeps the place of the last checkpoint in `global/pg_control`. On the test Mac, `checkpoint_timeout` was 5 minutes and `max_wal_size` was 1 GB: a checkpoint runs at the first of the two.

The page LSN tells recovery if a page has a change. Recovery applies a record only when the page LSN is below the position of the record. So redo is idempotent: a second run gives the same result. A power cut during recovery is safe.

What about a transaction that never committed? Its records can be in the log on disk, because another commit flushed them. ARIES, the recovery design of Mohan and colleagues (1992), has three passes: analysis, redo and undo. Redo repeats history, also for the losers, and undo rolls them back.

PostgreSQL redoes like ARIES, and it has no undo pass. Each row version holds the id of its writer in `t_xmin`. A transaction with no commit record counts as aborted, so no query sees its rows.

The box kills the server with a transaction open. On the test Mac:

- The log said `redo starts at 0/24FE8B8`, the `redo_lsn` that `pg_control_checkpoint()` gave before the kill.
- Redo stopped at `invalid record length`, the end of the log.
- The open update was on page 0 after recovery, written by transaction 868, and `pg_xact_status` said `aborted`.
- The query read account 3 as 100000, and the committed 777 of account 4 survived.

Next action: run the box, and write where you expect redo to start."""


def fig2(wide):
    return sequence(
        "Sequence with four parties: recovery reads the last checkpoint from pg_control and gets the redo point "
        "0/24FE8B8. It reads the WAL from there. For each record, it applies the change only when the page LSN is "
        "lower. It stops at the first invalid record, the end of the log.",
        [(("Recovery", "Redo"), "sky"), (("pg_control", "control"), "stone"), ("WAL", "lilac"), (("Table pages", "Pages"), "butter")],
        [("call", 0, 1, ("last checkpoint?", "checkpoint?")), ("reply*", 1, 0, ("redo 0/24FE8B8", "0/24FE8B8")),
         ("call", 0, 2, ("read from redo point", "read")), ("reply", 2, 0, "records"),
         ("call", 0, 3, ("apply if page LSN lower", "apply if lower")),
         ("note", 2, ("invalid record length", "invalid record"), "stone", ("end of the log", "end"))], wide=wide)


FIG2 = figure(
    "Recovery starts at the redo point",
    "The steps of crash recovery in PostgreSQL, from the top to the bottom.",
    fig2(True), fig2(False),
    "From the server log of the box on the test Mac: `redo starts at 0/24FE8B8`, then `invalid record length at 0/26987A0`.")

TRY2 = code("bash", "two terminals, in labs/", r"""
# terminal 1: open psql and leave this transaction open
docker compose -f env/postgres.yml exec db psql -U sfz
#   BEGIN;
#   UPDATE accounts SET balance_cents = 0 WHERE id = 3;

# terminal 2, in labs/: commit something else, note the redo point, then pull the plug
docker compose -f env/postgres.yml exec db psql -U sfz \
  -c "UPDATE accounts SET balance_cents = 777 WHERE id = 4" \
  -c "SELECT checkpoint_lsn, redo_lsn FROM pg_control_checkpoint()"
docker compose -f env/postgres.yml kill -s SIGKILL db
docker compose -f env/postgres.yml up -d --wait
docker compose -f env/postgres.yml logs db | grep -E 'not properly|redo (starts|done)|invalid record'

# look at the page before anything else reads the table, then at the rows
docker compose -f env/postgres.yml exec db psql -U sfz \
  -c "SELECT lp, t_xmin, t_xmax, t_ctid FROM heap_page_items(get_raw_page('accounts', 0))
      WHERE lp = 3 OR t_xmin = (SELECT t_xmax FROM heap_page_items(get_raw_page('accounts', 0)) WHERE lp = 3)" \
  -c "SELECT pg_xact_status(t_xmax::text::xid8) FROM heap_page_items(get_raw_page('accounts', 0)) WHERE lp = 3" \
  -c "SELECT id, balance_cents FROM accounts WHERE id IN (3, 4) ORDER BY id"
""")

# ------------------------------------------------------------------ part 4
S3 = """Log the full page at its first change after each checkpoint. Then recovery can repair a torn page, and the price is more log after each checkpoint.

PostgreSQL writes 8 KB pages, and a drive promises only whole sectors of 512 bytes or 4 KB. A power cut in the middle of a page write can leave the page half new and half old: a torn page. A record such as "change row 14" needs an intact page. Data checksums are on by default for new clusters in PostgreSQL 18, and they were on in the test container. A checksum finds a torn page, but it cannot repair it.

PostgreSQL repairs it with full-page writes. The first change of a page after a checkpoint logs an image of the full page, a full-page image (FPI). Recovery starts at a checkpoint, so the first record that it finds for a page is that image. It restores the page from the image and replays the small records after it.

The box measures the price, three runs with the same counts. A table of 120 pages takes 200 updates, one for each 100 rows:

- Just after a checkpoint: 120 full-page images and 901,640 bytes of log.
- The same updates again: no images and 21,418 bytes.
- With `wal_compression = lz4`, after a checkpoint: 302,231 to 302,900 bytes.

So checkpoints set a trade-off. Many checkpoints give a short recovery and more images. Few checkpoints give less log and a longer recovery. PostgreSQL 15 added LZ4 and Zstandard for `wal_compression`.

InnoDB, the MySQL engine, uses a doublewrite buffer. It writes each batch of pages first to a doublewrite area, in one large sequential chunk with one `fsync()`, and then to their places. After a crash, a torn page has a good copy there.

Next action: run the box, and write how many full-page images you expect in the first run."""

FB = [("after CHECKPOINT", 901640, "901,640 B", "lilac"), ("after CHECKPOINT, lz4", 302900, "302,900 B", "lilac"),
      ("second run", 21418, "21,418 B", "lilac")]
FBL = ("Bytes of log for the same 200 updates: 901,640 just after a checkpoint, 302,900 after a checkpoint with lz4, "
       "and 21,418 in a second run.")
FIG3 = figure(
    "First change after a checkpoint logs the page",
    "Bytes of write-ahead log for the same 200 updates on 120 pages. Shorter is better.",
    bars(FB, 901640, FBL, 0), bars(FB, 901640, FBL, 0, wide=False),
    "`EXPLAIN (ANALYZE, WAL)` in the box on the test Mac. The first run logs 120 full-page images; the second logs none.")

TRY3 = code("postgresql", "psql", r"""
CREATE TABLE wallets (id int PRIMARY KEY, balance_cents bigint)
  WITH (fillfactor = 90, autovacuum_enabled = off);
INSERT INTO wallets SELECT g, 100000 FROM generate_series(1, 20000) g;
SELECT count(*) FROM wallets;
SELECT pg_relation_size('wallets') / 8192 AS pages;

CHECKPOINT;
EXPLAIN (ANALYZE, WAL, COSTS OFF, TIMING OFF, SUMMARY OFF)
  UPDATE wallets SET balance_cents = balance_cents + 1 WHERE id % 100 = 0;
EXPLAIN (ANALYZE, WAL, COSTS OFF, TIMING OFF, SUMMARY OFF)
  UPDATE wallets SET balance_cents = balance_cents + 1 WHERE id % 100 = 0;

SET wal_compression = lz4;
CHECKPOINT;
EXPLAIN (ANALYZE, WAL, COSTS OFF, TIMING OFF, SUMMARY OFF)
  UPDATE wallets SET balance_cents = balance_cents + 1 WHERE id % 100 = 0;
""")

UP = "`docker compose -f env/postgres.yml up -d --wait`"
PSQL = "`docker compose -f env/postgres.yml exec db psql -U sfz`"

# ------------------------------------------------------------------ the record
L = {
 "id": "store-06",
 "format": 2,
 "title": "Write-ahead logging and crash recovery",
 "minutes": 55,
 "goal": "By the end, you can say what a commit writes and state the two rules of the write-ahead log. You can follow a crash recovery and build a store that survives a crash.",
 "before": [
  {"id": "store-03", "idea": "The buffer pool keeps pages in memory, and a changed page is dirty until it goes back to disk."},
  {"id": "store-02", "idea": "A table is a file of 8 KB pages, and each row version has the id of its writer in `t_xmin`."}
 ],
 "warmup": {
  "q": "A refund changes two rows on two pages of a PostgreSQL table, and COMMIT returns. What is on disk at that moment?",
  "options": ["The two table pages, forced by COMMIT",
              "Nothing yet, until the next checkpoint",
              "Log records of the two changes and the commit, but not the two pages",
              "The two pages, and the log records follow later in the background with the next checkpoint"],
  "answer": 2,
  "why": "On the test Mac, both pages were dirty in the buffer pool after COMMIT, and the file kept the old page LSN until `CHECKPOINT`. COMMIT forced the log, about 200 bytes for a refund of two rows."
 },
 "sections": [
  {"h": "A commit writes the log, not the pages", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Write-Ahead Logging (WAL)", "url": PG + "wal-intro.html", "kind": "docs"}],
   "try": {"title": "Commit leaves the pages dirty", "minutes": 4,
    "steps": [f"From the `labs` folder, start PostgreSQL: {UP}.",
              f"Open psql: {PSQL}.",
              "Run the box. `ctid` is the address of a row: page, then slot.",
              "Compare the page LSN in memory with the first 8 bytes of the file."],
    "code": TRY0,
    "expect": "```text\n   ctid\n----------\n (0,42)\n (132,14)\n...\n dirty_pages\n-------------\n           0\n...\n relblocknumber | isdirty\n----------------+---------\n              0 | t\n            132 | t\n\n in_memory\n-----------\n 0/24F7400\n\n 00000000 0224e3d0\nCHECKPOINT\n 00000000 024f7400\n```\n\nThe output is trimmed. After COMMIT, the file still has the old LSN 0/224E3D0, and the page in memory has 0/24F7400. The `CHECKPOINT` writes the page. Your LSNs are different. Keep psql open for the next box."}},
  {"h": "Two rules keep the log ahead", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Asynchronous Commit", "url": PG + "wal-async-commit.html", "kind": "docs"},
            {"title": "PostgreSQL 18: WAL configuration settings", "url": PG + "runtime-config-wal.html", "kind": "docs"}],
   "try": {"title": "Match page LSNs to records", "minutes": 4,
    "steps": ["In the same psql, run the box. `VACUUM` first removes the old row versions of the first refund.",
              "Count the records that `pg_waldump` prints for the refund.",
              "Add 80 to the LSN of the first record, and compare it with the LSN of page 0."],
    "code": TRY1,
    "expect": "```text\n wal_bytes\n-----------\n       200\n\nrmgr: Heap        len (rec/tot):     80/    80, tx:        859, lsn: 0/025F35F8, ... desc: HOT_UPDATE ... blk 0, ...\nrmgr: Heap        len (rec/tot):     80/    80, tx:        859, lsn: 0/025F3648, ... desc: HOT_UPDATE ... blk 132, ...\nrmgr: Transaction len (rec/tot):     34/    34, tx:        859, lsn: 0/025F3698, ... desc: COMMIT 2026-12-20 14:03:20.190418 UTC\n\n blk |    lsn\n-----+-----------\n   0 | 0/25F3648\n 132 | 0/25F3698\n\n  flushed\n-----------\n 0/25F36C0\n```\n\nThe output is trimmed. 0/025F35F8 plus 80 bytes is 0/025F3648, the LSN of page 0. The flush LSN is past the COMMIT record. `HOT_UPDATE` writes the new row version on the same page and leaves the index alone. Your LSNs are different."}},
  {"h": "Recovery replays from the checkpoint", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: WAL Internals", "url": PG + "wal-internals.html", "kind": "docs"},
            {"title": "Mohan and colleagues: ARIES (ACM TODS 17(1), 1992)", "url": "https://cs.stanford.edu/people/chrismre/cs345/rl/aries.pdf", "kind": "read"}],
   "try": {"title": "Pull the plug mid-transaction", "minutes": 6,
    "steps": ["In terminal 1, open psql, run the BEGIN and the UPDATE, and do not commit.",
              "In terminal 2, run the update of account 4, and write down `redo_lsn`.",
              "Kill the server with `SIGKILL`, start it, and read the log lines.",
              "Read page 0 and the two accounts before any other query."],
    "code": TRY2,
    "expect": "```text\n checkpoint_lsn | redo_lsn\n----------------+-----------\n 0/24FE910      | 0/24FE8B8\n\nLOG:  database system was not properly shut down; automatic recovery in progress\nLOG:  redo starts at 0/24FE8B8\nLOG:  invalid record length at 0/26987A0: expected at least 24, got 0\nLOG:  redo done at 0/2698778 system usage: CPU: user: 0.00 s, system: 0.00 s, elapsed: 0.00 s\n\n lp  | t_xmin | t_xmax | t_ctid\n-----+--------+--------+---------\n   3 |    857 |    868 | (0,130)\n 130 |    868 |      0 | (0,130)\n\n pg_xact_status\n----------------\n aborted\n\n id | balance_cents\n----+---------------\n  3 |        100000\n  4 |           777\n```\n\nTimestamps and container names are trimmed. The new row version of the open transaction (slot 130, transaction 868) is on the page, and 868 counts as aborted. Your ids and LSNs are different."}},
  {"h": "Full-page writes fix a torn page", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL 18: WAL configuration settings", "url": PG + "runtime-config-wal.html", "kind": "docs"},
            {"title": "PostgreSQL 18: initdb (data checksums)", "url": PG + "app-initdb.html", "kind": "docs"},
            {"title": "MySQL 8.4: Doublewrite Buffer", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-doublewrite-buffer.html", "kind": "docs"}],
   "try": {"title": "Count full-page images", "minutes": 4,
    "steps": ["In psql, run the first block. Write the page count.",
              "Run the two updates after the `CHECKPOINT`, and compare `fpi` and `bytes`.",
              "Run the lz4 block. Then stop PostgreSQL: `docker compose -f env/postgres.yml down -v`."],
    "code": TRY3,
    "expect": "```text\n pages\n-------\n   120\n...\n Update on wallets (actual rows=0.00 loops=1)\n   WAL: records=200 fpi=120 bytes=901640\n...\n Update on wallets (actual rows=0.00 loops=1)\n   WAL: records=319 bytes=21418\n...\n Update on wallets (actual rows=0.00 loops=1)\n   WAL: records=439 fpi=120 bytes=302900\n```\n\nThe output is trimmed. The 200 updates touch each of the 120 pages, so the first run logs 120 images. The extra records of the later runs clean old row versions on each page. The `count(*)` before the checkpoint matters: the first read sets status bits on each page, and with checksums on, that also logs page images."}}
 ],
 "analogy": "A café keeps its stock counts on a whiteboard, quick to change. Before anybody changes a count, they write the change in the notebook by the door: the write-ahead log. If somebody wipes the board, the notebook rebuilds it. Each evening the owner makes sure that the board shows each line so far, and ticks the notebook there: a checkpoint. After a wipe, she replays only the lines after the last tick. The picture breaks on unfinished work: each notebook line counts, but a database log also holds changes of transactions that never committed.",
 "in_your_world": "You meet the WAL each time a payment service gets COMMIT back from PostgreSQL: that answer means that the log is on disk. Run `SHOW synchronous_commit;` and `SHOW fsync;` on your servers; `off` on a server of money is a finding. A replica and point-in-time recovery read the same log. A message broker such as Kafka also keeps an append-only log, and its `acks` setting decides when the producer hears \"done\".",
 "mistake": "The usual mistake is to set `fsync = off` in a test setup for speed, and to copy the setup into production. Then a power cut can corrupt the database for good. If commits are too slow, use `synchronous_commit = off` for data that you can lose, such as page views: it loses the last transactions only.",
 "compare": {
  "title": "After a crash, a transaction that never committed: the lab and PostgreSQL",
  "a": {"label": "Your lab", "lang": "text", "title": "changes reach the pages at commit",
        "src": "during work:  UPDATE records are logged,\n              pages do not change\n\nrecovery:     collect the UPDATEs of each transaction\n              at its COMMIT: apply them where\n                page LSN < commit end LSN\n              no COMMIT: drop its records\n\nundo:         never: no page has the change"},
  "b": {"label": "PostgreSQL", "lang": "text", "title": "changes reach the pages at once",
        "src": "during work:  each change is logged AND\n              written into the page in memory;\n              the page can reach disk early\n\nrecovery:     redo each record where\n                page LSN < record end LSN,\n                committed or not\n              no COMMIT: the transaction is aborted\n\nundo:         none: MVCC hides the aborted rows"},
  "note": "Both need only redo, for different reasons. The lab never lets an unfinished change into a page. PostgreSQL lets it in, and the visibility rules hide it: a row version with an aborted writer is invisible, and VACUUM removes it later."
 },
 "worked": {
  "title": "Choose the redo point when a transaction is open at a checkpoint",
  "steps": [
   {"say": "This is a log of the lab after a crash, with records of 29 bytes. T2 began at LSN 116 and was open at the checkpoint. T3 ran after the checkpoint, and T2 committed last.", "lang": "text",
    "code": "116 BEGIN  T2\n145 UPD    T2  page 3 = 50\n174 CHECKPOINT  redo LSN = 116\n203 BEGIN  T3\n232 UPD    T3  page 1 = 600\n261 COMMIT T3  (ends at 290)\n290 COMMIT T2  (ends at 319)"},
   {"say": "Find the start. The control file points at the checkpoint record at 174. Its redo LSN is 116, the BEGIN of the oldest open transaction.", "lang": "text",
    "code": "on disk: page 1 = 700, LSN 116   (written by the checkpoint)\n         page 3 = 0,   LSN 0"},
   {"say": "Replay from 116. At the COMMIT of T3 (end 290), page 1 has LSN 116, so apply 600. At the COMMIT of T2 (end 319), page 3 has LSN 0, so apply 50.", "lang": "text",
    "code": "T3 COMMIT, end 290:  page 1  LSN 116 < 290  -> 600, LSN 290\nT2 COMMIT, end 319:  page 3  LSN 0   < 319  -> 50,  LSN 319"},
   {"say": "Check the other choice. With the redo point 174, recovery starts after the UPDATE of T2 at 145. Then the COMMIT of T2 has nothing to apply, and page 3 = 50 is lost.", "lang": "text",
    "code": "redo LSN = BEGIN of the oldest open transaction,\n           or the LSN of the checkpoint if none is open"}
  ]
 },
 "lab": {
  "title": "Build a write-ahead log and crash recovery",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/store/l06/Database.kt", f"{lab}/main/kotlin/sfz/store/l06/Wal.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 tests failed.",
   "Read `Wal.kt` (all given: the 29-byte record, the log, the control file) and the given part of `Database.kt`.",
   "Write `write`, `abort` and `commit`: append COMMIT, flush if `sync`, then apply the writes with the COMMIT end LSN.",
   "Write `flushPage` (flush the log to the page LSN first) and `checkpoint`.",
   "Write `recover`. Run the tests until all 11 pass."
  ],
  "hints": [
   "Stamp pages with the `endLsn` of the COMMIT record. Then the WAL rule in `flushPage` flushes the commit record before the page.",
   "In `recover`, keep a `HashMap<Int, LinkedHashMap<Int, Long>>` from transaction id to page to value, so the last write of a page wins.",
   "In `checkpoint`, the redo LSN is `active.values.minOfOrNull { it.firstLsn } ?: wal.nextLsn`. Flush the CHECKPOINT record before `control.write`."
  ],
  "done_when": "All 11 tests in `DatabaseTest` pass."
 },
 "drill": {
  "title": "Write recovery",
  "minutes": 5,
  "prompt": "Close the lab. Write `recover()` for a store whose log has BEGIN, UPDATE (page, value), COMMIT, ABORT and CHECKPOINT (value = redo LSN) records. The control file holds the LSN of the last checkpoint record, and each page has an `lsn`. Changes reach pages only at commit. Then say what makes a second run safe.",
  "answer": kt(DB_SOLUTION, lines=(130, 158))
 },
 "recap": [
  "A COMMIT forces small log records to disk, and the changed pages stay dirty in memory until later.",
  "The commit rule and the WAL rule keep the log on disk ahead of each commit and each page.",
  "Recovery starts at the redo point of the last checkpoint and replays each record that a page LSN lacks.",
  "Full-page images repair torn pages, and they cost log after each checkpoint: 901,640 bytes in place of 21,418 in the box."
 ],
 "quiz": [
  {"q": "A page has the page LSN 0/500. Recovery reads a record for that page that ends at 0/480. What does recovery do?",
   "options": ["It applies the record", "It skips the record, because the page already has it",
               "It stops recovery with an error", "It applies the record again, and then it writes a new log record for the change"],
   "answer": 1,
   "why": "The page LSN is the end of the last record that changed the page. The record ends below it, so the page has the change already. That check makes redo idempotent."},
  {"q": "With `synchronous_commit = off`, the server crashes. What can occur?",
   "options": ["Half of a transaction is on disk", "The database is corrupt",
               "The last transactions, which got COMMIT, are lost completely", "Nothing, because the WAL rule still holds and each commit waits for its flush to disk"],
   "answer": 2,
   "why": "COMMIT returned before the flush, so the last commits can be missing from the log. The WAL rule still holds, so no page has a change that the log lacks, and no transaction is half done."},
  {"q": "Why does PostgreSQL log a full page at the first change after a checkpoint?",
   "options": ["To make reads faster, because a full page in the log is a copy that a read can use", "So that recovery can restore a torn page from a full copy",
               "Because checksums need it", "To make the log smaller"],
   "answer": 1,
   "why": "A power cut can tear an 8 KB page. Recovery starts at a checkpoint, so the first record of each page is its full image, and recovery restores the page from it."},
  {"q": "After the crash in the box, the new row version of the open transaction is on page 0. Why does no query see it?",
   "options": ["Recovery deleted it", "Its writer, in `t_xmin`, has no commit record, so it counts as aborted",
               "The page is still dirty", "The index does not point to it, because recovery skips each index page that changed"],
   "answer": 1,
   "why": "Each row version holds the id of its writer. Transaction 868 has no commit record, so `pg_xact_status` says aborted, and the visibility rules hide the row.",
   "from": "store-02"},
  {"q": "A checkpoint runs every 30 seconds in place of every 5 minutes. What changes?",
   "options": ["Recovery is shorter, and the log has more full-page images", "Recovery takes longer, and the log is smaller, because each record is written only once",
               "Commits wait for the checkpoint", "Nothing changes"],
   "answer": 0,
   "why": "Recovery replays less log after a recent checkpoint. Each checkpoint makes the next change of each page log a full image again, so the log grows."}
 ],
 "terms": [
  {"term": "Write-ahead log (WAL)", "plain": "An append-only file of change records that goes to disk before the changed pages."},
  {"term": "LSN", "plain": "The position of a record in the log, in bytes. A page LSN is the end of the last record that changed the page."},
  {"term": "Checkpoint", "plain": "A write of each dirty page to disk, then a record with the redo point where recovery can start."},
  {"term": "Redo", "plain": "The replay of log records onto pages that lack them."},
  {"term": "Idempotent", "plain": "A second run gives the same result as the first run."},
  {"term": "Torn page", "plain": "A page that is half new and half old after a power cut during its write."},
  {"term": "Full-page image (FPI)", "plain": "A copy of a full page in the log, at its first change after a checkpoint."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why PostgreSQL can say COMMIT for a refund before the table file has the new balances. Explain what is on disk, what occurs at a crash, and what `synchronous_commit = off` changes.",
  "answer": "At COMMIT, PostgreSQL forces the log records of the refund to disk, about 200 bytes. The two pages stay dirty in memory, and a checkpoint writes them later. After a crash, recovery starts at the redo point of the last checkpoint and replays each record that a page lacks, by the page LSN, so the two balances come back. A transaction with no commit record counts as aborted. With `synchronous_commit = off`, COMMIT returns before the flush, so a crash can lose the last refunds completely, but never half of one."
 },
 "deeper": {
  "minutes": 10,
  "body": "Steal and no-force are the two freedoms of this lesson. No-force: a commit does not write its pages. Steal: a dirty page can go to disk before its transaction commits. ARIES supports both, so its log needs redo and undo. The lab is no-steal, so it needs redo only.\n\nA checkpoint does not stop the work. PostgreSQL spreads the page writes over a share of the time to the next checkpoint: `checkpoint_completion_target` was 0.9 on the test Mac.\n\nSQLite has two modes. The default journal mode copies old pages to a rollback journal. WAL mode, since SQLite 3.7.0, appends to a `-wal` file and copies pages back at a checkpoint, by default when the file reaches 1,000 pages.\n\nA streaming replica of PostgreSQL gets the log of the primary and runs the same redo code as crash recovery, without an end. The replication track builds on that."
 },
 "sources": [
  {"title": "PostgreSQL 18: Write-Ahead Logging (WAL)", "url": PG + "wal-intro.html"},
  {"title": "PostgreSQL 18: Asynchronous Commit", "url": PG + "wal-async-commit.html"},
  {"title": "PostgreSQL 18: WAL configuration settings", "url": PG + "runtime-config-wal.html"},
  {"title": "Mohan, Haderle, Lindsay, Pirahesh, Schwarz: ARIES (ACM TODS 17(1), 1992)", "url": "https://cs.stanford.edu/people/chrismre/cs345/rl/aries.pdf"},
  {"title": "MySQL 8.4: InnoDB doublewrite buffer", "url": "https://dev.mysql.com/doc/refman/8.4/en/innodb-doublewrite-buffer.html"}
 ]
}

# the stage: the lesson in steps, at the top of the page (brief/gen/store06_stage.py)
from store06_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-06.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
