"""Lesson sql-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/sql10.py

The running example: the payments app of the course database `course` (labs/env/postgres.yml, PostgreSQL 18.7), seen
from a Kotlin program through pgJDBC 42.7.14, HikariCP 7.1.0 and Flyway 13.12.1, the versions of labs/build.gradle.kts
and labs/sql/build.gradle.kts. Each number and each output in the text comes from a demo or a test run on the test Mac
(Apple M2 Max) or from a source that the text names. The runs are listed in brief/retrofit/sql-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/sql/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :sql:demo -Pmain={main}"


def kt(path, main=None):
    """A Kotlin file of the lab, read from disk. main: the class to run with the demo task."""
    c = {"lang": "kotlin", "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/sql/l10/demo"
UP = "docker compose -f env/postgres.yml up -d --wait"
PSQL = "docker compose -f env/postgres.yml exec db psql -U sfz -d course"
PG = "https://www.postgresql.org/docs/18/"
HIKARI = "https://github.com/brettwooldridge/HikariCP"
PGJDBC = "https://jdbc.postgresql.org/documentation/"
START = f"From the `labs` folder, start PostgreSQL 18: `{UP}`. The demos connect to `localhost:5432`."

# ------------------------------------------------------------------ part 1
S0 = """Open a connection once and keep it, because a new connection costs about 35 small queries. Then count round trips, because each statement waits for one.

A Kotlin program talks to PostgreSQL through JDBC, the standard database API of the JVM, and a driver: pgJDBC. `DriverManager.getConnection(...)` opens one TCP connection, logs in, and makes PostgreSQL start one server process for this connection only. The demo opened ten connections and got ten process ids, one after the other.

On the test Mac (PostgreSQL 18.7 in Docker), three runs of `ConnectionCost` gave:

- Open a connection: median 4.6 to 5.5 ms, with 5 round trips each.
- `SELECT 1` on an open connection: median 0.12 to 0.15 ms, 1 round trip each.

So one query on an open connection was 31 to 44 times cheaper than a new connection. The work of the database for `SELECT 1` is close to nothing. Nearly all of the 0.14 ms is the trip: the driver writes the statement, then the thread blocks until the answer comes back. That send and wait is a round trip. For small statements, the number of round trips decides the time.

Two defaults come with each pgJDBC connection:

1. Autocommit is on. Each statement is its own transaction. Set `conn.autoCommit = false` to group statements until `commit()`.
2. The driver reads the full result before `next()` returns the first row. For 1,000,000 rows, the demo held 122 MB of heap at the first row, in 1 round trip. With autocommit off and `ps.fetchSize = 10_000`, the driver used a cursor: 1 MB at the first row, and 101 round trips.

The pgJDBC docs list the rules for the cursor: autocommit off, a forward-only result, one statement, and a fetch size above 0. If one rule fails, the driver silently reads the full result again. Use the cursor for exports and jobs that read a big table, not for a page of 20 rows.

Next action: run the demo, and divide the connect time by the query time."""

FIG0 = figure("A new connection costs about 35 queries on an open one",
              "Median time of each action in one run of `ConnectionCost` on the test Mac, in milliseconds.",
              bars([("Open a connection", 4.773, "4.773 ms", "acc"), ("SELECT 1, open connection", 0.142, "0.142 ms", "sky"),
                    ("Borrow from a pool", 0.001, "0.001 ms", "butter")], 4.773,
                   "Bar chart: opening a connection took 4.773 ms, a SELECT 1 on an open connection 0.142 ms, and a "
                   "borrow from a pool 0.001 ms.", 0),
              bars([("Open a connection", 4.773, "4.773 ms", "acc"), ("SELECT 1, open", 0.142, "0.142 ms", "sky"),
                    ("Borrow from a pool", 0.001, "0.001 ms", "butter")], 4.773,
                   "Bar chart: open a connection 4.773 ms, SELECT 1 0.142 ms, borrow from a pool 0.001 ms.", 0, wide=False),
              "Run 3 of 3. The times change with the load of the computer; the 5 round trips of a connect do not.")

# ------------------------------------------------------------------ part 2
S1 = """Share a few open connections through a pool, and keep the pool small. A request borrows a connection, runs its statements, and gives it back.

HikariCP is the usual pool on the JVM. `dataSource.connection` hands out an idle connection: the demo measured 0.001 ms for a borrow. `close()` on a borrowed connection does not close it. It gives the connection back, still logged in. When all connections are out, the next borrower waits for `connectionTimeout`, then gets an `SQLException`. The HikariCP docs give the defaults: 10 connections, and a wait of 30 seconds.

`PoolWait` sends ten requests at once to a pool of 4, and each request holds its connection for a query of 300 ms. On the test Mac, the requests came in three waves: 4 waited 2 ms, 4 waited 321 ms, 2 waited 624 ms. All ten were done after 954 ms.

How many connections? The database has a few cores, and a busy connection needs a core. With more busy connections than cores, the processes take turns and fight over memory and locks, so each query gets slower.

The HikariCP guide "About Pool Sizing" starts from `connections = ((core_count * 2) + effective_spindle_count)`. It reports a test where a drop from 2048 connections to 96 took the response time from about 100 ms to about 2 ms. Its rule: "You want a small pool, saturated with threads waiting for connections." The number is for the full database. Twelve copies of a service with a pool of 20 each put 240 connections on one server. The server of the lab accepts 100 (`max_connections`).

