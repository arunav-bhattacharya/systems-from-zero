#!/usr/bin/env python3
"""The story video of batch-10, "Warehouses and dimensional models: OLAP and star schemas": writes
content/story/batch-10.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch10_stage.py):
the same finance office, the same analyst and the same objects, and it plays alone.

The plan:
- The place: the finance office of your payments company at quarter end. The shops take card payments at their tills all day.
- The people: Nina, the analyst who keeps a copy of the payments for finance (the warehouse). Only one named person.
- The stake: finance asks what each kind of shop took on weekdays and at weekends. On the payments database the big read competes with the card readers, each analyst writes the weekend logic again, and later a closed report changes by 97% with no error.
- Steps 1 to 4 (part 1, a star): OLTP against OLAP; a separate copy, the warehouse; payment 3 points to one calendar line and one shop line; the fact table, the dimensions and the grain in a UML picture; the star query with two joins, eight rows, 4 to 8 ms, no speed gain, but the weekend flag is a column.
- Steps 5 to 8 (part 2, star, snowflake or one big table): the big table writes the names on each receipt (18 columns, 14.6 MB, 4 to 5 ms); the three designs in a UML picture; the fix of shop 7: 1 row of 500 against 1,958 rows in 9 of 9 row groups; keep the star as the record.
- Steps 9 to 12 (part 3, type 1 or type 2): 50 shops move to HIGH on 4 November; the report of 3 November; type 1 rubs the line out (+97%); type 2 adds a line (the notebook rule), shop 1 has key 2 and key 501; the late payment and the rerun, in the lab code.
- Steps 13 to 15 (part 4, how a warehouse joins a star): the photocopier copies the two small lists (a broadcast join); a sequence diagram: the hash tables give the keys, the keys go to the scan, the box labels skip; 11 of 33 row groups and 47,775 rows, against 33 of 33 and 1,599,756.
- Step 16: how to do it: the lab command, 9 of 9 tests fail, the exercises, the demo command.
- Step 17: the return.
- The first fix that fails: write the shop name and the category on each receipt (one big table). The question reads a little faster, but one fix of shop 7 rewrites receipts in each box. The second wrong fix: rub the old line out (type 1), and a closed report changes by 97%.
- The turn: keep the star as the record, add a new line for a change in the world (type 2), and join each payment to the line that was valid on its day.
- The real thing: StarDemo, ObtDemo, ScdDemo and StarJoinDemo output, the SQL of PaymentsStar.kt (the star query, loadFacts, applyScd2), the UPDATE of type 1 in ScdDemo.kt, the Dynamic Filters of DuckDB, in code panels.
- The cost or the limit: a snowflake pays one more join for each level; a big table copies each description, and a fix rewrites the whole file; a broadcast needs small dimensions, and facts out of date order skip nothing.
- The return: next quarter, the closed report still says the same. In your code, look for the join of the fact load: valid_from <= day AND day < valid_to.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch10_stage import STAGE        # noqa: E402
from flat import seq, uml              # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/batch-10"
LESSON = json.loads((ROOT / "content/lessons/batch-10.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "star": (LAB / "solution/kotlin/sfz/batch/l10/PaymentsStar.kt").read_text(),
    "scd": (LAB / "demo/kotlin/sfz/batch/l10/demo/ScdDemo.kt").read_text(),
    "join": (LAB / "demo/kotlin/sfz/batch/l10/demo/StarJoinDemo.kt").read_text(),
    "box0": _try(0), "box1": _try(1), "box2": _try(2), "box3": _try(3),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))).replace("`", "")
            + "\n" + json.dumps(LESSON["lab"]).replace("`", ""),
}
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


CC, CS, BC, BS = "cc", "cs", "bc", "bs"
CAL4 = ["line", "line", "line", "line"]
BASE = ["nina", "cal", "shops", "box", "groups"]
LAST = ["copier", "cal", "shops", "box", "groups"]
HIDE_C = {CC: "hide", CS: "hide"}
START = {"cal": {"lines": CAL4}, "shops": {"lines": CAL4}, "groups": {"open": [], "skip": []}}
V2 = {"shops": {"lines": ["line", "line", "line", "line", "new"]}}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the tills of the shops (the payments database at work) and a stopwatch for the measured times
things["till"] = {"kind": "Till", "at": [-4, -12], "phone": None, "name": "Card tills"}
things["watch"] = {"kind": "Stopwatch", "at": [12, 4], "phone": None, "name": "Time", "opts": {"value": .3}}

# ---- flat pictures
STAR = uml([
    {"id": "fact", "name": "fact_payment", "x": 400, "y": 345, "role": "context",
     "fields": ["payment_id (grain: one payment)", "date_key", "merchant_key", "status", "amount_cents"]},
    {"id": "date", "name": "dim_date", "x": 140, "y": 85,
     "fields": ["date_key (20261104)", "day_name", "is_weekend", "quarter"]},
    {"id": "shop", "name": "dim_merchant", "x": 660, "y": 85,
     "fields": ["merchant_key (483)", "merchant_id (482)", "category", "risk_tier"]},
], [
    {"id": "l_date", "from": "fact", "to": "date", "kind": "uses", "label": "date_key"},
    {"id": "l_shop", "from": "fact", "to": "shop", "kind": "uses", "label": "merchant_key"},
], label="A star: the fact table fact_payment in the middle, with one key to dim_date and one key to dim_merchant")

DESIGNS = uml([
    {"id": "fact", "name": "fact_payment", "x": 150, "y": 110, "role": "context",
     "fields": ["date_key", "merchant_key", "amount_cents"]},
    {"id": "shop", "name": "dim_merchant", "x": 150, "y": 330,
     "fields": ["merchant_key", "mcc"]},
    {"id": "cat", "name": "dim_category", "x": 430, "y": 330,
     "fields": ["mcc", "category"]},
    {"id": "obt", "name": "one big table", "x": 630, "y": 120,
     "fields": ["payment_id", "amount_cents", "merchant_name", "category", "risk_tier", "day_name", "is_weekend",
                "... 18 columns"]},
], [
    {"id": "l_shop", "from": "fact", "to": "shop", "kind": "uses", "label": "join 1"},
    {"id": "l_cat", "from": "shop", "to": "cat", "kind": "uses", "label": "join 2"},
], label="A snowflake splits the shop list into dim_merchant and dim_category; one big table copies each column onto each payment")

PARTIES = ["Fact scan", "Hash join", "dim_date", "dim_merchant"]
SEQ_JOIN = seq(PARTIES, [
    {"from": "dim_date", "to": "Hash join", "label": "2 weekend days"},
    {"from": "dim_merchant", "to": "Hash join", "label": "50 HIGH shops"},
    {"from": "Hash join", "to": "Fact scan", "label": "date_key IN (2 keys)"},
    {"from": "Hash join", "to": "Fact scan", "label": "merchant_key IN (50)"},
    {"from": "Fact scan", "to": "Fact scan", "label": "skip 22 groups"},
    {"from": "Fact scan", "to": "Hash join", "label": "47,775 rows", "kind": "reply"},
], label="A star join: the hash tables of the two dimensions give the keys, the keys go to the fact scan, and the scan skips row groups")

STORY = {
    "slug": "batch-10", "lesson": "batch-10", "section": 0,
    "title": "Receipts, two lists and a notebook rule: the star schema",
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
        # ================= part 1: a star, one fact table and small dimensions
        {"part": 0, "title": "Finance asks a big question at quarter end",
         "chips": ["Three tables of the payments database", "One read of all the payments", "The read slows the card tills"],
         "show": ["nina", "box", "till"], "set": START, "links": {CC: "hide", CS: "hide", BC: "hide", BS: "hide"},
         "code": {"title": "Output of StarDemo", "lines": cut("run_StarDemo.1",
             "table                rows  columns",
             "raw_payments    1,000,000        7",
             "raw_merchants         500        5",
             "raw_mcc                20        2")},
         "beats": [
             {"say": "It is quarter end at your payments company. All day, the shops take card payments at their tills.",
              "mark": ["till"], "notes": [["top", "quarter end", "sand"]]},
             {"say": "Nina is the analyst. Finance asks her: what did each kind of shop take on weekdays and at weekends?",
              "mark": ["nina"], "notes": [["top", "weekdays or weekends?", "sand"]]},
             {"say": "The payments database has 1,000,000 payments, 500 shops and 20 category names, in three tables.",
              "voice": "The payments database has one million payments, five hundred shops and twenty category names, in three tables.",
              "mark": ["box"], "line": [1, 2, 3]},
             {"say": "That database finds a few rows by key, thousands of times a second. This work is OLTP, online transaction processing.",
              "voice": "That database finds a few rows by key, thousands of times a second. This work is O L T P, online transaction processing.",
              "mark": ["till"], "notes": [["left", "OLTP: few rows, often", "plain"]]},
             {"say": "Finance asks the other kind, OLAP, online analytical processing. It reads millions of rows for a few questions a day.",
              "voice": "Finance asks the other kind, O L A P, online analytical processing. It reads millions of rows for a few questions a day.",
              "mark": ["box"], "notes": [["left", "OLTP: few rows, often", "plain"], ["right", "OLAP: many rows, rarely", "plain"]]},
             {"say": "On the payments database, that big read slows the card tills. And each analyst writes the weekend logic again.",
              "mark": ["till"], "notes": [["top", "OLAP on the OLTP database", "danger"]]},
         ]},
        {"part": 0, "title": "Payment 3 points to one day and one shop",
         "chips": ["A separate copy: the warehouse", "A receipt holds two keys and an amount", "Keys, not names"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of StarDemo", "lines": cut("run_StarDemo.1",
             "payment_id=3 date_key=20261104",
             "merchant_key=483 card_country=US",
             "day=2026-11-04 day_name=Wednesday",
             "is_weekend=false quarter=4",
             "merchant_id=482 name='Merchant 482'",
             "category=Groceries risk_tier=LOW")},
         "beats": [
             {"say": "So Nina keeps a separate copy for these questions. In the code, that copy is a data warehouse.",
              "mark": ["nina"], "notes": [["top", "a copy: the warehouse", "sand"]]},
             {"say": "Her copy has three things: a shoebox of receipts, a calendar and a shop list.",
              "mark": ["box"]},
             {"say": "Payment 3 holds only a date key, a shop key and an amount.",
              "voice": "Payment three holds only a date key, a shop key and an amount.",
              "mark": ["box"], "line": [0, 1]},
             {"say": "Its date key points to one line of the calendar: the fourth of November, a Wednesday, not a weekend.",
              "mark": ["cal"], "line": [2, 3], "move": [[BC, "req", 0]],
              "set": {"cal": {"lines": ["line", ["new", True], "line", "line"]}},
              "notes": [["top", "20261104: Wednesday", "plain"]]},
             {"say": "Its shop key, 483, points to one line of the shop list. It is shop 482, a grocery shop.",
              "voice": "Its shop key, four hundred eighty-three, points to one line of the shop list. It is shop four hundred eighty-two, a grocery shop.",
              "mark": ["shops"], "line": [4, 5], "move": [[BS, "req", 0]],
              "set": {"shops": {"lines": ["line", "line", ["new", True], "line"]}},
              "notes": [["top", "key 483: shop 482, Groceries", "plain"]]},
         ]},
        {"part": 0, "title": "One fact table, two small dimensions: a star",
         "chips": ["`fact_payment`, `dim_date`, `dim_merchant`", "One row per payment: the grain", "Each answer is one join away"],
         "show": BASE, "set": START, "links": HIDE_C,
         "flat": {"svg": STAR},
         "beats": [
             {"say": "In the code, the receipts are the fact table, `fact_payment`. It has one row for each payment.",
              "voice": "In the code, the receipts are the fact table, fact payment. It has one row for each payment.",
              "hi": ["fact"]},
             {"say": "One row is one payment. That rule is the grain of the fact table.",
              "hi": ["fact.payment_id"]},
             {"say": "The calendar is `dim_date`, one row for each day, with a weekend flag and the quarter.",
              "voice": "The calendar is dim date, one row for each day, with a weekend flag and the quarter.",
              "hi": ["date", "l_date"]},
             {"say": "The shop list is `dim_merchant`, one row for each shop, with the category name copied in.",
              "voice": "The shop list is dim merchant, one row for each shop, with the category name copied in.",
              "hi": ["shop", "l_shop"]},
             {"say": "The small tables are dimensions. The Kimball Group calls this shape a star schema.",
              "hi": ["fact", "date", "shop"]},
         ]},
        {"part": 0, "title": "The star gives the same eight rows",
         "chips": ["Two joins, a filter, a group by", "Eight rows, the same answer", "No gain in speed here"],
         "show": BASE + ["watch"], "set": START, "links": HIDE_C,
         "code": {"title": "PaymentsStar.kt", "lines": cut("star",
             "SELECT m.category, d.is_weekend, count(*),",
             "FROM fact_payment f",
             "JOIN dim_date d ON d.date_key = f.date_key",
             "JOIN dim_merchant m ON",
             "  m.merchant_key = f.merchant_key",
             "WHERE f.status = 'CAPTURED'",
             "GROUP BY m.category, d.is_weekend")},
         "beats": [
             {"say": "Here is the question of finance on the star. It joins each receipt to its day and to its shop.",
              "mark": ["box"], "line": [1, 2, 3, 4], "move": [[BC, "req", 0], [BS, "req", 300]]},
             {"say": "Then it keeps the captured payments and groups them by category and by the weekend flag.",
              "mark": ["box"], "line": [5, 6]},
             {"say": "Make a guess: is the star faster than the tables of the payments database?",
              "mark": ["watch"]},
             {"say": "No. The star gave the same eight rows, and both ways took 4 to 8 ms.",
              "voice": "No. The star gave the same eight rows, and both ways took four to eight milliseconds.",
              "mark": ["watch"], "notes": [["top", "8 rows in 4-8 ms", "mint"]]},
             {"say": "The gain is different: the weekend flag and the category are columns that you read, not logic that you write.",
              "mark": ["cal", "shops"], "line": [0]},
             {"say": "So why not write the shop name and the category on each receipt, and skip the joins?",
              "mark": ["nina"]},
         ]},
        # ================= part 2: star, snowflake or one big table
        {"part": 1, "title": "One big table reads a little faster",
         "chips": ["An 18-column big table in Parquet", "4 to 5 ms against 5 to 9 ms", "It copies each description"],
         "show": BASE + ["watch"], "set": START, "links": HIDE_C,
         "code": {"title": "Output of ObtDemo", "lines": cut("run_ObtDemo.1",
             "on disk: star 10.8 MB",
             "one big table 14.6 MB",
             "one big table: 18 columns; the fact table: 7",
             "star with 2 joins 5 ms, one big table 4 ms")},
         "beats": [
             {"say": "Nina tries a first fix. She writes the shop name and the category on each receipt.",
              "mark": ["box"], "notes": [["top", "first fix: names everywhere", "plain"]]},
             {"say": "In the code, this design is one big table. It copies each dimension column onto each fact row.",
              "mark": ["groups"], "notes": [["top", "one big table: OBT", "sand"]]},
             {"say": "The big table has 18 columns, and the fact table has 7. On disk, it took 14.6 MB, against 10.8 MB.",
              "voice": "The big table has eighteen columns, and the fact table has seven. On disk, it took fourteen point six megabytes, against ten point eight.",
              "mark": ["groups"], "line": [0, 1, 2]},
             {"say": "Parquet compresses the repeats well, because each copied column has at most 500 values.",
              "voice": "Parquet compresses the repeats well, because each copied column has at most five hundred values.",
              "mark": ["groups"]},
             {"say": "The same question took 4 to 5 ms on the big table, and 5 to 9 ms on the star.",
              "voice": "The same question took four to five milliseconds on the big table, and five to nine milliseconds on the star.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": .25}},
              "notes": [["top", "big table: 4-5 ms", "mint"]]},
         ]},
        {"part": 1, "title": "Three designs keep the same descriptions",
         "chips": ["Star, snowflake, one big table", "The joins come early or late", "More levels, more joins"],
         "show": BASE, "set": START, "links": HIDE_C,
         "flat": {"svg": DESIGNS},
         "beats": [
             {"say": "Three designs store the same shop descriptions. They differ in when the joins happen.",
              "hi": ["fact", "shop", "cat", "obt"]},
             {"say": "A snowflake splits the shop list again. `dim_merchant` keeps the category code, and `dim_category` names it.",
              "voice": "A snowflake splits the shop list again. Dim merchant keeps the category code, and dim category names it.",
              "hi": ["shop", "cat", "l_cat"]},
             {"say": "Each name is stored one time. But each question pays one more join for each level.",
              "hi": ["l_shop", "l_cat"]},
             {"say": "One big table does the joins one time, when the engine writes the table.",
              "hi": ["obt"]},
             {"say": "Now make a guess: shop 7 has a wrong category. How much of each design must change?",
              "voice": "Now make a guess: shop seven has a wrong category. How much of each design must change?",
              "hi": ["obt.category"]},
         ]},
        {"part": 1, "title": "A fix of shop 7 touches every box",
         "chips": ["Fix the category of shop 7", "1 row of 500, or 1,958 rows", "All 9 row groups rewritten"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of ObtDemo", "lines": cut("run_ObtDemo.1",
             "fix merchant 7's category:",
             "star rewrites 1 row of dim_merchant",
             "(500 rows);",
             "one big table rewrites 1958 rows",
             "of merchant 7,",
             "spread over 9 of its 9 row groups")},
         "beats": [
             {"say": "In the star, the fix changes one line of the shop list: 1 row of 500.",
              "voice": "In the star, the fix changes one line of the shop list: one row of five hundred.",
              "mark": ["shops"], "line": [0, 1, 2], "set": {"shops": {"lines": ["line", ["new", True], "line", "line"]}},
              "notes": [["top", "star: 1 row of 500", "mint"]]},
             {"say": "In the big table, the fix touches 1,958 receipts of shop 7.",
              "voice": "In the big table, the fix touches one thousand nine hundred fifty-eight receipts of shop seven.",
              "mark": ["groups"], "line": [3, 4]},
             {"say": "The boxes are the row groups of the Parquet file. Each label gives the first and the last value inside.",
              "mark": ["groups"], "notes": [["top", "box label: min and max", "sand"]]},
             {"say": "The table is in date order, and shop 7 takes payments each day. So no label can rule out a box.",
              "voice": "The table is in date order, and shop seven takes payments each day. So no label can rule out a box.",
              "mark": ["groups"], "line": [5], "set": {"groups": {"open": [0, 1, 2, 3]}},
              "notes": [["top", "9 of 9 groups touched", "danger"]]},
             {"say": "In practice, the fix rewrites the whole file.",
              "mark": ["groups"], "set": {"groups": {"open": [0, 1, 2, 3]}}},
         ]},
        {"part": 1, "title": "Keep the star as the record",
         "chips": ["The star is the record", "Build the big table from it", "A copy that you build again"],
         "show": BASE, "set": START, "links": HIDE_C,
         "beats": [
             {"say": "Payments are history. A captured payment stays what it was.",
              "mark": ["box"]},
             {"say": "Descriptions of shops change, and some were wrong from the start. The star changes them in one place.",
              "mark": ["shops"], "notes": [["top", "one place for each change", "mint"]]},
             {"say": "So Nina keeps the star as the record. A dashboard can still get a big table, built each night from the star.",
              "mark": ["nina"], "notes": [["top", "big table: a nightly copy", "plain"]]},
             {"say": "But some changes are not mistakes. What if a shop really moves to a different risk tier?",
              "mark": ["shops"]},
         ]},
        # ================= part 3: type 1 or type 2
        {"part": 2, "title": "Fifty shops move to the high-risk tier",
         "chips": ["A slowly changing dimension", "50 shops to HIGH on 4 November", "Which tier for old payments?"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of ScdDemo", "lines": cut("run_ScdDemo.1",
             "before the change: 34 LOW, 16 MEDIUM",
             "HIGH-risk captured volume on 1 to 3 November",
             "what the report said on 3 November:",
             "    2,188,311,890 cents")},
         "beats": [
             {"say": "On the third of November, Nina closed the report for the high-risk tier.",
              "mark": ["nina"], "line": [1, 2, 3],
              "notes": [["top", "3 November: 2,188,311,890 cents", "plain"]]},
             {"say": "On the fourth of November, fifty shops move to the high-risk tier: thirty-four from low and sixteen from medium.",
              "mark": ["shops"], "line": [0], "notes": [["top", "34 LOW and 16 MEDIUM", "plain"]]},
             {"say": "Must the old payments of those shops count under the old tier or the new one?",
              "mark": ["box"]},
             {"say": "Kimball calls such a table a slowly changing dimension, and gives the answers numbers.",
              "mark": ["shops"], "notes": [["top", "a slowly changing dimension", "sand"]]},
         ]},
        {"part": 2, "title": "Type 1 rubs out a line; closed totals change",
         "chips": ["Type 1: `UPDATE` the row", "+97% for closed days", "History is gone"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "ScdDemo.kt and its output", "lines": cut("scd run_ScdDemo.1",
             "UPDATE dim_merchant_t1",
             "SET risk_tier = 'HIGH'",
             "WHERE merchant_id IN ...",
             "type 1, asked again after the change:",
             "4,309,588,510 cents (+97%)")},
         "beats": [
             {"say": "Type 1 rubs the old line out and writes the new tier. The shop list keeps one line for each shop.",
              "voice": "Type one rubs the old line out and writes the new tier. The shop list keeps one line for each shop.",
              "mark": ["shops"], "line": [0, 1, 2], "set": {"shops": {"lines": ["line", ["clash", True], "line", "line"]}}},
             {"say": "Make a guess: what does the closed report say now?",
              "mark": ["nina"]},
             {"say": "Asked again, the closed report said 97% more, for days that were already over.",
              "voice": "Asked again, the closed report said ninety-seven percent more, for days that were already over.",
              "mark": ["box"], "line": [3, 4], "move": [[BS, "req", 0]],
              "set": {"shops": {"lines": ["line", ["clash", True], "line", "line"]}},
              "notes": [["top", "type 1: +97%", "danger"]]},
             {"say": "The old payments of the fifty shops moved into the high tier with them. No query gave an error.",
              "mark": ["shops"], "set": {"shops": {"lines": ["line", ["clash", True], "line", "line"]}}},
             {"say": "Kimball says that type 1 destroys history. It is right only for a correction, such as a misspelled name.",
              "voice": "Kimball says that type one destroys history. It is right only for a correction, such as a misspelled name.",
              "mark": ["shops"], "set": {"shops": {"lines": ["line", ["clash", True], "line", "line"]}},
              "notes": [["top", "type 1: for corrections only", "plain"]]},
         ]},
        {"part": 2, "title": "Type 2 adds a line and keeps the old",
         "chips": ["Type 2: a new version row", "Shop 1: key 2 and key 501", "The same total, to the cent"],
         "show": BASE, "set": START, "links": HIDE_C,
         "code": {"title": "Output of ScdDemo", "lines": cut("run_ScdDemo.1",
             "merchant 1 in the type 2 dimension:",
             "merchant_key=2    risk_tier=LOW",
             "  valid 2026-11-01 to 2026-11-04,",
             "merchant_key=501  risk_tier=HIGH",
             "  valid 2026-11-04 to 9999-12-31,",
             "type 2, asked again after the change:",
             "    2,188,311,890 cents")},
         "beats": [
             {"say": "Type 2 keeps the notebook rule: nobody rubs a line out. The shop list gets a new line with a date.",
              "voice": "Type two keeps the notebook rule: nobody rubs a line out. The shop list gets a new line with a date.",
              "mark": ["shops"], "set": {"shops": {"lines": ["line", "line", "line", "line", ["new", True]]}},
              "notes": [["top", "type 2: add a version", "sand"]]},
             {"say": "Shop 1 now has two lines. Key 2 says low, and it is valid until the fourth of November.",
              "voice": "Shop one now has two lines. Key two says low, and it is valid until the fourth of November.",
              "mark": ["shops"], "line": [0, 1, 2], "set": V2},
             {"say": "Key 501 says high, and it is valid from the fourth of November. The shop number stays the same.",
              "voice": "Key five hundred one says high, and it is valid from the fourth of November. The shop number stays the same.",
              "mark": ["shops"], "line": [3, 4], "set": V2,
              "notes": [["top", "shop 1: two keys", "plain"]]},
             {"say": "Each receipt keeps the key that was valid on its day. So the old receipts still point at the low line.",
              "mark": ["box"], "set": V2, "move": [[BS, "req", 0]]},
             {"say": "Asked again, the closed report said the same total, to the cent.",
              "mark": ["nina"], "line": [5, 6], "set": V2, "notes": [["top", "type 2: the same total", "mint"]]},
         ]},
        {"part": 2, "title": "A late payment and a rerun fail silently",
         "chips": ["Join on the day of the payment", "A rerun adds no third version", "Both fail with no error"],
         "show": BASE, "set": dict(START, **V2), "links": HIDE_C,
         "code": {"title": "PaymentsStar.kt", "lines": cut("star",
             "JOIN dim_merchant m",
             "  ON m.merchant_id = p.merchant_id",
             "  AND m.valid_from <=",
             "    CAST(p.created_at AS DATE)",
             "  AND CAST(p.created_at AS DATE)",
             "    < m.valid_to",
             "if (current.second == ch.riskTier",
             "  && current.third == ch.mcc) continue")},
         "beats": [
             {"say": "Two details keep type 2 correct. First, a payment of the third of November can arrive on the sixth.",
              "voice": "Two details keep type two correct. First, a payment of the third of November can arrive on the sixth.",
              "mark": ["box"]},
             {"say": "The fact load must find the version valid on the day of the payment, not the current one.",
              "mark": ["shops"], "line": [0, 1, 2, 3, 4, 5], "move": [[BS, "req", 0]]},
             {"say": "Second, a batch job can run again after a failure. The same change, applied two times, must not make a third version.",
              "mark": ["shops"], "line": [6, 7], "notes": [["top", "a rerun: no third version", "plain"]]},
             {"say": "Both mistakes fail with no error: each query runs, and the totals are wrong. The tests of the lab check both.",
              "mark": ["nina"], "notes": [["top", "wrong totals, no error", "danger"]]},
             {"say": "Now the warehouse has four million receipts. How does it join them to the two lists fast?",
              "mark": ["box"]},
         ]},
        # ================= part 4: how a warehouse joins a star
        {"part": 3, "title": "Each machine gets a copy of the small lists",
         "chips": ["A broadcast hash join", "Weekends and high-risk shops", "The receipts stay where they are"],
         "show": LAST, "set": dict(START, **V2),
         "code": {"title": "StarJoinDemo.kt", "lines": cut("join",
             "SELECT sum(f.amount_cents)",
             "FROM fact_payment f",
             "JOIN dim_date d ON d.date_key = f.date_key",
             "JOIN dim_merchant m ON ...",
             "WHERE d.is_weekend AND m.risk_tier = 'HIGH'",
             "  AND f.status = 'CAPTURED'")},
         "beats": [
             {"say": "Finance asks one more question: the captured weekend volume of the high-risk shops.",
              "mark": ["box"], "line": [0, 4, 5]},
             {"say": "A star question has one shape. Filters go on the small lists, and sums go over the huge fact table.",
              "mark": ["cal", "shops"], "line": [2, 3]},
             {"say": "The engine copies the two small lists to each machine, and the receipts stay where they are.",
              "mark": ["copier"], "set": {"copier": {"sheets": 2}},
              "move": [[CC, "msg", 0], [CS, "msg", 300]]},
             {"say": "In the code, the copier is a broadcast hash join. Each copy becomes a hash table in memory.",
              "mark": ["copier"], "set": {"copier": {"sheets": 2}},
              "notes": [["top", "photocopy: a broadcast join", "sand"]]},
             {"say": "From the copies, the engine knows each key that can match: two weekend days and fifty shops.",
              "mark": ["cal", "shops"], "set": {"copier": {"sheets": 2}},
              "move": [[BC, "back", 0, "back"], [BS, "back", 300, "back"]],
              "notes": [["top", "2 days and 50 shops", "plain"]]},
         ]},
        {"part": 3, "title": "The join hands its keys to the scan",
         "chips": ["Hash tables first, then the scan", "A filter made while the query runs", "Min and max skip row groups"],
         "show": LAST, "set": dict(START, **V2),
         "flat": {"svg": SEQ_JOIN},
         "beats": [
             {"say": "First, the join builds a hash table from the filtered calendar: two weekend days.",
              "n": 1, "hi": ["m0"]},
             {"say": "Then it builds a hash table from the filtered shop list: fifty high-risk shops.",
              "n": 2, "hi": ["m1"]},
             {"say": "Now the join gives the two date keys to the scan of the fact table, as a filter.",
              "n": 3, "hi": ["m2"]},
             {"say": "It gives the fifty shop keys too. The engine makes this filter while the query runs.",
              "n": 4, "hi": ["m3"]},
             {"say": "The scan reads the minimum and maximum of each row group, and skips each group with no weekend date.",
              "n": 5, "hi": ["m4"]},
             {"say": "Only the rows that can match go to the join.",
              "n": 6, "hi": ["m5"]},
         ]},
        {"part": 3, "title": "The scan reads 11 of 33 row groups",
         "chips": ["`Dynamic Filters` on the fact scan", "11 of 33 groups, 47,775 rows", "Facts out of date order skip nothing"],
         "show": LAST, "set": dict(START, **V2),
         "code": {"title": "Output of StarJoinDemo", "lines": cut("run_StarJoinDemo.1",
             "Dynamic Filters:",
             "(date_key IN (20261101, 20261107))",
             "Row Groups Scanned: 11 / 33",
             "47,775 rows",
             "with join_filter_pushdown switched off",
             "Row Groups Scanned: 33 / 33",
             "1,599,756 rows")},
         "beats": [
             {"say": "The demo stores four million payments in date order, in thirty-three row groups. Make a guess: how many does the scan read?",
              "mark": ["groups"], "set": {"copier": {"sheets": 2}}},
             {"say": "With the join filter on, the scan read eleven of thirty-three row groups. It passed forty-seven thousand seven hundred seventy-five rows.",
              "mark": ["groups"], "line": [0, 1, 2, 3], "set": {"copier": {"sheets": 2}, "groups": {"open": [0, 3], "skip": [1, 2]}},
              "notes": [["top", "on: 11 of 33 groups", "mint"]]},
             {"say": "With the filter off, it read all thirty-three, and passed one million five hundred ninety-nine thousand seven hundred fifty-six rows.",
              "mark": ["groups"], "line": [4, 5, 6], "set": {"copier": {"sheets": 2}, "groups": {"open": [0, 1, 2, 3], "skip": []}},
              "notes": [["top", "off: 33 of 33 groups", "danger"]]},
             {"say": "Both ways, the answer was the same number of cents. Spark has a step of the same kind: dynamic partition pruning.",
              "mark": ["box"], "set": {"copier": {"sheets": 2}, "groups": {"open": [0, 3], "skip": [1, 2]}}},
             {"say": "Keep the lists small, so that a copy is cheap. Store the facts sorted by date, or no label rules out a box.",
              "mark": ["groups"], "set": {"copier": {"sheets": 2}, "groups": {"open": [0, 3], "skip": [1, 2]}},
              "notes": [["top", "small lists, sorted facts", "plain"]]},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :bigdata:test`", "9 tests fail, then pass", "A rerun that adds a version"],
         "show": BASE, "set": dict(START, **V2), "links": HIDE_C,
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text box3 run_stubtest",
             "./gradlew :bigdata:test --tests 'sfz.batch.l10.*'",
             "9 tests completed, 9 failed",
             "",
             "Write loadFacts: use the shop version valid on the day",
             "Write applyScd2 and volumeByTier.",
             "",
             "./gradlew :bigdata:test --tests 'sfz.batch.l10.*'",
             "All 9 tests in StarSchemaTest and Scd2Test pass.",
             "",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l10.demo.StarJoinDemoKt",
             "Row Groups Scanned: 11 / 33")}},
         "beats": [
             {"say": "From the labs folder, run the tests of the lab with Gradle. On the test Mac, all nine tests failed.",
              "line": [0, 1]},
             {"say": "Then write the exercises of `PaymentsStar.kt`. The fact load must use the shop version valid on the day of the payment.",
              "voice": "Then write the exercises of payments star dot K T. The fact load must use the shop version valid on the day of the payment.",
              "line": [3, 4]},
             {"say": "A change sent two times must not add a third version. Run the tests again, until all nine pass.",
              "line": [6, 7]},
             {"say": "Last, run `StarJoinDemo` with the demo task, and read how many row groups the scan read.",
              "voice": "Last, run star join demo with the demo task, and read how many row groups the scan read.",
              "line": [9, 10, 11]},
         ]},
        {"part": 3, "title": "Next quarter, the closed report still agrees",
         "chips": ["A star, with type 2 shops", "Join on the day of the payment", "A load with the current version"],
         "show": BASE, "set": dict(START, **V2), "links": HIDE_C,
         "code": {"title": "The join of a fact load", "lines": cut("text",
             "valid_from <= day AND day < valid_to")},
         "beats": [
             {"say": "Next quarter, finance asks for the closed report again. It says the same total, to the cent.",
              "mark": ["nina"], "notes": [["top", "the closed report agrees", "mint"]]},
             {"say": "The receipts hold keys, and the calendar and the shop list hold the names. Nobody rubs a line out.",
              "mark": ["box"], "move": [[BC, "req", 0], [BS, "req", 300]]},
             {"say": "In your code, look for the join of the fact load. Does it find the shop version valid on the day of the payment?",
              "mark": ["shops"], "line": [0], "notes": [["top", "which version on that day?", "sand"]]},
             {"say": "If it takes the current version, a late payment gets the new tier, and a closed report changes.",
              "mark": ["shops"], "notes": [["top", "current version: wrong history", "danger"]]},
         ]},
    ],
}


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
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"thing", "things", "nothing", "string", "processing", "changing", "pruning"}:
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
                elif k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-10.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
