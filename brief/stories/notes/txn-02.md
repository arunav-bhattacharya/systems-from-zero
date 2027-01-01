# Notes: txn-02 "Lost changes, and four ways to stop them"

Film: "Ten minus three minus two is eight", 28 steps. Page: `brief/gen/txn02.py`, 8 parts. Person: Oskar, gardener; Mila helps him and sells on the telephone. Developer: Olivia.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The moment: "in the same moment" is rare in a program (milliseconds). The form that happens: both have the page of the plant open for two minutes, the page calculates the new number, and sends it. Oskar 10:14:10 to 10:16:10, Mila 10:14:40 to 10:16:40. One sale each 20 minutes and a page of 2 minutes: about one of ten (calculated), 8.9 of 100 (measured).
- The night is gone. Now a customer asks for six, and the app says yes, because the number says eight. Nobody saves this sale, so the row is still eight in steps 2 and 27.
- The page sends "sold 3" and "new number 7". So the cure is one line in the server, and old pages can stay open during the release.
- The comparison: the same two cashiers, now with all four ways at the counter. "Seats" and not "tickets" are on the paper.
- New: why the UPDATE takes the newest row (step 10), the program that forgets the lock (13), each change raises the version, also a sale (14), what Mila sees after zero rows (15), 1,000 sales (18), a long job with "taken until", a key and a worker that is only slow (22), no number at all (25), the repair with a difference (27).
- "Three workers, five jobs" is now six jobs: 6 seconds and 2 seconds.
- A counter of views: the story allowed the loss. The test shows that plus one in the UPDATE costs nothing more, so the film says: do not lose it either.
- Words: "number" (only how many plants are left), "look" (the read of a number), "lock", "version", "sale", "job", "worker", "the page" (the app), "way one to four". Not used: window, picture, package, order of a customer, "the other one" for a console.
- The interactive box of the story is not made.

## For the drawer
- Oskar is `cu11-greenhouse` (he reads a phone): worried in step 1, calm in step 28. Mila, Anna, Ben and the person with the cap have no drawing yet: take them from the cast and keep them. Olivia was in dist-01 too, there at Fernpay. Here she works for Greenleaf.
- One large card "rose" is the picture of the film: steps 2, 3, 5, 8 to 18, 23, 24, 27, 28. It has a number in ink (committed) and a number in pencil (not committed), a lock in the colour of the console that holds it, and from step 14 a version. Draw it one time as a part.
- Two consoles: the first one on the left is Oskar, the second one on the right is Mila, always. A third one comes only in step 13 (the plain SELECT).
- State at each step: 5: 10, 7, 8. 8: 10, 7, 8. 9: 10, 7, 5. 10: 10, pencil 7, 7, 5. 11: 5, then 5, and two customers: 2. 12: 10, 7, 5. 13: 10, and at the end 8 (red). 14: 10 v1, 7 v2. 15: 7 v2, 5 v3. 16: 10, 7, 5. 17: 10, 7, 8. 23: 10 and 10, error, 13 and 7, 9 and 11; then 10 and 10 again, 9 and 11. 27: 8, minus 1, minus 3, 4; then a broken pot, 3. 28: 0, 10, 7, 5.
- Colours: red = a lost change, green = right, blue = the explained thing, yellow = UPDATE 0, 40001 and a deadlock (the database at work, no fault).
- Step 7: the four scenes come back as a small sign in the corner of steps 9, 12, 14 and 16. So draw them as one part with a number.
- Step 8 and 12: the same time line with the four marks look, calculate, lock, write. In step 12 the lock stands first.
- Step 18: do not draw 1,000 dots with no meaning. Twenty programs, one number, one pen that stays.
- Step 20 and 21: the same table jobs. In step 20 three hands at row 1. In step 21 the jump is a bow over the locked row.
- Step 22: the clock must go past 10:15 before the third worker takes the job. The log has 2 seconds in place of 15 minutes, so the picture is not a console.
- Step 23: in the log, the first console (Oskar) gets the error. Row 7 is the greenhouse, and row 8 is the market.
- Step 27: only the real database (rose, 8). The test with ten old days (101 of 200 wrong) is on the page and in the limits.
- Logs: step 2 `repair.log` 1. Step 5 `film.log` 1. Step 8 `film.log` 2. Step 9 `film.log` 3. Step 10 `film.log` 4. Step 11 `film.log` 6 and 7. Step 12 and 13 `film.log` 8 and 9. Step 14 and 15 `film.log` 10. Step 16 `film.log` 12. Step 17 `mysql.log` 1, 2, 3. Step 18 `load.log` 1 and 2, `limit.log` 1. Step 20 and 21 `load.log` 4 and `film.log` 15 and 16. Step 22 `film.log` 17 and 18. Step 23 `film.log` 13 and 14. Step 25 `load.log` 3 and `repair.log` 7. Step 27 `repair.log` 1, 4, 5, 6.
- "(the rose has 10 plants again, version 1)" in `film.log` is a reset of the test, and not an output of PostgreSQL.
- Typed commands: the SELECT of step 5, n - 3 in step 9, FOR UPDATE in step 12, SKIP LOCKED in step 21. All others appear.

