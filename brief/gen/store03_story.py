#!/usr/bin/env python3
"""The story video of store-03, "The buffer pool": writes content/story/store-03.json (rules: brief/STORY.md). It
continues the stage of the lesson (brief/gen/store03_stage.py): the same office desk with four places for books, the same
shelf across the room, Ivy, Omar and Nina, the table by the door and the helpers on the bench, and it plays alone.

The plan:
- The place: the desk of your payments office, with four places for open books. The shelf with all the other books is across the room: a look at the desk takes a second, and a walk to the shelf takes a minute.
- The people: Ivy works at the desk (the buffer pool), Omar reads from her books all day (a query), and Nina runs the nightly report (a big sequential scan).
- The stake: the desk is full, so each new book sends one book back. A wrong choice takes the book that Omar still reads, or sends the busy books back, and Ivy walks to the shelf all day.
- Steps 1 to 4 (part 1): the scene and the stake; frames, the page table, a hit and a miss with the fetch code; a sequence diagram of one miss in a full pool (victim, write back, read); shared_buffers of 128 MB = 16,384 frames, shared read=1280 then shared hit=1280, and the puzzle of 0.119 ms.
- Steps 5 to 7 (part 2): any book goes back and Omar reads page 99 as his row (the Frame fields); the hand is a pin and the red pencil a dirty page (unpin, the sticky dirty flag, one write when the frame leaves); a forgotten hand blocks the desk (NoFreeFrameException, no unpinned buffers available), the cursor pins pages 0 and 1, then 1 and 2, then none; a pin is not a lock.
- Steps 8 to 10 (part 3): an exact LRU list makes each read a write under one lock; paper tabs and the round of the desk are the clock sweep (victim()); a trace of one sweep by hand (the hand skips page 8 and evicts page 9); usage counts 2, 3, 5 on the test Mac, the cap of 5, 14,857 of 16,384 frames at usage 0, one 32-bit number for each frame.
- Steps 11 to 13 (part 4): Nina's report reads 7,680 pages of settlements and pushes each busy book off (sequential flooding); a corner of the desk is the ring buffer (a quarter of shared_buffers, 256 KB), and payments keeps 1,280 pages while settlements keeps 94; the limits: 94 and not 32, the hit=94 of the second scan, no ring for small tables and for index scans.
- Steps 14 and 15 (part 5): the table by the door is the page cache of the kernel, so 1,280 reads took 0.119 ms; shared_buffers near 25% of RAM, not over 40%; PostgreSQL 18 reads ahead with three I/O workers (io_method worker, io_uring, sync); I/O Timings 44 to 206 ms under worker and 179 to 267 ms under sync, because the line counts only the wait of the backend.
- Step 16: how to do it on your computer (Docker, psql, the lab: 13 tests fail, then all 13 pass).
- Step 17: the return.
- The first fix that fails: send back any book, which takes the book from under Omar's hand; then an exact list by last use, where each read waits on one lock; and the clock alone, which the nightly report runs round five times.
- The turn: a hand keeps a book (the pin), tabs and one round of the desk pick the book that goes back (the clock sweep), and a corner takes the books that the report opens once (the ring buffer).
- The real thing: the solution BufferPool.kt of the lab (Frame, fetch, unpin, victim), the worked trace of one sweep, and the psql boxes of the lesson with their measured output (EXPLAIN Buffers, pg_buffercache, usage counts, the ring, io_method), in code panels and large code steps.
- The cost or the limit: a leaked pin blocks a frame for good; small tables and index scans get no ring; the database and the kernel can keep one page two times; under asynchronous I/O, EXPLAIN shows less read time than the reads took.
- The return: the next morning the report runs in its corner, and the busy books are still on the desk. In your code, look for each early return between a fetch and its unpin, and read I/O Timings before you call the drive slow.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store03_stage import STAGE, books, START, REPORT, BUSY, DS, DT, TS, ND   # noqa: E402
from flat import seq                                                      # noqa: E402

LESSON = json.loads((ROOT / "content/lessons/store-03.json").read_text())
LAB = ROOT / "labs/internals/src"
RAW = Path(__file__).parent / "runs" / "w-store-01"        # the measured runs of the lesson
RUN = Path(__file__).parent / "runs" / "store-03"  # the lab runs of this video


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/store/l03/BufferPool.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "worked": "\n".join(s["code"] + "\n" + s["say"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
    "test": (LAB / "test/kotlin/sfz/store/l03/BufferPoolTest.kt").read_text(),
}
for key, f in (("run_a", RAW / "s03a.txt"), ("run_b", RAW / "s03b.txt"), ("stub", RUN / "stub.txt"),
               ("solrun", RUN / "sol.txt"), ("solxml", RUN / "sol.xml")):
    if f.exists():
        SRC[key] = f.read_text()


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(core in SRC.get(k, "") for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


THINGS = json.loads(json.dumps(STAGE["things"]))
THINGS["table"]["name"] = "Door table"    # the long name of the stage touches the shelf in the 16:9 frame
BASE = ["desk", "shelf", "ivy", "omar"]
QUIET = {DT: "hide", TS: "hide", ND: "hide"}
PICK = books(("12", 1), ("8", 2, ["pin"]), ("9", 0), ("13", 1))

SEQ_MISS = seq(["Omar", "Ivy", "Shelf"], [
    {"from": "Omar", "to": "Ivy", "label": "fetch(20)"},
    {"from": "Ivy", "to": "Ivy", "label": "victim: page 9"},
    {"from": "Ivy", "to": "Shelf", "label": "write page 9, if dirty"},
    {"from": "Ivy", "to": "Shelf", "label": "read page 20"},
    {"from": "Shelf", "to": "Ivy", "label": "page 20", "kind": "reply"},
    {"from": "Ivy", "to": "Omar", "label": "frame, pinned", "kind": "reply"},
], label="One miss in a full pool: pick a victim, write it back if dirty, then read the new page")

STORY = {
    "slug": "store-03", "lesson": "store-03", "section": 0,
    "title": "Four places on a desk: the buffer pool",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": THINGS,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: busy pages stay in the buffer pool
        {"part": 0, "title": "A small desk saves a walk to the shelf",
         "chips": ["A fixed number of frames", "A look: a second; a walk: a minute", "A full desk: one book leaves"],
         "show": BASE, "links": QUIET,
         "beats": [
             {"say": "It is a busy day in your payments office. Ivy answers questions at a desk with four places for open books.",
              "mark": ["desk"], "notes": [["top", "four places on one desk", "sand"]]},
             {"say": "The shelf with all the other books is across the room. A look at the desk takes a second, and a walk to the shelf takes a minute.",
              "mark": ["shelf"], "move": [[DS, "req", 0, "back"]], "notes": [["right", "a walk to the shelf", "danger"]]},
             {"say": "Omar reads from her books all day, and he often asks for a book.",
              "mark": ["omar"]},
             {"say": "In the code, the desk is the buffer pool of a database. Each book is a page, and the shelf is the drive.",
              "mark": ["desk"], "notes": [["top", "the desk: the buffer pool", "sand"]]},
             {"say": "Now the desk is full, and Omar asks for a book that is not there. Which book goes back to the shelf?",
              "mark": ["desk"], "notes": [["top", "full pool: one page leaves", "danger"]]},
         ]},
        {"part": 0, "title": "A hit costs no walk, a miss costs one",
         "chips": ["Frames and a page table", "A hit: no I/O", "A miss in a full pool needs a victim"],
         "show": BASE, "links": QUIET,
         "code": {"title": "BufferPool.kt", "lines": cut("sol",
             "val frames = Array(capacity) { Frame(it) }",
             "val pageTable = HashMap<Int, Frame>()",
             "fun fetch(pageId: Int): Frame {",
             "  pageTable[pageId]?.let { f ->",
             "    f.pinCount++",
             "    return f",
             "  val f = victim()",
             "  disk.readPage(pageId, f.data)")},
         "beats": [
             {"say": "Each place on the desk holds one book. In the code, a place is a frame, one page-sized place in memory.",
              "mark": ["desk"], "line": [0]},
             {"say": "Ivy knows which book lies at which place. That is the page table, a map from a page number to its frame.",
              "mark": ["ivy"], "line": [1]},
             {"say": "Omar asks for page 12, and it lies on the desk. That is a hit, and nobody walks to the shelf.",
              "voice": "Omar asks for page twelve, and it lies on the desk. That is a hit, and nobody walks to the shelf.",
              "mark": ["desk"], "line": [2, 3, 4, 5], "notes": [["left", "a hit: no I/O", "mint"]]},
             {"say": "Then he asks for page 20. That is a miss: Ivy takes a frame and walks to the shelf for the page.",
              "voice": "Then he asks for page twenty. That is a miss: Ivy takes a frame and walks to the shelf for the page.",
              "mark": ["shelf"], "line": [6, 7], "move": [[DS, "req", 0, "back"]]},
             {"say": "With a full desk, the miss first picks a victim: a book that goes back to the shelf.",
              "mark": ["desk"], "line": [6], "notes": [["top", "a victim leaves first", "danger"]]},
         ]},
        {"part": 0, "title": "A full pool: victim, write back, then read",
         "chips": ["`fetch(20)` misses", "Victim first, then the read", "A dirty victim costs a write"],
         "flat": {"svg": SEQ_MISS},
         "beats": [
             {"say": "Watch the order of one miss. Omar asks the pool for page 20.",
              "voice": "Watch the order of one miss. Omar asks the pool for page twenty.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ivy picks a victim first. Here, the victim is page 9.",
              "voice": "Ivy picks a victim first. Here, the victim is page nine.",
              "n": 2, "hi": ["m1"]},
             {"say": "If page 9 changed in memory, Ivy writes it back to the shelf before the new read.",
              "voice": "If page nine changed in memory, Ivy writes it back to the shelf before the new read.",
              "n": 3, "hi": ["m2"]},
             {"say": "Then she reads page 20 into the free frame.",
              "voice": "Then she reads page twenty into the free frame.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "Omar gets the frame. Why does the database do this work, and not leave all caching to the kernel?",
              "n": 6, "hi": ["m5"]},
             {"say": "The database knows which pages a query uses now. It also knows that a changed page must wait for its log record.",
              "n": 6, "hi": ["p:Ivy"]},
         ]},
        {"part": 0, "title": "PostgreSQL counts each hit and each read",
         "chips": ["`shared_buffers`: 16,384 frames of 8 KB", "`shared read=1280`, then `shared hit=1280`",
                   "1,280 reads in 0.119 ms"],
         "show": BASE, "links": QUIET,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1 run_a",
             "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)",
             "  SELECT count(*) FROM payments;",
             "Buffers: shared read=1280",
             "I/O Timings: shared read=0.119",
             "...",
             "Buffers: shared hit=1280")},
         "beats": [
             {"say": "In PostgreSQL, the desk is `shared_buffers`, one block of shared memory for all backends.",
              "voice": "In Postgres, the desk is shared buffers, one block of shared memory for all backends.",
              "mark": ["desk"]},
             {"say": "The default is 128 MB. That makes 16,384 frames of 8 KB.",
              "voice": "The default is one hundred twenty-eight megabytes. That makes sixteen thousand three hundred eighty-four frames of eight kilobytes.",
              "mark": ["desk"], "notes": [["top", "128 MB: 16,384 frames", "plain"]]},
             {"say": "A table `payments` took 1,280 pages. The run emptied them from the pool, and then it counted the rows two times.",
              "voice": "A table of payments took one thousand two hundred eighty pages. The run emptied them from the pool, and then it counted the rows two times.",
              "mark": ["shelf"], "line": [0, 1]},
             {"say": "Make a guess: what does the second count read?",
              "mark": ["desk"]},
             {"say": "The first count showed `shared read=1280`. The second showed `shared hit=1280`: each page was on the desk.",
              "voice": "The first count showed one thousand two hundred eighty shared reads. The second showed one thousand two hundred eighty shared hits.",
              "mark": ["desk"], "line": [2, 5], "move": [[DS, "req", 0, "back"]],
              "notes": [["left", "read=1280, then hit=1280", "mint"]]},
             {"say": "But the 1,280 reads took 0.119 ms in all. That is too fast for a drive.",
              "voice": "But the reads took zero point one one nine milliseconds in all. That is too fast for a drive.",
              "mark": ["shelf"], "line": [3], "notes": [["right", "0.119 ms for 1,280 reads", "danger"]]},
         ]},
        # ================= part 2: pins and dirty pages
        {"part": 1, "title": "Any book goes back, and Omar reads garbage",
         "chips": ["First fix: any victim", "Page 99 in the frame of page 12", "A flag in use fails too"],
         "show": BASE, "links": QUIET,
         "code": {"title": "BufferPool.kt", "lines": cut("sol",
             "class Frame(val index: Int) {",
             "  val data: ByteBuffer = ...",
             "  var pageId: Int = NO_PAGE",
             "  var pinCount: Int = 0",
             "  var dirty: Boolean = false",
             "  var usageCount: Int = 0",
             "}")},
         "beats": [
             {"say": "Ivy tries a first fix: any book can go back. At that moment, Omar reads a row from page 12.",
              "voice": "Ivy tries a first fix: any book can go back. At that moment, Omar reads a row from page twelve.",
              "mark": ["omar"], "line": [0]},
             {"say": "Ivy needs a free place, so she sends page 12 back and puts page 99 there.",
              "voice": "Ivy needs a free place, so she sends page twelve back and puts page ninety-nine there.",
              "mark": ["desk"], "line": [1, 2], "set": {"desk": {"books": books(("99", 0, ["bad"]), ("8", 2), ("9", 0), ("13", 1))}},
              "move": [[DS, "back", 0], [DS, "req", 900, "back"]], "notes": [["right", "page 99 replaced page 12", "danger"]]},
             {"say": "Omar now reads the bytes of page 99 as his row. Nobody tells him.",
              "voice": "Omar now reads the bytes of page ninety-nine as his row. Nobody tells him.",
              "mark": ["omar"]},
             {"say": "A flag \"in use\" fails too. Two readers fetch page 12, the first clears the flag, and the second still reads.",
              "voice": "A flag in use fails too. Two readers fetch page twelve, the first clears the flag, and the second still reads.",
              "mark": ["desk"]},
             {"say": "So each frame needs more than its page number and its bytes.",
              "mark": ["desk"], "line": [3, 4, 5]},
         ]},
        {"part": 1, "title": "A hand keeps a book; a pencil marks changes",
         "chips": ["`fetch` pins, `unpin(pageId, dirty)`", "Pin count above 0: never a victim",
                   "A clean unpin must not clear dirty"],
         "show": BASE, "links": QUIET,
         "code": {"title": "BufferPool.kt", "lines": cut("sol",
             "f.pinCount++",
             "fun unpin(pageId: Int, dirty: Boolean) {",
             "  f.pinCount--",
             "  if (dirty) f.dirty = true",
             "if (f.pinCount == 0) {",
             "if (f.dirty) disk.writePage(f.pageId, ...")},
         "beats": [
             {"say": "So each reader keeps a hand on the book. In the code, the hand is a pin.",
              "mark": ["desk"], "line": [0], "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2), ("9", 0), ("13", 1))}}},
             {"say": "`fetch` adds 1 to the pin count, and `unpin` takes 1 away. A frame with a pin count above 0 is never a victim.",
              "voice": "Fetch adds one to the pin count, and unpin takes one away. A frame with a pin count above zero is never a victim.",
              "mark": ["desk"], "line": [0, 2, 4], "notes": [["top", "pinned: never a victim", "mint"]]},
             {"say": "Ivy also writes a new status in page 13. The change stays in the frame, and a red pencil marks it dirty.",
              "voice": "Ivy also writes a new status in page thirteen. The change stays in the frame, and a red pencil marks it dirty.",
              "mark": ["desk"], "line": [3],
              "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2), ("9", 0), ("13", 1, ["dirty"]))}}},
             {"say": "A dirty page goes to the shelf one time: when its frame leaves, or at a checkpoint.",
              "mark": ["shelf"], "line": [5], "move": [[DS, "back", 0]], "notes": [["left", "dirty: written back once", "plain"]]},
             {"say": "The dirty flag stays set. A later unpin with no change must not clear it, or the change is lost.",
              "mark": ["desk"], "line": [1, 3]},
         ]},
        {"part": 1, "title": "A forgotten hand blocks a place for good",
         "chips": ["A skipped `unpin`", "Cursor pins pages 0 and 1, then 1 and 2", "All pinned: `NoFreeFrameException`"],
         "show": BASE, "links": QUIET,
         "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2), ("9", 0), ("13", 1))}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box2 run_a",
             "FETCH 3 FROM c;",
             " relblocknumber | pinning_backends",
             "              0 |                1",
             "              1 |                1",
             "MOVE 300 IN c;",
             "              1 |                1",
             "              2 |                1",
             "COMMIT;")},
         "beats": [
             {"say": "A pin is a promise to give the page back. Code that returns early on an error can skip the `unpin`.",
              "voice": "A pin is a promise to give the page back. Code that returns early on an error can skip the unpin.",
              "mark": ["omar"]},
             {"say": "Then the hand stays on the book. When each book has a hand, the next miss finds no free place.",
              "mark": ["desk"], "set": {"desk": {"books": books(("12", 1, ["pin"]), ("8", 2, ["pin"]), ("9", 0, ["pin"]), ("13", 1, ["pin"]))}},
              "notes": [["top", "no free frame", "danger"]]},
             {"say": "The lab throws `NoFreeFrameException`. The PostgreSQL source raises the error `no unpinned buffers available`.",
              "voice": "The lab throws a no free frame exception. The Postgres source raises the error no unpinned buffers available.",
              "mark": ["desk"]},
             {"say": "On the test Mac, a cursor stopped after 3 rows of `payments`. It pinned pages 0 and 1.",
              "voice": "On the test Mac, a cursor stopped after three rows of payments. It pinned pages zero and one.",
              "mark": ["omar"], "line": [0, 1, 2, 3]},
             {"say": "After 300 more rows, the pins were on pages 1 and 2. After the commit, no page was pinned.",
              "voice": "After three hundred more rows, the pins were on pages one and two. After the commit, no page was pinned.",
              "mark": ["desk"], "line": [4, 5, 6, 7], "set": {"desk": {"books": books(("12", 1), ("8", 2), ("9", 0), ("13", 1))}}},
             {"say": "A pin is not a lock. To read or change the bytes of a page, a backend also takes a content lock.",
              "mark": ["ivy"]},
         ]},
        # ================= part 3: the clock sweep
        {"part": 2, "title": "Tabs and one round pick the victim",
         "chips": ["Exact LRU: one list, one lock", "Usage count 0 to 5", "The hand skips pinned frames"],
         "show": BASE, "links": QUIET, "set": {"desk": {"books": PICK}},
         "code": {"title": "BufferPool.kt", "lines": cut("sol",
             "private fun victim(): Frame {",
             "free.removeFirstOrNull()?.let { return it }",
             "  val f = frames[hand]",
             "  hand = (hand + 1) % capacity",
             "  if (f.pinCount == 0) {",
             "    if (f.usageCount == 0) return f",
             "    f.usageCount--",
             "  } else if (--tries == 0) {")},
         "beats": [
             {"say": "Most books have no hand, so which one goes back? Ivy tries an exact list by last use.",
              "mark": ["ivy"]},
             {"say": "In the code, that is LRU, least recently used. Each hit moves its frame to the front of one shared list.",
              "voice": "In the code, that is L R U, least recently used. Each hit moves its frame to the front of one shared list.",
              "mark": ["desk"], "notes": [["top", "LRU: one list, one lock", "danger"]]},
             {"say": "So each read is a write under one lock. With many cores, each reader waits for that lock.",
              "mark": ["omar"]},
             {"say": "So each book gets paper tabs. A load gives one tab, and each use adds one, up to 5.",
              "voice": "So each book gets paper tabs. A load gives one tab, and each use adds one, up to five.",
              "mark": ["desk"], "set": {"desk": {"hand": 0}}, "notes": [["top", "a tab: one usage credit", "sand"]]},
             {"say": "For a free place, Ivy walks round the desk. She takes one tab off each book, and she skips each book with a hand.",
              "mark": ["desk"], "line": [2, 3, 4, 6, 7],
              "set": {"desk": {"hand": 2, "books": books(("12", 0), ("8", 2, ["pin"]), ("9", 0), ("13", 1))}}},
             {"say": "The first book with no tab goes back. In the code, this round is the clock sweep.",
              "mark": ["desk"], "line": [5], "move": [[DS, "back", 0], [DS, "req", 700, "back"]],
              "set": {"desk": {"books": books(("12", 0), ("8", 2, ["pin"]), ("42", 1), ("13", 1))}},
              "notes": [["top", "the clock sweep", "mint"]]},
         ]},
        {"part": 2, "title": "Trace one sweep: skip page 8, evict page 9",
         "chips": ["Three frames, `fetch(20)` misses", "Two laps of the hand", "Page 9 leaves, page 20 comes in"],
         "flat": {"code": {"title": "One clock sweep, by hand", "lines": cut("worked",
             "frames:  [7: u3]  [8: u0, pinned]  [9: u1]",
             "hand ->   7",
             "7: 3 -> 2",
             "8: pinned, skip",
             "9: 1 -> 0",
             "7: 2 -> 1",
             "8: pinned, skip",
             "9: unpinned, 0 -> victim",
             "hand ->   7 (next sweep starts here)",
             "frames:  [7: u1]  [8: u0, pinned]  [20: u1, pinned]")}},
         "beats": [
             {"say": "Now trace one miss by hand. Page 7 has three tabs, page 8 has a hand, and page 9 has one tab.",
              "voice": "Now trace one miss by hand. Page seven has three tabs, page eight has a hand, and page nine has one tab.",
              "line": [0, 1]},
             {"say": "Lap one: page 7 drops to two, page 8 keeps its count, and page 9 drops to zero.",
              "voice": "Lap one: page seven drops to two, page eight keeps its count, and page nine drops to zero.",
              "line": [2, 3, 4]},
             {"say": "Lap two: page 7 drops to one. Page 9 has no hand and no tab, so it is the victim.",
              "voice": "Lap two: page seven drops to one. Page nine has no hand and no tab, so it is the victim.",
              "line": [5, 6, 7]},
             {"say": "The hand moves on past page 9, so the next sweep starts at page 7.",
              "voice": "The hand moves on past page nine, so the next sweep starts at page seven.",
              "line": [8]},
             {"say": "Page 20 takes the frame, with a pin count of one and one tab.",
              "voice": "Page twenty takes the frame, with a pin count of one and one tab.",
              "line": [9]},
             {"say": "A hit only marks its own frame, and only a miss moves the hand. So the clock costs little.",
              "line": [0, 9]},
         ]},
        {"part": 2, "title": "Busy pages climb to five tabs",
         "chips": ["`BM_MAX_USAGE_COUNT` is 5", "Usage 2, then 3, then 5", "14,857 of 16,384 frames at 0"],
         "show": BASE, "links": QUIET,
         "set": {"desk": {"books": books(("12", 2), ("8", 2), ("9", 2), ("13", 2))}},
         "code": {"title": "pg_buffercache, on the test Mac", "lines": cut("box3 run_a",
             " usagecount | buffers",
             "          2 |    1277",
             "          3 |       3",
             "...",
             "          3 |    1277",
             "...",
             "          5 |    1280",
             "           0 |   14857 |     0 |      0")},
         "beats": [
             {"say": "On the test Mac, the pages of `payments` had usage 2 after one read and one hit.",
              "voice": "On the test Mac, the pages of payments had two tabs after one read and one hit.",
              "mark": ["desk"], "line": [0, 1]},
             {"say": "One more scan gave them 3. Four more scans gave each page 5, the cap.",
              "voice": "One more scan gave them three. Four more scans gave each page five, the cap.",
              "mark": ["desk"], "line": [4, 6], "set": {"desk": {"books": books(("12", 5), ("8", 5), ("9", 5), ("13", 5))}}},
             {"say": "Three pages were one tab higher until the cap. They were the pages that the cursor pinned.",
              "mark": ["desk"], "line": [2]},
             {"say": "Why a cap of 5? A page read a million times in the morning still leaves after five sweeps in the afternoon.",
              "voice": "Why a cap of five? A page read a million times in the morning still leaves after five sweeps in the afternoon.",
              "mark": ["desk"], "notes": [["top", "a cap of 5: fair", "sand"]]},
             {"say": "And 14,857 of 16,384 frames had usage 0. A miss takes such a frame with no eviction.",
              "voice": "And fourteen thousand eight hundred fifty-seven of sixteen thousand three hundred eighty-four frames had no tab. A miss takes such a frame with no eviction.",
              "mark": ["desk"], "line": [7]},
             {"say": "The usage count, the pin count and the flags share one 32-bit number. So a hit changes one number on its own frame.",
              "voice": "The usage count, the pin count and the flags share a single thirty-two bit number. So a hit changes one number on its own frame.",
              "mark": ["desk"], "notes": [["left", "one 32-bit number a frame", "plain"]]},
         ]},
        # ================= part 4: a ring buffer stops a big scan
        {"part": 3, "title": "The nightly report pushes the busy books off",
         "chips": ["A scan of `settlements`", "7,680 pages, each read once", "Sequential flooding"],
         "show": BASE + ["nina"], "links": {DT: "hide", TS: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4 run_a run_b",
             "CREATE TABLE settlements AS",
             "  FROM generate_series(1, 1200000) g;",
             " size  | pages",
             " 60 MB |  7680")},
         "beats": [
             {"say": "That night, Nina runs the report. It reads the full table of settlements, each page one time.",
              "mark": ["nina"], "line": [0, 1], "move": [[ND, "heavy", 0], [DS, "req", 400, "back"]]},
             {"say": "The table has 60 MB: 7,680 pages. Each page is a miss.",
              "voice": "The table has sixty megabytes: seven thousand six hundred eighty pages. Each page is a miss.",
              "mark": ["shelf"], "line": [2, 3], "notes": [["left", "settlements: 7,680 pages", "plain"]]},
             {"say": "Each miss sends Ivy round the desk again. After five laps, even the busiest book has no tab.",
              "mark": ["desk"], "set": {"desk": {"hand": 3, "books": books(("12", 0), ("8", 0), ("42", 0), ("13", 0))}},
              "move": [[ND, "heavy", 0]]},
             {"say": "Each busy book goes back to the shelf, and the next questions of Omar all miss. That is sequential flooding.",
              "mark": ["omar"], "set": {"desk": {"books": REPORT, "hand": 1}},
              "notes": [["top", "flooding: busy pages gone", "danger"]]},
             {"say": "Make a guess: how can the desk keep its busy books while the report runs?",
              "mark": ["desk"]},
         ]},
        {"part": 3, "title": "A small corner takes the big scan",
         "chips": ["Bulk read: over a quarter of the pool", "A ring of 256 KB", "payments 1,280, settlements 94"],
         "show": BASE + ["nina"], "links": {DT: "hide", TS: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4 run_a run_b",
             "SET max_parallel_workers_per_gather = 0;",
             "SELECT count(*) FROM payments;",
             "Buffers: shared read=7680",
             "   relname   | cached_pages",
             " payments    |         1280",
             " settlements |           94")},
         "beats": [
             {"say": "PostgreSQL gives a big scan a small corner of its own. In the code, that corner is a ring buffer.",
              "voice": "Postgres gives a big scan a small corner of its own. In the code, that corner is a ring buffer.",
              "mark": ["desk"], "set": {"desk": {"corner": 3}}, "notes": [["top", "the corner: a ring buffer", "sand"]]},
             {"say": "The scan uses the same few frames again and again, so the rest of the desk stays as it was.",
              "mark": ["nina"], "set": {"desk": {"corner": 3}}, "move": [[ND, "heavy", 0]]},
             {"say": "The rule is in the source. A table with more pages than a quarter of `shared_buffers` gets the ring.",
              "voice": "The rule is in the source. A table with more pages than a quarter of shared buffers gets the ring.",
              "mark": ["desk"], "notes": [["left", "over 1/4 of the pool", "plain"]]},
             {"say": "The README of the buffer manager gives a sequential scan a ring of 256 KB.",
              "voice": "The read me file of the buffer manager gives a sequential scan a ring of two hundred fifty-six kilobytes.",
              "mark": ["desk"]},
             {"say": "On the test Mac, the scan read all 7,680 pages. After it, 94 pages of settlements stayed, and all 1,280 pages of payments.",
              "voice": "On the test Mac, the scan read all seven thousand six hundred eighty pages. After it, ninety-four settlement pages stayed, and all one thousand two hundred eighty payment pages.",
              "mark": ["desk"], "line": [0, 1, 2, 3, 4, 5], "notes": [["left", "payments 1,280, settlements 94", "mint"]]},
         ]},
        {"part": 3, "title": "The corner has limits, and some scans skip it",
         "chips": ["94 pages, not 32", "The ring stays after the scan", "Small tables and index scans: no ring"],
         "show": BASE + ["nina"], "links": {DT: "hide", TS: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
         "code": {"title": "psql, a table of 731 MB", "lines": cut("box5 run_b",
             "Buffers: shared read=93504",
             "...",
             "Buffers: shared hit=94 read=93410")},
         "beats": [
             {"say": "Why 94 pages and not 32? 256 KB is 32 frames of 8 KB.",
              "voice": "Why ninety-four pages and not thirty-two? Two hundred fifty-six kilobytes is thirty-two frames of eight kilobytes.",
              "mark": ["desk"]},
             {"say": "The ring on the test Mac was larger, and the run did not show why. PostgreSQL 18 reads ahead, and a frame with a read in flight waits.",
              "voice": "The ring on the test Mac was larger, and the run did not show why. Postgres eighteen reads ahead, and a frame with a read in flight waits.",
              "mark": ["nina"]},
             {"say": "The ring stays after the scan. A second scan of a 731 MB table found 94 hits: the ring of the first scan.",
              "voice": "The ring stays after the scan. A second scan of a seven hundred thirty-one megabyte table found ninety-four hits: the ring of the first scan.",
              "mark": ["desk"], "line": [0, 2]},
             {"say": "A table under a quarter of the pool, such as `payments`, gets no ring. Its scan uses the full desk.",
              "voice": "A table under a quarter of the pool, such as payments, gets no ring. Its scan uses the full desk.",
              "mark": ["desk"]},
             {"say": "An index scan over a huge range of keys also gets no ring. It can still push busy books off the desk.",
              "mark": ["omar"], "notes": [["top", "index scans get no ring", "danger"]]},
         ]},
        # ================= part 5: two caches, and asynchronous reads
        {"part": 4, "title": "A table by the door answers fast reads",
         "chips": ["The page cache of the kernel", "A `shared read` is a system call", "One page, two caches"],
         "show": BASE + ["table"], "links": {DS: "hide", ND: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box1 run_a",
             "Buffers: shared read=1280",
             "I/O Timings: shared read=0.119",
             " shared_buffers",
             " 128MB")},
         "beats": [
             {"say": "Back to the fast reads: 1,280 reads took 0.119 ms. Where did those pages come from?",
              "voice": "Back to the fast reads: one thousand two hundred eighty reads took zero point one one nine milliseconds. Where did those pages come from?",
              "mark": ["shelf"], "line": [0, 1]},
             {"say": "By the door stands a table with the books that came from the shelf a short time ago.",
              "mark": ["table"], "move": [[TS, "req", 0, "back"]], "notes": [["right", "the table: the page cache", "sand"]]},
             {"say": "In the code, the table by the door is the page cache of the kernel. PostgreSQL reads its files with plain system calls.",
              "voice": "In the code, the table by the door is the page cache of the kernel. Postgres reads its files with plain system calls.",
              "mark": ["table"], "move": [[DT, "req", 0, "back"]]},
             {"say": "So a `shared read` in EXPLAIN is a system call, and the kernel can answer it from memory.",
              "voice": "So a shared read in explain is a system call, and the kernel can answer it from memory.",
              "mark": ["desk"], "line": [0], "notes": [["left", "shared read: maybe memory", "plain"]]},
             {"say": "One page can be on the desk and on the table by the door at once. So start the pool near 25% of RAM, and not over 40%.",
              "voice": "One page can be on the desk and on the table by the door at once. So start the pool near twenty-five percent of memory, and not over forty.",
              "mark": ["desk"], "line": [2, 3], "notes": [["right", "start near 25% of RAM", "mint"]]},
         ]},
        {"part": 4, "title": "Helpers fetch books before Ivy asks",
         "chips": ["`io_method`: worker, io_uring, sync", "I/O Timings 44 to 206 ms, against 179 to 267",
                   "EXPLAIN counts only the wait of the backend"],
         "show": BASE + ["table", "helpers"], "links": {DS: "hide", ND: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}, "helpers": {"people": ["idle", "idle", "idle"]}},
         "code": {"title": "A cold scan of 731 MB, test Mac", "lines": cut("box5 run_b",
             " io_method",
             " worker",
             "I/O Timings: shared read=43.545",
             "Execution Time: 414.238 ms",
             " sync",
             "I/O Timings: shared read=199.239",
             "Execution Time: 523.782 ms")},
         "beats": [
             {"say": "PostgreSQL 18 adds asynchronous reads. A backend asks early for the pages that it needs soon, and works on the pages that are there.",
              "voice": "Postgres eighteen adds asynchronous reads. A backend asks early for the pages that it needs soon, and works on the pages that are there.",
              "mark": ["ivy"]},
             {"say": "Three helpers on a bench fetch books before Ivy asks. In the code, they are the I/O workers, the default of `io_method`.",
              "voice": "Three helpers on a bench fetch books before Ivy asks. In the code, they are the I O workers, the default of I O method.",
              "mark": ["helpers"], "line": [0, 1], "set": {"helpers": {"people": ["wait", "wait", "wait"]}},
              "move": [[TS, "req", 0, "back"]], "notes": [["left", "io_workers = 3", "plain"]]},
             {"say": "Two other methods exist. `io_uring` uses an interface of Linux, and `sync` is the old way: the backend reads each page itself.",
              "voice": "Two other methods exist. I O uring uses an interface of Linux, and sync is the old way: the backend reads each page itself.",
              "mark": ["ivy"], "line": [4]},
             {"say": "A run scanned a table of 731 MB cold, three times with each method.",
              "voice": "A run scanned a table of seven hundred thirty-one megabytes cold, three times with each method.",
              "mark": ["shelf"], "set": {"helpers": {"people": ["wait", "wait", "wait"]}}},
             {"say": "With worker, `I/O Timings` showed 44 to 206 ms. With sync, it showed 179 to 267 ms.",
              "voice": "With worker, I O timings showed forty-four to two hundred six milliseconds. With sync, it showed one hundred seventy-nine to two hundred sixty-seven.",
              "mark": ["ivy"], "line": [2, 5], "notes": [["right", "worker 44-206, sync 179-267 ms", "plain"]]},
             {"say": "The scan times overlap. The line differs because it counts only the wait of the backend, and the helpers wait for it.",
              "mark": ["helpers"], "line": [3, 6], "notes": [["left", "EXPLAIN: the backend's wait only", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "13 tests fail, then pass", "Docker must run for psql"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text stub solrun solxml test",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.store.l03.*'",
             "13 tests completed, 13 failed",
             "internals/src/main/kotlin/sfz/store/l03/BufferPool.kt",
             "./gradlew :internals:test --tests 'sfz.store.l03.*'",
             "tests=\"13\" skipped=\"0\" failures=\"0\"",
             "BUILD SUCCESSFUL in 2s",
             "... pattern 1,2,3,1,4 evicts page 2")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 13 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all thirteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write `victim`, `fetch`, `unpin`, `newPage` and `flushAll` in `BufferPool.kt`.",
              "voice": "Write victim, fetch, unpin, new page and flush all in buffer pool dot K T.",
              "line": [5]},
             {"say": "Run the tests again. With the reference answer, all 13 tests passed in 2 seconds.",
              "voice": "Run the tests again. With the reference answer, all thirteen tests passed in two seconds.",
              "line": [6, 7, 8]},
             {"say": "One test touches pages 1, 2, 3, 1 and 4, and page 2 must leave. It checks where the next sweep starts.",
              "voice": "One test touches pages one, two, three, one and four, and page two must leave. It checks where the next sweep starts.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Back at the desk, the busy books stay",
         "chips": ["Pins, tabs, a corner, two caches", "`shared hit` and `I/O Timings`", "A leaked pin"],
         "show": BASE + ["nina", "table"], "links": {TS: "hide"},
         "set": {"desk": {"books": BUSY, "hand": 2, "corner": 3}},
         "code": {"title": "psql, on your servers", "lines": cut("box1 run_a",
             "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF)",
             "Buffers: shared hit=1280",
             "I/O Timings: shared read=0.119")},
         "beats": [
             {"say": "The next morning, the report runs again in its corner. The busy books are still on the desk, and Omar gets each page at once.",
              "mark": ["desk"], "move": [[ND, "heavy", 0], [DT, "req", 900, "back"]],
              "notes": [["top", "the busy pages stay", "mint"]]},
             {"say": "On your servers, read `shared hit` and `shared read` in each EXPLAIN ANALYZE.",
              "voice": "On your servers, read shared hit and shared read in each explain analyze.",
              "mark": ["desk"], "line": [0, 1]},
             {"say": "Before you call the drive slow, read `I/O Timings`. Under the worker method, that line counts only the wait of the backend.",
              "voice": "Before you call the drive slow, read I O timings. Under the worker method, that line counts only the wait of the backend.",
              "mark": ["table"], "line": [2], "notes": [["right", "read I/O Timings first", "mint"]]},
             {"say": "In your code, look for each early return between a fetch and its unpin. A connection that an error never gives back is a leaked pin too.",
              "mark": ["omar"], "notes": [["top", "where does your pin leak?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "ring", "caching", "uring", "flooding"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
