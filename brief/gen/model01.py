"""Lesson model-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/model01.py

The running example: the payments of the café M-0042 and the sign-up records of shops (merchants). Each number
and each output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names.
The runs, the sources and the dropped claims are listed in brief/retrofit/model-01.md.
"""
import json, math, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/nosql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :nosql:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def excerpt(path, first, last):
    """Lines first..last (1-based, inclusive) of a lab file."""
    lines = read(path).splitlines()[first - 1:last]
    return {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": "\n".join(lines) + "\n", "file": path}


def box(lang, title, src):
    """Commands that the learner types: they live here and not in the lab."""
    return {"lang": lang, "title": title, "src": src.strip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/model/l01/demo/"
BIGTABLE = "https://research.google/pubs/bigtable-a-distributed-storage-system-for-structured-data/"
DYNAMO = "https://www.allthingsdistributed.com/files/amazon-dynamo-sosp2007.pdf"
DDB = "https://www.usenix.org/conference/atc22/presentation/elhemali"
MONGO_LEVEL = "https://www.mongodb.com/docs/manual/core/schema-validation/specify-validation-level/"

# ------------------------------------------------------------------ part 1
S0 = """Use a table until one of three things hurts. They are a change of shape, data that is read together but stored apart, and more load than one machine takes. Each family in this track gives up a part of SQL to make one of the three cheap.

A table gives each row the same typed columns. That rule is a gift until the shape changes. The box below times three changes of a table `merchants` with 1,000,000 rows, in PostgreSQL 18.7 on the test Mac:

- `ADD COLUMN vat_id text` took 0.44 to 0.47 ms in three runs. It changes only the catalog, the list of tables and columns, and the file of the table stays the same.
- `UPDATE merchants SET trading_name = name` took 2.0 to 2.5 seconds. It writes a new version of each row.
- `ALTER COLUMN merchant_id TYPE numeric(20)` took 0.60 to 0.85 seconds, and the table got a new file. PostgreSQL copied each row.

So a new field is cheap, and a field that changes its meaning is a rewrite of the table. The times change with the load of the computer, but the gap of three orders of size stays.

The second hurt is locality: data that one screen reads together, kept in one place. The lesson on normalization stores each fact once, in its own table. The payment screen then needs the payment, its fraud checks and its refunds: three tables, so three lookups or a join.

The third hurt is size. One machine has a ceiling. Past it, you split the data over machines that share nothing, as in the lesson on shared-nothing machines. Then each read must first find the machine of its key. Each key needs copies on other machines. A join across two machines is a trip over the network.

Two papers started the families. Bigtable (Google, 2006) keeps the keys sorted and cuts them into ranges. Dynamo (Amazon, 2007) hashes each key onto a ring of machines. The parts 3 and 4 build each one.

Next action: run the box, and write which of the three changes made a new file."""

ALTER = [("ADD COLUMN", 0.45, "0.45 ms", "mint"), ("ALTER COLUMN TYPE", 809, "809 ms", "lilac"),
         ("UPDATE each row", 2086, "2,086 ms", "lilac")]
L0 = ("Bar chart of three changes of a table with 1,000,000 rows: ADD COLUMN 0.45 ms, ALTER COLUMN TYPE 809 ms, "
      "UPDATE of each row 2,086 ms.")
FIG0 = figure(
    "A new column costs under a millisecond, and a changed column rewrites 1,000,000 rows",
    "The time of each change of `merchants`, in milliseconds. The middle run of three.",
    bars(ALTER, 2086, L0, 2), bars(ALTER, 2086, L0, 2, wide=False),
    "PostgreSQL 18.7 in Docker on the test Mac. Three runs: ADD COLUMN 0.44 to 0.47 ms, ALTER TYPE 601 to 854 ms, "
    "UPDATE 2,016 to 2,469 ms. Your times can be different.")

TRY0 = box("postgresql", "one psql session", r"""
DROP TABLE IF EXISTS merchants;
CREATE TABLE merchants (merchant_id bigint PRIMARY KEY, name text NOT NULL, country text NOT NULL);
INSERT INTO merchants SELECT g, 'Shop ' || g, 'FR' FROM generate_series(1, 1000000) g;
VACUUM ANALYZE merchants;
\timing on
SELECT pg_relation_filenode('merchants') AS file_before;
ALTER TABLE merchants ADD COLUMN vat_id text;
SELECT pg_relation_filenode('merchants') AS file_after_add;
ALTER TABLE merchants ADD COLUMN trading_name text;
UPDATE merchants SET trading_name = name;
ALTER TABLE merchants ALTER COLUMN merchant_id TYPE numeric(20);
SELECT pg_relation_filenode('merchants') AS file_after_type;
""")

# ------------------------------------------------------------------ part 2
S1 = """A store that checks nothing still has a schema. The schema moves out of the store and into each program that reads the data. That is schema-on-read.

A table is schema-on-write: the database checks each row when you write it, and it refuses a row that does not fit. A document store keeps each record as a document, a block of named fields in a format like JSON. MongoDB 9.0, the document store of this track, takes any document when the collection has no rules.

Take three shop records from three years of sign-ups. The first shop has `name`. Later shops split it into `legalName` and `tradingName`. An import job wrote `Name` with a capital N. MongoDB stored all three without a word.

Now the knowledge of the shape lives in the reader. The demo `SchemaOnReadDemo` has one function, `displayName`, that tries `tradingName`, then `legalName`, then `name`. On the test Mac it printed `Volt` for the split record and `<no name>` for the record with the typo. Each program that reads shops must repeat that function, with each shape the data ever had.

The fix is to give the store its rules back. In the box, a `$jsonSchema` validator asks for `country` and for one of the two name fields. Three levels decide what MongoDB checks:

1. `moderate` checks each insert, and each update of a document that already passes.
2. `strict` checks each insert and each update. Old documents that fail stay in the collection.
3. `constraint`, new in MongoDB 9.0, also promises that each document passes.

On the test Mac, the insert of a new record with `Name` failed with `Document failed validation`. The change to `constraint` failed too, and it named the old record: `First offending document _id: "M-0077"`. After a `$rename` of that one field, the change worked.

Schema-on-read is good when records differ, such as forms that change by country. When all records have one shape, let the store check it in one place.

Next action: run the box, and read which document the store names in its error."""

ALLOW = ("A shop record goes to the store and then to the reader. With schema-on-write, the store checks the record "
         "against its rules, and the reader trusts it. With schema-on-read, the store keeps the record as it is, and "
         "the reader checks the shape.")


def check_at(store):
    def draw(s, x, y):
        s.card(x + 4, y + 20, 92, 46, "record", "peach", sub="Name: ...")
        s.card(x + 114, y + 20, 92, 46, "store", "mint" if store else "lilac", sub="checks" if store else "keeps all")
        s.card(x + 224, y + 20, 92, 46, "reader", "sky" if store else "acc", sub="trusts" if store else "checks")
        s.line(x + 98, y + 43, x + 108, y + 43, "ln", True)
        s.line(x + 208, y + 43, x + 218, y + 43, "ln", True)
        s.text(x + 160, y + 96, "the rule lives in the store" if store else "the rule lives in each reader", "cap sm mute")
    return draw


FIG1 = figure(
    "A store that checks nothing moves the schema into each reader",
    "Where the rule \"a shop has a name\" is checked. A card is one program or one record.",
    compare(ALLOW, 110, ("Schema-on-write", check_at(True)), ("Schema-on-read", check_at(False))),
    compare(ALLOW, 110, ("Schema-on-write", check_at(True)), ("Schema-on-read", check_at(False)), wide=False),
    "MongoDB 9.0.9 on the test Mac. With no validator it stored `Name`; with a validator it refused the same insert.")

TRY1 = box("javascript", "mongosh, database sfz", r"""
db.merchants.drop()
db.merchants.insertMany([
  {_id: "M-0042", name: "Northwind Bikes", country: "FR"},
  {_id: "M-0051", legalName: "Volt Electronics SARL", tradingName: "Volt", country: "FR"},
  {_id: "M-0077", Name: "Brightside Cafe", country: "IE"}
])
db.merchants.find({name: {$exists: true}}, {_id: 1})
db.runCommand({collMod: "merchants", validationLevel: "strict",
  validator: {$jsonSchema: {required: ["country"], anyOf: [{required: ["name"]}, {required: ["legalName"]}]}}})
db.merchants.insertOne({_id: "M-0080", Name: "Typo Shop", country: "IE"})
db.runCommand({collMod: "merchants", prepareConstraintValidationLevel: true})
db.runCommand({collMod: "merchants", validationLevel: "constraint", validationAction: "error"})
db.merchants.updateOne({_id: "M-0077"}, {$rename: {Name: "name"}})
db.runCommand({collMod: "merchants", validationLevel: "constraint", validationAction: "error"})
""")

# ------------------------------------------------------------------ part 3
S2 = """Put the question at the start of the row key. Bigtable keeps all rows sorted by key, so the rows that share a prefix sit next to each other, and one range read returns them.

The question is "the payments of shop M-0042 on 2026-11-07". Use the key `M-0042#2026-11-07T08:15:03#pay-81701`: the shop, then the time, then the payment id. The rows of one shop now sit in time order, and one day is one run of rows.

A range read jumps to the first key at or after the prefix `M-0042#2026-11-07`. Then it walks forward and stops at the first key that does not match. Its cost depends on the rows that it returns, not on the size of the table. The demo `SortedRowsDemo` does this with a `TreeMap`, a sorted map of Kotlin. On the test Mac, the read returned 3 rows of 6. Put the payment id first, and the same question reads each row of the table.

Keys compare as text, character by character. So `acct#10` sorts before `acct#9`, and the demo printed `[acct#10, acct#100, acct#2, acct#9]`. Pad numbers to one width: `acct#000009` sorts before `acct#000010`.

Bigtable spreads the sorted list over machines. The paper gives the rules:

- A tablet is one range of rows, 100 to 200 MB by default. One tablet server serves many tablets, and a large tablet splits in two.
- A value has three coordinates: `(row:string, column:string, time:int64) -> string`. A column is `family:qualifier`, such as `pay:status`.
- The table is sparse. A row stores only the columns that it wrote, so a new column needs no migration.
- Each read or write under one row key is atomic. Nothing is atomic across two rows.

The price is one server for each range. While the tablets of a dead server move to another server, nobody can write those rows. Dynamo chose a different place for each key, for that reason.

Next action: run the demo, and predict the three rows of the prefix before you read them."""

ROWS = ["M-0041#2026-11-07T09:12:00#pay-81712", "M-0042#2026-11-06T23:59:58#pay-81655",
        "M-0042#2026-11-07T08:15:03#pay-81701", "M-0042#2026-11-07T09:40:27#pay-81720",
        "M-0042#2026-11-07T10:30:12#pay-81730", "M-0043#2026-11-07T08:01:44#pay-81690"]


def rows_wide():
    s = Svg(700, 214, "Six row keys in sorted order. The three keys that start with M-0042#2026-11-07 sit next to each "
                      "other, and one range read returns them: it jumps to the first one and stops after the third.")
    s.text(20, 22, "row keys, in the order of the store", "cap mute", "start")
    s.rect(12, 84, 344, 82, "card lilac")
    for i, r in enumerate(ROWS):
        s.text(20, 52 + i * 26, r, "code", "start")
    s.card(430, 88, 240, 46, "prefix M-0042#2026-11-07", "acc", sub="jump, walk 3 rows, stop")
    s.line(426, 111, 362, 111, "ln", True)
    s.text(550, 196, "the other rows are not read", "cap sm mute")
    return s.svg()


def rows_phone():
    s = Svg(340, 260, "Six row keys in sorted order. The three keys that start with M-0042#2026-11-07 sit next to each "
                      "other, and one range read returns them.")
    s.text(170, 16, "row keys, in the order of the store", "cap mute")
    s.rect(6, 74, 328, 82, "card lilac")
    for i, r in enumerate(ROWS):
        s.text(18, 42 + i * 26, r.rsplit("#", 1)[0] + "#...", "code", "start")
    s.card(84, 200, 240, 46, "prefix M-0042#2026-11-07", "acc", sub="jump, walk 3 rows, stop")
    s.line(306, 196, 306, 164, "ln", True)
    return s.svg()


FIG2 = figure(
    "The row key puts one shop's day in one run, so a range read touches 3 rows of 6",
    "The six rows of `SortedRowsDemo` in the order of the `TreeMap`. The tint marks the rows of the prefix. On a phone, `...` stands for the payment id.",
    rows_wide(), rows_phone(),
    "Output of `SortedRowsDemo` on the test Mac. Bigtable keeps its rows in this order, cut into tablets of 100 to 200 MB.")

# ------------------------------------------------------------------ part 4
S3 = """Hash each key, and walk clockwise on a ring to the next N machines. Dynamo does this, and when a machine is down, the next healthy machine takes the write and keeps a note for the owner.

Amazon built Dynamo for the cart of its shop. "Add to cart" must work while machines fail, and the paper measures speed at the 99.9th percentile. Dynamo calls each machine a node.

Why a ring, and not `hash(key) mod 4`? With `mod`, a fifth node changes the remainder of most keys, so most data moves at once. On a ring, each node takes the position of the hash of its name. A key belongs to the first node clockwise from the hash of the key. A new node takes keys only from its neighbour. That trick is consistent hashing.

The demo `PreferenceListDemo` places six nodes with MD5, the hash of the paper. On the test Mac, `pay-81723` hashed to 79.0% of the ring, and its N = 3 nodes were `node-E`, `node-A` and `node-B`. The paper calls that list the preference list.

The demo shows one more fact. With one position for each node, `node-E` owns the arc from 50.3% to 94.9%: almost half of the keys. The paper fixes this with virtual nodes: each node takes many positions.

A write does not wait for all N copies. It waits for W nodes, and a read asks R nodes. With R + W greater than N, such as 2 + 2 against 3, each read meets one node with the latest write.

When `node-E` is down, the write goes to the first three healthy nodes: `node-A`, `node-B` and `node-D`. `node-D` keeps the write with a hint, and it hands the write to `node-E` when `node-E` comes back. The paper calls this a sloppy quorum with hinted handoff.

The price is conflicts. Two copies can get different writes. Dynamo tags each version with a vector clock and gives both to the cart code to merge. The paper says that an added item is never lost, but a deleted item can come back.

DynamoDB, the AWS service, is not this design. Its 2022 paper says that each partition holds one range of keys, and its copies elect a leader with Multi-Paxos. Only the leader takes writes.

Next action: run the demo, and walk clockwise from 79.0% to the three nodes by hand."""


def ring(down):
    """The six nodes in ring order (not to scale) and the key pay-81723. down: node-E is down."""
    order = ["node-A", "node-B", "node-D", "node-C", "node-F", "node-E"]

    def draw(s, x, y):
        cx, cy = x + 160, y + 112
        s.out.append(f'<ellipse class="axis" cx="{cx:g}" cy="{cy:g}" rx="112" ry="84"/>')
        home = {"node-E", "node-A", "node-B"} if not down else {"node-A", "node-B", "node-D"}
        for k, n in enumerate(order):
            a = math.radians(k * 60)
            nx, ny = cx + 112 * math.sin(a), cy - 84 * math.cos(a)
            if down and n == "node-E":
                s.card(nx - 37, ny - 23, 74, 46, n, "stone", sub="down")
            elif down and n == "node-D":
                s.card(nx - 45, ny - 23, 90, 46, n, "acc", sub="hint for E")
            else:
                s.card(nx - 37, ny - 15, 74, 30, n, "lilac" if n in home else "")
        s.card(cx - 52, cy - 15, 104, 30, "pay-81723", "peach")
        s.text(cx, cy + 32, "first 3 healthy" if down else "next 3 clockwise", "cap sm mute")
    return draw


L3 = ("Two versions of one write on a ring of six nodes, in ring order A, B, D, C, F, E. With all nodes up, the key "
      "pay-81723 goes to node-E, node-A and node-B. With node-E down, it goes to node-A, node-B and node-D, and node-D "
      "keeps a hint for node-E.")
FIG3 = figure(
    "When node-E is down, node-D takes the write of pay-81723 and keeps a hint",
    "One key on the ring of `PreferenceListDemo`, N = 3. A tinted node holds a copy. Ring order, not to scale.",
    compare(L3, 224, ("All nodes up", ring(False)), ("node-E down", ring(True))),
    compare(L3, 224, ("All nodes up", ring(False)), ("node-E down", ring(True)), wide=False),
    "Output of `PreferenceListDemo` on the test Mac (MD5, one position for each node). The rule comes from the Dynamo paper, section 4.6.")

# ------------------------------------------------------------------ part 5
S4 = """Choose a family by the question that you must make cheap. The shape that a store keeps decides which questions are cheap and what the store can check.

| Family | You store | You find it by | In this track |
|---|---|---|---|
| Key-value | a value, or an item of named fields | its key | DynamoDB |
| Wide-column | sorted rows in partitions | the partition key, then a slice | Cassandra 5.0 |
| Document | JSON-like documents | any field with an index | MongoDB 9.0 |
| Graph | nodes and their connections | a start node, then a walk | SQL and Neo4j |

Key-value is Dynamo: `put(key, value)` and `get(key)`, and the value is a closed box. Once the value has fields, your code unpacks it, and the store cannot find anything by a field. So DynamoDB stores items with named fields and a sorted second part of the key. The lessons on DynamoDB use it.

Wide-column is Bigtable: a sorted part of the key, and rows that carry their own columns. The name misleads. A column store keeps the values of one column together on disk, for reports. A wide-column store keeps the rows of one partition together.

Document stores see inside the value, so one document can hold a payment with its refunds: locality for free. A graph store keeps the connections themselves, such as "this account uses this phone".

Two claims about NoSQL are wrong. "No schema": each store here asks for a key, and part 2 showed MongoDB refuse a bad document. "No transactions": DynamoDB, MongoDB and Cassandra each have a form of them, and the lesson on DynamoDB transactions runs one.

Tables still win when the questions are not known in advance, or when reports need joins. They also win when a rule covers many rows, such as a ledger whose two sides must balance. Each family here asks you to know the questions before you choose the key.

Next action: do the box, and write a family and a key for each of the four needs."""

# ------------------------------------------------------------------ the record
L = {
 "id": "model-01",
 "format": 2,
 "title": "Why other data models exist: Bigtable, Dynamo and the families",
 "minutes": 60,
 "goal": "By the end, you can name the three limits of a table, and say where the schema goes when a store checks nothing. You can also design a sorted row key, place a key on a Dynamo ring, and choose a family for a question.",
 "before": [
  {"id": "found-05", "idea": "Past one machine, you split the data over machines that share nothing and talk only over the network."},
  {"id": "sql-02", "idea": "Normalization stores each fact once, in its own table, so one screen can need several tables."},
  {"id": "sql-09", "idea": "PostgreSQL keeps JSON documents in `jsonb` columns, with no fixed set of fields."}
 ],
 "warmup": {
  "q": "A MongoDB 9.0 collection holds an old shop record with `Name` in place of `name`. You add a validator that asks for `name`, and then you ask for the level `constraint`. What occurs?",
  "options": ["The change works, and the old record stays as it is",
              "The change fails, and the error names the old record",
              "The change works, and MongoDB renames the field for you",
              "The change works, and MongoDB deletes the old record"],
  "answer": 1,
  "why": "On the test Mac, MongoDB 9.0.9 refused the change with `Cannot upgrade validationLevel to 'constraint'` and `First offending document _id: \"M-0077\"`. The level `constraint` promises that each document passes, so the store checks the old ones first. `strict` and `moderate` let old documents stay."
 },
 "sections": [
  {"h": "Tables make three things hard: changing shape, keeping data together, growing past one machine", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: ALTER TABLE", "url": "https://www.postgresql.org/docs/18/sql-altertable.html", "kind": "docs"}],
   "try": {"title": "Time three changes of a table", "minutes": 4,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open psql: `docker compose -f env/postgres.yml exec db psql -U sfz`.",
              "Run the box. The INSERT of 1,000,000 rows takes about 3 seconds.",
              "Compare the three times, and the three file numbers."],
    "code": TRY0,
    "expect": "On the test Mac, the first run printed this (an excerpt: the setup and the other SELECT times are left out):\n\n```text\n file_before\n-------------\n       17617\nTime: 0.451 ms\n file_after_add\n----------------\n          17617\nTime: 2085.626 ms (00:02.086)\nTime: 808.803 ms\n file_after_type\n-----------------\n           17630\n```\n\nThe 0.451 ms is the `ADD COLUMN`, 2,085 ms is the `UPDATE`, and 808 ms is the change of type. The file number stays after `ADD COLUMN` and changes after the change of type. Your numbers can be different."}},
  {"h": "Schemaless stores: the schema moves into the code that reads", "body": S1, "figure": FIG1,
   "refs": [{"title": "MongoDB: Specify the validation level", "url": MONGO_LEVEL, "kind": "docs"}],
   "try": {"title": "Give a document store its rules back", "minutes": 5,
    "steps": ["From the `labs` folder, start MongoDB: `docker compose -f env/mongo.yml up -d --wait`.",
              "Open mongosh: `docker compose -f env/mongo.yml exec mongo mongosh sfz`.",
              "Run the box one line at a time. Read the result of each line.",
              "Write which line fails and which document the error names."],
    "code": TRY1,
    "expect": "The three documents go in. The `find` for `name` returns only `[ { _id: 'M-0042' } ]`. The insert of `M-0080` fails:\n\n```text\nMongoServerError: Document failed validation\nAdditional information: {\n  failingDocumentId: 'M-0080',\n```\n\nThe first change to `constraint` fails:\n\n```text\nMongoServerError[Location12370902]: Cannot upgrade validationLevel to 'constraint': the collection contains documents that do not satisfy the validator. First offending document _id: \"M-0077\"\n```\n\nAfter the `$rename` (`modifiedCount: 1`), the same command returns `ok: 1`. MongoDB 9.0.9 on the test Mac."}},
  {"h": "Bigtable: keep the keys sorted, then cut them into ranges", "body": S2, "figure": FIG2,
   "refs": [{"title": "Chang et al.: Bigtable (OSDI 2006)", "url": BIGTABLE, "kind": "read"}],
   "try": {"title": "See the order that a row key gives", "minutes": 3,
    "steps": ["Read `SortedRowsDemo.kt`. It puts six rows into a `TreeMap` in the order that the payments came.",
              "Write the order that you expect, and the rows of the prefix `M-0042#2026-11-07`.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Explain why `acct#10` comes before `acct#9`."],
    "code": kt(D + "SortedRowsDemo.kt", "sfz.model.l01.demo.SortedRowsDemoKt"),
    "expect": "```text\nAll rows, in the order the map keeps them:\n  M-0041#2026-11-07T09:12:00#pay-81712  450 EUR\n  M-0042#2026-11-06T23:59:58#pay-81655  999 EUR\n  M-0042#2026-11-07T08:15:03#pay-81701  18000 EUR\n  M-0042#2026-11-07T09:40:27#pay-81720  7300 EUR\n  M-0042#2026-11-07T10:30:12#pay-81730  4250 EUR\n  M-0043#2026-11-07T08:01:44#pay-81690  1200 EUR\nRows starting with M-0042#2026-11-07:\n  M-0042#2026-11-07T08:15:03#pay-81701  18000 EUR\n  M-0042#2026-11-07T09:40:27#pay-81720  7300 EUR\n  M-0042#2026-11-07T10:30:12#pay-81730  4250 EUR\nUnpadded: [acct#10, acct#100, acct#2, acct#9]\nPadded:   [acct#000002, acct#000009, acct#000010, acct#000100]\n```\n\nThe character `1` sorts before `9`, so text order is not number order."}},
  {"h": "Dynamo: hash keys onto a ring and keep writing through failures", "body": S3, "figure": FIG3,
   "refs": [{"title": "DeCandia et al.: Dynamo (SOSP 2007)", "url": DYNAMO, "kind": "read"},
            {"title": "Elhemali et al.: Amazon DynamoDB (USENIX ATC 2022)", "url": DDB, "kind": "read"}],
   "try": {"title": "Place payment keys on an MD5 ring", "minutes": 4,
    "steps": ["Read `PreferenceListDemo.kt`. It places six nodes at the MD5 hash of their names.",
              "Run the demo from the `labs` folder with the command of the box.",
              "Check one key by hand: walk clockwise from its percentage to the next three nodes. After 100%, go on from 0%.",
              "Before you read the last line, write which node stands in for `node-E`."],
    "code": kt(D + "PreferenceListDemo.kt", "sfz.model.l01.demo.PreferenceListDemoKt"),
    "expect": "```text\nRing (clockwise):\n  node-A at   0.1%\n  node-B at  21.2%\n  node-D at  26.2%\n  node-C at  42.2%\n  node-F at  50.3%\n  node-E at  94.9%\npay-81723 hashes to  79.0%: stored on [node-E, node-A, node-B]\npay-81724 hashes to   1.8%: stored on [node-B, node-D, node-C]\nACCT#A-1001 hashes to  48.6%: stored on [node-F, node-E, node-A]\nnode-E is down. pay-81723 goes to [node-A, node-B, node-D]; node-D keeps a hint for node-E\n```\n\nMD5 gives the same positions on each computer, so your output is the same."}},
  {"h": "The families: what you store decides what you can ask", "body": S4,
   "no_figure": "The four families have the same four properties (what you store, how you find it, the store of the track), so the part gives them as a table.",
   "try": {"title": "Choose a family for four needs", "minutes": 4,
    "steps": ["Read the four needs. (a) Check an idempotency key in under 5 ms, 20,000 times a second.",
              "(b) Store sign-up forms whose fields change by country. (c) Find accounts that share a phone with a known fraud account.",
              "(d) Show the newest 50 payments of one shop. For each need, write a family and the key."],
    "expect": "(a) Key-value, with the idempotency key as the key: one `get` and one conditional `put`. (b) Document, with the shop id as the key and a validator for the fields that each form has. (c) Graph, from the fraud account, a walk of two steps through the phone. (d) Wide-column, with the shop as the partition key and the time as the sorted part, newest first. A relational table with the right index can also serve (b) and (d)."}}
 ],
 "analogy": "A supermarket keeps each kind of product in one aisle, in order along the shelf. \"All the pasta\" is a walk down one aisle: that is a range read on a sorted key, and each aisle is a tablet. \"Everything on special offer\" is a walk through each aisle, because the shelves are not in order of offer: that is a scan. The family of a store is the way that it fills its shelves. The picture breaks at copies: a tin sits in one place, and Dynamo keeps each key on three nodes.",
 "in_your_world": "You meet these designs when a service outgrows one PostgreSQL server, or when a team proposes DynamoDB, Cassandra or MongoDB. Ask for the list of questions first, and check that each question starts with the key. Under a Kafka partition, a Redis Cluster slot or a DynamoDB partition, you find the hash or the range of this lesson. A `jsonb` column with no CHECK is schema-on-read inside PostgreSQL, and each reader of it carries the schema.",
 "mistake": "The usual mistake is to choose the store before the questions. The team picks a hash key such as the payment id, and then the first support screen asks for one shop's payments. The store must scan each partition, or the team copies the data into a second table later. Write the questions first, and put the first part of each question at the start of the key.",
 "compare": {
  "title": "The rule \"a shop has a name\" in two places",
  "a": {"label": "In the reader", "lang": "kotlin", "title": "SchemaOnReadDemo.kt",
        "src": "// each program that reads shops repeats this\nfun displayName(d: Document): String =\n    d.getString(\"tradingName\") ?: d.getString(\"legalName\") ?: d.getString(\"name\") ?: \"<no name>\"\n"},
  "b": {"label": "In the store", "lang": "javascript", "title": "mongosh",
        "src": "// one place, for each writer\ndb.runCommand({collMod: \"merchants\", validationLevel: \"strict\",\n  validator: {$jsonSchema: {required: [\"country\"],\n    anyOf: [{required: [\"name\"]}, {required: [\"legalName\"]}]}}})\n"},
  "note": "The reader version runs in each program and finds a bad record late: `SchemaOnReadDemo` printed `<no name>` for M-0077 on the test Mac. The store version refuses the bad record at the write, once, for each program."
 },
 "worked": {
  "title": "Design a row key for \"the newest 50 payments of a shop\"",
  "steps": [
   {"say": "Write the question first. A sorted store does two cheap things: get one row, and read a range of rows in key order. So the answer must be one range.", "lang": "text",
    "code": "access pattern: merchant = M-0042, newest first, stop after 50"},
   {"say": "First try: the payment id as the key. The rows of one shop sit among the rows of all shops, so the question reads the full table.", "lang": "text",
    "code": "pay-81655  pay-81690  pay-81701  pay-81712  pay-81720 ...\n# M-0042 rows sit among the rows of each other shop"},
   {"say": "Second try: shop, then time, then payment id. One prefix read now covers M-0042. But the rows come oldest first, so the newest 50 sit at the end of the range.", "lang": "kotlin",
    "code": "fun rowKey(merchantId: String, at: Instant, paymentId: String) =\n    \"$merchantId#$at#$paymentId\"   // oldest first"},
   {"say": "Third try: store the time reversed. `Long.MAX_VALUE` minus the epoch milliseconds gets smaller as time goes on, so the newest row sorts first. Pad it to 19 digits, because keys compare as text.", "lang": "kotlin",
    "code": "fun rowKey(merchantId: String, at: Instant, paymentId: String): String {\n    val reversed = Long.MAX_VALUE - at.toEpochMilli()   // later time, smaller number\n    return \"$merchantId#${\"%019d\".format(reversed)}#$paymentId\"\n}"},
   {"say": "Check the keys of three payments of 2026-11-07. The latest payment has the smallest number, so a prefix read of `M-0042#` with a limit of 50 stops after the newest 50. The price: each new write of M-0042 goes to the start of one range, on one server.", "lang": "text",
    "code": "M-0042#9223370242807363807#pay-81730   10:30:12, read first\nM-0042#9223370242810348807#pay-81720   09:40:27\nM-0042#9223370242815472807#pay-81701   08:15:03"}
  ]
 },
 "lab": {
  "title": "Build a tiny Bigtable: one sorted map of cells",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/model/l01/MiniBigtable.kt"],
  "run": "./gradlew :nosql:test --tests 'sfz.model.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. The lab is plain Kotlin, with no Docker. On the test Mac, all 7 tests failed with `NotImplementedError`.",
   "Write `CellKey.compareTo`: row ascending, then column ascending, then timestamp descending. The first test passes.",
   "Write `put`: refuse an unknown family, insert the cell, and drop the versions after `maxVersions`.",
   "Write `versions`: start at `CellKey(row, column, Long.MAX_VALUE)` and walk while the row and the column match. `get` uses it.",
   "Write `readRow` and `scan`: jump to the first key, and stop at a key that does not match. All 7 pass."
  ],
  "hints": [
   "`CellKey(row, \"\", Long.MAX_VALUE)` is the first possible key of a row, because `\"\"` sorts before each column and the largest timestamp sorts first.",
   "`cells.tailMap(from, true).entries.asSequence().takeWhile { ... }` walks forward from `from` and never touches the rest of the map.",
   "In `readRow`, compare the row with `==`: row `pay-10` starts with `pay-1`, and the test checks that you leave it out. In `put`, collect the old keys into a list first, then remove them."
  ],
  "done_when": "All 7 tests in `MiniBigtableTest` pass."
 },
 "drill": {
  "title": "A newest-first row key from memory",
  "minutes": 4,
  "prompt": "Close the lesson. Write a Kotlin function `rowKey(merchantId: String, at: Instant, paymentId: String): String` whose keys make a prefix read of `\"$merchantId#\"` return the payments of that shop newest first. Then write one sentence on why the number has a fixed width. Compare with the answer.",
  "answer": {"lang": "kotlin", "src": "fun rowKey(merchantId: String, at: Instant, paymentId: String): String {\n    // later time, smaller number, so it sorts first\n    val reversed = Long.MAX_VALUE - at.toEpochMilli()\n    // keys compare as text, and \"10\" sorts before \"9\", so each number has the same width\n    return \"$merchantId#${\"%019d\".format(reversed)}#$paymentId\"\n}\n"}
 },
 "recap": [
  "A table makes three things hard: a change of shape, locality, and size past one machine. On 1,000,000 rows, a change of type took 809 ms.",
  "A store that checks nothing moves the schema into each reader. MongoDB 9.0 takes the check back with a validator and the level `constraint`.",
  "Bigtable keeps row keys sorted and cut into tablets, so the key decides which question is one range read.",
  "Dynamo hashes keys onto a ring, keeps N copies, and lets a healthy node keep a hinted write for a node that is down.",
  "A family is a promise about which questions are cheap: key-value, wide-column, document or graph."
 ],
 "quiz": [
  {"q": "A Bigtable-style table uses the row key `paymentId#merchantId`. Support asks for the payments of shop M-0042 from today. What must the store do?",
   "options": ["Use the index that Bigtable keeps on each part of the key", "Read each row, because the shop is not at the start of the key",
               "Read one tablet, because each shop lives on one tablet", "Filter by column family on the server, with no row read"],
   "answer": 1,
   "why": "Rows sort by the full key as text, so only the start of the key gives one range. With the payment id first, the rows of M-0042 sit on each tablet. Bigtable keeps no index on the parts of a key, and a column family groups columns, not rows."},
  {"q": "Dynamo with N = 3. Clockwise from the hash of a key, you meet nodes D, E, F and G. D is down when a write for the key comes. Where does the write go?",
   "options": ["To E, F and G, and G keeps a hint for D", "Nowhere: the store refuses it until D is back",
               "To E and F only, with W set to 2 for this write", "To C, the node before the key on the ring"],
   "answer": 0,
   "why": "Dynamo writes to the first N healthy nodes clockwise. G does not own the key, so it keeps the write with a hint and hands it to D later. A refusal breaks the one promise of Dynamo, that a write goes through. The walk is always clockwise, so C is not in it."},
  {"q": "Which statement about Amazon DynamoDB is true, by its 2022 paper?",
   "options": ["It is the system of the 2007 Dynamo paper, run by AWS", "It returns versions in conflict to your code, with vector clocks",
               "The copies of a partition elect a leader that takes the writes", "It has no partition key, so any node can store any item"],
   "answer": 2,
   "why": "The 2022 paper says that each partition has copies in several Availability Zones, and they elect a leader with Multi-Paxos. Only the leader takes writes and strongly consistent reads. DynamoDB kept the name and some ideas of Dynamo, but not its leaderless design or its vector clocks."},
  {"q": "A team runs `ALTER TABLE payments ALTER COLUMN amount TYPE numeric(20,2)` on a large PostgreSQL table during the day. Why is this a risk, when `ADD COLUMN` on the same table took under a millisecond?",
   "options": ["A change of type locks the catalog only, and it fails often",
               "A change of type is a new file: PostgreSQL copies each row",
               "A change of type runs as a background job that fills the disk",
               "A change of type makes a NULL in each row, as ADD COLUMN does"],
   "answer": 1,
   "why": "On the test Mac, the change of type on 1,000,000 rows took 0.60 to 0.85 seconds and gave the table a new file. `ADD COLUMN` changed only the catalog. The PostgreSQL docs say that this rewrite holds an ACCESS EXCLUSIVE lock. So each read and write of the table waits for the full copy.",
   "from": "sql-10"},
  {"q": "A MongoDB collection has a validator at the level `strict`. An old document fails the rules. A program updates one field of that document. What occurs?",
   "options": ["The update works, because `strict` checks only inserts", "The update fails, because `strict` checks each update",
               "MongoDB fixes the document, and then it applies the update", "The update works, and MongoDB logs a warning"],
   "answer": 1,
   "why": "On the test Mac, an update of the old document failed with `Document failed validation` at `strict`, and the same update worked at `moderate`. `moderate` skips the check for documents that already fail. Only `constraint` promises that no failing document is in the collection."}
 ],
 "terms": [
  {"term": "Schema-on-read", "plain": "The store keeps each record as it comes, and each reader decides what the fields mean."},
  {"term": "Schema-on-write", "plain": "The store checks each record against its rules when you write it, and refuses a record that does not fit."},
  {"term": "Locality", "plain": "Data that one request reads together is stored in one place."},
  {"term": "Row key and range read", "plain": "The sorted key of a Bigtable row, and a read of the run of rows that share a prefix."},
  {"term": "Tablet", "plain": "One range of sorted rows in Bigtable, served by one tablet server."},
  {"term": "Consistent hashing", "plain": "Keys and nodes on one hash ring; a key belongs to the next node clockwise."},
  {"term": "Preference list", "plain": "The N nodes that store a key in Dynamo, clockwise from its hash."},
  {"term": "Hinted handoff", "plain": "A stand-in node keeps a write for a node that is down, and hands it over later."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"We use MongoDB, so we do not need a schema.\" Explain where the schema is now, what the store can still check, and what you suggest.",
  "answer": "The schema is still there: it moved into each program that reads the collection. Each reader must know each shape that the data ever had, and a typo such as `Name` shows up late, as a blank on a screen. MongoDB can check a `$jsonSchema` validator at each write. I suggest a validator for the fields that each record must have, and the level `constraint` when the old documents pass."
 },
 "deeper": {
  "minutes": 10,
  "body": "Section 4 of the Dynamo paper has a table of each problem with its technique. Consistent hashing splits the data. Vector clocks let each write go through. Sloppy quorum and hinted handoff cover a node that is down for minutes. Merkle trees cover a node that is gone, and gossip tells which nodes are alive. The tracks \"Replication\" and \"Partitioning\" build each one.\n\nBigtable leans on two other Google systems. It keeps its log and its files in GFS, a file system that many machines share, so a dead tablet server loses no data. It uses Chubby, a lock service, so that only one master runs. Recovery moves the tablets to another server. Dynamo keeps live copies and goes on with the writes.\n\nThe DynamoDB paper explains the mix: it took the incremental scaling of Dynamo and the table model of SimpleDB. The lesson \"DynamoDB under the hood: partitions, routers and capacity\" opens it."
 },
 "sources": [
  {"title": "Chang et al.: Bigtable: A Distributed Storage System for Structured Data (OSDI 2006)", "url": BIGTABLE},
  {"title": "DeCandia et al.: Dynamo: Amazon's Highly Available Key-value Store (SOSP 2007)", "url": DYNAMO},
  {"title": "Elhemali et al.: Amazon DynamoDB: A Scalable, Predictably Performant, and Fully Managed NoSQL Database Service (USENIX ATC 2022)", "url": DDB},
  {"title": "MongoDB: Specify the validation level", "url": MONGO_LEVEL},
  {"title": "PostgreSQL 18: ALTER TABLE", "url": "https://www.postgresql.org/docs/18/sql-altertable.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/model01_stage.py)
from model01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/model-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
