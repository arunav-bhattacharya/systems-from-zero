"""Lesson batch-12, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch12.py

The running example: one evening batch of 30 refunds against the payments table of the demos (300,000 payments
over three days from 2026-11-01), in an Iceberg Hadoop catalog under labs/bigdata/build/l12. Each number and each
output in the text comes from a run on the test Mac (Apple M2 Max) or from a source that the text names. The runs
are listed in brief/retrofit/batch-12.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l12/demo/"
SPEC = "https://iceberg.apache.org/spec/"
PROC = "https://iceberg.apache.org/docs/latest/spark-procedures/"
CONF = "https://iceberg.apache.org/docs/latest/configuration/"
REST = "https://github.com/apache/iceberg/blob/main/open-api/rest-catalog-open-api.yaml"

# ------------------------------------------------------------------ part 1 (the video "iceberg-deletes" sits here)
S0 = """Apply corrections with `MERGE INTO`, and choose how Iceberg writes them: copy each touched file again, or write small delete files. The first is copy-on-write, the default. The second is merge-on-read.

Each evening, 30 refunds arrive. Their status must change from `CAPTURED` to `REFUNDED`. A database changes 30 rows in place. An Iceberg table cannot. Its rows are in Parquet files, and a Parquet file is never edited: its footer records the place and the range of each column chunk. So each change is new files and a new snapshot.

The box applies the same `MERGE INTO` of 30 refunds to three copies of a table with 300,000 payments, one data file for each day. On the test Mac, in three runs:

- Copy-on-write, format v2: wrote 3 data files, 3.1 MB. It copied 299,970 rows that did not change.
- Merge-on-read, format v2: wrote 3 small data files (6.4 KB) and 3 delete files (5.9 KB).
- Merge-on-read, format v3: wrote 3 small data files (7.3 KB) and 1 delete file (1.4 KB) with 3 deletion vectors.

Copy-on-write rewrote each file with a refund, so 10 refunds in a file cost the full file. A reader sees plain data files after it.

Merge-on-read moves the cost to the reader. After the v2 merge, a reader opened 6 data files and 3 delete files, in place of 3 files. Each read applies each delete file again.

Three table settings choose the mode for each kind of change: `write.merge.mode`, `write.update.mode` and `write.delete.mode`. The Iceberg docs give `copy-on-write` as the default of each.

Choose by the rhythm of the changes. Large changes that come rarely: copy-on-write. Small changes that come often: merge-on-read, with compaction on a schedule. A feed of a few hundred corrections every few minutes against large files is the case for merge-on-read.

Next action: run `RowLevelDemo`, and write the bytes that you expect for each table before you read them."""


def fig0(wide):
    return bars([("copy-on-write, v2", 3100, "3.1 MB", "lilac"),
                 ("merge-on-read, v2", 12.3, "12.3 KB", "lilac"),
                 ("merge-on-read, v3", 8.7, "8.7 KB", "lilac")], 3100,
                "Bars of the bytes that one MERGE of 30 refunds wrote: copy-on-write on v2 wrote 3.1 MB, merge-on-read on "
                "v2 wrote 12.3 KB, merge-on-read on v3 wrote 8.7 KB.", 0, wide=wide)


FIG0 = figure(
    "Copy-on-write wrote 3.1 MB to change 30 rows",
    "Bytes that one `MERGE INTO` of 30 refunds wrote, data files and delete files together. One scale: the two merge-on-read bars are too short to see.",
    fig0(True), fig0(False),
    "Three runs of `RowLevelDemo` on the test Mac gave the same sizes. The v2 merge wrote 6.4 KB of data and 5.9 KB of deletes, the v3 merge 7.3 KB and 1.4 KB.")

# ------------------------------------------------------------------ part 2
S1 = """A delete file tells a reader which rows of a data file no longer count. Iceberg has three kinds: position deletes, equality deletes and deletion vectors.

A position delete names a data file and a row position in it. The box prints one position delete file of the v2 merge. Payments 0, 3,000 and 6,000 all live in the file of the first day, at the positions 0, 1,000 and 2,000. A reader of that data file reads the delete file too, and skips those three rows. The new versions of the rows are in the small new data file.

An equality delete names a value, such as "payment_id = 1042", and it can apply to many data files. The spec says that it uses the field ids of the table. It is cheap to write, because the writer does not look for the row. Each reader compares rows with it.

Format version 3 adds deletion vectors. A deletion vector is a bitmap for one data file: bit P set means that row P is deleted. The spec stores it in a Puffin file. It also says that a data file has at most one deletion vector in a snapshot. So a writer merges a new delete into the vector that exists. In the box, the v3 merge wrote 3 vectors, one for each touched data file, in one Puffin file of 1.4 KB.

The spec marks position delete files as deprecated in v3. A reader of a v3 table loads at most one small bitmap for each data file, also after many batches of changes.

Before you set `format-version` to 3, check that each engine that reads the table supports v3.

