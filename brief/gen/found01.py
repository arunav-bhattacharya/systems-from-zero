"""Lesson found-01, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/found01.py

The running example: the program behind the card reader of a cafe. It appends each payment to `payments.log` (the
system of record) and keeps an index, a cache and daily totals (derived data). The data of the demos and the lab
(labs/sim/src/*/kotlin/sfz/found/l01). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/found-01.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main} --console=plain -q"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/found/l01/demo/"
LAKEHOUSE = "https://www.cidrdb.org/cidr2021/papers/cidr2021_paper17.pdf"
ICEBERG = "https://iceberg.apache.org/spec/"

# ------------------------------------------------------------------ part 1
S0 = """Write each payment as one line at the end of a file, and you have the smallest payment system that works. Add an index when a lookup gets slow.

The example of this lesson is the program behind the card reader of a café. Each time a card payment goes through, the program appends one line to `payments.log`:

```text
pay-0000001 m-cafe 2026-03-02 CAPTURED 47800
```

Each line is a record: one fact that the program keeps. The payment id is the key, the value that you look the record up by. Amounts are in cents, so 47800 is 478.00 and each sum is exact. The file is on disk, so it keeps the payments after a crash or a restart. A store that keeps its data through a crash is durable.

How do you find one payment? With only the file, you read from the top until the id comes. On the test Mac, the demo wrote 1,000,000 payments (45.6 MB) and found the last one in 44 to 50 ms. Support staff and shop owners can ask 200 such questions each second. At 46 ms each, that is 9.2 seconds of reading for each second.

An index fixes it. Read the file one time, and keep a map from each id to the byte where its line starts. A lookup is then one map access and one short read: 1.2 to 1.4 µs on the test Mac, about 32,000 to 40,000 times faster. The price is memory for the map, and one full read of the file after each restart: 99 to 107 ms for 1,000,000 ids.

Three more tools grow around the file in the same way:

- A cache keeps an answer that is slow to compute, such as the takings of a shop today. A new payment for that shop clears it.
- A queue holds a job for later, such as "send the receipt", so the customer does not wait for a slow email service.
- A batch job works through a large pile of records in one run, such as the payouts of each shop at night.

A data system is these tools, joined by your code.

Next action: run the box, and guess the speed-up before you read it."""

ROWS0 = [("Scan, 5,000,000", 215, "215 ms", "lilac"), ("Scan, 1,000,000", 46, "46 ms", "lilac"),
         ("Index, 5,000,000", 0.0023, "2.3 µs", "butter"), ("Index, 1,000,000", 0.0013, "1.3 µs", "butter")]
L0 = ("Bar chart of the time to find the last payment of payments.log. A scan from the top takes 215 ms for 5,000,000 "
      "payments and 46 ms for 1,000,000. A lookup through the index takes 2.3 µs and 1.3 µs, too short to see as a bar.")
FIG0 = figure(
    "A scan grows with the file, and a lookup through the index stays near 2 µs",
    "The time to find the last payment, the median of three runs. The two index bars are too short to see.",
    bars(ROWS0, 215, L0, 0), bars(ROWS0, 215, L0, 0, wide=False),
    "OneFileDemo on the test Mac (Apple M2 Max). Ranges of three runs: scan 44 to 50 ms and 206 to 277 ms, lookup 1.2 to "
    "1.4 µs and 1.5 to 3.0 µs. Other programs ran at the same time, so the times change from run to run.")

EXPECT0 = """On the test Mac, one run gave this:

```text
file: 1,000,000 payments, 45.6 MB
pay-0000001 m-cafe 2026-03-02 CAPTURED 47800
scan:   found pay-1000000 after reading every line: 44 ms
index:  built for 1,000,000 ids in 99 ms
lookup: pay-1000000 m-cafe 2026-03-02 CAPTURED 28700 in 1.4 µs each (average of 10,000)
speed-up: about 31,849x
```

