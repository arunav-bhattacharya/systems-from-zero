#!/usr/bin/env python3
"""The story video of batch-11, "Lakehouse tables with Apache Iceberg": writes content/story/batch-11.json (rules:
brief/STORY.md). It continues the stage of the lesson (brief/gen/batch11_stage.py): the same month end, the same deploy
folder with its releases and the tag current, the same three people and the same objects, and it plays alone.

The plan:
- The place: the payments table of your team at month end, kept like a deploy folder: a rack of release folders and one tag, current.
- The people: Anna loads the new payments (writer A), Nina changes the table at the same time (writer B), and Ben runs the month-end report.
- The stake: Ben's report counts 3,000 payments while Anna copies 8 files of 1,000 into the live folder. No write ever had 3,000 rows, and nobody gets an error.
- Steps 1 to 3 (part 1, a folder reader sees half a write): the guess; the folder count from 0 to 8,000 in steps of 1,000; a slow listing and names that break; the deploy way: write a full release, then move one tag; the three rules of Iceberg; 0, 8,000, 16,000, 24,000.
- Steps 4 to 7 (part 2, four levels of files): the tree in a UML picture, level by level; the third append writes 1 manifest and names 2 old ones; Ben skips 3 files by the range 149 to 250,067; a reader never lists the folder, so a file copied or deleted by hand breaks the table (the lab code MetadataWalk).
- Steps 8 to 11 (part 3, a commit is one compare-and-swap): the five files of a commit, in order; the race from v2, the first fix that fails (a deploy script moves the tag with no check); the sequence diagram of CommitDemo; optimistic concurrency, a cheap retry, the retry rules.
- Steps 12 to 14 (part 4, where the pointer lives): the Hadoop catalog of the lab, a rename that must fail, deprecated on object stores; a sequence diagram of a catalog check-and-put; S3 conditional writes in 2024, and a catalog does more than hold the pointer.
- Steps 15 and 16 (part 5, time travel): 2,000 rows now, 1,000 with VERSION AS OF; a reader keeps its snapshot to the end; keep the snapshot id of each report; an expire job ends the window.
- Steps 17 to 19 (part 6, rename and repartition): field id 4 and 0 rewritten files, NULL for the new column; hidden partitioning, 1 of 3 files; partition evolution (spec 0 and spec 1) and format version 3.
- Step 20: how to do it: the lab command, 8 of 8 tests fail, the exercises, the demo command.
- Step 21: the return.
- The first fix that fails: a plain deploy script. It writes a full release and moves the tag, but with no check, so two deploys from one version both move it.
- The turn: the move of the tag is a compare-and-swap. Nina's swap fails with "Version 3 already exists", and she builds her change again on v3. The tag lives where a swap is safe: a catalog.
- The real thing: AtomicCommitDemo, MetadataTreeDemo, CommitDemo and EvolutionDemo code and output, the lab code PaymentsTable.kt and MetadataWalk.kt, in code panels.
- The cost or the limit: a Hadoop catalog on S3 or on a laptop is not safe; old snapshots cost storage and go when an expire job runs; a v3 table needs engines that read v3.
- The return: next month end, Ben counts only whole commits and keeps the snapshot id of each report. In your code, look for the place where the pointer of each table lives, and whether its swap checks the old version.
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from batch11_stage import STAGE        # noqa: E402
from flat import seq, uml              # noqa: E402

LAB = ROOT / "labs/bigdata/src"
RUN = ROOT / "brief/gen/runs/batch-11"
LESSON = json.loads((ROOT / "content/lessons/batch-11.json").read_text())


def _try(i):
    t = LESSON["sections"][i].get("try", {})
    c = t.get("code", {}) or {}
    return c.get("src", "") + "\n" + c.get("run", "") + "\n" + t.get("expect", "")


DEMO = LAB / "demo/kotlin/sfz/batch/l11/demo"
SRC = {
    "atomic": (DEMO / "AtomicCommitDemo.kt").read_text(),
    "tree": (DEMO / "MetadataTreeDemo.kt").read_text(),
    "commit": (DEMO / "CommitDemo.kt").read_text(),
    "evo": (DEMO / "EvolutionDemo.kt").read_text(),
    "table": (LAB / "solution/kotlin/sfz/batch/l11/PaymentsTable.kt").read_text(),
    "walk": (LAB / "solution/kotlin/sfz/batch/l11/MetadataWalk.kt").read_text(),
    "box0": _try(0), "box1": _try(1), "box2": _try(2), "box4": _try(4), "box5": _try(5),
    "text": ("\n".join(s["body"] for s in LESSON["sections"])
             + "\n" + "\n".join(LESSON[k] for k in ("in_your_world", "mistake"))
             + "\n" + json.dumps(LESSON["lab"])
             + "\n" + "\n".join(s.get("try", {}).get("code", {}).get("run", "") for s in LESSON["sections"])).replace("`", ""),
    "note": (ROOT / "brief/retrofit/batch-11.md").read_text(),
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


A_R, N_R = "ar", "nr"
ALL = ["rack", "anna", "nina", "ben", "tally", "cat", "schema"]
R3 = [["r1"], ["r2"], ["r3"]]
R4 = [["r1"], ["r2"], ["r3"], ["r4"]]
V2 = [["v1"], ["v2"]]
V3 = [["v1"], ["v2"], ["v3"]]
V4 = [["v1"], ["v2"], ["v3"], ["v4"]]
HALF = {"rack": {"folders": [["pay", "half"]], "cur": None}}


def rows(n, mark=None):
    return {"tally": {"rows": ["rows:", n], "mark": mark}}


def S(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = dict(out.get(k, {}), **v)
    return out


things = json.loads(json.dumps(STAGE["things"]))
# the side notes of the stage stand on Anna and Nina in the smaller scene of the video: the left note goes further
# left, and the right note goes under Nina
SLOTS = json.loads(json.dumps(STAGE["slots"]))
SLOTS["left"]["wide"] = [-270, 20]
SLOTS["right"]["wide"] = [215, 125]

# ---- flat pictures
TREE = uml([
    {"id": "hint", "name": "version-hint.text", "x": 130, "y": 82, "n": 1,
     "fields": ["4"]},
    {"id": "meta", "name": "v4.metadata.json", "x": 410, "y": 95, "n": 2,
     "fields": ["schemas, partition spec", "snapshots: id, parent", "current-snapshot-id"]},
    {"id": "list", "name": "manifest list (Avro)", "x": 680, "y": 95, "n": 3,
     "fields": ["one per snapshot", "one row per manifest", "day range of each"]},
    {"id": "man", "name": "manifest (Avro)", "x": 640, "y": 340, "n": 4,
     "fields": ["one row per data file", "file_path, partition", "record_count", "amount_cents min, max"]},
    {"id": "data", "name": "Parquet data file", "x": 250, "y": 350, "n": 5,
     "fields": ["written one time", "created_at_day=2026-11-03"]},
], [
    {"id": "l_hint", "from": "hint", "to": "meta", "kind": "uses", "n": 2},
    {"id": "l_meta", "from": "meta", "to": "list", "kind": "uses", "n": 3},
    {"id": "l_list", "from": "list", "to": "man", "kind": "uses", "label": "3 manifests", "n": 4},
    {"id": "l_man", "from": "man", "to": "data", "kind": "uses", "label": "3 data files", "n": 5},
], label="The metadata tree of an Iceberg table: version-hint.text names v4.metadata.json, which names the manifest list "
         "of the current snapshot, which names manifests, which list Parquet data files with their column ranges")

SEQ_RACE = seq(["Writer A", "Table pointer", "Writer B"], [
    {"from": "Table pointer", "to": "Writer A", "label": "v2", "kind": "reply"},
    {"from": "Table pointer", "to": "Writer B", "label": "v2", "kind": "reply"},
    {"from": "Writer A", "to": "Table pointer", "label": "swap v2 for v3"},
    {"from": "Table pointer", "to": "Writer A", "label": "done", "kind": "reply"},
    {"from": "Writer B", "to": "Table pointer", "label": "swap v2 for v3"},
    {"from": "Table pointer", "to": "Writer B", "label": "Version 3 already exists", "kind": "reply"},
    {"from": "Writer B", "to": "Table pointer", "label": "read v3, swap v3 for v4"},
    {"from": "Table pointer", "to": "Writer B", "label": "done", "kind": "reply"},
], label="Two writers race: both read v2, A swaps v2 for v3, B's swap from v2 is refused, B reads v3 and swaps v3 for v4")

SEQ_CAT = seq(["Object store", "Anna", "Catalog", "Nina"], [
    {"from": "Anna", "to": "Object store", "label": "files, v4.metadata.json"},
    {"from": "Nina", "to": "Object store", "label": "her own new files"},
    {"from": "Anna", "to": "Catalog", "label": "swap v3 for v4"},
    {"from": "Catalog", "to": "Anna", "label": "done", "kind": "reply"},
    {"from": "Nina", "to": "Catalog", "label": "swap v3 for v4"},
    {"from": "Catalog", "to": "Nina", "label": "refused: v3 is old", "kind": "reply"},
], label="A metastore catalog: the writers put their files in the object store, and the catalog swaps the pointer only if "
         "it still names the old version")

STORY = {
    "slug": "batch-11", "lesson": "batch-11", "section": 0,
    "title": "One tag, many releases: how an Iceberg table commits",
    "chapter": "Step",
    "plan": [l.strip()[2:] for l in __doc__.split("The plan:")[1].strip().splitlines() if l.strip().startswith("- ")],
    "labels": STAGE["labels"],
    "alt": STAGE["alt"],
    "legend": STAGE["legend"],
    "view": STAGE["view"],
    "slots": SLOTS,
    "things": things,
    "links": STAGE["links"],
    "steps": [
        # ================= part 1: a folder reader sees half a write
        {"part": 0, "title": "A report counts half a write",
         "chips": ["A table that is a folder", "8 files of 1,000 land one by one", "A count that no write made"],
         "show": ALL, "set": S(HALF, rows("0")),
         "code": {"title": "AtomicCommitDemo.kt", "lines": cut("atomic",
             "for (f in files) {",
             "  val tmp = File(folder, \".${f.name}.tmp\")",
             "  f.copyTo(tmp)",
             "  tmp.renameTo(File(folder, f.name))",
             "  Thread.sleep(1_000)",
             "}")},
         "beats": [
             {"say": "It is month end at your payments company. The payments table lives in one folder of Parquet files.",
              "mark": ["rack"], "notes": [["top", "month end: one live folder", "sand"]]},
             {"say": "Anna loads 8 new files of 1,000 payments into that folder, one file each second.",
              "voice": "Anna loads eight new files of one thousand payments into that folder, one file each second.",
              "mark": ["anna"], "line": [0, 4],
              "move": [[A_R, "write", 0], [A_R, "write", 900], [A_R, "write", 1800]]},
             {"say": "Each file lands whole. She writes it under a hidden name, and then she renames it.",
              "mark": ["anna"], "line": [1, 2, 3]},
             {"say": "At the same time, Ben counts the rows of the table in a loop, for his month-end report.",
              "mark": ["ben"]},
             {"say": "Make a guess: which counts does Ben see?",
              "mark": ["tally"]},
         ]},
        {"part": 0, "title": "The folder is the table, so each file counts",
         "chips": ["Hive reads each file of the folder", "Nine counts, from 0 to 8,000", "Counts such as 3,000"],
         "show": ALL, "set": S(HALF, rows("3,000", "bad")),
         "code": {"title": "Output of AtomicCommitDemo", "lines": cut("box0",
             "plain folder, 8 files added one by one,",
             "the reader saw: [0, 1000, 2000, 3000, 4000,",
             "5000, 6000, 7000, 8000]")},
         "beats": [
             {"say": "Ben saw each count from 0 to 8,000, in steps of 1,000. Three runs gave the same counts.",
              "voice": "Ben saw each count from zero to eight thousand, in steps of one thousand. Three runs gave the same counts.",
              "mark": ["tally"], "line": [0, 1, 2]},
             {"say": "One count was 3,000. No write ever had 3,000 rows, and nobody got an error.",
              "voice": "One count was three thousand. No write ever had three thousand rows, and nobody got an error.",
              "mark": ["tally"], "line": [1], "notes": [["right", "3,000: no write made it", "danger"]]},
             {"say": "In the code, this folder is a Hive table. Each file in the folder is part of the table, from the moment it lands.",
              "mark": ["rack"], "notes": [["top", "a Hive table: the folder", "plain"]]},
             {"say": "A folder has two more problems. On S3, one list request returns at most 1,000 file names.",
              "voice": "A folder has two more problems. On S three, one list request returns at most one thousand file names.",
              "mark": ["rack"], "notes": [["top", "ListObjectsV2: 1,000 keys", "plain"]]},
             {"say": "And an engine finds a column by its name or its place in the file. So a rename confuses the old files.",
              "mark": ["rack"]},
         ]},
        {"part": 0, "title": "Write a full release, then move one tag",
         "chips": ["`writeTo(...).append()` on Iceberg", "Three commits of 8 files", "A tag moved with no check"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("0")),
         "code": {"title": "AtomicCommitDemo.kt and its output", "lines": cut("atomic box0",
             "repeat(3) {",
             "  spark.read().parquet(staged.absolutePath)",
             "    .writeTo(\"lake.pay.atomic\").append()",
             "}",
             "Iceberg table, 3 commits of 8 files each,",
             "the reader saw: [0, 8000, 16000, 24000]")},
         "beats": [
             {"say": "Your team deploys its services in a better way. Each release goes into a new folder, and one tag says current.",
              "mark": ["rack"], "notes": [["top", "release folders and one tag", "sand"]]},
             {"say": "A deploy writes the full release first, and then it moves the tag in one step. Nobody sees half a release.",
              "mark": ["rack"], "move": [[A_R, "write", 0], [A_R, "msg", 1300]]},
             {"say": "Apache Iceberg keeps a table the same way. A release folder is a snapshot, one version of the table, and the tag is the pointer.",
              "mark": ["rack"], "notes": [["top", "release: a snapshot", "sand"], ["left", "tag current: the pointer", "sand"]]},
             {"say": "Iceberg has three rules. First, a file is written one time and never changed.",
              "mark": ["rack"]},
             {"say": "Second, a tree of metadata files lists the data files of each version.",
              "mark": ["rack"]},
             {"say": "Third, one small pointer names the current version. A commit moves the pointer.",
              "mark": ["rack"], "notes": [["top", "a commit moves the pointer", "mint"]]},
             {"say": "Anna appends the same 8 files three times, as three commits. Now Ben sees only 0, 8,000, 16,000 and 24,000.",
              "voice": "Anna appends the same eight files three times, as three commits. Now Ben sees only zero, eight thousand, sixteen thousand and twenty-four thousand.",
              "mark": ["tally"], "line": [0, 1, 2, 3, 4, 5], "set": rows("24,000", "ok"),
              "move": [[A_R, "msg", 0]], "notes": [["right", "only whole commits", "mint"]]},
         ]},
        # ================= part 2: four levels of files, never edited
        {"part": 1, "title": "One pointer leads down four levels",
         "chips": ["`version-hint.text`, then `v4.metadata.json`", "A manifest list, manifests, Parquet", "A file edited by hand"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("24,000")),
         "flat": {"svg": TREE},
         "beats": [
             {"say": "What is inside one release? The pointer is a tiny file, `version-hint.text`, and it holds one number, 4.",
              "voice": "What is inside one release? The pointer is a tiny file, version hint dot text, and it holds one number, four.",
              "n": 1, "hi": ["hint"]},
             {"say": "The number names the table metadata, `v4.metadata.json`. It keeps the schemas, the partition spec and the list of snapshots.",
              "voice": "The number names the table metadata, V four dot metadata dot J S O N. It keeps the schemas, the partition spec and the list of snapshots.",
              "n": 2, "hi": ["meta", "l_hint"]},
             {"say": "Each snapshot has an id, the id of its parent, and the path of its manifest list.",
              "n": 2, "hi": ["meta.snapshots"]},
             {"say": "The manifest list is an Avro file, one for each snapshot. It has one row for each manifest, with its range of days.",
              "n": 3, "hi": ["list", "l_meta"]},
             {"say": "A manifest is an Avro file too. Each row is one data file: the path, the partition, the row count and the range of each column.",
              "n": 4, "hi": ["man", "l_list"]},
             {"say": "At the bottom are the data files, plain Parquet. Nobody edits a file at any level.",
              "n": 5, "hi": ["data", "l_man"]},
         ]},
        {"part": 1, "title": "The third commit reuses two old manifests",
         "chips": ["`PARTITIONED BY (days(created_at))`", "3 manifests, each `added_files 3`", "Small appends, small manifests"],
         "show": ALL, "set": S({"rack": {"folders": [["r1"], ["r2"], ["r3", "new"]], "cur": 2}}, rows("3,000")),
         "code": {"title": "Output of MetadataTreeDemo", "lines": cut("box1",
             "version-hint.text says: 4",
             "the current manifest list names 3 manifests:",
             "  d42d3969-b5b3-...  added_files 3",
             "  f45c9d20-27e6-...  added_files 3",
             "  55bfa73f-58f2-...  added_files 3")},
         "beats": [
             {"say": "The demo creates a payments table, partitioned by day. Then it appends 1,000 payments three times.",
              "voice": "The demo creates a payments table, partitioned by day. Then it appends one thousand payments three times.",
              "mark": ["anna"], "move": [[A_R, "write", 0], [A_R, "write", 700], [A_R, "write", 1400]]},
             {"say": "The metadata folder then held 4 metadata files: one from the create, and one for each append.",
              "voice": "The metadata folder then held four metadata files: one from the create, and one for each append.",
              "mark": ["rack"], "line": [0], "notes": [["top", "4 metadata files", "plain"]]},
             {"say": "It also held 3 manifest lists, 3 manifests and 9 data files.",
              "voice": "It also held three manifest lists, three manifests and nine data files.",
              "mark": ["rack"], "notes": [["top", "3 lists, 3 manifests", "plain"]]},
             {"say": "Make a guess: how many manifests did the third commit write?",
              "mark": ["rack"]},
             {"say": "Only one. The three manifests came from the three appends, so the third commit named the two old ones again.",
              "mark": ["rack"], "line": [1, 2, 3, 4], "notes": [["top", "1 new, 2 reused", "mint"]]},
             {"say": "Two snapshots share each manifest that did not change. So a new snapshot is cheap.",
              "mark": ["rack"]},
         ]},
        {"part": 1, "title": "Ben skips files by their column range",
         "chips": ["Column ranges in the manifest", "`amount_cents` from 149 to 250,067", "A matching range opens the file"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("3,000")),
         "code": {"title": "Output of MetadataTreeDemo", "lines": cut("box1",
             "one manifest, 3 entries",
             "(amount_cents is field 4):",
             "...day=2026-11-03/...",
             "rows 334  amount_cents 149..250,067",
             "...day=2026-11-01/...",
             "rows 333  amount_cents 4,955..247,930",
             "...day=2026-11-02/...",
             "rows 333  amount_cents 538..249,091")},
         "beats": [
             {"say": "A reader walks the tree from the top. It skips a manifest whose days cannot match.",
              "mark": ["ben"], "notes": [["left", "skip by day range", "plain"]]},
             {"say": "Inside one manifest, each data file has a lowest and a highest amount.",
              "mark": ["rack"], "line": [0, 1, 2, 4, 6]},
             {"say": "In this manifest, the amounts ran from 149 to 250,067 cents.",
              "voice": "In this manifest, the amounts ran from one hundred forty-nine to two hundred fifty thousand sixty-seven cents.",
              "mark": ["rack"], "line": [3, 5, 7]},
             {"say": "Ben asks for amounts above that range. So the reader skips the three files of that manifest, and it opens none of them.",
              "mark": ["ben"], "line": [3, 5, 7], "notes": [["right", "3 files skipped, none opened", "mint"]]},
             {"say": "These are the lowest and highest values of each Parquet column. Now they sit in the metadata.",
              "mark": ["rack"]},
         ]},
        {"part": 1, "title": "A reader never lists the folder",
         "chips": ["`MetadataWalk.dataFiles`", "Only files that a manifest names", "A file copied or deleted by hand"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("3,000")),
         "code": {"title": "MetadataWalk.kt", "lines": cut("walk",
             "fun dataFiles(manifestList: String) ...",
             "records(manifestList).map {",
             "  it.get(\"manifest_path\").toString() }",
             ".flatMap { manifest -> records(manifest) }",
             ".filter { (it.get(\"status\") as Int) != 2 }",
             ".map { (it.get(\"data_file\") ...",
             "  ... .get(\"file_path\") ...")},
         "beats": [
             {"say": "The lab code walks the tree the same way. It reads the manifest list, then each manifest that it names.",
              "mark": ["rack"], "line": [0, 1, 2, 3]},
             {"say": "It keeps each data file that is not deleted. It never lists the folder.",
              "mark": ["rack"], "line": [4, 5, 6]},
             {"say": "So a file that somebody copies into the folder by hand is in no manifest. No reader sees it.",
              "mark": ["anna"], "notes": [["top", "copied by hand: invisible", "danger"]]},
             {"say": "A file that somebody deletes by hand breaks each snapshot that lists it. Here, that is all three snapshots.",
              "mark": ["rack"], "set": {"rack": {"bad": True}},
              "notes": [["top", "deleted by hand: 3 broken", "danger"]]},
             {"say": "Change the table only through Iceberg. But what if Anna and Nina change it at the same time?",
              "mark": ["nina"]},
         ]},
        # ================= part 3: a commit is one compare-and-swap
        {"part": 2, "title": "A commit writes four files, then swaps",
         "chips": ["`rows.writeTo(name).append()`", "Five steps, the swap is last", "A job that dies leaves orphans"],
         "show": ALL, "set": S({"rack": {"folders": V2, "cur": 1}}, rows("3,000")),
         "code": {"title": "PaymentsTable.kt", "lines": cut("table",
             "fun append(rows: Dataset<Row>): Long {",
             "  // one write, one commit: new data files,",
             "     new manifest, new manifest list,",
             "     new metadata.json, pointer swap",
             "  rows.writeTo(name).append()")},
         "beats": [
             {"say": "Look at one commit from near. Anna appends rows, and Iceberg writes the new data files first.",
              "mark": ["anna"], "line": [0, 1, 4], "move": [[A_R, "write", 0], [A_R, "write", 600]]},
             {"say": "Then it writes a manifest that lists them, and a manifest list for the new snapshot.",
              "mark": ["anna"], "line": [2]},
             {"say": "Then it writes a new metadata file. The fifth and last step swaps the pointer to that file.",
              "mark": ["rack"], "line": [3], "set": {"rack": {"folders": V3, "cur": 2}}, "move": [[A_R, "msg", 0]],
              "notes": [["top", "step 5: the swap", "mint"]]},
             {"say": "Until the swap, no reader sees a new file. The Iceberg docs say that readers work without a lock.",
              "voice": "Until the swap, no reader sees a new file. The Iceberg docs say that readers work without a lock.",
              "mark": ["ben"], "notes": [["right", "readers take no lock", "plain"]]},
             {"say": "If Anna's job stops before the swap, her files are orphans, and the table did not change.",
              "mark": ["rack"]},
         ]},
        {"part": 2, "title": "Two writers start from one version",
         "chips": ["`commit(base, new)`", "A and B both start from `v2`", "B's base is old"],
         "show": ALL, "set": S({"rack": {"folders": V2, "cur": 1}}, rows("3,000")),
         "code": {"title": "CommitDemo.kt", "lines": cut("commit",
             "val baseA = a.current()",
             "val baseB = b.current()",
             "a.commit(baseA, TableMetadata",
             "  .buildFrom(baseA).setProperties(...",
             "try {",
             "  b.commit(baseB, TableMetadata",
             "    .buildFrom(baseB).setProperties(...",
             "} catch (e: CommitFailedException) {")},
         "beats": [
             {"say": "Now Anna and Nina both load the table. Both start from version 2, the file `v2.metadata.json`.",
              "voice": "Now Anna and Nina both load the table. Both start from version two, the file V two dot metadata dot J S O N.",
              "mark": ["anna", "nina"], "line": [0, 1], "notes": [["top", "two writers, one base: v2", "plain"]]},
             {"say": "A plain deploy script moves the tag with no check. So two deploys from one version both move it, and one change is lost.",
              "mark": ["rack"], "notes": [["top", "a script with no check", "danger"]]},
             {"say": "Iceberg checks first. Anna commits from v2, the pointer still names v2, so her swap moves it to v3.",
              "voice": "Iceberg checks first. Anna commits from V two, the pointer still names V two, so her swap moves it to V three.",
              "mark": ["anna"], "line": [2, 3], "set": {"rack": {"folders": V3, "cur": 2}},
              "move": [[A_R, "msg", 0]], "notes": [["left", "A: v2 to v3", "mint"]]},
             {"say": "Then Nina commits from her old base, v2. Make a guess: what does she get?",
              "voice": "Then Nina commits from her old base, V two. Make a guess: what does she get?",
              "mark": ["nina"], "line": [4, 5, 6], "set": {"rack": {"folders": V3, "cur": 2}}},
             {"say": "Her swap fails with `CommitFailedException`: Version 3 already exists.",
              "voice": "Her swap fails with a failed commit: version three already exists.",
              "mark": ["nina"], "line": [7], "set": {"rack": {"folders": V3, "cur": 2, "bad": True}},
              "move": [[N_R, "kill", 0]], "notes": [["right", "Version 3 already exists", "danger"]]},
         ]},
        {"part": 2, "title": "The loser builds again on the new version",
         "chips": ["Read, swap, refuse, read again", "A to v3, B to v4", "No lock in the whole race"],
         "show": ALL, "set": S({"rack": {"folders": V3, "cur": 2}}, rows("3,000")),
         "flat": {"svg": SEQ_RACE},
         "beats": [
             {"say": "Here is the race in order. Writer A reads version 2.",
              "voice": "Here is the race in order. Writer A reads version two.",
              "n": 1, "hi": ["m0"]},
             {"say": "Writer B reads version 2 too.",
              "voice": "Writer B reads version two too.",
              "n": 2, "hi": ["m1"]},
             {"say": "A asks the pointer to swap v2 for v3. The pointer still names v2, so the swap is done.",
              "voice": "A asks the pointer to swap V two for V three. The pointer still names V two, so the swap is done.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "B asks for the same swap, from v2. The pointer refuses: version 3 already exists.",
              "voice": "B asks for the same swap, from V two. The pointer refuses: version three already exists.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "B did not wait for a lock. It reads v3, applies its change again, and swaps v3 for v4.",
              "voice": "B did not wait for a lock. It reads V three, applies its change again, and swaps V three for V four.",
              "n": 8, "hi": ["m6", "m7"]},
         ]},
        {"part": 2, "title": "A retry rewrites only the small top files",
         "chips": ["`updateProperties().commit()`", "The table ends at `v4`", "Retry rules for each operation"],
         "show": ALL, "set": S({"rack": {"folders": V4, "cur": 3}}, rows("3,000")),
         "callout": ["insight", "Rule", "Swap the pointer only if it still names the version that you read."],
         "code": {"title": "CommitDemo.kt and its output", "lines": cut("commit box2",
             "tableB.updateProperties()",
             "  .set(\"settlement.run\", \"B\").commit()",
             "A commits: the table is now at v3",
             "B commits from the old base:",
             "Version 3 already exists",
             "B retries on top of A:",
             "the table is at v4.metadata.json,",
             "settlement.run = B")},
         "beats": [
             {"say": "Nina then uses the normal call, `updateProperties().commit()`. It loads v3, applies her change and swaps.",
              "voice": "Nina then uses the normal call, update properties, then commit. It loads V three, applies her change and swaps.",
              "mark": ["nina"], "line": [0, 1], "move": [[N_R, "msg", 0]]},
             {"say": "The table ended at `v4.metadata.json`, with the value that Nina set.",
              "voice": "The table ended at V four dot metadata dot J S O N, with the value that Nina set.",
              "mark": ["rack"], "line": [5, 6, 7], "notes": [["right", "B: retry ends at v4", "mint"]]},
             {"say": "This check and swap is a compare-and-swap. The whole method is optimistic concurrency: no lock, a check at the end, a retry.",
              "mark": ["rack"], "notes": [["top", "optimistic concurrency", "sand"]]},
             {"say": "A retry is cheap. The data files and the manifest stay, and only the small files at the top are written again.",
              "mark": ["nina"], "notes": [["top", "a retry: top files only", "mint"]]},
             {"say": "An append can always go on top of the new version. A compaction must check that its old files are still in the table.",
              "mark": ["rack"]},
             {"say": "But the swap itself must be safe. Where does the pointer live?",
              "mark": ["cat"]},
         ]},
        # ================= part 4: where the pointer lives: the catalog
        {"part": 3, "title": "In the lab, the highest file name wins",
         "chips": ["A Hadoop catalog: files only", "Rename to `v<V+1>.metadata.json`", "Unsafe on S3 and on a laptop"],
         "show": ALL, "set": S({"rack": {"folders": V3, "cur": 2}}, rows("3,000")),
         "code": {"title": "The Hadoop catalog commit", "lines": cut("text walk",
             "<uuid>.metadata.json",
             "Rename that file to v<V+1>.metadata.json.",
             "If the rename fails, read the current",
             "version and start again.",
             "metadata/version-hint.text")},
         "beats": [
             {"say": "The lab uses a Hadoop catalog. It keeps the pointer as file names: `v3.metadata.json` is current, because no `v4` exists.",
              "voice": "The lab uses a Hadoop catalog. It keeps the pointer as file names: V three is current, because no V four exists.",
              "mark": ["rack"], "line": [4], "notes": [["top", "the highest vN is current", "plain"]]},
             {"say": "A commit writes the new metadata to a file with a random name. Then it renames that file to the next version.",
              "mark": ["anna"], "line": [0, 1], "move": [[A_R, "write", 0], [A_R, "msg", 900]]},
             {"say": "If the rename fails, the writer reads the current version and starts again.",
              "mark": ["nina"], "line": [2, 3]},
             {"say": "So the rename must fail when the target file exists. H D F S gives that.",
              "mark": ["rack"]},
             {"say": "On object stores and on local disks, it is not safe. The spec marks this scheme as deprecated, and format version 4 removes it.",
              "voice": "On object stores and on local disks, it is not safe. The spec marks this scheme as deprecated, and format version four removes it.",
              "mark": ["rack"], "set": {"rack": {"bad": True}},
              "notes": [["top", "deprecated: unsafe on S3", "danger"]]},
         ]},
        {"part": 3, "title": "A catalog swaps only if V is current",
         "chips": ["A metastore table", "Check-and-put: V to V+1", "A swap with no check loses work"],
         "show": ALL, "set": S({"rack": {"folders": V3, "cur": 2}}, rows("3,000")),
         "flat": {"svg": SEQ_CAT},
         "beats": [
             {"say": "So the team moves the pointer into a catalog: a service or a database. The files stay in the object store.",
              "n": 0, "hi": ["p:Catalog", "p:Object store"]},
             {"say": "Anna writes her data files, her manifests and the new metadata file to the object store.",
              "n": 1, "hi": ["m0"]},
             {"say": "Nina writes her own new files at the same time. No reader sees them yet.",
              "n": 2, "hi": ["m1"]},
             {"say": "Anna asks the catalog to swap v3 for v4. V3 is still current, so the catalog swaps it.",
              "voice": "Anna asks the catalog to swap V three for V four. V three is still current, so the catalog swaps it.",
              "n": 4, "hi": ["m2", "m3"]},
             {"say": "Nina asks for the same swap. V3 is not current now, so the catalog refuses, and Nina builds again.",
              "voice": "Nina asks for the same swap. V three is not current now, so the catalog refuses, and Nina builds again.",
              "n": 6, "hi": ["m4", "m5"]},
             {"say": "This is a check-and-put. The Hive Metastore, a J D B C catalog, A W S Glue and rest catalogs work this way.",
              "n": 6, "hi": ["p:Catalog"]},
         ]},
        {"part": 3, "title": "S3 learned to swap in 2024",
         "chips": ["`If-None-Match` and `If-Match`", "August and November 2024", "Not measured: no S3 in the lab"],
         "show": ALL, "set": S({"rack": {"folders": V4, "cur": 3}}, rows("3,000")),
         "beats": []},   # its code and beats follow the list
        # ================= part 5: time travel
        {"part": 4, "title": "An old snapshot still reads 1,000 rows",
         "chips": ["`VERSION AS OF <snapshot id>`", "Now 2,000 rows, then 1,000", "Old snapshots cost storage"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("2,000")),
         "code": {"title": "Output of CommitDemo", "lines": cut("box4",
             "snapshots: 3694188353752718516 (append),",
             "3334911238808724736 (append), ...",
             "now: 2,000 rows",
             "VERSION AS OF the first snapshot: 1,000 rows",
             "TIMESTAMP AS OF just after the first commit:",
             "1,000 rows")},
         "beats": [
             {"say": "Months later, Ben looks at the ledger table. It got 1,000 payments, then two appends of 500.",
              "voice": "Months later, Ben looks at the ledger table. It got one thousand payments, then two appends of five hundred.",
              "mark": ["ben"], "line": [0, 1], "notes": [["top", "1,000, then 500 and 500", "plain"]]},
             {"say": "Today he counts 2,000 rows. Make a guess: what does the first snapshot count?",
              "voice": "Today he counts two thousand rows. Make a guess: what does the first snapshot count?",
              "mark": ["tally"], "line": [2], "notes": [["right", "now: 2,000 rows", "plain"]]},
             {"say": "With `VERSION AS OF` the first snapshot id, he reads 1,000 rows again. `TIMESTAMP AS OF` a time after that commit also gives 1,000.",
              "voice": "With version as of the first snapshot id, he reads one thousand rows again. Timestamp as of a time after that commit also gives one thousand.",
              "mark": ["tally"], "line": [3, 4, 5], "set": rows("1,000", "ok"),
              "notes": [["right", "first snapshot: 1,000 rows", "mint"]]},
             {"say": "Each snapshot still lists its own files, so the past stays readable. In the code, that is time travel.",
              "mark": ["rack"], "set": rows("1,000", "ok"), "notes": [["top", "an old release: time travel", "sand"]]},
             {"say": "The snapshots metadata table gave three ids, each with the operation append.",
              "mark": ["rack"], "line": [0, 1], "set": rows("1,000", "ok")},
         ]},
        {"part": 4, "title": "Keep the snapshot id of each report",
         "chips": ["`asOf(snapshotId)`", "A query keeps its snapshot", "An expire job ends the window"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("1,000")),
         "code": {"title": "PaymentsTable.kt", "lines": cut("table",
             "fun asOf(snapshotId: Long): Dataset<Row> =",
             "  // reads that snapshot's manifest list,",
             "     so it sees exactly the files",
             "  spark.sql(\"SELECT * FROM $name",
             "    VERSION AS OF $snapshotId\")")},
         "beats": [
             {"say": "The same rule protects each reader. A query that starts on one snapshot reads that snapshot to its end.",
              "mark": ["ben"], "line": [1, 2]},
             {"say": "Anna can commit in the middle, and Ben's query does not change. Nothing locks.",
              "mark": ["anna"], "move": [[A_R, "write", 0], [A_R, "msg", 900]]},
             {"say": "One morning, finance asks why a report changed. Ben keeps the snapshot id of each report now.",
              "mark": ["ben"], "notes": [["top", "keep the snapshot id", "mint"]]},
             {"say": "With that id, he runs the report again on the same data, and he compares two snapshots.",
              "mark": ["tally"], "line": [0, 3, 4]},
             {"say": "The window ends when old snapshots expire. An expire job removes them, and deletes the files that only they list.",
              "mark": ["rack"], "set": {"rack": {"folders": [["r1", "old"], ["r2"], ["r3"]], "cur": 2}},
              "notes": [["top", "an expire job removes r1", "danger"]]},
             {"say": "Then finance asks for a new name for a column.",
              "mark": ["schema"]},
         ]},
        # ================= part 6: rename and repartition with no rewrite
        {"part": 5, "title": "A rename keeps field id 4",
         "chips": ["`ALTER TABLE ... RENAME COLUMN`", "Field id 4; 0 files rewritten", "Old rows read NULL"],
         "show": ALL, "set": S({"rack": {"folders": R3, "cur": 2}}, rows("1,000")),
         "code": {"title": "EvolutionDemo.kt and its output", "lines": cut("evo box5",
             "optional int64 amount_cents = 4;",
             "RENAME COLUMN amount_cents TO amount_minor",
             "ADD COLUMN risk_score DOUBLE",
             "DROP COLUMN status",
             "data files rewritten: 0",
             "first row now:",
             "[0,305,GB,198877,2026-11-01 14:10:16.0,null]")},
         "beats": [
             {"say": "Finance wants `amount_cents` renamed to `amount_minor`. Make a guess: how many data files must change?",
              "voice": "Finance wants amount cents renamed to amount minor. Make a guess: how many data files must change?",
              "mark": ["schema"], "line": [1]},
             {"say": "Inside one Parquet file, the schema says `amount_cents = 4`. The 4 is a field id, a fixed number for the column.",
              "voice": "Inside one Parquet file, the schema says amount cents equals four. The four is a field id, a fixed number for the column.",
              "mark": ["schema"], "line": [0], "notes": [["top", "a column is id 4", "sand"]]},
             {"say": "Anna renames the column, adds `risk_score` and drops `status`. The count of rewritten data files is 0.",
              "voice": "Anna renames the column, adds risk score and drops status. The count of rewritten data files is zero.",
              "mark": ["anna"], "line": [1, 2, 3, 4], "set": {"rack": {"folders": R4, "cur": 3}},
              "move": [[A_R, "msg", 0]], "notes": [["left", "0 data files changed", "mint"]]},
             {"say": "A reader matches `amount_minor` to field id 4 in the old files. The new column has a new id, so old rows read null.",
              "voice": "A reader matches amount minor to field id four in the old files. The new column has a new id, so old rows read null.",
              "mark": ["schema"], "line": [5, 6], "set": {"rack": {"folders": R4, "cur": 3}}},
             {"say": "A format that matches by name can bring a dropped column back, when its name comes back. An id cannot.",
              "mark": ["schema"], "set": {"rack": {"folders": R4, "cur": 3}}},
         ]},
        {"part": 5, "title": "The day is a transform, not a column",
         "chips": ["`days(created_at)`", "One day plans 1 of 3 files", "No `dt` column to forget"],
         "show": ALL, "set": S({"rack": {"folders": R4, "cur": 3}}, rows("1,000")),
         "code": {"title": "EvolutionDemo.kt and its output", "lines": cut("evo box5",
             "PARTITIONED BY (days(created_at))",
             "data folders: [created_at_day=2026-11-01,",
             "created_at_day=2026-11-02,",
             "created_at_day=2026-11-03]",
             "WHERE created_at on 2026-11-02",
             "plans 1 of 3 data files")},
         "beats": [
             {"say": "The partition is a transform too. The table is partitioned by the day of `created_at`, and it has no day column.",
              "voice": "The partition is a transform too. The table is partitioned by the day of created at, and it has no day column.",
              "mark": ["rack"], "line": [0], "notes": [["top", "hidden partitioning", "sand"]]},
             {"say": "Writers compute the day, and the manifests record it. The folders get one name for each day.",
              "mark": ["rack"], "line": [1, 2, 3]},
             {"say": "Ben filters on `created_at` for one day. The plan read 1 of 3 data files.",
              "voice": "Ben filters on created at for one day. The plan read one of three data files.",
              "mark": ["ben"], "line": [4, 5], "notes": [["right", "1 of 3 files planned", "mint"]]},
             {"say": "Other transforms are hours, months, truncate and bucket.",
              "mark": ["rack"]},
         ]},
        {"part": 5, "title": "A new layout leaves old files alone",
         "chips": ["`ADD PARTITION FIELD bucket(4, merchant_id)`", "Spec 0: 3 files; spec 1: 12", "Engines that cannot read v3"],
         "show": ALL, "set": S({"rack": {"folders": R4, "cur": 3}}, rows("1,000")),
         "code": {"title": "EvolutionDemo.kt and its output", "lines": cut("evo box5",
             "ADD PARTITION FIELD bucket(4, merchant_id)",
             "partition spec 0: 3 files, 3000 rows",
             "partition spec 1: 12 files, 1000 rows",
             "created_at_day=2026-11-01/",
             "merchant_id_bucket_4=0",
             "format-version 3, next-row-id 100")},
         "beats": [
             {"say": "The layout can change too. Anna also splits new data by shop id into 4 buckets, and appends 1,000 rows.",
              "voice": "The layout can change too. Anna also splits new data by shop id into four buckets, and appends one thousand rows.",
              "mark": ["anna"], "line": [0], "move": [[A_R, "write", 0], [A_R, "msg", 900]]},
             {"say": "The old data kept spec 0, with 3 files and 3,000 rows. The new data went to spec 1, with 12 files.",
              "voice": "The old data kept spec zero, with three files and three thousand rows. The new data went to spec one, with twelve files.",
              "mark": ["rack"], "line": [1, 2], "notes": [["top", "spec 0 and spec 1", "plain"]]},
             {"say": "The new folders hold a day and a bucket. No old file moved, and the planner plans each spec on its own.",
              "mark": ["rack"], "line": [3, 4]},
             {"say": "Iceberg one point twelve made these tables with format version 2. The demo also made a version 3 table.",
              "voice": "Iceberg one point twelve made these tables with format version two. The demo also made a version three table.",
              "mark": ["rack"], "line": [5]},
             {"say": "Each row of it got a row id. Check that each engine of a table reads version 3 before you use it.",
              "voice": "Each row of it got a row id. Check that each engine of a table reads version three before you use it.",
              "mark": ["rack"], "line": [5], "notes": [["top", "v3: check each engine", "danger"]]},
         ]},
        {"part": 5, "title": "How to do it on your own computer",
         "chips": ["`./gradlew :bigdata:test`", "8 tests fail, then pass", "A walk that lists the folder"],
         "show": ALL, "set": S({"rack": {"folders": R4, "cur": 3}}, rows("1,000")),
         "flat": {"code": {"title": "Terminal, in the labs folder", "lines": cut("text note box2",
             "./gradlew :bigdata:test --tests 'sfz.batch.l11.*'",
             "8 tests completed, 8 failed",
             "",
             "Write PaymentsTable.create with hidden partitioning",
             "Write append, asOf and evolve from their KDoc.",
             "Write the three functions of MetadataWalk",
             "",
             "./gradlew :bigdata:test --tests 'sfz.batch.l11.*'",
             "All 8 tests in PaymentsTableTest and MetadataWalkTest pass.",
             "",
             "./gradlew :bigdata:demo",
             "  -Pmain=sfz.batch.l11.demo.CommitDemoKt",
             "B retries on top of A: the table is at",
             "v4.metadata.json, settlement.run = B")}},
         "beats": [
             {"say": "From the labs folder, run the tests of the lab with Gradle. On the test Mac, all eight tests failed.",
              "line": [0, 1]},
             {"say": "Write the table code: the create step, append, time travel and the rename. Then write the walk of the metadata tree.",
              "line": [3, 4, 5]},
             {"say": "Run the tests again, until all eight pass. The walk must give the same files as the files table of Spark.",
              "line": [7, 8]},
             {"say": "Last, run the commit demo, and say which metadata file the table ends at before you read the output.",
              "line": [10, 11, 12, 13]},
         ]},
        {"part": 5, "title": "Next month end, Ben counts only whole commits",
         "chips": ["A pointer, a tree, one swap", "Only whole commits", "A pointer with no safe swap"],
         "show": ALL, "set": S({"rack": {"folders": R4, "cur": 3}}, rows("0")),
         "code": {"title": "Where does the pointer live?", "lines": cut("text",
             "swap V for V+1",
             "only if V is still current.")},
         "beats": [
             {"say": "Next month end, Anna loads eight files again. Ben counts zero, then eight thousand, and no count in between.",
              "mark": ["tally"], "set": rows("8,000", "ok"), "move": [[A_R, "write", 0], [A_R, "msg", 1000]],
              "notes": [["right", "only whole commits", "mint"]]},
             {"say": "Nina changes the table at the same time. Her swap loses, and she builds again on the new version.",
              "mark": ["nina"], "set": rows("8,000", "ok"), "move": [[N_R, "msg", 0]]},
             {"say": "And Ben keeps the snapshot id next to his report, so he can read the same table again.",
              "mark": ["ben"], "set": rows("8,000", "ok")},
             {"say": "In your code, look for the place where the pointer of each table lives. Is it a catalog?",
              "mark": ["cat"], "set": rows("8,000", "ok"), "notes": [["top", "where does your pointer live?", "sand"]]},
             {"say": "Then look at its swap. Does it change the pointer only if the pointer still names the version that you read?",
              "mark": ["cat"], "line": [0, 1], "set": rows("8,000", "ok"),
              "notes": [["top", "swap if V is current", "mint"]]},
         ]},
    ],
}

# step 14 (S3): its panel and beats, set here to keep the list above short to read
_s3 = next(st for st in STORY["steps"] if st["title"].startswith("S3 learned"))
_s3["code"] = {"title": "S3 conditional writes", "lines": cut("text",
    "If-None-Match",
    "creates an object only if no object",
    "has its key.",
    "If-Match,",
    "which replaces an object only if its ETag",
    "is the one you read, on 25 November 2024.")}
_s3["beats"] = [
    {"say": "For years, object storage had no safe swap. Then A W S added conditional writes to S3.",
     "voice": "For years, object storage had no safe swap. Then A W S added conditional writes to S three.",
     "mark": ["rack"]},
    {"say": "`If-None-Match` creates an object only if no object has its key. It came in August 2024.",
     "voice": "The first, if none match, creates an object only if no object has its key. It came in August twenty twenty-four.",
     "mark": ["rack"], "line": [0, 1, 2], "notes": [["top", "If-None-Match: create once", "plain"]]},
    {"say": "`If-Match` replaces an object only if its E tag is the one that you read. A W S announced it on 25 November 2024.",
     "voice": "The second, if match, replaces an object only if its E tag is the one that you read. A W S announced it on November twenty-fifth, twenty twenty-four.",
     "mark": ["rack"], "line": [3, 4, 5], "notes": [["top", "If-Match: replace if unchanged", "plain"]]},
    {"say": "These are the two forms of compare-and-swap that a commit needs. The lab has no S3, so we did not measure them.",
     "voice": "These are the two forms of compare-and-swap that a commit needs. The lab has no S three, so we did not measure them.",
     "mark": ["rack"]},
    {"say": "A catalog does more than hold the pointer. It names the tables, controls access and serves each engine.",
     "mark": ["cat"], "notes": [["top", "a catalog names the tables", "mint"]]},
    {"say": "So real tables keep a catalog, also on an S3 bucket with conditional writes. And what about the old releases?",
     "voice": "So real tables keep a catalog, also on an S three bucket with conditional writes. And what about the old releases?",
     "mark": ["cat"]},
]

# The catalog and the schema card stand in the scene from the start, faint until the story comes to them (the catalog
# in part 4, the schema card in part 6), as in the stage. So the scene keeps one size in each step.
for _st in STORY["steps"]:
    if _st.get("flat"):
        continue
    for _b in _st["beats"]:
        _d = [t for t, faint in (("cat", _st["part"] < 3), ("schema", _st["part"] < 5)) if faint and t not in _b.get("mark", [])]
        if _d:
            _b["dim"] = _b.get("dim", []) + _d


def checks():
    """The rules of brief/STORY.md that storydeck.py does not check."""
    bad = []
    words = 0
    for s, st in enumerate(STORY["steps"]):
        if len(st["title"].split()) > 9:
            bad.append(f"step {s + 1}: title of {len(st['title'].split())} words")
        if not st["beats"]:
            bad.append(f"step {s + 1}: no beats")
        for b, bt in enumerate(st["beats"]):
            t = re.sub(r"`([^`]*)`", r"\1", bt.get("voice") or bt["say"])
            words += len(t.split())
            if re.search(r"\b[A-Z]{4,}\b", t):
                bad.append(f"step {s + 1} beat {b + 1}: a word of four capitals in the voice: {t[:50]}")
            if re.search(r"\b(would|could|might|should)\b", t, re.I):
                bad.append(f"step {s + 1} beat {b + 1}: a modal")
            if re.search(r"[\u2013\u2014]|n't\b|[^\x00-\x7f]", t):
                bad.append(f"step {s + 1} beat {b + 1}: a dash, a contraction or an accented letter")
            for w in re.findall(r"\b\w+ing\b", t):
                if w.lower() not in {"thing", "nothing", "string", "partitioning", "morning", "bring", "during"}:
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
                elif k not in st.get("show", []) + bt.get("add", []):
                    bad.append(f"step {s + 1} beat {b + 1}: {k} is not shown")
    return bad, words


if __name__ == "__main__":
    bad, words = checks()
    for b in bad:
        print("CHECK", b)
    out = ROOT / "content/story/batch-11.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(STORY, ensure_ascii=False, indent=1) + "\n")
    print(f"wrote {out.relative_to(ROOT)}: {len(STORY['steps'])} steps, {words} spoken words, about {words / 150:.1f} min")
