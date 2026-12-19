# txn-05 Concurrency control: locks, deadlocks and SSI (format 2)

Generator: `brief/gen/txn05.py`. Record: `content/lessons/txn-05.json`. Old record (format 1): book voice, opening and
closing, 5 sections, a sim, a 6-frame stepper, an aside, flashcards.

## What changed

- 5 parts, 1,876 words of prose (357, 355, 377, 430, 357). Each part starts with the answer and ends with one "Next action:".
- Same 5 subjects in the same order. Part 4 (index 3) keeps the subject of the video `ssi`: SSI and the cards of `acct-17`.
- Running example: the coffee-shop payments app, `accounts` (café 1, Ivy 2) and `cards` of `acct-17`.
- New keys: `format`, `before` (txn-02, txn-03, txn-04), `analogy`, `in_your_world`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the sim of part 3, the stepper of part 4, the aside.
- Part 5 now has its own measure (pgbench on the test Mac) and a try box for it.
- Analogy: the two cashiers of JVM Workbench with one pen on each tally (rule 7: a pen is a lock there, and the
  same picture is kept for the same idea). Deadlock: each holds one pen and waits for the other. SSI: initials on a slip,
  no pen to read. It replaces the old rare-book desk (locks) and the archive clerk (video).
- Drill answer is read from the solution file (`solution_part`), no longer typed by hand.
- No lab code, test or solution changed.
- Minutes: 70, an estimate: 1,876 words at 130 a minute (14.4), try boxes (24), lab 5 steps (15), quiz 5, drill 5,
  video `ssi` 5.2. Rounded to 70.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Locks and the row lock | The row lock is the id of the locker, written in the row | Anatomy | Q2: one piece of data (the row version) and its parts (`xmax`, data). Q1 no numbers to compare |
| 2 Strict 2PL, migration queue | The SELECT waits for the ALTER, and the ALTER waits for the open read | Anatomy | Q2: one piece of data (the lock queue of `accounts` in `pg_locks`) and its parts, with `blocked_by` arrows. Comes before Q4 |
| 3 Deadlock | A waits for B, B waits for A, and after 1 second B gets 40P01 | Sequence | Q4: two transfers and PostgreSQL in turns; the order (lock, lock, wait, wait, 40P01) is the point. Q1 to Q3 no |
| 4 SSI | Nobody waits, and the second COMMIT fails with 40001 | Sequence | Q4: two withdrawals and PostgreSQL in turns; order decides who fails. Q3 no: the text explains one mechanism, the REPEATABLE READ version is only in the try box and the compare block |
| 5 Cost | SSI kept 97% of the throughput, and two-phase locking kept 48% | Chart (bars) | Q1: three numbers to compare (435, 422, 208), from the paper |

No isometric scene: Q6 is never the first "yes". `figshot.cjs txn-05`: 0 problems; wide and phone, light and dark looked at.

## Measured facts

