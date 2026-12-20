"""Lesson enc-03, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/enc03.py

The running example: the payout program of the payments company, its table `payouts` (amount in euros) and the
settings documents of the shops. Each number and each output in the text comes from a run on the test Mac (Apple M2
Max, JDK 25.0.5, PostgreSQL 18.7 in labs/env/postgres.yml) or from a source that the text names. See
brief/retrofit/enc-03.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/flow/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew -q :flow:demo -Pmain={main}"


def kt(path, main=None):
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


ROLLOUT_DEMO = f"{lab}/demo/kotlin/sfz/enc/l03/demo/RolloutDemo.kt"
FIELDLOSS_SOLUTION = f"{lab}/solution/kotlin/sfz/enc/l03/FieldLoss.kt"
PG_ALTER = "https://www.postgresql.org/docs/18/sql-altertable.html"
SEC = "https://www.sec.gov/files/litigation/admin/2013/34-70694.pdf"
STRIPE = "https://stripe.com/blog/online-migrations"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz"

# ------------------------------------------------------------------ part 1
S0 = """Plan each change of a schema for two versions of your code at once, over rows that are older than both. A rolling upgrade runs v1 and v2 together, and the rows stay in the shape that wrote them.

The payout program keeps one row in `payouts` for each payment to a shop. Some rows are from last night, and some are years old. A release replaces the code in minutes, but it does not touch these rows. Each row keeps its shape until something writes it again.

So new code reads rows that old code wrote. That is backward compatibility, from the lesson on schemas that evolve. In a database it is always necessary, because old data is always there.

Old code also reads rows that new code wrote. Say the payout program runs as six instances behind a load balancer. A rolling upgrade starts one v2 instance, waits for its health check, and stops one v1 instance. It does this six times. During those minutes, v2 writes a row, and v1 can read it one second later. That is forward compatibility.

A canary release, a nightly batch job on an old version, and a rollback make the overlap longer. A rollback is an upgrade in the other direction.

PostgreSQL helps with one kind of change. The PostgreSQL 18 documentation says that `ADD COLUMN` with a non-volatile default stores the default in the table metadata, with no rewrite. A volatile default, such as `clock_timestamp()`, rewrites the table and its indexes.

On the test Mac, PostgreSQL 18.7 showed the difference on a table of 1,000,000 rows (56 MB):

1. `ADD COLUMN currency text NOT NULL DEFAULT 'EUR'` took 0.4 to 0.6 ms, and the file number of the table stayed the same.
2. `ADD COLUMN created_at ... DEFAULT clock_timestamp()` took 525 to 534 ms, and the table moved to a new file of 65 MB.

The times are from three runs, and they change with the load of the computer. The database cannot change what a value means, for example euros into cents. That needs the steps of the parts below.

Next action: run the box, and write the two file numbers before and after each `ALTER`."""

SEQ0 = sequence(
    "Sequence of a rolling upgrade: the load balancer sends a save of payout 7 to a v2 instance, which writes the row "
    "in its new shape to payouts. One second later the load balancer sends a read of payout 7 to a v1 instance that "
    "still runs. It reads the row that v2 wrote.",
    [(("Load balancer", "Balancer"), "stone"), ("v2", "mint"), ("v1", "sky"), ("payouts", "lilac")],
    [("call", 0, 1, ("save payout 7", "save 7")),
     ("call", 1, 3, ("row in the v2 shape", "v2 row")),
     ("call", 0, 2, ("read payout 7, 1 s later", "read 7")),
     ("call", 2, 3, ("select", "select")),
     ("reply*", 3, 2, ("a row of v2", "v2 row")),
     ("note", 2, ("v1 must cope with it", "v1 must cope"), "stone")], wide=True)
SEQ0P = sequence(
    "Sequence of a rolling upgrade: the load balancer sends a save of payout 7 to a v2 instance, which writes the row "
    "in its new shape to payouts. One second later the load balancer sends a read of payout 7 to a v1 instance that "
    "still runs. It reads the row that v2 wrote.",
    [(("Load balancer", "Balancer"), "stone"), ("v2", "mint"), ("v1", "sky"), ("payouts", "lilac")],
    [("call", 0, 1, ("save payout 7", "save 7")),
     ("call", 1, 3, ("row in the v2 shape", "v2 row")),
     ("call", 0, 2, ("read payout 7, 1 s later", "read 7")),
     ("call", 2, 3, ("select", "select")),
     ("reply*", 3, 2, ("a row of v2", "v2 row")),
     ("note", 2, ("v1 must cope with it", "v1 must cope"), "stone")], wide=False)
FIG0 = figure(
    "During a rolling upgrade, v1 reads a row that v2 wrote one second before",
    "One payout, two requests, two versions of the code, from the top to the bottom.",
    SEQ0, SEQ0P,
    "Six instances are replaced one at a time, so this order occurs for minutes in each release.")

TRY0 = psql("psql, database sfz", """
CREATE TABLE payouts AS
  SELECT g AS id, 'merchant-' || (g % 50) AS merchant, (g * 7 / 100.0)::numeric(12,2) AS amount
  FROM generate_series(1, 1000000) g;
