"""Lesson msg-05, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg05.py

The running example: the card payments of the coffee-shop app, keyed by account id, on the topic `accounts` with 6
partitions (the topic of the demos in labs/kafka/src/demo/*/sfz/msg/l05/demo). Each number and each output comes from
a run on the test Mac (Apple M2 Max, Docker engine 29.5.3, apache/kafka:4.4.0 of env/kafka.yml, kafka-clients 4.4.0)
or from a source that the text names. The runs are listed in brief/retrofit/msg-05.md. The msg track is a pairs track:
each Java sample has its Kotlin twin.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

read = lambda p: (ROOT / p).read_text()
DC = "docker compose -f env/kafka.yml"
TOPICS = f"{DC} exec kafka /opt/kafka/bin/kafka-topics.sh --bootstrap-server localhost:9092"
LAB = "labs/kafka/src"


def demo(name, args=""):
    """A Try-it program of the lab, Java first, with its Kotlin twin."""
    j = f"{LAB}/demo/java/sfz/msg/l05/demo/{name}.java"
    k = f"{LAB}/demo/kotlin/sfz/msg/l05/demo/{name}.kt"
    a = f" -Pargs={args}" if args else ""
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l05.demo.{name}{a}",
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l05.demo.{name}Kt{a}"}}


KDOCS = "https://kafka.apache.org/44/configuration/producer-configs/"
KIP794 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-794%3A+Strictly+Uniform+Sticky+Partitioner"
RDK = "https://github.com/confluentinc/librdkafka/blob/master/CONFIGURATION.md"

# ------------------------------------------------------------------ part 1 (the video "keys-partitions" sits here)
S0 = """The producer picks the partition, from the key, before the record leaves your service. For `acct-17` on a topic of 6 partitions, the answer is partition 2, on each send and from each copy of the service.

The example of this lesson is the card payments of the coffee-shop app. Each payment is a record: a key, a value and a few headers. The key is the account id. The topic `accounts` has 6 partitions, and each partition is one log, numbered 0 to 5.

Why does the broker not choose? Each partition has its own leader, frequently on another broker. The producer must know the leader before it sends. So the producer, the Kafka library inside your service, computes the partition itself. No producer asks another producer, so the rule must give the same answer everywhere.

The default rule of the Java client has four steps:

1. Turn the key into bytes. `StringSerializer` gives the 7 bytes of `acct-17` in UTF-8.
2. Hash the bytes with murmur2, a fast 32-bit hash. `acct-17` gives -1871546916.
3. Clear the sign bit (`hash & 0x7fffffff`). The result is 275936732.
4. Take the remainder by the partition count: 275936732 % 6 = 2.

A hash gives the same number for the same bytes, and unrelated numbers for similar bytes. On the test Mac, `acct-18` gave 212957696, far from the hash of `acct-17`. It still got partition 2. With 6 partitions, two keys share a partition about one time in six.

Two ways skip the hash. A record that names a partition number goes to that partition. The setting `partitioner.class` plugs in a rule of your own.

Create the topic before the first send. On the test Mac, the first run of the demo with no topic printed `UNKNOWN_TOPIC_OR_PARTITION`. The broker then made `accounts` with 1 partition, its `num.partitions` default in `env/kafka.yml`, and each key went to partition 0.

Next action: start Kafka, and write the partition of `acct-42` that you expect before the demo prints it."""


def fig0(wide):
    return flow("Flow in four stages: the key acct-17 becomes 7 bytes, murmur2 gives -1871546916, clearing the sign bit gives "
                "275936732, and the remainder by 6 gives partition 2.",
                [(("acct-17", "acct-17"), "7 bytes, UTF-8", "peach"),
                 (("murmur2", "murmur2"), "-1871546916", "sky"),
                 (("& 0x7fffffff", "& 0x7fffffff"), "275936732", "sky"),
                 (("% 6", "% 6"), "partition 2", "acc")], wide=wide)


FIG0 = figure(
    "Four steps turn acct-17 into partition 2",
    "The default rule of the Java producer, from left to right (phone: from top to bottom).",
    fig0(True), fig0(False),
    "The numbers that `PartitionForDemo` printed on the test Mac. The producer chose partition 2, the same as the arithmetic.")

EXPECT0 = """```text
topic accounts has 6 partitions
key            murmur2    positive   % 6   producer chose
acct-17    -1871546916   275936732     2   partition 2
acct-42    -1294421753   853061895     3   partition 3
acct-99    -1758549442   388934206     4   partition 4
card-1       830907359   830907359     5   partition 5
```

The arithmetic and the producer agree on each key. With `-Pargs=acct-18`, the demo prints the hash 212957696 and partition 2. The Java and Kotlin versions printed the same lines."""

# ------------------------------------------------------------------ part 2
S1 = """Kafka keeps the order inside one partition, and so the order of each key. Across partitions, it keeps no order.

A partition only appends at its end. The payment and the refund of `acct-42` go to partition 3 in the order that they reach the leader. A consumer of partition 3 reads them in that order. In a consumer group, one member reads each partition, so two workers never handle the records of one account at the same time.

