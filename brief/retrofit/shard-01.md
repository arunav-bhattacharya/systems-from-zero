# shard-01 Splitting data: key ranges, hashes and tenants (format 2)

Generator: `brief/gen/shard01.py`. Record: `content/lessons/shard-01.json`. Test Mac: Apple M2 Max (`sysctl -n machdep.cpu.brand_string`).

## What changed

- 4 parts, 1,467 words of prose (339, 383, 366, 379). Same 4 subjects and order as the old lesson. Part 2 (index 1) keeps
  the subject of the video `range-vs-hash`.
- Removed: `opening`, `closing`, the aside, the stepper, `flashcards`. New: `format`, `before` (repl-01, found-05),
  one figure per part, a try box per part (part 1: a paper count), `analogy`, `in_your_world`, `mistake`.
- Headings, try titles 40 characters at most; figure titles 48 at most.
- The made-up scenario numbers of the old opening (3 TB, 40 GB a day, 25,000 payments a second, four-second card
  reader) are gone. The worked example keeps example rates and says that they are an example.
- No lab code, test or solution changed. Lab task: 4 steps, 3 hints.
- Minutes: 50, an estimate: prose 11, try boxes 12, lab 4 steps 12, quiz 5, drill 4, video 4.5.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Copies cannot shrink the data | A copy holds every row; a shard holds a third | Compare | Q3: the same three nodes in two versions; the arrows show the difference (each write to all nodes, or to one). Q1, Q2 no: no numbers, no anatomy |
| 2 Key ranges | All 10,000 new payments land on the last range | Chart (bars) | Q1: four measured counts to compare. 8 shards are over the limit of 6 bars, so the 7 empty shards are one bar |
| 3 Hash | One busy shop puts 3,094 payments on shard 7 | Chart (bars) | Q1: five measured counts (Black Friday by shop, time hashed) |
| 4 Tenants and cells | By hash, the biggest shop's cell carries 3,573 | Chart (bars) | Q1: five measured loads, hash placement against size placement |

No isometric scene: Q6 is never the first yes. The phone bars have no reference line, because the kit's dashed line
crosses the labels above the bars on the phone. `figshot.cjs shard-01`: 0 problems; light and dark looked at.

## Measured facts (test Mac)

| Fact | Result | Command |
|---|---|---|
| Range demo: time first `[0,0,0,0,0,0,0,10000]`, shop first 1,178 to 1,329, scans | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.shard.l01.demo.RangeShardsDemoKt` |
| Hash demo: time hashed 1,202 to 1,299; Black Friday by shop 3,094 on shard 7, others 823 to 1,136; `hashCode` 106441804..806 | as in the text | `... HashShardsDemoKt` |
| Cells demo: T-0001 2,672 a second, 13.4%; cell 6 with 97 others, 3,573, 17.9%; by size 1,923 to 1,926 | as in the text | `... TenantCellsDemoKt` |
| `pay-20000` on shard 3, `pay-20001` on shard 7 (md5 first 8 bytes, floorMod 8) | 3 and 7 | `python3` hashlib, same formula as `stableHash` |
| Solution tests | 16 tests, 0 failures (ShardingTest 10, TenantsTest 6) | `./gradlew -q :sim:solutionTest --tests 'sfz.shard.l01.*'` |
| Stubs | 16 tests, 16 failures | `./gradlew -q :sim:test --tests 'sfz.shard.l01.*'` |

The demos are seeded (fixed seeds in the code), so one run each. No timing in this lesson.

Facts from sources read in this session (no run possible):

| Fact | Source |
|---|---|
| Increasing shard key: all new inserts go to the chunk with `maxKey`; suggests hashed sharding; split moves the `maxKey` chunk to another shard | MongoDB manual, "Choose a shard key" |
| Notion: workspace id as partition key, 480 logical shards on 32 databases, 15 each, schemas; 480 divides by many numbers (32, 40, 48 hosts) | Notion, "Herding elephants" |
| Notion: 32 to 96 machines, 15 to 5 schemas, over 90% CPU at peak before, about 20% after | Notion, "The Great Re-shard" |
| Cells: no shared state, router, 10 cells keep 90% of requests safe, max cell size, grow by adding cells, staggered deploys | AWS Well-Architected REL10-BP03 |

## Removed claims

| Claim | Reason |
|---|---|
| Figma took about nine months, requests failed for ten seconds | Source not read in this session |
| MongoDB works in ranges of 128 MB | The pages read gave no size |
| Cassandra uses Murmur3; Dynamo used MD5 | Not run here; shard-02 measures the Cassandra ring |
| `A-1001` hashes to 1005131691884159963 | True (re-run), replaced by `pay-20000`/`pay-20001`, the keys of the demo |
| HBase 10 GiB and CockroachDB 512 MiB splits, ScyllaDB tablets since 2025.1, Redis/VoltDB/FoundationDB per-core sharding (Go deeper) | No source read in this session |
| The lab experiment "HashSharding(64) makes the skew grow" | Not run; quiz 3 keeps the arithmetic |
| Old opening scenario (3 TB, 40 GB a day, 25,000 a second, 4 s reader) | Made-up numbers with no run |

## Spoken lines of the old video now not supported

Video `range-vs-hash` (`videos/captions/RangeVsHash.vtt`):

1. "the reader thinks for four seconds before it beeps." No source.
2. "It can't store the 25,000 payments a second that are arriving." No source.
3. "And its disk fills up by 40 GB a day." No source.
4. "Picture a parcel depot with four bays..." The lesson now uses the supermarket aisles and the coat rail of earlier lessons. Not wrong.
5. The video uses 4 shards and a split at 14:25; the lesson uses 8 shards and gives no split time. Not wrong.

## Analogy

Key ranges: the supermarket aisles of model-01 (each aisle a sorted stretch, a tablet). Hash: the coat rail of cache-10
(the ticket picks the hook, Redis Cluster slots). Both are the same idea in the earlier lesson. The old parcel depot is new to the course, so it went.

## Checks

- `python3 site/validate.py content/lessons/shard-01.json`: 0 errors, 1 warning (info line).
- `figshot.cjs shard-01`: 0 problems.

## Not tested

- The page in the site build. The counts of tests that pass after each lab step.
