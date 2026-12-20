"""Lesson store-10, format 2 (see brief/LESSON2.md). Run: python3 brief/gen/store10.py

The running example: the nightly report that counts chargebacks at shops in Amsterdam, over `merchants` (10,000 shops),
`payments` (1,000,000) and `chargebacks` (20,000), the tables of box 1, and the same three tables in the lab test
(labs/internals/src/test/kotlin/sfz/store/l10/EstimatorTest.kt). Each number comes from a run on the test Mac (Apple M2
Max, PostgreSQL 18.7 in the container of labs/env/postgres.yml) or from a source that the text names. The runs are
listed in brief/retrofit/store-10.md.
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import Svg, bars, compare, figure

lab = "labs/internals/src"
read = lambda p: (ROOT / p).read_text()


def block(path, start):
    """A block of a lab file: the first line that starts with `start` (after its indent), to its closing brace."""
    lines = read(path).splitlines()
    i = next(k for k, l in enumerate(lines) if l.strip().startswith(start))
    pad = len(lines[i]) - len(lines[i].lstrip())
    j = next(k for k in range(i + 1, len(lines)) if lines[k].startswith(" " * pad + "}") and len(lines[k]) - len(lines[k].lstrip()) == pad)
    return "\n".join(l[pad:] for l in lines[i:j + 1]) + "\n"


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


JOIN_ORDER = f"{lab}/solution/kotlin/sfz/store/l10/JoinOrder.kt"
PG = "https://www.postgresql.org/docs/18/"
LEIS = "https://www.vldb.org/pvldb/vol9/p204-leis.pdf"
PG_UP = "docker compose -f env/postgres.yml"

# ------------------------------------------------------------------ part 1
S0 = """The planner gives each possible plan a price in cost units, and it runs the cheapest one. The price comes from two inputs: the pages that a plan reads, and the rows that each step returns.

The nightly report of this lesson counts the chargebacks at shops in Amsterdam:

```sql
SELECT count(*) FROM merchants m
JOIN payments p ON p.merchant_id = m.id
JOIN chargebacks c ON c.payment_id = p.id
WHERE m.city = 'Amsterdam';
```

The query says what to return, not how. The planner chooses the how. It chooses which two tables to join first and the outer side of each join. It also chooses one of three join methods: nested loop, hash join or merge join. That is 2 orders, 4 choices of sides and 9 pairs of methods: 72 plans before the indexes. Each plan returns the same number.

To run all 72 and keep the fastest costs more than the worst plan. So the planner predicts the cost of each plan and runs none of them. These are the constants of PostgreSQL 18, as `SHOW` gave them on the test server:

1. `seq_page_cost` = 1: read the next page in order.
2. `random_page_cost` = 4: read a page at another place.
3. `cpu_tuple_cost` = 0.01: handle one row.
4. `cpu_operator_cost` = 0.0025: check one condition, such as `>`.

A sequential scan of `payments` reads 6,370 pages and 1,000,000 rows: 6,370 + 10,000 = 16,370. A `WHERE` adds one check for each row: 2,500 more, so 18,870. On the test Mac, `EXPLAIN` printed `cost=0.00..16370.00` and `cost=0.00..18870.00`. These costs are the same on each computer, because they depend only on pages and rows.

PostgreSQL knows the pages of each table from `pg_class`. It does not know how many rows come out of a filter or a join until the query runs. So it guesses them. That guess is the cardinality estimate, and each cost above the scan depends on it.

A cost-based planner has three parts: a list of possible plans, a row guess for each step, and a cost for each step. The formulas are simple. The guesses are where plans go wrong.

Next action: run the box, and compute the cost of the second scan before you read it."""

def fig0(wide):
    label = ("Anatomy of the cost 18,870 of a scan of payments with a WHERE: 6,370 pages times 1.0 is 6,370, "
             "1,000,000 rows times 0.01 is 10,000, and 1,000,000 checks times 0.0025 is 2,500.")
    parts = [("6,370 pages", "x 1.0 = 6,370", "lilac"), ("1,000,000 rows", "x 0.01 = 10,000", "mint"),
             ("1,000,000 checks", "x 0.0025 = 2,500", "mint")]
    if wide:
        s = Svg(700, 150, label)
        s.card(225, 10, 250, 40, "cost=0.00..18870.00", "acc")
        for k, (t, sub, hue) in enumerate(parts):
            x = 15 + k * 230
            s.line(x + 100, 96, 350 + (k - 1) * 60, 56, "ln-b", True)
            s.card(x, 100, 210, 46, t, hue, sub=sub)
        return s.svg()
    s = Svg(340, 300, label)
    s.card(45, 8, 250, 40, "cost=0.00..18870.00", "acc")
    for k, (t, sub, hue) in enumerate(parts):
        y = 100 + k * 66
        s.card(70, y, 200, 46, t, hue, sub=sub)
    s.line(170, 96, 170, 54, "ln-b", True)
    return s.svg()

FIG0 = figure(
    "A scan costs its pages plus its rows",
    "The parts of the cost that `EXPLAIN` printed for `SELECT * FROM payments WHERE amount_cents > 50000`.",
    fig0(True), fig0(False),
    "From the run of the box on the test Mac and the four constants of PostgreSQL 18. The cost is in units, not in milliseconds.")

TRY0 = psql("psql", r"""
DROP TABLE IF EXISTS merchants, payments, chargebacks CASCADE;
CREATE TABLE merchants (id int PRIMARY KEY, city text, country text, currency text);
INSERT INTO merchants
  SELECT g, (ARRAY['Amsterdam','London','Zurich','Stockholm','Oslo','Copenhagen','Warsaw','Prague','Budapest','Tokyo'])[1 + g % 10],
            (ARRAY['NL','GB','CH','SE','NO','DK','PL','CZ','HU','JP'])[1 + g % 10],
            (ARRAY['EUR','GBP','CHF','SEK','NOK','DKK','PLN','CZK','HUF','JPY'])[1 + g % 10]
  FROM generate_series(1, 10000) g;
