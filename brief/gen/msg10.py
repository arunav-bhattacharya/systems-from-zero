"""Lesson msg-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg10.py

The running example: the ledger program reads six payments (pay-0 to pay-5) and writes one ledger entry for each to
`ledger-entries`. Instance 1 writes four entries and dies before it commits; instance 2 takes over. Each number and
each output in the text comes from a run on the test Mac (Apple M2 Max, Kafka 4.4.0 in Docker, kafka-clients 4.4.0)
or from a source that the text names. The runs are listed in brief/retrofit/msg-10.md. Pairs lesson: each Java
sample has its Kotlin twin. No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, figure

read = lambda p: (ROOT / p).read_text()
D = "labs/kafka/src/demo/"
LD_J, LD_K = D + "java/sfz/msg/l10/demo/LedgerDemo.java", D + "kotlin/sfz/msg/l10/demo/LedgerDemo.kt"
TD_J, TD_K = D + "java/sfz/msg/l10/demo/TxnDemo.java", D + "kotlin/sfz/msg/l10/demo/TxnDemo.kt"
ZD_J, ZD_K = D + "java/sfz/msg/l10/demo/ZombieDemo.java", D + "kotlin/sfz/msg/l10/demo/ZombieDemo.kt"
TP_SOL = "labs/kafka/src/solution/kotlin/sfz/msg/l10/TxnPartition.kt"
JD = "https://kafka.apache.org/44/javadoc/org/apache/kafka/clients/"
PRODUCER = JD + "producer/KafkaProducer.html"
KIP98 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-98+-+Exactly+Once+Delivery+and+Transactional+Messaging"
KIP939 = "https://cwiki.apache.org/confluence/display/KAFKA/KIP-939%3A+Support+Participation+in+2PC"
CONFLUENT = "https://www.confluent.io/blog/exactly-once-semantics-are-possible-heres-how-apache-kafka-does-it/"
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


def demo(pj, pk, main, args=""):
    a = f" -Pargs={args}" if args else ""
    return {"lang": "java", "title": pj.rsplit("/", 1)[1], "src": read(pj), "file": pj,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l10.demo.{main}{a}",
            "alt": {"lang": "kotlin", "title": pk.rsplit("/", 1)[1], "src": read(pk), "file": pk,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l10.demo.{main}Kt{a}"}}


def cli(title, src):
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1
S0 = """A program that reads from Kafka and writes back to Kafka makes two separate writes: its output records, then its offset. A crash between the two repeats the output.

The example is the ledger program. It reads the topic `payments` and writes one ledger entry for each payment to the topic `ledger-entries`. This shape, read a record, compute, write a record, is called consume-transform-produce. The program also commits its offset for its consumer group, and Kafka keeps that offset in its internal topic `__consumer_offsets`.

So one batch makes two writes, to different partitions, and frequently on different brokers. Nothing ties them together.

`LedgerDemo` plays a crash. Instance 1 reads six payments, writes entries for pay-0 to pay-3, and dies before it commits. Instance 2, in the same group, starts at the committed offset: 0. It writes entries for all six payments and commits offset 6. On the test Mac, `ledger-entries` then held 10 entries for 6 payments. pay-0 to pay-3 each had two.

Why does the idempotent producer not drop the repeats? It drops a batch that the same producer sends again: the broker knows the producer id and the sequence number. Instance 2 is a new producer with a new producer id. For the broker, its four entries are new records.

An idempotency key at each reader also works, as in the lesson on the poll loop. But each program that reads `ledger-entries` then needs its own table of keys: the balances, the statements and the nightly check. Both ends of this program are Kafka, so there is a shorter way. Make the entries and the offset one write, all or nothing. That one write is a Kafka transaction.

Next action: run the box, and write the number of entries that you expect before you read it."""


def fig0(wide):
    return sequence(
        "Sequence: instance 1 writes entries for pay-0 to pay-3 to ledger-entries and crashes before it commits. Instance 2 "
        "asks for the committed offset, gets 0, writes entries for pay-0 to pay-5 and commits 6. ledger-entries holds 10 entries.",
        [(("Instance 1", "Inst. 1"), "sky"), (("ledger-entries", "entries"), "lilac"), (("Offsets", "Offs."), "butter"), (("Instance 2", "Inst. 2"), "sky")],
        [("call", 0, 1, ("entries pay-0 to pay-3", "pay-0..3")), ("note", 0, "crash", "stone", "no commit"),
         ("call", 3, 2, "where?"), ("reply", 2, 3, "0"),
         ("call", 3, 1, ("entries pay-0 to pay-5", "pay-0..5")), ("call", 3, 2, ("commit offset 6", "commit 6")),
         ("note", 1, ("10 entries", "10 entries"), "acc", ("for 6 payments", "for 6"))], wide=wide)


FIG0 = figure(
    "Two writes, one crash, and four entries twice",
    "The writes of the two instances, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run of `LedgerDemo` on the test Mac. Both kinds of reader saw 10 entries.")

# ------------------------------------------------------------------ part 2 (the video "kafka-transactions" sits here)
S1 = """Give the producer a `transactional.id`, and put the entries and the offset in one transaction. Then a reader that asks for committed data sees the whole batch or nothing of it.

