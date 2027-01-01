# The plan of a query: storyboard

**Claim:** An index helps when the question names its first column, and the pages in the plan tell you if it did.

**The idea:** Grace has an index with the shop and the date in it, and the statement of one shop still reads the whole table. A telephone book shows one time, in steps 3 to 5, why: it begins with the last name, and the question has only the first name. Then she asks the database. She reads a small plan from the bottom, learns four numbers, and finds the fault in the slow plan. She tries two orders of the columns, adds the amount to the index, and makes a small index for the open payments. At the end come three more reasons why an index is ignored, and the price of ten indexes.

| Real thing | In the story |
|---|---|
| The index | The telephone book |
| The first column, the customer | The last name |
| The second column, the shop | The first name |
| The question with only the shop | All people with the name Anna |
| A new index that begins with the shop | A second book, sorted by the first name |

## Where the comparison stops

1. A telephone book is printed one time. An index gets each new row, so a second index costs time all day.
2. The tables are made for this lesson: 10,000,000 payments of one year, 500,000 customers, 2,000 shops. All outputs are real runs in PostgreSQL 18 in Docker on a Mac, with its normal settings.
3. The disk of the test is held at 500 MB in a second. Many disks in a cloud are slower, and the disk of a new computer is quicker. The times change from run to run.
4. PostgreSQL 18 can also use an index without its first column. It jumps from value to value, and this helps when there are few values. With 500,000 customers, it reads the whole index.
5. With narrow indexes, wide rows or other settings, PostgreSQL can choose to read the whole index and not the table. On this computer, this was quicker than the scan, but it was still about 50,000 pages.
6. In steps 13 and 21, Grace works in a copy of the database, and she switches off a kind of scan for one test. Do not do this in a service.
7. An Index Only Scan still goes to the table for a row that changed a short time ago, until the database cleans up (VACUUM).
8. One million new rows in step 22 go into an empty table with no limit for the disk.
9. With CONCURRENTLY, the index itself takes longer to make: about 7 seconds and not 5 in the test.
10. The uses in step 23 come from a test with 278 questions.
11. The six entries in steps 6 and 16 are an example. The names, the shops and the numbers are invented.

## Steps

| Step | Title | View | About |
|---|---|---|---|
| 1 | The index is there, and nobody uses it |  | 42 s |
| 2 | The table and its index |  | 43 s |
| 3 | A telephone book |  | 25 s |
| 4 | All people with the name Anna |  | 25 s |
| 5 | A second book |  | 23 s |
| 6 | The shop is in many places |  | 43 s |
| 7 | Ask the database |  | 28 s |
| 8 | Read it from the bottom |  | 32 s |
| 9 | Count the pages |  | 38 s |
| 10 | Now the slow question |  | 27 s |
| 11 | How many rows did it throw away? |  | 35 s |
| 12 | Four numbers for each step |  | 31 s |
| 13 | Why the database says no |  | 47 s |
| 14 | First try: the date in front |  | 37 s |
| 15 | The shop in front |  | 28 s |
| 16 | What is equal comes first |  | 43 s |
| 17 | Save the way to the table |  | 43 s |
| 18 | An index for some rows |  | 37 s |
| 19 | A function hides the column |  | 34 s |
| 20 | The order starts at the front |  | 34 s |
| 21 | Sometimes the database is right |  | 37 s |
| 22 | An index for each question? |  | 30 s |
| 23 | The index that nobody asks |  | 36 s |
| 24 | From the question to the rows |  | 22 s |
| 25 | When you need no index |  | 26 s |
| 26 | Dos and don’ts |  | 34 s |
| 27 | The statement is there, and your turn |  | 35 s |

Total: about 15:16.

### 1. The index is there, and nobody uses it

**Picture:** Grace at her desk in the office, a laptop in front of her. The window of the laptop: the statement of December for shop 1000, and a wheel that turns for nearly three seconds. Then a line: the index, with the shop and the date in it. Behind the scene: a wall with many small doors in exact rows, and 12 red doors spread over the full wall. A person with a list walks from one to the next. Expected: “400 entries, one place”. Wrong: “All rows read”. At the title, the 12 doors stand side by side in one short green row.

