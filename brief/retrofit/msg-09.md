# msg-09 Failure handling: poison pills, retries and dead letters (format 2)

Generator: `brief/gen/msg09.py`. Record: `content/lessons/msg-09.json`. Old record (format 1): opening and closing,
4 sections, a stepper, inline Java and Kotlin fences, flashcards. Pairs track: each Java sample keeps its Kotlin twin.

## What changed

- 5 parts, 1,832 words of prose (345, 395, 394, 369, 329). Each part starts with the action or the answer and ends with
  one "Next action:" line. Headings, try titles at most 40 characters, figure titles at most 48.
- Part 3 (index 2) keeps the subject of the video `retry-topics`: long waits go to retry topics.
- The old section 1 had two concepts (the poison pill, and the deserializer failure inside `poll`). The deserializer
  failure is now its own part, the last one (index 4), so the video index stays at 2. The old transient/permanent
  text moved into part 2 with the retries.
- New keys: `format`, `before` (msg-07, msg-05, msg-08), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the inline Java/Kotlin fences.
- The try box of part 3 is a calculation on paper (no retry-topic demo exists). Part 5 has a new try box
  (`PoisonPillDemo deserialize`, which was a step of the old first box).
- Worked example: the decisions for one batch, in text (no invented code). Compare: `deadLetter` of `DeadLetterDemo`
  in Java and Kotlin. Drill: the retry loop of one record, read from `DeadLetterDemo.java` and `.kt`.
- Analogy: the coffee counter with slips on a rail (the course picture for a work queue and retries), with the bookmark
  (the course picture for a consumer offset). A spike for the manager is the DLT; a second rail with a time is a retry
  topic. The old lesson used a kitchen rail and a problem tray; a tray is the course picture for a group, so it is gone.
- Minutes: 60, an estimate: 1,832 words at 130 a minute (14), try boxes (19), lab 4 steps (12), quiz 5, drill 5,
  video 5.7. Rounded to 60.

### Lab changes

- The four demos of l09 (`PoisonPillDemo`, `DeadLetterDemo`, Java and Kotlin) read the broker address from the variable
  `KAFKA_BOOTSTRAP`, default `localhost:9092`, in the way of `REDIS_PORT` in cache-08. Reason: five writers share this
  computer, so the runs used a broker on port 56240. The learner runs them unchanged. No test, solution or exercise
  changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Poison pill | Each restart reads 12x50 again, offset 0 stays | Sequence | Q4: the ledger, the partition and the committed offset talk in turns, and the order (apply, crash before commit, read offset 0, poll again) is the point. Q1 no (one number), Q2 no, Q3 no |
| 2 Retry, DLT, commit | The dead letter is acked before the commit | Sequence | Q4: ledger, card bank, DLT topic, offsets; the order retry, dead letter, ack, commit is the rule of the part |
| 3 Retry topics | A failed payment steps down to longer waits | Flow | Q5: one payment moves through stages (main topic, retry-10s, retry-1m, DLT). Q4 no: no party answers; the pause/resume detail is in the text |
| 4 Park the key | Parking keeps the refund behind its capture | Compare | Q3: the same four payments of acct-7 in two versions (skip, park); the drawing shows which column each payment ends in |
| 5 poll throws | Only a seek moves past a bad record | Sequence | Q4: the ledger code and the consumer client in turns; the order poll, throw, poll, throw, seek, poll matters |

No isometric scene: question 6 is not the first "yes" of any part. `node site/figshot.cjs msg-09`: 0 problems.
Light and dark pictures looked at (wide and phone in one sheet each).

## Measured facts

Test Mac: Apple M2 Max, JDK 25.0.5 (the labs compile for 21), Kafka 4.4.0 (`apache/kafka:4.4.0`, pinned by
`labs/env/kafka.yml`), kafka-clients 4.4.0. Broker started as
`docker compose -p msg-09 -f env/kafka.yml -f <scratch>/kport.yml up -d --wait` (port 56240 inside and outside; the
console consumer was run with `--bootstrap-server localhost:56240`), `down -v` after the runs. Raw output in
`/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-09/`.

