# model-07 Recursive CTEs: trees and graphs in SQL (format 2)

Generator: `brief/gen/model07.py`. Record: `content/lessons/model-07.json`. Old record: format 1, 5 sections, with an
opening, a closing, an aside, a stepper, flashcards and an Oracle CONNECT BY compare.

## What changed

- 5 parts (the titles and order are the same), 1,773 words of prose (332, 396, 349, 369, 327). The video
  `recursive-cte` stays on part index 1.
- New keys: `format`, `before` (sql-03, sql-05), `analogy`, `in_your_world`, `mistake`, and a figure for each part.
  Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper.
- `compare` is now a table of the three guards against a cycle (measured). The Oracle CONNECT BY compare is gone: not
  run, and no source read now.
- Part 5 (SQL/PGQ) is now about what runs: PostgreSQL 18.7 rejects `GRAPH_TABLE` (measured). Oracle 23ai comes from its
  docs, and SQL:2023 part 16 from the Wikipedia page for SQL:2023. The pattern query is marked as not run.
- Minutes: 60, an estimate: prose 14, try boxes 20, lab 15, quiz and drill 10.
- No lab code, test or solution changed.

## Analogy

A phone tree (a school or club calls people in rounds): the list for the next round is the working table. It is a daily
scene that no earlier lesson uses, and it is the picture of the kept video ("Round after round of phone calls"). It
breaks at a loop: a person notices a repeat, and PostgreSQL does not. Risk: found-05 uses shops that phone each other
for shared-nothing machines. The pictures are different (a chain of calls in rounds, not shops at closing), but both
use a phone.

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 | Five trees, and Ben's chain is three levels deep | Map (Q7) | Where each customer sits in the forest, and who links to whom |
| 1 | The loop stops when a round finds nobody | Flow (Q5) | The working table goes through 5 rounds in order |
| 2 | Sorted by the path, Farid comes right after Chloe | Compare (Q3) | One tree in two orders |
| 3 | CYCLE marks the row that comes back to Asha, and stops there | Flow (Q5) | One path, step by step, to the repeated node |
| 4 | Five parts of a recursive CTE become one graph pattern | Compare (Q3) | One walk in two forms |

`figshot.cjs model-07`: 0 problems after one fix (the SQL/PGQ card was off centre). Light and dark looked at.

## Measured (test Mac: Apple M2 Max; PostgreSQL 18.7 in Docker, project `model-07`, port 55711)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-09/r7/`.

| Fact | Result | Old lesson |
|---|---|---|
| Customers, roots, the referred_by column | 13 rows, roots 1, 2, 7, 9, 11 | same |
| Self joins: Asha's children 3, 5; grandchildren 6, 10; Ben's chain `4 | 8 | 13` | as in the text | same |
| Rounds from the roots: {3,4,5,12}, {6,8,10}, {13}, then empty; `loops=4` | as in the text | same |
| Large set: recursive term `loops=8`, 35,077 roots, `Maximum Storage: 2419kB` | 3 EXPLAIN runs | same |
| Large walk time (psql `\timing`, 3 runs) | 35.5, 37.9, 50.8 ms | "about 40 ms" |
| `count(*)` in the recursive term | the error in the text | same |
| June calendar: one payment (4 June, 5875) | 7 rows | same |
| SEARCH DEPTH/BREADTH output, walk up 13, 8, 4, 2 | as in the text | same |
| Cycle: timeout after 3 s; CYCLE 6 rows; UNION on id 5 rows | as in the text | same |
| UNION with a depth column, cap 20 | 35 rows | NEW |
| Worked example (closure counts) | 7 rows, as in the text | same |
| Money walk (lab answer): 104, 113, 302, 304, 307; 8 rows for 5 accounts before GROUP BY | | old said "12 rows for 6 accounts" (CHANGED) |
| Stub money walk (cap 2): lists 106, misses 302 | | NEW (lab hint) |
| `GRAPH_TABLE` on PostgreSQL 18.7 | `syntax error at or near "MATCH"` | NEW |
| Lab: `solutionTest` 6 of 6 pass; `test` (stub) 6 of 6 fail | | same |

Sources read now: PostgreSQL 18 docs, WITH queries ("evaluated iteratively"; SEARCH and CYCLE add columns; UNION
discards duplicate rows only); SQL Server docs, WITH common_table_expression (MAXRECURSION, "The server-wide default is
100"); Oracle docs ("Effective with Oracle Database 23ai, you can create and query SQL property graphs", GRAPH_TABLE);
PostgreSQL 19 release notes (released 2026-11-19, no SQL/PGQ listed); Wikipedia, SQL:2023 (part 16 SQL/PGQ).

## Dropped (no run and no source read now)

- PostgreSQL 19 betas that added and then removed SQL/PGQ.
- Oracle AI Database 26ai, Spanner Graph, GQL, DuckDB duckpgq and its install lines, DuckDB `USING KEY`.
- Stonebraker and Pavlo's claim that DuckPGQ beats a graph database by up to ten times.
- "PostgreSQL 14 added SEARCH and CYCLE" (the clauses are in the PG 18 docs; the version was not checked).
- Oracle CONNECT BY compare, ORA-01436, "Oracle understands recursive WITH since 11g R2".
- The ltree extension and GiST in the deeper part.

## Video `recursive-cte` (part index 1): wrong spoken lines

None found. Each spoken fact matches a run or a source: 13 rows, a forest of five; rounds 3, 4, 5, 12 / 6, 8, 10 /
Mateo / nobody, four runs; 50,000 customers in 8 rounds (`loops=8`, the eighth empty) and about 40 ms (measured 36 to
51 ms); count refused in the recursive term; SQL Server 100 by default (docs); from Ben 4 rows, three rounds that find
somebody. "The PostgreSQL docs call it iteration" matches "evaluated iteratively".

## Not tested

The SQL/PGQ query (no database of the course runs it). The Kotlin loop of part 0 (an illustration, not a lab file).
The path check `<> ALL (d.path)` of part 4 was not run on its own (the lab answer has it as a comment).
