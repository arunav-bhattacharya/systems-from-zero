#!/usr/bin/env python3
"""The story video of sql-08, "LATERAL joins, top N per group and keyset pagination": writes content/story/sql-08.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/sql08_stage.py): the same shoe boxes of
paper receipts, one for each shop, the same long box of all payments with its bookmark, the same pile of the big sort,
Leo and Ivy, and it plays alone.

The plan:
- The place: the support office of your payment company. Ivy keeps the payments as paper receipts in shoe boxes, one box for each shop, with no number on any receipt. Leo builds the support screens and asks Ivy for receipts.
- The people: Leo (the support app) and Ivy (the database).
- The stake: the payments screen gets slower with each page, and the nightly export copies a payment twice or misses one, with no error. First, a shop screen must show each shop with its three largest payments.
- Steps 1 to 4 (part 1): the scene and the stake; a small query in FROM cannot see the shop (the HINT names LATERAL); CROSS JOIN LATERAL runs the subquery once for each shop: 18 rows for 6 shops; LEFT JOIN LATERAL ... ON true keeps all 8; a function in FROM gives 5 fraud rules.
- Steps 5 to 7 (part 2): three ways to the top N (the window, LATERAL with LIMIT, DISTINCT ON); Metro's tie at 2.75: row_number keeps 32, 4 and 9 and drops 26, rank and WITH TIES keep 4; DISTINCT ON starts from the payments and gives 6 rows, not 8.
- Steps 8 to 11 (part 3): the window sorts 930,826 payments (405 to 556 ms, 31000 kB on disk); LATERAL with no index reads the full table for each shop (73 ms each, 3 to 4.5 minutes for all); an index on the order of the subquery: rows=3.00 loops=2500, 102, 56 and 17 ms; the same index makes the window slower (2.0 to 2.7 s); the rule.
- Steps 12 and 13 (part 4): OFFSET 100000 reads 100,020 entries (2,865 buffers, 20 to 26 ms; page 45,001: 299 to 318 ms); a new payment shifts the pages, and page 2 shows payment 33 again.
- Steps 14 to 16 (part 5): a bookmark after the last receipt: the row comparison (created_at, payment_id) < (...); the plan: an Index Cond, 5 buffers, 0.02 to 0.09 ms, and the OR form as a Filter, 2,865 buffers; a sequence diagram of two pages; the three details and the cost: no page numbers.
- Step 17: how to do it on your computer (Docker, psql, the lab: 6 tests fail, then all 6 pass).
- Step 18: the return.
- The first fix that fails: a small query in FROM that cannot see the shop; a CROSS JOIN that drops the empty boxes; later, OFFSET, which counts each receipt that it skips and shifts when a receipt comes in.
- The turn: LATERAL opens one box for each shop, and a box kept sorted by amount (an index) gives the top three at the front. For the pages, a bookmark after the last receipt shown: the next page starts at the bookmark.
- The real thing: the psql boxes of the lesson and their measured output (the HINT, the 18 and 8 rows, the ranking columns, the EXPLAIN ANALYZE plans on the large data set), the lab cursor and the JUnit result, in code panels and large code steps.
- The cost or the limit: the same index slows the window; row_number breaks a tie by chance and nothing warns; a cursor cannot jump to page 4,000; created_at alone skips the rows that tie with the cursor.
- The return: page 5,001 costs what page 1 costs, and no payment shows two times. In your code, look for each list endpoint that turns a page number into OFFSET, and for a cursor on the time alone.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql08_stage import STAGE, L_B, B_I, L_A, A_I, SHOP, ALL, hide   # noqa: E402
from flat import seq                                                 # noqa: E402

RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s08")
LESSON = json.loads((ROOT / "content/lessons/sql-08.json").read_text())
LAB = ROOT / "labs/sql/src/main/resources/sfz/sql/l08"


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
    "lab": "\n".join(f.read_text() for f in sorted(LAB.glob("*.sql"))),
    "xml": (ROOT / "labs/sql/build/test-results/solutionTest/TEST-sfz.sql.l08.LateralAndPagingTest.xml").read_text(),
}
if RUN.exists():   # the raw measured output of the lesson
    for f in RUN.glob("*.out"):
        SRC["run_" + f.stem.replace(".", "_")] = f.read_text()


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


SAY = [("PostgreSQL", "Postgres"), ("psql", "P S Q L"), ("EXPLAIN ANALYZE", "explain analyze"),
       ("LEFT JOIN LATERAL", "left join lateral"), ("CROSS JOIN LATERAL", "cross join lateral"),
       ("LEFT JOIN", "left join"), ("CROSS JOIN", "cross join"), ("LATERAL", "lateral"), ("ON true", "on true"),
       ("DISTINCT ON", "distinct on"), ("WITH TIES", "with ties"), ("FETCH FIRST", "fetch first"),
       ("PARTITION BY", "partition by"), ("ORDER BY", "order by"), ("GROUP BY", "group by"), ("OVER", "over"),
       ("OFFSET", "offset"), ("LIMIT", "limit"), ("WHERE", "where"), ("FROM", "from"), ("SELECT", "select"),
       ("NULL", "null"), ("SQL", "S Q L"), ("API", "A P I"), ("OR", "or"), ("ROWS", "rows"),
       ("row_number", "row number"), ("rank()", "rank"), ("created_at", "created at"), ("payment_id", "payment id"),
       ("merchant_id", "merchant id"), ("amount_minor", "amount minor")]


def voiced(t):
    t = re.sub(r"`([^`]*)`", r"\1", t)
    for a, b in SAY:
        t = re.sub(r"(?<![\w@])" + re.escape(a) + r"(?![\w])", b, t)
    return re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)


BOXES = ["box3", "box4", "box6", "leo", "ivy"]
PAGES = ["all", "leo", "ivy"]
B0 = {"box3": {"read": 0}, "box4": {"read": 0}, "box6": {"read": 0}}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_PAGES = seq(["Leo, support app", "Ivy, the database"], [
    {"from": "Leo, support app", "to": "Ivy, the database", "label": "page 1: ORDER BY created_at DESC, payment_id DESC"},
    {"from": "Ivy, the database", "to": "Leo, support app", "label": "20 rows; the last row is the cursor", "kind": "reply"},
    {"from": "Leo, support app", "to": "Leo, support app", "label": "keep (created_at, payment_id)"},
    {"from": "Leo, support app", "to": "Ivy, the database", "label": "next: WHERE (created_at, payment_id) < cursor"},
    {"from": "Ivy, the database", "to": "Ivy, the database", "label": "one seek"},
    {"from": "Ivy, the database", "to": "Leo, support app", "label": "the next 20 rows", "kind": "reply"},
], label="Keyset pagination: the last row of a page is the cursor, and the next page starts with one index seek")

STORY = {
    "slug": "sql-08", "lesson": "sql-08", "section": 0,
    "title": "One box for each shop, and a bookmark for the next page",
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
        # ================= part 1: LATERAL runs a subquery once for each row
        {"part": 0, "title": "Leo needs the top three of each shop",
         "chips": ["One box of receipts for each shop", "The three largest payments", "A slow screen, and a broken export"],
         "show": BOXES, "links": hide(ALL), "set": B0,
         "beats": [
             {"say": "Leo builds the support screens of your payment company. Ivy keeps the payments as paper receipts in shoe boxes, one box for each shop.",
              "mark": ["ivy"], "notes": [["top", "one box for each shop", "sand"]]},
             {"say": "No receipt has a number. And Leo has two problems.",
              "mark": ["box4"]},
             {"say": "The payments screen gets slower with each page. And the nightly export copies a payment two times, or misses one, with no error.",
              "mark": ["leo"], "notes": [["left", "slower with each page", "danger"]]},
             {"say": "But first, a shop screen: each shop with its three largest payments.",
              "mark": ["leo"], "move": [[L_B, "req", 0]], "notes": [["right", "three largest of each shop", "plain"]]},
             {"say": "In the code, each receipt is a row of `payments`, and each box is the rows of one merchant.",
              "mark": ["box4"]},
         ]},
        {"part": 0, "title": "A query in FROM cannot see the shop",
         "chips": ["A subquery in `FROM`", "invalid reference to FROM-clause entry", "The HINT names LATERAL"],
         "show": BOXES, "links": hide(ALL), "set": B0,
         "code": {"title": "psql, database course", "lines": cut("box1 run_try0",
             "CROSS JOIN (SELECT payment_id, amount_minor",
             "  WHERE p.merchant_id = m.merchant_id ...",
             "  LIMIT 3) AS t;",
             "ERROR:  invalid reference to FROM-clause",
             "  entry for table \"m\"",
             "HINT:  To reference that table, you must",
             "  mark this subquery with LATERAL.")},
         "beats": [
             {"say": "Leo first puts a small query in FROM. It asks for the three largest payments of shop `m`.",
              "voice": "Leo first puts a small query in from. It asks for the three largest payments of shop M.",
              "mark": ["leo"], "move": [[L_B, "req", 0]], "line": [0, 1, 2]},
             {"say": "On the test Mac, PostgreSQL 18.7 rejected it. The query cannot see the shop.",
              "voice": "On the test Mac, Postgres eighteen point seven rejected it. The query cannot see the shop.",
              "mark": ["box4"], "line": [3, 4], "notes": [["left", "invalid reference: m", "danger"]]},
             {"say": "Without LATERAL, each subquery in FROM is evaluated on its own. So it cannot see `m`.",
              "voice": "Without lateral, each subquery in from is evaluated on its own. So it cannot see M.",
              "mark": ["box4"]},
             {"say": "A subquery in the SELECT list can see `m`, but it must return one value. With three payments, it failed too.",
              "voice": "A subquery in the select list can see M, but it must return one value. With three payments, it failed too.",
              "mark": ["box4"]},
             {"say": "The HINT names the fix: mark the subquery with LATERAL.",
              "voice": "The hint names the fix: mark the subquery with lateral.",
              "mark": ["ivy"], "line": [5, 6], "notes": [["right", "HINT: use LATERAL", "mint"]]},
         ]},
        {"part": 0, "title": "LATERAL opens one box for each shop",
         "chips": ["`CROSS JOIN LATERAL (...)`", "18 rows for 6 shops", "CROSS JOIN drops the empty boxes"],
         "show": BOXES, "links": hide(ALL), "set": B0,
         "code": {"title": "psql, database course", "lines": cut("box1 run_try0",
             "CROSS JOIN LATERAL (SELECT payment_id, ...",
             "  FROM payments p",
             "  WHERE p.merchant_id = m.merchant_id ...",
             "  ORDER BY amount_minor DESC, payment_id",
             "  LIMIT 3) AS t",
             "(18 rows)")},
         "beats": [
             {"say": "Leo writes CROSS JOIN LATERAL. Now, for each shop, PostgreSQL runs the subquery with the id of that shop.",
              "mark": ["leo"], "move": [[L_B, "req", 0]], "line": [0, 1, 2]},
             {"say": "Ivy opens one box at a time and takes the three largest receipts. Then PostgreSQL joins the shop to the rows that come back.",
              "mark": ["ivy"], "line": [3, 4], "set": {"box3": {"read": 3}, "box4": {"read": 3}},
              "move": [[B_I, "back", 0, "back"], [L_B, "back", 700, "back"]], "notes": [["right", "one run for each shop", "mint"]]},
             {"say": "This is the correlated subquery of lesson five, but in FROM. So it can return many rows and many columns.",
              "voice": "This is the correlated subquery of lesson five, but in from. So it can return many rows and many columns.",
              "mark": ["box4"]},
             {"say": "On the test Mac, the query returned 18 rows for 6 shops.",
              "voice": "On the test Mac, the query returned eighteen rows for six shops.",
              "mark": ["leo"], "line": [5]},
             {"say": "Paper Lantern Books and Sunrise Grocers were not in the result. Their boxes are empty, and a CROSS JOIN drops a row with no partner.",
              "mark": ["box6"], "notes": [["left", "two shops are gone", "danger"]]},
         ]},
        {"part": 0, "title": "LEFT JOIN LATERAL keeps the empty boxes",
         "chips": ["`LEFT JOIN LATERAL (...) AS t ON true`", "8 rows, 2 with NULL", "ON true: the subquery matched"],
         "show": BOXES, "links": hide(ALL), "set": dict(B0, box3={"read": 1}, box4={"read": 1}),
         "code": {"title": "psql, database course", "lines": cut("box1 run_try0",
             "LEFT JOIN LATERAL (SELECT payment_id, ...",
             "  LIMIT 1) AS t ON true",
             "  merchant_id |        name         | ...",
             "            5 | Harbor Hotel        | ...",
             "            6 | Paper Lantern Books |",
             "            7 | Quick Bite          | ...",
             "            8 | Sunrise Grocers     |",
             "(8 rows)")},
         "beats": [
             {"say": "So Leo writes LEFT JOIN LATERAL, with `ON true` at the end.",
              "mark": ["leo"], "line": [0, 1]},
             {"say": "LEFT JOIN needs an ON. The subquery already found the rows of the shop, so the condition is just true.",
              "mark": ["box4"], "line": [1]},
             {"say": "On the test Mac, the LEFT JOIN with `LIMIT 1` gave 8 rows. Two of them had NULL payment columns.",
              "voice": "On the test Mac, the left join with limit one gave eight rows. Two of them had null payment columns.",
              "mark": ["box6"], "line": [4, 6, 7], "notes": [["right", "8 rows, 2 with NULL", "mint"]]},
             {"say": "A function in FROM can read earlier columns too. One row for each fraud rule of a payment gave 5 rows.",
              "voice": "A function in from can read earlier columns too. One row for each fraud rule of a payment gave five rows.",
              "mark": ["ivy"]},
             {"say": "Now each shop is on the screen. But Metro's top three hold a tie.",
              "mark": ["box3"]},
         ]},
        # ================= part 2: top three per shop, three ways, and the ties
        {"part": 1, "title": "Three ways to the top three",
         "chips": ["`row_number`, LATERAL, `DISTINCT ON`", "DISTINCT ON for one row each", "Its ORDER BY must start the same"],
         "show": BOXES, "links": hide(ALL), "set": dict(B0, box3={"read": 3}),
         "code": {"title": "psql, database course", "lines": cut("box2",
             "row_number() OVER (PARTITION BY merchant_id",
             "  ORDER BY amount_minor DESC, payment_id)",
             "  AS place",
             "WHERE place <= 3 ...",
             "SELECT DISTINCT ON (merchant_id) ...",
             "ORDER BY merchant_id, amount_minor DESC, ...")},
         "beats": [
             {"say": "The shop screen is one case of top N per group. The newest payment of each card is another, and the latest login of each customer.",
              "mark": ["leo"]},
             {"say": "First way: the window of lesson six. Number the rows of each shop, and keep places 1 to 3 one level up.",
              "voice": "First way: the window of lesson six. Number the rows of each shop, and keep places one to three one level up.",
              "mark": ["box3"], "line": [0, 1, 2, 3]},
             {"say": "Second way: LATERAL with `LIMIT 3`. Third way, for one row each: DISTINCT ON.",
              "voice": "Second way: lateral with limit three. Third way, for one row each: distinct on.",
              "mark": ["box4"], "line": [4]},
             {"say": "DISTINCT ON keeps the first row of each shop in the ORDER BY of the query.",
              "mark": ["box4"], "line": [5]},
             {"say": "So that ORDER BY must start with the DISTINCT ON columns. On the test Mac, an ORDER BY that started with the amount failed.",
              "mark": ["box4"], "line": [5], "notes": [["right", "ORDER BY must start alike", "danger"]]},
             {"say": "DISTINCT ON is PostgreSQL syntax, not standard SQL. Now, what does each way do with a tie?",
              "mark": ["box3"]},
         ]},
        {"part": 1, "title": "row_number cuts the tie at 2.75",
         "chips": ["`row_number` keeps 32, 4 and 9", "`rank` and `WITH TIES` keep 4", "None of them warns you"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("box2 run_try1 text",
             "row_number() OVER (PARTITION BY merchant_id ...",
             " merchant_id | payment_id | amount_minor | place",
             "           3 |         32 |          550 |     1",
             "           3 |          4 |          275 |     2",
             "           3 |          9 |          275 |     3",
             "rank() OVER (PARTITION BY merchant_id ...",
             "           3 |         32 |          550 |     1",
             "           3 |          4 |          275 |     2",
             "           3 |          9 |          275 |     2",
             "           3 |         26 |          275 |     2",
             "FETCH FIRST 3 ROWS WITH TIES")}},
         "beats": [
             {"say": "Metro Transit has one ride of 5.50 and three rides of 2.75. Its top three cut through the tie.",
              "voice": "Metro Transit has one ride of five point five zero and three rides of two point seven five. Its top three cut through the tie.",
              "line": [1, 2, 3, 4]},
             {"say": "`row_number`, with `payment_id` as the tiebreak, kept payments 32, 4 and 9. It dropped 26.",
              "voice": "Row number, with payment id as the tiebreak, kept payments thirty-two, four and nine. It dropped twenty-six.",
              "line": [0, 2, 3, 4]},
             {"say": "Without the tiebreak, PostgreSQL chooses which ride of 2.75 stays.",
              "voice": "Without the tiebreak, Postgres chooses which ride of two point seven five stays.",
              "line": [3, 4]},
             {"say": "`rank` gives tied rows one place. So Metro got 4 rows: place 1, then 2, 2 and 2.",
              "voice": "Rank gives tied rows one place. So Metro got four rows: place one, then two, two and two.",
              "line": [5, 6, 7, 8, 9]},
             {"say": "`FETCH FIRST 3 ROWS WITH TIES` inside the LATERAL subquery kept the same 4 rows.",
              "voice": "Fetch first three rows with ties, inside the lateral subquery, kept the same four rows.",
              "line": [10]},
             {"say": "None of them warns you. Each one keeps the rows that come first, so decide what a tie means before you write the query.",
              "line": [9]},
         ]},
        {"part": 1, "title": "Start from the shops, or empty shops vanish",
         "chips": ["`DISTINCT ON` starts from the payments", "6 rows, not 8", "LEFT JOIN LATERAL keeps all 8"],
         "show": BOXES, "links": hide(ALL), "set": dict(B0, box3={"read": 1}, box4={"read": 1}),
         "code": {"title": "Output of the DISTINCT ON query", "lines": cut("box2 run_try1",
             " merchant_id | payment_id | amount_minor",
             "           1 |          7 |         6120",
             "           2 |         25 |         2275",
             "           3 |         32 |          550",
             "           4 |          3 |       129900",
             "           5 |         23 |        99000",
             "           7 |         33 |         1720",
             "(6 rows)")},
         "beats": [
             {"say": "The three ways also differ in which shops appear.",
              "mark": ["leo"]},
             {"say": "The window and DISTINCT ON start from the payments. A shop with no payments has no row to number.",
              "mark": ["box6"], "notes": [["left", "an empty box: no row", "danger"]]},
             {"say": "On the test Mac, DISTINCT ON gave 6 rows, not 8. Shops 6 and 8 are not in the list.",
              "voice": "On the test Mac, distinct on gave six rows, not eight. Shops six and eight are not in the list.",
              "mark": ["box6"], "line": [0, 1, 2, 3, 4, 5, 6, 7]},
             {"say": "LATERAL starts from the merchants, and LEFT JOIN LATERAL keeps all 8.",
              "voice": "Lateral starts from the merchants, and left join lateral keeps all eight.",
              "mark": ["ivy"], "notes": [["right", "LEFT JOIN LATERAL: all 8", "mint"]]},
             {"say": "When the screen must list each shop, start from the shops. On 37 payments, each way answers at once.",
              "voice": "When the screen must list each shop, start from the shops. On thirty-seven payments, each way answers at once.",
              "mark": ["leo"]},
             {"say": "Now the boxes grow to a million receipts.", "mark": ["ivy"]},
         ]},
        # ================= part 3: one big sort or three rows from an index
        {"part": 2, "title": "The window sorts 930,826 receipts on one table",
         "chips": ["`row_number()` over the large data set", "405 to 556 ms", "The sort spills to disk"],
         "show": BOXES + ["pile"], "links": hide(ALL), "set": B0,
         "code": {"title": "psql, the large data set", "lines": cut("box3 text",
             "WHERE place <= 3;",
             " count",
             "  7500",
             "Time: 435.575 ms",
             "Sort Method: external merge  Disk: 31000kB")},
         "beats": [
             {"say": "The large data set has 1,000,478 payments at 2,500 shops. On the test Mac, 930,826 of them succeeded.",
              "voice": "The large data set has one million four hundred seventy-eight payments at two thousand five hundred shops. On the test Mac, nine hundred thirty thousand eight hundred twenty-six of them succeeded.",
              "mark": ["ivy"], "notes": [["top", "930,826 payments, 2,500 shops", "plain"]]},
             {"say": "The window reads each succeeded payment. Ivy pours all the receipts on one table and sorts them by shop and amount.",
              "mark": ["pile"], "move": [[B_I, "req", 0]], "line": [0, 1, 2]},
             {"say": "Six runs took 405 to 556 milliseconds, and one took 1,056.",
              "voice": "Six runs took four hundred five to five hundred fifty-six milliseconds, and one took one thousand fifty-six.",
              "mark": ["pile"], "line": [3], "notes": [["left", "405 to 556 ms", "plain"]]},
             {"say": "The plan showed an external merge, with 31,000 kilobytes on disk. The sort was too big for memory.",
              "voice": "The plan showed an external merge, with thirty-one thousand kilobytes on disk. The sort was too big for memory.",
              "mark": ["pile"], "line": [4], "notes": [["right", "a sort on disk", "danger"]]},
         ]},
        {"part": 2, "title": "LATERAL with no index reads the full table",
         "chips": ["A `Seq Scan` for each shop", "About 73 ms for each shop", "3 to 4.5 minutes for all"],
         "show": BOXES, "links": hide(ALL), "set": B0,
         "code": {"title": "psql, the large data set", "lines": cut("box3 run_big1",
             "WHERE m.merchant_id <= 20;",
             " count",
             "    60",
             "Time: 2151.325 ms (00:02.151)",
             "  ->  Seq Scan on payments p ...",
             "  Rows Removed by Filter: 991175")},
         "beats": [
             {"say": "LATERAL with no index runs its subquery one time for each shop. Each run reads the full table to find one shop.",
              "mark": ["box4"], "move": [[B_I, "req", 0], [B_I, "back", 900, "back"]], "line": [4, 5]},
             {"say": "For 20 shops, three runs took 1.45 to 2.15 seconds. That is about 73 milliseconds for each shop.",
              "voice": "For twenty shops, three runs took one point four five to two point one five seconds. That is about seventy-three milliseconds for each shop.",
              "mark": ["box4"], "line": [0, 1, 2, 3], "notes": [["left", "about 73 ms a shop", "danger"]]},
             {"say": "For all 2,500 shops, that is 3 to 4.5 minutes. That number is computed, not run.",
              "voice": "For all two thousand five hundred shops, that is three to four and a half minutes. That number is computed, not run.",
              "mark": ["leo"], "notes": [["right", "all: 3 to 4.5 min", "danger"]]},
             {"say": "So with no index, the one big sort wins. Can Ivy keep each box in the right order?",
              "mark": ["ivy"]},
         ]},
        {"part": 2, "title": "With an index, each shop costs three entries",
         "chips": ["Index on `(merchant_id, amount_minor DESC, payment_id)`", "`rows=3.00 loops=2500`", "102, 56 and 17 ms"],
         "show": BOXES, "links": hide(ALL), "set": B0,
         "code": {"title": "psql, the large data set", "lines": cut("box3 run_big1",
             "CREATE INDEX payments_merchant_amount_idx",
             "  ON payments (merchant_id,",
             "  amount_minor DESC, payment_id);",
             " Nested Loop (actual time=0.058..101.498 ...",
             "    ...rows=3.00 loops=2500)",
             "    ->  Index Scan using ...",
             " Execution Time: 102.058 ms")},
         "beats": [
             {"say": "An index keeps chosen columns in sorted order, each entry with a pointer to its row. Ivy keeps each box sorted by amount.",
              "mark": ["box4"], "line": [0, 1, 2], "notes": [["top", "an index: a sorted box", "sand"]]},
             {"say": "The index has the order of the subquery: shop, then amount from the largest, then payment id.",
              "mark": ["box4"], "line": [1, 2]},
             {"say": "Then the three largest payments of one shop are one trip down the index, and three entries.",
              "mark": ["ivy"], "set": {"box3": {"read": 3}, "box4": {"read": 3}},
              "move": [[B_I, "back", 0, "back"], [L_B, "back", 600, "back"]]},
             {"say": "EXPLAIN ANALYZE runs a query and prints its plan. It showed an Index Scan inside, with `rows=3.00 loops=2500`.",
              "voice": "Explain analyze runs a query and prints its plan. It showed an index scan inside, with three rows in each of two thousand five hundred loops.",
              "mark": ["box4"], "line": [3, 4, 5]},
             {"say": "Three runs took 102, 56 and 17 milliseconds. It got faster as the index pages came into memory.",
              "voice": "Three runs took one hundred two, fifty-six and seventeen milliseconds. It got faster as the index pages came into memory.",
              "mark": ["leo"], "line": [6], "notes": [["right", "102, 56 and 17 ms", "mint"]]},
         ]},
        {"part": 2, "title": "The same index makes the window slower",
         "chips": ["The window reads through the index", "2.0 to 2.7 s", "Read the plan first"],
         "callout": ["insight", "Rule", "A few rows from each large group and a matching index: LATERAL with LIMIT."],
         "show": BOXES + ["pile"], "links": hide(ALL), "set": B0,
         "code": {"title": "psql, the large data set", "lines": cut("run_big1",
             "Run Condition: (row_number() OVER w1 <= 3)",
             "  ->  Index Scan using ...",
             "Time: 2552.373 ms (00:02.552)",
             "Time: 2726.470 ms (00:02.726)",
             "Time: 1996.560 ms (00:01.997)")},
         "beats": [
             {"say": "The same index made the window slower. PostgreSQL chose to read the full table through the index, to skip the sort.",
              "mark": ["pile"], "line": [0, 1]},
             {"say": "Three runs took 2.0 to 2.7 seconds.",
              "voice": "Three runs took two point zero to two point seven seconds.",
              "mark": ["pile"], "line": [2, 3, 4], "notes": [["left", "window: 2.0 to 2.7 s", "danger"]]},
             {"say": "An index read jumps to each row in index order. When a query reads each row anyway, one pass and a sort is often faster.",
              "mark": ["ivy"]},
             {"say": "A few rows from each large group, with an index in that order: that is a job for LATERAL with LIMIT.",
              "mark": ["box4"], "notes": [["right", "few rows: LATERAL", "mint"]]},
             {"say": "With no such index, or most of each group, use the window. And before you decide, read the plan.",
              "mark": ["pile"]},
         ]},
        # ================= part 4: OFFSET reads each row it skips
        {"part": 3, "title": "Page 5,001 counts 100,020 receipts from the front",
         "chips": ["`LIMIT 20 OFFSET 100000`", "100,020 entries, 2,865 buffers", "The cost grows with the page"],
         "show": PAGES, "links": hide(SHOP), "set": {"all": {"read": 0, "fresh": False, "bookmark": None}},
         "code": {"title": "psql, the large data set", "lines": cut("text box4 run_big2",
             "ORDER BY created_at DESC, payment_id DESC",
             "LIMIT 20 OFFSET 100000;",
             " Limit (actual time=26.376..26.382 ...",
             "   Buffers: shared hit=2163 read=702",
             "    ...rows=100020.00 loops=1)",
             " Execution Time: 26.395 ms")},
         "beats": [
             {"say": "The payments screen lists all payments newest first, 20 for each page. Ivy keeps all the receipts in one long box, by date.",
              "voice": "The payments screen lists all payments newest first, twenty for each page. Ivy keeps all the receipts in one long box, by date.",
              "mark": ["all"], "notes": [["top", "20 a page, newest first", "sand"]]},
             {"say": "For page 5,001, Leo uses LIMIT and OFFSET: skip 100,000 rows, then take 20.",
              "voice": "For page five thousand and one, Leo uses limit and offset: skip one hundred thousand rows, then take twenty.",
              "mark": ["leo"], "move": [[L_A, "req", 0]], "line": [0, 1]},
             {"say": "The PostgreSQL docs say that the skipped rows still have to be computed inside the server.",
              "voice": "The Postgres docs say that the skipped rows still have to be computed inside the server.",
              "mark": ["all"]},
             {"say": "An index does not help. It stores keys and pointers, not positions, so no receipt says which number it is.",
              "mark": ["all"]},
             {"say": "So Ivy counts 100,020 receipts from the front. That read 2,865 buffers and took 20 to 26 milliseconds.",
              "voice": "So Ivy counts one hundred thousand and twenty receipts from the front. That read two thousand eight hundred sixty-five buffers and took twenty to twenty-six milliseconds.",
              "mark": ["ivy"], "set": {"all": {"read": 8}}, "move": [[A_I, "back", 0, "back"]], "line": [2, 3, 4, 5],
              "notes": [["left", "100,020 entries read", "danger"]]},
             {"say": "Page 1 read 5 buffers in 0.02 to 0.05 milliseconds. Page 45,001 took 299 to 318 milliseconds.",
              "voice": "Page one read five buffers in two to five hundredths of a millisecond. Page forty-five thousand and one took two hundred ninety-nine to three hundred eighteen milliseconds.",
              "mark": ["all"], "set": {"all": {"read": 14}}, "notes": [["right", "page 45,001: 299-318 ms", "danger"]]},
         ]},
        {"part": 3, "title": "A new receipt shifts each page by one",
         "chips": ["`LIMIT 5 OFFSET 5`", "Payment 33 shows two times", "An export copies or misses rows"],
         "show": PAGES, "links": hide(SHOP), "set": {"all": {"read": 5, "fresh": False, "bookmark": None}},
         "code": {"title": "psql, database course", "lines": cut("box4",
             "BEGIN;",
             "...LIMIT 5;",
             "INSERT INTO payments (payment_id, ...",
             "VALUES (38, 1, 1, 999, 'succeeded', ...",
             "...LIMIT 5 OFFSET 5;",
             "ROLLBACK;")},
         "beats": [
             {"say": "OFFSET is also wrong when rows change. On the small data, with 5 for each page, page 1 showed payments 37 to 33.",
              "voice": "Offset is also wrong when rows change. On the small data, with five for each page, page one showed payments thirty-seven to thirty-three.",
              "mark": ["all"], "line": [0, 1]},
             {"say": "Then a new payment arrived at the front of the box.",
              "mark": ["all"], "line": [2, 3], "set": {"all": {"fresh": True}}},
             {"say": "Page 2, OFFSET 5, showed payment 33 again. The new row moved each row down one place.",
              "voice": "Page two, offset five, showed payment thirty-three again. The new row moved each row down one place.",
              "mark": ["all"], "line": [4], "notes": [["left", "33 shows two times", "danger"]]},
             {"say": "A deleted row does the opposite. With payment 35 deleted, page 2 started at 31, and nobody saw 32.",
              "voice": "A deleted row does the opposite. With payment thirty-five deleted, page two started at thirty-one, and nobody saw thirty-two.",
              "mark": ["all"], "notes": [["right", "a deletion: 32 is missed", "danger"]]},
             {"say": "So a nightly export that pages with OFFSET can copy a row two times, or miss one, with no error.",
              "mark": ["leo"]},
             {"say": "The trap is easy to fall into. With a few hundred test rows, each page is fast, and nothing moves.",
              "mark": ["leo"]},
             {"say": "But the screen already knows where the last page ended: the last receipt that it showed.",
              "mark": ["all"]},
         ]},
        # ================= part 5: keyset pagination
        {"part": 4, "title": "A bookmark after the last receipt shown",
         "chips": ["`WHERE (created_at, payment_id) < (...)`", "A row comparison", "Before in value, after on screen"],
         "show": PAGES, "links": hide(SHOP), "set": {"all": {"read": 0, "fresh": False, "bookmark": None}},
         "code": {"title": "psql, the keyset query", "lines": cut("text",
             "SELECT payment_id, created_at, amount_minor",
             "FROM payments",
             "WHERE (created_at, payment_id)",
             "  < (:last_created_at, :last_payment_id)",
             "ORDER BY created_at DESC, payment_id DESC",
             "LIMIT 20;")},
         "beats": [
             {"say": "So Ivy puts a bookmark in the box, just after the last receipt that Leo saw.",
              "mark": ["all"], "set": {"all": {"bookmark": 5}}, "notes": [["top", "the bookmark: a cursor", "sand"]]},
             {"say": "In the code, the bookmark is the sort key of the last row: its time and its payment id. That is the cursor.",
              "mark": ["all"], "line": [2, 3]},
             {"say": "The query asks for the rows after it with a row comparison. PostgreSQL compares the pairs from left to right.",
              "mark": ["ivy"], "line": [2, 3]},
             {"say": "It stops at the first pair that is not equal. So a row comes first if its time is earlier, or the time is equal and its id is smaller.",
              "mark": ["ivy"], "line": [3]},
             {"say": "The list is newest first. So before in value is after on the screen.",
              "mark": ["leo"], "line": [4, 5]},
             {"say": "This is keyset pagination, also called the seek method.",
              "mark": ["all"], "notes": [["right", "keyset pagination", "mint"]]},
         ]},
        {"part": 4, "title": "The next page starts with one seek",
         "chips": ["Leo keeps the last row", "Ivy seeks to the cursor", "One page at a time"],
         "flat": {"svg": SEQ_PAGES},
         "beats": [
             {"say": "Here are two pages, from top to bottom. Leo asks for page 1 in the order of time and payment id.",
              "voice": "Here are two pages, from top to bottom. Leo asks for page one in the order of time and payment id.",
              "n": 1, "hi": ["m0"]},
             {"say": "Ivy sends 20 rows. The last row of the page is the cursor.",
              "voice": "Ivy sends twenty rows. The last row of the page is the cursor.",
              "n": 2, "hi": ["m1"]},
             {"say": "Leo keeps its time and its payment id.",
              "n": 3, "hi": ["m2"]},
             {"say": "For the next page, Leo sends the cursor back, and asks for the rows before it in value.",
              "n": 4, "hi": ["m3"]},
             {"say": "Ivy goes down the index straight to the cursor. No receipt before it is counted.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then Ivy reads the next 20 entries. Each page costs the same, so the order of these steps is the whole trick.",
              "voice": "Then Ivy reads the next twenty entries. Each page costs the same, so the order of these steps is the whole trick.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 4, "title": "The row comparison is an Index Cond",
         "chips": ["`Index Cond: (ROW(...) < ROW(...))`", "5 buffers, as page 1", "The OR form is a Filter"],
         "callout": ["warn", "Rule", "Compare the full pair, and keep ORDER BY, comparison and index in one order."],
         "flat": {"code": {"title": "psql, the large data set", "lines": cut("box5 run_big2",
             "WHERE (created_at, payment_id) < (:'last_at', :last_id)",
             " Limit (actual time=0.023..0.034 rows=20.00 loops=1)",
             "   Buffers: shared hit=2 read=3",
             "    Index Cond: (ROW(created_at, payment_id) < ROW(...",
             " Execution Time: 0.092 ms",
             "WHERE created_at < :'last_at'",
             "  ...OR (created_at = :'last_at' AND payment_id < :last_id)",
             "   Buffers: shared hit=2865",
             "    Filter: ((created_at < '2026-09-28 ...",
             "    Rows Removed by Filter: 100000",
             " Execution Time: 15.260 ms")}},
         "beats": [
             {"say": "On the large data set, the cursor at the end of page 5,000 was 28 September. Its payment was 900050.",
              "voice": "On the large data set, the cursor at the end of page five thousand was the twenty-eighth of September. Its payment was nine hundred thousand and fifty.",
              "line": [0]},
             {"say": "The plan showed the comparison as an Index Cond: one trip down the index to the cursor, then 20 entries.",
              "voice": "The plan showed the comparison as an index condition: one trip down the index to the cursor, then twenty entries.",
              "line": [3]},
             {"say": "Three runs read 5 buffers in 0.02 to 0.09 milliseconds. That is the cost of page 1.",
              "voice": "Three runs read five buffers in two to nine hundredths of a millisecond. That is the cost of page one.",
              "line": [1, 2, 4]},
             {"say": "The long form with OR gave the same rows. But PostgreSQL 18.7 used it as a Filter.",
              "voice": "The long form with or gave the same rows. But Postgres eighteen point seven used it as a filter.",
              "line": [5, 6, 8]},
             {"say": "It read and threw away 100,000 entries and 2,865 buffers, like OFFSET. So write the row comparison.",
              "voice": "It read and threw away one hundred thousand entries and two thousand eight hundred sixty-five buffers, like offset. So write the row comparison.",
              "line": [7, 9, 10]},
         ]},
        {"part": 4, "title": "New receipts go in front of the bookmark",
         "chips": ["A unique ORDER BY", "`created_at < :t` alone skips ties", "No jump to page 4,000"],
         "show": PAGES, "links": hide(SHOP), "set": {"all": {"read": 0, "fresh": False, "bookmark": 5}},
         "code": {"title": "The lab file payments_after_cursor.sql", "lines": cut("lab text",
             "WITH page_cursor AS (",
             "  ...timestamptz '2026-03-12 16:42:10+00'",
             "  ...18::bigint",
             ")",
             "ORDER BY p.created_at DESC,",
             "  p.payment_id DESC",
             "LIMIT 5;")},
         "beats": [
             {"say": "New payments sort before the cursor. So they show up on page 1, and the bookmark does not move.",
              "voice": "New payments sort before the cursor. So they show up on page one, and the bookmark does not move.",
              "mark": ["all"], "set": {"all": {"fresh": True, "bookmark": 6}}, "move": [[L_A, "req", 0], [A_I, "back", 700, "back"]],
              "notes": [["right", "page 2: 32 to 28", "mint"]]},
             {"say": "On the small data, page 2 after payment 33 was 32 to 28, also after the new payment 38.",
              "voice": "On the small data, page two after payment thirty-three was thirty-two to twenty-eight, also after the new payment thirty-eight.",
              "mark": ["all"]},
             {"say": "Three details make it correct. First, the ORDER BY must be unique, so it ends with the payment id.",
              "mark": ["ivy"], "line": [4]},
             {"say": "Second, compare the full pair. The time alone skips each row that shares the time of the cursor, with no error.",
              "mark": ["all"], "notes": [["left", "time alone skips ties", "danger"]]},
             {"say": "The lab cursor is payment 18, at 16:42:10 on 12 March. Its test has a row that ties with that time.",
              "voice": "The lab cursor is payment eighteen, at sixteen forty-two and ten seconds on the twelfth of March. Its test has a row that ties with that time.",
              "mark": ["leo"], "line": [0, 1, 2, 3]},
             {"say": "Third, the ORDER BY, the comparison and the index use the same columns in the same direction.",
              "mark": ["ivy"], "line": [4]},
             {"say": "The cost: no page numbers. A cursor moves one page at a time, so Leo cannot jump to page 4,000.",
              "voice": "The cost: no page numbers. A cursor moves one page at a time, so Leo cannot jump to page four thousand.",
              "mark": ["leo"]},
             {"say": "For an endless scroll, an export or an API with a `next` token, that costs nothing. Send the cursor as one opaque token.",
              "mark": ["leo"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text xml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.sql.l08.*'",
             "src/main/resources/sfz/sql/l08/top_payments_per_merchant.sql",
             "src/main/resources/sfz/sql/l08/latest_login.sql",
             "src/main/resources/sfz/sql/l08/payments_after_cursor.sql",
             "./gradlew :sql:test --tests 'sfz.sql.l08.*'",
             "...returns three per merchant and keeps the empty ones()",
             "...ignores new payments and keeps tied ones()",
             "tests=\"6\" skipped=\"0\" failures=\"0\" errors=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 6 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all six tests failed at first.",
              "line": [3]},
             {"say": "Fix the top three of each shop, and keep the shops with none. Take the full latest login of each customer.",
              "line": [4, 5]},
             {"say": "Then fix the next page: no OFFSET, and keep the rows that tie with the time of the cursor.",
              "line": [6]},
             {"say": "Run the tests again. With the reference answer, all 6 tests passed, with 0 failures.",
              "voice": "Run the tests again. With the reference answer, all six tests passed, with zero failures.",
              "line": [7, 8, 9, 10]},
             {"say": "Each second test adds rows first. So an answer that you type by hand fails.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Page 5,001 costs what page 1 costs",
         "chips": ["A cursor, not OFFSET", "5 buffers on each page", "A cursor on the time alone"],
         "show": PAGES, "links": hide(SHOP), "set": {"all": {"read": 0, "fresh": True, "bookmark": 6}},
         "beats": [
             {"say": "Back to Leo's screen. Page 5,001 now reads 5 buffers, the same as page 1.",
              "voice": "Back to Leo's screen. Page five thousand and one now reads five buffers, the same as page one.",
              "mark": ["leo"], "move": [[L_A, "req", 0], [A_I, "back", 700, "back"]],
              "notes": [["left", "page 5,001: 5 buffers", "mint"]]},
             {"say": "New payments go in front of the bookmark, so the export copies each payment one time.",
              "mark": ["all"], "notes": [["right", "no payment shows two times", "mint"]]},
             {"say": "LATERAL is the SQL form of a loop that calls the database once for each order. It is one statement in place of many calls.",
              "voice": "Lateral is the S Q L form of a loop that calls the database once for each order. It is one statement in place of many calls.",
              "mark": ["ivy"]},
             {"say": "In your code, look for each list endpoint that turns a page number into OFFSET.",
              "mark": ["leo"], "notes": [["top", "which list uses OFFSET?", "sand"]]},
             {"say": "And look for a cursor on the time alone. Does it compare the full pair?",
              "mark": ["all"], "notes": [["top", "compare the full pair", "mint"]]},
         ]},
    ],
}

ALLOWED_ING = {"morning", "evening", "nothing", "thing", "string", "something", "setting", "during", "grouping", "running", "having"}


def finish():
    for st in STORY["steps"]:
        for bt in st["beats"]:
            v = voiced(bt.get("voice") or bt["say"])
            if v != bt["say"]:
                bt["voice"] = v
            elif "voice" in bt:
                del bt["voice"]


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
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:60]}")
            if re.search(r"[À-ÿ²]", t):
                bad.append(f"step {s + 1} beat {b + 1}: an accented letter")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ALLOWED_ING:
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
    finish()
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/sql-08.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