The failure to look for is a leak: code that borrows and never calls `close()`, frequently on an error path. The second half of the demo leaks all 4 connections. The next borrower waited 1009 ms and failed with `Connection is not available, request timed out after 1004ms (total=4, active=4, idle=0, waiting=0)`. Two seconds later, `leakDetectionThreshold` printed the line that borrowed: `PoolWait.kt:49`. Borrow inside `use { }`, which closes on each path.

Next action: run `PoolWait`, and predict the wait of the last request first."""


def fig1(wide):
    return sequence(
        "Sequence with three parties: a request asks the pool for a connection, gets an idle one, runs a query on "
        "PostgreSQL, and gives the connection back with close. Later four connections leak, and the next request "
        "waits for connectionTimeout and gets a timeout.",
        [("Request", "sky"), (("Pool of 4", "Pool"), "butter"), ("PostgreSQL", "lilac")],
        [("call", 0, 1, "getConnection()"), ("reply", 1, 0, ("idle connection", "idle conn")),
         ("call", 0, 2, ("SELECT pg_sleep(0.3)", "query")), ("reply", 2, 0, "result"),
         ("call", 0, 1, ("close(): give it back", "close()")),
         ("note", 1, ("4 leaked, 0 idle", "0 idle"), "stone"),
         ("call", 0, 1, "getConnection()"), ("reply*", 1, 0, ("timeout after 1 s", "timeout"))], wide=wide)


FIG1 = figure(
    "A borrow takes an idle connection, and a drained pool times out",
    "One request that borrows and gives back, then a request after a leak, from the top to the bottom.",
    fig1(True), fig1(False),
    "The order of `PoolWait` on the test Mac, with `connectionTimeout = 1_000`. The query never reaches PostgreSQL after the leak.")

# ------------------------------------------------------------------ part 3
S2 = """Send each value as a parameter of a `PreparedStatement`, never inside the SQL text. Then no value can change the SQL.

The quick way to look up a shop by name pastes the name into the text: `"SELECT ... WHERE name = '$name'"`. The name `Mama's Kitchen` breaks it: the apostrophe ends the string early, and the SQL is no longer valid. The name `' OR '1'='1` is worse. The `Injection` demo pasted it, and the WHERE clause became `name = '' OR '1'='1'`, which is true for each row. It returned all 8 shops. That is SQL injection: text from outside that the database reads as SQL.

With `?`, pgJDBC sends the SQL with a numbered placeholder (`name = $1`), and it sends the value in a separate message. The database parses the SQL before it gets the value, so the value can only be compared or stored. The same lookup with `ps.setString(1, name)` returned 0 rows. The lab test stores a name that holds a full `UPDATE` statement, and the name is stored character for character.

```kotlin
conn.prepareStatement("SELECT merchant_id, name FROM merchants WHERE name = ?").use { ps ->
    ps.setString(1, name)                  // a value, never SQL
    ps.executeQuery().use { rs -> /* ... */ }
}
```

A placeholder holds a value only. A table name, a column name or a sort order cannot be a `?`. Choose those from a fixed list in your code.

The split also saves work. The pgJDBC docs say that from the fifth run of one `PreparedStatement` (`prepareThreshold`, 5 by default), the driver uses a server-side prepared statement. In the demo, `pg_prepared_statements` was empty for runs 1 to 4, and it listed `S_1` from run 5. It belongs to the connection, so a pool that keeps connections open keeps it too.

For the id of a new row, name the column: `conn.prepareStatement(sql, arrayOf("merchant_id"))`, then read `ps.generatedKeys`. In the demo, that gave back the id only. The flag `Statement.RETURN_GENERATED_KEYS` gave back each column of the new row: `merchant_id, name, mcc, country_code, onboarded_at`.

Next action: run `Injection`, and predict the two row counts first."""


def inj(pasted):
    def draw(s, x, y):
        if pasted:
            s.card(x + 10, y, 300, 40, "WHERE name = '' OR '1'='1'", "sky", "code")
            s.text(x + 160, y + 64, "the value became SQL", "cap sm mute")
            s.line(x + 160, y + 72, x + 160, y + 92, "ln", True)
            s.card(x + 90, y + 98, 140, 40, "8 rows", "acc")
        else:
            s.card(x + 10, y, 140, 40, "name = $1", "sky", "code")
            s.card(x + 170, y, 140, 40, "$1: the value", "peach")
            s.text(x + 160, y + 64, "parsed before the value", "cap sm mute")
            s.line(x + 160, y + 72, x + 160, y + 92, "ln", True)
            s.card(x + 90, y + 98, 140, 40, "0 rows", "mint")
    return draw


L2 = ("Two versions of one lookup with the name ' OR '1'='1. Pasted into the text, the WHERE clause becomes "
      "name = '' OR '1'='1' and returns 8 rows. As a parameter, the SQL says name = $1, the value goes in a separate "
      "message, and the lookup returns 0 rows.")
FIG2 = figure(
    "Pasted, the name rewrites the WHERE clause; as a parameter, it stays a name",
    "The same lookup in two versions. The bottom card is the number of rows that came back.",
    compare(L2, 140, ("Pasted into the SQL", inj(True)), ("Sent as a parameter", inj(False))),
    compare(L2, 140, ("Pasted into the SQL", inj(True)), ("Sent as a parameter", inj(False)), wide=False),
    "Run of `Injection` on the test Mac: 8 rows pasted, 0 rows as a parameter.")

# ------------------------------------------------------------------ part 4
S3 = """Queue the rows with `addBatch()` and send them with one `executeBatch()`. Then 2,000 inserts cost 9 round trips, not 2,000.

