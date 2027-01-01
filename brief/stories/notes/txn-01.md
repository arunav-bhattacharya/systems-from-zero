# Notes: txn-01 "Transactions and their levels"

Film: "The sum is wrong only at night", 28 steps. Page: `brief/gen/txn01.py`, 8 parts. Person and developer: Grace. Customer: Ivy, with a main account and savings.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- Why many queries: the report prints a page for each account, so it has one query for each account. One `SELECT sum(balance)` was always right in the test, and the film says so.
- Why only at night: Fernpay starts the planned transfers at two, at the same time as the report. In the morning, no transfer runs. The opening says "on many nights", because 37 of 100 nights were right by luck.
- The order of the accounts gives the gap: first all main accounts, then all savings, 2 ms for each one. So two seconds lie between the two accounts of each customer. The seconds 02:00:01 and 02:00:04 of the story are gone.
- The sums at noon (99,970, 100,010, 99,985) were invented. Now: 99,955, 99,970, 100,010, the first three nights of the log.
- One comparison: the two rooms with boxes and the photo. The football change is gone, because it says nothing about two reads. The helper with the boxes now also gives the need for all or nothing.
- "Transaction" and not "package"; "snapshot" and "photo" (only in steps 6, 7, 12 and in pictures) and not "picture"; "console" and not "window".
- New: both directions (80 and 120), the snapshot comes with the first query, who takes the minus back, the price (old versions), a lost change, the order in the transaction and the call after COMMIT, and the repair of the old nights from the bookings.
- The rule over two rows: at least 50 dollars in both accounts together. The lab keeps its older rule (not below zero together, in cents).
- The interactive box of the story is not made.
- The last sentence of step 1 names the topic, "Your tool is a transaction". Step 9 explains the word.

## For the drawer
- Grace is `grace-office`: worried in step 1, calm in step 28. Ivy is a customer and has no drawing yet: take one person from the cast and keep this one.
- The panel of step 1: the two rooms from the front, as in step 6. In step 6 and 7 two boxes move, because one box is 10 dollars: 5 + 3 = 8 and 50 + 30 = 80.
- One word, one thing: "account" (a row), "balance" (its number), "sum" (the result of the report), "transfer" (20 dollars from one account to another), "change" (one UPDATE), "query" (a SELECT), "snapshot", "photo" (only the comparison), "level" (only the isolation level), "first console", "second console", "try", "order" (for the bank, number 7001), "booking".
- Two cards, main and savings, always main on the left. They are the picture of the film: steps 4, 5, 8 to 13, 15 to 19, 22, 23, 24, 28. Draw them one time as a part, with a number in ink (committed) and a number in pencil (not committed).
- Two consoles: the first one on the left, the second one on the right, always. In steps 4, 5, 12 and 13 the first one is the report and the second one is Ivy. In step 11 the first one is another program. In steps 8 to 10 only the first one is there, and it plays the transfer.
- Colours: red = a wrong sum or lost money, green = right, blue = the explained thing, grey = old versions and dead programs. A `40001` is not red like a fault: it is the cure at work. Use yellow.
- State at each step: 4 begins 50/50, ends 70/30. 5 begins 50/50, ends 30/70. 8 begins 50/50, ends 50/30 (80, lost). 9 begins 50/50, crash, 50/50, then 70/30. 10: 50/50, crash, 50/50. 11: 50/50, then 70/30. 12 and 13: 50/50, then 70/30. 15: 50/50, refused, then 30 in savings and 80 in main. 16: 50/50, then 70/30. 17: main 50, 70, 40; and 50, 70. 18: 10/10. 19: 10/50. 22 and 23: 50/50, at the end 30/30.
- Logs: step 3 `nights.log` 1 and 2. Steps 4 and 5 `film.log` 1 and 2. Step 8 `film.log` 3. Step 9 `film.log` 4 and 1. Step 10 `film.log` 5. Step 11 `film.log` 6. Step 12 `film.log` 7. Step 13 `film.log` 8 and 9. Step 14 `nights.log` 2 and `film.log` 15. Step 15 `film.log` 10. Step 16 `film.log` 5. Step 17 `film.log` 12. Step 18 and 19 `film.log` 13. Step 20 `film.log` 6, 7, 8, 12, 13, 14. Step 21 to 23 `refused.log`. Step 25 `extra.log`. Step 27 `nights.log` 3, 4, 5.
- In `film.log`, the line "(both accounts of Ivy have 50 dollars again)" is a reset of the test, and not an output of PostgreSQL.
- Steps 8 and 9 are a play by hand. The planned transfers of Fernpay were transactions from the start, as step 12 says.
- Step 19: two arrows that cross, because each payment read what the other one changed.
- Step 22: two payments of 20 dollars at the same moment: the card pays from main, and the phone pays from savings.
- Step 14: a sheet of 100 squares, 33 with an arrow down, 30 with an arrow up, 37 green. In the limits: about one of three is right by luck.
- Step 15: the rule of the table was there from the start. Step 27: the bookings too, so show them small and grey at the transfer in step 12 (in the code of the planned transfers).
- Typed commands: the two SELECT of step 4, BEGIN and COMMIT in step 9, and the BEGIN of step 13. All others appear.

