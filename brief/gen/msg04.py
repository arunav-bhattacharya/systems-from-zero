"""Lesson msg-04, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg04.py

The running example: the topic `payments` (3 partitions, replication factor 3) on the three-node cluster of
labs/env/kafka-cluster.yml (Kafka 4.4.0, KRaft combined mode). The key `acct-17` goes to partition 2. Each number and
each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs
are listed in brief/retrofit/msg-04.md. The msg track is a pairs track (Java and Kotlin).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, figure

lab = "labs/kafka/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :kafka:demo -Pmain={main}"
K = "https://kafka.apache.org/44/"
DESIGN = K + "design/design/"
BROKER_CFG = K + "configuration/broker-configs/"
PRODUCER_CFG = K + "configuration/producer-configs/"
KIP966 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-966%3A+Eligible+Leader+Replicas"
CL = "docker compose -f env/kafka-cluster.yml"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


def demo_pair(name):
    j = f"{lab}/demo/java/sfz/msg/l04/demo/{name}.java"
    k = f"{lab}/demo/kotlin/sfz/msg/l04/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j, "run": demo(f"sfz.msg.l04.demo.{name}"),
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": demo(f"sfz.msg.l04.demo.{name}Kt")}}


# ------------------------------------------------------------------ part 1 (the video "kafka-isr" sits here)
S0 = """Give each partition three replicas on three brokers. One replica, the leader, takes each write and gives out the offsets. The two followers copy its log in the same order.

The lesson on segments put each partition on the disk of one broker. If that disk dies, nobody can write to `payments-2` or read it. If the disk is gone for good, the payments are gone too.

So Kafka keeps copies, once for each partition. Each copy is a replica, and the number of copies is the replication factor of the topic. The lesson on one leader built this design for databases:

1. Producers send each record to the leader of the partition. Only the leader gives out offsets, so offset 7 is the same payment on each broker.
2. Each follower sends fetch requests to the leader: "give me the records after my last one". It appends them at the same offsets.
3. Each replica has a log end offset (LEO): the offset that its next record gets.

On the test Mac, the box made `payments` with 3 partitions and replication factor 3 on the three-node cluster. Each broker led one partition and followed the other two. Broker 2 led partition 0, broker 3 partition 1, and broker 1 partition 2. The first broker in `Replicas` is the preferred leader. All three replicas were in each `Isr`. Kafka picks the layout when it makes the topic, so your leaders can differ.

The topic also got `min.insync.replicas=2`. Part 4 shows what that floor does. Note one default too: on the test Mac, `default.replication.factor` was 1. A topic that a program makes with no replication factor gets one copy.

Next action: start the cluster, run the box, and find the leader of each partition."""


def layout_wide():
    s = Svg(700, 176, "Three brokers. Broker 1 holds partition 2 as leader and partitions 0 and 1 as follower. Broker 2 leads "
                      "partition 0 and follows 1 and 2. Broker 3 leads partition 1 and follows 0 and 2.")
    leads = {1: 2, 2: 0, 3: 1}
    for b in (1, 2, 3):
        x = 26 + (b - 1) * 226
        s.rect(x, 8, 196, 160, "card ghost")
        s.text(x + 98, 30, f"broker {b}", "lbl")
        for p in range(3):
            lead = leads[b] == p
            hue = "acc" if (b, p) == (1, 2) else ("lilac" if lead else "stone")
            s.card(x + 14, 42 + p * 40, 168, 32, f"p{p}: " + ("leader" if lead else "follower"), hue)
    return s.svg()


def layout_phone():
    s = Svg(340, 300, "Broker 1 leads partition 2, broker 2 leads partition 0, broker 3 leads partition 1. Each broker follows the other two.")
    leads = {1: 2, 2: 0, 3: 1}
    for b in (1, 2, 3):
        y = 6 + (b - 1) * 98
        s.text(10, y + 14, f"broker {b}", "lbl", "start")
        for p in range(3):
            lead = leads[b] == p
            hue = "acc" if (b, p) == (1, 2) else ("lilac" if lead else "stone")
            s.card(10 + p * 110, y + 24, 102, 54, f"p{p}", hue, sub="leader" if lead else "follower")
    return s.svg()


FIG0 = figure(
    "Each broker leads one partition and follows two",
    "The topic `payments` on three brokers. A card is one replica of one partition.",
    layout_wide(), layout_phone(),
    "`kafka-topics.sh --describe` on the test Mac, Kafka 4.4.0. Partition 2 holds the key `acct-17` of part 4.")

TRY0 = sh("from the labs folder", f"""
{CL} up -d --wait
{CL} exec kafka-1 bash -c '
  cd /opt/kafka/bin
  ./kafka-topics.sh --bootstrap-server kafka-1:19092 --create --topic payments \\
    --partitions 3 --replication-factor 3 --config min.insync.replicas=2
  ./kafka-topics.sh --bootstrap-server kafka-1:19092 --describe --topic payments'