Partition 2 and partition 5 are two logs, frequently on two brokers. Nothing records that a record in one came before a record in the other. A consumer that reads both gets a batch from one, then a batch from the other.

`KeyOrderDemo` shows it. It sends 1,000 payments for `acct-1` to `acct-10` in turn, then reads them back with one consumer. On the test Mac:

- Each account used one partition, and each account came back in send order.
- The whole stream broke at read 100. The consumer read 100 records of one partition, and then seq 5 came right after seq 990.
- The 10 keys spread unevenly: partition 4 got three accounts, and partition 1 got one. With 100,000 accounts, the counts get close.

Can you have one order for the whole topic? Only with one partition, and then one consumer of a group does all the work. A payment system needs order per account, and a key gives that while the load spreads.

The promise has two limits:

1. It is the order of arrival at the leader. Two copies of your service that send for one account at the same moment race. If the real order matters, let one copy own each account, or put a version number in each record.
2. The retries of one producer can swap two batches. The idempotent producer of the lesson "Producers II: batching, acks and idempotence" stops that, and it is on by default.

Next action: run `KeyOrderDemo`, and read the line `whole stream`."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the producer sends the acct-1 payment to partition 2, the acct-2 payment to partition 5, and "
        "the acct-1 refund to partition 2. The consumer gets the acct-2 payment from partition 5 first, then the acct-1 payment "
        "and refund from partition 2: acct-1 is still in order.",
        [("Producer", "sky"), (("Partition 2", "P2"), "lilac"), (("Partition 5", "P5"), "lilac"), ("Consumer", "mint")],
        [("call", 0, 1, ("acct-1 payment", "acct-1 pay")), ("call", 0, 2, ("acct-2 payment", "acct-2 pay")),
         ("call", 0, 1, ("acct-1 refund", "acct-1 ref.")),
         ("reply", 2, 3, ("acct-2 payment", "acct-2 pay")), ("reply", 1, 3, ("acct-1 payment, refund", "acct-1 both")),
         ("note", 3, ("acct-1 in order", "acct-1 in order"), "acc", ("acct-2 read first", "acct-2 first"))], wide=wide)


FIG1 = figure(
    "Each account stays in order, the topic does not",
    "Three sends and one read, from the top to the bottom. `acct-1` is in partition 2 and `acct-2` in partition 5.",
    fig1(True), fig1(False),
    "The partitions are the ones of the `KeyOrderDemo` run on the test Mac. Which partition the consumer reads first can change from run to run.")

EXPECT1 = """```text
mode keys: 1000 records to accounts (6 partitions)
in send order: p2 x1, p5 x2, p4 x1, p0 x1, p3 x1, p4 x1, p1 x1, p0 x1, ... (900 runs)
  acct-1   partitions [2]            in send order: yes
  acct-2   partitions [5]            in send order: yes
  acct-3   partitions [5]            in send order: yes
  ...
  acct-10  partitions [4]            in send order: yes
whole stream: out of send order at read #100 (seq 5 came right after seq 990)
```

Each key used one partition and came back in order. `acct-2` and `acct-3` share partition 5, so two sends in a row go there: `p5 x2`, and 900 runs, not 1,000. The read where the stream breaks can be different in your run."""

# ------------------------------------------------------------------ part 3
S2 = """Each producer of a topic must use the same rule, or one key lands in two partitions. Two mistakes cause it: `Math.abs` in place of the sign bit, and a client library with another hash.

Step 3 of the rule clears the sign bit. It is not the absolute value. For `acct-17`:

- `hash & 0x7fffffff` gives 275936732, and 275936732 % 6 = 2. The producer chose 2.
- `Math.abs(-1871546916)` gives 1871546916, and 1871546916 % 6 = 0.

So a test or a tool that predicts partitions with `Math.abs` is wrong for many keys with a negative hash. About half of all hashes are negative. For a positive hash, such as the 830907359 of `card-1`, the two give the same partition. `Math.abs(Integer.MIN_VALUE)` is even negative, so a modulo of it gives a negative partition.

The rule also lives in each client library, not in the broker. Each record arrives at the broker with its partition number. The librdkafka library, which many Python, Go and C# clients use, has its own default.

Its configuration page gives `consistent_random` as the default of the setting `partitioner`, and that hashes with CRC32. The Java-compatible choice is `murmur2_random`. Not measured: the labs have no librdkafka client. Source: the librdkafka CONFIGURATION.md.

So a Go service with the default and a Java service with the default can write one account to two partitions. Then the refund can come before its payment again. Set `partitioner=murmur2_random` in each librdkafka client of a keyed topic.

Kafka Streams depends on this too. A join of two topics on the key needs the same partition count and the same rule in both topics.

Next action: compute `Math.abs(-1294421753) % 6` for `acct-42`, and compare it with partition 3."""