The `Batching` demo inserts the same 2,000 rows four ways. Three runs on the test Mac gave the same counts:

| Way | Round trips | Statements | Time |
|---|---|---|---|
| `executeUpdate` in a loop, autocommit | 2,000 | 2,000 | 317 to 331 ms |
| The same loop, one transaction | 2,001 | 2,000 | 294 to 367 ms |
| `addBatch`, one `executeBatch` | 9 | 2,000 | 13 to 16 ms |
| The batch with `reWriteBatchedInserts=true` | 2 | 6 | 11 to 13 ms |

The loop sends one INSERT and waits for its answer before it sends the next one. One transaction did not help, because the 2,000 waits stayed (the extra round trip is the COMMIT).

With a batch, the driver writes the INSERTs onto the connection one after the other, with no wait. It reads the answers only when its buffer fills. So the database still ran 2,000 statements, and the program waited 9 times. The wait was the cost, so the time fell from about 320 ms to about 14 ms.

With `reWriteBatchedInserts=true` in the connection settings, pgJDBC also rewrites the batch into INSERTs of many rows each: 6 statements in 2 round trips. The pgJDBC docs claim a speed-up of 2 to 3 times for this setting. On the test Mac, it was small, because the round trips were already few.

With the rewrite on, `executeBatch()` returns `Statement.SUCCESS_NO_INFO` (-2) for each row in place of 1. Code that adds up the counts must count each -2 as one row. The lab test checks that count.

For a bulk load of millions of rows, `COPY` through pgJDBC's `CopyManager` sends all the rows as one statement. A batch suits what one request of an application writes.

The times change with the load of the computer. The round trips and the statements do not.

Next action: run `Batching`, and predict the round trips of each line first."""


def fig3(wide):
    return sequence(
        "Sequence with two parties: the driver writes INSERT 1, INSERT 2 and more INSERTs to PostgreSQL with no wait. "
        "Then PostgreSQL sends back the results so far. The driver repeats this, and 2,000 rows take 9 round trips.",
        [(("Driver (pgJDBC)", "Driver"), "sky"), ("PostgreSQL", "lilac")],
        [("call", 0, 1, "INSERT row 1"), ("call", 0, 1, "INSERT row 2"),
         ("call", 0, 1, ("more INSERTs, no wait", "more, no wait")),
         ("reply", 1, 0, ("the results so far", "results")),
         ("call", 0, 1, ("the next INSERTs", "next INSERTs")), ("reply", 1, 0, "results"),
         ("note", 0, ("9 round trips for 2,000 rows", "9 round trips"), "acc")], wide=wide)


FIG3 = figure(
    "A batch writes the INSERTs with no wait, and reads the answers later",
    "The messages of one `executeBatch()` of 2,000 rows, from the top to the bottom.",
    fig3(True), fig3(False),
    "Round trips counted by the counting socket of the demo (`Db.kt`), the same in three runs on the test Mac.")

# ------------------------------------------------------------------ part 5
S4 = """A list page that sends one query for each row needs the loop in the database. Write one query with `LEFT JOIN LATERAL`, or two with `= ANY (?)`.

An object-relational mapper (ORM), such as Hibernate or Exposed, maps a class to a table and a field to a column. A field such as `merchant.latestPayment` maps to rows of another table. A lazy ORM reads it with one more query the first time the code touches the field. Code walks objects one at a time, and SQL answers sets of rows, so a loop over objects becomes a loop of queries.

That is the N+1 pattern: one query for the list, then one query for each row. The shop dashboard of the lab loads the 8 shops, then the latest succeeded payment of each shop. In the `Batching` demo, it cost 9 round trips and 9 statements. Each query was fast, so no single query looked slow. `pg_stat_statements` shows the pattern: one statement with a high `calls` count and a tiny mean time.

The fix runs the per-shop query inside the database:

```sql
SELECT m.merchant_id, m.name, p.payment_id, p.amount_minor, p.created_at
FROM merchants m
LEFT JOIN LATERAL (
    SELECT payment_id, amount_minor, created_at FROM payments
    WHERE merchant_id = m.merchant_id AND status = 'succeeded'
    ORDER BY created_at DESC, payment_id DESC
    LIMIT 1
) p ON true
ORDER BY m.merchant_id;
```

The demo ran it in 1 round trip and 1 statement. `LEFT ... ON true` keeps the two shops with no payment, with NULL in the payment columns. The other fix is two queries: the shops, then the payments of all of them with `WHERE merchant_id = ANY (?)`, bound to an array of ids. That is what the batch fetch of an ORM sends. In the two fixes, the number of round trips stays the same when the shops grow. The lab test adds 40 shops and checks that the dashboard stays at two round trips or fewer.

One detail of JDBC: `rs.getLong` returns 0 for NULL. Call `rs.wasNull()` after it, or a shop with no payment shows payment 0.