The `transactional.id` is a stable name for one copy of the program, such as `ledger-0`. It stays the same after a restart, so Kafka knows that the next copy is the same program. The producer uses the id to find its transaction coordinator: the broker that tracks its transactions. A transactional id also turns on the idempotent producer.

The calls, in this order:

1. `initTransactions()`, one time at start. It registers the id, and it ends any transaction that an older copy with the same id left open.
2. `beginTransaction()`. Each record that the producer sends from now on belongs to the transaction.
3. `send(...)`. The records go to their partitions at once.
4. `sendOffsetsToTransaction(offsets, consumer.groupMetadata())`. The offset joins the transaction. The consumer sets `enable.auto.commit=false`, because the default commits on its own.
5. `commitTransaction()`, or `abortTransaction()` to cancel.

Step 3 surprises most engineers. The records are in the log before anything is decided. An abort deletes nothing: it adds a marker, and careful readers skip what it covers.

`LedgerDemo txn` plays the same crash with a transaction. Instance 2 calls `initTransactions()` with the id of instance 1, and that aborts the open transaction of instance 1. On the test Mac, the log still held 10 entries. A reader with `isolation.level=read_committed` saw 6, each payment one time. A reader with the default, `read_uncommitted`, saw all 10.

After an abort, seek the consumer back to the first record of the batch. The read moved the position past the batch, so without the seek the next poll skips it, and the batch is never written. Keep each transaction to one batch: each transaction costs extra round trips to the coordinator.

Next action: run the box, and write the two counts that you expect before you read them."""


def fig1(wide):
    return sequence(
        "Sequence: instance 2 calls initTransactions on the coordinator, which aborts the open transaction of instance 1. "
        "It sends six entries to ledger-entries, sends its offsets to the transaction, and calls commitTransaction. The "
        "coordinator writes a COMMIT marker into ledger-entries and into the offsets partition.",
        [(("Instance 2", "Inst. 2"), "sky"), (("Coordinator", "Coord."), "stone"), (("ledger-entries", "entries"), "lilac"), (("Offsets", "Offs."), "butter")],
        [("call", 0, 1, "initTransactions"), ("note", 1, ("aborts instance 1", "aborts inst. 1"), "stone"),
         ("call", 0, 2, ("6 entries, in the txn", "6 entries")),
         ("call", 0, 1, ("sendOffsetsToTransaction", "offsets")),
         ("call*", 0, 1, ("commitTransaction", "commit")),
         ("call", 1, 2, ("COMMIT marker", "COMMIT")), ("call", 1, 3, ("COMMIT marker", "COMMIT"))], wide=wide)


FIG1 = figure(
    "One commit makes entries and offset visible",
    "The calls of instance 2 with a transaction, from the top to the bottom.",
    fig1(True), fig1(False),
    "Run of `LedgerDemo txn` on the test Mac: a `read_committed` reader saw 6 entries, a `read_uncommitted` reader 10.")

# ------------------------------------------------------------------ part 3
S2 = """A Kafka transaction is two-phase commit run inside Kafka. The decision is one line in a replicated log, so it does not die with one broker.

The lesson on two-phase commit had a coordinator, participants, and one durable line that decides. Kafka has the same parts:

| Two-phase commit | Kafka transaction |
|---|---|
| The coordinator | The transaction coordinator, one broker |
| The participants | Each partition that the transaction wrote to, and the offsets partition of the group |
| The decision line | `PREPARE_COMMIT` in the internal topic `__transaction_state` |
| Phase 2 | A COMMIT marker in each of those partitions, then `COMPLETE_COMMIT` |

KIP-98, the proposal that added transactions, gives this order. On commit, the coordinator writes `PREPARE_COMMIT` to its log. Then each partition leader writes a COMMIT marker. Then the coordinator writes the final line.

There is no vote. Each participant is a partition that already has the records. If a send failed, the producer knows it, and it aborts.

The log of the coordinator is an ordinary Kafka topic. On the test broker, `__transaction_state` had 50 partitions and `cleanup.policy=compact`. Its replication factor was 1, because the lab has one broker. The broker default, which the same command showed, is 3. When a coordinator broker fails, another broker leads that partition of the log, and it can finish what the old one started. The coordinator log of XA lived on one disk, and that was its weak spot.

What does it cost?

On the test Mac, the perf tool of Kafka sent 200,000 records of 1 KB, three runs each. Without a transaction, it sent 47,000 to 169,000 records a second. With a transaction every 100 ms, it sent 69,000 to 163,000. The other writers on the computer changed the result more than the transactions did.

Confluent measured a cost of about 3% against `acks=all` with one request in flight, with 1 KB records and 100 ms transactions. Not measured here. Source: their blog post from 2017.

