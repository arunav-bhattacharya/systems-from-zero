# store-11 Column stores and compression (format 2)

Generator: `brief/gen/store11.py`. Record: `content/lessons/store-11.json`. No stage.

## What changed

- 5 parts, same subjects and order as the old 5 sections (389, 408, 399, 343, 375 words): row vs column layout,
  lightweight encodings (part index 1 keeps the video `column-compression`), zone maps and BRIN, Snowflake and
  Redshift (sources only), where each layout belongs (what column stores are bad at).
- New keys: `format`, `before` (store-02, store-09), `analogy`, `in_your_world`, `mistake`, figures. Removed:
  `opening`, `closing`, `flashcards`.
- Try SQL of boxes 1 and 3 is the old SQL unchanged (checked byte for byte); box 2 is the DuckDB demo; box 4 is new
  (a paper exercise on Snowflake pruning, answer in `expect`).
- Drill answer read from the solution `Column.kt` with `block()`. No lab code, test or solution changed.
- Dropped claims (no run, no source read now): PAX (Ailamaki 2001); the list of Parquet encodings; "Why DuckDB" link.
- Minutes: 60, an estimate: 1,914 words at 130 a minute (15), try boxes (17), lab 5 steps (15), quiz 5, drill 4,
  video 5.4. Rounded to 60.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Layout | A sum reads every row, or one column | Compare | Q3: the same rows in two layouts; the accent marks the one array the sum reads |
| 2 Encodings (video) | Four currencies become 2-bit codes and one key | Compare | Q3: one column before and after dictionary encoding |
| 3 Zone maps | Zone maps skip 7 of 9 row groups in time order | Compare | Q3: the same 9 row groups, in load order and shuffled; measured 2/9 vs 9/9 |
| 4 Cloud | none | `no_figure` | Facts only from docs; the mechanism is figure 3 at file size |
| 5 Where | Rows go to the column store in large batches | Flow | Q4: a path in order (API, PostgreSQL, batch, column store). Not isometric: no place matters |

## Measured (test Mac: Apple M2 Max, PostgreSQL 18.7, compose project `store-11`, port 55730, `down -v` after)

| What | Result |
|---|---|
| Box 1 heap | 66 MB, 8,404 pages; row 64 bytes, amount 8 bytes |
| Box 1 sum | `Buffers: shared hit=8404` |
| Box 3 BRIN | 24 kB; one day: `Heap Blocks: lossy=512`, `Buffers: shared hit=517`, removed 17,728, 43,200 rows |
| Box 3 B+tree | 21 MB |
| Box 3 shuffled | `lossy=8384`, removed 956,800, 43,200 rows |
| DuckDB demo (2 runs, identical output) | DuckDB v2.0.0, 5.5 MB; BitPacking ×4, DICT_FSST ×2; 9 row groups of 122,880; 2/9 vs 9/9 row groups, 43,200 rows |
| Lab l11 solution | 11 tests, 0 failures, 0 errors |
| Lab l11 stubs | 11 of 11 failed |

The 2,144 / 60 / 12-bit numbers of part 2 are the assertions of `ColumnChunkTest`, which pass.

## Facts from sources read in this session (not measured)

- DuckDB blog 2022 (lightweight compression): general compression slow to undo, needs blocks of at least 256 kB,
  hides patterns; DuckDB picks the best method per segment; methods RLE, bitpacking, dictionary, FOR, FSST, Chimp, Patas.
- Snowflake micro-partitions docs: 50 to 500 MB uncompressed; range of values and distinct count per column; 1/8760
  for one hour of a year; partitioned in insert/load order; clustering depth 1 or more, smaller is better; delete of
  all rows is metadata only.
- Redshift sort keys docs: 1 MB blocks, min and max per block; five years by date, one month removes up to 98%;
  compound vs interleaved; `SORTKEY AUTO` recommended.
- PostgreSQL 18 BRIN docs: 128 pages per range by default.
- Parquet file format: row groups, a chunk per column in each row group (from the layout diagram).

## Spoken lines of `column-compression` that the lesson no longer gives

None is wrong. The video's 5.5 MB and 66 MB agree with the new runs; its byte counts are arithmetic on a hand
example; its 256 KB agrees with the DuckDB blog.

## Analogy

Shoebox of receipts cut into strips, filed in binders (the picture of the old lesson and the video). Rule 7: a
receipt is already a payment row (sql-04, sql-08); the tray (group) is not used. It breaks at compression, and the
text says so.

## Not tested

Snowflake and Redshift (no account). Box 4 is a paper exercise. The page build (not allowed for writers).
