#!/usr/bin/env python3
"""The story video of store-07, "Indexes and reading EXPLAIN": writes content/story/store-07.json (rules: brief/STORY.md).
It continues the stage of the lesson (brief/gen/store07_stage.py): the same support desk, the same person and the same
objects (the payments book, the index at the back, the book of shops, the stopwatch, the card of ticks), and it plays
alone.

The plan:
- The place: the support desk of your payment service. A caller asks Mia for the payments of card 4242, and waits.
- The people: Mia at the support desk. The caller and the shop owner have no names.
- The stake: the payments table is a thick book of 23,818 pages, and each payment sits where a page had room. With no index, each question reads each page, 23.7 to 27.1 ms, and after a release the screen is slow again.
- Steps 1 to 4 (part 1): the thick book and the heap; the sequential scan (23,818 pages, 333,488 rows removed by each of three processes); the index at the back of the book, a sorted copy with a ctid for each entry; the three levels of the B+tree (1 root, 4 inner, 1,130 leaves): 3 + 14 = 17 pages, 1,136 pages in all, a repeated card stored once.
- Steps 5 to 7 (part 2): the join with the shops; a sequence diagram of the rows that flow up the plan tree; the four numbers of a node (rows, loops, Buffers, the estimate 11 against 14) and Index Cond against Filter; EXPLAIN ANALYZE runs the statement.
- Steps 8 to 11 (part 3): the dashboard of shop 1000 with no index (31.8 to 36.7 ms); sub-entries date first: 397 pages; shop first: 23 pages, the same Index Cond; skip scan of PostgreSQL 18 (7 searches, 24 pages).
- Steps 12 to 14 (part 4): each lookup still ends in the book (ctids; InnoDB walks two trees); INCLUDE and the card of ticks, the visibility map (45 buffers, then 4 and Heap Fetches 0, then 2 after one UPDATE); each index costs writes (42 MB against 89 to 90 MB of log).
- Steps 15 to 17 (part 5): a cast on the column (2,741 pages against 13; lower(email) 532 then 4; the IMMUTABLE error); an id sent as numeric reads 23,818 pages, setLong fixes it; the planner skips an index by choice (succeeded 93%), a partial index of 232 kB against 21 MB, a foreign key with no index.
- Step 18: how to do it on your computer: Docker, the three SQL files of the lab, 5 of 7 tests fail, then all 7 pass.
- Step 19: the return.
- The first fix that fails: an index on the right two columns in the wrong order, date first. The plan shows Index Cond, and it reads 397 pages.
- The turn: the equality column first, then the range: one short run of 23 pages. Then INCLUDE and VACUUM: 4 pages, and the book stays shut.
- The real thing: the psql boxes of the lesson and their measured plans (Seq Scan, Bitmap Heap Scan, Nested Loop, Index Only Scan, Heap Fetches), bt_multi_page_stats, and the three SQL files of the lab, in code panels.
- The cost or the limit: each index costs writes (about twice the log for three indexes); a cast, a function or a wrong parameter type skips the index; an index-only scan needs VACUUM; the planner skips an index for a common value.
- The return: card 4242 costs 17 pages again. In your code, look for the top query of pg_stat_statements, a Filter with many removed rows, and ids sent as BigDecimal.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store07_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path(__file__).parent / "runs" / "store-07"   # the raw measured output of the lesson
LESSON = json.loads((ROOT / "content/lessons/store-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "") + "\n" + "\n".join(t.get("steps", []))


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4), "box4p": _try_text(4).replace("`", ""),
    "month": (LAB / "main/resources/sfz/store/l07/merchant_month_index.sql").read_text()
             + (LAB / "solution/resources/sfz/store/l07/merchant_month_index.sql").read_text(),
    "day": (LAB / "main/resources/sfz/store/l07/payments_on_day.sql").read_text()
           + (LAB / "solution/resources/sfz/store/l07/payments_on_day.sql").read_text(),
    "gross": (LAB / "main/resources/sfz/store/l07/merchant_gross_index.sql").read_text()
             + (LAB / "solution/resources/sfz/store/l07/merchant_gross_index.sql").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l07/IndexesTest.kt").read_text(),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
    "lab": "\n".join(LESSON["lab"]["files"] + [LESSON["lab"]["run"]] + LESSON["lab"]["steps"]).replace("`", ""),
}
if RUN.exists():
    for f in RUN.glob("s7*.out"):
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


MI, IB, MS = "mi", "ib", "ms"
BASE = ["book", "index", "shops", "mia", "watch"]
CARD = {"index": {"rows": ["4241", "4242", "4243"], "hot": None, "bad": None}, "book": {"slips": 0, "all": False},
        "watch": {"value": .1}, "shops": {"slips": 0}}
DATE = {"index": {"rows": ["09-30", ">1000", ">1001"], "hot": None, "bad": None}, "book": {"slips": 0, "all": False},
        "watch": {"value": .1}}
SHOP = {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": None, "bad": None}, "book": {"slips": 0, "all": False},
        "watch": {"value": .1}}
DAYS = {"index": {"rows": ["09-01", "09-02", "09-03"], "hot": None, "bad": None}, "book": {"slips": 0, "all": False},
        "watch": {"value": .1}}


def S(*ds):
    out = {}
    for d in ds:
        out.update(json.loads(json.dumps(d)))
    return out


things = json.loads(json.dumps(STAGE["things"]))

SEQ_PLAN = seq(["Sort", "Nested Loop", "Heap Scan", "merchants_pkey"], [
    {"from": "Sort", "to": "Nested Loop", "label": "next row?"},
    {"from": "Nested Loop", "to": "Heap Scan", "label": "next row?"},
    {"from": "Heap Scan", "to": "Heap Scan", "label": "index: 14 ctids"},
    {"from": "Heap Scan", "to": "Nested Loop", "label": "a payment", "kind": "reply"},
    {"from": "Nested Loop", "to": "merchants_pkey", "label": "its shop?"},
    {"from": "merchants_pkey", "to": "Nested Loop", "label": "1 row, loops=14", "kind": "reply"},
    {"from": "Nested Loop", "to": "Sort", "label": "14 rows: 59 buffers", "kind": "reply"},
    {"from": "Sort", "to": "Sort", "label": "newest first"},
], label="The plan of the join: each node asks the node below it for rows, and the rows flow up")

STORY = {
    "slug": "store-07", "lesson": "store-07", "section": 0,
    "title": "Card 4242 in 17 pages: indexes and reading EXPLAIN",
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
        # ================= part 1: an index finds 14 rows in 17 pages
        {"part": 0, "title": "A caller waits while Mia searches a thick book",
         "chips": ["`big.payments`: 1,000,478 rows", "23,818 pages of 8 KB, 186 MB", "A new row goes where there is room"],
         "show": BASE, "set": CARD, "links": {MS: "hide"},
         "code": {"title": "psql, database course", "lines": cut("box0",
             "SET search_path = big, public;",
             "SELECT payment_id, merchant_id,",
             "  amount_minor, created_at",
             "FROM payments",
             "WHERE card_id = 4242;")},
         "beats": [
             {"say": "It is a busy morning at the support desk of your payment service. A caller asks Mia for the payments of card 4242.",
              "voice": "It is a busy morning at the support desk of your payment service. A caller asks Mia for the payments of card four two four two.",
              "mark": ["mia"], "line": [1, 2, 3, 4], "notes": [["top", "card 4242: its payments", "sand"]]},
             {"say": "The payments live in one thick book: 1,000,478 payments on 23,818 pages, 186 MB.",
              "voice": "The payments live in one thick book: about one million payments on twenty-three thousand eight hundred eighteen pages.",
              "mark": ["book"], "notes": [["top", "23,818 pages, 186 MB", "plain"]]},
             {"say": "In the code, the book is the table `payments`, and each page holds 8 KB.",
              "voice": "In the code, the book is the table payments, and each page holds eight kilobytes.",
              "mark": ["book"], "line": [3], "notes": [["top", "the book: the table", "sand"]]},
             {"say": "PostgreSQL keeps rows in a heap: a new row goes where a page has room. So the 14 payments of the card are spread over the book.",
              "voice": "Postgres keeps rows in a heap: a new row goes where a page has room. So the fourteen payments of the card are spread over the book.",
              "mark": ["book"], "set": {"book": {"slips": 8}}, "notes": [["top", "14 payments, spread out", "plain"]]},
             {"say": "Make a guess: how many pages does Mia read to find them?",
              "mark": ["mia"]},
         ]},
        {"part": 0, "title": "With no index, Mia reads every page",
         "chips": ["A sequential scan", "23.7 to 27.1 ms in three runs", "Each page read for 14 rows"],
         "show": BASE, "set": CARD, "links": {MS: "hide"},
         "code": {"title": "Before the index, on the test Mac", "lines": cut("box0",
             "Gather  (cost=1000.00..30029.92 rows=11",
             "  Workers Launched: 2",
             "  Buffers: shared hit=483 read=23335",
             "  ->  Parallel Seq Scan on payments",
             "        Filter: (card_id = 4242)",
             "        Rows Removed by Filter: 333488",
             " Execution Time: 23.702 ms")},
         "beats": [
             {"say": "With no index, Mia opens each page and tests each payment on it.",
              "mark": ["book"], "set": {"book": {"all": True, "slips": 0}, "watch": {"value": .8}},
              "move": [[MI, "req", 0]]},
             {"say": "In PostgreSQL, that is a sequential scan. The plan reads all 23,818 pages for 14 rows.",
              "voice": "In Postgres, that is a sequential scan. The plan reads all twenty-three thousand eight hundred eighteen pages for fourteen rows.",
              "mark": ["book"], "set": {"book": {"all": True}, "watch": {"value": .8}}, "line": [2, 3],
              "notes": [["right", "Seq Scan: 23,818 pages", "danger"]]},
             {"say": "Three processes share the work, and each one removes 333,488 rows with its filter.",
              "voice": "Three processes share the work, and each one removes about three hundred thirty-three thousand rows with its filter.",
              "mark": ["book"], "set": {"book": {"all": True}, "watch": {"value": .8}}, "line": [1, 4, 5]},
             {"say": "On the test Mac, the scan took 23.7 to 27.1 ms in three runs. The caller waits, and each question pays it again.",
              "voice": "On the test Mac, the scan took twenty-three point seven to twenty-seven point one milliseconds in three runs. The caller waits, and each question pays it again.",
              "mark": ["watch"], "set": {"book": {"all": True}, "watch": {"value": .8}}, "line": [6],
              "notes": [["right", "23.7 to 27.1 ms", "danger"]]},
         ]},
        {"part": 0, "title": "The index at the back points to pages",
         "chips": ["`CREATE INDEX payments_card_idx`", "A sorted copy, with a ctid each", "First row at `(339,35)`"],
         "show": BASE, "set": CARD, "links": {MS: "hide"},
         "code": {"title": "psql, database course", "lines": cut("box0",
             "CREATE INDEX payments_card_idx",
             "  ON payments (card_id);",
             "Bitmap Heap Scan on payments",
             "  Heap Blocks: exact=14",
             "  ->  Bitmap Index Scan on payments_card_idx",
             "        Index Cond: (card_id = 4242)",
             " Execution Time: 0.053 ms")},
         "beats": [
             {"say": "So Mia opens the index at the back of the book. It lists each card in order, with the pages where it occurs.",
              "mark": ["index"], "set": {"index": {"hot": 1}}, "move": [[MI, "req", 0]],
              "notes": [["left", "the index at the back", "sand"]]},
             {"say": "In the code, an index is a sorted copy of some columns. Each entry points to its row.",
              "mark": ["index"], "set": {"index": {"hot": 1}}, "line": [0, 1]},
             {"say": "The pointer is the ctid: the page and the slot of the row. The first payment of the card is at page 339, slot 35.",
              "voice": "The pointer is the C T I D: the page and the slot of the row. The first payment of the card is at page three hundred thirty-nine, slot thirty-five.",
              "mark": ["book"], "set": {"index": {"hot": 1}, "book": {"slips": 8}}, "move": [[IB, "req", 0]],
              "notes": [["left", "ctid (339,35)", "plain"]]},
             {"say": "Now the plan is a Bitmap Index Scan, then a Bitmap Heap Scan of exactly 14 table pages.",
              "voice": "Now the plan is a bitmap index scan, then a bitmap heap scan of exactly fourteen table pages.",
              "mark": ["book"], "set": {"index": {"hot": 1}, "book": {"slips": 8}}, "line": [2, 3, 4, 5],
              "move": [[IB, "req", 0], [IB, "back", 700, "back"], [MI, "back", 1300, "back"]]},
         ]},
        {"part": 0, "title": "Three index pages and fourteen table pages",
         "chips": ["A B+tree of 3 levels", "1 root, 4 inner, 1,130 leaves", "First run: up to 0.5 ms"],
         "show": BASE, "set": S(CARD, {"index": {"rows": ["4241", "4242", "4243"], "hot": 1}, "book": {"slips": 8}}),
         "links": {MS: "hide"},
         "code": {"title": "bt_multi_page_stats, on the test Mac", "lines": cut("box0 run_s7b01",
             " type | pages | avg_items",
             " i    |     4 |       283",
             " l    |  1130 |        89",
             " r    |     1 |         4",
             "Buffers: shared hit=17 read=3",
             " payments_card_idx |     1136 | 9088 kB")},
         "beats": [
             {"say": "The index is a B+tree with three levels. One root page points to four inner pages.",
              "voice": "The index is a B plus tree with three levels. One root page points to four inner pages.",
              "mark": ["index"], "line": [1, 3], "notes": [["left", "root, inner page, leaf", "plain"]]},
             {"say": "The 1,130 leaf pages hold the card numbers in order, with their ctids.",
              "voice": "The one thousand one hundred thirty leaf pages hold the card numbers in order, with their C T I Ds.",
              "mark": ["index"], "line": [2]},
             {"say": "A lookup reads the root, an inner page and a leaf: 3 pages. Then it reads the 14 table pages: 17 in all.",
              "voice": "A lookup reads the root, an inner page and a leaf: three pages. Then it reads the fourteen table pages: seventeen in all.",
              "mark": ["book"], "line": [4], "move": [[MI, "req", 0], [IB, "req", 500], [IB, "back", 1100, "back"]],
              "notes": [["left", "3+14 = 17 pages", "mint"]]},
             {"say": "With warm pages, the plan took 0.05 ms. The first run of a session took up to 0.5 ms.",
              "voice": "With warm pages, the plan took zero point zero five milliseconds. The first run of a session took up to zero point five milliseconds.",
              "mark": ["watch"], "notes": [["right", "0.05 ms warm", "mint"]]},
             {"say": "The index is only 1,136 pages, 9 MB. Since PostgreSQL 13, a leaf stores a repeated card number once, with a list of ctids.",
              "voice": "The index is only one thousand one hundred thirty-six pages, nine megabytes. Since Postgres thirteen, a leaf stores a repeated card number once, with a list of C T I Ds.",
              "mark": ["index"], "line": [5], "notes": [["top", "index: 1,136 pages, 9 MB", "plain"]]},
         ]},
        # ================= part 2: read a plan from the bottom up
        {"part": 1, "title": "The screen also wants the name of each shop",
         "chips": ["`JOIN merchants`", "Newest payment first", "A plan is a tree"],
         "show": BASE, "set": S(CARD, {"index": {"rows": ["4241", "4242", "4243"], "hot": 1}}),
         "code": {"title": "psql, database course", "lines": cut("box1",
             "EXPLAIN (ANALYZE)",
             "SELECT p.payment_id, m.name,",
             "  p.amount_minor, p.created_at",
             "FROM payments p",
             "JOIN merchants m",
             "  ON m.merchant_id = p.merchant_id",
             "WHERE p.card_id = 4242",
             "ORDER BY p.created_at DESC;")},
         "beats": [
             {"say": "The caller also wants the name of the shop for each payment, newest payment first.",
              "mark": ["shops"], "line": [1, 7], "notes": [["right", "the book of shops", "sand"]]},
             {"say": "So Mia uses a second book, the book of shops. In the code, that is a join of `payments` to `merchants`.",
              "voice": "So Mia uses a second book, the book of shops. In the code, that is a join of payments to merchants.",
              "mark": ["shops"], "line": [3, 4, 5]},
             {"say": "`EXPLAIN ANALYZE` runs the query and prints its plan. A plan is a tree of steps, and each step gives rows to the step above it.",
              "voice": "Explain analyze runs the query and prints its plan. A plan is a tree of steps, and each step gives rows to the step above it.",
              "mark": ["mia"], "line": [0], "notes": [["top", "a plan is a tree", "plain"]]},
             {"say": "A child step is indented under its parent. So Mia reads the plan from the bottom up.",
              "mark": ["mia"], "notes": [["top", "read from the bottom up", "mint"]]},
         ]},
        {"part": 1, "title": "Rows flow up the plan tree, node by node",
         "chips": ["Five nodes", "`loops=14` on `merchants_pkey`", "17 + 42 = 59 buffers"],
         "flat": {"svg": SEQ_PLAN},
         "beats": [
             {"say": "Here is the order of the work. The Sort on top asks the Nested Loop for a row, and the Nested Loop asks the payments scan.",
              "voice": "Here is the order of the work. The sort on top asks the nested loop for a row, and the nested loop asks the payments scan.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "The scan reads the index and finds 14 ctids. Then it reads the 14 table pages and sends each payment to the Nested Loop.",
              "voice": "The scan reads the index and finds fourteen C T I Ds. Then it reads the fourteen table pages and sends each payment to the nested loop.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "For each payment, the Nested Loop looks up its shop in the primary key of `merchants`. That runs 14 times: `loops=14`.",
              "voice": "For each payment, the nested loop looks up its shop in the primary key of merchants. That runs fourteen times: loops equals fourteen.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "The 14 joined rows go up to the Sort. The Sort puts the newest payment first.",
              "voice": "The fourteen joined rows go up to the sort. The sort puts the newest payment first.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 1, "title": "Four numbers on each node tell the truth",
         "chips": ["`rows`, `loops`, `Buffers`, the condition", "Estimate 11, actual 14", "A miss of 10 times: wrong numbers"],
         "show": BASE, "set": S(CARD, {"index": {"rows": ["4241", "4242", "4243"], "hot": 1}, "shops": {"slips": 6}}),
         "code": {"title": "The second run, on the test Mac", "lines": cut("box1",
             " Sort  (cost=115.41..115.43 rows=11",
             "   Buffers: shared hit=59",
             "   ->  Nested Loop",
             "         Buffers: shared hit=59",
             "     ->  Bitmap Heap Scan on payments p",
             "           Buffers: shared hit=17",
             "     ->  Index Scan using merchants_pkey",
             "  ...rows=1.00 loops=14)")},
         "beats": [
             {"say": "Mia checks four numbers on each node. First, `rows` is the count for each loop, so she multiplies it by `loops`.",
              "voice": "Mia checks four numbers on each node. First, rows is the count for each loop, so she multiplies it by loops.",
              "mark": ["shops"], "line": [6, 7], "move": [[MS, "req", 0], [MS, "req", 450], [MS, "req", 900]]},
             {"say": "Second, `Buffers` counts the pages of a node and its children. The payments scan read 17, and the shop lookups read 42.",
              "voice": "Second, buffers counts the pages of a node and its children. The payments scan read seventeen, and the shop lookups read forty-two.",
              "mark": ["book", "shops"], "line": [4, 5], "notes": [["left", "payments scan: 17", "plain"], ["right", "shop lookups: 42", "plain"]]},
             {"say": "So the Nested Loop shows 17 plus 42, which is 59 buffers. The top node gives the full query.",
              "voice": "So the nested loop shows seventeen plus forty-two, which is fifty-nine buffers. The top node gives the full query.",
              "mark": ["mia"], "line": [1, 2, 3], "notes": [["top", "17+42 = 59 buffers", "mint"]]},
             {"say": "Third, `rows=11` in the cost part is the guess of the planner, made before the run. It guessed 11 and got 14.",
              "voice": "Third, rows equals eleven in the cost part is the guess of the planner, made before the run. It guessed eleven and got fourteen.",
              "mark": ["mia"], "line": [0], "notes": [["top", "a 10x miss: suspect it", "danger"]]},
             {"say": "Fourth, `Index Cond` searched the index, and `Filter` tested rows after the read. `EXPLAIN ANALYZE` runs the statement, so wrap an `UPDATE` in `BEGIN` and `ROLLBACK`.",
              "voice": "Fourth, index cond searched the index, and filter tested rows after the read. Explain analyze runs the statement, so wrap an update in begin and rollback.",
              "mark": ["index"]},
         ]},
        # ================= part 3: equality columns go first
        {"part": 2, "title": "Shop 1000 asks for a dashboard",
         "chips": ["20 newest payments of one month", "No index: 23,818 pages", "31.8 to 36.7 ms"],
         "show": BASE, "set": DATE, "links": {MS: "hide"},
         "code": {"title": "The dashboard query", "lines": cut("box2",
             "SELECT payment_id, amount_minor, created_at",
             "FROM payments",
             "WHERE merchant_id = 1000",
             "  AND created_at >= '2026-09-01'",
             "  AND created_at < '2026-10-01'",
             "ORDER BY created_at DESC",
             "LIMIT 20;")},
         "beats": [
             {"say": "Now the owner of shop 1000 calls. The dashboard shows the 20 newest payments of the shop in one month.",
              "voice": "Now the owner of shop one thousand calls. The dashboard shows the twenty newest payments of the shop in one month.",
              "mark": ["mia"], "line": [2, 3, 4, 5, 6], "notes": [["top", "shop 1000, September", "sand"]]},
             {"say": "With no index for it, Mia reads all 23,818 pages and sorts the 22 matches.",
              "voice": "With no index for it, Mia reads all twenty-three thousand eight hundred eighteen pages and sorts the twenty-two matches.",
              "mark": ["book"], "set": {"book": {"all": True}, "watch": {"value": .8}}},
             {"say": "On the test Mac, that took 31.8 to 36.7 ms in three runs. Mia needs an index on two columns: the shop and the time.",
              "voice": "On the test Mac, that took thirty-one point eight to thirty-six point seven milliseconds in three runs. Mia needs an index on two columns: the shop and the time.",
              "mark": ["watch"], "set": {"book": {"all": True}, "watch": {"value": .8}}, "notes": [["right", "31.8 to 36.7 ms", "danger"]]},
             {"say": "An index on two columns is like an index with sub-entries. It sorts by the first column, and by the second only under equal first values.",
              "mark": ["index"], "notes": [["left", "sub-entries: the second column", "sand"]]},
         ]},
        {"part": 2, "title": "Date first: the shop hides across September",
         "chips": ["`(created_at, merchant_id)`", "100,052 entries of all shops", "397 pages, 2.9 to 3.5 ms"],
         "show": BASE, "set": S(DATE, {"index": {"rows": ["09-30", ">1000", ">1001"], "hot": 1}}), "links": {MS: "hide"},
         "code": {"title": "Time first, on the test Mac", "lines": cut("box2",
             "CREATE INDEX payments_created_merchant_idx",
             "  ON payments (created_at, merchant_id);",
             "->  Index Scan Backward using",
             "      payments_created_merchant_idx",
             "  Index Searches: 1",
             "  Buffers: shared hit=35 read=362")},
         "beats": [
             {"say": "Mia tries the first idea: under each date, the shops in order. In the code, that is an index on `created_at`, then `merchant_id`.",
              "voice": "Mia tries the first idea: under each date, the shops in order. In the code, that is an index on created at, then merchant I D.",
              "mark": ["index"], "line": [0, 1], "notes": [["left", "date first, then shop", "plain"]]},
             {"say": "But September is one long run of 100,052 entries of all shops. Shop 1000 is spread under each date.",
              "voice": "But September is one long run of about one hundred thousand entries of all shops. Shop one thousand is spread under each date.",
              "mark": ["index"], "move": [[MI, "req", 0], [MI, "req", 400], [MI, "req", 800]]},
             {"say": "PostgreSQL walks the month backward and checks the shop of each entry until it has 20.",
              "voice": "Postgres walks the month backward and checks the shop of each entry until it has twenty.",
              "mark": ["book"], "line": [2, 3], "set": {"book": {"slips": 8}, "watch": {"value": .35}},
              "move": [[IB, "req", 0], [IB, "req", 400], [IB, "req", 800]]},
             {"say": "That read 397 pages, in 2.9 to 3.5 ms. It is better than the full book, but far from 17.",
              "voice": "That read three hundred ninety-seven pages, in two point nine to three point five milliseconds. It is better than the full book, but far from seventeen.",
              "mark": ["book"], "line": [5], "set": {"book": {"slips": 8}, "watch": {"value": .35}},
              "notes": [["left", "time first: 397 pages", "danger"]]},
         ]},
        {"part": 2, "title": "Shop first: one short run of 23 pages",
         "chips": ["`(merchant_id, created_at)`", "23 pages, 0.046 to 0.055 ms", "Both plans show `Index Cond`"],
         "callout": ["insight", "Rule", "Put the equality column first, then the column of the range or the sort."],
         "show": BASE, "set": S(SHOP, {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0}}), "links": {MS: "hide"},
         "code": {"title": "Shop first, on the test Mac", "lines": cut("box2",
             "CREATE INDEX payments_merchant_created_idx",
             "  ON payments (merchant_id, created_at)",
             "->  Index Scan Backward using",
             "      payments_merchant_created_idx",
             "  Index Searches: 1",
             "  Buffers: shared hit=20 read=3")},
         "beats": [
             {"say": "So Mia turns it round: under shop 1000, its dates in order. The index starts with `merchant_id`.",
              "voice": "So Mia turns it round: under shop one thousand, its dates in order. The index starts with merchant I D.",
              "mark": ["index"], "line": [0, 1], "notes": [["left", "shop first, then date", "plain"]]},
             {"say": "Now the shop is one short run, already in time order. PostgreSQL reads 20 entries backward.",
              "voice": "Now the shop is one short run, already in time order. Postgres reads twenty entries backward.",
              "mark": ["book"], "line": [2, 3], "set": {"book": {"slips": 3}},
              "move": [[MI, "req", 0], [IB, "req", 600], [IB, "back", 1200, "back"]]},
             {"say": "That read 23 pages, in 0.046 to 0.055 ms. The columns are the same, and only the order changed.",
              "voice": "That read twenty-three pages, in zero point zero four six to zero point zero five five milliseconds. The columns are the same, and only the order changed.",
              "mark": ["watch"], "line": [5], "set": {"book": {"slips": 3}}, "notes": [["left", "shop first: 23 pages", "mint"]]},
             {"say": "Here is the trap: both plans list both columns under `Index Cond`. So judge an index by its buffers, not by its condition.",
              "voice": "Here is the trap: both plans list both columns under index cond. So judge an index by its buffers, not by its condition.",
              "mark": ["index"], "set": {"book": {"slips": 3}}, "notes": [["top", "judge it by its buffers", "mint"]]},
             {"say": "Put the equality column first, then the column of the range or the sort.",
              "mark": ["index"], "set": {"book": {"slips": 3}}},
         ]},
        {"part": 2, "title": "Skip scan helps when the first column is small",
         "chips": ["PostgreSQL 18: skip scan", "`Index Searches: 7`, 24 pages", "Pays only for few first values"],
         "show": BASE, "set": S(SHOP, {"index": {"rows": ["failed", "pending", "succeeded"], "hot": None}}), "links": {MS: "hide"},
         "code": {"title": "Skip scan, on the test Mac", "lines": cut("box2",
             "CREATE INDEX payments_status_created_idx",
             "  ON payments (status, created_at);",
             "WHERE created_at >= '2026-09-01 12:00'",
             "  AND created_at < '2026-09-01 12:05';",
             "Index Scan using payments_status_created_idx",
             "  Index Searches: 7",
             "  Buffers: shared hit=12 read=12")},
         "beats": [
             {"say": "What if the condition skips the first column? PostgreSQL 18 adds skip scan for that case.",
              "voice": "What if the condition skips the first column? Postgres eighteen adds skip scan for that case.",
              "mark": ["index"], "line": [0, 1]},
             {"say": "An index on `status`, then `created_at`, can now serve a condition on the time alone. It searches the part of each status in turn.",
              "voice": "An index on status, then created at, can now serve a condition on the time alone. It searches the part of each status in turn.",
              "mark": ["index"], "line": [2, 3], "move": [[MI, "req", 0], [MI, "req", 500], [MI, "req", 1000]]},
             {"say": "Five minutes of payments took 7 index searches and 24 pages.",
              "voice": "Five minutes of payments took seven index searches and twenty-four pages.",
              "mark": ["index"], "line": [4, 5, 6], "notes": [["left", "7 searches, 24 pages", "plain"]]},
             {"say": "Skip scan pays only when the first column has few values, and `status` has three. Now, can Mia skip the book too?",
              "voice": "Skip scan pays only when the first column has few values, and status has three. Now, can Mia skip the book too?",
              "mark": ["book"], "notes": [["top", "few first values only", "danger"]]},
         ]},
        # ================= part 4: an index-only scan skips the table
        {"part": 3, "title": "Each lookup still ends in the book",
         "chips": ["Each PostgreSQL index holds ctids", "InnoDB: a clustered index", "`INCLUDE (amount_minor)`"],
         "show": BASE, "set": S(SHOP, {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0}, "book": {"slips": 3}}),
         "links": {MS: "hide"},
         "code": {"title": "psql, database course", "lines": cut("box3",
             "CREATE INDEX pay_copy_merchant_idx",
             "  ON pay_copy (merchant_id, created_at)",
             "  INCLUDE (amount_minor);",
             "SELECT count(*), sum(amount_minor)",
             "FROM pay_copy WHERE merchant_id = 1000;")},
         "beats": [
             {"say": "The shop owner also wants the total of the shop. Each lookup still ends in the book, one table page for each row.",
              "mark": ["book"], "line": [3, 4], "move": [[MI, "req", 0], [IB, "req", 500], [IB, "back", 1100, "back"]]},
             {"say": "That is because each PostgreSQL index, also the primary key, holds ctids that point into the heap.",
              "voice": "That is because each Postgres index, also the primary key, holds C T I Ds that point into the heap.",
              "mark": ["index"], "notes": [["left", "each entry: a ctid", "plain"]]},
             {"say": "InnoDB, the storage engine of MySQL, makes the other choice. The leaves of its primary key hold the rows.",
              "voice": "Inno D B, the storage engine of My S Q L, makes the other choice. The leaves of its primary key hold the rows.",
              "mark": ["book"], "notes": [["top", "InnoDB: a clustered index", "plain"]]},
             {"say": "There, a lookup through a second index walks two trees. A long primary key also makes each second index bigger.",
              "mark": ["index"]},
             {"say": "Mia writes the amount next to each index entry. In the code, `INCLUDE` keeps `amount_minor` in each leaf, but not in the sort order.",
              "voice": "Mia writes the amount next to each index entry. In the code, include keeps amount minor in each leaf, but not in the sort order.",
              "mark": ["index"], "line": [0, 1, 2], "notes": [["left", "the amount, in the entry", "mint"]]},
         ]},
        {"part": 3, "title": "A card of ticks lets Mia skip the book",
         "chips": ["The visibility map, then `VACUUM`", "45 buffers, then 4", "One UPDATE: `Heap Fetches: 2`"],
         "show": BASE + ["vis"], "set": S(SHOP, {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0},
                                              "vis": {"ticks": [0, 0, 0, 0, 0, 0, 0]}}),
         "links": {MS: "hide", IB: "hide"},
         "code": {"title": "Output of the box, on the test Mac", "lines": cut("box3",
             " all_visible | pages",
             "           0 |  4759",
             "  Buffers: shared hit=45",
             "  ->  Bitmap Heap Scan on pay_copy",
             "        4759 |  4759",
             "  Buffers: shared hit=4",
             "  ->  Index Only Scan using",
             "        Heap Fetches: 0")},
         "beats": [
             {"say": "There is a catch. Only the book knows which row versions a query can see.",
              "mark": ["book"]},
             {"say": "So PostgreSQL keeps a card with one tick for each page: all rows on it are visible. In the code, that card is the visibility map.",
              "voice": "So Postgres keeps a card with one tick for each page: all rows on it are visible. In the code, that card is the visibility map.",
              "mark": ["vis"], "notes": [["top", "the card: the visibility map", "sand"]]},
             {"say": "The box copies 200,000 payments with autovacuum off. Before VACUUM, 0 of its 4,759 pages had a tick, and the total read 45 buffers.",
              "voice": "The box copies two hundred thousand payments with autovacuum off. Before vacuum, none of its four thousand seven hundred fifty-nine pages had a tick, and the total read forty-five buffers.",
              "mark": ["vis"], "line": [0, 1, 2, 3], "notes": [["right", "no ticks: 45 buffers", "danger"]]},
             {"say": "VACUUM sets a tick on each page. Then the total was an Index Only Scan: 4 buffers, with `Heap Fetches: 0`.",
              "voice": "Vacuum sets a tick on each page. Then the total was an index only scan: four buffers, with zero heap fetches.",
              "mark": ["vis"], "line": [4, 5, 6, 7], "set": {"vis": {"ticks": [1, 1, 1, 1, 1, 1, 1]}},
              "move": [[MI, "req", 0], [MI, "back", 700, "back"]], "notes": [["right", "Index Only Scan: 4 buffers", "mint"]]},
             {"say": "A change to a page clears its tick. After one UPDATE, the same scan made 2 heap fetches and read 6 buffers.",
              "voice": "A change to a page clears its tick. After one update, the same scan made two heap fetches and read six buffers.",
              "mark": ["vis"], "set": {"vis": {"ticks": [0, 1, 1, 1, 1, 1, 1]}}, "notes": [["right", "one UPDATE: 2 heap fetches", "plain"]]},
         ]},
        {"part": 3, "title": "Each index costs writes",
         "chips": ["Log of the copy", "No index: 42 MB", "Three indexes: 89 to 90 MB"],
         "show": BASE, "set": S(SHOP, {"index": {"rows": ["1000", ">09-30", ">09-29"], "hot": 0}}), "links": {MS: "hide"},
         "code": {"title": "Output of the box, on the test Mac", "lines": cut("box3",
             " wal_no_index",
             "--------------",
             " 42 MB",
             " wal_three_indexes",
             "-------------------",
             " 89 MB")},
         "beats": [
             {"say": "A cookbook is printed once, but this book changes all day. Each new payment must also go into each index.",
              "mark": ["index"]},
             {"say": "Make a guess: how much more log do three indexes cost?",
              "mark": ["index"]},
             {"say": "The copy of 200,000 payments wrote 42 MB of write-ahead log with no index.",
              "voice": "The copy of two hundred thousand payments wrote forty-two megabytes of write-ahead log with no index.",
              "mark": ["book"], "line": [0, 1, 2], "notes": [["left", "no index: 42 MB", "plain"]]},
             {"say": "With three indexes, the same copy wrote 89 to 90 MB. So an index with no use only costs writes.",
              "voice": "With three indexes, the same copy wrote eighty-nine to ninety megabytes. So an index with no use only costs writes.",
              "mark": ["index"], "line": [3, 4, 5], "notes": [["left", "three indexes: 89-90 MB", "danger"]]},
             {"say": "Then a release comes, and the screen is slow again.",
              "mark": ["mia"]},
         ]},
        # ================= part 5: five ways to miss an index
        {"part": 4, "title": "A cast on the column skips the index",
         "chips": ["`created_at::date`, `lower(email)`", "2,741 pages in place of 13", "Not IMMUTABLE: no index"],
         "show": BASE, "set": DAYS, "links": {MS: "hide"},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             "WHERE created_at::date = '2026-09-01';",
             "  Filter: ((created_at)::date = '2026-09-01'",
             "  Buffers: shared hit=5 read=2736",
             "WHERE created_at >= '2026-09-01'",
             "  AND created_at < '2026-09-02';",
             "  Buffers: shared hit=12 read=1",
             "ERROR:  functions in index expression",
             "  must be marked IMMUTABLE")},
         "beats": [
             {"say": "After the release, a report counts the payments of one day. The new query turns `created_at` into a date with a cast.",
              "voice": "After the release, a report counts the payments of one day. The new query turns created at into a date with a cast.",
              "mark": ["mia"], "line": [0], "set": {"watch": {"value": .6}}},
             {"say": "The index is sorted by the time, not by the date. It is like a search for sliced lemon in an index of lemon.",
              "mark": ["index"], "set": {"index": {"bad": 0}, "watch": {"value": .6}}},
             {"say": "So PostgreSQL reads the full index and tests each value: a `Filter`, and 2,741 pages.",
              "voice": "So Postgres reads the full index and tests each value: a filter, and two thousand seven hundred forty-one pages.",
              "mark": ["index"], "line": [1, 2], "set": {"index": {"bad": 0}, "watch": {"value": .6}},
              "move": [[MI, "req", 0], [MI, "req", 400], [MI, "req", 800]], "notes": [["left", "a cast: 2,741 pages", "danger"]]},
             {"say": "The same day as a range on the bare column searches the index: 13 pages. A condition that can search an index is sargable.",
              "voice": "The same day as a range on the bare column searches the index: thirteen pages. A condition that can search an index is sargable.",
              "mark": ["index"], "line": [3, 4, 5], "set": {"index": {"bad": None}}, "notes": [["left", "a range: 13 pages", "mint"]]},
             {"say": "An index on the cast fails: the date depends on the time zone, so it is not immutable. `lower(email)` read 532 pages, and 4 with its own index.",
              "voice": "An index on the cast fails: the date depends on the time zone, so it is not immutable. Lower email read five hundred thirty-two pages, and four with its own index.",
              "mark": ["index"], "line": [6, 7], "notes": [["top", "lower(email): 532, then 4", "plain"]]},
         ]},
        {"part": 4, "title": "An id sent as numeric reads every page",
         "chips": ["`PREPARE by_id(numeric)`", "`(payment_id)::numeric`: a Seq Scan", "Send ids with `setLong`"],
         "show": BASE, "set": CARD, "links": {MS: "hide"},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             "PREPARE by_id(numeric) AS",
             "  SELECT payment_id, amount_minor",
             "  FROM payments WHERE payment_id = $1;",
             "EXPLAIN (ANALYZE, COSTS OFF)",
             "  EXECUTE by_id(500000);",
             "->  Parallel Seq Scan on payments",
             "  Filter: ((payment_id)::numeric",
             "  Buffers: shared hit=6237 read=17581")},
         "beats": [
             {"say": "Next, a program looks up one payment by its id. The id goes out as a `numeric`, not as a `bigint`.",
              "voice": "Next, a program looks up one payment by its id. The id goes out as a numeric, not as a big int.",
              "mark": ["mia"], "line": [0, 1, 2], "set": {"watch": {"value": .8}}},
             {"say": "PostgreSQL compares a `bigint` with a `numeric` as two numerics. So it changes each key, and the primary key is not used.",
              "voice": "Postgres compares a big int with a numeric as two numerics. So it changes each key, and the primary key is not used.",
              "mark": ["index"], "line": [6], "set": {"index": {"bad": 1}, "watch": {"value": .8}}},
             {"say": "The plan is a sequential scan of all 23,818 pages, for one row.",
              "voice": "The plan is a sequential scan of all twenty-three thousand eight hundred eighteen pages, for one row.",
              "mark": ["book"], "line": [5, 7], "set": {"book": {"all": True}, "index": {"bad": 1}, "watch": {"value": .8}},
              "notes": [["right", "numeric id: 23,818 pages", "danger"]]},
             {"say": "The cause is in the program. In J D B C, `setBigDecimal` sends a `numeric`, and `setLong` sends the type of the column.",
              "voice": "The cause is in the program. In J D B C, set big decimal sends a numeric, and set long sends the type of the column.",
              "mark": ["mia"], "set": {"book": {"all": False}}, "notes": [["right", "send ids with setLong", "mint"]]},
         ]},
        {"part": 4, "title": "The planner skips a common value by choice",
         "chips": ["`succeeded`: 93% of rows", "A partial index: 232 kB", "No index on a foreign key"],
         "show": BASE, "set": S(CARD, {"index": {"rows": ["failed", "pending", "succeeded"], "hot": None}}), "links": {MS: "hide"},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4 box4p",
             "CREATE INDEX payments_pending_idx",
             "  ON payments (created_at)",
             "  WHERE status = 'pending';",
             "The sizes are 21 MB, 6904 kB",
             "and 232 kB.")},
         "beats": [
             {"say": "Sometimes the planner skips an index by choice. The value `succeeded` matches 93 percent of the payments.",
              "voice": "Sometimes the planner skips an index by choice. The value succeeded matches ninety-three percent of the payments.",
              "mark": ["index"], "set": {"index": {"hot": 2}}},
             {"say": "For it, PostgreSQL reads the table straight through. For `pending`, at 1 percent, it uses the index.",
              "voice": "For it, Postgres reads the table straight through. For pending, at one percent, it uses the index.",
              "mark": ["book"], "set": {"book": {"all": True}, "index": {"hot": 1}}},
             {"say": "A partial index stores only the rows of its own condition. The index of pending payments was 232 kB, and the index of each payment was 21 MB.",
              "voice": "A partial index stores only the rows of its own condition. The index of pending payments was two hundred thirty-two kilobytes, and the index of each payment was twenty-one megabytes.",
              "mark": ["index"], "set": {"index": {"hot": 1}}, "line": [0, 1, 2, 3], "notes": [["left", "partial index: 232 kB", "mint"]]},
             {"say": "And PostgreSQL does not index a foreign key for you. With no index on `merchant_id`, the delete of a shop scans `payments`.",
              "voice": "And Postgres does not index a foreign key for you. With no index on merchant I D, the delete of a shop scans payments.",
              "mark": ["shops"], "notes": [["right", "a foreign key: no index", "danger"]]},
         ]},
        # ================= how to do it
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "5 of 7 tests fail at first", "Docker must run"],
         "flat": {"code": {"title": "Terminal, from the labs folder", "lines": cut("box0 lab text month day gross",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :sql:test --tests 'sfz.store.l07.*'",
             "merchant_month_index.sql",
             "  ON payments (merchant_id, created_at)",
             "payments_on_day.sql",
             "WHERE created_at >= timestamptz '2026-03-12 00:00+00'",
             "  AND created_at <  timestamptz '2026-03-13 00:00+00'",
             "merchant_gross_index.sql",
             "    INCLUDE (status, amount_minor);",
             "./gradlew :sql:test --tests 'sfz.store.l07.*'",
             "All 7 tests in IndexesTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql to run the boxes by hand.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L to run the boxes by hand.",
              "line": [0, 1]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, 5 of the 7 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, five of the seven tests failed at first.",
              "line": [2]},
             {"say": "In `merchant_month_index.sql`, put the shop first. In `payments_on_day.sql`, write the day as a half-open range on the bare column.",
              "voice": "In the merchant month index file, put the shop first. In the payments on day file, write the day as a half-open range on the bare column.",
              "line": [3, 4, 5, 6, 7]},
             {"say": "In `merchant_gross_index.sql`, add the status and the amount with `INCLUDE`, for an Index Only Scan.",
              "voice": "In the merchant gross index file, add the status and the amount with include, for an index only scan.",
              "line": [8, 9]},
             {"say": "Run the tests again. When all 7 tests pass, each plan reads only a few pages.",
              "voice": "Run the tests again. When all seven tests pass, each plan reads only a few pages.",
              "line": [10, 11]},
         ]},
        # ================= the return
        {"part": 4, "title": "Card 4242 costs 17 pages again",
         "chips": ["`pg_stat_statements`, by `total_exec_time`", "A `Filter` with many removed rows", "Ids sent as `BigDecimal`"],
         "callout": ["warn", "Rule", "Keep the bare column on one side, and send ids with the type of the column."],
         "show": BASE, "set": S(CARD, {"index": {"rows": ["4241", "4242", "4243"], "hot": 1}, "book": {"slips": 8}}),
         "links": {MS: "hide"},
         "code": {"title": "In your service", "lines": cut("text",
             "pg_stat_statements by total_exec_time",
             "EXPLAIN (ANALYZE) on the top query",
             "Rows Removed by Filter",
             "pg_stat_user_indexes",
             "idx_scan = 0")},
         "beats": [
             {"say": "The next morning, the caller asks again for card 4242. Mia reads 3 index pages and 14 table pages: 17 in all.",
              "voice": "The next morning, the caller asks again for card four two four two. Mia reads three index pages and fourteen table pages: seventeen in all.",
              "mark": ["book"], "move": [[MI, "req", 0], [IB, "req", 600], [IB, "back", 1200, "back"], [MI, "back", 1700, "back"]],
              "notes": [["top", "17 pages, not 23,818", "mint"]]},
             {"say": "An index helps only when the query can search it. That needs the right column order, the bare column and the right type.",
              "mark": ["index"]},
             {"say": "In your code, look first at `pg_stat_statements`, sorted by `total_exec_time`. Run `EXPLAIN ANALYZE` on the top query.",
              "voice": "In your code, look first at P G stat statements, sorted by total exec time. Run explain analyze on the top query.",
              "mark": ["mia"], "line": [0, 1], "notes": [["top", "the top query first", "sand"]]},
             {"say": "Look for a `Filter` with many removed rows, and for ids that go out as `BigDecimal`, not `Long`.",
              "voice": "Look for a filter with many removed rows, and for ids that go out as big decimal, not long.",
              "mark": ["book"], "line": [2]},
             {"say": "Last, find indexes with zero scans in `pg_stat_user_indexes`. They only cost writes.",
              "voice": "Last, find indexes with zero scans in P G stat user indexes. They only cost writes.",
              "mark": ["index"], "line": [3, 4], "notes": [["left", "zero scans: only writes", "plain"]]},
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
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code and st.get("code"):
            if len(code["lines"]) > 8 or any(len(l) > 44 for l in code["lines"]):
                bad.append(f"step {s + 1}: code panel over 8 lines or 44 characters")
        if code and not st.get("code"):
            if len(code["lines"]) > 14 or any(len(l) > 60 for l in code["lines"]):
                bad.append(f"step {s + 1}: large code over 14 lines or 60 characters")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"morning", "nothing", "thing", "string", "setting", "pending"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
            for i in bt.get("line", []):
                if not code or i >= len(code["lines"]):
                    bad.append(f"step {s + 1} beat {b + 1}: line {i} out of the panel")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/store-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
