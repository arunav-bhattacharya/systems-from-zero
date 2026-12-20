#!/usr/bin/env python3
"""The story video of sql-04, "Aggregation: GROUP BY, FILTER, ROLLUP and GROUPING SETS": writes
content/story/sql-04.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/sql04_stage.py):
the same desk of receipts, the same clerk and the same trays, and it plays alone.

The plan:
- The place: the books of your card company. A shoebox holds the receipts of the payments, and each shop wants its own total. Anna sorts the receipts into one labelled tray for each shop.
- The people: Anna, who sorts the receipts and writes the totals (the database); the fraud team and the report, who ask the questions and have no names.
- The stake: one day the tray of Harbor Hotel shows 48000 too much, five other trays are right, and nobody sees an error.
- Steps 1 to 4 (part 1): an aggregate folds rows into one (30 payments, 720455); eight queries or rows shipped out against one GROUP BY; ten March receipts become four trays; one line stands for a whole tray: only keys and aggregates in the select list, no rows no tray (6 lines, not 8), aggregates skip NULL.
- Steps 5 to 7 (part 2): WHERE cannot count, because no tray exists yet; HAVING sets trays aside after the fold (merchants 1, 4 and 5), and it runs before the select list; a group by month needs a time zone: payment 23 moves to March in New York time.
- Steps 8 to 10 (part 3): WHERE keeps only the failed receipts and the trays of shops with no failure vanish; FILTER keeps each tray and counts only the receipts that it names; the rate traps: integer division (12, not 12.5), division by zero and nullif, count(*) against count(p.payment_id) after a LEFT JOIN.
- Steps 11 to 13 (part 4): GROUPING SETS and ROLLUP stack the trays into subtotals and a grand total (11 lines, US 38804, total 720455; CUBE 17 lines); coalesce labels two lines all in the second quarter; GROUPING() labels only the real subtotal.
- Steps 14 to 16 (part 5): the join with refunds puts a photocopy of payment 5 into the hotel tray (383500, not 335500); sum(DISTINCT) is no fix (825 for 1375, 302348 for 340346); fold the refunds to one line for each payment, then join (6 payments, 335500 paid, 18000 refunded).
- Steps 17 and 18: how to do it on your computer (the lab, 6 tests); the return.
- The first fix that fails: filter with WHERE (it cannot count, and it drops the shops with no failure); label the subtotal with coalesce; remove the photocopy with sum(DISTINCT).
- The turn: filter after the fold (HAVING), count inside the tray (FILTER), label with GROUPING, and fold the refunds to one line for each payment before the join.
- The real thing: the psql boxes (GROUP BY status and merchant, the error of a bare column, HAVING, the monthly query, the channel pivot and the rates, the ROLLUP and the two all lines, the paid and paid_distinct columns) and the three lab queries, in code panels.
- The cost or the limit: a shop with no rows gets no line; a month depends on the time zone; a rate needs 100.0 and nullif; a picture of the tray breaks at the join: a person sees the photocopy, and GROUP BY adds it.
- The return: next month each receipt is in its tray one time. In your code, look for a sum that runs after a join to a child table.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql04_stage import STAGE          # noqa: E402

LAB = ROOT / "labs/sql/src"
LESSON = json.loads((ROOT / "content/lessons/sql-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _lab(where, name):
    return (LAB / f"{where}/resources/sfz/sql/l04/{name}.sql").read_text()


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "status_ok": _lab("solution", "merchant_status_report"), "rollup_ok": _lab("solution", "quarterly_channel_rollup"),
    "spend": _lab("main", "customer_net_spend"), "spend_ok": _lab("solution", "customer_net_spend"),
    "task": "cd labs && " + LESSON["lab"]["run"],
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}


def cut(where, *lines):
    """A panel: each line, without its indent, without a "..." at either end and with runs of spaces made one, is in
    one of the sources `where`."""
    keys = where.split()
    sq = lambda t: re.sub(r"\s+", " ", t)
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


A4, A5, A1, A7 = "a4", "a5", "a1", "a7"
TRAYS = ["e4", "e5", "e1", "e7"]
BASE = ["box", "anna"] + TRAYS
EMPTY = {"receipts": 0, "total": "", "copy": False, "bad": False}
CLEAR = dict({k: dict(EMPTY) for k in TRAYS}, box={"fill": 3})
FULL = dict({k: {"receipts": 3, "total": "", "copy": False, "bad": False} for k in TRAYS}, box={"fill": 0})
FULL["e7"]["receipts"] = 1


def with_(base, **kw):
    out = json.loads(json.dumps(base))
    for k, v in kw.items():
        out[k] = dict(out.get(k, {}), **v)
    return out


things = json.loads(json.dumps(STAGE["things"]))

STORY = {
    "slug": "sql-04", "lesson": "sql-04", "section": 0,
    "title": "Receipts, trays and one photocopy: aggregation",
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
        # ================= part 1: GROUP BY sorts rows into groups and folds each group
        {"part": 0, "title": "Each shop wants its own total",
         "chips": ["`count(*)`, `sum(amount_minor)`", "30 payments, 720455", "One day a total is too high"],
         "show": BASE, "set": CLEAR,
         "code": {"title": "psql, on the test Mac", "lines": cut("text",
             "SELECT count(*), sum(amount_minor)",
             "FROM payments WHERE status = 'succeeded'")},
         "beats": [
             {"say": "These are the books of your card company. A shoebox holds a paper receipt for each payment.",
              "mark": ["box"], "notes": [["top", "one receipt per payment", "sand"]]},
             {"say": "Anna keeps the books. Each shop wants its own total, and the fraud team wants counts.",
              "mark": ["anna"], "notes": [["top", "Anna: the database", "sand"]]},
             {"say": "One day, the total of Harbor Hotel is too high, and nobody sees an error. That is where this story goes.",
              "mark": ["e5"], "notes": [["right", "the hotel: too high", "danger"]]},
             {"say": "First, the simple fold. An aggregate function takes many values and returns one: a count, a sum, an average, a minimum or a maximum.",
              "mark": ["box"], "line": [0, 1]},
             {"say": "Over all succeeded payments, the count was 30 and the sum was 720455 cents.",
              "voice": "Over all succeeded payments, the count was thirty and the sum was seven hundred twenty thousand four hundred fifty-five cents.",
              "mark": ["box"], "line": [0, 1], "notes": [["left", "30 rows, 720455", "plain"]]},
         ]},
        {"part": 0, "title": "One fold in the database beats eight queries",
         "chips": ["`GROUP BY merchant_id`", "One group for each value", "Eight round trips, or all rows out"],
         "show": BASE, "set": CLEAR,
         "beats": [
             {"say": "Each shop wants its own total. Eight queries, one for each merchant, cost eight round trips.",
              "mark": ["anna"], "notes": [["top", "8 queries: 8 round trips", "danger"]]},
             {"say": "A fetch of each receipt into the service, with the sums there, ships each row out of the database.",
              "mark": ["box"], "notes": [["top", "each row shipped out", "danger"]]},
             {"say": "So Anna does the work where the receipts live. She sorts them into one tray for each shop.",
              "mark": ["anna"], "move": [[A4, "write", 0], [A5, "write", 250], [A1, "write", 500], [A7, "write", 750]]},
             {"say": "In the code, that is `GROUP BY merchant_id`. It makes one group for each value of the key, and it runs each aggregate on each group.",
              "voice": "In the code, that is group by merchant I D. It makes one group for each value of the key, and it runs each aggregate on each group.",
              "mark": ["anna"], "notes": [["top", "a tray: one group", "sand"]]},
             {"say": "Each tray becomes one line, and the total on its label is the aggregate.",
              "mark": ["e4"]},
         ]},
        {"part": 0, "title": "Ten March receipts become four trays",
         "chips": ["`WHERE status = 'succeeded'`", "8 rows, 4 lines", "Payments 15 and 20 drop out"],
         "show": BASE, "set": CLEAR,
         "code": {"title": "Output on the test Mac", "lines": cut("text",
             "| merchant_id | count | sum |",
             "| 1 | 1 | 5310 |",
             "| 4 | 3 | 56997 |",
             "| 5 | 3 | 147500 |",
             "| 7 | 1 | 1325 |")},
         "beats": [
             {"say": "Take the 10 receipts of March. Anna drops payment 15, which failed, and payment 20, which is pending.",
              "voice": "Take the ten receipts of March. Anna drops payment fifteen, which failed, and payment twenty, which is pending.",
              "mark": ["box"], "set": {"box": {"fill": 2}}, "notes": [["top", "10 receipts, 8 left", "plain"]]},
             {"say": "She sorts the 8 receipts that are left into trays, and writes the total on each label.",
              "voice": "She sorts the eight receipts that are left into trays, and writes the total on each label.",
              "mark": ["anna"], "line": [0],
              "set": {"box": {"fill": 0}, "e4": {"receipts": 3, "total": "56997"}, "e5": {"receipts": 3, "total": "147500"},
                      "e1": {"receipts": 1, "total": "5310"}, "e7": {"receipts": 1, "total": "1325"}},
              "move": [[A4, "write", 0], [A5, "write", 250], [A1, "write", 500], [A7, "write", 750]]},
             {"say": "Four trays: shop 1 with 1 receipt, shop 4 with 3, shop 5 with 3, and shop 7 with 1.",
              "voice": "Four trays: shop one with one receipt, shop four with three, shop five with three, and shop seven with one.",
              "mark": ["e4", "e5"], "line": [1, 2, 3, 4]},
             {"say": "The hotel tray, shop 5, holds 147500 cents. Each receipt is a row, each tray is a group, and the shop is the key.",
              "voice": "The hotel tray, shop five, holds one hundred forty-seven thousand five hundred cents. Each receipt is a row, each tray is a group, and the shop is the key.",
              "mark": ["e5"], "line": [3], "notes": [["right", "shop 5: 147500", "mint"]]},
         ]},
        {"part": 0, "title": "One line stands for a whole tray",
         "chips": ["Keys and aggregates only", "6 lines, not 8", "A bare column is an error"],
         "show": BASE, "set": with_(CLEAR, e4={"receipts": 3, "total": "56997"}, e5={"receipts": 3, "total": "147500"},
                                    e1={"receipts": 1, "total": "5310"}, e7={"receipts": 1, "total": "1325"}, box={"fill": 0}),
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "SELECT merchant_id, status, count(*)",
             "  FROM payments GROUP BY merchant_id;",
             "column \"payments.status\" must...",
             "  ...appear in the GROUP BY clause or be...",
             "  ...used in an aggregate function")},
         "beats": [
             {"say": "One line stands for a whole tray. So the line can hold only the key and the aggregates.",
              "mark": ["e4"]},
             {"say": "Omit that rule and ask for the status, and the query fails. The status must appear in the group by clause, or in an aggregate.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4], "notes": [["top", "a bare column: error", "danger"]]},
             {"say": "Grouped by the primary key of the merchants, the query can also show the name, because the key decides it.",
              "mark": ["anna"]},
             {"say": "A tray exists only when a receipt has its key. Shops 6 and 8 sold nothing, so over all payments the query returned 6 lines, not 8.",
              "voice": "A tray exists only when a receipt has its key. Shops six and eight sold nothing, so over all payments the query returned six lines, not eight.",
              "mark": ["anna"], "notes": [["top", "no rows, no tray", "plain"]]},
             {"say": "Aggregates skip NULL, and a sum over no rows is NULL. Then the fraud team wants only the busy shops.",
              "voice": "Aggregates skip null, and a sum over no rows is null. Then the fraud team wants only the busy shops.",
              "mark": ["box"]},
         ]},
        # ================= part 2: WHERE before the fold, HAVING after it
        {"part": 1, "title": "WHERE cannot count, because no tray exists yet",
         "chips": ["`WHERE count(*) > 5`", "aggregate functions not allowed", "The query stops"],
         "show": BASE, "set": CLEAR,
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "SELECT merchant_id, count(*) FROM payments",
             "  WHERE count(*) > 5 GROUP BY merchant_id;",
             "ERROR: aggregate functions are not...",
             "  ...allowed in WHERE")},
         "beats": [
             {"say": "The fraud team wants the shops with more than five succeeded payments.",
              "mark": ["box"], "set": {"box": {"fill": 3}}, "notes": [["top", "more than five", "plain"]]},
             {"say": "Anna tries to filter by the count before she sorts. Make a guess: what happens?",
              "mark": ["anna"], "line": [0, 1]},
             {"say": "It fails: aggregate functions are not allowed in WHERE.",
              "voice": "It fails: aggregate functions are not allowed in the where clause.",
              "mark": ["anna"], "line": [2, 3], "notes": [["top", "not allowed in WHERE", "danger"]]},
             {"say": "The logical order explains it: FROM, WHERE, GROUP BY, HAVING, then the select list. WHERE looks at one row at a time.",
              "voice": "The logical order explains it: from, where, group by, having, then the select list. The where clause looks at one row at a time.",
              "mark": ["box"], "notes": [["top", "WHERE: one row each", "sand"]]},
             {"say": "When WHERE runs, no tray exists, so no count exists.",
              "voice": "When the where clause runs, no tray exists, so no count exists.",
              "mark": ["e4"]},
         ]},
        {"part": 1, "title": "HAVING sets trays aside after the fold",
         "chips": ["`HAVING count(*) > 5`", "Merchants 1, 4 and 5", "`HAVING volume` is an error"],
         "show": BASE, "set": with_(FULL, e1={"receipts": 3}),
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT merchant_id, count(*) AS payments",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "GROUP BY merchant_id",
             "HAVING count(*) > 5",
             "ORDER BY merchant_id;")},
         "beats": [
             {"say": "So Anna sorts first, counts each tray, and then sets aside the small trays. That later filter is the `HAVING` clause.",
              "voice": "So Anna sorts first, counts each tray, and then sets aside the small trays. That later filter is the having clause.",
              "mark": ["e7"], "dim": ["e7"], "line": [3, 4], "move": [[A7, "back", 0, "back"]], "notes": [["top", "HAVING: after the fold", "mint"]]},
             {"say": "Shops 1, 4 and 5 pass, with 7, 7 and 6 payments.",
              "voice": "Shops one, four and five pass, with seven, seven and six payments.",
              "mark": ["e4", "e5"], "dim": ["e7"], "set": {"e4": {"total": "7"}, "e5": {"total": "6"}, "e1": {"total": "7"}},
              "notes": [["left", "shop 4: 7", "mint"], ["right", "shop 5: 6", "mint"]]},
             {"say": "A rule on single rows, such as the status, stays in `WHERE`. Then Anna drops those rows before she sorts.",
              "voice": "A rule on single rows, such as the status, stays in the where clause. Then Anna drops those rows before she sorts.",
              "mark": ["box"], "dim": ["e7"], "line": [2]},
             {"say": "`HAVING` runs before the select list. So `HAVING volume > 100000` failed: the column volume does not exist.",
              "voice": "Having runs before the select list. So having volume over one hundred thousand failed: the column volume does not exist.",
              "mark": ["anna"], "dim": ["e7"], "notes": [["top", "volume does not exist", "danger"]]},
             {"say": "Write the aggregate again: `HAVING sum(amount_minor) > 100000`.",
              "voice": "Write the aggregate again: having the sum of the amount over one hundred thousand.",
              "mark": ["anna"], "dim": ["e7"]},
         ]},
        {"part": 1, "title": "A month total depends on the time zone",
         "chips": ["`to_char(created_at, 'YYYY-MM')`", "3 of 6 months pass", "Payment 23 changes month"],
         "show": BASE, "set": CLEAR,
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "SELECT to_char(created_at, 'YYYY-MM')",
             "  AS month, count(*) AS payments, ...",
             "GROUP BY month",
             "HAVING sum(amount_minor) > 100000",
             " 2026-01 |        5 | 184315",
             " 2026-03 |        8 | 211132",
             " 2026-04 |        5 | 128880")},
         "beats": [
             {"say": "Anna can also sort by an expression, such as the month of each receipt.",
              "mark": ["anna"], "line": [0, 1, 2], "move": [[A4, "write", 0], [A5, "write", 250], [A1, "write", 500]]},
             {"say": "With the same `HAVING`, she kept 3 of the 6 months: January, March and April.",
              "voice": "With the same having clause, she kept three of the six months: January, March and April.",
              "mark": ["e4", "e5"], "line": [3, 4, 5, 6], "notes": [["top", "3 of 6 months", "mint"]]},
             {"say": "The month comes from the time zone of the session, UTC in the course container. That choice moves money between months.",
              "voice": "The month comes from the time zone of the session, U T C in the course container. That choice moves money between months.",
              "mark": ["box"], "notes": [["top", "session zone: Etc/UTC", "sand"]]},
             {"say": "Payment 23 is at midnight on 1 April in UTC. In New York time, it is 20:00 on 31 March.",
              "voice": "Payment twenty-three is at midnight on the first of April in U T C. In New York time, it is eight at night on the thirty-first of March.",
              "mark": ["box"], "notes": [["top", "payment 23: March in NY", "danger"]]},
             {"say": "So a report in New York time counts it in March. Write the zone that the business means into the query.",
              "mark": ["anna"], "notes": [["top", "write the zone", "mint"]]},
             {"say": "Then the fraud team wants the failures next to the successes, on one line for each shop.",
              "mark": ["anna"]},
         ]},
        # ================= part 3: FILTER keeps the group and counts only the rows it names
        {"part": 2, "title": "WHERE drops the trays of shops with no failure",
         "chips": ["`WHERE status = 'failed'`", "3 lines: shops 2, 4 and 7", "A group with no match vanishes"],
         "show": BASE, "set": FULL,
         "beats": [
             {"say": "The fraud team wants one line for each shop, with its succeeded and failed counts side by side.",
              "mark": ["anna"], "notes": [["top", "two counts per shop", "plain"]]},
             {"say": "A group by merchant and status has the numbers, but in rows: shop 2 gets two lines. Values of rows turned into columns are a pivot.",
              "voice": "A group by merchant and status has the numbers, but in rows: shop two gets two lines. Values of rows turned into columns are a pivot.",
              "mark": ["anna"], "notes": [["top", "a pivot: rows to columns", "sand"]]},
             {"say": "First, Anna keeps only the failed receipts, and then she sorts. Make a guess: how many trays are left?",
              "mark": ["box"]},
             {"say": "Only 3: shops 2, 4 and 7. Shops 1 and 5 had no failure, so their trays vanish.",
              "voice": "Only three: shops two, four and seven. Shops one and five had no failure, so their trays vanish.",
              "mark": ["e4", "e7"], "dim": ["e1", "e5"], "notes": [["top", "WHERE failed: 3 lines", "danger"]]},
             {"say": "A condition in `WHERE` removes the rows from each aggregate. A tray that loses all its receipts disappears.",
              "voice": "A condition in the where clause removes the rows from each aggregate. A tray that loses all its receipts disappears.",
              "mark": ["e1"], "dim": ["e1", "e5"]},
         ]},
        {"part": 2, "title": "FILTER counts only the receipts that it names",
         "chips": ["`count(*) FILTER (WHERE ...)`", "6 lines, shop 1 at 0", "Each group is read one time"],
         "show": BASE, "set": FULL,
         "code": {"title": "a pivot with FILTER", "lines": cut("text",
             "SELECT merchant_id,",
             "count(*) FILTER (WHERE status = 'succeeded')",
             "  AS succeeded,",
             "count(*) FILTER (WHERE status = 'failed')",
             "  AS failed,",
             "count(*) AS total",
             "FROM payments",
             "GROUP BY merchant_id;")},
         "beats": [
             {"say": "So Anna keeps each tray, and puts the condition on each count. Each count reads only the receipts that it names.",
              "mark": ["anna"], "line": [1, 2, 3, 4]},
             {"say": "In the code, that is `FILTER`. Each group is read one time, and the three counts keep different rows of it.",
              "voice": "In the code, that is filter. Each group is read one time, and the three counts keep different rows of it.",
              "mark": ["anna"], "line": [0, 1, 2, 3, 4, 5, 6, 7], "notes": [["top", "FILTER: 6 lines", "mint"]]},
             {"say": "Shop 1 now shows 0 failed, next to its good receipts.",
              "voice": "Shop one now shows zero failed, next to its good receipts.",
              "mark": ["e1"], "set": {"e1": {"total": "0"}}, "line": [3, 4], "notes": [["left", "shop 1: 0 failed", "mint"]]},
             {"say": "Without `FILTER`, a sum of a `CASE` that gives 1 or 0 gives the same numbers.",
              "voice": "Without filter, a sum of a case expression that gives one or zero gives the same numbers.",
              "mark": ["e1"]},
         ]},
        {"part": 2, "title": "A rate needs 100.0 and nullif",
         "chips": ["`round(100.0 * ... / nullif(..., 0), 1)`", "12, then 12.5", "`division by zero`"],
         "show": BASE, "set": FULL,
         "code": {"title": "merchant_status_report.sql", "lines": cut("status_ok",
             "LEFT JOIN payments p ON p.merchant_id = ...",
             "count(p.payment_id) AS payments,",
             "round(100.0 * count(*) FILTER (WHERE...",
             "  ...p.status = 'failed')",
             "  / nullif(count(p.payment_id), 0), 1)",
             "  AS failed_pct")},
         "beats": [
             {"say": "Now the failure rate: shop 4 failed 1 payment of 8. Integer division gave 12, not 12.5.",
              "voice": "Now the failure rate: shop four failed one payment of eight. Integer division gave twelve, not twelve point five.",
              "mark": ["e4"], "set": {"e4": {"total": "12"}}, "notes": [["left", "shop 4: 12", "danger"]]},
             {"say": "Write `100.0 *`, and round to one place. Then it gave 12.5.",
              "voice": "Write one hundred point zero times, and round to one place. Then it gave twelve point five.",
              "mark": ["e4"], "set": {"e4": {"total": "12.5"}}, "line": [2, 3, 4, 5], "notes": [["left", "shop 4: 12.5", "mint"]]},
             {"say": "A shop with no payments puts 0 under the fraction, and a division by zero fails. `nullif` turns that 0 into NULL, and a division by NULL gives NULL.",
              "voice": "A shop with no payments puts zero under the fraction, and a division by zero fails. Null if turns that zero into null, and a division by null gives null.",
              "mark": ["anna"], "line": [4], "notes": [["top", "nullif(x, 0)", "mint"]]},
             {"say": "The lab adds a `LEFT JOIN` from the merchants. Shops 6 and 8 then get one row of NULLs each.",
              "voice": "The lab adds a left join from the merchants. Shops six and eight then get one row of nulls each.",
              "mark": ["anna"], "line": [0]},
             {"say": "`count(*)` counts that row: it showed 1. `count(p.payment_id)` skips the NULL, and it showed 0.",
              "voice": "Count star counts that row: it showed one. The count of the payment I D skips the null, and it showed zero.",
              "mark": ["anna"], "line": [1], "notes": [["top", "count(*) 1, count(col) 0", "plain"]]},
             {"say": "Next, the report wants subtotals by country and one grand total.",
              "mark": ["anna"]},
         ]},
        # ================= part 4: ROLLUP, and GROUPING against coalesce
        {"part": 3, "title": "ROLLUP stacks the trays into subtotals",
         "chips": ["`GROUP BY ROLLUP (country, name)`", "11 lines, total 720455", "Three queries in one"],
         "show": BASE + ["all"], "set": dict(FULL, all={"receipts": 3, "total": "", "bad": False}),
         "code": {"title": "psql, database course", "lines": cut("text box4",
             "GROUP BY GROUPING SETS ((m.country_code,...",
             "  ...m.name), (m.country_code), ())",
             "GROUP BY ROLLUP (m.country_code, m.name)")},
         "beats": [
             {"say": "The report wants the volume of each shop, a subtotal for each country and a grand total.",
              "mark": ["all"], "notes": [["top", "shop, country, all", "plain"]]},
             {"say": "Three queries glued with `UNION ALL` repeat the same work three times. So Anna stacks the trays in bigger groups.",
              "voice": "Three queries glued with union all repeat the same work three times. So Anna stacks the trays in bigger groups.",
              "mark": ["anna"]},
             {"say": "Each part groups by a different set of keys, a grouping set. The empty set is one group of all rows: the grand total.",
              "mark": ["all"], "line": [0, 1], "notes": [["top", "() : the grand total", "sand"]]},
             {"say": "A ladder where each set drops the last key has a short form: `ROLLUP`. On the test Mac it returned 11 lines.",
              "voice": "A ladder where each set drops the last key has a short form: roll up. On the test Mac it returned eleven lines.",
              "mark": ["all"], "line": [2], "set": {"all": {"total": "720455"}}, "notes": [["top", "ROLLUP: 11 lines", "mint"]]},
             {"say": "That is 6 shops, 4 country subtotals and the grand total of 720455. The US subtotal is 14 payments and 38804.",
              "voice": "That is six shops, four country subtotals and the grand total of seven hundred twenty thousand four hundred fifty-five. The U S subtotal is fourteen payments and thirty-eight thousand eight hundred four.",
              "mark": ["all"], "set": {"all": {"total": "720455"}}, "notes": [["top", "US: 14 payments, 38804", "plain"]]},
             {"say": "`CUBE` gives each combination of the keys. The cube of status and channel returned 17 lines.",
              "voice": "Cube gives each combination of the keys. The cube of status and channel returned seventeen lines.",
              "mark": ["all"], "set": {"all": {"total": "720455"}}},
         ]},
        {"part": 3, "title": "With coalesce, two lines say all",
         "chips": ["`coalesce(channel, 'all')`", "1 payment of 5000, 13 of 264664", "A real NULL looks like a total"],
         "show": BASE + ["all"], "set": dict(FULL, all={"receipts": 3, "total": "", "bad": False}),
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             "coalesce(metadata->>'channel', 'all')",
             "GROUP BY ROLLUP (to_char(created_at, ...",
             "  ...metadata->>'channel')",
             " quarter | channel | count |  sum",
             " 2026-Q2 | all     |     1 |   5000",
             " 2026-Q2 | all     |    13 | 264664")},
         "beats": [
             {"say": "In a subtotal line, a key that the set leaves out shows NULL. The US subtotal has NULL as its shop name, because it stands for three shops.",
              "voice": "In a subtotal line, a key that the set leaves out shows null. The U S subtotal has null as its shop name, because it stands for three shops.",
              "mark": ["all"], "notes": [["top", "a subtotal key: NULL", "plain"]]},
             {"say": "Now one payment with no channel comes into the second quarter. Its own line has a real NULL as its channel.",
              "voice": "Now one payment with no channel comes into the second quarter. Its own line has a real null as its channel.",
              "mark": ["box"], "move": [[A1, "write", 0]], "notes": [["top", "a real NULL key", "plain"]]},
             {"say": "Anna labels each NULL with `coalesce`, as all. Make a guess: how many lines say all in that quarter?",
              "voice": "Anna labels each null with coalesce, as all. Make a guess: how many lines say all in that quarter?",
              "mark": ["all"], "line": [0, 1, 2]},
             {"say": "Two: the real NULL group, 1 payment of 5000, and the subtotal, 13 payments of 264664.",
              "voice": "Two: the real null group, one payment of five thousand, and the subtotal, thirteen payments of two hundred sixty-four thousand six hundred sixty-four.",
              "mark": ["all"], "line": [3, 4, 5], "set": {"all": {"total": "all", "bad": True}},
              "notes": [["left", "all: 1, 5000", "danger"], ["right", "all: 13, 264664", "danger"]]},
             {"say": "A reader adds them up, and the quarter looks bigger than it is.",
              "mark": ["all"], "set": {"all": {"total": "all", "bad": True}}},
         ]},
        {"part": 3, "title": "GROUPING() labels only the real subtotal",
         "chips": ["`CASE WHEN GROUPING(channel) = 1`", "1 for a rolled-up key", "Sort the subtotal last"],
         "show": BASE + ["all"], "set": dict(FULL, all={"receipts": 3, "total": "all", "bad": True}),
         "code": {"title": "quarterly_channel_rollup.sql", "lines": cut("rollup_ok",
             "CASE WHEN GROUPING(channel) = 1",
             "  THEN 'all' ELSE channel END AS channel,",
             "GROUP BY ROLLUP (quarter, channel)",
             "ORDER BY GROUPING(quarter), s.quarter,",
             "  GROUPING(channel), s.channel;")},
         "beats": [
             {"say": "`GROUPING(channel)` returns 1 when the line rolled the channel up. It returns 0 when the line holds a real value, NULL included.",
              "voice": "Grouping of channel returns one when the line rolled the channel up. It returns zero when the line holds a real value, null included.",
              "mark": ["all"], "line": [0], "notes": [["top", "GROUPING: 1 or 0", "sand"]]},
             {"say": "So a `CASE` on `GROUPING` labels only the subtotal as all. The payment with no channel keeps its NULL.",
              "voice": "So a case on grouping labels only the subtotal as all. The payment with no channel keeps its null.",
              "mark": ["all"], "line": [0, 1], "set": {"all": {"total": "all", "bad": False}}, "notes": [["top", "only the subtotal: all", "mint"]]},
             {"say": "Sort with it too. Then each subtotal comes after its own lines, and the grand total comes last.",
              "mark": ["all"], "line": [3, 4], "set": {"all": {"total": "all", "bad": False}}},
             {"say": "The labels are right now. Then the refunds join the hotel tray.",
              "mark": ["e5"], "set": {"all": {"total": "all", "bad": False}}},
         ]},
        # ================= part 5: the join copies a payment
        {"part": 4, "title": "Two refunds copy payment 5 into the hotel tray",
         "chips": ["`LEFT JOIN refunds`, then `sum`", "Harbor Hotel: 383500, not 335500", "No error, five trays right"],
         "show": BASE, "set": with_(FULL, e5={"total": "335500"}),
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT p.merchant_id, count(*) AS rows,",
             "sum(p.amount_minor) AS paid,",
             "sum(r.amount_minor) AS refunded",
             "FROM payments p",
             "LEFT JOIN refunds r ON r.payment_id = ...",
             "WHERE p.status = 'succeeded'",
             "GROUP BY p.merchant_id;")},
         "beats": [
             {"say": "Each refund is a row with its payment id. A payment can have many refunds: one to many.",
              "mark": ["e5"], "notes": [["right", "one payment, many refunds", "plain"]]},
             {"say": "Anna joins the refunds to the receipts, and then she adds up. The hotel has 6 succeeded payments with a sum of 335500.",
              "voice": "Anna joins the refunds to the receipts, and then she adds up. The hotel has six succeeded payments with a sum of three hundred thirty-five thousand five hundred.",
              "mark": ["e5"], "line": [3, 4, 5, 6], "move": [[A5, "write", 0]], "notes": [["right", "hotel: 6, 335500", "plain"]]},
             {"say": "Payment 5, of 48000, has two refunds, 12000 and 6000. So the join makes two rows for it.",
              "voice": "Payment five, of forty-eight thousand, has two refunds, twelve thousand and six thousand. So the join makes two rows for it.",
              "mark": ["e5"], "notes": [["right", "payment 5: two refunds", "plain"]]},
             {"say": "The hotel tray gets a photocopy of payment 5. It showed 7 rows, and a paid total of 383500.",
              "voice": "The hotel tray gets a photocopy of payment five. It showed seven rows, and a paid total of three hundred eighty-three thousand five hundred.",
              "mark": ["e5"], "line": [0, 1], "set": {"e5": {"copy": True, "total": "383500", "bad": True}},
              "notes": [["right", "7 rows, 383500", "danger"]]},
             {"say": "No error came, and five of the six trays were right. A person sees the photocopy, and `GROUP BY` adds it.",
              "voice": "No error came, and five of the six trays were right. A person sees the photocopy, and group by adds it.",
              "mark": ["e5"], "set": {"e5": {"copy": True, "total": "383500", "bad": True}}, "notes": [["top", "GROUP BY adds the copy", "danger"]]},
         ]},
        {"part": 4, "title": "sum(DISTINCT) merges two real payments",
         "chips": ["`sum(DISTINCT p.amount_minor)`", "825 for 1375, 302348 for 340346", "Right only by luck"],
         "show": BASE, "set": with_(FULL, e5={"copy": True, "total": "383500", "bad": True}),
         "code": {"title": "psql, database course", "lines": cut("box5",
             "SELECT p.merchant_id, count(*) AS rows,",
             "  sum(p.amount_minor) AS paid,",
             "  sum(DISTINCT p.amount_minor)",
             "    AS paid_distinct")},
         "beats": [
             {"say": "Anna tries a first fix: add each different amount only one time, with `sum(DISTINCT ...)`.",
              "voice": "Anna tries a first fix: add each different amount only one time, with a distinct sum.",
              "mark": ["anna"], "line": [2, 3]},
             {"say": "For the hotel it gave 335500, but only by luck.",
              "voice": "For the hotel it gave three hundred thirty-five thousand five hundred, but only by luck.",
              "mark": ["e5"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}}, "notes": [["right", "hotel: right by luck", "plain"]]},
             {"say": "Metro Transit paid 275, 275, 275 and 550. The distinct sum gave 825 in place of 1375.",
              "voice": "Metro Transit paid two hundred seventy-five, two hundred seventy-five, two hundred seventy-five and five hundred fifty. The distinct sum gave eight hundred twenty-five in place of one thousand three hundred seventy-five.",
              "mark": ["anna"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}},
              "notes": [["left", "Metro: 825, not 1375", "danger"]]},
             {"say": "Volt Electronics got 302348 in place of 340346. The distinct sum merged two real payments with the same amount.",
              "voice": "Volt Electronics got three hundred two thousand three hundred forty-eight in place of three hundred forty thousand three hundred forty-six. The distinct sum merged two real payments with the same amount.",
              "mark": ["e4"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}, "e4": {"total": "302348", "bad": True}},
              "notes": [["left", "Volt: 302348", "danger"]]},
             {"say": "A distinct count of payment ids is safe, because each id is unique. A sum needs the fold first.",
              "mark": ["anna"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}, "e4": {"total": "302348", "bad": True}}},
         ]},
        {"part": 4, "title": "Fold the refunds first, then join",
         "chips": ["A subquery in `FROM`", "6 payments, 335500, 18000 refunded", "One refund row per payment"],
         "callout": ["insight", "Rule", "Fold the child rows to one row for each parent, then join."],
         "show": BASE, "set": with_(FULL, e5={"copy": True, "total": "383500", "bad": True}),
         "code": {"title": "psql, database course", "lines": cut("text",
             "LEFT JOIN (SELECT payment_id,",
             "  sum(amount_minor) AS refunded",
             "  FROM refunds GROUP BY payment_id) r",
             "  ON r.payment_id = p.payment_id")},
         "beats": [
             {"say": "The fix folds the refunds first. Anna puts the refunds of each payment into one line, and then she joins.",
              "mark": ["anna"], "line": [0, 1, 2]},
             {"say": "In the code, that is a subquery in `FROM`. It returns one row at most for each payment, so the join cannot repeat one.",
              "voice": "In the code, that is a subquery in the from clause. It returns one row at most for each payment, so the join cannot repeat one.",
              "mark": ["e5"], "line": [0, 1, 2, 3], "move": [[A5, "write", 0]]},
             {"say": "The hotel then showed 6 payments, 335500 paid and 18000 refunded.",
              "voice": "The hotel then showed six payments, three hundred thirty-five thousand five hundred paid and eighteen thousand refunded.",
              "mark": ["e5"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}},
              "notes": [["right", "335500 paid, 18000 back", "mint"]]},
             {"say": "Here the picture of the trays breaks. A person throws the photocopy away, and the database does not know that it is a copy.",
              "mark": ["e5"], "set": {"e5": {"copy": False, "total": "335500", "bad": False}}},
         ]},
        # ================= the lab and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text",
             "cd labs",
             "./gradlew :sql:test --tests 'sfz.sql.l04.*'",
             "On the test Mac, all 6 failed.",
             "...sfz/sql/l04/merchant_status_report.sql",
             "...sfz/sql/l04/quarterly_channel_rollup.sql",
             "...sfz/sql/l04/customer_net_spend.sql",
             "All 6 tests in AggregationTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of this lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of this lab with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 6 failed. Each failure prints the expected rows next to yours.",
              "voice": "On the test Mac, all six failed. Each failure prints the expected rows next to yours.",
              "line": [2]},
             {"say": "List all 8 shops with a count for each status and a failure rate. Check shop 4: 12.5.",
              "voice": "List all eight shops with a count for each status and a failure rate. Check shop four: twelve point five.",
              "line": [3]},
             {"say": "Add the quarter subtotals with `ROLLUP`, and label them with `GROUPING()`. Then fold the refunds first in the net spend query.",
              "voice": "Add the quarter subtotals with roll up, and label them with grouping. Then fold the refunds first in the net spend query.",
              "line": [4, 5]},
             {"say": "Run the tests until all 6 pass.",
              "voice": "Run the tests until all six pass.",
              "line": [6]},
         ]},
        {"part": 4, "title": "Next month, each receipt is in its tray once",
         "chips": ["`GROUP BY`, `FILTER`, `ROLLUP`", "The hotel: 335500", "A sum after a join"],
         "show": BASE, "set": with_(CLEAR, e4={"receipts": 3, "total": "56997"}, e5={"receipts": 3, "total": "147500"},
                                    e1={"receipts": 1, "total": "5310"}, e7={"receipts": 1, "total": "1325"}, box={"fill": 0}),
         "code": {"title": "customer_net_spend.sql, the answer", "lines": cut("spend_ok",
             "LEFT JOIN (",
             "  SELECT payment_id, sum(amount_minor)...",
             "  FROM refunds",
             "  GROUP BY payment_id",
             ") AS r ON r.payment_id = p.payment_id")},
         "beats": [
             {"say": "Next month, Anna sorts the receipts again. Each receipt lands in its tray one time, and the hotel total is right.",
              "mark": ["e5"], "move": [[A4, "write", 0], [A5, "write", 250], [A1, "write", 500], [A7, "write", 750]],
              "notes": [["top", "each receipt one time", "mint"]]},
             {"say": "Rows go in `WHERE`, trays go in `HAVING`, and a count of some receipts goes in `FILTER`.",
              "voice": "Rows go in the where clause, trays go in the having clause, and a count of some receipts goes in filter.",
              "mark": ["anna"]},
             {"say": "In your code, look for a sum that runs after a join to a child table, such as order items or refunds.",
              "mark": ["anna"], "notes": [["top", "a sum after a join?", "sand"]]},
             {"say": "Fold the child table to one row for each key in a subquery. Then join it.",
              "mark": ["e5"], "line": [0, 1, 2, 3, 4], "notes": [["top", "fold first, then join", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "something", "anything",
          # names of SQL: HAVING, GROUPING() and a grouping set
          "having", "grouping"}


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
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter outside ASCII in the voice")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in OK_ING:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
                elif len(sent.split()) > 20:
                    print(f"note: step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5:
                    bad.append(f"step {s + 1} beat {b + 1}: a note of {len(n[1].split())} words: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif "flat" not in st and k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/sql-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
