"""Lesson msg-07, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg07.py

The running example: the ledger of the coffee-shop app, a consumer in the group `ledger` that reads card payments from
the topic `payments` (3 partitions) and adds each one to the balance of its account. The demos are in
labs/kafka/src/demo/*/sfz/msg/l07/demo. Each number and each output comes from a run on the test Mac (Apple M2 Max,
Docker engine 29.5.3, apache/kafka:4.4.0 of env/kafka.yml, kafka-clients 4.4.0) or from a source that the text names.
The runs are listed in brief/retrofit/msg-07.md. The msg track is a pairs track: each Java sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/kafka.yml"
LAB = "labs/kafka/src"
JDOC = "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html"
CDOCS = "https://kafka.apache.org/44/configuration/consumer-configs/"


def demo(name, args=""):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"{LAB}/demo/java/sfz/msg/l07/demo/{name}.java"
    k = f"{LAB}/demo/kotlin/sfz/msg/l07/demo/{name}.kt"
    a = f" -Pargs='{args}'" if args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l07.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l07.demo.{name}Kt{a}"}}


# ------------------------------------------------------------------ part 1
S0 = """Read with a loop: call `poll`, process each record, save how far you got, and call `poll` again. The broker never pushes records. The consumer asks when it is ready, so a slow consumer falls behind and loses nothing.

The example of this lesson is the ledger of the coffee-shop app. It is a consumer in the group `ledger`. It reads card payments from the topic `payments`, which has 3 partitions, and adds each payment to the balance of its account.

`poll(timeout)` returns up to `max.poll.records` records, 500 by default. Inside one partition, they come in offset order. If nothing new is there, `poll` waits up to `timeout` and returns an empty batch. Under it, the client sends a fetch request to the leader of each partition. The broker answers when it has `fetch.min.bytes` (1 byte by default), or after `fetch.max.wait.ms` (500 ms by default). The defaults come from `ConsumerConfig` of kafka-clients 4.4.0, read on the test Mac.

`PollLoopDemo` writes 30 payments, then polls for 4 seconds with `max.poll.records=10`. On the test Mac, the first run printed three polls of 10 records, then 7 empty polls. The keys put 12, 9 and 9 payments in the three partitions. The positions moved at the moment that each `poll` returned.

Two rules for the loop come from the javadoc of `KafkaConsumer`:

1. The consumer is not thread-safe. One thread owns it.
2. The one method that another thread may call is `wakeup()`. The blocked `poll` then throws a `WakeupException`, and the loop ends.

So a shutdown hook calls `wakeup()`, the loop catches the `WakeupException`, and the consumer closes in its own thread.

Why not push, as RabbitMQ does in the lesson "Queues and brokers: acknowledgements, redelivery and fan-out"? A push broker must hold back records for a slow consumer, for example with a prefetch limit. A Kafka consumer asks for the next records at its own pace. The log keeps the rest.

Next action: start Kafka, create `payments`, and run `PollLoopDemo` one time."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the poll loop calls poll, the client sends a fetch to the leader, the leader answers "
        "with up to 10 records, and poll returns them. The loop processes them and commits. Later a shutdown hook calls "
        "wakeup, and the next poll throws WakeupException.",
        [(("Poll loop", "Loop"), "sky"), (("Leader", "Leader"), "lilac"), (("Shutdown hook", "Hook"), "stone")],
        [("call", 0, 1, ("fetch (poll)", "fetch")), ("reply", 1, 0, ("10 records", "10 records")),
         ("note", 0, ("process, commit", "process, commit"), "sky"),
         ("call", 0, 1, ("fetch (poll)", "fetch")), ("call", 2, 0, ("wakeup()", "wakeup()")),
         ("note", 0, ("WakeupException", "WakeupException"), "acc", ("the loop ends", "loop ends"))], wide=wide)


FIG0 = figure(
    "The loop asks for records, and wakeup() ends it",
    "One poll loop, from the top to the bottom. The leader answers each fetch.",
    fig0(True), fig0(False),
    "The order of `PollLoopDemo` and the javadoc of `KafkaConsumer`. The 10 records are `max.poll.records` of the demo.")

