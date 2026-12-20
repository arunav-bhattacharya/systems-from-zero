# store-14 Running PostgreSQL: processes, configuration, roles and connections (format 2)

Generator: `brief/gen/store14.py`. Record: `content/lessons/store-14.json`. Old record: format 1, 5 sections, an opening
and a closing, a stepper, flashcards, an Oracle compare.

## What changed

- 5 parts, 1,935 words of prose (402, 385, 369, 392, 387). Short headings (40 characters at most), figure titles 48 at most.
  Each part starts with the answer and ends with one "Next action:".
- The lesson has no video (`content/videos.json` names none).
- New keys: `format`, `before` (sql-10, store-03, os-02), `analogy`, `in_your_world`, `mistake`, figures.
  Removed: `opening`, `closing`, `flashcards`, the stepper, the `compare` with Oracle (no Oracle source read and no run).
- The worked example is new: a service role with `ALTER DEFAULT PRIVILEGES`, checked with `has_table_privilege`, and the
  trap (a table that `sfz` creates gets no grant). Each step was run. The old example (settings for a 32 GB, 8-core
  server: 25% for `shared_buffers`, 75% for `effective_cache_size`, `random_page_cost = 1.1`, ...) had no run and no source.
- Box of part 2: `SELECT pg_sleep(1)` after `pg_reload_conf()`. Without it, the run showed the old `work_mem` (4MB) and no
  `pending_restart` row: the reload is a signal and does not wait. The text now says so.
- Lab: same files and 29 tests, 5 steps, 3 hints (old: 4 hints). No lab code, test or solution changed.
- Minutes: 65, an estimate: prose 14.9, try boxes 25, lab 15, quiz 5, drill 4.

## Analogy

The post office of sql-10 ("One PostgreSQL connection is one clerk at one window, with one server process behind it. A
new connection is a new window"), the same idea: a connection and its server process. Added for this lesson: the list at
the door is `pg_hba.conf`, and PgBouncer is one queue in front of a few windows. The old office with one assistant for each
visitor was a second picture for the same idea, so it is gone.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Processes | The postmaster forks one backend per client | Sequence | Q4: client, postmaster, backend and shared buffers in turns; the order connect, fork, login, query matters |
| 2 Reload or restart | A reload applies work_mem, not shared_buffers | Flow | Q5: three settings go through stages (written, reload, pending, restart). Q4 no: no parties that answer |
| 3 pg_hba.conf | Each client stops at the first line it matches | Anatomy | Q2: one file and its lines, each with the connection that it decided. Q1 no |
| 4 Roles | none | no figure | Seven statements with their results are a table in the text |
| 5 Connection cost | Reconnecting makes a query 150 times slower | Chart (bars) | Q1: four numbers to compare (ms for each transaction, from tps) |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs store-14`: 0 problems; light and dark
looked at. A first version of figure 5 drew tps; the accent bar (503) was 2 units wide and could not be seen in the dark
theme, so the figure draws the time of one transaction (8 clients divided by tps), where the accent is the longest bar.

## Measured facts

Test Mac: Apple M2 Max, Docker engine 29.5.3, PostgreSQL 18.7 (`postgres:18` of `env/postgres.yml`), run as
`docker compose -p store-14 -f env/postgres.yml -f <scratch>/port.yml` (port 55733), `down -v` after.

| Fact in the text | Result |
|---|---|
| Nine processes before a client, their names; two new backends with PPID 1, `[local]` and `127.0.0.1(port)`; `pg_stat_activity` 11 rows | `ps`, `pg_stat_activity`, two runs |
| `wal_writer_delay` 200 ms, `io_method` worker, `shared_buffers` 16384 x 8kB, `work_mem` 4MB, `max_connections` 100, `superuser_reserved_connections` 3, `scram_iterations` 4096, `checkpoint_timeout` 300 s | `pg_settings` |
| Idle backend after one query: RSS about 18 MB, Private_Dirty 2.66 to 2.72 MB | `/proc/<pid>/smaps_rollup`, three runs |
| `initdb`: `Data page checksums are enabled.`, defaults 100 and 128MB | `initdb -D /tmp/pgdemo` in the container |
| Data directory, `base/16492/17439`, the folders | `SHOW data_directory`, `pg_relation_filepath`, `ls -F` |
| Context counts: user 151, sighup 105, postmaster 70, superuser 53, internal 20 (backend 2, superuser-backend 4 not in the table) | `GROUP BY context` |
| After reload: work_mem 16MB (only after a pause), shared_buffers 128MB with pending_restart; log lines; after restart 256MB | box of part 2, three runs (one without the pause) |
| pg_hba rules after the insert; the four connections | box of part 3, two runs |
| Role box: 37 rows, UPDATE 1, the five errors, `\dp` and `\dn+` output, 42501 with verbose | box of part 4 |
| Worked: can_insert t, can_delete f, can_read_fees f | worked steps in psql |
| pgbench tps (socket open 91,003 / 86,678 / 76,398; socket new 2,684 / 2,668 / 2,727; TCP open 81,121 / 78,679 / 71,902; TCP new 504 / 513 / 493; connect 1.43 to 1.47 ms and 7.8 to 8.1 ms) | three runs; a fourth run of the box as written gave 93,201, 3,143 and 527 |
| 97 sessions: normal role refused with the SUPERUSER message; 100: `sorry, too many clients already` | 97 then 3 sleeping `psql` sessions |
| Lab: stubs 29 tests, 23 failed; solution 29 of 29 pass | `./gradlew -q :sql:test` and `:sql:solutionTest --tests 'sfz.store.l14.*'` |

## Facts with a source and no run

| Fact | Source |
|---|---|
| "process per user"; the postmaster spawns a backend for each connection | PostgreSQL 18 docs, How connections are established |
| PgBouncer pool modes; SET/RESET, LISTEN, WITH HOLD cursors, PREPARE, session advisory locks never work in transaction mode; protocol prepared statements need `max_prepared_statements` above 0 | PgBouncer features page |
| Row-level security rules (deeper) | PostgreSQL 18 docs, Row Security Policies (named, not run) |

## Removed claims

| Claim | Reason |
|---|---|
| 46,307 / 33,428 / 1,218 / 270 tps, 3.2 and 14.7 ms, 1.5 MB private memory | Replaced by new runs |
| 12 to 55 ms to open a JDBC connection (from sql-10) | Not measured here |
| pgJDBC switches to server-side prepared statements on the fifth run; PgBouncer 1.21 | No source read |
| Oracle compare (listener, DRCP, threaded execution) | No source read, no run |
| 32 GB server settings of the worked example | No run, no source |
| MD5 deprecated in 18; SCRAM default since 14; MAINTAIN since 17; `pg_read_all_data` since 14 | No source read in this session (MAINTAIN stays in the list of verbs, shown by `\dp` letters `m`) |
| HikariCP code sample with `prepareThreshold` | No run |
| Eleven first-day settings of the old deeper | No source |

## Spoken lines

The lesson has no video, so no spoken line to check.

## Checks

- `python3 site/validate.py content/lessons/store-14.json`: 0 errors, 1 warning (info line).
- `figshot.cjs store-14`: 0 problems.
- Lab solution tests: 29 of 29 pass.

## Not tested

- A real server with TLS, `peer` or `cert` lines; PgBouncer itself (no run, source only).
- Row-level security.
- The site build and the page.