| Fact in the text | Result | Command |
|---|---|---|
| Three tries, each applies 0 and 1 and crashes on 12x50; committed 0 of 6, lag 6 (warmup, part 1, box 1) | As in the text; Java and Kotlin the same | `./gradlew :kafka:demo -Pmain=sfz.msg.l09.demo.PoisonPillDemo[Kt]` |
| Deserializer mode: 0, 1 committed; three throws at offset 2, position stays 2; seek to 3; 3, 4, 5; committed 6, lag 0; one ERROR line of `CompletedFetch` before each throw (part 5, box 5) | As in the text; Java and Kotlin the same | same, `-Pargs=deserialize` |
| pay-2: attempts 1 and 2 fail, waits 100 and 200 ms, applied on attempt 3; pay-3 to the DLT; committed offset 8 (part 2, box 2, figure 2) | As in the text (Kotlin first run; Java runs gave the same lines at offsets 16 to 31) | `DeadLetterDemo[Kt]` |
| DLT record with the five headers, `Processed a total of 1 messages`, TimeoutException after 10 s | As in the text | `kafka-console-consumer.sh ... --timeout-ms 10000` |
| Park: offsets 11 to 15, `parked behind offset 11`, committed 16; DLT holds 4 records, 2 with `sfz.ParkedKey` | As in the text | `DeadLetterDemo[Kt] -Pargs=park`, console consumer again |
| `max.poll.interval.ms` default 300000 | 300000 (also `max.poll.records` 500) | `ConsumerConfig.configDef().defaultValues()` with kafka-clients-4.4.0.jar |
| `RecordDeserializationException` has `topicPartition`, `offset`, `keyBuffer`, `valueBuffer`, `headers`, `timestamp` | Listed by javap | `javap -cp kafka-clients-4.4.0.jar ...RecordDeserializationException` |
| Lab: stubs fail 11 of 11; solution passes 11 (DeadLettersTest 4, RetryingConsumerTest 6, DltOnBrokerTest 1 in 3.0 s) | As in the text | `./gradlew -q :kafka:test` / `:kafka:solutionTest --tests 'sfz.msg.l09.*'` |

Arithmetic, not a run: 30 payments a second is 108,000 an hour and 5,400 in 3 minutes; 3 attempts with waits of
100 and 200 ms give up after about 0.3 s.

Facts from sources read in this session (each marked "Not measured" or "Source" in the text):

| Fact | Source |
|---|---|
| Quorum queue delivery limit 20 by default since RabbitMQ 4.0; then dropped or dead-lettered if a DLX is set; at-most-once dead-lettering by default; at-least-once needs `dead-letter-strategy=at-least-once` and `overflow=reject-publish` | rabbitmq.com/docs/quorum-queues |
| `poll` returns no records from a paused partition; `pause` does not cause a rebalance; a consumer that misses `max.poll.interval.ms` leaves its group | KafkaConsumer javadoc, Kafka 4.4 |
| Spring `DeadLetterPublishingRecoverer` default: `<topic>-dlt`, same partition; `@RetryableTopic` gives non-blocking retries | Spring for Apache Kafka 4.2.1 reference |
| Java `getBytes()` default charset is UTF-8 since JDK 18 | JEP 400 (known; stated in the compare note) |

## Removed claims (no run and no source read now)

- "Since RabbitMQ 4.4, a message in a quorum queue can carry a time before which it is not delivered."
- "Kafka 4.4 added a dead-letter queue on the broker for share groups (KIP-1191)" and "`share.delivery.count.limit`, 5
  by default": left to the lesson on share groups (msg-11), where they will be checked.
- "In Kafka 4.4 the exception also carries the raw key and value bytes" is kept, now from javap, not from the old text.

## Spoken lines of the video `retry-topics` that the lesson no longer gives

- "Let's step into a kitchen for a minute." and the kitchen, cook, oven and problem tray lines (2, 10 to 19, 47, 48,
  63, 86, 90): the lesson picture is now the coffee counter, a spike for the DLT, and a tray is the group picture.
- "The ledger does the same with a slow bank: wait 100 milliseconds, then 200, then 400." and "Waits of 100, 200 and
  400 milliseconds give up in under a second.": the lesson and the demo use 3 attempts with waits of 100 and 200 ms.
- "So pay-5 goes onto the tray": in the lesson, pay-2 meets the bank timeout and pay-5 is the refund of acct-7.
- "pay-7 went through first, while pay-5 was still waiting on a step": same naming clash.
- The video shows retry-topic code in Java and Kotlin ("Here's the heart of it"); no lab file has that code.
The other numbers of the video (30 a second, 3 minutes, 5,400, five minutes between polls) agree with the lesson.

## Not tested

- Retry topics with `pause` and `resume`: no demo; the text says so and gives the javadoc.
- The RabbitMQ behaviour (not run; `labs/env/rabbitmq.yml` exists but was not started).
- Lab steps 2 and 3 counts of passing tests after each step: not checked with a partial answer.
