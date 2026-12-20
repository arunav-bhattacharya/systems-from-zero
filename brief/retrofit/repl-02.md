# repl-02 Replication logs: statements, WAL and logical rows (format 2)

Generator: `brief/gen/repl02.py`. Record: `content/lessons/repl-02.json`. Old record (format 1): 4 sections, book
voice, opening, closing, an aside, flashcards. No stage (not asked).

## What changed

- 5 parts, 1,654 words of prose (362, 303, 350, 331, 308). Index 0 keeps the subject of the video `replication-logs`:
  send the statement or the result.
- The old section 1 had the statement log and MySQL formats in one: now two parts (index 0 sim demo, index 1 a real
  MySQL 8.4 run with the unsafe-statement notes and the `INSERT_ID` event).
- The WAL, logical and trigger boxes now use the single server `env/postgres.yml` (database `course`), not
  `env/postgres-ha.yml`: none of them needs a standby, and the commands are shorter.
- New keys: `format`, `before` (repl-01, store-06), `analogy`, `in_your_world`, `mistake`, one figure or `no_figure`
  per part, the four-log table moved to `compare`. Removed: `opening`, `closing`, `flashcards`, the aside.
- Lab: same file, same 21 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,654 words (12.7), try boxes (22), lab (15), guess and quiz (6), drill (4), video (4.3).

## Analogy

The café notebook copied at two branches (repl-01): the head clerk sends the instruction ("raise each price by 10
cents, write today's date") or the result ("coffee is now 2.60"); a photocopy of the page is the WAL. The old video
uses the same café and branches with a price text, so the picture stays. Breaks: the WAL also holds index and cleanup
pages that no person reads.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Statement log | The follower runs the SQL again and gets new values | Sequence | Q1 to Q3 no; Q4: leader and follower in turns, the second delivery of `fee + 30` is the point |
| 2 MySQL formats | none | `no_figure` | Three formats with the same properties: a table. The run is a list of server messages |
| 3 WAL | A WAL record names a file and a page, not a row | Anatomy | Q1 no; Q2: one piece of data (a `pg_waldump` record) and its parts |
| 4 Row log | A row entry applied two times still says 350 | Compare | Q3: the same UPDATE in two versions (statement, row) and their results |
| 5 Trigger | With the trigger, each insert writes two rows | Compare | Q1 no (two times only); Q3: the same 20,000 inserts with and without the trigger; the arrow to the second table is the difference |

No isometric scene: Q6 is never the first "yes". `figshot.cjs repl-02`: 0 problems (after one fix: the anatomy was
off centre). Wide and phone, light and dark, looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-01/run/` (`r02-*`, `mysql-binlog*`, `pg-*`).

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 21 tests | 21 tests, 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.repl.l02.*'` |
| Stubs fail 21 | 21 tests completed, 21 failed | `./gradlew -q :sim:test --tests 'sfz.repl.l02.*'` |
| LogsDemo: 1000360 vs 1000010, `d850e0b3` vs `23c52a1a`, fee 60 vs 30; `pin` keeps fee 60 | as in text; same in 3 runs | `LogsDemoKt`, `-Pargs='pin'` |
| 59 bytes of the UPDATE | `len()` = 59 | python3 |
| MySQL 8.4.13: `ROW`; warning 1287 deprecated; note 1592 for `LIMIT` and `SYSDATE(6)`; no note in `MIXED`; events `Write_rows`, `Query` DELETE, `Intvar INSERT_ID=4`, `Query` INSERT, `Delete_rows`; file `binlog.000002` | as in text | `docker compose -p repl-01 -f env/mysql.yml -f <scratch>/port-mysql.yml`, the box with `mysql -vvv`, then `SHOW BINLOG EVENTS IN 'binlog.000002'` |
| PostgreSQL 18.7: four WAL records of one INSERT (Heap INSERT off 8, Btree INSERT_LEAF, Heap LOCK KEYSHR_LOCK on payments, COMMIT), file numbers 17475, 17487, 17439, database 16492, positions 0/2225658 to 0/2225768, refund id 8 | as in text | `-p repl-02 -f env/postgres.yml`, the box, `pg_waldump -p $PGDATA/pg_wal -s ... -e ...` |
| test_decoding: INSERT 300, UPDATE 350, DELETE refund 8, xids 858 to 860 | as in text | the box after `ALTER SYSTEM SET wal_level = logical` and restart |
| Trigger: 20,000 inserts 176, 180, 182 ms with, 66.8, 67.8, 68.6 ms without (`wal_level = replica`) | as in text | `capture.sql`, three runs. Three earlier runs with `wal_level = logical`: 170 to 196 ms and 69 to 83 ms (not in the text) |

Containers removed with `down -v`. Ports 55751 (MySQL) and 55760 (PostgreSQL).

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Log shipping between different major releases "is not possible" | PostgreSQL 18 docs, warm-standby 26.2.1 |
| Logical replication: schema and DDL not replicated; sequence data not replicated | PostgreSQL 18 docs, logical-replication-restrictions |
| Output plugins; `pgoutput` is the standard plugin of logical replication | PostgreSQL 18 docs, logicaldecoding-explanation, logical-replication-architecture |
| TRUNCATE triggers only at statement level, not per row | PostgreSQL 18 docs, trigger-definition |
| "Each operation in the oplog is idempotent"; multi-updates become individual operations | MongoDB manual, replica-set-oplog |

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| MySQL copied only statements until 5.1; rows default since 5.7; MySQL 8.0 changed the auto-increment lock mode | Not read; the text gives the measured 8.4 default and the deprecation warning |
| MySQL treats `NOW()` as safe because it logs the source time | Not measured in statement format |
| VoltDB deterministic procedures; Pgpool-II warning quote | Not read |
| Oracle redo log shipping | Not read |
| Slony-I, Bucardo | Not read |
| Debezium and Kafka by name | Not read; the text says "change data capture" and names the lesson |
| PostgreSQL 19 adds sequence sync | Not read |
| The UPDATE of 80,000 rows gives "80,000+ page records" | Kept as "80,000 or more records" in the compare table: one heap record per row at least; not measured |

## Spoken lines of the old video `replication-logs` (videos/captions/ReplicationLogs.vtt)

1. "MySQL, a popular free database, copied changes only this way until version 5.1." No source read now; the line is
   not in the new text.
2. "59 bytes, even if it changes 80,000 rows." 59 is correct; 80,000 is an example, as in the text.
3. "MySQL does some of this." True (the text shows `INSERT_ID`), but the text does not claim the time pin.
4. "Durable execution met the same rule..." Moved to Go deeper, still true.

The demo numbers of the video (350 ms, fee 60, ids 7 and 8) match the demo and the lab tests. No line is wrong.

## Checks

- `python3 site/validate.py content/lessons/repl-02.json`: 0 errors, 1 warning (info).
- `figshot.cjs repl-02`: 0 problems.

## Not tested

- The boxes with the plain `docker compose -f env/...` (run with `-p` and other ports).
- `SHOW BINARY LOG STATUS;` was run in a separate call, after the box; the file name can be different for a learner.
- The page in the site build.
