"""Lesson msg-08, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg08.py

The running example: the ledger of the coffee-shop app, now three copies in one consumer group. The demos are in
labs/kafka/src/demo/*/sfz/msg/l08/demo. Each number and each output comes from a run on the test Mac (Apple M2 Max,
Docker engine 29.5.3, apache/kafka:4.4.0 of env/kafka.yml, kafka-clients 4.4.0) or from a source that the text names.
The runs are listed in brief/retrofit/msg-08.md. The msg track is a pairs track: each Java sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, bars, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/kafka.yml"
LAB = "labs/kafka/src"
CDOCS = "https://kafka.apache.org/44/configuration/consumer-configs/"
PROTO = "https://kafka.apache.org/44/operations/consumer-rebalance-protocol/"
JDOC = "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html"


def demo(name, args=""):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"{LAB}/demo/java/sfz/msg/l08/demo/{name}.java"
    k = f"{LAB}/demo/kotlin/sfz/msg/l08/demo/{name}.kt"
    a = f" -Pargs='{args}'" if args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l08.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l08.demo.{name}Kt{a}"}}


# ------------------------------------------------------------------ part 1
S0 = """Start more copies of the consumer with the same `group.id`. The group gives each partition to exactly one member, so each record goes to one copy, in order.

Four copies of the ledger with four different group ids each read the full topic: each payment counts four times. Four copies that take the next free record, as the workers of a RabbitMQ queue do, break two things. The records of one account are in one partition, in order, and two readers of that partition can apply a refund before its payment. Also, the committed offset is one number for each partition, and only one reader can move it.

So a group shares out partitions, not records. A member owns zero or more partitions, and a partition has one owner. A topic with 6 partitions keeps at most 6 members busy. A seventh member gets nothing and waits.

When a member joins or leaves, partitions change owner: a rebalance. `GroupDemo` writes 10 payments to each partition of `ledger-rebalance` (6 partitions). Then three consumers join one new group, one after the other. On the test Mac, with `group.protocol=consumer`, three runs gave the same moves:

1. c1 joined and got all 6 partitions.
2. c2 joined. c1 gave up 3, 4 and 5, and c2 got them 0.1 to 1.1 s later. c1 kept 0, 1 and 2 and did not stop.
3. c3 joined. c1 gave up 2, c2 gave up 5, and c3 got both.

Five partitions moved in all. Each partition that did not move stayed with its owner and kept its reads going. The lesson "Producers I: keys, partitions and ordering" gives the reason that the count of partitions is the ceiling of a group.

Next action: start Kafka and run `GroupDemo`. Before c3 joins, predict which two partitions it gets."""


def owners_fig(wide):
    W = 700 if wide else 340
    rows = [("c1 alone", ["c1"] * 6, set()), ("c2 joins", ["c1"] * 3 + ["c2"] * 3, {3, 4, 5}),
            ("c3 joins", ["c1", "c1", "c3", "c2", "c2", "c3"], {2, 5})]
    hue = {"c1": "sky", "c2": "mint", "c3": "lilac"}
    left = 96 if wide else 70
    cw, gap = ((W - left - 20) - 5 * 8) / 6, 8
    if not wide:
        gap = 4
        cw = ((W - left - 26) - 5 * gap) / 6
    rh = 46 if wide else 44
    s = Svg(W, 34 + 3 * rh + 50, "Three rows, one for each join. Six partitions in each row, coloured by owner. c1 alone owns "
            "all six. When c2 joins, partitions 3, 4 and 5 move to c2. When c3 joins, partitions 2 and 5 move to c3. The "
            "moved partitions are marked.")
    for i in range(6):
        s.text(left + i * (cw + gap) + cw / 2, 20, f"P{i}", "cap mute")
    for r, (name, own, moved) in enumerate(rows):
        y = 30 + r * rh
        s.text(left - 10, y + 23, name if wide else name.split()[0], "lbl", "end")
        for i in range(6):
            s.card(left + i * (cw + gap), y, cw, 34, own[i], "peach" if i in moved else hue[own[i]])
    s.card(W / 2 - 100, 30 + 3 * rh + 6, 200, 34, "5 partitions moved", "acc")
    return s.svg()


FIG0 = figure(
    "Each join moves a few partitions, splits none",
    "The owner of each partition of `ledger-rebalance` after each join. Orange: the partitions that moved in that step.",
    owners_fig(True), owners_fig(False),
    "Three `GroupDemo` runs on the test Mac with `group.protocol=consumer`. Each run gave these moves.")

EXPECT0 = """The second run on the test Mac (the topic held 20 records in each partition):

