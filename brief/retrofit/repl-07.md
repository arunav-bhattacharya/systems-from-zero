# repl-07 retrofit: Leaderless replication: quorums, hinted handoff and read repair

Format 2. Generator `brief/gen/repl07.py` writes `content/lessons/repl-07.json`. Id and title kept. Four parts as before; headings shortened to 40 characters with the same subject and order. The video `quorums` belongs to part 2 (R + W > N), as before. Minutes: 70 (estimate: 26 reading, 20 tries with a 3.5-minute cluster start, 15 lab, 5 drill, warm-up and quiz).

Machine: Apple M2 Max. Cassandra 5.0.9 (`nodetool version`), `labs/env/cassandra-cluster.yml`, project `-p repl-07`, no host ports. Cluster brought down with `down -v`.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 | The coordinator sends each write to all three copies | sequence | Order matters: the OK goes back after one confirm, before the late replica answers |
| 2 | With R + W > N, the read group meets the write | compare | Two settings side by side; the overlap replica is the one accent |
| 3 | The quorum read repairs cass3 before it answers | sequence | Read repair is an ordered exchange; drawn from the measured trace |
| 4 | The write at ALL fails, and 3000 stays anyway | sequence | A timeout with a later read; order is the point |

No isometric: the parts are about message order and group overlap, not places. Looked at wide and phone, light and dark (figshot, 0 problems).

## Measured (each box run one time as the text gives it, `docker compose -p repl-07 -f env/cassandra-cluster.yml`)

| Fact | Result |
|---|---|
| Cluster start | 204 s, one run; not in the text |
| nodetool status | 3 x UN, Owns 100.0%, 16 tokens; getendpoints A-1001 = all three |
| cass3 stopped: ONE write, QUORUM read | 7000 |
| ALL read, cass3 down | Unavailable, required_replicas 3, alive_replicas 2 |
| cass2 also down | QUORUM read and write: Unavailable 2/1; ONE read 7000 |
| Hints | 2 files on cass1, named by host ID of cass2 and cass3; gone after restart (34 s) + 20 s; cass3 read 7000 and 6900 |
| Read repair (handoff disabled) | ONE on cass3 = 7000 (local); QUORUM on cass3: `Digest mismatch`, `Sending read-repair-mutation`, 4000; next ONE = 4000 |
| Pause cass3, ALL write | WriteTimeout (2.4 s, one run, not in the text), 2 of 3 responses; ONE read = 3000 |
| Settings | max_hint_window 3h, hinted_handoff_throttle 1024KiB, write_request_timeout 2000ms, dynamic_snitch false, gc_grace_seconds 864000, cqlsh starts at ONE |
| Lab | `:nosql:solutionTest sfz.repl.l07.*` 9/9 pass; stubs 9/9 fail |

## Lines with a source and no run

- Dynamo paper (PDF read now with pdftotext): "a response within 300ms for 99.9% of its requests"; common (N,R,W) = (3,2,2); sloppy quorum "first N healthy nodes"; Merkle trees rebuilt when nodes join or leave; 99.94% one version, 0.00057% two.
- Cassandra 5.0 hints doc: write to each replica with hints for the down one; hints "best effort".
- Cassandra 5.0 read repair doc: digest reads; blocking repair at QUORUM; repair only on the replicas asked.

## Changed facts and removed claims

- Old "Five cases" is now four. Dropped: case 4 "reads during a write" with the Abadi 2012 quote (not read now). The blocking read repair that answers it stays in part 3 with the Cassandra doc.
- Dropped: the Cassandra doc quote "always sent to all replicas, regardless of consistency level" (the page read now does not have these words; the text cites what it shows).
- Dropped: "Java driver default LOCAL_ONE" (not run, not read). The text says "a driver has its own default".
- Dropped: "hints do not count above ANY" as a doc claim; the text gives the measured result (QUORUM refused while cass1 kept hints).
- Dropped: the reference to the caching lesson on idempotency keys by its track name.
- Dynamo target: old "999 of every 1,000 within 300 ms" now quoted from the paper.

## Analogy

The café notebook copied at branches (repl-01, repl-02, repl-05), now with no head clerk; a note on the door is a hint. Same picture as the earlier replication lessons for the same idea (a copy of the log at each site). The old "three clerks in three towns with an account book" was dropped: a clerk is already one thread (post office), and a second picture for replicas would break rule 7.

## Video `quorums`: lines now wrong or out of step

- "Picture three clerks in three towns, each keeping a copy of the same account book" (and each later "clerk" line): the lesson picture is now the café notebook at three branches. Not a wrong fact, but it no longer matches the text.
- "Let's leave computers for a moment": contains "a moment" (house rule), not a fact.
- No spoken number is contradicted by the runs: "Cassandra's shell starts at ONE", "with two away, both fail, and the coordinator refuses before it even tries" and the read repair line agree with the measurements.

## Checks

- `python3 site/validate.py content/lessons/repl-07.json`: OK, 0 errors.
- `figshot repl-07`: 0 problems.
- Lab: no test or solution changed.

## Not tested

- `nodetool repair` / Merkle trees (source only). Sloppy quorum in Dynamo (source only). A restored old backup (case 4, no run). Timings: each ran one time, so the text gives none (cluster start 204 s, restart 34 s, WriteTimeout 2.4 s stay in this note only).
