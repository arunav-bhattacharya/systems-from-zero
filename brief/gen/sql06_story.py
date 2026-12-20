#!/usr/bin/env python3
"""The story video of sql-06, "Window functions: ranking, LAG and running totals": writes content/story/sql-06.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/sql06_stage.py): the same bank statement, the
same support desk and the same summary page, and it plays alone.

The plan:
- The place: the support desk of your payment company and Farid's bank app. Farid sees 189.99 at Volt Electronics two times, two minutes apart: payments 17 and 18.
- The people: Farid, the customer, and Mia in support. Chloe Martin, another customer of Volt, comes in at the partition.
- The stake: Farid paid two times. Support must find each case like his, with no false alarms, and Farid must see his true balance.
- Steps 1 to 4 (part 1): the scene and the stake; the summary page (GROUP BY) folds 8 March payments into 4 lines, and the payment id fails; the statement keeps each line and adds a column (a window, a partition, 56997 on payments 17, 18 and 19); the share 33.3%, OVER () gives 211132, and the cost is a sort.
- Steps 5 and 6 (part 2): three charges tie at 18999: row_number 12, 13, 11; rank 11, 11, 11 and then 14; dense_rank 12; choose by the question; PARTITION BY starts the count again (Metro Transit, Volt place 5).
- Steps 7 and 8 (part 3): a self-join gives three pairs for three charges; lag reads the line before in the partition: payment 18 finds 17, 00:02:10; with no card in the partition, Chloe's payment 19 finds 18, 3 days 04:17:50; the rule.
- Steps 9 and 10 (part 4): Farid's balance after each line: no ORDER BY gives 29281 on each line; ORDER BY gives 50000, 31001, 12002, 31001, 29281; one sort and one addition for each row; the frame, and a unique column at the end of ORDER BY.
- Steps 11 to 15 (part 5): a window in WHERE fails; a sequence diagram of the order of the clauses; the window one level up leaves only payment 18; no QUALIFY; sum(sum()) over the month groups ends at 720455; the price: a sort of each row, 33,312 kB on disk, 684 to 695 ms against 71 to 75 ms.
- Step 16: how to do it on your computer (Docker, psql, the lab: 6 tests fail, then all 6 pass).
- Step 17: the return.
- The first fix that fails: the summary page (GROUP BY) folds the lines, and the payment id is gone. Later, a partition with no card pairs Chloe's purchase with Farid's charge, and a window function in WHERE is an error.
- The turn: a window keeps each line; the partition says what "the same charge" means; the filter goes one level up, and only payment 18 is left.
- The real thing: the psql boxes and their measured output (the GROUP BY error, the window totals, the three ranking columns, lag, the running balance, the WHERE error, the month totals, the WindowAgg plan), in code panels and large code steps.
- The cost or the limit: a window sorts each row (external merge, 33,312 kB, about ten times the GROUP BY); row_number breaks ties by chance; the default frame takes in tied rows.
- The return: Farid's statement shows 12002 after the double charge and 31001 after the refund, and support finds his case. In your code, look for the columns that mean "the same thing" in your PARTITION BY, and for row_number with an ORDER BY that is not unique.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql06_stage import STAGE, F_S, S_M, MARCH, TOTAL, ACCT   # noqa: E402
from flat import seq                                          # noqa: E402

RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s06")
LESSON = json.loads((ROOT / "content/lessons/sql-06.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
    "xml": (ROOT / "labs/sql/build/test-results/solutionTest/TEST-sfz.sql.l06.WindowFunctionsTest.xml").read_text(),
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


SAY = [("PostgreSQL", "Postgres"), ("psql", "P S Q L"), ("EXPLAIN ANALYZE", "explain analyze"), ("EXPLAIN", "explain"),
       ("PARTITION BY", "partition by"), ("ORDER BY", "order by"), ("GROUP BY", "group by"), ("OVER", "over"),
       ("WHERE", "where"), ("HAVING", "having"), ("DISTINCT", "distinct"), ("LIMIT", "limit"), ("QUALIFY", "qualify"),
       ("WINDOW", "window"), ("NULL", "null"), ("SELECT", "select"), ("SQL", "S Q L"), ("FROM", "from"),
       ("row_number()", "row number"), ("dense_rank()", "dense rank"), ("rank()", "rank"), ("lag()", "lag"),
       ("lead()", "lead"), ("row_number", "row number"), ("dense_rank", "dense rank"), ("work_mem", "work mem"),
       ("ledger_entries", "ledger entries"), ("since_prev", "since previous"), ("prev_id", "previous id"),
       ("card_id", "card id"), ("entry_id", "entry id"), ("merchant_id", "merchant id")]


def voiced(t):
    t = re.sub(r"`([^`]*)`", r"\1", t)
    for a, b in SAY:
        t = re.sub(r"(?<![\w@])" + re.escape(a) + r"(?![\w])", b, t)
    return t


BASE = ["stmt", "farid", "mia"]
ALL = BASE + ["page"]
RANKS = lambda c: [["28 23450", c[0]], ["17 18999", c[1]], ["18 18999", c[2]], ["19 18999", c[3]], ["7 6120", c[4]]]
BAL = ["50000", "31001", "12002", "31001", "29281"]

things = json.loads(json.dumps(STAGE["things"]))

SEQ_ORDER = seq(["outer query", "WHERE", "GROUP BY", "window"], [
    {"from": "WHERE", "to": "GROUP BY", "label": "rows: status = succeeded"},
    {"from": "GROUP BY", "to": "window", "label": "groups, after HAVING"},
    {"from": "window", "to": "outer query", "label": "each row, with lag and rank"},
    {"from": "outer query", "to": "outer query", "label": "WHERE since_prev <= 5 min"},
], label="The order of a query: WHERE, GROUP BY, then the window; a filter on the window goes one level up")

STORY = {
    "slug": "sql-06", "lesson": "sql-06", "section": 0,
    "title": "Each line keeps its row and gets one more column: window functions",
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
        # ================= part 1: a window adds a column and keeps each row
        {"part": 0, "title": "Farid sees one charge two times",
         "chips": ["A query over the payments", "189.99 at Volt, two times", "A double charge, and no alarm"],
         "show": BASE, "set": {"stmt": {"title": "March", "rows": MARCH}},
         "beats": [
             {"say": "Farid opens his bank app. He sees 189.99 at Volt Electronics two times, two minutes apart.",
              "voice": "Farid opens his bank app. He sees one hundred eighty-nine point nine nine at Volt Electronics two times, two minutes apart.",
              "mark": ["farid"], "move": [[F_S, "req", 0]], "notes": [["top", "189.99 at Volt, two times", "sand"]]},
             {"say": "Those are payments 17 and 18. Farid calls support, and Mia takes the case.",
              "voice": "Those are payments seventeen and eighteen. Farid calls support, and Mia takes the case.",
              "mark": ["stmt"], "set": {"stmt": {"hot": [0, 1]}}},
             {"say": "Mia must find each case like his, with no false alarms. And Farid wants his true balance after each line.",
              "mark": ["mia"], "notes": [["top", "find each double charge", "danger"]]},
             {"say": "In the code, each line of the statement is one row of a query. First, Mia wants each March payment next to the March total of its merchant.",
              "mark": ["stmt"], "move": [[S_M, "req", 0], [S_M, "req", 500]]},
         ]},
        {"part": 0, "title": "The summary page folds 8 payments into 4 lines",
         "chips": ["`GROUP BY merchant_id`", "8 payments become 4 rows", "The payment id is gone"],
         "show": ALL, "set": {"stmt": {"title": "March", "rows": MARCH}},
         "code": {"title": "psql, database course", "lines": cut("text",
             "ERROR:  column \"payments.payment_id\"",
             "  must appear in the GROUP BY clause",
             "  or be used in an aggregate function")},
         "beats": [
             {"say": "Mia first tries the monthly summary page of the bank. In the code, that page is `GROUP BY merchant_id`.",
              "mark": ["page"], "notes": [["right", "summary page: GROUP BY", "sand"]]},
             {"say": "On the test Mac, the 8 succeeded March payments became 4 rows: one for each merchant.",
              "voice": "On the test Mac, the eight succeeded March payments became four rows: one for each merchant.",
              "mark": ["page"], "notes": [["right", "8 payments, 4 lines", "plain"]]},
             {"say": "Then Mia asks for the payment id too, and the query fails.",
              "mark": ["page"], "line": [0, 1, 2], "notes": [["right", "no payment id", "danger"]]},
             {"say": "After the fold, one row stands for a whole merchant. So no single payment id exists.",
              "mark": ["page"]},
             {"say": "Mia needs the total, and she needs each line too. Can a query give both?",
              "mark": ["mia"]},
         ]},
        {"part": 0, "title": "A window keeps each line and adds a column",
         "chips": ["`sum(...) OVER (PARTITION BY merchant_id)`", "8 rows in, 8 rows out", "56997 on payments 17 to 19"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("box1 text run_try0",
             "SELECT payment_id, merchant_id, amount_minor,",
             "       sum(amount_minor) OVER (PARTITION BY merchant_id)",
             "         AS merchant_total",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "  AND created_at >= '2026-03-01'",
             "  AND created_at < '2026-04-01';",
             "payment_id | merchant_id | amount_minor | merchant_total",
             "        14 |           1 |         5310 |           5310",
             "        17 |           4 |        18999 |          56997",
             "        18 |           4 |        18999 |          56997",
             "        19 |           4 |        18999 |          56997",
             "        13 |           5 |        64000 |         147500")}},
         "beats": [
             {"say": "The bank statement does both. Each line keeps its row, and the bank adds one column that reads other lines.",
              "line": [0]},
             {"say": "Write `OVER` after an aggregate, and PostgreSQL puts its result on each row. That is a window function.",
              "voice": "Write over after an aggregate, and Postgres puts its result on each row. That is a window function.",
              "line": [1, 2]},
             {"say": "For each row, PostgreSQL reads a set of related rows: the window of the row.",
              "voice": "For each row, Postgres reads a set of related rows: the window of the row.",
              "line": [1]},
             {"say": "`PARTITION BY merchant_id` says which rows are related. Such a set is a partition.",
              "voice": "Partition by merchant id says which rows are related. Such a set is a partition.",
              "line": [1]},
             {"say": "Payments 17, 18 and 19 are the partition of merchant 4. So each of them shows 56997.",
              "voice": "Payments seventeen, eighteen and nineteen are the partition of merchant four. So each of them shows fifty-six thousand nine hundred ninety-seven.",
              "line": [9, 10, 11]},
             {"say": "Eight rows go in, and eight rows come out.",
              "line": [7, 8, 9, 10, 11, 12]},
         ]},
        {"part": 0, "title": "With the total on the row, you can divide",
         "chips": ["`OVER ()`: one partition", "33.3% for each Volt payment", "A sort of each partition"],
         "show": BASE, "set": {"stmt": {"title": "March", "rows": TOTAL, "hot": [0, 1, 2]}},
         "code": {"title": "psql, database course", "lines": cut("box1",
             "round(100.0 * amount_minor /",
             "  sum(amount_minor) OVER",
             "  (PARTITION BY merchant_id), 1) AS pct",
             "sum(amount_minor) OVER () AS month_total")},
         "beats": [
             {"say": "Now the total is on the row, so Mia can divide by it. Each Volt payment is 33.3% of the March total of Volt.",
              "voice": "Now the total is on the row, so Mia can divide by it. Each Volt payment is thirty-three point three percent of the March total of Volt.",
              "mark": ["stmt"], "line": [0, 1, 2], "move": [[S_M, "back", 0]], "notes": [["left", "each Volt line: 33.3%", "plain"]]},
             {"say": "`OVER ()` with nothing inside makes the whole result one partition. Each row then shows the month total, 211132.",
              "voice": "Over, with nothing inside, makes the whole result one partition. Each row then shows the month total, two hundred eleven thousand one hundred thirty-two.",
              "mark": ["stmt"], "line": [3], "set": {"stmt": {"rows": [[r[0], "211132"] for r in MARCH]}},
              "notes": [["right", "OVER (): 211132 on each", "plain"]]},
             {"say": "What does it cost? PostgreSQL sorts the rows by the partition first, so that each partition is together.",
              "voice": "What does it cost? Postgres sorts the rows by the partition first, so that each partition is together.",
              "mark": ["mia"], "notes": [["top", "the cost: a sort", "danger"]]},
             {"say": "Then Mia sorts all the payments by size. Three of them have the same amount.",
              "mark": ["stmt"]},
         ]},
        # ================= part 2: ranking and ties
        {"part": 1, "title": "Three charges tie, and three functions differ",
         "chips": ["`row_number()`, `rank()`, `dense_rank()`", "Peers: 12, 13, 11 or 11, 11, 11", "`row_number` breaks ties by chance"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("box2",
             "SELECT payment_id, amount_minor,",
             "       row_number() OVER (ORDER BY amount_minor DESC) ...",
             "       rank()       OVER (ORDER BY amount_minor DESC) ...",
             "       dense_rank() OVER (ORDER BY amount_minor DESC) ...",
             "FROM payments",
             "WHERE status = 'succeeded'",
             " payment_id | amount_minor | row_number | rank | dense_rank",
             "         28 |        23450 |         10 |   10 |         10",
             "         17 |        18999 |         12 |   11 |         11",
             "         18 |        18999 |         13 |   11 |         11",
             "         19 |        18999 |         11 |   11 |         11",
             "          7 |         6120 |         14 |   14 |         12")}},
         "beats": [
             {"say": "The fraud team wants each succeeded payment by size, the largest first. Put `ORDER BY` inside `OVER`, and each row gets its place.",
              "voice": "The fraud team wants each succeeded payment by size, the largest first. Put order by inside over, and each row gets its place.",
              "line": [1, 2, 3]},
             {"say": "Payments 17, 18 and 19 all have 18999. Rows that sort as equal are peers.",
              "voice": "Payments seventeen, eighteen and nineteen all have eighteen thousand nine hundred ninety-nine. Rows that sort as equal are peers.",
              "line": [8, 9, 10]},
             {"say": "`row_number()` counts 1, 2, 3. It gave the peers 12, 13 and 11, in the order that they reached the sort.",
              "voice": "Row number counts one, two, three. It gave the peers twelve, thirteen and eleven, in the order that they reached the sort.",
              "line": [1, 8, 9, 10]},
             {"say": "Nothing in SQL fixes that order. Another run can give another order.",
              "voice": "Nothing in S Q L fixes that order. Another run can give another order.",
              "line": [8, 9, 10]},
             {"say": "`rank()` gives peers one place and then skips, as a race does. Three payments share 11th place, and the next one is 14th.",
              "voice": "Rank gives peers one place and then skips, as a race does. Three payments share eleventh place, and the next one is fourteenth.",
              "line": [2, 11]},
             {"say": "`dense_rank()` does not skip. So 6120 is the 12th different amount.",
              "voice": "Dense rank does not skip. So six thousand one hundred twenty is the twelfth different amount.",
              "line": [3, 11]},
         ]},
        {"part": 1, "title": "Choose the function by the question",
         "chips": ["`rank() OVER (PARTITION BY ...)`", "The count starts again", "End ORDER BY with a unique column"],
         "show": ALL, "set": {"stmt": {"title": "By size", "rows": RANKS(["10", "11", "11", "11", "14"]), "hot": [1, 2, 3]}},
         "code": {"title": "psql, database course", "lines": cut("box2",
             "SELECT merchant_id, payment_id, ...",
             "  rank() OVER (PARTITION BY merchant_id",
             "    ORDER BY amount_minor DESC) AS place",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "  AND merchant_id IN (3, 4)")},
         "beats": [
             {"say": "Mia chooses the function by the question. For exactly one row for each place, such as a page of results, she uses `row_number()`.",
              "mark": ["mia"], "notes": [["right", "a page: row_number", "plain"]]},
             {"say": "Then she ends its `ORDER BY` with a unique column: `amount_minor DESC, payment_id`.",
              "voice": "Then she ends its order by with a unique column: amount minor, largest first, then payment id.",
              "mark": ["stmt"], "notes": [["right", "end with payment_id", "mint"]]},
             {"say": "For places that ties share, she uses `rank()`. For the n-th largest different value, she uses `dense_rank()`.",
              "voice": "For places that ties share, she uses rank. For the N-th largest different value, she uses dense rank.",
              "mark": ["stmt"]},
             {"say": "Add `PARTITION BY`, and the count starts again in each partition.",
              "mark": ["stmt"], "line": [1, 2]},
             {"say": "At Metro Transit, the ride of 5.50 is first, and three rides of 2.75 share second place. At Volt, payments 17, 18 and 19 share place 5.",
              "voice": "At Metro Transit, the ride of five point five zero is first, and three rides of two point seven five share second place. At Volt, payments seventeen, eighteen and nineteen share place five.",
              "mark": ["stmt"], "line": [3, 4, 5], "set": {"stmt": {"title": "Volt", "rows": [["pay 3", "1"], ["pay 17", "5"], ["pay 18", "5"], ["pay 19", "5"]], "hot": [1, 2, 3]}},
              "notes": [["left", "17, 18, 19: place 5", "plain"]]},
         ]},
        # ================= part 3: LAG reads the row before in the same partition
        {"part": 2, "title": "LAG reads the charge just before",
         "chips": ["`lag(payment_id) OVER w`", "Payment 18 finds 17, `00:02:10`", "A self-join pairs too much"],
         "show": ALL, "set": {"stmt": {"title": "card 8", "rows": [["pay 17", ""], ["pay 18", ""]]}},
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT payment_id, created_at,",
             "  lag(payment_id) OVER w AS prev_id,",
             "  created_at - lag(created_at) OVER w ...",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "WINDOW w AS (PARTITION BY card_id,",
             "  merchant_id, amount_minor",
             "  ORDER BY created_at);")},
         "beats": [
             {"say": "Mia wants each case like Farid's. That is a succeeded payment with the same card, merchant and amount as one up to 5 minutes before.",
              "voice": "Mia wants each case like Farid's. That is a succeeded payment with the same card, merchant and amount as one up to five minutes before.",
              "mark": ["mia"], "notes": [["top", "same card, merchant, amount", "plain"]]},
             {"say": "A self-join pairs each row with each match. Three equal charges give three pairs, and Mia wants two.",
              "mark": ["stmt"], "notes": [["right", "self-join: 3 pairs", "danger"]]},
             {"say": "She wants each charge with the one just before it. `lag()` reads a value from the row before, in the order of the window.",
              "voice": "She wants each charge with the one just before it. Lag reads a value from the row before, in the order of the window.",
              "mark": ["stmt"], "line": [1, 2]},
             {"say": "The partition says what the same charge means. In time order, the row before is the same charge, made earlier.",
              "mark": ["stmt"], "line": [5, 6, 7]},
             {"say": "Payment 18 finds 17, two minutes and ten seconds earlier. Each other payment of Volt gets `NULL`.",
              "voice": "Payment eighteen finds seventeen, two minutes and ten seconds earlier. Each other payment of Volt gets null.",
              "mark": ["stmt"], "set": {"stmt": {"rows": [["pay 17", ""], ["pay 18", "17"]], "hot": [1]}}, "move": [[S_M, "back", 0]],
              "notes": [["left", "18 finds 17: 00:02:10", "mint"]]},
             {"say": "`lead()` reads the row after. The `WINDOW` clause names the window one time, and each function uses it with `OVER w`.",
              "voice": "Lead reads the row after. The window clause names the window one time, and each function uses it with over W.",
              "mark": ["stmt"], "line": [5]},
         ]},
        {"part": 2, "title": "With no card in the partition, Chloe looks guilty",
         "chips": ["`PARTITION BY merchant_id, amount_minor`", "Payment 19 finds 18", "`3 days 04:17:50`: a false pair"],
         "callout": ["insight", "Rule", "Say what \"the same thing\" means first. Then put those columns in PARTITION BY."],
         "show": ALL, "set": {"stmt": {"title": "Volt", "rows": [["pay 17", ""], ["pay 18", "17"], ["pay 19", ""]]}},
         "code": {"title": "psql, the second query", "lines": cut("box3",
             "WINDOW w AS (PARTITION BY merchant_id,",
             "  amount_minor ORDER BY created_at)")},
         "beats": [
             {"say": "The partition is also where this query goes wrong. Mia leaves out `card_id`, and the window now means same merchant, same amount.",
              "voice": "The partition is also where this query goes wrong. Mia leaves out the card id, and the window now means same merchant, same amount.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "Payment 19 is Chloe Martin's purchase of 189.99, on her own card, three days later.",
              "voice": "Payment nineteen is Chloe Martin's purchase of one hundred eighty-nine point nine nine, on her own card, three days later.",
              "mark": ["stmt"], "set": {"stmt": {"hot": [2]}}},
             {"say": "Now payment 19 finds 18, with 3 days 04:17:50 between them.",
              "voice": "Now payment nineteen finds eighteen, with three days, four hours, seventeen minutes and fifty seconds between them.",
              "mark": ["stmt"], "set": {"stmt": {"rows": [["pay 17", ""], ["pay 18", "17"], ["pay 19", "18"]], "red": [2]}},
              "notes": [["right", "19 finds 18: false pair", "danger"]]},
             {"say": "The 5-minute check saves Mia at Volt. At Metro Transit, each ride is 2.75, and two riders can tap in a minute apart.",
              "voice": "The five-minute check saves Mia at Volt. At Metro Transit, each ride is two point seven five, and two riders can tap in a minute apart.",
              "mark": ["mia"], "notes": [["top", "Metro: a false alarm", "danger"]]},
             {"say": "So first say in words what the same thing means. Then put exactly those columns in `PARTITION BY`.",
              "mark": ["stmt"], "notes": [["top", "the meaning first", "mint"]]},
         ]},
        # ================= part 4: a running total
        {"part": 3, "title": "ORDER BY in the window gives a running balance",
         "chips": ["`sum(...) OVER (ORDER BY created_at, entry_id)`", "50000, 31001, 12002, 31001, 29281", "No ORDER BY: one total"],
         "show": ALL, "set": {"stmt": {"title": "acct 106", "rows": ACCT(["", "", "", "", ""])}},
         "code": {"title": "psql, database course", "lines": cut("box4",
             "SELECT entry_id, entry_type, ...",
             "  sum(amount_minor) OVER",
             "    (ORDER BY created_at, entry_id)",
             "    AS balance_minor",
             "FROM ledger_entries",
             "WHERE account_id = 106",
             "  sum(amount_minor) OVER () AS balance_minor")},
         "beats": [
             {"say": "Farid wants his balance after each line, so that he sees the double charge and the refund.",
              "mark": ["farid"], "move": [[F_S, "req", 0]]},
             {"say": "The table `ledger_entries` has one row for each change of a balance. Money in is positive, and money out is negative.",
              "voice": "The table ledger entries has one row for each change of a balance. Money in is positive, and money out is negative.",
              "mark": ["stmt"], "line": [4, 5]},
             {"say": "Mia first writes the sum with no `ORDER BY`. The window of each row is its full partition, so all 5 lines show 29281.",
              "voice": "Mia first writes the sum with no order by. The window of each row is its full partition, so all five lines show twenty-nine thousand two hundred eighty-one.",
              "mark": ["stmt"], "line": [6], "set": {"stmt": {"rows": ACCT(["29281"] * 5), "red": [0, 1, 2, 3]}},
              "notes": [["left", "no ORDER BY: 29281", "danger"]]},
             {"say": "With `ORDER BY`, the window runs from the first row up to the current row. That sum is a running total.",
              "mark": ["stmt"], "line": [1, 2, 3], "set": {"stmt": {"rows": ACCT(BAL[:1] + [""] * 4), "ruler": 0, "red": []}}},
             {"say": "The balance read 50000 after the deposit and 31001 after payment 17. After the double charge, it read 12002.",
              "voice": "The balance read fifty thousand after the deposit and thirty-one thousand and one after payment seventeen. After the double charge, it read twelve thousand and two.",
              "mark": ["stmt"], "set": {"stmt": {"rows": ACCT(BAL[:3] + [""] * 2), "hot": [2], "ruler": 2}}, "move": [[S_M, "back", 0]],
              "notes": [["left", "after pay 18: 12002", "plain"]]},
             {"say": "The refund took it back to 31001, and the last purchase to 29281. That is the stored balance in `accounts`.",
              "voice": "The refund took it back to thirty-one thousand and one, and the last purchase to twenty-nine thousand two hundred eighty-one. That is the stored balance in accounts.",
              "mark": ["stmt"], "set": {"stmt": {"rows": ACCT(BAL), "hot": [3, 4], "ruler": 4}},
              "notes": [["left", "last line: 29281, stored", "mint"]]},
         ]},
        {"part": 3, "title": "One sort, and one addition for each row",
         "chips": ["`PARTITION BY account_id`", "A running count, average, max", "Ties share one balance"],
         "show": ALL, "set": {"stmt": {"title": "acct 106", "rows": ACCT(BAL), "ruler": 2}},
         "beats": [
             {"say": "PostgreSQL sorts one time and carries the sum from row to row: one addition for each row.",
              "voice": "Postgres sorts one time and carries the sum from row to row: one addition for each row.",
              "mark": ["stmt"], "set": {"stmt": {"ruler": 3}}, "notes": [["top", "one addition for each row", "mint"]]},
             {"say": "A correlated subquery adds the earlier entries again for each line. That is about n squared over two additions.",
              "mark": ["mia"], "notes": [["right", "subquery: n²/2 additions", "danger"]]},
             {"say": "The last balance equals the stored balance of the account. That is a cheap check that the stored copy and the entries agree.",
              "mark": ["stmt"], "set": {"stmt": {"hot": [4], "ruler": 4}}},
             {"say": "For the statements of all accounts, add `PARTITION BY account_id`. The running sum then starts again at each account.",
              "voice": "For the statements of all accounts, add partition by account id. The running sum then starts again at each account.",
              "mark": ["stmt"]},
             {"say": "The set of rows that the sum reads is the frame of the window. End the `ORDER BY` with a unique column, as `entry_id` is here.",
              "voice": "The set of rows that the sum reads is the frame of the window. End the order by with a unique column, as entry id is here.",
              "mark": ["stmt"], "set": {"stmt": {"cover": [3, 4], "ruler": 2}}, "notes": [["left", "the frame: up to here", "sand"]]},
             {"say": "With `ORDER BY created_at` alone, the default frame takes in each row with the same time. Tied rows then show one balance.",
              "voice": "With order by created at, alone, the default frame takes in each row with the same time. Tied rows then show one balance.",
              "mark": ["stmt"], "notes": [["left", "ties share a balance", "danger"]]},
         ]},
        # ================= part 5: filter on a window one level up
        {"part": 4, "title": "A window function in WHERE is an error",
         "chips": ["`WHERE ... rank() OVER (...) = 1`", "`window functions are not allowed in WHERE`", "No result exists yet"],
         "show": ALL, "set": {"stmt": {"title": "card 8", "rows": [["pay 17", ""], ["pay 18", "02:10"]]}},
         "code": {"title": "psql, database course", "lines": cut("box5 run_try4_1",
             "SELECT payment_id, merchant_id, amount_minor",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "  AND rank() OVER (PARTITION BY merchant_id",
             "    ORDER BY amount_minor DESC) = 1;",
             "ERROR:  window functions are not allowed",
             "  in WHERE")},
         "beats": [
             {"say": "To finish the duplicate finder, Mia keeps only the rows with a gap of 5 minutes or less.",
              "voice": "To finish the duplicate finder, Mia keeps only the rows with a gap of five minutes or less.",
              "mark": ["mia"], "notes": [["top", "keep 5 minutes or less", "plain"]]},
             {"say": "She puts the window function in `WHERE`, as with any other condition.",
              "mark": ["stmt"], "line": [2, 3, 4]},
             {"say": "The query fails: window functions are not allowed in `WHERE`.",
              "mark": ["stmt"], "line": [5, 6], "set": {"stmt": {"red": [0, 1]}}, "notes": [["left", "an error in WHERE", "danger"]]},
             {"say": "Why? The answer is in the order in which PostgreSQL runs the parts of a query.",
              "voice": "Why? The answer is in the order in which Postgres runs the parts of a query.",
              "mark": ["mia"]},
         ]},
        {"part": 4, "title": "The window runs after WHERE and GROUP BY",
         "chips": ["WHERE, GROUP BY, HAVING, window", "Then DISTINCT, ORDER BY, LIMIT", "No QUALIFY in PostgreSQL 18"],
         "flat": {"svg": SEQ_ORDER},
         "beats": [
             {"say": "Here is the order, from top to bottom. First, `WHERE` decides which rows go on.",
              "voice": "Here is the order, from top to bottom. First, where decides which rows go on.",
              "n": 1, "hi": ["m0"]},
             {"say": "The PostgreSQL 18 docs say that window functions run after grouping, aggregation and `HAVING`.",
              "voice": "The Postgres eighteen docs say that window functions run after grouping, aggregation and having.",
              "n": 2, "hi": ["m1"]},
             {"say": "The window functions are part of the select list. They come before `DISTINCT`, `ORDER BY` and `LIMIT`.",
              "n": 3, "hi": ["m2"]},
             {"say": "So while `WHERE` runs, no window result exists. The filter must go one level up, to an outer query.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Some databases have a `QUALIFY` clause for this. On the test Mac, `QUALIFY` gave a syntax error in PostgreSQL 18.",
              "voice": "Some databases have a qualify clause for this. On the test Mac, qualify gave a syntax error in Postgres eighteen.",
              "n": 4, "hi": ["m3"]},
         ]},
        {"part": 4, "title": "One level up, only payment 18 is left",
         "chips": ["A subquery, then `WHERE since_prev`", "One row: payment 18", "Two WHERE clauses, two jobs"],
         "callout": ["warn", "Rule", "Compute the window in a subquery, and filter in the query around it."],
         "show": ALL, "set": {"stmt": {"title": "card 8", "rows": [["pay 17", ""], ["pay 18", "02:10"]]}},
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT payment_id, card_id, created_at",
             "FROM (SELECT payment_id, card_id, ...",
             "  created_at - lag(created_at) OVER (",
             "    PARTITION BY card_id, merchant_id, ...",
             "    ORDER BY created_at) AS since_prev",
             "  FROM payments",
             "  WHERE status = 'succeeded') AS s",
             "WHERE since_prev <= interval '5 minutes';")},
         "beats": [
             {"say": "So Mia computes the window in a subquery. Then she filters on its result in the query around it.",
              "mark": ["mia"], "line": [1, 2, 3, 4, 7]},
             {"say": "On the test Mac, it returned one row: payment 18.",
              "voice": "On the test Mac, it returned one row: payment eighteen.",
              "mark": ["stmt"], "set": {"stmt": {"rows": [["pay 18", "02:10"]], "hot": [0]}}, "move": [[S_M, "back", 0]],
              "notes": [["left", "one row: payment 18", "mint"]]},
             {"say": "The two `WHERE` clauses do different jobs. The inner one runs before the window, and it decides which rows the window sees.",
              "voice": "The two where clauses do different jobs. The inner one runs before the window, and it decides which rows the window sees.",
              "mark": ["stmt"], "line": [6]},
             {"say": "So a failed attempt is never the charge before. The outer one runs after the window.",
              "mark": ["stmt"], "line": [7]},
         ]},
        {"part": 4, "title": "A window can sit on top of GROUP BY",
         "chips": ["`sum(sum(amount_minor)) OVER (...)`", "The last month shows 720455", "Read it from the inside out"],
         "show": ALL, "set": {"stmt": {"title": "By month", "rows": [["Jan", "184315"], ["Feb", "249659"], ["Mar", "460791"], ["Apr", "589671"], ["Jun", "720455"]]}},
         "code": {"title": "Output of the month query", "lines": cut("box5 run_try4_1",
             "   month    | volume | year_to_date",
             " 2026-01-01 | 184315 |       184315",
             " 2026-02-01 |  65344 |       249659",
             " 2026-03-01 | 211132 |       460791",
             " 2026-04-01 | 128880 |       589671",
             " 2026-05-01 |  83909 |       673580",
             " 2026-06-01 |  46875 |       720455",
             "(6 rows)")},
         "beats": [
             {"say": "The same order lets a window sit on top of a `GROUP BY`. Mia wants the money of each month, and the year so far.",
              "voice": "The same order lets a window sit on top of a group by. Mia wants the money of each month, and the year so far.",
              "mark": ["page"]},
             {"say": "Read `sum(sum(amount_minor))` from the inside out. The inner `sum` is one value for each month group.",
              "voice": "Read sum of sum of amount minor from the inside out. The inner sum is one value for each month group.",
              "mark": ["page"], "line": [0, 1, 2, 3]},
             {"say": "The outer `sum` is a running total over the month rows. The last month showed 720455.",
              "voice": "The outer sum is a running total over the month rows. The last month showed seven hundred twenty thousand four hundred fifty-five.",
              "mark": ["stmt"], "line": [6], "set": {"stmt": {"hot": [4]}}, "notes": [["left", "June: 720455", "plain"]]},
             {"say": "But each window sorts its rows. What does that sort cost on a large table?",
              "mark": ["mia"]},
         ]},
        {"part": 4, "title": "The price of a window is a sort",
         "chips": ["`WindowAgg` over a `Sort`", "33,312 kB on disk", "684 to 695 ms against 71 to 75"],
         "show": ALL, "set": {"stmt": {"title": "Volt", "rows": [["pay 3", "1"], ["pay 17", "5"], ["pay 18", "5"], ["pay 19", "5"]]}},
         "code": {"title": "Output of EXPLAIN ANALYZE", "lines": cut("box5 run_try4_1",
             " WindowAgg (actual time=383.105..651.665 ...",
             "  ->  Sort (actual time=383.082..444.707 ...",
             "    Sort Key: merchant_id, amount_minor DESC",
             "  Sort Method: external merge  Disk: 33312kB",
             " Execution Time: 684.010 ms",
             " Finalize GroupAggregate (actual ...",
             " Execution Time: 71.315 ms")},
         "beats": [
             {"say": "The large data set has 1,000,478 payments at 2,500 merchants. Mia ranks the payments of each merchant.",
              "voice": "The large data set has one million four hundred seventy-eight payments at two thousand five hundred merchants. Mia ranks the payments of each merchant.",
              "mark": ["stmt"], "line": [0]},
             {"say": "The rank sorted all rows and wrote 33,312 kilobytes to disk. The sort did not fit in `work_mem`, 4 megabytes.",
              "voice": "The rank sorted all rows and wrote thirty-three thousand three hundred twelve kilobytes to disk. The sort did not fit in work mem, four megabytes.",
              "mark": ["stmt"], "line": [1, 2, 3], "notes": [["right", "sort on disk: 33312 kB", "danger"]]},
             {"say": "It took 684 to 695 milliseconds in three runs.",
              "voice": "It took six hundred eighty-four to six hundred ninety-five milliseconds in three runs.",
              "mark": ["mia"], "line": [4]},
             {"say": "The summary page, a `GROUP BY` on the same column, took 71 to 75 milliseconds.",
              "voice": "The summary page, a group by on the same column, took seventy-one to seventy-five milliseconds.",
              "mark": ["page"], "line": [5, 6], "notes": [["right", "summary: 71 to 75 ms", "plain"]]},
             {"say": "So use a window when each row must stay. When one line for each group is enough, the summary page is faster.",
              "mark": ["page"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text xml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.sql.l06.*'",
             "src/main/resources/sfz/sql/l06/payment_places.sql",
             "src/main/resources/sfz/sql/l06/duplicate_charges.sql",
             "src/main/resources/sfz/sql/l06/merchant_running_volume.sql",
             "./gradlew :sql:test --tests 'sfz.sql.l06.*'",
             "duplicate_charges finds the one double charge()",
             "tests=\"6\" skipped=\"0\" failures=\"0\" errors=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 6 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all six tests failed at first.",
              "line": [3]},
             {"say": "Fix the leaderboard so that ties share a place. Fix the double-charge finder, and the running total of each merchant.",
              "line": [4, 5, 6]},
             {"say": "Run the tests again. With the reference answer, all 6 tests passed, with 0 failures.",
              "voice": "Run the tests again. With the reference answer, all six tests passed, with zero failures.",
              "line": [7, 8, 9]},
             {"say": "Each exercise has a second test that adds rows first. So an answer that you type by hand fails.",
              "line": [8]},
         ]},
        {"part": 4, "title": "Farid sees his balance, and support finds him",
         "chips": ["`PARTITION BY` with the right columns", "12002, then 31001", "`row_number` with ties"],
         "show": BASE, "set": {"stmt": {"title": "acct 106", "rows": ACCT(BAL), "hot": [2, 3]}},
         "beats": [
             {"say": "Back to Farid. His statement shows 12002 after the double charge, and 31001 after the refund.",
              "voice": "Back to Farid. His statement shows twelve thousand and two after the double charge, and thirty-one thousand and one after the refund.",
              "mark": ["farid"], "move": [[F_S, "req", 0]], "notes": [["left", "12002, then 31001", "mint"]]},
             {"say": "Mia found his case with one window, one level down, and one filter, one level up.",
              "mark": ["mia"], "move": [[S_M, "back", 0]], "notes": [["top", "support finds his case", "mint"]]},
             {"say": "In your code, a loop over a sorted list with a variable that carries a sum is the same job. In SQL, the database can filter and page on the result.",
              "voice": "In your code, a loop over a sorted list with a variable that carries a sum is the same job. In S Q L, the database can filter and page on the result.",
              "mark": ["stmt"]},
             {"say": "Look at each `PARTITION BY`. Do its columns mean the same thing, in words?",
              "mark": ["stmt"], "notes": [["top", "which columns mean the same?", "sand"]]},
             {"say": "And look for `row_number()` with an `ORDER BY` that is not unique. Its results can change between runs.",
              "mark": ["stmt"], "notes": [["left", "end with a unique column", "mint"]]},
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
    out = ROOT / "content/story/sql-06.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