Next action: run the box, and find the transactional id of your `LedgerDemo txn` run."""


def fig2(wide):
    return sequence(
        "Sequence: the producer calls commitTransaction. The coordinator writes PREPARE_COMMIT to __transaction_state: the "
        "decision. Then it has a COMMIT marker written into each partition of the transaction, and then it writes "
        "COMPLETE_COMMIT to its log.",
        [("Producer", "sky"), (("Coordinator", "Coord."), "stone"), (("Txn log", "Txn log"), "lilac"), (("Partitions", "Parts"), "lilac")],
        [("call", 0, 1, ("commitTransaction", "commit")),
         ("call*", 1, 2, ("PREPARE_COMMIT", "PREPARE")),
         ("call", 1, 3, ("COMMIT marker in each", "markers")),
         ("call", 1, 2, ("COMPLETE_COMMIT", "COMPLETE"))], wide=wide)


FIG2 = figure(
    "One line in a replicated log decides",
    "The writes of one commit, from the top to the bottom. The partitions are the entries and the offsets.",
    fig2(True), fig2(False),
    "The order of KIP-98. `kafka-transactions.sh describe` showed the end state, `CompleteCommit`, on the test Mac.")

TRY2 = cli("from the labs folder", """
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-transactions.sh \\
  --bootstrap-server localhost:9092 list
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-transactions.sh \\
  --bootstrap-server localhost:9092 describe --transactional-id ledger-61291-0
docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-topics.sh \\
  --bootstrap-server localhost:9092 --describe --topic __transaction_state
""")

# ------------------------------------------------------------------ part 4
S3 = """Set `isolation.level=read_committed` on each reader of a transactional topic. That reader skips aborted records, and it stops at the last stable offset: the first offset of the oldest open transaction.

`TxnDemo` writes to one partition with a transactional producer and a plain one. After each step it prints what each kind of reader gets. On the test Mac, the partition held this after step 4:

1. Offsets 0 and 1: `a` and `b` of a committed transaction. Offset 2: the COMMIT marker.
2. Offset 3: `c` of an aborted transaction. Offset 4: the ABORT marker.
3. Offset 5: `d` from the plain producer.
4. Offset 6: `e` of an open transaction. Offset 7: `f` from the plain producer.

A marker takes an offset, and no reader ever gets it. So a reader sees a gap at 2 and at 4. `kafka-dump-log.sh` showed the two markers as control records: `endTxnMarker: COMMIT` and `endTxnMarker: ABORT`.

The default reader, `read_uncommitted`, got `c`, `e` and `f`. The `read_committed` reader got `a`, `b` and `d`, and `endOffsets` told it to stop at 6. It did not get `f`, which no transaction wrote. A partition gives records in offset order, so it cannot give `f` before `e` is decided. After step 5 committed `e`, the reader got `e` and `f`.

So an open transaction holds back each `read_committed` reader of each partition that it wrote to. The lag of such a reader is measured to the last stable offset. A producer that dies inside a transaction holds them until the coordinator aborts it. kafka-clients 4.4.0 gave `transaction.timeout.ms` a default of 60000 ms. A new copy with the same id ends it sooner, with `initTransactions()`.

A reader on the default setting sees each aborted record. So one reader that forgets `read_committed` gets the repeats of part 1 back.

Next action: run the box, and before step 4 write whether the `read_committed` reader sees `f`."""


def log_cells(wide):
    cells = [("0", "a", "mint"), ("1", "b", "mint"), ("2", "COMMIT", "stone"), ("3", "c", "lilac"),
             ("4", "ABORT", "stone"), ("5", "d", "mint"), ("6", "e open", "acc"), ("7", "f", "mint")]
    label = ("The partition after step 4 of TxnDemo: offsets 0 and 1 hold a and b, 2 a COMMIT marker, 3 the aborted c, "
             "4 an ABORT marker, 5 d, 6 e of the open transaction, 7 f. The last stable offset is 6, so read_committed stops "
             "before e.")
    if wide:
        s = Svg(700, 150, label)
        s.text(350, 18, "partition 0: offset, then value", "cap mute")
        for i, (o, v, hue) in enumerate(cells):
            x = 22 + i * 83
            s.text(x + 35, 44, o, "cap mute")
            s.card(x, 52, 70, 36, v, hue)
        s.line(22 + 6 * 83 - 6.5, 30, 22 + 6 * 83 - 6.5, 100, "ln-r")
        s.text(22 + 6 * 83 - 6.5, 120, "last stable offset: 6", "lbl")
        s.text(22 + 6 * 83 - 6.5, 140, "read_committed stops here", "cap sm mute")
        return s.svg()
    s = Svg(340, 230, label)
    s.text(170, 16, "partition 0: offset, then value", "cap mute")
    for i, (o, v, hue) in enumerate(cells):
        x, y = 12 + (i % 4) * 80, 30 + (i // 4) * 80
        s.text(x + 34, y + 10, o, "cap mute")
        s.card(x, y + 18, 68, 36, v, hue)
    x6 = 12 + 2 * 80 - 6
    s.line(x6, 106, x6, 170, "ln-r")
    s.text(170, 202, "last stable offset: 6", "lbl")
    s.text(170, 220, "read_committed stops at the dashed line", "cap sm mute")
    return s.svg()


FIG3 = figure(
    "An open transaction stops read_committed at 6",
    "One partition after step 4 of `TxnDemo`. Green records count for each reader; c is aborted.",
    log_cells(True), log_cells(False),
    "Run of `TxnDemo` on the test Mac and `kafka-dump-log.sh` of the same partition. `read_committed` saw a, b, d.")

# ------------------------------------------------------------------ part 5
S4 = """A copy of the program that pauses and comes back after its replacement started is a zombie. Kafka refuses its writes, because each `initTransactions()` raises the epoch of the transactional id.

