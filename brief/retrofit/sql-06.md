# sql-06 Window functions: ranking, LAG and running totals (format 2)

Generator: `brief/gen/sql06.py`. Record: `content/lessons/sql-06.json`. Old record: format 1, 5 sections, book voice,
opening and closing, a stepper, an aside, flashcards, an Oracle QUALIFY compare.

## What changed

- 5 parts, 1,493 words of prose (280, 302, 301, 315, 295), each with the action or answer first and one "Next action:".
- Running example kept: Farid Haddad's double charge (payments 17 and 18, card 8, account 106) and its refund.
- Part 1 (index 0) keeps the subject of the video `window-functions`: a window keeps each row.
- Analogy: the teacher with exam papers is gone. New picture: the bank statement with a balance column (window with
  ORDER BY) against the monthly summary page (GROUP BY). Reason: nearest daily scene, the things do what the system
  does, and the video `window-functions` already opens in a bank app.
- The Oracle QUALIFY compare and its Oracle 26ai claim are removed (no source read in this session). The text keeps
  "PostgreSQL 18 has no QUALIFY", measured (syntax error).
- The Kotlin loop in the running-total part is removed (the text says the same in one sentence).
- Worked example: kept (window form of "above the merchant average", 12 rows, same as sql-05).
- Lab: same files, same 6 tests. No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,493 words (11.5), try boxes (20), lab (15), quiz 5, drill 5, video 5. Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Window keeps rows | GROUP BY folds the rows of a merchant into one; a window keeps each row | Compare | Q3: the same total in two versions; the drawing shows 3 arrows into 1 card against 3 into 3. Q1/Q2 no |
| 2 Ranking and ties | none | no_figure | Three columns of numbers for 5 rows is a table; the text gives it as a Markdown table (step 1 of choose-a-figure) |
| 3 LAG | With the card in the partition, only payment 18 has a row before it | Compare | Q3: the same window with two partitions; the drawing shows where the lag arrow of payment 19 goes |
| 4 Running total | The running balance drops to 12002 at the double charge, and the refund puts it back | Chart (bars) | Q1: five balances to compare |
| 5 Filter one level up | Window functions run after WHERE, so the filter on them goes one level up | Flow | Q5: one query moves through stages in a fixed order. Q4 no: no parties talk |

No isometric scene: Q6 is not the first yes for any part. `figshot.cjs sql-06`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7, `docker compose -p sql-06`, port 55706)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s06/`.

| Fact | Result |
|---|---|
| March window query; `OVER ()` | 8 rows as in the text; 211132 on each row |
| GROUP BY with `payment_id`; GROUP BY alone | the `must appear in the GROUP BY clause` error; 4 rows |
| Ranking around the tie | row_number 12, 13, 11; rank 11; dense_rank 11; payment 7: 14, 14, 12 |
| Places inside merchants 3 and 4 | as in the text |
| lag with and without `card_id`; lead | 18 -> 17 `00:02:10`; 19 -> 18 `3 days 04:17:50`; 17 -> 18 `-00:02:10` |
| Names | card 8 Farid Haddad (account 106), card 4 Chloe Martin |
| Running balance, stored balance, no ORDER BY | 50000, 31001, 12002, 31001, 29281; 29281; 29281 on each row |
| Window in WHERE; `QUALIFY` | `window functions are not allowed in WHERE`; `syntax error at or near "rank"` |
| Top payment of each merchant; month running total | 6 rows; ends at 720455 |
| Duplicate finder one level up | payment 18 only |
| `count(*) OVER ()` on failed | 5 rows, n = 5 |
| `work_mem` | 4MB |
| `load-big.sql` | 50 s |
| Window rank on big (3 runs) | 684 to 695 ms, `external merge  Disk: 33312kB` |
| GROUP BY on big (3 runs) | 71 to 75 ms |
| Worked example; drill | 12 rows; entries 73 and 101 |
| Lab | solutionTest: 6 tests, 0 failures. Stubs: 6 tests completed, 6 failed |

Facts from sources read in this session: window functions run after grouping, aggregation and HAVING (PostgreSQL
18 docs, section 7.2.5); the SELECT processing order (PostgreSQL 18 docs, SELECT). n²/2 additions for the
correlated running sum is arithmetic, not a run.

## Removed claims

| Claim | Reason |
|---|---|
| Oracle AI Database 26ai has QUALIFY; Oracle ROWNUM before ORDER BY | No source read in this session |
| Window plan about 2 seconds, GROUP BY 0.2 to 0.6 s | Old numbers; now 684 to 695 ms and 71 to 75 ms |
| PostgreSQL 15 Run Condition; an index can skip the sort | No run or source in this session |
| 1,000 entries cost about 500,000 additions | Replaced by n²/2 |
| Teacher analogy | Replaced by the bank statement |

## Spoken lines of the old video `window-functions`

No spoken line gives a number that the runs contradict (56997, 147500, 5310, 33.3 percent, 211132, eight in and
eight out all match). Lines not supported by the new text: the teacher analogy ("Picture a teacher marking a pile of
exam papers" and the lines after it, "GROUP BY is the head teacher"). They are not wrong; the lesson analogy is now
the bank statement. "folding the laundry, then unfolding it all again" has no counterpart in the text.

## Checks

- `python3 site/validate.py content/lessons/sql-06.json`: 0 errors, 1 warning (info).
- `figshot.cjs sql-06`: 0 problems.

## Not tested

- The site build. The default compose project and port of the text (I used `-p sql-06`).
