#!/usr/bin/env python3
"""The story video of sql-05, "Subqueries and common table expressions": writes content/story/sql-05.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/sql05_stage.py): the same order service, the
same people and the same objects, and it plays alone.

The plan:
- The place: your order service, the evening before the fraud team wants a report: which payments are larger than usual?
- The people: Omar runs the order service (the main query) and walks the cart (the payments). Nina runs the pricing desk (the subquery). Ben is a worker on the job queue (the last part).
- The stake: the report must be ready and correct in the morning. A question that passes on test data fails the day a customer gets a second amex card, a per-line call takes about 12 hours, and the nightly cleanup loses job 2 with no error.
- Steps 1 to 5 (part 1): the scene and the stake; one question first, the average 24015.17 and 9 payments above it; the InitPlan in EXPLAIN; three shapes (a value, a list after IN, a table in FROM); two amex cards break the one-value rule at run time, and no row gives NULL.
- Steps 6 to 11 (part 2): the average of its own merchant; one call for each cart line is a correlated subquery; SubPlan with loops=30 and 1,110 rows; on 1,000,478 payments a run takes 45 to 49 ms, so about 12 hours; one batch call builds a map of 2,500 averages in 259 to 284 ms; the Hash Join plan, and PostgreSQL rewrites EXISTS and IN but not avg; the trap merchant_id = merchant_id gives 9 rows in place of 12.
- Steps 12 and 13 (part 3): the nested share query reads from the middle out and sums two times; Omar's plan card: WITH volume, total; the same 6 rows, Volt 47.2%.
- Steps 14 to 16 (part 4): a step used one time is pasted in (inlined): one index scan, 0.016 to 0.2 ms; MATERIALIZED copies 930,826 rows to the cabinet, 30,904 kB, 194 to 215 ms; a step used two times is stored by default (CTE volume), 297 to 303 ms against 0.036 to 0.052 ms with NOT MATERIALIZED; the rule.
- Steps 17 to 20 (part 5): two statements lose job 2 (INSERT 0 2, DELETE 3); a sequence diagram of the race and the new snapshot of each statement; one DELETE ... RETURNING inside WITH keeps job 2; the three rules of the docs, 8 and 2, and Repeatable Read.
- Step 21: how to do it on your computer (Docker, psql, the lab: 6 tests fail, then all 6 pass).
- Step 22: the return.
- The first fix that fails: one call for each cart line (the correlated subquery). It is correct, and on the large data it takes about 12 hours. Later, two statements in one transaction for the nightly move.
- The turn: one batch call. Nina computes all averages in one pass and sends back a map, and Omar reads each line one time. For the cleanup, one statement with one snapshot.
- The real thing: the psql boxes and the measured plans (InitPlan, SubPlan with loops, Hash Join, CTE Scan with Rows Removed by Filter, CTE volume), the trap file of the lab, the race output, in code panels.
- The cost or the limit: PostgreSQL rewrites EXISTS and IN for you, but not a subquery with avg; MATERIALIZED hides the condition from the index; NOT MATERIALIZED can run a step two times; a data-modifying WITH sees no changes of its own parts.
- The return: the next morning the report is ready and job 2 waits for the next run. In your code, look for a call that runs one time for each row: a SubPlan with a high loops count in EXPLAIN ANALYZE.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql05_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05")
LESSON = json.loads((ROOT / "content/lessons/sql-05.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "trap": (LAB / "main/resources/sfz/sql/l05/above_merchant_average.sql").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]) + "\n" + "\n".join(LESSON["lab"]["files"]),
    "task": "cd labs\n" + LESSON["lab"]["run"],
    "xml": (ROOT / "labs/sql/build/test-results/solutionTest/TEST-sfz.sql.l05.SubqueriesTest.xml").read_text(),
}
for f in ("s05c.out", "my_b.1.txt", "my_d.1.txt", "try4.out", "stub05.txt"):   # the raw measured output of the lesson
    if (RUN / f).exists():
        SRC["run_" + f.split(".")[0]] = (RUN / f).read_text()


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


# the spoken form of names that a voice reads badly (applied to each voice; a beat with digits has its own "voice")
SAY = [("PostgreSQL", "Postgres"), ("psql", "P S Q L"), ("EXPLAIN ANALYZE", "explain analyze"), ("EXPLAIN", "explain"),
       ("InitPlan", "init plan"), ("SubPlan", "sub plan"), ("CTEs", "C T Es"), ("CTE", "C T E"), ("SQL", "S Q L"),
       ("NOT MATERIALIZED", "not materialized"), ("MATERIALIZED", "materialized"), ("WITH RECURSIVE", "with recursive"),
       ("WITH", "with"), ("RETURNING", "returning"), ("GROUP BY", "group by"), ("NOT EXISTS", "not exists"),
       ("EXISTS", "exists"), ("NULL", "null"), ("SELECT", "select"), ("DELETE", "delete"), ("INSERT", "insert"),
       ("FROM", "from"), ("AS", "as"), ("IN", "in"), ("JPA", "J P A"), ("ORM", "O R M")]


def voiced(t):
    t = re.sub(r"`([^`]*)`", r"\1", t)
    for a, b in SAY:
        t = re.sub(r"(?<![\w@])" + re.escape(a) + r"(?![\w])", b, t)
    return t


C_O, O_N, N_M, C_M = "co", "on", "nm", "cm"
J_O, O_A, B_J = "jo", "oa", "bj"
MAIN = [C_O, O_N, N_M, C_M]
JOBS = [J_O, O_A, B_J]
hide = lambda ids: {k: "hide" for k in ids}
SCENE = ["omar", "cart", "nina"]
L1 = hide([N_M, C_M] + JOBS)      # part 1 and 2: only the cart, Omar and Nina
L2 = hide(JOBS)
LJ = hide(MAIN)

things = json.loads(json.dumps(STAGE["things"]))

SEQ_RACE = seq(["Archive", "Omar", "jobs", "Ben"], [
    {"from": "Omar", "to": "jobs", "label": "INSERT: reads done = 1, 4"},
    {"from": "Omar", "to": "Archive", "label": "INSERT 0 2"},
    {"from": "Ben", "to": "jobs", "label": "job 2 done, COMMIT"},
    {"from": "Omar", "to": "jobs", "label": "DELETE: a new snapshot"},
    {"from": "jobs", "to": "Omar", "label": "DELETE 3: jobs 1, 2, 4", "kind": "reply"},
    {"from": "Omar", "to": "Omar", "label": "COMMIT: job 2 is gone"},
], label="Two statements at Read Committed: the worker commits between them, and job 2 is lost")

STORY = {
    "slug": "sql-05", "lesson": "sql-05", "section": 0,
    "title": "One call for each line, or one batch call: subqueries and CTEs",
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
        # ================= part 1: a subquery is a value, a list or a table
        {"part": 0, "title": "The fraud report must be ready by morning",
         "chips": ["One query inside another", "Which payments are larger than usual?", "Correct on test data only"],
         "show": SCENE, "links": L1,
         "beats": [
             {"say": "It is the evening before the fraud report. The fraud team asks: which payments are larger than usual?",
              "mark": ["omar"], "notes": [["top", "larger than usual?", "sand"]]},
             {"say": "Omar runs your order service. His cart holds the payments, one line for each payment.",
              "mark": ["cart"]},
             {"say": "Nina runs the pricing desk. Omar can ask her a question, and she sends back an answer.",
              "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1400, "back"]]},
             {"say": "In the code, Omar is the main query. Nina is a subquery: a query inside another query.",
              "mark": ["nina"], "notes": [["right", "Nina: the subquery", "sand"], ["left", "Omar: the main query", "sand"]]},
             {"say": "The report must be correct in the morning. But a query that passes on test data can still fail in production.",
              "mark": ["omar"], "notes": [["top", "ready and correct by morning", "danger"]]},
         ]},
        {"part": 0, "title": "One question first: the average of all payments",
         "chips": ["`amount_minor > (SELECT avg(...))`", "Average 24015.17, 9 rows above", "Two trips from the service"],
         "show": SCENE, "links": L1,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "SELECT payment_id, merchant_id, amount_minor",
             "FROM payments",
             "WHERE status = 'succeeded'",
             "  AND amount_minor >",
             "    (SELECT avg(amount_minor) FROM payments",
             "     WHERE status = 'succeeded')",
             "ORDER BY amount_minor DESC;")},
         "beats": [
             {"say": "From your service, this takes two trips: one for the average, and one more with the number in it.",
              "mark": ["omar"], "move": [[O_N, "msg", 0], [O_N, "back", 1000, "back"], [O_N, "msg", 2200]]},
             {"say": "One query does it. Put the question for the average in parentheses, where the value goes.",
              "mark": ["nina"], "line": [3, 4, 5]},
             {"say": "Omar asks Nina for the average first. Then he compares each cart line with it.",
              "mark": ["cart"], "line": [0, 1, 2, 3], "move": [[O_N, "msg", 0], [O_N, "back", 1100, "back"], [C_O, "req", 2200]]},
             {"say": "Nina answers 24015.17. Nine payments are above it, from payment 3 with 129900 cents down to payment 16.",
              "voice": "Nina answers twenty-four thousand fifteen point one seven. Nine payments are above it, from payment three with one hundred twenty-nine thousand nine hundred cents down to payment sixteen.",
              "mark": ["nina"], "line": [6],
              "notes": [["right", "the average: 24015.17", "plain"], ["left", "9 payments above it", "plain"]]},
         ]},
        {"part": 0, "title": "The plan shows one run: an InitPlan",
         "chips": ["`EXPLAIN (COSTS OFF)`", "The average runs one time", "Names no column of the cart"],
         "show": SCENE, "links": L1,
         "code": {"title": "Output of EXPLAIN", "lines": cut("box1 run_s05c",
             " Seq Scan on payments",
             "   Filter: ((amount_minor)::numeric ...",
             "     ...> (InitPlan 1).col1)",
             "   InitPlan 1",
             "     ->  Aggregate",
             "      ->  Seq Scan on payments payments_1",
             "        Filter: (status = 'succeeded'::text)")},
         "beats": [
             {"say": "Look at the question of Omar again. It names no column of the cart line.",
              "mark": ["omar"]},
             {"say": "So the answer is the same for each line, and Omar asks it one time, before he walks the cart.",
              "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1200, "back"]], "notes": [["right", "asked one time", "mint"]]},
             {"say": "Put `EXPLAIN` in front of a query, and PostgreSQL prints its plan: the steps that it runs.",
              "line": [0, 1, 2, 3, 4, 5, 6], "mark": ["cart"]},
             {"say": "The plan calls the subquery `InitPlan 1`. It reads the succeeded payments one time and computes the average.",
              "voice": "The plan calls the subquery init plan one. It reads the succeeded payments one time and computes the average.",
              "line": [3, 4, 5, 6], "mark": ["nina"], "notes": [["top", "InitPlan: one run", "mint"]]},
             {"say": "Then the scan of the payments compares each row with that one value.",
              "line": [0, 1, 2], "mark": ["cart"]},
         ]},
        {"part": 0, "title": "A list goes after IN, a table in FROM",
         "chips": ["`card_id IN (SELECT ...)`", "Payments 4, 10, 19 and 30", "The shape decides the place"],
         "show": SCENE, "links": L1,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "SELECT payment_id, card_id, amount_minor",
             "FROM payments",
             "WHERE card_id IN (SELECT card_id",
             "  FROM cards WHERE brand = 'amex')",
             "ORDER BY payment_id;")},
         "beats": [
             {"say": "The shape of the answer decides where a subquery can go. One column and one row is one value.",
              "mark": ["nina"], "notes": [["right", "one value: WHERE, SELECT", "plain"]]},
             {"say": "It goes where a value goes, in `WHERE` or in the select list. This form is a scalar subquery.",
              "voice": "It goes where a value goes, in where, or in the select list. This form is a scalar subquery.",
              "mark": ["nina"]},
             {"say": "One column and many rows is a list. It goes after `IN`, after `= ANY`, or inside `EXISTS`.",
              "voice": "One column and many rows is a list. It goes after in, after equals any, or inside exists.",
              "mark": ["nina"], "line": [2, 3], "notes": [["right", "a list: after IN", "plain"]]},
             {"say": "Omar asks for the cards of the brand amex, and Nina sends a list. The payments are 4, 10, 19 and 30.",
              "voice": "Omar asks for the cards of the brand amex, and Nina sends a list. The payments are four, ten, nineteen and thirty.",
              "mark": ["cart"], "line": [0, 1, 4], "move": [[O_N, "msg", 0], [O_N, "back", 1300, "back"]],
              "set": {"cart": {"hl": [1]}}, "notes": [["left", "payments 4, 10, 19, 30", "plain"]]},
             {"say": "Many columns and many rows is a table. It goes in `FROM`, as a derived table, with a name after `AS`.",
              "mark": ["cart"], "notes": [["right", "a table: in FROM", "plain"]]},
         ]},
        {"part": 0, "title": "Two amex cards break a one-value question",
         "chips": ["`card_id = (SELECT ...)`", "The rule is checked at run time", "Fails on the day of a second card"],
         "show": SCENE, "links": L1,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "SELECT payment_id FROM payments",
             "WHERE card_id = (SELECT card_id",
             "  FROM cards WHERE brand = 'amex');",
             "ERROR:  more than one row returned by a",
             "  subquery used as an expression",
             "SELECT (SELECT card_id FROM cards",
             "  WHERE pan_last4 = '0000') AS card;")},
         "beats": [
             {"say": "Now Omar asks for the amex card with an equals sign. He expects one value.",
              "mark": ["omar"], "line": [0, 1, 2], "move": [[O_N, "msg", 0]]},
             {"say": "Nina finds two amex cards. The query fails: more than one row returned by a subquery used as an expression.",
              "mark": ["nina"], "line": [3, 4], "set": {"nina": {"bad": True}}, "move": [[O_N, "back", 0, "back"]],
              "notes": [["right", "two rows: an error", "danger"]]},
             {"say": "PostgreSQL checks the one-row rule at run time, on the rows of that day.",
              "mark": ["nina"], "set": {"nina": {"bad": True}}},
             {"say": "A subquery that finds no row gives `NULL`, not an error. The empty question returns one row with an empty value.",
              "mark": ["nina"], "line": [5, 6], "notes": [["right", "no row: NULL", "plain"]]},
             {"say": "So a query that passes on test data fails the day a customer gets a second card.",
              "mark": ["omar"], "notes": [["top", "a second card: an error", "danger"]]},
         ]},
        # ================= part 2: a correlated subquery runs again for each outer row
        {"part": 1, "title": "Each payment needs the average of its merchant",
         "chips": ["`p2.merchant_id = p.merchant_id`", "A column of the outer row", "One run for each row"],
         "show": SCENE, "links": L1,
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT p.payment_id, p.merchant_id, ...",
             "FROM payments p",
             "WHERE p.status = 'succeeded'",
             "  AND p.amount_minor >",
             "   (SELECT avg(p2.amount_minor)",
             "    FROM payments p2",
             "    WHERE p2.status = 'succeeded'",
             "      AND p2.merchant_id = p.merchant_id);")},
         "beats": [
             {"say": "The fraud team wants more. A payment of 5.50 is small for Volt Electronics, which sells laptops, and large for Metro Transit.",
              "voice": "The fraud team wants more. A payment of five point five zero is small for Volt Electronics, which sells laptops, and large for Metro Transit.",
              "mark": ["omar"]},
             {"say": "So the question becomes: is each payment larger than the average of its own merchant?",
              "mark": ["cart"], "notes": [["top", "the average of its merchant", "sand"]]},
             {"say": "Now each line needs its own answer. So Omar calls Nina for each cart line, with the merchant of that line.",
              "mark": ["cart"], "set": {"cart": {"hl": [0]}},
              "move": [[C_O, "req", 0], [O_N, "msg", 400], [O_N, "msg", 1100], [O_N, "msg", 1800]]},
             {"say": "In the code, `p.merchant_id` belongs to the outer query. A subquery that names a column of the outer row is a correlated subquery.",
              "voice": "In the code, P dot merchant id belongs to the outer query. A subquery that names a column of the outer row is a correlated subquery.",
              "mark": ["nina"], "line": [7], "notes": [["right", "a correlated subquery", "sand"]]},
         ]},
        {"part": 1, "title": "Thirty calls read 1,110 rows for six averages",
         "chips": ["`SubPlan 1` in the plan", "loops=30, 1,110 rows read", "Each call reads all rows"],
         "show": SCENE, "links": L1,
         "code": {"title": "Output of EXPLAIN", "lines": cut("run_s05c",
             " Seq Scan on payments p",
             "   Filter: ((status = 'succeeded'::text) AND",
             "    ((amount_minor)::numeric > (SubPlan 1)))",
             "   SubPlan 1",
             "     ->  Aggregate",
             "           ->  Seq Scan on payments p2",
             "      ...(merchant_id = p.merchant_id))")},
         "beats": [
             {"say": "The course data has 37 payments, and 30 of them succeeded. Make a guess: how many times does Nina answer?",
              "voice": "The course data has thirty-seven payments, and thirty of them succeeded. Make a guess: how many times does Nina answer?",
              "mark": ["nina"]},
             {"say": "In the plan, a correlated subquery is a `SubPlan`. It sits inside the filter of each row.",
              "mark": ["nina"], "line": [1, 2, 3, 4, 5, 6]},
             {"say": "With `EXPLAIN ANALYZE`, PostgreSQL runs the query, and `loops` counts the runs of each step.",
              "voice": "With explain analyze, Postgres runs the query, and loops counts the runs of each step.",
              "mark": ["omar"], "line": [3]},
             {"say": "The `SubPlan` ran 30 times, one time for each succeeded payment. It read 1,110 rows to find 6 averages.",
              "voice": "The sub plan ran thirty times, one time for each succeeded payment. It read one thousand one hundred ten rows to find six averages.",
              "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 600, "back"], [O_N, "msg", 1200], [O_N, "back", 1800, "back"]],
              "notes": [["right", "30 calls, 1,110 rows", "danger"]]},
             {"say": "On 37 rows, nobody sees the cost. So what happens on a large data set?",
              "voice": "On thirty-seven rows, nobody sees the cost. So what happens on a large data set?",
              "mark": ["omar"]},
         ]},
        {"part": 1, "title": "On a million payments, each call reads them all",
         "chips": ["`EXPLAIN (ANALYZE)` on `big`", "45 to 49 ms for each call", "About 12 hours for all rows"],
         "show": SCENE, "links": L1,
         "code": {"title": "Output of EXPLAIN ANALYZE", "lines": cut("box2 run_my_b",
             " Index Scan using payments_pkey ...",
             "   Index Cond: (payment_id <= 20)",
             "   SubPlan 1",
             "     ->  Aggregate (actual time=45.982...",
             "             ...rows=1.00 loops=19)",
             "       Rows Removed by Filter: 998535",
             " Execution Time: 947.893 ms")},
         "beats": [
             {"say": "The large data set has 1,000,478 payments. Each call of Omar makes Nina read all of them, for one merchant.",
              "voice": "The large data set has one million four hundred seventy-eight payments. Each call of Omar makes Nina read all of them, for one merchant.",
              "mark": ["nina"], "set": {"cart": {"rows": 4}}, "move": [[O_N, "msg", 0], [O_N, "back", 1600, "back"]]},
             {"say": "On the test Mac, the first 20 payments took 0.92 to 1.02 seconds, in three runs.",
              "voice": "On the test Mac, the first twenty payments took zero point nine two to one point zero two seconds.",
              "mark": ["cart"], "line": [0, 1, 6], "set": {"cart": {"rows": 4}}},
             {"say": "Each run took 45 to 49 milliseconds, and it threw away 998,535 rows.",
              "voice": "Each run took forty-five to forty-nine milliseconds, and it threw away nine hundred ninety-eight thousand five hundred thirty-five rows.",
              "mark": ["nina"], "line": [2, 3, 4, 5], "set": {"cart": {"rows": 4}}, "notes": [["right", "45 to 49 ms each", "danger"]]},
             {"say": "Make a guess: how long does Omar need for all 930,826 succeeded payments?",
              "voice": "Make a guess: how long does Omar need for all nine hundred thirty thousand eight hundred twenty-six succeeded payments?",
              "mark": ["omar"], "set": {"cart": {"rows": 4}}},
             {"say": "About 12 hours. The report is not ready in the morning.",
              "voice": "About twelve hours. The report is not ready in the morning.",
              "mark": ["omar"], "set": {"cart": {"rows": 4}}, "notes": [["top", "about 12 hours", "danger"]]},
         ]},
        {"part": 1, "title": "One batch call builds a map of averages",
         "chips": ["A join to `GROUP BY merchant_id`", "2,500 averages in one pass", "259 to 284 ms for all rows"],
         "show": SCENE + ["map"], "links": L1,
         "callout": ["insight", "Rule", "Compute the answer one time for each key, and join."],
         "code": {"title": "psql, schema big", "lines": cut("box2",
             "SELECT p.payment_id, p.merchant_id, ...",
             "FROM payments p",
             "JOIN (SELECT merchant_id,",
             "        avg(amount_minor) AS avg_minor",
             "  FROM payments WHERE status = 'succeeded'",
             "  GROUP BY merchant_id) a",
             "  ON a.merchant_id = p.merchant_id",
             "  ...AND p.amount_minor > a.avg_minor;")},
         "beats": [
             {"say": "So Omar changes the plan. He sends Nina one batch call for all merchants at once.",
              "mark": ["omar"], "move": [[O_N, "msg", 0]]},
             {"say": "Nina computes the 2,500 averages in one pass with `GROUP BY`. She sends them back as a price map.",
              "voice": "Nina computes the two thousand five hundred averages in one pass with group by. She sends them back as a price map.",
              "mark": ["map"], "line": [2, 3, 4, 5], "links": {N_M: "solid"}, "move": [[N_M, "back", 0]],
              "notes": [["right", "one pass: 2,500 averages", "mint"]]},
             {"say": "Omar reads each cart line one time, and he finds its merchant in the map.",
              "mark": ["cart"], "line": [6, 7], "links": {N_M: "solid", C_M: "solid"},
              "move": [[C_M, "req", 0], [C_M, "req", 500], [C_M, "req", 1000]]},
             {"say": "In the code, the batch call is a join, and the price map is a hash table of averages.",
              "mark": ["map"], "line": [0, 1, 2, 6], "links": {N_M: "solid", C_M: "solid"},
              "notes": [["top", "the map: a hash table", "sand"]]},
             {"say": "The join answered for all 930,826 payments in 259 to 284 milliseconds.",
              "voice": "The join answered for all payments in two hundred fifty-nine to two hundred eighty-four milliseconds.",
              "mark": ["map"], "links": {N_M: "solid", C_M: "solid"}, "notes": [["top", "259 to 284 ms", "mint"]]},
         ]},
        {"part": 1, "title": "PostgreSQL merges EXISTS and IN, but not avg",
         "chips": ["`Hash Join`, no `SubPlan`", "Semi joins and anti joins", "No rewrite for `avg`"],
         "show": SCENE + ["map"], "links": dict(L1, **{N_M: "solid", C_M: "solid"}),
         "code": {"title": "Output of EXPLAIN ANALYZE", "lines": cut("run_my_b",
             " Hash Join (actual time=68.487..263.661 ...",
             "   Hash Cond: (p.merchant_id = ...",
             "   ->  Seq Scan on payments p",
             "   ->  Hash (actual time=68.462...",
             "         Buckets: 4096  Batches: 1 ...",
             "         ->  Finalize GroupAggregate ...",
             "          Group Key: payments.merchant_id")},
         "beats": [
             {"say": "The plan of the join has no `SubPlan`. It reads the payments one time, and one `Hash` step holds the averages.",
              "voice": "The plan of the join has no sub plan. It reads the payments one time, and one hash step holds the averages.",
              "mark": ["map"], "line": [0, 2, 3, 5, 6]},
             {"say": "Here the picture of the desk stops. For some questions, PostgreSQL makes the batch call for you.",
              "voice": "Here the picture of the desk stops. For some questions, Postgres makes the batch call for you.",
              "mark": ["nina"]},
             {"say": "`EXISTS`, `NOT EXISTS` and `IN` become semi joins and anti joins. The plan then shows a `Hash Anti Join` with no `SubPlan`.",
              "voice": "Exists, not exists and in become semi joins and anti joins. The plan then shows a hash anti join with no sub plan.",
              "mark": ["map"], "notes": [["top", "EXISTS, IN: joined for you", "mint"]]},
             {"say": "A semi join keeps a row that has a match. An anti join keeps a row with no match.",
              "mark": ["cart"]},
             {"say": "PostgreSQL 18 does not rewrite a subquery that computes an aggregate, such as `avg`. That rewrite is your job.",
              "voice": "Postgres eighteen does not rewrite a subquery that computes an aggregate, such as average. That rewrite is your job.",
              "mark": ["omar"], "notes": [["top", "avg: the rewrite is yours", "danger"]]},
         ]},
        {"part": 1, "title": "With no alias, each payment meets the overall average",
         "chips": ["`merchant_id = merchant_id`", "Both names find the inner table", "9 rows in place of 12, no error"],
         "show": SCENE, "links": L1,
         "code": {"title": "above_merchant_average.sql (the trap)", "lines": cut("trap",
             "FROM payments p",
             "WHERE p.status = 'succeeded'",
             "  AND p.amount_minor >",
             "    (SELECT avg(amount_minor) FROM payments",
             "     WHERE status = 'succeeded'",
             "       AND merchant_id = merchant_id)")},
         "beats": [
             {"say": "Now the usual mistake. A teammate writes the condition with no alias: `merchant_id = merchant_id`.",
              "voice": "Now the usual mistake. A teammate writes the condition with no alias: merchant id equals merchant id.",
              "mark": ["omar"], "line": [5]},
             {"say": "A name finds the nearest table that has the column. So both names find the inner payments.",
              "mark": ["nina"], "line": [3, 5]},
             {"say": "The condition is true for each row. Nina sends the overall average again, for each line.",
              "mark": ["nina"], "move": [[O_N, "msg", 0], [O_N, "back", 1000, "back"]], "notes": [["right", "always true", "danger"]]},
             {"say": "On the test Mac, the query returned 9 rows in place of 12, with no error.",
              "voice": "On the test Mac, the query returned nine rows in place of twelve, with no error.",
              "mark": ["cart"], "notes": [["left", "9 rows, not 12", "danger"]]},
             {"say": "Put an alias in front of each column, and run the subquery alone. A correlated subquery cannot run alone, so if it runs, the link is broken.",
              "mark": ["nina"], "line": [3, 4, 5], "notes": [["top", "an alias on each column", "mint"]]},
         ]},
        # ================= part 3: WITH names each step of a query
        {"part": 2, "title": "A nested query reads from the middle out",
         "chips": ["A derived table and a subquery", "The share of each merchant", "One filter, written two times"],
         "show": SCENE + ["map"], "links": dict(L2, **{C_M: "hide", N_M: "hide"}),
         "code": {"title": "psql, database course", "lines": cut("box3",
             "SELECT v.merchant_id, v.volume,",
             "  round(100.0 * v.volume / (SELECT ...",
             "    sum(amount_minor) FROM payments",
             "    WHERE status = 'succeeded'), 1) AS pct",
             "FROM (SELECT merchant_id,",
             "        sum(amount_minor) AS volume",
             "  FROM payments WHERE status = 'succeeded'",
             "      GROUP BY merchant_id) AS v")},
         "beats": [
             {"say": "Omar has his first answer. The next question is the share of each merchant in the succeeded money.",
              "mark": ["omar"], "notes": [["top", "the share of each merchant", "sand"]]},
             {"say": "With subqueries, the query nests. You read it from the middle out.",
              "mark": ["cart"], "line": [4, 5, 6, 7]},
             {"say": "The two inner queries also say the same thing two times: succeeded payments, summed.",
              "mark": ["nina"], "line": [2, 3, 5, 6], "notes": [["left", "the same sum, two times", "danger"]]},
             {"say": "A change to one of them must also go into the other. Can Omar write each step one time, in order?",
              "mark": ["omar"]},
         ]},
        {"part": 2, "title": "Omar writes each step on his plan card",
         "chips": ["`WITH volume AS (...), total AS (...)`", "The same 6 rows", "A CTE lives for one statement"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("box3 text",
             "WITH volume AS (",
             "    SELECT merchant_id, sum(amount_minor) AS volume",
             "    FROM payments",
             "    WHERE status = 'succeeded'",
             "    GROUP BY merchant_id",
             "),",
             "total AS (",
             "    SELECT sum(volume) AS total FROM volume",
             ")",
             "SELECT v.merchant_id, v.volume,",
             "       round(100.0 * v.volume / t.total, 1) AS pct",
             "FROM volume v",
             "CROSS JOIN total t;")}},
         "beats": [
             {"say": "So Omar writes his plan as named steps on one card. The first step is `volume`, the money of each merchant.",
              "line": [0, 1, 2, 3, 4, 5]},
             {"say": "In the code, a named step is a common table expression, or CTE. You write it with `WITH name AS`.",
              "voice": "In the code, a named step is a common table expression, or C T E. You write it with with, name, as.",
              "line": [0]},
             {"say": "The step `total` reads from `volume`. So the filter on succeeded payments is in one place only.",
              "line": [6, 7, 8]},
             {"say": "`total` has one row, and the cross join puts it next to each merchant. The query reads from the top to the bottom.",
              "voice": "Total has one row, and the cross join puts it next to each merchant. The query reads from the top to the bottom.",
              "line": [9, 10, 11, 12]},
             {"say": "On the test Mac, the two forms returned the same 6 rows.",
              "voice": "On the test Mac, the two forms returned the same six rows.",
              "line": [9, 10]},
             {"say": "Volt Electronics had 47.2% of the money. Harbor Hotel had 46.6%.",
              "voice": "Volt Electronics had forty-seven point two percent of the money. Harbor Hotel had forty-six point six percent.",
              "line": [10]},
             {"say": "A CTE lives for one statement only. It adds `WITH RECURSIVE` for chains of rows, and it can change data.",
              "line": [0, 6]},
         ]},
        # ================= part 4: inlined or materialized
        {"part": 3, "title": "A step used one time is pasted in",
         "chips": ["A CTE used once is inlined", "One index scan: 0.016 to 0.2 ms", "Old advice: a fence"],
         "show": SCENE + ["plan"], "links": dict(L2, **{C_M: "hide", N_M: "hide"}),
         "code": {"title": "psql, schema big", "lines": cut("box4",
             "WITH succeeded AS (",
             "  SELECT payment_id, merchant_id, ...",
             "...FROM payments WHERE status = 'succeeded'",
             ")",
             "SELECT * FROM succeeded",
             "  WHERE payment_id = 424242;",
             " Index Scan using payments_pkey on payments",
             "   Index Cond: (payment_id = 424242)")},
         "beats": [
             {"say": "Does a name cost extra work? Omar asks for one payment, 424242, through a named step of the succeeded payments.",
              "voice": "Does a name cost extra work? Omar asks for one payment, four two four two four two, through a named step of the succeeded payments.",
              "mark": ["plan"], "line": [0, 1, 2, 3, 4, 5], "notes": [["left", "one payment: 424242", "plain"]]},
             {"say": "Make a guess: does Nina copy all succeeded payments first, and then search the copy?",
              "mark": ["nina"]},
             {"say": "No. PostgreSQL pastes the step into the main query, and it plans the two as one query.",
              "mark": ["plan"]},
             {"say": "To paste a step in is to inline it.",
              "mark": ["plan"], "notes": [["top", "inlined: pasted in", "mint"]]},
             {"say": "So the condition reaches the index. Nina goes straight to the row, in 0.016 to 0.2 milliseconds in four runs.",
              "voice": "So the condition reaches the index. Nina goes straight to the row, in zero point zero one six to zero point two milliseconds in four runs.",
              "mark": ["nina"], "line": [6, 7], "move": [[O_N, "msg", 0], [O_N, "back", 900, "back"]],
              "notes": [["right", "0.016 to 0.2 ms", "mint"]]},
             {"say": "PostgreSQL 18 inlines a CTE that the query uses one time. The CTE must not be recursive, and it must change nothing.",
              "voice": "Postgres eighteen inlines a C T E that the query uses one time. The C T E must not be recursive, and it must change nothing.",
              "mark": ["plan"]},
             {"say": "Before version 12, each CTE was stored first. Old advice calls a CTE an optimization fence, and that advice is out of date.",
              "voice": "Before version twelve, each C T E was stored first. Old advice calls a C T E an optimization fence, and that advice is out of date.",
              "mark": ["omar"]},
         ]},
        {"part": 3, "title": "A stored copy makes one lookup take 205 ms",
         "chips": ["`AS MATERIALIZED (...)`", "930,826 rows stored, 30,904 kB", "The condition misses the index"],
         "show": SCENE + ["plan", "copy"], "links": dict(L2, **{C_M: "hide", N_M: "hide"}),
         "code": {"title": "Output of EXPLAIN ANALYZE", "lines": cut("box4",
             " CTE Scan on succeeded (actual ...",
             "   Filter: (payment_id = 424242)",
             "   Rows Removed by Filter: 930825",
             "   Storage: Disk  Maximum Storage: 30904kB",
             "   CTE succeeded",
             "     ->  Seq Scan on payments ...",
             "            ...rows=930826.00 loops=1)",
             " Execution Time: 205.078 ms")},
         "beats": [
             {"say": "The keyword `MATERIALIZED` still asks for the old way. In the code, the cabinet is a materialized CTE: a stored copy of its rows.",
              "voice": "The keyword materialized still asks for the old way. In the code, the cabinet is a materialized C T E: a stored copy of its rows.",
              "mark": ["copy"], "notes": [["right", "the cabinet: a stored copy", "sand"]]},
             {"say": "Nina first copies 930,826 rows into the cabinet. The copy takes 30,904 kilobytes on disk.",
              "voice": "Nina first copies nine hundred thirty thousand eight hundred twenty-six rows into the cabinet. The copy takes thirty thousand nine hundred four kilobytes on disk.",
              "mark": ["copy"], "line": [3, 4, 5, 6], "move": [[O_N, "msg", 0]], "set": {"copy": {"open": 2}}},
             {"say": "Then she searches the copy, and she throws away 930,825 rows. The copy has no index.",
              "voice": "Then she searches the copy, and she throws away nine hundred thirty thousand eight hundred twenty-five rows. The copy has no index.",
              "mark": ["copy"], "line": [1, 2], "set": {"copy": {"open": 2}}},
             {"say": "One lookup took 194 to 215 milliseconds. The inlined step took 0.2 at most.",
              "voice": "One lookup took one hundred ninety-four to two hundred fifteen milliseconds. The inlined step took zero point two at most.",
              "mark": ["nina"], "line": [7], "notes": [["right", "194 to 215 ms", "danger"]]},
             {"say": "Read the plan. If a `CTE Scan` removes almost all of its rows, the condition stayed outside.",
              "voice": "Read the plan. If a C T E scan removes almost all of its rows, the condition stayed outside.",
              "mark": ["plan"], "line": [0, 2], "notes": [["top", "read the plan first", "mint"]]},
         ]},
        {"part": 3, "title": "A step used two times gets a stored copy",
         "chips": ["`CTE volume` and two `CTE Scan` lines", "Self-join: 297 to 303 ms", "NOT MATERIALIZED can run twice"],
         "show": SCENE + ["plan", "copy"], "links": dict(L2, **{C_M: "hide", N_M: "hide"}),
         "callout": ["warn", "Rule", "Write neither keyword by default. Read the plan first."],
         "code": {"title": "Output of EXPLAIN, the share query", "lines": cut("run_s05c",
             " Nested Loop",
             "   CTE volume",
             "     ->  HashAggregate",
             "           Group Key: payments.merchant_id",
             "           ->  Seq Scan on payments",
             "   ->  Aggregate",
             "         ->  CTE Scan on volume",
             "   ->  CTE Scan on volume v")},
         "beats": [
             {"say": "Back to the share query. The query uses `volume` two times, so PostgreSQL computes it one time and stores it.",
              "voice": "Back to the share query. The query uses volume two times, so Postgres computes it one time and stores it.",
              "mark": ["copy"], "line": [1, 2, 3, 4], "set": {"copy": {"open": 1}}},
             {"say": "The plan shows the step `CTE volume` and two scans that read it. The step `total` has no step of its own.",
              "voice": "The plan shows the step C T E volume, and two scans that read it. The step total has no step of its own.",
              "mark": ["plan"], "line": [5, 6, 7]},
             {"say": "A stored copy also hides the conditions of the main query. A self-join of one step, with the lookup of one payment, took 297 to 303 milliseconds.",
              "voice": "A stored copy also hides the conditions of the main query. A self-join of one step, with the lookup of one payment, took two hundred ninety-seven to three hundred three milliseconds.",
              "mark": ["copy"], "notes": [["right", "self-join: 297 to 303 ms", "danger"]]},
             {"say": "`NOT MATERIALIZED` forces the paste. Then the same query took 0.036 to 0.052 milliseconds.",
              "voice": "Not materialized forces the paste. Then the same query took zero point zero three six to zero point zero five two milliseconds.",
              "mark": ["nina"], "notes": [["right", "0.036 to 0.052 ms", "mint"]]},
             {"say": "The PostgreSQL 18 docs give the risk of that keyword: the step can run two times.",
              "voice": "The Postgres eighteen docs give the risk of that keyword: the step can run two times.",
              "mark": ["copy"]},
             {"say": "So write neither keyword by default, and read the plan first. Use `MATERIALIZED` for a costly step that many parts read, or for `random()`.",
              "voice": "So write neither keyword by default, and read the plan first. Use materialized for a costly step that many parts read, or for random.",
              "mark": ["plan"], "notes": [["top", "neither keyword by default", "mint"]]},
         ]},
        # ================= part 5: a data-modifying WITH
        {"part": 4, "title": "Two statements lose job 2 between them",
         "chips": ["`INSERT ... SELECT`, then `DELETE`", "INSERT 0 2, DELETE 3", "Job 2 lost, with no error"],
         "show": ["omar", "jobs", "arch", "ben"], "links": LJ,
         "code": {"title": "terminal 1, then terminal 2", "lines": cut("box5 run_try4",
             "BEGIN;",
             "INSERT INTO jobs_archive",
             "  SELECT * FROM jobs WHERE status = 'done';",
             "INSERT 0 2",
             "DELETE FROM jobs WHERE status = 'done';",
             "DELETE 3",
             "COMMIT;")},
         "beats": [
             {"say": "The report is ready, and one job is left: the nightly cleanup. The table `jobs` is a queue of background tasks.",
              "voice": "The report is ready, and one job is left: the nightly cleanup. The table jobs is a queue of background tasks.",
              "mark": ["jobs"], "notes": [["left", "jobs 1 and 4: done", "plain"]]},
             {"say": "Jobs 1 and 4 are done. Omar copies the done jobs to the archive, and then he deletes them, in one transaction.",
              "voice": "Jobs one and four are done. Omar copies the done jobs to the archive, and then he deletes them, in one transaction.",
              "mark": ["arch"], "line": [0, 1, 2, 3], "move": [[J_O, "write", 0, "back"], [O_A, "write", 700]],
              "set": {"arch": {"status": ["ok", "ok", "", ""]}}},
             {"say": "Ben is a worker. Between the two statements, Ben marks job 2 done, and he commits.",
              "voice": "Ben is a worker. Between the two statements, Ben marks job two done, and he commits.",
              "mark": ["ben"], "move": [[B_J, "req", 0]],
              "set": {"jobs": {"status": ["ok", "ok", "", "ok"]}, "arch": {"status": ["ok", "ok", "", ""]}}},
             {"say": "Then the delete removed 3 rows, and Omar commits. Job 2 is in neither table, and nobody gets an error.",
              "voice": "Then the delete removed three rows, and Omar commits. Job two is in neither table, and nobody gets an error.",
              "mark": ["jobs"], "line": [4, 5, 6],
              "set": {"jobs": {"status": ["", "", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
              "notes": [["right", "INSERT 0 2, DELETE 3", "danger"], ["left", "job 2 is gone", "danger"]]},
         ]},
        {"part": 4, "title": "Each statement takes a new snapshot",
         "chips": ["Read Committed, the default", "A snapshot for each statement", "The DELETE sees job 2"],
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Here is the order, from top to bottom. The insert reads the jobs, and it sees jobs 1 and 4 as done.",
              "voice": "Here is the order, from top to bottom. The insert reads the jobs, and it sees jobs one and four as done.",
              "n": 1, "hi": ["m0"]},
             {"say": "It copies those two rows to the archive.",
              "n": 2, "hi": ["m1"]},
             {"say": "Then Ben sets job 2 to done, and he commits.",
              "voice": "Then Ben sets job two to done, and he commits.",
              "n": 3, "hi": ["m2"]},
             {"say": "A snapshot is the set of committed rows that a statement sees. At Read Committed, the default level, each statement takes a new snapshot.",
              "n": 4, "hi": ["m3"]},
             {"say": "So the delete sees three done jobs, and it removes all three.",
              "n": 5, "hi": ["m4"]},
             {"say": "Omar commits. Job 2 left the queue, and it never got to the archive.",
              "voice": "Omar commits. Job two left the queue, and it never got to the archive.",
              "n": 6, "hi": ["m5", "m4"]},
         ]},
        {"part": 4, "title": "One statement with one snapshot keeps job 2",
         "chips": ["`WITH moved AS (DELETE ... RETURNING *)`", "One statement, one snapshot", "Job 2 waits for the next run"],
         "show": ["omar", "jobs", "arch", "ben"], "links": LJ,
         "code": {"title": "terminal 1", "lines": cut("box5 run_try4",
             "WITH moved AS (",
             "    DELETE FROM jobs WHERE status = 'done'",
             "    RETURNING *",
             ")",
             "INSERT INTO jobs_archive",
             "  SELECT * FROM moved;",
             "INSERT 0 2")},
         "beats": [
             {"say": "The next night, Omar moves the rows with one statement: a `DELETE` with `RETURNING`, inside `WITH`.",
              "mark": ["omar"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "`RETURNING` passes the deleted rows on, and the insert reads exactly those rows.",
              "voice": "Returning passes the deleted rows on, and the insert reads exactly those rows.",
              "mark": ["arch"], "line": [2, 4, 5], "move": [[J_O, "write", 0, "back"], [O_A, "write", 700]],
              "set": {"arch": {"status": ["ok", "ok", "", ""]}}},
             {"say": "Ben marks job 2 done in the same race. Omar moved jobs 1 and 4, and job 2 stayed in `jobs` as done, for the next run.",
              "voice": "Ben marks job two done in the same race. Omar moved jobs one and four, and job two stayed in jobs as done, for the next run.",
              "mark": ["jobs"], "line": [6], "move": [[B_J, "req", 0]],
              "set": {"jobs": {"status": ["", "ok", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
              "notes": [["left", "job 2 stays: done", "mint"]]},
             {"say": "One statement has one snapshot. The rows that the delete removes are the rows that the insert gets.",
              "mark": ["jobs"], "set": {"jobs": {"status": ["", "ok", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
              "notes": [["right", "one snapshot", "mint"]]},
         ]},
        {"part": 4, "title": "The parts of one statement share one snapshot",
         "chips": ["Three rules of the docs", "The main query counted 8", "Repeatable Read also works"],
         "show": ["omar", "jobs", "arch", "ben"], "links": LJ,
         "set": {"jobs": {"status": ["", "ok", "", ""]}, "arch": {"status": ["ok", "ok", "", ""]}},
         "code": {"title": "psql, database course", "lines": cut("text",
             "WITH d AS (DELETE FROM jobs",
             "  WHERE status = 'done' RETURNING job_id)",
             "SELECT (SELECT count(*) FROM jobs),",
             "       (SELECT count(*) FROM d)")},
         "beats": [
             {"say": "The PostgreSQL 18 docs give three rules. First, a data-modifying statement in `WITH` runs one time and to the end.",
              "voice": "The Postgres eighteen docs give three rules. First, a data-modifying statement in with runs one time and to the end.",
              "mark": ["omar"], "notes": [["top", "1: runs to the end", "plain"]]},
             {"say": "Second, all parts of the statement use the same snapshot. They do not see the changes of each other.",
              "mark": ["jobs"], "notes": [["top", "2: one snapshot for all", "plain"]]},
             {"say": "This query printed 8 and 2. The main query still saw the 8 jobs from before the delete.",
              "voice": "This query printed eight and two. The main query still saw the eight jobs from before the delete.",
              "mark": ["jobs"], "line": [0, 1, 2, 3], "notes": [["left", "it still counted 8", "danger"]]},
             {"say": "So `RETURNING` is the only way to pass changed rows on. Third, do not change the same row two times in one statement.",
              "voice": "So returning is the only way to pass changed rows on. Third, do not change the same row two times in one statement.",
              "mark": ["arch"], "line": [1], "notes": [["top", "3: each row changes once", "plain"]]},
             {"say": "Repeatable Read also works: it keeps one snapshot for the full transaction. The CTE needs no change of level.",
              "voice": "Repeatable Read also works: it keeps one snapshot for the full transaction. The C T E needs no change of level.",
              "mark": ["omar"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub05 xml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.sql.l05.*'",
             "6 tests completed, 6 failed",
             "src/main/resources/sfz/sql/l05/above_merchant_average.sql",
             "src/main/resources/sfz/sql/l05/above_average_spenders.sql",
             "src/main/resources/sfz/sql/l05/monthly_active_customers.sql",
             "./gradlew :sql:test --tests 'sfz.sql.l05.*'",
             "above_merchant_average follows new rows()",
             "tests=\"6\" skipped=\"0\" failures=\"0\" errors=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 6 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all six tests failed at first.",
              "line": [3, 4]},
             {"say": "Fix the trap with no alias. Fix the average of the wrong thing, and write the monthly counts as a chain of CTEs.",
              "voice": "Fix the trap with no alias. Fix the average of the wrong thing, and write the monthly counts as a chain of C T Es.",
              "line": [5, 6, 7]},
             {"say": "Run the tests again. With the reference answer, all 6 tests passed, with 0 failures.",
              "voice": "Run the tests again. With the reference answer, all six tests passed, with zero failures.",
              "line": [8, 10]},
             {"say": "Each exercise has a second test that adds rows first. So an answer that you type by hand fails.",
              "line": [9]},
         ]},
        {"part": 4, "title": "Back in the morning, the report is ready",
         "chips": ["`SubPlan` with a high `loops`", "One pass and a join", "A call for each row"],
         "show": SCENE + ["map"], "links": L1 | {N_M: "solid", C_M: "solid"},
         "code": {"title": "psql, on your slow query", "lines": cut("box2",
             "EXPLAIN (ANALYZE, COSTS OFF, BUFFERS OFF)",
             "   SubPlan 1",
             "     ->  Aggregate (actual time=45.982...",
             "             ...rows=1.00 loops=19)")},
         "beats": [
             {"say": "The next morning, the report is ready. Each cart line met the price map one time, and job 2 waits for the next run.",
              "voice": "The next morning, the report is ready. Each cart line met the price map one time, and job two waits for the next run.",
              "mark": ["map"], "move": [[O_N, "msg", 0], [N_M, "back", 700], [C_M, "req", 1400]],
              "notes": [["top", "the report is ready", "mint"]]},
             {"say": "In your code, look for a call that runs one time for each row. A J P A formula and a subquery in the select list are common places.",
              "voice": "In your code, look for a call that runs one time for each row. A J P A formula and a subquery in the select list are common places.",
              "mark": ["omar"], "notes": [["top", "one call for each row?", "sand"]]},
             {"say": "Run `EXPLAIN ANALYZE` on the slow query. Look for a `SubPlan` with a high `loops`.",
              "voice": "Run explain analyze on the slow query. Look for a sub plan with a high loops count.",
              "mark": ["nina"], "line": [0, 1, 2, 3]},
             {"say": "A CTE in a migration or a cleanup job is safe for speed, unless a plan says otherwise.",
              "mark": ["omar"]},
             {"say": "And a job that copies rows and then deletes them needs one statement: a `DELETE` with `RETURNING`, inside `WITH`.",
              "mark": ["omar"], "notes": [["left", "one statement, one snapshot", "mint"]]},
         ]},
    ],
}

ALLOWED_ING = {"returning", "modifying", "morning", "evening", "nothing", "thing", "string", "pricing", "something", "setting", "during"}


def finish():
    """The voice of each beat: the caption with the names spelled for the voice, when the beat has no voice of its own."""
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
            if re.search(r"[À-ÿ]", t):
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
    out = ROOT / "content/story/sql-05.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
