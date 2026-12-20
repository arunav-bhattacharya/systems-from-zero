# sql-03 Joins, including semi and anti joins (format 2)

Generator: `brief/gen/sql03.py`. Record: `content/lessons/sql-03.json`. Old record (format 1, copy in scratch
`w-sql-01/old/sql-03.json`): 4 sections in book voice, two steppers (NOT IN for Kofi, hash join), an Oracle `(+)`
compare, flashcards, 40 minutes.

## What changed

- 4 parts, 1,325 words of prose (321, 309, 360, 335). Same four subjects and order; part 4 (index 3) keeps the subject
  of the video `hash-join`.
- New keys: `format`, `before` (sql-02, sql-01), `analogy`, `in_your_world`, `mistake`, one figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the two steppers, the Oracle `(+)` compare (no source read in this session).
- The worked example (customers with no succeeded payment in April to June) is kept, with a check from the positive set.
- No lab code, test or solution changed. Same task (3 files, 6 tests) in 5 steps and 3 hints.
- Minutes: 55, an estimate: 1,325 words at 130 a minute (10.2), try boxes (15), lab 5 steps (15), quiz 5, drill 5,
  video 4.3. Total 54.5, rounded to 55.

## Analogy

The cloakroom of a party: guests are left rows, coats with tickets are right rows; the coat list is an inner join, the
guest list with a blank coat column is a LEFT JOIN, "who brought a coat?" is EXISTS, coats on rails by the last digit of
the ticket are the build and probe of a hash join. Why: it is the picture of the old lesson and of the video, a daily
scene whose things pair the way rows pair, and no other lesson uses it. I changed the buckets from pigeonholes (the
video) to rails, because pigeonholes are the mail room of found-04 (fan-out). It breaks at the smudged ticket: a clerk
knows a smudged ticket is not Kofi's, but `NOT IN` says unknown.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Inner join | Two payments match Volt, so Volt comes back two times | Anatomy | Q2: one join result and its parts (each result row is a payment row and the merchant row it matched). Q1 no: one count. No order, no two versions |
| 2 Outer join | The June condition in WHERE drops the four merchants that the LEFT JOIN kept | Compare | Q3: the same query in two versions (ON, WHERE); the drawing shows which merchants stay |
| 3 Semi and anti joins | One NULL in the NOT IN list makes the test unknown, so Kofi disappears | Compare | Q3: one customer through two versions of the anti join |
| 4 Join methods | The plain loop takes 17 s, and each method of the planner takes under 0.2 s | Chart (bars) | Q1: four measured times to compare |

No isometric scene: question 6 is never the first yes. `figshot.cjs sql-03`: 0 problems; dark sheet looked at, wide and
phone. Part 4: the accent is on the plain loop bar, the only bar long enough to show it.

## Measured facts

Test Mac: Apple M2 Max, PostgreSQL 18.7, project `sql-03`, port 55703. Raw output: scratch `w-sql-01/s3/a.out` (small
data), `b.out` and `c.out` (large data set; queries `a.sql`, `b.sql`, `c.sql`).

| Fact | Result |
|---|---|
| Cross join 296, inner join 37; card 8: payments 6, 17, 18, 33, Volt two times; payment 17: Farid Haddad, Volt, 18999 | as in the text |
| LEFT JOIN with June in ON: 8 rows (4, 6, 7, 8 ∅); in WHERE: 4 rows; self join across a border: 4 rows | as in the text |
| Customers with cards: inner join 14 rows, customers 2, 4, 9 two cards each; EXISTS 11 rows | as in the text |
| NOT EXISTS and LEFT JOIN IS NULL: Kofi 11; NOT IN: 0 rows; accounts 23, with customer 14; NOT IN with IS NOT NULL: Kofi | as in the text |
| Plans: `Hash Join`; `Hash Anti Join`; NOT IN as `Seq Scan` with `Filter: (NOT (ANY (customer_id = (hashed SubPlan 1).col1)))`; `work_mem` 4MB | as in the text |
| Payments LEFT JOIN refunds: 38 rows; payment 5 has 2 refunds | quiz 1 |
| Merchant 5 succeeded: 335,500 over 6; with the refunds join 383,500 over 7 | Go deeper |
| Worked: 5 customers (8 to 12); positive set 1 to 7 and 13 | as in the text |
| Drill counts: 14, 16, 11, 2 (Kofi, Lena) | as in the text |
| Large set: 1,000,478 payments, 2,500 merchants | as in the text |
| Plain nested loop, all payments (hash, merge, index, bitmap, memoize, parallel off): 17,272.7, 16,535.6, 17,242.0 ms; 625,447,966 rows removed by the join filter | 16.5 to 17.3 s, median 17,242 |
| Nested loop with Memoize and index-only scan on `merchants_pkey`: 172.9, 173.3, 168.9 ms | 168.9 to 173.3, median 172.9 |
| Hash join, no parallel: 111.1, 110.7, 110.4 ms; `Buckets: 4096  Batches: 1  Memory Usage: 130kB` | 110.4 to 111.1, median 110.7 |
| Hash join, 2 workers launched: 50.4, 50.7, 49.8 ms | 49.8 to 50.7, median 50.4 |
| (not in the text) plain loop on the first 10,000 payments: 271.0, 271.3, 268.2 ms, 6,275,136 rows removed | scratch `b.out` |

All timings are `EXPLAIN (ANALYZE, TIMING OFF)`. The old lesson timed with timing on; the numbers are not comparable.

Sources (no run): none beyond the PostgreSQL 18 docs pages linked for the syntax.

## Removed claims

| Claim | Reason |
|---|---|
| All 1,000,000 payments by brute force take about 40 s | Measured: 16.5 to 17.3 s |
| Nested loop with index 265 ms; hash join 174 ms, 67 ms parallel | Measured again: 172.9, 110.7, 50.4 ms (medians) |
| Oracle `(+)` syntax, Oracle 9i accepts LEFT JOIN | No source read in this session |
| When the hashed SubPlan does not fit in `work_mem`, NOT IN reads the subquery once for each outer row | No run and no source read in this session |
| Merge join "the way you merge two sorted piles of cards" | Kept as one sentence with no figure; no run (the planner chose no merge join in any run) |

## Spoken lines of the old video

Video `hash-join` (`videos/captions/HashJoin.vtt`):

1. "That took 0.44 seconds and 6.3 million comparisons." The 6.3 million holds (6,275,136); the time measured now is 268
   to 271 ms with timing off. Not in the text.
2. "All million payments would take about 40 seconds." Wrong: measured 16.5 to 17.3 s.
3. "174 milliseconds on one core, and 67 with two workers sharing it." Wrong: 110.4 to 111.1 ms and 49.8 to 50.7 ms.
4. "The loop needed about 40 seconds." Wrong, as line 2.
5. The pigeonholes of the clerk: the course uses pigeonholes for the mail room of found-04; the text uses rails.

Payments 1 to 5 and their merchants (1, 2, 4, 3, 5), 130 kB and 4 MB agree with the runs.

## Checks

- `python3 site/validate.py content/lessons/sql-03.json`: 0 errors, 1 warning (info line).
- `figshot.cjs sql-03`: 0 problems.
- `./gradlew -q :sql:solutionTest --tests 'sfz.sql.l03.*'`: 6 tests, 0 failures. Stubs: 6 of 6 fail.

## Not tested

- A merge join (no run chose one).
- The try boxes as typed in an interactive psql (they ran as one file with `psql -f -`).
