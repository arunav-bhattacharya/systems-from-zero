# msg-10 Transactions and exactly-once (format 2)

Generator: `brief/gen/msg10.py`. Record: `content/lessons/msg-10.json`. Saved runs read by the generator:
`brief/gen/runs/msg-10/txndemo.txt`, `zombie.txt`. Old record (format 1): opening and closing, 5 sections, a stepper,
an aside, inline Java/Kotlin fences, flashcards. Pairs track.

## What changed

- 6 parts, 1,936 words of prose (298, 325, 350, 317, 336, 310). Part 2 (index 1) keeps the subject of the video
  `kafka-transactions`: the entries and the offset in one transaction.
- The old last section (fencing, and where exactly-once ends) had two concepts: now part 5 (fencing) and part 6 (the
  edge: database rows, calls, KIP-939, outbox).
- Part 3 (two-phase commit inside Kafka) has a measured try box (`kafka-transactions.sh list` and `describe`, and the
  description of `__transaction_state`), and a measured cost run on the test Mac next to the Confluent numbers.
- New keys: `format`, `before` (msg-06, msg-07, txn-07), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper, the inline fences, the invented worked-example code
  (now a replay of the `TxnDemo` partition by hand, in text).
- Compare: instance 2 of `LedgerDemo` (Java `try (var c2 ...)`, Kotlin `consumer().use { c2 -> ... }`). Drill: the
  reference `lastStableOffset` and `read` of `TxnPartition.kt`, marked `solo` (the model has no Java twin).
- Analogy: the café notebook (log) copied into the ledger notebook with a bookmark (offset), pencil and ink, and "one
  line in the office diary" as the commit point (the picture of the lesson on two-phase commit), a newer badge number
  for fencing. The old address book with a sticky note is gone: a sticky note is the course picture for a cache entry.
- Minutes: 65, an estimate: 1,936 words (15), try boxes (22), lab 4 steps (12), quiz 5, drill 5, video 5.5.

### Lab changes

- The six demos of l10 read the broker address from `KAFKA_BOOTSTRAP` (default `localhost:9092`); before, the address
  was a constant `localhost:9092`. No test, solution or exercise changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Two writes | Two writes, one crash, and four entries twice | Sequence | Q4: instance 1, `ledger-entries`, offsets, instance 2 in turns; the order (entries, crash, read offset 0, entries again) is the point |
| 2 One transaction | One commit makes entries and offset visible | Sequence | Q4: instance 2, coordinator, `ledger-entries`, offsets; the order of the five calls and the markers |
| 3 2PC inside Kafka | One line in a replicated log decides | Sequence | Q4: producer, coordinator, transaction log, partitions; the order PREPARE_COMMIT, markers, COMPLETE_COMMIT is the protocol. The mapping to 2PC is a table in the text, not a figure |
| 4 Markers and LSO | An open transaction stops read_committed at 6 | Anatomy | Q2: one piece of data (the partition after step 4) and its parts: records, markers, the open record, the LSO mark. Q1 no |
| 5 Fencing | A newer epoch fences the frozen copy | Sequence | Q4: instance A, partition, instance B in turns; the order (A writes, freezes, B raises the epoch, A is refused) matters |
| 6 The edge | The abort hides the entry, not the database row | Sequence | Q4: ledger, database, Kafka in turns; the order insert, send, abort, insert again is the point |

No isometric scene: Q6 is not the first yes of any part. `figshot.cjs msg-10`: 0 problems; light and dark looked at.
The phone LSO line first touched the cards; the cards were made narrower.

## Measured facts

