"""Lesson msg-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg02.py

The running example: the payments of the course in the Kafka topic `payments` with one partition: five records of
acct-17, acct-42 and acct-99, read by the consumer groups `ledger` and `fraud-check`. Each number and each output in
the text comes from a run on the test Mac (Apple M2 Max, Kafka 4.4.0 from labs/env/kafka.yml) or from a source that
the text names. The runs are listed in brief/retrofit/msg-02.md. The msg track is a pairs track (Java and Kotlin).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/kafka/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :kafka:demo -Pmain={main}"


def demo_pair(name):
    """A Try-it program of the lab in Java, with its Kotlin twin."""
    j = f"{lab}/demo/java/sfz/msg/l02/demo/{name}.java"
    k = f"{lab}/demo/kotlin/sfz/msg/l02/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j, "run": demo(f"sfz.msg.l02.demo.{name}"),
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": demo(f"sfz.msg.l02.demo.{name}Kt")}}


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


K = "https://kafka.apache.org/44/"
DESIGN = K + "design/design/"
JAVADOC = K + "javadoc/org/apache/kafka/clients/consumer/KafkaConsumer.html"

# ------------------------------------------------------------------ part 1 (the video "kafka-log" sits here)
S0 = """Keep each payment in a log, and let each reader keep one bookmark. Then a read deletes nothing, and a new reader can start at the first payment.

The broker of the lesson on queues deleted each message after its ack. That cost three things. A new program got no old payments. Nobody was able to read a day again after a bug fix. And two consumers on one queue booked the payments of one account out of order.

A log makes the other choice:

1. The producer adds each payment at the end of a list that only grows.
2. Each payment gets a number: its place in the list, from 0.
3. Each reader keeps one number: the place of the next payment that it wants.
4. A read changes nothing in the list.

So forty programs can read one copy at their own speed. A new program starts at 0. A replay moves one number back.

Kafka has its own names for the parts:

- A record is one message. It has a key (here the account), a value (the payment), a timestamp and optional headers.
- A broker is the Kafka server that keeps logs on its disk.
- A producer adds records, and a consumer reads them.
- A topic is the name, such as `payments`. Kafka keeps each topic as one or more partitions, and each partition is one log.

The topics of this lesson have one partition, so here a topic, a partition and a log are the same thing. The lesson on partitions and segments splits a topic.

This lesson uses Kafka 4.4.0 in KRaft mode, one broker, the version of `labs/env/kafka.yml`.

Next action: name one job in your own system that has to read old events again, and say where those events are now."""


def queue_side(s, x, y):
    for i, (t, h) in enumerate([("m1", "stone"), ("m2", "lilac"), ("m3", "lilac"), ("m4", "lilac")]):
        s.card(x + 30 + i * 68, y + 6, 58, 36, t, h)
    s.text(x + 59, y + 62, "deleted", "cap mute")
    s.card(x + 80, y + 84, 160, 40, "ledger acked m1", "mint")
    s.text(x + 160, y + 146, "a new reader starts at m2", "cap mute")


def log_side(s, x, y):
    for i in range(4):
        s.card(x + 30 + i * 68, y + 6, 58, 36, str(i), "lilac")
    s.text(x + 160, y + 62, "each record stays", "cap mute")
    s.card(x + 14, y + 84, 136, 40, "ledger: 4", "mint")
    s.card(x + 170, y + 84, 136, 40, "new reader: 0", "acc")
    s.text(x + 160, y + 146, "each reader keeps one number", "cap mute")


L0 = ("Two versions of four payments. In the queue, the ledger acked m1 and the broker deleted it, so a new reader starts "
      "at m2. In the log, records 0 to 3 stay. The ledger keeps the number 4, and a new reader keeps the number 0.")
FIG0 = figure(
    "A log keeps each record; each reader, a number",
    "The same four payments in a queue and in a log. A card in a row is one payment.",
    compare(L0, 156, ("Queue of a broker", queue_side), ("Log", log_side)),
    compare(L0, 156, ("Queue of a broker", queue_side), ("Log", log_side), wide=False),
    "The queue deletes after the ack (the lesson on queues and brokers). The log deletes only by retention, in part 4.")

# ------------------------------------------------------------------ part 2
S1 = """Each record gets an offset: its place in the partition, from 0. The broker gives it, and it never changes.

On the test Mac, the box added five payments with keys, and the console consumer printed them with offsets 0 to 4:

```text
Offset:0	acct-17	auth 40.00 EUR
Offset:1	acct-42	auth 12.50 EUR
Offset:2	acct-17	capture 40.00 EUR
Offset:3	acct-99	auth 300.00 EUR
Offset:4	acct-42	refund 12.50 EUR
```

