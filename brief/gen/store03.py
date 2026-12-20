"""Lesson store-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store03.py

The running example: a `payments` table of 200,000 rows (1,280 pages) and a nightly `settlements` table of 60 MB in
PostgreSQL 18 with the default shared_buffers of 128 MB, and the buffer pool of the lab
(labs/internals/src/main/kotlin/sfz/store/l03/BufferPool.kt). Each number and each output in the text comes from a run
on the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/store-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, flow, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()
PG = "https://www.postgresql.org/docs/18/"
SRC = "https://github.com/postgres/postgres/blob/REL_18_STABLE/src/"


def psql(src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": "psql", "src": src.strip() + "\n"}


# ------------------------------------------------------------------ part 1 (the video "buffer-pool" sits here)
S0 = """Keep a fixed number of page-sized frames in memory, and a map from each page number to its frame. A read that finds its page there costs no trip to the drive.

Each query reads pages, and queries come back to the same pages. Think of the top of each index, the payments of today, the card limits. A database bigger than RAM cannot keep each page in memory. So the cache has a fixed size, and when it is full, a page must leave.

That cache is the buffer pool:

- A frame is one page-sized place in memory.
- The page table maps a page number to its frame.
- A hit finds the page in the page table, and no I/O occurs.
- A miss takes a frame, reads the page from the drive into it, and writes it in the page table.
- When each frame holds a page, the miss first picks a victim, a page that leaves.

The figure shows one miss with a full pool. If the victim changed in memory, the pool writes it to the drive before it reads the new page.

In PostgreSQL, the pool is `shared_buffers`, one block of shared memory for all backends. The default is 128 MB, so 16,384 frames of 8 KB. `EXPLAIN (ANALYZE)` shows `shared hit` for pages found in the pool and `shared read` for misses.

On the test Mac, a table `payments` of 200,000 rows took 1,280 pages. After `pg_buffercache_evict_relation`, the first count showed `shared read=1280`, and the second showed `shared hit=1280`.

Look at the time of those reads: 0.119 ms for 1,280 pages. The drive was not involved. PostgreSQL reads through the page cache of the kernel, and the pages were still there. The last part of this lesson comes back to that.

Why does the database not leave all caching to the kernel? It knows which pages a query uses now. It also knows that a changed page must not reach the drive before its log record. The next parts give each frame the fields for that.

Next action: run the box, and write the Buffers line that you expect for each of the two counts."""


def fig0(wide):
    return sequence(
        "Sequence with three parties: the query asks the buffer pool for page 42. Each frame is full, so the pool picks "
        "page 13 as the victim. Page 13 is dirty, so the pool writes it to the drive, then reads page 42 into its frame "
        "and gives the query that frame, pinned. A second fetch of page 42 is a hit with no I/O.",
        [("Query", "sky"), (("Buffer pool", "Pool"), "butter"), ("Drive", "stone")],
        [("call", 0, 1, "fetch(42)"), ("note", 1, ("miss, each frame full", "miss, pool full"), "butter",
                                               ("victim: page 13, dirty", "victim: page 13")),
         ("call", 1, 2, ("write page 13", "write 13")), ("call", 1, 2, ("read page 42", "read 42")),
         ("reply", 2, 1, ("page 42", "42")), ("reply*", 1, 0, ("frame, pinned", "pinned frame")),
         ("call", 0, 1, "fetch(42)"), ("reply", 1, 0, ("hit, no I/O", "hit"))], wide=wide)


FIG0 = figure(
    "A miss in a full pool first removes a victim",
    "The calls of two fetches of page 42, from the top to the bottom. Page 13 changed in memory, so it is dirty.",
    fig0(True), fig0(False),
    "The order of `BufferPool.fetch` in the lab. A clean victim is dropped, with no write.")

TRY0 = psql("""
CREATE TABLE payments AS
  SELECT g AS id, 'card-' || (g % 5000) AS card, (g % 997) * 100 AS amount_cents
  FROM generate_series(1, 200000) g;
VACUUM payments;
SELECT pg_relation_size('payments') / 8192 AS pages;

SELECT buffers_evicted FROM pg_buffercache_evict_relation('payments');
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT count(*) FROM payments;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT count(*) FROM payments;
""")

# ------------------------------------------------------------------ part 2
S1 = """Pin a page while you use it, and the pool never chooses it as the victim. Mark a page dirty when you change it, and the pool writes it back before the frame is used again.

Why a pin? Query A fetches page 12 and reads a row from its frame. Query B misses, and the pool reads page 99 into the same frame. Query A now reads bytes of page 99 as its row. A flag "in use" is not enough either: two queries fetch page 12, the first one clears the flag, and the second one still reads.

So each frame has a pin count:

1. `fetch` adds 1 to the pin count, and `unpin` takes 1 away.
2. A frame with a pin count above 0 is never a victim.
3. The PostgreSQL README of the buffer manager says it: an unpinned buffer can be reused for a different page at any moment.