## Check of the words
The writer read the script with the logs. Then a fresh reader: 28 findings. The date at the foot of the page is a setting for all pages, so it is not changed.

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 (two processors, 1 GB) and MySQL 8.4.13 (one processor) in Docker, 1 January 2027. Scripts and logs are in `brief/runs/txn-02/`.

| Fact | Log |
|---|---|
| Two full numbers: 8, with and with no transaction. The late UPDATE waits for the lock | `film.log`, 1, 2 |
| n - 3 and n - 2: 5. A SELECT in the middle reads 10. After ROLLBACK: 8 | `film.log`, 3, 4, 5 |
| Six of five: an error of CHECK with no condition, UPDATE 0 with it. Two times three of five: one gets UPDATE 0 | `film.log`, 6, 7 |
| FOR UPDATE: the second one waits and reads 7. A plain SELECT and another plant do not wait | `film.log`, 8 |
| One program with no lock at its read breaks it: 8 | `film.log`, 9 |
| Version: UPDATE 0, read again, 5 with version 3. Also in the same moment | `film.log`, 10, 11 |
| Repeatable Read: 40001, and the new try gives 5 | `film.log`, 12 |
| Deadlock: error after 1,003 ms, 40P01; 13 and 7; then 9 and 11. With one order: 9 and 11, no error | `film.log`, 13, 14 |
| SKIP LOCKED: jobs 1, 2, 3. A killed worker: job 1 is free again. Killed after the mail: the job runs again | `film.log`, 16, 19 |
| "Taken until": after the time, another worker takes the job. The slow one gets UPDATE 0. With a key, one mail | `film.log`, 17 |
| An open transaction with a locked job: 10,000 old rows of another table stay until COMMIT | `film.log`, 18 |
| MySQL 8.4, Repeatable Read: 8 with no error. n - 2 and FOR UPDATE: 5 | `mysql.log` |
| 1,000 sales, 20 programs, one plant, three tests: lost 944, 950, 949 with no cure, 0 with each way. 0.5 to 0.6 s, 4.4 to 4.7 s, 4.4 to 4.7 s, 4.4 to 4.5 s. Tries 3,150 to 3,366 for version and Repeatable Read, 85 at most for one sale | `load.log`, 1 |
| The same with 200 plants: lost 71, 62, 74; 0 with each way; all below 1 s | `load.log`, 2 |
| A counter: 1.0, 0.9, 0.8 s with the loss, and 1.0, 0.6, 0.7 s with plus one in the UPDATE | `load.log`, 3 |
| Six jobs of one second, three workers: 6.1 s and 18 mails, 6.1 s and 6 mails, 2.0 s and 6 mails, three tests | `load.log`, 4 |
| Ten old days: 180 of 2,033 sales met another one (plants with 270 to 330 sales). 101 of 200 plants wrong, all too high | `repair.log`, 2, 3 |
| Repair with a sale in the middle: the difference gives 4 (right), the full number gives 5 (4 is right). A second start changes 0 rows | `repair.log`, 4, 5 |
| The sum of 10 sales 0.05 ms, of 100,000 sales 6 ms (index), the number in the row 0.03 ms (the middle of three runs) | `repair.log`, 7 |
| A count by hand: with only the number, the next repair takes it away (5). With a row too, it stays (4) | `repair.log`, 6 |
| At most five tries, one plant: 411, 420, 400, 414, 401, 423 of 1,000 sales not done. With 200 plants: all done | `limit.log`, 1, 2 |
| `sum()` with FOR UPDATE is an error. A sum over rows that were read with SKIP LOCKED: 10 and not 20 | `limit.log`, 3 |
| The boxes of the page in one terminal, in zsh and in bash | `boxes.log`, `boxes-bash.log` |
| The lab tests with the solution: 10 of 10. Without it: 6 of 10 fail | `tests.log` |