```text
mode consumer, group ledger-consumer-1797788283738
  0.0s  c1 joins
  0.3s  c1 assigned [0, 1, 2, 3, 4, 5], starts at [0, 0, 0, 0, 0, 0], owns [0, 1, 2, 3, 4, 5]
  0.4s  c2 joins
  1.4s  c1 revoked  [3, 4, 5], committed [20, 20, 20]
  1.6s  c2 assigned [3, 4, 5], starts at [20, 20, 20], owns [3, 4, 5]
  1.6s  c3 joins
  2.7s  c2 revoked  [5], committed [20]
  2.7s  c1 revoked  [2], committed [20]
  3.8s  c3 assigned [2, 5], starts at [20, 20], owns [2, 5]
partitions handed back: {c1=4, c2=1}, 5 in all
records processed: 120, records in the topic: 120
```

Each run writes 60 more records, so your offsets depend on your runs. In one of three runs, one more line `c2 assigned [1]` came at the end. c1 left the group first while the demo closed, and the demo prints no revoke at close."""

# ------------------------------------------------------------------ part 2 (the video "kafka-rebalance" sits here)
S1 = """Commit in `onPartitionsRevoked`. That is the last moment that a partition is yours, and the new owner starts at what you commit there.

A new owner starts at the committed offset of the group, and knows nothing else. Say c1 processed partition 3 up to offset 340 and committed 300. The new owner then processes 300 to 339 a second time.

Kafka gives the consumer one moment before a partition leaves. Pass a `ConsumerRebalanceListener` to `subscribe(topics, listener)`. The consumer calls it from inside `poll`, on the thread of your loop:

- `onPartitionsRevoked(partitions)`: these partitions leave, and they are still yours. Finish the work on them and commit how far you got. That is the handover.
- `onPartitionsAssigned(partitions)`: these partitions are new to you. The consumer starts at their committed offsets. If you keep offsets in your database, call `seek` here.
- `onPartitionsLost(partitions)`: the group gave them away already, usually because it removed this member. Do not commit. The new owner can be past your offset.

In each run of `GroupDemo`, each `revoked` line came before the matching `assigned` line, and the new owner started at the committed offset. With `nohandover`, the listener commits nothing, and the loop never commits. On the test Mac the topic held 240 records, and the group processed 440. c1 read all 240. c2 read partitions 3, 4 and 5 again from offset 0, and c3 read 2 and 5 again: 200 repeats from two joins.

A member that crashes calls no listener, so a crash still repeats records. The key check of the lesson "Consumers: the poll loop, offsets and delivery guarantees" stays. A planned rebalance with a handover repeats nothing.

Next action: run `GroupDemo` with `consumer nohandover`, and compare the last line with the first run."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: the coordinator tells c1 that partitions 3, 4 and 5 leave. c1 commits 20 for each, "
        "then the coordinator gives the three partitions to c2, which starts at 20.",
        [("c1", "sky"), (("Coordinator", "Coord."), "lilac"), ("c2", "mint")],
        [("call", 1, 0, ("revoke 3, 4, 5", "revoke 3-5")), ("call", 0, 1, ("commit 20, 20, 20", "commit 20")),
         ("note", 0, ("handover", "handover"), "acc"),
         ("call", 1, 2, ("assign 3, 4, 5", "assign 3-5")), ("note", 2, ("starts at 20", "starts at 20"), "mint")], wide=wide)


FIG1 = figure(
    "c1 commits before c2 gets the partitions",
    "The move when c2 joins, from the top to the bottom. The commit is the call inside `onPartitionsRevoked`.",
    fig1(True), fig1(False),
    "One `GroupDemo` run on the test Mac: `c1 revoked [3, 4, 5], committed [20, 20, 20]`, then `c2 assigned [3, 4, 5], starts at [20, 20, 20]`.")

EXPECT1 = """The fourth run on the test Mac (the stack trace at close is trimmed):

```text
mode consumer, group ledger-consumer-1797788310236, no handover commits
  0.2s  c1 assigned [0, 1, 2, 3, 4, 5], starts at [0, 0, 0, 0, 0, 0], owns [0, 1, 2, 3, 4, 5]
  1.3s  c1 revoked  [3, 4, 5], committed nothing
  1.4s  c2 assigned [3, 4, 5], starts at [0, 0, 0], owns [3, 4, 5]
  2.5s  c2 revoked  [5], committed nothing
  2.6s  c1 revoked  [2], committed nothing
  3.6s  c3 assigned [2, 5], starts at [0, 0], owns [2, 5]
[Thread-0] ERROR ... ConsumerMembershipManager - [Consumer clientId=c1, ...] Reconciliation failed.
partitions handed back: {c1=4, c2=1}, 5 in all
records processed: 440, records in the topic: 240
```

The new group has no committed offsets, so c2 and c3 start at 0 (`auto.offset.reset=earliest`). The `ERROR` line came at close: c1 closed while the group still moved a partition. Your totals depend on the runs before."""