With `-Pargs=5000000`, one run gave this:

```text
file: 5,000,000 payments, 227.9 MB
pay-0000001 m-cafe 2026-03-02 CAPTURED 47800
scan:   found pay-5000000 after reading every line: 215 ms
index:  built for 5,000,000 ids in 1345 ms
lookup: pay-5000000 m-books 2026-03-02 CAPTURED 8000 in 2.3 µs each (average of 10,000)
speed-up: about 94,658x
```

Five times the payments gave about five times the scan (206 to 277 ms in three runs). The lookup stayed between 1.5 and 3.0 µs. Your numbers can be different, and they change with the load of the computer."""

# ------------------------------------------------------------------ part 2 (the video "derived-data" sits here)
S1 = """Ask of each store: if I delete it, can I get it back? If yes, it is derived data. If no, it is the system of record.

Apply the test to the café program. The index: yes, read `payments.log` and build it again. The cache: yes, it loads each answer again at the next question. The payouts of last night: yes, run the batch job again. The file: no. Without `payments.log`, nothing in the system knows that `pay-0000001` occurred.

A system of record, also called the source of truth, holds the official version of each fact. A new fact goes there first, and one time. Derived data is each thing that the program computes from it: an index, a cache, a daily total, a report. It copies the record on purpose, in the shape of one question. A stored answer such as "the takings of each shop on each day" is a materialized view.

Now the bug. Each card payment gives two records: `AUTHORIZED` when the bank reserves the money, and `CAPTURED` when the money moves. A refund adds `REFUNDED`. After each record, the program updates each view, and it tells the cache to forget the balance of that shop.

The box replays this with seven records. The refund of 40.00 reached the log, and the message to the cache was lost. On the test Mac, the cache still gave 4900 cents, and the log gave 900. Nothing reported an error.

The fix needs no idea of what went wrong. Clear each view, and replay the log from the first record, in order. After the rebuild, the cache gave 900. Two habits make this safe:

1. Write the record first and the views second. A crash between the two leaves a view behind the log, and a replay fixes it.
2. Keep the record complete and in its order. A replay is only as good as the record.

A copy that disagrees with the record is wrong. Rebuild it from the record, and do not type the right number over it.

Next action: run the box, and find the view that disagrees with the log."""


def fig1(wide):
    return sequence(
        "Sequence with four parties: the payment code appends the refund of pay-1 to payments.log, then applies it to the "
        "index and the daily totals. The message that tells the cache to forget m-cafe is lost. The next question for the "
        "balance of m-cafe gets the stale answer 49.00 from the cache.",
        [(("Payment code", "Code"), "sky"), (("payments.log", "Log"), "lilac"), (("Index, totals", "Views"), "butter"),
         ("Cache", "butter")],
        [("call", 0, 1, ("append REFUNDED 4000", "append")), ("call", 0, 2, ("apply the refund", "apply")),
         ("note", 3, "message lost", "stone", ("still holds 4900", "holds 4900")),
         ("call", 0, 3, ("balance of m-cafe?", "balance?")), ("reply*", 3, 0, ("49.00, stale", "49.00"))], wide=wide)


FIG1 = figure(
    "The refund reaches the log, its message to the cache is lost, and the cache keeps 49.00",
    "The messages of the refund of `pay-1`, from the top to the bottom.",
    fig1(True), fig1(False),
    "RebuildDemo on the test Mac, the same output in two runs: after the refund, the cache gave 4900 cents and the log gave "
    "900. After the rebuild from the log, the cache gave 900.")

EXPECT1 = """The same output in two runs on the test Mac:

```text
-- live views after 6 events
   index:  pay-1=CAPTURED pay-2=CAPTURED pay-3=CAPTURED
   daily:  m-cafe 03-02=4900 m-cafe 03-03=0 m-books 03-02=1250
   cache:  m-cafe balance=4900   (log says 4900)
-- after a refund the cache never heard about
   index:  pay-1=REFUNDED pay-2=CAPTURED pay-3=CAPTURED
   daily:  m-cafe 03-02=4900 m-cafe 03-03=-4000 m-books 03-02=1250
   cache:  m-cafe balance=4900   (log says 900)
-- all views dropped and rebuilt from 7 log records
   index:  pay-1=REFUNDED pay-2=CAPTURED pay-3=CAPTURED
   daily:  m-cafe 03-02=4900 m-cafe 03-03=-4000 m-books 03-02=1250
   cache:  m-cafe balance=900   (log says 900)
```

After the lost message, the index and the totals agree with the log, and the cache is stale: 4900 against 900. The rebuild replays the 7 records, and each view agrees with the log again. The demo has no random part, so your output is the same."""

# ------------------------------------------------------------------ part 3
S2 = """Sort each question by its shape. A question that reads one record by its key is operational work. A question that reads the full history is analytical work.

The card reader asks: did `pay-0412233` go through? It asks thousands of times each second, and a customer waits for the answer. Each answer touches one record, through an index. An analyst asks: what share of payments was refunded, for each kind of shop and each week of two years? She asks a few times a day, each time a little differently, and she can wait a minute. The answer touches each payment of two years, but only three fields of each.

Operational work is also called OLTP, online transaction processing. Analytical work is OLAP, online analytical processing.

| | Operational (OLTP) | Analytical (OLAP) |
|---|---|---|
| Who asks | the code of the app | analysts and reports |
| Records for each question | one or a few, by key | millions, one after the other |
| Answer time | milliseconds | seconds to minutes |
| The questions | fixed, in the code | new ones each day |
| Writes | one record at a time | big loads, or a stream of events |

Why not run the analyst's question on the payments database? The question reads each record, which is a scan. During the scan, it takes disk, memory and processor time from the card readers, so payments get slower.

The layout matters too. In a row layout, each payment keeps its fields together, so one lookup is one short read. A scan in a row layout reads each field of each payment. A column layout keeps each field in its own array, so a scan reads only the fields that it needs.

The box measures both in memory, with 2,000,000 payments of 17 fields. On the test Mac, one lookup took 53 to 151 ns. The analyst's question took 5.2 to 7.2 ms in the row layout and 3.1 to 3.5 ms in the column layout, in three runs. The question needs 9 bytes of each payment. Each row object has 97 bytes of fields, counted from the code.

So the analytical question goes to its own copy, in a column layout.

Next action: run the box, and compare the two times of the analyst's question."""


def layout(columns):
    def draw(s, x, y):
        if columns:
            s.card(x + 10, y + 6, 202, 118, "3 columns", "acc", sub="category, week, refunded")
            s.card(x + 222, y + 6, 88, 118, "14 more", "stone", sub="not read")
            s.text(x + 160, y + 150, "reads 9 bytes a payment", "cap mute")
        else:
            for i in range(3):
                s.card(x + 10, y + 6 + i * 40, 300, 32, f"payment {i + 1}: 17 fields", "lilac")
            s.text(x + 160, y + 150, "reads 97 bytes a payment", "cap mute")
    return draw


L2 = ("Two versions of the same payments. In the row layout, each payment keeps its 17 fields together, and the scan "
      "reads each field. In the column layout, the scan reads only the three columns category, week and refunded, and "
      "skips the other 14.")
V2 = [("Row layout", layout(False)), ("Column layout", layout(True))]
FIG2 = figure(
    "A row layout reads all 17 fields of each payment, and a column layout reads 3",
    "The data that the analyst's question reads in each layout. A card is a group of fields.",
    compare(L2, 160, *V2), compare(L2, 160, *V2, wide=False),
    "TwoKindsDemo on the test Mac, three runs: 5.2 to 7.2 ms in the row layout, 3.1 to 3.5 ms in the column layout. "
    "The field counts and the bytes come from the code of the demo.")