CREATE TABLE payments (id bigint PRIMARY KEY, merchant_id int, amount_cents bigint);
INSERT INTO payments
  SELECT g, 1 + (g * 7919) % 10000, (100000 * power(((g * 104729) % 100000) / 100000.0, 3))::bigint
  FROM generate_series(1, 1000000::bigint) g;
CREATE INDEX ON payments (merchant_id);
CREATE TABLE chargebacks (id int PRIMARY KEY, payment_id bigint);
INSERT INTO chargebacks SELECT g, 1 + (g * 49999) % 1000000 FROM generate_series(1, 20000) g;
VACUUM ANALYZE merchants, payments, chargebacks;

SELECT relpages, reltuples FROM pg_class WHERE relname = 'payments';
EXPLAIN SELECT * FROM payments;
EXPLAIN SELECT * FROM payments WHERE amount_cents > 50000;
""")

# ------------------------------------------------------------------ part 2
S1 = """The row guess comes from statistics: a short summary of each column that `ANALYZE` makes from a sample of rows. For a range, the planner reads a histogram. For an equal sign, it reads the list of most common values.

Take `amount_cents < 1000`, the payments under 10.00. The planner needs the selectivity: the share of rows that pass. It cannot read 1,000,000 rows to find out, because then the plan costs as much as the query.

A first guess uses only the smallest and the largest value, 0 and 99,997, with an even spread between them. Then 1% of the rows pass: 10,000. The real count on the test Mac was 215,410. The amounts of the box are like real card payments: many small ones and few large ones. The even spread is about 20 times too low.

`ANALYZE` keeps more. On the test Mac, `ANALYZE VERBOSE payments` read all 6,370 pages and kept 30,000 rows in its sample. The view `pg_stats` shows the summary of each column:

- `null_frac` and `n_distinct`: the share of nulls and the number of different values.
- `most_common_vals` and `most_common_freqs`: the most common values and their shares (the MCV list).
- `histogram_bounds`: 101 values that cut the other rows into 100 buckets with the same number of rows.

That last item is an equi-depth histogram. Each bucket holds 1% of the rows, so a bucket is narrow where the values crowd and wide where they are rare. In the run of the box, the first bounds were 54, 124 and 168 cents, and the last bucket went from 97,239 to 99,991.

For `amount_cents < v`, the planner counts the full buckets below `v`, and adds the part of the one bucket that holds `v`. The even spread is still there, but only inside one narrow bucket. Two runs on new tables guessed 217,016 and 211,634 rows against 215,410. The sample is random, so your guess can be different too.

An equal sign uses the MCV list. `city = 'Amsterdam'` has a share of 0.1, so the guess is 10,000 times 0.1 = 1,000, and the run returned 1,000. For a join on `p.merchant_id = m.id`, the planner multiplies the rows of the two sides and divides by the larger number of distinct values.

Next action: run the box, and guess the rows for `amount_cents < 1000` two ways before you read the plan."""

def fig1(wide):
    rows = [("0 to 800", 800, "800 wide", "butter"), ("800 to 6,400", 5600, "5,600 wide", "butter"),
            ("6,400 to 21,599", 15199, "15,199 wide", "butter"), ("21,599 to 51,198", 29599, "29,599 wide", "butter"),
            ("51,198 to 99,997", 48799, "48,799 wide", "butter")]
    return bars(rows, 50000,
                "Bar chart of the widths of five buckets of payments.amount_cents, each with 20% of the rows: 0 to 800 is "
                "800 cents wide, then 5,600, 15,199, 29,599 and 48,799.", 0, wide=wide)

FIG1 = figure(
    "Equal rows per bucket: narrow where values crowd",
    "The width in cents of five buckets of `amount_cents`, each with 200,000 payments.",
    fig1(True), fig1(False),
    "Bounds of the box data on the test Mac from `percentile_disc`. PostgreSQL keeps 100 buckets of the same kind in `histogram_bounds`.")

TRY1 = psql("psql", r"""
ANALYZE VERBOSE payments;
SELECT min(amount_cents), max(amount_cents) FROM payments;
SELECT n_distinct, (histogram_bounds::text::bigint[])[1:6] AS first_bounds,
       (histogram_bounds::text::bigint[])[96:101] AS last_bounds
