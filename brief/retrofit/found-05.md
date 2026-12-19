# found-05 Growing past one machine: shared-nothing, shared-disk and the cloud (format 2)

Generator: `brief/gen/found05.py`. Record: `content/lessons/found-05.json`. Old record (format 1): 5 sections, book
voice, an opening and a closing, two steppers, an aside, flashcards. Old copy kept at
`/private/tmp/claude-501/s/683815132202/scratchpad/w-found-05/found-05.old.json`.

## What changed

- 6 parts, 1,930 words of prose (372, 333, 364, 281, 272, 308). Each part starts with the action or the answer and ends
  with one "Next action:" line. No contractions, modals or dashes.
- One running example: the nightly payout job (the settlement batch of the lab), 1,000,000 payments, 5,000 merchants.
- The old section 4 "Renting by the request, and splitting the program" had two concepts, so it is two parts now
  (index 3 serverless, index 4 microservices). Part index 2 keeps the subject of the video `storage-compute`.
- New keys: `format`, `before` (found-04, found-03), `analogy`, `in_your_world`, one figure for each part. Removed:
  `opening`, `closing`, `flashcards`, the two steppers, the aside.
- Analogy: the café kitchen of the old lesson is out. The new picture reuses pictures the reader already knows: Anna and
  Ben with one tally and one pen (shared memory and its lock, the wait is α); more shops that phone each other at closing
  (shared nothing, the calls per pair are β); the notebook (the write-ahead log) for "the log is the database" in part 3.
  A phone call stands for a network message from here on.
- The try box of part 2 is new: the connection cost per worker, read from `Settlement.kt` (47 × 0.5 = 23.5 ms at 48
  workers, 63.5 ms at 128). Part 3 and part 4 boxes: the quorum demo, and a steady-or-bursty choice. Part 5 has no box.
- Lab task: the same files and the same 7 tests, in 5 steps and 3 hints (was 4). No lab code, test or solution changed.
- Minutes: 65, an estimate: 1,930 words at 130 a minute (15), try boxes (17), lab 5 steps (15), quiz and guess (6),
  drill (5), video `storage-compute` (4.7). Rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Bigger machine | The payout job is fastest at 48 workers, and 128 workers are slower than 64 | Chart (bars) | Q1: six speed-ups to compare (1.0 to 13.9) |
| 2 Share memory, disk or nothing | In shared disk, each node writes to one storage; in shared nothing, nodes only send messages | Compare | Q1, Q2 no; Q3: the same three nodes in two designs, the arrows go to one storage or to the network |
| 3 Storage apart from compute | Aurora sends only log records, and the storage machines build the pages | Compare | Q1 no (two numbers per system); Q2 no; Q3: one database write in two versions, what crosses the network |
| 4 Serverless | The first request to a new copy waits for its start; the next request does not | Sequence | Q1 to Q3 no; Q4: caller, provider and copy in turns; the order (start, then answer) is the point |
| 5 Microservices | Each service owns its database, and other services reach its data only through its API | Compare | Q3: two services in two versions, shared tables or one database each with an API |
| 6 COST | The cluster needs 16 workers to beat one plain loop | Chart (bars) | Q1: five times to compare against one dashed mark |

No isometric scene: question 6 is not the first "yes" of any part (the zones of part 3 have a place, but Q3 comes
first). `figshot.cjs found-05`: 0 problems; wide and phone, light and dark, looked at.

## Measured facts (test Mac: Apple M2 Max, 12 cores, OpenJDK 25.0.5)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-05/run/`.

