"""Lesson msg-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg03.py

The running example: card authorizations in the topic `card-auths` (3 partitions), the topic `ledger` with 1 MiB
segments (400 records of 10,000 bytes), and the compacted topic `card-status`. Each number and each output in the text
comes from a run on the test Mac (Apple M2 Max, Kafka 4.4.0 from labs/env/kafka.yml) or from a source that the text
names. The runs are listed in brief/retrofit/msg-03.md. The msg track is a pairs track (Java and Kotlin).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, flow, compare, figure

lab = "labs/kafka/src"
K = "https://kafka.apache.org/44/"
TOPIC_CFG = K + "configuration/topic-configs/"
TIERED = K + "operations/tiered-storage/"
KIP1150 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-1150%3A+Diskless+Topics"


def sh(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """Split a topic into partitions, so that several consumers of one group can read it at the same time. Give records that must stay in order the same key.

The lesson on the log built one log. One log for a full topic has two limits:

1. Inside a consumer group, one log has one reader at a time. Two members cannot share one position.
2. One log is one set of files on one broker, so one broker takes each write of the topic.

So Kafka splits a topic into partitions. Each partition is a full log of its own: its offsets start at 0, and each group has its own position in it. With 6 partitions, six consumers of one group each read one partition. Partitions can also be on different brokers, as the lesson on the cluster shows.

The split breaks the single order. Offset 10 of partition 0 and offset 10 of partition 2 have no order between them. For payments that matters: the capture of a card must not come before its authorization.

The fix is the key. The producer hashes the key, and the hash picks the partition. The same key always gives the same hash, so each record of one card goes to one partition and stays in order there. The lesson on splitting data used the same idea for databases. The lesson on producers gives the details, also for records with no key.

On the test Mac, the box wrote six authorizations for three cards to a topic with 3 partitions. The three records of `card-1` went to partition 2, in their order. `card-2` and `card-3` both went to partition 1, and partition 0 got nothing. The keys are hashed, not dealt in turn. Each partition counted its offsets from 0.

Next action: run the box, and write which partition each card goes to before you read the output."""


def parts_wide():
    s = Svg(700, 170, "The topic card-auths with three partitions. Partition 0 is empty. Partition 1 holds card-2 at offset 0, "
                      "card-3 at offset 1 and card-2 at offset 2. Partition 2 holds card-1 at offsets 0, 1 and 2.")
    rows = [("partition 0", []), ("partition 1", [("card-2", "lilac"), ("card-3", "lilac"), ("card-2", "lilac")]),
            ("partition 2", [("card-1", "acc"), ("card-1", "lilac"), ("card-1", "lilac")])]
    for i, (name, recs) in enumerate(rows):
        y = 10 + i * 54
        s.text(96, y + 26, name, "lbl", "start")
        for j, (k, h) in enumerate(recs):
            s.card(226 + j * 130, y, 118, 42, k, h, sub=f"offset {j}")
        if not recs:
            s.text(226, y + 26, "no record: no key hashed here", "cap mute", "start")
    return s.svg()


def parts_phone():
    s = Svg(340, 218, "Partition 0 is empty. Partition 1: card-2, card-3, card-2. Partition 2: card-1 three times.")
    rows = [("partition 0", []), ("partition 1", [("card-2", "lilac"), ("card-3", "lilac"), ("card-2", "lilac")]),
            ("partition 2", [("card-1", "acc"), ("card-1", "lilac"), ("card-1", "lilac")])]
    for i, (name, recs) in enumerate(rows):
        y = 6 + i * 72
        s.text(10, y + 14, name, "lbl", "start")
        for j, (k, h) in enumerate(recs):
            s.card(10 + j * 108, y + 22, 100, 42, k, h, sub=f"offset {j}")
        if not recs:
            s.text(10, y + 42, "no record", "cap mute", "start")
    return s.svg()


FIG0 = figure(
    "Each card stays in one partition, in order",
    "The topic `card-auths` after six authorizations. A card is one record: its key and its offset.",
    parts_wide(), parts_phone(),
    "The box on the test Mac, Kafka 4.4.0. The hash of the key picked the partition.")

TRY0 = sh("inside the kafka container", r"""
cd /opt/kafka/bin
B=localhost:9092
./kafka-topics.sh --bootstrap-server $B --create --topic card-auths --partitions 3

printf 'card-1:auth 10.00\ncard-2:auth 25.00\ncard-3:auth 7.50\ncard-1:auth 3.20\ncard-2:auth 99.00\ncard-1:auth 1.00\n' \
  | ./kafka-console-producer.sh --bootstrap-server $B --topic card-auths \
      --reader-property parse.key=true --reader-property key.separator=:

./kafka-console-consumer.sh --bootstrap-server $B --topic card-auths --from-beginning --max-messages 6 \
  --formatter-property print.partition=true --formatter-property print.offset=true --formatter-property print.key=true

ls -d /var/lib/kafka/data/card-auths-*
""")

# ------------------------------------------------------------------ part 2 (the video "segments-compaction" sits here)
S1 = """A partition is a chain of files called segments. Only the newest one, the active segment, takes new records, so a delete of old data is a delete of old files.

A file system cuts a file cheaply at its end, not at its start. So one big file for each partition makes the delete of old records a copy of the rest. Kafka cuts the log into segments instead. When the active segment is full, the broker closes it and opens a new one: it rolls the segment. A closed segment never changes again.

Each segment has the name of its base offset, the offset of its first record, with zeros to 20 digits. To read offset 230, the broker takes the segment with the largest base offset at or below 230.

Next to each `.log` file is an `.index` file that maps offsets to byte positions in the `.log` file. It is sparse: the default `index.interval.bytes` is 4096, one entry for each 4,096 bytes of data, not one for each record. So the broker looks up the nearest entry and reads forward a short way. A `.timeindex` file maps times to offsets in the same way.

Two topic settings roll the active segment. On the test Mac, the defaults were:

| Setting | Default | The segment rolls when |
|---|---|---|
| `segment.bytes` | 1073741824 (1 GiB) | the next batch makes the file too big |
| `segment.ms` | 604800000 (7 days) | the segment is older than that at a new record |

The smallest `segment.bytes` that Kafka 4.4.0 accepts is 1048576 (1 MiB). A value of 1000 failed with `Value must be at least 1048576`.

On the test Mac, the box wrote 400 records of 10,000 bytes to a topic with 1 MiB segments. The partition had four `.log` files: `...000.log`, `...104.log` and `...208.log` of 1,047,488 bytes each, and the active `...312.log` of 886,336 bytes. So 104 records fit in a closed segment, and the 105th rolled it.

Next action: run the box, and say how many `.log` files you expect before you list them."""


def seg_wide():
    s = Svg(700, 120, "The partition ledger-0 as four segment files: 0 with offsets 0 to 103, 104 with 104 to 207, 208 with 208 "
                      "to 311, all closed, and the active segment 312 with offsets 312 to 399.")
    segs = [("...000.log", "offsets 0 to 103", "lilac"), ("...104.log", "104 to 207", "lilac"),
            ("...208.log", "208 to 311", "lilac"), ("...312.log", "312 to 399", "acc")]
    for i, (n, sub, h) in enumerate(segs):
        x = 14 + i * 172
        s.card(x, 26, 156, 50, n, h, sub=sub)
        s.text(x + 78, 18, "active" if h == "acc" else "closed", "cap mute")
        if i:
            s.line(x - 14, 51, x - 4, 51, "ln", True)
    s.text(350, 106, "new records go only into the active segment", "cap mute")
    return s.svg()


def seg_phone():
    s = Svg(340, 268, "Four segment files: 0, 104 and 208 closed, and the active segment 312.")
    segs = [("...000.log", "offsets 0 to 103, closed", "lilac"), ("...104.log", "104 to 207, closed", "lilac"),
            ("...208.log", "208 to 311, closed", "lilac"), ("...312.log", "312 to 399, active", "acc")]
    for i, (n, sub, h) in enumerate(segs):
        y = 6 + i * 64
        s.card(40, y, 260, 46, n, h, sub=sub)
        if i:
            s.line(170, y - 16, 170, y - 4, "ln", True)
    return s.svg()


FIG1 = figure(
    "A partition is four files, and only one grows",
    "The partition `ledger-0` after 400 records of 10,000 bytes, with 1 MiB segments. A card is one `.log` file.",
    seg_wide(), seg_phone(),
    "`ls -l` in the box on the test Mac. Each `.log` file has its `.index` and `.timeindex` next to it.")

TRY1 = sh("inside the kafka container, in /opt/kafka/bin", r"""
B=localhost:9092
./kafka-topics.sh --bootstrap-server $B --create --topic ledger --partitions 1 --config segment.bytes=1048576

./kafka-producer-perf-test.sh --topic ledger --num-records 400 --record-size 10000 --throughput -1 \
  --command-property bootstrap.servers=$B

ls -l /var/lib/kafka/data/ledger-0/ | grep '\.log'
./kafka-get-offsets.sh --bootstrap-server $B --topic ledger --time earliest
./kafka-get-offsets.sh --bootstrap-server $B --topic ledger --time latest
""")

# ------------------------------------------------------------------ part 3
S2 = """Retention deletes a whole segment, and only when its newest record is past the limit. So records can live longer than `retention.ms`, and the earliest offset jumps.