EXPECT0 = """The first run on the test Mac:

```text
poll 1: 10 records   positions {0=10, 1=0, 2=0}
        committed {0=10, 1=0, 2=0}
poll 2: 10 records   positions {0=12, 1=8, 2=0}
        committed {0=12, 1=8, 2=0}
poll 3: 10 records   positions {0=12, 1=9, 2=9}
        committed {0=12, 1=9, 2=9}
poll 4:  0 records   positions {0=12, 1=9, 2=9}
...
poll 10:  0 records   positions {0=12, 1=9, 2=9}
wakeup(): the loop stops and the consumer closes
```

The second run wrote 30 more payments and started at the committed offsets: `poll 1: 10 records   positions {0=22, 1=9, 2=9}`. It ended at 24, 18 and 18."""

# ------------------------------------------------------------------ part 2
S1 = """Each partition has two numbers. The position is the next offset that `poll` returns, in the memory of the consumer. The committed offset is the saved place of the group, in Kafka, and it survives a crash.

`poll` moves the position the moment it returns records, before your code looks at them. After a poll returned offsets 41 to 45, the position is 46.

The committed offset moves only when your code commits. Kafka keeps one committed offset for each group and partition, in the topic `__consumer_offsets`. A consumer that starts, or takes over a partition, sets its position to the committed offset. A second group, such as a fraud check, keeps its own committed offsets over the same records.

What number do you commit? The javadoc of `KafkaConsumer` says that the committed offset is the offset of the next message that your application will read. So commit the last processed offset plus one. Commit the last offset itself, and each restart processes it again.

The ways to commit:

- `commitSync()` commits the current positions of all partitions. That is correct only if you processed each record that `poll` returned.
- `commitSync(map)` commits exactly the offsets that you give, one for each partition.
- `commitAsync()` does not wait for the broker, so a failed commit goes only to a callback.

A group with no committed offset follows `auto.offset.reset`. Its default is `latest`: start at the end, and skip what is there. `PollLoopDemo` sets `earliest`.

`kafka-consumer-groups.sh` shows the committed offsets. On the test Mac, after two runs, `CURRENT-OFFSET` was 24, 18 and 18, with `LAG` 0. `--reset-offsets --to-earliest --execute` set the three to 0, and the next run read 90 records in 9 polls of 10. Nothing in the log changed: only three numbers in `__consumer_offsets`. Each payment reached the ledger a second time.

Next action: describe the group `ledger` with the first command of the box."""


def offsets_fig(wide):
    W = 700 if wide else 340
    s = Svg(W, 170 if wide else 186, "Partition 0 with five records pay-05 to pay-09 at offsets 41 to 45. The committed offset "
                                    "41 points at pay-05. The ledger applied pay-05 and pay-06. The position 46 points after "
                                    "pay-09, so poll returned all five.")
    n, cw = 5, (96 if wide else 58)
    gap = 8 if wide else 4
    x0 = (W - (n * cw + (n - 1) * gap)) / 2
    labels = ["pay-05", "pay-06", "pay-07", "pay-08", "pay-09"] if wide else ["05", "06", "07", "08", "09"]
    for i in range(n):
        x = x0 + i * (cw + gap)
        s.text(x + cw / 2, 20, str(41 + i), "cap mute")
        s.card(x, 30, cw, 40, labels[i], "mint" if i < 2 else "lilac")
    xc = x0 + cw / 2                       # the committed offset points at the first record
    xe = x0 + n * cw + (n - 1) * gap        # the position points after the last record
    s.text(x0 + cw + gap / 2, 90, "applied", "cap mute")
    if wide:
        s.line(xc, 116, xc, 78, "ln", True)
        s.line(xe - 20, 116, xe - 4, 78, "ln", True)
        s.card(60, 120, 200, 44, "committed 41", "acc", sub="the group, in Kafka")
        s.card(440, 120, 200, 44, "position 46", "sky", sub="the consumer, in memory")
    else:
        s.line(xc, 116, xc, 78, "ln", True)
        s.line(xe - 14, 116, xe - 4, 78, "ln", True)
        s.card(10, 120, 150, 54, "committed 41", "acc", sub="in Kafka")
        s.card(180, 120, 150, 54, "position 46", "sky", sub="in memory")
    return s.svg()


FIG1 = figure(
    "Poll moved to 46; the group saved 41",
    "Partition 0 at the moment of the crash in `CrashDemo`. A number above a record is its offset. Green: applied.",
    offsets_fig(True), offsets_fig(False),
    "From one `CrashDemo` run on the test Mac: the group committed 41 (pay-05 is next), and poll returned offsets 41 to 45.")

