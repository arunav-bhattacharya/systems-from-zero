"""Lesson batch-14, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch14.py

The running example: the outputs of the nightly jobs of the payments company. Training data for a fraud rule
(labs/sim, sfz.batch.l14, FraudData), and a store of shop scores that a live app reads (ServingStore). The demos use
fixed seeds, except the timings and the mixed reads of BulkLoadDemo, which come from three runs on the test Mac. The
DuckDB ASOF JOIN result comes from a scratch program on the test Mac (DuckDB 2.0.0, the JDBC jar of labs/bigdata). The
runs and sources are listed in brief/retrofit/batch-14.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = f"./gradlew :sim:demo -Pmain={main}"
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l14/demo/"
FEAST = "https://docs.feast.dev/getting-started/concepts/point-in-time-joins"
ROCKS = "https://github.com/facebook/rocksdb/wiki/Creating-and-Ingesting-SST-files"
DBT = "https://docs.getdbt.com/"
LH = "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"
POSIX = "https://pubs.opengroup.org/onlinepubs/9799919799/functions/rename.html"
ES = "https://www.elastic.co/docs/manage-data/data-store/aliases"

# ------------------------------------------------------------------ part 1
S0 = """Load the raw data first and transform it inside the warehouse with SQL. That is ELT, and dbt is the common tool for the transform.

A batch job ends with an output, and the output has a reader. Four readers are common: tables for analysts, reports and running totals, training data for machine learning, and data that a live app reads. The first two put data into shape. The last two send it back into the live system, and most mistakes happen there. This lesson follows all four.

The older plan is ETL: extract the data from each system, transform it on separate servers, then load the result into the warehouse. Warehouse computing was expensive, so only finished data went in. ETL breaks when a new question needs a field that the transform dropped. The raw data is gone, and an engineer must change the job and load again. The Lakehouse paper (CIDR 2021) cites a survey by Dimensional Research and Fivetran. In it, 86% of analysts use out-of-date data, and 62% wait for engineers many times a month.

ELT loads the raw data first, as it is, into the lake or the warehouse. The transform runs there later, in SQL. Storage is cheap and computing is rented, so each raw column stays, and a new transform can run any day.

In dbt, each transform is a model: one `SELECT` in one file. A model names the models that it reads with `ref('stg_payments')`. The dbt docs say that dbt uses these references to build the dependency graph and to run the models in the correct order. That is a DAG of models, as in Orchestrating batch work. A model becomes a table, a view, an incremental model or a materialized view. The warehouse does the work.

dbt also runs data tests: `unique`, `not_null`, `accepted_values` and `relationships`. The last one checks that each payment's shop exists. dbt works next to the ingestion tools; it does not load the raw tables.

The tables for analysts are the star schemas and the summary tables of earlier lessons. The rest of this lesson follows the outputs that a running system reads.

Next action: name one transform in your team that runs before the load, and one field that it drops."""


def etl(elt):
    def draw(s, x, y):
        names = (["sources", "raw tables in the warehouse", "dbt models: SQL inside"] if elt
                 else ["sources", "transform servers", "warehouse: finished tables"])
        hues = ["peach", "lilac", "acc"] if elt else ["peach", "mint", "lilac"]
        for i, (n, h) in enumerate(zip(names, hues)):
            s.card(x + 20, y + i * 46, 280, 30, n, h, "lbl")
            if i:
                s.line(x + 160, y + i * 46 - 14, x + 160, y + i * 46 - 2, "ln", True)
    return draw


L0 = ("Two versions of the path of data. ETL: sources, then transform servers, then the warehouse with finished tables. "
      "ELT: sources, then raw tables in the warehouse, then dbt models that run SQL inside the warehouse.")
FIG0 = figure(
    "ELT loads raw data, then transforms it inside",
    "The path of the data from top to bottom, in the two plans. Each card is one place.",
    compare(L0, 128, ("ETL", etl(False)), ("ELT", etl(True))),
    compare(L0, 128, ("ETL", etl(False)), ("ELT", etl(True)), wide=False),
    "The model, `ref` and test names are from the dbt docs. The accent is the step that moved.")

# ------------------------------------------------------------------ part 2 (the video "point-in-time" sits here)
S1 = """Join each label to the feature as it was at the moment of the label, never to the newest value. The newest value can count the result of the label itself.

