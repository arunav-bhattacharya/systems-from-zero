# sql-10 SQL from the JVM: JDBC, pools, batching and migrations (format 2)

Generator: `brief/gen/sql10.py`. Record: `content/lessons/sql-10.json`. Old record: format 1, 5 sections, an opening,
a closing, an aside, a stepper, a figure, flashcards, about 9,000 words. No video.

## What changed

- 6 parts, 2,130 words of prose (337, 351, 349, 346, 365, 382). The old section 4 (batches and N+1) is two parts:
  batches (index 3) and N+1 with the ORM (index 4). Part 4 has no try box: its numbers come from the `Batching` box.
- New keys: `format`, `before` (found-02, sql-08), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `aside`, `flashcards`, the stepper.
- `compare` is a table of the four insert ways (measured). The old Oracle-driver compare is gone (no run, no source now).
- The worked example is now the N+1 fix (counts from the demo, code from the lab answer). The old 50,000-row importer
  was never run, so it went out. The drill answer is the lab answer file `PaymentLoader.kt` (read by `kt()`).
- No lab code, test, solution or demo changed. `V2__add_paid_at.sql` was edited for the try-box run and put back
  (`cmp` with a copy: same bytes).
- Minutes: 65, an estimate: prose 16, try boxes 22, lab 15, quiz 5, drill 5.

## Analogy

The post office clerk who serves one customer at a time (found-02): one connection is one clerk at a window with one
server process behind it. Same idea as the course picture (one server that serves requests in order). Pool = windows
kept open, batch = a stack of forms, leak = a window left reserved. Breaks at size: more windows do not help past the
cores.

## Figures

| Part | Claim | Kind | Reason |
|---|---|---|---|
| 0 Connection cost | A new connection costs about 35 queries on an open one | Chart | Q1: three times to compare |
| 1 Pool | A borrow takes an idle connection, and a drained pool times out | Sequence | Q4: request, pool and PostgreSQL in turns; the order borrow, query, give back, then a wait after a leak (the brief asks for a pool checkout sequence) |
| 2 Parameters | Pasted, the name rewrites the WHERE clause; as a parameter, it stays a name | Compare | Q3: one lookup in two versions, a different result |
| 3 Batch | A batch writes the INSERTs with no wait, and reads the answers later | Sequence | The brief asks for a JDBC batch sequence: the order (no wait between sends) is the point. Q1 would also fit the four counts; they are a table in the text and in `compare` |
| 4 N+1 | The N+1 dashboard sends 9 queries, and the LATERAL version sends 1 | Compare | Q3: the same dashboard in two versions |
| 5 Migrations | migrate checks each applied file before it runs a new one | Flow | Q5: one call goes through four stages |

`figshot.cjs sql-10`: 0 problems; light and dark looked at (one fix: the N+1 arrows ended on empty floor; the cards
are now tall enough).

## Measured (test Mac: Apple M2 Max; PostgreSQL 18.7 in Docker, project `sql-10`, port 55710 through `SFZ_JDBC_URL`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-09/r10/`.

| Fact | Result | Old lesson |
|---|---|---|
| Connect median (3 runs) | 5.498, 4.590, 4.773 ms; 5 round trips | 12 to 55 ms (CHANGED) |
| `SELECT 1` median | 0.124, 0.146, 0.142 ms | 0.3 to 1 ms (CHANGED) |
| Ratio | 31 to 44 times | 25 to 100 (CHANGED) |
| Pool borrow | 0.001 ms (3 runs) | 0.002 ms |
| 1,000,000 rows: 122 MB / 1 round trip; cursor 1 MB / 101 | same in 3 runs | same |
| `PoolWait`: waves 2, 321, 624 ms; done 954 ms; timeout 1009 ms, message, leak at `PoolWait.kt:49` | 1 run | 2, 327, 630, 958 |
| `Injection`: 8 rows, 0 rows, generated-key columns, id 10, `S_1` from run 5 | 1 run | same |
| `Batching` (3 runs): 2000/2000 317 to 331 ms; 2001/2000 294 to 367 ms; 9/2000 13 to 16 ms; 2/6 11 to 13 ms; N+1 9/9, LATERAL 1/1 | counts same each run | times were 1.6 to 6 s and 0.05 to 0.15 s (CHANGED) |
| `Migrate`: 2 applied, 0 applied, checksum mismatch -949189634 / 1009587736, 0 applied after the fix; history rows | as in the text | same |
| psql: index + `ADD COLUMN ... NOT NULL` in one transaction fails with `contains null values`, `\d` shows neither; DEFAULT fills 2 rows with `pending` | new run | |
| `max_connections` 100 | `SHOW` | |
| Lab: `solutionTest` 20 tests (14 + 6), 0 failures; `test` 20 tests, 12 failed | lab step 1 | |

Sources read now: HikariCP README (defaults 30 s and 10, SQLException on timeout); HikariCP wiki About Pool Sizing
(formula, 2048 to 96, ~100 ms to ~2 ms, the axiom); pgJDBC docs (prepareThreshold 5, reWriteBatchedInserts "2-3x",
cursor rules and silent fallback); Flyway docs (one transaction per script, history table). Versions from
`labs/build.gradle.kts` (pgJDBC 42.7.14, HikariCP 7.1.0) and `labs/sql/build.gradle.kts` (Flyway 13.12.1).

## Dropped (no run and no source)

- Round-trip times between data centres and regions (1 ms, 70 ms).
- Oracle JDBC defaults (ROWID, prefetch 10), Oracle DDL autocommit.
- Hibernate identity map details; jOOQ 3.21 and Exposed 1.6 versions.
- PostgreSQL 11 fast default claim; CRC32 as the name of the Flyway checksum.
- The 50,000-row importer worked example; PgBouncer details.
- SQLSTATE 23502 for the migration failure (the message is in the text; the code was not printed).

## Video

None for this lesson.

## Not tested

The Kotlin snippets of the body that are not lab files (`prepareStatement` lookup); the claim that a lazy ORM issues
one query per row (general ORM behaviour, no ORM in the lab).
