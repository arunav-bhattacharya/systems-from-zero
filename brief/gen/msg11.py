"""Lesson msg-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg11.py

The running example: the texting program reads `notifications` and texts each customer a receipt. It is slow, and a
consumer group cannot give it more readers than partitions. Each number and each output in the text comes from a run
on the test Mac (Apple M2 Max, Kafka 4.4.0 in Docker, kafka-clients 4.4.0) or from a source that the text names. The
runs are listed in brief/retrofit/msg-11.md. Pairs lesson: each Java sample has its Kotlin twin. No stage.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, bars, figure

read = lambda p: (ROOT / p).read_text()
run = lambda name: read(f"brief/gen/runs/msg-11/{name}.txt")
D = "labs/kafka/src/demo/"
SG_J, SG_K = D + "java/sfz/msg/l11/demo/ShareGroupDemo.java", D + "kotlin/sfz/msg/l11/demo/ShareGroupDemo.kt"
RD_J, RD_K = D + "java/sfz/msg/l11/demo/RedeliveryDemo.java", D + "kotlin/sfz/msg/l11/demo/RedeliveryDemo.kt"
LG_J, LG_K = D + "java/sfz/msg/l11/demo/LagDemo.java", D + "kotlin/sfz/msg/l11/demo/LagDemo.kt"
PT_J, FL_K = D + "java/sfz/msg/l11/demo/PollThreadDemo.java", D + "kotlin/sfz/msg/l11/demo/FlowDemo.kt"
RF_SOL = "labs/kafka/src/solution/kotlin/sfz/msg/l11/RecordFlow.kt"
JD = "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/consumer/"
SHARE = JD + "KafkaShareConsumer.html"
KIP932 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-932%3A+Queues+for+Kafka"
RABBIT = "https://www.rabbitmq.com/docs/quorum-queues"
TIERED = "https://kafka.apache.org/44/operations/tiered-storage/"
ADDR = "The demos use `localhost:9092`. To use another address, set `KAFKA_BOOTSTRAP` before the command."


def block(path, start):
    """The lines of a lab file from the line that contains `start` to the line that closes its first brace."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    depth, out = 0, []
    for l in lines[i:]:
        out.append(l)
        depth += l.count("{") - l.count("}")
        if depth <= 0 and "{" in "".join(out):
            break
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