""")

# ------------------------------------------------------------------ part 2
S1 = """A record is committed when each replica in the in-sync set (ISR) has it. The high watermark (HW) is the smallest LEO in the ISR, and consumers read only below it.

When can the leader tell a producer that a payment is safe? If it answers at once, its disk can die right after the answer, and the payment is lost. If it waits for each follower, one slow follower holds up each write. Kafka waits for the ISR: the replicas that keep up with the leader. A follower that falls behind leaves the ISR, as part 5 shows.

The design docs of Kafka 4.4 give the rule: "Only committed messages are ever given out to the consumer." The leader tracks it with the high watermark:

- HW = the smallest LEO of the replicas in the ISR.
- Each record below the HW is on each in-sync replica: it is committed.
- A consumer reads only up to the HW. So it never sees a record that a leader failover can remove.

A paper trace. Each replica holds offsets 0 to 4, so each LEO is 5. A producer sends three payments with `acks=all`. The leader appends them at 5, 6 and 7, and its LEO is 8.

Broker 2 fetches them, and its LEO is 8. Broker 3 is slow and stays at 5. The HW is 5, the smallest LEO in the ISR. Consumers cannot see 5, 6 and 7 yet, and the producer waits.

Then broker 3 fetches, and its LEO is 8. The HW moves to 8, and the leader answers the producer.

The producer sets the wait with `acks`. The Kafka 4.4 producer docs give the default `all`: the leader waits for the full ISR. With `acks=1`, the leader answers when the record is in its own log. Part 5 measures how the HW stops while a follower is gone.

Next action: do the paper trace again with broker 2 at LEO 7 and broker 3 at LEO 9, and write the HW."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: the producer sends offsets 5 to 7 with acks all to the leader, whose LEO is 8. "
        "Follower broker 2 fetches them and reaches LEO 8. Follower broker 3 is still at 5, so the high watermark stays 5. "
        "Broker 3 fetches, reaches 8, the high watermark moves to 8, and the leader answers the producer.",
        [("Producer", "sky"), (("Leader, broker 1", "Leader"), "lilac"), (("Followers 2 and 3", "Followers"), "lilac")],
        [("call", 0, 1, ("send 3 payments, acks=all", "send, acks=all")),
         ("note", 1, ("LEO 8: offsets 5 to 7", "LEO 8"), "lilac"),
         ("reply", 1, 2, ("broker 2 fetches 5 to 7", "2 fetches 5-7")),
         ("note", 1, ("broker 3 at 5, so HW = 5", "HW = 5"), "stone"),
         ("reply", 1, 2, ("broker 3 fetches 5 to 7", "3 fetches 5-7")),
         ("note", 1, ("each LEO 8, so HW = 8", "HW = 8"), "acc"),
         ("reply", 1, 0, ("ack: offsets 5 to 7 safe", "ack"))], wide=wide)


FIG1 = figure(
    "The producer waits for the HW to pass its batch",
    "The messages of one `acks=all` write, from the top to the bottom. HW is the smallest LEO in the ISR.",
    fig1(True), fig1(False),
    "A paper trace of the rule in the Kafka 4.4 design docs. Part 5 measures the HW on the cluster.")

