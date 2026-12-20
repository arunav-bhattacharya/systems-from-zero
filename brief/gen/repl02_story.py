#!/usr/bin/env python3
"""The story video of repl-02, "Replication logs: statements, WAL and logical rows": writes content/story/repl-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl02_stage.py): the same coffee shop
notebook, copied at two branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop notebook, copied at two branches. Today the head shop adds 30 to each fee of merchant m1.
- The people: Anna, the head clerk (the leader), who sends each change to the branches. Ben keeps a branch copy of the same kind (a follower). Nina keeps a branch copy of a different kind.
- The stake: Ben's copy says fee 60 where the head shop says 30, and his times and refs differ. Nobody gets an error.
- Steps 1 to 5 (part 1): the slip is the statement (a statement log, 59 bytes for 80,000 rows); Ben runs it 350 ms later with his own clock and dice; a reconnect sends the tail again and the fee is 60; a sequence diagram of the turns; quieter drift (LIMIT, commit order, triggers); Anna pins her time and dice, and the fee is still 60; the row log of the demo is equal to the leader.
- Steps 6 and 7 (part 2): MySQL keeps a binary log in ROW format by default (one Write_rows event); STATEMENT is deprecated (warning 1287); LIMIT and SYSDATE get note 1592; MIXED logs the rows; the server pins INSERT_ID=4; a note is not an error.
- Steps 8 and 9 (part 3): the photocopy is the WAL: one refund wrote four records (row, index key, share lock, commit) with file numbers; the standby writes the same bytes, nothing drifts; but the same major version only, every database and index page, no single table, no other reader.
- Steps 10 to 13 (part 4): a result line: logical decoding with a slot and test_decoding; the UPDATE entry says 350, the plus 50 is gone; applied two times it stays 350 (idempotent); rowEvents and applyRow of the lab; no page, so a newer version, some tables, change data capture; the costs: 80,000 entries, no schema, no sequences, a slot left behind fills the disk.
- Steps 14 and 15 (part 5): Anna's own log sheet: a trigger writes a second row with to_jsonb(NEW) in the same transaction; 176 to 182 ms against 67 to 69 ms, about 2.6 times; a new table, a column change and TRUNCATE are missed; the outbox and the audit table.
- Steps 16 and 17: how to do it on your computer (the demo and the 21 tests of the lab); the return.
- The first fix that fails: Anna pins her own time and dice into each slip. The ref and the time match, but the fee is still 60, because fee plus 30 two times is 60.
- The turn: send the result, not the instruction: a photocopy of the page (the WAL) for an exact copy of the same kind, or a result line ("refund 9 now has 350") that is safe two times.
- The real thing: LogsDemo and its output, pin, rowEvents and applyRow of ReplicationLog.kt, SHOW BINLOG EVENTS of MySQL 8.4.13, pg_waldump of PostgreSQL 18, pg_logical_slot_get_changes with test_decoding, the trigger of capture.sql, in code panels and one sequence diagram.
- The cost or the limit: a statement drifts; the WAL ties a standby to one major version and one whole server; a row log costs one entry for each row and carries no schema and no sequences; a slot left behind fills the disk; a trigger costs 2.6 times and misses what nobody wrote it for.
- The return: at the next fee change, Ben and Nina match the head shop. In your code, look for the log that you ship: check @@binlog_format, wal_level and each row of pg_replication_slots.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl02_stage import STAGE          # noqa: E402
from flat import seq                    # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = ROOT / "brief/gen/runs/repl-02"
LESSON = json.loads((ROOT / "content/lessons/repl-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    # the try boxes, with the backticks of their markdown taken out
    **{f"box{i + 1}": _try_text(i).replace("`", "") for i in range(5)},
    "sol": (LAB / "solution/kotlin/sfz/repl/l02/ReplicationLog.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/repl/l02/demo/LogsDemo.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/repl/l02/StatementReplayTest.kt").read_text(),
    "task": "cd labs && " + LESSON["lab"]["run"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}
for f in RUN.glob("*.txt"):          # the measured output of this computer (LogsDemo, the lab tests)
    SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and with runs of spaces made one, is in one of the sources `where`.
    A "..." marks a cut: each piece between the cuts is in the same source."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        pieces = [p.strip() for p in l.split("...") if p.strip()]
        if pieces and not any(all(sq(p) in sq(SRC.get(k, "")) for p in pieces) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A_B, A_N = "ab", "an"
BASE = ["book", "anna", "ben", "nina", "tb", "tn"]
START = {"tb": {"total": "0", "marks": 2}, "tn": {"total": "300", "marks": 3}, "book": {"rows": 5, "fresh": False}}
FEE60 = dict(START, tb={"total": "60", "marks": 6})
FEE30 = dict(START, tb={"total": "30", "marks": 3})

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Ben's own clock and dice (now() and random() on the follower), a stopwatch for the trigger cost
things["clock"] = {"kind": "AlarmClock", "at": [8, -11], "phone": None, "name": "Ben's clock", "opts": {}}
things["dice"] = {"kind": "Dice", "at": [4, -15], "phone": None, "name": "Ben's dice", "opts": {}}
things["watch"] = {"kind": "Stopwatch", "at": [6, -12], "phone": None, "name": "Stopwatch", "opts": {"value": 0.4}}

SEQ_SLIP = seq(["Anna", "Ben"], [
    {"from": "Anna", "to": "Ben", "label": "INSERT ... now(), random()"},
    {"from": "Ben", "to": "Ben", "label": "his clock: 1000360"},
    {"from": "Anna", "to": "Ben", "label": "fee = fee + 30"},
    {"from": "Ben", "to": "Ben", "label": "fee 30"},
    {"from": "Anna", "to": "Ben", "label": "reconnect: fee = fee + 30"},
    {"from": "Ben", "to": "Ben", "label": "fee 60"},
], label="Statement replay: the follower runs each statement again, and a resend runs the update two times")

STORY = {
    "slug": "repl-02", "lesson": "repl-02", "section": 0,
    "title": "Send the result, not the instruction: replication logs",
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
        # ================= part 1: a statement log runs the SQL again
        {"part": 0, "title": "Anna must tell two branches about each change",
         "chips": ["One leader, two copies", "Add 30 to each fee of `m1`", "The copies can drift"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Your coffee shop notebook has a copy at two branches. Anna, the head clerk, writes each change first.",
              "mark": ["book"], "notes": [["top", "one notebook, two copies", "sand"]]},
             {"say": "Ben keeps one branch copy, and Nina keeps the other. Each copy must match the head shop.",
              "mark": ["ben", "nina"], "notes": [["left", "Ben: a branch copy", "sand"], ["right", "Nina: a branch copy", "sand"]]},
             {"say": "In the code, Anna is the leader, and each branch is a follower. The leader sends its log to each follower.",
              "mark": ["anna"], "move": [[A_B, "msg", 0], [A_N, "msg", 300]]},
             {"say": "Today Anna adds 30 to each fee of merchant `m1`. The fee on Ben's tally must say 30.",
              "voice": "Today Anna adds thirty to each fee of merchant M one. The fee on Ben's tally must say thirty.",
              "mark": ["tb"], "notes": [["top", "fee + 30 for m1", "plain"]]},
             {"say": "What does Anna send: the instruction, or the result? Make a guess before you watch.",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "The first log sends the instruction itself",
         "chips": ["A statement log", "59 bytes, also for 80,000 rows", "Ben runs the text again"],
         "show": BASE, "set": START, "links": {A_N: "hide"},
         "code": {"title": "Output of LogsDemo", "lines": cut("run_logsdemo",
             "statement log:",
             "1  INSERT INTO payments (merchant, ...",
             "   ... md5(random()::text), now());",
             "4  UPDATE payments SET fee = fee + 30",
             "   WHERE merchant = 'm1';",
             "5  DELETE FROM payments",
             "   WHERE merchant = 'm2' LIMIT 1;")},
         "beats": [
             {"say": "The simplest way: Anna sends Ben the instruction itself, on a slip. Ben runs it on his copy.",
              "mark": ["anna"], "move": [[A_B, "msg", 0]], "notes": [["top", "the slip: the SQL text", "sand"]]},
             {"say": "In the code, this is a statement log. Each entry holds the SQL text of one statement.",
              "voice": "In the code, this is a statement log. Each entry holds the S Q L text of one statement.",
              "mark": ["book"], "line": [0, 3, 4], "notes": [["top", "a statement log", "sand"]]},
             {"say": "The update of a batch is 59 bytes, also when it changes 80,000 rows. A person can read it.",
              "voice": "The update of a batch is fifty-nine bytes, also when it changes eighty thousand rows. A person can read it.",
              "mark": ["book"], "line": [3, 4]},
             {"say": "The demo of the lab runs five statements on the leader. Three insert a payment with `random()` and `now()`.",
              "voice": "The demo of the lab runs five statements on the leader. Three insert a payment with random and now.",
              "mark": ["anna"], "line": [1, 2]},
             {"say": "Then statement 4 adds 30 to each fee of `m1`, and statement 5 deletes one payment with `LIMIT 1`.",
              "voice": "Then statement four adds thirty to each fee of M one, and statement five deletes one payment with limit one.",
              "mark": ["anna"], "line": [3, 4, 5, 6]},
         ]},
        {"part": 0, "title": "Ben runs each slip with his own clock",
         "chips": ["`now()` and `random()` on Ben", "350 ms later", "Other time, other ref"],
         "show": BASE + ["clock", "dice"], "set": START, "links": {A_N: "hide"},
         "code": {"title": "Output of LogsDemo", "lines": cut("run_logsdemo",
             "              id ... fee ref     created_at",
             "leader         1 ... 30 23c52a1a 1000010",
             "statement copy 1 ... 60 d850e0b3 1000360")},
         "beats": [
             {"say": "Ben runs each slip 350 ms after Anna. He reads the time from his own clock.",
              "voice": "Ben runs each slip three hundred fifty milliseconds after Anna. He reads the time from his own clock.",
              "mark": ["clock"], "move": [[A_B, "msg", 0]]},
             {"say": "So his row says 1000360, where Anna's row says 1000010.",
              "voice": "So his row says one million three hundred sixty, where Anna's row says one million ten.",
              "mark": ["clock"], "line": [1, 2], "notes": [["left", "created_at: 1000360", "danger"]]},
             {"say": "The reference of the payment comes from a random number. Ben throws his own dice.",
              "mark": ["dice"]},
             {"say": "His ref is `d850e0b3`, and Anna's ref is `23c52a1a`. Each server did what the slip told it.",
              "voice": "His ref starts with D eight five zero, and Anna's ref starts with two three C five. Each server did what the slip told it.",
              "mark": ["dice"], "line": [1, 2], "notes": [["left", "ref: d850e0b3", "danger"]]},
         ]},
        {"part": 0, "title": "A resend adds 30 again: fee 60",
         "chips": ["The tail of the log arrives again", "`fee + 30` runs two times", "Fee 60, and no error"],
         "flat": {"svg": SEQ_SLIP},
         "beats": [
             {"say": "Here are the turns, from top to bottom. Anna sends the insert, and Ben runs it with his own clock.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then the slip with fee plus 30 arrives, and Ben's fee is 30.",
              "voice": "Then the slip with fee plus thirty arrives, and Ben's fee is thirty.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Now Ben's line drops for a moment. After the reconnect, the tail of the log arrives a second time.",
              "n": 5, "hi": ["m4"]},
             {"say": "Make a guess: what does Ben's fee say now?",
              "n": 5, "hi": ["m4"]},
             {"say": "Ben adds 30 again, and his fee says 60. Nobody gets an error.",
              "voice": "Ben adds thirty again, and his fee says sixty. Nobody gets an error.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 0, "title": "Other statements drift in quieter ways",
         "chips": ["`LIMIT` with no `ORDER BY`", "Commit order swaps ids", "Different rows, no error"],
         "show": BASE, "set": FEE60, "links": {A_N: "hide"},
         "code": {"title": "StatementReplayTest.kt", "lines": cut("test",
             "p.run(Statement.DeleteSome(",
             "  merchant = null, limit = 2))",
             "assertThat(p.leader.rows.keys)",
             "  .containsExactlyInAnyOrder(1L, 3L, 5L, 6L)",
             "assertThat(p.follower.rows.keys)",
             "  .containsExactlyInAnyOrder(3L, 4L, 5L, 6L)")},
         "beats": [
             {"say": "A delete with `LIMIT` deletes the first rows that the follower meets.",
              "voice": "A delete with limit deletes the first rows that the follower meets.",
              "mark": ["ben"], "move": [[A_B, "msg", 0]], "line": [0, 1]},
             {"say": "A follower loaded from a copy stores its rows in another order. So it deletes other rows.",
              "mark": ["tb"], "line": [2, 3, 4, 5], "notes": [["left", "other rows deleted", "danger"]]},
             {"say": "Two inserts that commit in the other order get swapped ids. A trigger that calls `now()` runs again on each follower.",
              "voice": "Two inserts that commit in the other order get swapped ids. A trigger that calls now runs again on each follower.",
              "mark": ["ben"], "notes": [["left", "swapped ids", "danger"]]},
             {"say": "The lab tests show each case. Can Anna make the slip safe?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "Pinned values fix the time, not the fee",
         "chips": ["`pin` writes Anna's values in", "Ref and time now match", "Fee still 60"],
         "show": BASE + ["clock", "dice"], "set": FEE60, "links": {A_N: "hide"},
         "code": {"title": "ReplicationLog.kt", "lines": cut("sol run_logsdemo_pin",
             "is Statement.Insert -> statement.copy(",
             "  ref = ... Ref.Fixed(on.randomRef()) ...",
             "  createdAt = ... Ts.At(on.now()) ...",
             ")",
             "else -> statement",
             "statement copy 1 ... 60 23c52a1a 1000010")},
         "beats": [
             {"say": "First fix: Anna writes her own time and her own dice roll into each slip. Ben does not use his.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[A_B, "msg", 0]], "notes": [["top", "first fix: pin the values", "plain"]]},
             {"say": "In the code, `pin` replaces `now()` and `random()` with the values of the leader.",
              "voice": "In the code, pin replaces now and random with the values of the leader.",
              "mark": ["anna"], "line": [0, 1, 2, 3]},
             {"say": "Now Ben's ref and time match Anna's. But his fee still says 60.",
              "voice": "Now Ben's ref and time match Anna's. But his fee still says sixty.",
              "mark": ["tb"], "line": [5], "notes": [["left", "fee still 60", "danger"]]},
             {"say": "A pinned value does not make fee plus 30 safe two times. The update has nothing to pin.",
              "voice": "A pinned value does not make fee plus thirty safe two times. The update has nothing to pin.",
              "mark": ["tb"], "line": [4]},
         ]},
        {"part": 0, "title": "A row log writes what the statement did",
         "chips": ["`update id=1 -> ... fee=30`", "Statement 4: two row entries", "Row copy equals the leader"],
         "show": BASE, "set": FEE30, "links": {A_N: "hide"},
         "code": {"title": "Output of LogsDemo", "lines": cut("run_logsdemo",
             "row log:",
             "insert id=1 merchant=m1 amount=1250 ...",
             "update id=1 -> ... fee=30 ...",
             "update id=3 -> ... fee=30 ...",
             "delete id=2",
             "row copy equals the leader: true")},
         "beats": [
             {"say": "The fix: log what the statement did. Each entry names one row and its new values.",
              "mark": ["book"], "line": [0, 1], "move": [[A_B, "write", 0]], "notes": [["top", "log the result", "mint"]]},
             {"say": "Statement 4 became two row entries, one for each row that it changed. Each one says fee 30.",
              "voice": "Statement four became two row entries, one for each row that it changed. Each one says fee thirty.",
              "mark": ["tb"], "line": [2, 3], "move": [[A_B, "write", 0], [A_B, "write", 500]]},
             {"say": "The tail arrived two times here too. The row copy still equals the leader.",
              "mark": ["tb"], "line": [5], "notes": [["left", "fee 30, equal", "mint"]]},
             {"say": "So which log does a real database ship?",
              "mark": ["anna"]},
         ]},
        # ================= part 2: MySQL logs rows by default
        {"part": 1, "title": "MySQL logs rows by default",
         "chips": ["The binary log of MySQL 8.4", "`@@binlog_format`: `ROW`", "`STATEMENT` is deprecated"],
         "show": BASE, "set": FEE30, "links": {A_N: "hide"},
         "code": {"title": "mysql as root, MySQL 8.4.13", "lines": cut("box2",
             "SELECT @@version, @@binlog_format;",
             "INSERT INTO payments ... NOW(6)), ...",
             "Write_rows   table_id: 85 flags: STMT_END_F",
             "SET SESSION binlog_format = 'STATEMENT';",
             "1287, ... '@@binlog_format' is deprecated")},
         "beats": [
             {"say": "MySQL keeps a log for its replicas, the binary log. It has three formats: statement, row and mixed.",
              "voice": "My S Q L keeps a log for its replicas, the binary log. It has three formats: statement, row and mixed.",
              "mark": ["book"], "notes": [["top", "the binary log", "plain"]]},
             {"say": "On MySQL 8.4, the format is row by default. An insert of three rows became one `Write_rows` event.",
              "voice": "On My S Q L eight point four, the format is row by default. An insert of three rows became one write rows event.",
              "mark": ["book"], "line": [0, 1, 2], "move": [[A_B, "write", 0]], "notes": [["top", "ROW: one Write_rows event", "mint"]]},
             {"say": "Ask for the statement format, and MySQL gives warning 1287: the setting is deprecated.",
              "voice": "Ask for the statement format, and My S Q L gives a warning: the setting is deprecated.",
              "mark": ["anna"], "line": [3, 4], "notes": [["top", "warning 1287: deprecated", "danger"]]},
         ]},
        {"part": 1, "title": "An unsafe statement gets a note, not an error",
         "chips": ["`LIMIT` and `SYSDATE(6)`", "Note 1592, and `INSERT_ID=4`", "Nobody reads a note"],
         "show": BASE, "set": FEE30, "links": {A_N: "hide"},
         "code": {"title": "SHOW BINLOG EVENTS", "lines": cut("box2",
             "Write_rows   table_id: 85 flags: STMT_END_F",
             "Query   ... LIMIT 1",
             "Intvar       INSERT_ID=4",
             "Query   ... SYSDATE(6))",
             "Delete_rows  table_id: 85 flags: STMT_END_F")},
         "beats": [
             {"say": "In statement format, a delete with `LIMIT 1` goes in as its text. MySQL adds note 1592: an unsafe statement.",
              "voice": "In statement format, a delete with limit one goes in as its text. My S Q L adds a note: an unsafe statement.",
              "mark": ["ben"], "line": [1], "move": [[A_B, "msg", 0]], "notes": [["left", "note 1592: unsafe", "danger"]]},
             {"say": "An insert with `SYSDATE(6)` gets the same note. The replica can read a different time.",
              "voice": "An insert with sys date gets the same note. The replica can read a different time.",
              "mark": ["ben"], "line": [3], "move": [[A_B, "msg", 0]]},
             {"say": "Before that insert, the log holds `INSERT_ID=4`. The server pins its new id, so the replica does not choose one.",
              "voice": "Before that insert, the log holds insert I D equals four. The server pins its new id, so the replica does not choose one.",
              "mark": ["book"], "line": [2], "notes": [["top", "the server pins one value", "mint"]]},
             {"say": "In mixed format, the same delete gives no note. The log holds a `Delete_rows` event.",
              "voice": "In mixed format, the same delete gives no note. The log holds a delete rows event.",
              "mark": ["book"], "line": [4], "move": [[A_B, "write", 0]]},
             {"say": "A note is not an error, and nobody reads a note in a session. Can Anna send a thing that cannot drift?",
              "mark": ["anna"], "notes": [["top", "a note, not an error", "danger"]]},
         ]},
        # ================= part 3: the WAL ships the bytes of the pages
        {"part": 2, "title": "The photocopy of a page is the WAL",
         "chips": ["`pg_waldump` of one INSERT", "Row, index key, lock, commit", "Files and pages, no SQL"],
         "show": BASE + ["copier"], "set": dict(FEE30, copier={"sheets": 0}), "links": {A_N: "hide"},
         "code": {"title": "pg_waldump, PostgreSQL 18", "lines": cut("box3",
             "rmgr: Heap ... desc: INSERT off: 8, ...",
             "  ... rel 1663/16492/17475 blk 0",
             "rmgr: Btree ... INSERT_LEAF off: 8, ...",
             "  ... rel 1663/16492/17487 blk 1",
             "rmgr: Heap ... LOCK ... KEYSHR_LOCK] ...",
             "  ... rel 1663/16492/17439 blk 0",
             "rmgr: Transaction ... desc: COMMIT ...")},
         "beats": [
             {"say": "Anna can photocopy her page and send the copy. In PostgreSQL, that copy is the write-ahead log, or WAL.",
              "voice": "Anna can photocopy her page and send the copy. In Postgres, that copy is the write-ahead log, or W A L.",
              "mark": ["copier"], "set": {"copier": {"sheets": 1}}, "move": [[A_B, "heavy", 0]],
              "notes": [["top", "the photocopy: the WAL", "sand"]]},
             {"say": "PostgreSQL writes the WAL before it changes a data file. A standby replays it on a copy of the files.",
              "voice": "Postgres writes the W A L before it changes a data file. A standby replays it on a copy of the files.",
              "mark": ["ben"], "notes": [["left", "Ben: a standby", "sand"]]},
             {"say": "One refund wrote four records. The first is the new row, in the file of the table `refunds`.",
              "voice": "One refund wrote four records. The first is the new row, in the file of the table refunds.",
              "mark": ["copier"], "line": [0, 1], "set": {"copier": {"sheets": 3}}},
             {"say": "The second is the key in the index. The third is a share lock on payment 3, from the foreign key.",
              "voice": "The second is the key in the index. The third is a share lock on payment three, from the foreign key.",
              "mark": ["copier"], "line": [2, 3, 4, 5], "set": {"copier": {"sheets": 3}}},
             {"say": "The fourth is the commit. Each record names a file, a block and an offset, and no SQL.",
              "voice": "The fourth is the commit. Each record names a file, a block and an offset, and no S Q L.",
              "mark": ["copier"], "line": [6], "set": {"copier": {"sheets": 3}}, "notes": [["top", "which bytes, on which page", "plain"]]},
         ]},
        {"part": 2, "title": "A photocopy fits only the same notebook",
         "chips": ["The same bytes in the same pages", "Same major version only", "No single table"],
         "show": BASE + ["copier"], "set": dict(FEE30, copier={"sheets": 3}), "links": {A_N: "hide"},
         "code": {"title": "psql, the same box", "lines": cut("box3",
             "SELECT pg_relation_filenode('refunds')",
             "  AS refunds,",
             "  pg_relation_filenode('refunds_pkey')",
             "  AS refunds_pkey, ...",
             "refunds 17475, refunds_pkey 17487")},
         "beats": [
             {"say": "Ben writes the same bytes into the same pages, also the index pages. Nothing is left to compute, so nothing can drift.",
              "mark": ["ben"], "move": [[A_B, "heavy", 0]], "notes": [["left", "the same bytes, no drift", "mint"]]},
             {"say": "But the record speaks the language of one storage format. The numbers name files on one server.",
              "mark": ["copier"], "line": [0, 1, 2, 3, 4]},
             {"say": "The docs say that a standby cannot replay the WAL of another major release. A standby on 17 cannot follow a primary on 18.",
              "voice": "The docs say that a standby cannot replay the W A L of another major release. A standby on seventeen cannot follow a primary on eighteen.",
              "mark": ["nina"], "notes": [["right", "17 cannot follow 18", "danger"]]},
             {"say": "The WAL also holds each database of the server and each page that VACUUM touched. You cannot ship one table.",
              "voice": "The W A L also holds each database of the server and each page that vacuum touched. You cannot ship one table.",
              "mark": ["nina"], "notes": [["right", "no single table", "danger"]]},
             {"say": "So the WAL is the right log for an exact copy that can take over. How does Nina get only the results?",
              "voice": "So the W A L is the right log for an exact copy that can take over. How does Nina get only the results?",
              "mark": ["nina"]},
         ]},
        # ================= part 4: a row log ships results
        {"part": 3, "title": "Nina gets a result line from the WAL",
         "chips": ["`wal_level = logical`", "A slot with `test_decoding`", "One entry for each row"],
         "show": BASE, "set": FEE30, "links": {A_B: "hide"},
         "code": {"title": "psql, after wal_level = logical", "lines": cut("box4",
             "SHOW wal_level;",
             "SELECT slot_name FROM ...",
             "  pg_create_logical_replication_slot(",
             "    'peek', 'test_decoding');",
             "UPDATE refunds SET amount_minor =",
             "  amount_minor + 50 WHERE payment_id = 4;",
             "SELECT xid, data FROM",
             "  pg_logical_slot_get_changes('peek', ...")},
         "beats": [
             {"say": "Anna can also send the result: one line for each row that changed, with its new values.",
              "mark": ["anna"], "move": [[A_N, "write", 0]], "notes": [["top", "a result line: one row", "sand"]]},
             {"say": "PostgreSQL has no second log for this. With `wal_level` set to logical, it decodes the WAL into row changes.",
              "voice": "Postgres has no second log for this. With the wal level set to logical, it decodes the W A L into row changes.",
              "mark": ["book"], "line": [0]},
             {"say": "An output plugin gives the shape. `pgoutput` feeds the built-in replication, and `test_decoding` prints text.",
              "voice": "An output plugin gives the shape. P G output feeds the built-in replication, and test decoding prints text.",
              "mark": ["book"], "line": [1, 2, 3]},
             {"say": "The box makes a slot and adds 50 to refund 9, which holds 300. Then it reads the changes of the slot.",
              "voice": "The box makes a slot and adds fifty to refund nine, which holds three hundred. Then it reads the changes of the slot.",
              "mark": ["tn"], "line": [4, 5, 6, 7], "notes": [["right", "refund 9: 300 + 50", "plain"]]},
         ]},
        {"part": 3, "title": "The line says 350, so twice is still 350",
         "chips": ["`amount_minor[bigint]:350`", "The plus 50 is gone", "Idempotent: safe two times"],
         "show": BASE, "set": FEE30, "links": {A_B: "hide"},
         "code": {"title": "Output of pg_logical_slot_get_changes", "lines": cut("box4",
             " 859 | BEGIN 859",
             " 859 | table public.refunds: UPDATE:",
             "   refund_id[bigint]:9 ...",
             "   amount_minor[bigint]:350 ...",
             " 859 | COMMIT 859",
             " 860 | table public.refunds: DELETE:",
             "   refund_id[bigint]:8")},
         "beats": [
             {"say": "Make a guess: what does the update entry say?",
              "mark": ["nina"], "line": [1]},
             {"say": "It says refund 9 now has amount 350. The plus 50 is gone.",
              "voice": "It says refund nine now has amount three hundred fifty. The plus fifty is gone.",
              "mark": ["tn"], "line": [2, 3], "set": {"tn": {"total": "350", "marks": 4}}, "move": [[A_N, "write", 0]],
              "notes": [["right", "UPDATE: amount 350", "sand"]]},
             {"say": "The line arrives two times, and Nina still has 350. A change with the same result after one run and after two is idempotent.",
              "voice": "The line arrives two times, and Nina still has three hundred fifty. A change with the same result after one run and after two is idempotent.",
              "mark": ["tn"], "set": {"tn": {"total": "350", "marks": 4}}, "move": [[A_N, "write", 0], [A_N, "write", 700]],
              "notes": [["right", "two times: still 350", "mint"]]},
             {"say": "A delete entry holds only the key. The docs of MongoDB say the same of its log: each operation is idempotent.",
              "voice": "A delete entry holds only the key. The docs of Mongo D B say the same of its log: each operation is idempotent.",
              "mark": ["nina"], "line": [5, 6], "set": {"tn": {"total": "350", "marks": 4}}},
         ]},
        {"part": 3, "title": "In the lab, applyRow puts the value",
         "chips": ["`rowEvents` and `applyRow`", "Put the row, never add", "Move `nextId` past each id"],
         "show": BASE, "set": dict(FEE30, tn={"total": "350", "marks": 4}), "links": {A_B: "hide"},
         "code": {"title": "ReplicationLog.kt", "lines": cut("sol",
             "fun applyRow(event: RowEvent) {",
             "  is RowEvent.Inserted ->",
             "    rows[event.id] = event.row",
             "  is RowEvent.Updated ->",
             "    rows[event.id] = event.row",
             "  is RowEvent.Deleted ->",
             "    rows.remove(event.id)",
             "  ...nextId = maxOf(nextId, event.id + 1)")},
         "beats": [
             {"say": "In the lab, `rowEvents` compares the table before and after one statement. It gives one event for each changed row.",
              "voice": "In the lab, row events compares the table before and after one statement. It gives one event for each changed row.",
              "mark": ["book"]},
             {"say": "Then `applyRow` puts the row of the event under its id. It never adds to the old value.",
              "voice": "Then apply row puts the row of the event under its id. It never adds to the old value.",
              "mark": ["nina"], "line": [0, 1, 2, 3, 4], "move": [[A_N, "write", 0]]},
             {"say": "A delete removes the id, and a second delete finds nothing. So each event is safe two times.",
              "mark": ["nina"], "line": [5, 6]},
             {"say": "The last line moves the id counter past each copied id. A promoted follower then gives out no id twice.",
              "mark": ["nina"], "line": [7], "notes": [["right", "no id given out twice", "mint"]]},
         ]},
        {"part": 3, "title": "Rows travel anywhere, but cost more",
         "chips": ["A newer version, some tables", "80,000 rows: 80,000 entries", "No schema, no sequences"],
         "show": BASE, "set": dict(FEE30, tn={"total": "350", "marks": 4}), "links": {A_B: "hide"},
         "callout": ["insight", "Rule", "Ship the result, not the instruction."],
         "beats": [
             {"say": "A row entry names no page. So Nina can run a newer major version, or another database, and take some tables only.",
              "mark": ["nina"], "notes": [["right", "a newer version is fine", "mint"]]},
             {"say": "That gives an upgrade with a short switch. Other systems can read the same stream: that is change data capture.",
              "mark": ["book"], "move": [[A_N, "write", 0], [A_N, "write", 500]]},
             {"say": "But one update of 80,000 rows is 80,000 entries. The schema and the sequences do not travel.",
              "voice": "But one update of eighty thousand rows is eighty thousand entries. The schema and the sequences do not travel.",
              "mark": ["nina"], "notes": [["top", "no DDL, no sequences", "danger"]]},
             {"say": "And a slot that nobody reads keeps each WAL file for its reader. The disk of the primary fills up.",
              "voice": "And a slot that nobody reads keeps each W A L file for its reader. The disk of the primary fills up.",
              "mark": ["book"], "notes": [["top", "drop each slot you make", "danger"]]},
             {"say": "And what if Anna needs a shape that no log of the database gives?",
              "mark": ["anna"]},
         ]},
        # ================= part 5: a log built with a trigger
        {"part": 4, "title": "Anna keeps her own log sheet with a trigger",
         "chips": ["A trigger with `to_jsonb(NEW)`", "A second row in the same transaction", "You choose the shape"],
         "show": BASE + ["sheet"], "set": dict(FEE30, tn={"total": "350", "marks": 4}, sheet={"lines": ["free", "free", "free"]}),
         "links": {A_B: "hide"},
         "code": {"title": "capture.sql", "lines": cut("box5",
             "CREATE TRIGGER refunds_capture",
             "  AFTER INSERT OR UPDATE OR DELETE",
             "  ON refunds FOR EACH ROW",
             "  EXECUTE FUNCTION log_refund_change();",
             "INSERT INTO refunds_changes",
             "  (op, refund_id, row_data)",
             "  VALUES (..., to_jsonb(NEW));")},
         "beats": [
             {"say": "Anna can also keep her own log sheet. Each change of a refund adds one line to the sheet.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["new", "free", "free"]}}, "notes": [["right", "Anna's own log sheet", "sand"]]},
             {"say": "In the code, a trigger runs on each insert, update and delete. It writes the row as JSON into a log table.",
              "voice": "In the code, a trigger runs on each insert, update and delete. It writes the row as J S O N into a log table.",
              "mark": ["sheet"], "line": [0, 1, 2, 3, 4, 5, 6], "set": {"sheet": {"lines": ["new", "new", "new"]}}},
             {"say": "The second row goes in the same transaction as the change. A separate program reads the sheet in order and sends each line on.",
              "mark": ["sheet"], "set": {"sheet": {"lines": ["new", "new", "new"]}},
              "move": [[A_N, "write", 0], [A_N, "write", 500], [A_N, "write", 1000]]},
             {"say": "You choose the tables, the shape and the target. Now make a guess: what does the second row cost?",
              "mark": ["anna"], "set": {"sheet": {"lines": ["new", "new", "new"]}}},
         ]},
        {"part": 4, "title": "The log sheet costs 2.6 times, and misses things",
         "chips": ["20,000 inserts, three runs", "176 to 182 ms, not 67 to 69 ms", "New tables and TRUNCATE missed"],
         "show": BASE + ["sheet", "watch"], "set": dict(FEE30, tn={"total": "350", "marks": 4}, sheet={"lines": ["new", "new", "new"]}),
         "links": {A_B: "hide"},
         "code": {"title": "capture.sql, the timing", "lines": cut("box5 text",
             "\\timing on",
             "INSERT INTO refunds ...",
             "  SELECT 6, 100, 'customer_request', now()",
             "  FROM generate_series(1, 20000);",
             "with the trigger | 176 to 182 ms",
             "with no trigger | 67 to 69 ms")},
         "beats": [
             {"say": "With the trigger, 20,000 inserts took 176 to 182 ms. With no trigger, they took 67 to 69 ms.",
              "voice": "With the trigger, twenty thousand inserts took one hundred seventy-six to one hundred eighty-two milliseconds. With no trigger, they took sixty-seven to sixty-nine.",
              "mark": ["watch"], "line": [0, 1, 2, 3, 4, 5], "set": {"watch": {"value": 0.7}}, "notes": [["right", "about 2.6 times", "danger"]]},
             {"say": "That is about 2.6 times as long, and each extra millisecond is inside the transaction that inserts.",
              "voice": "That is about two point six times as long, and each extra millisecond is inside the transaction that inserts.",
              "mark": ["watch"], "set": {"watch": {"value": 0.7}}},
             {"say": "A trigger also misses what nobody wrote it for. A new table has no trigger, and a column change is not a row change.",
              "mark": ["sheet"], "notes": [["right", "missed: new tables", "danger"]]},
             {"say": "And `TRUNCATE` fires no row trigger. The same idea lives on in an audit table and in the transactional outbox.",
              "voice": "And truncate fires no row trigger. The same idea lives on in an audit table and in the transactional outbox.",
              "mark": ["sheet"], "notes": [["top", "the outbox: an event row", "plain"]]},
         ]},
        # ================= how to do it, and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "21 tests fail, then pass", "Docker for the boxes"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_logsdemo run_stubTest run_solutionTest",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.repl.l02.demo.LogsDemoKt -q",
             "statement copy equals the leader: false; ...",
             "  ... row copy equals the leader: true",
             "./gradlew :sim:test --tests 'sfz.repl.l02.*'",
             "21 tests completed, 21 failed",
             "labs/sim/src/main/kotlin/sfz/repl/l02/ReplicationLog.kt",
             "Write rowEvents(before, after) ...",
             "Write Server.applyRow ...",
             "Write pin: replace now() and random() ...",
             "./gradlew :sim:test --tests 'sfz.repl.l02.*'",
             "... always ends up with the leader's table PASSED",
             "BUILD SUCCESSFUL in 32s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the demo, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the demo, with no Docker.",
              "line": [0, 1]},
             {"say": "It prints both logs. The statement copy differs from the leader, and the row copy equals it.",
              "line": [2, 3]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 21 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all twenty-one tests failed at first.",
              "line": [4, 5]},
             {"say": "In `ReplicationLog.kt`, write `rowEvents`, `applyRow` and `pin`.",
              "voice": "In replication log dot K T, write row events, apply row and pin.",
              "line": [6, 7, 8, 9]},
             {"say": "Run the tests again. With the reference answer, all 21 tests passed in 32 seconds.",
              "voice": "Run the tests again. With the reference answer, all twenty-one tests passed in thirty-two seconds.",
              "line": [10, 11, 12]},
         ]},
        {"part": 4, "title": "At the next fee change, each copy matches",
         "chips": ["Statement, WAL, rows or a trigger", "Ship the result", "A slot left behind"],
         "show": BASE, "set": dict(FEE30, tn={"total": "350", "marks": 4}),
         "code": {"title": "On your servers", "lines": cut("box2 box4 text",
             "SELECT @@version, @@binlog_format;",
             "SHOW wal_level;",
             "pg_replication_slots")},
         "beats": [
             {"say": "At the next fee change, Ben gets the photocopy and Nina gets the result lines. Both copies say fee 30.",
              "voice": "At the next fee change, Ben gets the photocopy and Nina gets the result lines. Both copies say fee thirty.",
              "mark": ["ben", "nina"], "move": [[A_B, "heavy", 0], [A_N, "write", 300]],
              "notes": [["top", "each copy matches", "mint"]]},
             {"say": "A statement runs the work again. The WAL copies pages, and a row log copies results.",
              "voice": "A statement runs the work again. The W A L copies pages, and a row log copies results.",
              "mark": ["book"]},
             {"say": "In your code, look for the log that you ship. On MySQL, any format but row needs a reason.",
              "voice": "In your code, look for the log that you ship. On My S Q L, any format but row needs a reason.",
              "mark": ["ben"], "line": [0], "notes": [["left", "binlog_format: ROW", "plain"]]},
             {"say": "On PostgreSQL, read `wal_level`, and alert on the WAL that each replication slot holds back.",
              "voice": "On Postgres, read the wal level, and alert on the W A L that each replication slot holds back.",
              "mark": ["nina"], "line": [1, 2], "notes": [["right", "watch each slot", "plain"]]},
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
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"nothing", "thing", "string", "warning", "setting", "decoding"}:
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
            if "line" in bt and not (st.get("code") or (st.get("flat") or {}).get("code")):
                bad.append(f"step {s + 1} beat {b + 1}: a line mark with no code")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/repl-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
