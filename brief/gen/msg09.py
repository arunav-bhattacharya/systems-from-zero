"""Lesson msg-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg09.py

The running example: the ledger reads payments from one partition of `ledger-payments`. pay-2 meets a card bank that
times out twice, and pay-3, a capture of acct-7, has the amount `12x50`. Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max, Kafka 4.4.0 in Docker, kafka-clients 4.4.0) or from a source that the text
names. The runs are listed in brief/retrofit/msg-09.md. This is a pairs lesson: each Java sample has its Kotlin twin.
No stage: another agent adds it later.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

read = lambda p: (ROOT / p).read_text()
D = "labs/kafka/src/demo/"
PP_J, PP_K = D + "java/sfz/msg/l09/demo/PoisonPillDemo.java", D + "kotlin/sfz/msg/l09/demo/PoisonPillDemo.kt"
DL_J, DL_K = D + "java/sfz/msg/l09/demo/DeadLetterDemo.java", D + "kotlin/sfz/msg/l09/demo/DeadLetterDemo.kt"
JD = "https://kafka.apache.org/44/javadoc/org/apache/kafka/"
CONSUMER = JD + "clients/consumer/KafkaConsumer.html"
RDE = JD + "common/errors/RecordDeserializationException.html"
RABBIT = "https://www.rabbitmq.com/docs/quorum-queues"
SPRING = "https://docs.spring.io/spring-kafka/reference/kafka/annotation-error-handling.html"
DLT_READ = ("docker compose -f env/kafka.yml exec kafka /opt/kafka/bin/kafka-console-consumer.sh \\\n"
            "  --bootstrap-server localhost:9092 --topic ledger-payments.DLT --partition 0 --offset earliest \\\n"
            "  --formatter-property print.key=true --formatter-property print.headers=true --timeout-ms 10000\n")


def span(path, start, stop):
    """The lines of a lab file from the first line that contains `start` to the next line that contains `stop`."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if start in l)
    j = next(k for k in range(i + 1, len(lines)) if stop in lines[k])
    out = lines[i:j + 1]
    pad = min(len(l) - len(l.lstrip()) for l in out if l.strip())
    return "\n".join(l[pad:] for l in out) + "\n"


def demo(pj, pk, main, args=""):
    a = f" -Pargs={args}" if args else ""
    return {"lang": "java", "title": pj.rsplit("/", 1)[1], "src": read(pj), "file": pj,
            "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l09.demo.{main}{a}",
            "alt": {"lang": "kotlin", "title": pk.rsplit("/", 1)[1], "src": read(pk), "file": pk,
                    "run": f"./gradlew :kafka:demo -Pmain=sfz.msg.l09.demo.{main}Kt{a}"}}


ADDR = "The demos use `localhost:9092`. To use another address, set `KAFKA_BOOTSTRAP` before the command."

# ------------------------------------------------------------------ part 1
S0 = """A record that fails each time you process it stops its whole partition. Nothing in a Kafka consumer group counts the attempts, so nothing gives up on the record. That record is a poison pill.

The example is the ledger, the program that keeps the balance of each account. It reads the topic `ledger-payments` and applies each payment. One payment arrives with the amount `12x50`, because a form let a letter through. `toLong()` throws `NumberFormatException` on it, and it throws on each try.

The ledger uses the loop of the lesson on the poll loop: it commits its offset after the full batch. So the exception escapes before the commit, and the program crashes. Something restarts it. The new consumer starts at the committed offset, applies the same good payments again, and reaches `12x50` again.

`PoisonPillDemo` plays three restarts on six amounts. On the test Mac, each try applied offsets 0 and 1 and then crashed. At the end, the committed offset was 0 of 6: a lag of 6. Nothing printed a warning from Kafka.

Why does the log not skip the record? A partition has one bookmark for each group: the committed offset. It means "each record before this one is done". The bookmark cannot pass a record that is not done. So each payment behind `12x50` waits. At 30 payments a second, that is 108,000 payments an hour.

The other partitions keep their own bookmarks, and they keep flowing. So the total lag of the group grows slowly, and the problem is easy to miss. Alert on the lag of each partition, not only on the sum.

A queue broker behaves differently. A RabbitMQ quorum queue counts the deliveries of each message. Since RabbitMQ 4.0, it drops the message after 20 deliveries by default, or moves it to a dead-letter exchange if one is set. Not measured. Source: the RabbitMQ docs on quorum queues. A Kafka consumer must do this work in its own code.

Next action: run the box, and write the committed offset that you expect before you read it."""


