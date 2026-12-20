#!/usr/bin/env python3
"""The story video of msg-12, "A lighter log: Redis pub/sub and Streams": writes content/story/msg-12.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg12_stage.py): the same coffee shop, the same
people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop at the morning rush. The barista calls out each drink, and three settlement workers add each payment to the payout of its shop.
- The people: Anna, Ben and Nina, the settlement workers w1, w2 and w3, and a customer who listens (not named).
- The stake: the customer leaves, the third call returns 0, and the order p-983 is gone. Later, a worker crashes in the middle of a batch, and its payments must not be lost or settled two times.
- Steps 1 to 4 (part 1): the call (PUBLISH to a channel) reaches the listeners of that moment and keeps nothing: 1, 1, then 0; a sequence diagram of subscribe, publish, kill and publish to nobody; at-most-once; a slow listener is cut off at 32 MB; pub/sub fits a status screen, not a payout.
- Steps 5 to 8 (part 2): the notebook (a stream in one key): XADD and its IDs, reads that delete nothing (XRANGE, XREAD, XREAD BLOCK), the bookmark (the last ID), XTRIM, and the limits next to a Kafka partition (one key, memory, appendonly no).
- Steps 9 to 12 (part 3): a consumer group: each line to one worker, initials (the pending entries list), a sequence diagram of the reads, nil and XACK; XPENDING, a read with 0, a crash, at-least-once, and the settle method of the lab.
- Steps 13 to 16 (part 4): XAUTOCLAIM after an idle time (CrashRecoveryDemo: 0 at once, 3 after 1.1 s, count 2), the recovery loop with its cursor, trimmed pending entries and the poison entry, the dead-letter sweep in one MULTI/EXEC and the choice of the threshold.
- Steps 17 and 18 (part 5): Redis 8.2 to 8.8: XNACK, a read with CLAIM, IDMP, XACKDEL; the map to a share group and the limit.
- The first fix that fails: the notebook alone. Each reader keeps a bookmark, but workers that share it need a group, and a worker that crashes leaves lines with its initials that nobody takes.
- The turn: a group gives each line to one worker, XACK crosses the initials out, and a recovery loop takes over old initials after an idle time; past a delivery limit, the line goes on the manager's spike.
- The real thing: the redis-cli boxes of the lesson, the output of CrashRecoveryDemo, SettlementWorker.settle and recoverAbandoned, DeadLetters.sweep, in code panels.
- The cost or the limit: pub/sub loses calls; a stream lives in one key, in memory, on one server, and a confirmed XADD can be lost in a crash; at-least-once needs a settlement keyed by the payment id; Redis counts deliveries but never acts on the count.
- The return: the next morning, nothing is lost. In your code, look for the loop that takes over the lines of a dead worker: SCAN 0 TYPE stream, then XINFO GROUPS, pending and lag.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg12_stage import STAGE, ALL, P, page      # noqa: E402
from flat import seq                              # noqa: E402

LAB = ROOT / "labs/redis/src"
RUN = ROOT / "brief/gen/runs/msg-12"     # the measured output of the lesson run (brief/retrofit/msg-12.md)
LESSON = json.loads((ROOT / "content/lessons/msg-12.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""),
                      "\n".join(t.get("steps", [])), t.get("expect", "")]).replace("`", "")


SRC = {
    "worker": (LAB / "solution/java/sfz/msg/l12/SettlementWorker.java").read_text(),
    "dead": (LAB / "solution/kotlin/sfz/msg/l12/DeadLetters.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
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


PA, PB, PN, PC, HC, NS = "pa", "pb", "pn", "pc", "hc", "ns"
OFF = {PA: "hide", PB: "hide", PN: "hide", PC: "hide", NS: "hide"}
GRP = {PN: "hide", PC: "hide", NS: "hide"}
THREE = page(P("p-981"), P("p-982"), P("p-983"))
FOUR = page(P("1-1"), P("1-2"), P("1-3"), P("1-4"))
TAKEN = page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2"), P("1-4", i="w2"))
ACKED = page(P("1-1", i="w1"), P("1-2", i="w1"), P("1-3", i="w2", done=True), P("1-4", i="w2", done=True))
CRASH = page(P("p-1", i="w1"), P("p-2", i="w1"), P("p-3", i="w1"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))
CLAIMED = page(P("p-1", i="w3"), P("p-2", i="w3"), P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))

things = json.loads(json.dumps(STAGE["things"]))
VIEW = {"wide": [-480, -268, 860, 560], "phone": STAGE["view"]["phone"]}
SLOTS = json.loads(json.dumps(STAGE["slots"]))
SLOTS["left"]["wide"] = [-320, 10]
SLOTS["right"]["wide"] = [310, 30]

SEQ_PUB = seq(["Customer screen", "Redis", "Payment program"], [
    {"from": "Customer screen", "to": "Redis", "label": "SUBSCRIBE payments:status"},
    {"from": "Payment program", "to": "Redis", "label": "PUBLISH p-981 approved"},
    {"from": "Redis", "to": "Customer screen", "label": "p-981 approved", "kind": "async"},
    {"from": "Redis", "to": "Payment program", "label": "1", "kind": "reply"},
    {"from": "Customer screen", "to": "Customer screen", "label": "connection closed"},
    {"from": "Payment program", "to": "Redis", "label": "PUBLISH p-983 approved"},
    {"from": "Redis", "to": "Payment program", "label": "0: nobody heard it", "kind": "reply"},
], label="Pub/sub: Redis pushes a message to the listeners of that moment; a message to nobody returns 0 and is gone")

SEQ_GROUP = seq(["Anna (w1)", "Redis", "Ben (w2)"], [
    {"from": "Anna (w1)", "to": "Redis", "label": "XREADGROUP ... >"},
    {"from": "Redis", "to": "Anna (w1)", "label": "1-1, 1-2", "kind": "reply"},
    {"from": "Ben (w2)", "to": "Redis", "label": "XREADGROUP ... >"},
    {"from": "Redis", "to": "Ben (w2)", "label": "1-3, 1-4", "kind": "reply"},
    {"from": "Ben (w2)", "to": "Redis", "label": "XREADGROUP ... >"},
    {"from": "Redis", "to": "Ben (w2)", "label": "(nil)", "kind": "reply"},
    {"from": "Ben (w2)", "to": "Redis", "label": "XACK 1-3 1-4"},
    {"from": "Redis", "to": "Ben (w2)", "label": "2", "kind": "reply"},
], label="A consumer group: each entry goes to one worker once, and stays pending until its XACK")

STORY = {
    "slug": "msg-12", "lesson": "msg-12", "section": 0,
    "title": "A call, a notebook and initials: Redis pub/sub and Streams",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    # the frame of a video is wider than the stage, and its bottom 118 px hold the captions: a taller view keeps the
    # labels at the front (the call, the idle time) above them
    "view": VIEW,
    "slots": SLOTS,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: pub/sub keeps nothing
        {"part": 0, "title": "The barista calls each drink only once",
         "chips": ["A call to the listeners of now", "Three workers settle payments", "A missed call is gone"],
         "show": ALL, "links": OFF,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. The barista calls out each drink when it is ready.",
              "mark": ["horn"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0]]},
             {"say": "A customer who listens hears the call. In the code, the call is a Redis PUBLISH to a channel.",
              "voice": "A customer who listens hears the call. In the code, the call is a Redis publish to a channel.",
              "mark": ["cust"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0]],
              "notes": [["top", "the call: PUBLISH", "sand"]]},
             {"say": "Behind the counter, Anna, Ben and Nina settle the payments. Each one adds a payment to the payout of its shop.",
              "mark": ["anna", "ben"], "notes": [["right", "workers w1, w2, w3", "sand"]]},
             {"say": "Each payment must reach a worker one time, also when a worker crashes.",
              "mark": ["nina"]},
             {"say": "Make a guess: what happens to a call when nobody listens?",
              "mark": ["horn"]},
         ]},
        {"part": 0, "title": "The third call returns 0, and p-983 is gone",
         "chips": ["`SUBSCRIBE` and `PUBLISH`", "PUBLISH returned 1, 1, then 0", "Redis stores nothing"],
         "show": ALL, "links": OFF,
         "code": {"title": "at a redis-cli prompt", "lines": cut("box1",
             "SUBSCRIBE payments:status",
             "PUBLISH payments:status \"p-981 approved\"",
             "(integer) 1",
             "PUBLISH payments:status \"p-982 declined\"",
             "CLIENT KILL TYPE pubsub",
             "PUBLISH payments:status \"p-983 approved\"",
             "(integer) 0",
             "PUBSUB NUMSUB payments:status")},
         "beats": [
             {"say": "A screen sends SUBSCRIBE, and from then on its connection only listens.",
              "voice": "A screen sends subscribe, and from then on its connection only listens.",
              "mark": ["cust"], "line": [0]},
             {"say": "The first two PUBLISH commands returned 1: one listener. The screen printed both messages.",
              "voice": "The first two publish commands returned one: one listener. The screen printed both messages.",
              "mark": ["cust"], "line": [1, 2, 3], "set": {"horn": {"on": True}},
              "move": [[HC, "msg", 0], [HC, "msg", 900]], "notes": [["left", "PUBLISH returned 1, then 1", "plain"]]},
             {"say": "Then the customer leaves. In the lab, CLIENT KILL closes the listener.",
              "voice": "Then the customer leaves. In the lab, client kill closes the listener.",
              "mark": ["horn"], "line": [4], "remove": ["cust"]},
             {"say": "The third PUBLISH returned 0, and the order p-983 was never stored.",
              "voice": "The third publish returned zero, and the order P nine eight three was never stored.",
              "mark": ["horn"], "line": [5, 6, 7], "remove": ["cust"], "set": {"horn": {"on": True}},
              "notes": [["left", "PUBLISH returned 0", "danger"]]},
             {"say": "A new SUBSCRIBE printed only its confirmation. A channel is only a name, and Redis keeps no copy.",
              "voice": "A new subscribe printed only its confirmation. A channel is only a name, and Redis keeps no copy.",
              "mark": ["horn"], "remove": ["cust"]},
         ]},
        {"part": 0, "title": "A message to nobody is gone for good",
         "chips": ["Subscribe, publish, close, publish", "At-most-once delivery", "No second call"],
         "flat": {"svg": SEQ_PUB},
         "beats": [
             {"say": "Here is the order, from top to bottom. The customer screen subscribes to the channel.",
              "n": 1, "hi": ["m0"]},
             {"say": "The payment program publishes p-981. Redis pushes it to the screen, and it returns 1.",
              "voice": "The payment program publishes P nine eight one. Redis pushes it to the screen, and it returns one.",
              "n": 4, "hi": ["m1", "m2", "m3"]},
             {"say": "The connection of the screen closes. Then p-983 goes to the channel, and Redis returns 0.",
              "voice": "The connection of the screen closes. Then P nine eight three goes to the channel, and Redis returns zero.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "The Redis docs call this at-most-once delivery. A message that the listener cannot handle is lost forever.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 0, "title": "A slow listener is cut off too",
         "chips": ["`client-output-buffer-limit`", "cut off at 32 MB", "Fits a screen, not a payout"],
         "show": ALL, "links": OFF,
         "beats": [
             {"say": "Redis keeps the unread calls of each listener in an output buffer.",
              "mark": ["horn"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0], [HC, "msg", 400], [HC, "msg", 800]]},
             {"say": "On the test server, Redis closed a listener at 32 MB, or above 8 MB for 60 seconds.",
              "voice": "On the test server, Redis closed a listener at thirty-two megabytes, or above eight megabytes for sixty seconds.",
              "mark": ["cust"], "notes": [["left", "cut off at 32 MB", "danger"]]},
             {"say": "The listener connects again, and the calls in between are gone.",
              "mark": ["cust"]},
             {"say": "So pub/sub fits a status screen, a live dashboard or a cache hint. A screen that misses a call loads the payment again.",
              "voice": "So pub sub fits a status screen, a live dashboard or a cache hint. A screen that misses a call loads the payment again.",
              "mark": ["cust"], "notes": [["top", "fits: something changed", "mint"]]},
             {"say": "It does not fit an order to pay a shop. The workers need a record that stays.",
              "mark": ["anna", "ben"], "notes": [["top", "not: pay this shop", "danger"]]},
         ]},
        # ================= part 2: a stream is a log in one key
        {"part": 1, "title": "Each order goes into the notebook",
         "chips": ["`XADD payments * ...`", "IDs like `1797788392162-0`", "Entries stay until a trim"],
         "show": ALL, "set": {"page": page()}, "links": OFF,
         "code": {"title": "at a redis-cli prompt", "lines": cut("box2 run_stream",
             "XADD payments * payment p-981 amount 1250",
             "1797788392162-0",
             "XADD payments * payment p-982 amount 4000",
             "1797788392223-0",
             "XADD payments * payment p-983 amount 990",
             "1797788392280-0")},
         "beats": [
             {"say": "So the barista writes each order in a notebook. In the code, the notebook is a Redis stream: a log in one key.",
              "mark": ["page"], "set": {"page": page(P("p-981", "new"))}, "notes": [["top", "the notebook: a stream", "sand"]]},
             {"say": "The command XADD adds an entry, a small set of fields and values. The star asks Redis for the next ID.",
              "voice": "The command X add adds an entry, a small set of fields and values. The star asks Redis for the next I D.",
              "mark": ["page"], "line": [0, 1], "set": {"page": page(P("p-981"), P("p-982", "new"))}},
             {"say": "On the test Mac, three XADD commands gave three IDs. The entries stay until you trim them.",
              "voice": "On the test Mac, three X add commands gave three I Ds. The entries stay until you trim them.",
              "mark": ["page"], "line": [1, 3, 5], "set": {"page": page(P("p-981"), P("p-982"), P("p-983", "new"))}},
         ]},
        {"part": 1, "title": "A read deletes nothing; each reader keeps a bookmark",
         "chips": ["`XRANGE`, `XREAD`, `XREAD BLOCK`", "Read on from the last ID", "Fan-out without losses"],
         "show": ALL, "set": {"page": THREE}, "links": {PA: "hide", PB: "hide", PN: "hide", NS: "hide"},
         "code": {"title": "at a redis-cli prompt", "lines": cut("box2 run_block",
             "XRANGE payments - + COUNT 1",
             "XREAD COUNT 2 STREAMS payments 0",
             "XREAD BLOCK 0 STREAMS payments $",
             "XADD payments * payment p-984 amount 2500",
             "1797788393649-0",
             "p-984")},
         "beats": [
             {"say": "Each ID has two parts: the clock of the server in milliseconds, then a counter for that millisecond.",
              "voice": "Each I D has two parts: the clock of the server in milliseconds, then a counter for that millisecond.",
              "mark": ["page"], "notes": [["top", "ID: clock time, counter", "plain"]]},
             {"say": "IDs only grow, so an ID is a position in the log and a rough time.",
              "voice": "I Ds only grow, so an I D is a position in the log and a rough time.",
              "mark": ["page"]},
             {"say": "A read deletes nothing. XRANGE returns the entries in order, and XREAD returns the entries after an ID.",
              "voice": "A read deletes nothing. X range returns the entries in order, and X read returns the entries after an I D.",
              "mark": ["cust"], "line": [0, 1], "move": [[PC, "req", 0], [PC, "req", 500]]},
             {"say": "The customer keeps a bookmark at the last ID. After a break, the customer reads on from there and misses nothing.",
              "voice": "The customer keeps a bookmark at the last I D. After a break, the customer reads on from there and misses nothing.",
              "mark": ["bm"], "set": {"bm": {"text": "", "fresh": True}}, "notes": [["left", "bookmark: the last ID", "sand"]]},
             {"say": "XREAD BLOCK with a dollar sign waits for the next entry. It returned p-984 as soon as it was added.",
              "voice": "X read block with a dollar sign waits for the next entry. It returned P nine eight four as soon as it was added.",
              "mark": ["page"], "line": [2, 3, 4, 5], "set": {"page": page(P("p-981"), P("p-982"), P("p-983"), P("p-984", "new"))},
              "move": [[PC, "req", 0]]},
             {"say": "Any number of readers can follow one stream, and each one sees each entry.",
              "mark": ["page"], "set": {"page": page(P("p-981"), P("p-982"), P("p-983"), P("p-984"))}},
         ]},
        {"part": 1, "title": "The notebook grows, so trim the oldest lines",
         "chips": ["`XTRIM payments MAXLEN 2`", "It printed 1; p-982 is first", "Memory is the limit"],
         "show": ALL, "set": {"page": THREE}, "links": {PA: "hide", PB: "hide", PN: "hide", NS: "hide"},
         "code": {"title": "at a redis-cli prompt", "lines": cut("box2 run_stream",
             "XTRIM payments MAXLEN 2",
             "1",
             "XRANGE payments - + COUNT 1",
             "1797788392223-0",
             "payment",
             "p-982")},
         "beats": [
             {"say": "A log grows until memory is full, so trim it.",
              "mark": ["page"]},
             {"say": "On the test Mac, XTRIM with a max length of 2 printed 1. The first entry was then p-982.",
              "voice": "On the test Mac, X trim with a max length of two printed one. The first entry was then P nine eight two.",
              "mark": ["page"], "line": [0, 1, 2, 3, 4, 5], "set": {"page": page(P("p-981", "gone"), P("p-982"), P("p-983"))},
              "notes": [["left", "XTRIM printed 1", "plain"]]},
             {"say": "A trim drops the oldest entries. A max length of about 100,000 lets Redis remove whole blocks, which costs less.",
              "voice": "A trim drops the oldest entries. A max length of about one hundred thousand lets Redis remove whole blocks, which costs less.",
              "mark": ["page"], "set": {"page": page(P("p-982"), P("p-983"))}},
             {"say": "On the test server, a block held at most 100 entries or 4096 bytes.",
              "voice": "On the test server, a block held at most one hundred entries or four thousand ninety-six bytes.",
              "mark": ["page"], "set": {"page": page(P("p-982"), P("p-983"))}, "notes": [["top", "blocks: 100 entries, 4096 bytes", "plain"]]},
         ]},
        {"part": 1, "title": "One notebook on one server, in memory",
         "chips": ["One key, like one partition", "`appendonly no` on the test server", "A confirmed XADD can be lost"],
         "show": ALL, "set": {"page": page(P("p-982"), P("p-983"))}, "links": OFF,
         "beats": [
             {"say": "Compare the notebook with one Kafka partition. A stream is one ordered log in one key on one server.",
              "mark": ["page"]},
             {"say": "To spread the load, you make several streams, and you choose one for each key yourself.",
              "mark": ["page"]},
             {"say": "It lives in memory, so it holds only what fits there.",
              "mark": ["page"], "notes": [["top", "one key, in memory", "danger"]]},
             {"say": "On the test server, appendonly was no, and snapshots ran by a save rule. So an XADD that Redis confirmed can be lost in a crash.",
              "voice": "On the test server, append only was off, and snapshots ran by a save rule. So an X add that Redis confirmed can be lost in a crash.",
              "mark": ["page"], "notes": [["top", "appendonly no: crash loss", "danger"]]},
             {"say": "Now the three workers share one notebook. How do they split the lines?",
              "mark": ["anna", "ben"]},
         ]},
        # ================= part 3: a group and its pending list
        {"part": 2, "title": "In a group, each line goes to one worker",
         "chips": ["`XGROUP CREATE`, `XREADGROUP ... >`", "w1: 1-1, 1-2; w2: 1-3, 1-4", "The third read returns nil"],
         "show": ALL, "set": {"page": FOUR}, "links": GRP,
         "code": {"title": "at a redis-cli prompt", "lines": cut("box3",
             "XGROUP CREATE settle settlers $ MKSTREAM",
             "XREADGROUP GROUP settlers w1 COUNT 2",
             "  STREAMS settle >",
             "XREADGROUP GROUP settlers w2 COUNT 2",
             "  STREAMS settle >",
             "(nil)")},
         "beats": [
             {"say": "Anna and Ben read as one group, the settlers. In the code, XGROUP CREATE makes the group at the end of the stream.",
              "voice": "Anna and Ben read as one group, the settlers. In the code, X group create makes the group at the end of the stream.",
              "mark": ["page"], "line": [0], "notes": [["top", "a consumer group: settlers", "sand"]]},
             {"say": "Each worker reads with its own name. The angle bracket asks for lines that nobody in the group got before.",
              "mark": ["anna"], "line": [1, 2]},
             {"say": "Anna got the first two lines, and Ben got the next two. Each worker writes initials next to its lines.",
              "mark": ["page"], "line": [3, 4], "set": {"page": TAKEN}, "move": [[PA, "req", 0], [PB, "req", 500]]},
             {"say": "A third read of Ben returned nil: each line was given out once.",
              "mark": ["ben"], "line": [5], "set": {"page": TAKEN}, "notes": [["right", "third read: nil", "plain"]]},
         ]},
        {"part": 2, "title": "Each line goes out once and waits for XACK",
         "chips": ["Read, read, read, XACK", "Each line to one worker", "XACK returned 2"],
         "flat": {"svg": SEQ_GROUP},
         "beats": [
             {"say": "Here is the order. Anna reads with the angle bracket and gets the lines one dash one and one dash two.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben reads and gets the next two lines. A third read of Ben gets nil.",
              "n": 6, "hi": ["m2", "m3", "m4", "m5"]},
             {"say": "Ben settles his two lines and confirms them with XACK. Redis returns 2.",
              "voice": "Ben settles his two lines and confirms them with X ack. Redis returns two.",
              "n": 8, "hi": ["m6", "m7"]},
             {"say": "Until its XACK, each line stays pending under the name of its worker.",
              "voice": "Until its X ack, each line stays pending under the name of its worker.",
              "n": 8, "hi": ["m1", "m3"]},
         ]},
        {"part": 2, "title": "The initials are the pending entries list",
         "chips": ["`XPENDING`, `XACK`, a read with `0`", "4 pending, then 2; count 2", "A crash leaves initials"],
         "show": ALL, "set": {"page": TAKEN}, "links": GRP,
         "code": {"title": "at a redis-cli prompt", "lines": cut("box3",
             "XPENDING settle settlers",
             "XACK settle settlers 1-3 1-4",
             "XPENDING settle settlers - + 10",
             "XREADGROUP GROUP settlers w1",
             "  STREAMS settle 0")},
         "beats": [
             {"say": "In the code, the initials are the pending entries list, the P E L. It keeps the ID, the worker, the time and a delivery count.",
              "voice": "In the code, the initials are the pending entries list, the P E L. It keeps the I D, the worker, the time and a delivery count.",
              "mark": ["page"], "notes": [["top", "initials: the pending list", "sand"]]},
             {"say": "XPENDING showed 4 pending: 2 for Anna and 2 for Ben.",
              "voice": "X pending showed four pending: two for Anna and two for Ben.",
              "mark": ["page"], "line": [0], "notes": [["right", "4 pending, 2 and 2", "plain"]]},
             {"say": "Ben confirms his two lines with XACK, which crosses out the initials. XACK returned 2.",
              "voice": "Ben confirms his two lines with X ack, which crosses out the initials. X ack returned two.",
              "mark": ["ben"], "line": [1, 2], "set": {"page": ACKED}, "move": [[PB, "back", 0, "back"]],
              "notes": [["right", "XACK returned 2", "mint"]]},
             {"say": "Anna reads again with the ID 0 in place of the bracket. She gets her own two pending lines, and their delivery count becomes 2.",
              "voice": "Anna reads again with the I D zero in place of the bracket. She gets her own two pending lines, and their delivery count becomes two.",
              "mark": ["anna"], "line": [3, 4], "set": {"page": ACKED}, "move": [[PA, "req", 0]],
              "notes": [["left", "read with 0: count 2", "plain"]]},
         ]},
        {"part": 2, "title": "A crash before XACK settles a line again",
         "chips": ["`settle`: handle, then `xack`", "At-least-once delivery", "Key each settlement by payment"],
         "show": ALL, "set": {"page": ACKED}, "links": GRP,
         "code": {"title": "SettlementWorker.java", "lines": cut("worker",
             "private boolean settle(StreamEntry entry) {",
             "  try {",
             "    handler.handle(entry);",
             "  } catch (Exception e) {",
             "    return false;",
             "  }",
             "  redis.xack(stream, group, entry.getID());",
             "  return true;")},
         "beats": [
             {"say": "Then Anna crashes. Her two lines keep her initials, and nothing is lost.",
              "mark": ["anna"], "set": {"anna": {"sleep": True}}},
             {"say": "But the angle bracket never gives those lines to anyone else. A restarted worker reads its own lines with 0 first.",
              "voice": "But the angle bracket never gives those lines to anyone else. A restarted worker reads its own lines with zero first.",
              "mark": ["page"], "set": {"anna": {"sleep": True}}},
             {"say": "In the lab, the worker handles an entry, and only then sends XACK. A failed entry stays pending.",
              "voice": "In the lab, the worker handles an entry, and only then sends X ack. A failed entry stays pending.",
              "mark": ["page"], "line": [2, 3, 4, 6], "set": {"anna": {"sleep": True}}},
             {"say": "A worker that settles a line and crashes before its XACK settles it again. That is at-least-once delivery.",
              "voice": "A worker that settles a line and crashes before its X ack settles it again. That is at-least-once delivery.",
              "mark": ["anna"], "line": [6], "set": {"anna": {"sleep": True}}, "notes": [["left", "at-least-once", "danger"]]},
             {"say": "So key each settlement by the payment id. Like a share group, a slow entry holds back nobody, and entries finish in any order.",
              "mark": ["ben"], "set": {"anna": {"sleep": True}}, "notes": [["top", "key by the payment id", "mint"]]},
         ]},
        # ================= part 4: claim a dead worker's entries
        {"part": 3, "title": "Nina takes over old initials after a wait",
         "chips": ["`XAUTOCLAIM ... w3 30000 0-0`", "0 at once; 3 after 1.1 s", "Each claim adds one to the count"],
         "show": ALL, "set": {"anna": {"sleep": True}, "page": CRASH}, "links": {PC: "hide", NS: "hide"},
         "code": {"title": "Output of CrashRecoveryDemo", "lines": cut("text run_crash box4",
             "XAUTOCLAIM settle settlers w3 30000 0-0",
             "w1 read 3 and crashed; w2 read 2 and ...",
             "    p-1 owner=w1 idle=5 ms deliveries=1",
             "...right away: claimed 0",
             "...1.1 s later: claimed 3, next cursor 0-0",
             "    p-1 owner=w3 idle=5 ms deliveries=2",
             "w3 acknowledged them. XPENDING total: 0")},
         "beats": [
             {"say": "Someone must take over the lines of Anna. In the code, XAUTOCLAIM gives Nina the lines that were idle for a minimum time.",
              "voice": "Someone must take over the lines of Anna. In the code, X auto claim gives Nina the lines that were idle for a minimum time.",
              "mark": ["nina"], "line": [0], "notes": [["right", "XAUTOCLAIM: take over idle lines", "sand"]]},
             {"say": "The idle check spares a worker that is alive but slow. Each delivery resets the idle time.",
              "mark": ["clock"]},
             {"say": "In the demo, Anna read 3 entries and crashed. Ben read 2 and confirmed them.",
              "voice": "In the demo, Anna read three entries and crashed. Ben read two and confirmed them.",
              "mark": ["anna"], "line": [1, 2], "move": [[PA, "req", 0], [PB, "req", 400], [PB, "back", 1200, "back"]]},
             {"say": "Make a guess: with a threshold of 1000 milliseconds, how many lines does the first claim take?",
              "voice": "Make a guess: with a threshold of one thousand milliseconds, how many lines does the first claim take?",
              "mark": ["clock"]},
             {"say": "It claimed 0, because the lines were idle for only 5 milliseconds. 1.1 seconds later, it claimed all 3.",
              "voice": "It claimed zero, because the lines were idle for only five milliseconds. One point one seconds later, it claimed all three.",
              "mark": ["nina"], "line": [3, 4], "set": {"clock": {"ringing": True}, "page": CLAIMED},
              "move": [[PN, "req", 0], [PN, "req", 400], [PN, "req", 800]], "notes": [["right", "claimed 3 after 1.1 s", "mint"]]},
             {"say": "The owner became w3, and each delivery count became 2. Then Nina confirmed them, and nothing stayed pending.",
              "voice": "The owner became W three, and each delivery count became two. Then Nina confirmed them, and nothing stayed pending.",
              "mark": ["page"], "line": [5, 6], "set": {"page": CLAIMED}},
         ]},
        {"part": 3, "title": "The recovery loop pages through the pending list",
         "chips": ["`recoverAbandoned(minIdle, count)`", "Call again until the cursor is `0-0`", "A slow worker keeps its lines"],
         "show": ALL, "set": {"anna": {"sleep": True}, "page": CLAIMED}, "links": {PC: "hide", NS: "hide"},
         "code": {"title": "SettlementWorker.java", "lines": cut("worker",
             "  page = redis.xautoclaim(...",
             "    minIdle.toMillis(), cursor, ...",
             "  for (StreamEntry entry :",
             "      page.getValue()) {",
             "    if (settle(entry)) acked++;",
             "  }",
             "  cursor = page.getKey();",
             "} while (cursor.compareTo(start) != 0);")},
         "beats": [
             {"say": "In the lab, the recovery loop asks for idle entries, one page at a time.",
              "mark": ["nina"], "line": [0, 1]},
             {"say": "Nina settles each claimed entry and confirms it, with the same settle method as before.",
              "mark": ["nina"], "line": [2, 3, 4], "move": [[PN, "req", 0], [PN, "back", 900, "back"]]},
             {"say": "Each reply has a cursor. Call XAUTOCLAIM again with it, until the cursor is zero dash zero.",
              "voice": "Each reply has a cursor. Call X auto claim again with it, until the cursor is zero dash zero.",
              "mark": ["page"], "line": [6, 7], "notes": [["top", "until the cursor is 0-0", "plain"]]},
             {"say": "A group with no claim loop keeps the lines of a dead worker for ever, and nothing shows it.",
              "mark": ["anna"], "notes": [["left", "no claim loop: stuck work", "danger"]]},
         ]},
        {"part": 3, "title": "A poison line is claimed without end",
         "chips": ["Trimmed pending lines return nil", "Redis never acts on the count", "No timer and no limit"],
         "show": ALL, "set": {"anna": {"sleep": True}, "page": CLAIMED}, "links": {PC: "hide", NS: "hide"},
         "beats": [
             {"say": "A line can also leave the notebook before its XACK. On the test Mac, a trim left pending lines with nil in place of fields.",
              "voice": "A line can also leave the notebook before its X ack. On the test Mac, a trim left pending lines with nil in place of fields.",
              "mark": ["page"]},
             {"say": "XAUTOCLAIM then dropped them from the pending list, and listed them in a third part of its reply.",
              "voice": "X auto claim then dropped them from the pending list, and listed them in a third part of its reply.",
              "mark": ["nina"]},
             {"say": "Now a worse line. A poison message makes each worker fail, so it stays pending.",
              "mark": ["page"], "set": {"page": page(P("p-1", "red", i="w3"), P("p-2", i="w3"), P("p-3", i="w3"),
                                                      P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
              "notes": [["top", "a poison message", "danger"]]},
             {"say": "Each claim adds one to the delivery count. The line is claimed, fails, and is claimed again without end.",
              "mark": ["clock"], "set": {"clock": {"ringing": True}, "page": page(P("p-1", "red", i="w3"), P("p-2", i="w3"),
                                                                                 P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))}},
             {"say": "Redis counts the deliveries, but it never acts on the count. No timer gives a line back, and no limit archives it.",
              "mark": ["page"], "set": {"page": page(P("p-1", "red", i="w3"), P("p-2", i="w3"), P("p-3", i="w3"),
                                                      P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
              "notes": [["top", "the limit is your code", "danger"]]},
         ]},
        {"part": 3, "title": "Past a limit, the line goes on the spike",
         "chips": ["`DeadLetters.sweep()`", "Copy and XACK in one MULTI/EXEC", "Threshold above the slowest run"],
         "show": ALL, "set": {"anna": {"sleep": True}, "page": page(P("p-1", "red", i="w3"), P("p-2", i="w3"),
                                                                    P("p-3", i="w3"), P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))},
         "links": {PC: "hide"},
         "code": {"title": "DeadLetters.kt", "lines": cut("dead",
             "for (p in redis.xpending(stream, group, ...",
             "  if (p.deliveredTimes <= maxDeliveries)",
             "    continue",
             "  redis.multi().use { tx ->",
             "    tx.xadd(deadStream, ...",
             "    tx.xack(stream, group, p.id)",
             "    tx.exec()",
             "  }")},
         "beats": [
             {"say": "So when the delivery count passes a limit, Nina copies the line to a dead-letter stream. In the story, that is the manager's spike.",
              "mark": ["spike"], "line": [0, 1, 2], "notes": [["left", "the spike: a dead-letter stream", "sand"]]},
             {"say": "Then she sends XACK for it. The copy and the XACK go in one MULTI and EXEC block.",
              "voice": "Then she sends X ack for it. The copy and the X ack go in one multi and exec block.",
              "mark": ["spike"], "line": [3, 4, 5, 6], "move": [[NS, "write", 0]],
              "set": {"spike": {"slips": ["p-1"]}, "page": page(P("p-1", "gone"), P("p-2", i="w3"), P("p-3", i="w3"),
                                                                 P("p-4", i="w2", done=True), P("p-5", i="w2", done=True))}},
             {"say": "So the line cannot end in both places, or in neither.",
              "mark": ["spike"], "set": {"spike": {"slips": ["p-1"]}}, "notes": [["left", "both or neither", "mint"]]},
             {"say": "Choose the idle threshold from your slowest normal run. If a settlement can take 20 seconds at the bank, a 5-second threshold makes two workers settle one payment.",
              "voice": "Choose the idle threshold from your slowest normal run. If a settlement takes twenty seconds at the bank, a five-second threshold makes two workers settle one payment.",
              "mark": ["clock"], "set": {"spike": {"slips": ["p-1"]}}, "notes": [["right", "threshold above the slowest run", "danger"]]},
         ]},
        # ================= part 5: Redis 8.2 to 8.8
        {"part": 4, "title": "Redis 8 moves the stream toward a queue",
         "chips": ["`XNACK`, `CLAIM`, `IDMP`, `XACKDEL`", "Redis 8.2 to 8.8; the lab runs 8.10.3", "Each needs its version"],
         "show": ALL, "set": {"anna": {"sleep": True}, "spike": {"slips": ["p-1"]}, "page": page(P("1-1", i="w1"), P("1-2", i="w1"))},
         "links": {PC: "hide", NS: "hide"},
         "code": {"title": "at a redis-cli prompt", "lines": cut("box5",
             "XNACK settle settlers FAIL IDS 1 1-1",
             "XADD settle 1-5 payment p-5 amount 700",
             "XREADGROUP GROUP settlers w3 COUNT 10",
             "  CLAIM 3600000 STREAMS settle >",
             "XADD settle IDMP checkout-3 pay-6 * ...",
             "XLEN settle",
             "XACKDEL settle settlers IDS 2 1-1 1-5")},
         "beats": [
             {"say": "Redis 8.2 to 8.8 added four commands. XNACK gives a line back on purpose, and its option FAIL keeps the delivery count.",
              "voice": "Redis eight point two to eight point eight added four commands. X nack gives a line back on purpose, and its option fail keeps the delivery count.",
              "mark": ["page"], "line": [0], "set": {"page": page(P("1-1"), P("1-2", i="w1"))}},
             {"say": "On the test Mac, XNACK returned 1. The line one dash one had no owner, and a delivery count of 2.",
              "voice": "On the test Mac, X nack returned one. The line one dash one had no owner, and a delivery count of two.",
              "mark": ["page"], "line": [0], "set": {"page": page(P("1-1"), P("1-2", i="w1"))}, "notes": [["top", "XNACK FAIL: count 2", "plain"]]},
             {"say": "A read with CLAIM returns old lines first, then new ones. Nina got one dash one first, then the new one dash five.",
              "voice": "A read with claim returns old lines first, then new ones. Nina got one dash one first, then the new one dash five.",
              "mark": ["nina"], "line": [1, 2, 3], "move": [[PN, "req", 0], [PN, "req", 500]],
              "set": {"page": page(P("1-1", i="w3"), P("1-2", i="w1"), P("1-5", i="w3"))}},
             {"say": "With IDMP, a second XADD with the same id returned the same ID. The length stayed at 6.",
              "voice": "With I D M P, a second X add with the same id returned the same I D. The length stayed at six.",
              "mark": ["page"], "line": [4, 5], "set": {"page": page(P("1-1", i="w3"), P("1-2", i="w1"), P("1-5", i="w3"))}},
             {"say": "XACKDEL confirms and deletes in one step. After it, only one dash two of Anna stayed pending.",
              "voice": "X ack del confirms and deletes in one step. After it, only one dash two of Anna stayed pending.",
              "mark": ["page"], "line": [6], "set": {"page": page(P("1-2", i="w1"))}, "move": [[PN, "back", 0, "back"]],
              "notes": [["right", "XACKDEL: 1-2 stays pending", "mint"]]},
         ]},
        {"part": 4, "title": "Still one key, in memory, on one server",
         "chips": ["FAIL plays RELEASE, FATAL plays REJECT", "IDMP: an id that you give", "A shared history belongs in Kafka"],
         "show": ALL, "set": {"anna": {"sleep": True}, "spike": {"slips": ["p-1"]}, "page": page(P("1-2", i="w1"))},
         "links": {PC: "hide", NS: "hide"},
         "beats": [
             {"say": "These commands look like a share group of Kafka. FAIL is its release, and FATAL with your dead-letter rule plays reject.",
              "voice": "These commands look like a share group of Kafka. Fail is its release, and fatal with your dead-letter rule plays reject.",
              "mark": ["spike"]},
             {"say": "IDMP is close to the idempotent producer of Kafka. But Kafka numbers its own batches, and IDMP compares an id that you give.",
              "voice": "I D M P is close to the idempotent producer of Kafka. But Kafka numbers its own batches, and I D M P compares an id that you give.",
              "mark": ["page"]},
             {"say": "The limit stays. The notebook is one key, in memory, on one server.",
              "mark": ["page"], "notes": [["top", "one key, one server, memory", "danger"]]},
             {"say": "A history that many teams read again belongs in Kafka. A small job queue next to Redis fits a stream.",
              "mark": ["page"], "notes": [["top", "many readers, long history: Kafka", "plain"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Redis 8.10.3, Gradle", "10 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box4 box5 run_crash run_stubs",
             "cd labs",
             "docker compose -f env/redis.yml up -d --wait",
             "docker compose -f env/redis.yml exec redis redis-cli",
             "./gradlew :redis:demo",
             "  -Pmain=sfz.msg.l12.demo.CrashRecoveryDemo",
             "w3 acknowledged them. XPENDING total: 0",
             "./gradlew :redis:test --tests 'sfz.msg.l12.*'",
             "10 tests completed, 10 failed",
             "redis/src/main/java/sfz/msg/l12/SettlementWorker.java",
             "redis/src/main/kotlin/sfz/msg/l12/DeadLetters.kt",
             "./gradlew :redis:test --tests 'sfz.msg.l12.*'",
             "docker compose -f env/redis.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Redis with Docker, and open redis-cli for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Redis with Docker, and open the Redis command line for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Run the crash demo with Gradle, and guess the first claim before you read the output.",
              "line": [3, 4, 5]},
             {"say": "Then run the lab tests. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all ten tests failed at first.",
              "line": [6, 7]},
             {"say": "In `SettlementWorker.java`, write the read of new entries and the recovery loop. In `DeadLetters.kt`, write the sweep.",
              "voice": "In the Java file of the settlement worker, write the read of new entries and the recovery loop. In dead letters dot K T, write the sweep.",
              "line": [8, 9]},
             {"say": "Run the tests until all 10 pass. Last, stop Redis and delete its data.",
              "voice": "Run the tests until all ten pass. Last, stop Redis and delete its data.",
              "line": [10, 11]},
         ]},
        {"part": 4, "title": "Back at the shop, nothing is lost",
         "chips": ["Pub/sub for signals, a stream for work", "A claim loop and a spike", "Old pending lines, no claim loop"],
         "show": ALL, "set": {"spike": {"slips": ["p-1"]}, "page": page(P("1-2", i="w1", done=True), P("1-6", i="w2"))},
         "links": {NS: "hide"},
         "code": {"title": "on your Redis server", "lines": cut("text",
             "SCAN 0 TYPE stream",
             "XINFO GROUPS <stream>")},
         "beats": [
             {"say": "The next morning, the barista still calls each drink for the screens. The payments go into the notebook.",
              "mark": ["horn"], "set": {"horn": {"on": True}}, "move": [[HC, "msg", 0], [PC, "req", 600]]},
             {"say": "Each line goes to one worker, XACK crosses it out, and Nina takes over old initials. Nothing is lost.",
              "voice": "Each line goes to one worker, X ack crosses it out, and Nina takes over old initials. Nothing is lost.",
              "mark": ["page"], "move": [[PA, "req", 0], [PB, "req", 400], [PA, "back", 1200, "back"]],
              "notes": [["top", "nothing is lost", "mint"]]},
             {"say": "In your code, look for the loop that takes over the lines of a dead worker.",
              "mark": ["nina"], "notes": [["top", "who claims dead workers' lines?", "sand"]]},
             {"say": "Run SCAN with the type stream to find the streams of your server. Then run XINFO GROUPS on each one.",
              "voice": "Run scan with the type stream to find the streams of your server. Then run X info groups on each one.",
              "mark": ["page"], "line": [0, 1]},
             {"say": "Look at pending and lag. A group with old pending entries and no claim loop has stuck work.",
              "mark": ["page"], "line": [1], "notes": [["top", "old pending, no claim: stuck", "danger"]]},
         ]},
    ],
}


# from the notebook on, the call of the barista has no part in the story until the return: hide its line
for _st in STORY["steps"][4:-1]:
    if not _st.get("flat"):
        _st.setdefault("links", {})
        _st["links"] = dict(_st["links"], **{HC: "hide"})


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "something"}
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
    out = ROOT / "content/story/msg-12.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flat = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min, "
          f"{code} with code, {flat} flat pictures")
