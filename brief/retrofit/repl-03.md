# repl-03 When followers lag: read-your-writes, monotonic reads and consistent prefix (format 2)

Generator: `brief/gen/repl03.py`, with the measured psql output of part 2 in `brief/gen/repl03_run.json`. Record:
`content/lessons/repl-03.json`. Old record (format 1): 4 sections, book voice, opening, closing, one stepper,
flashcards. No stage (not asked).

## What changed

- 4 parts, 1,464 words of prose (319, 391, 374, 380). Index 1 keeps the subject of the video `replica-lag`: carry the
  position of your last write.
- Same order and subjects as the old sections. New keys: `format`, `before` (repl-01, cache-08), `analogy`,
  `in_your_world`, `mistake`, one figure per part, the three-surprises table in `compare`. Removed: `opening`,
  `closing`, `flashcards`, the stepper.
- The real standby box of part 2 now also reads `pg_stat_replication` on the primary, and the text says what
  `replay_lag` shows while replay is paused.
- Lab: same file, same 18 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,464 words (11.3), try boxes (15), lab (15), guess and quiz (6), drill (4), video (5.5).

## Analogy

The café notebook with copies at two branches (repl-01), and a bookmark at the line of your last change: the course
already uses the bookmark for a saved position (keyset cursor, consumer offset), and the token is a saved log position.
At a branch you check its last line against your bookmark. Breaks: a follower answer carries no position unless the
program asks.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Lag | At 2,000 ms, r2 is 9 payments behind | Chart (bars) | Q1: three positions to compare (20, 19, 11) |
| 2 Read your writes | A read below the token of her write goes to the leader | Sequence | Q1 to Q3 no; Q4: owner, leader, r1 in turns; a read-your-writes miss and its fix (brief) |
| 3 Monotonic reads | The second reload shows pay-9 before its capture | Sequence | Q4: agent and two followers in turns; the order of the reloads is the surprise |
| 4 Consistent prefix | Two logs let the capture arrive before its cause | Compare | Q3: the same payment with two ways to split the shards; the arrows go to two logs or to one |

No isometric scene: Q6 is never the first "yes". `figshot.cjs repl-03`: 0 problems. Wide and phone, light and dark,
looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-01/run/` (`r03-*`).

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 18 tests | 18 tests, 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.repl.l03.*'` |
| Stubs: 14 of 18 fail | 18 tests completed, 14 failed | `./gradlew -q :sim:test --tests 'sfz.repl.l03.*'` |
| `lag`: positions 20/19/11 at 2,000 ms, pay-15 on r2 at 2,500 not 2,000, all 20 at 3,000; `lag 2500`: r2 at 0 then 5 | as in text | `AnomaliesDemoKt -Pargs='lag'`, `'lag 2500'` (virtual clock) |
| `monotonic`: back 3 times, token 0; `monotonic 40`: 0 and 0 | as in text | `'monotonic'`, `'monotonic 40'` |
| `prefix`: 700 and 0; `prefix 20`: 0 and 0; `prefix 60`: 20 and 0 | as in text | `'prefix'`, `'prefix 20'`, `'prefix 60'` |
| pay-41 at 1,000 ms, r1 300 ms behind, reload at 1,010, r1 at 2 by 1,300, wait 290 ms, maxWait 100 and 500 | asserted by `ReadYourWritesTest`, which passed | solution tests |
| PostgreSQL 18 standby with replay paused: refund 7, `my_write` 0/4004030, received 0/4005CB8, replayed 0/4000000, `f`; `f` again right after resume; then refund 7; `replay_lag` 0.000102 s while paused, 5.063 s after resume | as in text | `docker compose -p repl-03 -f env/postgres-ha.yml`, the box with `psql -c` per statement |

The postgres-ha cluster ran while another writer's 4-node Cassandra cluster (about 4 GB) was up; `docker stats` showed
about 4 GB free. It was removed with `down -v` right after the run.

Facts from sources read in this session:

| Fact | Source |
|---|---|
| `WAIT_FOR_EXECUTED_GTID_SET` waits until the server applied the GTID set | MySQL 8.4 manual, gtid-functions |
| MongoDB causally consistent sessions: read your writes, monotonic reads, monotonic writes, writes follow reads, only with "majority" read and write concern | MongoDB manual, read-isolation-consistency-recency |

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| PostgreSQL 19 adds `WAIT FOR LSN` | Not read |
| MongoDB `afterClusterTime` | The page read does not name it |
| MySQL `Seconds_Behind_Source`, MongoDB `rs.printSecondaryReplicationInfo()` | Not read or run; the text keeps `SHOW REPLICA STATUS` in general words, and the PostgreSQL view, which was run |
| 90% of reads go to three followers | Made-up setting; not needed |
| Session guarantees of Terry and others (1994) | Not read |

## Spoken lines of the old video `replica-lag` (videos/captions/ReplicaLag.vtt)

No line is wrong. The numbers (1,000 ms, position 2, 1,010 ms, r1 300 ms behind, 1,300 ms, token 5 and r2 at 7) match
`ReadYourWritesTest` and the text.

1. "Picture a club's notebook ... Copies are posted to other towns." The new text uses the café notebook copied at two
   branches and a bookmark; same idea, other picture.
2. "Then one night a follower restarts and spends six minutes catching up." A made-up case; the text says "more than
   one minute behind".
3. "On PostgreSQL, a free database program, the token is the log position, read right after the commit." True, and
   in the text (`pg_current_wal_lsn()`).

## Checks

- `python3 site/validate.py content/lessons/repl-03.json`: 0 errors, 1 warning (info).
- `figshot.cjs repl-03`: 0 problems.

## Not tested

- The box with the plain `docker compose -f env/postgres-ha.yml` (run with `-p repl-03`).
- The page in the site build.
