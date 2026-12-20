#!/usr/bin/env python3
"""The story video of repl-08, "Concurrent writes: last write wins, version vectors and CRDTs": writes
content/story/repl-08.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/repl08_stage.py):
the same shop with its tills, the same sync line, the same cards with a copy of the data, and it plays alone.

The plan:
- The place: your card shop has a till in three regions, eu, us and ap. Each till keeps its own copy of payment pay-81723 and of the list of blocked cards, and the tills sync over one line.
- The people: Anna at the eu till, Ben at the us till, and Mia at the ap till.
- The stake: Ben captures pay-81723 at 10:00:00.002, and Mia voids it at 10:00:00.001. Neither till saw the other write, and a rule that keeps only one of them loses a confirmed write with no error.
- Steps 1 to 4 (part 1): the three writes; the clock against what each till knew; a sequence diagram of the authorization that reaches Ben before his capture; Lamport's happened before and concurrent; the four pairs of HappensBeforeDemo, with the laptop an hour apart.
- Steps 5 to 7 (part 2): last write wins keeps the higher clock reading, and the void is gone; the Jepsen test of Riak (1,434 of 2,000 lost on a healthy cluster, 0 with siblings); a server 5 s fast in Cassandra 5.0.9 keeps CAPTURED with no error; where LWW is safe.
- Steps 8 to 11 (part 3): one bookmark for each till on each copy, [(eu, 7), (us, 3)], and the four rules of compare; the D1 to D5 cart of the Dynamo paper (D3 and D4 clash, D5 replaces both through the context); the union that brings a removed card back, and the vector that grows.
- Steps 12 to 15 (part 4): a plain total counts twice; the G-Counter and the PN-Counter; the three properties of the merge and the six merge orders of CrdtDemo (9 payouts); the OR-Set with a tag on each add (card-4417 stays, card-9921 goes); the limits: extra data, and a balance rule that needs agreement.
- Steps 16 and 17: how to do it on your computer (the lab and the demos); the return.
- The first fix that fails: keep the higher clock reading, last write wins. The copies agree, and the void disappears with no error.
- The turn: compare what each copy saw, one bookmark for each till, so a till can tell "replaces" from "clashes"; then a data type that merges in any order keeps each change.
- The real thing: HappensBeforeDemo, LwwRegister.merge, the cqlsh box with USING TIMESTAMP, VectorClock.compare, DynamoKey.put, VectorClockDemo, GCounter.merge, ORSet and CrdtDemo, in code panels.
- The cost or the limit: vectors find a clash, but your code must settle it, and they grow with each writer; CRDTs carry extra data and fit only operations whose order does not matter; a balance that must stay at zero or above needs replicas that agree before they write.
- The return: back at the three tills, each list shows card-4417 and card-5310 after any merge order. In your code, look for read, change and write cycles on one key under last write wins.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from repl08_stage import STAGE, card    # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = ROOT / "brief/gen/runs/repl-08"
LESSON = json.loads((ROOT / "content/lessons/repl-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "vc": (LAB / "solution/kotlin/sfz/repl/l08/VectorClock.kt").read_text(),
    "crdt": (LAB / "solution/kotlin/sfz/repl/l08/Crdts.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && ./gradlew :nosql:test --tests 'sfz.repl.l08.*'",
}
for f in RUN.glob("*.txt"):   # the measured output of this computer (brief/gen/runs/repl-08)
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


A_L, B_L, A_M, B_M = "al", "bl", "am", "bm"   # Anna and Ben to the sync line; Anna and Ben to Mia
BASE = ["tel", "anna", "ben", "la", "lb", "mia", "lc"]
HIDE_M = {A_M: "hide", B_M: "hide"}
PAY = lambda s, mark=None: card("pay-81723", s, mark=mark)          # noqa: E731
START = {"la": PAY("authorized"), "lb": PAY("authorized"), "lc": PAY("none")}
SPLIT_PAY = {"la": PAY("authorized"), "lb": PAY("captured"), "lc": PAY("voided")}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the third region of the lesson text (ap), with its own till and its own copy, on the centre line
things["mia"] = {"kind": "ServiceDesk", "at": [5, -5], "phone": None, "name": "Mia, ap", "tag": "over",
                 "opts": {"sign": "ap till", "skin": "medium", "hair": "#2b211c"}}
things["lc"] = {"kind": "NoteCard", "at": [10, -10], "phone": None, "opts": PAY("none")}
links = json.loads(json.dumps(STAGE["links"]))
links[A_M] = ["anna", "mia", {"heads": "both"}]
links[B_M] = ["ben", "mia", {"heads": "both"}]

SEQ_HB = seq(["Mia, ap", "Anna, eu", "Ben, us"], [
    {"from": "Anna, eu", "to": "Anna, eu", "label": "authorize, 10:00:00.000"},
    {"from": "Anna, eu", "to": "Ben, us", "label": "eu:1 arrives", "kind": "async"},
    {"from": "Ben, us", "to": "Ben, us", "label": "capture"},
    {"from": "Mia, ap", "to": "Mia, ap", "label": "void, 10:00:00.001"},
], label="Happened before: the authorization reaches Ben before his capture; Mia hears of neither write")

STORY = {
    "slug": "repl-08", "lesson": "repl-08", "section": 0,
    "title": "Three tills, one payment: tell a clash from a replacement",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"] + " Later Mia's till, signed ap, stands at the front on the centre line, with a third card.",
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: concurrent means that neither knew the other
        {"part": 0, "title": "Three tills keep three copies of one payment",
         "chips": ["Three regions: `eu`, `us`, `ap`", "One payment, a copy at each till", "Two writes can clash"],
         "show": BASE, "set": START, "links": HIDE_M,
         "beats": [
             {"say": "Your card shop has a till in three regions. Each till keeps its own copy of payment pay-81723.",
              "voice": "Your card shop has a till in three regions. Each till keeps its own copy of payment pay eight one seven two three.",
              "mark": ["la", "lb"], "notes": [["top", "one payment, three copies", "sand"]]},
             {"say": "Anna works the till in eu, Ben the till in us, and Mia the till in ap.",
              "voice": "Anna works the till in E U, Ben the till in U S, and Mia the till in A P.",
              "mark": ["mia"], "notes": [["left", "Anna: eu", "sand"], ["right", "Ben: us", "sand"]]},
             {"say": "Each till takes writes at once, and then sends them to the others over the sync line.",
              "mark": ["tel"], "move": [[A_L, "msg", 0], [B_L, "msg", 600, "back"]],
              "notes": [["top", "write first, sync later", "plain"]]},
             {"say": "In the code, each till is a replica: one copy of the data that takes writes.",
              "mark": ["anna", "ben"], "notes": [["top", "a till is a replica", "sand"]]},
             {"say": "A shop first authorizes a payment, and the bank sets the money aside. Later it captures the payment, and the money moves.",
              "mark": ["la"], "notes": [["left", "authorize, then capture", "plain"]]},
             {"say": "A void cancels a payment before the capture. What if a capture and a void meet?",
              "mark": ["lc"], "notes": [["top", "a void cancels it", "plain"]]},
         ]},
        {"part": 0, "title": "Two writes one millisecond apart, and both confirmed",
         "chips": ["Capture at `10:00:00.002`", "Void at `10:00:00.001`", "One of them must go"],
         "show": BASE, "set": START, "links": HIDE_M,
         "beats": [
             {"say": "At 10:00:00.000, Anna authorizes the payment.",
              "voice": "At ten o'clock exactly, Anna authorizes the payment.",
              "mark": ["anna"], "move": [[A_L, "write", 0]], "notes": [["left", "10:00:00.000 authorize", "plain"]]},
             {"say": "The authorization reaches Ben. At 10:00:00.002, Ben captures the payment.",
              "voice": "The authorization reaches Ben. At two milliseconds past ten, Ben captures the payment.",
              "mark": ["ben"], "set": {"lb": PAY("captured")}, "move": [[A_L, "msg", 0], [B_L, "msg", 500, "back"]],
              "notes": [["right", "10:00:00.002 capture", "plain"]]},
             {"say": "Mia heard of neither write. At 10:00:00.001, she voids the payment.",
              "voice": "Mia heard of neither write. At one millisecond past ten, she voids the payment.",
              "mark": ["mia"], "set": SPLIT_PAY, "notes": [["top", "10:00:00.001 void", "plain"]]},
             {"say": "Each till confirmed its write. By the clock, all three writes are within 2 milliseconds.",
              "voice": "Each till confirmed its write. By the clock, all three writes are within two milliseconds.",
              "mark": ["la", "lb"], "set": SPLIT_PAY, "notes": [["top", "all within 2 ms", "plain"]]},
             {"say": "Make a guess: which write came first, and which write can replace another?",
              "mark": ["tel"], "set": SPLIT_PAY},
         ]},
        {"part": 0, "title": "The clock does not say who knew whom",
         "chips": ["A happens before B", "B's writer knew A", "Concurrent: neither knew"],
         "flat": {"svg": SEQ_HB},
         "beats": [
             {"say": "Here is the order, from top to bottom. Anna authorizes the payment.",
              "n": 1, "hi": ["m0"]},
             {"say": "A message carries her write to Ben. Then Ben captures, so his capture builds on the authorization.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "Mia voids, but no message reached her. Her void and Ben's capture each hold something that the other does not have.",
              "voice": "Mia voids, but no message reached her. Her void and Ben's capture each hold something that the other does not have.",
              "n": 4, "hi": ["m3"]},
             {"say": "Leslie Lamport named this relation in 1978: happened before. A happens before B when the writer of B knew about A.",
              "voice": "Leslie Lamport named this relation in nineteen seventy-eight: happened before. A happens before B when the writer of B knew about A.",
              "n": 4, "hi": ["m1"]},
             {"say": "Two writes are concurrent when neither happened before the other. The capture and the void are concurrent.",
              "n": 4, "hi": ["m2", "m3"]},
         ]},
        {"part": 0, "title": "An hour apart can still be concurrent",
         "chips": ["`HappensBeforeDemo`", "2 ms apart: ordered", "60 min apart: concurrent"],
         "flat": {"code": {"title": "Output of HappensBeforeDemo", "lines": cut("run_HappensBeforeDemo",
             "eu:1 (authorize pay-81723, 10:00:00.000) vs us:1 ...",
             "    clock gap +2 ms: happens before: us:1 saw it",
             "us:1 (capture pay-81723, 10:00:00.002) vs ap:1 ...",
             "    clock gap -1 ms: CONCURRENT: neither saw the other",
             "eu:1 (authorize pay-81723, 10:00:00.000) vs ap:1 ...",
             "    clock gap +1 ms: CONCURRENT: neither saw the other",
             "laptop:1 (M-0042 payout account, 09:00:00.000) vs eu:2 ...",
             "    clock gap +60 min: CONCURRENT: neither saw the other")}},
         "beats": [
             {"say": "The lab demo gives each write the set of writes that its writer saw. Then it compares four pairs.",
              "line": [0, 1]},
             {"say": "The authorization and the capture are 2 milliseconds apart, and they are ordered. The capture can replace the authorization.",
              "voice": "The authorization and the capture are two milliseconds apart, and they are ordered. The capture can replace the authorization.",
              "line": [0, 1]},
             {"say": "The capture and the void are 1 millisecond apart, and they are concurrent.",
              "voice": "The capture and the void are one millisecond apart, and they are concurrent.",
              "line": [2, 3]},
             {"say": "A laptop edits the payout account of shop M-0042 offline. The office edits it an hour later, and they are concurrent too.",
              "voice": "A laptop edits the payout account of shop M zero zero four two offline. The office edits it an hour later, and they are concurrent too.",
              "line": [6, 7]},
             {"say": "The clock gap predicts none of the four results. So which write does a store keep when two writes are concurrent?",
              "line": [1, 3, 5, 7]},
         ]},
        # ================= part 2: last write wins
        {"part": 1, "title": "The higher clock wins, and the void is gone",
         "chips": ["Last write wins (LWW)", "The copies end up equal", "A confirmed write lost, no error"],
         "show": BASE, "set": SPLIT_PAY,
         "code": {"title": "Crdts.kt", "lines": cut("crdt",
             "data class LwwRegister(val value: String?,",
             "    val timestamp: Long, val node: String) {",
             "fun merge(other: LwwRegister): LwwRegister {",
             "  return when {",
             "    other.timestamp > timestamp -> other",
             "    other.timestamp < timestamp -> this",
             "    else -> if (other.node > node) other ...",
             "  }")},
         "beats": [
             {"say": "The easy rule keeps the write with the higher clock value on each till. This rule is last write wins, or LWW.",
              "voice": "The easy rule keeps the write with the higher clock value on each till. This rule is last write wins, or L W W.",
              "mark": ["tel"], "line": [4, 5], "notes": [["top", "last write wins (LWW)", "sand"]]},
             {"say": "The tills sync. The capture says 10:00:00.002, and the void says 10:00:00.001, so the capture wins everywhere.",
              "voice": "The tills sync. The capture says two milliseconds past ten, and the void says one, so the capture wins everywhere.",
              "mark": ["lc"], "move": [[B_L, "msg", 0], [B_M, "msg", 300]],
              "set": {"la": PAY("captured"), "lb": PAY("captured"), "lc": PAY("captured", mark="bad")},
              "links": {A_M: "hide"}, "notes": [["top", "the void is gone", "danger"]]},
             {"say": "All three copies are now equal. But Mia confirmed the void, and no till reports an error.",
              "mark": ["mia"], "set": {"la": PAY("captured"), "lb": PAY("captured"), "lc": PAY("captured", mark="bad")},
              "links": {A_M: "hide"}},
             {"say": "For two concurrent writes, last means only that one clock showed a higher value. In the lab, a tie goes to the higher node name.",
              "mark": ["ben"], "line": [6], "set": {"la": PAY("captured"), "lb": PAY("captured"), "lc": PAY("captured", mark="bad")},
              "links": {A_M: "hide"}},
             {"say": "Cassandra settles each column this way. How many writes can such a rule lose?",
              "voice": "Cassandra settles each column this way. How many writes can such a rule lose?",
              "mark": ["tel"], "set": {"la": PAY("captured"), "lb": PAY("captured"), "lc": PAY("captured", mark="bad")},
              "links": {A_M: "hide"}},
         ]},
        {"part": 1, "title": "Riak with LWW lost most confirmed adds",
         "chips": ["Jepsen, 2013", "Healthy cluster: 71.7% lost", "R + W > N did not help"],
         "show": BASE, "set": START, "links": HIDE_M,
         "code": {"title": "Jepsen test of Riak, 2013", "lines": cut("text",
             "Riak setting | Confirmed | Lost",
             "LWW, healthy cluster | 2,000 | 1,434 (71.7%)",
             "LWW, network partition | 1,985 | ...",
             "... 1,815 (91.4%)",
             "LWW, strict quorums | 1,971 | 1,807 (91.7%)",
             "siblings, merged as a set | 1,948 | 0")},
         "beats": [
             {"say": "In 2013, Kyle Kingsbury tested Riak, a store built on the Dynamo design. Each client read a set, added a number, and wrote the set back.",
              "voice": "In twenty thirteen, Kyle Kingsbury tested Riak, a store built on the Dynamo design. Each client read a set, added a number, and wrote the set back.",
              "mark": ["la", "lb"], "move": [[A_L, "write", 0], [B_L, "write", 300]], "line": [0]},
             {"say": "Make a guess: on a healthy cluster with LWW, how many of 2,000 confirmed adds were lost?",
              "voice": "Make a guess: on a healthy cluster with L W W, how many of two thousand confirmed adds were lost?",
              "mark": ["tel"]},
             {"say": "1,434 of 2,000 were lost: 71.7 percent.",
              "voice": "One thousand four hundred thirty-four of two thousand were lost: seventy-one point seven percent.",
              "mark": ["la", "lb"], "line": [1], "notes": [["top", "1,434 of 2,000 lost", "danger"]]},
             {"say": "The clocks were fine. Concurrent read, change and write cycles on one key were enough.",
              "mark": ["la", "lb"], "line": [1], "notes": [["top", "1,434 of 2,000 lost", "danger"]]},
             {"say": "With a network partition, LWW lost 91.4 percent. Strict quorums lost 91.7 percent, so R plus W greater than N did not help.",
              "voice": "With a network partition, L W W lost ninety-one point four percent. Strict quorums lost ninety-one point seven percent, so R plus W greater than N did not help.",
              "mark": ["tel"], "line": [2, 3, 4], "notes": [["top", "quorums: 91.7% lost", "danger"]]},
             {"say": "With siblings merged as a set, the test lost 0 of 1,948 confirmed adds.",
              "voice": "With siblings merged as a set, the test lost zero of one thousand nine hundred forty-eight confirmed adds.",
              "mark": ["la", "lb"], "line": [5], "notes": [["top", "siblings: 0 lost", "mint"]]},
         ]},
        {"part": 1, "title": "A clock five seconds fast wins each clash",
         "chips": ["`USING TIMESTAMP` in Cassandra 5.0.9", "Capture stamped 10:00:05", "The later void loses"],
         "show": BASE, "set": dict(START, la=PAY("authorized"), lb=PAY("authorized")), "links": HIDE_M,
         "code": {"title": "cqlsh, Cassandra 5.0.9", "lines": cut("box2",
             "UPDATE payments.payment_status ...",
             "  ...USING TIMESTAMP 1794045605000000",
             "  ...SET status = 'CAPTURED' ...",
             "  ...USING TIMESTAMP 1794045602000000",
             "  ...SET status = 'VOIDED' ...",
             "  pay-81723 | CAPTURED |  1794045605000000",
             "  pay-81723 | REFUNDED |  1797779256145871")},
         "beats": [
             {"say": "A skewed clock makes it worse. Now LWW can drop a write that is not concurrent at all.",
              "voice": "A skewed clock makes it worse. Now L W W can drop a write that is not concurrent at all.",
              "mark": ["tel"], "notes": [["top", "a skewed clock", "danger"]]},
             {"say": "Ben's server runs 5 seconds fast. He captures at 10:00:00 real time, and his write gets the stamp 10:00:05.",
              "voice": "Ben's server runs five seconds fast. He captures at ten o'clock real time, and his write gets the stamp of five seconds past ten.",
              "mark": ["ben"], "line": [0, 1, 2], "set": {"lb": PAY("captured")}, "move": [[B_L, "write", 0]],
              "notes": [["right", "5 s fast: 10:00:05", "danger"]]},
             {"say": "Anna's clock is correct. She voids the payment 2 seconds later, with the stamp 10:00:02.",
              "voice": "Anna's clock is correct. She voids the payment two seconds later, with the stamp of two seconds past ten.",
              "mark": ["anna"], "line": [3, 4], "set": {"lb": PAY("captured"), "la": PAY("voided")}, "move": [[A_L, "write", 0]],
              "notes": [["left", "correct clock: 10:00:02", "plain"]]},
             {"say": "Cassandra kept CAPTURED, with the timestamp of Ben's server. Both statements returned no error.",
              "voice": "Cassandra kept captured, with the timestamp of Ben's server. Both statements returned no error.",
              "mark": ["la"], "line": [5], "set": {"lb": PAY("captured"), "la": PAY("captured", mark="bad")},
              "move": [[B_L, "msg", 0], [A_L, "msg", 500, "back"]], "notes": [["left", "the void lost", "danger"]]},
             {"say": "The Java driver, version 4.17, makes the timestamp on the client by default. So a fast client clock wins each clash.",
              "voice": "The Java driver, version four point one seven, makes the timestamp on the client by default. So a fast client clock wins each clash.",
              "mark": ["ben"], "set": {"lb": PAY("captured"), "la": PAY("captured", mark="bad")}},
             {"say": "A third write with no timestamp got the current time, and it won. So how can a till see a clash?",
              "mark": ["tel"], "line": [6], "set": {"lb": PAY("captured"), "la": PAY("captured", mark="bad")},
              "notes": [["top", "no timestamp: the current time", "danger"]]},
         ]},
        # ================= part 3: version vectors
        {"part": 2, "title": "One bookmark for each till on each copy",
         "chips": ["`[(eu, 7), (us, 3)]`", "Compare entry by entry", "A missing node is 0"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("blocked", "card-4417", "eu 7, us 3"), "lb": card("blocked", "card-5310"), "lc": card("blocked", "card-4417")},
         "code": {"title": "VectorClock.kt", "lines": cut("vc",
             "for (node in counters.keys + ...",
             "    ...other.counters.keys) {",
             "if (this[node] < other[node]) smaller = true",
             "if (this[node] > other[node]) bigger = true",
             "}",
             "smaller && bigger -> Order.CONCURRENT",
             "smaller -> Order.BEFORE",
             "bigger -> Order.AFTER")},
         "beats": [
             {"say": "Now each till numbers its own writes: 1, 2, 3. Each copy of the list of blocked cards keeps one bookmark for each till.",
              "voice": "Now each till numbers its own writes: one, two, three. Each copy of the list of blocked cards keeps one bookmark for each till.",
              "mark": ["la"], "notes": [["top", "a bookmark for each till", "sand"]]},
             {"say": "A bookmark says how far the copy has read. Anna's copy shows eu 7 and us 3.",
              "voice": "A bookmark says how far the copy has read. Anna's copy shows E U seven and U S three.",
              "mark": ["la"], "notes": [["left", "[(eu, 7), (us, 3)]", "plain"]]},
             {"say": "A copy that saw the seventh write of eu also saw the six before it. So one number for each till is enough.",
              "voice": "A copy that saw the seventh write of E U also saw the six before it. So one number for each till is enough.",
              "mark": ["la"]},
             {"say": "In the code, the bookmarks are a version vector. A till that takes a write adds 1 to its own entry.",
              "voice": "In the code, the bookmarks are a version vector. A till that takes a write adds one to its own entry.",
              "mark": ["anna"], "notes": [["top", "bookmarks: a version vector", "sand"]]},
             {"say": "Compare two vectors entry by entry, and count a till that is not there as 0. If each entry of A is at most that of B, then B saw A.",
              "voice": "Compare two vectors entry by entry, and count a till that is not there as zero. If each entry of A is at most that of B, then B saw A.",
              "mark": ["la", "lb"], "line": [0, 1, 2, 5]},
             {"say": "If each vector is bigger somewhere, the copies clash: they are concurrent.",
              "mark": ["la", "lb"], "line": [4], "notes": [["top", "each ahead once: a clash", "danger"]]},
         ]},
        {"part": 2, "title": "D3 and D4 clash, so Dynamo keeps both",
         "chips": ["The Dynamo paper", "D3 and D4: siblings", "The client must merge"],
         "flat": {"code": {"title": "Output of VectorClockDemo", "lines": cut("run_VectorClockDemo",
             "D1 written by Sx            [(Sx, 1)]",
             "D2 written by Sx            [(Sx, 2)]   ...",
             "D3 written by Sy (read D2)  [(Sx, 2), (Sy, 1)]",
             "D4 written by Sz (read D2)  [(Sx, 2), (Sz, 1)]",
             "D3 vs D4: CONCURRENT: neither saw the other, keep both",
             "a client reads both, merges the carts, ...",
             "  ...sends context [(Sx, 2), (Sy, 1), (Sz, 1)]",
             "D5 written by Sx            [(Sx, 3), (Sy, 1), (Sz, 1)]",
             "D3 vs D5: BEFORE: the second one saw it, drop it",
             "D4 vs D5: BEFORE: the second one saw it, drop it")}},
         "beats": [
             {"say": "The Dynamo paper tells it with a shopping cart and three servers. Server Sx writes D1, then D2.",
              "voice": "The Dynamo paper tells it with a shopping cart and three servers. Server S X writes D one, then D two.",
              "line": [0, 1]},
             {"say": "A write of D2 through server Sy gives D3. Another client reads D2 and writes through Sz, and that gives D4.",
              "voice": "A write of D two through server S Y gives D three. Another client reads D two and writes through S Z, and that gives D four.",
              "line": [2, 3]},
             {"say": "D3 is bigger on Sy, and D4 is bigger on Sz. Neither saw the other, so Dynamo keeps both as siblings.",
              "voice": "D three is bigger on S Y, and D four is bigger on S Z. Neither saw the other, so Dynamo keeps both as siblings.",
              "line": [4]},
             {"say": "The next read returns both carts. The client merges them and sends the context: the merged vector of what it read.",
              "line": [5, 6]},
             {"say": "So D5 gets `[(Sx, 3), (Sy, 1), (Sz, 1)]`. It is at least as big as both siblings, and it replaces them.",
              "voice": "So D five gets S X three, S Y one and S Z one. It is at least as big as both siblings, and it replaces them.",
              "line": [7, 8, 9]},
         ]},
        {"part": 2, "title": "The write starts from what the client read",
         "chips": ["`DynamoKey.put`", "`context.increment(node)`", "Siblings stay until a merge"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("blocked", "card-4417", "eu 7, us 3"), "lb": card("blocked", "card-5310"), "lc": card("blocked", "card-4417")},
         "code": {"title": "VectorClock.kt", "lines": cut("vc",
             "fun put(value: String, context: VectorClock,",
             "  node: String): Version {",
             "  val written = Version(value,",
             "    context.increment(node))",
             "  versions = prune(versions + written)",
             "  return written",
             "}")},
         "beats": [
             {"say": "Back at the tills, Anna takes a write. She starts from the vector of the copy that the client read.",
              "mark": ["anna"], "line": [0, 1], "move": [[A_L, "write", 0]]},
             {"say": "Then she adds 1 to her own entry: `context.increment(node)`.",
              "voice": "Then she adds one to her own entry: context dot increment of node.",
              "mark": ["la"], "line": [2, 3], "set": {"la": card("blocked", "card-4417", "eu 8, us 3")},
              "notes": [["left", "eu 7 becomes eu 8", "plain"]]},
             {"say": "`prune` drops each version that the new one saw. A concurrent version stays next to it as a sibling.",
              "voice": "Prune drops each version that the new one saw. A concurrent version stays next to it as a sibling.",
              "mark": ["la", "lb"], "line": [4], "set": {"la": card("blocked", "card-4417", "eu 8, us 3")},
              "move": [[A_L, "msg", 0], [B_L, "msg", 400, "back"]]},
             {"say": "So vectors notice a clash. But a clash is not a fix: your code must still settle it.",
              "mark": ["ben"], "line": [5], "set": {"la": card("blocked", "card-4417", "eu 8, us 3")},
              "notes": [["top", "a clash needs a merge", "danger"]]},
         ]},
        {"part": 2, "title": "A union brings a removed card back",
         "chips": ["Merge siblings as a union", "\"Deleted items can resurface\"", "Vectors grow with each writer"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("blocked", "card-5310"), "lb": card("blocked", "card-4417", "card-5310"), "lc": card("blocked")},
         "beats": [
             {"say": "Anna removes card-4417 from her list. Ben's copy still has it, and the two copies clash.",
              "voice": "Anna removes card four four one seven from her list. Ben's copy still has it, and the two copies clash.",
              "mark": ["la"], "notes": [["left", "card-4417 removed", "plain"]]},
             {"say": "The easy merge is a union of the two lists. The union puts card-4417 back on both lists.",
              "voice": "The easy merge is a union of the two lists. The union puts card four four one seven back on both lists.",
              "mark": ["la"], "move": [[A_L, "msg", 0], [B_L, "msg", 0]],
              "set": {"la": card("blocked", "card-4417", "card-5310", mark="bad"), "lb": card("blocked", "card-4417", "card-5310")},
              "notes": [["left", "card-4417 is back", "danger"]]},
             {"say": "The Dynamo paper warns about it: deleted items can resurface. A union cannot tell a removed card from a card that nobody added.",
              "mark": ["lb"], "set": {"la": card("blocked", "card-4417", "card-5310", mark="bad"), "lb": card("blocked", "card-4417", "card-5310")},
              "notes": [["top", "deleted items can resurface", "danger"]]},
             {"say": "Vectors also grow with each node that takes writes. Dynamo cuts a vector at a threshold of about 10 pairs.",
              "voice": "Vectors also grow with each node that takes writes. Dynamo cuts a vector at a threshold of about ten pairs.",
              "mark": ["tel"], "set": {"la": card("blocked", "card-4417", "card-5310", mark="bad"), "lb": card("blocked", "card-4417", "card-5310")},
              "notes": [["top", "cut at about 10 pairs", "plain"]]},
             {"say": "Can a list merge itself, with no lost write and no card that comes back?",
              "mark": ["la", "lb"], "set": {"la": card("blocked", "card-4417", "card-5310", mark="bad"), "lb": card("blocked", "card-4417", "card-5310")}},
         ]},
        # ================= part 4: CRDTs
        {"part": 3, "title": "Each till adds only to its own slot",
         "chips": ["G-Counter: one slot per region", "Merge: the bigger number", "Add the totals: count twice"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("payouts", "eu 6"), "lb": card("payouts", "us 9"), "lc": card("payouts", "ap 4")},
         "code": {"title": "Crdts.kt", "lines": cut("crdt",
             "fun merge(other: GCounter): GCounter {",
             "val replicas = slots.keys + other.slots.keys",
             "  return GCounter(replicas.associateWith {",
             "    maxOf(slots[it] ?: 0, ...",
             "      ...other.slots[it] ?: 0) })",
             "}",
             "val value: Long get() = slots.values.sum()")},
         "beats": [
             {"say": "Now the tills count the pending payouts of shop M-0042, while the sync line is down.",
              "voice": "Now the tills count the pending payouts of shop M zero zero four two, while the sync line is down.",
              "mark": ["tel"], "links": dict(HIDE_M, **{A_L: "dashed", B_L: "dashed"}), "notes": [["top", "the line is down", "danger"]]},
             {"say": "Anna sees 6 payouts, Ben sees 9, and Mia sees 4. First try: each till keeps one total, and a merge adds the totals.",
              "voice": "Anna sees six payouts, Ben sees nine, and Mia sees four. First try: each till keeps one total, and a merge adds the totals.",
              "mark": ["la", "lb"], "links": dict(HIDE_M, **{A_L: "dashed", B_L: "dashed"})},
             {"say": "That counts twice. After Anna adds the total of Ben, the next sync adds the payouts of Ben again.",
              "mark": ["la"], "move": [[A_L, "msg", 0], [B_L, "msg", 0]], "notes": [["top", "added totals: counted twice", "danger"]]},
             {"say": "The fix: each till owns one slot and adds only to its own slot. The value is the sum of the slots.",
              "mark": ["lb"], "line": [6], "set": {"la": card("payouts", "eu 8", "us 0"), "lb": card("payouts", "eu 5", "us 4")},
              "notes": [["top", "one slot for each till", "mint"]]},
             {"say": "A merge takes the bigger number in each slot. A slot only grows, so the bigger number is the newer one.",
              "mark": ["la", "lb"], "line": [0, 1, 2, 3, 4], "set": {"la": card("payouts", "eu 8", "us 4"), "lb": card("payouts", "eu 8", "us 4")},
              "move": [[A_L, "msg", 0], [B_L, "msg", 0]]},
             {"say": "This is a G-Counter, a grow-only counter. For payouts that go out too, keep two of them: a PN-Counter.",
              "voice": "This is a G counter, a grow-only counter. For payouts that go out too, keep two of them: a P N counter.",
              "mark": ["la", "lb"], "set": {"la": card("payouts", "eu 8", "us 4"), "lb": card("payouts", "eu 8", "us 4")},
              "notes": [["top", "G-Counter, PN-Counter", "sand"]]},
         ]},
        {"part": 3, "title": "Six merge orders give the same 9 payouts",
         "chips": ["`CrdtDemo`, three regions cut off", "5 + 3 - 2 + 4 - 1 = 9", "Order, grouping, twice: no effect"],
         "show": BASE,
         "set": {"la": card("payouts", "eu 6"), "lb": card("payouts", "us 9"), "lc": card("payouts", "ap 4")},
         "code": {"title": "Output of CrdtDemo", "lines": cut("run_CrdtDemo",
             "eu sees pending payouts = 6",
             "us sees pending payouts = 9",
             "ap sees pending payouts = 4",
             "merge eu + us + ap -> pending payouts = 9",
             "merge eu + ap + us -> pending payouts = 9",
             "merge us + eu + ap -> pending payouts = 9",
             "merge ap + us + eu -> pending payouts = 9")},
         "beats": [
             {"say": "Why does the bigger number work? The merge has three properties.",
              "mark": ["tel"]},
             {"say": "The order does not matter, the groups do not matter, and a merge done twice changes nothing.",
              "mark": ["la", "lb"], "move": [[A_M, "msg", 0], [B_M, "msg", 300], [A_L, "msg", 600]]},
             {"say": "So the tills can swap copies by any path, as often as they like, and end up equal. In the code, such a type is a CRDT.",
              "voice": "So the tills can swap copies by any path, as often as they like, and end up equal. In the code, such a type is a C R D T.",
              "mark": ["lc"], "notes": [["top", "CRDT: merges in any order", "sand"]]},
             {"say": "CRDT means conflict-free replicated data type. The lab demo cuts the three regions apart: they see 6, 9 and 4.",
              "voice": "C R D T means conflict-free replicated data type. The lab demo cuts the three regions apart: they see six, nine and four.",
              "mark": ["la", "lb"], "line": [0, 1, 2]},
             {"say": "Make a guess: what do the six merge orders give? On the test Mac, each order gave 9 pending payouts.",
              "voice": "Make a guess: what do the six merge orders give? On the test Mac, each order gave nine pending payouts.",
              "mark": ["lc"], "line": [3, 4, 5, 6],
              "set": {"la": card("payouts", "9", mark="ok"), "lb": card("payouts", "9", mark="ok"), "lc": card("payouts", "9", mark="ok")},
              "move": [[A_M, "msg", 0], [B_M, "msg", 0]], "notes": [["top", "9 in each order", "mint"]]},
         ]},
        {"part": 3, "title": "A tag on each add keeps the right cards",
         "chips": ["OR-Set: observed-remove set", "`card-4417` keeps `us:1`", "`card-9921` loses its only tag"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("blocked", "card-9921"), "lb": card("blocked", "card-4417", "card-5310", "card-9921"), "lc": card("blocked", "card-4417")},
         "code": {"title": "Crdts.kt", "lines": cut("crdt",
             "fun remove(element: String): ORSet {",
             "  return copy(removed = removed +",
             "    adds[element].orEmpty())",
             "}",
             "adds.filterValues { tags ->",
             "  tags.any { it !in removed } }.keys")},
         "beats": [
             {"say": "Sets need more, because a union brings removed items back. So each add gets a tag, such as `us:1`.",
              "voice": "Sets need more, because a union brings removed items back. So each add gets a tag, such as U S one.",
              "mark": ["lb"], "notes": [["right", "each add: a tag", "plain"]]},
             {"say": "A remove records the tags of the card that it saw, and only those. This set is an OR-Set, an observed-remove set.",
              "voice": "A remove records the tags of the card that it saw, and only those. This set is an O R set, an observed-remove set.",
              "mark": ["la"], "line": [0, 1, 2], "notes": [["top", "OR-Set: remove what you saw", "sand"]]},
             {"say": "Anna removes card-4417, so its tag `eu:1` goes. Ben adds card-4417 again with the tag `us:1`, and he blocks card-5310.",
              "voice": "Anna removes card four four one seven, so its tag E U one goes. Ben adds it again with the tag U S one, and he blocks card five three one zero.",
              "mark": ["lb"], "move": [[B_L, "write", 0]], "notes": [["right", "card-4417 again: us:1", "plain"]]},
             {"say": "Mia removes card-9921. A card stays in the set while it has a tag that nobody removed.",
              "voice": "Mia removes card nine nine two one. A card stays in the set while it has a tag that nobody removed.",
              "mark": ["lc"], "line": [4, 5]},
             {"say": "All six merge orders gave card-4417 and card-5310. Anna never saw the tag `us:1`, so card-4417 stays blocked.",
              "voice": "All six merge orders gave card four four one seven and card five three one zero. Anna never saw the tag U S one, so that card stays blocked.",
              "mark": ["la", "lb"], "move": [[A_L, "msg", 0], [B_L, "msg", 0], [A_M, "msg", 300], [B_M, "msg", 300]],
              "links": {A_M: "solid", B_M: "solid"},
              "set": {"la": card("blocked", "card-4417", "card-5310", mark="ok"), "lb": card("blocked", "card-4417", "card-5310", mark="ok"),
                      "lc": card("blocked", "card-4417", "card-5310", mark="ok")},
              "notes": [["top", "same cards in each order", "mint"]]},
         ]},
        {"part": 3, "title": "A balance rule cannot merge",
         "chips": ["A slot per replica, a tag per add", "Only order-free operations", "600 + 600 from 1,000"],
         "show": BASE, "links": HIDE_M,
         "set": {"la": card("balance", "1,000"), "lb": card("balance", "1,000"), "lc": card("balance", "1,000")},
         "beats": [
             {"say": "CRDTs have limits. The extra data grows: a slot for each replica, and a tag for each add.",
              "voice": "C R D Ts have limits. The extra data grows: a slot for each replica, and a tag for each add.",
              "mark": ["lb"], "notes": [["top", "extra data grows", "plain"]]},
             {"say": "And they fit only operations whose order does not matter. A balance that never goes below zero is not one.",
              "mark": ["la"]},
             {"say": "The balance is 1,000. Anna approves 600, and Ben approves 600, while the line is down.",
              "voice": "The balance is one thousand. Anna approves six hundred, and Ben approves six hundred, while the line is down.",
              "mark": ["anna", "ben"], "move": [[A_L, "write", 0], [B_L, "write", 0]],
              "set": {"la": card("balance", "400"), "lb": card("balance", "400")},
              "links": dict(HIDE_M, **{A_L: "dashed", B_L: "dashed"}),
              "notes": [["left", "approve 600", "plain"], ["right", "approve 600", "plain"]]},
             {"say": "Each till is right about its own copy, but together they pay out 1,200. That rule needs replicas that agree before they write.",
              "voice": "Each till is right about its own copy, but together they pay out one thousand two hundred. That rule needs replicas that agree before they write.",
              "mark": ["tel"], "set": {"la": card("balance", "400", mark="bad"), "lb": card("balance", "400", mark="bad")},
              "notes": [["top", "agree before the write", "danger"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, no Docker", "10 tests fail, then pass", "Write the merges yourself"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stubTest run_solutionTest run_CrdtDemo box4",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.repl.l08.*'",
             "10 tests completed, 10 failed",
             "nosql/src/main/kotlin/sfz/repl/l08/VectorClock.kt",
             "nosql/src/main/kotlin/sfz/repl/l08/Crdts.kt",
             "CrdtTest > random edits on three replicas converge ...",
             "  ...whatever order the merges happen in() PASSED",
             "BUILD SUCCESSFUL in 2s",
             "./gradlew :nosql:demo -Pmain=sfz.repl.l08.demo.CrdtDemoKt",
             "merge ap + us + eu -> blocked cards = [card-4417, card-5310]")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 10 tests failed at first.",
              "voice": "On the test Mac, all ten tests failed at first.",
              "line": [2]},
             {"say": "In `VectorClock.kt`, write `compare`, `merge` and `put`. In `Crdts.kt`, write the three merges and the OR-Set.",
              "voice": "In vector clock dot K T, write compare, merge and put. In C R D Ts dot K T, write the three merges and the O R set.",
              "line": [3, 4]},
             {"say": "With the reference answer, all 10 tests passed in 2 seconds. The last test merges random edits on three replicas in all six orders.",
              "voice": "With the reference answer, all ten tests passed in two seconds. The last test merges random edits on three replicas in all six orders.",
              "line": [5, 6, 7]},
             {"say": "Last, run `CrdtDemo`, and read the six merge orders that it prints.",
              "voice": "Last, run C R D T demo, and read the six merge orders that it prints.",
              "line": [8, 9]},
         ]},
        {"part": 3, "title": "Back at the tills, the lists agree",
         "chips": ["LWW, vectors or a CRDT", "Choose by the data", "Read, change, write under LWW"],
         "show": BASE,
         "set": {"la": card("blocked", "card-4417", "card-5310", mark="ok"), "lb": card("blocked", "card-4417", "card-5310", mark="ok"),
                 "lc": card("blocked", "card-4417", "card-5310", mark="ok")},
         "beats": [
             {"say": "Back at the three tills. The line comes back, the copies merge in any order, and each list shows the same two cards.",
              "mark": ["la", "lb"], "move": [[A_L, "msg", 0], [B_L, "msg", 300], [A_M, "msg", 600], [B_M, "msg", 900]],
              "notes": [["top", "the lists agree", "mint"]]},
             {"say": "The clock never decided a clash. What each till saw decided it.",
              "mark": ["tel"]},
             {"say": "Keep LWW for keys that you write once, such as a new record with a fresh random id. Keep counters and flags in CRDTs or in rows with one writer.",
              "voice": "Keep last write wins for keys that you write once, such as a new record with a fresh random id. Keep counters and flags in C R D Ts or in rows with one writer.",
              "mark": ["lc"], "notes": [["left", "counters: CRDTs", "plain"], ["right", "write-once: LWW", "plain"]]},
             {"say": "Give a balance rule to a store that agrees before it writes.",
              "mark": ["anna", "ben"], "notes": [["top", "balances: agree first", "mint"]]},
             {"say": "In your code, look for read, change and write cycles on one key. Under last write wins, each one can lose a write.",
              "mark": ["la"], "notes": [["top", "read, change, write?", "sand"]]},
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
                if w.lower() not in {"nothing", "thing", "setting", "something", "pending", "shopping", "sibling"}:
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
    out = ROOT / "content/story/repl-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