A second run of the consumer printed the same five lines. The first read removed nothing.

The producer never picks the offset. It learns it from the reply of the broker:

```java
RecordMetadata md = producer.send(new ProducerRecord<>("payments", "acct-17", "auth 40.00 EUR")).get();
System.out.println(md.offset());                   // the broker chose this number
```

```kotlin
val md = producer.send(ProducerRecord("payments", "acct-17", "auth 40.00 EUR")).get()
println(md.offset())                               // the broker chose this number
```

`send` returns a future at once, and `get()` waits for the reply. Three rules make an offset a name for one record:

1. An offset never changes. Record 2 is the capture of `acct-17` for each reader, at each time.
2. Kafka does not use an offset again in a partition. After retention deletes old records, the next record still gets the next number.
3. Nothing is inserted or edited. A correction is a new record. That is why the refund is a record of its own.

The end offset is the offset that the next record gets: 5 here. Kafka tools call it the log end offset. Each offset below it exists.

You know this structure from the lesson on write-ahead logging: a database writes each change to a log before it changes a table. Programs that read the same log in the same order and apply each record the same way end in the same state.

Next action: run the box, and run the consumer command a second time."""


def log_wide():
    s = Svg(700, 132, "A partition with offsets 0 to 4: acct-17 auth, acct-42 auth, acct-17 capture, acct-99 auth, acct-42 "
                      "refund. The end offset 5 is the place of the next record.")
    rows = [("0", "acct-17", "auth"), ("1", "acct-42", "auth"), ("2", "acct-17", "capture"),
            ("3", "acct-99", "auth"), ("4", "acct-42", "refund")]
    for i, (o, k, v) in enumerate(rows):
        x = 14 + i * 114
        s.text(x + 52, 18, "offset " + o, "cap mute")
        s.card(x, 26, 104, 50, k, "lilac", sub=v)
    s.rect(14 + 5 * 114, 26, 104, 50, "card ghost")
    s.text(14 + 5 * 114 + 52, 18, "offset 5", "cap mute")
    s.card(14 + 5 * 114 - 2, 90, 108, 34, "end offset", "acc")
    return s.svg()


def log_phone():
    s = Svg(340, 300, "A partition with offsets 0 to 4 and the end offset 5, the place of the next record.")
    rows = [("0", "acct-17", "auth"), ("1", "acct-42", "auth"), ("2", "acct-17", "capture"),
            ("3", "acct-99", "auth"), ("4", "acct-42", "refund")]
    for i, (o, k, v) in enumerate(rows):
        y = 6 + i * 48
        s.text(20, y + 25, o, "lbl", "start")
        s.card(50, y, 270, 40, f"{k}  {v}", "lilac")
    s.text(20, 6 + 5 * 48 + 25, "5", "lbl", "start")
    s.card(50, 6 + 5 * 48, 270, 40, "end offset: the next record", "acc")
    return s.svg()


FIG1 = figure(
    "Offsets 0 to 4 are fixed; 5 is the next place",
    "The partition `payments-0` after the five payments of the box. A card is one record: the key and the start of the value.",
    log_wide(), log_phone(),
    "The output of the console consumer on the test Mac, Kafka 4.4.0.")

TRY1 = sh("inside the kafka container", r"""
cd /opt/kafka/bin
./kafka-topics.sh --bootstrap-server localhost:9092 --create --topic payments --partitions 1

printf 'acct-17:auth 40.00 EUR\nacct-42:auth 12.50 EUR\nacct-17:capture 40.00 EUR\nacct-99:auth 300.00 EUR\nacct-42:refund 12.50 EUR\n' \
  | ./kafka-console-producer.sh --bootstrap-server localhost:9092 --topic payments \
      --reader-property parse.key=true --reader-property key.separator=:

./kafka-console-consumer.sh --bootstrap-server localhost:9092 --topic payments --from-beginning \
  --max-messages 5 --formatter-property print.offset=true --formatter-property print.key=true
""")

# ------------------------------------------------------------------ part 3
S2 = """The state of a reader is one number for each partition: its position, the offset of the next record. To read from any place, set the position with `seek`.

The broker of the lesson on queues kept a state for each message: given to whom, acked or not, returned how often. A log needs less. Its records stay in a fixed order, so a reader that handled each record before offset 50 has the state 50. The Kafka design docs say it: the position of a consumer in each partition is a single integer.

A position in memory is lost at a restart. So consumers form a consumer group with a name, such as `ledger`, and the group saves its position in the topic `__consumer_offsets`. That save is a commit, and the saved number is the committed offset. The `KafkaConsumer` docs say that it must be the offset of the next record to read, not the last one done. One off, and each restart skips a record or repeats one. The lesson on consumers covers commits.

