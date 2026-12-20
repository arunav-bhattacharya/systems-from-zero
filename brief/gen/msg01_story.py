#!/usr/bin/env python3
"""The story video of msg-01, "Queues and brokers: acknowledgements, redelivery and fan-out": writes
content/story/msg-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg01_stage.py):
the same coffee counter, the same people and the same objects, and it plays alone.

The plan:
- The place: the coffee counter of your coffee shop at the morning rush. Each card payment, such as auth acct-17 40.00 EUR, goes on a slip, and the ledger station and the fraud station need each slip.
- The people: Omar at the till (the producer), and Anna and Ben, the two baristas of the ledger station (two consumers on one queue). The fraud barista has no name.
- The stake: the fraud barista steps out, and Omar can only drop the slip, keep it in a pocket, or wait. Later a walk-out books a payment twice, the bookings of acct-17 come out of order, and one bad slip stops each barista in turn.
- Steps 1 and 2 (part 1): one payment, three readers; the fraud check restarts; drop, memory or wait all fail; a broker holds the slip.
- Steps 3 to 5 (part 2): the till is a fanout exchange, a rail is a queue, a binding connects them; the four exchange types; one publish gave one copy in each of three queues, and a second get on ledger found nothing; quorum queues and publisher confirms.
- Steps 6 to 8 (part 3): the ack comes last (basicConsume with manual acks, basicAck after book); Anna walks out before the ack, and Ben books m2 again (a sequence diagram): at-least-once; the box gave m1 back with redelivered true and x-delivery-count 1; auto-ack is at-most-once.
- Steps 9 and 10 (part 4): five slips of acct-17, two baristas, one crash: the ledger order m1 m2 m4 m3 m5 (a sequence diagram); a FIFO queue orders only the hand-out; single active consumer; OrderCheck counts the inversion.
- Steps 11 to 13 (part 5): the prefetch (basicQos, deliver in MiniQueue); RedeliveryDemo: prefetch 1 put 0 out of order, 10 put 35 and 131, 100 put 357 with 3,808 redeliveries, auto-ack lost 459 of 1,000; why prefetch 1 gives 0; the price of a big prefetch.
- Steps 14 to 16 (part 6): the poison settlement for m-881; with no settings 21 deliveries, then gone; a limit of 3 gave four deliveries and the DLQ with the reason delivery_limit; a DLQ keeps at most once by default; after the ack the queue keeps nothing, and that costs three things.
- Step 17: how to do it on your own computer. Step 18: the return.
- The first fix that fails: take the slip off the rail at once (auto-ack), or let each barista hold a big handful (prefetch 100). Auto-ack lost 459 of 1,000 payments, and prefetch 100 with crashes put 357 out of order.
- The turn: the slip stays above the station until the work is done (the ack comes last), one slip in hand keeps the order, and a slip that fails past the limit goes on the manager's spike (the DLQ).
- The real thing: the rabbitmqadmin boxes and their output, the consumer with basicAck, MiniQueue.deliver and MiniQueue.ack of the lab, OrderCheck, and the output of RedeliveryDemo, in code panels.
- The cost or the limit: at-least-once books some payments twice, so the work must find the repeat by the message id; a big prefetch sends more back and reorders more; one consumer keeps the order but shares no work; a queue forgets each acked message.
- The return: the next morning the rails flow, and the spike holds one slip for a person. In your code, look for autoAck = true, for the place of the ack, and for the place where yesterday's payments live.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg01_stage import STAGE, rail, TL, TR, LA, LB, RF   # noqa: E402
from flat import seq                                       # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-01"   # the output of the lab tests and the demo on the test Mac
LESSON = json.loads((ROOT / "content/lessons/msg-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "queue": (LAB / "solution/kotlin/sfz/msg/l01/MiniQueue.kt").read_text(),
    "order": (LAB / "solution/java/sfz/msg/l01/OrderCheck.java").read_text(),
    "qtest": (LAB / "test/kotlin/sfz/msg/l01/MiniQueueTest.kt").read_text(),
    "demo": (LAB / "demo/java/sfz/msg/l01/demo/RedeliveryDemo.java").read_text(),
    "box2": _try_text(1), "box3": _try_text(2), "box5": _try_text(4), "box6": _try_text(5),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    # the commands of the lab and of the demo, as the lesson gives them (the lesson says "from the labs folder")
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + LESSON["sections"][4]["try"]["code"]["run"]
            + "\n" + "\n".join(LESSON["sections"][1]["try"]["steps"]),
}
for f in RUN.glob("*.txt"):
    SRC["run_" + f.stem] = f.read_text()


def _flat(s):
    return re.sub(r"\s+", " ", s.replace("|", " "))   # a table row of the lesson may lose its bars


def cut(where, *lines):
    """A panel: each line is cut from one of the sources `where`. Runs of spaces count as one space (the column
    padding of an output), and " ... " in a line joins two pieces of the same source line."""
    keys = where.split()
    srclines = [_flat(l) for k in keys for l in SRC.get(k, "").splitlines()]
    for l in lines:
        core = l.strip()
        core = core[2:] if core.startswith("# ") else core
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        parts = [_flat(p.strip()) for p in core.split(" ... ") if p.strip()]
        if parts and not any(all(p in sl for p in parts) for sl in srclines):
            if not (len(parts) == 1 and any(parts[0] in _flat(SRC.get(k, "")) for k in keys)):
                raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


ALL = ["omar", "till", "railL", "railR", "anna", "ben", "fraud", "spike"]
EMPTY = {"railL": rail(), "railR": rail(), "spike": {"slips": []}}

SEQ_ACK = seq(["Ledger rail", "Anna", "Ben", "Ledger"], [
    {"from": "Ledger rail", "to": "Anna", "label": "deliver m2"},
    {"from": "Anna", "to": "Ledger", "label": "book m2"},
    {"from": "Anna", "to": "Anna", "label": "crash, no ack"},
    {"from": "Ledger rail", "to": "Ben", "label": "m2, redeliver = true"},
    {"from": "Ben", "to": "Ledger", "label": "book m2 again"},
    {"from": "Ben", "to": "Ledger rail", "label": "basicAck", "kind": "reply"},
], label="A crash after the work and before the ack: the broker sends m2 again, and the ledger books it twice")

SEQ_ORDER = seq(["Ledger rail", "Ben", "Anna", "Ledger"], [
    {"from": "Ledger rail", "to": "Ben", "label": "m3: auth 25.00"},
    {"from": "Ledger rail", "to": "Anna", "label": "m4: capture"},
    {"from": "Ben", "to": "Ben", "label": "crash, no ack"},
    {"from": "Anna", "to": "Ledger", "label": "book m4"},
    {"from": "Ledger rail", "to": "Anna", "label": "m3, redeliver = true"},
    {"from": "Anna", "to": "Ledger", "label": "book m3"},
], label="Two consumers, prefetch 1, one crash: the capture m4 is booked before its auth m3")

STORY = {
    "slug": "msg-01", "lesson": "msg-01", "section": 0,
    "title": "Slips on a rail: acks, redelivery and fan-out in a broker",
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
        # ================= part 1: a broker holds what a reader misses
        {"part": 0, "title": "One payment, and three programs need it",
         "chips": ["The payment program, the producer", "Ledger, fraud check, receipts", "Each reader can be away"],
         "show": ALL, "set": EMPTY, "links": {TL: "dashed", TR: "dashed"},
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Omar takes a card payment: `auth acct-17 40.00 EUR`.",
              "voice": "It is the morning rush at your coffee shop. Omar takes a card payment: auth, account one seven, forty euros.",
              "mark": ["omar"], "notes": [["top", "auth acct-17 40.00 EUR", "sand"]]},
             {"say": "Three programs need each payment: the ledger, the fraud check and the receipts program.",
              "mark": ["anna", "fraud"]},
             {"say": "Anna and Ben book payments at the ledger station. A third barista runs the fraud check.",
              "mark": ["anna", "ben"], "notes": [["left", "the ledger station", "sand"], ["right", "the fraud station", "sand"]]},
             {"say": "In the code, Omar is the producer, and each station is a consumer. Each slip is one message.",
              "mark": ["omar"], "notes": [["top", "a slip is a message", "sand"]]},
             {"say": "Omar walks each slip to each station by hand. That is a webhook: one HTTP call for each consumer.",
              "voice": "Omar walks each slip to each station by hand. That is a webhook: one H T T P call for each consumer.",
              "mark": ["till"], "move": [[TL, "req", 0], [TR, "req", 400]]},
         ]},
        {"part": 0, "title": "The fraud barista steps out, and every choice fails",
         "chips": ["Drop, keep in memory, or wait", "A broker holds each message", "A restart of the producer loses memory"],
         "show": ALL, "set": EMPTY, "links": {TL: "dashed", TR: "dashed"},
         "code": {"title": "The three choices of the producer", "lines": cut("text",
             "1. Drop the payments.",
             "The fraud check never sees them.",
             "2. Keep them in memory and send them later.",
             "A restart of the producer loses them.",
             "3. Wait.",
             "Each payment now waits for",
             "the slowest consumer.")},
         "beats": [
             {"say": "Now the fraud barista steps out for an update. Make a guess: what can Omar do with the next slip?",
              "mark": ["fraud"], "dim": ["fraud"], "notes": [["right", "the fraud check restarts", "danger"]]},
             {"say": "Omar can drop the slip. Then the fraud check never sees that payment.",
              "mark": ["omar"], "dim": ["fraud"], "line": [0, 1]},
             {"say": "Omar can keep it in a pocket. A restart of the producer empties that pocket.",
              "mark": ["omar"], "dim": ["fraud"], "line": [2, 3]},
             {"say": "Or Omar can wait. Then each customer waits for the slowest barista.",
              "mark": ["omar"], "dim": ["fraud"], "line": [4, 5, 6], "notes": [["top", "all three choices fail", "danger"]]},
             {"say": "So Omar clips each slip to a rail, and the rail holds it. In the code, a rail is a queue in a message broker.",
              "mark": ["railR"], "dim": ["fraud"], "set": {"railL": rail("m1"), "railR": rail("m1")},
              "links": {TL: "solid", TR: "solid"}, "notes": [["top", "a broker holds the slip", "mint"]]},
             {"say": "A broker is a program whose only job is to hold messages. It deletes each message after a consumer finishes it.",
              "mark": ["railR"], "dim": ["fraud"], "set": {"railL": rail("m1"), "railR": rail("m1")}},
         ]},
        # ================= part 2: an exchange copies, a queue holds
        {"part": 1, "title": "The till prints one slip for each rail",
         "chips": ["A fanout exchange, three bindings", "One publish, one copy in each queue", "No binding: the message is dropped"],
         "show": ALL, "set": EMPTY,
         "code": {"title": "inside the rabbitmq container", "lines": cut("box2",
             "rabbitmqadmin declare exchange ...",
             "  ... --name payments --type fanout ...",
             "for q in ledger fraud-check notify; do",
             "  rabbitmqadmin declare queue --name $q ...",
             "  rabbitmqadmin declare binding ...",
             "done",
             "rabbitmqadmin publish message ...",
             "  --payload 'auth acct-17 40.00 EUR'")},
         "beats": [
             {"say": "Omar rings the payment one time. The till prints one slip for each rail that is bound to it.",
              "mark": ["till"], "set": {"railL": rail("m1"), "railR": rail("m1")}, "move": [[TL, "req", 0], [TR, "req", 0]]},
             {"say": "In the code, the till is an exchange. It stores nothing, and it only decides which queues get a copy.",
              "mark": ["till"], "line": [0, 1], "set": {"railL": rail("m1"), "railR": rail("m1")},
              "notes": [["top", "the till is the exchange", "sand"]]},
             {"say": "A binding connects an exchange to a queue. The box makes the exchange payments, of the type fanout.",
              "voice": "A binding connects an exchange to a queue. The box makes the exchange payments, of the type fan-out.",
              "mark": ["railL", "railR"], "line": [2, 3, 4, 5], "set": {"railL": rail("m1"), "railR": rail("m1")}},
             {"say": "It binds three queues: `ledger`, `fraud-check` and `notify`. Then it publishes one payment.",
              "voice": "It binds three queues: ledger, fraud check and notify. Then it publishes one payment.",
              "mark": ["till"], "line": [6, 7], "set": {"railL": rail("m1"), "railR": rail("m1")},
              "notes": [["left", "the queue ledger", "sand"], ["right", "the queue fraud-check", "sand"]]},
         ]},
        {"part": 1, "title": "Four kinds of till decide who gets a copy",
         "chips": ["fanout, direct, topic, headers", "Fan-out and competing consumers", "Each message: one routing key"],
         "flat": {"code": {"title": "The type of the exchange: who gets a copy", "lines": cut("text",
             "Type     Puts a copy in",
             "fanout   each bound queue, whatever the key",
             "direct   each queue whose binding key equals the routing key",
             "topic    each queue whose pattern matches",
             "headers  each queue whose conditions on the headers match",
             "",
             "The default exchange has an empty name.",
             "It puts a message in the queue whose name is",
             "the routing key.")}},
         "beats": [
             {"say": "Each message carries a routing key, and each binding can carry a key too. The type of the exchange says how they match.",
              "line": [0]},
             {"say": "A fanout exchange puts a copy in each bound queue, whatever the key. That is the till of Omar.",
              "voice": "A fan-out exchange puts a copy in each bound queue, whatever the key. That is the till of Omar.",
              "line": [1]},
             {"say": "A direct exchange needs an equal key. A topic exchange matches a pattern, and a headers exchange matches the headers.",
              "line": [2, 3, 4]},
             {"say": "The default exchange has an empty name. It puts a message in the queue whose name is the routing key.",
              "line": [6, 7, 8]},
         ]},
        {"part": 1, "title": "One publish gave one copy in each queue",
         "chips": ["`rabbitmqadmin get messages`", "Three copies, one for each queue", "A second get on ledger: nothing"],
         "show": ALL, "set": {"railL": rail("m1"), "railR": rail("m1"), "spike": {"slips": []}},
         "code": {"title": "Output of the box", "lines": cut("box2",
             "Message published and routed successfully",
             "== ledger",
             " false  0  auth acct-17 40.00 EUR",
             "== fraud-check",
             " false  0  auth acct-17 40.00 EUR",
             "== ledger again",
             "== notify",
             " false  0  auth acct-17 40.00 EUR")},
         "beats": [
             {"say": "Make a guess: Anna takes the ledger slip. What does a second look at the ledger rail find?",
              "mark": ["railL"], "line": [0]},
             {"say": "On the test Mac, the first get on `ledger` returned the payment, and so did the get on `fraud-check`.",
              "voice": "On the test Mac, the first get on ledger returned the payment, and so did the get on fraud check.",
              "mark": ["anna"], "line": [1, 2, 3, 4], "move": [[LA, "req", 0]], "set": {"railL": rail(), "railR": rail("m1")}},
             {"say": "The second get on `ledger` found nothing. The `notify` queue still had its own copy.",
              "voice": "The second get on ledger found nothing. The notify queue still had its own copy.",
              "mark": ["railL"], "line": [5, 6, 7], "set": {"railL": rail(), "railR": rail("m1")},
              "notes": [["left", "second get: nothing", "plain"]]},
             {"say": "These are quorum queues. A quorum queue keeps its messages on three nodes by default, and it agrees on each change with Raft.",
              "mark": ["railR"], "set": {"railL": rail(), "railR": rail("m1")},
              "notes": [["top", "quorum queue: three nodes", "plain"]]},
             {"say": "The producer can ask for a publisher confirm. The broker sends it after a majority of the replicas accept the message.",
              "mark": ["omar"], "set": {"railL": rail(), "railR": rail("m1")}, "move": [[TR, "back", 0, "back"]]},
             {"say": "Anna and Ben share one rail, so each slip goes to one of them. When may the rail forget a slip?",
              "mark": ["anna", "ben"], "set": {"railL": rail("m2"), "railR": rail("m1")}, "move": [[LB, "req", 0]],
              "notes": [["left", "competing consumers", "sand"]]},
         ]},
        # ================= part 3: ack after the work
        {"part": 2, "title": "The slip stays up until the work is done",
         "chips": ["`basicConsume(\"ledger\", false, ...)`", "`basicAck` after `book()`", "An ack before the work loses it"],
         "show": ALL, "set": {"railL": rail("m2", "m3", "m4", "m5"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "The ledger consumer (Kotlin)", "lines": cut("text",
             "channel.basicQos(100)",
             "channel.basicConsume(\"ledger\", false, ...",
             "  book(d.body)",
             "  channel.basicAck( ... deliveryTag, false)",
             "}, CancelCallback { })")},
         "beats": [
             {"say": "Anna takes slip `m2` and books it. The slip stays above the station until Anna says done.",
              "voice": "Anna takes slip M two and books it. The slip stays above the station until Anna says done.",
              "mark": ["anna"], "move": [[LA, "req", 0]], "set": {"railL": rail("m3", "m4", "m5")},
              "notes": [["left", "unacked: set aside for Anna", "plain"]]},
             {"say": "Done is the acknowledgement, or ack: the consumer finished the message. Only then does the broker delete it.",
              "mark": ["anna"], "set": {"railL": rail("m3", "m4", "m5")}, "move": [[LA, "back", 0, "back"]]},
             {"say": "In the code, the false in `basicConsume` asks for manual acks.",
              "voice": "In the code, the false in basic consume asks for manual acks.",
              "mark": ["anna"], "line": [1], "set": {"railL": rail("m3", "m4", "m5")}},
             {"say": "The consumer books the payment first. The `basicAck` comes last.",
              "voice": "The consumer books the payment first. The basic ack comes last.",
              "mark": ["anna"], "line": [2, 3], "set": {"railL": rail("m3", "m4", "m5")},
              "notes": [["top", "the ack comes last", "mint"]]},
             {"say": "So what happens when Anna walks out after the work and before the ack?",
              "mark": ["anna"], "set": {"railL": rail("m3", "m4", "m5")}},
         ]},
        {"part": 2, "title": "A walk-out before the ack books twice",
         "chips": ["A closed channel returns each unacked delivery", "`redeliver` set to true", "One payment, booked two times"],
         "flat": {"svg": SEQ_ACK},
         "beats": [
             {"say": "The rail gives slip `m2` to Anna, and Anna books it in the ledger.",
              "voice": "The rail gives slip M two to Anna, and Anna books it in the ledger.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then Anna walks out before the ack leaves. In the code, the consumer crashes, and its channel closes.",
              "n": 3, "hi": ["m2"]},
             {"say": "The broker cannot tell this from a crash before the work. So each unacked delivery goes back to the queue, at its old place.",
              "n": 3, "hi": ["p:Ledger rail"]},
             {"say": "Ben gets `m2`, with the flag `redeliver` set to true. Ben books it a second time, then acks.",
              "voice": "Ben gets M two, with the flag redeliver set to true. Ben books it a second time, then acks.",
              "n": 6, "hi": ["m3", "m4", "m5"]},
             {"say": "That is at-least-once delivery. No message is lost, and some messages come two times.",
              "n": 6, "hi": ["m4"]},
             {"say": "So the consumer must find the repeat. It records the id of each message with the work, in one database transaction.",
              "n": 6, "hi": ["p:Ledger"]},
         ]},
        {"part": 2, "title": "The box gives a slip back unacked",
         "chips": ["`--ack-mode reject_requeue_true`", "`m1` again: `redelivered` true", "Auto-ack: at-most-once, unsafe"],
         "show": ALL, "set": {"railL": rail("m1", "m2", "m3"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "Output of the box (columns trimmed)", "lines": cut("box3",
             "== take one, give it back unacked",
             " false  2  m1 capture acct-17",
             "== take the next one",
             " true  2 ... \"x-delivery-count\":1}  m1 ...",
             "== take three and ack them",
             " true  2 ... \"x-delivery-count\":2}  m1 ...",
             " false  1  m2 capture acct-17",
             " false  0  m3 capture acct-17")},
         "beats": [
             {"say": "On your own computer, you can act out the walk-out. The box takes `m1` and gives it back unacked, as a crash does.",
              "voice": "On your own computer, you can act out the walk-out. The box takes M one and gives it back unacked, as a crash does.",
              "mark": ["railL"], "line": [0, 1], "move": [[LA, "req", 0], [LA, "kill", 900, "back"]]},
             {"say": "Make a guess: does the next get return `m1` or `m2`?",
              "voice": "Make a guess: does the next get return M one or M two?",
              "mark": ["railL"], "line": [2]},
             {"say": "It returned `m1` again, with `redelivered` true and the header `x-delivery-count` at 1.",
              "voice": "It returned M one again, with redelivered true, and a delivery count of one in its header.",
              "mark": ["railL"], "line": [3], "notes": [["left", "m1 again: redelivered", "plain"]]},
             {"say": "The slip went back to its old place, the head of the rail, in front of `m2`.",
              "voice": "The slip went back to its old place, the head of the rail, in front of M two.",
              "mark": ["railL"], "line": [4, 5, 6, 7]},
             {"say": "Auto-ack is the other mode. The broker counts a message as acked when it sends it.",
              "mark": ["ben"], "move": [[LB, "req", 0]], "set": {"railL": rail("m2", "m3")}},
             {"say": "So a consumer that crashes loses each message that it holds. That is at-most-once delivery, and the docs call it unsafe.",
              "mark": ["ben"], "dim": ["ben"], "set": {"railL": rail("m2", "m3")},
              "notes": [["top", "auto-ack: at-most-once", "danger"]]},
         ]},
        # ================= part 4: two consumers finish out of order
        {"part": 3, "title": "A crash puts a capture before its auth",
         "chips": ["Two consumers, prefetch 1, one queue", "Ledger order `m1 m2 m4 m3 m5`", "Nothing lost, nothing twice"],
         "flat": {"svg": SEQ_ORDER},
         "beats": [
             {"say": "A card payment takes two messages. The auth sets the money aside, and the capture moves it to the shop later.",
              "hi": ["p:Ledger"]},
             {"say": "Five slips of `acct-17` wait in order. Anna and Ben take one slip at a time, and `m1` and `m2` are booked.",
              "voice": "Five slips of account one seven wait in order. Anna and Ben take one slip at a time, and M one and M two are booked.",
              "hi": ["p:Ledger rail"]},
             {"say": "Ben takes `m3`, the auth of 25.00. Anna takes `m4`, its capture.",
              "voice": "Ben takes M three, the auth of twenty-five euros. Anna takes M four, its capture.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben crashes before the ack, so `m3` goes back to the head. Anna books the capture first.",
              "voice": "Ben crashes before the ack, so M three goes back to the head. Anna books the capture first.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Then Anna gets `m3`, with `redeliver` set, and books the auth after its capture.",
              "voice": "Then Anna gets M three, with the flag redeliver set, and books the auth after its capture.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The ledger order is `m1 m2 m4 m3 m5`. Nothing is lost, and nothing is booked two times.",
              "voice": "The ledger order is M one, two, four, three, five. Nothing is lost, and nothing is booked two times.",
              "n": 6, "hi": ["p:Ledger"]},
         ]},
        {"part": 3, "title": "The rail kept order, and the work did not",
         "chips": ["`OrderCheck.check` counts inversions", "A FIFO queue orders only the hand-out", "One consumer shares no work"],
         "show": ALL, "set": {"railL": rail("m5"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "OrderCheck.java", "lines": cut("order",
             "for (Message m : processed) {",
             "  if (!seen.add(m)) {",
             "    duplicates++;",
             "  Integer top = highest.get(m.getKey());",
             "  if (top != null && m.getSeq() < top) {",
             "    inversions++;",
             "  } else {",
             "    highest.put(m.getKey(), m.getSeq());")},
         "beats": [
             {"say": "The rail handed out `m3` before `m4`. The two baristas finished at their own speed.",
              "voice": "The rail handed out M three before M four. The two baristas finished at their own speed.",
              "mark": ["anna", "ben"]},
             {"say": "So a FIFO queue gives order at one point only: when it hands a message out.",
              "voice": "So a first in, first out queue gives order at one point only: when it hands a message out.",
              "mark": ["railL"], "notes": [["top", "order only at the hand-out", "danger"]]},
             {"say": "In the lab, `OrderCheck` walks the bookings. A message seen before is a duplicate.",
              "voice": "In the lab, order check walks the bookings. A message seen before is a duplicate.",
              "mark": ["railL"], "line": [0, 1, 2]},
             {"say": "A message below the highest number of its account is an inversion. The lab test with these five messages counts one.",
              "mark": ["railL"], "line": [3, 4, 5], "notes": [["left", "one inversion: m3", "danger"]]},
             {"say": "Inside RabbitMQ, the fix is single active consumer: one consumer for each queue. Then the work is not shared any more.",
              "voice": "Inside Rabbit M Q, the fix is single active consumer: one consumer for each queue. Then the work is not shared any more.",
              "mark": ["anna"], "dim": ["ben"], "notes": [["top", "single active consumer", "mint"]]},
             {"say": "Here, each barista takes one slip at a time. So how many slips may one barista hold?",
              "mark": ["ben"]},
         ]},
        # ================= part 5: prefetch
        {"part": 4, "title": "A barista takes a handful of slips",
         "chips": ["`basicQos`, the prefetch", "100 to 300 for throughput", "Each held slip comes back after a crash"],
         "show": ALL, "set": {"railL": rail("m1", "m2", "m3", "m4", "m5"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "MiniQueue.kt, deliver", "lines": cut("queue",
             "fun deliver(consumer: String): Delivery? {",
             "  if (!sub.autoAck && ...",
             "    ... unackedBy(consumer) >= sub.prefetch)",
             "    return null",
             "  val head = waiting.pollFirstEntry()?.value",
             "  val tag = nextTag++",
             "  if (!sub.autoAck) inFlight[tag] = ...")},
         "beats": [
             {"say": "One walk to the rail for each slip is slow. After each ack, the barista waits for a round trip to the broker.",
              "mark": ["anna"], "move": [[LA, "req", 0], [LA, "back", 900, "back"]]},
             {"say": "So the broker sends slips in advance. Prefetch caps how many unacked messages one consumer can hold.",
              "mark": ["anna", "ben"], "set": {"railL": rail("m5")},
              "move": [[LA, "req", 0], [LA, "req", 300], [LB, "req", 150], [LB, "req", 450]],
              "notes": [["top", "prefetch: slips in one hand", "sand"]]},
             {"say": "In AMQP, the setting is `basic.qos`. The Kotlin client calls it `basicQos`.",
              "voice": "In A M Q P, the setting is basic Q O S. The Kotlin client calls it basic Q O S too.",
              "mark": ["anna", "ben"], "set": {"railL": rail("m5")}},
             {"say": "In the lab queue, `deliver` returns null when the consumer is at its prefetch. Else it takes the head of the queue.",
              "voice": "In the lab queue, deliver returns null when the consumer is at its prefetch. Else it takes the head of the queue.",
              "mark": ["railL"], "line": [1, 2, 3, 4], "set": {"railL": rail("m5")}},
             {"say": "With auto-ack, nothing goes into `inFlight`. So auto-ack has no prefetch limit at all.",
              "voice": "With auto-ack, nothing goes into the in-flight map. So auto-ack has no prefetch limit at all.",
              "mark": ["railL"], "line": [6], "set": {"railL": rail("m5")}},
             {"say": "The RabbitMQ docs say that values from 100 to 300 usually give the best throughput. So is a big handful free?",
              "voice": "The Rabbit M Q docs say that values from one hundred to three hundred usually give the best throughput. So is a big handful free?",
              "mark": ["ben"], "set": {"railL": rail("m5")}},
         ]},
        {"part": 4, "title": "Prefetch 100 with crashes reordered 357 payments",
         "chips": ["`RedeliveryDemo`: 1,000 payments", "10 accounts, a crash every 25 ticks", "Auto-ack lost 459"],
         "flat": {"code": {"title": "RedeliveryDemo: payments booked out of order", "lines": cut("text run_demo",
             "1,000 payments, 10 accounts; a crash every 25 ticks",
             "",
             "2 consumers, prefetch 1, with crashes: 0.",
             "2 consumers, prefetch 10, no crash: 35.",
             "2 consumers, prefetch 10, with crashes: 131.",
             "2 consumers, prefetch 100, with crashes: 357,",
             "  with 3,808 redeliveries.",
             "",
             "One consumer with auto-ack lost 459 of the 1,000 payments.")}},
         "beats": [
             {"say": "A demo of the lesson puts 1,000 payments for 10 accounts through a model of a queue. A crashing consumer dies every 25 ticks.",
              "voice": "A demo of the lesson puts one thousand payments for ten accounts through a model of a queue. A crashing consumer dies every twenty-five ticks.",
              "line": [0]},
             {"say": "Each crash comes after the work and before the ack. Make a guess: with prefetch 1, how many payments come out of order?",
              "voice": "Each crash comes after the work and before the ack. Make a guess: with prefetch one, how many payments come out of order?",
              "line": [0]},
             {"say": "With two consumers and prefetch 1, zero came out of order, even with crashes.",
              "voice": "With two consumers and prefetch one, zero came out of order, even with crashes.",
              "line": [2]},
             {"say": "Prefetch 10 put 35 out of order with no crash, and 131 with crashes.",
              "voice": "Prefetch ten put thirty-five out of order with no crash, and one hundred thirty-one with crashes.",
              "line": [3, 4]},
             {"say": "Prefetch 100 with crashes put 357 out of order, with 3,808 redeliveries.",
              "voice": "Prefetch one hundred with crashes put three hundred fifty-seven out of order, with three thousand eight hundred eight redeliveries.",
              "line": [5, 6]},
             {"say": "And one consumer with auto-ack lost 459 of the 1,000 payments.",
              "voice": "And one consumer with auto-ack lost four hundred fifty-nine of the one thousand payments.",
              "line": [8]},
         ]},
        {"part": 4, "title": "A big handful costs repeats, reorders and idle baristas",
         "chips": ["`crash` in `RedeliveryDemo`", "Prefetch 1: neighbours of two accounts", "Crash every 10 ticks: auto-ack lost 747"],
         "show": ALL, "set": {"railL": rail("m1", "m2", "m3", "m4", "m5"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "RedeliveryDemo.java, crash", "lines": cut("demo",
             "void crash(String c) {",
             "  Delivery current = working.remove(c);",
             "  if (current != null) ...",
             "    booked.add(current.message());",
             "  held.get(c).clear();",
             "  q.disconnect(c);",
             "  down.put(c, 5);")},
         "beats": [
             {"say": "Why does prefetch 1 give zero? Only two neighbour slips are in flight, and neighbours belong to two accounts.",
              "voice": "Why does prefetch one give zero? Only two neighbour slips are in flight, and neighbours belong to two accounts.",
              "mark": ["anna", "ben"], "move": [[LA, "req", 0], [LB, "req", 200]]},
             {"say": "In the demo, a crash books the current payment, then drops each slip in hand. The queue gets them back.",
              "mark": ["ben"], "line": [0, 1, 2, 3, 4, 5], "dim": ["ben"], "move": [[LB, "kill", 0, "back"]]},
             {"say": "So each held slip comes back after a crash, and another barista can overtake it.",
              "mark": ["railL"], "dim": ["ben"], "notes": [["left", "more in hand, more back", "danger"]]},
             {"say": "A slow barista with many slips also leaves the other baristas idle.",
              "mark": ["anna"]},
             {"say": "With a crash every 10 ticks, auto-ack lost 747 payments, and prefetch 100 reordered 419.",
              "voice": "With a crash every ten ticks, auto-ack lost seven hundred forty-seven payments, and prefetch one hundred reordered four hundred nineteen.",
              "mark": ["railL"], "notes": [["top", "auto-ack lost 747", "danger"]]},
             {"say": "Prefetch is the backpressure of the consumer: no more slips until it acks. That night, one slip arrives that no barista can make.",
              "mark": ["railL"], "set": {"railL": rail("X")}, "notes": [["top", "prefetch is backpressure", "mint"]]},
         ]},
        # ================= part 6: poison messages and the DLQ
        {"part": 5, "title": "One bad slip stops each barista in turn",
         "chips": ["A settlement with \"amount\": \"forty\"", "A crash before the ack, again and again", "Default limit 20: 21 deliveries, then gone"],
         "show": ALL, "set": {"railL": rail("X"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "MiniQueueTest.kt", "lines": cut("qtest",
             "fun `without a dead-letter queue the ...",
             "  assertThat(q.deliveryLimit).isEqualTo(20)",
             "  while (true) {",
             "    val d = q.deliver(\"A\") ?: break",
             "    deliveries++",
             "    q.disconnect(\"A\")",
             "  assertThat(deliveries).isEqualTo(21)")},
         "beats": [
             {"say": "Each night, the company pays each shop. One settlement slip for shop `m-881` arrives with the amount `\"forty\"` in words.",
              "voice": "Each night, the company pays each shop. One settlement slip for shop M eight eight one arrives with the amount forty in words.",
              "mark": ["railL"], "notes": [["left", "amount: \"forty\"", "danger"]]},
             {"say": "Anna takes it, throws an exception and crashes before the ack. The slip goes back, and Ben crashes on it too.",
              "mark": ["anna", "ben"], "move": [[LA, "poison", 0], [LA, "kill", 900, "back"], [LB, "poison", 1800]]},
             {"say": "One bad message stops each instance in turn. That is a poison message.",
              "mark": ["railL"], "dim": ["anna", "ben"], "notes": [["top", "a poison message", "danger"]]},
             {"say": "The quorum queue counts the returns of each message. The RabbitMQ docs give a default delivery limit of 20.",
              "voice": "The quorum queue counts the returns of each message. The Rabbit M Q docs give a default delivery limit of twenty.",
              "mark": ["railL"], "line": [1]},
             {"say": "On the test Mac, a queue with no settings delivered the poison message 21 times. Then the message was gone.",
              "voice": "On the test Mac, a queue with no settings delivered the poison message twenty-one times. Then the message was gone.",
              "mark": ["railL"], "line": [2, 3, 4, 5, 6], "set": {"railL": rail()},
              "notes": [["top", "21 deliveries, then gone", "danger"]]},
             {"say": "So Omar sets a limit of 3, and gives the rail a place for slips past the limit.",
              "voice": "So Omar sets a limit of three, and gives the rail a place for slips past the limit.",
              "mark": ["omar"], "set": {"railL": rail()}},
         ]},
        {"part": 5, "title": "After four tries, the spike takes the slip",
         "chips": ["`x-delivery-limit` 3 and a DLQ", "4 deliveries, then `settlements.dlq`", "A DLQ keeps at most once by default"],
         "show": ALL, "set": {"railL": rail("X"), "railR": rail(), "spike": {"slips": []}},
         "code": {"title": "inside the rabbitmq container", "lines": cut("box6",
             "rabbitmqadmin declare queue ...",
             "  ... --name settlements --type quorum ...",
             "  --arguments '{\"x-delivery-limit\": 3, ...",
             "  ... \"x-dead-letter-exchange\": \"\", ...",
             "== attempt 4",
             "== attempt 5",
             "== the dead-letter queue",
             "\"reason\":\"delivery_limit\",...")},
         "beats": [
             {"say": "The box makes the queue `settlements` with a delivery limit of 3 and a dead-letter exchange.",
              "voice": "The box makes the queue settlements with a delivery limit of three and a dead-letter exchange.",
              "mark": ["railL"], "line": [0, 1, 2]},
             {"say": "Make a guess: on which try does the queue stop?",
              "mark": ["railL"], "move": [[LA, "poison", 0], [LA, "kill", 900, "back"]]},
             {"say": "It gave four deliveries. The fifth get found nothing on the rail.",
              "mark": ["railL"], "line": [4, 5], "set": {"railL": rail()}},
             {"say": "The slip went on the manager's spike. In the code, the spike is a dead-letter queue, or DLQ.",
              "voice": "The slip went on the manager's spike. In the code, the spike is a dead-letter queue, or D L Q.",
              "mark": ["spike"], "line": [6, 7], "set": {"railL": rail(), "spike": {"slips": ["m-881"]}},
              "notes": [["top", "settlements.dlq: delivery_limit", "mint"]]},
             {"say": "Each message in a DLQ is a job for a person. Fix the cause and send it again, or delete it.",
              "voice": "Each message in a D L Q is a job for a person. Fix the cause and send it again, or delete it.",
              "mark": ["spike"], "set": {"railL": rail(), "spike": {"slips": ["m-881"]}}},
             {"say": "By default, quorum queues dead-letter at most once. For at least once, set `dead-letter-strategy` to `at-least-once`.",
              "voice": "By default, quorum queues dead-letter at most once. For at least once, set the dead-letter strategy to at least once.",
              "mark": ["spike"], "set": {"railL": rail(), "spike": {"slips": ["m-881"]}},
              "notes": [["top", "at most once by default", "danger"]]},
         ]},
        {"part": 5, "title": "After the ack, the rail keeps nothing",
         "chips": ["`ack` removes the message for good", "Shared work is easy", "No history, no replay, no order"],
         "show": ALL, "set": {"railL": rail("m1", "m2"), "railR": rail("m1"), "spike": {"slips": ["m-881"]}},
         "code": {"title": "MiniQueue.kt, ack", "lines": cut("queue",
             "fun ack(tag: Long) {",
             "  inFlight.remove(tag) ?: throw ...",
             "}")},
         "beats": [
             {"say": "Look at what the rail keeps for each slip: ready or unacked, with whom, and how many returns.",
              "mark": ["railL"]},
             {"say": "After the ack, it keeps nothing. In the lab queue, `ack` removes the message from `inFlight`, and the message is gone.",
              "voice": "After the ack, it keeps nothing. In the lab queue, ack removes the message from the in-flight map, and the message is gone.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[LA, "req", 0], [LA, "back", 900, "back"]], "set": {"railL": rail("m2")}},
             {"say": "That makes shared work easy, and it costs three things. A new program cannot read old payments.",
              "mark": ["railL"], "set": {"railL": rail("m2")}, "notes": [["left", "no old payments", "danger"]]},
             {"say": "Nobody can read a day again after a bug fix. And competing consumers lose the order of each account.",
              "mark": ["anna", "ben"], "set": {"railL": rail("m2")}, "notes": [["right", "no replay, no order", "danger"]]},
             {"say": "A log is the other design. It keeps each message, and each reader keeps one number: its place.",
              "mark": ["railL"], "set": {"railL": rail("m2")}, "notes": [["top", "a log keeps each message", "mint"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker for the lab", "27 tests fail, then pass", "Docker for the boxes"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub run_solution run_demo",
             "cd labs",
             "./gradlew :kafka:test --tests 'sfz.msg.l01.*'",
             "27 tests completed, 27 failed",
             "kafka/src/main/kotlin/sfz/msg/l01/MiniQueue.kt",
             "kafka/src/main/java/sfz/msg/l01/OrderCheck.java",
             "kafka/src/main/java/sfz/msg/l01/Exchange.java",
             "... auto-ack turns crashes into lost payments() PASSED",
             "BUILD SUCCESSFUL in 11s",
             "./gradlew :kafka:demo",
             "  -Pmain=sfz.msg.l01.demo.RedeliveryDemo",
             "1 consumer,  auto-ack, crashes   541  0  0  0  459",
             "docker compose -f env/rabbitmq.yml up -d --wait",
             "docker compose -f env/rabbitmq.yml exec rabbitmq bash")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 27 tests failed at first, because the stubs throw.",
              "voice": "On the test Mac, all twenty-seven tests failed at first, because the stubs throw.",
              "line": [2]},
             {"say": "Write the queue in `MiniQueue.kt`: deliver, ack, give back, reject and disconnect. Then write `OrderCheck` and `Exchange`.",
              "voice": "Write the queue in mini queue dot K T: deliver, ack, give back, reject and disconnect. Then write order check and exchange.",
              "line": [3, 4, 5]},
             {"say": "With the reference answer, all 27 tests passed in 11 seconds.",
              "voice": "With the reference answer, all twenty-seven tests passed in eleven seconds.",
              "line": [6, 7]},
             {"say": "Then run the demo, and read the row of auto-ack: 459 payments lost.",
              "voice": "Then run the demo, and read the row of auto-ack: four hundred fifty-nine payments lost.",
              "line": [8, 9, 10]},
             {"say": "For the boxes, start RabbitMQ with Docker, and open a shell in its container.",
              "voice": "For the boxes, start Rabbit M Q with Docker, and open a shell in its container.",
              "line": [11, 12]},
         ]},
        {"part": 5, "title": "Back at the counter, the rails flow",
         "chips": ["Ack last, small prefetch, a DLQ", "Find the repeat by the message id", "A queue forgets each acked message"],
         "show": ALL, "set": {"railL": rail("m1", "m2"), "railR": rail("m1"), "spike": {"slips": ["m-881"]}},
         "callout": ["insight", "Rule", "Ack after the work, and find the repeat by the message id."],
         "code": {"title": "What to look for in your code", "lines": cut("text",
             "autoAck = true",
             "basicConsume(queue, true, ...)")},
         "beats": [
             {"say": "The next morning, Omar rings each payment one time, and the till puts a slip on each rail.",
              "mark": ["till"], "move": [[TL, "req", 0], [TR, "req", 0]]},
             {"say": "Each barista books, then acks. A walk-out books a slip twice, and the ledger finds the repeat by the message id.",
              "mark": ["anna"], "move": [[LA, "req", 0], [LA, "back", 1200, "back"]], "set": {"railL": rail("m2")},
              "notes": [["top", "ack after the work", "mint"]]},
             {"say": "One slip waits on the spike for a person.",
              "mark": ["spike"], "set": {"railL": rail("m2")}},
             {"say": "In your code, look for `autoAck = true`, or a `basicConsume` with true. Each crash of that consumer loses messages.",
              "voice": "In your code, look for auto ack equals true, or a basic consume with true. Each crash of that consumer loses messages.",
              "mark": ["railL"], "line": [0, 1], "set": {"railL": rail("m2")}},
             {"say": "Put an alert on the depth of each DLQ. And ask one more question: where do yesterday's payments live?",
              "voice": "Put an alert on the depth of each D L Q. And ask one more question: where do yesterday's payments live?",
              "mark": ["spike"], "set": {"railL": rail("m2")}, "notes": [["top", "where does history live?", "sand"]]},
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
                if w.lower() not in {"morning", "nothing", "thing", "routing", "setting", "crashing", "binding", "competing"}:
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
    out = ROOT / "content/story/msg-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
