"""Lesson batch-11, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch11.py

The running example: the table `lake.pay.payments` of the demos, payments over three days from 2026-11-01, in an
Iceberg Hadoop catalog under labs/bigdata/build/l11. Each number and each output in the text comes from a run on
the test Mac (Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/batch-11.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, sequence, flow, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l11/demo/"
SPEC = "https://iceberg.apache.org/spec/"
REL = "https://iceberg.apache.org/docs/latest/reliability/"
EVO = "https://iceberg.apache.org/docs/latest/evolution/"

# ------------------------------------------------------------------ part 1
S0 = """Read a table through a list of its files, and change the list in one step. Then a reader never sees half a write. That rule is the core of a table format such as Apache Iceberg.

The old way is a folder. Hive, from the lesson on SQL over files, treats each file in the folder of a table as part of the table. A job writes its files one by one, as its tasks end. A report that reads the folder in the middle counts part of the job.

The box shows it. A reader thread counts rows in a loop while a writer adds 8 files of 1,000 payments. Each file lands whole: the demo writes it under a hidden name and renames it. On the test Mac, the reader of the plain folder saw each count from 0 to 8,000 in steps of 1,000, in three runs. Counts such as 3,000 belong to no write.

Then the demo appends the same 8 files to an Iceberg table, three times, as three commits. The reader saw 0, 8,000, 16,000 and 24,000, in three runs. Only whole commits.

A folder has two more problems. A listing is slow: on S3, one `ListObjectsV2` request returns up to 1,000 keys. An engine finds a column by its name or its place in the file, so a rename confuses old files.

Iceberg fixes the three with one design:

1. Each file is written one time and never changed.
2. A tree of metadata files lists the data files of each version of the table.
3. One small pointer names the current version. A commit moves the pointer.

Iceberg is a specification and a set of libraries. It is not a server. The table is files in your storage, and many engines read it, among them Spark and DuckDB. The lab uses Iceberg 1.12.0 with Spark 4.1.4, inside one JVM.

Next action: run `AtomicCommitDemo`, and write the counts that you expect before you read them."""


def fig0(wide):
    lab_ = ("Two versions of one reader. The reader of a plain folder saw nine counts, 0, 1k, 2k up to 8k, so it saw "
            "tables that no write made, such as 3k. The reader of the Iceberg table saw four counts: 0, 8k, 16k and 24k.")
    plain = ["0", "1k", "2k", "3k", "4k", "5k", "6k", "7k", "8k"]

    def a(s, x, y):
        w = 30
        for i, v in enumerate(plain):
            s.card(x + 7 + i * (w + 4.5), y + 16, w, 34, v, "acc" if v == "3k" else "peach", "lbl sm")
        s.text(x + 160, y + 82, "9 counts, 7 of them half a write", "cap mute")

    def b(s, x, y):
        for i, v in enumerate(["0", "8k", "16k", "24k"]):
            s.card(x + 18 + i * 74, y + 16, 64, 34, v, "mint", "lbl")
        s.text(x + 160, y + 82, "4 counts, each a whole commit", "cap mute")
    return compare(lab_, 96, ("Plain Parquet folder", a), ("Iceberg table", b), wide=wide)


FIG0 = figure(
    "A folder reader sees tables that no write made",
    "Each count that one reader thread saw while files arrived, in thousands of rows. Left: a plain folder. Right: an Iceberg table.",
    fig0(True), fig0(False),
    "Three runs of `AtomicCommitDemo` on the test Mac gave the same two sets. The accent marks 3,000, one count that no write made.")

# ------------------------------------------------------------------ part 2 (the video "iceberg-snapshots" sits here)
S1 = """Follow four levels of files from the pointer to the data. Each commit writes a new top and reuses each file below it that did not change.

From the top, in the table of the box:

1. `version-hint.text` holds one number, `4`. It is the pointer of the Hadoop catalog that the lab uses.
2. `v4.metadata.json` is the table metadata: the schemas, the partition spec, the settings and the list of snapshots. A snapshot is one version of the table. It has an id, the id of its parent and the path of its manifest list.
3. The manifest list is an Avro file, one for each snapshot. It has one row for each manifest, with the range of partition values in it.
4. A manifest is an Avro file with one row for each data file. The row has the path, the partition, the row count and the range of each column.
5. The data files are plain Parquet.

The demo creates `lake.pay.payments`, partitioned by day, and appends 1,000 payments three times. On the test Mac, `metadata/` then held 4 metadata files: `v1` from the create, and one for each append. It also held 3 manifest lists, 3 manifests and 9 data files.

The current manifest list named 3 manifests. Each had `added_files 3`. So the third commit wrote one new manifest and named the two old ones again. Two snapshots share each manifest that did not change, so a snapshot is cheap.

A reader walks the tree from the top. It skips a manifest whose day range cannot match, and a data file whose column range cannot match. In one manifest, `amount_cents` ran from 149 to 250,067. A query for a larger amount skips the three files of that manifest without one open. These are the Parquet min and max values of the lesson on columnar files, now in the metadata.

A reader never lists the folder. So a file that you copy into the folder by hand is not in the table. A file that you delete by hand breaks each snapshot that lists it.