## Check of the words
The writer read the script as a beginner and as an engineer with the logs beside it. Then a fresh reader: 20 findings. 19 are repaired. The date at the foot of the page comes from `CHECKED` in `site/build.py` for all lessons, so it is not changed here.

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker, two processors and 1 GB, 1 January 2027. Scripts and logs are in `brief/runs/txn-01/`. The programs are in `labs/sql/src/demo/kotlin/sfz/txn/l01/demo`, and the two consoles are `consoles.sh` beside `fernpay.sql` in the folder `resources` there.

| Fact | Log |
|---|---|
| Two reads with a transfer between them: 80, and 120 in the other direction | `film.log`, 1, 2 |
| Killed between the two changes: 80 with no BEGIN, 100 with it | `film.log`, 3, 4 |
| The database killed in the middle, with the change on the disk: 50 and 50. Killed after COMMIT: 70 and 30 | `film.log`, 5 |
| No change is seen before COMMIT, also not at Read Uncommitted | `film.log`, 6 |
| BEGIN at the normal level: 80 again. Repeatable Read: 100. The snapshot comes with the first query | `film.log`, 7, 8, 9 |
| CHECK refuses -10. Minus 20 and plus 30 are saved, sum 110 | `film.log`, 10 |
| After an error, COMMIT answers ROLLBACK | `film.log`, 11 |
| Lost change: 40 at Read Committed, 40001 at the two others | `film.log`, 12 |
| Two payments of 40: 20 are left at Read Committed and Repeatable Read; 40001 at Serializable, and the new try reads 60 | `film.log`, 13 |
| New rows: seen at Read Committed, not at Repeatable Read | `film.log`, 14 |
| 10,000 old versions cannot be removed while a transaction at Repeatable Read is open | `film.log`, 15 |
| Ten mornings: all right. 100 nights: 63 wrong at Read Committed (33 too low, 30 too high), 0 at Repeatable Read | `nights.log`, 1, 2 |
| 177 transfers with two bookings each, all make 0. 2,000 balances equal their bookings. All 110 reports repaired to 100,000 | `nights.log`, 3, 4 |
| A night with 99,980: customer 801 had 30 in the report, and 50 at two | `nights.log`, 5 |
| Serializable, 8 programs, 8,000 payments: 223, 99 and 68 refused with 1,000 customers, all done; 2,025, 2,062 and 2,130 with 10 customers, and 40, 23 and 34 not done after five tries | `refused.log` |
| The call to the bank inside: 2 calls, 40 dollars. After COMMIT with a number: 2 calls, 20 dollars | `refused.log` |
| 2,000 sums in one query, while 94,270 transfers run: all 100,000. 2,000 times plus 20 and minus 10 in the UPDATE: exactly 20,050 | `extra.log` |
| A cursor at Read Committed gives both rows from one snapshot | `boxes.log`, 7 |
| The boxes of the page in one terminal, in zsh and in bash, and pasted into an interactive zsh | `boxes.log` |
| The lab tests with the solution: 10 of 10. Without it: 7 of 10 fail | `tests.log` |

