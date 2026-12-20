"""Lesson batch-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch10.py

The running example: a week of 1,000,000 made-up payments from Sunday 2026-11-01 and 500 merchants, in DuckDB in the JVM
(duckdb_jdbc 2.0.0.1; labs/bigdata/src/demo/kotlin/sfz/batch/l10/demo). Each number and each output in the text comes
from a run on the test Mac (Apple M2 Max, JDK 21) or from a source that the text names. The runs are listed in
brief/retrofit/batch-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l10/demo"
KIMBALL = "https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/"

# ------------------------------------------------------------------ part 1
S0 = """Keep a copy of the data for analysis, apart from the database that takes payments. Shape it as a star: one long table of events, and small tables that describe them.

Finance asks: how much money did each kind of shop take on weekdays and at weekends? The payments database has three tables. `raw_payments` has one row for each payment, with seven columns. `raw_merchants` has one row for each shop, with a category code and a risk tier. `raw_mcc` gives each category code a name, such as Travel.

That design writes each fact in one place, which suits the payments program: it finds a few rows by key, thousands of times a second. That work is OLTP, online transaction processing. Finance asks the other kind, OLAP, online analytical processing: it reads millions of rows to answer a few questions a day. Run that on the payments database, and the big read competes with the card readers, and each analyst writes the weekend logic again.

A data warehouse is a separate copy, built for those questions. The Kimball Group calls the usual shape a star schema: "fact tables linked to associated dimension tables".

- The fact table `fact_payment` has one row for each payment: two keys, a few small details and the amount. One row is one payment: that is the grain.
- `dim_date` has one row for each day, with `is_weekend` and the quarter.
- `dim_merchant` has one row for each shop, with the category name copied in.

`StarDemo` builds the star in DuckDB, in the JVM, from 1,000,000 payments. On the test Mac, payment 3 had `date_key` 20261104, a Wednesday, and `merchant_key` 483, shop 482, a grocery shop. The report has eight rows, and the operational tables gave the same answer. Both took 4 to 8 ms in three runs, so the star does not win on speed here. Its gain: the weekend flag and the category are columns that you read, not logic that you write.

Next action: run `StarDemo`, and follow payment 3 to its day and its shop."""

def raw(s, x, y):
    s.card(x + 4, y + 10, 150, 46, "raw_payments", "lilac", sub="7 columns")
    s.line(x + 158, y + 33, x + 176, y + 33, "ln-b")
    s.card(x + 180, y + 10, 136, 46, "raw_merchants", "stone", sub="mcc code")
    s.line(x + 248, y + 60, x + 248, y + 90, "ln-b")
    s.card(x + 180, y + 94, 136, 46, "raw_mcc", "stone", sub="code to name")

def star(s, x, y):
    s.card(x + 4, y + 10, 150, 46, "dim_date", "sky", sub="is_weekend")
    s.card(x + 166, y + 10, 150, 46, "dim_merchant", "mint", sub="category name")
    s.line(x + 140, y + 94, x + 100, y + 60, "ln-b")
    s.line(x + 180, y + 94, x + 220, y + 60, "ln-b")
    s.card(x + 80, y + 98, 160, 46, "fact_payment", "acc", sub="keys + amount")

L0 = ("Two designs of the same data. The operational tables chain payments to merchants to category names, two joins "
      "deep. The star has the fact table with dim_date and dim_merchant next to it, each one join away, with the "
      "weekend flag and the category name as columns.")
FIG0 = figure(
    "Each answer is one join from a payment",
    "The tables of the operational database and of the star, for the question of finance.",
    compare(L0, 152, ("Operational tables", raw), ("Star schema", star)),
    compare(L0, 152, ("Operational tables", raw), ("Star schema", star), wide=False),
    "From the tables that `StarDemo` builds. The fact table keeps 1,000,000 rows; the dimensions have 7 and 500.")

# ------------------------------------------------------------------ part 2
S1 = """Keep the star as the record. Build one big table from it when a dashboard needs one. In a big table, a change of a shop rewrites each of its payments.