Next action: in the output of `RowLevelDemo`, find the three positions of the position delete file, and say why they are 1,000 apart."""


def delfile_wide():
    s = Svg(700, 216, "A position delete file has rows of two fields, file_path and pos. Its three rows all name the data file of "
                      "the first day, with the positions 0, 1000 and 2000. These are payments 0, 3000 and 6000.")
    s.text(350, 18, "one position delete file of the v2 merge", "cap mute")
    s.card(60, 30, 380, 36, "file_path", "stone", "lbl")
    s.card(450, 30, 190, 36, "pos", "stone", "lbl")
    for i, (pos, pay) in enumerate([("0", "payment 0"), ("1000", "payment 3,000"), ("2000", "payment 6,000")]):
        y = 74 + i * 40
        s.card(60, y, 380, 34, "file of 1 November", "lilac" if i else "lilac", "code")
        s.card(450, y, 190, 34, pos, "acc" if i == 1 else "peach", "code")
    s.text(350, 208, "the reader skips rows 0, 1000 and 2000 of that file", "cap mute")
    return s.svg()


def delfile_phone():
    s = Svg(340, 230, "A position delete file: three rows, each with the data file of the first day and a position, 0, 1000 and 2000.")
    s.text(170, 16, "one position delete file", "cap sm mute")
    s.card(10, 26, 200, 34, "file_path", "stone", "lbl sm")
    s.card(220, 26, 110, 34, "pos", "stone", "lbl sm")
    for i, pos in enumerate(["0", "1000", "2000"]):
        y = 68 + i * 40
        s.card(10, y, 200, 34, "file of 1 November", "lilac", "code")
        s.card(220, y, 110, 34, pos, "acc" if i == 1 else "peach", "code")
    s.text(170, 210, "rows 0, 1000, 2000: skipped", "cap sm mute")
    return s.svg()


FIG1 = figure(
    "A position delete names a file and a row",
    "The three rows of one position delete file, as `RowLevelDemo` printed them. The data file name is shortened.",
    delfile_wide(), delfile_phone(),
    "From the run of `RowLevelDemo` on the test Mac. Positions start at 0 (Iceberg spec, \"Position Delete Files\").")

# ------------------------------------------------------------------ part 3
S2 = """Run `rewrite_data_files` to pack small data files and their delete files into a few large files. That procedure is compaction.

Merge-on-read and frequent appends leave many small files. A table format removes the folder listing. Each data file still costs an open and a footer read, and a reader applies each delete file.

The box builds that state on one day of a merge-on-read table. Twelve appends of 5,000 payments stand for a stream that commits every few minutes. Then three `MERGE` batches refund 20 payments each. On the test Mac, before the compaction:

- 15 snapshots: 12 `append`, 3 `overwrite`.
- 15 data files of about 44 KB, and 12 delete files.
- A full scan planned 15 file tasks, which must apply 12 delete files.

The compaction call of the box:

```sql
CALL lake.system.rewrite_data_files(
  table => 'pay.stream',
  options => map('min-input-files', '2', 'delete-file-threshold', '1',
                 'remove-dangling-deletes', 'true'))
```

It rewrote 15 data files (666.1 KB) into 1 and removed the 12 delete files. After it, a full scan planned 1 file task with no delete file. The counts by status were the same before and after: 59,940 `CAPTURED` and 60 `REFUNDED`. The compaction added two snapshots with the operation `replace`: the data did not change, only its layout.

The Iceberg docs give the defaults: the bin-pack strategy, 5 for `min-input-files`, a target of 512 MB per file. The default `delete-file-threshold` is so high that delete files alone never start a rewrite, so the box sets 1.

Compaction is a normal commit, so it can race with a writer, as in the lesson on Iceberg tables. If a correction changes a file during the rewrite, one commit fails its check and runs again. Run compaction on a schedule, one partition at a time, and leave out the partition that a stream writes now. On a large table, `partial-progress.enabled` commits groups of files before the full rewrite ends.

Next action: run `CompactionDemo`, and write the number of file tasks that you expect after the compaction."""


def day(after):
    def draw(s, x, y):
        if after:
            s.card(x + 12, y + 18, 294, 54, "1 data file", "acc", sub="about 640 KB")
            s.text(x + 160, y + 112, "0 delete files, 1 task", "cap mute")
        else:
            for k in range(15):
                s.rect(x + 12 + (k % 8) * 37, y + 8 + (k // 8) * 30, 30, 22, "card lilac", rx=4)
            for k in range(12):
                s.rect(x + 12 + (k % 12) * 25, y + 72, 18, 14, "card peach", rx=3)
            s.text(x + 160, y + 112, "15 data, 12 delete files", "cap mute")
    return draw


L2 = ("Two versions of one day of the table. Before compaction: 15 small data files and 12 small delete files, so a scan "
      "plans 15 tasks. After compaction: 1 data file of about 640 KB and no delete file, so a scan plans 1 task.")
FIG2 = figure(
    "Compaction turned 15 files and 12 deletes into 1",
    "One day of `lake.pay.stream`. Purple: a data file. Orange: a delete file.",
    compare(L2, 120, ("Before compaction", day(False)), ("After compaction", day(True))),
    compare(L2, 120, ("Before compaction", day(False)), ("After compaction", day(True)), wide=False),
    "From `CompactionDemo` on the test Mac. The size of the new file was 632.9 KB, 633.8 KB and 645.0 KB in three runs.")

# ------------------------------------------------------------------ part 4
S3 = """Run `expire_snapshots` to give disk space back, and `remove_orphan_files` for files that no snapshot ever listed. Compaction makes a table fast, not small.