TRY1 = {"lang": "bash", "title": "from the labs folder", "src": f"""{DC} exec kafka bash -c '
  cd /opt/kafka/bin
  ./kafka-consumer-groups.sh --bootstrap-server localhost:9092 --describe --group ledger
  ./kafka-consumer-groups.sh --bootstrap-server localhost:9092 --group ledger --topic payments \\
    --reset-offsets --to-earliest --execute'
"""}

EXPECT1 = """After the two runs of the box above (columns trimmed):

```text
Consumer group 'ledger' has no active members.

GROUP           TOPIC           PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
ledger          payments        0          24              24              0
ledger          payments        1          18              18              0
ledger          payments        2          18              18              0

GROUP           TOPIC           PARTITION  NEW-OFFSET
ledger          payments        0          0
ledger          payments        2          0
ledger          payments        1          0
```

The next run of `PollLoopDemo` read 90 records and ended with `poll 9: 10 records   positions {0=36, 1=27, 2=27}`. Your counts are lower if you ran the demo one time only."""

# ------------------------------------------------------------------ part 3 (the video "consumer-offsets" sits here)
S2 = """Commit after the work. Then a crash repeats some records and loses none: that is at-least-once. Commit before the work, and a crash loses the rest of the batch: that is at-most-once.

Between a poll and its commit, the consumer holds records that Kafka still counts as unread. What a crash costs depends on the order.

`CrashDemo` writes ten payments, `pay-00` to `pay-09`, each 10.00 EUR for `acct-1`, to partition 0. Consumer 1 reads batches of 5 and crashes while it applies `pay-07`. Consumer 2, in the same group, goes on from the committed offset. On the test Mac:

1. Commit after the work: consumer 2 started at `pay-05`. The ledger saw `pay-05` and `pay-06` again and skipped them by their ids. Result: 10 of 10 payments, balance 100.00 EUR.
2. Commit before the work: consumer 1 committed the full batch first, so consumer 2 started at `pay-10`. Result: 7 of 10 payments, balance 70.00 EUR. `pay-07` to `pay-09` are gone.

For payments, choose at-least-once. A lost payment is a missing line that nobody sees. A repeated payment carries its id, so the consumer can drop it, as the last part of this lesson shows. At-most-once fits a live chart of payments each minute, where a gap is better than a double count.

The names are not Kafka names. They describe any messaging system by one question: does the reader save its progress before or after the work? A RabbitMQ consumer with automatic acknowledgement is at-most-once. A consumer that acknowledges by hand after the work is at-least-once.

Exactly once into a database needs the help of the database. The javadoc of `KafkaConsumer` gives one way: store the offset in the database, and commit the result and the offset in one transaction. The other way is an idempotency key, in the last part.

Next action: run `CrashDemo`, then run it again with `-Pargs=before`."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: consumer 1 reads pay-05 to pay-09 from Kafka, applies pay-05 and pay-06, and crashes at "
        "pay-07, before its commit. Consumer 2 reads the committed offset 41 and gets pay-05 to pay-09 again, so pay-05 and "
        "pay-06 come a second time.",
        [(("Consumer 1", "C1"), "sky"), ("Kafka", "lilac"), (("Consumer 2", "C2"), "sky")],
        [("reply", 1, 0, ("pay-05 to pay-09", "05 to 09")), ("note", 0, ("applies 05, 06", "applies 05, 06"), "mint"),
         ("note", 0, ("crash at pay-07", "crash at 07"), "stone", ("no commit", "no commit")),
         ("call", 2, 1, ("committed offset?", "committed?")), ("reply", 1, 2, ("41: pay-05", "41")),
         ("reply", 1, 2, ("pay-05 to pay-09", "05 to 09")), ("note", 2, ("pay-05, 06 again", "05, 06 again"), "acc")], wide=wide)


FIG2 = figure(
    "Commit after work: a crash repeats pay-05, 06",
    "The commit-after order around the crash of consumer 1, from the top to the bottom.",
    fig2(True), fig2(False),
    "One `CrashDemo` run on the test Mac. With `before`, consumer 1 committed 56 (pay-10) first, and pay-07 to pay-09 were lost.")

EXPECT2 = """Commit after the work (the default of the demo):

```text
consumer 1: applied pay-04
            committed offset 41 (pay-05 is next)
consumer 1: applied pay-05
consumer 1: applied pay-06
consumer 1: CRASH while applying pay-07
consumer 2: starts at offset 41 (pay-05)
consumer 2: pay-05 already applied, skipped
consumer 2: pay-06 already applied, skipped
consumer 2: applied pay-07
consumer 2: applied pay-08
consumer 2: applied pay-09
            committed offset 46 (pay-10 is next)
ledger: 10 of 10 payments applied, acct-1 balance 100.00 EUR (should be 100.00)
```

