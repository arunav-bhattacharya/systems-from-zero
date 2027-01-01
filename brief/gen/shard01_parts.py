"""The eight parts of lesson shard-01: one part for each chapter of the film (videos/films/shard-01), with Alice, the twelve cards, shop 42 and the
same numbers. The film tells the story, the stage is the map, and these texts are the work at the desk."""

P0 = """When you split data over servers by date, each new row goes to the same server. Equal disks do not show this. Look at the new rows too.

A database server is a computer that keeps tables and answers questions. Fernpay had one, and it had two limits:

| What | Needed | One server |
|---|---|---|
| Disk for one year | 20 TB | 20 TB, full |
| Payments in the busiest second | 20,000 | 8,000 |

So Alice put three months on each of four servers. After four days, she looked at two graphs:

| Server | Months | Disk | Of 100 new payments |
|---|---|---|---|
| 1 | January to March | 5 TB | 0 |
| 2 | April to June | 5 TB | 0 |
| 3 | July to September | 5 TB | 0 |
| 4 | October to December | 5 TB | 100 |

Both graphs are right. The disk shows the payments of a year. The work shows the payments of this second.

Why not simply add copies? A copy is another server with the same rows, and it makes each change too:

| | Disk of each one | New payments for each one |
|---|---|---|
| one server and three copies | 20 TB | 20,000 in a second |
| four servers, cut and equal | 5 TB | 5,000 in a second |

In a test, a program paid COPYROWS times on a server with a copy. Then the copy had the same COPYROWS new payments, and the same size. Copies help with many questions, and when a computer breaks. They do not help with too many new rows.

In the boxes, `on 1` opens `psql`, the console of PostgreSQL, on server 1. `exec -T` runs it in the container of this server and lets it read from the box. `-U sfz` is the name of the login, and `-c` runs one command. `-q` hides short messages, and `-At` prints only the values. The line with `/dev/null` keeps a command from eating the next lines that you paste.

Next action: start four servers, and see that they do not know each other."""

P1 = """Give each payment one place, and let one value of the payment choose this place.

The words:

| Word | Meaning |
|---|---|
| shard | the rows of one server. Each row is in one shard only |
| shard key | the value of a row that chooses its shard |

Other names for the same things are partition and partition key.

Who chooses? Not PostgreSQL. Each of the four servers is a normal database, and there is no list of the others in it. The program chooses, before it sends the row:

```java
int serverFor(LocalDate day) {
  return (day.getMonthValue() - 1)
    / 3 + 1;
}
```

```kotlin
fun serverFor(day: LocalDate) =
  (day.monthValue - 1) / 3 + 1
```

A division of whole numbers cuts off what is after the point. So 2 / 3 is 0:

| Date | Month | Minus 1, divided by 3 | Plus 1 |
|---|---|---|---|
| 3 March | 3 | 2 / 3 = 0 | server 1 |
| 5 October | 10 | 9 / 3 = 3 | server 4 |

The program has one connection to each server, and takes the one with this number.

This function can stand at three places:

1. In the program, as here. This is the simplest one. Notion does it this way with the number of the workspace.
2. In a small program between the app and the servers, a proxy. Then many programs can use the same rule.
3. In the database system itself. MongoDB and Cassandra do this for you.

The rule is the same at each place. And it must be the same in each program. With different rules, one program does not find the rows of the other.

Be careful with the time zone. In a test, the program had the time zone of New York, and the split had UTC. The sum of March then had 404 payments, and not 407. Three payments of the last evening in March were on server 2, and nobody asked it. So use UTC on both sides.

Next action: run the function for some months, and send a payment to the server that it gives you."""

P2 = """A split by date is a split by range: each server has all values from here to there. Questions about a stretch of time get easy, and new rows go to one place.

Alice had good reasons for it:

- Each month had a table of its own already, as the documentation of PostgreSQL shows it for large tables. She only moved these tables. The rule for the invoice worked only inside one of them, and it is the same now.
- All payments of 3 March are on server 1. One server answers.
- An old month goes away as a full table. In a test, `DROP TABLE` for 169,864 payments took DROPMS ms, and `DELETE` of the same rows DELMS ms. Be careful: both delete the payments for ever.

The price comes with the payments of today. Here are the twelve cards:

| Cards | Date | Server |
|---|---|---|
| 6001 to 6012 | 5 October 2026 | 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4 |
| 2001 to 2004 | 3 March 2026 | 1, 1, 1, 1 |

It is the same with each value that grows with the time. Examples are a payment number that counts up, and a UUIDv7, which begins with the time. The manual of MongoDB says it too: when the shard key always increases, all new rows go to the last range.

More servers do not help. You can cut the last range in two, but the next payment is again later than all others.

Why was the test green? Look at the same four servers, with 15,000 payments in each second:

| Days of the payments | Server 1 | 2 | 3 | 4 | Saved in a second | Wait after 10 s |
|---|---|---|---|---|---|---|
| a full year | 24.6 | 25.2 | 25.0 | 25.2 | 14,998 | YWAIT |
| only today | 0 | 0 | 0 | 100 | DSAVED | DWAIT |

The four middle columns say how many of 100 payments go there.

Next action: run both tests in small, and look at the two counts."""

