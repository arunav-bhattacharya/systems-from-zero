# txn-04 MVCC: versions, snapshots and VACUUM (format 2)

Generator: `brief/gen/txn04.py`. Record: `content/lessons/txn-04.json`. Old record (format 1): book voice, an opening
and a closing, 5 sections, flashcards, minutes 40.

## What changed

- 5 parts, 1,888 words of prose (368, 352, 385, 385, 398). Same five titles in the same order. The part of the video
  `mvcc` stays at index 0. Each part starts with the action or the answer and ends with one "Next action:" line.
- New keys: `format`, `before` (txn-01, store-06), `analogy`, `in_your_world`, one figure for each part. Removed:
  `opening`, `closing`, `flashcards`.
- All transaction ids, snapshots, page contents, VACUUM counts and history lengths are from my own runs (below). The old
  ids (861, 873, 879, 876) are replaced.
- Worked example: three snapshots on one page, worked out in 5 text steps. The old Kotlin code was never run; out.
- Drill answer is read from the lab solution by the generator (`rule_from_solution()`), so text and solution agree.
- Minutes: 70, an estimate: 1,888 words at 130 a minute (15), try boxes (25), lab 5 steps (15), quiz 5, drill 4,
  video `mvcc` 5.5. Total 69.5, rounded to 70.
- No lab code, test or solution changed.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Keep the old row | The UPDATE left the old version in slot 2 and wrote wallet 2 again in slot 4 | Anatomy | Q2: one piece of data (page 0) and its parts (slots and their stamps). Q1 no: no amounts to compare |
| 2 Snapshot rule | The snapshot 859:861:859 sees 860, which started later, and not 859 | Anatomy | Q2: one snapshot and its parts (xmin, xmax, the list) laid over the ids 857 to 861 |
| 3 Two writers | The second writer waits for the stamp of the first, then fails at Repeatable Read | Sequence | Q4: A, the row and B in turns; the order (update, wait, commit, 40001) is the point |
| 4 VACUUM | With one report open, VACUUM removed none of the 20,000 dead versions | Chart (bars) | Q1: three measured amounts (20,000, 0, 20,000); the 0 is the claim, accent on it |
| 5 Table or undo | PostgreSQL keeps the old version in the table, and InnoDB keeps it in undo | Compare | Q3: one update in two designs, side by side |

Each picture looked at wide and phone, light and dark (figshot PNGs). Fix made: phone drawing of part 2 was 24 units
off centre; part 1 now draws each column in its own place.

## Measured facts

This Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`), Docker 29.5.3, PostgreSQL 18.6, MySQL 8.4.13.
Compose project `txn-04` on port 55404 (`txn-04m` for MySQL), both brought down with `down -v`.

| Fact in the text | Run |
|---|---|
| Page 0 of `wallets`: 4 tuples, slot 2 t_xmax 858, t_ctid (0,4); slot 4 47500, t_xmin 858 | box 1, `heap_page_items` |
| Writer 859, report snapshot `859:861:859`, page 6 tuples, report still 50000; after commit 49000 | box 2 |
| t_xmax 869; B waits (wait event Lock/transactionid); Repeatable Read: "could not serialize access due to concurrent update"; Read Committed: 48700 | box 3, each level |
| `settlements` 55 to 163 pages, n_dead 20000; VACUUM with report open: 0 removed, 20000 not removable, cutoff 886; after commit: 20000 removed, cutoff 890, still 163 pages | box 4, `VACUUM (VERBOSE)` |
| VACUUM FREEZE: 108 pages all-frozen, age 1 to 0, t_xmin 889 with HEAP_XMIN_FROZEN | box 4 extra |
| HOT updates: settlements 0 of 20000 (indexed column), wallets 5 of 5 | `pg_stat_user_tables` |
| `pg_xact_status`: 890 aborted, 858 and 859 committed; read-only transaction has no id | psql |
| block_size 8192, autovacuum_freeze_max_age 200000000, autovacuum_vacuum_scale_factor 0.2 | `SHOW` |
| InnoDB history list 1001 with a snapshot open; reader sees 10000000, others 10001000; after commit 1001, 1001, 1002 at 0, 5, 10 s, then 0 from 15 s | box 5, MySQL |
| Lab: solution 13 of 13 pass; stub 13 of 13 fail | `./gradlew :internals:solutionTest --tests 'sfz.txn.l04.*'` |

## Lines with a source and no run (the text says so)

| Fact | Source read now |
|---|---|
| Ids are 32 bits; about 2 billion older and newer; freeze; warns at 40 million, refuses under 3 million; 200 million default is about 50 MB of pg_xact; autovacuum runs for wraparound even when disabled; plain VACUUM keeps the file size, VACUUM FULL takes ACCESS EXCLUSIVE; four reasons to vacuum | PostgreSQL 18 routine vacuuming |
| HOT needs no indexed column change and room on the page | PostgreSQL 18 HOT |
| Row locks are not kept in memory | PostgreSQL 18 explicit locking |
| InnoDB DB_TRX_ID, DB_ROLL_PTR, undo, purge | MySQL 8.4 InnoDB multi-versioning |
| Oracle rebuilds old versions from undo; "snapshot too old" | Oracle 19c data concurrency and consistency |

## Removed claims, with the reason

- 2 million balances, 30 s report, 300 payments a second, 9,000 queued transfers: no run, no source.
- ORA-01555 by number: the Oracle page read now names the message only.
- "A commit of one row costs the same as a million": no run.
- Pavlo and Zhang blog figures: not read now.
- Multixacts, hint bits, hot_standby_feedback: no run in this lesson; out.
- InnoDB purge "back to single digits": my run with no snapshot stayed at 31; out.
- Old removable cutoff values and old ids: replaced by my runs.

## Analogy

The paper tally that two cashiers share (rule 7, JVM Workbench picture), with one rule: nobody rubs out a line. A
change crosses out the old line with the sale number and writes the new line below; the auditor starts with a list of
open sales and skips their lines. It is the nearest known picture: a version is a crossed-out line, a snapshot is the
auditor's list. It breaks where VACUUM starts: nobody throws a page away.

## Spoken lines of the old video

Video `mvcc` (`web/video/mvcc.vtt`, part 0). Lines now without a run or a source:

- 2-4: "2 million customers' balances", "30 seconds", "300 times a second".
- 15: "about 9,000 transfers queue for up to 30 seconds".
- 20-27: wallet 7, wallet 1,800,000, 500.00 and 250.00 counted twice (made-up numbers, no run).
- 47-51 and 83-88: wallet 7 in slot 1 and slot 2, transactions 850 and 860. The mechanism is right; the measured page
  now has wallet 2 in slots 2 and 4 with ids 857 and 858.

## Checks

- `python3 site/validate.py content/lessons/txn-04.json`: 0 errors, 1 warning (the info line of lessoncheck).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-04 <scratch>`: 0 problems.
- Lab solution tests: 13 of 13 pass.

## Not tested

- The try boxes in interactive terminals: two sessions were driven by a script that interleaves psql pipes.
- Wraparound itself (40 million and 3 million limits): source only.
- The page in the site build (not run, as the task says).