Next action: run `MetadataTreeDemo`, and count the files under `metadata/` before you read the output."""


def tree_wide():
    s = Svg(700, 318, "The metadata tree of lake.pay.payments after three appends. version-hint.text holds 4 and points to "
                      "v4.metadata.json. That file names the current snapshot and its manifest list. The manifest list names "
                      "three manifests, one from each append. Each manifest lists three Parquet data files, one for each day.")
    rows = [(12, "version-hint.text: 4", "the pointer", "acc"),
            (74, "v4.metadata.json", "schemas, spec, snapshots", "butter"),
            (136, "manifest list", "one per snapshot", "butter")]
    for y, t, note, hue in rows:
        s.card(225, y, 250, 40, t, hue, "code" if "." in t else "lbl")
        s.text(490, y + 25, note, "cap mute", "start")
    for y in (52, 114):
        s.line(350, y + 2, 350, y + 18, "ln", True)
    for i, n in enumerate(["append 1", "append 2", "append 3"]):
        x = 40 + i * 220
        s.line(350, 178, x + 90, 204, "ln", True)
        s.card(x, 208, 180, 40, f"manifest {i + 1}", "lilac", sub=None)
        s.text(x + 90, 266, n + ": 3 data files", "cap mute")
        for k in range(3):
            s.rect(x + 18 + k * 52, 278, 40, 26, "card peach", rx=4)
    return s.svg()


def tree_phone():
    s = Svg(340, 368, "The metadata tree after three appends: version-hint.text holds 4, v4.metadata.json names the "
                      "current snapshot, its manifest list names three manifests, and each manifest lists three data files.")
    rows = [(8, "version-hint.text: 4", "the pointer", "acc"),
            (78, "v4.metadata.json", "schemas, spec, snapshots", "butter"),
            (148, "manifest list", "one for each snapshot", "butter")]
    for y, t, note, hue in rows:
        s.card(60, y, 220, 50, t, hue, "code" if "." in t else "lbl", sub=note)
    for y in (58, 128):
        s.line(170, y + 2, 170, y + 16, "ln", True)
    for i in range(3):
        x = 12 + i * 108
        s.line(170, 192, x + 50, 222, "ln", True)
        s.card(x, 226, 100, 38, f"manifest {i + 1}", "lilac", "lbl sm")
        s.text(x + 50, 282, "3 data files", "cap sm mute")
        for k in range(3):
            s.rect(x + 8 + k * 30, 294, 24, 22, "card peach", rx=4)
    s.text(170, 350, "a commit adds one manifest", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "One pointer leads down four levels to the data",
    "The files of `lake.pay.payments` after a create and three appends, from the top. A small orange card is one Parquet file.",
    tree_wide(), tree_phone(),
    "From the run of `MetadataTreeDemo` on the test Mac. The names of the manifests are UUIDs; the figure numbers them.")

# ------------------------------------------------------------------ part 3
S2 = """A commit writes its new files, and then it swaps the pointer, only if the pointer still names the version that the commit read. That check and swap is a compare-and-swap. If it fails, the writer builds its change again on the new version.

A commit has five steps:

1. Write the new data files.
2. Write a manifest that lists them.
3. Write a manifest list for the new snapshot.
4. Write the new metadata file.
5. Swap the pointer from the old metadata file to the new one.

Until step 5, no reader sees a new file. The Iceberg docs say that readers use a consistent snapshot "without holding a lock".

Two writers can start from one version. The box does that with the low level `commit(base, new)` of the Iceberg API. On the test Mac, writers A and B both started from `v2.metadata.json`. A committed, and the table moved to `v3.metadata.json`. Then B tried with its old base and got this:

```text
CommitFailedException: Version 3 already exists
```

B did not wait for a lock. Then B used the normal API, `updateProperties().commit()`. It loaded v3, applied its change again, and swapped. The table ended at `v4.metadata.json`, with B's setting.

This is optimistic concurrency: no lock during the work, a check at the end, and a retry after a lost race. The Iceberg docs say that this is the basis for serializable isolation. A retry is cheap, because the data files and the manifest stay. Only the small files at the top are written again.

The spec gives the rule for a retry. An append can always go on top of the new version. A compaction must check that the files that it replaces are still in the table. A schema change must check that the schema did not change.

Next action: run `CommitDemo`, and say which metadata file the table ends at before you read the output."""


def fig2(wide):
    return sequence(
        "Sequence with three parties. Writer A and writer B both read v2. A asks to swap v2 for v3, and the swap succeeds. "
        "B asks to swap v2 for v3, and the table refuses: version 3 already exists. B reads v3 again and swaps v3 for v4.",
        [(("Writer A", "A"), "sky"), (("Table pointer", "Pointer"), "butter"), (("Writer B", "B"), "sky")],
        [("reply", 1, 0, "v2"), ("reply", 1, 2, "v2"),
         ("call", 0, 1, ("swap v2 for v3", "v2 to v3")), ("reply", 1, 0, "done"),
         ("call", 2, 1, ("swap v2 for v3", "v2 to v3")),
         ("note", 1, ("Version 3 already exists", "v3 exists"), "acc"),
         ("call", 2, 1, ("read v3, swap v3 for v4", "v3 to v4")), ("reply", 1, 2, "done")], wide=wide)


FIG2 = figure(
    "Two writers race; the loser rebuilds on v3",
    "The messages of `CommitDemo`, from the top to the bottom. The pointer names the current metadata file.",
    fig2(True), fig2(False),
    "From the run of `CommitDemo` on the test Mac. B's retry goes through the normal API, which repeats a lost swap.")

# ------------------------------------------------------------------ part 4
S3 = """Keep the pointer where a compare-and-swap is safe. A folder on a laptop is good for a lab. A production table keeps its pointer in a catalog service or a database.

