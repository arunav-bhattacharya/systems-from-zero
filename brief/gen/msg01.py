"""Lesson msg-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/msg01.py

The running example: the payments company of the course. Its payment program publishes each card payment
(`auth acct-17 40.00 EUR`) to RabbitMQ, and three programs read it: the ledger, the fraud check and the receipts
program (queue `notify`). Each number and each output in the text comes from a run on the test Mac (Apple M2 Max,
RabbitMQ 4.4.0 from labs/env/rabbitmq.yml) or from a source that the text names. The runs are listed in
brief/retrofit/msg-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/kafka/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :kafka:demo -Pmain={main}"


def demo_pair(name):
    """A Try-it program of the lab in Java, with its Kotlin twin (the msg track is a pairs track)."""
    j = f"{lab}/demo/java/sfz/msg/l01/demo/{name}.java"
    k = f"{lab}/demo/kotlin/sfz/msg/l01/demo/{name}.kt"
    return {"lang": "java", "title": f"{name}.java", "src": read(j), "file": j, "run": demo(f"sfz.msg.l01.demo.{name}"),
            "alt": {"lang": "kotlin", "title": f"{name}.kt", "src": read(k), "file": k,
                    "run": demo(f"sfz.msg.l01.demo.{name}Kt")}}


def sh(title, src):
    """The commands of a try box: the learner types them in the RabbitMQ container."""
    return {"lang": "bash", "title": title, "src": src.strip() + "\n"}


RMQ = "https://www.rabbitmq.com/docs/"
UP = "docker compose -f env/rabbitmq.yml up -d --wait"
EXEC = "docker compose -f env/rabbitmq.yml exec rabbitmq bash"

# ------------------------------------------------------------------ part 1
S0 = """Put a broker between the payment program and its readers. Then a reader that is away loses nothing: its messages wait in a queue until it comes back.

The payment program records each card payment, for example `auth acct-17 40.00 EUR`. Three programs need each payment: the ledger, the fraud check and the receipts program. The payment program is the producer. Each reader is a consumer. The payment is a message.

The plain design calls each consumer over HTTP, one message at a time. A webhook is this design. It works while each consumer answers. Now the fraud check restarts for an update. The producer has three choices, and each one is bad:

1. Drop the payments. The fraud check never sees them.
2. Keep them in memory and send them later. A restart of the producer loses them.
3. Wait. Each payment now waits for the slowest consumer.

A message broker is a program whose only job is to hold messages. The producer sends each message one time and waits only for the broker. The broker stores the message and gives it to each consumer when that consumer is ready. A slow consumer slows nobody else.

A broker is a kind of database with three differences:

- It deletes a message when a consumer finishes it, so it is not a store for history.
- It expects short queues.
- It pushes each message to the consumers that subscribed. Nobody sends it a query.

This lesson uses RabbitMQ 4.4.0, the version of `labs/env/rabbitmq.yml`. Its clients speak the protocol AMQP 0-9-1, and that protocol also names the parts of the broker. The next part opens them.

Next action: name one call in your own code that waits for a consumer that can be away."""


def direct(s, x, y):
    s.card(x + 90, y + 4, 140, 40, "payment app", "sky")
    s.line(x + 160, y + 48, x + 160, y + 90, "ln", True)
    s.card(x + 70, y + 94, 180, 46, "fraud check", "mint", sub="restarting: no answer")
    s.text(x + 160, y + 166, "the payment has nowhere to go", "cap mute")


def broker(s, x, y):
    s.card(x + 90, y + 4, 140, 40, "payment app", "sky")
    s.line(x + 160, y + 48, x + 160, y + 62, "ln", True)
    s.card(x + 60, y + 66, 200, 40, "queue in the broker", "acc")
    s.line(x + 160, y + 110, x + 160, y + 124, "ln-r", True)
    s.card(x + 70, y + 128, 180, 40, "fraud check, later", "mint")


L0 = ("Two versions of one payment. On the left, the payment app calls the fraud check directly, and the fraud check "
      "restarts, so the payment has nowhere to go. On the right, the payment app sends to a queue in the broker, and "
      "the fraud check reads it later.")
FIG0 = figure(
    "A queue keeps the payment while no one reads",
    "One payment, two designs. A solid arrow is a send, and the dashed arrow is a read later.",
    compare(L0, 176, ("Direct call", direct), ("Through a broker", broker)),
    compare(L0, 176, ("Direct call", direct), ("Through a broker", broker), wide=False),
    "The broker stores the message before it answers the producer. Part 2 shows that answer: the publisher confirm.")

# ------------------------------------------------------------------ part 2
S1 = """Publish to an exchange, and bind one queue for each program to it. The exchange puts one copy of the message in each bound queue.

RabbitMQ has three parts:

- A queue holds messages in arrival order until consumers take them.
- An exchange receives each message from the producer. It stores nothing. It only decides which queues get a copy.
- A binding connects an exchange to a queue.

Each message carries a routing key, and each binding can carry a key too. The type of the exchange says how they must match:

| Type | Puts a copy in |
|---|---|
| fanout | each bound queue, whatever the key |
| direct | each queue whose binding key equals the routing key |
| topic | each queue whose pattern matches, such as `payments.*.eur` |
| headers | each queue whose conditions on the headers match |

The default exchange has an empty name. It puts a message in the queue whose name is the routing key.

Two patterns come from these parts. In fan-out, each program has its own queue, so the ledger, the fraud check and `notify` each get each payment. With competing consumers, several instances of one program read one queue, and each message goes to one instance only. Most systems use the two together: one queue for each program, and some instances on each queue.