def fig0(wide):
    return sequence(
        "Sequence: the ledger polls payments-0 from offset 0, applies offsets 0 and 1, and crashes on 12x50 before it "
        "commits. After the restart it asks for the committed offset, gets 0, and polls from offset 0 again.",
        [("Ledger", "sky"), (("Partition 0", "Part. 0"), "lilac"), (("Offsets", "Offset"), "butter")],
        [("call", 0, 1, "poll from offset 0"), ("reply", 1, 0, "offsets 0 to 5"),
         ("note", 0, ("apply 0 and 1", "apply 0, 1"), "mint"),
         ("note", 0, ("offset 2: 12x50 throws", "12x50 throws"), "acc", ("crash, no commit", "no commit")),
         ("call", 0, 2, ("after restart: where?", "where?")), ("reply", 2, 0, "0"),
         ("call", 0, 1, "poll from offset 0"), ("note", 0, ("12x50 throws again", "throws again"), "stone")], wide=wide)


FIG0 = figure(
    "Each restart reads 12x50 again, offset 0 stays",
    "The messages of one crash and one restart, from the top to the bottom.",
    fig0(True), fig0(False),
    "Run of `PoisonPillDemo` on the test Mac: three tries, each crashed at offset 2. The committed offset stayed 0 of 6.")

# ------------------------------------------------------------------ part 2
S1 = """Retry a transient failure a few times with a growing wait. Send each record that still fails to a dead-letter topic, wait for the broker to confirm it, and only then commit.

First, sort the failure. The type of the exception is the only clue that the consumer has.

- A transient failure means the record is good, and something around it failed for one second or one minute. The card bank timed out, or a database was busy. The same call can work a second later.
- A permanent failure means the record or the code is wrong: `12x50`, an unknown currency, a bug. A retry fails in the same way, and it only holds up the partition.

Keep a short list of transient exceptions, and treat all others as permanent. A retry has two rules. Cap the attempts, because a retry with no end is a poison pill again. Make the wait grow, so a slow bank does not get each retry at the same moment. A wait that doubles after each attempt is exponential backoff.

The retries run inside the poll loop. So they must fit inside `max.poll.interval.ms`. If the loop does not call `poll` in that time, the consumer leaves its group. On the test Mac, kafka-clients 4.4.0 gave its default as 300000 ms: 5 minutes.

When the attempts end, write the record to a dead-letter topic (DLT), such as `ledger-payments.DLT`. A DLT is a topic for records that the consumer gave up on. The dead letter keeps the key and the value. It adds headers, small named values next to the key and the value: the original topic, partition and offset, and the exception.

The order is the safety. `send(...).get()` waits for the ack of the broker, and the commit comes after it. If the DLT write fails, nothing is committed, and the batch comes back after a restart. That is the at-least-once rule of the poll loop, applied to failures. A record that you log and skip is a payment that you lose.

`DeadLetterDemo` ran this loop on the test Mac. pay-2 failed two times, with waits of 100 ms and 200 ms. Attempt 3 applied it. pay-3 went to the DLT at once, and the ledger committed offset 8.

Next action: run the box, and mark each payment as applied, retried or dead-lettered before you read the output."""


def fig1(wide):
    return sequence(
        "Sequence: the ledger calls the card bank for pay-2, which times out twice; after waits of 100 and 200 ms the third "
        "call works. pay-3 has 12x50, so the ledger sends a dead letter with headers to the DLT, gets the ack, and only then "
        "commits offset 8.",
        [("Ledger", "sky"), (("Card bank", "Bank"), "peach"), (("DLT topic", "DLT"), "lilac"), (("Offsets", "Offset"), "butter")],
        [("call", 0, 1, ("pay-2, attempt 1", "pay-2")), ("reply", 1, 0, "timeout"),
         ("note", 0, ("wait 100 ms, then 200 ms", "100, 200 ms"), "stone"),
         ("call", 0, 1, ("pay-2, attempt 3", "attempt 3")), ("reply", 1, 0, "ok"),
         ("note", 0, ("pay-3: 12x50, no retry", "pay-3: 12x50"), "stone"),
         ("call*", 0, 2, ("dead letter + headers", "dead letter")), ("reply", 2, 0, "ack"),
         ("call", 0, 3, ("commit offset 8", "commit 8"))], wide=wide)


FIG1 = figure(
    "The dead letter is acked before the commit",
    "The messages of one batch of eight payments, from the top to the bottom.",
    fig1(True), fig1(False),
    "Run of `DeadLetterDemo` on the test Mac. If the DLT write fails, the commit does not occur, and the batch comes back.")

