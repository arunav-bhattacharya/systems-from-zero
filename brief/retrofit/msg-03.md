# msg-03 Partitions and segments on disk: retention and compaction (format 2)

Generator: `brief/gen/msg03.py`. Record: `content/lessons/msg-03.json`. Old record: format 1, 5 sections, about 2,700
words of prose, opening, closing, flashcards, a stepper.

## What changed

- 5 parts, 1,588 words of prose (317, 350, 323, 289, 309). Part 2 (index 1) keeps the subject of the video
  `segments-compaction` (segments, base offsets, the sparse index).
- Pairs track: the tombstone in Java and Kotlin (body of part 4 and the compare). The Kotlin tombstone now uses
  `ProducerRecord<String, String?>` (the old `<String, String>` with `null` does not type-check in Kotlin).
- Box of part 3: `sleep 6` is now `sleep 15` (one run with 6 s found earliest offset 0: the check had not run yet).
- Part 5 (tiered storage, diskless topics) is from sources only, and says so.
- Analogy: the café notebook, now several notebooks on a shelf (the course picture for a log, and the picture of the old
  video `segments-compaction`). Compaction is a copy of the newest line of each card into a new notebook.
- New: `format`, `before` (msg-02, shard-01), `in_your_world`, `mistake`, a figure in each part. Removed: `opening`,
  `closing`, `flashcards`, the stepper.
- Worked example: how long a record can stay (14 days with the defaults). Drill: predict retention and compaction.
- No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,588 words (12), try boxes 16, lab 15, quiz 5, drill 4, video 4.5 → 56.5.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Partitions | Each card stays in one partition, in order | Anatomy | Q2: one topic and its parts (partitions, records with offsets). Q1 no |
| 2 Segments | A partition is four files, and only one grows | Anatomy | Q2: one partition and its parts (four segment files, one active) |
| 3 Retention | Retention deletes segment 0, and earliest jumps to 104 | Compare | Q3: the same partition before and after the size cap; the drawing shows the missing segment |
| 4 Compaction | Compaction keeps the last record of each key | Compare | Q3: the same segment before and after the cleaner |
| 5 Tiered storage | A closed segment moves to the remote tier | Flow | Q5: one segment changes state (active, closed, remote, remote only). Q6 (the remote store has a place) comes later |

No isometric scene: Q6 is never the first yes. `figshot.cjs msg-03`: 5 figures, 0 problems (after one OFFCENTRE fix).
Light picture looked at, wide and phone; the dark sheet uses the same kit parts as msg-01 and msg-02, which I looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-01/m3-*.txt`. Kafka 4.4.0, `-p msg-03`, port 56180,
`down -v` after.

| Fact in the text | Result | Command |
|---|---|---|
| card-1 → partition 2 (offsets 0 to 2); card-2, card-3 → partition 1; partition 0 empty | as in the text | box 1 |
| Four segments 0, 104, 208 (1,047,488 bytes each), 312 (886,336 bytes); earliest 0, latest 400 | as in the text; 1,212 and 1,503 records/s in two runs | box 2 |
| `segment.bytes` minimum 1048576 | `Invalid value 1000 ... Value must be at least 1048576` | `kafka-topics.sh --create --config segment.bytes=1000` |
| Defaults: segment.ms 604800000, segment.bytes 1073741824, index.interval.bytes 4096, delete.retention.ms 86400000, file.delete.delay.ms 60000, min.cleanable.dirty.ratio 0.5, local.retention.ms/bytes -2, remote.storage.enable false, retention.ms 604800000 | as in the text | `kafka-configs.sh --describe --all` |
| Size cap: earliest 104, `...000.log.deleted`; broker log "Log size after deletion will be 2981312" | as in the text (with `sleep 15`) | box 3, `docker logs` |
| `retention.ms=1000`: new `...400.log`, earliest = latest = 400; log line "based on the largest record timestamp" | as in the text | box 3, `docker logs` |
| Compaction: offsets 3, 4, 5 (tombstone, `valueSize: -1`) and 6 stay; `deleteHorizonMs` about one day after CreateTime | 1797874216009 − 1797787808336 ≈ 86,407,673 ms | box 4 |
| Lab: stubs 14 of 16 fail (2 broker tests pass); reference answer 16 of 16 | yes | `:kafka:test`, `:kafka:solutionTest --rerun --tests 'sfz.msg.l03.*'` |

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Tiered storage: two tiers, `remote.log.storage.system.enable` and `remote.storage.enable` off by default, no RemoteStorageManager in Kafka, non-active segments uploaded, local retention, no compacted topics | Kafka 4.4 docs, operations/tiered-storage |
| KIP-1150 accepted, no release named; data in object storage, broker disks as a cache, removes inter-zone replication traffic | KIP-1150 page |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| 3,000 payments/s, 2 ms each, 500/s per consumer, 260 GB a day, 1.8 TB a week, 300 TB for 13 months | Invented sizing; not measured |
| Reading 1 GiB at 2 GB/s takes half a second | Not measured |
| Tiered storage ready since Kafka 3.9 | The 4.4 page names no version |
| AWS cross-zone price $0.02/GiB, $320 a day at 100 MB/s | No source read |
| `auto.offset.reset` default `latest` and its log line | Not measured here; the text says so and points to the lesson on consumers |
| `.deleted` files removed "a minute later" | The run removed one sooner than that; the text gives only the setting |

## Spoken lines of the old video

Video `segments-compaction` (`web/video/segments-compaction.vtt`):

1. "At 3,000 payments a second, about 1 KB each, that's 3 MB a second. About 260 GB a day, and 1.8 TB a week." No run, no source; not in the text.
2. "so to drop the oldest 260 GB from a 1.8 TB file, you'd copy the other 1.5 TB" Same numbers.
3. "Reading it from the start, at 2 GB a second, takes half a second for one lookup." Not measured; not in the text.

The other lines (104 records a segment, 0, 104, 208, 312 with the last 88, the 4,096-byte index, 1 GiB and 7 days) match
the runs.

## Checks

- `python3 site/validate.py content/lessons/msg-03.json`: 0 errors, 1 warning (info).
- `figshot.cjs msg-03`: 0 problems.
- Lab solution tests: 16 passed.

## Not tested

- Tiered storage and diskless topics (no plugin in the lab).
- `auto.offset.reset` after retention.
- The tombstone snippets (not compiled).
- The page in the site build.