FROM pg_stats WHERE tablename = 'payments' AND attname = 'amount_cents';
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM payments WHERE amount_cents < 1000;
SELECT n_distinct, most_common_vals, most_common_freqs
FROM pg_stats WHERE tablename = 'merchants' AND attname = 'city';
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM merchants WHERE city = 'Amsterdam';
""")

# ------------------------------------------------------------------ part 3
S2 = """When two conditions are on columns that go together, PostgreSQL multiplies their shares, and the guess falls far too low. `CREATE STATISTICS` tells it which columns go together.

A search screen sends three dropdown values: `city = 'Amsterdam' AND country = 'NL' AND currency = 'EUR'`. Each condition keeps 10% of the shops. PostgreSQL multiplies 0.1 times 0.1 times 0.1 and expects 10 shops. That rule is the independence assumption: the planner treats the columns as unrelated.

Here they are not. Each Amsterdam shop is in NL and takes EUR, so the three conditions keep the same 1,000 shops as one. Columns like these are correlated. On the test Mac, one condition was guessed at 1,000 rows, two at 100 and three at 10. Each run returned 1,000.

A low guess at the bottom of a plan grows on the way up. The join above the shops expects 10 shops times about 100 payments, and gets 100,000 rows.

How often does this occur in real data? Leis and five colleagues built the Join Order Benchmark (PVLDB 2015). It has 113 queries with 3 to 16 joins over the 21 tables of a film database. Not measured here. Source: the paper.

For PostgreSQL, 16% of the guesses for one join were wrong by 10 times or more, 32% for two joins and 52% for three. Most wrong guesses were too low.

The fix is a statistics object:

1. `CREATE STATISTICS merchants_geo (dependencies) ON city, country, currency FROM merchants;`
2. `ANALYZE merchants;`

`ANALYZE` then measures functional dependencies: for each pair of columns, the share of rows where one value decides the other. That share is the degree. On the test Mac, each degree was 1.000000. The lab combines two conditions as `P(a) x (d + (1 - d) x P(b))`, where `d` is the degree. With `d = 1`, that is `P(a)`, and the guess became 1,000.

The fix has limits. The PostgreSQL docs say that dependencies help only conditions with `=` or `IN` on constants. They also trust that the values belong together: on the test Mac, `city = 'Amsterdam' AND country = 'JP'` was guessed at 1,000 rows and returned 0. The kinds `mcv` and `ndistinct` cover other cases.

Next action: run the box, and write the guesses for two and three conditions before you look."""

def fig2(wide):
    return bars([("City", 1000, "1,000", "mint"), ("City, country", 100, "100", "mint"),
                 ("City, country, currency", 10, "10", "mint"), ("Same, with statistics", 1000, "1,000", "mint")], 1000,
                "Bar chart of the row guess for shops in Amsterdam: one condition 1,000, two conditions 100, three conditions "
                "10, three conditions with dependency statistics 1,000. Each query returned 1,000 rows.", 2, wide=wide,
                ref=(1000, "actual: 1,000"))

FIG2 = figure(
    "Each extra condition divides the guess by 10",
    "The rows that PostgreSQL guessed for the shops in Amsterdam, with one, two and three conditions.",
    fig2(True), fig2(False),
    "Runs of the box on the test Mac. The dashed line is the real count, the same for each query.")

TRY2 = psql("psql", r"""
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM merchants WHERE city = 'Amsterdam' AND country = 'NL';
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM merchants WHERE city = 'Amsterdam' AND country = 'NL' AND currency = 'EUR';
CREATE STATISTICS merchants_geo (dependencies) ON city, country, currency FROM merchants;
ANALYZE merchants;
SELECT dependencies FROM pg_stats_ext WHERE statistics_name = 'merchants_geo';
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM merchants WHERE city = 'Amsterdam' AND country = 'NL' AND currency = 'EUR';
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS OFF, SUMMARY OFF)
  SELECT * FROM merchants WHERE city = 'Amsterdam' AND country = 'JP';
""")

# ------------------------------------------------------------------ part 4 (the video "join-order" sits here)
S3 = """The planner searches for the cheapest join order with the guesses that it has. With a wrong guess, it finds the best plan for the wrong numbers.

The number of join orders grows fast. Plans that add one table at a time give n! orders for n tables: 6 for 3 tables, 720 for 6, and 3,628,800 for 10. Orders share parts. The cheapest plan for a group of tables stays the cheapest, whatever comes after it. So the search finds the best plan for each group, smallest first:

1. Each table alone.
2. Each pair that a join condition connects, built from the best single tables.
3. Each group of three, built from the best smaller groups, up to the group of all tables.

This is dynamic programming. It visits each group one time: 1,023 groups for 10 tables. On the test server, `geqo_threshold` is 12: at 12 tables or more, PostgreSQL samples orders and gives no promise of the best one.