An UPDATE changes bytes in the frame, not on the drive. A write after each change costs a page write for each change. So the pool marks the frame dirty, and it writes the page one time, when the frame leaves or at a checkpoint. The caller reports a change with `unpin(pageId, dirty = true)`. The flag stays set: a later `unpin` with no change must not clear it, or the change is lost. The lab test `a clean unpin does not undo an earlier dirty unpin` checks it.

A pin is a promise to give the page back. Code that returns early on an error and skips `unpin` leaves the frame pinned. When each frame is pinned, a miss has no frame. The lab throws `NoFreeFrameException`, and the PostgreSQL source raises `no unpinned buffers available`.

On the test Mac, a cursor that stopped after 3 rows of `payments` pinned pages 0 and 1. After 300 more rows, the pins were on pages 1 and 2. After COMMIT, no page of `payments` was pinned.

A pin is not a lock. The README says that a backend takes a content lock to read or change the bytes of a page. It must hold a pin first.

Next action: open the cursor of the box, and write how many pages you expect to be pinned."""


def fig1(wide):
    return flow("Flow of one frame: fetch(12) gives pin count 1 and usage 1. unpin(12, dirty) gives pin count 0 and the "
                "dirty flag, the only state where the frame can leave. The clock hand takes it at usage 0. The page is "
                "written back one time, and the frame takes a new page.",
                [("fetch(12)", "pin 1, usage 1", "lilac"), (("unpin, dirty", "unpin(12, dirty)"), ("pin 0, can leave", "pin 0: it can leave"), "acc"),
                 (("hand takes it", "the hand takes it"), "usage 0", "butter"),
                 (("write back", "write back, then reuse"), ("once, then reuse", "one write"), "mint")], wide=wide)


FIG1 = figure(
    "A frame can leave only at pin count 0",
    "The states of one frame in the lab pool, from left to right.",
    fig1(True), fig1(False),
    "The rules of the lab tests. A clean frame skips the write.")

TRY1 = psql("""
BEGIN;
DECLARE c CURSOR FOR SELECT * FROM payments;
FETCH 3 FROM c;
SELECT relblocknumber, pinning_backends FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') AND pinning_backends > 0;

MOVE 300 IN c;
SELECT relblocknumber, pinning_backends FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') AND pinning_backends > 0;
COMMIT;

SELECT count(*) AS pinned FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') AND pinning_backends > 0;
""")

# ------------------------------------------------------------------ part 3
S2 = """Let a clock hand go round the frames. It skips each pinned frame, takes one credit from each other frame, and evicts the first unpinned frame at 0. That is the clock sweep of PostgreSQL.

Why not LRU, least recently used? An exact LRU keeps the frames in a list by last use, so each hit moves a frame to the front. Each read is then a write to one shared list, under one lock. With many cores, that lock is where they all wait.

CLOCK gives most of the effect for less. A hit only marks its own frame. Only a miss moves the hand. The PostgreSQL source gives the rules:

1. Each frame has a usage count. A load sets it to 1, and each pin adds 1, up to 5 (`BM_MAX_USAGE_COUNT`).
2. The hand moves on from where it stopped. It skips a pinned frame and keeps its count.
3. An unpinned frame with a count above 0 loses 1. The first unpinned frame at 0 is the victim.
4. After a full lap with only pinned frames, the sweep stops with `no unpinned buffers available`.

The usage count, the pin count and the flags share one 32-bit number in `buf_internals.h`: 18 bits, 4 bits and 10 bits. So a hit changes one number on its own frame.

A page that is used often keeps credits and survives several sweeps. A page that one query touched once falls to 0 and leaves first. The cap of 5 keeps it fair: a page read a million times in the morning still leaves after five sweeps in the afternoon.

On the test Mac, the pages of `payments` had usage 2 after one read and one hit. They had 3 after one more scan, and 5 after four more. The 3 pages that the cursor pinned were 1 higher until the cap. `pg_buffercache_usage_counts()` showed 14,857 of 16,384 frames at usage 0: frames that a miss takes with no eviction.

