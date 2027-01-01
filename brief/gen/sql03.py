"""Lesson sql-03, the page of the film "Joins" (brief/FILM.md). Run: python3 brief/gen/sql03.py

The running example is the one of the film: a small database `shop` with four customers and six payments, one of them with no account. The lab, the
worked example and the drill use the course database `course` (labs/env/postgres.yml). Each output is from a run with PostgreSQL 18.7 on Linux,
December 2026 (brief/runs/sql-03). Only the times of the join methods are from an older run on a Mac (brief/retrofit/sql-03.md).
"""
import json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "brief/gen"))
from fig2 import figure
import sql03_figs as F
from sql03_parts import ANALOGY, sections
from sql03_stage import STAGE

lab = "labs/sql/src"
PG = "https://www.postgresql.org/docs/18/"
UP = "docker compose -f env/postgres.yml up -d --wait"
DB = "docker compose -f env/postgres.yml exec db psql -U sfz -d "


def psql(title, src):
    return {"lang": "postgresql", "title": title, "src": src.strip() + "\n"}


SHOP = "psql, database shop"
SINCE = "p.paid_on >= '2026-04-01'"
TRIES = {
 "zero": {"title": "Make the small database, and ask the wrong question", "minutes": 4,
  "steps": [f"Open a terminal in the `labs` folder. Start PostgreSQL 18 with `{UP}`.",
            f"Open the SQL console with `{DB}course`.",
            "Paste the box. It makes the database `shop`, and then it asks for the letter."],
  "code": psql("psql, database course, then shop", r"""
CREATE DATABASE shop;
\c shop
\pset null '∅'
CREATE TABLE customers (id int PRIMARY KEY, name text NOT NULL);
CREATE TABLE payments (id int PRIMARY KEY,
  customer_id int REFERENCES customers,
  amount int NOT NULL, paid_on date NOT NULL);
INSERT INTO customers VALUES
  (1, 'Asha'), (2, 'Ben'), (3, 'Farid'), (4, 'Lena');
INSERT INTO payments VALUES
  (1, 1, 20, '2026-05-04'), (2, 2, 15, '2026-03-02'),
  (3, 3, 10, '2026-04-11'), (4, 3, 30, '2026-05-20'),
  (5, 3, 25, '2026-06-09'), (6, NULL, 12, '2026-05-05');
SELECT name FROM customers
WHERE id NOT IN (SELECT customer_id FROM payments
                 WHERE paid_on >= '2026-04-01');
"""),
  "expect": "The last query prints no name and no error:\n\n```text\n name \n------\n(0 rows)\n```"},
 "pairs": {"title": "Count the pairs", "minutes": 3,
  "steps": ["Write two numbers first: all pairs, and the pairs that fit.", "Run the box, and compare.", "Which name comes three times, and why?"],
  "code": psql(SHOP, """
SELECT count(*) FROM customers CROSS JOIN payments;
SELECT c.name, p.id, p.amount
FROM customers c
JOIN payments p ON p.customer_id = c.id
ORDER BY p.id;
"""),
  "expect": "The count is 24. The join gives five rows, and payment 6 is not there:\n\n```text\n name  | id | amount \n-------+----+--------\n Asha  |  1 |     20\n Ben   |  2 |     15\n Farid |  3 |     10\n Farid |  4 |     30\n Farid |  5 |     25\n(5 rows)\n```"},
 "left": {"title": "One condition, two places", "minutes": 4,
  "steps": ["Run the first query. Its condition stands in `ON`.", "Predict the number of rows of the second query, and then run it.", "Run the third query. It keeps only the empty places."],
  "code": psql(SHOP, f"""
SELECT c.name, p.id FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
  AND {SINCE}
ORDER BY c.id, p.id;

SELECT c.name, p.id FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
WHERE {SINCE}
ORDER BY c.id, p.id;

SELECT c.name FROM customers c
LEFT JOIN payments p ON p.customer_id = c.id
  AND {SINCE}
WHERE p.id IS NULL;
"""),
  "expect": "The first query gives 6 rows, the second one 4, and the third one the two names for the letter:\n\n```text\n name  | id \n-------+----\n Asha  |  1\n Ben   |  ∅\n Farid |  3\n Farid |  4\n Farid |  5\n Lena  |  ∅\n(6 rows)\n```"},
 "exists": {"title": "Yes or no, one time for each customer", "minutes": 3,
  "steps": ["Predict the names of both queries.", "Run them. Each customer comes in exactly one of the two answers."],
  "code": psql(SHOP, f"""
SELECT name FROM customers c
WHERE EXISTS (SELECT 1 FROM payments p
  WHERE p.customer_id = c.id AND {SINCE});

SELECT name FROM customers c
WHERE NOT EXISTS (SELECT 1 FROM payments p
  WHERE p.customer_id = c.id AND {SINCE});
"""),
  "expect": "The first query gives Asha and Farid. The second one gives the letter:\n\n```text\n name \n------\n Ben\n Lena\n(2 rows)\n```\n\nWithout the day in the inner query, Ben goes away, because he paid in March."},
 "null": {"title": "Find the value that empties the list", "minutes": 4,
  "steps": ["Run the inner query alone, and look at its last line.", "Run the two lists that you type by hand. Only one value is different.", "Run the last query. Read the four answers from the left to the right."],
  "code": psql(SHOP, """
SELECT customer_id FROM payments
WHERE paid_on >= '2026-04-01';

SELECT name FROM customers WHERE id NOT IN (1, 3);
SELECT name FROM customers WHERE id NOT IN (1, 3, NULL);

SELECT 4 <> 1 AS a, 4 <> NULL AS b,
  4 NOT IN (1, 3, NULL) AS lena,
  1 NOT IN (1, 3, NULL) AS asha;
"""),
  "expect": "The inner query ends with an empty line, ∅. The first list gives Ben and Lena, and the second one gives 0 rows. The last query shows why: true, unknown, unknown, false.\n\n```text\n a | b | lena | asha \n---+---+------+------\n t | ∅ | ∅    | f\n(1 row)\n```"},
 "plan": {"title": "Read two plans", "minutes": 3,
  "steps": ["Change to the course database with the first line.", "Run the two plans, and look for the word `Join`.", "Customer 11, Kofi, has no account. Which of the two questions finds him?"],
  "code": psql("psql, database course", r"""
\c course
EXPLAIN (COSTS OFF)
SELECT customer_id FROM customers cu
WHERE NOT EXISTS (SELECT 1 FROM accounts a
  WHERE a.customer_id = cu.customer_id);

EXPLAIN (COSTS OFF)
SELECT customer_id FROM customers
WHERE customer_id NOT IN (SELECT customer_id FROM accounts);
"""),
  "expect": "The first plan is a join, and it finds Kofi:\n\n```text\n Hash Anti Join\n   Hash Cond: (cu.customer_id = a.customer_id)\n   ->  Seq Scan on customers cu\n   ->  Hash\n         ->  Seq Scan on accounts a\n```\n\nThe second one is a `Seq Scan on customers` with a filter. It finds nobody, because 9 of the 23 accounts have no customer."},
 "own": {"title": "Look into your own code", "minutes": 5,
  "steps": ["Go to the folder of a project with SQL in it, and run the command.", "For each line that it finds: can the column in the inner query be NULL?", "If yes, write the same question with `NOT EXISTS`, and compare the number of rows.",
            f"Clean up: in the SQL console, run `\\c course` and then `DROP DATABASE shop;`. Leave it with `\\q`."],
  "code": {"lang": "bash", "title": "in your project", "src": "grep -rniE \"not in *\\( *select\" --include='*.sql' --include='*.kt' --include='*.java' .\n"},
  "expect": "Each line of the output is a file, a line number and the query. No output means that no such query stands on one line. A query over two lines stays out of sight."},
}
REFS = {
 "join": [{"title": "PostgreSQL 18: Joined tables", "url": PG + "queries-table-expressions.html", "kind": "docs"}],
 "exists": [{"title": "PostgreSQL 18: EXISTS, IN and NOT IN", "url": PG + "functions-subquery.html", "kind": "docs"}],
 "plan": [{"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html", "kind": "docs"}],
}
FIGS = {"pairs": F.FIG0, "on": F.FIG1, "null": F.FIG2, "times": F.FIG3}