# ------------------------------------------------------------------ part 3 (the video "retry-topics" sits here)
S2 = """Move a payment that waits for a slow service to a retry topic, commit, and carry on with the main partition. A second consumer tries the payment again after a fixed delay.

Why not wait in the loop? Say the card bank is down for 3 minutes, and 30 payments arrive each second. The loop of the box above waits 100 ms and 200 ms, so it gives up after about 0.3 seconds. Each payment of those 3 minutes goes to the DLT: 30 × 180 = 5,400 good payments for a person to replay. Make the waits 30 seconds, and one payment holds its partition for minutes. Six waits of 30 seconds use 3 of the 5 minutes of `max.poll.interval.ms`.

A log cannot hold one record back while the rest go past. Its bookmark is one number for each partition. So the wait goes to other topics, a staircase with one delay for each step:

1. The main consumer fails a payment after its quick retries. It writes the payment to `ledger-payments.retry-10s`, waits for the ack, and commits.
2. A second consumer group reads `retry-10s`. Each record has a timestamp, so the record is due 10 seconds after it.
3. If the record at the head is not due yet, the consumer calls `pause` on that partition and keeps calling `poll`.
4. When the record is due, it calls `resume` and tries the payment again.
5. A second failure sends the payment one step down, to `retry-1m`. The last step is the DLT.

The Kafka 4.4 javadoc says that `poll` returns no records from a paused partition, and that `pause` does not start a rebalance. So the consumer stays in its group, and it does not sleep. Not measured: this lesson has no demo of retry topics.

Use one delay for each topic. All records of `retry-10s` wait the same 10 seconds, so they come due in the order of the log. The consumer only watches the record at the head.

Libraries build the staircase. In Spring for Apache Kafka, the annotation `@RetryableTopic` gives non-blocking retries through retry topics. Source: the Spring for Apache Kafka 4.2.1 docs. The staircase has one cost that no library hides: the payment left its partition, and the payments behind it go first.

Next action: do the box on paper, and compare your two numbers with the answer."""


def fig2(wide):
    return flow("Flow in four stages: a payment that fails in ledger-payments goes to ledger-payments.retry-10s, then to "
                "ledger-payments.retry-1m, then to ledger-payments.DLT, where a person replays it.",
                [(("ledger-payments", "ledger-payments"), ("main consumer", "main consumer, full speed"), "lilac"),
                 (("retry-10s", "ledger-payments.retry-10s"), ("due after 10 s", "paused until due after 10 s"), "acc"),
                 (("retry-1m", "ledger-payments.retry-1m"), ("due after 1 min", "paused until due after 1 min"), "lilac"),
                 (("DLT", "ledger-payments.DLT"), ("a person replays", "a person fixes and replays"), "stone")], wide=wide)


FIG2 = figure(
    "A failed payment steps down to longer waits",
    "The topics that one payment can pass through, from left to right. Each topic has one delay.",
    fig2(True), fig2(False),
    "The pattern of the Spring for Apache Kafka docs on non-blocking retries. Not measured: the lab has no retry-topic demo.")

# ------------------------------------------------------------------ part 4
S3 = """Once a record of an account goes to the DLT, send each later record of that account after it. That keeps the payments of the account in order. This step is called parking the key.

Look at acct-7 in the run of `DeadLetterDemo`. A card payment has up to three records. `authorize` asks the bank to hold money. `capture` moves it to the shop, and `refund` gives it back.

The payment pay-1 authorizes 25.00. Then pay-3 captures 12.50, but its amount is `12x50`, so it goes to the DLT. Then pay-5 refunds 12.50, and the ledger applied it: a refund of money that never moved. The next morning, a person fixes pay-3 and replays it, and the capture lands after its own refund.

The lesson on keys and partitions promised that one account stays in order, because its records share a key and so a partition. The DLT broke that promise. A retry topic breaks it in the same way, for a shorter time.

With `park`, the demo keeps a map from an account to the offset that it waits behind. On the test Mac, pay-5 and pay-7 went to the DLT with the message `parked behind offset 11`. The other accounts went on as before, and the ledger committed offset 16. When pay-3 is fixed, the replay tool sends the three dead letters of acct-7 back in their order. The idempotency key of each payment stops a replay from being applied two times.

Where does the map live? The demo and the lab keep it in memory. After a restart or a rebalance, the new owner of the partition starts with an empty map. Then the next payment of acct-7 goes straight through. Keep the parked keys where they survive, for example in a table of the ledger database. Load them in `onPartitionsAssigned`.

Park when the records of a key build on each other: balances, and steps that must come in order. A receipt email does not need it. Alert on each parked account. Parking turns a stuck partition into one stuck customer, and that customer still needs a person.

Next action: run the box, and say what happens to pay-5 and pay-7 before you read the output."""


def lane(parked):
    """One version of acct-7: the records in the ledger column or the DLT column."""
    rows = [("pay-1 authorize", False), ("pay-3 capture", True), ("pay-5 refund", parked), ("pay-7 authorize", parked)]

    def draw(s, x, y):
        s.text(x + 80, y + 12, "ledger applied", "cap mute")
        s.text(x + 240, y + 12, "DLT", "cap mute")
        for i, (t, dlt) in enumerate(rows):
            hue = "acc" if (parked and t == "pay-5 refund") else ("lilac" if dlt else "mint")
            s.card(x + (166 if dlt else 4), y + 24 + i * 38, 150, 30, t, hue)
    return draw


L3 = ("Two versions of the four payments of acct-7. Without parking, pay-1, pay-5 and pay-7 are applied and only pay-3 "
      "is in the DLT. With parking, pay-1 is applied, and pay-3, pay-5 and pay-7 are in the DLT in their order.")