P3 = """Mix the value first, and the new rows go to all servers. But then neighbours do not live together any more, and many questions go to all servers too.

A hash function makes a number from a text. The same text always gives the same number, and a small change gives quite another one. Here it is the first two bytes of the MD5 of the payment number, so a number from 0 to 65,535.

Then divide by 4, and take what is left. Programmers write `hash % 4`, and say "mod 4":

| Payment | Hash | Last two digits | Left after : 4 | Server |
|---|---|---|---|---|
| 6001 | 59,928 | 28 = 7 x 4 | 0 | 1 |
| 6002 | 19,201 | 01 | 1 | 2 |
| 6003 | 31,435 | 35 = 8 x 4 + 3 | 3 | 4 |
| 6004 | 25,454 | 54 = 13 x 4 + 2 | 2 | 3 |

The twelve cards go to the servers as 4, 2, 3, 3. For the 10,000 payments from 6001 on, it is 2,532, 2,452, 2,479 and 2,537.

Is the payment number alone enough? `number % 4` gives exactly 2,500 each, if no number is missing. But with the numbers 6004, 6008, 6012, all 10,000 go to server 1. With the hash, each server got 2,476 to 2,546.

Use a hash that is the same in each program and after each new start. In Java and Kotlin, a hash can be negative, and then `%` gives a negative number. `Math.floorMod(hash, 4)` is right.

Now the price:

| By the hash of the payment number | What happens |
|---|---|
| All payments of 3 March | all four servers. With one server that waits 200 ms: 211 ms, and 0.7 ms by date |
| The same invoice two times | payment 6013 goes to server 4 and 6014 to server 1. Both say `INSERT 0 1` |
| A server with the number 5 | 7,947 of 10,000 payments need another place |

The rule against a double payment is `UNIQUE (shop_id, invoice)`. Each server checks it only in its own rows. A rule over all servers does not exist in four normal databases. By date, there is a small gap too: one tap just before midnight on 30 September and one after it go to two servers. With a table for each month, this gap comes each month.

More about the fifth server is in the lesson "Rebalancing and request routing".

Next action: run the box, and pay one invoice two times."""

P4 = """Write down the questions of the app before you choose the shard key. Take the value that most of them name.

These are the ten questions of Alice. Most of them are `SELECT`, and each one names `shop_id` but the last one. The numbers say how many servers must answer:

| No. | Question | Condition in SQL | Date | Hash | Shop |
|---|---|---|---|---|---|
| 1 | save a payment | `INSERT` | 1 | 1 | 1 |
| 2 | payments of one day | shop and `paid_at` | 1 | 4 | 1 |
| 3 | sum of March | shop and `paid_at` | 1 | 4 | 1 |
| 4 | one payment | shop and `id` | 4 | 1 | 1 |
| 5 | give money back | `UPDATE`, shop and `id` | 4 | 1 | 1 |
| 6 | is this invoice paid? | shop and `invoice` | 4 | 4 | 1 |
| 7 | the 20 largest | shop, `ORDER BY amount DESC LIMIT 20` | 4 | 4 | 1 |
| 8 | the full year | shop | 4 | 4 | 1 |
| 9 | money that went back | shop, `refunded > 0` | 4 | 4 | 1 |
| 10 | all shops, 3 March | `paid_at` | 1 | 4 | 4 |

Why does question 4 need the shop too? Without it, the program does not know the server. A person in the app is logged in as a shop, so the program has this value.

So the function gets the shop, and the hash of the shop gives the server. Shop 42 has the hash 41,424, and 24 = 6 x 4, so it lives on server 1. Now the later tap of the customer gets an error:

```text
ERROR:  duplicate key value violates
  unique constraint
```

The program shows "paid already" for it.

Some things are hard after each split:

- A `JOIN` of rows on two servers. The program must read both sides and put them together.
- A change on two servers. If one of them stops in the middle, only half is done. See the lesson on two-phase commit.
- The 20 largest payments of all shops. Each server gives its 20 largest, and the program sorts these 80 and takes 20. Five from each server is wrong: all 20 can be on one server.

Next action: run the box. Ask for one shop, and then for one day."""