Instance A of the ledger program stops for 40 seconds, for example in a long garbage collection pause. The group decides that A is gone, and instance B starts with the same transactional id. Then A wakes up and goes on, with an open transaction full of entries that B already wrote.

The epoch is a number that only grows. The coordinator and the partition leaders remember the newest epoch of each id, and they refuse a write with an older epoch. This check is called fencing, and the epoch is a fencing token, as in the lesson on leases and fencing tokens.

`ZombieDemo` plays it. On the test Mac, the partition first showed epoch 1 for A, and then epoch 4 after B committed. Then A tried three calls:

- `send` failed with `InvalidProducerEpochException`.
- `commitTransaction` failed with `InvalidProducerEpochException`, with the old epoch 1 in the message.
- `abortTransaction` failed with `ProducerFencedException`.

A `read_committed` reader saw `A: entry pay-1` and `B: entry pay-2`, and nothing that A tried after the fence. The only thing left for A is to close.

Why 1 and then 4, and not 2? The dump of a partition in the part above showed that each marker carries an epoch one higher than the records before it. On the test broker, the feature `transaction.version` was at level 2. In this version, the producer raises its epoch at the end of each transaction. The epochs grow with each run of the demo, because the id `ledger-0` stays.

`sendOffsetsToTransaction` also takes `consumer.groupMetadata()`, with the generation of the group. A member that the group threw out has an old generation, and the coordinator refuses its offsets. Source: the KafkaProducer javadoc of Kafka 4.4.

Next action: run the box, and write which of the three calls of A fail before you read the output."""


def fig4(wide):
    return sequence(
        "Sequence: instance A commits pay-1 with epoch 1 and opens a transaction for pay-2, then freezes. Instance B calls "
        "initTransactions with the same id, which raises the epoch, and commits pay-2 with epoch 4. A wakes up and sends "
        "pay-3 with epoch 1, and the partition answers InvalidProducerEpochException.",
        [(("Instance A", "Inst. A"), "sky"), (("Partition 0", "Part. 0"), "lilac"), (("Instance B", "Inst. B"), "sky")],
        [("call", 0, 1, ("pay-1, commit, epoch 1", "pay-1, epoch 1")), ("call", 0, 1, ("pay-2, open", "pay-2, open")),
         ("note", 0, "freezes", "stone"),
         ("call", 2, 1, ("initTransactions", "init")), ("call", 2, 1, ("pay-2, commit, epoch 4", "pay-2, epoch 4")),
         ("note", 0, ("wakes up", "wakes up"), "stone"),
         ("call", 0, 1, ("send pay-3, epoch 1", "pay-3, epoch 1")),
         ("reply*", 1, 0, ("InvalidProducerEpoch", "old epoch"))], wide=wide)


FIG4 = figure(
    "A newer epoch fences the frozen copy",
    "The writes of the two instances with one transactional id, from the top to the bottom.",
    fig4(True), fig4(False),
    "Run of `ZombieDemo` on the test Mac. A later run showed epochs 6 and 9: the id `ledger-0` keeps its count.")

# ------------------------------------------------------------------ part 6
S5 = """Give each write outside Kafka its own idempotency key. A Kafka transaction covers records in Kafka and offsets in Kafka, and nothing else.

Say the ledger program also inserts a row in PostgreSQL for each payment, or calls the card bank. A batch fails, and the program aborts and retries it. The entries of the first try vanish for `read_committed` readers. The row and the bank call do not vanish: the retry does them a second time.

So send an idempotency key with the bank call, and insert the row with a unique key in the same database transaction as the change. A second insert then fails, and the program skips it. That is the idempotency key of the lesson on the poll loop, at the edge where Kafka stops.

Can Kafka join the database transaction? KIP-939 proposes two-phase commit with an outside coordinator, with new producer calls such as `prepareTransaction()`. Its page lists it as accepted. On the test Mac, `javap` of `KafkaProducer` in kafka-clients 4.4.0 listed only the five calls of this lesson and no `prepareTransaction`. So design as if it does not exist.

The usual way to change a database and Kafka together is the outbox:

1. In one database transaction, write the business row and an outbox row that says what to send.
2. A separate program reads the outbox rows and sends them to Kafka.
3. Each reader drops a repeat by its key, because the sender can send a row two times.

The lesson on two-phase commit ended on this pattern, and the track on stream processing builds it.

Kafka Streams runs the loop of this lesson for you with `processing.guarantee=exactly_once_v2`. The same edge applies: a call from a Streams program to an outside service gets no exactly-once.

