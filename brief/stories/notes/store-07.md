# Notes: store-07 "The plan of a query"

Film: "The index is there, and nobody uses it", 27 steps. Page: `brief/gen/store07.py`, 7 parts. Person and developer: Grace.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The core stays: an index helps when the question names its first column, and the plan shows if it did. The story said that the database ignores the index because the question names no customer. In PostgreSQL 18, this is true only with many customers. Measured with ten million payments: with 10 to 20,000 customers, it uses the index and goes down one time for each customer. With 50,000, 100,000 and 500,000 customers, it takes the scan. The film has 500,000 customers, 20 payments for each in one year. This is natural for a payment app. All settings are the normal ones of PostgreSQL.
- The choice also depends on the sizes. In an early test (no log), with `int` numbers and so a smaller index, the plan was an Index Scan over the whole index. With `bigint` numbers, as in the schema of the course, it is the scan. With `random_page_cost = 1.1`, it is the whole index again. The film says it in step 13 and in the limits, and the page in "deeper".
- The scan was not the quickest way in the test: the whole index took 0.3 s, and the scan 2.6 s. So the film says "the database expected that it is more work", and that the guess was wrong here.
- "Four seconds" is "nearly three seconds": 2.6 s in three runs, with a disk of 500 MB in a second.
- The table is new, with ten million payments, and not the large data set of the course. So the film, the page and the boxes have one table. The lab keeps its own tables, and the page says so.
- The statement has 400 payments from 400 customers, and not from 300.
- The telephone book comes in steps 3 to 5, before the plan, and not in step 8. First Grace has an idea, and then the plan is the proof.
- New: step 5, a second book and its price. Step 14, the date in front: the plan says Index Scan, names both columns, and still reads 3,652 pages.
- With the shop first, the statement needs 400 pages, and not 23: the 400 rows lie on 395 pages of the table. So the step about INCLUDE has a strong reason: 400 pages, then 7.
- The reason "another type" (a decimal number for a whole number) is only on the page.
- The old page had a plan with a join and the InnoDB text. The join is in the second box now, and InnoDB stays as a quiz question.
- The interactive box of the story (12 payments, two orders) is not made. It needs a new kind of figure.

## For the drawer
- Grace is `grace-office`, as the story says. Her round portrait comes in step 2.
- The opening: the wall with small doors, red and spread, then side by side and green. Signs: "400 rows, one place" and "All rows read". The number of red doors is free: do not use 14, because customer 4242 has 14 payments.
- Steps 3 to 5: the same telephone book in all three steps. In step 5, a second book with another colour stands beside it.
- Steps 6 and 16 have the same six entries: customer 1 (shop 7, 10 December; shop 1000, 12 December), customer 2 (shop 30, 3 December; shop 1000, 20 December), customer 3 (shop 12, 15 December; shop 1000, 5 December).
- An entry is one line of a card. A page is a block with a number. Do not use one picture for both.
- Colours: clay = rows that are read and thrown away, the scan. Green = one place, and the rows of the answer. Blue = the line of the plan that the voice explains.
- Plans: leave out `I/O Timings`, `JIT`, `Planning`, `Worker` and long conditions with "...". Step 8 and 9: the second plan in `film.log`, "the page of customer 4242" (hit=4 read=14). Step 10 to 12: the first plan in "the statement". The sum of `hit` and `read` in the lowest step is 222,272. The top step has 222,348, because the helpers also look into the lists of the database: do not show this line.
- Step 14: the plan with `shared hit=3652`. Step 15: `hit=400` with 5 in the lowest step. Step 17: `hit=7`, or `hit=4 read=3` in the run after a restart.
- Step 13: the plan is an Index Scan with 49,674 pages. The test table: `Index Searches: 2`.
- Step 21: the two ways on one true scale, 2.5 s and 74 s.
- Step 23: the table of `uses.log`. The questions of the app are made by a script, 278 in all.
- Typed commands: step 2 `\d payments`, step 7 the plan of customer 4242, step 15 the index with the shop first, step 27 the index with CONCURRENTLY. All others appear.
- Steps 13 to 18 and 21 are tests in a copy of the database. The index on the amount is also in the real one (step 21), and there it has 0 uses (step 23). In step 27 the new index goes into the real database.
- The opening sign is "400 entries, one place": the entries of the index lie in one place, and the rows lie on 395 pages.
- "Seq Scan" is spoken "seek scan", and "Seq" is spoken "seek" (key `say`). Listen to step 10: "Seq is short for sequential".

## Check of the words
Fresh reader: 25 findings, 25 repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18 in Docker with 1 GB of memory and 4 processors, 31 December 2026 and 1 January 2027. Scripts and logs are in `brief/runs/store-07/`.