1. A shop asks for its December statement, a list of its payments. This takes nearly three seconds.
2. Grace knows a cure: an index, a sorted list beside the table, with a quick way to each value.
3. She looks, and an index is already there. The shop and the date are both in it.
4. But each statement still takes nearly three seconds, and no error comes.
5. In this index, the rows of one shop lie far apart. So the database reads the whole table.
6. The topic is the plan of a query: the steps that the database takes to find your rows.
7. In this video, you read such a plan, and you make an index that really helps.

### 2. The table and its index

**Picture:** Grace, a round portrait. Her terminal: \d payments, and below it the two lines of the indexes: payments_pkey PRIMARY KEY (payment_no) and payments_customer_idx (customer_id, shop_id, paid_at). Beside it a card: 10,000,000 payments, 500,000 customers, 2,000 shops. Then the statement: shop 1000, December 2026, 400 rows, two columns: time and amount.

1. Grace is a developer at Fernpay, the payment app. Its table has ten million payments of one year.
2. They come from five hundred thousand customers, and they go to two thousand shops.
3. The statement is for shop one thousand. In December, it has four hundred payments.
4. For each one, the statement shows the time and the amount, and the newest one comes first.
5. Grace asks the database which indexes the table has.
6. One of them has three columns: the customer, the shop, and the time of the payment.
7. Somebody made it for another list: all payments of one customer.
8. Two of these columns are in the question of Grace too. So why does it not help?

### 3. A telephone book

**Picture:** An old thick telephone book on a small table, open. Two columns of names: “Miller, Adam”, “Miller, Anna”, “Miller, Ben” stand one below the other in green. A hand opens the book near the middle and goes to M.

1. Think of an old telephone book. It is sorted by the last name, and then by the first name.
2. You look for all people with the last name Miller. You open the book at the letter M.
3. All the Millers stand one after the other, and soon you have them all.
4. With the first name too, it is even quicker, because the Millers are sorted again inside.

### 4. All people with the name Anna

**Picture:** The same book. The question on a small paper: “all Annas”. One Anna lights up in red on each of many pages: “Adams, Anna”, “Baker, Anna”, “Miller, Anna”, “Young, Anna”. The hand turns page after page. At the edge of the picture a small second book: sorted by first name.

1. Now you look for all people with the first name Anna. Where do you open the book?
2. One Anna is with the letter A, the next one with B, and one with Y. They are everywhere.
3. The first name is in the book. But the order begins with the last name.
4. So the order does not help you, and you read the book from the start to the end.

### 5. A second book

**Picture:** The thick book and beside it a second one, with another colour: sorted by the first name. It is open at A: “Anna Adams”, “Anna Baker”, “Anna Young”, one below the other, in green. Then a new person comes with a paper, and a hand writes the name into the first book and into the second one.

1. What helps? A second book with the same people, sorted by the first name.
2. There, all the Annas stand one after the other, and you open only one place.
3. But this book has a price. When a new person comes, you must write the name into both books.
4. So you do not make a third book when nobody asks for it.

### 6. The shop is in many places

**Picture:** Six entries as a list with three columns: customer, shop, day. 1, 7, 10 December. 1, 1000, 12 December. 2, 30, 3 December. 2, 1000, 20 December. 3, 12, 15 December. 3, 1000, 5 December. First the group “customer 1” gets a green frame. Then the three lines with shop 1000 get red: lines 2, 4 and 6. Below: 400 payments of 400 customers: 400 places.

1. An index with more than one column has the same kind of order. Here are six entries as an example.
2. They are sorted by the customer first, then by the shop, and then by the day.
3. All payments of customer one stand side by side. This is what the other list needs.
4. But shop one thousand is in line two, in line four, and in line six.
5. In the real table, the four hundred payments come from four hundred different customers.
6. So they lie in four hundred places of the index.
7. But the question names no customer, so the database does not know where to begin.
8. This is only an idea. Now Grace wants a proof.