With `before` (trimmed):

```text
            committed offset 56 (pay-10 is next)
consumer 1: applied pay-05
consumer 1: applied pay-06
consumer 1: CRASH while applying pay-07
consumer 2: starts at offset 56 (pay-10)
ledger: 7 of 10 payments applied, acct-1 balance 70.00 EUR (should be 100.00)
```

The offsets start at 36 because the runs of `PollLoopDemo` put 36 records in partition 0. Yours depend on your runs."""

# ------------------------------------------------------------------ part 4
S3 = """Turn off auto-commit for payments, and commit by hand after the work. Auto-commit is at-least-once only while one thread finishes each batch before the next `poll`.

`enable.auto.commit` is true by default, and `auto.commit.interval.ms` is 5,000 ms. With it on, the consumer commits its positions by itself in the background. Those positions cover each record that the last `poll` returned.

In a plain loop, that is at-least-once. When the loop calls `poll` again, it processed the batch before. A crash repeats up to 5 seconds of records.

It breaks when the work leaves the polling thread. Hand the batch to a pool of worker threads and call `poll` at once, or start a coroutine for each record. The next auto-commit then covers records that no worker finished, and a crash loses them. The javadoc of `KafkaConsumer` gives the condition. You must consume all data from each call to `poll` before the next call, or before you close the consumer. If not, the committed offset gets ahead of the consumed position, and records go missing.

So for payments:

1. Set `enable.auto.commit=false`.
2. Apply each payment of the batch.
3. Call `commitSync(map)` with the last offset plus one for each partition.

The lab builds this loop. Its test crashes the consumer on the fourth record of a poll and starts a second consumer in the same group. With the reference answer on the test Mac, the test passed: 100 payments applied, each balance correct, 8 repeats skipped, and lag 0.

Not measured on the test Mac: the demos of this lesson do not hand work to other threads. The loss comes from the javadoc of `KafkaConsumer`.

Next action: search your consumers for `enable.auto.commit`, and for a `poll` loop that hands records to another thread."""


def fig3(wide):
    return sequence(
        "Sequence with three parties: the poll thread polls batch 1 from Kafka and hands it to a worker. It polls again at once, "
        "and that poll auto-commits the positions after batch 1. The worker crashes in batch 1. A restart starts after batch "
        "1, so the rest of batch 1 is lost.",
        [(("Poll thread", "Poll"), "sky"), ("Worker", "mint"), ("Kafka", "lilac")],
        [("reply", 2, 0, ("batch 1", "batch 1")), ("call", 0, 1, ("hand over batch 1", "batch 1")),
         ("call", 0, 2, ("poll: auto-commit", "auto-commit")), ("note", 2, ("saved: after batch 1", "after batch 1"), "acc"),
         ("note", 1, ("crash in batch 1", "crash"), "stone", ("rest of batch 1 lost", "rest lost"))], wide=wide)


FIG3 = figure(
    "Auto-commit saves batch 1 a worker still has",
    "A poll loop that hands each batch to a worker thread, from the top to the bottom.",
    fig3(True), fig3(False),
    "From the javadoc of `KafkaConsumer` (the condition of auto-commit). Not measured: no demo of this lesson uses a worker thread.")

# ------------------------------------------------------------------ part 5
S4 = """Give each payment an idempotency key, and let the consumer skip a key that it applied already. At-least-once makes repeats certain, so the consumer must make a repeat harmless.

Repeats come from four places:

1. A crash between the work and the commit, as in `CrashDemo`.
2. A partition that moves to another consumer before the last commit, as the lesson "Consumer groups and rebalancing" shows.
3. A producer that sent a payment again after a `TimeoutException`, as in the lesson "Producers II: batching, acks and idempotence".
4. A person who moved the committed offsets back, as in the second box.

Adding 10.00 to a balance is not idempotent: two runs add 20.00. So the ledger keeps the ids that it applied. The payment id, such as `pay-05`, is the key. It is made one time, when the customer pays, and it is in each record of that payment.

Two stand-ins fail. The offset is not a key, because a resend of the producer is a new record with a new offset. A hash of the content is not a key either: two real payments of 10.00 EUR from `acct-1` look the same, and both must count.

`CrashDemo after nodedupe` turns the check off. On the test Mac, consumer 2 applied `pay-05` and `pay-06` a second time, and the balance was 120.00 EUR, not 100.00. The delivery lost nothing. The ledger counted 20.00 too much.

