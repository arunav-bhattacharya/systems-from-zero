"""Lesson derive-02, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/derive02.py

The running example: the payments company of the course. Inside PostgreSQL, an index is a copy that the database keeps
in step; outside it, a dataflow app keeps balances as a derived view of a log of transfers, pushes diffs to the screen
of each owner, and lets a read wait for its own write. The data of the demos and the lab
(labs/sim/src/*/kotlin/sfz/derive/l02). Each number and each output in the text comes from a run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/derive-02.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, compare, figure

lab = "labs/sim/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sim:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def psql(title, src):
    """The psql commands of a try box: the learner types them, so they live here and not in the lab."""
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


D = f"{lab}/demo/kotlin/sfz/derive/l02/demo/"
M = f"{lab}/main/kotlin/sfz/derive/l02/"
CIC = "https://www.postgresql.org/docs/18/sql-createindex.html#SQL-CREATEINDEX-CONCURRENTLY"
INSIDE = "https://martin.kleppmann.com/2015/03/04/turning-the-database-inside-out.html"
FDW = "https://www.postgresql.org/docs/18/postgres-fdw.html"
MZ = "https://materialize.com/docs/sql/subscribe/"
RW = "https://docs.risingwave.com/serve/subscription"
DBSP = "https://www.vldb.org/pvldb/vol16/p1601-budiu.pdf"

# ------------------------------------------------------------------ part 1
S0 = """An index is derived data that the database keeps in step with its table. Build one on a table that takes writes, and PostgreSQL shows the three steps of each derived copy: copy a snapshot, catch up, keep up.

Inside one database, three structures are copies of the tables:

- An index: a sorted copy of one column, with a pointer to each row.
- A streaming replica: a second server that replays the write-ahead log.
- A materialized view: the stored result of a query, as in the lesson on materialized views.

One commit makes a row and its index entry visible together. So nobody calls an index stale.

`CREATE INDEX CONCURRENTLY` builds an index without a lock that stops writes. The box runs it on 3 million payments while a second session inserts a row every 20 ms. On the test Mac, PostgreSQL 18.7 showed these phases in `pg_stat_progress_create_index`:

1. `building index: scanning table`: it reads the table as of one snapshot. The load phase counted 3,000,021 rows.
2. `sorting live tuples` and `loading tuples in tree`: it builds the index from the snapshot.
3. `index validation: scanning index`, then `scanning table`: it reads again and adds each row that the snapshot did not have.

Three builds took 2.7, 2.9 and 3.5 seconds, and each time 131 to 136 rows came in during the build. The times change with the load of the computer. After each build, a count through the index and a count by a table scan agreed. In the first run, both gave 2,350 rows for one shop.

Those are the three steps of the kappa replay in the lesson on data integration: copy, catch up, keep up. A new replica does the same with `pg_basebackup` and the log after it. A CDC tool such as Debezium copies each table one time, then sends each change after it.

Next action: run the box, and watch the phase change in terminal 3."""


def fig0(wide):
    return sequence(
        "Sequence with four parties: the index build reads a snapshot of 3,000,021 rows from the table and loads the index. "
        "Meanwhile the writer inserts about 135 more rows into the table. The build scans the table again and adds the "
        "missing rows to the index. Then the index is ready.",
        [("Writer", "sky"), ("Table", "lilac"), (("Index build", "Build"), "mint"), ("Index", "butter")],
        [("call", 2, 1, ("snapshot: 3,000,021 rows", "snapshot")), ("call", 2, 3, ("sort and load", "load")),
         ("call", 0, 1, ("INSERT: about 135 rows", "135 rows")),
         ("call*", 2, 1, ("scan the table again", "scan again")),
         ("call", 2, 3, ("add the missing rows", "add rows")),
         ("note", 3, "ready", "mint", ("counts agree", "counts agree"))], wide=wide)


FIG0 = figure(
    "The build adds the rows written during it",
    "The steps of `CREATE INDEX CONCURRENTLY` on 3 million rows, from the top to the bottom.",
    fig0(True), fig0(False),
    "Three runs on the test Mac, PostgreSQL 18.7: 2.7 to 3.5 seconds, 131 to 136 rows written during each build.")

TRY0 = psql("three psql sessions", r"""
-- terminal 1: 3 million payments
CREATE TABLE derive_payments (
    payment_id   bigserial PRIMARY KEY,
    merchant     text   NOT NULL,
    amount_cents bigint NOT NULL
);
INSERT INTO derive_payments (merchant, amount_cents)
SELECT 'm-' || lpad((g % 2000)::text, 4, '0'), 500 + (g::bigint * 7919) % 20000
FROM generate_series(1, 3000000) g;
VACUUM ANALYZE derive_payments;

