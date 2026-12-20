#!/usr/bin/env python3
"""The story video of msg-11, "Share groups and running Kafka in production": writes content/story/msg-11.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/msg11_stage.py): the same coffee counter, the
same three baristas and the same objects, and it plays alone.

The plan:
- The place: your coffee shop on a sale day. Each slip on the rail is one receipt text to send; the rail is one partition of the topic notifications, and the notebook behind it is the log.
- The people: Ivy, Leo and Anna, three baristas (the members of a group). The manager's spike (the dead-letter topic) stands behind the rail.
- The stake: each rail has one owner. A text takes 200 ms, so six rails give 30 texts a second. The sale brings 300 a second, the pile grows by 270 each second, and Leo and Anna wait with no work.
- Steps 1 to 4 (part 1): one owner for each rail; the first fix (more rails) and its costs; a share group with KafkaShareConsumer; the ShareGroupDemo run (one member got all 12 in the consumer group, 4 each in the share group).
- Steps 5 to 7 (part 2): a timer and a tally mark on each slip (the lock, the four states, the delivery count); a sequence diagram of a frozen member and a lock that runs out after 15 seconds; a slow member looks like a dead one.
- Steps 8 to 10 (part 3): the answers ACCEPT, RELEASE, REJECT and RENEW in explicit mode; offset 0 released five times and archived; the dlq. topic with headers and a null value; the bounds of the group settings.
- Steps 11 and 12 (part 4): an accepted slip stays in the notebook (a queue built on a log, retention 168 hours), against a RabbitMQ quorum queue; the price is order, so a ledger stays on a consumer group.
- Steps 13 to 15 (part 5): the partition count from two rates (assumed example: 6,000 a second, 16 partitions); the lag of each partition with LagDemo (0, 1,000, 1,000); tiered storage for old data.
- Steps 16 to 18 (part 6): one thread owns the consumer; Leo fetches, Ivy works, the bell is wakeup(); a sequence diagram of poll, hand over, wakeup and close; PollThreadDemo and FlowDemo end in 504 to 526 ms.
- The first fix that fails: more rails. Keys move to other partitions, each partition is files on each broker, and the extra rails stay empty most of the year.
- The turn: any free barista takes the next slip, clips a 30-second timer to it and makes a tally mark (a share group, the acquisition lock, the delivery count).
- The real thing: KafkaShareConsumer in ShareGroupDemo, acquire in SharePartition, acknowledge and commitSync in RedeliveryDemo, the dlq. records, kafka-share-groups.sh --describe, the two admin calls of LagDemo, the poll thread of RecordFlow, in code panels.
- The cost or the limit: no order for a key or a partition; a lock that is too short sends a slow record to a second member; at most 2000 records in flight for one partition; a total lag hides stuck partitions.
- The return: the next sale day, three baristas share one rail, 4 slips each. In your code, look for which thread calls poll, and run kafka-share-groups.sh --list and kafka-consumer-groups.sh --describe.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from msg11_stage import STAGE, rail      # noqa: E402
from flat import seq                     # noqa: E402

LAB = ROOT / "labs/kafka/src"
RUN = ROOT / "brief/gen/runs/msg-11"     # the measured output of the lesson run (brief/retrofit/msg-11.md)
LESSON = json.loads((ROOT / "content/lessons/msg-11.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    a = c.get("alt", {}) or {}
    return "\n".join([c.get("src", ""), c.get("run", ""), a.get("src", ""), a.get("run", ""), t.get("expect", "")])


SRC = {
    "sg": (LAB / "demo/kotlin/sfz/msg/l11/demo/ShareGroupDemo.kt").read_text(),
    "redel": (LAB / "demo/kotlin/sfz/msg/l11/demo/RedeliveryDemo.kt").read_text(),
    "lag": (LAB / "demo/kotlin/sfz/msg/l11/demo/LagDemo.kt").read_text(),
    "sp": (LAB / "solution/java/sfz/msg/l11/SharePartition.java").read_text(),
    "flow": (LAB / "solution/kotlin/sfz/msg/l11/RecordFlow.kt").read_text(),
    **{f"box{i + 1}": _try_text(i) for i in range(6)},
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


RI, RA, RL, RS, IB = "ri", "ra", "rl", "rs", "ib"
ALL = ["book", "leo", "spike", "rail", "ivy", "anna", "clock", "tally"]
FULL = {"rail": rail("0", "1", "2", "3", "4", "5"), "spike": {"slips": []}, "tally": {"total": "1", "marks": 1}}
EMPTY = rail("", "", "", "", "", "")

things = json.loads(json.dumps(STAGE["things"]))

SEQ_LOCK = seq(["Ivy (c1)", "Broker", "Leo (c2)"], [
    {"from": "Ivy (c1)", "to": "Broker", "label": "poll"},
    {"from": "Broker", "to": "Ivy (c1)", "label": "0, 1 (6.1 s)", "kind": "reply"},
    {"from": "Ivy (c1)", "to": "Ivy (c1)", "label": "freeze: no answer"},
    {"from": "Leo (c2)", "to": "Broker", "label": "poll"},
    {"from": "Broker", "to": "Leo (c2)", "label": "2 to 5 (11.6 s)", "kind": "reply"},
    {"from": "Broker", "to": "Broker", "label": "lock of 15 s ends"},
    {"from": "Broker", "to": "Leo (c2)", "label": "0, 1, delivery 2 (21.1 s)", "kind": "reply"},
], label="A frozen member: its lock runs out after 15 seconds, and a second member gets its records with delivery count 2")

SEQ_POLL = seq(["Ivy (worker)", "Leo (kafka-poll)", "Broker"], [
    {"from": "Leo (kafka-poll)", "to": "Broker", "label": "poll, up to 10 s"},
    {"from": "Broker", "to": "Leo (kafka-poll)", "label": "5 records", "kind": "reply"},
    {"from": "Leo (kafka-poll)", "to": "Ivy (worker)", "label": "offsets 0 to 4"},
    {"from": "Leo (kafka-poll)", "to": "Broker", "label": "poll, waits"},
    {"from": "Ivy (worker)", "to": "Leo (kafka-poll)", "label": "wakeup()", "kind": "async"},
    {"from": "Leo (kafka-poll)", "to": "Leo (kafka-poll)", "label": "WakeupException"},
    {"from": "Leo (kafka-poll)", "to": "Broker", "label": "close"},
], label="The poll thread owns the consumer; the worker calls wakeup(), and the poll thread closes the consumer")

STORY = {
    "slug": "msg-11", "lesson": "msg-11", "section": 0,
    "title": "Three baristas, one rail, a timer on each slip: share groups",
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
        # ================= part 1: where a consumer group stops
        {"part": 0, "title": "One barista per rail, so the others wait",
         "chips": ["A consumer group, topic `notifications`", "6 partitions: 30 texts a second", "The pile grows by 270 a second"],
         "show": ALL, "set": FULL, "links": {RA: "hide", RL: "hide", RS: "hide", IB: "hide"},
         "beats": [
             {"say": "It is a sale day at your coffee shop. Each slip on the rail is one receipt text to a customer.",
              "mark": ["rail"], "move": [[RI, "req", 0], [RI, "req", 800]]},
             {"say": "In the code, the rail is one partition of the topic `notifications`. The notebook behind it is the log, where each record stays.",
              "voice": "In the code, the rail is one partition of the topic notifications. The notebook behind it is the log, where each record stays.",
              "mark": ["book"], "notes": [["top", "rail: partition; notebook: log", "sand"]]},
             {"say": "Ivy, Leo and Anna are three baristas, the members of one consumer group. A consumer group gives each partition to one member.",
              "mark": ["ivy"], "notes": [["left", "one owner for each rail", "plain"]]},
             {"say": "A text takes 200 milliseconds, so one reader sends 5 texts a second. Six rails give 30 texts a second.",
              "voice": "A text takes two hundred milliseconds, so one reader sends five texts a second. Six rails give thirty texts a second.",
              "mark": ["ivy"], "move": [[RI, "req", 0]]},
             {"say": "The sale brings 300 payments a second. The pile grows by 270 each second, and Leo and Anna wait with no work.",
              "voice": "The sale brings three hundred payments a second. The pile grows by two hundred seventy each second, and Leo and Anna wait with no work.",
              "mark": ["leo", "anna"], "set": {"leo": {"sleep": True}, "anna": {"sleep": True}},
              "notes": [["right", "pile grows 270 a second", "danger"]]},
         ]},
        {"part": 0, "title": "More rails cost more than they give",
         "chips": ["Add partitions", "Keys move to other partitions", "Empty rails most of the year"],
         "show": ALL, "set": dict(FULL, leo={"sleep": True}, anna={"sleep": True}),
         "links": {RA: "hide", RL: "hide", RS: "hide", IB: "hide"},
         "beats": [
             {"say": "The usual first fix is more rails. But new partitions move keys to other partitions.",
              "mark": ["rail"], "notes": [["top", "first fix: more partitions", "danger"]]},
             {"say": "Each partition is also files on each broker that keeps a copy. And for most of the year, the extra rails stay nearly empty.",
              "mark": ["book"]},
             {"say": "Texts need no order. Two receipts can go out in either order.",
              "mark": ["rail"]},
             {"say": "So the shop wants a queue. Any free barista takes the next slip and says when it is done.",
              "mark": ["anna"], "notes": [["top", "any free barista, next slip", "mint"]]},
         ]},
        {"part": 0, "title": "A share group lets each barista take slips",
         "chips": ["`KafkaShareConsumer`", "Same `subscribe` and `poll`", "No `seek`, no own partition"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "code": {"title": "ShareGroupDemo.kt", "lines": cut("sg",
             "KafkaConsumer(mapOf<String, Any>(...",
             "  \"group.id\" to group, ...",
             "  c.subscribe(listOf(topic))",
             "  while (running.get()) handle(...",
             "KafkaShareConsumer(mapOf<String, Any>(...",
             "  \"group.id\" to group, ...",
             "  c.subscribe(listOf(topic))",
             "  while (running.get()) handle(...")},
         "beats": [
             {"say": "In the code, that queue is a share group. Its members own no partitions.",
              "mark": ["rail"], "notes": [["top", "a share group: a queue", "sand"]]},
             {"say": "Each member reads from each partition, and the broker gives out the records one by one.",
              "mark": ["rail"], "move": [[RI, "req", 0], [RL, "req", 300], [RA, "req", 600]]},
             {"say": "Use `KafkaShareConsumer` in place of `KafkaConsumer`, with the same `subscribe` and `poll`.",
              "voice": "Use Kafka share consumer in place of Kafka consumer, with the same subscribe and poll.",
              "mark": ["leo"], "line": [0, 4, 6, 7]},
             {"say": "There is no `seek`, and no partition of your own.",
              "voice": "There is no seek, and no partition of your own.",
              "mark": ["anna"], "line": [4]},
             {"say": "A consumer group and a share group can read one topic at the same time, each with its own progress.",
              "mark": ["book"], "line": [1, 5]},
         ]},
        {"part": 0, "title": "One member got 12; three members got 4 each",
         "chips": ["`ShareGroupDemo`: 12 records, 1 partition", "Share group: 4 each, in pairs", "Pairs change from run to run"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "code": {"title": "Output of ShareGroupDemo", "lines": cut("run_ShareGroupDemo box1",
             "consumer group: c1 got [], c2 got [], ...",
             "...c3 got [0, 1, 2, 3, 4, 5, 6, 7, 8, ...",
             "share group:    s1 got [4, 5, 8, 9], ...",
             "...s2 got [2, 3, 6, 7], ...",
             "...s3 got [0, 1, 10, 11]")},
         "beats": [
             {"say": "The demo `ShareGroupDemo` puts 12 texts on one partition. Three members of a consumer group read it, and three members of a share group.",
              "voice": "The demo share group demo puts twelve texts on one partition. Three members of a consumer group read it, and three members of a share group.",
              "mark": ["rail"]},
             {"say": "Make a guess: which members get records in each group?",
              "mark": ["leo"]},
             {"say": "In the consumer group, one member got all 12 records, and the other two got none.",
              "voice": "In the consumer group, one member got all twelve records, and the other two got none.",
              "mark": ["ivy"], "line": [0, 1], "move": [[RI, "req", 0], [RI, "req", 500]],
              "set": {"leo": {"sleep": True}, "anna": {"sleep": True}}},
             {"say": "In the share group, each member got 4 records, in pairs. A second run split them in other pairs, but again 4 each.",
              "voice": "In the share group, each member got four records, in pairs. A second run split them in other pairs, but again four each.",
              "mark": ["rail"], "line": [2, 3, 4], "move": [[RI, "req", 0], [RL, "req", 300], [RA, "req", 600]],
              "notes": [["top", "share group: 4 records each", "mint"]]},
             {"say": "But what if a barista takes a slip and never finishes it?",
              "mark": ["ivy"]},
         ]},
        # ================= part 2: a lock on each record
        {"part": 1, "title": "A timer and a tally mark on each slip",
         "chips": ["Available, acquired, acknowledged, archived", "Each acquire adds one delivery", "Lock: 30000 ms by default"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "code": {"title": "SharePartition.java (the lab model)", "lines": cut("sp",
             "AVAILABLE --acquire--> ACQUIRED ...",
             "...ACQUIRED --ACCEPT--> ACKNOWLEDGED",
             "if (s.state != State.AVAILABLE) continue;",
             "s.state = State.ACQUIRED;",
             "s.owner = consumer;",
             "s.lockedUntil = nowMs + lockDurationMs;",
             "s.deliveries++;")},
         "beats": [
             {"say": "When Ivy takes a slip, she clips a timer to it and makes a tally mark on it.",
              "mark": ["clock"], "move": [[RI, "req", 0]]},
             {"say": "In the code, the broker keeps a state for each record that is not finished. A record is available, acquired, acknowledged or archived.",
              "mark": ["rail"], "line": [0, 1], "notes": [["top", "four states of a record", "plain"]]},
             {"say": "A `poll` acquires available records for one member, under a lock. The timer is that lock.",
              "voice": "A poll acquires available records for one member, under a lock. The timer is that lock.",
              "mark": ["clock"], "line": [2, 3, 4, 5], "notes": [["right", "the timer: the lock", "sand"]]},
             {"say": "Each acquisition adds one to the delivery count of the record. The tally marks are that count.",
              "mark": ["tally"], "line": [6], "notes": [["right", "tally marks: delivery count", "sand"]]},
             {"say": "On the test broker, the lock was 30000 milliseconds. So a member has 30 seconds to answer.",
              "voice": "On the test broker, the lock was thirty thousand milliseconds. So a member has thirty seconds to answer.",
              "mark": ["clock"]},
         ]},
        {"part": 1, "title": "The timer rings, and the slip goes back",
         "chips": ["Group lock of 15 seconds", "Offsets 0 and 1 again at 21.1 s", "Delivery count 2"],
         "flat": {"svg": SEQ_LOCK},
         "beats": [
             {"say": "Here is the demo with a lock of 15 seconds, the lowest that the broker accepts. Ivy takes offsets 0 and 1 at 6.1 seconds.",
              "voice": "Here is the demo with a lock of fifteen seconds, the lowest that the broker accepts. Ivy takes offsets zero and one at six point one seconds.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then Ivy freezes: no answer, and no poll.",
              "n": 3, "hi": ["m2"]},
             {"say": "At 11.6 seconds, Leo gets offsets 2 to 5, with delivery count 1. He does not get 0 and 1.",
              "voice": "At eleven point six seconds, Leo gets offsets two to five, with delivery count one. He does not get zero and one.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Fifteen seconds after the freeze, the lock runs out.",
              "n": 6, "hi": ["m5"]},
             {"say": "At 21.1 seconds, Leo gets offsets 0 and 1, with delivery count 2. In each of three runs, that was fifteen seconds after the freeze.",
              "voice": "At twenty-one point one seconds, Leo gets offsets zero and one, with delivery count two. In each of three runs, that was fifteen seconds after the freeze.",
              "n": 7, "hi": ["m6"]},
         ]},
        {"part": 1, "title": "A slow barista looks like a gone one",
         "chips": ["Session timeout 45000 ms", "The lock alone frees the slip", "Too short: two members, one slip"],
         "show": ALL, "set": dict(FULL, rail=EMPTY, ivy={"sleep": True}, clock={"ringing": True},
                                  tally={"total": "2", "marks": 2}),
         "links": {RS: "hide", IB: "hide"},
         "code": {"title": "Output of RedeliveryDemo lock", "lines": cut("run_RedeliveryDemo_lock box2",
             "6.1s c1 holds offsets [0, 1] and freezes...",
             "11.6s c2 got offset 2, delivery 1",
             "11.6s c2 got offset 5, delivery 1",
             "21.1s c2 got offset 0, delivery 2",
             "21.1s c2 got offset 1, delivery 2")},
         "beats": [
             {"say": "During that time, Ivy was still a member of the group. Her client was open, and the session timeout was 45000 milliseconds.",
              "voice": "All that time, Ivy was still a member of the group. Her client was open, and the session timeout was forty-five thousand milliseconds.",
              "mark": ["ivy"], "line": [0]},
             {"say": "The group did not find that Ivy was gone. The lock alone freed the slips.",
              "mark": ["clock"], "line": [3, 4], "move": [[RI, "back", 0, "back"], [RL, "req", 800]]},
             {"say": "So a slow member and a dead member look the same to the broker.",
              "mark": ["ivy"], "notes": [["top", "slow looks like dead", "danger"]]},
             {"say": "Set the lock longer than the slowest normal record. Else the record goes to a second member while the first one still works on it.",
              "mark": ["clock"], "notes": [["top", "lock above the slowest record", "mint"]]},
             {"say": "A group sets its own lock with `share.record.lock.duration.ms`. So how does a barista answer a slip?",
              "voice": "A group sets its own lock with share record lock duration M S. So how does a barista answer a slip?",
              "mark": ["anna"]},
         ]},
        # ================= part 3: release, reject, and the limit
        {"part": 2, "title": "Each slip gets an answer: accept, release, reject",
         "chips": ["`share.acknowledgement.mode=explicit`", "`acknowledge(record, type)`", "`commitSync()` sends the answers"],
         "show": ALL, "set": FULL, "links": {RI: "hide", RL: "hide", IB: "hide"},
         "code": {"title": "RedeliveryDemo.kt", "lines": cut("redel",
             "for (r in c1.poll(Duration.ofMillis(500))) {",
             "  val ack = when (r.offset()) {",
             "    0L -> AcknowledgeType.RELEASE",
             "    3L -> AcknowledgeType.REJECT",
             "    else -> AcknowledgeType.ACCEPT",
             "  }",
             "  c1.acknowledge(r, ack)",
             "c1.commitSync() // send the ...")},
         "beats": [
             {"say": "In the default mode, the next `poll` accepts the whole batch of the poll before.",
              "voice": "In the default mode, the next poll accepts the whole batch of the poll before.",
              "mark": ["anna"], "line": [0]},
             {"say": "In explicit mode, Anna answers each slip. Accept means done.",
              "mark": ["anna"], "line": [4, 6], "move": [[RA, "req", 0]], "notes": [["top", "ACCEPT: done", "mint"]]},
             {"say": "Release gives the slip back for another try. Use it for a failure that can pass, such as a timeout of the text service.",
              "mark": ["rail"], "line": [2], "move": [[RA, "back", 0, "back"]], "notes": [["top", "RELEASE: try again later", "plain"]]},
             {"say": "Reject archives it, for a failure that does not pass, such as a phone number that is not valid. Renew keeps the lock longer.",
              "mark": ["spike"], "line": [3], "notes": [["top", "REJECT: give up; RENEW: time", "plain"]]},
             {"say": "Then `commitSync()` sends the answers to the broker.",
              "voice": "Then commit sync sends the answers to the broker.",
              "mark": ["anna"], "line": [7]},
         ]},
        {"part": 2, "title": "Five tally marks put a slip on the spike",
         "chips": ["Delivery limit 5", "Offset 0: deliveries 2 to 5", "The other slips go on at once"],
         "show": ALL, "set": FULL, "links": {RI: "hide", RL: "hide", IB: "hide"},
         "code": {"title": "Output of RedeliveryDemo", "lines": cut("run_RedeliveryDemo box3",
             "c1 got offset 0, delivery 1 -> release",
             "c1 got offset 1, delivery 1 -> accept",
             "c1 got offset 3, delivery 1 -> reject",
             "c1 got offset 0, delivery 2 -> release",
             "c1 got offset 0, delivery 3 -> release",
             "c1 got offset 0, delivery 4 -> release",
             "c1 got offset 0, delivery 5 -> release: ...",
             "...the last delivery, so the broker ...")},
         "beats": [
             {"say": "In the demo, Anna releases slip 0 each time, rejects slip 3, and accepts the others. How many times does slip 0 come back?",
              "voice": "In the demo, Anna releases slip zero each time, rejects slip three, and accepts the others. How many times does slip zero come back?",
              "mark": ["anna"], "line": [0, 1, 2]},
             {"say": "Slip 3 goes on the manager's spike at once.",
              "voice": "Slip three goes on the manager's spike at once.",
              "mark": ["spike"], "line": [2], "set": {"spike": {"slips": ["off 3"]}, "rail": rail("0", "", "", "", "", "")},
              "move": [[RS, "write", 0]]},
             {"say": "Slip 0 came back four times, with delivery counts 2 to 5. Each time, it got one more tally mark.",
              "voice": "Slip zero came back four times, with delivery counts two to five. Each time, it got one more tally mark.",
              "mark": ["tally"], "line": [3, 4, 5], "set": {"spike": {"slips": ["off 3"]}, "tally": {"total": "4", "marks": 4},
                                                        "rail": rail("0", "", "", "", "", "")},
              "move": [[RA, "req", 0], [RA, "back", 800, "back"], [RA, "req", 1600]]},
             {"say": "On the test broker, the delivery limit was 5. On delivery 5, the release archived the slip.",
              "voice": "On the test broker, the delivery limit was five. On delivery five, the release archived the slip.",
              "mark": ["spike"], "line": [6, 7], "set": {"spike": {"slips": ["off 3", "off 0"]}, "tally": {"total": "5", "marks": 5},
                                                      "rail": EMPTY},
              "move": [[RS, "write", 0]], "notes": [["right", "offset 0: delivery count 5", "danger"]]},
             {"say": "The other slips went on at once. One bad slip did not hold the rail.",
              "mark": ["rail"], "set": {"spike": {"slips": ["off 3", "off 0"]}, "tally": {"total": "5", "marks": 5}, "rail": EMPTY}},
         ]},
        {"part": 2, "title": "The spike gets headers, and no value",
         "chips": ["`errors.deadletterqueue.topic.name`", "Two `dlq.` records, value null", "Lock 15000 to 60000; limit 2 to 10"],
         "show": ALL, "set": dict(FULL, rail=EMPTY, spike={"slips": ["off 3", "off 0"]}, tally={"total": "5", "marks": 5}),
         "links": {RI: "hide", RL: "hide", IB: "hide"},
         "code": {"title": "Output of RedeliveryDemo", "lines": cut("run_RedeliveryDemo run_lockbound box3",
             "DLQ: offset 3 of notifications-18399, ...",
             "...Offset rejected by client. (value null)",
             "DLQ: offset 0 of notifications-18399, ...",
             "...Offset delivery count exceeded the ...",
             "...threshold. (value null)",
             "...must be in the range 15000 to 60000...",
             "...must be in the range 2 to 10 inclusive.")},
         "beats": [
             {"say": "In the code, the spike is a dead-letter topic. The group setting `errors.deadletterqueue.topic.name` names it.",
              "voice": "In the code, the spike is a dead-letter topic. The group setting errors dot dead letter queue dot topic dot name names it.",
              "mark": ["spike"], "notes": [["right", "the spike: a dlq. topic", "sand"]]},
             {"say": "Its name begins with `dlq.`, the prefix that the test broker showed. The topic got two records, with headers.",
              "voice": "Its name begins with D L Q dot, the prefix that the test broker showed. The topic got two records, with headers.",
              "mark": ["spike"], "line": [0, 2]},
             {"say": "Slip 3 says: rejected by client. Slip 0 says: delivery count exceeded the threshold.",
              "voice": "Slip three says: rejected by client. Slip zero says: delivery count exceeded the threshold.",
              "mark": ["spike"], "line": [1, 3, 4]},
             {"say": "The value of each record was null, because the copy of the record is off by default. The headers give the topic and the offset.",
              "mark": ["book"], "line": [1, 4], "notes": [["left", "headers point into the log", "plain"]]},
             {"say": "The broker keeps the group settings in bounds. A lock must be 15000 to 60000 milliseconds, and a limit 2 to 10.",
              "voice": "The broker keeps the group settings in bounds. A lock must be fifteen thousand to sixty thousand milliseconds, and a limit two to ten.",
              "mark": ["clock"], "line": [5, 6]},
         ]},
        # ================= part 4: a queue built on a log
        {"part": 3, "title": "An accepted slip stays in the notebook",
         "chips": ["A queue built on a log", "`log.retention.hours` 168", "A RabbitMQ queue deletes"],
         "show": ALL, "set": dict(FULL, rail=EMPTY, spike={"slips": ["off 3", "off 0"]}),
         "links": {RS: "hide", IB: "hide"},
         "code": {"title": "kafka-share-groups.sh --describe", "lines": cut("run_sgdescribe box4",
             "GROUP           TOPIC               ...",
             "notify-18399    notifications-18399 ...",
             "...PARTITION  START-OFFSET  LAG",
             "...0          0             0")},
         "beats": [
             {"say": "At a coffee shop, a finished slip goes in the bin. Kafka does not do that.",
              "mark": ["rail"]},
             {"say": "An accept changes only the state of that group. The record stays in the notebook until retention deletes it: 168 hours, or 7 days.",
              "voice": "An accept changes only the state of that group. The record stays in the notebook until retention deletes it: one hundred sixty-eight hours, or seven days.",
              "mark": ["book"], "set": {"book": {"rows": 9, "fresh": True}}, "notes": [["top", "the record stays", "mint"]]},
             {"say": "The share-partition start offset is the first offset that is not finished. The broker forgets the records before it.",
              "mark": ["book"], "line": [0, 1, 2, 3]},
             {"say": "Here the start offset and the lag are 0, because the group finished each record.",
              "voice": "Here the start offset and the lag are zero, because the group finished each record.",
              "mark": ["rail"], "line": [3]},
             {"say": "A RabbitMQ quorum queue deletes a message after its ack. Its docs give 20 tries by default, against 5 for a share group.",
              "voice": "A Rabbit M Q quorum queue deletes a message after its ack. Its docs give twenty tries by default, against five for a share group.",
              "mark": ["spike"]},
             {"say": "So a share group is a queue built on a log. A second group, or a replay next month, can still read the record.",
              "mark": ["book"], "notes": [["top", "a queue on a log", "sand"]]},
         ]},
        {"part": 3, "title": "The price of sharing is the order",
         "chips": ["Offset 0 finished after 1 to 5", "No order for a key", "At most 2000 records in flight"],
         "show": ALL, "set": dict(FULL, rail=EMPTY, spike={"slips": ["off 3", "off 0"]}),
         "links": {RS: "hide", IB: "hide"},
         "beats": [
             {"say": "Members work side by side, and a released record comes back later.",
              "mark": ["rail"], "move": [[RI, "req", 0], [RL, "req", 300], [RA, "back", 600, "back"]]},
             {"say": "In the demo, offset 0 was finished after offsets 1 to 5. So a share group keeps no order for a key, and none for a partition.",
              "voice": "In the demo, offset zero was finished after offsets one to five. So a share group keeps no order for a key, and none for a partition.",
              "mark": ["rail"], "notes": [["left", "no order for a key", "danger"]]},
             {"say": "The usual mistake is to move an ordered job to a share group for more readers. A refund can then pass its payment.",
              "mark": ["anna"], "notes": [["top", "the usual mistake", "danger"]]},
             {"say": "Use a share group for work that stands alone, such as texts. Keep a consumer group for a ledger.",
              "mark": ["ivy"], "notes": [["right", "texts: share; ledger: consumer", "plain"]]},
             {"say": "The broker tracks only the records in flight: at most 2000 records of one partition for a group.",
              "voice": "The broker tracks only the records in flight: at most two thousand records of one partition for a group.",
              "mark": ["tally"]},
         ]},
        # ================= part 5: partition count and lag
        {"part": 4, "title": "Count rails from two measured rates",
         "chips": ["Target divided by each rate", "Assumed: 6,000 a second, 16 partitions", "Hard to change later"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "beats": [
             {"say": "Now a rail that keeps order: the ledger. The partition count is hard to change later, because new partitions move keys.",
              "mark": ["rail"]},
             {"say": "So measure two rates. How many records a second one partition takes, and how many one reader handles.",
              "mark": ["leo"], "notes": [["top", "two rates, measured by you", "plain"]]},
             {"say": "An example with assumed rates: the ledger must handle 6,000 payments a second, and one reader handles 400.",
              "voice": "An example with assumed rates: the ledger must handle six thousand payments a second, and one reader handles four hundred.",
              "mark": ["ivy"], "notes": [["top", "assumed rates, not measured", "plain"]]},
             {"say": "One partition takes 10,000 a second, so the producers need 1. The readers need 15, so take 16, and key by account.",
              "voice": "One partition takes ten thousand a second, so the producers need one. The readers need fifteen, so take sixteen, and key by account.",
              "mark": ["rail"], "notes": [["top", "16 partitions, keyed by account", "mint"]]},
             {"say": "When the readers are the limit and order does not matter, a share group is the cheaper fix.",
              "mark": ["anna"]},
         ]},
        {"part": 4, "title": "Watch the pile on each rail, not the sum",
         "chips": ["Log end minus the committed offset", "Lags 0, 1000 and 1000", "A total of 2000 says little"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "code": {"title": "LagDemo.kt and its output", "lines": cut("lag run_LagDemo box5",
             "val lag = end - offset.offset()",
             "partition 0: log end 1000, ...",
             "  ...committed 1000, lag    0",
             "partition 1: log end 1000, ...",
             "  ...committed    0, lag 1000",
             "partition 2: log end 1000, ...",
             "  ...committed    0, lag 1000",
             "total lag 2000 records")},
         "beats": [
             {"say": "Then watch the consumer lag: for each partition, the log end offset minus the committed offset of the group.",
              "mark": ["rail"], "line": [0], "notes": [["top", "lag: log end minus committed", "sand"]]},
             {"say": "The demo `LagDemo` computes it with two admin calls. A group reads 1,000 of 3,000 payments on 3 partitions, and commits.",
              "voice": "The demo lag demo computes it with two admin calls. A group reads one thousand of three thousand payments on three partitions, and commits.",
              "mark": ["leo"], "line": [0]},
             {"say": "Partition 0 has a lag of 0. Partitions 1 and 2 have a lag of 1,000 each.",
              "voice": "Partition zero has a lag of zero. Partitions one and two have a lag of one thousand each.",
              "mark": ["rail"], "line": [1, 2, 3, 4, 5, 6],
              "notes": [["left", "partition 0: lag 0", "mint"], ["right", "partitions 1, 2: lag 1000", "danger"]]},
             {"say": "A total of 2,000 says little. That is 5 seconds of work at 400 a second, but over an hour at 0.5.",
              "voice": "A total of two thousand says little. That is five seconds of work at four hundred a second, but over an hour at zero point five.",
              "mark": ["rail"], "line": [7]},
             {"say": "Alert on lag that grows, or on the age of the oldest record. Two stuck rails next to a healthy one point to a poison pill or a hot key.",
              "mark": ["rail"], "notes": [["top", "alert on lag that grows", "mint"]]},
         ]},
        {"part": 4, "title": "Old pages of the notebook can move away",
         "chips": ["Tiered storage", "`local.retention.ms`", "No production plugin ships"],
         "show": ALL, "set": FULL, "links": {RS: "hide", IB: "hide"},
         "code": {"title": "Tiered storage settings", "lines": cut("text",
             "remote.log.storage.system.enable",
             "remote.storage.enable",
             "local.retention.ms")},
         "beats": [
             {"say": "Old data costs disk. Tiered storage copies closed segments of the log to object storage, such as S3.",
              "voice": "Old data costs disk. Tiered storage copies closed segments of the log to object storage, such as S three.",
              "mark": ["book"], "notes": [["top", "old segments to object storage", "plain"]]},
             {"say": "Turn it on with one setting on the broker and one on the topic. A third setting says how long segments stay on the local disk.",
              "mark": ["book"], "line": [0, 1, 2]},
             {"say": "Apache Kafka ships no production plugin for the object store, and compacted topics cannot use it. The lesson did not test it.",
              "mark": ["book"], "notes": [["top", "not tested here", "danger"]]},
             {"say": "Back at the counter, Leo now only fetches slips. Why?",
              "mark": ["leo"]},
         ]},
        # ================= part 6: wrap the poll loop; back to the first scene
        {"part": 5, "title": "One barista fetches, and the others work",
         "chips": ["A consumer is not thread-safe", "`poll` on the thread `kafka-poll`", "Commit on the poll thread too"],
         "show": ["book", "leo", "spike", "rail", "ivy", "anna", "bell"], "set": dict(FULL, rail=rail("0", "1", "2", "3", "4", "")),
         "links": {RS: "hide", RA: "hide", IB: "hide"},
         "code": {"title": "RecordFlow.kt", "lines": cut("flow",
             "const val POLL_THREAD = \"kafka-poll\"",
             "val loop = launch(pollThread) {",
             "  ...poll(pollTimeout)) send(record)",
             "} catch (e: WakeupException) {",
             "} finally {",
             "  ...{ consumer.close() }",
             "awaitClose { consumer.wakeup() }")},
         "beats": [
             {"say": "A consumer is not thread-safe, so each call on it comes from one thread. And `poll` blocks that thread for up to its timeout.",
              "voice": "A consumer is not thread safe, so each call on it comes from one thread. And poll blocks that thread for up to its timeout.",
              "mark": ["leo"]},
             {"say": "So Leo only fetches. He gives each slip to Ivy, and Ivy does the work.",
              "mark": ["leo"], "move": [[RL, "req", 0], [RI, "req", 900]]},
             {"say": "In the code, Leo is a thread that only polls, named `kafka-poll`. Ivy is the worker.",
              "voice": "In the code, Leo is a thread that only polls, named Kafka poll. Ivy is the worker.",
              "mark": ["leo", "ivy"], "line": [0, 1, 2], "notes": [["left", "Leo: the poll thread", "sand"]]},
             {"say": "When the work is done, Ivy rings the bell. In the code, the bell is `wakeup()`, the one method that another thread can call.",
              "voice": "When the work is done, Ivy rings the bell. In the code, the bell is wake up, the one method that another thread can call.",
              "mark": ["bell"], "line": [6], "set": {"bell": {"ringing": True}}, "links": {IB: "solid"}, "move": [[IB, "kill", 0]],
              "notes": [["right", "the bell: wakeup()", "sand"]]},
             {"say": "A `poll` that waits then throws a wakeup exception at once. Leo catches it and closes the consumer on his own thread.",
              "voice": "A poll that waits then throws a wake up exception at once. Leo catches it and closes the consumer on his own thread.",
              "mark": ["leo"], "line": [3, 4, 5], "links": {IB: "solid"}},
         ]},
        {"part": 5, "title": "The bell stops a ten-second wait at once",
         "chips": ["`wakeup()` from the worker", "`WakeupException` on `kafka-poll`", "Close on the poll thread"],
         "flat": {"svg": SEQ_POLL},
         "beats": [
             {"say": "Here is the order. Leo polls with a timeout of 10 seconds, and gets 5 records.",
              "voice": "Here is the order. Leo polls with a timeout of ten seconds, and gets five records.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "He hands offsets 0 to 4 to Ivy, and polls again. That poll can wait the full 10 seconds.",
              "voice": "He hands offsets zero to four to Ivy, and polls again. That poll can wait the full ten seconds.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Ivy is done, so she calls `wakeup()` from her own thread.",
              "voice": "Ivy is done, so she calls wake up from her own thread.",
              "n": 5, "hi": ["m4"]},
             {"say": "The poll throws at once, and Leo closes the consumer. Commit on that thread too, never from the worker.",
              "voice": "The poll throws at once, and Leo closes the consumer. Commit on that thread too, never from the worker.",
              "n": 7, "hi": ["m5", "m6"]},
         ]},
        {"part": 5, "title": "The program ended about half a second later",
         "chips": ["504 to 526 ms in six runs", "Without `wakeup()`: the full 10 s", "Frameworks bring their own client"],
         "show": ["book", "leo", "spike", "rail", "ivy", "anna", "bell"], "set": dict(FULL, rail=rail("", "", "", "", "", "")),
         "links": {RS: "hide", RA: "hide"},
         "code": {"title": "Output of PollThreadDemo", "lines": cut("run_PollThreadDemo run_FlowDemoKt box6",
             "poll returned 5 records on kafka-poll",
             "worker got offset 0 on main",
             "worker got offset 4 on main",
             "poll on kafka-poll threw WakeupException...",
             "consumer closed on kafka-poll",
             "the poll thread ended 520 ms after ...",
             "the flow ended 511 ms after ...")},
         "beats": [
             {"say": "The demos put 5 records in a new topic, with a poll timeout of 10 seconds. Make a guess: how long does the program run after the fifth record?",
              "voice": "The demos put five records in a new topic, with a poll timeout of ten seconds. Make a guess: how long does the program run after the fifth record?",
              "mark": ["leo"], "line": [0]},
             {"say": "The `poll` ran on the thread `kafka-poll`. The Java worker ran on `main`, and the Kotlin collector on a pool thread.",
              "voice": "The poll ran on the thread Kafka poll. The Java worker ran on main, and the Kotlin collector on a pool thread.",
              "mark": ["ivy"], "line": [1, 2]},
             {"say": "After the fifth record, the program ended in 504 to 526 milliseconds, in six runs. That time includes the close.",
              "voice": "After the fifth record, the program ended in five hundred four to five hundred twenty-six milliseconds, in six runs. That time includes the close.",
              "mark": ["bell"], "line": [3, 4, 5, 6], "set": {"bell": {"ringing": True}}, "links": {IB: "solid"},
              "notes": [["right", "ended in 504-526 ms", "mint"]]},
             {"say": "Without `wakeup()`, the poll thread waits for the end of its 10-second poll.",
              "voice": "Without wake up, the poll thread waits for the end of its ten-second poll.",
              "mark": ["leo"], "set": {"leo": {"sleep": True}}, "links": {IB: "hide"},
              "notes": [["right", "no wakeup(): full 10 s", "danger"]]},
             {"say": "Spring for Apache Kafka and Quarkus write this loop for you. Each brings its own version of the Kafka client, so a new feature waits for the framework.",
              "mark": ["leo"], "links": {IB: "hide"}},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, Kafka 4.4 and Gradle", "15 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box3 box6 run_stubs run_ShareGroupDemo run_RedeliveryDemo",
             "cd labs",
             "docker compose -f env/kafka.yml up -d --wait",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l11.demo.ShareGroupDemo",
             "share group:    s1 got [4, 5, 8, 9], ...",
             "./gradlew :kafka:demo -Pmain=sfz.msg.l11.demo.RedeliveryDemo",
             "c1 got offset 0, delivery 5 -> release: ...",
             "./gradlew :kafka:test --tests 'sfz.msg.l11.*'",
             "15 tests completed, 15 failed",
             "kafka/src/main/java/sfz/msg/l11/SharePartition.java",
             "kafka/src/main/kotlin/sfz/msg/l11/RecordFlow.kt",
             "./gradlew :kafka:test --tests 'sfz.msg.l11.*'",
             "docker compose -f env/kafka.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start Kafka with Docker.",
              "voice": "Now do it on your own computer. From the labs folder, start Kafka with Docker.",
              "line": [0, 1]},
             {"say": "Run the demos with Gradle. Write down which members get records, and how many times slip 0 comes back, before you read the output.",
              "voice": "Run the demos with Gradle. Write down which members get records, and how many times slip zero comes back, before you read the output.",
              "line": [2, 3, 4, 5]},
             {"say": "Then run the lab tests. On the test Mac, all 15 tests failed at first.",
              "voice": "Then run the lab tests. On the test Mac, all fifteen tests failed at first.",
              "line": [6, 7]},
             {"say": "In `SharePartition.java`, write acquire, acknowledge and the start offset. In `RecordFlow.kt`, write the flow with its poll thread.",
              "voice": "In share partition dot java, write acquire, acknowledge and the start offset. In record flow dot K T, write the flow with its poll thread.",
              "line": [8, 9]},
             {"say": "Run the tests until all 15 pass. The broker tests compare your model with a real share group.",
              "voice": "Run the tests until all fifteen pass. The broker tests compare your model with a real share group.",
              "line": [10]},
             {"say": "Last, stop Kafka and delete its data.",
              "line": [11]},
         ]},
        {"part": 5, "title": "Back at the counter, three baristas share one rail",
         "chips": ["Share group or consumer group?", "Which thread calls `poll`?", "One partition with much more lag"],
         "show": ["book", "leo", "spike", "rail", "ivy", "anna", "clock", "tally"],
         "set": dict(FULL, spike={"slips": ["off 3", "off 0"]}),
         "links": {RS: "hide", IB: "hide"},
         "code": {"title": "From the labs folder", "lines": cut("box4 text",
             "...kafka-share-groups.sh \\",
             "  --bootstrap-server localhost:9092 --list",
             "kafka-consumer-groups.sh --describe")},
         "beats": [
             {"say": "The next sale day, three baristas share one rail, 4 slips each. A timer and a tally mark go on each slip.",
              "voice": "The next sale day, three baristas share one rail, four slips each. A timer and a tally mark go on each slip.",
              "mark": ["rail"], "move": [[RI, "req", 0], [RL, "req", 300], [RA, "req", 600]],
              "notes": [["top", "the pile shrinks", "mint"]]},
             {"say": "A slip that fails five times goes on the spike, and each accepted slip stays in the notebook.",
              "mark": ["spike"]},
             {"say": "In your code, look for which thread calls `poll`. Only that thread may touch the consumer.",
              "voice": "In your code, look for which thread calls poll. Only that thread may touch the consumer.",
              "mark": ["leo"], "notes": [["top", "which thread calls poll?", "sand"]]},
             {"say": "Run the share groups tool with the list option, to see which groups already share.",
              "mark": ["rail"], "line": [0, 1]},
             {"say": "For each consumer group, run describe, and look for one partition with much more lag than the others.",
              "mark": ["book"], "line": [2]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "spring"}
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
    out = ROOT / "content/story/msg-11.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    code = sum(1 for st in STORY["steps"] if st.get("code") or (st.get("flat") or {}).get("code"))
    flat = sum(1 for st in STORY["steps"] if (st.get("flat") or {}).get("svg"))
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min, "
          f"{code} with code, {flat} flat pictures")