A fraud model learns from labels: past payments, each marked fraud or not. The mark comes weeks later, when a chargeback arrives or does not. A chargeback is the bank taking the money back from the shop after the cardholder says "I did not make this payment". The model also learns from features: numbers about each card, such as "chargebacks on this card in the last 30 days". A nightly job writes one feature row per card.

The easy join takes each card's newest row, the one in the table today. Take a fraud on 10 October. Its chargeback arrives on 12 October, and from 13 October the nightly count is 1. The newest row says 1. Joined to the label of 10 October, it tells the model that fraud comes with a chargeback already on file. That is true only because this fraud caused it.

This is label leakage: facts from after the decision reach the training data. No test fails, and the scores on old data look excellent.

The box builds the training data two times, from a month of made-up payments on 5,000 cards. 150,000 labels, 2,378 of them fraud. The newest-row join gave all 150,000 labels a value written after the payment. The point-in-time join gave 0. Then it scores one rule: "flag the payment if the card had a chargeback in the last 30 days".

- On the newest-row data, the rule caught 98% of the fraud (recall), with a precision of 16%.
- On the point-in-time data, it caught 62%, with a precision of 31%.
- Live, with what it can see at the till, it caught 62%.

Recall is the part of the fraud that the rule flags. Precision is the part of the flagged payments that are fraud. Only the honest data predicted the live result.

Next action: run `PointInTimeDemo`, and write which training data makes the rule look better before you read it."""


def fig1(wide):
    return bars([("newest-row join", 98, "98%", "lilac"),
                 ("point-in-time join", 62, "62%", "mint"),
                 ("live, at the till", 62, "62%", "acc")], 100,
                "Bars of recall of the rule: 98% when trained on the newest-row join, 62% on the point-in-time join, "
                "62% live at the till.", 2, wide=wide)


FIG1 = figure(
    "The leaky data promised 98%; the till got 62%",
    "Recall of one rule: the part of the 2,378 fraud payments that it flags, in percent.",
    fig1(True), fig1(False),
    "From `PointInTimeDemo`: 150,000 made-up payments on 5,000 cards, with a fixed seed, so each computer prints the same.")

# ------------------------------------------------------------------ part 3
S2 = """Check two times on each feature row: the moment that it is about, and the moment that it was written. Take the newest row with both at or before the label.

A feature row has two times. `asOf` is the moment the value is about: midnight, for a nightly job. `computedAt` is the moment the row was written: 02:00 that night, or days later for a correction or a backfill. The lab test `PointInTimeTest` builds the history of card 1:

| Row | asOf | computedAt | Value |
|---|---|---|---|
| 1 Nov | 1 Nov 00:00 | 1 Nov 02:00 | 0 |
| 2 Nov | 2 Nov 00:00 | 2 Nov 02:00 | 1 |
| 2 Nov, corrected | 2 Nov 00:00 | 6 Nov 02:00 | 2 |
| 3 Nov | 3 Nov 00:00 | 3 Nov 02:00 | 1 |

A payment at 01:00 on 2 November gets 0. The 2 November row is about an earlier moment, but at 01:00 nobody had written it. With a TTL of 5 days, as in a second case of the test, a label on 5 November gets 1. A label on 6 November at 03:00 gets the correction, 2.

So the rule has three parts:

1. `asOf` at or before the label time.
2. `computedAt` at or before the label time.
3. `asOf` no older than a time-to-live (TTL), 2 days in the lab. Past it, the value is missing.

A join on `asOf` alone misses part 2. On the test Mac, a DuckDB 2.0.0 `ASOF JOIN` on `paid_at >= as_of` gave the payment at 01:00 the row written at 02:00, with the value 1.

Feature stores do this join. The Feast docs say that Feast scans backward from each label time up to the TTL. By default it checks only the event time, our `asOf`. The option `filter_by_created_timestamp=True` adds the second check. A feature store also keeps two copies: history for training, and the latest values in a key-value store for the live model.

