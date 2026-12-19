# txn-02 Lost updates: row locks, SKIP LOCKED and job queues (format 2)

Generator: `brief/gen/txn02.py`. Record: `content/lessons/txn-02.json`. No stage (not written, as the task says).
Old record (format 1): 5 sections, opening, closing, flashcards, two sims and one stepper, an Oracle and PostgreSQL compare.

## What changed

- 5 parts, 1,772 words of prose (319, 378, 328, 382, 365), in the old order and with the old headings. The video
  `lost-update` keeps index 0, with the same subject. Ids and the title are the same.
- One running example: account 109 at 5000, a payment of 1000 and a fee (1000, or 300 in the compare-and-set and
  MySQL boxes); then the table `jobs` of the course data; then two transfers between 109 and 209.
- New keys: `format`, `before` (txn-01, two ideas), `analogy`, `in_your_world`, `mistake`, one figure per part. The
  `compare` is a table of the four fixes with the measured result of each. Removed: opening, closing, flashcards, the
  two sims and the stepper (each part now has a figure from the method).
- Analogy: the cashiers Anna and Ben with one paper tally and one pen, from JVM Workbench (rule 7). The tally is row
  109, the pen is the row lock, the number in the head is the value that Kotlin computed. The pen puts the writes in
  order and does not compute again: the exact mechanism of the part. Same picture as txn-01.
- Part 4 has a new measured result: three workers, five jobs of 1 second each, by claim (see Measured). It replaces the
  unmeasured "thirty jobs, 60 s or 20 s" of the old quiz.
- The worked example is a choice of fix for four writes, in place of the old Kotlin receipt worker and reaper (code
  never run). The drill answer is read from the two solution files by `sql()`.
- No lab code, test or solution changed.
- Minutes: 70, an estimate: 1,772 words at 130 a minute (13.6), try boxes (26), lab 5 steps (15), quiz 5, drill 5,
  video 5.2. Total 69.8, rounded to 70.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Lost update (video) | The fee waited for the lock, then wrote the 4000 that it computed before the wait | Sequence | Q4: payment, row 109 and fee talk in turns; the order (both read, write, wait, commit) is the bug. Q1 to Q3 no |
| 2 Three fixes | After the same wait, the subtraction in SQL keeps both charges | Compare | Q3: the fee's UPDATE in two versions (a value from code, or `balance - 1000`) after the same wait; the last card differs |
| 3 RR vs MySQL | Same level name, same script: PostgreSQL refuses the second write, MySQL keeps it | Compare | Q3: the same script in two databases; the path ends in an error or in a lost payment |
| 4 Job queue | With SKIP LOCKED, three workers finish five jobs in 2.0 seconds, not 5.0 | Chart (bars) | Q1: three measured times to compare (no lock, FOR UPDATE, SKIP LOCKED). Q6 (workers and a table have a place) comes later |
| 5 Deadlock | Each transfer holds one row and wants the other, until PostgreSQL aborts one after 1 second | Sequence | Q4: two transfers and the accounts in turns; the order of the lock requests makes the ring |

No isometric scene: question 6 is never the first "yes" (the job queue has a place, but three numbers come first).
`figshot.cjs txn-02`: 0 problems; light and dark, wide and phone looked at. One fix after the look: the PostgreSQL panel
of figure 3 said "fee writes 4700", which the run did not do; it says "fee tries to write 4700" now.

## Measured facts (test Mac: Apple M2 Max)

PostgreSQL 18.6 (`-p txn-02`, port 55402) and MySQL 8.4.13 (`-p txn-02my`, port 55452, an override file with
`ports: !override`), both removed with `down -v`. Raw output:
`/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-01/run/` (q0, q1fk, q3, qtime, q3forupdate, q4, q4b, mysql).

