# shard-03 Rebalancing and request routing (format 2)

Generator: `brief/gen/shard03.py`. Record: `content/lessons/shard-03.json`. Test Mac: Apple M2 Max.

## What changed

- 5 parts, 1,554 words of prose (304, 340, 290, 309, 311). The old part 3 (splits and automatic moves) is two parts now:
  "Ranges split as they grow" and "Automatic moves can cascade". Part 2 (index 1) keeps the subject of the video
  `rebalancing` (fixed partitions, moved whole).
- Removed: `opening`, `closing`, the aside, the stepper, `flashcards`. New: `format`, `before` (shard-01, shard-02,
  cache-10), one figure per part, `analogy`, `in_your_world`, `mistake`. The part on range splits has no try box (the
  one part allowed); it points to `DynamicRanges.kt`.
- New worked example (choose P: 64 against 720) and a new drill (480 and 512 partitions, two nodes join); both are
  arithmetic, checked by hand.
- No lab code, test or solution changed. Lab: 4 steps, 3 hints.
- Minutes: 50, an estimate: prose 12, try boxes 11, lab 12, quiz 5, drill 4, video 5.7.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 hash mod N | hash mod N moves 91,032 of 100,000 keys | Chart (bars) | Q1: four measured counts |
| 2 Fixed partitions | Whole partitions move, then the map switches | Sequence | Q4: new node, old node and the partition map in turns; the order copy, then switch, then drop is the point |
| 3 Range splits | A range splits at its median, then moves whole | Flow | Q5: one range goes through stages (full, over the limit, split, moved). Q4 no: no parties in turns |
| 4 Cascade | Only the alert keeps 4,520 requests a second | Chart (bars) | Q1: served requests per second, two policies. The accent is on the alert bar, because the bar of 0 has no width to mark |
| 5 MOVED and ASK | ASK sends one request; MOVED changes the map | Sequence | Q4: client, node A, node C in turns; the order ASK, then MOVED, and the map state matter |

No isometric scene: Q6 is never the first yes. `figshot.cjs shard-03`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| node-11 joins: mod N 91,032 (10 senders), 1,000 partitions 8,955 (10), ring 1 token 9,212 (1), ring 16 tokens 10,230 (9) | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.shard.l03.demo.RebalanceDemoKt` |
| 480 even on 5, 32, 40, 48, 96 (13: 36 to 37); 512 on 96: 5 to 6, 1.13 | as in the text | `... PartitionCountDemoKt` |
| Cascade: automatic 4,520, 4,000, 0; manual 4,520 each second | as in the text | `... CascadeDemoKt` |
| Redirects: ASK for pay-103 with map on A, then MOVED and map on C | as in the text | `... RedirectDemoKt` |
| Solution tests | 15 tests, 0 failures (RebalanceTest 9, RedirectsTest 6) | `./gradlew -q :sim:solutionTest --tests 'sfz.shard.l03.*'` |
| Stubs | 15 tests, 13 failures | `./gradlew -q :sim:test --tests 'sfz.shard.l03.*'` |

All demos are deterministic (fixed names, no clock, no random seed that changes); one run each. No timing.

From sources read in this session:

| Fact | Source |
|---|---|
| Notion 480 shards, 32 to 96 machines, why 480 | Notion blog, two posts |
| MongoDB default range size 128 MB; balancer migrates past a threshold; one migration per shard at a time | MongoDB manual, data partitioning |
| MOVED updates the slot map; ASK with ASKING, map not updated; 16,384 slots; MIGRATING, IMPORTING, MIGRATE | Redis Cluster specification |
| Dynamo: an administrator adds and removes nodes with an explicit command; a node outage is often transient; two client strategies (load balancer or partition-aware client); strategy 3 has the best balance | Dynamo paper (SOSP 2007), sections 4.8, 4 (get and put), 6.2, read as text with `pdftotext` |

## Removed claims

| Claim | Reason |
|---|---|
| HBase splits at 10 GiB; CockroachDB 512 MiB, merge 128 MiB, load-based splits | CockroachDB page read gave no number; HBase not read |
| Kafka partition count and key order; Elasticsearch `_routing` formula, split, shrink, reindex | No source read in this session |
| Couchbase and Riak approve a plan; MongoDB balancing window | Not in the pages read |
| Figma DBProxy, Vitess, Cassandra drivers, ZooKeeper and etcd as map holders | No source read; the consensus track covers the map store |
| Elastic shard size 10 to 50 GB (old aside) | No source read |
| Go deeper: MongoDB 8.0 moveCollection, Percona reshard times, Redis 8.4 and Valkey 9.0 atomic slot migration, Cassandra 6.0 metadata service | No source read |
| 3 TB cluster, 2.7 TB of copying | Made-up scenario numbers |

## Spoken lines of the old video now not supported

Video `rebalancing` (`videos/captions/Rebalancing.vtt`):

1. "On three terabytes of payments, that's 2.7 terabytes of copying, when 270 gigabytes would do." Scenario numbers; removed from the text.
2. "A thousand numbered lockers, ten attendants..." The analogy is now the coat rail of the Redis Cluster lesson. Not wrong.
3. "Notion chose 480 for the same reason an hour has 60 minutes." Not in the new text; not wrong.

The other numbers (91,032, 8,955, 90 partitions, 13% on 96 machines) match the runs.

## Analogy

The coat rail of cache-10: fixed hooks (slots), clerks (nodes), a board (the map); a clerk who points you to another
clerk is MOVED, "ask her, just this once" is ASK. The same picture for the same idea in the course. The old
left-luggage lockers are new to the course, so they went.

## Checks

- `python3 site/validate.py content/lessons/shard-03.json`: 0 errors, 1 warning (info line).
- `figshot.cjs shard-03`: 0 problems.

## Not tested

- The page in the site build. The counts of tests that pass after each lab step.