-- terminal 2: one payment every 20 ms, 250 times
INSERT INTO derive_payments (merchant, amount_cents) VALUES ('m-0042', 1234) \watch i=0.02 c=250

-- terminal 3: the phases of the build
SELECT phase, blocks_done, blocks_total, tuples_done, tuples_total FROM pg_stat_progress_create_index \watch i=0.1 c=60

-- terminal 1: the build
\timing on
SELECT max(payment_id) AS before_build FROM derive_payments;
CREATE INDEX CONCURRENTLY derive_payments_merchant ON derive_payments (merchant);
SELECT max(payment_id) AS after_build FROM derive_payments;

-- terminal 1, after terminal 2 stops: the index against the table
EXPLAIN (COSTS OFF) SELECT count(*) FROM derive_payments WHERE merchant = 'm-0042';
SELECT count(*) AS by_index FROM derive_payments WHERE merchant = 'm-0042';
SET enable_indexscan = off; SET enable_bitmapscan = off; SET enable_indexonlyscan = off;
SELECT count(*) AS by_table_scan FROM derive_payments WHERE merchant = 'm-0042';
""")

# ------------------------------------------------------------------ part 2
S1 = """Unbundle the database: send each write to a log first, and let separate programs build the index, the cache and the views from it. To join reads across stores is a different tool: federation.

Martin Kleppmann proposed the first idea at Strange Loop 2014, in the talk "Turning the database inside-out with Apache Samza". The log, in Kafka, is the source of truth. Stream processors keep caches, indexes and materialized views from it, and reads go to those views. In the transcript, he writes that such views take cache invalidation out of the application code. The logic of the update still exists, in a separate job that you can watch.

Two tools make many stores feel like one database, and they solve two problems:

1. Federation joins reads. Trino runs one SQL query across PostgreSQL and Iceberg. `postgres_fdw` makes a table on another PostgreSQL server look local. Federation does not keep the stores in agreement. If search misses 40 payments that PostgreSQL has, a federated query returns both versions.
2. Unbundling keeps writes in step. One log carries each change, CDC feeds it, and each derived store has a consumer that applies the changes in log order.

Why a log, and not a transaction across the stores? No transaction spans products of different teams. Kafka transactions stay inside Kafka, as the lesson on exactly-once showed. XA across products is two-phase commit, with its locks. An ordered log and consumers that can see a change two times is the tool that works.

The price is the number of systems. Kafka, a CDC tool, a stream processor and two more stores are five things to learn, upgrade and watch. If one product does each thing that you need, use the one product.

Next action: do the box, and give one reason for each choice."""


def stores(fed):
    def draw(s, x, y):
        for i, t in enumerate(["PostgreSQL", "Search", "Warehouse"]):
            s.card(x + 2 + i * 107, y + 112, 102, 36, t, "lilac")
        if fed:
            s.card(x + 90, y + 8, 140, 40, "one query", "acc")
            for i in range(3):
                cx = x + 53 + i * 107
                s.line(cx, y + 106, x + 160, y + 52, "ln-r", True)
        else:
            s.card(x + 90, y + 8, 140, 40, "one log", "lilac")
            for i in range(3):
                cx = x + 53 + i * 107
                s.line(x + 160, y + 52, cx, y + 106, "ln", True)
    return draw


L1 = ("Two versions of three stores. In federation, one query reaches into PostgreSQL, search and the warehouse, and "
      "reads each one. In unbundling, one log of changes feeds each of the three stores, so each store applies the same "
      "writes in the same order.")
V1 = [("Federation: reads", stores(True)), ("Unbundling: writes", stores(False))]
FIG1 = figure(
    "Federation joins reads; a log syncs writes",
    "The same three stores, joined by a query or fed by a log. Dashed arrows are rows that a query reads; solid arrows are changes that a log writes.",
    compare(L1, 156, *V1), compare(L1, 156, *V1, wide=False),
    "Federation: Trino or `postgres_fdw`. Unbundling: the talk of Kleppmann (2014), with Kafka as the log.")

# ------------------------------------------------------------------ part 3
S2 = """The code in each consumer is your own: a derivation function turns one change of the source into changes of a derived store. Write it as normal application code, and replace a network call per event with a local table.