# ------------------------------------------------------------------ part 3
S2 = """Use `group.protocol=consumer`, or `CooperativeStickyAssignor` on the classic protocol. The default of the client is eager, and an eager rebalance takes each partition from each member.

Kafka 4.4 has two group protocols. The doc string of `group.protocol` gives `classic` as the default of the client, and `consumer` as the other value.

The classic protocol works in rounds. On a change, each member joins again, one member computes the plan, and the coordinator sends each member its part. Two ways run on top of the rounds:

- Eager: a member gives back each partition before it joins again. The doc string of `partition.assignment.strategy` says that the default, `[RangeAssignor, CooperativeStickyAssignor]`, uses `RangeAssignor` until you remove it.
- Cooperative: a member keeps its partitions while it joins again. A second round moves only the partitions that must move.

The consumer protocol has no rounds. The Kafka 4.4 page on the protocol says that the server computes the assignment, with no global synchronization barrier. The client must set `group.protocol=consumer`.

`GroupDemo eager` and `GroupDemo cooperative` ran three times each on the test Mac:

1. Eager: 12 partitions handed back in each run. When c2 joined, c1 gave back all 6 and got 0, 1 and 2 back.
2. Cooperative: 5 handed back. But partitions 3, 4 and 5 had no owner for 3.0 s, between the first and the second round.
3. Consumer protocol (the first box): 5 handed back, with no owner for 0.1 to 1.1 s.

The classic rounds start on a heartbeat: `heartbeat.interval.ms` is 3,000 ms by default. In `env/kafka.yml`, the heartbeat of the consumer protocol is 1,000 ms; the broker default is 5,000 ms.

Next action: run `GroupDemo` with `eager`, then with `cooperative`, and compare the line `partitions handed back`."""

HAND = [("eager (classic)", 12, "12", "peach"), ("cooperative (classic)", 5, "5", "sky"), ("consumer protocol", 5, "5", "mint")]
FIG2 = figure(
    "Eager hands back 12 partitions, the others 5",
    "Partitions handed back while three consumers join a group on 6 partitions, by the way that the group rebalances.",
    bars(HAND, 12, "Bars: eager, 12 partitions handed back; cooperative, 5; consumer protocol, 5.", 0),
    bars([("eager", 12, "12", "peach"), ("cooperative", 5, "5", "sky"), ("consumer", 5, "5", "mint")], 12,
         "Bars: eager, 12; cooperative, 5; consumer, 5.", 0, wide=False),
    "Three runs of each mode of `GroupDemo` on the test Mac. Each run gave the same count.")

TRY2 = {"lang": "bash", "title": "from the labs folder", "src": """./gradlew :kafka:demo -Pmain=sfz.msg.l08.demo.GroupDemo -Pargs=eager
./gradlew :kafka:demo -Pmain=sfz.msg.l08.demo.GroupDemo -Pargs=cooperative
# or the Kotlin versions: -Pmain=sfz.msg.l08.demo.GroupDemoKt
"""}

EXPECT2 = """`eager`, the first run on the test Mac:

```text
  0.1s  c2 joins
  3.1s  c1 revoked  [0, 1, 2, 3, 4, 5], committed [50, 50, 50, 50, 50, 50]
  3.1s  c1 assigned [0, 1, 2], starts at [50, 50, 50], owns [0, 1, 2]
  3.1s  c2 assigned [3, 4, 5], starts at [50, 50, 50], owns [3, 4, 5]
  3.1s  c3 joins
  6.1s  c1 revoked  [0, 1, 2], committed [50, 50, 50]
  6.1s  c2 revoked  [3, 4, 5], committed [50, 50, 50]
  6.1s  c2 assigned [2, 3], starts at [50, 50], owns [2, 3]
  6.1s  c1 assigned [0, 1], starts at [50, 50], owns [0, 1]
  6.1s  c3 assigned [4, 5], starts at [50, 50], owns [4, 5]
partitions handed back: {c1=9, c2=3}, 12 in all
```

`cooperative` (trimmed):

```text
  0.1s  c2 joins
  3.0s  c1 revoked  [3, 4, 5], committed [60, 60, 60]
  6.0s  c2 assigned [3, 4, 5], starts at [60, 60, 60], owns [3, 4, 5]
  6.1s  c3 joins
  9.0s  c1 revoked  [2], committed [60]
  9.0s  c2 revoked  [5], committed [60]
 12.0s  c3 assigned [2, 5], starts at [60, 60], owns [2, 5]
partitions handed back: {c1=4, c2=1}, 5 in all
```

In eager, c3 gets 4 and 5, and c2 moves from 3, 4, 5 to 2, 3: Range moves partitions between old members also."""