### 7. Ask the database

**Picture:** The terminal. Grace types EXPLAIN (ANALYZE, COSTS OFF) and the small query: SELECT paid_at, amount FROM payments WHERE customer_id = 4242 ORDER BY paid_at DESC. Two small cards come, each at its word: EXPLAIN: show the plan. ANALYZE: run it, and count. COSTS OFF stays small and grey in the command, and the voice does not explain it.

1. The database can tell you what it does. You write the word EXPLAIN before your query.
2. Then you do not get the rows. You get the plan, with one part for each step.
3. The word ANALYZE means: really run the query, and count the work of each step.
4. So be careful with a query that changes rows. With this word, it really changes them.
5. Grace begins with a quick question: all payments of customer forty-two forty-two.

### 8. Read it from the bottom

**Picture:** The real plan, two steps, the other lines as “...”: Sort (rows=14.00), Sort Key: paid_at DESC, and below it, further to the right: Index Scan using payments_customer_idx (rows=14.00), Index Cond: (customer_id = 4242). First the lower step lights up. Then 14 small rows go up along an arrow into the Sort. Then the finished list leaves at the top.

1. This plan has two steps. Which one runs first?
2. Not the top one. Begin with the step furthest to the right. Here, it is the lowest one.
3. It is called Index Scan. It goes down the index to customer forty-two forty-two.
4. It finds fourteen payments, and it gives them to the step above.
5. This step is the sort. It gets the fourteen rows, and it puts the newest one first.
6. So you read a plan from the bottom to the top, because the rows go this way.

### 9. Count the pages

**Picture:** The line Buffers: shared hit=4 read=14 of the Index Scan, large. hit = already in the memory, read = from outside. An index as a small tree with four levels: 4 pages light up, one in each level. Then 14 pages of the table, one row in each. The sum: 4 + 14 = 18.

1. One more line is important. It begins with the word Buffers.
2. A table and an index are files of pages. A page is a block of eight kilobytes.
3. Buffers counts how many pages this step used. Here, it is eighteen.
4. Where do they come from? An index is a tree, and this one has four levels.
5. So the way down takes four pages. There, it finds fourteen addresses: on which page each row lies.
6. Here, each row lies on another page of the table. Four and fourteen is eighteen.
7. Grace counts pages and not time, because the time changes from run to run.

### 10. Now the slow question

**Picture:** The terminal: the statement with EXPLAIN (ANALYZE, COSTS OFF). The real plan with its three steps, one indented below the other: Gather Merge, Sort, Parallel Seq Scan on payments. The lowest one gets red. The filter line stands there in short form with “...”. Beside it: the name payments_customer_idx, grey, with a cross: it is in no line.

1. Now Grace asks for the plan of the statement: shop one thousand, in December.
2. She begins at the bottom again. The lowest step is a Seq Scan. Seq is short for sequential.
3. It means: read the table from the start to the end, and look at each row.
4. The two steps above it sort the rows, and put them together.
5. And the index? Its name is in no line of this plan.

### 11. How many rows did it throw away?

**Picture:** Three lines out of the plan: rows=133.33 loops=3, and Rows Removed by Filter: 3333200. Three workers with one third of the table each. Calculation, one line at a time: 133.33 x 3 = 400 rows that stay. 3,333,200 x 3 = 9,999,600 rows that go. Together 10,000,000.

1. The plan says about one hundred thirty-three rows. But the statement has four hundred. Why?
2. Look at the word loops. It says how many times this step ran. Here, it is three.
3. Her database is PostgreSQL. For this table, it uses three processes, and each one reads a part.
4. The number of rows is the average for one of them. So multiply it by three: four hundred.
5. Rows Removed by Filter says how many rows a step read and threw away.
6. Each process threw away more than three million. Together, it is nearly ten million.

