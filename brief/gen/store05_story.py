#!/usr/bin/env python3
"""The story video of store-05, "LSM trees, SSTables and Bloom filters": writes content/story/store-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store05_stage.py): the same office, the same
clerk Anna who files payment forms, the same supermarket (the B+tree), the pile on the desk and the booklets on the
shelf, the same Ben from support, and it plays alone.

The plan:
- The place: the office of your payments service at the evening rush. Anna, the clerk, files each new payment form. Ben from support asks her for one form.
- The people: Anna (the store) and Ben (the support app that reads one payment).
- The stake: random keys send Anna to a different shelf of the supermarket (the B+tree) for each form. 10,000 inserts dirty 4,238 to 4,319 pages, not 105, and write over 100 bytes of log for each byte that they keep.
- Steps 1 to 4 (part 1): the scene and the guess; uuidv7 against gen_random_uuid: 105 against 4,238 to 4,319 dirty pages; the log notebook gets full pages after a checkpoint: 1.55 MB against 26.3 to 26.6 MB for about 240 KB of data, the write amplification; the turn: a sorted pile on the desk (the memtable) bound into a booklet that never changes (an SSTable), O'Neil and colleagues, 1996.
- Steps 5 to 9 (part 2): auth:2 is PENDING in booklet 1 and CAPTURED in booklet 2; the read asks the pile, then the booklets from the newest, and stops; a delete files a tombstone and the read stops at it; one booklet costs one read: a sparse index of the first key of each block of 16, 63 entries for 1,000 records; the first plain fix fails: more booklets, and a key in the oldest of 20 costs 19 useless reads (read amplification); Cassandra flushes 1,000 cells into one SSTable with a Filter.db file.
- Steps 10 to 12 (part 3): a tag on each booklet, the Bloom filter (m bits, k hashes, no or maybe), where the picture breaks; the guess and the BloomDemo table: 10 bits and 7 hashes gave 0.81%, the formula 0.82%; a sequence diagram of one Cassandra read that the filter of SSTable 2 skips; the limits: exact keys only, no range query, no removal.
- Steps 13 to 15 (part 4): the merge at night (compaction) like sorted card piles, newest wins, tombstones drop last; leveled (RocksDB, write amplification often over 10) against size-tiered (Cassandra, 4 files), and UCS T4 and L10; the tombstone of id 500 survives nodetool compact for gc_grace_seconds, 864,000 seconds, and a queue table fills with tombstones.
- Steps 16 and 17 (part 5): the RUM conjecture, read, update, memory; the evidence of MyRocks (62.3% less space, 75% fewer bytes written, less than half the servers) and its limits; WiscKey and BlobDB for large values.
- Step 18: how to do it on your computer: the PostgreSQL box, BloomDemo, the lab (13 tests fail, then pass).
- Step 19: the return.
- The first fix that fails: a plain pile and booklets with no tags: each flush adds one more place to look, and a key in the oldest of 20 SSTables costs 19 useless block reads.
- The turn: a tag on each booklet says no for most booklets that lack the form, and a merge at night keeps the shelf short.
- The real thing: the EXPLAIN (ANALYZE, WAL) output of PostgreSQL, LsmStore.put, get, flush and compact and SSTable.get of the lab, BloomFilter.mightContain, the BloomDemo table, the Cassandra nodetool, trace and sstabledump output, in code panels and one sequence diagram.
- The cost or the limit: reads across files and dead versions until compaction; leveled compaction writes each byte often more than 10 times; a Bloom filter cannot help a range scan; a tombstone stays for ten days; a short benchmark flatters the LSM tree.
- The return: the next evening Anna files each form in her pile, with no walk. In your code, look for the table that takes many writes, and for the SSTable count and the Bloom filter false ratio in nodetool tablestats.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store05_stage import STAGE, AM, AP, PS, BA   # noqa: E402
from flat import seq                              # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "w-store-05"
LESSON = json.loads((ROOT / "content/lessons/store-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "lsm": (LAB / "solution/kotlin/sfz/store/l05/LsmStore.kt").read_text(),
    "sst": (LAB / "solution/kotlin/sfz/store/l05/SSTable.kt").read_text(),
    "bloom": (LAB / "solution/kotlin/sfz/store/l05/BloomFilter.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/store/l05/demo/BloomDemo.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l05/LsmTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", "") + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
if RUN.exists():   # the raw measured output of the lesson, when this computer still has it
    for f in RUN.glob("*.out"):
        SRC["run_" + f.stem] = f.read_text()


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


MW = "mw"                                  # the supermarket and the log notebook
things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the log notebook of the database (the write-ahead log), behind the supermarket
things["wal"] = {"kind": "Ledger", "at": [4, 13], "phone": None, "name": "Log notebook", "tag": "over",
                 "opts": {"rows": 3, "fresh": False}}
links = dict(STAGE["links"])
links[MW] = ["market", "wal", {"heads": "end"}]

ALL = ["anna", "market", "pile", "shelf", "ben"]
B5 = ["5", "4", "3", "2", "1"]
OFF = {MW: "hide"}


def L(**kw):
    d = dict(OFF)
    d.update(kw)
    return d


SEQ_READ = seq(["Ben", "Anna", "Pile", "Booklets"], [
    {"from": "Ben", "to": "Anna", "label": "get id 700"},
    {"from": "Anna", "to": "Pile", "label": "in the memtable?"},
    {"from": "Pile", "to": "Anna", "label": "no", "kind": "reply"},
    {"from": "Anna", "to": "Booklets", "label": "tag of SSTable 2"},
    {"from": "Booklets", "to": "Anna", "label": "no: skip it", "kind": "reply"},
    {"from": "Anna", "to": "Booklets", "label": "read SSTable 1"},
    {"from": "Booklets", "to": "Anna", "label": "1 live row", "kind": "reply"},
    {"from": "Anna", "to": "Ben", "label": "the row", "kind": "reply"},
], label="One read: the memtable, the Bloom filter of SSTable 2 says no, then one read of SSTable 1")

STORY = {
    "slug": "store-05", "lesson": "store-05", "section": 0,
    "title": "A pile on the desk and tagged booklets: the LSM tree",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: random keys cost a B+tree a page each
        {"part": 0, "title": "Each new form needs a walk to its shelf",
         "chips": ["A B+tree changes pages in place", "10,000 new payments", "A walk for each form"],
         "show": ["anna", "market", "ben"], "set": {"pile": {"forms": 0}}, "links": L(**{AP: "hide", PS: "hide", BA: "hide"}),
         "code": {"title": "psql", "lines": cut("box1",
             "CREATE TABLE ledger_v7 (id uuid PRIMARY KEY,",
             "  amount_cents bigint);",
             "CREATE TABLE ledger_v4 (id uuid PRIMARY KEY,",
             "  amount_cents bigint);")},
         "beats": [
             {"say": "It is the evening rush at your payments service. Anna, the clerk, files each new payment form.",
              "mark": ["anna"], "notes": [["top", "Anna files each payment form", "sand"]]},
             {"say": "Her files are a supermarket. Each form has its own place on one shelf, and she walks there for each form.",
              "mark": ["market"], "move": [[AM, "write", 0]], "notes": [["right", "a place on a shelf", "sand"]]},
             {"say": "In the code, the supermarket is a B+tree, and a shelf is one leaf page of eight kilobytes.",
              "mark": ["market"], "notes": [["top", "the supermarket: a B+tree", "sand"]]},
             {"say": "Ben from support asks Anna for single forms all day. Both of them need her to be fast.",
              "mark": ["ben"]},
             {"say": "Two tables get the same payments. One key starts with the time, and one key is random.",
              "voice": "Two tables get the same payments. One key starts with the time, and one key is random.",
              "mark": ["market"], "line": [0, 1, 2, 3]},
             {"say": "Make a guess: which table writes more to disk, and by how much?",
              "mark": ["market"]},
         ]},
        {"part": 0, "title": "Random keys dirty 4,238 pages, not 105",
         "chips": ["`uuidv7()` against `gen_random_uuid()`", "105 against 4,238 to 4,319", "A new page for each key"],
         "show": ["anna", "market"], "links": L(),
         "code": {"title": "EXPLAIN (ANALYZE, WAL), trimmed", "lines": cut("box1 run_t1",
             "Insert on ledger_v7",
             "  Buffers: shared hit=20354 read=2",
             "    dirtied=105 written=102",
             "Insert on ledger_v4",
             "  Buffers: shared hit=40175",
             "    dirtied=4238 written=87")},
         "beats": [
             {"say": "Each table holds 1,000,000 rows. After a `CHECKPOINT`, each table gets 10,000 more rows.",
              "voice": "Each table holds one million rows. After a checkpoint, each table gets ten thousand more rows.",
              "mark": ["market"]},
             {"say": "With `uuidv7()`, each new key is the largest yet. Anna walks to the last shelf, again and again.",
              "voice": "With U U I D version seven, each new key is the largest yet. Anna walks to the last shelf, again and again.",
              "mark": ["market"], "line": [0, 1, 2], "move": [[AM, "write", 0], [AM, "write", 600]],
              "notes": [["right", "time order: 105 dirty pages", "mint"]]},
             {"say": "That insert dirtied 105 pages in each run. One page takes many forms before its write.",
              "voice": "That insert dirtied one hundred five pages in each run. One page takes many forms before its write.",
              "mark": ["market"], "line": [2]},
             {"say": "With `gen_random_uuid()`, each key lands on a different shelf. Anna walks the full shop for each form.",
              "voice": "With gen random U U I D, each key lands on a different shelf. Anna walks the full shop for each form.",
              "mark": ["anna"], "line": [3, 4, 5], "move": [[AM, "write", 0], [AM, "write", 400], [AM, "write", 800]]},
             {"say": "Three runs dirtied 4,238 to 4,319 pages. Each of those pages goes back to disk later as a full 8 KB page.",
              "voice": "Three runs dirtied four thousand two hundred thirty-eight to four thousand three hundred nineteen pages. Each of those pages goes back to disk later as a full eight kilobyte page.",
              "mark": ["market"], "line": [5], "notes": [["right", "random: 4,238 to 4,319 pages", "danger"]]},
         ]},
        {"part": 0, "title": "Over 100 bytes of log for each byte kept",
         "chips": ["Full-page images after a checkpoint", "1.55 MB against 26.3 to 26.6 MB", "Write amplification"],
         "show": ["anna", "market", "wal"], "links": {},
         "code": {"title": "EXPLAIN (ANALYZE, WAL), trimmed", "lines": cut("box1 run_t1",
             "Insert on ledger_v7",
             "  WAL: records=20038 fpi=3",
             "    bytes=1553069",
             "Insert on ledger_v4",
             "  WAL: records=20023 fpi=4151",
             "    bytes=26550385")},
         "beats": [
             {"say": "Before a page changes, the database writes the change in its log notebook, the write-ahead log.",
              "mark": ["wal"], "move": [[MW, "write", 0]], "notes": [["top", "the log notebook: the WAL", "sand"]]},
             {"say": "After a checkpoint, the first change to a page copies the full page into the log. That is a full-page image.",
              "mark": ["wal"], "set": {"wal": {"rows": 9, "fresh": True}}, "line": [4],
              "notes": [["right", "fpi: a full-page image", "plain"]]},
             {"say": "Time-ordered keys logged 1.55 MB. Random keys logged 26.3 to 26.6 MB, about seventeen times the bytes.",
              "voice": "Time-ordered keys logged one point five five megabytes. Random keys logged twenty-six point three to twenty-six point six megabytes, about seventeen times the bytes.",
              "mark": ["wal"], "line": [1, 2, 4, 5], "notes": [["right", "random: 26.3 to 26.6 MB", "danger"]]},
             {"say": "The new rows hold only 24 bytes of data each, about 240 KB in all.",
              "voice": "The new rows hold only twenty-four bytes of data each, about two hundred forty kilobytes in all.",
              "mark": ["market"]},
             {"say": "So random inserts write over 100 bytes of log for each byte that they keep. That ratio is the write amplification.",
              "voice": "So random inserts write over one hundred bytes of log for each byte that they keep. That ratio is the write amplification.",
              "mark": ["wal"], "notes": [["top", "write amplification: over 100", "danger"]]},
         ]},
        {"part": 0, "title": "A sorted pile, bound into booklets",
         "chips": ["The memtable, then a flush", "One sequential write", "The SSTable never changes"],
         "show": ALL[:4], "set": {"pile": {"forms": 0}, "shelf": {"books": []}}, "links": L(**{BA: "hide", AM: "hide"}),
         "code": {"title": "LsmStore.kt", "lines": cut("lsm",
             "fun put(key: String, value: ByteArray) {",
             "    memtable[key] = value",
             " if (memtableBytes >= memtableLimit) flush()",
             "fun flush() {",
             "    val t = SSTable.write(",
             "    tables.add(0, t)",
             "    memtable.clear()")},
         "beats": [
             {"say": "So Anna stops the walks. She puts each new form on a pile on her desk, in order by number.",
              "mark": ["pile"], "set": {"pile": {"forms": 5, "hot": True}}, "move": [[AP, "write", 0], [AP, "write", 500]],
              "notes": [["left", "a sorted pile", "sand"]]},
             {"say": "In the code, the pile is the memtable, a sorted map in memory. A put changes only the memtable.",
              "mark": ["pile"], "line": [0, 1], "notes": [["left", "the pile: the memtable", "sand"]]},
             {"say": "When the pile is full, Anna binds it into a booklet and puts it on the shelf, newest in front.",
              "mark": ["shelf"], "line": [2, 3, 4, 5, 6], "set": {"pile": {"forms": 0, "hot": False}, "shelf": {"books": ["1"]}},
              "move": [[PS, "write", 0]]},
             {"say": "That booklet is an SSTable, a sorted string table. It goes to disk in one sequential write, and it never changes.",
              "voice": "That booklet is an S S table, a sorted string table. It goes to disk in one sequential write, and it never changes.",
              "mark": ["shelf"], "notes": [["top", "a booklet: an SSTable", "sand"]]},
             {"say": "The design is the LSM tree, the log-structured merge tree of O'Neil and three colleagues, from 1996.",
              "voice": "The design is the L S M tree, the log-structured merge tree of O'Neil and three colleagues, from nineteen ninety-six.",
              "mark": ["anna"], "notes": [["top", "the LSM tree: O'Neil, 1996", "plain"]]},
         ]},
        # ================= part 2: read the newest file first
        {"part": 1, "title": "The newest booklet with the form answers",
         "chips": ["The memtable, then newest to oldest", "`auth:2` is CAPTURED", "Only the order says which is current"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": ["2", "1"]}}, "links": L(**{AM: "hide"}),
         "code": {"title": "LsmStore.kt", "lines": cut("lsm",
             "fun get(key: String): ByteArray? {",
             "  if (memtable.containsKey(key))",
             "    return memtable[key]",
             "  for (t in tables) {",
             "    when (val r = t.get(key)) {",
             "      is Lookup.Value -> return r.bytes",
             "      Lookup.Missing -> continue")},
         "beats": [
             {"say": "Take payment `auth:2`. The bank says yes, and Anna files PENDING, which goes into booklet 1.",
              "voice": "Take payment auth two. The bank says yes, and Anna files pending, which goes into booklet one.",
              "mark": ["shelf"], "notes": [["left", "booklet 1: PENDING", "plain"]]},
             {"say": "The money moves, and she files CAPTURED. That form goes into booklet 2, and booklet 1 stays as it was.",
              "voice": "The money moves, and she files captured. That form goes into booklet two, and booklet one stays as it was.",
              "mark": ["shelf"], "notes": [["left", "booklet 2: CAPTURED", "plain"]]},
             {"say": "Now the disk holds two versions. Only the order of the booklets says which version is current.",
              "mark": ["shelf"]},
             {"say": "Ben asks for `auth:2`. Anna looks in the pile first, then in the booklets from the newest.",
              "voice": "Ben asks for auth two. Anna looks in the pile first, then in the booklets from the newest.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "move": [[BA, "req", 0], [AP, "req", 700]]},
             {"say": "Booklet 2 says CAPTURED, and the read stops there. Booklet 1 is never asked.",
              "voice": "Booklet two says captured, and the read stops there. Booklet one is never asked.",
              "mark": ["shelf"], "line": [4, 5], "set": {"shelf": {"hot": 0}},
              "move": [[PS, "req", 0], [PS, "back", 700, "back"], [BA, "back", 1400, "back"]],
              "notes": [["top", "newest first, then stop", "mint"]]},
         ]},
        {"part": 1, "title": "A delete files a tombstone",
         "chips": ["A delete writes a record", "The tombstone answers first", "Stop, or the old value returns"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": ["3", "2", "1"], "tomb": [0]}}, "links": L(**{AM: "hide"}),
         "code": {"title": "LsmStore.kt", "lines": cut("lsm",
             "fun delete(key: String) {",
             "    memtable[key] = null",
             "...",
             "        Lookup.Tombstone -> return null",
             "        Lookup.Missing -> continue")},
         "beats": [
             {"say": "A customer cancels payment `auth:2`. Anna cannot change an old booklet, so she files a new form.",
              "voice": "A customer cancels payment auth two. Anna cannot change an old booklet, so she files a new form.",
              "mark": ["pile"], "move": [[AP, "write", 0]]},
             {"say": "That form says that the key is deleted. In the code, it is a tombstone.",
              "mark": ["shelf"], "line": [0, 1], "notes": [["top", "a tombstone: key deleted", "plain"]]},
             {"say": "A read that meets the tombstone first answers not found, and it must stop there.",
              "mark": ["shelf"], "line": [3], "set": {"shelf": {"hot": 0}}, "move": [[PS, "req", 0]]},
             {"say": "If the read goes on, booklet 2 returns CAPTURED, a payment that the customer cancelled.",
              "voice": "If the read goes on, booklet two returns captured, a payment that the customer cancelled.",
              "mark": ["shelf"], "line": [4], "notes": [["top", "no stop: old value returns", "danger"]]},
         ]},
        {"part": 1, "title": "One booklet costs one read",
         "chips": ["A sparse index of each block", "16 records a block, 63 entries", "One read for each lookup"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": ["3", "2", "1"]}}, "links": L(**{AM: "hide"}),
         "code": {"title": "SSTable.kt", "lines": cut("sst",
             "fun get(key: String): Lookup {",
             "  val b = blockFor(key)",
             "  val from = indexOffsets[b]",
             "  val block = ByteBuffer.allocate(",
             "  readFully(block, from)",
             "    if (c == 0) return ...",
             "    if (c > 0) return Lookup.Missing")},
         "beats": [
             {"say": "Inside a booklet, the forms are in order, in blocks. The first page lists the first number of each block.",
              "mark": ["shelf"], "notes": [["top", "a list of blocks", "sand"]]},
             {"say": "In the code, that list is a sparse index. It holds only the first key of each block.",
              "mark": ["shelf"], "line": [0, 1]},
             {"say": "In the lab, a block is 16 records, so 1,000 records need 63 index entries.",
              "voice": "In the lab, a block is sixteen records, so one thousand records need sixty-three index entries.",
              "mark": ["shelf"], "line": [2], "notes": [["left", "1,000 records: 63 entries", "plain"]]},
             {"say": "A lookup finds its block in the index, reads that block in one read, and scans it.",
              "mark": ["shelf"], "line": [3, 4, 5, 6], "set": {"shelf": {"hot": 0}}, "move": [[PS, "req", 0], [PS, "back", 800, "back"]]},
             {"say": "The lab test counts exactly one read for each lookup. So where is the problem?",
              "mark": ["anna"]},
         ]},
        {"part": 1, "title": "Twenty booklets: nineteen useless reads",
         "chips": ["Each flush adds a booklet", "A key in the oldest of 20", "Read amplification"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": B5}}, "links": L(**{AM: "hide"}),
         "beats": [
             {"say": "Each full pile adds one more booklet, and the shelf gets longer.",
              "mark": ["shelf"], "move": [[PS, "write", 0]], "notes": [["top", "each flush: one more booklet", "plain"]]},
             {"say": "Ben asks for an old payment. Anna opens the newest booklet, then the next, and the next.",
              "mark": ["shelf"], "set": {"shelf": {"hot": 0}}, "move": [[BA, "req", 0], [PS, "req", 600], [PS, "req", 1100]]},
             {"say": "The form is in the oldest booklet. Each booklet before it cost one block read, and none had the form.",
              "mark": ["shelf"], "set": {"shelf": {"hot": 4}}, "move": [[PS, "req", 0], [PS, "back", 800, "back"]]},
             {"say": "A key that only the oldest of 20 SSTables holds costs 19 useless block reads first.",
              "voice": "A key that only the oldest of twenty S S tables holds costs nineteen useless block reads first.",
              "mark": ["shelf"], "notes": [["top", "20 SSTables: 19 useless reads", "danger"]]},
             {"say": "In the code, the disk reads for one lookup are the read amplification. The pile alone is not the full fix.",
              "mark": ["shelf"], "notes": [["left", "read amplification", "danger"]]},
         ]},
        {"part": 1, "title": "Cassandra flushes 1,000 cells into one file",
         "chips": ["`nodetool flush`", "SSTable count 0, then 1", "A file of each kind"],
         "show": ALL, "set": {"pile": {"forms": 6, "hot": True}, "shelf": {"books": []}}, "links": L(**{AM: "hide", BA: "hide"}),
         "code": {"title": "Cassandra 5.0.9, on the test Mac", "lines": cut("box2 run_c1",
             "SSTable count: 0",
             "Memtable cell count: 1000",
             "SSTable count: 1",
             "Memtable cell count: 0",
             "nb-1-big-Data.db",
             "nb-1-big-Filter.db",
             "nb-1-big-Index.db",
             "nb-1-big-Summary.db")},
         "beats": [
             {"say": "Cassandra is an LSM tree that you can watch. The lab loads 1,000 payments into one table.",
              "voice": "Cassandra is an L S M tree that you can watch. The lab loads one thousand payments into one table.",
              "mark": ["pile"], "line": [0, 1], "notes": [["left", "1,000 cells in the memtable", "plain"]]},
             {"say": "Then `nodetool flush` binds the pile. The SSTable count goes from 0 to 1, and the memtable is empty.",
              "voice": "Then node tool flush binds the pile. The S S table count goes from zero to one, and the memtable is empty.",
              "mark": ["shelf"], "line": [2, 3], "set": {"pile": {"forms": 0, "hot": False}, "shelf": {"books": ["1"]}},
              "move": [[PS, "write", 0]], "notes": [["top", "one flush: one SSTable", "mint"]]},
             {"say": "One SSTable is a set of files. `Data.db` holds the rows, and `Index.db` and `Summary.db` find them.",
              "voice": "One S S table is a set of files. Data dot D B holds the rows, and index and summary find them.",
              "mark": ["shelf"], "line": [4, 6, 7]},
             {"say": "And one file is `Filter.db`. What does a filter do for a read?",
              "voice": "And one file is filter dot D B. What does a filter do for a read?",
              "mark": ["shelf"], "line": [5]},
         ]},
        # ================= part 3: a Bloom filter skips most files
        {"part": 2, "title": "A tag on each booklet says no or maybe",
         "chips": ["A Bloom filter: m bits, k hashes", "One 0 bit: never added", "A wrong no never occurs"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": B5, "slips": True}}, "links": L(**{AM: "hide"}),
         "code": {"title": "BloomFilter.kt", "lines": cut("bloom",
             "fun add(key: String) {",
             "  for (i in 0 until hashes)",
             "    setBit(bitIndex(h1, h2, i))",
             "fun mightContain(key: String): Boolean {",
             "  for (i in 0 until hashes) {",
             "    if (!getBit(bitIndex(h1, h2, i)))",
             "      return false",
             "  return true")},
         "beats": [
             {"say": "Anna ties a small tag to each booklet. The tag answers one question: is this form maybe inside?",
              "mark": ["shelf"], "notes": [["top", "a tag on each booklet", "sand"]]},
             {"say": "Here the picture breaks. No real clerk can know that a booklet lacks a form without a look inside.",
              "mark": ["anna"]},
             {"say": "In the code, the tag is a Bloom filter: an array of bits, all zero, and a few hash functions.",
              "mark": ["shelf"], "notes": [["top", "the tag: a Bloom filter", "sand"]]},
             {"say": "To add a key, set the bits that its hashes pick. To check a key, read the same bits.",
              "mark": ["shelf"], "line": [0, 1, 2, 3, 4]},
             {"say": "One bit at zero means that the key was never added, so Anna skips that booklet. All bits at one mean maybe.",
              "mark": ["shelf"], "line": [5, 6, 7], "set": {"shelf": {"skip": [0, 1, 2, 3], "hot": 4}},
              "move": [[PS, "req", 0], [PS, "back", 800, "back"]], "notes": [["left", "four tags say no", "mint"]]},
             {"say": "A wrong maybe is a false positive, and it costs one wasted read. A wrong no never occurs.",
              "mark": ["shelf"], "notes": [["left", "a wrong maybe: one read", "plain"]]},
         ]},
        {"part": 2, "title": "Ten bits for each key: 0.81% wrong",
         "chips": ["`BloomDemo`, 100,000 ids", "10 bits, 7 hashes: 0.81%", "Two more bits: 2.5 times fewer"],
         "show": ALL, "set": {"pile": {"forms": 2}, "shelf": {"books": B5, "slips": True}}, "links": L(**{AM: "hide"}),
         "flat": {"code": {"title": "Output of BloomDemo, on the test Mac", "lines": cut("box3 run_bloom",
             "bits/key  hashes  filter size  measured FP  formula",
             "       2       1      24.4 KB       39.24%   39.35%",
             "       4       3      48.8 KB       14.74%   14.69%",
             "       6       4      73.2 KB        5.62%    5.61%",
             "       8       6      97.7 KB        2.16%    2.16%",
             "      10       7     122.1 KB        0.81%    0.82%",
             "      12       8     146.5 KB        0.31%    0.31%",
             "      16      11     195.3 KB        0.04%    0.05%")}},
         "beats": [
             {"say": "The demo puts 100,000 payment ids into a filter. Then it checks 1,000,000 ids that it never added.",
              "voice": "The demo puts one hundred thousand payment ids into a filter. Then it checks one million ids that it never added.",
              "mark": ["shelf"], "line": [0]},
             {"say": "Make a guess: with ten bits for each key, how many wrong maybes come back?",
              "mark": ["shelf"]},
             {"say": "Ten bits and seven hashes gave 0.81% on the test Mac. The formula gives 0.82%.",
              "voice": "Ten bits and seven hashes gave zero point eight one percent on the test Mac. The formula gives zero point eight two percent.",
              "mark": ["shelf"], "line": [5], "notes": [["left", "10 bits, 7 hashes: 0.81%", "mint"]]},
             {"say": "The best number of hashes is about 0.69 times the bits for each key. Each two more bits cut the rate by about 2.5 times.",
              "voice": "The best number of hashes is about zero point six nine times the bits for each key. Each two more bits cut the rate by about two and a half times.",
              "mark": ["shelf"], "line": [3, 4, 5, 6, 7]},
             {"say": "So a tag of ten bits skips about 99% of the booklets that lack the form.",
              "voice": "So a tag of ten bits skips about ninety-nine percent of the booklets that lack the form.",
              "line": [5]},
         ]},
        {"part": 2, "title": "The filter of SSTable 2 skips the read",
         "chips": ["`TRACING ON` in cqlsh", "Id 700: SSTable 2 skipped", "A range query cannot use it"],
         "flat": {"svg": SEQ_READ},
         "beats": [
             {"say": "Here is one real read in Cassandra, in order. Ben asks for the payment with id 700.",
              "voice": "Here is one real read in Cassandra, in order. Ben asks for the payment with id seven hundred.",
              "n": 1, "hi": ["m0"]},
             {"say": "Anna asks the memtable first, and the memtable does not have it.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The newest file is SSTable 2. Its Bloom filter says no, and the trace prints \"Bloom filter allows skipping sstable 2\".",
              "voice": "The newest file is S S table two. Its Bloom filter says no, and the trace prints one line for the skip.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "So only SSTable 1 gets a read, and it gives one live row back to Ben.",
              "voice": "So only S S table one gets a read, and it gives one live row back to Ben.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "Cassandra uses a false positive chance of 0.01 by default. Its filter file for 1,000 keys was 1,264 bytes, about ten bits for each key.",
              "voice": "Cassandra uses a false positive chance of zero point zero one by default. Its filter file for one thousand keys was one thousand two hundred sixty-four bytes, about ten bits for each key.",
              "n": 8, "hi": ["m4"]},
             {"say": "A tag knows exact keys only. A range query, such as each payment of one card today, opens each booklet.",
              "n": 8, "hi": ["p:Booklets"]},
         ]},
        # ================= part 4: compaction merges files
        {"part": 3, "title": "At night, Anna merges the booklets",
         "chips": ["Compaction in the background", "The newest version wins", "A tombstone goes last"],
         "show": ALL[:4], "set": {"pile": {"forms": 2}, "shelf": {"books": B5, "slips": True}}, "links": L(**{AM: "hide", BA: "hide"}),
         "code": {"title": "LsmStore.kt", "lines": cut("lsm",
             "fun compact() {",
             "  val merged = TreeMap<String, ByteArray?>()",
             "  for (t in tables.asReversed()) {",
             "  for ((k, v) in t.entries()) merged[k] = v",
             "  for ((k, v) in merged)",
             "    if (v != null) live[k] = v",
             "  for (t in old) {",
             "    Files.delete(t.path)")},
         "beats": [
             {"say": "With no cleanup, each old version and each deleted key still takes shelf space, and each read checks more booklets.",
              "mark": ["shelf"], "notes": [["top", "old versions take space", "danger"]]},
             {"say": "So at night, Anna merges the booklets, as you merge sorted piles of cards.",
              "mark": ["shelf"], "line": [0, 1], "notes": [["top", "a merge of sorted piles", "sand"]]},
             {"say": "She reads all of them in key order, takes the smallest key, and keeps only its newest form.",
              "mark": ["shelf"], "line": [2, 3]},
             {"say": "In the code, this is compaction. The lab drops each tombstone, because no older booklet is left.",
              "mark": ["shelf"], "line": [4, 5], "set": {"shelf": {"books": [["6", 2]], "slips": True}},
              "notes": [["top", "compaction: one new booklet", "mint"]]},
             {"say": "Only then does she throw away the old booklets. A tombstone that goes too early lets the old value return.",
              "mark": ["shelf"], "line": [6, 7], "notes": [["left", "a tombstone goes last", "danger"]]},
         ]},
        {"part": 3, "title": "Leveled or size-tiered: writes against reads",
         "chips": ["RocksDB: leveled", "Cassandra: size-tiered, 4 files", "Write amplification often over 10"],
         "show": ALL[:4], "set": {"pile": {"forms": 2}, "shelf": {"books": [["7", 2], ["6", 2]], "slips": True}},
         "links": L(**{AM: "hide", BA: "hide"}),
         "code": {"title": "DESCRIBE TABLE lsm.auths, trimmed", "lines": cut("run_c2",
             "AND bloom_filter_fp_chance = 0.01",
             "AND compaction = {'class': '...",
             "SizeTieredCompactionStrategy',",
             "'min_threshold': '4'}",
             "AND gc_grace_seconds = 864000")},
         "beats": [
             {"say": "Which booklets to merge is the main setting of an LSM tree. There are two ways.",
              "voice": "Which booklets to merge is the main setting of an L S M tree. There are two ways.",
              "mark": ["shelf"]},
             {"say": "Leveled compaction is the default of RocksDB. When level zero has 4 files, they merge into level 1.",
              "voice": "Leveled compaction is the default of Rocks D B. When level zero has four files, they merge into level one.",
              "mark": ["shelf"], "notes": [["left", "leveled: one file a level", "plain"]]},
             {"say": "Each level is ten times bigger, and a read checks at most one file for each level. Its write amplification is often larger than 10.",
              "voice": "Each level is ten times bigger, and a read checks at most one file for each level. Its write amplification is often larger than ten.",
              "mark": ["shelf"], "notes": [["left", "writes: often over 10 times", "danger"]]},
             {"say": "Size-tiered compaction is the default of a Cassandra table. It waits for 4 files of a similar size and merges them.",
              "voice": "Size-tiered compaction is the default of a Cassandra table. It waits for four files of a similar size and merges them.",
              "mark": ["shelf"], "line": [1, 2, 3], "notes": [["right", "size-tiered: 4 similar files", "plain"]]},
             {"say": "Each byte gets fewer rewrites, but a key can sit in more files, so reads check more of them.",
              "mark": ["shelf"], "notes": [["right", "fewer writes, more reads", "danger"]]},
             {"say": "Cassandra five also has the Unified Compaction Strategy. It shows the two ways as two ends of one dial, T four and L ten.",
              "voice": "Cassandra five also has the unified compaction strategy. It shows the two ways as two ends of one dial, T four and L ten.",
              "mark": ["shelf"]},
         ]},
        {"part": 3, "title": "A tombstone stays for ten days",
         "chips": ["`nodetool compact`", "`gc_grace_seconds` = 864,000", "A queue table fills with tombstones"],
         "show": ALL[:4], "set": {"pile": {"forms": 2}, "shelf": {"books": ["3", "2", "1"], "tomb": [0], "slips": True}},
         "links": L(**{AM: "hide", BA: "hide"}),
         "code": {"title": "sstabledump, after the compaction", "lines": cut("box4",
             "nb-4-big-Data.db",
             "      \"key\" : [ \"500\" ],",
             "      \"deletion_info\" : {",
             "        \"marked_deleted\" : ...")},
         "beats": [
             {"say": "In Cassandra, the lab deletes the payment with id 500 and flushes. A third SSTable holds only its tombstone.",
              "voice": "In Cassandra, the lab deletes the payment with id five hundred and flushes. A third S S table holds only its tombstone.",
              "mark": ["shelf"], "notes": [["top", "SSTable 3: one tombstone", "plain"]]},
             {"say": "Make a guess: does the tombstone survive a full compaction?",
              "mark": ["shelf"]},
             {"say": "It does. After `nodetool compact`, one file is left, and it still holds the tombstone of id 500.",
              "voice": "It does. After node tool compact, one file is left, and it still holds the tombstone of id five hundred.",
              "mark": ["shelf"], "line": [0, 1, 2, 3], "set": {"shelf": {"books": [["4", 2]], "tomb": [0], "slips": True}},
              "notes": [["top", "the tombstone survives", "mint"]]},
             {"say": "Cassandra keeps it for `gc_grace_seconds`, 864,000 seconds, which is ten days.",
              "voice": "Cassandra keeps it for G C grace seconds, eight hundred sixty-four thousand seconds, which is ten days.",
              "mark": ["shelf"], "notes": [["left", "864,000 seconds: 10 days", "plain"]]},
             {"say": "Another copy of the row can miss the delete. Without the tombstone, a repair copies the old row back, a zombie.",
              "mark": ["shelf"], "notes": [["left", "too early: a zombie row", "danger"]]},
             {"say": "So a table used as a queue fills with tombstones, and each read of the oldest jobs scans them.",
              "mark": ["pile"], "notes": [["top", "no queue in LSM tables", "danger"]]},
         ]},
        # ================= part 5: when an LSM tree wins
        {"part": 4, "title": "Read, update, memory: each design pays",
         "chips": ["The RUM conjecture", "B+tree: a page for each insert", "LSM: reads and merges"],
         "show": ALL[:4], "set": {"pile": {"forms": 2}, "shelf": {"books": [["7", 2], ["6", 2]], "slips": True}},
         "links": L(**{AM: "solid", BA: "hide"}),
         "beats": [
             {"say": "So which wins, the supermarket or the booklets? The RUM conjecture names three costs: read, update and memory.",
              "voice": "So which wins, the supermarket or the booklets? The R U M conjecture names three costs: read, update and memory.",
              "mark": ["market", "shelf"], "notes": [["top", "read, update, memory", "plain"]]},
             {"say": "A design that limits two of them pays with the third.",
              "mark": ["anna"]},
             {"say": "The supermarket finds each form in a few steps. It pays with a page write for each random insert and with part-empty shelves.",
              "mark": ["market"], "move": [[AM, "write", 0]], "notes": [["right", "B+tree: pays on inserts", "danger"]]},
             {"say": "The booklets make each write sequential. They pay with reads across booklets and with dead versions until the merge.",
              "mark": ["shelf"], "move": [[PS, "write", 0]], "notes": [["left", "LSM: pays on reads, merges", "danger"]]},
             {"say": "Choose an LSM tree for many writes that you read back by key. Choose a B+tree for many reads and range scans.",
              "voice": "Choose an L S M tree for many writes that you read back by key. Choose a B+tree for many reads and range scans.",
              "mark": ["shelf"], "notes": [["top", "many writes by key: LSM", "mint"]]},
         ]},
        {"part": 4, "title": "MyRocks took 62.3% less space",
         "chips": ["Facebook UDB, August 2017", "75% fewer bytes to flash", "A short benchmark flatters it"],
         "show": ALL[:4], "set": {"pile": {"forms": 2}, "shelf": {"books": [["7", 2], ["6", 2]], "slips": True}},
         "links": L(**{AM: "hide", BA: "hide"}),
         "code": {"title": "RocksDB options for large values", "lines": cut("text",
             "enable_blob_files",
             "min_blob_size")},
         "beats": [
             {"say": "The best evidence is from Facebook. It moved its main MySQL user database from InnoDB to MyRocks.",
              "voice": "The best evidence is from Facebook. It moved its main My S Q L user database from Inno D B to My Rocks.",
              "mark": ["shelf"]},
             {"say": "The move ended in August 2017. The same data took 62.3% less space than in compressed InnoDB.",
              "voice": "The move ended in August twenty seventeen. The same data took sixty-two point three percent less space than in compressed Inno D B.",
              "mark": ["shelf"], "notes": [["left", "62.3% less space", "mint"]]},
             {"say": "Bytes written to flash went down by 75%, and the database needed less than half the servers.",
              "voice": "Bytes written to flash went down by seventy-five percent, and the database needed less than half the servers.",
              "mark": ["shelf"], "notes": [["left", "75% fewer bytes written", "mint"]]},
             {"say": "That database was heavy on writes, and its data did not fit in memory. A short benchmark of an empty store has nothing to compact.",
              "mark": ["market"], "notes": [["right", "test until compaction starts", "danger"]]},
             {"say": "Large values add one more choice. WiscKey keeps only keys in the tree and puts values in a separate log.",
              "voice": "Large values add one more choice. Wisc Key keeps only keys in the tree and puts values in a separate log.",
              "mark": ["shelf"]},
             {"say": "RocksDB has the idea as BlobDB, with the options `enable_blob_files` and `min_blob_size`.",
              "voice": "Rocks D B has the idea as Blob D B, with the options enable blob files and min blob size.",
              "mark": ["shelf"], "line": [0, 1]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "13 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal, in labs/", "lines": cut("box1 box3 task text run_bloom",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:demo -Pmain=sfz.store.l05.demo...",
             "      10       7     122.1 KB        0.81%    0.82%",
             "./gradlew :internals:test --tests 'sfz.store.l05.*'",
             "src/main/kotlin/sfz/store/l05/BloomFilter.kt",
             "src/main/kotlin/sfz/store/l05/SSTable.kt",
             "src/main/kotlin/sfz/store/l05/LsmStore.kt",
             "All 13 tests in BloomFilterTest and LsmTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L.",
              "line": [0, 1]},
             {"say": "Then run `BloomDemo` with Gradle, and read the row of ten bits for each key.",
              "voice": "Then run Bloom demo with Gradle, and read the row of ten bits for each key.",
              "line": [2, 3]},
             {"say": "Run the lab tests. On the test Mac, all 13 tests failed at first.",
              "voice": "Run the lab tests. On the test Mac, all thirteen tests failed at first.",
              "line": [4]},
             {"say": "Write the Bloom filter, then `SSTable.get`. Then write put, delete, get, flush and compact of the store.",
              "voice": "Write the Bloom filter, then the get of the S S table. Then write put, delete, get, flush and compact of the store.",
              "line": [5, 6, 7]},
             {"say": "You are done when all 13 tests pass.",
              "voice": "You are done when all thirteen tests pass.",
              "line": [8]},
         ]},
        {"part": 4, "title": "Back at the desk, no walk for each form",
         "chips": ["A pile, tagged booklets, a merge", "`nodetool tablestats`", "A queue table of tombstones"],
         "show": ALL, "set": {"pile": {"forms": 0}, "shelf": {"books": [["7", 2], ["6", 2]], "slips": True}},
         "links": L(**{AM: "hide"}),
         "code": {"title": "a shell in the Cassandra container", "lines": cut("box2",
             "nodetool tablestats lsm.auths",
             "SSTable count: 1",
             "Memtable cell count: 0")},
         "beats": [
             {"say": "The next evening, Anna files each form on her pile, with no walk. Full piles become booklets, each with a tag.",
              "mark": ["pile"], "set": {"pile": {"forms": 6, "hot": True}},
              "move": [[AP, "write", 0], [AP, "write", 450], [AP, "write", 900]],
              "notes": [["top", "each form on the pile", "mint"]]},
             {"say": "Ben asks for a form, and the tags skip most booklets. At night, the merge keeps the shelf short.",
              "mark": ["ben"], "set": {"shelf": {"books": [["7", 2], ["6", 2]], "slips": True, "skip": [0], "hot": 1}},
              "move": [[BA, "req", 0], [PS, "req", 600], [PS, "back", 1300, "back"], [BA, "back", 1900, "back"]]},
             {"say": "In your code, look for the table that takes the most writes, and ask which design fits it.",
              "mark": ["anna"], "notes": [["top", "which table takes many writes?", "sand"]]},
             {"say": "When a Cassandra read is slow, run `nodetool tablestats`. Read the SSTable count and the Bloom filter false ratio.",
              "voice": "When a Cassandra read is slow, run node tool table stats. Read the S S table count and the Bloom filter false ratio.",
              "mark": ["shelf"], "line": [0, 1], "notes": [["left", "count the booklets", "mint"]]},
             {"say": "And look for a queue in an LSM table. Each delete there is a tombstone that waits ten days.",
              "voice": "And look for a queue in an L S M table. Each delete there is a tombstone that waits ten days.",
              "mark": ["shelf"], "notes": [["right", "a queue: many tombstones", "danger"]]},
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
                if w.lower() not in {"morning", "evening", "nothing", "thing", "string", "pending", "setting"}:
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
    out = ROOT / "content/story/store-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