The lab runs this search on the report. Its cost is the rows that the joins make on the way. With 10 shops guessed, shops with payments first looks cheapest: 1,000 rows, then 20, so 1,020. Payments with chargebacks first costs 20,020. With the real 1,000 shops, the chosen order does 102,000 rows of work, and the other order does 22,000. The lab test checks these numbers.

PostgreSQL makes the same choice in the box. With 10 shops expected, it runs a nested loop with 1,000 index scans of `payments`, and it touches 103,172 buffers. With the statistics, it expects 1,000 shops and reads `payments` one time in a hash join: 6,542 buffers, 16 times fewer. Both took 62 to 69 ms in three runs, because each page was in memory. On a larger table, the scattered reads go to disk.

The benchmark measured the price. Not measured here. Source: Leis et al. With its own guesses, about 1 query in 10 ran more than 10 times slower than with the true row counts. Most timeouts came from a nested loop with no index, chosen because the outer side was guessed at a few rows.

So when a plan is slow, check the guesses first. Read EXPLAIN ANALYZE from the bottom up, and fix the first step where the guess and the actual rows differ by 10 times or more.

Next action: run the box, and find the lowest step where `rows=` and `actual rows=` differ."""

def tree_panel(first, second, last, low, top, acc):
    def draw(s, x, y):
        s.card(x + 80, y, 160, 46, "Join", "mint", sub=top)
        s.line(x + 130, y + 50, x + 100, y + 80, "ln", True)
        s.line(x + 200, y + 50, x + 255, y + 80, "ln", True)
        s.card(x, y + 86, 200, 46, "Join", "acc" if acc else "mint", sub=low)
        s.card(x + 210, y + 86, 110, 40, last, "lilac")
        s.line(x + 70, y + 136, x + 50, y + 160, "ln", True)
        s.line(x + 130, y + 136, x + 150, y + 160, "ln", True)
        s.card(x, y + 166, 98, 34, first, "lilac", cls="lbl sm")
        s.card(x + 102, y + 166, 98, 34, second, "lilac", cls="lbl sm")
    return draw

def fig3(wide):
    return compare(
        "Two join orders of the report. Chosen with the guesses: merchants join payments first, 1,000 rows guessed, "
        "100,000 real, then chargebacks: 102,000 rows of work. The other order: payments join chargebacks first, "
        "20,000 rows, then merchants: 22,000 rows of work.", 200,
        ("Chosen: 1,020 guessed", tree_panel("shops", "payments", "chargebacks", "100,000 real rows", "work: 102,000", True)),
        ("Other: 20,020 guessed", tree_panel("payments", "chargebacks", "shops", "20,000 real rows", "work: 22,000", False)),
        wide=wide)

FIG3 = figure(
    "The guess picks 4.6 times the work",
    "The two join orders of the lab test, each a tree with its first join at the bottom left. The work is the rows that the joins make.",
    fig3(True), fig3(False),
    "From `EstimatorTest` (the solution passes): the search chose the left tree on the guesses. The right tree is its choice on the real counts.")

TRY3 = psql("psql", r"""
DROP STATISTICS IF EXISTS merchants_geo;
ANALYZE merchants;
SET max_parallel_workers_per_gather = 0;
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS)
  SELECT count(*) FROM merchants m
  JOIN payments p ON p.merchant_id = m.id
  JOIN chargebacks c ON c.payment_id = p.id
  WHERE m.city = 'Amsterdam' AND m.country = 'NL' AND m.currency = 'EUR';
CREATE STATISTICS merchants_geo (dependencies) ON city, country, currency FROM merchants;
ANALYZE merchants;
EXPLAIN (ANALYZE, TIMING OFF, BUFFERS)
  SELECT count(*) FROM merchants m
  JOIN payments p ON p.merchant_id = m.id
  JOIN chargebacks c ON c.payment_id = p.id
  WHERE m.city = 'Amsterdam' AND m.country = 'NL' AND m.currency = 'EUR';
