#!/usr/bin/env python3
"""The story video of batch-04, "Hive: SQL on files, partitions and the metastore": writes content/story/batch-04.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch04_stage.py): the same archive room, the
same people and the same objects, and it plays alone.

The plan:
- The place: the archive room of your card company. One cupboard holds one shoebox of receipts for each day of November, with the day on its lid, and a list of the boxes inside the door.
- The people: Mia, an analyst who asks questions with SQL, and Omar, whose nightly job fills the boxes.
- The stake: three silent faults. A bad file lands unchecked and the next query fails; a question by the time on each receipt opens every box; a box that is not on the list shows 0 rows. Nothing reports any of them.
- Steps 1 to 6 (part 1): the room and the stake; the three facts that SQL needs and read_parquet in each query; Hive (VLDB 2009) puts the name, schema and place in the metastore; a copied file adds rows with no INSERT (2,000 to 3,000); '12.50 EUR' fails the next query, and PostgreSQL 18.7 rejects it at INSERT (schema on read); external and managed tables.
- Steps 7 to 10 (part 2): one box for each day (dt=2026-11-03), the value in the path only; PartitionPruningDemo: 1/8 files against all 8; the plan line Scanning Files and the usual mistake (a filter on created_at); few values for a partition column (1,095 against 54,750,000 directories).
- Steps 11 to 14 (part 3): the first fix that fails, a listing of the shelf before each question (1,000 keys a request, 30 requests in a row); a sequence diagram of one query with the Hive Metastore and its database; MetastoreDemo (0 rows, 70,000 after MSCK REPAIR, 2026-11-08 from 0 to 10,000 after ADD PARTITION); the writing job registers its own day.
- Steps 15 to 18 (part 4): a day of 200 files is half visible, and SET LOCATION on a fresh directory; the listing stays and 350 small files take about 8 times as long as 7; how to do it on your computer; the return, with Iceberg and Delta Lake.
- The first fix that fails: ask by created_at, or list the shelf before each question. Both give the right answer and read too much.
- The turn: ask by the lid (dt), and keep the list of boxes in the door (the metastore); the job that writes a day registers it.
- The real thing: SchemaOnReadDemo, PartitionPruningDemo, MetastoreDemo and SmallFilesDemo and their output, the psql error, PaymentsLake of the lab, the layouts of the worked example, in code panels and one sequence diagram.
- The cost or the limit: Hive tracks directories, not files: a write is not atomic, each query still lists its directories, and small files cost more than their bytes. Table formats keep a list of each file.
- The return: the next morning Mia asks by the lid and opens one box. In your code, look for the dt filter in each dashboard query (EXPLAIN), for a new day with zero rows, and for days with thousands of tiny files.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch04_stage import STAGE, WEEK, EIGHT, LIST7   # noqa: E402
from flat import seq                                    # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = Path(__file__).parent / "runs" / "batch-04"
LESSON = json.loads((ROOT / "content/lessons/batch-04.json").read_text())


def _try_text(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


SRC = {
    "lake": (LAB / "solution/kotlin/sfz/batch/l04/PaymentsLake.kt").read_text(),
    "test": (LAB / "test/kotlin/sfz/batch/l04/PaymentsLakeTest.kt").read_text(),
    "box1": _try_text(0), "box2": _try_text(1), "box3": _try_text(2), "box4": _try_text(3),
    "worked": "\n".join(s["code"] for s in LESSON["worked"]["steps"]),
    "text": ("\n".join(s["body"] + "\n" + "\n".join(s.get("try", {}).get("steps", [])) for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake", "analogy"))
             + "\n" + "\n".join(LESSON["lab"]["steps"] + LESSON["lab"]["files"] + LESSON["lab"]["hints"])
             + "\n" + LESSON["lab"]["done_when"]).replace("`", ""),
    "task": "cd labs && " + LESSON["lab"]["run"],
}
for f in RUN.glob("*.txt"):   # the raw measured output of the demos and the lab on the test Mac
    SRC["run_" + f.stem] = f.read_text()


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


OC, CM, MD = "oc", "cm", "md"
BASE = ["cup", "omar", "mia"]
SHUT = {"days": WEEK, "listed": LIST7, "open": [], "bad": None, "half": None, "tiny": [], "fresh": None}
START = {"cup": SHUT}
S8 = {"cup": dict(SHUT, days=EIGHT, listed=EIGHT)}

things = json.loads(json.dumps(STAGE["things"]))
# deeper steps: the database behind the Hive Metastore, at the front on the centre line
things["db"] = {"kind": "Cylinder", "at": [-2, 2], "phone": None, "name": "Metastore database", "tag": "over"}
links = json.loads(json.dumps(STAGE["links"]))

SEQ_QUERY = seq(["Mia's engine", "Metastore", "Storage"], [
    {"from": "Mia's engine", "to": "Metastore", "label": "table payments?"},
    {"from": "Metastore", "to": "Mia's engine", "label": "schema, location", "kind": "reply"},
    {"from": "Mia's engine", "to": "Metastore", "label": "partitions, dt = 11-03?"},
    {"from": "Metastore", "to": "Mia's engine", "label": "dt=2026-11-03/", "kind": "reply"},
    {"from": "Mia's engine", "to": "Storage", "label": "list dt=2026-11-03/"},
    {"from": "Storage", "to": "Mia's engine", "label": "1 file", "kind": "reply"},
    {"from": "Mia's engine", "to": "Storage", "label": "read part-00000"},
], label="One query on a Hive table: the metastore gives the schema and the one partition, then the engine lists and reads it")

STORY = {
    "slug": "batch-04", "lesson": "batch-04", "section": 0,
    "title": "Day boxes and a list in the door: Hive tables",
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
        # ================= part 1: a folder plus a description is a table
        {"part": 0, "title": "One shoebox for each day, and three silent faults",
         "chips": ["A folder of Parquet files", "Mia asks with SQL", "Three faults, no error"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "Welcome to the archive room of your card company. One cupboard holds one shoebox of receipts for each day.",
              "mark": ["cup"], "notes": [["top", "one box for each day", "sand"]]},
             {"say": "The day is on the lid of each box. Each night, Omar fills the box of that day.",
              "mark": ["omar"], "move": [[OC, "write", 0]], "notes": [["left", "Omar fills the boxes", "sand"]]},
             {"say": "Mia is an analyst. She asks questions about the payments, such as the total of one day.",
              "mark": ["mia"], "move": [[CM, "req", 0]], "notes": [["right", "Mia asks questions", "sand"]]},
             {"say": "In this room, three things go wrong, and nothing reports an error. Make a guess: what can they be?",
              "mark": ["cup"]},
         ]},
        {"part": 0, "title": "SQL needs a name, a schema and a place",
         "chips": ["`read_parquet('/lake/...')`", "Fifty analysts copy one path", "A moved folder breaks each query"],
         "show": BASE, "set": START,
         "code": {"title": "a DuckDB query", "lines": cut("text",
             "FROM read_parquet(",
             "  '/lake/payments/*.parquet')")},
         "beats": [
             {"say": "In the code, each box is a folder of Parquet files. The files hold data, but SQL needs three more facts.",
              "mark": ["cup"]},
             {"say": "It needs a name, such as payments, and the columns with their types: the schema. It also needs the place and the format of the files.",
              "mark": ["cup"], "notes": [["top", "name, schema, place", "plain"]]},
             {"say": "DuckDB can take all three in the query, with `read_parquet` and the path.",
              "voice": "Duck D B can take all three in the query, with read parquet and the path.",
              "mark": ["mia"], "line": [0, 1]},
             {"say": "That works for one person. With fifty analysts, each one copies the path into each query.",
              "mark": ["mia"]},
             {"say": "Then somebody moves the folder, and each saved query breaks.",
              "mark": ["cup"], "notes": [["top", "a moved folder breaks queries", "danger"]]},
         ]},
        {"part": 0, "title": "Hive keeps the list in the door",
         "chips": ["The Hive paper, VLDB 2009", "The metastore: name, schema, place", "Files and list kept apart"],
         "show": BASE, "set": START,
         "code": {"title": "MetastoreDemo.kt", "lines": cut("box3",
             "CREATE TABLE payments (payment_id BIGINT,",
             "  merchant_id INT, card_country STRING,",
             "  amount_cents BIGINT,",
             "  created_at TIMESTAMP, dt STRING)",
             "USING parquet PARTITIONED BY (dt)",
             "LOCATION '${lake.absolutePath}'")},
         "beats": [
             {"say": "At Facebook, each question needed a MapReduce program. The Hive paper calls such programs hard to maintain and reuse.",
              "mark": ["mia"]},
             {"say": "Hive let analysts write SQL in place of programs. Its paper came out in two thousand nine.",
              "mark": ["mia"], "notes": [["top", "Hive: SQL on files", "plain"]]},
             {"say": "Hive kept the description of each table in a small relational database, the metastore.",
              "mark": ["cup"], "line": [0, 1, 2, 3]},
             {"say": "In the story, the metastore is the list inside the cupboard door. It gives the name, the columns and the place of the boxes.",
              "mark": ["cup"], "line": [5], "notes": [["top", "the list: the metastore", "sand"]]},
             {"say": "So a Hive table is two things, kept apart: the files in one directory, and one entry in the metastore.",
              "mark": ["cup"], "line": [0, 5]},
         ]},
        {"part": 0, "title": "A copied file adds rows with no INSERT",
         "chips": ["`SchemaOnReadDemo`", "2,000 rows, then 3,000", "Nothing checks the files"],
         "show": BASE, "set": START,
         "code": {"title": "Output of SchemaOnReadDemo", "lines": cut("box1 run_demo",
             "// two batches land as files;",
             "   nobody runs INSERT",
             "2 files: count_star() = 2000",
             "batch(c, File(dir, \"batch-3.parquet\"),",
             "  from = 2_000)",
             "3 files: count_star() = 3000")},
         "beats": [
             {"say": "Now the first fault. Omar copies two files into a box, and nobody runs an insert.",
              "mark": ["omar"], "line": [0, 1], "move": [[OC, "write", 0], [OC, "write", 500]]},
             {"say": "Mia counts two thousand rows, and then a third file lands. Make a guess: what does the count show now?",
              "mark": ["mia"], "line": [2], "move": [[CM, "req", 0]]},
             {"say": "It shows three thousand rows. A job that copies a file into the directory adds rows, with no insert.",
              "mark": ["cup"], "line": [3, 4, 5], "move": [[OC, "write", 0]], "notes": [["left", "2,000 rows, then 3,000", "plain"]]},
             {"say": "Nothing checks the files on the way in. So what happens to a bad file?",
              "mark": ["cup"], "notes": [["top", "no check on entry", "danger"]]},
         ]},
        {"part": 0, "title": "A bad file fails the query, not the write",
         "chips": ["`'12.50 EUR'` in `amount_cents`", "The write works", "PostgreSQL rejects it at INSERT"],
         "show": BASE, "set": START,
         "code": {"title": "DuckDB, then PostgreSQL 18.7", "lines": cut("box1 run_demo run_postgres",
             "4 files: query failed: Conversion Error",
             "...Could not convert string",
             "  '12.50 EUR' to INT64",
             "ERROR: invalid input syntax",
             "  for type bigint: \"12.50 EUR\"",
             "INSERT INTO payments VALUES",
             "  (3000, '12.50 EUR');")},
         "beats": [
             {"say": "An upstream job changes the amount to text, such as twelve point five zero euro. Omar writes the fourth file, and the write works.",
              "mark": ["omar"], "set": {"cup": dict(SHUT, bad=1)}, "move": [[OC, "write", 0]],
              "notes": [["left", "'12.50 EUR' lands", "danger"]]},
             {"say": "The next query of Mia fails. DuckDB cannot convert the text to a whole number.",
              "voice": "The next query of Mia fails. Duck D B cannot convert the text to a whole number.",
              "mark": ["mia"], "set": {"cup": dict(SHUT, bad=1)}, "line": [0, 1, 2], "move": [[CM, "req", 0]],
              "notes": [["right", "the query fails", "danger"]]},
             {"say": "That is schema on read. The engine checks the schema only when a query reads the file.",
              "mark": ["cup"], "set": {"cup": dict(SHUT, bad=1)}, "notes": [["top", "schema on read", "sand"]]},
             {"say": "PostgreSQL eighteen point seven rejected the same row at the insert. A database checks on write.",
              "voice": "Postgres eighteen point seven rejected the same row at the insert. A database checks on write.",
              "mark": ["mia"], "set": {"cup": dict(SHUT, bad=1)}, "line": [3, 4, 5, 6],
              "notes": [["right", "PostgreSQL: rejected", "mint"]]},
         ]},
        {"part": 0, "title": "An external table leaves the files on DROP",
         "chips": ["`LOCATION` makes it external", "`DROP TABLE` keeps the files", "A managed table deletes them"],
         "show": BASE, "set": START,
         "code": {"title": "PaymentsLake.kt", "lines": cut("lake",
             "// LOCATION makes it an external table:",
             "   DROP TABLE forgets it, the files stay.",
             "USING parquet",
             "PARTITIONED BY (dt)",
             "LOCATION '$root'")},
         "beats": [
             {"say": "An external table only points at its files. In the lab, the word location makes the table external.",
              "mark": ["cup"], "line": [2, 3, 4]},
             {"say": "Drop table then deletes the line on the list, and the boxes stay.",
              "mark": ["cup"], "line": [0, 1], "notes": [["top", "DROP: boxes stay", "plain"]]},
             {"say": "A managed table owns its files, and drop table deletes them too.",
              "mark": ["cup"]},
             {"say": "Lakes use external tables, because many programs share the files. Now Mia wants the total of one day.",
              "mark": ["mia"]},
         ]},
        # ================= part 2: one directory per day
        {"part": 1, "title": "One box for each day: dt=2026-11-03",
         "chips": ["`partitionBy(\"dt\")`", "One directory for each day", "The value lives in the path only"],
         "show": BASE, "set": START,
         "code": {"title": "Output of PartitionPruningDemo", "lines": cut("box2 run_demo",
             "8 files in 7 directories, for example:",
             "  dt=2026-11-01/part-00000-...",
             "  dt=2026-11-02/part-00000-...",
             "  dt=2026-11-03/part-00000-...",
             ".partitionBy(\"dt\")")},
         "beats": [
             {"say": "With one directory for the whole table, each query reads each file. After three years, a question about yesterday reads one thousand ninety-five days.",
              "mark": ["cup"], "set": {"cup": dict(SHUT, open=[0, 1, 2, 3, 4, 5, 6])},
              "notes": [["top", "1,095 days read for one", "danger"]]},
             {"say": "So Omar splits the directory, one subdirectory for each day. Each subdirectory is a partition.",
              "mark": ["omar"], "line": [0, 1, 2, 3], "move": [[OC, "write", 0]],
              "notes": [["left", "a box: one partition", "sand"]]},
             {"say": "Its name holds the day, such as D T equals the third of November. The column D T is the partition column.",
              "mark": ["cup"], "line": [3]},
             {"say": "Spark writes it with partition by. It takes D T out of the rows, so the value lives in the path only.",
              "mark": ["omar"], "line": [4], "notes": [["top", "dt: on the lid only", "plain"]]},
             {"say": "A reader turns the path back into a column. DuckDB does it with Hive partitioning, and reads D T as a date.",
              "voice": "A reader turns the path back into a column. Duck D B does it with Hive partitioning, and reads D T as a date.",
              "mark": ["mia"], "move": [[CM, "req", 0]]},
         ]},
        {"part": 1, "title": "Ask by the lid: one of eight files opens",
         "chips": ["`WHERE dt = '2026-11-03'`", "Opens 1/8 files", "`created_at` opens all 8"],
         "show": BASE, "set": START,
         "code": {"title": "Output of PartitionPruningDemo", "lines": cut("box2 run_demo",
             "WHERE dt = '2026-11-03'",
             "  -> opens 1/8 files",
             "WHERE created_at::DATE",
             "  = DATE '2026-11-03'",
             "  -> opens all 8 files")},
         "beats": [
             {"say": "The demo writes a week as eight files in seven directories. Then DuckDB plans two queries for the same day.",
              "voice": "The demo writes a week as eight files in seven directories. Then Duck D B plans two queries for the same day.",
              "mark": ["cup"]},
             {"say": "Mia asks for D T equals the third of November. She reads the lids, and she opens one box: one of eight files.",
              "mark": ["cup"], "line": [0, 1], "set": {"cup": dict(SHUT, open=[2])}, "move": [[CM, "req", 0]],
              "notes": [["top", "dt: opens 1/8 files", "mint"]]},
             {"say": "That skip is partition pruning. The engine skips each other day before it opens a file.",
              "mark": ["cup"], "set": {"cup": dict(SHUT, open=[2])}, "notes": [["top", "partition pruning", "sand"]]},
             {"say": "Then she asks for the same day by created at, the time printed on each receipt. Make a guess: how many files open?",
              "mark": ["mia"], "line": [2, 3]},
             {"say": "All eight open. The lids show only the date, and the engine cannot know that the two columns agree.",
              "mark": ["cup"], "line": [4], "set": {"cup": dict(SHUT, open=[0, 1, 2, 3, 4, 5, 6])},
              "move": [[CM, "req", 0], [CM, "req", 300], [CM, "req", 600]], "notes": [["top", "created_at: all 8 files", "danger"]]},
         ]},
        {"part": 1, "title": "The plan shows the skip; the answer does not",
         "chips": ["`EXPLAIN` and `Scanning Files`", "The usual mistake: `created_at`", "Right answer, whole table read"],
         "show": BASE, "set": START,
         "code": {"title": "PartitionPruningDemo.kt", "lines": cut("box2 text",
             "// DuckDB prints \"Scanning Files: n/total\"",
             "   only when it can skip files by",
             "   their path",
             "EXPLAIN $sql",
             "WHERE created_at >= '2026-11-29'")},
         "beats": [
             {"say": "Both answers are right, and nothing reports the extra reads. Only the plan shows the difference.",
              "mark": ["mia"]},
             {"say": "Run explain. A DuckDB plan with a line scanning files, one of eight, skipped files by their path.",
              "voice": "Run explain. A Duck D B plan with a line scanning files, one of eight, skipped files by their path.",
              "mark": ["mia"], "line": [0, 1, 2, 3], "notes": [["right", "Scanning Files: 1/8", "mint"]]},
             {"say": "A plan with no such line reads them all.",
              "mark": ["cup"], "line": [3], "set": {"cup": dict(SHUT, open=[0, 1, 2, 3, 4, 5, 6])}},
             {"say": "The usual mistake is a filter on created at alone. The query reads the whole table, and nobody sees it until the bill grows.",
              "mark": ["cup"], "line": [4], "set": {"cup": dict(SHUT, open=[0, 1, 2, 3, 4, 5, 6])},
              "notes": [["top", "nothing fails: the bill grows", "danger"]]},
             {"say": "So Mia puts D T next to the time filter, and keeps the time filter for the exact hours.",
              "mark": ["mia"], "set": {"cup": dict(SHUT, open=[2])}, "move": [[CM, "req", 0]],
              "notes": [["right", "dt next to created_at", "mint"]]},
         ]},
        {"part": 1, "title": "A partition column needs few values",
         "chips": ["Days: about 1,000 directories", "Sort by shop inside each day", "Shops: millions of tiny files"],
         "show": BASE, "set": START,
         "code": {"title": "worked example: 3 years", "lines": cut("worked",
             "dt only:",
             "  1,095 directories, ~160 MB each",
             "dt + merchant_id:",
             "  1,095 x 50,000 = 54,750,000",
             "  directories, ~3 KB each",
             ".sortWithinPartitions(\"dt\",",
             "  \"merchant_id\", \"created_at\")")},
         "beats": [
             {"say": "Which column makes a good lid? Choose a column that queries filter on, with few values.",
              "mark": ["cup"]},
             {"say": "Three years of days is about one thousand directories. A fraud team keeps four million card checks a day.",
              "mark": ["cup"], "line": [0, 1], "notes": [["top", "dt: 1,095 boxes", "mint"]]},
             {"say": "Add a shop column with fifty thousand shops, and you get almost fifty-five million directories of tiny files.",
              "mark": ["cup"], "line": [2, 3, 4], "set": {"cup": dict(SHUT, tiny=[0, 1, 2, 3, 4, 5, 6])},
              "notes": [["top", "dt + shop: 54,750,000 boxes", "danger"]]},
             {"say": "So keep D T alone, and sort the rows of each day by shop. A reader then skips most of each file.",
              "mark": ["omar"], "line": [5, 6], "notes": [["left", "sort by shop inside", "plain"]]},
             {"say": "But how does Mia know which boxes exist?",
              "mark": ["mia"]},
         ]},
        # ================= part 3: the metastore keeps the list of days
        {"part": 2, "title": "A listing of the shelf costs serial requests",
         "chips": ["`ListObjectsV2`: 1,000 keys", "30,000 partitions: 30 requests", "Each request waits for the last"],
         "show": BASE, "set": START,
         "beats": [
             {"say": "To prune, the engine needs the list of days. A first fix: Mia lists the whole shelf before each question.",
              "mark": ["mia"], "notes": [["top", "first fix: list the shelf", "plain"]]},
             {"say": "The shelf is on S three. One list request returns at most one thousand keys.",
              "voice": "The shelf is on S three. One list request returns at most one thousand keys.",
              "mark": ["cup"], "move": [[CM, "req", 0]], "notes": [["right", "1,000 keys a request", "plain"]]},
             {"say": "The next request waits for the last one. So thirty thousand hourly boxes cost thirty requests in a row, before any data.",
              "mark": ["cup"], "move": [[CM, "req", 0], [CM, "req", 350], [CM, "req", 700]],
              "notes": [["top", "30 requests in a row", "danger"]]},
             {"say": "So Hive keeps one entry for each partition in the metastore, next to the schema. The list in the door names each box.",
              "mark": ["cup"], "notes": [["top", "one line for each box", "mint"]]},
         ]},
        {"part": 2, "title": "The metastore answers first, then storage",
         "chips": ["Hive Metastore, a service", "MySQL or PostgreSQL behind it", "The engine still lists the box"],
         "flat": {"svg": SEQ_QUERY},
         "beats": [
             {"say": "The Hive Metastore is a service. Since Hive three point zero, it runs without the rest of Hive, so other engines use it as their catalog.",
              "hi": ["p:Metastore"], "n": 0},
             {"say": "Behind it is a relational database, such as MySQL or PostgreSQL. The guide says that the built-in Derby database is for simple tests only.",
              "voice": "Behind it is a relational database, such as My S Q L or Postgres. The guide says that the built-in Derby database is for simple tests only.",
              "hi": ["p:Metastore"], "n": 0},
             {"say": "Here is one query, from top to bottom. The engine of Mia asks for the table, and gets the schema and the location.",
              "n": 2, "hi": ["m0", "m1"]},
             {"say": "Then it asks for the partitions of the third of November, and gets one directory.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Only then does it go to storage. It lists that one directory, and reads its one file.",
              "n": 7, "hi": ["m4", "m5", "m6"]},
             {"say": "So the truth now lives in the list, not in the boxes. What if a box is not on the list?",
              "n": 7, "hi": ["m2", "m3"]},
         ]},
        {"part": 2, "title": "A box not on the list shows zero rows",
         "chips": ["`MetastoreDemo`", "2026-11-08: 0 rows, then 10,000", "No error for a missing day"],
         "show": BASE, "set": START,
         "code": {"title": "Output of MetastoreDemo", "lines": cut("box3 run_demo",
             "rows right after CREATE TABLE: 0",
             "rows after MSCK REPAIR TABLE: 70000",
             "partitions the catalog knows: 7",
             "rows for 2026-11-08, before: 0",
             "rows for 2026-11-08, after ADD: 10000",
             "files opened for dt = 2026-11-03: 1 of 10")},
         "beats": [
             {"say": "The demo registers the week that is on disk already. Right after create table, the count is zero.",
              "mark": ["cup"], "line": [0], "set": {"cup": dict(SHUT, listed=[])}, "notes": [["top", "an empty list: 0 rows", "danger"]]},
             {"say": "A table over old data has no partitions yet. M S C K repair table lists the directory and adds them: seventy thousand rows, seven partitions.",
              "mark": ["cup"], "line": [1, 2], "notes": [["top", "70,000 rows, 7 days", "mint"]]},
             {"say": "Then a late job of Omar writes the eighth of November straight into the directory. Make a guess: how many rows does Mia get?",
              "mark": ["omar"], "set": {"cup": dict(SHUT, days=EIGHT)}, "move": [[OC, "write", 0]]},
             {"say": "She gets zero rows. The box is on the shelf, but not on the list.",
              "mark": ["mia"], "line": [3], "set": {"cup": dict(SHUT, days=EIGHT)}, "move": [[CM, "req", 0]],
              "notes": [["right", "11-08: 0 rows", "danger"]]},
             {"say": "Omar adds the day with alter table, add partition. Now Mia gets ten thousand rows.",
              "mark": ["cup"], "line": [4], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, fresh="8", open=[7])},
              "move": [[OC, "write", 0], [CM, "req", 800]], "notes": [["right", "after ADD: 10,000 rows", "mint"]]},
         ]},
        {"part": 2, "title": "The job that writes a day registers it",
         "chips": ["`ADD PARTITION` after the write", "`MSCK REPAIR` lists all of S3", "A day with zero rows"],
         "callout": ["warn", "Rule", "Register each new day when you write it."],
         "show": BASE, "set": S8,
         "code": {"title": "SQL", "lines": cut("text worked lake",
             "ALTER TABLE payments",
             "  ADD PARTITION (dt = '2026-11-08');",
             "MSCK REPAIR TABLE payments;",
             "-- after each daily write, in the same job",
             "ALTER TABLE authorizations ADD IF",
             "  NOT EXISTS PARTITION (dt = '2026-11-07');")},
         "beats": [
             {"say": "Two statements fix a day that is not on the list. Add partition registers one directory.",
              "mark": ["cup"], "line": [0, 1]},
             {"say": "M S C K repair table lists the whole location, and adds each directory that the list does not have. On S three, that is slow for a big table.",
              "mark": ["cup"], "line": [2], "notes": [["top", "REPAIR lists the whole shelf", "danger"]]},
             {"say": "So a careful job adds its own partition after it writes the files. Omar writes the box, then the line on the list.",
              "mark": ["omar"], "line": [3, 4, 5], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, fresh="8")},
              "move": [[OC, "write", 0], [OC, "write", 800]], "notes": [["left", "box first, then the list", "mint"]]},
             {"say": "The catalog of Spark has the same rule: a new table over old data has no partitions until a repair.",
              "mark": ["cup"]},
             {"say": "But the list knows boxes, not the files in them. What happens while Omar fills a box?",
              "mark": ["omar"]},
         ]},
        # ================= part 4: where Hive breaks
        {"part": 3, "title": "Mia can see a day half written",
         "chips": ["200 files, one by one", "`SET LOCATION` to a fresh directory", "A write is not atomic"],
         "show": BASE, "set": S8,
         "code": {"title": "SQL, for a re-run", "lines": cut("text",
             "ALTER TABLE ...",
             "  PARTITION (...)",
             "  SET LOCATION")},
         "beats": [
             {"say": "Omar writes one day as two hundred files, and the job publishes them one by one.",
              "mark": ["omar"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, half=7)},
              "move": [[OC, "write", 0], [OC, "write", 350], [OC, "write", 700]]},
             {"say": "Mia lists the box in between, and she sees part of the day. A write is not atomic: others can see it half done.",
              "mark": ["mia"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, half=7, open=[7])}, "move": [[CM, "req", 0]],
              "notes": [["right", "part of a day", "danger"]]},
             {"say": "On HDFS, a job writes to a hidden folder and renames it in one step. On S three, a rename copies each object.",
              "voice": "On H D F S, a job writes to a hidden folder and renames it in one step. On S three, a rename copies each object.",
              "mark": ["cup"]},
             {"say": "A common fix for a re-run: write a fresh directory, then change the location with one metastore call. Readers see the old day or the new one.",
              "mark": ["cup"], "line": [0, 1, 2], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, fresh="8")},
              "notes": [["top", "one call: old or new", "mint"]]},
         ]},
        {"part": 3, "title": "Small files cost more than their bytes",
         "chips": ["`SmallFilesDemo`", "7 files 1.5 to 2.7 ms; 350 files 16.3 to 18.5 ms", "Each file: an open and a footer"],
         "show": BASE + ["watch"], "set": dict(S8, watch={"value": .2}),
         "code": {"title": "Output of SmallFilesDemo", "lines": cut("box4 run_demo",
             "few-files 7 files, 0.6 MB, query 2.1 ms",
             "many-files 350 files, 0.8 MB,",
             "  query 18.5 ms")},
         "beats": [
             {"say": "The list does not know the files, so the engine still lists each directory. A box of fifty thousand files costs fifty requests in a row.",
              "mark": ["cup"], "notes": [["top", "50,000 files: 50 requests", "danger"]]},
             {"say": "Each file also costs an open, a read of its footer, and on S three one request.",
              "mark": ["cup"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, tiny=[0, 1, 2, 3, 4, 5, 6])}},
             {"say": "The demo stores the same seventy thousand payments as seven files and as three hundred fifty files. Make a guess: how much slower is the query?",
              "mark": ["watch"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, tiny=[0, 1, 2, 3, 4, 5, 6])}},
             {"say": "Seven files took one point five to two point seven milliseconds. Three hundred fifty files took sixteen point three to eighteen point five.",
              "mark": ["watch"], "line": [0, 1, 2], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, tiny=[0, 1, 2, 3, 4, 5, 6]), "watch": {"value": .8}},
              "notes": [["top", "about 8 times as long", "danger"]]},
             {"say": "The many files are also larger: zero point eight against zero point six megabytes. Each file repeats its footer and schema.",
              "mark": ["cup"], "line": [0, 1], "set": {"watch": {"value": .8}}},
         ]},
        {"part": 3, "title": "How to do it on your own computer",
         "chips": ["Gradle, Spark and DuckDB", "5 tests fail, then pass", "The lab needs JDK 21"],
         "flat": {"code": {"title": "Terminal", "lines": cut("task text lake box2 box3 box4 run_stubTest",
             "cd labs",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l04.demo.PartitionPruningDemoKt",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l04.demo.MetastoreDemoKt",
             "./gradlew :bigdata:test --tests 'sfz.batch.l04.*'",
             "5 tests completed, 5 failed",
             "labs/bigdata/src/main/kotlin/sfz/batch/l04/PaymentsLake.kt",
             "fun writeByDay(payments: Dataset<Row>, root: String) {",
             "fun dailyTotalSql(root: String, dt: String): String =",
             "./gradlew :bigdata:test --tests 'sfz.batch.l04.*'",
             "All 5 tests in PaymentsLakeTest pass.")}},
         "beats": [
             {"say": "Now do it on your own computer. From the labs folder, run the pruning demo and the metastore demo with Gradle.",
              "line": [0, 1, 2, 3, 4]},
             {"say": "Then run the lab tests. On the test Mac, all five tests failed at first.",
              "line": [5, 6]},
             {"say": "In payments lake dot K T, write five functions. Write by day uses partition by, and its test checks that a file has no D T column.",
              "line": [7, 8]},
             {"say": "Register table creates the table and repairs it. Daily total filters on D T, and its test expects the files of one day only.",
              "line": [7, 9]},
             {"say": "Last, write the DuckDB query in daily total S Q L. Run the tests again until all five pass.",
              "voice": "Last, write the Duck D B query in daily total S Q L. Run the tests again until all five pass.",
              "line": [9, 10, 11]},
         ]},
        {"part": 3, "title": "Back in the archive room, Mia opens one box",
         "chips": ["`dt` in each filter", "Each new day registered", "Thousands of tiny files"],
         "show": BASE, "set": S8,
         "code": {"title": "a query of the fraud team", "lines": cut("worked",
             "SELECT count(*), sum(amount_cents)",
             "FROM authorizations",
             "WHERE dt BETWEEN '2026-10-09'",
             "  AND '2026-11-07' -- skips directories",
             "  AND merchant_id = 4711;")},
         "beats": [
             {"say": "Hive tracks boxes, not files. Iceberg and Delta Lake keep a list of each data file, next to the data.",
              "mark": ["cup"], "notes": [["top", "a list of each file", "sand"]]},
             {"say": "A write becomes visible in one step, when a new list takes the place of the old one.",
              "mark": ["cup"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, fresh="8")}},
             {"say": "The next morning, Omar writes the day, then its line on the list. Mia asks by the lid and opens one box.",
              "mark": ["mia"], "set": {"cup": dict(SHUT, days=EIGHT, listed=EIGHT, open=[7])},
              "move": [[OC, "write", 0], [CM, "req", 900]], "line": [2, 3], "notes": [["top", "one box opens", "mint"]]},
             {"say": "In your code, run explain on each slow dashboard query, and check that the partition column is in the filter.",
              "mark": ["mia"], "line": [2, 3, 4]},
             {"say": "When a new day shows zero rows, check that the job registered its partition. When a day has thousands of tiny files, plan a compaction job.",
              "mark": ["cup"], "notes": [["top", "dt filter, registered, compact", "mint"]]},
         ]},
    ],
}


# the captions show the names as they are written; the voice says them letter by letter
CAP = [("D T", "`dt`"), ("S three", "S3"), ("M S C K", "MSCK"), ("H D F S", "HDFS"), ("DuckDB", "DuckDB"),
       ("payments lake dot K T", "`PaymentsLake.kt`"), ("daily total S Q L", "`dailyTotalSql`")]
for _st in STORY["steps"]:
    for _bt in _st["beats"]:
        _say = _bt["say"]
        for a, b in CAP:
            _say = _say.replace(a, b)
        if _say != _bt["say"]:
            _bt.setdefault("voice", _bt["say"])
            _bt["say"] = _say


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
                if w.lower() not in {"morning", "nothing", "thing", "things", "string", "partitioning", "pruning", "scanning"}:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter outside ASCII")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 25:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
                elif len(sent.split()) > 20:
                    print(f"NOTE step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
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
    out = ROOT / "content/story/batch-04.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