A reader does not need a group. It can take a partition with `assign` and set its position with `seek`:

```java
TopicPartition tp = new TopicPartition("payments", 0);
consumer.assign(List.of(tp));     // no group
consumer.seek(tp, 50);            // the next poll starts at offset 50
ConsumerRecords<String, String> batch = consumer.poll(Duration.ofMillis(500));
```

```kotlin
val tp = TopicPartition("payments", 0)
consumer.assign(listOf(tp))       // no group
consumer.seek(tp, 50)             // the next poll starts at offset 50
val batch = consumer.poll(Duration.ofMillis(500))
```

`poll` returns the records that arrived in the time that you gave it. That can be fewer than you want, or none on the first call. So the demo loops until it has 5 records.

On the test Mac, the demo added 100 records at offsets 0 to 99 and read offsets 50 to 54. The second run added offsets 100 to 199. Its read from 50 printed the same five records, with the time of the first run.

Next action: run the demo two times, and say what the second read from 50 prints before you run it."""


def fig2(wide):
    return sequence(
        "Sequence with two parties: the consumer assigns partition 0 and seeks to 50 in the client. It polls, and the broker "
        "returns records 50 to 54. The position is now 55.",
        [("Consumer", "sky"), (("Broker, payments-0", "Broker"), "lilac")],
        [("note", 0, ("assign, seek 50", "seek 50"), "sky", ("a number in the client", "in the client")),
         ("call", 0, 1, ("fetch from offset 50", "fetch from 50")),
         ("reply", 1, 0, ("records 50 to 54", "50 to 54")),
         ("note", 0, ("position = 55", "position 55"), "acc"),
         ("note", 1, ("records stay", "records stay"), "lilac")], wide=wide)


FIG2 = figure(
    "A read moves the position, and the log stays",
    "One read from offset 50, from the top to the bottom.",
    fig2(True), fig2(False),
    "`seek` sends nothing: the next `poll` fetches from the position. The Kafka design docs: a position is a single integer.")

# ------------------------------------------------------------------ part 4
S3 = """A read deletes nothing, so each consumer group gets each record. Only retention deletes, by age or by size, and it ignores the readers.

On the test Mac, a topic with no settings had `retention.ms=604800000`, which is 7 days, and `retention.bytes=-1`, no size limit. The lesson on partitions and segments shows how retention deletes whole files.

The ledger and the fraud check are two groups. Each one has its own committed offset, and neither one can move the other. On the test Mac, `ledger` read five records and `fraud-check` read two:

```text
GROUP        PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG
fraud-check  0          2               5               3
ledger       0          5               5               0
```

Lag is the end offset minus the committed offset. After one more payment, the end offset was 6, and the lags were 4 and 1. Then `fraud-check` read again with no `--from-beginning`, and it started at its committed offset, 2.

Four results follow:

- A slow group does not slow the producer or the other groups. It only gets more lag.
- A consumer that crashes starts at its last commit, and it handles again each record after that commit. That is at-least-once delivery, so a payment consumer needs an idempotency key.
- A replay is cheap: a new group starts at the oldest offset that is still kept.
- Order exists only inside one partition. Two partitions are two logs.

Keeping everything has a cost too. A record stays for the full retention, on each copy of the log, readable by each program with access to the topic. So do not write data to a topic that you cannot keep for days, such as full card numbers.

Next action: run the box, and write the two lags after the new payment before you read them."""


def lag_wide():
    s = Svg(700, 166, "A partition with offsets 0 to 5. The end offset is 6. The group fraud-check has committed offset 2, so its "
                      "lag is 4. The group ledger has committed offset 5, so its lag is 1.")
    for i in range(6):
        x = 89 + i * 76
        s.card(x, 64, 66, 36, str(i), "lilac")
    s.rect(89 + 6 * 76, 64, 66, 36, "card ghost")
    s.text(89 + 6 * 76 + 33, 120, "end 6", "cap mute")
    s.card(149, 6, 250, 32, "fraud-check: next 2, lag 4", "acc")
    s.line(89 + 2 * 76 + 33, 42, 89 + 2 * 76 + 33, 60, "ln", True)
    s.card(402, 128, 200, 32, "ledger: next 5, lag 1", "mint")
    s.line(89 + 5 * 76 + 33, 124, 89 + 5 * 76 + 33, 104, "ln", True)
    return s.svg()


def lag_phone():
    s = Svg(340, 176, "Offsets 0 to 5 and the end offset 6. fraud-check is at 2 with lag 4, ledger is at 5 with lag 1.")
    for i in range(6):
        s.card(10 + i * 46, 64, 40, 34, str(i), "lilac")
    s.rect(10 + 6 * 46, 64, 40, 34, "card ghost")
    s.text(306, 116, "end 6", "cap sm mute")
    s.card(10, 6, 250, 30, "fraud-check: next 2, lag 4", "acc")
    s.line(10 + 2 * 46 + 20, 38, 10 + 2 * 46 + 20, 60, "ln", True)
    s.card(130, 138, 200, 30, "ledger: next 5, lag 1", "mint")
    s.line(10 + 5 * 46 + 20, 134, 10 + 5 * 46 + 20, 102, "ln", True)
    return s.svg()


FIG3 = figure(
    "Two groups, two positions, one log",
    "The partition after the sixth payment. An arrow points at the next record of a group.",
    lag_wide(), lag_phone(),
    "`kafka-consumer-groups.sh --describe` on the test Mac, after the second block of the box.")

TRY3 = sh("inside the kafka container, in /opt/kafka/bin", r"""
B=localhost:9092
./kafka-console-consumer.sh --bootstrap-server $B --topic payments --group ledger --from-beginning --max-messages 5 > /dev/null 2>&1
./kafka-console-consumer.sh --bootstrap-server $B --topic payments --group fraud-check --from-beginning --max-messages 2 > /dev/null 2>&1
./kafka-consumer-groups.sh --bootstrap-server $B --describe --group ledger --group fraud-check