Next action: trace the figure, then run the box and read the usage counts."""


def sweep_panel(after):
    def draw(s, x, y):
        frames = [("page 7", "usage 1" if after else "usage 3", "lilac"),
                  ("page 8", "pinned", "stone"),
                  ("page 20" if after else "page 9", "usage 1", "acc" if after else "lilac")]
        for k, (t, sub, hue) in enumerate(frames):
            s.card(x + 4 + k * 106, y + 6, 100, 50, t, hue, sub=sub)
        s.text(x + 160, y + 82, "hand back at page 7" if after else "hand at page 7", "cap")
    return draw


L2 = ("Two versions of a pool of three frames. Before the miss of page 20: page 7 at usage 3, page 8 pinned at usage 0, "
      "page 9 at usage 1, and the hand at page 7. After two laps: page 7 at usage 1, page 8 untouched, and page 20 in the "
      "frame of page 9, the victim.")
V2 = [("Before fetch(20)", sweep_panel(False)), ("After two laps", sweep_panel(True))]
FIG2 = figure(
    "The hand skips page 8 and evicts page 9",
    "Three frames and the clock hand, before and after one miss. Each lap takes one credit from each unpinned frame.",
    compare(L2, 96, *V2), compare(L2, 96, *V2, wide=False),
    "The rules of `freelist.c` in PostgreSQL 18. Lap 1: page 7 to 2, page 9 to 0. Lap 2: page 7 to 1, page 9 is the victim.")

TRY2 = psql(r"""
SELECT usagecount, count(*) AS buffers FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') GROUP BY 1 ORDER BY 1;

SELECT count(*) FROM payments \g /dev/null
SELECT usagecount, count(*) AS buffers FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') GROUP BY 1 ORDER BY 1;

-- four more times, then look again
SELECT count(*) FROM payments \g /dev/null
SELECT count(*) FROM payments \g /dev/null
SELECT count(*) FROM payments \g /dev/null
SELECT count(*) FROM payments \g /dev/null
SELECT usagecount, count(*) AS buffers FROM pg_buffercache
WHERE relfilenode = pg_relation_filenode('payments') GROUP BY 1 ORDER BY 1;

SELECT * FROM pg_buffercache_usage_counts();
""")

# ------------------------------------------------------------------ part 4
S3 = """Give a large sequential scan a small ring of frames of its own. Then a nightly report reads the full table, and the busy pages stay in the pool.

Why is the clock not enough? A nightly report over a table of settlements reads each page one time. Each read is a miss, and millions of misses push the hand round the pool again and again. A page at usage 5 is gone after five laps, and a large scan makes those laps fast. Each page of the busy tables leaves, and the next lookups miss. That is sequential flooding.

PostgreSQL gives such a scan a ring buffer. The rule is in the source:

1. `heapam.c` uses the bulk-read strategy when a table has more pages than a quarter of `shared_buffers`.
2. The README of the buffer manager gives a ring of 256 KB for a sequential scan.
3. VACUUM gets a ring of the size `vacuum_buffer_usage_limit`, and bulk writes get 16 MB, at most an eighth of `shared_buffers`.

On the test Mac, the table `settlements` had 60 MB, 7,680 pages, more than a quarter of the 16,384 frames. With no parallel workers, the cold scan read all 7,680 pages. After it, 94 pages of `settlements` were in the pool, and each of the 1,280 pages of `payments` was still there.

Why 94 pages and not 32? 256 KB is 32 frames of 8 KB. The README gives the 256 KB, and the ring on the test Mac was larger. This lesson did not measure why. The scan of PostgreSQL 18 reads ahead, and a frame with a read in flight cannot be used again yet.

A table under a quarter of the pool, such as `payments`, gets no ring. Its scan uses the full pool. An index scan over a huge range of keys also gets no ring, so it can still push busy pages out.

Next action: run the box, and write the two counts of cached pages that you expect."""

RING_ROWS = [("settlements read", 7680, "7,680 pages", "stone"),
             ("payments kept", 1280, "1,280 pages", "lilac"),
             ("settlements kept", 94, "94 pages", "lilac")]
FIG3 = figure(
    "A scan of 7,680 pages leaves only 94 behind",
    "Pages of one cold scan of `settlements`, and the pages of each table in the pool after it.",
    bars(RING_ROWS, 7680, "Bar chart: the scan read 7,680 pages of settlements. After it, 1,280 pages of payments and 94 "
         "pages of settlements were in the pool.", 2),
    bars(RING_ROWS, 7680, "Bar chart: 7,680 pages read; after the scan, 1,280 pages of payments and 94 of settlements "
         "in the pool.", 2, wide=False),
    "Run of the box on the test Mac: PostgreSQL 18.7, `shared_buffers` 128 MB, `max_parallel_workers_per_gather = 0`.")

TRY3 = psql("""
CREATE TABLE settlements AS
  SELECT g AS id, 'batch-' || (g % 365) AS batch, g % 100000 AS amount_cents
  FROM generate_series(1, 1200000) g;
VACUUM settlements;
SELECT pg_size_pretty(pg_relation_size('settlements')) AS size, pg_relation_size('settlements') / 8192 AS pages;
SELECT buffers_evicted FROM pg_buffercache_evict_relation('settlements');

SET max_parallel_workers_per_gather = 0;
SELECT count(*) FROM payments;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT count(*) FROM settlements;

