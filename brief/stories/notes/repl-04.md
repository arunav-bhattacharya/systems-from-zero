# Notes: repl-04 "A copy is not a backup"

Film: "The copy deleted them too", 28 steps. Page: `brief/gen/repl04.py`, 8 parts. Person and developer: Mia.
The words are ready. The film is not drawn, and no voice is recorded.

## What changed against the story
- The table is `bank_accounts`, one row for each of the 40,000 shops, and not the shops. Measured: `DELETE FROM shops` fails, because payments and accounts point to them with a foreign key. Nothing points to a bank account.
- The fault has a real form: the command has two lines, and Mia runs only the first one. Most SQL editors run the marked text.
- Mia is on duty for repairs, so she may change the real database. Step 24 calls this a part of the fault, and takes the right away.
- The stake is new: at 18:00, a program sends each shop its money.
- The copy is empty after about 16 ms, and not 20. One new row needs about 2 ms. The flower shop of step 6 is a test row and goes away again.
- The night with the two main databases is an earlier event, in October. It is the reason why the team trusts the copy.
- The stored log is needed for a real reason: shop 12 changed its account at 10:15. With the backup alone, its money goes to the old account.
- Two shops typed their account again before the repair. So `INSERT 0 39998`, and not 40,000.
- A new step: one second after the mistake, the count is 0, and the restore begins again with the files. Too early can go on. Both are measured.
- On the test Mac, the restore of 1.5 GB and 356 MB of log needed less than 4 s. The 90 GB and the 70 minutes are an example: 15 min for the files are calculated, 5 min for the log and 50 min for the people are invented.
- "Saved" has five places and not three. `remote_apply` is only named: repl-03 has it with its price.
- A late copy has a step of its own (21), with its price.
- The comparison (steps 3 and 4) has about 8% of the words.
- The old parts about the replication slot and the cancelled report are out of the main text: the slot is in "deeper" and in the lab, the report is in repl-03.
- The interactive box of the story is not made.

## For the drawer
- Mia is `mia-office`, calm, on the sofa with the laptop. The colleague is only a speech bubble. In step 28 the same corner in the evening.
- One word, one thing: "main database", "copy" (only the database that follows), "backup" (the files of 02:00), "log", "stored log" (the pieces in the store), "store" (the computer), "restored database", "account" (a row of bank_accounts), "saved" (the answer of a COMMIT), "test database". "Photo" and "film" only in steps 3, 4 and one time in 15.
- Colours: red = the DELETE and its entry in the log, green = rows that are there, blue = the explained thing, grey = other people.
- The picture of the film is the log as a strip with boxes: steps 6, 7, 10, 11, 15, 16, 17, 18, 21, 22, 25. Draw it one time as a part, as in repl-03.
- Each console has its name in the head: "main database, real", "copy", "test on a laptop", "the new computer", "the store", "restored database", "late copy", "test database".
- Step 2: `film.log`, 5. Step 5: `film.log`, 1, and `size.log`, 1. Step 6: `film.log`, 2 and `speed.log`, 1 and 2.
- Step 8: `speed.log`, 4. Three tests for each row, and ten for the row that looks at the copy without a wait. Step 9: `speed.log`, 3.
- Steps 10 to 12: `promote.log`. 9002 is missing on the new one. 9035 and 9036 are the two repaired payments.
- Step 12: in the test, the old database was locked out with its access list. Draw a gate before the computer.
- Step 14: `film.log`, 8, account `DE9502800012`. Step 17: `film.log`, 9, account `DE9900000012`.
- Step 16: `film.log`, 7. Transaction 811, COMMIT 14:31:08.124922.
- Step 18: `film.log`, 11 and 12. Step 19: part 10. Step 21: part 5b. Step 22: part 13 and the check in part 3.
- Step 20: the three short times are measured, the time line of the afternoon is an example. Mark it so.
- Step 23: part 14 and 14b. Step 24: parts 16, 19 and 15. Step 28: parts 18 and 19.
- The note of the Monday program in step 22 is an example.
- Typed commands: step 2 the DELETE, step 5 `pg_basebackup`, step 10 `pg_promote()`, step 23 `BEGIN` and the DELETE. All others appear.
- Names with an underscore, WAL and PITR are never spoken.

## Check of the words
Fresh reader: 31 findings, 31 repaired (1 January 2027).

## Measured
On the Mac (Apple M2 Max), PostgreSQL 18.7 in Docker, one processor and 700 MB for each database (1.5 GB in `size.sh`), 1 January 2027. Scripts and logs are in `brief/runs/repl-04/`. `film.sh` and `promote.sh` run with the clock of the story: `clock.py` gives PostgreSQL a clock that is set to another day. `down.sh` takes all away.