V3 = [("Skip: acct-7 goes on", lane(False)), ("Park: acct-7 waits", lane(True))]
FIG3 = figure(
    "Parking keeps the refund behind its capture",
    "Where each payment of acct-7 ends, without and with parking. Other accounts are the same in both.",
    compare(L3, 176, *V3), compare(L3, 176, *V3, wide=False),
    "Runs of `DeadLetterDemo` and `DeadLetterDemo park` on the test Mac. With parking, the DLT holds offsets 11, 13 and 15.")

# ------------------------------------------------------------------ part 5
S4 = """If the bytes of a record do not deserialize, `poll` itself throws, and it throws again on each call. Save the bytes of the record, then `seek` past it.

The failures above were in your handler. A failure can also occur inside `poll`, in the deserializer: the code that turns the bytes of a record back into an object. It fails on bytes that it does not expect, for example from a producer that changed its format.

`PoisonPillDemo deserialize` puts the parse of the amount into the value deserializer. On the test Mac, the first `poll` returned offsets 0 and 1, and the consumer committed them. The next `poll` threw `RecordDeserializationException` at offset 2, and the position of the consumer stayed at 2. A restart did not help: the second and third tries threw at offset 2 again. The client also logged one ERROR line for each throw.

The handler never sees this record, so the code of the parts above cannot dead-letter it. The way past is `seek(partition, offset + 1)`. On the third try, the demo did that, and it applied offsets 3, 4 and 5. The committed offset became 6, and the lag 0. The demo printed the cost: offset 2 is skipped, and nobody will see it again.

Save the record before the seek. The exception carries what a dead letter needs. With `javap` on kafka-clients 4.4.0, `RecordDeserializationException` has these methods:

1. `topicPartition()` and `offset()`, for the headers.
2. `keyBuffer()` and `valueBuffer()`, the raw bytes.
3. `headers()` and `timestamp()`, from the original record.

Write those bytes to the DLT with a producer that sends bytes, wait for the ack, then seek and commit. Another way is to read each record as plain bytes and deserialize it in the handler. Then a bad record is an ordinary handler failure, and the loop of the parts above sends it to the DLT.

Next action: run the box, and find the line where the position stays at 2."""


def fig4(wide):
    return sequence(
        "Sequence: the ledger calls poll, the consumer client fails to deserialize offset 2 and throws "
        "RecordDeserializationException; the position stays 2, and the next poll throws again. The ledger calls seek to 3, "
        "and the next poll returns offsets 3 to 5.",
        [("Ledger code", "sky"), (("KafkaConsumer", "Consumer"), "butter")],
        [("call", 0, 1, "poll()"), ("note", 1, ("offset 2: bytes 12x50 fail", "offset 2 fails"), "stone"),
         ("reply", 1, 0, ("RecordDeserializationException", "the exception")),
         ("note", 1, "position stays 2", "butter"),
         ("call", 0, 1, "poll() again"), ("reply", 1, 0, "the same exception"),
         ("call*", 0, 1, "seek(tp, 3)"), ("call", 0, 1, "poll()"), ("reply", 1, 0, "offsets 3 to 5")], wide=wide)


FIG4 = figure(
    "Only a seek moves past a bad record",
    "The calls between the ledger and its consumer client, from the top to the bottom.",
    fig4(True), fig4(False),
    "Run of `PoisonPillDemo deserialize` on the test Mac. Without saved bytes, the seek loses offset 2.")

# ------------------------------------------------------------------ code from the lab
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


CMP_J = block(DL_J, "static void deadLetter(")
CMP_K = block(DL_K, "private fun deadLetter(")
DRILL_J = block(DL_J, "for (int attempt = 1; attempt <= 3; attempt++) {")
DRILL_K = block(DL_K, "for (attempt in 1..3) {")