EXPECT2 = """On the test Mac, the third of three runs gave this:

```text
operational: payment 1234567 -> merchant 2382, 204.00, refunded=false
             1 row touched, about 53 ns per lookup (average of 100,000)
analytical:  refund rate per category per week, 8 categories x 104 weeks
             2,000,000 rows touched
             row layout    5.8 ms
             column layout 3.5 ms
             e.g. category 2, week 52: 4.7% of 2,405 payments refunded
```

Over three runs, the lookup took 53 to 151 ns, the row layout 5.2 to 7.2 ms and the column layout 3.1 to 3.5 ms. The column version reads three arrays and skips 14 fields. The data is random with a fixed seed, so the payment and the refund rate are the same for you, and the times are not."""

# ------------------------------------------------------------------ part 4
S3 = """Put the analytical copy in a warehouse, a lake or a lakehouse. Each one holds derived data. A payment is still decided in the operational database.

A data warehouse is a separate database for analytical questions. A company runs several operational databases: payments, new shops, fraud cases, support. A process called ETL extracts the data of each one, transforms it into the shape of the warehouse, and loads it. So a warehouse is one big materialized view of many systems of record. The Lakehouse paper (Armbrust, Ghodsi, Xin and Zaharia, CIDR 2021) calls this the first generation.

A data lake keeps files in any format on cheap storage, often Parquet, a file format that stores data by column. Nothing checks the fields of a file when a program writes it, and the reader decides what they mean. The paper says that lakes started with Hadoop and its file system, HDFS. From 2015, cloud object stores such as S3 replaced HDFS. Many companies then ran two tiers: a lake, and a warehouse loaded from it. The paper names the cost: the data in the warehouse is stale.

A folder of files is not a table. The paper says that on S3 or HDFS, even an update of a table that spans many files is not atomic. So a reader can see half of an update.

A lakehouse keeps the files on the lake and adds a metadata layer, such as Apache Iceberg or Delta Lake. The Iceberg spec gives the rule.

A writer writes its new data files first. Then it makes a new metadata file. In one atomic swap, the table pointer moves from the old metadata file to the new one. A reader uses the snapshot that was current when it loaded the metadata. So it sees the old version or the new one, never a mix.

The paper lists what comes back: transactions, versions, and time travel to an earlier version.

Not measured: this part has no run on the test Mac. Sources: the Lakehouse paper (sections 1 and 3.2) and the Iceberg table spec ("Optimistic Concurrency"), read for this lesson.

Next action: do the box, and sort the seven stores of a payments company."""


def table(house):
    def draw(s, x, y):
        s.card(x + 80, y + 4, 160, 34, "Writer", "sky")
        if house:
            s.card(x + 60, y + 62, 200, 34, "metadata: v1 to v2", "acc")
            s.line(x + 160, y + 40, x + 160, y + 58, "ln", True)
            s.line(x + 120, y + 98, x + 85, y + 120, "ln-b")
            s.line(x + 200, y + 98, x + 235, y + 120, "ln-b")
        else:
            s.card(x + 60, y + 62, 200, 34, "folder, no list", "stone")
            s.line(x + 160, y + 40, x + 160, y + 58, "ln", True)
            s.line(x + 120, y + 98, x + 85, y + 120, "ln-b")
            s.line(x + 200, y + 98, x + 235, y + 120, "ln-b")
        s.card(x + 10, y + 122, 140, 34, "file 1: new", "lilac")
        s.card(x + 170, y + 122, 140, 34, "file 2: new" if house else "file 2: old", "lilac")
        s.text(x + 160, y + 178, "reader sees v1 or v2" if house else "reader can see half", "cap mute")
    return draw


L3 = ("Two versions of one table update. In a data lake, a writer adds files to a folder with no list, so a reader can "
      "see one new file and one old file. In a lakehouse, the writer writes the two new files first, then swaps the metadata "
      "from version 1 to version 2 in one step, so a reader sees one version.")