Next action: open `PointInTimeTest`, and say which value a payment at 01:30 on 3 November gets."""


def history(wide):
    rows = [("1 Nov row: 0", "about 1 Nov 00:00, written 1 Nov 02:00", "mint"),
            ("2 Nov row: 1", "about 2 Nov 00:00, written 2 Nov 02:00", "acc"),
            ("2 Nov correction: 2", "about 2 Nov 00:00, written 6 Nov 02:00", "lilac"),
            ("3 Nov row: 1", "about 3 Nov 00:00, written 3 Nov 02:00", "lilac")]
    label = ("Rows of card 1 and one payment at 2 November 01:00. The 1 Nov row, written at 02:00 on 1 November, is the "
             "one picked. The 2 Nov row was written at 02:00 on 2 November, after the payment, so it is skipped. The "
             "correction and the 3 Nov row come later.")
    if wide:
        s = Svg(700, 230, label)
        for i, (t, sub, h) in enumerate(rows):
            s.card(20, 8 + i * 56, 380, 46, t, h, "lbl", sub=sub)
        s.card(470, 70, 210, 46, "payment 2 Nov 01:00", "peach", "lbl", sub="picks the 1 Nov row")
        s.line(466, 93, 406, 31, "ln", True)
        return s.svg()
    s = Svg(340, 344, label)
    s.card(10, 4, 320, 46, "payment 2 Nov 01:00", "peach", "lbl", sub="picks the 1 Nov row")
    for i, (t, sub, h) in enumerate(rows):
        s.card(10, 74 + i * 66, 320, 52, t, h, "lbl", sub=sub.replace(", written", "; written"))
    s.line(170, 52, 170, 70, "ln", True)
    return s.svg()


FIG2 = figure(
    "At 01:00 the 2 Nov row does not exist yet",
    "The feature rows of card 1 from `PointInTimeTest`, and the row that a payment at 01:00 on 2 November gets.",
    history(True), history(False),
    "The rows are the hand-built cases of the lab test. The accent marks the row that a join on `asOf` alone takes.")

# ------------------------------------------------------------------ part 4
S3 = """Build the whole store of a night as a file outside the live store, then switch to it in one step. Do not update the live store row by row.

Tonight's job gave each of 1,000,000 shops a risk score, and the app that approves payments needs the new scores by morning. The plain plan: each task sends `UPDATE merchant_risk SET score = ? WHERE merchant_id = ?`, one row at a time.

It breaks three ways.

1. Speed. Say one round trip takes 2 ms (assumed, not measured), with 20 connections. Then 50,000,000 card scores take 5,000 seconds of database time.
2. Mixed reads. While the job runs, part of the rows hold tonight's scores and part yesterday's.
3. Failure. A job that dies halfway leaves half the table updated.

The box updates 1,000,000 scores in a map in memory while a reader samples 1,000 of them every 20 ms. In three runs on the test Mac, the writes took 256 to 289 ms. The reader looked 9 to 11 times, and 7 to 9 of those reads mixed the two runs. One read saw 576 new and 424 old scores. Then the box wrote the same scores as a sorted file of 23.0 MB in 70 to 83 ms, which no reader saw. The switch took 594 to 895 microseconds, and each reader saw run 1 or run 2.

This is a bulk load. RocksDB has it as a feature. The RocksDB wiki says that `SstFileWriter` takes keys only in strictly increasing order. `IngestExternalFile` then copies or links the file into the database and gives it one global sequence number. It flushes the memtable first if the keys overlap, and it puts the file in the lowest level where it fits. The data skips the log, the memtable and the compactions of a million single writes.

Google built its web index the same way: the MapReduce paper describes five to ten MapReduce passes over more than 20 TB of pages.

