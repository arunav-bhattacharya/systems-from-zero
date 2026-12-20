"""Lesson msg-06, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg06.py

The running example: the payment events of the coffee-shop app on the topic `ledger-events` (1 partition), sent by the
demos in labs/kafka/src/demo/*/sfz/msg/l06/demo. Each number and each output comes from a run on the test Mac (Apple M2
Max, Docker engine 29.5.3, apache/kafka:4.4.0 of env/kafka.yml, kafka-clients 4.4.0) or from a source that the text
names. The runs are listed in brief/retrofit/msg-06.md. The msg track is a pairs track: each Java sample has its
Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/kafka.yml"
LAB = "labs/kafka/src"
PAUSE8 = f"{DC} pause kafka; sleep 8; {DC} unpause kafka"
PAUSE5 = f"{DC} pause kafka; sleep 5; {DC} unpause kafka"


def demo(name, args=""):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"{LAB}/demo/java/sfz/msg/l06/demo/{name}.java"
    k = f"{LAB}/demo/kotlin/sfz/msg/l06/demo/{name}.kt"
    a = f" -Pargs='{args}'" if args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l06.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l06.demo.{name}Kt{a}"}}


KDOCS = "https://kafka.apache.org/44/configuration/producer-configs/"
JDOC = "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/producer/KafkaProducer.html"

# ------------------------------------------------------------------ part 1
S0 = """`send()` puts the record in a batch in memory and returns at once. A separate thread of the producer sends the batch later. So the return of `send()` means "queued", not "written".

The example of this lesson is the payment events of the coffee-shop app, on the topic `ledger-events`. Each `send()` does three things in your thread:

1. It serializes the key and the value to bytes.
2. It picks the partition, as the lesson "Producers I: keys, partitions and ordering" showed.
3. It adds the record to the open batch of that partition, in a buffer called the record accumulator. Then it returns a `Future<RecordMetadata>`.

The sender thread of the producer takes the batches that may leave. It groups them by the leader of their partition, and it sends one request for each broker. When an answer comes, it completes each `Future` and calls each callback. The javadoc of `KafkaProducer` says that callbacks run on this I/O thread, so keep them short.

You learn the outcome only from the `Future` or the callback. `send(record).get()` on each record throws the design away: your thread waits for each round trip, and each batch carries one record.

`send()` can still block in two cases. The first send to a topic waits for its metadata: its partitions and their leaders. And when `buffer.memory`, 33,554,432 bytes (32 MiB) by default, is full, `send()` waits for room. Both waits end after `max.block.ms`, 60,000 ms by default, with an exception. The defaults come from `ProducerConfig` of kafka-clients 4.4.0, read on the test Mac.

On the test Mac, the first payment of each run of `DeadlineDemo` took 24 or 25 ms to its acknowledgement. The next ones took 7 to 15 ms. The first send also paid for the metadata and the connection.

One producer is safe for many threads. The javadoc says that one shared producer is generally faster than several, because the records of all threads share batches.

Next action: run `DeadlineDemo`, and compare the time of `pay-00` with the time of `pay-01`."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: your thread calls send, the accumulator adds the record to a batch and returns a Future at "
        "once. Later the sender thread takes the batch and sends it to the broker. The broker answers with an offset, and the "
        "sender completes the Future and runs the callback.",
        [(("Your thread", "Code"), "sky"), (("Accumulator", "Buffer"), "butter"), (("Sender thread", "Sender"), "mint"),
         ("Broker", "lilac")],
        [("call", 0, 1, ("send(pay-00)", "send")), ("reply*", 1, 0, ("Future, at once", "Future")),
         ("call", 2, 1, ("take the batch", "take batch")), ("call", 2, 3, ("produce request", "produce")),
         ("reply", 3, 2, ("offset 8081", "offset")), ("call", 2, 0, ("callback", "callback"))], wide=wide)


FIG0 = figure(
    "send() returns a Future before the broker has it",
    "One record from `send()` to its callback, from the top to the bottom.",
    fig0(True), fig0(False),
    "The order that the javadoc of `KafkaProducer` gives. The offset is the one of the first payment of one `DeadlineDemo` run on the test Mac.")

EXPECT0 = """The first lines of one run (idempotence on):

```text
idempotence on, delivery.timeout.ms 10000, request.timeout.ms 2000
pay-00 acked after    25 ms at offset 8081
pay-01 acked after     9 ms at offset 8082
pay-02 acked after     9 ms at offset 8083
```

Let it run to the end: 30 payments, one every 500 ms. The offsets in your run depend on what the topic holds already."""