V3 = [("Data lake", table(False)), ("Lakehouse", table(True))]
FIG3 = figure(
    "A lakehouse swaps one metadata pointer, so a reader sees the old table or the new one",
    "One update of a table that spans two files, in two versions. A card is a program or a file.",
    compare(L3, 186, *V3), compare(L3, 186, *V3, wide=False),
    "Not measured. From the Iceberg table spec (\"Optimistic Concurrency\") and the Lakehouse paper, section 3.2.")

STORES = """1. The payments table in PostgreSQL that the card reader program writes to.
2. The balance of each shop, kept in Redis for the balance screen.
3. A search index that support staff use to find a payment by the last four digits of a card.
4. A copy of each payment, loaded each night into an Iceberg table for analysts.
5. A Kafka topic payment-events. The payment program writes each event there first,
   and a consumer builds the main database from it.
6. A fraud model, trained on the disputed payments of last year.
7. CSV files of old payments that the finance team keeps in S3.
"""

EXPECT3 = """1. System of record, operational.
2. Derived, operational. The balances come from the payments, and they serve quick reads.
3. Derived, operational. Delete it, and build it again from the payments table.
4. Derived, analytical.

The last three stores need more thought:

5. System of record, because each event goes there first and the database comes from it. In a company that writes the database first and copies its changes into the topic, the same topic is derived. The flow of the data gives the role, not the product.
6. Derived, from the disputed payments, also though the app uses it for each new payment.
7. Derived, analytical. It is a small data lake: nobody can say which files are current.

If you marked the Redis balances as the system of record because the screen reads only them, read part 2 again. You can delete them and rebuild them from the payments."""

