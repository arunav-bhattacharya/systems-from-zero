# cons-06 Distributed SQL: Spanner, CockroachDB and Aurora DSQL (format 2)

Generator: `brief/gen/cons06.py`. Record: `content/lessons/cons-06.json`. Old record: format 1, 5 sections, opening,
compare, flashcards. No stage (another agent adds it).

## What changed

- 6 parts, 1,987 words of prose (299, 323, 323, 354, 315, 373). Running example: the transfer `A-1001` to `M-2001`,
  then the payout `settle` and the audit `audit-0` of the lab.
- Part 4 (index 3) keeps the subject of the video `distributed-commit`: CockroachDB, clocks that disagree, a read that
  restarts.
- Old section 5 (DSQL and costs) is two parts: DSQL (index 4, now with a measured PostgreSQL box for 40001 and write
  skew) and costs (index 5, with the sweep). The stale-audit run (`trust`) moved to part 2, as the problem the oracle
  solves.
- Removed: `opening`, `closing`, `compare` (Spanner next to CockroachDB: now the table of part 6), `flashcards`.
  FoundationDB and Percolator left the text (no source read).
- Lab: same files, 14 tests, 5 steps, 4 hints; `needs` is `JDK 21`. Drill answer read from the reference `Mvcc.kt`
  (`kfun`). No lab code, test or solution changed. The old step said "hundreds of seeds"; the property tests run 60 each.
- Container name in the box is `cons06-crdb` (old: `sfz-crdb`).
- Minutes: 75, an estimate: prose 15, try boxes 26, lab 20, quiz 5, drill 5, video 4.3.

## Analogy

The shop with two tills (dist-03: two tills = clocks), one fast and one slow, and an auditor at the slow till. The three
fixes are three shop rules: a head office prints each time (oracle), each till holds each receipt until its time is
surely past (commit wait, the same words as dist-03), the auditor counts again for a receipt inside the window
(restart). The old bank-branch clerks are dropped: a new picture for an idea that already has one.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Four layers | Two rows in two ranges commit at one timestamp | Anatomy | Q2: one committed transaction and its parts (two ranges, one timestamp, the record) |
| 2 Oracle | The oracle gives the later audit a higher number | Sequence | Q4: transfer, PD and audit call in turns; the order of the calls is the claim |
| 3 Spanner | Commit wait holds the answer until 20 ms | Sequence | Q4: settle, ranges, audit in time order; the wait between "decided" and "told" is the point |
| 4 CockroachDB | The audit restarts at 10, inside its window | Sequence | Q4: read, "uncertain" answer, restart, read again |
| 5 Aurora DSQL | The second writer of a row gets 40001 at commit | Sequence | Q4: two transactions and the adjudicator; who commits first decides |
| 6 Costs | At a 10 ms bound, commit wait makes writes 20 ms | Bars | Q1: numbers of one kind compared (ms) |

No isometric scene: ranges on nodes have a place, but the claims are orders in time and numbers; Q6 is never the first
yes. `figshot.cjs cons-06`: 0 problems; light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max, Docker)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-cons-04/` (`c6-*.txt`, `crdb-run.txt`, `pg-*.txt`).

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes all 14 | RangeTest 3, UncertaintyTest 9, UncertaintyPropertyTest 2: 0 failures (two runs) | `./gradlew -q :sim:solutionTest --tests 'sfz.cons.l06.*'` |
| Stubs fail all 14 | 14 tests completed, 14 failed | `./gradlew -q :sim:test --tests 'sfz.cons.l06.*'` |
| Demo outputs `trust`, `commitwait`, `commitwait 3`, `restart`, `restart 1`, `sweep` | as in the boxes; the same as the old lesson (simulated time) | `UncertaintyDemo` |
| CockroachDB 26.3.5: ranges 87 and 88, leaseholder 1, both rows at 1797788376256694125.0, AS OF SYSTEM TIME gives 500/0, level serializable | as in the box | box, container `cons06-crdb`, then removed |
| Max offset 500 ms by default | log line `max offset 500000000` | `grep` in the node log (the cluster setting `server.max_offset` does not exist: `unknown setting`) |
| PostgreSQL 18.7 REPEATABLE READ: second writer gets `40001` at its UPDATE; write skew takes the sum from 600 to 100 | as in the box | box run once as written, with `-p cons-06` and port 56150; `down -v` after |

Image `cockroachdb/cockroach:v26.3.5` was not on the Mac and was pulled (the version of the old lesson; not in `labs/env`).

Facts from sources read in this session (no run):

| Fact | Source |
|---|---|
| TrueTime interval, ε sawtooth about 1 to 7 ms (4 ms most of the time), poll each 30 s; commit wait about 5 ms, Paxos about 9 ms; write 14.4 ms vs 9.4 ms with commit wait off (Table 3) | Spanner paper (OSDI 2012), text read from the local copy |
| Crash at 80% of max offset from at least half the nodes; uncertainty, read refresh, retry; parallel commits one round, STAGING, implicitly committed; serializable regardless of skew, skew past the bound breaks single-key linearizability; no uncertainty on visited nodes or the gateway | CockroachDB transaction layer docs |
| Snapshot at BEGIN, OCC at commit, 40001 with OC000, no deadlocks, `FOR UPDATE` adjudicated as a write, snapshot isolation | Aurora DSQL concurrency control docs |
| 3,000 rows, 10 MiB, 5 minutes per transaction | Aurora DSQL quotas docs |
| PD gives out timestamps; 46 bits of ms and an 18-bit counter; start_ts and commit_ts from PD; pessimistic by default since 3.0.8; snapshot isolation advertised as REPEATABLE-READ, write skew allowed | TiDB TSO, optimistic transaction and transaction overview docs |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| CockroachDB splits a range past 512 MiB | No source read |
| 250 ms max offset suggested for multi-region | The docs page read does not say it |
| Percolator 2 million timestamps/s; FoundationDB sequencer 1 million/s, resolvers, 5 s limit | No source read |
| 70 ms round trip between regions | Not measured, no source |
| Spanner now offers REPEATABLE READ | No source read |
| DSQL GA May 2025 | No source read |
| YugabyteDB hybrid time and 500 ms; AWS Time Sync 40 µs / 100 µs, ClockBound; Calvin, FaunaDB, Accord | No source read |

## Spoken lines of the old video that the new text no longer supports

Video `distributed-commit` (`web/video/distributed-commit.vtt`):

1. "Think of bank branches in different towns. Each clerk stamps deposit slips..." and "It's the auditor who finds a slip stamped just after the audit began" and "Clerks would recount for seconds": the lesson now uses the two tills of dist-03.
2. "The max offset is 500 milliseconds by default, and 250 is suggested for clusters spread over several regions." The 250 has no source now.
3. "shuts itself down, rather than give wrong answers": the docs say the node crashes; close, but the text now says crashes.

The demo numbers of the video (10 ms offsets, stamp 10, told at 8 ms, read at -1, window to 19, restart at 10, 4 ms not 2)
match the new runs.

## Checks

- `python3 site/validate.py content/lessons/cons-06.json`: 0 errors, 1 warning (info line).
- `figshot.cjs cons-06`: 0 problems.

## Not tested

- TiDB, Spanner and Aurora DSQL: no run; their facts come from the sources above.
- A multi-node CockroachDB cluster and a real `ReadWithinUncertaintyIntervalError`: one node only.
- The time `sweep` takes (not timed, so the text gives none).
- Lab step counts with a half-done stub.
