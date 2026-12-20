# shard-07 Running MongoDB: replica sets, sharding and the balancer (format 2)

Generator: `brief/gen/shard07.py`. Record: `content/lessons/shard-07.json`. No stage.

## What changed

- 6 parts. Part 3 "Shards, a map and a router" is index 2 and keeps the video `mongo-sharding`.
- New keys: `format`, `before` (repl-01, shard-03, cache-10), `analogy`, `in_your_world`, `mistake`. Removed:
  `opening`, `closing`, `flashcards`.
- Analogy: the old "cloakroom" is now the coat rail of cache-10 (rule 7: a picture that the learner already knows for
  a map of slots to clerks). The video's board and porter fit it: the board = config servers, the porter = mongos.
- Lab: same files and 10 tests; no lab code, test or solution changed. Step 5 no longer asks for a threshold change
  (its output was not run).
- Minutes: 75, an estimate: prose 17, try boxes 25, lab 15, quiz 5, drill 5, video 5.6, worked 1.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Oplog | The oplog stores the new value, not the +100 | Anatomy | Q2: one thing (one oplog entry) and its parts |
| 2 Elections | Ten seconds of silence, then 2 of 3 votes elect | Sequence | Q4: three members in turns; the order (silence, candidate, vote, primary) is the point |
| 3 Router | Without the shard key, mongos asks each shard | Sequence | Q4: scatter-gather, as the brief asks: the router sends, waits for each shard, merges |
| 4 Shard key | (none) | no figure | Four keys with the same four properties: a table |
| 5 Balancer | A range moves to shard2, and new writes stay on shard1 | Sequence | Q4: the rebalance, as the brief asks: move, copy, pause, commit, then the next insert |
| 6 Fix the key | A second key field splits the jumbo chunk | Compare | Q3: one shop's payments under two keys, side by side |

No isometric scene: the parts are about order and keys, not places. figshot: 0 problems; light and dark looked at.

## Measured on the test Mac (Apple M2 Max), MongoDB 9.0.9 (image mongo:9.0)

`docker compose -p shard-07rs -f env/mongo-rs.yml`, then `-p shard-07 -f env/mongo-sharded.yml`, one at a time,
each `down -v` at the end. The files publish no host ports, so no port file was needed.
Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-shard-05/s07/`.

| Fact | Result |
|---|---|
| Replica set up | 23 s (`up -d --wait`) |
| Oplog entries for insert and `$inc` update | `op: 'i'` full doc; `op: 'u'` with `diff: { u: { amountMinor: 4350, status: 'SETTLED' } }` |
| Oplog capped; size; window; lag | true; 990 MB (free disk 8.3 GB); 14 s; 3 s behind |
| Members and settings | mongo1 priority 2, others 1, votes 1; electionTimeoutMillis 10000; heartbeatIntervalMillis 2000; term 1 |
| `rs.stepDown(20, 5)` | term 2, mongo2 PRIMARY after 5 s; term 3 mongo1 PRIMARY, reason `priorityTakeover` |
| Freeze of mongo1 (`pause`), 3 runs | mongo3 primary after 10.8, 9.9, 10.1 s |
| Sharded cluster up | 15.5 s |
| Hashed `_id`, 20,000 payments | shard1 10,079 (1.38 MiB), shard2 9,921 (1.36 MiB); chunks below 0 on shard2, 0 and up on shard1 |
| explain | `SINGLE_SHARD` by `_id`; `SHARD_MERGE` by merchantId |
| Ledger on `createdAt`, 20,000 | all on shard1; balancerCompliant true; newest query on [shard1] |
| Range size 128 MB default | `balancerCollectionStatus` chunkSize 128 |
| chunkSize 1, 30 s | 8 migrations 15:17:03 to 15:17:11, shard1 to shard2, 17 min 33 s each; 11,576 / 8,424, orphans 8,424 |
| Next 1,000 entries | all to shard1 (12,576); last chunk 02:20:24 to MaxKey on shard1 |
| `reshardingMinimumOperationDurationMillis` | 300000 default; set to 5000 on cfg1 |
| moveCollection 5,000 docs | shard1 to shard2 in 35,413 ms; `unsplittable: true` |
| Lab | solution 10/10 pass; stubs 10 completed, 10 failed |

The step-down box ran with two extra reads (a clock print and a read on mongo2 of the election metrics) and with the
field `at` in the last command; the box drops them.

From sources read now (MongoDB manual): oplog default 5% of free disk, minimum 990 MB, maximum 50 GB; median election
time under 12 s; arbiter warning for primary-secondary-arbiter and `w: "majority"`; balanced when the difference is under
three times the range size, default 128 MB; the three shard-key tests (cardinality, frequency, monotonic growth); a
unique index across shards only on the shard key or with it as a prefix; moveCollection page.

## Removed claims

| Claim | Reason |
|---|---|
| 3 TB of payments, 25,000 writes a second, 8,000 a second at 70% CPU | a story with no run |
| A 16 GB server gives its cache about 7.5 GB | not run; no source read |
| Without a config primary, reads and writes go on but no data moves | no source read now |
| Precise migration protocol steps beyond the doc (critical section timing) | the text keeps only the docs order |

## Spoken lines of the video `mongo-sharding` that the new text no longer supports

1. "Three terabytes of payments, and ... 25,000 new ones a second": not measured.
2. "A 16 GB server gives its cache about 7.5 GB": not measured, no source.
3. "Say it takes 8,000 payments a second at 70% of its processor": not measured.
4. "if the config servers can't pick a primary, the board can't change. Reads and writes go on": no source read.
5. "In the lesson's cloakroom, one attendant ...": the lesson now uses the coat rail of cache-10 (the board and the
   porter still fit).
The numbers 10,079 / 9,921, the stages and MinKey/MaxKey agree with the new runs.

## Checks

- `python3 site/validate.py content/lessons/shard-07.json`: 0 errors, 1 warning (info).
- `figshot.cjs shard-07`: 0 problems.

## Not tested

- `refineCollectionShardKey` and `reshardCollection` on the cluster (only moveCollection ran).
- An initial sync after the oplog window, `secondaryDelaySecs`, hidden members.
- The lab stubs filled step by step; the page in the site build.