| Fact | Log |
|---|---|
| `DELETE 40000` on main, and 0 rows on the copy | `film.log`, 5 |
| A new row on the copy: 1.6 to 2.6 ms, and 25.0 ms for the first one. 40,000 deletes: 14.7 to 18.0 ms after the COMMIT | `speed.log`, 1, 2 |
| A payment: off 0.04 to 0.05, local 0.16, remote_write 0.18 to 0.19, on with the copy 0.24, remote_apply 0.24 to 0.25 ms | `speed.log`, 3 |
| Lost payments after a kill: off 767, 1,863, 3,694; disk of main 0, 0, 0; seen on the copy, ten tests, 1, 3, 1, 2, 0, 1, 2, 0, 4, 4; disk of the copy 0, 0, 0 | `speed.log`, 4 |
| The chosen time is after the last COMMIT in the store: FATAL | `checks.log`, 1 |
| After the resume, the restored database writes its own log into the same store; not with `archive_mode = off` | `checks.log`, 2, 3 |
| The store is closed: `failed_count` 12, and 6 pieces wait on main | `checks.log`, 4 |
| `pg_promote()` 104 ms, the next payment 1.8 ms | `promote.log`, 2 |
| Two main databases: 9034 two times, 9002 only on the old one | `promote.log`, 3, 4 |
| `pg_rewind`: 0.3 s, and the old one follows the new one | `promote.log`, 6 |
| Only the backup: 40,000 accounts, shop 12 with the old one | `film.log`, 8 |
| Up to 14:31:07: 40,000, stops before transaction 811 | `film.log`, 9 |
| Up to 14:31:09: 0. Up to 14:00:00, then further to 14:31:07 with no new start | `film.log`, 11, 12 |
| 39,998 rows go back, the payments since then stay | `film.log`, 10 |
| Late copy, one hour: 40,000 after nine minutes, and after the pause also at 16:01 | `film.log`, 5b, 12b |
| A piece away: `pg_verifybackup` is fine, the restore ends with FATAL | `film.log`, 3, 13; `boxes.log`, 7 |
| BEGIN, 40000, ROLLBACK; lock timeout of a second program | `film.log`, 14, 14b |
| Foreign key, read-only login, trigger (TRUNCATE goes around it), script with a count | `film.log`, 15, 16, 17, 19 |
| 1.5 GB: copy 3.2 s, backup 1.6 s, restore 1.2 s, 356 MB of log 1.9 s, rows 0.3 s. Incremental backup: 139 MB | `size.log` |
| The boxes of the page, in one console | `boxes.log` |
| The lab tests with the solution: 27 of 27. Without it: 27 of 27 fail | `tests.log` |

Calculated: 90,000 : 100 = 900 s = 15 min; 1,000 : 20 = 50 payments; 14:31 to 15:41 = 70 min; 40,000 - 2 = 39,998; 14:31:08 - 1 s.

Examples: 90 GB, 100 MB in a second, 5 minutes for the log, all times of people, all names, amounts and account numbers.

## From documentation, not measured
| Fact | Source |
|---|---|
| `remote_write`: a payment is lost if main is gone and the computer of the copy loses power before it writes to its disk | [PostgreSQL 18, WAL settings](https://www.postgresql.org/docs/18/runtime-config-wal.html) |
| Patroni: `ttl` 30 s, `loop_wait` 10 s | [Patroni](https://patroni.github.io/latest/dynamic_configuration.html) |
| Amazon RDS: a new instance beside the old one, the log every five minutes | [RDS](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) |
| `ANY 1 (...)`, replication slots and `max_slot_wal_keep_size` | [PostgreSQL 18, replication settings](https://www.postgresql.org/docs/18/runtime-config-replication.html) |
| `pg_rewind` needs checksums or `wal_log_hints = on`; `initdb` of 18 switches checksums on | [PostgreSQL 18, pg_rewind](https://www.postgresql.org/docs/18/app-pgrewind.html) |
| `ON DELETE CASCADE` | [PostgreSQL 18, constraints](https://www.postgresql.org/docs/18/ddl-constraints.html) |

## To run
- A real loss of power, a real second computer with a network, and Patroni. None of them ran.
- The voice of the film and of the diagram. The page has the sound of the older diagram with 6 steps, and the new one has 8.

## Changed in the lab
`labs/env/postgres-ha/restore-start.sh`: the restored database pauses at the target and does not become a main database, and it begins again with the backup when `TARGET_TIME` changes. One comment in `labs/env/postgres-ha.yml`.

## Concepts
| Concept | Kind | Step of the film | Part of the page |
|---|---|---|---|
| main database and copy | known from repl-01 | 2, 5 | 1 |
| WHERE | known from sql-01 | 2 | 1 |
| log of the database | known from store-06 | 6 | 1, 2 |
| transaction, COMMIT, ROLLBACK | known from sql-10 | 7, 23 | 3, 8 |
| foreign key | known from sql-02 | 24 | 8 |
| late copy (`recovery_min_apply_delay`) | known from repl-03, new use | 21 | 7 |
| copy for a broken computer (standby) | new | 5, 6 | 2 |
| five places of "saved" (synchronous_commit) | new, two places known from repl-01 | 7, 8, 9 | 3 |
| the copy takes over (failover) | known from repl-01, here with the command | 10 | 4 |
| lock the old one out (fencing) | known from repl-01, here with the harm | 11, 12 | 4 |
| backup (base backup) | new | 4, 14 | 5 |
| stored log (WAL archive) | new | 4, 15 | 5 |
| the second of a mistake | new | 16 | 5 |
| back to a point in time (PITR) | new | 17, 18 | 6 |
| only the lost rows go back | new | 19 | 6 |
| how long, how much (RTO, RPO) | new | 20 | 7 |
| test of the backup | new | 22 | 7 |
| look at the number before COMMIT, read-only login, script with a count | new | 23, 24 | 8 |