The box declares a fanout exchange `payments` and three quorum queues. A quorum queue keeps its messages on 3 nodes by default, and it agrees on each change with Raft. The producer can ask for a publisher confirm. For a quorum queue, the RabbitMQ docs say that the broker sends it after a majority of the replicas accept the message. The lab broker has one node, so this box shows the copies, not the replicas.

On the test Mac, one publish gave one copy in each of the three queues. A second `get` on `ledger` found nothing, and `notify` still had its copy.

Next action: run the box, and say what the second `get` on `ledger` returns before you read it."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the payment app publishes to the fanout exchange payments. The exchange puts one copy "
        "in the queue ledger and one copy in the queue notify. Then the broker confirms to the payment app.",
        [(("Payment app", "Payment"), "sky"), (("Exchange", "Exch."), "stone"),
         (("ledger", "ledger"), "lilac"), (("notify", "notify"), "lilac")],
        [("call", 0, 1, ("publish auth acct-17", "publish")),
         ("call*", 1, 2, "copy 1"), ("call", 1, 3, "copy 2"),
         ("note", 1, ("stores nothing", "keeps nothing"), "stone"),
         ("reply", 1, 0, ("confirm: stored", "confirm"))], wide=wide)


FIG1 = figure(
    "One publish puts one copy in each bound queue",
    "The messages of one payment through a fanout exchange, from the top to the bottom. The queue `fraud-check` gets a copy in the same way.",
    fig1(True), fig1(False),
    "From the box on the test Mac and the RabbitMQ docs on confirms. A fanout exchange ignores the routing key.")

TRY1 = sh("inside the rabbitmq container", r"""
rabbitmqadmin declare exchange --name payments --type fanout --durable true
for q in ledger fraud-check notify; do
  rabbitmqadmin declare queue --name $q --type quorum --durable true
  rabbitmqadmin declare binding --source payments --destination-type queue --destination $q --routing-key ""
done
rabbitmqadmin publish message --exchange payments --routing-key "" --payload 'auth acct-17 40.00 EUR'

echo "== ledger";        rabbitmqadmin get messages --queue ledger --table-style borderless
echo "== fraud-check";   rabbitmqadmin get messages --queue fraud-check --table-style borderless
echo "== ledger again";  rabbitmqadmin get messages --queue ledger --table-style borderless
echo "== notify";        rabbitmqadmin get messages --queue notify --table-style borderless
""")

# ------------------------------------------------------------------ part 3 (the video "queue-redelivery" sits here)
S2 = """Ack each message after the work is done. If the consumer dies before the ack, the broker gives the message to a consumer again, with the flag `redeliver` set.

An acknowledgement, or ack, tells the broker that the consumer finished a message. Only then does the broker delete it. Between the delivery and the ack, the message is unacked: it stays in the queue, set aside for that consumer. The RabbitMQ docs give the rules for a closed channel or connection:

- Each unacked delivery goes back to the queue.
- It goes back to its original position, if possible.
- Its next delivery has `redeliver` set to true.

A ledger consumer with manual acks, in Java and in Kotlin:

```java
channel.basicQos(100);                                            // prefetch: part 5
channel.basicConsume("ledger", false, (consumerTag, d) -> {       // false: manual acks
    book(d.getBody());
    channel.basicAck(d.getEnvelope().getDeliveryTag(), false);   // the ack comes last
}, consumerTag -> {});
```

```kotlin
channel.basicQos(100)                                            // prefetch: part 5
channel.basicConsume("ledger", false, DeliverCallback { _, d ->  // false: manual acks
    book(d.body)
    channel.basicAck(d.envelope.deliveryTag, false)              // the ack comes last
}, CancelCallback { })
```

Now the ledger books `m2` and dies before its ack leaves. The broker cannot tell this from a crash before the work. So it sends `m2` again, and the ledger books it a second time. That is at-least-once delivery: no message is lost, and some messages come two times. So the consumer must find the repeat. The worked example does it with the id of the message.

Auto-ack is the other mode. The broker counts a message as acked when it sends it. The RabbitMQ docs call that mode unsafe: a consumer that crashes loses each message that it holds. That is at-most-once delivery.

On the test Mac, the box gave `m1` back unacked. The next `get` returned `m1` again, not `m2`, with `redelivered` true and the header `x-delivery-count` at 1.

Next action: run the box, and say which message the second `get` returns."""


def fig2(wide):
    return sequence(
        "Sequence with three parties: the queue delivers m2 to the ledger consumer, which books it in the ledger table and "
        "crashes before its ack. The queue puts m2 back and delivers it again with redeliver true, and the consumer books "
        "it a second time.",
        [("Queue", "lilac"), (("Ledger consumer", "Consumer"), "mint"), (("Ledger table", "Table"), "lilac")],
        [("call", 0, 1, ("deliver m2", "m2")), ("call", 1, 2, "book m2"),
         ("note", 1, ("crash before the ack", "crash, no ack"), "stone"),
         ("note", 0, ("m2 back at its place", "m2 back"), "lilac"),
         ("call*", 0, 1, ("m2, redeliver = true", "m2 again")), ("call", 1, 2, ("book m2 again", "book again")),
         ("reply", 1, 0, "ack")], wide=wide)


FIG2 = figure(
    "A crash before the ack books the payment twice",
    "The messages around one crash, from the top to the bottom.",
    fig2(True), fig2(False),
    "The rules of the RabbitMQ docs on consumer acknowledgements. With auto-ack, `m2` does not come back.")