# ------------------------------------------------------------------ the record
L = {
 "id": "found-01",
 "format": 2,
 "title": "What a data system is: records, derived data and two kinds of work",
 "minutes": 55,
 "goal": "By the end, you can name the one store that holds the record of a fact, and rebuild each copy from it. You can also tell a quick lookup by key from a question that reads the full history, and say where each one runs.",
 "warmup": {
  "q": "A payments program keeps each payment as one line of a file. It also keeps an index in memory: each payment id, and the byte where its line starts. One night the index is lost. What did the program lose?",
  "options": ["The payments since the index was last saved to disk",
              "Nothing that it cannot compute again from the file",
              "The payment ids, because only the index held them",
              "The payments that went into the index at that moment"],
  "answer": 1,
  "why": "Each entry of the index comes from a line of the file, so the program reads the file again and builds the index again. On the test Mac, the demo of part 1 built the index for 1,000,000 payments in 99 to 107 ms. The index is derived data, and the file is the system of record."
 },
 "sections": [
  {"h": "One file of payments grows an index, a cache, a queue and a batch job", "body": S0, "figure": FIG0,
   "try": {"title": "Scan a file, then use an index", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the output, guess the speed-up: 10 times, 1,000 times or more?",
              "Run the command again with `-Pargs=5000000` at the end, for 5,000,000 payments.",
              "Compare the two runs. Find the time that grows with the file."],
    "code": kt(D + "OneFileDemo.kt", "sfz.found.l01.demo.OneFileDemoKt"),
    "expect": EXPECT0}},
  {"h": "Which data is the truth: systems of record and derived data", "body": S1, "figure": FIG1,
   "try": {"title": "Make a cache go stale, then rebuild it", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the second block, guess which view goes wrong after the refund, and by how much.",
              "Read the last block. Find the value that changed after the rebuild."],
    "code": kt(D + "RebuildDemo.kt", "sfz.found.l01.demo.RebuildDemoKt"),
    "expect": EXPECT1}},
  {"h": "Two kinds of work: quick lookups and questions about the whole history", "body": S2, "figure": FIG2,
   "try": {"title": "One row against two million", "minutes": 4,
    "steps": ["From the `labs` folder, run the demo with the command of the box.",
              "Before you read the output, guess the ratio between one lookup and the analyst's question.",
              "Compare the two times of the analyst's question. Find what the column version does not read."],
    "code": kt(D + "TwoKindsDemo.kt", "sfz.found.l01.demo.TwoKindsDemoKt"),
    "expect": EXPECT2}},
  {"h": "Where the analytical copy lives: warehouses, lakes and lakehouses", "body": S3, "figure": FIG3,
   "refs": [{"title": "Armbrust, Ghodsi, Xin and Zaharia: Lakehouse (CIDR 2021)", "url": LAKEHOUSE, "kind": "read"},
            {"title": "Apache Iceberg: table spec", "url": ICEBERG, "kind": "docs"}],
   "try": {"title": "Sort the stores of a payments company", "minutes": 4,
    "steps": ["Read the seven stores in the box.",
              "For each store, write system of record or derived, and operational or analytical.",
              "For each derived store, write the store that you rebuild it from."],
    "code": {"lang": "text", "title": "seven stores", "src": STORES},
    "expect": EXPECT3}}
 ],
 "analogy": "A café keeps a notebook by the till. Each sale goes on the next empty line, and nobody rubs a line out. An index at the back lists each card and its lines, and a sticky note by the till holds the balance of the day. If coffee spills on the note, the owner adds up the notebook and writes a new note. She never changes the notebook to agree with the note.\n\nThe picture breaks at speed. The program changes its copies after each payment, and no person looks, so a lost update message is the real danger.",
 "in_your_world": "You meet this split in each service with a cache. A balance in Redis in front of PostgreSQL is derived data, and the rows in PostgreSQL are the record. A search index, a report table and a dashboard from a warehouse are derived too. When a ticket says \"the app shows the wrong balance\", find the system of record first. Then compare the copy with it, and rebuild the copy.",
 "mistake": "The usual mistake is to fix a wrong copy by hand: an UPDATE on a cached balance, or a SET in Redis. The screen then shows the right number, but the cause stays, and the next lost message breaks the copy again. A person who trusts the screen can also change the record to agree with it, and a refund disappears. Find why the copy fell behind, then rebuild it from the record.",
 "worked": {
  "title": "Rebuild the daily totals from the log, by hand",
  "steps": [
   {"say": "Start from the log of the box in part 2: seven records, in order. Each line gives the offset, the payment, the shop, the day, the kind and the cents.", "lang": "text",
    "code": "0  pay-1  m-cafe   2026-03-02  AUTHORIZED  4000\n1  pay-2  m-books  2026-03-02  AUTHORIZED  1250\n2  pay-1  m-cafe   2026-03-02  CAPTURED    4000\n3  pay-2  m-books  2026-03-02  CAPTURED    1250\n4  pay-3  m-cafe   2026-03-02  AUTHORIZED   900\n5  pay-3  m-cafe   2026-03-02  CAPTURED     900\n6  pay-1  m-cafe   2026-03-03  REFUNDED    4000"},
   {"say": "Name the question of the view, because it gives the key. Daily totals answer \"how much did shop m take on day d?\", so the key is the pair (shop, day).", "lang": "text",
    "code": "key: (merchant, day)    value: net cents"},
   {"say": "Write what each kind of record does. An authorization moves no money. A capture adds on its own day. A refund subtracts on the day of the refund.", "lang": "text",
    "code": "AUTHORIZED  ->  nothing\nCAPTURED    ->  + cents on its day\nREFUNDED    ->  - cents on the refund day"},
   {"say": "Empty the view, then apply the records from offset 0 to the end. The result is the daily line of the demo output. Without the empty step, a second rebuild counts each payment two times.", "lang": "text",
    "code": "(m-cafe,  2026-03-02) = 4000 + 900 = 4900\n(m-books, 2026-03-02) = 1250\n(m-cafe,  2026-03-03) = -4000"}
  ]
 },
 "lab": {
  "title": "Rebuild each view from the log",
  "minutes": 15,
  "needs": [],
  "files": [f"{lab}/main/kotlin/sfz/found/l01/Views.kt", f"{lab}/main/kotlin/sfz/found/l01/Log.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.found.l01.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 10 tests failed with `NotImplementedError`.",
   "Read `Log.kt`. It is finished: `PaymentLog` appends and replays lines, and `PaymentService` writes the log first and the views second.",
   "In `Views.kt`, write `PaymentIndex` and `DailyTotals` from their KDoc.",
   "Write `BalanceCache.get` and `apply`. A miss calls `loader` and counts one load. A new record forgets only the balance of its shop.",
   "Write `rebuild`, and run the tests until all 10 pass. `RebuildPropertyTest` tries 40 random payment histories with jqwik."
  ],
  "hints": [
   "`byId[e.paymentId]?.let { byId[e.paymentId] = it.copy(status = e.kind) }` changes an entry that exists, and ignores an id that the index never saw.",
   "`cached.getOrPut(merchant) { loads++; loader(merchant) }` runs the block only on a miss.",
   "If `rebuilding twice does not count anything twice` fails, `rebuild` does not clear the views before the replay."
  ],
  "done_when": "All 10 tests in `DerivedViewsTest` and `RebuildPropertyTest` pass."
 },
 "drill": {
  "title": "Write rebuild from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `rebuild(log, views)` for a log that replays its records in order, and views with `apply` and `clear`. Then write the two promises that the log must keep, so that a rebuilt view equals the live one.",
  "answer": {"lang": "kotlin", "src": "fun rebuild(log: PaymentLog, vararg views: View) {\n    for (v in views) v.clear()                         // start empty, so a second run is safe\n    log.replay { _, e -> for (v in views) v.apply(e) } // each record, from offset 0, in log order\n}\n\n// 1. The log is complete: each fact that reached a view is in it.\n//    (So write the log first and the views second.)\n// 2. Its order never changes: a refund replayed before its capture\n//    leaves the payment CAPTURED.\n"}
 },
 "recap": [
  "A data system is a file of records, plus an index, a cache, a queue and a batch job that your code joins.",
  "The system of record holds each fact one time and wins each disagreement. Each copy computed from it is derived data, and a rebuild from the record fixes a stale copy.",
  "Operational work reads a few records by key in milliseconds. Analytical work scans the full history, so it goes to its own copy in a column layout.",
  "A warehouse, a lake or a lakehouse holds the analytical copy. A lakehouse adds one atomic metadata swap, so a reader sees one version of a table."
 ],
 "quiz": [
  {"q": "A program copies the table `blocked_cards` into a Redis set, and it checks each payment against the set. Redis restarts, and the set is empty. What must happen?",
   "options": ["Load the copy of Redis that was saved last night",
               "Build the set again from `blocked_cards`",
               "Ask the fraud team to type the blocked cards again",
               "Nothing, because the set fills itself as cards come"],
   "answer": 1,
   "why": "The set is derived from `blocked_cards`, so the table is the record. The copy of last night misses each card blocked since then. An empty set does not fill itself. The program asks if a card is in it, the answer is no, and each card passes."},
  {"q": "Which of these questions is operational work?",
   "options": ["The last 20 payments of one shop, on the screen of its owner",
               "Refund rates by country and month, for the board",
               "A fraud model trained on two years of payments",
               "The kinds of shop that grew fastest this quarter"],
   "answer": 0,
   "why": "The screen asks a fixed question from the code of the app, each time an owner opens it. It reads 20 records of one shop through an index, and it must answer in milliseconds. It looks like a report, but its shape is operational. The other three read a large part of the history."},
  {"q": "A team runs a refund analysis of two years on the main payments database each day at 10:00. Each day at 10:00, card payments get slower. What is the best fix?",
   "options": ["Add an index on `status`, so the analysis runs faster",
               "Give the database computer a faster processor",
               "Ask the team to run the analysis at noon",
               "Run the analysis on a separate analytical copy"],
   "answer": 3,
   "why": "The analysis scans each payment of two years, and it takes disk, memory and processor time from the card readers. A separate copy ends the competition. An index does not help a question that reads most records, and a faster processor or another hour only makes the overlap smaller."},
  {"q": "A report reads a lake table during a nightly load that replaces 200 Parquet files. Some totals come out wrong, and the next run is correct. What explains it?",
   "options": ["Parquet files lose rows when two programs read them",
               "The reader saw some new files and some old files",
               "S3 returned the old bytes of a file that the load replaced",
               "The report read the files in a different order"],
   "answer": 1,
   "why": "In a plain lake, an update of a table that spans many files is not atomic, so a reader can see half of the update. A table format such as Iceberg writes the new files first and then swaps one metadata pointer. A reader sees the old version or the new one."},
  {"q": "The balance screen of a shop shows 49.00, and the payments log gives 9.00. A teammate wants to SET the Redis key to 9.00. What do you do?",
   "options": ["SET it to 9.00, because the screen reads only Redis",
               "Change the log to 49.00, so the two agree",
               "Delete the cached balance, and find the lost update",
               "Wait, because the cache becomes correct after one day"],
   "answer": 2,
   "why": "The log is the record, so 9.00 is right and the cache is stale. Delete the cached value, and the next read loads it again from the log. Then find why the message to the cache was lost. A SET by hand hides the cause, and a change of the log loses a refund."}
 ],
 "terms": [
  {"term": "Record", "plain": "One fact that the program keeps, such as one line of `payments.log`."},
  {"term": "System of record", "plain": "The store that holds the official version of each fact, also called the source of truth. It wins each disagreement."},
  {"term": "Derived data", "plain": "Data that a program computes from the system of record, such as an index or a cache. You can delete it and compute it again."},
  {"term": "Index", "plain": "A map from a key to the place of its record, so that a lookup does not read everything."},
  {"term": "Cache", "plain": "A stored copy of an answer that is slow to compute, kept until a change makes it wrong."},
  {"term": "Materialized view", "plain": "The stored result of a question, such as the takings of each shop on each day."},
  {"term": "OLTP and OLAP", "plain": "Operational work (a few records by key, fast, for the app) and analytical work (scans of the history, for people)."},
  {"term": "Lakehouse", "plain": "Data files on cheap storage, plus a metadata layer such as Iceberg that gives them versions and atomic changes."}
 ],
 "explain_back": {
  "prompt": "A new teammate sees the same payments in four places. They are the payments log, a Redis cache, a search index and a warehouse. The teammate asks if that is a risk. Explain it.",
  "answer": "Only the payments log is the record: each payment goes there first, one time, and it wins each disagreement. The other three are derived copies, each in the shape of one question, so each question is fast. The risk is real, because a copy can fall behind, as the cache did after a lost message. So the program writes the log first, keeps it complete and in order, and rebuilds a wrong copy from the log."
 },
 "deeper": {
  "minutes": 6,
  "body": "The Lakehouse paper gives the origin of two table formats. Databricks started Delta Lake in 2016. It keeps the list of the files of a table as a transaction log in Parquet, in the lake itself. Apache Iceberg started at Netflix with a similar design. Read section 3.2 of the paper for the metadata layers, and the section \"Optimistic Concurrency\" of the Iceberg spec for the commit of a writer. The track \"Batch processing and analytics\" builds an Iceberg table."
 },
 "sources": [
  {"title": "Armbrust, Ghodsi, Xin and Zaharia: Lakehouse: A New Generation of Open Platforms that Unify Data Warehousing and Advanced Analytics (CIDR 2021)", "url": LAKEHOUSE},
  {"title": "Apache Iceberg: table spec", "url": ICEBERG}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/found01_stage.py)
from found01_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/found-01.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
