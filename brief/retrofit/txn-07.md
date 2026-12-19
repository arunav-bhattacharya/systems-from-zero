# txn-07 Atomic commit across machines: two-phase commit and XA (format 2, pilot)

Generator: `brief/gen/txn07.py`. Record: `content/lessons/txn-07.json`. Old record (format 1): about 13,000 words with the
steppers and boxes; book voice, an opening and a closing, 5 sections, flashcards.

## What changed

- 6 parts, 1,902 words of prose (294, 332, 281, 319, 321, 355). Each part starts with the action or the answer and ends
  with one "Next action:" line. ASD-STE100 sentences, no contractions, no modals, no dashes.
- One running example from start to end: 30.00 from `w-17` (database `wallets`) to `m-cafe` (database `payouts`), the
  data of the lab. The ids `txf-1`, `txf-2`, `txf-dup`, `txf-7` are the ids of the boxes, the tests and `XaDemo`.
- Part 2 (index 1) keeps the subject of the video `two-phase-commit`: the two phases of the protocol.
- The old sections 3 (crash) and the recovery of the old section 3 and worked example are one part (index 3): the
  validator allows 4 to 6 recap lines, so the lesson has 6 parts at most.
- New keys: `format`, `before` (txn-01, txn-05), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper (a 7-frame SVG step-through), the aside.
- The try box of part 2 is a trace on paper of the no vote of `txf-dup` (the lab test checks each fact of its answer).
  The try box of part 6 is a choice for three jobs. The other boxes keep the psql and `XaDemo` steps of the old lesson,
  with 4 steps or fewer.
- The lab task is the same task (same files, same 10 tests), in 5 steps and 3 hints. The drill is now the in-doubt
  query; its answer is read from `labs/sql/src/solution/resources/sfz/txn/l07/in_doubt.sql` by `sql()`.
- No lab code, test or solution changed.
- Minutes: 70, an estimate: 1,902 words at 130 a minute (15), try boxes (24), lab 5 steps (15), quiz 5, drill 5,
  video 5.4. Rounded to 70.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Two commits lose 30.00 | The debit commits, the credit is lost, and 30.00 is in no account | Sequence | Q4: the payment code, `wallets` and `payouts` talk in turns, and the order (commit, then crash) is the point. Q1 to Q3 no: two numbers only, no anatomy, one version |
| 2 The two phases | Each database votes yes, then one log line commits the payment | Sequence | Q4: coordinator, two participants and the log; the order prepare, votes, decision line, commit is the protocol |
| 3 PostgreSQL by hand | After PREPARE TRANSACTION, the change belongs to no session and keeps its locks | Flow | Q5: one transaction changes state (open, prepared, committed). Q4 no: the text follows one transaction, not turns between parties |
| 4 Crash and recovery | The next payment waits until the restarted coordinator reads COMMIT in its log | Sequence | Q4: coordinator, log, `wallets` and the next payment in turns; the order crash, wait, restart, read, commit matters |
| 5 XA and JTA | pgJDBC writes the three parts of an Xid into the PostgreSQL gid | Anatomy | Q2: one piece of data (the gid) and its parts. Q6 (the log on a local disk has a place) comes later in the order, so no isometric scene |
| 6 Ways around | Percolator keeps the decision in the data, so a reader can finish the commit | Compare | Q3: the same payment in two versions; the drawing shows where the decision lives (a separate log, or the primary lock) |

No part has an isometric scene: question 6 is not the first "yes" for any part. The stage (isometric) comes later from
another agent. `node site/figshot.cjs txn-07`: 0 problems. Light and dark pictures looked at.

## Measured facts