def demo(pj, pk, main, maink=None, args=""):
    a = f" -Pargs={args}" if args else ""
    return {"lang": "java", "title": pj.rsplit("/", 1)[1], "src": read(pj), "file": pj,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l11.demo.{main}{a}",
            "alt": {"lang": "kotlin", "title": pk.rsplit("/", 1)[1], "src": read(pk), "file": pk,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l11.demo.{maink or main + 'Kt'}{a}"}}


def text(s):
    return "```text\n" + s + "```"


# ------------------------------------------------------------------ part 1
S0 = """A consumer group gives each partition to one member. So it never uses more readers than the topic has partitions, and the extra members wait.

The example is the texting program. It reads the topic `notifications` and texts each customer a receipt. Say each text takes 200 ms at the texting company, so one reader sends 5 texts a second. The topic has 6 partitions, so a consumer group runs at most 6 busy members: 30 texts a second. A sale day brings 300 payments a second, and the backlog grows by 270 each second.

The usual fix is more partitions. It has costs, as the lessons on producers and partitions showed. Adding partitions later moves keys to other partitions. Each partition is files on each broker that keeps a copy. And for most of the year the extra partitions stay nearly empty.

Texts need no order: two receipts can go out in either order. What the program wants is a queue: any free reader takes the next record and says when it is done.

A share group gives a topic that queue. Its members own no partitions. Each member reads from each partition, and the broker gives out the records one by one. In code, use `KafkaShareConsumer` in place of `KafkaConsumer`, with the same `subscribe` and `poll`. There is no `seek` and no partition of your own. A consumer group and a share group can read the same topic at the same time, each with its own progress.

`ShareGroupDemo` puts 12 notifications in a topic with one partition. Three members of a consumer group read it, and three members of a share group. On the test Mac, one member of the consumer group got all 12 records, and the other two got none. In the share group, each member got 4 records, in pairs. A second run split them in other pairs, but again 4 each.

Next action: run the box, and write which members you expect to get records in each group."""


def lane(kind):
    def draw(s, x, y):
        s.card(x + 10, y, 300, 30, "partition 0: 12 records", "lilac")
        got = [("c1", "none", "stone"), ("c2", "none", "stone"), ("c3", "12 records", "sky")] if kind == "cg" else \
              [("s1", "4 records", "acc"), ("s2", "4 records", "mint"), ("s3", "4 records", "mint")]
        for i, (m, n, hue) in enumerate(got):
            cx = x + 10 + i * 104
            s.line(cx + 46, y + 32, cx + 46, y + 56, "ln", True)
            s.card(cx, y + 60, 92, 46, m, hue, sub=n)
    return draw


L0 = ("Two versions of one topic with one partition and 12 records. In the consumer group, c3 gets all 12 records and c1 and "
      "c2 get none. In the share group, s1, s2 and s3 get 4 records each.")
V0 = [("Consumer group", lane("cg")), ("Share group", lane("sg"))]
FIG0 = figure(
    "One partition feeds one reader, or three",
    "Who gets the 12 records of one partition, with three members in each kind of group.",
    compare(L0, 112, *V0), compare(L0, 112, *V0, wide=False),
    "Run of `ShareGroupDemo` on the test Mac. Which member gets which pair changes from run to run.")

# ------------------------------------------------------------------ part 2 (the video "share-groups" sits here)
S1 = """The broker locks each record that it gives to a member. When the lock runs out before an answer, the record is free for each member again.

For each partition that a share group reads, the broker keeps a state for each record that is not finished. The states are in KIP-932, the proposal that added share groups:

1. Available: the record waits for a member.
2. Acquired: one member has the record, under a lock.
3. Acknowledged: done.
4. Archived: given up, never given out again.

A `poll` acquires available records for that member. Each acquisition adds one to the delivery count of the record. The share-partition start offset is the first offset that is not finished. The broker forgets the records before it.

On the test broker, `group.share.record.lock.duration.ms` was 30000. So by default a member has 30 seconds to answer. A group can set its own value with `share.record.lock.duration.ms`.

`RedeliveryDemo lock` shows what happens without an answer. The group lock is 15 seconds, the lowest value that the broker accepts. Member c1 takes offsets 0 and 1, and then it freezes: no answer, no poll. Member c2 reads the same topic. On the test Mac:

- At 6.1 seconds, c1 held offsets 0 and 1.
- At 11.6 seconds, c2 got offsets 2 to 5, with delivery count 1.
- At 21.1 seconds, c2 got offsets 0 and 1, with delivery count 2.

That is 15.0 seconds after the freeze, in each of three runs. During that time c1 was still a member of the group: its client was open, and the session timeout was 45000 ms. The group did not have to find that c1 was gone. The lock alone freed the records.

So a slow member and a dead member look the same to the broker. Set the lock longer than the slowest normal record, or the record goes to a second member while the first one still works on it.

Next action: run the box, and write when you expect c2 to get offsets 0 and 1."""


def fig1(wide):
    return sequence(
        "Sequence: c1 acquires offsets 0 and 1 at 6.1 seconds and freezes. c2 polls and gets offsets 2 to 5 at 11.6 seconds. "
        "The locks on 0 and 1 run out 15 seconds after c1 took them, and at 21.1 seconds c2 gets 0 and 1 with delivery count 2.",
        [("c1", "sky"), ("Broker", "lilac"), ("c2", "sky")],
        [("call", 0, 1, ("poll at 6.1 s", "poll 6.1 s")), ("reply", 1, 0, ("offsets 0, 1, locked", "0, 1 locked")),
         ("note", 0, "freezes", "stone"),
         ("call", 2, 1, ("poll", "poll")), ("reply", 1, 2, ("2 to 5 at 11.6 s", "2-5, 11.6 s")),
         ("note", 1, ("15 s: locks run out", "locks run out"), "acc"),
         ("reply", 1, 2, ("0, 1, delivery 2, at 21.1 s", "0, 1 again"))], wide=wide)


FIG1 = figure(
    "A lock that runs out frees the record",
    "Two members of one share group with a 15-second lock, from the top to the bottom.",
    fig1(True), fig1(False),
    "Run of `RedeliveryDemo lock` on the test Mac, three times with the same times.")

# ------------------------------------------------------------------ part 3
S2 = """Answer each record with ACCEPT, RELEASE or REJECT. A record that is released again and again is archived at the delivery limit, and the broker can copy it to a dead-letter topic.

In the default mode, `share.acknowledgement.mode=implicit`, the next `poll` accepts the whole batch of the poll before. Set `explicit`, and answer each record with `acknowledge(record, type)`. kafka-clients 4.4.0 has four types:

- ACCEPT: done.
- RELEASE: give it back for another try, for a failure that can pass, such as a timeout at the texting company.
- REJECT: archive it, for a failure that does not pass, such as a phone number that is not valid.
- RENEW: keep the lock longer, for a slow record.

`commitSync()` sends the answers to the broker. The box shows the loop.

On the test broker, `group.share.delivery.count.limit` was 5. `RedeliveryDemo` releases offset 0 each time, rejects offset 3, and accepts the others. On the test Mac, offset 0 came back four times, with delivery counts 2 to 5. On delivery 5, the release archived it. The other records went on at once.

The group setting `errors.deadletterqueue.topic.name` names a dead-letter topic. The demo creates it with `errors.deadletterqueue.group.enable=true`. Its name begins with `dlq.`, the prefix that the test broker showed. The topic got two records, with headers:

1. Offset 3, delivery count 1: `Offset rejected by client.`
2. Offset 0, delivery count 5: `Offset delivery count exceeded the threshold.`

The value of each record was null, because `errors.deadletterqueue.copy.record.enable` was false by default. The headers give the topic and the offset, so a tool can read the original from the log. The feature `share.version` was at level 2 on the test broker.

The broker keeps the settings of a group in bounds. A lock of 10000 ms failed with `share.record.lock.duration.ms must be in the range 15000 to 60000 inclusive.` A limit of 11 failed with the range 2 to 10.

Next action: run the box, and write how many times offset 0 is delivered before you read it."""

FIG2 = figure(
    "Five deliveries, then the dead-letter topic",
    "The path of offset 0 in `RedeliveryDemo`, which c1 releases each time.",
    flow("Flow: offset 0 is acquired with delivery count 1. It is released and acquired again until delivery "
         "5. The release on delivery 5 archives it, and the broker writes a record with headers to the dlq. topic.",
         [("Acquired", ("count 1", "delivery count 1, locked"), "sky"),
          ("Released", ("counts 2-5", "back, delivery counts 2 to 5"), "stone"),
          ("Archived", ("at count 5", "at delivery count 5"), "acc"), ("dlq. topic", ("headers", "headers, value null"), "butter")]),
    flow("Flow: offset 0 is acquired with delivery count 1. It is released and acquired again until delivery "
         "5. The release on delivery 5 archives it, and the broker writes a record with headers to the dlq. topic.",
         [("Acquired", ("count 1", "delivery count 1, locked"), "sky"),
          ("Released", ("counts 2-5", "back, delivery counts 2 to 5"), "stone"),
          ("Archived", ("at count 5", "at delivery count 5"), "acc"), ("dlq. topic", ("headers", "headers, value null"), "butter")], wide=False),
    "Run of `RedeliveryDemo` on the test Mac. Offset 3, which c1 rejects, goes to the same topic with delivery count 1.")

# ------------------------------------------------------------------ part 4
S3 = """A share group is a queue built on a log. It has the state, the timer and the retry limit of a queue, but an ACCEPT deletes nothing.

Put three designs side by side. The first is a quorum queue of RabbitMQ, the queue of the lesson on brokers. Its numbers come from the RabbitMQ documentation, read for this lesson. The Kafka numbers come from the test broker.

| | RabbitMQ quorum queue | Share group | Consumer group |
|---|---|---|---|
| Progress | a state for each message | a state for each record in flight | one offset for each partition |
| Tries before it gives up | 20 by default | 5 by default | no limit |
| When it gives up | drop, or a dead-letter exchange | archive, or the `dlq.` topic | what your code does |
| After success | the message is deleted | the record stays in the log | the record stays in the log |
| Order | lost with redelivery and many readers | lost | kept in each partition |

The first three rows are a queue. RELEASE is "put it back", and REJECT is "throw it away".

The fourth row is the log. A queue deletes a message when a reader acknowledges it. A second team that wants the same messages needs its own queue, and nobody can read old messages again. An ACCEPT in a share group changes only the state of that group. The record stays until retention deletes it, and `log.retention.hours` was 168 on the test broker: 7 days. A consumer group, a second share group or a replay next month can still read it.

The last row is the price. Members work side by side, and a released record comes back later. In `RedeliveryDemo`, offset 0 was finished after offsets 1 to 5. So a share group keeps no order for a key, and none for a partition. Use it for work items that stand alone, such as texts. Keep a consumer group for a ledger, where a refund must come after its payment.

The broker tracks only the records in flight. `group.share.partition.max.record.locks` was 2000 on the test broker, so at most 2000 records of one partition are in flight for a group.

Next action: run the box, and read the start offset and the lag of your share group."""


def keep(kind):
    def draw(s, x, y):
        if kind == "q":
            s.card(x + 14, y, 140, 36, "0, 1 deleted", "acc")
        for i in range(4):
            if kind == "q" and i < 2:
                continue
            s.card(x + 14 + i * 74, y, 66, 36, ("msg " if kind == "q" else "rec ") + str(i), "lilac")
        s.text(x + 160, y + 62, "reader acknowledges 0 and 1" if kind == "q" else "group accepts 0 and 1", "cap mute")
        s.text(x + 160, y + 84, "a second reader finds 2 and 3" if kind == "q" else "a second group reads 0 to 3", "cap")
    return draw


L3 = ("Two versions. In a queue, the reader acknowledges messages 0 and 1, and the broker deletes them, so a second reader finds "
      "only 2 and 3. In a share group, the group accepts records 0 and 1, and the records stay, so a second group reads 0 to 3.")
V3 = [("Queue: the ack deletes", keep("q")), ("Share group: the log keeps", keep("sg"))]
FIG3 = figure(
    "An accept leaves the record in the log",
    "What a second reader finds after the first one finished records 0 and 1.",
    compare(L3, 96, *V3), compare(L3, 96, *V3, wide=False),
    "RabbitMQ from its documentation, not run here. Share group from the test broker: retention was 7 days.")

TRY3 = {"lang": "bash", "title": "from the labs folder", "src": """docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-share-groups.sh \\
  --bootstrap-server localhost:9092 --list
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-share-groups.sh \\
  --bootstrap-server localhost:9092 --describe --group notify-18399
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-configs.sh \\
  --bootstrap-server localhost:9092 --entity-type groups --entity-name notify-18399 \\
  --alter --add-config share.record.lock.duration.ms=10000
"""}

# ------------------------------------------------------------------ part 5
S4 = """Choose the partition count from two measured rates, and watch the lag of each partition, and whether it grows.

The partition count is expensive to change later, because new partitions move keys. So measure two rates on your own computers. First, how many records a second one partition takes from your producers. Second, how many records a second one copy of your reader handles. Divide your target by each rate, take the larger result, and add room for growth.

An example with assumed rates, not measured here. The ledger program must handle 6,000 payments a second in two years. One partition takes 10,000 records a second, and one ledger reader handles 400. The producers need 1 partition, and the readers need 15. Take 16, and key by account, so each account keeps its order. When the readers are the limit and order does not matter, a share group is the cheaper fix.

Then watch the consumer lag: for each partition, the log end offset minus the committed offset of the group. `LagDemo` computes it with two admin calls. A group reads 1,000 of 3,000 payments in a topic with 3 partitions, and commits. On the test Mac:

1. Partition 0: log end 1000, committed 1000, lag 0.
2. Partitions 1 and 2: log end 1000, committed 0, lag 1000 each.

`kafka-consumer-groups.sh --describe` printed the same three lags. A total of 2000 says little.\n\nFor a reader that handles 400 records a second, 2000 records is 5 seconds of work. For a reader that handles 0.5 a second, it is more than an hour. Alert on lag that grows, or on the age of the oldest record that waits. Look at each partition: two stuck partitions next to a healthy one point to a poison pill or a hot key.

Old data costs disk. Tiered storage copies closed segments to object storage, such as S3. Turn it on with `remote.log.storage.system.enable` on the broker and `remote.storage.enable` on a topic. `local.retention.ms` sets how long segments stay on the local disk.\n\nApache Kafka ships no production plugin for the object store, and compacted topics cannot use it. Not tested here. Source: the tiered storage page of the Kafka 4.4 documentation.

Next action: run the box, and find the partition with the largest lag."""

FIG4 = figure(
    "Two partitions hold all of the lag",
    "The lag of the settlement group in each partition, after it read 1,000 of 3,000 payments.",
    bars([("partition 0", 0, "0", "mint"), ("partition 1", 1000, "1,000", "sky"), ("partition 2", 1000, "1,000", "sky")], 1000,
         "Bars: the lag of partition 0 is 0, of partition 1 is 1,000, of partition 2 is 1,000. The total is 2,000.", 1),
    bars([("partition 0", 0, "0", "mint"), ("partition 1", 1000, "1,000", "sky"), ("partition 2", 1000, "1,000", "sky")], 1000,
         "Bars: the lag of partition 0 is 0, of partition 1 is 1,000, of partition 2 is 1,000. The total is 2,000.", 1, wide=False),
    "Run of `LagDemo` on the test Mac. `kafka-consumer-groups.sh --describe` printed the same lags.")

# ------------------------------------------------------------------ part 6
S5 = """Run the poll loop on one thread of its own, hand each record to the worker, and call `wakeup()` to stop it. That is the shape of each wrapper over a Kafka consumer, in a framework or in a Kotlin `Flow`.

Two facts from the lesson on the poll loop shape the wrapper. A consumer is not thread-safe, so each call on it comes from one thread. And `poll` blocks that thread for up to its timeout.

So the wrapper does this:

1. It starts a thread that only polls, and gives each record to the worker. The Java demo uses a small `BlockingQueue`. The Kotlin demo uses `channelFlow`, and `send` waits when the collector is slow.
2. When the worker is done, it calls `wakeup()`, the one method that another thread can call. A `poll` that waits throws `WakeupException` at once.
3. The poll thread catches it and closes the consumer. Commit on that thread too, never from the worker.

In Kotlin, `awaitClose { consumer.wakeup() }` runs when the collector stops.

`PollThreadDemo` and `FlowDemo` put 5 records in a new topic, with a poll timeout of 10 seconds. On the test Mac, `poll` ran on the thread `kafka-poll`. The Java worker ran on `main`, and the Kotlin collector on `DefaultDispatcher-worker-2`. After the fifth record, the program ended in 504 to 526 ms, in six runs. That time includes `close`. Without `wakeup()`, the poll thread waits for the end of its 10-second poll.

In larger services, a framework writes this loop and calls your code for each record. Spring for Apache Kafka and Quarkus are two examples. Each also makes the choices of this track for you: when to commit and what to do with a failure. Each brings its own version of kafka-clients, so a feature of a newer client is not there until the framework upgrades.

Next action: run the box, and write on which thread `poll` runs before you read the output."""


def fig5(wide):
    return sequence(
        "Sequence: the poll thread polls with a 10-second timeout and gets 5 records. It sends them to the worker. The worker "
        "calls wakeup, the blocked poll throws WakeupException, and the poll thread closes the consumer, about half a second "
        "after the fifth record.",
        [(("Worker", "Worker"), "sky"), (("kafka-poll", "kafka-poll"), "lilac"), (("Broker", "Broker"), "lilac")],
        [("call", 1, 2, ("poll, timeout 10 s", "poll 10 s")), ("reply", 2, 1, "5 records"),
         ("call", 1, 0, ("records 0 to 4", "0 to 4")),
         ("call", 1, 2, ("poll, blocks", "poll")),
         ("call*", 0, 1, "wakeup()"), ("note", 1, ("WakeupException", "Wakeup"), "stone"),
         ("note", 1, ("close", "close"), "stone", ("ends in about 0.5 s", "0.5 s"))], wide=wide)


FIG5 = figure(
    "wakeup() ends a blocked poll early",
    "The worker, the poll thread and the broker, from the top to the bottom.",
    fig5(True), fig5(False),
    "Runs of `PollThreadDemo` and `FlowDemo` on the test Mac: 504 to 526 ms after the fifth record, with `close`.")

# ------------------------------------------------------------------ code from the lab
CMP_J = block(RD_J, 'try (var c1 = shareConsumer(group, "c1"))')
CMP_K = block(RD_K, 'shareConsumer(group, "c1").use { c1 ->')
rf = read(RF_SOL).splitlines()
i = next(k for k, l in enumerate(rf) if l.startswith("fun <K, V> Consumer<K, V>.records"))
DRILL_K = "\n".join(rf[i:]) + "\n"

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-11",
 "format": 2,
 "title": "Share groups and running Kafka in production",
 "minutes": 65,
 "goal": "By the end, you can explain how a share group lets many readers take records from one partition. You can predict what locks, answers and the delivery limit do to a record. You can also size partitions from measured rates, read lag per partition, and wrap the poll loop on one thread.",
 "before": [
  {"id": "msg-08", "idea": "A consumer group gives each partition to exactly one member, so members beyond the partition count wait."},
  {"id": "msg-01", "idea": "A queue gives each message to one free reader, redelivers it without an acknowledgement, and deletes it after one."},
  {"id": "msg-09", "idea": "A record that keeps failing goes to a dead-letter topic with headers that say where it came from."}
 ],
 "warmup": {
  "q": "A topic has one partition with 12 records. Three members of a consumer group read it, and three members of a share group. How many members of each group get records?",
  "options": ["1 in each group", "3 in each group", "1 in the consumer group, 3 in the share group", "3 in the consumer group, 1 in the share group"],
  "answer": 2,
  "why": "A consumer group gives the partition to one member. A share group gives records of the partition to each member. On the test Mac, `ShareGroupDemo` gave all 12 records to one consumer-group member, and 4 records to each share-group member."
 },
 "sections": [
  {"h": "Where a consumer group stops", "body": S0, "figure": FIG0,
   "refs": [{"title": "KafkaShareConsumer (Kafka 4.4 javadoc)", "url": SHARE, "kind": "docs"}],
   "try": {"title": "Three readers, one partition, two groups", "minutes": 4,
    "steps": ["From `labs`, start Kafka 4.4.0: `docker compose -f env/kafka.yml up -d --wait`.",
              "Read `ShareGroupDemo`. It waits until all six members joined, then writes 12 records.",
              "Write which members of each group get records.",
              "Run the Java or the Kotlin command of the box. " + ADDR],
    "code": demo(SG_J, SG_K, "ShareGroupDemo"),
    "expect": text(run("ShareGroupDemo")) + "\n\nThe Kotlin run gave s1 `[0, 1, 6, 7]`, s2 `[4, 5, 8, 9]` and s3 `[2, 3, 10, 11]`. Which consumer-group member gets all 12, and which pairs go where, change from run to run. Each run took about 8 seconds."}},
  {"h": "A lock on each record", "body": S1, "figure": FIG1,
   "refs": [{"title": "KIP-932: Queues for Kafka", "url": KIP932, "kind": "read"}],
   "try": {"title": "Freeze a member and wait for its locks", "minutes": 4,
    "steps": ["Read `lockExpiry` in `RedeliveryDemo`. The group lock is 15 seconds.",
              "Write when c2 gets offsets 0 and 1, and with which delivery count.",
              "Run the command of the box with `-Pargs=lock`, in Java or in Kotlin."],
    "code": demo(RD_J, RD_K, "RedeliveryDemo", args="lock"),
    "expect": text(run("RedeliveryDemo_lock")) + "\n\nThe Java and the Kotlin demo printed the same times on the test Mac, and a third run printed 11.7 in place of 11.6."}},
  {"h": "Release, reject, and the limit", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4 group configs: share.* and errors.deadletterqueue.*", "url": "https://kafka.apache.org/44/configuration/group-configs/", "kind": "docs"}],
   "try": {"title": "Release one record five times", "minutes": 4,
    "steps": ["Read `redelivery` in `RedeliveryDemo`. c1 releases offset 0 and rejects offset 3.",
              "Write how many times offset 0 is delivered, and what the dead-letter topic holds.",
              "Run the command of the box, in Java or in Kotlin."],
    "code": demo(RD_J, RD_K, "RedeliveryDemo"),
    "expect": text(run("RedeliveryDemo")) + "\n\nThe Java and the Kotlin demo printed the same lines. The topic number differs in each run."}},
  {"h": "A queue built on a log", "body": S3, "figure": FIG3,
   "refs": [{"title": "RabbitMQ quorum queues: delivery limit and dead-lettering", "url": RABBIT, "kind": "docs"}],
   "try": {"title": "Ask the broker about a share group", "minutes": 3,
    "steps": ["Run the `--list` command of the box. Find a group `notify-<run>` of your `RedeliveryDemo` run.",
              "Run `--describe` with your group in place of `notify-18399`.",
              "Run the last command with your group. Read the error."],
    "code": TRY3,
    "expect": "`--describe` printed on the test Mac:\n\n```text\nGROUP           TOPIC               PARTITION  START-OFFSET  LAG\nnotify-18399    notifications-18399 0          0             0\n```\n\nThe lag is 0, because the group finished each record. The last command fails with `InvalidConfigurationException: share.record.lock.duration.ms must be in the range 15000 to 60000 inclusive.`"}},
  {"h": "Partition count and lag", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4: tiered storage", "url": TIERED, "kind": "docs"}],
   "try": {"title": "Compute lag, then ask the tool", "minutes": 4,
    "steps": ["Read `LagDemo`. It reads 1,000 of 3,000 payments, commits, and computes the lag.",
              "Run the Java or the Kotlin command of the box.",
              "Run the command that it prints, with `docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/` before it."],
    "code": demo(LG_J, LG_K, "LagDemo"),
    "expect": text(run("LagDemo")) + "\n\nThe tool printed the same lags:\n\n```text\nGROUP            TOPIC           PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG\nsettlement-88664 payments-88664  0          1000            1000            0\nsettlement-88664 payments-88664  1          0               1000            1000\nsettlement-88664 payments-88664  2          0               1000            1000\n```"}},
  {"h": "Wrap the poll loop", "body": S5, "figure": FIG5,
   "refs": [{"title": "KafkaConsumer (Kafka 4.4 javadoc): multi-threaded processing and wakeup", "url": JD + "KafkaConsumer.html", "kind": "docs"}],
   "try": {"title": "Stop a 10-second poll at once", "minutes": 3,
    "steps": ["Read `PollThreadDemo` or `FlowDemo`. The poll timeout is 10 seconds.",
              "Write on which thread `poll` runs, and how long the program runs after the fifth record.",
              "Run the Java or the Kotlin command of the box.",
              "Stop Kafka and delete its data: `docker compose -f env/kafka.yml down -v`."],
    "code": demo(PT_J, FL_K, "PollThreadDemo", "FlowDemoKt"),
    "expect": text(run("PollThreadDemo")) + "\n\nThe Kotlin demo printed `collector got offset 0 on DefaultDispatcher-worker-2`, and `the flow ended 511 ms after the fifth record`. Six runs gave 504 to 526 ms."}}
 ],
 "analogy": "Picture the coffee counter with its slips on a rail. Each barista used to own one rail, so a new barista had no rail and waited. Now any free barista takes the next slip from any rail. She clips a 30-second timer to it and makes a tally mark on it.\n\nIf she gives the slip back, or her timer rings, the slip goes back on the rail for anyone. After five tally marks, the slip goes on the manager's spike, as in the lesson on dead letters. The picture breaks at the end. A finished slip goes in the bin at a café, but in Kafka the record stays in the notebook.",
 "in_your_world": "You meet this in each service that reads work items and needs more readers than partitions, such as notifications, image resizing or webhook calls. Run `kafka-share-groups.sh --list` to see which groups already share. For each consumer group, run `kafka-consumer-groups.sh --describe` and look for one partition with much more lag than the others.",
 "mistake": "The usual mistake is to move an ordered workload to a share group to get more readers. A share group keeps no order for a key: a released record comes back after later records. A ledger or anything that keeps a running state for each account must stay on a consumer group.",
 "compare": {
  "title": "Explicit answers in RedeliveryDemo, Java and Kotlin",
  "java": {"title": "RedeliveryDemo.java", "src": CMP_J},
  "kotlin": {"title": "RedeliveryDemo.kt", "src": CMP_K},
  "note": "The two versions make the same calls. Java picks the type with a nested `?:` expression, Kotlin with `when`. Both call `acknowledge(r, ack)` for each record and `commitSync()` after each poll, which sends the answers. `deliveryCount()` is an `Optional` in both, because a plain consumer has no delivery count."
 },
 "worked": {
  "title": "Replay RedeliveryDemo on a share-partition",
  "steps": [
   {"say": "Write the six records with their state and delivery count. Each starts available, with count 0. The start offset is 0.", "lang": "text",
    "code": "0 available 0   1 available 0   2 available 0\n3 available 0   4 available 0   5 available 0\nstart offset 0"},
   {"say": "c1 polls and acquires all six. Each count becomes 1. c1 releases 0, rejects 3, and accepts the others.", "lang": "text",
    "code": "0 available 1   1 acknowledged  2 acknowledged\n3 archived      4 acknowledged  5 acknowledged\nstart offset 0   (0 is not finished)"},
   {"say": "c1 acquires 0 again and releases it, for deliveries 2, 3 and 4. Each acquisition adds one to the count.", "lang": "text",
    "code": "0 available 4\nstart offset 0"},
   {"say": "Delivery 5 is at the limit. The release archives the record, and the start offset moves past the last record.", "lang": "text",
    "code": "0 archived 5   ->  dlq. topic: offset 0, delivery count 5\n3 archived 1   ->  dlq. topic: offset 3, delivery count 1\nstart offset 6"}
  ]
 },
 "lab": {
  "title": "Model a share-partition, then a Flow",
  "minutes": 12,
  "needs": ["Docker"],
  "files": ["labs/kafka/src/main/java/sfz/msg/l11/SharePartition.java", "labs/kafka/src/main/kotlin/sfz/msg/l11/RecordFlow.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 15 failed. `ShareGroupOnBrokerTest` starts Kafka 4.4 with Testcontainers.",
   "In `SharePartition.java`, write `acquire`, `acknowledge` and `startOffset`. Each method that takes `nowMs` first ends the locks that ran out.",
   "In `RecordFlow.kt`, write `records()`: a `channelFlow` that polls on a thread named `POLL_THREAD` and calls `wakeup()` in `awaitClose`.",
   "Run the tests until all 15 pass. The broker tests compare your model with a real share group."
  ],
  "hints": [
   "On a RELEASE or an expired lock, a record at the delivery limit is archived, not made available.",
   "`acquire` counts the records that are already acquired. It stops at `maxRecords` or at `maxRecordLocks`.",
   "Close the consumer in `finally`, inside `withContext(NonCancellable)`: the coroutine is cancelled when `finally` runs."
  ],
  "done_when": "All 15 tests in `SharePartitionTest`, `RecordFlowTest` and `ShareGroupOnBrokerTest` pass."
 },
 "drill": {
  "title": "The Flow wrapper from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `records()` from memory: one poll thread, `send` for each record, `close` in `finally`, `wakeup()` in `awaitClose`. Then answer: why must `wakeup()` and not `close()` be called from the collector side? Compare with the answer.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "solo": True}
 },
 "recap": [
  "A consumer group uses at most one member for each partition, and a share group lets each member read each partition.",
  "The broker locks each record that it gives out, and a lock that runs out frees the record without a group change.",
  "ACCEPT, RELEASE, REJECT and RENEW answer each record, and the delivery limit archives a record into the `dlq.` topic.",
  "A share group is a queue built on a log: records stay after an ACCEPT, and no order is kept.",
  "Size partitions from two measured rates, and watch the lag of each partition and whether it grows.",
  "A wrapper polls on one thread, gives records to a worker, and stops the poll with `wakeup()`."
 ],
 "quiz": [
  {"q": "A consumer group has 8 members, and its topic has 6 partitions. What do the two extra members do?",
   "options": ["Each takes half of a partition", "Nothing, until a member leaves or partitions are added", "They read the same partitions as backups", "The broker refuses them"],
   "answer": 1,
   "why": "In a consumer group, each partition has exactly one owner, so the extra members get none. They take over when an owner leaves. Many members on one partition is what a share group does.",
   "from": "msg-08"},
  {"q": "A share group has the default settings. A member releases one record each time it gets it. What happens after its fifth delivery?",
   "options": ["It comes back each 30 seconds, forever", "The partition stops until a member accepts it", "The broker archives it, and copies it to the dead-letter topic if the group names one", "The member must seek past it"],
   "answer": 2,
   "why": "The delivery limit is 5 by default. On the test Mac, the release on delivery 5 archived offset 0, and the `dlq.` topic got a record with delivery count 5. The other records went on at once."},
  {"q": "A member of a share group with a 15-second lock takes two records and freezes. Its client stays open. When does another member get the two records?",
   "options": ["After the session timeout of 45 seconds", "15 seconds after the first member took them", "Never, until the first member closes", "At once"],
   "answer": 1,
   "why": "The lock alone frees a record. In `RedeliveryDemo lock`, c1 took offsets 0 and 1 at 6.1 seconds. c2 got them at 21.1 seconds, while c1 was still a member."},
  {"q": "The settlement group shows a lag of 0, 1000 and 1000 on three partitions. What does that say first?",
   "options": ["The group is 2000 records behind, so add members", "Two partitions do not move: look for a stuck record or a missing reader there", "The topic needs more partitions", "The lag is normal for 3 partitions"],
   "answer": 1,
   "why": "Look at each partition. A total hides that one partition is done and two did not move. In `LagDemo`, the group read only partition 0. In a live group, a poison pill or a hot key gives the same picture."},
  {"q": "A Kotlin collector takes five records from a Flow over a consumer, and stops. `poll` has a 10-second timeout. What ends the poll early?",
   "options": ["Cancelling the coroutine of the poll thread", "`consumer.close()` from the collector thread", "`consumer.wakeup()` in `awaitClose`", "Nothing: the flow waits for the end of the poll"],
   "answer": 2,
   "why": "`wakeup()` is the one consumer method that another thread can call. The waiting `poll` throws `WakeupException`, and the poll thread closes the consumer. On the test Mac, the flow ended in about half a second."}
 ],
 "terms": [
  {"term": "Share group", "plain": "A group of readers that each read each partition, with the broker giving out records one by one."},
  {"term": "Acquisition lock", "plain": "The hold that one member has on a record that it got. It runs out after 30 seconds by default."},
  {"term": "Delivery count", "plain": "How many times a record went to a member. At the limit, 5 by default, the record is archived."},
  {"term": "Acknowledgement type", "plain": "The answer of a member for a record: ACCEPT, RELEASE, REJECT or RENEW."},
  {"term": "Share-partition start offset", "plain": "The first offset of a partition that a share group did not finish."},
  {"term": "Consumer lag", "plain": "For each partition, the log end offset minus the committed offset of the group."},
  {"term": "Tiered storage", "plain": "Closed segments kept in object storage, and only the newest ones on the disks of the brokers."},
  {"term": "wakeup()", "plain": "The one consumer method that another thread can call. It makes a waiting `poll` throw `WakeupException`."}
 ],
 "explain_back": {
  "prompt": "The texting program cannot keep up on sale days, and a colleague wants to go from 6 to 60 partitions. Explain the other option, how it works, and when it is the wrong choice.",
  "answer": "A consumer group cannot use more members than partitions, so the colleague wants 60. A share group removes that limit: each member reads each partition, and the broker gives each record to one member under a lock. The member answers ACCEPT when the text went out, RELEASE on a timeout, and REJECT for a bad number. A frozen member's locks run out and other members get the records. A record that fails five times is archived, and copied to a `dlq.` topic if the group names one. So we can run 60 copies on 6 partitions and go back down after the sale. The price is order: two records of one account can be handled at the same time. Texts do not care, but a ledger does, so it stays on a consumer group."
 },
 "deeper": {
  "minutes": 10,
  "body": "kafka-clients 4.4.0 gave `share.acquire.mode` the default `batch_optimized`, in which the broker acquires whole record batches. The `lock` demo sets `record_limit` with `max.poll.records` 2, so c1 took exactly two records.\n\nThe test broker listed `group.share.min.record.lock.duration.ms` 15000 and `group.share.max.record.lock.duration.ms` 60000, `group.share.min.delivery.count.limit` 2 and `group.share.max.delivery.count.limit` 10. The in-flight cap, `group.share.partition.max.record.locks`, was 2000, with a maximum of 4000.\n\n**Where the state lives.** The share coordinator keeps the state of each share-partition in an internal topic. On the test broker, it had 50 partitions and a replication factor of 1, because the lab has one broker. `share.auto.offset.reset` was `latest` for a new group, so a new group skips what is already in the topic. The demos set `earliest` before the first member joins.\n\n**Tiered storage.** The Kafka 4.4 documentation describes `LocalTieredStorage`, a test plugin that keeps the remote segments in a local folder. It is not for production. Source: the tiered storage page."
 },
 "sources": [
  {"title": "KIP-932: Queues for Kafka", "url": KIP932},
  {"title": "KafkaShareConsumer (Kafka 4.4 javadoc)", "url": SHARE},
  {"title": "RabbitMQ quorum queues", "url": RABBIT},
  {"title": "Kafka 4.4: tiered storage", "url": TIERED}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg11_stage.py)
from msg11_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-11.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