TRY2 = sh("inside the rabbitmq container", r"""
rabbitmqadmin declare queue --name captures --type quorum --durable true
for m in m1 m2 m3; do rabbitmqadmin publish message --routing-key captures --payload "$m capture acct-17"; done

echo "== take one, give it back unacked"
rabbitmqadmin get messages --queue captures --ack-mode reject_requeue_true --table-style borderless
echo "== take the next one"
rabbitmqadmin get messages --queue captures --ack-mode reject_requeue_true --table-style borderless
echo "== take three and ack them"
rabbitmqadmin get messages --queue captures --count 3 --ack-mode ack_requeue_false --table-style borderless
""")

# ------------------------------------------------------------------ part 4
S3 = """A queue hands messages out in order, and two consumers still finish them out of order. Redelivery makes it worse.

A card payment takes two messages. The authorization (`auth`) sets the money aside, and the capture moves it to the shop later. The ledger must book each auth before its capture.

Two ledger instances, A and B, share one queue with prefetch 1. Five messages for `acct-17` wait in order:

1. `m1` goes to A and `m2` goes to B. Each books and acks.
2. B takes `m3`, the auth of 25.00. A takes `m4`, its capture.
3. B crashes before its ack. The broker puts `m3` back at the head of the queue.
4. A is still busy with `m4`. It books the capture first.
5. Then A gets `m3`, with `redeliver` set, and books the auth after the capture.

The ledger order is `m1 m2 m4 m3 m5`. Nothing is lost, and nothing is booked two times. The queue kept its order, because it handed `m3` out before `m4`. The work did not keep it, because two machines finish at their own speed.

So a FIFO queue gives order at one point only: when it hands a message out. It cannot make two consumers finish in order. Inside RabbitMQ, the fix is one consumer for each queue, the feature single active consumer. Then the work is not shared any more. The next lessons show how a log keeps the order of each account and still shares the work.

The lab test `MiniQueueTest` has these five messages as a test, and it passed with the reference answer on the test Mac.

Next action: trace the five messages on paper with prefetch 2, and count the captures that come before their auth."""


def fig3(wide):
    return sequence(
        "Sequence with four parties: the queue gives m3 to consumer B and m4 to consumer A. B crashes before its ack, and m3 "
        "goes back to the head of the queue. A books m4 in the ledger, then gets m3 again and books it after m4.",
        [("Queue", "lilac"), (("Consumer B", "B"), "mint"), (("Consumer A", "A"), "mint"), ("Ledger", "lilac")],
        [("call", 0, 1, ("m3: auth 25.00", "m3 auth")), ("call", 0, 2, ("m4: capture 25.00", "m4 capture")),
         ("note", 1, "crash, no ack", "stone"),
         ("note", 0, ("m3 back at the head", "m3 back"), "lilac"),
         ("call", 2, 3, "book m4"), ("call", 0, 2, ("m3, redeliver = true", "m3 again")),
         ("call*", 2, 3, ("book m3 after m4", "m3 after m4"))], wide=wide)


FIG3 = figure(
    "The capture is booked before its auth",
    "The messages of `m3` and `m4` for `acct-17`, from the top to the bottom. `m1`, `m2` and `m5` are in order.",
    fig3(True), fig3(False),
    "The case of the lab test in `MiniQueueTest`: two consumers, prefetch 1, one crash.")

# ------------------------------------------------------------------ part 5
S4 = """Set the prefetch to cap the unacked messages of each consumer. A bigger prefetch is faster, and each crash then sends back more messages and reorders more.

A consumer that asks for one message, does the work and acks, waits for a round trip to the broker after each message. So the broker sends messages in advance. Prefetch caps how many unacked messages one consumer can hold. In AMQP the setting is `basic.qos`, and the Kotlin client calls it `basicQos`. The RabbitMQ docs say that values from 100 to 300 usually give the best throughput, and that the right value comes from trial and error.

A bigger prefetch has a price:

- Each held message comes back after a crash.
- Each held message can be overtaken by another instance.
- A slow consumer that holds many messages leaves the other instances idle.
- Auto-ack has no prefetch limit at all.

Prefetch is the backpressure of the consumer: no more messages until it acks.

The demo of the box puts 1,000 payments for 10 accounts through a model of a queue in memory, with no randomness. A consumer needs 1 to 3 ticks for a message. A crashing consumer dies every 25 ticks, after its work and before its ack. On the test Mac it printed these counts of payments booked out of order:

- 2 consumers, prefetch 1, with crashes: 0.
- 2 consumers, prefetch 10, no crash: 35.
- 2 consumers, prefetch 10, with crashes: 131.
- 2 consumers, prefetch 100, with crashes: 357, with 3,808 redeliveries.

One consumer with auto-ack lost 459 of the 1,000 payments. With prefetch 1, only two neighbour messages are in flight, and neighbours belong to two accounts. So nothing is reordered.

Next action: run the demo, then run it again with `-Pargs=10` and compare the auto-ack row."""

ROWS4 = [("1 consumer, crashes", 0, "0", "mint"), ("2, prefetch 1, crashes", 0, "0", "mint"),
         ("2, prefetch 10", 35, "35", "lilac"), ("2, prefetch 10, crashes", 131, "131", "lilac"),
         ("2, prefetch 100, crashes", 357, "357", "lilac")]