In a real ledger, the key check and the change of the balance must commit together. In a database, insert the key into a table with a unique constraint and change the balance in the same transaction. Then commit the Kafka offset after the database commit. A repeat then fails on the constraint, and the balance moves one time.

Next action: run `CrashDemo` with `-Pargs='after nodedupe'`, and find the two payments that count twice."""


def ledger(dedupe):
    rows = [("pay-05", "skipped" if dedupe else "applied again"), ("pay-06", "skipped" if dedupe else "applied again"),
            ("pay-07", "applied"), ("pay-08", "applied"), ("pay-09", "applied")]

    def draw(s, x, y):
        for i, (p, what) in enumerate(rows):
            yy = y + i * 32
            s.text(x + 90, yy + 19, p, "lbl", "end")
            hue = ("stone" if i < 2 else "mint") if dedupe else ("peach" if i < 2 else "mint")
            s.card(x + 104, yy, 156, 26, what, hue, "cap")
        s.card(x + 80, y + 5 * 32 + 6, 200, 34, "balance 100.00" if dedupe else "balance 120.00",
               "mint" if dedupe else "acc")
    return draw


L4 = ("Two versions of consumer 2 after the crash. With the key check, pay-05 and pay-06 are skipped, pay-07 to pay-09 are "
      "applied, and the balance is 100.00 EUR. With no check, pay-05 and pay-06 are applied again, and the balance is 120.00 EUR.")
V4 = [("Key check on", ledger(True)), ("Key check off", ledger(False))]
FIG4 = figure(
    "No key check: 2 repeats make 120.00, not 100.00",
    "What consumer 2 did with each payment after the crash of consumer 1, and the balance of `acct-1` in EUR.",
    compare(L4, 206, *V4), compare(L4, 206, *V4, wide=False),
    "Two `CrashDemo` runs on the test Mac: `after` and `after nodedupe`. The delivery was the same: only the check changed.")

EXPECT4 = """Trimmed:

```text
consumer 1: applied pay-05
consumer 1: applied pay-06
consumer 1: CRASH while applying pay-07
consumer 2: starts at offset 61 (pay-05)
consumer 2: applied pay-05
consumer 2: applied pay-06
consumer 2: applied pay-07
consumer 2: applied pay-08
consumer 2: applied pay-09
            committed offset 66 (pay-10 is next)
ledger: 10 of 10 payments applied, acct-1 balance 120.00 EUR (should be 100.00)
```