# ------------------------------------------------------------------ part 4
S3 = """Two clocks remove a member. The session timeout catches a dead process. `max.poll.interval.ms` catches a loop that stopped polling. Keep each batch well below the second one.

The first clock: a background thread of the client sends heartbeats. If the coordinator hears none for the session timeout, it removes the member and gives its partitions away.

The default is 45,000 ms on each protocol. On the classic protocol it is the client setting `session.timeout.ms`. On the consumer protocol it is the broker setting `group.consumer.session.timeout.ms`, as the doc string of `session.timeout.ms` says. A crashed member leaves its partitions unread until then. A member that calls `close()` leaves at once. Not measured on the test Mac: the 45 s wait after a crash.

The second clock: heartbeats go on while your code waits for a card issuer that hangs. So the client also checks your loop. If your code does not call `poll` within `max.poll.interval.ms`, 300,000 ms by default, the member leaves the group by itself.

`SlowConsumerDemo` gives c1 a limit of 4,000 ms, and payment `pay-2` takes 8 s. Three runs on the test Mac:

1. At 2.3 s, c1 started on `pay-2`. The client logged `Consumer poll timeout has expired`.
2. At 7.4 s (7.9 s in one run), c2 got the partition of c1, started at offset 0, and processed `pay-0` to `pay-9`.
3. At 10.3 s, c1 woke up. It processed `pay-0` to `pay-4`, the batch that it held. Its commit failed with `CommitFailedException: OffsetCommit failed with unknown member ID`, and the listener got `onPartitionsLost`.

So `pay-0` to `pay-4` were processed two times. Fix the loop, not the clock: a timeout on the call to the card issuer, or a smaller `max.poll.records`.

Next action: run `SlowConsumerDemo`, and find the line where c2 gets the partition of c1."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: c1 starts on pay-2, which hangs 8 seconds. At 4 seconds without a poll, c1 leaves the "
        "group. The coordinator gives its partition to c2, which processes pay-0 to pay-9. At 10.3 seconds c1 commits, and "
        "the commit fails with CommitFailedException.",
        [("c1", "sky"), (("Coordinator", "Coord."), "lilac"), ("c2", "mint")],
        [("note", 0, ("2.3 s: pay-2 hangs", "pay-2 hangs"), "stone", ("for 8 s", "8 s")),
         ("call", 0, 1, ("no poll for 4 s: leave", "leave")),
         ("call", 1, 2, ("7.4 s: assign partition", "assign")), ("note", 2, ("pay-0 to pay-9", "pay-0 to 9"), "mint"),
         ("call", 0, 1, ("10.3 s: commit", "commit")),
         ("reply", 1, 0, ("CommitFailedException", "failed")), ("note", 0, ("pay-0 to pay-4 twice", "0 to 4 twice"), "acc")],
        wide=wide)


FIG3 = figure(
    "A stuck loop loses its partition and its commit",
    "`SlowConsumerDemo` with `max.poll.interval.ms=4000`, from the top to the bottom. The times are seconds after the start.",
    fig3(True), fig3(False),
    "Two of three runs on the test Mac. In the other run, c2 got the partition at 7.9 s.")

EXPECT3 = """The second run on the test Mac (warnings of the client trimmed):

```text
  2.3s  c1 partition 0: pay-2 calls the card issuer, which hangs for 8 s
  2.3s  c2 partition [1]: processed [pay-0, pay-1, pay-2, pay-3, pay-4]
  2.3s  c2 partition [1]: processed [pay-5, pay-6, pay-7, pay-8, pay-9]
  7.4s  c2 assigned [0], starts at offset [0]
  7.4s  c2 partition [0]: processed [pay-0, pay-1, pay-2, pay-3, pay-4]
  7.4s  c2 partition [0]: processed [pay-5, pay-6, pay-7, pay-8, pay-9]
 10.3s  c1 partition [0]: processed [pay-0, pay-1, pay-2, pay-3, pay-4]
 10.3s  c1 commit failed: CommitFailedException: OffsetCommit failed with unknown member ID. The coordinator is not aware of this member.
 10.3s  c1 LOST     [0]: the group gave them away while c1 was busy
 10.5s  c2 revoked  [1]
 11.5s  c1 assigned [1], starts at offset [10]
```

Which member gets which partition first can change between runs."""

# ------------------------------------------------------------------ part 5
S4 = """Give each instance a fixed `group.instance.id`. Then a restart that ends within the session timeout moves no partition to another member.

A deploy restarts each copy of the ledger. A normal member, a dynamic member, leaves the group on `close()`, and joins again as a new member. That is two rebalances for each copy.

