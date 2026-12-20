#!/usr/bin/env python3
"""The story video of store-04, "B+trees": writes content/story/store-04.json (rules: brief/STORY.md). It continues
the stage of the lesson (brief/gen/store04_stage.py): the same supermarket, the same door board, aisle sign and four
shelves in order, Ivy and Leo, and it plays alone.

The plan:
- The place: your supermarket. Each line of a shopping list is one question: where is this payment? In the code, the shop is the table payments: 1,000,000 rows in 6,400 pages of 8 KB, a heap in no order.
- The people: Ivy, a customer with a list (the query), and Leo, who works the shelves (the database).
- The stake: with no board at the door, Leo walks past each shelf for each question: 22 to 24 ms a lookup, about 48 seconds of reading for each second at 2,000 lookups a second.
- Steps 1 to 4 (part 1): the scene and the guess; the Seq Scan reads 6,400 pages; three plain fixes fail (a hash map by heart, a sorted list with 12 reads and inserts that move half, a tree of single keys with 20 levels); the turn: a board, a sign, a shelf, each a full page, 4 page reads, 0.036 ms, then 0.005 ms from the buffer pool.
- Steps 5 to 8 (part 2): shelves are leaves (keys, ctids, a right link) and signs are internal nodes (separators, children), from Leaf and Internal of the lab; pageinspect: 407 entries fit, the build put 367 (fillfactor 90); bt_metap and the page counts: root 290, level 2, 10 signs of 274, 2,733 shelves of 367; the high key 367 and the right link of Lehman and Yao.
- Steps 9 to 12 (part 3): a full shelf splits (splitLeaf: the upper half moves right, the first key is copied up); a full sign pushes its middle key up and a new board goes on top (height++); the real run: key 408 split 407 keys into 367 and 42, a new root on page 3; the kind of key: uuidv7 767 leaf pages at 90%, random UUIDs 993 to 1,055 at 65% to 70%; a split writes three pages.
- Steps 13 to 15 (part 4): all the pasta is one walk along the shelves (13 pages: 6 index, 7 table); an index on (region, batch_id): both columns 4 pages, batch alone a skip scan of 22 pages with 6 searches; no index 5,440 pages; the rule: exact matches first, the range column last; (merchant_id, created_at); InnoDB walks down two trees.
- Steps 16 to 19 (part 5): the lights go out in the middle of a split (half a split); PostgreSQL has its log, LMDB never overwrites a page; copy the shelf, the sign and the board, share the rest, one meta page write; a sequence diagram: readers keep the old root until the swap; the cost: one copy for each level, one writer at a time.
- Step 20: how to do it on your computer (Docker, psql, the lab: 10 tests fail, then all 10 pass).
- Step 21: the return.
- The first fix that fails: Leo learns each place by heart (a hash map: all keys in memory, no order), a sorted list at the door (12 reads, an insert moves half the list), a tree with one key on each sign (20 levels).
- The turn: each sign is a full page with hundreds of keys, so three levels cover a million payments, and a full shelf splits while the tree grows only at the top.
- The real thing: the EXPLAIN plans and the pageinspect output of the try boxes, Leaf, Internal, splitLeaf, splitInternal, put and range of the lab, the steps of LMDB from the lesson text, in code panels and one large code step.
- The cost or the limit: random keys leave shelves 65% to 70% full; a split writes three pages; a two-column index helps only with the exact-match column first; copy-on-write writes a page for each level and allows one writer.
- The return: the next morning Ivy's question takes 4 pages. In your code, look at the column order of each index, and read the Buffers line of EXPLAIN ANALYZE.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store04_stage import STAGE, IB, BS, SC, AB, BC, CD   # noqa: E402
from flat import seq                                      # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "w-store-01"   # the raw measured output of the lesson
LESSON = json.loads((ROOT / "content/lessons/store-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "kt": (LAB / "solution/kotlin/sfz/store/l04/BPlusTree.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l04/BPlusTreeTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
}
for name, f in (("stub", "stub04.out"), ("xml", "res04/TEST-sfz.store.l04.BPlusTreeTest.xml")):
    if (RUN / f).exists():
        SRC[name] = (RUN / f).read_text()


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


BASE = ["ivy", "board", "sign", "sa", "sb", "sc", "leo"]
BARE = ["ivy", "sa", "sb", "sc", "leo"]        # no board at the door yet
NEW_SIGN = {"sign": {"rows": ["shelf B", "shelf C", "shelf D"]}}
DOWN = [[IB, "req", 0], [BS, "req", 600], [SC, "req", 1200], [IB, "back", 1900, "back"]]
HIDE = {IB: "hide", BS: "hide", SC: "hide"}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the lights (a power cut in the middle of a split), and the copies of copy-on-write
things["lamp"] = {"kind": "FloorLamp", "at": [-9, -6], "phone": None, "name": "Lights", "opts": {"on": True}}
things["board2"] = {"kind": "NoteCard", "at": [-11, -5], "phone": None, "name": "New board", "tag": "over",
                    "opts": {"title": "door", "rows": ["aisle 1", "aisle 2", "aisle 3"], "mark": "ok", "color": "#8fc07a"}}
things["sign2"] = {"kind": "NoteCard", "at": [-5, 11], "phone": None, "name": "Sign copy", "tag": "over",
                   "opts": {"title": "aisle 2", "rows": ["shelf B", "shelf C", "shelf D"], "mark": "ok", "color": "#8fc07a"}}
things["sc2"] = {"kind": "ShopShelf", "at": [10, 6], "phone": None, "name": "C copy", "tag": "over",
                 "opts": {"sign": True}}

PARTIES = ["Ivy", "Meta page", "Free pages", "Leo"]
SEQ_COW = seq(PARTIES, [
    {"from": "Ivy", "to": "Meta page", "label": "which root?"},
    {"from": "Meta page", "to": "Ivy", "label": "the old root", "kind": "reply"},
    {"from": "Leo", "to": "Free pages", "label": "copy of shelf C"},
    {"from": "Leo", "to": "Free pages", "label": "copy of the sign"},
    {"from": "Leo", "to": "Free pages", "label": "the new root"},
    {"from": "Leo", "to": "Meta page", "label": "write meta N % 2"},
    {"from": "Ivy", "to": "Meta page", "label": "which root?"},
    {"from": "Meta page", "to": "Ivy", "label": "the new root", "kind": "reply"},
], label="Copy-on-write: the reader keeps the old root until one write of the meta page swaps in the new root")

STORY = {
    "slug": "store-04", "lesson": "store-04", "section": 0,
    "title": "A board, a sign, a shelf: how a B+tree finds one row",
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
        # ================= part 1: a short, wide tree finds one row
        {"part": 0, "title": "Ivy asks for one payment out of a million",
         "chips": ["`payments`: 1,000,000 rows", "6,400 pages of 8 KB, in no order", "No board at the door"],
         "show": BARE, "links": HIDE,
         "beats": [
             {"say": "Welcome to your supermarket. Ivy comes in with a list, and each line asks one question: where is this payment?",
              "mark": ["ivy"], "notes": [["top", "where is this payment?", "sand"]]},
             {"say": "Leo works the shelves. He knows that each payment is somewhere in the shop, but not where.",
              "mark": ["leo"]},
             {"say": "In the code, the shop is the table `payments`: 1,000,000 rows in 6,400 pages.",
              "voice": "In the code, the shop is the table payments: one million rows in six thousand four hundred pages.",
              "mark": ["sb"], "notes": [["top", "1,000,000 rows, 6,400 pages", "plain"]]},
             {"say": "The table is a heap: a new row goes where there is room, in no order. So Leo has one way to find payment 424242.",
              "voice": "The table is a heap: a new row goes where there is room, in no order. So Leo has one way to find payment four hundred twenty-four thousand two hundred forty-two.",
              "mark": ["leo"], "move": [[AB, "heavy", 0], [BC, "heavy", 700]]},
             {"say": "Make a guess: how many pages does he read for one payment?",
              "mark": ["leo"]},
         ]},
        {"part": 0, "title": "With no index, Leo reads all 6,400 pages",
         "chips": ["`Seq Scan` with a filter", "22 to 24 ms for one row", "2,000 lookups a second: 48 s"],
         "show": BARE, "links": HIDE,
         "code": {"title": "psql, payments with no index", "lines": cut("box1",
             "SELECT * FROM payments WHERE id = 424242;",
             "Seq Scan on payments ...",
             "  Filter: (id = 424242)",
             "  Rows Removed by Filter: 999999",
             "  Buffers: shared hit=2304 read=4096",
             "Execution Time: 22.482 ms")},
         "beats": [
             {"say": "Leo walks past each shelf and checks each product. That is a sequential scan: it reads each page and checks each row.",
              "mark": ["leo"], "line": [0, 1], "move": [[AB, "heavy", 0], [BC, "heavy", 700]],
              "notes": [["top", "a walk past each shelf", "danger"]]},
             {"say": "It threw away 999,999 rows to keep one. It read all 6,400 pages, and 4,096 of them came from the drive.",
              "voice": "It threw away nine hundred ninety-nine thousand nine hundred ninety-nine rows to keep one. It read all six thousand four hundred pages, and four thousand ninety-six of them came from the drive.",
              "mark": ["sc"], "line": [2, 3, 4]},
             {"say": "One lookup took 22 to 24 ms in four runs.",
              "voice": "One lookup took twenty-two to twenty-four milliseconds in four runs.",
              "mark": ["leo"], "line": [5], "notes": [["right", "22 to 24 ms each", "danger"]]},
             {"say": "At 2,000 lookups a second, that is about 48 seconds of work for each second. So Leo needs a way to skip shelves.",
              "voice": "At two thousand lookups a second, that is about forty-eight seconds of work for each second. So Leo needs a way to skip shelves.",
              "mark": ["leo"], "notes": [["top", "48 s work each second", "danger"]]},
         ]},
        {"part": 0, "title": "Three plain fixes fail on disk",
         "chips": ["A hash map, a sorted list, a binary tree", "12 reads, or 20 levels", "No order, or slow inserts"],
         "show": BARE, "links": HIDE,
         "beats": [
             {"say": "First fix: Leo learns the place of each payment by heart. In the code, that is a hash map in memory.",
              "mark": ["leo"], "notes": [["right", "fix 1: a hash map", "sand"]]},
             {"say": "It needs each key in memory, and it has no order. So it cannot find payments 1,000 to 1,999.",
              "voice": "It needs each key in memory, and it has no order. So it cannot find payments one thousand to one thousand nine hundred ninety-nine.",
              "mark": ["leo"], "notes": [["right", "no order, all in RAM", "danger"]]},
             {"say": "Second fix: a sorted list of all payments at the door. A binary search needs about 12 page reads, at different places.",
              "voice": "Second fix: a sorted list of all payments at the door. A binary search needs about twelve page reads, at different places.",
              "mark": ["board"], "add": ["board"], "notes": [["left", "fix 2: a sorted list", "sand"]]},
             {"say": "And one new payment in the middle moves each entry after it: half the list.",
              "mark": ["board"], "notes": [["left", "an insert moves half", "danger"]]},
             {"say": "Third fix: a tree with one key on each sign. A million keys need 20 levels, so 20 page reads, and each 8 KB page holds one key.",
              "voice": "Third fix: a tree with one key on each sign. A million keys need twenty levels, so twenty page reads, and each eight kilobyte page holds one key.",
              "mark": ["sign"], "add": ["sign"], "notes": [["top", "one key: 20 levels", "danger"]]},
         ]},
        {"part": 0, "title": "A board, a sign, a shelf: four reads",
         "chips": ["An index of type `btree`", "`read=4`, 0.036 ms", "No index: each page, each time"],
         "show": BASE,
         "code": {"title": "psql, with the primary key", "lines": cut("box1",
             "ALTER TABLE payments ADD PRIMARY KEY (id);",
             "Index Scan using payments_pkey ...",
             "  Index Cond: (id = 424242)",
             "  Index Searches: 1",
             "  Buffers: shared read=4",
             "Execution Time: 0.036 ms",
             "  Buffers: shared hit=4",
             "Execution Time: 0.005 ms")},
         "beats": [
             {"say": "The turn: each sign is a full page with hundreds of keys. Each step down divides the search by hundreds, not by two.",
              "mark": ["sign"], "notes": [["top", "a node: one full page", "mint"]]},
             {"say": "So the shop puts a board at the door, a sign over each aisle, and each shelf in order.",
              "mark": ["board"], "notes": [["top", "a short, wide tree", "sand"]]},
             {"say": "That is a B-tree. Its variant, the B+tree, is the index type `btree` of PostgreSQL.",
              "voice": "That is a B tree. Its variant, the B plus tree, is the index type B tree of Postgres.",
              "mark": ["board"], "line": [0]},
             {"say": "With the primary key, the lookup read 4 pages: three index pages and the table page.",
              "voice": "With the primary key, the lookup read four pages: three index pages and the table page.",
              "mark": ["sc"], "line": [1, 2, 3, 4, 5], "move": DOWN, "notes": [["right", "4 pages, 0.036 ms", "mint"]]},
             {"say": "A second run found the 4 pages in the buffer pool, in 0.005 ms.",
              "voice": "A second run found the four pages in the buffer pool, in five thousandths of a millisecond.",
              "mark": ["sc"], "line": [6, 7], "move": DOWN},
             {"say": "The top of the index is only 11 pages. Each lookup goes through them, so they stay in the buffer pool.",
              "voice": "The top of the index is only eleven pages. Each lookup goes through them, so they stay in the buffer pool.",
              "mark": ["board"], "notes": [["left", "the top 11 pages: warm", "plain"]]},
         ]},
        # ================= part 2: signposts on top, keys at the bottom
        {"part": 1, "title": "Shelves hold the keys, signs hold signposts",
         "chips": ["`Leaf` and `Internal`", "A leaf: keys and ctids", "Values on signs: a taller tree"],
         "show": BASE,
         "code": {"title": "BPlusTree.kt", "lines": cut("kt",
             "sealed class Node {",
             "  val keys = ArrayList<Long>()",
             "class Leaf : Node() {",
             "  val values = ArrayList<String>()",
             "  var next: Int = BPlusTree.NO_PAGE",
             "class Internal : Node() {",
             "  val children = ArrayList<Int>()")},
         "beats": [
             {"say": "What is on a shelf, and what is on a sign? Each shelf keeps its products in order, and it knows the shelf on its right.",
              "mark": ["sc"], "move": [[AB, "req", 0], [BC, "req", 600]]},
             {"say": "In the code, a shelf is a leaf. It holds keys and values in key order, and the page number of its right neighbour.",
              "mark": ["sc"], "line": [2, 3, 4], "notes": [["right", "a shelf: a leaf", "sand"]]},
             {"say": "In a PostgreSQL index, the value is the ctid: the page and slot of the row.",
              "voice": "In a Postgres index, the value is the C T I D: the page and slot of the row.",
              "mark": ["sc"], "line": [3]},
             {"say": "A sign is an internal node. It holds separator keys and the page numbers of its children.",
              "mark": ["sign"], "line": [5, 6], "notes": [["left", "a sign: an internal node", "sand"]]},
             {"say": "Take a sign with the separators 30 and 50. Keys under 30 go left, 30 to 49 go to the middle, and 50 or more go right.",
              "voice": "Take a sign with the separators thirty and fifty. Keys under thirty go left, thirty to forty-nine go to the middle, and fifty or more go right.",
              "mark": ["sign"], "move": [[SC, "req", 0]], "notes": [["left", "30 and 50: three children", "plain"]]},
             {"say": "The B+tree keeps each value on the shelves. So more keys fit on a sign, and the tree stays short.",
              "voice": "The B plus tree keeps each value on the shelves. So more keys fit on a sign, and the tree stays short.",
              "mark": ["sign"], "line": [0, 1]},
         ]},
        {"part": 1, "title": "One leaf holds 407 entries, the build puts 367",
         "chips": ["`pageinspect`: `bt_page_stats`", "16 bytes and a 4-byte pointer", "A full leaf must split"],
         "show": BASE,
         "code": {"title": "psql, leaf 1 of payments_pkey", "lines": cut("box2 text",
             "... bt_page_stats('payments_pkey', 1);",
             "live_items | free_size | btpo_next",
             "       367 |       808 |         2",
             "(8,192 − 24 − 16) / 20 gives 407 entries",
             "CREATE INDEX fills leaves to 90%")},
         "beats": [
             {"say": "How many products fit on one shelf? Leo reads leaf 1 of the real index with pageinspect, an extension that shows raw pages.",
              "voice": "How many products fit on one shelf? Leo reads leaf one of the real index with page inspect, an extension that shows raw pages.",
              "mark": ["sc"], "line": [0]},
             {"say": "Each entry has 16 bytes, plus a line pointer of 4 bytes. The page header and the special space take the rest.",
              "voice": "Each entry has sixteen bytes, plus a line pointer of four bytes. The page header and the special space take the rest.",
              "mark": ["sc"], "notes": [["right", "each entry: 20 bytes", "plain"]]},
             {"say": "So (8,192 − 24 − 16) / 20 gives 407 entries. That number of children is the fanout.",
              "voice": "So eight thousand one hundred ninety-two, minus twenty-four, minus sixteen, divided by twenty, gives four hundred seven entries. That number of children is the fanout.",
              "mark": ["sc"], "line": [3], "notes": [["top", "fanout: 407 entries", "mint"]]},
             {"say": "But the build put only 367 entries on leaf 1, with 808 bytes free.",
              "voice": "But the build put only three hundred sixty-seven entries on leaf one, with eight hundred eight bytes free.",
              "mark": ["sc"], "line": [1, 2]},
             {"say": "`CREATE INDEX` fills each leaf to 90%: the default fillfactor.",
              "voice": "Create index fills each leaf to ninety percent: the default fill factor.",
              "mark": ["sc"], "line": [4], "notes": [["right", "the build: 90% full", "plain"]]},
         ]},
        {"part": 1, "title": "Three levels cover a million payments",
         "chips": ["`bt_metap` and `bt_multi_page_stats`", "Root 290, level 2", "Each level costs one page read"],
         "show": BASE,
         "code": {"title": "psql, the pages of payments_pkey", "lines": cut("box2",
             "... FROM bt_metap('payments_pkey');",
             " root | level",
             "  290 |     2",
             " type | pages | avg_items",
             " i    |    10 |       274",
             " l    |  2733 |       367",
             " r    |     1 |        10")},
         "beats": [
             {"say": "How tall is the tree for a million payments? The door board is the root, and the meta page names it: page 290, at level 2.",
              "voice": "How tall is the tree for a million payments? The door board is the root, and the meta page names it: page two hundred ninety, at level two.",
              "mark": ["board"], "line": [0, 1, 2]},
             {"say": "The level column counts the levels under the root, so the tree has three levels.",
              "mark": ["board"], "notes": [["top", "three levels", "mint"]]},
             {"say": "The door board points at 10 aisle signs. Each sign points at about 274 shelves.",
              "voice": "The door board points at ten aisle signs. Each sign points at about two hundred seventy-four shelves.",
              "mark": ["sign"], "line": [3, 4, 6], "notes": [["left", "10 signs, 274 children each", "plain"]]},
             {"say": "Under them stand 2,733 shelves, each with about 367 keys. Three reads take Ivy from the door to her shelf.",
              "voice": "Under them stand two thousand seven hundred thirty-three shelves, each with about three hundred sixty-seven keys. Three reads take Ivy from the door to her shelf.",
              "mark": ["sc"], "line": [5], "move": DOWN, "notes": [["right", "2,733 shelves of 367 keys", "plain"]]},
         ]},
        {"part": 1, "title": "A high key sends a late search right",
         "chips": ["The first item of a leaf", "High key 367, then the right link", "A split under a search"],
         "show": BASE,
         "code": {"title": "psql, the items of leaf 1", "lines": cut("box2",
             "itemoffset | ctid  |          data",
             "  1 | (2,1) | 6f 01 00 00 00 00 00 00",
             "  2 | (0,1) | 01 00 00 00 00 00 00 00",
             "  3 | (0,2) | 02 00 00 00 00 00 00 00")},
         "beats": [
             {"say": "The first entry on leaf 1 is not a payment. It holds 367, the first key of the next shelf.",
              "voice": "The first entry on leaf one is not a payment. It holds three hundred sixty-seven, the first key of the next shelf.",
              "mark": ["sc"], "line": [0, 1]},
             {"say": "That is the high key: an upper limit for the keys of the page. Then key 1 points at the first row of table page 0.",
              "voice": "That is the high key: an upper limit for the keys of the page. Then key one points at the first row of table page zero.",
              "mark": ["sc"], "line": [2], "notes": [["right", "the high key: 367", "sand"]]},
             {"say": "Why keep it? Leo can split a shelf while Ivy walks down to it.",
              "mark": ["leo"], "add": ["sd"], "move": [[IB, "req", 0], [BS, "req", 600]]},
             {"say": "Ivy sees that her key is above the high key, so she follows the right link to the next shelf.",
              "mark": ["sd"], "move": [[CD, "req", 0]], "notes": [["right", "past the high key: right", "mint"]]},
             {"say": "In the code, the high key and the right link come from Lehman and Yao. The PostgreSQL B-tree follows their design.",
              "voice": "In the code, the high key and the right link come from Lehman and Yao. The Postgres B tree follows their design.",
              "mark": ["sc"]},
         ]},
        # ================= part 3: a full page splits, the tree grows up
        {"part": 2, "title": "A full shelf splits into two shelves",
         "chips": ["`splitLeaf`: the upper half moves right", "The first key is copied up", "A split writes three pages"],
         "show": BASE,
         "code": {"title": "BPlusTree.kt", "lines": cut("kt",
             "private fun splitLeaf(leaf: Leaf): Split {",
             "  val mid = leaf.keys.size / 2",
             "  val right = Leaf()",
             "  right.keys += leaf.keys.subList(mid, ...",
             "  right.next = leaf.next",
             "  val rightId = allocate(right)",
             "  leaf.next = rightId",
             "  return Split(right.keys[0], rightId)")},
         "beats": [
             {"say": "New payments get higher numbers, so they all go to the last shelf. An insert starts as a search, down to the shelf of the key.",
              "mark": ["sc"], "move": [[IB, "req", 0], [BS, "req", 600], [SC, "write", 1200]]},
             {"say": "One day the shelf is full. A page has a fixed size, and a chain of extra pages slows each later search.",
              "mark": ["sc"], "notes": [["right", "a full shelf", "danger"]]},
             {"say": "So Leo puts a new shelf to its right, and he moves the upper half of the products onto it.",
              "mark": ["sd"], "add": ["sd"], "line": [1, 2, 3], "move": [[CD, "write", 0]],
              "notes": [["right", "the upper half moves", "plain"]]},
             {"say": "He links the new shelf into the row of shelves, after the old one.",
              "mark": ["sd"], "line": [4, 5, 6]},
             {"say": "The first key of the new shelf goes up to the aisle sign as a copy. It stays on the shelf too, because the shelves hold each key.",
              "mark": ["sign"], "line": [7], "set": NEW_SIGN, "move": [[SC, "write", 0, "back"]],
              "notes": [["left", "copy up: the first key", "mint"]]},
         ]},
        {"part": 2, "title": "The tree grows only at the top",
         "chips": ["`splitInternal` pushes the middle key up", "A root split: `height++`", "Each leaf at the same depth"],
         "show": BASE + ["sd"], "set": NEW_SIGN,
         "code": {"title": "BPlusTree.kt", "lines": cut("kt",
             "val up = node.keys[mid]",
             "right.keys += node.keys.subList(mid + 1, ...",
             "return Split(up, allocate(right))",
             "val newRoot = Internal()",
             "newRoot.keys += split.separator",
             "root = allocate(newRoot)",
             "height++")},
         "beats": [
             {"say": "When the aisle sign is full, it splits too, with one change. Its middle key goes up, and it leaves both halves.",
              "mark": ["sign"], "line": [0, 1, 2], "notes": [["left", "push up: the middle key", "plain"]]},
             {"say": "A key on a sign is only a signpost, so neither half needs it.",
              "mark": ["sign"]},
             {"say": "When the door board splits, Leo hangs a new board above it, with one key.",
              "mark": ["top"], "add": ["top"], "line": [3, 4, 5], "notes": [["top", "a new board on top", "sand"]]},
             {"say": "In the code, `height++` in `put` is the only place where the tree gets taller.",
              "voice": "In the code, height plus plus, in put, is the only place where the tree gets taller.",
              "mark": ["top"], "line": [6]},
             {"say": "So the tree grows only at the top. Each shelf stays at the same depth, and each search reads the same number of pages.",
              "mark": ["sc"], "move": DOWN, "notes": [["right", "each leaf: same depth", "mint"]]},
         ]},
        {"part": 2, "title": "Key 408 split one leaf into 367 and 42",
         "chips": ["407 keys, then key 408", "A new root on page 3", "The left page stays 90% full"],
         "show": BASE, "set": {"sign": {"title": "auths"}},
         "code": {"title": "psql, the first split", "lines": cut("box3",
             "... generate_series(1, 407);",
             "    1 |     0 |     2",
             "INSERT INTO auths VALUES (408);",
             "    3 |     1 |     4",
             "blkno | type | live_items",
             "    1 | l    |        367",
             "    2 | l    |         42",
             "    3 | r    |          2")},
         "beats": [
             {"say": "Now the real thing. A new index takes 407 keys: one leaf, which is also the root, and the meta page.",
              "voice": "Now the real thing. A new index takes four hundred seven keys: one leaf, which is also the root, and the meta page.",
              "mark": ["sc"], "line": [0, 1]},
             {"say": "Make a guess: how does key 408 split the leaf? Half and half?",
              "voice": "Make a guess: how does key four hundred eight split the leaf? Half and half?",
              "mark": ["sc"]},
             {"say": "Key 408 made a new root on page 3, and the tree got two levels.",
              "voice": "Key four hundred eight made a new root on page three, and the tree got two levels.",
              "mark": ["sign"], "add": ["sd"], "line": [2, 3, 7], "set": NEW_SIGN},
             {"say": "Leaf 1 kept 367 entries, and leaf 2 got only 42.",
              "voice": "Leaf one kept three hundred sixty-seven entries, and leaf two got only forty-two.",
              "mark": ["sc", "sd"], "line": [4, 5, 6], "set": NEW_SIGN, "notes": [["right", "367 left, 42 right", "plain"]]},
             {"say": "When the rightmost page splits, PostgreSQL leaves the left page 90% full. Keys that only grow land on the right page again and again.",
              "voice": "When the rightmost page splits, Postgres leaves the left page ninety percent full. Keys that only grow land on the right page again and again.",
              "mark": ["sd"], "set": NEW_SIGN, "move": [[CD, "write", 0]], "notes": [["right", "the left page: 90% full", "mint"]]},
         ]},
        {"part": 2, "title": "The kind of key decides how full shelves are",
         "chips": ["`uuidv7()` against `gen_random_uuid()`", "767 against 993 to 1,055 leaf pages", "Random keys: 65% to 70% full"],
         "show": BASE + ["sd"], "set": NEW_SIGN,
         "code": {"title": "psql, 200,000 keys of each kind", "lines": cut("box3",
             "INSERT INTO ids_v7 SELECT uuidv7() ...",
             "INSERT INTO ids_v4 SELECT gen_random_uuid()",
             "   t    | leaf_pages | avg_leaf_density",
             " ids_v7 |        767 |            89.91",
             " ids_v4 |       1055 |            65.46",
             "two more runs gave 993 and 1,035 leaf pages")},
         "beats": [
             {"say": "Keys from `uuidv7()` start with the time, so they only grow, as payment numbers do.",
              "voice": "Keys from U U I D version seven start with the time, so they only grow, as payment numbers do.",
              "mark": ["sd"], "line": [0]},
             {"say": "200,000 of them gave 767 leaf pages, 90% full.",
              "voice": "Two hundred thousand of them gave seven hundred sixty-seven leaf pages, ninety percent full.",
              "mark": ["sd"], "line": [2, 3], "notes": [["right", "uuidv7: 767 leaves, 90%", "mint"]]},
             {"say": "Random keys from `gen_random_uuid()` land on any shelf. Each split leaves two shelves with free room.",
              "voice": "Random keys from gen random U U I D land on any shelf. Each split leaves two shelves with free room.",
              "mark": ["sb"], "line": [1], "move": [[AB, "write", 0], [BC, "write", 600]]},
             {"say": "Three runs gave 993 to 1,055 leaf pages, only 65% to 70% full.",
              "voice": "Three runs gave nine hundred ninety-three to one thousand fifty-five leaf pages, only sixty-five to seventy percent full.",
              "mark": ["sb"], "line": [4, 5], "notes": [["left", "random: 993 to 1,055 leaves", "danger"]]},
             {"say": "And each split writes three pages: the old shelf, the new shelf and the sign. Then Ivy asks for all the pasta.",
              "mark": ["sign"]},
         ]},
        # ================= part 4: ranges and two-column indexes
        {"part": 3, "title": "All the pasta is one walk along the shelves",
         "chips": ["`BETWEEN 1000 AND 1999`", "13 pages: 6 index, 7 table", "1,000 lookups: 3 index pages each"],
         "show": BASE,
         "code": {"title": "psql and BPlusTree.kt", "lines": cut("box4 kt",
             "... WHERE id BETWEEN 1000 AND 1999;",
             "Index Scan using payments_pkey ...",
             "Index Cond: ((id >= 1000) AND (id <= 1999))",
             "  Buffers: shared hit=6 read=7",
             "leaf = read(leaf.next) as Leaf",
             "if (k > hi) return out")},
         "beats": [
             {"say": "In the code, all the pasta is a range: payment numbers from 1,000 to 1,999. Ivy goes down once, to the shelf that holds 1,000.",
              "voice": "In the code, all the pasta is a range: payment numbers from one thousand to one thousand nine hundred ninety-nine. Ivy goes down once, to the shelf that holds one thousand.",
              "mark": ["sb"], "line": [0], "move": [[IB, "req", 0], [BS, "req", 600]]},
             {"say": "Then she walks along the shelves until a key is above 1,999.",
              "voice": "Then she walks along the shelves until a key is above one thousand nine hundred ninety-nine.",
              "mark": ["sc"], "line": [4, 5], "move": [[AB, "heavy", 0], [BC, "heavy", 700]],
              "notes": [["right", "one walk along the leaves", "sand"]]},
             {"say": "Make a guess: how many pages does the walk read?",
              "mark": ["sc"]},
             {"say": "It read 13 pages: 6 index pages, and 7 table pages for the 1,000 rows.",
              "voice": "It read thirteen pages: six index pages, and seven table pages for the one thousand rows.",
              "mark": ["sc"], "line": [1, 2, 3], "notes": [["right", "13 pages for 1,000 rows", "mint"]]},
             {"say": "A thousand single lookups each read three index pages. The walk wins because the shelves are in order.",
              "mark": ["sb", "sc"]},
         ]},
        {"part": 3, "title": "An index on two columns sorts by the first",
         "chips": ["An index on `(region, batch_id)`", "Both columns: 4 pages", "Batch alone: a skip scan, 22 pages"],
         "show": BASE, "set": {"sign": {"title": "regions", "rows": ["region 0", "region 1", "region 2"]}},
         "code": {"title": "psql, settlements", "lines": cut("box4",
             "CREATE INDEX settlements_region_batch",
             "  ON settlements (region, batch_id);",
             "WHERE region = 2 AND batch_id = 7700",
             "  Buffers: shared hit=4",
             "WHERE batch_id = 7700",
             "  Index Searches: 6",
             "  Buffers: shared hit=10 read=12")},
         "beats": [
             {"say": "The shop also keeps settlements, with a region and a batch. In the code, the index is on region, then batch id.",
              "voice": "The shop also keeps settlements, with a region and a batch. In the code, the index is on region, then batch I D.",
              "mark": ["sign"], "line": [0, 1]},
             {"say": "An index on two columns sorts by the first column. Inside each region, the batches stand in order.",
              "mark": ["sign"], "notes": [["left", "region first, then batch", "sand"]]},
             {"say": "Region 2 and batch 7700 is one walk down. It read 4 pages.",
              "voice": "Region two and batch seven thousand seven hundred is one walk down. It read four pages.",
              "mark": ["sc"], "line": [2, 3], "move": DOWN, "notes": [["right", "both columns: 4 pages", "mint"]]},
             {"say": "Batch 7700 alone has its entries in four places, one in each region.",
              "voice": "Batch seven thousand seven hundred alone has its entries in four places, one in each region.",
              "mark": ["sign"]},
             {"say": "PostgreSQL 18 answered with a skip scan: one search for each region. It read 22 pages, with 6 index searches.",
              "voice": "Postgres eighteen answered with a skip scan: one search for each region. It read twenty-two pages, with six index searches.",
              "mark": ["leo"], "line": [4, 5, 6], "move": [[SC, "req", 0], [AB, "req", 500], [BC, "req", 1000]],
              "notes": [["right", "skip scan: 22 pages", "plain"]]},
         ]},
        {"part": 3, "title": "Exact matches first, the range column last",
         "chips": ["`(merchant_id, created_at)`", "No index: 5,440 pages", "Time first spreads one shop"],
         "callout": ["insight", "Rule", "Put the columns of exact matches first and the range column last."],
         "show": BASE, "set": {"sign": {"title": "regions", "rows": ["region 0", "region 1", "region 2"]}},
         "code": {"title": "psql and the rule", "lines": cut("box4 text",
             "Seq Scan on settlements ...",
             "  Filter: (batch_id = 7700)",
             "  Rows Removed by Filter: 999996",
             "  Buffers: shared hit=2492 read=2948",
             "(created_at, merchant_id)",
             "(merchant_id, created_at)")},
         "beats": [
             {"say": "With index scans turned off, the same question read each of the 5,440 table pages.",
              "voice": "With index scans turned off, the same question read each of the five thousand four hundred forty table pages.",
              "mark": ["leo"], "line": [0, 1, 2, 3], "move": [[AB, "heavy", 0], [BC, "heavy", 700]],
              "notes": [["right", "no index: 5,440 pages", "danger"]]},
             {"say": "A skip scan pays when the first column has few values. With many values, the planner reads the table.",
              "mark": ["sign"]},
             {"say": "So put the columns of exact matches first, and the range column last.",
              "mark": ["sign"], "notes": [["top", "exact matches first, range last", "mint"]]},
             {"say": "Take the payments of shop 42 since 1 November. With `merchant_id` first, they stand side by side, in time order.",
              "voice": "Take the payments of shop forty-two since the first of November. With merchant I D first, they stand side by side, in time order.",
              "mark": ["sc"], "line": [5], "notes": [["right", "shop 42: side by side", "mint"]]},
             {"say": "With `created_at` first, they are spread among the entries of each other shop.",
              "voice": "With created at first, they are spread among the entries of each other shop.",
              "mark": ["sa"], "line": [4], "notes": [["right", "time first: spread out", "danger"]]},
             {"say": "In MySQL, each InnoDB table is itself a tree that stores the rows. A lookup through a second index walks down two trees.",
              "voice": "In My S Q L, each inno D B table is itself a tree that stores the rows. A lookup through a second index walks down two trees.",
              "mark": ["board"]},
         ]},
        # ================= part 5: copy-on-write
        {"part": 4, "title": "The power fails in the middle of a split",
         "chips": ["Three writes in place", "Half a split on disk", "A log, or no overwrite at all"],
         "show": BASE + ["sd", "lamp"], "set": NEW_SIGN,
         "beats": [
             {"say": "A split writes three pages in place: the old shelf, the new shelf and the sign.",
              "mark": ["sd"], "move": [[CD, "write", 0], [SC, "write", 600, "back"]]},
             {"say": "The lights go out between two of those writes.",
              "mark": ["lamp"], "set": {"lamp": {"on": False}}, "notes": [["top", "a power cut, mid-split", "danger"]]},
             {"say": "Now the file holds half a split: a sign that points at a page that was never written.",
              "mark": ["sign"], "set": {"lamp": {"on": False}}, "dim": ["sd"],
              "notes": [["left", "the sign points at nothing", "danger"]]},
             {"say": "PostgreSQL protects against that with a log, written before the pages.",
              "voice": "Postgres protects against that with a log, written before the pages.",
              "mark": ["leo"], "set": {"lamp": {"on": True}}},
             {"say": "A second answer: never overwrite a page that the current tree uses. A small key-value library, LMDB, works that way.",
              "voice": "A second answer: never overwrite a page that the current tree uses. A small key value library, L M D B, works that way.",
              "mark": ["board"], "set": {"lamp": {"on": True}}, "notes": [["top", "LMDB: no page overwritten", "mint"]]},
         ]},
        {"part": 4, "title": "Copy the path, and share the rest",
         "chips": ["LMDB: copy-on-write", "A copy for each page on the path", "Each change writes a new path"],
         "show": BASE + ["sd"], "set": NEW_SIGN,
         "code": {"title": "The steps of LMDB", "lines": cut("text",
             "1. Write a changed copy of the leaf ...",
             "2. The parent must point at the copy ...",
             "   so write a copy of the parent.",
             "   Go on up to a new root.",
             "3. Each page that the change did not touch",
             "is shared by the old tree and the new one.",
             "4. Write the new root into a meta page.")},
         "beats": [
             {"say": "Leo changes shelf C. He writes a changed copy of the shelf to a free page, and the old shelf stays as it is.",
              "mark": ["sc2"], "add": ["sc2"], "line": [0], "notes": [["right", "a copy of shelf C", "plain"]]},
             {"say": "The aisle sign must point at the copy, so Leo writes a copy of the sign too. He goes on up to a new door board.",
              "mark": ["sign2"], "add": ["sign2", "board2"], "line": [1, 2, 3], "notes": [["left", "a copy of the path", "plain"]]},
             {"say": "Each shelf that the change did not touch is shared by the old tree and the new one.",
              "mark": ["sb"], "line": [4, 5], "notes": [["right", "shelves A, B, D: shared", "mint"]]},
             {"say": "Last, one small write puts the new root into a meta page. Until that write, the old root is the database.",
              "mark": ["board2"], "line": [6], "notes": [["left", "one meta page write commits", "mint"]]},
             {"say": "The LMDB header says that this removes the need for special recovery after a crash.",
              "voice": "The L M D B header says that this removes the need for special recovery after a crash.",
              "mark": ["board2"]},
         ]},
        {"part": 4, "title": "Readers keep the old tree until the swap",
         "chips": ["Two meta pages: 0 and 1", "Transaction N writes N % 2", "One write transaction at a time"],
         "flat": {"svg": SEQ_COW},
         "beats": [
             {"say": "Here is the order. Ivy reads first, and the meta page gives her the old root.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Leo writes a copy of the shelf, a copy of the sign, and a new root, on free pages.",
              "n": 5, "hi": ["m2", "m3", "m4"]},
             {"say": "Ivy still walks the old tree. Writers do not block readers, and readers do not block writers.",
              "n": 5, "hi": ["p:Ivy", "m1"]},
             {"say": "Then Leo writes meta page N % 2. The source `mdb.c` keeps two meta pages, 0 and 1.",
              "voice": "Then Leo writes meta page N modulo two. The source keeps two meta pages, zero and one.",
              "n": 6, "hi": ["m5"]},
             {"say": "The next read gets the new root. The old tree stays whole, so it is a free snapshot.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 4, "title": "Each change copies one page for each level",
         "chips": ["A copy for each level", "One writer at a time", "Many writers need the log"],
         "show": BASE + ["sd", "sc2", "sign2", "board2"], "set": NEW_SIGN,
         "code": {"title": "The cost, from lmdb.h", "lines": cut("text",
             "writes a copy of each page on its path",
             "An in-place B+tree writes one leaf",
             "and a small log record.",
             "only one write transaction can be active")},
         "beats": [
             {"say": "The price is in writes. A change of one row writes a copy of each page on its path, one page for each level.",
              "mark": ["sign2"], "line": [0], "notes": [["left", "a copy for each level", "danger"]]},
             {"say": "An in-place tree writes one leaf and a small log record.",
              "mark": ["sc"], "line": [1, 2]},
             {"say": "And only one write transaction can be active at a time.",
              "mark": ["leo"], "line": [3], "notes": [["right", "one writer at a time", "danger"]]},
             {"say": "That suits a store that mostly reads, such as the settings on one machine.",
              "mark": ["board2"]},
             {"say": "A payments table with thousands of writers needs the in-place tree and its log.",
              "mark": ["board"], "notes": [["right", "payments: in place, logged", "plain"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "10 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text stub kt xml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.store.l04.*'",
             "10 tests completed, 10 failed",
             "labs/internals/src/main/kotlin/sfz/store/l04/BPlusTree.kt",
             "fun get(key: Long): String? {",
             "private fun splitLeaf(leaf: Leaf): Split {",
             "private fun splitInternal(node: Internal): Split {",
             "fun range(lo: Long, hi: Long): List<Pair<Long, String>> {",
             "./gradlew :internals:test --tests 'sfz.store.l04.*'",
             "tests=\"10\" skipped=\"0\" failures=\"0\" errors=\"0\"",
             "docker compose -f env/postgres.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 10 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all ten tests failed at first.",
              "line": [3, 4]},
             {"say": "Open `BPlusTree.kt`. Write `get`, then `insert` and `splitLeaf`, then `splitInternal` and `range`.",
              "voice": "Open B plus tree dot K T. Write get, then insert and split leaf, then split internal and range.",
              "line": [5, 6, 7, 8, 9]},
             {"say": "Run the tests again. With the reference answer, all 10 tests passed.",
              "voice": "Run the tests again. With the reference answer, all ten tests passed.",
              "line": [10, 11]},
             {"say": "When you finish, delete the data with `docker compose down`.",
              "voice": "When you finish, delete the data with docker compose down.",
              "line": [12]},
         ]},
        {"part": 4, "title": "Back at the door, four reads find it",
         "chips": ["`EXPLAIN (ANALYZE)`: the Buffers line", "4 pages, not 6,400", "The order of the columns"],
         "show": BASE,
         "code": {"title": "psql, on your servers", "lines": cut("box1 box4 text",
             "EXPLAIN (ANALYZE, COSTS OFF, TIMING OFF) ...",
             "  Buffers: shared read=4",
             "(merchant_id, created_at)")},
         "beats": [
             {"say": "The next morning, Ivy asks for payment 424242 again. Leo goes from the board to the sign to the shelf: four pages.",
              "voice": "The next morning, Ivy asks for payment four hundred twenty-four thousand two hundred forty-two again. Leo goes from the board to the sign to the shelf: four pages.",
              "mark": ["sc"], "move": DOWN, "line": [1], "notes": [["top", "4 pages, not 6,400", "mint"]]},
             {"say": "Three levels cover a million rows, because each page holds hundreds of keys.",
              "mark": ["board"]},
             {"say": "In your code, look at the column order of each index. Is the exact-match column first?",
              "voice": "In your code, look at the column order of each index. Is the exact match column first?",
              "mark": ["sign"], "line": [2], "notes": [["top", "which column comes first?", "sand"]]},
             {"say": "Then run `EXPLAIN ANALYZE` on a slow query, and read the Buffers line: the pages that it read.",
              "voice": "Then run explain analyze on a slow query, and read the buffers line: the pages that it read.",
              "mark": ["ivy"], "line": [0, 1]},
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
                if w.lower() not in {"morning", "nothing", "thing", "string"}:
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
    out = ROOT / "content/story/store-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