Test Mac: Apple M2 Max, Docker 29.5.3, PostgreSQL 18.6 (`postgres:18`). Project `-p txn-05` on port 55405, `down -v` after.
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-txn-05/run/`.

| Fact | Result | Command |
|---|---|---|
| Lab: solution passes | 14 tests, 0 failures, BUILD SUCCESSFUL in 37 s | `./gradlew :internals:solutionTest --tests 'sfz.txn.l05.*'` |
| Lab: stubs fail (lab step 1) | 14 tests completed, 14 failed | `./gradlew :internals:test --tests 'sfz.txn.l05.*'` |
| Box 1: `xmax` 884, ShareLock on 884 `f`, tuple lock (0,1), blocked_by {450}, `UPDATE 1` after commit | as in the text (old lesson: 858, 128, 142) | box 1 |
| Box 2: queue 513/520/535, SELECT blocked by 520, `ivy` | as in the text (old: 176/166/173) | box 2 |
| Box 2: lock timeout error | 2002, 2001, 2002 ms (three runs) | `\timing` |
| Box 3: deadlock, terminal 2 loses, balances 98800 / 21200 | as in the text; error 1001.8, 1001.4, 1003.3 ms after the UPDATE | box 3 |
| `deadlock_timeout` | `1s` | `SHOW` |
| Box 4: no UPDATE waits (0.8 ms), SIREAD rows, 40001 pivot at COMMIT, -2500/7500 | as in the text | box 4 |
| Box 4 with REPEATABLE READ: both commit, -2500 / -2500 | as in the text | box 4 |
| Quiz 5: RR second writer waits, then `could not serialize access due to concurrent update` | waited 1.9 s | two psql sessions |
| pgbench `-N`, RR | 11,260; 12,263; 12,531; 12,866 tps, 0 retried | box 5 |
| pgbench `-N`, SERIALIZABLE | 12,587; 12,627; 12,601; 13,064 tps, 0 to 3 retried | box 5 |
| pgbench hot, RR | 5,176 to 6,196 tps (6 runs), 39.8 to 40.6% retried | box 5 |
| pgbench hot, SERIALIZABLE | 10 runs: 1,278; 1,287; 5,544; 5,027; 4,944; 4,181; 5,553; 2,597; 3,160; 1,408 tps. Slowest three: 31 to 36% failed after 10 tries | box 5 |

The hot SERIALIZABLE result is not stable. The plan of `pgbench_branches` was a Seq Scan on fresh tables and a Bitmap or
Index Scan later (EXPLAIN). The runs do not prove that the plan is the cause, so the text says only that the plan changed,
and gives the docs sentence on sequential scans and relation-level SIREAD locks.

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| ACCESS SHARE conflicts only with ACCESS EXCLUSIVE; DROP, TRUNCATE, many ALTER TABLE forms take ACCESS EXCLUSIVE; locks held to end of transaction; no memory of locked rows, so no limit; deadlock victim hard to predict; consistent lock order | PostgreSQL 18 docs, explicit-locking |
| `deadlock_timeout`: wait before the check, the check is relatively expensive, default 1s | PostgreSQL 18 docs, runtime-config-locks |
| SIREAD locks never block and cannot cause a deadlock; sequential scan takes a relation-level predicate lock and raises failures; READ ONLY DEFERRABLE | PostgreSQL 18 docs, transaction-iso |
| InnoDB SERIALIZABLE turns plain SELECT into `SELECT ... FOR SHARE` with autocommit off | MySQL 8.4 docs, innodb-transaction-isolation-levels |
| SSI in 9.1; RUBiS 435 / 422 / 208 req/s, failures 0.004 / 0.03 / 0.76%; 6 GB, 85% read-only; less than 7%; T1 -> T2 -> T3 with T3 first to commit | Ports and Grittner, arXiv 1208.4179 (pdftotext), sections 3.3.1, 8.3, figure 6 |
| Jepsen PostgreSQL 12.3: single node, no faults, six G2-item in a two-minute run, freshly inserted row, three transactions, code since 2011, fix in the minor release of August 2020 | jepsen.io/analyses/postgresql-12.3 |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| SQLite has one writer at a time | No source read; not needed |
| "300 transfers a second", "2 ms" first writer | No run |
| Month-end report would lock 2 million rows | No run, no source |
| In SSI, failures come also at a read or a write (old aside) | No run; the text keeps the docs rule "retry the full transaction" |
| SSI in-memory CPU cost about 5% | Paper section read, but cut for length |
| Jepsen RR found about 140 cycles a minute | The report gives it for one example history; cut for length |
| Lock manager README soft and hard edges; wait-die and wound-wait; OCC; Hermitage; Calvin | Not read in this session; Go deeper keeps sourced items only |
| "Within a second of each other, either may lose" | Not run |

## Spoken lines of the old video that the new text no longer supports

Video `ssi` (`web/video/ssi.vtt`):

1. "A month-end report would lock 2 million rows, and every transfer would queue behind it." No run, no source.
2. "Picture an office archive with a clerk." (and the slip and arrow lines after it) Not wrong; the lesson now uses the
   cashiers with pens and initials on a slip.
3. "Its new snapshot sees card 1 at -25.00, the total is 50.00, and the withdrawal is refused." The retry was not run.

No line names a key or a date, and no line is wrong about SSI.

## Checks

- `python3 site/validate.py content/lessons/txn-05.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-05 <scratch>`: 0 problems.

## Not tested

- The counts inside lab steps 3 and 4 (which tests pass after `acquire`/`release`) with a half-done stub.
- The MySQL left side of the compare block (from the docs).
- The page in the site build.