The doc string of `group.instance.id` says that a member with this id is a static member. Only one instance with the id can be in the group. A static member that closes keeps its place. Its partitions wait for it, up to the session timeout.

`RestartDemo` runs c1 and c2 on 2 partitions with the consumer protocol. Then it closes c1 and starts it again about 3.5 s later. Three runs of each mode on the test Mac:

1. Dynamic: three moves. c2 got partition 0, then gave partition 1 to the new c1, and the two members ended with swapped partitions.
2. Static: c2 printed nothing. c1 got partition 0 back at 7.3 s.

The price: in the static runs, partition 0 had no reader from 3.6 s to 7.3 s, while c1 was away. If c1 does not come back within the session timeout, its partitions move to the other members, as for a crash. Not measured on the test Mac: a static restart longer than 45 s.

Static members fit a service that restarts often and comes back fast, such as a set of pods in Kubernetes with fixed names. Each instance needs its own id. Two instances with one id cannot be in the group at the same time.

Next action: run `RestartDemo`, then run it with `static`, and compare the lines of c2."""


def restart(static):
    rows = ([("3.6 s", "c1 closes", "stone"), ("7.1 s", "c1 starts again", "stone"), ("7.3 s", "c1 gets P0 back", "mint"),
             ("", "c2: no change", "sky"), ("", "", "")] if static else
            [("3.6 s", "c1 closes", "stone"), ("4.5 s", "c2 gets P0", "peach"), ("7.1 s", "c1 starts again", "stone"),
             ("7.6 s", "c2 gives up P1", "peach"), ("8.4 s", "c1 gets P1", "peach")])

    def draw(s, x, y):
        for i, (t, what, hue) in enumerate(rows):
            if not what:
                continue
            yy = y + i * 32
            s.text(x + 82, yy + 19, t, "lbl num", "end")
            s.card(x + 94, yy, 176, 26, what, hue, "cap")
        s.card(x + 94, y + 5 * 32 + 6, 176, 34, "0 moves for c2" if static else "3 moves", "mint" if static else "acc")
    return draw


L4 = ("Two versions of the same restart of c1. Dynamic: c1 closes at 3.6 s, c2 gets P0 at 4.5 s, c1 starts again at 7.1 s, "
      "c2 gives up P1 at 7.6 s, and c1 gets P1 at 8.4 s: 3 moves. Static: c1 closes at 3.6 s, starts again at 7.1 s, and gets "
      "P0 back at 7.3 s; c2 does not change.")
V4 = [("Dynamic members", restart(False)), ("Static members", restart(True))]
FIG4 = figure(
    "A restart moves 3 partitions; static members, 0",
    "One restart of c1 in `RestartDemo`, on 2 partitions. Times in seconds after the start.",
    compare(L4, 206, *V4), compare(L4, 206, *V4, wide=False),
    "The first of three runs of each mode on the test Mac. The other runs differed by 0.1 s at most.")

EXPECT4 = """The first runs on the test Mac:

```text
dynamic members
  3.6s  c1 shuts down for a deploy
  3.6s  c1 revoked  [0]
  4.5s  c2 assigned [0]
  7.1s  c1 starts again
  7.6s  c2 revoked  [1]
  8.4s  c1 assigned [1]
 11.1s  now c1 owns [1], c2 owns [0]

static members: group.instance.id ledger-c1 and ledger-c2
  3.6s  c1 shuts down for a deploy
  3.6s  c1 revoked  [0]
  7.1s  c1 starts again
  7.3s  c1 assigned [0]
 11.1s  now c1 owns [0], c2 owns [1]
```