Next action: run `BulkLoadDemo`, and say what the reader sees halfway through the update in place."""


def mix(inplace):
    def draw(s, x, y):
        if inplace:
            s.text(x + 160, y + 10, "one read during the writes", "cap mute")
            s.rect(x + 20, y + 22, 161, 30, "card mint", rx=4)
            s.rect(x + 181, y + 22, 119, 30, "card acc", rx=4)
            s.text(x + 100, y + 42, "576 new", "lbl")
            s.text(x + 240, y + 42, "424 old", "lbl")
            s.text(x + 160, y + 82, "a mix that no run made", "lbl")
        else:
            s.text(x + 160, y + 10, "a read before the switch", "cap mute")
            s.rect(x + 20, y + 22, 280, 30, "card lilac", rx=4)
            s.text(x + 160, y + 42, "1,000 old", "lbl")
            s.text(x + 160, y + 72, "a read after the switch", "cap mute")
            s.rect(x + 20, y + 84, 280, 30, "card mint", rx=4)
            s.text(x + 160, y + 104, "1,000 new", "lbl")
    return draw


L3 = ("Two versions of what a reader sees in 1,000 sampled shop scores. Update in place: one read saw 576 new and 424 "
      "old scores, a mix. Build and switch: a read before the switch sees 1,000 old, a read after sees 1,000 new.")
FIG3 = figure(
    "Writing in place lets a reader see two runs",
    "What a reader saw in its sample of 1,000 shop scores. Each bar is one read.",
    compare(L3, 124, ("Update in place", mix(True)), ("Build, then switch", mix(False))),
    compare(L3, 124, ("Update in place", mix(True)), ("Build, then switch", mix(False)), wide=False),
    "From `BulkLoadDemo`, run 1 of 3 on the test Mac. The counts depend on the timing of two threads.")

# ------------------------------------------------------------------ part 5
S4 = """Never change a published version. Write each night's store into a new folder, and move one pointer, `CURRENT`, to it in one rename. A rollback is one more move.

Each run writes a new version in a new place: `v1/`, `v2/`, `v3/`. Nobody reads a version before it is complete. The pointer names the live version. Here it is a file `CURRENT` that holds the version's name.

To publish, write `CURRENT.tmp`, then rename it over `CURRENT`. POSIX says that when the target exists, it "shall be removed and old renamed to new". A directory entry named new stays visible to other threads during the rename, and names the old file or the new one. In the lab, the code is:

```kotlin
val tmp = Files.createTempFile(root, "CURRENT", ".tmp")
Files.writeString(tmp, version)
Files.move(tmp, root.resolve("CURRENT"), StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING)
```

A reader reads `CURRENT` once, then opens that version for the whole request.

The box plays three nights. Night 1 publishes v1, and merchant 42 scores 17. The build of night 2 dies after 400 of 1,000 lines. Nothing moves `CURRENT`, so readers still get v1 and 17. Night 3 publishes v3 with a bug that sets each score to 0. The rollback publishes v1 again, and the score is 17.

Three things come with this design:

- A crashed build is a folder that no pointer names.
- A rollback is exact, because nobody changed the old version.
- A clean-up deletes only versions that nothing names and no reader holds.

You met this design before. An Iceberg commit moves the metadata pointer with a compare-and-swap. RocksDB keeps a `CURRENT` file that points to its latest manifest. In Elasticsearch, the aliases API removes an alias from one index and adds it to another in one atomic operation.

The limit: each version is a full copy, so ten changed scores still mean a build of all of them.

Next action: run `SwapDemo`, and list the folders that a clean-up job can delete now."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the build job, the file CURRENT and a reader. Night 1: the job writes v1 and moves "
        "CURRENT to v1; the reader gets v1, score 17. Night 2: the job dies at 400 lines of v2; CURRENT stays v1; the reader "
        "gets v1, 17. Night 3: the job moves CURRENT to v3, score 0. Rollback: the job moves CURRENT to v1; the reader gets 17.",
        [(("Build job", "job"), "mint"), (("CURRENT", "CURRENT"), "lilac"), (("Reader", "reader"), "sky")],
        [("call", 0, 1, ("night 1: v1 written, move to v1", "move to v1")),
         ("reply", 1, 2, ("v1: merchant 42 scores 17", "v1: 17")),
         ("note", 0, ("night 2: v2 dies at 400 lines", "v2 dies at 400"), "stone"),
         ("note", 1, ("still v1", "still v1"), "acc"),
         ("reply", 1, 2, ("v1: scores 17", "v1: 17")),
         ("call", 0, 1, ("night 3: move to v3 (bug)", "move to v3")),
         ("reply", 1, 2, ("v3: scores 0", "v3: 0")),
         ("call", 0, 1, ("rollback: move to v1", "move to v1")),
         ("reply", 1, 2, ("v1: scores 17", "v1: 17"))], wide=wide)