Next action: read the dashboard lines of the `Batching` output, and count the queries of the N+1 version."""


def nplus(n1):
    def draw(s, x, y):
        s.card(x + 10, y + 6, 90, 96, "App", "sky")
        s.card(x + 220, y + 6, 90, 96, "Database", "lilac")
        if n1:
            for k in range(4):
                s.line(x + 104, y + 18 + k * 24, x + 212, y + 18 + k * 24, "ln", True)
            s.card(x + 90, y + 116, 140, 34, "9 queries", "acc")
        else:
            s.line(x + 104, y + 54, x + 212, y + 54, "ln", True)
            s.card(x + 90, y + 116, 140, 34, "1 query", "mint")
    return draw


L4 = ("Two versions of the shop dashboard. In the N+1 version, the app sends one query for the shops and one for each "
      "of the 8 shops: 9 queries. In the LATERAL version, the app sends 1 query.")
FIG4 = figure(
    "The N+1 dashboard sends 9 queries, and the LATERAL version sends 1",
    "The same dashboard of 8 shops in two versions. Each arrow is a query, and the card is the count.",
    compare(L4, 150, ("N+1: list, then one each", nplus(True)), ("One query, LATERAL", nplus(False))),
    compare(L4, 150, ("N+1: list, then one each", nplus(True)), ("One query, LATERAL", nplus(False)), wide=False),
    "Counts from `Batching` on the test Mac: 9 round trips and 9 statements, then 1 and 1. The N+1 count grows with the shops.")

# ------------------------------------------------------------------ part 6
S5 = """Change a table with numbered migration files that a tool runs one time on each database. Never edit a file that ran, and test each change on a table that has rows.

Flyway reads SQL files named by version, such as `V1__create_payouts.sql` and `V2__payout_status.sql`. It keeps its own table, `flyway_schema_history`, with one row for each applied version. A row holds the version, the file name, a checksum of the file and a success flag. `migrate()` compares the folder with the table and runs the files that the table does not list, in version order. The Flyway docs say that it wraps each migration script in its own transaction by default.

The `Migrate` demo shows the cycle on the test Mac:

1. The first run applied 2 migrations: `schema now at version 2`.
2. The second run applied 0. A database that is up to date gets nothing.
3. A comment line added to the applied `V2__add_paid_at.sql` stopped the next run: `Migration checksum mismatch for migration version 2`, with -949189634 in the database and 1009587736 on disk.
4. With the line removed, the checksums matched again.

So fix forward with a V3. The databases ran the old text, and Flyway refuses a history that does not match the files.

PostgreSQL runs DDL inside a transaction, so a migration that fails leaves nothing behind. In psql on the test Mac, a transaction made an index and then failed on `ADD COLUMN status text NOT NULL`, with `column "status" of relation "payouts" contains null values`. After the error, `\\d payouts` showed no index and no column.

That error is the trap of the lab. `ADD COLUMN status text NOT NULL` works on the empty table of each test run, and it fails on a real table with rows. With `DEFAULT 'pending'`, the same statement filled the two old rows with `pending`. Test a migration on a table that has rows.

A change while the service runs has one more rule. During a rollout, the old and the new version of the code run together on the new schema. So a rename goes in steps, each safe for the two versions. The lesson "Data outlives code: rolling upgrades and migrations" builds those steps.

