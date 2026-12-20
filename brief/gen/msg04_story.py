#!/usr/bin/env python3
"""The story video of msg-04, "The cluster: KRaft, replicas and the ISR": writes content/story/msg-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg04_stage.py): the same coffee shop
notebook copied at two branches, the same people and the same objects, and it plays alone.

The plan:
- The place: your coffee shop, where Anna writes each card payment in the shop notebook, and two branches keep a copy. The till in front sends each sale.
- The people: Anna, the head clerk (the leader, broker 2), and Ben and Nina, who keep the copies at the two branches (the followers, brokers 1 and 3).
- The stake: one notebook on one disk. If that disk dies, nobody can write to payments-2, and the payments are gone. A sale that the till confirms must never be lost, also when a clerk falls ill.
- Steps 1 and 2 (part 1): one disk, one copy; three replicas, one leader that gives out the offsets, followers that fetch; the LEO; the layout of the box (broker 2 leads partition 0) and the default of 1 copy.
- Steps 3 and 4 (part 2): the paper trace 5, 6, 7 with Ben at 8 and Nina at 5 (a sequence diagram); the HW is the smallest LEO in the ISR, and consumers read only below it; advanceHighWatermark and isCommitted of the lab; acks=all is the default, acks=1 answers alone.
- Steps 5 to 7 (part 3): Anna falls ill, and two followers that decide alone make split brain; the controllers keep __cluster_metadata and agree by majority (KRaft); LeaderId 2, epoch 1, then LeaderId 3, epoch 3, LogEndOffset 120 and Lag 0; failover in 1.4 to 2.9 s; only an ISR member can lead, unclean election is off.
- Steps 8 to 11 (part 4): acks=all means the ISR now, and the ISR can shrink to Anna alone; the lab test with a floor of 1; the floor min.insync.replicas=2 with NewTopic; the demo: offset 0, node 3 stops, offset 1, floor 3 gives 13 NOT_ENOUGH_REPLICAS in 10 s and a TimeoutException, acks=1 writes offset 2; the error is retriable until delivery.timeout.ms.
- Steps 12 and 13 (part 5): two ways out of the ISR (session timeout 9000 ms, lag 30000 ms); the kill of node 3 (a sequence diagram); the latest offset stays at 14 until the fence, then 17, in 9 to 12 s; acks=all waits about 9 s.
- Step 14: how to do it on your own computer. Step 15: the return.
- The first fix that fails: count a line when Anna has it (acks=1), or trust acks=all with no floor: then the ISR shrinks to Anna alone, and one copy counts as safe.
- The turn: a line counts when each branch on the list has it (the HW); the managers vote by majority and pick only a branch on the list; the floor 2 makes the till fail loudly.
- The real thing: the kafka-topics and kafka-metadata-quorum output, ReplicatedPartition.append and advanceHighWatermark of the lab, NewTopic with min.insync.replicas, the output of AcksDemo, and the offsets after the kill, in code panels.
- The cost or the limit: acks=all waits for the slowest member of the ISR, and about 9 s for a dead one; a floor of 2 refuses writes when two brokers are down; a shorter session timeout can fence a live broker after a long pause.
- The return: back at the shop, Anna writes, Ben copies, and the mark moves again. In your cluster, look for replication factor 3, min.insync.replicas=2 and acks=all on the topics that hold money, and for NOT_ENOUGH_REPLICAS in the warnings.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg04_stage import STAGE, page, copy, desk, NINA, PB, PN, TP   # noqa: E402
from flat import seq                                                 # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-04"   # the lab tests on the test Mac, and the raw cluster output of the retrofit
LESSON = json.loads((ROOT / "content/lessons/msg-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "part": (LAB / "solution/java/sfz/msg/l04/ReplicatedPartition.java").read_text(),
    "ptest": (LAB / "test/kotlin/sfz/msg/l04/ReplicatedPartitionTest.kt").read_text(),
    "demo": (LAB / "demo/java/sfz/msg/l04/demo/AcksDemo.java").read_text(),
    "box1": _try_text(0), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs\n" + LESSON["lab"]["run"] + "\n" + LESSON["sections"][3]["try"]["code"]["run"],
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


ALL = ["page", "anna", "ben", "nina", "lb", "ln", "till"]
AT5 = {"page": page(5, 5), "lb": copy(5), "ln": copy(5)}
AT8 = {"page": page(8, 8), "lb": copy(8), "ln": copy(8)}
DOWN = {"nina": desk(NINA, bad=True)}

SEQ_HW = seq(["Till", "Anna", "Ben", "Nina"], [
    {"from": "Till", "to": "Anna", "label": "3 sales, acks=all"},
    {"from": "Anna", "to": "Anna", "label": "LEO 8"},
    {"from": "Ben", "to": "Anna", "label": "fetch from 5"},
    {"from": "Anna", "to": "Ben", "label": "lines 5 to 7: LEO 8", "kind": "reply"},
    {"from": "Nina", "to": "Anna", "label": "fetch from 5"},
    {"from": "Anna", "to": "Nina", "label": "lines 5 to 7: LEO 8", "kind": "reply"},
    {"from": "Anna", "to": "Anna", "label": "HW 5 -> 8"},
    {"from": "Anna", "to": "Till", "label": "acks=all: done", "kind": "reply"},
], label="The paper trace: the high watermark stays at 5 until the slow follower has lines 5 to 7, then the producer gets its answer")

SEQ_FENCE = seq(["Nina", "Managers", "Anna", "Till"], [
    {"from": "Nina", "to": "Nina", "label": "kill: no heartbeat"},
    {"from": "Till", "to": "Anna", "label": "3 sales, acks=1"},
    {"from": "Anna", "to": "Till", "label": "written", "kind": "reply"},
    {"from": "Anna", "to": "Anna", "label": "ISR 1,2,3: HW stays 14"},
    {"from": "Managers", "to": "Managers", "label": "9 s: fence broker 3"},
    {"from": "Managers", "to": "Anna", "label": "ISR = 1,2"},
    {"from": "Anna", "to": "Anna", "label": "HW 14 -> 17"},
], label="A dead follower holds the high watermark until the controller fences its broker")

STORY = {
    "slug": "msg-04", "lesson": "msg-04", "section": 0,
    "title": "One notebook, three copies: replicas, the ISR and KRaft",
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
        # ================= part 1: three copies, one leader
        {"part": 0, "title": "One notebook on one disk can lose everything",
         "chips": ["One partition on one broker", "A dead disk stops `payments-2`", "A lost disk loses the payments"],
         "show": ["page", "anna", "till"], "set": AT5,
         "beats": [
             {"say": "It is the morning rush at your coffee shop. Each card payment goes from the till into one notebook.",
              "mark": ["till"], "move": [[TP, "write", 0]]},
             {"say": "Anna writes each sale in the notebook and numbers its line. In Kafka, the notebook is one partition, such as `payments-2`.",
              "voice": "Anna writes each sale in the notebook and numbers its line. In Kafka, the notebook is one partition, such as payments two.",
              "mark": ["page"], "notes": [["top", "one partition, one disk", "sand"]]},
             {"say": "The number of a line is its offset. Today the notebook sits on the disk of one broker.",
              "mark": ["page"]},
             {"say": "Make a guess: what happens when that disk dies?",
              "mark": ["anna"]},
             {"say": "Nobody can write to the partition or read it. If the disk is gone for good, the payments are gone too.",
              "mark": ["page"], "dim": ["page", "anna"], "notes": [["top", "a dead disk: payments gone", "danger"]]},
         ]},
        {"part": 0, "title": "Anna writes, and two branches copy her lines",
         "chips": ["Replication factor 3, three brokers", "Broker 2 leads partition 0", "The default is 1 copy only"],
         "show": ALL, "set": AT5,
         "code": {"title": "kafka-topics.sh --describe", "lines": cut("box1",
             "Topic: payments ... ReplicationFactor: 3",
             "Partition: 0 Leader: 2 Replicas: 2,3,1",
             "             Isr: 2,3,1",
             "Partition: 1 Leader: 3 Replicas: 3,1,2",
             "             Isr: 3,1,2",
             "Partition: 2 Leader: 1 Replicas: 1,2,3",
             "             Isr: 1,2,3")},
         "beats": [
             {"say": "So the notebook gets copies at two branches, with Ben and Nina. In Kafka, each copy is a replica.",
              "mark": ["lb", "ln"], "line": [0], "notes": [["top", "3 replicas of one partition", "sand"]]},
             {"say": "Only Anna writes and gives out the offsets, so offset 7 is the same payment at each branch. She is the leader.",
              "voice": "Only Anna writes and gives out the offsets, so offset seven is the same payment at each branch. She is the leader.",
              "mark": ["anna"], "move": [[TP, "write", 0]]},
             {"say": "Ben and Nina are followers. Each one asks Anna for the lines after its last line, and copies them in order.",
              "mark": ["ben", "nina"], "move": [[PB, "msg", 0], [PN, "msg", 200]],
              "notes": [["left", "Ben: a follower", "sand"], ["right", "Nina: a follower", "sand"]]},
             {"say": "The end of a copy is its log end offset, or LEO. That is the offset of its next line.",
              "voice": "The end of a copy is its log end offset, or L E O. That is the offset of its next line.",
              "mark": ["lb", "ln"], "notes": [["top", "LEO: the next free line", "sand"]]},
             {"say": "On the test Mac, each broker led one partition and followed two. Broker 2 led partition 0.",
              "voice": "On the test Mac, each broker led one partition and followed two. Broker two led partition zero.",
              "mark": ["anna"], "line": [1, 2, 3, 4, 5, 6]},
             {"say": "The number of copies is the replication factor. Its broker default was 1, so you ask for 3.",
              "voice": "The number of copies is the replication factor. Its broker default was one, so you ask for three.",
              "mark": ["page"], "line": [0], "notes": [["top", "default: 1 copy", "danger"]]},
         ]},
        # ================= part 2: the high watermark marks committed
        {"part": 1, "title": "A line counts when each branch has it",
         "chips": ["`acks=all`, the default", "LEOs 8, 8 and 5: the HW is 5", "A line above the HW can still go"],
         "flat": {"svg": SEQ_HW},
         "beats": [
             {"say": "When can Anna tell the till that a sale is safe? If she answers at once, her disk can die right after the answer.",
              "hi": ["p:Anna"]},
             {"say": "All three copies end at line 5. The till sends three sales, and Anna writes them at 5, 6 and 7.",
              "voice": "All three copies end at line five. The till sends three sales, and Anna writes them at five, six and seven.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Ben fetches the three lines, and his LEO is 8. Nina is slow and stays at 5.",
              "voice": "Ben fetches the three lines, and his L E O is eight. Nina is slow and stays at five.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Anna counts a line only when each copy that keeps up has it. Those copies are the in-sync replicas, or ISR.",
              "voice": "Anna counts a line only when each copy that keeps up has it. Those copies are the in-sync replicas, or I S R.",
              "n": 4, "hi": ["p:Nina"]},
             {"say": "The high watermark is the smallest LEO in the ISR. Here it is 5, so a consumer cannot see 5, 6 and 7 yet.",
              "voice": "The high watermark is the smallest L E O in the I S R. Here it is five, so a consumer cannot see five, six and seven yet.",
              "n": 4, "hi": ["m1"]},
             {"say": "Then Nina fetches, and her LEO is 8. The high watermark moves to 8, and the till gets its answer.",
              "voice": "Then Nina fetches, and her L E O is eight. The high watermark moves to eight, and the till gets its answer.",
              "n": 8, "hi": ["m4", "m5", "m6", "m7"]},
         ]},
        {"part": 1, "title": "Consumers read only below the red rule",
         "chips": ["`advanceHighWatermark` in the lab", "Committed: below the HW", "`acks=1`: Anna answers alone"],
         "show": ALL, "set": {"page": page(8, 5, pencil=3), "lb": copy(8), "ln": copy(5)},
         "code": {"title": "ReplicatedPartition.java", "lines": cut("part",
             "private void advanceHighWatermark() {",
             "  long minLeo = isr.stream()",
             "      .mapToLong(logEndOffset::get) ...",
             "      .min().orElseThrow();",
             "  highWatermark = ...",
             "      Math.max(highWatermark, minLeo);",
             "public boolean isCommitted(long offset) ...",
             "  { return offset < highWatermark; }")},
         "beats": [
             {"say": "The red rule on the notebook is the high watermark. Lines in pencil are above it, and they are not committed yet.",
              "mark": ["page"], "notes": [["top", "HW: lowest LEO in ISR", "mint"]]},
             {"say": "In the lab, the high watermark is the smallest LEO of the replicas in the ISR.",
              "voice": "In the lab, the high watermark is the smallest L E O of the replicas in the I S R.",
              "mark": ["page"], "line": [0, 1, 2, 3]},
             {"say": "The mark only moves forward. A committed line stays committed.",
              "mark": ["page"], "line": [4, 5]},
             {"say": "A record below the mark is on each in-sync replica: it is committed. The Kafka docs say that consumers get only committed messages.",
              "mark": ["page"], "line": [6, 7], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(8)},
              "move": [[PN, "msg", 0]], "notes": [["right", "Nina: LEO 8", "mint"]]},
             {"say": "So a consumer never sees a record that a change of leader can remove.",
              "mark": ["page"], "set": AT8},
             {"say": "The till sets the wait with `acks`. The default is `all`: Anna waits for the full ISR.",
              "voice": "The till sets the wait with acks. The default is all: Anna waits for the full I S R.",
              "mark": ["till"], "set": AT8, "move": [[TP, "back", 0, "back"]]},
             {"say": "With `acks=1`, Anna answers when the line is in her own notebook. So who writes when Anna falls ill?",
              "voice": "With acks equals one, Anna answers when the line is in her own notebook. So who writes when Anna falls ill?",
              "mark": ["anna"], "set": AT8, "notes": [["top", "acks=1: Anna answers alone", "danger"]]},
         ]},
        # ================= part 3: controllers pick the leader with KRaft
        {"part": 2, "title": "Two head clerks give one line two sales",
         "chips": ["Each follower decides alone", "Offset 500, two payments", "One log, two histories"],
         "show": ALL, "set": AT8,
         "beats": [
             {"say": "Anna falls ill. The shop needs a new head clerk for her notebook, and only one.",
              "mark": ["anna"], "dim": ["anna"]},
             {"say": "Make a guess: what goes wrong if each branch decides for itself?",
              "mark": ["ben", "nina"], "dim": ["anna"]},
             {"say": "After a short network fault, Ben and Nina both say, I am the head clerk. Each one gives offset 500 to a different payment.",
              "voice": "After a short network fault, Ben and Nina both say, I am the head clerk. Each one gives offset five hundred to a different payment.",
              "mark": ["ben", "nina"], "dim": ["anna"], "move": [[TP, "write", 0]],
              "notes": [["left", "offset 500: sale A", "danger"], ["right", "offset 500: sale B", "danger"]]},
             {"say": "That is split brain: one log with two histories.",
              "mark": ["page"], "dim": ["anna"], "notes": [["top", "split brain", "danger"]]},
             {"say": "So one part of the cluster decides, and each broker follows that decision. Who is that part?",
              "mark": ["ben", "nina"], "dim": ["anna"]},
         ]},
        {"part": 2, "title": "The managers vote, and a majority decides",
         "chips": ["KRaft: Raft for the metadata", "`__cluster_metadata`, a log", "No majority, no change"],
         "show": ALL, "set": AT8,
         "code": {"title": "from the labs folder", "lines": cut("box3",
             "# who leads the metadata quorum?",
             "... kafka-metadata-quorum.sh \\",
             "  --bootstrap-server kafka-1:19092 ...",
             "  describe --status",
             "docker compose ... stop kafka-2",
             "docker compose ... start kafka-2",
             "  describe --replication")},
         "beats": [
             {"say": "Some nodes are controllers: the managers of the shop. They keep the metadata of the cluster.",
              "mark": ["ben", "nina"], "notes": [["top", "controllers: the managers", "sand"]]},
             {"say": "The metadata is the live brokers, the topics, and the leader and the ISR of each partition.",
              "voice": "The metadata is the live brokers, the topics, and the leader and the I S R of each partition.",
              "mark": ["page"]},
             {"say": "Each change is a record in the internal topic `__cluster_metadata`. One controller is active, and the voters copy its records.",
              "voice": "Each change is a record in the internal topic cluster metadata. One controller is active, and the voters copy its records.",
              "mark": ["ben", "nina"], "move": [[PB, "msg", 0], [PN, "msg", 200]]},
             {"say": "A change counts when a majority has it. That is Raft, and in Kafka it is called KRaft.",
              "voice": "A change counts when a majority has it. That is Raft, and in Kafka it is called K Raft.",
              "mark": ["ben", "nina"], "notes": [["top", "a majority decides", "mint"]]},
             {"say": "So three voters survive one failure. In the lab cluster, each node is a broker and a voter.",
              "mark": ["anna", "ben", "nina"]},
             {"say": "The box asks who leads the quorum, stops that node, and asks again.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4], "dim": ["anna"]},
         ]},
        {"part": 2, "title": "A new manager leads in under three seconds",
         "chips": ["`kafka-metadata-quorum.sh`", "Epoch 1, then epoch 3", "Failover: 1.4 to 2.9 s"],
         "show": ALL, "set": AT8,
         "code": {"title": "Output of the box (trimmed)", "lines": cut("box3",
             "LeaderId:               2",
             "LeaderEpoch:            1",
             "LeaderId:               3",
             "LeaderEpoch:            3",
             "NodeId ... LogEndOffset Lag ... Status",
             "3      ... 120          0   ... Leader",
             "1      ... 120          0   ... Follower",
             "2      ... 120          0   ... Follower")},
         "beats": [
             {"say": "On the test Mac, node 2 led the quorum, with epoch 1.",
              "voice": "On the test Mac, node two led the quorum, with epoch one.",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "After the stop of node 2, node 3 led, with epoch 3. An election round with no winner also uses up an epoch.",
              "voice": "After the stop of node two, node three led, with epoch three. An election round with no winner also uses up an epoch.",
              "mark": ["nina"], "dim": ["anna"], "line": [2, 3]},
             {"say": "After the restart, all three voters had the log end offset 120, with a lag of 0.",
              "voice": "After the restart, all three voters had the log end offset one hundred twenty, with a lag of zero.",
              "mark": ["anna", "ben", "nina"], "line": [4, 5, 6, 7]},
             {"say": "How fast is the change? In three runs, a new active controller was in place after 1.4 to 2.9 seconds.",
              "voice": "How fast is the change? In three runs, a new active controller was in place after one point four to two point nine seconds.",
              "mark": ["nina"], "notes": [["right", "1.4 to 2.9 s", "plain"]]},
             {"say": "Then the active controller picks a new leader for each partition of the dead broker. It picks only from the ISR.",
              "voice": "Then the active controller picks a new leader for each partition of the dead broker. It picks only from the I S R.",
              "mark": ["ben"], "dim": ["anna"], "notes": [["top", "new leader: ISR only", "mint"]]},
             {"say": "A copy that is behind never leads. On the test Mac, unclean leader election was off.",
              "mark": ["ln"], "dim": ["anna"], "notes": [["top", "unclean election: false", "mint"]]},
             {"say": "With no ISR member left, the partition stops, and no committed record is lost. But how small can the ISR get?",
              "voice": "With no I S R member left, the partition stops, and no committed record is lost. But how small can the I S R get?",
              "mark": ["page"], "dim": ["anna"]},
         ]},
        # ================= part 4: acks=all needs a floor
        {"part": 3, "title": "With no floor, one copy counts as all",
         "chips": ["`acks=all`: the ISR now", "The ISR can shrink to the leader", "One disk, and the till hears safe"],
         "show": ALL, "set": AT8,
         "code": {"title": "ReplicatedPartitionTest.kt", "lines": cut("ptest",
             "fun `with the default min insync ...",
             "  val p = partition(minIsr = 1)",
             "  p.append(3, Acks.ALL)",
             "  p.shrinkIsr(31_000)",
             "  val offset = p.append(1, Acks.ALL)",
             "  assertThat(p.isCommitted(offset)).isTrue()")},
         "beats": [
             {"say": "Here is a trap. `acks=all` waits for each replica in the ISR, not for each replica of the partition.",
              "voice": "Here is a trap. Acks equals all waits for each replica in the I S R, not for each replica of the partition.",
              "mark": ["till"], "notes": [["top", "all: the ISR now", "danger"]]},
             {"say": "Ben and Nina both fall behind, and the ISR shrinks to Anna alone.",
              "voice": "Ben and Nina both fall behind, and the I S R shrinks to Anna alone.",
              "mark": ["ben", "nina"], "dim": ["ben", "nina"], "line": [3]},
             {"say": "Now one copy satisfies `acks=all`. The till hears safe, and the loss of Anna's disk loses the payment.",
              "voice": "Now one copy satisfies acks equals all. The till hears safe, and the loss of Anna's disk loses the payment.",
              "mark": ["anna"], "dim": ["ben", "nina"], "move": [[TP, "write", 0], [TP, "back", 600, "back"]],
              "notes": [["top", "one copy: safe?", "danger"]]},
             {"say": "The lab test shows it. With a floor of 1, the leader alone commits an `acks=all` write.",
              "voice": "The lab test shows it. With a floor of one, the leader alone commits an acks equals all write.",
              "mark": ["page"], "dim": ["ben", "nina"], "line": [0, 1, 2, 4, 5]},
             {"say": "So the shop needs a floor: the smallest list with which Anna takes a sale.",
              "mark": ["page"]},
         ]},
        {"part": 3, "title": "Set the floor to 2 on each topic",
         "chips": ["`min.insync.replicas=2` on `NewTopic`", "Applies only to `acks=all`", "The broker default was 1"],
         "show": ALL, "set": AT8,
         "code": {"title": "The admin client (Kotlin)", "lines": cut("text",
             "val payments = NewTopic(\"payments\", 3, ...",
             "    3.toShort())",
             "  .configs(mapOf(\"min.insync.replicas\" ...",
             "    to \"2\"))",
             "admin.createTopics(listOf(payments))",
             "  .all().get()")},
         "beats": [
             {"say": "In Kafka, the floor is `min.insync.replicas`. The leader accepts an `acks=all` write only when the ISR has at least that many members.",
              "voice": "In Kafka, the floor is min in-sync replicas. The leader accepts an acks equals all write only when the I S R has at least that many members.",
              "mark": ["page"], "notes": [["top", "min.insync.replicas=2", "sand"]]},
             {"say": "On the test Mac, the broker default was 1, which promises nothing more.",
              "voice": "On the test Mac, the broker default was one, which promises nothing more.",
              "mark": ["page"], "notes": [["top", "default: 1", "danger"]]},
             {"say": "A program sets the floor with the admin client: three partitions, three replicas, and a floor of 2.",
              "voice": "A program sets the floor with the admin client: three partitions, three replicas, and a floor of two.",
              "mark": ["till"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "With replication factor 3 and a floor of 2, each success is on two brokers.",
              "voice": "With replication factor three and a floor of two, each success is on two brokers.",
              "mark": ["anna", "ben"], "move": [[PB, "msg", 0]], "notes": [["top", "each success: on 2 brokers", "mint"]]},
             {"say": "The floor applies only to `acks=all`. So what does the till see when branches go down?",
              "voice": "The floor applies only to acks equals all. So what does the till see when branches go down?",
              "mark": ["till"]},
         ]},
        {"part": 3, "title": "Below the floor, the till gets an error",
         "chips": ["`AcksDemo`, one payment", "Floor 3: NOT_ENOUGH_REPLICAS", "`acks=1` writes with no copy"],
         "callout": ["warn", "Rule", "With acks=all, also set min.insync.replicas=2, or one copy counts as enough."],
         "show": ALL, "set": AT8,
         "code": {"title": "Output of AcksDemo, four runs", "lines": cut("run_a1 run_a2 run_a3b run_a4 box4",
             "acks=all: written to partition 2 at offset 0",
             "acks=all: written to partition 2 at offset 1",
             "WARN ... payments-2, retrying ...",
             "  ... Error: NOT_ENOUGH_REPLICAS",
             "acks=all: refused with TimeoutException",
             "acks=1: written to partition 2 at offset 2")},
         "beats": [
             {"say": "The demo sends one payment of `acct-17` with `acks=all`. It landed in partition 2, at offset 0.",
              "voice": "The demo sends one payment of account one seven with acks equals all. It landed in partition two, at offset zero.",
              "mark": ["till"], "line": [0], "move": [[TP, "write", 0], [TP, "back", 700, "back"]]},
             {"say": "Then node 3 stops, and each ISR is brokers 1 and 2. The demo still wrote, at offset 1.",
              "voice": "Then node three stops, and each I S R is brokers one and two. The demo still wrote, at offset one.",
              "mark": ["nina"], "set": DOWN, "line": [1], "move": [[TP, "write", 0], [PB, "msg", 500]],
              "notes": [["right", "node 3 stopped", "danger"]]},
             {"say": "Now raise the floor to 3, with two brokers alive. Make a guess: what does the till get?",
              "voice": "Now raise the floor to three, with two brokers alive. Make a guess: what does the till get?",
              "mark": ["till"], "set": DOWN},
             {"say": "The leader refused each try with a not enough replicas error: 13 tries in 10 seconds. Then the send failed with a timeout.",
              "voice": "The leader refused each try with a not enough replicas error: thirteen tries in ten seconds. Then the send failed with a timeout.",
              "mark": ["till"], "set": DOWN, "line": [2, 3, 4], "move": [[TP, "kill", 0, "back"]],
              "notes": [["top", "13 refusals, then a timeout", "danger"]]},
             {"say": "The error is retriable, so the producer tries again until the delivery timeout ends. The default is two minutes.",
              "mark": ["till"], "set": DOWN},
             {"say": "The same send with `acks=1` wrote offset 2, on the word of the leader alone.",
              "voice": "The same send with acks equals one wrote offset two, on the word of the leader alone.",
              "mark": ["anna"], "set": DOWN, "line": [5], "move": [[TP, "write", 0], [TP, "back", 400, "back"]],
              "notes": [["top", "acks=1: no floor", "danger"]]},
             {"say": "But how does the shop know that a branch is gone?",
              "mark": ["nina"], "set": DOWN},
         ]},
        # ================= part 5: a dead follower holds the HW
        {"part": 4, "title": "A silent branch leaves the list after 9 seconds",
         "chips": ["`broker.session.timeout.ms` 9000", "Heartbeat each 2000 ms", "The HW waits for a dead follower"],
         "flat": {"svg": SEQ_FENCE},
         "beats": [
             {"say": "Each branch phones the managers every 2 seconds. That call is a heartbeat.",
              "voice": "Each branch phones the managers every two seconds. That call is a heartbeat.",
              "hi": ["p:Managers"]},
             {"say": "After 9 seconds of silence, the controller fences the broker and removes it from each ISR.",
              "voice": "After nine seconds of silence, the controller fences the broker and removes it from each I S R.",
              "hi": ["p:Managers"]},
             {"say": "A live branch that falls behind leaves too, after 30 seconds. The lab has no way to slow one follower, so nobody measured that path.",
              "voice": "A live branch that falls behind leaves too, after thirty seconds. The lab has no way to slow one follower, so nobody measured that path.",
              "hi": ["p:Nina"]},
             {"say": "Now the test kills node 3, and the till writes three payments with `acks=1`.",
              "voice": "Now the test kills node three, and the till writes three payments with acks equals one.",
              "n": 3, "hi": ["m0", "m1", "m2"]},
             {"say": "Anna has the three lines at once. But Nina stays in the ISR at her old LEO, so the mark stays at 14.",
              "voice": "Anna has the three lines at once. But Nina stays in the I S R at her old L E O, so the mark stays at fourteen.",
              "n": 4, "hi": ["m3"]},
             {"say": "Then the controller fences broker 3. The ISR shrinks to brokers 1 and 2, and the mark jumps to 17.",
              "voice": "Then the controller fences broker three. The I S R shrinks to brokers one and two, and the mark jumps to seventeen.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
         ]},
        {"part": 4, "title": "The mark froze at 14, then jumped to 17",
         "chips": ["`kafka-get-offsets.sh` every 2 s", "Offset 14 until 10 s, then 17", "`acks=all` waits about 9 s"],
         "show": ALL, "set": {"page": page(8, 5, pencil=3), "lb": copy(8), "ln": copy(5), **DOWN},
         "code": {"title": "Output of the box", "lines": cut("box5",
             "kill 17:45:46",
             "written 17:45:47",
             "17:45:49 payments:2:14 Isr: 1,2,3",
             "17:45:53 payments:2:14 Isr: 1,2,3",
             "17:45:56 payments:2:14 Isr: 1,2,3",
             "17:45:57 payments:2:17 Isr: 1,2",
             "17:46:00 payments:2:17 Isr: 1,2")},
         "beats": [
             {"say": "The box reads the latest offset and the ISR about every 2 seconds. For a normal consumer, the latest offset is the high watermark.",
              "voice": "The box reads the latest offset and the I S R about every two seconds. For a normal consumer, the latest offset is the high watermark.",
              "mark": ["page"], "line": [0, 1]},
             {"say": "From 3 to 10 seconds after the kill, the latest offset stayed at 14. The ISR still listed broker 3.",
              "voice": "From three to ten seconds after the kill, the latest offset stayed at fourteen. The I S R still listed broker three.",
              "mark": ["page"], "line": [2, 3, 4], "notes": [["top", "ISR 1,2,3: the HW waits", "danger"]]},
             {"say": "At 11 seconds, the ISR was brokers 1 and 2, and the offset was 17. A consumer saw the three payments only then.",
              "voice": "At eleven seconds, the I S R was brokers one and two, and the offset was seventeen. A consumer saw the three payments only then.",
              "mark": ["page"], "line": [5, 6], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(5), **DOWN},
              "notes": [["top", "ISR 1,2: the HW moves", "mint"]]},
             {"say": "In three runs, the change came between 9 and 12 seconds after the kill.",
              "voice": "In three runs, the change came between nine and twelve seconds after the kill.",
              "mark": ["nina"], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(5), **DOWN}},
             {"say": "That is the cost for `acks=all`: the same write waits about 9 seconds for an answer.",
              "voice": "That is the cost for acks equals all: the same write waits about nine seconds for an answer.",
              "mark": ["till"], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(5), **DOWN},
              "notes": [["right", "acks=all waits about 9 s", "danger"]]},
             {"say": "A shorter session timeout fences faster. But then a long garbage collection pause can fence a live broker.",
              "mark": ["nina"], "set": {"page": page(8, 8), "lb": copy(8), "ln": copy(5), **DOWN}},
             {"say": "When Nina is back and copies up to the mark, she joins the ISR again.",
              "voice": "When Nina is back and copies up to the mark, she joins the I S R again.",
              "mark": ["nina"], "set": {**AT8, "nina": desk(NINA, bad=False)}, "move": [[PN, "msg", 0]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Gradle for the lab, no Docker", "12 of 13 tests fail, then 13 pass", "The cluster needs about 2 GB"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 run_stub run_solution",
             "cd labs",
             "./gradlew :kafka:test --tests 'sfz.msg.l04.*'",
             "13 tests completed, 12 failed",
             "kafka/src/main/java/sfz/msg/l04/ReplicatedPartition.java",
             "a stuck follower holds the high watermark back",
             "  until it leaves the ISR() PASSED",
             "BUILD SUCCESSFUL in 1s",
             "docker compose -f env/kafka-cluster.yml up -d --wait",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l04.demo.AcksDemo",
             "docker compose -f env/kafka-cluster.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, 12 of the 13 tests failed at first. The one that passed checks the constructor that you get.",
              "voice": "On the test Mac, twelve of the thirteen tests failed at first. The one that passed checks the constructor that you get.",
              "line": [2]},
             {"say": "In `ReplicatedPartition.java`, write the high watermark first. Then write append, fetch and the shrink of the ISR.",
              "voice": "In replicated partition dot java, write the high watermark first. Then write append, fetch and the shrink of the I S R.",
              "line": [3]},
             {"say": "With the reference answer, all 13 tests passed, also the test of the stuck follower.",
              "voice": "With the reference answer, all thirteen tests passed, also the test of the stuck follower.",
              "line": [4, 5, 6]},
             {"say": "For the boxes, start the three-node cluster with Docker. It needs about 2 gigabytes of memory.",
              "voice": "For the boxes, start the three-node cluster with Docker. It needs about two gigabytes of memory.",
              "line": [7]},
             {"say": "Run the demo, stop a node, and run it again. At the end, stop the cluster.",
              "line": [8, 9]},
         ]},
        {"part": 4, "title": "Back at the shop, the mark moves again",
         "chips": ["RF 3, floor 2, `acks=all`", "Each success on two brokers", "A topic with no settings: 1 copy"],
         "show": ALL, "set": AT5,
         "callout": ["insight", "Rule", "The HW is the smallest LEO in the ISR, and the floor keeps the ISR honest."],
         "code": {"title": "What to check on the topics of money", "lines": cut("text",
             "replication factor 3",
             "min.insync.replicas=2",
             "producers with acks=all",
             "NOT_ENOUGH_REPLICAS")},
         "beats": [
             {"say": "The next morning, the till sends a sale. Anna writes it, and Ben and Nina copy it.",
              "mark": ["anna"], "set": {"page": page(6, 5, pencil=1), "lb": copy(5), "ln": copy(5)},
              "move": [[TP, "write", 0], [PB, "msg", 500], [PN, "msg", 700]]},
             {"say": "The red rule moves past the new line, and the till gets its answer.",
              "mark": ["page"], "set": {"page": page(6, 6), "lb": copy(6), "ln": copy(6)},
              "move": [[TP, "back", 0, "back"]], "notes": [["top", "the HW moves again", "mint"]]},
             {"say": "If Anna falls ill, the managers vote, and a branch on the list takes her place. No confirmed sale is lost.",
              "mark": ["ben", "nina"], "set": {"page": page(6, 6), "lb": copy(6), "ln": copy(6)}},
             {"say": "On the topics that hold money, check three settings: replication factor 3, a floor of 2, and `acks=all`.",
              "voice": "On the topics that hold money, check three settings: replication factor three, a floor of two, and acks equals all.",
              "mark": ["page"], "line": [0, 1, 2], "set": {"page": page(6, 6), "lb": copy(6), "ln": copy(6)},
              "notes": [["top", "RF 3, floor 2, acks=all", "mint"]]},
             {"say": "In your cluster, when producers time out, look for a not enough replicas error and a broker that is down.",
              "mark": ["till"], "line": [3], "set": {"page": page(6, 6), "lb": copy(6), "ln": copy(6)}},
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
    out = ROOT / "content/story/msg-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
