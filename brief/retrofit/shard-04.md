# shard-04 Secondary indexes across shards: local and global (format 2)

Generator: `brief/gen/shard04.py`. Record: `content/lessons/shard-04.json`. Test Mac: Apple M2 Max.

## What changed

- 4 parts, 1,413 words of prose (365, 302, 365, 381). Same subjects and order as the old lesson. Part 1 (index 0)
  keeps the subject of the video `secondary-indexes` (the local index and the scatter-gather).
- Removed: `opening`, `closing`, the aside, the stepper, `flashcards`. New: `format`, `before` (store-07, found-02,
  shard-01), one figure or a `no_figure` per part, a try box per part (part 4: a paper choice), `analogy`,
  `in_your_world`, `mistake`, a `compare` (local and global index on the same 8 shards), a new drill (count requests).
- No lab code, test or solution changed. Lab: 4 steps, 3 hints. The old experiment step (lag 50 against 51) is out.
- Minutes: 50, an estimate: prose 11, try boxes 12, lab 12, quiz 5, drill 4, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Local index | Shard 2 holds none of the card, and it is asked | Sequence | Q4: the check and three shards in turns (a scatter-gather); the point is that each shard is asked, also an empty one. Q1 to Q3 no |
| 2 The tail | At 100 shards, 63% of queries wait 50 ms | Chart (bars) | Q1: five measured shares by shard count |
| 3 Global index | The check reads the index before the entry lands | Sequence | Q4: payment code, table shard, index shard and check; the order write, read, entry is the stale read |
| 4 Choose | none | `no_figure` | Q1: two designs over five properties is a table; the part gives a Markdown table. A grid of words is not a figure |

No isometric scene. `figshot.cjs shard-04`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| card-242 on shards [0,1,1,3,4,4,4,5,7,7]; local asks 8, global 1 + 6; 16,000 and 14,000 requests; 32 shards: 64,000 and 22,000 | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.shard.l04.demo.ShardsContactedDemoKt` |
| Tail model: p99 3.0 ms with 1 shard; over 10 ms 0.9%, 9.7%, 18.1%, 39.5%, 63.0%; p50 50.0 at 100 | as in the text | `... FanOutTailDemoKt` |
| Stale model: missed at 10, 50, 100, 250, 1000 ms: 10,000, 7,694, 2,316, 206, 0; by key 0 | as in the text | `... StaleIndexDemoKt` |
| 1 - 0.99^64 = 47% | arithmetic | |
| Solution tests | 7 tests, 0 failures | `./gradlew -q :sim:solutionTest --tests 'sfz.shard.l04.*'` |
| Stubs | 7 tests, 7 failures | `./gradlew -q :sim:test --tests 'sfz.shard.l04.*'` |

The tail and stale demos are models with fixed seeds and made-up delays; the text says so. One run each.

From sources read in this session:

| Fact | Source |
|---|---|
| Unique index on a sharded cluster only on the shard key or with it as a prefix; not on a hashed index | MongoDB manual, unique indexes |
| `mongos` targets queries with the shard key, broadcasts others; passes `limit` to shards and applies it again; cannot pass `skip` | MongoDB manual, sharded cluster query routing |
| GSI updated asynchronously, "within a fraction of a second, under normal conditions"; eventually consistent reads; projected attributes; a changed indexed value is two index writes; low GSI write capacity throttles table writes | DynamoDB developer guide, using global secondary indexes |

## Removed claims

| Claim | Reason |
|---|---|
| Cassandra 5.0 SAI reads the cluster in rounds | Source not read in this session |
| OpenSearch custom routing, query then fetch | Not read here; shard-09 covers OpenSearch |
| CockroachDB, TiDB, YugabyteDB write index entries in the same transaction | No source read; the text keeps the general way |
| `IndexWriteKeyRangeThroughputExceeded` for a GSI on `status` | Not in the page read; the text keeps the throttling rule of the guide |
| DynamoDB LSI reads strongly consistent; transactions up to 100 items | Not read in this session |
| "Must answer within 20 ms" for the fraud check | Made-up requirement; not needed |

## Spoken lines of the old video now not supported

Video `secondary-indexes` (`videos/captions/SecondaryIndexes.vtt`):

1. "With an index on the card, the check finds card 242's ten payments in one step" Fine.
2. "Shard 4's index knows card 242's payments on shard 4" Fine; the shards in the demo match (shard 4 holds 3).
3. "A program tests it with small payments at online shops, one every 50 milliseconds." Story line; the text has no such test. Not wrong.

The numbers 16,000, 64,000 and "every check asks all 32" match the runs. No line is wrong.

## Analogy

The cookbook index of store-07 (the same picture for an index): the book is now 8 volumes, each with its own index
(local); one extra index volume sorted by ingredient, updated after each new recipe (global, can lag). The old
library branches are new to the course, so they went.

## Checks

- `python3 site/validate.py content/lessons/shard-04.json`: 0 errors, 1 warning (info line).
- `figshot.cjs shard-04`: 0 problems.

## Not tested

- The page in the site build. The counts of tests that pass after each lab step.