The box makes 5 appends and a compaction. On the test Mac, the current snapshot then listed 3 data files, and `data/` held 18 Parquet files. The older snapshots still list the other 15, and time travel can still read them: the first snapshot gave 1,000 rows.

`expire_snapshots` removes old snapshots from the metadata. Then it deletes each file that only those snapshots used: data files, delete files, manifests and manifest lists. The docs give the defaults: snapshots older than 5 days go, and the newest 1 stays. In the box, with everything but the newest snapshot expired, it deleted 15 data files, 5 manifests and 5 manifest lists. `data/` went from 18 Parquet files to 3.

The price is history. Time travel to the first snapshot then failed:

```text
Cannot find snapshot with ID 4368179828578709939
```

So the retention time is a business decision. If an auditor can ask which payments a report read last month, keep a month of snapshots.

An orphan file is a file in the table folder that no snapshot ever listed. An example is the output of a job that crashed before its commit. Expiry cannot find it. `remove_orphan_files` lists the folder and deletes each file that no snapshot names.

That is dangerous for a job that writes now: its files are not committed yet, and they look like orphans. So the procedure deletes only files older than a cut-off, 3 days by default. In the box, a cut-off of now failed with `Cannot remove orphan files with an interval less than 24 hours`. With a cut-off one day back, it removed the file of a job that crashed three days ago. It kept the file of a job that writes now.

Run the three jobs on a schedule: compact, then expire, then remove orphans now and then. Nothing fails when you skip them. The table only gets slower and larger.

Next action: run `CleanupDemo`, and write the number of Parquet files in `data/` after the expiry before you read it."""


def fig3(wide):
    return sequence(
        "Sequence with three parties. A running job writes a data file into the table folder and has not committed. "
        "The cleanup asks to remove orphans older than now, and Iceberg refuses: interval less than 24 hours. The cleanup "
        "asks again with a cut-off one day back, and the folder removes only the crashed job's file from three days ago. "
        "The file of the running job stays.",
        [(("Running job", "Job"), "mint"), (("Table folder", "Folder"), "lilac"), (("Orphan cleanup", "Cleanup"), "sky")],
        [("call", 0, 1, ("write file 00100, no commit", "write 00100")),
         ("call", 2, 1, ("older than now", "cut-off: now")),
         ("note", 1, ("refused: less than 24 hours", "refused: < 24 h"), "acc"),
         ("call", 2, 1, ("older than a day", "cut-off: 1 day")),
         ("reply", 1, 2, ("removed 00099 (3 days old)", "removed 00099")),
         ("note", 1, ("00100 kept: newer than cut-off", "00100 kept"), "lilac")], wide=wide)


FIG3 = figure(
    "The cut-off keeps a running job’s file",
    "The calls of the orphan part of `CleanupDemo`, from the top to the bottom.",
    fig3(True), fig3(False),
    "From `CleanupDemo` on the test Mac. The demo stands for the running job with a new file; it does not commit it.")

# ------------------------------------------------------------------ part 5
S4 = """The catalog holds the pointer of each table and does the compare-and-swap of each commit. In the Iceberg JDBC catalog, a commit is one SQL `UPDATE` with the old pointer in its `WHERE`.

The JDBC catalog keeps one row for each table in the table `iceberg_tables`. The Iceberg 1.12.0 jar has this statement for a commit:

```sql
UPDATE iceberg_tables
SET metadata_location = ? , previous_metadata_location = ?
WHERE catalog_name = ? AND table_namespace = ? AND table_name = ?
  AND metadata_location = ?
```

The last `?` is the metadata file that the writer started from. If another writer moved the pointer first, the `WHERE` matches no row, and the commit fails. It is the check that you write for any shared row: change it only if it is still the value that you read.

The box runs this catalog on an SQLite file, `bigdata/build/l12/catalog.db`. On the test Mac, each commit moved the row to a new file, `00001` to `00003`, and kept the old one in `previous_metadata_location`. Then writers A and B started from `00002`. A moved the row to `00003`. B got `CommitFailedException: Cannot commit: stale table metadata`, and the row stayed at `00003`.

A JDBC catalog needs the database driver, a password and the same Iceberg version in each engine. The Iceberg REST catalog protocol puts the catalog behind HTTP. A client loads a table with `GET /v1/{prefix}/namespaces/{namespace}/tables/{table}`. It commits with a `POST` to the same path, with requirements and updates. If a requirement fails, the server answers 409, "CommitFailedException, one or more requirements failed". The server can also hand out storage credentials for one table.

