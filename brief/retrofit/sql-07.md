# sql-07 Window frames and gaps-and-islands (format 2)

Generator: `brief/gen/sql07.py`. Record: `content/lessons/sql-07.json`. Old record: format 1, 5 sections, book voice,
an Oracle MATCH_RECOGNIZE compare, an EXCLUDE and moving-aggregate aside with no run.

## What changed

- 5 parts, 1,786 words of prose (331, 359, 350, 377, 369), each with the action or answer first and one "Next action:".
- Running examples kept: account 900 with four entries at 09:00 on 2 January, the March 7-day line, Volt Electronics
  (merchant 4) for `last_value`, Elena Petrova (5) and Jonas Weber (10) for the islands.
- Part 4 (index 3) keeps the subject of the video `gaps-islands`: number twice and subtract.
- Analogy: the bank statement from sql-06 again (same idea family: a window over the running balance), now with a ruler
  and a sheet of paper that cover the lines outside the frame. A run of declined lines is an island. Reason: rule 7, a
  picture the reader already knows from sql-06, nearest to the frame idea; no other lesson uses it for another idea.
- The Oracle MATCH_RECOGNIZE compare is gone. The deeper text keeps it with a source (the PostgreSQL 18 list of
  unsupported features, R010 and R020) and a run (syntax error).
- Deeper: EXCLUDE CURRENT ROW now measured; moving-aggregate mode now from the xaggr docs plus a `pg_aggregate` query.
- Lab: same files, same 6 tests. No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,786 words (14), try boxes (20), lab (15), quiz and drill (10), video (5).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Default frame | With tied times, the default frame of entry 2 takes in all four peers | Compare | Q3: one sum in two versions (no tiebreak, tiebreak); the bar shows which rows the frame holds |
| 2 ROWS, RANGE, GROUPS | Six rows back reaches 1 March; six days back reaches 25 March | Compare | Q3: two frame units on the same timeline; the gaps between the days are the point, so the days sit on a scaled line |
| 3 last_value | The default frame ends at the current row, so last_value returns the row itself | Compare | Q3: default frame against the full frame, for one row |
| 4 Islands | GROUP BY counts Jonas's 4 failures; the islands are two runs of 2 | Compare | Q3: two methods on the same six logins. The counter table for Elena is in the try output, not drawn (a table) |
| 5 Sessions | A mark at each long gap, then a running sum, gives each session its number | Flow | Q5: one query through stages in a fixed order; no parties talk (Q4 no) |

No isometric scene: Q6 is not the first yes for any part (nothing has a place). `figshot.cjs sql-07`: 0 problems; light
and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7, `docker compose -p sql-07`, port 55707)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s07/`.

| Fact | Result |
|---|---|
| Account 900 statement (try 0) | default -350000 on entries 2 to 8, rows_seen 4; ROWS and tiebreak -100000, -180000, -210000, -350000; without `entry_id` the tiebreak column is -350000 |
| March 7-day line (try 1) | as in the text: 8 March 100810 / 36810; 31 March 211132 / 53325; with 3 days, 8 March 31500 |
| GROUPS over merchant 4 | payments 17 and 18 show 92997 |
| last_value (try 2) | smallest_wrong is the row itself; full frame 18999 and 275; nth_value(.., 2) NULL on the first Volt row |
| lag and rank with a one-row frame | same results as with no frame clause |
| Islands (try 3) | Elena 0, 2, 6; failure islands 5:2 (6), 6:0 (1), 10:0 (2), 10:1 (2); GROUP BY gives 10 -> 4 |
| Sessions (try 4) | 10 min: sessions 1, 2, 3; 2 min: event 17 starts session 4 |
| Nested window | `window function calls cannot be nested` |
| `load-big.sql` | 56 s |
| Streaks of merchant 1000 on big | 160 active days; longest 2026-05-06 to 05-11 (6 days); top 5 as in the expect |
| Worked example | one row: customer 5, 6 attempts, until_next_success 00:06:00 |
| Drill | Jonas: f 2, t 1, f 2, t 1 |
| EXCLUDE CURRENT ROW | payment 3 (129900): 35074; the average of all seven is 48621 (arithmetic, 340346 / 7) |
| `pg_aggregate.aggminvtransfn` | sum, count, avg of bigint have one; min, max have none |
| `MATCH_RECOGNIZE` | syntax error |
| generate_series of March LEFT JOIN payments | 32 rows, 8 payments: each day gets a row |
| Lab | solutionTest: 6 tests, 0 failures. Stubs: 6 tests completed, 6 failed |

No timings in the text, so no three-run timings.

Facts from sources read in this session (PostgreSQL 18 docs): the default frame and peers, RANGE with an offset needs one
ORDER BY column (sql-expressions); the `last_value` and `nth_value` warning, quoted (functions-window); moving-aggregate
mode needs an inverse transition function (xaggr); row pattern recognition R010 and R020 not supported
(unsupported-features-sql-standard).

## Removed claims

| Claim | Reason |
|---|---|
| Oracle supports MATCH_RECOGNIZE (as a compare box) | No Oracle source read; the deeper text keeps the standard feature with the PostgreSQL source |
| "SQL standard of 2016" date of row pattern recognition | The source read names the feature, not the year |
| `row_number`, `rank`, `lag` ignore the frame (as a docs fact) | The docs do not list them; replaced by a run |

## Spoken lines of the old video `gaps-islands`

No spoken line is wrong: Elena 3 successes and 6 failures, islands 0, 2, 6; Jonas 4 failures under GROUP BY, islands 0
and 1; the last check (6 minus 2 = 4) all match the runs. "six failures in two minutes" matches (19:52:00 to 19:53:40).
Not in the text: the paper receipts and hand clickers picture; the lesson analogy is the bank statement.

## Checks

- `python3 site/validate.py content/lessons/sql-07.json`: 0 errors, 1 warning (info).
- `figshot.cjs sql-07`: 0 problems.

## Not tested

- The site build. The default compose project and port of the text (I used `-p sql-07`).