L4 = ("Bar chart of payments booked out of order, of 1,000: one consumer with crashes 0, two consumers with prefetch 1 and "
      "crashes 0, prefetch 10 with no crash 35, prefetch 10 with crashes 131, prefetch 100 with crashes 357.")
FIG4 = figure(
    "Prefetch 100 with crashes reorders 357 payments",
    "Payments booked after a later payment of the same account, of 1,000. \"2\" is two consumers on one queue.",
    bars(ROWS4, 400, L4, 4), bars(ROWS4, 400, L4, 4, wide=False),
    "`RedeliveryDemo` on the test Mac, a crash every 25 ticks. The model has no randomness, so each run prints the same numbers.")

# ------------------------------------------------------------------ part 6
S5 = """Set a delivery limit and a dead-letter queue, so that a message that always fails stops after a fixed number of tries. Then keep the history somewhere else, because a queue forgets each acked message.

Each night the company pays each shop, and one settlement message arrives with `"amount": "forty"`. The consumer throws an exception and crashes before its ack. The broker gives the message to the next instance, which crashes too. One bad message stops each instance in turn. That is a poison message.

The defence is a delivery limit. The quorum queue counts the returns of each message in the header `x-delivery-count`. The RabbitMQ docs say that the default limit is 20 since RabbitMQ 4.0. Past the limit, the queue drops the message. If the queue has a dead-letter exchange, the message goes through it to a dead-letter queue (DLQ). Each message in a DLQ is a job for a person: fix the cause and send it again, or delete it.

On the test Mac, a queue with no settings delivered a poison message 21 times, and then it was gone. In the box, a limit of 3 gave four deliveries, and the message then appeared in `settlements.dlq` with the reason `delivery_limit`.

A DLQ does not keep each message by default. The docs say that quorum queues dead-letter at most once by default. A dead letter that the DLQ cannot take is lost. At least once needs `dead-letter-strategy` set to `at-least-once`, and the overflow `reject-publish` on the source queue.

Now look at what the broker keeps for each message: waiting, unacked, with whom, how many returns. After the ack, it keeps nothing. That makes shared work easy, and it costs three things:

1. A new program cannot read old payments.
2. Nobody can read a day again after a bug fix.
3. Competing consumers lose the order of each account.

The lesson on the log keeps each message, and each reader keeps one number: its place.

Next action: run the box, and say on which try the queue stops before you read it."""


def fig5(wide):
    return flow("Flow in four stages: the poison message is ready in the queue, it is delivered and returned four times with "
                "x-delivery-count 0 to 3, the count passes the limit of 3, and the message goes to settlements.dlq.",
                [("ready", "in settlements", "lilac"),
                 (("4 deliveries", "delivered and returned 4 times"), ("count 0 to 3", "x-delivery-count 0 to 3"), "peach"),
                 (("count 4 > 3", "x-delivery-count 4 passes 3"), ("delivery_limit", "the reason: delivery_limit"), "stone"),
                 ("settlements.dlq", ("for a person", "a person decides"), "acc")], wide=wide)


FIG5 = figure(
    "Past the limit, the poison message goes to DLQ",
    "The states of the settlement message with `x-delivery-limit` 3, from left to right.",
    fig5(True), fig5(False),
    "The box on the test Mac, RabbitMQ 4.4.0. With no dead-letter exchange, the last stage is a drop.")

