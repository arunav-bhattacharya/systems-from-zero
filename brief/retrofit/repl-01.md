# repl-01 One leader, many followers: sync, async and failover (format 2)

Generator: `brief/gen/repl01.py`. Record: `content/lessons/repl-01.json`. Old record (format 1): 4 sections, book voice,
an opening and a closing, one stepper, an aside, flashcards. No stage (not asked).

## What changed

- 6 parts, 2,024 words of prose (336, 354, 280, 389, 317, 348). Each part starts with the action or the answer and ends
  with one "Next action:" line.
- The old section 2 had two concepts (the OK rules, and semi-sync on a bad day): now two parts (index 1 and 2). The old
  section 4 (failover) is two parts: the three steps (index 4) and what they break (index 5). Index 1 keeps the subject
  of the video `async-failover`: when the leader says OK.
- New: a real MySQL 8.4 run (part 3) of the silent fallback of semi-sync; the old lesson only quoted the manual.
- New keys: `format`, `before` (found-01, found-03), `analogy`, `in_your_world`, `mistake`, one figure per part, a
  compare table. Removed: `opening`, `closing`, `flashcards`, the stepper, the aside.
- Lab: same files, same 22 tests, 5 steps (was 4 long ones) and 3 hints (was 4). No lab code, test or solution changed.
- Minutes: 65, an estimate: 2,024 words at 130 a minute (15.6), try boxes (17), lab 5 steps (15), guess and quiz (6),
  drill (4), video `async-failover` (4.9). Rounded to 65.

## Analogy

The café notebook (the log, from found-01 and store-06), now copied at two other branches; the head clerk numbers each
line; "noted" when the ink is dry or after a branch phones back = async or wait for one; the branch with the most lines
takes over and reuses line 247. It is the nearest picture already in the course: the notebook is the log, and
cache-09 already gives a Redis replica "its own copy of the notebook, and a bookmark". It breaks at the phone: a
database cannot tell a dead leader from a slow one.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One leader | With no leader, two copies end with two answers | Sequence | Q1 to Q3 no (no numbers to compare, one version); Q4: two clients and two copies in turns, the order of arrival is the point |
| 2 When the leader says OK | Wait for one follower, and the OK comes 40 ms later | Sequence | Q1: the three waits are numbers, but the table in the text carries them; the figure answers "when does the OK leave", Q4: reader, leader, f1 in turns. Log shipping leader to follower (brief) |
| 3 Semi-sync on a bad day | MySQL waits 10 s once, then stops waiting | Sequence | Q1 no (two numbers), Q3 no; Q4: app and source in turns, the order (first INSERT waits, status OFF, second fast) matters |
| 4 Snapshot and position | A gap tells f1 to ask for each entry after 20 | Sequence | Q4: leader and f1 in turns; the order cut, gap, ask, catch-up is the protocol |
| 5 Failover | Silence, a timeout, a vote, then a new leader | Sequence | Q4: leader, f1, f2, client in turns; a failover (brief) |
| 6 What a failover breaks | The new leader gives id 247 to a refund | Sequence | Q3 no (one run); Q4: reader, old leader, cache, new leader; the order OK, cache, crash, refund makes the reused id |

No isometric scene: question 6 is never the first "yes". `figshot.cjs repl-01`: 0 problems. Wide and phone, light and
dark, looked at.

