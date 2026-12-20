"""Lesson batch-09, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/batch09.py

The running example: the 1,000,000 made-up payments of the lesson on the optimizer, a settlement file with bad lines,
and fraud webhooks whose JSON shape changes (labs/bigdata/src/demo/kotlin/sfz/batch/l09/demo). Each number and each
output in the text comes from a run on the test Mac (Apple M2 Max, Spark 4.1.4 in local mode, JDK 21) or from a source
that the text names. The runs are listed in brief/retrofit/batch-09.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, sequence, flow, compare, figure

lab = "labs/bigdata/src"
read = lambda p: (ROOT / p).read_text()
demo = lambda main: f"./gradlew :bigdata:demo -Pmain={main}"


def src(path, main=None, lang="kotlin"):
    c = {"lang": lang, "title": path.rsplit("/", 1)[1], "src": read(path), "file": path}
    if main:
        c["run"] = demo(main)
    return c


D = f"{lab}/demo/kotlin/sfz/batch/l09/demo"
SPARK = "https://spark.apache.org/docs/4.1.0/"
REL40 = "https://spark.apache.org/releases/spark-release-4-0-0.html"

# ------------------------------------------------------------------ part 1
S0 = """A Spark Connect client builds a plan and sends it. A Spark server checks the names, optimizes the plan and runs it. Use Connect when a service that runs all day asks Spark for results.

Each program of the last lessons started with `SparkSession.builder().master("local[2]")`. That line starts all of Spark in your JVM: the driver, the catalog, the optimizer and the executors. For a nightly job, that is correct. A service for shop owners that asks Spark for totals all day gets three problems:

1. The classpath. On the test Mac, the Spark JVM of the demo had 213 jars and folders, and each must agree with the libraries of the service.
2. The heap. Plans, broadcast tables and collected results live in the memory of the service.
3. Upgrades. A new Spark version means a new release of the service.

The Spark docs say that Spark 3.4 added Spark Connect: a client sends "unresolved logical plans" to a server over gRPC. The results come back "as Apache Arrow-encoded row batches". The REPL connects to port 15002 by default. The release notes of Spark 4.0 give the Java client "full API compatibility".

`ConnectDemo` starts a server in one JVM and runs `SettlementClient` in a second JVM, on port 56460. On the test Mac:

- The client JVM had 57 jars and folders on its classpath, and no driver.
- The plan of the top-merchants query was 1,527 bytes of protobuf. Each name in it is still unresolved.
- A misspelled column failed only at `count()`, when the server first saw the plan.
- `sparkContext()` and `rdd()` failed with `UNSUPPORTED_CONNECT_FEATURE`.
- A lambda failed with `Failed to load class` until the client uploaded its classes with `registerClassFinder`.

The server ran all the work: 5 jobs and 7 tasks in its own JVM. A lambda is compiled code in the client, and the plan can only name it. So the server needs the class files.

Next action: run `ConnectDemo`, and predict on which line the misspelled column fails."""

def fig0(wide):
    return sequence(
        "Sequence: the client builds a DataFrame, and nothing goes out. At the action, the client sends one plan as "
        "protobuf. The server resolves the names against its catalog, optimizes and runs the plan, and sends Arrow "
        "batches back.",
        [(("Client JVM", "Client"), "sky"), (("Connect server", "Server"), "mint")],
        [("note", 0, ("build a DataFrame", "build plan"), "sky", ("no names checked", "no check")),
         ("call*", 0, 1, ("action: one plan, 1,527 bytes", "plan, 1,527 B")),
         ("note", 1, ("resolve, optimize, run", "resolve, run"), "mint", ("names checked here", "names here")),
         ("reply", 1, 0, ("rows as Arrow batches", "Arrow rows"))], wide=wide)

FIG0 = figure(
    "The client sends a plan; the server checks it",
    "One query of `ConnectDemo`, from the top to the bottom. The plan leaves the client only at the action.",
    fig0(True), fig0(False),
    "From `ConnectDemo` on the test Mac. The plan holds the absolute path of the payments, so its size changes from computer to computer.")

# ------------------------------------------------------------------ part 2
S1 = """Spark 4 stops on a value that it cannot convert, or on an overflow, with an error that names the problem. Keep that check on. Write per column what a bad value means.