Calculated: 2 of 20 minutes, one of ten; 1,000 : 20 = 50 sales stay; 3 x 9 = 27 and 2 x 10 = 20 dollars; 6 : 3 = 2 s; 10 - 4 + 3 = 9 and 10 + 4 - 3 = 11; 6 : 0.03 = 200 times.

Examples: Greenleaf, Oskar, Mila, all amounts, prices and times of the day; the 2 ms of work of each program; the ten old days come from `olddays.sql`, with sales by chance (the same in each start).

## From documentation, not measured here
| Fact | Source |
|---|---|
| Read Committed: an UPDATE waits, takes the newest row, and checks its WHERE again (the result is measured) | [PostgreSQL 18](https://www.postgresql.org/docs/18/transaction-iso.html) |
| PostgreSQL does not promise which transaction a deadlock ends; lock in one order; deadlock_timeout | [PostgreSQL 18](https://www.postgresql.org/docs/18/explicit-locking.html) |
| SKIP LOCKED is for tables that work like a queue; ORDER BY with FOR UPDATE can give an old order; NOWAIT | [PostgreSQL 18](https://www.postgresql.org/docs/18/sql-select.html) |
| The small lock of a foreign key waits for FOR UPDATE, and not for FOR NO KEY UPDATE (also measured for the old page) | [PostgreSQL 18](https://www.postgresql.org/docs/18/explicit-locking.html) |
| `tcp_keepalives_idle`: a dead computer is found later; the normal time of Linux is two hours | [PostgreSQL 18](https://www.postgresql.org/docs/18/runtime-config-connection.html) |
| `@Version` in JPA | [Jakarta Persistence 3.2](https://jakarta.ee/specifications/persistence/3.2/jakarta-persistence-spec-3.2) |

## To run
- A worker whose full computer dies. The order of a release with a new column.
- The Kotlin lines of part 3 as a program (the same idea in SQL runs in box 3). A real mail service with a key. A worker that moves its time forward.
- The boxes pasted into an open terminal. They ran as one file, in zsh and in bash.
- SQL Server and Oracle. Two kinds of plants in one sale.
- The voice of the film and of the diagram. The diagram has 8 steps now, and its old sound has 5.

## Added to the labs
`labs/sql/src/demo/kotlin/sfz/txn/l02/demo/Sales.kt` and `Jobs.kt`; `labs/sql/src/demo/resources/sfz/txn/l02/demo/greenleaf.sql`, `olddays.sql` and `consoles.sh`. The lab itself is not changed.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| console, row | known from sql-01, one sentence | 2 | 1 |
| UPDATE | known from sql-01, one sentence | 3 | 1 |
| lock | known from os-05, one sentence | 8 | 2 |
| transaction, COMMIT | known from sql-10 and txn-01, one sentence | 8 | 2 |
| snapshot, level, Read Committed | known from txn-01, one sentence | 10 | 3 |
| Repeatable Read, 40001, the loop | known from txn-01, short | 16 | 5 |
| deadlock, one order of locks | known from os-05, here with two rows | 23 | 7 |
| key against a second time | known from cache-08, one sentence | 22 | 6 |
| clean-up of old rows | known from txn-01, one sentence; the full topic is txn-04 | 22 | 6 |
| lost change (lost update) | new | 3, 5, 6 | 1 |
| the time between read and save | new | 4 | 1 |
| the lock comes too late | new | 8 | 2 |
| the database calculates | new | 9, 10 | 3 |
| a condition, and UPDATE 0 | new | 11 | 3 |
| lock before the read (FOR UPDATE) | new | 12, 13 | 4 |
| version | new | 14, 15 | 4 |
| one busy row or many rows | new | 18, 19 | 5 |
| job and worker | new | 20 | 6 |
| the next free job (SKIP LOCKED) | new | 21 | 6 |
| taken until a time | new | 22 | 6 |
| no number, only the sales | new; the rule over many rows is txn-03 | 25 | 8 |
| repair with a difference | new | 27 | 8 |