A star keeps each dimension flat: the category name sits on each shop row. Two other designs store the same descriptions. They differ in when the joins happen.

1. A snowflake schema splits the dimensions further: `dim_merchant` keeps the code, and `dim_category` names it. Each description is stored once, and each question pays one more join for each level.
2. One big table (OBT) copies each dimension column onto each fact row. The joins happen once, when the table is written.

`ObtDemo` writes the star and an 18-column big table as Parquet files, then fixes the category of shop 7. On the test Mac:

- On disk, the star took 10.8 MB and the big table 14.6 MB. Each copied column has at most 500 values, and Parquet compresses repeats well.
- The same question took 5 to 9 ms on the star, with two joins, and 4 to 5 ms on the big table. Each time is the best of 7, in three runs.
- The fix rewrote 1 row of `dim_merchant`, which has 500 rows. In the big table, it touched 1,958 rows of shop 7, in all 9 row groups.

The big table is stored in date order, and shop 7 takes payments each day. So the minimum and maximum of `merchant_id` in each row group cannot rule out one row group. In practice, the fix rewrites the whole file.

Payments are history: a captured payment stays what it was. Descriptions of shops change, and some were wrong from the start. The star changes them in one place. A big table built from the star is a copy that you throw away and build again.

Next action: run `ObtDemo`, and predict how many row groups the fix of shop 7 touches."""

def oneb(big):
    def draw(s, x, y):
        if big:
            for i in range(9):
                s.card(x + 4 + (i % 3) * 106, y + 4 + (i // 3) * 40, 100, 34, f"group {i + 1}", "butter")
            s.card(x + 4, y + 128, 312, 34, "1,958 rows rewritten", "acc")
        else:
            for i in range(9):
                s.card(x + 4 + (i % 3) * 106, y + 4 + (i // 3) * 40, 100, 34, f"group {i + 1}", "lilac")
            s.card(x + 4, y + 128, 312, 34, "1 row of dim_merchant rewritten", "mint")
    return draw

L1 = ("Two panels. In the star, the nine row groups of the fact table stay as they are, and one row of dim_merchant "
      "changes. In one big table, all nine row groups hold rows of shop 7 and are marked, and 1,958 rows change.")
FIG1 = figure(
    "Fixing one shop touches each row group",
    "What the fix of the category of shop 7 rewrites, in the star and in one big table.",
    compare(L1, 166, ("Star schema", oneb(False)), ("One big table", oneb(True))),
    compare(L1, 166, ("Star schema", oneb(False)), ("One big table", oneb(True)), wide=False),
    "From `ObtDemo` on the test Mac; the same counts in three runs.")

# ------------------------------------------------------------------ part 3
S2 = """Decide per column what the past must say when a shop changes. Overwrite for a correction. Add a new version for a change in the world.

A shop moves to the high-risk tier. Must last month's payments count under the old tier or the new one? Kimball calls such a table a slowly changing dimension, and numbers the answers.

Type 1 overwrites the row. Kimball says that this "destroys history". There is one row for each shop, so each report from then on puts old payments under the new tier. That is right for a misspelled name.

Type 2 adds a row. Kimball says that a new row gets "a new primary surrogate key", plus an effective date, an expiration date and a current row flag. `merchant_id` stays the same on each version. A fact row stores the `merchant_key` of the version that was valid on the day of the payment.

`ScdDemo` moves 50 shops to HIGH on 4 November: 34 from LOW and 16 from MEDIUM. Then it asks again for the HIGH tier on 1 to 3 November. On the test Mac:

- On 3 November, the report said 2,188,311,890 cents.
- Type 1, asked again: 4,309,588,510 cents, 97% more for days that were already over.
- Type 2, asked again: 2,188,311,890 cents, the same to the cent.

Shop 1 now has two versions: key 2, LOW, valid to 4 November, and key 501, HIGH, valid from 4 November.

