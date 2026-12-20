# stream-01 Two systems, one truth: dual writes and change data capture (format 2)

Generator: `brief/gen/stream01.py`. Record: `content/lessons/stream-01.json`. Old record (format 1): 5 sections with an
opening, a closing, an aside, a `sim` (the six orders of the race), a `stepper` and flashcards.

## What changed

- 5 parts, 1,604 words of prose (295, 314, 322, 360, 313). Each part starts with the answer and ends with one
  "Next action:" line. One running example: `pay-981` (acct-17, 4000) with a capture and a refund that race.
- Part 1 (index 0) keeps the subject of the video `dual-writes`: the race of a dual write.
- Removed: `opening`, `closing`, `aside`, `flashcards`, the `sim` of part 1 (its try box is now a count of the six orders
  on paper, checked by a script) and the `stepper` of part 2 (now a compare figure).
- Removed facts with no run and no source read now: the uptime arithmetic (99.95% times 99.9%), the batch-job framing
  (2:00 nightly rebuild), the DBLog attribution (the Debezium docs now name DDD-3, not DBLog), MySQL binlog, MongoDB
  change streams and DynamoDB Streams details in Go deeper, Debezium Server, Cassandra CDC, `pg_logical_emit_message`
  with `true` (an outbox with no table).
- New keys: `format`, `before` (repl-02, txn-07), `analogy`, `in_your_world`, `mistake`, one figure for each part.
- The try boxes keep the psql steps of the old lesson, split over parts 2 and 3, and run against `env/kafka.yml` with the
  profile `cdc` (port 5433 for the learner).
- Lab: same files, same 11 tests, 4 steps, 3 hints. The drill answer is `poll` read from the solution file.
  No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,604 words at 130 a minute (12.3), try boxes (18), lab 4 steps (12), quiz 5, drill 5,
  video 5.0. Total 57, rounded to 55.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A dual write splits the order | Each write succeeds, and the two stores disagree | Sequence | Q4: two clients, PostgreSQL and the index write in turns, and the order of the four writes is the bug. Q1 to Q3 no |
| 2 One writer | One writer gives one order to all copies | Compare | Q3: the same system two times; the drawing shows an arrow to two stores, or one store and a follower |
| 3 CDC reads the WAL | The follower confirms after the index has it | Sequence | Q4: payment code, PostgreSQL, follower and index in turns; a CDC event to a derived store, and the confirm after the apply is the point |
| 4 Slot first, then copy | Slot first, then copy, or a write is lost | Compare | Q3: the same start in two orders; the refund lands in neither or in the slot. Q4 later in the order |
| 5 An unread slot fills the disk | An unread slot keeps WAL for each write | Chart (bars) | Q1: four measured sizes to compare |

No isometric scene: question 6 is not the first "yes" for any part. `node site/figshot.cjs stream-01`: 0 problems. Light,
dark, wide and phone pictures looked at.

## Analogy

The café notebook (the log, as in found-01 and msg-02), an index binder at the support desk (the search index: the index
of found-01 and shard-04 is an index), and a clerk who copies each line with a bookmark (the saved position of msg-07 and
msg-10: here the confirmed LSN of the slot). Chosen because the reader already has each picture for the same idea. The
old lesson used a board for the index; "board" is the slot map of shard-03, so it is not used here.

## Measured facts

Test Mac: Apple M2 Max, Docker 29.5.3, Compose v5.1.4. PostgreSQL 18.7 (image `postgres:18` of `env/kafka.yml`, profile
`cdc`), run as `docker compose -p stream-01 -f env/kafka.yml -f <scratch>/port01.yml --profile cdc` on port 56300, and
removed with `down -v`. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-stream-01/r01_*.txt`.

| Fact in the text | Result | Command |
|---|---|---|
| 11 solution tests pass (parts 1, 3, 4, lab) | 11 tests, 0 failures (DualWriteTest 2, poll 6, bootstrap 3) | `./gradlew -q :sql:solutionTest --tests 'sfz.stream.l01.*'` |
| The stubs fail all 11 (lab step 1) | 11 tests completed, 11 failed | `./gradlew -q :sql:test --tests 'sfz.stream.l01.*'` |
| Six orders, two differ (part 1 try) | 6 orders, 2 differ, the two named in the expect | python enumeration, `r01_orders.txt` |
| Slot start `0/1C2FD28`; terminal 2 waits for the commit, `Time: 1897.261 ms`; table ends REFUNDED | as in the text (the wait is the time before COMMIT) | try of part 2 |
| Slot lists 768 CAPTURED then 769 REFUNDED, LSNs `0/1C2FD60` to `0/1C2FEE8`; the setup INSERTs are absent | as in the text | try of part 3 |
| A peek uses up nothing; `confirmed_flush_lsn` 0/1C2FD28; advance to 0/1C2FEE8; count 0; xid 770 | as in the text | try of part 4 |
| `retained` 40 MB after 200,000 inserts, 176 bytes after advance, CHECKPOINT, advance; `wal_status reserved` | as in the text (old lesson: 58 MB) | try of part 5 |
| 9.4, 18.7, 37.6 MB after 50,000, 100,000, 200,000 inserts; 176 bytes after confirm | three runs: 9,823,552 / 19,644,008 / 39,444,024 bytes, the other runs within 1,500 bytes; 176 each time | chart script, `r01_chart.txt` |
| `max_slot_wal_keep_size` -1, `idle_replication_slot_timeout` 0 | SHOW on 18.7 | `r01_settings.txt` |
| `pg_logical_emit_message(false, ...)` runs | returned a row | `r01_settings.txt` |

Facts with a source read in this session, not run:

| Fact | Source |
|---|---|
| A slot keeps WAL and catalog rows also with no connection; position saved only at checkpoint, so changes can come again after a crash; a slot holds back VACUUM, in extreme cases a wraparound shutdown; exported snapshot over the replication protocol; failover slots with `failover` and `sync_replication_slots` | PostgreSQL 18 docs, logical decoding concepts |
| 200 GiB disk filled in less than two weeks; RDS heartbeat to `rdsadmin` each 5 minutes; `archive_timeout`; 64 MB segments; about 18 GB a day; alert above 100 MB; heartbeat with `pg_logical_emit_message`; `pgoutput` carries messages from PostgreSQL 14 | Morling, "The insatiable Postgres replication slot" |
| `snapshot.mode = initial` is the default; snapshot events have `op` `r`; incremental snapshots in chunks by primary key, while streaming continues | Debezium PostgreSQL connector docs (3.8 is the stable docs; the lab pins the image 3.7.1.Final) |
| The OpenSearch document APIs (index, get, update, delete, bulk, multi-get, by query, reindex, term vectors) have no prepare call | OpenSearch docs, document APIs index page |

## Not tested

- The learner's commands with the default project and port 5433 (run with `-p stream-01` and port 56300 instead).
- Two interactive terminals: the race ran as two psql processes started from a script, the first with `sleep 3` before
  `COMMIT`.
- The 4 + 6 + 3 test counts of lab steps 2 to 4 follow from the test classes; the stubs were not filled step by step.

## Video `dual-writes` (section 0): spoken lines that are now wrong or not in the lesson

- "Then it stalls for a couple of milliseconds, say while the program clears out unused memory." The time is not measured.
- "In Java and Kotlin, it's these two lines": the lab is Kotlin only.
- "The price is lag: the index hears each change a few milliseconds late." Not measured; the lesson gives no lag number.
- "That screen reads a copy, rebuilt every night": the nightly batch job is no longer in the lesson.
- The café board and helper of the video differ from the lesson's analogy (index binder and clerk with a bookmark).