# one more payment, then look again
printf 'acct-17:refund 40.00 EUR\n' | ./kafka-console-producer.sh --bootstrap-server $B --topic payments \
  --reader-property parse.key=true --reader-property key.separator=:
./kafka-consumer-groups.sh --bootstrap-server $B --describe --group ledger --group fraud-check

# fraud-check again, without --from-beginning
./kafka-console-consumer.sh --bootstrap-server $B --topic payments --group fraud-check --max-messages 4 \
  --formatter-property print.offset=true --formatter-property print.key=true
""")

# ------------------------------------------------------------------ part 5
S4 = """An append goes at the end of one file, and a reader near the end reads recent data from memory. So one broker on a laptop took more than 400,000 records a second.

On the test Mac, `kafka-producer-perf-test.sh` sent 500,000 records of 200 bytes to a topic with one partition, three times. It reported 419,463, 556,793 and 634,518 records a second. Then `kafka-consumer-perf-test.sh` read the topic three times, at fetch rates of 1,185,275, 1,618,725 and 1,761,218 records a second. The tools ran inside the broker container, so no network was in the path. The rates change with the load of the computer: other programs ran at the same time.

The Kafka design docs give the reasons:

- Sequential writes are fast. The test disks of the docs were six 7200 rpm SATA disks in RAID 5. Linear writes gave about 600 MB/s, and random writes about 100 kB/s.
- Kafka uses the page cache of the kernel, not a cache of its own in the JVM heap. The docs add that the page cache stays warm after a restart of the broker.
- The producer sends records in batches, the broker appends a batch in one go, and the consumer fetches large chunks.
- The broker sends file data to the network with `sendfile`, with no copy through the JVM. With SSL the docs say that `sendfile` is not used.

The lesson on the page cache, writeback and fsync opened that cache. A consumer near the end reads data that the producer wrote seconds before. A consumer far behind reads old data from the disk, and it can push recent data out of the cache.

The box shows the file. On the test Mac, the partition `payments` was one file of 298 bytes. The five payments of the console producer were one batch, and the later refund was a batch of its own.

