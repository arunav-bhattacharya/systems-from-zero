#!/usr/bin/env python3
"""The story video of stream-01, "Two systems, one truth: dual writes and change data capture": writes
content/story/stream-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/stream01_stage.py):
the same coffee shop, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop. Each card payment goes on a line of the notebook by the till (a table in PostgreSQL, and its WAL), and support staff search a copy in the index binder (a search index such as OpenSearch).
- The people: Anna captures pay-981 and Ben refunds it at the same moment (the two clients). Nina is the clerk who copies the notebook into the binder with a red bookmark (the follower and its replication slot).
- The stake: the notebook says REFUNDED, the binder says CAPTURED, no call failed, so nothing retries and nobody knows.
- Steps 1 to 4 (part 1): one payment, two copies; a phone call (a GC pause) splits them; a sequence diagram of the four writes, six orders and two that differ; no error, so a retry never runs; a crash opens a second gap; the lab race with two latches.
- Steps 5 to 7 (part 2): one transaction across both fails (the index has no prepare call); one system of record; the row lock makes the refund wait (1897.261 ms in psql, the table ends REFUNDED); Nina follows the log; the price is lag.
- Steps 8 to 11 (part 3): the notebook is the WAL, an LSN for each place, wal_level = logical, the slot, the output plugin; the peek lists 768 CAPTURED then 769 REFUNDED; poll applies, stores the LSN, then confirms (a sequence diagram and ChangeFollower.poll); Debezium does this job.
- Steps 12 to 14 (part 4): copy first and slot later loses the refund at 10:00:02; slot first, then copy (bootstrap), and a repeat writes the same full row; CDC is at-least-once, so skip each commit at or before the stored LSN.
- Steps 15 to 17 (part 5): Nina is away: 9.4, 18.7 and 37.6 MB of kept WAL; an idle RDS slot filled 200 GiB in less than two weeks; measure, heartbeat, cap and drop each slot; 176 bytes after the confirm.
- Step 18: how to do it on your computer (11 tests fail, then pass).
- The first fix that fails: a retry, and then one transaction across both stores. No call failed, and the index has no prepare step.
- The turn: only the notebook takes writes, and Nina copies each committed line in commit order, with a bookmark that she moves after the binder has the line. The bookmark goes in before the copy.
- The real thing: DualWrite.setStatus and race, the psql boxes (two terminals, the slot, the peek, the advance, the kept WAL), ChangeFollower.poll and bootstrap, and the Gradle output, in code panels.
- The cost or the limit: lag; repeats (at-least-once); a slot that nobody moves keeps WAL until the disk is full, and a cap breaks the slot.
- The return: the next morning, support looks up pay-981, and the binder says REFUNDED. In your code, look for a save that a second client call follows, and on your servers for a slot that nobody reads.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from stream01_stage import STAGE, page, TWO, BULK, AN, BN, AB, BB, NK, NB   # noqa: E402
from flat import seq                                                       # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = ROOT / "brief/gen/runs/stream-01"
LESSON = json.loads((ROOT / "content/lessons/stream-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "dw": (LAB / "solution/kotlin/sfz/stream/l01/DualWrite.kt").read_text(),
    "cf": (LAB / "solution/kotlin/sfz/stream/l01/ChangeFollower.kt").read_text(),
    "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && ./gradlew :sql:test --tests 'sfz.stream.l01.*'",
}
for f in RUN.glob("*.txt"):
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


PAY = "pay nine eight one"
HIDE = {AB: "hide", BB: "hide"}
OK = {"rows": ["pay-981", "REFUNDED"], "mark": None}
BAD = {"rows": ["pay-981", "CAPTURED"], "mark": "bad"}
BASE = ["book", "anna", "ben", "binder"]
ALL = ["book", "anna", "ben", "nina", "binder", "shelf"]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Anna's telephone (the pause between the two writes) and a gauge on the kept WAL (the slot alert)
things["phone"] = {"kind": "Telephone", "at": [-12, 12], "phone": None, "name": "Phone", "opts": {"state": "down"}}
things["gauge"] = {"kind": "Gauge", "at": [-15, -6], "phone": None, "name": "Slot alert", "opts": {"value": 0.2}}

SEQ_RACE = seq(["Anna", "Notebook", "Binder", "Ben"], [
    {"from": "Anna", "to": "Notebook", "label": "UPDATE CAPTURED"},
    {"from": "Ben", "to": "Notebook", "label": "UPDATE REFUNDED"},
    {"from": "Ben", "to": "Binder", "label": "REFUNDED"},
    {"from": "Anna", "to": "Binder", "label": "CAPTURED"},
], label="The dual-write race: the notebook ends REFUNDED, the binder ends CAPTURED")

SEQ_POLL = seq(["Notebook", "Nina", "Binder"], [
    {"from": "Nina", "to": "Notebook", "label": "peek the slot"},
    {"from": "Notebook", "to": "Nina", "label": "768, then 769", "kind": "reply"},
    {"from": "Nina", "to": "Binder", "label": "put pay-981"},
    {"from": "Nina", "to": "Binder", "label": "markApplied(lsn)"},
    {"from": "Nina", "to": "Notebook", "label": "confirm(lsn)"},
], label="The follower peeks, applies each commit, stores its LSN, then confirms")

STORY = {
    "slug": "stream-01", "lesson": "stream-01", "section": 0,
    "title": "One notebook, one binder, one clerk: dual writes and change data capture",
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
        # ================= part 1: a dual write splits the order
        {"part": 0, "title": "One payment lives in two places",
         "chips": ["PostgreSQL and a search index", "`pay-981`: captured, then refunded", "Two copies must agree"],
         "show": BASE, "set": {"book": page([], mark=None), "binder": {"rows": ["pay-981"], "mark": None}},
         "beats": [
             {"say": "It is a busy day at your coffee shop. Each card payment goes on a line of the notebook by the till.",
              "mark": ["book"], "notes": [["top", "the notebook by the till", "sand"]]},
             {"say": "Support staff search a copy of the payments in the index binder at their desk.",
              "mark": ["binder"], "notes": [["top", "a copy in the binder", "sand"]]},
             {"say": "In the code, the notebook is a table in PostgreSQL. The binder is a search index, such as OpenSearch.",
              "voice": "In the code, the notebook is a table in Postgres. The binder is a search index, such as Open Search.",
              "mark": ["binder"], "notes": [["top", "notebook: PostgreSQL; binder: the index", "sand"]]},
             {"say": "Anna captures the payment `pay-981`, and Ben refunds it. The status goes from `AUTHORIZED` to `CAPTURED`, then to `REFUNDED`.",
              "voice": f"Anna captures the payment {PAY}, and Ben refunds it. The status goes from authorized to captured, then to refunded.",
              "mark": ["anna", "ben"]},
             {"say": "Each cashier writes the notebook first, then the binder. What can go wrong with two writes?",
              "mark": ["anna", "ben"], "notes": [["top", "two writes for one change", "plain"]]},
         ]},
        {"part": 0, "title": "A phone call splits notebook and binder",
         "chips": ["`setStatus`: the table, then the index", "Each call returns OK", "`REFUNDED` and `CAPTURED`"],
         "show": BASE + ["phone"], "set": {"book": page([], mark=None), "binder": {"rows": ["pay-981"], "mark": None}},
         "code": {"title": "DualWrite.kt", "lines": cut("dw",
             "fun setStatus(db: Connection,",
             "  index: SearchIndex, id: String,",
             "  status: String, between: () -> Unit = {})",
             "  db.prepareStatement(",
             "    \"UPDATE payment SET status = ?",
             "      WHERE id = ?\")",
             "  between()",
             "  index.setStatus(id, status)")},
         "beats": [
             {"say": "Anna writes `CAPTURED` in the notebook. Then her phone rings, and she stops before the binder.",
              "voice": "Anna writes captured in the notebook. Then her phone rings, and she stops before the binder.",
              "mark": ["phone"], "line": [3, 4, 5], "set": {"book": page(TWO[:1]), "phone": {"state": "ring"}},
              "move": [[AN, "write", 0]]},
             {"say": "Ben writes `REFUNDED` in the notebook, and then in the binder.",
              "voice": "Ben writes refunded in the notebook, and then in the binder.",
              "mark": ["ben"], "line": [3, 4, 5, 7], "set": {"book": page(TWO), "phone": {"state": "up"}, "binder": OK},
              "move": [[BN, "write", 0], [BB, "write", 900]]},
             {"say": "Anna comes back and writes the binder with her old status, `CAPTURED`.",
              "voice": "Anna comes back and writes the binder with her old status, captured.",
              "mark": ["anna"], "line": [7], "set": {"book": page(TWO), "binder": BAD}, "move": [[AB, "write", 0]]},
             {"say": "Now the notebook says `REFUNDED`, and the binder says `CAPTURED`. Each call returned OK.",
              "voice": "Now the notebook says refunded, and the binder says captured. Each call returned okay.",
              "mark": ["binder"], "set": {"book": page(TWO), "binder": BAD},
              "notes": [["top", "table REFUNDED, index CAPTURED", "danger"]]},
             {"say": "In the code, `setStatus` writes the table, then the index. A garbage collection pause opens the same gap as the phone call.",
              "voice": "In the code, set status writes the table, then the index. A garbage collection pause opens the same gap as the phone call.",
              "mark": ["phone"], "line": [6], "set": {"book": page(TWO), "binder": BAD},
              "notes": [["top", "the gap between two lines", "plain"]]},
         ]},
        {"part": 0, "title": "Four writes, and nothing puts them in order",
         "chips": ["Four writes, two stores", "6 orders, 2 differ", "Timing hides the bug"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Here are the four writes, from top to bottom. Anna updates the notebook first, and Ben updates it second.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "So the notebook ends with the refund.",
              "n": 2, "hi": ["m1", "p:Notebook"]},
             {"say": "Then Ben writes the binder, and Anna writes it last. So the binder ends with the capture.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Make a guess: each cashier keeps the order of the two writes. Of all those orders, how many leave the copies different?",
              "n": 4},
             {"say": "There are six orders, and two of them differ. In the other four, the order happens to work, so the tests pass most days.",
              "n": 4, "hi": ["p:Notebook", "p:Binder"]},
         ]},
        {"part": 0, "title": "No call fails, so no retry runs",
         "chips": ["The lab forces the race", "Two latches fix the order", "A crash opens a second gap"],
         "show": BASE + ["phone"], "set": {"book": page(TWO), "binder": BAD, "phone": {"state": "down"}},
         "code": {"title": "DualWrite.kt, race", "lines": cut("dw",
             "val captureInDb = CountDownLatch(1)",
             "val refundDone = CountDownLatch(1)",
             "setStatus(capture, index, id, \"CAPTURED\",",
             "  between = {",
             "    captureInDb.countDown()",
             "    refundDone.await(10, TimeUnit.SECONDS)",
             "  })",
             "setStatus(refund, index, id, \"REFUNDED\")")},
         "beats": [
             {"say": "A first fix is a retry. But a retry repeats a failed call, and here no call failed.",
              "mark": ["binder"], "notes": [["top", "first fix fails: a retry", "danger"]]},
             {"say": "So no retry runs, and no log line shows the split. The binder stays wrong until `pay-981` changes again, and that can be never.",
              "voice": f"So no retry runs, and no log line shows the split. The binder stays wrong until {PAY} changes again, and that can be never.",
              "mark": ["binder"]},
             {"say": "A crash opens a second gap. If the program dies between the two writes, the binder never gets the change.",
              "mark": ["anna"], "notes": [["left", "a crash: no binder write", "danger"]]},
             {"say": "The lab forces the race with two latches. A latch is a gate that opens when its count reaches zero.",
              "mark": ["anna", "ben"], "line": [0, 1]},
             {"say": "Anna waits inside `between` until Ben writes both places. On the test Mac, this race test passed.",
              "voice": "Anna waits inside between until Ben writes both places. On the test Mac, this race test passed.",
              "mark": ["anna"], "line": [2, 3, 4, 5, 6, 7]},
             {"say": "Both faults have one root: each store applies the writes in the order that they reach it. So who picks one order?",
              "mark": ["book", "binder"], "notes": [["top", "two stores, two orders", "danger"]]},
         ]},
        # ================= part 2: one writer, and the copies follow
        {"part": 1, "title": "One transaction across both stores cannot start",
         "chips": ["Two-phase commit needs a prepare", "The index API has no prepare", "Each payment waits for the index"],
         "show": BASE, "set": {"book": page(TWO), "binder": BAD},
         "beats": [
             {"say": "Your next idea is one transaction across the notebook and the binder. Two-phase commit does that across machines.",
              "mark": ["book", "binder"]},
             {"say": "Two-phase commit needs a prepare step on each side. A prepare is a promise to commit later.",
              "mark": ["book"]},
             {"say": "The OpenSearch document calls are index, get, update, delete, bulk and a few more. None of them prepares.",
              "voice": "The Open Search document calls are index, get, update, delete, bulk and a few more. None of them prepares.",
              "mark": ["binder"], "notes": [["top", "the index cannot prepare", "danger"]]},
             {"say": "Even with a prepare, each payment holds its row lock while it waits for the binder. A binder outage stops each payment.",
              "mark": ["anna", "ben"], "notes": [["top", "the second fix fails too", "danger"]]},
             {"say": "So you remove the second write. Then who keeps the binder correct?",
              "mark": ["binder"], "links": HIDE},
         ]},
        {"part": 1, "title": "The notebook takes every write and picks the order",
         "chips": ["One system of record", "The refund waits for the row lock", "Nobody writes the index yet"],
         "callout": ["insight", "Rule", "One store picks the order, and each copy follows its log."],
         "show": BASE, "set": {"book": page([], mark=None), "binder": {"rows": ["pay-981"], "mark": None}}, "links": HIDE,
         "code": {"title": "psql, two terminals", "lines": cut("box2",
             "-- terminal 1: the capture client",
             "BEGIN;",
             "UPDATE payment SET status = 'CAPTURED'",
             "  WHERE id = 'pay-981';",
             "-- terminal 2: the refund client",
             "UPDATE payment SET status = 'REFUNDED'",
             "-- terminal 1",
             "COMMIT;")},
         "beats": [
             {"say": "Give the data one writer. Choose one system of record: the store whose data counts as the truth.",
              "mark": ["book"], "notes": [["top", "notebook: the system of record", "sand"]]},
             {"say": "Here it is the notebook. Anna and Ben write only the notebook, and nobody at the till writes the binder.",
              "mark": ["anna", "ben"]},
             {"say": "Anna updates the row of the payment. She holds its row lock until she commits.",
              "mark": ["anna"], "line": [0, 1, 2, 3], "set": {"book": page(TWO[:1])}, "move": [[AN, "write", 0]]},
             {"say": "Ben updates the same row, so he waits for the lock.",
              "mark": ["ben"], "line": [4, 5], "move": [[BN, "write", 0]],
              "notes": [["left", "the refund waits", "plain"]]},
             {"say": "Anna commits, and only then Ben finishes. The database settles the race.",
              "mark": ["book"], "line": [6, 7], "set": {"book": page(TWO)}},
         ]},
        {"part": 1, "title": "Nina copies the notebook, and the price is lag",
         "chips": ["The refund waited for the commit", "The table ends `REFUNDED`", "The index hears each change late"],
         "show": ALL, "set": {"book": page(TWO), "binder": {"rows": ["pay-981"], "mark": None}, "shelf": {"books": []}},
         "links": HIDE,
         "code": {"title": "Output on the test Mac", "lines": cut("box2 run_r01_t2",
             "UPDATE 1",
             "Time: 1897.261 ms (00:01.897)",
             "   id    |   status",
             "---------+------------",
             " pay-981 | REFUNDED",
             " pay-982 | AUTHORIZED",
             "(2 rows)")},
         "beats": [
             {"say": "On the test Mac, the refund in terminal 2 waited 1897 milliseconds. That was only the time before the commit in terminal 1.",
              "voice": "On the test Mac, the refund in terminal two waited one thousand eight hundred ninety-seven milliseconds. That was only the time before the commit in terminal one.",
              "mark": ["ben"], "line": [0, 1]},
             {"say": "The table ends with `REFUNDED`. One store picked one order.",
              "voice": "The table ends with refunded. One store picked one order.",
              "mark": ["book"], "line": [4]},
             {"say": "Now Nina copies each line of the notebook into the binder, in line order. In the code, Nina is a follower of the log.",
              "mark": ["nina"], "set": {"binder": OK}, "move": [[NK, "req", 0], [NB, "write", 900]],
              "notes": [["right", "Nina: the follower", "sand"]]},
             {"say": "The price is lag. The binder hears of each change after the commit, so a fast search can show the old status.",
              "mark": ["binder"], "set": {"binder": OK}, "notes": [["right", "the price is lag", "plain"]]},
             {"say": "Lag ends when Nina catches up, and the split of a dual write never ends. But how does Nina miss no line?",
              "mark": ["nina"], "set": {"binder": OK}},
         ]},
        # ================= part 3: change data capture reads the WAL
        {"part": 2, "title": "The notebook is the write-ahead log",
         "chips": ["`wal_level = logical`", "A slot and an output plugin", "The slot keeps log for its reader"],
         "show": ALL, "set": {"book": page(TWO, mark=0), "binder": {"rows": ["pay-981"], "mark": None}, "shelf": {"books": []}},
         "links": HIDE,
         "code": {"title": "psql", "lines": cut("box2 box3 run_r01_setup",
             "SELECT * FROM",
             "  pg_create_logical_replication_slot(",
             "    'search_index', 'test_decoding');",
             "  slot_name   |    lsn",
             " search_index | 0/1C2FD28",
             "SELECT lsn, xid, data FROM",
             "  pg_logical_slot_peek_changes(",
             "    'search_index', NULL, NULL);")},
         "beats": [
             {"say": "In the code, the notebook is the write-ahead log, the WAL. PostgreSQL writes each change there before it changes the data files.",
              "voice": "In the code, the notebook is the write-ahead log, the W A L. Postgres writes each change there before it changes the data files.",
              "mark": ["book"], "notes": [["top", "the notebook is the WAL", "sand"]]},
             {"say": "Each place in the log has a log sequence number, the LSN. A larger LSN is later.",
              "voice": "Each place in the log has a log sequence number, the L S N. A larger L S N is later.",
              "mark": ["book"]},
             {"say": "Change data capture reads that log and turns it into row changes. The setting `wal_level = logical` writes enough detail for each row.",
              "voice": "Change data capture reads that log and turns it into row changes. The setting W A L level logical writes enough detail for each row.",
              "mark": ["book"], "notes": [["top", "change data capture: CDC", "plain"]]},
             {"say": "Nina's red bookmark is a logical replication slot: it records how far one reader got. PostgreSQL keeps each line that the slot needs.",
              "voice": "Nina's red bookmark is a logical replication slot: it records how far one reader got. Postgres keeps each line that the slot needs.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "the bookmark is the slot", "sand"]]},
             {"say": "An output plugin turns log records into changes. Here `test_decoding` prints text, and Nina peeks at the slot.",
              "voice": "An output plugin turns log records into changes. Here test decoding prints text, and Nina peeks at the slot.",
              "mark": ["nina"], "line": [3, 4, 5, 6, 7], "move": [[NK, "req", 0]]},
         ]},
        {"part": 2, "title": "The slot lists the capture, then the refund",
         "chips": ["`pg_logical_slot_peek_changes`", "768 `CAPTURED`, then 769 `REFUNDED`", "Rollbacks never come out"],
         "show": ALL, "set": {"book": page(TWO, mark=0), "binder": {"rows": ["pay-981"], "mark": None}, "shelf": {"books": []}},
         "links": HIDE,
         "code": {"title": "Output on the test Mac", "lines": cut("box3 run_r01_peek",
             " 0/1C2FD60 | 768 | BEGIN 768",
             "   ... status[text]:'CAPTURED' ...",
             " 0/1C2FE08 | 768 | COMMIT 768",
             " 0/1C2FE08 | 769 | BEGIN 769",
             "   ... status[text]:'REFUNDED' ...",
             " 0/1C2FEE8 | 769 | COMMIT 769",
             "(6 rows)")},
         "beats": [
             {"say": "Nina reads past her bookmark. Make a guess: which transaction does she find first?",
              "mark": ["nina"], "set": {"book": page(TWO, mark=0, finger=0)}},
             {"say": "First comes transaction 768, with the capture.",
              "voice": "First comes transaction seven hundred sixty-eight, with the capture.",
              "mark": ["book"], "line": [0, 1, 2], "set": {"book": page(TWO, mark=0, finger=0)}, "move": [[NK, "req", 0]]},
             {"say": "Then comes 769, with the refund. That is commit order, the one order of the notebook.",
              "voice": "Then comes seven hundred sixty-nine, with the refund. That is commit order, the one order of the notebook.",
              "mark": ["book"], "line": [3, 4, 5], "set": {"book": page(TWO, mark=0, finger=1)}, "move": [[NK, "req", 0]],
              "notes": [["right", "commit order: 768, then 769", "plain"]]},
             {"say": "Each transaction comes out as a begin, its row and a commit. Each row carries each column, not only the status.",
              "mark": ["book"], "line": [1, 4], "set": {"book": page(TWO, mark=0, finger=1)}},
             {"say": "A rolled-back transaction never comes out. The lab test for that passed on the test Mac.",
              "mark": ["nina"], "set": {"book": page(TWO, mark=0, finger=1)}, "line": [6]},
         ]},
        {"part": 2, "title": "Nina applies, stores the LSN, then confirms",
         "chips": ["`poll` in `ChangeFollower`", "Apply, then confirm", "A crash sends changes again"],
         "flat": {"svg": SEQ_POLL},
         "code": {"title": "ChangeFollower.kt, poll", "lines": cut("cf",
             "for (change in Slot.peek(db, slot)) {",
             "  is Decoded.Commit -> {",
             "    if (change.lsn > index.appliedLsn) {",
             "      rows.forEach(::apply)",
             "      index.markApplied(change.lsn)",
             "    }",
             "if (confirm && lastCommit > 0)",
             "  Slot.confirm(db, slot, lastCommit)")},
         "beats": [
             {"say": "In the code, the job of Nina is `poll`. She peeks at the slot and gets the changes in commit order.",
              "voice": "In the code, the job of Nina is poll. She peeks at the slot and gets the changes in commit order.",
              "n": 2, "hi": ["m0", "m1"], "line": [0]},
             {"say": "At each commit, she writes the rows of that transaction into the binder.",
              "n": 3, "hi": ["m2"], "line": [1, 3]},
             {"say": "She stores the LSN of that commit next to the data, as her own bookmark in the binder.",
              "voice": "She stores the L S N of that commit next to the data, as her own bookmark in the binder.",
              "n": 4, "hi": ["m3"], "line": [2, 4]},
             {"say": "Last, she confirms the LSN to PostgreSQL. Now PostgreSQL can recycle that part of the log.",
              "voice": "Last, she confirms the L S N to Postgres. Now Postgres can recycle that part of the log.",
              "n": 5, "hi": ["m4"], "line": [6, 7]},
             {"say": "Confirm after the binder has the data, never before. A crash before the confirm only sends the changes again.",
              "n": 5, "hi": ["m3", "m4"]},
         ]},
        {"part": 2, "title": "Debezium does the job of Nina",
         "chips": ["Open-source connectors", "Before, after, kind, position", "One image, pinned"],
         "show": ALL, "set": {"book": page(TWO, mark=2), "binder": OK, "shelf": {"books": []}}, "links": HIDE,
         "code": {"title": "The image of the lab", "lines": cut("text", "quay.io/debezium/connect:3.7.1.Final")},
         "beats": [
             {"say": "Most teams do not write the code of Nina. Debezium is a set of open-source connectors that read database logs.",
              "voice": "Most teams do not write the code of Nina. Debezium is a set of open source connectors that read database logs.",
              "mark": ["nina"]},
             {"say": "It reads PostgreSQL, MySQL, MongoDB and other databases.",
              "voice": "It reads Postgres, My S Q L, Mongo D B and other databases.",
              "mark": ["book"]},
             {"say": "Each change event has one shape: the row before, the row after, the kind of change, and the log position.",
              "mark": ["binder"], "move": [[NB, "write", 0]], "notes": [["right", "before, after, op, position", "plain"]]},
             {"say": "For PostgreSQL, it reads `pgoutput`, the binary format of logical replication. The lab pins the image of version 3.7.1.",
              "voice": "For Postgres, it reads P G output, the binary format of logical replication. The lab pins the image of version three point seven point one.",
              "mark": ["nina"], "line": [0]},
             {"say": "But a new binder starts empty. What does Nina copy first?",
              "mark": ["binder"], "set": {"binder": {"rows": [], "mark": None}}},
         ]},
        # ================= part 4: start a copy: slot first, then copy
        {"part": 3, "title": "Copy first, bookmark later, and a refund is lost",
         "chips": ["Copy at 10:00:00", "Refund at 10:00:02, slot at 10:00:05", "The refund is in neither"],
         "show": ALL, "set": {"book": page(TWO[:1], mark=None), "binder": {"rows": [], "mark": None}, "shelf": {"books": []}},
         "links": HIDE,
         "beats": [
             {"say": "A new binder needs each old line, not only the changes from today. PostgreSQL recycles old log that no slot needs.",
              "voice": "A new binder needs each old line, not only the changes from today. Postgres recycles old log that no slot needs.",
              "mark": ["binder"]},
             {"say": "So Nina copies the table, page by page, at 10:00:00.",
              "voice": "So Nina copies the table, page by page, at exactly ten o'clock.",
              "mark": ["nina"], "set": {"binder": BAD}, "move": [[NK, "heavy", 0], [NB, "heavy", 900]],
              "notes": [["left", "copy at 10:00:00", "plain"]]},
             {"say": "Ben refunds at 10:00:02. Nina puts in her bookmark at 10:00:05.",
              "voice": "Ben refunds at two seconds past ten. Nina puts in her bookmark at five seconds past ten.",
              "mark": ["ben"], "set": {"binder": BAD, "book": page(TWO, mark=2)}, "move": [[BN, "write", 0]],
              "notes": [["left", "refund at 10:00:02", "plain"], ["right", "slot at 10:00:05", "plain"]]},
             {"say": "Make a guess: where is the refund now?",
              "mark": ["binder"], "set": {"binder": BAD, "book": page(TWO, mark=2)}},
             {"say": "It is in neither place. The copy was too early, and the slot did not exist yet.",
              "mark": ["binder"], "set": {"binder": BAD, "book": page(TWO, mark=2)},
              "notes": [["top", "the refund is lost", "danger"]]},
         ]},
        {"part": 3, "title": "Bookmark first, then copy, and repeats do no harm",
         "chips": ["`bootstrap`: slot, then SELECT", "A write during the copy is kept", "Some changes come two times"],
         "show": ALL, "set": {"book": page(TWO[:1], mark=1), "binder": {"rows": [], "mark": None}, "shelf": {"books": []}},
         "links": HIDE,
         "code": {"title": "ChangeFollower.kt, bootstrap", "lines": cut("cf",
             "fun bootstrap(",
             "  Slot.create(db, slot)",
             "  afterSlotCreated()",
             "  db.createStatement().use { st ->",
             "    st.executeQuery(\"SELECT id, account,",
             "      amount, status FROM payment\")",
             "      index.put(Payment(rs.getString(1),")},
         "beats": [
             {"say": "So the bookmark goes in first. From that moment, PostgreSQL keeps each change for Nina.",
              "voice": "So the bookmark goes in first. From that moment, Postgres keeps each change for Nina.",
              "mark": ["book"], "line": [0, 1], "notes": [["top", "slot first, then copy", "mint"]]},
             {"say": "Then she copies the table with one select. A refund during the copy is in the slot for sure.",
              "mark": ["nina"], "line": [3, 4, 5, 6], "set": {"book": page(TWO, mark=1), "binder": OK},
              "move": [[NK, "heavy", 0], [NB, "heavy", 800], [BN, "write", 300]]},
             {"say": "The refund can also be in the copy. Then Nina applies it two times.",
              "mark": ["binder"], "set": {"book": page(TWO, mark=1), "binder": OK},
              "move": [[NK, "req", 0], [NB, "write", 800]]},
             {"say": "Each change carries the full row: `pay-981`, `REFUNDED`, 4000, `acct-17`. A second apply writes the same values.",
              "voice": f"Each change carries the full row: {PAY}, refunded, four thousand, account one seven. A second apply writes the same values.",
              "mark": ["binder"], "set": {"book": page(TWO, mark=2), "binder": OK},
              "notes": [["right", "a repeat: the same row", "mint"]]},
             {"say": "The lab method `bootstrap` does this, and its test passed. Debezium does the same in its default mode, `snapshot.mode = initial`.",
              "voice": "The lab method bootstrap does this, and its test passed. Debezium does the same in its default mode, snapshot mode initial.",
              "mark": ["nina"], "line": [0, 1, 2], "set": {"book": page(TWO, mark=2), "binder": OK}},
         ]},
        {"part": 3, "title": "Changes can come twice, so skip by LSN",
         "chips": ["CDC is at-least-once", "A peek uses up nothing", "Skip each LSN at or before"],
         "show": ALL, "set": {"book": page(TWO, mark=0), "binder": OK, "shelf": {"books": []}}, "links": HIDE,
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             "pg_replication_slot_advance('search_index',",
             "  slot_name   |  end_lsn",
             " search_index | 0/1C2FEE8",
             " count",
             "     0",
             " 0/1C2FEE8 | 770 | BEGIN 770",
             " 0/1C2FF90 | 770 | COMMIT 770")},
         "beats": [
             {"say": "Changes also come twice for other reasons. A slot saves its position only at a checkpoint.",
              "mark": ["book"]},
             {"say": "After a crash, the slot can go back and send recent changes again. Nina can also crash after the binder write and before the confirm.",
              "mark": ["nina"], "move": [[NK, "req", 0], [NK, "req", 600]]},
             {"say": "So change data capture is at-least-once: each change arrives, and some arrive two times.",
              "mark": ["binder"], "notes": [["right", "at-least-once delivery", "plain"]]},
             {"say": "A peek uses up nothing. After the advance to the last LSN, the next peek counted 0 changes.",
              "voice": "A peek uses up nothing. After the advance to the last L S N, the next peek counted zero changes.",
              "mark": ["book"], "line": [0, 1, 2, 3, 4], "set": {"book": page(TWO, mark=2)},
              "move": [[NK, "back", 0, "back"]]},
             {"say": "The fix is Nina's bookmark in the binder: skip each transaction at or before the stored LSN. Then Nina goes home sick.",
              "voice": "The fix is Nina's bookmark in the binder: skip each transaction at or before the stored L S N. Then Nina goes home sick.",
              "mark": ["nina"], "line": [5, 6], "set": {"book": page(TWO, mark=2)},
              "notes": [["right", "skip each older LSN", "mint"]]},
         ]},
        # ================= part 5: an unread slot fills the disk
        {"part": 4, "title": "A bookmark that nobody moves keeps each page",
         "chips": ["`restart_lsn` does not move", "37.6 MB after 200,000 inserts", "WAL grows with each write"],
         "show": ALL, "set": {"book": page(BULK, mark=2), "binder": OK, "shelf": {"books": []}}, "links": HIDE,
         "code": {"title": "psql, on the test Mac", "lines": cut("box5",
             "INSERT 0 200000",
             "  slot_name   | active | wal_status |",
             "   ... unconfirmed | retained",
             " search_index | f      | reserved   |",
             "   ... 40 MB       | 40 MB")},
         "beats": [
             {"say": "Nina is away, so her bookmark does not move. Anna and Ben still write each payment.",
              "mark": ["book"], "dim": ["nina"], "move": [[AN, "write", 0], [BN, "write", 500]]},
             {"say": "PostgreSQL cannot delete log that the slot did not confirm, also when the reader is gone. In the code, the shelf is the kept WAL.",
              "voice": "Postgres cannot delete log that the slot did not confirm, also when the reader is gone. In the code, the shelf is the kept W A L.",
              "mark": ["shelf"], "dim": ["nina"], "set": {"shelf": {"books": [{"t": "9.4", "k": "active"}]}},
              "notes": [["left", "the shelf: kept WAL", "sand"]]},
             {"say": "Make a guess: how much log does one idle slot keep after two hundred thousand small inserts?",
              "mark": ["shelf"], "dim": ["nina"], "set": {"shelf": {"books": [{"t": "9.4", "k": "active"}]}},
              "move": [[AN, "write", 0], [BN, "write", 400]]},
             {"say": "It kept 9.4 MB after 50,000 inserts, and 18.7 MB after 100,000.",
              "voice": "It kept nine point four megabytes after fifty thousand inserts, and eighteen point seven after one hundred thousand.",
              "mark": ["shelf"], "dim": ["nina"], "set": {"shelf": {"books": ["9.4", {"t": "18.7", "k": "active"}]}}},
             {"say": "After 200,000, it kept 37.6 MB. Three runs gave the same sizes.",
              "voice": "After two hundred thousand, it kept thirty-seven point six megabytes. Three runs gave the same sizes.",
              "mark": ["shelf"], "dim": ["nina"], "set": {"shelf": {"books": ["9.4", "18.7", {"t": "37.6", "k": "active"}]}},
              "notes": [["left", "37.6 MB that nobody reads", "danger"]]},
             {"say": "In the box run, the column `retained` showed 40 MB, and `active` showed f: no reader.",
              "voice": "In the box run, the column retained showed forty megabytes, and active showed false: no reader.",
              "mark": ["shelf"], "dim": ["nina"], "line": [0, 3, 4],
              "set": {"shelf": {"books": ["9.4", "18.7", {"t": "37.6", "k": "active"}]}}},
         ]},
        {"part": 4, "title": "An idle slot can fill the disk",
         "chips": ["A heartbeat each 5 minutes", "200 GiB in less than two weeks", "A full `pg_wal` stops the server"],
         "show": ALL, "set": {"book": page(BULK, mark=2), "binder": OK, "shelf": {"books": ["9.4", "18.7", "37.6"]}},
         "links": HIDE,
         "beats": [
             {"say": "An idle database is not safe. Gunnar Morling, a developer of Debezium, describes a slot on Amazon RDS with no writes to its tables.",
              "voice": "An idle database is not safe. Gunnar Morling, a developer of Debezium, describes a slot on Amazon R D S with no writes to its tables.",
              "mark": ["shelf"], "dim": ["nina"], "notes": [["top", "not measured: Morling's post", "plain"]]},
             {"say": "RDS writes a heartbeat to an internal database each 5 minutes. Each heartbeat can start a new log segment of 64 MB.",
              "voice": "R D S writes a heartbeat to an internal database each five minutes. Each heartbeat can start a new log segment of sixty-four megabytes.",
              "mark": ["shelf"], "dim": ["nina"], "set": {"shelf": {"books": ["18.7", "37.6", {"t": "64", "k": "active"}]}}},
             {"say": "The slot keeps each segment: about 18 GB a day in his estimate. It filled a 200 GiB disk in less than two weeks.",
              "voice": "The slot keeps each segment: about eighteen gigabytes a day in his estimate. It filled a two hundred gibibyte disk in less than two weeks.",
              "mark": ["shelf"], "dim": ["nina"],
              "set": {"shelf": {"books": ["18.7", "37.6", "64", {"t": "full", "k": "active"}]}},
              "notes": [["left", "200 GiB in two weeks", "danger"]]},
             {"say": "When the log folder is full, the server stops, and each payment stops with it.",
              "mark": ["anna", "ben"], "dim": ["nina"],
              "set": {"shelf": {"books": ["18.7", "37.6", "64", {"t": "full", "k": "active"}]}},
              "notes": [["top", "a full pg_wal stops payments", "danger"]]},
             {"say": "A slot also holds back vacuum, the cleanup of old rows. So run each slot as a part of the database.",
              "voice": "A slot also holds back vacuum, the cleanup of old rows. So run each slot as a part of the database.",
              "mark": ["book"], "dim": ["nina"],
              "set": {"shelf": {"books": ["18.7", "37.6", "64", {"t": "full", "k": "active"}]}}},
         ]},
        {"part": 4, "title": "Measure, move, cap and drop each slot",
         "chips": ["`pg_replication_slots`", "Alert above 100 MB", "A cap breaks the slot"],
         "callout": ["warn", "Rule", "Measure each slot, keep it moving, and drop each slot that nobody reads."],
         "show": ALL + ["gauge"], "set": {"book": page(BULK, mark=2), "binder": OK,
                                          "shelf": {"books": ["9.4", "18.7", {"t": "37.6", "k": "active"}]}},
         "links": HIDE,
         "code": {"title": "psql", "lines": cut("text run_r01_settings",
             "SELECT slot_name, active,",
             "  pg_size_pretty(pg_wal_lsn_diff(",
             "    pg_current_wal_lsn(), restart_lsn))",
             "  FROM pg_replication_slots;",
             "SELECT pg_logical_emit_message(false,",
             "  'heartbeat', now()::text);",
             " max_slot_wal_keep_size",
             " -1")},
         "beats": [
             {"say": "So you watch the bookmark. First, measure the distance from the current LSN to the restart LSN of each slot.",
              "voice": "So you watch the bookmark. First, measure the distance from the current L S N to the restart L S N of each slot.",
              "mark": ["gauge"], "line": [0, 1, 2, 3], "set": {"gauge": {"value": 0.8}},
              "notes": [["left", "measure each slot", "mint"]]},
             {"say": "Morling suggests an alert above 100 MB. Second, a heartbeat message moves a quiet slot.",
              "voice": "Morling suggests an alert above one hundred megabytes. Second, a heartbeat message moves a quiet slot.",
              "mark": ["gauge"], "line": [4, 5], "set": {"gauge": {"value": 0.8}}},
             {"say": "Third, cap it. On the test Mac, `max_slot_wal_keep_size` showed -1: no limit.",
              "voice": "Third, cap it. On the test Mac, max slot W A L keep size showed minus one: no limit.",
              "mark": ["shelf"], "line": [6, 7], "set": {"gauge": {"value": 0.8}}},
             {"say": "A cap trades a full disk for a broken slot, and the follower then needs a new copy. Fourth, drop each slot that you do not need.",
              "mark": ["shelf"], "set": {"gauge": {"value": 0.8}}, "notes": [["left", "a cap breaks the slot", "danger"]]},
             {"say": "Nina comes back. She moves her bookmark past a checkpoint, and only 176 bytes of log stay.",
              "voice": "Nina comes back. She moves her bookmark past a checkpoint, and only one hundred seventy-six bytes of log stay.",
              "mark": ["nina"], "set": {"book": page(BULK, mark=6), "shelf": {"books": []}, "gauge": {"value": 0.1}},
              "move": [[NK, "back", 0, "back"]], "notes": [["left", "after the confirm: 176 bytes", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "11 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :sql:test --tests 'sfz.stream.l01.*'",
             "11 tests completed, 11 failed",
             "sql/src/main/kotlin/sfz/stream/l01/DualWrite.kt",
             "sql/src/main/kotlin/sfz/stream/l01/ChangeFollower.kt",
             "./gradlew :sql:test --tests 'sfz.stream.l01.*'",
             "DualWriteTest > the race is deterministic() PASSED",
             "BUILD SUCCESSFUL in 19s",
             "docker compose -f env/kafka.yml --profile cdc",
             "  up -d --wait postgres")}},
         "beats": [
             {"say": "Now do it on your own computer. Docker must run, because Testcontainers starts PostgreSQL 18 for the tests.",
              "voice": "Now do it on your own computer. Docker must run, because Test containers starts Postgres eighteen for the tests.",
              "line": [0]},
             {"say": "From the `labs` folder, run the tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "From the labs folder, run the tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [1, 2]},
             {"say": "Write `race` in `DualWrite.kt`. Then write `poll` and `bootstrap` in `ChangeFollower.kt`.",
              "voice": "Write race in dual write dot K T. Then write poll and bootstrap in change follower dot K T.",
              "line": [3, 4]},
             {"say": "Run the tests again. With the reference answer, all 11 tests passed in 19 seconds.",
              "voice": "Run the tests again. With the reference answer, all eleven tests passed in nineteen seconds.",
              "line": [5, 6, 7]},
             {"say": "For the steps by hand, start PostgreSQL with the `cdc` profile. Then open psql in two terminals.",
              "voice": "For the steps by hand, start Postgres with the C D C profile. Then open P S Q L in two terminals.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "Next morning, the binder says refunded",
         "chips": ["One writer, one follower", "Skip repeats by LSN", "A slot that nobody reads"],
         "show": ALL, "set": {"book": page(TWO, mark=2), "binder": OK, "shelf": {"books": []}}, "links": HIDE,
         "beats": [
             {"say": "The next morning, support looks up `pay-981`. The binder says `REFUNDED`, the same as the notebook.",
              "voice": f"The next morning, support looks up {PAY}. The binder says refunded, the same as the notebook.",
              "mark": ["binder"], "notes": [["top", "the binder agrees", "mint"]]},
             {"say": "Anna and Ben write only the notebook. Nina follows the log, skips repeats, and confirms after the binder has each change.",
              "mark": ["nina"], "move": [[AN, "write", 0], [NK, "req", 700], [NB, "write", 1500], [NK, "back", 2300, "back"]]},
             {"say": "In your code, look for a save to the database with a second client call after it.",
              "mark": ["anna", "ben"], "notes": [["top", "which save writes twice?", "sand"]]},
             {"say": "That second call can go to a search index, a cache, or Kafka. Remove it, and let a follower of the log write the copy.",
              "mark": ["binder"]},
             {"say": "On your PostgreSQL servers, look for a slot with active false and a large size. That is a forgotten reader that fills the disk.",
              "voice": "On your Postgres servers, look for a slot with active false and a large size. That is a forgotten reader that fills the disk.",
              "mark": ["shelf"], "notes": [["left", "which slot does nobody read?", "sand"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "during", "something", "decoding", "morling"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if len(re.split(r"(?<=[.!?])\s+", bt["say"])) != len(re.split(r"(?<=[.!?])\s+", t)):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice differ in sentences")
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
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
    out = ROOT / "content/story/stream-01.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