A card company sends a settlement file each night. One line has the amount `12,50`, with a decimal comma. Spark 3 by default turned it into NULL, and `sum` skipped the line with no message. The Spark docs say that with `spark.sql.ansi.enabled` false, numbers "behave in the same way as the corresponding operation in a Java/Scala program". So an `INT` wraps round on overflow.

The release notes of Spark 4.0 list "Use ANSI SQL mode by default". On the test Mac, the setting printed true. `AnsiDemo` runs the same expressions with ANSI off and on:

| Expression | ANSI off | ANSI on |
|---|---|---|
| `CAST('12,50' AS INT)` | NULL | `CAST_INVALID_INPUT` |
| `CAST(25000000 AS INT) * 100` | -1794967296 | `ARITHMETIC_OVERFLOW` |
| `CAST(300 AS TINYINT)` | 44 | `CAST_OVERFLOW` |
| `1250 / 0` | NULL | `DIVIDE_BY_ZERO` |

The overflow row is the dangerous one. 25 million euros in cents is 2,500,000,000, more than an `INT` holds. Spark 3 gave a negative number that looks like a refund.

A nightly job cannot stop for good on one bad line. So say in code what each bad value means:

1. A bad value that must become NULL: use `try_cast`, `try_multiply`, `try_divide`. Each gives NULL where the plain version stops. Count those rows, and send them to a person.
2. A correct value in a type that is too small: use a wider type. `CAST(25000000 AS BIGINT) * 100` gave 2500000000.

The errors have a name that code can read. A Kotlin job catches `SparkThrowable` and reads `getCondition()`, and the tests of the lab do that.

Next action: run `AnsiDemo`, and predict the ANSI off result of `CAST(300 AS TINYINT)`."""

# ------------------------------------------------------------------ part 3
S2 = """Store JSON whose shape changes as VARIANT. Spark parses the text one time, keeps each field with its type, and each query reads the binary form.

A fraud service sends a webhook for each payment: a risk score, the country of the card, the rules that fired. This month it adds a list. Last quarter `amount` became an object. You have three ways to store it:

1. A `STRING` column, read with `get_json_object` in each query. Nothing is lost, but each query parses each row again.
2. A `STRUCT` from `from_json(body, schema)`. Reads are fast and typed. But a new field is dropped, and a field that changes its type becomes NULL.
3. A `VARIANT` from `parse_json(body)`. The release notes of Spark 4.0 list "Add VARIANT data type".

The Parquet variant spec stores a variant as two byte arrays. The metadata is a dictionary of field names. The value is a tree of typed values, and each object lists its field ids in the order of the names. The spec says that a reader can use "a binary search on field IDs" to find a field.

`VariantDemo` stores one webhook of 126 bytes and 300,000 events. On the test Mac:

- The one webhook became 49 bytes of field names and 76 bytes of values. `schema_of_variant` printed the score as `DECIMAL(2,2)`, an exact number.
- `to_json(parse_json('{"b":1,"a":2}'))` printed `{"a":2,"b":1}`: the fields come back in the order of the names.
- On disk, the text took 8,086,693 bytes and the variant 3,343,970.
- The count of high-risk events took 303 to 417 ms on the text and 185 to 193 ms on the variant, with the same counts.

You read a field with a path and a type: `variant_get(event, '$.card.country', 'string')`, or the short form `event:risk.score::double`. `variant_get` stops with `INVALID_VARIANT_CAST` when the value does not convert. `try_variant_get` gives NULL. In the lab, `try_variant_get` also turns the string `"0.85"` into the number 0.85.

Next action: run `VariantDemo`, and predict which of the two queries is faster."""

FIG2 = figure(
    "The variant file is 41% of the text file",
    "Bytes on disk for the same 300,000 webhook events, stored as JSON text and as VARIANT, in Parquet.",
    bars([("JSON text", 8086693, "8,086,693 B", "stone"), ("VARIANT", 3343970, "3,343,970 B", "mint")], 8086693,
         "Bars: JSON text 8,086,693 bytes, VARIANT 3,343,970 bytes.", 1),
    bars([("JSON text", 8086693, "8.09 MB", "stone"), ("VARIANT", 3343970, "3.34 MB", "mint")], 8086693,
         "Bars: JSON text 8.09 MB, VARIANT 3.34 MB.", 1, wide=False),
    "From `VariantDemo` on the test Mac; the same bytes in three runs. The count on the variant took 185 to 193 ms, and on the text 303 to 417 ms.")

# ------------------------------------------------------------------ part 4
S3 = """Write the query in column expressions or SQL, so that Catalyst can read it. A lambda over typed objects gives the same rows, but Catalyst cannot push it to the file reader.