The search entry of a payment needs the trading name of the shop. A fraud feature is a sum over a window of time. A balance is the sum of the transfers of an account. Each one is a derivation function. A database offers triggers and stored procedures for this work, but that code lives outside your build, your tests and your releases. In a dataflow app, the derivation is a Kotlin function that you version and test like each other function.

In the lab, `Balances.apply` is the derivation. It takes one log entry, a transfer of 45.00. It returns two diffs with the offset of the entry: -4,500 cents on the payer and +4,500 on the payee. The test `apply turns one transfer into two diffs, payer first` checks it.

The same idea changes how services talk. A fraud scorer can ask the shop-risk service about each payment, with a network call each time. If the risk service is down, scoring fails. In place of the call, the scorer reads the log of risk changes and keeps a local table: shop to risk level. Each payment then joins with the row of its shop in that table. That is a stream-table join, as the lesson on Kafka Streams built.

The join has its own limit. The risk level that the scorer reads is as old as the lag of its consumer. A payment that arrives just after a change of risk, and before the consumer applies it, joins with the old level. Write that lag down as a number that you watch.

Next action: open `Balances.kt`, and read the comment above `apply`."""


def fig2(wide):
    return sequence(
        "Sequence with four parties: the risk service writes the change m-07 HIGH to the risk log. The scorer applies it to "
        "its local table. A payment of m-07 arrives from the payments log, and the scorer joins it with the local row, "
        "HIGH, with no call to the risk service.",
        [(("Risk service", "Risk"), "sky"), (("Risk log", "Risk log"), "lilac"), ("Scorer", "mint"), (("Payments log", "Payments"), "lilac")],
        [("call", 0, 1, ("m-07: risk HIGH", "m-07 HIGH")), ("call", 1, 2, ("apply to local table", "apply")),
         ("call", 3, 2, ("payment of m-07", "payment")),
         ("note", 2, ("join: local row HIGH", "join: HIGH"), "acc", ("no network call", "no call"))], wide=wide)


FIG2 = figure(
    "Each payment joins a local copy of risk",
    "The messages of one risk change and one payment, from the top to the bottom.",
    fig2(True), fig2(False),
    "A payment that arrives before the scorer applies a change joins with the old row. The gap is the lag of the consumer.")

# ------------------------------------------------------------------ part 4
S3 = """Push a diff to the screen when the view changes, with the offset of its cause. Then the screen is fresh, the server sends fewer messages, and a phone that comes back fills its gap.

Two names help here. The write path is the work done when data arrives. The read path is the work done when somebody asks. A derived view is where the two meet. An index or a stored total moves work from the read path to the write path: each write costs more, and each read costs less.

The number on the dashboard of an owner is one more copy of the view. A copy that nobody updates goes stale. The box compares polling with push for 2,000 shops, 50 payments a second, for 10 minutes. On the test Mac:

- A poll every 5 seconds made 400 requests a second, and 88.2% of the answers did not change. The median screen was 2.67 seconds behind.
- Push sent 50 messages a second, one for each change. The median screen was 0.15 seconds behind.

A pushed diff has the problems of a log consumer, and the same fix:

1. A phone that is offline misses diffs. Each diff carries the offset of its log entry. The phone keeps the last offset that it applied, and on reconnect it asks for each diff after it.
2. A diff says "move by -45.00", so it applied two times gives a wrong balance. The phone ignores each diff whose offset is not above its last offset.

The lab test `a diff that arrives from the catch-up and again live is applied once` checks rule 2. The phone applied the diff one time and ignored it one time.