### 12. Four numbers for each step

**Picture:** A table with four lines and two columns, customer 4242 and shop 1000: rows that stay (14, 400), loops (1, 3), rows removed (0, 9,999,600), pages (18, 222,272). The last two numbers of the right column are red.

1. Look for four numbers in each step of a plan.
2. Rows: how many come out? Loops: how many times did the step run?
3. Removed: how many rows did it read for nothing? And Buffers: how many pages did it use?
4. The question for one customer used eighteen pages, and it threw away no row.
5. The statement used more than two hundred twenty-two thousand. This is the whole table.
6. Many removed rows are the best hint. They say: here, a good index can help.

### 13. Why the database says no

**Picture:** Left: the index as one long row of pages, with 400 red points spread over it. Below: the database goes through all of it: 49,674 pages. A small calculation: 1 page in order = 1, 1 jump = 4, so the guess is 325,000 for the index and 296,000 for the table. Then the real times: 0.3 s and 2.6 s. Right: the test table with one customer: one short row, one green place. Between them the sentence: same question, same index.

1. Why does the database not take the index that is there? In a copy, Grace forbids the Seq Scan.
2. Now it uses the index, but it reads all of it, from the first page to the last one.
3. These are about fifty thousand pages.
4. Why not take this way? The database reads the table in order, but in the index it expects jumps.
5. It counts a jump as four pages in order. So it guessed that the index is more work.
6. In this test, the guess was wrong: the index was quicker. But fifty thousand pages are too many.
7. Why did nobody see this before? The table for the tests has only one customer.
8. There, the database goes to this customer, then to the shop, and it is quick.

### 14. First try: the date in front

**Picture:** The terminal: CREATE INDEX payments_day_shop ON payments (paid_at, shop_id); Then the plan: Index Scan Backward using payments_day_shop, Index Cond with both columns in short form, Buffers: shared hit=3652. The index as a long row with the days 1 to 31 December: one wide blue band, and in it 400 small green points.

1. So Grace needs another index, without the customer. Two columns are left: the date and the shop.
2. Which one comes first? First try: the date, because the statement is for one month.
3. The plan looks good now. It says Index Scan, and it names both columns.
4. But look at the pages. It still needs more than three thousand six hundred.
5. All shops have payments in December. In this index, they are mixed.
6. So the database goes through nearly eight hundred fifty thousand entries: all of December.
7. The name Index Scan is not enough. Always look at the number of pages too.

### 15. The shop in front

**Picture:** The terminal: CREATE INDEX payments_shop_idx ON payments (shop_id, paid_at); The index as a long row with shops: 999, 1000, 1001. Shop 1000 is one short block, and inside it the months stand in order. December is the green end of the block. Count: 5 pages of the index, 395 pages of the table, together 400.

1. Second try: Grace puts the shop first, and then the date.
2. Now all payments of shop one thousand stand side by side, and inside, the dates are in order.
3. So December is one place. The database goes down to it, and it reads four hundred entries.
4. For this, it needs only five pages of the index.
5. The rows themselves lie on three hundred ninety-five pages of the table.
6. Together, these are four hundred pages.

### 16. What is equal comes first

**Picture:** The six entries again, two lists side by side. Left, sorted by day: 3, 5, 10, 12, 15, 20 December, shop 1000 is in lines 2, 4 and 6. Right, sorted by shop: 7, 12, 30, and then three times 1000 with 5, 12, 20 December: one green block. Below, the query in two parts: shop_id = 1000 (equal), paid_at from ... to ... (range).

1. Why does this order work? Look at the six entries again, now without the customer.
2. Sort them by the day. Then shop one thousand is in line two, four and six.
3. Sort them by the shop. Now its three lines stand together, and their days are in order.
4. The question has two parts. The shop is equal to one value.
5. The date lies between two values: this is a range.
6. One equal value gives one block. Inside this block, a range is one piece of it.
7. But with the range in front, all shops of the month are mixed.
8. So this is the rule: first the columns with one equal value, then the column with the range.