P5 = """A hash gives each server about the same number of shops. It does not give them the same work, because shops are not equal.

The test data has 1,000 shops. The largest one makes 13.4 of 100 payments, the next one half of it, and the third one a third of it.

| Server | Shops, by hash | Of 100 payments | Shops, by the list | Of 100 payments |
|---|---|---|---|---|
| 1 | 239 | 30.5 | 243 | 25.1 |
| 2 | 255 | 19.8 | 252 | 24.8 |
| 3 | 254 | 23.3 | 253 | 24.9 |
| 4 | 252 | 26.4 | 252 | 25.2 |

The list is a table with two columns, `shop_id` and `server`. This is how Alice fills it:

1. Count the payments of each shop in the last weeks.
2. Sort the shops, the largest one first.
3. Give each shop to the server with the least work until now.

The list lives in one small database, with a copy and a backup, because without the list nobody finds a shop. Each program keeps it in its memory. Two dangers:

- A shop has no entry. Stop with an error, and do not guess a server. A new shop gets its entry when it opens its account.
- One program has an old list. It saves at the wrong server, and there, the check of the invoice finds nothing. So all programs must change at the same moment.

When does a shop need a server of its own? Compare its payments with the limit of one server. This was the sale of shop 42 in the test, with 18,000 payments in each second. The table shows one of three runs:

| Shop 42 lives | Work of its server | The small shops of server 1 wait |
|---|---|---|
| on server 1, with others | 100 of 100 | SHARED ms |
| alone on server 5 | OWNBUSY of 100 | OWNWAIT ms |

The entry in the list is the last step, and not the first one:

1. Copy all payments of shop 42 to server 5.
2. Stop the payments of this shop for some seconds.
3. Copy what came in meanwhile, and compare both sides.
4. Change the entry, and let the shop pay again.

If you change the entry first, the program does not find the old payments. Shopify moves its shops in this order too, with a short stop at the end. This move was not a part of the test.

Some companies give such a customer all programs and databases alone. This is a cell. AWS counts it like this: if one of 10 cells fails, 90 of 100 requests feel nothing.

If one shop needs more than a full server, a list does not help: cut the shop itself. This is in the lesson "Partitioning: consistent hashing and hot keys".

Next action: run the box, and compare the two lists of numbers."""

P6 = """A new rule works at once for new payments. The old payments must move, and until then, they are at the old place.

1. Make new tables on the four servers, and the list.
2. Let each question and each invoice check look at both places, the new and the old one. If not, somebody can pay an invoice of March again.
3. Only then, save each new payment at the server of its shop. Now the queue at server 4 ends. All programs must change at the same moment. One that still saves by date sends the two taps of a customer to two servers.
4. Move the old payments of one shop after the other, when the servers have time.
5. Compare each shop: the number of payments, the sum, and the server. Only then, leave the old place.

Look at the disks first: during the move, the rows are there two times. At Fernpay, this is 5 TB old and 5 TB new on each disk of 20 TB.

Equal totals do not prove that each row is at the right place. So the box also counts the rows on a wrong server. In real life, compare each row too, for example with a hash of all its values.

When all shops are ready, delete the old tables. Be careful: this cannot be taken back, so make a backup first.

In the test, 2,000,000 payments moved in MOVES seconds. Then both sides were equal: 2,000,000 payments and MOVESUM dollars. Each shop had the same sum too.

That was the easy case, because nobody paid during the move. In real life, a row can change while it moves. Notion wrote each change also into a list, and made it at the new place again. The copy of their old data needed about three days. The lesson "Rebalancing and request routing" shows how this goes.

Now look at all parts together. This is the way of one payment of shop 42:

| Step | Who | What |
|---|---|---|
| 1 | program | looks into the list: shop 42, server 1 |
| 2 | server 1 | checks the invoice, and saves the row |
| 3 | copy of server 1 | makes the same change |

The question of the bank takes another way. The program asks all four at the same time, waits for the last one, and adds up.

A split does not replace the copies. If one server breaks, about one quarter of the payments stop, until its copy takes over.

Next action: run the box. It moves 200,003 payments, compares all, and then empties the old table of the lab."""

