#!/usr/bin/env python3
"""The story video of derive-03, "The end-to-end argument: idempotence from client to storage": writes
content/story/derive-03.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/derive03_stage.py):
the same coffee counter, the same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter at the morning rush (the counter of found-03 and dist-01). Ivy sends 45.00 from her phone, from acc-01 to acc-02.
- The people: Ivy with her phone (the client), Mia the cashier (the API server), and Leo the barista, who takes each slip off the rail (Kafka) and rings the till (the consumer and the PostgreSQL ledger).
- The stake: the answer back to Ivy is lost, her phone sends again, and acc-01 drops from 1000.00 to 910.00. Nobody reports an error.
- Steps 1 to 3 (part 1): a retry moves the money two times: the order of events, and RetryDemo: 2 records, 2 rows, 910.00; with one id per tap, 1 row, 955.00. No layer alone is wrong.
- Steps 4 and 5 (part 2): the end-to-end argument (Saltzer, Reed and Clark, November 1984): the check goes at the two ends; a lower check only makes retries rarer; what each guard protects and the first thing that it cannot see.
- Steps 6 and 7 (part 3): four faults, one at each hop; the guards one at a time: 103, 78, 47, then 0 duplicates, 53,025.23 of extra money for no guard; seed 7 gives 100, 76, 52 and 0.
- Steps 8 to 11 (part 4): one id at the tap (the bug of Phone.send), carried by each hop to Ledger.postOnce, and in PostgreSQL a primary key with ON CONFLICT DO NOTHING: UPDATE 2, then UPDATE 0; a second session waits 1.09 to 1.12 s; a check in code gives 2 rows.
- Steps 12 to 14 (part 5): what the id costs: a window of 1 minute lets 292 through, 7 days 0; 8.6 GB for 24 hours at an assumed 100 bytes, 76 bytes measured; keep the first answer; the draft header answers 422 and 409.
- Steps 15 and 16: how to do it (12 tests), and the return.
- The first fix that fails: guards in the lower layers. TCP numbering leaves 78 duplicates of 103, the idempotent producer 47, and exactly-once in Kafka cannot take back a row in PostgreSQL.
- The turn: the phone makes one number at the tap, each hop carries it, and the till has it as a unique key in the same transaction as the money. The duplicates drop to 0.
- The real thing: RetryDemo, DuplicatesDemo and WindowDemo output, Phone.send and Ledger.postOnce in Hops.kt, the psql box and its output, and the tests, in code panels; two sequence diagrams.
- The cost or the limit: the till bins old numbers, so a late retry is a new transfer; 24 hours at 1,000 a second is 86.4 million ids; the id must live in the same database as the money.
- The return: next morning the answer is lost again, the phone sends the same number, and the till moves nothing. In your code, look for the line that makes the request id: at the tap, or inside the retry loop?
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from derive03_stage import STAGE, rail  # noqa: E402
from derive01_story import checks       # noqa: E402
from flat import seq                    # noqa: E402

ID = "derive-03"
LAB = ROOT / "labs/sim/src"
LESSON = json.loads((ROOT / f"content/lessons/{ID}.json").read_text())


def _try(i, part):
    t = LESSON["sections"][i].get("try", {})
    return ((t.get("code", {}) or {}).get("src", "") if part == "src" else t.get("expect", "")).replace("`", "")


SRC = {
    "hops": (LAB / "solution/kotlin/sfz/derive/l03/Hops.kt").read_text(),
    "stub": (LAB / "main/kotlin/sfz/derive/l03/Hops.kt").read_text(),
    "tests": (LAB / "test/kotlin/sfz/derive/l03/HopsTest.kt").read_text()
             + (LAB / "test/kotlin/sfz/derive/l03/PipelineTest.kt").read_text(),
    "box1": _try(0, "expect"), "box2": _try(1, "expect"), "box3": _try(2, "expect"),
    "box4": _try(3, "src") + "\n" + _try(3, "expect"), "box5": _try(4, "expect"),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    "note": (ROOT / f"brief/retrofit/{ID}.md").read_text().replace("`", ""),
    "task": "cd labs\n" + "\n".join((s.get("try", {}).get("code") or {}).get("run", "") or "" for s in LESSON["sections"]),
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


I_M, M_R, R_L, L_T = "im", "mr", "rl", "lt"
ALL = ["ivy", "mia", "rail", "leo", "till"]
ROUND = [[I_M, "req", 0], [M_R, "req", 500], [R_L, "req", 1000], [L_T, "write", 1500]]
ROUND_ID = [[I_M, "msg", 0], [M_R, "msg", 500], [R_L, "msg", 1000], [L_T, "msg", 1500]]

SEQ_RETRY = seq(["Phone", "Server", "Kafka", "Ledger"], [
    {"from": "Phone", "to": "Server", "label": "transfer, id 1"},
    {"from": "Server", "to": "Kafka", "label": "append", "kind": "async"},
    {"from": "Kafka", "to": "Ledger", "label": "row 1: 45.00", "kind": "async"},
    {"from": "Server", "to": "Phone", "label": "answer: lost", "kind": "reply"},
    {"from": "Phone", "to": "Phone", "label": "timeout"},
    {"from": "Phone", "to": "Server", "label": "again, id 2"},
    {"from": "Server", "to": "Kafka", "label": "append", "kind": "async"},
    {"from": "Kafka", "to": "Ledger", "label": "row 2: 45.00", "kind": "async"},
], label="A lost answer turns one tap into two ledger rows")

SEQ_FAULTS = seq(["Phone", "Server", "Kafka", "Consumer"], [
    {"from": "Phone", "to": "Server", "label": "1: a repeat, 2%"},
    {"from": "Server", "to": "Phone", "label": "2: answer lost, 3%", "kind": "reply"},
    {"from": "Server", "to": "Kafka", "label": "append"},
    {"from": "Kafka", "to": "Server", "label": "3: ack lost, 2%", "kind": "reply"},
    {"from": "Kafka", "to": "Consumer", "label": "record", "kind": "async"},
    {"from": "Consumer", "to": "Kafka", "label": "4: crash, 1.5%", "kind": "reply"},
    {"from": "Kafka", "to": "Consumer", "label": "the record again", "kind": "async"},
], label="The four faults of the lab, one at each hop")

STORY = {
    "slug": ID, "lesson": ID, "section": 0,
    "title": "One number from the tap to the till, and Ivy pays once",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"], "alt": STAGE["alt"], "legend": STAGE["legend"], "view": STAGE["view"],
    "slots": STAGE["slots"], "things": STAGE["things"], "links": STAGE["links"],
    "steps": [
        # ================= part 1: a retry moves the money twice
        {"part": 0, "title": "Ivy orders again, and pays two times",
         "chips": ["A new id for each try", "2 records, 2 ledger rows", "acc-01 loses 90.00, no error"],
         "show": ALL + ["clock"],
         "beats": [
             {"say": "It is the morning rush at the coffee counter. Ivy sends 45.00 from her phone, from `acc-01` to `acc-02`.",
              "voice": "It is the morning rush at the coffee counter. Ivy sends forty-five from her phone, from account zero one to account zero two.",
              "mark": ["ivy"], "notes": [["top", "one transfer of 45.00", "sand"]]},
             {"say": "Mia, the cashier, takes the order. The rail keeps the slip, and Leo, the barista, rings the till.",
              "mark": ["mia", "leo"], "set": {"rail": rail(1)}, "move": ROUND,
              "notes": [["left", "Mia: the server", "sand"], ["right", "Leo: the consumer", "sand"]]},
             {"say": "Then the answer back to Ivy is lost. Her phone waits, times out, and sends the order again.",
              "mark": ["clock"], "move": [[I_M, "empty", 0, "back"], [I_M, "req", 1200]],
              "notes": [["left", "the answer is lost", "danger"]]},
             {"say": "The till rings a second time, and `acc-01` drops from 1000.00 to 910.00.",
              "voice": "The till rings a second time, and account zero one drops from one thousand to nine hundred ten.",
              "mark": ["till"], "set": {"rail": rail(2)}, "move": ROUND[1:],
              "notes": [["right", "two rows: 910.00", "danger"]]},
             {"say": "Nobody reports an error. So which part did the wrong thing?",
              "mark": ["ivy", "till"]},
         ]},
        {"part": 0, "title": "A lost answer turns one tap into two rows",
         "chips": ["Phone, server, Kafka, ledger", "The retry comes on a new connection", "A new id for the retry"],
         "flat": {"svg": SEQ_RETRY},
         "beats": [
             {"say": "In the code, Ivy's phone sends the transfer to the API server, with a request id.",
              "n": 1, "hi": ["m0"]},
             {"say": "The server writes it to Kafka, and a consumer writes a row to the ledger in PostgreSQL.",
              "voice": "The server writes it to Kafka, and a consumer writes a row to the ledger in Postgres.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The answer back to the phone is lost. The transfer is done, and the phone does not know it.",
              "n": 4, "hi": ["m3"]},
             {"say": "The phone times out and sends the request again, on a new connection, with a new id.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Kafka gets a second record, and the ledger gets a second row of 45.00.",
              "voice": "Kafka gets a second record, and the ledger gets a second row of forty-five.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 0, "title": "No layer alone is wrong",
         "chips": ["RetryDemo, two runs", "One id for each tap: 955.00", "Two payments of 45.00 are possible"],
         "show": ALL, "set": {"rail": rail(2)},
         "code": {"title": "Output of RetryDemo", "lines": cut("box1",
             "a new request id per attempt, no unique...",
             "  records in the broker: 2",
             "  ledger row: req-000001 acc-01 -> acc-02...",
             "  ledger row: req-000002 acc-01 -> acc-02...",
             "  acc-01 1000.00 -> 910.00, moved 90.00",
             "one request id per tap, UNIQUE...",
             "  records in the broker: 2",
             "  acc-01 1000.00 -> 955.00, moved 45.00")},
         "beats": [
             {"say": "The demo runs that lost answer. With a new id for each try, Kafka got 2 records and the ledger got 2 rows.",
              "voice": "The demo runs that lost answer. With a new id for each try, Kafka got two records and the ledger got two rows.",
              "mark": ["till"], "line": [0, 1, 2, 3, 4]},
             {"say": "With one id for each tap and a unique id in the ledger, Kafka still got 2 records. The ledger got 1 row, and `acc-01` went to 955.00.",
              "voice": "With one id for each tap and a unique id in the ledger, Kafka still got two records. The ledger got one row, and account zero one went to nine hundred fifty-five.",
              "mark": ["till"], "line": [5, 6, 7], "notes": [["right", "one row: 955.00", "mint"]]},
             {"say": "Which part was wrong? TCP delivered each request one time on its connection, and PostgreSQL saved each transaction one time.",
              "voice": "Which part was wrong? T C P delivered each request one time on its connection, and Postgres saved each transaction one time.",
              "mark": ["mia", "leo"], "notes": [["top", "each layer did its job", "plain"]]},
             {"say": "The database cannot know: two transfers of 45.00 within 10 seconds are possible. People do pay the same amount two times.",
              "voice": "The database cannot know: two transfers of forty-five within ten seconds are possible. People do pay the same amount two times.",
              "mark": ["till"]},
             {"say": "Only Ivy knows that she meant one transfer. That knowledge exists on the phone, at the tap.",
              "mark": ["ivy"], "notes": [["left", "the intent: at the tap", "mint"]]},
         ]},
        # ================= part 2: the end-to-end argument
        {"part": 1, "title": "Only the two ends know what is correct",
         "chips": ["Saltzer, Reed and Clark, 1984", "A careful file transfer", "A lower check gives speed only"],
         "show": ALL, "set": {"rail": rail(1)},
         "beats": [
             {"say": "Mia drops a repeat on one line, but Ivy's retry comes on a new line. In the code, TCP numbers the bytes of one connection only.",
              "voice": "Mia drops a repeat on one line, but Ivy's retry comes on a new line. In the code, T C P numbers the bytes of one connection only.",
              "mark": ["mia"], "move": [[I_M, "req", 0], [I_M, "req", 700]],
              "notes": [["left", "a retry: a new line", "danger"]]},
             {"say": "Saltzer, Reed and Clark of MIT gave the rule in November 1984. Put the check at the two ends, where the application knows what correct means.",
              "voice": "Saltzer, Reed and Clark of M I T gave the rule in November nineteen eighty-four. Put the check at the two ends, where the application knows what correct means.",
              "mark": ["ivy", "till"], "notes": [["top", "the end-to-end argument", "sand"]]},
             {"say": "Their case is a careful file transfer from the disk of host A to the disk of host B. The paper lists five threats.",
              "mark": ["ivy", "till"]},
             {"say": "A reliable network fixes one threat only: a packet that is lost, changed or delivered two times. A bad disk or a crash stays.",
              "mark": ["rail"], "notes": [["top", "the network: 1 of 5", "plain"]]},
             {"say": "So B computes a checksum of the file on its disk, and A compares it. The check inside the network only makes retries rarer: a gain in speed.",
              "mark": ["till"], "notes": [["top", "lower check: speed, not correctness", "plain"]]},
         ]},
        {"part": 1, "title": "Each guard protects one thing, and misses one",
         "chips": ["TCP, Kafka, a unique key", "A retry looks like a new message", "The limit of an id is time"],
         "show": ALL, "set": {"rail": rail(1)},
         "code": {"title": "Where each guard stops", "lines": cut("box2",
             "1. Repeated bytes on one connection.",
             "  ...cannot see a retry on a new connection.",
             "3. A resend of a batch after a lost ack.",
             "  ...cannot see a second send of the same...",
             "4. The reads, writes and offset of a...",
             "  ...It cannot see a write to PostgreSQL.",
             "5. Each retry of one tap, at any hop.",
             "  ...a retry after the id is gone is new...")},
         "beats": [
             {"say": "The paper applies the same argument to duplicates. A retry of the application looks like a new message to the network.",
              "mark": ["rail"]},
             {"say": "TCP drops repeated bytes on one connection. It cannot see a retry on a new connection.",
              "voice": "T C P drops repeated bytes on one connection. It cannot see a retry on a new connection.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "The idempotent producer of Kafka drops a resent batch. A second send of the same transfer gets a new sequence number.",
              "mark": ["rail"], "line": [2, 3]},
             {"say": "Exactly-once in Kafka covers the reads, writes and offset of a consumer inside Kafka. It cannot see a write to PostgreSQL.",
              "voice": "Exactly-once in Kafka covers the reads, writes and offset of a consumer inside Kafka. It cannot see a write to Postgres.",
              "mark": ["leo"], "line": [4, 5]},
             {"say": "A request id with a unique key catches each retry of one tap, at any hop. Its limit is time.",
              "mark": ["till"], "line": [6, 7], "notes": [["right", "its limit: time", "plain"]]},
         ]},
        # ================= part 3: exactly-once stops at each edge
        {"part": 2, "title": "Four faults, one at each hop",
         "chips": ["1,000 transfers in the lab", "2%, 3%, 2% and 1.5%", "The consumer crashes before its commit"],
         "flat": {"svg": SEQ_FAULTS},
         "beats": [
             {"say": "The lab sends 1,000 transfers and puts one fault at each hop. First, the network repeats 2% of requests on their connection.",
              "voice": "The lab sends one thousand transfers and puts one fault at each hop. First, the network repeats two percent of requests on their connection.",
              "n": 1, "hi": ["m0"]},
             {"say": "Second, the server saves the transfer and the answer is lost, for 3% of answers. The phone retries on a new connection.",
              "voice": "Second, the server saves the transfer and the answer is lost, for three percent of answers. The phone retries on a new connection.",
              "n": 2, "hi": ["m1"]},
             {"say": "Third, Kafka appends the record and its acknowledgement is lost, for 2% of acks. The producer sends it again.",
              "voice": "Third, Kafka appends the record and its acknowledgement is lost, for two percent of acks. The producer sends it again.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Fourth, the consumer writes the row and crashes before it commits its offset, for 1.5% of records.",
              "voice": "Fourth, the consumer writes the row and crashes before it commits its offset, for one point five percent of records.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "So it gets the same record again and writes a second row. Now switch on the guards one at a time.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 2, "title": "Each guard stops at its own edge",
         "chips": ["`DuplicatesDemo`", "103, then 78, then 47", "53,025.23 of extra money"],
         "show": ALL, "set": {"rail": rail(2, bad=1)},
         "code": {"title": "Output of DuplicatesDemo", "lines": cut("box3",
             "variant       duplicate rows",
             "NONE                     103",
             "TRANSPORT                 78",
             "BROKER                    47",
             "END_TO_END                 0",
             "With -Pargs=7: 100, 76, 52 and 0,...")},
         "beats": [
             {"say": "With no guard, 103 of 1,000 transfers went through two times. That is 53,025.23 of extra money.",
              "voice": "With no guard, one hundred three of one thousand transfers went through two times. That is fifty-three thousand twenty-five point two three of extra money.",
              "mark": ["till"], "line": [0, 1], "move": [[R_L, "req", 0], [L_T, "write", 500], [L_T, "write", 1000]],
              "notes": [["right", "no guard: 103 twice", "danger"]]},
             {"say": "The TCP numbers, Mia's numbers on one line, brought it to 78. The idempotent producer, a rail that drops a slip it has, brought it to 47.",
              "voice": "The T C P numbers, Mia's numbers on one line, brought it to seventy-eight. The idempotent producer, a rail that drops a slip it has, brought it to forty-seven.",
              "mark": ["mia", "rail"], "line": [2, 3],
              "notes": [["left", "TCP: 78 stay", "plain"], ["right", "producer: 47 stay", "plain"]]},
             {"say": "The 47 are lost answers and consumer crashes. One happens above each layer, and the other in the gap between Kafka and PostgreSQL.",
              "voice": "The forty-seven are lost answers and consumer crashes. One happens above each layer, and the other in the gap between Kafka and Postgres.",
              "mark": ["leo"], "move": [[R_L, "req", 0], [R_L, "req", 600]]},
             {"say": "A request id, checked at the ledger, brought it to 0.",
              "voice": "A request id, checked at the ledger, brought it to zero.",
              "mark": ["till"], "line": [4], "move": [[L_T, "msg", 0]],
              "notes": [["right", "an id at the ledger", "mint"]]},
             {"say": "With the seed 7, the counts were 100, 76, 52 and 0. The counts change, and the shape stays.",
              "voice": "With the seed seven, the counts were one hundred, seventy-six, fifty-two and zero. The counts change, and the shape stays.",
              "mark": ["till"], "line": [5]},
         ]},
        # ================= part 4: one id from the tap to a unique key
        {"part": 3, "title": "Make the id where the intent is",
         "chips": ["`Phone.send`", "One id for each tap", "The bug: an id inside the loop"],
         "show": ALL, "set": {"rail": rail(1)},
         "code": {"title": "Hops.kt: the stub, then the fix", "lines": cut("stub hops",
             "for (attempt in 1..maxAttempts) {",
             "    val id = newId()",
             "    sent += id",
             "val id = newId()",
             "// one id per tap, made where the intent is",
             "for (attempt in 1..maxAttempts) {",
             "    sent += id",
             "    if (server.call(Request(id, from, to,...")},
         "beats": [
             {"say": "The fix starts at the tap. Ivy's phone makes one number when she taps send, and keeps it for each try.",
              "mark": ["ivy"], "move": [[I_M, "msg", 0], [I_M, "msg", 800]],
              "notes": [["left", "one id for each tap", "mint"]]},
             {"say": "The classic bug is an id made inside the retry loop. The lab's `Phone.send` ships with that bug.",
              "voice": "The classic bug is an id made inside the retry loop. The lab's phone dot send ships with that bug.",
              "mark": ["ivy"], "line": [0, 1, 2], "notes": [["left", "a new id each try", "danger"]]},
             {"say": "The fix moves one line: make the id before the loop, and send the same id on each attempt.",
              "mark": ["ivy"], "line": [3, 4, 5, 6, 7]},
             {"say": "PostgreSQL 18 has `uuidv7()`: a UUID that starts with a timestamp. So new ids go to the right edge of the index.",
              "voice": "Postgres eighteen has U U I D version seven: a U U I D that starts with a timestamp. So new ids go to the right edge of the index.",
              "mark": ["till"]},
         ]},
        {"part": 3, "title": "Each hop carries the id to the ledger",
         "chips": ["`Idempotency-Key`, a record header", "`Ledger.postOnce`", "A hop that drops it opens the hole"],
         "show": ALL, "set": {"rail": rail(1)},
         "code": {"title": "Hops.kt", "lines": cut("hops",
             "fun postOnce(row: Row, now: Long): Boolean {",
             "  if (row.requestId in seen) return false",
             "  seen[row.requestId] = now",
             "  post(row)",
             "  return true")},
         "beats": [
             {"say": "Each hop carries the number. It rides in the `Idempotency-Key` header of the HTTP request, then in a Kafka header.",
              "voice": "Each hop carries the number. It rides in the idempotency key header of the H T T P request, then in a Kafka header.",
              "mark": ["mia", "rail"], "move": ROUND_ID[:3]},
             {"say": "Then it goes into the ledger row. A hop that drops the id, or makes a new one, opens the hole again.",
              "mark": ["leo"], "move": [[L_T, "msg", 0]], "notes": [["right", "drop it: a hole", "danger"]]},
             {"say": "In the lab, the till is `Ledger.postOnce`. It refuses an id that it has seen.",
              "voice": "In the lab, the till is ledger dot post once. It refuses an id that it has seen.",
              "mark": ["till"], "line": [0, 1]},
             {"say": "Else it records the id and posts the row in one step, the same step as the money.",
              "mark": ["till"], "line": [2, 3, 4], "move": [[L_T, "write", 0]],
              "notes": [["right", "id and money: one step", "mint"]]},
         ]},
        {"part": 3, "title": "A unique key makes the till say no",
         "chips": ["`ON CONFLICT DO NOTHING`", "`UPDATE 2`, then `UPDATE 0`", "PostgreSQL 18.7, read committed"],
         "callout": ["insight", "Rule", "Make the id at the tap, and enforce it with a unique key."],
         "show": ALL, "set": {"rail": rail(2)},
         "code": {"title": "one psql session", "lines": cut("box4",
             "  ON CONFLICT (request_id) DO NOTHING",
             "  RETURNING from_account, to_account, cents",
             "UPDATE derive_accounts a",
             " read committed",
             "UPDATE 2",
             "UPDATE 0",
             " acc-01     |         95500")},
         "beats": [
             {"say": "In PostgreSQL, the ledger has the request id as its primary key.",
              "voice": "In Postgres, the ledger has the request id as its primary key.",
              "mark": ["till"]},
             {"say": "One statement inserts the row with `ON CONFLICT DO NOTHING`. It moves the money only if a row went in.",
              "voice": "One statement inserts the row with on conflict do nothing. It moves the money only if a row went in.",
              "mark": ["till"], "line": [0, 1, 2]},
             {"say": "On the test Mac, PostgreSQL 18.7 ran at read committed. Make a guess: what does the second run print?",
              "voice": "On the test Mac, Postgres eighteen point seven ran at read committed. Make a guess: what does the second run print?",
              "mark": ["till"], "line": [3]},
             {"say": "The first run printed `UPDATE 2`, and the second printed `UPDATE 0`.",
              "voice": "The first run printed update two, and the second printed update zero.",
              "mark": ["till"], "line": [4, 5], "move": [[L_T, "write", 0], [L_T, "msg", 900]],
              "notes": [["right", "UPDATE 2, then UPDATE 0", "mint"]]},
             {"say": "The ledger had 1 row, and `acc-01` held 95500 cents.",
              "voice": "The ledger had one row, and account zero one held ninety-five thousand five hundred cents.",
              "mark": ["till"], "line": [6]},
         ]},
        {"part": 3, "title": "Two tries at once, and a check in code",
         "chips": ["Session B waits on the key", "1.09 to 1.12 seconds", "Check-then-act: 2 rows"],
         "show": ALL, "set": {"rail": rail(2)},
         "code": {"title": "session B", "lines": cut("box4",
             "-- two at once: session A runs BEGIN,...",
             "-- then SELECT pg_sleep(1.5); COMMIT;...",
             "Timing is on.",
             "UPDATE 0",
             "Time: 1117.451 ms (00:01.117)")},
         "beats": [
             {"say": "Two copies at the same time are safe too. Session A kept its transaction open for 1.5 seconds.",
              "voice": "Two copies at the same time are safe too. Session A kept its transaction open for one point five seconds.",
              "mark": ["till"], "line": [0, 1]},
             {"say": "Session B ran the same statement 0.4 seconds later. It waited on the entry of A in the unique index.",
              "voice": "Session B ran the same statement zero point four seconds later. It waited on the entry of A in the unique index.",
              "mark": ["till"], "line": [2], "move": [[L_T, "msg", 0]]},
             {"say": "B waited 1.09 to 1.12 seconds in three runs, and then printed `UPDATE 0`.",
              "voice": "B waited one point zero nine to one point one two seconds in three runs, and then printed update zero.",
              "mark": ["till"], "line": [3, 4], "notes": [["right", "B waits, then moves nothing", "mint"]]},
             {"say": "Why not a check in code? Without a key, two sessions ran `INSERT ... WHERE NOT EXISTS` at once: 2 rows, in each of three runs.",
              "voice": "Why not a check in code? Without a key, two sessions ran insert where not exists at once: two rows, in each of three runs.",
              "mark": ["leo"], "notes": [["top", "check-then-act: 2 rows", "danger"]]},
             {"say": "No row exists yet, so nothing is locked: the phantom of an earlier lesson. Bailis and others found the same fault in Rails, in 2015.",
              "voice": "No row exists yet, so nothing is locked: the phantom of an earlier lesson. Bailis and others found the same fault in Rails, in twenty fifteen.",
              "mark": ["leo"]},
         ]},
        # ================= part 5: what the id costs
        {"part": 4, "title": "Keep each number as long as Ivy retries",
         "chips": ["`WindowDemo`", "1 hour: 184 through, 7 days: 0", "A late retry is a new transfer"],
         "callout": ["warn", "Rule", "Keep each id longer than the longest retry of your clients."],
         "show": ALL + ["clock", "bin"], "set": {"rail": rail(1)},
         "code": {"title": "Output of WindowDemo", "lines": cut("box5",
             "100,000 transfers, 2,891 sent again later",
             "window       duplicate rows",
             "1 minute                292",
             "1 hour                  184",
             "24 hours                  9",
             "7 days                    0")},
         "beats": [
             {"say": "The till cannot keep each number for ever, so it bins old numbers. A retry after its number is gone is a new transfer.",
              "mark": ["bin"], "notes": [["right", "an old id is gone", "plain"]]},
             {"say": "The demo sends 100,000 transfers, and 2,891 come again later. Most come within 30 seconds, a few after days offline.",
              "voice": "The demo sends one hundred thousand transfers, and two thousand eight hundred ninety-one come again later. Most come within thirty seconds, a few after days offline.",
              "mark": ["clock"], "line": [0], "move": ROUND_ID},
             {"say": "Make a guess: with 1 hour of memory, do more than 1 in 1,000 go through two times?",
              "voice": "Make a guess: with one hour of memory, do more than one in one thousand go through two times?",
              "mark": ["clock"]},
             {"say": "1 minute let 292 through, and 1 hour let 184: more than 1 in 1,000. 24 hours let 9, and 7 days let 0.",
              "voice": "One minute let two hundred ninety-two through, and one hour let one hundred eighty-four: more than one in one thousand. Twenty-four hours let nine, and seven days let zero.",
              "mark": ["bin"], "line": [1, 2, 3, 4, 5], "notes": [["left", "7 days: 0 twice", "mint"]]},
             {"say": "Stripe keeps keys for at least 24 hours. For money, keep ids longer than the longest retry, or let an old client ask what happened.",
              "voice": "Stripe keeps keys for at least twenty-four hours. For money, keep ids longer than the longest retry, or let an old client ask what happened.",
              "mark": ["ivy"]},
         ]},
        {"part": 4, "title": "The memory of numbers takes space",
         "chips": ["86.4 million ids for 24 hours", "76 bytes each, measured", "The id lives with the money"],
         "show": ALL + ["bin"], "set": {"rail": rail(1)},
         "code": {"title": "Output of WindowDemo", "lines": cut("box5",
             "id table at 1,000/s",
             "  ...60,000 ids, 6 MB",
             "  ...3,600,000 ids, 360 MB",
             "  ...86,400,000 ids, 8.6 GB",
             "  ...604,800,000 ids, 60.5 GB",
             "The sizes use the 100 bytes for each id...",
             "the test Mac measured 76 for a bare table...")},
         "beats": [
             {"say": "The demo assumes 100 bytes for each id. So 24 hours at 1,000 transfers a second is 86.4 million ids and 8.6 GB.",
              "voice": "The demo assumes one hundred bytes for each id. So twenty-four hours at one thousand transfers a second is eighty-six point four million ids, and eight point six gigabytes.",
              "mark": ["till"], "line": [0, 3, 5], "notes": [["right", "24 hours: 8.6 GB", "plain"]]},
             {"say": "On the test Mac, 1 million `uuidv7()` ids took 76 bytes each. Of those, 44 were in the table and 32 in its index.",
              "voice": "On the test Mac, one million U U I D version seven ids took seventy-six bytes each. Of those, forty-four were in the table and thirty-two in its index.",
              "mark": ["till"], "line": [6]},
             {"say": "With random UUIDs, the index took 39 to 40 bytes for each id. Random ids also took longer: 2.5 to 2.6 seconds for a million inserts.",
              "voice": "With random U U I Ds, the index took thirty-nine to forty bytes for each id. Random ids also took longer: two point five to two point six seconds for a million inserts.",
              "mark": ["till"]},
             {"say": "The id must live where the money lives, because the check is in the same transaction. If the ledger is split by account, key the ids by account too.",
              "mark": ["till"], "notes": [["right", "the id lives with money", "sand"]]},
         ]},
        {"part": 4, "title": "A retry wants its first answer back",
         "chips": ["Keep the first answer", "Same key, other request: 422", "Same key at once: 409"],
         "show": ALL, "set": {"rail": rail(1)},
         "beats": [
             {"say": "A retry wants the result of its first try, not a duplicate error. So keep the first answer under the id, as Stripe does.",
              "mark": ["ivy"], "move": [[I_M, "msg", 0], [I_M, "back", 900, "back"]],
              "notes": [["left", "the first answer, again", "mint"]]},
             {"say": "The same id with a different request is a client bug. The IETF draft of the `Idempotency-Key` header answers it with 422.",
              "voice": "The same id with a different request is a client bug. The I E T F draft of the idempotency key header answers it with the status unprocessable content.",
              "mark": ["mia"], "notes": [["left", "same key, other request", "danger"]]},
             {"say": "A second request with the same key, while the first one runs, gets 409.",
              "voice": "A second request with the same key, while the first one runs, gets the status conflict.",
              "mark": ["mia"], "move": [[I_M, "msg", 0], [I_M, "msg", 300]]},
             {"say": "That draft is revision nine, from November 2026. It is not an RFC yet.",
              "voice": "That draft is revision nine, from November twenty twenty-six. It is not an R F C yet.",
              "mark": ["mia"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "12 tests fail, then pass", "103, 78, 47 and 0"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text note box3",
             "cd labs",
             "./gradlew :sim:test --tests 'sfz.derive.l03.*'",
             "On the test Mac, all 12 tests failed.",
             "labs/sim/src/main/kotlin/sfz/derive/l03/Hops.kt",
             "...write Connection.receive and Broker.append...",
             "Write Ledger.postOnce: refuse an id that is in seen;...",
             "Fix Phone.send: one id for each tap.",
             "./gradlew :sim:test --tests 'sfz.derive.l03.*'",
             "Lab stubs: 12 of 12 fail; solutions: 12 pass",
             "./gradlew :sim:demo ...",
             "  ...-Pmain=sfz.derive.l03.demo.DuplicatesDemoKt",
             "NONE                     103        53,025.23",
             "END_TO_END                 0             0.00")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 12 tests failed at first. Open `Hops.kt`, and write `Connection.receive` and `Broker.append` from their comments.",
              "voice": "On the test Mac, all twelve tests failed at first. Open hops dot K T, and write connection receive and broker append from their comments.",
              "line": [2, 3, 4]},
             {"say": "Write `Ledger.postOnce`, then fix `Phone.send`: one id for each tap.",
              "voice": "Write ledger post once, then fix phone send: one id for each tap.",
              "line": [5, 6]},
             {"say": "Run the tests again: with the reference answer, all 12 passed.",
              "voice": "Run the tests again: with the reference answer, all twelve passed.",
              "line": [7, 8]},
             {"say": "Last, run the duplicates demo. If the last line stays above 0, the phone still makes a new id for each try.",
              "voice": "Last, run the duplicates demo. If the last line stays above zero, the phone still makes a new id for each try.",
              "line": [9, 10, 11, 12]},
         ]},
        {"part": 4, "title": "Next morning, Ivy taps once and pays once",
         "chips": ["One id at the tap", "A unique key at the till", "Keep ids past the last retry"],
         "show": ALL + ["clock"], "set": {"rail": rail(2)},
         "code": {"title": "HopsTest.kt and PipelineTest.kt", "lines": cut("tests",
             "fun `the phone sends the same request id",
             "  on every attempt`()",
             "fun `duplicates fall at each layer and",
             "  reach zero only end to end`()",
             "fun `a retry that arrives after the dedupe",
             "  window is a new transfer again`()")},
         "beats": [
             {"say": "Next morning, Ivy taps send once. The answer is lost again, and her phone sends the same number.",
              "mark": ["ivy"], "line": [0, 1], "move": [[I_M, "msg", 0], [I_M, "empty", 700, "back"], [I_M, "msg", 1400]]},
             {"say": "The till finds the number and moves nothing. Ivy pays once.",
              "mark": ["till"], "line": [2, 3], "move": [[M_R, "msg", 0], [R_L, "msg", 500], [L_T, "msg", 1000]],
              "notes": [["right", "the same number: no charge", "mint"]]},
             {"say": "In your code, find the line that makes the request id. Is it at the tap, or inside the retry loop?",
              "mark": ["ivy"], "notes": [["top", "where does your id start?", "sand"]]},
             {"say": "Then follow the id through each hop to a unique key, in the same transaction as the money.",
              "mark": ["till"]},
             {"say": "And keep each id longer than the longest retry of your clients.",
              "mark": ["clock"], "line": [4, 5]},
         ]},
    ],
}


if __name__ == "__main__":
    bad, words, code = checks(STORY)
    for b in bad:
        print("CHECK", b)
    out = ROOT / f"content/story/{ID}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {code} with code, {words} spoken words, "
          f"about {words / 150:.1f} min")
