#!/usr/bin/env python3
"""The story video of msg-09, "Failure handling: poison pills, retries and dead letters": writes content/story/msg-09.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg09_stage.py): the same coffee counter, the
same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop at the morning rush. Slips hang on the order rail in order, and a red bookmark marks the first slip that is not done.
- The people: Leo, the barista (the ledger, a Kafka consumer), and Omar, the manager, who owns the spike (the dead-letter topic).
- The stake: slip 2 says 12x50. Leo crashes, and each restart stops at the same slip. The bookmark stays at 0 of 6, and at 30 payments a second, 108,000 payments wait each hour, with no warning.
- Steps 1 to 4 (part 1): one bad slip, three restarts that apply 0 and 1 and crash (PoisonPillDemo), why the committed offset cannot pass a record that is not done, the name poison pill, the other partitions that hide it in the sum, and a RabbitMQ quorum queue that counts deliveries.
- Steps 5 to 10 (part 2): the first fix that fails (log and skip), transient against permanent failures, a few quick retries with a wait that doubles, inside max.poll.interval.ms, the spike with its note (the DLT and its five headers), a sequence diagram of retry, dead letter, ack and commit, and the run of DeadLetterDemo.
- Steps 11 to 13 (part 3): a bank that is down for 3 minutes sends 5,400 good payments to the spike; a second rail with a time on each slip (retry-10s, retry-1m, then the DLT); a sequence diagram of write, ack, commit, pause and resume; the slip loses its place in line.
- Steps 14 to 16 (part 4): a refund of acct-7 lands before its own capture; parking the key sends pay-5 and pay-7 behind offset 11 and commits 16; the map in memory is empty after a restart, so keep it in a table.
- Steps 17 to 19 (part 5): a slip glued to the rail (poll throws RecordDeserializationException at offset 2, and the position stays at 2); a sequence diagram of poll, throw, save, seek and commit; the methods of the exception that carry the bytes.
- The first fix that fails: Leo skips the bad slip and moves the bookmark. The payment is then in no place, and no tool reports it.
- The turn: quick tries for a short wait, the spike with a note for the rest, and the bookmark moves only after the spike confirms (send(...).get(), then commitSync).
- The real thing: the output of PoisonPillDemo and DeadLetterDemo, the poll loop, RetryingConsumer.attempt and the parked keys of the lab, DeadLetters.deadLetter and its headers, the DLT read with the console consumer, in code panels.
- The cost or the limit: a retry topic and a DLT break the order of an account until you park its key; a parked customer still needs a person; a map in memory forgets; a seek skips a record that nobody sees again unless you save its bytes first.
- The return: the next morning the rail flows, and the spike has an owner. In your code, look for what your consumer does with an exception today: crash, skip, or a DLT with an owner, an alert and a replay tool.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg09_stage import STAGE, rail      # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-09"     # the measured output of the lesson run (brief/retrofit/msg-09.md)
LESSON = json.loads((ROOT / "content/lessons/msg-09.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""), t.get("expect", "")])


SRC = {
    "poison": (LAB / "demo/kotlin/sfz/msg/l09/demo/PoisonPillDemo.kt").read_text(),
    "dldemo": (LAB / "demo/kotlin/sfz/msg/l09/demo/DeadLetterDemo.kt").read_text(),
    "retry": (LAB / "solution/kotlin/sfz/msg/l09/RetryingConsumer.kt").read_text(),
    "dl": (LAB / "solution/java/sfz/msg/l09/DeadLetters.java").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the command of the lab, as the lesson gives it ("Run the tests from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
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


RL, LS, LT = "rl", "ls", "lt"
BASE = ["omar", "spike", "clock", "leo", "rail", "retry", "bm"]
START = {"rail": rail("0", "1", "X", "3", "4", "5"), "bm": {"text": "0"}, "spike": {"slips": []},
         "retry": {"orders": [], "slots": 4}}
EIGHT = {"rail": rail("p2", "X", "p4", "p5", "p6", "p7"), "bm": {"text": ""}, "spike": {"slips": []},
         "retry": {"orders": [], "slots": 4}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the card bank that times out (a transient failure), and the table that keeps the parked keys
things["bank"] = {"kind": "Server", "at": [10, 9], "phone": None, "name": "Card bank", "tag": "over"}
things["keys"] = {"kind": "Cylinder", "at": [-9, -10], "phone": None, "name": "Parked keys", "tag": "over"}

SEQ_DLT = seq(["Leo (ledger)", "Card bank", "Spike (DLT)", "Bookmark"], [
    {"from": "Leo (ledger)", "to": "Card bank", "label": "pay-2, attempt 1"},
    {"from": "Card bank", "to": "Leo (ledger)", "label": "timed out", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Leo (ledger)", "label": "wait 100 ms, then 200 ms"},
    {"from": "Leo (ledger)", "to": "Card bank", "label": "pay-2, attempt 3"},
    {"from": "Card bank", "to": "Leo (ledger)", "label": "ok", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Spike (DLT)", "label": "send pay-3 + headers"},
    {"from": "Spike (DLT)", "to": "Leo (ledger)", "label": "ack", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Bookmark", "label": "commitSync: 8"},
], label="Retry a timeout with a growing wait, send the bad record to the DLT, wait for the ack, then commit")

SEQ_RETRY = seq(["Leo (main)", "retry-10s", "Retry reader", "retry-1m"], [
    {"from": "Leo (main)", "to": "retry-10s", "label": "pay-4, after quick tries"},
    {"from": "retry-10s", "to": "Leo (main)", "label": "ack", "kind": "reply"},
    {"from": "Leo (main)", "to": "Leo (main)", "label": "commit, next slip"},
    {"from": "Retry reader", "to": "retry-10s", "label": "poll"},
    {"from": "Retry reader", "to": "Retry reader", "label": "pause: due in 10 s"},
    {"from": "Retry reader", "to": "Retry reader", "label": "resume, try pay-4"},
    {"from": "Retry reader", "to": "retry-1m", "label": "fails again: next step"},
], label="A retry topic: the main consumer writes, gets the ack and commits; a second consumer pauses until the record is due")

SEQ_SEEK = seq(["Leo (ledger)", "Consumer client", "Spike (DLT)", "Bookmark"], [
    {"from": "Leo (ledger)", "to": "Consumer client", "label": "poll"},
    {"from": "Consumer client", "to": "Leo (ledger)", "label": "offsets 0 and 1", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Consumer client", "label": "poll"},
    {"from": "Consumer client", "to": "Leo (ledger)", "label": "throws at offset 2", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Spike (DLT)", "label": "raw bytes of offset 2"},
    {"from": "Spike (DLT)", "to": "Leo (ledger)", "label": "ack", "kind": "reply"},
    {"from": "Leo (ledger)", "to": "Consumer client", "label": "seek(3)"},
    {"from": "Leo (ledger)", "to": "Bookmark", "label": "commit 6"},
], label="When poll throws: save the raw bytes to the DLT, wait for the ack, seek past the record, then commit")

STORY = {
    "slug": "msg-09", "lesson": "msg-09", "section": 0,
    "title": "One bad slip, a spike and a bookmark: failure handling in Kafka",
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
        # ================= part 1: a poison pill stops its partition
        {"part": 0, "title": "One slip that nobody can read stops the rail",
         "chips": ["A ledger reads `ledger-payments`", "Slip 2 says `12x50`", "Each slip behind it waits"],
         "show": BASE, "set": START, "links": {LS: "hide", LT: "hide"},
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Leo, the barista, makes each drink in the order of the slips on the rail.",
              "mark": ["leo"], "move": [[RL, "req", 0], [RL, "req", 900]]},
             {"say": "In the code, Leo is the ledger, the program that keeps the balance of each account. The rail is one partition of the topic `ledger-payments`.",
              "voice": "In the code, Leo is the ledger, the program that keeps the balance of each account. The rail is one partition of the topic ledger payments.",
              "mark": ["rail"], "notes": [["top", "Leo: ledger; rail: partition", "sand"]]},
             {"say": "A red bookmark marks the first slip that is not done. In the code, the bookmark is the committed offset.",
              "mark": ["bm"], "notes": [["right", "bookmark: the committed offset", "sand"]]},
             {"say": "Omar, the manager, wants each payment applied, and in order. But slip 2 says `12x50`, because a form let a letter through.",
              "voice": "Omar, the manager, wants each payment applied, and in order. But slip two says twelve x fifty, because a form let a letter through.",
              "mark": ["rail"], "move": [[RL, "poison", 0]], "notes": [["left", "slip 2: 12x50", "danger"]]},
             {"say": "Make a guess: what does Leo do with that slip?",
              "mark": ["leo"]},
         ]},
        {"part": 0, "title": "Each restart makes slips 0 and 1, then crashes",
         "chips": ["`toLong()` throws on `12x50`", "3 tries, committed offset 0 of 6", "A lag of 6, with no warning"],
         "show": BASE, "set": START, "links": {LS: "hide", LT: "hide"},
         "code": {"title": "Output of PoisonPillDemo", "lines": cut("run_pp_process_kt box1",
             "try 1: offset 0 applied 1000 cents",
             "try 1: offset 1 applied 2500 cents",
             "try 1: crashed: java.lang.NumberFormat...",
             "try 2: offset 0 applied 1000 cents",
             "try 2: crashed: java.lang.NumberFormat...",
             "try 3: offset 0 applied 1000 cents",
             "try 3: crashed: java.lang.NumberFormat...",
             "committed offset 0 of 6: lag 6")},
         "beats": [
             {"say": "Leo makes slips 0 and 1. Then the parse of `12x50` throws a number format error, and Leo crashes before the commit.",
              "voice": "Leo makes slips zero and one. Then the parse of twelve x fifty throws a number format error, and Leo crashes before the commit.",
              "mark": ["leo"], "line": [0, 1, 2], "set": {"leo": {"bad": True}},
              "move": [[RL, "req", 0], [RL, "req", 600], [RL, "poison", 1200]]},
             {"say": "A supervisor restarts Leo. The new Leo starts at the bookmark, makes slips 0 and 1 again, and crashes on slip 2 again.",
              "voice": "A supervisor restarts Leo. The new Leo starts at the bookmark, makes slips zero and one again, and crashes on slip two again.",
              "mark": ["bm"], "line": [3, 4], "move": [[RL, "req", 0], [RL, "req", 600], [RL, "poison", 1200]]},
             {"say": "The demo `PoisonPillDemo` plays three restarts on six amounts. Each try applied offsets 0 and 1, and then crashed.",
              "voice": "The poison pill demo plays three restarts on six amounts. Each try applied offsets zero and one, and then crashed.",
              "mark": ["rail"], "line": [5, 6]},
             {"say": "At the end, the committed offset was 0 of 6: a lag of 6. Kafka printed no alert.",
              "voice": "At the end, the committed offset was zero of six: a lag of six. Kafka printed no alert.",
              "mark": ["bm"], "line": [7], "set": {"bm": {"text": "0", "bad": True}},
              "notes": [["right", "committed 0 of 6", "danger"]]},
         ]},
        {"part": 0, "title": "The bookmark cannot pass an unfinished slip",
         "chips": ["`commitSync` after the full batch", "Nothing counts the tries", "108,000 payments wait each hour"],
         "show": BASE, "set": dict(START, bm={"text": "0", "bad": True}), "links": {LS: "hide", LT: "hide"},
         "code": {"title": "PoisonPillDemo.kt", "lines": cut("poison",
             "while (c.position(tp) < 6) {",
             "  val records = c.poll(...",
             "  for (r in records) {",
             "    val cents = r.value().toLong()",
             "  }",
             "  if (!records.isEmpty)",
             "    c.commitSync(...",
             "}")},
         "beats": [
             {"say": "Why does Leo not skip the slip? The loop commits after the full batch, so the error escapes before the commit.",
              "mark": ["leo"], "line": [3, 5, 6]},
             {"say": "A partition has one bookmark for each group. It means: each record before this one is done.",
              "mark": ["bm"]},
             {"say": "So the bookmark cannot pass a record that is not done. A record that fails on each try is a poison pill.",
              "mark": ["rail"], "line": [3], "notes": [["left", "12x50: a poison pill", "danger"]]},
             {"say": "Nothing in a Kafka consumer group counts the tries, so nothing gives up on the record.",
              "mark": ["omar"]},
             {"say": "Each payment behind it waits. At 30 payments a second, that is 108,000 payments each hour.",
              "voice": "Each payment behind it waits. At thirty payments a second, that is one hundred eight thousand payments each hour.",
              "mark": ["rail"], "notes": [["top", "108,000 payments an hour wait", "danger"]]},
         ]},
        {"part": 0, "title": "The other rails flow, so the sum hides it",
         "chips": ["Lag of each partition", "One stuck rail in many", "Kafka counts no deliveries"],
         "show": BASE, "set": dict(START, bm={"text": "0", "bad": True}), "links": {LS: "hide", LT: "hide"},
         "beats": [
             {"say": "Your topic has more rails than this one. The other partitions keep their own bookmarks, and they move on.",
              "mark": ["rail"]},
             {"say": "So the total lag of the group grows slowly, and the problem is easy to miss.",
              "mark": ["bm"], "notes": [["top", "the sum hides it", "danger"]]},
             {"say": "Omar adds an alert on the lag of each partition, not only on the sum.",
              "mark": ["omar"], "notes": [["top", "alert on each partition", "mint"]]},
             {"say": "A queue broker counts for you. The RabbitMQ docs say that a quorum queue drops a message after 20 deliveries, since version 4.0.",
              "voice": "A queue broker counts for you. The Rabbit M Q docs say that a quorum queue drops a message after twenty deliveries, since version four.",
              "mark": ["clock"]},
             {"say": "A Kafka consumer must do this work in its own code. So what does Leo do with the bad slip?",
              "mark": ["leo"]},
         ]},
        # ================= part 2: retry, then dead-letter, then commit
        {"part": 1, "title": "The first fix skips the slip and loses it",
         "chips": ["Log the error, commit past it", "The bookmark moves", "The payment is in no place"],
         "show": BASE, "set": dict(START, rail=rail("0", "1", "3", "4", "5")), "links": {LS: "hide", LT: "hide"},
         "beats": [
             {"say": "Leo tries a first fix. He writes the error in the log, throws the slip away, and moves the bookmark.",
              "mark": ["leo"], "set": {"bm": {"text": "6"}}, "move": [[RL, "req", 0], [RL, "req", 600], [RL, "req", 1200]]},
             {"say": "The rail flows again. But the payment is now in no place: not applied, and not on the spike.",
              "mark": ["spike"], "set": {"bm": {"text": "6", "bad": True}},
              "notes": [["left", "the payment is lost", "danger"]]},
             {"say": "No tool reports it. A record that you log and skip is a payment that you lose.",
              "mark": ["bm"], "set": {"bm": {"text": "6", "bad": True}}},
             {"say": "So Omar asks a better question first: why did the slip fail?",
              "mark": ["omar"]},
         ]},
        {"part": 1, "title": "Sort the failure: a wait or a wrong slip",
         "chips": ["The type of the exception", "Timeout: retry. 12x50: no retry", "A retry of bad data only waits"],
         "show": BASE + ["bank"], "set": EIGHT, "links": {LS: "hide", LT: "hide"},
         "code": {"title": "DeadLetterDemo.kt", "lines": cut("dldemo",
             "class IssuerTimeout : RuntimeException(...",
             "fun handle(r: ConsumerRecord<...",
             "  val (id, _, amount) = r.value().split(\",\")",
             "  if (id == \"pay-2\" && issuerTimeouts-- > 0)",
             "    throw IssuerTimeout()",
             "  amount.toLong()",
             "}")},
         "beats": [
             {"say": "Slip `pay-2` waits for the card bank, and the bank does not answer in time.",
              "voice": "Slip payment two waits for the card bank, and the bank does not answer in time.",
              "mark": ["bank"], "line": [0, 3, 4], "move": [[RL, "req", 0]], "notes": [["right", "the bank timed out", "plain"]]},
             {"say": "That is a transient failure: the record is good, and the same call can work a second later.",
              "mark": ["bank"], "notes": [["right", "transient: try again", "mint"]]},
             {"say": "A permanent failure means the record or the code is wrong: `12x50`, an unknown currency, or a bug.",
              "voice": "A permanent failure means the record or the code is wrong: twelve x fifty, an unknown currency, or a bug.",
              "mark": ["rail"], "line": [5], "notes": [["left", "permanent: never retry", "danger"]]},
             {"say": "The type of the exception is the only clue that the consumer has. Keep a short list of transient exceptions, and treat all others as permanent.",
              "mark": ["leo"], "line": [0]},
         ]},
        {"part": 1, "title": "A few quick tries, with a wait that doubles",
         "chips": ["`TransientFailure`, `sleep(backoff(n))`", "Waits of 100 ms and 200 ms", "Inside `max.poll.interval.ms`"],
         "show": BASE + ["bank"], "set": EIGHT, "links": {LS: "hide", LT: "hide"},
         "code": {"title": "RetryingConsumer.kt", "lines": cut("retry",
             "for (n in 1..maxAttempts) {",
             "  try {",
             "    handler(r)",
             "  } catch (e: TransientFailure) {",
             "    if (n == maxAttempts) return e",
             "    sleep(backoff(n))",
             "  } catch (e: Exception) {",
             "    return e")},
         "beats": [
             {"say": "A retry has two rules. First, cap the attempts, because a retry with no end is a poison pill again.",
              "mark": ["clock"], "line": [0, 4]},
             {"say": "Second, make the wait grow, so a slow bank does not get each retry at the same moment. A wait that doubles is exponential backoff.",
              "mark": ["clock"], "line": [5], "set": {"clock": {"ringing": True}}, "notes": [["right", "a wait that doubles: backoff", "sand"]]},
             {"say": "Leo waits 100 milliseconds, then 200 milliseconds. Any other exception is permanent, so it gets no retry.",
              "voice": "Leo waits one hundred milliseconds, then two hundred milliseconds. Any other exception is permanent, so it gets no retry.",
              "mark": ["clock"], "line": [6, 7]},
             {"say": "The retries run inside the poll loop, so they must fit inside `max.poll.interval.ms`. Its default is 300000 milliseconds: five minutes.",
              "voice": "The retries run inside the poll loop, so they must fit inside max poll interval M S. Its default is three hundred thousand milliseconds: five minutes.",
              "mark": ["leo"], "notes": [["top", "max.poll.interval.ms: 5 minutes", "plain"]]},
             {"say": "If the loop does not call `poll` in that time, the consumer leaves its group.",
              "voice": "If the loop does not call poll in that time, the consumer leaves its group.",
              "mark": ["leo"]},
         ]},
        {"part": 1, "title": "The spike holds the slip, with a note",
         "chips": ["`ledger-payments.DLT`", "Same key, same value, 5 headers", "A DLT with no owner is a bin"],
         "show": BASE, "set": EIGHT, "links": {LT: "hide"},
         "code": {"title": "DeadLetters.java, RetryingConsumer.kt", "lines": cut("dl retry",
             "new ProducerRecord<>(dltTopic, null,",
             "  failed.key(), failed.value());",
             ".add(ORIGINAL_TOPIC, ...",
             ".add(ORIGINAL_PARTITION, ...",
             ".add(ORIGINAL_OFFSET, ...",
             ".add(EXCEPTION_CLASS, ...",
             ".add(EXCEPTION_MESSAGE, ...",
             "...)).get() // wait for the broker's ack")},
         "beats": [
             {"say": "When the attempts end, Leo puts the slip on Omar's spike, with a note.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}}, "move": [[LS, "write", 0]]},
             {"say": "In the code, the spike is a dead-letter topic, or D L T, here, `ledger-payments.DLT`. It holds the records that the consumer gave up on.",
              "voice": "In the code, the spike is a dead-letter topic, or D L T, here, ledger payments dot D L T. It holds the records that the consumer gave up on.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}}, "notes": [["left", "the spike: the dead-letter topic", "sand"]]},
             {"say": "The dead letter keeps the key and the value of the record.",
              "mark": ["spike"], "line": [0, 1], "set": {"spike": {"slips": ["pay-3"]}}},
             {"say": "The note is a set of headers, small named values next to the key and the value. They give the original topic, partition and offset, and the exception.",
              "mark": ["spike"], "line": [2, 3, 4, 5, 6], "set": {"spike": {"slips": ["pay-3"]}},
              "notes": [["left", "topic, partition, offset, error", "plain"]]},
             {"say": "Then Leo waits for the ack of the broker, before he moves the bookmark.",
              "mark": ["spike"], "line": [7], "set": {"spike": {"slips": ["pay-3"]}}, "move": [[LS, "back", 0, "back"]]},
         ]},
        {"part": 1, "title": "The spike confirms before the bookmark moves",
         "chips": ["Retry, dead letter, ack, commit", "`send(...).get()`, then `commitSync`", "A failed send commits nothing"],
         "flat": {"svg": SEQ_DLT},
         "beats": [
             {"say": "Here is the order, from top to bottom. Leo asks the bank about `pay-2`, and the bank times out.",
              "voice": "Here is the order, from top to bottom. Leo asks the bank about payment two, and the bank times out.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Leo waits 100 and then 200 milliseconds. Attempt 3 works.",
              "voice": "Leo waits one hundred and then two hundred milliseconds. Attempt three works.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Then `pay-3` fails as permanent, so Leo sends it to the spike with its headers. The method `send(...).get()` waits for the ack.",
              "voice": "Then payment three fails as permanent, so Leo sends it to the spike with its headers. The call send, then get, waits for the ack.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Only after the ack does Leo commit. The order is the safety.",
              "n": 8, "hi": ["m7"]},
             {"say": "If the D L T write fails, nothing is committed, and the batch comes back after a restart. That is at least once, applied to failures.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 1, "title": "Attempt 3 saves pay-2; pay-3 goes on the spike",
         "chips": ["`DeadLetterDemo` on eight payments", "Committed offset 8", "The DLT keeps one dead letter"],
         "show": BASE + ["bank"], "set": EIGHT, "links": {LT: "hide"},
         "code": {"title": "Output of DeadLetterDemo", "lines": cut("run_dl_skip_kt box2",
             "...pay-2,authorize,4000: attempt 1 failed...",
             "...pay-2,authorize,4000: attempt 2 failed...",
             "...authorize,4000: applied on attempt 3",
             "...pay-3,capture,12x50: NumberFormat...",
             "...no retry -> ledger-payments.DLT",
             "...pay-5,refund,1250: applied",
             "committed offset 8: ...",
             "Processed a total of 1 messages")},
         "beats": [
             {"say": "The demo `DeadLetterDemo` runs this loop on eight payments. Make a guess: which payments retry, and which go on the spike?",
              "voice": "The dead letter demo runs this loop on eight payments. Make a guess: which payments retry, and which go on the spike?",
              "mark": ["rail"]},
             {"say": "Payment `pay-2` failed two times, with waits of 100 and 200 milliseconds. Attempt 3 applied it.",
              "voice": "Payment two failed two times, with waits of one hundred and two hundred milliseconds. Attempt three applied it.",
              "mark": ["bank"], "line": [0, 1, 2], "set": {"clock": {"ringing": True}}},
             {"say": "Payment `pay-3` went to the D L T at once, with no retry.",
              "voice": "Payment three went to the D L T at once, with no retry.",
              "mark": ["spike"], "line": [3, 4], "set": {"spike": {"slips": ["pay-3"]}}, "move": [[LS, "write", 0], [LS, "back", 900, "back"]]},
             {"say": "The ledger committed offset 8, and the console consumer read one dead letter, with its headers.",
              "voice": "The ledger committed offset eight, and the console consumer read one dead letter, with its headers.",
              "mark": ["bm"], "line": [6, 7], "set": {"bm": {"text": "8", "fresh": True}, "spike": {"slips": ["pay-3"]}},
              "notes": [["right", "committed offset 8", "mint"]]},
             {"say": "The rail flows. But what if the bank is down for three minutes?",
              "mark": ["bank"], "set": {"bm": {"text": "8"}, "spike": {"slips": ["pay-3"]}}},
         ]},
        # ================= part 3: long waits go to retry topics
        {"part": 2, "title": "A three-minute outage fills the spike",
         "chips": ["The bank is down for 3 minutes", "30 × 180 = 5,400 on the spike", "Long waits hold the rail"],
         "show": BASE + ["bank"], "set": dict(EIGHT, rail=rail("p4", "p5", "p6", "p7", "p8"), bm={"text": "8"}),
         "links": {LT: "hide"},
         "beats": [
             {"say": "The card bank is down for 3 minutes, and 30 payments arrive each second.",
              "voice": "The card bank is down for three minutes, and thirty payments arrive each second.",
              "mark": ["bank"], "set": {"bank": {}}, "move": [[RL, "req", 0], [RL, "req", 500], [RL, "req", 1000]]},
             {"say": "The quick tries give up after about 0.3 seconds. So each payment of those 3 minutes goes on the spike.",
              "voice": "The quick tries give up after about zero point three seconds. So each payment of those three minutes goes on the spike.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-4", "pay-5", "pay-6"]}},
              "move": [[LS, "write", 0], [LS, "write", 500]]},
             {"say": "Thirty times one hundred eighty is 5,400 good payments, and a person must replay each one.",
              "voice": "Thirty times one hundred eighty is five thousand four hundred good payments, and a person must replay each one.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-4", "pay-5", "pay-6"]}},
              "notes": [["left", "5,400 slips on the spike", "danger"]]},
             {"say": "Leo tries waits of 30 seconds. Now one payment holds the rail for minutes.",
              "voice": "Leo tries waits of thirty seconds. Now one payment holds the rail for minutes.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}}},
             {"say": "Six waits of 30 seconds use 3 of the 5 minutes of `max.poll.interval.ms`. The rail cannot hold one slip back while the rest go past.",
              "voice": "Six waits of thirty seconds use three of the five minutes of max poll interval M S. The rail cannot hold one slip back while the rest go past.",
              "mark": ["rail"], "notes": [["top", "one bookmark for each partition", "plain"]]},
         ]},
        {"part": 2, "title": "A second rail holds slips with a due time",
         "chips": ["`retry-10s`, `retry-1m`, then the DLT", "One delay for each topic", "The slip loses its place"],
         "show": BASE, "set": dict(EIGHT, rail=rail("p5", "p6", "p7", "p8"), bm={"text": "9"}),
         "beats": [
             {"say": "So Omar adds a second rail, with a time on each slip. In the code, it is a retry topic, such as `ledger-payments.retry-10s`.",
              "voice": "So Omar adds a second rail, with a time on each slip. In the code, it is a retry topic, such as ledger payments dot retry ten S.",
              "mark": ["retry"], "notes": [["right", "second rail: a retry topic", "sand"]]},
             {"say": "Leo pins the failed slip there, waits for the ack, and commits. Then he goes on with the main rail.",
              "mark": ["retry"], "set": {"retry": {"orders": ["p4"], "slots": 4}, "bm": {"text": "9", "fresh": True}},
              "move": [[LT, "write", 0], [LT, "back", 900, "back"]]},
             {"say": "A second failure sends the slip one step down, to `retry-1m`. The last step is the spike.",
              "voice": "A second failure sends the slip one step down, to retry one M. The last step is the spike.",
              "mark": ["spike"], "set": {"retry": {"orders": ["p4"], "slots": 4}},
              "notes": [["right", "10 s, 1 minute, DLT", "plain"]]},
             {"say": "Use one delay for each topic. All slips of `retry-10s` wait 10 seconds, so they come due in log order.",
              "voice": "Use one delay for each topic. All slips of retry ten S wait ten seconds, so they come due in log order.",
              "mark": ["clock"], "set": {"retry": {"orders": ["p4"], "slots": 4}}},
             {"say": "In Spring for Apache Kafka, the annotation `@RetryableTopic` builds this staircase for you.",
              "voice": "In Spring for Apache Kafka, the retryable topic annotation builds this staircase for you.",
              "mark": ["retry"], "set": {"retry": {"orders": ["p4"], "slots": 4}}},
         ]},
        {"part": 2, "title": "The retry reader pauses, then resumes when due",
         "chips": ["`pause` and `resume` on a partition", "No rebalance, no sleep", "Not measured in the lesson"],
         "flat": {"svg": SEQ_RETRY},
         "beats": [
             {"say": "Here is the order. Leo writes `pay-4` to `retry-10s`, and gets the ack.",
              "voice": "Here is the order. Leo writes payment four to retry ten S, and gets the ack.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then he commits, and the main rail does not wait.",
              "n": 3, "hi": ["m2"]},
             {"say": "A second consumer group reads `retry-10s`. Each record has a timestamp, so it is due 10 seconds after it.",
              "voice": "A second consumer group reads retry ten S. Each record has a timestamp, so it is due ten seconds after it.",
              "n": 4, "hi": ["m3"]},
             {"say": "If the head record is not due yet, the reader calls `pause` on that partition, and it calls `poll` again.",
              "voice": "If the head record is not due yet, the reader calls pause on that partition, and it calls poll again.",
              "n": 5, "hi": ["m4"]},
             {"say": "The Kafka docs say that `poll` returns no records from a paused partition, and that `pause` starts no rebalance. The lesson did not measure it.",
              "voice": "The Kafka docs say that poll returns no records from a paused partition, and that pause starts no rebalance. The lesson did not measure it.",
              "n": 5, "hi": ["m4"]},
             {"say": "When the record is due, the reader calls `resume` and tries again. A second failure goes one step down.",
              "voice": "When the record is due, the reader calls resume and tries again. A second failure goes one step down.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "The cost: the payment left its partition, so the payments behind it go first.",
              "n": 7, "hi": ["m0"]},
         ]},
        # ================= part 4: park the key to keep order
        {"part": 3, "title": "A refund lands before its own capture",
         "chips": ["authorize, capture, refund", "`pay-5` applied after `pay-3` failed", "The key order is broken"],
         "show": BASE, "set": dict(EIGHT, rail=rail("p1", "X", "p4", "p5", "p6", "p7"), bm={"text": "1"}),
         "links": {LT: "hide"},
         "code": {"title": "Output of DeadLetterDemo", "lines": cut("run_dl_skip_kt box2",
             "offset 1 acct-7 pay-1,authorize,2500: ...",
             "offset 3 acct-7 pay-3,capture,12x50: ...",
             "...NumberFormatException, no retry -> ...",
             "offset 5 acct-7 pay-5,refund,1250: applied",
             "offset 7 acct-7 pay-7,authorize,3000: ...")},
         "beats": [
             {"say": "Now look at one customer, account `acct-7`. A card payment has up to three records: authorize, capture and refund.",
              "voice": "Now look at one customer, account seven. A card payment has up to three records: authorize, capture and refund.",
              "mark": ["rail"]},
             {"say": "Authorize asks the bank to hold money. Capture moves it to the shop, and refund gives it back.",
              "mark": ["rail"]},
             {"say": "Payment `pay-1` authorizes 25.00. Then `pay-3` captures 12.50, but its amount says `12x50`, so it goes on the spike.",
              "voice": "Payment one authorizes twenty-five. Then payment three captures twelve point five zero, but its amount says twelve x fifty, so it goes on the spike.",
              "mark": ["spike"], "line": [0, 1, 2], "set": {"spike": {"slips": ["pay-3"]}},
              "move": [[RL, "req", 0], [RL, "poison", 700], [LS, "write", 1400]]},
             {"say": "Then Leo applies `pay-5`, a refund of 12.50: a refund of money that never moved.",
              "voice": "Then Leo applies payment five, a refund of twelve point five zero: a refund of money that never moved.",
              "mark": ["leo"], "line": [3], "set": {"spike": {"slips": ["pay-3"]}, "leo": {"bad": True}},
              "notes": [["left", "the refund before its capture", "danger"]]},
             {"say": "The next morning, a person fixes `pay-3` and replays it. The capture lands after its own refund.",
              "voice": "The next morning, a person fixes payment three and replays it. The capture lands after its own refund.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}},
              "notes": [["top", "one key, in order?", "danger"]]},
             {"say": "One key in one partition keeps one account in order. The spike broke that promise, and a retry topic breaks it too.",
              "mark": ["rail"], "set": {"spike": {"slips": ["pay-3"]}}},
         ]},
        {"part": 3, "title": "Park the customer behind the stuck slip",
         "chips": ["A map from an account to an offset", "pay-5, pay-7: behind offset 11", "Each parked slip needs a replay"],
         "show": BASE, "set": dict(EIGHT, rail=rail("p1", "X", "p4", "p5", "p6", "p7"), bm={"text": "11"}),
         "links": {LT: "hide"},
         "code": {"title": "Output of DeadLetterDemo park", "lines": cut("run_dl_park_kt run_dlt_read2 box4",
             "offset 11 acct-7 pay-3,capture,12x50: ...",
             "offset 12 acct-1 pay-4,capture,1000: ...",
             "offset 13 acct-7 pay-5,refund,1250: ...",
             "...parked behind offset 11 -> ...",
             "offset 15 acct-7 pay-7,authorize,3000: ...",
             "...parked behind offset 11 -> ...",
             "committed offset 16: ...",
             "dlt.exception.class:sfz.ParkedKey")},
         "beats": [
             {"say": "So Omar adds a rule. Once `acct-7` has a slip on the spike, each later slip of that account goes behind it.",
              "voice": "So Omar adds a rule. Once account seven has a slip on the spike, each later slip of that account goes behind it.",
              "mark": ["omar"], "line": [0], "set": {"spike": {"slips": ["pay-3"]}}, "move": [[LS, "write", 0]]},
             {"say": "In the code, this rule parks the key. The demo keeps a map from an account to the offset that it waits behind.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-3"]}}, "notes": [["left", "park the key: acct-7", "sand"]]},
             {"say": "With park, `pay-5` and `pay-7` went to the D L T with the message: parked behind offset 11.",
              "voice": "With park, payment five and payment seven went to the D L T with the message: parked behind offset eleven.",
              "mark": ["spike"], "line": [2, 3, 4, 5, 7], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}},
              "move": [[LS, "write", 0], [LS, "write", 700]]},
             {"say": "The other accounts went on as before, and the ledger committed offset 16.",
              "voice": "The other accounts went on as before, and the ledger committed offset sixteen.",
              "mark": ["bm"], "line": [1, 6], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}, "bm": {"text": "16", "fresh": True}},
              "notes": [["right", "committed offset 16", "mint"]]},
             {"say": "When `pay-3` is fixed, the replay tool sends the three dead letters of `acct-7` back in their order. The idempotency key of each payment stops a double apply.",
              "voice": "When payment three is fixed, the replay tool sends the three dead letters of account seven back in their order. The idempotency key of each payment stops a double apply.",
              "mark": ["spike"], "set": {"spike": {"slips": ["pay-3", "pay-5", "pay-7"]}, "bm": {"text": "16"}}},
         ]},
        {"part": 3, "title": "A map in memory forgets after a restart",
         "chips": ["`parkedKeys` in memory", "A restart empties the map", "One parked customer needs a person"],
         "show": BASE + ["keys"], "set": dict(EIGHT, rail=rail("p8", "p9"), bm={"text": "16"},
                                              spike={"slips": ["pay-3", "pay-5", "pay-7"]}),
         "links": {LT: "hide"},
         "code": {"title": "RetryingConsumer.kt", "lines": cut("retry",
             "val parkedKeys = mutableMapOf<...",
             "val blockedBy = r.key()?.let {",
             "  parkedKeys[it] }",
             "if (blockedBy != null) {",
             "  deadLetter(r, ParkedKeyException(...",
             "  continue",
             "}",
             "r.key()?.let { parkedKeys[it] = ...")},
         "beats": [
             {"say": "In the lab, the consumer checks each key against its parked keys first. A failed record parks its own key.",
              "mark": ["leo"], "line": [1, 2, 3, 4, 7]},
             {"say": "But the map lives in memory. After a restart or a rebalance, the new owner of the partition starts with an empty map.",
              "mark": ["leo"], "line": [0], "notes": [["top", "a restart empties the map", "danger"]]},
             {"say": "Then the next payment of `acct-7` goes straight through.",
              "voice": "Then the next payment of account seven goes straight through.",
              "mark": ["rail"], "move": [[RL, "req", 0]]},
             {"say": "So keep the parked keys in a table of the ledger database. Load them in the callback `onPartitionsAssigned`.",
              "voice": "So keep the parked keys in a table of the ledger database. Load them in the callback on partitions assigned.",
              "mark": ["keys"], "notes": [["left", "parked keys in a table", "mint"]]},
             {"say": "Park when the records of a key build on each other, such as balances. A receipt email does not need it.",
              "mark": ["keys"]},
             {"say": "Alert on each parked account. A parked key turns a stuck partition into one stuck customer, and that customer still needs a person.",
              "mark": ["omar"], "notes": [["top", "one stuck customer only", "mint"]]},
         ]},
        # ================= part 5: when poll itself throws
        {"part": 4, "title": "A glued slip never reaches Leo",
         "chips": ["`poll` throws inside the deserializer", "Position stays at 2", "A restart does not help"],
         "show": BASE, "set": dict(START, bm={"text": "2"}), "links": {LT: "hide"},
         "code": {"title": "Output of PoisonPillDemo deserialize", "lines": cut("run_pp_deser_j box5",
             "try 1: offset 0 applied 1000 cents",
             "try 1: offset 1 applied 2500 cents",
             "try 1: poll threw RecordDeserializationEx...",
             "...); position stays 2",
             "try 2: poll threw RecordDeserializationEx...",
             "...); position stays 2",
             "try 3: poll threw RecordDeserializationEx...",
             "...); position stays 2")},
         "beats": [
             {"say": "One more kind of bad slip. This slip is glued to the rail, so it never reaches Leo's station.",
              "mark": ["rail"], "move": [[RL, "req", 0], [RL, "req", 600]]},
             {"say": "In the code, the deserializer turns the bytes of a record back into an object. It fails on bytes that it does not expect.",
              "mark": ["rail"], "notes": [["left", "glued slip: a deserializer error", "sand"]]},
             {"say": "The demo puts the parse of the amount into the value deserializer. The first `poll` returned offsets 0 and 1, and the consumer committed them.",
              "voice": "The demo puts the parse of the amount into the value deserializer. The first poll returned offsets zero and one, and the consumer committed them.",
              "mark": ["bm"], "line": [0, 1], "set": {"bm": {"text": "2", "fresh": True}}},
             {"say": "The next `poll` threw a record deserialization error at offset 2, and the position stayed at 2.",
              "voice": "The next poll threw a record deserialization error at offset two, and the position stayed at two.",
              "mark": ["rail"], "line": [2, 3], "set": {"bm": {"text": "2", "bad": True}},
              "notes": [["right", "poll throws at offset 2", "danger"]]},
             {"say": "The second and third tries threw at offset 2 again. Leo's handler never sees this record, so the spike rule cannot catch it.",
              "voice": "The second and third tries threw at offset two again. Leo's handler never sees this record, so the spike rule cannot catch it.",
              "mark": ["leo"], "line": [4, 5, 6, 7], "set": {"bm": {"text": "2", "bad": True}}},
         ]},
        {"part": 4, "title": "Save the bytes, then step past with seek",
         "chips": ["`seek(partition, offset + 1)`", "Save first, then seek, then commit", "A skipped record is gone"],
         "flat": {"svg": SEQ_SEEK},
         "beats": [
             {"say": "Here is the order. The first poll returns offsets 0 and 1.",
              "voice": "Here is the order. The first poll returns offsets zero and one.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The next poll throws at offset 2, and it throws again on each call.",
              "voice": "The next poll throws at offset two, and it throws again on each call.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "So Leo copies the raw bytes onto the spike first, and waits for the ack.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "Then he calls `seek` to offset 3, and commits. The way past a record that poll cannot read is a seek.",
              "voice": "Then he calls seek to offset three, and commits. The way past a record that poll cannot read is a seek.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 4, "title": "The exception carries the bytes for the spike",
         "chips": ["`keyBuffer()` and `valueBuffer()`", "Committed offset 6, lag 0", "Without a save, nobody sees it"],
         "show": BASE, "set": dict(START, bm={"text": "2"}), "links": {LT: "hide"},
         "code": {"title": "PoisonPillDemo.kt and javap", "lines": cut("poison run_pp_deser_j text",
             "} catch (e: RecordDeserializationException",
             "  c.seek(tp, e.offset() + 1)",
             "  c.commitSync(...",
             "try 3: seek to 3: offset 2 is skipped, ...",
             "committed offset 6 of 6: lag 0",
             "topicPartition() and offset()",
             "keyBuffer() and valueBuffer()",
             "headers() and timestamp()")},
         "beats": [
             {"say": "On the third try, the demo called `seek` to offset 3. It applied offsets 3, 4 and 5, and committed 6, with a lag of 0.",
              "voice": "On the third try, the demo called seek to offset three. It applied offsets three, four and five, and committed six, with a lag of zero.",
              "mark": ["bm"], "line": [1, 2, 4], "set": {"bm": {"text": "6", "fresh": True}},
              "move": [[RL, "req", 0], [RL, "req", 500], [RL, "req", 1000]]},
             {"say": "The demo printed the cost: offset 2 is skipped, and nobody will see it again.",
              "voice": "The demo printed the cost: offset two is skipped, and nobody will see it again.",
              "mark": ["rail"], "line": [3], "set": {"bm": {"text": "6"}}, "notes": [["left", "offset 2: skipped for good", "danger"]]},
             {"say": "So save the record before the seek. The exception has the topic partition and the offset, for the headers.",
              "mark": ["spike"], "line": [5], "set": {"bm": {"text": "6"}, "spike": {"slips": ["off 2"]}},
              "move": [[LS, "write", 0], [LS, "back", 900, "back"]]},
             {"say": "It also has the raw bytes of the key and the value, and the original headers and timestamp.",
              "mark": ["spike"], "line": [6, 7], "set": {"bm": {"text": "6"}, "spike": {"slips": ["off 2"]}},
              "notes": [["left", "save the bytes, then seek", "mint"]]},
             {"say": "Another way is to read each record as plain bytes, and deserialize it in the handler. Then the bad record is an ordinary handler failure.",
              "mark": ["leo"], "set": {"bm": {"text": "6"}, "spike": {"slips": ["off 2"]}}},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Kafka 4.4 and Gradle", "11 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box2 box5 run_pp_process_kt run_dl_skip_kt",
             "cd labs",
             "docker compose -f env/kafka.yml up -d --wait",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l09.demo.PoisonPillDemo",
             "committed offset 0 of 6: lag 6",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l09.demo.DeadLetterDemo",
             "committed offset 8: the partition is not stuck",
             "./gradlew :kafka:test --tests 'sfz.msg.l09.*'",
             "kafka/src/main/java/sfz/msg/l09/DeadLetters.java",
             "kafka/src/main/kotlin/sfz/msg/l09/RetryingConsumer.kt",
             "./gradlew :kafka:test --tests 'sfz.msg.l09.*'",
             "docker compose -f env/kafka.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Kafka with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Kafka with Docker.",
              "line": [0, 1]},
             {"say": "Run the two demos with Gradle. Write down the committed offset that you expect before you read the last line.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests. On the test Mac, all 11 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all eleven tests failed at first.",
              "line": [6]},
             {"say": "In `DeadLetters.java`, write the topic name and the dead letter with its five headers. In `RetryingConsumer.kt`, write the poll loop.",
              "voice": "In dead letters dot java, write the topic name and the dead letter with its five headers. In the Kotlin file, write the poll loop.",
              "line": [7, 8]},
             {"say": "Run the tests until all 11 pass. The broker test checks the dead letter on the broker and a lag of 0.",
              "voice": "Run the tests until all eleven pass. The broker test checks the dead letter on the broker and a lag of zero.",
              "line": [9]},
             {"say": "Last, stop Kafka and delete its data.",
              "line": [10]},
         ]},
        {"part": 4, "title": "Back at the counter, the rail flows",
         "chips": ["Crash, skip, or a DLT?", "An owner, an alert, a replay tool", "A DLT that nobody reads"],
         "show": BASE + ["keys"],
         "set": {"rail": rail("p8", "p9"), "bm": {"text": "16"}, "spike": {"slips": ["pay-3", "pay-5", "pay-7"]},
                 "retry": {"orders": ["p4"], "slots": 4}},
         "code": {"title": "Read your DLT, with its headers", "lines": cut("box2 run_dlt_read2",
             "kafka-console-consumer.sh \\",
             "  --topic ledger-payments.DLT --partition 0",
             "  --formatter-property print.headers=true",
             "Processed a total of 4 messages")},
         "beats": [
             {"say": "The next morning, the rail flows. Short waits retry at the station, long waits go to the second rail, and bad slips go on the spike.",
              "mark": ["leo"], "move": [[RL, "req", 0], [RL, "req", 600], [RL, "req", 1200]],
              "notes": [["top", "the rail flows", "mint"]]},
             {"say": "The bookmark moves only after the spike confirms. Each customer with a stuck slip waits behind it, in order.",
              "mark": ["bm"], "set": {"bm": {"text": "16", "fresh": True}}},
             {"say": "In your code, look for what your consumer does with an exception today. Does it crash and restart, log and skip, or use a D L T?",
              "mark": ["omar"], "notes": [["top", "crash, skip, or a DLT?", "sand"]]},
             {"say": "Read your D L T with its headers. Check that it has an owner, an alert and a replay tool.",
              "mark": ["spike"], "line": [0, 1, 2, 3], "notes": [["left", "owner, alert, replay tool", "mint"]]},
             {"say": "And alert on the lag of each partition, because one stuck partition hides in the sum.",
              "mark": ["bm"]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "parking", "spring"}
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
    out = ROOT / "content/story/msg-09.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flat = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min, "
          f"{code} with code, {flat} flat pictures")