def signbit(abs_):
    def draw(s, x, y):
        s.card(x + 60, y, 200, 44, "-1871546916", "sky", sub="murmur2 of acct-17")
        s.line(x + 160, y + 48, x + 160, y + 70, "ln", True)
        if abs_:
            s.card(x + 60, y + 76, 200, 44, "1871546916", "lilac", sub="Math.abs")
            s.line(x + 160, y + 124, x + 160, y + 146, "ln", True)
            s.card(x + 60, y + 152, 200, 44, "partition 0", "acc", sub="% 6: wrong")
        else:
            s.card(x + 60, y + 76, 200, 44, "275936732", "lilac", sub="& 0x7fffffff")
            s.line(x + 160, y + 124, x + 160, y + 146, "ln", True)
            s.card(x + 60, y + 152, 200, 44, "partition 2", "mint", sub="% 6: the producer")
    return draw


L2 = ("Two versions of step 3 for acct-17. The hash -1871546916 with the sign bit cleared is 275936732, and the remainder "
      "by 6 is partition 2, the choice of the producer. With Math.abs it is 1871546916, and the remainder is partition 0.")
V2 = [("Sign bit cleared", signbit(False)), ("Math.abs", signbit(True))]
FIG2 = figure(
    "Math.abs puts acct-17 in partition 0, not 2",
    "The same hash through two versions of step 3, from the top to the bottom.",
    compare(L2, 200, *V2), compare(L2, 200, *V2, wide=False),
    "The hash is the one that `PartitionForDemo` printed on the test Mac. The lab test `toPositive clears the sign bit` checks the difference.")

# ------------------------------------------------------------------ part 4
S3 = """A record with no key goes to one partition for a run of 16 KB to 32 KB, and then the producer picks another partition. This is the sticky rule.

Logs of a program, clicks and measurements frequently have no key. Any partition is good for them. What matters is the batch: the producer collects records for each partition and sends each batch in one request. A full batch costs about as much to send as a nearly empty one, so long runs on one partition make full batches.

The rule changed two times:

1. Before Kafka 2.4, a record with no key went to the next partition in turn. That spread well and filled batches slowly.
2. Kafka 2.4 added the sticky partitioner (KAFKA-8601, KIP-480). The producer stayed on one partition until its batch was sent. A slow broker sends later, so its partitions got more records. In the test of KIP-794, one broker got about 46.8 MB and the other two about 9 MB each.
3. Kafka 3.3 fixed it (KAFKA-10888, KIP-794). The producer switches after `batch.size` bytes, 16384 by default, at the end of a batch when it can. It leans away from partitions with long queues: `partitioner.adaptive.partitioning.enable` is true by default.

On the test Mac, `KeyOrderDemo no-keys` sent 1,000 records of about 85 bytes. Three runs gave 3 or 4 runs of partitions, such as 200, 348, 348 and 104 records. The javadoc of `ProducerRecord` still says that a record with no key goes "in a round-robin fashion". The run does not agree.

None of this applies to a record with a key. It goes to its hash partition, also when that leader is slow. If you want keyed records spread like records with no key, set `partitioner.ignore.keys=true`. On the test Mac, each account then used three partitions, and no account came back in send order.

| Mode | Partitions of `acct-1` | Order of each key | Runs in 1,000 sends |
|---|---|---|---|
| keys | 1 | yes | 900 |
| no keys | none | none | 3 or 4 |
| keys ignored | 3 | no | 4 |

Next action: run `KeyOrderDemo` with `-Pargs=no-keys`, and count the runs."""

RUNS = [("run 1: partition 4", 200, "200", "lilac"), ("run 2: partition 5", 348, "348", "lilac"),
        ("run 3: partition 1", 348, "348", "acc"), ("run 4: partition 3", 104, "104", "lilac")]
FIG3 = figure(
    "With no key, 348 records go to one partition",
    "Records in each run of one `no-keys` run, in send order. One record is about 85 bytes.",
    bars(RUNS, 400, "Bars: run 1 to partition 4, 200 records; run 2 to partition 5, 348; run 3 to partition 1, 348; run 4 to "
                    "partition 3, 104.", 2, ref=(193, "16 KB")),
    bars(RUNS, 400, "Bars: run 1, 200 records; run 2, 348; run 3, 348; run 4, 104.", 2, wide=False),
    "`KeyOrderDemo no-keys` on the test Mac. The other two runs gave 298, 696, 6 and 317, 348, 335. In the wide drawing, the dashed mark is 16 KB of records.")

EXPECT3 = """```text
mode no-keys: 1000 records to accounts (6 partitions)
in send order: p4 x200, p5 x348, p1 x348, p3 x104 (4 runs)
whole stream: out of send order at read #104 (seq 548 came right after seq 999)
```

The partitions and the lengths change from run to run. With `-Pargs=ignore-keys`, one run printed `in send order: p5 x237, p0 x326, p2 x271, p0 x166 (4 runs)`, and each account printed `partitions [0, 2, 5]   in send order: no`."""

