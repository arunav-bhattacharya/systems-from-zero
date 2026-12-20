# sql-09 JSONB, upserts and MERGE (format 2)

Generator: `brief/gen/sql09.py`. Record: `content/lessons/sql-09.json`. Old record: format 1, 5 sections, an opening,
a closing, an aside, a stepper, flashcards, about 8,000 words.

## What changed

- 6 parts, 2,055 words of prose (325, 358, 331, 348, 351, 342). Each part starts with the action or the answer and
  ends with one "Next action:" line.
- The old section 2 (check, then insert) stays at index 2, with the subject of the video `upsert-race`.
- The old MERGE section is two parts: MERGE and its three classes (index 4), and MERGE in a race against
  ON CONFLICT (index 5, new box with two sessions).
- New keys: `format`, `before` (found-03, sql-01), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper.
- `compare` is now a table of the three statements (each line from a box of the lesson). The old Oracle-and-PostgreSQL
  compare is gone: no Oracle run and no source read now.
- The worked example is now psql (a batch with repeats, `DISTINCT ON`), with the measured output. The old Kotlin
  `unnest` code was not run, so it went out; the commit order (database, then queue) stays as reasoning.
- No lab code, test or solution changed. Minutes: 75, an estimate: prose 2,055 words (16), try boxes (28), lab (15),
  quiz (5), drill (4), video (about 5).

## Analogy

The coffee counter of found-03 (the same picture for the same idea: a customer who orders again is a retry). New in
this lesson: a rail with one hook for each order number is the unique index. Chosen because it is the course picture
for retries, and a duplicate message is a retry. It breaks on speed: one rail serves one barista; PostgreSQL lets
different uids go through together.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 0 jsonb | The last arrow decides the type, and ->> gives text | Anatomy | Q2: one expression and its three parts. Q1 no (two numbers only) |
| 1 GIN | With a GIN index, the same question reads 17 pages, not 23,818 | Chart (bars) | Q1: three page counts to compare |
| 2 Check, then insert | Both checks find 0, and the unique index stops the second insert | Sequence | Q4: two workers and the table in turns; the order (both checks before both inserts) is the bug. Q3 no: the text follows one race |
| 3 DO UPDATE guard | The guard lets payment 20 move forward only | Flow | Q5: one row changes state through three messages |
| 4 MERGE | MERGE puts each row in a class, and January is in the third class too | Anatomy | Q2: one MERGE join (target and source rows) and its parts, the three classes |
| 5 MERGE race | Two MERGEs of a new key collide, and ON CONFLICT waits, then updates | Compare | Q3: the same race in two versions; the end card is different. Before Q4 in the order |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs sql-09`: 0 problems; light and dark looked at.

## Measured (test Mac: Apple M2 Max, PostgreSQL 18.7 in Docker, project `sql-09`, port 55709)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-09/run/`. The database was new (`down -v`, `up`)
before the boxes, which ran in the order of the lesson. Two-session boxes ran as two psql processes with `pg_sleep`
between the statements (same statements, A commits after 3 s, B starts at 0.5 to 1.5 s).

| Fact | Result |
|---|---|
| Box 0: types jsonb/text, counts 14 and 8, containment 3, 15, 18, json vs jsonb output, the cut-off error | as in the text |
| Box 1 (three runs): seq scan 23,818 pages, 35.4 to 41.1 ms; GIN 17 pages (3 index, 14 heap), 0.142 to 0.159 ms; `->>` 23,818 pages, 28.5 to 29.5 ms; index 8856 kB, table 186 MB | as in the text |
| Velocity rule: 50,188 rows, 21,036 heap blocks; bitmap 46.5 to 49.0 ms; with `enable_bitmapscan = off` seq scan 61.7 to 65.6 ms (three runs each) | CHANGED: the old lesson said the index path was slower than the seq scan. On this run it was faster, with a small gain |
| Index build | 0.51 to 0.53 s (three runs, earlier writer's `t2.out` on the same Mac) |
| Box 2: counts 0 and 0; B waits, 1.505 s, then 23505; part 2: A gets id 40, B waits 1.499 s, `INSERT 0 0` | as in the text |
| Box 3: 20 pending to succeeded; 0 rows; 20 succeeded to pending; new id 45; the "second time" error | as in the text |
| Box 4: UPDATE 1 6120 to 8620, DELETE 2, INSERT 3 275; second MERGE deletes the two January rows | as in the text |
| Box 5: MERGE race: B fails after 1.510 s with 23505 on `merchant_month_totals_pkey`; upsert race: B `INSERT 0 1` after 1.505 s, 00000, one row 275 | new box |
| Worked: batch error; DISTINCT ON result 20 pending to succeeded, new id 53 | as in the text |
| Quiz 1: text `>= '70'` gives 6, cast gives 4, jsonb form gives 4 | as in the text |
| Deeper: xmax trick `f`, `t`; JSON_TABLE five rows; `@?` 8; jsonb_path_ops 4568 kB | as in the text |
| Lab: `solutionTest` 8 tests, 0 failures; `test` (stubs) 8 tests, 7 failed | lab step 1 |

Facts from sources read now: "even under high concurrency" (PostgreSQL 18 docs, INSERT); MERGE notes point to
`INSERT ... ON CONFLICT` "which offers the ability to run an UPDATE if a concurrent INSERT occurs" (PostgreSQL 18
docs, MERGE); RETURNING old/new in 18 (release notes 18); NOT MATCHED BY SOURCE, MERGE RETURNING with
`merge_action()`, JSON_TABLE in 17 (release notes 17).

## Dropped (no run and no source)

- PostgreSQL 19 `ON CONFLICT DO SELECT`.
- Oracle: no ON CONFLICT, ORA-00001, Oracle 23ai RETURNING old/new.
- Expression unique index as a conflict target (`lower(email)`): not run.
- "MERGE exists since version 15" (not needed).

## Video `upsert-race` (videos/captions/UpsertRace.vtt)

No spoken line is wrong. The numbers it gives (payment 40, SQLSTATE 23505) match the runs. "A worker that stores 500
messages in one transaction loses all 500" is reasoning, and the text says it too.

## Not tested

The boxes typed by hand in two terminals (run as scripted psql sessions with sleeps). The Kotlin lines of part 2 and
of the worked example (illustrations, not lab code).
