# store-03 The buffer pool (format 2)

Generator: `brief/gen/store03.py`. Record: `content/lessons/store-03.json`. Old record: format 1, 5 sections, opening,
closing, a stepper, flashcards, about 8,000 words.

## What changed

- 5 parts, 1,768 words of prose (365, 379, 343, 333, 348), same subjects and order: the pool, pins and dirty pages,
  the clock sweep, the ring buffer, two caches and asynchronous I/O. Part 1 (index 0) keeps the subject of the video
  `buffer-pool`.
- New keys: `format`, `before` (store-02, os-09), `analogy`, `in_your_world`, `mistake`, a figure for each part.
  Removed: `opening`, `closing`, `flashcards`, the stepper of the old section 3 (now a compare figure and a worked trace).
- The worked example is now a trace of one clock sweep (the old one was the pg_buffercache and pg_statio queries; those
  numbers were not measured again). The drill answer is read from the lab solution (`victim`).
- Lab task: same files and 13 tests, 5 steps and 3 hints. `needs`: JDK 21. No lab code, test or solution changed.
- Analogy: the desk with four places and a shelf across the room, the picture of the old video, with a hand on a book
  (pin), paper tabs (usage count) and a corner for books opened once (ring). No earlier lesson uses the desk; it is a
  daily scene that does what a fixed-size page cache does. The sticky note (a cache entry of the cache track) was not
  reused, because a frame is a fixed place with eviction, not one derived value.
- Minutes: 65, an estimate: 1,768 words (14), try boxes 24, lab 15, quiz 5, drill 4, video 4.8. Rounded to 65.

## Figures

| Part | Claim (title) | Kind | Reason |
|---|---|---|---|
| 1 Busy pages stay in the buffer pool | A miss in a full pool first removes a victim | Sequence | Q4: query, pool and drive talk in turns; the order (victim, write back, read) is the point. Named in the brief: a buffer pool miss and eviction |
| 2 Pins and dirty pages | A frame can leave only at pin count 0 | Flow | Q5: one frame changes state (pinned, unpinned and dirty, chosen, written back) |
| 3 The clock sweep picks the victim | The hand skips page 8 and evicts page 9 | Compare | Q3: the same three frames before and after one miss; the drawing shows which counts dropped and which frame changed |
| 4 A ring buffer stops a big scan | A scan of 7,680 pages leaves only 94 behind | Chart (bars) | Q1: three measured page counts to compare |
| 5 Two caches, and async reads | Under worker, the backend waits less itself | Chart (bars) | Q1: four measured times (middle of three runs) |

No isometric scene: Q6 is not the first yes for any part (part 5's path drive, page cache, shared_buffers has places,
but Q1 comes first for its numbers). `figshot.cjs store-03`: 0 problems; light and dark looked at.

## Measured facts (test Mac: Apple M2 Max, Docker 29.5.3, PostgreSQL 18.7, shared_buffers 128MB)

Raw output: `/private/tmp/claude-501/s/683815132202/scratchpad/w-store-01/s03a.txt`, `s03b.txt`. Boxes 1 to 4 ran one
time, in one psql session, as the text gives them; `docker compose -p store-03 ... -f <scratch>/port3.yml` (port 55722),
then `down -v`.

| Fact in the text | Result |
|---|---|
| payments: 1,280 pages; cold `shared read=1280`, `I/O Timings 0.119`; warm `shared hit=1280` | As in the text (old: 0.151) |
| Cursor pins pages 0 and 1, then 1 and 2; 0 after COMMIT | As in the text |
| Usage counts 2 (1277) / 3 (3), then 3 / 4, then 5 (1280); 14,857 frames at usage 0 | As in the text (old: about 14,800) |
| settlements: 60 MB, 7,680 pages; scan `shared read=7680`; after it payments 1280, settlements 94 cached | As in the text |
| scan_me: 731 MB, 93,504 pages, made in about 15 s | As in the text |
| Cold scan, worker (3 runs): 414, 439, 640 ms; I/O Timings 44, 65, 206 ms | Old: 370 to 410 ms, 17 ms |
| Cold scan, sync (3 runs): 485, 524, 591 ms; I/O Timings 179, 199, 267 ms | Old: 460 to 500 ms, 168 ms |
| Warm scan: worker 354 to 403 ms (I/O 3 to 24); sync 406 to 478 ms (I/O 131 to 167); `hit=94 read=93410` | Measured |
| Solution tests | 13 tests, 0 failures |
| Stubs | 13 tests, 13 failed |