RESET ALL;
""")

L = {
 "id": "store-10",
 "format": 2,
 "title": "Query optimization and cardinality estimates",
 "minutes": 60,
 "goal": "By the end, you can compute the cost of a scan and explain where PostgreSQL gets its row guesses. You can fix a guess that is too low for correlated columns. You can also build a search for the cheapest join order.",
 "before": [
  {"id": "store-09", "idea": "A nested loop is cheap for a few outer rows and very slow for many. A hash join reads each side one time."},
  {"id": "store-07", "idea": "EXPLAIN ANALYZE prints the guessed rows (`rows=`) and the real rows (`actual rows=`) of each step."}
 ],
 "warmup": {
  "q": "A table has 10,000 shops. Its statistics say 10% are in Amsterdam and 10% are in NL, and each Amsterdam shop is in NL. With no extra statistics, how many rows does PostgreSQL guess for `city = 'Amsterdam' AND country = 'NL'`?",
  "options": ["1,000: it sees that the columns go together", "100: it multiplies 10% by 10%",
              "2,000: it adds the two shares", "It counts a sample each time you ask"],
  "answer": 1,
  "why": "PostgreSQL keeps a summary of each column alone, and it multiplies the shares of two conditions: 10,000 times 0.1 times 0.1 = 100. On the test Mac, it guessed 100 and the query returned 1,000. `CREATE STATISTICS` gives it a summary of the columns together."
 },
 "sections": [
  {"h": "Each plan gets a price", "body": S0, "figure": FIG0,
   "refs": [{"title": "PostgreSQL 18: Using EXPLAIN (how the scan cost is computed)", "url": PG + "using-explain.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Query planning settings (planner cost constants)", "url": PG + "runtime-config-query.html", "kind": "docs"}],
   "try": {"title": "Check the cost model by hand", "minutes": 5,
    "steps": [f"From the `labs` folder, start PostgreSQL 18: `{PG_UP} up -d --wait`.",
              f"Open psql: `{PG_UP} exec db psql -U sfz`.",
              "Run the box. It makes the three tables of this lesson, then reads the pages and rows of `payments`.",
              "Compute the two costs with the formula, then compare them with the two plans."],
    "code": TRY0,
    "expect": "```text\n relpages | reltuples\n----------+-----------\n     6370 |     1e+06\n\n Seq Scan on payments  (cost=0.00..16370.00 rows=1000000 width=20)\n\n Seq Scan on payments  (cost=0.00..18870.00 rows=205293 width=20)\n   Filter: (amount_cents > 50000)\n```\n\n6,370 times 1.0 plus 1,000,000 times 0.01 is 16,370. The check adds 1,000,000 times 0.0025 = 2,500. The row guess 205,293 comes from a random sample, so your number can be a little different. A count gave 206,290 real rows. The setup output is not shown."}},
  {"h": "Guesses come from column statistics", "body": S1, "figure": FIG1,
   "refs": [{"title": "PostgreSQL 18: Statistics used by the planner", "url": PG + "planner-stats.html", "kind": "docs"},
            {"title": "PostgreSQL 18: Row estimation examples", "url": PG + "row-estimation-examples.html", "kind": "docs"}],
   "try": {"title": "Read the statistics and redo a guess", "minutes": 5,
    "steps": ["Run `ANALYZE VERBOSE payments` and find the rows in its sample.",
              "Read the smallest and largest amount and the bounds. Guess the rows for `amount_cents < 1000` two ways.",
              "Run the EXPLAIN, and compare `rows=` with `actual rows=`.",
              "Read the MCV list of `city`, and guess the rows for `city = 'Amsterdam'`."],
    "code": TRY1,
    "expect": "Shortened:\n\n```text\nINFO:  \"payments\": scanned 6370 of 6370 pages, containing 1000000 live rows and 0 dead rows; 30000 rows in sample, 1000000 estimated total rows\n\n min |  max\n-----+-------\n   0 | 99997\n\n n_distinct |       first_bounds       |              last_bounds\n------------+--------------------------+---------------------------------------\n      38296 | {54,124,168,216,259,312} | {87238,89567,91935,94662,97239,99991}\n\n Seq Scan on payments  (cost=0.00..18870.00 rows=217016 width=20) (actual rows=215410.00 loops=1)\n   Filter: (amount_cents < 1000)\n   Rows Removed by Filter: 784590\n\n Seq Scan on merchants  (cost=0.00..188.00 rows=1000 width=18) (actual rows=1000.00 loops=1)\n```\n\nThe even spread gives 10,000 rows. The histogram gave 217,016 against 215,410. The city column has 10 values, each with a share of 0.1, so the guess of 1,000 is exact. Your bounds and guess can be a little different, because the sample is random."}},
  {"h": "Correlated columns: guesses far too low", "body": S2, "figure": FIG2,
   "refs": [{"title": "PostgreSQL 18: Extended statistics (functional dependencies)", "url": PG + "planner-stats.html", "kind": "docs"},
            {"title": "Leis et al.: How Good Are Query Optimizers, Really? (PVLDB 2015)", "url": LEIS, "kind": "read"}],
   "try": {"title": "Watch the guess shrink, then fix it", "minutes": 4,
    "steps": ["Write your guesses for two and three conditions. Then run the first two EXPLAINs.",
              "Run `CREATE STATISTICS` and `ANALYZE`, and read the degrees. Column 2 is `city`, 3 is `country`, 4 is `currency`.",
              "Run the last two EXPLAINs: the three conditions again, and a pair that does not exist."],
    "code": TRY2,
    "expect": "```text\n Seq Scan on merchants  (cost=0.00..213.00 rows=100 width=18) (actual rows=1000.00 loops=1)\n Seq Scan on merchants  (cost=0.00..238.00 rows=10 width=18) (actual rows=1000.00 loops=1)\n\n {\"2 => 3\": 1.000000, \"2 => 4\": 1.000000, \"3 => 2\": 1.000000, \"3 => 4\": 1.000000, ...}\n\n Seq Scan on merchants  (cost=0.00..238.00 rows=1000 width=18) (actual rows=1000.00 loops=1)\n Seq Scan on merchants  (cost=0.00..213.00 rows=1000 width=18) (actual rows=0.00 loops=1)\n```\n\nShortened to the plan lines. With the statistics, the three conditions get the right guess. Amsterdam with JP gets 1,000 too, and no row exists. Leave the statistics in place: the next box drops them and makes them again."}},
  {"h": "Join order: best plan for the guesses", "body": S3, "figure": FIG3,
   "refs": [{"title": "Leis et al.: How Good Are Query Optimizers, Really? (PVLDB 2015)", "url": LEIS, "kind": "read"},
            {"title": "PostgreSQL 18: Genetic query optimizer (geqo_threshold)", "url": PG + "runtime-config-query.html", "kind": "docs"}],
   "try": {"title": "A wrong guess picks a nested loop", "minutes": 5,
    "steps": ["Run the first EXPLAIN. The plan is a tree: the steps that a step reads sit below it, after `->`.",
              "Find the lowest step where `rows=` and `actual rows=` differ, and follow the error up.",
              "Run the rest. Write the join method that replaces the nested loop, and compare the top `Buffers` lines.",
              f"At the end of this lesson, stop and delete the database: `{PG_UP} down -v`."],
    "code": TRY3,
    "expect": "Without the statistics, shortened:\n\n```text\n Aggregate  (cost=4092.12..4092.13 rows=1 width=8) (actual rows=1.00 loops=1)\n   Buffers: shared hit=102339 read=833\n   ->  Hash Join  (cost=3707.87..4092.07 rows=20 width=0) (actual rows=2000.00 loops=1)\n         ->  Hash  (cost=3695.39..3695.39 rows=999 width=8) (actual rows=100000.00 loops=1)\n               Buckets: 131072 (originally 1024)  Batches: 1 (originally 1)  Memory Usage: 4931kB\n               ->  Nested Loop  (cost=5.20..3695.39 rows=999 width=8) (actual rows=100000.00 loops=1)\n                     ->  Seq Scan on merchants m  (cost=0.00..238.00 rows=10 width=4) (actual rows=1000.00 loops=1)\n                     ->  Bitmap Heap Scan on payments p  (cost=5.20..344.74 rows=100 width=12) (actual rows=100.00 loops=1000)\n Execution Time: 69.316 ms\n```\n\nWith them:\n\n```text\n Aggregate  (cost=20205.14..20205.15 rows=1 width=8) (actual rows=1.00 loops=1)\n   Buffers: shared hit=6542\n   ->  Hash Join  (cost=809.50..20200.14 rows=1998 width=0) (actual rows=2000.00 loops=1)\n         ->  Hash Join  (cost=250.50..19246.61 rows=99880 width=8) (actual rows=100000.00 loops=1)\n               ->  Seq Scan on payments p  (cost=0.00..16370.00 rows=1000000 width=12) (actual rows=1000000.00 loops=1)\n Execution Time: 63.133 ms\n```\n\nThe error starts at the shops: 10 guessed, 1,000 real. The first plan touched 103,172 buffers (102,339 + 833), the second 6,542. In later runs, all pages were in memory: `shared hit=103172`. The `I/O Timings` lines are left out."}}
 ],
 "analogy": "A map app picks your route to a dinner without driving any road. It knows the length of each road, and it guesses the traffic from a summary of past days: the cost model and the statistics. The app treats the traffic on two roads as unrelated. Then one crowd leaves the stadium and fills both: that is a correlated pair of columns. The search was correct, and the traffic guess was wrong. The picture breaks on the way: the app gives you a new route, and PostgreSQL keeps its plan to the end.",
 "in_your_world": "You meet this when an endpoint is fast in staging and slow in production with the same query. Read `EXPLAIN (ANALYZE, BUFFERS)` from the bottom up and look for the first step where `rows=` and `actual rows=` differ by 10 times. Filters on columns that go together, such as country and currency or tenant and region, are the usual cause. After a large load of new rows, run `ANALYZE` before the first report.",
 "mistake": "The usual mistake is to force a plan when a query is slow: a hint, an `enable_*` setting or a rewrite of the join order. The plan was the best one for the guesses, and the guesses were wrong. The forced plan is wrong the next time the data changes. Fix the guess first: `ANALYZE`, `CREATE STATISTICS` for correlated columns, or a higher statistics target for one skewed column.",
 "worked": {
  "title": "Work out a filter guess and a join guess",
  "steps": [
   {"say": "Take these statistics. `merchants` has 10,000 rows. 'Amsterdam' has a share of 0.1 in `city`, and 'NL' has 0.1 in `country`. The dependency `city => country` has a degree of 1.0. `amount_cents` has a histogram with 4 buckets.", "lang": "text",
    "code": "merchants.city      MCV {Amsterdam: 0.1, ...}\nmerchants.country   MCV {NL: 0.1, ...}\ndependency          city => country, degree 1.0\npayments            1,000,000 rows\namount_cents        histogram_bounds {0, 250, 900, 4000, 99000}"},
   {"say": "Treat the two columns as unrelated, and multiply. This is the guess of PostgreSQL with no statistics object.", "lang": "text",
    "code": "sel  = 0.1 x 0.1 = 0.01\nrows = 10,000 x 0.01 = 100        # the truth is 1,000"},
   {"say": "Use the dependency: `P(a) x (d + (1 - d) x P(b))`. The city decides the country, so the second condition keeps each row.", "lang": "text",
    "code": "sel  = 0.1 x (1.0 + (1 - 1.0) x 0.1) = 0.1\nrows = 10,000 x 0.1 = 1,000      # right"},
   {"say": "Guess `amount_cents < 1000` from the histogram. 1,000 falls in bucket 2 (from 900 to 4,000). Count the two full buckets, add the part of bucket 2 below 1,000, and divide by 4.", "lang": "text",
    "code": "sel  = (2 + (1000 - 900) / (4000 - 900)) / 4\n     = (2 + 0.032) / 4 = 0.508\nrows = 1,000,000 x 0.508 = 508,000"},
   {"say": "Join the 1,000 Amsterdam shops to `payments` on `p.merchant_id = m.id`. Both columns have 10,000 distinct values.", "lang": "text",
    "code": "rows = 1,000 x 1,000,000 / max(10,000, 10,000) = 100,000\n# with the guess of 100 shops: 10,000, ten times too few"}
  ]
 },
 "lab": {
  "title": "Build a row estimator and a join-order search",
  "minutes": 15,
  "needs": ["JDK 21"],
  "files": [f"{lab}/main/kotlin/sfz/store/l10/Statistics.kt", f"{lab}/main/kotlin/sfz/store/l10/JoinOrder.kt"],
  "run": "./gradlew :internals:test --tests 'sfz.store.l10.*'",
  "steps": [
   "Run the tests from the `labs` folder. They need no Docker. On the test Mac, all 13 tests failed.",
   "Read `ColumnStats.analyze()` in `Statistics.kt`. Write the `bounds` of `EquiDepthHistogram` and `fractionBelow()`.",
   "Write `eq()`, `lt()` and `Selectivity.withDependency()`. Run the tests: the histogram and guess tests pass.",
   "In `JoinOrder.kt`, write `joinSelectivity()`, `JoinGraph.estimate()` and `bestPlan()`. A group of tables is a bitmask: `0b011` is tables 0 and 1.",
   "Run the tests until all 13 pass. The test with 102,000 and 22,000 rows of work is the figure of the join-order part."
  ],
  "hints": [
   "Bounds: `sortedValues[((n - 1).toLong() * i / buckets).toInt()]` for `i` from 0 to `buckets`. Use Long math, so `(n - 1) * i` does not overflow.",
   "In `fractionBelow`, return 0.0 for `v <= bounds[0]` and 1.0 for `v > bounds.last()` first. A bucket with two equal bounds counts as full.",
   "In `bestPlan`, walk the parts of `set` with `left = (set - 1) and set`, then `left = (left - 1) and set` until 0. The other side is `set xor left`."
  ],
  "done_when": "All 13 tests in `EstimatorTest` pass."
 },
 "drill": {
  "title": "Write the join-order search from memory",
  "minutes": 5,
  "prompt": "Close the lab. Write `bestPlan(graph, rows)`: dynamic programming over groups of tables kept as bitmasks. Use `Leaf(t, rows)`, `Join(left, right, rows)`, `graph.connects(a, b)` and `graph.all`. Skip a split that no join condition connects. Then say how many groups it visits for 10 tables.",
  "answer": {"lang": "kotlin", "src": block(JOIN_ORDER, "fun bestPlan(") + "\n// 10 tables: 2^10 - 1 = 1,023 groups, against 3,628,800 orders that add one table at a time.\n"}
 },
 "recap": [
  "The planner prices each plan from pages and rows, and a scan of `payments` cost 6,370 + 10,000 = 16,370 units.",
  "Row guesses come from `ANALYZE`: a histogram for a range and the MCV list for an equal sign.",
  "On correlated columns PostgreSQL multiplies the shares, guessed 10 shops for 1,000, and `CREATE STATISTICS` fixed it.",
  "Dynamic programming finds the cheapest join order for the guesses, and a wrong guess gave 102,000 rows of work for 22,000."
 ],
 "quiz": [
  {"q": "`payments` has 1,000,000 rows. `currency` has 6 values: 'EUR' has a share of 0.5 and 'USD' 0.3 in the MCV list, and the other 4 are not on it. What does PostgreSQL guess for `currency = 'CHF'`?",
   "options": ["50,000 rows: the other 0.2, shared by 4 values", "166,667 rows: one sixth of the table",
               "200,000 rows: all of the rest", "1 row, because CHF is not on the list"],
   "answer": 0,
   "why": "A value that is not on the MCV list gets an equal part of the rest: (1 - 0.5 - 0.3) / (6 - 2) = 0.05, so 50,000 rows. The PostgreSQL docs give this formula in the row estimation examples."},
  {"q": "A search filters `tenant_id = 42 AND region = 'eu-west'`, and each tenant lives in one region. EXPLAIN shows `rows=12` and `actual rows=1800`. What is the best fix?",
   "options": ["Raise `default_statistics_target` to 1000", "Add an index on `region`",
               "Create dependency statistics on the two columns", "Set `enable_nestloop = off`"],
   "answer": 2,
   "why": "The two columns go together, and the planner multiplies their shares. A larger target gives more detail on each column alone, and nothing on the pair. `CREATE STATISTICS ... (dependencies)` and `ANALYZE` measure the pair."},
  {"q": "Why can the join-order search keep only the cheapest plan for each group of tables?",
   "options": ["A larger group never costs less than a smaller one", "The cheapest plan of a group stays the cheapest inside a larger plan",
               "PostgreSQL keeps only 12 plans in memory", "Each join of a group returns the same rows"],
   "answer": 1,
   "why": "The cost of a larger plan is the cost of its parts plus the rows of its own join. The rows of a group are the same for each plan of that group, so a cheaper part always gives a cheaper whole. This is why dynamic programming works here."},
  {"q": "EXPLAIN ANALYZE shows the shops step at 10 guessed and 1,000 actual, and the join above it at 1,000 guessed and 100,000 actual. Where do you start?",
   "options": ["At the join, because its error is larger", "At the top node, because it sums the cost",
               "At the shops step, the lowest step with the error", "At the index of `payments`"],
   "answer": 2,
   "why": "The join only carries the error of the shops up and multiplies it. Fix the lowest wrong guess, and the guesses above it follow."},
  {"q": "With 10 shops expected, PostgreSQL ran a nested loop with 1,000 index scans of `payments`. Why does a low guess make a nested loop look cheap?",
   "options": ["A nested loop always costs less than a hash join", "A nested loop needs no memory for a hash table",
               "For a few outer rows, a few index lookups cost less than a full scan", "The planner prefers the first join in the SQL text"],
   "answer": 2,
   "why": "The lesson on query execution showed it: the work of a nested loop grows with the outer rows. For 10 shops, 10 index lookups beat one scan of 6,370 pages. For 1,000 shops, the same plan touched 103,172 buffers.",
   "from": "store-09"}
 ],
 "terms": [
  {"term": "Planner (optimizer)", "plain": "The part of PostgreSQL that chooses the plan of a query from many possible plans."},
  {"term": "Cost model", "plain": "The formulas that give each plan a price in units, from the pages that it reads and the rows that it handles."},
  {"term": "Cardinality estimate", "plain": "The guess of how many rows a step of a plan returns."},
  {"term": "Selectivity", "plain": "The share of rows that pass a condition: 0.1 is 10%."},
  {"term": "Equi-depth histogram", "plain": "Bucket bounds chosen so that each bucket holds the same number of rows."},
  {"term": "MCV list", "plain": "The most common values of a column, each with its share of the rows."},
  {"term": "Independence assumption", "plain": "The rule that multiplies the shares of two conditions, as if the columns were unrelated."},
  {"term": "Functional dependency", "plain": "A pair of columns where the value of one decides the value of the other; its degree is the share of rows where it holds."}
 ],
 "explain_back": {
  "prompt": "A teammate says that the planner of PostgreSQL is bad, because the nightly report used a nested loop. Explain what went wrong, and what you change.",
  "answer": "The planner chose the cheapest plan for its guesses. It multiplied the shares of city, country and currency, so it expected 10 shops, and for 10 shops a nested loop with index lookups is cheap. The real count was 1,000, so the loop did 1,000 index scans and touched 103,172 buffers. I add dependency statistics on the three columns and run ANALYZE. Then it expects 1,000 shops and reads `payments` one time in a hash join, with 6,542 buffers."
 },
 "deeper": {
  "minutes": 10,
  "body": "Errors grow with each join. A join guess multiplies the guesses of its inputs. An error of 3 times on each of five inputs can give 3 to the fifth power, about 240.\n\nAbove 8 tables in one list of explicit JOINs, the order that you write starts to matter. `join_collapse_limit` is 8 on the test server. At 12 tables, the genetic optimizer (GEQO) takes over.\n\nPostgreSQL 19 (released on 19 November 2026) adds two extensions for the opposite problem, a plan that flips after an ANALYZE. The release notes say that `pg_plan_advice` stabilizes and controls planner decisions, and that `pg_stash_advice` applies advice for each query id.\n\nThe Join Order Benchmark of Leis and colleagues is the standard test for new estimators. The paper also found that true row counts gain far more than a better cost model."
 },
 "sources": [
  {"title": "PostgreSQL 18: Statistics used by the planner", "url": PG + "planner-stats.html"},
  {"title": "PostgreSQL 18: Row estimation examples", "url": PG + "row-estimation-examples.html"},
  {"title": "Leis, Gubichev, Mirchev, Boncz, Kemper, Neumann: How Good Are Query Optimizers, Really? (PVLDB 9(3), 2015)", "url": LEIS},
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 19 release notes", "url": "https://www.postgresql.org/docs/19/release-19.html"}
 ]
}
# the stage: the lesson in steps, at the top of the page (brief/gen/store10_stage.py)
from store10_stage import STAGE
L["stage"] = STAGE
out = ROOT / "content/lessons/store-10.json"
out.write_text(json.dumps(L, indent=1, ensure_ascii=False) + "\n")
print(out)