SELECT c.relname, count(b.bufferid) AS cached_pages
FROM pg_class c
LEFT JOIN pg_buffercache b ON b.relfilenode = pg_relation_filenode(c.oid) AND b.relforknumber = 0
WHERE c.relname IN ('payments', 'settlements')
GROUP BY c.relname ORDER BY c.relname;
""")

# ------------------------------------------------------------------ part 5
S4 = """Start `shared_buffers` near 25% of RAM, because PostgreSQL also uses the page cache of the kernel. A `shared read` in EXPLAIN is a system call, and the kernel can answer it from memory.

PostgreSQL reads its files with plain system calls. So a page goes from the drive through the page cache of the kernel into `shared_buffers`, and one page can be in the two caches. The PostgreSQL 18 docs say that 25% of RAM is a good start. More than 40% is unlikely to help, because PostgreSQL also relies on the cache of the operating system.

PostgreSQL 18 adds asynchronous I/O. A backend asks early for the pages that it will need soon, and works on the pages that are there while the others arrive. The setting `io_method` picks who does the reads:

1. `worker`, the default, gives them to I/O worker processes (`io_workers`, 3 by default).
2. `io_uring` uses the io_uring interface of Linux, if PostgreSQL is built with it.
3. `sync` is the old way: the backend does each read itself.

The box scans a table of 731 MB (93,504 pages) cold, three times with each method. On the test Mac, with other work on the computer, the times were:

- `worker`: 414 to 640 ms, and `I/O Timings` of 44 to 206 ms.
- `sync`: 485 to 591 ms, and `I/O Timings` of 179 to 267 ms.

The scan times overlap, so do not read much into them. The `I/O Timings` line differs more, for a different reason: it counts only the time that the backend itself waited. Under `worker`, the I/O workers wait for it. So under asynchronous I/O, EXPLAIN shows less read time than the reads took.

Where reads are slow, the gain is larger. pganalyze measured a cold `count(*)` of a 3.5 GB table on AWS io2 EBS with 20,000 IOPS. It took 15,071 ms with `sync`, 10,052 ms with `worker` and 5,723 ms with `io_uring`. That is their run, not a run of this course.

Next action: run the box with `worker`, and note `I/O Timings` of the cold scan."""

AIO_ROWS = [("sync: cold scan", 524, "524 ms", "stone"),
            ("worker: cold scan", 439, "439 ms", "stone"),
            ("sync: read wait", 199, "199 ms", "lilac"),
            ("worker: read wait", 65, "65 ms", "lilac")]
FIG4 = figure(
    "Under worker, the backend waits less itself",
    "One cold scan of 93,504 pages: the full time, and the read wait that EXPLAIN shows. The middle run of three.",
    bars(AIO_ROWS, 600, "Bar chart, middle of three runs: cold scan 524 ms with sync and 439 ms with worker; the read wait "
         "of the backend 199 ms with sync and 65 ms with worker.", 3),
    bars(AIO_ROWS, 600, "Bar chart: cold scan 524 ms with sync, 439 ms with worker; read wait 199 ms with sync, 65 ms with "
         "worker.", 3, wide=False),
    "Runs on the test Mac with other work on the computer; the scan times of the two methods overlap. "
    "Your times are different.")

TRY4 = psql(r"""
CREATE TABLE scan_me AS
  SELECT g AS id, g % 1000 AS merchant_id, (g % 997) * 100 AS amount_cents, md5(g::text) AS ref
  FROM generate_series(1, 10000000) g;
VACUUM scan_me;
CHECKPOINT;