# ------------------------------------------------------------------ part 2
S1 = """A batch leaves when it is full (`batch.size`, 16,384 bytes by default) or when it is `linger.ms` old (5 ms by default), whichever comes first. Each partition has its own batches and its own clock.

The `linger.ms` docs of kafka-clients 4.4 say that the default changed from 0 to 5 in Kafka 4.0. Their reason: larger batches are so much cheaper that the total delay usually stays the same or gets lower.

`BatchingDemo` sends 500 payment events to `ledger-events` for each setting, with `Thread.sleep(1)` between two sends. Then it reads the metrics of the producer. On the test Mac, three runs gave:

| `linger.ms` | Compression | Records in a request | Bytes in a batch | Wait of a batch |
|---|---|---|---|---|
| 0 | none | 1.0 to 1.1 | 144 to 155 | 0.1 to 0.4 ms |
| 5 | none | 3.8 to 3.9 | 375 to 385 | 6.5 to 6.8 ms |
| 50 | none | 25.0 to 26.3 | 2,121 to 2,229 | 51.6 to 53.2 ms |
| 50 | lz4 | 25.0 | 685 to 687 | 51.9 to 53.2 ms |

Why 25 records in 50 ms, not 50? The demo ran in Linux in Docker on the test Mac, and there it sent about one record each 2 ms. The wait of a batch is the price: about `linger.ms` for each record.

A full batch does not wait. In the model of the lab, a burst of 1,000 records of 100 bytes gives 6 full batches of 163 records that leave at once. Only the last batch, with 22 records, waits for `linger.ms`.

`linger.ms=0` is not one record for each request under heavy load. The producer keeps up to 5 requests in flight on each connection. When the 5 wait for answers, new records collect in the accumulator.

Compression works on a whole batch. With lz4, the batches shrank to 0.30 to 0.32 of their size, because payment events repeat the same field names. A bigger batch has more repeats.

Next action: predict the records in a request for `linger.ms` 5, then run `BatchingDemo`."""

LING = [("linger.ms 0", 1.0, "1.0", "lilac"), ("linger.ms 5", 3.8, "3.8", "lilac"), ("linger.ms 50", 25.0, "25.0", "acc")]
FIG1 = figure(
    "linger.ms 50 puts 25 records in each request",
    "Records in each request at about 500 records a second, for three values of `linger.ms`. Means of the producer metric.",
    bars(LING, 27, "Bars: linger.ms 0, 1.0 records in each request; linger.ms 5, 3.8; linger.ms 50, 25.0.", 2),
    bars(LING, 27, "Bars: linger 0, 1.0 records; linger 5, 3.8; linger 50, 25.0.", 2, wide=False),
    "One `BatchingDemo` run (Kotlin) on the test Mac. Three runs gave 1.0 to 1.1, 3.8 to 3.9 and 25.0 to 26.3. The metric is `records-per-request-avg`.")

EXPECT1 = """```text
linger.ms  compression  records/request  bytes/batch  compressed/raw  batch waited (ms)
        0  none                     1.0          144            1.00                0.1
        5  none                     3.8          375            1.00                6.5
       50  none                    25.0         2121            1.00               51.6
       50  lz4                     25.0          687            0.31               51.9
```

The Java version printed the same shape. Your numbers depend on the timer of your computer: on macOS, `Thread.sleep(1)` can take less time than in Docker."""