| Fact in the text | Result | Command |
|---|---|---|
| Lost update at RC: B waits, `UPDATE 1`, final 4000 | as in the text | box 1 |
| `balance_minor - 1000`: B waits, final 3000 | 3000 | scratch run (figure 2) |
| FOR UPDATE on read: B's read waits, returns 4000; final 3000 | as in the text | box 2, block 2 |
| Compare-and-set: B `UPDATE 0`, reads 4000, `UPDATE 1`, final 3700 | as in the text | box 2, block 1 |
| `FOR UPDATE` on card 5 blocks an INSERT of a payment for card 5; `FOR NO KEY UPDATE` does not | as in the text | scratch run |
| PostgreSQL RR: B's UPDATE `could not serialize access due to concurrent update`, 40001; A reads 4000 | as in the text | box 3, PostgreSQL block |
| MySQL 8.4.13, default `REPEATABLE-READ`: B waits, then `Query OK, 1 row affected`; both commit; 4700 | as in the text | box 3, MySQL block |
| Jobs: five queued and due, oldest job 2; claims give 2, 3, 5 at once; no `Lock` wait (idle sessions show `Client`) | as in the text | box 4 |
| NOWAIT: `could not obtain lock on row in relation "jobs"`, 55P03; after rollbacks A's new claim is job 3 | as in the text | box 4 |
| FOR UPDATE claim: second worker waits for job 2, then gets job 3 | 3 runs of 3 | scratch run |
| Three workers, five jobs of 1 s, workers hold the transaction: no lock 6.03 to 6.07 s, job 2 claimed 3 times, 10 claims; FOR UPDATE 5.04 to 5.05 s; SKIP LOCKED 2.01 to 2.02 s | 6 runs of each | `qtime.py` (psql sessions, `pg_sleep(1)`) |
| With FOR UPDATE, one worker got no row while jobs waited | 4 of 6 runs | same |
| `deadlock_timeout` 1s; deadlock error after 1.001, 1.003, 1.006 s; A (first to wait) aborted each time; 40P01; B's transfer only: 8000 and 2000 | 3 runs | box 5, block 1 |
| Ordered locks: B waits, both apply, 7000 and 3000 | as in the text | box 5, block 2 |
| `lock_timeout = '2s'`: 55P03 after 2.003 s | as in the text | scratch run |
| `pg_try_advisory_xact_lock(1, 20260612)`: t in A, f in B, t after A's COMMIT | as in the text | scratch run |
| Lab: solution 10 tests, 0 failures | BUILD SUCCESSFUL | `./gradlew :sql:solutionTest --tests 'sfz.txn.l02.*'` |
| Lab: stubs, 6 of 10 fail (4 claim, 2 transfer) | as in lab step 1 | `./gradlew :sql:test --tests 'sfz.txn.l02.*'` |

Times change with the load of the computer; other writers used Docker at the same time. The text gives ranges.

## Facts with a source and no run

| Fact | Source (read for this lesson) |
|---|---|
| PostgreSQL keeps no list of locked rows in memory, no limit on locked rows, a lock can cause a disk write | PostgreSQL 18, explicit-locking |
| Which transaction a deadlock aborts is not predictable; lock in a consistent order | PostgreSQL 18, explicit-locking |
| Advisory locks: transaction level ends with the transaction; session level stays after ROLLBACK (Go deeper) | PostgreSQL 18, explicit-locking |
| FOR KEY SHARE of the foreign key check conflicts only with FOR UPDATE (part 2, Go deeper) | PostgreSQL 18, explicit-locking (the run shows the effect) |
| SKIP LOCKED gives an inconsistent view, for queue-like tables; LIMIT stops locking when it has its rows | PostgreSQL 18, sql-select |
| MySQL repeatable read lets the lost update through | Hermitage README summary table (and the MySQL run) |

## Removed claims (no run, no source read now)

Oracle 26ai `FETCH FIRST ... FOR UPDATE SKIP LOCKED`, `WAIT 2`, one exclusive row lock mode, ORA-00060 rolls back the
statement; Oracle ORA-08177 and SQL Server SNAPSHOT as first-updater-wins; MongoDB `$inc` and Redis `INCRBY`; Jepsen
MySQL 8.0.34, 198 lost updates in 446 transactions; the row lock "in the header of the row on the 8 KB page" (now the
docs sentence on no list in memory); MultiXacts; the lock split of PostgreSQL 9.3; JPA `@Version` and `OptimisticLockException`; LISTEN and NOTIFY; job tables churn and need archiving; the partial
index `jobs_ready_idx` "keeps the search short" (the index exists, the speed was not measured); the old receipt worker
and reaper code; "the fraud team reviews payment 31 twice"; MySQL time "1.41 sec".

## Spoken lines of the old video that the new text no longer supports

Video `lost-update` (`web/video/lost-update.vtt`, section 0). No line gives a wrong number, a key or a date.

1. "Two flatmates share a grocery card, and its balance is on the whiteboard on the fridge" and the marker lines that
   follow: a different picture from the lesson analogy (the cashiers Anna and Ben with one tally and one pen; the pen
   is the marker). Not wrong; rule 7 asks for one picture.
2. "A post has 41 likes ... What does the post show? ... One like is lost ... it shows 43." Not run; the text names
   the like counter as a case, with no numbers.

## Checks

- `python3 site/validate.py content/lessons/txn-02.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-02 <scratch>`: 0 problems.
- Lab solution tests: 10 of 10 pass.

## Not tested

- The page in the site build (not run, as the task says).
- `docker compose -f env/mysql.yml up -d --wait` and `exec db mysql course` as written: I ran the same image and the
  same SQL with `-p txn-02my` and port 55452, because other writers share the computer. The interactive mysql client
  prints a time after `Query OK`; my batch run (`mysql -n -t -vv`) printed none, so the text shows no time.
- Why one worker with the FOR UPDATE claim sometimes got no row: measured, not explained in the text.