# ------------------------------------------------------------------ part 3
S2 = """The controllers decide who leads each partition. They keep the metadata of the cluster in a log of their own and agree on it with Raft. In Kafka this is called KRaft.

Say the broker that leads `payments-2` dies. If each follower decides for itself, two followers can both say "I am the leader" after a short network fault. Each gives offset 500 to a different payment. That is split brain: one log with two histories. So one part of the cluster decides, and each broker follows that decision.

The lesson on consensus built Raft: a few nodes agree on a log of changes by majority vote. In KRaft, some nodes are controllers. They keep the metadata: the live brokers, the topics, the leader of each partition and its ISR. Each change is a record in the internal topic `__cluster_metadata`. One controller is active, the Raft leader, and the voters copy its records. A change counts when a majority has it, so three voters survive one failure.

In the lab cluster, each node is a broker and a controller voter. On the test Mac, the box asked for the quorum status: `LeaderId` 2, `LeaderEpoch` 1. After a stop of node 2, node 3 was the active controller with epoch 3. An election round with no winner also uses up an epoch. After the restart, all three voters had the same `LogEndOffset`, 120, and `Lag` 0.

How fast is the failover? Three times, the test sent a kill to the active controller. A new active controller was in place 1.4 to 1.6, 2.6 to 2.9, and 1.8 to 2.0 seconds later, from the broker logs.

When a broker dies, the active controller picks a new leader for each partition that it led, from the ISR only. The Kafka 4.4 design docs call the other choice, an out-of-sync replica as leader, an unclean election. On the test Mac, `unclean.leader.election.enable` was `false`. With no ISR member left, the partition stops instead of losing committed records.

Next action: run the box, and write the `LeaderId` before and after the stop."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: node 2 is the active controller at epoch 1 and then dies. Node 3 gets no records for "
        "its fetch timeout and asks node 1 for its vote at a new epoch. Node 1 votes yes. Node 3 is the active controller "
        "and sends the metadata records, and node 1 copies them.",
        [(("Node 2, active", "Node 2"), "lilac"), (("Node 3, voter", "Node 3"), "lilac"), (("Node 1, voter", "Node 1"), "lilac")],
        [("note", 0, ("active controller, epoch 1", "active, epoch 1"), "lilac"),
         ("note", 0, ("killed", "killed"), "stone"),
         ("note", 1, ("no records for 2 s", "no records 2 s"), "stone"),
         ("call", 1, 2, ("vote for me, new epoch?", "vote for me?")),
         ("reply", 2, 1, "yes"),
         ("note", 1, ("active controller, 1.4 to 2.9 s", "active, 1.4-2.9 s"), "acc"),
         ("call", 1, 2, ("metadata: new partition leaders", "new leaders"))], wide=wide)


FIG2 = figure(
    "A voter takes over the metadata log in seconds",
    "The messages of one controller failover, from the top to the bottom.",
    fig2(True), fig2(False),
    "Three kills on the test Mac. The times are from the broker logs; the fetch timeout is `fetchTimeoutMs=2000` in the same logs.")

TRY2 = sh("from the labs folder", f"""
# who leads the metadata quorum?
{CL} exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh \\
  --bootstrap-server kafka-1:19092 describe --status

# stop the node with that LeaderId (2 in the run below), then ask a node that is still up
{CL} stop kafka-2
{CL} exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh \\
  --bootstrap-server kafka-1:19092 describe --status

# bring it back and look at each voter
{CL} start kafka-2
sleep 8
{CL} exec kafka-1 /opt/kafka/bin/kafka-metadata-quorum.sh \\
  --bootstrap-server kafka-1:19092 describe --replication
""")

# ------------------------------------------------------------------ part 4
S3 = """Set `min.insync.replicas=2` on a topic with three replicas. Then an `acks=all` write lands on at least two brokers, or the producer gets no success.

`acks=all` waits for each replica in the ISR, not for each replica of the partition. The design docs say it: the acknowledgement comes when "all the current in-sync replicas" have the record. If the ISR shrinks to the leader alone, one copy satisfies `acks=all`. The producer hears "safe", and the loss of that one broker loses the payment.

`min.insync.replicas` is the floor: the smallest ISR with which the leader accepts an `acks=all` write. On the test Mac, the broker default was 1, which promises nothing more. The part 1 box set the floor on the topic. A program can do the same with the admin client:

```java
NewTopic payments = new NewTopic("payments", 3, (short) 3)          // 3 partitions, 3 replicas
        .configs(Map.of("min.insync.replicas", "2"));               // acks=all needs 2 in sync
admin.createTopics(List.of(payments)).all().get();
```

```kotlin
val payments = NewTopic("payments", 3, 3.toShort())                 // 3 partitions, 3 replicas
    .configs(mapOf("min.insync.replicas" to "2"))                   // acks=all needs 2 in sync
admin.createTopics(listOf(payments)).all().get()
```

On the test Mac, the demo wrote `acct-17` to partition 2 at offset 0. After a stop of node 3, each ISR was `1,2`, and partition 1 got broker 1 as its new leader. The demo still wrote, at offset 1. With the floor at 3, the leader refused each try with `NOT_ENOUGH_REPLICAS`: 13 tries in 10 seconds. Then the send failed with `TimeoutException`. The same send with `acks=1` wrote offset 2: the floor applies only to `acks=all`.

`NOT_ENOUGH_REPLICAS` is retriable, so the producer tries again until `delivery.timeout.ms` ends. The demo sets 10 seconds; the producer docs give the default 120000, two minutes. So when you see timeouts, look for `NOT_ENOUGH_REPLICAS` in the warnings.

