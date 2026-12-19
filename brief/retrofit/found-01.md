# found-01 What a data system is: records, derived data and two kinds of work (format 2)

Generator: `brief/gen/found01.py`. Record: `content/lessons/found-01.json`. No stage (left out, as the task says).

## What changed

- 4 parts, 1,484 words of prose (369, 355, 393, 367). Each part starts with the action or the answer and ends with one
  "Next action:" line. No opening, closing, aside, stepper or flashcards. No `before`: this is the first lesson of the
  course, and no quiz question has `from` (the validator allows that for the first lesson of a track).
- Part 2 (index 1) keeps the subject of the video `derived-data`: systems of record and derived data.
- The old part 5 ("How the rest of the course builds on this picture", a course map) is out. It is not a subject of the
  title and has nothing to measure; the site shows the course map.
- The old SQL `compare` (OLTP and OLAP queries) is out: the queries were never run, and the part keeps the table.
- One running example: the café payment program, `payments.log`, `m-cafe`, the refund of 40.00 (the data of the demos).
- The try box of part 4 is a paper exercise (seven stores); the other three run the demos of the old lesson.
- The lab task is the same task (same files, same 10 tests) in 5 steps (was 6) and 3 hints (was 4).
- No lab code, test, demo or solution changed.
- Minutes: 55, an estimate: 1,484 words at 130 a minute (11.4), try boxes 16, lab 5 steps (15), quiz and guess 6,
  drill 4, video 5.0 (`derived-data`, 4 min 59 s). Total 57.4, rounded to 55.

## Analogy

A notebook by the till of the café (the system of record, `payments.log`), an index at the back of it, and a sticky
note by the till with the balance (the cache). Why: the course already uses the notebook for a log that only grows (the
write-ahead log, the decision log), and here the record is such a log, so it is the same picture for the same idea. The
café and its card payments are the payment scene that the course uses elsewhere. The old video uses the same notebook
and sticky note, so the video and the text agree. New picture that later lessons can reuse: the sticky note = a cache
(derived data that a person can throw away and write again from the notebook). Where it breaks: the program changes its
copies after each payment with no person who looks, so a lost update message is the danger.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 One file grows an index, a cache, a queue and a batch job | A scan grows with the file, and a lookup through the index stays near 2 µs | Chart (bars) | Q1: four measured times to compare (scan and lookup, at 1,000,000 and 5,000,000). The lookup bars are too short to see, and that is the point |
| 2 Systems of record and derived data | The refund reaches the log, its message to the cache is lost, and the cache keeps 49.00 | Sequence | Q1 no (two numbers), Q2 no, Q3 no (one run, one order of events), Q4 yes: code, log, views and cache in turns; the order (log first, views second, lost message) is the point |
| 3 Two kinds of work | A row layout reads all 17 fields of each payment, and a column layout reads 3 | Compare | Q1 no (the times are two numbers, in the text), Q2 no, Q3 yes: the same payments in two layouts; the drawing shows what the scan reads |
| 4 Warehouses, lakes and lakehouses | A lakehouse swaps one metadata pointer, so a reader sees the old table or the new one | Compare | Q3: the same table update in two versions (a folder with no list, and a metadata swap); the drawing shows where the change happens |

No isometric scene: question 6 is not the first "yes" for any part. `figshot.cjs found-01`: 0 problems. Light and dark,
wide and phone looked at.

## Measured facts (test Mac: Apple M2 Max, `sysctl -n machdep.cpu.brand_string`)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-found-01/run/`. Other writers ran builds at the same time.

| Fact in the text | Result | Command |
|---|---|---|
| Solution passes all 10 tests | 10 tests, 0 failures (DerivedViewsTest 9, RebuildPropertyTest 1), BUILD SUCCESSFUL | `./gradlew :sim:solutionTest --tests 'sfz.found.l01.*'` |
| Stubs fail all 10 (lab step 1) | 10 tests completed, 10 failed, each with `NotImplementedError` | `./gradlew :sim:test --tests 'sfz.found.l01.*'` |
| 1,000,000 payments, 45.6 MB; scan 44 to 50 ms; index build 99 to 107 ms; lookup 1.2 to 1.4 µs; speed-up 31,849x to 39,637x | runs: 50/107/1.3, 44/99/1.4, 46/104/1.2 | OneFileDemo, three runs |
| 5,000,000 payments, 227.9 MB; scan 206 to 277 ms; build 567 to 1345 ms; lookup 1.5 to 3.0 µs | runs: 206/567/1.5, 215/1345/2.3, 277/849/3.0 | OneFileDemo `-Pargs=5000000`, three runs |
| 200 questions at 46 ms = 9.2 s of reading each second | arithmetic on the median | |
| Stale cache 4900 against log 900, 900 after the rebuild; daily totals 4900, -4000, 1250 | same output in two runs (no random part) | RebuildDemo |
| Lookup 53 to 151 ns; row layout 5.2 to 7.2 ms; column layout 3.1 to 3.5 ms; 4.7% of 2,405 | runs: 68/5.2/3.1, 151/7.2/3.4, 53/5.8/3.5 | TwoKindsDemo, three runs |
| 17 fields, 97 bytes of fields (8 Int, 8 Long, 1 Boolean), the question needs 9 bytes | counted from `TwoKindsDemo.kt` (not a run) | |

