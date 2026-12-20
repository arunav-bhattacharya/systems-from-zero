# repl-08 retrofit: Concurrent writes: last write wins, version vectors and CRDTs

Format 2. Generator `brief/gen/repl08.py` writes `content/lessons/repl-08.json`. Id and title kept. Four parts, same subjects and order; headings shortened to 40 characters. The video `version-vectors` belongs to part 3, as before. Minutes: 60 (estimate: 23 reading, 14 tries, 15 lab, 5 drill, warm-up and quiz).

Machine: Apple M2 Max. Cassandra 5.0.9, `labs/env/cassandra.yml`, run as `-p repl-08` with port 55830, then `down -v`.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 | Only the capture saw an earlier write | sequence | Happens-before is about which message arrived before which write |
| 2 | Riak with LWW lost 72% of confirmed writes | bars | Four measured shares on one scale (source data, not run) |
| 3 | D3 and D4 clash, and D5 replaces both | flow (version graph, drawn with Svg) | The ancestor relation is the point; the branch and the join must be seen |
| 4 | The maximum per slot counts each payout once | compare | Two merges of the same three copies, side by side |

No isometric: no part has things with a place. Looked at wide and phone, light and dark (figshot, 0 problems); the phone label of figure 3 was moved below D5 after it crossed the arrows.

## Measured

- `HappensBeforeDemo`, `VectorClockDemo`, `CrdtDemo`: outputs in the text, each run one time (no clock, no seed: the output is fixed by the code). CrdtDemo printed all six set orders; the text trims five.
- Cassandra box, run one time as given: `CAPTURED`, writetime 1794045605000000 after the void with 1794045602000000; no error. A write with no timestamp got 1797779256145871 (the current time) and won.
- Start to healthy: 59 s, one run; the step quotes the compose file comment ("about a minute"), not this run.
- Lab: `:nosql:solutionTest sfz.repl.l08.*` 10/10 pass (6 CrdtTest, 4 VectorClockTest). Stubs: 10 of 10 fail.

## Lines with a source and no run

- Jepsen Riak (aphyr.com, read now): 1,434 of 2,000 lost (71.7%), 1,815 of 1,985 (91.4%), strict quorum 1,807 of 1,971 (91.7%), CRDT set 0 lost of 1,948 confirmed.
- Lamport 1978 (PDF read now): "happened before", concurrent when neither happened before the other.
- Dynamo paper (PDF read now): D1 to D5 example, "deleted items can resurface", truncation "threshold (say 10)", "has not surfaced in production".
- DataStax Java driver 4.17 docs: the default `AtomicTimestampGenerator` makes a client timestamp.

## Changed facts and removed claims

- "pgactive settles each item by LWW": dropped (pgactive docs gave 404 in repl-05).
- "PostgreSQL logical replication uses LWW": not claimed; repl-05 measured that PG applies the remote change (update_origin_differs), which is not timestamp based.
- "Riak 2.0 built CRDTs in as data types": dropped (not read now).
- "NTP keeps servers within milliseconds": dropped (no source read).
- "597 ids in one write" and "1% at 5 s, 38.5% at 50 ms" from the old lesson: dropped; not copied.
- D3: the paper says the same client writes D3 through Sy; the text says "a write of D2 through Sy" (old text said two clients).
- The old stepper (three ways on the blocked-cards list) is not a format 2 figure; the union flaw stays in the text of part 3.

## Analogy

The two tills of the lesson on clocks (dist-03), each with a copy of the list of blocked cards, and one bookmark per till for the version vector (bookmark = saved position, the known picture). Same tills as the video of this lesson, so the video and text agree.

## Video `version-vectors`: lines now wrong or out of step

- No spoken fact is contradicted. "Dynamo cut its vectors at about ten entries" matches "threshold (say 10)". "The Dynamo paper warns about exactly this: a deleted item can come back" matches the paper.
- The video uses tills, cards 4417 and 5310, and EU and US bookmarks; the text uses the same picture. No line to voice again.

## Checks

- `python3 site/validate.py content/lessons/repl-08.json`: OK, 0 errors. `figshot repl-08`: 0 problems. No test or solution changed.

## Not tested

- The Jepsen numbers and the Riak behaviour (source only). A real multi-region LWW clash (repl-05 covers it). A Java driver write: the client timestamp default is from the docs, not run. The 59 s start time ran one time.