TRY5 = sh("inside the rabbitmq container", r"""
rabbitmqadmin declare queue --name settlements.dlq --type quorum --durable true
rabbitmqadmin declare queue --name settlements --type quorum --durable true \
  --arguments '{"x-delivery-limit": 3, "x-dead-letter-exchange": "", "x-dead-letter-routing-key": "settlements.dlq"}'
rabbitmqadmin publish message --routing-key settlements --payload '{"merchant": "m-881", "amount": "forty"}'

for i in 1 2 3 4 5; do
  echo "== attempt $i"
  rabbitmqadmin get messages --queue settlements --ack-mode reject_requeue_true --table-style borderless
done
echo "== the dead-letter queue"
rabbitmqadmin get messages --queue settlements.dlq --table-style borderless
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "msg-01",
 "format": 2,
 "title": "Queues and brokers: acknowledgements, redelivery and fan-out",
 "minutes": 60,
 "goal": "By the end, you can follow one payment through a RabbitMQ exchange and its queues. You can predict what acks, prefetch and a crash do to losses, repeats and order. You can stop a poison message with a DLQ.",
 "before": [
  {"id": "found-03", "idea": "A caller that hears nothing sends again, so the same work can arrive two times."},
  {"id": "enc-04", "idea": "An idempotency key lets the receiver find a repeat and give the first result again."}
 ],
 "warmup": {
  "q": "1,000 payments for 10 accounts go through one queue to two ledger instances with prefetch 10. No instance crashes. How many payments does the ledger book after a later payment of the same account?",
  "options": ["0, because the queue is first in, first out", "35", "500, because each instance gets half of the payments", "0, because nothing crashes and nothing comes back"],
  "answer": 1,
  "why": "On the test Mac, the demo of part 5 printed 35. The queue hands the messages out in order. But two messages of one account can be in flight at the same time, and the second one can finish first."
 },
 "sections": [
  {"h": "A broker holds what a reader misses", "body": S0, "figure": FIG0,
   "refs": [{"title": "RabbitMQ: AMQP 0-9-1 model explained", "url": "https://www.rabbitmq.com/tutorials/amqp-concepts", "kind": "read"}]},
  {"h": "An exchange copies, a queue holds", "body": S1, "figure": FIG1,
   "refs": [{"title": "RabbitMQ: quorum queues", "url": RMQ + "quorum-queues", "kind": "docs"},
            {"title": "RabbitMQ: consumer acknowledgements and publisher confirms", "url": RMQ + "confirms", "kind": "docs"}],
   "try": {"title": "One publish, three copies", "minutes": 4,
    "steps": [f"From the `labs` folder, start RabbitMQ 4.4.0: `{UP}`.",
              f"Open a shell in the container: `{EXEC}`.",
              "Write what the second `get` on `ledger` returns. Then run the box."],
    "code": TRY1,
    "expect": "Columns trimmed (`payload_bytes`, `exchange`, `properties` and `payload_encoding` are left out):\n\n```text\nMessage published and routed successfully\n== ledger\n redelivered   routing_key   message_count   payload\n false                       0               auth acct-17 40.00 EUR\n== fraud-check\n redelivered   routing_key   message_count   payload\n false                       0               auth acct-17 40.00 EUR\n== ledger again\n redelivered   routing_key   message_count   payload\n== notify\n redelivered   routing_key   message_count   payload\n false                       0               auth acct-17 40.00 EUR\n```\n\nThe default ack mode of `get` is `ack_requeue_false`, so the first `get` acked the copy of `ledger`, and the second one found nothing. `notify` kept its own copy. Keep the shell open for the next boxes."}},
  {"h": "Ack after the work, or lose it", "body": S2, "figure": FIG2,
   "refs": [{"title": "RabbitMQ: consumer acknowledgements and publisher confirms", "url": RMQ + "confirms", "kind": "docs"}],
   "try": {"title": "Give a message back unacked", "minutes": 3,
    "steps": ["In the container shell, read the box. `reject_requeue_true` takes a message and gives it back unacked, as a crash does.",
              "Write which message the second `get` returns, `m1` or `m2`, and its `redelivered` value.",
              "Run the box."],
    "code": TRY2,
    "expect": "Columns trimmed:\n\n```text\n== take one, give it back unacked\n redelivered   message_count   properties                                             payload\n false         2                                                                      m1 capture acct-17\n== take the next one\n redelivered   message_count   properties                                             payload\n true          2               headers: {\"x-acquired-count\":1,\"x-delivery-count\":1}   m1 capture acct-17\n== take three and ack them\n redelivered   message_count   properties                                             payload\n true          2               headers: {\"x-acquired-count\":2,\"x-delivery-count\":2}   m1 capture acct-17\n false         1                                                                      m2 capture acct-17\n false         0                                                                      m3 capture acct-17\n```\n\n`m1` went back to its old place, the head, in front of `m2`."}},
  {"h": "Two consumers finish out of order", "body": S3, "figure": FIG3,
   "try": {"title": "Trace a crash with prefetch 2", "minutes": 3,
    "steps": ["One queue holds `m1` to `m5` of `acct-17`. A and B have prefetch 2. A takes `m1` and `m2`, and B takes `m3` and `m4`.",
              "A books and acks `m1`. B books `m3` and crashes before its ack. A books and acks `m2`, and then takes each next message.",
              "Write the order of the bookings. Count the repeats and the payments booked after a later one."],
    "expect": "The bookings: `m1` (A), `m3` (B), `m2` (A), `m3` (A, redelivered), `m4` (A, redelivered), `m5` (A). The crash of B returns `m3` and `m4` to the head, in their old order. One repeat: `m3`, because the ack of B was lost. One payment after a later one: `m2` comes after `m3`, before any redelivery. This is the rule of `OrderCheck` in the lab."}},
  {"h": "Prefetch: how much a consumer holds", "body": S4, "figure": FIG4,
   "refs": [{"title": "RabbitMQ: consumer acknowledgements, the part on prefetch", "url": RMQ + "confirms", "kind": "docs"}],
   "try": {"title": "Count repeats, reorders and losses", "minutes": 4,
    "steps": ["Write how many payments one consumer with crashes books out of order. No Docker is needed.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Run it again with `-Pargs=10` at the end, for a crash every 10 ticks."],
    "code": demo_pair("RedeliveryDemo"),
    "expect": "```text\n1,000 payments, 10 accounts; a crash every 25 ticks\nsetup                                  booked redelivered duplicates inversions  lost\n1 consumer,  prefetch 10, no crash       1000           0          0          0     0\n1 consumer,  prefetch 10, crashes        1109        1096        109          0     0\n2 consumers, prefetch 1,  crashes        1044          44         44          0     0\n2 consumers, prefetch 10, no crash       1000           0          0         35     0\n2 consumers, prefetch 10, crashes        1021         417         21        131     0\n2 consumers, prefetch 100, crashes       1025        3808         25        357     0\n1 consumer,  auto-ack, crashes            541           0          0          0   459\n2 queues by account, 1 consumer each     1108        1081        108          0     0\n```\n\nOne consumer never reorders: a returned message goes back to the head, and the same consumer takes it again. Each crash costs one repeat. With `-Pargs=10`, auto-ack lost 747 payments, and prefetch 100 reordered 419."}},
  {"h": "Poison messages and the DLQ", "body": S5, "figure": FIG5,
   "refs": [{"title": "RabbitMQ: quorum queues, delivery limit and dead-lettering", "url": RMQ + "quorum-queues", "kind": "docs"}],
   "try": {"title": "Send a poison message to the DLQ", "minutes": 4,
    "steps": ["In the container shell, read the box. It makes `settlements` with a delivery limit of 3 and the DLQ `settlements.dlq`.",
              "Write the try on which the queue stops, and the `x-delivery-count` in the DLQ. Then run the box.",
              "Leave the shell, and stop RabbitMQ from the `labs` folder: `docker compose -f env/rabbitmq.yml down -v`."],
    "code": TRY5,
    "expect": "Columns trimmed:\n\n```text\n== attempt 1\n redelivered   properties                                             payload\n false                                                                {\"merchant\": \"m-881\", \"amount\": \"forty\"}\n== attempt 2\n true          headers: {\"x-acquired-count\":1,\"x-delivery-count\":1}   {\"merchant\": \"m-881\", \"amount\": \"forty\"}\n== attempt 3\n true          headers: {\"x-acquired-count\":2,\"x-delivery-count\":2}   {\"merchant\": \"m-881\", \"amount\": \"forty\"}\n== attempt 4\n true          headers: {\"x-acquired-count\":3,\"x-delivery-count\":3}   {\"merchant\": \"m-881\", \"amount\": \"forty\"}\n== attempt 5\n redelivered   properties   payload\n== the dead-letter queue\n true          headers: {\"x-acquired-count\":4,\"x-death\":[{\"count\":1,\"exchange\":\"\",\"queue\":\"settlements\",\n               \"reason\":\"delivery_limit\",...}],\"x-delivery-count\":4,...}   {\"merchant\": \"m-881\", \"amount\": \"forty\"}\n```\n\nFour deliveries, then the fourth return took `x-delivery-count` past 3, and the message moved to the DLQ. The `x-death` header gives the queue and the reason."}}
 ],
 "analogy": "Picture the coffee counter with order slips on a rail. The cashier clips each slip to the rail and serves the next customer. A barista takes a slip, and the slip stays above the station until the coffee goes out: that is the ack. A barista who walks out leaves the slip, and it goes back to the front: redelivery. Two baristas can finish two orders of one table in the wrong order.\n\nA slip that no barista can make goes to the tray of the manager: the DLQ. The picture breaks in two places. A broker writes each message to disk, on several nodes for a quorum queue. And it knows only if a barista said \"done\", not if the coffee was made.",
 "in_your_world": "You meet this in each service that reads RabbitMQ, SQS or a JMS broker. Look for `autoAck = true` or `basicConsume(queue, true, ...)`: each crash of that consumer loses messages. Look at the prefetch: a value of thousands sends many messages back after a crash. Put an alert on the depth of each DLQ, because a message there waits for a person. And if two instances share a queue, check that the code does not depend on the order of one account.",
 "mistake": "The usual mistake is to ack a message when it arrives, before the work, \"so that the broker does not send it again\". Then a crash after the ack loses the payment, and no tool reports it. Ack after the work, and make the work idempotent with the id of the message. Record the id and do the work in one database transaction, and ack after the commit.",
 "compare": {
  "title": "An idempotent ledger consumer in Java and Kotlin",
  "java": {"title": "Java", "src": """channel.basicConsume("ledger", false, (consumerTag, d) -> {
    Event event = Event.parse(d.getBody());
    try (Connection db = pool.getConnection()) {
        db.setAutoCommit(false);
        try (PreparedStatement seen = db.prepareStatement(
                "INSERT INTO processed_events (event_id) VALUES (?) ON CONFLICT DO NOTHING")) {
            seen.setString(1, event.id());
            if (seen.executeUpdate() == 1) book(db, event);   // first time: book it
        }                                                     // 0 rows: a repeat
        db.commit();
    }
    channel.basicAck(d.getEnvelope().getDeliveryTag(), false); // after the commit
}, consumerTag -> {});"""},
  "kotlin": {"title": "Kotlin", "src": """channel.basicConsume("ledger", false, DeliverCallback { _, d ->
    val event = Event.parse(d.body)
    pool.connection.use { db ->
        db.autoCommit = false
        db.prepareStatement(
            "INSERT INTO processed_events (event_id) VALUES (?) ON CONFLICT DO NOTHING").use { seen ->
            seen.setString(1, event.id)
            if (seen.executeUpdate() == 1) book(db, event)    // first time: book it
        }                                                     // 0 rows: a repeat
        db.commit()
    }
    channel.basicAck(d.envelope.deliveryTag, false)           // after the commit
}, CancelCallback { })"""},
  "note": "The two versions make the same calls. Java closes the connection and the statement with try-with-resources, and Kotlin with `use`. Java reads `d.getBody()` and Kotlin reads `d.body`, because Kotlin turns a getter into a property. Kotlin needs the names `DeliverCallback` and `CancelCallback` for the two lambdas, and Java infers them. The order is the point in each language: the id and the booking commit together, and the ack comes after the commit."
 },
 "worked": {
  "title": "Make a redelivered payment harmless",
  "steps": [
   {"say": "Give each message an id when the producer makes it. Two messages with the same id are the same payment. Read the id and the delivery tag first.", "lang": "java",
    "code": "Event event = Event.parse(delivery.getBody());     // the producer wrote event.id()\nlong tag = delivery.getEnvelope().getDeliveryTag();",
    "alt_lang": "kotlin", "alt_code": "val event = Event.parse(delivery.body)            // the producer wrote event.id\nval tag = delivery.envelope.deliveryTag"},
   {"say": "Record the id and book the payment in one database transaction. The table `processed_events` has the id as its primary key. In PostgreSQL, `ON CONFLICT DO NOTHING` inserts no row for a repeat, so `executeUpdate` returns 0.", "lang": "java",
    "code": "try (Connection db = pool.getConnection()) {\n    db.setAutoCommit(false);\n    try (PreparedStatement seen = db.prepareStatement(\n            \"INSERT INTO processed_events (event_id) VALUES (?) ON CONFLICT DO NOTHING\")) {\n        seen.setString(1, event.id());\n        if (seen.executeUpdate() == 1) book(db, event);   // first time: book it\n    }                                                     // 0 rows: a repeat\n    db.commit();\n}",
    "alt_lang": "kotlin", "alt_code": "pool.connection.use { db ->\n    db.autoCommit = false\n    db.prepareStatement(\"INSERT INTO processed_events (event_id) VALUES (?) ON CONFLICT DO NOTHING\").use { seen ->\n        seen.setString(1, event.id)\n        if (seen.executeUpdate() == 1) book(db, event)   // first time: book it\n    }                                                    // 0 rows: a repeat\n    db.commit()\n}"},
   {"say": "Ack after the commit. If the program dies between the commit and the ack, the broker sends the message again. Then the insert finds the id, and nothing is booked two times. If the transaction fails, give the message back. On a quorum queue that counts towards the delivery limit.", "lang": "java",
    "code": "channel.basicAck(tag, false);\n// on an exception from the transaction:\n// channel.basicReject(tag, true);   // requeue; counts towards the delivery limit",
    "alt_lang": "kotlin", "alt_code": "channel.basicAck(tag, false)\n// on an exception from the transaction:\n// channel.basicReject(tag, true)   // requeue; counts towards the delivery limit"},
   {"say": "Do not skip each message with `redeliver` set. A redelivered message can be one that the consumer never booked, so a skip loses it. And a repeat can come with the flag false: a producer that lost its publisher confirm sends the payment again as a new message. Only the id is certain.", "lang": "", "code": ""}
  ]
 },
 "lab": {
  "title": "Build a broker queue, then measure redelivery",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/msg/l01/MiniQueue.kt", f"{lab}/main/java/sfz/msg/l01/OrderCheck.java", f"{lab}/main/java/sfz/msg/l01/Exchange.java"],
  "run": "./gradlew :kafka:test --tests 'sfz.msg.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. No Docker is needed. On the test Mac, all 27 tests failed, because the stubs throw.",
   "In `MiniQueue.kt`, write `deliver`: check the subscription and the prefetch, take the head of `waiting`, and keep it in `inFlight` unless the consumer uses auto-ack.",
   "Write `ack`, `giveBack`, `reject` and `disconnect`. A returned message keeps its `position`, so it goes back at the head. Count the return first, and dead-letter it past `deliveryLimit`.",
   "In `OrderCheck.java`, write `check`. In `Exchange.java`, write `route` and `publish`.",
   "Run the tests until all 27 pass. `RedeliveryTest` puts 1,000 payments through your queue and checks the shape of the demo table."
  ],
  "hints": [
   "`waiting.pollFirstEntry()?.value` takes the head, or null when the queue is empty.",
   "In `disconnect`, copy the tags first: `inFlight.filterValues { it.consumer == consumer }.keys.toList()`. A change of a map in a loop over it throws `ConcurrentModificationException`.",
   "`Message` is a Kotlin data class, so Java calls `m.getKey()` and `m.getSeq()`. In `route`, check `targets.contains(queue)`, so that a queue with two bindings gets one copy."
  ],
  "done_when": "All 27 tests in `MiniQueueTest`, `OrderCheckTest`, `ExchangeTest` and `RedeliveryTest` pass."
 },
 "drill": {
  "title": "Write the delivery rules from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Take a RabbitMQ quorum queue with manual acks. Write what occurs to a delivered message in four cases. The cases: an ack, a close before the ack, the 21st return, and auto-ack with a crash. Then compare with the answer.",
  "answer": {"lang": "text", "src": "ack                       the broker deletes the message\nclose before the ack      back to its old place, next delivery has redeliver = true\n21st return, no settings  past the default limit of 20: dropped (on the test Mac:\n                          21 deliveries, then gone)\n                          with a dead-letter exchange: moved to the DLQ\nauto-ack, then crash      lost: the broker deleted it when it sent it"}
 },
 "recap": [
  "A broker holds each message until a consumer finishes it, so a producer never waits for a reader that is away.",
  "An exchange stores nothing and copies each message into the bound queues. One queue for each program gives fan-out, and instances on one queue compete.",
  "A message leaves only after its ack. A crash before the ack sends it again with `redeliver` set, so the consumer must find repeats by id.",
  "A queue is first in, first out only when it hands messages out, so two consumers and a redelivery book a capture before its auth.",
  "Prefetch caps the unacked messages of one consumer: a bigger value is faster, and a crash then returns and reorders more.",
  "A delivery limit and a DLQ stop a poison message, and the broker forgets each acked message, so history needs a log."
 ],
 "quiz": [
  {"q": "A receipts consumer uses auto-ack and a big prefetch. It received 40 messages and finished 12 when its process stops. What happens to the other 28?",
   "options": ["They come back to another consumer with `redeliver` set", "They go back to the head of the queue in their old order",
               "They are lost, because the broker deleted each one when it sent it", "They go to the dead-letter queue"],
   "answer": 2,
   "why": "With auto-ack, the broker counts a message as acked when it leaves. So nothing is left to give back. That is at-most-once delivery, and the RabbitMQ docs call the mode unsafe. The first two choices describe manual acks."},
  {"q": "Payments go through a fanout exchange to one queue for each program. A new program `refund-alerts` binds a new queue today and wants the old payments too. What does it get?",
   "options": ["Only the payments after its binding", "The old payments, copied from the queue `ledger`",
               "Each message that is still in any queue", "The old payments, if the queues are quorum queues"],
   "answer": 0,
   "why": "An exchange stores nothing, and a queue deletes what its consumer acked. A queue that did not exist at the publish got no copy. History needs a store that keeps messages after a read: a log."},
  {"q": "A fraud-check consumer has prefetch 2,000 and takes 50 ms for each message. A second instance on the same queue is idle. What change helps most?",
   "options": ["Switch to auto-ack", "Move the queue to a fanout exchange",
               "Raise the delivery limit", "Lower the prefetch to a few hundred"],
   "answer": 3,
   "why": "Prefetch is the number of unacked messages that one consumer can hold. At 2,000 messages of 50 ms, one consumer holds 100 seconds of work, and the other one waits. A crash returns up to 2,000 messages. A smaller prefetch shares the work and makes the return smaller."},
  {"q": "The notes of the team say: \"Nothing is lost: each failed settlement goes to the DLQ.\" The quorum queue has the default settings and a dead-letter exchange. Which statement is correct?",
   "options": ["The notes are correct: the queue tries until the DLQ has the message",
               "By default a quorum queue dead-letters at most once, so a dead letter that the DLQ cannot take is lost",
               "A quorum queue cannot dead-letter", "A message past the limit stays in the queue"],
   "answer": 1,
   "why": "The RabbitMQ docs say that at-most-once is the default dead-letter strategy of quorum queues. At least once needs `dead-letter-strategy` set to `at-least-once` and the overflow `reject-publish`."},
  {"q": "A consumer books a payment and acks it, and the payment arrived two times. In the lesson on calling other services, which tool finds the repeat?",
   "options": ["The `redeliver` flag of the message", "An idempotency key that the producer gives each message",
               "A bigger prefetch", "A fanout exchange"],
   "answer": 1,
   "why": "The `redeliver` flag only says that the message can be a repeat. A producer that lost its confirm and sends again makes a new message with the flag false. The id that the producer gives the payment is the same in each copy, so the consumer can record it and skip a repeat.",
   "from": "enc-04"}
 ],
 "terms": [
  {"term": "Message broker", "plain": "A program between producers and consumers that stores each message until a consumer finishes it."},
  {"term": "Exchange", "plain": "The part of RabbitMQ that receives a message and copies it into the queues whose bindings match. It stores nothing."},
  {"term": "Acknowledgement (ack)", "plain": "The signal of a consumer that it finished a message. Then the broker deletes it."},
  {"term": "Redelivery", "plain": "The broker sends a message again, because its consumer closed or gave it back before the ack."},
  {"term": "Competing consumers", "plain": "Instances of one program on one queue. Each message goes to one of them."},
  {"term": "Fan-out", "plain": "Each program gets each message, through one queue for each program."},
  {"term": "Prefetch", "plain": "The most unacked messages that one consumer can hold."},
  {"term": "Dead-letter queue (DLQ)", "plain": "A queue for messages that failed too many times, for a person to look at."}
 ],
 "explain_back": {
  "prompt": "A colleague says: \"Our queue is FIFO and we use manual acks, so our four ledger instances book each payment exactly once and in order.\" Explain which parts are true, and what you change.",
  "answer": "Manual acks mean that no payment is lost: the broker keeps each message until an ack, and gives it back if the consumer dies first. But that is at least once, not exactly once. An instance that books and dies before its ack makes the broker send the payment to another instance. So each message needs an id, and the ledger records the id in the same transaction as the booking. The order claim is wrong too. The queue hands messages out in order, but four instances finish at their own speed, and a redelivered message comes after later ones. For the order of each account, send each account to one queue with one consumer, use single active consumer, or use a log split by account."
 },
 "deeper": {
  "minutes": 10,
  "body": "AMQP 1.0 is a different protocol from AMQP 0-9-1, and an ISO and OASIS standard. RabbitMQ supports it natively since 4.0, on the same port 5672. A client reads the queue `ledger` at the address `/queues/ledger`. The RabbitMQ page on AMQP 1.0 says that it gives finer flow control. A consumer can set how many messages it gets from each queue, and pause and resume. The RabbitMQ team recommends it for new applications.\n\nAmazon SQS has no ack. A receive hides the message for its visibility timeout, 30 seconds by default, and a delete is the ack. A message that is not deleted in time shows again, for the same or another consumer. Read the SQS developer guide on the visibility timeout. Not measured: the course has no SQS lab.\n\nThe lessons on Kafka consumers and on failure handling ask the same questions of a log. When does a consumer commit its place? What comes back after a crash? Where does a poison message go?"
 },
 "sources": [
  {"title": "RabbitMQ: consumer acknowledgements and publisher confirms", "url": RMQ + "confirms"},
  {"title": "RabbitMQ: quorum queues", "url": RMQ + "quorum-queues"},
  {"title": "RabbitMQ: AMQP 0-9-1 model explained", "url": "https://www.rabbitmq.com/tutorials/amqp-concepts"},
  {"title": "RabbitMQ: AMQP 1.0", "url": RMQ + "amqp"},
  {"title": "Amazon SQS: visibility timeout", "url": "https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/msg01_stage.py)
from msg01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/msg-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
