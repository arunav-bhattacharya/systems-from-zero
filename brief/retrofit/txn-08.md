# txn-08 Transactions in NoSQL (format 2)

Generator: `brief/gen/txn08.py`. Record: `content/lessons/txn-08.json`. Old record (format 1): 4 sections with two
SVG steppers, an opening, a closing and flashcards, about 4,300 words of section prose.

## What changed

- 6 parts, 2,110 words of prose (334, 370, 377, 354, 314, 361). Each part starts with the action or the answer and ends
  with one "Next action:" line. No contractions, no modals, no dashes.
- The old section 1 (DynamoDB) is now two parts: the prepare and the conflict (index 0, keeps the subject of the video
  `nosql-transactions`), and the coordinator crash with the ledger (index 1). The old section 4 is now two parts:
  Accord (index 4) and the better layout (index 5). MongoDB and Cassandra LWT keep one part each.
- One running example: `A-1001` (10000), `A-2002` (5000), `A-3003` (0), the data of `TwoPhaseDemo`,
  `MongoTransfersTest` and the mongosh script.
- New keys: `format`, `before` (txn-07, txn-04, repl-07), one figure for each part, `compare` as a table. Removed:
  `opening`, `closing`, `flashcards`, the two steppers. The old `compare` (a Kotlin sample that is not in the lab) is now
  a table. The drill is now `Acceptor.prepare` and `accept`, read from the solution file by `funs()`; the old drill was
  a Kotlin loop that is not in the lab.
- The lab task: same files, same 14 tests, 5 steps, 3 hints (was 4 steps, 5 hints).
- No lab code, test, solution, demo or env file changed.
- No stage (the task said not to write one).
- Minutes: 70, an estimate: 2,110 words at 130 a minute (16), try boxes 25, lab 5 steps (15), quiz 5, drill 5,
  video 5.4. Sum 71.6, rounded to 70.

## Analogy (rule 7)

The office of txn-07: Omar the coordinator, his notebook as the decision log, Nina and Ben at the wallets and payouts
desks. DynamoDB: many clerks like Omar, and the notebook in a shared cabinet, so any clerk finishes a payment; a desk
that holds a row says no at once. MongoDB: each clerk works from a photocopy of the balance sheet (the snapshot), the
first writer wins. Reason: txn-08 builds on txn-07 (the in-doubt coordinator), so the same picture carries the same
idea, and each object does what the system does (notebook = decision log, desk = storage node). The old travel-agent
picture is gone.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 DynamoDB conflict | A-1001 is in flight for T1, so T2 hears no at once and cancels | Sequence | Q4: two coordinators and two storage nodes in turns; the order (prepare, reject, cancel) is the point. Q1-Q3 no |
| 2 Ledger and recovery | The decision is in a ledger table, so a new coordinator can finish T3 | Compare | Q3: the same coordinator crash in two versions (txn-07 log on one disk, DynamoDB ledger); the drawing shows where the decision lives and who acts |
| 3 MongoDB | The first writer of A-1001 wins, and tx2 fails at once with WriteConflict | Sequence | Q4: tx1, the document, tx2 and an outside reader in turns; the order of the box matters. Q1 no (one number per step) |
| 4 Cassandra LWT | A plain insert is one write, and an LWT is four rounds to a majority | Compare | Q3: the same insert in two versions (plain, IF NOT EXISTS); the path differs (1 arrow, 4 arrows). Q1 no: the times are three ranges in the text, the claim is the rounds |
| 5 Accord | One Accord statement reads, decides and writes four partitions | Anatomy | Q2: one piece of text (the transaction) and its parts (LET, IF, writes, COMMIT) |
| 6 Layout | Three one-document steps replace one transaction across two documents | Compare | Q3: the same payment in two layouts; arrows go to two documents at once or to one at a time |

No isometric scene: Q6 is not the first "yes" for any part. `figshot.cjs txn-08`: 0 problems. Light and dark
pictures looked at (wide and phone in one sheet each).

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3, JDK 25.0.5)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-08/run/`. The psql-like boxes ran with
`-p txn-08` (`txn-08c`, `txn-08a` for the Cassandra ones) and a port override (55408, 55418), then `down -v`.

| Fact in the text | Result | Command |
|---|---|---|
| Solution passes 14 tests | 14 tests (9 Paxos, 5 Mongo), 0 failures, BUILD SUCCESSFUL in 25 s | `./gradlew :nosql:solutionTest --tests 'sfz.txn.l08.*'` |
| Stubs fail all 14 (lab step 1) | 14 tests completed, 14 failed | `./gradlew :nosql:test --tests 'sfz.txn.l08.*'` |
| `TwoPhaseDemo` output, total 15000 | As in parts 1 and 2 | `./gradlew :nosql:demo -Pmain=sfz.txn.l08.demo.TwoPhaseDemoKt` |
| mongosh box output | As in the expect; outside write 2004, 2003, 2002 ms (three runs) | box of part 3 |
| MongoDB version 9.0.9, `transactionLifetimeLimitSeconds` 60, `maxConcurrentMultiDocumentTransactions` 10000 | getParameter | mongosh |
| `TooManyOpenTransactions` with the limit at 1 | "there are already 1 open transactions, which meets or exceeds the limit of 1" | separate mongosh script |
| `withTransaction` stops after 120 s | `MAX_RETRY_TIME_LIMIT_MS = 120000` in `ClientSessionImpl`, driver 5.14.0 (the lab's) | `javap` on the jar in the Gradle cache |
| Cassandra 5.0.9 healthy after 64 s | `time ... up -d --wait` | box of part 4 |
| LWT trace: four rounds, retry `[applied] False` with an empty accepted proposal and no commit | As in the expect | box of part 4 |
| First run (cold node): plain 21954 us, LWT 53073 us; warm runs: plain 708, 871, 765 us; LWT 5583, 6470, 5602 us; losing LWT 3567, 4931, 4074 us | three runs after `DROP KEYSPACE` | box of part 4 |
| `cas_contention_timeout: 1000ms`, `#paxos_variant: v1` default, v1 4RTs write, v2 2RTs write and "recommended", upgrade and rollback steps | `cassandra.yaml` of the image | `grep` in the container |
| Accord box output and the cqlsh warning; 6.0-alpha2 healthy after 59 s; `accord: enabled: true` in the yaml | As in the expect | box of part 5 |
| Saga steps: 1 then 0 on a second run; between steps 7000 / 5000; end 7000 / 8000 | As in the worked example | mongosh script (the worked steps) |

