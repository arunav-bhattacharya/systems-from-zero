# msg-11 Share groups and running Kafka in production (format 2)

Generator: `brief/gen/msg11.py`. Record: `content/lessons/msg-11.json`. Saved runs: `brief/gen/runs/msg-11/`.
Old record (format 1): opening, closing, 5 sections, stepper, inline invented `sms.send` code, flashcards.

## What changed

- 6 parts, 2,105 words (334, 342, 332, 400, 372, 325). The video `share-groups` stays at part 2 (index 1), "A lock
  on each record".
- The old section 2 (locks, answers, limit, DLQ, settings, order) is now two parts: the lock (part 2) and the answers,
  the limit and the dead-letter topic (part 3). The comparison with a queue is part 4, partitions and lag part 5, the
  poll wrapper part 6. Tiered storage is a short sourced paragraph in part 5 and in the deeper.
- Each try box runs a lab demo, or a broker command (part 4). Before, sections 3 had no try box.
- Compare: the explicit loop of `RedeliveryDemo` in Java and Kotlin (lab code, not invented). Drill: the reference
  `records()` of `RecordFlow.kt`, `solo`. Worked example: replay of `RedeliveryDemo` on a share-partition, in text.
- Analogy: coffee counter slips on a rail, a 30-second timer clip (lock), tally marks (delivery count), the manager's
  spike (DLT, as in msg-09), and the café notebook (log) where the finished record stays. The old kitchen with cooks
  and rails is gone (not a course picture).
- before: msg-08, msg-01, msg-09; quiz from msg-08. Minutes 65: words 16, tries 22, lab 12, quiz 5, drill 5, video 5.

### Lab changes

- The eight demos of l11 read the broker address from `KAFKA_BOOTSTRAP` (default `localhost:9092`). No test,
  solution or exercise changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 | One partition feeds one reader, or three | Compare | Q3: the same topic in two versions, consumer group and share group; the difference is who gets records |
| 2 | A lock that runs out frees the record | Sequence | Q4: c1, broker, c2 in turns; the order (take, freeze, c2 polls, lock runs out, c2 gets 0 and 1) is the point |
| 3 | Five deliveries, then the dead-letter topic | Flow | Q5: one record goes through stages: acquired, released, archived, dlq. topic |
| 4 | An accept leaves the record in the log | Compare | Q3: queue and share group after the same two acknowledgements; the difference is deleted or kept |
| 5 | Two partitions hold all of the lag | Bars | Q1: three numbers on one scale (0, 1,000, 1,000) |
| 6 | wakeup() ends a blocked poll early | Sequence | Q4: worker, poll thread, broker in turns; the order poll, hand over, wakeup, exception, close |

figshot: 0 problems; light and dark looked at.

## Measured facts

Test Mac: Apple M2 Max, Kafka 4.4.0 (`apache/kafka:4.4.0`), kafka-clients 4.4.0, broker
`docker compose -p msg-11 -f env/kafka.yml -f <scratch>/kport11.yml` on port 56260, `down -v` after. Raw output in
`/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-09/r11/`.

