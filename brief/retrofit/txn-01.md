# txn-01 What a transaction promises: ACID and isolation levels (format 2)

Generator: `brief/gen/txn01.py`. Record: `content/lessons/txn-01.json`. No stage (not written, as the task says).
Old record (format 1): 5 sections, opening, closing, aside, flashcards, one stepper, no figure in the other parts.

## What changed

- 6 parts, 1,857 words of prose (301, 317, 296, 312, 293, 338). The old section 5 had two concepts (Serializable with
  its retry, and the lost answer to COMMIT), so it is two parts now. The video `write-skew` keeps index 3, with the same
  subject. Ids and the title are the same.
- One running example: Ivy, customer 9, accounts 109 and 209 at 5000 cents, the data of the lab.
- New keys: `format`, `before` (store-06, sql-09), `analogy`, `in_your_world`, `mistake`, one figure or `no_figure` per
  part. The `compare` is now a table of level names (Hermitage). Removed: opening, closing, aside, flashcards, stepper.
- Analogy: the two cashiers Anna and Ben of JVM Workbench (rule 7): each cashier has a till (an own row), the shop rule
  covers both tills (Ivy's total), one pen for each till means no wait, one pen for both tills is the lock of the
  customer's rows. The same cashiers, tally and pen are the picture of txn-02 (lost update), so one picture for the
  locks of the track. The old video uses flatmates and two cakes; that is a different picture (see the video list).
- The worked example is a trace that sorts the failures by SQLSTATE (each code measured), in place of the old Kotlin
  `charge` code, which was never run.
- No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,857 words at 130 a minute (14.3), try boxes (23), lab 5 steps (15), quiz 5, drill 4,
  video 4.7. Total 66, rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Transaction | The same crash loses 20.00 in autocommit and nothing in a transaction | Compare | Q3: the same transfer with the same crash in two versions; the path stops at another place. Q1 no (two numbers), Q2 no |
| 2 ACID | (none) | no_figure | Four letters with the same three properties: a table (step 1 of the method). The box shows the one relation |
| 3 Isolation levels | Read Committed reads at each statement, and Repeatable Read keeps its first snapshot | Compare | Q3: the same two reads of A around one commit of B, at two levels |
| 4 Write skew (video) | Each withdrawal saw 10000 and changed its own row, so Ivy's total fell to minus 6000 | Sequence | Q4: two withdrawals and the accounts talk in turns; the order (both read, then both write) is the bug. Q3 no: one version |
| 5 Serializable | At Serializable, B's COMMIT fails with 40001, and B's retry reads 2000 and refuses | Sequence | Q4: A, PostgreSQL, B in turns; the order (A commits, B aborts, B again) matters |
| 6 Idempotency key | With one key on each attempt, a lost answer gives one charge, not two | Compare | Q3: the same retry with a new key and with the same key |

No isometric scene: question 6 is never the first "yes". `figshot.cjs txn-01`: 0 problems; light and dark pictures
looked at, wide and phone.

## Measured facts (test Mac: `sysctl -n machdep.cpu.brand_string` = Apple M2 Max)

PostgreSQL 18.6 in Docker (`docker compose -p txn-01 -f env/postgres.yml -f <scratch>/port.yml`, port 55401, removed
with `down -v`), pgJDBC 42.7.14, JDK 25. Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-01/run/`.

| Fact in the text | Result | Command |
|---|---|---|
| Autocommit debit then `\q`: 109 3000, 209 5000 | as in the text | box 1, block 1 |
| `BEGIN`, debit, `\q`: 109 and 209 5000 | as in the text | box 1, block 2 |
| CHECK error, `current transaction is aborted`, COMMIT prints ROLLBACK | as in the text | box 1, block 3 |
| `read committed`, `synchronous_commit` on, `wal_writer_delay` 200ms | as in the text | SHOW |
| Payment 5: 48000, 18000 refunded; 58000 accepted; refund 0 refused, id 8 | as in the text | box 2 |
| RC: 5000 then 4000; RR: 4000, 4000, UPDATE 40001; 3000 after rollback | as in the text | box 3 |
| Write skew at RR: -3000, -3000, no error; same at RC | as in the text | box 4 and an RC run |
| FOR UPDATE on customer 9: B waits, then reads total 2000 | as in the text | scratch run |
| RR plus FOR UPDATE: the waiting session gets 40001 (lab hint 2) | 40001 | scratch run |
| Serializable: B's COMMIT 40001, `Canceled on identification as a pivot`; retry reads 2000 | as in the text | box 5 |
| No key: ids 38, 39; key: 40, then `INSERT 0 0`; count 3 | as in the text | box 6 |
| SQLSTATE 23514 (CHECK), 23505 (duplicate `payment_uid`) | as in the text | scratch run |
| pgJDBC on a cut connection before `commit()`: 08006 `An I/O error occurred while sending to the backend` | 08006 | `Drop.java` through a TCP proxy that closed the sockets (a `pg_terminate_backend` gave 57P01, not used) |
| 40P01 for a deadlock | 40P01 | measured in the txn-02 runs, same Mac |
| Lab: solution 10 tests, 0 failures | BUILD SUCCESSFUL | `./gradlew :sql:solutionTest --tests 'sfz.txn.l01.*'` |
| Lab: stubs, 7 of 10 fail (2 withdraw, 5 serializable) | as in lab step 1 | `./gradlew :sql:test --tests 'sfz.txn.l01.*'` |

Timings: none in the text, so no timing run.

## Facts with a source and no run

| Fact | Source (read for this lesson) |
|---|---|
| With asynchronous commit, a crash loses the last transactions; window up to 3 x `wal_writer_delay`; loss, not corruption | PostgreSQL 18, wal-async-commit |
| Table of standard levels; PostgreSQL RR has no phantoms; RC default; retry after 40001 at RR and Serializable | PostgreSQL 18, transaction-iso |
| RC re-checks the WHERE on the new row version (Go deeper) | PostgreSQL 18, transaction-iso |
| Retry the complete transaction; 23505 needs more care | PostgreSQL 18, mvcc-serialization-failure-handling |
| Oracle serializable = snapshot isolation; MySQL repeatable read lets P4 and G2-item through; SQL Server, PostgreSQL, MySQL serializable stop all | Hermitage README summary table |

## Removed claims (no run, no source read now)

Härder and Reuter coined ACID in 1983; the SSD firmware bug at 32,768 hours; Jepsen MariaDB Galera 12.1.2 losing
commits; ParticleDB "Full ACID" at snapshot isolation; Jepsen MySQL 8.0.34, 198 lost updates in 446 transactions;
Jepsen RDS MySQL (2023) and RDS PostgreSQL Multi-AZ (2025); DynamoDB `TransactWriteItems` token of 10 minutes;
CockroachDB 40003 and its own retry of 40001; `SERIALIZABLE, READ ONLY, DEFERRABLE`; multi-put stores;
`idle_in_transaction_session_timeout`; the aside "5 ms each gives at most 200 a second"; "a million transfers a day
will land in the gap"; the exponential pause 100, 200, 400 ms of the old worked example (code not run); "SSI often
reports the clash at commit" (now: in the box it came at COMMIT). Basics (what a database, a table, SQL are) are cut.

## Spoken lines of the old video that the new text no longer supports

Video `write-skew` (`web/video/write-skew.vtt`, section 3). No line gives a wrong number or a key or a date.

1. "Picture two flatmates and a fridge with two cakes." and the cake lines that follow: a different picture from the
   lesson analogy (the cashiers Anna and Ben). Not wrong; rule 7 asks for one picture.
2. "A sign on the fridge that says serializable doesn't keep a cake in it." Same picture.
3. "Two refunds of one payment ... at Repeatable Read. Can they refund too much? ... Yes." Not run; the text names the
   refund case as an example of the gap, without a run.

## Checks

- `python3 site/validate.py content/lessons/txn-01.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-01 <scratch>`: 0 problems.
- Lab solution tests: 10 of 10 pass.

## Not tested

- The page in the site build (not run, as the task says).
- The text runs the boxes with `docker compose -f env/postgres.yml`; I ran them with `-p txn-01` and port 55401 (rule
  of the task), with the same SQL. The `\q` of box 1 ran as a closed psql process.
- The case "commit record on disk, then the answer lost" itself: the JDBC run cut the connection before the commit.
  The text says only that the same code comes in both cases.