## Facts from sources read in this session (not run)

| Fact | Source |
|---|---|
| 100 distinct items, 4 MB, one account and one Region; Query/Scan can see part of a transaction; client token valid 10 minutes after the request finishes; two underlying writes per item, also for cancelled ones; the SDK does not retry `TransactionCanceledException` | AWS docs, transaction-apis.html |
| Fleet of coordinators, any one takes any transaction; timestamp from the coordinator clock; prepare checks (condition, timestamp, no ongoing transaction); ledger is a DynamoDB table keyed by transaction id; recovery managers; duplicate finishers are safe; storage nodes ask for recovery; single-partition shortcut in one round; Deeper: GetItem not blocked, buffered writes, TransactGetItems reads twice, max delete timestamp | Idziorek et al., USENIX ATC 2023, sections 3.1 to 3.5 and 4 (`pdftotext` of the PDF) |
| Standalone MongoDB does not support transactions; an expired transaction is aborted by a periodic cleanup; an outside write waits for the transaction | MongoDB docs, production considerations |
| 5.0.9 is the latest GA; 6.0 not on the download page | cassandra.apache.org/_/download.html |
| Accord: strict serializable across partitions and tables, leaderless, one round trip under normal conditions, `nodetool cms initialize`; article date April 24, 2026 | Instaclustr article |
| Jepsen 4.2.6 (2020): failed to keep snapshot isolation; take care to use write concern majority | jepsen.io/analyses/mongodb-4.2.6 |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| DynamoDB Local runs transactions one at a time and committed 20 concurrent payments on the first try | Not rerun; the demo is called a model of the paper instead |
| A multi-shard MongoDB transaction commits with two-phase commit, one shard as coordinator | No source found in the pages read |
| A Cassandra batch with an `IF` cannot span partitions | Not in the CQL page read; not run |
| Accord is off until `accord.enabled: true` (a default) | Not checked; the text says only that the lab appends the setting |
| "As of November 2026 still alpha", 6.0 has no release date | Replaced by the download page fact (5.0.9 latest GA, 6.0 not listed) |
| Spanner and CockroachDB run 2PC over consensus groups | Kept only as a pointer to the lesson on distributed SQL |
| DynamoDB global tables and Streams do not keep a transaction together | No source read; cut from Deeper |
| Accord fast path falls back to a slower path under contention | No source read; cut |
| A retry with "the same idempotency key" for a cancelled transaction | The docs read say only that the client token is valid for 10 minutes; the text keeps that |
| `attribute_not_exists` for an idempotency claim in DynamoDB | No source read and no run; the text uses Cassandra `IF NOT EXISTS` and the Mongo unique `_id` (both run) |
| Old Kotlin `withTransaction` compare sample and old drill loop | Not lab code |

## Spoken lines of the old video that the new text does not support

Video `nosql-transactions` (`web/video/nosql-transactions.vtt`, section 0, title "Why didn't my payment wait its turn?"):

1. "Last lesson, waiting was exactly the weak spot." A relative lesson reference (rule 5); the text names the lesson on two-phase commit.
2. "...sends T2 again, with the same idempotency key, a unique id that makes a repeat do nothing." The sources read do not support a same-token retry of a cancelled transaction.
3. The travel-agent lines ("Picture a travel agent booking a flight and a hotel..." to "Here, the whole thing takes milliseconds."). Not wrong, but the new analogy is Omar's office (rule 7: one picture for one idea across lessons).

No other line is wrong: the balances (70.00, 80.00, 20.00, 50.00), the three prepare checks, two writes per item, 100 changes in one Region, and the ledger and recovery all agree with the demo and the sources. No line names a key or a date.

## Checks

- `python3 site/validate.py content/lessons/txn-08.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-08 <scratch>`: 0 problems.
- `./gradlew :nosql:solutionTest --tests 'sfz.txn.l08.*'`: 14 passed.

## Not tested

- The intermediate counts of the lab steps (which tests pass after each step) with a half-done stub.
- The learner commands with the default compose project and ports (run with `-p` and port overrides instead).
- A real DynamoDB, a sharded MongoDB, a multi-node Cassandra and Accord under contention.
- The page in the site build (not run, as the task says).