Next action: run `Migrate` two times, then edit V2 and run it again."""

FIG5 = figure(
    "migrate checks each applied file before it runs a new one",
    "The steps of one `migrate()` call, from left to right.",
    flow("Flow in four stages: read the migration folder; validate the checksums of the applied files, where an edited "
         "file stops the run; run each pending file in its own transaction; record a row in the history table.",
         [("read folder", "V1, V2 files", "sky"), ("validate", "checksums", "acc"),
          ("run pending", "own transaction", "mint"), ("record", "history row", "lilac")]),
    flow("Flow in four stages: read the folder, validate the checksums, run each pending file in its own transaction, "
         "record a history row.",
         [("read folder", "V1, V2 files", "sky"), ("validate", "an edited file stops here", "acc"),
          ("run pending", "each in its own transaction", "mint"), ("record", "a row in flyway_schema_history", "lilac")],
         wide=False),
    "From the runs of `Migrate` on the test Mac and the Flyway docs. The third run stopped at the second stage.")

# ------------------------------------------------------------------ the record
L = {
 "id": "sql-10",
 "format": 2,
 "title": "SQL from the JVM: JDBC, pools, batching and migrations",
 "minutes": 65,
 "goal": "By the end, you can say what a connection and a round trip cost. You can size a pool, find a leak, and keep values out of the SQL. You can also cut 2,000 round trips to 9, remove an N+1 query, and change a table with a migration.",
 "before": [
  {"id": "found-02", "idea": "The time of a request is the sum of its waits, and the tail of the waits is what users feel."},
  {"id": "sql-08", "idea": "`LEFT JOIN LATERAL ... LIMIT 1` returns the top row of each group in one query."}
 ],
 "warmup": {
  "q": "A Kotlin loop inserts 2,000 payments with `executeUpdate()`, one row per call, inside one transaction. The database is in Docker on the same laptop. How many round trips does the loop make?",
  "options": ["1, because one transaction sends one message", "9, because the driver groups the rows",
              "About 2,000, one for each row", "About 4,000, a send and a commit for each row"],
  "answer": 2,
  "why": "On the test Mac, the counting socket of the demo saw 2,001: one for each INSERT, and one for the COMMIT. The driver sends one INSERT and waits for the answer before it sends the next one. With `addBatch` and one `executeBatch`, the same rows took 9 round trips."
 },
 "sections": [
  {"h": "A connection costs a login, and each statement a round trip", "body": S0, "figure": FIG0,
   "refs": [{"title": "pgJDBC: Getting results based on a cursor", "url": PGJDBC + "query/", "kind": "docs"},
            {"title": "PostgreSQL 18: How connections are established", "url": PG + "connect-estab.html", "kind": "docs"}],
   "try": {"title": "What a connection costs, and what a query costs", "minutes": 4,
    "steps": [START,
              "Run the demo from the `labs` folder with the command of the box.",
              "Write how many times cheaper you expect a query to be than a new connection. Then compare."],
    "code": kt(f"{D}/ConnectionCost.kt", "sfz.sql.l10.demo.ConnectionCostKt"),
    "expect": "One run on the test Mac:\n\n```text\nopen a connection:            median 4.773 ms   (5 round trips each)\n  ten connections, ten server processes: 155 156 157 158 159 160 161 162 163 164\nSELECT 1 on an open one:      median 0.142 ms   (1000 round trips for 1,000 queries)\nborrow from a pool of 4:      median 0.001 ms\nborrow + SELECT 1 + return:   median 0.145 ms\n1,000,000 rows, fetchSize 0      heap held at the first row:  122 MB, round trips: 1\n1,000,000 rows, fetchSize 10000  heap held at the first row:    1 MB, round trips: 101\n```\n\nThree runs gave a connect of 4.6 to 5.5 ms and a `SELECT 1` of 0.12 to 0.15 ms. Your times and process ids can be different. The round trips and the heap figures were the same in each run."}},
  {"h": "A small pool of open connections, and a leak that drains it", "body": S1, "figure": FIG1,
   "refs": [{"title": "HikariCP: configuration and defaults", "url": HIKARI, "kind": "docs"},
            {"title": "HikariCP wiki: About Pool Sizing", "url": HIKARI + "/wiki/About-Pool-Sizing", "kind": "read"}],
   "try": {"title": "Ten requests, four connections, then a leak", "minutes": 4,
    "steps": ["Keep the database of the first box. Read the two halves of `PoolWait.kt`.",
              "Write how long you expect the last of the ten requests to wait. Then run the demo.",
              "Read the error of the next borrower after the leak, and the line that the leak warning names."],
    "code": kt(f"{D}/PoolWait.kt", "sfz.sql.l10.demo.PoolWaitKt"),
    "expect": "Trimmed, from the test Mac:\n\n```text\nrequest  2 waited    2 ms for a connection\nrequest  1 waited    2 ms for a connection\nrequest  4 waited    2 ms for a connection\nrequest  3 waited    2 ms for a connection\nrequest  8 waited  321 ms for a connection\nrequest 10 waited  321 ms for a connection\nrequest  9 waited  321 ms for a connection\nrequest  6 waited  321 ms for a connection\nrequest  7 waited  624 ms for a connection\nrequest  5 waited  624 ms for a connection\nall ten done after 954 ms\nleaked 4 connections; the pool says 4 active, 0 idle\nthe next borrower, after 1009 ms: payments - Connection is not available, request timed out after 1004ms (total=4, active=4, idle=0, waiting=0)\n[payments:housekeeper] WARN com.zaxxer.hikari.pool.ProxyLeakTask - Connection leak detection triggered for org.postgresql.jdbc.PgConnection@61c58b26 on thread main, stack trace follows\njava.lang.Exception: Apparent connection leak detected\n\tat sfz.sql.l10.demo.PoolWaitKt.main(PoolWait.kt:49)\n```\n\nThe request numbers in each wave change from run to run. The three waves stay."}},
  {"h": "Parameters keep typed text out of the SQL", "body": S2, "figure": FIG2,
   "refs": [{"title": "pgJDBC: connection parameters (prepareThreshold)", "url": PGJDBC + "use/", "kind": "docs"},
            {"title": "OWASP: SQL Injection Prevention Cheat Sheet", "url": "https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html", "kind": "read"}],
   "try": {"title": "Inject a WHERE clause, then fail to", "minutes": 4,
    "steps": ["Keep the database of the first box. Write the row count that you expect for each of the two lookups.",
              "Run the demo with the command of the box.",
              "Read what each form of generated keys returns, and the run where `S_1` appears. The demo rolls back at the end."],
    "code": kt(f"{D}/Injection.kt", "sfz.sql.l10.demo.InjectionKt"),
    "expect": "```text\npasted SQL: SELECT merchant_id, name FROM merchants WHERE name = '' OR '1'='1'\n  rows: 8\nparameter:  SELECT ... WHERE name = ?   with ? = ' OR '1'='1\n  rows: 0\nRETURN_GENERATED_KEYS gives back: merchant_id, name, mcc, country_code, onboarded_at\narrayOf(\"merchant_id\") gives back: merchant_id = 10\nrun 1: server-side prepared statements on this connection = none\nrun 2: server-side prepared statements on this connection = none\nrun 3: server-side prepared statements on this connection = none\nrun 4: server-side prepared statements on this connection = none\nrun 5: server-side prepared statements on this connection = S_1\nrun 6: server-side prepared statements on this connection = S_1\n```\n\nThe id 10 is from a new database. The sequence does not give a number back after a rollback, so a second run prints a higher id."}},
  {"h": "A batch sends 2,000 rows in 9 round trips", "body": S3, "figure": FIG3,
   "refs": [{"title": "pgJDBC: connection parameters (reWriteBatchedInserts)", "url": PGJDBC + "use/", "kind": "docs"},
            {"title": "PostgreSQL 18: COPY", "url": PG + "sql-copy.html", "kind": "docs"}],
   "try": {"title": "Count round trips and statements", "minutes": 5,
    "steps": ["Keep the database of the first box. It loads `pg_stat_statements`, which the demo uses to count statements.",
              "Write the round trips and the statements that you expect for each insert line. Then run the demo.",
              "Find the line that changed the round trips and not the statements."],
    "code": kt(f"{D}/Batching.kt", "sfz.sql.l10.demo.BatchingKt"),
    "expect": "One run on the test Mac:\n\n```text\n2,000 rows into payment_import      round trips  statements       time\nloop, autocommit                           2000        2000     328 ms\nloop, one transaction                      2001        2000     306 ms\naddBatch, one executeBatch                    9        2000      14 ms\naddBatch + reWriteBatchedInserts              2           6      11 ms\n\nlatest payment of each merchant     round trips  statements       time\nN+1: merchants, then one per merchant            9           9       2 ms\none query with LEFT JOIN LATERAL              1           1       1 ms\n```\n\nThe plain batch cut the round trips and kept 2,000 statements. The rewrite cut the two. Three runs gave the same counts."}},
  {"h": "The N+1 queries that an ORM can hide", "body": S4, "figure": FIG4,
   "refs": [{"title": "PostgreSQL 18: pg_stat_statements", "url": PG + "pgstatstatements.html", "kind": "docs"},
            {"title": "PostgreSQL 18: LATERAL subqueries", "url": PG + "queries-table-expressions.html#QUERIES-LATERAL", "kind": "docs"}],
   },
  {"h": "Numbered migrations change a table safely", "body": S5, "figure": FIG5,
   "refs": [{"title": "Flyway: Migrations", "url": "https://documentation.red-gate.com/fd/migrations-271585107.html", "kind": "docs"},
            {"title": "PostgreSQL 18: ALTER TABLE", "url": PG + "sql-altertable.html", "kind": "docs"}],
   "try": {"title": "Migrate, migrate again, then edit an applied file", "minutes": 5,
    "steps": ["Keep the database of the first box. Run the demo two times, and compare the two `info()` lists.",
              f"Open psql (`{PSQL}`) and run `SELECT installed_rank, version, script, checksum, success FROM l10_demo.flyway_schema_history ORDER BY installed_rank;`.",
              "Add the line `-- checked` to the end of `V2__add_paid_at.sql` in `labs/sql/src/demo/resources/sfz/sql/l10/demo/migration/`, and run the demo again.",
              "Remove the line and run the demo one more time. `DROP SCHEMA l10_demo CASCADE;` in psql starts over."],
    "code": kt(f"{D}/Migrate.kt", "sfz.sql.l10.demo.MigrateKt"),
    "expect": "The first run:\n\n```text\nbefore migrate:\n  version 1    create settlement batches    PENDING\n  version 2    add paid at                  PENDING\nmigrate: 2 migration(s) applied, schema now at version 2\n```\n\nThe second run prints `0 migration(s) applied`. The history table:\n\n```text\n installed_rank | version |              script               |  checksum  | success\n----------------+---------+-----------------------------------+------------+---------\n              0 |         | \"l10_demo\"                        |            | t\n              1 | 1       | V1__create_settlement_batches.sql | 1974564814 | t\n              2 | 2       | V2__add_paid_at.sql               | -949189634 | t\n```\n\nWith the extra line:\n\n```text\nmigrate refused: Validate failed: Migrations have failed validation\n  Migration checksum mismatch for migration version 2\n  -> Applied to database : -949189634\n  -> Resolved locally    : 1009587736\n```\n\nWith the line removed, the run prints `0 migration(s) applied` again. The checksums come from the file contents, so yours are the same."}}
 ],
 "analogy": "Picture the post office clerk who serves one customer at a time. One PostgreSQL connection is one clerk at one window, with one server process behind it. A new connection is a new window: somebody sets up the desk and checks an ID, 5 round trips. A statement is one form handed over, and you wait for the stamp. The stamp is fast, and the wait is the cost.\n\nA pool keeps four windows open all day and sends each customer to a free one. A batch is a stack of forms handed over at once. A leak is a customer who leaves with the window still reserved.\n\nThe picture breaks at size. At a real post office, more windows give a shorter line. A database has a few cores behind all the windows, so past a small number of windows each window gets slower.",
 "in_your_world": "You meet each part of this lesson in a Spring Boot or Ktor service with HikariCP. Its `maximumPoolSize` is the pool size of this lesson. Multiply it by the number of pods before you compare it with `max_connections`. A Hibernate entity with a lazy `@ManyToOne` is the usual source of N+1: watch `pg_stat_statements` for a high `calls` count. Flyway or Liquibase runs at start-up, before the service takes traffic.",
 "mistake": "The usual mistake is a bigger pool when the service is slow under load. Each pod gets 50 connections, the database gets hundreds of busy processes, and each query gets slower, so the latency goes up again. First check the database: if its cores are busy, a smaller total pool with requests that wait in the pool keeps it fast. If its cores are idle, look for a leak or a long transaction that holds connections.",
 "compare": {
  "title": "The same 2,000 rows, four ways",
  "head": ["Way", "Round trips", "Statements", "Time (three runs)"],
  "rows": [["`executeUpdate` loop, autocommit", "2,000", "2,000", "317 to 331 ms"],
           ["`executeUpdate` loop, one transaction", "2,001", "2,000", "294 to 367 ms"],
           ["`addBatch`, one `executeBatch`", "9", "2,000", "13 to 16 ms"],
           ["Batch with `reWriteBatchedInserts=true`", "2", "6", "11 to 13 ms"]],
  "note": "From `Batching` on the test Mac, PostgreSQL 18.7 in Docker, pgJDBC 42.7.14. The counts were the same in each run; the times change with the load."
 },
 "worked": {
  "title": "Remove the N+1 query of the shop dashboard",
  "steps": [
   {"say": "Count before you change anything. The demo counted the dashboard: 9 round trips and 9 statements for 8 shops. The per-shop query is the one with the high `calls` count in `pg_stat_statements`.", "lang": "text",
    "code": "latest payment of each merchant     round trips  statements\nN+1: merchants, then one per merchant            9           9"},
   {"say": "Move the loop into the database. The per-shop query becomes a LATERAL subquery, and `LEFT ... ON true` keeps the shops with no payment.", "lang": "sql",
    "code": "SELECT m.merchant_id, m.name, p.payment_id, p.amount_minor, p.created_at\nFROM merchants m\nLEFT JOIN LATERAL (\n    SELECT payment_id, amount_minor, created_at FROM payments\n    WHERE merchant_id = m.merchant_id AND status = 'succeeded'\n    ORDER BY created_at DESC, payment_id DESC\n    LIMIT 1\n) p ON true\nORDER BY m.merchant_id;"},
   {"say": "Read a NULL as null. `getLong` returns 0 for NULL, so check `wasNull()` right after it. The reference answer of the lab does it in one helper.", "lang": "kotlin",
    "code": "private fun ResultSet.longOrNull(column: Int): Long? = getLong(column).takeUnless { wasNull() }"},
   {"say": "Count again. The demo printed 1 round trip and 1 statement. The lab test adds 40 shops and checks that the count stays at two or fewer.", "lang": "text",
    "code": "one query with LEFT JOIN LATERAL              1           1"}
  ]
 },
 "lab": {
  "title": "A safe lookup, a pool, a batch, one query in place of N+1, and a migration",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/kotlin/sfz/sql/l10/MerchantRepository.kt",
            f"{lab}/main/kotlin/sfz/sql/l10/PaymentLoader.kt",
            f"{lab}/main/kotlin/sfz/sql/l10/MerchantReport.kt",
            f"{lab}/main/resources/sfz/sql/l10/db/migration/V2__payout_status.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, 12 of the 20 tests failed. The tests count round trips and statements, not milliseconds.",
   "In `MerchantRepository.kt`, rewrite `create` and `findByName` with `?` placeholders.",
   "In `PaymentLoader.kt`, fill in `poolConfig` from its KDoc. Then turn the loop of `insertPayments` into one batch, and return the number of rows.",
   "In `MerchantReport.kt`, read the dashboard in one or two round trips, with the two shops that have no payment.",
   "Fix `V2__payout_status.sql` (never V1), so that it also runs on a table with rows. Run the tests until all 20 pass."
  ],
  "hints": [
   "For the new id: `conn.prepareStatement(sql, arrayOf(\"merchant_id\"))`, then `ps.generatedKeys.use { it.next(); it.getLong(1) }`.",
   "With the rewrite on, `executeBatch()` returns -2 (`Statement.SUCCESS_NO_INFO`) for each row. Count each -2 as one row.",
   "A DEFAULT fills the existing rows and each new row that names no status."
  ],
  "done_when": "All 20 tests in `JdbcTest` and `MigrationsTest` pass."
 },
 "drill": {
  "title": "The pool and the batch, from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `poolConfig` for 4 connections, a wait of 2 seconds, the pool name `importer` and the batch rewrite. Then write `insertPayments` with one batch, and return the number of rows. Compare your code with the answer.",
  "answer": kt(f"{lab}/solution/kotlin/sfz/sql/l10/PaymentLoader.kt")
 },
 "recap": [
  "A new connection cost 31 to 44 small queries on the test Mac, and each statement waits for one round trip.",
  "A small pool lends open connections, and a leak drains it until each borrower times out.",
  "A parameter of a PreparedStatement is a value, never SQL, and from the fifth run the statement is prepared on the server.",
  "A batch cut 2,000 round trips to 9, and `reWriteBatchedInserts` cut 2,000 statements to 6.",
  "An N+1 loop sends a query for each row, and one LATERAL query or one `= ANY (?)` query removes it.",
  "Flyway runs each numbered file one time, refuses an edited file, and a migration must work on a table with rows."
 ],
 "quiz": [
  {"q": "A service runs as 12 pods, each with a Hikari pool of 50, on one 8-core PostgreSQL server whose data fits in memory. Under load, each query is slow. What do you change first?",
   "options": ["Raise `max_connections`, and give each pod 100 connections",
               "Make the pools smaller, so that all the pods together hold a few dozen",
               "Set `connectionTimeout` to 0, so that no request waits for a connection",
               "Open a new connection for each request, so that the pool never runs dry"],
   "answer": 1,
   "why": "600 connections compete for 8 cores, so each query waits for a core, memory and locks. The HikariCP guide starts from (cores × 2) + spindles, about 16 here, for the full server. Requests that wait in a small pool keep the database fast. A new connection for each request adds about 5 ms and 5 round trips to each request, as the demo measured."},
  {"q": "A page lets the caller choose the sort column, and the code pastes it: `\"... ORDER BY $sort\"`. How do you make it safe?",
   "options": ["Bind it as a parameter: `ORDER BY ?` with `ps.setString(1, sort)` before the query runs", "Escape each single quote in `sort` before the paste",
               "Map the value to one name of a fixed list of columns, and reject the rest", "Run the query on a read-only connection"],
   "answer": 2,
   "why": "A placeholder holds a value: `ORDER BY ?` sorts by one constant text, the same for each row. A column name needs no quotes, so escaping quotes does not stop `created_at; DROP TABLE ...`. A read-only connection limits the damage, and the caller can still read data. A fixed list is the fix."},
  {"q": "An import uses `addBatch` and one `executeBatch` for 2,000 rows, and its time fell a lot. `pg_stat_statements` still shows 2,000 calls of its INSERT. Why?",
   "options": ["The batch does not work at all: with autocommit on, the driver sends each row alone and waits",
               "A batch cuts the round trips, and the server still runs one INSERT for each row",
               "pg_stat_statements counts each row of a multi-row INSERT as one call",
               "The batch was too large, so the driver fell back to single inserts"],
   "answer": 1,
   "why": "In the demo, the plain batch made 9 round trips and 2,000 statements. The driver writes the INSERTs with no wait, so the waits go, and the statements stay. With `reWriteBatchedInserts=true`, the same rows became 6 multi-row statements."},
  {"q": "A Flyway migration ran on production last month. A developer fixes a typo in a comment of that file. What does the next deploy do?",
   "options": ["It runs the file again, because it changed", "It ignores the change, because only comments changed",
               "It stops with a checksum mismatch for that version", "It runs the file as a new version"],
   "answer": 2,
   "why": "Flyway compares the checksum of each applied file with its history row. In the demo, one added comment line stopped `migrate()` with `Migration checksum mismatch for migration version 2`. Flyway cannot know that the change is harmless. Put the file back, and make each new change a new version."},
  {"q": "The N+1 dashboard reads the latest succeeded payment of each shop in a loop. Which single query gives the same rows, with the shops that have no payment?",
   "options": ["`SELECT ... FROM merchants m JOIN payments p USING (merchant_id) ORDER BY p.created_at DESC LIMIT 1`",
               "`SELECT ... FROM merchants m LEFT JOIN LATERAL (SELECT ... WHERE merchant_id = m.merchant_id ... LIMIT 1) p ON true`",
               "`SELECT merchant_id, max(payment_id), max(amount_minor) FROM payments GROUP BY merchant_id`",
               "`SELECT ... FROM merchants m JOIN LATERAL (SELECT ... WHERE merchant_id = m.merchant_id ... LIMIT 1) p ON true WHERE p.payment_id IS NOT NULL`"],
   "answer": 1,
   "why": "LATERAL runs the subquery once for each shop, inside the database, and `LEFT ... ON true` keeps a shop whose subquery returns no row. `ORDER BY ... LIMIT 1` over the full join returns one row in total. `max()` of each column mixes values from different rows. The inner JOIN drops the shops with no payment.",
   "from": "sql-08"}
 ],
 "terms": [
  {"term": "Round trip", "plain": "One send and one wait for the answer between the program and the database."},
  {"term": "Connection pool", "plain": "A set of open connections that requests borrow and give back."},
  {"term": "Connection leak", "plain": "A borrowed connection that the code never gives back."},
  {"term": "PreparedStatement", "plain": "SQL with `?` placeholders, sent apart from its values."},
  {"term": "SQL injection", "plain": "Text from outside that the database reads as SQL."},
  {"term": "Batch", "plain": "Many statements that the driver sends together, with no wait between them."},
  {"term": "N+1 queries", "plain": "One query for a list and one more query for each row of it."},
  {"term": "Migration", "plain": "A numbered SQL file that a tool runs one time on each database, and records."}
 ],
 "explain_back": {
  "prompt": "A teammate says: \"The import is slow, so give the importer a pool of 50 connections and run 50 threads.\" The import inserts rows one at a time with `executeUpdate`. Explain where the time goes, and what you suggest first.",
  "answer": "Each `executeUpdate` is one round trip, and the database does almost no work for a row. In our demo, 2,000 rows took 2,000 round trips and about 320 ms. 50 threads keep the 2,000 waits and add 50 busy processes that compete for a few cores. I suggest one batch per chunk first: the same rows took 9 round trips and about 14 ms, or 2 with `reWriteBatchedInserts`. If it is still slow, measure, and add connections only up to the size that the database can run."
 },
 "deeper": {
  "minutes": 10,
  "body": "`fetchSize` and a cursor are the JDBC way to stream a large result. Keyset pagination, from the lesson on LATERAL joins and keyset pagination, is the way that also works across requests.\n\njOOQ and Exposed build SQL in Kotlin or Java. They borrow from the same pool and send the same round trips, so each count of this lesson applies to them."
 },
 "sources": [
  {"title": "pgJDBC documentation: connection parameters and cursors", "url": PGJDBC + "use/"},
  {"title": "HikariCP: configuration", "url": HIKARI},
  {"title": "HikariCP wiki: About Pool Sizing", "url": HIKARI + "/wiki/About-Pool-Sizing"},
  {"title": "Flyway documentation: Migrations", "url": "https://documentation.red-gate.com/fd/migrations-271585107.html"},
  {"title": "PostgreSQL 18: pg_stat_statements", "url": PG + "pgstatstatements.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/sql10_stage.py)
from sql10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/sql-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