The lab uses a Hadoop catalog. It keeps the pointer as files: `v3.metadata.json` is the current version because no `v4` exists yet. The Iceberg spec gives its commit:

1. Write the new metadata to a file with a random name, `<uuid>.metadata.json`.
2. Rename that file to `v<V+1>.metadata.json`.
3. If the rename fails, read the current version and start again.

That rename must fail when the target exists. HDFS gives that. The spec now marks this scheme as deprecated, unsafe on object stores and on local file systems, and to be removed in format version 4.

The other scheme is a metastore table. A database or a service holds the pointer. It changes the pointer with a check-and-put: swap V for V+1 only if V is still current. The Hive Metastore, a JDBC catalog, AWS Glue and REST catalogs work this way. The lesson on row-level changes and catalogs opens them.

For years, object storage had no safe swap. Then AWS added conditional writes to S3. `If-None-Match` creates an object only if no object has its key. AWS announced `If-Match`, which replaces an object only if its ETag is the one you read, on 25 November 2024. The announcement links an earlier `If-None-Match` launch, in August 2024. These are the two forms of compare-and-swap that a commit needs.

Not measured: the lab has no S3.

A catalog does more than hold the pointer. It names the tables, controls access and serves each engine. So real tables keep a catalog even on an S3 bucket with conditional writes.

Next action: open `build/l11/warehouse/pay/ledger/metadata` after the box above, and find the highest `vN.metadata.json`."""


def where(catalog):
    def draw(s, x, y):
        s.card(x + 10, y + 8, 130, 44, "writer", "sky", sub="commit v4")
        if catalog:
            s.card(x + 180, y + 8, 130, 44, "catalog", "acc", sub="swaps v3 to v4")
            s.line(x + 144, y + 30, x + 174, y + 30, "ln", True)
            s.card(x + 90, y + 96, 140, 44, "object store", "lilac", sub="metadata files")
            s.line(x + 75, y + 56, x + 120, y + 90, "ln", True)
        else:
            s.card(x + 180, y + 8, 130, 44, "folder", "lilac", sub="rename to v4")
            s.line(x + 144, y + 30, x + 174, y + 30, "ln", True)
            s.card(x + 90, y + 96, 140, 44, "file system", "stone", sub="no v4 yet?")
            s.line(x + 245, y + 56, x + 200, y + 90, "ln-b")
    return draw


L3 = ("Two versions of one commit. With a Hadoop catalog, the writer renames a file to v4 in the folder, and the file "
      "system must refuse the rename if v4 exists. With a metastore catalog, the writer asks the catalog to swap its "
      "pointer from v3 to v4, and the metadata files stay in the object store.")
FIG3 = figure(
    "A catalog holds the pointer a folder cannot",
    "Where one commit swaps the pointer. Left: the Hadoop catalog of the lab. Right: a catalog with a database behind it.",
    compare(L3, 150, ("Hadoop catalog", where(False)), ("Metastore catalog", where(True))),
    compare(L3, 150, ("Hadoop catalog", where(False)), ("Metastore catalog", where(True)), wide=False),
    "From the Iceberg spec, sections \"File System Tables\" and \"Metastore Tables\". Not measured on S3.")

# ------------------------------------------------------------------ part 5
S4 = """Read an old snapshot with `VERSION AS OF <snapshot id>` or `TIMESTAMP AS OF '<time>'`. Each snapshot still lists its own files, so the past stays readable. That is time travel.

The box continues `CommitDemo`. The table `lake.pay.ledger` got 1,000 payments, then two appends of 500. On the test Mac:

```text
now: 2,000 rows
VERSION AS OF the first snapshot: 1,000 rows
TIMESTAMP AS OF just after the first commit: 1,000 rows
```

The `snapshots` metadata table gave three ids, each with the operation `append`. Spark also has `.history`, `.manifests` and `.files` for each Iceberg table.

The same rule isolates readers. A query that starts on snapshot S1 reads the files of S1 to its end, also when S2 commits in the middle. Nothing locks.

Time travel answers a common question of a data team: "Why did the report change?" Record the snapshot id that each report read. Then you can run the report again on the same data, and diff the two snapshots.

The window ends when old snapshots expire. An expire job removes them from the metadata and deletes the files that only they list. The lesson on row-level changes and catalogs runs it.

