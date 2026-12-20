# msg-02 The log: Kafka's one big idea (format 2)

Generator: `brief/gen/msg02.py`. Record: `content/lessons/msg-02.json`. Old record: format 1, 5 sections, about 2,700
words of prose, opening, closing, flashcards, a stepper, the family group chat as the picture.

## What changed

- 5 parts, 1,445 words of prose (303, 244, 295, 277, 326). Part 1 (index 0) keeps the subject of the video `kafka-log`.
- Pairs track: Java and Kotlin side by side (fences in parts 2 and 3, the demo with its Kotlin `alt`, worked, compare, drill).
- Analogy: the café notebook by the till with a bookmark for each reader (the course pictures: notebook = log, found-01,
  store-01; bookmark = saved position, sql-08). The old group chat is out: in this course a group chat is logical clocks
  (dist-06), so it cannot stand for a log.
- New: `format`, `before` (msg-01, store-06), `in_your_world`, `mistake`, a figure in each part. Removed: `opening`,
  `closing`, `flashcards`, the stepper.
- Compare: the producer learns the offset (Java, Kotlin). Worked and drill: the replay up to a fixed end.
- No lab code, test or solution changed.
- Minutes: 55, an estimate: 1,445 words (11), try boxes 16, lab 15, quiz 5, drill 5, video 4 → 56.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 A log and a bookmark | A log keeps each record, and each reader keeps a number | Compare | Q3: the same four payments in a queue and in a log; what differs is which records stay and what a reader keeps |
| 2 Fixed offsets | Offsets 0 to 4 are fixed, and 5 is the next place | Anatomy | Q2: one piece of data (the partition) and its parts (records, offsets, end offset). Q1 no |
| 3 One number | A read moves the position, and the log stays | Sequence | Q4: consumer and broker in turns; seek is local, then fetch, then the position moves |
| 4 A read deletes nothing | Two groups, two positions, one log | Anatomy | Q2: one log and the two committed offsets on it, with the lags. Q1: two lags only, not three numbers |
| 5 Appends are fast | One broker appended over 400,000 records a second | Chart (bars) | Q1: six measured rates |

No isometric scene: Q6 is never the first yes. `figshot.cjs msg-02`: 5 figures, 0 problems (after one OFFCENTRE fix).
Light and dark, wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-msg-01/m2-*.txt`. Kafka 4.4.0 (image `apache/kafka:4.4.0`,
`labs/env/kafka.yml`) with `-p msg-02`, port 56170 (`ports: !override`), `down -v` after.

| Fact in the text | Result | Command |
|---|---|---|
| Box of part 2: offsets 0 to 4, the second run prints the same | as in the text, with the KIP-848 notice | console producer and consumer, `exec -T kafka bash` |
| Box of part 4: lags 3 and 0, then 4 and 1; `fraud-check` restarts at 2 | as in the text | `kafka-consumer-groups.sh --describe` |
| Retention defaults: `retention.ms=604800000`, `retention.bytes=-1` | as in the text | `kafka-configs.sh --describe --all` |
| Demo: offsets 0..99, read 50 to 54, end 100; second run 100..199, end 200 | as in the text (Java two runs, Kotlin one more run gave 200..299 and the same five records) | see below |
| Box of part 5: one 298-byte log file, batch 0..4 (207 bytes) and batch 5 (91 bytes), 50 `__consumer_offsets` folders | as in the text | `kafka-dump-log.sh` |
| Append rate, 500,000 records of 200 bytes, three runs | 419,463, 556,793, 634,518 records/s (80 to 121 MB/s) | `kafka-producer-perf-test.sh ... acks=1` in the container |
| Read rate, three runs (fetch rate) | 1,185,275, 1,618,725, 1,761,218 records/s | `kafka-consumer-perf-test.sh` in the container |
| Lab: stubs fail 12 of 12; reference answer passes 12 of 12 | yes | `:kafka:test`, `:kafka:solutionTest --tests 'sfz.msg.l02.*'` |

The demo has `localhost:9092` in its code, and the brief forbids the default port. So I ran the compiled demo classes
inside the broker container (`java -cp /tmp/demo:/opt/kafka/libs/* sfz.msg.l02.demo.ReadFromOffsetDemo`, and the Kotlin
class with `kotlin-stdlib-2.4.21.jar`), where `localhost:9092` is the broker. The demo was not run with `./gradlew :kafka:demo`
as the text says. The times in the output are UTC (container clock).

Facts from sources read in this session:

| Fact | Source |
|---|---|
| A position is a single integer, the offset of the next message; 600 MB/s linear vs 100 kB/s random on six 7200 rpm SATA RAID-5 disks; page cache over an in-process cache, warm after a restart; batching; `sendfile` not used with SSL | Kafka 4.4 design docs |
| The committed offset is the offset of the next message to read; position definition; `assign` uses no group management | KafkaConsumer 4.4 javadoc |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| A seek on a spinning disk 5 to 10 ms; NVMe 4 KB read 0.1 ms; memory copy under a microsecond | No source read |
| `max.poll.records` 500 by default | Not on the javadoc part read |
| Kafka 4.2 made share groups ready | No source read |
| Brokers run a heap of a few GB on machines with more memory | No source |
| Jay Kreps' essay details (2013, the full argument) | Not read now; Go deeper says so |
| Debezium reads the PostgreSQL WAL | Not read now; cut |
| 50,000 records a second for a busy broker | Invented; replaced by the measured rates |

## Spoken lines of the old video

Video `kafka-log` (`web/video/kafka-log.vtt`):

1. "Picture a family group chat." and each line of the chat picture: the lesson now uses the café notebook with
   bookmarks (a group chat is the picture for logical clocks in dist-06).
2. "Now a payments company wants a new program to study last week's payments": fine as a fact; no number.
3. The video example puts the refund of acct-42 "as number 4" after four payments; in the lesson the refund is offset 4 of
   five records. Same idea, other data.

No spoken number is wrong: "By default, Kafka keeps seven days" matches the run.

## Checks

- `python3 site/validate.py content/lessons/msg-02.json`: 0 errors, 1 warning (info).
- `figshot.cjs msg-02`: 0 problems.
- Lab solution tests: 12 passed.

## Not tested

- `./gradlew :kafka:demo` with the default compose file (see above).
- The Java and Kotlin snippets in the body, compare and worked (not compiled).
- The page in the site build.
