#!/usr/bin/env python3
"""The story video of sql-07, "Window frames and gaps-and-islands": writes content/story/sql-07.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/sql07_stage.py): the same bank statement with a ruler
under the current line and a sheet of paper over the lines outside the frame, the same stopwatch of the time gap and
the same summary page, and it plays alone.

The plan:
- The place: the finance office of your payment company. Anna reads the statement of account 900 with a ruler under the current line and a sheet of paper over the lines that she does not want.
- The people: Anna in finance; Elena Petrova and Jonas Weber, two customers in the login data.
- The stake: the first line of account 900 shows -350000, where -100000 belongs, and a check of the last balance never finds it. Later, a count of failures locks Jonas out for a run that never happened.
- Steps 1 to 3 (part 1): the scene and the stake; the frame is the lines in view; the default frame RANGE ... CURRENT ROW ends at the last peer, so count(*) prints 4; the fix: ORDER BY created_at, entry_id, and ROWS: -100000, -180000, -210000, -350000.
- Steps 4 to 6 (part 2): six rows back from 31 March reaches 1 March (211132); RANGE interval '6 days' gives 53325, and 36810 on 8 March; GROUPS counts sets of peers (92997 on payments 17 and 18); WHERE before the window cuts February.
- Steps 7 and 8 (part 3): last_value shows the row itself (550, 129900 next to 129900); the default frame ends at the current row; the full frame gives 275 and 18999; min with no ORDER BY; nth_value gives NULL.
- Steps 9 to 11 (part 4): lock after three failures in a row; GROUP BY counts 4 for Jonas; number twice and subtract (Elena 3 to 8 and 1 to 6, difference 2); group by the island: Elena one island of 6, Jonas two of 2; number before WHERE.
- Steps 12 to 15 (part 5): a session needs a gap in time: lag marks each start, a running sum numbers the sessions; a sequence diagram of the two levels; sessions 1, 2, 3, and 4 with a 2-minute rule; a window inside a window is an error; streaks of days with day - row_number (merchant 1000: 160 days, longest 6).
- Step 16: how to do it on your computer (Docker, psql, the lab: 6 tests fail, then all 6 pass).
- Step 17: the return.
- The first fix that fails: trust the default frame. It takes in each peer, and it ends at the current line, so last_value returns the line itself. GROUP BY counts Jonas's 4 failures as if they were one run.
- The turn: a unique tiebreak, a frame measured in days, the full frame for last_value; number twice and subtract for the islands; a mark at each long gap and a running sum for the sessions.
- The real thing: the psql boxes of the lesson and their measured output, the trap queries of the lab files, and the JUnit result, in code panels and large code steps.
- The cost or the limit: ROWS alone lets PostgreSQL choose the order of tied rows; RANGE with a distance needs one ORDER BY column that you can subtract from; WHERE runs before the window; a window function cannot read another at the same level, so the query needs two levels.
- The return: the four 09:00 lines show their own balances, Elena's run is one island and Jonas keeps his account. In your code, look for a running total whose ORDER BY does not end with a unique column, and ask where the frame of each window ends.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql07_stage import STAGE, A_S, ACCT900, MARCH, METRO, ELENA, SESS   # noqa: E402
from flat import seq                                                     # noqa: E402

RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-sql-05/s07")
LESSON = json.loads((ROOT / "content/lessons/sql-07.json").read_text())
LAB = ROOT / "labs/sql/src/main/resources/sfz/sql/l07"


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
    "xml": (ROOT / "labs/sql/build/test-results/solutionTest/TEST-sfz.sql.l07.WindowFramesTest.xml").read_text(),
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


SAY = [("PostgreSQL", "Postgres"), ("psql", "P S Q L"), ("CTE", "C T E"),
       ("UNBOUNDED PRECEDING", "unbounded preceding"), ("UNBOUNDED FOLLOWING", "unbounded following"),
       ("CURRENT ROW", "current row"), ("PRECEDING", "preceding"), ("BETWEEN", "between"), ("AND", "and"),
       ("ROWS", "rows"), ("RANGE", "range"), ("GROUPS", "groups"), ("CASE", "case"), ("ELSE", "else"),
       ("PARTITION BY", "partition by"), ("ORDER BY", "order by"), ("GROUP BY", "group by"), ("OVER", "over"),
       ("WHERE", "where"), ("NULL", "null"), ("SQL", "S Q L"), ("JUnit", "J unit"),
       ("count(*)", "count"), ("lag(occurred_at)", "lag of occurred at"), ("lag()", "lag"),
       ("row_number()", "row number"), ("row_number", "row number"), ("last_value", "last value"),
       ("first_value", "first value"), ("nth_value", "nth value"), ("login_events", "login events"),
       ("entry_id", "entry id"), ("created_at", "created at"), ("occurred_at", "occurred at")]


def voiced(t):
    t = re.sub(r"`([^`]*)`", r"\1", t)
    for a, b in SAY:
        t = re.sub(r"(?<![\w@])" + re.escape(a) + r"(?![\w])", b, t)
    return re.sub(r"(^|[.!?]\s+)([a-z])", lambda m: m.group(1) + m.group(2).upper(), t)


BASE = ["stmt", "anna"]
BAL = ["-100000", "-180000", "-210000", "-350000"]
OUTCOME = [["ok", ""], ["ok", ""], ["fail", ""], ["fail", ""], ["ok", ""]]
CLEAR = {"hot": [], "red": [], "cover": [], "ruler": None}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_LEVELS = seq(["outer query", "inner query", "login_events"], [
    {"from": "login_events", "to": "inner query", "label": "logins of one customer, in time order"},
    {"from": "inner query", "to": "inner query", "label": "lag: the time of the row before"},
    {"from": "inner query", "to": "inner query", "label": "CASE: starts_session 1 or 0"},
    {"from": "inner query", "to": "outer query", "label": "each row with its mark"},
    {"from": "outer query", "to": "outer query", "label": "running sum: the session number"},
], label="Two levels: the inner query marks each start, and the outer query sums the marks")

STORY = {
    "slug": "sql-07", "lesson": "sql-07", "section": 0,
    "title": "Which lines does the window read? Frames, gaps and islands",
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
        # ================= part 1: the default frame takes in ties
        {"part": 0, "title": "The first line of account 900 is wrong",
         "chips": ["A running balance", "Four entries at 09:00", "Only the last line is correct"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="acct 900", rows=ACCT900(["-350000"] * 4))},
         "beats": [
             {"say": "Anna works in the finance office of your payment company. She checks the statement of account 900, the company account.",
              "voice": "Anna works in the finance office of your payment company. She checks the statement of account nine hundred, the company account.",
              "mark": ["anna"], "move": [[A_S, "req", 0]], "notes": [["top", "account 900", "sand"]]},
             {"say": "Each customer deposit writes a minus on it. The statement starts with four entries at exactly 09:00 on 2 January.",
              "voice": "Each customer deposit writes a minus on it. The statement starts with four entries at exactly nine o'clock on the second of January.",
              "mark": ["stmt"], "notes": [["right", "four entries at 09:00", "plain"]]},
             {"say": "The first line must show -100000. It shows -350000, the balance after all four.",
              "voice": "The first line must show minus one hundred thousand. It shows minus three hundred fifty thousand, the balance after all four.",
              "mark": ["stmt"], "set": {"stmt": {"red": [0]}}, "notes": [["left", "line 1: -350000", "danger"]]},
             {"say": "And a check of the last balance never finds it. The last line of each batch is correct.",
              "mark": ["stmt"], "set": {"stmt": {"red": [0, 1, 2]}}},
             {"say": "In the code, the balance is a running sum over the entries. Why does the first line already hold all four?",
              "mark": ["anna"]},
         ]},
        {"part": 0, "title": "The default frame takes in each peer",
         "chips": ["`sum(...) OVER (ORDER BY created_at)`", "RANGE ends at the last peer", "`count(*)` prints 4"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="acct 900", rows=ACCT900(["-350000"] * 4), red=[0])},
         "code": {"title": "psql, database course", "lines": cut("box1",
             "sum(amount_minor) OVER (ORDER BY created_at)",
             "  AS default_frame,",
             "count(*) OVER (ORDER BY created_at)",
             "  AS rows_seen",
             "FROM ledger_entries",
             "WHERE account_id = 900")},
         "beats": [
             {"say": "Anna lays a ruler under the current line. A sheet of paper covers the lines that the sum leaves out.",
              "mark": ["stmt"], "set": {"stmt": {"ruler": 0}}, "move": [[A_S, "req", 0]], "line": [0, 1]},
             {"say": "The lines in view are the frame: the rows that a window function reads for the current row.",
              "mark": ["stmt"], "notes": [["top", "the frame: lines in view", "sand"]]},
             {"say": "With an `ORDER BY` and no frame clause, the default frame is `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`.",
              "mark": ["stmt"], "line": [0]},
             {"say": "RANGE measures by the sort value, here the time. Rows with the same time are peers.",
              "mark": ["stmt"]},
             {"say": "In RANGE mode, the frame of a row ends at its last peer. So the sheet leaves all four lines in view.",
              "mark": ["stmt"], "notes": [["right", "ends at the last peer", "danger"]]},
             {"say": "On the test Mac, `count(*)` over the same window printed 4 on the first line.",
              "voice": "On the test Mac, count over the same window printed four on the first line.",
              "mark": ["stmt"], "line": [2, 3], "notes": [["left", "rows_seen: 4", "danger"]]},
         ]},
        {"part": 0, "title": "A unique tiebreak adds one line at a time",
         "chips": ["`ORDER BY created_at, entry_id`", "-100000, -180000, -210000", "ROWS alone leaves the order open"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="acct 900", rows=ACCT900(["-350000"] * 4), ruler=0)},
         "code": {"title": "psql, database course", "lines": cut("box1 run_try0",
             "OVER (ORDER BY created_at, entry_id)",
             "ROWS BETWEEN UNBOUNDED PRECEDING",
             "  AND CURRENT ROW",
             "default_frame | rows_frame | tiebreak",
             "      -350000 |    -100000 |  -100000",
             "      -350000 |    -180000 |  -180000",
             "      -350000 |    -210000 |  -210000",
             "      -350000 |    -350000 |  -350000")},
         "beats": [
             {"say": "First change: Anna adds `entry_id` to the order. Now no line has a peer, so the frame ends at the current line.",
              "mark": ["stmt"], "line": [0],
              "set": {"stmt": {"cover": [1, 2, 3], "rows": ACCT900(["-100000", "", "", ""])}},
              "notes": [["right", "ORDER BY created_at, entry_id", "mint"]]},
             {"say": "Second change: count rows, not values. `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` stops the jump too.",
              "mark": ["stmt"], "line": [1, 2]},
             {"say": "But with ROWS alone, PostgreSQL still chooses the order of the four tied rows. So use the first change, and write the second as well.",
              "mark": ["anna"]},
             {"say": "On the test Mac, both gave -100000, -180000, -210000 and -350000.",
              "voice": "On the test Mac, both gave minus one hundred thousand, then minus one hundred eighty thousand. Then minus two hundred ten thousand, and minus three hundred fifty thousand.",
              "mark": ["stmt"], "line": [3, 4, 5, 6, 7],
              "set": {"stmt": {"cover": [], "ruler": None, "rows": ACCT900(BAL)}},
              "notes": [["left", "each line: its own balance", "mint"]]},
             {"say": "Here the ruler moves one line at a time. Next, Anna needs a frame in days, not in lines.",
              "mark": ["anna"]},
         ]},
        # ================= part 2: ROWS, RANGE and GROUPS
        {"part": 1, "title": "Six rows back from 31 March is 1 March",
         "chips": ["`ROWS BETWEEN 6 PRECEDING AND CURRENT ROW`", "211132: the full month", "A row is a day with sales"],
         "show": BASE + ["watch"],
         "set": {"stmt": dict(CLEAR, title="March", rows=MARCH(""), ruler=3), "watch": {"value": .2}},
         "code": {"title": "psql, database course", "lines": cut("box2",
             "WITH daily AS (",
             "  ...sum(amount_minor) AS volume",
             "  GROUP BY 1",
             ")",
             "sum(volume) OVER (ORDER BY day",
             "  ROWS BETWEEN 6 PRECEDING AND CURRENT ROW)",
             "  AS last_7_rows",
             "FROM daily")},
         "beats": [
             {"say": "The company wants a 7-day sales line for March: each day with sales, plus the six days before it.",
              "voice": "The company wants a seven-day sales line for March: each day with sales, plus the six days before it.",
              "mark": ["anna"], "notes": [["top", "a 7-day line for March", "sand"]]},
             {"say": "In the small data, March has sales on 7 days only: the 1st, 4th, 8th, 12th, 15th, 25th and 31st.",
              "voice": "In the small data, March has sales on seven days only: the first, fourth, eighth, twelfth, fifteenth, twenty-fifth and thirty-first.",
              "mark": ["stmt"]},
             {"say": "A CTE folds the payments into one row for each day. Then the window sums the current row and the six rows before it.",
              "mark": ["stmt"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "Anna counts six lines back from 31 March. She reaches 1 March, and the line shows 211132: the full month.",
              "voice": "Anna counts six lines back from the thirty-first of March. She reaches the first of March, and the line shows two hundred eleven thousand one hundred thirty-two: the full month.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "line": [5],
              "set": {"stmt": {"rows": MARCH("211132"), "red": [3]}},
              "notes": [["left", "ROWS 6 PRECEDING: 211132", "danger"]]},
             {"say": "Six rows back is not six days back. A row is a day with sales, and most days have none.",
              "mark": ["watch"], "notes": [["right", "a row: a sales day", "danger"]]},
         ]},
        {"part": 1, "title": "Six days back from 31 March is 25 March",
         "chips": ["`RANGE BETWEEN interval '6 days' PRECEDING`", "53325 on 31 March", "One ORDER BY column only"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("text box2 run_try1",
             "{ ROWS | RANGE | GROUPS } BETWEEN start AND end",
             "sum(volume) OVER (ORDER BY day RANGE BETWEEN",
             "  interval '6 days' PRECEDING AND CURRENT ROW)",
             "    day     | volume | last_7_rows | last_7_days",
             " 2026-03-01 |  64000 |       64000 |       64000",
             " 2026-03-04 |   5310 |       69310 |       69310",
             " 2026-03-08 |  31500 |      100810 |       36810",
             " 2026-03-12 |  37998 |      138808 |       69498",
             " 2026-03-15 |  18999 |      157807 |       56997",
             " 2026-03-25 |   1325 |      159132 |        1325",
             " 2026-03-31 |  52000 |      211132 |       53325")}},
         "beats": [
             {"say": "So Anna measures in days. `RANGE BETWEEN interval '6 days' PRECEDING` takes each row at most six days before.",
              "voice": "So Anna measures in days. Range between interval six days preceding takes each row at most six days before.",
              "line": [1, 2]},
             {"say": "On 31 March, that is the 25th and the 31st: 53325.",
              "voice": "On the thirty-first of March, that is the twenty-fifth and the thirty-first: fifty-three thousand three hundred twenty-five.",
              "line": [9, 10]},
             {"say": "On 8 March, ROWS showed 100810. RANGE showed 36810: only the 4th and the 8th.",
              "voice": "On the eighth of March, rows showed one hundred thousand eight hundred ten. Range showed thirty-six thousand eight hundred ten: only the fourth and the eighth.",
              "line": [5, 6]},
             {"say": "A frame clause has a unit, a start and an end. The unit is ROWS, RANGE or GROUPS.",
              "line": [0]},
             {"say": "A RANGE with a distance needs exactly one `ORDER BY` column. You must be able to subtract from it: a number, or a date.",
              "line": [1, 2]},
         ]},
        {"part": 1, "title": "GROUPS counts days, and WHERE cuts February",
         "chips": ["`GROUPS BETWEEN 1 PRECEDING`", "92997 on payments 17 and 18", "WHERE runs before the window"],
         "show": BASE + ["watch"],
         "set": {"stmt": dict(CLEAR, title="March", rows=MARCH("53325"), ruler=3, cover=[0, 1]), "watch": {"value": .2}},
         "code": {"title": "psql and the lab file", "lines": cut("box2 lab",
             "GROUPS BETWEEN 1 PRECEDING",
             "  AND CURRENT ROW) AS this_and_prev_day",
             "WITH daily AS (",
             "  ...WHERE status = 'succeeded'",
             "  AND created_at >= '2026-03-01' AND ...")},
         "beats": [
             {"say": "The third unit, GROUPS, counts sets of peers. One preceding group is the day with sales before the current day.",
              "mark": ["stmt"], "line": [0, 1]},
             {"say": "Payments 17 and 18 are both on 12 March. So both showed 92997: the two payments plus 7 February.",
              "voice": "Payments seventeen and eighteen are both on the twelfth of March. So both showed ninety-two thousand nine hundred ninety-seven: the two payments plus the seventh of February.",
              "mark": ["stmt"], "notes": [["right", "17 and 18: 92997", "plain"]]},
             {"say": "One trap remains: the order of a query. The `WHERE` clause runs before the window.",
              "mark": ["watch"], "line": [2, 3, 4]},
             {"say": "If the `WHERE` clause keeps only March, the first days of March cannot reach back into February.",
              "mark": ["stmt"], "line": [4], "notes": [["left", "WHERE cuts February", "danger"]]},
             {"say": "So read six days more, compute the window, and keep March in the query around it. The lab tests this with a February payment.",
              "mark": ["anna"]},
         ]},
        # ================= part 3: last_value and where the frame ends
        {"part": 2, "title": "last_value shows the line itself",
         "chips": ["`last_value(amount_minor) OVER w`", "129900 next to 129900", "Correct for the wrong reason"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="Metro", rows=METRO(["", "", "", ""]))},
         "code": {"title": "psql, database course", "lines": cut("box3",
             "first_value(amount_minor) OVER w AS largest,",
             "last_value(amount_minor)  OVER w ...",
             "WINDOW w AS (PARTITION BY merchant_id",
             "  ORDER BY amount_minor DESC)")},
         "beats": [
             {"say": "The fraud team wants each payment next to the largest and the smallest payment of its merchant.",
              "mark": ["anna"], "notes": [["top", "the largest and the smallest", "sand"]]},
             {"say": "Anna sorts each merchant from the largest down. So `first_value` is the largest, and `last_value` is the smallest.",
              "mark": ["stmt"], "line": [0, 1, 2, 3]},
             {"say": "On the test Mac, `first_value` was correct on each row. But `last_value` showed the amount of the row itself.",
              "mark": ["stmt"], "line": [1]},
             {"say": "At Volt, it showed 129900 next to 129900, and 75000 next to 75000.",
              "voice": "At Volt, it showed one hundred twenty-nine thousand nine hundred next to the same amount. And it showed seventy-five thousand next to seventy-five thousand.",
              "mark": ["stmt"], "notes": [["left", "129900 next to 129900", "danger"]]},
             {"say": "At Metro Transit, the ride of 5.50 showed 550, and the rides of 2.75 showed 275. That looks correct, for the wrong reason.",
              "voice": "At Metro Transit, the ride of five point five zero showed its own amount, and the rides of two point seven five showed theirs. That looks correct, for the wrong reason.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]],
              "set": {"stmt": {"rows": METRO(["550", "275", "275", "275"]), "red": [0]}},
              "notes": [["right", "5.50 ride: 550", "danger"]]},
         ]},
        {"part": 2, "title": "The default frame ends at the current line",
         "chips": ["`ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`", "275 on each ride", "`nth_value` gives NULL"],
         "callout": ["warn", "Rule", "Give last_value the full frame, or use min with no ORDER BY."],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="Metro", rows=METRO(["550", "275", "275", "275"]))},
         "code": {"title": "psql, database course", "lines": cut("box3 run_try2",
             "last_value(amount_minor)  OVER (w",
             "  ROWS BETWEEN UNBOUNDED PRECEDING",
             "  AND UNBOUNDED FOLLOWING) AS smallest",
             "largest | smallest_wrong | smallest",
             "    550 |            550 |      275",
             "    550 |            275 |      275",
             " 129900 |          75000 |    18999")},
         "beats": [
             {"say": "Anna lays the ruler under the 5.50 ride, and the sheet covers each line below it.",
              "voice": "Anna lays the ruler under the five point five zero ride, and the sheet covers each line below it.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "set": {"stmt": {"ruler": 0, "cover": [1, 2, 3], "red": [0]}}},
             {"say": "The window has an `ORDER BY` and no frame clause. So it gets the default frame, which ends at the last peer of the current row.",
              "mark": ["stmt"], "notes": [["right", "the frame ends here", "danger"]]},
             {"say": "So the last row of the frame is the current row. The three rides of 275 are peers, so they show 275.",
              "voice": "So the last row of the frame is the current row. The three rides of two hundred seventy-five are peers, so they show that amount.",
              "mark": ["stmt"], "line": [4, 5]},
             {"say": "Anna lifts the sheet: the full frame. `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` gives 275 on each ride.",
              "voice": "Anna lifts the sheet: the full frame. Rows between unbounded preceding and unbounded following gives two hundred seventy-five on each ride.",
              "mark": ["stmt"], "line": [0, 1, 2],
              "set": {"stmt": {"cover": [], "ruler": None, "rows": METRO(["275"] * 4), "red": []}},
              "notes": [["left", "full frame: 275 on each", "mint"]]},
             {"say": "At Volt, each row showed 18999. `min` with no `ORDER BY` works too, because its frame is the full partition.",
              "voice": "At Volt, each row showed eighteen thousand nine hundred ninety-nine. Min with no order by works too, because its frame is the full partition.",
              "mark": ["stmt"], "line": [6]},
             {"say": "`nth_value` has the same trap. On the first row of Volt, `nth_value(x, 2)` gave NULL, because the frame held one row.",
              "voice": "Nth value has the same trap. On the first row of Volt, the second value gave null, because the frame held one row.",
              "mark": ["anna"]},
         ]},
        # ================= part 4: islands, number twice and subtract
        {"part": 3, "title": "GROUP BY counts Jonas's failures as one run",
         "chips": ["`GROUP BY customer_id`", "Jonas: 4 failures", "GROUP BY does not know the order"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="Elena", rows=OUTCOME)},
         "code": {"title": "The lab file and its output", "lines": cut("lab run_try3",
             "SELECT customer_id,",
             "       count(*) AS failures,",
             "FROM login_events",
             "WHERE NOT success",
             "GROUP BY customer_id",
             "HAVING count(*) >= 3",
             " customer_id | failures",
             "          10 |        4")},
         "beats": [
             {"say": "Security wants to lock an account after three failed logins in a row. The table `login_events` has one row for each attempt.",
              "mark": ["anna"], "notes": [["top", "lock: 3 in a row", "sand"]]},
             {"say": "Elena Petrova had two successes, then six failures in two minutes, then her own success.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "set": {"stmt": {"red": [2, 3]}}},
             {"say": "The first try is the summary page. `GROUP BY` counts the failures of each customer.",
              "mark": ["page"], "add": ["page"], "line": [0, 1, 2, 3, 4, 5],
              "set": {"page": {"rows": ["Jonas", "fail: 4", ""]}}},
             {"say": "Jonas Weber failed two times in April and two times in June. A success came after each pair.",
              "mark": ["page"]},
             {"say": "`GROUP BY` counted 4 failures for him, so a rule of 3 locks him out. But he never failed three times in a row.",
              "voice": "Group by counted four failures for him, so a rule of three locks him out. But he never failed three times in a row.",
              "mark": ["page"], "line": [6, 7], "notes": [["left", "GROUP BY: Jonas has 4", "danger"]]},
             {"say": "A run of equal values with no other value between them is an island. The summary page does not know the order, so it joins the islands.",
              "mark": ["stmt"], "notes": [["right", "a run of equal values", "plain"]]},
         ]},
        {"part": 3, "title": "Number two times, then subtract",
         "chips": ["Two `row_number()` calls", "Inside a run, the difference stays", "Elena: 2 on all six"],
         "flat": {"code": {"title": "psql, database course", "lines": cut("box4 run_try3",
             "row_number() OVER (ORDER BY occurred_at, event_id)",
             "- row_number() OVER (PARTITION BY success",
             "  ORDER BY occurred_at, event_id) AS island",
             "...| success | n_all | n_same | island",
             "...| t       |     1 |      1 |      0",
             "...| t       |     2 |      2 |      0",
             "...| f       |     3 |      1 |      2",
             "...| f       |     4 |      2 |      2",
             "...| f       |     5 |      3 |      2",
             "...| f       |     6 |      4 |      2",
             "...| f       |     7 |      5 |      2",
             "...| f       |     8 |      6 |      2",
             "...| t       |     9 |      3 |      6")}},
         "beats": [
             {"say": "So Anna numbers the logins two times. First, she numbers all logins of the customer in time order.",
              "line": [0]},
             {"say": "Then she numbers them again for each outcome alone: `success` goes into the `PARTITION BY`.",
              "voice": "Then she numbers them again for each outcome alone: success goes into the partition by.",
              "line": [1, 2]},
             {"say": "Then she subtracts. Inside an island, the two numbers go up together, so the difference stays the same.",
              "line": [3]},
             {"say": "Elena's failures had overall numbers 3 to 8 and failure numbers 1 to 6. The difference was 2 on all six.",
              "voice": "Elena's failures had overall numbers three to eight and failure numbers one to six. The difference was two on all six.",
              "line": [6, 7, 8, 9, 10, 11]},
             {"say": "Her first two successes got 0, and her last success got 6. The difference is the island id.",
              "voice": "Her first two successes got zero, and her last success got six. The difference is the island id.",
              "line": [4, 5, 12]},
         ]},
        {"part": 3, "title": "Elena has one island of six",
         "chips": ["`GROUP BY customer_id, island`", "Elena 6; Jonas 2 and 2", "Number first, filter after"],
         "show": BASE + ["page"],
         "set": {"stmt": dict(CLEAR, title="Elena", rows=ELENA, red=[2, 3]), "page": {"rows": ["Jonas", "fail: 4", ""]}},
         "code": {"title": "psql, database course", "lines": cut("box4 run_try3",
             "FROM numbered",
             "WHERE NOT success",
             "GROUP BY customer_id, island",
             "customer_id | island | failures |",
             "          5 |      2 |        6 |",
             "         10 |      0 |        2 |",
             "         10 |      1 |        2 |")},
         "beats": [
             {"say": "Now Anna groups by the customer and the island id. Each island becomes one row with a count.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "line": [0, 1, 2]},
             {"say": "Elena got one island of 6 failures. So the rule locks her account, and that protects her.",
              "voice": "Elena got one island of six failures. So the rule locks her account, and that protects her.",
              "mark": ["stmt"], "line": [3, 4], "set": {"stmt": {"hot": [2, 3]}},
              "notes": [["right", "Elena: one island of 6", "mint"]]},
             {"say": "Jonas got two islands of 2. He keeps his account.",
              "voice": "Jonas got two islands of two. He keeps his account.",
              "mark": ["page"], "line": [5, 6], "set": {"page": {"rows": ["Jonas", "island: 2", "island: 2"]}},
              "notes": [["left", "Jonas: 2 and 2", "mint"]]},
             {"say": "Two details matter. Number all logins first, and keep only the failures after that.",
              "mark": ["anna"], "line": [1]},
             {"say": "If the `WHERE` clause removes the successes first, Jonas's four failures are next to each other. Then they become one island.",
              "mark": ["page"], "notes": [["left", "number first, filter after", "plain"]]},
             {"say": "And an island id is unique only inside one customer and one outcome. So group by the outcome too.",
              "mark": ["stmt"]},
         ]},
        # ================= part 5: sessions and streaks, gaps measured in time
        {"part": 4, "title": "A long gap in time starts a session",
         "chips": ["`lag(occurred_at)`, then a running `sum`", "More than 10 minutes", "The first login gets NULL"],
         "show": BASE + ["watch", "page"],
         "set": {"stmt": dict(CLEAR, title="Elena", rows=SESS("")), "page": {"rows": ["Jonas", "island: 2", "island: 2"]},
                 "watch": {"value": .5}},
         "code": {"title": "psql, database course", "lines": cut("text",
             "CASE WHEN",
             "  occurred_at - lag(occurred_at) OVER w",
             "  <= interval '10 minutes'",
             "  THEN 0 ELSE 1 END AS starts_session",
             "sum(starts_session) OVER (PARTITION BY",
             "  customer_id ORDER BY occurred_at, ...",
             "FROM flagged;")},
         "beats": [
             {"say": "A login session is a burst of logins less than 10 minutes apart. The two counters cannot find it.",
              "voice": "A login session is a burst of logins less than ten minutes apart. The two counters cannot find it.",
              "mark": ["watch"], "notes": [["top", "session: gaps under 10 min", "sand"]]},
             {"say": "Here the gap is a time, not a change of value. So Anna builds the sessions in two steps.",
              "mark": ["anna"]},
             {"say": "First, mark the start. A login starts a session if more than 10 minutes passed since the login before it.",
              "voice": "First, mark the start. A login starts a session if more than ten minutes passed since the login before it.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "line": [0, 1, 2, 3], "set": {"stmt": {"hot": [0, 1, 2]}}},
             {"say": "`lag(occurred_at)` reads the time of the row before. The first login has no row before it, so `lag` gives NULL.",
              "voice": "Lag of occurred at reads the time of the row before. The first login has no row before it, so lag gives null.",
              "mark": ["stmt"], "line": [1]},
             {"say": "The comparison is then NULL, not true. So CASE goes to ELSE, and the first login starts a session.",
              "mark": ["stmt"], "line": [3]},
             {"say": "Second, a running sum of the marks adds 1 at each start. So each row up to the next start has the same number.",
              "voice": "Second, a running sum of the marks adds one at each start. So each row up to the next start has the same number.",
              "mark": ["stmt"], "line": [4, 5, 6], "notes": [["right", "running sum: the session", "mint"]]},
         ]},
        {"part": 4, "title": "Two levels: mark first, then sum",
         "chips": ["An inner query and an outer query", "The mark comes before the sum", "One level each"],
         "flat": {"svg": SEQ_LEVELS},
         "beats": [
             {"say": "Here is the order, from top to bottom. The inner query reads the logins of one customer in time order.",
              "n": 1, "hi": ["m0"]},
             {"say": "For each row, `lag` reads the time of the row before.",
              "n": 2, "hi": ["m1"]},
             {"say": "Then CASE turns the gap into a mark: 1 after a long gap, 0 after a short one.",
              "voice": "Then case turns the gap into a mark: one after a long gap, zero after a short one.",
              "n": 3, "hi": ["m2"]},
             {"say": "Each row goes up to the outer query with its mark. Only there does the running sum read the marks.",
              "n": 5, "hi": ["m3", "m4"]},
             {"say": "The sum needs each mark first. So the mark and the sum cannot be in one level.",
              "n": 5, "hi": ["m4"]},
         ]},
        {"part": 4, "title": "Elena's success joins her third session",
         "chips": ["Sessions 1, 2 and 3", "A 2-minute rule makes 4", "A window inside a window fails"],
         "show": BASE + ["watch"],
         "set": {"stmt": dict(CLEAR, title="Elena", rows=SESS("")), "watch": {"value": .5}},
         "code": {"title": "Output of the sessions query", "lines": cut("box5 run_try4 text",
             "...| success | starts_session | session",
             "...| t       |              1 |       1",
             "...| t       |              1 |       2",
             "...| f       |              1 |       3",
             "...| f       |              0 |       3",
             "...| t       |              0 |       3",
             "window function calls cannot be nested")},
         "beats": [
             {"say": "Elena got three sessions: 20 January, and 19:40 on 6 March. Then the burst from 19:52.",
              "voice": "Elena got three sessions: the twentieth of January, and nineteen forty on the sixth of March. Then the burst from nineteen fifty-two.",
              "mark": ["stmt"], "line": [0, 1, 2, 3], "set": {"stmt": {"hot": [0, 1, 2]}}},
             {"say": "Her own success at 19:58 came 4 minutes 20 seconds after the last failure. So it joined that session.",
              "voice": "Her own success at nineteen fifty-eight came four minutes and twenty seconds after the last failure. So it joined that session.",
              "mark": ["stmt"], "line": [4, 5], "set": {"stmt": {"rows": SESS("3"), "hot": [3]}},
              "notes": [["right", "19:58 joins session 3", "mint"]]},
             {"say": "With a 2-minute rule, that success started a fourth session.",
              "voice": "With a two-minute rule, that success started a fourth session.",
              "mark": ["watch"], "set": {"stmt": {"rows": SESS("4")}, "watch": {"value": .1}},
              "notes": [["left", "2 minutes: session 4", "plain"]]},
             {"say": "Why two levels? A window function cannot read the result of another window function at the same level.",
              "mark": ["anna"]},
             {"say": "On the test Mac, a sum over a `lag` at one level failed: window function calls cannot be nested.",
              "mark": ["stmt"], "line": [6], "notes": [["right", "nested window: error", "danger"]]},
         ]},
        {"part": 4, "title": "Days in a row: subtract from the date",
         "chips": ["`day - row_number() OVER (ORDER BY day)`", "160 days with sales", "One row for each day first"],
         "show": BASE, "set": {"stmt": dict(CLEAR, title="shop 1000", rows=[["6-11 May", "6"], ["Jun-Jul", "5"], ["21-24 Jan", "4"]])},
         "code": {"title": "psql, the large data set", "lines": cut("box5 run_try4",
             "day - row_number() OVER (ORDER BY day)::int",
             " first_day  |  last_day  | days",
             " 2026-05-06 | 2026-05-11 |    6",
             " 2026-06-27 | 2026-07-01 |    5",
             " 2026-01-21 | 2026-01-24 |    4",
             " active_days",
             "         160")},
         "beats": [
             {"say": "For whole days, the counter trick works on dates. Number the days with sales, and subtract the number from the date.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "line": [0]},
             {"say": "On days in a row, the result stays the same date. So that date names the streak.",
              "mark": ["stmt"]},
             {"say": "The trick needs one row for each day. So the query first takes the distinct days with sales.",
              "mark": ["stmt"]},
             {"say": "On the large data set, merchant 1000 had sales on 160 days.",
              "voice": "On the large data set, merchant one thousand had sales on one hundred sixty days.",
              "mark": ["stmt"], "line": [5, 6]},
             {"say": "Its longest streak was 6 days, from 6 to 11 May.",
              "voice": "Its longest streak was six days, from the sixth to the eleventh of May.",
              "mark": ["stmt"], "line": [1, 2], "set": {"stmt": {"hot": [0]}}, "notes": [["left", "longest: 6 days", "mint"]]},
             {"say": "In Kotlin, the same job is one loop with a counter. The counter starts a new group when the value changes, or the gap is too big.",
              "mark": ["anna"]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text xml",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.sql.l07.*'",
             "src/main/resources/sfz/sql/l07/clearing_statement.sql",
             "src/main/resources/sfz/sql/l07/seven_day_volume.sql",
             "src/main/resources/sfz/sql/l07/failed_login_streaks.sql",
             "./gradlew :sql:test --tests 'sfz.sql.l07.*'",
             "clearing_statement adds tied entries one at a time()",
             "...counts failures in a row, not in total()",
             "tests=\"6\" skipped=\"0\" failures=\"0\" errors=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL with Docker, and open psql for the boxes.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres with Docker, and open P S Q L for the boxes.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle. Testcontainers starts PostgreSQL 18 with the course data.",
              "voice": "Then run the lab tests with Gradle. Testcontainers starts Postgres eighteen with the course data.",
              "line": [3]},
             {"say": "On the test Mac, all 6 tests failed at first. Fix the statement so that tied entries add one at a time.",
              "voice": "On the test Mac, all six tests failed at first. Fix the statement so that tied entries add one at a time.",
              "line": [4]},
             {"say": "Fix the 7-day line, and reach back into February. Fix the streak finder: three or more failures in a row.",
              "voice": "Fix the seven-day line, and reach back into February. Fix the streak finder: three or more failures in a row.",
              "line": [5, 6]},
             {"say": "Run the tests again. With the reference answer, all 6 tests passed, with 0 failures.",
              "voice": "Run the tests again. With the reference answer, all six tests passed, with zero failures.",
              "line": [7, 8, 9, 10]},
             {"say": "Each exercise has a second test that adds rows first. So an answer that you type by hand fails.",
              "line": [10]},
         ]},
        {"part": 4, "title": "Each line shows its own balance again",
         "chips": ["A unique column at the end", "Where does each frame end?", "Number first, filter after"],
         "show": BASE + ["page"],
         "set": {"stmt": dict(CLEAR, title="acct 900", rows=ACCT900(BAL)), "page": {"rows": ["Jonas", "island: 2", "island: 2"]}},
         "beats": [
             {"say": "Back to account 900. Each 09:00 entry now shows its own balance.",
              "voice": "Back to account nine hundred. Each nine o'clock entry now shows its own balance.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]]},
             {"say": "The lines read -100000, then -180000. Then -210000, and -350000.",
              "voice": "The lines read minus one hundred thousand, then minus one hundred eighty thousand. Then minus two hundred ten thousand, and minus three hundred fifty thousand.",
              "mark": ["stmt"], "move": [[A_S, "req", 0]], "set": {"stmt": {"hot": [0, 1, 2, 3]}},
              "notes": [["left", "each line: its own balance", "mint"]]},
             {"say": "Elena's run is one island, so security locks her account. Jonas keeps his.",
              "mark": ["page"], "notes": [["right", "Jonas keeps his account", "mint"]]},
             {"say": "In your code, look at each running total. Does its `ORDER BY` end with a unique column, such as `entry_id`?",
              "mark": ["stmt"], "notes": [["top", "a unique column last?", "sand"]]},
             {"say": "And where does the frame of each window end? For `last_value`, give it the full frame.",
              "mark": ["anna"], "notes": [["top", "where does each frame end?", "mint"]]},
         ]},
    ],
}

ALLOWED_ING = {"preceding", "following", "morning", "evening", "nothing", "thing", "string", "something", "setting", "during", "grouping", "running", "having"}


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
    out = ROOT / "content/story/sql-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