# ------------------------------------------------------------------ part 5
S4 = """Choose the key for the order that you need, then measure the spread of a real sample before you create the topic.

The account id is the usual key for payments. Each change of one balance stays in order, and many accounts spread well. The payment id spreads even better. It keeps one payment with its own refund, but two payments of one account can then come in either order.

A merchant id looks natural for a topic that feeds the nightly payouts to the shops. It is frequently a trap. If one big shop brings 30% of the payments, its partition gets at least 30% of the records. One consumer of the group reads that partition, so more consumers do not help. A key that piles traffic on one partition is a hot key, the problem of the lesson "Partitioning: consistent hashing and hot keys".

`SkewDemo` measures it with no broker. It places 100,000 payments on 12 partitions with the arithmetic of the producer. Merchant `m-1` takes 30% of the payments. The skew is the busiest partition divided by the average, and 1.0 is a perfect spread. On the test Mac:

- Key merchant id: the busiest partition held 35,460 records against an average of 8,333. Skew 4.26.
- Key account id, with 50,000 accounts: the busiest held 8,550. Skew 1.03.

The busiest consumer sets the pace of the group. With skew 4.26, that consumer does about four times the average work. The Java version uses another random generator, and it printed 4.23 and 1.03.

So key the payout topic by account id, and let the payout job add up by shop. Keep the skew check as a test, and run it again when the traffic changes.

Next action: run `SkewDemo`, and find the partition of `m-1` in the first line of counts."""

SKEW = [("merchant key, busiest", 35460, "35,460", "acc"), ("merchant key, average", 8333, "8,333", "stone"),
        ("account key, busiest", 8550, "8,550", "lilac"), ("account key, average", 8333, "8,333", "stone")]
FIG4 = figure(
    "A merchant key puts 4× the mean on 1 partition",
    "Records in the busiest partition and in an average partition of 12, for 100,000 payments.",
    bars(SKEW, 36000, "Bars: merchant key, busiest partition 35,460 records; merchant key, average 8,333; account key, busiest "
                      "8,550; account key, average 8,333.", 0),
    bars(SKEW, 36000, "Bars: merchant key busiest 35,460; average 8,333; account key busiest 8,550; average 8,333.", 0, wide=False),
    "`SkewDemo` (Kotlin) on the test Mac, with a fixed seed. Merchant `m-1` takes 30% of the payments.")

EXPECT4 = """```text
key = merchant id
  records per partition: 5421 6157 5910 5777 6257 35460 5618 5532 6354 6234 6077 5203
  busiest 35460, average 8333, skew 4.26
key = account id
  records per partition: 8385 8501 8047 8550 8172 8366 8220 8301 8523 8426 8258 8251
  busiest 8550, average 8333, skew 1.03
```

`m-1` is in partition 5 of 12. The seed is fixed, so each run of the Kotlin version prints these lines. The Java version prints skew 4.23 and 1.03."""

# ------------------------------------------------------------------ part 6
S5 = """Choose the partition count of a keyed topic one time. A change of the count moves most keys to new partitions, and their old records stay behind.

The hash of a key never changes, but the divisor does. Grow `accounts` from 6 to 8 partitions, and `acct-1` goes from partition 2 to partition 6. A key stays only if its hash gives the same remainder for 6 and for 8. That is true for 6 of each 24 hash values, so about three keys in four move. The lab test checks it on 10,000 keys: between 7,200 and 7,800 moved.

On the test Mac, 5 of the 10 demo accounts moved: `acct-1`, `acct-2`, `acct-3`, `acct-6` and `acct-9`. Ten keys are a small sample.

A key that moves can break its own order. The old records of `acct-1` wait in partition 2, and the new ones go to partition 6. If the consumer of partition 6 is current and the consumer of partition 2 is behind, the new records come first. The command printed no warning on the test Mac.

Two more traps come from the client documentation of Kafka 4.4:

- A running producer learns the new count only when it refreshes its metadata. `metadata.max.age.ms` is 300000, 5 minutes, by default.
- The docs of `auto.offset.reset` warn that `latest` can skip records written to a new partition before the consumer finds it. They suggest `by_duration`.

The usual reason to grow is a consumer group that falls behind, because more partitions allow more consumers. If you must grow a keyed topic, stop the producers, let the consumers finish, add the partitions, and start again. Or create a new topic with more partitions, and move to it. Redis Cluster avoids the problem with a fixed 16,384 slots: a new node takes whole slots, and no key gets a new slot.

Next action: write down the partition of each of the 10 accounts, then grow the topic with the box."""


def grow(after):
    def draw(s, x, y):
        s.card(x + 100, y, 120, 40, "acct-1", "peach")
        if not after:
            s.line(x + 130, y + 44, x + 82, y + 82, "ln", True)
            s.card(x + 10, y + 88, 140, 46, "partition 2", "lilac", sub="all its records")
            s.card(x + 170, y + 88, 140, 46, "no partition 6", "stone", sub="not there yet")
            s.card(x + 90, y + 150, 140, 40, "6 partitions", "stone", "cap")
        else:
            s.line(x + 130, y + 44, x + 82, y + 82, "ln-b")
            s.line(x + 190, y + 44, x + 238, y + 82, "ln", True)
            s.card(x + 10, y + 88, 140, 46, "partition 2", "lilac", sub="old records")
            s.card(x + 170, y + 88, 140, 46, "partition 6", "acc", sub="new records")
            s.card(x + 90, y + 150, 140, 40, "8 partitions", "stone", "cap")
    return draw


L5 = ("Two versions of the topic accounts. With 6 partitions, acct-1 sends each record to partition 2. With 8 partitions, its "
      "new records go to partition 6, and its old records stay in partition 2.")