### 17. Save the way to the table

**Picture:** One entry of the index: shop 1000, 31 December 21:58, address of the row. An arrow goes to the table to get the amount: 9401. Four hundred such arrows. Then the terminal: CREATE INDEX ... (shop_id, paid_at) INCLUDE (amount); The entry gets one more field: 9401. The arrows go away. The plan: Index Only Scan, Heap Fetches: 0, 7 pages. A small line: “a row that just changed still needs a trip to the table”.

1. Of these four hundred pages, nearly all are pages of the table. Why does the database go there?
2. The statement shows the time and the amount. The time is in the index, but the amount is not.
3. So it goes to the table for each payment, only to get the amount.
4. Grace makes the index again, and she adds the amount with the word INCLUDE.
5. The amount does not change the order. It only travels in each entry.
6. Now the plan says Index Only Scan. All that the statement needs is in the index.
7. It uses seven pages, and not four hundred.
8. The price is room on the disk: the index gets more than one quarter larger.

### 18. An index for some rows

**Picture:** A long row of 100 payments: 99 grey “done”, one blue “open”. The terminal: CREATE INDEX payments_open_idx ON payments (paid_at) WHERE status = 'open'; Two bars on one scale: an index with all rows 301 MB, an index with the open ones 2 MB. Below both: the same search, 18 pages and 17 pages.

1. Each morning, the support team looks at the open payments, the oldest ones first.
2. Of one hundred payments, ninety-nine are done, and only one is open.
3. An index with all ten million rows helps, but ninety-nine of one hundred entries are for nothing.
4. So Grace writes a condition behind the index: only the rows that are open.
5. This is called a partial index. It has one hundred thousand entries, and not ten million.
6. It needs two megabytes, not three hundred. The search needs as few pages as with the large one.
7. But it answers only questions that name the same condition.

### 19. A function hides the column

**Picture:** Left: the sorted index of emails, as they were typed: “Person4242@example.com”. The question: lower(email) = 'person4242@example.com'. A machine “lower” stands between the index and the question. The plan: Seq Scan on customers. Then the cure: a second list, sorted by lower(email), and the plan: Index Scan, 4 pages.

1. You know one reason now why an index is ignored: the question does not name its first column.
2. The second reason is a function. People type their emails with large and small letters.
3. So the query changes each email to small letters, and then it compares.
4. But the index is sorted by the email as it was typed. It does not know the changed value.
5. So the database reads the whole table, and it changes each email.
6. The cure: make an index on the result of the function. Then four pages are enough.

### 20. The order starts at the front

**Picture:** The sorted list of phone numbers: +1555000..., +1555001..., and the last four digits 4242 marked in red in many places. The question: “ends with 4242”. The plan: Seq Scan. Then the same numbers turned around: 2424..., side by side, green.

1. The third reason: you know only the end of a value.
2. A customer calls, and tells only the last four digits of the phone number.
3. The index on the phone number is sorted from the first digit on, like the names in the book.
4. So the numbers with this end are in many places, and the database reads the whole table.
5. If you often ask this, make an index on the number, written from the end to the front.
6. Turn the digits of the question too. Forty-two forty-two becomes twenty-four twenty-four.

### 21. Sometimes the database is right

**Picture:** The question: all payments of 50 euros or more: 5,052,316 rows, half of the table. Two ways on one scale: the scan: 222,272 pages, 2.5 s. The index, with the scan switched off in the copy: 5,045,509 looks at pages, 74 s. The scan gets the green tick.

1. The fourth reason is a good one. Grace wants a list of all payments of fifty euros or more.
2. Grace makes an index on the amount. But the plan still says Seq Scan. Is the database wrong?
3. Half of all payments are that large. So each page of the table has many of them.
4. The scan reads each page one time. It needs less than three seconds.
5. In the copy, Grace forces the index. It goes to the table five million times, for over one minute.
6. An index is for a few rows out of many. So the database was right.

