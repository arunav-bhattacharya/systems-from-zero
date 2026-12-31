# txn-07 Two-phase commit

## Measured
On a Mac (Apple silicon, Docker, PostgreSQL 18.7), December 2026. The scripts and logs are in `brief/runs/txn-07/`.

| Fact | Log |
|---|---|
| `PlainPayment`: wallets committed, payouts failed with 57P01, `w-17` 7000, `m-cafe` 0 | `payments.log`, `demo-plain.log` |
| No `BEGIN`: after a stop between two changes, 9000 and 5000. With `BEGIN`: 10000 and 5000 | `film-one.log` |
| Before the commit, the second console reads 10000 and 5000. After it, 9000 and 6000 | `film-one.log` |
| `docker compose kill db` right after the commit: the change is there, the server log says "automatic recovery in progress" | `film-one.log` |
| One transaction with two changes is three records in the write-ahead log: 72, 72 and 34 bytes. The last one is `COMMIT` | `film-one.log` |
| The second payment on a locked wallet waits until the first one commits, and then the wallet reads 6500 | `film-one.log` |
| `max_prepared_transactions` is 0: "prepared transactions are disabled" | `film-two.log` |
| After phase one: `w-17` reads 10000, `pg_prepared_xacts` has two rows, also after a restart | `film-two.log` |
| The next payment waits 10.2 s with `lock_timeout = '10s'`, and then it fails | `film-two.log` |
| `PREPARE` is a record of 301 bytes with the id in it, `COMMIT_PREPARED` one of 42 bytes; the locks of a prepared change have no pid; blocker `{0}` | `extra.log` |
| An error stops the full transaction: `COMMIT` answers `ROLLBACK`. A statement with no `BEGIN` is final at once | `extra.log` |
| A prepare took 0.6 to 2.2 ms and a commit 0.8 to 1.1 ms (three small payments) | `film-two.log` |
| `XaDemo`, and 10 of 10 tests of the lab with the reference answer, with a crash after prepare, after the line, and after the first commit | `demo-xa.log`, `tests.log` |
| Each box of the page, typed as a reader does | `page.log` |

## From documentation
- Each record of the write-ahead log has a CRC-32C check: https://www.postgresql.org/docs/18/wal-reliability.html
- `synchronous_commit = off`: the newest transactions can be lost, the data stays consistent: https://www.postgresql.org/docs/18/wal-async-commit.html
- Less than 200 bytes for an id, not for applications, VACUUM: https://www.postgresql.org/docs/18/sql-prepare-transaction.html
- Default 0, a start of the server, at least `max_connections`: https://www.postgresql.org/docs/18/runtime-config-resource.html
- No `BEGIN`: https://www.postgresql.org/docs/18/tutorial-transactions.html
- Narayana keeps its log in the folder `ObjectStore`, and a store in a database through JDBC exists: https://quarkus.io/guides/transaction
- Google Spanner: "Life of Spanner Reads and Writes" (Google Cloud docs), read in December 2026. Percolator: Peng and Dabek, OSDI 2010.

## To run
Nothing.

## Changed against the plan
- 29 steps in place of 17. New steps: what the payment needs, two changes, transaction, commit, crash, log, lock, two databases, prepared, coordinator, a crash at each place, the map, the café again.
- The figures of the commands, of the `Xid` and of Percolator are out: two are tables or text now, and the film shows the first one.

## For the drawer
- The consoles leave out some output lines (`BEGIN`, `UPDATE 1`, `(2 rows)`) where the window has no room. No line is invented.
- "Nothing is written" in payouts (step 17): a refused change is not in the log of the database. "The account is closed" is a rule of the story; the lab gets its no from a double entry.
- Violet = prepared, green = final, clay = wrong. A lock is violet, an open lock is green.

## Concepts
| Concept | Known from, or new | Step of the film | Part of the page |
|---|---|---|---|
| database, table, row | known (sql-01) | reminder in 6 | 1 |
| payment service | new | 2 | 1 |
| log of a program | new | 2 | 1 |
| console (psql) | known (sql-01) | reminder in 7 | 1 |
| cents as whole numbers | new | 7 | 1 |
| transaction, BEGIN | new here from the ground (txn-01 goes deeper) | 6, 7 | 2 |
| commit | new here from the ground | 2 (one sentence), 8 | 2 |
| roll back | new here from the ground | 8 | 2 |
| memory and disk | new here from the ground | 9 | 3 |
| crash | new here from the ground | 9 | 3 |
| container | known (the set-up page) | reminder in 9 | 3 |
| log of a database (write-ahead log) | new here from the ground (store-05 goes deeper) | 10 | 3 |
| lock on a row | new here from the ground (txn-05 goes deeper) | 11 | 3 |
| prepared change | new | 13 | 4, 5 |
| coordinator | new | 14 | 4 |
| log of the coordinator, commit point | new | 14, 16 | 4 |
| phase one, phase two | new | 15, 16 | 4 |
| PREPARE TRANSACTION, COMMIT PREPARED | new | 18, 19 | 5 |
| in doubt | new | 22 | 6 |
| lock timeout | new | 23 | 6 |
| recovery | new | 21, 24 | 6 |
| transaction manager, XA | new | 26 | 7 |
| saga | new | 27 | 8 |

## Film
- The camera goes into wallets (steps 5, 12, 15) and into the log of the coordinator (steps 14, 16).
- Typed commands: 2.5, 7.2, 8.6, 9.5, 9.6, 18.5, 19.2.
