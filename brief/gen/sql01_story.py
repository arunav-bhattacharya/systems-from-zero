#!/usr/bin/env python3
"""The story video of sql-01, "The relational model, keys and NULL": writes content/story/sql-01.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/sql01_stage.py): the same records office, the same
people and the same objects, and it plays alone.

A video has at most three named people: Nina, Omar and Asha (customer 1). Kofi of the lesson is "customer eleven" here.

The plan:
- The place: the records office of your card company. A box of 13 sign-up forms (customers) and a box of 37 payment slips (payments) stand next to the counter of Nina, with an index card for the slips.
- The people: Nina, the clerk, who finds the answers (the planner and the database); Omar, who asks the questions and writes the reports (your code); Asha, customer 1, who invited two friends.
- The stake: Omar must report the customers that Asha did not invite. He expects 11 forms, he gets 6, and nobody reports an error.
- Steps 1 and 2 (part 1): a table holds facts, one fact on each slip; Omar says what, not how; Nina reads the whole box (Seq Scan, cost 1.46) or the index card (Index Scan, cost 8.16); the path is not in the code, and EXPLAIN shows it.
- Steps 3 to 5 (part 2): a table is a bag (US two times, DISTINCT in no sorted order); a rewrite of form 1 moves it to the back of the box (ctid (0,1) to (0,14)), and LIMIT 3 gives 2, 3 and 4; ties of payments 17, 18 and 19 need a unique last column.
- Steps 6 to 9 (part 3): slips 17 and 18 look the same; candidate, primary and surrogate keys and the foreign key; the first fix that fails: a new number on each slip, and the retry pays two times; a sequence diagram: the uid of the reader and its UNIQUE key stop the copy; the two errors name their constraints.
- Steps 10 to 13 (part 4): customer 11 has a sealed envelope (NULL) and why not 0 or -1; three-valued logic; the guess: WHERE referred_by <> 1 puts 6 on the yes pile, 2 on the no pile and 5 on neither; IS DISTINCT FROM gives 11; counts skip NULL, a sum over no rows is NULL, and GROUP BY puts the 5 envelopes in one group.
- Steps 14 to 16 (part 5): WHERE runs before the select list names amount; the logical order; BETWEEN takes payment 23 of April, the half-open range does not, and the time zone; WITH TIES gives 4 rows, and a CASE with no ELSE gives NULL.
- Steps 17 and 18: how to do it on your computer (the lab, 6 tests); the return.
- The first fix that fails: a new number on each slip (a surrogate key alone): the reader sends the payment again, and the card pays two times. For NULL: the plain <> test, which drops each sealed envelope.
- The turn: rules that answer only yes or no: a UNIQUE uid that the reader makes stops the copy, and IS DISTINCT FROM puts the sealed envelopes on the yes pile.
- The real thing: the psql boxes (EXPLAIN, ctid, the two constraint errors, the three-valued row, BETWEEN and WITH TIES) and the three lab queries, in code panels and one sequence diagram.
- The cost or the limit: the path is not in your code, so a slow query needs EXPLAIN; a sealed envelope breaks the picture at GROUP BY (one group of 5); a time with no zone names another instant on another server.
- The return: the next morning Omar counts 11. In your code, look for a <> on a column that can be NULL, and check it with count(*) - count(col).
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql01_stage import STAGE          # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/sql/src"
LESSON = json.loads((ROOT / "content/lessons/sql-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _lab(where, name):
    return (LAB / f"{where}/resources/sfz/sql/l01/{name}.sql").read_text()


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "asha": _lab("main", "not_referred_by_asha"), "asha_ok": _lab("solution", "not_referred_by_asha"),
    "counts": _lab("solution", "customer_counts"), "march": _lab("solution", "march_top_payments"),
    # the command of the lab: the lesson runs it "from the labs folder"
    "task": "cd labs && " + LESSON["lab"]["run"],
    "test": (LAB / "test/kotlin/sfz/sql/l01/KeysAndNullTest.kt").read_text(),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["run"] + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
}


def cut(where, *lines):
    """A panel: each line, without its indent and without a "..." at either end, is in one of the sources `where`."""
    keys = where.split()
    for l in lines:
        core = l.strip()
        core = core[3:].strip() if core.startswith("...") else core
        core = core[:-3].strip() if core.endswith("...") else core
        sq = lambda t: re.sub(r"\s+", " ", t)
        if core and not any(sq(core) in sq(SRC.get(k, "")) for k in keys):
            raise SystemExit(f"not in {where}: {l!r}")
    return list(lines)


NF, NS, OY, ON, CS = "nf", "ns", "oy", "on", "cs"
BASE = ["index", "nina", "forms", "slips", "yes", "no", "omar"]
EMPTY = {"yes": {"letters": 0}, "no": {"letters": 0}, "forms": {"letters": 3}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the card of the customer who pays (the card reader sends its payment), and a calendar for a time range,
# a mirror pair behind Nina
things["card"] = {"kind": "Card", "at": [-3, 10], "phone": None, "name": "Card 8", "tag": "over"}
things["day"] = {"kind": "DayLeaf", "at": [-10, 3], "phone": None, "name": "Calendar",
                 "opts": {"month": "March", "day": "31"}}
links = dict(STAGE["links"])
links[CS] = ["card", "nina", {"heads": "end"}]   # the card reader sends the payment of card 8 to Nina

SEQ_RETRY = seq(["Card reader", "Nina", "Slip box"], [
    {"from": "Card reader", "to": "Nina", "label": "INSERT, uid ...0011"},
    {"from": "Nina", "to": "Slip box", "label": "new slip 17"},
    {"from": "Nina", "to": "Card reader", "label": "OK (reply lost)", "kind": "reply"},
    {"from": "Card reader", "to": "Nina", "label": "retry: uid ...0011"},
    {"from": "Nina", "to": "Slip box", "label": "uid already there?"},
    {"from": "Nina", "to": "Card reader", "label": "ERROR: duplicate key", "kind": "reply"},
], label="A payment and its retry: the retry carries the same uid, and the UNIQUE key refuses the second slip")

STORY = {
    "slug": "sql-01", "lesson": "sql-01", "section": 0,
    "title": "Forms, slips and sealed envelopes: keys and NULL",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": STAGE["slots"],
    "things": things,
    "links": links,
    "steps": [
        # ================= part 1: a table holds facts, and a query says what, not how
        {"part": 0, "title": "Omar needs a count, and Nina keeps the facts",
         "chips": ["13 forms, 37 slips", "Each row states one fact", "A report can be wrong quietly"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, database course", "lines": cut("box1",
             "SELECT payment_id, card_id, merchant_id,",
             "  amount_minor, status, created_at",
             "FROM payments",
             "WHERE payment_id = 17;")},
         "beats": [
             {"say": "This is the records office of your card company. Nina keeps 13 sign-up forms and 37 payment slips.",
              "voice": "This is the records office of your card company. Nina keeps thirteen sign-up forms and thirty-seven payment slips.",
              "mark": ["forms", "slips"], "notes": [["left", "13 customers", "sand"], ["right", "37 payments", "sand"]]},
             {"say": "Omar writes the reports. Today he must count the customers that Asha did not invite.",
              "mark": ["omar"], "notes": [["top", "not invited by Asha", "plain"]]},
             {"say": "Each slip states one fact. Slip 17 says that card 8 paid Volt Electronics 189.99 on 12 March.",
              "voice": "Each slip states one fact. Slip seventeen says that card eight paid Volt Electronics one hundred eighty-nine point nine nine on the twelfth of March.",
              "mark": ["slips"], "notes": [["right", "slip 17: one fact", "plain"]]},
             {"say": "In the code, a box is a table, and a slip is a row. All rows of a table have the same named columns.",
              "mark": ["slips"], "line": [0, 1, 2], "notes": [["top", "a box is a table", "sand"]]},
             {"say": "Omar asks for payment 17. He names the result, and he never says how to find it.",
              "voice": "Omar asks for payment seventeen. He names the result, and he never says how to find it.",
              "mark": ["omar"], "line": [3], "move": [[OY, "req", 0]]},
         ]},
        {"part": 0, "title": "Nina chooses the path, and EXPLAIN shows it",
         "chips": ["`EXPLAIN`", "Seq Scan 1.46, Index Scan 8.16", "The path is not in your code"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "EXPLAIN on the test Mac", "lines": cut("box1",
             "EXPLAIN SELECT payment_id, amount_minor ...",
             " Seq Scan on payments",
             "   (cost=0.00..1.46 rows=1 width=16)",
             "SET enable_seqscan = off;",
             " Index Scan using payments_pkey",
             "   (cost=0.14..8.16 rows=1 width=16)")},
         "beats": [
             {"say": "All 37 slips fit in one box, so Nina reads the whole box. That is cheap for a small box.",
              "voice": "All thirty-seven slips fit in one box, so Nina reads the whole box. That is cheap for a small box.",
              "mark": ["slips"], "move": [[NS, "back", 0, "back"]], "notes": [["right", "read the whole box", "plain"]]},
             {"say": "In the code, Nina is the planner, the part of PostgreSQL that decides how to run a query.",
              "voice": "In the code, Nina is the planner, the part of Postgres that decides how to run a query.",
              "mark": ["nina"], "notes": [["top", "Nina: the planner", "sand"]]},
             {"say": "`EXPLAIN` shows her choice: a sequential scan, with a cost of 1.46 planner units.",
              "voice": "Explain shows her choice: a sequential scan, with a cost of one point four six planner units.",
              "mark": ["nina"], "line": [0, 1, 2], "notes": [["right", "Seq Scan: 1.46", "mint"]]},
             {"say": "Ban that path, and she uses the index card: an index scan, with a cost of 8.16. The question stays the same.",
              "voice": "Ban that path, and she uses the index card: an index scan, with a cost of eight point one six. The question stays the same.",
              "mark": ["index"], "line": [3, 4, 5], "notes": [["top", "Index Scan: 8.16", "plain"]]},
             {"say": "That is the contract of SQL. The path can change when the data grows, and your code stays the same.",
              "voice": "That is the contract of S Q L. The path can change when the data grows, and your code stays the same.",
              "mark": ["nina"]},
             {"say": "The price: the path is not in your code. When a query is slow, you read it with `EXPLAIN`.",
              "voice": "The price: the path is not in your code. When a query is slow, you read it with explain.",
              "mark": ["index"], "line": [0]},
         ]},
        # ================= part 2: a table is a bag of rows, and it has no order
        {"part": 1, "title": "A box of forms is a bag",
         "chips": ["`SELECT DISTINCT country_code`", "5 rows, then 4 in no sorted order", "Order is an accident"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT country_code FROM customers",
             "WHERE created_at < '2026-01-01'",
             "SELECT DISTINCT")},
         "beats": [
             {"say": "Omar asks for the countries of the customers who joined before 2026. He gets 5 rows, with US two times.",
              "voice": "Omar asks for the countries of the customers who joined before twenty twenty-six. He gets five rows, with U S two times.",
              "mark": ["forms"], "line": [0, 1], "move": [[NF, "back", 0, "back"]],
              "notes": [["left", "5 rows, US two times", "plain"]]},
             {"say": "A set in mathematics has no row two times. A SQL table is a bag, and it can hold the same row two times.",
              "voice": "A set in mathematics has no row two times. An S Q L table is a bag, and it can hold the same row two times.",
              "mark": ["forms"], "notes": [["top", "a table is a bag", "sand"]]},
             {"say": "With `DISTINCT`, he gets 4 rows: US, FR, IN and DE.",
              "voice": "With distinct, he gets four rows: U S, F R, I N and D E.",
              "mark": ["forms"], "line": [2], "notes": [["left", "US, FR, IN, DE", "plain"]]},
             {"say": "That order is not sorted, and it is not the order of the forms in the box. Nina found them in that order.",
              "mark": ["nina"], "notes": [["top", "no first row", "danger"]]},
         ]},
        {"part": 1, "title": "One rewrite moves form 1, and LIMIT 3 changes",
         "chips": ["`LIMIT 3` with no `ORDER BY`", "1, 2, 3, then 2, 3, 4", "A test fails after one update"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, database course", "lines": cut("box2",
             "SELECT customer_id, full_name",
             "  FROM customers LIMIT 3;",
             "UPDATE customers SET full_name = full_name",
             "  WHERE customer_id = 1;",
             "SELECT ctid, customer_id FROM customers ...",
             "           2 | Ben Carter",
             "           3 | Chloe Martin",
             "           4 | Daniel Kim")},
         "beats": [
             {"say": "Omar asks for the first three forms, with no sort. He gets customers 1, 2 and 3.",
              "voice": "Omar asks for the first three forms, with no sort. He gets customers one, two and three.",
              "mark": ["forms"], "line": [0], "move": [[NF, "back", 0, "back"]],
              "notes": [["left", "LIMIT 3: 1, 2, 3", "plain"]]},
             {"say": "Then form 1 gets an update that changes no value. Make a guess: which three forms come now?",
              "voice": "Then form one gets an update that changes no value. Make a guess: which three forms come now?",
              "mark": ["forms"], "line": [1, 2, 3]},
             {"say": "Nina does not change a form in place. She writes a new copy of form 1 and files it at the back of the box.",
              "voice": "Nina does not change a form in place. She writes a new copy of form one and files it at the back of the box.",
              "mark": ["forms"], "move": [[NF, "write", 0]], "notes": [["left", "form 1: to the back", "plain"]]},
             {"say": "The system column `ctid` shows it: customer 1 moved from place 1 to place 14 of page 0.",
              "voice": "The system column C T I D shows it: customer one moved from place one to place fourteen of page zero.",
              "mark": ["forms"], "line": [4], "notes": [["left", "(0,1) to (0,14)", "plain"]]},
             {"say": "The same question now gives customers 2, 3 and 4. The old copy stays for readers that still need it.",
              "voice": "The same question now gives customers two, three and four. The old copy stays for readers that still need it.",
              "mark": ["omar"], "line": [5, 6, 7], "move": [[NF, "back", 0, "back"]],
              "notes": [["left", "LIMIT 3: 2, 3, 4", "danger"]]},
         ]},
        {"part": 1, "title": "Only ORDER BY with a unique column fixes order",
         "chips": ["`ORDER BY amount_minor DESC, payment_id`", "17, 18 and 19 tie", "Any tie can take the last place"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "the order that stays", "lines": cut("box2 march",
             "SELECT customer_id, full_name FROM customers",
             "  ORDER BY customer_id LIMIT 3;",
             "ORDER BY amount_minor DESC, payment_id")},
         "beats": [
             {"say": "A test that expects the three oldest customers from `LIMIT 3` can pass for months. Then one update breaks it.",
              "voice": "A test that expects the three oldest customers from limit three can pass for months. Then one update breaks it.",
              "mark": ["omar"], "notes": [["top", "a test passes, then fails", "danger"]]},
             {"say": "The fix: `ORDER BY customer_id`. Then Omar gets 1, 2 and 3 again, wherever the forms sit.",
              "voice": "The fix: order by customer I D. Then Omar gets one, two and three again, wherever the forms sit.",
              "mark": ["forms"], "line": [0, 1], "notes": [["left", "ORDER BY: 1, 2, 3", "mint"]]},
             {"say": "Ties break the same way. Slips 17, 18 and 19 have the same amount, so a sort by amount alone can put any of them last.",
              "voice": "Ties break the same way. Slips seventeen, eighteen and nineteen have the same amount, so a sort by amount alone can put any of them last.",
              "mark": ["slips"], "notes": [["right", "17, 18, 19: one amount", "plain"]]},
             {"say": "So end each sort with a unique column, such as `payment_id`. Then the order is fixed.",
              "voice": "So end each sort with a unique column, such as payment I D. Then the order is fixed.",
              "mark": ["slips"], "line": [2], "notes": [["top", "end with a unique column", "mint"]]},
             {"say": "Order is one surprise. The next one costs money: when are two slips one payment?",
              "mark": ["slips"]},
         ]},
        # ================= part 3: keys decide when two rows are the same fact
        {"part": 2, "title": "Slips 17 and 18 look the same",
         "chips": ["`PRIMARY KEY`, `REFERENCES`", "Same card, merchant and amount", "The data alone cannot decide"],
         "show": BASE + ["card"], "set": EMPTY, "links": {CS: "hide"},
         "code": {"title": "psql, database course", "lines": cut("box3",
             "SELECT payment_id, card_id, merchant_id,",
             "  amount_minor, created_at",
             "FROM payments WHERE card_id = 8",
             "  AND merchant_id = 4 ORDER BY payment_id;")},
         "beats": [
             {"say": "Slips 17 and 18 have the same card, the same merchant and the same amount, 2 minutes and 10 seconds apart.",
              "voice": "Slips seventeen and eighteen have the same card, the same merchant and the same amount, two minutes and ten seconds apart.",
              "mark": ["slips"], "line": [0, 1, 2, 3], "notes": [["right", "17 and 18: same card", "plain"]]},
             {"say": "One purchase or two? A key decides it: a rule for all future rows, not a pattern in the rows of today.",
              "mark": ["slips"], "notes": [["top", "a key is a rule", "sand"]]},
             {"say": "A candidate key is a set of columns that never repeats. The primary key is the one that you choose as the name of a row.",
              "mark": ["index"], "notes": [["top", "primary key: payment_id", "plain"]]},
             {"say": "PostgreSQL then marks its columns not null and builds a unique index, `payments_pkey`. That is the index card.",
              "voice": "Postgres then marks its columns not null and builds a unique index, payments P key. That is the index card.",
              "mark": ["index"], "notes": [["top", "index card: payments_pkey", "sand"]]},
             {"say": "A foreign key says that a value must exist in another table. Each card on a slip must be a real card.",
              "mark": ["card"], "notes": [["right", "card_id REFERENCES cards", "plain"]]},
         ]},
        {"part": 2, "title": "A new number on each slip pays twice",
         "chips": ["An identity column alone", "A retry gets a new `payment_id`", "The card pays two times"],
         "show": BASE + ["card"], "set": EMPTY,
         "beats": [
             {"say": "Slip numbers come from a counter. In the code, `payment_id` is an identity column: a surrogate key with no sense outside the database.",
              "voice": "Slip numbers come from a counter. In the code, payment I D is an identity column: a surrogate key with no sense outside the database.",
              "mark": ["slips"], "notes": [["right", "payment_id: next number", "plain"]]},
             {"say": "A card reader sends a payment for card 8. Nina files slip 17, but the reply to the reader is lost.",
              "voice": "A card reader sends a payment for card eight. Nina files slip seventeen, but the reply to the reader is lost.",
              "mark": ["card"], "move": [[CS, "write", 0]], "notes": [["right", "the reply is lost", "danger"]]},
             {"say": "So the reader sends the same payment again. Nina files a second slip with a new number.",
              "mark": ["slips"], "move": [[CS, "write", 0]], "set": {"slips": {"letters": 3}},
              "notes": [["right", "a second slip, new id", "danger"]]},
             {"say": "The card pays two times, and no rule stops it. A new number on each slip is the first fix that fails.",
              "mark": ["card"], "notes": [["top", "first fix fails: new ids", "danger"]]},
             {"say": "It is the customer at the coffee counter who orders again. The second order needs the same slip number as the first.",
              "mark": ["omar"]},
         ]},
        {"part": 2, "title": "The same uid on each attempt stops the copy",
         "chips": ["`payment_uid UNIQUE`", "The retry fails with a duplicate key", "Nothing new is written"],
         "flat": {"svg": SEQ_RETRY},
         "beats": [
             {"say": "Now the reader makes a uid one time, and it sends that uid with each attempt.",
              "voice": "Now the reader makes a U I D one time, and it sends that U I D with each attempt.",
              "n": 1, "hi": ["m0"]},
             {"say": "Nina files slip 17. Her reply is lost on the way back.",
              "voice": "Nina files slip seventeen. Her reply is lost on the way back.",
              "n": 3, "hi": ["m1", "m2"]},
             {"say": "The reader sends the payment again, with the same uid.",
              "voice": "The reader sends the payment again, with the same U I D.",
              "n": 4, "hi": ["m3"]},
             {"say": "Nina finds that uid already in the box, so she refuses the second slip with a duplicate key error.",
              "voice": "Nina finds that U I D already in the box, so she refuses the second slip with a duplicate key error.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "In the code, `payment_uid` is a second candidate key, with a `UNIQUE` constraint. It is the idempotency key of the payment.",
              "voice": "In the code, payment U I D is a second candidate key, with a unique constraint. It is the idempotency key of the payment.",
              "n": 6, "hi": ["m5"]},
             {"say": "Its default is `uuidv7()`, a time-ordered UUID. Its first bits are the time in milliseconds.",
              "voice": "Its default is U U I D version seven, a time-ordered U U I D. Its first bits are the time in milliseconds.",
              "n": 6, "hi": ["m0"]},
         ]},
        {"part": 2, "title": "Each error names the rule that it broke",
         "chips": ["`\\d payments`", "A duplicate key, a missing card", "Neither insert writes a row"],
         "show": BASE + ["card"], "set": EMPTY,
         "code": {"title": "Output on the test Mac", "lines": cut("box3",
             "ERROR:  duplicate key value violates",
             "  unique constraint",
             "  \"payments_payment_uid_key\"",
             "ERROR:  insert or update on table \"payments\"",
             "  violates foreign key constraint",
             "  \"payments_card_id_fkey\"")},
         "beats": [
             {"say": "On the test Mac, the retry failed. The error names the unique constraint on `payment_uid`.",
              "voice": "On the test Mac, the retry failed. The error names the unique constraint on payment U I D.",
              "mark": ["slips"], "line": [0, 1], "move": [[CS, "write", 0]], "notes": [["right", "retry refused", "mint"]]},
             {"say": "Then a slip came for card 99, and no card 99 exists. The foreign key refused it.",
              "voice": "Then a slip came for card ninety-nine, and no card ninety-nine exists. The foreign key refused it.",
              "mark": ["card"], "line": [2, 3, 4, 5], "notes": [["right", "card 99: refused", "mint"]]},
             {"say": "Neither insert wrote a row. The database decides when two rows are the same fact, and your code does not have to.",
              "mark": ["nina"], "notes": [["top", "no row written", "mint"]]},
             {"say": "Keys answer yes or no. Then a form comes in that nobody can read.",
              "mark": ["forms"]},
         ]},
        # ================= part 4: NULL means unknown, and WHERE keeps only true
        {"part": 3, "title": "A sealed envelope means unknown, not zero",
         "chips": ["`referred_by` is NULL", "Three answers: true, false, unknown", "0 and -1 are worse"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, three-valued logic", "lines": cut("text",
             "SELECT NULL = NULL AS \"null = null\",",
             "NULL IS NULL AS \"is null\",",
             "NULL IS DISTINCT FROM 1 ...",
             "true OR NULL AS \"true or null\",",
             "false AND NULL AS \"false and null\",")},
         "beats": [
             {"say": "Customer 11 joined with no invitation. On his form, the field Invited by is a sealed envelope.",
              "voice": "Customer eleven joined with no invitation. On his form, the field invited by is a sealed envelope.",
              "mark": ["forms"], "notes": [["left", "a sealed envelope", "sand"]]},
             {"say": "In the code, the sealed envelope is NULL, in the column `referred_by`. A name can be inside, but nobody can read it.",
              "voice": "In the code, the sealed envelope is null, in the column referred by. A name can be inside, but nobody can read it.",
              "mark": ["forms"], "notes": [["left", "referred_by is NULL", "sand"]]},
             {"say": "Why not a 0? No customer 0 exists, so the foreign key refuses it, and a -1 makes each query remember what -1 means.",
              "voice": "Why not a zero? No customer zero exists, so the foreign key refuses it, and a minus one makes each query remember what minus one means.",
              "mark": ["forms"]},
             {"say": "SQL compares a NULL with three answers: true, false or unknown. `NULL = NULL` is unknown.",
              "voice": "S Q L compares a null with three answers: true, false or unknown. Null equals null is unknown.",
              "mark": ["nina"], "line": [0], "notes": [["top", "true, false or unknown", "sand"]]},
             {"say": "`IS NULL` and `IS DISTINCT FROM` always say true or false. With `OR` and `AND`, a known side can decide alone.",
              "voice": "Is null and is distinct from always say true or false. With or and and, a known side can decide alone.",
              "mark": ["nina"], "line": [1, 2, 3, 4]},
         ]},
        {"part": 3, "title": "Five envelopes go on neither pile: Omar gets 6",
         "chips": ["`WHERE referred_by <> 1`", "6 true, 2 false, 5 unknown", "5 rows lost, with no error"],
         "callout": ["insight", "Rule", "WHERE keeps only true. Write `IS DISTINCT FROM` when NULL must count."],
         "show": BASE, "set": EMPTY,
         "code": {"title": "not_referred_by_asha.sql", "lines": cut("asha",
             "SELECT customer_id",
             "FROM customers",
             "WHERE referred_by <> 1",
             "ORDER BY customer_id;")},
         "beats": [
             {"say": "Omar asks Nina for the forms that Asha, customer 1, did not invite. Asha invited two friends, so he expects 11 of 13.",
              "voice": "Omar asks Nina for the forms that Asha, customer one, did not invite. Asha invited two friends, so he expects eleven of thirteen.",
              "mark": ["omar"], "line": [2], "notes": [["top", "expected: 11 forms", "plain"]]},
             {"say": "Make a guess: how many forms does he get?",
              "mark": ["omar"]},
             {"say": "Nina puts 6 forms on the yes pile and the 2 friends of Asha on the no pile.",
              "voice": "Nina puts six forms on the yes pile and the two friends of Asha on the no pile.",
              "mark": ["yes", "no"], "set": {"yes": {"letters": 3}, "no": {"letters": 1}},
              "move": [[NF, "back", 0, "back"]], "notes": [["left", "yes 6, no 2", "plain"]]},
             {"say": "For a sealed envelope, she cannot say yes or no. So 5 forms go on neither pile.",
              "voice": "For a sealed envelope, she cannot say yes or no. So five forms go on neither pile.",
              "mark": ["forms"], "set": {"yes": {"letters": 3}, "no": {"letters": 1}, "forms": {"letters": 1}},
              "notes": [["left", "5 unknown: neither pile", "danger"]]},
             {"say": "`WHERE` takes only the yes pile. Omar gets 6 forms, and no error tells him.",
              "voice": "The where clause takes only the yes pile. Omar gets six forms, and no error tells him.",
              "mark": ["yes"], "set": {"yes": {"letters": 3}, "no": {"letters": 1}, "forms": {"letters": 1}},
              "move": [[OY, "req", 0, "back"]], "notes": [["top", "6 rows, no error", "danger"]]},
         ]},
        {"part": 3, "title": "IS DISTINCT FROM answers only yes or no",
         "chips": ["`IS DISTINCT FROM 1`", "11 rows", "`null == null` is true in Kotlin"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "not_referred_by_asha.sql, the answer", "lines": cut("asha_ok",
             "SELECT customer_id",
             "FROM customers",
             "-- NULL <> 1 is NULL, and WHERE keeps...",
             "   ...only rows where the condition is true.",
             "WHERE referred_by IS DISTINCT FROM 1",
             "ORDER BY customer_id;")},
         "beats": [
             {"say": "Omar changes the test to `IS DISTINCT FROM 1`. That test treats a NULL as a value, so it answers only yes or no.",
              "voice": "Omar changes the test to is distinct from one. That test treats a null as a value, so it answers only yes or no.",
              "mark": ["omar"], "line": [4]},
             {"say": "A sealed envelope is distinct from Asha, so the 5 envelopes go on the yes pile. Omar gets 11 forms.",
              "voice": "A sealed envelope is distinct from Asha, so the five envelopes go on the yes pile. Omar gets eleven forms.",
              "mark": ["yes"], "set": {"yes": {"letters": 3}, "no": {"letters": 1}, "forms": {"letters": 0}},
              "move": [[NF, "back", 0, "back"], [OY, "req", 900, "back"]], "notes": [["top", "11 rows", "mint"]]},
             {"say": "Kotlin and Java engineers fall into this trap, because there, null equals null is true.",
              "mark": ["omar"], "line": [2, 3], "notes": [["top", "Kotlin: null == null", "plain"]]},
             {"say": "SQL writes that equality as `IS NOT DISTINCT FROM`. If a column must never be empty, declare it `NOT NULL`, and the question goes away.",
              "voice": "S Q L writes that equality as is not distinct from. If a column must never be empty, declare it not null, and the question goes away.",
              "mark": ["forms"], "notes": [["left", "or declare NOT NULL", "mint"]]},
         ]},
        {"part": 3, "title": "Counts skip the envelopes, and GROUP BY joins them",
         "chips": ["`count(*)` and `count(col)`", "13, 8, 7 and 5", "A sum over no rows is NULL"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "customer_counts.sql, the answer", "lines": cut("counts",
             "SELECT count(*) AS customers,",
             "  count(referred_by) AS referred,",
             "  count(DISTINCT referred_by) AS referrers,",
             "  count(*) - count(referred_by) AS organic",
             "FROM customers;")},
         "beats": [
             {"say": "Aggregates skip NULL. `count(*)` counts forms, 13, and `count(referred_by)` counts open envelopes only, 8.",
              "voice": "Aggregates skip null. Count star counts forms, thirteen, and count of referred by counts open envelopes only, eight.",
              "mark": ["forms"], "line": [0, 1], "notes": [["left", "13 rows, 8 values", "plain"]]},
             {"say": "Seven different customers invited someone. The difference, 13 minus 8, is the 5 sealed envelopes.",
              "voice": "Seven different customers invited someone. The difference, thirteen minus eight, is the five sealed envelopes.",
              "mark": ["forms"], "line": [2, 3], "notes": [["left", "7 referrers, 5 organic", "mint"]]},
             {"say": "Merchant 6 has no payments, so its sum printed NULL and its count printed 0. `coalesce` turns that NULL into 0.",
              "voice": "Merchant six has no payments, so its sum printed null and its count printed zero. Coalesce turns that null into zero.",
              "mark": ["slips"], "notes": [["right", "sum NULL, count 0", "danger"]]},
             {"say": "Here the picture of the envelopes breaks. `GROUP BY referred_by` put all 5 envelopes in one group, as if they held one name.",
              "voice": "Here the picture of the envelopes breaks. Group by referred by put all five envelopes in one group, as if they held one name.",
              "mark": ["forms"], "notes": [["top", "one NULL group of 5", "danger"]]},
             {"say": "So a NULL is unknown in a filter, and one group in a sort. Next, Omar asks for big amounts, and gets an error.",
              "voice": "So a null is unknown in a filter, and one group in a sort. Next, Omar asks for big amounts, and gets an error.",
              "mark": ["omar"]},
         ]},
        # ================= part 5: a SELECT runs in a different order than you write it
        {"part": 4, "title": "Nina filters before she writes the name amount",
         "chips": ["`WHERE amount > 500`", "`column \"amount\" does not exist`", "The query stops"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, on the test Mac", "lines": cut("text",
             "SELECT payment_id,",
             "round(amount_minor / 100.0, 2) AS amount",
             "FROM payments",
             "WHERE amount > 500;",
             "ERROR:  column \"amount\" does not exist")},
         "beats": [
             {"say": "Omar names a column `amount`, in dollars, and asks for each amount over 500.",
              "voice": "Omar names a column amount, in dollars, and asks for each amount over five hundred.",
              "mark": ["omar"], "line": [0, 1, 2, 3], "move": [[OY, "req", 0]]},
             {"say": "Nina says that the column amount does not exist. Why?",
              "mark": ["nina"], "line": [4], "notes": [["top", "amount does not exist", "danger"]]},
             {"say": "Nina works in a fixed order: first the box, then the filter, then the groups. She writes the list of names after that.",
              "mark": ["nina"], "move": [[NS, "back", 0, "back"]], "notes": [["top", "FROM, WHERE, GROUP BY", "sand"]]},
             {"say": "In the code, that is the logical order of a SELECT. When `WHERE` runs, the name amount does not exist yet.",
              "voice": "In the code, that is the logical order of a select. When the where clause runs, the name amount does not exist yet.",
              "mark": ["nina"], "notes": [["top", "then SELECT, ORDER BY", "sand"]]},
             {"say": "`ORDER BY` runs after the list, so `ORDER BY amount DESC` works. In `WHERE`, write the column: 7 payments are over 50000 cents.",
              "voice": "Order by runs after the list, so order by amount, largest first, works. In the where clause, write the column: seven payments are over fifty thousand cents.",
              "mark": ["slips"], "notes": [["right", "amount_minor > 50000: 7", "mint"]]},
             {"say": "The planner can do the real work in another order. It promises only the result of the logical order.",
              "mark": ["index"]},
         ]},
        {"part": 4, "title": "BETWEEN takes a payment that belongs to April",
         "chips": ["`>=` start and `<` end", "BETWEEN gives 22 and 23", "A wrong month total"],
         "show": BASE + ["day"], "set": EMPTY,
         "code": {"title": "psql, on the test Mac", "lines": cut("box5",
             "WHERE created_at BETWEEN '2026-03-31'",
             "  AND '2026-04-01'",
             " 22 | 2026-03-31 23:59:59.5+00 | 52000",
             " 23 | 2026-04-01 00:00:00+00 | 99000",
             "WHERE created_at >= '2026-03-31'",
             "  AND created_at < '2026-04-01'")},
         "beats": [
             {"say": "Payment 22 came half a second before midnight on 31 March. Payment 23 came at midnight on 1 April.",
              "voice": "Payment twenty-two came half a second before midnight on the thirty-first of March. Payment twenty-three came at midnight on the first of April.",
              "mark": ["day"], "notes": [["left", "22 and 23: midnight", "plain"]]},
             {"say": "Omar asks for 31 March with `BETWEEN`. It includes both ends, so he gets both payments.",
              "voice": "Omar asks for the thirty-first of March with between. It includes both ends, so he gets both payments.",
              "mark": ["slips"], "line": [0, 1, 2, 3], "move": [[NS, "back", 0, "back"]],
              "notes": [["right", "BETWEEN: 22 and 23", "danger"]]},
             {"say": "Payment 23 belongs to April. A range with a start that counts and an end that does not returned payment 22 only.",
              "voice": "Payment twenty-three belongs to April. A range with a start that counts and an end that does not returned payment twenty-two only.",
              "mark": ["slips"], "line": [4, 5], "notes": [["right", "half-open: 22 only", "mint"]]},
             {"say": "That is a half-open range. The column is a `timestamptz`, one instant, stored in UTC.",
              "voice": "That is a half-open range. The column is a timestamp with time zone, one instant, stored in U T C.",
              "mark": ["day"], "notes": [["top", "a half-open range", "sand"]]},
             {"say": "A date with no time is midnight in the time zone of the session. On another server it names another instant, so write the zone.",
              "mark": ["day"], "notes": [["top", "write the zone: +00", "mint"]]},
         ]},
        {"part": 4, "title": "WITH TIES keeps each tie, and CASE needs ELSE",
         "chips": ["`FETCH FIRST 2 ROWS WITH TIES`", "4 rows for 2", "No `ELSE` gives NULL"],
         "show": BASE, "set": EMPTY,
         "code": {"title": "psql, on the test Mac", "lines": cut("box5 text",
             "ORDER BY amount_minor DESC",
             "FETCH FIRST 2 ROWS WITH TIES;",
             "CASE WHEN amount_minor >= 50000",
             "  THEN 'large' END")},
         "beats": [
             {"say": "Omar wants the two largest March payments of Volt Electronics, and every payment that ties with the second.",
              "mark": ["omar"], "line": [0, 1]},
             {"say": "`FETCH FIRST 2 ROWS WITH TIES` returned 4 rows: payment 15, then 17, 18 and 19, with the same amount.",
              "voice": "Fetch first two rows with ties returned four rows: payment fifteen, then seventeen, eighteen and nineteen, with the same amount.",
              "mark": ["slips"], "line": [1], "notes": [["right", "WITH TIES: 4 rows", "plain"]]},
             {"say": "A `CASE` also lives in the select list, and the first true branch wins.",
              "voice": "A case expression also lives in the select list, and the first true branch wins.",
              "mark": ["nina"], "line": [2, 3]},
             {"say": "With no `ELSE`, the other rows get NULL. Payment 14 got a sealed envelope in place of a band.",
              "voice": "With no else, the other rows get null. Payment fourteen got a sealed envelope in place of a band.",
              "mark": ["slips"], "line": [2, 3], "notes": [["right", "payment 14: NULL", "danger"]]},
         ]},
        # ================= the lab and the return
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "6 tests fail, then pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("box1 text task",
             "cd labs",
             "docker compose -f env/postgres.yml up -d --wait",
             "docker compose -f env/postgres.yml exec db psql ...",
             "./gradlew :sql:test --tests 'sfz.sql.l01.*'",
             "On the test Mac, all 6 tests failed.",
             "...sfz/sql/l01/not_referred_by_asha.sql",
             "...sfz/sql/l01/customer_counts.sql",
             "...sfz/sql/l01/march_top_payments.sql",
             "All 6 tests in KeysAndNullTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, start PostgreSQL 18 with Docker, and open psql on the database course.",
              "voice": "Now do it on your own computer. From the labs folder, start Postgres eighteen with Docker, and open P S Q L on the database course.",
              "line": [0, 1, 2]},
             {"say": "Then run the lab tests with Gradle, and Testcontainers starts PostgreSQL with the same data. On the test Mac, all 6 tests failed.",
              "voice": "Then run the lab tests with Gradle, and Testcontainers starts Postgres with the same data. On the test Mac, all six tests failed.",
              "line": [3, 4]},
             {"say": "Fix the filter of the Asha query, choose the right kind of each count, and write the top March payments.",
              "line": [5, 6, 7]},
             {"say": "Each exercise has a second test that adds rows first, so an answer typed by hand fails. Run the tests until all 6 pass.",
              "voice": "Each exercise has a second test that adds rows first, so an answer typed by hand fails. Run the tests until all six pass.",
              "line": [8]},
         ]},
        {"part": 4, "title": "The next morning, Omar counts 11 forms",
         "chips": ["`IS DISTINCT FROM`", "`count(*) - count(col)`", "A `<>` on a NULL column"],
         "show": BASE, "set": {"yes": {"letters": 3}, "no": {"letters": 1}, "forms": {"letters": 0}},
         "code": {"title": "in your code", "lines": cut("text",
             "WHERE col <> value",
             "col IS DISTINCT FROM value",
             "count(*) - count(col)")},
         "beats": [
             {"say": "The next morning, Omar runs his report again. Nina puts the sealed envelopes on the yes pile, and he counts 11 forms.",
              "voice": "The next morning, Omar runs his report again. Nina puts the sealed envelopes on the yes pile, and he counts eleven forms.",
              "mark": ["yes"], "move": [[OY, "req", 0, "back"]], "notes": [["top", "11 forms", "mint"]]},
             {"say": "Each table has a primary key, each retry carries its uid, and each sort ends with a unique column.",
              "voice": "Each table has a primary key, each retry carries its U I D, and each sort ends with a unique column.",
              "mark": ["index"]},
             {"say": "In your code, look for a not-equal test on a column that can be NULL. It runs, and it loses rows with no error.",
              "voice": "In your code, look for a not-equal test on a column that can be null. It runs, and it loses rows with no error.",
              "mark": ["omar"], "line": [0], "notes": [["top", "find each <> on NULL", "sand"]]},
             {"say": "Write `IS DISTINCT FROM`, or declare the column `NOT NULL`.",
              "voice": "Write is distinct from, or declare the column not null.",
              "mark": ["forms"], "line": [1]},
             {"say": "Then check with count star minus the count of the column. That is the number of rows at risk.",
              "mark": ["forms"], "line": [2], "notes": [["left", "the rows at risk", "mint"]]},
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
    out = ROOT / "content/story/sql-01.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