SELECT pg_relation_filenode('payouts') AS file, pg_size_pretty(pg_relation_size('payouts')) AS size;
\\timing on
ALTER TABLE payouts ADD COLUMN currency text NOT NULL DEFAULT 'EUR';
\\timing off
SELECT pg_relation_filenode('payouts') AS file;
\\timing on
ALTER TABLE payouts ADD COLUMN created_at timestamptz NOT NULL DEFAULT clock_timestamp();
\\timing off
SELECT pg_relation_filenode('payouts') AS file, pg_size_pretty(pg_relation_size('payouts')) AS size;
""")

# ------------------------------------------------------------------ part 2
S1 = """Change only the fields that your code owns. Old code that reads a whole record into its class and writes it back deletes each field that it does not know.

Each shop has a settings document, stored as JSON in a `jsonb` column. Version 2 adds `preferredLanguage` and a screen to set it. Version 1 changes the status of a shop like this:

```kotlin
data class CustomerV1(val id: Int, val name: String, val status: String)

fun dataClassTouch(stored: String, status: String): String =
    mapper.writeValueAsString(mapper.readValue<CustomerV1>(stored).copy(status = status))
```

The class has no field for the language. In the lesson on encodings, plain Jackson failed on an unknown field. The mapper of `RolloutDemo` turns that check off, so the read passes, the language goes nowhere, and the write leaves it out. Nothing logs it.

How much is lost? A shop sets its language on v2. Then it gets 5 status updates, each on a random instance. The language stays only if all 5 updates go to v2. With a share p of v2, that is p to the power of 5.

`RolloutDemo` runs this for 1,000 shops. On the test Mac, it lost 41.2% of the languages at 90% v2, and 96.5% at 50%. The formula gives 41.0% and 96.9%. Two runs gave the same numbers, because the demo uses a fixed seed.

The fix is to change one field and keep the rest. Read the document as a tree, set `status`, and write the tree:

```kotlin
fun treeTouch(stored: String, status: String): String =
    mapper.writeValueAsString((mapper.readTree(stored) as ObjectNode).put("status", status))
```

With the tree code, the demo lost 0.0% at each share. In SQL, `jsonb_set(doc, '{status}', '"active"')` changes one key in the database, and the code never holds the full document.

Protobuf does this for you: protobuf-java keeps unknown fields and writes them back, as the lesson on schemas that evolve showed. A cache of whole v1 objects, and a consumer that reads a message and sends it on, lose new fields in the same way.

Next action: run the box, and compare the loss at 90% with 1 - 0.9^5."""

LOSS = [("10% on v2", 100.0, "100.0%", "stone"), ("50% on v2", 96.5, "96.5%", "stone"),
        ("90% on v2", 41.2, "41.2%", "stone"), ("99% on v2", 4.9, "4.9%", "stone"),
        ("100% on v2", 0.0, "0.0%", "mint")]
L1 = ("Bar chart of the languages lost with the data-class code of v1, by the share of v2 in the fleet: 10% loses "
      "100.0%, 50% loses 96.5%, 90% loses 41.2%, 99% loses 4.9%, 100% loses 0.0%. The tree code loses 0.0% at each share.")
FIG1 = figure(
    "At 90% of the fleet on v2, the old code still erases 41% of the new settings",
    "Share of the 1,000 languages lost after 5 status updates, by the share of instances on v2.",
    bars(LOSS, 100, L1, 2), bars(LOSS, 100, L1, 2, wide=False),
    "`RolloutDemo` on the test Mac, two runs with the same seed and the same result. The tree code of v1 lost 0.0% "
    "at each share.")

# ------------------------------------------------------------------ part 3
S2 = """Give a new meaning a new name. Knight Capital gave an old flag a new meaning while one server of eight still had the old code. The firm lost more than $460 million in about 45 minutes.

