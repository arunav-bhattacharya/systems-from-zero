# derive-01 Data integration: systems of record, lambda and kappa (format 2)

Generator: `brief/gen/derive01.py`. Record: `content/lessons/derive-01.json`. No stage (the task said to leave it out).
Old record (format 1): 5 sections of 480 to 640 words, opening, closing, aside, stepper, flashcards.

## What changed

- 5 parts, 1,788 words of prose (374, 366, 358, 349, 341). Same order and subjects as the old sections. Part 4
  (index 3) keeps the subject of the video `kappa-reprocessing`: the replay into v2, event time, the size of a replay.
- One running example: the payments company, PostgreSQL as the system of record, four derived stores, the takings
  table v1 `DailyGross` and v2 `DailyNet` of the lab.
- New: a real CDC output (PostgreSQL 18.7 logical decoding) in part 1; the measured Kafka default retention and the
  command for 30 days in part 4; `before` (found-01, msg-02, stream-01), `analogy`, `in_your_world`, `mistake`.
- Removed: opening, closing, aside, stepper, flashcards. No `compare` (optional).
- Lab: same files, same 10 tests, 5 steps, 3 hints. No lab code, test or solution changed.
- Minutes: 60, an estimate: 1,788 words at 130 a minute (14), try boxes (18), lab 5 steps (15), quiz 5, drill 4,
  video 4.8. Total 60.8, rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One record, many copies | Search copies the payment later, from the log | Sequence | Q4: payment code, PostgreSQL, log and search consumer in turns; the order (commit, CDC, search down, catch-up) is the point. Q1 to Q3 no |
| 2 One order, to a limit | The refund reaches the notifier before its cause | Sequence | Q4: agent, two logs and notifier; the claim is about the order of arrival |
| 3 Lambda | Two code paths give two answers for one card | Compare | Q3: the same feature in two versions; the drawing shows the step that differs (refunds skipped). Q1, Q2 no |
| 4 Kappa (video) | Processing time piles the month onto today | Chart (bars) | Q1: the reader compares 5 totals by day; the bar of day 30 has its length |
| 5 Cutover | Each step has a way back, except the last one | Flow | Q5: one migration goes through five stages. Q4 no: no turns between parties |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs derive-01`: 0 problems. Light and dark,
wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-derive-01/`.

| Fact in the text | Result | Command |
|---|---|---|
| 30,000 accepted, search lag 9,000, caught up 5 s; sync 21,000 accepted, 9,000 failed | as in the text | `./gradlew -q :sim:demo -Pmain=sfz.derive.l01.demo.ContainmentDemoKt` |
| 76 of 1000 early, 1,140.00 fees; fix 0, 76 held, median 364 ms, longest 1255 ms | as in the text; 3 runs, same md5 | `...CausalityDemoKt` |
| 6,080 records in 16 min; processing time 554,322.25 on day 30; event time 19,684.20, 19,139.78, 19,609.06, 17,678.19, 19,785.49, 6,846.18 | as in the text | `...ReplayDemoKt` |
| `-Pargs=100`: 6,320 records, 64 min; days 0 to 29 the same; day 30: 28,240.45 and 575,716.52 | as in the text | `...ReplayDemoKt -Pargs=100` |
| CDC lines of `pay-77` (BEGIN 857 ... COMMIT 858); rollback gives no line; second read 0 rows | as in the text, PostgreSQL 18.7 | `docker compose -p derive-01 -f env/postgres.yml -f port.yml` (port 56531, `wal_level=logical`), `pg_create_logical_replication_slot('search','test_decoding')`, `pg_logical_slot_get_changes` |
| New topic `retention.ms=604800000`, `log.retention.hours=168`; the alter command sets 2592000000 | as in the text, Kafka 4.4.0 | `docker compose -p derive-01 -f env/kafka.yml -f kport.yml` (port 56530), `kafka-configs.sh --describe --all`, then the command of part 4 |
| Lab stubs: 10 of 10 fail | 10 failed | `./gradlew -q :sim:test --tests 'sfz.derive.l01.*'` |
| With the solution `Migration.kt` only: `MigrationTest` 6 pass, the 3 `ReprocessingTest` and 1 property test fail; failure `expected 686395L but was 55446347L` | as lab step 3 and 4 say | solution file copied into main, test run, file restored (diff clean) |
| Reference answers: 10 tests, 0 failures | pass | `./gradlew -q :sim:solutionTest --tests 'sfz.derive.l01.*'` |

The containers ran under project `derive-01` and were removed with `down -v`.

Facts from sources read in this session:

| Fact | Source |
|---|---|
| Marz, 13 October 2011: immutable master dataset, batch layer on Hadoop recomputes views, speed layer with Storm and stores such as Cassandra for the last hours, query merges both | nathanmarz.com, "How to beat the CAP theorem" |
| Kreps, 2 July 2014: code in two systems "exactly as painful as it seems", not fixable; the four steps; "Maybe we could call this the Kappa Architecture"; 30 days of retention as example | O'Reilly Radar, "Questioning the Lambda Architecture" |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| DDIA 2nd edition says lambda has fallen out of use; DDIA's three conditions | Book not read in this session |
| Apache Beam 2.77.0 (October 2026) runs on Flink, Spark, Dataflow | No source read; not needed |
| A busy log of 50,000 records a second holds 130 billion records after a month | Arithmetic with no run; cut |
| Kreps "helped create Kafka at LinkedIn" | Not in the source read |
| Storm "hard to make exactly right"; Hadoop "hours late" as history | Cut; the text keeps what Marz's post says |
| PostgreSQL builds a new index by reading the table and catching up | Moved to derive-02, where it is measured |
| Dataflow model (Akidau 2015), Summingbird, "The Log" essay in Go deeper | No source read in this session |

## Spoken lines of the old video that the new text no longer supports

Video `kappa-reprocessing` (`web/video/kappa-reprocessing.vtt`):

1. "Jay Kreps, who helped build Kafka ... suggested it in 2014" The role at Kafka is not in the text (no source read); the year is correct.
2. "A busy log holds 130 billion lines after a month." Not measured; removed.
3. "It works under three conditions ... A crash halfway must not count anything twice." The three conditions came from DDIA, not read; the text keeps event time (measured) and points to the lesson on fault tolerance.
4. "And the daily takings don't change by a cent." Partly wrong: days 0 to 29 by event time stay the same, but day 30 changes (6,846.18 to 28,240.45) because more live payments arrive during the longer replay.

No line names a key or a date of the course.

## Checks

- `python3 site/validate.py content/lessons/derive-01.json`: 0 errors, 1 warning (the info line).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs derive-01 <scratch>`: 0 problems.
- Lab: solution tests 10 of 10 pass.

## Not tested

- The page in the site build (not run, as the task says).
- The paper boxes of parts 3 and 5 (no run possible); the Kotlin and SQL of the part 3 box are written for the box, not
  compiled.