L = {
 "id": "sql-03",
 "format": 2,
 "title": "Joins, including semi and anti joins",
 "film": "sql-03",
 "terminal": {"dir": "labs"},
 "minutes": 55,
 "lead": "Zoe asks for all customers who have not paid since April, and the list has zero names. In truth, four hundred customers left. One payment with no account made the list empty.",
 "goal": "By the end, you can predict how many rows a join gives. You can also keep the rows with no partner, and ask for them in a way that is safe with NULL.",
 "before": [
  {"id": "sql-02", "idea": "Each fact sits in one table, and other tables point to it by its primary key."},
  {"id": "sql-01", "idea": "A comparison with NULL is unknown, and WHERE keeps only true."}
 ],
 "warmup": {
  "q": "`accounts.customer_id` is NULL for the 9 accounts of merchants and of the company. Customer 11, Kofi, has no account. How many rows does `SELECT * FROM customers WHERE customer_id NOT IN (SELECT customer_id FROM accounts)` return?",
  "options": ["1: customer 11", "0", "9: one for each NULL", "None: the query fails on the NULL values"],
  "answer": 1,
  "why": "In our run, it returned 0 rows, with no error. For Kofi, the test includes `11 <> NULL`, which is unknown, so the whole test is unknown and WHERE drops him. `NOT EXISTS` returns customer 11."
 },
 "sections": sections(FIGS, TRIES, REFS),
 "analogy": ANALOGY,
 "in_your_world": "You meet joins in each repository method that loads an entity with its children. A list endpoint that joins orders to their items and then counts orders counts items. A \"users with no orders\" report written as `NOT IN (SELECT user_id FROM orders)` returns nothing on the day that one order has a NULL `user_id`. An ORM can put a filter on a child table into `WHERE` of an outer join, and then the parents with no children drop out.",
 "mistake": "The usual mistake is a filter on the right table of a `LEFT JOIN` in `WHERE`. The query runs, the outer join turns into an inner join, and the rows with no match vanish with no error. Put that filter in `ON`. The second mistake is an anti join with `NOT IN` over a nullable column; write `NOT EXISTS`.",
 "compare": {
  "title": "The same question two times: NOT IN and NOT EXISTS",
  "a": {"label": "NOT IN: 0 rows", "lang": "sql", "title": "breaks with the first NULL",
        "src": "SELECT name\nFROM customers\nWHERE id NOT IN (\n  SELECT customer_id\n  FROM payments\n  WHERE paid_on >= '2026-04-01'\n);"},
  "b": {"label": "NOT EXISTS: 2 rows", "lang": "sql", "title": "Ben and Lena",
        "src": "SELECT name\nFROM customers c\nWHERE NOT EXISTS (\n  SELECT 1\n  FROM payments p\n  WHERE p.customer_id = c.id\n    AND p.paid_on >= '2026-04-01'\n);"},
  "note": "Both ran on the same four customers and six payments. The left one compares each number with each value of a list, and the list has a NULL. The right one looks for a payment, and the payment with no account fits nobody."
 },
 "worked": {
  "title": "Customers with no succeeded payment from April to June",
  "steps": [
   {"say": "The marketing team wants the customers who completed no payment in April, May and June 2026. That is an anti join. Write the chain of joins inside `NOT EXISTS`, and tie it to the outer row.", "lang": "sql",
    "code": "SELECT cu.customer_id, cu.full_name\nFROM customers cu\nWHERE NOT EXISTS (\n    SELECT 1\n    FROM accounts a\n    JOIN cards c    ON c.account_id = a.account_id\n    JOIN payments p ON p.card_id = c.card_id\n    WHERE a.customer_id = cu.customer_id\n      AND p.status = 'succeeded'\n      AND p.created_at >= '2026-04-01' AND p.created_at < '2026-07-01'\n)\nORDER BY cu.customer_id;"},
   {"say": "It returned five customers, for three different reasons. Kofi (11) has no account, and Lena (12) has an account but no card. Hugo, Ivy and Jonas have cards, but no succeeded payment in the range.", "lang": "text",
    "code": " customer_id |  full_name\n-------------+-------------\n           8 | Hugo Silva\n           9 | Ivy Chen\n          10 | Jonas Weber\n          11 | Kofi Mensah\n          12 | Lena Novak"},
   {"say": "Check the answer from the other side. In our run, plain joins with `DISTINCT` found 8 customers who paid. 13 minus 8 leaves the 5 of the anti join.", "lang": "sql",
    "code": "SELECT DISTINCT a.customer_id\nFROM payments p\nJOIN cards c    ON c.card_id = p.card_id\nJOIN accounts a ON a.account_id = c.account_id\nWHERE p.status = 'succeeded'\n  AND p.created_at >= '2026-04-01' AND p.created_at < '2026-07-01';\n-- 1, 2, 3, 4, 5, 6, 7, 13"}
  ]
 },
 "lab": {
  "title": "An anti join, an outer join and a semi join, checked against the course data",
  "minutes": 15,
  "needs": ["Docker"],
  "files": [f"{lab}/main/resources/sfz/sql/l03/never_referred_anyone.sql",
            f"{lab}/main/resources/sfz/sql/l03/merchant_failed_payments.sql",
            f"{lab}/main/resources/sfz/sql/l03/merchants_with_refunds.sql"],
  "run": "./gradlew :sql:test --tests 'sfz.sql.l03.*'",
  "steps": [
   "Run the tests from the `labs` folder. In our run, all 6 failed. Each file holds a query that runs and looks right.",
   "`never_referred_anyone.sql` uses `NOT IN` and returns nothing. Write it as an anti join with `NOT EXISTS`.",
   "`merchant_failed_payments.sql` uses a `LEFT JOIN` and still loses merchants. Move the condition to its place.",
   "`merchants_with_refunds.sql` repeats merchants. Write it as a semi join with `EXISTS`, with no `DISTINCT`.",
   "Run the tests until all 6 pass. Each exercise has a second test that adds rows first."
  ],
  "hints": [
   "`SELECT count(*), count(referred_by) FROM customers` tells you if the `NOT IN` list has NULLs.",
   "A condition in `ON` decides what counts as a match. A condition in `WHERE` runs on the finished rows, the NULL rows included.",
   "The EXISTS subquery joins refunds to their payments, and one condition ties a payment to the outer merchant."
  ],
  "done_when": "All 6 tests in `JoinsTest` pass."
 },
 "drill": {
  "title": "The four join shapes from memory",
  "minutes": 5,
  "prompt": "Over `customers cu`, `accounts a` and `cards c`, write four queries. Inner: each card with its owner (14 rows in our run). Left: each customer with their cards (16 rows). Semi: customers with a card, one time each (11 rows). Anti: customers with no card (2 rows). Then compare with the answer.",
  "answer": {"lang": "sql", "title": "join_shapes.sql",
             "src": "-- inner\nSELECT c.card_id, cu.full_name\nFROM cards c JOIN accounts a   ON a.account_id = c.account_id\n             JOIN customers cu ON cu.customer_id = a.customer_id;\n\n-- left\nSELECT cu.full_name, c.card_id\nFROM customers cu\nLEFT JOIN (accounts a JOIN cards c ON c.account_id = a.account_id)\n       ON a.customer_id = cu.customer_id;\n\n-- semi\nSELECT cu.full_name FROM customers cu\nWHERE EXISTS (SELECT 1 FROM accounts a JOIN cards c ON c.account_id = a.account_id\n              WHERE a.customer_id = cu.customer_id);\n\n-- anti: Kofi Mensah and Lena Novak\nSELECT cu.full_name FROM customers cu\nWHERE NOT EXISTS (SELECT 1 FROM accounts a JOIN cards c ON c.account_id = a.account_id\n                  WHERE a.customer_id = cu.customer_id);\n"}
 },
 "recap": [
  "A join returns one row for each pair that matches, so count the matches first: four customers and six payments gave five rows.",
  "A filter on the right table of a `LEFT JOIN` goes in `ON`; in `WHERE` it drops the NULL rows, and 6 rows became 4.",
  "`EXISTS` and `NOT EXISTS` ask if a match exists, and one NULL in a `NOT IN` list empties the result.",
  "The loop gives the meaning, and the planner picks the method: the hash join took 110.7 ms where the plain loop took 17,242 ms."
 ],
 "quiz": [
  {"q": "There are 37 payments. Payment 5 has two refunds, four other payments have one each, and the rest have none. How many rows does `payments p LEFT JOIN refunds r ON r.payment_id = p.payment_id` return?",
   "options": ["37", "38", "43", "6"],
   "answer": 1,
   "why": "Each payment appears once for each matching refund, or once with NULLs. Payment 5 matches two times, so it adds one row: 38, as in our run."},
  {"q": "`SELECT * FROM merchants WHERE merchant_id NOT IN (SELECT merchant_id FROM accounts)` returns 0 rows, but some merchants have no account. What is the best fix?",
   "options": ["Add DISTINCT to the subquery", "Write `<> ALL` in place of NOT IN",
               "Write `WHERE NOT EXISTS (SELECT 1 FROM accounts a WHERE a.merchant_id = merchants.merchant_id)`",
               "Wrap the column in coalesce(merchant_id, 0)"],
   "answer": 2,
   "why": "`accounts.merchant_id` is NULL for customer accounts, and one NULL makes each NOT IN test unknown. A NULL row never makes the NOT EXISTS condition true. `<> ALL` is the same test as NOT IN. `coalesce(merchant_id, 0)` also gives the right rows here, but it invents a merchant 0.",
   "from": "sql-01"},
  {"q": "A query has `FROM merchants m LEFT JOIN payments p ON p.merchant_id = m.merchant_id WHERE p.status = 'failed'`. What does it return?",
   "options": ["Each merchant, with NULLs where it has no failed payment", "Each merchant one time",
               "Only merchants with failed payments, one row for each failed payment", "An error: WHERE cannot name the right table"],
   "answer": 2,
   "why": "WHERE runs after the join, and the NULL rows fail `p.status = 'failed'`, so the LEFT JOIN acts as an inner join. Put the condition in ON to keep each merchant. That is exercise 2 of the lab."},
  {"q": "Which customers have at least one card, each one time? Customers 2, 4 and 9 have two cards each.",
   "options": ["An inner join of customers, accounts and cards", "A LEFT JOIN with `WHERE c.card_id IS NULL`",
               "`WHERE EXISTS` with a subquery on accounts and cards", "`WHERE customer_id NOT IN` the card owners"],
   "answer": 2,
   "why": "EXISTS is a semi join: it emits the customer at the first match. The inner join gave 14 rows for 11 customers in our run; EXISTS gave 11."},
  {"q": "`SELECT name FROM customers WHERE id NOT IN (1, 3, NULL)` runs on customers 1 to 4. What happens to customer 4?",
   "options": ["The row stays, because 4 is not in the list", "The test is unknown, so the row goes away", "The query stops with an error at NULL", "The row stays, and its name is NULL"],
   "answer": 1,
   "why": "4 <> 1 is true and 4 <> 3 is true, but 4 <> NULL is unknown. All three must be true, so the full test is unknown, and WHERE keeps only true. In our run, the query gave 0 rows."}
 ],
 "terms": [
  {"term": "Inner join", "plain": "The pairs of rows that make the ON condition true, one result row for each pair."},
  {"term": "Left outer join", "plain": "An inner join, plus each left row with no match, with NULL in the right columns."},
  {"term": "Self join", "plain": "A join of a table with itself, under two aliases."},
  {"term": "Semi join", "plain": "Each left row that has at least one match, one time: `EXISTS`."},
  {"term": "Anti join", "plain": "Each left row that has no match: `NOT EXISTS`."},
  {"term": "Correlated subquery", "plain": "A subquery that names a column of the outer query."},
  {"term": "Hash join", "plain": "A join that builds a hash table from one input, usually the smaller one, and looks into it with each row of the other one."}
 ],
 "explain_back": {
  "prompt": "A teammate wrote `WHERE customer_id NOT IN (SELECT customer_id FROM accounts)` and got no rows, although Kofi has no account. Explain why, and give the fix.",
  "answer": "Nine accounts belong to merchants and to the company, so their `customer_id` is NULL. `11 NOT IN (list)` means 11 is not equal to each value, and that includes `11 <> NULL`, which is unknown. True and unknown give unknown, and WHERE keeps only true, so Kofi drops out with no error. `NOT EXISTS (SELECT 1 FROM accounts a WHERE a.customer_id = cu.customer_id)` asks if a row with a true condition exists. NULL rows never match, so Kofi comes back."
 },
 "deeper": {
  "minutes": 6,
  "body": "Joins copy rows, and an aggregate adds up the rows that it gets. Merchant 5, Harbor Hotel, has 6 succeeded payments with a sum of 335,500 cents. Join the refunds to show them next to the payments, then add up: in our run, `sum(p.amount_minor)` gave 383,500 over 7 rows. Payment 5 has two refunds, so the join returns it two times, and its amount counts two times. The lesson on aggregation builds the fix: add up each child table first, then join.\n\n`JOIN ... USING (merchant_id)` is a short form of `ON a.merchant_id = b.merchant_id` that also merges the two columns. `NATURAL JOIN` joins on each column with the same name, so it breaks when someone adds a `created_at` column to both tables. The lesson on LATERAL joins shows a join whose right side reads the current left row."
 },
 "sources": [
  {"title": "PostgreSQL 18: Table expressions (joined tables)", "url": PG + "queries-table-expressions.html"},
  {"title": "PostgreSQL 18: Subquery expressions", "url": PG + "functions-subquery.html"},
  {"title": "PostgreSQL 18: Using EXPLAIN", "url": PG + "using-explain.html"},
  {"title": "PostgreSQL 18: Planner method configuration", "url": PG + "runtime-config-query.html"}
 ]
}
L["stage"] = STAGE
TEXT = json.dumps(L, indent=1, ensure_ascii=False)
out = ROOT / "content/lessons/sql-03.json"
out.write_text(TEXT + "\n")
print(out)
