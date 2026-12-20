#!/usr/bin/env python3
"""The story video of msg-02, "The log: Kafka's one big idea": writes content/story/msg-02.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/msg02_stage.py): the same coffee shop notebook, the same people and the
same objects, and it plays alone.

The plan:
- The place: the notebook by the till of your coffee shop. Each sale goes on the next empty line, and nobody rubs a line out.
- The people: Anna at the till writes each payment (the producer). Ben, the accountant (the group ledger), and Nina, the manager (the group fraud-check), read the notebook, each with a bookmark.
- The stake: the shop used to clip slips to a rail and throw each slip away after the ack. A new program got no old payments, nobody could read a day again after a bug fix, and two readers of one rail booked one account out of order.
- Steps 1 to 3 (part 1): the notebook and its four rules; forty readers share one copy, a new reader starts at line 0, a replay moves one number back; the Kafka names: record, broker, producer, consumer, topic, partition.
- Steps 4 to 6 (part 2): five payments get offsets 0 to 4, and a second read prints the same five; the broker gives the offset (send, get, md.offset); the three rules of an offset, the refund as a new record, the end offset 5; MiniLog.append.
- Steps 7 to 10 (part 3): the whole state of a reader is one number (LogReader.poll); a bookmark in the pocket is lost, so the group commits to the bookmark book __consumer_offsets, the next line and not the last one done (a sequence diagram); assign and seek with no group; the demo read 50 to 54 twice.
- Steps 11 and 12 (part 4): two groups, two lags: 3 and 0, then 4 and 1, and fraud-check starts again at 2; four results; only retention deletes, after 7 days by default; keep full card numbers out.
- Steps 13 to 15 (part 5): appends at the end: 419,463 to 634,518 records a second, reads 1,185,275 to 1,761,218; the reasons of the design docs (sequential writes, the page cache, batches, sendfile); the file of 298 bytes with two batches, and the commits in __consumer_offsets.
- Step 16: how to do it on your own computer. Step 17: the return.
- The first fix that fails: a bookmark in the pocket (lost at a restart), or a bookmark on the last line done (one off, and each restart repeats a line).
- The turn: each line keeps its number for good, each reader keeps one number, the next line, and saves it in a second small book at the broker. A read changes nothing, so two bookmarks never touch.
- The real thing: the console producer and consumer output, producer.send with md.offset, MiniLog and LogReader of the lab, assign and seek, the output of ReadFromOffsetDemo, kafka-consumer-groups.sh, the perf test and kafka-dump-log.sh, in code panels.
- The cost or the limit: a crash repeats each line after the last commit (at-least-once, so use an idempotency key); order exists only inside one partition; each record stays for the full retention on each copy, so keep secrets out; a reader far behind reads from disk and can push recent data out of the cache.
- The return: the next morning a new reader starts at line 0 and reads the whole week. In your code, look at the LAG of each group and the retention.ms of each topic.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg02_stage import STAGE, lines, AB, BB, BN, BO   # noqa: E402
from flat import seq                                  # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-02"   # the output of the boxes, the demo, the perf test and the lab on the test Mac
LESSON = json.loads((ROOT / "content/lessons/msg-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "log": (LAB / "solution/kotlin/sfz/msg/l02/MiniLog.kt").read_text(),
    "reader": (LAB / "solution/java/sfz/msg/l02/OffsetReader.java").read_text(),
    "demo": (LAB / "demo/java/sfz/msg/l02/demo/ReadFromOffsetDemo.java").read_text(),
    "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + "\n".join(LESSON["sections"][1]["try"]["steps"]),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def _flat(s):
    return re.sub(r"\s+", " ", s.replace("|", " "))   # a table row of the lesson may lose its bars


def cut(where, *lines_):
    """A panel: each line is cut from one of the sources `where`. Runs of spaces count as one space (the column
    padding of an output), and " ... " in a line joins two pieces of the same source line."""
    keys = where.split()
    srclines = [_flat(l) for k in keys for l in SRC.get(k, "").splitlines()]
    for l in lines_:
        core = l.strip()
        core = core[2:] if core.startswith("# ") else core
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        parts = [_flat(p.strip()) for p in core.split(" ... ") if p.strip()]
        if parts and not any(all(p in sl for p in parts) for sl in srclines):
            if not (len(parts) == 1 and any(parts[0] in _flat(SRC.get(k, "")) for k in keys)):
                raise SystemExit(f"not in {where}: {l!r}")
    return list(lines_)


ALL = ["book", "anna", "offs", "ben", "nina", "bmB", "bmN"]
FIVE = {"book": lines(5), "bmB": {"text": "0"}, "bmN": {"text": "0"}, "offs": {"rows": 2, "fresh": False}}
LAGS = {"book": lines(5), "bmB": {"text": "5"}, "bmN": {"text": "2"}, "offs": {"rows": 3, "fresh": False}}
SIX = {"book": lines(5, six=True), "bmB": {"text": "5"}, "bmN": {"text": "2"}, "offs": {"rows": 3, "fresh": False}}

SEQ_COMMIT = seq(["Ben", "Notebook", "Bookmark book"], [
    {"from": "Ben", "to": "Notebook", "label": "poll from 0"},
    {"from": "Notebook", "to": "Ben", "label": "offsets 0 to 4", "kind": "reply"},
    {"from": "Ben", "to": "Bookmark book", "label": "commit 5"},
    {"from": "Ben", "to": "Ben", "label": "crash"},
    {"from": "Ben", "to": "Bookmark book", "label": "committed offset?"},
    {"from": "Bookmark book", "to": "Ben", "label": "5", "kind": "reply"},
    {"from": "Ben", "to": "Notebook", "label": "poll from 5"},
], label="A consumer group commits the next offset, 5, so a restart goes on at offset 5")

STORY = {
    "slug": "msg-02", "lesson": "msg-02", "section": 0,
    "title": "One notebook, one bookmark for each reader: the log",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": json.loads(json.dumps(STAGE["things"])),
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a log and a bookmark for each reader
        {"part": 0, "title": "The rail threw each slip away after the ack",
         "chips": ["A queue deletes after the ack", "No old payments, no replay", "Two readers break the order"],
         "show": ALL, "set": {"book": lines(0), "bmB": {"text": "0"}, "bmN": {"text": "0"}}, "links": {BO: "hide"},
         "code": {"title": "What a queue cost the shop", "lines": cut("text",
             "A new program got no old payments.",
             "Nobody was able to read a day again",
             "after a bug fix.",
             "And two consumers on one queue booked",
             "the payments of one account out of order.")},
         "beats": [
             {"say": "This is your coffee shop. Anna takes each card payment at the till.",
              "mark": ["anna"]},
             {"say": "Ben, the accountant, books the payments in the ledger. Nina, the manager, runs the fraud check.",
              "mark": ["ben", "nina"], "notes": [["left", "Ben: the ledger", "sand"], ["right", "Nina: the fraud check", "sand"]]},
             {"say": "The shop used to clip each payment slip to a rail. After the ack, the rail threw the slip away.",
              "mark": ["book"], "notes": [["top", "a queue forgets each slip", "danger"]]},
             {"say": "So a new program got no old payments. Nobody was able to read a day again after a bug fix.",
              "mark": ["nina"], "line": [0, 1, 2]},
             {"say": "And two readers on one rail booked the payments of one account out of order. What keeps the payments, and still shares them?",
              "mark": ["ben"], "line": [3, 4]},
         ]},
        {"part": 0, "title": "A notebook keeps every line, and readers keep bookmarks",
         "chips": ["A list that only grows", "A read changes nothing", "A replay moves one number back"],
         "show": ALL, "set": {"book": lines(3), "bmB": {"text": "3"}, "bmN": {"text": "2"}}, "links": {BO: "hide"},
         "code": {"title": "A log makes the other choice", "lines": cut("text",
             "1. The producer adds each payment",
             "   at the end of a list that only grows.",
             "2. Each payment gets a number:",
             "   its place in the list, from 0.",
             "3. Each reader keeps one number: the place",
             "   of the next payment that it wants.",
             "4. A read changes nothing in the list.")},
         "beats": [
             {"say": "So Anna writes each sale on the next empty line of a notebook by the till. Nobody rubs a line out.",
              "mark": ["anna"], "line": [0, 1], "move": [[AB, "write", 0]], "set": {"book": lines(3, new=2)},
              "notes": [["top", "nobody rubs a line out", "sand"]]},
             {"say": "Each line has a number, from 0. In the code, the notebook is a log.",
              "voice": "Each line has a number, from zero. In the code, the notebook is a log.",
              "mark": ["book"], "line": [2, 3], "notes": [["top", "the notebook is a log", "sand"]]},
             {"say": "Each reader keeps one bookmark: the number of the next line that the reader wants.",
              "mark": ["bmB", "bmN"], "line": [4, 5]},
             {"say": "A read changes nothing. So forty programs can read one copy, each at its own speed.",
              "mark": ["book"], "line": [6], "move": [[BB, "req", 0], [BN, "req", 400]]},
             {"say": "A new program starts at line 0. A replay moves one number back.",
              "voice": "A new program starts at line zero. A replay moves one number back.",
              "mark": ["bmB"], "set": {"bmB": {"text": "0"}}, "notes": [["top", "a replay: one number back", "mint"]]},
         ]},
        {"part": 0, "title": "In Kafka, the notebook is a partition",
         "chips": ["A topic `payments`, one partition", "A record: key, value, timestamp", "Many partitions: many logs"],
         "show": ALL, "set": {"book": lines(3), "bmB": {"text": "3"}, "bmN": {"text": "2"}}, "links": {BO: "hide"},
         "code": {"title": "The Kafka names", "lines": cut("text",
             "A record is one message.",
             "A broker is the Kafka server",
             "that keeps logs on its disk.",
             "A producer adds records,",
             "and a consumer reads them.",
             "A topic is the name, such as payments.",
             "Kafka keeps each topic as one or more",
             "partitions, and each partition is one log.")},
         "beats": [
             {"say": "Kafka has its own names. A record is one message, and a line of the notebook is one record.",
              "mark": ["book"], "line": [0]},
             {"say": "A record has a key, here the account, and a value, the payment. It also has a timestamp and optional headers.",
              "mark": ["book"], "line": [0]},
             {"say": "A broker is the Kafka server that keeps the logs on its disk.",
              "mark": ["book"], "line": [1, 2]},
             {"say": "Anna is the producer, and Ben and Nina are consumers.",
              "mark": ["anna"], "line": [3, 4], "notes": [["top", "Anna: the producer", "sand"]]},
             {"say": "A topic is a name, such as `payments`. Kafka keeps each topic as one or more partitions, and each partition is one log.",
              "voice": "A topic is a name, such as payments. Kafka keeps each topic as one or more partitions, and each partition is one log.",
              "mark": ["book"], "line": [5, 6, 7], "notes": [["top", "one partition: one log", "plain"]]},
         ]},
        # ================= part 2: each record gets a fixed offset
        {"part": 1, "title": "Five payments get the numbers 0 to 4",
         "chips": ["The console producer and consumer", "Offsets 0 to 4", "A read deletes nothing"],
         "show": ALL, "set": FIVE, "links": {BO: "hide"},
         "code": {"title": "Output of the console consumer", "lines": cut("box2",
             "Created topic payments.",
             "Offset:0  acct-17  auth 40.00 EUR",
             "Offset:1  acct-42  auth 12.50 EUR",
             "Offset:2  acct-17  capture 40.00 EUR",
             "Offset:3  acct-99  auth 300.00 EUR",
             "Offset:4  acct-42  refund 12.50 EUR",
             "Processed a total of 5 messages")},
         "beats": [
             {"say": "On the test Mac, a box made the topic `payments` with one partition. Then Anna wrote five payments with keys.",
              "voice": "On the test Mac, a box made the topic payments with one partition. Then Anna wrote five payments with keys.",
              "mark": ["anna"], "line": [0], "move": [[AB, "write", 0], [AB, "write", 300], [AB, "write", 600]],
              "set": {"book": lines(5, new=4)}},
             {"say": "The console consumer printed them with the numbers 0 to 4. In Kafka, that number is the offset.",
              "voice": "The console consumer printed them with the numbers zero to four. In Kafka, that number is the offset.",
              "mark": ["book"], "line": [1, 2, 3, 4, 5], "move": [[BB, "req", 0]],
              "notes": [["top", "offsets 0 to 4", "plain"]]},
             {"say": "Line 2 is the capture of `acct-17`.",
              "voice": "Line two is the capture of account one seven.",
              "mark": ["book"], "line": [3]},
             {"say": "Make a guess: what does a second run of the consumer print?",
              "mark": ["ben"]},
             {"say": "It printed the same five lines. The first read removed nothing.",
              "mark": ["book"], "line": [1, 2, 3, 4, 5, 6], "move": [[BB, "req", 0]],
              "notes": [["left", "the same five lines", "mint"]]},
         ]},
        {"part": 1, "title": "Anna never picks the number; the broker does",
         "chips": ["`send(...).get()`, then `md.offset()`", "The reply of the broker", "No `get()`: no offset yet"],
         "show": ALL, "set": FIVE, "links": {BO: "hide"},
         "code": {"title": "The producer (Kotlin)", "lines": cut("text",
             "val md = producer.send(",
             "  ProducerRecord(\"payments\", \"acct-17\",",
             "    \"auth 40.00 EUR\")).get()",
             "println(md.offset())",
             "// the broker chose this number")},
         "beats": [
             {"say": "Anna writes the line, and the shop gives Anna its number. In the code, the broker gives the offset.",
              "mark": ["anna"], "move": [[AB, "write", 0], [AB, "back", 900, "back"]]},
             {"say": "The producer calls `send` with a record: the topic, the key and the value.",
              "voice": "The producer calls send with a record: the topic, the key and the value.",
              "mark": ["anna"], "line": [0, 1, 2]},
             {"say": "`send` returns a future at once. Then `get` waits for the reply of the broker.",
              "voice": "Send returns a future at once. Then get waits for the reply of the broker.",
              "mark": ["anna"], "line": [2]},
             {"say": "The reply is the record metadata, and its `offset` is the number that the broker chose.",
              "voice": "The reply is the record metadata, and its offset is the number that the broker chose.",
              "mark": ["book"], "line": [3, 4], "notes": [["left", "md.offset(): the broker", "plain"]]},
         ]},
        {"part": 1, "title": "An offset never changes and never comes back",
         "chips": ["`MiniLog.append` in the lab", "No insert, no edit, no reuse", "The end offset is 5"],
         "show": ALL, "set": FIVE, "links": {BO: "hide"},
         "code": {"title": "MiniLog.kt", "lines": cut("log",
             "val endOffset: Long",
             "  get() = records.size.toLong()",
             "fun append(key: String?, value: String) ...",
             "  val offset = endOffset",
             "  records += LogRecord(offset, key, value)",
             "  return offset",
             "}")},
         "beats": [
             {"say": "First rule: an offset never changes. Line 2 is the same capture for each reader.",
              "voice": "First rule: an offset never changes. Line two is the same capture for each reader.",
              "mark": ["book"], "set": {"book": lines(5, new=2)}},
             {"say": "Second rule: Kafka does not use an offset again in a partition. After old lines go, the next line still gets the next number.",
              "mark": ["book"]},
             {"say": "Third rule: nothing is inserted or edited. A correction is a new line, so the refund of `acct-42` is line 4.",
              "voice": "Third rule: nothing is inserted or edited. A correction is a new line, so the refund of account four two is line four.",
              "mark": ["book"], "set": {"book": lines(5, new=4)}, "notes": [["top", "a correction: a new line", "mint"]]},
             {"say": "The end offset is the number of the next empty line: 5 here. Each offset below it exists.",
              "voice": "The end offset is the number of the next empty line: five here. Each offset below it exists.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "In the lab log, `append` gives each record the end offset, and adds it only at the end.",
              "voice": "In the lab log, append gives each record the end offset, and adds it only at the end.",
              "mark": ["book"], "line": [2, 3, 4, 5]},
             {"say": "A database keeps the same kind of notebook: its write-ahead log. Readers that apply the same lines in order end in the same state.",
              "mark": ["book"]},
         ]},
        # ================= part 3: a reader keeps one number
        {"part": 2, "title": "A reader's whole state is one number",
         "chips": ["`LogReader.poll` in the lab", "The position: the next offset", "A pocket loses it at a restart"],
         "show": ALL, "set": FIVE, "links": {BO: "hide"},
         "code": {"title": "MiniLog.kt, LogReader", "lines": cut("log",
             "var position: Long = startAt",
             "fun poll(max: Int): List<LogRecord> {",
             "  val batch = log.read(position, max)",
             "  position += batch.size",
             "  return batch",
             "}")},
         "beats": [
             {"say": "Ben reads lines 0 to 4. What must Ben remember for the next read?",
              "voice": "Ben reads lines zero to four. What must Ben remember for the next read?",
              "mark": ["ben"], "move": [[BB, "req", 0]], "set": {"bmB": {"text": "5"}}},
             {"say": "Only one number: 5, the next line. In the code, that number is the position of the consumer.",
              "voice": "Only one number: five, the next line. In the code, that number is the position of the consumer.",
              "mark": ["bmB"], "set": {"bmB": {"text": "5"}}, "notes": [["left", "the position: next line 5", "sand"]]},
             {"say": "The rail kept a state for each slip. A notebook needs less, because its lines stay in a fixed order.",
              "mark": ["book"], "set": {"bmB": {"text": "5"}}},
             {"say": "In the lab, `poll` reads from the position and moves the position past the batch. That is the full state.",
              "voice": "In the lab, poll reads from the position and moves the position past the batch. That is the full state.",
              "mark": ["bmB"], "line": [0, 1, 2, 3, 4], "set": {"bmB": {"text": "5"}}},
             {"say": "But Ben keeps the bookmark in a pocket. What happens to it at a restart?",
              "mark": ["ben"], "set": {"bmB": {"text": "5"}}},
         ]},
        {"part": 2, "title": "The group saves the next line, not the last",
         "chips": ["A commit to `__consumer_offsets`", "The committed offset: the next record", "One off: a repeat or a skip"],
         "flat": {"svg": SEQ_COMMIT},
         "beats": [
             {"say": "A pocket loses the bookmark at a restart. So consumers form a consumer group with a name, such as `ledger`.",
              "voice": "A pocket loses the bookmark at a restart. So consumers form a consumer group with a name, such as ledger.",
              "hi": ["p:Ben"]},
             {"say": "Ben polls from 0 and gets offsets 0 to 4.",
              "voice": "Ben polls from zero and gets offsets zero to four.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then the group saves the bookmark in a small second book, `__consumer_offsets`. That save is a commit.",
              "voice": "Then the group saves the bookmark in a small second book, consumer offsets. That save is a commit.",
              "n": 3, "hi": ["m2", "p:Bookmark book"]},
             {"say": "After a crash, Ben asks for the committed offset, gets 5, and goes on at offset 5.",
              "voice": "After a crash, Ben asks for the committed offset, gets five, and goes on at offset five.",
              "n": 7, "hi": ["m3", "m4", "m5", "m6"]},
             {"say": "The committed offset must be the next record to read, not the last one done.",
              "n": 7, "hi": ["m2"]},
             {"say": "Save 4 in place of 5, and each restart reads line 4 again. One off the other way, and a restart skips a line.",
              "voice": "Save four in place of five, and each restart reads line four again. One off the other way, and a restart skips a line.",
              "n": 7, "hi": ["m5"]},
         ]},
        {"part": 2, "title": "With no group, a reader can seek anywhere",
         "chips": ["`assign`, `seek(tp, 50)`, `poll`", "No group, no commit", "A poll can return fewer records"],
         "show": ALL, "set": LAGS, "links": {BO: "hide"},
         "code": {"title": "OffsetReader.java", "lines": cut("reader",
             "consumer.assign(List.of(tp));",
             "consumer.seek(tp, from);",
             "long deadline = System.nanoTime() + ...",
             "while (out.size() < max ...",
             "    && System.nanoTime() < deadline) {",
             "  for (ConsumerRecord<String, String> r :",
             "      consumer.poll(Duration.ofMillis(200))",
             "    out.add(r);")},
         "beats": [
             {"say": "A reader does not need a group. Ben can open the notebook at any line.",
              "mark": ["ben"]},
             {"say": "In the code, `assign` takes the partition with no group. Then `seek` sets the position.",
              "voice": "In the code, assign takes the partition with no group. Then seek sets the position.",
              "mark": ["bmB"], "line": [0, 1], "set": {"bmB": {"text": "50"}}, "notes": [["left", "seek: no group", "plain"]]},
             {"say": "`poll` returns the records that arrived in the time that you gave it. That can be fewer than you want, or none.",
              "voice": "Poll returns the records that arrived in the time that you gave it. That can be fewer than you want, or none.",
              "mark": ["ben"], "line": [5, 6, 7], "set": {"bmB": {"text": "50"}}, "move": [[BB, "req", 0]]},
             {"say": "So the lab reader loops, and it stops with enough records or at a deadline. With no deadline, a read at the end never returns.",
              "mark": ["ben"], "line": [2, 3, 4], "set": {"bmB": {"text": "50"}}},
         ]},
        {"part": 2, "title": "A read from 50 gave the same five twice",
         "chips": ["`ReadFromOffsetDemo`", "100 records, then 100 more", "Old records keep their old time"],
         "flat": {"code": {"title": "Output of ReadFromOffsetDemo, two runs", "lines": cut("run_demo1 run_demo2",
             "appended 100 records at offsets 0..99",
             "reading from offset 50:",
             "  offset 50  key acct-1  value payment-50 sent at 17:21:19",
             "  offset 51  key acct-2  value payment-51 sent at 17:21:19",
             "  ...",
             "end offset of the partition: 100",
             "",
             "appended 100 records at offsets 100..199",
             "reading from offset 50:",
             "  offset 50  key acct-1  value payment-50 sent at 17:21:19",
             "  ...",
             "end offset of the partition: 200")}},
         "beats": [
             {"say": "The demo of the lesson adds 100 records, then reads five from offset 50.",
              "voice": "The demo of the lesson adds one hundred records, then reads five from offset fifty.",
              "line": [0, 1]},
             {"say": "On the test Mac, the first run wrote offsets 0 to 99 and read 50 to 54. The end offset was 100.",
              "voice": "On the test Mac, the first run wrote offsets zero to ninety-nine and read fifty to fifty-four. The end offset was one hundred.",
              "line": [2, 3, 5]},
             {"say": "Make a guess: a second run adds 100 more. What does its read from 50 print?",
              "voice": "Make a guess: a second run adds one hundred more. What does its read from fifty print?",
              "line": [7]},
             {"say": "The new records went to offsets 100 to 199. The read from 50 printed the same five records, with the time of the first run.",
              "voice": "The new records went to offsets one hundred to one hundred ninety-nine. The read from fifty printed the same five records, with the time of the first run.",
              "line": [7, 8, 9, 11]},
             {"say": "So does Nina move the bookmark of Ben?",
              "line": [9]},
         ]},
        # ================= part 4: a read deletes nothing
        {"part": 3, "title": "Two bookmarks, one notebook, two lags",
         "chips": ["`kafka-consumer-groups.sh --describe`", "Lags 3 and 0, then 4 and 1", "Lag grows with a slow group"],
         "show": ALL, "set": LAGS, "links": {BO: "hide"},
         "code": {"title": "Output of kafka-consumer-groups.sh", "lines": cut("run_box3 box4",
             "GROUP  ... CURRENT-OFFSET ... LAG",
             "fraud-check  payments  0  2  5  3",
             "ledger  payments  0  5  5  0",
             "# one more payment, then look again",
             "fraud-check  payments  0  2  6  4",
             "ledger  payments  0  5  6  1",
             "Offset:2  acct-17  capture 40.00 EUR",
             "Offset:5  acct-17  refund 40.00 EUR")},
         "beats": [
             {"say": "Ben and Nina are two groups, `ledger` and `fraud-check`. Each group has its own committed offset.",
              "voice": "Ben and Nina are two groups, ledger and fraud check. Each group has its own committed offset.",
              "mark": ["bmB", "bmN"], "line": [0]},
             {"say": "On the test Mac, the ledger read five records and the fraud check read two. Their lags were 0 and 3.",
              "voice": "On the test Mac, the ledger read five records and the fraud check read two. Their lags were zero and three.",
              "mark": ["bmB", "bmN"], "line": [1, 2],
              "notes": [["left", "ledger: lag 0", "plain"], ["right", "fraud-check: lag 3", "plain"]]},
             {"say": "Lag is the end offset minus the committed offset. Make a guess: what are the lags after one more payment?",
              "mark": ["book"], "line": [0]},
             {"say": "The end offset was 6, and the lags were 1 and 4.",
              "voice": "The end offset was six, and the lags were one and four.",
              "mark": ["book"], "line": [3, 4, 5], "set": SIX, "move": [[AB, "write", 0]],
              "notes": [["left", "ledger: lag 1", "plain"], ["right", "fraud-check: lag 4", "plain"]]},
             {"say": "Then Nina read again with no start setting. Nina started at the committed offset, 2.",
              "voice": "Then Nina read again with no start setting. Nina started at the committed offset, two.",
              "mark": ["nina"], "line": [6, 7], "set": SIX, "move": [[BO, "msg", 0, "back"], [BN, "req", 700]],
              "notes": [["right", "back at offset 2", "mint"]]},
         ]},
        {"part": 3, "title": "Only retention removes lines, and it ignores readers",
         "chips": ["`retention.ms=604800000`: 7 days", "A replay is a new group", "Secrets stay for days"],
         "show": ALL, "set": SIX, "links": {BO: "hide"},
         "code": {"title": "kafka-configs.sh, a topic with no settings", "lines": cut("run_configs",
             "retention.bytes=-1",
             "retention.ms=604800000",
             "log.retention.hours=168")},
         "beats": [
             {"say": "A slow group does not slow Anna or the other group. It only gets more lag.",
              "mark": ["nina"]},
             {"say": "A crash repeats each line after the last commit. That is at-least-once delivery, so a payment reader needs an idempotency key.",
              "mark": ["ben"], "notes": [["left", "at-least-once: use a key", "danger"]]},
             {"say": "A replay is cheap: a new group starts at the oldest line that is still kept. And order exists only inside one partition.",
              "mark": ["book"]},
             {"say": "Only retention removes lines, by age or by size. On the test Mac, a topic with no settings kept records for 7 days, with no size limit.",
              "voice": "Only retention removes lines, by age or by size. On the test Mac, a topic with no settings kept records for seven days, with no size limit.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "retention: 7 days", "plain"]]},
             {"say": "Each record stays for the full retention, on each copy. So keep full card numbers out of a topic.",
              "mark": ["book"], "notes": [["top", "no card numbers here", "danger"]]},
         ]},
        # ================= part 5: appends at the end are fast
        {"part": 4, "title": "One broker took more than 400,000 records a second",
         "chips": ["`kafka-producer-perf-test.sh`", "500,000 records of 200 bytes", "Rates change with the load"],
         "flat": {"code": {"title": "Output of the perf tools, three runs each", "lines": cut("run_perf text",
             "500000 records sent, 419463.087248 records/sec ...",
             "500000 records sent, 556792.873051 records/sec ...",
             "500000 records sent, 634517.766497 records/sec ...",
             "",
             "... fetch.MB.sec, fetch.nMsg.sec",
             "... 308.7473, 1618724.9191",
             "... 335.9257, 1761218.3099",
             "... 226.0732, 1185274.8815")}},
         "beats": [
             {"say": "How can one notebook keep up with the whole shop? Anna only writes at the end, and on disk that is one file that grows.",
              "line": [0]},
             {"say": "On the test Mac, a perf tool sent 500,000 records of 200 bytes, three times.",
              "voice": "On the test Mac, a perf tool sent five hundred thousand records of two hundred bytes, three times.",
              "line": [0, 1, 2]},
             {"say": "Make a guess: how many records a second?",
              "line": [0]},
             {"say": "It reported 419,463, 556,793 and 634,518 records a second.",
              "voice": "It reported about four hundred nineteen thousand, five hundred fifty-seven thousand, and six hundred thirty-five thousand records a second.",
              "line": [0, 1, 2]},
             {"say": "The reads fetched 1,185,275 to 1,761,218 records a second. The tools ran inside the container, so no network was in the path.",
              "voice": "The reads fetched about one point two million to one point eight million records a second. The tools ran inside the container, so no network was in the path.",
              "line": [4, 5, 6, 7]},
         ]},
        {"part": 4, "title": "Recent lines stay on the table by the door",
         "chips": ["The page cache of the kernel", "Batches and `sendfile`", "A far reader pushes recent data out"],
         "show": ALL + ["table"], "set": SIX, "links": {BO: "hide"},
         "code": {"title": "The Kafka design docs", "lines": cut("text",
             "Sequential writes are fast.",
             "Linear writes gave about 600 MB/s,",
             "and random writes about 100 kB/s.",
             "Kafka uses the page cache of the kernel,",
             "The producer sends records in batches,",
             "The broker sends file data to the network",
             "with sendfile, with no copy through the JVM.")},
         "beats": [
             {"say": "The Kafka design docs give the reasons: on their test disks, linear writes gave about 600 megabytes a second. Random writes gave about 100 kilobytes a second.",
              "voice": "The Kafka design docs give the reasons: on their test disks, linear writes gave about six hundred megabytes a second. Random writes gave about one hundred kilobytes a second.",
              "mark": ["book"], "line": [0, 1, 2]},
             {"say": "Recent lines stay on the table by the door. In the code, the table is the page cache of the kernel, not a cache in the JVM.",
              "voice": "Recent lines stay on the table by the door. In the code, the table is the page cache of the kernel, not a cache in the J V M.",
              "mark": ["table"], "line": [3], "move": [[BB, "req", 0], [BN, "req", 300]],
              "notes": [["top", "the table: the page cache", "sand"]]},
             {"say": "The producer sends records in batches. The broker sends file data to the network with `sendfile`, with no copy through the JVM.",
              "voice": "The producer sends records in batches. The broker sends file data to the network with send file, with no copy through the J V M.",
              "mark": ["anna"], "line": [4, 5, 6], "move": [[AB, "write", 0]]},
             {"say": "With SSL, the docs say that `sendfile` is not used.",
              "voice": "With S S L, the docs say that send file is not used.",
              "mark": ["table"]},
             {"say": "A reader far behind reads old lines from the disk. It can push recent lines off the table.",
              "mark": ["nina"], "notes": [["right", "far behind: read from disk", "danger"]]},
         ]},
        {"part": 4, "title": "On disk, the notebook is one 298-byte file",
         "chips": ["`kafka-dump-log.sh`", "Two batches: 0 to 4, then 5", "A refund is a new batch, not an edit"],
         "flat": {"code": {"title": "Output of the box (trimmed)", "lines": cut("run_box4 box5",
             "298 Dec 20 17:21 00000000000000000000.log",
             "baseOffset: 0 lastOffset: 4 count: 5 ...",
             "  ... size: 207 ...",
             "| offset: 0 ... key: acct-17 payload: auth 40.00 EUR",
             "baseOffset: 5 lastOffset: 5 count: 1 ...",
             "  ... size: 91 ...",
             "| offset: 5 ... key: acct-17 payload: refund 40.00 EUR",
             "__cluster_metadata-0",
             "__consumer_offsets-0",
             "__consumer_offsets-1",
             "...")}},
         "beats": [
             {"say": "A last box shows the file of the partition. On the test Mac, it was one file of 298 bytes.",
              "voice": "A last box shows the file of the partition. On the test Mac, it was one file of two hundred ninety-eight bytes.",
              "line": [0]},
             {"say": "The five payments of the console producer were one batch, offsets 0 to 4, of 207 bytes.",
              "voice": "The five payments of the console producer were one batch, offsets zero to four, of two hundred seven bytes.",
              "line": [1, 2, 3]},
             {"say": "The later refund was a batch of its own, offset 5.",
              "voice": "The later refund was a batch of its own, offset five.",
              "line": [4, 5, 6]},
             {"say": "The folder also holds fifty partitions of `__consumer_offsets`. The bookmarks of the groups are records in a log too.",
              "voice": "The folder also holds fifty partitions of consumer offsets. The bookmarks of the groups are records in a log too.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle and Docker", "12 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub run_solution",
             "cd labs",
             "./gradlew :kafka:test --tests 'sfz.msg.l02.*'",
             "12 tests completed, 12 failed",
             "kafka/src/main/kotlin/sfz/msg/l02/MiniLog.kt",
             "kafka/src/main/java/sfz/msg/l02/OffsetReader.java",
             "OffsetReaderTest > reading does not consume, ...",
             "  ... so a second reader gets the same records() PASSED",
             "BUILD SUCCESSFUL in 6s",
             "docker compose -f env/kafka.yml up -d --wait",
             "docker compose -f env/kafka.yml exec kafka bash")}},
         "beats": [
             {"say": "Now do it on your own computer. Start Docker, then run the lab tests with Gradle from the `labs` folder.",
              "voice": "Now do it on your own computer. Start Docker, then run the lab tests with Gradle from the labs folder.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 12 tests failed at first, because the stubs throw.",
              "voice": "On the test Mac, all twelve tests failed at first, because the stubs throw.",
              "line": [2]},
             {"say": "Write `append`, `read`, `poll` and `seek` in `MiniLog.kt`. Then write `readFrom` in `OffsetReader.java`.",
              "voice": "Write append, read, poll and seek in mini log dot K T. Then write read from, in offset reader dot java.",
              "line": [3, 4]},
             {"say": "Some of the tests run your reader against a real broker in Docker. With the reference answer, all 12 passed in 6 seconds.",
              "voice": "Some of the tests run your reader against a real broker in Docker. With the reference answer, all twelve passed in six seconds.",
              "line": [5, 6, 7]},
             {"say": "For the boxes, start one Kafka broker with Docker, and open a shell in its container.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "Next morning, a new reader reads the week",
         "chips": ["`kafka-consumer-groups.sh --describe`", "A new group starts at line 0", "A replay needs the retention"],
         "show": ALL, "set": SIX, "links": {BO: "hide"},
         "callout": ["next", "Rule", "Keep each event in the log, and let each reader keep its own place."],
         "code": {"title": "What to look at on your servers", "lines": cut("text",
             "kafka-consumer-groups.sh --describe",
             "retention.ms")},
         "beats": [
             {"say": "The next morning, the shop adds a third program. It starts at line 0 and reads the whole week.",
              "voice": "The next morning, the shop adds a third program. It starts at line zero and reads the whole week.",
              "mark": ["book"], "move": [[BB, "req", 0]], "notes": [["top", "a new reader: line 0", "mint"]]},
             {"say": "Ben and Nina keep their own bookmarks. Nobody waits, and nobody loses a line.",
              "mark": ["bmB", "bmN"]},
             {"say": "In your system, look for each job that must read old events again. Where are those events now?",
              "mark": ["book"], "notes": [["top", "which job reads old events?", "sand"]]},
             {"say": "Run `kafka-consumer-groups.sh` with `--describe`, and look at the lag. A lag that grows means that the group reads too slowly.",
              "voice": "Run the Kafka consumer groups tool with describe, and look at the lag. A lag that grows means that the group reads too slowly.",
              "mark": ["bmN"], "line": [0]},
             {"say": "And check `retention.ms` of each topic. A replay of last month needs a topic that keeps a month.",
              "voice": "And check retention M S of each topic. A replay of last month needs a topic that keeps a month.",
              "mark": ["book"], "line": [1]},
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
            if re.search(r"\b(he|she|his|her|him)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a pronoun of a person")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "setting"}:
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
    out = ROOT / "content/story/msg-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