# ------------------------------------------------------------------ part 3
S2 = """The producer retries each retriable error by itself until `delivery.timeout.ms` ends, 120,000 ms by default. Then it fails the record with a `TimeoutException`, and that failure means "unknown", not "not written".

Some errors can pass. kafka-clients 4.4 marks `NOT_LEADER_OR_FOLLOWER`, `NOT_ENOUGH_REPLICAS` and `REQUEST_TIMED_OUT` as retriable. A record that is too large (`MESSAGE_TOO_LARGE`) or a missing permission fails at once. `retries` is 2,147,483,647 by default, so the deadline decides the end. Each attempt waits `request.timeout.ms`, 30,000 ms by default. The pause between two attempts starts at 100 ms and grows to 1,000 ms.

The clock of `delivery.timeout.ms` starts when `send()` returns. It covers the time in the batch, every attempt and every pause. The docs say to leave `retries` alone and set this deadline in its place.

The box freezes the broker with `docker compose pause`, which stops its process and keeps its connections. `DeadlineDemo` sends one payment each 500 ms with a deadline of 5,000 ms. On the test Mac, three runs gave the same result:

- `pay-11` to `pay-15` failed after 5,000 to 5,030 ms with `TimeoutException`.
- The log had `pay-11` at offset 8011 and `pay-12` at 8012 anyway.
- The log got 27 records for 30 payments.

The requests of `pay-11` and `pay-12` waited in the frozen broker. The broker woke and appended them after the producer gave up. The other three were still in the accumulator.

So treat a failed send as unknown. Code that sends the payment again as a new payment, or tells the customer that it failed, is wrong some of the time. Send it again with the same idempotency key, and let the consumer drop the copy. The lesson "Consumers: the poll loop, offsets and delivery guarantees" builds that consumer.

Next action: open a second terminal in the `labs` folder, and type the pause command of the box without Enter."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: the producer sends pay-11 to the broker, which is frozen. At 5,000 ms the producer gives "
        "up and the callback gets FAILED with TimeoutException. Then the broker wakes and appends pay-11 at offset 8011.",
        [("Callback", "sky"), ("Producer", "mint"), (("Broker, frozen", "Broker"), "lilac")],
        [("call", 1, 2, ("produce pay-11", "pay-11")), ("note", 2, "frozen", "stone", ("docker compose pause", "paused")),
         ("note", 1, ("5,000 ms pass", "5,000 ms"), "stone"), ("reply", 1, 0, ("FAILED: TimeoutException", "FAILED")),
         ("note", 2, ("wakes, appends pay-11", "appends pay-11"), "acc", ("offset 8011", "offset 8011"))], wide=wide)


FIG2 = figure(
    "pay-11 fails at 5 s and is in the log anyway",
    "One payment around the freeze of the broker, from the top to the bottom.",
    fig2(True), fig2(False),
    "Three `DeadlineDemo` runs on the test Mac with `delivery.timeout.ms` 5,000 and a freeze of 8 seconds: 5 failures, 2 of them in the log.")

EXPECT2 = """Trimmed, from one run:

```text
idempotence on, delivery.timeout.ms 5000, request.timeout.ms 2000
pay-10 acked after    10 ms at offset 8010
WARN ... Got error produce response with correlation id 16 ...
pay-11 FAILED after 5011 ms: TimeoutException
pay-12 FAILED after 5028 ms: TimeoutException
pay-13 FAILED after 5002 ms: TimeoutException
pay-14 FAILED after 5002 ms: TimeoutException
pay-15 FAILED after 5003 ms: TimeoutException
pay-16 acked after  5267 ms at offset 8013
...
the log got 27 records for 27 different payments: 0 duplicates
```

The console consumer prints `Offset:8011 pay-11`, `Offset:8012 pay-12` and `Offset:8013 pay-16`. Two failed payments are in the log. Your payments and offsets depend on the moment that you press Enter."""

TRY2 = demo("DeadlineDemo", "idempotent 5000")

# ------------------------------------------------------------------ part 4 (the video "idempotent-producer" sits here)
S3 = """Turn on the idempotent producer, and the leader drops a retry of a batch that it wrote already. It is on by default in kafka-clients 4.4, and it also keeps the order of the retries.

Retries alone cause two problems. If the leader appended a batch and its answer was lost, the retry is appended again: a duplicate. With 5 requests in flight, request 1 can fail while requests 2 to 5 succeed. Then the retry of request 1 lands after them: a new order inside one partition.

The box shows both. `DeadlineDemo plain` turns idempotence off and freezes the broker for 5 seconds, with the default deadline of 10 seconds. On the test Mac, three runs each gave 32 records for 30 payments. In one run, offsets 8092 to 8097 held `pay-11`, `pay-12`, `pay-14`, `pay-13`, `pay-12` and `pay-11`. The same run with idempotence on gave 30 records, in send order.

How does the leader know? The idempotent producer gets a producer id from the broker. It numbers the records to each partition 0, 1, 2, and each batch carries the producer id and the sequence number of its first record. The leader keeps the next sequence number that it expects, and the last 5 batches of each producer:

1. The expected sequence number: append the batch.
2. One of the last 5 batches: a duplicate. Write nothing, and answer with the first offset.
3. Any other number: refuse it with `OUT_OF_ORDER_SEQUENCE_NUMBER`.

`kafka-dump-log.sh` shows the fields on disk. The batches of the plain run had `producerId: -1` and `baseSequence: -1`. The batches of the idempotent run had `producerId: 19` and sequence numbers that grow by one.

The guarantee covers the retries of one producer inside its deadline. A `send()` that your code calls again after a `TimeoutException` is a new record with a new sequence number. A restarted service gets a new producer id. For those, the consumer needs your own idempotency key.