Next action: in `CommitDemo`, find the line that reads `TIMESTAMP AS OF`, and say why it gives the count of the first snapshot."""


def fig4(wide):
    return flow("Flow of one table through three snapshots: snapshot 1 with 1,000 rows, snapshot 2 with 1,500 rows, "
                "snapshot 3 with 2,000 rows, which is current. VERSION AS OF snapshot 1 still reads 1,000 rows.",
                [(("snapshot 1", "snapshot 1"), ("1,000 rows: VERSION AS OF", "1,000 rows, VERSION AS OF"), "acc"),
                 ("snapshot 2", ("1,500 rows, parent 1", "1,500 rows, parent 1"), "lilac"),
                 ("snapshot 3", ("2,000 rows, current", "2,000 rows, current"), "lilac")], wide=wide)


FIG4 = figure(
    "An old snapshot still reads its own 1,000 rows",
    "The snapshots of `lake.pay.ledger`, oldest first. Each has the id of its parent.",
    fig4(True), fig4(False),
    "From the run of `CommitDemo` on the test Mac. Snapshot 2 has 1,500 rows because each later append adds 500.")

# ------------------------------------------------------------------ part 6
S5 = """Change a column or the partition layout with `ALTER TABLE`, and no data file changes. Iceberg finds a column by a number, its field id, and a partition by a transform of a real column.

Each column gets a field id when it is made, and Iceberg writes the id into the Parquet files next to the name. The box prints the schema of one data file. On the test Mac, it read `optional int64 amount_cents = 4`: field id 4.

Then the demo renamed `amount_cents` to `amount_minor`, added `risk_score DOUBLE` and dropped `status`. It counted the data files that changed: 0. A reader matches `amount_minor` to field id 4 in the old files. The new column has a new id, so the old rows read NULL. The Iceberg docs list add, drop, rename, reorder and widen a type as metadata changes. They also warn that a format which matches by name can "un-delete" a column when a name comes back.

The partition is a transform too. `PARTITIONED BY (days(created_at))` has no `dt` column. Writers compute the day, the manifests record it, and a filter on `created_at` skips the other days. In the box, a filter on one day planned 1 of 3 data files. Other transforms are `hours`, `months`, `truncate` and `bucket(N, col)`.

The layout can change. After `ADD PARTITION FIELD bucket(4, merchant_id)`, the box appended 1,000 rows. Old data kept spec 0 with 3 files and 3,000 rows. New data went to spec 1, with 12 files and 1,000 rows, in folders such as `created_at_day=2026-11-01/merchant_id_bucket_4=0`. The planner plans each spec on its own.

Iceberg 1.12 created each table in this lesson with `format-version 2`. The demo also made a v3 table with `TBLPROPERTIES ('format-version' = '3')`. Its metadata had `next-row-id 100`, and each row got a `_row_id`. Check that each engine of a table reads v3 before you use it.

