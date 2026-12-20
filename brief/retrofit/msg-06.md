# msg-06 Producers II: batching, acks and idempotence (format 2)

Generator: `brief/gen/msg06.py`. Record: `content/lessons/msg-06.json`. Old record: format 1, 4 sections (2,262 words of
prose), two steppers, an aside, flashcards.

## What changed

- 5 parts, 1,602 words of prose (338, 357, 305, 333, 269).
- Part 4 (index 3) keeps the subject of the video `idempotent-producer`: a lost answer, a retry, and the idempotent producer.
- `acks`, a subject of the title, was a paragraph inside the retries section. It is now part 5, with the idempotence trap
  (`acks=1` turns idempotence off). Part 5 has no try box: the labs run one broker, so `acks=all` and `acks=1` wait for the same copy.
- New: `format`, `before` (msg-04, msg-05, cache-08), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: steppers, aside, flashcards. The track is pairs: Java demos with Kotlin `alt`, worked steps with `alt_code`,
  java/kotlin `compare`.
- New try box in part 1: the first send of `DeadlineDemo` takes 24 to 25 ms, the next 7 to 15 ms (metadata and connection).
- Minutes: 60, an estimate: 1,602 words (12) + try boxes (16) + lab (15) + quiz (5) + drill (4) + video (5).

## Analogy

The coffee counter with slips on a rail (the course picture for a work queue and retries; the slip number is the idempotency
key). The cashier pins slips (`send()`), a runner brings bundles when full or after 5 seconds (batch, `linger.ms`), the barista
calls "got it" (the ack) and makes one latte for a slip number that comes twice (idempotent producer, sequence number). Breaks:
the barista remembers only 5 bundles of each runner, and a new slip for the same latte has a new number. The old train-tunnel
message was a new picture for an idea that the course already pictures with the slip number.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 send() queues | send() returns a Future before the broker sees it | Sequence | Q4: your thread, accumulator, sender thread and broker in turns; the return comes before the network. Q1 to Q3 no |
| 2 Batches | linger.ms 50 puts 25 records in each request | Chart (bars) | Q1: records per request for three settings, measured |
| 3 Retries and deadline | pay-11 fails at 5 seconds and is in the log anyway | Sequence | Q4: callback, producer and frozen broker; the order (timeout, then append) is the point |
| 4 Idempotent producer | With idempotence off, the retries write pay-11 twice | Compare | Q3: the same log in two versions; the drawing shows the copies and the new order |
| 5 acks | With acks=all, the leader answers after the follower has the batch | Sequence | Q4: producer, leader, follower; the answer comes after the follower fetch (the brief names "a producer write with acks") |