Next action: run the box, and find the two batches and their offsets."""

ROWS4 = [("append, run 1", 419463, "419,463", "sky"), ("append, run 2", 556793, "556,793", "sky"),
         ("append, run 3", 634518, "634,518", "sky"), ("read, run 1", 1185275, "1,185,275", "lilac"),
         ("read, run 2", 1618725, "1,618,725", "lilac"), ("read, run 3", 1761218, "1,761,218", "lilac")]
L4 = ("Bar chart of records a second on one broker: appends 419,463, 556,793 and 634,518; reads 1,185,275, 1,618,725 and "
      "1,761,218.")
FIG4 = figure(
    "One broker appended 400,000+ records a second",
    "Records of 200 bytes a second, one partition, three runs of each tool.",
    bars(ROWS4, 1800000, L4, 0), bars(ROWS4, 1800000, L4, 0, wide=False),
    "`kafka-producer-perf-test.sh` and `kafka-consumer-perf-test.sh` (fetch rate) inside the container on the test Mac. The rates change with the load.")

TRY4 = sh("inside the kafka container, in /opt/kafka/bin", r"""
ls -l /var/lib/kafka/data/payments-0/
./kafka-dump-log.sh --files /var/lib/kafka/data/payments-0/00000000000000000000.log --print-data-log
ls /var/lib/kafka/data/
""")

# ------------------------------------------------------------------ the record
UP = "docker compose -f env/kafka.yml up -d --wait"
EXEC = "docker compose -f env/kafka.yml exec kafka bash"
L = {
 "id": "msg-02",
 "format": 2,
 "title": "The log: Kafka's one big idea",
 "minutes": 55,
 "goal": "By the end, you can describe a Kafka partition as a log with fixed offsets, and read it from any offset. You can say why a read deletes nothing, and what deletes.",
 "before": [
  {"id": "msg-01", "idea": "A broker queue deletes a message after its ack, so a new reader cannot read old messages."},
  {"id": "store-06", "idea": "A database writes each change to a log before it changes a table, and the log can rebuild the table."}
 ],
 "warmup": {
  "q": "The group `ledger` read all five payments of `payments`. The group `fraud-check` read two. Then one more payment arrives. What is the lag of `fraud-check`?",
  "options": ["1", "3", "4", "0, because `ledger` already read the records"],
  "answer": 2,
  "why": "On the test Mac, the end offset became 6, and the committed offset of `fraud-check` stayed 2, so its lag was 4. The reads of `ledger` take nothing away from another group."
 },
 "sections": [
  {"h": "A log and a bookmark for each reader", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4 design", "url": DESIGN, "kind": "read"}]},
  {"h": "Each record gets a fixed offset", "body": S1, "figure": FIG1,
   "try": {"title": "Append five payments and read them", "minutes": 5,
    "steps": [f"From the `labs` folder, start one Kafka broker: `{UP}`.",
              f"Open a shell in the container: `{EXEC}`. Run the box.",
              "Write which offsets a second consumer run prints. Then run the consumer command again.",
              "Keep the broker and the shell open for the next boxes."],
    "code": TRY1,
    "expect": "```text\nCreated topic payments.\nThe consumer rebalance protocol (KIP-848) is production-ready! Set group.protocol=consumer to try it out. ...\nOffset:0\tacct-17\tauth 40.00 EUR\nOffset:1\tacct-42\tauth 12.50 EUR\nOffset:2\tacct-17\tcapture 40.00 EUR\nOffset:3\tacct-99\tauth 300.00 EUR\nOffset:4\tacct-42\trefund 12.50 EUR\nProcessed a total of 5 messages\n```\n\nThe second run prints the same five lines. The KIP-848 line is a notice of the Kafka 4.4 tools about the new group protocol (the lesson on consumer groups)."}},
  {"h": "A reader keeps one number", "body": S2, "figure": FIG2,
   "refs": [{"title": "KafkaConsumer (Kafka 4.4 javadoc)", "url": JAVADOC, "kind": "docs"}],
   "try": {"title": "Read from offset 50", "minutes": 4,
    "steps": ["Keep the broker of the box above. Read `ReadFromOffsetDemo.java` or its Kotlin twin.",
              "Run it from the `labs` folder with the command of the box.",
              "Write at which offsets the next 100 records land, and what the read from 50 prints. Then run it again."],
    "code": demo_pair("ReadFromOffsetDemo"),
    "expect": "The first run:\n\n```text\nappended 100 records at offsets 0..99\nreading from offset 50:\n  offset 50  key acct-1  value payment-50 sent at 17:21:19\n  offset 51  key acct-2  value payment-51 sent at 17:21:19\n  offset 52  key acct-3  value payment-52 sent at 17:21:19\n  offset 53  key acct-4  value payment-53 sent at 17:21:19\n  offset 54  key acct-5  value payment-54 sent at 17:21:19\nend offset of the partition: 100\n```\n\nThe second run prints `appended 100 records at offsets 100..199`, the same five records with the time of the first run, and `end offset of the partition: 200`. Your times are different."}},
  {"h": "A read deletes nothing", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 topic configs", "url": K + "configuration/topic-configs/", "kind": "docs"}],
   "try": {"title": "Two groups, two positions", "minutes": 4,
    "steps": ["In the container shell, run the first block: `ledger` reads five records and `fraud-check` reads two.",
              "Read CURRENT-OFFSET, LOG-END-OFFSET and LAG. Write the two lags after one more payment.",
              "Run the second and the third block. Note the first offset that `fraud-check` prints."],
    "code": TRY3,
    "expect": "Before the new payment (columns trimmed):\n\n```text\nGROUP           TOPIC           PARTITION  CURRENT-OFFSET  LOG-END-OFFSET  LAG\nfraud-check     payments        0          2               5               3\nledger          payments        0          5               5               0\n```\n\nAfter it, LOG-END-OFFSET is 6, and the lags are 4 and 1. The last command prints offsets 2, 3, 4 and 5. The tool also says that each group \"has no active members\", because the console consumers stopped."}},
  {"h": "Appends are fast at the end", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4 design: persistence and efficiency", "url": DESIGN, "kind": "read"}],
   "try": {"title": "Look at the log file", "minutes": 3,
    "steps": ["In the container shell, run the box. It lists the folder of the partition and prints its log file.",
              "Find the batches and the offsets in each one. Find `__consumer_offsets` in the last list.",
              "Leave the shell, and stop the broker from the `labs` folder: `docker compose -f env/kafka.yml down -v`."],
    "code": TRY4,
    "expect": "Output trimmed:\n\n```text\n-rw-r--r-- 1 appuser appuser 10485760 ... 00000000000000000000.index\n-rw-r--r-- 1 appuser appuser      298 ... 00000000000000000000.log\n-rw-r--r-- 1 appuser appuser 10485756 ... 00000000000000000000.timeindex\n...\nbaseOffset: 0 lastOffset: 4 count: 5 ... size: 207 ...\n| offset: 0 CreateTime: ... keySize: 7 valueSize: 14 ... key: acct-17 payload: auth 40.00 EUR\n...\nbaseOffset: 5 lastOffset: 5 count: 1 ... size: 91 ...\n| offset: 5 CreateTime: ... keySize: 7 valueSize: 16 ... key: acct-17 payload: refund 40.00 EUR\n```\n\nThe folder list shows `payments-0`, `payment-events-0`, `__consumer_offsets-0` to `__consumer_offsets-49` and `__cluster_metadata-0`. The committed offsets of the groups are records in a log too."}}
 ],
 "analogy": "Picture the café notebook by the till. Each sale goes on the next empty line, and nobody rubs a line out. The line number is the offset. Each person who reads the notebook keeps a bookmark: the accountant at line 5, the manager at line 2.\n\nThe manager reads three lines and moves the bookmark, and the bookmark of the accountant stays. A new accountant starts at line 0. The picture breaks in two places. A notebook gets full and stays, and Kafka deletes old pages by age. And a Kafka reader saves its bookmark in another log of the broker, not in its pocket.",
 "in_your_world": "You meet the log each time two services read the same events, such as the ledger and the fraud check. Run `kafka-consumer-groups.sh --describe` and look at LAG: a lag that grows means that the group reads slower than the producer writes. Check `retention.ms` of each topic. A replay of last month is possible only if the topic keeps a month.",
 "mistake": "The usual mistake is to think that a commit or a read deletes the record, as an ack does in a queue. Then teams make one topic for each reader and copy each event, or they fear that a new reader takes events from the old one. A record stays until retention deletes it. Give each new reader its own consumer group.",
 "compare": {
  "title": "Learn the offset of a new record in Java and Kotlin",
  "java": {"title": "Java", "src": "var record = new ProducerRecord<>(\"payments\", \"acct-17\", \"auth 40.00 EUR\");\nRecordMetadata md = producer.send(record).get();   // waits for the reply\nSystem.out.printf(\"partition %d, offset %d%n\", md.partition(), md.offset());"},
  "kotlin": {"title": "Kotlin", "src": "val record = ProducerRecord(\"payments\", \"acct-17\", \"auth 40.00 EUR\")\nval md = producer.send(record).get()               // waits for the reply\nprintln(\"partition ${md.partition()}, offset ${md.offset()}\")"},
  "note": "The two versions call the same Java client. Kotlin infers the types of `ProducerRecord`, so it needs no diamond `<>` and no `new`. Kotlin puts the values in the string with `${...}`, and Java uses `printf`. In each language, `get()` blocks until the broker replies with the partition and the offset that it gave the record."
 },
 "worked": {
  "title": "Read a partition again, up to a fixed end",
  "steps": [
   {"say": "An audit job must read partition 0 of `payments` again from offset 50 and stop at the end. But the end moves while you read. So ask for the end offset first.", "lang": "java",
    "code": "TopicPartition tp = new TopicPartition(\"payments\", 0);\nconsumer.assign(List.of(tp));\nlong stopAt = consumer.endOffsets(List.of(tp)).get(tp);   // the end, now",
    "alt_lang": "kotlin", "alt_code": "val tp = TopicPartition(\"payments\", 0)\nconsumer.assign(listOf(tp))\nval stopAt = consumer.endOffsets(listOf(tp)).getValue(tp)   // the end, now"},
   {"say": "Set the position. `seek` changes a number in the client only, and the next `poll` fetches from there.", "lang": "java",
    "code": "consumer.seek(tp, 50);", "alt_lang": "kotlin", "alt_code": "consumer.seek(tp, 50)"},
   {"say": "Read until the position reaches the fixed end. `position(tp)` is the offset of the next record. A record at `stopAt` or later came after the start: leave it for the next run. `reconcile` is the check of the job.", "lang": "java",
    "code": "while (consumer.position(tp) < stopAt) {\n    for (ConsumerRecord<String, String> r : consumer.poll(Duration.ofMillis(500)).records(tp)) {\n        if (r.offset() >= stopAt) break;   // came after the start\n        reconcile(r);\n    }\n}",
    "alt_lang": "kotlin", "alt_code": "while (consumer.position(tp) < stopAt) {\n    for (r in consumer.poll(Duration.ofMillis(500)).records(tp)) {\n        if (r.offset() >= stopAt) break    // came after the start\n        reconcile(r)\n    }\n}"},
   {"say": "The job has no `group.id` and no commit. If it crashes, run it again from 50. A job that must continue where it stopped needs a group and commits: the lesson on consumers.", "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Build a log in memory, then read a real one",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/msg/l02/MiniLog.kt", f"{lab}/main/java/sfz/msg/l02/OffsetReader.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 failed, because the stubs throw. The broker tests start Kafka with Testcontainers.",
   "In `MiniLog.kt`, write `endOffset`, `append` and `read`. Offsets start at 0 with no gaps, so the next offset is the number of records.",
   "Write `LogReader.poll` and `LogReader.seek`. The full state of a reader is `position`. Run the tests: the 8 tests of `MiniLogTest` pass.",
   "In `OffsetReader.java`, write `readFrom`: `assign`, `seek`, then a `poll` loop with a deadline that keeps at most `max` records.",
   "Run the tests until all 12 pass. `OffsetReaderTest` runs your code against a real Kafka broker."
  ],
  "hints": [
   "`records.subList(a, b)` is a view, not a copy. Wrap it with `.toList()`, so that a caller never sees later appends.",
   "In `readFrom`, the loop needs two exits: enough records, or the deadline. With no deadline, a read at the end never returns.",
   "If only the broker tests fail with a Docker error, start Docker Desktop. `MiniLogTest` needs no Docker."
  ],
  "done_when": "All 12 tests in `MiniLogTest` and `OffsetReaderTest` pass."
 },
 "drill": {
  "title": "Write the replay loop from memory",
  "minutes": 5,
  "prompt": "Close the lesson. Write `replay(consumer, topic, partition, from)`. It reads one partition from `from` up to the end offset at its start, and returns the values in order. No group and no commit. Then compare with the answer.",
  "answer": {"lang": "java", "src": "static List<String> replay(Consumer<String, String> consumer, String topic, int partition, long from) {\n    TopicPartition tp = new TopicPartition(topic, partition);\n    consumer.assign(List.of(tp));\n    long stopAt = consumer.endOffsets(List.of(tp)).get(tp);   // fix the end first\n    consumer.seek(tp, from);\n    List<String> values = new ArrayList<>();\n    while (consumer.position(tp) < stopAt) {\n        for (ConsumerRecord<String, String> r : consumer.poll(Duration.ofMillis(500)).records(tp)) {\n            if (r.offset() < stopAt) values.add(r.value());\n        }\n    }\n    return values;\n}",
             "alt": {"lang": "kotlin", "src": "fun replay(consumer: Consumer<String, String>, topic: String, partition: Int, from: Long): List<String> {\n    val tp = TopicPartition(topic, partition)\n    consumer.assign(listOf(tp))\n    val stopAt = consumer.endOffsets(listOf(tp)).getValue(tp)   // fix the end first\n    consumer.seek(tp, from)\n    val values = mutableListOf<String>()\n    while (consumer.position(tp) < stopAt) {\n        consumer.poll(Duration.ofMillis(500)).records(tp)\n            .filter { it.offset() < stopAt }\n            .mapTo(values) { it.value() }\n    }\n    return values\n}"}}
 },
 "recap": [
  "A log keeps each record and adds new ones at the end, and each reader keeps one number, so a read deletes nothing.",
  "The broker gives each record the next offset from 0, and an offset never changes and is never used again in a partition.",
  "The state of a reader is its position, the offset of the next record. A group commits it, and `seek` reads from any offset.",
  "Only retention deletes, by age or size, so each group gets each record and a slow group only builds lag.",
  "Appends go at the end of one file, and reads near the end come from the page cache. One broker took over 400,000 records a second."
 ],
 "quiz": [
  {"q": "A partition holds offsets 0 to 799. Retention deletes the oldest 300 records, and a producer sends one new record. Which offset does it get?",
   "options": ["300", "500", "800", "0"],
   "answer": 2,
   "why": "Kafka does not use an offset again. The next record gets the end offset, 800, whatever retention removed. 500 is the answer if you count the records that are left."},
  {"q": "The end offset of partition 0 is 1,250. Group A committed 1,200, group B 900 and group C 40. Which statement is true?",
   "options": ["Kafka can delete records 0 to 39 now, because each group read them", "The lag of group C is 1,210, and it does not slow groups A and B",
               "Kafka slows the producer until group C catches up", "The commit of group A hides records below 1,200 from the others"],
   "answer": 1,
   "why": "Lag is the end offset minus the committed offset: 1,250 minus 40 is 1,210. Groups do not share positions, and consumers do not slow producers. Retention, not the reads, decides when records go."},
  {"q": "Your code calls `assign`, then `seek(tp, 50)`, then one `poll(Duration.ofMillis(10))`. Offsets 50 to 99 exist, and the poll returns no records. What is the most likely reason?",
   "options": ["`seek` failed, and the position is 0", "The first fetch took longer than 10 ms, so poll again in a loop",
               "Another consumer deleted offsets 50 to 99", "`assign` works only with a `group.id`"],
   "answer": 1,
   "why": "`poll` returns what arrived in its time. On the first call, the client must find the broker and send its first fetch. So code polls in a loop until it has enough records or a deadline passes. The demo of part 3 does that."},
  {"q": "In the lesson on queues and brokers, a new program behind a fanout exchange got only new payments. A team on Kafka says: \"A new fraud model takes the payments away from the ledger.\" What do you say?",
   "options": ["Give the new program its own consumer group: each group reads each record", "Copy the topic to a second topic for the new program",
               "Put the new program in the group `ledger`", "Add a second partition first"],
   "answer": 0,
   "why": "A read deletes nothing in a log, and each group has its own position. A new group can start at the oldest offset that is kept. In the group `ledger`, the new program shares the partitions with the ledger and takes records from it.",
   "from": "msg-01"},
  {"q": "A batch job reads a topic from offsets of last month, and other consumers on the same broker get slower. Why?",
   "options": ["The batch job deletes the records that it reads", "Old data is not in the page cache, so the reads go to the disk and push recent data out",
               "Kafka gives a batch job a higher priority", "The job commits too often"],
   "answer": 1,
   "why": "A consumer near the end reads recent data from the page cache. Old data comes from the disk, and it takes the place of recent data in the cache, so the other readers miss the cache too."}
 ],
 "terms": [
  {"term": "Log", "plain": "A list of records in order that only grows at the end. Each Kafka partition is one."},
  {"term": "Offset", "plain": "The number of a record in one partition, given by the broker from 0. It never changes and is never used again."},
  {"term": "End offset", "plain": "The offset that the next record gets. Kafka tools call it the log end offset."},
  {"term": "Position", "plain": "The offset of the next record that a consumer reads, one number for each partition."},
  {"term": "Committed offset", "plain": "The position that a consumer group saved for a partition, in `__consumer_offsets`."},
  {"term": "Consumer group", "plain": "Consumers with one name that read a topic together, with one committed offset for each partition."},
  {"term": "Lag", "plain": "The end offset minus the committed offset: the records that a group still has to read."},
  {"term": "Retention", "plain": "The limit of a topic on age or size. Old data goes when it passes the limit, whoever read it."}
 ],
 "explain_back": {
  "prompt": "A colleague who used broker queues for years asks: \"When my consumer acks a Kafka message, where does the message go?\" Explain what occurs, and what decides when the record goes.",
  "answer": "It goes nowhere. In Kafka, the consumer group commits an offset: one number for each partition, the offset of the next record to read. The record stays in the log at the same offset, and each other group can still read it. Kafka deletes old records only by retention, by age (7 days by default) or by size. So a commit changes only where your group starts after a restart, and a replay is a move of that number back."
 },
 "deeper": {
  "minutes": 10,
  "body": "Jay Kreps wrote the essay \"The Log\" on the LinkedIn engineering blog. Its argument: a log puts all events in one order. Programs that apply the same log from the same start end in the same state. Not read in this session: read it for the full argument.\n\nTwo ideas from it come back in the course. A table is a log reduced to the newest value of each key. Log compaction keeps that newest value on disk (the lesson on partitions and segments). Change data capture turns the log of a database into Kafka records (the track on stream processing).\n\nAn offset is a number in a sequence, not a place in a file. Records have different sizes, so each log file has an index from offsets to byte positions. The next lessons open it."
 },
 "sources": [
  {"title": "Apache Kafka 4.4 documentation: Design", "url": DESIGN},
  {"title": "KafkaConsumer (Kafka 4.4 javadoc)", "url": JAVADOC},
  {"title": "Apache Kafka 4.4 documentation: Topic configs", "url": K + "configuration/topic-configs/"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg02_stage.py)
from msg02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
