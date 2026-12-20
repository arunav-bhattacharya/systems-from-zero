#!/usr/bin/env python3
"""The story video of found-01, "What a data system is: records, derived data and two kinds of work": writes
content/story/found-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/found01_stage.py):
the same coffee shop, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop at the morning rush. Each card payment goes on the next empty line of the notebook by the till.
- The people: Anna owns the shop and answers the questions of support. Nina is the analyst, with her own copy at the back.
- The stake: to find one payment, Anna reads from the top: 44 to 50 ms, 9.2 seconds of reading for each second at 200 questions. Then a lost message leaves the sticky note at 4900 against 900 in the notebook, with no error.
- Steps 1 to 4 (part 1): one line for each payment (payments.log, a record, a key, cents, durable); the scan and its numbers; the index at the back and its price; the cache, the queue and the batch job that grow around the file.
- Steps 5 to 9 (part 2): the test "can I get it back?"; the system of record and derived data; the write path (log first, views second); a sequence diagram of the lost message; the stale cache, 4900 against 900; the rebuild from the record, 900 again.
- Steps 10 to 12 (part 3): the card reader asks about one record, Nina about two years (OLTP and OLAP); her scan slows the till; a copy in columns reads 9 of 97 bytes: 3.1 to 3.5 ms against 5.2 to 7.2 ms.
- Steps 13 and 14 (part 4): ETL into a warehouse, a lake of files and half an update; a sequence diagram of the lakehouse commit (Iceberg, Delta Lake): one atomic swap of the table pointer.
- Steps 15 and 16 (all parts): how to do it on your computer (the demos and the lab); the return.
- The first fix that fails: Anna writes the right number on the sticky note by hand. The screen is right, the cause stays, and the next lost message breaks the note again.
- The turn: the notebook is the record. Clear each copy and replay the notebook from the first line, in order. The questions about the full history go to a separate copy in columns.
- The real thing: payments.log and PaymentEvent, OneFileDemo (scan and index), Log.kt (View, PaymentService), RebuildDemo output, rebuild in Views.kt, TwoKindsDemo (rows and columns), the Iceberg commit, in code panels and two sequence diagrams.
- The cost or the limit: an index costs memory and a full read at each restart; a copy can fall behind its record; a warehouse is stale; a folder of files shows half of an update without a metadata layer.
- The return: the next morning the till is fast, and the sticky note agrees with the notebook. In your code, look for the one store that you cannot rebuild, and rebuild a wrong copy from it.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from found01_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sim/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-found-01/run")
RAW = (ROOT / "content/lessons/found-01.json").read_text()
LESSON = json.loads(RAW)


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "log": (LAB / "solution/kotlin/sfz/found/l01/Log.kt").read_text(),
    "views": (LAB / "solution/kotlin/sfz/found/l01/Views.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "json": json.dumps(LESSON, ensure_ascii=False),   # the commands of the try boxes
    "task": "cd labs && " + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output, when this computer still has it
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


TI, TS, BS, BI, BN, BC = "ti", "ts", "bs", "bi", "bn", "bc"
BASE = ["book", "anna", "till", "sticky", "index"]
TOOLS = BASE + ["queue", "batch"]
BACK = BASE + ["nina"]
ALL = BASE + ["nina", "copy"]
HIDE_BACK = {BN: "hide", BC: "hide"}
START = {"book": {"rows": 7, "fresh": False}, "sticky": {"total": "4900"}}
AFTER = {"book": {"rows": 8, "fresh": False}, "sticky": {"total": "900"}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the queue of receipts and the nightly batch job, a mirror pair in front of the till
things["queue"] = {"kind": "Conveyor", "at": [4, 14], "phone": None, "name": "Receipts",
                   "opts": {"cells": 3, "axis": "U"}}
things["batch"] = {"kind": "Hourglass", "at": [-14, -4], "phone": None, "name": "Payouts"}

SEQ_LOST = seq(["Payment code", "Notebook", "Index", "Sticky note"], [
    {"from": "Payment code", "to": "Notebook", "label": "append REFUNDED"},
    {"from": "Payment code", "to": "Index", "label": "pay-1 REFUNDED"},
    {"from": "Payment code", "to": "Sticky note", "label": "forget m-cafe (lost)", "kind": "async"},
    {"from": "Payment code", "to": "Sticky note", "label": "balance m-cafe?"},
    {"from": "Sticky note", "to": "Payment code", "label": "4900", "kind": "reply"},
], label="The refund reaches the log and the index, and its message to the cache is lost")

SEQ_LAKE = seq(["Writer", "Data files", "Metadata", "Reader"], [
    {"from": "Writer", "to": "Data files", "label": "new data files"},
    {"from": "Writer", "to": "Metadata", "label": "new metadata file"},
    {"from": "Writer", "to": "Metadata", "label": "atomic pointer swap"},
    {"from": "Reader", "to": "Metadata", "label": "load snapshot"},
    {"from": "Metadata", "to": "Reader", "label": "old or new", "kind": "reply"},
], label="A lakehouse commit: data files first, then one atomic swap of the table pointer")

STORY = {
    "slug": "found-01", "lesson": "found-01", "section": 0,
    "title": "One notebook, many copies: the record and derived data",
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
        # ================= part 1: one file, a slow search, an index, and the tools around the file
        {"part": 0, "title": "Each card payment goes on one line",
         "chips": ["`payments.log`, one line each", "Key: the payment id", "Lose the file, lose the facts"],
         "show": BASE + ["nina"], "set": START, "links": HIDE_BACK,
         "code": {"title": "payments.log and Log.kt", "lines": cut("box1 log",
             "pay-0000001 m-cafe 2026-03-02 CAPTURED 47800",
             "",
             "data class PaymentEvent(",
             "  val paymentId: String,",
             "  val merchant: String,",
             "  val day: String,",
             "  val kind: Kind,",
             "  val amountCents: Long,")},
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Each card payment goes on the next empty line of the notebook by the till.",
              "mark": ["book"], "move": [[TI, "req", 0]], "notes": [["top", "one line for each payment", "sand"]]},
             {"say": "Anna owns the shop, and she answers the questions of support. Nina, the analyst, asks about the history.",
              "mark": ["anna"], "notes": [["left", "Anna: the owner", "sand"], ["right", "Nina: the analyst", "sand"]]},
             {"say": "In the code, the notebook is the file `payments.log`. Each line is a record: one fact that the program keeps.",
              "voice": "In the code, the notebook is the file payments dot log. Each line is a record: one fact that the program keeps.",
              "mark": ["book"], "line": [0]},
             {"say": "The payment id is the key, the value that you look a record up by. Amounts are in cents, so 47800 is 478.00.",
              "voice": "The payment id is the key, the value that you look a record up by. Amounts are in cents, so forty-seven thousand eight hundred cents is four hundred seventy-eight.",
              "mark": ["book"], "line": [3, 7]},
             {"say": "The file is on disk, so it keeps each payment after a crash. Support asks about one payment: how does Anna find it?",
              "mark": ["anna"], "notes": [["top", "durable: it survives a crash", "plain"]]},
         ]},
        {"part": 0, "title": "A search reads the notebook from the top",
         "chips": ["Read lines until the id comes", "1,000,000 payments: 44 to 50 ms", "9.2 s of reading each second"],
         "show": BASE, "set": START, "links": HIDE_BACK,
         "code": {"title": "Output of OneFileDemo", "lines": cut("box1",
             "file: 1,000,000 payments, 45.6 MB",
             "scan:   found pay-1000000 after reading",
             "        every line: 44 ms",
             "file: 5,000,000 payments, 227.9 MB",
             "scan:   found pay-5000000 after reading",
             "        every line: 215 ms")},
         "beats": [
             {"say": "With only the notebook, Anna reads from the top until the id comes. Each search starts again at the first line.",
              "mark": ["book"], "notes": [["top", "a search reads each line", "plain"]]},
             {"say": "Make a guess: with one million payments in the file, how long does one search take?",
              "mark": ["anna"]},
             {"say": "On the test Mac, the demo wrote 1,000,000 payments, 45.6 MB. It found the last one in 44 to 50 ms.",
              "voice": "On the test Mac, the demo wrote one million payments, forty-five point six megabytes. It found the last one in forty-four to fifty milliseconds.",
              "mark": ["book"], "line": [0, 1, 2]},
             {"say": "Support staff and shop owners can ask 200 such questions each second. At 46 ms each, Anna reads for 9.2 seconds in each second.",
              "voice": "Support staff and shop owners can ask two hundred such questions each second. At forty-six milliseconds each, Anna reads for nine point two seconds in each second.",
              "mark": ["anna"], "notes": [["top", "reads: 9.2 s each second", "danger"]]},
             {"say": "The search grows with the file. With 5,000,000 payments, it took 206 to 277 ms.",
              "voice": "The search grows with the file. With five million payments, it took two hundred six to two hundred seventy-seven milliseconds.",
              "mark": ["book"], "line": [3, 4, 5]},
         ]},
        {"part": 0, "title": "An index at the back finds the line",
         "chips": ["A map: id to byte offset", "Lookup 1.2 to 1.4 µs", "Memory, and a read at restart"],
         "show": BASE, "set": START, "links": HIDE_BACK,
         "code": {"title": "OneFileDemo.kt", "lines": cut("box1",
             "val index = HashMap<String, Long>(n * 2)",
             "for (line in lines) {",
             "  index[line.substring(0, 11)] = offset",
             "  offset += line.length + 1",
             "}",
             "index:  built for 1,000,000 ids in 99 ms",
             "lookup: pay-1000000 m-cafe ...",
             "  ... in 1.4 µs each (average of 10,000)")},
         "beats": [
             {"say": "So Anna reads the notebook one time. She writes an index at the back: each payment id, and its line.",
              "mark": ["index"], "move": [[BI, "heavy", 0]], "notes": [["right", "the index: id to line", "sand"]]},
             {"say": "In the code, the index is a map from each payment id to the byte where its line starts.",
              "mark": ["index"], "line": [0, 1, 2, 3, 4]},
             {"say": "A lookup is one map access and one short read: 1.2 to 1.4 µs. That is about 32,000 to 40,000 times faster.",
              "voice": "A lookup is one map access and one short read: one point two to one point four microseconds. That is about thirty-two thousand to forty thousand times faster.",
              "mark": ["index"], "line": [6, 7], "move": [[TI, "req", 0], [TI, "back", 900, "back"]],
              "notes": [["right", "lookup: 1.2 to 1.4 µs", "mint"]]},
             {"say": "The index has a price: memory for the map, and one full read of the file after each restart.",
              "mark": ["index"], "notes": [["right", "the price: memory, a restart", "danger"]]},
             {"say": "For 1,000,000 ids, that read took 99 to 107 ms. And the index is only the first tool around the notebook.",
              "voice": "For one million ids, that read took ninety-nine to one hundred seven milliseconds. And the index is only the first tool around the notebook.",
              "mark": ["index"], "line": [5]},
         ]},
        {"part": 0, "title": "A cache, a queue and a batch job grow",
         "chips": ["A cache, a queue, a batch job", "Each one serves one question", "Your code joins them"],
         "show": BASE, "set": START, "links": HIDE_BACK,
         "beats": [
             {"say": "Three more tools grow around the notebook in the same way.",
              "mark": ["book"]},
             {"say": "The sticky note by the till keeps the takings of the shop today. In the code, it is a cache: a new payment clears it.",
              "mark": ["sticky"], "move": [[TS, "req", 0], [TS, "back", 900, "back"]],
              "notes": [["left", "the sticky note: a cache", "sand"]]},
             {"say": "The receipts wait on a belt for a slow email service, so the customer does not wait. In the code, that is a queue.",
              "mark": ["queue"], "add": ["queue"], "notes": [["right", "the belt: a queue", "sand"]]},
             {"say": "Each night, a batch job works through a large pile of records in one run, and it pays each shop.",
              "mark": ["batch"], "add": ["batch"], "notes": [["left", "the hourglass: a batch job", "sand"]]},
             {"say": "A data system is these tools, joined by your code. But which of them can Anna lose?",
              "mark": ["book"], "notes": [["top", "a data system: tools, joined", "plain"]]},
         ]},
        # ================= part 2: the system of record and derived data; the lost message and the rebuild
        {"part": 1, "title": "Only the notebook cannot come back",
         "chips": ["If I delete it, can I get it back?", "Record: `payments.log`", "Lose the record, lose facts"],
         "show": TOOLS, "set": START, "links": HIDE_BACK,
         "code": {"title": "Log.kt", "lines": cut("log",
             "class PaymentLog(private val file: Path) {",
             "  fun append(e: PaymentEvent): Long {",
             "  fun replay(from: Long = 0, each: ...",
             "}",
             "interface View {",
             "  fun apply(e: PaymentEvent)",
             "  fun clear()",
             "}")},
         "beats": [
             {"say": "Anna asks one question of each store: if I delete it, can I get it back?",
              "mark": ["anna"]},
             {"say": "The index: yes, she reads the notebook again. The sticky note: yes, she adds up the notebook.",
              "mark": ["sticky", "index"], "move": [[BS, "heavy", 0], [BI, "heavy", 0]]},
             {"say": "The payouts of last night: yes, the batch job runs again. The notebook: no, nothing else knows the payments.",
              "mark": ["book"], "notes": [["top", "the notebook: no way back", "danger"]]},
             {"say": "In the code, the notebook is the system of record, also called the source of truth. It wins each disagreement.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "the system of record", "sand"]]},
             {"say": "Each copy is derived data, computed from the record in the shape of one question. A stored answer, such as daily takings, is a materialized view.",
              "mark": ["sticky", "index"], "line": [4, 5, 6, 7], "notes": [["left", "each copy: derived data", "sand"]]},
         ]},
        {"part": 1, "title": "The notebook first, then each copy",
         "chips": ["`PaymentService.record`", "Authorized, captured, refunded", "A message can get lost"],
         "show": BASE, "set": START, "links": HIDE_BACK,
         "code": {"title": "Log.kt and Views.kt", "lines": cut("log views",
             "fun record(e: PaymentEvent): Long {",
             "  val offset = log.append(e)",
             "  for (v in views) v.apply(e)",
             "  return offset",
             "}",
             "override fun apply(e: PaymentEvent) {",
             "  cached.remove(e.merchant)",
             "}")},
         "beats": [
             {"say": "Each card payment gives two records: `AUTHORIZED`, when the bank reserves the money, and `CAPTURED`, when the money moves.",
              "voice": "Each card payment gives two records: authorized, when the bank reserves the money, and captured, when the money moves.",
              "mark": ["book"], "move": [[TI, "req", 0]]},
             {"say": "A refund adds a third record, `REFUNDED`. Anna writes each record in the notebook first.",
              "voice": "A refund adds a third record, refunded. Anna writes each record in the notebook first.",
              "mark": ["book"], "line": [1]},
             {"say": "Then the code updates each copy: the index, the daily totals and the sticky note.",
              "mark": ["sticky", "index"], "line": [2], "move": [[BI, "msg", 0], [BS, "msg", 300]]},
             {"say": "For the sticky note, the update is short: forget the balance of that shop. The next question loads it again.",
              "mark": ["sticky"], "line": [5, 6, 7], "move": [[BS, "msg", 0]]},
             {"say": "Now a refund of 40.00 comes in for the coffee shop. What can go wrong?",
              "voice": "Now a refund of forty comes in for the coffee shop. What can go wrong?",
              "mark": ["till"], "move": [[TI, "req", 0]]},
         ]},
        {"part": 1, "title": "The refund arrives, and one message is lost",
         "chips": ["Log first, then the views", "The cache never hears", "No error anywhere"],
         "flat": {"svg": SEQ_LOST},
         "beats": [
             {"say": "Here is the order, from top to bottom. The refund of `pay-1` goes into the notebook first, as the seventh record.",
              "voice": "Here is the order, from top to bottom. The refund of pay one goes into the notebook first, as the seventh record.",
              "n": 1, "hi": ["m0"]},
             {"say": "The index hears about it, and so do the daily totals. They agree with the notebook.",
              "n": 2, "hi": ["m1"]},
             {"say": "The message to the sticky note is lost on its way. Nobody sees it go.",
              "n": 3, "hi": ["m2"]},
             {"say": "Then support asks the note for the balance of the coffee shop. The note answers 4900 cents.",
              "voice": "Then support asks the note for the balance of the coffee shop. The note answers forty-nine hundred cents.",
              "n": 5, "hi": ["m3", "m4"]},
         ]},
        {"part": 1, "title": "The note says 4900, the notebook says 900",
         "chips": ["`RebuildDemo`, 7 records", "Cache 4900, log 900", "A fix by hand hides the cause"],
         "show": BASE, "set": {"book": {"rows": 8, "fresh": True}, "sticky": {"total": "4900", "bad": True}}, "links": HIDE_BACK,
         "code": {"title": "Output of RebuildDemo", "lines": cut("box2",
             "-- after a refund the cache never heard...",
             "index:  pay-1=REFUNDED ...",
             "daily:  m-cafe 03-02=4900 ...",
             "cache:  m-cafe balance=4900",
             "        (log says 900)")},
         "beats": [
             {"say": "The note still says 4900 cents, and the notebook says 900. Nothing reports an error.",
              "voice": "The note still says forty-nine hundred cents, and the notebook says nine hundred. Nothing reports an error.",
              "mark": ["sticky"], "line": [3, 4], "notes": [["left", "note 4900, notebook 900", "danger"]]},
             {"say": "The index and the daily totals agree with the notebook. Only the cache is stale.",
              "mark": ["index"], "line": [1, 2]},
             {"say": "Anna tries a first fix: she writes 900 on the note by hand. The screen now shows the right number.",
              "voice": "Anna tries a first fix: she writes nine hundred on the note by hand. The screen now shows the right number.",
              "mark": ["sticky"], "set": {"sticky": {"total": "900", "bad": False}},
              "notes": [["left", "first fix: a hand fix", "danger"]]},
             {"say": "But the cause stays, and the next lost message breaks the note again. In the code, that is an update on a cached balance.",
              "mark": ["sticky"], "set": {"sticky": {"total": "900", "bad": False}}},
             {"say": "Worse, a person who trusts the note can change the notebook to agree with it. Then a refund disappears.",
              "mark": ["book"], "set": {"sticky": {"total": "900", "bad": False}},
              "notes": [["top", "never change the record", "danger"]]},
         ]},
        {"part": 1, "title": "Clear each copy, then replay the notebook",
         "chips": ["`rebuild(log, views)`", "The cache gives 900 again", "Only as good as the record"],
         "callout": ["insight", "Rule", "Write the record first. Rebuild a wrong copy from the record."],
         "show": BASE, "set": {"book": {"rows": 8, "fresh": False}, "sticky": {"total": "4900", "bad": True}}, "links": HIDE_BACK,
         "code": {"title": "Views.kt and RebuildDemo", "lines": cut("views box2",
             "fun rebuild(log: PaymentLog,",
             "    vararg views: View) {",
             "  for (v in views) v.clear()",
             "  log.replay { _, e ->",
             "    for (v in views) v.apply(e) }",
             "}",
             "",
             "cache:  m-cafe balance=900")},
         "beats": [
             {"say": "The fix needs no idea of what went wrong. Anna clears each copy and replays the notebook from the first line, in order.",
              "mark": ["book"], "move": [[BS, "heavy", 0], [BI, "heavy", 0]],
              "set": {"sticky": {"total": "", "bad": False}}},
             {"say": "In the code, `rebuild` clears each view. Then it hands each record of the log to each view.",
              "voice": "In the code, rebuild clears each view. Then it hands each record of the log to each view.",
              "mark": ["book"], "line": [0, 1, 2, 3, 4, 5], "set": {"sticky": {"total": "", "bad": False}}},
             {"say": "After the rebuild, the cache gave 900, the same as the notebook.",
              "voice": "After the rebuild, the cache gave nine hundred, the same as the notebook.",
              "mark": ["sticky"], "line": [7], "set": {"sticky": {"total": "900", "bad": False, "fresh": True}},
              "notes": [["left", "rebuilt from the record: 900", "mint"]]},
             {"say": "Two habits make this safe. Write the record first and the copies second, and keep the record complete and in order.",
              "mark": ["book"], "set": {"sticky": {"total": "900", "bad": False}},
              "notes": [["top", "the record first, then copies", "mint"]]},
             {"say": "Then Nina asks a question about two years of payments. Where does her question run?",
              "mark": ["anna"], "set": {"sticky": {"total": "900", "bad": False}}},
         ]},
        # ================= part 3: operational and analytical work, rows and columns
        {"part": 2, "title": "The till asks about one payment, Nina about all",
         "chips": ["One record by key, or all of them", "Lookup 53 to 151 ns", "OLTP and OLAP"],
         "show": BACK, "set": AFTER, "links": {BC: "hide"},
         "code": {"title": "Output of TwoKindsDemo", "lines": cut("box3",
             "operational: payment 1234567 ...",
             "  1 row touched, about 53 ns per lookup",
             "analytical:  refund rate per category...",
             "  ... per week, 8 categories x 104 weeks",
             "  2,000,000 rows touched")},
         "beats": [
             {"say": "The card reader asks thousands of times each second: did this payment go through? A customer waits for the answer.",
              "mark": ["till"], "move": [[TI, "req", 0], [TI, "back", 900, "back"]],
              "notes": [["right", "one record, by its key", "plain"]]},
             {"say": "Each answer touches one record, through an index. In the demo, one lookup took 53 to 151 ns.",
              "voice": "Each answer touches one record, through an index. In the demo, one lookup took fifty-three to one hundred fifty-one nanoseconds.",
              "mark": ["index"], "line": [0, 1]},
             {"say": "Nina asks a different question: what share of payments was refunded, for each kind of shop and each week?",
              "mark": ["nina"], "line": [2, 3]},
             {"say": "She asks a few times a day, and she can wait a minute. Her question reads each payment of two years, but only three fields.",
              "mark": ["nina"], "line": [4], "notes": [["left", "all records, three fields", "plain"]]},
             {"say": "In the code, the till does operational work, also called OLTP. Nina does analytical work, also called OLAP.",
              "voice": "In the code, the till does operational work, also called O L T P. Nina does analytical work, also called O L A P.",
              "mark": ["till", "nina"], "notes": [["right", "the till: operational", "sand"], ["left", "Nina: analytical", "sand"]]},
         ]},
        {"part": 2, "title": "Nina's scan on the notebook slows the till",
         "chips": ["A scan of each record", "Disk, memory, processor time", "Payments get slower"],
         "show": BACK, "set": AFTER, "links": {BC: "hide"},
         "beats": [
             {"say": "Nina runs her question on the notebook of the till. It reads each record, one after the other: a scan.",
              "mark": ["nina"], "move": [[BN, "heavy", 0]], "notes": [["left", "a scan of each record", "plain"]]},
             {"say": "The scan takes disk, memory and processor time from the card readers.",
              "mark": ["book"], "move": [[BN, "heavy", 0], [TI, "slow", 300]]},
             {"say": "So each payment at the till gets slower, and the customers wait.",
              "mark": ["till"], "move": [[TI, "slow", 0], [TI, "back", 2000, "back"]],
              "notes": [["right", "payments get slower", "danger"]]},
             {"say": "So Nina gets her own copy, away from the till. But which shape does her copy need?",
              "mark": ["copy"], "add": ["copy"], "links": {BC: "solid"}, "move": [[BC, "heavy", 0]]},
         ]},
        {"part": 2, "title": "In columns, Nina reads only three fields",
         "chips": ["Row layout and column layout", "Rows 5.2 to 7.2 ms; columns 3.1 to 3.5", "A scan in rows reads each field"],
         "show": ALL, "set": AFTER,
         "code": {"title": "TwoKindsDemo.kt and output", "lines": cut("box3",
             "// row layout: one object per payment",
             "val rows = ArrayList<Payment>(N)",
             "// column layout: one array per field",
             "val categoryCol = IntArray(N)",
             "val weekCol = IntArray(N)",
             "val refundedCol = BooleanArray(N)",
             "row layout    5.8 ms",
             "column layout 3.5 ms")},
         "beats": [
             {"say": "In the notebook, each payment keeps its 17 fields together, in a row. One lookup is one short read.",
              "voice": "In the notebook, each payment keeps its seventeen fields together, in a row. One lookup is one short read.",
              "mark": ["book"], "line": [0, 1]},
             {"say": "But a scan in rows reads each field of each payment: 97 bytes. Nina needs 9 bytes of each.",
              "voice": "But a scan in rows reads each field of each payment: ninety-seven bytes. Nina needs nine bytes of each.",
              "mark": ["nina"], "notes": [["left", "9 of 97 bytes needed", "plain"]]},
             {"say": "Her copy keeps each field in its own column. So a scan reads only the three columns that it needs.",
              "mark": ["copy"], "line": [2, 3, 4, 5], "move": [[BC, "heavy", 0]]},
             {"say": "Make a guess: for two million payments, how much faster is the copy in columns?",
              "mark": ["copy"]},
             {"say": "In three runs, rows took 5.2 to 7.2 ms. Columns took 3.1 to 3.5 ms.",
              "voice": "In three runs, rows took five point two to seven point two milliseconds. Columns took three point one to three point five.",
              "mark": ["copy"], "line": [6, 7], "notes": [["top", "columns: 3.1 to 3.5 ms", "mint"]]},
         ]},
        # ================= part 4: warehouse, lake, lakehouse
        {"part": 3, "title": "A warehouse fills each night; a lake shows half",
         "chips": ["ETL into a warehouse; files in a lake", "One big materialized view", "Half of an update in a folder"],
         "show": ALL, "set": AFTER,
         "beats": [
             {"say": "Each night, Nina's copy fills from the notebook and from other records: new shops, fraud cases and support.",
              "mark": ["copy"], "move": [[BC, "heavy", 0]]},
             {"say": "In the code, that is ETL. A process extracts the data, transforms it, and loads it into a warehouse.",
              "voice": "In the code, that is E T L. A process extracts the data, transforms it, and loads it into a warehouse.",
              "mark": ["copy"], "notes": [["top", "ETL into a warehouse", "sand"]]},
             {"say": "So a warehouse is one big materialized view of many systems of record. Its data is always a little stale.",
              "mark": ["copy"], "notes": [["top", "one big materialized view", "plain"]]},
             {"say": "A data lake keeps files on cheap storage, often Parquet, a file format that stores data by column.",
              "mark": ["copy"], "notes": [["top", "a lake: files, often Parquet", "plain"]]},
             {"say": "But a folder of files is not a table. A reader can see half of an update.",
              "mark": ["copy"], "set": {"copy": {"status": ["ok", "bad", "ok"]}},
              "notes": [["top", "half of an update", "danger"]]},
         ]},
        {"part": 3, "title": "A lakehouse swaps one pointer for each change",
         "chips": ["Iceberg or Delta Lake", "One atomic pointer swap", "A folder alone shows half"],
         "flat": {"svg": SEQ_LAKE},
         "beats": [
             {"say": "A lakehouse keeps the files on the lake and adds a metadata layer, such as Apache Iceberg or Delta Lake.",
              "n": 0, "hi": ["p:Metadata"]},
             {"say": "First, a writer writes its new data files. Then it makes a new metadata file.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "In one atomic swap, the table pointer moves from the old metadata file to the new one.",
              "n": 3, "hi": ["m2"]},
             {"say": "A reader uses the snapshot that was current when it loaded the metadata. So it sees the old version or the new one, never a mix.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Transactions, versions and time travel come back. These facts come from the Lakehouse paper and the Iceberg spec, not from a run.",
              "n": 5, "hi": ["m2"]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle and the JDK", "10 tests fail, then pass", "No Docker needed"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task json text run_test run_soltest",
             "cd labs",
             "./gradlew :sim:demo -Pmain=sfz.found.l01.demo.OneFileDemoKt",
             "./gradlew :sim:demo -Pmain=sfz.found.l01.demo.RebuildDemoKt",
             "./gradlew :sim:test --tests 'sfz.found.l01.*'",
             "10 tests completed, 10 failed",
             "sim/src/main/kotlin/sfz/found/l01/Views.kt",
             "./gradlew :sim:test --tests 'sfz.found.l01.*'",
             "... for any history, rebuilt views equal live views PASSED",
             "BUILD SUCCESSFUL in 28s")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the two demos with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the two demos with Gradle.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all ten tests failed at first.",
              "line": [3, 4]},
             {"say": "In `Views.kt`, write the index, the daily totals, the cache and `rebuild`.",
              "voice": "In views dot K T, write the index, the daily totals, the cache and rebuild.",
              "line": [5]},
             {"say": "Run the tests again. One test tries 40 random payment histories, and the rebuilt views must equal the live views.",
              "voice": "Run the tests again. One test tries forty random payment histories, and the rebuilt views must equal the live views.",
              "line": [6, 7]},
             {"say": "With the reference answer, all 10 tests passed in 28 seconds.",
              "voice": "With the reference answer, all ten tests passed in twenty-eight seconds.",
              "line": [8]},
         ]},
        {"part": 3, "title": "Back at the till, the note agrees",
         "chips": ["One record, many copies", "Each copy can fall behind", "Which store can you not rebuild?"],
         "show": ALL, "set": AFTER,
         "code": {"title": "In your world", "lines": cut("text",
             "A balance in Redis in front of PostgreSQL",
             "is derived data, and the rows in",
             "PostgreSQL are the record.",
             "find the system of record first.",
             "Then compare the copy with it,",
             "and rebuild the copy.")},
         "beats": [
             {"say": "The next morning, the till is fast, and the sticky note agrees with the notebook.",
              "mark": ["sticky"], "move": [[TS, "req", 0], [TS, "back", 900, "back"]],
              "notes": [["left", "the note agrees again", "mint"]]},
             {"say": "Each copy has a cost: memory, a rebuild after a restart, and data that can be older than the record.",
              "mark": ["index"], "notes": [["right", "each copy has a cost", "danger"]]},
             {"say": "Nina's question runs on her own copy, and each payment is still decided in the notebook.",
              "mark": ["book"], "move": [[BC, "heavy", 0]]},
             {"say": "In your code, look for the one store that you cannot rebuild. A balance in Redis in front of PostgreSQL is derived, and the rows are the record.",
              "voice": "In your code, look for the one store that you cannot rebuild. A balance in Redis in front of Postgres is derived, and the rows are the record.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["top", "which store is your record?", "sand"]]},
             {"say": "When the app shows a wrong balance, find the record first. Then compare the copy with it, and rebuild the copy.",
              "mark": ["sticky"], "line": [3, 4, 5]},
         ]},
    ],
}


OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something", "during", "everything", "anything"}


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
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII in the voice")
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
                elif "show" in st and k not in st["show"] + [a for x in st["beats"][:b + 1] for a in x.get("add", [])]:
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/found-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    coded = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flats = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {coded} with code, {flats} sequence, "
          f"{words} spoken words, about {words / 150:.1f} min")