Calculated: 2,000 x 50 = 100,000; 2,000 x 2 ms = 4 s; 1,000 x 2 ms = 2 s between the two accounts of a customer; 50 + 20 - 10 = 60; 100 - 40 - 40 = 20; 3 of 100 and one of four (25 to 27 of 100) from `refused.log`.

Examples: Fernpay, Ivy, the thousand customers, all amounts, the planned transfers at two, the order 7001, the transfer 311. The time of a report (4 s) comes from the fixed 2 ms for each account, so it does not compare the two levels.

## From documentation, not measured
| Fact | Source |
|---|---|
| A transaction at Repeatable Read that only reads is never refused; the snapshot comes with the first query; Read Uncommitted works like Read Committed | [PostgreSQL 18](https://www.postgresql.org/docs/18/transaction-iso.html) |
| With synchronous_commit off, the last transactions can be lost, and never half | [PostgreSQL 18](https://www.postgresql.org/docs/18/wal-async-commit.html) |
| MySQL InnoDB: an UPDATE at Repeatable Read also works on rows that changed after the snapshot | [MySQL 8.4](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html) |
| Oracle: Read Committed and Serializable; Serializable sees only what was committed when the transaction began | [Oracle 19c](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html) |
| SQL Server: Read Committed with locks, and new rows at Repeatable Read | [SQL Server](https://learn.microsoft.com/en-us/sql/t-sql/statements/set-transaction-isolation-level-transact-sql) |
| Two payments on different rows pass at Serializable of Oracle. A lost change passes at Repeatable Read of MySQL | [Hermitage](https://github.com/ept/hermitage) |

## To run
- Two programs that read the same open order, and a bank that says no (page, part 6, described). MySQL, Oracle and SQL Server. A loss of power. A lost answer to COMMIT (the page describes it, and the bank demo plays a lost answer of the bank).
- The code 40P01 in the loop. The lab tests check it, the demo does not.
- The voice of the film and of the diagram. The diagram has 8 steps now, and its old sound has 6.

## Added to the labs
`labs/sql/src/demo/kotlin/sfz/txn/l01/demo/Report.kt` and `Refused.kt`, `labs/sql/src/demo/resources/sfz/txn/l01/demo/fernpay.sql` and `consoles.sh`.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| account, row, balance | known from sql-01, one sentence | 2 | 1 |
| sum in one query | known from sql-04, one sentence | 2, 25 | 1, 7 |
| console | known from sql-01, one sentence | 4 | 1 |
| BEGIN and COMMIT | known from sql-10, built up again in short | 9 | 2 |
| log after a crash | known from store-06, one sentence | 10 | 2 |
| rule of a table (CHECK, UNIQUE) | known from sql-02, one sentence | 15 | 2, 4 |
| old versions of rows | known from repl-03, named for txn-04 | 14 | 3 |
| key against a second payment | known from cache-08, one sentence | 10, 23 | 2, 6 |
| two reads at two moments | new | 4, 5, 6 | 1 |
| all or nothing (atomic) | new | 8, 9, 10 | 2 |
| no change is seen before COMMIT | new | 11 | 2 |
| snapshot for each query (Read Committed) | new | 12 | 3 |
| one snapshot for all (Repeatable Read) | new | 13, 14 | 3 |
| four promises (ACID) | new | 15, 16 | 4 |
| lost change | new here in short, the full topic is in txn-02 | 17 | 5 |
| a rule over two rows | new here in short, the full topic is in txn-03 | 18 | 5 |
| as if one after the other (Serializable) | new | 19 | 5 |
| the same name in other databases | new | 20 | 7 |
| begin a refused transaction again | new | 21 | 6 |
| the call after COMMIT, with an order | new here in short | 22, 23 | 6 |
| repair of old reports from the bookings | new | 27 | 8 |

- The table of step 20: all 12 cells ran at each level with PostgreSQL 18.7, see `brief/runs/txn-01/levels.sh` and `levels.log` (1 January 2027). Each cell is as in the film.