Two details keep type 2 correct:

1. A payment of 3 November can arrive on 6 November. The fact load must find the version valid on the day of the payment, not the current one.
2. A batch job can run again after a failure. The same change applied two times must not make a third version.

Both mistakes fail with no error: each query runs, and the totals are wrong. The tests of the lab check both.

Next action: run `ScdDemo`, and predict the type 1 total for the HIGH tier."""

FIG2 = figure(
    "Type 1 changes a closed report by 97%",
    "Captured money of the HIGH tier on 1 to 3 November, in cents: as reported on 3 November, and asked again after the change.",
    bars([("Report of 3 Nov", 2188311890, "2,188,311,890", "stone"), ("Type 1, again", 4309588510, "4,309,588,510", "stone"),
          ("Type 2, again", 2188311890, "2,188,311,890", "mint")], 4309588510,
         "Bars: report of 3 November 2,188,311,890 cents; type 1 asked again 4,309,588,510; type 2 asked again 2,188,311,890.", 1),
    bars([("Report of 3 Nov", 2188311890, "2.19 bn", "stone"), ("Type 1, again", 4309588510, "4.31 bn", "stone"),
          ("Type 2, again", 2188311890, "2.19 bn", "mint")], 4309588510,
         "Bars: report 2.19 billion cents, type 1 4.31 billion, type 2 2.19 billion.", 1, wide=False),
    "From `ScdDemo` on the test Mac; the same totals in three runs. 50 shops moved to HIGH on 4 November.")

# ------------------------------------------------------------------ part 4
S3 = """A warehouse runs a star question with broadcast joins, and turns the dimension filters into a filter on the fact table. So it skips the chunks of payments that cannot match.

A star question has one shape: one huge table, a few small ones, filters on the small ones and sums over the huge one. The lesson on joins gave the plan. A broadcast hash join copies each small table to each machine, and the payments stay where they are. In the lesson on Parquet, the minimum and maximum of each row group let a reader skip it.

The two meet here. The question asks for weekends and high-risk shops. After the engine builds hash tables from the filtered dimensions, it knows each `date_key` and `merchant_key` that can match: two days and 50 shops. It gives them to the scan of the fact table as a filter, while the query runs. Then the minimum and maximum of each row group skip each group with no weekend date.

`StarJoinDemo` stores 4,000,000 payments in date order, in 33 row groups, and runs the question in DuckDB with that step on and off. On the test Mac:

- On: the scan got `date_key IN (20261101, 20261107)` and a list of 50 shop keys. It read 11 of 33 row groups and passed 47,775 rows to the join.
- Off: it read 33 of 33 and passed 1,599,756 rows, for the join to drop.
- The answer was 5,782,594,970 cents both ways.

The three runs printed the same lines. Spark has a step of the same kind for tables stored in folders by a column: dynamic partition pruning. In the lesson on the optimizer, its setting printed true.

What you control is the same in each warehouse. Keep dimensions small, so that a broadcast is cheap. Store the facts sorted by the column that most questions filter on, usually the date.