No isometric scene: Q6 is never the first yes. The full table of `BatchingDemo` is a Markdown table in part 2.
`figshot.cjs msg-06`: 0 problems. Light and dark looked at, wide and phone.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, `apache/kafka:4.4.0`, kafka-clients 4.4.0. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-05/run06/`. Broker as `docker compose -p msg-06 -f env/kafka.yml -f
<scratch>/port.yml` with no host port; demos with the same classes and classpath as `./gradlew :kafka:demo`, run with the
`java` of the broker image in the broker's network namespace (see msg-05.md). The freeze was scripted: start the demo, wait
for `pay-10` in its output, then `docker compose -p msg-06 ... pause kafka; sleep N; ... unpause kafka`.

| Fact | Result | Command |
|---|---|---|
| Solution tests | 20 tests, 0 failures (BatchAccumulatorTest 8, IdempotentLogTest 7, ProducerOnBrokerTest 5) | `./gradlew -q :kafka:solutionTest --tests 'sfz.msg.l06.*'` |
| Stubs | 15 of 20 fail; the 5 broker tests pass | `./gradlew -q :kafka:test --tests 'sfz.msg.l06.*'` |
| BatchingDemo, 3 Kotlin runs + 1 Java run: rec/request 1.0-1.1 / 3.8-3.9 / 25.0-26.3 / 25.0 (lz4); bytes 144-155 / 375-385 / 2121-2229 / 685-687; lz4 ratio 0.30-0.32; wait 0.1-0.4 / 6.5-6.8 / 51.6-53.2 / 51.9-53.2 ms | as in the text | BatchingDemoKt, BatchingDemo |
| 25 records in 50 ms: about one record each 2 ms inside the container (inferred from the metric; `Thread.sleep(1)` under Linux in Docker) | stated as an inference | |
| First send 24-25 ms, later sends 7-15 ms | all DeadlineDemo runs | DeadlineDemoKt |
| Freeze 8 s, deadline 5,000: pay-11 to pay-15 FAILED after 5,000-5,030 ms; pay-11, pay-12 at 8011, 8012; 27 records for 30 payments | 3 runs, same result | DeadlineDemoKt idempotent 5000 + console consumer |
| Freeze 5 s, idempotence off: 32 records for 30 payments, 2 duplicates; offsets 8092-8097 = pay-11, 12, 14, 13, 12, 11 | 3 Kotlin runs + 1 Java run, all 2 duplicates | DeadlineDemoKt plain + console consumer |
| Freeze 5 s, idempotence on: 30 records, 0 duplicates, send order | 2 runs | DeadlineDemoKt |
| Dump: plain batches `producerId: -1 baseSequence: -1`; idempotent `producerId: 19`, sequences 27, 28, 29 | as in the text | kafka-dump-log.sh |
| Defaults: buffer.memory 33554432, max.block.ms 60000, batch.size 16384, linger.ms 5, acks all, enable.idempotence true, retries 2147483647, delivery.timeout.ms 120000, request.timeout.ms 30000, max.in.flight 5, retry.backoff 100 / max 1000 | `ProducerConfig.configDef().defaultValues()` | Defaults.java |
| Retriable: NOT_LEADER_OR_FOLLOWER, NOT_ENOUGH_REPLICAS, REQUEST_TIMED_OUT; not: MESSAGE_TOO_LARGE, TOPIC_AUTHORIZATION_FAILED | `Errors.X.exception() instanceof RetriableException` | Retr.java |
| Burst of 1,000 x 100 bytes: 6 batches of 163, 22 left (lab model) | lab test passed with the reference answer | BatchAccumulatorTest |

Facts from sources read in this session (doc strings in kafka-clients 4.4.0, printed with `Docs.java`, and the javadoc):

| Fact | Source |
|---|---|
| linger.ms default changed from 0 to 5 in Kafka 4.0, and why | `linger.ms` doc string |
| delivery.timeout.ms covers batch time, acks wait and retries; at least request.timeout.ms + linger.ms | `delivery.timeout.ms` doc string |
| Leave `retries` unset, use the deadline; retries without idempotence and in-flight > 1 can reorder | `retries` doc string |
| Idempotence needs acks=all, retries > 0, in-flight <= 5; silent off, or ConfigException when explicit | `enable.idempotence` doc string (+ lab tests) |
| The broker keeps at most 5 batches for each producer | `max.in.flight.requests.per.connection` doc string |
| acks 0 / 1 / all, offset -1 for acks=0 | `acks` doc string |
| request.timeout.ms larger than replica.lag.time.max.ms | `request.timeout.ms` doc string |
| send() is asynchronous; callbacks on the I/O thread; one shared producer is generally faster | Kafka 4.4 javadoc of KafkaProducer |

## Lines with a source and no run

- `acks=1` loses a record when the leader dies before the followers copy it; `acks=all` and the follower fetch (part 5, figure 5): one broker in the labs.
- The reason of the 4.0 change of `linger.ms`.
- `request.timeout.ms` above `replica.lag.time.max.ms` (Go deeper).

## Removed claims

| Claim | Reason |
|---|---|
| A round trip is about 0.5 ms in a data centre; 2,000 sends a second with `get()` | no run |
| Idempotent producer since 0.11, on by default since 3.0; acks=all default since 3.0 | no source read now; the text gives the 4.4 defaults (measured) |
| Epoch bump after a timeout (KIP-360, Kafka 2.5) and KIP-890 | no run, no source read now |
| `ProducerStateEntry.NUM_BATCHES_TO_RETAIN` in the broker code | replaced by the doc string of max.in.flight |
| Old expected outputs (offsets 2000-2092, 4 duplicates, 4 of 5 failed in the log) | new runs: 2 duplicates, 2 of 5 in the log |
| The aside "why not an hour" | cut for length |

## Lab

No change to tests, solutions, exercises or demos.

## Spoken lines of the old video `idempotent-producer` (section 3)

1. "It has been on by default since Kafka 3.0." No source read in this session; the lesson gives only the 4.4 default.
2. The video uses the train-tunnel message ("You're on a train ... The message turns red"), and "Sam, message 16". The lesson
   now uses the coffee slips. Not wrong, another picture.
3. "Your second send gets a new sequence number, 21". True only if no other record was sent in between; the lesson says "a new sequence number".
No other line conflicts with the runs (duplicate on a lost answer, reorder with 5 in flight, the three requirements, the silent
switch with `acks=1`, the limits of the guarantee).

## Checks

- `python3 site/validate.py content/lessons/msg-06.json`: 0 errors, 1 warning (info).
- `figshot.cjs msg-06`: 0 problems.

## Not tested

- The demos through Gradle on macOS against `localhost:9092`: the numbers of `BatchingDemo` depend on the timer, and macOS can give more records per request.
- `acks` on a cluster with followers.
- The page in the site build.