Next action: run `DeadlineDemo plain` with the freeze of 5 seconds, and count the duplicates."""


def logcol(on):
    rows = ([("8124", "pay-11"), ("8125", "pay-12"), ("8126", "pay-13"), ("8127", "pay-14")] if on else
            [("8092", "pay-11"), ("8093", "pay-12"), ("8094", "pay-14"), ("8095", "pay-13"), ("8096", "pay-12"), ("8097", "pay-11")])

    def draw(s, x, y):
        for i, (off, pay) in enumerate(rows):
            yy = y + i * 36
            s.text(x + 90, yy + 21, off, "cap mute", "end")
            dup = not on and i >= 4
            s.card(x + 100, yy, 150, 30, pay, "acc" if (dup and i == 5) else ("peach" if dup else "lilac"))
        if on:
            s.text(x + 175, y + 4 * 36 + 22, "each payment once", "cap mute")
        else:
            s.text(x + 300, y + 4 * 36 + 34, "copies", "cap mute", "end")
    return draw


L3 = ("Two logs of the same run around a freeze of the broker. With idempotence off, offsets 8092 to 8097 hold pay-11, pay-12, "
      "pay-14, pay-13, pay-12 and pay-11: two copies and a new order. With idempotence on, offsets 8124 to 8127 hold pay-11 "
      "to pay-14 once each, in send order.")
V3 = [("Idempotence off", logcol(False)), ("Idempotence on", logcol(True))]
FIG3 = figure(
    "Idempotence off: the retries write pay-11 twice",
    "The log of `ledger-events` around the freeze, as the console consumer printed it. A number is an offset.",
    compare(L3, 214, *V3), compare(L3, 214, *V3, wide=False),
    "Two `DeadlineDemo` runs on the test Mac, `plain` and the default, each with a freeze of 5 seconds.")

TRY3 = {"lang": "bash", "title": "from the labs folder", "src": f"""{DC} exec kafka bash -c \\
  '/opt/kafka/bin/kafka-dump-log.sh --files /var/lib/kafka/data/ledger-events-0/00000000000000000000.log | grep baseOffset | tail -3'
"""}

EXPECT3 = """Idempotence off (fast payments trimmed):

```text
pay-14 acked after  3269 ms at offset 8094
pay-13 acked after  3770 ms at offset 8095
pay-12 acked after  4274 ms at offset 8096
pay-11 acked after  4775 ms at offset 8097
pay-15 acked after  2769 ms at offset 8098
pay-16 acked after  2267 ms at offset 8099
the log got 32 records for 30 different payments: 2 duplicates
```

Idempotence on: `pay-11` to `pay-16` at offsets 8124 to 8129, and `the log got 30 records for 30 different payments: 0 duplicates`. The dump (fields trimmed):

```text
baseOffset: 8142 lastOffset: 8142 count: 1 baseSequence: 29 lastSequence: 29 producerId: 19 producerEpoch: 0 ...
```

Your counts and offsets depend on the moment of the freeze."""

# ------------------------------------------------------------------ part 5
S4 = """`acks` decides when the leader answers. Keep `acks=all`, the default: the leader answers when each in-sync replica has the batch. The idempotent producer needs it, and a conflicting value turns idempotence off with no warning.

The three values, from the `acks` docs of kafka-clients 4.4:

- `acks=all` (or -1): the leader waits for the full set of in-sync replicas. The record survives while one in-sync replica lives.
- `acks=1`: the leader answers after its own write. If it dies before the followers copy the record, the record is lost.
- `acks=0`: the producer waits for no answer. Retries do not take effect, and the offset in each answer is -1.

The lesson "The cluster: KRaft, replicas and the ISR" showed the in-sync replicas. With one broker, as in the labs, `all` and `1` wait for the same single copy.

The trap: idempotence needs `acks=all`, `retries` above 0, and at most 5 requests in flight. The docs of `max.in.flight.requests.per.connection` give the reason for 5: the broker keeps at most 5 batches for each producer. Set `acks=1` for speed and leave out `enable.idempotence`, and the producer turns idempotence off. The lab test `acks=1 silently turns idempotence off` passed on the test Mac: the leader tracked no producer for that producer.

If you set `enable.idempotence=true` yourself, the same conflict stops the producer at start-up with a `ConfigException`. The lab test `asking for idempotence explicitly turns that silent switch into an error` checks it.

So set `enable.idempotence=true` and `acks=all` by name in each producer of payments. Then a later change for speed fails at start-up, not in production.

Next action: search the producer configs of your services for `acks`, and check each one that is not `all`."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the producer sends a batch with acks=all to the leader, which appends it. The follower "
        "fetches from the leader and gets the batch. When the follower fetches again, the leader knows that the follower has "
        "it, and only then answers the producer with the offset. acks=1 answers right after the append.",
        [("Producer", "mint"), ("Leader", "lilac"), ("Follower", "lilac")],
        [("call", 0, 1, ("produce, acks=all", "acks=all")), ("note", 1, "appended", "lilac", ("acks=1 answers here", "acks=1: here")),
         ("call", 2, 1, ("fetch", "fetch")), ("reply", 1, 2, ("the batch", "batch")),
         ("call", 2, 1, ("fetch, next offset", "fetch next")), ("reply*", 1, 0, ("ack: offset", "ack"))], wide=wide)


