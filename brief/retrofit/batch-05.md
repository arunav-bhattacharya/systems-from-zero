# batch-05 Columnar files: Parquet internals and pushdown (format 2)

Generator: `brief/gen/batch05.py`. Record: `content/lessons/batch-05.json`. No stage.

## What changed

- 4 parts in the old order (366, 330, 301, 372 words), titles 40 characters or fewer. Part 3 (index 2) keeps the
  subject of the video `parquet-pushdown`: min and max in the footer, sorted against random rows.
- Analogy kept: moving boxes labelled with a range (a daily scene, the same picture as the video). It stands for
  one idea only, min and max per row group.
- `before`: batch-04, batch-01. Removed: aside, stepper, flashcards, ORC/Avro section of Go deeper.
- Encodings as a table in the text; bars only for the status chunk.
- Lab: 5 steps (was 6), 3 hints (was 4). No lab code, test or solution changed.
- Minutes: 55, an estimate: parts 10.5, tries 15, lab 15, quiz 5, drill 4, video 4.6.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Layout | The map of a Parquet file is at its end | Anatomy | Q2: one file and its parts in order; accent on the footer |
| 2 Encodings | Codes and sorting shrink the status column | Bars | Q1: three measured sizes of one chunk; accent on the plain bar (the 99-byte bar is too thin to carry it; caption says so) |
| 3 Skipping | Sorted rows let the footer rule out row groups | Compare | Q3: same rows in two orders; range bars against the 240,000 line; accent on the one row group read |
| 4 Pushed, not skipped | Three of four pushed filters still read all rows | Bars | Q1: four measured row counts; accent on the INT96 bar, the surprise |

No isometric scene: Q6 never first. `figshot.cjs batch-05`: 0 problems; looked at light and dark, wide and phone.

## Measured facts (test Mac Apple M2 Max; Spark 4.1.4 local, DuckDB JDBC 2.0.0.1, JDK 21)

Raw: `/private/tmp/claude-501/s/683815132202/scratchpad/w-batch-01/{sol05,stub05,demo05}.txt`; footer queries with
the same DuckDB 2.0.0.1 jar from the Gradle cache (`q/Q.java`, `R.java`, `T.java` in that folder).

| Fact | Result |
|---|---|
| Solution tests | ParquetFooterTest 8 tests, 0 failures; stubs 8 completed, 8 failed |
| FooterDemo | 3,631,674 bytes; tail `0b 09 00 00 50 41 52 31`; footer 2,315 bytes at 3,629,351; offsets and min/max as in the text |
| EncodingsDemo | status 1,254,547 / 25,577 / 99; payment_id 802,839 / 469; amount 802,839 / 238,907 / Snappy 476,459 / Zstd 309,537 |
| Footer ranges, both files | as in the compare block (sorted 100..63,031, 63,033..125,677, 125,677..188,240, 188,241..250,099; random 100..250,095 etc.; random payment_id 0..100,351 ... 301,056..399,999) |
| SkippingDemo, 3 runs | identical: sorted 98,944 rows, 382.7 kB; random 400,000 rows, 2.3 MB; 16,200 match |
| Row group 3 chunk sizes | merchant_id 113,895, amount_cents 252,426 |
| PushdownDemo | 31,502 / 200,000 / 200,000 / 200,000 rows handed on; matches 28,568, 28,568, 414, 28,568 |
| Stats of created_at | INT96 file: 0 of 28 chunks with min; TIMESTAMP_MICROS file: 22 of 22 (type INT64) |
| Bloom filters in sorted.parquet | on merchant_id, card_country, status; none on payment_id, amount_cents |

## Lines with a source and no run

| Fact | Source |
|---|---|
| Metadata after the data for single pass writing; PAR1, 4-byte little-endian length | Parquet file format docs |
| Row groups 512 MB to 1 GB recommended | Parquet configurations docs |
| Dictionary fallback to plain; RLE/bit-packing hybrid for codes; DELTA_BINARY_PACKED | Parquet encodings docs |
| Page index: bounds per page, near the footer, can be shortened | Parquet page index docs |
| Spark defaults: codec snappy, filterPushdown true, outputTimestampType INT96 (non-standard) | Spark Parquet docs |
| parquet.block.size 128 MB, bloom filter off, columnindex truncate 64 | parquet-java parquet-hadoop README |
| "number of output rows" in the Spark UI SQL tab; DuckDB `EXPLAIN ANALYZE` reports bytes | Not run now (kept from the old lesson as a pointer; the demos read the same metrics in code) |

## Removed claims

| Claim | Reason |
|---|---|
| A 10 GB file needs 10 GB of writer memory | Arithmetic illustration, cut |
| "Readers often fetch a bigger piece of the end" | No source read |
| parquet-java keeps no min or max for INT96 | Replaced by the measured 0 of 28 chunks |
| TIMESTAMP_MICROS "skips about five of every six row groups" | Replaced by the measured 31,502 of 200,000 rows |
| ORC stripes, Avro row format, Kafka/Iceberg use Avro | Not read now |
| parquet.statistics.truncate rounding up the max | README gives 2147483647 for statistics, so cut; kept only the page index 64 bytes |

## Spoken lines of the old video

Video `parquet-pushdown` (`videos/captions/ParquetPushdown.vtt`): no spoken line is wrong. Checked against runs:
383 kB and 2.3 MB, 16,200 rows, row group ranges, 788,725 bytes for the six chunks of row groups 2 and 3
(merchant_id, status, amount_cents), 199,296 rows unpacked and 160,308 matches for amounts above 150,000,
96% thrown away, 98,944 rows, merchant 0 to 499, amounts below 50,000 in row group 0 only.
Lines no longer in the text (still true): the 150,000 example and its byte and row counts.

## Not tested

- The site build. Reads over S3. The Spark UI metric (not opened).
