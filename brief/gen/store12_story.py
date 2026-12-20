#!/usr/bin/env python3
"""The story video of store-12, "Materialized views and data cubes": writes content/story/store-12.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/store12_stage.py): the same coffee shop, the same
Anna and Leo, the same whiteboard, shoebox of receipts, till and stopwatch, and it plays alone.

The plan:
- The place: your coffee shop, with a whiteboard by the till for the takings of the day. In the code, each shop of a payments company opens a page with its payments for each day.
- The people: Anna, who runs the coffee shop and keeps the board, and Leo, a customer who brings back a tea.
- The stake: each page load counts the same payments again (all 7,356 pages for shop 42). The stored board is fast, but after one more payment it says 43 when there are 44, and nothing tells the reader.
- Steps 1 to 5 (part 1): the page question reads 7,356 pages in 23.6 to 24.7 ms; CREATE MATERIALIZED VIEW stores 24,000 rows; the question then reads 14 pages in 0.033 ms; a view is a copy, as an index is a copy; one insert, and the view says 43 (staleness).
- Steps 6 to 9 (part 2): a refresh reads all 1,000,001 payments to change one number (181 to 204 ms); the plain refresh holds ACCESS EXCLUSIVE and turns the board to the wall; a sequence diagram of who waits; CONCURRENTLY needs a unique index and took 282 to 292 ms; the usual mistake of a refresh each minute.
- Steps 10 to 14 (part 3): Anna adds each sale (the delta rule of onInsert); a delete subtracts, and an average has no rule of its own; Leo brings back the cheapest tea (the delete problem of MIN, the rescan of onDelete); MinTracker stores more, and joins read the other table; the demo: 1,402 rows against 20,200,500, but a 90% batch costs 35,994 against 2,200.
- Steps 15 and 16 (part 4): Anna's grid with totals on its edges (GROUP BY CUBE, 8 grouping sets, GROUPING bits); 390 cells, each question reads 1 to 4 rows, the SEK total matches, cells multiply (2.9 million) and the cube answers only its dimensions.
- Steps 17 and 18 (part 5): pg_ivm changes the board in the same transaction (9.052 ms against 15.448 ms, a refresh 20.6 s; what it cannot maintain); Snowflake dynamic tables, Databricks, RisingWave and Materialize choose other times, from the docs only.
- Steps 19 and 20: how to do it on your computer; the return.
- The first fix that fails: recount all the receipts (a refresh): all the work for one sale, with the board turned to the wall, or more work with CONCURRENTLY.
- The turn: add each sale and take off each refund (delta rules), so the work follows the change.
- The real thing: the psql boxes (the plans, the build, the stale 43, pg_locks, the error of CONCURRENTLY, the cube levels), onInsert, onDelete and MinTracker of the lab, and the output of ViewDemo, in code panels.
- The cost or the limit: a deleted minimum needs a rescan or more stored state; deltas lose on a 90% batch; a cube grows with each dimension and answers nothing else; pg_ivm makes each write slower; streaming state grows with the data.
- The return: the next morning the board says 44 and nobody waits. In your code, look for each dashboard total: when is it computed, and does the page show the time of the last refresh?
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store12_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
LESSON = json.loads((ROOT / "content/lessons/store-12.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + (c.get("run") or "") + "\n" + t.get("expect", "")


SRC = {
    "sol": (LAB / "solution/kotlin/sfz/store/l12/MaterializedView.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l12/MaterializedViewTest.kt").read_text(),
    "demo": (LAB / "demo/kotlin/sfz/store/l12/demo/ViewDemo.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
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


BX, TB = "bx", "tb"
BASE = ["board", "box", "till", "anna", "watch"]
B43 = {"rows": ["43 pays", "", "", ""], "torn": False}
B44 = {"rows": ["44 pays", "", "", ""], "torn": False}
CUBE = {"rows": ["by day", "by cur", "by kind", "!total"], "torn": False}
START = {"board": B43, "watch": {"value": .1}}
HIDE_T = {TB: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_LOCK = seq(["Refresh", "View", "Reader"], [
    {"from": "Refresh", "to": "View", "label": "REFRESH: AccessExclusiveLock"},
    {"from": "Reader", "to": "View", "label": "SELECT: waits"},
    {"from": "Refresh", "to": "View", "label": "swap in the new file"},
    {"from": "View", "to": "Reader", "label": "rows, after the swap", "kind": "reply"},
    {"from": "Refresh", "to": "View", "label": "CONCURRENTLY: ExclusiveLock"},
    {"from": "Reader", "to": "View", "label": "SELECT: AccessShareLock"},
    {"from": "View", "to": "Reader", "label": "old rows, no wait", "kind": "reply"},
    {"from": "Refresh", "to": "View", "label": "apply the differences"},
], label="A plain refresh makes the reader wait; a concurrent refresh lets the reader through")

STORY = {
    "slug": "store-12", "lesson": "store-12", "section": 0,
    "title": "The whiteboard by the till: materialized views and data cubes",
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
        # ================= part 1: store the answer
        {"part": 0, "title": "Each page load counts the same payments again",
         "chips": ["A page of daily totals", "Shop 42, grouped by day", "The same count at each load"],
         "show": BASE, "set": dict(START, board={"rows": ["", "", "", ""], "torn": False}), "links": HIDE_T,
         "beats": [
             {"say": "Anna runs a coffee shop. At the end of the day, she wants to know the takings: how many sales, and how much.",
              "mark": ["anna"], "notes": [["top", "the takings of the day", "sand"]]},
             {"say": "Each sale leaves a receipt in a shoebox. In the code, the receipts are the table `payments`.",
              "voice": "Each sale leaves a receipt in a shoebox. In the code, the receipts are the table payments.",
              "mark": ["box"], "notes": [["left", "receipts: the table", "sand"]]},
             {"say": "Your payments company has 2,000 shops like Anna's. Each shop opens a page with its payments for each day.",
              "voice": "Your payments company has two thousand shops like Anna's. Each shop opens a page with its payments for each day.",
              "mark": ["box"]},
             {"say": "The page asks PostgreSQL to group the payments of one shop by day. Make a guess: how much of the table does shop 42 read?",
              "voice": "The page asks Postgres to group the payments of one shop by day. Make a guess: how much of the table does shop forty-two read?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "Shop 42 read all 7,356 pages for 500 rows",
         "chips": ["`GROUP BY` day, for one shop", "7,356 pages, 23.6 to 24.7 ms", "Each page load pays again"],
         "show": BASE, "set": dict(START, board={"rows": ["", "", "", ""], "torn": False}), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "FROM payments WHERE merchant_id = 42 ...",
             " GroupAggregate (actual rows=12.00 loops=1)",
             "   Buffers: shared hit=7356",
             "->  Seq Scan on payments ...",
             "Rows Removed by Filter: 999500",
             " Execution Time: 23.668 ms")},
         "beats": [
             {"say": "All of it. The table holds 1,000,000 payments over 2,000 shops and 12 days.",
              "voice": "All of it. The table holds one million payments over two thousand shops and twelve days.",
              "mark": ["box"], "line": [0], "move": [[BX, "heavy", 0]]},
             {"say": "On the test Mac, the question read all 7,356 pages to keep 500 rows.",
              "voice": "On the test Mac, the question read all seven thousand three hundred fifty-six pages to keep five hundred rows.",
              "mark": ["box"], "line": [2, 3, 4], "notes": [["left", "7,356 pages for 500 rows", "danger"]]},
             {"say": "It took 23.6 to 24.7 ms in four runs.",
              "voice": "It took twenty-three point six to twenty-four point seven milliseconds in four runs.",
              "mark": ["watch"], "line": [5], "set": {"watch": {"value": .5}}},
             {"say": "An index on the shop cuts the pages. But the database still counts the same payments at each page load, all day.",
              "mark": ["box"], "move": [[BX, "heavy", 0], [BX, "heavy", 500]], "notes": [["top", "the same count, all day", "danger"]]},
         ]},
        {"part": 0, "title": "Anna writes the answer on the whiteboard",
         "chips": ["`CREATE MATERIALIZED VIEW`", "24,000 rows in 181 to 193 ms", "A copy goes old"],
         "show": BASE, "set": dict(START, board={"rows": ["", "", "", ""], "torn": False}), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "CREATE MATERIALIZED VIEW daily_totals AS",
             "SELECT merchant_id, ...",
             "  count(*) AS n,",
             "  sum(amount_cents) AS sum_cents",
             "FROM payments GROUP BY 1, 2;",
             "CREATE INDEX ON daily_totals (merchant_id);",
             "SELECT 24000",
             "Time: 184.820 ms")},
         "beats": [
             {"say": "So Anna counts one time, and writes the takings on a whiteboard by the till.",
              "mark": ["board"], "move": [[BX, "heavy", 0]], "set": {"board": B43},
              "notes": [["top", "the board: the stored answer", "sand"]]},
             {"say": "In the code, the board is a materialized view: the stored answer to a question that people ask again.",
              "mark": ["board"], "set": {"board": B43}, "line": [0, 1, 2, 3, 4]},
             {"say": "`CREATE MATERIALIZED VIEW` runs the query one time and stores its rows in a real table. You index it like any other table.",
              "voice": "Create materialized view runs the query one time and stores its rows in a real table. You index it like any other table.",
              "mark": ["board"], "set": {"board": B43}, "line": [0, 5]},
             {"say": "The build made 24,000 rows, 2,000 shops times 12 days. It took 181 to 193 ms.",
              "voice": "The build made twenty-four thousand rows, two thousand shops times twelve days. It took one hundred eighty-one to one hundred ninety-three milliseconds.",
              "mark": ["watch"], "set": {"board": B43, "watch": {"value": .7}}, "line": [6, 7],
              "notes": [["right", "24,000 rows", "plain"]]},
             {"say": "A plain view stores nothing. PostgreSQL pastes its query into each statement that uses it.",
              "voice": "A plain view stores nothing. Postgres pastes its query into each statement that uses it.",
              "mark": ["board"], "set": {"board": B43}},
         ]},
        {"part": 0, "title": "The board answers from 14 pages in 0.033 ms",
         "chips": ["An index scan on `daily_totals`", "14 pages, 0.033 ms", "A copy costs work on each change"],
         "show": BASE, "set": START, "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "SELECT day, n, sum_cents FROM daily_totals",
             "  WHERE merchant_id = 42 ORDER BY day;",
             "   Buffers: shared hit=12 read=2",
             "->  Bitmap Heap Scan on daily_totals ...",
             "->  Bitmap Index Scan on ...",
             " Execution Time: 0.033 ms")},
         "beats": [
             {"say": "Now the page asks the board. The same question read 14 pages of the view.",
              "voice": "Now the page asks the board. The same question read fourteen pages of the view.",
              "mark": ["board"], "line": [0, 1, 2], "notes": [["top", "14 pages, not 7,356", "mint"]]},
             {"say": "It took 0.033 ms, not 23.6.",
              "voice": "It took zero point zero three three milliseconds, not twenty-three point six.",
              "mark": ["watch"], "line": [3, 4, 5], "set": {"watch": {"value": .02}}},
             {"say": "A materialized view is a copy, as an index is a copy. An index copies rows in another order.",
              "mark": ["board"]},
             {"say": "A materialized view copies the result of a computation. Both make one kind of read cheap, and both cost work when the data changes.",
              "mark": ["board"], "notes": [["top", "a copy: cheap reads", "plain"]]},
         ]},
        {"part": 0, "title": "One more sale, and the board still says 43",
         "chips": ["`INSERT` one payment for shop 42", "The view says 43, the table has 44", "Nothing says the number is old"],
         "show": BASE, "set": START,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "INSERT INTO payments VALUES (1000001, 42...",
             "SELECT n, sum_cents FROM daily_totals",
             " n  | sum_cents",
             " 43 |   2182133",
             "REFRESH MATERIALIZED VIEW daily_totals;",
             " 44 |   2282033")},
         "beats": [
             {"say": "Then a customer buys a coffee at shop 42 on the first of October. The till adds one payment to the table.",
              "voice": "Then a customer buys a coffee at shop forty-two on the first of October. The till adds one payment to the table.",
              "mark": ["till"], "line": [0], "move": [[TB, "req", 0]]},
             {"say": "Make a guess: what does the board say for that day now?",
              "mark": ["board"]},
             {"say": "It still says 43 payments, not 44. The stored rows are a snapshot of one moment.",
              "voice": "It still says forty-three payments, not forty-four. The stored rows are a snapshot of one moment.",
              "mark": ["board"], "line": [1, 2, 3], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}},
              "notes": [["right", "stale: 43, not 44", "danger"]]},
             {"say": "Nothing tells the reader that the number is old. That is staleness.",
              "mark": ["board"], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}},
              "notes": [["top", "staleness", "sand"]]},
             {"say": "Only `REFRESH MATERIALIZED VIEW` makes it say 44. So when does Anna count again?",
              "voice": "Only refresh materialized view makes it say forty-four. So when does Anna count again?",
              "mark": ["anna"], "line": [4, 5], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}}},
         ]},
        # ================= part 2: a refresh redoes all the work
        {"part": 1, "title": "A recount reads every receipt to change one number",
         "chips": ["`REFRESH MATERIALIZED VIEW`", "181 to 204 ms for one payment", "Cost follows the table, not the change"],
         "show": BASE, "set": dict(START, board={"rows": ["43 pays", "", "", ""], "torn": True}), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1 box2",
             "UPDATE payments SET amount_cents = ...",
             "REFRESH MATERIALIZED VIEW daily_totals;",
             "REFRESH MATERIALIZED VIEW",
             "Time: 182.416 ms")},
         "beats": [
             {"say": "Anna recounts every receipt to rewrite the board. In the code, that is a refresh: it runs the full query again.",
              "mark": ["box"], "move": [[BX, "heavy", 0], [BX, "heavy", 600]], "set": {"board": B44},
              "notes": [["top", "a refresh: the full query", "plain"]]},
             {"say": "For one new payment, the refresh read all 1,000,001 payments and wrote all 24,000 rows.",
              "voice": "For one new payment, the refresh read all one million and one payments and wrote all twenty-four thousand rows.",
              "mark": ["box"], "set": {"board": B44}, "line": [1, 2]},
             {"say": "A plain refresh took 181 to 204 ms in four runs, to change one number.",
              "voice": "A plain refresh took one hundred eighty-one to two hundred four milliseconds in four runs, to change one number.",
              "mark": ["watch"], "set": {"board": B44, "watch": {"value": .6}}, "line": [3],
              "notes": [["right", "181 to 204 ms", "danger"]]},
             {"say": "Refresh each minute, and the database computes the same answer 1,440 times a day.",
              "voice": "Refresh each minute, and the database computes the same answer one thousand four hundred forty times a day.",
              "mark": ["box"], "set": {"board": B44}, "move": [[BX, "heavy", 0], [BX, "heavy", 300], [BX, "heavy", 600]],
              "notes": [["top", "1,440 recounts a day", "danger"]]},
             {"say": "Refresh each night, and the page can be one day old. The cost follows the size of the table, not the size of the change.",
              "mark": ["board"], "set": {"board": {"rows": ["43 pays", "", "", ""], "torn": True}}},
         ]},
        {"part": 1, "title": "During a plain refresh, the board faces the wall",
         "chips": ["`AccessExclusiveLock` on the view", "Read in `pg_locks`", "Each reader waits"],
         "show": BASE, "set": dict(START, board=B44), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "BEGIN;",
             "REFRESH MATERIALIZED VIEW daily_totals;",
             "SELECT mode FROM pg_locks ...",
             " ShareLock",
             " ExclusiveLock",
             " AccessExclusiveLock",
             "ROLLBACK;")},
         "beats": [
             {"say": "A plain refresh builds the new rows in a new file, and then swaps it in.",
              "mark": ["board"], "line": [0, 1], "set": {"board": {"rows": ["", "", "", ""], "torn": False}}},
             {"say": "While it runs, it holds an access exclusive lock on the view, the strongest lock of PostgreSQL.",
              "voice": "While it runs, it holds an access exclusive lock on the view, the strongest lock of Postgres.",
              "mark": ["board"], "line": [2, 3, 4, 5], "set": {"board": {"rows": ["", "", "", ""], "torn": False}},
              "notes": [["top", "AccessExclusiveLock", "danger"]]},
             {"say": "In the coffee shop, Anna turns the board to the wall during the recount. Each `SELECT` on the view waits until the refresh ends.",
              "voice": "In the coffee shop, Anna turns the board to the wall during the recount. Each select on the view waits until the refresh ends.",
              "mark": ["board"], "set": {"board": {"rows": ["", "", "", ""], "torn": False}},
              "notes": [["right", "each reader waits", "danger"]]},
             {"say": "For a view that takes 20 minutes to compute, the page hangs for 20 minutes.",
              "voice": "For a view that takes twenty minutes to compute, the page hangs for twenty minutes.",
              "mark": ["watch"], "set": {"board": {"rows": ["", "", "", ""], "torn": False}, "watch": {"value": .95}}},
         ]},
        {"part": 1, "title": "Readers wait only for a plain refresh",
         "chips": ["`ACCESS EXCLUSIVE` against `EXCLUSIVE`", "A swap, or a list of differences", "The concurrent refresh does more work"],
         "flat": {"svg": SEQ_LOCK},
         "beats": [
             {"say": "Here is the order, from top to bottom. The plain refresh takes the access exclusive lock on the view.",
              "n": 1, "hi": ["m0"]},
             {"say": "A reader sends a select, and it waits. The rows come back only after the swap.",
              "n": 4, "hi": ["m1", "m2", "m3"]},
             {"say": "Refresh materialized view concurrently works another way. It computes the full new result into a temporary table first.",
              "n": 5, "hi": ["m4"]},
             {"say": "It holds only an exclusive lock, which lets the access share lock of each reader through. The reader gets the old rows.",
              "n": 7, "hi": ["m5", "m6"]},
             {"say": "Then it compares the new rows with the current rows, and it applies only the differences.",
              "n": 8, "hi": ["m7"]},
         ]},
        {"part": 1, "title": "CONCURRENTLY needs a unique index and costs more",
         "chips": ["A unique index on the view", "282 to 292 ms, against 181 to 204", "A refresh each minute: a frozen page"],
         "show": BASE, "set": dict(START, board=B44), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "REFRESH MATERIALIZED VIEW CONCURRENTLY ...",
             "ERROR:  cannot refresh materialized view ...",
             "HINT:  Create a unique index with no...",
             "CREATE UNIQUE INDEX daily_totals_key",
             "  ON daily_totals (merchant_id, day);",
             " AccessShareLock",
             " ExclusiveLock",
             "Time: 282.182 ms")},
         "beats": [
             {"say": "To match old rows with new rows, a concurrent refresh needs a unique index on the view. Without one, PostgreSQL refuses.",
              "voice": "To match old rows with new rows, a concurrent refresh needs a unique index on the view. Without one, Postgres refuses.",
              "mark": ["board"], "line": [0, 1, 2], "notes": [["top", "no unique index: an error", "danger"]]},
             {"say": "With the index on shop and day, it works, and the readers hold only an access share lock.",
              "mark": ["board"], "line": [3, 4, 5, 6], "notes": [["top", "readers do not wait", "mint"]]},
             {"say": "Make a guess: with one payment changed, which refresh is faster?",
              "mark": ["watch"]},
             {"say": "The concurrent refresh took 282 to 292 ms. The plain refresh took 181 to 204, because it does no comparison.",
              "voice": "The concurrent refresh took two hundred eighty-two to two hundred ninety-two milliseconds. The plain refresh took one hundred eighty-one to two hundred four, because it does no comparison.",
              "mark": ["watch"], "line": [7], "set": {"watch": {"value": .8}}, "notes": [["right", "282 to 292 ms", "plain"]]},
             {"say": "The usual mistake is a refresh more often after each complaint. A plain refresh each minute of a 40-second query leaves the page frozen most of the time.",
              "voice": "The usual mistake is a refresh more often after each complaint. A plain refresh each minute of a forty-second query leaves the page frozen most of the time.",
              "mark": ["board"], "set": {"board": {"rows": ["", "", "", ""], "torn": False}},
              "notes": [["top", "more refreshes: a frozen page", "danger"]]},
         ]},
        # ================= part 3: delta rules, and the delete of a minimum
        {"part": 2, "title": "Anna adds each sale to the board",
         "chips": ["A delta rule for each insert", "Count + 1, sum + amount", "A deleted minimum breaks the rule"],
         "show": BASE, "set": dict(START, board=B44),
         "code": {"title": "MaterializedView.kt", "lines": cut("sol",
             "fun onInsert(p: Payment) {",
             "  val t = rows[p.merchant]",
             "  rows[p.merchant] = if (t == null) ...",
             "  else Totals(p.merchant, t.count + 1,",
             "    t.sumCents + p.amountCents,",
             "    minOf(t.minCents, p.amountCents))",
             "  work.viewRowsWritten++",
             "}")},
         "beats": [
             {"say": "So Anna stops the recounts. When a sale comes in, she adds it to the board and reads no receipt.",
              "mark": ["till"], "move": [[TB, "req", 0], [TB, "req", 700]], "set": {"board": {"rows": ["45 pays", "", "", ""]}},
              "notes": [["right", "one sale: one edit", "mint"]]},
             {"say": "Take a view with the count, the sum and the smallest amount of each shop. A new payment changes only the row of its shop.",
              "mark": ["board"], "set": {"board": {"rows": ["45 pays", "", "", ""]}}, "line": [0, 1]},
             {"say": "The count goes up by one, and the sum goes up by the amount.",
              "mark": ["board"], "set": {"board": {"rows": ["45 pays", "", "", ""]}}, "line": [3, 4],
              "notes": [["top", "plus 1, plus the amount", "mint"]]},
             {"say": "The minimum becomes the smaller of the old minimum and the amount.",
              "mark": ["board"], "set": {"board": {"rows": ["45 pays", "", "", ""]}}, "line": [5]},
             {"say": "In the code, that is a delta rule: a change of the input becomes a change of the view. Incremental view maintenance uses one for each step.",
              "mark": ["board"], "set": {"board": {"rows": ["45 pays", "", "", ""]}}, "line": [6],
              "notes": [["top", "delta rules: the work follows", "sand"]]},
         ]},
        {"part": 2, "title": "A refund subtracts, and an average has no rule",
         "chips": ["Count - 1, sum - amount", "Store sum and count, divide on read", "The last payment removes the row"],
         "show": BASE, "set": dict(START, board={"rows": ["45 pays", "", "", ""], "torn": False}),
         "code": {"title": "MaterializedView.kt", "lines": cut("sol",
             "data class Totals(val merchant: String, ...",
             "  val avgCents: Double get() =",
             "    sumCents.toDouble() / count",
             "fun onDelete(p: Payment) {",
             "  if (t.count == 1L) {",
             "    rows -= p.merchant",
             "    return",
             "  }")},
         "beats": [
             {"say": "A refund is a delete. It mirrors an insert for count and sum: minus one, and minus the amount.",
              "mark": ["till"], "move": [[TB, "req", 0]], "set": {"board": B44}, "notes": [["right", "minus 1, minus the amount", "mint"]]},
             {"say": "When the count of a shop reaches zero, its row leaves the view.",
              "mark": ["board"], "set": {"board": B44}, "line": [3, 4, 5, 6, 7]},
             {"say": "An average has no delta rule of its own. One value cannot come out of an average without the count.",
              "mark": ["board"], "set": {"board": B44}, "notes": [["top", "no rule for an average", "danger"]]},
             {"say": "So a maintained view stores the sum and the count, and divides on read. In the lab, `avgCents` does that.",
              "voice": "So a maintained view stores the sum and the count, and divides on read. In the lab, average cents does that.",
              "mark": ["board"], "set": {"board": B44}, "line": [0, 1, 2]},
         ]},
        {"part": 2, "title": "Leo brings back the cheapest tea",
         "chips": ["A delete of the minimum", "Read the shop's rows again", "The board never kept the next one"],
         "show": BASE + ["leo"], "set": dict(START, board={"rows": ["44 pays", "min 1.20", "", ""], "torn": False}),
         "code": {"title": "MaterializedView.kt", "lines": cut("sol test",
             "var min = t.minCents",
             "if (p.amountCents == t.minCents) {",
             "  minRescans++",
             "  min = table.rowsOf(p.merchant, work)",
             "    .minOf { it.amountCents }",
             "}",
             "assertThat(view.minRescans).isEqualTo(1)")},
         "beats": [
             {"say": "Anna adds a line to the board: cheapest sale today, 1.20. A new sale only compares with it.",
              "voice": "Anna adds a line to the board: cheapest sale today, one point two zero. A new sale only compares with it.",
              "mark": ["board"], "notes": [["top", "cheapest sale: 1.20", "sand"]]},
             {"say": "A refund above the minimum leaves the minimum. Then Leo brings back that tea, the cheapest sale.",
              "mark": ["leo"], "move": [[TB, "req", 0]], "notes": [["left", "the minimum leaves", "danger"]]},
             {"say": "The count and the sum are easy to fix. The minimum is not, because the board never kept the second cheapest sale.",
              "mark": ["board"], "set": {"board": {"rows": ["43 pays", "min ?", "", ""], "torn": True}}, "line": [0, 1]},
             {"say": "That is the delete problem of the minimum. One way out: read the other receipts of that shop again.",
              "mark": ["box"], "move": [[BX, "heavy", 0]], "set": {"board": {"rows": ["43 pays", "min ?", "", ""], "torn": True}},
              "notes": [["left", "read the shop again", "plain"]]},
             {"say": "In the lab, `onDelete` reads the other rows of the shop through an index, and counts one rescan.",
              "voice": "In the lab, on delete reads the other rows of the shop through an index, and counts one rescan.",
              "mark": ["box"], "line": [2, 3, 4, 6], "set": {"board": {"rows": ["43 pays", "min ok", "", ""], "torn": False}}},
         ]},
        {"part": 2, "title": "Store more, and a delete never reads the table",
         "chips": ["`MinTracker`: each amount and its count", "pg_ivm rescans; streams store state", "Joins read the other table"],
         "show": BASE, "set": dict(START, board={"rows": ["43 pays", "min ok", "", ""], "torn": False}),
         "code": {"title": "MaterializedView.kt", "lines": cut("sol",
             "private val counts = TreeMap<Long, Int>()",
             "...counts.firstKey()",
             "fun add(v: Long) {",
             "  counts.merge(v, 1, Int::plus)",
             "fun remove(v: Long) {",
             "  if (n == 1) counts.remove(v)",
             "  else counts[v] = n - 1")},
         "beats": [
             {"say": "The rescan is what pg_ivm, an extension for PostgreSQL, does.",
              "voice": "The rescan is what P G I V M, an extension for Postgres, does.",
              "mark": ["box"], "notes": [["left", "pg_ivm: a rescan", "plain"]]},
             {"say": "The other way out is to store more: each amount of each shop, sorted, with its count. Streaming databases take this way.",
              "mark": ["board"], "notes": [["top", "store each amount", "sand"]]},
             {"say": "In the lab, `MinTracker` keeps a sorted map from each amount to its count. The minimum is the first key.",
              "voice": "In the lab, the min tracker keeps a sorted map from each amount to its count. The minimum is the first key.",
              "mark": ["board"], "line": [0, 1, 2, 3]},
             {"say": "A delete takes one off the count, or removes the key. The next smallest amount is still there.",
              "mark": ["board"], "line": [4, 5, 6]},
             {"say": "Joins are harder. In a view over payments and shops, a new payment needs its shop row from the other table.",
              "mark": ["till"], "notes": [["right", "a join reads more", "danger"]]},
         ]},
        {"part": 2, "title": "Deltas win small, and lose on a big batch",
         "chips": ["`ViewDemo` counts rows touched", "1,402 rows against 20,200,500", "A 90% batch: 35,994 against 2,200"],
         "show": BASE, "set": dict(START, board=B44),
         "code": {"title": "Output of ViewDemo", "lines": cut("box3",
             "base table: 20,000 payments ...",
             "1,000 changes: 500 inserts, 500 deletes, ...",
             "incremental touched 1,402 rows: ...",
             "...of the recompute's 20,200,500",
             "a batch deleting 18,000 payments ...",
             "...35,994 rows touched (498 min rescans)",
             "one full recompute afterwards: ...",
             "...2,200 rows touched")},
         "beats": [
             {"say": "The lab demo counts rows touched, so its numbers are the same on each computer. It applies 1,000 changes to 20,000 payments.",
              "voice": "The lab demo counts rows touched, so its numbers are the same on each computer. It applies one thousand changes to twenty thousand payments.",
              "mark": ["till"], "line": [0, 1], "move": [[TB, "req", 0], [TB, "req", 400], [TB, "req", 800]]},
             {"say": "As deltas, the changes cost 1,402 rows. A full refresh after each change cost 20,200,500.",
              "voice": "As deltas, the changes cost one thousand four hundred two rows. A full refresh after each change cost about twenty million two hundred thousand.",
              "mark": ["board"], "line": [2, 3], "notes": [["top", "1,402 against 20,200,500", "mint"]]},
             {"say": "Now make a guess: one batch deletes 90% of the table. Which way wins?",
              "voice": "Now make a guess: one batch deletes ninety percent of the table. Which way wins?",
              "mark": ["box"], "line": [4]},
             {"say": "The deltas cost 35,994 rows, with 498 rescans of a minimum. The minimum of each shop leaves again and again.",
              "voice": "The deltas cost thirty-five thousand nine hundred ninety-four rows, with four hundred ninety-eight rescans of a minimum. The minimum of each shop leaves again and again.",
              "mark": ["box"], "line": [5], "move": [[BX, "heavy", 0], [BX, "heavy", 300], [BX, "heavy", 600]],
              "notes": [["top", "deltas: 35,994 rows", "danger"]]},
             {"say": "One full refresh at the end cost 2,200 rows. So deltas do not always win.",
              "voice": "One full refresh at the end cost two thousand two hundred rows. So deltas do not always win.",
              "mark": ["board"], "line": [6, 7], "notes": [["top", "one refresh: 2,200 rows", "mint"]]},
         ]},
        # ================= part 4: data cubes
        {"part": 3, "title": "Anna's grid has a total on each edge",
         "chips": ["`GROUP BY CUBE (day, currency, category)`", "2 x 2 x 2 = 8 grouping sets", "A NULL can hide a total"],
         "show": BASE, "set": dict(START, board=CUBE), "links": HIDE_T,
         "code": {"title": "psql", "lines": cut("box4",
             "CREATE MATERIALIZED VIEW sales_cube AS",
             "SELECT ...",
             "  count(*) AS n, sum(amount_cents) ...",
             "FROM payments",
             "GROUP BY CUBE (1, 2, 3);",
             "SELECT g, count(*) AS cells FROM sales_cube",
             "(g is a bitmask: 4 = day rolled up,...",
             "...2 = currency, 1 = category)")},
         "beats": [
             {"say": "Now the shops want totals by day, by currency and by kind of shop. Each of these columns is a dimension.",
              "mark": ["board"], "notes": [["top", "dimensions: day, currency, kind", "sand"]]},
             {"say": "Anna draws a grid by day and currency. She adds a total for each currency, a total for each day, and the grand total in the corner.",
              "mark": ["board"], "notes": [["top", "a grid, totals on edges", "sand"]]},
             {"say": "In the code, that grid is a data cube. SQL writes it as `GROUP BY CUBE`, and a materialized view stores it.",
              "voice": "In the code, that grid is a data cube. S Q L writes it as group by cube, and a materialized view stores it.",
              "mark": ["board"], "line": [0, 1, 2, 3, 4]},
             {"say": "Three columns give 2 times 2 times 2 grouping sets: 8, from all three down to the grand total.",
              "voice": "Three columns give two times two times two grouping sets: eight, from all three down to the grand total.",
              "mark": ["board"], "line": [4], "notes": [["right", "8 grouping sets", "plain"]]},
             {"say": "A column that a set adds up shows as NULL. The `GROUPING` function gives bits that say which columns are added up.",
              "voice": "A column that a set adds up shows as null. The grouping function gives bits that say which columns are added up.",
              "mark": ["board"], "line": [5, 6, 7]},
         ]},
        {"part": 3, "title": "The cube held 390 cells, and grows fast",
         "chips": ["240 base cells and 150 totals", "Each question reads 1 to 4 rows", "Up to 2.9 million base cells"],
         "show": BASE, "set": dict(START, board=CUBE), "links": HIDE_T,
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             " g | cells",
             " 0 |   240",
             " 1 |    48",
             " 2 |    60",
             " 4 |    20",
             " 7 |     1",
             " SEK      |  8333300000",
             " 8333300000")},
         "beats": [
             {"say": "On the test Mac, the cube made 390 rows from the million payments.",
              "voice": "On the test Mac, the cube made three hundred ninety rows from the million payments.",
              "mark": ["board"], "notes": [["top", "390 cells", "plain"]]},
             {"say": "Level zero has 240 base cells: 12 days times 4 currencies times 5 kinds of shop. The other 150 cells are totals.",
              "voice": "Level zero has two hundred forty base cells: twelve days times four currencies times five kinds of shop. The other one hundred fifty cells are totals.",
              "mark": ["board"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Each grouped question reads 1 to 4 rows. The SEK total of the cube matches a scan of the table.",
              "voice": "Each grouped question reads one to four rows. The Swedish krona total of the cube matches a scan of the table.",
              "mark": ["board"], "line": [6, 7], "notes": [["top", "the totals match the scan", "mint"]]},
             {"say": "But cells multiply. 365 days, 2,000 shops and 4 currencies give up to 2.9 million base cells.",
              "voice": "But cells multiply. Three hundred sixty-five days, two thousand shops and four currencies give up to two point nine million base cells.",
              "mark": ["board"], "notes": [["right", "up to 2.9 million cells", "danger"]]},
             {"say": "A cube answers only questions about its dimensions, so warehouses keep the raw rows too. And one new sale changes a cell at each of the 8 levels.",
              "voice": "A cube answers only questions about its dimensions, so warehouses keep the raw rows too. And one new sale changes a cell at each of the eight levels.",
              "mark": ["till"], "links": {TB: "solid"}, "move": [[TB, "req", 0]]},
         ]},
        # ================= part 5: who keeps views fresh
        {"part": 4, "title": "pg_ivm edits the board inside each sale",
         "chips": ["`pgivm.create_immv`", "An update: 15.448 ms, not 9.052", "Each write pays for the view"],
         "show": BASE, "set": dict(START, board=B43),
         "code": {"title": "pg_ivm README, from the docs", "lines": cut("text",
             "pgivm.create_immv('name', 'SELECT ...')",
             "...plain materialized view: 9.052 ms.",
             "...maintains itself: 15.448 ms.",
             "REFRESH MATERIALIZED VIEW: 20,575.721 ms")},
         "beats": [
             {"say": "Who keeps the board fresh in real products? This part has no run: each fact comes from the docs of the product.",
              "mark": ["anna"], "notes": [["top", "from the docs, no run", "plain"]]},
             {"say": "PostgreSQL 18 only computes the full answer again. The extension pg_ivm adds views that maintain themselves.",
              "voice": "Postgres eighteen only computes the full answer again. The extension P G I V M adds views that maintain themselves.",
              "mark": ["board"], "line": [0]},
             {"say": "Triggers apply the deltas in the same transaction as each sale. So the board is never stale.",
              "mark": ["till"], "move": [[TB, "req", 0]], "set": {"board": B44}, "notes": [["right", "never stale", "mint"]]},
             {"say": "Each write pays for it. On ten million rows, an update took 15.448 ms, not 9.052.",
              "voice": "Each write pays for it. On ten million rows, an update took fifteen point four four eight milliseconds, not nine point zero five two.",
              "mark": ["watch"], "set": {"board": B44, "watch": {"value": .3}}, "line": [1, 2]},
             {"say": "A full refresh there took about 20.6 seconds. pg_ivm cannot maintain window functions, `HAVING`, `ORDER BY` or `UNION`.",
              "voice": "A full refresh there took about twenty point six seconds. The extension cannot maintain window functions, having, order by or union.",
              "mark": ["board"], "set": {"board": B44}, "line": [3], "notes": [["top", "not each query", "danger"]]},
         ]},
        {"part": 4, "title": "Warehouses refresh on a schedule; streams keep state",
         "chips": ["Snowflake dynamic tables", "INCREMENTAL, FULL, ADAPTIVE, AUTO", "Streaming state grows with the data"],
         "show": BASE, "set": dict(START, board=B44),
         "beats": [
             {"say": "Cloud warehouses maintain views on a schedule. A Snowflake dynamic table is a query plus a target lag, which controls how often it refreshes.",
              "mark": ["board"], "notes": [["top", "a target lag", "plain"]]},
             {"say": "Its modes are incremental, full, adaptive and auto. Auto, the default, picks one time, at creation, and does not look again.",
              "mark": ["board"], "notes": [["top", "AUTO picks one time", "danger"]]},
             {"say": "The docs warn that incremental can be slower than full when a large part of the data changes. That is the crossover of the big batch.",
              "mark": ["box"], "move": [[BX, "heavy", 0]]},
             {"say": "Databricks refreshes incrementally only on serverless compute. A cost analysis picks the cheaper way for each refresh.",
              "mark": ["board"]},
             {"say": "Streaming databases such as RisingWave and Materialize keep their views current as data arrives. To keep a minimum or a join, they keep state that grows with the data.",
              "mark": ["till"], "move": [[TB, "req", 0], [TB, "req", 400]], "notes": [["right", "state grows", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["JDK 21, Gradle and Docker", "10 tests fail, then pass", "The psql boxes need Docker"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text box3",
             "cd labs",
             "./gradlew :internals:test --tests 'sfz.store.l12.*'",
             "On the test Mac, all 10 tests failed.",
             "internals/src/main/kotlin/sfz/store/l12/MaterializedView.kt",
             "All 10 tests in MaterializedViewTest pass.",
             "./gradlew :internals:demo",
             "  -Pmain=sfz.store.l12.demo.ViewDemoKt",
             "incremental touched 1,402 rows: ...",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "docker compose -f env/postgres.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the lab tests with Gradle, with no Docker.",
              "voice": "Now do it on your own computer. From the labs folder, run the lab tests with Gradle, with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 10 tests failed at first.",
              "voice": "On the test Mac, all ten tests failed at first.",
              "line": [2]},
             {"say": "In `MaterializedView.kt`, write `fullRecompute`, then `onInsert` and `onDelete`, then `MinTracker`. Run the tests until all 10 pass.",
              "voice": "In materialized view dot K T, write full recompute, then on insert and on delete, then the min tracker. Run the tests until all ten pass.",
              "line": [3, 4]},
             {"say": "Then run the demo task with `ViewDemo`, and read the rows that each way touched.",
              "voice": "Then run the demo task with the view demo, and read the rows that each way touched.",
              "line": [5, 6, 7]},
             {"say": "For the psql boxes, start PostgreSQL with Docker and open psql. At the end, stop the database and delete its data.",
              "voice": "For the P S Q L boxes, start Postgres with Docker and open P S Q L. At the end, stop the database and delete its data.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "The next morning, the board says 44",
         "chips": ["A refresh, or deltas", "Store sum and count", "An old number with no time on it"],
         "show": BASE, "set": dict(START, board=B43),
         "beats": [
             {"say": "The next morning, a customer pays at the till, and the board changes with the sale. It says 44, and nobody waits.",
              "voice": "The next morning, a customer pays at the till, and the board changes with the sale. It says forty-four, and nobody waits.",
              "mark": ["board"], "move": [[TB, "req", 0]], "set": {"board": B44}, "notes": [["top", "44, and nobody waits", "mint"]]},
             {"say": "In PostgreSQL, a nightly or hourly refresh with `CONCURRENTLY` is the usual start.",
              "voice": "In Postgres, a nightly or hourly refresh with concurrently is the usual start.",
              "mark": ["box"], "set": {"board": B44}},
             {"say": "For totals that must be current, look at pg_ivm, or at a streaming view.",
              "voice": "For totals that must be current, look at P G I V M, or at a streaming view.",
              "mark": ["till"], "set": {"board": B44}},
             {"say": "In your code, look for each dashboard total. When is it computed, and does it store sum and count, not an average?",
              "mark": ["board"], "set": {"board": B44}, "notes": [["top", "when is each total computed?", "sand"]]},
             {"say": "Show the time of the last refresh next to the numbers. Then nobody reads an old 43 as today.",
              "voice": "Show the time of the last refresh next to the numbers. Then nobody reads an old forty-three as today.",
              "mark": ["anna"], "set": {"board": B44}, "notes": [["top", "show the refresh time", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "strings", "setting", "encoding", "encodings", "bit-packing",
          "packing", "pruning", "clustering", "something", "during", "streaming", "grouping", "having"}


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
    out = ROOT / "content/story/store-12.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