## Measured facts (test Mac: Apple M2 Max, Docker Compose 5.1.4)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-repl-01/run/`.

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 22 tests | 22 tests, 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.repl.l01.*'` |
| Stubs fail all 22 (lab step 1) | 22 tests completed, 22 failed | `./gradlew -q :sim:test --tests 'sfz.repl.l01.*'` |
| OrderDemo, default and `3 9` | as in text; same in 3 runs (virtual clock) | `OrderDemoKt` |
| CommitDemo table (0/40/100 ms, 250/241/226, lost 4/0/0, f1 at 246), stalled semi-sync (4 ms, 500 ms, 149 lost); `2 70`: 4 ms, 140 ms, 216, lost 0 | as in text; same in 3 runs | `CommitDemoKt` |
| CatchUpDemo (gap at 515, 21 to 53 at 525, oldest kept 81, snapshot at 100; `90`: applied 80) | as in text; same in 3 runs | `CatchUpDemoKt` |
| FailoverDemo (250 OK, f1 246, f2 238, ids 247 to 250 reused; `sync`: 241, `[none]`) | as in text; same in 3 runs | `FailoverDemoKt` |
| MySQL 8.4.13: timeout 10000, wait_for_replica_count 1; first INSERT 10.011, 10.003, 10.006 s; second 4.5, 3.3, 2.5 ms; status ON to OFF; no error; log `Timeout waiting for reply of binlog` | as in text | `docker compose -p repl-01 -f env/mysql.yml -f <scratch>/port-mysql.yml`, NOW(6) around each INSERT, three runs; then the box verbatim once with `mysql -vvv`: `(10.01 sec)`, `(0.00 sec)` |
| PostgreSQL 18.7 has `idle_replication_slot_timeout` | listed by `postgres --describe-config` | `docker run --rm postgres:18` |
| Redis 8.10.3: 100 missed writes, partial resync with 3,700 bytes of backlog; backlog 16 KB and 1,000 missed writes, full resync (2,300 keys loaded) | as in text | `-p repl-01 -f env/redis.yml --profile small`, replica `redis-small`, `pause`, `CLIENT KILL TYPE replica`, `unpause` |

All containers were removed with `down -v`. Ports 55750 to 55753.

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| PostgreSQL `synchronous_commit`: `remote_write`, `on`, `remote_apply`; commits "may never be completed" if a synchronous standby crashes | PostgreSQL 18 docs, warm-standby (26.2.8) |
| `idle_replication_slot_timeout` default 0 turns the check off | PostgreSQL 18 docs, runtime-config-replication |
| MySQL "reverts to asynchronous replication", returns when a replica catches up | MySQL 8.4 manual, replication-semisync |
| MongoDB: election after 10 s by default; median election 12 s or less with defaults | MongoDB manual (9.0), replica-set-elections |
| GitHub, 11 Sep 2012: out-of-date MySQL node elected, MySQL ids out of sync with Redis, 16 private repositories, seven minutes | GitHub blog, "GitHub availability this week" |
| GitHub, 21 Oct 2018: 43 s cut, West Coast writes nearly 40 minutes, 24 h 11 min degraded, no cross-region promotion afterwards | GitHub blog, "October 21 post-incident analysis" |

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| Round trips: Virginia to Singapore over 200 ms; 1 ms in a region, 70 ms between regions | No source; the text uses the lab delays only |
| Patroni lease of 30 seconds | Source not read |
| MySQL clone plugin, MongoDB initial sync, `pg_basebackup` keeps the WAL | Not run here; repl-04 runs `pg_basebackup` |
| A MySQL replica confirms after flush, before apply | Source not read |
| GitHub 2018: 954 writes on one cluster; the rebuild "took hours" and estimates slipped | Cut for length (954 is in the source) |
| GitHub 2012 "reused ids" | The post says the ids were out of sync, not reused; the text says that |
| Basics (what a server, a database, DNS, a cache is) | The reader is an experienced backend engineer |

## Spoken lines of the old video `async-failover` (videos/captions/AsyncFailover.vtt)

No line is wrong. Each number (20 and 50 ms, 4 ms, 250, 4 lost, 246, 40/100 ms, 241/226, 10 s MySQL, 500 ms, 149, 4 and
140 ms) matches the runs.

1. "Think back to the lesson's club notebook ... posts photocopies to two other towns." The new text uses the café
   notebook copied at two branches; the picture is the same idea with other words.
2. "Say f2 freezes for 40 seconds while its machine is moved." A made-up case; the new text says "one frozen follower
   stops each payment" with no number.
3. "Here's the setup from the start of this lesson." The setup now comes in part 2; true for the page.

## Checks

- `python3 site/validate.py content/lessons/repl-01.json`: 0 errors, 1 warning (info).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs repl-01 <scratch>`: 0 problems.

## Not tested

- The try box of part 3 with the plain `docker compose -f env/mysql.yml` (run with `-p repl-01` and other ports).
- The page in the site build.