Docker Desktop hung from 18:23 to about 19:10. At 19:10 it answered (engine 29.5.3), and each run below is from the
test Mac after that. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/txn07/run/`.

| Fact in the text | Result on the test Mac | Command |
|---|---|---|
| The reference answer passes all 10 tests (part 2 try, part 4 body, warmup) | 10 tests, 0 failures, BUILD SUCCESSFUL in 23 s | `cd labs && ./gradlew :sql:solutionTest --tests 'sfz.txn.l07.*'` |
| The stubs fail all 10 tests (lab step 1) | 10 tests completed, 10 failed (`TODO` in `run` and `recover`, the trap query) | `./gradlew :sql:test --tests 'sfz.txn.l07.*'` |
| Box 1: `w-17` 7000, `m-cafe` 0 (part 1 body, caption, expect) | 7000 and 0, as in the text | psql steps of box 1, in `docker compose -p txn07check -f env/postgres.yml` |
| Box 3: `ERROR:  prepared transactions are disabled` and its HINT; `SHOW` 10; 10000 after the own PREPARE; the two gids; 7000 after phase 2 | Each value as in the text | psql steps of box 3, with `restart db` |
| Box 4: `blocked_by {0}`, `transactionid`; lock timeout error; two gids after the restart; `prepared transaction belongs to another database`; `w-17` 4000 | As in the text; the pid was 84 (old lesson: 85); the timeout error has a CONTEXT line | psql steps of box 4, with `restart db` |
| Box 4: the wait of terminal 3 with `lock_timeout = '10s'` | 10.13 s, 10.13 s, 10.13 s (three runs) | `date` before and after the UPDATE |
| Server log after the restart | `recovering prepared transaction 870 from shared memory` (and 869) | `docker compose ... logs db` (not in the text) |
| `XaDemo` output, `w-17 is now 2500`, then 1000 | Same output as in the text, two runs | `./gradlew :sql:demo -Pmain=sfz.txn.l07.demo.XaDemoKt` |
| `echo dHhmLTc= | base64 -d` | `txf-7` | shell |

The check project `txn07check` (its own volume) was removed with `down -v` after the runs, so the default
`sfz-postgres` volume was not touched. The text adds `-p txn07check` nowhere; the learner runs the commands as written.

Facts from sources read in this session:

| Fact in the text | Source |
|---|---|
| `max_prepared_transactions` is 0 by default, 0 disables the feature, it changes only at server start | PostgreSQL 18 docs, runtime-config-resource |
| `PREPARE TRANSACTION` is not for applications; the gid is a string under 200 bytes, unique among prepared transactions; a failed PREPARE becomes a ROLLBACK; after PREPARE the transaction belongs to no session and its effects are not visible; it keeps its locks; a long prepared transaction interferes with VACUUM and in extreme cases forces a shutdown for wraparound | PostgreSQL 18 docs, sql-prepare-transaction |
| To finish a prepared transaction you must be the user that prepared it, or a superuser | PostgreSQL 18 docs, sql-commit-prepared |
| `pg_blocking_pids` shows a prepared transaction that holds a conflicting lock as process 0 | PostgreSQL 18 docs, functions-info |
| pgJDBC sends PREPARE TRANSACTION and COMMIT PREPARED; the gid is `formatId_base64(gtrid)_base64(bqual)`; `recover` reads `pg_prepared_xacts` of the current database; one-phase commit has its own path | pgJDBC 42.7.13 sources jar in the Gradle cache (`RecoveredXid.xidToString`, `PGXAConnection` lines 362, 428, 527, 635); the lab uses 42.7.14 |
| `dHhmLTc=` is `txf-7`, `d2FsbGV0cw==` is `wallets`, `cGF5b3V0cw==` is `payouts` | `python3 -c "import base64; ..."` on the test Mac |
| Narayana in Quarkus: default object store is the file system, folder `ObjectStore`; the log can go to a database through JDBC | Quarkus guide "Using transactions in Quarkus" |
| Percolator: primary lock, the commit point is the write that replaces it, a reader rolls forward or back by the primary, lazy cleanup can delay a commit by tens of seconds, snapshot isolation allows write skew | Peng and Dabek, OSDI 2010, sections 2.1 and 2.2 (`pdftotext` of the PDF) |
| Lab facts (crash points, SQLSTATE 23505 and 23514, 55P03 with `lock_timeout = '300ms'`, the recovery reports) | `TwoPhaseCommitTest.kt` asserts them, and the 10 tests passed with the reference answer on the test Mac |

## To measure

None. Each "To measure" item of the first draft was run after Docker answered, and each old value matched except the
pid (85 to 84). One count is from the test code, not from a run: lab steps 3 and 4 say that 4 more tests pass after
`run` and 4 more after `recover`. That follows from which tests call `recover` and `in_doubt.sql`; the stub was not
edited to check it.

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| A round trip between data centres at two ends of a continent is about 70 ms, so 2PC spends 140 ms in place of 70 | No source and no run. The text keeps "two round trips in place of one" |
| X/Open XA was written in 1991 by a group of computer makers | No source read in this session; the year does not help the learner act |
| Kafka KIP-939 is accepted and not in a release "in November 2026" | A dated status that the test Mac cannot check; Kafka is out of the list of systems with no XA |
| The VACUUM output `3 are dead but not yet removable`, `removable cutoff: 767` | Not measured in this session; the docs warning stays (part 4 and quiz 3) |
| The `pg_locks` table of the old box (xid 767, 768, 769) and the server log line `recovering prepared transaction 767` | Not measured; the box keeps `pg_blocking_pids` and the restart |
| A reader of both servers sees the debit without the credit between the two COMMIT PREPAREDs | Cut for length; the lab test `a crash between the two commits shows half a transfer` still shows it |
| Three-phase commit (old aside) | Moved to Go deeper, in two sentences |
| Spanner, CockroachDB and TiDB/TiKV use consensus or Percolator | No source read; Go deeper keeps Gray and Lamport only |
| SSI cannot work across products with XA | A tangent; cut |
| The "last resource" optimization | A tangent; cut |
| Basics: what a database, a row, a transaction, a lock, Docker and psql are | The reader is an experienced backend engineer |
| Percolator delays of tens of seconds are "far too slow for buying a coffee" | Opinion cut; the paper fact stays |

## Spoken lines of the old video that the new text no longer supports

Video `two-phase-commit` (`videos/captions/TwoPhaseCommit.vtt`, `videos/scripts/two-phase-commit.md`):

1. "Between data centres at the two ends of a continent, a round trip takes about 70 milliseconds." No source; removed.
2. "So each payment spends about 140 on the network, instead of 70." Same.
3. "This time payouts finds a payout entry for txf-1 already there" The lesson and the lab use `txf-dup` for the no vote.
4. "For a moment, someone reading both servers sees the debit without the credit." Not in the new text (true, and the lab test shows it).
5. "the coordinator would keep resending, for minutes or days" The text says that the coordinator sends again; "minutes or days" has no source.
6. "The app keeps its records in a database, a program that stores rows of data, a bit like a spreadsheet." Not wrong; the text no longer explains basics.

No spoken line names a key or a date, and no line is wrong about the protocol.

## Checks

- `python3 site/validate.py content/lessons/txn-07.json`: 0 errors, 1 warning (the info line of lessoncheck).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-07 <scratch>`: 0 problems.

## Not tested

- The counts of lab steps 3 and 4 (4 more, then 4 more) with a half-done stub.
- The page in the site build (not run, as the task says).
