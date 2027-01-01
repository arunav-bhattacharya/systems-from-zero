"""The seven parts of lesson sql-03: one part for each chapter of the film (videos/films/sql-03), with the same person (Zoe), the same four
customers and six payments, and the same order. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """A query can be wrong and give no error. This one asks for each customer with no payment since April, and it returns no rows:

```sql letter.sql
SELECT name
FROM customers
WHERE id NOT IN (SELECT customer_id
                 FROM payments
                 WHERE paid_on >= '2026-04-01');
```

Here are the four customers and the days of their payments. The last line is a payment with no customer: somebody paid with no account. Here, ∅ is the sign for NULL. This is a value that is not known:

| Customer `id` | `name` | Payments: `id`, day |
|---|---|---|
| 1 | Asha | 1, on 4 May |
| 2 | Ben | 2, on 2 March |
| 3 | Farid | 3, 4 and 5, from April to June |
| 4 | Lena | none |
| ∅ | (no customer) | 6, on 5 May |

Calculate the right answer with your finger. Ben paid only in March, and Lena never paid. So the letter goes to two people, and the query names none of them.

`customer_id` in `payments` is a foreign key: a number that points to a row of `customers`. The lesson [Schema design](#sql-02) built it. A foreign key can be NULL, if the table permits it, and this shop permits payments with no account.

Next action: make the small database with the box. The other boxes use it too."""

P1 = """A join gives one row for each pair of rows that makes its condition true.

This loop is the meaning of a join. It takes each row of the first table, and holds it beside each row of the second one:

```kotlin
for (c in customers)
    for (p in payments)
        if (p.customerId == c.id) emit(c, p)
```

Without the `if`, each row meets each other row. SQL calls this `CROSS JOIN`. Here it gives 4 x 6 = 24 pairs. With the `if`, five pairs stay:

| Customer | Payments that fit | Rows |
|---|---|---|
| Asha | 1 | 1 |
| Ben | 2 | 1 |
| Farid | 3, 4, 5 | 3 |
| Lena | none | 0 |

So count the partners before you run a join, and add them up. This rule finds most faults of a join:

- From a payment to its customer, each row finds one partner at most, because `customers.id` is a primary key. The number of rows cannot grow.
- From a customer to the payments, one row can find many partners. The customer comes many times.
- If you leave the condition out, you get each pair. In the course database, 37 payments and 8 merchants then give 296 rows.

Two or more joins work in the same way, one after the other. Each `JOIN ... ON` takes the rows that are ready, and looks for their partner in the next table.

The figure takes real rows of the course database, with other names: one card, its four payments, and the shops that got the money.

In the box, `customers c` gives the table the short name `c`. So `c.name` is the column `name` of `customers`.

Next action: write the two counts of the box on paper, and then run it."""

P2 = """A `LEFT JOIN` keeps each row of the first table. If a row has no partner, it comes one time, with NULL in each column of the second table.

The place of a condition decides what happens to these rows:

| Place | When it works | What it does with Lena |
|---|---|---|
| `ON` | While the database looks for partners | No payment fits, so she stays with ∅ |
| `WHERE` | After the join, on each finished row | `∅ >= '2026-04-01'` is unknown, so she goes |

`WHERE` keeps a row only if its condition is true. The lesson [The relational model, SELECT and NULL](#sql-01) showed the three answers: true, false and unknown.

This is the order of the meaning. PostgreSQL can work in another order, if the answer is the same.

So use this rule: a condition on the second table of a `LEFT JOIN` goes into `ON`. A condition on the first table stays in `WHERE`, because there you want to remove rows.

One condition on the second table belongs in `WHERE`: the search for the empty places. `WHERE p.id IS NULL` keeps only the rows with no partner. Test a column that is never NULL in a real row, such as the primary key. With `amount IS NULL`, a real payment with no amount looks like a missing payment.

The figure shows the same rule on the course database, with eight merchants and a condition on June.

`RIGHT JOIN` keeps each row of the second table, and `FULL JOIN` keeps the rows of both. On the small tables, `FULL JOIN` gave 7 rows: the five pairs, Lena, and payment 6.

Next action: run the box, and predict the number of rows of the second query."""

P3 = """`EXISTS` asks if there is a partner. `NOT EXISTS` asks if there is none. Both give each customer one time at most.

```sql letter.sql:3
SELECT name
FROM customers c
WHERE NOT EXISTS (
    SELECT 1 FROM payments p
    WHERE p.customer_id = c.id
      AND p.paid_on >= '2026-04-01');
```

Read it from the outside to the inside:

1. Take one customer, and call the row `c`.
2. Look for a payment with the number of this customer, and with a day since April.
3. If there is none, keep the name.

The inner query uses `c.id` of the outer one. So it is a correlated subquery, as in the lesson [Subqueries](#sql-05). Only the question "is there a row?" counts, so the inner `SELECT` can return anything. `SELECT 1` is a habit that says this to the reader.

These two questions have names in books and in query plans:

| Question | Name | SQL |
|---|---|---|
| Customers with a partner | Semi join | `EXISTS` |
| Customers with no partner | Anti join | `NOT EXISTS` |

In the course database, a join of customers with their cards gave 14 rows for 11 customers, because three of them have two cards. `EXISTS` gave 11 rows. `DISTINCT` after the join also gives 11, but the database then makes the copies first and removes them again.

Next action: run the box, and then take the day out of the inner query. Which name goes away?"""

P4 = """One NULL in the list of `NOT IN` makes the answer empty. `NOT IN` is a chain of small tests, and each one must be true:

```text
4 NOT IN (1, 3, NULL)

4 <> 1      true
4 <> 3      true
4 <> NULL   unknown
----------------------
all three   unknown
```

For Asha, the chain has `1 <> 1`, and this is false. One false test is enough, also beside an unknown one. So the full answer is false. Each customer gets false or unknown, and `WHERE` keeps neither of them.

`NOT EXISTS` has no such chain. It looks for a payment with `p.customer_id = c.id`. For payment 6, this condition is unknown, so the row does not count as a partner. Nothing else fits Lena, so the answer is a clear "there is none".

Three ways to write the same question, and what each one did with payment 6:

| Query | Rows | Safe? |
|---|---|---|
| `NOT IN (SELECT ...)` | 0 | No |
| `NOT IN (SELECT ... WHERE customer_id IS NOT NULL)` | 2 | Only while nobody removes this filter |
| `NOT EXISTS (...)` | 2 | Yes |

With 10,000 customers, the same query gave 400 names at first, and 0 after one payment with no account. So a test with old data stays green.

The figure follows one customer of the course database, Kofi, who has no account.

`IN` with no `NOT` does not have this trap in a `WHERE`. One true test is enough there, and an unknown one cannot take the row away.

Next action: run the box, and find the row that empties the list."""

P5 = """The loop says what a join means, but PostgreSQL uses quicker ways. `EXPLAIN` shows its choice and does not run the query.

For the question with `NOT EXISTS`, the plan on the 10,000 customers is this:

```text
Hash Anti Join
  Hash Cond: (c.id = p.customer_id)
  ->  Seq Scan on customers c
  ->  Hash
        ->  Seq Scan on payments p
              Filter: (paid_on >= '2026-04-01'::date)
```

Read it from the bottom. PostgreSQL reads the payments one time and keeps those since April. It puts them into a hash table. This is a table in memory with many places, and the customer number gives the place. Then each customer looks into one place.

`NOT IN` gives no join. Its plan is a scan of `customers` with the filter `NOT (ANY (id = (hashed SubPlan 1).col1))`, because the rule for NULL is different.

The figure shows what this saves. On a table with 1,000,478 payments and 2,500 merchants, the plain loop needed 17 seconds, and the hash join 0.11 seconds.

PostgreSQL has three ways to find the pairs:

| Way | How it works | Good when |
|---|---|---|
| Nested loop | For each row, look into the other table | One side is small, and the other side has an index |
| Hash join | Put one side, usually the smaller one, into a hash table | The condition has `=`, and no order is there |
| Merge join | Go through two sorted lists side by side | Both sides come in the right order already |

The lesson [Query execution](#store-09) builds all three.

Next action: run the two plans of the box, and look for the word Join in each one."""

P6 = """Ask first what one row of your answer is. Then the join follows:

| One row of the answer is ... | Take |
|---|---|
| a payment, with the name of its customer | `JOIN` |
| a customer with each payment, or with none | `LEFT JOIN` |
| a customer, only if there is a payment | `EXISTS` |
| a customer, only if there is no payment | `NOT EXISTS` |
| a row whose state is not in a short fixed list | `NOT IN ('failed', 'pending')` |

The last line is safe, because you typed the list and no NULL is in it. But if the column itself is NULL in a row, this row goes away too.

These rules come from the faults of this lesson:

| Do | Because |
|---|---|
| Count the partners before you run a join | One customer with three payments comes three times |
| Put a condition on the second table into `ON` | In `WHERE`, it removes the rows with no partner |
| Write `NOT EXISTS` for "no partner" | A NULL cannot break it |
| Look for one name that you know | Zero rows can be a fault and not good news |

`DISTINCT` hides copies, and it does not repair them. Ask first why a row comes two times.

A second cure stands in the table itself. If each row must have a partner, write `NOT NULL` on the foreign key. Then the table holds no empty one. This shop cannot do it, because it permits payments with no account.

Next action: do the lab. Each of its three files has one fault of this lesson."""

ANALOGY = ("At the party, the guests are the rows of `customers`, and the coats are the rows of `payments`. The number on a coat is the foreign key. "
           "The careful helper who names nobody, because of one wet paper, is `NOT IN`. The picture stops here: a person can look at the coat and see "
           "that it is not hers. A database has only the number, and the number is missing.")


def sections(figs, tries, refs):
    return [
        {"h": "A list with zero names", "q": "How can a list be empty when two names belong on it?", "next": "What does a join do with the rows of two tables?",
         "steps": [1, 5], "body": P0, "no_figure": "The film shows the empty list and the two tables. The table here has all rows.", "try": tries["zero"], "box": "analogy"},
        {"h": "A join gives pairs", "q": "What does a join do with the rows of two tables?", "next": "What happens to a row with no partner?",
         "steps": [6, 8], "still": "7.96", "body": P1, "figure": figs["pairs"], "refs": refs["join"], "try": tries["pairs"]},
        {"h": "Keep the row with no partner", "q": "What happens to a row with no partner?", "next": "What if you need only a yes or a no?",
         "steps": [9, 13], "still": "13.96", "body": P2, "figure": figs["on"], "refs": refs["join"], "try": tries["left"]},
        {"h": "Is there a partner?", "q": "What if you need only a yes or a no?", "next": "Why did the first query give zero names?",
         "steps": [14, 15], "still": "15.96", "body": P3, "no_figure": "One query, read in three steps. The film shows the same question with four people.", "refs": refs["exists"], "try": tries["exists"]},
        {"h": "One empty value in the list", "q": "Why did the first query give zero names?", "next": "How does the database find the pairs so quickly?",
         "steps": [16, 20], "still": "18.96", "body": P4, "figure": figs["null"], "refs": refs["exists"], "try": tries["null"]},
        {"h": "What the database does", "q": "How does the database find the pairs so quickly?", "next": "Which question do you take for your own list?",
         "steps": [21, 22], "still": "21.96", "body": P5, "figure": figs["times"], "refs": refs["plan"], "try": tries["plan"], "box": "world"},
        {"h": "When to use which", "q": "Which question do you take for your own list?", "next": "Repair three queries that look right",
         "steps": [23, 25], "still": "24.96", "body": P6, "no_figure": "Questions with an answer and rules with a reason are tables.", "try": tries["own"], "box": "mistake", "terminal": {"dir": "my-project"}},
    ]