| Fact in the text | Result | Command |
|---|---|---|
| Reference answer passes 7 tests | BUILD SUCCESSFUL | `./gradlew :sim:solutionTest --tests 'sfz.found.l05.*'` |
| Stubs fail 7 tests (lab step 1) | 7 tests completed, 7 failed | `./gradlew :sim:test --tests 'sfz.found.l05.*'` |
| Speed-up table, α 0.0294, β 0.000472, peak 45, best 48 at 73.7 ms, one thread 100.0 ms, COST 16 at 99.7 ms | Same in 3 runs (virtual clock) | ScalingDemo, default |
| `0 20`: β -0.000015, speed-up 28.5 at 128 | as in text | `-Pargs='0 20'` |
| `2 20`: β 0.001936, peak 22 | as in text | `-Pargs='2 20'` |
| `0.5 200`: α 0.1744, best 253.7 ms, COST unbounded | as in text | `-Pargs='0.5 200'` |
| Quorum table and overlap checks; with WRITE_QUORUM = 3: `20 20`, both `false` | as in text | QuorumDemo (file edited to 3 for one run, then restored) |
| `sysctl -n hw.ncpu` prints 12 | 12 | shell |
| Warmup 26 ms, 39 times, limit 41; Amdahl 20.25 at 40 workers; pairs 12 and 1,560; worked fit (slope 0.000473, α 0.02945, peak 45, 13.57 million/s); quiz 70 workers, 86 cores | arithmetic | python3 on the test Mac |

Facts from sources read in this session (the text says "not measured on the test Mac"):

| Fact | Source |
|---|---|
| U7inh: 1,920 vCPUs and 32 TB of memory (old text: 32 TiB) | AWS News Blog, 16 Dec 2024 |
| Instance store data does not persist on stop, hibernate, terminate | AWS EC2 docs, instance-store-lifetime |
| RAC: data and redo files on shared disks; GCS tracks blocks; Cache Fusion sends blocks over the private network | Oracle 19c RAC docs |
| Aurora: 780,000 vs 27,378,000 transactions, 7.4 vs 0.95 I/Os, 35 times, 30-minute SysBench write-only on r3.8xlarge; 10 GB segments, 6 copies, 2 per AZ, 4/6 and 3/6; AZ+1; 10 s repair on 10 Gbps; heading "The log is the database" | Aurora paper, `pdftotext` |
| Lambda INIT billed for all functions since August 2025; cold starts under 1% of invocations | AWS Compute Blog, 29 Apr 2025 |
| Prime Video: over 90% lower infrastructure cost; Step Functions per state transition; S3 calls | DevClass, 5 May 2023 |
| COST definition; twitter_rv 41,652,230 nodes, 1,468,365,182 edges; CC Spark 1,784 s, GraphX 251 s, union-find 15 s; PageRank GraphX 419 s, one thread SSD 300 s; GraphLab 512 cores | COST paper, `pdftotext` |
| KIP-1150 accepted; $0.02 per GiB between AZs; broker disks keep metadata and a cache | KIP-1150 wiki page |

## Removed claims (no run and no source read now)

| Claim | Reason |
|---|---|
| Jordan Tigani: most BigQuery customers store under a terabyte | Source not read |
| DuckDB and SQLite handle data that needed clusters ten years ago | No source |
| Snowflake 2016 design, Neon architecture, S3 Express price change, Kafka 3.9 tiered storage, SnapStart, Hilbert order 110 s, u7inh 16 chips and 200 Gbit/s | Sources not read; Go deeper trimmed |
| Diskless topics "pay with slower writes" | KIP read for the cost reason only |
| PageRank 857 s on Spark, Hilbert 110 s | Cut for length (paper read; kept the CC numbers) |

## Spoken lines of the old video `storage-compute` (web/video/storage-compute.vtt)

No line is wrong on a fact that the new text gives. Lines that the new text does not support or that use another picture:

1. "They pay with slower writes." No source read in this session.
2. The café kitchen lines ("Picture the café kitchen", "Its shelf holds the ingredients", "The cook sends the warehouse
   only a slip: used two eggs", "More breakfasts, fewer trips", "the kitchen burns down") use the old picture. The lesson
   now uses the notebook (write-ahead log) and the cashiers.
3. "Ten gigabytes take about 10 seconds." Agrees with the paper; the quorum demo prints 8 s before overheads.

## Checks

- `python3 site/validate.py content/lessons/found-05.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs found-05 <scratch>`: 0 problems.

## Not tested

- The serverless, Aurora, RAC and COST-paper facts (sources only). The page in the site build (not run).