Next action: run `EvolutionDemo`, and find the number after `amount_cents` in the Parquet schema line."""


def ids_wide():
    s = Svg(700, 176, "A Parquet file stores the column amount_cents with field id 4. After the rename, the table schema "
                      "has amount_minor with field id 4, so the reader matches the two by the id. The new column "
                      "risk_score has a new id, which no old file has, so old rows read NULL.")
    s.text(160, 18, "old data file (Parquet)", "cap mute")
    s.text(540, 18, "table schema after the rename", "cap mute")
    s.card(40, 30, 240, 40, "amount_cents = 4", "lilac", "code")
    s.card(40, 92, 240, 40, "(no such id)", "stone", "code")
    s.card(420, 30, 240, 40, "amount_minor, id 4", "acc", "code")
    s.card(420, 92, 240, 40, "risk_score, new id", "sky", "code")
    s.line(416, 50, 286, 50, "ln", True)
    s.text(350, 44, "id 4", "cap")
    s.line(416, 112, 286, 112, "ln-r", True)
    s.text(350, 106, "NULL", "cap")
    s.text(350, 162, "the reader matches by id, not by name", "cap mute")
    return s.svg()


def ids_phone():
    s = Svg(340, 262, "A Parquet file stores amount_cents with field id 4. The table schema after the rename has "
                      "amount_minor with id 4, so they match. risk_score has a new id, so old rows read NULL.")
    s.text(170, 16, "table schema after the rename", "cap sm mute")
    s.card(10, 26, 155, 40, "amount_minor, 4", "acc", "code")
    s.card(175, 26, 155, 40, "risk_score, new", "sky", "code")
    s.line(87, 72, 87, 150, "ln", True)
    s.text(118, 114, "id 4", "cap sm")
    s.line(252, 72, 252, 150, "ln-r", True)
    s.text(286, 114, "NULL", "cap sm")
    s.card(10, 156, 155, 40, "amount_cents = 4", "lilac", "code")
    s.card(175, 156, 155, 40, "(no such id)", "stone", "code")
    s.text(170, 222, "old data file (Parquet)", "cap sm mute")
    s.text(170, 246, "match by id, not by name", "cap sm mute")
    return s.svg()


FIG5 = figure(
    "The file keeps id 4, so a rename changes no file",
    "One old data file and the table schema after `RENAME COLUMN` and `ADD COLUMN`. A solid line is a match.",
    ids_wide(), ids_phone(),
    "The id 4 is from the Parquet schema that `EvolutionDemo` printed on the test Mac. The new column gets an id that no old file has.")

# ------------------------------------------------------------------ the record
TESTS = "labs/bigdata/src/test/kotlin/sfz/batch/l11"
L = {
 "id": "batch-11",
 "format": 2,
 "title": "Lakehouse tables with Apache Iceberg",
 "minutes": 0,
 "goal": "By the end, you can follow an Iceberg table from its pointer to its Parquet files, and explain a commit as one compare-and-swap. You can also use time travel, renames and hidden partitioning with no rewrite.",
 "before": [
  {"id": "batch-04", "idea": "A Hive table is a folder, and each file in the folder of a partition is part of the table."},
  {"id": "batch-05", "idea": "A Parquet file keeps the lowest and highest value of each column, so a reader can skip it."}
 ],
 "warmup": {
  "q": "A reader thread counts the rows of a plain Parquet folder in a loop. A writer adds 8 files of 1,000 rows, one each second. Which counts does the reader see?",
  "options": ["Only 0 and 8,000, because each file lands whole",
              "Each count from 0 to 8,000 in steps of 1,000",
              "An error until the writer ends",
              "Only 0, until the writer closes the folder"],
  "answer": 1,
  "why": "On the test Mac, three runs of `AtomicCommitDemo` saw 0, 1,000, 2,000 and each step up to 8,000. Each file landed whole, but the folder is the table, so each new file joined the table at once. The same reader on an Iceberg table saw only whole commits: 0, 8,000, 16,000 and 24,000."
 },
 "sections": [
  {"h": "A folder reader sees half a write", "body": S0, "figure": FIG0,
   "refs": [{"title": "Amazon S3 API: ListObjectsV2", "url": "https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html", "kind": "docs"},
            {"title": "Apache Iceberg table spec", "url": SPEC, "kind": "docs"}],
   "try": {"title": "Count rows while a writer adds files", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box. The first run downloads the Spark jars.",
              "Before the output comes, write the counts that you expect for the folder and for the table.",
              "Compare the two sets with your guess."],
    "code": kt(D + "AtomicCommitDemo.kt", "sfz.batch.l11.demo.AtomicCommitDemoKt"),
    "expect": "```text\nplain folder, 8 files added one by one, the reader saw: [0, 1000, 2000, 3000, 4000, 5000, 6000, 7000, 8000]\nIceberg table, 3 commits of 8 files each, the reader saw: [0, 8000, 16000, 24000]\n```\n\nThree runs on the test Mac gave these two lines. Spark also prints log lines; the box leaves them out."}},
  {"h": "Four levels of files, never edited", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Iceberg spec: manifests and manifest lists", "url": SPEC + "#manifests", "kind": "docs"}],
   "try": {"title": "Walk the metadata tree of a table", "minutes": 5,
    "steps": ["Run `MetadataTreeDemo` from the `labs` folder with the command of the box.",
              "Before you read the output, write the number of `vN.metadata.json` files and of manifests.",
              "In the manifest, find the range of `amount_cents` for each data file."],
    "code": kt(D + "MetadataTreeDemo.kt", "sfz.batch.l11.demo.MetadataTreeDemoKt"),
    "expect": "Four metadata files and three manifests (the UUIDs and snapshot ids are different in each run):\n\n```text\nversion-hint.text says: 4\nv4.metadata.json: format-version 2, current-snapshot-id 9027216661246466972, partition spec [{\"name\":\"created_at_day\",\"transform\":\"day\",\"source-id\":6,\"field-id\":1000}]\n  snapshot 5845098990611493183 parent none                 added 3 files, table now 1000 rows, ...\n  snapshot 3456788467279195985 parent 5845098990611493183  added 3 files, table now 2000 rows, ...\n  snapshot 9027216661246466972 parent 3456788467279195985  added 3 files, table now 3000 rows, ...\nthe current manifest list names 3 manifests:\n  d42d3969-b5b3-...  added_files 3 existing_files 0\n  f45c9d20-27e6-...  added_files 3 existing_files 0\n  55bfa73f-58f2-...  added_files 3 existing_files 0\none manifest, 3 entries (amount_cents is field 4):\n  status 1  data/created_at_day=2026-11-03/00000-8-<uuid>-0-00001.parquet    rows 334  amount_cents 149..250,067\n  status 1  data/created_at_day=2026-11-01/00000-8-<uuid>-0-00003.parquet    rows 333  amount_cents 4,955..247,930\n  status 1  data/created_at_day=2026-11-02/00000-8-<uuid>-0-00002.parquet    rows 333  amount_cents 538..249,091\n```\n\nThe list of `metadata/` at the top of the output shows `v1` to `v4`, three `snap-...avro` manifest lists and three `...-m0.avro` manifests."}},
  {"h": "A commit is one compare-and-swap", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Iceberg: Reliability", "url": REL, "kind": "docs"},
            {"title": "Apache Iceberg spec: commit conflict resolution and retry", "url": SPEC + "#commit-conflict-resolution-and-retry", "kind": "docs"}],
   "try": {"title": "Lose a commit race", "minutes": 4,
    "steps": ["Read the part of `CommitDemo` before the two appends.",
              "Write what B's first `commit` does, and the metadata file at the end.",
              "Run the demo with the command of the box, and compare."],
    "code": kt(D + "CommitDemo.kt", "sfz.batch.l11.demo.CommitDemoKt"),
    "expect": "```text\nwriter A and writer B both start from v2.metadata.json\nA commits: the table is now at v3.metadata.json\nB commits from the old base: CommitFailedException: Version 3 already exists\nB retries on top of A: the table is at v4.metadata.json, settlement.run = B\n```\n\nThe lines after these belong to the box of the time travel part."}},
  {"h": "Where the pointer lives: the catalog", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Iceberg spec: file system tables", "url": SPEC + "#file-system-tables", "kind": "docs"},
            {"title": "AWS: Amazon S3 adds conditional writes with If-Match (25 November 2024)", "url": "https://aws.amazon.com/about-aws/whats-new/2024/11/amazon-s3-functionality-conditional-writes/", "kind": "docs"}]},
  {"h": "Time travel: read an old snapshot", "body": S4, "figure": FIG4,
   "refs": [{"title": "Apache Iceberg: Spark queries and time travel", "url": "https://iceberg.apache.org/docs/latest/spark-queries/", "kind": "docs"}],
   "try": {"title": "Read the table as it was", "minutes": 3,
    "steps": ["Keep the output of `CommitDemo` from the box of the commit part.",
              "Before you read its last four lines, write the three counts that you expect.",
              "Compare the counts with the snapshot ids on the line `snapshots:`."],
    "expect": "```text\nsnapshots: 3694188353752718516 (append), 3334911238808724736 (append), 7151742547845454443 (append)\nnow: 2,000 rows\nVERSION AS OF the first snapshot: 1,000 rows\nTIMESTAMP AS OF just after the first commit: 1,000 rows\n```\n\nYour snapshot ids are different. The counts are the same in each run."}},
  {"h": "Rename and repartition with no rewrite", "body": S5, "figure": FIG5,
   "refs": [{"title": "Apache Iceberg: Evolution", "url": EVO, "kind": "docs"}],
   "try": {"title": "Rename, drop and repartition", "minutes": 5,
    "steps": ["Run `EvolutionDemo` from the `labs` folder with the command of the box.",
              "Find the field id of `amount_cents` in the Parquet schema line.",
              "Find the number of data files that the three column changes rewrote.",
              "Find the folder of the new append, and its partition spec."],
    "code": kt(D + "EvolutionDemo.kt", "sfz.batch.l11.demo.EvolutionDemoKt"),
    "expect": "```text\ndata folders: [created_at_day=2026-11-01, created_at_day=2026-11-02, created_at_day=2026-11-03]\nWHERE created_at on 2026-11-02 plans 1 of 3 data files\na data file's Parquet schema: message table { required int64 payment_id = 1; optional int32 merchant_id = 2; required binary card_country (STRING) = 3; optional int64 amount_cents = 4; required binary status (STRING) = 5; optional int64 created_at (TIMESTAMP(MICROS,true)) = 6; }\nafter rename, add and drop: data files rewritten: 0\ncolumns now: payment_id, merchant_id, card_country, amount_minor, created_at, risk_score\nfirst row now: [0,305,GB,198877,2026-11-01 14:10:16.0,null]\npartition spec 0: 3 files, 3000 rows\npartition spec 1: 12 files, 1000 rows\na new data folder: created_at_day=2026-11-01/merchant_id_bucket_4=0\nlake.pay.v3: format-version 3, next-row-id 100\nv3 row lineage: [[0,0,1], [1,1,1]]\n```"}}
 ],
 "analogy": "Picture a deploy folder on a server: `releases/` holds one folder for each release, and the link `current` points to one of them. A deploy writes a new release folder in full, and then it moves `current` in one step. A user never sees half a release, and an old folder stays for a rollback. In Iceberg, the release folder is a snapshot and `current` is the pointer. The picture breaks at the race: a deploy script moves the link with no check, so two deploys can both move it. An Iceberg commit moves the pointer only if it still names the version that the writer read.",
 "in_your_world": "You meet Iceberg when a data team moves a Hive table to a lakehouse. You also meet it when your service writes events that analysts read in Spark, Trino or DuckDB. Look at the catalog first: the place of the pointer decides if two jobs can commit safely. When a report changes between two runs, read the `history` table and run the report again with `VERSION AS OF`. Keep the snapshot id next to each report.",
 "mistake": "The usual mistake is to fix a table by hand in its folder: copy a Parquet file in, or delete a bad one. A copied file is in no manifest, so no reader sees it. A deleted file breaks each snapshot that lists it, and queries fail with a missing file. Change the table through Iceberg: `INSERT`, `DELETE`, or the procedure `add_files` to register files that exist.",
 "worked": {
  "title": "Find what changed between two report runs",
  "steps": [
   {"say": "The report of 2026-11-03 gave two totals in two runs, and the code did not change. Start with the history of the table: which commits came between the two runs?", "lang": "sql",
    "code": "SELECT made_current_at, snapshot_id, parent_id\nFROM lake.pay.payments.history\nORDER BY made_current_at;"},
   {"say": "Read what each commit did. The `snapshots` table has the operation and a summary with the rows that each commit added and deleted.", "lang": "sql",
    "code": "SELECT snapshot_id, operation,\n       summary['added-records'] AS added,\n       summary['deleted-records'] AS deleted\nFROM lake.pay.payments.snapshots\nORDER BY committed_at;"},
   {"say": "Run the report on the snapshot that the first run read, and compare. Time travel makes each run repeatable.", "lang": "sql",
    "code": "SELECT merchant_id, sum(amount_cents) AS total\nFROM lake.pay.payments VERSION AS OF 5845098990611493183\nWHERE created_at >= '2026-11-03' AND created_at < '2026-11-04'\nGROUP BY merchant_id;"},
   {"say": "Make the next run repeatable on purpose. Read the current snapshot id one time, query that snapshot, and store the id with the output.", "lang": "kotlin",
    "code": "val snapshot = spark.sql(\n    \"SELECT snapshot_id FROM lake.pay.payments.snapshots ORDER BY committed_at DESC LIMIT 1\"\n).first().getLong(0)\nval report = spark.sql(\"SELECT ... FROM lake.pay.payments VERSION AS OF $snapshot ...\")\n// store `snapshot` next to the output of the report"}
  ]
 },
 "lab": {
  "title": "Build an Iceberg table, then walk its metadata",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l11/PaymentsTable.kt", f"{lab}/main/kotlin/sfz/batch/l11/MetadataWalk.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l11.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed on a `TODO`.",
   "Write `PaymentsTable.create` with hidden partitioning on the day of `created_at`.",
   "Write `append`, `asOf` and `evolve` from their KDoc. Run the 5 tests of `PaymentsTableTest`.",
   "Write the three functions of `MetadataWalk`: pointer, current snapshot, data files.",
   "Run all tests. The walk must give the same files as the `files` metadata table of Spark."
  ],
  "hints": [
   "`CREATE TABLE IF NOT EXISTS $name (...) USING iceberg PARTITIONED BY (days(created_at))`.",
   "After `rows.writeTo(name).append()`, read `SELECT snapshot_id FROM $name.snapshots ORDER BY committed_at DESC LIMIT 1`.",
   "Read JSON with `ObjectMapper().readTree(file)`, and Avro with `DataFileReader(File(path), GenericDatumReader<GenericRecord>())`. Skip manifest entries with `status` 2."
  ],
  "done_when": "All 8 tests in `PaymentsTableTest` and `MetadataWalkTest` pass."
 },
 "drill": {
  "title": "Iceberg in five statements",
  "minutes": 4,
  "prompt": "Close the lab, and write five Spark SQL statements. Create the payments table with hidden partitioning by day, and list its snapshots. Read it as of a snapshot id. Rename `amount_cents` to `amount_minor`. Group new data by `merchant_id` into 16 buckets. Then say which statement rewrites a data file.",
  "answer": {"lang": "sql", "src": "CREATE TABLE lake.pay.payments (payment_id BIGINT, merchant_id INT, amount_cents BIGINT, created_at TIMESTAMP)\nUSING iceberg PARTITIONED BY (days(created_at));\n\nSELECT snapshot_id, parent_id, operation FROM lake.pay.payments.snapshots;\n\nSELECT * FROM lake.pay.payments VERSION AS OF 5845098990611493183;\n\nALTER TABLE lake.pay.payments RENAME COLUMN amount_cents TO amount_minor;\n\nALTER TABLE lake.pay.payments ADD PARTITION FIELD bucket(16, merchant_id);\n\n-- none of them rewrites a data file: each one writes a new metadata file only\n"}
 },
 "recap": [
  "A folder is the table, so a reader sees each file as it lands; an Iceberg reader saw only whole commits.",
  "The pointer names a metadata file, which names a manifest list, which names manifests, which list Parquet files with column ranges.",
  "A commit writes new files and swaps the pointer only if it still names the old version; the loser builds again and retries.",
  "The pointer needs a safe compare-and-swap: a rename that fails on HDFS, or a check-and-put in a catalog.",
  "Each snapshot keeps its file list, so `VERSION AS OF` reads the past until the snapshot expires.",
  "Field ids and partition transforms let a rename, a new column and a new layout change only metadata."
 ],
 "quiz": [
  {"q": "A Spark job is in the middle of an append to an Iceberg table, and a report reads the table. What does the report see?",
   "options": ["The rows of the data files that the job wrote so far", "The table as it was, because no snapshot lists the new files yet",
               "An error, because the job locks the table", "A mix that depends on the order of the folder listing"],
   "answer": 1,
   "why": "A reader finds files only through the current snapshot. The new files are on disk, but no committed snapshot names them until the pointer swap. `AtomicCommitDemo` saw only whole commits."},
  {"q": "Two jobs append to one Iceberg table, and both start from version 7. What happens?",
   "options": ["The second commit deletes the snapshot of the first", "Both write `v8.metadata.json`, and the table breaks",
               "One swap wins; the other builds its append on v8 and commits v9", "The second job waits on a lock for the first"],
   "answer": 2,
   "why": "The swap succeeds only if the pointer still names v7. The loser gets a failed commit, reloads v8, applies its append again and swaps. In `CommitDemo`, B got `Version 3 already exists`, then committed v4."},
  {"q": "A table is `PARTITIONED BY (days(created_at))`. Which filter skips the files of the other days?",
   "options": ["`WHERE created_at >= '2026-11-03' AND created_at < '2026-11-04'`", "Only a filter on a `dt` column",
               "None, because Iceberg cannot skip on a timestamp", "Only a query that names the folder of the day"],
   "answer": 0,
   "why": "Iceberg knows that the partition value is the day of `created_at`, so it turns the range into days. In `EvolutionDemo`, a one-day filter planned 1 of 3 data files. A Hive table needed a filter on its `dt` column for the same skip.",
   "from": "batch-04"},
  {"q": "You rename `amount_cents` to `amount_minor`. How many data files does Iceberg rewrite?",
   "options": ["Each file that has the column", "Only the files of the newest snapshot",
               "None, because files store the field id", "Each file, but in the background"],
   "answer": 2,
   "why": "Each Parquet file stores the field id next to the name: `amount_cents = 4` in the demo. The rename keeps id 4, so old files still match. `EvolutionDemo` counted 0 rewritten files."},
  {"q": "Someone deletes, by hand, a data file of the first append to `lake.pay.payments`. Which snapshots break?",
   "options": ["Only the first snapshot", "None, because Iceberg keeps a copy",
               "Only the current snapshot", "All three, because each lists that file"],
   "answer": 3,
   "why": "The second and third snapshots reuse manifest 1 of the first append. So each of the three snapshots lists the deleted file, and each read of it fails."}
 ],
 "terms": [
  {"term": "Table format", "plain": "Rules for metadata files that list the data files, the columns and the history of a table."},
  {"term": "Snapshot", "plain": "One version of a table: the full set of its data files at one commit, with an id and a parent."},
  {"term": "Manifest", "plain": "An Avro file that lists data files with their partition, row count and column ranges."},
  {"term": "Manifest list", "plain": "An Avro file, one for each snapshot, that lists its manifests with their partition ranges."},
  {"term": "Optimistic concurrency", "plain": "Work with no lock, check at the commit, and retry after a lost race."},
  {"term": "Catalog", "plain": "The service or database that holds the pointer of each table and names the tables."},
  {"term": "Field id", "plain": "The fixed number of a column. Files store it, so a rename is safe."},
  {"term": "Hidden partitioning", "plain": "A partition value that a transform computes from a real column, so a query never names it."}
 ],
 "explain_back": {
  "prompt": "A teammate knows Hive tables. Explain why an Iceberg write is all or nothing for readers. Use the files of a commit and their order.",
  "answer": "A Hive table is its folder, so a reader in the middle of a write sees part of it. An Iceberg table is the file list of its current snapshot, and readers find files only through that list. A commit first writes the Parquet files, which no snapshot names. Then it writes a manifest for them, a manifest list that names the old manifests and the new one, and a metadata file with the new snapshot. Until here, each reader opens the old metadata file. The last step swaps the pointer to the new metadata file, only if the pointer still names the old one. A reader before the swap sees the old table, and a reader after it sees the new one. If the job dies before the swap, its files are orphans, and the table did not change."
 },
 "deeper": {
  "minutes": 10,
  "body": "The Hadoop catalog of the lab is for learning. The Iceberg spec marks its rename scheme as deprecated and unsafe on object stores and local file systems. Production tables use a catalog with a database or a service behind it. Examples are the Hive Metastore, a JDBC catalog, AWS Glue and REST catalogs such as Apache Polaris. The lesson on row-level changes and catalogs runs a JDBC catalog.\n\nOld snapshots cost storage. Each file that a kept snapshot lists stays on disk. The procedure `expire_snapshots` removes old snapshots and deletes the files that only they list, and `remove_orphan_files` deletes files that no snapshot lists. Small appends make small files and small manifests; `rewrite_data_files` and `rewrite_manifests` pack them in a new commit.\n\nFormat versions. Version 2 added row-level deletes. Version 3 adds deletion vectors, the VARIANT type, default column values and row lineage (`_row_id`). The spec says that version 4 removes the file system commit scheme and allows relative paths in metadata."
 },
 "sources": [
  {"title": "Apache Iceberg table spec", "url": SPEC},
  {"title": "Apache Iceberg: Reliability", "url": REL},
  {"title": "Apache Iceberg: Evolution", "url": EVO},
  {"title": "AWS: Amazon S3 adds conditional writes with If-Match (25 November 2024)", "url": "https://aws.amazon.com/about-aws/whats-new/2024/11/amazon-s3-functionality-conditional-writes/"},
  {"title": "Amazon S3 API: ListObjectsV2", "url": "https://docs.aws.amazon.com/AmazonS3/latest/API/API_ListObjectsV2.html"}
 ]
}


def words(s):
    return len([w for w in s.replace("`", "").split() if w.strip()])


prose = sum(words(s["body"]) for s in L["sections"])
tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
video = 4   # the video iceberg-snapshots, about 4 minutes (web/video/iceberg-snapshots.vtt)
est = prose / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + video
L["minutes"] = int(5 * round(est / 5))
# the stage: the lesson in six steps, at the top of the page (brief/gen/batch11_stage.py), added by another agent
from batch11_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    out = ROOT / "content/lessons/batch-11.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, "prose words", prose, "estimate", round(est, 1), "->", L["minutes"])