The SEC described the events in its order of 2013 (Release 34-70694):

1. Knight sent orders to the exchanges with a program called SMARS, on eight servers. New code for the Retail Liquidity Program (RLP) reused a flag that once switched on old code, Power Peg.
2. Knight stopped using Power Peg in 2003, but its code stayed in SMARS. In 2005 Knight moved the function that counted the filled shares, and it did not test Power Peg again.
3. From July 27, 2012, Knight installed the RLP code in stages. A technician did not copy it to one of the eight servers, and no second person checked.
4. On August 1, orders came with the flag set. Seven servers ran RLP. The eighth server ran Power Peg, and it sent child orders without end.

For 212 orders, SMARS made 4 million executions in 154 stocks, for more than 397 million shares. In one try to fix it, Knight removed the new code from the seven good servers. Then those servers ran Power Peg too. Before the market opened, 97 automatic emails said "Power Peg disabled". They were not alerts, and staff did not read them. The SEC fine was $12 million.

Three points carry over to your code. A staged install is a fleet of mixed versions: one server of eight was a rollout that nobody knew about. A reused flag is a reused Protobuf field number. And old code that can still run is a reader that you must stay compatible with.

A database has the same trap. On the test Mac, this changed a column from euros to cents in place:

```sql
ALTER TABLE refunds ALTER COLUMN amount TYPE bigint USING (amount * 100)::bigint;
```

Then a v1 instance inserted 40.00, as it always does. PostgreSQL stored 40, which now means 40 cents. No statement failed.

Next action: run the box, and guess the two amounts before you read them."""


def server(old):
    def draw(s, x, y):
        s.card(x + 40, y + 4, 240, 46, "an order with the flag", "peach", sub="the same bits on each server")
        s.line(x + 160, y + 54, x + 160, y + 78, "ln", True)
        s.card(x + 40, y + 84, 240, 46, "the eighth server" if old else "seven servers", "sky",
               sub="old code: Power Peg" if old else "new code: RLP")
        s.line(x + 160, y + 134, x + 160, y + 158, "ln", True)
        if old:
            s.card(x + 20, y + 164, 280, 46, "child orders without end", "acc", sub="no error")
        else:
            s.card(x + 20, y + 164, 280, 46, "the order is handled", "mint", sub="as planned")
    return draw


L2 = ("Two versions of one order. An order with the reused flag goes to the seven servers with the new RLP code, which "
      "handle it. The same order goes to the eighth server, which still has the old Power Peg code and sends child "
      "orders without end.")
V2 = [("Seven servers with the new code", server(False)), ("One server with the old code", server(True))]
FIG2 = figure(
    "One reused flag meant RLP to seven servers and Power Peg to the eighth",
    "The same order on two versions of SMARS. A card is an order, a server or a result.",
    compare(L2, 214, *V2), compare(L2, 214, *V2, wide=False),
    "From the SEC order, Release 34-70694, paragraphs 15 and 16. Not measured: a source only.")

TRY2 = psql("psql, database sfz", """
CREATE TABLE refunds (id bigint PRIMARY KEY, amount numeric(12,2) NOT NULL);
INSERT INTO refunds VALUES (1, 40.00);
-- the migration of v2: the same column now holds cents
ALTER TABLE refunds ALTER COLUMN amount TYPE bigint USING (amount * 100)::bigint;
-- a v1 instance that still runs inserts 40.00 euros
INSERT INTO refunds VALUES (2, 40.00);
SELECT * FROM refunds ORDER BY id;
""")

# ------------------------------------------------------------------ part 4 (the video "expand-contract" sits here)
S3 = """Change a column in steps, and make each step work with the version before it and the version after it. The method is expand and contract, also called parallel change.

The `amount` column of `payouts` holds euros as `numeric(12,2)`. You want `amount_minor`, a `bigint` of cents. One migration that renames and converts the column breaks each v1 instance that still runs. On the test Mac, a v1 insert after the rename failed with `column "amount" of relation ... does not exist`, SQLSTATE 42703. To stop the program first costs downtime, and the downtime grows with the table. Stripe wrote that at one second for each object, one hundred million objects take more than three years.

Expand and contract has these steps for `payouts`:

1. Expand: `ALTER TABLE payouts ADD COLUMN amount_minor bigint`. The column has no default, so it changes only the metadata. v1 inserts do not name it, so they keep working.
2. Deploy v2. It writes the two columns in one statement and still reads `amount`.
3. Backfill, after the last v1 instance stops: copy `round(amount * 100)` where `amount_minor` is NULL or different, in small batches.
4. Deploy v3, which reads `amount_minor`. For a time it also reads `amount`, and it counts each difference: a shadow read.
5. Let `amount` be NULL, require `amount_minor`, and deploy v4, which writes only `amount_minor`.

Last, contract: when no running version names `amount`, drop it.

Why wait for v1 to stop before the backfill? A v1 instance can change `amount` on a row that v2 wrote, and it leaves `amount_minor` as it was. So the backfill also fixes rows that are different, not only empty ones. The lab test shows the stale rows of an early backfill, and the shadow read finds them.

Stripe described the same method in 2017 for its Subscriptions objects. Its four steps: dual writing, change all read paths, change all write paths, remove old data. It compared old and new reads with GitHub's Scientist library.

In step 5, PostgreSQL 18 can add the NOT NULL rule as `NOT VALID`, and check the old rows later with `VALIDATE CONSTRAINT`. The documentation says that `VALIDATE` takes a `SHARE UPDATE EXCLUSIVE` lock, so reads and writes go on.

Ship each contract step one release after the code stops using the old column, so that a rollback still works.

Next action: run the lab test `ExpandContractTest`, and read which test runs the backfill too early."""

STEPS3 = [(("Expand", "1 Expand"), ("new column", "add amount_minor, empty"), "lilac"),
          (("Dual write", "2 Dual write"), ("both columns", "v2 writes both columns"), "mint"),
          (("Backfill", "3 Backfill"), ("once v1 ends", "copy in batches, after v1 stops"), "acc"),
          (("Switch", "4 and 5 Switch"), ("new column", "v3 reads new, v4 writes new"), "mint"),
          (("Contract", "Last: contract"), ("drop amount", "drop amount, one release later"), "lilac")]
L3 = ("Flow of the column change: expand adds amount_minor, v2 writes both columns, the backfill copies the old values "
      "after the last v1 instance stops, v3 and v4 switch reads and writes to amount_minor, and contract drops amount.")
FIG3 = figure(
    "The backfill waits for the last v1 instance, because v1 still changes the old column",
    "The steps of the column change, from left to right. Each step runs with the versions on both sides of it.",
    flow(L3, STEPS3), flow(L3, STEPS3, wide=False),
    "The order that `ExpandContractTest` checks with 400 requests on two versions for each rollout.")

# ------------------------------------------------------------------ part 5
S4 = """Set `lock_timeout` before each `ALTER TABLE` on a busy table. An `ALTER` that takes 1 ms can still stop each read, because it waits for its lock and each new query waits behind it.

The PostgreSQL 18 documentation says that `ALTER TABLE` takes an `ACCESS EXCLUSIVE` lock unless it notes another lock. Even the fast `ADD COLUMN` of the first part takes it, for less than 1 ms. A transaction that holds a lock on the table makes it wait.

The box shows the queue with three sessions on the table of 1,000,000 rows:

1. Session A opens a transaction, reads `payouts`, and stays in the transaction for 8 seconds.
2. Session B runs `ADD COLUMN amount_minor bigint` one second later. It waits for A.
3. Session C runs `SELECT amount FROM payouts WHERE id = 42` one second after B. It waits for B, not only for A.

On the test Mac, `pg_stat_activity` showed B and C with the wait type `Lock`. In three runs, the `ALTER` took 7.00 to 7.02 seconds, and the `SELECT` took 6.01 to 6.06 seconds. Both waited until A ended. Without A, the same kind of `ALTER` took less than 1 ms.

A plain read waits behind the `ALTER` because PostgreSQL gives locks in order. The read needs only a weak lock, and A holds only a weak lock too. But B asked first for the strong lock.

With `SET lock_timeout = '2s'`, the `ALTER` failed after 2.00 seconds with `canceling statement due to lock timeout`, in each of the three runs. The reads behind it went on. The migration can then retry later.

The method has a cost. A change that was one file is now several releases and a backfill that can run for hours. The team must know what each version touches. The database does not enforce the order.