# ------------------------------------------------------------------ the record
L = {
 "id": "msg-09",
 "format": 2,
 "title": "Failure handling: poison pills, retries and dead letters",
 "minutes": 60,
 "goal": "By the end, you can stop one bad record from holding up a partition. You retry a transient failure, move a permanent one to a dead-letter topic, and keep each account in order.",
 "before": [
  {"id": "msg-07", "idea": "An at-least-once consumer commits its offset only after it processed the records, so a crash before the commit repeats them."},
  {"id": "msg-05", "idea": "Records with the same key go to the same partition, and a partition keeps their order."},
  {"id": "msg-08", "idea": "A consumer that does not call `poll` within `max.poll.interval.ms` leaves its group."}
 ],
 "warmup": {
  "q": "A payment has the amount `12x50`, so its parse fails each time. The ledger lets the exception escape, crashes, and restarts. It commits only after a full batch. What is the committed offset after three restarts, with six records in the partition?",
  "options": ["6: Kafka skips a record that fails three times", "0: each restart reads the same records and crashes again",
              "3: Kafka moves the bad record aside after a few tries", "2: the good records before it are committed alone"],
  "answer": 1,
  "why": "On the test Mac, `PoisonPillDemo` printed `committed offset 0 of 6: lag 6` after three tries. A consumer group has no count of attempts and no dead-letter topic. Each restart starts at the committed offset, applies offsets 0 and 1 again, and crashes at offset 2 before the commit of the batch."
 },
 "sections": [
  {"h": "A poison pill stops its partition", "body": S0, "figure": FIG0,
   "refs": [{"title": "RabbitMQ: Quorum queues, poison message handling", "url": RABBIT, "kind": "docs"}],
   "try": {"title": "Watch a poison pill hold offset 0", "minutes": 4,
    "steps": ["From `labs`, start Kafka 4.4.0: `docker compose -f env/kafka.yml up -d --wait`.",
              "Read `PoisonPillDemo`. Each try is a new consumer, as after a crash and a restart.",
              "Run the Java or the Kotlin command of the box. " + ADDR,
              "Write the committed offset that you expect. Then read the last line."],
    "code": demo(PP_J, PP_K, "PoisonPillDemo"),
    "expect": "```text\ntry 1: offset 0 applied 1000 cents\ntry 1: offset 1 applied 2500 cents\ntry 1: crashed: java.lang.NumberFormatException: For input string: \"12x50\"; no commit\ntry 2: offset 0 applied 1000 cents\ntry 2: offset 1 applied 2500 cents\ntry 2: crashed: java.lang.NumberFormatException: For input string: \"12x50\"; no commit\ntry 3: offset 0 applied 1000 cents\ntry 3: offset 1 applied 2500 cents\ntry 3: crashed: java.lang.NumberFormatException: For input string: \"12x50\"; no commit\ncommitted offset 0 of 6: lag 6\n```\n\nThe Java and the Kotlin demo printed the same lines on the test Mac. Each run makes a new topic, so each run gives the same output."}},
  {"h": "Retry, then dead-letter, then commit", "body": S1, "figure": FIG1,
   "refs": [{"title": "KafkaConsumer (Kafka 4.4 javadoc): detecting consumer failures", "url": CONSUMER, "kind": "docs"}],
   "try": {"title": "Retry pay-2, dead-letter pay-3", "minutes": 4,
    "steps": ["Keep Kafka running. Read the `for (attempt ...)` loop of `DeadLetterDemo`.",
              "Mark each of the eight payments: applied, retried or dead-lettered.",
              "Run the Java or the Kotlin command of the box.",
              "Read the DLT with its headers: run the command under the box from `labs`."],
    "code": demo(DL_J, DL_K, "DeadLetterDemo"),
    "expect": "```text\noffset 0 acct-1 pay-0,authorize,1000: applied\noffset 1 acct-7 pay-1,authorize,2500: applied\noffset 2 acct-3 pay-2,authorize,4000: attempt 1 failed (card issuer timed out), retry in 100 ms\noffset 2 acct-3 pay-2,authorize,4000: attempt 2 failed (card issuer timed out), retry in 200 ms\noffset 2 acct-3 pay-2,authorize,4000: applied on attempt 3\noffset 3 acct-7 pay-3,capture,12x50: NumberFormatException, no retry -> ledger-payments.DLT\noffset 4 acct-1 pay-4,capture,1000: applied\noffset 5 acct-7 pay-5,refund,1250: applied\noffset 6 acct-3 pay-6,capture,4000: applied\noffset 7 acct-7 pay-7,authorize,3000: applied\ncommitted offset 8: the partition is not stuck\n```\n\nThe DLT command:\n\n```text\n" + DLT_READ + "```\n\nIt prints one dead letter, then a `TimeoutException` after 10 seconds, which only ends the read:\n\n```text\ndlt.original.topic:ledger-payments,dlt.original.partition:0,dlt.original.offset:3,dlt.exception.class:java.lang.NumberFormatException,dlt.exception.message:For input string: \"12x50\"\tacct-7\tpay-3,capture,12x50\nProcessed a total of 1 messages\n```\n\nThe topic keeps its records, so a second run starts at offset 8."}},
  {"h": "Long waits go to retry topics", "body": S2, "figure": FIG2,
   "refs": [{"title": "KafkaConsumer (Kafka 4.4 javadoc): pause and resume", "url": CONSUMER, "kind": "docs"},
            {"title": "Spring for Apache Kafka 4.2: handling exceptions", "url": SPRING, "kind": "docs"}],
   "try": {"title": "Price an outage of 3 minutes", "minutes": 3,
    "steps": ["The card bank is down for 3 minutes, and 30 payments arrive each second.",
              "With the quick retries of `DeadLetterDemo`, how many payments go to the DLT?",
              "With retry topics of 10 seconds and 1 minute, how long does the main partition wait?"],
    "expect": "Quick retries: each payment of the 3 minutes fails after about 0.3 seconds, so 30 × 180 = 5,400 good payments go to the DLT. Retry topics: the main partition does not wait. Each failed payment goes to `retry-10s` with one write and one commit. A payment that still fails after the two steps goes to the DLT. So an outage of 3 minutes still sends the payments of its first 2 minutes there. Make the last delay longer than the outages that you expect."}},
  {"h": "Park the key to keep order", "body": S3, "figure": FIG3,
   "refs": [{"title": "ConsumerRebalanceListener (Kafka 4.4 javadoc)", "url": JD + "clients/consumer/ConsumerRebalanceListener.html", "kind": "docs"}],
   "try": {"title": "Park acct-7 behind its capture", "minutes": 4,
    "steps": ["Write what happens to pay-5 and pay-7 with parking.",
              "Run the command of the box with `-Pargs=park`, in Java or in Kotlin.",
              "Read the DLT again with the command of the part above."],
    "code": demo(DL_J, DL_K, "DeadLetterDemo", "park"),
    "expect": "The offsets continue from the first run:\n\n```text\noffset 11 acct-7 pay-3,capture,12x50: NumberFormatException, no retry -> ledger-payments.DLT\noffset 12 acct-1 pay-4,capture,1000: applied\noffset 13 acct-7 pay-5,refund,1250: parked behind offset 11 -> ledger-payments.DLT\noffset 14 acct-3 pay-6,capture,4000: applied\noffset 15 acct-7 pay-7,authorize,3000: parked behind offset 11 -> ledger-payments.DLT\ncommitted offset 16: the partition is not stuck\n```\n\nThe first five lines (pay-0 to pay-2) are as in the first run, at offsets 8 to 10. The DLT now has four records. The last two have `dlt.exception.class:sfz.ParkedKey` and `dlt.exception.message:parked behind offset 11`. Your offsets are different if you ran the demo more times."}},
  {"h": "When poll itself throws", "body": S4, "figure": FIG4,
   "refs": [{"title": "RecordDeserializationException (Kafka 4.4 javadoc)", "url": RDE, "kind": "docs"}],
   "try": {"title": "Seek past a record poll cannot read", "minutes": 4,
    "steps": ["Run the command of the box with `-Pargs=deserialize`, in Java or in Kotlin.",
              "Find the line where the position stays at 2, and the line of the seek.",
              "Stop Kafka and delete its data: `docker compose -f env/kafka.yml down -v`."],
    "code": demo(PP_J, PP_K, "PoisonPillDemo", "deserialize"),
    "expect": "Without the ERROR lines of the client:\n\n```text\ntry 1: offset 0 applied 1000 cents\ntry 1: offset 1 applied 2500 cents\ntry 1: poll threw RecordDeserializationException at offset 2 (java.lang.NumberFormatException: For input string: \"12x50\"); position stays 2\ntry 2: poll threw RecordDeserializationException at offset 2 (java.lang.NumberFormatException: For input string: \"12x50\"); position stays 2\ntry 3: poll threw RecordDeserializationException at offset 2 (java.lang.NumberFormatException: For input string: \"12x50\"); position stays 2\ntry 3: seek to 3: offset 2 is skipped, and nobody will see it again\ntry 3: offset 3 applied 4000 cents\ntry 3: offset 4 applied 990 cents\ntry 3: offset 5 applied 7000 cents\ncommitted offset 6 of 6: lag 0\n```\n\nBefore each throw, the client logs one line that starts with `[main] ERROR ... CompletedFetch` and names the deserializers."}}
 ],
 "analogy": "Picture the coffee counter with slips on a rail. The barista makes the drinks in the order of the slips and moves a bookmark past each slip that is done. A slip that nobody can read stops the barista, and each order behind it waits. A slip that waits for the milk delivery goes to a second rail with a time on it: a retry topic.\n\nA slip that cannot be made goes on a spike for the manager, with a note: the dead-letter topic. The next slips of the same customer go on the spike behind it: a parked key. The picture breaks at the bookmark. A barista can skip one slip and come back, but a Kafka offset only says \"each slip before this one is done\".",
 "in_your_world": "You meet this in each service that consumes payments, orders or events from Kafka, and in Spring with its error handler and `@RetryableTopic`. Find what your consumer does with an exception today: crash and restart, log and skip, or a DLT. Check that each DLT has an owner, an alert and a replay tool. Alert on the lag of each partition, because one stuck partition hides in the sum.",
 "mistake": "The usual mistake is to log the exception and commit past the record, so that the partition moves on. The payment is then in no place: not applied and not in a DLT, and no tool reports it. Send the record to a DLT with its origin in the headers, wait for the ack with `send(...).get()`, and commit after that.",
 "compare": {
  "title": "Build and send a dead letter in Java and Kotlin",
  "java": {"title": "DeadLetterDemo.java", "src": CMP_J},
  "kotlin": {"title": "DeadLetterDemo.kt", "src": CMP_K},
  "note": "The two versions send the same record. Header values are bytes, so each number becomes text first. Kotlin `toByteArray()` uses UTF-8, and Java `getBytes()` uses the default charset, which is UTF-8 since JDK 18. The record has no partition, so the producer picks it from the key, and the dead letters of one account stay in one partition. `get()` waits for the ack."
 },
 "worked": {
  "title": "Decide each record of one batch",
  "steps": [
   {"say": "List the batch and the result of the first call to the handler. The transient list has one entry: `IssuerTimeout`.", "lang": "text",
    "code": "offset 0  acct-1  pay-0  ok\noffset 1  acct-7  pay-1  ok\noffset 2  acct-3  pay-2  IssuerTimeout\noffset 3  acct-7  pay-3  NumberFormatException (12x50)\noffset 4  acct-1  pay-4  ok\noffset 5  acct-7  pay-5  ok"},
   {"say": "Apply the rules in order. A parked key goes to the DLT. A transient failure gets up to 3 calls. Any other failure goes to the DLT and parks its key.", "lang": "text",
    "code": "offset 2  retry: wait 100 ms, wait 200 ms, call 3 ok      -> applied\noffset 3  permanent                                       -> DLT, park acct-7 behind offset 3\noffset 5  acct-7 is parked                                -> DLT, parked behind offset 3"},
   {"say": "Commit last. Each dead letter has its ack, so the next offset to read is 6. If the DLT write of offset 5 failed, the commit does not occur, and the batch comes back from offset 0.", "lang": "text",
    "code": "send(pay-3).get()  ack\nsend(pay-5).get()  ack\ncommitSync(partition 0 -> 6)\nrepeat after a crash before the commit: offsets 0 to 5 again (at least once)"}
  ]
 },
 "lab": {
  "title": "A consumer that retries, dead-letters and parks",
  "minutes": 12,
  "needs": ["Docker"],
  "files": ["labs/kafka/src/main/java/sfz/msg/l09/DeadLetters.java", "labs/kafka/src/main/kotlin/sfz/msg/l09/RetryingConsumer.kt"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 11 failed. `DltOnBrokerTest` starts Kafka 4.4 with Testcontainers.",
   "In `DeadLetters.java`, write `topicFor` and `deadLetter`: the same key and value, no partition, the original headers, and the five `dlt.*` headers.",
   "In `RetryingConsumer.kt`, write `pollOnce` from its KDoc: parked key, retries of `TransientFailure`, DLT and park, then one `commitSync`.",
   "Run the tests until all 11 pass. The broker test checks the dead letter on the broker and a lag of 0."
  ],
  "hints": [
   "Catch `TransientFailure` before `Exception`. A `try` inside `for (n in 1..maxAttempts)` that returns on success keeps the retry short.",
   "Do not sleep after the last attempt: the test expects the waits 100 ms and 200 ms only, for 3 attempts.",
   "The test of a failed DLT write sets `sendException` on the `MockProducer`. Let the exception escape before the commit."
  ],
  "done_when": "All 11 tests in `DeadLettersTest`, `RetryingConsumerTest` and `DltOnBrokerTest` pass."
 },
 "drill": {
  "title": "The retry loop of one record",
  "minutes": 5,
  "prompt": "Close the lab. Write the loop for one record. A timeout gets up to 3 calls, with waits of 100 ms and 200 ms. A bad number gets no retry. A record that still fails goes to the DLT, and with parking its key is parked. Compare with the answer.",
  "answer": {"lang": "java", "src": DRILL_J, "alt": {"lang": "kotlin", "src": DRILL_K}}
 },
 "recap": [
  "A poison pill stops its partition, because the committed offset cannot pass it and a consumer group counts no attempts.",
  "Retry a transient failure a few times with backoff, send each record that still fails to a DLT, and commit after the ack.",
  "A long wait goes to retry topics with one delay each, so the main partition keeps moving.",
  "Parking the key sends the later records of a failed account to the DLT behind it, so the account stays in order.",
  "A record that does not deserialize makes `poll` throw on each call, so save its bytes, then seek past it."
 ],
 "quiz": [
  {"q": "To go faster, a consumer sends dead letters with `send()`, does not wait for the result, and commits. The DLT broker is down for a minute, and the program crashes in that minute. What happens to a poison pill that it sent just before the crash?",
   "options": ["It is safe in the DLT, because `send()` returned", "It can be lost: the commit moved past it, and the unsent dead letter died", "It is read again after the restart", "The idempotent producer keeps it safe"],
   "answer": 1,
   "why": "`send()` only puts the record in the buffer of the producer. The commit tells the group never to read the record again. If the dead letter dies with the program after the commit, the record is in no place. `send(...).get()` before the commit keeps the at-least-once order.",
   "from": "msg-07"},
  {"q": "One partition is stuck on a record for 20 minutes, and the handler throws `IllegalArgumentException` each time. A colleague wants to set `max.poll.interval.ms` to 30 minutes. What does that change?",
   "options": ["The record gets more time and goes through", "Kafka skips the record after the new limit", "Nothing useful: the record fails each time, so it needs a DLT", "Another consumer of the group takes the record"],
   "answer": 2,
   "why": "`max.poll.interval.ms` only decides when a slow loop leaves its group. A permanent failure fails in the same way after any wait. The fix is to send the record to a DLT and commit past it."},
  {"q": "A retry topic holds a record that waits 10 minutes, and behind it a record that waits 10 seconds. When does the second record get its try?",
   "options": ["After 10 minutes, because the consumer watches only the head", "After 10 seconds, because each record has its own timer", "At once, because `pause` skips records that are not due", "Never, because the first record blocks the topic"],
   "answer": 0,
   "why": "The retry consumer pauses the partition until the record at the head is due. The records behind it wait too. So each topic has one delay, and the records come due in the order of the log."},
  {"q": "acct-7 has a capture in the DLT, and the consumer parks the key in memory. A rebalance moves the partition to another member. The next payment of acct-7 is a refund. What happens?",
   "options": ["It goes to the DLT, because the broker keeps the parked keys", "It waits until the capture is replayed", "It goes to the old member, which still knows the key", "It is applied, because the new member has an empty map"],
   "answer": 3,
   "why": "A map in memory belongs to one process. The new owner starts with nothing, so the refund overtakes the capture. Keep the parked keys in a table or a compacted topic, and load them in `onPartitionsAssigned`."},
  {"q": "A producer starts to write a new format, and the value deserializer of the ledger throws `RecordDeserializationException` at offset 5,120. What do the next calls to `poll` do?",
   "options": ["They skip offset 5,120 and return the records after it", "They throw again, because the position stays at 5,120", "They return offset 5,120 as a null value", "They block until the producer writes the old format"],
   "answer": 1,
   "why": "On the test Mac, the position stayed at the bad offset, and each later `poll` threw again, also after a restart. Only `seek` to the next offset moves past it. Save the bytes from `keyBuffer()` and `valueBuffer()` first."}
 ],
 "terms": [
  {"term": "Poison pill", "plain": "A record that fails each time it is processed, so it blocks its partition."},
  {"term": "Transient failure", "plain": "A short failure around a good record, such as a timeout. A retry can work."},
  {"term": "Permanent failure", "plain": "A failure from the record or the code. The same input fails in the same way each time."},
  {"term": "Exponential backoff", "plain": "A wait before each retry that doubles each time, for example 100 ms, then 200 ms."},
  {"term": "Dead-letter topic (DLT)", "plain": "A topic for records that the consumer gave up on, with headers that say where they came from and why."},
  {"term": "Record header", "plain": "A small named value, stored as bytes, next to the key and the value of a Kafka record."},
  {"term": "Retry topic", "plain": "A topic that holds failed records for a fixed delay, before another consumer tries them again."},
  {"term": "Parking a key", "plain": "Sending the later records of a failed key after it, so the records of that key stay in order."}
 ],
 "explain_back": {
  "prompt": "An alert fires: one partition of `payments` is 40,000 records behind and grows, and the other eleven are at 0. Explain what most likely occurred, why the other partitions are fine, and what the consumer must do instead.",
  "answer": "Most likely a poison pill: one record of that partition fails each time, and the consumer crashes before its commit. Each restart starts at the committed offset and fails at the same record, so the payments behind it wait. The other partitions have their own offsets, so they flow. The consumer must retry only transient failures, send each record that still fails to a DLT with its origin in the headers, wait for the ack, and then commit. For payments, it must also park the account in a table, so the later payments of that account wait behind the failed one."
 },
 "deeper": {
  "minutes": 10,
  "body": "Queues dead-letter for you, with their own rules. A RabbitMQ quorum queue dead-letters at most once by default, so a dead letter that the target cannot take is gone. At-least-once dead-lettering needs `dead-letter-strategy` set to `at-least-once` and `overflow` set to `reject-publish`. Source: the RabbitMQ docs on quorum queues. In Kafka, you write the dead letter yourself, so you choose the order, and the ack before the commit gives at least once.\n\nSpring for Apache Kafka has `DeadLetterPublishingRecoverer`. By default, it sends a dead letter to `<topic>-dlt`, to the same partition number as the original record. So the DLT needs at least as many partitions. This lab uses `<topic>.DLT` and lets the key pick the partition. Source: the Spring for Apache Kafka 4.2.1 docs.\n\nThe lesson \"Share groups and running Kafka in production\" shows share groups. There, the broker counts the deliveries of each record and can give up on it, as a queue does. A share group gives up the order of a key, so the parking problem of this lesson stays yours."
 },
 "sources": [
  {"title": "KafkaConsumer (Kafka 4.4 javadoc)", "url": CONSUMER},
  {"title": "RecordDeserializationException (Kafka 4.4 javadoc)", "url": RDE},
  {"title": "Spring for Apache Kafka 4.2: handling exceptions", "url": SPRING},
  {"title": "RabbitMQ: Quorum queues (delivery limit and dead-lettering)", "url": RABBIT}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg09_stage.py)
from msg09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