The `revoked` line at 3.6 s is the listener of c1, called by `close()`. The lines before 3.6 s and after 11.1 s are trimmed."""

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-08",
 "format": 2,
 "title": "Consumer groups and rebalancing",
 "minutes": 60,
 "goal": "By the end, you can share a topic between the members of a consumer group and commit before a partition leaves. You can also choose the rebalance protocol and the settings that decide when a member is removed.",
 "before": [
  {"id": "msg-05", "idea": "The key picks the partition, so the records of one account are in one partition, in order."},
  {"id": "msg-07", "idea": "The committed offset is the saved place of a group in a partition: the next record to read."}
 ],
 "warmup": {
  "q": "A topic has 6 partitions. You start 8 copies of the ledger with the same `group.id`. How many copies read records?",
  "options": ["6, and 2 copies wait", "8, each with part of the records", "1, the others are standby copies", "8, each with all records"],
  "answer": 0,
  "why": "A group gives each partition to one member. With 6 partitions, at most 6 members get work. More copies help only after you add partitions."
 },
 "sections": [
  {"h": "A group gives each partition one owner", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4: KafkaConsumer (consumer groups)", "url": JDOC, "kind": "docs"}],
   "try": {"title": "Watch three consumers split six", "minutes": 5,
    "steps": ["From the `labs` folder, start Kafka: `docker compose -f env/kafka.yml up -d --wait`.",
              "Run `GroupDemo` with the command of the box. It makes the topic and the group by itself.",
              "Read which partitions each member gets and gives back.",
              f"Describe the group of the first output line: `{DC} exec kafka /opt/kafka/bin/kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group <name>`."],
    "code": demo("GroupDemo"),
    "expect": EXPECT0 + "\n\nOn the test Mac, the describe command for the group of the second run showed `has no active members`. `CURRENT-OFFSET` was 20 in each of the 6 partitions, and the later runs wrote more records."}},
  {"h": "Commit before a partition leaves", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4: ConsumerRebalanceListener", "url": "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/consumer/ConsumerRebalanceListener.html", "kind": "docs"}],
   "try": {"title": "Take the handover away", "minutes": 3,
    "steps": ["Run `GroupDemo` with `-Pargs='consumer nohandover'` at the end of the command of the box above.",
              "Predict the last line: how many records does the group process?",
              "Compare the `starts at` numbers with the first run."],
    "expect": EXPECT1}},
  {"h": "Eager, cooperative and the new protocol", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4: consumer rebalance protocol", "url": PROTO, "kind": "docs"}],
   "try": {"title": "Count what each protocol stops", "minutes": 4,
    "steps": ["Run the two commands of the box.",
              "Compare each line `partitions handed back` with the 5 of the first box.",
              "In each run, read the time between `c1 revoked` and `c2 assigned`."],
    "code": TRY2, "expect": EXPECT2}},
  {"h": "Two clocks decide when a member is gone", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4: consumer configs (max.poll.interval.ms)", "url": CDOCS, "kind": "docs"}],
   "try": {"title": "Stall a consumer", "minutes": 4,
    "steps": ["Run `SlowConsumerDemo` with the command of the box.",
              "Predict who processes the partition of c1 while c1 waits.",
              "Find the line `commit failed`, and the payments that c1 and c2 both processed."],
    "code": demo("SlowConsumerDemo"), "expect": EXPECT3}},
  {"h": "Static members ride out a restart", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4: consumer configs (group.instance.id)", "url": CDOCS, "kind": "docs"}],
   "try": {"title": "Restart a member, two ways", "minutes": 4,
    "steps": ["Run `RestartDemo` with the command of the box. Watch the lines of c2.",
              "Run it again with `-Pargs=static` at the end.",
              "Stop Kafka: `docker compose -f env/kafka.yml down -v`."],
    "code": demo("RestartDemo"), "expect": EXPECT4}}
 ],
 "analogy": "Picture the coat rail of the lesson on keys and partitions, with a notebook on each hook. Clerks book the lines into the accounts, and each hook belongs to one clerk, so the lines of one notebook stay in order. When a new clerk comes, the manager gives some hooks to the new clerk. Before a clerk lets go of a hook, she moves the bookmark in its notebook to the next line to book: the handover. The new clerk opens the notebook at the bookmark.\n\nThe picture breaks at the manager: in Kafka, the clerks join and leave by themselves, and the coordinator only answers.",
 "in_your_world": "Each service with more than one copy that reads Kafka is a consumer group, also behind Spring Kafka or Kafka Streams. Check three things. Is there a commit in `onPartitionsRevoked`? Which `group.protocol` or assignor do the copies use? Can one batch take longer than `max.poll.interval.ms` when a downstream call hangs? A deploy that moves partitions on each restart is a sign for static members.",
 "mistake": "The usual mistake is a slow call inside the poll loop with no timeout. One hanging call goes past `max.poll.interval.ms`, and the group gives the partition away. The old member then processes a batch that is no longer its own. Fix: put a timeout on each call, keep `max.poll.records` small enough, and do not commit in `onPartitionsLost`.",
 "compare": {
  "title": "A listener that commits before a partition leaves",
  "java": {"label": "Java", "lang": "java", "title": "Java", "src": "Map<TopicPartition, OffsetAndMetadata> done = new ConcurrentHashMap<>(); // next offset of each partition\n\nconsumer.subscribe(List.of(\"payments\"), new ConsumerRebalanceListener() {\n    @Override public void onPartitionsRevoked(Collection<TopicPartition> parts) {\n        Map<TopicPartition, OffsetAndMetadata> mine = new HashMap<>();\n        for (TopicPartition p : parts) if (done.containsKey(p)) mine.put(p, done.remove(p));\n        if (!mine.isEmpty()) consumer.commitSync(mine);      // the handover\n    }\n    @Override public void onPartitionsAssigned(Collection<TopicPartition> parts) { }\n    @Override public void onPartitionsLost(Collection<TopicPartition> parts) {\n        parts.forEach(done::remove);                           // not ours any more: no commit\n    }\n});"},
  "kotlin": {"label": "Kotlin", "lang": "kotlin", "title": "Kotlin", "src": "val done = ConcurrentHashMap<TopicPartition, OffsetAndMetadata>() // next offset of each partition\n\nconsumer.subscribe(listOf(\"payments\"), object : ConsumerRebalanceListener {\n    override fun onPartitionsRevoked(parts: Collection<TopicPartition>) {\n        val mine = parts.mapNotNull { p -> done.remove(p)?.let { p to it } }.toMap()\n        if (mine.isNotEmpty()) consumer.commitSync(mine)      // the handover\n    }\n    override fun onPartitionsAssigned(parts: Collection<TopicPartition>) {}\n    override fun onPartitionsLost(parts: Collection<TopicPartition>) {\n        parts.forEach { done.remove(it) }                      // not ours any more: no commit\n    }\n})"},
  "note": "The loop puts the last processed offset plus one of each partition in `done`. The consumer calls the listener inside `poll`, on the thread of the loop, so `commitSync` is safe there. `onPartitionsLost` only forgets."
 },
 "worked": {
  "title": "Decide where a new owner starts",
  "steps": [
   {"say": "Write down what the old owner did with the partition: the last commit, and the last record that it processed.",
    "lang": "text", "code": "partition 4, owner c1\nlast commit: 500\nprocessed:   up to offset 519"},
   {"say": "A planned move calls onPartitionsRevoked. With a commit there, the new owner starts after the last processed record.",
    "lang": "text", "code": "revoked: commit 520\nnew owner starts at 520 -> no repeats"},
   {"say": "With no commit in the listener, the new owner starts at the last commit, and repeats the rest.",
    "lang": "text", "code": "no handover\nnew owner starts at 500 -> 500..519 again (20 records)"},
   {"say": "If c1 was removed for a slow loop, onPartitionsLost comes in place of onPartitionsRevoked. A commit there can move the offset back.",
    "lang": "text", "code": "c1 removed at 519, new owner commits 560\nlate commit 520 from c1 -> the offset goes back to 520\nso: no commit in onPartitionsLost"}
  ]
 },
 "lab": {
  "title": "Build the assignors and a handover listener",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/java/sfz/msg/l08/Assignors.java", f"{LAB}/main/kotlin/sfz/msg/l08/StickyAssignor.kt",
            f"{LAB}/main/kotlin/sfz/msg/l08/HandoverListener.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l08.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 failed. Only `RebalanceOnBrokerTest` needs Docker.",
   "In `Assignors.java`, write `range` and `roundRobin`. Sort the members by id first, and give each member an entry.",
   "In `StickyAssignor.kt`, write `assign`: each member keeps what it owned up to its quota, then the rest go out. Then write `toRevoke`.",
   "In `HandoverListener.kt`, commit the revoked partitions, record each event, and commit nothing on `onPartitionsLost`.",
   "Run all tests. The broker test grows a group from one to three members and checks that each of 180 records is processed one time."
  ],
  "hints": [
   "Range, for one topic: with `n` partitions and `m` members, member `i` starts at `i * (n / m) + min(i, n % m)`.",
   "Sticky quota: `n / m` partitions, plus one for the first `n % m` members. Give the extra slots to the members that owned the most.",
   "The broker test runs one time with `group.protocol=consumer` and one time with the classic eager protocol."
  ],
  "done_when": "All 16 tests of `sfz.msg.l08` pass."
 },
 "drill": {
  "title": "Count the moves",
  "minutes": 4,
  "prompt": "A group of 2 members owns 4 partitions: c1 has 0 and 1, c2 has 2 and 3. A third member joins. (a) With eager Range, how many partitions are handed back? (b) With the consumer protocol and a sticky assignment, what is the least number of partitions that must move? (c) Which member gives one up in (b)?",
  "answer": {"lang": "text", "src": "(a) 4: on eager, each member gives back each partition before the new plan.\n(b) 1: the quotas are 2, 1 and 1, so one partition moves to the new member.\n(c) c1 or c2, the member whose extra slot goes away: each one owns 2, and one keeps 2.\n"}
 },
 "recap": [
  "A consumer group gives each partition to one member, so a topic with 6 partitions keeps at most 6 members busy.",
  "Commit in `onPartitionsRevoked`: with no handover, two joins repeated 200 records on the test Mac.",
  "Never commit in `onPartitionsLost`: another member owns the partition already.",
  "The client default is eager Range: 12 partitions handed back, against 5 with cooperative or `group.protocol=consumer`.",
  "The session timeout catches a dead member; `max.poll.interval.ms` catches a stuck loop, and a static `group.instance.id` keeps partitions through a fast restart."
 ],
 "quiz": [
  {"q": "A member processes partition 2 up to offset 80 and committed 50. The group moves partition 2 in a planned rebalance, and the listener commits nothing. Where does the new owner start?",
   "options": ["At 80, the position of the old owner", "At 50, the committed offset", "At 0, the start of the partition", "At the end of the partition"],
   "answer": 1,
   "why": "The new owner knows only the committed offset of the group. It processes 50 to 79 a second time. A commit in `onPartitionsRevoked` moves the start to 80."},
  {"q": "A member was removed because its loop did not poll in time. The listener gets `onPartitionsLost`. What does it do with its offsets?",
   "options": ["Commit them with `commitSync`", "Commit them with `commitAsync`", "Forget them, and commit nothing", "Seek back to the last commit"],
   "answer": 2,
   "why": "The group gave the partitions to another member already. A late commit can move the offset back behind the new owner, and the next owner then repeats records. In `SlowConsumerDemo`, the commit failed with `CommitFailedException`."},
  {"q": "A team uses the client defaults and adds a member to a group on 6 partitions. What do the old members do?",
   "options": ["Keep each partition, and give one to the new member", "Give back each partition before the new plan",
               "Stop until the session timeout ends", "Nothing: the new member waits for a crash"],
   "answer": 1,
   "why": "The default `[RangeAssignor, CooperativeStickyAssignor]` uses Range, which is eager. On the test Mac, eager handed back 12 partitions while three members joined, and the other modes 5."},
  {"q": "A consumer calls a card issuer that hangs for 10 minutes. Heartbeats go on. What removes the member from the group?",
   "options": ["The session timeout of 45 s", "`max.poll.interval.ms`, 5 minutes by default", "Nothing: heartbeats keep it in", "The broker, after 10 minutes"],
   "answer": 1,
   "why": "The heartbeat thread keeps the session alive. The client checks the time between calls to `poll`, and leaves the group when it is over `max.poll.interval.ms`."},
  {"q": "The ledger skips repeats by the payment id. Why does it still need that check with a handover in each listener?",
   "options": ["The listener commits only every 5 seconds", "A crash calls no listener, so the new owner starts at an old commit",
               "The coordinator repeats records on purpose", "The handover works only with eager rebalancing"],
   "answer": 1,
   "why": "A crash leaves the committed offset where the last commit put it, and the new owner repeats the rest. The key check makes those repeats harmless.",
   "from": "msg-07"}
 ],
 "terms": [
  {"term": "Consumer group", "plain": "The consumers with one `group.id`. The group gives each partition to one member."},
  {"term": "Rebalance", "plain": "A change of the owners of partitions, when a member joins, leaves or is removed."},
  {"term": "Handover", "plain": "The commit in `onPartitionsRevoked`, so the new owner starts after the last processed record."},
  {"term": "Eager rebalance", "plain": "Each member gives back each partition before the new plan. The default `RangeAssignor` is eager."},
  {"term": "Cooperative rebalance", "plain": "Members keep their partitions, and only the partitions that must move are given back."},
  {"term": "Session timeout", "plain": "How long the coordinator waits for a heartbeat before it removes a member: 45 s by default."},
  {"term": "Static member", "plain": "A member with a fixed `group.instance.id`, which keeps its partitions through a short restart."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"We scaled the ledger from one copy to three, and some payments were applied twice. Why, and how do we stop it?\" Explain it in your own words.",
  "answer": "When a copy joins, the group moves some partitions to it. The new owner starts at the committed offset, so each record that the old owner processed after its last commit comes again. The fix is a commit in onPartitionsRevoked, the last moment that the old owner still owns the partition. In the demo, with no such commit, two joins repeated 200 records; with it, none. A crash still repeats records, so we keep the key check. And with group.protocol=consumer, only the partitions that must move stop."
 },
 "deeper": {
  "minutes": 10,
  "body": "The consumer protocol computes the assignment on the server. The Kafka 4.4 page on the protocol names two assignors, `uniform` and `range`, with `uniform` as the default. A client can pick one with `group.remote.assignor`.\n\nThe page also says that the server side of the protocol is on by default since Kafka 4.0. The client must still set `group.protocol=consumer`.\n\nThe lesson \"Share groups and running Kafka in production\" shows a share group. Its members share the records of one partition, and the order per key is lost."
 },
 "sources": [
  {"title": "Kafka 4.4: consumer rebalance protocol", "url": PROTO},
  {"title": "Kafka 4.4: consumer configs", "url": CDOCS},
  {"title": "Kafka 4.4: KafkaConsumer", "url": JDOC}
 ]
}
out = ROOT / "content/lessons/msg-08.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/msg08_stage.py)
from msg08_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
