#!/usr/bin/env python3
"""The story video of sql-03, "Joins, including semi and anti joins": writes content/story/sql-03.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/sql03_stage.py): the same cloakroom, the same clerk,
the same guests and coats, and it plays alone.

The plan:
- The place: the cloakroom at the party of your card company. The finance team wants lists of who left which coat. Guests are the left rows, coats with their tickets are the right rows.
- The people: Ben, the cloakroom clerk, who makes the lists (the database), and Kofi, a guest who brought no coat (customer 11, with no account). The finance team asks the questions and has no name.
- The stake: forget the match rule, and each coat pairs with each guest: 296 lines, wrong and large. Later a list drops four guests with no error, and a third list drops Kofi.
- Steps 1 to 4 (part 1): the cloakroom and the stake; the meaning of a join is a nested loop: a cross join of 296 lines, an inner join of 37; Volt Electronics is on the list two times, because a join copies a right row for each match; joins chain along the keys, and payment 17 stays one row.
- Steps 5 to 7 (part 2): four merchants left no coat in June, and a LEFT JOIN keeps them with a blank coat (8 rows); the June rule in WHERE drops them (4 rows), because WHERE runs after the join and a blank coat gives unknown; a self join pairs a customer with the customer who invited them.
- Steps 8 to 10 (part 3): who brought a coat: 14 lines for 11 customers, and EXISTS names each guest one time (a semi join); who brought no coat: NOT EXISTS and LEFT JOIN with IS NULL return Kofi (an anti join); the smudged ticket: NOT IN returns 0 rows, because 9 of 23 accounts have no customer.
- Steps 11 to 14 (part 4): the big party: the plain loop takes 16.5 to 17.3 s and rejects 625,447,966 pairs; an index with Memoize takes 168.9 to 173.3 ms; a sequence diagram of the hash join: build the rails from 2,500 merchants (130 kB), then each payment probes one rail, 110.4 to 111.1 ms; EXPLAIN shows a Hash Anti Join for NOT EXISTS and no join for NOT IN.
- Steps 15 and 16: how to do it on your computer (the lab, 6 tests); the return.
- The first fix that fails: a check at the end (the June rule in WHERE) drops the four guests with no coat; DISTINCT hides the copies of a guest; NOT IN drops Kofi because of one smudged ticket.
- The turn: put the match rule in ON, and ask "does a match exist?" with EXISTS and NOT EXISTS: each guest one time, and Kofi comes back.
- The real thing: the psql boxes (CROSS JOIN and JOIN counts, the chain of payment 17, the two LEFT JOINs, the self join, the three anti joins, the plans) and the three lab queries, in code panels and one sequence diagram.
- The cost or the limit: a join copies the left row for each match; a missing ON is a cross join; a hash join needs an = and must fit in work_mem (4 MB), else it goes to disk in batches; NOT IN cannot become an anti join.
- The return: at the next party the lists are right and fast. In your code, look for a NOT IN over a column that can be NULL, and a filter on the right table of a LEFT JOIN in WHERE.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql03_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
LESSON = json.loads((ROOT / "content/lessons/sql-03.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _lab(where, name):
    return (LAB / f"{where}/resources/sfz/sql/l03/{name}.sql").read_text()


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "never": _lab("main", "never_referred_anyone"), "never_ok": _lab("solution", "never_referred_anyone"),
    "failed": _lab("main", "merchant_failed_payments"), "failed_ok": _lab("solution", "merchant_failed_payments"),
    "refunds_ok": _lab("solution", "merchants_with_refunds"),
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


BG, BC, BK, BW = "bg", "bc", "bk", "bw"
BASE = ["list", "ben", "guests", "coats", "kofi", "watch"]
COATS = ["navy", "red", "camel", "green"]
START = {"watch": {"value": 0}, "list": {"lines": ["free", "free", "free", "free"]}, "coats": {"coats": COATS}}
NO_KW = {BK: "hide", BW: "hide"}

things = json.loads(json.dumps(STAGE["things"]))

SEQ_HASH = seq(["Ben", "Merchants", "Rails", "Payments"], [
    {"from": "Ben", "to": "Merchants", "label": "read 2,500 rows"},
    {"from": "Merchants", "to": "Rails", "label": "build: hang by id", "kind": "async"},
    {"from": "Ben", "to": "Payments", "label": "read each payment"},
    {"from": "Payments", "to": "Rails", "label": "probe: one rail", "kind": "async"},
    {"from": "Rails", "to": "Ben", "label": "the matched pair", "kind": "reply"},
], label="A hash join: first build the hash table from the small side, then probe it once for each row of the big side")

STORY = {
    "slug": "sql-03", "lesson": "sql-03", "section": 0,
    "title": "Guests, coats and a smudged ticket: joins",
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
        # ================= part 1: a join pairs rows that match
        {"part": 0, "title": "Ben pairs each coat with its owner",
         "chips": ["8 merchants, 37 payments", "One line for each pair", "A list of the wrong size"],
         "show": BASE, "set": START, "links": NO_KW,
         "beats": [
             {"say": "Tonight is the party of your card company, and Ben runs the cloakroom. The finance team wants a list of who left which coat.",
              "mark": ["ben"], "notes": [["top", "a list of pairs", "plain"]]},
             {"say": "In this cloakroom, the guests are the 8 merchants, and the coats are the 37 payments.",
              "voice": "In this cloakroom, the guests are the eight merchants, and the coats are the thirty-seven payments.",
              "mark": ["guests", "coats"], "notes": [["left", "8 merchants", "sand"], ["right", "37 payments", "sand"]]},
             {"say": "Each coat has a ticket with the number of its owner. In the code, the ticket is the column `merchant_id` of a payment.",
              "voice": "Each coat has a ticket with the number of its owner. In the code, the ticket is the column merchant I D of a payment.",
              "mark": ["coats"], "notes": [["right", "ticket: merchant_id", "sand"]]},
             {"say": "The names live in another table, so Ben follows the ticket back to the guest. Make a guess: how many lines does the list need?",
              "mark": ["list"]},
         ]},
        {"part": 0, "title": "For each guest, Ben checks each coat",
         "chips": ["`CROSS JOIN`, then `JOIN ... ON`", "296 lines, then 37", "Forget ON, and the list explodes"],
         "show": BASE, "set": START, "links": NO_KW,
         "code": {"title": "the meaning of a join", "lines": cut("text box1",
             "for (p in payments)",
             "  for (m in merchants)",
             "    if (p.merchantId == m.merchantId)",
             "      emit(p, m)",
             "SELECT count(*) FROM payments",
             "  CROSS JOIN merchants;",
             "SELECT count(*) FROM payments p",
             "  JOIN merchants m ON ...")},
         "beats": [
             {"say": "For each guest, Ben looks at each coat, and he writes down each pair that matches.",
              "mark": ["guests", "coats"], "line": [0, 1, 2, 3], "move": [[BG, "back", 0, "back"], [BC, "back", 700, "back"]]},
             {"say": "In the code, that is a nested loop: a loop over the payments, a loop over the merchants, and one test.",
              "mark": ["ben"], "line": [0, 1, 2, 3], "notes": [["top", "a join: a nested loop", "sand"]]},
             {"say": "Take the test away, and each coat pairs with each guest: 37 times 8 is 296 lines. That is a cross join.",
              "voice": "Take the test away, and each coat pairs with each guest: thirty-seven times eight is two hundred ninety-six lines. That is a cross join.",
              "mark": ["list"], "line": [4, 5], "set": {"list": {"lines": ["clash", "clash", "clash", "clash"]}},
              "notes": [["top", "CROSS JOIN: 296 rows", "danger"]]},
             {"say": "Put the test back as `ON`, and you get an inner join. It gave 37 lines.",
              "voice": "Put the test back as an on clause, and you get an inner join. It gave thirty-seven lines.",
              "mark": ["list"], "line": [6, 7], "set": {"list": {"lines": ["line", "line", "line", "line"]}},
              "notes": [["top", "JOIN ... ON: 37 rows", "mint"]]},
             {"say": "The database can run the join another way. But the result must be the result of this loop.",
              "mark": ["ben"], "line": [2, 3]},
         ]},
        {"part": 0, "title": "A guest with two coats appears twice",
         "chips": ["`WHERE p.card_id = 8`", "Volt Electronics two times", "A join copies the left row"],
         "show": BASE, "set": START, "links": NO_KW,
         "beats": [
             {"say": "Why exactly 37? Each payment has one merchant, because the ticket is not null and a foreign key.",
              "voice": "Why exactly thirty-seven? Each payment has one merchant, because the ticket is not null and a foreign key.",
              "mark": ["coats"]},
             {"say": "Turn it around. A merchant appears one time for each of its payments.",
              "mark": ["guests"]},
             {"say": "For card 8, the join gave 4 lines. Volt Electronics came back two times, next to payments 17 and 18.",
              "voice": "For card eight, the join gave four lines. Volt Electronics came back two times, next to payments seventeen and eighteen.",
              "mark": ["list"], "set": {"list": {"lines": ["line", ["new", True], ["new", True], "line"]},
                                        "coats": {"coats": ["navy", ["red", "mark"], ["camel", "mark"], "green"]}},
              "notes": [["top", "Volt: two lines", "plain"]]},
             {"say": "A join copies a guest for each coat that matches. That is how a flat export file comes to repeat each detail.",
              "mark": ["list"], "notes": [["top", "one copy per match", "sand"]]},
         ]},
        {"part": 0, "title": "Joins chain along the keys, one row each",
         "chips": ["Four `JOIN ... ON` steps", "Payment 17 stays one row", "A missing ON is a cross join"],
         "show": BASE, "set": START, "links": NO_KW,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "FROM payments p",
             "JOIN cards c ON c.card_id = p.card_id",
             "JOIN accounts a",
             "  ON a.account_id = c.account_id",
             "JOIN customers cu",
             "  ON cu.customer_id = a.customer_id",
             "JOIN merchants m ON ...",
             " 17 | Farid Haddad | Volt Electronics...")},
         "beats": [
             {"say": "Joins chain. From the payment, Ben follows the card, then the account, then the customer.",
              "mark": ["coats"], "line": [0, 1, 2, 3, 4, 5], "move": [[BC, "back", 0, "back"]]},
             {"say": "Each step follows a foreign key to the primary key that it points to. So each step finds one row.",
              "mark": ["ben"], "line": [1, 2, 3]},
             {"say": "Payment 17 stays one line: Farid Haddad, Volt Electronics, 189.99.",
              "voice": "Payment seventeen stays one line: Farid Haddad, Volt Electronics, one hundred eighty-nine point nine nine.",
              "mark": ["list"], "line": [7], "set": {"list": {"lines": ["new", "free", "free", "free"]}},
              "notes": [["top", "payment 17: one row", "mint"]]},
             {"say": "Leave out one `ON`, and that step turns into a cross join. The result is wrong and large.",
              "voice": "Leave out one on clause, and that step turns into a cross join. The result is wrong and large.",
              "mark": ["list"], "set": {"list": {"lines": ["clash", "clash", "clash", "clash"]}}, "notes": [["top", "no ON: a cross join", "danger"]]},
             {"say": "Then finance asks for each merchant, also the merchants with no coat.",
              "mark": ["guests"], "set": {"list": {"lines": ["free", "free", "free", "free"]}}},
         ]},
        # ================= part 2: outer joins keep the rows that found no partner
        {"part": 1, "title": "A LEFT JOIN keeps the guests with no coat",
         "chips": ["`LEFT JOIN ... ON ... AND June`", "8 rows, 4 with a blank coat", "An inner join drops them"],
         "show": BASE, "set": START, "links": NO_KW,
         "code": {"title": "psql, database course", "lines": cut("box2",
             "SELECT m.merchant_id, m.name, p.payment_id",
             "FROM merchants m",
             "LEFT JOIN payments p",
             "  ON p.merchant_id = m.merchant_id",
             "  AND p.created_at >= '2026-06-01'",
             "  AND p.created_at < '2026-07-01'")},
         "beats": [
             {"say": "Finance wants each merchant with its June payments. Four merchants left no coat in June.",
              "mark": ["guests"], "move": [[BG, "back", 0, "back"]], "notes": [["left", "four with no coat", "plain"]]},
             {"say": "An inner join answers for four merchants. It leaves out the other four, because their inner loop found no match.",
              "mark": ["list"], "set": {"list": {"lines": ["line", "line", "free", "free"]}}},
             {"say": "So Ben changes one rule of the loop. When he finds no coat, he writes the guest one time, with a blank coat.",
              "mark": ["ben"], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}}, "move": [[BG, "write", 0]]},
             {"say": "In the code, that is a left outer join, `LEFT JOIN`. The blank coat is NULL in each column of the right table.",
              "voice": "In the code, that is a left outer join, left join. The blank coat is null in each column of the right table.",
              "mark": ["list"], "line": [2, 3], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}},
              "notes": [["top", "blank coat: NULL", "sand"]]},
             {"say": "With the June rule in `ON`, it gave 8 rows. Merchants 4, 6, 7 and 8 had NULL as their payment.",
              "voice": "With the June rule in the on clause, it gave eight rows. Merchants four, six, seven and eight had null as their payment.",
              "mark": ["list"], "line": [4, 5], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}},
              "notes": [["top", "June in ON: 8 rows", "mint"]]},
         ]},
        {"part": 1, "title": "The June rule in WHERE drops the four guests",
         "chips": ["June in `WHERE`", "4 rows, with no error", "WHERE turns it back into an inner join"],
         "show": BASE, "set": dict(START, list={"lines": ["line", "line", "gap", "gap"]}), "links": NO_KW,
         "code": {"title": "merchant_failed_payments.sql", "lines": cut("failed failed_ok",
             "LEFT JOIN payments p ON p.merchant_id = ...",
             "WHERE p.status = 'failed'",
             "LEFT JOIN payments p",
             "  ON p.merchant_id = m.merchant_id",
             "  AND p.status = 'failed'")},
         "beats": [
             {"say": "Now Ben moves the June rule from the match to a check at the end. Make a guess: how many lines?",
              "mark": ["ben"]},
             {"say": "The list drops to 4 lines. The four guests with no coat vanish, with no error.",
              "voice": "The list drops to four lines. The four guests with no coat vanish, with no error.",
              "mark": ["list"], "set": {"list": {"lines": ["line", "line", "torn", "torn"]}}, "notes": [["top", "June in WHERE: 4 rows", "danger"]]},
             {"say": "The logical order explains it. The joins run first, in `FROM`, and `WHERE` runs on the finished rows.",
              "voice": "The logical order explains it. The joins run first, in the from clause, and the where clause runs on the finished rows.",
              "mark": ["ben"], "set": {"list": {"lines": ["line", "line", "torn", "torn"]}}, "notes": [["top", "FROM first, WHERE later", "sand"]]},
             {"say": "For a blank coat, the June test is unknown, and `WHERE` keeps only true. The lab has the same trap, with failed payments.",
              "voice": "For a blank coat, the June test is unknown, and the where clause keeps only true. The lab has the same trap, with failed payments.",
              "mark": ["list"], "line": [0, 1], "set": {"list": {"lines": ["line", "line", "torn", "torn"]}}},
             {"say": "So a rule on the right table goes in `ON`. A rule on the left table, such as the country of the merchant, goes in `WHERE`.",
              "voice": "So a rule on the right table goes in the on clause. A rule on the left table, such as the country of the merchant, goes in the where clause.",
              "mark": ["list"], "line": [2, 3, 4], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}},
              "notes": [["top", "right-table rule: ON", "mint"]]},
             {"say": "A right join keeps the guests of the right table with no partner, and a full join keeps them from both sides.",
              "mark": ["coats"], "set": {"list": {"lines": ["line", "line", "gap", "gap"]}}},
         ]},
        {"part": 1, "title": "A self join pairs a guest with the inviter",
         "chips": ["`customers c JOIN customers r`", "4 invitations crossed a border", "No inviter, no line"],
         "show": BASE, "set": START, "links": NO_KW,
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "FROM customers c",
             "JOIN customers r",
             "  ON r.customer_id = c.referred_by",
             "WHERE c.country_code <> r.country_code",
             "  3 | FR |  1 | IN",
             "  5 | DE |  1 | IN",
             "  6 | GB |  3 | FR",
             " 12 | DE |  7 | SG")},
         "beats": [
             {"say": "A join can also use one table two times. Each customer can name the customer who invited them.",
              "mark": ["guests"], "line": [0, 1, 2]},
             {"say": "So Ben pairs each guest with another guest of the same list: the one who invited them. That is a self join.",
              "mark": ["guests"], "move": [[BG, "back", 0, "back"], [BG, "back", 700, "back"]], "notes": [["left", "a self join", "sand"]]},
             {"say": "On the test Mac, 4 of those invitations crossed a border.",
              "voice": "On the test Mac, four of those invitations crossed a border.",
              "mark": ["list"], "line": [3, 4, 5, 6, 7], "set": {"list": {"lines": ["line", "line", "line", "line"]}},
              "notes": [["top", "4 crossed a border", "plain"]]},
             {"say": "The customers with no inviter did not appear, because a match with NULL never comes true. Then finance asks a yes or no question.",
              "voice": "The customers with no inviter did not appear, because a match with null never comes true. Then finance asks a yes or no question.",
              "mark": ["kofi"], "add": ["kofi"]},
         ]},
        # ================= part 3: EXISTS and NOT EXISTS
        {"part": 2, "title": "EXISTS names each guest one time",
         "chips": ["`WHERE EXISTS (SELECT 1 ...)`", "14 lines, then 11 customers", "DISTINCT hides the copies"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "a semi join", "lines": cut("text",
             "SELECT cu.customer_id, cu.full_name",
             "FROM customers cu",
             "WHERE EXISTS (SELECT 1 FROM accounts a",
             "  JOIN cards c ON ...",
             "WHERE a.customer_id = cu.customer_id);")},
         "beats": [
             {"say": "Now the guests are the customers, and the coats are their cards. Kofi, customer 11, has no account at all.",
              "voice": "Now the guests are the customers, and the coats are their cards. Kofi, customer eleven, has no account at all.",
              "mark": ["kofi"], "notes": [["left", "Kofi: customer 11", "sand"]]},
             {"say": "Finance asks: which customers have a card? The inner join gave 14 lines for 11 customers.",
              "voice": "Finance asks: which customers have a card? The inner join gave fourteen lines for eleven customers.",
              "mark": ["list"], "set": {"list": {"lines": ["line", "new", "new", "line"]}}, "notes": [["top", "14 lines, 11 people", "danger"]]},
             {"say": "Customers 2, 4 and 9 have two cards each. `DISTINCT` hides the copies, but the question was about customers, not cards.",
              "voice": "Customers two, four and nine have two cards each. Distinct hides the copies, but the question was about customers, not cards.",
              "mark": ["coats"]},
             {"say": "So Ben stops at the first coat that matches, and writes the guest one time. That is a semi join.",
              "mark": ["ben"], "move": [[BC, "back", 0, "back"]], "set": {"list": {"lines": ["line", "line", "line", "free"]}},
              "notes": [["top", "a semi join", "sand"]]},
             {"say": "SQL writes it as `EXISTS`, and the subquery names `cu` of the outer query: a correlated subquery. It gave 11 rows.",
              "voice": "S Q L writes it as exists, and the subquery names C U of the outer query: a correlated subquery. It gave eleven rows.",
              "mark": ["list"], "line": [2, 3, 4], "set": {"list": {"lines": ["line", "line", "line", "free"]}},
              "notes": [["top", "EXISTS: 11 rows", "mint"]]},
         ]},
        {"part": 2, "title": "NOT EXISTS asks who brought no coat",
         "chips": ["`NOT EXISTS`, or `LEFT JOIN ... IS NULL`", "Both return Kofi", "Test a column never NULL"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "psql, database course", "lines": cut("box3",
             "SELECT cu.customer_id, cu.full_name",
             "FROM customers cu",
             "WHERE NOT EXISTS (SELECT 1 FROM accounts a",
             "  WHERE a.customer_id = cu.customer_id);",
             "LEFT JOIN accounts a",
             "  ON a.customer_id = cu.customer_id",
             "WHERE a.account_id IS NULL;")},
         "beats": [
             {"say": "Now the coats are the accounts, and the question is the opposite: which customer has no account? Ben writes a guest only when no coat matches.",
              "mark": ["ben"], "move": [[BK, "back", 0, "back"]]},
             {"say": "In the code, that is an anti join. `NOT EXISTS` returned Kofi Mensah, customer 11.",
              "voice": "In the code, that is an anti join. Not exists returned Kofi Mensah, customer eleven.",
              "mark": ["kofi"], "line": [2, 3], "notes": [["top", "NOT EXISTS: Kofi", "mint"]]},
             {"say": "A `LEFT JOIN` that keeps only the blank coats also returned Kofi.",
              "voice": "A left join that keeps only the blank coats also returned Kofi.",
              "mark": ["kofi"], "line": [4, 5, 6], "notes": [["top", "LEFT JOIN, IS NULL: Kofi", "mint"]]},
             {"say": "For that test, use a column that is never NULL in a real row, such as the primary key.",
              "voice": "For that test, use a column that is never null in a real row, such as the primary key.",
              "mark": ["list"], "line": [6]},
             {"say": "There is a third way to write it. It looks shorter, and it fails.",
              "mark": ["coats"]},
         ]},
        {"part": 2, "title": "A smudged ticket makes NOT IN drop Kofi",
         "chips": ["`NOT IN (SELECT customer_id ...)`", "0 rows", "One NULL empties the result"],
         "callout": ["warn", "Rule", "Ask for no match with `NOT EXISTS`, not with `NOT IN` over a column that can be NULL."],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "psql, on the test Mac", "lines": cut("box3",
             "SELECT customer_id, full_name",
             "FROM customers",
             "WHERE customer_id NOT IN",
             "  (SELECT customer_id FROM accounts);",
             "SELECT count(*) AS accounts,",
             "  count(customer_id) AS with_customer",
             "  FROM accounts;")},
         "beats": [
             {"say": "Ben asks: is customer 11 not in the list of owners on the tickets? Make a guess: what comes back?",
              "voice": "Ben asks: is customer eleven not in the list of owners on the tickets? Make a guess: what comes back?",
              "mark": ["kofi"], "line": [0, 1, 2, 3]},
             {"say": "`NOT IN` returned 0 rows. Kofi is gone.",
              "voice": "Not in returned zero rows. Kofi is gone.",
              "mark": ["kofi"], "dim": ["kofi"], "notes": [["top", "NOT IN: 0 rows", "danger"]]},
             {"say": "The accounts have 23 rows, and only 14 have a customer. The other 9 belong to merchants and to the company.",
              "voice": "The accounts have twenty-three rows, and only fourteen have a customer. The other nine belong to merchants and to the company.",
              "mark": ["coats"], "line": [4, 5, 6], "set": {"coats": {"coats": ["navy", ["red", "smudge"], "camel", ["green", "smudge"]]}},
              "notes": [["right", "9 smudged tickets", "danger"]]},
             {"say": "Those 9 tickets are smudged: NULL. For each one, the test eleven is not this owner gives unknown.",
              "voice": "Those nine tickets are smudged: null. For each one, the test eleven is not this owner gives unknown.",
              "mark": ["coats"], "dim": ["kofi"], "set": {"coats": {"coats": ["navy", ["red", "smudge"], "camel", ["green", "smudge"]]}},
              "notes": [["top", "11 <> NULL: unknown", "danger"]]},
             {"say": "True and unknown give unknown, so `WHERE` drops Kofi. A clerk knows that a smudged ticket is not the coat of Kofi, and `NOT IN` does not.",
              "voice": "True and unknown give unknown, so the where clause drops Kofi. A clerk knows that a smudged ticket is not the coat of Kofi, and not in does not.",
              "mark": ["kofi"], "dim": ["kofi"], "set": {"coats": {"coats": ["navy", ["red", "smudge"], "camel", ["green", "smudge"]]}}},
             {"say": "`NOT EXISTS` asks another question: is there a row where the test is true? A smudged ticket never makes it true, so Kofi stays.",
              "voice": "Not exists asks another question: is there a row where the test is true? A smudged ticket never makes it true, so Kofi stays.",
              "mark": ["kofi"], "set": {"coats": {"coats": ["navy", ["red", "smudge"], "camel", ["green", "smudge"]]}},
              "notes": [["top", "NOT EXISTS: Kofi stays", "mint"]]},
         ]},
        # ================= part 4: how PostgreSQL finds the pairs
        {"part": 3, "title": "The big party: the plain loop takes 17 s",
         "chips": ["Nested loop, nothing faster", "16.5 to 17.3 s", "625,447,966 pairs rejected"],
         "show": BASE, "set": START, "links": {BK: "hide"},
         "beats": [
             {"say": "Now the party grows. The large data set of the course has 1,000,478 payments and 2,500 merchants.",
              "voice": "Now the party grows. The large data set of the course has about one million payments and two thousand five hundred merchants.",
              "mark": ["coats"], "notes": [["right", "1,000,478 payments", "plain"], ["left", "2,500 merchants", "plain"]]},
             {"say": "Ben tries the plain loop: each coat against each guest. Make a guess: how long does it take?",
              "mark": ["watch"], "move": [[BC, "heavy", 0, "back"]]},
             {"say": "On the test Mac, with each faster method switched off, the plain loop took 16.5 to 17.3 seconds.",
              "voice": "On the test Mac, with each faster method switched off, the plain loop took sixteen point five to seventeen point three seconds.",
              "mark": ["watch"], "set": {"watch": {"value": .95}}, "notes": [["right", "16.5 to 17.3 s", "danger"]]},
             {"say": "Its join filter rejected 625,447,966 pairs. The loop says what a join means, but as a method it is slow.",
              "voice": "Its join filter rejected about six hundred twenty-five million pairs. The loop says what a join means, but as a method it is slow.",
              "mark": ["watch"], "set": {"watch": {"value": .95}}, "notes": [["top", "625,447,966 pairs rejected", "danger"]]},
             {"say": "The planner has three better methods.",
              "mark": ["ben"], "set": {"watch": {"value": .95}}},
         ]},
        {"part": 3, "title": "An index and a small cache: 170 ms",
         "chips": ["`Memoize`, `merchants_pkey`", "168.9 to 173.3 ms", "One lookup for each payment"],
         "show": BASE, "set": dict(START, watch={"value": .95}), "links": {BK: "hide"},
         "beats": [
             {"say": "The first method is a nested loop with an index. For each payment, Ben looks up the merchant in an index.",
              "mark": ["guests"], "move": [[BG, "back", 0, "back"]]},
             {"say": "That index is `merchants_pkey`, the B-tree of the primary key. A small cache, `Memoize`, sits in front of it.",
              "voice": "That index is merchants P key, the B-tree of the primary key. A small cache, memoize, sits in front of it.",
              "mark": ["guests"], "notes": [["left", "index plus Memoize", "plain"]]},
             {"say": "That took 168.9 to 173.3 milliseconds.",
              "voice": "That took one hundred sixty-eight point nine to one hundred seventy-three point three milliseconds.",
              "mark": ["watch"], "set": {"watch": {"value": .3}}, "notes": [["right", "168.9 to 173.3 ms", "mint"]]},
             {"say": "The times are from three runs each, and they change with the load of the computer. Can Ben go faster with no index?",
              "mark": ["ben"], "set": {"watch": {"value": .3}}},
         ]},
        {"part": 3, "title": "Rails by number: build first, then probe",
         "chips": ["`Hash Join`", "110.4 to 111.1 ms", "Needs `=` and room in `work_mem`"],
         "flat": {"svg": SEQ_HASH},
         "beats": [
             {"say": "The second method is a hash join. First, Ben reads the 2,500 small guest rows.",
              "voice": "The second method is a hash join. First, Ben reads the two thousand five hundred small guest rows.",
              "n": 1, "hi": ["m0"]},
             {"say": "He hangs a card for each guest on rails, sorted by a number made from the merchant id. That is the build of a hash table: 130 kB.",
              "voice": "He hangs a card for each guest on rails, sorted by a number made from the merchant I D. That is the build of a hash table: one hundred thirty kilobytes.",
              "n": 2, "hi": ["m1", "p:Rails"]},
             {"say": "Then he reads each payment. Each ticket sends him to one rail only: the probe.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "On that rail he finds the guest, and writes the pair. That took 110.4 to 111.1 milliseconds on one core.",
              "voice": "On that rail he finds the guest, and writes the pair. That took one hundred ten point four to one hundred eleven point one milliseconds on one core.",
              "n": 5, "hi": ["m4"]},
             {"say": "With 2 parallel workers, it took 49.8 to 50.7 milliseconds.",
              "voice": "With two parallel workers, it took forty-nine point eight to fifty point seven milliseconds.",
              "n": 5, "hi": ["p:Payments"]},
             {"say": "A hash join needs an equals sign in the test. Its table must fit in `work_mem`, 4 MB in the course container, or the work goes to disk in batches.",
              "voice": "A hash join needs an equals sign in the test. Its table must fit in work mem, four megabytes in the course container, or the work goes to disk in batches.",
              "n": 5, "hi": ["p:Rails"]},
             {"say": "The third method is a merge join. When both lists come sorted by the key, Ben walks them side by side.",
              "n": 5, "hi": ["m2"]},
         ]},
        {"part": 3, "title": "EXPLAIN: an anti join, and NOT IN a filter",
         "chips": ["`EXPLAIN (COSTS OFF)`", "`Hash Anti Join` for NOT EXISTS", "NOT IN cannot be an anti join"],
         "show": BASE, "set": START, "links": {BW: "hide"},
         "code": {"title": "EXPLAIN on the test Mac", "lines": cut("box4",
             " Hash Anti Join",
             "   Hash Cond: (cu.customer_id = ...",
             "   ->  Seq Scan on customers cu",
             "   ->  Hash",
             "         ->  Seq Scan on accounts a",
             "Seq Scan on customers",
             "Filter: (NOT (ANY (customer_id = ...")},
         "beats": [
             {"say": "Semi and anti joins use the same machinery. `EXPLAIN` shows the join node of each plan.",
              "voice": "Semi and anti joins use the same machinery. Explain shows the join node of each plan.",
              "mark": ["ben"]},
             {"say": "On the small course data, `NOT EXISTS` ran as a `Hash Anti Join`. The accounts went under `Hash`: the build side.",
              "voice": "On the small course data, not exists ran as a hash anti join. The accounts went under hash: the build side.",
              "mark": ["coats"], "line": [0, 1, 2, 3, 4], "set": {"coats": {"signs": ["0", "1", "2"]}},
              "notes": [["right", "Hash Anti Join", "mint"]]},
             {"say": "`NOT IN` ran as no join at all: a scan of the customers, with a filter.",
              "voice": "Not in ran as no join at all: a scan of the customers, with a filter.",
              "mark": ["kofi"], "line": [5, 6], "notes": [["left", "NOT IN: a filter", "danger"]]},
             {"say": "It cannot be an anti join, because of the NULL rule of the smudged ticket. The planner chooses from its estimates, and `EXPLAIN` shows the choice.",
              "voice": "It cannot be an anti join, because of the null rule of the smudged ticket. The planner chooses from its estimates, and explain shows the choice.",
              "mark": ["ben"], "line": [6]},
         ]},
        # ================= the lab and the return
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Docker and Gradle", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text",
             "cd labs",
             "./gradlew :sql:test --tests 'sfz.sql.l03.*'",
             "On the test Mac, all 6 failed.",
             "...sfz/sql/l03/never_referred_anyone.sql",
             "...sfz/sql/l03/merchant_failed_payments.sql",
             "...sfz/sql/l03/merchants_with_refunds.sql",
             "All 6 tests in JoinsTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of this lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of this lab with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 6 failed. Each file holds a query that runs and looks right.",
              "voice": "On the test Mac, all six failed. Each file holds a query that runs and looks right.",
              "line": [2]},
             {"say": "Write the first query as an anti join with `NOT EXISTS`. Move the condition of the second query from `WHERE` into `ON`.",
              "voice": "Write the first query as an anti join with not exists. Move the condition of the second query from the where clause into the on clause.",
              "line": [3, 4]},
             {"say": "Write the third query as a semi join with `EXISTS`, with no `DISTINCT`. Run the tests until all 6 pass.",
              "voice": "Write the third query as a semi join with exists, with no distinct. Run the tests until all six pass.",
              "line": [5, 6]},
         ]},
        {"part": 3, "title": "At the next party, the lists are right",
         "chips": ["`NOT EXISTS`, `EXISTS`, `ON`", "Each guest one time", "A `NOT IN` over NULL"],
         "show": BASE, "set": dict(START, list={"lines": ["line", "line", "line", "line"]}, watch={"value": .2}),
         "code": {"title": "never_referred_anyone.sql", "lines": cut("never never_ok",
             "WHERE customer_id NOT IN",
             "  (SELECT referred_by FROM customers)",
             "WHERE NOT EXISTS (",
             "SELECT 1",
             "FROM customers r",
             "WHERE r.referred_by = c.customer_id",
             ")")},
         "beats": [
             {"say": "At the next party, Ben hangs the guest cards on rails, and each coat sends him to one rail. The lists are right and fast.",
              "mark": ["coats"], "move": [[BG, "back", 0, "back"], [BC, "back", 700, "back"]], "notes": [["top", "right and fast", "mint"]]},
             {"say": "Each merchant is on the June list, and each customer is on the card list one time. Kofi is on the list of guests with no account.",
              "mark": ["kofi"]},
             {"say": "In your code, look for a `NOT IN` over a column that can be NULL. On the day that one row has a NULL, it returns nothing.",
              "voice": "In your code, look for a not in over a column that can be null. On the day that one row has a null, it returns nothing.",
              "mark": ["list"], "line": [0, 1], "notes": [["top", "find NOT IN over NULL", "sand"]]},
             {"say": "Write it as `NOT EXISTS`.",
              "voice": "Write it as not exists.",
              "mark": ["list"], "line": [2, 3, 4, 5, 6]},
             {"say": "Also look for a filter on the right table of a `LEFT JOIN` in `WHERE`. Move it into `ON`.",
              "voice": "Also look for a filter on the right table of a left join in the where clause. Move it into the on clause.",
              "mark": ["list"], "notes": [["top", "right-table rule: ON", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "something", "anything"}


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
    out = ROOT / "content/story/sql-03.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