Next action: run the box, and write the requests per second that you expect for a poll every 5 seconds."""

FIG3 = figure(
    "Push sends the fewest messages and is freshest",
    "Messages a second to 2,000 dashboards, and the median time that a screen shows an old total.",
    bars([("Poll every 1 s", 2000, "2,000/s, 0.64 s", "sky"),
          ("Poll every 5 s", 400, "400/s, 2.67 s", "sky"),
          ("Poll every 30 s", 66, "66/s, 15.12 s", "sky"),
          ("Push diffs", 50, "50/s, 0.15 s", "mint")], 2000,
         "Bar chart of messages a second: poll every second 2,000 with a median of 0.64 seconds behind; every 5 seconds 400 "
         "and 2.67 seconds; every 30 seconds 66 and 15.12 seconds; push 50 messages and 0.15 seconds.", 3),
    bars([("Poll 1 s", 2000, "2,000/s, 0.64 s", "sky"),
          ("Poll 5 s", 400, "400/s, 2.67 s", "sky"),
          ("Poll 30 s", 66, "66/s, 15.12 s", "sky"),
          ("Push", 50, "50/s, 0.15 s", "mint")], 2000,
         "Bar chart: poll every second 2,000 messages, every 5 seconds 400, every 30 seconds 66, push 50 with 0.15 seconds "
         "behind.", 3, wide=False),
    "Run of `PushVsPollDemo` on the test Mac, a simulation with a fixed seed: 50 payments a second for 10 minutes.")

# ------------------------------------------------------------------ part 5
S4 = """A streaming database keeps a SQL view up to date for you, and pushes its changes. It is still a derived copy, so a read right after your own write must wait for the offset of that write.

You write the view one time as a query. For each change that comes in, the engine computes only the change of the result:

- Materialize: `SUBSCRIBE` gives the current rows, then each change. Each row has `mz_timestamp` and `mz_diff`. An update is a -1 for the old row and a +1 for the new one.
- RisingWave: `CREATE SUBSCRIPTION` on a table or a view, read through a cursor with `FETCH`. Each row has an `op`: `Insert`, `Delete`, `UpdateDelete` or `UpdateInsert`.
- DBSP, the theory of Budiu and others (PVLDB 2023), models a change as a Z-set: rows with integer weights, which can be negative.

These facts come from the docs and the paper. They are not measured: the labs have no streaming database.

None of these changes the timing. The engine reads the changes of PostgreSQL some milliseconds after they happen. An owner who refunds and reads the view at once can see the old total.

The fix is in the lab. The write returns its offset. The read gives that offset, and waits until the view applies it.

On the test Mac, with a view that polls the log every 50 ms, 331 of 1,000 reads right after the own write were stale. With the wait, 0 were stale. Only the reads that were behind waited: the median wait was 0 ms, and 99 of 100 waited 37 ms or less. With a poll every 200 ms, 781 reads were stale without the wait, and the 99th percentile wait grew to 183 ms.

The wait removes stale reads. It does not make a slow view fast.

