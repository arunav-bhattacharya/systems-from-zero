#!/usr/bin/env python3
"""The story video of store-01, "Bytes, pages and durability: a log-structured store": writes content/story/store-01.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store01_stage.py): the same coffee shop counter,
the same notebook by the till, Anna and Ben, the index at the back, the lamp and the new notebook, and it plays alone.

The plan:
- The place: your coffee shop at the end of the day. Each card payment goes on the next line of the notebook by the till, in pen, and the card reader shows Approved.
- The people: Anna, the owner, who writes the notebook (the store code), and Ben, a customer who pays by card. Two more customers wait behind Ben for the group commit; they have no names.
- The stake: the reader shows Approved for Ben, the lights go out, and the next morning his line is not in the notebook. Nobody saw an error.
- Steps 1 to 5 (part 1): the scene and the stake; write puts the bytes in the page cache in RAM; force waits for the drive (fdatasync, fsync, F_FULLFSYNC); the guess and the FsyncDemo output (about 4 ms a force, 200 to 250 records a second); group commit (a batch of 50: 20 forces, 81 to 113 ms).
- Steps 6 to 9 (part 2): a read from the top costs 40 MB, and an overwrite in place fails (CAPTURED 8 bytes, PENDING 7); Bitcask appends, and the index at the back is the keydir; one lookup in RAM and one read of the drive (byte 92, dead bytes at 0, no read for an absent key); PostgreSQL appends to its WAL too (128 bytes: Heap 82, Transaction 34).
- Steps 10 to 14 (part 3): the lights go out in the middle of a line (a torn tail) and the keydir in RAM is gone; the recovery scan and its three checks (a large code step); cut the file at the end of the last good record, or the next put is lost; a sequence diagram of one put (write, force, OK) and of a retry after the crash; PostgreSQL after SIGKILL (1004 rows before and after, invalid record length ... got 0).
- Steps 15 to 17 (part 4): dead lines fill the notebook (35,920 bytes for 370 live, about 97); copy the newest line of each key into a new notebook, force it, rename it with ATOMIC_MOVE; real Bitcask (closed files, hint files), write amplification, and the limit of a hash map (no order, each key in RAM).
- Step 18: how to do it on your computer (FsyncDemo, the lab: 12 tests fail, then all 12 pass).
- Step 19: the return.
- The first fix that fails: a force after each line is safe but costs about 4 ms a line. Then a read from the top, an overwrite in place, a restart with no cut after a torn line, and live lines moved down inside the same notebook.
- The turn: one force for a group of lines; each change on a new line with an index at the back; the cut at the first bad line; a new notebook that one rename swaps in.
- The real thing: FileChannel.write and force, the output of FsyncDemo, put, get, recover and merge of the lab LogStore.kt, the WAL records of pg_waldump and the recovery lines of PostgreSQL, in code panels and large code steps.
- The cost or the limit: about 4 ms for each force; the merge writes each live value again (write amplification); the keydir keeps each key in RAM and a hash map has no order, so a range of times reads each key.
- The return: the next evening the lights go out again, and each Approved payment is in the notebook. In your code, look for a force between the write and the OK.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store01_stage import STAGE, TB, BI, BN   # noqa: E402
from flat import seq                          # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "w-store-01"        # the measured runs of the lesson
MINE = Path(__file__).parent / "runs" / "store-01"  # the lab runs of this video
LESSON = json.loads((ROOT / "content/lessons/store-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")).replace("`", "")


def _read(p):
    return p.read_text() if p.exists() else ""


SRC = {
    "demo": (LAB / "demo/kotlin/sfz/store/l01/demo/FsyncDemo.kt").read_text(),
    "store": (LAB / "solution/kotlin/sfz/store/l01/LogStore.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l01/LogStoreTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n"
             + "\n".join(LESSON[k] for k in ("in_your_world", "mistake")) + "\n"
             + json.dumps(LESSON["worked"]) + "\n" + json.dumps(LESSON["compare"])
             + "\n" + json.dumps(LESSON["lab"])).replace("`", "").replace("\\n", "\n") + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + LESSON["sections"][0]["try"]["code"]["run"],
    "fsync": _read(RUN / "fsync.txt") + _read(RUN / "fsync-b.txt"),
    "wal": _read(RUN / "wal.txt"), "kill": _read(RUN / "kill.txt"),
    "stub": _read(MINE / "stub.txt"), "sol": _read(MINE / "sol.txt"), "xml": _read(MINE / "sol.xml"),
}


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


BASE = ["book", "anna", "till", "ben", "lamp"]
START = {"book": {"rows": 7, "fresh": False}, "lamp": {"on": True}, "watch": {"value": .3},
         "index": {"rows": ["auth:1 92", "auth:2 59", ""]}, "fresh": {"rows": 0, "fresh": False}}
HIDE = {BI: "hide", BN: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: two more customers behind Ben, for the group commit (no names: at most three named people)
things["q1"] = {"kind": "Person", "at": [-8, -11], "phone": None,
                "opts": {"role": "person", "shirt": "blue", "face": "right", "hold": "none", "skin": "light", "hair": "#c9a36b"}}
things["q2"] = {"kind": "Person", "at": [-12, -11], "phone": None,
                "opts": {"role": "person", "shirt": "plum", "face": "right", "hold": "none", "skin": "medium", "hair": "#3b2a20"}}

SEQ_PUT = seq(["Card reader", "Anna", "Page cache", "Drive"], [
    {"from": "Card reader", "to": "Anna", "label": "put auth:9001"},
    {"from": "Anna", "to": "Page cache", "label": "write"},
    {"from": "Anna", "to": "Drive", "label": "force"},
    {"from": "Drive", "to": "Anna", "label": "stored", "kind": "reply"},
    {"from": "Anna", "to": "Card reader", "label": "OK: Approved", "kind": "reply"},
    {"from": "Card reader", "to": "Anna", "label": "put auth:9002"},
    {"from": "Anna", "to": "Anna", "label": "lights out"},
    {"from": "Card reader", "to": "Anna", "label": "timeout: put auth:9002 again"},
], label="One put: write, force, then the OK; a put with no OK is sent again")

STORY = {
    "slug": "store-01", "lesson": "store-01", "section": 0,
    "title": "A notebook that keeps each Approved payment: a log-structured store",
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
        # ================= part 1: force before you reply
        {"part": 0, "title": "Approved, then the lights go out",
         "chips": ["A card payment, one line", "The reader shows Approved", "The line is gone next day"],
         "show": BASE, "set": START, "links": HIDE,
         "beats": [
             {"say": "It is the end of the day at your coffee shop. Anna writes each card payment on the next line of a notebook by the till.",
              "mark": ["book"], "notes": [["top", "one payment, one line", "sand"]]},
             {"say": "Ben pays by card. Anna writes his line, and the card reader shows Approved.",
              "mark": ["ben"], "move": [[TB, "req", 0], [TB, "back", 1200, "back"]],
              "notes": [["left", "Approved", "mint"]]},
             {"say": "Then the lights go out. The next morning, Ben's line is not in the notebook.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}, "book": {"rows": 6, "fresh": False}},
              "notes": [["top", "Approved, then the line vanished", "danger"]]},
             {"say": "Ben has a receipt that says Approved. The shop has no record of his money, and nobody saw an error.",
              "mark": ["book"], "set": {"lamp": {"on": True}, "book": {"rows": 6, "fresh": False}}},
             {"say": "In the code, the notebook is one file, each line is a record, and Anna is the store code. How can a written line vanish?",
              "mark": ["anna"], "set": {"book": {"rows": 6, "fresh": False}},
              "notes": [["top", "the notebook: one file", "sand"]]},
         ]},
        {"part": 0, "title": "A write lands in memory, not on the drive",
         "chips": ["`FileChannel.write`", "The bytes go to the page cache", "A power cut loses them"],
         "show": BASE, "set": START, "links": HIDE,
         "code": {"title": "FsyncDemo.kt", "lines": cut("demo",
             "for (i in 1..records) {",
             "  ch.write(ByteBuffer.wrap(record))",
             "  // lands in the OS page cache",
             "  if (forceEvery > 0 && i % forceEvery == 0)",
             "    ch.force(false)",
             "    // waits for the disk",
             "}")},
         "beats": [
             {"say": "The example is a small store for card payments. Each payment has a key, such as `auth:9001`, and a status, such as `CAPTURED`.",
              "voice": "The example is a small store for card payments. Each payment has a key, such as auth nine thousand one, and a status, such as captured.",
              "mark": ["book"], "notes": [["top", "auth:9001 CAPTURED", "plain"]]},
             {"say": "The store appends one record for each change to the end of one file. Then it replies OK to the card reader.",
              "mark": ["till"], "move": [[TB, "req", 0], [TB, "back", 1300, "back"]]},
             {"say": "`FileChannel.write` copies the bytes into the page cache. The page cache is the copy of file data that the kernel keeps in RAM.",
              "voice": "File channel write copies the bytes into the page cache. The page cache is the copy of file data that the kernel keeps in memory.",
              "mark": ["anna"], "line": [1, 2], "notes": [["right", "write: the page cache, RAM", "danger"]]},
             {"say": "The kernel writes that page to the drive later. If the power fails first, the payment is gone.",
              "mark": ["lamp"], "line": [1, 2], "set": {"lamp": {"on": False}}},
             {"say": "Only `force` waits for the drive. So what does `force` do, and what does it cost?",
              "voice": "Only force waits for the drive. So what does force do, and what does it cost?",
              "mark": ["book"], "line": [4, 5]},
         ]},
        {"part": 0, "title": "Force returns when the drive has the bytes",
         "chips": ["`force` before the OK", "`fdatasync` or `F_FULLFSYNC`", "Each force costs time"],
         "show": BASE + ["watch"], "set": START, "links": HIDE,
         "callout": ["warn", "Rule", "Call force before you reply OK."],
         "code": {"title": "Reply after force", "lines": cut("text",
             "fun capture(req: CaptureRequest): Response {",
             "  channel.write(Record.encode(req.key, ...",
             "  channel.force(false)",
             "  // fdatasync on Linux: wait for the drive",
             "  return Response.ok()",
             "  // now a crash cannot lose it",
             "}")},
         "beats": [
             {"say": "So Anna changes one thing. She waits until her line is on the drive, and then the reader shows Approved.",
              "mark": ["anna"], "line": [1, 2, 4]},
             {"say": "In the code, `FileChannel.force` returns when the drive reports the bytes stored.",
              "voice": "In the code, file channel force returns when the drive reports the bytes stored.",
              "mark": ["book"], "line": [2, 3]},
             {"say": "The OpenJDK source shows the system call. On Linux, `force(false)` calls `fdatasync`, and `force(true)` calls `fsync`.",
              "voice": "The open J D K source shows the system call. On Linux, force false calls F data sync, and force true calls F sync.",
              "mark": ["book"], "line": [2, 3]},
             {"say": "On macOS, `force` calls `fcntl` with `F_FULLFSYNC`. It also empties the write cache inside the drive.",
              "voice": "On Mac O S, force calls F control with F full F sync. It also empties the write cache inside the drive.",
              "mark": ["book"], "line": [2]},
             {"say": "A write is durable when `force` returns: a power cut can no longer lose it. The price is time.",
              "voice": "A write is durable when force returns: a power cut can no longer lose it. The price is time.",
              "mark": ["watch"], "line": [4, 5], "notes": [["right", "durable after force", "mint"]]},
         ]},
        {"part": 0, "title": "One force costs about four milliseconds",
         "chips": ["`FsyncDemo`: 1,000 records", "4,075 to 5,237 ms with force", "200 to 250 records a second"],
         "flat": {"code": {"title": "Output of FsyncDemo on the test Mac", "lines": cut("fsync",
             "write only              1,000 records in      6.4 ms",
             "force every record      1,000 records in   4074.8 ms",
             "force every 50          1,000 records in     81.1 ms",
             "---",
             "write only              1,000 records in      6.5 ms",
             "force every record      1,000 records in   4255.3 ms",
             "force every 50          1,000 records in     85.4 ms",
             "---",
             "write only              1,000 records in      6.0 ms",
             "force every record      1,000 records in   5237.1 ms",
             "force every 50          1,000 records in    113.3 ms",
             "force every 10          1,000 records in    419.0 ms",
             "force every 200         1,000 records in     25.2 ms")}},
         "beats": [
             {"say": "`FsyncDemo` appends 1,000 records of 100 bytes, three ways. The test Mac is an Apple M2 Max with JDK 25.",
              "voice": "Fsync demo appends one thousand records of one hundred bytes, three ways. The test Mac is an Apple M two Max with J D K twenty-five.",
              "line": []},
             {"say": "With no force, the 1,000 records took 6.0 to 6.5 ms in three runs.",
              "voice": "With no force, the one thousand records took six to six and a half milliseconds in three runs.",
              "line": [0, 4, 8]},
             {"say": "Make a guess: one force after each record. How long do the 1,000 records take now?",
              "voice": "Make a guess: one force after each record. How long do the one thousand records take now?",
              "line": []},
             {"say": "They took 4,075 to 5,237 ms. So one force took about 4 ms.",
              "voice": "They took four thousand seventy-five to five thousand two hundred thirty-seven milliseconds. So one force took about four milliseconds.",
              "line": [1, 5, 9]},
             {"say": "One thread that forces each record makes only about 200 to 250 records durable in a second.",
              "voice": "One thread that forces each record makes only about two hundred to two hundred fifty records durable in a second.",
              "line": [1, 5, 9]},
         ]},
        {"part": 0, "title": "One force for a group of lines",
         "chips": ["Group commit", "50 lines, 20 forces, 81 to 113 ms", "Each customer waits for the group"],
         "show": BASE + ["watch", "q1", "q2"], "set": dict(START, watch={"value": .9}), "links": HIDE,
         "code": {"title": "FsyncDemo.kt", "lines": cut("demo",
             "val batch = 50",
             "...",
             "  if (forceEvery > 0 && i % forceEvery == 0)",
             "    ch.force(false)",
             "...",
             "run(\"force every record\", 1)",
             "run(\"force every $batch\", batch)")},
         "beats": [
             {"say": "At the end of the day, a queue forms behind Ben. Each customer waits about four milliseconds for one force.",
              "mark": ["q2"], "notes": [["right", "a force after each line", "danger"]]},
             {"say": "So Anna writes the lines of several customers and forces one time. Then the reader shows Approved to each of them.",
              "mark": ["anna"], "set": {"watch": {"value": .1}}, "line": [2, 3],
              "move": [[TB, "req", 0], [TB, "req", 300], [TB, "req", 600], [TB, "back", 1600, "back"]],
              "notes": [["right", "one force for a group", "mint"]]},
             {"say": "One force makes each byte before it durable. In the code, this is group commit.",
              "mark": ["book"], "set": {"watch": {"value": .1}}, "line": [0, 6], "notes": [["top", "group commit", "sand"]]},
             {"say": "A batch of 50 needs 20 forces in place of 1,000. On the test Mac, it took 81 to 113 ms.",
              "voice": "A batch of fifty needs twenty forces in place of one thousand. On the test Mac, it took eighty-one to one hundred thirteen milliseconds.",
              "mark": ["watch"], "set": {"watch": {"value": .1}}, "line": [0, 6]},
             {"say": "A batch of 10 took 410 to 480 ms. A batch of 200 took 25 to 32 ms.",
              "voice": "A batch of ten took four hundred ten to four hundred eighty milliseconds. A batch of two hundred took twenty-five to thirty-two.",
              "mark": ["watch"], "set": {"watch": {"value": .1}}},
             {"say": "PostgreSQL does the same with its log. But how does Anna find one line again?",
              "voice": "Postgres does the same with its log. But how does Anna find one line again?",
              "mark": ["book"], "set": {"watch": {"value": .1}}},
         ]},
        # ================= part 2: append to a log, keep a map
        {"part": 1, "title": "A read from the top costs 40 MB",
         "chips": ["A scan for the last value", "40 MB for each lookup", "An overwrite tears the value"],
         "show": BASE, "set": dict(START, book={"rows": 12, "fresh": False}), "links": HIDE,
         "beats": [
             {"say": "The next day, support asks about the status of Ben's payment. Anna reads the notebook from the top, and keeps the last line of his card.",
              "mark": ["book"], "move": [[TB, "heavy", 0]]},
             {"say": "With a million records of about 40 bytes, each lookup reads 40 MB. And the file grows with each payment.",
              "voice": "With a million records of about forty bytes, each lookup reads forty megabytes. And the file grows with each payment.",
              "mark": ["book"], "move": [[TB, "heavy", 0]], "notes": [["top", "each lookup: 40 MB", "danger"]]},
             {"say": "A second plain fix gives each key a fixed spot, and writes the new status over the old one.",
              "mark": ["anna"]},
             {"say": "That fails when `CAPTURED`, with 8 bytes, replaces `PENDING`, with 7 bytes. The new word does not fit.",
              "voice": "That fails when captured, with eight bytes, replaces pending, with seven bytes. The new word does not fit.",
              "mark": ["book"], "notes": [["top", "8 bytes into 7", "danger"]]},
             {"say": "And a crash in the middle of an overwrite leaves half of each value. So Anna must never write over a line.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}},
         ]},
        {"part": 1, "title": "Each change on a new line, with an index",
         "chips": ["Bitcask: append, and a keydir", "A delete appends a tombstone", "The keydir is in RAM"],
         "show": BASE + ["index"], "set": dict(START, index={"rows": ["", "", ""]}), "links": {BN: "hide"},
         "code": {"title": "LogStore.kt", "lines": cut("store",
             "fun put(key: String, value: ByteArray) {",
             " val pos = append(Record.encode(key, value))",
             "  keydir[key] = Entry(pos + ...",
             "}",
             "fun delete(key: String) {",
             "  append(Record.encode(key, null))",
             "  keydir.remove(key)",
             "}")},
         "beats": [
             {"say": "So each change goes on a new line at the end. On a card at the back of the notebook, Anna notes the newest line of each card.",
              "mark": ["index"], "set": {"index": {"rows": ["auth:1 92", "auth:2 59", ""]}},
              "move": [[BI, "req", 0, "back"], [BI, "back", 1000]], "notes": [["right", "newest line of each key", "sand"]]},
             {"say": "This is the design of Bitcask, the storage engine that Basho wrote for the Riak database. The paper is from 2010.",
              "voice": "This is the design of Bitcask, the storage engine that Basho wrote for the Riak database. The paper is from twenty ten.",
              "mark": ["book"], "set": {"index": {"rows": ["auth:1 92", "auth:2 59", ""]}}},
             {"say": "One file takes all writes, and only at its end. A `put` appends a record with a header, the key and the value.",
              "voice": "One file takes all writes, and only at its end. A put appends a record with a header, the key and the value.",
              "mark": ["book"], "line": [0, 1, 3], "set": {"index": {"rows": ["auth:1 92", "auth:2 59", ""]}},
              "move": [[TB, "req", 0]]},
             {"say": "In the code, the index card is the keydir: a hash table in memory. It maps each key to the file, the offset and the size of its newest record.",
              "mark": ["index"], "line": [2], "set": {"index": {"rows": ["auth:1 92", "auth:2 59", ""]}},
              "notes": [["right", "the index: the keydir", "sand"]]},
             {"say": "A delete appends a tombstone, a record that marks the key as gone. Then the key leaves the keydir.",
              "mark": ["index"], "line": [4, 5, 6], "set": {"index": {"rows": ["auth:1 92", "", ""]}},
              "move": [[TB, "req", 0]]},
         ]},
        {"part": 1, "title": "One lookup in RAM, one read of the drive",
         "chips": ["`get`: keydir, then one read", "`auth:1` points at byte 92", "Dead bytes stay in the file"],
         "show": BASE + ["index"], "set": START, "links": {BN: "hide"},
         "code": {"title": "LogStore.kt, and the worked example", "lines": cut("store text",
             "fun get(key: String): ByteArray? {",
             "  val e = keydir[key] ?: return null",
             "  val buf = ByteBuffer.allocate(e.valueSize)",
             "  channel.readFully(buf, e.valuePos)",
             "}",
             "pos = 0    auth:1 -> value at 26, 7 bytes",
             "pos = 33   auth:2 -> value at 59, 7 bytes",
             "pos = 66   auth:1 -> value at 92, 8 bytes")},
         "beats": [
             {"say": "Look at the file of the lab after three puts. The key `auth:1` has two records, at byte 0 and at byte 66.",
              "voice": "Look at the file of the lab after three puts. The key auth one has two records, at byte zero and at byte sixty-six.",
              "mark": ["book"], "line": [5, 6, 7]},
             {"say": "The keydir points at the newer one, with its value at byte 92. Nothing points at byte 0: those are dead bytes.",
              "voice": "The keydir points at the newer one, with its value at byte ninety-two. Nothing points at byte zero: those are dead bytes.",
              "mark": ["index"], "line": [7], "notes": [["top", "byte 0: dead bytes", "danger"]]},
             {"say": "So a `get` looks the key up in the keydir, and reads the bytes at that offset. That is one read of the drive.",
              "voice": "So a get looks the key up in the keydir, and reads the bytes at that offset. That is one read of the drive.",
              "mark": ["index"], "line": [1, 2, 3], "move": [[BI, "req", 0, "back"], [BI, "back", 1000]]},
             {"say": "A key that is not in the keydir costs no read at all. The lab test `get does exactly one read, and a missing key does none` counts the reads.",
              "voice": "A key that is not in the keydir costs no read at all. A lab test counts the reads: fifty gets make fifty reads.",
              "mark": ["index"], "line": [1], "notes": [["right", "no key: no read", "mint"]]},
             {"say": "But the keydir lives in RAM, so a restart loses it. The store builds it again from the file, which is the truth.",
              "voice": "But the keydir lives in memory, so a restart loses it. The store builds it again from the file, which is the truth.",
              "mark": ["book"], "set": {"index": {"rows": ["", "", ""]}}},
         ]},
        {"part": 1, "title": "PostgreSQL also appends first, to its WAL",
         "chips": ["`pg_current_wal_lsn()`", "One INSERT: 128 bytes", "The log only grows"],
         "show": BASE + ["index"], "set": START, "links": {BN: "hide"},
         "code": {"title": "psql and pg_waldump, PostgreSQL 18.7", "lines": cut("box2 wal",
             "SELECT pg_current_wal_lsn() AS before \\gset",
             "INSERT INTO auth_log VALUES (2, ...",
             "  before   |   after   | bytes",
             " 0/236B4C8 | 0/236B548 |   128",
             "rmgr: Heap        len (rec/tot):     82/...",
             "rmgr: Transaction len (rec/tot):     34/...")},
         "beats": [
             {"say": "Your database does the same. PostgreSQL writes each change to its write-ahead log, the WAL, before the table pages.",
              "voice": "Your database does the same. Postgres writes each change to its write-ahead log, the W A L, before the table pages.",
              "mark": ["book"], "notes": [["top", "the notebook: the WAL", "sand"]]},
             {"say": "A position in the WAL is a byte offset, the LSN. A short psql script reads the LSN before and after one INSERT.",
              "voice": "A position in the W A L is a byte offset, the L S N. A short P S Q L script reads the L S N before and after one insert.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "On the test Mac, one INSERT appended 128 bytes. `pg_waldump` shows a Heap record of 82 bytes and a Transaction record of 34.",
              "voice": "On the test Mac, one insert appended one hundred twenty-eight bytes. P G W A L dump shows a heap record of eighty-two bytes and a transaction record of thirty-four.",
              "mark": ["book"], "line": [3, 4, 5], "set": {"book": {"rows": 9, "fresh": True}},
              "notes": [["top", "one INSERT: 128 bytes", "plain"]]},
             {"say": "The new LSN of each run starts at the old end: the log only grows. But what if the lights go out in the middle of a line?",
              "voice": "The new L S N of each run starts at the old end: the log only grows. But what if the lights go out in the middle of a line?",
              "mark": ["lamp"], "set": {"book": {"rows": 9, "fresh": True}}},
         ]},
        # ================= part 3: a torn tail and the checksum
        {"part": 2, "title": "Lights out in the middle of a line",
         "chips": ["A torn tail", "Only the last record can tear", "The keydir is empty at restart"],
         "show": BASE + ["index"], "set": START, "links": {BN: "hide"},
         "beats": [
             {"say": "Anna writes a line, and the lights go out in the middle of it. Half a line stays at the end of the notebook.",
              "mark": ["book"], "set": {"lamp": {"on": False}, "book": {"rows": 8, "fresh": True}},
              "move": [[TB, "req", 0]], "notes": [["top", "half of the last line", "danger"]]},
             {"say": "That last record, cut short by the crash, is a torn tail.",
              "mark": ["book"], "set": {"lamp": {"on": False}, "book": {"rows": 8, "fresh": True}},
              "notes": [["top", "a torn tail", "sand"]]},
             {"say": "Only the last record can tear. Each earlier put forced its record before it returned.",
              "mark": ["book"], "set": {"lamp": {"on": False}, "book": {"rows": 8, "fresh": True}}},
             {"say": "The lights come back. The index card is blank, because the keydir lived in RAM.",
              "voice": "The lights come back. The index card is blank, because the keydir lived in memory.",
              "mark": ["index"], "set": {"lamp": {"on": True}, "book": {"rows": 8, "fresh": True}, "index": {"rows": ["", "", ""]}},
              "notes": [["right", "the keydir is empty", "danger"]]},
             {"say": "So Anna reads the notebook from byte zero, line by line. Where do the good lines end?",
              "mark": ["anna"], "set": {"lamp": {"on": True}, "book": {"rows": 8, "fresh": True}, "index": {"rows": ["", "", ""]}},
              "move": [[BI, "heavy", 0]]},
         ]},
        {"part": 2, "title": "Three checks find the end of the log",
         "chips": ["Header, sizes, CRC-32C", "Stop at the first bad record", "A torn size can say 2 GB"],
         "flat": {"code": {"title": "LogStore.kt: recover", "lines": cut("store",
             "while (true) {",
             "  // 1. is there a whole header left?...",
             "  if (size - pos < Record.HEADER_SIZE) break",
             "  val ksz = header.getInt(Record.KEY_SIZE_AT)",
             "  val vsz = header.getInt(Record.VALUE_SIZE_AT)",
             "  // 2. never trust sizes from a torn header...",
             "  if (ksz < 0 || vsz < Record.TOMBSTONE) break",
             "  if (pos + len > size) break",
             "  // 3. read the whole record and check the CRC...",
             "  if (Record.crc(rec.array(), Record.TSTAMP_AT,...",
             "    ...rec.capacity() - Record.TSTAMP_AT) != crc) break",
             "  pos += len",
             "}")}},
         "beats": [
             {"say": "The recovery scan of the code makes three checks. First, if fewer than 20 bytes are left, the header is torn, so stop.",
              "voice": "The recovery scan of the code makes three checks. First, if fewer than twenty bytes are left, the header is torn, so stop.",
              "line": [1, 2]},
             {"say": "The second check: is a size in the header negative, or longer than the rest of the file? Stop.",
              "line": [3, 4, 5, 6, 7]},
             {"say": "A torn header can hold any bytes. A key size of 2,147,483,647 makes a scan with no checks try to read 2 GB.",
              "voice": "A torn header can hold any bytes. A key size of about two point one billion makes a scan with no checks try to read two gigabytes.",
              "line": [5, 6]},
             {"say": "The third check: does the CRC-32C of the record match the stored one? The CRC is a 32-bit checksum of each byte after the CRC field.",
              "voice": "The third check: does the C R C thirty-two C of the record match the stored one? The C R C is a thirty-two bit checksum of each byte after the C R C field.",
              "line": [8, 9, 10]},
             {"say": "Bytes can be present and wrong. A value with one changed byte has sizes that fit, and only the checksum sees it.",
              "line": [9, 10]},
         ]},
        {"part": 2, "title": "Cut the notebook, or the next line is lost",
         "chips": ["`truncate` at the last good record", "The file ends at byte 100", "No cut: the next put is lost"],
         "show": BASE + ["index"], "set": dict(START, book={"rows": 8, "fresh": True}), "links": {BN: "hide"},
         "code": {"title": "LogStore.kt: the end of recover", "lines": cut("store",
             "// 5. cut off the torn tail...",
             "if (pos < size) {",
             "  channel.truncate(pos)",
             "  channel.force(true)",
             "}",
             "end = pos")},
         "beats": [
             {"say": "In the worked example, the file has 113 bytes. Three records pass the checks and end at byte 100.",
              "voice": "In the worked example, the file has one hundred thirteen bytes. Three records pass the checks and end at byte one hundred.",
              "mark": ["book"], "set": {"index": {"rows": ["auth:1 92", "auth:2 59", ""]}},
              "move": [[BI, "req", 0, "back"]], "notes": [["right", "keydir built again", "mint"]]},
             {"say": "At byte 100, only 13 bytes are left. The first check fails, and the scan stops.",
              "voice": "At byte one hundred, only thirteen bytes are left. The first check fails, and the scan stops.",
              "mark": ["book"]},
             {"say": "Now Anna crosses out the half line. In the code, the store truncates the file to the end of the last good record.",
              "mark": ["book"], "line": [1, 2, 3], "set": {"book": {"rows": 7, "fresh": False}},
              "notes": [["top", "cut at byte 100", "mint"]]},
             {"say": "Do not skip this step. Without it, the next put lands after the garbage.",
              "mark": ["anna"], "line": [0], "set": {"book": {"rows": 7, "fresh": False}}},
             {"say": "Then the next restart stops at the garbage again, and loses that put. A lab test checks this case.",
              "mark": ["book"], "line": [0], "set": {"book": {"rows": 7, "fresh": False}},
              "notes": [["top", "no cut: a lost put", "danger"]]},
         ]},
        {"part": 2, "title": "A put with no OK comes back",
         "chips": ["write, force, then OK", "A dropped record had no OK", "Resend with the same key"],
         "flat": {"svg": SEQ_PUT},
         "beats": [
             {"say": "Is the dropped line a loss? Look at the order of one put.",
              "n": 1, "hi": ["m0"]},
             {"say": "The card reader sends a put. Anna writes the record to the page cache, and then forces it to the drive.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Only after the drive reports the bytes stored does the reader get its OK.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Now a second put arrives, and the lights go out before the force. The reader gets no OK.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The reader gets a timeout. It sends the payment again with the same idempotency key, the number that marks this one payment.",
              "n": 8, "hi": ["m7"]},
             {"say": "So a crash can lose a payment that the reader saw fail. It never loses one that the reader saw succeed.",
              "n": 8, "hi": ["m4", "m7"]},
         ]},
        {"part": 2, "title": "PostgreSQL stops at a record of length zero",
         "chips": ["`SIGKILL` the server", "1004 rows before and after", "`invalid record length` is no error"],
         "show": BASE, "set": START, "links": HIDE,
         "code": {"title": "terminal, in labs/", "lines": cut("box3 kill",
             "...kill -s SIGKILL db",
             "LOG:  redo starts at 0/221DD20",
             "LOG:  invalid record length at 0/2382E50:...",
             "...expected at least 24, got 0",
             "LOG:  redo done at 0/2382E28 ...",
             " count",
             "-------",
             "  1004")},
         "beats": [
             {"say": "PostgreSQL finds the end of its WAL in the same way. In the PostgreSQL 18 docs, each WAL record has a CRC-32C, checked in recovery.",
              "voice": "Postgres finds the end of its W A L in the same way. In the Postgres eighteen docs, each W A L record has a C R C thirty-two C, checked in recovery.",
              "mark": ["book"]},
             {"say": "On the test Mac, a script added 1,000 rows, and the table held 1004. Then a `SIGKILL` stopped the server, as a power cut does.",
              "voice": "On the test Mac, a script added one thousand rows, and the table held one thousand four. Then a kill signal stopped the server, as a power cut does.",
              "mark": ["lamp"], "line": [0], "set": {"lamp": {"on": False}}},
             {"say": "At the next start, redo began: the replay of the log.",
              "mark": ["book"], "line": [1], "set": {"lamp": {"on": True}}, "move": [[TB, "heavy", 0]]},
             {"say": "The scan stopped at a record of length zero: `invalid record length`. That is not an error: the scan reached bytes that are not a whole record.",
              "voice": "The scan stopped at a record of length zero: invalid record length. That is not an error: the scan reached bytes that are not a whole record.",
              "mark": ["book"], "line": [2, 3, 4], "set": {"lamp": {"on": True}}},
             {"say": "After the restart, the count was 1004 again: each committed row survived. But the file only grows.",
              "voice": "After the restart, the count was one thousand four again: each committed row survived. But the file only grows.",
              "mark": ["book"], "line": [5, 6, 7], "set": {"lamp": {"on": True}}, "notes": [["top", "1004 before, 1004 after", "mint"]]},
         ]},
        # ================= part 4: merge away the dead records
        {"part": 3, "title": "Dead lines fill the notebook",
         "chips": ["10 balances, 100 changes each", "35,920 bytes for 370 live", "Move in place: a crash destroys"],
         "show": BASE, "set": dict(START, book={"rows": 12, "fresh": False}), "links": HIDE,
         "code": {"title": "LogStoreTest.kt: the merge test", "lines": cut("test",
             "for (round in 1..100)",
             "  for (k in 0 until 10)",
             "    db.put(\"card:$k\", v(\"balance-$round\"))",
             "val before = Files.size(file)",
             "db.merge()",
             "val live = (0 until 10).sumOf {...",
             "assertThat(Files.size(file))...",
             "  .isEqualTo(live)")},
         "beats": [
             {"say": "Each update leaves one more dead line. The merge test of the lab updates 10 card balances 100 times each.",
              "voice": "Each update leaves one more dead line. The merge test of the lab updates ten card balances one hundred times each.",
              "mark": ["book"], "line": [0, 1, 2]},
             {"say": "That gives 1,000 records and a file of 35,920 bytes. Only 370 bytes are live data.",
              "voice": "That gives one thousand records and a file of thirty-five thousand nine hundred twenty bytes. Only three hundred seventy bytes are live data.",
              "mark": ["book"], "line": [3, 5], "notes": [["top", "35,920 bytes, 370 live", "danger"]]},
             {"say": "File size divided by live data is the space amplification. Here it is about 97.",
              "voice": "File size divided by live data is the space amplification. Here it is about ninety-seven.",
              "mark": ["book"], "notes": [["top", "space amplification: about 97", "danger"]]},
             {"say": "A first idea: Anna moves the live lines down over the dead ones, inside the same notebook.",
              "mark": ["anna"]},
             {"say": "The lights go out in the middle, and each line that she did not move yet is gone. What else can Anna do?",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "notes": [["top", "a move in place fails", "danger"]]},
         ]},
        {"part": 3, "title": "A new notebook, then one rename",
         "chips": ["`data.log.merge`, force, rename", "370 bytes after the merge", "The old file is safe until the end"],
         "show": BASE + ["index", "fresh"], "set": dict(START, book={"rows": 12, "fresh": False}, index={"rows": ["card:0", "card:1", "card:2"]}),
         "callout": ["insight", "Rule", "Change nothing in the old file until the new file is complete."],
         "code": {"title": "LogStore.kt: merge", "lines": cut("store",
             "val tmp = path.resolveSibling(...",
             "for ((key, e) in keydir) {",
             "  out.writeFully(rec, pos)",
             "}",
             "out.force(true)",
             "Files.move(tmp, path, ATOMIC_MOVE,...",
             "channel = channels.open(path)",
             "keydir.putAll(fresh)")},
         "beats": [
             {"say": "Anna takes a new notebook. She reads the index card, and copies the newest line of each card into it.",
              "mark": ["fresh"], "line": [0, 1, 2, 3], "set": {"fresh": {"rows": 3, "fresh": True}},
              "move": [[BN, "heavy", 0]], "notes": [["left", "one line for each key", "mint"]]},
             {"say": "In the code, the store writes the newest value of each key to `data.log.merge`. Then it forces the new file.",
              "voice": "In the code, the store writes the newest value of each key to data dot log dot merge. Then it forces the new file.",
              "mark": ["fresh"], "line": [0, 1, 2, 4], "set": {"fresh": {"rows": 3, "fresh": True}}},
             {"say": "Next, it renames the new file over `data.log` with `ATOMIC_MOVE`. After a crash, you find the old file or the new file, never half of each.",
              "voice": "Next, it renames the new file over data dot log with atomic move. After a crash, you find the old file or the new file, never half of each.",
              "mark": ["fresh"], "line": [5], "set": {"fresh": {"rows": 3, "fresh": True}}},
             {"say": "Last, it opens the new file and sets the keydir to the new offsets. The test asserts 370 bytes after the merge.",
              "voice": "Last, it opens the new file and sets the keydir to the new offsets. The test asserts three hundred seventy bytes after the merge.",
              "mark": ["index"], "line": [6, 7], "set": {"fresh": {"rows": 3, "fresh": True}}},
             {"say": "A tombstone goes away in the merge too, because no older record of its key is left.",
              "mark": ["fresh"], "set": {"fresh": {"rows": 3, "fresh": True}}},
         ]},
        {"part": 3, "title": "Real Bitcask merges closed files, at a cost",
         "chips": ["Closed files and hint files", "The merge writes values again", "A hash map has no order"],
         "show": BASE + ["index", "fresh"], "set": dict(START, fresh={"rows": 3, "fresh": False}, index={"rows": ["card:0", "card:1", "card:2"]}),
         "beats": [
             {"say": "Real Bitcask closes the active file at a size limit, and starts a new one. A closed file never changes again.",
              "mark": ["fresh"]},
             {"say": "The merge reads only closed files. Next to each new data file, it writes a hint file with the position and size of each value.",
              "mark": ["index"]},
             {"say": "So a restart builds the keydir from the hint files, without a read of each value.",
              "mark": ["index"], "move": [[BI, "heavy", 0]]},
             {"say": "A merge writes each live value again. Bytes that the drive writes, divided by bytes that the program asked to write, is the write amplification.",
              "mark": ["fresh"], "move": [[BN, "heavy", 0]], "notes": [["left", "write amplification", "danger"]]},
             {"say": "Merge often, and the file stays small, but the drive writes more. Merge seldom, and you get the opposite.",
              "mark": ["book"]},
             {"say": "And the keydir keeps each key in RAM, with no order. So a query for the payments of one card between nine and ten o'clock reads each key.",
              "voice": "And the keydir keeps each key in memory, with no order. So a query for the payments of one card between nine and ten o'clock reads each key.",
              "mark": ["index"], "notes": [["right", "no order: ranges read all", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["JDK 21 and Gradle", "12 tests fail, then pass", "Force is the last call of put"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text demo fsync stub sol xml",
             "cd labs",
             "./gradlew :internals:demo -Pmain=sfz.store.l01...",
             "force every record      1,000 records in   4074.8 ms",
             "./gradlew :internals:test --tests 'sfz.store.l01.*'",
             "12 tests completed, 12 failed",
             "labs/internals/src/main/kotlin/sfz/store/l01/LogStore.kt",
             "...put, delete and get from their KDoc: append, force,...",
             "...recover with the three checks of the worked example,...",
             "Write merge. Run the tests until all 12 pass.",
             "./gradlew :internals:test --tests 'sfz.store.l01.*'",
             "tests=\"12\" skipped=\"0\" failures=\"0\" errors=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run `FsyncDemo` with the demo task of Gradle, and guess the second line first.",
              "voice": "Now do it on your own computer. From the labs folder, run fsync demo with the demo task of Gradle, and guess the second line first.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests. On the test Mac, all 12 failed at first, because `recover` is still a to-do.",
              "voice": "Then run the lab tests. On the test Mac, all twelve failed at first, because recover is still a to-do.",
              "line": [3, 4]},
             {"say": "In `LogStore.kt`, write `put`, `delete` and `get`: append, force, then update the keydir.",
              "voice": "In log store dot K T, write put, delete and get: append, force, then update the keydir.",
              "line": [5, 6]},
             {"say": "Then write `recover` with the three checks and the cut, and write `merge`.",
              "voice": "Then write recover with the three checks and the cut, and write merge.",
              "line": [7, 8]},
             {"say": "Run the tests again. With the reference answer, all 12 tests passed, with no failure.",
              "voice": "Run the tests again. With the reference answer, all twelve tests passed, with no failure.",
              "line": [9, 10]},
         ]},
        {"part": 3, "title": "Back at the counter, no Approved payment is lost",
         "chips": ["`force` between write and OK", "One force for a group", "`synchronous_commit = off`"],
         "show": BASE + ["index"], "set": START, "links": {BN: "hide"},
         "code": {"title": "Your code: the reply", "lines": cut("text",
             "channel.write(Record.encode(req.key, ...",
             "channel.force(false)",
             "return Response.ok()",
             "synchronous_commit = off")},
         "beats": [
             {"say": "The next evening, the lights go out again. Each payment that the reader showed as Approved is in the notebook.",
              "mark": ["book"], "set": {"lamp": {"on": False}}, "move": [[TB, "req", 0], [TB, "back", 1300, "back"]],
              "notes": [["top", "each Approved line is there", "mint"]]},
             {"say": "Anna forces before each OK, one time for a group. The index card points at the newest lines, and Anna cuts a half line at restart.",
              "mark": ["anna"], "set": {"lamp": {"on": True}}},
             {"say": "You meet this each time code writes a file and then says OK. Think of an outbox, a local queue or an audit log.",
              "mark": ["till"]},
             {"say": "In your code, look for the `force`, or the `fsync`, between the write and the reply.",
              "voice": "In your code, look for the force, or the F sync, between the write and the reply.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "a force before your OK?", "sand"]]},
             {"say": "In PostgreSQL, `synchronous_commit = off` replies before the WAL is forced, on purpose. Know where your code makes that choice.",
              "voice": "In Postgres, synchronous commit off replies before the W A L is forced, on purpose. Know where your code makes that choice.",
              "mark": ["book"], "line": [3]},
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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "evening", "pending"}:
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
                elif "flat" not in st and k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