| Fact | Log |
|---|---|
| 222,272 pages, 1,737 MB; indexes: customer 387 MB, primary key 214 MB; December has 849,315 payments, shop 1000 has 400 from 400 customers | `film.log`, the tables |
| Customer 4242: 14 rows, 18 pages, 4 levels | `film.log`, the page of customer 4242 |
| The join since June: 9 rows, 40 pages = 13 + 27 (43 in the first run of the box) | `film.log`, `boxes.log` |
| The statement: three processes, 3 x 3,333,200 rows removed, 2.61 to 2.63 s. With no limit of the disk: 0.52 to 1.29 s | `film.log`, `extra.log` |
| The guesses: about 296,200 and 324,700. They change a little from run to run | `film.log`, the estimates |
| The whole index: 49,674 pages, 0.26 s, scan switched off; 49,677 pages with `random_page_cost = 1.1` | `film.log` |
| The test table with one customer: Index Scan, 2 searches, 7 to 13 pages | `film.log`, the test table |
| 10 to 20,000 customers: the index, one search for each customer and two more. 50,000 to 500,000: the scan | `customers.log` |
| (paid_at, shop_id): 3,652 pages. (shop_id, paid_at): 5 + 395. With INCLUDE: 7 pages, 301 MB and 387 MB | `film.log` |
| Open payments: 100,000 of 10,000,000; 222,272, 18 and 17 pages; 301 MB and 2,208 kB | `film.log`, the open payments |
| lower(email): about 5,700 pages, then 4. End of the phone number: about 5,700, then 53. Decimal number: 222,272, whole number 4 (7 in the first query of a console) | `film.log`, ignored, and `live.log` |
| Half of the table: 5,052,316 rows; scan 2.5 s; index 5,045,509 looks at pages, 73.7 s | `film.log` |
| One million inserts, five runs: one index 0.89 to 0.98 s, ten indexes 17.2 to 23.1 s; log 262 MB and 1,227 MB | `price.log` |
| Uses of the indexes: 0, 5, 50, 100, 120 | `uses.log` |
| The worked example: 4,885 pages, then 10. One UPDATE: 2 Heap Fetches, 0 after VACUUM. A date from a time: 27,348 pages and 79. A table with 1,000 rows | `extra.log` |
| Ten customers: 12 searches with no names, 10 when the question names them | `live.log` |
| A new payment while an index is made: it waits 3.8 and 4.9 s, and 1 and 3 ms with CONCURRENTLY. The index: 4.8 and 5.9 s, 6.5 and 7.0 s | `live.log` |
| The disk for the boxes: 3,613 MB and 1,024 MB of log | `boxes.log` |
| The boxes of the page, in one console | `boxes.log` |
| The 7 lab tests with the solution; 5 of 7 fail without it | `tests.log` |

An index that begins with `paid_at` can get a use that no query made: PostgreSQL looks at its last entry when it plans. So the film shows the index on the amount as the unused one.

## From documentation, not measured
| Fact | Source |
|---|---|
| `ANALYZE` runs the query; rows and time are averages for one loop; the pages of a step include the steps below it | [PostgreSQL 18, Using EXPLAIN](https://www.postgresql.org/docs/18/using-explain.html) |
| `Buffers` with `ANALYZE` and `Index Searches` are new in version 18 | [PostgreSQL 18, release notes](https://www.postgresql.org/docs/release/18.0/) |
| Equal columns first; skip scan | [PostgreSQL 18, Multicolumn indexes](https://www.postgresql.org/docs/18/indexes-multicolumn.html) |
| Visibility map, INCLUDE | [PostgreSQL 18, Index-only scans](https://www.postgresql.org/docs/18/indexes-index-only-scans.html) |
| A plain CREATE INDEX stops writes; CONCURRENTLY reads the table two times and can leave an INVALID index | [PostgreSQL 18, CREATE INDEX](https://www.postgresql.org/docs/18/sql-createindex.html) |
| `text_pattern_ops` | [PostgreSQL 18, Operator classes](https://www.postgresql.org/docs/18/indexes-opclass.html) |
| A page out of order counts as 4, a page in order as 1 | [PostgreSQL 18, Query planning](https://www.postgresql.org/docs/18/runtime-config-query.html) |
| No index for a foreign key by itself | [PostgreSQL 18, Constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) |
| InnoDB: the second index holds the primary key | [MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html) |
| `setBigDecimal` sends a `numeric` | From the older page. Not tested here with Java |

## To run
- The voice of the film and of the diagram. The page has the sound of the older diagram with 5 steps, and the new one has 7.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| index as a sorted list | known from sql-08 | 1 | 1 |
| order of two columns in an index | known from store-04 | 6 | 1 |
| query plan (EXPLAIN) | known from sql-05 | 1, 7 | 2 |
| page of a database, address of a row | known from store-02 | 9 | 1 |
| B+tree | known from store-04 | 9 | 1 |
| scan | known from found-01 | 10 | 3 |
| read a plan from the bottom | new | 8 | 2 |
| four numbers of a step | new | 9, 10, 11, 12 | 2, 3 |
| equal columns first, then the range | new | 14, 15, 16 | 4 |
| index only scan (covering index) | new | 17 | 5 |
| index for some rows (partial index) | new | 18 | 5 |
| reasons to ignore an index | new | 13, 19, 20, 21 | 6 |
| price of an index | new | 22, 23, 25 | 7 |
| visibility map | reminder in one sentence | none | 5 |