SHOW io_method;
SET max_parallel_workers_per_gather = 0;
SELECT pg_relation_filepath('scan_me') AS f \gset
\setenv F :f
SELECT buffers_evicted FROM pg_buffercache_evict_relation('scan_me');
\! dd if=/var/lib/postgresql/18/docker/$F iflag=nocache count=0 status=none
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT count(*) FROM scan_me;
EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) SELECT count(*) FROM scan_me;
""")

SOL = f"{lab}/solution/kotlin/sfz/store/l03/BufferPool.kt"


def victim_src():
    src = read(SOL)
    a = src.index("    private fun victim()")
    b = src.index("    /** Empties", a)
    return "\n".join(l[4:] for l in src[a:b].rstrip().splitlines()) + "\n"


# ------------------------------------------------------------------ the record
L = {
 "id": "store-03",
 "format": 2,
 "title": "The buffer pool",
 "minutes": 65,
 "goal": "By the end, you can say how a database keeps pages in memory and why a pinned page never leaves. You can trace the clock sweep of PostgreSQL. You can also build a buffer pool that follows those rules.",
 "before": [
  {"id": "store-02", "idea": "A table is a file of 8 KB pages, and the database reads and writes whole pages."},
  {"id": "os-09", "idea": "`read` and `write` go through the page cache of the kernel, a copy of file data in RAM."}
 ],
 "warmup": {
  "q": "PostgreSQL keeps 128 MB of pages in memory. A report reads all 7,680 pages of a 60 MB table once, from start to end. What happens to the 1,280 busy pages of `payments` that were in memory?",
  "options": ["All of them leave, because the report reads more pages than half the pool",
              "Each of them stays, because the scan reuses a small ring of frames",
              "They stay, because PostgreSQL keeps each page that was used in the last hour",
              "The report fails, because the table needs more frames than are free"],
  "answer": 1,
  "why": "On the test Mac, all 1,280 pages of `payments` were still in the pool after the scan. Only 94 pages of the 60 MB table stayed. The table is larger than a quarter of `shared_buffers`, so its sequential scan gets a ring buffer. No rule in PostgreSQL is based on time."
 },
 "sections": [
  {"h": "Busy pages stay in the buffer pool", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: pg_buffercache", "url": PG + "pgbuffercache.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Resource consumption (shared_buffers)", "url": PG + "runtime-config-resource.html", "kind": "docs"}],
   "try": {"title": "Count hits and reads", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. Write the Buffers line that you expect before each EXPLAIN."],
    "code": TRY0,
    "expect": "The first count misses on each page, and the second hits on each page:\n\n```text\n Aggregate (actual rows=1.00 loops=1)\n   Buffers: shared read=1280\n   I/O Timings: shared read=0.119\n   ->  Seq Scan on payments (actual rows=200000.00 loops=1)\n         Buffers: shared read=1280\n...\n Aggregate (actual rows=1.00 loops=1)\n   Buffers: shared hit=1280\n   ->  Seq Scan on payments (actual rows=200000.00 loops=1)\n         Buffers: shared hit=1280\n```\n\nThe `I/O Timings` line is there because the setup of the course turns on `track_io_timing`. The 1,280 reads in 0.119 ms came from the page cache of the kernel. Your times are different."}},
  {"h": "Pins and dirty pages", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL source: the buffer manager README", "url": SRC + "backend/storage/buffer/README", "kind": "read"}],
   "try": {"title": "Catch a pin in the act", "minutes": 3,
    "steps": ["Run the first five lines of the box: a cursor that stops after 3 rows, and the pinned pages.",
              "Run `MOVE 300` and the next query. A page holds 157 of these rows.",
              "Run `COMMIT` and the last query."],
    "code": TRY1,
    "expect": "```text\n relblocknumber | pinning_backends\n----------------+------------------\n              0 |                1\n              1 |                1\n...\n relblocknumber | pinning_backends\n----------------+------------------\n              1 |                1\n              2 |                1\n...\n pinned\n--------\n      0\n```\n\nThe cursor pins the page that it reads and the next page. After 300 more rows the pins are on pages 1 and 2. COMMIT closes the cursor and releases each pin."}},
  {"h": "The clock sweep picks the victim", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL source: freelist.c (the clock sweep)", "url": SRC + "backend/storage/buffer/freelist.c", "kind": "read"},
            {"title": "PostgreSQL source: buf_internals.h (BM_MAX_USAGE_COUNT)", "url": SRC + "include/storage/buf_internals.h", "kind": "read"}],
   "try": {"title": "Watch usage counts climb to 5", "minutes": 4,
    "steps": ["Run the first query of the box. Write the usage count that you expect after one read and one hit.",
              "Run the next count and look again. Then run the four counts and look a third time.",
              "Run the last query, and count the frames at usage 0."],
    "code": TRY2,
    "expect": "```text\n usagecount | buffers\n------------+---------\n          2 |    1277\n          3 |       3\n\n usagecount | buffers\n------------+---------\n          3 |    1277\n          4 |       3\n\n usagecount | buffers\n------------+---------\n          5 |    1280\n```\n\nThe 3 pages one higher are the pages that the cursor pinned. The last query showed 14,857 frames at usage 0 on the test Mac. Your counts depend on what else ran."}},
  {"h": "A ring buffer stops a big scan", "body": S3, "figure": FIG3,
   "refs": [{"title": "PostgreSQL source: buffer manager README (ring buffers)", "url": SRC + "backend/storage/buffer/README", "kind": "read"},
            {"title": "PostgreSQL source: heapam.c (initscan, NBuffers / 4)", "url": SRC + "backend/access/heap/heapam.c", "kind": "read"}],
   "try": {"title": "Scan 60 MB, keep the pool", "minutes": 5,
    "steps": ["Run the first five lines: a table of 60 MB, out of the pool.",
              "Run the SET and the count of `payments`, so that `payments` is in the pool.",
              "Write the two cached counts that you expect. Then run the EXPLAIN and the last query."],
    "code": TRY3,
    "expect": "The scan reads all 7,680 pages, almost none of them stay, and `payments` keeps each page:\n\n```text\n Aggregate (actual rows=1.00 loops=1)\n   Buffers: shared read=7680\n...\n   relname   | cached_pages\n-------------+--------------\n payments    |         1280\n settlements |           94\n```\n\nKeep the database for the last box."}},
  {"h": "Two caches, and async reads", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: Resource consumption (io_method, io_workers)", "url": PG + "runtime-config-resource.html", "kind": "docs"},
            {"title": "pganalyze: PostgreSQL 18 asynchronous I/O", "url": "https://pganalyze.com/blog/postgres-18-async-io", "kind": "read"}],
   "try": {"title": "Scan cold with worker, then sync", "minutes": 8,
    "steps": ["Run the box. It makes a table of 731 MB (15 seconds on the test Mac) and scans it cold and warm.",
              "Run `ALTER SYSTEM SET io_method = 'sync';`, quit, and restart: `docker compose -f env/postgres.yml restart db`.",
              "Open psql again, and run the box from `SHOW io_method`. Compare `I/O Timings` of the cold scans.",
              "Run `ALTER SYSTEM RESET io_method;`, restart, and at the end `docker compose -f env/postgres.yml down -v`."],
    "code": TRY4,
    "expect": "One run with `worker` on the test Mac (output trimmed):\n\n```text\n io_method\n-----------\n worker\n\n   Buffers: shared read=93504\n   I/O Timings: shared read=43.545\n Execution Time: 414.238 ms\n\n   Buffers: shared hit=94 read=93410\n   I/O Timings: shared read=23.922\n Execution Time: 402.901 ms\n```\n\nOne run with `sync`:\n\n```text\n   Buffers: shared read=93504\n   I/O Timings: shared read=199.239\n Execution Time: 523.782 ms\n\n   Buffers: shared hit=94 read=93410\n   I/O Timings: shared read=131.052\n Execution Time: 406.290 ms\n```\n\nThe 94 hits of the second scan are the ring of the first scan. The times change from run to run with the load of the computer, and yours are different."}}
 ],
 "analogy": "Picture a small desk with four places for open books, and a shelf across the room with the rest. A look at the desk takes a second, and a walk to the shelf takes a minute. The desk is the buffer pool, a place is a frame, each book is a page, and the shelf is the drive.\n\nA friend's hand on a book is a pin: that book stays. Each book has paper tabs. When you need a place, you walk round the desk and take one tab off each book. The first book with no tab goes back: the clock sweep. One corner is for books that you open once: the ring buffer.\n\nThe picture breaks on size. A desk takes books of each size, and each frame holds exactly one 8 KB page.",
 "in_your_world": "You meet the buffer pool when you size a PostgreSQL server: start `shared_buffers` near 25% of RAM. You meet it in each `EXPLAIN (ANALYZE)`: `shared hit` and `shared read` tell you if the busy pages fit. You meet pins in your own code too. A connection taken from a pool and never given back on an error is a leaked pin.",
 "mistake": "The usual mistake is to read `shared read` as a read from the drive. On the test Mac, 1,280 reads took 0.119 ms, because the kernel had the pages in its page cache. Before you call the drive slow, read `I/O Timings` in `EXPLAIN (ANALYZE)`. Under `io_method = worker`, also remember that this line counts only the wait of the backend.",
 "compare": {
  "title": "LRU and CLOCK on a hit",
  "a": {"label": "LRU", "lang": "kotlin", "title": "each hit changes a shared list",
        "src": "// accessOrder = true: get() moves the entry to the end\nval lru = LinkedHashMap<Int, Frame>(16, 0.75f, true)\n\nfun hit(pageId: Int): Frame? = synchronized(lru) {\n    lru[pageId]                      // a write to the shared list on each read\n}"},
  "b": {"label": "CLOCK", "lang": "kotlin", "title": "a hit changes one frame",
        "src": "fun hit(f: Frame) {\n    f.pinCount++\n    f.usageCount = minOf(f.usageCount + 1, 5)   // touches only this frame\n}"},
  "note": "LRU pays on each hit: the shared list changes on each read, under one lock. CLOCK pays only on a miss, when the hand moves. A database reads far more often than it evicts, so CLOCK wins."
 },
 "worked": {
  "title": "Trace one clock sweep by hand",
  "steps": [
   {"say": "The pool has three frames: page 7 (usage 3, unpinned), page 8 (usage 0, pinned), page 9 (usage 1, unpinned). The hand points at page 7, and `fetch(20)` misses.", "lang": "text",
    "code": "frames:  [7: u3]  [8: u0, pinned]  [9: u1]\nhand ->   7"},
   {"say": "Lap 1. Page 7 is unpinned with credit, so it drops to 2. Page 8 is pinned: skip it, and keep its count. Page 9 drops to 0.", "lang": "text",
    "code": "7: 3 -> 2\n8: pinned, skip\n9: 1 -> 0"},
   {"say": "Lap 2. Page 7 drops to 1. Page 8 is skipped again. Page 9 is unpinned at 0, so it is the victim. The hand moves on past it.", "lang": "text",
    "code": "7: 2 -> 1\n8: pinned, skip\n9: unpinned, 0 -> victim\nhand ->   7 (next sweep starts here)"},
   {"say": "If page 9 is dirty, write it back first. Then read page 20 into its frame, with pin count 1 and usage 1.", "lang": "text",
    "code": "frames:  [7: u1]  [8: u0, pinned]  [20: u1, pinned]"}
  ]
 },
 "lab": {
  "title": "Build a buffer pool with pins and a clock sweep",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l03/BufferPool.kt", f"{lab}/main/kotlin/sfz/store/l03/DiskManager.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 failed.",
   "Read `DiskManager.kt` (complete) and the class `Frame` at the top of `BufferPool.kt`.",
   "Write `victim()`: the free list first, then the sweep of the worked example.",
   "Write `fetch`. A miss takes a victim, writes it back if it is dirty, and reads the page.",
   "Write `unpin` (dirty stays set), `newPage` and `flushAll`. Run the tests until all 13 pass."
  ],
  "hints": [
   "A private `evict(frame)` that writes back a dirty page and removes it from the page table keeps `fetch` and `newPage` short.",
   "Move the hand on each step, also on the step that picks the victim. The test `pattern 1,2,3,1,4 evicts page 2` checks where the next sweep starts.",
   "In `newPage`, call `victim()` before `disk.allocatePage()`. If each frame is pinned, the exception must leave the disk unchanged."
  ],
  "done_when": "All 13 tests in `BufferPoolTest` pass."
 },
 "drill": {
  "title": "Write the clock sweep from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `victim()` for a pool with `free`, `frames`, `hand`, `capacity`, and a `pinCount` and `usageCount` on each frame. Give up after a full lap of pinned frames. Then answer: why does a pinned frame keep its usage count?",
  "answer": {"lang": "kotlin", "src": victim_src() + "\n// A pinned page is in use now, so it is the opposite of a good victim.\n// If the sweep took its credits, it leaves soon after its unpin.\n"}
 },
 "recap": [
  "A buffer pool is a fixed set of frames and a page table, and a miss in a full pool first removes a victim.",
  "A pinned frame never leaves, a dirty frame is written back one time, and a pin that is never released takes a frame away.",
  "The clock sweep skips pinned frames, takes one credit from the others, and evicts the first unpinned frame at 0.",
  "A sequential scan of a table larger than a quarter of `shared_buffers` uses a small ring, so it cannot flood the pool.",
  "PostgreSQL reads through the page cache of the kernel, and its asynchronous reads of version 18 hide part of the read wait from EXPLAIN."
 ],
 "quiz": [
  {"q": "A pool has page 7 (usage 3, unpinned), page 8 (usage 0, pinned) and page 9 (usage 1, unpinned), in that order. The hand points at page 7, and `fetch(20)` misses. Which page leaves?",
   "options": ["Page 7, because the hand starts there", "Page 8, because its usage count is 0",
               "Page 9, in the second lap", "None, because one frame is pinned"],
   "answer": 2,
   "why": "Lap 1: page 7 goes to 2, page 8 is skipped, page 9 goes to 0. Lap 2: page 7 goes to 1, page 8 is skipped, and page 9 is unpinned at 0, so it is the victim. The count of a pinned page does not matter, and the sweep gives up only after a full lap of pinned frames."},
  {"q": "A function fetches a page, and on bad input it returns early without `unpin`. Each test passes. What occurs under real traffic?",
   "options": ["Nothing, because the pool evicts the page when it needs the frame",
               "Each error leaves one more frame pinned, until a miss finds no frame",
               "The page is written to the drive on each sweep",
               "The usage count grows with no end, and the page leaves first"],
   "answer": 1,
   "why": "A pinned frame is never a victim, so each forgotten pin takes a frame out of the pool. Under a steady flow of errors the pool shrinks, until a miss gets no frame: `NoFreeFrameException` in the lab, `no unpinned buffers available` in PostgreSQL. A test with few errors never reaches the limit."},
  {"q": "With `io_method = worker`, a cold scan shows `I/O Timings: shared read=44`. With `sync`, the same scan shows 199. Why is the number smaller under `worker`?",
   "options": ["The pages came from the ring buffer", "The scan used io_uring, which reports no time",
               "The I/O workers read ahead, and EXPLAIN counts only the wait of the backend", "The drive was faster in the second run"],
   "answer": 2,
   "why": "Under asynchronous I/O the backend asks for reads early, and the I/O workers do them. EXPLAIN reports only the time that the backend itself waited, so it shows less than the reads took. The default is `worker`, not `io_uring`, and `shared read=93504` says that each page missed the pool."},
  {"q": "`shared_buffers` is 16 GB. A nightly job sums a 300 GB table with one sequential scan. What happens to the busy pages of `payments`?",
   "options": ["Almost all stay, because the scan reuses a small ring of frames", "All of them leave, because the scan reads 300 GB through 16 GB",
               "Half of them leave, because a scan can use half the pool", "The scan skips the pool and reads from the page cache"],
   "answer": 0,
   "why": "The table has more pages than a quarter of `shared_buffers`, so `heapam.c` gives the scan the bulk-read strategy, a ring buffer. It still reads through the pool, through a small part of it. On the test Mac, all 1,280 pages of `payments` stayed after a 60 MB scan."},
  {"q": "VACUUM wants to compact a table page, and another backend has the page pinned and reads a row from it. Why must VACUUM wait until its pin is the only pin?",
   "options": ["Compaction gives the slots new numbers", "Compaction moves row bytes, and the reader can point at their old place",
               "The pin of the reader marks the page dirty", "It does not wait, because compaction only changes the free space map"],
   "answer": 1,
   "why": "Compaction keeps each slot number, and it moves row bytes. A backend with a pin can hold a pointer to the bytes of a row in shared memory. The README of the buffer manager says that a compaction needs a pin, an exclusive lock, and a shared reference count of one.",
   "from": "store-02"}
 ],
 "terms": [
  {"term": "Buffer pool", "plain": "The cache of pages in memory that a database runs itself (`shared_buffers` in PostgreSQL)."},
  {"term": "Frame", "plain": "One page-sized place in the buffer pool."},
  {"term": "Page table", "plain": "The hash map from a page number to the frame that holds the page."},
  {"term": "Pin", "plain": "A count of the users of a frame now. A pinned frame cannot leave."},
  {"term": "Dirty page", "plain": "A page that changed in memory, and must go to the drive before its frame takes another page."},
  {"term": "Clock sweep", "plain": "The eviction rule of PostgreSQL: a hand lowers usage counts until it finds an unpinned frame at 0."},
  {"term": "Sequential flooding", "plain": "One large scan that pushes each useful page out of a cache."},
  {"term": "Ring buffer", "plain": "A small set of frames that a large scan, VACUUM or a bulk write uses again and again."}
 ],
 "explain_back": {
  "prompt": "A teammate asks why PostgreSQL does not keep `shared_buffers` in LRU order, since LRU is \"the best\" rule. Explain what PostgreSQL does, and what protects the pool from a large nightly scan.",
  "answer": "An exact LRU moves a page to the front of a shared list on each hit. Each read is then a write to one list under a lock, and with many backends that lock is the bottleneck. PostgreSQL uses a clock sweep. Each frame has a usage count that goes up by one on each pin, up to 5. When it needs a frame, a hand goes round the pool, skips pinned frames, lowers the count of the others, and takes the first unpinned frame at zero. A hit changes only its own frame. A large scan reads millions of pages once, and the clock alone does not stop it. So a sequential scan of a table larger than a quarter of `shared_buffers` gets a small ring of frames, and the busy pages stay."
 },
 "deeper": {
  "minutes": 10,
  "body": "Why does a database not use `mmap` and let the kernel be its buffer pool? The paper by Crotty, Leis and Pavlo (CIDR 2022) gives the reasons. The kernel can write a dirty page to the file at any time, also before the log record of the change is on disk. A read of any page can stop the thread with a page fault, and the database cannot start that read early. An I/O error comes as a `SIGBUS` signal, not as an error code. The paper says that several databases started with `mmap` and later moved to their own file I/O.\n\nThe asynchronous I/O of PostgreSQL 18 also uses the setting `effective_io_concurrency`, 16 by default in the PostgreSQL 18 docs. It is the number of reads that the storage can do at the same time. The box of the last part did not change it."
 },
 "sources": [
  {"title": "PostgreSQL source: buffer manager README", "url": SRC + "backend/storage/buffer/README"},
  {"title": "PostgreSQL source: freelist.c", "url": SRC + "backend/storage/buffer/freelist.c"},
  {"title": "PostgreSQL 18: Resource consumption", "url": PG + "runtime-config-resource.html"},
  {"title": "Crotty, Leis, Pavlo: Are You Sure You Want to Use MMAP in Your DBMS? (CIDR 2022)", "url": "https://www.cidrdb.org/cidr2022/papers/p13-crotty.pdf"}
 ]
}

for s in L["sections"]:
    assert len(s["h"]) <= 40, s["h"]
    assert len(s["figure"]["title"]) <= 48, s["figure"]["title"]
    if "try" in s:
        assert len(s["try"]["title"]) <= 40, s["try"]["title"]
print("words", sum(len(s["body"].split()) for s in L["sections"]), [len(s["body"].split()) for s in L["sections"]])
# the stage: the lesson in steps, at the top of the page (brief/gen/store03_stage.py)
from store03_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-03.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
