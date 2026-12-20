#!/usr/bin/env python3
"""The story video of model-05, "Wide-column stores with Cassandra": writes content/story/model-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/model05_stage.py): the same back office, the
same people and the same objects, and it plays alone.

The plan:
- The place: the back office of your payment service, with fifty million payments. Each account has one statement, its lines newest first. The app asks for the payments of A-1001 from this morning.
- The people: Nina keeps the statements at one desk (node A). Ben keeps a copy at the next desk (node C), and the payout sheet of shop M-0042. Omar runs your app (the client, the payout worker, the retries).
- The stake: the answer must come from one sheet of fifty million payments. A question that skips a key column gets a refusal, a deleted payment can come back, and a busy sheet of void lines fails a read.
- Steps 1 to 4 (part 1): one statement is one partition; the PRIMARY KEY line; the token picks the nodes; the clustering columns sort the lines; a time window is one slice; two refusals; the size of a partition.
- Steps 5 to 7 (part 2): the write path (the notebook is the commit log, the memtable, a flush to an SSTable); an upsert with no duplicate error; one timestamp for each cell, last write wins with the client clock; a row in two SSTables, merged by compaction into nb-3.
- Steps 8 to 10 (part 3): an erase, and repair copies the row back (a sequence diagram); a delete writes a void line, a tombstone; it stays ten days (gc_grace_seconds), a node down longer brings a zombie; a TTL ends as a tombstone too.
- Steps 11 to 13 (part 4): a payout queue in one sheet reads ten live rows over 1,990 tombstones; past 100,000 the read fails; the fix starts after the last paid id (the bookmark), or a time bucket with a TTL, or Kafka.
- Steps 14 and 15 (part 5): a question with no account: ALLOW FILTERING reads each sheet on 17 ranges; an SAI index at each node reads 2 rows for 2, and still asks each node; a frequent question gets its own table.
- Steps 16 and 17 (part 6): two retries with one idempotency key both win a plain insert; INSERT IF NOT EXISTS runs a round of Paxos, True then False with pay-81723; the cost of Paxos.
- Steps 18 and 19: how to do it on your own computer; the return.
- The first fix that fails: Nina erases the line of a cancelled payment. Ben was away, and repair copies the row back.
- The turn: a delete writes a dated void line, a tombstone, that wins each merge, so repair copies the delete.
- The real thing: the CREATE TABLE line, the cqlsh boxes and their traces, sstabledump, TombstoneDemo and WideColumnTable.kt of the lab, in code panels.
- The cost or the limit: void lines stay ten days, so a queue in one sheet fails past 100,000 of them; a question with no account asks each node, also with an index; Paxos adds round trips.
- The return: the next morning A-1001 still reads from one sheet, the payout read starts after the last paid id, and a key claim uses IF NOT EXISTS. In your code, look for a table that deletes rows from one partition.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model05_stage import STAGE, LINES   # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-05")
LESSON = json.loads((ROOT / "content/lessons/model-05.json").read_text())


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "lab": (LAB / "solution/kotlin/sfz/model/l05/WideColumnTable.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/model/l05/demo/TombstoneDemo.kt").read_text(),
    **{f"box{i + 1}": _try_text(i) for i in range(6)},
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in list(RUN.glob("*.txt")) + list(RUN.glob("*.out")):
        SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


O_N, O_B, S_N, S_B = "on", "ob", "sn", "sb"
BASE = ["stmt", "nina", "ben", "omar", "book", "pay"]
START = {"stmt": {"lines": LINES + ["line"], "pages": 0}, "pay": {"lines": ["line"] * 6},
         "book": {"rows": 4, "fresh": False}, "nina": {"bad": False, "sleep": False}, "ben": {"bad": False, "sleep": False}}
VOID = dict(START, stmt={"lines": LINES + ["crossed"], "pages": 0})

things = json.loads(json.dumps(STAGE["things"]))

SEQ_ZOMBIE = seq(["Omar", "Nina, node A", "Ben, node C"], [
    {"from": "Omar", "to": "Nina, node A", "label": "DELETE pay-81655"},
    {"from": "Nina, node A", "to": "Nina, node A", "label": "erase the row"},
    {"from": "Ben, node C", "to": "Ben, node C", "label": "away"},
    {"from": "Ben, node C", "to": "Nina, node A", "label": "repair: the row"},
    {"from": "Nina, node A", "to": "Omar", "label": "pay-81655 is back", "kind": "reply"},
], label="An erase: node C misses the delete, and repair copies the row back to node A")

STORY = {
    "slug": "model-05", "lesson": "model-05", "section": 0,
    "title": "One account, one sorted statement, and void lines that never rub out",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: one account, one sorted sheet
        {"part": 0, "title": "Fifty million payments, and one account to read",
         "chips": ["`payments_by_account`", "Partition key `account_id`", "Clustering: newest first"],
         "show": BASE, "set": START,
         "code": {"title": "the table, in CQL", "lines": cut("text",
             "CREATE TABLE payments_by_account (",
             "  account_id text, created_at timestamp,",
             "  payment_id text,",
             "  merchant_id text, status text, ...",
             "  PRIMARY KEY ((account_id), created_at,",
             "    payment_id)",
             ") WITH CLUSTERING ORDER BY",
             "  (created_at DESC, payment_id ASC);")},
         "beats": [
             {"say": "This is the back office of your payment service. It keeps 50 million payments.",
              "voice": "This is the back office of your payment service. It keeps fifty million payments.",
              "mark": ["stmt"], "notes": [["top", "50 million payments", "sand"]]},
             {"say": "Omar runs your app. The app wants the payments of account `A-1001` from this morning.",
              "voice": "Omar runs your app. The app wants the payments of account A one thousand one from this morning.",
              "mark": ["omar"], "move": [[O_N, "req", 0]]},
             {"say": "Nina keeps one statement for each account. Its lines are sorted by date, newest first.",
              "mark": ["nina"], "notes": [["left", "Nina: node A", "sand"]]},
             {"say": "Ben keeps a copy at the next desk. In the code, each desk is a node, a server of Cassandra.",
              "mark": ["ben"], "notes": [["right", "Ben: node C, a copy", "sand"]]},
             {"say": "The statement of one account is a partition. The table says so in its key, line by line.",
              "mark": ["stmt"], "line": [0, 4, 5], "notes": [["top", "one statement: one partition", "sand"]]},
         ]},
        {"part": 0, "title": "The key picks the desk and the order",
         "chips": ["`token(account_id)`", "Murmur3 has no state", "Clustering columns sort the lines"],
         "show": BASE, "set": START,
         "code": {"title": "in cqlsh, query 1", "lines": cut("box1",
             "SELECT token(account_id), account_id,",
             "FROM payments.payments_by_account",
             "  WHERE account_id = 'A-1001';",
             "-4994511478997274402 |     A-1001",
             "2026-11-07 10:30:12.000000+0000 |  pay-81730",
             "2026-11-07 09:40:27.000000+0000 |  pay-81720",
             "2026-11-07 08:15:03.000000+0000 |  pay-81701",
             "2026-11-06 23:59:58.000000+0000 |  pay-81655")},
         "beats": [
             {"say": "The inner brackets hold the partition key, `account_id`. All rows with one account are one partition.",
              "voice": "The inner brackets hold the partition key, the account ID. All rows with one account are one partition.",
              "mark": ["stmt"], "line": [0, 1, 2]},
             {"say": "Cassandra hashes the key to a number, the token. The token of `A-1001` is the same on any machine.",
              "voice": "Cassandra hashes the key to a number, the token. The token of A one thousand one is the same on any machine.",
              "mark": ["stmt"], "line": [3], "notes": [["top", "the token: a hash", "plain"]]},
             {"say": "The token picks the replicas: the nodes that keep a copy. Here, those are the desks of Nina and Ben.",
              "mark": ["nina", "ben"], "move": [[S_N, "msg", 0], [S_B, "msg", 200]],
              "notes": [["top", "the token picks the nodes", "plain"]]},
             {"say": "The other key columns, `created_at` and `payment_id`, are the clustering columns. They give the order of the lines.",
              "voice": "The other key columns, created at and payment ID, are the clustering columns. They give the order of the lines.",
              "mark": ["stmt"], "line": [4, 5, 6, 7], "notes": [["top", "clustering: the line order", "plain"]]},
         ]},
        {"part": 0, "title": "A time window is one slice of one sheet",
         "chips": ["A new line at 09:00", "It lands in its sorted place", "The node reads one slice"],
         "show": BASE, "set": START,
         "code": {"title": "in cqlsh, queries 2 and 3", "lines": cut("box1",
             "INSERT INTO payments.payments_by_account",
             "  ('A-1001', '2026-11-07 09:00:00+0000',",
             "  'pay-81723', 'M-0042', 'AUTHORIZED', 2500,",
             "AND created_at >= '2026-11-07 08:00:00+0000'",
             "AND created_at < '2026-11-07 10:00:00+0000';",
             "09:40:27.000000+0000 |  pay-81720",
             "09:00:00.000000+0000 |  pay-81723",
             "08:15:03.000000+0000 |  pay-81701")},
         "beats": [
             {"say": "Omar adds a payment from nine o'clock, `pay-81723`. It is the last payment that he writes.",
              "voice": "Omar adds a payment from nine o'clock. It is the last payment that he writes.",
              "mark": ["omar"], "line": [0, 1, 2], "move": [[O_N, "req", 0]],
              "set": {"stmt": {"lines": LINES + ["new"]}}},
             {"say": "Then he asks for the window from eight to ten. Make a guess: where does the new line come back?",
              "mark": ["omar"], "line": [3, 4], "set": {"stmt": {"lines": LINES + ["new"]}}},
             {"say": "It comes back in its sorted place, between the line of 09:40 and the line of 08:15.",
              "voice": "It comes back in its sorted place, between the line of nine forty and the line of eight fifteen.",
              "mark": ["stmt"], "line": [5, 6, 7], "set": {"stmt": {"lines": LINES + ["new"]}},
              "move": [[S_N, "back", 0], [O_N, "back", 900, "back"]], "notes": [["top", "sorted on write", "mint"]]},
             {"say": "So a time window is one slice. The node jumps to the first line of the window and reads until the window ends.",
              "mark": ["nina"], "set": {"stmt": {"lines": LINES + ["new"]}}, "notes": [["left", "one slice, one read", "mint"]]},
         ]},
        {"part": 0, "title": "A question that skips a key column is refused",
         "chips": ["`=` on the partition key", "Clustering limited from the left", "Fewer than 100,000 values"],
         "show": BASE, "set": dict(START, stmt={"lines": LINES + ["new"]}),
         "code": {"title": "in cqlsh, query 4", "lines": cut("box1",
             "AND payment_id = 'pay-81723';",
             "PRIMARY KEY column \"payment_id\" cannot be",
             "restricted as preceding column \"created_at\"",
             "is not restricted",
             "WHERE status = 'FAILED';",
             "Cannot execute this query as it might",
             "involve data filtering and thus may have",
             "... use ALLOW FILTERING")},
         "beats": [
             {"say": "Now Omar asks for one payment id, with no date. The date column comes first in the key, so Cassandra refuses.",
              "voice": "Now Omar asks for one payment ID, with no date. The date column comes first in the key, so Cassandra refuses.",
              "mark": ["nina"], "line": [0, 1, 2, 3], "move": [[O_N, "kill", 0]],
              "notes": [["left", "refused: date skipped", "danger"]]},
             {"say": "The clustering columns can be limited only from the left, with one range at the end.",
              "mark": ["stmt"], "line": [1, 2]},
             {"say": "Then he asks for each failed payment. With no account, there is no token, so Cassandra asks for ALLOW FILTERING.",
              "voice": "Then he asks for each failed payment. With no account, there is no token, so Cassandra asks for allow filtering.",
              "mark": ["nina"], "line": [4, 5, 6, 7], "move": [[O_N, "kill", 0]]},
             {"say": "A partition never splits across nodes. The docs say: fewer than 100,000 values and less than 100 megabytes in one partition.",
              "voice": "A partition never splits across nodes. The docs say: fewer than one hundred thousand values, and less than one hundred megabytes.",
              "mark": ["stmt"], "notes": [["top", "under 100,000 values, 100 MB", "plain"]]},
             {"say": "A busy shop keyed by shop alone grows forever. So add the day or the hour to the partition key.",
              "mark": ["pay"], "notes": [["right", "add the day", "mint"]]},
         ]},
        # ================= part 2: every write adds
        {"part": 1, "title": "A write goes to notebook, memory, then disk",
         "chips": ["Commit log, then memtable", "Flush: an SSTable", "An SSTable never changes"],
         "show": BASE, "set": START,
         "code": {"title": "WideColumnTable.kt, and nodetool", "lines": cut("lab box2",
             "fun flush() {",
             "  if (memtable.isEmpty()) return",
             "  sstables += SSTable(memtable.mapValues {",
             "    (_, rows) -> TreeMap(rows) })",
             "  memtable.clear()",
             "}",
             "nodetool flush payments payments_by_account",
             "SSTable count: 1")},
         "beats": [
             {"say": "How does a new line get onto the statement? Omar sends a write, and Nina reads nothing first.",
              "mark": ["omar"], "move": [[O_N, "req", 0]]},
             {"say": "First, Nina writes the change in her notebook on disk, so it survives a crash. In the code, the notebook is the commit log.",
              "mark": ["book"], "set": {"book": {"rows": 5, "fresh": True}}, "notes": [["left", "notebook: the commit log", "sand"]]},
             {"say": "Then the change goes into the memtable, a sorted table in memory. Then Nina answers.",
              "mark": ["nina"], "set": {"book": {"rows": 5, "fresh": True}}, "move": [[O_N, "back", 0, "back"]],
              "notes": [["left", "memtable: sorted, in memory", "plain"]]},
             {"say": "When the memtable is full, the node flushes it to disk. The file is an S S table, and it never changes.",
              "mark": ["stmt"], "line": [0, 1, 2, 3, 4, 5], "set": {"book": {"rows": 5, "fresh": True}, "stmt": {"lines": LINES + ["new"], "pages": 1}},
              "move": [[S_N, "req", 0, "back"]], "notes": [["top", "flush: an SSTable", "plain"]]},
             {"say": "In the lab, `nodetool flush` does it by hand. After the first flush, the table had one S S table.",
              "voice": "In the lab, node tool flush does it by hand. After the first flush, the table had one S S table.",
              "mark": ["stmt"], "line": [6, 7], "set": {"stmt": {"lines": LINES + ["new"], "pages": 1}}},
         ]},
        {"part": 1, "title": "Each cell keeps its own time; the newest wins",
         "chips": ["`INSERT` and `UPDATE`: an upsert", "`WRITETIME`, in microseconds", "Last write wins, no error"],
         "show": BASE, "set": dict(START, stmt={"lines": LINES + ["new"], "pages": 1}),
         "code": {"title": "in cqlsh", "lines": cut("box2",
             "UPDATE payments.payments_by_account",
             "  SET status = 'CAPTURED'",
             "WRITETIME(status), WRITETIME(amount_minor)",
             "pay-81723 | CAPTURED",
             "writetime(status) | writetime(amount_minor)",
             "1797750046304590 |        1797750044632252")},
         "beats": [
             {"say": "Now Omar captures `pay-81723`: an `UPDATE` of one cell, the status. Nina adds a new line with a time on it.",
              "voice": "Now Omar captures the payment: an update of one cell, the status. Nina adds a new line with a time on it.",
              "mark": ["omar"], "line": [0, 1], "move": [[O_N, "req", 0]]},
             {"say": "`INSERT` and `UPDATE` are the same operation, an upsert. An insert of a key that exists gives no duplicate error.",
              "voice": "Insert and update are the same operation, an upsert. An insert of a key that exists gives no duplicate error.",
              "mark": ["nina"], "notes": [["left", "an upsert: no key error", "plain"]]},
             {"say": "Each cell has its own write time, in microseconds. The status cell was one point six seven seconds newer than the amount cell.",
              "mark": ["stmt"], "line": [2, 4, 5], "notes": [["top", "one row, two times", "plain"]]},
             {"say": "When a read finds two versions of a cell, the higher time wins. That rule is last write wins.",
              "mark": ["stmt"], "line": [5], "notes": [["top", "last write wins", "danger"]]},
             {"say": "The time comes from the clock of the client. A client with a fast clock wins, and nobody sees an error.",
              "mark": ["omar"], "notes": [["top", "the client clock decides", "danger"]]},
         ]},
        {"part": 1, "title": "A row lives in pieces until compaction merges them",
         "chips": ["`sstabledump`: nb-1, nb-2", "`nodetool compact`: nb-3", "Default: SizeTiered; docs: UCS"],
         "show": BASE, "set": dict(START, stmt={"lines": LINES + ["new"], "pages": 2}),
         "code": {"title": "sstabledump of each SSTable", "lines": cut("box2",
             "== nb-1-big-Data.db",
             "[status=AUTHORIZED ts=1797750044632252]",
             "== nb-2-big-Data.db",
             "[status=CAPTURED ts=1797750046304590]",
             "... compact payments payments_by_account",
             "nb-3-big-Data.db",
             "[status=CAPTURED ts=1797750046304590]")},
         "beats": [
             {"say": "After a second flush, the row of `pay-81723` is in two files. Make a guess: what does each file say?",
              "voice": "After a second flush, the row of that payment is in two files. Make a guess: what does each file say?",
              "mark": ["stmt"]},
             {"say": "The file `nb-1` still says AUTHORIZED. The file `nb-2` holds only the new status cell, CAPTURED.",
              "voice": "The first file still says authorized. The second file holds only the new status cell, captured.",
              "mark": ["stmt"], "line": [0, 1, 2, 3], "notes": [["top", "two pieces of one row", "plain"]]},
             {"say": "A read merges the pieces, and the newer time wins. The old line stays on disk.",
              "mark": ["nina"], "move": [[S_N, "back", 0]]},
             {"say": "In the background, compaction merges the files. After `nodetool compact`, one file `nb-3` held one row, with CAPTURED.",
              "voice": "In the background, compaction merges the files. After node tool compact, one new file held one row, with captured.",
              "mark": ["stmt"], "line": [4, 5, 6], "set": {"stmt": {"lines": LINES + ["line"], "pages": 0}},
              "notes": [["top", "compaction: one file", "mint"]]},
             {"say": "The default strategy of Cassandra five is SizeTiered. The docs recommend the Unified Compaction Strategy for most workloads.",
              "voice": "The default strategy of Cassandra five is size tiered. The docs recommend the unified compaction strategy for most workloads.",
              "mark": ["stmt"], "set": {"stmt": {"lines": LINES + ["line"], "pages": 0}}},
         ]},
        # ================= part 3: the erase fails, the void line works
        {"part": 2, "title": "An erased row comes back from the copy",
         "chips": ["Ben's desk is down", "Repair copies what a node lacks", "An erase leaves no trace"],
         "flat": {"svg": SEQ_ZOMBIE},
         "beats": [
             {"say": "Now a cancel. The test payment `pay-81655` must go, and Ben is away for an hour.",
              "voice": "Now a cancel. One test payment must go, and Ben is away for an hour.",
              "n": 0, "hi": ["p:Ben, node C"]},
             {"say": "Omar sends the delete to Nina. As a first fix, she erases the line.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben was away, so his copy still holds the row.",
              "n": 3, "hi": ["m2"]},
             {"say": "Ben comes back, and repair runs. Repair compares the copies and copies to each node the data that it lacks.",
              "n": 4, "hi": ["m3"]},
             {"say": "Nothing tells repair about the delete. So it copies the row back to Nina, and the cancelled payment is back.",
              "n": 5, "hi": ["m3", "m4"]},
         ]},
        {"part": 2, "title": "A delete writes a void line that wins",
         "chips": ["A delete is a write", "A tombstone: a time, no cells", "Repair copies the delete"],
         "show": BASE, "set": START,
         "code": {"title": "in cqlsh, blocks 1 and 2", "lines": cut("box3 text",
             "DELETE FROM payments.payments_by_account",
             "... AND payment_id = 'pay-81655';",
             "TRACING ON;",
             "(4 rows)",
             "Read 4 live rows and 1 tombstone cells",
             "del=deletedAt=...")},
         "beats": [
             {"say": "So Nina never erases. She writes a void line with a time on it, as a bank does.",
              "mark": ["stmt"], "line": [0, 1], "set": {"stmt": {"lines": LINES + ["crossed"]}},
              "notes": [["top", "a dated void line", "mint"]]},
             {"say": "In the code, the void line is a tombstone. A delete is a write, on the same path as each write.",
              "mark": ["book"], "set": {"stmt": {"lines": LINES + ["crossed"]}, "book": {"rows": 5, "fresh": True}},
              "notes": [["left", "a tombstone: a write", "sand"]]},
             {"say": "The tombstone is newer than the row, so it wins each merge. Now repair has something to copy.",
              "voice": "The tombstone is newer than the row, so it wins each merge. Now repair has a delete to copy.",
              "mark": ["ben"], "set": {"stmt": {"lines": LINES + ["crossed"]}}, "move": [[S_B, "msg", 0]],
              "notes": [["right", "Ben gets the void line", "mint"]]},
             {"say": "The read returns four rows. The trace says that it read four live rows and one tombstone cell.",
              "mark": ["stmt"], "line": [2, 3, 4], "set": {"stmt": {"lines": LINES + ["crossed"]}},
              "notes": [["top", "4 live rows, 1 tombstone", "plain"]]},
             {"say": "After a flush, `sstabledump` showed a new row for `pay-81655`, with a delete time and no cells.",
              "voice": "After a flush, the file dump showed a new row, with a delete time and no cells.",
              "mark": ["stmt"], "line": [5], "set": {"stmt": {"lines": LINES + ["crossed"]}}},
         ]},
        {"part": 2, "title": "Void lines stay ten days, and a key expires",
         "chips": ["`gc_grace_seconds = 864000`", "A node down 10 days: a zombie", "A TTL ends as a tombstone"],
         "show": BASE, "set": VOID,
         "code": {"title": "in cqlsh, blocks 3 and 4", "lines": cut("box3 text lab",
             "gc_grace_seconds = 864000",
             "it + gcGraceSeconds <= now",
             "INSERT INTO payments.idempotency_keys",
             "  ... USING TTL 10;",
             "idem-9b21 |  pay-81724 |              10",
             "(0 rows)",
             "Read 0 live rows and 1 tombstone cells")},
         "beats": [
             {"say": "How long does a void line stay? The table setting says eight hundred sixty-four thousand seconds: ten days.",
              "mark": ["stmt"], "line": [0], "notes": [["top", "10 days", "plain"]]},
             {"say": "After ten days, compaction can drop it. The lab checks that rule in `compact`.",
              "voice": "After ten days, compaction can drop it. The lab checks that rule in the compact function.",
              "mark": ["stmt"], "line": [1]},
             {"say": "A node down longer than ten days brings its deleted rows back to the others. Such a row is a zombie.",
              "mark": ["ben"], "set": {"ben": {"sleep": True}}, "notes": [["right", "down over 10 days", "danger"]]},
             {"say": "So repair each node more often than every ten days.",
              "mark": ["ben"], "set": {"ben": {"sleep": False}}, "move": [[S_B, "msg", 0]],
              "notes": [["right", "repair within 10 days", "mint"]]},
             {"say": "A time to live works the same way. Omar writes a key that lives ten seconds.",
              "mark": ["omar"], "line": [2, 3, 4], "move": [[O_N, "req", 0]]},
             {"say": "After ten seconds, the read returned zero rows, and the trace met one tombstone. An expired cell is a tombstone too.",
              "mark": ["stmt"], "line": [5, 6], "notes": [["top", "expired: a tombstone too", "plain"]]},
         ]},
        # ================= part 4: the queue in one sheet
        {"part": 3, "title": "A queue in one sheet steps over void lines",
         "chips": ["`payout_queue`: one partition", "2,000 payouts, 1,990 deleted", "10 live rows, 1,990 tombstones"],
         "show": BASE, "set": VOID,
         "code": {"title": "TombstoneDemo.kt, and its output", "lines": cut("demo box4",
             "runAll(session, done, 0 until processed)",
             "WHERE merchant_id = 'M-0042' LIMIT 10",
             "enqueued 2000 payouts,",
             "  processed and deleted 1990",
             "next batch: 10 payouts, 1990 to 1999",
             "Read 10 live rows and 1990 tombstone cells",
             "(see tombstone_warn_threshold)",
             "took 6259 microseconds on the server")},
         "beats": [
             {"say": "Ben keeps the open payouts of shop `M-0042` on one sheet, in the table `payout_queue`.",
              "voice": "Ben keeps the open payouts of one shop on one sheet, in the table payout queue.",
              "mark": ["pay"], "notes": [["right", "one shop, one sheet", "sand"]]},
             {"say": "Omar is the payout worker, and he deletes the line of each paid payout. Then he asks for the next ten.",
              "mark": ["omar"], "line": [0, 1], "move": [[O_B, "req", 0]], "set": {"pay": {"lines": ["crossed"] * 2 + ["line"] * 4}}},
             {"say": "The demo writes two thousand payouts and deletes the first one thousand nine hundred ninety. Make a guess: what does the read of ten meet?",
              "mark": ["pay"], "line": [2, 3], "set": {"pay": {"lines": ["crossed"] * 5 + ["line"]}}},
             {"say": "It returns ten payouts. But the trace says ten live rows and one thousand nine hundred ninety tombstone cells.",
              "mark": ["pay"], "line": [4, 5], "set": {"pay": {"lines": ["crossed"] * 5 + ["line"]}},
              "move": [[O_B, "back", 0, "back"]], "notes": [["right", "10 live, 1,990 void", "danger"]]},
             {"say": "Each void line lies at the front of the sheet, and the read steps over each one. The server added a warning.",
              "mark": ["ben"], "line": [6], "set": {"pay": {"lines": ["crossed"] * 5 + ["line"]}}},
             {"say": "Over three runs, the read took four to six point three milliseconds on the server.",
              "mark": ["pay"], "line": [7], "set": {"pay": {"lines": ["crossed"] * 5 + ["line"]}},
              "notes": [["right", "4.0 to 6.3 ms", "plain"]]},
         ]},
        {"part": 3, "title": "Past 100,000 void lines, the read fails",
         "chips": ["`tombstone_failure_threshold: 100000`", "No error at write time", "A tombstone storm"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["crossed"] * 5 + ["line"]}),
         "code": {"title": "cassandra.yaml, and the demo with 101000", "lines": cut("text box4",
             "tombstone_warn_threshold: 1000",
             "tombstone_failure_threshold: 100000",
             "-Pargs=101000",
             "read failed: Cassandra failure during read",
             "Scanned over 100001 tombstones during query",
             "... query aborted")},
         "beats": [
             {"say": "Two settings of the server set the limits: a warning at one thousand, and a failure at one hundred thousand.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "Then the demo deletes one hundred one thousand payouts and reads the next ten.",
              "mark": ["omar"], "line": [2], "set": {"pay": {"lines": ["crossed"] * 6}}, "move": [[O_B, "req", 0]]},
             {"say": "The read fails. The server log says that it scanned over one hundred thousand and one tombstones.",
              "mark": ["ben"], "line": [3, 4, 5], "set": {"pay": {"lines": ["crossed"] * 6}}, "move": [[O_B, "kill", 0]],
              "notes": [["right", "read failed", "danger"]]},
             {"say": "Nothing failed at write time. That failure is a tombstone storm.",
              "mark": ["pay"], "set": {"pay": {"lines": ["crossed"] * 6}}, "notes": [["top", "a tombstone storm", "danger"]]},
             {"say": "The void lines stay ten days. A shop with thirty thousand payouts a day passes one hundred thousand in four days.",
              "mark": ["pay"], "set": {"pay": {"lines": ["crossed"] * 6}}, "notes": [["right", "100,000 in 4 days", "danger"]]},
         ]},
        {"part": 3, "title": "Start after the last paid id, and meet none",
         "chips": ["`payout_id > 1989`", "10 live rows, 0 tombstones", "Or a time bucket with a TTL"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["crossed"] * 5 + ["line"]}),
         "code": {"title": "in cqlsh, after the demo", "lines": cut("box4",
             "SELECT payout_id FROM payments.payout_queue",
             "WHERE merchant_id = 'M-0042'",
             "AND payout_id > 1989 LIMIT 10;",
             "Read 10 live rows and 0 tombstone cells")},
         "beats": [
             {"say": "The fix: Omar keeps a bookmark, the last payout id that he paid. That id was one thousand nine hundred eighty-nine.",
              "voice": "The fix: Omar keeps a bookmark, the last payout ID that he paid. That ID was one thousand nine hundred eighty-nine.",
              "mark": ["omar"], "line": [2], "notes": [["top", "a bookmark: the last id", "mint"]]},
             {"say": "He asks for the payouts after it. The read jumps past the void lines.",
              "mark": ["pay"], "line": [0, 1, 2], "set": {"pay": {"lines": ["skip"] * 5 + ["line"]}},
              "move": [[O_B, "req", 0], [O_B, "back", 1200, "back"]]},
             {"say": "On the same partition, the trace said ten live rows and zero tombstone cells.",
              "mark": ["pay"], "line": [3], "set": {"pay": {"lines": ["skip"] * 5 + ["line"]}},
              "notes": [["right", "10 live, 0 void", "mint"]]},
             {"say": "The second fix: do not delete. Put a time bucket in the partition key, and let old buckets expire with a time to live.",
              "mark": ["pay"], "set": {"pay": {"lines": ["skip"] * 5 + ["line"]}}, "notes": [["right", "a bucket per day", "plain"]]},
             {"say": "A real work queue belongs in a log such as Kafka, where a read deletes nothing.",
              "mark": ["pay"], "set": {"pay": {"lines": ["skip"] * 5 + ["line"]}}},
         ]},
        # ================= part 5: a question with no account
        {"part": 4, "title": "A question with no account reads each sheet",
         "chips": ["`ALLOW FILTERING`: a full scan", "17 ranges, 2 SSTables", "6 rows read for 2"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["skip"] * 5 + ["line"]}),
         "code": {"title": "in cqlsh, block 1, and its trace", "lines": cut("box5",
             "WHERE status = 'FAILED' ALLOW FILTERING;",
             "pay-81720 (A-1001) and pay-81724 (A-2002)",
             "Submitting range requests on 17 ranges",
             "Executing seq scan across 2 sstables",
             "Read 6 live rows and 1 tombstone cells")},
         "beats": [
             {"say": "Now support wants each failed payment, of any account. No sheet is sorted by status.",
              "mark": ["omar"], "move": [[O_N, "kill", 0]], "notes": [["top", "failed, any account", "sand"]]},
             {"say": "With ALLOW FILTERING, Cassandra takes the query. The docs say that it runs a full scan.",
              "voice": "With allow filtering, Cassandra takes the query. The docs say that it runs a full scan.",
              "mark": ["nina", "ben"], "line": [0], "move": [[O_N, "req", 0], [O_B, "req", 0]]},
             {"say": "It returned two payments. The trace says that the node asked seventeen ranges, each slice of the ring.",
              "mark": ["nina", "ben"], "line": [1, 2], "move": [[O_N, "back", 0, "back"], [O_B, "back", 0, "back"]],
              "notes": [["top", "17 ranges", "danger"]]},
             {"say": "It read two files from start to end: six live rows and one tombstone, to return two rows.",
              "mark": ["stmt"], "line": [3, 4], "notes": [["top", "6 rows read for 2", "danger"]]},
             {"say": "With fifty million payments on twelve nodes, each request reads fifty million rows. It is safe only inside one partition.",
              "mark": ["nina", "ben"], "notes": [["top", "safe in one partition", "plain"]]},
         ]},
        {"part": 4, "title": "An index at each node cuts rows, not nodes",
         "chips": ["`CREATE INDEX ... USING 'sai'`", "2 rows read for 2", "Still 17 ranges"],
         "show": BASE + ["idxn", "idxb"], "set": dict(VOID, pay={"lines": ["skip"] * 5 + ["line"]}),
         "code": {"title": "in cqlsh, blocks 2 and 3", "lines": cut("box5",
             "CREATE INDEX IF NOT EXISTS",
             "  payments_by_account_status",
             "  ... (status) USING 'sai';",
             "Submitting range requests on 17 ranges",
             "using index payments_by_account_status",
             "Read 2 live rows and 0 tombstone cells")},
         "beats": [
             {"say": "Cassandra five adds a storage-attached index. Each node writes an index card of its own data, next to its files.",
              "mark": ["idxn", "idxb"], "line": [0, 1, 2], "notes": [["top", "an index at each node", "plain"]]},
             {"say": "The same query, with no ALLOW FILTERING, returned the same two payments. The trace says that it read two live rows.",
              "voice": "The same query, with no allow filtering, returned the same two payments. The trace says that it read two live rows.",
              "mark": ["idxn"], "line": [4, 5], "notes": [["top", "2 rows read for 2", "mint"]]},
             {"say": "But Omar still asks each node, because any node can hold a failed payment. The trace still says seventeen ranges.",
              "mark": ["omar"], "line": [3], "move": [[O_N, "req", 0], [O_B, "req", 0], [O_N, "back", 1200, "back"], [O_B, "back", 1200, "back"]],
              "notes": [["top", "still 17 ranges", "danger"]]},
             {"say": "Each write also pays to keep the index current. So an index fits a query that runs a few times a minute.",
              "mark": ["idxb"]},
             {"say": "A question that the app asks often gets its own table, such as failed payments by day.",
              "mark": ["stmt"], "remove": ["idxn", "idxb"], "notes": [["top", "a new table for it", "mint"]]},
         ]},
        # ================= part 6: one claim of one key
        {"part": 5, "title": "Two retries both win a plain insert",
         "chips": ["An idempotency key", "Two upserts, no error", "The later write wins"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["skip"] * 5 + ["line"]}),
         "code": {"title": "in cqlsh", "lines": cut("box6",
             "INSERT INTO payments.idempotency_keys",
             "  VALUES ('idem-c400', 'pay-81723');",
             "INSERT INTO payments.idempotency_keys",
             "  VALUES ('idem-c400', 'pay-81799');",
             "idem-c400 |  pay-81799")},
         "beats": [
             {"say": "A client retries a payment. Each request carries one idempotency key, a unique id for the payment.",
              "voice": "A client retries a payment. Each request carries one idempotency key, a unique ID for the payment.",
              "mark": ["omar"], "notes": [["top", "one key, two requests", "sand"]]},
             {"say": "The two requests reach Nina and Ben at the same moment, and each one inserts the key.",
              "mark": ["nina", "ben"], "line": [0, 1, 2, 3], "move": [[O_N, "req", 0], [O_B, "req", 200]]},
             {"say": "An insert is an upsert, so each insert succeeds. Each request believes that it made the payment.",
              "mark": ["omar"], "move": [[O_N, "back", 0, "back"], [O_B, "back", 200, "back"]],
              "notes": [["top", "both succeed: no error", "danger"]]},
             {"say": "In the lab, two plain inserts gave no error, and the read gave the second value. The customer pays two times.",
              "mark": ["stmt"], "line": [4], "notes": [["top", "the customer pays twice", "danger"]]},
         ]},
        {"part": 5, "title": "IF NOT EXISTS lets only the first claim win",
         "chips": ["A lightweight transaction", "`True`, then `False` with `pay-81723`", "Paxos adds round trips"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["skip"] * 5 + ["line"]}),
         "code": {"title": "in cqlsh", "lines": cut("box6",
             "VALUES ('idem-7f3a', 'pay-81723')",
             "  IF NOT EXISTS;",
             "VALUES ('idem-7f3a', 'pay-81799')",
             "  IF NOT EXISTS;",
             " [applied]",
             "      True",
             " [applied] | idem_key  | payment_id",
             "     False | idem-7f3a |  pay-81723")},
         "beats": [
             {"say": "Now Omar claims the key with IF NOT EXISTS. That write is a lightweight transaction.",
              "voice": "Now Omar claims the key with if not exists. That write is a lightweight transaction.",
              "mark": ["omar"], "line": [0, 1], "move": [[O_N, "req", 0]]},
             {"say": "The replicas first agree, with a round of Paxos, that the key is absent. Only then do they write.",
              "mark": ["nina", "ben"], "move": [[S_N, "msg", 0, "back"], [S_B, "msg", 0, "back"]],
              "notes": [["top", "a round of Paxos", "plain"]]},
             {"say": "The first claim returned true. Make a guess: what does the second claim get?",
              "mark": ["nina"], "line": [4, 5], "move": [[O_N, "back", 0, "back"]]},
             {"say": "The second claim returned false, with the row that won. So the late retry returns the payment of the winner.",
              "mark": ["ben"], "line": [2, 3, 6, 7], "move": [[O_B, "req", 0], [O_B, "back", 900, "back"]],
              "notes": [["right", "False: pay-81723", "mint"]]},
             {"say": "The docs warn of a cost, because Paxos adds round trips between the replicas. The lab has one node, so it cannot show it.",
              "mark": ["nina", "ben"], "notes": [["top", "Paxos: more round trips", "danger"]]},
             {"say": "So keep a lightweight transaction for the few writes that must not race, such as a key claim.",
              "mark": ["omar"]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, cqlsh and Gradle", "12 tests fail, then pass", "No Docker for the lab"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4 box6 run_l05stub",
             "cd labs",
             "docker compose -f env/cassandra.yml up -d --wait",
             "docker compose -f env/cassandra.yml exec cassandra cqlsh",
             "./gradlew :nosql:demo",
             "  -Pmain=sfz.model.l05.demo.TombstoneDemoKt",
             "next batch: 10 payouts, 1990 to 1999",
             "docker compose -f env/cassandra.yml down -v",
             "./gradlew :nosql:test --tests 'sfz.model.l05.*'",
             "12 tests completed, 12 failed",
             "nosql/src/main/kotlin/sfz/model/l05/WideColumnTable.kt",
             "./gradlew :nosql:test --tests 'sfz.model.l05.*'",
             "All 12 tests in WideColumnTableTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Cassandra with Docker, and open cqlsh.",
              "voice": "Now do it on your own computer. From the labs folder, start Cassandra with Docker, and open C Q L shell.",
              "line": [0, 1, 2]},
             {"say": "On the test Mac, the start took fifty-nine seconds. Run the boxes of each part in that shell.",
              "line": [1, 2]},
             {"say": "Then run the tombstone demo with Gradle, and read the trace. Stop Cassandra when you are done.",
              "line": [3, 4, 5, 6]},
             {"say": "The lab needs no Docker: it is a small Kotlin model of one table. At first, all twelve tests failed.",
              "line": [7, 8]},
             {"say": "Write the filter rules, the merge, the select and the compaction in `WideColumnTable.kt`.",
              "voice": "Write the filter rules, the merge, the select and the compaction in wide column table dot K T.",
              "line": [9]},
             {"say": "Run the tests again. The last test is the zombie: a tombstone dropped before repair lets the row come back.",
              "line": [10, 11]},
         ]},
        {"part": 5, "title": "Next morning, one account still reads one sheet",
         "chips": ["A slice of one partition", "Void lines, ten days", "A claim with IF NOT EXISTS"],
         "show": BASE, "set": dict(VOID, pay={"lines": ["skip"] * 5 + ["line"]}),
         "code": {"title": "What to look for", "lines": cut("demo text",
             "PRIMARY KEY ((merchant_id), payout_id)",
             "DELETE FROM payments.payout_queue",
             "nodetool tablestats",
             "tombstone_warn_threshold")},
         "beats": [
             {"say": "The next morning, Omar asks for the payments of `A-1001` again. Nina reads one slice of one statement.",
              "voice": "The next morning, Omar asks for the payments of A one thousand one again. Nina reads one slice of one statement.",
              "mark": ["stmt"], "move": [[O_N, "req", 0], [S_N, "back", 700], [O_N, "back", 1400, "back"]],
              "notes": [["top", "one slice of one sheet", "mint"]]},
             {"say": "The payout read starts after the last paid id, and each key claim uses IF NOT EXISTS.",
              "voice": "The payout read starts after the last paid ID, and each key claim uses if not exists.",
              "mark": ["pay"], "notes": [["right", "start after the last id", "mint"]]},
             {"say": "In your code, look for a table that deletes rows from one partition, such as a list of jobs.",
              "mark": ["pay"], "line": [0, 1], "notes": [["top", "a delete from one partition?", "sand"]]},
             {"say": "On your servers, read `nodetool tablestats` for the tombstones of each read. Search the server log for the tombstone warning.",
              "voice": "On your servers, read node tool table stats for the tombstones of each read. Search the server log for the tombstone warning.",
              "mark": ["ben"], "line": [2, 3]},
             {"say": "Before a table goes live, multiply the busiest write rate by the time that the key stays the same.",
              "mark": ["stmt"], "notes": [["top", "rate times time", "plain"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    # technical nouns: the CQL words ALLOW FILTERING and clustering column, a server warning, the token ring
    ok_ing = {"morning", "nothing", "thing", "string", "setting", "clustering", "filtering", "warning", "ring"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/model-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