Next action: run `StarJoinDemo`, and predict how many row groups the scan reads with the filters on."""

def fig3(wide):
    return sequence(
        "Sequence: the dimension scans filter dates to the weekend and shops to HIGH. The join builds hash tables and "
        "sends the surviving keys to the fact scan as a filter. The fact scan reads 11 of 33 row groups and sends 47,775 "
        "rows to the join.",
        [(("Dimension scans", "Dimensions"), "sky"), (("Hash join", "Join"), "mint"), (("Fact scan", "Fact scan"), "lilac")],
        [("reply", 0, 1, ("2 weekend days, 50 HIGH shops", "2 days, 50 shops")),
         ("call*", 1, 2, ("filter: date_key IN (...), merchant_key IN (...)", "keys as a filter")),
         ("note", 2, ("read 11 of 33 row groups", "11 of 33 groups"), "lilac", ("min and max skip the rest", "min/max skip")),
         ("reply", 2, 1, ("47,775 rows, not 1,599,756", "47,775 rows"))], wide=wide)

FIG3 = figure(
    "The dimension filters skip 22 of 33 row groups",
    "The steps of the star question of `StarJoinDemo`, from the top to the bottom.",
    fig3(True), fig3(False),
    "From `StarJoinDemo` on the test Mac. With the join filters off, the scan read 33 of 33 row groups.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-10",
 "format": 2,
 "title": "Warehouses and dimensional models: OLAP and star schemas",
 "minutes": 0,
 "goal": "By the end, you can shape payments as a star, and choose between a star, a snowflake and one big table. You can keep the history of a shop with a type 2 change. You can also say how a warehouse joins a star with no move of the facts.",
 "before": [
  {"id": "batch-07", "idea": "A broadcast hash join copies the small side to each executor, so the big side does not move."},
  {"id": "batch-05", "idea": "Parquet keeps the minimum and maximum of each column in each row group, so a reader can skip a group."}
 ],
 "warmup": {
  "q": "On 4 November, shop 1 moves from LOW to HIGH risk. The warehouse overwrites the tier on the one row of shop 1. On 10 November, finance runs the report of 1 to 3 November again. Where does the money of shop 1 on those days show up?",
  "options": ["Under LOW, the tier of shop 1 on those days", "Under HIGH, the tier that the row says now",
              "Split between LOW and HIGH by date", "Nowhere, because the old payments lose their shop"],
  "answer": 1,
  "why": "Each payment points at the one row of shop 1, and that row now says HIGH. In `ScdDemo`, the HIGH tier of those days grew by 97% after an overwrite of 50 shops. LOW comes back only if the warehouse keeps the old version as a row of its own: a type 2 change."
 },
 "sections": [
  {"h": "A star: one fact table, small dimensions", "body": S0, "figure": FIG0,
   "refs": [{"title": "Kimball Group: star schemas and OLAP cubes", "url": KIMBALL + "star-schema-olap-cube/", "kind": "read"}],
   "try": {"title": "Follow one payment through the star", "minutes": 4,
    "steps": ["From the `labs` folder, run `StarDemo`. It builds the star in DuckDB and runs the report of finance.",
              "Before you read the output, write the day of the week of `date_key` 20261104.",
              "Find payment 3, and read its shop and its day from the two dimension rows."],
    "code": kt(f"{D}/StarDemo.kt", "sfz.batch.l10.demo.StarDemoKt"),
    "expect": "```text\ntable                rows  columns\nraw_payments    1,000,000        7\nraw_merchants         500        5\nraw_mcc                20        2\nfact_payment    1,000,000        7\ndim_date                7        6\ndim_merchant          500       10\none fact row:        payment_id=3 date_key=20261104 merchant_key=483 card_country=US currency=EUR status=CAPTURED amount_cents=178237\n  its dim_date row:  day=2026-11-04 day_name=Wednesday is_weekend=false quarter=4\n  its dim_merchant:  merchant_id=482 name='Merchant 482' category=Groceries risk_tier=LOW country=FR\ncaptured volume by category and day type (star schema, best of 5: 5 ms):\n  Electronics  weekend=false   71,027 payments      8,890,776,268 cents\n  Electronics  weekend=true    28,374 payments      3,545,804,996 cents\n  Gaming       weekend=false   71,645 payments      8,972,431,600 cents\n  Gaming       weekend=true    28,682 payments      3,594,665,913 cents\n  Groceries    weekend=false   71,556 payments      8,956,897,811 cents\n  Groceries    weekend=true    28,677 payments      3,591,992,323 cents\n  Travel       weekend=false   70,760 payments      8,852,680,322 cents\n  Travel       weekend=true    28,602 payments      3,570,255,596 cents\nthe operational tables give the same answer: true (best of 5: 5 ms)\n```\n\nThe `merchant_key` is one more than the `merchant_id`, because the warehouse numbers shop rows from 1 and the shop ids start at 0. The rows and the totals were the same in three runs. The times were 4 to 8 ms, and yours can be different."}},
  {"h": "Star, snowflake or one big table", "body": S1, "figure": FIG1,
   "refs": [{"title": "Kimball Group: dimensional modeling techniques", "url": KIMBALL, "kind": "read"}],
   "try": {"title": "Fix one shop in two designs", "minutes": 4,
    "steps": ["From the `labs` folder, run `ObtDemo`. It writes the star and one big table as Parquet, then fixes shop 7.",
              "Before you read the output, predict how many of the 9 row groups the fix touches.",
              "Compare the sizes on disk, and the times of the same question."],
    "code": kt(f"{D}/ObtDemo.kt", "sfz.batch.l10.demo.ObtDemoKt"),
    "expect": "```text\non disk: star 10.8 MB (fact 10.8 MB, dimensions 0.010 MB), one big table 14.6 MB\none big table: 18 columns; the fact table: 7\nsame question from Parquet, best of 7: star with 2 joins 5 ms, one big table 4 ms, same answer: true\nfix merchant 7's category: star rewrites 1 row of dim_merchant (500 rows);\n  one big table rewrites 1958 rows of merchant 7, spread over 9 of its 9 row groups\n```\n\nThe big table took about 35% more disk, and was a little faster on the question. The fix is where the designs differ: 1 row against 1,958 rows in each row group. Sizes and counts were the same in three runs; the times changed."}},
  {"h": "When a shop changes: type 1 or type 2", "body": S2, "figure": FIG2,
   "refs": [{"title": "Kimball Group: type 2, add new row", "url": KIMBALL + "type-2/", "kind": "read"},
            {"title": "Kimball Group: type 1, overwrite", "url": KIMBALL + "type-1/", "kind": "read"}],
   "try": {"title": "Ask a closed report again", "minutes": 4,
    "steps": ["From the `labs` folder, run `ScdDemo`. It moves 50 shops to HIGH on 4 November, then asks again.",
              "Before you read the output, predict the type 1 total for 1 to 3 November.",
              "Read the two versions of shop 1, and check that their dates meet with no gap."],
    "code": kt(f"{D}/ScdDemo.kt", "sfz.batch.l10.demo.ScdDemoKt"),
    "expect": "```text\nbefore the change: 34 LOW, 16 MEDIUM merchants are moving to HIGH\nmerchant 1 in the type 2 dimension:\n  merchant_key=2    risk_tier=LOW    valid 2026-11-01 to 2026-11-04, is_current=false\n  merchant_key=501  risk_tier=HIGH   valid 2026-11-04 to 9999-12-31, is_current=true\nHIGH-risk captured volume on 1 to 3 November:\n  what the report said on 3 November:     2,188,311,890 cents\n  type 1, asked again after the change:    4,309,588,510 cents (+97%)\n  type 2, asked again after the change:    2,188,311,890 cents\n```\n\nUnder type 1, the old payments of the 50 shops moved into HIGH with them. Under type 2, the old payments still point at the LOW versions, so the report is the same to the cent. The three runs printed the same lines."}},
  {"h": "How a warehouse joins a star", "body": S3, "figure": FIG3,
   "try": {"title": "Watch the dimensions skip row groups", "minutes": 4,
    "steps": ["From the `labs` folder, run `StarJoinDemo`. It runs one star question with the join filters on, then off.",
              "Before you read the output, predict how many of the 33 row groups the scan reads with the filters on.",
              "Find the `Dynamic Filters` lines, and compare the rows that each scan passed on."],
    "code": kt(f"{D}/StarJoinDemo.kt", "sfz.batch.l10.demo.StarJoinDemoKt"),
    "expect": "```text\ncaptured weekend volume of HIGH-risk merchants: 5,782,594,970 cents\nwith run-time join filters (the default), the fact table's scan:\n  Filters: status = 'CAPTURED'\n  Dynamic Filters:\n  optional: (date_key IN (20261101, 20261107)) AND optional: date_key IN PRF(date_key),\n  optional: (merchant_key IN (1, 11, 21, 31, ... 481, 491)) AND optional: merchant_key IN PRF(merchant_key)\n  Row Groups Scanned: 11 / 33\n  47,775 rows\nwith join_filter_pushdown switched off, the fact table's scan:\n  Filters: status = 'CAPTURED'\n  Row Groups Scanned: 33 / 33\n  1,599,756 rows\n```\n\nThe list of shop keys is shortened. The question filtered only the dimensions, and the fact scan got filters on both keys. The facts are in date order, so 22 row groups held no weekend date and were skipped. With the filters off, the scan passed 33 times as many rows. The three runs printed the same lines."}}
 ],
 "analogy": "Picture the receipts of the lesson on joins. A receipt in the star holds only a date stamp, a shop number and an amount. A list of shops by the till gives each number its name and its category. That list is the dimension, and the receipts are the fact table. One big table writes the shop name and the category on each receipt, so a fix means rewriting each receipt of that shop.\n\nA type 2 change works like the notebook rule: nobody rubs a line out. The shop list gets a new line with the date, and the old line gets an end date. For a star question, each accountant gets a photocopy of the shop list, as with a broadcast. The picture breaks at the skipping: a stack of receipts has no label with its first and last date.",
 "in_your_world": "You meet a star in each reporting database of a payments company: a `fact_` table of events and `dim_` tables around it. You meet type 2 when finance asks why a report of last quarter changed. You meet one big table behind a fast dashboard, built each night from the star.",
 "mistake": "The usual mistake is to load each payment with the current version of its shop. A late payment then gets the new tier, and the report of a closed day changes. Join on the day of the payment: `valid_from <= day AND day < valid_to`.",
 "worked": {
  "title": "Design a star for the nightly payout report",
  "steps": [
   {"say": "Each night the company pays each shop what its payments brought in, minus refunds and fees. Write the grain first, in one sentence: each other choice follows from it.", "lang": "text",
    "code": "grain: one row for each payout line\n       (one captured payment in one payout to one shop)"},
   {"say": "List what analysts filter and group by, and what they add up. An id that describes nothing, such as the payout number, stays on the fact row.", "lang": "text",
    "code": "dimensions: date (payout day), merchant (type 2: tier and category change),\n            card country, currency\nmeasures:   gross_cents, fee_cents, net_cents\nids on the fact row: payout_batch_id, payment_id"},
   {"say": "Write the fact table: keys into the dimensions, the ids and the measures. Nothing that describes goes here.", "lang": "sql",
    "code": "CREATE TABLE fact_payout_line (\n    date_key         INTEGER NOT NULL,   -- yyyymmdd of the payout day\n    merchant_key     INTEGER NOT NULL,   -- the shop version valid that day\n    card_country_key SMALLINT NOT NULL,\n    currency_key     SMALLINT NOT NULL,\n    payout_batch_id  BIGINT NOT NULL,\n    payment_id       BIGINT NOT NULL,\n    gross_cents      BIGINT NOT NULL,\n    fee_cents        BIGINT NOT NULL,\n    net_cents        BIGINT NOT NULL\n);"},
   {"say": "Load each line with the shop version valid on the payout day, so a late line gets the old tier.", "lang": "sql",
    "code": "JOIN dim_merchant m\n  ON m.merchant_id = l.merchant_id\n AND m.valid_from <= l.payout_day AND l.payout_day < m.valid_to"}
  ]
 },
 "lab": {
  "title": "Build a payments star and keep its history",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l10/PaymentsStar.kt", f"{lab}/main/kotlin/sfz/batch/l10/RawData.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 9 tests failed. Read `RawData.kt` and `createTables`.",
   "Write `loadMerchants`: join `raw_merchants` to `raw_mcc`, and number the keys 1 to 500 by `merchant_id`.",
   "Write `loadFacts`: use the shop version valid on the day of the payment, and skip payments already loaded.",
   "Write `capturedByCategoryAndDayType`: two joins, a filter and a group by.",
   "Write `applyScd2` and `volumeByTier`. A change sent two times must not add a third version. Run the tests again."
  ],
  "hints": [
   "Keys in order: `CAST(row_number() OVER (ORDER BY m.merchant_id) AS INTEGER)`.",
   "The version valid on a day: `m.valid_from <= CAST(p.created_at AS DATE) AND CAST(p.created_at AS DATE) < m.valid_to`.",
   "In `applyScd2`, skip a change whose new values equal the current version, then close the old row and insert the new one."
  ],
  "done_when": "All 9 tests in `StarSchemaTest` and `Scd2Test` pass."
 },
 "drill": {
  "title": "A type 2 change in two statements",
  "minutes": 4,
  "prompt": "Close the lab. Write the SQL that moves shop 42 to HIGH from 2026-11-04 as a type 2 change in `dim_merchant`. Then write the join that gives each raw payment the shop version valid on its day.",
  "answer": {"lang": "sql", "src": "-- 1. close the current version (in one transaction with step 2)\nUPDATE dim_merchant\nSET valid_to = DATE '2026-11-04', is_current = false\nWHERE merchant_id = 42 AND is_current;\n\n-- 2. add the new version with the next surrogate key\nINSERT INTO dim_merchant\nSELECT (SELECT max(merchant_key) FROM dim_merchant) + 1, merchant_id, merchant_name, mcc, category,\n       'HIGH', country, DATE '2026-11-04', DATE '9999-12-31', true\nFROM dim_merchant\nWHERE merchant_id = 42 AND valid_to = DATE '2026-11-04';\n\n-- 3. a fact row gets the version valid on its day, not the current one\nSELECT p.payment_id, m.merchant_key\nFROM raw_payments p\nJOIN dim_merchant m\n  ON m.merchant_id = p.merchant_id\n AND m.valid_from <= CAST(p.created_at AS DATE)\n AND CAST(p.created_at AS DATE) < m.valid_to;\n"}
 },
 "recap": [
  "A warehouse keeps a copy for OLAP, shaped as a star: one fact table at a declared grain and small flat dimensions.",
  "One big table saves joins but makes a fix of one shop rewrite each of its payments, so build it from the star.",
  "Type 1 overwrites and changes closed reports, and type 2 adds a version with a surrogate key, so the past stays.",
  "A warehouse broadcasts the dimensions and turns their filters into a filter that skips row groups of the facts."
 ],
 "quiz": [
  {"q": "What is the grain of `fact_payment` in this lesson?",
   "options": ["One row for each shop and day", "One row for each payment",
               "One row for each category and day type", "One row for each card"],
   "answer": 1,
   "why": "The fact table has 1,000,000 rows, one for each payment. The report of eight rows comes from it by a group by."},
  {"q": "In `ObtDemo`, the category of shop 7 was wrong. Why does the fix touch all 9 row groups of the big table?",
   "options": ["Parquet always rewrites the whole file", "The file is in date order, and shop 7 has payments on each day",
               "The big table has no `merchant_id` column", "DuckDB cannot read row group statistics"],
   "answer": 1,
   "why": "The rows of shop 7 are spread over each day, so each row group holds some. The minimum and maximum of `merchant_id` cannot rule out a row group."},
  {"q": "A payment of 3 November arrives on 6 November. Shop 1 moved to HIGH on 4 November. Which `merchant_key` must its fact row get?",
   "options": ["501, the current version", "2, the version valid on 3 November",
               "Both, one row for each version", "None, because a late payment is dropped"],
   "answer": 1,
   "why": "A fact row points at the version valid on the day of the event. The lab test sends one late payment and checks that it gets the old version."},
  {"q": "A star question filters `dim_date` to weekends. Why does the fact scan in `StarJoinDemo` read only 11 of 33 row groups?",
   "options": ["The join sends the weekend date keys to the scan as a filter, and row group statistics skip the rest",
               "DuckDB samples a third of the row groups", "The weekend has a third of the payments",
               "The fact table holds only weekend rows"],
   "answer": 0,
   "why": "After the join builds its hash tables from the filtered dimensions, it gives the surviving keys to the fact scan. The facts are in date order, so 22 row groups had no weekend date."},
  {"q": "Why does a star question use a broadcast hash join for the dimensions?",
   "options": ["A broadcast join sorts the facts", "The dimensions are small, so copying them to each machine is cheap, and the facts do not move",
               "A sort-merge join cannot join on integers", "Broadcast joins skip the filter on the fact table"],
   "answer": 1,
   "why": "A sort-merge join shuffles both sides by the key, so it moves each payment. A broadcast copies the small side, and each machine joins the payments that it already holds.",
   "from": "batch-07"}
 ],
 "terms": [
  {"term": "OLAP", "plain": "Online analytical processing: questions that read many rows to add them up. Its opposite, OLTP, touches a few rows by key, many times a second."},
  {"term": "Data warehouse", "plain": "A separate database for analytical questions, loaded with copies of the data that the business runs on."},
  {"term": "Fact table", "plain": "The table of events, one row for each event at a declared grain, with amounts and keys into the dimensions."},
  {"term": "Dimension table", "plain": "A table that describes who, what, where or when, with the columns that questions filter and group by."},
  {"term": "Grain", "plain": "What one row of a fact table stands for, such as one payment."},
  {"term": "Star schema", "plain": "A fact table with flat dimension tables around it, each one join away."},
  {"term": "Slowly changing dimension", "plain": "A dimension whose rows change now and then, with a rule for history: overwrite (type 1) or add a version (type 2)."},
  {"term": "Surrogate key", "plain": "A number that the warehouse gives each version of a dimension row. The business id stays the same on each version."}
 ],
 "explain_back": {
  "prompt": "Finance asks why the report of the HIGH tier for 1 to 3 November changed by 97% after 4 November. Explain what happened, and how you prevent it.",
  "answer": "The warehouse overwrote the tier of 50 shops on 4 November: a type 1 change. Each old payment points at the one row of its shop, so the payments of 1 to 3 November moved into HIGH. To keep the past, I make tier changes type 2: close the old version with an end date, add a new version with a new surrogate key, and load each payment with the version valid on its day. Then the report of those days stays the same to the cent."
 },
 "deeper": {
  "minutes": 10,
  "body": "Kimball defines more change types. Type 0 never changes a column. Types 6 and 7 add the current value next to the type 2 value, for a report of \"as it is\". Design Tip 152 of the Kimball Group lists them. This lesson ran only types 1 and 2.\n\nMore kinds of fact table exist. A periodic snapshot has one row for each shop and day, with a balance. A balance adds up across shops but not across days. A conformed dimension, such as one `dim_merchant` for payments, refunds and payouts, makes their reports line up.\n\nA type 2 dimension changes a row that already exists when it closes the old version. The lesson on row-level changes in table formats shows what that costs on a table made of files that nobody edits in place."
 },
 "sources": [
  {"title": "Kimball Group: dimensional modeling techniques (star schemas, type 1, type 2)", "url": KIMBALL},
  {"title": "Kimball Design Tip #152: slowly changing dimension types 0, 4, 5, 6 and 7", "url": "https://www.kimballgroup.com/2013/02/design-tip-152-slowly-changing-dimension-types-0-4-5-6-7/"}
 ]
}


def estimate(L, videos):
    words = sum(len(s["body"].split()) for s in L["sections"])
    tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
    m = words / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + videos
    return 5 * round(m / 5), words


L["minutes"], WORDS = estimate(L, 0)
# the stage: the lesson in four steps, at the top of the page (brief/gen/batch10_stage.py)
from batch10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, L["minutes"], "minutes,", WORDS, "words")