You write Spark from Kotlin through the Java API. JetBrains had a Kotlin wrapper, `kotlin-spark-api`, and the table of supported versions in its README lists only Spark 3.3.2. So a Kotlin team on Spark 4 has three ways to say a filter:

1. A column expression: `where(col("status").equalTo("CAPTURED"))`.
2. SQL, in the classic form or in pipe syntax, which the release notes of Spark 4.0 list as "SQL Pipe syntax".
3. A typed Dataset of Java beans, tested with a Kotlin lambda: `filter { it.status == "CAPTURED" }`.

Pipe syntax writes the steps in the order of the data, one step after each `|>`:

```sql
FROM payments
|> WHERE status = 'CAPTURED'
|> AGGREGATE sum(amount_cents) AS total GROUP BY merchant_id
```

`KotlinApiDemo` runs the same total four ways. On the test Mac, classic SQL, pipe SQL and the DataFrame API gave plans that `sameResult` called equal. All three gave `status = 'CAPTURED'` to the Parquet reader as a pushed filter.

The typed lambda gave the same total, 24,095,043 for merchant 0, by a longer route. Its scan had `PushedFilters: []`, so it read each row of four columns. Above the scan, a `Filter` built a bean from each row with `initializejavabean` and called the lambda.

A lambda is compiled JVM code. Catalyst can call it, but cannot read it, move it or simplify it. The encoder also needs a Java bean with a constructor with no arguments and a setter for each column. A Kotlin `data class` with `val` fields is not one. With Spark Connect, the server also needs the class of the lambda, as the first part showed.

