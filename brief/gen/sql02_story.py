#!/usr/bin/env python3
"""The story video of sql-02, "Designing a schema: normalization and constraints": writes content/story/sql-02.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/sql02_stage.py): the same back office, the
same clerk and the same sheets, and it plays alone.

A video has at most three named people. Here only Mia acts. Farid Haddad is a name on two rows of a sheet, not a person
in the scene, and the other writers (a repair script, a person in psql, a second service) have no names.

The plan:
- The place: the back office of your card company. Each night a partner bank sends a sheet of payments, and Mia keeps it as it comes, with each detail on each row (payments_export, 10 rows and 10 columns).
- The people: Mia, who keeps the sheets (the schema and the database); the writers who change them with no name: a repair script, a person in psql, a second service.
- The stake: the sheet says two things at once. Payment 17 says Farid Hadad, payment 18 says Farid Haddad, and nobody can say which is true. Later a balance drifts, and a fee period overlaps, with no error.
- Steps 1 to 3 (part 1): the sheet as it comes; two copies already disagree (a GROUP BY finds them); the update, insert and delete anomalies; one table for each kind of thing: normalization.
- Steps 4 to 6 (part 2): a functional dependency, X decides Y, found from the meaning and tested on the data; a UML picture of the cut along the chain payment, shop, category, description; a primary key on mcc refuses the second spelling; the normal forms up to Boyce-Codd, and the price: a join.
- Steps 7 to 9 (part 3): a balance is a sum of ledger rows; the times of the four reads (43.2 to 45.2 ms, 0.037 to 0.329 ms, 28.2 to 42.1 ms, 0.011 to 0.127 ms); the stored balance is denormalization, and it brings the update anomaly back; three ways to keep it in step.
- Steps 10 and 11 (part 4): a writer skips the balance, and the reconciliation finds 103 and 900 off by 1000 cents; account 112 has no ledger rows, so the plain check compares with NULL and never reports it; coalesce makes the empty sum 0.
- Steps 12 to 14 (part 5): rules at the door, because each writer skips the app; CHECK refuses only false, so a NULL fee walks in, and NOT NULL goes next to it; types and ids are rules too, and a foreign key stops the delete of merchant 6.
- Steps 15 and 16 (part 6): UNIQUE on the start date stores two fees for 15 June; a range type and the temporal key of PostgreSQL 18 refuse the overlap with 23P01; EXCLUDE USING gist before 18.
- Steps 17 and 18: how to do it on your computer (the lab, 11 tests); the return.
- The first fix that fails: a copy kept on purpose with a plain check against it: the check compares 700 with NULL and stays quiet. For the fee periods: UNIQUE on the start date, or a check in the app first.
- The turn: each fact gets one row with a key, and each rule goes into the table, where the server checks each write: NOT NULL next to each CHECK, a foreign key, and the temporal key.
- The real thing: the psql boxes (the GROUP BY of two names, the export_mcc key, EXPLAIN ANALYZE of the sums, the drift query, fee_overrides, merchant_fee_schedules) and the lab files balance_drift.sql and card_limits.sql, in code panels and one UML picture.
- The cost or the limit: each read of facts from two tables needs a join; a stored copy moves the cost to each write and needs a nightly check; a CHECK sees one row, so a rule over many rows needs a trigger or row locks; a copy outside the database shares no transaction.
- The return: the next night the file loads again, and each fact sits on one row. In your code, look for a rule that lives only in the app.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from sql02_stage import STAGE          # noqa: E402
from flat import uml                   # noqa: E402

LAB = ROOT / "labs/sql/src"
LESSON = json.loads((ROOT / "content/lessons/sql-02.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    return (t.get("code", {}) or {}).get("src", "") + "\n" + t.get("expect", "")


def _lab(where, name):
    return (LAB / f"{where}/resources/sfz/sql/l02/{name}.sql").read_text()


SRC = {
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3), "box5": _try_text(4),
    "box6": _try_text(5),
    "drift": _lab("main", "balance_drift"), "drift_ok": _lab("solution", "balance_drift"),
    "limits_ok": _lab("solution", "card_limits"), "mcc_ok": _lab("solution", "mcc_description_conflicts"),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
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


MO, MC, ML, MB = "mo", "mc", "ml", "mb"
BASE = ["mia", "orders", "cats", "ledger", "bal"]
ROWS = ["line"] * 6
FREE = ["free"] * 4
FLAT_SHEET = {"cats": {"lines": FREE}, "bal": {"total": ""}}

things = json.loads(json.dumps(STAGE["things"]))

CUT = uml([
    {"id": "exp", "name": "payments_export", "x": 165, "y": 235,
     "fields": ["payment_id (PK)", "customer_email", "customer_name", "merchant_name", "mcc", "mcc_description"]},
    {"id": "cus", "name": "customers", "x": 590, "y": 72, "role": "context",
     "fields": ["customer_email (PK)", "customer_name"]},
    {"id": "mer", "name": "merchants", "x": 590, "y": 235, "role": "context",
     "fields": ["merchant_name (PK)", "mcc"]},
    {"id": "cat", "name": "mcc_codes", "x": 590, "y": 398, "role": "context",
     "fields": ["mcc (PK)", "mcc_description"]},
], [
    {"id": "l_cus", "from": "exp", "to": "cus", "kind": "uses", "label": "email → name"},
    {"id": "l_mer", "from": "exp", "to": "mer", "kind": "uses", "label": "shop → mcc"},
    {"id": "l_cat", "from": "mer", "to": "cat", "kind": "uses", "label": "mcc → text"},
], label="The flat sheet and the three tables that the cut gives: customers, merchants and categories, each with its key")

STORY = {
    "slug": "sql-02", "lesson": "sql-02", "section": 0,
    "title": "One fact on one row, and rules at the door",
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
        # ================= part 1: repeated facts drift apart
        {"part": 0, "title": "Each night, Mia keeps the bank sheet as is",
         "chips": ["`payments_export`", "10 rows, 10 columns", "Each detail sits on each row"],
         "show": BASE, "set": FLAT_SHEET,
         "code": {"title": "psql, database course", "lines": cut("text",
             "SELECT payment_id, customer_name,",
             "  merchant_name, mcc, mcc_description",
             "FROM payments_export ORDER BY payment_id;")},
         "beats": [
             {"say": "This is the back office of your card company. Each night, a partner bank sends a sheet of payments.",
              "mark": ["orders"], "move": [[MO, "write", 0]], "notes": [["left", "a sheet each night", "plain"]]},
             {"say": "Mia keeps the sheet as it comes, because that is fast. Each row holds one payment, with each detail on it.",
              "mark": ["mia"], "notes": [["top", "Mia keeps the sheets", "sand"]]},
             {"say": "In the code, the sheet is the table `payments_export`. On the test Mac it has 10 rows and 10 columns.",
              "voice": "In the code, the sheet is the table payments export. On the test Mac it has ten rows and ten columns.",
              "mark": ["orders"], "line": [0, 1, 2], "notes": [["left", "10 rows, 10 columns", "plain"]]},
             {"say": "Volt Electronics is in category 5732, and the sheet says so on 4 rows. The category is a code of four digits for the kind of shop.",
              "voice": "Volt Electronics is in category five seven three two, and the sheet says so on four rows. The category is a code of four digits for the kind of shop.",
              "mark": ["orders"], "line": [1], "notes": [["left", "5732 on 4 rows", "plain"]]},
             {"say": "Make a guess: can four copies of one fact stay equal?",
              "mark": ["orders"]},
         ]},
        {"part": 0, "title": "The copies of one fact already disagree",
         "chips": ["`GROUP BY customer_email`", "One email, two names", "The sheet says two things"],
         "show": BASE, "set": FLAT_SHEET,
         "code": {"title": "psql, on the test Mac", "lines": cut("box1",
             "SELECT customer_email,",
             "  count(DISTINCT customer_name) AS names",
             "FROM payments_export",
             "GROUP BY customer_email",
             "HAVING count(DISTINCT customer_name) > 1;",
             " farid.haddad@example.com | 2 |",
             "   Farid Hadad | Farid Haddad")},
         "beats": [
             {"say": "Payment 17 says Farid Hadad, and payment 18 says Farid Haddad.",
              "voice": "Payment seventeen says Farid Hadad, and payment eighteen says Farid Haddad.",
              "mark": ["orders"], "set": {"orders": {"lines": ["line", "line", ["clash", True], "clash", "line", "line"]}},
              "notes": [["left", "Hadad or Haddad?", "danger"]]},
             {"say": "Payment 18 also spells the category Electronic stores. The other three rows say Electronics stores.",
              "voice": "Payment eighteen also spells the category Electronic stores. The other three rows say Electronics stores.",
              "mark": ["orders"], "notes": [["left", "Electronic, not Electronics", "danger"]]},
             {"say": "Which is true? The sheet cannot say, because nothing keeps the copies equal.",
              "mark": ["mia"], "notes": [["top", "nothing keeps copies equal", "danger"]]},
             {"say": "A query finds the clash: group the rows by email, and keep each group with two names.",
              "mark": ["orders"], "line": [0, 1, 2, 3, 4], "move": [[MO, "back", 0, "back"]]},
             {"say": "One email came back, with two names. This is an update anomaly: one change missed one copy.",
              "mark": ["orders"], "line": [5, 6], "notes": [["top", "an update anomaly", "sand"]]},
         ]},
        {"part": 0, "title": "One repeated fact does three kinds of damage",
         "chips": ["`mcc_codes`: 7 rows", "Update, insert, delete anomalies", "A delete loses a second fact"],
         "show": BASE, "set": {"bal": {"total": ""}, "cats": {"lines": FREE},
                               "orders": {"lines": ["line", "line", "clash", "clash", "line", "line"]}},
         "beats": [
             {"say": "Category 5814 means fast food. The sheet has no place for that fact until a fast food payment comes: an insert anomaly.",
              "voice": "Category five eight one four means fast food. The sheet has no place for that fact until a fast food payment comes: an insert anomaly.",
              "mark": ["orders"], "notes": [["left", "5814: no place yet", "danger"]]},
             {"say": "Payment 21 is the only Quick Bite row. Delete it as fraud, and the sheet forgets that Quick Bite is a restaurant.",
              "voice": "Payment twenty-one is the only Quick Bite row. Delete it as fraud, and the sheet forgets that Quick Bite is a restaurant.",
              "mark": ["orders"], "set": {"orders": {"lines": ["line", "line", "clash", "clash", "line", ["torn", True]]}},
              "notes": [["left", "a delete anomaly", "danger"]]},
             {"say": "The fix is one sheet for each kind of thing, with a key. Each row that needs the fact holds only that key.",
              "mark": ["cats"], "move": [[MC, "write", 0]], "set": {"cats": {"lines": ["new", "new", "new", "new"]}},
              "notes": [["right", "one row per category", "mint"]]},
             {"say": "In the code, that sheet is `mcc_codes`: 7 categories, one row each, 5814 included.",
              "voice": "In the code, that sheet is M C C codes: seven categories, one row each, five eight one four included.",
              "mark": ["cats"], "set": {"cats": {"lines": ["line", "line", "line", "line"]}},
              "notes": [["right", "mcc_codes: 7 rows", "sand"]]},
             {"say": "The choice of which facts get a table of their own is normalization. But how does Mia find them?",
              "mark": ["mia"], "notes": [["top", "normalization", "sand"]]},
         ]},
        # ================= part 2: functional dependencies show where to cut
        {"part": 1, "title": "Mia writes rules of one form: X decides Y",
         "chips": ["`customer_email → customer_name`", "A promise for all future rows", "One email had two names"],
         "show": BASE, "set": FLAT_SHEET,
         "code": {"title": "mcc_description_conflicts.sql", "lines": cut("mcc_ok",
             "SELECT mcc,",
             "  count(DISTINCT mcc_description)",
             "    AS descriptions",
             "FROM payments_export",
             "GROUP BY mcc",
             "HAVING count(DISTINCT mcc_description) > 1",
             "ORDER BY mcc;")},
         "beats": [
             {"say": "Mia writes rules of one form: X decides Y. Two rows that agree on X also agree on Y.",
              "mark": ["mia"], "notes": [["top", "X → Y", "sand"]]},
             {"say": "In the code, that rule is a functional dependency. One email has one name, and one shop has one category.",
              "mark": ["orders"], "notes": [["left", "email → name", "plain"]]},
             {"say": "She finds each rule from what the columns mean, not from the rows. A rule is a promise about all future rows.",
              "mark": ["mia"]},
             {"say": "Then she tests it on the data. She groups by X and looks for a group with two values of Y.",
              "mark": ["orders"], "line": [0, 1, 2, 3, 4], "move": [[MO, "back", 0, "back"]]},
             {"say": "For category 5732, that group has two descriptions. So the rule holds for what the columns mean, and the data breaks it.",
              "voice": "For category five seven three two, that group has two descriptions. So the rule holds for what the columns mean, and the data breaks it.",
              "mark": ["orders"], "line": [4], "notes": [["left", "5732: 2 descriptions", "danger"]]},
         ]},
        {"part": 1, "title": "The description hangs at the end of a chain",
         "chips": ["Three dependencies, no key on the left", "Three cuts, three tables", "Each read needs a join"],
         "flat": {"svg": CUT},
         "beats": [
             {"say": "Here is the sheet as a table. Its key is `payment_id`, and that key decides each other column.",
              "voice": "Here is the sheet as a table. Its key is payment I D, and that key decides each other column.",
              "hi": ["exp", "exp.payment_id"]},
             {"say": "The trouble comes from three rules whose left side is not a key. The email decides the name of a person.",
              "hi": ["exp.customer_email", "exp.customer_name"]},
             {"say": "The shop decides its category, and the category decides its description.",
              "hi": ["exp.merchant_name", "exp.mcc", "exp.mcc_description"]},
             {"say": "Payment, shop, category, description: a chain. Its far end repeats on each payment of each shop in the category.",
              "hi": ["exp.mcc_description"]},
             {"say": "The cut is mechanical. Move each rule into a table of its own, with its left side as the primary key.",
              "hi": ["cus", "l_cus"]},
             {"say": "Three cuts give customers, merchants and categories. The course schema has them, with numbers as keys in place of names.",
              "hi": ["mer", "cat", "l_mer", "l_cat"]},
         ]},
        {"part": 1, "title": "A key on the category refuses a second spelling",
         "chips": ["`mcc text PRIMARY KEY`", "duplicate key: `(mcc)=(5732)`", "A join on each read"],
         "show": BASE, "set": {"bal": {"total": ""}, "cats": {"lines": ["line", "line", "line", "line"]}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box2",
             "CREATE TABLE export_mcc (mcc text",
             "  PRIMARY KEY, description text NOT NULL);",
             "INSERT INTO export_mcc SELECT DISTINCT",
             "  mcc, mcc_description FROM payments_export;",
             "ERROR:  duplicate key value violates",
             "  unique constraint \"export_mcc_pkey\"",
             "DETAIL:  Key (mcc)=(5732) already exists.")},
         "beats": [
             {"say": "Mia makes a category sheet with the code as its primary key, and copies each category into it.",
              "mark": ["cats"], "line": [0, 1, 2, 3], "move": [[MC, "write", 0]]},
             {"say": "The copy fails. The key refuses a second row for 5732, so the second text has no place to go.",
              "voice": "The copy fails. The key refuses a second row for five seven three two, so the second text has no place to go.",
              "mark": ["cats"], "line": [4, 5, 6], "notes": [["right", "Key (mcc)=(5732)", "mint"]]},
             {"say": "The key is the rule written into the table. Mia picks the true text, fixes the sheet, and loads it again.",
              "mark": ["cats"]},
             {"say": "The normal forms name how far a table went. Third normal form says that no column depends on another column outside the key.",
              "mark": ["orders"], "notes": [["left", "the sheet fails 3NF", "danger"]]},
             {"say": "Boyce-Codd normal form says that the left side of each rule is a candidate key. Aim for it by default.",
              "mark": ["cats"], "notes": [["right", "aim for Boyce-Codd", "mint"]]},
             {"say": "The price is a join each time you read the facts together. Then finance asks for a balance on each card tap.",
              "mark": ["ledger"]},
         ]},
        # ================= part 3: keep a copy on purpose, and measure why
        {"part": 2, "title": "A balance is the sum of its ledger rows",
         "chips": ["`EXPLAIN ANALYZE ... sum(amount_minor)`", "No index: about 44 ms", "A sum on each card tap"],
         "show": BASE, "set": FLAT_SHEET,
         "code": {"title": "psql, the large data set", "lines": cut("box3",
             "\\i /seed/load-big.sql",
             "EXPLAIN ANALYZE SELECT sum(amount_minor)",
             "  FROM ledger_entries WHERE account_id = 42;",
             "CREATE INDEX ledger_acct",
             "  ON ledger_entries (account_id);")},
         "beats": [
             {"say": "Normalization says to store a fact one time and compute the rest. A balance is the sum of the ledger rows of its account.",
              "mark": ["ledger"], "notes": [["left", "balance = sum of rows", "sand"]]},
             {"say": "So in theory, Mia adds up the ledger on each card tap. How much does that sum cost?",
              "mark": ["ledger"], "move": [[ML, "back", 0, "back"]]},
             {"say": "The large data set of the course has 3,398,021 ledger rows. Account 42 has 46 of them.",
              "voice": "The large data set of the course has about three point four million ledger rows. Account forty-two has forty-six of them.",
              "mark": ["ledger"], "line": [0, 1, 2], "set": {"ledger": {"rows": 12}}, "notes": [["left", "account 42: 46 rows", "plain"]]},
             {"say": "With no index on the account, that sum took 43.2 to 45.2 milliseconds, in three runs.",
              "voice": "With no index on the account, that sum took forty-three point two to forty-five point two milliseconds, in three runs.",
              "mark": ["ledger"], "set": {"ledger": {"rows": 12}}, "notes": [["left", "43.2 to 45.2 ms", "danger"]]},
             {"say": "With an index, it took 0.037 to 0.329 milliseconds. So an index fixes the small account.",
              "voice": "With an index, it took zero point zero three seven to zero point three two nine milliseconds. So an index fixes the small account.",
              "mark": ["ledger"], "line": [3, 4], "set": {"ledger": {"rows": 12}}, "notes": [["left", "index: 0.037 to 0.329 ms", "mint"]]},
         ]},
        {"part": 2, "title": "The clearing account reads 750,000 rows each time",
         "chips": ["`accounts.balance_minor`", "Stored: 0.011 to 0.127 ms", "The cost moves to each write"],
         "show": BASE, "set": {"cats": {"lines": FREE}, "bal": {"total": ""}, "ledger": {"rows": 12}},
         "code": {"title": "psql, the large data set", "lines": cut("box3",
             "EXPLAIN ANALYZE SELECT sum(amount_minor)",
             "  FROM ledger_entries",
             "  WHERE account_id = 77501;",
             "EXPLAIN ANALYZE SELECT balance_minor",
             "  FROM accounts WHERE account_id = 77501;")},
         "beats": [
             {"say": "Each deposit passes through the clearing account of the company. It has 750,000 ledger rows.",
              "voice": "Each deposit passes through the clearing account of the company. It has seven hundred fifty thousand ledger rows.",
              "mark": ["ledger"], "line": [0, 1], "notes": [["left", "750,000 rows", "plain"]]},
             {"say": "Make a guess: does the index fix this sum too?",
              "mark": ["ledger"]},
             {"say": "No. With the index, the sum still read 750,000 rows, and it took 28.2 to 42.1 milliseconds.",
              "voice": "No. With the index, the sum still read seven hundred fifty thousand rows, and it took twenty-eight point two to forty-two point one milliseconds.",
              "mark": ["ledger"], "move": [[ML, "heavy", 0, "back"]], "notes": [["left", "28.2 to 42.1 ms", "danger"]]},
             {"say": "A stored balance, read by its primary key, took 0.011 to 0.127 milliseconds. That is three orders of magnitude cheaper.",
              "voice": "A stored balance, read by its primary key, took zero point zero one one to zero point one two seven milliseconds. That is three orders of magnitude cheaper.",
              "mark": ["bal"], "line": [2, 3], "move": [[MB, "back", 0, "back"]],
              "notes": [["right", "0.011 to 0.127 ms", "mint"]]},
             {"say": "So the schema keeps one copy on purpose: `accounts.balance_minor`. A stored value that you can compute is denormalization.",
              "voice": "So the schema keeps one copy on purpose: the balance column of accounts. A stored value that you can compute is denormalization.",
              "mark": ["bal"], "notes": [["right", "denormalization", "sand"]]},
             {"say": "The times change with the load of the computer. The order does not.",
              "mark": ["ledger", "bal"]},
         ]},
        {"part": 2, "title": "A stored copy brings the update anomaly back",
         "chips": ["One transaction for both writes", "Two writes must agree", "A crash between them splits them"],
         "show": BASE, "set": {"cats": {"lines": FREE}, "bal": {"total": ""}},
         "beats": [
             {"say": "The copy moves the cost from the read to each write. Each ledger row now needs two writes that must agree.",
              "mark": ["ledger", "bal"], "move": [[ML, "write", 0], [MB, "write", 300]],
              "notes": [["top", "two writes must agree", "danger"]]},
             {"say": "The best way: write the ledger row and the balance in one transaction. Both commit, or neither does.",
              "mark": ["mia"], "move": [[ML, "write", 0], [MB, "write", 0]], "notes": [["top", "1. one transaction", "mint"]]},
             {"say": "The second way: a trigger in the database updates the balance when a ledger row comes in.",
              "mark": ["bal"], "move": [[MB, "write", 0]], "notes": [["top", "2. a trigger", "plain"]]},
             {"say": "The third way: the app updates the balance after the ledger commit. A crash between the two steps leaves them apart.",
              "mark": ["bal"], "move": [[ML, "write", 0]], "notes": [["top", "3. after the commit", "danger"]]},
             {"say": "And nothing in the database stops a writer that skips a step. So how does Mia find a drift?",
              "mark": ["mia"]},
         ]},
        # ================= part 4: a copy needs a check that handles NULL
        {"part": 3, "title": "A writer skips the balance, and Mia finds it",
         "chips": ["A reconciliation query", "103 and 900 off by 1000 cents", "Nothing stops the writer"],
         "show": BASE, "set": {"cats": {"lines": FREE}, "bal": {"total": "9086"}, "ledger": {"rows": 7}},
         "code": {"title": "psql, on the test Mac", "lines": cut("box4",
             " account_id | balance_minor | ledger",
             "        103 |          9086 |   10086",
             "        112 |             0 |       ∅",
             "        900 |       -860000 | -861000")},
         "beats": [
             {"say": "A repair script posts a deposit of 10.00 to account 103, and takes it from the clearing account 900.",
              "voice": "A repair script posts a deposit of ten dollars to account one hundred three, and takes it from the clearing account nine hundred.",
              "mark": ["ledger"], "set": {"ledger": {"rows": 8}}, "move": [[ML, "write", 0]],
              "notes": [["left", "two new ledger rows", "plain"]]},
             {"say": "The script does not touch the stored balances. Nothing in the database stops it.",
              "mark": ["bal"], "notes": [["right", "balance stays 9086", "danger"]]},
             {"say": "So Mia adds up the ledger again and compares each total with the stored balance. Accountants call it a reconciliation.",
              "mark": ["mia"], "move": [[ML, "back", 0, "back"], [MB, "back", 400, "back"]],
              "notes": [["top", "a reconciliation", "sand"]]},
             {"say": "Accounts 103 and 900 drifted by 1000 cents, in opposite directions.",
              "voice": "Accounts one hundred three and nine hundred drifted by one thousand cents, in opposite directions.",
              "mark": ["bal"], "line": [0, 1, 3], "set": {"ledger": {"rows": 8}}, "notes": [["right", "off by 1000 cents", "mint"]]},
             {"say": "Now look at account 112. Its ledger shows a sealed envelope: NULL.",
              "voice": "Now look at account one hundred twelve. Its ledger shows a sealed envelope: null.",
              "mark": ["ledger"], "line": [2], "notes": [["left", "112: ledger is NULL", "plain"]]},
         ]},
        {"part": 3, "title": "The plain check compares with NULL and stays quiet",
         "chips": ["`coalesce(sum(...), 0)`", "`700 <> NULL` is unknown", "A drift that nobody sees"],
         "show": BASE, "set": {"cats": {"lines": FREE}, "bal": {"total": "700"}},
         "code": {"title": "balance_drift.sql", "lines": cut("drift drift_ok",
             "WHERE a.balance_minor <> (SELECT sum(...",
             "-- sum() over zero rows is NULL, not 0...",
             "coalesce((SELECT sum(e.amount_minor)",
             "  FROM ledger_entries e",
             "  WHERE e.account_id = a.account_id), 0)",
             "  AS ledger",
             "WHERE cached <> ledger")},
         "beats": [
             {"say": "Account 112 has no ledger rows. A sum over no rows is NULL, not 0.",
              "voice": "Account one hundred twelve has no ledger rows. A sum over no rows is null, not zero.",
              "mark": ["ledger"], "set": {"ledger": {"rows": 0}}, "line": [1], "notes": [["left", "no rows: sum is NULL", "plain"]]},
             {"say": "Now picture account 112 with a stored balance of 700, and still no rows. The check compares 700 with NULL.",
              "voice": "Now picture account one hundred twelve with a stored balance of seven hundred, and still no rows. The check compares seven hundred with null.",
              "mark": ["bal"], "set": {"ledger": {"rows": 0}}, "line": [0], "notes": [["right", "balance 700", "plain"]]},
             {"say": "The result is unknown, `WHERE` keeps only true, and the check never reports it. The first check fails quietly.",
              "voice": "The result is unknown, the where clause keeps only true, and the check never reports it. The first check fails quietly.",
              "mark": ["mia"], "set": {"ledger": {"rows": 0}}, "notes": [["top", "700 <> NULL: unknown", "danger"]]},
             {"say": "The fix is `coalesce`: an account with no rows has a ledger of 0. Then 700 is not 0, and the check reports it.",
              "voice": "The fix is coalesce: an account with no rows has a ledger of zero. Then seven hundred is not zero, and the check reports it.",
              "mark": ["bal"], "set": {"ledger": {"rows": 0}}, "line": [2, 3, 4, 5, 6], "notes": [["top", "coalesce: 700 <> 0", "mint"]]},
             {"say": "A copy outside the database, such as a cache in Redis, shares no transaction with the ledger. A check can only find a drift after it happens.",
              "mark": ["bal"], "set": {"ledger": {"rows": 0}}},
             {"say": "Why not refuse a bad write at the door?",
              "mark": ["mia"], "set": {"ledger": {"rows": 0}}},
         ]},
        # ================= part 5: constraints are rules the server checks on every write
        {"part": 4, "title": "Each writer comes through one door",
         "chips": ["`NOT NULL`, `CHECK`, `UNIQUE`", "Five kinds of constraint", "An app check holds only for the app"],
         "show": BASE + ["gate"], "set": FLAT_SHEET,
         "beats": [
             {"say": "A repair script, a person in psql, a second service and a retry all write to the same tables.",
              "voice": "A repair script, a person in P S Q L, a second service and a retry all write to the same tables.",
              "mark": ["orders", "cats"], "move": [[MO, "write", 0], [MC, "write", 500]]},
             {"say": "None of them runs the code of the app. So a check in the app holds only for the app.",
              "mark": ["mia"], "notes": [["top", "app checks: only the app", "danger"]]},
             {"say": "Mia puts each rule at the door. In the code, a rule at the door is a constraint, and the server checks it on each write.",
              "mark": ["gate"], "notes": [["top", "the door: a constraint", "sand"]]},
             {"say": "`NOT NULL` refuses an empty value, and `CHECK` refuses a row when its condition is false.",
              "voice": "Not null refuses an empty value, and check refuses a row when its condition is false.",
              "mark": ["gate"], "notes": [["left", "NOT NULL, CHECK", "plain"]]},
             {"say": "`UNIQUE` refuses a second row with the same values. A primary key is unique and not null, and `REFERENCES` is a foreign key.",
              "voice": "Unique refuses a second row with the same values. A primary key is unique and not null, and references is a foreign key.",
              "mark": ["gate"], "notes": [["right", "UNIQUE, PK, REFERENCES", "plain"]]},
         ]},
        {"part": 4, "title": "CHECK refuses only false, so a NULL fee enters",
         "chips": ["`CHECK (fee_bps BETWEEN 0 AND 1000)`", "2000 refused, NULL stored", "A NULL passes each CHECK"],
         "callout": ["warn", "Rule", "CHECK refuses only false. Put `NOT NULL` next to it."],
         "show": BASE + ["gate"], "set": FLAT_SHEET,
         "code": {"title": "psql, database course", "lines": cut("box5",
             "CREATE TABLE fee_overrides (",
             "  merchant_id bigint REFERENCES merchants,",
             "  fee_bps int CHECK (fee_bps BETWEEN 0...",
             "    ...AND 1000)",
             ");",
             "INSERT INTO fee_overrides",
             "  VALUES (1, NULL), (NULL, 250);",
             "INSERT INTO fee_overrides VALUES (1, 2000);")},
         "beats": [
             {"say": "Mia puts a rule at the door of a fee sheet: a fee from 0 to 1000 basis points.",
              "voice": "Mia puts a rule at the door of a fee sheet: a fee from zero to one thousand basis points.",
              "mark": ["gate"], "line": [0, 1, 2, 3]},
             {"say": "A fee of 2000 comes. The test is false, and the door refuses it.",
              "voice": "A fee of two thousand comes. The test is false, and the door refuses it.",
              "mark": ["gate"], "line": [6], "notes": [["top", "2000: refused", "mint"]]},
             {"say": "Make a guess: what happens to a fee that is NULL?",
              "voice": "Make a guess: what happens to a fee that is null?",
              "mark": ["gate"], "line": [4, 5]},
             {"say": "It walks in. For NULL, the test is unknown, and `CHECK` refuses only false.",
              "voice": "It walks in. For null, the test is unknown, and the check refuses only false.",
              "mark": ["gate"], "set": {"gate": {"state": "open"}}, "line": [4, 5], "notes": [["top", "NULL fee: stored", "danger"]]},
             {"say": "It is the mirror of `WHERE`. A filter keeps only true, and a check refuses only false.",
              "voice": "It is the mirror of the where clause. A filter keeps only true, and a check refuses only false.",
              "mark": ["gate"], "set": {"gate": {"state": "open"}}},
             {"say": "So Mia puts `NOT NULL` next to each `CHECK` whose column must have a value.",
              "voice": "So Mia puts not null next to each check whose column must have a value.",
              "mark": ["gate"], "set": {"gate": {"state": "closed"}}, "notes": [["top", "CHECK and NOT NULL", "mint"]]},
         ]},
        {"part": 4, "title": "Types and foreign keys are rules too",
         "chips": ["`bigint` cents, not `float8`", "Merchant 6 cannot go", "A CHECK sees one row"],
         "show": BASE + ["gate"], "set": FLAT_SHEET,
         "code": {"title": "psql, on the test Mac", "lines": cut("box5",
             "DELETE FROM merchants WHERE merchant_id = 6;",
             "ERROR:  update or delete on table",
             "  \"merchants\" violates foreign key",
             "  constraint \"accounts_merchant_id_fkey\"",
             "DETAIL:  Key (merchant_id)=(6) is still...",
             "  ...referenced from table \"accounts\".")},
         "beats": [
             {"say": "Someone tries to delete merchant 6. The foreign key refuses, because account 306 points to it.",
              "voice": "Someone tries to delete merchant six. The foreign key refuses, because account three hundred six points to it.",
              "mark": ["gate"], "line": [0, 1, 2, 3, 4, 5], "notes": [["top", "306 points to merchant 6", "mint"]]},
             {"say": "Types are rules too. On the test Mac, 0.1 plus 0.2 equals 0.3 gave false in floating point, and true in `numeric`.",
              "voice": "Types are rules too. On the test Mac, zero point one plus zero point two equals zero point three gave false in floating point, and true in numeric.",
              "mark": ["bal"], "notes": [["right", "float8: false", "danger"]]},
             {"say": "So keep money in `bigint` cents.",
              "voice": "So keep money in big int cents.",
              "mark": ["bal"], "notes": [["right", "money: bigint cents", "mint"]]},
             {"say": "Identity values leave gaps: a failed refund insert still used id 7, so the next insert got 8. An id is never a count.",
              "voice": "Identity values leave gaps: a failed refund insert still used id seven, so the next insert got eight. An id is never a count.",
              "mark": ["ledger"], "notes": [["left", "id 7 used, then 8", "plain"]]},
             {"say": "A `CHECK` sees one row, so a rule over many rows needs a trigger or row locks. One such rule: periods that must not overlap.",
              "voice": "A check sees one row, so a rule over many rows needs a trigger or row locks. One such rule: periods that must not overlap.",
              "mark": ["gate"]},
         ]},
        # ================= part 6: time ranges that must not overlap
        {"part": 5, "title": "UNIQUE on the start date stores two June fees",
         "chips": ["`UNIQUE (merchant_id, valid_from)`", "15 June finds 2 fees", "An app check has a race"],
         "show": BASE + ["gate", "fees"], "set": FLAT_SHEET,
         "beats": [
             {"say": "The company charges each shop a fee in basis points, hundredths of a percent. The fee changes over time.",
              "mark": ["fees"], "notes": [["top", "a fee with a period", "plain"]]},
             {"say": "Merchant 1 paid 290 from June 2025 to 1 July 2026, and 250 after it. A payment needs exactly one fee at its instant.",
              "voice": "Merchant one paid two hundred ninety from June twenty twenty-five to the first of July twenty twenty-six, and two hundred fifty after it. A payment needs exactly one fee at its instant.",
              "mark": ["fees"], "notes": [["top", "merchant 1: 290, then 250", "plain"]]},
             {"say": "The first design keys the fee sheet on the shop and the start date. It took January to July and June to September for merchant 6.",
              "voice": "The first design keys the fee sheet on the shop and the start date. It took January to July and June to September for merchant six.",
              "mark": ["fees"], "set": {"fees": {"lines": ["line", "line", "new"]}}, "notes": [["top", "two start dates: accepted", "danger"]]},
             {"say": "A query for 15 June found 2 fees. A unique key compares for equality, and two periods that overlap are not equal.",
              "voice": "A query for the fifteenth of June found two fees. A unique key compares for equality, and two periods that overlap are not equal.",
              "mark": ["fees"], "set": {"fees": {"lines": ["line", ["clash", True], "clash"]}}, "notes": [["top", "15 June: 2 fees", "danger"]]},
             {"say": "A check in the app first has a race. Two sessions check at the same time, both see nothing, and both insert.",
              "mark": ["mia"], "set": {"fees": {"lines": ["line", "clash", "clash"]}}, "move": [[MO, "write", 0], [MC, "write", 0]],
              "notes": [["top", "both see nothing", "danger"]]},
         ]},
        {"part": 5, "title": "A range and a temporal key refuse the overlap",
         "chips": ["`PRIMARY KEY (... WITHOUT OVERLAPS)`", "The overlap fails: `23P01`", "Before 18: `EXCLUDE USING gist`"],
         "show": BASE + ["gate", "fees"], "set": FLAT_SHEET,
         "code": {"title": "psql, database course", "lines": cut("box6 text",
             "INSERT INTO merchant_fee_schedules VALUES",
             "  (6, '[2026-01-01,2026-07-01)', 300);",
             "INSERT INTO merchant_fee_schedules VALUES",
             "  (6, '[2026-06-01,2026-09-01)', 310);",
             "ERROR:  conflicting key value violates",
             "  exclusion constraint",
             "  \"merchant_fee_schedules_pkey\"",
             "PRIMARY KEY (merchant_id, valid_during ...")},
         "beats": [
             {"say": "PostgreSQL stores a period as a range. The start counts, and the end does not: a half-open range.",
              "voice": "Postgres stores a period as a range. The start counts, and the end does not: a half-open range.",
              "mark": ["fees"], "line": [0, 1], "notes": [["top", "[start, end)", "sand"]]},
             {"say": "PostgreSQL 18 adds temporal keys. For each merchant, no two ranges of `valid_during` overlap.",
              "voice": "Postgres eighteen adds temporal keys. For each merchant, no two ranges of valid during overlap.",
              "mark": ["gate"], "line": [7], "notes": [["top", "WITHOUT OVERLAPS", "mint"]]},
             {"say": "Mia inserts June to September for merchant 6 again. The server refuses it, with an exclusion error.",
              "voice": "Mia inserts June to September for merchant six again. The server refuses it, with an exclusion error.",
              "mark": ["fees"], "line": [2, 3, 4, 5, 6],
              "set": {"fees": {"lines": ["line", "line", ["torn", True]], "stamp": True}}, "notes": [["top", "23P01: refused", "mint"]]},
             {"say": "Its index is a GiST index. Before version 18, `EXCLUDE USING gist` with the extension `btree_gist` refused the overlap too.",
              "voice": "Its index is a gist index. Before version eighteen, exclude using gist, with the extension B tree gist, refused the overlap too.",
              "mark": ["fees"], "set": {"fees": {"stamp": True}}, "notes": [["top", "older: EXCLUDE USING gist", "plain"]]},
             {"say": "One difference: the temporal key refused an empty range, and the exclude rule accepted it.",
              "mark": ["fees"], "set": {"fees": {"stamp": True}}},
             {"say": "The fee of a payment is then one lookup. For merchant 4 on 12 March, it returned 280.",
              "voice": "The fee of a payment is then one lookup. For merchant four on the twelfth of March, it returned two hundred eighty.",
              "mark": ["fees"], "set": {"fees": {"stamp": True}}, "move": [[MO, "back", 0, "back"]], "notes": [["top", "merchant 4: 280", "mint"]]},
         ]},
        # ================= the lab and the return
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["Docker, Gradle and psql", "7 of 11 fail, then all pass", "Docker must run"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text",
             "cd labs",
             "./gradlew :sql:test --tests 'sfz.sql.l02.*'",
             "On the test Mac, 7 of the 11 failed.",
             "...sfz/sql/l02/mcc_description_conflicts.sql",
             "...sfz/sql/l02/card_limits.sql",
             "...sfz/sql/l02/balance_drift.sql",
             "A CHECK passes on NULL.",
             "All 11 tests in SchemaDesignTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the `labs` folder, run the tests of this lab with Gradle.",
              "voice": "Now do it on your own computer. From the labs folder, run the tests of this lab with Gradle.",
              "line": [0, 1]},
             {"say": "On the test Mac, 7 of the 11 tests failed at first. Each test rolls back, so your tables vanish after it.",
              "voice": "On the test Mac, seven of the eleven tests failed at first. Each test rolls back, so your tables vanish after it.",
              "line": [2]},
             {"say": "List each category with more than one description. Then write a table of card limits that refuses each bad row.",
              "line": [3, 4]},
             {"say": "A check passes on NULL, so the test with NULL needs not null on all three columns.",
              "voice": "A check passes on null, so the test with null needs not null on all three columns.",
              "line": [6]},
             {"say": "Last, fix the drift check so that it also reports an account with a balance and no ledger rows. Run the tests until all 11 pass.",
              "voice": "Last, fix the drift check so that it also reports an account with a balance and no ledger rows. Run the tests until all eleven pass.",
              "line": [5, 7]},
         ]},
        {"part": 5, "title": "The next night, each fact sits on one row",
         "chips": ["Keys, constraints, a nightly check", "One writer for each copy", "A rule only in the app"],
         "show": BASE + ["gate", "fees"], "set": {"bal": {"total": ""}, "fees": {"stamp": True}},
         "code": {"title": "card_limits.sql, the answer", "lines": cut("limits_ok",
             "card_id bigint NOT NULL REFERENCES cards,",
             "valid_during tstzrange NOT NULL,",
             "daily_limit_minor bigint NOT NULL",
             "CHECK (daily_limit_minor > 0 AND ...",
             "PRIMARY KEY (card_id, valid_during ...")},
         "beats": [
             {"say": "The next night, the bank sheet comes again. Mia loads it, and each fact sits on one row, with a key.",
              "mark": ["cats"], "move": [[MO, "write", 0], [MC, "write", 500]], "notes": [["top", "one fact, one row", "mint"]]},
             {"say": "The one copy kept on purpose, the balance, has one writer and a nightly check that handles NULL.",
              "voice": "The one copy kept on purpose, the balance, has one writer and a nightly check that handles null.",
              "mark": ["bal"]},
             {"say": "Each rule for all writers sits in the table: not null, a check, a foreign key and a temporal key.",
              "mark": ["gate"], "line": [0, 1, 2, 3, 4]},
             {"say": "In your code, look for a rule that lives only in the app, such as check that no period overlaps, then insert.",
              "mark": ["mia"], "notes": [["top", "a rule only in apps?", "sand"]]},
             {"say": "Move it into the table as a constraint. Then each writer meets the same door.",
              "mark": ["gate"], "notes": [["top", "move it to the table", "mint"]]},
         ]},
    ],
}

OK_ING = {"morning", "nothing", "thing", "string", "pending", "setting", "something", "anything",
          # technical names: the clearing account, floating point, the column valid_during, EXCLUDE USING gist
          "clearing", "floating", "during", "using"}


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
    out = ROOT / "content/story/sql-02.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
