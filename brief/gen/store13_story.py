#!/usr/bin/env python3
"""The story video of store-13, "Inside Neo4j: native graph storage, memory and clustering": writes
content/story/store-13.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store13_stage.py):
the same station hall, the same Nina and Leo, the same node lockers, relationship lockers, reading desk and notebook,
and it plays alone.

The plan:
- The place: the wall of station lockers where the fraud graph lives: 13 accounts, 9 devices, 6 phones and 37 relationships. A card payment waits while Nina checks account A-3101.
- The people: Nina, the fraud analyst who walks the lockers (the queries), and Leo, the keeper of the station (the Neo4j server), with his notebook (the transaction log).
- The stake: each card payment waits for the walk of Nina. A slow walk, or lockers that lose changes in a crash, holds up the payments.
- Steps 1 to 6 (part 1): the payment waits; a link table pays a B+tree search for each hop; record N sits at byte N times the width (node 2 at byte 30, relationship 28 at byte 952, pages of 8,192 bytes); locker 2 says open 28, then 26, 5 and 4, five reads; the real bytes of od and the two chains of each relationship, the degree in the head; 100,000 more transfers and the same five reads, while the tree grows to three levels.
- Steps 7 to 9 (part 2): the desk is the page cache, a miss is more than 100 times slower (0.56 against 91 microseconds); the heap holds plans and open transactions, and the three rules (1.2 times the files, a fixed heap of 31 GB or less, 1 GB for the operating system); the tool splits 64 GB into a 24 GB heap and a 28 GB page cache, and sees only 2 MB of lab files.
- Steps 10 to 14 (part 3): right after the load the relationship file is 0 bytes; a sequence diagram of a commit (append, fsync, change the pages, reply, checkpoint later); 2,000 transfers grow the log to 270,910 bytes and not the file; a kill, recovery of 1 transaction in 130 to 161 ms, 2,001 transfers, then 73,728 bytes after a clean stop; one index finds the start of the walk.
- Steps 15 and 16 (part 4): one server: neo4j.conf, the NEO4J_ variables, the data folder and neo4j-admin; Community Edition refuses CREATE DATABASE, and a dump and a load bring back 2,001 transfers with the server down.
- Steps 17 and 18 (part 5): a sequence diagram of a cluster write (2 of 3 primaries, a secondary pulls the log, a bookmark); the routing table of a neo4j:// address and the choice by the cost of downtime.
- Steps 19 and 20: how to do it on your computer; the return.
- The first fix that fails: test with the default memory on the 2 MB lab graph. It fits any cache, so each walk looks fast; the real graph does not fit, and each walk reads the disk.
- The turn: size the desk from the files times 1.2, let each commit wait only for the notebook, keep a dump, and let three keepers vote when payments wait for the graph.
- The real thing: the cypher-shell and od output of the boxes, locate and JoinTableGraph of the lab, the lab test of 100,000 transfers, neo4j-admin memory-recommendation, the file sizes, database info, the recovery line, SHOW INDEXES, the dump and the routing table, in code panels.
- The cost or the limit: a miss reads the SSD; a crash needs a replay of the log; a Community backup stops the server and loses later changes; a cluster is Enterprise only, and a secondary can be behind.
- The return: the next morning Nina walks A-3101 again, locker 2, 28, 26, 5 and 4, all from the desk. In your code, look for the size of server.memory.pagecache.size against the size of your data and indexes.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store13_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
LESSON = json.loads((ROOT / "content/lessons/store-13.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + (c.get("run") or "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/store/l13/RecordStore.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l13/RecordStoreTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "task": "cd labs",
}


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


DN, DR, ND, LL, PL, VD = "dn", "dr", "nd", "ll", "pl", "vd"
ALL = ["log", "nodes", "rels", "leo", "desk", "nina"]
START = {"nodes": {"hot": [], "open": None}, "rels": {"hot": [], "open": None}, "desk": {"books": 4},
         "log": {"rows": 3, "fresh": False}}
HIDE = {PL: "hide", VD: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_COMMIT = seq(["Nina", "Leo", "Notebook", "Desk"], [
    {"from": "Nina", "to": "Leo", "label": "CREATE, then commit"},
    {"from": "Leo", "to": "Notebook", "label": "append the changes"},
    {"from": "Leo", "to": "Notebook", "label": "fsync"},
    {"from": "Leo", "to": "Desk", "label": "change the pages"},
    {"from": "Leo", "to": "Nina", "label": "committed", "kind": "reply"},
    {"from": "Leo", "to": "Desk", "label": "checkpoint, later"},
], label="A commit: append to the log, fsync, change the pages in the page cache, reply; a checkpoint writes the files later")

SEQ_CLUSTER = seq(["Driver", "Writer", "Primary", "Secondary"], [
    {"from": "Driver", "to": "Writer", "label": "write"},
    {"from": "Writer", "to": "Primary", "label": "log entry"},
    {"from": "Primary", "to": "Writer", "label": "confirm", "kind": "reply"},
    {"from": "Writer", "to": "Driver", "label": "committed, bookmark", "kind": "reply"},
    {"from": "Secondary", "to": "Writer", "label": "pull the log"},
    {"from": "Driver", "to": "Secondary", "label": "read, with bookmark"},
], label="A cluster write: the writer commits when 2 of 3 primaries have it; a secondary pulls the log later")

STORY = {
    "slug": "store-13", "lesson": "store-13", "section": 0,
    "title": "Lockers with notes: how Neo4j stores, caches and copies a graph",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: fixed-size records, a hop is arithmetic
        {"part": 0, "title": "A card payment waits for one walk",
         "chips": ["The fraud graph in Neo4j", "13 accounts, 9 devices, 6 phones", "A slow walk holds up payments"],
         "show": ALL, "set": START, "links": HIDE,
         "beats": [
             {"say": "A card payment waits at your payments company. First, Nina must check account A-3101 for fraud.",
              "voice": "A card payment waits at your payments company. First, Nina must check account A three one zero one for fraud.",
              "mark": ["nina"], "notes": [["top", "a payment waits", "danger"]]},
             {"say": "The fraud graph has 13 accounts, 9 devices, 6 phones and 37 relationships. It lives in a wall of station lockers.",
              "voice": "The fraud graph has thirteen accounts, nine devices, six phones and thirty-seven relationships. It lives in a wall of station lockers.",
              "mark": ["nodes", "rels"], "notes": [["top", "37 relationships", "plain"]]},
             {"say": "Leo keeps the station. In the code, the station is a Neo4j server, and the lockers are its store files.",
              "voice": "Leo keeps the station. In the code, the station is a Neo four J server, and the lockers are its store files.",
              "mark": ["leo"], "notes": [["left", "Leo: the Neo4j server", "sand"]]},
             {"say": "Each walk of Nina is a query. A slow walk holds up each card payment that waits for it.",
              "mark": ["nina"], "move": [[ND, "back", 0, "back"]]},
             {"say": "So how does Nina find the neighbours of one account?",
              "mark": ["desk"]},
         ]},
        {"part": 0, "title": "In a table, each hop costs a search",
         "chips": ["A link table with a B+tree index", "One page for each level", "The tree grows with the graph"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "RecordStore.kt, the table model", "lines": cut("sol",
             "val height: Int get() = max(1, ceil(",
             "  ln(max(rows, 2).toDouble())",
             "  / ln(fanout.toDouble())).toInt())",
             "fun relationshipsOf(node: Long): ...",
             "  pageReads += 2L * height")},
         "beats": [
             {"say": "First, picture the graph in tables. A link table has one row for each relationship, with the ids of its two ends.",
              "mark": ["rels"], "notes": [["top", "a link table", "plain"]]},
             {"say": "For the links of A-3101, the database searches a B+tree index.",
              "voice": "For the links of A three one zero one, the database searches a B plus tree index.",
              "mark": ["rels"], "line": [3]},
             {"say": "Each level of the tree costs one page read. The lab model counts two lookups, one in each index.",
              "mark": ["rels"], "line": [4]},
             {"say": "The tree gets a level as the table grows. So in a table, each hop costs a search, and the search grows with the whole graph.",
              "mark": ["rels"], "line": [0, 1, 2], "notes": [["top", "a search for each hop", "danger"]]},
         ]},
        {"part": 0, "title": "Locker N starts at byte N times its width",
         "chips": ["`locate(id, recordSize)`", "Node 2 at byte 30, relationship 28 at 952", "The page end is padding"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "RecordStore.kt", "lines": cut("sol",
             "const val NODE_RECORD_SIZE = 15",
             "const val REL_RECORD_SIZE = 34",
             "fun locate(id: Long, recordSize: Int): ...",
             "  val perPage = PAGE_SIZE / recordSize",
             "  val page = id / perPage",
             "  val offset = ((id % perPage) * recordSize)",
             "  ...page * PAGE_SIZE + offset)")},
         "beats": [
             {"say": "Neo4j does not search. Each locker in one wall has the same width, and each locker has a number from 0.",
              "voice": "Neo four J does not search. Each locker in one wall has the same width, and each locker has a number from zero.",
              "mark": ["nodes"]},
             {"say": "In the code, a locker is a record, and its number is the id. A node record has 15 bytes, and a relationship record has 34.",
              "voice": "In the code, a locker is a record, and its number is the id. A node record has fifteen bytes, and a relationship record has thirty-four.",
              "mark": ["nodes", "rels"], "line": [0, 1], "notes": [["top", "a locker: one record", "sand"]]},
             {"say": "A-3101 is node 2, so it starts at byte 30. Relationship 28 starts at byte 952.",
              "voice": "A three one zero one is node two, so it starts at byte thirty. Relationship twenty-eight starts at byte nine hundred fifty-two.",
              "mark": ["nodes"], "set": {"nodes": {"hot": [2]}}, "line": [2, 6], "notes": [["left", "node 2: byte 30", "sand"]]},
             {"say": "The file moves in pages of 8,192 bytes. A record never crosses a page, so a page holds 546 nodes or 240 relationships.",
              "voice": "The file moves in pages of eight thousand one hundred ninety-two bytes. A record never crosses a page, so a page holds five hundred forty-six nodes or two hundred forty relationships.",
              "mark": ["rels"], "set": {"nodes": {"hot": [2]}}, "line": [3, 4, 5]},
             {"say": "So a hop costs one multiplication and one read. No map sits between two neighbours.",
              "mark": ["desk"], "set": {"nodes": {"hot": [2]}}, "notes": [["top", "one multiplication, one read", "mint"]]},
         ]},
        {"part": 0, "title": "Locker 2 says open 28, then 26, 5, 4",
         "chips": ["`MATCH (a:Account {id: 'A-3101'})-[r]-(x)`", "Five reads for four relationships", "Each read can miss memory"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "cypher-shell, on the test Mac", "lines": cut("box1",
             "MATCH (a:Account {id: 'A-3101'})-[r]-(x)",
             "RETURN id(a) AS node, id(r) AS rel, ...",
             "| node | rel | type             | other    |",
             "| 2    | 28  | \"TRANSFERRED_TO\" | \"A-3104\" |",
             "| 2    | 26  | \"TRANSFERRED_TO\" | \"A-3103\" |",
             "| 2    | 5   | \"USES\"           | \"P-0177\" |",
             "| 2    | 4   | \"USES\"           | \"D-77\"   |")},
         "beats": [
             {"say": "Nina opens locker 2, and its note says open 28. In the code, the note is a pointer, the id of another record.",
              "voice": "Nina opens locker two, and its note says open twenty-eight. In the code, the note is a pointer, the id of another record.",
              "mark": ["nodes"], "set": {"nodes": {"hot": [2], "open": 2, "note": "28"}}, "move": [[DN, "back", 0, "back"]],
              "line": [0, 1], "notes": [["left", "the note: a pointer", "sand"]]},
             {"say": "Locker 28 is the newest relationship of A-3101: a transfer to A-3104. Its note says open 26.",
              "voice": "Locker twenty-eight is the newest relationship of A three one zero one: a transfer to A three one zero four. Its note says open twenty-six.",
              "mark": ["rels"], "set": {"nodes": {"hot": [2]}, "rels": {"hot": [3], "open": 3, "note": "26"}},
              "move": [[DR, "back", 0, "back"]], "line": [3]},
             {"say": "Then 26, a transfer to A-3103. Then 5 and 4: a phone and a device that A-3101 uses.",
              "voice": "Then twenty-six, a transfer to A three one zero three. Then five and four: a phone and a device that A three one zero one uses.",
              "mark": ["rels"], "set": {"nodes": {"hot": [2]}, "rels": {"hot": [0, 1, 2, 3]}},
              "move": [[DR, "back", 0, "back"], [DR, "back", 700, "back"], [DR, "back", 1400, "back"]], "line": [4, 5, 6]},
             {"say": "On the test Mac, the walk read node 2, then relationships 28, 26, 5 and 4. That is five reads for four relationships.",
              "voice": "On the test Mac, the walk read node two, then relationships twenty-eight, twenty-six, five and four. That is five reads for four relationships.",
              "mark": ["rels"], "set": {"nodes": {"hot": [2]}, "rels": {"hot": [0, 1, 2, 3]}},
              "notes": [["right", "five reads, no search", "mint"]]},
         ]},
        {"part": 0, "title": "Each relationship sits in two chains",
         "chips": ["`od -A d -t x1` on the store files", "`00 00 00 1c` is 28", "A new link changes two chains"],
         "show": ALL, "set": dict(START, nodes={"hot": [2], "open": None}), "links": HIDE,
         "code": {"title": "od, on the test Mac", "lines": cut("box1",
             "od -A d -t x1 -j 30 -N 15 ...",
             "0000030 01 00 00 00 1c 00 00 00 0a ...",
             "od -A d -t x1 -j 884 -N 34 ...",
             "0000884 01 00 00 00 02 00 00 00 04 ...",
             "0000900 1c 00 00 00 05 00 00 00 1b ...")},
         "beats": [
             {"say": "Leo stops the server, and the program od prints the real bytes of the lockers.",
              "voice": "Leo stops the server, and the program O D prints the real bytes of the lockers.",
              "mark": ["leo"], "line": [0, 2]},
             {"say": "Each number has 4 bytes, the biggest byte first. So `00 00 00 1c` is 28.",
              "voice": "Each number has four bytes, the biggest byte first. So zero zero zero one C is twenty-eight.",
              "mark": ["nodes"], "line": [1]},
             {"say": "Node 2 says: in use, first relationship 28, first property record 10.",
              "voice": "Node two says: in use, first relationship twenty-eight, first property record ten.",
              "mark": ["nodes"], "set": {"nodes": {"hot": [2], "open": 2, "note": "28"}}, "line": [1],
              "notes": [["left", "node 2: open 28", "sand"]]},
             {"say": "Relationship 26 joins node 2 and node 4. For node 2, it holds two pointers: previous 28 and next 5.",
              "voice": "Relationship twenty-six joins node two and node four. For node two, it holds two pointers: previous twenty-eight and next five.",
              "mark": ["rels"], "set": {"rels": {"hot": [2], "open": 2, "note": "5"}}, "line": [3, 4],
              "notes": [["right", "previous 28, next 5", "plain"]]},
             {"say": "So each relationship is in two chains, one for each end. The head of a chain keeps the degree, so a count needs two reads.",
              "mark": ["rels"], "set": {"rels": {"hot": [3]}}, "notes": [["top", "degree: two reads", "mint"]]},
         ]},
        {"part": 0, "title": "A bigger wall, and still the same five reads",
         "chips": ["100,000 more transfers in the lab test", "Same record reads; the tree: 3 levels", "A table search grows to 3 levels"],
         "show": ALL, "set": dict(START, nodes={"hot": [2], "open": None}, rels={"hot": [0, 1, 2, 3], "open": None}),
         "links": HIDE,
         "code": {"title": "RecordStoreTest.kt", "lines": cut("test",
             "repeat(100_000) {",
             "  store.createRelationship(a, b, ...",
             "  join.addRelationship(a, b, TRANSFERRED_TO)",
             "}",
             "assertThat(bigReads).isEqualTo(smallReads)",
             "assertThat(join.height).isEqualTo(3)",
             "assertThat(bigPages)",
             "  .isEqualTo(smallPages * 3)")},
         "beats": [
             {"say": "Now the wall grows. The lab test adds 100,000 transfers between other accounts.",
              "voice": "Now the wall grows. The lab test adds one hundred thousand transfers between other accounts.",
              "mark": ["rels"], "line": [0, 1, 2, 3]},
             {"say": "Make a guess: how many reads does the walk of A-3101 need now?",
              "voice": "Make a guess: how many reads does the walk of A three one zero one need now?",
              "mark": ["nina"]},
             {"say": "The walk reads the same records as before. A walk to locker 30,000 is as fast to compute as a walk to locker 3.",
              "voice": "The walk reads the same records as before. A walk to locker thirty thousand is as fast to compute as a walk to locker three.",
              "mark": ["rels"], "line": [4], "notes": [["right", "the same reads", "mint"]]},
             {"say": "The table model now searches three levels in place of one, for each lookup.",
              "mark": ["rels"], "line": [5, 6, 7], "notes": [["top", "the tree: 3 levels", "danger"]]},
             {"say": "Neo4j still uses an index one time: to find node 2 from A-3101. But how fast is one read?",
              "voice": "Neo four J still uses an index one time: it finds node two from A three one zero one. But how fast is one read?",
              "mark": ["nodes"]},
         ]},
        # ================= part 2: the page cache and the heap
        {"part": 1, "title": "A read from the SSD is 100 times slower",
         "chips": ["`server.memory.pagecache.size`", "0.56 microseconds, or 91 from the SSD", "A miss reads the disk"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "cypher-shell, the lab memory", "lines": cut("box2",
             "\"server.memory.heap.initial_size\", ...",
             "\"server.memory.heap.max_size\", ...",
             "\"server.memory.pagecache.size\", ...",
             "\"128.00MiB\"")},
         "beats": [
             {"say": "Nina reads at a desk with a fixed number of places. Each place holds one page of the lockers.",
              "mark": ["desk"], "move": [[ND, "back", 0, "back"]]},
             {"say": "On the test Mac, a copy of one 8 KB page from memory took about 0.56 microseconds.",
              "voice": "On the test Mac, a copy of one eight kilobyte page from memory took about zero point five six microseconds.",
              "mark": ["desk"], "notes": [["left", "memory: 0.56 microseconds", "mint"]]},
             {"say": "A read of the same page from the SSD took about 91 microseconds. So a walk that misses memory is more than 100 times slower.",
              "voice": "A read of the same page from the S S D took about ninety-one microseconds. So a walk that misses memory is more than one hundred times slower.",
              "mark": ["rels"], "move": [[DR, "back", 0, "back"]], "notes": [["right", "the SSD: 91 microseconds", "danger"]]},
             {"say": "In the code, the desk is the page cache, the buffer pool of Neo4j. It has slots of 8 KB, and one setting gives its size.",
              "voice": "In the code, the desk is the page cache, the buffer pool of Neo four J. It has slots of eight kilobytes, and one setting gives its size.",
              "mark": ["desk"], "line": [2, 3], "notes": [["top", "the desk: the page cache", "sand"]]},
             {"say": "A read from the desk is a hit. A miss reads the page from its file, and it can push out a page that nobody used recently.",
              "mark": ["desk"], "set": {"desk": {"hot": 1}}},
         ]},
        {"part": 1, "title": "The heap holds plans and open transactions",
         "chips": ["Page cache: the files times 1.2", "Heap: 31 GB or less, one fixed size", "2,000 relationships wait in the heap"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "cypher-shell, the lab memory", "lines": cut("box2",
             "\"server.memory.heap.initial_size\", ...",
             "\"384.00MiB\"",
             "\"server.memory.heap.max_size\", ...",
             "\"384.00MiB\"")},
         "beats": [
             {"say": "Leo also has a second memory: the Java heap. It holds the query plans, the rows of each query, and each open transaction.",
              "mark": ["leo"], "notes": [["left", "the heap: Java objects", "plain"]]},
             {"say": "A create of 2,000 relationships keeps all 2,000 in the heap until the commit.",
              "voice": "A create of two thousand relationships keeps all two thousand in the heap until the commit.",
              "mark": ["leo"]},
             {"say": "The manual gives the first rule. The page cache gets the data and indexes times 1.2: 35 GB get 42 GB.",
              "voice": "The manual gives the first rule. The page cache gets the data and indexes times one point two: thirty-five gigabytes get forty-two.",
              "mark": ["desk"], "notes": [["top", "files times 1.2", "mint"]]},
             {"say": "Second, the heap gets one value for the start and the maximum. Stay at 31 GB or less: Java turned off compressed pointers at 32.",
              "voice": "Second, the heap gets one value for the start and the maximum. Stay at thirty-one gigabytes or less: Java turned off compressed pointers at thirty-two.",
              "mark": ["leo"], "line": [0, 1, 2, 3], "notes": [["left", "heap: 31 GB at most", "plain"]]},
             {"say": "Third, the operating system gets 1 GB as a start, on a server that runs only Neo4j.",
              "voice": "Third, the operating system gets one gigabyte as a start, on a server that runs only Neo four J.",
              "mark": ["leo"]},
         ]},
        {"part": 1, "title": "The tool split 64 GB, but saw 2 MB",
         "chips": ["`neo4j-admin server memory-recommendation`", "64 GB: 24 GB heap, 28 GB page cache", "Default memory after a test"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "neo4j-admin, on the test Mac", "lines": cut("box2",
             "...memory-recommendation --memory=64g ...",
             "server.memory.heap.initial_size=24g",
             "server.memory.heap.max_size=24g",
             "server.memory.pagecache.size=28g",
             "# Total size of data and native...",
             "...in all databases: 2m")},
         "beats": [
             {"say": "Make a guess: for a server of 64 GB, which part gets more, the heap or the page cache?",
              "voice": "Make a guess: for a server of sixty-four gigabytes, which part gets more, the heap or the page cache?",
              "mark": ["desk"], "line": [0]},
             {"say": "The tool gave a 24 GB heap and a 28 GB page cache: only 4 GB more for the desk.",
              "voice": "The tool gave a twenty-four gigabyte heap and a twenty-eight gigabyte page cache: only four more for the desk.",
              "mark": ["desk"], "line": [1, 2, 3], "notes": [["top", "heap 24, cache 28", "plain"]]},
             {"say": "It also measured the files of the lab: 2 MB. The lab graph fits on any desk, so each walk looks fast.",
              "voice": "It also measured the files of the lab: two megabytes. The lab graph fits on any desk, so each walk looks fast.",
              "mark": ["desk"], "line": [4, 5], "notes": [["left", "the lab graph: 2 MB", "plain"]]},
             {"say": "That is the usual mistake: the team keeps the default memory after the test. Then the real graph arrives.",
              "mark": ["nina"], "set": {"desk": {"books": 1}}, "notes": [["top", "default memory: a trap", "danger"]]},
             {"say": "The desk holds a small part of it, and each walk reads the disk. So size the page cache from the files, before the load.",
              "mark": ["rels"], "set": {"desk": {"books": 1}}, "move": [[DR, "back", 0, "back"], [DN, "back", 400, "back"]],
              "notes": [["top", "size it from the files", "mint"]]},
         ]},
        # ================= part 3: commits go to the log, the files catch up
        {"part": 2, "title": "After the load, the relationship file is empty",
         "chips": ["`neostore.relationshipstore.db`", "0 bytes; a log of 15,715 bytes", "A write to each file scatters"],
         "show": ALL, "set": START, "links": HIDE,
         "beats": [
             {"say": "Now a change. Make a guess: right after the fraud graph loads, how long is the relationship file?",
              "mark": ["rels"]},
             {"say": "It is 0 bytes long. All 37 relationships were on the desk, and in a log file of 15,715 bytes.",
              "voice": "It is zero bytes long. All thirty-seven relationships were on the desk, and in a log file of fifteen thousand seven hundred fifteen bytes.",
              "mark": ["log"], "notes": [["right", "the file: 0 bytes", "plain"], ["left", "the log: 15,715 bytes", "plain"]]},
             {"say": "Why? One commit can change pages in four or five files: nodes, relationships, properties and an index.",
              "mark": ["nodes", "rels"]},
             {"say": "A write to each file at each commit scatters writes over the disk.",
              "mark": ["nodes", "rels"], "notes": [["top", "scattered writes", "danger"]]},
             {"say": "A crash in the middle can also leave a relationship in one chain and not in the other.",
              "mark": ["rels"], "notes": [["top", "a chain half done", "danger"]]},
         ]},
        {"part": 2, "title": "A commit waits only for Leo's notebook",
         "chips": ["Append, fsync, then change the pages", "A checkpoint writes the files later", "A crash before the checkpoint"],
         "flat": {"svg": SEQ_COMMIT},
         "beats": [
             {"say": "So Leo keeps a notebook. Here is one commit, from top to bottom: Nina sends a create and a commit.",
              "n": 1, "hi": ["m0"]},
             {"say": "Leo appends the changes to the end of his notebook. In the code, the notebook is the transaction log.",
              "n": 2, "hi": ["m1"]},
             {"say": "He forces the log to disk with F sync. The commit is durable when the log is on disk.",
              "n": 3, "hi": ["m2"]},
             {"say": "Then he changes the pages on the desk, and he tells Nina that the commit is done.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The lockers get the change later, at a checkpoint. It writes each changed page, a dirty page, to its file.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 2, "title": "2,000 transfers grew the log, not the file",
         "chips": ["`UNWIND range(1, 2000)` in one transaction", "Log 15,715 to 270,910 bytes", "The files stay behind the log"],
         "show": ALL, "set": START, "links": HIDE,
         "code": {"title": "wc -c, on the test Mac", "lines": cut("box3",
             "UNWIND range(1, 2000) AS i ...",
             "Created 2000 relationships, ...",
             "  8192 databases/neo4j/neostore...",
             "  1100 transactions/neo4j/checkpoint.0",
             "270910 transactions/neo4j/neostore...")},
         "beats": [
             {"say": "Nina adds 2,000 transfers in one transaction. Make a guess: which file grows?",
              "voice": "Nina adds two thousand transfers in one transaction. Make a guess: which file grows?",
              "mark": ["nina"], "line": [0, 1], "move": [[ND, "back", 0]]},
             {"say": "The log grew from 15,715 to 270,910 bytes.",
              "voice": "The log grew from fifteen thousand seven hundred fifteen to two hundred seventy thousand nine hundred ten bytes.",
              "mark": ["log"], "set": {"log": {"rows": 11, "fresh": True}}, "move": [[LL, "write", 0], [LL, "write", 500]],
              "line": [4], "notes": [["left", "log: 270,910 bytes", "plain"]]},
             {"say": "The relationship file stayed at 8,192 bytes. The new transfers are only on the desk and in the notebook.",
              "voice": "The relationship file stayed at eight thousand one hundred ninety-two bytes. The new transfers are only on the desk and in the notebook.",
              "mark": ["rels"], "set": {"log": {"rows": 11, "fresh": False}}, "line": [2], "notes": [["right", "file: still 8,192", "plain"]]},
             {"say": "The default checkpoint runs each 15 minutes or each 100,000 transactions. A clean stop also writes one.",
              "voice": "The default checkpoint runs each fifteen minutes or each one hundred thousand transactions. A clean stop also writes one.",
              "mark": ["leo"], "set": {"log": {"rows": 11, "fresh": False}}, "line": [3], "notes": [["top", "checkpoint: each 15 minutes", "plain"]]},
             {"say": "But what if the server dies before the checkpoint?",
              "mark": ["leo"], "set": {"log": {"rows": 11, "fresh": False}}},
         ]},
        {"part": 2, "title": "After a kill, Leo replays his notebook",
         "chips": ["`neo4j-admin database info`", "Recovery: 1 transaction, 130 to 161 ms", "The server waits for the replay"],
         "show": ALL, "set": dict(START, log={"rows": 11, "fresh": False}), "links": HIDE,
         "code": {"title": "Output of the box", "lines": cut("box3",
             "Last committed transaction id:18",
             "Store needs recovery:         true",
             "transfers",
             "2001",
             "Recovery in 'full' mode completed...",
             "...1 transactions applied, ...")},
         "beats": [
             {"say": "The box kills the server at once, so no checkpoint runs.",
              "mark": ["leo"], "dim": ["leo"], "notes": [["top", "a kill, no checkpoint", "danger"]]},
             {"say": "The tool database info says that the store needs recovery. The files end at transaction 18.",
              "voice": "The tool database info says that the store needs recovery. The files end at transaction eighteen.",
              "mark": ["rels"], "dim": ["leo"], "line": [0, 1]},
             {"say": "At the start, Leo reads his notebook and applies 1 transaction. On the test Mac, that took 130 to 161 milliseconds, in three runs.",
              "voice": "At the start, Leo reads his notebook and applies one transaction. On the test Mac, that took one hundred thirty to one hundred sixty-one milliseconds, in three runs.",
              "mark": ["log"], "line": [4, 5], "move": [[LL, "write", 0, "back"]], "notes": [["left", "replay: 130 to 161 ms", "mint"]]},
             {"say": "The count of transfers is 2,001: the 2,000 new ones and the one of the graph. Recovery lost nothing.",
              "voice": "The count of transfers is two thousand one: the two thousand new ones and the one of the graph. Recovery lost nothing.",
              "mark": ["nina"], "line": [2, 3], "notes": [["top", "all 2,001 transfers", "mint"]]},
             {"say": "After the next clean stop, the file was 73,728 bytes. 2,037 relationships, at 240 for each page, fill 9 pages.",
              "voice": "After the next clean stop, the file was seventy-three thousand seven hundred twenty-eight bytes. Two thousand thirty-seven relationships, at two hundred forty for each page, fill nine pages.",
              "mark": ["rels"], "notes": [["right", "73,728 bytes: 9 pages", "plain"]]},
         ]},
        {"part": 2, "title": "An index tells Nina where the walk starts",
         "chips": ["Two lookup indexes and a range index", "`NodeUniqueIndexSeek`, then `Expand(All)`", "No constraint, no range index"],
         "show": ALL, "set": dict(START, log={"rows": 11, "fresh": False}), "links": HIDE,
         "code": {"title": "SHOW INDEXES, on the test Mac", "lines": cut("box3",
             "CREATE CONSTRAINT account_id IF NOT EXISTS",
             "name, type, entityType",
             "\"account_id\", \"RANGE\", \"NODE\"",
             "\"index_1b9dcc97\", \"LOOKUP\", \"RELATIONSHIP\"",
             "\"index_460996c0\", \"LOOKUP\", \"NODE\"")},
         "beats": [
             {"say": "Indexes answer one question: where does the walk start?",
              "mark": ["nina"]},
             {"say": "Each database starts with two lookup indexes, one for labels and one for relationship types.",
              "mark": ["nodes"], "line": [1, 3, 4]},
             {"say": "A uniqueness constraint on the account id adds a range index.",
              "mark": ["nodes"], "line": [0, 2], "notes": [["left", "a range index", "plain"]]},
             {"say": "In the plan, the start is a node unique index seek, and each hop is an expand. Nina finds locker 2 once, then she follows the notes.",
              "voice": "In the plan, the start is a node unique index seek, and each hop is an expand. Nina finds locker two once, then she follows the notes.",
              "mark": ["nodes"], "set": {"nodes": {"hot": [2], "open": 2, "note": "28"}}, "move": [[DN, "back", 0, "back"]],
              "notes": [["top", "an index for the start", "mint"]]},
             {"say": "So the notebook saves a crash. But what keeps the graph when the disk itself dies?",
              "mark": ["leo"]},
         ]},
        # ================= part 4: one server, a file, a folder, a tool
        {"part": 3, "title": "One server: a file, a folder and a tool",
         "chips": ["`conf/neo4j.conf`, `NEO4J_` variables", "Store, log and dumps in the data folder", "Most jobs need the database offline"],
         "show": ALL, "set": dict(START, log={"rows": 11, "fresh": False}), "links": HIDE,
         "code": {"title": "conf/neo4j.conf, in the container", "lines": cut("box4",
             "server.default_listen_address=0.0.0.0",
             "server.memory.pagecache.size=128m",
             "server.memory.heap.max_size=384m",
             "server.memory.heap.initial_size=384m",
             "dbms.security.auth_enabled=false")},
         "beats": [
             {"say": "Leo runs one server with one settings file, one data folder and the tool Neo4j admin.",
              "voice": "Leo runs one server with one settings file, one data folder and the tool Neo four J admin.",
              "mark": ["leo"], "notes": [["left", "one file, one folder", "plain"]]},
             {"say": "The settings file has one key and value on each line. In Docker, an environment variable sets each line.",
              "mark": ["leo"], "line": [0, 1, 2, 3, 4]},
             {"say": "Each variable that starts with Neo4j and an underscore becomes a setting. One underscore stands for a dot.",
              "voice": "Each variable that starts with Neo four J and an underscore becomes a setting. One underscore stands for a dot.",
              "mark": ["leo"], "line": [1]},
             {"say": "The data folder holds the store files, the transaction log with its checkpoint file, and the dumps.",
              "mark": ["log"], "notes": [["top", "store, log, dumps", "plain"]]},
             {"say": "The admin tool works on the files: an import, a dump and a load, an info and a check. Most of its jobs need the database offline.",
              "mark": ["leo"], "notes": [["top", "most jobs: offline", "danger"]]},
         ]},
        {"part": 3, "title": "Community Edition backs up only when closed",
         "chips": ["`neo4j-admin database dump` and `load`", "A dump of about 71 KB; 2,001 back", "The server is down; later changes are gone"],
         "show": ALL + ["box"], "set": dict(START, log={"rows": 11, "fresh": False}), "links": {VD: "hide"},
         "code": {"title": "Output of the box", "lines": cut("box4",
             "...'CREATE DATABASE' is not supported...",
             "...in community edition.",
             "70948 /data/dumps/neo4j.dump",
             "Deleted 2001 relationships",
             "transfers",
             "2001")},
         "beats": [
             {"say": "The free Community Edition runs one database for your data. A create database fails, and it has no online backup.",
              "mark": ["leo"], "line": [0, 1], "notes": [["top", "one database only", "plain"]]},
             {"say": "So Leo closes the station first. Then he dumps the wall into one box: 70,893 to 71,016 bytes.",
              "voice": "So Leo closes the station first. Then he dumps the wall into one box: seventy thousand eight hundred ninety-three to seventy-one thousand sixteen bytes.",
              "mark": ["box"], "move": [[PL, "write", 0, "back"], [PL, "write", 600, "back"]], "line": [2],
              "notes": [["top", "a dump: about 71 KB", "plain"]]},
             {"say": "Later, somebody deletes the 2,001 transfers by mistake. Make a guess: how many come back after a load?",
              "voice": "Later, somebody deletes the two thousand one transfers by mistake. Make a guess: how many come back after a load?",
              "mark": ["rels"], "line": [3], "notes": [["top", "a delete by mistake", "danger"]]},
             {"say": "Leo closes again and loads the box. All 2,001 transfers come back, and each change after the dump is gone too.",
              "voice": "Leo closes again and loads the box. All two thousand one transfers come back, and each change after the dump is gone too.",
              "mark": ["box"], "move": [[PL, "write", 0]], "line": [4, 5], "notes": [["top", "all 2,001 back", "mint"]]},
             {"say": "Only Enterprise Edition backs up a server that runs. Can the payments go on when one station fails?",
              "mark": ["leo"]},
         ]},
        # ================= part 5: primaries vote, secondaries read
        {"part": 4, "title": "Two of three keepers decide each write",
         "chips": ["Raft between primaries", "3 primaries survive 1 failure", "A secondary can be behind"],
         "flat": {"svg": SEQ_CLUSTER},
         "beats": [
             {"say": "Leo gets two more stations with copies, and three keepers. In the code, a keeper is a primary, and this is a cluster.",
              "n": 0},
             {"say": "One primary is the writer. Your driver sends it a write, and the writer sends each log entry to the other primaries.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The writer completes the commit only when enough of them confirm it. With 3 primaries, that is 2 of 3.",
              "voice": "The writer completes the commit only when enough of them confirm it. With three primaries, that is two of three.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "To survive F failed primaries, a database needs 2F plus 1. Three survive one failure, and five survive two.",
              "voice": "To survive F failed primaries, a database needs two F plus one. Three survive one failure, and five survive two.",
              "n": 4, "hi": ["p:Primary"]},
             {"say": "A secondary never votes. It pulls the log later, so a read with a bookmark goes only to a server that has the commit.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 4, "title": "The driver asks who writes, and you choose",
         "chips": ["A `neo4j://` address and a routing table", "TTL 300 s, one address in three roles", "A cluster is Enterprise only"],
         "show": ALL + ["vote"], "set": dict(START, log={"rows": 11, "fresh": False}), "links": {PL: "hide"},
         "code": {"title": "cypher-shell, on the test Mac", "lines": cut("box5",
             "...getRoutingTable({}, 'neo4j');",
             "ttl, servers",
             "300, [{addresses: [\"localhost:7687\"], ...",
             "role: \"WRITE\"}, ...",
             "role: \"READ\"}, ...",
             "role: \"ROUTE\"}]",
             "...'SHOW SERVERS' is not supported...")},
         "beats": [
             {"say": "Your program does not know which keeper writes. With a neo4j address, the driver gets a routing table from the server.",
              "voice": "Your program does not know which keeper writes. With a Neo four J address, the driver gets a routing table from the server.",
              "mark": ["vote"], "move": [[VD, "msg", 0, "back"], [VD, "back", 900]], "line": [0, 1]},
             {"say": "On the test Mac, the table had a time to live of 300 seconds. One address had all three roles: write, read and route.",
              "voice": "On the test Mac, the table had a time to live of three hundred seconds. One address had all three roles: write, read and route.",
              "mark": ["vote"], "line": [2, 3, 4, 5], "notes": [["right", "one server, three roles", "plain"]]},
             {"say": "With a bolt address, the driver uses one machine and does not route. A cluster is in Enterprise Edition only.",
              "mark": ["vote"], "line": [6], "notes": [["top", "a cluster: Enterprise only", "danger"]]},
             {"say": "So choose by the cost of downtime. A copy of the graph that you can rebuild from the payment records can live on one server.",
              "mark": ["leo"]},
             {"say": "If card payments wait for risk flags from the graph, run three primaries.",
              "mark": ["vote"], "notes": [["top", "payments wait: 3 primaries", "mint"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK and Gradle; Docker for the boxes", "1 of 8 tests passes, then 8", "Docker must run for the boxes"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box1 box5",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.store.l13.*'",
             "On the test Mac, 1 of 8 passed: the test of locate",
             "labs/nosql/src/main/kotlin/sfz/store/l13/RecordStore.kt",
             "All 8 tests in RecordStoreTest pass.",
             "docker compose -f env/neo4j.yml up -d --wait",
             "docker compose -f env/neo4j.yml exec neo4j cypher-shell ...",
             "  -f /sfz/nosql-11-fraud.cypher",
             "od -A d -t x1 -j 30 -N 15 neostore.nodestore.db",
             "0000030 01 00 00 00 1c 00 00 00 0a 00 00 00 00 10 00",
             "docker compose -f env/neo4j.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle. They need no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, 1 of 8 tests passed at first: the test of `locate`, which is given.",
              "voice": "On the test Mac, one of eight tests passed at first: the test of locate, which is given.",
              "line": [2]},
             {"say": "In `RecordStore.kt`, write the size of a store file. Then write the new relationship at the head of both chains, and the walk.",
              "voice": "In record store dot K T, write the size of a store file. Then write the new relationship at the head of both chains, and the walk.",
              "line": [3]},
             {"say": "Run the tests again until all 8 pass. One test compares your records with the bytes that od printed.",
              "voice": "Run the tests again until all eight pass. One test compares your records with the bytes that O D printed.",
              "line": [4]},
             {"say": "For the boxes, start Neo4j with Docker, load the fraud graph, and read the bytes. At the end, stop it and delete its data.",
              "voice": "For the boxes, start Neo four J with Docker, load the fraud graph, and read the bytes. At the end, stop it and delete its data.",
              "line": [5, 6, 7, 8, 9, 10]},
         ]},
        {"part": 4, "title": "Next morning, the whole walk comes from the desk",
         "chips": ["A page cache sized from the files", "Five reads, all hits", "A test graph fits any cache"],
         "show": ALL, "set": dict(START, log={"rows": 11, "fresh": False}), "links": HIDE,
         "code": {"title": "neo4j-admin, on your server", "lines": cut("box2",
             "...neo4j-admin server memory-recommendation",
             "# Total size of data and native...",
             "server.memory.pagecache.size=...")},
         "beats": [
             {"say": "The next morning, a card payment waits again. Nina walks A-3101: locker 2, then 28, 26, 5 and 4.",
              "voice": "The next morning, a card payment waits again. Nina walks A three one zero one: locker two, then twenty-eight, twenty-six, five and four.",
              "mark": ["rels"], "set": {"nodes": {"hot": [2], "open": None}, "rels": {"hot": [0, 1, 2, 3], "open": None}},
              "move": [[ND, "back", 0, "back"]]},
             {"say": "Each page is on the desk, so each read is a hit. Leo's notebook keeps each change, and the payment goes through.",
              "mark": ["desk"], "set": {"nodes": {"hot": [2]}, "rels": {"hot": [0, 1, 2, 3]}, "desk": {"books": 4}},
              "notes": [["top", "the payment goes through", "mint"]]},
             {"say": "In your code, look for the size of the page cache. On the real server, run the memory recommendation of Neo4j admin.",
              "voice": "In your code, look for the size of the page cache. On the real server, run the memory recommendation of Neo four J admin.",
              "mark": ["desk"], "line": [0]},
             {"say": "Compare its last line, the size of the data and indexes, with the page cache size. Then put the log on a fast disk.",
              "mark": ["log"], "line": [1, 2], "notes": [["top", "is your desk big enough?", "sand"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "strings", "setting", "settings", "something", "during", "operating", "routing"}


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
            for w in re.findall(r"\b[\w-]+ing\b", t):
                if w.lower() not in OK_ING:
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
    out = ROOT / "content/story/store-13.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
