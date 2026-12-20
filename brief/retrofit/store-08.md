# store-08 Indexes for text, time and vectors (format 2)

Generator: `brief/gen/store08.py`. Record: `content/lessons/store-08.json`. No stage.

## What changed

- 4 parts, same subjects and order (words, time, map, meaning). Part 4 (index 3) keeps the video `hnsw-search`.
  Each part is now under 400 words; the old parts were about 900. Moved to `deeper`: percentile sketches, Hilbert
  curves, IVF. Removed: opening, closing, flashcards, stepper.
- New: `before` (store-07, store-05), `analogy`, `in_your_world`, `mistake`. Compare (GIN against OpenSearch) and
  worked (geohash in Kotlin) kept, both run again.
- Lab: same files and 17 tests, 5 steps, 3 hints, no Docker. No lab code, test or solution changed.
- Minutes: 65, an estimate: prose about 11.6, try boxes 22, lab 15, quiz 5, drill 5, video 4.8.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Inverted index | Each word points to the names that hold it | Anatomy | Q2: one data structure and its parts (tokens, posting lists) |
| 2 Chunks | A query for 09:00 opens 1 chunk of 24 | Anatomy | Q2: one table and its parts (24 chunks), the chunk of the query accented |
| 3 GiST | GiST reads 8 pages for the box; the B+tree 22 | Chart (bars) | Q1: measured page counts; 8,334 (no index) in the caption so the bars stay readable |
| 4 HNSW | With a filter, 4 of the 10 rows came back | Chart (bars) | Q1: measured row counts; the HNSW walk itself is in the video |

No isometric scene: Q1 or Q2 is the first yes in each part. `figshot.cjs store-08`: 0 problems; light and dark viewed.

## Measured (test Mac: Apple M2 Max; Docker, project `store-08`, port 55727, `down -v` after each)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-05/s8o*.out`.

| Fact | Result | Old text |
|---|---|---|
| OpenSearch 3.9.0, Lucene 10.5.1: tokens, scores 0.62533486 / 0.5064695 / 0.4883092, typo 0.44316083 / 0.27358398, explain idf 0.875, k1 1.2, b 0.75, dl 2, avgdl 4.2 | 3 runs, same | same |
| `refresh_interval` default `1s` | `_settings?include_defaults` | from docs |
| TimescaleDB 2.31.0 on PG 18.6: load 0.7 s, 24 chunks, 1 chunk in plan, buckets, 72 hourly rows, 18 dropped, 64,800 left, 259,200 summarised | 1 run (fixed seed, no timing) | "a few seconds" |
| PG 18.7 GiST: B+tree 22 pages, GiST 8, 4,098 in band, nearest 5 12 pages 0.13 to 0.17 ms, no index 8,334 pages 122 to 131 ms; sizes 30 MB / 64 MB | 3 runs | 8,337 pages (now 8,334) |
| Geohash u173z, corners u173t and u17d0, cell 0.044 degrees | Python and the Kotlin code of the worked example (kotlin script) | same |
| GIN ts_rank 0.1878; websearch_to_tsquery 4 rows | 1 run | same |
| pgvector 0.8.7: exact 2,138 pages 7.5 to 7.9 ms; build 4.2 to 4.3 s; HNSW 632 to 793 pages 0.33 to 0.38 ms; recall@10 0.940 / 0.950 / 0.955 at 10, 1.000 at 40 and 200; filter 4.0, relaxed and strict 10.0; 17 MB / 41 MB | 3 builds | 654 pages, 0.89 recall, 4.46 s |
| Lab solution tests | 17 tests, 0 failures | |
| Lab stubs | 17 completed, 14 failed | "three pass" (same) |

## From sources read in this session

| Fact | Source |
|---|---|
| Refresh makes buffered documents searchable segments; every second when not set | OpenSearch Refresh Index API |
| GIN, Generalized Inverted Index | PG 18 gin.html |
| GiST balanced tree template | PG 18 gist.html |
| Continuous aggregates kept fresh | TimescaleDB docs |
| H3: 16 resolutions, 122 = 110 + 12, 7 children, res 9 0.105 km² | h3geo.org restable |
| pgvector m 16, ef_construction 64, ef_search 40; filtering after the scan, "only 4 rows" | pgvector 0.8.7 README |
| Iterative scans since 0.8.0; **pgvector 1.0.0 (2026-12-08) enables them by default for HNSW** | pgvector CHANGELOG (new fact) |
| HNSW 2016 by Malkov and Yashunin | arXiv 1603.09320 |
| DiskANN 64 GB, over 5,000 qps, under 3 ms | NeurIPS 2019 paper |

## Dropped

- Tiger Data rename, June 2025 (no source found).
- Lucene TieredMergePolicy numbers, delete bitmap details, posting-list compression (no source read now).
- DiskANN 95% recall@1, halfvec and binary quantization, product quantization 2011, the "while this lesson was written" note (cut for length, no source read now).
- "the photo app found the dogs" and the 173 million rounding (now 172,800,000, arithmetic).

## Video `hnsw-search` (section 3): wrong spoken lines

- "In the lab, the walk read 654 pages": three builds gave 632 to 793.
- "In the lab, with a beam of 10, the walk found 89 percent of the true top 10": three builds gave 94 to 95.5 percent.
- The quick check ("Your search returns 89 percent ... raising it from 10 to 40 found all 10") ties to the old 89.
- "Since pgvector 0.8.0, an iterative scan keeps walking": still right for the pinned 0.8.7, but pgvector 1.0.0 turns
  it on by default, so "nothing warns you" is version-bound.
Right: 2,138 pages, about 8 ms, 41 MB for 17 MB, 4 of 10, defaults 16 and 40, the 2016 paper.

## Analogy

A road atlas: the street index at the back (inverted index), pages inside region pages (R-tree), motorway then main
road then streets (HNSW layers, the picture of the video). It breaks at time. No earlier lesson uses an atlas.

## Not tested

The page. Box 2 (TimescaleDB) ran once: fixed seed, no timing. OpenSearch scores on another Lucene version.