V5 = [("Before: 6 partitions", grow(False)), ("After: 8 partitions", grow(True))]
FIG5 = figure(
    "At 8 partitions, acct-1 moves to partition 6",
    "Where the records of `acct-1` are, before and after the change of the count. A dotted line points to records that stay.",
    compare(L5, 194, *V5), compare(L5, 194, *V5, wide=False),
    "From `PartitionForDemo` and `KeyOrderDemo` on the test Mac, before and after `--alter --partitions 8`.")

TRY5 = {"lang": "bash", "title": "from the labs folder", "src": f"""{TOPICS} \\
  --alter --topic accounts --partitions 8
"""}

EXPECT5 = """Before, with 6 partitions, the ten accounts were in partitions 2, 5, 5, 4, 0, 3, 4, 1, 0, 4. After:

```text
topic accounts has 8 partitions
key            murmur2    positive   % 8   producer chose
acct-1       294059390   294059390     6   partition 6
acct-2      2084802707  2084802707     3   partition 3
acct-3     -1041758481  1105725167     7   partition 7
acct-4      1460533060  1460533060     4   partition 4
acct-5     -1492800272   654683376     0   partition 0
acct-6      1867250925  1867250925     5   partition 5
acct-7       101294788   101294788     4   partition 4
acct-8      2113352473  2113352473     1   partition 1
acct-9      -916173542  1231310106     2   partition 2
acct-10      981674020   981674020     4   partition 4
```

The hashes did not change. Five accounts moved and five stayed. `KeyOrderDemo` then printed `acct-1   partitions [6]`: this run wrote only to the new partition."""