Test Mac: Apple M2 Max, Kafka 4.4.0 (`apache/kafka:4.4.0`, `env/kafka.yml`), kafka-clients 4.4.0. Broker:
`docker compose -p msg-10 -f env/kafka.yml -f <scratch>/kport10.yml` on port 56250; `down -v` after the runs. Raw
output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-09/r10/`.

| Fact in the text | Result | Command |
|---|---|---|
| Plain: instance 2 starts at 0; 10 entries, pay-0..3 two each, for both readers | As in the text (Java and Kotlin) | `LedgerDemo[Kt]` |
| Txn: init aborts instance 1; `read_committed` 6, `read_uncommitted` 10 | As in the text (Java and Kotlin) | `LedgerDemo[Kt] -Pargs=txn` |
| TxnDemo five steps, stops at 3, 5, 6, 6 (step 4, LSO), 9; `f` hidden in step 4 | As in the text (Java and Kotlin) | `TxnDemo[Kt]` |
| Markers are control records `endTxnMarker: COMMIT` at 2, `ABORT` at 4; each marker has epoch one higher than its records | Seen in the dump | `kafka-dump-log.sh --print-data-log` of the txn-demo partition |
| Zombie: epochs 1 then 4; send and commit `InvalidProducerEpochException`, abort `ProducerFencedException`; reader sees pay-1 of A and pay-2 of B; a later run epochs 6 and 9 | As in the text | `ZombieDemo[Kt]` |
| `transaction.version` finalized level 2 | Level 2 | `kafka-features.sh describe` |
| `list` / `describe`: `CompleteCommit`, timeout 60000, epoch 3; `__transaction_state` 50 partitions, compact, RF 1; broker default RF 3 | As in the text | `kafka-transactions.sh`, `kafka-topics.sh --describe`, `kafka-configs.sh --describe --all` |
| Defaults: `transaction.timeout.ms` 60000, `isolation.level` read_uncommitted, `enable.idempotence` true, `enable.auto.commit` true | As listed | `ProducerConfig/ConsumerConfig.configDef().defaultValues()` |
| KafkaProducer 4.4.0 has `initTransactions()`, begin, send offsets, commit, abort, and no `prepareTransaction` | As listed | `javap` |
| Cost: 200,000 records of 1 KB, `acks=all`: plain 49,652 / 168,776 / 46,620 rec/s; transaction every 100 ms 69,180 / 156,128 / 162,601 rec/s | Text gives the ranges and says load dominated | `kafka-producer-perf-test.sh` (3 runs each, alternating) |
| Lab: stubs 16 of 16 fail; solution 16 pass (TxnPartitionTest 8, LedgerTransformerTest 5, TransactionsOnBrokerTest 3 in 6.4 s) | One first `solutionTest -q` run ended BUILD FAILED with the cause not captured (no XML kept); three later runs passed, 16 of 16 | `./gradlew :kafka:solutionTest --tests 'sfz.msg.l10.*'` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Commit order PREPARE_COMMIT, markers, final COMMITTED; the log is replicated; LSO used for lag in read_committed; `.txnindex` and aborted list in fetch responses (deeper) | KIP-98 |
| 3% vs acks=all, 1 KB, 100 ms; Streams 15% / 30% at 100 ms, no cost at 30 s | Confluent blog, 2017 |
| KIP-939 proposes `prepareTransaction`, `completeTransaction`; status Accepted | KIP-939 page |
| `sendOffsetsToTransaction` with group metadata, a fenced member's offsets refused | KafkaProducer javadoc 4.4 |

## Removed claims

- KIP-890 and KIP-447 by number, the Jepsen/Bufstream finding (KAFKA-17754), the 4.0 upgrade note on
  `TimeoutException`, "bugs left transactions open forever", the commit that removed KIP-939 calls from 4.1 and 4.2:
  not read again. The epoch bump at each commit stays, from the dump and the feature level.
- DDIA 2nd edition chapter 12 reference (not read).

## Spoken lines of the video `kafka-transactions` that the lesson no longer gives

- The address book, sticky note, doorbell, friend, pencil and ink-stamp lines (1 to 11, 26 to 29, 44, 46, 52, 58, 59,
  81): the lesson picture is the café notebook with a bookmark and the diary line; a sticky note is the cache picture.
  Pencil and ink stay in the lesson analogy.
- "Here's one batch, in Java and in Kotlin" shows code that is not in the lab (the lesson compare uses `LedgerDemo`).
All numbers of the video (10 entries for 6 payments, 6 and 10 for the two readers, 14 entries in the check) agree
with the runs or with the reasoning of the lesson.

## Not tested

- A coordinator failover (one broker in the lab).
- Kafka Streams `exactly_once_v2` and its cost.
- The database edge of part 6 (no database in the lab).
