# msg-01 Queues and brokers: acknowledgements, redelivery and fan-out (format 2)

Generator: `brief/gen/msg01.py`. Record: `content/lessons/msg-01.json`. Old record: format 1, 5 sections, about 2,900
words of section prose, opening, closing, flashcards, a 7-frame stepper, Java and Kotlin pairs.

## What changed

- 6 parts, 1,853 words of prose (294, 353, 264, 292, 305, 345). The old section 3 (acks, redelivery and order) is two
  parts now: part 3 (index 2) acks and redelivery, part 4 order with two consumers. Part index 2 keeps the subject of the
  video `queue-redelivery` (acks, redelivery; the video also shows the order case, which is part 4).
- The msg track is a `pairs` track in `content/course.json`, so the lesson keeps Java and Kotlin side by side (the
  consumer in part 3, the demo of part 5 with its Kotlin `alt`, the worked example, the compare). This differs from the
  "Kotlin only" line of brief/LESSON2.md; the validator asks for the pairs.
- Running example: the payment `auth acct-17 40.00 EUR`, the queues `ledger`, `fraud-check`, `notify`, the five
  messages of `acct-17`, the settlement `m-881` with `"amount": "forty"`.
- New: `format`, `before` (found-03, enc-04), `analogy`, `in_your_world`, `mistake`, a figure in each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper (its case is now the sequence of part 4 and the lab test).
- Compare: now the idempotent ledger consumer in Java and Kotlin (was `OrderCheck.check`, a lab answer).
- Drill: the delivery rules from memory (the old trace with prefetch 2 is now the try of part 4).
- No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,853 words at 130 a minute (14), try boxes 18, lab 15, quiz 5, drill 4, video 5.4 → 61, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A broker holds what a reader misses | A queue holds the payment while the reader is away | Compare | Q3: the same payment in two designs; the drawing shows where the message stops (no answer, or a queue). Q1, Q2 no |
| 2 An exchange copies, a queue holds | One publish puts one copy in each bound queue | Sequence | Q4: payment app, exchange, two queues in turns; the order publish, copies, then confirm matters. Q1 to Q3 no |
| 3 Ack after the work | A crash before the ack books the payment twice | Sequence | Q4: queue, consumer, ledger table; the order book, crash, give back, redeliver is the point |
| 4 Two consumers finish out of order | The capture is booked before its auth | Sequence | Q4: queue, B, A, ledger in turns; the order of the bookings is the claim |
| 5 Prefetch | Prefetch 100 with crashes reorders 357 payments | Chart (bars) | Q1: five measured counts to compare |
| 6 Poison messages and the DLQ | After the limit, the poison message leaves for the DLQ | Flow | Q5: one message changes state (ready, delivered 4 times, over the limit, DLQ). Q4 no: one party only |

No isometric scene: Q6 is never the first yes (the exchange and queues matter by their order of messages). The repo
has no `brief/gen/iso/`. `figshot.cjs msg-01`: 6 figures, 0 problems. Light and dark, wide and phone looked at.

## Analogy

The coffee counter with slips on a rail: the picture of the course for a work queue and retries (found-03, dist-01,
sql-09), and the slip number for an idempotency key (enc-04, model-03). A queue with acks and redelivery is that idea,
so the picture is reused for the same idea. Where it breaks: a broker writes to disk on several nodes, and it knows only
that a consumer said done.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-01/m1-*.txt`. RabbitMQ 4.4.0 (`rabbitmqctl
version`), from `labs/env/rabbitmq.yml` with `-p msg-01` and ports 56160/56161 (`ports: !override`), `down -v` after.

| Fact in the text | Result | Command |
|---|---|---|
| Box of part 2: one copy in each queue, second `get` on `ledger` empty | as in the text | `rabbitmqadmin` block, `exec -T rabbitmq bash` |
| Box of part 3: `m1` again, `redelivered` true, `x-delivery-count` 1, then 2 | as in the text | same |
| Box of part 6: 4 deliveries, then `settlements.dlq` with `delivery_limit`, `x-delivery-count` 4 | as in the text | same |
| Default delivery limit: a poison message on a queue with no settings | 21 deliveries, then gone | loop of `get --ack-mode reject_requeue_true` |
| Demo table (35, 131, 357, 3,808, 459 lost, 0 for prefetch 1) | as in the text; Java and Kotlin print the same table | `./gradlew :kafka:demo -Pmain=sfz.msg.l01.demo.RedeliveryDemo[Kt]` |
| Demo with `-Pargs=10`: auto-ack lost 747, prefetch 100 reordered 419 | as in the text | same with `-Pargs=10` |
| Lab: stubs fail 27 of 27; reference answer passes 27 of 27 | yes | `:kafka:test`, `:kafka:solutionTest --tests 'sfz.msg.l01.*'` |

The demo has no randomness: no timing in this lesson, so no three-run range.

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| Auto-ack is unsafe; unacked deliveries go back on a closed channel, to the original position if possible, with `redeliver` true; prefetch 100 to 300 usually best, by trial and error; a confirm for a quorum queue after a quorum of replicas accept | RabbitMQ docs, confirms |
| Delivery limit 20 by default since 4.0; drop or dead-letter past it; at-most-once dead-lettering by default; at-least-once needs `overflow` `reject-publish`; 3 replicas by default | RabbitMQ docs, quorum-queues |
| AMQP 1.0 native since 4.0, address `/queues/ledger`, finer flow control, ISO/OASIS standard, recommended for new apps (Go deeper) | RabbitMQ docs, amqp |
| SQS visibility timeout, 30 s default, delete is the ack, a message shows again (Go deeper) | AWS SQS developer guide, visibility timeout |
| `ON CONFLICT DO NOTHING` inserts no row on a conflict (worked example) | PostgreSQL INSERT docs (not run in this lesson) |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| 1,200 payments a second, 144,000 messages, 140 MB, 120 ms receipts call | Invented numbers, no run |
| 333 vs 500 messages a second with a 1 ms round trip | Arithmetic on invented numbers |
| Quorum queues cap prefetch at 2,000 | Not on the quorum queue page read now |
| NATS JetStream `MaxAckPending` 1,000; SQS 120,000 in flight; SQS 12 hours | Cut for length (SQS figures are in the page read, but not needed) |
| RabbitMQ memory and disk alarms block publishers | No source read in this session |
| The broker table (Artemis, SQS/SNS, NATS) "as of November 2026" | Dated, no sources read |
| Go deeper: UDP multicast, ZeroMQ, StatsD; RabbitMQ 4.3 counters, 4.4 delayed messages, 4.0 throughput; Kafka paper 400,000 msg/s; Artemis top-level project | No source read now |
| SQS `maxReceiveCount` | Not on the page read; cut |

## Spoken lines of the old video

Video `queue-redelivery` (`web/video/queue-redelivery.vtt`): no line is wrong for the new text. Lines with facts that the
new lesson keeps: auto-ack unsafe, `redeliver`, m1 m2 m4 m3 m5, single active consumer. "Here's that consumer in Java and
Kotlin" still holds (pairs track). "The next two lessons show a log that keeps both" is loose: the log of msg-02 keeps
the history, and the order per key comes in msg-05.

## Checks

- `python3 site/validate.py content/lessons/msg-01.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs msg-01 <scratch>`: 0 problems.
- Lab: solution tests 27 passed.

## Not tested

- The Java and Kotlin consumer snippets and the worked example (not compiled; no lab file holds them).
- A quorum queue on 3 nodes (the lab broker has 1 node), so the replica and confirm facts are from the docs only.
- The page in the site build.