Next action: do the box on paper, and mark each write as covered or not covered."""


def fig5(wide):
    return sequence(
        "Sequence: the ledger inserts a row for pay-7 in the database and sends an entry to Kafka inside a transaction. The "
        "batch fails and the ledger aborts, so the entry is hidden. The retry inserts the row for pay-7 again, and sends and "
        "commits the entry.",
        [("Ledger", "sky"), ("Database", "lilac"), ("Kafka", "lilac")],
        [("call", 0, 1, ("INSERT row pay-7", "row pay-7")), ("call", 0, 2, ("entry, in the txn", "entry")),
         ("note", 0, ("error: abort", "abort"), "stone"),
         ("call", 0, 2, ("abortTransaction", "abort")), ("note", 2, ("entry hidden", "hidden"), "mint"),
         ("call*", 0, 1, ("INSERT row pay-7 again", "row again")),
         ("call", 0, 2, ("entry, commit", "commit"))], wide=wide)


FIG5 = figure(
    "The abort hides the entry, not the database row",
    "One batch that fails once and is tried again, from the top to the bottom.",
    fig5(True), fig5(False),
    "Not a lab run: the lab has no database. A unique key on the row turns the second insert into an error.")

# ------------------------------------------------------------------ code from the lab
CMP_J = block(LD_J, "try (var c2 = consumer(input)")
CMP_K = block(LD_K, "consumer().use { c2 ->")
lk = read(TP_SOL).splitlines()
i = next(k for k, l in enumerate(lk) if "fun lastStableOffset()" in l)
j = next(k for k, l in enumerate(lk) if "fun read(from" in l)
DRILL_K = "\n".join(l[4:] for l in lk[i:j + 4]) + "\n"

LEDGER_TXN_OUT = "instance 1: wrote entries for pay-0 .. pay-3 inside a transaction, then crashed before committing\ninstance 2: initTransactions() aborted instance 1's open transaction\ninstance 2: starts at offset 0\ninstance 2: wrote entries for pay-0 .. pay-5, committed offset 6\nread_uncommitted reader sees 10 entries: {pay-0=2, pay-1=2, pay-2=2, pay-3=2, pay-4=1, pay-5=1}\nread_committed   reader sees  6 entries: {pay-0=1, pay-1=1, pay-2=1, pay-3=1, pay-4=1, pay-5=1}\n"
LEDGER_PLAIN_OUT = "instance 1: wrote entries for pay-0 .. pay-3, then crashed before committing\ninstance 2: starts at offset 0\ninstance 2: wrote entries for pay-0 .. pay-5, committed offset 6\nread_uncommitted reader sees 10 entries: {pay-0=2, pay-1=2, pay-2=2, pay-3=2, pay-4=1, pay-5=1}\nread_committed   reader sees 10 entries: {pay-0=2, pay-1=2, pay-2=2, pay-3=2, pay-4=1, pay-5=1}\n"
TXN_OUT = (ROOT / "brief/gen/runs/msg-10/txndemo.txt").read_text()
ZOMBIE_OUT = (ROOT / "brief/gen/runs/msg-10/zombie.txt").read_text()

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-10",
 "format": 2,
 "title": "Transactions and exactly-once",
 "minutes": 65,
 "goal": "By the end, you can make the output and the offset of a consume-transform-produce program one Kafka transaction. You can also say what each kind of reader sees, what fencing stops, and where exactly-once ends.",
 "before": [
  {"id": "msg-06", "idea": "The idempotent producer drops a batch that the same producer sends again, by its producer id and sequence number."},
  {"id": "msg-07", "idea": "A consumer commits its offset after it processed the records, so a crash before the commit repeats them."},
  {"id": "txn-07", "idea": "In two-phase commit, one durable line in the coordinator log decides the outcome, and phase 2 tells each participant."}
 ],
 "warmup": {
  "q": "A program writes entries inside a Kafka transaction, crashes, and the next copy aborts that transaction. Another program reads the topic with the default consumer settings. What does it see?",
  "options": ["Nothing of the aborted transaction: Kafka deletes those records", "Each record, also the aborted ones: the default reader does not skip them",
              "Nothing: the records reach the log only at the commit", "The aborted records, but only after `transaction.timeout.ms`"],
  "answer": 1,
  "why": "On the test Mac, `LedgerDemo txn` left 10 entries in the log for 6 payments. A `read_uncommitted` reader, the default of kafka-clients 4.4.0, saw all 10. A `read_committed` reader saw 6. The records go into the log when they are sent, and an abort only adds a marker."
 },
 "sections": [
  {"h": "Two writes, one crash, four repeats", "body": S0, "figure": FIG0,
   "refs": [{"title": "KafkaProducer (Kafka 4.4 javadoc): idempotent and transactional producer", "url": PRODUCER, "kind": "docs"}],
   "try": {"title": "Crash the ledger between its writes", "minutes": 4,
    "steps": ["From `labs`, start Kafka 4.4.0: `docker compose -f env/kafka.yml up -d --wait`.",
              "Read the two instances in `LedgerDemo`. Instance 1 sends four entries and never commits.",
              "Run the Java or the Kotlin command of the box. " + ADDR,
              "Write the number of entries that you expect, and which payments have two."],
    "code": demo(LD_J, LD_K, "LedgerDemo"),
    "expect": "```text\n" + LEDGER_PLAIN_OUT + "```\n\nThe Java and the Kotlin demo printed the same lines. Each run makes new topics, so each run gives the same output. Without transactions, the `read_committed` reader sees the repeats too."}},
  {"h": "One transaction: entries and offset", "body": S1, "figure": FIG1,
   "refs": [{"title": "KafkaProducer (Kafka 4.4 javadoc): transactions", "url": PRODUCER, "kind": "docs"}],
   "try": {"title": "Run the same crash in a transaction", "minutes": 4,
    "steps": ["Read the `txn` branches of `LedgerDemo`. Instance 2 uses the transactional id of instance 1.",
              "Write what each kind of reader sees: `read_committed` and `read_uncommitted`.",
              "Run the command of the box with `-Pargs=txn`, in Java or in Kotlin."],
    "code": demo(LD_J, LD_K, "LedgerDemo", "txn"),
    "expect": "```text\n" + LEDGER_TXN_OUT + "```\n\nThe log holds 10 entries, as in part 1. The `read_committed` reader skips the 4 aborted ones."}},
  {"h": "Two-phase commit inside Kafka", "body": S2, "figure": FIG2,
   "refs": [{"title": "KIP-98: Exactly once delivery and transactional messaging", "url": KIP98, "kind": "read"},
            {"title": "Confluent: Exactly-once semantics are possible (2017, with the overhead numbers)", "url": CONFLUENT, "kind": "read"}],
   "try": {"title": "Read the coordinator's state", "minutes": 3,
    "steps": ["Run the `list` command of the box. Find the id `ledger-<run>-0` of your `txn` run.",
              "Run `describe` with your id in place of `ledger-61291-0`.",
              "Run the last command, and read the partition count and `cleanup.policy`."],
    "code": TRY2,
    "expect": "`list` prints one line for each transactional id, such as:\n\n```text\nTransactionalId\tCoordinator\tProducerId\tTransactionState\nledger-61291-0 \t1          \t4         \tCompleteCommit\n```\n\n`describe` prints `CompleteCommit`, `TransactionTimeoutMs` 60000, and on the test Mac a `ProducerEpoch` of 3. The last command prints `PartitionCount: 50`, `ReplicationFactor: 1` and `cleanup.policy=compact`. Your ids and producer ids are different."}},
  {"h": "Markers, gaps and the stable offset", "body": S3, "figure": FIG3,
   "refs": [{"title": "Kafka 4.4 consumer configs: isolation.level", "url": "https://kafka.apache.org/44/configuration/consumer-configs/", "kind": "docs"}],
   "try": {"title": "Watch an open transaction hold back f", "minutes": 4,
    "steps": ["Read the five steps at the end of `TxnDemo`.",
              "Before step 4, write whether the `read_committed` reader sees `f`.",
              "Run the Java or the Kotlin command of the box."],
    "code": demo(TD_J, TD_K, "TxnDemo"),
    "expect": "```text\n" + TXN_OUT + "```\n\nThe Java and the Kotlin demo printed the same lines on the test Mac."}},
  {"h": "Fencing a zombie copy", "body": S4, "figure": FIG4,
   "refs": [{"title": "KafkaProducer (Kafka 4.4 javadoc): sendOffsetsToTransaction", "url": PRODUCER, "kind": "docs"}],
   "try": {"title": "Fence a frozen copy", "minutes": 4,
    "steps": ["Read `ZombieDemo`. A commits pay-1, opens a transaction for pay-2, and freezes.",
              "Write which of the three calls of A fail when it wakes up.",
              "Run the Java or the Kotlin command of the box."],
    "code": demo(ZD_J, ZD_K, "ZombieDemo"),
    "expect": "The first Kotlin run on the test Mac:\n\n```text\n" + ZOMBIE_OUT + "```\n\nThe producer id and the epochs grow from run to run, because the id `ledger-0` stays. A second run printed epochs 6 and 9."}},
  {"h": "Where exactly-once ends", "body": S5, "figure": FIG5,
   "refs": [{"title": "KIP-939: Support participation in 2PC", "url": KIP939, "kind": "read"}],
   "try": {"title": "Mark the writes a transaction covers", "minutes": 3,
    "steps": ["The ledger loop writes entries to `ledger-entries` and commits its offset in a transaction.",
              "It also inserts a row in PostgreSQL, calls the card bank, and sends a receipt email.",
              "For each write, mark covered or not covered. Name the fix for each write that is not covered.",
              "Stop Kafka and delete its data: `docker compose -f env/kafka.yml down -v`."],
    "expect": "Covered: the entries and the offset. Not covered: the database row, the bank call and the email. The row needs a unique idempotency key in the same database transaction. The bank call needs an idempotency key that the bank checks. The email needs a key in a table of sent emails, or an outbox row. After an abort and a retry, each of the three runs again."}}
 ],
 "analogy": "Picture the clerk who copies payments from the café notebook into the ledger notebook, with a bookmark in the café notebook. A doorbell stops her after four lines, and a colleague goes on from the bookmark. Four lines are now in the ledger two times.\n\nNow she writes each line and the bookmark move in pencil. At the end of a batch, one line in the office diary says \"batch done\", and the pencil becomes ink. A reader who trusts only ink stops at the first pencil line. A colleague with a newer badge number makes the old one stop writing. The picture breaks at the commit: Kafka never rubs out the pencil of an aborted batch, it only marks it.",
 "in_your_world": "You meet this in each service that reads a topic and writes a topic. Examples are a Kafka Streams app with `exactly_once_v2` and a Spring consumer with a transactional producer. Run `kafka-transactions.sh list` on your cluster to see which programs use transactions. Then check each program that reads their topics: a missing `isolation.level=read_committed` lets each aborted record through.",
 "mistake": "The usual mistake is to turn on transactions and expect each side effect to happen one time. The Kafka writes and the offset are all or nothing. A database row or an HTTP call in the loop runs again after an abort and a retry. Give those writes an idempotency key, or write them through an outbox.",
 "compare": {
  "title": "Instance 2 of LedgerDemo in Java and Kotlin",
  "java": {"title": "LedgerDemo.java", "src": CMP_J},
  "kotlin": {"title": "LedgerDemo.kt", "src": CMP_K},
  "note": "The two versions make the same calls in the same order. In the `txn` branch, the offset goes to `sendOffsetsToTransaction` with `groupMetadata()`, and the consumer never calls `commitSync`. In the plain branch, `flush` and then `commitSync` are two writes. Java closes the two clients with one `try`, Kotlin with two `use` blocks."
 },
 "worked": {
  "title": "Replay the partition of TxnDemo by hand",
  "steps": [
   {"say": "Write each entry with its offset. A marker takes an offset like a record.", "lang": "text",
    "code": "0 a (txn 1)   1 b (txn 1)   2 COMMIT txn 1\n3 c (txn 2)   4 ABORT txn 2\n5 d (plain)   6 e (txn 3, open)   7 f (plain)"},
   {"say": "Find the last stable offset: the first offset of the oldest open transaction. Only txn 3 is open, and it starts at 6.", "lang": "text",
    "code": "open transactions: txn 3 from offset 6\nlast stable offset = 6\nlog end offset     = 8"},
   {"say": "Read with each isolation level. `read_uncommitted` reads to the log end and skips only markers. `read_committed` reads below 6 and skips the aborted range 3 to 4.", "lang": "text",
    "code": "read_uncommitted  0=a 1=b 3=c 5=d 6=e 7=f   stops at 8\nread_committed    0=a 1=b 5=d               stops at 6"},
   {"say": "Commit txn 3. Its marker takes offset 8, nothing is open, and the last stable offset is the log end, 9.", "lang": "text",
    "code": "8 COMMIT txn 3\nread_committed    0=a 1=b 5=d 6=e 7=f       stops at 9"}
  ]
 },
 "lab": {
  "title": "Model the stable offset, then a ledger loop",
  "minutes": 12,
  "needs": ["Docker"],
  "files": ["labs/kafka/src/main/kotlin/sfz/msg/l10/TxnPartition.kt", "labs/kafka/src/main/java/sfz/msg/l10/LedgerTransformer.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 16 failed. `TransactionsOnBrokerTest` starts Kafka 4.4 with Testcontainers.",
   "In `TxnPartition.kt`, write `append`, `end`, `lastStableOffset` and `read`. Several tests replay the run of `TxnDemo` offset by offset.",
   "In `LedgerTransformer.java`, write `init` and `processOnce`: begin, send, `sendOffsetsToTransaction`, commit; on a failure, abort and seek back.",
   "Run the tests until all 16 pass. The broker tests check the abort, the retry and the fence on a real broker."
  ],
  "hints": [
   "Keep a map from a producer id to the first offset of its open transaction. The last stable offset is the smallest value, or the log end.",
   "`read_committed` hides a record when the aborted range of its producer contains its offset. No reader gets a marker.",
   "Catch `ProducerFencedException` before `RuntimeException`: it is a `KafkaException`, and a fenced producer must not abort."
  ],
  "done_when": "All 16 tests in `TxnPartitionTest`, `LedgerTransformerTest` and `TransactionsOnBrokerTest` pass."
 },
 "drill": {
  "title": "The stable offset from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `lastStableOffset` and `read` of the partition model. An open transaction starts at offset 120, and the log ends at 180. Where does a `read_committed` reader stop? Compare with the answer.",
  "answer": {"lang": "kotlin", "src": DRILL_K, "solo": True}
 },
 "recap": [
  "A consume-transform-produce program writes its output and its offset in two writes, so a crash repeats output, and the idempotent producer does not help.",
  "A transaction with a stable `transactional.id` makes the entries and the offset visible together, and an abort only adds a marker.",
  "A Kafka transaction is two-phase commit inside Kafka: `PREPARE_COMMIT` in the replicated `__transaction_state` decides, and the markers finish it.",
  "A `read_committed` reader skips aborted records and stops at the last stable offset, the first offset of the oldest open transaction.",
  "Each `initTransactions()` raises the epoch of the id, so the brokers refuse a zombie copy with an older epoch.",
  "Exactly-once covers Kafka records and offsets only, so a database row or a call outside Kafka still needs an idempotency key or an outbox."
 ],
 "quiz": [
  {"q": "The ledger program uses the idempotent producer, which is on by default, and no transactions. Instance 1 writes entries for pay-0 to pay-3 and crashes before it commits. Instance 2 writes them again. Why does the broker keep the second copies?",
   "options": ["The idempotent producer only drops repeats inside one batch", "Instance 2 has a new producer id, so its entries are new records", "The broker checks sequence numbers only with `acks=1`", "The broker drops them, and the repeats come from the consumer"],
   "answer": 1,
   "why": "The broker drops a resend with the same producer id and sequence number. A new copy of the program gets a new producer id. A transactional id links the copies: the new copy's `initTransactions()` aborts what the old copy left open.",
   "from": "msg-06"},
  {"q": "A ledger loop catches a `KafkaException` in the middle of a batch, calls `abortTransaction()`, and polls again. What happens to the batch?",
   "options": ["The next transaction handles it again", "The broker delivers it again after the abort", "It is skipped, because the position of the consumer is past it", "Its entries are deleted from the output topic"],
   "answer": 2,
   "why": "The read moved the position. The abort hides the entries from `read_committed` readers, but the next poll starts after the batch. Seek each partition back to the first record of the batch after the abort."},
  {"q": "A producer opens a transaction on a partition at offset 120 and then hangs. Plain producers write records 121 to 180. What does a `read_committed` reader get?",
   "options": ["Records up to 119, until the transaction ends or times out", "Records 121 to 180, because no transaction wrote them", "Each record, because plain records are always visible", "Nothing at all from the partition"],
   "answer": 0,
   "why": "The last stable offset is 120, the first offset of the oldest open transaction. A partition gives records in offset order, so the reader waits there. In `TxnDemo`, the reader did not get `f` while `e` was open. The coordinator aborts the hung transaction after `transaction.timeout.ms`, 60000 ms by default."},
  {"q": "Instance A pauses, and instance B starts with the same transactional id and commits. A wakes up and calls `commitTransaction()`. What happens?",
   "options": ["The commit works, because A started the transaction first", "The commit waits until B closes", "The broker refuses it, because A has an older epoch", "The broker commits both and drops the repeats"],
   "answer": 2,
   "why": "B's `initTransactions()` raised the epoch. On the test Mac, A's commit failed with `InvalidProducerEpochException`, and its abort with `ProducerFencedException`. A `read_committed` reader saw only A's first transaction and B's."},
  {"q": "A team turns on transactions so that each payment is posted exactly once. The loop also inserts a row in PostgreSQL. A batch aborts and runs again. What happens to the rows of the first try?",
   "options": ["Kafka rolls them back with the abort", "They stay, and the retry inserts them again", "PostgreSQL waits for the Kafka commit", "They are hidden from `read_committed` readers"],
   "answer": 1,
   "why": "A Kafka transaction covers Kafka records and offsets. The rows of the first try are committed in PostgreSQL, so the retry writes them again. A unique idempotency key in the same database transaction stops the second row."}
 ],
 "terms": [
  {"term": "Consume-transform-produce", "plain": "A program that reads records, computes, writes records to another topic, and commits its offset."},
  {"term": "transactional.id", "plain": "A stable name for one copy of a producer. Kafka uses it to find the coordinator and to fence older copies."},
  {"term": "Transaction coordinator", "plain": "The broker that keeps the transactions of an id in `__transaction_state` and has the markers written."},
  {"term": "Transaction marker", "plain": "A control record, COMMIT or ABORT, in each partition of a transaction. It takes an offset, and no reader gets it."},
  {"term": "isolation.level", "plain": "A consumer setting. `read_uncommitted`, the default, returns each record; `read_committed` skips aborted and open transactions."},
  {"term": "Last stable offset (LSO)", "plain": "The first offset of the oldest open transaction of a partition. A `read_committed` reader stops there."},
  {"term": "Zombie", "plain": "An old copy of a program that its replacement took over, and that keeps running, for example after a long pause."},
  {"term": "Fencing", "plain": "Refusing writes with an older epoch of a transactional id, so a zombie cannot commit."}
 ],
 "explain_back": {
  "prompt": "A colleague wants Kafka transactions in the ledger program so that each payment is posted exactly once. The program reads `payments`, writes `ledger-entries`, and inserts a row in a database for each payment. Explain what transactions give, what they do not give, and what else is necessary.",
  "answer": "Transactions make the entries and the offset on `payments` visible together or not at all, so a crash does not repeat entries for `read_committed` readers. Each copy needs a stable `transactional.id`, so a restarted copy aborts the old open transaction and fences the old copy. Each reader of `ledger-entries` must set `read_committed`, and the loop must seek back after each abort. The database row is not covered: after an abort and a retry, it is written again. So the row needs an idempotency key with a unique constraint in the same database transaction, or an outbox."
 },
 "deeper": {
  "minutes": 10,
  "body": "A `read_committed` fetch response carries a list of aborted transactions for the range that it returns: a producer id and a first offset. The consumer drops the records of those producers up to the matching ABORT marker. The broker keeps an index of aborted transactions next to each segment file, the `.txnindex` file. Source: KIP-98.\n\nKafka Streams with `processing.guarantee=exactly_once_v2` runs one transactional producer for each stream thread, with the input offsets and the state changes in the same transaction. With a commit every 100 ms, Confluent measured a throughput cost of 15% for 1 KB records and 30% for 100-byte records. With a commit every 30 seconds, 1 KB records showed no cost. Not measured here. Source: the Confluent blog post on exactly-once semantics (2017).\n\nKIP-939 proposes to let an outside coordinator, such as the transaction manager of a database, include a Kafka transaction in its two-phase commit. Its page lists it as accepted. kafka-clients 4.4.0 does not have its calls."
 },
 "sources": [
  {"title": "KafkaProducer (Kafka 4.4 javadoc)", "url": PRODUCER},
  {"title": "KIP-98: Exactly once delivery and transactional messaging", "url": KIP98},
  {"title": "Confluent: Exactly-once semantics are possible (2017)", "url": CONFLUENT},
  {"title": "KIP-939: Support participation in 2PC", "url": KIP939}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg10_stage.py)
from msg10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