Changed from the old lesson: scan "44 ms" is now a range 44 to 50 ms; index build "104 ms" is 99 to 107 ms; lookup
"1.1 µs" is 1.2 to 1.4 µs; 5,000,000 scan "252 ms" is 206 to 277 ms and build "730 ms" is 567 to 1345 ms; operational
lookup "about 42 ns" (old range 20 to 60 ns) is 53 to 151 ns; row "5.7 ms" is 5.2 to 7.2 ms; column "3.5 ms" is 3.1 to
3.5 ms; "about 110 bytes" a row is now 97 bytes of fields, counted from the code.

## Facts with a source and no run (part 4, the text says "Not measured")

| Fact | Source, read in this session |
|---|---|
| The first generation: warehouses fed by ETL from operational databases | Lakehouse paper (Armbrust, Ghodsi, Xin, Zaharia, CIDR 2021), section 1 |
| Lakes started with Hadoop and HDFS; from 2015 cloud object stores (S3, ADLS, GCS) replaced HDFS; the two-tier lake plus warehouse; warehouse data is stale | same, section 1 |
| On S3 or HDFS, an update of a table that spans many files is not atomic; metadata layers give transactions, versions, time travel; Delta Lake started at Databricks in 2016, Iceberg at Netflix | same, section 3.2 |
| A writer makes a new metadata file and commits by an atomic swap of the metadata pointer; a reader uses the snapshot current when it loaded the metadata | Apache Iceberg table spec, "Overview" and "Optimistic Concurrency" |

## Removed claims, with the reason

| Claim | Reason |
|---|---|
| The email company takes 800 ms to reply | No source and no run; the text says "a slow email service" |
| The file was in memory because the operating system keeps recent files there, so a disk scan is slower | Not measured |
| The data warehouse dates from the late 1980s and early 1990s; lakes "in the 2000s" | No source read (the paper gives no decade for warehouses) |
| Lakes hold images; nothing checks structure; people who build models get raw data | Cut for length; schema-on-read stays as "the reader decides" |
| Stonebraker and Çetintemel, "One size fits all" (2005); ELT; HTAP; Pinot, Druid, ClickHouse; reverse ETL; Hadoop and Google papers (old Go deeper) | No source read in this session |
| DDIA 2nd edition, chapter 1 (old ref) | Not read in this session; the definitions stand on the demos |
| Two thousand shops refresh every 10 seconds | Made-up load with no run; cut |
| The old course map (four parts, tracks) | Out with the old part 5 |

## Spoken lines of the old video `derived-data` that the new text does not support

(`web/video/derived-data.vtt`)

1. "The program updates its copies on its own, thousands of times a second." No source or run; the text no longer
   gives a rate.
2. "The index adds line 3." The text and the demo have seven records, and the refund is record 7 (offset 6).
3. "Three lines take no time. Years of payments can take hours." The text gives a measured rebuild (99 to 107 ms for
   1,000,000 ids) and no "hours".
4. "Rebuild it, don't retype it." A contraction; the fact is right.

No line names a key or a date. The numbers 49.00, 40.00 and 9.00 agree with the demo (4900, 4000, 900 cents).

## Checks

- `python3 site/validate.py content/lessons/found-01.json`: 0 errors, 1 warning (the info line of lessoncheck).
- `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs found-01 <scratch>`: 0 problems.
- Lab: solution 10 of 10 pass; stubs 10 of 10 fail.

## Not tested

- The counts of the lab steps after a half-done stub (the text gives none).
- The page in the site build (not run, as the task says).
- The Iceberg and lake facts of part 4 (sources only).