Next action: run the demo with three nodes, with two nodes, and with the floor at 3."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: with node 3 stopped, the ISR of partition 2 is brokers 1 and 2. The floor is 3. The "
        "producer sends with acks all, and the leader answers NOT_ENOUGH_REPLICAS. The producer retries 13 times in 10 "
        "seconds and then fails with TimeoutException. A send with acks 1 gets offset 2.",
        [(("Producer, demo", "Producer"), "sky"), (("Leader, broker 1", "Leader"), "lilac"), (("Broker 3, stopped", "Broker 3"), "stone")],
        [("note", 1, ("ISR 1,2; floor 3", "ISR 1,2; floor 3"), "lilac"),
         ("note", 2, "stopped", "stone"),
         ("call", 0, 1, ("send acct-17, acks=all", "acks=all")),
         ("reply", 1, 0, "NOT_ENOUGH_REPLICAS"),
         ("note", 0, ("13 tries in 10 s, then TimeoutException", "13 tries, then timeout"), "acc"),
         ("call", 0, 1, ("send acct-17, acks=1", "acks=1")),
         ("reply", 1, 0, ("written at offset 2", "offset 2"))], wide=wide)


FIG3 = figure(
    "Below the floor: acks=all fails, acks=1 writes",
    "The messages of two sends to partition 2 with node 3 stopped and `min.insync.replicas=3`, from the top to the bottom.",
    fig3(True), fig3(False),
    "`AcksDemo` on the test Mac, Kafka 4.4.0. The tries are the `NOT_ENOUGH_REPLICAS` warnings of one run.")

# ------------------------------------------------------------------ part 5
S4 = """A follower whose broker dies stays in the ISR until the controller fences the broker. Until then, the HW does not move, and `acks=all` producers wait.

A follower leaves the ISR in one of two ways. The design docs give both:

1. Its broker stops its heartbeats to the controller. After `broker.session.timeout.ms`, the controller fences the broker and removes it from each ISR. On the test Mac, the timeout was 9000 ms, with a heartbeat each 2000 ms.
2. Its broker is alive, but the follower falls behind. The leader removes it after `replica.lag.time.max.ms`, 30000 ms on the test Mac. Not measured: the lab has no way to slow one follower.

On the test Mac, the box sent a kill to node 3 and wrote three payments with `acks=1` to partition 2. Then it read the latest offset, which is the HW for a normal consumer, and the ISR, about each 2 seconds:

| Time after the kill | Latest offset of partition 2 | ISR |
|---|---|---|
| 3 to 10 s | 14 | 1,2,3 |
| 11 s and later | 17 | 1,2 |

The leader had the three records at once. But broker 3 stayed in the ISR at its old LEO, so the HW stayed at 14, and a consumer saw nothing new. When the controller fenced broker 3, the ISR shrank, and the HW jumped to 17. In three runs, the change came between 9 and 12 seconds after the kill.

That gap matters for `acks=all`: the same write waits about 9 seconds for an answer. A shorter session timeout fences faster, but a long garbage-collection pause can then fence a live broker. When broker 3 is back and fetches to the HW, it joins the ISR again.

Next action: run the box, and write the time at which the latest offset changes."""


def fig4(wide):
    return flow(
        "Four stages on a time line: at 0 seconds, node 3 is killed. From 0 to 9 seconds, the leader has offsets 14 to 16 "
        "but the ISR is 1, 2 and 3, so the high watermark stays 14. At about 9 seconds, the controller fences broker 3. Then "
        "the ISR is 1 and 2, and the high watermark is 17.",
        [(("0 s: kill", "0 s: node 3 killed"), ("3 records in", "3 records written, acks=1"), "stone"),
         (("0 to 9 s", "0 to 9 s"), ("ISR 1,2,3; HW 14", "ISR 1,2,3: HW stays 14"), "lilac"),
         (("about 9 s", "about 9 s"), ("3 is fenced", "the controller fences broker 3"), "lilac"),
         (("9 to 12 s", "9 to 12 s"), ("ISR 1,2; HW 17", "ISR 1,2: HW jumps to 17"), "acc")], wide=wide)


FIG4 = figure(
    "The HW waits about 9 s for a dead follower",
    "The latest offset of partition 2 and its ISR after a kill of node 3, from left to right.",
    fig4(True), fig4(False),
    "Three runs of the box on the test Mac; `broker.session.timeout.ms` was 9000.")

HW_SCRIPT = r"""cd /opt/kafka/bin; B=kafka-1:19092
printf "acct-17:auth 1\nacct-17:auth 2\nacct-17:auth 3\n" | ./kafka-console-producer.sh --bootstrap-server $B \
  --topic payments --reader-property parse.key=true --reader-property key.separator=: --command-property acks=1
echo "written $(date -u +%T)"
for i in $(seq 1 9); do
  o=$(./kafka-get-offsets.sh --bootstrap-server $B --topic payments --partitions 2 2>/dev/null)
  s=$(./kafka-topics.sh --bootstrap-server $B --describe --topic payments 2>/dev/null | grep -o "Partition: 2.*Isr: [0-9,]*" | grep -o "Isr: [0-9,]*")
  echo "$(date -u +%T) $o $s"
done"""