A topic with `cleanup.policy=delete`, the default, has two limits. `retention.ms` (7 days on the test Mac) caps the age. `retention.bytes` (-1, no limit) caps the size of each partition.

The broker deletes files, not records. So a segment goes only when each record in it can go, which means when its newest record is too old. The broker log on the test Mac said it: a delete "due to log retention time 1000ms breach based on the largest record timestamp". For size, the broker deletes the oldest segments while the partition stays at or above `retention.bytes`.

On the test Mac, the box capped `ledger` at 2,500,000 bytes. After the next check, the earliest offset was 104, and `...000.log` was renamed to `...000.log.deleted`. The broker log said: "Log size after deletion will be 2981312". A second delete leaves less than the cap, so it stopped there.

Then `retention.ms=1000` made each record too old. The broker rolled a new, empty `...400.log` and deleted the rest. The earliest and the latest offsets were both 400.

Three results surprise people:

1. Records live longer than `retention.ms`. On a quiet topic, a segment rolls only after `segment.ms`, 7 days, and then waits until its newest record is 7 days old. So the oldest records can stay for about 14 days.
2. The earliest offset jumps by a full segment, 104 records here. A group whose committed offset points into deleted data gets an out-of-range error, and `auto.offset.reset` decides the next step. Not measured in this lesson: the lesson on consumers runs it.
3. A delete is lazy. The file first gets the end `.deleted`, and the broker removes it after `file.delete.delay.ms`, 60000 by default.

Next action: run the box, and write the earliest offset after the cap before you read it."""


def ret_before(s, x, y):
    for i, n in enumerate(["0", "104", "208", "312"]):
        s.card(x + 8 + i * 77, y + 10, 70, 40, n, "lilac")
    s.text(x + 160, y + 76, "4 segments, 4,028,800 bytes", "cap mute")
    s.text(x + 160, y + 98, "earliest offset 0", "lbl")


def ret_after(s, x, y):
    s.rect(x + 8, y + 10, 70, 40, "card ghost")
    s.text(x + 43, y + 35, "0", "cap mute")
    for i, n in enumerate(["104", "208", "312"]):
        s.card(x + 8 + (i + 1) * 77, y + 10, 70, 40, n, "lilac")
    s.text(x + 160, y + 76, "3 segments, 2,981,312 bytes", "cap mute")
    s.card(x + 70, y + 84, 180, 30, "earliest offset 104", "acc")


L2 = ("Two versions of the partition ledger-0. Before the cap, four segments with base offsets 0, 104, 208 and 312, and the "
      "earliest offset 0. After retention.bytes 2,500,000, segment 0 is deleted, three segments stay, and the earliest offset is 104.")
FIG2 = figure(
    "Retention drops segment 0; earliest is now 104",
    "The partition `ledger-0` before and after `retention.bytes=2500000`. A card is one segment, named by its base offset.",
    compare(L2, 122, ("Before the cap", ret_before), ("After the next check", ret_after)),
    compare(L2, 122, ("Before the cap", ret_before), ("After the next check", ret_after), wide=False),
    "The box and the broker log on the test Mac. The bytes before are the sum of the four files of part 2.")

TRY2 = sh("inside the kafka container, in /opt/kafka/bin", r"""
B=localhost:9092
# 1. cap the partition at 2,500,000 bytes
./kafka-configs.sh --bootstrap-server $B --alter --entity-type topics --entity-name ledger --add-config retention.bytes=2500000
sleep 15
./kafka-get-offsets.sh --bootstrap-server $B --topic ledger --time earliest
ls /var/lib/kafka/data/ledger-0/ | grep '\.log'

# 2. now let every record expire
./kafka-configs.sh --bootstrap-server $B --alter --entity-type topics --entity-name ledger --add-config retention.ms=1000
sleep 15
./kafka-get-offsets.sh --bootstrap-server $B --topic ledger --time earliest
./kafka-get-offsets.sh --bootstrap-server $B --topic ledger --time latest
ls /var/lib/kafka/data/ledger-0/ | grep '\.log'
""")

# ------------------------------------------------------------------ part 4
S3 = """Set `cleanup.policy=compact` on a topic that holds a state, and the broker keeps at least the last record of each key. A record with a null value, a tombstone, deletes a key.

A topic `card-status` holds the status of each card: active, frozen or closed. Programs read it from the start to build a map from card to status. Retention by age is wrong here: a card with no change for three weeks drops out after 7 days. Keeping everything is wrong too: a rebuild reads years of history to keep one line for each card.

The log cleaner, a background job of the broker, compacts the topic. It starts on a partition when the share of uncleaned data passes `min.cleanable.dirty.ratio`, 0.5 by default. It finds the last offset of each key and copies the closed segments with only those records. Three rules hold:

- Offsets do not change, so a compacted partition has gaps.
- The order does not change.
- The cleaner never touches the active segment.

To delete a key, write a tombstone:

```java
producer.send(new ProducerRecord<>("card-status", "card-2", null));   // tombstone: card-2 is gone
```

```kotlin
producer.send(ProducerRecord<String, String?>("card-status", "card-2", null))   // tombstone: card-2 is gone
```

The cleaner keeps the tombstone for `delete.retention.ms`, 86400000 (one day) by default. A consumer that reads in that time sees the delete.

On the test Mac, the box wrote six updates that end with a tombstone for `card-2`. Then it waited for the segment to roll, and read the topic. Offsets 0, 1 and 2 were gone, because a later record of the same key replaced each one. Offsets 3 (`card-3 active`), 4 (`card-1 active`) and 5 (the tombstone of `card-2`) stayed, with their old offsets. In the dump, the batch had `deleteHorizonMs` one day after its records.

Next action: run the box, and write which offsets stay before you read the output."""


def comp_before(s, x, y):
    recs = [("0", "card-1 active"), ("1", "card-2 active"), ("2", "card-1 frozen"),
            ("3", "card-3 active"), ("4", "card-1 active"), ("5", "card-2 null")]
    for i, (o, t) in enumerate(recs):
        s.text(x + 30, y + 18 + i * 26, o, "lbl")
        s.text(x + 60, y + 18 + i * 26, t, "lbl", "start")


def comp_after(s, x, y):
    recs = [("3", "card-3 active", None), ("4", "card-1 active", None), ("5", "card-2 null", "kept 1 day")]
    for i in range(3):
        s.text(x + 30, y + 18 + i * 26, str(i), "cap mute")
        s.text(x + 60, y + 18 + i * 26, "gone", "cap mute", "start")
    for i, (o, t, sub) in enumerate(recs):
        yy = y + 18 + (i + 3) * 26
        s.text(x + 30, yy, o, "lbl")
        if sub:
            s.card(x + 56, yy - 17, 250, 24, t + ": " + sub, "acc")
        else:
            s.text(x + 60, yy, t, "lbl", "start")


L3 = ("Two versions of the closed segment of card-status. Before compaction: offsets 0 to 5 with card-1 active, card-2 "
      "active, card-1 frozen, card-3 active, card-1 active and a null for card-2. After: offsets 0 to 2 are gone, and 3, 4 "
      "and 5 stay with their offsets. The tombstone for card-2 stays for one day.")
FIG3 = figure(
    "Compaction keeps the last record of each key",
    "The first segment of `card-status` before and after the cleaner. A line is one record: its offset, key and value.",
    compare(L3, 166, ("Before the cleaner", comp_before), ("After the cleaner", comp_after)),
    compare(L3, 166, ("Before the cleaner", comp_before), ("After the cleaner", comp_after), wide=False),
    "The consumer output and `kafka-dump-log.sh` on the test Mac. Offset 6 (`card-4`) is in the active segment.")

TRY3 = sh("inside the kafka container, in /opt/kafka/bin", r"""
B=localhost:9092
./kafka-topics.sh --bootstrap-server $B --create --topic card-status \
  --config cleanup.policy=compact --config segment.ms=5000 --config min.cleanable.dirty.ratio=0.01

printf 'card-1:active\ncard-2:active\ncard-1:frozen\ncard-3:active\ncard-1:active\ncard-2:NULL\n' \
  | ./kafka-console-producer.sh --bootstrap-server $B --topic card-status \
      --reader-property parse.key=true --reader-property key.separator=: --reader-property null.marker=NULL
sleep 6
# one more record: it rolls the first segment, which can now be compacted
printf 'card-4:active\n' | ./kafka-console-producer.sh --bootstrap-server $B --topic card-status \
  --reader-property parse.key=true --reader-property key.separator=:
sleep 6

./kafka-console-consumer.sh --bootstrap-server $B --topic card-status --from-beginning --max-messages 4 \
  --formatter-property print.offset=true --formatter-property print.key=true
./kafka-dump-log.sh --files /var/lib/kafka/data/card-status-0/00000000000000000000.log --print-data-log
""")

# ------------------------------------------------------------------ part 5
S4 = """A closed segment never changes, so it can move to object storage. Tiered storage does that for old segments, and diskless topics also take the writes off the broker disks.

Not measured: Kafka gives no remote storage plugin, and the lab has none. The facts of this part come from the Kafka 4.4 docs on tiered storage and from KIP-1150, read for this lesson.

Tiered storage works with two tiers. The local tier is the disk of the broker. The remote tier is a system such as S3 or HDFS. The docs give these rules:

1. The broker turns it on with `remote.log.storage.system.enable=true`, and a topic with `remote.storage.enable`. Both are off by default.
2. Kafka has no `RemoteStorageManager` of its own. You add a plugin for your object store.
3. The broker copies each closed segment to the remote tier when it is ready. The active segment stays local.
4. `local.retention.ms` and `local.retention.bytes` say how much data stays on the local disk. On the test Mac both were -2: the same as `retention.ms` and `retention.bytes`. `retention.ms` still decides when a record is gone from both tiers.
5. Compacted topics are not supported.

A consumer that reads an old offset gets it from the remote tier. The broker disks then hold only recent data, so a new broker takes less data.

Tiered storage leaves the writes as they are: each write still goes to the disks of the replicas, which the lesson on the cluster opens. KIP-1150, diskless topics, is accepted. A diskless topic keeps its data in object storage, and the brokers use their disks mainly as a cache. The KIP says that this removes the traffic between zones of a cloud region that replication causes. The KIP page names no release.

Next action: run `kafka-configs.sh --describe --all` on one topic of your own, and read `remote.storage.enable` and `local.retention.ms`."""


def fig4(wide):
    return flow("Flow in four stages: the active segment on the local disk takes new records. When it rolls, it is a closed "
                "segment on the local disk. The broker copies it to the remote store. After local retention, only the "
                "remote copy stays, until retention.ms deletes it.",
                [("active segment", ("local disk", "local, takes writes"), "lilac"),
                 ("closed segment", ("local disk", "local, never changes"), "lilac"),
                 (("in remote tier", "copied to the remote tier"), ("S3 or HDFS", "a RemoteStorageManager plugin"), "acc"),
                 (("remote only", "only the remote copy"), ("local copy gone", "until retention.ms"), "stone")], wide=wide)


FIG4 = figure(
    "A closed segment moves to the remote tier",
    "The states of one segment with tiered storage on, from left to right.",
    fig4(True), fig4(False),
    "From the Kafka 4.4 docs on tiered storage. Not measured: the lab has no remote storage plugin.")

# ------------------------------------------------------------------ the record
UP = "docker compose -f env/kafka.yml up -d --wait"
EXEC = "docker compose -f env/kafka.yml exec kafka bash"
L = {
 "id": "msg-03",
 "format": 2,
 "title": "Partitions and segments on disk: retention and compaction",
 "minutes": 55,
 "goal": "By the end, you can say why a topic has partitions and a partition has segments. You can predict what retention deletes and what compaction keeps, and say how old segments leave the broker.",
 "before": [
  {"id": "msg-02", "idea": "A partition is a log: records with fixed offsets, and each reader keeps one position."},
  {"id": "shard-01", "idea": "A hash of the key picks the shard, so the same key always goes to the same place."}
 ],
 "warmup": {
  "q": "A partition has four segments of 104 records each, the last one active. You set `retention.bytes` so that the partition must drop about one segment. What is the earliest offset after the next check?",
  "options": ["1, because Kafka deletes the oldest record first", "104", "The same as before, because the active segment is never deleted", "0, because a size limit never deletes data"],
  "answer": 1,
  "why": "On the test Mac, the earliest offset jumped from 0 to 104: the broker deleted the full first segment, not single records. A second delete leaves less than the limit, so it stopped."
 },
 "sections": [
  {"h": "Partitions: logs side by side", "body": S0, "figure": FIG0,
   "try": {"title": "Three partitions, three logs", "minutes": 4,
    "steps": [f"From the `labs` folder, start the broker: `{UP}`. Open a shell: `{EXEC}`.",
              "Write which partition you expect for each card. Then run the box.",
              "Find the folder of each partition in the last list. Keep the shell open."],
    "code": TRY0,
    "expect": "```text\nPartition:2\tOffset:0\tcard-1\tauth 10.00\nPartition:2\tOffset:1\tcard-1\tauth 3.20\nPartition:2\tOffset:2\tcard-1\tauth 1.00\nPartition:1\tOffset:0\tcard-2\tauth 25.00\nPartition:1\tOffset:1\tcard-3\tauth 7.50\nPartition:1\tOffset:2\tcard-2\tauth 99.00\n/var/lib/kafka/data/card-auths-0\n/var/lib/kafka/data/card-auths-1\n/var/lib/kafka/data/card-auths-2\n```\n\nThe hash gives the same partitions each time. The two partitions can print in the other order. The KIP-848 notice of the tools is left out."}},
  {"h": "A partition is a chain of segments", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kafka 4.4 topic configs", "url": TOPIC_CFG, "kind": "docs"}],
   "try": {"title": "Watch segments roll", "minutes": 4,
    "steps": ["In the container shell, read the box. It makes a topic with the smallest segment size, 1 MiB, and writes about 4 MB.",
              "Write how many `.log` files you expect, and where each one starts.",
              "Run the box."],
    "code": TRY1,
    "expect": "```text\n400 records sent, 1212.121212 records/sec (11.56 MB/sec), 84.79 ms avg latency, ...\n-rw-r--r-- 1 appuser appuser  1047488 ... 00000000000000000000.log\n-rw-r--r-- 1 appuser appuser  1047488 ... 00000000000000000104.log\n-rw-r--r-- 1 appuser appuser  1047488 ... 00000000000000000208.log\n-rw-r--r-- 1 appuser appuser   886336 ... 00000000000000000312.log\nledger:0:0\nledger:0:400\n```\n\nThree closed segments of 104 records and the active one with the last 88. A second run on the test Mac reported 1,503 records a second: the rate changes with the computer and its load. `kafka-get-offsets.sh` prints `topic:partition:offset`."}},
  {"h": "Retention deletes whole segments", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kafka 4.4 topic configs: retention.ms, retention.bytes, file.delete.delay.ms", "url": TOPIC_CFG, "kind": "docs"}],
   "try": {"title": "Make retention delete segments", "minutes": 4,
    "steps": ["Keep the topic `ledger` of the box above. The first block caps the partition at 2,500,000 bytes.",
              "Write the earliest offset after the cap. Then run the first block.",
              "Write the earliest and the latest offset after `retention.ms=1000`. Then run the second block."],
    "code": TRY2,
    "expect": "```text\nCompleted updating config for topic ledger.\nledger:0:104\n00000000000000000000.log.deleted\n00000000000000000104.log\n00000000000000000208.log\n00000000000000000312.log\nCompleted updating config for topic ledger.\nledger:0:400\nledger:0:400\n00000000000000000104.log.deleted\n00000000000000000208.log.deleted\n00000000000000000312.log.deleted\n00000000000000000400.log\n```\n\nThe partition is empty, and the next record still gets offset 400. On the test Mac, a wait of 6 seconds was too short for the first block one time. The check runs each 5 seconds on the lab broker, and the change takes time to arrive. So the box waits 15 seconds."}},
  {"h": "Compaction keeps the last value", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 design: log compaction", "url": K + "design/design/", "kind": "read"}],
   "try": {"title": "Compact a card-status topic", "minutes": 4,
    "steps": ["In the container shell, read the box. `null.marker` turns the text `NULL` into a null value: a tombstone.",
              "Write which offsets stay after the cleaner. Then run the box.",
              "Leave the shell, and stop the broker from the `labs` folder: `docker compose -f env/kafka.yml down -v`."],
    "code": TRY3,
    "expect": "```text\nOffset:3\tcard-3\tactive\nOffset:4\tcard-1\tactive\nOffset:5\tcard-2\tnull\nOffset:6\tcard-4\tactive\n```\n\nAnd from the dump (trimmed):\n\n```text\nbaseOffset: 0 lastOffset: 5 count: 3 ... deleteHorizonMs: OptionalLong[1797874216009] ...\n| offset: 3 ... key: card-3 payload: active\n| offset: 4 ... key: card-1 payload: active\n| offset: 5 ... keySize: 6 valueSize: -1 ... key: card-2\n```\n\n`valueSize: -1` is the tombstone. If you still see the six old records, the cleaner did not run yet: wait some seconds and read again."}},
  {"h": "Old segments off the broker", "body": S4, "figure": FIG4,
   "refs": [{"title": "Kafka 4.4: tiered storage", "url": TIERED, "kind": "docs"},
            {"title": "KIP-1150: Diskless Topics", "url": KIP1150, "kind": "read"}]}
 ],
 "analogy": "Picture the café notebook by the till, now with several notebooks. Each notebook takes the sales of some customers, so one customer is always in one notebook: a partition. A full notebook goes on the shelf, and nobody writes in it again: a closed segment. Each Monday the owner throws out each notebook whose last line is over a week old, so an older line can stay longer: retention.\n\nFor the list of card statuses, she copies only the newest line of each card into a new notebook: compaction. The picture breaks in two places. Kafka keeps the old line numbers after the copy. And it can send a full notebook to a store in another town and still read it.",
 "in_your_world": "Check three settings on the topics that you own: `retention.ms`, `segment.ms` and `cleanup.policy`. A topic that must delete data soon after a limit, for example for privacy, needs segments that roll often. A topic that holds a state, such as the status of each card, needs compaction. And a consumer that falls behind retention loses data: check its `auto.offset.reset`.",
 "mistake": "The usual mistake is to think that `retention.ms=604800000` deletes each record after 7 days. The broker deletes a segment only when its newest record is past the limit, so on a quiet topic records can stay about 14 days. If the limit must hold closely, set `segment.ms` lower, for example 6 hours.",
 "compare": {
  "title": "Write a tombstone in Java and Kotlin",
  "java": {"title": "Java", "src": "// the value is null: compaction deletes the older values of card-2\nproducer.send(new ProducerRecord<>(\"card-status\", \"card-2\", null)).get();"},
  "kotlin": {"title": "Kotlin", "src": "// the value is null: compaction deletes the older values of card-2\nproducer.send(ProducerRecord<String, String?>(\"card-status\", \"card-2\", null)).get()"},
  "note": "Java infers the types with `<>` and accepts `null` for any object. Kotlin cannot infer the value type from `null` alone, so it names the types, and `String?` says that the value can be null. The two make the same record: a key with no value, which the cleaner keeps for `delete.retention.ms` and then deletes."
 },
 "worked": {
  "title": "How long can a record stay?",
  "steps": [
   {"say": "Take a quiet topic with the defaults of the test Mac: `segment.bytes` 1 GiB, `segment.ms` 7 days, `retention.ms` 7 days. A record arrives at the start of a new segment.", "lang": "text",
    "code": "day 0    record r goes into the new active segment S\nday 0-7  few records: S never reaches 1 GiB"},
   {"say": "The segment rolls on `segment.ms`, at the first record after 7 days. At that moment its newest record is only some hours old, or less.", "lang": "text",
    "code": "day 7    a new record arrives: S is older than segment.ms, so S rolls\n         the newest record of S is from just before day 7"},
   {"say": "Retention deletes S when its newest record is older than `retention.ms`. So r stays until about day 14.", "lang": "text",
    "code": "day 14   the newest record of S passes 7 days: S is deleted, with r\nr lived about 14 days, not 7"},
   {"say": "To keep r close to 7 days, roll more often. With `segment.ms` set to 6 hours, r stays at most about 7 days and 6 hours.", "lang": "text",
    "code": "segment.ms = 21600000   ->  r stays at most about 7 days + 6 hours"}
  ]
 },
 "lab": {
  "title": "Model segments, retention and compaction",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/msg/l03/SegmentedLog.kt", f"{lab}/main/java/sfz/msg/l03/Compaction.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 14 of 16 failed. The 2 tests of `RetentionOnBrokerTest` pass with no code from you: they show a real broker that deletes whole segments.",
   "In `SegmentedLog.kt`, write `append`: roll to a new `Segment(endOffset)` when the active segment has records and the new one does not fit, then add it.",
   "Write `deleteExpired`: remove expired segments from the oldest, and stop at the first live one. Never leave zero segments. Run the tests: `SegmentedLogTest` passes.",
   "In `Compaction.java`, write `compact`. One pass finds the last offset of each key, and one pass copies the survivors in order. Drop tombstones older than `deleteRetentionMs`.",
   "Run the tests until all 16 pass."
  ],
  "hints": [
   "Roll before you append: the size check uses the new record. An empty segment takes any record, however big.",
   "A segment is expired when its newest record is older than the limit, not its oldest.",
   "In `compact`, a `HashMap<String, Long>` from key to its last offset is enough for the first pass."
  ],
  "done_when": "All 16 tests in `SegmentedLogTest`, `CompactionTest` and `RetentionOnBrokerTest` pass."
 },
 "drill": {
  "title": "Predict retention and compaction",
  "minutes": 4,
  "prompt": "Close the lesson. A partition has segments 0, 104, 208 and the active 312. Write the earliest offset after a size limit that drops one segment. Then take the six `card-status` updates of part 4 and write the offsets that stay after the cleaner.",
  "answer": {"lang": "text", "src": "size limit:   earliest offset 104 (segment 0 is deleted whole)\n\ncompaction:   0 card-1 active    gone (offset 4 is newer)\n              1 card-2 active    gone (offset 5 is newer)\n              2 card-1 frozen    gone (offset 4 is newer)\n              3 card-3 active    stays\n              4 card-1 active    stays\n              5 card-2 null      stays for delete.retention.ms, then goes"}
 },
 "recap": [
  "A topic has partitions so that consumers of one group read in parallel. The key keeps the records of one card in one partition, in order.",
  "A partition is a chain of segments named by their base offsets, and only the active segment takes writes.",
  "Retention deletes whole segments when their newest record is too old, so records can stay longer and the earliest offset jumps.",
  "Compaction keeps the last record of each key with its old offset, and a tombstone deletes a key after `delete.retention.ms`.",
  "Tiered storage copies closed segments to object storage, and diskless topics also move the writes there."
 ],
 "quiz": [
  {"q": "A topic has `retention.ms` of 7 days and the default `segment.ms` of 7 days. Records arrive slowly. What is the most that the oldest record can stay?",
   "options": ["7 days", "About 14 days", "Forever, until the segment is full", "1 day"],
   "answer": 1,
   "why": "The segment rolls after about 7 days, and then waits until its newest record is 7 days old. So the oldest record of it stays about 14 days. A lower `segment.ms` makes the extra time shorter."},
  {"q": "On the test Mac, six records of three keys went to a topic with 3 partitions. Partition 0 got none. Why?",
   "options": ["Partition 0 is kept for internal records", "The hash of each key picked partition 1 or 2",
               "The producer writes to partition 0 only when the others are full", "Partition 0 had a fault"],
   "answer": 1,
   "why": "The producer hashes the key and the hash picks the partition. With three keys, two of them went to the same partition, and no key hashed to partition 0. The keys are not dealt in turn."},
  {"q": "A compacted topic held offsets 0 to 5. After the cleaner, offsets 3, 4 and 5 stay. What offset does the next record get?",
   "options": ["3", "6", "0", "4"],
   "answer": 1,
   "why": "Compaction keeps the offsets of the records that stay, and Kafka never uses an offset again. The next record gets the end offset. On the test Mac, the next record, `card-4`, got offset 6.",
   "from": "msg-02"},
  {"q": "A team sets `retention.bytes` on a topic and sees that the partition stays above the limit. Why can that be correct?",
   "options": ["The broker deletes the oldest segments only while the partition stays at or above the limit",
               "`retention.bytes` counts all partitions together", "Retention needs a broker restart", "The active segment counts twice"],
   "answer": 0,
   "why": "On the test Mac, the cap was 2,500,000 bytes, and the broker log said that the size after the delete was 2,981,312. One more delete leaves less than the cap, so it kept that segment."},
  {"q": "A team wants tiered storage for its compacted topic `card-status`. What do the Kafka 4.4 docs say?",
   "options": ["It works, and only the active segment moves", "Compacted topics are not supported", "Tiered storage makes compaction faster", "It needs no plugin"],
   "answer": 1,
   "why": "The tiered storage page of the Kafka 4.4 docs lists \"No support for compacted topics\" as a limit. It also says that Kafka gives no `RemoteStorageManager`, so a plugin is necessary."}
 ],
 "terms": [
  {"term": "Partition", "plain": "One log of a topic. The hash of the key picks it, and order holds only inside it."},
  {"term": "Segment", "plain": "One file of a partition, named by its base offset. Only the active segment takes writes."},
  {"term": "Base offset", "plain": "The offset of the first record in a segment, and the name of its files."},
  {"term": "Sparse index", "plain": "The `.index` file: one entry for each 4,096 bytes of data by default, from offset to byte position."},
  {"term": "Retention", "plain": "Deletes whole segments by age (`retention.ms`) or size (`retention.bytes`) of a partition."},
  {"term": "Compaction", "plain": "Keeps at least the last record of each key, with its old offset."},
  {"term": "Tombstone", "plain": "A record with a key and a null value. It deletes the key after compaction and `delete.retention.ms`."},
  {"term": "Tiered storage", "plain": "Copies closed segments to a remote tier such as S3, and keeps only recent data on the broker."}
 ],
 "explain_back": {
  "prompt": "A colleague asks: \"We set retention to 7 days, and an auditor found an 11-day-old record. Is Kafka broken?\" Explain what occurs, and what to change.",
  "answer": "Kafka is correct. It deletes whole segments, and a segment goes only when its newest record is past 7 days. On a quiet topic, a segment rolls after `segment.ms`, 7 days by default, so its oldest record can stay about 14 days. An 11-day-old record is in that range. If the 7 days must hold closely, set `segment.ms` lower, for example 6 hours, so that a segment rolls and expires soon after its records."
 },
 "deeper": {
  "minutes": 10,
  "body": "The log cleaner copies the closed segments of a partition with a map from each key to its last offset. The design docs of Kafka 4.4 describe log compaction and its guarantees. Read the part on log compaction there.\n\nA compacted topic can also have a time limit: `cleanup.policy=compact,delete` compacts and also deletes old segments by retention. Not run in this lesson.\n\nThe status of KIP-1150 changes. Its page says accepted and names no release. Read the page again before you plan with it."
 },
 "sources": [
  {"title": "Apache Kafka 4.4: topic configs", "url": TOPIC_CFG},
  {"title": "Apache Kafka 4.4: tiered storage", "url": TIERED},
  {"title": "Apache Kafka 4.4: design", "url": K + "design/design/"},
  {"title": "KIP-1150: Diskless Topics", "url": KIP1150}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg03_stage.py)
from msg03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
