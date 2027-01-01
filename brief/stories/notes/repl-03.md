# Notes: repl-03 "A copy that is behind"

Film: "50 dollars, and the page says zero", 27 steps. Page: `brief/gen/repl03.py`, 8 parts. Person: Ivo. Developer: Rosa.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The "first database" has the name "main database" in film and page: "first" also means the first look and the first idea.
- The word "late" is out. A copy is "behind", and an answer is "old".
- The cause at five in the afternoon is a report on copy A. Measured: a report of 6 s held a payment for 3.6 s, and a long one held them for 30 s, until PostgreSQL stopped it. The large change (2,000,000 rows) gave only 0.3 to 2 s.
- The normal gap is about 6 ms on this Mac (the watcher asks every 5 ms), and not 20 ms.
- A third simple idea is new: the payment waits for the copy (`remote_apply`).
- "Never go back" has a person of its own: the wife of Ivo, who paid nothing and so has no token.
- The refund with no payment needs two main databases. In one log it did not happen, also with a copy 3 s behind. Both were run in PostgreSQL. `AnomaliesDemo` stays in the boxes of parts 6 and 7.
- The harm gets repaired: Rosa searches for all double payments, Cityline asks, and the refund is a new row.
- `now() - pg_last_xact_replay_timestamp()` is shown as a trap, and not as the tool. The cure is a heartbeat.
- The token is `pg_current_wal_insert_lsn()` after the COMMIT, as in the documentation of PostgreSQL 19.
- WAIT FOR LSN is in PostgreSQL 19.0 (19 November 2026). The film names it in one sentence. It did not run: see "To run".
- The comparison (steps 6 and 7) has about 7% of the words, and not 10%, because the real work needs the rest.
- The interactive box of the story is not made.

## For the drawer
- Ivo is `cu8-platform`. The panel: two station clocks. In step 27, the right clock turns from 38 to 41, and the ticket gets green.
- One word, one thing: "main database", "copy A", "copy B", "log", "position", "token", "look" (a person opens the page), "behind" (only a copy), "old" (only an answer).
- Colours: blue = the payment of Ivo and its position 41, green = the right balance, red = an old balance, grey = other people.
- The picture of the film is the log as a row of numbered boxes, with a mark at each copy: steps 4, 5, 10, 12, 13, 17, 18, 19, 20, 22, 24. Draw it one time as a part.
- Each console has its name in the head: "main database", "copy A", "test on a laptop".
- Step 2: rows from `film.log`, part 1. The times are the times of the story.
- Step 3: 4,659, 462 and 4,864 from `extra.log`, part 5. 8 clients pay, and 16 read.
- Step 8 to 10: `film.log`, part 4. In step 9, main answers 50 and copy A 0, then 50. In step 10: 0/16742E90 and 0/16742E68. Mark the last two signs.
- Step 11: `film.log`, parts 6 and 6b: 1.1, 11.2, both positions 0/167430D8, heartbeat 1.0 and 4.0.
- Step 12 and 13: `extra.log`, parts 1, 2, 3 and 3b. "Clean up" is the command VACUUM. Write this word small at the broom.
- Step 19: here copy B is the slow one. In steps 8 to 18, it was copy A.
- Step 15: `extra.log`, part 4. Show a small card "limit: off" beside the report.
- Step 16: 2 ms and 3 ms are the middle values of part 6. The payment beside the report: 19.7 s. The two settings are `synchronous_standby_names = 'copy_a'` and `synchronous_commit = remote_apply`.
- Step 18: `page.log`. The code is `page()` of `Page.java`, shorter. The card of PostgreSQL 19 needs the words "from its documentation".
- Step 19: `film.log`, part 9. Step 21: part 10. Step 22: part 10b.
- Step 21: the two small logs must look like two logs: two colours of paper.
- Step 23: `checks.log`, part 11. The refund is a row in the table refunds (payment 9002, 50), and the two payments stay.
- Typed commands: step 2 the SELECT, step 8 the delay, step 9 the look, step 10 the position. All others appear.
- LSN, WAL and the names with an underscore are never spoken.

## Check of the words
Fresh reader: 30 findings, 30 repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker, one processor and 700 MB for each database, 1 January 2027. Scripts and logs are in `brief/runs/repl-03/`: `up.sh`, then `film.sh`, `extra.sh`, `Page.java`, and `checks.sh` on a fresh set; `down.sh` takes all away.