P7 = """Split only when the largest server that you can get is too small. Until then, three simpler things help.

The first one is a larger server. This is one server with 2,000,000 payments in the test. Each payment is one new row:

| Processors | Payments in a second, two runs |
|---|---|
| 1 | P1A and P1B |
| 2 | P2A and P2B |
| 4 | P4A and P4B |

Do not take these numbers for your app. The disk here is quick, and the payment is one simple row. At Fernpay, each payment changes ten rows, so there, one server was too small. Measure your own.

The next one is a table for each month, in one database. PostgreSQL calls this partitioning:

- The program sees one table. PostgreSQL finds the month by itself, so a question about 3 March reads only the table of March.
- An old month goes away with one command.
- There is a limit: a `UNIQUE` rule over the full table must contain the date. So `UNIQUE (shop_id, invoice)` works only inside each month. The same invoice in September and in October passes. The program must look into the other months too.

The documentation gives a rule for the size: it helps when the table is larger than the memory of the server.

The last one is files. One month had MONTHDB in the table with its indexes, and MONTHFILE MB as a packed file. You can still read it for the tax office, but no longer with a quick question. Before you delete the month from the database, read the file back into an empty table and count. And ask how many years the law in your country wants you to keep payments.

If you do split, this is the order:

| Do | Because |
|---|---|
| Write down ten questions first | the shard key must be in most of them |
| Test with the rows of today | old rows hide a busy server |
| Look at the work of each server | equal disks can hide it |
| Do not take a value that grows with the time | all new rows go to one server |

Next action: run the last box. Then take your busiest table, write down ten questions, and say where the rows of today go."""

ANALOGY = ("Hundreds of parents stand before four desks at a school. With the first letter of the family name, desk four has a long queue, because many names begin with S. With the last two digits of the telephone number, all queues are equal.\n\n"
           "But then the head teacher needs all families from A to C. With the letters, they stand at one desk. With the digits, somebody must ask all four.\n\n"
           "The picture stops here. The day at the school ends. New payments come for ever, and with a split by date, each one is the newest.")


def sections(figs, tries, refs):
    return [
        {"h": "One server has all the work", "q": "Why do four servers save no more than one?", "next": "Which row goes to which server?",
         "steps": [1, 4], "body": P0, "figure": figs["all"], "refs": refs["repl"], "try": tries["start"]},
        {"h": "Cut the rows", "q": "Which row goes to which server, and who knows it?", "next": "What does a split by date do?",
         "steps": [5, 8], "still": "8.96", "body": P1, "figure": figs["cut"], "refs": refs["notion"], "try": tries["choose"], "box": "analogy"},
        {"h": "Split by date", "q": "What does a split by date do with the rows of today?", "next": "How do new rows go to all servers?",
         "steps": [9, 11], "still": "10.96", "body": P2, "figure": figs["test"], "refs": refs["range"], "try": tries["date"], "box": "mistake"},
        {"h": "Split by hash", "q": "How do new rows go to all servers, and what does it cost?", "next": "Which value is the right one?",
         "steps": [12, 16], "still": "14.96", "body": P3, "figure": figs["twice"], "refs": refs["hash"], "try": tries["hash"]},
        {"h": "Split by shop", "q": "Which value is the right one for this app?", "next": "What if one shop is much larger?",
         "steps": [17, 19], "still": "18.96", "body": P4, "figure": figs["ten"], "refs": refs["key"], "try": tries["shop"]},
        {"h": "One very large shop", "q": "What if one shop is much larger than the others?", "next": "Who moves the old payments?",
         "steps": [20, 22], "still": "21.96", "body": P5, "figure": figs["list"], "refs": refs["cell"], "try": tries["list"]},
        {"h": "Bring the old payments home", "q": "How do the old payments get to their new places?", "next": "Do you need a split at all?",
         "steps": [23, 25], "still": "25.96", "body": P6, "figure": figs["move"], "refs": refs["move"], "try": tries["move"]},
        {"h": "When you do not split", "q": "What is enough for most apps?", "next": "Build both ways in the lab",
         "steps": [26, 28], "still": "28.96", "body": P7, "figure": figs["one"], "refs": refs["month"], "try": tries["month"], "box": "world"},
    ]