TRY4 = sh("from the labs folder", f"""
echo "kill $(date -u +%T)"
{CL} kill kafka-3
{CL} exec kafka-1 bash -c '{HW_SCRIPT}'
{CL} start kafka-3
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-04",
 "format": 2,
 "title": "The cluster: KRaft, replicas and the ISR",
 "minutes": 60,
 "goal": "By the end, you can say how a cluster keeps three copies of each partition, and who picks a new leader. You can find the high watermark from the LEOs of the ISR, and set the floor that makes `acks=all` safe.",
 "before": [
  {"id": "repl-01", "idea": "One leader takes the writes, and the followers copy its log in the same order."},
  {"id": "cons-04", "idea": "Raft: a change counts when a majority of the voters has it, and a voter with no news starts an election."}
 ],
 "warmup": {
  "q": "A partition has three replicas, and two of them are in the ISR. A producer writes with `acks=all`. How many copies does the write wait for?",
  "options": ["Three, because `all` means each replica", "Two: each replica that is in the ISR", "One: the leader", "A majority of the cluster"],
  "answer": 1,
  "why": "`acks=all` waits for the replicas that are in the ISR now. On the test Mac, with node 3 stopped, each ISR was `1,2`, and an `acks=all` write still succeeded on two copies. If the ISR shrinks to the leader alone, `acks=all` waits for one copy: part 4 shows the floor that stops that."
 },
 "sections": [
  {"h": "Three copies, one leader", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4 design: replication", "url": DESIGN, "kind": "read"}],
   "try": {"title": "Start a three-node cluster", "minutes": 5,
    "steps": ["From the `labs` folder, run the box. The cluster needs about 2 GB of memory.",
              "Find the leader of each partition, and check that each `Isr` lists three brokers.",
              "Keep the cluster up for the next parts."],
    "code": TRY0,
    "expect": "```text\nCreated topic payments.\nTopic: payments\tTopicId: ZUVpn4w9Say4LRPcEiFVLw\tPartitionCount: 3\tReplicationFactor: 3\tConfigs: min.insync.replicas=2\n\tTopic: payments\tPartition: 0\tLeader: 2\tReplicas: 2,3,1\tIsr: 2,3,1\tElr: \tLastKnownElr: \n\tTopic: payments\tPartition: 1\tLeader: 3\tReplicas: 3,1,2\tIsr: 3,1,2\tElr: \tLastKnownElr: \n\tTopic: payments\tPartition: 2\tLeader: 1\tReplicas: 1,2,3\tIsr: 1,2,3\tElr: \tLastKnownElr: \n```\n\nYour leaders and your `TopicId` can differ. `Elr` and `LastKnownElr` are empty: Go deeper says what they list."}},
  {"h": "The high watermark marks committed", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4 producer configs: acks", "url": PRODUCER_CFG, "kind": "docs"}]},
  {"h": "Controllers pick the leader: KRaft", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4 design: unclean leader election", "url": DESIGN, "kind": "read"}],
   "try": {"title": "Stop the active controller", "minutes": 4,
    "steps": ["Run the first command, and note the `LeaderId`.",
              "If your `LeaderId` is not 2, change `kafka-2` in the stop and start lines to that node. Then run the rest.",
              "Compare `LeaderId` and `LeaderEpoch` before and after."],
    "code": TRY2,
    "expect": "Before (trimmed):\n\n```text\nClusterId:              rCAfKEuEQVibTDqU5ooeSA\nLeaderId:               2\nLeaderEpoch:            1\nHighWatermark:          66\n...\nCurrentVoters:          [{\"id\": 1, ...}, {\"id\": 2, ...}, {\"id\": 3, ...}]\n```\n\nAfter the stop of node 2, the tool prints a WARN that `kafka-2` is not found, then:\n\n```text\nLeaderId:               3\nLeaderEpoch:            3\nHighWatermark:          94\n```\n\nAfter the restart:\n\n```text\nNodeId\tDirectoryId           \tLogEndOffset\tLag\tLastFetchTimestamp\tLastCaughtUpTimestamp\tStatus  \n3     \tAAAAAAAAAAAAAAAAAAAAAA\t120         \t0  \t1797788269238     \t1797788269238        \tLeader  \n1     \tAAAAAAAAAAAAAAAAAAAAAA\t120         \t0  \t1797788268911     \t1797788268911        \tFollower\n2     \tAAAAAAAAAAAAAAAAAAAAAA\t120         \t0  \t1797788268912     \t1797788268912        \tFollower\n```\n\n`HighWatermark` here is the HW of the metadata log. Which node wins, and the offsets, can differ for you."}},
  {"h": "acks=all needs a floor", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 design: replication and min.insync.replicas", "url": DESIGN, "kind": "read"}],
   "try": {"title": "Lose a broker, then raise the floor", "minutes": 6,
    "steps": ["Run the demo with all three nodes up, from the `labs` folder.",
              f"Stop node 3: `{CL} stop kafka-3`. Describe the topic again (the second command of the part 1 box) and run the demo. Which partitions got a new leader?",
              f"Raise the floor: `{CL} exec kafka-1 /opt/kafka/bin/kafka-configs.sh --bootstrap-server kafka-1:19092 --alter --entity-type topics --entity-name payments --add-config min.insync.replicas=3`. Predict the result, then run the demo. Run it again with `-Pargs=1` for `acks=1`.",
              f"Start node 3: `{CL} start kafka-3`. Wait some seconds, describe the topic, and run the demo.",
              "Set the floor back to 2: the command of step 3 with `min.insync.replicas=2`. Part 5 needs it."],
    "code": demo_pair("AcksDemo"),
    "expect": "With three nodes up: `acks=all: written to partition 2 at offset 0`. After the stop of node 3:\n\n```text\n\tTopic: payments\tPartition: 0\tLeader: 2\tReplicas: 2,3,1\tIsr: 1,2\t...\n\tTopic: payments\tPartition: 1\tLeader: 1\tReplicas: 3,1,2\tIsr: 1,2\t...\n\tTopic: payments\tPartition: 2\tLeader: 1\tReplicas: 1,2,3\tIsr: 1,2\t...\n```\n\nThe demo writes `acks=all: written to partition 2 at offset 1`. With `min.insync.replicas=3` (trimmed):\n\n```text\nWARN ... Got error produce response with correlation id 5 on topic-partition payments-2, retrying (2147483646 attempts left). Error: NOT_ENOUGH_REPLICAS\n... 12 more of these in 10 seconds ...\nacks=all: refused with TimeoutException\n  Expiring 1 record(s) for payments-2:10003 ms has passed since batch creation. ...\n```\n\nWith `-Pargs=1`: `acks=1: written to partition 2 at offset 2`. After node 3 starts, each ISR is `1,2,3` again, and the demo writes offset 3. The Kotlin twin wrote offset 4. While node 3 is down, the demo also warns that it cannot reach its address: it is still in the list of brokers to try."}},
  {"h": "A dead follower holds the HW", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4 design: how a replica leaves the ISR", "url": DESIGN, "kind": "read"}],
   "try": {"title": "Watch the HW wait for a fence", "minutes": 4,
    "steps": ["Check that the floor of `payments` is 2 again (step 5 of the part 4 box).",
              "Run the box. It kills node 3, writes three payments with `acks=1`, and reads the latest offset and the ISR nine times.",
              f"Write the time at which the offset changes. Then stop the cluster: `{CL} down -v`."],
    "code": TRY4,
    "expect": "```text\nkill 17:45:46\nwritten 17:45:47\n17:45:49 payments:2:14 Isr: 1,2,3\n17:45:51 payments:2:14 Isr: 1,2,3\n17:45:53 payments:2:14 Isr: 1,2,3\n17:45:56 payments:2:14 Isr: 1,2,3\n17:45:57 payments:2:17 Isr: 1,2\n17:46:00 payments:2:17 Isr: 1,2\n...\n```\n\nYour offsets start where your partition ends: the HW jumps by 3. On the test Mac, the jump came 9 to 12 seconds after the kill, in three runs."}}
 ],
 "analogy": "Picture the café notebook of the lesson on one leader, copied at two branches. Only the head clerk writes in it and numbers each line, and each branch copies her lines in order. The branches that keep up are the ISR. A line counts when each branch that keeps up has it: that is the high watermark. A branch that stops answering the phone for 9 seconds is off the list.\n\nWhen the head clerk falls ill, the managers pick a new head clerk, and only from the branches on the list. The managers agree by majority, as the branches of the lesson on Raft do. The picture breaks at the floor: a café with no floor takes a sale on the word of the head clerk alone.",
 "in_your_world": "Check three settings on the topics that hold money: replication factor 3, `min.insync.replicas=2`, and producers with `acks=all`. On the test Mac, the broker defaults were 1 for both `default.replication.factor` and `min.insync.replicas`. So a topic that a program makes with no settings has one copy. When `acks=all` producers time out, look for `NOT_ENOUGH_REPLICAS` and for a broker that is down.",
 "mistake": "The usual mistake is to think that `acks=all` means each replica. It means each replica in the ISR now, and the ISR can shrink to the leader alone. Then one copy is enough for \"safe\". Set `min.insync.replicas=2` with replication factor 3, so that a success is always on two brokers.",
 "compare": {
  "title": "Make a safe topic in Java and Kotlin",
  "java": {"title": "Java", "src": "NewTopic payments = new NewTopic(\"payments\", 3, (short) 3)\n        .configs(Map.of(\"min.insync.replicas\", \"2\"));\nadmin.createTopics(List.of(payments)).all().get();"},
  "kotlin": {"title": "Kotlin", "src": "val payments = NewTopic(\"payments\", 3, 3.toShort())\n    .configs(mapOf(\"min.insync.replicas\" to \"2\"))\nadmin.createTopics(listOf(payments)).all().get()"},
  "note": "Both call the same admin client. The replication factor is a `short`: Java casts the literal, and Kotlin calls `toShort()`. Java builds the config with `Map.of`, Kotlin with `mapOf` and `to`. The topic is the same: 3 partitions, 3 replicas, and a floor of 2."
 },
 "worked": {
  "title": "Find the HW and what consumers read",
  "steps": [
   {"say": "The leader of `payments-2` has LEO 9. Broker 2 is at 7, broker 3 at 9, and both are in the ISR.", "lang": "text",
    "code": "leader (broker 1)  LEO 9\nbroker 2           LEO 7   in ISR\nbroker 3           LEO 9   in ISR"},
   {"say": "The HW is the smallest LEO in the ISR: 7. Consumers read offsets 0 to 6. Broker 2 holds the others back.", "lang": "text",
    "code": "HW = min(9, 7, 9) = 7\nconsumers read 0..6; offsets 7 and 8 wait"},
   {"say": "Broker 2 dies. Until the controller fences it, about 9 seconds on the test Mac, it stays in the ISR, and the HW stays 7.", "lang": "text",
    "code": "0 to 9 s:   ISR 1,2,3   HW 7"},
   {"say": "After the fence, the ISR is 1 and 3. The HW is the smallest LEO of the two: 9. The ISR has 2 members, so a floor of 2 still accepts `acks=all` writes.", "lang": "text",
    "code": "after the fence:   ISR 1,3   HW = min(9, 9) = 9\nmin.insync.replicas=2 -> acks=all still accepted"}
  ]
 },
 "lab": {
  "title": "Model the ISR and the high watermark",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/java/sfz/msg/l04/ReplicatedPartition.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l04.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, 12 of 13 failed; the one that passed checks the constructor that you get.",
   "In `ReplicatedPartition.java`, write `advanceHighWatermark` first: the smallest LEO in the ISR, never lower than the current HW.",
   "Write `append`: refuse `Acks.ALL` with `NotEnoughReplicasException` when the ISR is smaller than `minInsyncReplicas`. Otherwise move the LEO of the leader, advance the HW, and return the last offset.",
   "Write `fetch`: set the LEO of the follower, and note the time if it reached the LEO of the leader. Let it join the ISR again when its LEO is at the HW or past it.",
   "Write `shrinkIsr`: remove followers that are behind and did not catch up for more than `replicaLagTimeMaxMs`. Then advance the HW. Run the tests until all 13 pass."
  ],
  "hints": [
   "`isr.stream().mapToLong(logEndOffset::get).min().orElseThrow()` is the smallest LEO in the ISR. Wrap it in `Math.max(highWatermark, ...)` so that the HW never moves back.",
   "In `shrinkIsr`, keep the leader out of `isr.removeIf(...)`. Also keep a follower whose LEO equals the LEO of the leader: on a quiet partition, it has nothing new to fetch.",
   "`NotEnoughReplicasException` is the real class of `kafka-clients`, in `org.apache.kafka.common.errors`. Its constructor takes a message."
  ],
  "done_when": "All 13 tests in `ReplicatedPartitionTest` pass."
 },
 "drill": {
  "title": "Find the HW",
  "minutes": 4,
  "prompt": "Close the lesson. A partition has three replicas. Leader LEO 12, broker 2 at 12, broker 3 at 8, all in the ISR, floor 2. Write the HW and what consumers read. Then broker 3 is fenced: write the new ISR, the new HW, and whether an `acks=all` write succeeds. Then broker 2 is fenced too.",
  "answer": {"lang": "text", "src": "all in ISR:          HW = min(12, 12, 8) = 8, consumers read 0..7\nbroker 3 fenced:     ISR 1,2   HW = 12   acks=all accepted (2 >= floor 2)\nbroker 2 fenced too: ISR 1     HW = 12   acks=all refused: NOT_ENOUGH_REPLICAS\n                     acks=1 still accepted"}
 },
 "recap": [
  "Each partition has replicas on several brokers: the leader gives out offsets, and the followers fetch its log.",
  "The HW is the smallest LEO in the ISR, and consumers read only the committed records below it.",
  "KRaft controllers agree on the metadata by majority, and they pick a new leader only from the ISR.",
  "`acks=all` waits for the ISR, and `min.insync.replicas` sets how small the ISR can be.",
  "A dead follower holds the HW until the controller fences its broker, about 9 seconds by default."
 ],
 "quiz": [
  {"q": "The leader has LEO 20, broker 2 has 18, broker 3 has 15, and all are in the ISR. What is the last offset that a consumer can read?",
   "options": ["19", "17", "14", "15"],
   "answer": 2,
   "why": "The HW is the smallest LEO in the ISR, 15. Consumers read below it, so offsets 0 to 14."},
  {"q": "With node 3 stopped and `min.insync.replicas=3`, what did the `acks=1` send of the demo do on the test Mac?",
   "options": ["It failed with NOT_ENOUGH_REPLICAS", "It wrote at offset 2", "It waited for node 3", "It timed out after 2 minutes"],
   "answer": 1,
   "why": "The floor applies only to `acks=all`. The `acks=1` send wrote at offset 2, while the `acks=all` send failed with `TimeoutException` after 13 refusals."},
  {"q": "A team kills the broker of a follower. For how long, on the test Mac defaults, does the HW of its partitions stay where it was?",
   "options": ["0 s: the leader removes it at once", "About 9 s, until the controller fences the broker", "30 s, `replica.lag.time.max.ms`", "Until the broker comes back"],
   "answer": 1,
   "why": "A dead broker stops its heartbeats, and the controller fences it after `broker.session.timeout.ms`, 9000 ms. In three runs, the HW jumped 9 to 12 seconds after the kill. `replica.lag.time.max.ms` is for a live follower that falls behind."},
  {"q": "Why does the lab cluster have three controller voters and not two?",
   "options": ["Two voters cannot hold a log", "A change needs a majority, and two voters stop if one fails",
               "Kafka needs one controller for each partition", "Three is faster than two"],
   "answer": 1,
   "why": "A majority of two is two, so one failure stops the metadata log. A majority of three is two, so one voter can fail. On the test Mac, the stop of node 2 left two voters, and node 3 took over.",
   "from": "cons-04"},
  {"q": "The ISR of a partition is empty, and `unclean.leader.election.enable` is `false`, the default on the test Mac. What occurs?",
   "options": ["An out-of-sync replica leads, and committed records can be lost", "The partition stops until an ISR member comes back",
               "The controller makes a new empty replica", "Consumers read from any follower"],
   "answer": 1,
   "why": "The controller picks a leader only from the ISR. With none left and unclean elections off, the partition takes no writes. The Kafka 4.4 design docs give this as the default since 0.11.0.0. Not measured in this lesson."}
 ],
 "terms": [
  {"term": "Replica", "plain": "One copy of a partition on one broker."},
  {"term": "Leader", "plain": "The replica that takes each write and gives out the offsets."},
  {"term": "LEO", "plain": "Log end offset: the offset that the next record of a replica gets."},
  {"term": "ISR", "plain": "In-sync replicas: the replicas that keep up with the leader."},
  {"term": "High watermark", "plain": "The smallest LEO in the ISR. Records below it are committed, and consumers read only those."},
  {"term": "min.insync.replicas", "plain": "The smallest ISR with which the leader accepts an `acks=all` write."},
  {"term": "KRaft", "plain": "The Raft log of the controllers, which holds the metadata of the cluster."},
  {"term": "Unclean election", "plain": "An out-of-sync replica as the leader. It can lose committed records, and it is off by default."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"We use `acks=all`, so each payment is on three brokers.\" Explain why that can be wrong, and what to set.",
  "answer": "`acks=all` waits for the replicas in the ISR now, not for each replica. If two followers leave the ISR, the leader alone satisfies `acks=all`, and one dead disk loses the payment. Set `min.insync.replicas=2` with replication factor 3. Then the leader refuses `acks=all` writes with `NOT_ENOUGH_REPLICAS` when fewer than two replicas are in sync, so each success is on at least two brokers."
 },
 "deeper": {
  "minutes": 10,
  "body": "KIP-966 adds eligible leader replicas (ELR). An ELR is a replica that left the ISR but still holds the records up to the HW, so the controller can elect it cleanly. The KIP also says that the HW moves only while the ISR is at least `min.insync.replicas`. The KIP page says accepted and names no release. On the test Mac, `kafka-features.sh describe` listed `eligible.leader.replicas.version` at level 1. The ELR path itself is not run in this lesson.\n\nOne result follows from the KIP rule: with the floor at 3 and a follower gone, the HW stops, also for `acks=1` writes. That is why the part 4 box sets the floor back to 2 before part 5. Not measured."
 },
 "sources": [
  {"title": "Apache Kafka 4.4: design, replication", "url": DESIGN},
  {"title": "Apache Kafka 4.4: producer configs", "url": PRODUCER_CFG},
  {"title": "KIP-966: Eligible Leader Replicas", "url": KIP966}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg04_stage.py)
from msg04_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-04.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