`pay-05` and `pay-06` came after the last commit and before the crash, so consumer 2 got them again. Your offsets depend on your runs."""

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-07",
 "format": 2,
 "title": "Consumers: the poll loop, offsets and delivery guarantees",
 "minutes": 55,
 "goal": "By the end, you can write a poll loop that commits after the work, and tell the position from the committed offset. You can also make a repeated payment harmless with an idempotency key.",
 "before": [
  {"id": "msg-01", "idea": "A queue consumer acknowledges a message when it is done, and an unacknowledged message comes again."},
  {"id": "msg-03", "idea": "A partition is a log, and each record has an offset: its place in the partition."},
  {"id": "msg-06", "idea": "A producer that gets a TimeoutException does not know if the record is in the log."}
 ],
 "warmup": {
  "q": "A consumer commits the offsets of a batch, then applies the payments. It crashes in the middle of the batch. A new consumer of the same group starts. What happens to the rest of the batch?",
  "options": ["It comes again, so some payments count twice", "It is lost: the new consumer starts after the batch",
              "Kafka sees the crash and rolls the commit back", "The new consumer waits until the old one comes back"],
  "answer": 1,
  "why": "The committed offset covers the full batch, so the new consumer starts after it. On the test Mac, `CrashDemo before` applied 7 of 10 payments: `pay-07` to `pay-09` were lost. A commit after the work repeats records in place of losing them."
 },
 "sections": [
  {"h": "The poll loop asks when it is ready", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4: KafkaConsumer", "url": JDOC, "kind": "docs"}],
   "try": {"title": "Watch the positions move", "minutes": 4,
    "steps": ["From the `labs` folder, start Kafka: `docker compose -f env/kafka.yml up -d --wait`.",
              "Create the topic: `docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic payments --partitions 3`.",
              "Run `PollLoopDemo` with the command of the box, and read the positions after each poll.",
              "Predict where a second run starts. Then run it again."],
    "code": demo("PollLoopDemo"),
    "expect": EXPECT0}},
  {"h": "Position and committed offset", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4: consumer configs (auto.offset.reset)", "url": CDOCS, "kind": "docs"}],
   "try": {"title": "Read the offsets, then move them back", "minutes": 4,
    "steps": ["Run the first command of the box: it describes the group `ledger`.",
              "Run the second command: it sets the committed offsets to 0. No consumer of the group may run.",
              "Predict how many records the next run of `PollLoopDemo` reads. Then run it."],
    "code": TRY1,
    "expect": EXPECT1}},
  {"h": "Commit before or after the work", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4: KafkaConsumer (offsets and consumer position)", "url": JDOC, "kind": "docs"}],
   "try": {"title": "Crash a consumer in a batch, two ways", "minutes": 4,
    "steps": ["Run `CrashDemo` with the command of the box. Consumer 1 crashes while it applies `pay-07`.",
              "Read where consumer 2 starts, and the line `ledger`.",
              "Predict the change with a commit before the work. Then run it with `-Pargs=before` at the end."],
    "code": demo("CrashDemo"),
    "expect": EXPECT2}},
  {"h": "Auto-commit and work on other threads", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4: consumer configs (enable.auto.commit)", "url": CDOCS, "kind": "docs"}]},
  {"h": "Idempotency keys make a repeat harmless", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4 design: message delivery semantics", "url": "https://kafka.apache.org/44/design/design/", "kind": "docs"}],
   "try": {"title": "Turn the key check off", "minutes": 3,
    "steps": ["Run `CrashDemo` with `-Pargs='after nodedupe'` at the end of the command of the box above.",
              "Read the balance line. Write which payments count twice, and why those two.",
              "Stop Kafka: `docker compose -f env/kafka.yml down -v`."],
    "expect": EXPECT4}}
 ],
 "analogy": "Picture the café notebook, the log, and a clerk who books each line into the accounts. The clerk keeps a finger on the line that she reads now: the position. At the end of each page, she moves a bookmark: the committed offset. If she faints, the next clerk starts at the bookmark, so the lines after it are booked again. Each line carries the slip number of the coffee counter, the idempotency key, so the clerk can see that slip 5 is booked already.\n\nThe picture breaks at the partitions: a consumer of three partitions keeps three bookmarks, one in each notebook, and moves them in one commit.",
 "in_your_world": "You meet this loop in each Kafka consumer of your services, also inside Spring Kafka or a framework. Find where the offsets are committed: after the database commit, or on a timer. Find what happens to a payment id that comes a second time. Before you reset the offsets of a group in production, check that each consumer of the group skips a repeat.",
 "mistake": "The usual mistake is to keep `enable.auto.commit=true` and hand each batch to a thread pool. The next poll commits records that no worker finished, and a crash loses them with no error. Fix: set `enable.auto.commit=false`, finish the batch, and commit the last offset plus one of each partition. Then skip repeats by an idempotency key.",
 "compare": {
  "title": "A poll loop that commits after the work, in Java and Kotlin",
  "java": {"label": "Java", "lang": "java", "title": "Java", "src": "try {\n    while (true) {\n        ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));\n        Map<TopicPartition, OffsetAndMetadata> done = new HashMap<>();\n        for (ConsumerRecord<String, String> r : records) {\n            ledger.apply(Payment.parse(r.value()));          // skips a known key\n            done.put(new TopicPartition(r.topic(), r.partition()), new OffsetAndMetadata(r.offset() + 1));\n        }\n        if (!done.isEmpty()) consumer.commitSync(done);    // after the work\n    }\n} catch (WakeupException e) {\n    // a shutdown hook called consumer.wakeup()\n} finally {\n    consumer.close();\n}"},
  "kotlin": {"label": "Kotlin", "lang": "kotlin", "title": "Kotlin", "src": "try {\n    while (true) {\n        val records = consumer.poll(Duration.ofMillis(500))\n        val done = mutableMapOf<TopicPartition, OffsetAndMetadata>()\n        for (r in records) {\n            ledger.apply(Payment.parse(r.value()))            // skips a known key\n            done[TopicPartition(r.topic(), r.partition())] = OffsetAndMetadata(r.offset() + 1)\n        }\n        if (done.isNotEmpty()) consumer.commitSync(done)    // after the work\n    }\n} catch (e: WakeupException) {\n    // a shutdown hook called consumer.wakeup()\n} finally {\n    consumer.close()\n}"},
  "note": "The two loops commit the last offset plus one of each partition, after each payment of the batch is applied. `enable.auto.commit=false` goes in the config of the consumer. The ledger skips a payment whose key it applied already, so a repeat after a crash changes nothing."
 },
 "worked": {
  "title": "Decide what a crash costs",
  "steps": [
   {"say": "Write down what the consumer holds at the crash: the committed offset, the records of the last poll, and the records that it applied.",
    "lang": "text", "code": "committed: 41 (pay-05)\nlast poll: 41-45 (pay-05 to pay-09)\napplied:   pay-05, pay-06\ncrash in:  pay-07"},
   {"say": "The next consumer starts at the committed offset. Each record from there to the crash comes again, and each record after it comes for the first time.",
    "lang": "text", "code": "repeated: pay-05, pay-06      (applied before the crash)\nnew:      pay-07, pay-08, pay-09"},
   {"say": "With a commit before the work, the committed offset is 46 at the crash. Each record that was not applied is lost.",
    "lang": "text", "code": "committed: 46 (pay-10)\nlost: pay-07, pay-08, pay-09    -> 7 of 10 payments, 70.00 EUR"},
   {"say": "So the repeats of at-least-once are the records between the commit and the crash. A shorter batch makes fewer repeats, and only a key check makes them harmless.",
    "lang": "text", "code": "at-least-once + key check  -> 10 of 10, 100.00 EUR\nat-least-once, no check    -> 120.00 EUR\nat-most-once               -> 70.00 EUR"}
  ]
 },
 "lab": {
  "title": "Build a payment consumer that survives a crash",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/java/sfz/msg/l07/IdempotentLedger.java", f"{LAB}/main/kotlin/sfz/msg/l07/PaymentConsumer.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l07.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 failed. `PaymentConsumerTest` uses `MockConsumer`, with no broker.",
   "In `IdempotentLedger.java`, write `apply`: remember the first payment of a key and add it to the balance. A repeat counts as a duplicate.",
   "In `PaymentConsumer.kt`, write `offsetsToCommit` (last offset plus one), then `pollOnce`: poll, apply, then `commitSync`.",
   "Write `run`: call `pollOnce` until a `WakeupException`, then return the total. Do not close the consumer.",
   "Run all tests. `CrashOnBrokerTest` crashes your consumer on Kafka 4.4 in Docker and checks the second consumer."
  ],
  "hints": [
   "`ConcurrentHashMap.putIfAbsent` returns null only for the first caller with a key, so it plays the unique constraint.",
   "`records.partitions().associateWith { records.records(it).last().offset() + 1 }` gives the numbers. Put each one in an `OffsetAndMetadata`.",
   "Return from `pollOnce` at once on an empty batch, so `MockConsumer` records no commit that you did not mean."
  ],
  "done_when": "All 9 tests of `sfz.msg.l07` pass."
 },
 "drill": {
  "title": "Count the repeats",
  "minutes": 4,
  "prompt": "A consumer of one partition commits after each batch of 5. The committed offset is 120. It polls offsets 120 to 124, applies 120, 121 and 122, and crashes in 123. (a) Where does the next consumer start? (b) Which offsets come again? (c) What does the next commit say after it applies the batch?",
  "answer": {"lang": "text", "src": "(a) At offset 120, the committed offset.\n(b) 120, 121 and 122 come again: they were applied after the last commit.\n    123 and 124 come for the first time.\n(c) 125: the last offset of the batch plus one.\n"}
 },
 "recap": [
  "A consumer asks for records with `poll` in a loop on one thread, and `wakeup()` from another thread ends the loop.",
  "The position is the next offset in memory; the committed offset is the saved place of the group: the last processed offset plus one.",
  "Commit after the work for at-least-once: a crash repeated `pay-05` and `pay-06`; a commit before the work lost three payments.",
  "Auto-commit is at-least-once only when one thread finishes each batch before the next `poll`, so turn it off for payments.",
  "An idempotency key in each payment lets the consumer skip a repeat: with no check, the balance was 120.00 EUR, not 100.00."
 ],
 "quiz": [
  {"q": "A consumer processed offsets 40 to 49 of partition 0. Which offset does it commit?",
   "options": ["49, the last processed record", "50, the next record to read", "40, the start of the batch", "0, so a restart reads all"],
   "answer": 1,
   "why": "The javadoc of `KafkaConsumer` says that the committed offset is the offset of the next message that the application will read. A commit of 49 makes each restart process offset 49 again."},
  {"q": "A team keeps `enable.auto.commit=true` and starts a coroutine for each record, then polls again at once. The service crashes. What can occur?",
   "options": ["Nothing: auto-commit is at-least-once", "Records repeat, and none are lost",
               "Records that no coroutine finished are lost", "The broker rolls back the last auto-commit"],
   "answer": 2,
   "why": "The next poll auto-commits the positions after the batch, also when no coroutine finished it. The javadoc says that auto-commit is at-least-once only if you consume the data of each poll before the next call."},
  {"q": "The ledger skips repeats by the Kafka offset of each record. A producer sends `pay-31` again after a `TimeoutException`, and the first send was written. What does the ledger do?",
   "options": ["It skips the copy, because the offset is the same", "It applies the copy, because the copy has a new offset",
               "It stops with an error", "It asks the producer which copy is real"],
   "answer": 1,
   "why": "A resend is a new record, and the leader gives it the next offset. Only a key that the payment carries, such as its id, is the same in the two copies.",
   "from": "msg-06"},
  {"q": "Which consumer is at-most-once?",
   "options": ["It commits after it processes each batch", "It commits before it processes each batch",
               "It uses auto-commit in a plain loop on one thread", "It stores the offset with the result in one database transaction"],
   "answer": 1,
   "why": "A commit before the work covers records that a crash leaves unprocessed, so they are never processed. On the test Mac, `CrashDemo before` applied 7 of 10 payments."},
  {"q": "You reset the committed offsets of the group `ledger` to the earliest offsets and start the ledger. The ledger has no key check. What happens?",
   "options": ["Kafka skips the records that the group read before", "Each payment in the log is applied again",
               "The reset fails while the group has offsets", "The ledger reads only the new payments"],
   "answer": 1,
   "why": "A reset changes only the committed offsets in `__consumer_offsets`. On the test Mac, the next run read 90 records, 60 of them a second time. Without a key check, each repeat changes the balance."}
 ],
 "terms": [
  {"term": "Poll loop", "plain": "A loop that calls `poll`, processes the records, commits, and calls `poll` again."},
  {"term": "Position", "plain": "The offset of the next record that `poll` returns, in the memory of the consumer."},
  {"term": "Committed offset", "plain": "The saved place of a group in a partition, kept in `__consumer_offsets`: the next record to read."},
  {"term": "At-least-once", "plain": "Commit after the work: a crash repeats records and loses none."},
  {"term": "At-most-once", "plain": "Commit before the work: a crash loses records and repeats none."},
  {"term": "Auto-commit", "plain": "The consumer commits its positions by itself, every 5,000 ms by default."},
  {"term": "Idempotency key", "plain": "A unique id that a payment carries in each record, so a consumer can skip a repeat."}
 ],
 "explain_back": {
  "prompt": "A teammate asks: \"Kafka promises at-least-once, so why do we need a key check in the ledger?\" Explain where the repeats come from and what the key check does.",
  "answer": "At-least-once means that a crash repeats records in place of losing them. Our ledger commits after it applies a batch, so each payment that it applied after the last commit comes again after a crash. Repeats also come when a partition moves to another consumer, when a producer resends after a timeout, and when someone resets the offsets. Each payment carries its id, so the ledger keeps the ids that it applied and skips a known one. In the database, the id and the balance change commit in one transaction. Without the check, the demo showed 120.00 in place of 100.00."
 },
 "deeper": {
  "minutes": 10,
  "body": "The javadoc of `KafkaConsumer` gives the second way to exactly-once into a database. Store the offset in the database, in the same transaction as the result. On start, and when a partition comes to the consumer, read the offset from the database and `seek` to it. Then the consumer needs no Kafka commit at all for that output.\n\nThe lesson \"Transactions and exactly-once\" shows the way inside Kafka. A consumer that writes its output to Kafka can commit its offsets in the same transaction as the output.\n\nThe lesson \"Failure handling: poison pills, retries and dead letters\" shows the price of one committed offset for each partition. A record that always fails holds back each record behind it."
 },
 "sources": [
  {"title": "Kafka 4.4: KafkaConsumer", "url": JDOC},
  {"title": "Kafka 4.4: consumer configs", "url": CDOCS},
  {"title": "Kafka 4.4 design: message delivery semantics", "url": "https://kafka.apache.org/44/design/design/"}
 ]
}
out = ROOT / "content/lessons/msg-07.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/msg07_stage.py)
from msg07_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
