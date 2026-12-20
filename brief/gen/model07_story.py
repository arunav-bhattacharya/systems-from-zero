#!/usr/bin/env python3
"""The story video of model-07, "Recursive CTEs: trees and graphs in SQL": writes content/story/model-07.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/model07_stage.py): the same phone tree, the same people
and the same objects, and it plays alone.

The plan:
- The place: your shop wants the full chain of friends that each customer brought in, and you find it the way a school passes news: a phone tree, from your desk.
- The people: you at the desk, and Asha, Ben and Farid on the phone. The other customers are numbers (4, 8, 13).
- The stake: two fixed rounds of calls give 4, 8, 13; when number 13 invites a friend, the list is one person short, and no error comes.
- Steps 1 to 3 (part 1): thirteen customers in a forest of five trees; one self join for each level gives 4 | 8 | 13; the depth is written into the query; a loop in Kotlin stops when a turn finds nobody.
- Steps 4 to 7 (part 2): WITH RECURSIVE (an anchor, a recursive term, the working table); four rounds and 13 rows, loops=4; a round cannot count, and nothing limits the rounds; the walk over 50,000 customers; a calendar of days made from nothing.
- Steps 8 to 10 (part 3): the names come back round by round (breadth-first); each call carries its chain, the path array; ORDER BY path gives depth-first order, and SEARCH DEPTH FIRST does it too; the same loop walks up from 13 to Ben and stops on NULL.
- Steps 11 to 14 (part 4): one edit records Asha as invited by Farid, and the walk runs until a timeout of 3 s; UNION looks like a fix and gives 35 rows; the path check and the CYCLE clause stop at Asha (6 rows); money loops too (8 rows for 5 accounts), so group after the walk.
- Steps 15 to 16 (part 5): SQL/PGQ draws the walk as a pattern (GRAPH_TABLE, MATCH, {1,6}, ANY SHORTEST); Oracle 23ai runs it, PostgreSQL 18.7 rejects it.
- Step 17: how to do it on your computer. Step 18: the return.
- The first fix that fails: more joins, one for each level (the depth stays fixed); later, UNION in place of UNION ALL against a loop (a depth column makes each row new).
- The turn: call round after round from the list of the last round, until a round names nobody; each call carries its chain, so it sorts the tree and sees a repeat.
- The real thing: the psql boxes and their measured output (4 | 8 | 13, the rounds and loops=4, the refused count, the calendar, the paths, the timeout, the CYCLE rows), the lab files referral_tree.sql and money_reach.sql and the output of the money walk, in code panels.
- The cost or the limit: the tree is computed again in each query (36 to 51 ms for 50,000 customers); a walk over data that loops needs a guard and a timeout; the path methods do not remember what another path found; PostgreSQL 18 has no graph pattern.
- The return: back at the phone tree, the friend of 13 is on the list and Asha comes once. In your code, look for a loop of queries in Kotlin, and for a walk over data that people edit with no CYCLE clause.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model07_stage import STAGE, L as LIST   # noqa: E402

LAB = ROOT / "labs/sql/src"
RUN = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-sql09/run")
LESSON = json.loads((ROOT / "content/lessons/model-07.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


SRC = {
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "tree": (LAB / "solution/resources/sfz/model/l07/referral_tree.sql").read_text(),
    "money": (LAB / "solution/resources/sfz/model/l07/money_reach.sql").read_text(),
    "days": (LAB / "solution/resources/sfz/model/l07/daily_volume_march.sql").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake")) + "\n" + LESSON["deeper"]["body"])
            .replace("`", "") + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs",
}
if RUN.exists():   # the raw measured output, when this computer still has it
    for f in list(RUN.glob("r7/*.out")) + list(RUN.glob("res1/*.xml")):
        SRC["run_" + f.stem] = f.read_text()


def cut(where, *lines):
    """A panel: each line is copied from one line of one of the sources `where`. A "..." marks a cut: each piece around
    it is in that same line of the source."""
    keys = where.split()
    for l in lines:
        parts = [q.strip() for q in l.split("...") if q.strip()]
        if parts and not any(any(all(q in line for q in parts) for line in SRC.get(k, "").splitlines()) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


YA, YB, AF, BT = "ya", "yb", "af", "bt"
ALL = ["list", "you", "asha", "ben", "farid", "n13", "glass", "pattern"]
PEOPLE = ["list", "you", "asha", "ben", "farid", "n13"]


def links(*show):
    return {k: ("solid" if k in show else "hide") for k in (YA, YB, AF, BT)}


THINGS = json.loads(json.dumps(STAGE["things"]))
# deeper steps: a calendar on a stand, for the days that the loop makes from nothing
THINGS["day"] = {"kind": "DayLeaf", "at": [-4, -7], "phone": None, "name": "Calendar", "tag": "over",
                 "opts": {"month": "June", "day": "1"}}

STORY = {
    "slug": "model-07", "lesson": "model-07", "section": 0,
    "title": "Round after round of calls: recursive CTEs",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    # the frame of the video keeps the bottom 118 px free for the captions: the side notes sit higher than on the page
    "view": STAGE["view"],
    "slots": {"top": {"wide": [0, -216]}, "left": {"wide": [-250, 150]}, "right": {"wide": [250, 150]}},
    "things": THINGS,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: one join for each level
        {"part": 0, "title": "You want the full chain of Ben's friends",
         "chips": ["`customers.referred_by`", "13 customers, five trees", "The depth is not known"],
         "show": PEOPLE, "set": {"list": LIST("1 2 7 9 11")}, "links": links(YA, YB, AF, BT),
         "beats": [
             {"say": "Your shop rewards customers who bring friends. You want the full chain of friends under each customer.",
              "mark": ["you"], "notes": [["top", "the chain of friends", "sand"]]},
             {"say": "Picture a phone tree, the chain of calls that a school uses to pass news. You sit at the desk with the phone.",
              "mark": ["you"], "move": [[YA, "ping", 0], [YB, "ping", 0]]},
             {"say": "The table `customers` has 13 rows. For each customer, the column `referred_by` holds the id of the inviter.",
              "voice": "The table customers has thirteen rows. For each customer, the column referred by holds the id of the inviter.",
              "mark": ["list"], "notes": [["top", "referred_by: the inviter", "plain"]]},
             {"say": "Each customer has one parent at most. Five customers have none: they are roots, and the data is a forest of five trees.",
              "mark": ["list"], "notes": [["top", "five roots, five trees", "sand"]]},
             {"say": "The depth of a customer is the number of steps down from the root. How deep is the chain under Ben?",
              "mark": ["ben"]},
         ]},
        {"part": 0, "title": "Two fixed rounds of calls give 4, 8, 13",
         "chips": ["One self join for each level", "`4 | 8 | 13`", "The depth is in the query"],
         "show": ALL, "set": {"list": LIST("Ben: 4", "", "")}, "links": links(YB, BT),
         "code": {"title": "psql, database course", "lines": cut("box0 run_t1",
             "SELECT c.customer_id AS level1, ...",
             "FROM customers c",
             "LEFT JOIN customers g  ON ...",
             "LEFT JOIN customers gg ON ...",
             "WHERE c.referred_by = 2;",
             " level1 | level2 | level3",
             "      4 |      8 |     13")},
         "beats": [
             {"say": "You call Ben and ask whom he invited. He names number 4, and you call number 4.",
              "voice": "You call Ben and ask whom he invited. He names number four, and you call number four.",
              "mark": ["ben"], "line": [4], "move": [[YB, "ping", 0], [YB, "back", 900, "back"]]},
             {"say": "In the code, one round of calls is one query. The next round is a self join, a join of the table with itself.",
              "mark": ["list"], "line": [1, 2]},
             {"say": "Number 4 names number 8, and number 8 names number 13. That takes one more join.",
              "voice": "Number four names number eight, and number eight names number thirteen. That takes one more join.",
              "mark": ["n13"], "line": [3], "set": {"list": LIST("Ben: 4", "8", "13")},
              "move": [[BT, "ping", 0], [BT, "back", 900, "back"]]},
             {"say": "The query with two joins under Ben returned one row: 4, 8, 13.",
              "voice": "The query with two joins under Ben returned one row: four, eight, thirteen.",
              "mark": ["list"], "line": [5, 6], "notes": [["right", "under Ben: 4, 8, 13", "mint"]]},
         ]},
        {"part": 0, "title": "A new level is missed, with no error",
         "chips": ["A loop in Kotlin", "One join for each level", "The list is one short"],
         "show": ALL, "set": {"list": LIST("Ben: 4", "8", "13")}, "links": links(YB, BT),
         "code": {"title": "The loop, in Kotlin", "lines": cut("text",
             "var frontier = listOf(1L) ...",
             "val downline = mutableListOf<Long>()",
             "while (frontier.isNotEmpty()) {",
             "  frontier = customers.filter ...",
             "    .map { it.id }",
             "  downline += frontier ...",
             "}")},
         "beats": [
             {"say": "Now number 13 invites a friend. Make a guess: what does the query with two joins give?",
              "voice": "Now number thirteen invites a friend. Make a guess: what does the query with two joins give?",
              "mark": ["n13"]},
             {"say": "It gives the same row. The new friend is not on the list, and no error comes.",
              "mark": ["n13"], "notes": [["right", "a fourth level: missed", "danger"]]},
             {"say": "The query knows the depth before it runs. Each further level needs one more join, so the first fix fails too.",
              "mark": ["list"], "notes": [["top", "first fix: more joins", "danger"]]},
             {"say": "In Kotlin, you write a loop. Each turn finds the children of the customers that the turn before found.",
              "mark": ["you"], "line": [0, 1, 2, 3, 4, 5, 6]},
             {"say": "The loop stops when a turn finds nobody, and nothing in it knows the depth. Can SQL do the same?",
              "voice": "The loop stops when a turn finds nobody, and nothing in it knows the depth. Can S Q L do the same?",
              "mark": ["you"], "line": [2]},
         ]},
        # ================= part 2: WITH RECURSIVE
        {"part": 1, "title": "Each round calls only the last round's names",
         "chips": ["`WITH RECURSIVE`", "An anchor, then a recursive term", "The working table"],
         "show": PEOPLE, "set": {"list": LIST("round 0", "1 2 7 9 11", "")}, "links": links(YA, YB),
         "code": {"title": "psql, database course", "lines": cut("box1 text",
             "WITH RECURSIVE tree AS (",
             "  SELECT customer_id, 0 AS depth FROM ...",
             "  WHERE referred_by IS NULL",
             "UNION ALL",
             "  SELECT c.customer_id, t.depth + 1 ...",
             "  FROM customers c JOIN tree t ON ...",
             ")",
             "SELECT * FROM tree;")},
         "beats": [
             {"say": "So you keep one list: the people to call in the next round. It starts with the five roots.",
              "mark": ["list"], "line": [1, 2], "notes": [["top", "the list: the next round", "sand"]]},
             {"say": "In each round, you call only the people on the list. Each new name goes on the list for the round after.",
              "mark": ["you"], "line": [4, 5], "move": [[YA, "ping", 0], [YB, "ping", 0], [YA, "back", 900, "back"], [YB, "back", 900, "back"]]},
             {"say": "In the code, this is `WITH RECURSIVE`. `WITH` gives a query a name, and `RECURSIVE` lets that query read itself.",
              "voice": "In the code, this is with recursive. With gives a query a name, and recursive lets that query read itself.",
              "mark": ["list"], "line": [0]},
             {"say": "The first part is the anchor: the start rows. The part after `UNION ALL` is the recursive term: one step down.",
              "voice": "The first part is the anchor: the start rows. The part after union all is the recursive term: one step down.",
              "mark": ["list"], "line": [1, 3, 4]},
             {"say": "In the code, your list is the working table. It holds the rows of the last round only.",
              "mark": ["list"], "notes": [["top", "the list: the working table", "sand"]]},
         ]},
        {"part": 1, "title": "Four rounds, thirteen people, then the loop stops",
         "chips": ["`WorkTable Scan`, `loops=4`", "4, 3 and 1 people, then nobody", "Nothing calls itself"],
         "show": PEOPLE, "set": {"list": LIST("round 1", "3 4 5 12", "")}, "links": links(YA, YB, AF, BT),
         "code": {"title": "Output on the test Mac", "lines": cut("box1 run_t2",
             " depth |    found",
             "     0 | {1,2,7,9,11}",
             "     1 | {3,4,5,12}",
             "     2 | {6,8,10}",
             "     3 | {13}",
             "->  WorkTable Scan on tree t ...",
             "...(actual rows=3.25 loops=4)")},
         "beats": [
             {"say": "Round 1 finds 3, 4, 5 and 12. Round 2 finds 6, 8 and 10.",
              "voice": "Round one finds three, four, five and twelve. Round two finds six, eight and ten.",
              "mark": ["asha", "ben"], "line": [2, 3], "set": {"list": LIST("round 2", "6 8 10", "")},
              "move": [[YA, "ping", 0], [YB, "ping", 0], [AF, "ping", 900], [BT, "ping", 900]]},
             {"say": "Round 3 finds number 13. Round 4 finds nobody, and the loop stops with 13 rows.",
              "voice": "Round three finds number thirteen. Round four finds nobody, and the loop stops with thirteen rows.",
              "mark": ["list"], "line": [4], "set": {"list": LIST("round 4", "nobody", "")},
              "notes": [["top", "an empty round: stop", "mint"]]},
             {"say": "You never needed to know the depth.",
              "mark": ["you"]},
             {"say": "So nothing calls itself. The PostgreSQL docs say that such queries are evaluated iteratively, one round after another.",
              "voice": "So nothing calls itself. The Postgres docs say that such queries are evaluated iteratively, one round after another.",
              "mark": ["list"]},
             {"say": "`EXPLAIN ANALYZE` shows the rounds: four loops on the step `WorkTable Scan`. The fourth loop found nobody.",
              "voice": "Explain analyze shows the rounds: four loops on the step work table scan. The fourth loop found nobody.",
              "mark": ["list"], "line": [5, 6], "notes": [["top", "loops=4", "plain"]]},
         ]},
        {"part": 1, "title": "A round cannot count, so count after the loop",
         "chips": ["`count(*)` in the recursive term", "Refused with an error", "No limit on the rounds"],
         "show": PEOPLE, "set": {"list": LIST("round 4", "nobody", "")}, "links": links(),
         "code": {"title": "psql, database course", "lines": cut("box1 run_t2 worked",
             "SELECT count(*)::bigint FROM customers c ...",
             "ERROR:  aggregate functions are not allowed",
             "  in a recursive query's recursive term",
             "count(*) FILTER (WHERE b.depth > 0) ...",
             " ancestor_id |   full_name   | downline ...",
             "           1 | Asha Rao      |        4 ...")},
         "beats": [
             {"say": "Each round sees only the list of the last round. So a round cannot count the whole chain.",
              "mark": ["list"]},
             {"say": "With `count(*)` in the recursive term, PostgreSQL refused: aggregate functions are not allowed there.",
              "voice": "With count star in the recursive term, Postgres refused: aggregate functions are not allowed there.",
              "mark": ["list"], "line": [0, 1, 2], "notes": [["left", "a count: refused", "danger"]]},
             {"say": "Count in the main query, after the loop. Asha has 4 people below her.",
              "voice": "Count in the main query, after the loop. Asha has four people below her.",
              "mark": ["asha"], "line": [3, 4, 5], "notes": [["left", "count after the loop", "mint"]]},
             {"say": "The loop stops only on an empty round.",
              "mark": ["list"]},
             {"say": "PostgreSQL has no limit on the rounds. The SQL Server docs give a default of one hundred levels.",
              "voice": "Postgres has no limit on the rounds. The S Q L Server docs give a default of one hundred levels.",
              "mark": ["list"]},
             {"say": "On the large data set, the walk over 50,000 customers ran the recursive term 8 times. It took 36 to 51 milliseconds.",
              "voice": "On the large data set, the walk over fifty thousand customers ran the recursive term eight times. It took thirty-six to fifty-one milliseconds.",
              "mark": ["you"], "notes": [["top", "50,000 customers: 36-51 ms", "plain"]]},
         ]},
        {"part": 1, "title": "The loop can make days from nothing",
         "chips": ["An anchor day, then `day + 1`", "7 days, one with a payment", "A `LEFT JOIN` keeps quiet days"],
         "show": ["you", "list", "day"], "set": {"list": LIST("June", "1 to 7", "")}, "links": links(),
         "code": {"title": "psql, database course", "lines": cut("box1 run_t3",
             "WITH RECURSIVE days AS (",
             "  SELECT date '2026-06-01' AS day",
             "UNION ALL",
             "  SELECT day + 1 FROM days ...",
             "LEFT JOIN payments p",
             " 2026-06-03 |        0 |      0",
             " 2026-06-04 |        1 |   5875",
             " 2026-06-05 |        0 |      0")},
         "beats": [
             {"say": "The same loop can make rows from nothing, such as one row for each day of a week.",
              "mark": ["day"]},
             {"say": "The anchor is the first day, the first of June. The recursive term adds one day until the seventh.",
              "mark": ["day"], "line": [0, 1, 2, 3], "set": {"day": {"month": "June", "day": "7"}}},
             {"say": "Then a `LEFT JOIN` attaches the paid payments to the days. A day with no payment stays, with a count of 0.",
              "voice": "Then a left join attaches the paid payments to the days. A day with no payment stays, with a count of zero.",
              "mark": ["list"], "line": [4]},
             {"say": "Make a guess: how many of the seven days have a payment?",
              "mark": ["day"]},
             {"say": "One day has one: the fourth of June, with 5875 cents. The other six days count 0.",
              "voice": "One day has one: the fourth of June, with five thousand eight hundred seventy-five cents. The other six days count zero.",
              "mark": ["day"], "line": [5, 6, 7], "set": {"day": {"month": "June", "day": "4"}},
              "notes": [["top", "June 4: 1 payment, 5875", "mint"]]},
         ]},
        # ================= part 3: the path down the walk
        {"part": 2, "title": "Names come back round by round, not by branch",
         "chips": ["No order to trust", "1, then 3 and 5, then 6 and 10", "A printed tree needs branches"],
         "show": PEOPLE, "set": {"list": LIST("1", "3 5", "6 10")}, "links": links(YA, AF),
         "code": {"title": "Output on the test Mac", "lines": cut("run_t2",
             " customer_id |   full_name   | depth ...",
             "           1 | Asha Rao      |     0 ...",
             "           3 | Chloe Martin  |     1 ...",
             "           5 | Elena Petrova |     1 ...",
             "           6 | Farid Haddad  |     2 ...",
             "          10 | Jonas Weber   |     2 ...")},
         "beats": [
             {"say": "Now you want to print the tree under Asha. The rows of a recursive query have no order that you can trust.",
              "mark": ["asha"]},
             {"say": "On the test Mac, they came out round by round: 1, then 3 and 5, then 6 and 10.",
              "voice": "On the test Mac, they came out round by round: one, then three and five, then six and ten.",
              "mark": ["list"], "line": [1, 2, 3, 4, 5], "notes": [["left", "by rounds: 1, 3-5, 6-10", "plain"]]},
             {"say": "That is breadth-first order: one full level after the other.",
              "mark": ["list"], "notes": [["top", "breadth-first", "plain"]]},
             {"say": "A printed tree needs depth-first order: 1, 3, 6, then 5 and 10. It goes down one branch to the bottom first.",
              "voice": "A printed tree needs depth first order: one, three, six, then five and ten. It goes down one branch to the bottom first.",
              "mark": ["farid"], "move": [[YA, "ping", 0], [AF, "ping", 800]]},
             {"say": "So each call must carry something down the chain.",
              "mark": ["asha"]},
         ]},
        {"part": 2, "title": "Sorted by its chain, Farid follows his inviter",
         "chips": ["`d.path || c.customer_id`", "Farid's path is `{1,3,6}`", "`ORDER BY path`: depth-first"],
         "show": PEOPLE, "set": {"list": LIST("{1}", "{1,3}", "{1,3,6}")}, "links": links(YA, AF),
         "code": {"title": "psql, database course", "lines": cut("box2 tree",
             "..., 0 AS depth, ARRAY[customer_id] AS path",
             "..., d.depth + 1, d.path || c.customer_id",
             "SELECT * FROM downline ORDER BY path;",
             "           1 | Asha Rao      | ... | {1}",
             "           3 | Chloe Martin  | ... | {1,3}",
             "           6 | Farid Haddad  | ... | {1,3,6}",
             "           5 | Elena Petrova | ... | {1,5}")},
         "beats": [
             {"say": "The recursive term already carries the depth down: depth plus one. It can carry the chain too.",
              "mark": ["list"], "line": [1]},
             {"say": "Asha starts the chain with her own number. Each person adds their own number at the end.",
              "mark": ["asha"], "line": [0, 1], "move": [[YA, "ping", 0], [AF, "ping", 800]]},
             {"say": "Farid hears 1 and 3, and adds 6. In the code, the chain is the path, an array column.",
              "voice": "Farid hears one and three, and adds six. In the code, the chain is the path, an array column.",
              "mark": ["farid"], "notes": [["left", "Farid's path: {1,3,6}", "sand"]]},
             {"say": "PostgreSQL compares two arrays element by element, as a dictionary compares words letter by letter.",
              "voice": "Postgres compares two arrays element by element, as a dictionary compares words letter by letter.",
              "mark": ["list"]},
             {"say": "So `ORDER BY path` gives depth-first order, and the first element of the path is the root.",
              "voice": "So order by path gives depth first order, and the first element of the path is the root.",
              "mark": ["list"], "line": [2, 3, 4, 5, 6], "notes": [["right", "1, 3, 6, then 5", "mint"]]},
             {"say": "PostgreSQL 18 also has a standard clause for the sort: `SEARCH DEPTH FIRST BY`. The path that you build works in more databases.",
              "voice": "Postgres eighteen also has a standard clause for the sort: search depth first by. The path that you build works in more databases.",
              "mark": ["list"]},
         ]},
        {"part": 2, "title": "The same loop walks up to Ben",
         "chips": ["`c.customer_id = u.referred_by`", "13, 8, 4, then Ben", "A NULL ends the walk"],
         "show": PEOPLE, "set": {"list": LIST("up from 13", "8 4 2", "")}, "links": links(YB, BT),
         "code": {"title": "psql, database course", "lines": cut("box2",
             "WITH RECURSIVE up AS (",
             "  ... FROM customers WHERE customer_id = 13",
             "UNION ALL",
             "  ... ON c.customer_id = u.referred_by",
             ")",
             "SELECT * FROM up;")},
         "beats": [
             {"say": "The same loop walks up. Start from number 13, and turn the join around: join each row to its inviter.",
              "voice": "The same loop walks up. Start from number thirteen, and turn the join around: join each row to its inviter.",
              "mark": ["n13"], "line": [1, 3], "move": [[BT, "back", 0, "back"]]},
             {"say": "The walk returned 13, 8, 4 and then Ben, whose inviter is NULL.",
              "voice": "The walk returned thirteen, eight, four and then Ben, whose inviter is null.",
              "mark": ["ben"], "move": [[YB, "back", 0, "back"]], "notes": [["right", "13, 8, 4, then Ben", "mint"]]},
             {"say": "A comparison with NULL is never true. So the next round was empty, and the walk stopped.",
              "voice": "A comparison with null is never true. So the next round was empty, and the walk stopped.",
              "mark": ["list"]},
             {"say": "A walk up finds at most one row in each round. But what if a chain comes back to its start?",
              "mark": ["asha"]},
         ]},
        # ================= part 4: cycles
        {"part": 3, "title": "Farid names Asha, and the calls never stop",
         "chips": ["One `UPDATE` makes a loop", "1, 3, 6, 1, 3, 6", "Canceled after 3 s"],
         "show": ALL, "set": {"list": LIST("1, 3, 6", "1, 3, 6", "")}, "links": links(YA, AF),
         "code": {"title": "psql, database course", "lines": cut("box3 run_t5",
             "UPDATE customers SET referred_by = 6 ...",
             "  WHERE customer_id = 1;",
             "SET LOCAL statement_timeout = '3s';",
             "...SELECT count(*) FROM downline;",
             "ERROR:  canceling statement due to ...")},
         "beats": [
             {"say": "The table refuses a customer who invited themselves. It cannot see a longer loop.",
              "mark": ["asha"]},
             {"say": "One edit records Asha as invited by Farid, two levels below her.",
              "mark": ["farid"], "line": [0, 1], "notes": [["top", "Asha, invited by Farid", "danger"]]},
             {"say": "Now the calls go Asha, 3, Farid, Asha, 3, Farid. The list is never empty.",
              "voice": "Now the calls go Asha, three, Farid, Asha, three, Farid. The list is never empty.",
              "mark": ["asha", "farid"], "move": [[AF, "kill", 0], [AF, "kill", 700, "back"], [AF, "kill", 1400], [AF, "kill", 2100, "back"]],
              "notes": [["left", "1-3-6-1-3-6", "danger"]]},
             {"say": "A person notices the repeat. PostgreSQL does not.",
              "voice": "A person notices the repeat. Postgres does not.",
              "mark": ["asha"]},
             {"say": "In the code, the hourglass is the statement timeout. After 3 seconds, it cancels the walk.",
              "voice": "In the code, the hourglass is the statement timeout. After three seconds, it cancels the walk.",
              "mark": ["glass"], "line": [2, 3, 4], "notes": [["right", "canceled after 3 s", "danger"]]},
         ]},
        {"part": 3, "title": "UNION looks like a fix, and fails",
         "chips": ["`UNION` in place of `UNION ALL`", "The id alone: 5 rows", "With a depth: 35 rows"],
         "show": ALL, "set": {"list": LIST("1, 3, 6", "1, 3, 6", "")}, "links": links(YA, AF),
         "code": {"title": "psql, database course", "lines": cut("box3 run_t5",
             "  UNION",
             "    SELECT c.customer_id FROM ...",
             " customer_id",
             "(5 rows)",
             "...WHERE d.depth < 20",
             " rows_with_depth",
             "              35")},
         "beats": [
             {"say": "A first fix looks easy: `UNION` in place of `UNION ALL`. `UNION` drops a new row that equals a row of the result.",
              "voice": "A first fix looks easy: union in place of union all. Union drops a new row that equals a row of the result.",
              "mark": ["list"], "line": [0, 1]},
             {"say": "With the id alone in each row, the walk returned 5 people and stopped.",
              "voice": "With the id alone in each row, the walk returned five people and stopped.",
              "mark": ["list"], "line": [2, 3]},
             {"say": "Now add the depth column. Asha at depth 3 is a new row, because her depth is new.",
              "voice": "Now add the depth column. Asha at depth three is a new row, because her depth is new.",
              "mark": ["asha"], "line": [4]},
             {"say": "Make a guess: with a cap of 20 levels, how many rows come back?",
              "voice": "Make a guess: with a cap of twenty levels, how many rows come back?",
              "mark": ["list"]},
             {"say": "It gave 35 rows. Each lap of the loop made new rows, and with no cap it does not stop.",
              "voice": "It gave thirty-five rows. Each lap of the loop made new rows, and with no cap it does not stop.",
              "mark": ["list"], "line": [5, 6], "notes": [["left", "UNION with depth: 35 rows", "danger"]]},
         ]},
        {"part": 3, "title": "Each call checks its own chain and stops",
         "chips": ["`CYCLE customer_id SET is_cycle`", "6 rows, Asha marked", "Or a path check"],
         "show": ALL, "set": {"list": LIST("1, 3, 6", "1 (cycle)", "")}, "links": links(YA, AF),
         "code": {"title": "psql, database course", "lines": cut("box3 run_t5",
             ") CYCLE customer_id SET is_cycle USING path",
             " customer_id | depth | is_cycle | ...",
             "           1 |     0 | f        | ...",
             "           6 |     2 | f        | ...",
             "          10 |     2 | f        | ...",
             "           1 |     3 | t        | ...",
             "(6 rows)")},
         "beats": [
             {"say": "The turn: each call already carries its chain. So each person can check the chain before the next call.",
              "mark": ["farid"]},
             {"say": "Farid sees that Asha is already on his chain, so he does not call her again.",
              "mark": ["farid"], "move": [[AF, "back", 0, "back"]], "notes": [["left", "Asha: already on the chain", "mint"]]},
             {"say": "In the code, a path check in the recursive term does this. The next id must not be in the path.",
              "mark": ["list"]},
             {"say": "Or write the clause `CYCLE customer_id SET is_cycle USING path` after the last bracket.",
              "voice": "Or write the cycle clause after the last bracket: cycle customer id, set is cycle, using path.",
              "mark": ["list"], "line": [0]},
             {"say": "The walk gave 6 rows. The last one was Asha again at depth 3, marked as a cycle, and the walk did not follow it.",
              "voice": "The walk gave six rows. The last one was Asha again at depth three, marked as a cycle, and the walk did not follow it.",
              "mark": ["asha"], "line": [1, 5, 6], "notes": [["right", "CYCLE: 6 rows, Asha marked", "mint"]]},
         ]},
        {"part": 3, "title": "Money loops too, so group after the walk",
         "chips": ["`GROUP BY account_id`, `min(hops)`", "8 rows for 5 accounts", "Paths forget other paths"],
         "show": PEOPLE, "set": {"list": LIST("from 106", "304 307", "104 113 302")}, "links": links(YA, AF),
         "code": {"title": "money_reach.sql, and its output", "lines": cut("money run_money",
             ") CYCLE account_id SET is_cycle USING path",
             "SELECT account_id, min(hops) AS hops ...",
             "WHERE NOT is_cycle ...",
             "GROUP BY account_id",
             "        104 |    2",
             "        302 |    3",
             "        304 |    1",
             "(5 rows)")},
         "beats": [
             {"say": "A tree is one kind of graph: nodes joined by edges. Money makes a graph, and its edges can make a cycle.",
              "mark": ["list"]},
             {"say": "The account of Farid, 106, paid the shop account 304. Then 304 refunded 106.",
              "voice": "The account of Farid, one hundred six, paid the shop account three hundred four. Then three hundred four refunded one hundred six.",
              "mark": ["farid"], "notes": [["left", "106 pays 304, 304 refunds", "plain"]]},
             {"say": "The path methods stop a loop along one path. They do not remember a node that another path found.",
              "mark": ["list"], "line": [0]},
             {"say": "So the walk from 106 gave 8 rows for 5 accounts. Some accounts have more than one route.",
              "voice": "So the walk from one hundred six gave eight rows for five accounts. Some accounts have more than one route.",
              "mark": ["list"], "notes": [["top", "8 rows, 5 accounts", "danger"]]},
             {"say": "Group after the loop, and keep the fewest hops for each account. The lab answer gives 5 rows.",
              "voice": "Group after the loop, and keep the fewest hops for each account. The lab answer gives five rows.",
              "mark": ["list"], "line": [1, 2, 3, 4, 5, 6, 7], "notes": [["right", "min(hops): 5 rows", "mint"]]},
         ]},
        # ================= part 5: SQL/PGQ
        {"part": 4, "title": "Standard SQL draws the walk as a pattern",
         "chips": ["`GRAPH_TABLE (... MATCH ...)`", "SQL:2023, part 16", "Not run: no database here"],
         "show": ALL, "set": {"list": LIST("1, 3, 6", "5, 10", "")}, "links": links(),
         "code": {"title": "SQL/PGQ, not run", "lines": cut("text",
             "SELECT * FROM GRAPH_TABLE (money",
             "  MATCH p = ANY SHORTEST ...",
             "    (a:accounts)-[t:transfers]->{1,6}...",
             "  WHERE a.account_id = 106",
             "  COLUMNS (b.account_id AS account_id, ...",
             ");")},
         "beats": [
             {"say": "The SQL standard of twenty twenty-three added a part for property graph queries. Its short name is S Q L P G Q.",
              "mark": ["pattern"], "notes": [["top", "SQL/PGQ: a graph pattern", "plain"]]},
             {"say": "`CREATE PROPERTY GRAPH` says which tables hold the nodes and the edges. It copies no data, as a view copies none.",
              "voice": "Create property graph says which tables hold the nodes and the edges. It copies no data, as a view copies none.",
              "mark": ["pattern"]},
             {"say": "`GRAPH_TABLE` matches a pattern of brackets and arrows. It reads as an account, an arrow that is a transfer, and an account.",
              "voice": "Graph table matches a pattern of brackets and arrows. It reads as an account, an arrow that is a transfer, and an account.",
              "mark": ["pattern"], "line": [0, 1, 2]},
             {"say": "The arrow can repeat one to six times. `ANY SHORTEST` keeps one shortest path to each account.",
              "voice": "The arrow can repeat one to six times. Any shortest keeps one shortest path to each account.",
              "mark": ["pattern"], "line": [1, 2]},
             {"say": "That does the work of the cycle clause and of the fewest hops. But who runs it?",
              "mark": ["pattern"], "line": [3, 4]},
         ]},
        {"part": 4, "title": "PostgreSQL 18 refuses the pattern",
         "chips": ["`GRAPH_TABLE` on PostgreSQL 18.7", "A syntax error at `MATCH`", "Write the five parts"],
         "show": ALL, "set": {"list": LIST("1, 3, 6", "5, 10", "")}, "links": links(),
         "code": {"title": "psql, database course", "lines": cut("box4",
             "SELECT * FROM GRAPH_TABLE (money MATCH ...",
             "ERROR:  syntax error at or near \"MATCH\"")},
         "beats": [
             {"say": "The Oracle docs say that Oracle Database twenty-three A I can create and query property graphs.",
              "mark": ["pattern"], "notes": [["right", "Oracle 23ai: runs it", "plain"]]},
             {"say": "PostgreSQL 18.7 on the test Mac rejected the query: a syntax error at the word match.",
              "voice": "Postgres eighteen point seven on the test Mac rejected the query: a syntax error at the word match.",
              "mark": ["pattern"], "line": [0, 1], "notes": [["left", "PostgreSQL 18.7: syntax error", "danger"]]},
             {"say": "The release notes of PostgreSQL 19 do not list it either.",
              "voice": "The release notes of Postgres nineteen do not list it either.",
              "mark": ["pattern"]},
             {"say": "So on PostgreSQL, you write the walk in five parts. They are an anchor, a recursive term, a cycle check, a filter and a group by.",
              "voice": "So on Postgres, you write the walk in five parts. They are an anchor, a recursive term, a cycle check, a filter and a group by.",
              "mark": ["list"]},
             {"say": "One cost stays: a recursive query computes the tree again in each query.",
              "mark": ["you"], "notes": [["top", "computed again each time", "plain"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, psql and Gradle", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text run_TEST-sfz.model.l07.RecursiveCteTest",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql -U sfz ...",
             "./gradlew :sql:test --tests 'sfz.model.l07.*'",
             "On the test Mac, all 6 tests failed.",
             "labs/sql/src/main/resources/sfz/model/l07/referral_tree.sql",
             "labs/sql/src/main/resources/sfz/model/l07/money_reach.sql",
             "...sfz/model/l07/daily_volume_march.sql",
             "./gradlew :sql:test --tests 'sfz.model.l07.*'",
             "money_reach finds every account money from 106 can reach...",
             "tests=\"6\" skipped=\"0\" failures=\"0\"")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL 18 with Docker, and open psql.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres eighteen with Docker, and open P S Q L.",
              "line": [0, 1, 2]},
             {"say": "Run the boxes by hand, and predict each count before you run it.",
              "line": [2]},
             {"say": "Then run the lab tests with Gradle. On the test Mac, all 6 tests failed at first.",
              "voice": "Then run the lab tests with Gradle. On the test Mac, all six tests failed at first.",
              "line": [3, 4]},
             {"say": "Write the forest walk, stop the money walk on its own, and make the thirty-one days of March first.",
              "line": [5, 6, 7]},
             {"say": "With the reference answer, all 6 tests passed.",
              "voice": "With the reference answer, all six tests passed.",
              "line": [8, 9, 10]},
         ]},
        {"part": 4, "title": "Back at the phone tree, Asha comes once",
         "chips": ["`WITH RECURSIVE` with a guard", "The new friend is on the list", "Data that people edit"],
         "show": PEOPLE, "set": {"list": LIST("1 2 7 9 11", "13: friend", "")}, "links": links(YA, YB, AF, BT),
         "code": {"title": "referral_tree.sql", "lines": cut("tree",
             "WITH RECURSIVE tree AS (",
             "  SELECT customer_id, ... AS root_id, ...",
             "  FROM customers",
             "  WHERE referred_by IS NULL",
             "UNION ALL",
             "  SELECT c.customer_id, t.root_id, ...",
             "  JOIN tree t ON c.referred_by = ...",
             "ORDER BY path; ...")},
         "beats": [
             {"say": "Back at the phone tree. You call round after round, until a round names nobody.",
              "mark": ["you"], "line": [0, 4],
              "move": [[YA, "ping", 0], [YB, "ping", 0], [AF, "ping", 700], [BT, "ping", 700]]},
             {"say": "The friend of number 13 is now on the list, and Asha comes once.",
              "voice": "The friend of number thirteen is now on the list, and Asha comes once.",
              "mark": ["n13"], "notes": [["top", "the full chain, once", "mint"]]},
             {"say": "In your code, look for a loop in Kotlin that sends one query for each level. One recursive query does the same work in the database.",
              "mark": ["list"], "line": [5, 6, 7]},
             {"say": "Then look for each walk over data that people edit: a manager column, a parent column, a reply column.",
              "mark": ["list"]},
             {"say": "Give each of those walks a cycle clause and a statement timeout. Where can your data loop back?",
              "mark": ["glass"], "add": ["glass"], "notes": [["top", "where can data loop back?", "sand"]]},
         ]},
    ],
}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"bring", "working", "using", "morning", "nothing", "thing", "string", "something", "during"}
    for s, stp in enumerate(STORY["steps"]):
        if len(stp["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(stp['title'].split())} words")
        for b, bt in enumerate(stp["beats"]):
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
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a long note: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/model-07.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
