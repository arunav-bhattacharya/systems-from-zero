#!/usr/bin/env python3
"""The story video of shard-08, "DynamoDB under the hood: partitions, routers and capacity": writes
content/story/shard-08.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/shard08_stage.py):
the same supermarket, the same door clerk, aisles, stacker, gauge, split card, stand by the door and notebook, and it
plays alone.

The plan:
- The place: your supermarket on the day of a big sale. The shop is a DynamoDB table, and each aisle is a partition.
- The people: Anna, a shopper who brings a write (your app); Ben, the stacker of aisle one (the leader replica of a partition); the door clerk (the request router), who has no name.
- The stake: in the sale, the door clerk turns shoppers away at one aisle, while the shop has spare room. Nobody knows why.
- Steps 1 to 4 (part 1): one write for ACCT#A-1001; the router checks the sender, reads the routing data (MemDS), hashes the key to a range; a sequence diagram of the write (leader, log record, copies in other zones with Multi-Paxos, quorum on disk, OK; strong and eventual reads); the capacity units with the measured costs 1.0, 1.0, 0.5 and the 1.5 KB and 5 KB items.
- Steps 5 to 8 (part 2): the ceiling of 3,000 read and 1,000 write units; the paper example 3,200 -> 4 of 800, 3,600 -> 900, 6,000 -> 8 of 750, 5,000 -> 8 of 625, never a merge, three causes of a split (afterSplits); the hot total of M-0042, 1,500 updates, about 500 refused, the lab test of 5,000 in ten seconds in both modes; the four throttle reasons (KeyRange against ProvisionedThroughputExceeded) and Local that throttled 0 of 1,000.
- Steps 9 to 12 (part 3): the first fix fails (more units); the docs example of 400 units over 4 partitions, 150 on the fourth, 250 used; burst capacity (300 s, 15,000 saved units, a bucket by Ben); adaptive capacity (over 99.99%) and global admission control; on-demand mode (4,000 and 12,000, double the previous peak, 30 minutes, 40,000, the lab model, Local enforces nothing).
- Steps 13 to 15 (part 4): the stand by the door (a GSI by paymentId) and the notebook (the stream) get the write after the OK; eventual reads only (a validation error); each index costs a write (1.0 and 1.0), back-pressure and a hot index key; the stream (24 hours, exactly once, the order of one item, INSERT then MODIFY) and TTL.
- Steps 16 to 17 (part 5): the payments table (on-demand, a cap of 24,000 and 8,000, two indexes, a stream, deletion protection, Terraform); Local returns warm null, TTL works, point-in-time recovery is an unknown operation, delete-table is refused.
- Step 18: how to do it on your own computer (Local, the lab tests: 11 fail, then 11 pass, the demo). Step 19: the return.
- The first fix that fails: raise the capacity of the table. The hot item still has 1,000 write units a second, because one item lives in one aisle.
- The turn: read the reason of the throttle. A KeyRange reason needs a better key; a ProvisionedThroughputExceeded reason needs more units or on-demand. Burst, adaptive capacity and on-demand lend spare units, inside the ceiling of an aisle.
- The real thing: the put-item and get-item boxes with their costs, PartitionModel.kt (afterSplits, the adaptive part of serve) and its tests, the output of LocalNeverThrottlesDemo, the GSI and stream box, the payments create-table and its output, in code panels.
- The cost or the limit: a split cannot help one hot item or keys written in order; a GSI lags and a thin one throttles the table; on-demand throttles past double the peak; Local enforces no capacity, so a laptop test shows no throttle.
- The return: the next sale, Anna's write goes to the payments table. In your code, look for the catch of a throttle: does it log the reason, or does it only raise the capacity?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from shard08_stage import STAGE, A_R, R_1, R_2, S_1   # noqa: E402
from flat import seq                                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
LESSON = json.loads((ROOT / "content/lessons/shard-08.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try") or {}
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "run": (LAB / "solution/kotlin/sfz/shard/l08/PartitionModel.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/shard/l08/PartitionModelTest.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/shard/l08/demo/LocalNeverThrottlesDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] for s in LESSON["sections"]) + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the command of the lab, as the lesson gives it ("from the labs folder")
    "task": "cd labs && " + LESSON["lab"]["run"],
}


def _flat(s):
    return re.sub(r"\s+", " ", s)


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


BASE = ["anna", "router", "a1", "a2", "ben", "s2"]
CAP = BASE + ["gauge", "card"]
AFTER = BASE + ["stand", "book"]

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: Ben's bucket of saved units (burst capacity)
things["bucket"] = {"kind": "Bucket", "at": [-16, -4], "phone": None, "name": "Ben's saved units", "tag": "over",
                    "opts": {"fill": 0.1}}

SEQ_WRITE = seq(["Anna", "Door clerk", "Ben", "Copy"], [
    {"from": "Anna", "to": "Door clerk", "label": "PutItem"},
    {"from": "Door clerk", "to": "Ben", "label": "write"},
    {"from": "Ben", "to": "Ben", "label": "log record"},
    {"from": "Ben", "to": "Copy", "label": "log record"},
    {"from": "Copy", "to": "Ben", "label": "on disk", "kind": "reply"},
    {"from": "Ben", "to": "Door clerk", "label": "OK", "kind": "reply"},
    {"from": "Door clerk", "to": "Anna", "label": "OK", "kind": "reply"},
], label="One write: the router finds the leader, the leader logs it, a quorum stores it, then the OK")

STORY = {
    "slug": "shard-08", "lesson": "shard-08", "section": 0,
    "title": "One aisle, one stacker, one ceiling: inside DynamoDB",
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
        # ================= part 1: one write
        {"part": 0, "title": "In the sale, one aisle turns shoppers away",
         "chips": ["A DynamoDB table", "Each aisle is a partition", "Refused, with room to spare"],
         "show": BASE,
         "beats": [
             {"say": "It is the big sale at your supermarket. The shop has an aisle for each account, and the shoppers bring writes.",
              "mark": ["a1", "a2"], "notes": [["top", "an aisle for each account", "sand"]]},
             {"say": "Anna brings a write for `ACCT#A-1001`. The door clerk sends her to aisle 1.",
              "voice": "Anna brings a write for account A one zero zero one. The door clerk sends her to aisle one.",
              "mark": ["router"], "move": [[A_R, "req", 0], [R_1, "req", 900]]},
             {"say": "Ben, the stacker of aisle 1, puts the item on the shelf and says OK.",
              "voice": "Ben, the stacker of aisle one, puts the item on the shelf and says OK.",
              "mark": ["ben"], "move": [[R_1, "back", 0, "back"], [A_R, "back", 700, "back"]]},
             {"say": "Later in the sale, the door clerk turns shoppers away at one aisle. But the shop has spare room.",
              "mark": ["a1"], "move": [[R_1, "kill", 0]], "notes": [["top", "refused, with room to spare", "danger"]]},
             {"say": "In the code, the shop is a DynamoDB table, and each aisle is a partition. Why does one aisle say no?",
              "mark": ["a1"], "notes": [["top", "an aisle: a partition", "sand"]]},
         ]},
        {"part": 0, "title": "The door clerk hashes the key to an aisle",
         "chips": ["`put-item` with `pk` `ACCT#A-1001`", "Router, metadata, MemDS", "The hash picks the aisle"],
         "show": BASE,
         "code": {"title": "the box, from the labs folder", "lines": cut("box1",
             "aws dynamodb put-item ...",
             "  --table-name ledger \\",
             "  --item '{\"pk\": {\"S\": \"ACCT#A-1001\"}, ...",
             "  --return-consumed-capacity TOTAL ...")},
         "beats": [
             {"say": "The door clerk is the request router. First, he checks who sent the request.",
              "mark": ["router"], "line": [0, 1], "move": [[A_R, "req", 0]]},
             {"say": "Then he looks up the aisle of the key. A metadata service keeps that routing data in memory, in MemDS.",
              "voice": "Then he looks up the aisle of the key. A metadata service keeps that routing data in memory, in mem D S.",
              "mark": ["router"], "notes": [["top", "the routing data: MemDS", "plain"]]},
             {"say": "DynamoDB hashes the partition key, `ACCT#A-1001`. Each partition owns one unbroken range of the hash values.",
              "voice": "DynamoDB hashes the partition key, account A one zero zero one. Each partition owns one unbroken range of the hash values.",
              "mark": ["a1"], "line": [2], "move": [[R_1, "req", 0]], "notes": [["left", "one range of hash values", "plain"]]},
             {"say": "So the hash, not the name, picks the aisle. You never see these machines, because AWS runs them.",
              "voice": "So the hash, not the name, picks the aisle. You never see these machines, because A W S runs them.",
              "mark": ["a1"]},
         ]},
        {"part": 0, "title": "Ben says OK once a quorum has the write",
         "chips": ["Multi-Paxos elects a leader", "Log, copy, quorum, OK", "An eventual read can miss it"],
         "flat": {"svg": SEQ_WRITE},
         "beats": [
             {"say": "Anna sends the put, and the door clerk passes it to Ben.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Each aisle has copies in other buildings: Availability Zones, separate data centres in one Region.",
              "n": 2, "hi": ["p:Copy"]},
             {"say": "The copies elect one leader with Multi-Paxos. Here Ben is the leader, and only the leader takes writes.",
              "voice": "The copies elect one leader with multi Paxos. Here Ben is the leader, and only the leader takes writes.",
              "n": 2, "hi": ["p:Ben"]},
             {"say": "Ben writes a log record and sends it to his copies.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Once a quorum stores it on disk, Ben says OK.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "A strong read goes to Ben. An eventual read, the default, can ask any copy, so it can miss a new write.",
              "n": 7, "hi": ["p:Copy"]},
         ]},
        {"part": 0, "title": "Each request has a price in capacity units",
         "chips": ["`--return-consumed-capacity TOTAL`", "Write 1.0, strong 1.0, eventual 0.5", "Size raises the price"],
         "show": BASE,
         "code": {"title": "the box, and its output on the test Mac", "lines": cut("box1",
             "aws dynamodb put-item ...",
             "1.0",
             "aws dynamodb get-item ...",
             "  --consistent-read ...",
             "-4250 1.0",
             "aws dynamodb get-item ...",
             "  --no-consistent-read ...",
             "-4250 0.5")},
         "beats": [
             {"say": "Each request has a price. DynamoDB counts it in capacity units, and the AWS docs define them.",
              "voice": "Each request has a price. DynamoDB counts it in capacity units, and the A W S docs define them.",
              "mark": ["ben"], "notes": [["top", "a price for each request", "plain"]]},
             {"say": "One write unit pays for each 1 KB written. One read unit pays for a strong read of up to 4 KB.",
              "voice": "One write unit pays for each kilobyte written. One read unit pays for a strong read of up to four kilobytes.",
              "mark": ["ben"]},
             {"say": "An eventual read costs half a unit. Make a guess: what does each request for this small item cost?",
              "mark": ["anna"], "line": [0, 2, 5]},
             {"say": "On the test Mac, the write cost 1.0, and the strong read 1.0. The eventual read cost 0.5.",
              "voice": "On the test Mac, the write cost one unit, and the strong read one. The eventual read cost one half.",
              "mark": ["ben"], "line": [1, 4, 7], "notes": [["top", "1.0, 1.0, then 0.5", "mint"]]},
             {"say": "An item of about 5 KB cost 5.0 to write and 2.0 to read strongly. So how many units can Ben serve?",
              "voice": "An item of about five kilobytes cost five units to write and two to read strongly. So how many units can Ben serve?",
              "mark": ["ben"], "notes": [["top", "5 KB: 5.0, then 2.0", "plain"]]},
         ]},
        # ================= part 2: the ceiling of a partition
        {"part": 1, "title": "Ben serves at most 1,000 write units a second",
         "chips": ["3,000 read and 1,000 write units", "3,200 units: 4 aisles of 800", "Ben near his limit"],
         "show": CAP, "set": {"card": {"rows": ["", "", ""]}, "gauge": {"value": 0.4}},
         "code": {"title": "Size a table by hand", "lines": cut("worked",
             "writes: ceil(3,200 / 1,000) = 4",
             "reads:  ceil(12,000 / 3,000) = 4",
             "partitions = max(4, 4) = 4")},
         "beats": [
             {"say": "Each stacker has a speed limit. A partition serves at most 3,000 read units and 1,000 write units a second.",
              "voice": "Each stacker has a speed limit. A partition serves at most three thousand read units and one thousand write units a second.",
              "mark": ["gauge"], "notes": [["top", "the ceiling of a partition", "plain"]]},
             {"say": "So a table with more capacity gets more aisles. Take 3,200 write units and 12,000 read units.",
              "voice": "So a table with more capacity gets more aisles. Take three thousand two hundred write units and twelve thousand read units.",
              "mark": ["card"], "line": [0, 1]},
             {"say": "The writes need 4 aisles, and the reads need 4. The table gets 4 aisles of 800 units each.",
              "voice": "The writes need four aisles, and the reads need four. The table gets four aisles of eight hundred units each.",
              "mark": ["card"], "line": [2], "set": {"card": {"rows": ["4 of 800", "", ""]}, "gauge": {"value": 0.8}}},
             {"say": "At 3,600, each share becomes 900. Ben is close to his limit.",
              "voice": "At three thousand six hundred, each share becomes nine hundred. Ben is close to his limit.",
              "mark": ["gauge"], "set": {"card": {"rows": ["4 of 800", "4 of 900", ""]}, "gauge": {"value": 0.9}}},
         ]},
        {"part": 1, "title": "Past the ceiling, each aisle splits in two",
         "chips": ["`afterSplits` doubles the count", "6,000: 8 of 750; 5,000: 8 of 625", "An aisle never merges"],
         "show": CAP, "set": {"card": {"rows": ["4 of 800", "4 of 900", ""]}, "gauge": {"value": 0.9}},
         "code": {"title": "PartitionModel.kt and its test", "lines": cut("run test",
             "var n = current",
             "while (n < needed) n *= 2",
             "return n",
             "t.updateProvisioned(6_000)",
             "  ...isEqualTo(8 to 750)",
             "t.updateProvisioned(5_000)",
             "  ...isEqualTo(8 to 625)")},
         "beats": [
             {"say": "Now the sale grows to 6,000 write units. A share of 1,500 passes the ceiling.",
              "voice": "Now the sale grows to six thousand write units. A share of one thousand five hundred passes the ceiling.",
              "mark": ["gauge"], "line": [3], "set": {"gauge": {"value": 1}}},
             {"say": "So each aisle is cut in two, with a stacker for each half: 8 aisles of 750.",
              "voice": "So each aisle is cut in two, with a stacker for each half: eight aisles of seven hundred fifty.",
              "mark": ["a1", "a2"], "line": [0, 1, 2, 4], "set": {"card": {"rows": ["4 of 800", "4 of 900", "8 of 750"]}, "gauge": {"value": 0.75}},
              "notes": [["top", "each aisle splits in two", "sand"]]},
             {"say": "After the sale, the table drops to 5,000. It keeps 8 aisles, at 625 each.",
              "voice": "After the sale, the table drops to five thousand. It keeps eight aisles, at six hundred twenty-five each.",
              "mark": ["card"], "line": [5, 6], "set": {"card": {"rows": ["4 of 900", "8 of 750", "8 of 625"]}, "gauge": {"value": 0.62}}},
             {"say": "An aisle never merges. The paper names three causes of a split: the capacity, the size and the traffic.",
              "mark": ["card"], "notes": [["top", "capacity, size, traffic", "plain"]]},
             {"say": "A full aisle splits for size, and the lab model uses 10 GB. A busy aisle splits at a point that it picks from the keys it saw.",
              "voice": "A full aisle splits for size, and the lab model uses ten gigabytes. A busy aisle splits at a point that it picks from the keys it saw.",
              "mark": ["a1"]},
         ]},
        {"part": 1, "title": "One hot item stays on one shelf",
         "chips": ["`MERCH#M-0042#TOTAL` at 1,500", "40 partitions, 5,000 refused in 10 s", "No split helps one item"],
         "show": CAP, "set": {"card": {"rows": ["4 of 900", "8 of 750", "8 of 625"]}, "gauge": {"value": 0.62}},
         "code": {"title": "PartitionModelTest.kt", "lines": cut("test",
             "...ProvisionedTable(wcu = 40_000)",
             "mapOf(\"MERCH#M-0042#TOTAL\" to 1_500)",
             "(1..10).sumOf { provisioned.serve(hot)...",
             "  ...isEqualTo(5_000)",
             "val onDemand = OnDemandTable()",
             "(1..10).sumOf { onDemand.serve(hot)...",
             "  ...isEqualTo(5_000)")},
         "beats": [
             {"say": "But one item does not split. The total of the shop `M-0042` is one item, on the shelf of Ben.",
              "voice": "But one item does not split. The total of the shop M zero zero four two is one item, on the shelf of Ben.",
              "mark": ["ben"], "notes": [["left", "one item: M-0042 total", "plain"]]},
             {"say": "In the sale, it gets 1,500 updates a second. Make a guess: what happens?",
              "voice": "In the sale, it gets one thousand five hundred updates a second. Make a guess: what happens?",
              "mark": ["gauge"], "set": {"gauge": {"value": 1}}, "move": [[R_1, "req", 0]]},
             {"say": "About 500 a second are refused, however much capacity the table has.",
              "voice": "About five hundred a second are refused, however much capacity the table has.",
              "mark": ["ben"], "move": [[R_1, "kill", 0]], "notes": [["left", "about 500 a second refused", "danger"]]},
             {"say": "The lab test agrees. A table of 40,000 units has 40 aisles, and in 10 seconds 5,000 writes are refused.",
              "voice": "The lab test agrees. A table of forty thousand units has forty aisles, and in ten seconds five thousand writes are refused.",
              "mark": ["gauge"], "line": [0, 1, 2, 3]},
             {"say": "An on-demand table refuses the same 5,000. A split cannot help one hot item, or a key range written in order.",
              "voice": "An on demand table refuses the same five thousand. A split cannot help one hot item, or a key range written in order.",
              "mark": ["ben"], "line": [4, 5, 6], "notes": [["top", "no split helps one item", "danger"]]},
         ]},
        {"part": 1, "title": "The reason of a throttle names the fix",
         "chips": ["`TableWriteKeyRangeThroughputExceeded`", "KeyRange: a hot aisle, both modes", "Local throttles 0 of 1,000"],
         "show": CAP, "set": {"card": {"rows": ["4 of 900", "8 of 750", "8 of 625"]}, "gauge": {"value": 1}},
         "code": {"title": "Output of LocalNeverThrottlesDemo", "lines": cut("box2 demo",
             "provisioned: 1 RCU, 1 WCU",
             "wrote 1,000 items in 0.6 s, ...",
             "write units consumed: 1,000.0",
             "throttled: 0")},
         "beats": [
             {"say": "That refusal is a throttle. The AWS docs list four reasons for a throttle.",
              "voice": "That refusal is a throttle. The A W S docs list four reasons for a throttle.",
              "mark": ["router"], "move": [[R_1, "kill", 0]]},
             {"say": "A reason with `KeyRangeThroughputExceeded` means a hot partition. It occurs in both capacity modes.",
              "voice": "A reason with key range throughput exceeded means a hot partition. It occurs in both capacity modes.",
              "mark": ["a1"], "notes": [["left", "KeyRange: a hot aisle", "danger"]]},
             {"say": "A reason with `ProvisionedThroughputExceeded` means that the table or index used its units. More capacity fixes only that second reason.",
              "voice": "A reason with provisioned throughput exceeded means that the table or index used its units. More capacity fixes only that second reason.",
              "mark": ["gauge"], "notes": [["right", "Provisioned: the table is full", "plain"]]},
             {"say": "Your laptop cannot show a throttle. DynamoDB Local ignores provisioned throughput, and it has no partitions.",
              "mark": ["router"]},
             {"say": "A demo gives a table 1 write unit, and 8 threads send 1,000 writes. On the test Mac, Local throttled 0.",
              "voice": "A demo gives a table one write unit, and eight threads send one thousand writes. On the test Mac, Local throttled zero.",
              "mark": ["gauge"], "line": [0, 1, 2, 3], "notes": [["left", "Local: throttled 0", "danger"]]},
         ]},
        # ================= part 3: provisioned or on-demand
        {"part": 2, "title": "More units do not fix one hot aisle",
         "chips": ["400 units over 4 aisles", "The fourth gets 150, its share is 100", "The table uses 250 of 400"],
         "show": CAP, "set": {"card": {"rows": ["4 of 100", "", ""]}, "gauge": {"value": 1}},
         "code": {"title": "PartitionModelTest.kt", "lines": cut("test",
             "...wcu = 400, partitions = 4,", "  adaptive = false)",
             "on(0, 4, 50) + on(1, 4, 50) + ...",
             "  ... + on(3, 4, 150)",
             "assertThat(r.admitted).isEqualTo(250)",
             "  ...containsExactly(0, 0, 0, 50)")},
         "beats": [
             {"say": "So you raise the capacity of the table. The hot item still has 1,000 write units a second.",
              "voice": "So you raise the capacity of the table. The hot item still has one thousand write units a second.",
              "mark": ["gauge"], "move": [[R_1, "kill", 0]], "notes": [["top", "first fix fails: more units", "danger"]]},
             {"say": "The trouble is the share of one aisle. In the AWS docs, 400 units go to 4 partitions, 100 each.",
              "voice": "The trouble is the share of one aisle. In the A W S docs, four hundred units go to four partitions, one hundred each.",
              "mark": ["card"], "line": [0, 1]},
             {"say": "The fourth partition gets 150 writes a second, and the others get 50.",
              "voice": "The fourth partition gets one hundred fifty writes a second, and the others get fifty.",
              "mark": ["a1"], "line": [2, 3], "move": [[R_1, "req", 0], [R_2, "req", 300]]},
             {"say": "In the first design, the fourth refused 50 a second. The table used only 250 of its 400 units.",
              "voice": "In the first design, the fourth refused fifty a second. The table used only two hundred fifty of its four hundred units.",
              "mark": ["a1"], "line": [4, 5], "move": [[R_1, "kill", 0]], "notes": [["left", "250 of 400 used", "danger"]]},
             {"say": "So DynamoDB added three fixes, one after another.",
              "mark": ["ben"]},
         ]},
        {"part": 2, "title": "Burst capacity saves five minutes of unused units",
         "chips": ["`BURST_SECONDS = 300`", "15,000 saved units", "Then the throttle comes back"],
         "show": CAP + ["bucket"], "set": {"card": {"rows": ["4 of 100", "", ""]}, "gauge": {"value": 0.5}, "bucket": {"fill": 0.1}},
         "code": {"title": "PartitionModelTest.kt", "lines": cut("test",
             "repeat(300) { t.serve(on(3, 4, 50)) }",
             "assertThat(t.burst[3]).isEqualTo(15_000)",
             "val spike = on(3, 4, 150)",
             "val first300 = (1..300).sumOf ...",
             "assertThat(first300).isZero()",
             "assertThat(t.serve(spike).throttled)...",
             "  ...isEqualTo(50)")},
         "beats": [
             {"say": "The first fix is burst capacity. Ben keeps the units that his aisle did not use, in a bucket.",
              "mark": ["bucket"], "notes": [["left", "the bucket: saved units", "sand"]]},
             {"say": "The docs say that DynamoDB keeps up to 300 seconds of unused capacity.",
              "voice": "The docs say that DynamoDB keeps up to three hundred seconds of unused capacity.",
              "mark": ["bucket"], "line": [0]},
             {"say": "Ben ran at 50 of his 100 for five minutes. He saved 15,000 units.",
              "voice": "Ben ran at fifty of his one hundred for five minutes. He saved fifteen thousand units.",
              "mark": ["bucket"], "line": [0, 1], "set": {"bucket": {"fill": 1, "drip": True}}, "notes": [["left", "15,000 units saved", "mint"]]},
             {"say": "That pays for 150 writes a second for 300 more seconds.",
              "voice": "That pays for one hundred fifty writes a second for three hundred more seconds.",
              "mark": ["gauge"], "line": [2, 3, 4], "set": {"bucket": {"fill": 0.5}, "gauge": {"value": 0.9}}, "move": [[R_1, "req", 0]]},
             {"say": "Then the bucket is empty, and the throttle comes back.",
              "mark": ["bucket"], "line": [5, 6], "set": {"bucket": {"fill": 0}, "gauge": {"value": 1}}, "move": [[R_1, "kill", 0]],
              "notes": [["left", "empty: 50 refused again", "danger"]]},
         ]},
        {"part": 2, "title": "Adaptive capacity lends the hot aisle spare units",
         "chips": ["`if (adaptive)` in `serve`", "Over 99.99% of skew throttles gone", "Inside the table total"],
         "show": CAP, "set": {"card": {"rows": ["4 of 100", "", ""]}, "gauge": {"value": 1}},
         "code": {"title": "PartitionModel.kt", "lines": cut("run",
             "if (adaptive) {",
             "  var spare = wcu - admitted.sum()",
             "  for (p in 0 until partitions) {",
             "    val extra = minOf(...",
             "      PARTITION_MAX_WCU - admitted[p], ...",
             "    admitted[p] += extra",
             "    spare -= extra")},
         "beats": [
             {"say": "The second fix is adaptive capacity. The hot aisle gets the unused units of the whole table.",
              "mark": ["gauge"], "line": [0, 1], "set": {"gauge": {"value": 0.7}}, "notes": [["top", "adaptive: lend spare units", "mint"]]},
             {"say": "The loan stays inside the total of the table and the ceiling of one partition. In the lab, the fourth aisle then serves all 150.",
              "voice": "The loan stays inside the total of the table and the ceiling of one partition. In the lab, the fourth aisle then serves all one hundred fifty.",
              "mark": ["a1"], "line": [2, 3, 4, 5, 6], "move": [[R_1, "req", 0], [R_1, "back", 900, "back"]]},
             {"say": "The paper says that it removed over 99.99% of the throttling from skewed access.",
              "voice": "The paper says that it removed over ninety-nine point nine nine percent of the throttling from skewed access.",
              "mark": ["gauge"], "notes": [["right", "over 99.99% removed", "mint"]]},
             {"say": "The docs add that it can move a busy item to a partition of its own.",
              "mark": ["a2"]},
             {"say": "The third fix is global admission control. A central service tracks the tokens of each table, and each door clerk keeps a local bucket.",
              "mark": ["router"], "notes": [["top", "each router: a token bucket", "plain"]]},
         ]},
        {"part": 2, "title": "On-demand: you set nothing, and pay per request",
         "chips": ["`PAY_PER_REQUEST`", "4,000 at first, then double the peak", "Past double in 30 minutes: throttles"],
         "show": CAP, "set": {"card": {"rows": ["4 of 1000", "", ""]}, "gauge": {"value": 0.5}},
         "code": {"title": "PartitionModelTest.kt", "lines": cut("test",
             "val t = OnDemandTable()",
             "t.serve(everywhere(4, 1_500)).throttled...",
             "  ...isEqualTo(2_000)",
             "// 6,000 asked, 4,000 admitted",
             "t.serve(everywhere(8, 1_000)).throttled...",
             "  ...isZero()",
             "// 8,000 = double 4,000")},
         "beats": [
             {"say": "The other mode is on-demand: you set nothing, and you pay for each request. The ceiling of each aisle stays.",
              "voice": "The other mode is on demand: you set nothing, and you pay for each request. The ceiling of each aisle stays.",
              "mark": ["router"], "notes": [["top", "on-demand: PAY_PER_REQUEST", "plain"]]},
             {"say": "A new table takes up to 4,000 writes and 12,000 reads a second. After that, it takes up to double its previous peak at once.",
              "voice": "A new table takes up to four thousand writes and twelve thousand reads a second. After that, it takes up to double its previous peak at once.",
              "mark": ["gauge"], "line": [0]},
             {"say": "In the lab model, a new table admits 4,000 of 6,000 writes. Then 8,000 pass, double the peak.",
              "voice": "In the lab model, a new table admits four thousand of six thousand writes. Then eight thousand pass, double the peak.",
              "mark": ["card"], "line": [1, 2, 3, 4, 5, 6], "set": {"card": {"rows": ["4 of 1000", "8 of 1000", ""]}}},
             {"say": "Past double within 30 minutes, you can be throttled. The default quota is 40,000 units of each for a table, and you can set a lower maximum.",
              "voice": "Past double within thirty minutes, you can be throttled. The default quota is forty thousand units of each for a table, and you can set a lower maximum.",
              "mark": ["gauge"], "notes": [["right", "quota: 40,000 of each", "plain"]]},
             {"say": "On the test Mac, Local switched the modes at once and counted 0 decreases. It enforces no setting.",
              "voice": "On the test Mac, Local switched the modes at once and counted zero decreases. It enforces no setting.",
              "mark": ["router"]},
             {"say": "So what happens after Ben says OK?",
              "mark": ["ben"]},
         ]},
        # ================= part 4: indexes and streams
        {"part": 3, "title": "The stand by the door gets the write later",
         "chips": ["A GSI by `paymentId`", "Updated after the OK", "Eventual reads only"],
         "show": AFTER,
         "code": {"title": "the box, and its error on the test Mac", "lines": cut("box4",
             "aws dynamodb query ...",
             "  --index-name byPayment ...",
             "  --consistent-read",
             "An error occurred (ValidationException) ...",
             "  ...Consistent reads are not supported",
             "  on global secondary indexes")},
         "beats": [
             {"say": "Ben says OK. Only then do the stand by the door and the notebook get a copy of the write.",
              "mark": ["stand"], "move": [[R_1, "back", 0, "back"], [S_1, "write", 700]], "notes": [["top", "after the OK, not before", "sand"]]},
             {"say": "The stand is a global secondary index, a GSI. It is a second copy of the items, arranged by another attribute, `paymentId`.",
              "voice": "The stand is a global secondary index, a G S I. It is a second copy of the items, arranged by another attribute, payment id.",
              "mark": ["stand"], "notes": [["left", "the stand: a GSI", "sand"]]},
             {"say": "A GSI has partitions and ceilings of its own. DynamoDB updates it later, so it answers only eventual reads.",
              "voice": "A G S I has partitions and ceilings of its own. DynamoDB updates it later, so it answers only eventual reads.",
              "mark": ["stand"], "line": [0, 1]},
             {"say": "On the test Mac, a consistent query on the index failed with a validation error. Consistent reads are not supported there.",
              "mark": ["stand"], "line": [2, 3, 4, 5], "notes": [["left", "ValidationException", "danger"]]},
         ]},
        {"part": 3, "title": "Each copy costs a write; a thin stand throttles",
         "chips": ["`--return-consumed-capacity INDEXES`", "Table 1.0 and index 1.0", "Back-pressure from a GSI"],
         "show": AFTER,
         "code": {"title": "the box, and its output on the test Mac", "lines": cut("box4",
             "aws dynamodb put-item ...",
             "  --return-consumed-capacity INDEXES ...",
             "    \"table\": 1.0,",
             "    \"index\": 1.0",
             "aws dynamodb update-item ...",
             "  ... 'SET #s = :settled' ...",
             "    \"table\": 1.0,",
             "    \"index\": 1.0")},
         "beats": [
             {"say": "Each index that holds an item costs a write when the item changes. Make a guess: what does the update to SETTLED cost on the index?",
              "voice": "Each index that holds an item costs a write when the item changes. Make a guess: what does the update to settled cost on the index?",
              "mark": ["stand"], "line": [4, 5]},
             {"say": "On the test Mac, the insert of a payment cost 1.0 on the table. It cost 1.0 on `byPayment`.",
              "voice": "On the test Mac, the insert of a payment cost one unit on the table. It cost one unit on the index.",
              "mark": ["a1", "stand"], "line": [0, 1, 2, 3], "move": [[S_1, "write", 0]], "notes": [["top", "table 1.0, index 1.0", "plain"]]},
             {"say": "The update to SETTLED cost the same, because the index keeps the status too.",
              "voice": "The update to settled cost the same, because the index keeps the status too.",
              "mark": ["stand"], "line": [6, 7], "move": [[S_1, "write", 0]]},
             {"say": "The docs warn about back-pressure. If the stand has too little write capacity, the writes to the table are throttled.",
              "voice": "The docs warn about back pressure. If the stand has too little write capacity, the writes to the table are throttled.",
              "mark": ["stand"], "move": [[R_1, "kill", 0]], "notes": [["left", "back-pressure from a GSI", "danger"]]},
             {"say": "A hot index key does the same: `merchantId` with `M-0042`, or `status` with three values.",
              "voice": "A hot index key does the same: merchant id with M zero zero four two, or status with three values.",
              "mark": ["stand"]},
         ]},
        {"part": 3, "title": "The notebook keeps each change for a day",
         "chips": ["DynamoDB Streams, `NEW_AND_OLD_IMAGES`", "`INSERT`, then `MODIFY`", "TTL deletes come days later"],
         "show": AFTER, "set": {"book": {"rows": 0}},
         "code": {"title": "the box, and its output on the test Mac", "lines": cut("box4",
             "aws dynamodbstreams get-records ...",
             "  --query 'Records[].[eventName, ...",
             "INSERT None AUTHORIZED",
             "MODIFY AUTHORIZED SETTLED")},
         "beats": [
             {"say": "The notebook is the stream, DynamoDB Streams: the change log of the table. Another program can read it and copy each change.",
              "mark": ["book"], "line": [0, 1], "notes": [["right", "the notebook: the stream", "sand"]]},
             {"say": "It keeps each change for up to 24 hours, and each record appears exactly once.",
              "voice": "It keeps each change for up to twenty-four hours, and each record appears exactly once.",
              "mark": ["book"], "set": {"book": {"rows": 1}}},
             {"say": "The records of one item come in the order of its changes. On the test Mac: `INSERT`, then `MODIFY` from AUTHORIZED to SETTLED.",
              "voice": "The records of one item come in the order of its changes. On the test Mac: an insert, then a modify from authorized to settled.",
              "mark": ["book"], "line": [2, 3], "set": {"book": {"rows": 2}}, "notes": [["right", "INSERT, then MODIFY", "plain"]]},
             {"say": "TTL deletes an item after the time in an attribute that you name. The deletes come within a few days, and they cost no write units.",
              "voice": "T T L deletes an item after the time in an attribute that you name. The deletes come within a few days, and they cost no write units.",
              "mark": ["a1"], "notes": [["left", "TTL: within a few days", "plain"]]},
             {"say": "Each delete reaches the stream as a service deletion. Until then, a read still sees the item.",
              "mark": ["book"], "set": {"book": {"rows": 3}}},
         ]},
        # ================= part 5: create the payments table
        {"part": 4, "title": "The payments table: on-demand, capped and protected",
         "chips": ["`create-table` with six settings", "Max 24,000 reads, 8,000 writes", "`delete-table` fails while protected"],
         "show": AFTER, "set": {"book": {"rows": 2}},
         "code": {"title": "the box: create-table", "lines": cut("box5",
             "aws dynamodb create-table ...",
             "  --table-name payments \\",
             "  --billing-mode PAY_PER_REQUEST \\",
             "  --on-demand-throughput ...",
             "    ...MaxWriteRequestUnits=8000 \\",
             "  --global-secondary-indexes ...",
             "  --stream-specification ...",
             "  --deletion-protection-enabled \\")},
         "beats": [
             {"say": "Now you open the real shop: the payments table. A sale day is many times a quiet night, so you choose on-demand.",
              "voice": "Now you open the real shop: the payments table. A sale day is many times a quiet night, so you choose on demand.",
              "mark": ["router"], "line": [0, 1, 2]},
             {"say": "The partition key `pk` spreads the accounts over the aisles. The sort key `sk` orders the items of one account.",
              "voice": "The partition key, P K, spreads the accounts over the aisles. The sort key, S K, orders the items of one account.",
              "mark": ["a1", "a2"], "notes": [["top", "pk HASH, sk RANGE", "plain"]]},
             {"say": "A cap of 24,000 reads and 8,000 writes throttles a runaway retry loop. So the loop is throttled, not billed.",
              "voice": "A cap of twenty-four thousand reads and eight thousand writes throttles a runaway retry loop. So the loop is throttled, not billed.",
              "mark": ["router"], "line": [3, 4], "notes": [["top", "a cap: 24,000 and 8,000", "mint"]]},
             {"say": "The table also gets two stands, `byPayment` and `byMerchant`, and a stream of new and old images.",
              "voice": "The table also gets two stands, by payment and by merchant, and a stream of new and old images.",
              "mark": ["stand", "book"], "line": [5, 6]},
             {"say": "Deletion protection makes `delete-table` fail until someone turns it off. Keep these settings in a file of your infrastructure tool, such as Terraform.",
              "voice": "Deletion protection makes a delete of the table fail until someone turns it off. Keep these settings in a file of your infrastructure tool, such as Terraform.",
              "mark": ["a1"], "line": [7], "notes": [["right", "deletion protection: on", "mint"]]},
         ]},
        {"part": 4, "title": "Local takes the table, but not every call",
         "chips": ["`warm: null`", "Point-in-time recovery: unknown", "`delete-table` refused"],
         "show": AFTER, "set": {"book": {"rows": 2}},
         "code": {"title": "Output on the test Mac", "lines": cut("box5",
             "\"warm\": null,",
             "\"protected\": true",
             "\"Enabled\": true,",
             "(UnknownOperationException) ...",
             "...UpdateContinuousBackups operation...",
             "(ValidationException) when calling the",
             "DeleteTable operation: Resource cannot be",
             "...currently protected against deletion")},
         "beats": [
             {"say": "The box adds warm throughput, the load that a new table can take at once. Local accepted it and returned null.",
              "mark": ["router"], "line": [0], "notes": [["top", "warm: null", "plain"]]},
             {"say": "Then come three more calls: TTL, point-in-time recovery, and a delete of the table. Make a guess: which calls fail on Local?",
              "voice": "Then come three more calls: T T L, point in time recovery, and a delete of the table. Make a guess: which calls fail on Local?",
              "mark": ["a1"]},
             {"say": "TTL worked. The call for point-in-time recovery failed with `UnknownOperationException`.",
              "voice": "T T L worked. The call for point in time recovery failed as an unknown operation.",
              "mark": ["a1"], "line": [2, 3, 4], "notes": [["left", "PITR: unknown on Local", "danger"]]},
             {"say": "And `delete-table` failed, because the table is protected against deletion. That failure proves the setting.",
              "voice": "And the delete of the table failed, because the table is protected against deletion. That failure proves the setting.",
              "mark": ["a1"], "line": [1, 5, 6, 7], "notes": [["right", "delete refused: protected", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, the AWS CLI, Gradle", "11 tests fail, then pass", "Local never throttles"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("box1 box2 box5 task text demo",
             "docker compose -f env/dynamodb.yml up -d",
             "export AWS_ACCESS_KEY_ID=sfz AWS_SECRET_ACCESS_KEY=sfz ...",
             "aws dynamodb ... --endpoint-url http://localhost:8000 ...",
             "./gradlew :nosql:test --tests 'sfz.shard.l08.*'",
             "# On the test Mac, all 11 failed.",
             "labs/nosql/src/main/kotlin/sfz/shard/l08/PartitionModel.kt",
             "# Write Partitions.forNewTable and Partitions.afterSplits.",
             "# Write ProvisionedTable.serve in the order of its comment",
             "./gradlew :nosql:test --tests 'sfz.shard.l08.*'",
             "# On the test Mac, the solution passed all 11.",
             "./gradlew :nosql:demo -Pmain=sfz.shard.l08.demo...",
             "throttled: 0",
             "docker compose -f env/dynamodb.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start DynamoDB Local with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start DynamoDB Local with Docker.",
              "line": [0]},
             {"say": "Run the boxes with the AWS command line. Each command names the local endpoint, so nothing goes to AWS.",
              "voice": "Run the boxes with the A W S command line. Each command names the local endpoint, so nothing goes to A W S.",
              "line": [1, 2]},
             {"say": "Then run the lab tests with Gradle. They need no Docker, and on the test Mac all 11 failed at first.",
              "voice": "Then run the lab tests with Gradle. They need no Docker, and on the test Mac all eleven failed at first.",
              "line": [3, 4]},
             {"say": "In `PartitionModel.kt`, write the partition counts first. Then write the serve function of each table, in the order of its comment.",
              "voice": "In partition model dot K T, write the partition counts first. Then write the serve function of each table, in the order of its comment.",
              "line": [5, 6, 7]},
             {"say": "Run the tests again. On the test Mac, the solution passed all 11.",
              "voice": "Run the tests again. On the test Mac, the solution passed all eleven.",
              "line": [8, 9]},
             {"say": "Last, run the demo and read its 0 throttles. Then stop Local.",
              "voice": "Last, run the demo and read its zero throttles. Then stop Local.",
              "line": [10, 11, 12]},
         ]},
        {"part": 4, "title": "Back at the door, read the reason first",
         "chips": ["Catch the throttle", "KeyRange: a better key", "Provisioned: more units or on-demand"],
         "show": AFTER, "set": {"book": {"rows": 2}},
         "code": {"title": "LocalNeverThrottlesDemo.kt", "lines": cut("demo",
             "try {",
             "  val r = ddb.putItem {",
             "  ...",
             "} catch (e: ...",
             "  ProvisionedThroughputExceededException) {",
             "  throttled.incrementAndGet() ...",
             "}")},
         "beats": [
             {"say": "The next sale comes. Anna brings her next write to the payments table, and the door clerk sends her to an aisle.",
              "mark": ["anna"], "move": [[A_R, "req", 0], [R_1, "req", 900]]},
             {"say": "This time, a write throttles. Your code catches the exception, and you read its reason first.",
              "mark": ["router"], "line": [0, 1, 3, 4, 5], "move": [[R_1, "kill", 0]]},
             {"say": "A key range reason means a hot aisle. Spread the hot item over several keys, such as a counter spread over several items.",
              "mark": ["a1"], "notes": [["left", "KeyRange: spread the key", "mint"]]},
             {"say": "A provisioned throughput reason means that the table used its units. Then add units, or choose on-demand.",
              "voice": "A provisioned throughput reason means that the table used its units. Then add units, or choose on demand.",
              "mark": ["router"], "notes": [["right", "Provisioned: more units", "mint"]]},
             {"say": "In your code, look for the catch of a throttle. Does it log the reason, or does it only raise the capacity?",
              "mark": ["router"], "notes": [["top", "which reason do you read?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "bring", "ceiling", "routing", "thing", "string", "setting", "settings", "throttling", "something", "someone"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if len(re.split(r"(?<=[.!?])\s+", t)) != len(re.split(r"(?<=[.!?])\s+", bt["say"])):
                bad.append(f"step {s + 1} beat {b + 1}: say and voice have a different count of sentences")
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
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/shard-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