| Fact | Log |
|---|---|
| The copy refuses a change; both copies are `async` | `film.log`, 2 |
| Delay of 3 s: paid, after 1 s the copy says 0 with received = token and replayed 40 bytes lower; later 50 | `film.log`, 4, 5 |
| The trap: 1.1 s, then 11.2 s with equal positions. Heartbeat: 1.0 s, and 4.0 s with the delay | `film.log`, 6, 6b |
| `synchronous_commit = off`: the written position is 192 bytes before the end of the log. Normal: equal | `film.log`, 7 |
| Two copies: 50, 0, 50, 0 | `film.log`, 9 |
| Two logs: refund with no payment. One log: never | `film.log`, 10, 10b |
| The search finds the cards 7 and 88; the refund is a row in refunds | `checks.log`, 11 |
| Payments from copy A and refunds from copy B, both at the token: only the refund | `checks.log`, 1 |
| Two queries on one copy: READ COMMITTED 0 payments and 1 refund, REPEATABLE READ 0 and 0 | `checks.log`, 2 |
| Main answers: the position from before the read is too low when somebody pays in between | `checks.log`, 3 |
| Two main databases: 1.5 s after the payment only the refund, 4.8 s both | `checks.log`, 4 |
| `ALTER SYSTEM RESET ALL` on a copy empties `primary_conninfo`, and a new payment does not come | `checks.log`, 12 |
| Quiet: middle 5.7 ms, longest 15 ms of 400 payments | `extra.log`, 1 |
| 2,000,000 rows in one UPDATE: longest 291, 1,652 and 2,036 ms | `extra.log`, 2 |
| Report of 60 s: longest 30.2 s on copy A, 11 ms on copy B, and the report ends with an error. Report of 6 s: 3.6 s | `extra.log`, 3, 3b |
| `hot_standby_feedback = on`: longest 12 ms, and old versions stay on main | `extra.log`, 3c |
| Limit off (-1), report of 80 s: after 61 s still 0, after 90 s 50 | `extra.log`, 4 |
| Payments in a second: 4,659 alone, 462 with readers on main, 4,864 with readers on copy A (one run each) | `extra.log`, 5 |
| A payment: 2.1 to 2.2 ms, with remote_apply 3.0 to 3.2 ms. Beside a report of 20 s: 19.7 s. Copy off: waits until it is stopped (here after 10 s) | `extra.log`, 6, 6b, 6c |
| The token with a limit of 200 ms: 0 old balances in 12,000 payments. 3 s behind: 1,000 of 1,000 old with no token | `page.log` |
| 11 of 10,000 quiet tokens lie 24 bytes behind the payment, at the start of a block of the log, and run into the limit | `page.log` |
| The boxes of the page, in one console; boxes 1 to 5 and 8 also pasted into an interactive zsh | `boxes.log` |
| AnomaliesDemo, seven calls | `demos.log` |
| The lab tests with the solution: 18 of 18. Without it: 14 of 18 fail | `tests.log` |

Found on the way: `ALTER SYSTEM RESET ALL` on a copy also removes `primary_conninfo`, and the copy gets nothing any more. The page warns.

Calculated: 41 - 38 = 3; 0x90 - 0x68 = 40 bytes; 17:05:50 - 17:05:10 = 40 s.

Examples: twenty pages for each payment, two million cards, the limit of 200 ms and the pause of 10 ms, all names and amounts.

## From documentation, not measured
| Fact | Source |
|---|---|
| `WAIT FOR LSN 'lsn' WITH (TIMEOUT, NO_THROW, MODE)`, answers success, timeout, not in recovery; new in 19 | [PostgreSQL 19, WAIT](https://www.postgresql.org/docs/19/sql-wait.html) |
| PostgreSQL 19.0: 19 November 2026 | [Versioning policy](https://www.postgresql.org/support/versioning/) |
| `max_standby_streaming_delay`: 30 s, and -1 waits for ever | [PostgreSQL 18, replication settings](https://www.postgresql.org/docs/18/runtime-config-replication.html) |
| The levels of `synchronous_commit` | [PostgreSQL 18, WAL settings](https://www.postgresql.org/docs/18/runtime-config-wal.html) |
| `WAIT_FOR_EXECUTED_GTID_SET`; the four promises of MongoDB | from the older page: [MySQL](https://dev.mysql.com/doc/refman/8.4/en/gtid-functions.html), [MongoDB](https://www.mongodb.com/docs/manual/core/read-isolation-consistency-recency/) |

## To run
- Done on 1 January 2027 (the owner said yes to the download): `WAIT FOR LSN` ran with `postgres:19` (19.0), see `wait19.sh` and `wait19.log`. All answers are as in the documentation. The page says so. The film still says "from its documentation", which stays true.
- The voice of the film and of the diagram. The page has the sound of the older diagram with 4 steps, and the new one has 8.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| one writer, many copies | known from repl-01 | 3 | 1 |
| load balancer | known from net-12 | 3 | 1 |
| log of the database, position in it (LSN) | known from store-06 | 4, 10 | 1, 2 |
| "saved" before the copy has it (asynchronous) | known from repl-01 | 5 | 1 |
| idempotency key | known from cache-08 | 23 | 8 |
| old version of a row, clean-up (VACUUM) | one sentence here, txn-04 builds it up | 13 | 3 |
| copy that is behind (replication lag) | new | 4, 8, 9 | 1, 2 |
| received and made (replayed) | new | 8, 10 | 2 |
| age of the last change, heartbeat | new | 11 | 3 |
| a report holds the copy | new | 13 | 3 |
| the payment waits for the copy (remote_apply) | new here, goes on in repl-04 | 16 | 4 |
| token | new | 17, 18 | 5 |
| limit for the wait, and a way out | new | 18 | 5 |
| read your writes | new | 9, 17, 20 | 5, 6 |
| monotonic reads | new | 19, 20 | 6 |
| consistent prefix | new | 21, 22 | 7 |