Apache Polaris and Unity Catalog are REST catalog servers, and cloud providers run their own. Choose one that each of your engines can reach.

Next action: run `CatalogDemo`, then read the row with the `sqlite3` command of the box."""


def fig4(wide):
    return sequence(
        "Sequence with three parties. Writer A sends UPDATE ... WHERE metadata_location = 00002, and one row changes to 00003. "
        "Writer B sends the same UPDATE with 00002, and no row matches, so B gets CommitFailedException: stale table metadata.",
        [(("Writer A", "A"), "sky"), (("iceberg_tables", "catalog row"), "lilac"), (("Writer B", "B"), "sky")],
        [("call", 0, 1, ("UPDATE ... WHERE location = 00002", "if 00002")),
         ("reply", 1, 0, ("row now 00003", "00003")),
         ("call", 2, 1, ("UPDATE ... WHERE location = 00002", "if 00002")),
         ("note", 1, ("no row matches", "no match"), "acc"),
         ("reply", 1, 2, ("CommitFailedException: stale", "stale"))], wide=wide)


FIG4 = figure(
    "The second UPDATE matches no row, so B fails",
    "Two commits to one JDBC catalog row, from the top to the bottom. Both writers started from `00002`.",
    fig4(True), fig4(False),
    "The statement is from the Iceberg 1.12.0 jar (`JdbcUtil`). The result is from `CatalogDemo` on the test Mac.")

# ------------------------------------------------------------------ part 6
S5 = """Delta Lake and Apache Hudi make the same trade as Iceberg with other files, and DuckLake keeps the metadata in a database. Each keeps Parquet data files that are never edited, and commits in one step.

Delta Lake keeps a log in place of a tree. The Delta protocol names each commit file by its version, zero-padded to 20 digits, in the folder `_delta_log/`: `00000000000000000007.json`. A commit file holds `add` and `remove` actions for data files. A checkpoint holds the full state up to one version, so a reader starts from the newest checkpoint and replays the commit files after it. Version 7 can exist only one time, so one of two writers wins. Delta also has deletion vectors, which mark rows of a data file as removed.

Apache Hudi names the two write modes as table types. The Hudi docs say that a Copy On Write table writes new base files for an update. A Merge On Read table writes updates and deletes to log files, and merges them at query time or in a compaction.

DuckLake keeps the snapshots, the columns and the file lists as rows in a SQL database. Its spec asks for a database with transactions and primary keys, and it stores the data in Parquet files. The DuckLake docs say that DuckLake 1.1 needs DuckDB 2.0.0 or later. A small change writes a few rows, not a manifest, a manifest list and a metadata file. Each reader needs that database.

Choose by the engines that you run. Most engines read and write Iceberg, so Iceberg with a REST catalog is a safe default for a payments company. On Databricks, Delta is the default. A small team that works in DuckDB can look at DuckLake.

The compare box below the parts shows one append in Iceberg and in Delta, file by file.