Next action: run `KotlinApiDemo`, and predict which of the four ways has no pushed filter."""

def plan(lam):
    def draw(s, x, y):
        s.card(x + 60, y + 4, 200, 34, "HashAggregate", "sky")
        s.line(x + 160, y + 42, x + 160, y + 58, "ln-b")
        if lam:
            s.card(x + 20, y + 62, 280, 46, "Filter", "acc", sub="invoke(lambda.call(bean))")
            s.line(x + 160, y + 112, x + 160, y + 128, "ln-b")
            s.card(x + 20, y + 132, 280, 46, "FileScan parquet", "lilac", sub="PushedFilters: []")
        else:
            s.card(x + 20, y + 62, 280, 46, "Filter", "stone", sub="status = CAPTURED")
            s.line(x + 160, y + 112, x + 160, y + 128, "ln-b")
            s.card(x + 20, y + 132, 280, 46, "FileScan parquet", "lilac", sub="PushedFilters: EqualTo(status)")
    return draw

L3 = ("Two plans of the same total. With a column expression, the Filter tests status equals CAPTURED, and the Parquet "
      "scan gets the filter. With a typed lambda, the Filter calls the lambda on a bean, and the scan gets no filter.")
FIG3 = figure(
    "Catalyst pushes an expression, not a lambda",
    "The plan of the same total, from a column expression and from a typed Kotlin lambda.",
    compare(L3, 182, ("Column expression", plan(False)), ("Typed lambda", plan(True))),
    compare(L3, 182, ("Column expression", plan(False)), ("Typed lambda", plan(True)), wide=False),
    "From `KotlinApiDemo` on the test Mac; the Project and Exchange steps are left out. Classic SQL and pipe SQL gave the plan of the column expression.")

# ------------------------------------------------------------------ the record
L = {
 "id": "batch-09",
 "format": 2,
 "title": "Spark 4 for JVM engineers: Connect, ANSI and VARIANT",
 "minutes": 0,
 "goal": "By the end, you can say what a Spark Connect client sends and what it cannot do. You can fix a job that Spark 4 stops on bad data, store JSON as VARIANT, and write Kotlin that Catalyst can read.",
 "before": [
  {"id": "batch-08", "idea": "Catalyst rewrites a plan by rules and gives each filter it can read to the file reader."},
  {"id": "batch-05", "idea": "A Parquet file stores each column apart, so a query reads only the columns and row groups it needs."}
 ],
 "warmup": {
  "q": "A Spark 3 job turns each amount into a number with `CAST(amount_text AS INT)`. One line says `12,50`. The team moves to Spark 4.1 with the default settings. What happens on that line?",
  "options": ["It becomes NULL, as before", "It becomes 1250, because Spark 4 reads decimal commas",
              "The job stops with `CAST_INVALID_INPUT`", "It becomes 12, the part before the comma"],
  "answer": 2,
  "why": "Spark 4.0 turned ANSI mode on by default. On the test Mac, `AnsiDemo` printed `CAST_INVALID_INPUT` for `CAST('12,50' AS INT)` with ANSI on, and NULL with ANSI off. `try_cast` gives the NULL back on purpose."
 },
 "sections": [
  {"h": "Spark Connect sends a plan to a server", "body": S0, "figure": FIG0,
   "refs": [{"title": "Spark 4.1: Spark Connect overview", "url": SPARK + "spark-connect-overview.html", "kind": "docs"}],
   "try": {"title": "Send a plan to a Connect server", "minutes": 5,
    "steps": ["From the `labs` folder, run `ConnectDemo`. It starts a server, then a client in a second JVM.",
              "Before you read the output, write on which line the misspelled column `stauts` fails.",
              "Count the `unresolved_attribute` entries in the plan that the client printed."],
    "code": src(f"{lab}/connectClient/java/sfz/batch/l09/client/SettlementClient.java", "sfz.batch.l09.demo.ConnectDemoKt", "java"),
    "expect": "```text\nserver: Spark 4.1.4 driver with a Connect endpoint at sc://127.0.0.1:56460 (213 jars and folders on its classpath)\nclient: SparkSession, connected in 554 ms, server runs Spark 4.1.4\nclient: 57 jars and folders on this JVM's classpath\nclient: the plan is a Plan of 1,527 bytes. Without call-site details it reads:\n  root {\n    limit {\n...\nclient: top merchants [[428,30799182], [335,30559226], [329,30190996]]\n...\nclient: built a DataFrame with a misspelled column, no error yet\nclient: count() -> AnalysisException: [UNRESOLVED_COLUMN.WITH_SUGGESTION] A column, variable, or function parameter with name `stauts` cannot be resolved. Did you mean one of the following? [`status...\nclient: sparkContext() -> SparkUnsupportedOperationException: [UNSUPPORTED_CONNECT_FEATURE.SESSION_SPARK_CONTEXT] Feature is not supported in Spark Connect: Access to the SparkContext. SQLSTATE: 0A000\nclient: rdd() -> SparkUnsupportedOperationException: [UNSUPPORTED_CONNECT_FEATURE.RDD] Feature is not supported in Spark Connect: Resilient Distributed Datasets (RDDs). SQLSTATE: 0A000\nclient: map(lambda) -> SparkException: org.apache.spark.SparkClassNotFoundException: [INTERNAL_ERROR] Failed to load class: sfz.batch.l09.client.SettlementClient. Make sure the artifact where the cla...\nclient: map(lambda) after registerClassFinder -> [0, 100, 200]\nserver: the client exited with 0; its queries ran here, in this JVM, as 5 jobs and 7 tasks\n```\n\nThe output is shortened: the full plan and the `explain()` text of the server come between. The misspelled column failed at `count()`, not where the DataFrame was built. In three runs, the client connected in 554 to 732 ms. The demo uses port 56460, not the default 15002, so it does not meet a server that you already run."}},
  {"h": "ANSI mode stops on bad data", "body": S1,
   "no_figure": "The part compares one set of expressions in two modes. That is a table of results, and the body gives it.",
   "refs": [{"title": "Spark 4.1: ANSI compliance", "url": SPARK + "sql-ref-ansi-compliance.html", "kind": "docs"}],
   "try": {"title": "Run bad values both ways", "minutes": 3,
    "steps": ["From the `labs` folder, run `AnsiDemo`. It runs six expressions with ANSI off and on, then the safe versions.",
              "Before you read the output, write the ANSI off result of `CAST(300 AS TINYINT)`.",
              "Find the expression whose `try_` version gives NULL, and the one that a wider type fixes."],
    "code": src(f"{D}/AnsiDemo.kt", "sfz.batch.l09.demo.AnsiDemoKt"),
    "expect": "```text\nspark.sql.ansi.enabled by default: true\nCAST('12,50' AS INT)               (a decimal comma in a settlement file)\n    ANSI off: NULL\n    ANSI on:  SparkNumberFormatException: [CAST_INVALID_INPUT] The value '12,50' of the type \"STRING\" cannot be cast to \"INT\" because it is malformed\nCAST('2026-13-01' AS DATE)         (month 13)\n    ANSI off: NULL\n    ANSI on:  SparkDateTimeException: [CAST_INVALID_INPUT] The value '2026-13-01' of the type \"STRING\" cannot be cast to \"DATE\" because it is malfor\nCAST(25000000 AS INT) * 100        (25 million euros in cents, as INT)\n    ANSI off: -1794967296\n    ANSI on:  SparkArithmeticException: [ARITHMETIC_OVERFLOW] integer overflow\nCAST(300 AS TINYINT)               (a value too big for the type)\n    ANSI off: 44\n    ANSI on:  SparkArithmeticException: [CAST_OVERFLOW] The value 300 of the type \"INT\" cannot be cast to \"TINYINT\" due to an overflow\n1250 / 0                           (an fx rate of zero)\n    ANSI off: NULL\n    ANSI on:  SparkArithmeticException: [DIVIDE_BY_ZERO] Division by zero\nelement_at(array(10, 20, 30), 5)   (the 5th of 3 elements)\n    ANSI off: NULL\n    ANSI on:  SparkArrayIndexOutOfBoundsException: [INVALID_ARRAY_INDEX_IN_ELEMENT_AT] The index 5 is out of bounds\nthe safe versions, ANSI on:\n    try_cast('12,50' AS INT)                   -> NULL\n    try_multiply(CAST(25000000 AS INT), 100)   -> NULL\n    try_divide(1250, 0)                        -> NULL\n    try_element_at(array(10, 20, 30), 5)       -> NULL\n    CAST(25000000 AS BIGINT) * 100             -> 2500000000\n```\n\nWith ANSI off, four expressions gave NULL and two gave wrong numbers: 300 became 44, which is 300 minus 256. With ANSI on, each one stopped with a named error. The demo cuts each message after its first sentence. The three runs on the test Mac printed the same lines."}},
  {"h": "VARIANT stores JSON with its types", "body": S2, "figure": FIG2,
   "refs": [{"title": "Apache Parquet: Variant binary encoding", "url": "https://github.com/apache/parquet-format/blob/master/VariantEncoding.md", "kind": "read"}],
   "try": {"title": "Store webhooks as VARIANT", "minutes": 4,
    "steps": ["From the `labs` folder, run `VariantDemo`. It parses one webhook, then stores 300,000 events two ways.",
              "Before you read the output, predict which of the two queries is faster.",
              "Read the `schema_of_variant` line, and find the type of the score."],
    "code": src(f"{D}/VariantDemo.kt", "sfz.batch.l09.demo.VariantDemoKt"),
    "expect": "```text\nJSON text: 126 bytes; the variant: 49 bytes of field names + 76 bytes of values\nschema_of_variant: OBJECT<amount: BIGINT, card: OBJECT<bin: STRING, country: STRING>, risk: OBJECT<rules: ARRAY<STRING>, score: DECIMAL(2,2)>, type: STRING>\nevent:card.country::string -> NL\nvariant_get(event, '$.risk.score', 'double') -> 0.93\nto_json(parse_json('{\"b\":1,\"a\":2}')) -> {\"a\":2,\"b\":1}\non disk: text 8,086,693 bytes, variant 3,343,970 bytes\ntext, parsed by every query  average of 3:   417 ms  [[DE,14297], [FR,14220], [GB,14230], [NL,14044]]\nvariant, parsed once         average of 3:   187 ms  [[DE,14297], [FR,14220], [GB,14230], [NL,14044]]\n```\n\nThe two queries give the same counts. The text query parses each JSON document again, and the variant query reads the binary values. In three runs, the text query took 303 to 417 ms and the variant query 185 to 193 ms. Your times can be different, so compare the two lines."}},
  {"h": "Kotlin that Catalyst can read", "body": S3, "figure": FIG3,
   "refs": [{"title": "Spark 4.1: SQL pipe syntax", "url": SPARK + "sql-pipe-syntax.html", "kind": "docs"}],
   "try": {"title": "Find the filter Catalyst cannot push", "minutes": 4,
    "steps": ["From the `labs` folder, run `KotlinApiDemo`. It runs one total four ways and prints the pushed filters.",
              "Before you read the output, predict which of the four ways has no pushed filter.",
              "In the trimmed plan, find the step that builds a bean for each row."],
    "code": src(f"{D}/KotlinApiDemo.kt", "sfz.batch.l09.demo.KotlinApiDemoKt"),
    "expect": "```text\nclassic SQL    same plan as classic SQL: true   pushed to Parquet: [IsNotNull(status), EqualTo(status,CAPTURED)]  merchant 0 total 24,095,043\npipe SQL       same plan as classic SQL: true   pushed to Parquet: [IsNotNull(status), EqualTo(status,CAPTURED)]  merchant 0 total 24,095,043\nDataFrame API  same plan as classic SQL: true   pushed to Parquet: [IsNotNull(status), EqualTo(status,CAPTURED)]  merchant 0 total 24,095,043\ntyped lambda   same plan as classic SQL: false  pushed to Parquet: []  merchant 0 total 24,095,043\ntyped lambda plan, trimmed:\n  +- Filter invoke(sfz.batch.l09.demo.KotlinApiDemoKt$$Lambda/0x000000b800f8ca08@1d63f6be.call(initializejavabea\n  +- FileScan parquet [payment_id,merchant_id,status,amount_cents] Batched: true, DataFilters: [], Format: Parqu\n```\n\nThe typed lambda gives the same total with no pushed filter. Its `Filter` builds a bean for each row with `initializejavabean` and calls your lambda. The name and the address of the lambda change from run to run. The demo cuts the plan lines at 110 characters."}}
 ],
 "analogy": "Picture the coffee counter with slips on a rail. With Spark Connect, you write your order on a slip and hand it over. The barista behind the counter makes it: the slip is the plan. A name that is not on the menu fails when the barista reads the slip, not when you write it. A family recipe on the slip fails too, until you hand over the recipe card: the uploaded classes.\n\nThe sealed envelope of the lesson on NULL is what Spark 3 put in place of `12,50`: the total skips it with no word. VARIANT is the moving box of the lesson on encoding, with a label on each item, so a new item needs no new form. The picture breaks at the reply: the barista hands back one cup, and Spark streams the rows back in batches.",
 "in_your_world": "You meet Spark Connect when a notebook, an IDE or a service talks to a shared Spark cluster with a `sc://` address. You meet ANSI errors after each upgrade from Spark 3, on data that was wrong for years. You meet VARIANT when webhooks or event JSON from other teams change their shape each quarter.",
 "mistake": "The usual mistake after an upgrade is to set `spark.sql.ansi.enabled` to false, so that the job runs again. That brings back each silent NULL and each wrapped number. Read the error first: it names the value and the column. Then decide per column: `try_cast` and a table of rejects for bad input, a wider type for real amounts.",
 "worked": {
  "title": "Move a nightly payout job to Spark 4",
  "steps": [
   {"say": "After the upgrade to Spark 4.1, the nightly payout job stops. The error names the value and the function to use. The file names and counts of this example are made up.", "lang": "text",
    "code": "org.apache.spark.SparkNumberFormatException: [CAST_INVALID_INPUT] The value '12,50' of the type \"STRING\"\n  cannot be cast to \"BIGINT\" because it is malformed. ... Use `try_cast` to tolerate malformed input\n  and return NULL instead. SQLSTATE: 22018"},
   {"say": "Count the bad lines before you change code. ANSI mode shows what Spark 3 hid.", "lang": "kotlin",
    "code": "lines.where(col(\"amount_text\").try_cast(\"bigint\").isNull())\n    .groupBy(\"source_file\").count().show()\n// source_file              count\n// visa-file-1106.csv          14     <- decimal commas from one card company"},
   {"say": "Decide per column. A bad amount goes to a table of rejects. The product with an exchange rate in millionths needs a wider type, so use `DECIMAL(38,0)`.", "lang": "kotlin",
    "code": "val parsed = lines\n    .withColumn(\"amount_minor\", col(\"amount_text\").try_cast(\"bigint\"))\n    .withColumn(\"eur_ppm\", col(\"amount_minor\").cast(\"decimal(38,0)\").multiply(col(\"rate_ppm\")))\nparsed.where(col(\"amount_minor\").isNull()).writeTo(\"settlement.rejects\").append()"},
   {"say": "Test the rule with the bad lines, and read the condition of the error in the test.", "lang": "kotlin",
    "code": "val e = assertThrows<SparkThrowable> { spark.sql(\"SELECT CAST('12,50' AS INT)\").collect() }\nassertEquals(\"CAST_INVALID_INPUT\", e.condition)"}
  ]
 },
 "lab": {
  "title": "Make a settlement parser ANSI-safe and read webhooks as VARIANT",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/batch/l09/SettlementLines.kt", f"{lab}/main/kotlin/sfz/batch/l09/WebhookEvents.kt"],
  "run": "./gradlew :bigdata:test --tests 'sfz.batch.l09.*'",
  "steps": [
   "Run the tests from the `labs` folder. On the test Mac, all 7 tests failed.",
   "Fix `SettlementLines.parse`: a bad amount and an overflow become NULL. Write `rejects` for those lines.",
   "Write `WebhookEvents.parse`: one VARIANT column `event`. A broken body gives a NULL event.",
   "Write `highRiskByCountry`. The score is a number or a string, and capture events have no score.",
   "Write `amountMinor` for the old and the new shape of `amount`. Run the tests again."
  ],
  "hints": [
   "`Column.try_cast(\"bigint\")` and `functions.try_multiply(a, b)` give NULL where `cast` and `multiply` stop.",
   "`try_parse_json(col(\"body\"))` makes the VARIANT. `try_variant_get` turns the string \"0.85\" into 0.85.",
   "For the amount, `coalesce` the old shape as `bigint` and the new `$.amount.value` as `decimal(12,2)` times 100."
  ],
  "done_when": "All 7 tests in `AnsiTest` and `VariantTest` pass."
 },
 "drill": {
  "title": "Three Spark 4 lines from memory",
  "minutes": 4,
  "prompt": "Close the lab. In Kotlin, write three lines. First, a client for a Connect server on this computer at the default port. Second, a cast of `amount_text` to BIGINT that gives NULL for bad values. Third, the field `card.country` of the VARIANT column `event`, as a string. Then say which line sends something to the server.",
  "answer": {"lang": "kotlin", "src": "// 1. a thin client: no master and no executors in this JVM\nval spark = SparkSession.builder().remote(\"sc://localhost:15002\").getOrCreate()\n\n// 2. NULL in place of CAST_INVALID_INPUT\nval amounts = lines.withColumn(\"amount_minor\", col(\"amount_text\").try_cast(\"bigint\"))\n\n// 3. one field of a VARIANT, with no JSON text parsed\nval countries = events.select(variant_get(col(\"event\"), \"$.card.country\", \"string\"))\n\n// Line 1 opens the session. Lines 2 and 3 only add steps to a plan in this JVM:\n// nothing goes to the server until an action.\n"}
 },
 "recap": [
  "A Connect client sends an unresolved plan at the action, and the server checks the names and runs it.",
  "ANSI mode stops on bad input and overflow with a named error, so you choose `try_` functions or a wider type per column.",
  "VARIANT parses JSON one time, keeps each field with its type, and reads faster than text.",
  "Column expressions and SQL give Catalyst a filter that it can push, and a typed lambda does not."
 ],
 "quiz": [
  {"q": "A Connect client builds `payments.where(col(\"stauts\").equalTo(\"CAPTURED\"))` with a misspelled column. When does the error come?",
   "options": ["At `where`, when the client checks the name", "At the action, when the server resolves the plan",
               "When the client connects to the server", "Never: the server drops the unknown filter"],
   "answer": 1,
   "why": "The client has no catalog. It builds a tree of unresolved names and sends it at the action. In `ConnectDemo`, `count()` failed with `UNRESOLVED_COLUMN.WITH_SUGGESTION`."},
  {"q": "With ANSI on, a job computes `CAST(25000000 AS INT) * 100`. What does Spark 4.1 do?",
   "options": ["It gives -1794967296", "It gives NULL",
               "It stops with `ARITHMETIC_OVERFLOW`", "It turns the result into a BIGINT"],
   "answer": 2,
   "why": "2,500,000,000 does not fit an INT. With ANSI on, `AnsiDemo` stopped with `ARITHMETIC_OVERFLOW`. With ANSI off, it gave -1794967296. A BIGINT cast before the product gives 2500000000."},
  {"q": "A fraud service adds a new field to its webhook JSON. The table reads it with `from_json(body, schema)` into a STRUCT. What happens to the new field?",
   "options": ["Spark adds a column for it", "The job stops with an error",
               "The new field is dropped, because the schema does not name it", "Spark stores it as text in the last column"],
   "answer": 2,
   "why": "A STRUCT keeps only the fields of its schema. A VARIANT keeps each field, whatever its shape, so a new field is there for the next query."},
  {"q": "A typed Dataset filter `filter { it.status == \"CAPTURED\" }` gives the right total. What does the plan show?",
   "options": ["The same plan as the SQL query", "A pushed filter with a Kotlin condition",
               "`PushedFilters: []` and a Filter that calls the lambda on each bean", "No Filter step"],
   "answer": 2,
   "why": "Catalyst cannot read compiled code, so it gives the reader no filter. In `KotlinApiDemo`, the scan read each row, and a Filter built a bean for each row with `initializejavabean`.",
   "from": "batch-08"},
  {"q": "In `ConnectDemo`, the lambda first fails with `Failed to load class`. Why does it work after `registerClassFinder`?",
   "options": ["The server now runs the lambda in the client JVM", "The client uploads its class files, so the server can load the lambda",
               "The client turns the lambda into SQL", "The server switches the session to classic Spark"],
   "answer": 1,
   "why": "A plan can only name a function. The compiled code lives in the classes of the client. `registerClassFinder` uploads them, and the server then ran the lambda and returned [0, 100, 200]."}
 ],
 "terms": [
  {"term": "Spark Connect", "plain": "Spark as a client and a server: a small client sends plans over gRPC to a server that runs the driver."},
  {"term": "Apache Arrow", "plain": "A column format for data in memory. Connect sends results to the client as Arrow batches."},
  {"term": "ANSI mode", "plain": "Spark SQL with the rules of the SQL standard: a bad conversion, an overflow or a division by zero stops the query."},
  {"term": "try_ functions", "plain": "Versions of casts and arithmetic, such as `try_cast`, that give NULL where the plain version stops."},
  {"term": "VARIANT", "plain": "A Spark 4 type for JSON: parsed one time into a binary form that keeps each field and its type."},
  {"term": "Pipe syntax", "plain": "SQL written as steps joined by `|>`, in the order of the data. It builds the same plan as classic SQL."}
 ],
 "explain_back": {
  "prompt": "A teammate wants to switch ANSI mode off because the nightly job stops after the upgrade to Spark 4. Explain what that brings back, and what you do.",
  "answer": "With ANSI off, a value that does not convert becomes NULL and drops out of each sum with no message, and an INT that overflows wraps round to a negative number. So the job runs, and the totals are wrong. I read the error, which names the value. I count the bad lines with `try_cast`. Then I decide per column: `try_cast` and a table of rejects for bad input, and a wider type such as BIGINT or DECIMAL for real amounts."
 },
 "deeper": {
  "minutes": 10,
  "body": "ANSI mode also changes type coercion: the rules for mixing types in one expression. The Spark docs list `spark.sql.storeAssignmentPolicy`, with the default `ANSI`, for the casts that an INSERT does into a column of a narrower type.\n\nThe Parquet variant spec also defines shredding: a writer stores frequent fields of a variant as ordinary typed columns next to the binary rest. A filter on one shredded field then reads one narrow column with its statistics. This lesson did not test shredding.\n\nSpark Connect keeps sessions apart on one server, each with its own temporary views and settings. That lets one server answer many clients. The Spark docs describe the `SPARK_REMOTE` variable to point a client at a server without a change of code."
 },
 "sources": [
  {"title": "Spark 4.1: Spark Connect overview", "url": SPARK + "spark-connect-overview.html"},
  {"title": "Spark 4.1: ANSI compliance", "url": SPARK + "sql-ref-ansi-compliance.html"},
  {"title": "Spark 4.0.0 release notes: ANSI by default, VARIANT, pipe syntax, the Java client", "url": REL40},
  {"title": "Apache Parquet: Variant binary encoding", "url": "https://github.com/apache/parquet-format/blob/master/VariantEncoding.md"},
  {"title": "Kotlin for Apache Spark (kotlin-spark-api), README", "url": "https://github.com/Kotlin/kotlin-spark-api"}
 ]
}


def estimate(L, videos):
    words = sum(len(s["body"].split()) for s in L["sections"])
    tries = sum(s.get("try", {}).get("minutes", 0) for s in L["sections"])
    m = words / 130 + tries + 3 * len(L["lab"]["steps"]) + len(L["quiz"]) + L["drill"]["minutes"] + videos
    return 5 * round(m / 5), words


L["minutes"], WORDS = estimate(L, 0)
# the stage: the lesson in four steps, at the top of the page (brief/gen/batch09_stage.py)
from batch09_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/batch-09.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out, L["minutes"], "minutes,", WORDS, "words")