FIG4 = figure(
    "A failed build leaves CURRENT on v1",
    "Three nights and a rollback, from the top to the bottom. Each arrow from the job is one rename of `CURRENT`.",
    fig4(True), fig4(False),
    "From `SwapDemo` on the test Mac. The folders stay under `labs/sim/build/l14/store`.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-14",
 "format": 2,
 "title": "What batch output is for: ETL, ML features and serving data",
 "minutes": 0,
 "goal": "By the end, you can explain ELT and what dbt does, and build training data that never sees the future. You can also hand a night's results to a live app in one step and roll them back.",
 "before": [
  {"id": "batch-13", "idea": "A task that replaces its day in one step is safe to run twice."},
  {"id": "batch-11", "idea": "An Iceberg commit writes new files and then moves one pointer."}
 ],
 "warmup": {
  "q": "A team trains a fraud rule on October's payments. Each payment gets its card's newest value of \"chargebacks in the last 30 days\". On this data the rule catches 98% of fraud. What happens at the till?",
  "options": ["About 98%, with the same numbers and rule", "Clearly less, because the newest value counts chargebacks of the fraud itself",
              "More than 98%, because live data is fresher", "It depends only on the kind of model"],
  "answer": 1,
  "why": "The newest value was written after the month ended. For a fraud payment it already counts the chargeback that this payment caused. In `PointInTimeDemo`, the rule caught 98% on the leaky data and 62% on honest data, and 62% live."
 },
 "sections": [
  {"h": "ETL, ELT and what dbt does", "body": S0, "figure": FIG0,
   "refs": [{"title": "dbt docs: ref", "url": DBT + "reference/dbt-jinja-functions/ref", "kind": "docs"},
            {"title": "dbt docs: Materializations", "url": DBT + "docs/build/materializations", "kind": "docs"}]},
  {"h": "The newest row leaks the future", "body": S1, "figure": FIG1,
   "refs": [{"title": "Feast: point-in-time joins", "url": FEAST, "kind": "docs"}],
   "try": {"title": "Score a rule on two training sets", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box. It makes a month of payments in about one second.",
              "Before the output comes, write which training data makes the rule look better, and on which measure.",
              "Explain why the last two lines agree."],
    "code": kt(D + "PointInTimeDemo.kt", "sfz.batch.l14.demo.PointInTimeDemoKt"),
    "expect": "```text\nlabels: 150,000 payments, 2,378 of them fraud; feature rows: 155,000\nnewest-row join:    150,000 labels got a value computed after the payment\npoint-in-time join: 0\nthe rule \"the card has had a chargeback in the last 30 days\":\n  trained on the newest-row join       flags 15,000 payments: precision  16%, recall  98%\n  trained on the point-in-time join    flags  4,690 payments: precision  31%, recall  62%\n  in production (what it can see live) flags  4,690 payments: precision  31%, recall  62%\n```\n\nThe seed is fixed, so you get the same numbers. At the till, the rule reads what the point-in-time join gave it."}},
  {"h": "Two times on each feature row", "body": S2, "figure": FIG2,
   "refs": [{"title": "Feast: point-in-time joins", "url": FEAST, "kind": "docs"}],
   "try": {"title": "Check the join on hand-built rows", "minutes": 3,
    "steps": ["Open the test of the box, and find the history of card 1.",
              "Before you run it, write the value of each label in the first two tests.",
              "From the `labs` folder, run the command of the box against the solution."],
    "code": {**kt(f"{lab}/test/kotlin/sfz/batch/l14/PointInTimeTest.kt"),
             "run": "./gradlew -q :sim:solutionTest --tests 'sfz.batch.l14.PointInTimeTest'"},
    "expect": "No output: the 4 tests pass. On the test Mac, the report in `sim/build/test-results/solutionTest` says `tests=\"4\" failures=\"0\"`. The 01:00 label gets 0, the 15:00 label gets 1."}},
  {"h": "Build the store, then switch", "body": S3, "figure": FIG3,
   "refs": [{"title": "RocksDB wiki: Creating and ingesting SST files", "url": ROCKS, "kind": "docs"}],
   "try": {"title": "Update in place, or build and switch", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box.",
              "Before the output comes, say what the reader sees halfway through the update in place.",
              "Compare your counts with the counts of the box. They change from run to run."],
    "code": kt(D + "BulkLoadDemo.kt", "sfz.batch.l14.demo.BulkLoadDemoKt"),
    "expect": "```text\nin place: 1,000,000 writes in 259 ms; the reader looked 10 times while it ran, and 8 of those reads mixed both runs\n  for example, 576 of the 1,000 sampled merchants had new scores and 424 still had old ones\noffline: built a sorted file of 1,000,000 entries (23.0 MB) in 83 ms, which no reader saw;\n  then the switch took 594 microseconds: a reader sees run 1 or run 2, never both\n```\n\nRun 1 of 3 on the test Mac. The times and the mixed reads change with the computer and the run."}},
  {"h": "Publish with one rename of CURRENT", "body": S4, "figure": FIG4,
   "refs": [{"title": "POSIX: rename", "url": POSIX, "kind": "docs"},
            {"title": "Elasticsearch: Aliases", "url": ES, "kind": "docs"}],
   "try": {"title": "A good build, a crash, a bad build", "minutes": 3,
    "steps": ["From the `labs` folder, run the command of the box.",
              "After night 2, say what a reader gets for merchant 42 before you read on.",
              "List the folders under `sim/build/l14/store`, and find the ones that a clean-up can delete."],
    "code": kt(D + "SwapDemo.kt", "sfz.batch.l14.demo.SwapDemoKt"),
    "expect": "```text\nnight 1: build v1, publish\n  folders: v1 (1000 lines)\n  a reader: CURRENT=v1, merchant-0042 scores 17\nnight 2: the build failed: executor lost while writing v2\n  nothing was published\n  folders: v1 (1000 lines), v2 (400 lines)\n  a reader: CURRENT=v1, merchant-0042 scores 17\nnight 3: build v3 with a bug (every score 0), publish\n  folders: v1 (1000 lines), v2 (400 lines), v3 (1000 lines)\n  a reader: CURRENT=v3, merchant-0042 scores 0\nrollback: publish v1 again\n  folders: v1 (1000 lines), v2 (400 lines), v3 (1000 lines)\n  a reader: CURRENT=v1, merchant-0042 scores 17\n```\n\nA clean-up can delete v2 now, and v3 when no reader holds it."}}
 ],
 "analogy": "Picture the café whiteboard with a count of chargebacks for each card. Each night at midnight the manager takes a photo of it, and the photo goes into the album when it is printed at 02:00. To judge a decision at 01:00, look in the album as it was at 01:00: the newest photo that was there. Today's board is the leak. A reprint of Tuesday's photo that goes in on Friday was not in the album on Wednesday. The picture breaks at the switch of the store: that part is the deploy folder of the lesson on Iceberg, with its `current` link.",
 "in_your_world": "You meet this in training data from a feature table and in a dbt project. You also meet it when a nightly job feeds a cache, a search index or a key-value store. Look for a join to a table of current values in your training code. Look for a job that writes into a live table row by row.",
 "mistake": "The usual mistake is a plain join of the labels to the current feature table. That table exists, and the join is one line. The model trains, its scores on old payments look excellent, and it does worse live. The leak hides better when it comes from a correction or a backfill, which has an old `asOf` and a new `computedAt`. Keep the feature history with both times, and join point in time. Add a check that counts rows whose feature was written after their label.",
 "worked": {
  "title": "The point-in-time join of the lab",
  "steps": [
   {"say": "Sort each card's rows by `asOf`, then `computedAt`, so a label can binary-search its card's history.", "lang": "kotlin",
    "code": "val byCard = features.groupBy { it.cardId }\n    .mapValues { (_, rows) -> rows.sortedWith(compareBy({ it.asOf }, { it.computedAt })) }"},
   {"say": "Find the first row with `asOf` after the label. Each row before it is about the past.", "lang": "kotlin",
    "code": "var lo = 0\nvar hi = rows.size\nwhile (lo < hi) {\n    val mid = (lo + hi) / 2\n    if (rows[mid].asOf <= label.at) lo = mid + 1 else hi = mid\n}"},
   {"say": "Walk back to the newest row that was written by the label time, within the TTL.", "lang": "kotlin",
    "code": "val oldest = label.at.minus(ttl)\nvar i = lo - 1\nvar chosen: FeatureRow? = null\nwhile (i >= 0 && rows[i].asOf >= oldest) {\n    if (rows[i].computedAt <= label.at) { chosen = rows[i]; break }\n    i--\n}"}
  ]
 },
 "lab": {
  "title": "Training data without leaks, and a store to swap",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/batch/l14/FraudData.kt", f"{lab}/main/kotlin/sfz/batch/l14/ServingStore.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.batch.l14.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 8 failed on a `TODO`.",
   "Read `FraudData.kt`: the labels, the rows with `asOf` and `computedAt`, and the given `latestJoin` that leaks.",
   "Write `TrainingSet.pointInTimeJoin`. On a tie of `asOf`, take the later `computedAt`.",
   "Write `ServingStore.build`: refuse duplicate keys, then write the sorted entries to the next version folder.",
   "Write `publish`, `current` and `open`. Run until all 8 pass, also the test with three reader threads."
  ],
  "hints": [
   "Group the rows by card and sort with `compareBy({ it.asOf }, { it.computedAt })`, then binary-search and walk back.",
   "The next version: list `root`, keep the names that match `v\\d+`, and take one more than the highest, or `v1`.",
   "Keep the temporary file in `root`, then `Files.move` with `ATOMIC_MOVE`: an atomic move works only in one file system."
  ],
  "done_when": "All 8 tests in `PointInTimeTest` and `ServingStoreTest` pass."
 },
 "drill": {
  "title": "Pick the row by hand",
  "minutes": 4,
  "prompt": "Close the lab. Use the history of card 1 from part 3 and a TTL of 2 days. Give the value for a payment at 2 Nov 15:00, at 3 Nov 01:00 and at 6 Nov 03:00, and name the row of each.",
  "answer": {"lang": "text", "src": "2 Nov 15:00 -> 1  (the 2 Nov row; the correction is written on 6 Nov)\n3 Nov 01:00 -> 1  (the 2 Nov row; the 3 Nov row is written at 02:00)\n6 Nov 03:00 -> null  (the newest row, 3 Nov, is about 3 Nov 00:00: older than 2 days)\n"}
 },
 "recap": [
  "ELT loads raw data first and transforms it in the warehouse; dbt runs the SQL models in the order of their `ref` graph.",
  "A join to the newest feature row leaked: the rule caught 98% on that data and 62% live.",
  "A point-in-time join takes the newest row with `asOf` and `computedAt` at or before the label, within a TTL.",
  "A bulk load builds the store as a file that no reader sees, then switches; writes in place gave mixed reads.",
  "Publish by a rename of `CURRENT` to a new version folder; a crash moves nothing, and a rollback is one rename."
 ],
 "quiz": [
  {"q": "A feature row for 12 October is a correction written on 15 October. A training label is a payment on 13 October. Which join keeps the correction out?",
   "options": ["A join on `asOf` only", "A join to the newest row of the card",
               "A join with a longer TTL", "A join that also needs `computedAt` at or before the label"],
   "answer": 3,
   "why": "The correction is about 12 October, so a join on `asOf` alone takes it. It did not exist on 13 October. Feast adds this check with `filter_by_created_timestamp=True`."},
  {"q": "The nightly job writes 1,000,000 shop scores into the live table with one `UPDATE` per row. What does an app that reads 1,000 scores during the job see?",
   "options": ["Only old scores until the job commits", "A mix of old and new scores",
               "Only new scores, because updates are atomic", "An error until the job ends"],
   "answer": 1,
   "why": "Each update is visible on its own. In `BulkLoadDemo`, 7 to 9 of the reads during the writes mixed the two runs, for example 576 new and 424 old."},
  {"q": "The build of night 2 dies after 400 of 1,000 lines of `v2`. What do readers get the next morning?",
   "options": ["v1, because nothing moved `CURRENT`", "The 400 lines of v2",
               "An error, because v2 is broken", "A mix of v1 and v2"],
   "answer": 0,
   "why": "Only a publish moves `CURRENT`, and the failed build never publishes. `SwapDemo` printed `CURRENT=v1, merchant-0042 scores 17` after night 2."},
  {"q": "From Orchestrating batch work: why is a publish by rename safe to run twice?",
   "options": ["The rename is skipped the second time", "It leaves `CURRENT` naming the same version as one run does",
               "It deletes the old version first", "Airflow retries it only once"],
   "answer": 1,
   "why": "The second rename writes the same name to `CURRENT`. A task that replaces its output in one step is idempotent.",
   "from": "batch-13"},
  {"q": "What does `ref('stg_payments')` give dbt?",
   "options": ["A copy of the raw table", "A connection to the source database",
               "A dependency, so dbt runs `stg_payments` first", "A test that the table is not empty"],
   "answer": 2,
   "why": "The dbt docs say that dbt builds the dependency graph from these references. Then it runs the models in the correct order."}
 ],
 "terms": [
  {"term": "ELT", "plain": "Load the raw data first, then transform it inside the warehouse."},
  {"term": "dbt model", "plain": "One `SELECT` in a file, which dbt turns into a table, a view or an incremental table."},
  {"term": "Label leakage", "plain": "Facts from after a decision reach the data that a model learns from."},
  {"term": "Point-in-time join", "plain": "A join of each label to the newest feature row that existed at the label time."},
  {"term": "asOf and computedAt", "plain": "The moment a feature value is about, and the moment it was written."},
  {"term": "Bulk load", "plain": "Build a whole store as files outside the live store, then hand the files over at once."},
  {"term": "Pointer swap", "plain": "Publish a new immutable version by one atomic change of the name of the live one."}
 ],
 "explain_back": {
  "prompt": "A new fraud model scored very well on last quarter's payments and does worse live. The training code joins each payment to the card's current feature row. Explain what went wrong and how to fix it.",
  "answer": "The current row was written after the payments, so for a fraud payment it already counts the chargeback that the fraud caused. The model learned the result of the fraud, which it cannot see at the till. Keep the feature history with two times, `asOf` and `computedAt`. For each label, take the newest row whose two times are at or before the label time, within a TTL. Then the training data shows what the model could read at that moment, and its score predicts the live result. Add a check that counts rows whose feature was written after the label."
 },
 "deeper": {
  "minutes": 6,
  "body": "The RocksDB wiki gives the conditions for the level of an ingested file. The file must fit in the level, and it must not overlap keys in that level or above. It also must not overlap the output of a running compaction to that level or above.\n\nIn Feast, the TTL is relative to each label time, not to the time of the query. Without `filter_by_created_timestamp`, the created time only breaks a tie between rows with the same event time: the newest written row wins.\n\nThe Elasticsearch docs say that during an alias swap the alias never points to both indices at the same time. That is the same promise as the rename of `CURRENT`."
 },
 "sources": [
  {"title": "Feast: point-in-time joins", "url": FEAST},
  {"title": "RocksDB wiki: Creating and ingesting SST files", "url": ROCKS},
  {"title": "dbt docs: ref, materializations and data tests", "url": DBT + "reference/dbt-jinja-functions/ref"},
  {"title": "Armbrust et al.: Lakehouse (CIDR 2021)", "url": LH},
  {"title": "POSIX.1-2024: rename", "url": POSIX}
 ]
}


def words(s):
    return len(s.replace("`", "").split())


prose = sum(words(s["body"]) for s in L["sections"])
tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
video = 3   # the video point-in-time, about 3 minutes
est = prose / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + video
L["minutes"] = int(5 * round(est / 5))
# the stage: the lesson in five steps, at the top of the page (brief/gen/batch14_stage.py), added by another agent
from batch14_stage import STAGE
L["stage"] = STAGE
if __name__ == "__main__":
    out = ROOT / "content/lessons/batch-14.json"
    out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
    print(out, "prose words", prose, [words(s["body"]) for s in L["sections"]], "estimate", round(est, 1), "->", L["minutes"])