KEYS10 = "'acct-1 acct-2 acct-3 acct-4 acct-5 acct-6 acct-7 acct-8 acct-9 acct-10'"

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-05",
 "format": 2,
 "title": "Producers I: keys, partitions and ordering",
 "minutes": 65,
 "goal": "By the end, you can compute the partition of a key by hand. You can also say which order Kafka keeps, and choose a key and a partition count.",
 "before": [
  {"id": "msg-03", "idea": "A partition is one log: it appends each record at its end and gives it the next offset."},
  {"id": "msg-04", "idea": "Each partition has one leader broker, and the producer sends the records of that partition to it."}
 ],
 "warmup": {
  "q": "A program sends a payment, then its refund, both with the key `acct-42`, to a topic of 6 partitions with 6 consumers in one group. What does the consumer of the account see?",
  "options": ["The refund can come first, because 6 consumers work at the same time",
              "The payment first: one key goes to one partition, and one consumer reads it in order",
              "The payment first, because Kafka orders each record of the topic by its time",
              "The payment first, only if the program names the partition of each record"],
  "answer": 1,
  "why": "The producer hashes the key, and the same key gives the same partition. On the test Mac, `KeyOrderDemo` sent 1,000 payments for 10 accounts: each account used one partition and came back in send order. Kafka keeps no order across partitions, by time or in another way."
 },
 "sections": [
  {"h": "The key picks the partition", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kafka 4.4: ProducerRecord", "url": "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html", "kind": "docs"}],
   "try": {"title": "Hash a key, then let the producer do it", "minutes": 4,
    "steps": ["From the `labs` folder, start Kafka: `docker compose -f env/kafka.yml up -d --wait`.",
              f"Create the topic: `{TOPICS} --create --topic accounts --partitions 6`.",
              "Run the demo with the command of the box. Compare the columns `% 6` and `producer chose`.",
              "Predict the hash of `acct-18`. Then run the demo again with `-Pargs=acct-18` at the end."],
    "code": demo("PartitionForDemo"),
    "expect": EXPECT0}},
  {"h": "Order per key, none across the topic", "body": S1, "figure": FIG1,
   "try": {"title": "1,000 payments, 10 accounts", "minutes": 4,
    "steps": ["Keep Kafka and the topic of the box above.",
              "Predict: how many partitions does each account use, and does the full stream come back in send order?",
              "Run `KeyOrderDemo` with the command of the box.",
              "Read the lines of each account, then the line `whole stream`."],
    "code": demo("KeyOrderDemo"),
    "expect": EXPECT1}},
  {"h": "Math.abs and other clients break it", "body": S2, "figure": FIG2,
   "refs": [{"title": "librdkafka: CONFIGURATION.md (the setting partitioner)", "url": RDK, "kind": "docs"}],
   "try": {"title": "Find the wrong partition on paper", "minutes": 3,
    "steps": ["Take the hashes of `acct-42` (-1294421753) and `card-1` (830907359) from the first box.",
              "For each key, compute `Math.abs(hash) % 6` and `(hash & 0x7fffffff) % 6`.",
              "Write which key gets a wrong partition from `Math.abs`, and why."],
    "expect": "`acct-42`: `Math.abs` gives 1294421753 % 6 = 5, and the sign bit gives 853061895 % 6 = 3. The producer chose 3, so `Math.abs` is wrong. `card-1`: the hash is positive, so the two give 5, the choice of the producer. `Math.abs` is wrong only for a negative hash, and not even for each negative hash."}},
  {"h": "Records with no key go in runs", "body": S3, "figure": FIG3,
   "refs": [{"title": "KIP-794: Strictly uniform sticky partitioner", "url": KIP794, "kind": "read"},
            {"title": "Kafka 4.4: producer configs", "url": KDOCS, "kind": "docs"}],
   "try": {"title": "No keys, then keys ignored", "minutes": 3,
    "steps": ["Run `KeyOrderDemo` with `-Pargs=no-keys` at the end of the command of the box.",
              "Count the runs in the line `in send order`, and the records in the longest run.",
              "Predict the lines of each account with keys ignored. Then run it with `-Pargs=ignore-keys`."],
    "code": demo("KeyOrderDemo", "no-keys"),
    "expect": EXPECT3}},
  {"h": "Choose the key: order first, then spread", "body": S4, "figure": FIG4,
   "refs": [{"title": "Confluent: standardized hashing across Java and non-Java producers", "url": "https://www.confluent.io/blog/standardized-hashing-across-java-and-non-java-producers/", "kind": "read"}],
   "try": {"title": "Measure the skew of two keys", "minutes": 3,
    "steps": ["Read `SkewDemo`. It needs no broker.",
              "Predict the skew of the merchant key, with one merchant at 30% of the payments.",
              "Run the demo with the command of the box, and find the busiest partition."],
    "code": demo("SkewDemo"),
    "expect": EXPECT4}},
  {"h": "Keep the partition count fixed", "body": S5, "figure": FIG5,
   "refs": [{"title": "Kafka 4.4: consumer configs (auto.offset.reset)", "url": "https://kafka.apache.org/44/configuration/consumer-configs/", "kind": "docs"}],
   "try": {"title": "Grow the topic, watch keys move", "minutes": 4,
    "steps": [f"Run `PartitionForDemo` for the ten accounts: add `-Pargs={KEYS10}` to its command.",
              "Grow the topic to 8 partitions with the command of the box.",
              "Predict how many accounts move. Then run the same demo command again.",
              "Stop Kafka from the `labs` folder: `docker compose -f env/kafka.yml down -v`."],
    "code": TRY5,
    "expect": EXPECT5}}
 ],
 "analogy": "Picture the coat rail of the lesson on Redis Cluster. The number on a coat ticket always picks the same hook, so each clerk finds the hook and asks nobody.\n\nNow a notebook hangs on each hook: the log of the lesson on Kafka's log. Each payment goes into the notebook that its account number picks. One account fills one notebook, line after line, in order.\n\nThe picture breaks when you add hooks. Redis keeps 16,384 hooks and gives whole hooks to a new clerk. The Kafka producer divides by the number of notebooks, so most accounts get a new notebook, and their old lines stay in the old one.",
 "in_your_world": "You meet the key in each `ProducerRecord` that your services build. Search your code for `ProducerRecord(` and check the second argument: a null key means sticky runs and no order for that topic. Before you add partitions to a topic in production, ask which consumers need the order of a key. Before a Go or Python service writes to a topic of a Java service, check `partitioner` in its librdkafka settings.",
 "mistake": "The usual mistake is to add partitions to a keyed topic because its consumers fall behind. The command succeeds, nothing logs a warning, and the speed improves. Most keys now go to a new partition while their old records wait in the old one, so a refund can overtake its payment. Fix: choose the count with room for growth, or stop the producers, let the consumers finish, and then add partitions.",
 "compare": {
  "title": "Send a keyed payment and see its partition, in Java and Kotlin",
  "java": {"label": "Java", "lang": "java", "title": "Java", "src": "var record = new ProducerRecord<>(\"accounts\", payment.accountId(), payment.toJson());\nproducer.send(record, (md, e) -> {\n    if (e != null) {\n        log.error(\"send failed for {}\", payment.accountId(), e);\n    } else {\n        log.debug(\"{} -> partition {} offset {}\", payment.accountId(), md.partition(), md.offset());\n    }\n});"},
  "kotlin": {"label": "Kotlin", "lang": "kotlin", "title": "Kotlin", "src": "val record = ProducerRecord(\"accounts\", payment.accountId, payment.toJson())\nproducer.send(record) { md, e ->\n    if (e != null) {\n        log.error(\"send failed for {}\", payment.accountId, e)\n    } else {\n        log.debug(\"{} -> partition {} offset {}\", payment.accountId, md.partition(), md.offset())\n    }\n}"},
  "note": "The key is the second argument in the two versions. Pass null, and the record goes in a sticky run. The callback runs on the network thread of the producer, so keep it short: log or count, and never wait in it. Kotlin passes the callback as a lambda after the parentheses, because `Callback` is a Java interface with one method."
 },
 "worked": {
  "title": "Check a key before you create the topic",
  "steps": [
   {"say": "The payout team wants `settlements` on 12 partitions, keyed by merchant id. Take a sample of real keys, one key for each payment, and place each key with the arithmetic of the producer.",
    "lang": "java", "code": "int[] counts = new int[12];\nfor (String k : sampleMerchantIds)\n    counts[Utils.toPositive(Utils.murmur2(k.getBytes(StandardCharsets.UTF_8))) % 12]++;",
    "alt_lang": "kotlin", "alt_code": "val counts = IntArray(12)\nfor (k in sampleMerchantIds)\n    counts[Utils.toPositive(Utils.murmur2(k.toByteArray(Charsets.UTF_8))) % 12]++"},
   {"say": "Turn the counts into one number: the busiest partition divided by the average. The busiest consumer sets the pace of the group.",
    "lang": "java", "code": "double average = sampleMerchantIds.size() / 12.0;\nint busiest = Arrays.stream(counts).max().orElseThrow();\nSystem.out.printf(\"skew %.2f%n\", busiest / average);",
    "alt_lang": "kotlin", "alt_code": "val average = sampleMerchantIds.size / 12.0\nval busiest = counts.max()\nprintln(\"skew %.2f\".format(busiest / average))"},
   {"say": "Read the result. `SkewDemo` gave 4.26 for the merchant key with one merchant at 30%, and 1.03 for the account key. A skew of 4.26 means that one consumer does 4.26 times the average work.",
    "lang": "text", "code": "merchant id   busiest 35460, average 8333, skew 4.26   -> no\naccount id    busiest  8550, average 8333, skew 1.03   -> yes"},
   {"say": "Key `settlements` by account id, and let the payout job add up by merchant. Keep the check as a test, with a sample of the traffic of each month.",
    "lang": "text", "code": "settlements: key = account id, 12 partitions\npayout job:  group by merchant id inside the consumer"}
  ]
 },
 "lab": {
  "title": "Write the key-to-partition rule and prove it on a real producer",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{LAB}/main/java/sfz/msg/l05/KeyPartitioner.java", f"{LAB}/main/kotlin/sfz/msg/l05/KeyOrdering.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l05.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 13 of 15 failed. The 2 that pass need no code: the given `murmur2`, and the sticky runs of records with no key.",
   "In `KeyPartitioner.java`, write `toPositive` with a bit mask, then `partitionFor`: UTF-8 bytes, `murmur2`, `toPositive`, remainder.",
   "In `KeyOrdering.kt`, write `keysOutOfOrder`, `firstGlobalBreak` and `partitionsByKey`.",
   "Write `movedKeys` with your `partitionFor`. The test expects 7,200 to 7,800 of 10,000 keys to move from 6 to 8 partitions.",
   "Run all tests. `KeysOnBrokerTest` starts Kafka 4.4 in Docker and checks your partitions against a real producer."
  ],
  "hints": [
   "`toPositive(-1)` is 2147483647 and `toPositive(Integer.MIN_VALUE)` is 0. `Math.abs` gives neither.",
   "In `firstGlobalBreak`, compare each `seq` with the `seq` just before it, not with the largest so far.",
   "`movedKeys` keeps a key when `partitionFor(key, before) != partitionFor(key, after)`."
  ],
  "done_when": "All 15 tests of `sfz.msg.l05` pass."
 },
 "drill": {
  "title": "Place a key by hand",
  "minutes": 4,
  "prompt": "Close the lesson. `acct-99` hashes to -1758549442. (a) Which partition of 6 does the producer pick? (b) Which partition does `Math.abs` give? (c) Which partition of 8? Then compare with the answer.",
  "answer": {"lang": "text", "src": "(a) -1758549442 & 0x7fffffff = 2^31 - 1758549442 = 388934206\n    388934206 % 6 = 4        (PartitionForDemo printed partition 4)\n(b) Math.abs gives 1758549442, and 1758549442 % 6 = 4: the same, by chance\n(c) 388934206 % 8 = 6\n"}
 },
 "recap": [
  "The producer picks the partition: murmur2 of the key bytes, the sign bit cleared, and the remainder by the partition count.",
  "One key goes to one partition, so each key stays in order, and the topic as a whole has no order.",
  "`Math.abs` and a client with another hash, such as librdkafka with its default, put a key in the wrong partition.",
  "Records with no key go to one partition for 16 KB to 32 KB of data, and the producer leans away from slow brokers.",
  "Choose the key for the order that you need, and measure its skew: a merchant key with one big merchant gave 4.26.",
  "A change of the partition count moves about three keys in four, and their old records stay in the old partitions."
 ],
 "quiz": [
  {"q": "A Go service on librdkafka with default settings and a Java service both write to `accounts`, keyed by account id. What can occur?",
   "options": ["Nothing: the broker hashes each key, so each client agrees",
               "One account lands in two partitions, because the default of librdkafka hashes with CRC32",
               "The broker rejects each record whose hash does not match the Java rule",
               "Only the records with no key go to other partitions"],
   "answer": 1,
   "why": "Each client library computes the partition, and the broker gets only the partition number. The librdkafka configuration page gives `consistent_random` (CRC32) as the default and `murmur2_random` as the choice that matches Java."},
  {"q": "`settlements` has 12 partitions and 12 consumers in one group, keyed by merchant id. One merchant brings 40% of the payments. What do you see?",
   "options": ["An even load, because murmur2 spreads keys evenly",
               "The broker splits the busy key over two partitions",
               "One consumer gets at least 40% of the records, and more consumers do not help",
               "Adaptive partitioning moves the busy key to faster brokers"],
   "answer": 2,
   "why": "Each record of one key goes to one partition, and one consumer of the group reads it. murmur2 spreads different keys, but it cannot split one key. Adaptive partitioning steers only records with no key."},
  {"q": "A producer sends records of 100 bytes with no key, as fast as it can, with the defaults of Kafka 4.4. How do they spread over 6 partitions?",
   "options": ["In runs of 16 KB to 32 KB, one partition at a time",
               "One record to each partition in turn",
               "All records to partition 0",
               "By a hash of the value of each record"],
   "answer": 0,
   "why": "Since KIP-794 (Kafka 3.3), the producer switches after `batch.size` bytes (16384 by default) at the end of a batch. On the test Mac, runs had up to 348 records of about 85 bytes. The javadoc of `ProducerRecord` still says round robin."},
  {"q": "`accounts`, keyed by account id, grows from 6 to 8 partitions while its consumers are behind. What can occur?",
   "options": ["Nothing: a key keeps the partition that it had",
               "Kafka copies the old records of each moved key to its new partition",
               "The topic stops taking writes until the consumers catch up",
               "New records of a moved key are read before its older records"],
   "answer": 3,
   "why": "The producer computes the partition again for each record, with the new count. About three keys in four move. Kafka moves no records between partitions, because each partition is a separate log. On the test Mac, `acct-1` went from partition 2 to partition 6.",
   "from": "msg-03"},
  {"q": "You send `ProducerRecord(\"accounts\", 3, \"acct-17\", value)` to 6 partitions. `acct-17` hashes to partition 2. Where does the record go?",
   "options": ["Partition 2, because the key wins",
               "Partition 3, and the record keeps its key",
               "To partitions 2 and 3",
               "Nowhere: the send fails"],
   "answer": 1,
   "why": "The javadoc of `ProducerRecord` says that the producer uses a valid partition number when the record has one. It hashes the key only when there is no partition. The key still goes with the record. Mix the two on one topic only on purpose, because one key then lives in two partitions."}
 ],
 "terms": [
  {"term": "Partitioner", "plain": "The code in the producer that picks a partition for each record."},
  {"term": "Key", "plain": "An optional value of a record. The default partitioner hashes it to pick the partition."},
  {"term": "murmur2", "plain": "The 32-bit hash that the Java producer applies to the bytes of the key."},
  {"term": "Order per key", "plain": "The records of one key go to one partition, so a consumer reads them in the order that they reached the leader."},
  {"term": "Sticky partitioning", "plain": "For records with no key: send 16 KB to 32 KB to one partition, then switch, so batches fill."},
  {"term": "Hot key", "plain": "A key with a large share of the traffic, so its partition and that consumer get much more work."},
  {"term": "Skew", "plain": "The busiest partition divided by the average partition. 1.0 is a perfect spread."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"Kafka keeps our payment events in order.\" Explain which order Kafka keeps, how the key fits in, and two things that break it.",
  "answer": "Kafka keeps the order inside one partition only. The producer hashes the key with murmur2 and takes the remainder by the partition count. So each event of one account, keyed by account id, goes to one partition and is read in the order that it reached the leader. Events of different accounts have no order between them, and we do not need one. Two things break it. A null key, or a key that is not the account, spreads one account over several partitions. And more partitions send most accounts to a new partition while their old events wait in the old one, so new events can overtake old ones."
 },
 "deeper": {
  "minutes": 10,
  "body": "The partitioner is a plug-in point. `partitioner.class` takes a class that implements `org.apache.kafka.clients.producer.Partitioner`. Its `partition` method gets the topic, the key and the value, with their bytes, and the cluster, and returns a partition number. Write your own only when the default cannot express the rule, for example to give a few known hot merchants their own partitions. Each producer of the topic, and each program that joins it on the key, must then use the same class.\n\nKafka Streams joins two topics on the key only when they are co-partitioned. They have the same partition count and the same rule, so `acct-17` is in partition 2 of both. Streams uses the murmur2 rule of the producer by default.\n\nKIP-794 explains the detail of the sticky switch. After `batch.size` bytes, the producer switches when the open batch of the partition is full. After twice `batch.size`, it switches in any case. A switch in the middle of a batch leaves a small batch behind. So the rule waits for the end of a batch when it can."
 },
 "sources": [
  {"title": "KIP-794: Strictly uniform sticky partitioner", "url": KIP794},
  {"title": "KIP-480: Sticky partitioner", "url": "https://cwiki.apache.org/confluence/display/KAFKA/KIP-480%3A+Sticky+Partitioner"},
  {"title": "Kafka 4.4: producer configs", "url": KDOCS},
  {"title": "Kafka 4.4: ProducerRecord", "url": "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/producer/ProducerRecord.html"},
  {"title": "librdkafka: CONFIGURATION.md", "url": RDK}
 ]
}
out = ROOT / "content/lessons/msg-05.json"
# the stage: the lesson in steps, at the top of the page (brief/gen/msg05_stage.py)
from msg05_stage import STAGE
L["stage"] = STAGE

out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
