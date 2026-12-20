#!/usr/bin/env python3
"""The story video of batch-12, "Row-level changes, compaction and catalogs": writes content/story/batch-12.json
(rules: brief/STORY.md). It continues the stage of the lesson (brief/gen/batch12_stage.py): the same shop, the same
printed price list, the same three people and the same objects, and it plays alone.

The plan:
- The place: your shop in the evening, with its printed price list on the counter. Each evening, 30 prices change (in the code: 30 refunds for an Iceberg table of 300,000 payments in three Parquet files).
- The people: Mia makes the changes (the writer), Leo runs the clean-up jobs and is a second writer, and Ivy is a customer who reads the list (the reader).
- The stake: a full reprint for 30 changes copies 299,970 rows that did not change. Stapled sheets are cheap for Mia, but Ivy reads more paper on each visit, the drawer of old lists grows, and nothing fails.
- Steps 1 to 4 (part 1, copy the file or write a delete): a printed list cannot change, as a Parquet file is never edited; MERGE INTO of 30 refunds; the reprint is copy-on-write (3.1 MB, 299,970 rows copied); the stapled sheet is merge-on-read (6.4 KB + 5.9 KB, the reader opens 6 + 3 files); the three write.*.mode settings, copy-on-write by default, choose by the rhythm of the changes.
- Steps 5 to 7 (part 2, delete files and deletion vectors): a position delete names a file and a row (0, 1,000, 2,000, and why they are 1,000 apart); an equality delete names a value, cheap to write, each reader compares; format v3 gives each file one bitmap in a Puffin file (3 vectors in 1.4 KB), at most one per file, check each engine first.
- Steps 8 to 10 (part 3, compaction): merge-on-read and no schedule: 15 data files of 44 KB, 12 delete files, 15 file tasks; Leo's clean reprint, rewrite_data_files, 15 files into 1, 12 deletes removed, 1 task; the counts stay 59,940 and 60 in two replace snapshots; the defaults; a race with the writer, so one partition at a time.
- Steps 11 to 13 (part 4, expire snapshots, remove orphans): the drawer: 3 files in the current snapshot, 18 on disk, time travel still gives 1,000 rows; expire_snapshots deletes 15 data files, 5 manifests and 5 manifest lists, 18 to 3, and time travel fails; the jammed print is an orphan file, the cut-off of 3 days, "less than 24 hours", the crashed file goes and the file of the job that writes now stays.
- Steps 14 to 16 (part 5, the catalog holds the pointer): one row per table in iceberg_tables, the UPDATE with the old pointer in its WHERE; a sequence diagram: Mia and Leo both start from 00002, Mia moves the row to 00003, Leo gets stale table metadata; the REST catalog over HTTP, 409, credentials, Polaris and Unity Catalog.
- Step 17 (part 6, Delta Lake, Hudi and DuckLake): the numbered log of Delta, version 7 only one time, Hudi table types, DuckLake rows in a database; choose by the engines.
- Step 18: how to do it: the lab command, 7 of 7 tests fail, the exercises, the tests pass, the demo.
- Step 19: the return.
- The first fix that fails: switch to merge-on-read (stapled sheets) and schedule nothing. After twelve appends and three merges, a reader opens 15 data files and applies 12 delete files, the drawer holds 18 files for 3, and no error says so.
- The turn: a clean reprint on a schedule (compaction), a cleared drawer (expire_snapshots, remove_orphan_files), and a catalog that swaps the list only if it still names the version that the writer read.
- The real thing: MERGE INTO and the output of RowLevelDemo, a position delete file, the CALL of rewrite_data_files and the output of CompactionDemo, expire_snapshots and remove_orphan_files in CleanupDemo, the UPDATE of the JDBC catalog and CatalogDemo, the REST paths, the Delta log, in code panels.
- The cost or the limit: merge-on-read moves the cost to each read; compaction is a commit that can race with a writer; expiry ends time travel, so the retention is a business decision; a short orphan cut-off can delete the files of a job that writes now; a JDBC catalog needs a driver, a password and one Iceberg version in each engine.
- The return: the next evening, Mia staples one sheet for the 30 changes, and each night Leo reprints and clears the drawer. In your code, look for the three write mode settings of each table that gets corrections, and for who runs compaction, expiry and the orphan clean-up.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch12_stage import STAGE        # noqa: E402
from flat import seq                   # noqa: E402

DEMO = ROOT / "labs/bigdata/src/demo/kotlin/sfz/batch/l12/demo"
LESSON = json.loads((ROOT / "content/lessons/batch-12.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


# ---- the sources of the code panels: each line of a panel is cut from one of them, never typed again
SRC = {
    "rl": (DEMO / "RowLevelDemo.kt").read_text(),
    "comp": (DEMO / "CompactionDemo.kt").read_text(),
    "clean": (DEMO / "CleanupDemo.kt").read_text(),
    "catd": (DEMO / "CatalogDemo.kt").read_text(),
    "box0": _try(0), "box1": _try(1), "box2": _try(2), "box3": _try(3), "box4": _try(4),
    "drill": LESSON["drill"]["answer"]["src"],
    "delta": LESSON["compare"]["b"]["src"],
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])).replace("`", ""),
    # the measured runs of the retrofit (the stub test count)
    "note": (ROOT / "brief/retrofit/batch-12.md").read_text().replace("`", ""),
}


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


# ---- the voice: code names and short names as a person says them
SAYS = [
    ("`rewrite_data_files`", "rewrite data files"), ("`expire_snapshots`", "expire snapshots"),
    ("`remove_orphan_files`", "remove orphan files"), ("`MERGE INTO`", "merge into"), ("`_delta_log`", "delta log"),
    ("copy-on-write", "copy on write"), ("merge-on-read", "merge on read"), ("Copy-on-write", "Copy on write"),
    ("Merge-on-read", "Merge on read"), ("cut-off", "cutoff"),
    ("clean-up", "clean up"), ("bin-pack", "bin pack"),
]
WORDS = [(r"\bSQL\b", "S Q L"), (r"\bJDBC\b", "J D B C"), (r"\bREST\b", "rest"), (r"\bHTTP\b", "H T T P"),
         (r"\bGET\b", "get"), (r"\bPOST\b", "post")]


def T(t):
    for a, b in SAYS:
        t = t.replace(a, b)
    for a, b in WORDS:
        t = re.sub(a, b, t)
    return t


def B(say, voice=None, **kw):
    b = {"say": say}
    v = T(voice or say)
    if v != say:
        b["voice"] = v
    b.update(kw)
    return b


M_L, L_L = "ml", "ll"
ALL = ["list", "mia", "leo", "ivy", "printer", "cat", "drawer"]


def S(sheets=0, strike=(), vector=False, fresh=False, printer=0, drawer=None):
    return {"list": {"sheets": sheets, "strike": list(strike), "vector": vector, "fresh": fresh},
            "printer": {"sheets": printer}, "drawer": {"open": drawer}}


things = json.loads(json.dumps(STAGE["things"]))

# ---- the flat picture: two writers and one catalog row
SEQ_CAT = seq(["Mia", "Catalog row", "Leo"], [
    {"from": "Mia", "to": "Catalog row", "label": "load: 00002"},
    {"from": "Leo", "to": "Catalog row", "label": "load: 00002"},
    {"from": "Mia", "to": "Catalog row", "label": "UPDATE ... = 00002"},
    {"from": "Catalog row", "to": "Mia", "label": "row now 00003", "kind": "reply"},
    {"from": "Leo", "to": "Catalog row", "label": "UPDATE ... = 00002"},
    {"from": "Catalog row", "to": "Leo", "label": "no row: stale metadata", "kind": "reply"},
], label="Two writers start from metadata file 00002. Mia's UPDATE matches the row and moves it to 00003. Leo's UPDATE "
         "still names 00002, matches no row, and his commit fails with stale table metadata.")

STORY = {
    "slug": "batch-12", "lesson": "batch-12", "section": 0,
    "title": "A price list that never changes: row-level changes, compaction and catalogs",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    # the side notes sit low, left of Ivy and right of the printer, so that they cover no person
    "slots": dict(STAGE["slots"], left={"wide": [-262, 128], "phone": [0, 174]},
                  right={"wide": [262, 128], "phone": [0, 202]}),
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: copy the file, or write a delete
        {"part": 0, "title": "Thirty prices change, and print cannot change",
         "chips": ["`MERGE INTO` of 30 refunds", "300,000 payments in 3 files", "A Parquet file is never edited"],
         "show": ALL, "set": S(),
         "code": {"title": "RowLevelDemo.kt", "lines": cut("rl",
             "spark.range(0, 30)",
             "lit(\"REFUNDED\").alias(\"status\")",
             "MERGE INTO $table t USING refunds r",
             "ON t.payment_id = r.payment_id",
             "WHEN MATCHED THEN UPDATE",
             "SET t.status = r.status")},
         "beats": [
             B("It is evening in your shop. The printed price list stands on the counter, and Ivy, a customer, reads it.",
               mark=["list"], notes=[["top", "the printed price list", "sand"]]),
             B("Each evening, thirty prices change. Mia must make the changes, but a printed list cannot change.",
               mark=["mia"]),
             B("In the code, the list is a Parquet data file. The table holds 300,000 payments in three files, one for each day.",
               "In the code, the list is a Parquet data file. The table holds three hundred thousand payments in three files, one for each day.",
               mark=["list"], notes=[["top", "list = Parquet data file", "sand"]]),
             B("Each price change is one refund. One `MERGE INTO` matches each refund to its payment, and sets the status to refunded.",
               mark=["mia"], line=[0, 1, 2, 3, 4, 5]),
             B("A database changes those rows in place. A Parquet file is never edited, because its footer records the place of each column chunk.",
               mark=["list"], notes=[["top", "Parquet files: never edited", "danger"]]),
         ]},
        {"part": 0, "title": "A full reprint copies 299,970 unchanged rows",
         "chips": ["Copy-on-write, the default", "3 data files, 3.1 MB", "10 refunds cost a full file"],
         "show": ALL, "set": S(),
         "code": {"title": "Output of RowLevelDemo", "lines": cut("box0",
             "copy-on-write, v2: wrote 3 data files",
             "(3.1 MB) and no delete file",
             "dropped 3 data files from the snapshot,",
             "copied 299,970 unchanged rows",
             "a reader now opens 3 data files",
             "and 0 delete files; refunded rows: 30")},
         "beats": [
             B("So each change needs new paper. The first way: Mia prints the full list again, with the new prices on it.",
               mark=["printer"], move=[[M_L, "heavy", 0]], set={"printer": {"sheets": 3}, "list": {"fresh": True}}),
             B("In the code, this way is copy-on-write. Iceberg writes each data file with a changed row again, in full.",
               mark=["list"], set={"list": {"fresh": True}}, notes=[["top", "full reprint: copy-on-write", "sand"]]),
             B("Make a guess: thirty refunds, ten in each file. How much does the merge write?",
               mark=["list"], set={"list": {"fresh": True}}),
             B("It wrote three data files, 3.1 MB. It copied 299,970 rows that did not change.",
               "It wrote three data files, three point one megabytes. It copied two hundred ninety-nine thousand nine hundred seventy rows that did not change.",
               mark=["list"], line=[0, 1, 3], set={"list": {"fresh": True}},
               notes=[["left", "copy-on-write: 3.1 MB", "danger"]]),
             B("The good part: after the reprint, Ivy still reads plain data files, three of them, and no sheet.",
               mark=["ivy"], line=[4, 5], set={"list": {"fresh": True}},
               notes=[["left", "copy-on-write: 3.1 MB", "danger"], ["right", "Ivy reads 3 plain files", "mint"]]),
         ]},
        {"part": 0, "title": "A stapled sheet is cheap for Mia",
         "chips": ["Merge-on-read", "6.4 KB of data, 5.9 KB of deletes", "The reader opens 6 + 3 files"],
         "show": ALL, "set": S(sheets=1),
         "code": {"title": "Output of RowLevelDemo", "lines": cut("box0",
             "merge-on-read, v2: wrote 3 data files",
             "(6.4 KB) and 3 delete files (5.9 KB)",
             "dropped 0 data files from the snapshot,",
             "copied 0 unchanged rows",
             "a reader now opens 6 data files",
             "and 3 delete files; refunded rows: 30")},
         "beats": [
             B("The second way: Mia staples a small correction sheet to the list. The old list stays as it is.",
               mark=["mia"], move=[[M_L, "write", 0]]),
             B("In the code, this way is merge-on-read. The sheet is a delete file: it names the rows that no longer count.",
               mark=["list"], notes=[["top", "a sheet: a delete file", "sand"]]),
             B("It wrote three data files of 6.4 KB with the new rows. It also wrote three delete files of 5.9 KB.",
               "It wrote three data files of six point four kilobytes with the new rows. It also wrote three delete files of five point nine kilobytes.",
               mark=["list"], line=[0, 1], notes=[["left", "merge-on-read: about 12 KB", "mint"]]),
             B("It copied no row. But now Ivy opens six data files and three delete files, not three files.",
               mark=["ivy"], line=[3, 4, 5],
               notes=[["left", "merge-on-read: about 12 KB", "mint"], ["right", "Ivy opens 6+3 files", "danger"]]),
             B("Merge-on-read moves the cost to the reader. Each read applies each delete file again.",
               mark=["ivy"], notes=[["left", "merge-on-read: about 12 KB", "mint"], ["right", "Ivy opens 6+3 files", "danger"]]),
         ]},
        {"part": 0, "title": "Three settings choose the mode; the rhythm decides",
         "chips": ["`write.merge.mode`, `update`, `delete`", "Default: copy-on-write", "Copy-on-write for a busy feed"],
         "show": ALL, "set": S(sheets=1),
         "code": {"title": "ALTER TABLE, from the drill", "lines": cut("drill",
             "ALTER TABLE lake.pay.payments",
             "SET TBLPROPERTIES (",
             "  'write.merge.mode'  = 'merge-on-read',",
             "  'write.update.mode' = 'merge-on-read',",
             "  'write.delete.mode' = 'merge-on-read');")},
         "beats": [
             B("Which way does a table use? Three table settings choose it: one for merge, one for update and one for delete.",
               mark=["list"], line=[2, 3, 4]),
             B("The Iceberg docs give copy-on-write as the default of each one.",
               mark=["list"], notes=[["top", "default: copy-on-write", "plain"]]),
             B("So choose by the rhythm of the changes. Large changes that come rarely: copy-on-write.",
               mark=["printer"], notes=[["left", "rare, large: copy-on-write", "plain"]]),
             B("Small changes that come often: merge-on-read, with compaction on a schedule.",
               mark=["mia"], line=[0, 1, 2, 3, 4],
               notes=[["left", "rare, large: copy-on-write", "plain"], ["right", "small, often: merge-on-read", "mint"]]),
             B("A feed of a few hundred corrections every few minutes needs merge-on-read. So what does one sheet say?",
               mark=["list"], notes=[["left", "rare, large: copy-on-write", "plain"], ["right", "small, often: merge-on-read", "mint"]]),
         ]},
        # ================= part 2: delete files and deletion vectors
        {"part": 1, "title": "A position delete names a file and a row",
         "chips": ["A position delete file", "Positions 0, 1,000 and 2,000", "Each read applies it"],
         "show": ALL, "set": S(sheets=1, strike=[0, 2, 4]),
         "code": {"title": "Output of RowLevelDemo", "lines": cut("box0",
             "one position delete file,",
             "  file_path = created_at_day=2026-11-01/...",
             "    00001-21-<uuid>-0-00001.parquet",
             "  pos = 0",
             "  pos = 1000",
             "  pos = 2000")},
         "beats": [
             B("Ivy looks at one sheet from near. It names one list and three line numbers on it.",
               mark=["list"]),
             B("In the code, it is a position delete file. Each row names a data file and a row position in it.",
               mark=["list"], line=[0, 1, 2], notes=[["top", "a file and a row", "plain"]]),
             B("This file names the data file of the first of November, at the positions 0, 1,000 and 2,000.",
               "This file names the data file of the first of November, at the positions zero, one thousand and two thousand.",
               mark=["list"], line=[3, 4, 5]),
             B("Why 1,000 apart? The demo spreads the payments over the three days by the payment id, modulo three.",
               "Why one thousand apart? The demo spreads the payments over the three days by the payment id, modulo three.",
               mark=["list"]),
             B("So payments 0, 3,000 and 6,000 sit at rows 0, 1,000 and 2,000.",
               "So payments zero, three thousand and six thousand sit at rows zero, one thousand and two thousand.",
               mark=["list"], line=[3, 4, 5]),
             B("A reader of that data file reads the delete file too, and skips those three rows.",
               mark=["ivy"], notes=[["right", "Ivy skips 3 rows", "plain"]]),
         ]},
        {"part": 1, "title": "An equality delete names a value, not a row",
         "chips": ["An equality delete", "`payment_id = 1042`", "Each reader compares each row"],
         "show": ALL, "set": S(sheets=1),
         "beats": [
             B("A sheet can also name a value, such as payment 1042, and strike it from every list.",
               "A sheet can also name a value, such as payment one zero four two, and strike it from every list.",
               mark=["list"], notes=[["top", "payment_id = 1042", "plain"]]),
             B("In the code, this is an equality delete. The Iceberg spec says that it uses the field ids of the table.",
               mark=["list"], notes=[["top", "an equality delete: a value", "sand"]]),
             B("It is cheap to write, because the writer does not look for the row.",
               mark=["mia"], move=[[M_L, "write", 0]]),
             B("Each reader pays for it: it compares each row with the value. One equality delete can apply to many data files.",
               mark=["ivy"], notes=[["right", "each reader compares rows", "danger"]]),
         ]},
        {"part": 1, "title": "Format v3 gives each file one bitmap",
         "chips": ["A deletion vector in a Puffin file", "3 vectors in 1.4 KB", "Each engine must read v3"],
         "show": ALL, "set": S(strike=[0, 2, 4], vector=True),
         "code": {"title": "Output of RowLevelDemo", "lines": cut("box0",
             "merge-on-read, v3: wrote 3 data files",
             "(7.3 KB) and 1 delete file (1.4 KB)",
             "holding 3 deletion vectors",
             "a reader now opens 6 data files",
             "and 1 delete file; refunded rows: 30")},
         "beats": [
             B("Format v3 adds a third kind. Each list gets one strip of boxes at its edge, one box for each line.",
               "Format version three adds a third kind. Each list gets one strip of boxes at its edge, one box for each line.",
               mark=["list"]),
             B("In the code, the strip is a deletion vector: a bitmap for one data file. Bit P set means that row P is deleted.",
               mark=["list"], notes=[["top", "a deletion vector: a bitmap", "sand"]]),
             B("The spec stores the bitmaps in a Puffin file. A data file has at most one vector in a snapshot.",
               mark=["list"]),
             B("So a writer merges a new delete into the vector that exists. The v3 merge wrote three vectors in one file of 1.4 KB.",
               "So a writer merges a new delete into the vector that exists. The version three merge wrote three vectors in one file of one point four kilobytes.",
               mark=["mia"], move=[[M_L, "write", 0]], line=[0, 1, 2],
               notes=[["left", "3 vectors in 1.4 KB", "mint"]]),
             B("The spec marks position delete files as deprecated in v3. Before you switch, check that each engine of the table reads v3.",
               "The spec marks position delete files as deprecated in version three. Before you switch, check that each engine of the table reads version three.",
               mark=["ivy"],
               notes=[["left", "3 vectors in 1.4 KB", "mint"], ["right", "check each engine for v3", "danger"]]),
         ]},
        # ================= part 3: compaction
        {"part": 2, "title": "Sheets pile up, and nothing fails",
         "chips": ["Merge-on-read, and no schedule", "15 data files, 12 delete files", "15 file tasks for one scan"],
         "show": ALL, "set": S(sheets=3),
         "code": {"title": "Output of CompactionDemo", "lines": cut("box2",
             "before compaction: 15 snapshots",
             "(12 append, 3 overwrite),",
             "15 data files averaging 44.4 KB,",
             "12 delete files",
             "a full scan plans 15 file tasks,",
             "which must apply 12 delete files")},
         "beats": [
             B("Mia picks merge-on-read and schedules nothing else. She changes prices every few minutes, all day.",
               mark=["mia"], move=[[M_L, "write", 0], [M_L, "write", 900]],
               notes=[["top", "first fix: sheets, no schedule", "plain"]]),
             B("In the code, twelve appends of 5,000 payments stand for a stream. Then three merges refund twenty payments each.",
               "In the code, twelve appends of five thousand payments stand for a stream. Then three merges refund twenty payments each.",
               mark=["list"], line=[0, 1]),
             B("Make a guess: how many files does Ivy open for one full read?",
               mark=["ivy"]),
             B("Fifteen data files of about 44 KB, and twelve delete files. A full scan planned fifteen file tasks.",
               "Fifteen data files of about forty-four kilobytes, and twelve delete files. A full scan planned fifteen file tasks.",
               mark=["list"], line=[2, 3, 4, 5], set={"list": {"sheets": 12}},
               notes=[["top", "15 data files, 12 deletes", "danger"]]),
             B("Each data file costs an open and a footer read. And each read applies each delete file again.",
               mark=["ivy"], set={"list": {"sheets": 12}}),
             B("Nothing fails. Each read only gets slower, each day.",
               mark=["list"], set={"list": {"sheets": 12}}, notes=[["right", "no error, only slower", "danger"]]),
         ]},
        {"part": 2, "title": "Leo reprints fifteen lists and twelve sheets as one",
         "chips": ["`rewrite_data_files`", "15 files into 1, 12 deletes removed", "Default options skip the delete files"],
         "show": ALL, "set": S(sheets=12),
         "code": {"title": "The compaction call of CompactionDemo", "lines": cut("text",
             "CALL lake.system.rewrite_data_files(",
             "  table => 'pay.stream',",
             "  options => map('min-input-files', '2',",
             "    'delete-file-threshold', '1',",
             "    'remove-dangling-deletes', 'true'))")},
         "beats": [
             B("So Leo runs a clean reprint. He packs the fifteen lists and their twelve sheets into one new list.",
               mark=["leo"], move=[[L_L, "heavy", 0]],
               set={"list": {"sheets": 0, "fresh": True}, "printer": {"sheets": 3}}),
             B("In the code, this is compaction, with the procedure `rewrite_data_files`.",
               mark=["list"], line=[0, 1], set={"list": {"sheets": 0, "fresh": True}},
               notes=[["top", "a clean reprint: compaction", "sand"]]),
             B("The demo sets two options low. Two input files are enough, and one delete file is enough to start a rewrite.",
               mark=["leo"], line=[2, 3], set={"list": {"sheets": 0, "fresh": True}}),
             B("It rewrote fifteen data files, 666.1 KB, into one, and removed the twelve delete files.",
               "It rewrote fifteen data files, six hundred sixty-six point one kilobytes, into one, and removed the twelve delete files.",
               mark=["list"], set={"list": {"sheets": 0, "fresh": True}},
               notes=[["top", "15 files into 1", "mint"]]),
             B("Now a full scan plans one file task, with no delete file.",
               mark=["ivy"], set={"list": {"sheets": 0, "fresh": True}},
               notes=[["top", "15 files into 1", "mint"], ["right", "1 file task, no delete", "mint"]]),
         ]},
        {"part": 2, "title": "The rows stay the same; only the layout changes",
         "chips": ["Two `replace` snapshots", "59,940 captured, 60 refunded", "It races with writers"],
         "callout": ["insight", "Rule", "Compact one partition at a time, on a schedule."],
         "show": ALL, "set": S(fresh=True),
         "code": {"title": "Output of CompactionDemo", "lines": cut("box2",
             "rewrite_data_files: rewrote 15 data files",
             "(666.1 KB) into 1, removed 12 delete files",
             "after compaction: 17 snapshots",
             "(12 append, 3 overwrite, 2 replace),",
             "1 data file averaging 632.9 KB,",
             "a full scan plans 1 file task,",
             "rows: CAPTURED 59940, REFUNDED 60")},
         "beats": [
             B("Did the reprint change a price? The counts were the same before and after: 59,940 captured and 60 refunded.",
               "Did the reprint change a price? The counts were the same before and after: fifty-nine thousand nine hundred forty captured and sixty refunded.",
               mark=["list"], line=[6], notes=[["top", "59,940 captured, 60 refunded", "mint"]]),
             B("The compaction added two snapshots with the operation replace. The data did not change, only its layout.",
               mark=["list"], line=[2, 3]),
             B("The Iceberg docs give the defaults. The strategy is bin-pack, at least five input files, and a target of 512 MB per file.",
               "The Iceberg docs give the defaults. The strategy is bin-pack, at least five input files, and a target of five hundred twelve megabytes per file.",
               mark=["leo"], notes=[["top", "default target: 512 MB", "plain"]]),
             B("Compaction is a normal commit, so it can race with Mia. If she changes a file during the rewrite, one commit fails its check and runs again.",
               mark=["mia"], move=[[M_L, "write", 0], [L_L, "heavy", 300]]),
             B("So Leo compacts on a schedule, one partition at a time. He leaves out the day that the stream writes now.",
               mark=["leo"], notes=[["top", "leave out the hot partition", "plain"]]),
             B("The lists are fast again. But the drawer of old lists is still full.",
               mark=["drawer"], set={"drawer": {"open": 2}}),
         ]},
        # ================= part 4: expire snapshots, remove orphans
        {"part": 3, "title": "Old lists still fill the drawer",
         "chips": ["Old snapshots keep old files", "3 files in use, 18 on disk", "Compaction makes a table fast, not small"],
         "show": ALL, "set": S(fresh=True, drawer=2),
         "code": {"title": "Output of CleanupDemo", "lines": cut("box3",
             "after 5 appends and a compaction:",
             "6 snapshots;",
             "the current one lists 3 data files;",
             "data/ holds 18 Parquet files",
             "time travel to the first snapshot: 1000 rows")},
         "beats": [
             B("Each old list goes into the drawer, and it stays there. Leo tries a small table: five appends, then a compaction.",
               mark=["drawer"], line=[0, 1]),
             B("The current snapshot lists three data files. But the data folder holds eighteen Parquet files.",
               mark=["drawer"], line=[2, 3], notes=[["right", "data/: 18 files, 3 used", "danger"]]),
             B("Older snapshots still list the other fifteen, and time travel can still read them.",
               mark=["drawer"]),
             B("Time travel to the first snapshot gave 1,000 rows. So compaction makes a table fast, not small.",
               "Time travel to the first snapshot gave one thousand rows. So compaction makes a table fast, not small.",
               mark=["drawer"], line=[4], notes=[["top", "compaction: fast, not small", "plain"]]),
         ]},
        {"part": 3, "title": "Expiry gives the space back and ends history",
         "chips": ["`expire_snapshots`", "18 Parquet files down to 3", "Time travel to them fails"],
         "show": ALL, "set": S(fresh=True),
         "code": {"title": "CleanupDemo.kt and its output", "lines": cut("clean box3",
             "CALL lake.system.expire_snapshots(",
             "  table => 'pay.ledger', ...",
             "  retain_last => 1)",
             "expire_snapshots: deleted 15 data files,",
             "5 manifests, 5 manifest lists",
             "data/ holds 3 Parquet files",
             "Cannot find snapshot with ID ...")},
         "beats": [
             B("Leo clears the drawer with the procedure `expire_snapshots`. By default, it removes snapshots older than five days, and keeps the newest one.",
               mark=["leo"], line=[0, 1, 2]),
             B("It removes old snapshots from the metadata. Then it deletes each file that only those snapshots used.",
               mark=["drawer"]),
             B("With all but the newest snapshot expired, it deleted fifteen data files, five manifests and five manifest lists.",
               mark=["drawer"], line=[3, 4]),
             B("The data folder went from eighteen Parquet files to three.",
               mark=["drawer"], line=[5], notes=[["right", "data/: 18 files to 3", "mint"]]),
             B("The price is history. Time travel to the first snapshot then failed: cannot find snapshot.",
               mark=["drawer"], line=[6],
               notes=[["right", "data/: 18 files to 3", "mint"], ["top", "time travel to it fails", "danger"]]),
             B("So the retention time is a business decision. If an auditor can ask about last month, keep a month of snapshots.",
               mark=["leo"], notes=[["top", "retention: a business decision", "plain"]]),
         ]},
        {"part": 3, "title": "A jammed print is an orphan file",
         "chips": ["`remove_orphan_files`", "A cut-off of 3 days by default", "A short cut-off hits jobs that write now"],
         "show": ALL, "set": S(fresh=True, printer=1),
         "code": {"title": "Output of CleanupDemo", "lines": cut("box3",
             "remove_orphan_files, older than now:",
             "Cannot remove orphan files with an",
             "interval less than 24 hours.",
             "remove_orphan_files, older than a day:",
             "removed [00099-crashed-job.parquet]",
             "still in created_at_day=2026-11-03/:",
             "  00100-job-still-running.parquet")},
         "beats": [
             B("One more kind of waste: a print that jammed in the printer. No list of the shop ever named it.",
               mark=["printer"]),
             B("In the code, it is an orphan file: a file in the table folder that no snapshot ever listed. Expiry cannot find it.",
               mark=["printer"], notes=[["top", "jammed print = orphan file", "sand"]]),
             B("A job that crashed before its commit leaves one. The procedure `remove_orphan_files` lists the folder and deletes each file that no snapshot names.",
               mark=["leo"]),
             B("But a job that writes now also has files that no snapshot names yet. So the procedure deletes only files older than a cut-off.",
               mark=["printer"]),
             B("The default cut-off is three days. A cut-off of now failed: the interval was less than twenty-four hours.",
               mark=["leo"], line=[0, 1, 2], notes=[["top", "cut-off: older than 3 days", "plain"]]),
             B("With a cut-off one day back, it removed the file of the crashed job. It kept the file of the job that writes now.",
               mark=["printer"], line=[3, 4, 5, 6], set={"printer": {"sheets": 0}},
               notes=[["right", "the file in progress stays", "mint"]]),
             B("So Leo runs three jobs on a schedule: compact, then expire, then remove orphans less often. Then Mia and Leo both change the list at once.",
               mark=["mia", "leo"], set={"printer": {"sheets": 0}},
               notes=[["top", "compact, expire, remove orphans", "mint"]]),
         ]},
        # ================= part 5: the catalog holds the pointer
        {"part": 4, "title": "The catalog keeps one row for each table",
         "chips": ["The JDBC catalog, `iceberg_tables`", "`UPDATE ... AND metadata_location = ?`", "A moved pointer matches no row"],
         "show": ALL, "set": S(fresh=True),
         "code": {"title": "The commit of the Iceberg JDBC catalog", "lines": cut("text",
             "UPDATE iceberg_tables",
             "SET metadata_location = ? ,",
             "  previous_metadata_location = ?",
             "WHERE catalog_name = ?",
             "  AND table_namespace = ?",
             "  AND table_name = ?",
             "  AND metadata_location = ?")},
         "beats": [
             B("Who decides which list is current, when two people change it at one time?",
               mark=["mia", "leo"]),
             B("In the code, that is the catalog, a small database. It keeps one row for each table, and the row names the current metadata file.",
               mark=["cat"], notes=[["top", "catalog: one row per table", "sand"]]),
             B("In the Iceberg JDBC catalog, a commit is one SQL update of that row.",
               mark=["cat"], line=[0, 1, 2]),
             B("Its where clause holds the old pointer: the metadata file that the writer started from.",
               mark=["cat"], line=[6]),
             B("If another writer moved the pointer first, the update matches no row, and the commit fails.",
               mark=["cat"], line=[3, 4, 5, 6], notes=[["top", "moved first: no row matches", "plain"]]),
             B("It is the check for any shared row: change it only if it still holds the value that you read.",
               mark=["cat"], notes=[["top", "change it only if unchanged", "mint"]]),
         ]},
        {"part": 4, "title": "Two writers start from one version; one wins",
         "chips": ["Both writers start from `00002`", "Mia moves the row to `00003`", "Leo: stale table metadata"],
         "show": ALL, "set": S(fresh=True),
         "flat": {"svg": SEQ_CAT},
         "beats": [
             B("In the demo, Mia loads the table. The catalog row names metadata file number two.",
               n=1, hi=["m0"]),
             B("Leo loads the same table, and he gets the same file number two.",
               n=2, hi=["m1"]),
             B("Mia commits first. Her update says: change the row where the pointer is file number two.",
               n=3, hi=["m2"]),
             B("The row matches, so it now names file number three. The old name goes to the previous column.",
               n=4, hi=["m3"]),
             B("Now Leo commits. His update still says: where the pointer is file number two.",
               n=5, hi=["m4"]),
             B("The row names file number three, so no row matches. Leo gets a commit failed exception: stale table metadata.",
               n=6, hi=["m5"]),
         ]},
        {"part": 4, "title": "A REST catalog does the same swap over HTTP",
         "chips": ["`GET` and `POST` on the table path", "409 when a requirement fails", "Every engine must reach it"],
         "show": ALL, "set": S(fresh=True),
         "code": {"title": "The Iceberg REST catalog protocol", "lines": cut("text",
             "GET /v1/{prefix}/namespaces/",
             "  {namespace}/tables/{table}",
             "POST to the same path,",
             "with requirements and updates",
             "409",
             "CommitFailedException,",
             "one or more requirements failed")},
         "beats": [
             B("The JDBC catalog needs the database driver, a password and the same Iceberg version in each engine.",
               mark=["cat"]),
             B("The Iceberg REST catalog protocol puts the catalog behind HTTP. A client loads a table with a GET on one path.",
               mark=["cat"], line=[0, 1], move=[[M_L, "msg", 0]]),
             B("It commits with a POST to the same path, with requirements and updates.",
               mark=["cat"], line=[2, 3]),
             B("If a requirement fails, the server answers 409: one or more requirements failed.",
               "If a requirement fails, the server answers with a conflict: one or more requirements failed.",
               mark=["leo"], line=[4, 5, 6], move=[[L_L, "kill", 0]],
               notes=[["right", "REST: 409, check failed", "danger"]]),
             B("The server can also hand out storage credentials for one table. Apache Polaris and Unity Catalog are such servers.",
               mark=["cat"]),
             B("Choose a catalog that each of your engines can reach. Do other table formats make the same trade?",
               mark=["cat"], notes=[["top", "a catalog for each engine", "plain"]]),
         ]},
        # ================= part 6: Delta Lake, Hudi and DuckLake
        {"part": 5, "title": "Delta, Hudi and DuckLake make the same trade",
         "chips": ["`_delta_log/`, Hudi table types, DuckLake", "Version 7 exists only one time", "Each DuckLake reader needs the database"],
         "show": ALL, "set": S(fresh=True),
         "code": {"title": "One append in Delta Lake (a sketch)", "lines": cut("delta",
             "payments/",
             "  part-00000-....parquet",
             "  _delta_log/",
             "    00000000000000000006.json",
             "    00000000000000000007.json",
             "    ...checkpoint.parquet",
             "commit: create 00000000000000000007.json,",
             "  and version 7 exists only one time")},
         "beats": [
             B("Other table formats keep the same rule: data files that are never edited, and a commit in one step.",
               mark=["list"]),
             B("Delta Lake keeps a log in place of a tree. Each commit is a file in the folder `_delta_log`, with its version as its name.",
               mark=["list"], line=[2, 3, 4]),
             B("A commit file holds add and remove actions for data files. A checkpoint holds the full state up to one version.",
               mark=["list"], line=[5]),
             B("Version 7 can exist only one time, so one of two writers wins. Delta also has deletion vectors.",
               "Version seven can exist only one time, so one of two writers wins. Delta also has deletion vectors.",
               mark=["mia", "leo"], line=[6, 7]),
             B("Apache Hudi names the two write modes as table types. A Merge On Read table merges its log files at query time or in a compaction.",
               mark=["list"], notes=[["top", "Hudi: two table types", "plain"]]),
             B("DuckLake keeps the snapshots and the file lists as rows in an SQL database. Each reader needs that database.",
               mark=["cat"], notes=[["top", "DuckLake: rows in a database", "plain"]]),
             B("Choose by the engines that you run. Most engines read and write Iceberg, so Iceberg with a REST catalog is a safe default.",
               mark=["cat"], notes=[["top", "Iceberg + REST: safe default", "mint"]]),
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :bigdata:test`", "7 tests fail, then pass", "A table with no clean-up"],
         "show": ALL, "set": S(fresh=True),
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text note box0",
             "./gradlew :bigdata:test --tests 'sfz.batch.l12.*'",
             "7 tests completed, 7 failed",
             "",
             "Write PaymentCorrections.create",
             "Write applyCorrections as the worked example shows.",
             "Write TableMaintenance.health from the metadata tables,",
             "then compact and expireSnapshots.",
             "",
             "./gradlew :bigdata:test --tests 'sfz.batch.l12.*'",
             "All 7 tests in PaymentCorrectionsTest",
             "and TableMaintenanceTest pass.",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l12.demo.RowLevelDemoKt",
             "copy-on-write, v2: wrote 3 data files (3.1 MB)")}},
         "beats": [
             B("On your own computer, go to the labs folder and run the tests of the lab with Gradle. On the test Mac, all seven failed.",
               line=[0, 1]),
             B("Write the create function: partitions by day, the format version and the three modes. Then write the merge of the corrections.",
               line=[3, 4]),
             B("Next, write the health report from the metadata tables, then the compaction and the expiry.",
               line=[5, 6]),
             B("Run the tests again, until all seven pass. Compaction must leave one file for each day and no delete file.",
               line=[8, 9, 10]),
             B("Last, run the row level demo. Write the bytes that you expect for each table before you read them.",
               line=[11, 12, 13]),
         ]},
        {"part": 5, "title": "The next evening: one sheet, a nightly reprint",
         "chips": ["Merge-on-read for a frequent feed", "Compact, then expire, each night", "Clean-up that nobody runs"],
         "show": ALL, "set": S(),
         "code": {"title": "The answer of the drill", "lines": cut("drill",
             "  'write.merge.mode'  = 'merge-on-read',",
             "-- each night, before the report:",
             "CALL lake.system.rewrite_data_files(",
             "  table => 'pay.payments', ...",
             "-- then give the space of old snapshots",
             "CALL lake.system.expire_snapshots(",
             "  table => 'pay.payments',",
             "  retain_last => 1);")},
         "beats": [
             B("The next evening, thirty prices change again. Mia staples one sheet, and her merge writes a few kilobytes.",
               mark=["mia"], move=[[M_L, "write", 0]], set={"list": {"sheets": 1}}, line=[0],
               notes=[["top", "one sheet tonight", "mint"]]),
             B("Each night, before the report, Leo makes a clean reprint of the lists with sheets.",
               mark=["leo"], move=[[L_L, "heavy", 0]], set={"list": {"sheets": 0, "fresh": True}}, line=[1, 2, 3]),
             B("Then he clears the drawer, and keeps as much history as the business needs. Ivy reads one clean list.",
               mark=["ivy"], set={"list": {"sheets": 0, "fresh": True}}, line=[4, 5, 6, 7],
               notes=[["top", "a clean list each morning", "mint"]]),
             B("In your code, look for the three write mode settings of each table that gets corrections.",
               mark=["list"], set={"list": {"sheets": 0, "fresh": True}}, line=[0],
               notes=[["top", "which write mode?", "sand"]]),
             B("Then look for who runs the compaction, the expiry and the orphan clean-up, and how long the snapshots stay.",
               mark=["leo"], set={"list": {"sheets": 0, "fresh": True}},
               notes=[["top", "who runs the clean-up?", "sand"]]),
         ]},
    ],
}

# The catalog and the drawer of old lists stand in the scene from the start, faint until the story comes to them: the
# drawer in the last beat of the step "The rows stay the same", the catalog in the first step of the catalog part.
_drawer_step = next(i for i, st in enumerate(STORY["steps"]) if st["title"].startswith("The rows stay"))
_cat_step = next(i for i, st in enumerate(STORY["steps"]) if st["part"] == 4)
for _i, _st in enumerate(STORY["steps"]):
    if _st.get("flat"):
        continue
    for _k, _b in enumerate(_st["beats"]):
        _last = _k == len(_st["beats"]) - 1
        _d = [t for t, faint in (("cat", _i < _cat_step),
                                 ("drawer", _i < _drawer_step or (_i == _drawer_step and not _last))) if faint]
        if _d:
            _b["dim"] = _b.get("dim", []) + _d


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    ok_ing = {"thing", "things", "nothing", "string", "evening", "during", "morning"}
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
            if re.search(r"\w'(s|t|re|ll|ve|d)\b", t) or re.search(r"\s[-–—]\s|[–—]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a contraction or a dash")
            if re.search(r"[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a letter that is not plain ASCII")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in ok_ing:
                    bad.append(f"step {s + 1} beat {b + 1}: -ing word {w!r}")
            for sent in re.split(r"(?<=[.!?])\s+", t):
                if len(sent.split()) > 20:
                    bad.append(f"step {s + 1} beat {b + 1}: a sentence of {len(sent.split())} words")
            for n in bt.get("notes", []):
                if len(n[1].split()) > 5 or len(n[1]) > 44:
                    bad.append(f"step {s + 1} beat {b + 1}: a note too long: {n[1]}")
            for k in bt.get("mark", []) + bt.get("add", []):
                if k not in STORY["things"]:
                    bad.append(f"step {s + 1} beat {b + 1}: no thing {k}")
                elif k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
                elif k in bt.get("dim", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is marked and faint")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-12.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