### 22. An index for each question?

**Picture:** One new payment and eleven arrows: into the table, and into ten trees. Two bars on one scale for one million new payments: one index 0.9 s, ten indexes 19 s (the middle one of five runs). Below, small: the written log 262 MB and 1,227 MB.

1. So why does Grace not make ten indexes, one for each question?
2. A new payment goes into the table. Then it goes into each index, at the right place.
3. With ten indexes, this is one row and ten entries: eleven places to write.
4. Grace puts one million payments into an empty table with one index. It takes about one second.
5. With ten indexes, it takes about nineteen seconds.
6. Each index makes some questions quick, and each new row slower.

### 23. The index that nobody asks

**Picture:** The terminal: SELECT indexrelname, idx_scan FROM pg_stat_user_indexes ... The result as a table with the name and the number of uses. The line payments_amount_idx has 0 and gets red; the others have 5, 50, 100 and 120. A small line: “example: 278 questions from a test”. A calendar: wait some weeks. A paper with three small marks: primary key, unique, other servers.

1. Some indexes are there for years, and no question uses them. But each new row pays for them.
2. How do you find them? The database counts how many times it uses each index.
3. In the real database, she looks after some weeks. The index on the amount has the number zero.
4. The list of large payments always reads the whole table, and no other question needs it.
5. Before you remove one, wait for the end of a month, because some reports run only then.
6. And keep each index that guards a rule, such as: no number comes two times.

### 24. From the question to the rows

**Picture:** One picture with four stations from the left to the right: the question (shop 1000, December), the plan (three lines, read from the bottom), the index (shop, date, amount), the entries (400, one green block). A small loop goes back from the plan to the index: change, and read again.

1. You ask for the plan of a slow question, and you read it from the bottom.
2. You look for many removed rows, and for many pages.
3. Then you choose the columns: first the equal one, and then the range.
4. You make the index, and you read the plan again. Now the entries of your rows stand side by side.

### 25. When you need no index

**Picture:** Three cards. A table with 1,000 rows, 23 pages, a scan of 0.1 ms: nobody sees a difference. The value “done”: 99 of 100 rows. A table that is written all day and nearly never read: each index only costs time.

1. Sometimes the right answer is: no index.
2. With one thousand rows, a scan takes less than one millisecond. Nobody sees a difference.
3. For a list of all done payments, an index does not help, because nearly all rows are done.
4. And when nobody searches in a table, such as a log, each index only costs time.
5. So begin with few indexes. Add one when a plan shows you why.

### 26. Dos and don’ts

**Picture:** Two cards: Do and Do not, with three rows each.

1. Do read the plan before you make an index, because the cause is often not what you think.
2. Do put the equal column first, because then its rows stand side by side.
3. Do test with many customers, because with one customer, each order looks quick.
4. Do not trust the words Index Scan alone, because it can still read thousands of pages.
5. Do not put a function around a column, because its index does not know the result.
6. Do not keep an index that nobody uses, because each new row pays for it.

### 27. The statement is there, and your turn

**Picture:** First one line of the terminal: CREATE INDEX CONCURRENTLY payments_shop_idx ON payments (shop_id, paid_at) INCLUDE (amount); Then the statement of December: 400 rows, the newest one on top: 31 December, 21:58, 94.01 euros. The wall of step 1: the 12 doors stand side by side in green. The plan: Index Only Scan, 7 pages, less than 1 ms. Your turn: EXPLAIN ANALYZE, and the line “Rows Removed by Filter”.

1. Grace makes the index in the real database, with the word CONCURRENTLY, so payments need not wait.
2. She opens the December statement, and it is there at once.
3. The plan says seven pages, and less than one millisecond. Before, it was the whole table.
4. Now it is your turn. Take the slowest query of your app.
5. Ask for its plan with EXPLAIN ANALYZE, if the query only reads.
6. Begin at the bottom, and look for the words Rows Removed by Filter.
7. If this number is large, you know where to look first.
