#!/usr/bin/env python3
"""The story video of store-06, "Write-ahead logging and crash recovery": writes content/story/store-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store06_stage.py): the same coffee shop, the
same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop, which keeps its account balances on a whiteboard, quick to change. Leo does a refund of 25.00 from account 42 to account 17042.
- The people: Leo at the counter makes the changes (a session of the payment code). Nina, the owner, keeps the file in the back office, ticks the notebook each evening (a checkpoint) and rebuilds the board after a power cut (recovery).
- The stake: the refund must survive a power cut whole. If the cut comes in the middle, one account loses 25.00 and the other gets nothing.
- Steps 1 to 5 (part 1): the refund and the stake; plan 1 copies two pages of 8 KB to the file at COMMIT and fails; plan 2 writes the notebook first and forces 200 bytes; the box proves it with the page LSN (pages 0 and 132 stay dirty); a sequence diagram of the order.
- Steps 6 to 8 (part 2): the LSN and the page LSN (three records, 80 + 80 + 34 bytes); the commit rule and the WAL rule in Database.kt; synchronous_commit = off (three times 200 ms, data loss) against fsync = off (corruption for good).
- Steps 9 to 14 (part 3): the tick of Nina is a checkpoint (5 minutes or 1 GB, pg_control); the plug is pulled with transaction 868 open; redo starts at the redo point and stops at an invalid record; the page LSN makes redo idempotent; 868 has no commit record and counts as aborted (ARIES and its undo pass, t_xmin); a sequence diagram of recovery; recover() of the lab.
- Steps 15 to 17 (part 4): a torn page (8 KB pages, sectors of 512 bytes or 4 KB, a checksum finds and cannot fix); full-page images (120 images, 901,640 bytes against 21,418, lz4 302,231 to 302,900); the trade-off of checkpoints and the doublewrite buffer of InnoDB.
- Step 18: how to do it on your computer (Docker, psql, the 11 tests of the lab).
- Step 19: the return.
- The first fix that fails: plan 1, two page copies to the file at COMMIT. A cut between the two copies debits one account and credits nothing.
- The turn: write each change in the notebook first, force only the notebook at COMMIT, and let no page reach the file before the notebook covers it.
- The real thing: the psql boxes of the lesson (pg_buffercache, page_header, pg_waldump, the recovery log lines, heap_page_items, EXPLAIN with WAL), Database.kt of the lab (commit, flushPage, checkpoint, recover) and the test output, in code panels.
- The cost or the limit: synchronous_commit = off loses the last commits; fsync = off corrupts for good; full-page images make about 42 times more log just after a checkpoint; few checkpoints mean a long recovery.
- The return: at the next power cut, the board comes back whole. In your code, look for SHOW fsync and SHOW synchronous_commit on each server of money.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store06_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "store-06"
LESSON = json.loads((ROOT / "content/lessons/store-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "db": (LAB / "solution/kotlin/sfz/store/l06/Database.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l06/DatabaseTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "steps": "\n".join("\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab: the lesson says "from the labs folder"
    "task": "cd labs && ./gradlew :internals:test --tests 'sfz.store.l06.*'",
}
for f in RUN.glob("*.txt"):   # the measured output of the lab on this computer (stub and solution runs)
    SRC["run_" + f.stem] = f.read_text()
_xml = LAB.parent / "build/test-results/solutionTest/TEST-sfz.store.l06.DatabaseTest.xml"
if _xml.exists():
    SRC["run_xml"] = _xml.read_text()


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


LB, BW, WF = "lb", "bw", "wf"
BASE = ["board", "book", "file", "leo", "nina", "lamp"]
START = {"board": {"rows": ["#42", "#17042", "", ""], "torn": False}, "book": {"rows": 6, "fresh": False},
         "file": {"lines": ["line", "line", "line", "line"]}, "lamp": {"on": True}}
DIRTY = dict(START, board={"rows": ["!#42", "!#17042", "", ""], "torn": False}, book={"rows": 9, "fresh": True})

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a stopwatch for the risk window of an asynchronous commit
things["watch"] = {"kind": "Stopwatch", "at": [-12, -8], "phone": None, "name": "200 ms x 3", "opts": {"value": 0.6}}

SEQ_COMMIT = seq(["Leo", "Whiteboard", "Notebook", "File"], [
    {"from": "Leo", "to": "Notebook", "label": "record: page 0"},
    {"from": "Leo", "to": "Whiteboard", "label": "change page 0"},
    {"from": "Leo", "to": "Notebook", "label": "record: page 132"},
    {"from": "Leo", "to": "Whiteboard", "label": "change page 132"},
    {"from": "Leo", "to": "Notebook", "label": "COMMIT record + fsync"},
    {"from": "Notebook", "to": "Leo", "label": "on disk: COMMIT returns", "kind": "reply"},
    {"from": "Whiteboard", "to": "File", "label": "later: CHECKPOINT writes pages", "kind": "async"},
], label="A commit: records into the log, pages changed in memory, one forced log write, the pages later")

SEQ_RECOVER = seq(["Nina", "pg_control", "Notebook", "Whiteboard"], [
    {"from": "Nina", "to": "pg_control", "label": "last checkpoint?"},
    {"from": "pg_control", "to": "Nina", "label": "redo point 0/24FE8B8", "kind": "reply"},
    {"from": "Nina", "to": "Notebook", "label": "read from the redo point"},
    {"from": "Notebook", "to": "Nina", "label": "record above the page LSN", "kind": "reply"},
    {"from": "Nina", "to": "Whiteboard", "label": "apply the record"},
    {"from": "Notebook", "to": "Nina", "label": "invalid record length", "kind": "reply"},
    {"from": "Nina", "to": "Nina", "label": "868: no COMMIT, aborted"},
], label="Recovery: read the redo point, replay each record that a page lacks, stop at the end of the log")

STORY = {
    "slug": "store-06", "lesson": "store-06", "section": 0,
    "title": "A notebook by the door saves the board: write-ahead logging",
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
        # ================= part 1: a commit writes the log
        {"part": 0, "title": "A refund must survive a power cut whole",
         "chips": ["Two rows, two pages", "25.00 from account 42 to 17042", "A cut in the middle"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "psql", "lines": cut("box1",
             "BEGIN;",
             "UPDATE accounts SET balance_cents =",
             "  balance_cents - 2500 WHERE id = 42;",
             "UPDATE accounts SET balance_cents =",
             "  balance_cents + 2500 WHERE id = 17042;",
             "COMMIT;")},
         "beats": [
             {"say": "Your coffee shop keeps its account balances on a whiteboard. The board is quick to change.",
              "mark": ["board"], "notes": [["top", "the balances: a whiteboard", "sand"]]},
             {"say": "Leo works at the counter. He does a refund of 25.00 from account 42 to account 17042.",
              "voice": "Leo works at the counter. He does a refund of twenty-five from account forty-two to account seventeen thousand forty-two.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4, 5], "notes": [["left", "refund: 42 to 17042", "plain"]]},
             {"say": "Nina owns the shop. She keeps the file in the back office, where the balances stay after the board is wiped.",
              "mark": ["nina"], "notes": [["right", "Nina: the file", "sand"]]},
             {"say": "In the code, the board is the table pages in memory, and the file is the table on disk.",
              "mark": ["file"], "notes": [["top", "board: pages in memory", "sand"]]},
             {"say": "The refund is one transaction. Both changes must survive a power cut, or neither.",
              "mark": ["board"]},
             {"say": "Make a guess: what can go wrong?",
              "mark": ["lamp"]},
         ]},
        {"part": 0, "title": "Two page copies at COMMIT can split the refund",
         "chips": ["Plan 1: write both pages", "Page 0 and page 132, 8 KB each", "A cut between the two writes"],
         "show": BASE, "set": DIRTY, "links": {BW: "hide"},
         "code": {"title": "Output on the test Mac", "lines": cut("box1",
             "SELECT ctid FROM accounts",
             "  WHERE id IN (42, 17042);",
             "   ctid",
             "----------",
             " (0,42)",
             " (132,14)")},
         "beats": [
             {"say": "On the test Mac, the two rows were on page 0 and page 132 of the table. Each page is 8 KB.",
              "voice": "On the test Mac, the two rows were on page zero and page one hundred thirty-two of the table. Each page is eight kilobytes.",
              "mark": ["board"], "line": [2, 3, 4, 5], "notes": [["top", "pages 0 and 132", "plain"]]},
             {"say": "Plan 1 writes the two pages to the file at COMMIT and forces them. That is two random writes and an fsync.",
              "voice": "Plan one writes the two pages to the file at commit and forces them. That is two random writes and an F sync.",
              "mark": ["file"], "move": [[WF, "msg", 0], [WF, "msg", 700]]},
             {"say": "Then the power goes out between the two writes.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}, "file": {"lines": ["line", "new", "line", "torn"]}},
              "notes": [["right", "one new page, one old", "danger"]]},
             {"say": "Account 42 lost 25.00, and account 17042 got nothing. The first plan is slow, and it is not safe.",
              "voice": "Account forty-two lost twenty-five, and account seventeen thousand forty-two got nothing. The first plan is slow, and it is not safe.",
              "mark": ["file"], "set": {"lamp": {"on": False}, "file": {"lines": ["line", "new", "line", "torn"]}},
              "notes": [["top", "plan 1 fails", "danger"]]},
         ]},
        {"part": 0, "title": "Write the notebook first, and force only the notebook",
         "chips": ["Plan 2: the write-ahead log", "200 bytes of log, not 16 KB", "A crash wipes the dirty pages"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "Database.kt", "lines": cut("db",
             "wal.append(RecordType.UPDATE, tx.id, ...",
             "wal.append(RecordType.COMMIT, tx.id)",
             "if (sync) wal.flush(rec.endLsn)",
             "for ((id, v) in tx.writes) {",
             "    p.value = v",
             "    p.lsn = rec.endLsn",
             "    p.dirty = true",
             "}")},
         "beats": [
             {"say": "So Leo changes the rule. Before he changes the board, he writes the change in the notebook by the door.",
              "mark": ["book"], "move": [[LB, "write", 0], [LB, "write", 500]], "set": {"book": {"rows": 8, "fresh": True}},
              "notes": [["left", "page 132: change row 14", "plain"]]},
             {"say": "Then he changes the board only. The board lines are now dirty: newer than the file.",
              "mark": ["board"], "set": {"book": {"rows": 8, "fresh": True}, "board": {"rows": ["!#42", "!#17042", "", ""]}},
              "notes": [["top", "dirty: newer than the file", "plain"]]},
             {"say": "At COMMIT, he adds a commit line and forces the notebook to disk with one fsync.",
              "voice": "At commit, he adds a commit line and forces the notebook to disk with one F sync.",
              "mark": ["book"], "line": [1, 2], "move": [[LB, "write", 0]], "set": DIRTY,
              "notes": [["left", "one write at the end", "mint"]]},
             {"say": "In the code, the notebook is the write-ahead log, or WAL. The refund wrote 200 bytes of log, and the two pages are 16 KB.",
              "voice": "In the code, the notebook is the write-ahead log, or wall. The refund wrote two hundred bytes of log, and the two pages are sixteen kilobytes.",
              "mark": ["book"], "line": [0], "set": DIRTY, "notes": [["top", "the notebook: the WAL", "sand"]]},
             {"say": "In the lab code, a commit appends a record, flushes the log, and only marks the pages dirty.",
              "mark": ["board"], "line": [3, 4, 5, 6, 7], "set": DIRTY},
         ]},
        {"part": 0, "title": "The file keeps the old page until a checkpoint",
         "chips": ["`pg_buffercache`, `page_header`", "Pages 0 and 132 dirty", "A cut before the checkpoint"],
         "show": BASE, "set": DIRTY, "links": {BW: "hide"},
         "code": {"title": "Output on the test Mac", "lines": cut("box1",
             " relblocknumber | isdirty",
             "              0 | t",
             "            132 | t",
             " in_memory",
             " 0/24F7400",
             " 00000000 0224e3d0",
             "CHECKPOINT",
             " 00000000 024f7400")},
         "beats": [
             {"say": "A test in psql proves it. After the COMMIT, the buffer cache shows pages 0 and 132 as dirty.",
              "voice": "A test in psql proves it. After the commit, the buffer cache shows pages zero and one hundred thirty-two as dirty.",
              "mark": ["board"], "line": [0, 1, 2]},
             {"say": "Each page holds a log position in its first 8 bytes: the page LSN. LSN means log sequence number.",
              "voice": "Each page holds a log position in its first eight bytes: the page L S N. L S N means log sequence number.",
              "mark": ["board"], "line": [3, 4], "notes": [["top", "memory: 0/24F7400", "plain"]]},
             {"say": "Page 0 in memory had a new LSN. Page 0 in the file still had the old one.",
              "voice": "Page zero in memory had a new L S N. Page zero in the file still had the old one.",
              "mark": ["file"], "line": [5], "notes": [["right", "file: 0/224E3D0", "danger"]]},
             {"say": "After a `CHECKPOINT`, the file had the new LSN too. The dirty pages go to the file later.",
              "voice": "After a checkpoint, the file had the new L S N too. The dirty pages go to the file later.",
              "mark": ["file"], "line": [6, 7], "move": [[WF, "msg", 0]], "set": START,
              "notes": [["right", "file: 0/24F7400", "mint"]]},
             {"say": "If the power fails first, the notebook holds each change. So in what order does each piece move?",
              "mark": ["book"], "set": START},
         ]},
        {"part": 0, "title": "The log reaches the disk before COMMIT returns",
         "chips": ["Records, changes, one fsync", "COMMIT returns after the force", "A cut before the fsync"],
         "flat": {"svg": SEQ_COMMIT},
         "beats": [
             {"say": "Here is the order, from top to bottom. Leo first writes a record for page 0 in the notebook.",
              "voice": "Here is the order, from top to bottom. Leo first writes a record for page zero in the notebook.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then he changes page 0 on the board. He does the same for page 132.",
              "voice": "Then he changes page zero on the board. He does the same for page one hundred thirty-two.",
              "n": 4, "hi": ["m1", "m2", "m3"]},
             {"say": "At COMMIT, the commit record goes into the notebook, and one fsync forces it to disk.",
              "voice": "At commit, the commit record goes into the notebook, and one F sync forces it to disk.",
              "n": 5, "hi": ["m4"]},
             {"say": "Only then does COMMIT return to Leo. The refund is now safe, and the file still has the old pages.",
              "voice": "Only then does commit return to Leo. The refund is now safe, and the file still has the old pages.",
              "n": 6, "hi": ["m5"]},
             {"say": "Later, a background process or a checkpoint writes the dirty pages to the file.",
              "n": 7, "hi": ["m6"]},
         ]},
        # ================= part 2: two rules
        {"part": 1, "title": "Each page points to the end of its record",
         "chips": ["`pg_waldump` of a second refund", "3 records, 200 bytes", "A page ahead of the flushed log"],
         "show": BASE, "set": DIRTY, "links": {BW: "hide"},
         "code": {"title": "Output of pg_waldump, trimmed", "lines": cut("box2",
             " wal_bytes",
             "       200",
             "...80, tx:        859, lsn: 0/025F35F8, ...",
             "...HOT_UPDATE ... blk 0, ...",
             "...80, tx:        859, lsn: 0/025F3648, ...",
             "...34, tx:        859, lsn: 0/025F3698, ...",
             "   0 | 0/25F3648",
             " 132 | 0/25F3698")},
         "beats": [
             {"say": "An LSN is the place of a record in the log, in bytes. PostgreSQL prints it as two hexadecimal numbers.",
              "voice": "An L S N is the place of a record in the log, in bytes. Postgres prints it as two hexadecimal numbers.",
              "mark": ["book"], "notes": [["left", "LSN: a log place", "sand"]]},
             {"say": "A second refund wrote three records and 200 bytes. Make a guess: how big is each record?",
              "voice": "A second refund wrote three records and two hundred bytes. Make a guess: how big is each record?",
              "mark": ["book"], "line": [0, 1], "move": [[LB, "write", 0], [LB, "write", 400], [LB, "write", 800]]},
             {"say": "Two update records of 80 bytes each, and one commit record of 34 bytes.",
              "voice": "Two update records of eighty bytes each, and one commit record of thirty-four bytes.",
              "mark": ["book"], "line": [2, 4, 5], "notes": [["left", "80, 80 and 34 bytes", "plain"]]},
             {"say": "Each page keeps a page LSN: the end of the last record that changed it.",
              "voice": "Each page keeps a page L S N: the end of the last record that changed it.",
              "mark": ["board"], "line": [6, 7]},
             {"say": "The record for page 0 starts at its LSN. Add 80 bytes, and you get the page LSN of page 0.",
              "voice": "The record for page zero starts at its L S N. Add eighty bytes, and you get the page L S N of page zero.",
              "mark": ["board"], "line": [2, 3, 6], "notes": [["top", "0/025F35F8 + 80 = 0/025F3648", "mint"]]},
         ]},
        {"part": 1, "title": "Two rules keep the notebook ahead of the file",
         "chips": ["The commit rule, the WAL rule", "Flush LSN past the COMMIT record", "A page ahead of the log"],
         "callout": ["insight", "Rule", "The log reaches the disk before COMMIT returns and before the page."],
         "show": BASE, "set": DIRTY, "links": {BW: "hide"},
         "code": {"title": "Database.kt", "lines": cut("db",
             "wal.append(RecordType.COMMIT, tx.id)",
             "if (sync) wal.flush(rec.endLsn)",
             "fun flushPage(pageId: Int) {",
             "    if (!p.dirty) return",
             "    wal.flush(p.lsn)",
             "    writeToDisk(pageId, p)",
             "    p.dirty = false",
             "}")},
         "beats": [
             {"say": "Rule one is the commit rule. COMMIT returns only after the log on disk passes the commit record.",
              "voice": "Rule one is the commit rule. Commit returns only after the log on disk passes the commit record.",
              "mark": ["book"], "line": [0, 1], "move": [[LB, "write", 0]], "notes": [["left", "1: the commit rule", "mint"]]},
             {"say": "In psql, the flush LSN was past the commit record. The function `pg_current_wal_flush_lsn` gives it.",
              "voice": "In psql, the flush L S N was past the commit record. The function P G current wall flush L S N gives it.",
              "mark": ["book"], "notes": [["left", "flushed: 0/25F36C0", "plain"]]},
             {"say": "Rule two is the WAL rule. A board line goes to the file only after the notebook on disk reaches its LSN.",
              "voice": "Rule two is the wall rule. A board line goes to the file only after the notebook on disk reaches its L S N.",
              "mark": ["file"], "line": [4, 5], "move": [[WF, "msg", 0]], "notes": [["right", "2: the WAL rule", "mint"]]},
             {"say": "This rule gives the log its name: the log goes ahead of the data.",
              "mark": ["book"], "line": [2, 3, 4, 5, 6, 7]},
             {"say": "If a page reaches the disk with a change that the log on disk lacks, recovery cannot see that change.",
              "mark": ["file"], "notes": [["right", "page ahead of the log", "danger"]]},
         ]},
        {"part": 1, "title": "Asynchronous commit loses commits, fsync off corrupts",
         "chips": ["`synchronous_commit = off`, `fsync = off`", "Window: 3 × `wal_writer_delay`", "`fsync = off`: corruption for good"],
         "show": BASE + ["watch"], "set": DIRTY, "links": {BW: "hide"},
         "code": {"title": "DatabaseTest.kt", "lines": cut("test",
             "db.set(1, 1_000)",
             "db.transfer(1, 2, 300, sync = false)",
             "assertThat(channels.log.forces)",
             "  .isZero()",
             "db.crash()",
             "val again = Database.open(dir)",
             "assertThat(again.read(1) to again.read(2))",
             "  .isEqualTo(1_000L to 0L)")},
         "beats": [
             {"say": "Leo wants a faster COMMIT. The setting `synchronous_commit = off` drops the commit rule and keeps the WAL rule.",
              "voice": "Leo wants a faster commit. The setting synchronous commit off drops the commit rule and keeps the wall rule.",
              "mark": ["leo"], "line": [1, 2, 3], "notes": [["left", "synchronous_commit = off", "plain"]]},
             {"say": "COMMIT returns before the flush. The docs give a risk window of at most three times `wal_writer_delay`, which was 200 ms.",
              "voice": "Commit returns before the flush. The docs give a risk window of at most three times the wall writer delay, which was two hundred milliseconds.",
              "mark": ["watch"], "notes": [["top", "risk: 3 × 200 ms", "plain"]]},
             {"say": "A crash can lose the last transactions, but not half of one. In the lab test, the whole transfer is gone.",
              "mark": ["file"], "line": [4, 5, 6, 7], "notes": [["right", "data loss, no corruption", "plain"]]},
             {"say": "The setting `fsync = off` is a different thing. It stops each force, so the WAL rule no longer holds on disk.",
              "voice": "The setting F sync off is a different thing. It stops each force, so the wall rule no longer holds on disk.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "notes": [["right", "fsync = off", "danger"]]},
             {"say": "The docs warn of corruption for good after a power failure. A test setup with `fsync = off` must never go to production.",
              "voice": "The docs warn of corruption for good after a power failure. A test setup with F sync off must never go to production.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "notes": [["top", "never in production", "danger"]]},
         ]},
        # ================= part 3: recovery
        {"part": 2, "title": "Each evening Nina copies the board and ticks",
         "chips": ["`CHECKPOINT` and its redo point", "5 minutes or 1 GB of log", "Long gaps, long recovery"],
         "show": BASE, "set": DIRTY, "links": {LB: "hide", BW: "hide"},
         "code": {"title": "Database.kt", "lines": cut("db",
             "fun checkpoint() {",
             "  for (id in pages.keys.sorted())",
             "    flushPage(id)",
             "  disk.sync()",
             "  wal.append(RecordType.CHECKPOINT, ...",
             "  wal.flush(rec.endLsn)",
             "  control.write(rec.lsn)",
             "}")},
         "beats": [
             {"say": "Each evening, Nina copies each dirty board line to the file. Then she ticks the notebook at that place.",
              "mark": ["nina"], "move": [[WF, "msg", 0], [WF, "msg", 500]], "set": dict(START, book={"rows": 9, "fresh": False}),
              "notes": [["right", "copy, then tick", "sand"]]},
             {"say": "In the code, the tick is a checkpoint. It writes each dirty page to the table files and forces them.",
              "mark": ["file"], "line": [0, 1, 2, 3], "set": dict(START, book={"rows": 9, "fresh": False}),
              "notes": [["top", "the tick: a checkpoint", "sand"]]},
             {"say": "Then it logs a checkpoint record with the redo point, where recovery can start.",
              "mark": ["book"], "line": [4, 5], "set": dict(START, book={"rows": 9, "fresh": False})},
             {"say": "PostgreSQL keeps the place of the last checkpoint in the file `global/pg_control`.",
              "voice": "Postgres keeps the place of the last checkpoint in the file global P G control.",
              "mark": ["file"], "line": [6], "set": dict(START, book={"rows": 9, "fresh": False}),
              "notes": [["right", "global/pg_control", "plain"]]},
             {"say": "On the test Mac, a checkpoint ran each 5 minutes, or after 1 GB of log. The first of the two starts it.",
              "voice": "On the test Mac, a checkpoint ran each five minutes, or after one gigabyte of log. The first of the two starts it.",
              "mark": ["nina"], "set": dict(START, book={"rows": 9, "fresh": False}),
              "notes": [["top", "5 min or 1 GB", "plain"]]},
         ]},
        {"part": 2, "title": "The plug goes out with one change open",
         "chips": ["`SIGKILL` with a transaction open", "Account 4 committed 777", "Account 3: 0, not committed"],
         "show": BASE, "set": dict(START, book={"rows": 9, "fresh": False}), "links": {BW: "hide"},
         "code": {"title": "two terminals, in labs/", "lines": cut("box3",
             "#   BEGIN;",
             "UPDATE accounts SET balance_cents = 0",
             "  WHERE id = 3;",
             "-c \"UPDATE accounts SET",
             "  balance_cents = 777 WHERE id = 4\"",
             " checkpoint_lsn | redo_lsn",
             " 0/24FE910      | 0/24FE8B8",
             "...kill -s SIGKILL db")},
         "beats": [
             {"say": "The next day, Leo starts a change: he sets account 3 to 0. He does not commit yet.",
              "voice": "The next day, Leo starts a change: he sets account three to zero. He does not commit yet.",
              "mark": ["leo"], "line": [0, 1, 2], "move": [[LB, "write", 0]], "set": {"book": {"rows": 10, "fresh": True}},
              "notes": [["left", "account 3: 0, open", "plain"]]},
             {"say": "A second customer sets account 4 to 777, and that change commits.",
              "voice": "A second customer sets account four to seven hundred seventy-seven, and that change commits.",
              "mark": ["book"], "line": [3, 4], "move": [[LB, "write", 0]], "set": {"book": {"rows": 11, "fresh": True}},
              "notes": [["right", "account 4: 777, committed", "mint"]]},
             {"say": "The commit of account 4 forces the notebook, so the open line of Leo reaches the disk too.",
              "voice": "The commit of account four forces the notebook, so the open line of Leo reaches the disk too.",
              "mark": ["book"], "set": {"book": {"rows": 11, "fresh": True}}},
             {"say": "We write down the redo point of the last checkpoint. Then we kill the server with `SIGKILL`.",
              "voice": "We write down the redo point of the last checkpoint. Then we kill the server with sig kill.",
              "mark": ["lamp"], "line": [5, 6, 7],
              "set": {"book": {"rows": 11, "fresh": True}, "lamp": {"on": False}, "board": {"rows": ["", "", "", ""], "torn": True}},
              "notes": [["top", "the board is wiped", "danger"]]},
         ]},
        {"part": 2, "title": "Redo starts at the tick, stops at the end",
         "chips": ["`redo starts at 0/24FE8B8`", "Apply only above the page LSN", "Redo stops at a bad record"],
         "show": BASE, "set": dict(START, book={"rows": 11, "fresh": False}), "links": {LB: "hide"},
         "code": {"title": "Server log on the test Mac", "lines": cut("box3",
             "LOG:  database system was not properly",
             "  shut down; automatic recovery in progress",
             "LOG:  redo starts at 0/24FE8B8",
             "LOG:  invalid record length at 0/26987A0:",
             "  expected at least 24, got 0",
             "LOG:  redo done at 0/2698778")},
         "beats": [
             {"say": "The power comes back. Nina copies the file back to the board and opens the notebook at the last tick.",
              "mark": ["nina"], "line": [0, 1], "set": {"board": {"rows": ["", "", "", ""], "torn": True}}},
             {"say": "The server log says that redo starts at the redo point that we wrote down.",
              "mark": ["book"], "line": [2], "notes": [["top", "redo from the tick", "mint"]]},
             {"say": "Nina replays each notebook line onto the board. In the code, this is redo.",
              "mark": ["board"], "move": [[BW, "back", 0], [BW, "back", 450], [BW, "back", 900]],
              "set": {"board": {"rows": ["#42", "#17042", "", ""], "torn": False}},
              "notes": [["left", "replay: redo", "sand"]]},
             {"say": "She applies a line only when the page LSN is below the place of the line. So a second replay gives the same board.",
              "voice": "She applies a line only when the page L S N is below the place of the line. So a second replay gives the same board.",
              "mark": ["board"], "notes": [["top", "redo is idempotent", "mint"]]},
             {"say": "A power cut during recovery is safe. Redo stops at an invalid record length: the end of the log.",
              "mark": ["book"], "line": [3, 4, 5], "notes": [["left", "the end of the log", "plain"]]},
         ]},
        {"part": 2, "title": "No commit line, so Leo's change counts as aborted",
         "chips": ["`t_xmin` and `pg_xact_status`", "Transaction 868: aborted", "Its row version stays on the page"],
         "show": BASE, "set": dict(START, book={"rows": 11, "fresh": False}), "links": {LB: "hide"},
         "code": {"title": "Output on the test Mac", "lines": cut("box3",
             " lp  | t_xmin | t_xmax | t_ctid",
             "   3 |    857 |    868 | (0,130)",
             " 130 |    868 |      0 | (0,130)",
             " pg_xact_status",
             " aborted",
             " id | balance_cents",
             "  3 |        100000",
             "  4 |           777")},
         "beats": [
             {"say": "The open change of Leo was on page 0 after recovery, in slot 130. Transaction 868 wrote it.",
              "voice": "The open change of Leo was on page zero after recovery, in slot one hundred thirty. Transaction eight hundred sixty-eight wrote it.",
              "mark": ["board"], "line": [0, 1, 2]},
             {"say": "Each row version holds the id of its writer in `t_xmin`. Transaction 868 has no commit record.",
              "voice": "Each row version holds the id of its writer in T X min. Transaction eight hundred sixty-eight has no commit record.",
              "mark": ["book"], "line": [2], "notes": [["left", "868: no commit line", "plain"]]},
             {"say": "So it counts as aborted, and no query sees its rows. Account 3 reads 100000, and account 4 keeps its 777.",
              "voice": "So it counts as aborted, and no query sees its rows. Account three reads one hundred thousand, and account four keeps its seven hundred seventy-seven.",
              "mark": ["board"], "line": [3, 4, 5, 6, 7], "notes": [["right", "account 4: 777, as committed", "mint"]]},
             {"say": "Aries, the recovery design of Mohan and colleagues from 1992, has three passes: analysis, redo and undo.",
              "voice": "Aries, the recovery design of Mohan and colleagues from nineteen ninety-two, has three passes: analysis, redo and undo.",
              "mark": ["nina"], "notes": [["top", "ARIES: analysis, redo, undo", "plain"]]},
             {"say": "Redo repeats history, also for the losers: the transactions with no commit. Then undo rolls the losers back.",
              "mark": ["book"]},
             {"say": "PostgreSQL redoes like Aries, and it has no undo pass. The commit record alone decides what a query sees.",
              "voice": "Postgres redoes like Aries, and it has no undo pass. The commit record alone decides what a query sees.",
              "mark": ["book"], "notes": [["top", "PostgreSQL: no undo pass", "plain"]]},
         ]},
        {"part": 2, "title": "Recovery reads the redo point, then the log",
         "chips": ["`pg_control`, then the WAL", "Apply what a page lacks", "Stop at the end of the log"],
         "flat": {"svg": SEQ_RECOVER},
         "beats": [
             {"say": "Here is recovery in order. Nina first asks the control file for the last checkpoint.",
              "n": 1, "hi": ["m0"]},
             {"say": "The control file gives the redo point of that checkpoint.",
              "n": 2, "hi": ["m1"]},
             {"say": "Nina reads the notebook from there. For each record, she compares its place with the page LSN.",
              "voice": "Nina reads the notebook from there. For each record, she compares its place with the page L S N.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "When the page lacks the change, she applies the record. When the page has it, she skips it.",
              "n": 5, "hi": ["m4"]},
             {"say": "At an invalid record, the log ends. Transaction 868 has no commit record, so it counts as aborted.",
              "voice": "At an invalid record, the log ends. Transaction eight hundred sixty-eight has no commit record, so it counts as aborted.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 2, "title": "In the lab, recover replays only committed work",
         "chips": ["`recover()` in `Database.kt`", "`p.lsn < r.endLsn`", "Apply open work: a false balance"],
         "show": BASE, "set": dict(START, book={"rows": 11, "fresh": False}), "links": {LB: "hide"},
         "code": {"title": "Database.kt", "lines": cut("db",
             "val records = wal.recover(start)",
             "RecordType.UPDATE -> pending...",
             "RecordType.COMMIT -> for ((id, v) in",
             "    if (p.lsn < r.endLsn) {",
             "        p.value = v",
             "        p.lsn = r.endLsn",
             "RecordType.ABORT -> pending.remove(r.txId)")},
         "beats": [
             {"say": "In the lab, you write the same recovery in Kotlin. Each log record there is 29 bytes.",
              "voice": "In the lab, you write the same recovery in Kotlin. Each log record there is twenty-nine bytes.",
              "mark": ["book"], "line": [0]},
             {"say": "The code reads the log from the redo point. It keeps the updates of each transaction aside.",
              "mark": ["book"], "line": [1], "notes": [["left", "updates wait in pending", "plain"]]},
             {"say": "At a commit record, it applies those updates, but only to a page with an older page LSN.",
              "voice": "At a commit record, it applies those updates, but only to a page with an older page L S N.",
              "mark": ["board"], "line": [2, 3, 4, 5], "move": [[BW, "back", 0], [BW, "back", 450]]},
             {"say": "An abort drops the updates. Updates with no commit stay aside, and no page ever gets them.",
              "mark": ["book"], "line": [6]},
             {"say": "The board comes back. But what if a copy to the file stopped halfway?",
              "mark": ["file"]},
         ]},
        # ================= part 4: torn pages and full-page images
        {"part": 3, "title": "A page cut in half needs a full copy",
         "chips": ["8 KB pages, smaller sectors", "Half new, half old: a torn page", "A checksum only finds it"],
         "show": BASE, "set": START, "links": {LB: "hide"},
         "beats": [
             {"say": "PostgreSQL writes pages of 8 KB. A drive promises only whole sectors of 512 bytes or 4 KB.",
              "voice": "Postgres writes pages of eight kilobytes. A drive promises only whole sectors of five hundred twelve bytes or four kilobytes.",
              "mark": ["file"], "move": [[WF, "msg", 0]], "notes": [["right", "a drive writes sectors", "plain"]]},
             {"say": "A power cut in the middle of a page write leaves the page half new and half old. That is a torn page.",
              "mark": ["file"], "set": {"lamp": {"on": False}, "file": {"lines": ["line", "line", "torn", "line"]}},
              "notes": [["right", "a torn page", "danger"]]},
             {"say": "A notebook line such as change row 14 needs an intact page. On a torn page, the replay gives a wrong page.",
              "voice": "A notebook line such as change row fourteen needs an intact page. On a torn page, the replay gives a wrong page.",
              "mark": ["book"], "set": {"lamp": {"on": False}, "file": {"lines": ["line", "line", "torn", "line"]}}},
             {"say": "Data checksums are on by default for new clusters in PostgreSQL 18. A checksum finds a torn page, but it cannot repair it.",
              "voice": "Data checksums are on by default for new clusters in Postgres eighteen. A checksum finds a torn page, but it cannot repair it.",
              "mark": ["file"], "set": {"lamp": {"on": False}, "file": {"lines": ["line", "line", "torn", "line"]}},
              "notes": [["top", "a checksum finds, not fixes", "plain"]]},
         ]},
        {"part": 3, "title": "The first change after a tick logs the page",
         "chips": ["Full-page images (FPI)", "120 images: 901,640 bytes", "About 42 times more log"],
         "show": BASE, "set": START, "links": {LB: "hide"},
         "code": {"title": "Output on the test Mac, trimmed", "lines": cut("box4",
             "   120",
             "CHECKPOINT;",
             "   WAL: records=200 fpi=120 bytes=901640",
             "   WAL: records=319 bytes=21418",
             "SET wal_compression = lz4;",
             "   WAL: records=439 fpi=120 bytes=302900")},
         "beats": [
             {"say": "So Nina adds a rule. After each tick, the first change of a page copies the full page into the notebook.",
              "mark": ["book"], "move": [[LB, "write", 0]], "set": {"book": {"rows": 11, "fresh": True}},
              "notes": [["left", "a full-page image (FPI)", "sand"]]},
             {"say": "Recovery starts at a tick, so the first line that it finds for a page is that image.",
              "mark": ["book"], "set": {"book": {"rows": 11, "fresh": True}}},
             {"say": "It restores the page from the image and replays the small records after it.",
              "mark": ["file"], "move": [[BW, "back", 0], [WF, "msg", 600]],
              "set": {"book": {"rows": 11, "fresh": True}, "file": {"lines": ["line", "line", "new", "line"]}},
              "notes": [["right", "image, then small records", "mint"]]},
             {"say": "A test in psql updates a table of 120 pages, 200 times, just after a checkpoint. How much log do you expect?",
              "voice": "A test in psql updates a table of one hundred twenty pages, two hundred times, just after a checkpoint. How much log do you expect?",
              "mark": ["book"], "line": [0, 1]},
             {"say": "It wrote 120 images and 901,640 bytes. The same updates again wrote 21,418 bytes.",
              "voice": "It wrote one hundred twenty images and about nine hundred two thousand bytes. The same updates again wrote about twenty-one thousand bytes.",
              "mark": ["book"], "line": [2, 3], "notes": [["top", "901,640 vs 21,418 bytes", "danger"]]},
         ]},
        {"part": 3, "title": "Checkpoints trade log size against recovery time",
         "chips": ["`wal_compression = lz4`", "302,231 to 302,900 bytes", "Few ticks, long recovery"],
         "show": BASE, "set": START, "links": {LB: "hide"},
         "code": {"title": "psql", "lines": cut("box4",
             "SET wal_compression = lz4;",
             "CHECKPOINT;",
             "EXPLAIN (ANALYZE, WAL, COSTS OFF,",
             "  UPDATE wallets SET balance_cents =",
             "   WAL: records=439 fpi=120 bytes=302900")},
         "beats": [
             {"say": "With `wal_compression = lz4`, the run after a checkpoint wrote between 302,231 and 302,900 bytes.",
              "voice": "With wall compression set to L Z four, the run after a checkpoint wrote about three hundred two thousand bytes.",
              "mark": ["book"], "line": [0, 1, 2, 3, 4], "notes": [["left", "lz4: about 302,000 bytes", "plain"]]},
             {"say": "PostgreSQL 15 added L Z four and Zstandard for this setting.",
              "voice": "Postgres fifteen added L Z four and Z standard for this setting.",
              "mark": ["book"]},
             {"say": "So the ticks set a trade-off. Many ticks give a short recovery and more images.",
              "mark": ["nina"], "notes": [["top", "many ticks: more images", "plain"]]},
             {"say": "Few ticks give less log and a longer recovery.",
              "mark": ["nina"], "notes": [["top", "few ticks: long recovery", "plain"]]},
             {"say": "InnoDB, the MySQL engine, uses a doublewrite buffer. It writes each batch of pages to one area first, then to their places.",
              "voice": "Inno D B, the My S Q L engine, uses a doublewrite buffer. It writes each batch of pages to one area first, then to their places.",
              "mark": ["file"], "move": [[WF, "msg", 0], [WF, "msg", 500]], "notes": [["right", "InnoDB: a doublewrite buffer", "plain"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "11 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task box1 steps text run_stub run_sol run_solxml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.store.l06.*'",
             "11 tests completed, 11 failed",
             "labs/internals/src/main/kotlin/sfz/store/l06/Database.kt",
             "./gradlew :internals:test --tests 'sfz.store.l06.*'",
             "tests=\"11\" skipped=\"0\" failures=\"0\"",
             "BUILD SUCCESSFUL in 2s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the steps by hand.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the steps by hand.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 11 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all eleven tests failed at first.",
              "line": [3, 4]},
             {"say": "In `Database.kt`, write `write`, `abort`, `commit`, `flushPage`, `checkpoint` and `recover`.",
              "voice": "In database dot K T, write the functions write, abort, commit, flush page, checkpoint and recover.",
              "line": [5]},
             {"say": "Run the tests again. With the reference answer, all 11 tests passed in 2 seconds.",
              "voice": "Run the tests again. With the reference answer, all eleven tests passed in two seconds.",
              "line": [6, 7, 8]},
         ]},
        {"part": 3, "title": "At the next power cut, the board comes back",
         "chips": ["`SHOW fsync`, `SHOW synchronous_commit`", "The board comes back whole", "`off` on a server of money"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "psql, on your servers", "lines": cut("text",
             "SHOW synchronous_commit;",
             "SHOW fsync;")},
         "beats": [
             {"say": "Back at the coffee shop, Leo does the refund of 25.00 again. The notebook gets the lines first, and COMMIT forces it.",
              "voice": "Back at the coffee shop, Leo does the refund of twenty-five again. The notebook gets the lines first, and commit forces it.",
              "mark": ["book"], "move": [[LB, "write", 0], [LB, "write", 400], [LB, "write", 800]], "set": DIRTY},
             {"say": "The power goes out. Nina restores the file, replays the notebook from the last tick, and the board comes back whole.",
              "mark": ["board"], "move": [[BW, "back", 0], [BW, "back", 450]],
              "links": {BW: "solid"}, "notes": [["top", "the refund is whole", "mint"]]},
             {"say": "You meet this log each time a payment service gets COMMIT back from PostgreSQL. That answer means that the log is on disk.",
              "voice": "You meet this log each time a payment service gets commit back from Postgres. That answer means that the log is on disk.",
              "mark": ["leo"]},
             {"say": "In your code, look for these two settings on each server of money. The value `off` is a defect.",
              "voice": "In your code, look for these two settings on each server of money. The value off is a defect.",
              "mark": ["lamp"], "line": [0, 1], "notes": [["right", "off is a defect", "danger"]]},
             {"say": "A replica and a point-in-time restore read the same notebook. So keep it safe, and keep `fsync` on.",
              "voice": "A replica and a point-in-time restore read the same notebook. So keep it safe, and keep F sync on.",
              "mark": ["book"], "notes": [["top", "keep fsync on", "mint"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            lim = 60 if st.get("flat") else 44
            for l in code["lines"]:
                if len(l) > lim:
                    bad.append(f"step {s + 1}: code line of {len(l)} chars: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "during", "evening"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
                if len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1])} chars")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