Next action: read the compare box, and find the file whose creation is the commit in each format."""

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-12",
 "format": 2,
 "title": "Row-level changes, compaction and catalogs",
 "minutes": 0,
 "goal": "By the end, you can apply corrections to an Iceberg table and choose copy-on-write or merge-on-read. You can also keep the table fast and small with compaction and clean-up, and say what a catalog does.",
 "before": [
  {"id": "batch-11", "idea": "An Iceberg commit writes new files, then swaps the pointer only if it still names the version that the writer read."},
  {"id": "batch-05", "idea": "A Parquet file ends with a footer that records the place and the range of each column chunk, so a file is never edited."}
 ],
 "warmup": {
  "q": "An Iceberg table holds 300,000 payments in 3 files, one for each day. One `MERGE INTO` refunds 30 payments, 10 in each file. With the default settings, how much does it write?",
  "options": ["About 10 KB: only the 30 changed rows", "About 3 MB: the three files again, with the changes",
              "Nothing new: Iceberg edits the rows in the files", "About 1 MB: the first file that it finds"],
  "answer": 1,
  "why": "The default mode of each row-level change is copy-on-write. Each file with a changed row is written again in full. On the test Mac, `RowLevelDemo` wrote 3.1 MB and copied 299,970 unchanged rows. Merge-on-read wrote about 12 KB, and the readers paid for it."
 },
 "sections": [
  {"h": "Copy the file, or write a delete", "body": S0, "figure": FIG0,
   "refs": [{"title": "Apache Iceberg: Configuration, write properties", "url": CONF, "kind": "docs"}],
   "try": {"title": "One batch of refunds, three ways", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the output comes, write the bytes that you expect for each of the three tables.",
              "Compare your guess with the three `wrote` lines."],
    "code": kt(D + "RowLevelDemo.kt", "sfz.batch.l12.demo.RowLevelDemoKt"),
    "expect": "```text\ncopy-on-write, v2: wrote 3 data files (3.1 MB) and no delete file\n  dropped 3 data files from the snapshot, copied 299,970 unchanged rows\n  a reader now opens 3 data files and 0 delete files; refunded rows: 30\nmerge-on-read, v2: wrote 3 data files (6.4 KB) and 3 delete files (5.9 KB)\n  dropped 0 data files from the snapshot, copied 0 unchanged rows\n  a reader now opens 6 data files and 3 delete files; refunded rows: 30\nmerge-on-read, v3: wrote 3 data files (7.3 KB) and 1 delete file (1.4 KB) holding 3 deletion vectors\n  dropped 0 data files from the snapshot, copied 0 unchanged rows\n  a reader now opens 6 data files and 1 delete file; refunded rows: 30\none position delete file, created_at_day=2026-11-01/00000-25-<uuid>-00002-deletes.parquet:\n  file_path = created_at_day=2026-11-01/00001-21-<uuid>-0-00001.parquet, pos = 0\n  file_path = created_at_day=2026-11-01/00001-21-<uuid>-0-00001.parquet, pos = 1000\n  file_path = created_at_day=2026-11-01/00001-21-<uuid>-0-00001.parquet, pos = 2000\n```\n\nThree runs on the test Mac gave the same lines."}},
  {"h": "Delete files and deletion vectors", "body": S1, "figure": FIG1,
   "refs": [{"title": "Apache Iceberg spec: delete formats and deletion vectors", "url": SPEC + "#deletion-vectors", "kind": "docs"}],
   "try": {"title": "Read a position delete file", "minutes": 2,
    "steps": ["Keep the output of `RowLevelDemo` from the box above.",
              "Payments are spread over 3 days by `id mod 3`. Write the position of payment 3,000 in the file of the first day.",
              "Compare your answer with the second `pos` line."],
    "expect": "Position 1,000. The first day holds the payments 0, 3, 6 and up, in order of `payment_id`. So payment 3,000 is row 1,000 of that file, and payment 6,000 is row 2,000."}},
  {"h": "Compaction packs small files", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Iceberg: Spark procedures, rewrite_data_files", "url": PROC + "#rewrite_data_files", "kind": "docs"}],
   "try": {"title": "Pile up small files, then compact", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the second report, write the file tasks and delete files that you expect.",
              "Compare the two lines `rows:`. They must be the same."],
    "code": kt(D + "CompactionDemo.kt", "sfz.batch.l12.demo.CompactionDemoKt"),
    "expect": "```text\nbefore compaction: 15 snapshots (12 append, 3 overwrite), 15 data files averaging 44.4 KB, 12 delete files\n  a full scan plans 15 file tasks, which must apply 12 delete files\n  rows: CAPTURED 59940, REFUNDED 60\nrewrite_data_files: rewrote 15 data files (666.1 KB) into 1, removed 12 delete files\nafter compaction: 17 snapshots (12 append, 3 overwrite, 2 replace), 1 data file averaging 632.9 KB, 0 delete files\n  a full scan plans 1 file task, which must apply 0 delete files\n  rows: CAPTURED 59940, REFUNDED 60\n```\n\nThe size of the new file changes from run to run: 632.9 KB, 633.8 KB and 645.0 KB in three runs."}},
  {"h": "Expire snapshots, remove orphans", "body": S3, "figure": FIG3,
   "refs": [{"title": "Apache Iceberg: Spark procedures, expire_snapshots and remove_orphan_files", "url": PROC + "#expire_snapshots", "kind": "docs"}],
   "try": {"title": "Count files on disk, then expire", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Write the Parquet files in `data/` that you expect after the compaction and after the expiry.",
              "Find the file that the second `remove_orphan_files` keeps, and say why."],
    "code": kt(D + "CleanupDemo.kt", "sfz.batch.l12.demo.CleanupDemoKt"),
    "expect": "```text\nafter 5 appends and a compaction: 6 snapshots; the current one lists 3 data files; data/ holds 18 Parquet files\ntime travel to the first snapshot: 1000 rows\nexpire_snapshots: deleted 15 data files, 5 manifests, 5 manifest lists\nafter expire_snapshots: 1 snapshots; the current one lists 3 data files; data/ holds 3 Parquet files\ntime travel to the first snapshot: Cannot find snapshot with ID 4368179828578709939\nremove_orphan_files, older than now: Cannot remove orphan files with an interval less than 24 hours.\nremove_orphan_files, older than a day: removed [00099-crashed-job.parquet]\nstill in created_at_day=2026-11-03/: [00000-18-<uuid>-0-00001.parquet, 00100-job-still-running.parquet]\n```\n\nYour snapshot id is different. The cleanup keeps `00100-job-still-running.parquet` because the file is newer than the cut-off."}},
  {"h": "The catalog holds the pointer", "body": S4, "figure": FIG4,
   "refs": [{"title": "Apache Iceberg: REST catalog OpenAPI specification", "url": REST, "kind": "docs"},
            {"title": "Apache Iceberg: JDBC catalog", "url": "https://iceberg.apache.org/docs/latest/jdbc/", "kind": "docs"}],
   "try": {"title": "Read the row of the catalog", "minutes": 4,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the line of writer B, write what its commit does.",
              "Run `sqlite3 -line bigdata/build/l12/catalog.db \"SELECT * FROM iceberg_tables\"` from the `labs` folder."],
    "code": kt(D + "CatalogDemo.kt", "sfz.batch.l12.demo.CatalogDemoKt"),
    "expect": "```text\nafter CREATE TABLE: pay.payments -> 00000-<uuid>.metadata.json (previous: null)\nafter the 1st append: pay.payments -> 00001-<uuid>.metadata.json (previous: 00000-<uuid>.metadata.json)\nafter the 2nd append: pay.payments -> 00002-<uuid>.metadata.json (previous: 00001-<uuid>.metadata.json)\nafter writer A's commit: pay.payments -> 00003-<uuid>.metadata.json (previous: 00002-<uuid>.metadata.json)\nwriter B, from the old version: CommitFailedException: Cannot commit: stale table metadata\nafter writer B's attempt: pay.payments -> 00003-<uuid>.metadata.json (previous: 00002-<uuid>.metadata.json)\nrows: 2,000\n```\n\n`sqlite3` 3.54.0 on the test Mac printed the row (paths and UUIDs shortened):\n\n```text\n              catalog_name: shop\n           table_namespace: pay\n                table_name: payments\n         metadata_location: .../warehouse/shop/pay/payments/metadata/00003-9a1a7a5a-....metadata.json\nprevious_metadata_location: .../warehouse/shop/pay/payments/metadata/00002-78711e22-....metadata.json\n```\n\nmacOS has `sqlite3`. On Linux, install the package `sqlite3`."}},
  {"h": "Delta Lake, Hudi and DuckLake", "body": S5,
   "no_figure": "The compare box of the lesson shows one append in Iceberg and in Delta as two file trees. A drawing here repeats it, and the other facts of the part are single facts about three products.",
   "refs": [{"title": "Delta Lake transaction log protocol", "url": "https://github.com/delta-io/delta/blob/master/PROTOCOL.md", "kind": "docs"},
            {"title": "Apache Hudi: Table types", "url": "https://hudi.apache.org/docs/table_types", "kind": "docs"},
            {"title": "DuckLake specification: introduction", "url": "https://ducklake.select/docs/stable/specification/introduction", "kind": "docs"}]}
 ],
 "analogy": "Picture the printed price list of a shop. A price changes, and the list cannot change. You can print the full list again: that is copy-on-write. Or you can staple a correction sheet to it: that is merge-on-read. After ten sheets, a customer reads ten sheets to find one price, so you print a clean list: that is compaction. Old lists in the drawer are old snapshots, and somebody must clear the drawer.\n\nThe picture breaks at the reader. A person reads a sheet one time and remembers it, but a query applies each delete file on each read.",
 "in_your_world": "You meet this when your service sends corrections, refunds or GDPR deletes into a lakehouse table. Read the three `write.*.mode` settings of the table before you add a feed. Ask the data team where compaction, `expire_snapshots` and `remove_orphan_files` run, and how long snapshots stay. That retention decides how far back an audit can read.",
 "mistake": "The usual mistake is to switch a table to merge-on-read and schedule nothing. Each batch adds small data files and delete files, and reads get slower each day with no error. Schedule `rewrite_data_files` for the partitions that change, then `expire_snapshots`. Watch the count of delete files in the `delete_files` metadata table.",
 "compare": {
  "title": "One append in Iceberg and in Delta Lake (a sketch, names shortened)",
  "a": {"label": "Apache Iceberg", "lang": "text", "title": "a tree of metadata files, and a catalog",
        "src": "payments/\n  data/created_at_day=2026-11-03/\n    00000-....parquet             new data file\n  metadata/\n    3f2c...-m0.avro               new manifest: the new file, with stats\n    snap-5087...-3f2c....avro     new manifest list: old manifests + new one\n    00008-....metadata.json       new table metadata\n\ncommit: the catalog swaps its pointer 00007 -> 00008,\n        only if it still names 00007"},
  "b": {"label": "Delta Lake", "lang": "text", "title": "a numbered log of JSON commits",
        "src": "payments/\n  part-00000-....parquet          new data file\n  _delta_log/\n    00000000000000000006.json     earlier commits\n    00000000000000000007.json     new: an \"add\" action for the new file\n    ...checkpoint.parquet         the full state up to one version\n\ncommit: create 00000000000000000007.json,\n        and version 7 exists only one time"},
  "note": "Both formats write the data file first, where no reader sees it, and both commit in one step that fails for the second writer. Iceberg's step is a swap in a catalog, and a reader walks down a tree from the pointer. Delta's step is the next numbered log file, and a reader loads the newest checkpoint and replays the files after it."
 },
 "worked": {
  "title": "Write one MERGE for refunds, voids and late payments",
  "steps": [
   {"say": "A correction feed has three kinds of rows. A refund changes the status and the amount. A void removes a payment. A late payment is new. Register the feed as a view.", "lang": "kotlin",
    "code": "corrections.createOrReplaceTempView(\"corrections\")"},
   {"say": "Match on `payment_id`. The `WHEN` clauses run in order, so the void clause comes before the update clause.", "lang": "sql",
    "code": "MERGE INTO l12.pay.payments t\nUSING corrections c\nON t.payment_id = c.payment_id\nWHEN MATCHED AND c.status = 'VOID' THEN DELETE\nWHEN MATCHED THEN UPDATE SET t.status = c.status, t.amount_cents = c.amount_cents\nWHEN NOT MATCHED AND c.status <> 'VOID' THEN INSERT *"},
   {"say": "Read what the commit did from the summary of the newest snapshot. On a copy-on-write table, `deleted-data-files` counts the files that it rewrote. On merge-on-read, `added-position-delete-files` or `added-dvs` counts the deletes.", "lang": "sql",
    "code": "SELECT operation, summary\nFROM l12.pay.payments.snapshots\nORDER BY committed_at DESC\nLIMIT 1;"}
  ]
 },
 "lab": {
  "title": "Correct payments, then compact and clean up",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l12/PaymentCorrections.kt", f"{lab}/main/kotlin/sfz/batch/l12/TableMaintenance.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l12.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 7 failed on a `TODO`.",
   "Write `PaymentCorrections.create`: partitioned by `days(created_at)`, with the format version and the three modes.",
   "Write `applyCorrections` as the worked example shows. Run the 4 tests of `PaymentCorrectionsTest`.",
   "Write `TableMaintenance.health` from the metadata tables, then `compact` and `expireSnapshots`.",
   "Run all tests. Compaction must leave one file for each day and no delete file."
  ],
  "hints": [
   "`TBLPROPERTIES ('format-version' = '$formatVersion', 'write.merge.mode' = '${mode.property}', ...)`.",
   "The catalog is `name.substringBefore('.')`. The procedure takes `table => '${name.substringAfter('.')}'`.",
   "`expire_snapshots` takes `older_than => TIMESTAMP '2026-11-07 10:15:00'` in the session time zone, and `retain_last => 1`."
  ],
  "done_when": "All 7 tests in `PaymentCorrectionsTest` and `TableMaintenanceTest` pass."
 },
 "drill": {
  "title": "Pick the mode and the jobs",
  "minutes": 4,
  "prompt": "Close the lab. A feed applies about 200 corrections every 5 minutes to a table of 512 MB files, and a report reads the table each night. Write the three table settings, and the two procedures with the order in which they run.",
  "answer": {"lang": "sql", "src": "ALTER TABLE lake.pay.payments SET TBLPROPERTIES (\n  'write.merge.mode'  = 'merge-on-read',\n  'write.update.mode' = 'merge-on-read',\n  'write.delete.mode' = 'merge-on-read');\n\n-- each night, before the report: pack the small files and apply the deletes\nCALL lake.system.rewrite_data_files(table => 'pay.payments',\n  options => map('min-input-files', '2', 'delete-file-threshold', '1'));\n\n-- then give the space of old snapshots back\nCALL lake.system.expire_snapshots(table => 'pay.payments', retain_last => 1);\n"}
 },
 "recap": [
  "Copy-on-write rewrote 3.1 MB to refund 30 rows; merge-on-read wrote about 12 KB and gave the readers delete files.",
  "A position delete names a file and a row; v3 keeps one deletion vector per data file in a Puffin file.",
  "Compaction turned 15 small data files and 12 delete files into 1 file, with the same rows, in a `replace` commit.",
  "`expire_snapshots` deletes the files that only old snapshots list, and ends time travel to them; `remove_orphan_files` keeps files newer than its cut-off.",
  "The catalog swaps the pointer: one conditional `UPDATE` in a JDBC catalog, or a `POST` with requirements in a REST catalog.",
  "Delta Lake, Hudi and DuckLake make the same trade with a log, table types or a database."
 ],
 "quiz": [
  {"q": "A feed applies about 200 corrections every 5 minutes to an Iceberg table of 512 MB files. The changes hit about 50 files. Which setup fits?",
   "options": ["Copy-on-write, so that reads stay simple", "Merge-on-read, and compaction on a schedule",
               "Append each change as a new row, and remove repeats in each query", "Copy-on-write with a target file size of 1 MB"],
   "answer": 1,
   "why": "Copy-on-write rewrites each touched file: up to 50 files of 512 MB every 5 minutes. Merge-on-read writes a few small files for each batch, and the compaction pays back the readers. Files of 1 MB give the small-file problem."},
  {"q": "After `rewrite_data_files` on a large table, its storage got larger. Why?",
   "options": ["Compaction writes each file two times for safety", "The new files have less compression",
               "Older snapshots still list the old files until they expire", "Compaction failed and left orphan files"],
   "answer": 2,
   "why": "Compaction commits a `replace` snapshot with the new files, and the older snapshots still list the old ones. In `CleanupDemo`, `data/` held 18 files with 3 in the current snapshot, until `expire_snapshots` deleted 15."},
  {"q": "Someone runs `remove_orphan_files` with a cut-off of 10 minutes ago. What does Iceberg's Spark procedure do?",
   "options": ["It deletes each file that no snapshot lists", "It refuses, because the interval is less than 24 hours",
               "It deletes the files of old snapshots", "It deletes the delete files of the current snapshot"],
   "answer": 1,
   "why": "In `CleanupDemo`, a cut-off of now failed with `Cannot remove orphan files with an interval less than 24 hours`. A job that writes now has files that no snapshot lists yet, so a short cut-off can delete them before the commit."},
  {"q": "Two jobs commit through an Iceberg JDBC catalog at one moment, and both start from metadata file `00007`. What does the catalog database see?",
   "options": ["Two UPDATEs with `metadata_location = '00007'`; the first changes the row, the second matches none",
               "A row lock that the first job holds for its full run", "Two UPDATEs, and the last one wins",
               "Two INSERTs, one row for each job"],
   "answer": 0,
   "why": "The commit statement has the old location in its `WHERE`. After the first commit, the row names `00008`, so the second statement matches no row and its job gets `CommitFailedException`. It is the same compare-and-swap as the Hadoop catalog of the lesson on Iceberg tables.",
   "from": "batch-11"},
  {"q": "A v3 table gets 20 batches of deletes on one data file. How many deletion vectors does a reader load for that file?",
   "options": ["20, one for each batch", "One, because a writer merges new deletes into the vector",
               "None, because v3 rewrites the file", "It depends on the number of Puffin files"],
   "answer": 1,
   "why": "The Iceberg spec allows at most one deletion vector for a data file in a snapshot, and a writer merges new deletes into it. Position delete files can pile up in v2; deletion vectors cannot."}
 ],
 "terms": [
  {"term": "Copy-on-write", "plain": "A row-level change that writes each touched data file again, with the change in it."},
  {"term": "Merge-on-read", "plain": "A row-level change that leaves data files alone and writes delete files that readers apply."},
  {"term": "Position delete", "plain": "A delete that names a data file and a row position in it."},
  {"term": "Deletion vector", "plain": "A bitmap of the deleted rows of one data file, in a Puffin file. Format version 3."},
  {"term": "Compaction", "plain": "A rewrite of many small files and their deletes into a few large files, with the same rows."},
  {"term": "Snapshot expiry", "plain": "The removal of old snapshots and of the files that only they list."},
  {"term": "Orphan file", "plain": "A file in the table folder that no snapshot lists, for example from a crashed job."},
  {"term": "Catalog", "plain": "The service or database that holds the pointer of each table and swaps it at each commit."}
 ],
 "explain_back": {
  "prompt": "A teammate set a table to merge-on-read for an hourly correction feed. Now the nightly report is slow, and the bucket grows. Explain why, and what to schedule.",
  "answer": "Each hourly batch writes small data files and delete files, and each read must open them and apply each delete. Over days, one partition gets dozens of small files, so the report plans many tasks. The bucket grows because each old snapshot still lists its files, and Iceberg keeps them for time travel. Schedule `rewrite_data_files` on the partitions that changed: it packs the files and applies the deletes in a `replace` commit with the same rows. Then run `expire_snapshots` with a retention that the business agrees, so the old files go. Run `remove_orphan_files` now and then with a cut-off of days, to clear files of crashed jobs."
 },
 "deeper": {
  "minutes": 10,
  "body": "Equality deletes come from writers that cannot find a row cheaply, such as a stream from change data capture. The Iceberg spec says that equality delete files must not be added to v4 tables, and that old ones must become deletion vectors.\n\nCompaction has more strategies than bin-pack. A sort strategy also sorts rows on the way, so the column ranges of each file get narrow and readers skip more files. `rewrite_position_delete_files` packs position delete files, and `rewrite_manifests` repacks manifests after many small commits.\n\nA REST catalog can vend credentials: the client sends the header `X-Iceberg-Access-Delegation`, and the catalog returns storage credentials for that one table. The engine then needs no key of its own for the bucket."
 },
 "sources": [
  {"title": "Apache Iceberg table spec", "url": SPEC},
  {"title": "Apache Iceberg: Spark procedures", "url": PROC},
  {"title": "Apache Iceberg: REST catalog OpenAPI specification", "url": REST},
  {"title": "Delta Lake transaction log protocol", "url": "https://github.com/delta-io/delta/blob/master/PROTOCOL.md"},
  {"title": "DuckLake specification", "url": "https://ducklake.select/docs/stable/specification/introduction"}
 ]
}


def words(s):
    return len(s.replace("`", "").split())


prose = sum(words(s["body"]) for s in L["sections"])
tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
video = 4   # the video iceberg-deletes, about 4 minutes
est = prose / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + video
L["minutes"] = int(5 * round(est / 5))
# the stage: the lesson in six steps, at the top of the page (brief/gen/batch12_stage.py), added by another agent
from batch12_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    out = ROOT / "content/lessons/batch-12.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, "prose words", prose, "estimate", round(est, 1), "->", L["minutes"])
