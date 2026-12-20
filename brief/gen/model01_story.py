#!/usr/bin/env python3
"""The story video of model-01, "Why other data models exist: Bigtable, Dynamo and the families": writes
content/story/model-01.json (rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/model01_stage.py):
the same supermarket, the same people and the same objects, and it plays alone.

The plan:
- The place: your supermarket, run from one price list with the same columns on each line (a table of 1,000,000 rows). Four aisles stand around it; in the code, each aisle is one partition, on its own server.
- The people: Anna keeps the price list and the rules of the delivery door. Ben reads the records at the till. A shopper with a cart comes in for the Dynamo part.
- The stake: a changed column rewrites each line (2.0 to 2.5 s, against 0.44 ms for a new one), one screen needs three tables, and the shop outgrows one machine.
- Steps 1 to 4 (part 1): the price list as a table; three timed changes and the new file number; locality and size; the four aisles as servers.
- Steps 5 to 7 (part 2): an open door takes three shapes; Ben's displayName prints <no name>; a $jsonSchema validator, the three levels, constraint names M-0077.
- Steps 8 to 11 (part 3): an aisle in order is a sorted row key; the range read returns 3 rows of 6; text order needs padded numbers; tablets, the data model, single-row atomicity, a dead server stops writes.
- Steps 12 to 16 (part 4): the picture breaks at copies; mod 4 against a ring; pay-81723 on E, A, B; R + W > N; a sequence diagram of the sloppy quorum and the hint; conflicts; DynamoDB is not Dynamo.
- Steps 17 to 21 (part 5): the four families; four needs and their keys; two wrong claims and where tables still win; how to do it (the MiniBigtable lab); the return.
- The first fix that fails: a store that checks nothing at the door. The schema does not go away: it moves into each reader, and the record with Name prints <no name>.
- The turn: put the check back at the door, and put the question at the start of the key, so that one shop's day is one walk down one aisle. For failures, keep each key on three aisles of a ring, with a hint for a dead one.
- The real thing: the psql times and file numbers, the mongosh validator and its errors, SortedRowsDemo, PreferenceListDemo and MiniBigtable, in code panels.
- The cost or the limit: one server for each range (a dead one stops writes); conflicts between copies (a deleted item can come back); each family asks for the questions before the key.
- The return: Anna keeps the table for reports and new questions, and Ben's question starts the key. In your code, look for the list of questions, and check that each one starts with the key.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from model01_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

LAB = ROOT / "labs/nosql/src"
RUN = Path("/private/tmp/claude-501/s/683815132202/scratchpad/w-model-01")
RUN2 = Path("/private/tmp/claude-501/s/381706443992/scratchpad/sv-model01")
LESSON = json.loads((ROOT / "content/lessons/model-01.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "mini": (LAB / "solution/kotlin/sfz/model/l01/MiniBigtable.kt").read_text(),
    "sorted": (LAB / "demo/kotlin/sfz/model/l01/demo/SortedRowsDemo.kt").read_text(),
    "pref": (LAB / "demo/kotlin/sfz/model/l01/demo/PreferenceListDemo.kt").read_text(),
    "schema": (LAB / "demo/kotlin/sfz/model/l01/demo/SchemaOnReadDemo.kt").read_text(),
    "box0": _try_text(0), "box1": _try_text(1), "box2": _try_text(2), "box3": _try_text(3), "box4": _try_text(4),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])).replace("`", "") + "\n" + json.dumps(LESSON["lab"]),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for d in (RUN, RUN2):
    if d.exists():
        for f in d.glob("*.txt"):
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


E_A, A_B, B_D, D_E, DOOR, TILL = "ea", "ab", "bd", "de", "door", "till"
BASE = ["list", "e", "a", "b", "d", "anna", "ben", "door", "watch"]
RING_OFF = {E_A: "hide", A_B: "hide", B_D: "hide", D_E: "hide"}
RING_ON = {E_A: "solid", A_B: "solid", B_D: "solid", D_E: "solid"}
OPEN = {"door": {"state": "open"}, "watch": {"value": 0.1}}
SHUT = {"door": {"state": "closed"}, "watch": {"value": 0.1}}

things = json.loads(json.dumps(STAGE["things"]))
# the video frame is wider than the scene of the page: the aisles stand one cell further out, so that the name of the
# price list stays clear of aisle E
for k, at in {"e": [-7, 7], "a": [7, 7], "b": [7, -7], "d": [-7, -7], "ben": [7, -12], "door": [12, -7],
              "anna": [-11, -11], "watch": [11, 11]}.items():
    things[k]["at"] = at
# deeper steps: the shopper with a cart, for the shop that Dynamo was built for
things["cart"] = {"kind": "Shopper", "at": [1, 14], "phone": None, "name": "Cart", "tag": "over",
                  "opts": {"shirt": "orange", "skin": "mid", "hair": "#2b2b2b", "milk": True}}

SEQ_HINT = seq(["Cart code", "node-A", "node-D", "node-E"], [
    {"from": "Cart code", "to": "node-A", "label": "put pay-81723"},
    {"from": "Cart code", "to": "node-D", "label": "put + hint: node-E"},
    {"from": "node-A", "to": "Cart code", "label": "ok", "kind": "reply"},
    {"from": "node-D", "to": "Cart code", "label": "ok", "kind": "reply"},
    {"from": "node-E", "to": "node-E", "label": "back up"},
    {"from": "node-D", "to": "node-E", "label": "hand off the write"},
], label="A sloppy quorum: node-E is down, node-D keeps the write with a hint and hands it off later")

STORY = {
    "slug": "model-01", "lesson": "model-01", "section": 0,
    "title": "One price list, four aisles: why other data models exist",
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
        # ================= part 1: three things that a table makes hard
        {"part": 0, "title": "One price list runs your whole supermarket",
         "chips": ["A table: the same typed columns", "One list of 1,000,000 lines", "Three things can hurt"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "beats": [
             {"say": "This is your supermarket. Anna keeps one price list, and each line has the same columns.",
              "mark": ["list"], "notes": [["top", "one price list", "sand"]]},
             {"say": "In the code, the price list is a table. Here it is the table `merchants`, with 1,000,000 rows in PostgreSQL.",
              "voice": "In the code, the price list is a table. Here it is the table merchants, with one million rows in Postgres.",
              "mark": ["list"], "notes": [["top", "price list: a table", "sand"]]},
             {"say": "Ben works at the till. He reads the records that each screen of the app needs.",
              "mark": ["ben"], "move": [[TILL, "back", 0]]},
             {"say": "A table works well until one of three things hurts. The shape changes, data sits apart, or one machine is too small.",
              "mark": ["list"], "notes": [["top", "shape, place, size", "danger"]]},
             {"say": "Each other kind of store gives up a part of SQL to make one of the three cheap. First, the shape.",
              "voice": "Each other kind of store gives up a part of S Q L to make one of the three cheap. First, the shape.",
              "mark": ["list"]},
         ]},
        {"part": 0, "title": "Anna times three changes on one million lines",
         "chips": ["`ADD COLUMN`, `UPDATE`, `ALTER TYPE`", "PostgreSQL 18.7, 1,000,000 rows", "One change copies each row"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "code": {"title": "one psql session", "lines": cut("box0",
             "SELECT pg_relation_filenode('merchants')",
             "ALTER TABLE merchants",
             "  ADD COLUMN vat_id text;",
             "UPDATE merchants SET trading_name = name;",
             "ALTER TABLE merchants ALTER COLUMN",
             "  merchant_id TYPE numeric(20);")},
         "beats": [
             {"say": "Anna times three changes on the price list. First, she adds an empty column, `vat_id`.",
              "voice": "Anna times three changes on the price list. First, she adds an empty column, VAT id.",
              "mark": ["watch"], "line": [1, 2]},
             {"say": "Second, she fills a new column from an old one. Third, she changes the type of the merchant id.",
              "mark": ["list"], "line": [3, 4, 5]},
             {"say": "The function `pg_relation_filenode` gives the number of the file that holds the table. Anna reads it before and after.",
              "voice": "The function P G relation file node gives the number of the file that holds the table. Anna reads it before and after.",
              "mark": ["list"], "line": [0]},
             {"say": "Make a guess: which of the three changes is slow?",
              "mark": ["watch"]},
         ]},
        {"part": 0, "title": "Only a change of meaning writes each row again",
         "chips": ["`ADD COLUMN` 0.44 ms", "`UPDATE` 2.0 to 2.5 s", "A new type: a new file"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "code": {"title": "Output on the test Mac", "lines": cut("box0 run_m01-alter-out",
             " file_before",
             "       17617",
             "Time: 0.451 ms",
             "Time: 2085.626 ms (00:02.086)",
             "Time: 808.803 ms",
             " file_after_type",
             "           17630")},
         "beats": [
             {"say": "The empty column took 0.44 to 0.47 ms in three runs. It changes only the catalog, the list of tables.",
              "voice": "The empty column took zero point four four to zero point four seven milliseconds in three runs. It changes only the catalog, the list of tables.",
              "mark": ["watch"], "line": [2], "set": {"watch": {"value": 0.1}},
              "notes": [["left", "ADD COLUMN: 0.44 ms", "mint"]]},
             {"say": "The `UPDATE` took 2.0 to 2.5 seconds, because it writes a new version of each row.",
              "voice": "The update took two point zero to two point five seconds, because it writes a new version of each row.",
              "mark": ["watch"], "line": [3], "set": {"watch": {"value": 0.9}},
              "notes": [["left", "ADD COLUMN: 0.44 ms", "mint"], ["right", "UPDATE: 2.0 to 2.5 s", "danger"]]},
             {"say": "The change of type took 0.60 to 0.85 seconds. The file number changed, because PostgreSQL copied each row into a new file.",
              "voice": "The change of type took zero point six zero to zero point eight five seconds. The file number changed, because Postgres copied each row into a new file.",
              "mark": ["list"], "line": [0, 1, 5, 6], "set": {"watch": {"value": 0.6}},
              "notes": [["right", "new type: a new file", "danger"]]},
             {"say": "So a new field is cheap, and a new sense of a field rewrites the table. The gap is three orders of size.",
              "mark": ["list"], "notes": [["top", "a new meaning: a rewrite", "danger"]]},
         ]},
        {"part": 0, "title": "One screen reads three tables, and one machine ends",
         "chips": ["Three lookups or a join", "One machine has a ceiling", "Reads must find the server"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "beats": [
             {"say": "The second hurt is locality: data that one screen reads together, kept in one place.",
              "mark": ["ben"]},
             {"say": "Each fact sits once, in its own table. So Ben's payment screen needs the payment, its fraud checks and its refunds: three lookups or a join.",
              "mark": ["ben"], "move": [[TILL, "back", 0], [TILL, "back", 500], [TILL, "back", 1000]],
              "notes": [["left", "three tables, one screen", "danger"]]},
             {"say": "The third hurt is size. One machine has a limit, and past it you split the data over machines that share nothing.",
              "mark": ["list"], "notes": [["top", "one machine has a ceiling", "danger"]]},
             {"say": "So the shop grows to four aisles. In the code, each aisle is one partition of the data, on its own server.",
              "mark": ["a", "d"], "notes": [["top", "each aisle: one partition", "sand"]]},
             {"say": "Now each read must first find the server of its key, and each key needs copies. A join across two servers is a trip over the network.",
              "mark": ["e", "b"]},
         ]},
        # ================= part 2: schema-on-read, and the check back at the door
        {"part": 1, "title": "An open door takes three shapes of one record",
         "chips": ["`insertMany` with no validator", "MongoDB stores all three", "A typo goes in too"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "code": {"title": "mongosh, database sfz", "lines": cut("box1",
             "db.merchants.insertMany([",
             "  {_id: \"M-0042\", name: \"Northwind Bikes\",",
             "  {_id: \"M-0051\", legalName: ...",
             "     tradingName: \"Volt\", ...",
             "  {_id: \"M-0077\", Name: \"Brightside Cafe\",",
             "])",
             "db.merchants.find({name: {$exists: true}},",
             "[ { _id: 'M-0042' } ]")},
         "beats": [
             {"say": "A new store promises to check nothing at the delivery door. In the code, it is MongoDB, a document store.",
              "mark": ["door"], "notes": [["right", "the door checks nothing", "plain"]]},
             {"say": "A document is a block of named fields, like JSON. A collection with no rules takes any document.",
              "voice": "A document is a block of named fields, like J S O N. A collection with no rules takes any document.",
              "mark": ["door"]},
             {"say": "Three years of shop sign-ups come in. The first shop has `name`, and a later shop splits it in two.",
              "voice": "Three years of shop sign-ups come in. The first shop has name, and a later shop splits it in two.",
              "mark": ["door"], "line": [0, 1, 2, 3], "move": [[DOOR, "write", 0], [DOOR, "write", 700]]},
             {"say": "An import job wrote `Name`, with a capital N. MongoDB stores all three without a word.",
              "voice": "An import job wrote name with a capital N. MongoDB stores all three without a word.",
              "mark": ["door"], "line": [4, 5], "move": [[DOOR, "write", 0]],
              "notes": [["right", "three shapes stored", "danger"]]},
             {"say": "A search for `name` finds only `M-0042`. For that reader, the other two shops do not exist.",
              "voice": "A search for name finds only M zero zero four two. For that reader, the other two shops do not exist.",
              "mark": ["ben"], "line": [6, 7], "move": [[TILL, "back", 0]]},
         ]},
        {"part": 1, "title": "The schema moves into each program that reads",
         "chips": ["`displayName` in the reader", "`Volt`, then `<no name>`", "Each reader repeats the rule"],
         "show": BASE, "set": OPEN, "links": RING_OFF,
         "code": {"title": "SchemaOnReadDemo.kt and its output", "lines": cut("schema run_m01-SchemaOnReadDemoKt",
             "fun displayName(d: Document): String =",
             "  d.getString(\"tradingName\")",
             "  ?: d.getString(\"legalName\")",
             "  ?: d.getString(\"name\") ?: \"<no name>\"",
             "M-0051  Volt",
             "M-0077  <no name>")},
         "beats": [
             {"say": "Ben reads the shop records at the till. He needs one name for each shop.",
              "mark": ["ben"], "move": [[TILL, "back", 0]]},
             {"say": "So his function `displayName` tries `tradingName`, then `legalName`, then `name`.",
              "voice": "So his function display name tries the trade name, then the legal name, then name.",
              "mark": ["ben"], "line": [0, 1, 2, 3]},
             {"say": "On the test Mac, it printed `Volt` for the split record, and `<no name>` for the typo.",
              "voice": "On the test Mac, it printed Volt for the split record, and no name for the typo.",
              "mark": ["ben"], "line": [4, 5], "notes": [["left", "the typo: <no name>", "danger"]]},
             {"say": "The store checks nothing, but the schema did not go away. It moved into each program that reads the data.",
              "mark": ["ben"], "notes": [["top", "the schema: in each reader", "danger"]]},
             {"say": "That is schema-on-read. Each reader must repeat `displayName`, with each shape that the data ever had.",
              "voice": "That is schema on read. Each reader must repeat display name, with each shape that the data ever had.",
              "mark": ["ben"], "line": [0], "notes": [["top", "schema-on-read", "sand"]]},
         ]},
        {"part": 1, "title": "A validator at the door refuses the bad shape",
         "chips": ["A `$jsonSchema` validator", "`strict`, `moderate`, `constraint`", "Old bad documents can stay"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "mongosh, database sfz", "lines": cut("box1",
             "{$jsonSchema: {required: [\"country\"],",
             "  anyOf: [{required: [\"name\"]},",
             "db.merchants.insertOne({_id: \"M-0080\", ...",
             "MongoServerError: Document failed validation",
             "First offending document _id: \"M-0077\"",
             "db.merchants.updateOne({_id: \"M-0077\"},",
             "  {$rename: {Name: \"name\"}})")},
         "beats": [
             {"say": "So Anna gives the door its rules back: a validator. It asks for `country`, and for one of the two name fields.",
              "voice": "So Anna gives the door its rules back: a validator. It asks for country, and for one of the two name fields.",
              "mark": ["door"], "line": [0, 1], "set": {"door": {"state": "closed"}}},
             {"say": "Now the store checks each record when you write it: that is schema-on-write. A new record with `Name` fails.",
              "voice": "Now the store checks each record when you write it: that is schema on write. A new record with the typo fails.",
              "mark": ["door"], "line": [2, 3], "move": [[DOOR, "kill", 0]],
              "notes": [["right", "Document failed validation", "mint"]]},
             {"say": "The level `strict` checks each insert and each update, but old bad documents stay.",
              "voice": "The level strict checks each insert and each update, but old bad documents stay.",
              "mark": ["door"]},
             {"say": "The level `constraint`, new in MongoDB 9.0, also promises that each document passes.",
              "voice": "The level constraint, new in MongoDB nine point zero, also promises that each document passes.",
              "mark": ["door"], "notes": [["right", "constraint: each one passes", "plain"]]},
             {"say": "The change to `constraint` failed, and it named the old record `M-0077`. After a rename of that one field, it worked.",
              "voice": "The change to constraint failed, and it named the old record, M zero zero seven seven. After a rename of that one field, it worked.",
              "mark": ["door"], "line": [4, 5, 6], "notes": [["right", "constraint names M-0077", "mint"]]},
             {"say": "Schema-on-read suits records that differ, such as forms that change by country. But where does each record sit on the shelves?",
              "voice": "Schema on read suits records that differ, such as forms that change by country. But where does each record sit on the shelves?",
              "mark": ["b"]},
         ]},
        # ================= part 3: Bigtable
        {"part": 2, "title": "Put the question at the start of the key",
         "chips": ["Row key: shop # time # payment", "A `TreeMap` keeps keys sorted", "The key order is the read order"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "Output of SortedRowsDemo", "lines": cut("box2 run_m01-SortedRowsDemoKt",
             "All rows, in the order the map keeps them:",
             "  M-0041#2026-11-07T09:12:00#pay-81712",
             "  M-0042#2026-11-06T23:59:58#pay-81655",
             "  M-0042#2026-11-07T08:15:03#pay-81701",
             "  M-0042#2026-11-07T09:40:27#pay-81720",
             "  M-0042#2026-11-07T10:30:12#pay-81730",
             "  M-0043#2026-11-07T08:01:44#pay-81690")},
         "beats": [
             {"say": "Back on the shop floor. Aisle B keeps its products in order along the shelf, so all the pasta is one short walk.",
              "mark": ["b"], "notes": [["top", "an aisle in order", "sand"]]},
             {"say": "Bigtable, a Google paper from 2006, keeps rows in the same way: sorted by their key.",
              "voice": "Bigtable, a Google paper from two thousand six, keeps rows in the same way: sorted by their key.",
              "mark": ["b"]},
             {"say": "Ben's question is the payments of shop `M-0042` on the seventh of November. So the key starts with the shop, then the time, then the payment id.",
              "voice": "Ben's question is the payments of shop M zero zero four two on the seventh of November. So the key starts with the shop, then the time, then the payment id.",
              "mark": ["ben"], "line": [3], "notes": [["left", "shop # time # payment", "plain"]]},
             {"say": "The demo puts six rows into a `TreeMap`, a sorted map of Kotlin, in the order of arrival.",
              "voice": "The demo puts six rows into a tree map, a sorted map of Kotlin, in the order of arrival.",
              "mark": ["b"], "line": [0]},
             {"say": "The map keeps them sorted by key. The rows of one shop now sit together, in time order.",
              "mark": ["b"], "line": [2, 3, 4, 5], "notes": [["left", "one shop: one run", "mint"]]},
         ]},
        {"part": 2, "title": "A range read touches only the rows it returns",
         "chips": ["`tailMap(prefix)`, then `takeWhile`", "3 rows of 6", "Payment id first: a full scan"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "SortedRowsDemo.kt and its output", "lines": cut("sorted box2",
             "val prefix = \"M-0042#2026-11-07\"",
             "rows.tailMap(prefix).entries",
             "  .takeWhile { it.key.startsWith(prefix) }",
             "Rows starting with M-0042#2026-11-07:",
             "  M-0042#2026-11-07T08:15:03#pay-81701",
             "  M-0042#2026-11-07T09:40:27#pay-81720",
             "  M-0042#2026-11-07T10:30:12#pay-81730")},
         "beats": [
             {"say": "Make a guess: how many rows does the read of one shop's day touch?",
              "mark": ["b"]},
             {"say": "A range read jumps to the first key at or after the prefix. In Kotlin, that is `tailMap`.",
              "voice": "A range read jumps to the first key at or after the prefix. In Kotlin, that is tail map.",
              "mark": ["b"], "line": [0, 1]},
             {"say": "Then it walks forward, and it stops at the first key that does not match.",
              "mark": ["b"], "line": [2], "move": [[TILL, "back", 0]]},
             {"say": "On the test Mac, the read returned 3 rows of 6. Its cost depends on the rows that it returns, not on the size of the table.",
              "voice": "On the test Mac, the read returned three rows of six. Its cost depends on the rows that it returns, not on the size of the table.",
              "mark": ["ben"], "line": [3, 4, 5, 6], "notes": [["left", "3 rows of 6", "mint"]]},
             {"say": "Put the payment id first, and the same question reads each row of the table.",
              "mark": ["b"], "notes": [["left", "payment id first: a scan", "danger"]]},
         ]},
        {"part": 2, "title": "Keys compare as text, so pad the numbers",
         "chips": ["Text order, character by character", "`acct#10` before `acct#9`", "Pad to one width"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "SortedRowsDemo.kt and its output", "lines": cut("sorted box2",
             "map { \"acct#%06d\".format(it) }",
             "Unpadded: [acct#10, acct#100,",
             "  acct#2, acct#9]",
             "Padded:   [acct#000002, acct#000009,",
             "  acct#000010, acct#000100]")},
         "beats": [
             {"say": "Sorted keys have one trap. Keys compare as text, character by character.",
              "mark": ["b"]},
             {"say": "So `acct#10` sorts before `acct#9`, because the character `1` sorts before the character `9`.",
              "voice": "So account ten sorts before account nine, because the character one sorts before the character nine.",
              "mark": ["b"], "line": [1, 2], "notes": [["right", "acct#10 before acct#9", "danger"]]},
             {"say": "Pad each number to one width. Then `acct#000009` sorts before `acct#000010`.",
              "voice": "Pad each number to one width. Then account nine, with five zeros in front, sorts before account ten.",
              "mark": ["b"], "line": [0, 3, 4], "notes": [["right", "pad to one width", "mint"]]},
         ]},
        {"part": 2, "title": "Each aisle holds one range, on one server",
         "chips": ["Tablets of 100 to 200 MB", "`(row, column, time) -> value`", "A dead server stops its writes"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "MiniBigtable.kt, the lab", "lines": cut("mini",
             "(row:string, column:string, time:int64)",
             "  -> string",
             "class MiniBigtable(families: Set<String>,",
             "  private val maxVersions: Int = 3)",
             "fun put(row: String, column: String,",
             "  timestamp: Long, value: String)")},
         "beats": [
             {"say": "Bigtable spreads the sorted list over servers. Each aisle holds one range of rows, a tablet, of 100 to 200 MB.",
              "voice": "Bigtable spreads the sorted list over servers. Each aisle holds one range of rows, a tablet, of one hundred to two hundred megabytes.",
              "mark": ["b"], "notes": [["top", "a tablet: one range", "sand"]]},
             {"say": "One tablet server serves many tablets, and a large tablet splits in two.",
              "mark": ["a", "d"]},
             {"say": "A value has three coordinates: the row, the column and a time. A column is a family and a qualifier, such as `pay:status`.",
              "voice": "A value has three coordinates: the row, the column and a time. A column is a family and a qualifier, such as pay, status.",
              "mark": ["b"], "line": [0, 1, 4, 5]},
             {"say": "The table is sparse. A row stores only the columns that it wrote, so a new column needs no migration.",
              "mark": ["b"], "line": [2]},
             {"say": "Each read or write under one row key is atomic. Nothing is atomic across two rows.",
              "mark": ["b"], "notes": [["top", "atomic: one row only", "plain"]]},
             {"say": "The price is one server for each range. While the tablets of a dead server move, nobody can write those rows.",
              "mark": [], "dim": ["b"], "notes": [["top", "dead server: no writes", "danger"]]},
         ]},
        # ================= part 4: Dynamo
        {"part": 3, "title": "A ring moves few keys when a node joins",
         "chips": ["MD5 places nodes on a ring", "A new node takes from one neighbour", "`mod 4` moves most keys"],
         "show": BASE + ["cart"], "set": SHUT, "links": RING_ON,
         "code": {"title": "PreferenceListDemo.kt", "lines": cut("pref",
             "private fun md5(text: String): BigInteger =",
             "  BigInteger(1, MessageDigest.getInstance(",
             "val nodes = listOf(\"node-A\", \"node-B\",",
             "  .map { it to md5(it) }",
             "  .sortedBy { it.second }")},
         "beats": [
             {"say": "Here the picture breaks. A tin sits in one place, but a large shop needs each key in more than one place.",
              "mark": ["e"], "notes": [["top", "a tin has one place", "sand"]]},
             {"say": "Amazon built Dynamo, a paper from 2007, for the cart of its shop. Add to cart must work while servers fail.",
              "voice": "Amazon built Dynamo, a paper from two thousand seven, for the cart of its shop. Add to cart must work while servers fail.",
              "mark": ["cart"], "notes": [["left", "the cart must work", "plain"]]},
             {"say": "Dynamo calls each server a node. A plain rule puts each key on node hash mod 4.",
              "voice": "Dynamo calls each server a node. A plain rule puts each key on node hash, modulo four.",
              "mark": ["a", "d"]},
             {"say": "But a fifth node changes the remainder of most keys, so most data moves at once.",
              "mark": ["a", "d"], "notes": [["top", "mod 4: most data moves", "danger"]]},
             {"say": "On a ring, each node sits at the MD5 hash of its name. A key belongs to the first node clockwise from the hash of the key.",
              "voice": "On a ring, each node sits at the M D five hash of its name. A key belongs to the first node clockwise from the hash of the key.",
              "mark": ["e"], "line": [0, 1, 2, 3, 4], "move": [[E_A, "write", 0]]},
             {"say": "A new node takes keys only from its neighbour. That trick is consistent hashing.",
              "mark": ["a"], "notes": [["top", "consistent hashing", "mint"]]},
         ]},
        {"part": 3, "title": "Each payment key lives on three nodes clockwise",
         "chips": ["N = 3, the preference list", "`pay-81723` at 79.0%: E, A, B", "node-E owns almost half"],
         "show": BASE, "set": SHUT, "links": RING_ON,
         "code": {"title": "Output of PreferenceListDemo", "lines": cut("box3 run_m01-PreferenceListDemoKt",
             "  node-A at   0.1%",
             "  node-B at  21.2%",
             "  node-D at  26.2%",
             "  node-C at  42.2%",
             "  node-F at  50.3%",
             "  node-E at  94.9%",
             "pay-81723 hashes to  79.0%: stored on",
             "  [node-E, node-A, node-B]")},
         "beats": [
             {"say": "The demo places six nodes on the ring. Four of them stand in your shop: E, A, B and D.",
              "mark": ["a", "d"], "line": [0, 1, 2, 3, 4, 5]},
             {"say": "Payment `pay-81723` hashes to 79.0% of the ring. Make a guess: which node comes next, clockwise?",
              "voice": "Payment pay eight one seven two three hashes to seventy-nine point zero percent of the ring. Make a guess: which node comes next, clockwise?",
              "mark": ["e"], "line": [6]},
             {"say": "The next node is node-E, at 94.9%. Then the ring wraps past 100% to node-A, and then to node-B.",
              "voice": "The next node is node E, at ninety-four point nine percent. Then the ring wraps past one hundred percent to node A, and then to node B.",
              "mark": ["e"], "line": [5, 0, 1], "move": [[E_A, "write", 0], [A_B, "write", 1100]],
              "notes": [["top", "pay-81723: E, A, B", "plain"]]},
             {"say": "Dynamo keeps the key on these three nodes, so N is 3. The paper calls the list the preference list.",
              "voice": "Dynamo keeps the key on these three nodes, so N is three. The paper calls the list the preference list.",
              "mark": ["a"], "line": [7], "notes": [["top", "the preference list", "sand"]]},
             {"say": "With one place for each node, node-E owns the arc from 50.3% to 94.9%. That is almost half of the keys.",
              "voice": "With one place for each node, node E owns the arc from fifty point three to ninety-four point nine percent. That is almost half of the keys.",
              "mark": ["e"], "line": [4, 5], "notes": [["top", "node-E: almost half", "danger"]]},
             {"say": "The paper fixes this with virtual nodes: each node takes many places on the ring.",
              "mark": ["e"], "notes": [["top", "virtual nodes", "mint"]]},
         ]},
        {"part": 3, "title": "A stand-in node keeps the write with a hint",
         "chips": ["W = 2, R = 2, N = 3", "A sloppy quorum, then a handoff", "Two copies can now disagree"],
         "flat": {"svg": SEQ_HINT},
         "beats": [
             {"say": "A write waits for W = 2 of the N = 3 copies, and a read asks R = 2. Two plus two is more than three, so each read meets the latest write.",
              "voice": "A write waits for two of the three copies, and a read asks two nodes. Two plus two is more than three, so each read meets the latest write.",
              "n": 0},
             {"say": "Then node-E goes down. The write skips it and goes to the next three healthy nodes: A, B and D.",
              "voice": "Then node E goes down. The write skips it and goes to the next three healthy nodes: A, B and D.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "node-D is not a home of this key. So it keeps the write with a hint: this write belongs to node-E.",
              "voice": "Node D is not a home of this key. So it keeps the write with a hint: this write belongs to node E.",
              "n": 2, "hi": ["m1"]},
             {"say": "Two nodes answer, so the write has its two copies. The cart still takes writes.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "When node-E comes back, node-D hands the write to it. The paper calls this a sloppy quorum with hinted handoff.",
              "voice": "When node E comes back, node D hands the write to it. The paper calls this a sloppy quorum with hinted handoff.",
              "n": 6, "hi": ["m4", "m5"]},
         ]},
        {"part": 3, "title": "Two copies can disagree, and a delete can return",
         "chips": ["Vector clocks", "The cart code merges", "DynamoDB is not Dynamo"],
         "show": BASE + ["cart"], "set": SHUT, "links": RING_ON,
         "beats": [
             {"say": "The price is conflicts. Two copies can get different writes, for example while node-E is down.",
              "voice": "The price is conflicts. Two copies can get different writes, for example while node E is down.",
              "mark": ["a", "d"], "notes": [["top", "two copies, two versions", "danger"]]},
             {"say": "Dynamo tags each version with a vector clock, and it gives both versions to the cart code to merge.",
              "mark": ["cart"], "notes": [["left", "the cart code merges", "plain"]]},
             {"say": "The paper says that an added item is never lost. But a deleted item can come back.",
              "mark": ["cart"], "notes": [["left", "a deleted item returns", "danger"]]},
             {"say": "Be careful with the names. DynamoDB, the service of AWS, is not this design.",
              "voice": "Be careful with the names. Dynamo D B, the service of A W S, is not this design.",
              "mark": []},
             {"say": "Its paper from 2022 says that each partition holds one range of keys. Its copies elect a leader with Multi-Paxos, and only the leader takes writes.",
              "voice": "Its paper from two thousand twenty-two says that each partition holds one range of keys. Its copies elect a leader with multi Paxos, and only the leader takes writes.",
              "mark": [], "notes": [["top", "DynamoDB: one leader", "plain"]]},
         ]},
        # ================= part 5: the families
        {"part": 4, "title": "What a store keeps decides what you can ask",
         "chips": ["Key-value, wide-column, document, graph", "Each makes one question cheap", "Wide-column is not columnar"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "beats": [
             {"say": "Anna steps back from the shelves. The way a store fills its shelves decides which questions are cheap.",
              "mark": ["list"], "notes": [["top", "the shelves decide", "sand"]]},
             {"say": "Key-value is Dynamo: put and get by key, and the value is a closed box. DynamoDB adds named fields and a sorted second part of the key.",
              "voice": "Key value is Dynamo: put and get by key, and the value is a closed box. Dynamo D B adds named fields and a sorted second part of the key.",
              "mark": ["a", "d"], "notes": [["left", "key-value: DynamoDB", "plain"]]},
             {"say": "Wide-column is Bigtable: a sorted part of the key, and rows that carry their own columns. Cassandra is one.",
              "mark": ["a", "d"], "notes": [["left", "key-value: DynamoDB", "plain"], ["right", "wide-column: Cassandra", "plain"]]},
             {"say": "The name misleads. A column store keeps one column together for reports, and a wide-column store keeps the rows of one partition together.",
              "mark": ["b"]},
             {"say": "A document store sees inside the value, so a payment can hold its refunds. A graph store keeps the connections, such as an account that uses a phone.",
              "mark": ["e"], "notes": [["left", "document: MongoDB", "plain"], ["right", "graph: SQL and Neo4j", "plain"]]},
         ]},
        {"part": 4, "title": "Four needs get four families and four keys",
         "chips": ["Write the questions first", "Then the family and the key", "A table can serve two of them"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "code": {"title": "The four needs: an answer", "lines": cut("box4",
             "(a) Key-value, with the idempotency key",
             "(b) Document, with the shop id as the key",
             "(c) Graph, from the fraud account,",
             "  a walk of two steps through the phone.",
             "(d) Wide-column, with the shop as the",
             "  partition key and the time as the",
             "  sorted part, newest first.")},
         "beats": [
             {"say": "Make a guess for four needs. The first is to check an idempotency key in under 5 ms, 20,000 times a second.",
              "voice": "Make a guess for four needs. The first is to check an idempotency key in under five milliseconds, twenty thousand times a second.",
              "mark": ["a"]},
             {"say": "That is key-value: one get and one conditional put on the key.",
              "mark": ["a"], "line": [0]},
             {"say": "Sign-up forms whose fields change by country go into a document store, with a validator.",
              "mark": ["door"], "line": [1]},
             {"say": "For accounts that share a phone with a fraud account, use a graph: a walk of two steps.",
              "mark": ["e"], "line": [2, 3]},
             {"say": "The newest 50 payments of one shop need wide-column. The shop is the partition key, and the time is the sorted part.",
              "voice": "The newest fifty payments of one shop need wide column. The shop is the partition key, and the time is the sorted part.",
              "mark": ["b"], "line": [4, 5, 6]},
         ]},
        {"part": 4, "title": "Tables still win when the questions are unknown",
         "chips": ["Each store has a schema", "Each has a form of transactions", "Choose the questions first"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "beats": [
             {"say": "Two claims about NoSQL are wrong. The first is no schema: each store asks for a key, and the door refused a bad record.",
              "voice": "Two claims about no S Q L are wrong. The first is no schema: each store asks for a key, and the door refused a bad record.",
              "mark": ["door"], "notes": [["right", "no schema? wrong", "danger"]]},
             {"say": "The second is no transactions. DynamoDB, MongoDB and Cassandra each have a form of them.",
              "voice": "The second is no transactions. Dynamo D B, MongoDB and Cassandra each have a form of them.",
              "mark": ["a", "d"], "notes": [["right", "no transactions? wrong", "danger"]]},
             {"say": "Tables still win for new questions, reports with joins, and rules over many rows, such as a balanced ledger.",
              "mark": ["list"], "notes": [["top", "tables: new questions", "mint"]]},
             {"say": "The usual mistake is a hash key such as the payment id. Then the first support screen asks for one shop's payments, and the store must scan each partition.",
              "mark": ["ben"], "notes": [["left", "store first: a full scan", "danger"]]},
         ]},
        {"part": 4, "title": "How to do it on your own computer",
         "chips": ["Plain Kotlin, no Docker", "7 tests fail, then pass", "Compare the rows exactly"],
         "flat": {"code": {"title": "Terminal and MiniBigtable.kt", "lines": cut("task text mini box2 run_m01-stub run_sol01",
             "cd labs",
             "./gradlew :nosql:test --tests 'sfz.model.l01.*'",
             "7 tests completed, 7 failed",
             "nosql/src/main/kotlin/sfz/model/l01/MiniBigtable.kt",
             "override fun compareTo(other: CellKey): Int {",
             "  return other.timestamp.compareTo(timestamp)",
             "cells.tailMap(CellKey(row, \"\", Long.MAX_VALUE), true)",
             "  .takeWhile { it.key.row == row }",
             "BUILD SUCCESSFUL in 5s",
             "./gradlew :nosql:demo",
             "  -Pmain=sfz.model.l01.demo.SortedRowsDemoKt")}},
         "beats": [
             {"say": "Now build a tiny Bigtable yourself. From the `labs` folder, run the lab tests with Gradle, in plain Kotlin with no Docker.",
              "voice": "Now build a tiny Bigtable yourself. From the labs folder, run the lab tests with Gradle, in plain Kotlin with no Docker.",
              "line": [0, 1]},
             {"say": "On the test Mac, all 7 tests failed at first. You write the code in `MiniBigtable.kt`.",
              "voice": "On the test Mac, all seven tests failed at first. You write the code in mini Bigtable dot K T.",
              "line": [2, 3]},
             {"say": "First, the order of the cells: row, then column, then the newest time first.",
              "line": [4, 5]},
             {"say": "Each read jumps to the first key with `tailMap`, and stops at the first key that does not match.",
              "voice": "Each read jumps to the first key with tail map, and stops at the first key that does not match.",
              "line": [6, 7]},
             {"say": "Compare the row with an equals sign: row `pay-10` starts with `pay-1`. Then all 7 tests pass, and the demo shows the sorted rows.",
              "voice": "Compare the row with an equals sign: row pay ten starts with pay one. Then all seven tests pass, and the demo shows the sorted rows.",
              "line": [7, 8, 9, 10]},
         ]},
        {"part": 4, "title": "Back at the list, each question has its key",
         "chips": ["A table for new questions", "The question starts the key", "A `jsonb` column with no check"],
         "show": BASE, "set": SHUT, "links": RING_OFF,
         "callout": ["insight", "Rule", "Choose a store by the question that you must make cheap."],
         "beats": [
             {"say": "Back at the price list. Anna keeps the table for reports, joins and the questions that nobody knows yet.",
              "mark": ["list"], "notes": [["top", "the table stays", "mint"]]},
             {"say": "Ben's question goes at the start of the key. One shop's day is now one walk down one aisle.",
              "mark": ["b"], "move": [[TILL, "back", 0]], "notes": [["left", "one shop: one walk", "mint"]]},
             {"say": "In your code, look for the list of questions that each store must answer. Does each question start with the key?",
              "mark": ["ben"], "notes": [["top", "questions first, then keys", "sand"]]},
             {"say": "Also look for a `jsonb` column with no check. Each reader of it carries the schema.",
              "voice": "Also look for a J S O N B column with no check. Each reader of it carries the schema.",
              "mark": ["door"]},
         ]},
    ],
}


ING_OK = {"morning", "nothing", "thing", "string", "pending", "setting", "blocking", "ring", "king", "hashing"}


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad, words = [], 0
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
                if w.lower() not in ING_OK:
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
    out = ROOT / "content/story/model-01.json"
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
