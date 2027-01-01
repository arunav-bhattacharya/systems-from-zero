# sql-03 Joins, including semi and anti joins

## Measured
In the cloud: Linux x86_64, Docker, PostgreSQL 18.7, 31 December 2026. Scripts and logs are in `brief/runs/sql-03/`.

| Fact | Log |
|---|---|
| Four customers, six payments: 24 pairs, join 5 rows, left join 6 rows | `film.log` |
| April in `WHERE`: 4 rows, Ben and Lena are gone. April in `ON`: 6 rows | `film.log` |
| `EXISTS`: Asha, Farid. `NOT EXISTS`: Ben, Lena. `NOT IN` with the inner query: 0 rows | `film.log` |
| `NOT IN (1, 3)`: Ben, Lena. `NOT IN (1, 3, NULL)`: 0 rows | `film.log` |
| 10,000 customers, 30,000 payments: `NOT IN` 400, after one guest payment 0, `NOT EXISTS` 400 | `film.log` |
| Plan of `NOT EXISTS`: `Hash Anti Join`. Plan of `NOT IN`: `Seq Scan` with a hashed SubPlan | `film.log` |
| The queries of the lab, the drill and the worked example on the course database | `page.log` |
| The 6 lab tests with the solution: all pass | `tests.log` |
| Each box of the page, in one console from the start to the end | `boxes.log` |

The times of the join methods (17,242 ms and 110.7 ms) are from an older run on a Mac: `brief/retrofit/sql-03.md`.

## From documentation
- `EXISTS`, `IN`, `NOT IN` and NULL: https://www.postgresql.org/docs/18/functions-subquery.html
- Joined tables, `ON` before `WHERE`: https://www.postgresql.org/docs/18/queries-table-expressions.html

## To run
- The voice of the diagram: the page has the sound of the older diagram with 4 steps, and the new one has 7.

## Changed against the plan
- 25 steps in place of 22. New steps: the coat with the wet paper, why NOT EXISTS is safe, ten thousand customers.
- The map of four answers uses all payments and no April condition, and the voice says so.
- Guest three has three coats because he brings the coats of two friends.

## For the drawer
- All consoles: the database is `shop`, the prompt is `shop=#`, NULL is ∅ (`\pset null '∅'`). The large tables of step 20 are in the schema `big`.
- Step 2: the first query has the April condition, and its answer is `(0 rows)`. The real list has 400 names in this step, and nobody sees it yet.
- Step 7 and 22 use all payments of the year, so Ben has a pair. Steps 11 to 19 use the payments since April, so Ben has none.
- The grid of steps 6 and 7 has 4 rows and 6 columns: 5 green cells, 19 pale ones. The column of payment 6 and the row of Lena stay empty.
- Green = has a partner or is kept, red = lost by a fault, grey = unknown. ∅ is grey in each step.
- Typed commands: 2.2, 10.2, 15.2, 20.1. All others appear.
- No tick at the first 400 of step 20: it is right, but only by luck.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| table, row, column, query | known (sql-01) | reminder in 5 | 1 |
| SQL console (psql) | known (sql-01) | 2 | 1 |
| primary key | known (sql-01) | reminder in 5 (each customer has a number) | 2 |
| foreign key | known (sql-02) | reminder in 5 | 1 |
| NULL and three answers | known (sql-01) | reminder in 5, 12, 18 | 1, 5 |
| WHERE keeps only true | known (sql-01) | reminder in 12 | 3 |
| every pair (cross join) | new | 6 | 2 |
| join, ON | new | 7 | 2 |
| one row for each pair | new | 8 | 2 |
| row with no partner | new | 9 | 3 |
| left join | new | 10 | 3 |
| condition in ON or in WHERE | new | 11, 12, 13 | 3 |
| EXISTS (semi join) | new | 14 | 4 |
| NOT EXISTS (anti join) | new | 15 | 4 |
| query inside a query | new here in one sentence (sql-05 goes deeper) | 16 | 4 |
| the trap of NOT IN | new | 17, 18, 19 | 5 |
| plan (EXPLAIN), hash table | new here in one step (sql-05, store-09 go deeper) | 21 | 6 |

## Film
- Files: `scenes0.js` (opening, a zip from the front), `scenes1.js` (2 to 9), `scenes2.js` (10 to 17), `scenes3.js` (18 to 25), `parts.js` (console with the prompt `shop(#`, cards of customers and payments, coats, the zip), `signs.txt` (49 signs).
- Drawn before the voice, with estimated word times. After `voice time`: `check empty scan`, look at all slides again, then `record`.
- Helper in steps 4 and 18: a man (`cu17`), because the voice says "he". Lena is `cu16`, the same person as guest 4.
- The command of the last step is `git grep`, because it also finds `NOT IN (` with the SELECT on the next line, as Zoe writes it. Tested on both forms.
- Step 20 says "NOT EXISTS: 400" on a card. The run is in `film.log`.

## Check
2026-12-31, on the Mac: all slides again with the real word times. Nothing changed. The record is closed.