FIG4 = figure(
    "acks=all: the leader waits for the follower",
    "One batch on a partition with one follower in sync, from the top to the bottom.",
    fig4(True), fig4(False),
    "From the `acks` docs of kafka-clients 4.4. The follower tells the leader its position with its next fetch. Not measured: the labs run one broker.")

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-06",
 "format": 2,
 "title": "Producers II: batching, acks and idempotence",
 "minutes": 60,
 "goal": "By the end, you can tune the batches of a producer and read a failed send as unknown. You can also say what the idempotent producer stops.",
 "before": [
  {"id": "msg-04", "idea": "A partition has a leader and followers, and the in-sync replicas are the copies that keep up with the leader."},
  {"id": "msg-05", "idea": "The producer picks the partition of each record before it sends it to the leader of that partition."},
  {"id": "cache-08", "idea": "An idempotency key lets a server see that a request is a repeat and answer it without doing the work again."}
 ],
 "warmup": {
  "q": "A producer sends payments with `delivery.timeout.ms` 5,000. The broker freezes for 8 seconds, and five sends fail with `TimeoutException`. How many of the five are in the log?",
  "options": ["None, because a failed send is never written", "All five, because the producer retries in the background",
              "Some of them, because a request can wait in the frozen broker", "None, because the broker deletes them when it wakes"],
  "answer": 2,
  "why": "On the test Mac, three runs of `DeadlineDemo` each gave 5 failures, and 2 of the 5 were in the log. Their requests waited in the frozen broker, which appended them after the producer gave up. A `TimeoutException` means unknown."
 },
 "sections": [
  {"h": "send() queues the payment and returns", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4: KafkaProducer", "url": JDOC, "kind": "docs"}],
   "try": {"title": "See the first send pay for metadata", "minutes": 3,
    "steps": ["From the `labs` folder, start Kafka: `docker compose -f env/kafka.yml up -d --wait`.",
              "Create the topic: `docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092 --create --topic ledger-events --partitions 1`.",
              "Run `DeadlineDemo` with the command of the box, and do not pause the broker.",
              "Compare the time of `pay-00` with the times after it."],
    "code": demo("DeadlineDemo"),
    "expect": EXPECT0}},
  {"h": "A batch leaves full, or after linger.ms", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4: producer configs", "url": KDOCS, "kind": "docs"}],
   "try": {"title": "Measure batching from the metrics", "minutes": 3,
    "steps": ["Keep Kafka and the topic of the box above.",
              "Predict the records in a request for `linger.ms` 0, 5 and 50.",
              "Run `BatchingDemo` with the command of the box, and read the four columns."],
    "code": demo("BatchingDemo"),
    "expect": EXPECT1}},
  {"h": "Retries end at the delivery deadline", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4: producer configs (delivery.timeout.ms, retries)", "url": KDOCS, "kind": "docs"}],
   "try": {"title": "Freeze the broker past the deadline", "minutes": 5,
    "steps": [f"In a second terminal in the `labs` folder, type this, and do not press Enter: `{PAUSE8}`.",
              "In the first terminal, run the demo with the command of the box. When `pay-10` shows, press Enter in the second terminal.",
              "Read the failures and the last line.",
              f"List the records around the freeze. Use the offset of the last fast payment: `{DC} exec kafka /opt/kafka/bin/kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic ledger-events --partition 0 --offset 8010 --max-messages 5 --formatter-property print.offset=true`."],
    "code": TRY2,
    "expect": EXPECT2}},
  {"h": "The idempotent producer drops retries", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4: producer configs (enable.idempotence)", "url": KDOCS, "kind": "docs"}],
   "try": {"title": "Duplicates off, none on", "minutes": 5,
    "steps": [f"Run `DeadlineDemo` with `-Pargs=plain`. When `pay-10` shows, freeze the broker: `{PAUSE5}`.",
              "Run it again with no arguments, and freeze the broker in the same way.",
              "Compare the offsets of the slow payments and the last lines of the two runs.",
              "Read the last batches on disk with the command of the box. Then stop Kafka: `docker compose -f env/kafka.yml down -v`."],
    "code": TRY3,
    "expect": EXPECT3}},
  {"h": "acks=all, or idempotence turns off", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4: producer configs (acks)", "url": KDOCS, "kind": "docs"}]}
 ],
 "analogy": "Picture the coffee counter with slips on a rail. The cashier writes each order on a slip and pins it on the rail at once: that is `send()`. A runner takes the slips to the barista in a bundle, when the bundle is full or after 5 seconds: the batch and `linger.ms`. The barista calls \"got it\" for each bundle, and with no call, the runner brings the bundle again. Each slip has a number, so the barista makes one latte for slip 12 also when it comes two times: the idempotent producer.\n\nThe picture breaks at memory. The barista remembers only the last 5 bundles of each runner. And a cashier who writes a new slip for the same latte gets two lattes, because the number is new.",
 "in_your_world": "You meet these settings in the producer config of each service that writes to Kafka. Look for a `send(...).get()` in a loop: it sends one record for each request. Look for `acks=1` or `acks=0` with no `enable.idempotence`: idempotence is off there. Look at the code that handles a failed send: it must resend with the same idempotency key, not mark the payment failed.",
 "mistake": "The usual mistake is to treat a `TimeoutException` from `send()` as \"not written\". The code tells the customer that the payment failed, or sends it again as a new payment. On the test Mac, 2 of 5 failed sends were in the log. Fix: mark the payment unknown, send it again with the same idempotency key, and let the consumer drop the copy.",
 "compare": {
  "title": "A payment producer with its safety settings by name, in Java and Kotlin",
  "java": {"label": "Java", "lang": "java", "title": "Java", "src": "KafkaProducer<String, String> producer = new KafkaProducer<>(Map.of(\n        ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, bootstrap,\n        ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class,\n        ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class,\n        ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, true,      // a conflict now fails at start-up\n        ProducerConfig.ACKS_CONFIG, \"all\",\n        ProducerConfig.LINGER_MS_CONFIG, 10,\n        ProducerConfig.COMPRESSION_TYPE_CONFIG, \"lz4\",\n        ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, 60_000));  // at least linger.ms + request.timeout.ms\n\nproducer.send(new ProducerRecord<>(\"ledger-events\", accountId, eventJson), (md, e) -> {\n    if (e instanceof TimeoutException) outcome.complete(Outcome.UNKNOWN);  // maybe written\n    else if (e != null) outcome.complete(Outcome.FAILED);\n    else outcome.complete(Outcome.WRITTEN);\n});"},
  "kotlin": {"label": "Kotlin", "lang": "kotlin", "title": "Kotlin", "src": "val producer = KafkaProducer<String, String>(\n    mapOf(\n        ProducerConfig.BOOTSTRAP_SERVERS_CONFIG to bootstrap,\n        ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG to StringSerializer::class.java,\n        ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG to StringSerializer::class.java,\n        ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG to true,      // a conflict now fails at start-up\n        ProducerConfig.ACKS_CONFIG to \"all\",\n        ProducerConfig.LINGER_MS_CONFIG to 10,\n        ProducerConfig.COMPRESSION_TYPE_CONFIG to \"lz4\",\n        ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG to 60_000,  // at least linger.ms + request.timeout.ms\n    ),\n)\n\nproducer.send(ProducerRecord(\"ledger-events\", accountId, eventJson)) { _, e ->\n    when (e) {\n        null -> outcome.complete(Outcome.WRITTEN)\n        is TimeoutException -> outcome.complete(Outcome.UNKNOWN)  // maybe written\n        else -> outcome.complete(Outcome.FAILED)\n    }\n}"},
  "note": "The two versions give the same producer. `enable.idempotence` by name turns a later `acks=1` into a start-up error. The callback runs on the I/O thread of the producer, so it only records the outcome. `TimeoutException` is `org.apache.kafka.common.errors.TimeoutException`, and it maps to unknown, not to failed."
 },
 "worked": {
  "title": "Choose linger.ms from the traffic, then check it",
  "steps": [
   {"say": "Take `ledger-events` at its busiest minute: 1,700 records a second on one partition, about one each 0.6 ms, of about 300 bytes. With the default 5 ms, a batch collects about 8 records: about 2.4 KB. The ledger accepts 200 ms of delay, so try `linger.ms=20`: about 33 records, 10 KB.",
    "lang": "text", "code": "linger.ms  5:  5 / 0.6  = about  8 records = about  2.4 KB\nlinger.ms 20: 20 / 0.6  = about 33 records = about 10 KB  (batch.size 16 KB)"},
   {"say": "Do not trust the arithmetic: read the metrics of the producer after some minutes of real traffic.",
    "lang": "java", "code": "double metric(KafkaProducer<?, ?> p, String name) {\n    return p.metrics().entrySet().stream()\n            .filter(e -> e.getKey().group().equals(\"producer-metrics\") && e.getKey().name().equals(name))\n            .mapToDouble(e -> (Double) e.getValue().metricValue())\n            .findFirst().orElseThrow();\n}",
    "alt_lang": "kotlin", "alt_code": "fun KafkaProducer<*, *>.metric(name: String): Double =\n    metrics().entries.first { it.key.group() == \"producer-metrics\" && it.key.name() == name }\n        .value.metricValue() as Double"},
   {"say": "Log the four metrics of `BatchingDemo`: records in a request, bytes in a batch, the compression rate and the wait.",
    "lang": "java", "code": "log.info(\"records/request {} bytes/batch {} compressed/raw {} waited {} ms\",\n        metric(p, \"records-per-request-avg\"), metric(p, \"batch-size-avg\"),\n        metric(p, \"compression-rate-avg\"), metric(p, \"record-queue-time-avg\"));",
    "alt_lang": "kotlin", "alt_code": "log.info(\"records/request {} bytes/batch {} compressed/raw {} waited {} ms\",\n    p.metric(\"records-per-request-avg\"), p.metric(\"batch-size-avg\"),\n    p.metric(\"compression-rate-avg\"), p.metric(\"record-queue-time-avg\"))"},
   {"say": "Read them. A `batch-size-avg` near 16,384 means that batches fill before `linger.ms` ends: raise `batch.size` first. A wait near `linger.ms` with small batches means that the traffic is too thin to fill them: a longer linger only adds delay.",
    "lang": "text", "code": "batch-size-avg near batch.size        -> raise batch.size (32 or 64 KB)\nrecord-queue-time-avg near linger.ms  -> batches wait for records that do not come\n  and batch-size-avg small               -> keep linger.ms short"}
  ]
 },
 "lab": {
  "title": "Model the accumulator and the duplicate check of the leader",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/kotlin/sfz/msg/l06/BatchAccumulator.kt", f"{LAB}/main/java/sfz/msg/l06/IdempotentLog.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l06.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 15 of 20 failed. The 5 of `ProducerOnBrokerTest` pass with no code from you.",
   "In `BatchAccumulator.kt`, write `append`: add the record to the open batch if it fits, else close that batch and start a new one.",
   "Write `drain`: for each partition, take batches from the front while they are closed or `lingerMs` old.",
   "In `IdempotentLog.java`, write `append` in the order of its javadoc: `Duplicate`, then `Appended`, then `OutOfOrder`.",
   "Run all tests until the 20 pass. `ProducerOnBrokerTest` reads a real producer on Kafka 4.4 in Docker."
  ],
  "hints": [
   "A record larger than `batchSize` gets a new batch of its own, and that batch is closed at once.",
   "`drain` stops at the first batch of a partition that may not leave yet, so a younger batch never overtakes it.",
   "Check for a duplicate before you check the sequence number: a retry has a lower first sequence number than the expected one."
  ],
  "done_when": "All 20 tests of `sfz.msg.l06` pass."
 },
 "drill": {
  "title": "Be the leader",
  "minutes": 4,
  "prompt": "The last five batches of producer 7 held sequence numbers 0 to 9, two records each, so the leader expects 10. What does the leader answer to each batch, in this order? (a) first sequence 10, 2 records; (b) first sequence 8, 2 records; (c) first sequence 14, 1 record; (d) first sequence 0, 2 records.",
  "answer": {"lang": "text", "src": "(a) Appended: 10 is the expected number. Next is 12, and the remembered batches are now 2-3 to 10-11.\n(b) Duplicate: 8-9 is still remembered. Write nothing, answer with its first offset.\n(c) OutOfOrder: 12 and 13 are missing. Write nothing.\n(d) OutOfOrder: 0-1 left the last five at (a), so the leader cannot tell it from a gap.\n"}
 },
 "recap": [
  "`send()` adds the record to a batch in the accumulator and returns a `Future`; the sender thread sends it later.",
  "A batch leaves when it is full or `linger.ms` old: at about 500 records a second, `linger.ms` 50 gave 25 records in a request.",
  "The producer retries until `delivery.timeout.ms`, and a `TimeoutException` means unknown: 2 of 5 failed sends were in the log.",
  "The idempotent producer numbers each batch, so the leader drops a retry of one of the last 5 batches and keeps the order.",
  "`acks=all` is the default and a requirement of idempotence, and `acks=1` turns idempotence off with no warning."
 ],
 "quiz": [
  {"q": "`ledger-events` has 3 replicas and `min.insync.replicas=2`. Two followers leave the ISR for 40 seconds, then come back. What happens to the sends of a producer with the defaults?",
   "options": ["They fail at once with NotEnoughReplicasException",
               "The leader alone takes them and acknowledges them",
               "The producer retries, and they succeed when the ISR is back",
               "The broker drops them with no error"],
   "answer": 2,
   "why": "kafka-clients 4.4 marks `NOT_ENOUGH_REPLICAS` as retriable, and 40 seconds is inside the default `delivery.timeout.ms` of 120,000 ms. Only an outage longer than the deadline fails the send, with a `TimeoutException`.",
   "from": "msg-04"},
  {"q": "To cut the wait for each answer, a team sets `acks=1` on its payment producer and changes nothing else. What else changed?",
   "options": ["Idempotence is now off, with no warning", "Nothing: idempotence stays on",
               "The producer fails at start-up with a ConfigException", "Retries are now off"],
   "answer": 0,
   "why": "Idempotence needs `acks=all`. With no `enable.idempotence` in the config, the conflict turns it off. The lab test showed that the leader then tracks no producer. The ConfigException comes only when the config also says `enable.idempotence=true`."},
  {"q": "A producer has `batch.size=16384` and `linger.ms=50`. A burst of 1,000 records of 100 bytes comes in one millisecond, all for one partition. In the model of the lab, what does the sender do?",
   "options": ["It waits 50 ms, then sends 1 batch of 1,000 records", "It sends 1,000 requests of one record",
               "It waits 50 ms, then sends 7 batches", "It sends 6 full batches at once, and 22 records wait"],
   "answer": 3,
   "why": "163 records of 100 bytes fill a batch, and a full batch leaves without waiting for `linger.ms`. Only the last batch, which is not full, waits. The lab test `a burst fills batches to batch size and only the last one lingers` checks it."},
  {"q": "Your code catches a `TimeoutException` and calls `send()` again with the same payment. Idempotence is on, and the first attempt was written. What does the log hold?",
   "options": ["One copy: the idempotent producer sees the resend", "Two copies: the second send is a new record with a new sequence number",
               "One copy: the broker compares the values", "No copy: the broker removes the first record"],
   "answer": 1,
   "why": "Idempotence covers the retries of the producer itself. A new `send()` gets the next sequence number, so the leader appends it. The consumer drops the copy only with your own idempotency key."},
  {"q": "A team turns off idempotence and keeps 5 requests in flight. A request fails while the next four succeed, and the producer retries it. What can the consumer see?",
   "options": ["Each record once, in send order", "The retried records after the four later requests, and maybe twice",
               "An error that stops the consumer", "Nothing from the retried request"],
   "answer": 1,
   "why": "The docs of `retries` warn that the records of a retried batch can then come after a later batch. On the test Mac, `DeadlineDemo plain` wrote `pay-14`, `pay-13`, `pay-12`, `pay-11` after their first copies: 2 duplicates in a new order."}
 ],
 "terms": [
  {"term": "Record accumulator", "plain": "The buffer of the producer that holds the open batches of each partition."},
  {"term": "Sender thread", "plain": "The thread of the producer that sends the batches and completes the futures and callbacks."},
  {"term": "linger.ms", "plain": "How long a batch waits for more records before it may leave. 5 ms by default."},
  {"term": "delivery.timeout.ms", "plain": "The deadline of a record from `send()` to its outcome, retries included. 120,000 ms by default."},
  {"term": "acks", "plain": "When the leader answers: after each in-sync replica has the batch (`all`), after its own write (`1`), or never (`0`)."},
  {"term": "Idempotent producer", "plain": "A producer that numbers its batches, so the leader drops a retry of a batch that it wrote."},
  {"term": "Sequence number", "plain": "The number of a record of one producer on one partition: 0, 1, 2 and up."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Our producer has idempotence on, so a payment can never be in Kafka twice.\" Explain what idempotence stops, and two cases where a payment is still written twice.",
  "answer": "The idempotent producer numbers each batch with its producer id and a sequence number. The leader remembers the last five batches of each producer, so a retry of one of them is dropped, and retries keep their order. It does not stop two cases. Our code catches a TimeoutException and calls send again: that is a new record with a new number, and the first one can be in the log already. And a restarted service gets a new producer id, so the leader cannot match its records with the old ones. For both, the consumer must drop copies by our own idempotency key."
 },
 "deeper": {
  "minutes": 10,
  "body": "The producer docs give a rule for `request.timeout.ms`: keep it larger than `replica.lag.time.max.ms` of the brokers. With `acks=all`, a slow follower can hold an answer back for that long, and a shorter timeout only adds retries. The demos of this lesson use 2,000 ms only to show the freeze fast.\n\n`max.in.flight.requests.per.connection=1` keeps the order with no idempotence, at the price of one round trip for each batch. With idempotence, keep the default of 5."
 },
 "sources": [
  {"title": "Kafka 4.4: producer configs", "url": KDOCS},
  {"title": "Kafka 4.4: KafkaProducer", "url": JDOC},
  {"title": "Kafka 4.4 design: the idempotent producer and delivery semantics", "url": "https://kafka.apache.org/44/design/design/"}
 ]
}
out = ROOT / "content/lessons/msg-06.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/msg06_stage.py)
from msg06_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