| Fact | Result | Command |
|---|---|---|
| Consumer group: one member gets all 12; share group 4 each, split changes | Java s1 [4,5,8,9] s2 [2,3,6,7] s3 [0,1,10,11]; Kotlin other pairs; about 8 s each | `ShareGroupDemo[Kt]` |
| Lock 15 s: c1 holds 0,1 at 6.1 s; c2 gets 2-5 at 11.6 s, 0,1 delivery 2 at 21.1 s | Same in Java, Kotlin, and a third Java run (11.7) | `RedeliveryDemo[Kt] -Pargs=lock` |
| Offset 0 released: deliveries 1-5, archived at 5; DLQ: offset 3 count 1 "Offset rejected by client.", offset 0 count 5 "Offset delivery count exceeded the threshold.", value null | Same in Java and Kotlin | `RedeliveryDemo[Kt]` |
| Broker defaults: lock 30000 (15000-60000), limit 5 (2-10), record locks 2000 (max 4000), session timeout 45000, prefix `dlq.`, retention 168 h, share state topic 50 partitions RF 1 | Listed | `kafka-configs.sh --entity-type brokers --describe --all` |
| Group: `share.auto.offset.reset` latest for a new group, `errors.deadletterqueue.copy.record.enable` false | Listed | `kafka-configs.sh --entity-type groups --describe --all` |
| Bounds: "share.record.lock.duration.ms must be in the range 15000 to 60000 inclusive.", limit 11 refused with 2 to 10 | Errors | `kafka-configs.sh --alter` |
| `share.version` level 2 | Finalized 2 | `kafka-features.sh describe` |
| AcknowledgeType ACCEPT, RELEASE, REJECT, RENEW; client defaults `share.acknowledgement.mode` implicit, `share.acquire.mode` batch_optimized | Listed | `javap`, `ConsumerConfig.configDef()` |
| Lag 0, 1000, 1000; same from the tool | Same in Java and Kotlin | `LagDemo[Kt]`, `kafka-consumer-groups.sh --describe` |
| Share group describe: START-OFFSET 0, LAG 0 after the run | As printed | `kafka-share-groups.sh --describe` |
| Poll on `kafka-poll`, worker on `main`, collector on `DefaultDispatcher-worker-2`; ended 504-526 ms after record 5, timeout 10 s | 6 runs | `PollThreadDemo`, `FlowDemoKt` (3 each) |
| Lab: stubs 15 of 15 fail; solution 15 pass (SharePartitionTest 8, RecordFlowTest 5, ShareGroupOnBrokerTest 2 in 10.3 s) | As listed | `:kafka:test`, `:kafka:solutionTest --tests 'sfz.msg.l11.*'` |

Sources read in this session: KIP-932 (states available, acquired, acknowledged, archived; SPSO and in-flight
records; status Accepted); RabbitMQ quorum queues (delivery limit 20, then drop or dead-letter); Kafka 4.4 tiered
storage page (`remote.log.storage.system.enable`, `remote.storage.enable`, `local.retention.ms`, no production
RemoteStorageManager, `LocalTieredStorage` test plugin, no compacted topics).

The sizing example (6,000 a second, 10,000 per partition, 400 per reader) and the 200 ms text time are labelled as
assumed rates.

## Removed claims

- Share groups early access in 4.0, preview in 4.1, production-ready in 4.2; KIP-1222 for RENEW; KIP-1191 by number:
  no source read (RENEW and the DLQ themselves are measured).
- Tiered storage production-ready since 3.9 (KIP-405): the page read does not give a version.
- Spring for Apache Kafka 4.1 brings kafka-clients 4.2.2, Quarkus 3.40 brings 4.1.1, brokers accept clients from 2.1,
  Quarkus `throttled` and `fail` defaults, `ShareKafkaMessageListenerContainer`: not read again.
- KIP-1323 (start offsets from a consumer group), KIP-1241 (`remote.copy.lag.*`), the 4.3.2 tiered retention bug,
  the broker log line "should be delivered alone in this fetch", Confluent's warning about the DLQ.
- RabbitMQ consumer timeout row and RabbitMQ streams paragraph.

## Spoken lines of the video `share-groups` that the lesson no longer gives

- Lines 1 to 6 and 27 (kitchen, six rails, cooks, "Paid to admire the rails"): the lesson picture is the coffee
  counter with slips; the kitchen is not a course picture.
- Line 12 "Kafka 4.2 can do that": the version is not sourced now.
- Line 51 "When c1 wakes up and answers, its answers are refused": not run (the demo never lets c1 answer).
- Lines 71 to 76: the Java and Kotlin reader with `sms.send` is not in the lab; the lesson shows `RedeliveryDemo`.
The lock (30 s), delivery limit (5), bounds (15 to 60 s, 2 to 10), the archive and the DLQ header with the offset
agree with the runs.

## Not tested

- A member that answers after its lock ran out.
- Tiered storage (no plugin in the lab).
- Spring and Quarkus.
- The partition sizing rates.
