# sql-08 LATERAL joins, top-N per group and keyset pagination (format 2)

Generator: `brief/gen/sql08.py`. Record: `content/lessons/sql-08.json`. Old record: format 1, 5 sections, book voice,
opening and closing, a stepper, flashcards, an Oracle compare (ORA-01796, OUTER APPLY).

## What changed

- 5 parts, 1,823 words of prose (371, 360, 347, 355, 390), each with the action or answer first and one "Next action:".
- Part 4 (index 3) keeps the subject of the video `keyset-pagination`: OFFSET reads each row it skips.
- Analogy: the filing cabinet of receipts is gone (the filing cabinet drawer is already the undo log). New picture: a
  shoebox of printed photos sorted by date, with no numbers (OFFSET counts), and a sticky note on the last photo shown
  (keyset cursor). Reason: a daily scene, nearest to "no positions, only order", not in use for another idea.
- The Oracle compare and the Oracle source are removed (no Oracle run; the Oracle claims came from a second-hand source).
- The Kotlin flatMap and JDBC code are removed; the worked example keeps the N+1 idea in words and builds the SQL.
- Old "window on big about 1 to 3 s", "LATERAL with index 0.04 to 0.7 s", "window with index 5 to 10 s", "about 50 ms"
  and "1.2 s" are replaced by new runs (below).
- Deeper: the Hash Join for a LATERAL with no LIMIT is now a run; the FOR UPDATE with OFFSET claim and the
  `reltuples` claim are removed (no run or source).
- Lab: same files, same 6 tests. No lab code, test or solution changed.
- Minutes: 65 (old 40), an estimate: 1,823 words (14), try boxes (22, two loads of big data), lab (15), quiz and drill (9), video (5).

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 LATERAL | LATERAL runs the subquery once for each merchant, with that merchant's id | Sequence | Q4: the order of the runs matters; merchants, subquery and result pass rows in turn |
| 2 Ties | row_number cuts through the tie at 275; rank keeps all three rides | Compare | Q3: one top three in two versions on the same four rows |
| 3 Speed | With a matching index, LATERAL reads 3 entries for each shop and wins | Bars | Q1: three times to compare |
| 4 OFFSET | OFFSET reads 100,020 entries to return the 20 rows of page 5,001 | Bars | Q1: entries read on three pages; the buffer table is a Markdown table |
| 5 Keyset | The cursor is the last row of the page, so the next page starts with one index seek | Sequence | Q4: app, API and database pass the cursor in order |

No isometric scene: nothing in the idea has a place. `figshot.cjs sql-08`: 0 problems; light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max, PostgreSQL 18.7, `docker compose -p sql-08`, port 55708)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s08/`.

| Fact | Result |
|---|---|
| Subquery in FROM without LATERAL | the `invalid reference ... must mark this subquery with LATERAL` error |
| Subquery in SELECT with many rows | `more than one row returned by a subquery used as an expression` |
| CROSS / LEFT JOIN LATERAL; rules | 18 rows for 6 merchants; 8 rows, 6 and 8 NULL; 5 rule rows |
| row_number, rank, WITH TIES on merchant 3 | 32, 4, 9; 32, 4, 9, 26 (rank 1, 2, 2, 2); WITH TIES 4 rows |
| DISTINCT ON; wrong ORDER BY | 6 rows (7, 25, 32, 3, 23, 33); `must match initial ORDER BY expressions` |
| `load-big.sql` | 65 s; 2,500 merchants; 930,826 succeeded |
| Window on big, no index (6 runs) | 405 to 556 ms, one run 1,056 ms; `external merge Disk: 31000kB`, Run Condition |
| LATERAL, no index, 20 merchants (3 runs + EXPLAIN) | 1.45 to 2.15 s; 73 ms per loop. 2,500 merchants: 3 to 4.5 min (computed) |
| CREATE INDEX (merchant_id, amount_minor DESC, payment_id) | 591 ms |
| LATERAL with index, 2,500 merchants (3 runs) | 102, 56, 17 ms; `rows=3.00 loops=2500` |
| Window with that index (3 runs) | 2.0 to 2.7 s; plan reads through the index |
| OFFSET pages with index (created_at, payment_id), 3 runs each | page 1: 0.02 to 0.05 ms, 5 buffers; page 5,001: 20 to 26 ms, 100,020 rows, 2,865 buffers; page 45,001: 299 to 318 ms, 900,020 rows, 25,691 buffers |
| Cursor of page 5,000 | `2026-09-28 00:21:42.29383+00 900050` |
| Row comparison (3 runs) | Index Cond, 5 buffers, 0.023 to 0.092 ms |
| OR form (3 runs) | Filter, Rows Removed 100000, 2,865 buffers, 15 to 28 ms |
| Small data: insert 38 / delete 35 | page 2 with OFFSET 5: 33 again / 31..27 (32 never seen); keyset page 2 after 33: 32..28 |
| Worked example; drill | 8 rows as in the text; 17 and 6 |
| LATERAL with no LIMIT (EXPLAIN) | Hash Join |
| Lab | solutionTest: 6 tests, 0 failures. Stubs: 6 tests completed, 6 failed |

Sources read in this session: PostgreSQL 18 docs on LATERAL (queries-table-expressions), LIMIT and OFFSET (quote "still
have to be computed inside the server"; unique ORDER BY), SELECT (DISTINCT ON rule, extension of the standard, WITH
TIES); Use The Index, Luke (seek method, no arbitrary pages). Computed, not run: 2,500-merchant LATERAL time, 1 + N
round trips (9 and 2,501).

## Removed claims

| Claim | Reason |
|---|---|
| Oracle ORA-01796, Oracle 12c LATERAL, CROSS/OUTER APPLY, ROWNUM | No Oracle source read first-hand, no run |
| FOR UPDATE with OFFSET locks the skipped rows | No run or source in this session |
| `reltuples` as a free count | No run in this session |
| Old timings (see What changed) | Replaced by new runs |

## Spoken lines of the old video `keyset-pagination`

- "About 50 milliseconds." Now 20 to 26 ms for page 5,001.
- "Page 45,001 reads 900,020 rows, and takes 1.2 seconds." The rows match; the time is now 299 to 318 ms.
- Not wrong, but not in the text: the receipts drawer and the tab picture (the lesson analogy is now the shoebox of
  photos, because the filing cabinet drawer is the undo log elsewhere).
- Correct by run: 100,020 entries; page 1 under a millisecond; 37 to 33, then 33 again; keyset page 2 is 32 to 28; the
  last check (35 deleted, nobody sees 32).

## Checks

- `python3 site/validate.py content/lessons/sql-08.json`: 0 errors, 1 warning (info).
- `figshot.cjs sql-08`: 0 problems.

## Not tested

- The site build. The default compose project and port of the text (I used `-p sql-08`).
- The backward page (flip comparison and sort) in the deeper text: not run; the claim that one index serves both directions is removed.