Next action: run the box in three terminals, and read the `wait` column while B and C hang."""

SEQ4 = lambda wide: sequence(
    "Sequence of three sessions on payouts: session A reads in an open transaction. Session B asks for the ACCESS "
    "EXCLUSIVE lock for ALTER TABLE and waits. Session C asks to read and waits behind B. A commits at 8 seconds. "
    "Then B runs, and C reads after it.",
    [(("Session A", "A"), "sky"), (("B: ALTER", "B"), "peach"), (("C: SELECT", "C"), "sky"),
     ("payouts", "lilac")],
    [("call", 0, 3, ("BEGIN; SELECT count(*)", "read")),
     ("call", 1, 3, ("ADD COLUMN, waits", "ALTER waits")),
     ("call*", 2, 3, ("SELECT, waits behind B", "waits behind B")),
     ("call", 0, 3, ("COMMIT, at 8 s", "COMMIT, 8 s")),
     ("reply", 3, 1, ("ALTER done, 7.0 s", "7.0 s")),
     ("reply", 3, 2, ("row 42, 6.0 s", "6.0 s"))], wide=wide)
FIG4 = figure(
    "A read that needs no strong lock still waits behind an ALTER that waits",
    "Three sessions on one table, from the top to the bottom, with the measured times.",
    SEQ4(True), SEQ4(False),
    "The box on the test Mac, PostgreSQL 18.7, three runs: ALTER 7.00 to 7.02 s, SELECT 6.01 to 6.06 s.")

TRY4_A = "BEGIN; SELECT count(*) FROM payouts; SELECT pg_sleep(8); COMMIT;"
TRY4 = psql("three psql sessions, then a fourth", f"""
-- A, in terminal 1:
{TRY4_A}
-- B, in terminal 2, within 8 seconds:
\\timing on
ALTER TABLE payouts ADD COLUMN amount_minor bigint;
-- C, in terminal 3, while B waits:
\\timing on
SELECT amount FROM payouts WHERE id = 42;
-- in terminal 4, while B and C wait:
SELECT pid, state, wait_event_type AS wait, left(query, 50) AS query
FROM pg_stat_activity
WHERE datname = 'sfz' AND pid <> pg_backend_pid()
ORDER BY backend_start;
""")

# ------------------------------------------------------------------ the record
L = {
 "id": "enc-03",
 "format": 2,
 "title": "Data outlives code: rolling upgrades and migrations",
 "minutes": 55,
 "goal": "Change a table and a document under two running versions of your code with no lost field, no error and no blocked read.",
 "before": [
  {"id": "enc-02", "idea": "Forward compatible means old code reads new data, and protobuf-java keeps a field that it does not know."},
  {"id": "sql-10", "idea": "Flyway runs the SQL files of a migration in the order of their version numbers."}
 ],
 "warmup": {
  "q": "A shop sets a new setting on v2. Then 5 status updates go to random instances, and 90% of the fleet runs v2. The v1 code reads the full document into its class and writes it back. What share of the new settings is lost?",
  "options": ["About 10%", "About 41%", "About 90%", "None, because v2 wrote it"],
  "answer": 1,
  "why": "The setting stays only if all 5 updates go to v2: 0.9^5 is about 59%. `RolloutDemo` lost 41.2% of 1,000 settings on the test Mac."
 },
 "sections": [
  {"h": "Data outlives code, and an update runs two versions at once", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: ALTER TABLE, Notes", "url": PG_ALTER, "kind": "docs"}],
   "try": {"title": "Add a column to a million rows, two times", "minutes": 5,
    "steps": ["From the `labs` folder, start PostgreSQL 18: `docker compose -f env/postgres.yml up -d --wait`.",
              f"Open psql: `{PSQL}`.",
              "Guess if the `clock_timestamp()` default changes the file number. Then run the box.",
              "Keep the table: the boxes of parts 3 and 5 use it."],
    "code": TRY0,
    "expect": "```text\n file  | size\n-------+-------\n 17602 | 56 MB\nTime: 0.642 ms\n 17602\nTime: 525.429 ms\n 17611 | 65 MB\n```\n\nOne run on the test Mac. Your file numbers are different. The constant default kept the file. The volatile default wrote a new file of 65 MB. Three runs gave 0.4 to 0.6 ms and 525 to 534 ms."}},
  {"h": "Old code that saves a record back deletes what it does not know", "body": S1, "figure": FIG1,
   "try": {"title": "Measure the loss against the rollout share", "minutes": 3,
    "steps": ["Read `RolloutDemo.kt`: 1,000 shops, a language on v2, then 5 updates on random instances.",
              "Write the loss of the data-class code at 50%, 90% and 99% of v2.",
              "Run the demo from the `labs` folder with the command of the box."],
    "code": kt(ROLLOUT_DEMO, "sfz.enc.l03.demo.RolloutDemoKt"),
    "expect": "```text\nv2 share   lost, data class   lost, tree   1 - p^5\n     10%              100.0%          0.0%    100.0%\n     50%               96.5%          0.0%     96.9%\n     90%               41.2%          0.0%     41.0%\n     99%                4.9%          0.0%      4.9%\n    100%                0.0%          0.0%      0.0%\n```\n\nThe data-class code follows 1 - p^5. The tree code lost nothing."}},
  {"h": "Knight Capital: one server on old code, one flag with a new meaning", "body": S2, "figure": FIG2,
   "refs": [{"title": "SEC order on Knight Capital Americas LLC (Release 34-70694)", "url": SEC, "kind": "read"}],
   "try": {"title": "Change the meaning of a column in place, then let v1 write", "minutes": 2,
    "steps": ["In the psql prompt of part 1, read the box. The `ALTER` is the migration of v2.",
              "Write the two amounts that you expect.",
              "Run the box."],
    "code": TRY2,
    "expect": "```text\n id | amount\n----+--------\n  1 |   4000\n  2 |     40\n```\n\nThe two refunds were 40 euros. Row 2 now reads as 40 cents, and each statement passed."}},
  {"h": "Change the schema in phases: expand, migrate, contract", "body": S3, "figure": FIG3,
   "refs": [{"title": "Stripe: Online migrations at scale", "url": STRIPE, "kind": "read"},
            {"title": "PostgreSQL 18: ALTER TABLE", "url": PG_ALTER, "kind": "docs"}]},
  {"h": "An instant ALTER can still stop each read", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: ALTER TABLE, lock levels", "url": PG_ALTER, "kind": "docs"}],
   "try": {"title": "Watch an instant ALTER block a read", "minutes": 5,
    "steps": [f"Open four terminals in the `labs` folder, and run `{PSQL}` in each one.",
              "Run A in terminal 1, then B in terminal 2, then C in terminal 3, within 8 seconds.",
              "In terminal 4, run the last query while B and C hang.",
              "Then run `SET lock_timeout = '2s';` and `ALTER TABLE payouts ADD COLUMN fee_minor bigint;` in B while A runs again."],
    "code": TRY4,
    "expect": "```text\n pid | state  |  wait   |                       query\n-----+--------+---------+----------------------------------------------------\n 273 | active | Timeout | SELECT pg_sleep(8);\n 282 | active | Lock    | ALTER TABLE payouts ADD COLUMN amount_minor bigint\n 297 | active | Lock    | SELECT amount FROM payouts WHERE id = 42;\n```\n\nB printed `Time: 7017.145 ms` and C printed `Time: 6060.156 ms`: both waited for A. With the timeout, B printed `ERROR:  canceling statement due to lock timeout` after 2002 ms. When you are done, run `DROP TABLE payouts, refunds;` and `docker compose -f env/postgres.yml down`."}}
 ],
 "analogy": "A town replaces an old bridge. It does not blow up the old bridge on a Monday and hope that each driver reads the news. It builds the new bridge next to it and moves the traffic lane by lane. It takes the old bridge down when nobody uses it. The old bridge is the column `amount`, the new one is `amount_minor`, and the drivers are the instances, some with an old map. The picture breaks on the values: a bridge carries cars and keeps none, but a column holds values, so the backfill must copy them across.",
 "in_your_world": "You meet this in each release of a service with more than one instance, and in each Flyway or Liquibase migration. Before a migration ships, ask which running version reads or writes each column that it changes. Search for code that reads a full JSON document into a class and writes it back. Set `lock_timeout` in each migration on a busy table, and ship each drop one release after the code stops using the column.",
 "mistake": "The usual mistake is to put the contract step in the same release as the code that stops using the column. Flyway runs `DROP COLUMN amount` when the first v4 instance starts, while the other instances still run v3 and write `amount`. Each of their writes fails with SQLSTATE 42703 until the rollout ends, and a rollback to v3 is no longer possible. Ship the drop one release later.",
 "worked": {
  "title": "Write the payouts migration as Flyway files",
  "steps": [
   {"say": "Release 2 ships the expand migration with the code that writes the two columns. `SET LOCAL` limits the timeout to the transaction of the migration, so a long transaction on `payouts` makes the migration fail and retry.", "lang": "sql",
    "code": "-- V3__payouts_expand.sql\nSET LOCAL lock_timeout = '5s';\nALTER TABLE payouts ADD COLUMN amount_minor bigint;"},
   {"say": "The backfill is a job, not a migration. Each batch is its own transaction, and its `WHERE` finds the rows that are still wrong, so a restart goes on where it stopped.", "lang": "sql",
    "code": "UPDATE payouts SET amount_minor = round(amount * 100)::bigint\nWHERE id IN (SELECT id FROM payouts\n             WHERE amount_minor IS DISTINCT FROM round(amount * 100)::bigint\n             ORDER BY id LIMIT 5000);"},
   {"say": "Release 4 switches the writes. The NOT NULL rule goes in as `NOT VALID`, and a second file validates the old rows under the weaker lock.", "lang": "sql",
    "code": "-- V5__payouts_switch_writes.sql\nSET LOCAL lock_timeout = '5s';\nALTER TABLE payouts ALTER COLUMN amount DROP NOT NULL;\nALTER TABLE payouts ADD CONSTRAINT payouts_amount_minor_not_null NOT NULL amount_minor NOT VALID;\n\n-- V6__payouts_validate.sql\nALTER TABLE payouts VALIDATE CONSTRAINT payouts_amount_minor_not_null;"},
   {"say": "Release 5, one release after v4 is on each instance, contracts. On the test Mac, each `ALTER` and the `UPDATE` of these steps ran on PostgreSQL 18.7 with no error.", "lang": "sql",
    "code": "-- V7__payouts_contract.sql\nSET LOCAL lock_timeout = '5s';\nALTER TABLE payouts DROP COLUMN amount;"}
  ]
 },
 "lab": {
  "title": "Measure field loss in a rolling upgrade, then migrate a live table with expand and contract",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/enc/l03/FieldLoss.kt", f"{lab}/main/kotlin/sfz/enc/l03/Payouts.kt"],
  "run": "./gradlew :flow:test --tests 'sfz.enc.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 12 failed. Testcontainers starts `postgres:18`.",
   "In `FieldLoss.kt`, write `PreservingCodec`: read an `ObjectNode`, put the status, and write it back.",
   "Write `RollingUpgrade.lossRate`. The six tests of `FieldLossTest` then pass, also the `1 - p^5` curve.",
   "In `Payouts.kt`, write `Migration.expand`, `PayoutsV2.save`, `Migration.backfillBatch` and `Migration.contract`.",
   "Run the tests until all 12 pass. `ExpandContractTest` runs each rollout as 400 requests on two versions."
  ],
  "hints": [
   "`mapper.readTree(stored) as ObjectNode` gives a tree that you can change, and `put(\"status\", newStatus)` returns the same node.",
   "Make the `Random` calls in the same order in each run, or the seed does not repeat.",
   "The backfill also fixes wrong rows: `amount_minor IS DISTINCT FROM round(amount * 100)::bigint` is true for NULL and for wrong values."
  ],
  "done_when": "All 12 tests in `FieldLossTest` and `ExpandContractTest` pass."
 },
 "drill": {
  "title": "Write the preserving update from memory",
  "minutes": 3,
  "prompt": "Close the lab. Write `touch(stored: String, newStatus: String): String` so that it changes only `status` and keeps each other field of the JSON. Then check: does your code name the class `CustomerV1` anywhere?",
  "answer": kt(FIELDLOSS_SOLUTION)
 },
 "recap": [
  "Rows keep the shape that wrote them, and a rolling upgrade runs two versions over them, so each change needs backward and forward compatibility.",
  "Old code that reads a full record into its class and writes it back erases new fields, so change only the fields that you own.",
  "A reused flag or a column with a new meaning gives old code the old meaning with no error, as at Knight Capital.",
  "Expand, dual write, backfill, switch and contract change a column with each step safe for the versions next to it.",
  "Each `ALTER TABLE` takes a strong lock that queues behind open transactions and blocks reads, so set `lock_timeout` and retry."
 ],
 "quiz": [
  {"q": "A v2 instance writes the setting `preferredLanguage`. A v1 instance then reads the document into a data class with unknown fields ignored, changes the status and writes it. What is in the database?",
   "options": ["The document with the new status and the language", "An error, because v1 does not know the field", "The document with the new status and no language", "The old document, because v1 fails"],
   "answer": 2,
   "why": "The class has no place for the language, so the write leaves it out, with no error. `RolloutDemo` lost 41.2% of the languages at 90% v2. A tree update keeps them."},
  {"q": "Why must the backfill of `amount_minor` wait until the last v1 instance stops?",
   "options": ["v1 cannot read a table with a new column", "v1 can change `amount` and leave `amount_minor` with the old value", "The backfill needs an exclusive lock that v1 holds", "v2 cannot write while the backfill runs"],
   "answer": 1,
   "why": "v1 knows only `amount`. A row that v2 wrote with the two columns can change in v1, and its `amount_minor` is then stale. The lab test shows these stale rows and the shadow read that finds them."},
  {"q": "A migration runs `ALTER TABLE payouts ADD COLUMN note text`, which takes less than 1 ms alone. A report holds a transaction open on `payouts`. What occurs to new reads of `payouts`?",
   "options": ["They run, because a read needs no strong lock", "They wait behind the ALTER, which waits for the report", "They fail with a lock timeout at once", "They read the table without the new column"],
   "answer": 1,
   "why": "The ALTER waits for its ACCESS EXCLUSIVE lock, and PostgreSQL gives locks in order, so each new read waits behind it. On the test Mac a `SELECT` waited 6.0 seconds. Set `lock_timeout`."},
  {"q": "What did the eighth server of Knight Capital have in common with a reused Protobuf field number?",
   "options": ["It used a different wire format", "Old code read the same bits with the old meaning, and no error came", "The server rejected the new orders", "The flag was too large for the old code"],
   "answer": 1,
   "why": "The flag once switched on Power Peg. The new code gave it the meaning RLP, but the eighth server still ran Power Peg. The SEC order says that it sent child orders without end."},
  {"q": "The lesson on schemas that evolve showed that protobuf-java keeps unknown fields. Which v1 update of a v2 Protobuf record keeps the new field?",
   "options": ["Only an update that names each field", "A parse, a change and a write with the normal parser", "No update, because Protobuf drops new fields", "Only an update through `DiscardUnknownFieldsParser`"],
   "answer": 1,
   "why": "The normal parser keeps field 6 as an unknown field and writes it back: the v2 reader read 87. `DiscardUnknownFieldsParser` dropped it and gave 0. A JSON data class acts like the discarding parser.",
   "from": "enc-02"}
 ],
 "terms": [
  {"term": "Rolling upgrade", "plain": "An upgrade that replaces instances one at a time, so two versions run together for a time."},
  {"term": "Mixed-version fleet", "plain": "Instances of different versions that run at the same time over the same data."},
  {"term": "Expand and contract", "plain": "A change of a schema in steps: add the new shape, move readers and writers, then remove the old shape."},
  {"term": "Backfill", "plain": "A job that copies old values into the new shape, in small batches."},
  {"term": "Shadow read", "plain": "A read of the old and the new place that counts each difference before the new place is trusted."},
  {"term": "lock_timeout", "plain": "A PostgreSQL setting: a statement that waits longer than this for a lock fails."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to ship one migration that renames `amount` to `amount_minor` and multiplies it by 100, with the release that uses the new name. Explain what breaks, and what you do.",
  "answer": "During the rollout, the old instances still write and read `amount`. After the rename, each of their statements fails with SQLSTATE 42703 until the rollout ends, and a rollback breaks too. I expand first with a new column, let v2 write the two columns, backfill after the last v1 stops, switch reads and writes, and drop `amount` one release later. Each migration sets `lock_timeout`."
 },
 "deeper": {
  "minutes": 10,
  "body": "The Stripe post describes how Stripe found the records to move and compared millions of reads with Scientist before it trusted the new path.\n\nThe PostgreSQL 18 page on `ALTER TABLE` lists the lock of each subcommand. A few subcommands take a weaker lock than `ACCESS EXCLUSIVE`, for example `VALIDATE CONSTRAINT`.\n\nThe SEC order on Knight Capital also lists the controls that the firm did not have. It had no written procedure for a second check of a deployment, and none for an incident."
 },
 "sources": [
  {"title": "SEC order on Knight Capital Americas LLC (Release 34-70694)", "url": SEC},
  {"title": "Stripe: Online migrations at scale", "url": STRIPE},
  {"title": "PostgreSQL 18: ALTER TABLE", "url": PG_ALTER}
 ]
}
# the stage: the lesson in five steps, at the top of the page (brief/gen/enc03_stage.py)
from enc03_stage import STAGE
L["stage"] = STAGE
dest = ROOT / "content/lessons/enc-03.json"
dest.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(dest)
