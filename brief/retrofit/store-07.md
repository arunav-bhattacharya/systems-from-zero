# store-07 Indexes and reading EXPLAIN (format 2)

Generator: `brief/gen/store07.py`. Record: `content/lessons/store-07.json`. No stage.

## What changed

- 5 parts, 1,573 words of prose (304, 307, 304, 327, 331), same subjects and order as the old sections. Part 1
  (index 0) keeps the subject of the video `index-scan`: card 4242, 17 pages in place of 23,818.
- Removed: opening, closing, flashcards, the stepper, the Oracle compare (no source read now). New compare: the two
  plans of the two column orders (measured). New: `before` (store-04, store-02), `analogy`, `in_your_world`, `mistake`.
- Part 5 gives the five misses as a table (`no_figure`).
- Lab: same files, same 7 tests, 5 steps, 3 hints. The drill answer is read from the solution files
  (`payments_on_day.sql`, `merchant_gross_index.sql`). No lab code, test or solution changed.
- Minutes: 70, an estimate: prose 12.1, try boxes 26, lab 15, quiz 5, drill 5, video 4.6 (67.7, rounded).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 An index finds 14 rows | Card 4242 costs 3 index pages and 14 table pages | Anatomy | Q2: one piece of data (the index and its table) and its parts (root, inner, leaf, heap), with the path accented. Q1 no: two numbers |
| 2 Read a plan | A parent counts the buffers of its children | Anatomy | Q2: one piece of text (the plan) and its parts (five nodes with buffers). Q1 no: the numbers add, they are not compared |
| 3 Equality first | Shop first reads 23 pages; time first reads 397 | Chart (bars) | Q1: three measured buffer counts (397, 23, 4); the 23,896 of no index is in the caption, so the short bars stay visible |
| 4 Index-only scan | After VACUUM, the total reads 4 index pages | Chart (bars) | Q1: three measured buffer counts (45, 4, 6) |
| 5 Five misses | none (table) | Table | Five cases with the same properties: "four or more items with the same properties are a table" |

No isometric scene: Q6 is never the first "yes" (the heap and the clustered index have a place, but Q1 comes first
in part 4). `figshot.cjs store-07`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7 in Docker, `-p store-07`, port 55726, `down -v` after)

Raw output in `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-05/` (`s7b01.out`, `s7b2.out`, `s7b3.out`,
`s7b4.out`, `w7.out`). Each box ran three times.

| Fact | Result | Old text |
|---|---|---|
| `load-big.sql` | about 49 s | "about a minute" |
| 1,000,478 rows, 23,818 pages, 186 MB; index 1,136 pages, 9088 kB; 4 inner, 1,130 leaves, 3 levels; ctid (339,35); card 1 has 10 rows | as in the text | same |
| Seq scan for card 4242 | 23.7 to 27.1 ms, 333,488 removed per worker | 249 ms (wrong now) |
| Index plan | 17 buffers warm (20 in the first run); 0.05 to 0.5 ms | 0.25 ms |
| Join plan: 59 = 17 + 42, loops=14, rows=11 estimated | as in the text | same |
| Dashboard with no index | 31.8 to 36.7 ms, 23,896 buffers | "about 0.7 seconds" (wrong) |
| `(created_at, merchant_id)` | 397 buffers, 2.9 to 3.5 ms | 397, 11 ms |
| `(merchant_id, created_at)` | 23 buffers, 0.046 to 0.055 ms | 23 |
| September has 100,052 payments; shop 1000 has 22 | counts | "about 100,000" |
| Index-only gross | 4 buffers, Heap Fetches 0 | same |
| Skip scan | 7 searches, 24 buffers | 27 |
| Copy: WAL 42 MB, three indexes 89 to 90 MB; 4,759 pages; 45 / 4 / 6 buffers; Heap Fetches 0 then 2 | as in the text | 89 MB |
| Misses: 2,741, 13, 23,818, 532 then 4; IMMUTABLE error; status plans; 21 MB / 6904 kB / 232 kB | as in the text | same |
| Status shares: succeeded 93.0%, failed 6.0%, pending 1.0% | GROUP BY | same |
| Worked: 3,398,482 rows (old 3,398,299), 33,630 pages, 55 ms, 7 buffers, 161 MB and 263 MB | as in the text | 229 ms |
| Lab solution tests | 7 tests, 0 failures | |
| Lab stubs | 7 tests completed, 5 failed | same |

## Facts from sources read in this session

| Fact | Source |
|---|---|
| Skip scan, BUFFERS by default, fractional rows, a count of index lookups for each scan node | PG 18 release notes |
| B-tree deduplication in PG 13 | PG 13 release notes |
| Index-only scans need the all-visible bit, else the heap is visited | PG 18 indexes-index-only-scans (that VACUUM sets the bit is measured, not from the page) |
| Partial index used only when the planner recognizes the implication | PG 18 indexes-partial |
| Index expressions must be immutable | PG 18 CREATE INDEX (and the measured error) |
| A foreign key does not create an index; a delete scans the referencing table | PG 18 ddl-constraints |
| pg_stat_statements `$1`, `total_exec_time` | PG 18 pgstatstatements |
| InnoDB clustered index; secondary entries hold the primary key; a long key makes them bigger | MySQL 8.4 innodb-index-types |

## Dropped

- The Oracle compare (`gather_plan_statistics`, `DBMS_XPLAN.DISPLAY_CURSOR`): no source read now.
- Dedup off: 2,734 leaves and 21 MB (not run again).
- Skip scan through `(merchant_id, created_at)`: 1,616 searches, 5,243 pages (not in a box, not run).
- InnoDB "looks the row up in the clustered index" for a newer secondary page (no source read now).
- "about a thousand times faster" (the run gives about 500 times with warm pages).

## Video `index-scan` (section 0): wrong spoken lines

- "That's 23,818 pages for 14 rows, in a quarter of a second." The run gives 24 to 27 ms.
- "A quarter of a millisecond instead of a quarter of a second: about a thousand times faster." The run gives
  0.05 ms warm (0.5 ms cold) against about 24 ms.
The page counts (23,818, 17, 1,130 leaves, 4 inner, 283, 9 MB, 186 MB, (339,35), 333,488) are still right.

## Analogy

The index at the back of a cookbook, the picture of the video, with sub-entries for an index on two columns. It is
the same idea as the index at the back of the notebook in found-01.

## Not tested

The page. The `\g` second run was taken from the same session; the learner's hit/read split can differ.