The scan times of worker and sync overlap under the load of the other writers; the text says so and builds no claim on
them. The claim kept is that `I/O Timings` counts only the wait of the backend.

## Facts with a source and no run

| Fact | Source (read in this session) |
|---|---|
| An unpinned buffer can be reused at any instant; pin before lock; usage count up on pin, down in the sweep; ring of 256 KB for scans, VACUUM ring by `vacuum_buffer_usage_limit`, bulk writes 16 MB (at most 1/8 of shared_buffers); compaction needs pin, exclusive lock, refcount one | PostgreSQL REL_18_STABLE `src/backend/storage/buffer/README` |
| Bulk-read strategy when `nblocks > NBuffers / 4` | `heapam.c`, `initscan` |
| `BM_MAX_USAGE_COUNT 5`; state is one 32-bit value: 18 bits refcount, 4 usage, 10 flags | `buf_internals.h` |
| `no unpinned buffers available` after a lap (`trycounter`) | `freelist.c` |
| shared_buffers 128MB default, 25% start, over 40% unlikely to help; `io_method` worker default, io_uring, sync; `io_workers` 3; `effective_io_concurrency` 16 | PostgreSQL 18 docs, runtime-config-resource |
| pganalyze: 3.5 GB, io2 EBS 20,000 IOPS, cold count 15,071 / 10,052 / 5,723 ms | pganalyze blog |
| mmap problems: dirty page written at any time, page-fault stalls, SIGBUS, databases moved away | Crotty, Leis, Pavlo, CIDR 2022 (`pdftotext`) |

## Removed claims

| Claim | Reason |
|---|---|
| An 8 KB read from NVMe takes about 100 microseconds | No run, no source |
| mmap 2 to 20 times slower than direct I/O | Not found in the part of the paper read; removed |
| MySQL 8.4 `innodb_flush_method` O_DIRECT by default | The docs page did not load the entry |
| Docker blocks io_uring: `FATAL: could not setup io_uring queue` | Not run in this session |
| With parallel workers, about 280 pages stay | Not run |
| The ring grows in PostgreSQL 18 to fit reads in flight (94 pages) | No source read; the text says the 94 is larger than 256 KB and that the lesson did not measure why |
| pg_statio hit rates 91% and 57% (old worked example) | Not run again; worked example replaced |
| LRU-K, 2Q, MyRocks, Pavlo blog, PostgreSQL 19, `debug_io_direct`, `io_combine_limit`, `pg_aios`, MongoDB MMAPv1 | No source read in this session |

## Spoken lines of the old video that the new text no longer gives

Video `buffer-pool` (`web/video/buffer-pool.vtt`):

1. "Reading one 8 KB page from a fast SSD takes about 100 microseconds." No source; removed.
2. "One more honest detail: those first 1,280 reads took 0.15 milliseconds in all." The new run gave 0.119 ms.
3. "Once memory filled up, they were 2 to 20 times slower." Not checked in the paper; removed.
4. "A 2 TB table won't fit in a server's 64 GB of memory." Not wrong; not in the new text.

## Checks

- `python3 site/validate.py content/lessons/store-03.json`: 0 errors, 1 warning (info line).
- `figshot.cjs store-03`: 0 problems.

## Not tested

- The page in the site build. No stage.
- io_uring (not run). The asynchronous I/O timings are noisy: six writers shared the computer.