Next action: run the box, and guess the share of stale reads at 50 ms before you read it."""


def fig4(wide):
    return sequence(
        "Sequence with three parties: the app appends a transfer to the log and gets offset 42. It asks the view for the "
        "balance after offset 42. The view has applied 41, so it parks the read. At its next poll it applies 42 and answers "
        "the read with the new balance.",
        [("App", "sky"), ("Log", "lilac"), ("View", "butter")],
        [("call", 0, 1, ("append the transfer", "append")), ("reply", 1, 0, "offset 42"),
         ("call", 0, 2, ("read after offset 42", "read after 42")),
         ("note", 2, ("applied 41: park", "park"), "stone", ("the read waits", "waits")),
         ("call", 2, 1, ("poll", "poll")), ("reply", 1, 2, ("entry 42", "entry 42")),
         ("reply*", 2, 0, ("new balance", "new balance"))], wide=wide)


FIG4 = figure(
    "The read waits until the view has its offset",
    "The messages of one transfer and the read after it, from the top to the bottom.",
    fig4(True), fig4(False),
    "The order of `Processor.readAfter` and `releaseParked` in the lab. A read whose offset is applied gets its answer at once.")

# ------------------------------------------------------------------ the record
L = {
 "id": "derive-02",
 "format": 2,
 "title": "Unbundling the database: dataflow apps and streaming databases",
 "minutes": 55,
 "goal": "By the end, you can show that a database builds an index by snapshot and catch-up, and tell federation from unbundling. You can also push diffs to a screen that goes offline, and make a read wait for its own write.",
 "before": [
  {"id": "derive-01", "idea": "A derived table comes from the log: a new version replays the log from offset 0, catches up and then keeps up."},
  {"id": "store-12", "idea": "A materialized view stores the result of a query, and incremental maintenance changes it from each change of the input."},
  {"id": "cons-01", "idea": "Read-your-writes means that a user sees each own write in each later read."}
 ],
 "warmup": {
  "q": "An owner taps \"refund 30.00\". The app appends the refund to the log and answers \"done\". Right after, it reads the balance from a view that a consumer keeps from the log, with a poll every 50 ms. In 1,000 such reads, how many show the old balance?",
  "options": ["0, because the app said done", "About 30", "About 330", "About 900"],
  "answer": 2,
  "why": "On the test Mac, `StaleReadDemo` gave 331 of 1,000 stale reads with a poll every 50 ms. \"Done\" means that the log has the refund. The view applies it at its next poll, so a read in between gets the old balance."
 },
 "sections": [
  {"h": "Inside one database: an index is a copy", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: CREATE INDEX, building indexes concurrently", "url": CIC, "kind": "docs"}],
   "try": {"title": "Watch an index build catch up", "minutes": 6,
    "steps": ["From the `labs` folder, start PostgreSQL: `docker compose -f env/postgres.yml up -d --wait`.",
              "Open three terminals with `docker compose -f env/postgres.yml exec db psql -U sfz`. In terminal 1, make the table.",
              "Start terminal 2 and terminal 3, then run the build in terminal 1 at once.",
              "When terminal 2 stops, compare the count by index with the count by table scan."],
    "code": TRY0,
    "expect": "Terminal 3 shows the phases, among them:\n\n```text\nbuilding index: scanning table|10607|19109|0|0\nbuilding index: sorting live tuples|19109|19109|0|0\nbuilding index: loading tuples in tree|0|0|1280480|3000021\nindex validation: scanning index|2498|2682|0|0\nindex validation: scanning table|16854|19109|0|0\n```\n\nIn terminal 1, on the test Mac:\n\n```text\n before_build\n--------------\n      3000653\nCREATE INDEX\nTime: 2722.011 ms (00:02.722)\n after_build\n-------------\n     3000788\n```\n\nThe plan is an `Index Only Scan using derive_payments_merchant`, and `by_index` and `by_table_scan` are the same: 2,350 in this run. Your ids, times and counts depend on when you start terminal 2."}},
  {"h": "Unbundling and federation", "body": S1, "figure": FIG1,
   "refs": [{"title": "Martin Kleppmann: Turning the database inside-out with Apache Samza", "url": INSIDE, "kind": "read"},
            {"title": "PostgreSQL 18: postgres_fdw", "url": FDW, "kind": "docs"}],
   "try": {"title": "Federation, a log, or one database", "minutes": 4,
    "steps": ["Read the five needs: 1. One query joins last month's disputes in PostgreSQL with the payout history in Iceberg.",
              "2. Search shows a refund within seconds. 3. A tool for 12 staff needs users, roles and tickets.",
              "4. The fraud scorer stops its call per payment. 5. A recommendations store is rebuilt at each new model.",
              "For each need, write federation, a log with consumers, or one database, with one reason."],
    "expect": "1. Federation: one read across two stores, one time. 2. A log with consumers: CDC feeds the index within seconds. 3. One database: one product does it all. 4. A log with consumers: the scorer keeps a local table of risk. 5. A log with consumers: replay into a new store, then switch, as in the lesson on data integration."}},
  {"h": "Derivation code and stream-table joins", "body": S2, "figure": FIG2,
   "try": {"title": "Find the paths in the lab", "minutes": 3,
    "steps": ["Open `Dataflow.kt`, and read the comment at its top.",
              "Find the write path, the derivation, the read path and the push in the classes.",
              "Write the name of the derivation function, and what it returns for a transfer of 45.00."],
    "code": kt(M + "Dataflow.kt"),
    "expect": "The write path ends at `Log.append`, which returns the offset. The derivation is `Balances.apply`, called by `Processor.poll`. The read path is `readNow` and `readAfter`. The push is `Feed.publish`. For a transfer of 45.00 at offset 7 from `acc-01` to `acc-02`, `apply` returns `Diff(7, \"acc-01\", -4500)` and `Diff(7, \"acc-02\", 4500)`, as the first test of `DataflowTest` checks."}},
  {"h": "Push diffs to the screen", "body": S3, "figure": FIG3,
   "try": {"title": "Poll 2,000 dashboards, or push", "minutes": 3,
    "steps": ["Read the comment at the top of `PushVsPollDemo.kt`.",
              "Write the requests a second and the share of unchanged answers that you expect for a poll every 5 seconds.",
              "Run the demo with the command of the box.",
              "Find the poll interval that comes nearest to push in staleness. Write its cost in requests."],
    "code": kt(D + "PushVsPollDemo.kt", "sfz.derive.l02.demo.PushVsPollDemoKt"),
    "expect": "```text\n                         msgs/s  answers unchanged    stale p50    stale p99\npoll every 1 s            2,000              97.5%      0.64 s      1.15 s\npoll every 5 s              400              88.2%      2.67 s      5.09 s\npoll every 30 s              66              46.9%     15.12 s     29.84 s\npush diffs                   50               0.0%      0.15 s      0.22 s\n```\n\nA poll every second is nearest to push, at 0.64 seconds, and it costs 2,000 requests a second: 40 times the messages of push. The demo has a fixed seed, so each run prints the same lines."}},
  {"h": "Streaming databases and your own write", "body": S4, "figure": FIG4,
   "refs": [{"title": "Materialize docs: SUBSCRIBE", "url": MZ, "kind": "docs"},
            {"title": "RisingWave docs: subscriptions", "url": RW, "kind": "docs"},
            {"title": "Budiu et al.: DBSP: Automatic Incremental View Maintenance for Rich Query Languages (PVLDB 16(7), 2023)", "url": DBSP, "kind": "read"}],
   "try": {"title": "Read your own write from a view", "minutes": 3,
    "steps": ["Read the comment at the top of `StaleReadDemo.kt`: 1,000 users write, then read 5 to 65 ms later.",
              "Guess the share of stale reads with a poll every 50 ms: a tenth, a third or most.",
              "Run the demo with the command of the box.",
              "Write why the median wait is 0 ms at 50 ms, and 63 ms at 200 ms."],
    "code": kt(D + "StaleReadDemo.kt", "sfz.derive.l02.demo.StaleReadDemoKt"),
    "expect": "```text\npoll     read now                 read after my offset        \n10 ms    45 of 1,000 stale        0 stale, p50 0 ms, p99 5 ms \n50 ms    331 of 1,000 stale       0 stale, p50 0 ms, p99 37 ms\n200 ms   781 of 1,000 stale       0 stale, p50 63 ms, p99 183 ms\n```\n\nAt 50 ms, two of three reads come after the poll that applied the write, so they do not wait, and the median is 0. At 200 ms, 781 of 1,000 reads are behind, so more than half wait."}}
 ],
 "analogy": "Picture the café notebook again, where each sale goes on the next line. Clerks keep sheets from it: the takings sheet, the list of each card's sales. Each clerk keeps a bookmark at the last line that she copied. You pay and ask the takings clerk for the new total at once. She asks for the number of your line, and she answers when her bookmark passes it.\n\nThe picture breaks at the phone. The clerk calls each owner with each change and its line number. An owner who already has that line ignores the call.",
 "in_your_world": "You meet this when a team adds a cache or a search index next to the database. Then a user says that the save \"did not work\". Return the offset or the log position of each write to the client. Let the read that follows a write wait for it. Watch the lag of each consumer as a number on a dashboard. Before you add Kafka, a CDC tool and a stream processor, check if one product does the job.",
 "mistake": "The usual mistake is to answer \"done\" after the write to the log, and then read the derived view at once. The user sees the old value, and taps again. Return the offset with the answer, and let the read wait for it. Do not add a fixed sleep: it slows each read, and it still misses when the consumer falls behind.",
 "worked": {
  "title": "Follow one transfer to the screen",
  "steps": [
   {"say": "The write path: the app appends the transfer to the log, and the log returns its offset.", "lang": "text",
    "code": "transfer t-9: acc-01 -> acc-02, 45.00\nLog.append(t-9) -> offset 42"},
   {"say": "The derivation: the processor polls, applies entry 42 with `Balances.apply`, and gets two diffs.", "lang": "text",
    "code": "Balances.apply(entry 42) ->\n  Diff(42, acc-01, -4500)\n  Diff(42, acc-02, +4500)"},
   {"say": "The push: the feed sends each diff to the phones of its account. A phone applies it only if 42 is above its last offset.", "lang": "text",
    "code": "phone of acc-01: lastOffset 38 -> apply, lastOffset 42\nsame diff again: 42 is not above 42 -> ignore"},
   {"say": "The read after the write: the app asks for acc-01 after offset 42. If the view is at 41, the read waits for the next poll.", "lang": "text",
    "code": "readAfter(acc-01, 42): applied 41 -> park\npoll applies 42 -> releaseParked -> reply with the new balance"}
  ]
 },
 "lab": {
  "title": "A dataflow app that pushes diffs and reads its own writes",
  "minutes": 15,
  "needs": [],
  "files": [M + "Balances.kt", M + "Dataflow.kt", M + "Client.kt", M + "App.kt", M + "Sim.kt"],
  "run": "./gradlew :sim:test --tests 'sfz.derive.l02.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 13 tests failed.",
   "Read the comment at the top of `Dataflow.kt`. `Sim.kt` is a clock for tests, and `App.kt` connects the parts.",
   "Write `Balances.apply`, `Feed.since` and `ClientCopy.receive` from their comments.",
   "Write `Processor.readAfter` and `releaseParked`. Each parked read gets one answer.",
   "Run the tests: all 13 pass. `ReadYourWritesTest` checks 331 stale reads without the wait, 0 with it, and a 99th percentile of 37 ms."
  ],
  "hints": [
   "`Balances.apply`: move the cents with `merge`, then return the payer diff first, with the offset of the entry.",
   "`ClientCopy.receive`: apply a diff only if its offset is above `lastOffset`. Count each other diff as ignored.",
   "`releaseParked`: take the ready reads, remove them from `parked`, and only then call each `reply`."
  ],
  "done_when": "All 13 tests in `DataflowTest`, `ReadYourWritesTest` and `PushTest` pass."
 },
 "drill": {
  "title": "Read after your own write, from memory",
  "minutes": 4,
  "prompt": "Close the lab. Write `readAfter` and `releaseParked` of `Processor` from memory. Then compare with the answer.",
  "answer": {"lang": "kotlin", "src": "fun readAfter(account: String, offset: Long, reply: (Read) -> Unit) {\n    if (applied >= offset) reply(readNow(account))     // the view has the write already\n    else parked += Parked(account, offset, reply)      // poll answers it later\n}\n\nprivate fun releaseParked() {\n    val ready = parked.filter { it.offset <= applied }\n    parked.removeAll(ready)                              // remove first: one answer each\n    for (p in ready) p.reply(readNow(p.account))\n}\n"}
 },
 "recap": [
  "PostgreSQL builds an index concurrently with a snapshot, a catch-up scan and then each commit, the three steps of each derived copy.",
  "Unbundling sends each write to a log and builds each view in its own program; federation only joins reads.",
  "A derivation function is application code, and a local table from a log replaces a network call per event.",
  "Push sends a diff with its offset, so a phone fills its gap on reconnect and ignores a repeat.",
  "A streaming database keeps a SQL view for you, and a read after a write still waits for the offset of that write."
 ],
 "quiz": [
  {"q": "Support's search index needs a new field on each of 40 million payments. The index is fed from the payments topic. How do you add the field?",
   "options": ["Update the live index in place for each payment",
               "Build a new index from the topic with the new code, then move the alias",
               "Add the field to the consumer, and let new payments fill it",
               "Make the payment service write the field to search directly"],
   "answer": 1,
   "why": "This is the replay of the lesson on data integration, for a search index. Build a new derived store beside the old one, and switch at lag 0. The alias moves each reader in one step, and the old index stays as the way back.",
   "from": "derive-01"},
  {"q": "Finance joins PostgreSQL `payments` with the Iceberg `settlements` table in one Trino query. A colleague says the warehouse no longer needs a feed. What is wrong?",
   "options": ["Trino cannot read PostgreSQL",
               "Nothing: a federated query keeps the two stores in agreement",
               "Trino copies each table on each query",
               "Federation joins reads, and it keeps no store in step"],
   "answer": 3,
   "why": "Federation answers questions that span stores. If the warehouse misses rows, the query returns the missing rows as missing. A log with consumers keeps the writes in step."},
  {"q": "A phone goes offline for 2 minutes and comes back. How does it get the diffs that it missed, with no repeat?",
   "options": ["It asks for each diff after its last offset, and ignores offsets it has",
               "It asks for the full balance and drops its copy",
               "The server sends each diff two times to be safe",
               "It waits for the next change and applies only that"],
   "answer": 0,
   "why": "Each diff carries the offset of its log entry. The phone resumes from its last offset, as a log consumer does, and a diff with an offset that is not newer changes nothing."},
  {"q": "A view polls the log every 200 ms. The team adds the wait for the offset of the own write. What do users see?",
   "options": ["Stale reads, but fewer",
               "No stale reads, and some reads wait up to about 183 ms",
               "No stale reads and no wait",
               "Each read waits exactly 200 ms"],
   "answer": 1,
   "why": "On the test Mac, at a poll of 200 ms, the wait gave 0 stale reads. The median wait was 63 ms, and the 99th percentile 183 ms. The wait removes stale reads, but a slow view makes the wait long."},
  {"q": "A fraud scorer keeps a local table of shop risk from a log of risk changes. Where does it read an old risk level?",
   "options": ["Never: the local table is always current",
               "Only when the risk service is down",
               "For a payment that arrives before the scorer applies a risk change",
               "For each payment, because the table is a copy"],
   "answer": 2,
   "why": "The local table is as old as the lag of its consumer. A payment that comes in the gap joins with the old row. Watch that lag as a number."}
 ],
 "terms": [
  {"term": "Unbundling", "plain": "Each write goes to a log first, and separate programs build the indexes, caches and views from it."},
  {"term": "Federation", "plain": "One query that reads from many stores. It keeps no store in step."},
  {"term": "Derivation function", "plain": "Application code that turns one change of the source into changes of a derived store."},
  {"term": "Stream-table join", "plain": "Each event joins with the current row of a local table that a log keeps."},
  {"term": "Write path and read path", "plain": "The work done when data arrives, and the work done when somebody asks."},
  {"term": "Diff", "plain": "A small message that says what changed in a view, with the offset of its cause."},
  {"term": "Streaming database", "plain": "A database that keeps a SQL view up to date from a stream of changes, and can push the changes."},
  {"term": "Read-your-writes", "plain": "Each read of a user sees the own writes of that user. Here: wait until the view has the offset of the write."}
 ],
 "explain_back": {
  "prompt": "A product manager asks why the app sometimes shows the old balance right after a refund. Explain the cause, and why \"refresh after one second\" is not the fix.",
  "answer": "The refund goes to the log, and the app says done. The balance comes from a view that a separate program builds from the log, a little later. A read in the gap gets the old value. A fixed wait of one second slows each read and still fails when the program falls behind. The fix: the refund returns its position in the log, and the read waits until the view has applied that position. In our test, that removed each stale read, and 99 of 100 reads waited 37 ms or less."
 },
 "deeper": {
  "minutes": 10,
  "body": "Read the transcript of Kleppmann's talk \"Turning the database inside-out with Apache Samza\". It shows the log, the stream processors and the views as one design. It also explains why the order of the log removes a class of races.\n\nThe DBSP paper (Budiu, Chajed, McSherry, Ryzhyk and Tannen, PVLDB 2023) builds incremental view maintenance from four operators over streams. Its Z-sets are tables with a weight on each row, so an insert and a delete are the same kind of change.\n\nThe lesson \"The end-to-end argument\" starts from the write that this lesson trusts: a retry can send it two times."
 },
 "sources": [
  {"title": "PostgreSQL 18: CREATE INDEX, building indexes concurrently", "url": CIC},
  {"title": "Martin Kleppmann: Turning the database inside-out with Apache Samza (transcript, 2015, of the talk at Strange Loop 2014)", "url": INSIDE},
  {"title": "Materialize docs: SUBSCRIBE", "url": MZ},
  {"title": "RisingWave docs: subscriptions", "url": RW},
  {"title": "Budiu et al.: DBSP (PVLDB 16(7), 2023)", "url": DBSP}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/derive02_stage.py), added by another agent
from derive02_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/derive-02.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
