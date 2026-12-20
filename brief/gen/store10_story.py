#!/usr/bin/env python3
"""The story video of store-10, "Query optimization and cardinality estimates": writes content/story/store-10.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/store10_stage.py): the same map app, the same
card of past days, the same stadium crowd, the same coins and Ivy, and it plays alone.

The plan:
- The place: Ivy's nightly report counts the chargebacks at shops in Amsterdam. PostgreSQL plans it the way a map app picks a route to dinner: it prices each road and drives none.
- The people: Ivy, who owns the report. The map app is the planner; the card of past days is the statistics; the stadium crowd is a pair of columns that go together; the coins are the cost.
- The stake: tonight the report touches 103,172 buffers where 6,542 are enough, 16 times more pages, and no error says so.
- Steps 1 to 4 (part 1): 72 plans return the same count; running all of them costs more than the worst one; the four cost constants and the scan of payments at 16,370 and 18,870; pages come from pg_class, the rows out of a filter are a guess (the cardinality estimate); a sequence diagram of the order: price first, then one run.
- Steps 5 to 9 (part 2): ANALYZE keeps a sample of 30,000 rows; the even spread from 0 to 99,997 guesses 10,000 payments under 10.00 against 215,410; the equi-depth histogram of 100 buckets guesses 217,016; fractionBelow in the lab; the MCV list gives Amsterdam 0.1, so 1,000, and the join formula.
- Steps 10 to 13 (part 3): three dropdowns multiply 0.1 three times to 10 shops, real 1,000 (the independence assumption); fresh ANALYZE fails; the low guess grows up the plan to 100,000; the Join Order Benchmark (16%, 32%, 52%, not measured); CREATE STATISTICS with degree 1.000000 gives 1,000; the limit: Amsterdam with JP guessed 1,000, real 0.
- Steps 14 to 17 (part 4): n! orders (6, 720, 3,628,800); dynamic programming over groups (1,023 for 10 tables, geqo_threshold 12) in bestPlan; the lab numbers 1,020 and 20,020, then 102,000 against 22,000; PostgreSQL picks a nested loop with 1,000 index scans and 103,172 buffers, then a hash join with 6,542; about 1 query in 10 more than 10 times slower in the benchmark; forcing a plan is the wrong fix.
- Step 18: how to do it: Docker and psql for the boxes, the lab with Gradle (13 tests fail, then pass).
- The first fix that fails: fresh statistics with ANALYZE. One condition gets a good guess, but three conditions still multiply to 10. The second wrong fix: force a plan with a hint or an enable setting.
- The turn: CREATE STATISTICS tells the app that the roads fill together, the guess becomes 1,000, and the planner picks the hash join.
- The real thing: EXPLAIN and its cost, ANALYZE VERBOSE, pg_stats, pg_stats_ext, EXPLAIN (ANALYZE, BUFFERS), and fractionBelow, withDependency and bestPlan of the lab, in code panels.
- The cost or the limit: dependency statistics help only = and IN on constants, and they trust the pair (Amsterdam with JP: 1,000 guessed, 0 real); the search is only as good as the guesses; at 12 tables PostgreSQL samples orders.
- The return: the next night the report reads 16 times fewer pages. In your code, look for the lowest step in EXPLAIN ANALYZE where rows= and actual rows= differ by 10 times, on columns that go together such as country and currency.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from store10_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/internals/src"
RUN = Path(__file__).parent / "runs" / "store-10"
LESSON = json.loads((ROOT / "content/lessons/store-10.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "stat": (LAB / "solution/kotlin/sfz/store/l10/Statistics.kt").read_text(),
    "join": (LAB / "solution/kotlin/sfz/store/l10/JoinOrder.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/store/l10/EstimatorTest.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]),
    # the commands of the lab as this video ran them on the test Mac (the lab gives the first; the second is the
    # task of labs/build.gradle.kts that runs the same tests on the reference answers)
    "task": "cd labs\n./gradlew :internals:solutionTest --tests 'sfz.store.l10.*'",
}
if RUN.exists():   # the raw measured output of the lab runs of this video
    for f in RUN.glob("*.txt"):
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


SP, CP = "sp", "cp"
BASE = ["app", "ivy", "past", "crowd", "coins"]
START = {"app": {"route": "", "jam": "", "crowd": False}, "coins": {"stacks": [3, 6]}}
OFF = {SP: "hide", CP: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_PLAN = seq(["Ivy", "Planner", "Statistics", "Executor"], [
    {"from": "Ivy", "to": "Planner", "label": "SELECT count(*) ..."},
    {"from": "Planner", "to": "Statistics", "label": "pages of payments?"},
    {"from": "Statistics", "to": "Planner", "label": "6,370 (pg_class)", "kind": "reply"},
    {"from": "Planner", "to": "Statistics", "label": "rows for Amsterdam?"},
    {"from": "Statistics", "to": "Planner", "label": "a guess: 1,000", "kind": "reply"},
    {"from": "Planner", "to": "Planner", "label": "price 72 plans"},
    {"from": "Planner", "to": "Executor", "label": "the cheapest plan"},
    {"from": "Executor", "to": "Ivy", "label": "the count", "kind": "reply"},
], label="Planning: the planner asks for pages and row guesses, prices 72 plans, then the executor runs one")

STORY = {
    "slug": "store-10", "lesson": "store-10", "section": 0,
    "title": "A map app that guesses the traffic: how PostgreSQL picks a plan",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": dict(STAGE["slots"], left={"wide": [-258, 140], "phone": STAGE["slots"]["left"]["phone"]}),
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: each plan gets a price
        {"part": 0, "title": "Ivy's report reads 16 times the pages it needs",
         "chips": ["A nightly count of chargebacks", "103,172 buffers, not 6,542", "No error, only a slow night"],
         "show": BASE, "set": START, "links": OFF,
         "beats": [
             {"say": "Ivy owns a nightly report. It counts the chargebacks at shops in Amsterdam.",
              "mark": ["ivy"], "notes": [["top", "chargebacks in Amsterdam", "sand"]]},
             {"say": "Tonight the report touches 103,172 buffers. The same count needs only 6,542.",
              "voice": "Tonight the report touches about one hundred three thousand buffers. The same count needs only six thousand five hundred forty-two.",
              "mark": ["ivy"], "set": {"coins": {"stacks": [10, 10]}},
              "notes": [["top", "16 times the pages", "danger"]]},
             {"say": "No error comes. The answer is correct, and the night is slow.",
              "mark": ["coins"], "set": {"coins": {"stacks": [10, 10]}}},
             {"say": "PostgreSQL plans the query the way a map app picks a route to dinner. It prices each road, and it drives none.",
              "voice": "Postgres plans the query the way a map app picks a route to dinner. It prices each road, and it drives none.",
              "mark": ["app"], "notes": [["top", "the map app: the planner", "sand"]]},
             {"say": "In the code, the map app is the planner. So why does a good app pick a bad road?",
              "mark": ["app"]},
         ]},
        {"part": 0, "title": "Seventy-two plans give one count, at different prices",
         "chips": ["Three tables, one `count(*)`", "2 orders x 4 sides x 9 method pairs", "Run all 72? Too slow"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "The nightly report", "lines": cut("text",
             "SELECT count(*) FROM merchants m",
             "JOIN payments p ON p.merchant_id = m.id",
             "JOIN chargebacks c ON c.payment_id = p.id",
             "WHERE m.city = 'Amsterdam';")},
         "beats": [
             {"say": "The query joins three tables: shops, payments and chargebacks. It says what to return, not how.",
              "mark": ["app"], "line": [0, 1, 2, 3]},
             {"say": "The planner chooses the how: which two tables join first, the outer side of each join, and the join method.",
              "mark": ["app"], "line": [1, 2]},
             {"say": "A join method is nested loop, hash join or merge join. That gives 72 plans before the indexes.",
              "voice": "A join method is nested loop, hash join or merge join. That gives seventy-two plans before the indexes.",
              "mark": ["app"], "set": {"app": {"route": "a"}}, "notes": [["top", "72 plans, one count", "plain"]]},
             {"say": "Each plan returns the same number. To run all 72 and keep the fastest costs more than the worst plan.",
              "voice": "Each plan returns the same number. To run all seventy-two and keep the fastest costs more than the worst plan.",
              "mark": ["coins"], "set": {"app": {"route": "b"}}},
             {"say": "So the planner predicts the cost of each plan, and it runs only one.",
              "mark": ["coins"], "notes": [["left", "predict, then run one", "mint"]]},
         ]},
        {"part": 0, "title": "A scan costs its pages plus its rows",
         "chips": ["`seq_page_cost` 1, `cpu_tuple_cost` 0.01", "6,370 + 10,000 = 16,370", "A wrong row guess: a wrong price"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "SHOW, pg_class and EXPLAIN", "lines": cut("text box0",
             "seq_page_cost = 1",
             "random_page_cost = 4",
             "cpu_tuple_cost = 0.01",
             "cpu_operator_cost = 0.0025",
             " relpages | reltuples",
             "     6370 |     1e+06",
             "...(cost=0.00..16370.00 rows=1000000",
             "...(cost=0.00..18870.00 rows=205293")},
         "beats": [
             {"say": "The length of a road is pages and rows. A page read in order costs 1, and one row costs 0.01.",
              "voice": "The length of a road is pages and rows. A page read in order costs one, and one row costs zero point zero one.",
              "mark": ["coins"], "line": [0, 2], "notes": [["left", "page 1, row 0.01", "plain"]]},
             {"say": "A page at another place costs 4. One check, such as greater than, costs 0.0025.",
              "voice": "A page at another place costs four. One check, such as greater than, costs zero point zero zero two five.",
              "mark": ["coins"], "line": [1, 3]},
             {"say": "The table `payments` has 6,370 pages and 1,000,000 rows. Make a guess: what does a full scan cost?",
              "voice": "The table payments has six thousand three hundred seventy pages and one million rows. Make a guess: what does a full scan cost?",
              "mark": ["coins"], "line": [4, 5]},
             {"say": "6,370 plus 10,000 is 16,370, and `EXPLAIN` printed exactly that. A filter adds 2,500, so 18,870.",
              "voice": "Six thousand three hundred seventy plus ten thousand is sixteen thousand three hundred seventy, and explain printed exactly that. A filter adds two thousand five hundred, so eighteen thousand eight hundred seventy.",
              "mark": ["coins"], "line": [6, 7], "notes": [["left", "cost=0.00..16370.00", "plain"]]},
             {"say": "These costs are the same on each computer, because they depend only on pages and rows.",
              "mark": ["coins"]},
         ]},
        {"part": 0, "title": "Pages are known, but rows are a guess",
         "chips": ["`pg_class` gives the pages", "The rows of a filter: a guess", "Each cost above a scan uses it"],
         "flat": {"svg": SEQ_PLAN},
         "beats": [
             {"say": "Here is the order, from top to bottom. Ivy sends the query to the planner.",
              "n": 1, "hi": ["m0"]},
             {"say": "The planner asks for the pages of each table. The catalog `pg_class` knows them: 6,370 for `payments`.",
              "voice": "The planner asks for the pages of each table. The catalog P G class knows them: six thousand three hundred seventy for payments.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "But nobody knows how many rows come out of a filter or a join before the query runs. So the planner guesses.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "That guess is the cardinality estimate. In the map app, it is the traffic guess, and each cost above the scan depends on it.",
              "n": 5, "hi": ["m4"]},
             {"say": "Then the planner prices the 72 plans. The executor, the part that runs a plan, drives only the cheapest route.",
              "voice": "Then the planner prices the seventy-two plans. The executor, the part that runs a plan, drives only the cheapest route.",
              "n": 8, "hi": ["m5", "m6", "m7"]},
             {"say": "The formulas are simple. The guesses are where plans go wrong.",
              "n": 8, "hi": ["m4"]},
         ]},
        # ================= part 2: statistics
        {"part": 1, "title": "A summary of past days gives the guess",
         "chips": ["`ANALYZE` and the view `pg_stats`", "A sample of 30,000 rows", "A random sample: guesses vary"],
         "show": BASE, "set": START, "links": {CP: "hide"},
         "code": {"title": "ANALYZE VERBOSE and pg_stats", "lines": cut("box1 text",
             "ANALYZE VERBOSE payments;",
             "...scanned 6370 of 6370 pages,",
             "...30000 rows in sample,",
             "null_frac and n_distinct...",
             "most_common_vals and most_common_freqs...",
             "histogram_bounds: 101 values...")},
         "beats": [
             {"say": "The map app guesses traffic from a summary of past days. In the code, that summary is the statistics of each column.",
              "mark": ["past"], "move": [[SP, "back", 0]], "notes": [["left", "past days: the statistics", "sand"]]},
             {"say": "The command `ANALYZE` makes the summary. On the test Mac, it read all 6,370 pages and kept 30,000 rows.",
              "voice": "The command analyze makes the summary. On the test Mac, it read all six thousand three hundred seventy pages and kept thirty thousand rows.",
              "mark": ["past"], "line": [0, 1, 2], "move": [[SP, "back", 0], [SP, "back", 600]],
              "notes": [["left", "a sample of 30,000 rows", "plain"]]},
             {"say": "The view `pg_stats` shows the summary. It has the share of nulls, the count of different values, the common values and a histogram.",
              "voice": "The view P G stats shows the summary. It has the share of nulls, the count of different values, the common values and a histogram.",
              "mark": ["past"], "line": [3, 4, 5]},
             {"say": "Why keep so much? Take one filter, and see.",
              "mark": ["past"]},
         ]},
        {"part": 1, "title": "An even spread guesses 20 times too low",
         "chips": ["`amount_cents < 1000`", "Even spread: 10,000; real 215,410", "Many small payments, few large"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "psql on the test Mac", "lines": cut("box1",
             " min |  max",
             "   0 | 99997",
             "...WHERE amount_cents < 1000;",
             "...(actual rows=215410.00 loops=1)")},
         "beats": [
             {"say": "Take the payments under 10.00: `amount_cents` below 1,000. The planner needs the share of rows that pass, the selectivity.",
              "voice": "Take the payments under ten: amount cents below one thousand. The planner needs the share of rows that pass, the selectivity.",
              "mark": ["app"], "line": [2]},
             {"say": "A first guess uses only the smallest and the largest amount: 0 and 99,997. It spreads the rows evenly between them.",
              "voice": "A first guess uses only the smallest and the largest amount: zero and ninety-nine thousand nine hundred ninety-seven. It spreads the rows evenly between them.",
              "mark": ["past"], "line": [0, 1]},
             {"say": "Make a guess: how many rows does that give? 1% of the rows pass, so 10,000.",
              "voice": "Make a guess: how many rows does that give? One percent of the rows pass, so ten thousand.",
              "mark": ["app"], "set": {"app": {"jam": "a"}}, "notes": [["top", "even spread: 10,000", "plain"]]},
             {"say": "The real count was 215,410. Card payments are many small ones and few large ones, so the guess is about 20 times too low.",
              "voice": "The real count was two hundred fifteen thousand four hundred ten. Card payments are many small ones and few large ones, so the guess is about twenty times too low.",
              "mark": ["app"], "line": [3], "set": {"app": {"jam": "a"}}, "notes": [["top", "real: 215,410", "danger"]]},
         ]},
        {"part": 1, "title": "Equal rows per bucket bring the guess close",
         "chips": ["`histogram_bounds`: 101 values", "100 buckets, 1% each", "217,016 guessed, 215,410 real"],
         "show": BASE, "set": START, "links": {CP: "hide"},
         "code": {"title": "pg_stats and EXPLAIN ANALYZE", "lines": cut("box1",
             "{54,124,168,216,259,312}",
             "{87238,89567,91935,94662,97239,99991}",
             "...rows=217016 width=20)",
             "...(actual rows=215410.00 loops=1)",
             "Rows Removed by Filter: 784590")},
         "beats": [
             {"say": "So the summary keeps 101 bounds that cut the rows into 100 buckets. Each bucket holds 1% of the rows.",
              "voice": "So the summary keeps one hundred one bounds that cut the rows into one hundred buckets. Each bucket holds one percent of the rows.",
              "mark": ["past"], "move": [[SP, "back", 0]], "notes": [["left", "100 buckets, 1% each", "plain"]]},
             {"say": "A bucket is narrow where the values crowd, and wide where they are rare. This is an equi-depth histogram.",
              "voice": "A bucket is narrow where the values crowd, and wide where they are rare. This is an equi depth histogram.",
              "mark": ["past"], "notes": [["left", "an equi-depth histogram", "sand"]]},
             {"say": "The first bounds were 54, 124 and 168 cents. The last bucket went from 97,239 to 99,991.",
              "voice": "The first bounds were fifty-four, one hundred twenty-four and one hundred sixty-eight cents. The last bucket went from ninety-seven thousand two hundred thirty-nine to ninety-nine thousand nine hundred ninety-one.",
              "mark": ["past"], "line": [0, 1]},
             {"say": "Now the guess was 217,016 against 215,410 real rows. A second run guessed 211,634, because the sample is random.",
              "voice": "Now the guess was two hundred seventeen thousand sixteen, against two hundred fifteen thousand four hundred ten real rows. A second run guessed two hundred eleven thousand six hundred thirty-four, because the sample is random.",
              "mark": ["app"], "line": [2, 3], "notes": [["top", "217,016 against 215,410", "mint"]]},
         ]},
        {"part": 1, "title": "Full buckets, plus part of one bucket",
         "chips": ["`EquiDepthHistogram.fractionBelow()`", "Whole buckets, then a share", "An even spread in one bucket"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "Statistics.kt", "lines": cut("stat",
             "...sortedValues[((sortedValues.size - 1)...",
             "fun fractionBelow(v: Long): Double {",
             "  if (v <= bounds[0]) return 0.0",
             "  if (v > bounds[buckets]) return 1.0",
             "  while (bounds[i + 1] < v) i++",
             "  val inside = if (hi == lo) 1.0 else...",
             "  return (i + inside) / buckets",
             "}")},
         "beats": [
             {"say": "In the lab, you build this histogram in Kotlin. Each bound is the value at an even position of the sorted column.",
              "mark": ["past"], "line": [0]},
             {"say": "For amounts below a value, the code counts the full buckets below it.",
              "mark": ["past"], "line": [1, 4]},
             {"say": "Then it adds the part of the one bucket that holds the value. The even spread is still there, but only inside one narrow bucket.",
              "mark": ["past"], "line": [5, 6]},
             {"say": "That is how the planner turns a summary into a row guess for a range. What about an equal sign?",
              "mark": ["app"]},
         ]},
        {"part": 1, "title": "Common values give the guess for an equal sign",
         "chips": ["`most_common_vals` of `city`", "Amsterdam 0.1: guess 1,000, real 1,000", "A join: rows over distinct values"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "Statistics.kt, JoinOrder.kt, psql", "lines": cut("stat join box1",
             "fun eq(v: Long): Double {",
             "  mcv[v]?.let { return it }",
             "...rows=1000 width=18) (actual rows=1000.00",
             "fun joinSelectivity(...",
             "  1.0 / maxOf(distinctLeft, distinctRight)")},
         "beats": [
             {"say": "For an equal sign, the planner reads the list of most common values, the MCV list.",
              "voice": "For an equal sign, the planner reads the list of most common values, the M C V list.",
              "mark": ["past"], "line": [0, 1]},
             {"say": "The shop table has 10 cities, and Amsterdam has a share of 0.1. So the guess is 10,000 times 0.1: 1,000 shops.",
              "voice": "The shop table has ten cities, and Amsterdam has a share of zero point one. So the guess is ten thousand times zero point one: one thousand shops.",
              "mark": ["past"], "notes": [["left", "Amsterdam: 0.1", "plain"]]},
             {"say": "The run returned 1,000 shops. That guess is exact.",
              "voice": "The run returned one thousand shops. That guess is exact.",
              "mark": ["app"], "line": [2], "notes": [["top", "guess 1,000, real 1,000", "mint"]]},
             {"say": "For a join, the planner multiplies the rows of the two sides. Then it divides by the larger count of distinct values.",
              "mark": ["app"], "line": [3, 4]},
             {"say": "So one condition gets a good guess. Ivy's report has three.",
              "mark": ["ivy"]},
         ]},
        # ================= part 3: correlated columns
        {"part": 2, "title": "Three conditions: guessed 10, real 1,000",
         "chips": ["Amsterdam, NL and EUR", "0.1 x 0.1 x 0.1 = 10 shops", "The real count: 1,000"],
         "show": BASE, "set": START, "links": {SP: "hide"},
         "code": {"title": "psql on the test Mac", "lines": cut("box2 stat",
             "...city = 'Amsterdam' AND country = 'NL'",
             "...AND currency = 'EUR';",
             "...rows=100 width=18) (actual rows=1000.00",
             "...rows=10 width=18) (actual rows=1000.00",
             "...= selA * selB")},
         "beats": [
             {"say": "A search screen sends three dropdown values: Amsterdam, NL and EUR. Each condition keeps 10% of the shops.",
              "voice": "A search screen sends three dropdown values: Amsterdam, N L and E U R. Each condition keeps ten percent of the shops.",
              "mark": ["app"], "line": [0, 1]},
             {"say": "Make a guess: how many shops does PostgreSQL expect? It multiplies 0.1 three times, and it expects 10.",
              "voice": "Make a guess: how many shops does Postgres expect? It multiplies zero point one three times, and it expects ten.",
              "mark": ["app"], "notes": [["top", "0.1 cubed: 10 shops", "danger"]]},
             {"say": "That rule is the independence assumption: the planner treats the columns as unrelated.",
              "mark": ["app"], "line": [4], "notes": [["top", "the independence assumption", "sand"]]},
             {"say": "But each Amsterdam shop is in NL and takes EUR. Like one stadium crowd on two roads, the three conditions go together.",
              "voice": "But each Amsterdam shop is in N L and takes E U R. Like one stadium crowd on two roads, the three conditions go together.",
              "mark": ["crowd"], "set": {"app": {"crowd": True, "jam": "both"}},
              "move": [[CP, "heavy", 0], [CP, "heavy", 500]], "notes": [["right", "the crowd: correlated columns", "sand"]]},
             {"say": "One condition was guessed at 1,000 rows, two at 100, and three at 10. Each run returned 1,000.",
              "voice": "One condition was guessed at one thousand rows, two at one hundred, and three at ten. Each run returned one thousand.",
              "mark": ["app"], "line": [2, 3], "set": {"app": {"crowd": True, "jam": "both"}},
              "notes": [["right", "1,000, 100, 10; real 1,000", "danger"]]},
         ]},
        {"part": 2, "title": "Fresh statistics fail, and the error grows upward",
         "chips": ["`ANALYZE merchants` again", "10 shops guessed, 100,000 rows come", "Benchmark: 52% off at three joins"],
         "show": BASE, "set": dict(START, app={"route": "", "jam": "both", "crowd": True}), "links": {SP: "hide"},
         "code": {"title": "EXPLAIN ANALYZE, the lowest steps", "lines": cut("box3",
             "ANALYZE merchants;",
             "...rows=10 width=4) (actual rows=1000.00",
             "...rows=999 width=8) (actual rows=100000.00")},
         "beats": [
             {"say": "Ivy tries a first fix: fresh statistics with `ANALYZE`. The guess for three conditions stays at 10.",
              "voice": "Ivy tries a first fix: fresh statistics with analyze. The guess for three conditions stays at ten.",
              "mark": ["ivy"], "line": [0], "notes": [["top", "first fix fails: ANALYZE", "danger"]]},
             {"say": "Each column summary is correct. The error comes from the product of the three shares.",
              "mark": ["past"], "line": [1]},
             {"say": "A low guess at the bottom of a plan grows on the way up. The join expects 10 shops times about 100 payments, and gets 100,000 rows.",
              "voice": "A low guess at the bottom of a plan grows on the way up. The join expects ten shops times about one hundred payments, and gets one hundred thousand rows.",
              "mark": ["crowd"], "line": [2], "move": [[CP, "heavy", 0]], "notes": [["right", "999 guessed, 100,000 real", "danger"]]},
             {"say": "How common is this? The Join Order Benchmark has 113 queries over a film database, and this video did not measure it.",
              "voice": "How common is this? The Join Order Benchmark has one hundred thirteen queries over a film database, and this video did not measure it.",
              "mark": ["app"]},
             {"say": "In that paper, PostgreSQL was 10 times off or more for 16% of guesses at one join. At two joins it was 32%, at three 52%.",
              "voice": "In that paper, Postgres was ten times off or more for sixteen percent of guesses at one join. At two joins it was thirty-two percent, and at three joins, fifty-two percent.",
              "mark": ["app"], "notes": [["top", "10x off: 16%, 32%, 52%", "plain"]]},
         ]},
        {"part": 2, "title": "CREATE STATISTICS tells the app the roads fill together",
         "chips": ["`CREATE STATISTICS ... (dependencies)`", "Each degree 1.000000", "It trusts each pair it learns"],
         "show": BASE, "set": dict(START, app={"route": "", "jam": "both", "crowd": True}),
         "code": {"title": "psql on the test Mac", "lines": cut("box2",
             "CREATE STATISTICS merchants_geo",
             "  (dependencies) ON city, country, currency",
             "  FROM merchants;",
             "ANALYZE merchants;",
             "{\"2 => 3\": 1.000000, \"2 => 4\": 1.000000,...",
             "...rows=1000 width=18) (actual rows=1000.00")},
         "beats": [
             {"say": "The fix is a statistics object. `CREATE STATISTICS` names the columns that go together, and `ANALYZE` measures them.",
              "voice": "The fix is a statistics object. Create statistics names the columns that go together, and analyze measures them.",
              "mark": ["past"], "line": [0, 1, 2, 3], "move": [[SP, "back", 0]]},
             {"say": "For each pair of columns, it measures the share of rows where one value decides the other. That share is the degree.",
              "mark": ["past"], "move": [[SP, "back", 0]], "notes": [["left", "functional dependencies", "sand"]]},
             {"say": "On the test Mac, each degree was 1.000000. A city decides its country and its currency.",
              "voice": "On the test Mac, each degree was exactly one. A city decides its country and its currency.",
              "mark": ["crowd"], "line": [4], "notes": [["right", "degree 1.000000", "plain"]]},
             {"say": "Now the app knows that the roads fill together. The guess for three conditions became 1,000, and the run returned 1,000.",
              "voice": "Now the app knows that the roads fill together. The guess for three conditions became one thousand, and the run returned one thousand.",
              "mark": ["app"], "line": [5], "set": {"app": {"route": "", "jam": "", "crowd": True}},
              "notes": [["top", "the guess: 1,000", "mint"]]},
         ]},
        {"part": 2, "title": "The pair is trusted, even when it is wrong",
         "chips": ["`P(a) x (d + (1 - d) x P(b))`", "Only `=` and `IN` on constants", "Amsterdam with JP: 1,000 guessed, 0 real"],
         "show": BASE, "set": dict(START, app={"route": "", "jam": "", "crowd": True}),
         "code": {"title": "Statistics.kt and psql", "lines": cut("stat box2",
             "fun withDependency(selA: Double, ...",
             "  selA * (degree + (1.0 - degree) * selB)",
             "...city = 'Amsterdam' AND country = 'JP'",
             "...rows=1000 width=18) (actual rows=0.00")},
         "beats": [
             {"say": "The lab combines two conditions with the degree d. It takes the share of a, times d plus one minus d times the share of b.",
              "mark": ["past"], "line": [0, 1]},
             {"say": "With a degree of one, the answer is the share of a alone: 0.1, so 1,000 shops.",
              "voice": "With a degree of one, the answer is the share of a alone: zero point one, so one thousand shops.",
              "mark": ["past"], "line": [1]},
             {"say": "The fix has limits. The PostgreSQL docs say that dependencies help only conditions with an equal sign or IN on constants.",
              "voice": "The fix has limits. The Postgres docs say that dependencies help only conditions with an equal sign or in, on constants.",
              "mark": ["past"], "notes": [["left", "only = and IN", "plain"]]},
             {"say": "They also trust that the values belong together. Amsterdam with JP was guessed at 1,000 rows and returned 0.",
              "voice": "They also trust that the values belong together. Amsterdam with J P was guessed at one thousand rows and returned zero.",
              "mark": ["crowd"], "line": [2, 3], "notes": [["right", "Amsterdam and JP: 0 real", "danger"]]},
             {"say": "The kinds `mcv` and `ndistinct` cover other cases. Now, how does a guess pick the join order?",
              "voice": "The kinds M C V and N distinct cover other cases. Now, how does a guess pick the join order?",
              "mark": ["app"]},
         ]},
        # ================= part 4: the join-order search
        {"part": 3, "title": "Dynamic programming finds the best plan per group",
         "chips": ["`bestPlan()` over bitmasks", "6, 720, 3,628,800 orders", "At 12 tables: samples only"],
         "flat": {"code": {"title": "JoinOrder.kt", "lines": cut("join",
             "fun bestPlan(graph: JoinGraph, rows: (Int) -> Double...",
             "  for (t in 0 until graph.size) best[1 shl t] = ...",
             "  for (set in 1..graph.all) {",
             "    if (Integer.bitCount(set) < 2) continue",
             "    val out = rows(set)",
             "    var left = (set - 1) and set",
             "    while (left > 0) {",
             "      val right = set xor left",
             "      val l = best[left]",
             "      val r = best[right]",
             "      if (l != null && r != null &&...",
             "        val candidate = Join(l, r, out)",
             "        if (current == null || candidate.cost <...",
             "      left = (left - 1) and set")}},
         "beats": [
             {"say": "Join orders grow fast. Three tables give 6 orders, six tables give 720, and ten tables give 3,628,800.",
              "voice": "Join orders grow fast. Three tables give six orders, six tables give seven hundred twenty, and ten tables give about three point six million."},
             {"say": "But orders share parts. The cheapest plan for a group of tables stays the cheapest, whatever comes after it.",
              "line": [4]},
             {"say": "So the search starts with each table alone, then each pair, then each group of three.",
              "line": [1, 2, 3]},
             {"say": "For each group, the code tries each split into a left and a right side. It keeps the cheapest join of the two best halves.",
              "line": [5, 6, 7, 8, 9, 10, 11, 12, 13]},
             {"say": "This search is dynamic programming. It visits each group one time: 1,023 groups for 10 tables.",
              "voice": "This search is dynamic programming. It visits each group one time: one thousand twenty-three groups for ten tables.",
              "line": [2]},
             {"say": "On the test server, `geqo_threshold` is 12. At 12 tables or more, PostgreSQL samples orders, with no promise of the best.",
              "voice": "On the test server, the G E Q O threshold is twelve. At twelve tables or more, Postgres samples orders, with no promise of the best."},
         ]},
        {"part": 3, "title": "The wrong guess picks 4.6 times the work",
         "chips": ["The lab test on three tables", "Guessed: 1,020 against 20,020", "Real: 102,000 against 22,000"],
         "show": BASE, "set": dict(START, app={"route": "", "jam": "", "crowd": False}), "links": OFF,
         "code": {"title": "EstimatorTest.kt", "lines": cut("test",
             "Table(\"merchants\", 10.0),",
             "Table(\"payments\", 1_000_000.0),",
             "Table(\"chargebacks\", 20_000.0)",
             "...isCloseTo(1_020.0, offset(1e-6))",
             "0b001 to 1_000.0",
             "ideal.cost).isCloseTo(22_000.0,...",
             "...OfChosen).isCloseTo(102_000.0,...")},
         "beats": [
             {"say": "The lab runs this search on Ivy's report. The cost is the rows that the joins make on the way.",
              "mark": ["coins"], "line": [0, 1, 2]},
             {"say": "With 10 shops guessed, shops with payments first looks cheapest: 1,000 rows, then 20, so 1,020.",
              "voice": "With ten shops guessed, shops with payments first looks cheapest: one thousand rows, then twenty, so one thousand twenty.",
              "mark": ["app"], "line": [0, 3], "set": {"app": {"route": "a"}}, "notes": [["top", "guessed: 1,020", "plain"]]},
             {"say": "Payments with chargebacks first costs 20,020. So the search picks shops first.",
              "voice": "Payments with chargebacks first costs twenty thousand twenty. So the search picks shops first.",
              "mark": ["app"], "set": {"app": {"route": "a"}}},
             {"say": "Make a guess: what happens with the real 1,000 shops? The chosen order does 102,000 rows of work.",
              "voice": "Make a guess: what happens with the real one thousand shops? The chosen order does one hundred two thousand rows of work.",
              "mark": ["coins"], "line": [4, 6], "set": {"app": {"route": "a", "jam": "a"}, "coins": {"stacks": [10, 10]}},
              "notes": [["left", "chosen: 102,000 rows", "danger"]]},
             {"say": "The other order does 22,000. The planner found the best plan for the wrong numbers.",
              "voice": "The other order does twenty-two thousand. The planner found the best plan for the wrong numbers.",
              "mark": ["app"], "line": [5], "set": {"app": {"route": "b"}, "coins": {"stacks": [2, 3]}},
              "notes": [["left", "other order: 22,000", "mint"]]},
         ]},
        {"part": 3, "title": "PostgreSQL picks the nested loop: 103,172 buffers",
         "chips": ["`EXPLAIN (ANALYZE, BUFFERS)`", "1,000 index scans, then a hash join", "16 times the pages"],
         "show": BASE, "set": START, "links": {CP: "hide"},
         "code": {"title": "EXPLAIN (ANALYZE, BUFFERS)", "lines": cut("box3",
             "Buffers: shared hit=102339 read=833",
             "->  Nested Loop  (cost=5.20..3695.39...",
             "...rows=10 width=4) (actual rows=1000.00",
             "...(actual rows=100.00 loops=1000)",
             "Buffers: shared hit=6542",
             "->  Hash Join  (cost=250.50..19246.61...",
             "->  Seq Scan on payments p...",
             "Execution Time: 63.133 ms")},
         "beats": [
             {"say": "PostgreSQL makes the same choice. Read the plan from the bottom up: it expects 10 shops, and 1,000 come.",
              "voice": "Postgres makes the same choice. Read the plan from the bottom up: it expects ten shops, and one thousand come.",
              "mark": ["app"], "line": [2], "set": {"app": {"route": "a"}}},
             {"say": "So it runs a nested loop with 1,000 index scans of `payments`. It touched 103,172 buffers.",
              "voice": "So it runs a nested loop with one thousand index scans of payments. It touched one hundred three thousand one hundred seventy-two buffers.",
              "mark": ["coins"], "line": [0, 1, 3], "set": {"app": {"route": "a"}, "coins": {"stacks": [10, 10]}},
              "notes": [["left", "103,172 buffers", "danger"]]},
             {"say": "With the statistics, it expects 1,000 shops. It reads `payments` one time in a hash join: 6,542 buffers, 16 times fewer.",
              "voice": "With the statistics, it expects one thousand shops. It reads payments one time in a hash join: six thousand five hundred forty-two buffers, sixteen times fewer.",
              "mark": ["coins"], "line": [4, 5, 6], "set": {"app": {"route": "b"}, "coins": {"stacks": [1, 1]}},
              "move": [[SP, "back", 0]], "notes": [["left", "6,542 buffers", "mint"]]},
             {"say": "Both plans took 62 to 69 milliseconds in three runs, because each page was in memory. On a larger table, the scattered reads go to disk.",
              "voice": "Both plans took sixty-two to sixty-nine milliseconds in three runs, because each page was in memory. On a larger table, the scattered reads go to disk.",
              "mark": ["coins"], "line": [7], "set": {"app": {"route": "b"}, "coins": {"stacks": [1, 1]}}},
         ]},
        {"part": 3, "title": "Do not force the plan: fix the guess",
         "chips": ["A hint or an `enable_*` setting", "Benchmark: about 1 query in 10", "A forced plan ages badly"],
         "show": BASE, "set": START, "links": OFF,
         "code": {"title": "The fix, from the lesson", "lines": cut("text",
             "Fix the guess first:",
             "ANALYZE,",
             "CREATE STATISTICS for correlated columns,",
             "or a higher statistics target...",
             "...for one skewed column.")},
         "beats": [
             {"say": "In the benchmark, about 1 query in 10 ran more than 10 times slower with its own guesses. The true counts made it fast.",
              "voice": "In the benchmark, about one query in ten ran more than ten times slower with its own guesses. The true counts made it fast.",
              "mark": ["coins"], "set": {"coins": {"stacks": [10, 10]}}},
             {"say": "Most timeouts came from a nested loop with no index. The planner chose it because it guessed a few rows on the outer side.",
              "mark": ["app"], "set": {"app": {"route": "a", "jam": "a"}}},
             {"say": "The usual mistake is to force a plan: a hint, an `enable` setting, or a new join order by hand.",
              "voice": "The usual mistake is to force a plan: a hint, an enable setting, or a new join order by hand.",
              "mark": ["ivy"], "notes": [["top", "forced plan: wrong fix", "danger"]]},
             {"say": "The forced plan is wrong the next time the data changes. So fix the guess first.",
              "mark": ["past"], "line": [0], "notes": [["top", "fix the guess first", "mint"]]},
             {"say": "Run `ANALYZE`, add `CREATE STATISTICS` for correlated columns, or raise the statistics target for one skewed column.",
              "voice": "Run analyze, add create statistics for correlated columns, or raise the statistics target for one skewed column.",
              "mark": ["past"], "line": [1, 2, 3, 4]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "13 tests fail, then pass", "The boxes need Docker running"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_stub run_sol",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz",
             "./gradlew :internals:test --tests 'sfz.store.l10.*'",
             "13 tests completed, 13 failed",
             "internals/src/main/kotlin/sfz/store/l10/Statistics.kt",
             "internals/src/main/kotlin/sfz/store/l10/JoinOrder.kt",
             "./gradlew :internals:solutionTest --tests 'sfz.store.l10.*'",
             "...does more than four times the work() PASSED",
             "BUILD SUCCESSFUL in 3s",
             "docker compose -f env/postgres.yml down -v")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Run the lab tests with Gradle. The lab needs no Docker, and all 13 tests failed at first.",
              "voice": "Run the lab tests with Gradle. The lab needs no Docker, and all thirteen tests failed at first.",
              "line": [3, 4]},
             {"say": "Write the histogram and the guesses in `Statistics.kt`. Then write the join search in `JoinOrder.kt`.",
              "voice": "Write the histogram and the guesses in statistics dot K T. Then write the join search in join order dot K T.",
              "line": [5, 6]},
             {"say": "With the reference answer, all 13 tests passed in 3 seconds. One test checks the 102,000 and 22,000 rows of work.",
              "voice": "With the reference answer, all thirteen tests passed in three seconds. One test checks the one hundred two thousand and twenty-two thousand rows of work.",
              "line": [7, 8, 9]},
             {"say": "At the end, stop PostgreSQL and delete its database with `down -v`.",
              "voice": "At the end, stop Postgres and delete its database with down, dash V.",
              "line": [10]},
         ]},
        {"part": 3, "title": "Back at Ivy's report, the pages drop 16 times",
         "chips": ["Read the plan from the bottom", "The first guess 10 times off", "Run `ANALYZE` after a large load"],
         "show": BASE, "set": dict(START, app={"route": "b", "jam": "", "crowd": False}, coins={"stacks": [1, 1]}),
         "links": {CP: "hide"},
         "code": {"title": "In your world", "lines": cut("text",
             "EXPLAIN (ANALYZE, BUFFERS)",
             "...rows= and actual rows= differ by 10 times",
             "country and currency or tenant and region",
             "...run ANALYZE before the first report.")},
         "beats": [
             {"say": "The next night, the map app knows that the roads fill together. Ivy's report reads 16 times fewer pages.",
              "voice": "The next night, the map app knows that the roads fill together. Ivy's report reads sixteen times fewer pages.",
              "mark": ["ivy"], "move": [[SP, "back", 0]], "notes": [["top", "16 times fewer pages", "mint"]]},
             {"say": "The search was correct all along. The traffic guess was wrong.",
              "mark": ["app"]},
             {"say": "In your code, look for a query that is fast in a test system and slow in production. Read `EXPLAIN (ANALYZE, BUFFERS)` from the bottom up.",
              "voice": "In your code, look for a query that is fast in a test system and slow in production. Read explain, analyze, buffers, from the bottom up.",
              "mark": ["app"], "line": [0]},
             {"say": "Find the first step where the guess and the actual rows differ by 10 times or more.",
              "voice": "Find the first step where the guess and the actual rows differ by ten times or more.",
              "mark": ["past"], "line": [1], "notes": [["top", "rows= against actual rows=", "sand"]]},
             {"say": "Look hard at columns that go together, such as country and currency. After a large load, run `ANALYZE` before the first report.",
              "voice": "Look hard at columns that go together, such as country and currency. After a large load, run analyze before the first report.",
              "mark": ["crowd"], "line": [2, 3]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"programming", "morning", "nothing", "thing", "string", "setting", "everything"}
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        code = st.get("code") or (st.get("flat") or {}).get("code")
        if code:
            lim, nmax = (44, 8) if st.get("code") else (60, 14)
            if len(code["lines"]) > nmax:
                bad.append(f"step {s + 1}: {len(code['lines'])} code lines")
            for l in code["lines"]:
                if len(l) > lim:
                    bad.append(f"step {s + 1}: code line of {len(l)}: {l}")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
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
    out = ROOT / "content/story/store-10.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
